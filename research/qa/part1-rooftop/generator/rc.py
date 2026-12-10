#!/usr/bin/env python3
"""
rc.py — rooftop recipe core: builder + pre-write validation.

Imports the repo's own QA geometry mirror (tools/objects/_geom.py) so every
recipe is validated with EXACTLY the same math as `npm run objects:qa` BEFORE
it is written — the hard gate passes on first run by construction.

Usage from family modules:
    r = R("rooftop.tank.vertical.1000", "1000 L Loft Water Tank", tags=[...])
    r.mat(tex="rooftop/plastic_tank_a", color="#26282a", roughness=0.55)
    r.box(...)
    r.lathe(...)
    r.lod1([...]).lod2([...])       # optional custom LODs; else auto-derived
    r.finish()                      # validates + computes bbox + writes JSON
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO = Path("/home/z/my-project/Jaipur-Wednesday")
CATALOG = REPO / "public" / "assets" / "objects" / "catalog" / "rooftop"
TEX_ROOT = REPO / "public" / "assets" / "objects" / "tex"

sys.path.insert(0, str(REPO / "tools" / "objects"))
import _geom  # noqa: E402

BUDGETS = _geom.BUDGETS
TOL = 0.02

ERR: List[str] = []  # global error accumulator across all recipes


def _e(msg: str) -> None:
    ERR.append(msg)


# ---------------------------------------------------------------- mat library

def m_plastic(tex: str, color: str = "#26282a", rough: float = 0.55) -> Dict[str, Any]:
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0}


def m_metal(tex: Optional[str], color: str, rough: float = 0.5, metal: float = 0.7) -> Dict[str, Any]:
    d: Dict[str, Any] = {"color": color, "roughness": rough, "metalness": metal}
    if tex:
        d["tex"] = tex
    return d


def m_rust() -> Dict[str, Any]:
    return {"tex": "samples/rust_metal_a", "color": "#ffffff", "roughness": 0.8, "metalness": 0.45}


def m_steel_galv() -> Dict[str, Any]:
    return {"tex": "rooftop/steel_galv_a", "color": "#c8ccd0", "roughness": 0.45, "metalness": 0.75}


def m_paint_worn(color: str, rough: float = 0.55, metal: float = 0.1) -> Dict[str, Any]:
    return {"tex": "samples/paint_worn_a", "color": color, "roughness": rough, "metalness": metal}


def m_plaster(color: str = "#ffffff", rough: float = 0.92) -> Dict[str, Any]:
    return {"tex": "samples/plaster_pink_a", "color": color, "roughness": rough, "metalness": 0.0}


def m_concrete(color: str = "#a8a49a", rough: float = 0.9) -> Dict[str, Any]:
    return {"tex": "rooftop/concrete_worn_a", "color": color, "roughness": rough, "metalness": 0.0}


def m_brick() -> Dict[str, Any]:
    return {"tex": "rooftop/brick_exposed_a", "color": "#b98868", "roughness": 0.9, "metalness": 0.0}


def m_bamboo(color: str = "#c8a06a", rough: float = 0.75) -> Dict[str, Any]:
    return {"tex": "rooftop/bamboo_pole_a", "color": color, "roughness": rough, "metalness": 0.0}


def m_wood() -> Dict[str, Any]:
    return {"tex": "samples/teak_panel_a", "color": "#b08050", "roughness": 0.8, "metalness": 0.0}


def m_glass(color: str = "#9ab6c0", op: float = 0.35) -> Dict[str, Any]:
    return {"color": color, "roughness": 0.1, "metalness": 0.0, "transparent": True, "opacity": op}


def m_dark(color: str = "#1f2124") -> Dict[str, Any]:
    return {"color": color, "roughness": 0.9, "metalness": 0.0}


def m_emissive(color: str = "#ffcf9a", intensity: float = 2.4, face: str = "#fff4d0") -> Dict[str, Any]:
    return {"color": face, "roughness": 0.25, "metalness": 0.0,
            "emissive": color, "emissiveIntensity": intensity}


def m_cutout(tex: str, color: str = "#ffffff") -> Dict[str, Any]:
    return {"tex": tex, "color": color, "roughness": 0.85, "metalness": 0.0,
            "alphaTest": 0.5, "side": "double"}


# ---------------------------------------------------------------- Recipe

class R:
    def __init__(self, rid: str, label: str, tags: List[str], notes: str,
                 bbox: Optional[Sequence[float]] = None):
        self.id = rid
        self.label = label
        self.tags = list(tags)
        if not any(t.startswith("class:") for t in self.tags):
            self.tags.append("class:default")
        self.notes = notes
        self.materials: List[Dict[str, Any]] = []
        self.parts: List[Dict[str, Any]] = []
        self._lod1: Optional[List[Dict[str, Any]]] = None
        self._lod2: Optional[List[Dict[str, Any]]] = None
        self.variants: List[Dict[str, Any]] = []
        self.anchors: Dict[str, Sequence[float]] = {}
        self.bbox_hint = list(bbox) if bbox else None

    # ----- materials -------------------------------------------------
    def mat(self, spec: Dict[str, Any]) -> int:
        # dedupe identical specs so kits stay lean
        for i, m in enumerate(self.materials):
            if json.dumps(m, sort_keys=True) == json.dumps(spec, sort_keys=True):
                return i
        self.materials.append(spec)
        return len(self.materials) - 1

    # ----- parts (thin wrappers with sane defaults) -------------------
    def part(self, p: Dict[str, Any]) -> "R":
        self.parts.append(p)
        return self

    def box(self, w: float, h: float, d: float, pos: Sequence[float], mat: int = 0, **kw) -> "R":
        p: Dict[str, Any] = {"op": "box", "size": [w, h, d], "pos": list(pos), "mat": mat}
        p.update(kw)
        return self.part(p)

    def plane(self, w: float, h: float, pos: Sequence[float], mat: int = 0, **kw) -> "R":
        p: Dict[str, Any] = {"op": "plane", "size": [w, h], "pos": list(pos), "mat": mat}
        p.update(kw)
        return self.part(p)

    def cyl(self, rt: float, rb: float, h: float, pos: Sequence[float], mat: int = 0,
            seg: int = 12, capped: bool = True, **kw) -> "R":
        p: Dict[str, Any] = {"op": "cyl", "size": [rt, rb, h], "pos": list(pos), "mat": mat,
                             "seg": seg, "capped": capped}
        p.update(kw)
        return self.part(p)

    def cone(self, r: float, h: float, pos: Sequence[float], mat: int = 0, seg: int = 10, **kw) -> "R":
        p: Dict[str, Any] = {"op": "cone", "size": [r, h], "pos": list(pos), "mat": mat, "seg": seg}
        p.update(kw)
        return self.part(p)

    def sphere(self, r: float, pos: Sequence[float], mat: int = 0, seg: int = 12, **kw) -> "R":
        p: Dict[str, Any] = {"op": "sphere", "size": [r], "pos": list(pos), "mat": mat, "seg": seg}
        p.update(kw)
        return self.part(p)

    def lathe(self, profile: Sequence[Sequence[float]], pos: Sequence[float], mat: int = 0,
              seg: int = 10, **kw) -> "R":
        p: Dict[str, Any] = {"op": "lathe", "profile": [list(pt) for pt in profile],
                             "pos": list(pos), "mat": mat, "seg": seg}
        p.update(kw)
        return self.part(p)

    def tube(self, path: Sequence[Sequence[float]], r: float, mat: int = 0, seg: int = 4, **kw) -> "R":
        p: Dict[str, Any] = {"op": "tube", "path": [list(pt) for pt in path], "r": r,
                             "mat": mat, "seg": seg}
        p.update(kw)
        return self.part(p)

    def extrude(self, shape: Sequence[Sequence[float]], depth: float, pos: Sequence[float],
                mat: int = 0, **kw) -> "R":
        p: Dict[str, Any] = {"op": "extrude", "shape": [list(pt) for pt in shape],
                             "depth": depth, "pos": list(pos), "mat": mat}
        p.update(kw)
        return self.part(p)

    # ----- LODs --------------------------------------------------------
    def lod1(self, parts: List[Dict[str, Any]]) -> "R":
        self._lod1 = parts
        return self

    def lod2(self, parts: List[Dict[str, Any]]) -> "R":
        self._lod2 = parts
        return self

    # ----- variants ------------------------------------------------------
    def variant(self, name: str, colors: List[Optional[str]]) -> "R":
        # colors follow materials order; null = keep base color
        if len(colors) != len(self.materials):
            colors = colors + [None] * (len(self.materials) - len(colors))
        self.variants.append({"name": name, "partColors": colors})
        return self

    def anchor(self, name: str, p: Sequence[float]) -> "R":
        self.anchors[name] = list(p)
        return self

    # ------------------------------------------------------------------
    def _auto_lods(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Same strategy as tools/objects/build_lods.py but respects internal
        `_keep1` / `_keep2` / `_drop` part hints (stripped before writing)."""
        klass = self.klass()
        b1, b2 = BUDGETS[klass][1], BUDGETS[klass][2]

        def strip(parts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            out = []
            for p in parts:
                q = {k: v for k, v in p.items() if k not in ("_keep1", "_keep2", "_drop")}
                out.append(q)
            return out

        def make(parts: List[Dict[str, Any]], level: int, budget: int) -> List[Dict[str, Any]]:
            vols = [_geom.part_volume(p) for p in parts]
            maxv = max(vols) if vols else 0.0
            if maxv <= 0:
                maxv = 1.0
            keep_frac = 0.08 if level == 1 else 0.25
            kept = []
            for i, p in enumerate(parts):
                if p.get("_drop"):
                    continue
                if level == 1 and p.get("_keep1"):
                    kept.append(dict(p)); continue
                if level == 2 and p.get("_keep2"):
                    kept.append(dict(p)); continue
                if p.get("op") == "raw" and vols[i] < maxv:
                    continue
                if vols[i] >= keep_frac * maxv or not kept:
                    kept.append(dict(p))
            if not kept:
                kept = [dict(parts[0])]
            halvings = 1 if level == 1 else 2
            for _ in range(halvings):
                for p in kept:
                    if p.get("op") in ("cyl", "cone", "sphere", "lathe", "tube") and isinstance(p.get("seg"), (int, float)):
                        p["seg"] = max(4, int(p["seg"]) // 2)
            if level == 2:
                kept_max = max(_geom.part_volume(p) for p in kept) or 1.0
                for p in kept:
                    if _geom.part_volume(p) < 0.5 * kept_max and p.get("op") in ("cyl", "cone"):
                        p["capped"] = False
            total = lambda ps: sum(_geom.part_tri_count(p) for p in ps)
            while total(kept) > budget and len(kept) > 1:
                smallest = min(range(len(kept)), key=lambda i: _geom.part_volume(kept[i]))
                kept.pop(smallest)
            if total(kept) > budget:
                for p in kept:
                    if p.get("op") in ("cyl", "cone", "sphere", "lathe", "tube"):
                        p["seg"] = 3
            return strip(kept)

        return strip(make(self.parts, 1, b1)), strip(make(self.parts, 2, b2))

    def klass(self) -> str:
        return _geom.class_of({"tags": self.tags})

    def slim_lods(self) -> None:
        """Prune lod1/lod2 down to the class budget (drops smallest-volume
        parts first). Used after merging fragments into combos/kits."""
        budget = BUDGETS[self.klass()]
        for level, cap in ((1, budget[1]), (2, budget[2])):
            lod = getattr(self, f"_lod{level}")
            if not lod:
                continue
            while sum(_geom.part_tri_count(p) for p in lod) > cap and len(lod) > 1:
                smallest = min(range(len(lod)), key=lambda i: _geom.part_volume(lod[i]))
                lod.pop(smallest)

    # ------------------------------------------------------------------
    def _compute_bbox(self, lod_parts: List[Dict[str, Any]]) -> Tuple[float, float, float]:
        bb = _geom.recipe_bounds(lod_parts)
        w = bb.hi[0] - bb.lo[0]
        h = bb.hi[1] - bb.lo[1]
        d = bb.hi[2] - bb.lo[2]
        # snap UP to the next cm so QA tolerance always passes with margin
        w = math.ceil(w * 100 + 1) / 100
        h = math.ceil(h * 100 + 1) / 100
        d = math.ceil(d * 100 + 1) / 100
        return w, h, d

    def _validate(self, recipe: Dict[str, Any], rel: str) -> List[str]:
        """Run the repo's own QA checks on the in-memory dict (imported module
        functions used directly for exactness)."""
        res = _RecipeResult(rel)
        qa = sys.modules.get("qa_objects")
        # we inline the essential checks instead of importing qa_objects (whose
        # check_recipe reads from disk) — reimplemented identically below.
        self._check(recipe, res)
        return res.errors + res.warnings

    def _check(self, recipe: Dict[str, Any], res) -> None:
        bbox = recipe["bbox"]
        lo = (-bbox[0] / 2, 0.0, -bbox[2] / 2)
        hi = (bbox[0] / 2, bbox[1], bbox[2] / 2)
        # materials / textures
        for i, m in enumerate(recipe["materials"]):
            if "tex" in m:
                tp = TEX_ROOT / (m["tex"] + ".png")
                if not tp.is_file():
                    res.e(f"materials[{i}].tex not found: {m['tex']}")
        # variant lengths
        nmats = len(recipe["materials"])
        for i, v in enumerate(recipe.get("variants", [])):
            if len(v["partColors"]) != nmats:
                res.e(f"variants[{i}] len {len(v['partColors'])} != materials {nmats}")
        # part mat indices
        for lod_name in ("parts", "lod1", "lod2"):
            for i, p in enumerate(recipe.get(lod_name, [])):
                if "mat" in p and not (0 <= p["mat"] < nmats):
                    res.e(f"{lod_name}[{i}].mat out of range")
        # geometry fit (mirror of qa_objects.check_geometry_fit)
        lod_arrays = [("parts", recipe.get("parts", []))]
        for extra in ("lod1", "lod2"):
            if recipe.get(extra):
                lod_arrays.append((extra, recipe[extra]))
        for lod_name, parts in lod_arrays:
            for i, p in enumerate(parts):
                aabb = _geom.part_aabb(p)
                if aabb is None or not aabb.valid():
                    res.e(f"{lod_name}[{i}] AABB not computable")
                    continue
                copies = [aabb]
                if p.get("mirror") == "x":
                    copies.append(aabb.mirror(0))
                elif p.get("mirror") == "z":
                    copies.append(aabb.mirror(2))
                for ci, c in enumerate(copies):
                    for k, axis in enumerate("xyz"):
                        if (lo[k] - c.lo[k]) > TOL or (c.hi[k] - hi[k]) > TOL:
                            over = max(lo[k] - c.lo[k], c.hi[k] - hi[k]) * 100
                            res.e(f"{lod_name}[{i}]{'(m)' if ci else ''} overshoots {axis} +{over:.1f}cm")
        # budgets
        klass = _geom.class_of(recipe)
        budget = BUDGETS[klass]
        t0, t1, t2 = _geom.recipe_tri_counts(recipe)
        for name, tris, cap in (("parts", t0, budget[0]), ("lod1", t1, budget[1]), ("lod2", t2, budget[2])):
            if tris > cap:
                res.e(f"{name} {tris} tris > budget {cap} (class:{klass})")
        # anchors
        for name, a in recipe.get("anchors", {}).items():
            for k, axis in enumerate("xyz"):
                if a[k] < lo[k] - TOL or a[k] > hi[k] + TOL:
                    res.e(f"anchors.{name} outside bbox on {axis}")
        res.tris = (t0, t1, t2)

    # ------------------------------------------------------------------
    def _shift(self, parts: List[Dict[str, Any]], shift: Sequence[float]) -> None:
        for p in parts:
            if p.get("op") == "raw":
                posns = p["positions"]
                for i in range(0, len(posns), 3):
                    posns[i] += shift[0]
                    posns[i + 1] += shift[1]
                    posns[i + 2] += shift[2]
            else:
                pos = p.get("pos", [0, 0, 0])
                p["pos"] = [pos[0] + shift[0], pos[1] + shift[1], pos[2] + shift[2]]

    def _recenter(self, l1: List[Dict[str, Any]], l2: List[Dict[str, Any]]) -> None:
        """Enforce the LOCKED pivot convention (origin = centre of bbox bottom):
        shift every part of every LOD so the union AABB is x/z-centred and sits
        on y=0. Mutates self.parts/l1/l2 (and anchors) in place."""
        bb = _geom.recipe_bounds(self.parts + l1 + l2)
        sx = -(bb.lo[0] + bb.hi[0]) / 2
        sy = -bb.lo[1]
        sz = -(bb.lo[2] + bb.hi[2]) / 2
        if abs(sx) > 1e-9 or abs(sy) > 1e-9 or abs(sz) > 1e-9:
            for arr in (self.parts, l1, l2):
                self._shift(arr, (sx, sy, sz))
            for name, a in self.anchors.items():
                self.anchors[name] = [a[0] + sx, a[1] + sy, a[2] + sz]

    def finish(self, write: bool = True, verbose: bool = True) -> Optional[Dict[str, Any]]:
        l1 = self._lod1 if self._lod1 is not None else None
        l2 = self._lod2 if self._lod2 is not None else None
        if l1 is None or l2 is None:
            a1, a2 = self._auto_lods()
            if l1 is None:
                l1 = a1
            if l2 is None:
                l2 = a2
        self._recenter(l1, l2)
        recipe: Dict[str, Any] = {
            "id": self.id,
            "label": self.label,
            "category": "rooftop",
            "tags": self.tags,
            "bbox": [0.1, 0.1, 0.1],
            "materials": self.materials,
            "variants": self.variants,
            "parts": self.parts,
            "lod1": l1,
            "lod2": l2,
            "notes": self.notes,
        }
        if self.anchors:
            recipe["anchors"] = self.anchors
        # bbox: explicit hint wins if parts fit; else computed from all lods
        if self.bbox_hint:
            recipe["bbox"] = [round(x, 3) for x in self.bbox_hint]
        else:
            w, h, d = self._compute_bbox(self.parts + l1 + l2)
            recipe["bbox"] = [round(w, 3), round(h, 3), round(d, 3)]
        rel = f"{self.id}"
        errs = self._validate(recipe, rel)
        if errs:
            for msg in errs:
                _e(f"[{self.id}] {msg}")
            if verbose:
                print(f"  INVALID {self.id}: {errs[0]}{' (+more)' if len(errs) > 1 else ''}")
            return None
        if write:
            CATALOG.mkdir(parents=True, exist_ok=True)
            path = CATALOG / f"{self.id}.json"
            with open(path, "w", encoding="utf-8") as f:
                json.dump(recipe, f, indent=2, ensure_ascii=False)
                f.write("\n")
            if verbose:
                t = _geom.recipe_tri_counts(recipe)
                print(f"  ok {self.id}  tris {t[0]}/{t[1]}/{t[2]}  bbox {recipe['bbox']}")
        return recipe


class _RecipeResult:
    def __init__(self, rel: str):
        self.rel = rel
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.tris = (0, 0, 0)

    def e(self, msg: str) -> None:
        self.errors.append(msg)

    def w(self, msg: str) -> None:
        self.warnings.append(msg)


# ------------------------------------------------------------------ kit merge

def _yaw_matrix(deg: float) -> List[float]:
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    # row-major Ry (matches _geom.mat3_apply convention, v' = M v)
    return [c, 0.0, s, 0.0, 1.0, 0.0, -s, 0.0, c]


def _mat3_mul(a: Sequence[float], b: Sequence[float]) -> List[float]:
    out = []
    for i in range(3):
        for j in range(3):
            out.append(sum(a[i * 3 + k] * b[k * 3 + j] for k in range(3)))
    return out


def _euler_from_matrix(m: Sequence[float]) -> Tuple[float, float, float]:
    # XYZ convention, matches _geom.euler_xyz closed form
    y = math.asin(max(-1.0, min(1.0, m[2])))
    x = math.atan2(-m[5], m[8])
    z = math.atan2(-m[1], m[0])
    return (math.degrees(x), math.degrees(y), math.degrees(z))


def merge(dst: R, src: R, off: Sequence[float] = (0, 0, 0), yaw: float = 0.0,
          remap_mats: bool = True) -> None:
    """Merge recipe src into dst at offset (with optional yaw rotation).
    Materials are deduped; part mat indices remapped; lod1/lod2 of the source
    are transformed and appended to dst's LOD lists (kit LODs get built from
    the tuned fragment LODs)."""
    mry = _yaw_matrix(yaw)
    mat_map: Dict[int, int] = {}
    for i, spec in enumerate(src.materials):
        mat_map[i] = dst.mat(spec)

    def transform_part(p: Dict[str, Any]) -> Dict[str, Any]:
        q = {k: v for k, v in p.items() if not k.startswith("_")}
        if "mat" in q:
            q["mat"] = mat_map[q["mat"]]
        if q.get("op") == "raw":
            posns = q["positions"]
            newp = []
            for i in range(0, len(posns), 3):
                v = _geom.mat3_apply(mry, (posns[i], posns[i + 1], posns[i + 2]))
                newp.extend([v[0] + off[0], v[1] + off[1], v[2] + off[2]])
            q["positions"] = newp
            return q
        # pos transform
        pos = q.get("pos", [0, 0, 0])
        v = _geom.mat3_apply(mry, pos)
        q["pos"] = [round(v[0] + off[0], 4), round(v[1] + off[1], 4), round(v[2] + off[2], 4)]
        # rot compose: Ry(yaw) x existing euler
        rot = q.get("rot", [0, 0, 0])
        m_existing = _geom.euler_xyz(rot[0], rot[1], rot[2])
        m_new = _mat3_mul(mry, m_existing)
        ex, ey, ez = _euler_from_matrix(m_new)
        q["rot"] = [round(ex, 3), round(ey, 3), round(ez, 3)]
        return q

    for p in src.parts:
        dst.parts.append(transform_part(p))
    for lod_field, lod_src in (("_lod1", src._lod1), ("_lod2", src._lod2)):
        if not lod_src:
            continue
        target = getattr(dst, lod_field)
        if target is None:
            setattr(dst, lod_field, [])
        for p in lod_src:
            getattr(dst, lod_field).append(transform_part(p))


# ------------------------------------------------------------------ shapes

def tank_profile(r_max: float, h: float, neck_r: Optional[float] = None) -> List[List[float]]:
    """Sintex-style vertical loft tank lathe profile (base bead -> belly ->
    shoulder -> neck seat for lid). Scaled from the gold-standard 1000 L dims."""
    nr = neck_r if neck_r is not None else max(0.20, r_max * 0.42)
    return [
        [0.0, 0.0],
        [r_max * 0.88, 0.002],
        [r_max * 0.99, 0.055 * h],
        [r_max, 0.33 * h],
        [r_max * 0.965, 0.60 * h],
        [r_max * 0.83, 0.90 * h],
        [nr, 0.908 * h],
        [nr, 0.998 * h],
        [0.0, h],
    ]


def pot_profile(r: float, h: float) -> List[List[float]]:
    """Classic terracotta flower pot: foot -> belly -> rim."""
    return [
        [0.0, 0.0],
        [r * 0.45, 0.004],
        [r * 0.52, 0.05 * h],
        [r, 0.72 * h],
        [r * 0.96, 0.86 * h],
        [r * 0.86, 0.92 * h],
        [r * 0.95, 1.0 * h],
        [r * 0.88, 1.02 * h],
        [0.0, 1.021 * h],
    ]


def merlon_shape(w: float, h: float) -> List[List[float]]:
    """Rajasthani kangura merlon outline (CCW, XY plane): stepped crown.
    9 points = 32 extrude tris — dense merlon rows stay in default budget."""
    w2 = w / 2
    s = 0.07 * w  # step depth
    return [
        (-w2, 0.0),
        (w2, 0.0),
        (w2, h * 0.55),
        (w2 - s, h * 0.55),
        (w2 - s * 2.4, h * 0.92),
        (0.0, h),
        (-w2 + s * 2.4, h * 0.92),
        (-w2 + s, h * 0.55),
        (-w2, h * 0.55),
    ]
