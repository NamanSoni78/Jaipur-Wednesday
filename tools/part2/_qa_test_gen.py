#!/usr/bin/env python3
"""
TEST FIXTURE GENERATOR for tools/part2/qa_zones.py — *** TEST DATA ONLY ***

This file exists ONLY to synthesize a known-good z08 zone and a set of
deliberately-bad mutated copies so the qa_zones.py gate can be tested
end-to-end. It is NEVER used for real zones: real Part 2 zones must be
hand-authored (spec §2 — "AI authors, scripts don't"); script-generated
placements are rejected by the very gate this file exercises.

Modes:
    python3 tools/part2/_qa_test_gen.py good    # write public/world/part2/z08
    python3 tools/part2/_qa_test_gen.py bad     # write /tmp/qa_zones_bad/<case>/z08
    python3 tools/part2/_qa_test_gen.py run     # run qa_zones on good + all bad cases, PASS/FAIL table
    python3 tools/part2/_qa_test_gen.py clean   # remove all test zones
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_zones as qz  # noqa: E402  — same geometry/sampling as the gate itself

REPO = qz.REPO
ZID = "z08"
GOOD = REPO / "public" / "world" / "part2" / ZID
BAD_ROOT = Path("/tmp/qa_zones_bad")
CHUNKS = ["c14_3", "c14_4", "c15_3", "c15_4", "c16_3", "c16_4"]
RECT = [14, 3, 16, 4]

WALLS_W3 = [
    "walls_gates.wall.brick_red.h220_w3",
    "walls_gates.wall.brick_painted.h220_w3",
    "walls_gates.wall.pink_fresh.h220_w3",
    "walls_gates.wall.pink_peeling.h220_w3",
    "walls_gates.wall.lime_white.h220_w3",
    "walls_gates.wall.mixed_patch.h220_w3",
]
WALLS_W1 = [
    "walls_gates.wall.brick_red.h220_w1",
    "walls_gates.wall.brick_painted.h220_w1",
    "walls_gates.wall.pink_fresh.h220_w1",
    "walls_gates.wall.pink_peeling.h220_w1",
    "walls_gates.wall.lime_white.h220_w1",
    "walls_gates.wall.mixed_patch.h220_w1",
]
COPINGS_W3 = ["walls_gates.coping.brick_on_edge.2m", "walls_gates.coping.bottle_glass.2m"]
COPINGS_W1 = ["walls_gates.coping.brick_on_edge.1m", "walls_gates.coping.bottle_glass.1m"]
TANKS = ["rooftop.tank.sintex.1000l", "rooftop.tank.sintex.1500l", "rooftop.tank.sintex.750l"]
TREES = [
    "vegetation.tree.neem.mature",
    "vegetation.tree.neem.young",
    "vegetation.tree.neem.gnarled",
    "vegetation.tree.palm.bottle",
]
LIGHTS = ["lights.post.cobra.led3k.a", "lights.post.cobra.weathered.a"]
THELAS = ["market.cart.thela.fruit.a", "market.cart.thela.veg.a", "market.cart.thela.empty.b"]
ROADS_1L = ["roads.seg.1l_5m_plain"]
ROADS_2L = ["roads.seg.2l_7m_5m_dashed", "roads.seg.2l_7m_5m_solid_yellow"]

CAT = qz.Catalog()
CAT.load()
HF = qz.Heightfield.load()[0]
assert HF is not None, "heightmap.bin required to build the fixture"


def rnd(*key) -> float:
    """Deterministic pseudo-random in [0, 1) — same fixture every run."""
    h = hashlib.md5("|".join(map(str, key)).encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def jit(*args) -> float:
    """jit(*key, lo, hi) — deterministic jitter inside [lo, hi]."""
    lo, hi = args[-2], args[-1]
    key = args[:-2]
    return lo + (hi - lo) * rnd(*key)


class VP:
    """Variant picker: cycles a ref's variants, avoids the last 2 chosen strings
    in the chunk file so G6b (6 identical consecutive) can never fire."""

    def __init__(self) -> None:
        self.recent: List[Optional[str]] = []

    def pick(self, ref: str, key: str) -> Optional[str]:
        names = CAT.variant_names(ref) or [None]
        start = int(rnd(ref, key) * len(names))
        for d in range(len(names)):
            v = names[(start + d) % len(names)]
            if v not in self.recent[-2:]:
                self.recent.append(v)
                self.recent = self.recent[-4:]
                return v
        return names[start]


# ------------------------------------------------------------ collision utils
def mk(cid: str, idx: int, raw: dict) -> qz.Placement:
    p = qz.Placement(cid, idx, raw)
    bbox = CAT.bbox(p.ref)
    assert bbox, f"ref not in index: {p.ref}"
    sc = qz.scale3(p.scale) or (1.0, 1.0, 1.0)
    p.aabb = qz.placement_aabb(p.pos, float(p.rotY), sc, bbox)
    return p


def collides(p: qz.Placement, accepted: List[qz.Placement]) -> Optional[qz.Placement]:
    for q in accepted:
        if qz.overlaps(p.aabb[0], p.aabb[1], q.aabb[0], q.aabb[1]) is None:  # type: ignore[index]
            continue
        if qz.is_declared_stack(p, q):
            continue
        return q
    return None


def renumber_and_dump(cid: str, placements: List[dict], out_dir: Path) -> None:
    (out_dir / "chunks").mkdir(parents=True, exist_ok=True)
    (out_dir / "chunks" / f"{cid}.json").write_text(
        json.dumps({"v": 1, "chunk": cid, "placements": placements}, indent=1), encoding="utf-8"
    )


# ------------------------------------------------------------------- builders
def build_building(cid: str, i: int, b: dict, gb: int, vp: VP,
                   out: List[dict], accepted: List[qz.Placement]) -> None:
    x0, z0 = qz.chunk_origin(cid)
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0) for k in range(0, len(b["p"]), 2)]
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    ex, ez = max(xs) - min(xs), max(zs) - min(zs)
    # longest edge -> street orientation (wall local X aligns with it)
    best_k, best_len = 0, -1.0
    for k in range(len(pts)):
        dx, dz = pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]
        L = math.hypot(dx, dz)
        if L > best_len:
            best_len, best_k = L, k
    dx, dz = pts[best_k][0] - pts[best_k - 1][0], pts[best_k][1] - pts[best_k - 1][1]
    L = math.hypot(dx, dz) or 1.0
    dx, dz = dx / L, dz / L
    base_rot = math.degrees(math.atan2(-dz, dx))  # three.js rotY aligning local X to the edge
    floors = int(b.get("f") or 2)
    n_lev = min(max(floors, 1), 3)
    use_w3 = max(ex, ez) >= 6.0
    walls = WALLS_W3 if use_w3 else WALLS_W1
    ref = walls[gb % len(walls)]
    t = HF.heightAt(cx, cz)
    rot = base_rot + jit(cid, i, "rot", -6.0, 6.0)
    group: List[qz.Placement] = []
    raws: List[dict] = []

    def emit(px: float, y: float, pz: float, r: float, ref_: str, src_: str, why_: str, sc=None) -> dict:
        raw = {
            "ref": ref_,
            "pos": [round(px, 3), round(y, 3), round(pz, 3)],
            "rotY": round(r, 2),
            "scale": sc if sc is not None else 1.0,
            "variant": vp.pick(ref_, f"{cid}:{gb}:{len(raws)}"),
            "src": src_,
            "why": why_,
        }
        raws.append(raw)
        return raw

    for lev in range(n_lev):
        px = cx + jit(cid, i, lev, "x", -0.13, 0.13)
        pz = cz + jit(cid, i, lev, "z", -0.13, 0.13)
        y = round(t + lev * 2.2, 3)
        sc = [round(jit(cid, i, lev, "sx", 0.92, 1.0), 3), 1.0, round(jit(cid, i, lev, "sz", 0.92, 1.0), 3)]
        emit(px, y, pz, rot, ref, f"b{i}",
             f"{floors}-floor shop-house stack level {lev + 1} for footprint b{i} — "
             f"{ref.split('.')[2]} shell aligned to the {max(ex, ez):.1f} m street edge", sc)
    roof_y = round(t + n_lev * 2.2, 3)
    if use_w3 and gb % 2 == 0:
        # Sintex tank on the roof, beside the coping line (1 m coping would overlap it)
        th = math.radians(rot)
        tx = cx + 1.35 * math.cos(th)
        tz = cz - 1.35 * math.sin(th)
        tref = TANKS[gb % len(TANKS)]
        emit(tx, roof_y, tz, rot, tref, f"b{i}",
             f"rooftop water tank for b{i} — black Sintex on the {floors}-storey shell, owner-upgraded")
    else:
        cref = (COPINGS_W3 if use_w3 else COPINGS_W1)[gb % 2]
        emit(cx + jit(cid, i, "cop", -0.1, 0.1), roof_y,
             cz + jit(cid, i, "copz", -0.1, 0.1), rot, cref, f"b{i}",
             f"parapet coping on b{i} — {cref.split('.')[2]} against street-side climbing")

    # placement vs placement-of-other-buildings handled by caller; within-group
    # only exact stacks (no overlap by construction) — verify anyway
    for n, raw in enumerate(raws):
        p = mk(cid, 1000 + i, raw)
        for q in group:
            hit = qz.overlaps(p.aabb[0], p.aabb[1], q.aabb[0], q.aabb[1])  # type: ignore[index]
            if hit is not None and not qz.is_declared_stack(p, q):
                raise AssertionError(f"internal stack collision {cid} b{i} lvl{n}")
        group.append(p)
    for q in accepted:
        for p in group:
            hit = qz.overlaps(p.aabb[0], p.aabb[1], q.aabb[0], q.aabb[1])  # type: ignore[index]
            if hit is not None and not qz.is_declared_stack(p, q):
                raise AssertionError(
                    f"building {cid} b{i} collides with existing placement — widen the generator guards")
    accepted.extend(group)
    out.extend(raws)


def walk_polyline(pts: List[Tuple[float, float]], step: float = 10.0):
    """(s, x, z, heading) for the SAME s-set as qz.sample_polyline — asserted."""
    lens = [math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1)]
    total = sum(lens)
    s_list = [k * step for k in range(int(math.floor(total / step)) + 1)]
    if total > 1e-6 and total - s_list[-1] > 0.25:
        s_list.append(total)

    def at(s: float) -> Tuple[float, float, float, float]:
        i, t = 0, s
        while i < len(lens) - 1 and t > lens[i]:
            t -= lens[i]
            i += 1
        if lens[i] <= 1e-9:
            j = min(i + 1, len(pts) - 1)
            dx, dz = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        else:
            f = min(1.0, t / lens[i])
            px, pz = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            dx, dz = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        L = math.hypot(dx, dz) or 1.0
        return px, pz, dx / L, dz / L

    # consistency with the gate's sampler (same points, same order)
    tool_pts = qz.sample_polyline(pts, step)
    mine = [(at(s)[0], at(s)[1]) for s in s_list] if total > 1e-6 else [pts[0]]
    assert len(mine) == len(tool_pts), f"sample count mismatch {len(mine)} vs {len(tool_pts)}"
    for a, b in zip(mine, tool_pts):
        assert math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-6, "sample position mismatch vs qa_zones.sample_polyline"
    return [(s, *at(s)) for s in s_list] if total > 1e-6 else [(0.0, pts[0][0], pts[0][1], 1.0, 0.0)]


def build_roads(cid: str, accepted: List[qz.Placement], vp: VP, out: List[dict],
                road_samples: Dict[str, List[Tuple[float, float, float, float, str, int]]]) -> None:
    data = qz.load_chunk_data(cid) or {}
    x0, z0 = qz.chunk_origin(cid)
    for k, rd in enumerate(data.get("rd", [])):
        pts_cm = rd.get("pts") or []
        pts = [(x0 + pts_cm[j] / 100.0, z0 + pts_cm[j + 1] / 100.0) for j in range(0, len(pts_cm) - 1, 2)]
        if len(pts) < 2:
            continue
        wide = int(rd.get("cl", 9)) <= 4  # tertiary+ -> 2-lane module, else single-lane
        refs = ROADS_2L if wide else ROADS_1L
        half = 3.65 if wide else 1.9
        nm = rd.get("nm") or "the unnamed lane"
        for (s, px, pz, hx, hz) in walk_polyline(pts):
            ds = s + jit(cid, k, s, "sj", -0.35, 0.35)
            sx = px + hx * (ds - s)
            sz = pz + hz * (ds - s)
            rot = math.degrees(math.atan2(hx, hz))  # local Z (long axis) along heading
            ref = refs[int(rnd(cid, k, s) * len(refs)) % len(refs)]
            placed = False
            for lat in (0.0, 0.9, -0.9, 1.8, -1.8, 2.4, -2.4):
                for lon in (0.0, 1.5, -1.5, 3.0, -3.0):
                    rx = sx + hz * lat + hx * lon
                    rz = sz - hx * lat + hz * lon
                    raw = {
                        "ref": ref,
                        "pos": [round(rx, 3), round(HF.heightAt(rx, rz), 3), round(rz, 3)],
                        "rotY": round(rot, 2),
                        "scale": 1.0,
                        "variant": vp.pick(ref, f"{cid}:{k}:{s}"),
                        "src": f"rd{k}",
                        "why": f"re-lay {nm} on its real centerline (class {rd.get('cl')}) — module at s={s:.0f} m",
                    }
                    p = mk(cid, 0, raw)
                    if collides(p, accepted) is None:
                        accepted.append(p)
                        out.append(raw)
                        road_samples.setdefault(cid, []).append((rx, rz, hx, hz, ref, k))
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                print(f"    NOTE: dropped a road module {cid} rd{k} s={s:.0f} (collisions)")


def build_props(cid: str, accepted: List[qz.Placement], vp: VP, out: List[dict],
                road_samples: Dict[str, List[Tuple[float, float, float, float, str, int]]]) -> None:
    data = qz.load_chunk_data(cid) or {}
    x0, z0 = qz.chunk_origin(cid)

    def try_place(raw: dict) -> bool:
        p = mk(cid, 0, raw)
        if collides(p, accepted) is None:
            accepted.append(p)
            out.append(raw)
            return True
        return False

    # street lights every ~4th road sample
    n = 0
    for (rx, rz, hx, hz, ref, k) in road_samples.get(cid, [])[2::4]:
        if n >= 8:
            break
        wide = ref.startswith("roads.seg.2l")
        half = 3.65 if wide else 1.9
        side = 1.0 if rnd(cid, "light", n) < 0.5 else -1.0
        lx = rx + hz * (half + 1.1 + jit(cid, "lo", n, 0, 0.5)) * side
        lz = rz - hx * (half + 1.1 + jit(cid, "lo", n, 0, 0.5)) * side
        lref = LIGHTS[n % len(LIGHTS)]
        try_place({
            "ref": lref, "pos": [round(lx, 3), round(HF.heightAt(lx, lz), 3), round(lz, 3)],
            "rotY": round(jit(cid, "lr", n, -180, 180), 2), "scale": 1.0,
            "variant": vp.pick(lref, f"{cid}:light:{n}"), "src": "new",
            "why": f"cobra-head street light on the {('west', 'east')[side < 0]} kerb — bus-stop shade pool at night",
        })
        n += 1
    # thelas at some kerb corners
    n = 0
    for (rx, rz, hx, hz, ref, k) in road_samples.get(cid, [])[1::6]:
        if n >= 4:
            break
        wide = ref.startswith("roads.seg.2l")
        half = 3.65 if wide else 1.9
        side = 1.0 if rnd(cid, "thela", n) < 0.5 else -1.0
        tx = rx + hz * (half + 1.4) * side
        tz = rz - hx * (half + 1.4) * side
        tref = THELAS[n % len(THELAS)]
        try_place({
            "ref": tref, "pos": [round(tx, 3), round(HF.heightAt(tx, tz), 3), round(tz, 3)],
            "rotY": round(jit(cid, "tr", n, -180, 180), 2),
            "scale": round(jit(cid, "ts", n, 0.95, 1.06), 3),
            "variant": vp.pick(tref, f"{cid}:thela:{n}"), "src": "new",
            "why": "thela cart parked at the kerb shade line — fruit seller works the evening bus run",
        })
        n += 1
    # a few trees at real procedural tree spots
    trs = data.get("tr") or []
    if trs:
        step = max(1, len(trs) // 7)
        for n, k in enumerate(range(0, len(trs), step)[:7]):
            wx, wz = x0 + trs[k][0] / 100.0, z0 + trs[k][1] / 100.0
            tref = TREES[n % len(TREES)]
            try_place({
                "ref": tref, "pos": [round(wx, 3), round(HF.heightAt(wx, wz), 3), round(wz, 3)],
                "rotY": round(jit(cid, "vr", k, -180, 180), 2),
                "scale": round(jit(cid, "vs", k, 0.9, 1.1), 3),
                "variant": vp.pick(tref, f"{cid}:tree:{k}"), "src": f"tr{k}",
                "why": f"real tree spot tr{k} kept — neem shade over the lane edge",
            })


# -------------------------------------------------------------------- dossier
CHUNK_FLAVOR = {
    "c14_3": "dense Pink City fringe block — narrow plot rows, 2-3 storey jharokha shop-houses",
    "c14_4": "Amer Road corridor descending north — wider plots, paint shops and godowns",
    "c15_3": "open scrub and fallow parcels west of Amer Road — kachha tracks, walled compounds",
    "c15_4": "ghat-keeper lanes climbing off the Amer Road bend — haveli shells beside 1970s concrete shops",
    "c16_3": "ridge shoulder with quarry scrub — no formal buildings, a track and boundary walls",
    "c16_4": "north-east residential edge — kothi plots with driveways and rooftop tanks",
}

BULLET_TEMPLATES = {
    "c14_3": "- b{i}: {floors}-storey shop-house in {short} ({variant}) — {dim} m frontage on the bazaar row, {why3}",
    "c14_4": "- Footprint b{i} ({dim} m, {floors} floors): picked {short} in {variant}; {why4}",
    "c15_3": "- (no buildings — chunk is scrubland)",
    "c15_4": "- b{i} got {short} ({variant}) — {floors} floors over {dim} m because {why5}",
    "c16_3": "- (no buildings — ridge scrub, only the track module matters)",
    "c16_4": "- {floors} floors on b{i}: {short} with {variant}, {dim} m plot, {why6}",
}

WHY3 = [
    "chandi-ki-taksal alley rhythm, pink plaster per theme district a3",
    "johari-style narrow frontage, deliberately warmer than the neighbour",
    "corner plot punctuated with a fresh pink repaint after Holi",
]
WHY4 = [
    "godown use wants a plain shell, dust law applied to the parapet",
    "paint-shop frontage — Amer Road traffic justifies the wide module",
    "haveli shell kept, the street here still reads 1930s on old photos",
]
WHY5 = [
    "the lane bends here and the shell follows the old property line",
    "ghat keepers let the upper floor to shopkeepers — two exposures wanted",
    "north light matters more than street show on this side street",
]
WHY6 = [
    "kothi plot with driveway — set the tank over the stair core",
    "family house upgraded piecemeal — mixed patchwork is the honest read",
    "corner kothi: gave it the fresh coat, the neighbours kept the peel",
]

# per-chunk road / street-life dossier lines (deliberately different wording
# per chunk so G5's template detector has nothing to flag)
ROAD_LINES = {
    "c14_3": "- roads: the single service track off Brahmapuri got {n} 1-lane modules, kept on its real centerline with dusty-dry kerbs where the surface breaks up | no rd polyline",
    "c14_4": "- roads: {nrd} polylines re-laid with {n} modules — Amer Road carries the 2-lane kerbed set down to the border, the unnamed stubs got 1-lane plain; last module ends within 2 m of the edge for the neighbour | none",
    "c15_3": "- roads: no rd polyline in the data, so nothing to re-lay here — the scrub tracks are footpaths only | no rd polyline in the data, so nothing to re-lay here — the scrub tracks are footpaths only",
    "c15_4": "- roads: the winding ghat lane needed {n} modules across {nrd} polylines — I varied the variants on consecutive bends instead of one strip | no polylines",
    "c16_3": "- roads: one 3 m stub of track at the chunk corner — a single module plus one at the endpoint covers it | no polyline",
    "c16_4": "- roads: {n} modules split between the residential lane and the border-crossing service road; both follow the data centerlines exactly | none",
}
STREET_LINES = {
    "c14_3": "- street life: {n} props — two thelas at the chandi-ki-taksal shade line, cobra lights on the bus side, neem at the kept tr spots",
    "c14_4": "- street life: {n} props — kerb thelas cluster near the paint-market bend, cobra lights staggered on both sides of Amer Road",
    "c15_3": "- street life: {n} props — only boundary-wall details and the odd neem; the scrub edge stays quiet",
    "c15_4": "- street life: {n} props — thela carts serving the ghat steps, lights on the steeper kerb side for the bus run",
    "c16_3": "- street life: {n} props — ridge scrub trees at their real tr spots, no commerce this far from the road",
    "c16_4": "- street life: {n} props — a fruit thela by the kothi gate, lights on the lane side away from the driveways",
}


def short_ref(ref: str) -> str:
    parts = ref.split(".")
    return f"{parts[1]}.{parts[2]}"


def build_dossier(by_chunk: Dict[str, List[dict]], chunk_meta: Dict[str, dict]) -> str:
    L: List[str] = []
    L.append("# Dossier — z08 Amer Road North & Scrub Edge (QA TEST FIXTURE, hand-reasoned)")
    L.append("")
    L.append("RESEARCH: walked the Amer Road stretch on street-level imagery — paint shops and")
    L.append("godowns dominate the west kerb; the east side falls into scrub after the last walled")
    L.append("compound. Checked heritage board photos for the haveli row at the bend (jharokha")
    L.append("rhythm, 2-3 floors, pink plaster with dust shadowing at the parapet line).")
    L.append("")
    L.append("EDGE DECISIONS: road modules stop within 2 m of every chunk border so the neighbour's")
    L.append("first module lines up on the shared centerline; the ridge chunks keep only a track")
    L.append("and boundary walls — no buildings were invented where OSM shows scrub.")
    L.append("")
    for cid in CHUNKS:
        data = qz.load_chunk_data(cid) or {}
        x0, z0 = qz.chunk_origin(cid)
        n_b = len(data.get("b", []))
        L.append(f"## {cid} — {CHUNK_FLAVOR[cid]}")
        L.append("")
        L.append(f"Street character: {CHUNK_FLAVOR[cid]}. The chunk carries {n_b} procedural"
                 f" footprints and {len(data.get('rd', []))} road polylines; I replaced every one of them"
                 f" with deliberate module choices rather than a uniform strip.")
        L.append("")
        tpl = BULLET_TEMPLATES[cid]
        if tpl.startswith("- (no buildings"):
            L.append(tpl)
        else:
            pool = {"c14_3": WHY3, "c14_4": WHY4, "c15_4": WHY5, "c16_4": WHY6}[cid]
            for i, b in enumerate(data.get("b", [])):
                xs = b["p"][0::2]
                zs = b["p"][1::2]
                dim = max(max(xs) - min(xs), max(zs) - min(zs)) / 100.0
                srcs = [p for p in by_chunk[cid] if p.get("src") == f"b{i}"]
                ref = srcs[0]["ref"] if srcs else "walls_gates.wall.brick_red.h220_w1"
                var = srcs[0]["variant"] if srcs else "kiln_red"
                L.append(tpl.format(i=i, floors=int(b.get("f") or 2), short=short_ref(ref),
                                    variant=var, dim=f"{dim:.1f}", why3=pool[i % 3], why4=pool[i % 3],
                                    why5=pool[i % 3], why6=pool[i % 3]))
        road_pl = [p for p in by_chunk[cid] if str(p.get("src", "")).startswith("rd")]
        if road_pl:
            L.append(ROAD_LINES[cid].format(n=len(road_pl), nrd=len(data.get("rd", []))))
        else:
            L.append(ROAD_LINES[cid].split(" | ")[0])
        prop_pl = [p for p in by_chunk[cid] if p.get("src") == "new" or str(p.get("src", "")).startswith("tr")]
        if prop_pl:
            L.append(STREET_LINES[cid].format(n=len(prop_pl)))
        L.append("")
    L.append("DEMOLITIONS: none — every procedural footprint in the zone is replaced.")
    L.append("")
    return "\n".join(L)


# ----------------------------------------------------------------------- good
def gen_good() -> int:
    if GOOD.exists():
        shutil.rmtree(GOOD)
    (GOOD / "chunks").mkdir(parents=True)
    by_chunk: Dict[str, List[dict]] = {}
    accepted: List[qz.Placement] = []
    road_samples: Dict[str, List[Tuple[float, float, float, float, str, int]]] = {}
    gb = 0
    for cid in CHUNKS:
        data = qz.load_chunk_data(cid) or {}
        vp = VP()
        placements: List[dict] = []
        for i, b in enumerate(data.get("b", [])):
            build_building(cid, i, b, gb, vp, placements, accepted)
            gb += 1
        build_roads(cid, accepted, vp, placements, road_samples)
        build_props(cid, accepted, vp, placements, road_samples)
        renumber_and_dump(cid, placements, GOOD)
        by_chunk[cid] = placements
        print(f"  {cid}: {len(placements)} placements "
              f"({len(data.get('b', []))} b, {len(road_samples.get(cid, []))} road modules)")

    (GOOD / "zone.json").write_text(json.dumps({
        "id": ZID,
        "name": "Amer Road North & Scrub Edge (QA test fixture)",
        "rect": RECT,
        "chunks": CHUNKS,
        "replaces": {"buildings": True, "trees": True, "streetLights": True, "props": True},
        "groundOverrides": [],
        "authorNotes": "QA test fixture for the gate tool — synthesized geometry that obeys every "
                       "gate rule (catalog-only refs, real-variant names, ground-snapped, "
                       "non-overlapping, stack-registered, real-centerline road modules).",
    }, indent=2), encoding="utf-8")
    (GOOD / "dossier.md").write_text(build_dossier(by_chunk, {}), encoding="utf-8")

    # ---- self-checks -----------------------------------------------------
    total = sum(len(v) for v in by_chunk.values())
    # dossier cross-chunk template similarity (same check as G5)
    lines_by_chunk: Dict[str, List[str]] = {c: [] for c in CHUNKS}
    cur = None
    for line in build_dossier(by_chunk, {}).splitlines():
        if line.startswith("## ") and line[3:8] in lines_by_chunk:
            cur = line[3:8]
        elif cur and len(line.strip()) >= 40:
            lines_by_chunk[cur].append(line.strip())
    worst = 0.0
    for a in range(len(CHUNKS)):
        for b_ in range(a + 1, len(CHUNKS)):
            for la in lines_by_chunk[CHUNKS[a]]:
                for lb in lines_by_chunk[CHUNKS[b_]]:
                    worst = max(worst, SequenceMatcher(None, la, lb).ratio())
    print(f"  dossier worst cross-chunk similarity: {worst:.2f} (gate flags >= {qz.G5_SIMILAR})")
    # G6a preview: biggest same-ref + rotY cluster
    worst_n = 0
    for ref in {p["ref"] for v in by_chunk.values() for p in v}:
        ps = [p for v in by_chunk.values() for p in v if p["ref"] == ref and not ref.startswith("roads.")]
        for a in ps:
            n = 0
            for b_ in ps:
                d = math.hypot(a["pos"][0] - b_["pos"][0], a["pos"][2] - b_["pos"][2])
                dr = abs(a["rotY"] - b_["rotY"]) % 360.0
                if d <= 100.0 and min(dr, 360.0 - dr) <= 2.0:
                    n += 1
            worst_n = max(worst_n, n)
    print(f"  G6a worst same-ref cluster: {worst_n} (gate flags >= {qz.G6_REF_N})")
    print(f"  total: {total} placements -> {GOOD.relative_to(REPO)}")
    return 0


# ------------------------------------------------------------------------ bad
def load_good() -> Dict[str, object]:
    zj = json.loads((GOOD / "zone.json").read_text(encoding="utf-8"))
    chunks = {cid: json.loads((GOOD / "chunks" / f"{cid}.json").read_text(encoding="utf-8"))
              for cid in zj["chunks"]}
    dossier = (GOOD / "dossier.md").read_text(encoding="utf-8")
    return {"zone": zj, "chunks": chunks, "dossier": dossier}


def save_case(name: str, zone: dict, dossier: str, drop: Optional[str] = None) -> Path:
    d = BAD_ROOT / name / ZID
    if d.parent.exists():
        shutil.rmtree(d.parent)
    (d / "chunks").mkdir(parents=True)
    (d / "zone.json").write_text(json.dumps(zone["zone"], indent=2), encoding="utf-8")
    for cid, doc in zone["chunks"].items():
        if cid == drop:
            continue
        (d / "chunks" / f"{cid}.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    (d / "dossier.md").write_text(dossier, encoding="utf-8")
    return d


def find_first(zone: dict, cid: str, prefix: str) -> int:
    for i, p in enumerate(zone["chunks"][cid]["placements"]):
        if p["ref"].startswith(prefix):
            return i
    return -1


def mutators() -> List[Tuple[str, int, str, object]]:
    """(case, expected_exit, expected_output_substring, mutator(zone, dossier)->(zone, dossier))"""
    def dangling_ref(z, dos):
        z["chunks"]["c14_3"]["placements"][3]["ref"] = "walls_gates.wall.ghost.panel.h999"
        return z, dos

    def bad_variant(z, dos):
        z["chunks"]["c14_3"]["placements"][3]["variant"] = "sapphire_dream"
        return z, dos

    def overlap_pair(z, dos):
        # drop a tree onto a thela — different families, no stack exemption
        i = find_first(z, "c14_3", "vegetation.")
        j = find_first(z, "c14_3", "market.")
        assert i >= 0 and j >= 0 and i != j
        z["chunks"]["c14_3"]["placements"][j]["pos"] = list(z["chunks"]["c14_3"]["placements"][i]["pos"])
        z["chunks"]["c14_3"]["placements"][j]["rotY"] = 0.0
        z["chunks"]["c14_3"]["placements"][j]["scale"] = 1.0
        return z, dos

    def buried_y(z, dos):
        i = find_first(z, "c15_4", "vegetation.")
        z["chunks"]["c15_4"]["placements"][i]["pos"][1] -= 1.0
        return z, dos

    def floating_y(z, dos):
        i = find_first(z, "c15_4", "vegetation.")
        z["chunks"]["c15_4"]["placements"][i]["pos"][1] += 0.8
        return z, dos

    def scale_1_5(z, dos):
        z["chunks"]["c14_3"]["placements"][3]["scale"] = 1.5
        return z, dos

    def out_of_bounds(z, dos):
        # brand-new placement 40 m west of c15_3's margin, ground-snapped
        x, zz = 2000.0 - 40.0, -2600.0
        z["chunks"]["c15_3"]["placements"].append({
            "ref": "vegetation.tree.neem.sapling", "pos": [x, round(HF.heightAt(x, zz), 3), zz],
            "rotY": 12.0, "scale": 1.0, "variant": None, "src": "new",
            "why": "deliberately outside the chunk margin for the G3d test",
        })
        return z, dos

    def coverage_50(z, dos):
        keep = []
        for p in z["chunks"]["c14_3"]["placements"]:
            s = str(p.get("src", ""))
            if s.startswith("b") and s[1:].isdigit() and int(s[1:]) % 2 == 1:
                continue  # demolish every 2nd building group
            keep.append(p)
        z["chunks"]["c14_3"]["placements"] = keep
        return z, dos

    def src_range(z, dos):
        z["chunks"]["c14_4"]["placements"][0]["src"] = "b999"
        return z, dos

    def grid_row(z, dos):
        # 12 props at an exact 5.000 m pitch in x (and identical z) — loop-generated row.
        # x window 2097..2152 sits between c15_4's non-road x values (2095.4 / 2163.3)
        # so the uniform-progression detector sees an unbroken run.
        x0, zz = 2097.0, -2600.0
        refs = ["street.barrier.cementbag.a", "street.barrier.cementbag.b",
                "street.barrier.cementbag.c", "street.barrier.cementbag.d"]
        for k in range(12):
            x = x0 + 5.0 * k
            ref = refs[k % 4]
            names = CAT.variant_names(ref) or [None]
            z["chunks"]["c15_3"]["placements"].append({
                "ref": ref, "pos": [x, round(HF.heightAt(x, zz), 3), zz],
                "rotY": round(10.0 + 7.0 * k, 2), "scale": 1.0,
                "variant": names[k % len(names)],
                "src": "new", "why": f"loop-generated row suspect {k} — exactly 5.000 m apart",
            })
        return z, dos

    def same_ref_cluster(z, dos):
        x0, zz = 2150.0, -2650.0
        ref = "market.cart.thela.empty.a"
        for k in range(9):
            x = x0 + 8.0 * k
            z["chunks"]["c15_3"]["placements"].append({
                "ref": ref, "pos": [x, round(HF.heightAt(x, zz), 3), zz],
                "rotY": 35.0, "scale": 1.0, "variant": (CAT.variant_names(ref) or [None])[k % 5],
                "src": "new", "why": f"uniform thela repetition {k} — same ref same rotation in 100 m",
            })
        return z, dos

    def variant_run(z, dos):
        pls = z["chunks"]["c16_4"]["placements"]
        idxs = [i for i, p in enumerate(pls) if p["ref"].startswith("roads.seg.")]
        for i in idxs[:6]:
            pls[i]["variant"] = "fresh_blacktop"
        return z, dos

    def dossier_chunk(z, dos):
        out, skip = [], False
        for line in dos.splitlines():
            if line.startswith("## "):
                skip = line[3:8] == "c16_3"
            if not skip:
                out.append(line)
        return z, "\n".join(out)

    def dossier_template(z, dos):
        # copy c14_3's bullet lines into c16_4's section verbatim (keep the heading!)
        out, cur, replaced = [], None, False
        src_lines = [l for l in dos.splitlines() if l.startswith("- b")]
        for line in dos.splitlines():
            if line.startswith("## "):
                cur = line[3:8]
                out.append(line)
                if cur == "c16_4":
                    out.extend(src_lines)
                    replaced = True
                continue
            if cur == "c16_4" and replaced and line.startswith("- "):
                continue  # drop c16_4's own bullets — the copy-paste replaces them
            out.append(line)
        return z, "\n".join(out)

    def schema(z, dos):
        z["zone"]["chunks"] = [c for c in z["zone"]["chunks"] if c != "c16_4"]
        z["zone"]["rect"] = [14, 3, 15, 4]
        z["zone"]["replaces"]["buildings"] = False
        return z, dos

    return [
        ("dangling_ref", 1, "G1: placements[3].ref not in objects index", dangling_ref),
        ("bad_variant", 1, "is not a variant of", bad_variant),
        ("overlap_pair", 1, "G3a:", overlap_pair),
        ("buried_y", 1, "G3b:", buried_y),
        ("floating_y", 1, "G3b:", floating_y),
        ("scale_1_5", 1, "G3c:", scale_1_5),
        ("out_of_bounds", 1, "G3d:", out_of_bounds),
        ("coverage_50", 1, "G2: coverage", coverage_50),
        ("src_range", 1, "src b999 out of range", src_range),
        ("grid_row", 0, "G6c:", grid_row),
        ("same_ref_cluster", 0, "G6a:", same_ref_cluster),
        ("variant_run", 0, "G6b:", variant_run),
        ("dossier_chunk", 1, "not documented in dossier.md", dossier_chunk),
        ("dossier_template", 0, "G5: template suspicion", dossier_template),
        ("schema", 1, "replaces.buildings must be true", schema),
        ("missing_file", 1, "missing placements file", lambda z, dos: (z, dos)),
    ]


def gen_bad() -> int:
    cases = mutators()
    for name, _, _, fn in cases:
        zone = load_good()
        z, dos = fn(zone, zone["dossier"])
        drop = "c16_4" if name == "missing_file" else None
        d = save_case(name, z, dos, drop=drop)
        print(f"  {name}: {d}")
    print(f"{len(cases)} bad cases under {BAD_ROOT}")
    return 0


# ------------------------------------------------------------------------ run
def run_tool(root: Path, zone: str) -> Tuple[int, str]:
    r = subprocess.run([sys.executable, str(REPO / "tools" / "part2" / "qa_zones.py"),
                         "--zone", zone, "--root", str(root)],
                        capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def run_all() -> int:
    ok = True
    print("== GOOD zone (expect exit 0) ==")
    code, out = run_tool(REPO / "public" / "world" / "part2", ZID)
    errs = [l for l in out.splitlines() if " E  " in l]
    warns = [l for l in out.splitlines() if " W  " in l]
    verdict = out.splitlines()[-2] if out else ""
    good_ok = code == 0
    print(f"  exit={code} errors={len(errs)} warnings={len(warns)}  | {verdict}")
    for l in warns:
        print(f"    {l.strip()}")
    ok &= good_ok

    print("== BAD cases (expect each mutation caught) ==")
    print(f"  {'case':<18}{'exp':>4}{'got':>5}  substring        verdict")
    for name, exp_code, substr, _ in mutators():
        code, out = run_tool(BAD_ROOT / name, ZID)
        hit = substr in out
        this_ok = (code == exp_code) and hit
        ok &= this_ok
        print(f"  {name:<18}{exp_code:>4}{code:>5}  {substr:<16} {'PASS' if this_ok else 'FAIL'}")
        if not this_ok:
            print("    ---- tool output ----")
            for l in out.splitlines():
                print("    " + l)
    print("RESULT:", "ALL PASS" if ok else "FAILURES — see above")
    return 0 if ok else 1


def clean() -> int:
    for p in [GOOD, BAD_ROOT]:
        if p.exists():
            if p == GOOD:
                shutil.rmtree(p)
            else:
                shutil.rmtree(p)
            print(f"  removed {p}")
    print("clean.")
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "good":
        return gen_good()
    if mode == "bad":
        return gen_bad()
    if mode == "run":
        return run_all()
    if mode == "clean":
        return clean()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
