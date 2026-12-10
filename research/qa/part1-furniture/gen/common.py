#!/usr/bin/env python3
"""
common.py — W7 furniture recipe generator framework.

Every furniture object is authored here as parametric python, then rendered to
a JSON recipe that mirrors the gold-standard samples:
  * bbox is COMPUTED from the exact union AABB of all parts (tools/objects/
    _geom.py — the same math qa_objects.py uses), rounded UP to whole cm, so
    the bbox promise is always honest and QA bbox checks always pass.
  * lod1/lod2 are authored explicitly per archetype (silhouette-preserving),
    never left to the auto-LOD dropper.
  * triangle budgets are asserted at generation time (fail loud, not in QA).
  * variants come from real Indian furniture palettes (Jaipur pink, indigo,
    marigold, chuna white, rust, teal, mustard ...).

Run:  python3 research/qa/part1-furniture/gen/generate_all.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "tools" / "objects"))
import _geom  # noqa: E402

CAT = "furniture"
OUT_DIR = REPO / "public" / "assets" / "objects" / "catalog" / CAT

BUDGETS = {"default": (350, 140, 60), "detail": (1200, 450, 180),
           "hero": (3000, 1000, 350), "vegetation": (800, 300, 100)}


# ------------------------------------------------------------- part builders
def box(w: float, h: float, d: float, pos=(0, 0, 0), mat: int = 0, rot=None,
        mirror=None, uv=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "box", "size": [w, h, d], "pos": list(pos), "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if uv: p["uv"] = uv
    return p


def plane(w: float, h: float, pos=(0, 0, 0), mat: int = 0, rot=None,
          mirror=None, uv=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "plane", "size": [w, h], "pos": list(pos), "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if uv: p["uv"] = uv
    return p


def cyl(rt: float, rb: float, h: float, pos=(0, 0, 0), mat: int = 0, seg=8,
        rot=None, mirror=None, capped=True, smooth=True, uv=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "cyl", "size": [rt, rb, h], "pos": list(pos),
                         "seg": seg, "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if not capped: p["capped"] = False
    if not smooth: p["smooth"] = False
    if uv: p["uv"] = uv
    return p


def cone(r: float, h: float, pos=(0, 0, 0), mat: int = 0, seg=8, rot=None,
         mirror=None, capped=True) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "cone", "size": [r, h], "pos": list(pos), "seg": seg, "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if not capped: p["capped"] = False
    return p


def sphere(r: float, pos=(0, 0, 0), mat: int = 0, seg=8, mirror=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "sphere", "size": [r], "pos": list(pos), "seg": seg, "mat": mat}
    if mirror: p["mirror"] = mirror
    return p


def lathe(profile: Sequence[Tuple[float, float]], pos=(0, 0, 0), mat: int = 0,
          seg=8, rot=None, mirror=None, uv=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "lathe", "profile": [[r, y] for r, y in profile],
                         "pos": list(pos), "seg": seg, "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if uv: p["uv"] = uv
    return p


def extrude(shape: Sequence[Tuple[float, float]], depth: float, pos=(0, 0, 0),
            mat: int = 0, rot=None, mirror=None, bevel=False) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "extrude", "shape": [[x, y] for x, y in shape],
                         "depth": depth, "pos": list(pos), "mat": mat}
    if rot: p["rot"] = list(rot)
    if mirror: p["mirror"] = mirror
    if bevel: p["bevel"] = True
    return p


def tube(path: Sequence[Tuple[float, float, float]], r: float, mat: int = 0,
         seg=4, pos=None, mirror=None) -> Dict[str, Any]:
    p: Dict[str, Any] = {"op": "tube", "path": [[x, y, z] for x, y, z in path],
                         "r": r, "seg": seg, "mat": mat}
    if pos: p["pos"] = list(pos)
    if mirror: p["mirror"] = mirror
    return p


def mx(p: Dict[str, Any]) -> Dict[str, Any]:
    """mirror this part across x=0 (author one side, get both)."""
    p["mirror"] = "x"
    return p


# ------------------------------------------------------------------ materials
def M(tex: Optional[str] = None, color: str = "#ffffff", roughness: float = 0.85,
      metalness: float = 0.0, **kw) -> Dict[str, Any]:
    m: Dict[str, Any] = {"color": color, "roughness": roughness, "metalness": metalness}
    if tex: m["tex"] = tex
    m.update(kw)
    return m


def V(name: str, *colors: Optional[str]) -> Dict[str, Any]:
    return {"name": name, "partColors": list(colors)}


# ------------------------------------------------------------------- palettes
JAIPUR = {
    "jaipur_pink": "#d97b8f", "pink_light": "#e8a0ac", "marigold": "#d9a521",
    "indigo": "#33527a", "indigo_light": "#3f4c74", "chuna": "#e8e2d0",
    "rust": "#8a4a2e", "teal": "#3f7f86", "mustard": "#c9973a",
    "sage": "#6f7a58", "brick": "#8a3a34", "maroon": "#7a2e2e",
    "grey_steel": "#9aa0a3", "battleship": "#8b939a", "walnut": "#5a3a22",
    "sheesham": "#6e4226", "black": "#1f1f1f", "white": "#e8e8e0",
}

# common upholstery variant palettes (index 0 = main fabric slot)
FABRIC_VARIANTS = [
    V("mustard", "#c9973a"), V("indigo", "#3f4c74"), V("brick", "#8a3a34"),
    V("sage", "#6f7a58"), V("jaipur_pink", "#d97b8f"),
]
LEATHER_VARIANTS = [
    V("black", "#2a2a2c"), V("oxblood", "#5a2626"), V("tan", "#8a6a42"),
    V("navy", "#2c3a52"),
]
PAINTED_WOOD_VARIANTS = [
    V("teal", "#3f7f86"), V("maroon", "#7a2e2e"), V("jaipur_pink", "#d97b8f"),
    V("indigo", "#33527a"), V("chuna_white", "#e8e2d0"), V("mustard", "#c9973a"),
]
STEEL_ALMIRAH_VARIANTS = [
    V("battleship", "#8b939a"), V("grey", "#9aa0a3"), V("sky", "#7d98a8"),
    V("maroon", "#7a2e2e"), V("teal", "#3f7f86"), V("cream", "#d9d2c0"),
]
MONOBLOCK_COLORS = [
    V("red", "#c0392b"), V("blue", "#2e5a8f"), V("green", "#3f7a4a"),
    V("white", "#e8e2d0"), V("yellow", "#d9a521"), V("pink", "#d97b8f"),
]


def pad_variants(variants: List[Dict[str, Any]], nmats: int,
                 pad_with: Optional[str] = None) -> List[Dict[str, Any]]:
    """Extend each variant's partColors to nmats entries (None = keep material default)."""
    out = []
    for v in variants:
        pc = list(v["partColors"])
        while len(pc) < nmats:
            pc.append(None)
        out.append({"name": v["name"], "partColors": pc})
    return out


# -------------------------------------------------------------------- recipe
class Recipe:
    def __init__(self, rid: str, label: str, tags: List[str], notes: str,
                 klass: str = "default"):
        self.id = rid
        self.label = label
        self.tags = tags + [f"class:{klass}"]
        self.notes = notes
        self.klass = klass
        self.materials: List[Dict[str, Any]] = []
        self.variants: List[Dict[str, Any]] = []
        self.parts: List[Dict[str, Any]] = []
        self.lod1: List[Dict[str, Any]] = []
        self.lod2: List[Dict[str, Any]] = []
        self.anchors: Dict[str, List[float]] = {}

    def m(self, mat: Dict[str, Any]) -> int:
        self.materials.append(mat)
        return len(self.materials) - 1

    def add(self, *parts: Dict[str, Any]) -> "Recipe":
        self.parts.extend(parts)
        return self

    def lod(self, l1: List[Dict[str, Any]], l2: List[Dict[str, Any]]) -> "Recipe":
        self.lod1, self.lod2 = l1, l2
        return self

    # -- validation + serialization -----------------------------------------
    def _check(self) -> None:
        nmats = len(self.materials)
        assert nmats >= 1, f"{self.id}: no materials"
        for arr, name, budget_i in ((self.parts, "parts", 0), (self.lod1, "lod1", 1),
                                    (self.lod2, "lod2", 2)):
            for i, p in enumerate(arr):
                assert p.get("mat", 0) < nmats, f"{self.id} {name}[{i}]: mat out of range"
            tris = _geom.parts_tri_count(arr)
            cap = BUDGETS[self.klass][budget_i]
            assert tris <= cap, f"{self.id}: {name} {tris} tris > budget {cap} ({self.klass})"
        assert self.lod1 and self.lod2, f"{self.id}: lod1/lod2 must be authored"
        for v in self.variants:
            assert len(v["partColors"]) == nmats, \
                f"{self.id}: variant {v['name']} has {len(v['partColors'])} colors, need {nmats}"

    def _bbox(self) -> List[float]:
        # bbox is a promise: parts AND lod1 AND lod2 must all fit inside it
        bb = _geom.recipe_bounds(self.parts)
        for arr in (self.lod1, self.lod2):
            bb.add(_geom.recipe_bounds(arr))
        assert bb.valid(), f"{self.id}: empty geometry"
        assert bb.lo[1] > -0.006, f"{self.id}: geometry {bb.lo[1]*100:.1f}cm below floor"

        def up_cm(x: float) -> float:
            return math.ceil(round(x * 100, 6)) / 100.0

        W = up_cm(2 * max(abs(bb.lo[0]), abs(bb.hi[0])))
        D = up_cm(2 * max(abs(bb.lo[2]), abs(bb.hi[2])))
        H = up_cm(bb.hi[1])
        return [max(W, 0.01), max(H, 0.01), max(D, 0.01)]

    def build(self) -> Dict[str, Any]:
        self._check()
        out: Dict[str, Any] = {
            "id": self.id, "label": self.label, "category": CAT,
            "tags": self.tags, "bbox": self._bbox(),
            "materials": self.materials, "variants": self.variants,
            "parts": self.parts, "lod1": self.lod1, "lod2": self.lod2,
        }
        if self.anchors:
            out["anchors"] = self.anchors
        out["notes"] = self.notes
        return out


_WRITTEN: List[str] = []


def write(recipes: List[Recipe], verbose: bool = True) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for r in recipes:
        data = r.build()
        path = OUT_DIR / f"{r.id}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        _WRITTEN.append(r.id)
        if verbose:
            t = (_geom.parts_tri_count(r.parts), _geom.parts_tri_count(r.lod1),
                 _geom.parts_tri_count(r.lod2))
            print(f"  {r.id:48s} bbox {data['bbox']}  tris {t[0]}/{t[1]}/{t[2]}")


# ------------------------------------------------- shared material libraries
# (tex ids reference public/assets/objects/tex/…; samples/* reused deliberately)
TEX = {
    "teak_a": "samples/teak_panel_a",        # carved/wild teak
    "teak_b": "samples/teak_panel_b",        # smoother teak (sofa legs sample)
    "teak_aged": "furniture/teak_aged_a",    # weathered bed-frame teak
    "rosewood": "furniture/rosewood_polish_a",
    "leather": "furniture/leatherette_worn_a",
    "cane": "furniture/cane_weave_a",
    "marble": "furniture/marble_makrana_a",
    "scuff": "furniture/metal_scuff_a",      # painted steel w/ scuffs
    "quilt": "furniture/mattress_quilt_a",
    "tick": "furniture/mattress_tick_a",
    "bedsheet": "furniture/bedsheet_floral_a",
    "razai": "furniture/razai_print_a",
    "carpet_wool": "furniture/carpet_wool_a",
    "curtain": "furniture/curtain_fabric_a",
    "jute": "furniture/jute_weave_a",
    "velvet": "furniture/velvet_a",
    "brass": "furniture/brass_patina_a",
    "wicker": "furniture/wicker_rattan_a",
    "ply": "furniture/plywood_a",
    "fabric": "samples/fabric_weave_a",
    "paint_worn": "samples/paint_worn_a",
    "rust": "samples/rust_metal_a",
    "plastic_worn": "samples/plastic_worn_a",
    "steel_brush": "samples/steel_brush_a",
    "art": "samples/miniature_painting_a",
    "books": "furniture/book_rows_a",
    "dhurrie_stripe": "furniture/dhurrie_stripe_a",
    "dhurrie_diamond": "furniture/dhurrie_diamond_a",
    "charpai": "furniture/charpai_weave_a",
    "tufted": "furniture/tufted_diamond_a",
    "formica": "furniture/formica_a",
    "carpet_jaipur": "furniture/carpet_jaipur_a",
}

# quick material shorthands
def mat_wood(tex="teak_b", color="#9a7448", rough=0.6):
    return M(TEX[tex], color, rough, 0.0)

def mat_fabric(color="#b8a88f", rough=0.95, tex="fabric"):
    return M(TEX[tex], color, rough, 0.0)

def mat_steel(color="#d5d8da", rough=0.3, met=0.9):
    return M(TEX["steel_brush"], color, rough, met)

def mat_painted_metal(color="#8b939a", rough=0.55, tex="scuff"):
    return M(TEX[tex], color, rough, 0.6)

def mat_plastic(color="#c0392b", rough=0.45):
    return M(TEX["plastic_worn"], color, rough, 0.0)

def mat_glass(color="#b8c8cc", opacity=0.35):
    return M(None, color, 0.08, 0.0, transparent=True, opacity=opacity)

def mat_mirror():
    return M(None, "#dfe4e8", 0.05, 1.0)


def summary() -> str:
    return f"{len(_WRITTEN)} recipes written"


def tris_of(parts: List[Dict[str, Any]]) -> int:
    return _geom.parts_tri_count(parts)
