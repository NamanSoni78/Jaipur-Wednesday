#!/usr/bin/env python3
"""
qa_zones.py — THE HARD GATE for Part 2 handmade zones (PART2-WORLD-SPEC v1.0 §7).

Every zone agent must pass this on their zone before opening a PR. Checks:

  G0 zone.json  schema §3 (id==folder, name, rect, chunks list == official
                fleet/part2/part2-zones.json ownership, replaces.buildings,
                per-chunk placement files present and owned, placement record
                structure, src provenance in range)
  G1 catalog    every placement ref exists in objects index.json; every
                variant (unless null/"auto") is a variant name of that recipe
  G2 coverage   >= 90% of the procedural `b` footprints in each owned chunk
                have a placement with src=="b<i>" (per-chunk %, demolitions
                listed as warnings so reviewers can check the dossier)
  G3 physical   (a) no world-AABB overlap > 2 cm, except declared stacks —
                heuristic: same walls_gates./interior_arch. family AND
                |dx|,|dz| <= 1 m AND one bottom within 5 cm of the other's
                top (wall panel + second floor + coping); (b) ground snap:
                y in [terrain(x,z)-0.02, terrain(x,z)+0.30], exempt when the
                placement sits on another placement's top (spec §4 stacks);
                (c) scale 0.85..1.15; (d) pos inside chunk bounds + 25 m
  G4 roads      every owned chunk's `rd` polylines sampled every 10 m; each
                sample within 8 m of a roads.* placement in the zone;
                >= 95% per chunk; worst gaps reported
  G5 dossier    exists, mentions every owned chunk id, and is not templated:
                a line >= 85% identical (difflib) to a line under a DIFFERENT
                chunk section is flagged (warning)
  G6 handmade   warnings only: same ref >= 8x within 100 m with rotY within
                2 deg (roads.* exempt — module repetition along a real
                centerline is what G4 demands); >= 6 consecutive identical
                variant choices; >= 12 placements grid-snapped within 3 cm
                in x or z (roads.* exempt, same reason)

Exit code 0 = no errors (warnings allowed); 1 = any error. CI gate material.

Usage:
    python3 tools/part2/qa_zones.py --zone z07
    python3 tools/part2/qa_zones.py --all
    python3 tools/part2/qa_zones.py --zone z07 --root <alt part2 dir>  # test harness
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[2]
PART2_ROOT = REPO / "public" / "world" / "part2"
CHUNKS_DIR = REPO / "public" / "world" / "chunks"
INDEX_PATH = REPO / "public" / "assets" / "objects" / "index.json"
CATALOG = REPO / "public" / "assets" / "objects" / "catalog"
FLEET_TABLE = REPO / "fleet" / "part2" / "part2-zones.json"
MANIFEST_PATH = REPO / "public" / "world" / "manifest.json"
HEIGHTMAP_PATH = REPO / "public" / "world" / "heightmap.bin"

# ------------------------------------------------------------------ constants
TOL_OVERLAP = 0.02               # m — G3a (2 cm)
SNAP_LO, SNAP_HI = -0.02, 0.30   # m — G3b buried/floating band vs terrain
SCALE_MIN, SCALE_MAX = 0.85, 1.15
MARGIN_M = 25.0                  # m — G3d chunk-bounds slack
COVERAGE_MIN = 0.90              # G2
ROAD_STEP = 10.0                 # m — G4 polyline sampling
ROAD_COVER_M = 8.0               # m — G4 distance to nearest roads.* placement
ROAD_COVERAGE_MIN = 0.95         # G4
STACK_FAMILIES = ("walls_gates", "interior_arch")  # G3a stack exemption
STACK_DXY = 1.0                  # m — |dx|,|dz| for a plausible stack
STACK_DY = 0.05                  # m — bottom-to-top registration of a stack
SITS_ON_TOL = 0.05               # m — G3b "sits on" (spec §4) exemption
SITS_ON_SLACK = 0.5              # m — XZ slack around the supporting AABB
G6_REF_N, G6_REF_RADIUS_M, G6_ROTY_DEG = 8, 100.0, 2.0
G6_VARIANT_RUN = 6
G6_GRID_N, G6_GRID_TOL = 12, 0.03
G5_SIMILAR = 0.85
G5_MIN_LINE = 40                 # chars — shorter dossier lines are not compared

CHUNK_RE = re.compile(r"^c(\d+)_(\d+)$")
SRC_RE = re.compile(r"^(b|rd|tr|sl)(\d+)$")
GATE_ROWS = ("G0", "G1", "G2", "G3", "G4", "G5", "G6")
GATE_LABELS = {
    "G0": "G0 zone.json schema",
    "G1": "G1 catalog-only",
    "G2": "G2 coverage",
    "G3": "G3 physical",
    "G4": "G4 roads",
    "G5": "G5 dossier",
    "G6": "G6 handmade heuristics",
}


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _num_list(v: Any, n: Optional[int] = None) -> bool:
    if not isinstance(v, list):
        return False
    if n is not None and len(v) != n:
        return False
    return all(_num(x) for x in v)


# ------------------------------------------------------------------ terrain
class Heightfield:
    """Mirror of src/engine/heightfield.ts.

    Binary format (manifest.json + heightfield.ts): public/world/heightmap.bin
    is `res * res` little-endian uint16 samples in CENTIMETRES, row 0 = north
    (z = -sizeM/2), one square covering the whole world centred on the origin
    (res=1024, sizeM=8000 for this build). heightAt() is the exact engine
    sampler: clamped bilinear interpolation, cm -> m.
    """

    def __init__(self, data: List[int], res: int, sizeM: float) -> None:
        self.data = data
        self.res = res
        self.sizeM = sizeM

    @classmethod
    def load(cls) -> Tuple[Optional["Heightfield"], Optional[str]]:
        import array as _array

        if not HEIGHTMAP_PATH.is_file():
            return None, f"heightmap.bin not found: {HEIGHTMAP_PATH.relative_to(REPO)}"
        res, sizeM = 1024, 8000.0
        warn: Optional[str] = None
        if MANIFEST_PATH.is_file():
            try:
                man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
                res = int(man.get("heightmap", {}).get("res", res))
                sizeM = float(man.get("sizeM", sizeM))
            except (ValueError, KeyError, TypeError):
                warn = "manifest.json unreadable — assuming a 1024x1024 / 8000 m heightmap"
        else:
            warn = "manifest.json missing — assuming a 1024x1024 / 8000 m heightmap"
        a = _array.array("H")
        try:
            a.frombytes(HEIGHTMAP_PATH.read_bytes()[: res * res * 2])
        except (ValueError, OverflowError):
            return None, "heightmap.bin unreadable"
        if len(a) != res * res:
            return None, f"heightmap.bin size mismatch: expected {res * res} uint16 samples, got {len(a)}"
        return cls(list(a), res, sizeM), warn

    def heightAt(self, x: float, z: float) -> float:
        res, half = self.res, self.sizeM / 2.0
        fx = ((x + half) / self.sizeM) * (res - 1)
        fz = ((z + half) / self.sizeM) * (res - 1)
        cx = min(res - 2, max(0, math.floor(fx)))
        cz = min(res - 2, max(0, math.floor(fz)))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        p0, p1 = d[i], d[i + 1]
        p2, p3 = d[i + res], d[i + res + 1]
        top = p0 + (p1 - p0) * tx
        bot = p2 + (p3 - p2) * tx
        return (top + (bot - top) * tz) / 100.0  # cm -> m


# ------------------------------------------------------- world/chunk geometry
def parse_chunk_id(cid: str) -> Optional[Tuple[int, int]]:
    m = CHUNK_RE.match(cid)
    return (int(m.group(1)), int(m.group(2))) if m else None


def chunk_origin(cid: str) -> Tuple[float, float]:
    """World-metre origin of chunk cX_Y (400 m grid, matches chunkWorker.js:
    X0 = -WSIZE/2 + 400*i, Z0 = -WSIZE/2 + 400*j)."""
    i, j = parse_chunk_id(cid)  # type: ignore[misc]
    return (-4000.0 + i * 400.0, -4000.0 + j * 400.0)


def chunk_bounds(cid: str) -> Tuple[float, float, float, float]:
    x0, z0 = chunk_origin(cid)
    return (x0, z0, x0 + 400.0, z0 + 400.0)


_CHUNK_CACHE: Dict[str, Optional[dict]] = {}


def load_chunk_data(cid: str) -> Optional[dict]:
    """Procedural chunk (public/world/chunks/cX_Y.json.gz) — the b/rd ground truth."""
    if cid in _CHUNK_CACHE:
        return _CHUNK_CACHE[cid]
    path = CHUNKS_DIR / f"{cid}.json.gz"
    data: Optional[dict] = None
    if path.is_file():
        try:
            with gzip.open(path, "rt", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            data = None
    _CHUNK_CACHE[cid] = data
    return data


def sample_polyline(pts: List[Tuple[float, float]], step: float = ROAD_STEP) -> List[Tuple[float, float]]:
    """Canonical G4 road sampler: world-metre pts -> samples at s = 0, step,
    2*step, ... plus the endpoint when the tail beyond the last k*step sample
    exceeds 0.25 m. The fixture generator imports THIS function so fixture
    and gate always agree on the sample set."""
    if len(pts) < 2:
        return list(pts)
    lens: List[float] = []
    total = 0.0
    for k in range(len(pts) - 1):
        seg = math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
        lens.append(seg)
        total += seg
    if total < 1e-6:
        return [pts[0]]

    def at(s: float) -> Tuple[float, float]:
        i, t = 0, s
        while i < len(lens) - 1 and t > lens[i]:
            t -= lens[i]
            i += 1
        if lens[i] <= 1e-9:
            return pts[i]
        f = min(1.0, t / lens[i])
        return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)

    out: List[Tuple[float, float]] = []
    need = 0.0
    while need <= total + 1e-9:
        out.append(at(need))
        need += step
    if total - (len(out) - 1) * step > 0.25:
        out.append(pts[-1])
    return out


# ------------------------------------------------------------------- catalog
class Catalog:
    def __init__(self) -> None:
        self.objects: Dict[str, dict] = {}
        self._variants: Dict[str, Optional[List[str]]] = {}
        self.load_error: Optional[str] = None

    def load(self) -> None:
        try:
            idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            self.objects = idx.get("objects", {})
        except (OSError, ValueError) as e:
            self.load_error = f"objects index.json unreadable: {e}"

    def bbox(self, ref: str) -> Optional[Tuple[float, float, float]]:
        o = self.objects.get(ref)
        if not o or not _num_list(o.get("bbox"), 3):
            return None
        return (float(o["bbox"][0]), float(o["bbox"][1]), float(o["bbox"][2]))

    def variant_names(self, ref: str) -> Optional[List[str]]:
        """Variant NAMES live in the catalog recipe file (the index only stores
        a count) — catalog/<category>/<ref>.json -> variants[].name."""
        if ref in self._variants:
            return self._variants[ref]
        path = CATALOG / ref.split(".")[0] / f"{ref}.json"
        names: Optional[List[str]] = None
        if path.is_file():
            try:
                recipe = json.loads(path.read_text(encoding="utf-8"))
                vs = recipe.get("variants")
                names = ([v.get("name") for v in vs if isinstance(v, dict) and v.get("name")]
                         if isinstance(vs, list) else [])
            except (OSError, ValueError):
                names = None
        self._variants[ref] = names
        return names


# ------------------------------------------------------------------ geometry
def scale3(scale: Any) -> Optional[Tuple[float, float, float]]:
    if _num(scale):
        return (float(scale), float(scale), float(scale))
    if _num_list(scale, 3):
        return (float(scale[0]), float(scale[1]), float(scale[2]))
    return None


def placement_aabb(
    pos: List[float], rotY_deg: float, sc: Tuple[float, float, float], bbox_whd: Tuple[float, float, float]
) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
    """World AABB of a placement: recipe bbox [w,h,d] (origin at ground centre,
    y up from 0), uniform or per-axis scale, rotated around Y (three.js
    Object3D.rotation.y: x' = x cos + z sin, z' = -x sin + z cos), translated
    by pos. OBB->AABB of the rotated box is intentional — good for overlap
    DETECTION (spec §7 G3)."""
    w, h, d = bbox_whd
    hw, hd, hh = w * sc[0] / 2.0, d * sc[2] / 2.0, h * sc[1]
    th = math.radians(rotY_deg)
    c, s = math.cos(th), math.sin(th)
    xs, zs = [], []
    for x in (-hw, hw):
        for z in (-hd, hd):
            xs.append(x * c + z * s)
            zs.append(-x * s + z * c)
    px, py, pz = float(pos[0]), float(pos[1]), float(pos[2])
    return ((px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs)))


def overlaps(a_lo, a_hi, b_lo, b_hi, tol: float = TOL_OVERLAP) -> Optional[Tuple[float, float, float]]:
    """Per-axis overlap amounts if ALL three axes overlap by more than tol."""
    ov = []
    for k in range(3):
        o = min(a_hi[k], b_hi[k]) - max(a_lo[k], b_lo[k])
        if o <= tol:
            return None
        ov.append(o)
    return (ov[0], ov[1], ov[2])


class Placement:
    __slots__ = ("label", "chunk", "idx", "ref", "variant", "pos", "rotY", "scale", "src", "aabb")

    def __init__(self, chunk: str, idx: int, raw: dict) -> None:
        self.chunk = chunk
        self.idx = idx
        self.label = f"{chunk}#{idx}"
        self.ref = raw.get("ref")
        self.variant = raw.get("variant")
        self.pos = raw.get("pos")
        self.rotY = raw.get("rotY", 0.0)
        self.scale = raw.get("scale", 1.0)
        self.src = raw.get("src")
        self.aabb: Optional[Tuple[Tuple[float, float, float], Tuple[float, float, float]]] = None

    @property
    def family(self) -> str:
        return str(self.ref).split(".")[0] if isinstance(self.ref, str) else ""


def is_declared_stack(pa: "Placement", pb: "Placement") -> bool:
    """G3a stack-exemption heuristic (deliberately simple, documented):
    both refs in the walls_gates./interior_arch. families, near-identical
    x/z (<= 1 m) and one box's bottom registered within 5 cm of the other's
    top — i.e. a wall-panel + second-floor-panel / coping stack."""
    if pa.family not in STACK_FAMILIES or pb.family not in STACK_FAMILIES:
        return False
    if abs(pa.pos[0] - pb.pos[0]) > STACK_DXY or abs(pa.pos[2] - pb.pos[2]) > STACK_DXY:
        return False
    a_lo, a_hi = pa.aabb  # type: ignore[misc]
    b_lo, b_hi = pb.aabb  # type: ignore[misc]
    return abs(a_lo[1] - b_hi[1]) <= STACK_DY or abs(b_lo[1] - a_hi[1]) <= STACK_DY


def sits_on(p: "Placement", others: List["Placement"]) -> bool:
    """G3b exemption (spec §4: "objects that stack use the base object's
    declared height"): bottom within 5 cm of another placement's top and the
    (x, z) centre inside that placement's footprint AABB + 0.5 m slack."""
    px, py, pz = float(p.pos[0]), float(p.pos[1]), float(p.pos[2])
    for q in others:
        if q is p or q.aabb is None:
            continue
        q_lo, q_hi = q.aabb
        if abs(py - q_hi[1]) > SITS_ON_TOL:
            continue
        if (q_lo[0] - SITS_ON_SLACK <= px <= q_hi[0] + SITS_ON_SLACK
                and q_lo[2] - SITS_ON_SLACK <= pz <= q_hi[2] + SITS_ON_SLACK):
            return True
    return False


# -------------------------------------------------------------------- result
class ZoneResult:
    def __init__(self, rel: str) -> None:
        self.rel = rel
        self.name = ""
        self.n_placements = 0
        self.chunk_order: List[str] = []
        self.n_by_chunk: Dict[str, int] = {}
        self.chunk_stats: Dict[str, str] = {}  # cid -> suffix for the status line
        self.entries: List[Tuple[str, str, str]] = []  # (where, level, "Gx: msg")

    def e(self, where: str, msg: str) -> None:
        self.entries.append((where, "E", msg))

    def w(self, where: str, msg: str) -> None:
        self.entries.append((where, "W", msg))

    def counts(self) -> Tuple[int, int, Dict[str, Tuple[int, int]]]:
        n_err = n_warn = 0
        per_gate: Dict[str, Tuple[int, int]] = {g: (0, 0) for g in GATE_ROWS}
        for _, lvl, msg in self.entries:
            gate = msg.split(":", 1)[0]
            e, w = per_gate.get(gate, (0, 0))
            if lvl == "E":
                n_err += 1
                per_gate[gate] = (e + 1, w)
            else:
                n_warn += 1
                per_gate[gate] = (e, w + 1)
        return n_err, n_warn, per_gate


# ---------------------------------------------------------------- fleet table
def load_fleet_table() -> Tuple[Optional[Dict[str, dict]], Optional[str]]:
    """fleet/part2/part2-zones.json — the official zone table. Tolerant parse:
    accepts {"zones": [...]} or a bare list; each entry needs id + chunks."""
    if not FLEET_TABLE.is_file():
        return None, None
    try:
        raw = json.loads(FLEET_TABLE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, f"fleet zone table unreadable ({e}) — ownership cross-check skipped"
    entries = raw.get("zones") if isinstance(raw, dict) else raw
    if not isinstance(entries, list):
        return None, "fleet zone table has unexpected shape — ownership cross-check skipped"
    table: Dict[str, dict] = {}
    for ent in entries:
        if isinstance(ent, dict) and isinstance(ent.get("id"), str) and isinstance(ent.get("chunks"), list):
            table[ent["id"]] = ent
    if not table:
        return None, "fleet zone table has no usable entries — ownership cross-check skipped"
    return table, None


# ------------------------------------------------------------------ validate
def validate_zone(zone_dir: Path, cat: Catalog, hf: Optional[Heightfield], hf_warn: Optional[str],
                   fleet: Optional[Dict[str, dict]], fleet_note: Optional[str]) -> ZoneResult:
    zid = zone_dir.name
    res = ZoneResult(zid)
    # ---- G0: zone.json schema ----------------------------------------------
    zj_path = zone_dir / "zone.json"
    if not zj_path.is_file():
        res.e("zone.json", "G0: zone.json missing")
        return res
    try:
        zj = json.loads(zj_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        res.e("zone.json", f"G0: zone.json JSON parse failed: {e}")
        return res
    if not isinstance(zj, dict):
        res.e("zone.json", "G0: zone.json root is not an object")
        return res

    if zj.get("id") != zid:
        res.e("zone.json", f"G0: id {zj.get('id')!r} != folder name {zid!r}")
    name = zj.get("name")
    if isinstance(name, str) and name.strip():
        res.name = name
    else:
        res.e("zone.json", "G0: name missing / not a non-empty string")
    if not _num_list(zj.get("rect"), 4):
        res.e("zone.json", "G0: rect must be [x0, y0, x1, y1] numbers (from part2-zones.json)")
    replaces = zj.get("replaces")
    if not isinstance(replaces, dict) or replaces.get("buildings") is not True:
        res.e("zone.json", "G0: replaces.buildings must be true — this is the remake (spec §3)")

    chunks: List[str] = zj.get("chunks") if isinstance(zj.get("chunks"), list) else []
    if not chunks or not all(isinstance(c, str) and parse_chunk_id(c) for c in chunks):
        res.e("zone.json", "G0: chunks must be a non-empty list of \"cX_Y\" ids")
        return res
    if len(set(chunks)) != len(chunks):
        res.e("zone.json", "G0: duplicate chunk ids in chunks list")
    res.chunk_order = list(chunks)

    if fleet is not None:
        ent = fleet.get(zid)
        if ent is None:
            res.e("zone.json", f"G0: zone {zid} not in fleet/part2/part2-zones.json — not an official zone")
        else:
            official = [c for c in ent["chunks"] if isinstance(c, str)]
            if set(chunks) != set(official):
                res.e("zone.json", f"G0: chunks list != official fleet table — missing {sorted(set(official) - set(chunks))}, extra {sorted(set(chunks) - set(official))}")
            frect = ent.get("rect")
            if (_num_list(frect, 4) and _num_list(zj.get("rect"), 4)
                    and [float(v) for v in zj["rect"]] != [float(v) for v in frect]):
                res.e("zone.json", f"G0: rect {zj['rect']} != fleet table rect {frect}")
    elif fleet_note:
        res.w("zone.json", f"G0: {fleet_note}")

    if _num_list(zj.get("rect"), 4):
        ijs = [parse_chunk_id(c) for c in chunks]  # type: ignore[misc]
        derived = [min(i for i, _ in ijs), min(j for _, j in ijs),
                   max(i for i, _ in ijs), max(j for _, j in ijs)]
        if [int(v) for v in zj["rect"]] != derived:
            res.e("zone.json", f"G0: rect {zj['rect']} != chunk-derived bounds {derived} (rect = [i_min, j_min, i_max, j_max], inclusive)")

    cdir = zone_dir / "chunks"
    have: Dict[str, Path] = {}
    if cdir.is_dir():
        for f in sorted(cdir.glob("*.json")):
            if parse_chunk_id(f.stem):
                have[f.stem] = f
            else:
                res.e(f"chunks/{f.name}", "G0: filename is not a chunk id (expected cX_Y.json)")
    for c in chunks:
        if c not in have:
            res.e(c, f"G0: missing placements file chunks/{c}.json")
    for c in sorted(set(have) - set(chunks)):
        res.e(f"chunks/{c}.json", f"G0: chunk {c} is not owned by zone {zid} (spec §0: one file per OWNED chunk)")

    # ---- load per-chunk placements + procedural ground truth ---------------
    placements: List[Placement] = []
    per_chunk_raw: Dict[str, List[dict]] = {}
    chunk_data: Dict[str, Optional[dict]] = {}
    for cid in chunks:
        chunk_data[cid] = load_chunk_data(cid)
        if chunk_data[cid] is None:
            res.e(cid, f"G0: procedural chunk data not found/unreadable: public/world/chunks/{cid}.json.gz")
        if cid not in have:
            per_chunk_raw[cid] = []
            continue
        try:
            doc = json.loads(have[cid].read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            res.e(cid, f"G0: JSON parse failed: {e}")
            per_chunk_raw[cid] = []
            continue
        if not isinstance(doc, dict) or not isinstance(doc.get("placements"), list):
            res.e(cid, "G0: file must be an object with a placements list")
            per_chunk_raw[cid] = []
            continue
        if doc.get("chunk") != cid:
            res.e(cid, f"G0: chunk field {doc.get('chunk')!r} != filename {cid!r}")
        if doc.get("v") != 1:
            res.w(cid, f"G0: v = {doc.get('v')!r} (expected 1)")
        per_chunk_raw[cid] = doc["placements"]

    # ---- placement structure + G1 + G3c/G3d ---------------------------------
    for cid in chunks:
        for i, raw in enumerate(per_chunk_raw[cid]):
            if not isinstance(raw, dict):
                res.e(cid, f"G0: placements[{i}] must be an object")
                continue
            p = Placement(cid, i, raw)
            tag = f"placements[{i}]"
            if not isinstance(p.ref, str) or not p.ref:
                res.e(cid, f"G0: {tag}.ref must be a non-empty catalog id")
                continue
            if not _num_list(p.pos, 3):
                res.e(cid, f"G0: {tag}.pos must be [x, y, z] world metres")
                continue
            if "rotY" in raw and not _num(p.rotY):
                res.e(cid, f"G0: {tag}.rotY must be a number (degrees)")
                p.rotY = 0.0
            elif "rotY" not in raw:
                res.w(cid, f"G0: {tag}.rotY missing — defaulting to 0")
                p.rotY = 0.0
            sc = scale3(p.scale)
            if sc is None:
                res.e(cid, f"G0: {tag}.scale must be a number or [sx, sy, sz]")
                sc = (1.0, 1.0, 1.0)
            p.scale = sc
            if p.variant is not None and p.variant != "auto" and not isinstance(p.variant, str):
                res.e(cid, f"G0: {tag}.variant must be a string, \"auto\", or null")
                p.variant = None
            if not isinstance(p.src, str) or not (p.src == "new" or SRC_RE.match(p.src)):
                res.w(cid, f"G0: {tag}.src {p.src!r} is not \"b<i>\"/\"rd<i>\"/\"tr<i>\"/\"new\" (spec §4)")
            why = raw.get("why")
            if not isinstance(why, str) or len(why.strip()) < 15:
                res.w(cid, f"G0: {tag}.why missing/short — every placement needs a specific reason (spec §4)")

            # G1 — catalog-only
            bbox = cat.bbox(p.ref)
            if p.ref not in cat.objects:
                res.e(cid, f"G1: {tag}.ref not in objects index: {p.ref}")
                continue
            if bbox is None:
                res.e(cid, f"G1: {tag}.ref {p.ref} has no usable bbox in the index")
                continue
            if p.variant not in (None, "auto"):
                names = cat.variant_names(p.ref)
                if names is None:
                    res.e(cid, f"G1: {tag}.variant cannot be checked — catalog recipe unreadable: catalog/{p.ref.split('.')[0]}/{p.ref}.json")
                elif p.variant not in names:
                    res.e(cid, f"G1: {tag}.variant {p.variant!r} is not a variant of {p.ref} (has: {', '.join(names)})")

            # G3c — scale range
            for k, ax in enumerate("xyz"):
                if not (SCALE_MIN <= sc[k] <= SCALE_MAX):
                    res.e(cid, f"G3c: {tag}.scale[{ax}] = {sc[k]:.3f} outside [{SCALE_MIN}, {SCALE_MAX}] (distorts PBR + LOD budgets, spec §4)")

            # G3d — inside chunk bounds + margin
            x0, z0, x1, z1 = chunk_bounds(cid)
            if not (x0 - MARGIN_M <= p.pos[0] <= x1 + MARGIN_M and z0 - MARGIN_M <= p.pos[2] <= z1 + MARGIN_M):
                res.e(cid, f"G3d: {tag} pos ({p.pos[0]:.1f}, {p.pos[2]:.1f}) outside {cid} bounds + {MARGIN_M:.0f} m margin")

            # src provenance in range for the real chunk data
            m = SRC_RE.match(p.src) if isinstance(p.src, str) else None
            if m and chunk_data.get(cid):
                arr = chunk_data[cid].get(m.group(1)) or []  # type: ignore[union-attr]
                if int(m.group(2)) >= len(arr):
                    res.e(cid, f"G0: {tag}.src {p.src} out of range — {cid} has {len(arr)} {m.group(1)} entries")

            p.aabb = placement_aabb(p.pos, float(p.rotY), sc, bbox)
            placements.append(p)
    res.n_placements = len(placements)
    for p in placements:
        res.n_by_chunk[p.chunk] = res.n_by_chunk.get(p.chunk, 0) + 1

    # ---- G3b ground snap -----------------------------------------------------
    if hf is not None:
        for p in placements:
            x, y, z = float(p.pos[0]), float(p.pos[1]), float(p.pos[2])
            t = hf.heightAt(x, z)
            if SNAP_LO <= y - t <= SNAP_HI:
                continue
            if sits_on(p, placements):
                continue  # spec §4: stacks use the base object's declared height
            if y - t < SNAP_LO:
                res.e(p.chunk, f"G3b: {p.label} buried: y={y:.2f} < terrain {t:.2f} - {abs(SNAP_LO):.2f} at ({x:.1f}, {z:.1f})")
            else:
                res.e(p.chunk, f"G3b: {p.label} floating: y={y:.2f} > terrain {t:.2f} + {SNAP_HI:.2f} at ({x:.1f}, {z:.1f}) and sits on nothing")
    else:
        res.e("zone.json", f"G3b: terrain sampler unavailable — {hf_warn or 'heightmap.bin not loadable'}")

    # ---- G3a AABB overlap (x-sweep) ------------------------------------------
    boxes = sorted((p for p in placements if p.aabb is not None),
                   key=lambda p: (p.aabb[0][0], p.chunk, p.idx))  # type: ignore[index]
    for i, a in enumerate(boxes):
        a_lo, a_hi = a.aabb  # type: ignore[misc]
        for b in boxes[i + 1:]:
            b_lo, b_hi = b.aabb  # type: ignore[misc]
            if b_lo[0] > a_hi[0] - TOL_OVERLAP:
                break
            ov = overlaps(a_lo, a_hi, b_lo, b_hi)
            if ov is None or is_declared_stack(a, b):
                continue
            res.e(a.chunk, f"G3a: {a.label} ({a.ref}) overlaps {b.label} ({b.ref}) by {ov[0]:.2f}x{ov[1]:.2f}x{ov[2]:.2f} m — not a declared stack")

    # ---- G2 coverage ----------------------------------------------------------
    for cid in chunks:
        data = chunk_data.get(cid)
        bs = data.get("b", []) if data else []
        n = len(bs)
        if n == 0:
            res.chunk_stats[cid] = "no procedural buildings"
            continue
        covered = set()
        for p in placements:
            if (p.chunk == cid and isinstance(p.src, str) and p.src.startswith("b")
                    and SRC_RE.match(p.src)):
                covered.add(int(p.src[1:]))
        missing = [i for i in range(n) if i not in covered]
        pct = 100.0 * (n - len(missing)) / n
        res.chunk_stats[cid] = f"coverage {pct:.1f}% ({n - len(missing)}/{n})"
        if pct < COVERAGE_MIN * 100.0:
            res.e(cid, f"G2: coverage {pct:.1f}% ({n - len(missing)}/{n}) < {COVERAGE_MIN * 100:.0f}% — un-replaced procedural footprints")
        for i in missing:
            b = bs[i]
            raw_p = b["p"]
            # Defensive: some canvas entries store vertices as [x,z] pairs
            # instead of a flat [x1,z1,x2,z2,...] array — flatten them.
            if raw_p and isinstance(raw_p[0], (list, tuple)):
                flat: List[float] = []
                for vtx in raw_p:
                    flat.extend(vtx)
                raw_p = flat
            xs, zs = raw_p[0::2], raw_p[1::2]
            wx0, wz0 = chunk_origin(cid)
            cx = wx0 + (min(xs) + max(xs)) / 200.0
            cz = wz0 + (min(zs) + max(zs)) / 200.0
            res.w(cid, f"G2: demolition: b{i} @ ({cx:.1f}, {cz:.1f}) {(max(xs) - min(xs)) / 100:.1f}x{(max(zs) - min(zs)) / 100:.1f} m, {b.get('f', '?')} floors — check dossier justification")

    # ---- G4 roads -------------------------------------------------------------
    road_pos = [(float(p.pos[0]), float(p.pos[2])) for p in placements if p.family == "roads"]
    for cid in chunks:
        data = chunk_data.get(cid)
        rds = data.get("rd", []) if data else []
        samples: List[Tuple[float, float]] = []
        wx0, wz0 = chunk_origin(cid)
        for rd in rds:
            pts_cm = rd.get("pts") or []
            pts = [(wx0 + pts_cm[k] / 100.0, wz0 + pts_cm[k + 1] / 100.0)
                   for k in range(0, len(pts_cm) - 1, 2)]
            samples.extend(sample_polyline(pts, ROAD_STEP))
        if not samples:
            continue
        gaps: List[Tuple[float, float, float]] = []
        for (x, z) in samples:
            d = min((math.hypot(x - rx, z - rz) for (rx, rz) in road_pos), default=1e9)
            if d > ROAD_COVER_M:
                gaps.append((d, x, z))
        pct = 100.0 * (len(samples) - len(gaps)) / len(samples)
        stats = f"roads {len(samples) - len(gaps)}/{len(samples)} ({pct:.0f}%)"
        res.chunk_stats[cid] = (res.chunk_stats.get(cid, "") + ", " + stats).lstrip(", ")
        if pct < ROAD_COVERAGE_MIN * 100.0:
            res.e(cid, f"G4: road coverage {pct:.1f}% ({len(samples) - len(gaps)}/{len(samples)} samples within {ROAD_COVER_M:.0f} m of a roads.* placement) < {ROAD_COVERAGE_MIN * 100:.0f}%")
        for d, x, z in sorted(gaps, reverse=True)[:3]:
            res.w(cid, f"G4: road gap: sample at ({x:.1f}, {z:.1f}) is {d:.1f} m from the nearest road placement (need <= {ROAD_COVER_M:.0f} m)")

    # ---- G5 dossier -----------------------------------------------------------
    dos = zone_dir / "dossier.md"
    if not dos.is_file():
        res.e("dossier.md", "G5: dossier.md missing (spec §5 — the audit trail)")
    else:
        text = dos.read_text(encoding="utf-8")
        for cid in chunks:
            if cid not in text:
                res.e("dossier.md", f"G5: chunk {cid} not documented in dossier.md")
        check_dossier_template(text, chunks, res)

    # ---- G6 handmade-ness (warnings only) -------------------------------------
    check_g6(placements, per_chunk_raw, res)
    return res


def check_dossier_template(text: str, chunks: List[str], res: ZoneResult) -> None:
    """Split the dossier into per-chunk sections (headings containing a chunk
    id), then flag any line >= 85% identical (difflib ratio) to a line under a
    DIFFERENT chunk — cheap copy-paste/template detection. Warning, not error."""
    lines = text.splitlines()
    section_of: List[Optional[str]] = []
    cur: Optional[str] = None
    for line in lines:
        if line.lstrip().startswith("#"):
            m = re.search(r"c\d+_\d+", line)
            if m:
                cur = m.group(0)
        section_of.append(cur)
    per_chunk: Dict[str, List[str]] = {c: [] for c in chunks}
    for i, line in enumerate(lines):
        s = line.strip()
        sec = section_of[i]
        if sec is None or sec not in per_chunk or len(s) < G5_MIN_LINE or s.startswith("#"):
            continue
        per_chunk[sec].append(s)
    hits = 0
    ordered = [c for c in chunks if per_chunk[c]]
    for ai in range(len(ordered)):
        for bi in range(ai + 1, len(ordered)):
            ca, cb = ordered[ai], ordered[bi]
            for la in per_chunk[ca]:
                for lb in per_chunk[cb]:
                    if abs(len(la) - len(lb)) > 3 * min(len(la), len(lb)):
                        continue
                    if SequenceMatcher(None, la, lb).quick_ratio() < G5_SIMILAR:
                        continue
                    if SequenceMatcher(None, la, lb).ratio() >= G5_SIMILAR:
                        res.w("dossier.md", f"G5: template suspicion: {ca} line \"{la[:58]}...\" >= {G5_SIMILAR * 100:.0f}% identical to a {cb} line")
                        hits += 1
                        if hits >= 8:
                            return


def check_g6(placements: List[Placement], per_chunk_raw: Dict[str, List[dict]], res: ZoneResult) -> None:
    # (a) same ref >= 8x within 100 m with rotY within 2 deg (roads.* exempt)
    by_ref: Dict[str, List[Placement]] = {}
    for p in placements:
        if p.family != "roads":
            by_ref.setdefault(p.ref, []).append(p)
    for ref, ps in sorted(by_ref.items()):
        worst, worst_p = 0, None
        for a in ps:
            n = 1
            for b in ps:
                if b is a:
                    continue
                if math.hypot(a.pos[0] - b.pos[0], a.pos[2] - b.pos[2]) > G6_REF_RADIUS_M:
                    continue
                drot = abs(float(a.rotY) - float(b.rotY)) % 360.0
                if min(drot, 360.0 - drot) <= G6_ROTY_DEG:
                    n += 1
            if n > worst:
                worst, worst_p = n, a
        if worst >= G6_REF_N and worst_p is not None:
            res.w(worst_p.chunk, f"G6a: {ref} x{worst} within {G6_REF_RADIUS_M:.0f} m with rotY within {G6_ROTY_DEG:.0f} deg (e.g. {worst_p.label} at {worst_p.pos[0]:.0f},{worst_p.pos[2]:.0f}) — uniform repetition, make each placement a decision")

    # (b) >= 6 consecutive identical variant choices (per chunk file order)
    for cid, raws in per_chunk_raw.items():
        run_v: Optional[str] = None
        run_n = 0
        run_start = 0
        for i, raw in enumerate(raws):
            v = raw.get("variant") if isinstance(raw, dict) else None
            v = v if isinstance(v, str) and v != "auto" else None
            if v == run_v:
                run_n += 1
            else:
                run_v, run_n, run_start = v, 1, i
            if run_n == G6_VARIANT_RUN and run_v is not None:
                res.w(cid, f"G6b: variant {run_v!r} chosen {G6_VARIANT_RUN}+ times consecutively (placements[{run_start}..{i}]) — identical variant run")

    # (c) grid snapping in x or z (roads.* exempt)
    for axis in (0, 2):
        vals = sorted(((float(p.pos[axis]), p) for p in placements if p.family != "roads"), key=lambda t: t[0])
        nums = [v for v, _ in vals]
        ax = "x" if axis == 0 else "z"
        # column: >= 12 raw values within a 6 cm span
        i = 0
        columns = 0
        while i < len(nums) and columns < 1:
            j = i
            while j < len(nums) and nums[j] - nums[i] <= 2 * G6_GRID_TOL:
                j += 1
            if j - i >= G6_GRID_N:
                res.w(vals[i][1].chunk, f"G6c: {j - i} placements share {ax}~{nums[i]:.2f} within {G6_GRID_TOL * 100:.0f} cm — grid/loop suspicion")
                columns += 1
                i = j
                continue
            i += 1
        # uniform pitch: >= 12 cluster centres in arithmetic progression (+/- 3 cm)
        centres: List[float] = []
        k = 0
        while k < len(nums):
            j = k
            while j < len(nums) and nums[j] - nums[k] <= G6_GRID_TOL:
                j += 1
            centres.append(nums[(k + j - 1) // 2])
            k = j
        best_run, best_pitch, best_i = 0, 0.0, 0
        for s in range(len(centres)):
            for t in (s + 1, s + 2, s + 3):
                if t >= len(centres):
                    continue
                pitch = centres[t] - centres[s]
                if not (0.5 <= pitch <= 50.0):
                    continue
                run, expect, m = 2, centres[t] + pitch, t + 1
                while m < len(centres) and abs(centres[m] - expect) <= G6_GRID_TOL:
                    run += 1
                    expect += pitch
                    m += 1
                if run > best_run:
                    best_run, best_pitch, best_i = run, pitch, s
        if best_run >= G6_GRID_N:
            res.w(vals[best_i][1].chunk, f"G6c: {best_run} placements on a uniform {best_pitch:.2f} m grid in {ax} — loop-generated?")


# ---------------------------------------------------------------------- main
def format_zone(res: ZoneResult) -> List[str]:
    lines = [f"zone {res.rel} — {res.name or '(unnamed)'}"]
    extras = [w for w in dict.fromkeys(e[0] for e in res.entries)
              if w != "zone.json" and w != "dossier.md" and w not in res.chunk_order]
    order = ["zone.json"] + list(res.chunk_order) + extras + ["dossier.md"]
    for where in order:
        entries = [e for e in res.entries if e[0] == where]
        status = "OK  "
        if any(e[1] == "W" for e in entries):
            status = "WARN"
        if any(e[1] == "E" for e in entries):
            status = "FAIL"
        suffix = ""
        if parse_chunk_id(where):
            bits = [f"{res.n_by_chunk.get(where, 0)} placements"]
            if where in res.chunk_stats:
                bits.append(res.chunk_stats[where])
            suffix = " — " + ", ".join(bits)
        elif where == "zone.json":
            suffix = " — manifest"
        lines.append(f"  {status} {where}{suffix}")
        for _, lvl, msg in entries:
            lines.append(f"       {lvl}  {msg}")
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description="HARD GATE for Part 2 handmade zones")
    ap.add_argument("--zone", help="validate one zone folder, e.g. z07, under public/world/part2/")
    ap.add_argument("--all", action="store_true", help="validate every zone present under public/world/part2/")
    ap.add_argument("--root", help="alternate part2 root dir (test harness; chunk data/catalog/terrain stay repo-relative)")
    args = ap.parse_args()
    if not args.zone and not args.all:
        ap.error("pass --zone <id> or --all")
    if args.zone and args.all:
        ap.error("--zone and --all are mutually exclusive")

    root = Path(args.root) if args.root else PART2_ROOT
    if not root.is_absolute():
        root = REPO / root

    cat = Catalog()
    cat.load()
    if cat.load_error:
        print(f"ERROR: {cat.load_error}", file=sys.stderr)
    hf, hf_warn = Heightfield.load()
    fleet, fleet_err = load_fleet_table()
    fleet_note = fleet_err or (None if (fleet is not None or FLEET_TABLE.is_file()) else
                               "fleet/part2/part2-zones.json absent — cannot cross-check zone ownership; validated rect/chunks for internal consistency only")

    zone_dirs: List[Path] = []
    if args.zone:
        zd = root / args.zone
        if not zd.is_dir():
            print(f"ERROR: unknown zone '{args.zone}' (no folder {zd})", file=sys.stderr)
            return 1
        zone_dirs = [zd]
    else:
        if not root.is_dir():
            print("No zones found — nothing to check (author some zones first).")
            return 0
        for d in sorted(root.iterdir()):
            if d.is_dir() and not d.name.startswith((".", "_")):
                if (d / "zone.json").is_file():
                    zone_dirs.append(d)
                else:
                    print(f"NOTE: skipping {d.name}/ (no zone.json)")
        if not zone_dirs:
            print("No zones found — nothing to check (author some zones first).")
            return 0

    print("=" * 78)
    print("ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)")
    print("=" * 78)

    results: List[ZoneResult] = []
    for zd in zone_dirs:
        results.append(validate_zone(zd, cat, hf, hf_warn, fleet, fleet_note))
        print("\n".join(format_zone(results[-1])))
        print("-" * 78)

    # cross-zone chunk ownership conflicts (--all only)
    owner: Dict[str, str] = {}
    conflicts = 0
    for res in results:
        try:
            zj = json.loads((root / res.rel / "zone.json").read_text(encoding="utf-8"))
            for c in zj.get("chunks", []):
                if c in owner and owner[c] != res.rel:
                    print(f"ERROR: G0: chunk {c} claimed by both {owner[c]} and {res.rel}")
                    conflicts += 1
                else:
                    owner[c] = str(c)
        except (OSError, ValueError):
            pass

    n_err = n_warn = n_placements = 0
    per_gate: Dict[str, Tuple[int, int]] = {g: (0, 0) for g in GATE_ROWS}
    for res in results:
        e, w, pg = res.counts()
        n_err += e
        n_warn += w
        n_placements += res.n_placements
        for g in GATE_ROWS:
            ge, gw = per_gate[g]
            per_gate[g] = (ge + pg[g][0], gw + pg[g][1])
    if conflicts:
        ge, gw = per_gate["G0"]
        per_gate["G0"] = (ge + conflicts, gw)
        n_err += conflicts

    print(f"{'gate':<26}{'errors':>8}{'warnings':>10}")
    for g in GATE_ROWS:
        e, w = per_gate[g]
        print(f"{GATE_LABELS[g]:<26}{e:>8}{w:>10}")
    print("-" * 78)
    verdict = "PASS (0 errors)" if n_err == 0 else f"FAIL ({n_err} error(s))"
    zones_note = f"{len(results)} zone(s), " if len(results) > 1 else ""
    print(f"{zones_note}{n_placements} placements — {verdict}, {n_warn} warning(s)")
    if n_err == 0 and n_warn > 0:
        print("warnings do not block, but fix them before requesting review.")
    return 1 if n_err > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
