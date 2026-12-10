#!/usr/bin/env python3
"""fam_parapet.py — rooftop parapet family (plain/merlon/jaali/railing/broken)."""
from __future__ import annotations

import sys
from typing import Any, Dict, List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, m_plaster, m_concrete, m_brick, m_paint_worn, m_steel_galv,
                m_cutout, m_rust, merlon_shape, m_dark)

# Real palette (Jaipur street colours) reused across the family
PAINT = ["jaipur_pink", "chuna_white", "ochre", "indigo", "teal", "maroon"]
PAINT_C = ["#d98a9a", "#e9e4d6", "#d9a441", "#4a5f82", "#4e8a8b", "#7a2e2e"]


def _paint_variants(r: R, mat_idx: int, top_idx: int | None = None):
    for nm, c in zip(PAINT, PAINT_C):
        cols = [c] + [None] * (len(r.materials) - 1)
        if top_idx is not None:
            cols[top_idx] = "#e9e4d6" if nm != "chuna_white" else None
        r.variant(nm, cols)


# --------------------------------------------------------------------------
# plain plastered parapet strips — 2 m modules
# --------------------------------------------------------------------------

def plain_a() -> R:
    r = R("rooftop.parapet.plain.a", "Plastered Parapet with Concrete Coping",
          ["rooftop", "parapet", "exterior", "residential"],
          "Standard 115mm brick parapet, cement plaster + 100mm concrete drip coping, painted. Ref: Jaipur flat-roof edges everywhere, NBC-2016 guard height 1.05m. 2m repeat module for Part-2.",
          bbox=[2.04, 1.08, 0.24])
    mi = r.mat(m_plaster("#d98a9a"))
    mc = r.mat(m_concrete("#b8b2a6", 0.85))
    r.box(2.0, 1.02, 0.15, [0, 0.51, 0], mi, uv={"scale": [3, 2]})          # body
    r.box(2.04, 0.07, 0.24, [0, 1.045, 0], mc)                                # coping
    r.box(2.0, 0.10, 0.16, [0, 0.06, 0.005], mc)                              # base skirt
    r.lod1([
        {"op": "box", "size": [2.0, 1.02, 0.15], "pos": [0, 0.51, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.04, 0.07, 0.24], "pos": [0, 1.045, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.09, 0.17], "pos": [0, 0.545, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


def plain_b() -> R:
    r = R("rooftop.parapet.plain.b", "Plastered Parapet 0.9m, Weathered",
          ["rooftop", "parapet", "exterior", "residential", "worn"],
          "Older 0.9m parapet without coping, chuna lime wash streaked by rain. Ref: pre-1970s Jaipur housing stock.",
          bbox=[2.02, 0.92, 0.16])
    mi = r.mat(m_plaster("#e9e4d6", 0.95))
    r.box(2.0, 0.9, 0.15, [0, 0.45, 0], mi, uv={"scale": [3, 2]})
    r.box(0.5, 0.5, 0.004, [0.5, 0.25, 0.076], mi)  # rain streak decal
    r.lod1([
        {"op": "box", "size": [2.0, 0.9, 0.15], "pos": [0, 0.45, 0], "mat": mi, "uv": {"scale": [3, 2]}},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 0.9, 0.15], "pos": [0, 0.45, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


def plain_c() -> R:
    r = R("rooftop.parapet.plain.c", "Parapet with Half-Round Cement Coping",
          ["rooftop", "parapet", "exterior", "residential"],
          "Parapet with cast half-round coping bar (common upgrade over flat drip edge). Ref: RCC moulded copings on 1990s Jaipur houses.",
          bbox=[2.04, 1.14, 0.20])
    mi = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#c8c2b6"))
    r.box(2.0, 1.02, 0.15, [0, 0.51, 0], mi, uv={"scale": [3, 2]})
    r.cyl(0.045, 0.045, 2.04, [0, 1.07, 0], mc, seg=8, rot=[0, 0, 90])
    r.lod1([
        {"op": "box", "size": [2.0, 1.02, 0.15], "pos": [0, 0.51, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.04, 0.09, 0.19], "pos": [0, 1.07, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.11, 0.16], "pos": [0, 0.555, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


def plain_d() -> R:
    r = R("rooftop.parapet.plain.d", "Tall Painted Parapet with Colour Band",
          ["rooftop", "parapet", "exterior", "residential", "painted"],
          "1.2m privacy parapet, body colour + white top band (the classic Indian two-tone paint job, repainted every 2-3 years).",
          bbox=[2.02, 1.22, 0.17])
    mi = r.mat(m_plaster("#4e8a8b"))
    mw = r.mat(m_plaster("#e9e4d6", 0.9))
    r.box(2.0, 0.95, 0.15, [0, 0.475, 0], mi, uv={"scale": [3, 2]})
    r.box(2.0, 0.27, 0.15, [0, 1.085, 0], mw, uv={"scale": [3, 1]})
    r.lod1([
        {"op": "box", "size": [2.0, 0.95, 0.15], "pos": [0, 0.475, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.0, 0.27, 0.15], "pos": [0, 1.085, 0], "mat": mw, "uv": {"scale": [3, 1]}},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.22, 0.15], "pos": [0, 0.61, 0], "mat": mi},
    ])
    _paint_variants(r, mi, top_idx=1)
    return r.finish()


def plain_e() -> R:
    r = R("rooftop.parapet.plain.e", "Parapet with Groove Line",
          ["rooftop", "parapet", "exterior", "residential"],
          "Grooved plaster parapet (10mm shadow groove at 0.8m) — the standard 'fancy' plaster finish of 1980s-90s construction.",
          bbox=[2.02, 1.05, 0.17])
    mi = r.mat(m_plaster("#d9a441", 0.93))
    mg = r.mat(m_plaster("#8a7a54", 0.95))
    r.box(2.0, 1.0, 0.15, [0, 0.5, 0], mi, uv={"scale": [3, 2]})
    r.box(2.0, 0.02, 0.03, [0, 0.8, 0.06], mg)
    r.box(2.02, 0.05, 0.18, [0, 1.025, 0], mi)
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.15], "pos": [0, 0.5, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.02, 0.05, 0.18], "pos": [0, 1.025, 0], "mat": mi},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.05, 0.15], "pos": [0, 0.525, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


def plain_f() -> R:
    r = R("rooftop.parapet.plain.f", "Parapet with Terracotta Tile Coping",
          ["rooftop", "parapet", "heritage", "exterior", "residential"],
          "Terracotta half-round coping tiles over plastered parapet — the old city look (Johari Bazaar havelis on upper terraces). Ref: 60mm half-round tiles, hand-made Bikaner/Jaipur.",
          bbox=[2.06, 1.12, 0.19])
    mi = r.mat(m_plaster("#f2c4cd"))
    mt = r.mat({"tex": "rooftop/clay_pot_a", "color": "#c25a38", "roughness": 0.85, "metalness": 0.0})
    r.box(2.0, 1.0, 0.15, [0, 0.5, 0], mi, uv={"scale": [3, 2]})
    for i in range(7):
        x = -0.87 + i * 0.29
        r.cyl(0.05, 0.05, 0.28, [x, 1.05, 0], mt, seg=8, rot=[0, 0, 90])
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.15], "pos": [0, 0.5, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "cyl", "size": [0.05, 0.05, 2.0], "pos": [0, 1.05, 0], "rot": [0, 0, 90], "seg": 6, "mat": mt},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.1, 0.15], "pos": [0, 0.55, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


def plain_g() -> R:
    r = R("rooftop.parapet.plain.g", "Exposed Brick Parapet with String Course",
          ["rooftop", "parapet", "exterior", "residential", "brick"],
          "Unplastered 230mm brick parapet with concrete string course — the 'unfinished' upper storeys common all over Jaipur.",
          bbox=[2.02, 1.05, 0.26])
    mb = r.mat(m_brick())
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(2.0, 1.0, 0.23, [0, 0.5, 0], mb, uv={"scale": [4, 3]})
    r.box(2.0, 0.04, 0.24, [0, 0.55, 0], mc)
    r.box(2.0, 0.03, 0.25, [0, 1.02, 0], mc)
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.23], "pos": [0, 0.5, 0], "mat": mb, "uv": {"scale": [4, 3]}},
        {"op": "box", "size": [2.0, 0.04, 0.24], "pos": [0, 0.55, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.04, 0.23], "pos": [0, 0.52, 0], "mat": mb, "uv": {"scale": [4, 3]}},
    ])
    r.variant("brick_red", ["#b98868", None])
    r.variant("brick_dark", ["#9a6a4a", None])
    r.variant("brick_grey", ["#a89a8a", None])
    return r.finish()


def plain_h() -> R:
    r = R("rooftop.parapet.plain.h", "Weathered Parapet with Mildew Base",
          ["rooftop", "parapet", "exterior", "residential", "worn"],
          "Rain-washed plaster with mildew band at the roof junction — north faces that never dry. Ref: every 15-year-old Jaipur terrace.",
          bbox=[2.02, 1.06, 0.17])
    mi = r.mat(m_plaster("#cfc9b8", 0.95))
    mm = r.mat(m_plaster("#4a4a42", 0.98))
    r.box(2.0, 1.0, 0.15, [0, 0.5, 0], mi, uv={"scale": [3, 2]})
    r.box(2.0, 0.18, 0.152, [0, 0.09, 0], mm)  # mildew band
    r.box(2.02, 0.05, 0.18, [0, 1.025, 0], mi)
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.15], "pos": [0, 0.5, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.0, 0.18, 0.152], "pos": [0, 0.09, 0], "mat": mm},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.06, 0.15], "pos": [0, 0.53, 0], "mat": mi},
    ])
    r.variant("grey_streaked", ["#cfc9b8", "#4a4a42"])
    r.variant("pink_faded", ["#d9b0b8", "#56504a"])
    r.variant("chuna", ["#e9e4d6", "#4a4a42"])
    return r.finish()


def plain_low() -> R:
    r = R("rooftop.parapet.plain.low", "Low Terrace Partition Wall (Kanteen)",
          ["rooftop", "parapet", "exterior", "residential"],
          "0.45m divider wall between adjacent family terraces (kanteen). Ref: shared-wall housing where brothers split the terrace.",
          bbox=[2.02, 0.47, 0.16])
    mi = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#b8b2a6"))
    r.box(2.0, 0.42, 0.15, [0, 0.21, 0], mi, uv={"scale": [3, 1]})
    r.box(2.02, 0.05, 0.17, [0, 0.445, 0], mc)
    r.lod1([
        {"op": "box", "size": [2.0, 0.42, 0.15], "pos": [0, 0.21, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "box", "size": [2.02, 0.05, 0.17], "pos": [0, 0.445, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 0.47, 0.15], "pos": [0, 0.235, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    return r.finish()


# --------------------------------------------------------------------------
# broken parapets
# --------------------------------------------------------------------------

def broken_a() -> R:
    r = R("rooftop.parapet.broken.a", "Broken Parapet with Exposed Rebar",
          ["rooftop", "parapet", "exterior", "residential", "worn", "ruin"],
          "Collapsed corner of a parapet — jagged brick stump, 2 rusted rebar starter bars poking up (left for the never-done extension). Ref: universal Indian rooftop-in-progress look.",
          bbox=[2.0, 0.95, 0.18])
    mi = r.mat(m_plaster("#cfc9b8", 0.95))
    mb = r.mat(m_brick())
    mr = r.mat(m_rust())
    r.box(0.5, 0.9, 0.15, [-0.75, 0.45, 0], mi, uv={"scale": [1, 2]})
    r.box(0.35, 0.55, 0.15, [-0.32, 0.275, 0], mi, uv={"scale": [1, 1]})
    r.box(0.30, 0.28, 0.15, [-0.12, 0.14, 0], mb, uv={"scale": [1, 1]})
    r.box(0.45, 0.42, 0.15, [0.35, 0.21, 0], mb, uv={"scale": [1, 1]})
    r.box(0.5, 0.9, 0.15, [0.75, 0.45, 0], mi, uv={"scale": [1, 2]})
    r.cyl(0.008, 0.008, 0.35, [-0.32, 0.75, 0], mr, seg=4, rot=[6, 0, 4])
    r.cyl(0.008, 0.008, 0.28, [0.18, 0.56, 0], mr, seg=4, rot=[0, 0, -8])
    r.box(0.22, 0.08, 0.12, [-0.15, 0.04, 0.02], mb, rot=[0, 24, 0])
    r.box(0.15, 0.06, 0.1, [0.28, 0.03, -0.02], mb, rot=[0, -12, 0])
    r.lod1([
        {"op": "box", "size": [0.5, 0.9, 0.15], "pos": [-0.75, 0.45, 0], "mat": mi},
        {"op": "box", "size": [0.35, 0.55, 0.15], "pos": [-0.32, 0.275, 0], "mat": mi},
        {"op": "box", "size": [0.3, 0.28, 0.15], "pos": [-0.12, 0.14, 0], "mat": mb},
        {"op": "box", "size": [0.45, 0.42, 0.15], "pos": [0.35, 0.21, 0], "mat": mb},
        {"op": "box", "size": [0.5, 0.9, 0.15], "pos": [0.75, 0.45, 0], "mat": mi},
    ])
    r.lod2([
        {"op": "box", "size": [0.9, 0.9, 0.15], "pos": [-0.55, 0.45, 0], "mat": mi},
        {"op": "box", "size": [0.75, 0.45, 0.15], "pos": [0.35, 0.225, 0], "mat": mb},
        {"op": "box", "size": [0.5, 0.9, 0.15], "pos": [0.75, 0.45, 0], "mat": mi},
    ])
    r.variant("grey_streaked", ["#cfc9b8", "#b98868", None])
    r.variant("pink_faded", ["#d9b0b8", "#a87858", None])
    r.variant("chuna", ["#e9e4d6", "#b98868", None])
    return r.finish()


def broken_b() -> R:
    r = R("rooftop.parapet.broken.b", "Half-Collapsed Parapet Run",
          ["rooftop", "parapet", "exterior", "residential", "worn", "ruin"],
          "Water-damaged run: coping missing, body slumped to 0.5m, fallen brickbat pile at the base (chajja leak above it).",
          bbox=[2.0, 0.62, 0.24])
    mi = r.mat(m_plaster("#cfc9b8", 0.95))
    mb = r.mat(m_brick())
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(2.0, 0.55, 0.15, [0, 0.275, 0], mi, uv={"scale": [3, 1]})
    r.box(0.7, 0.08, 0.16, [-0.5, 0.59, 0], mc)
    r.box(0.3, 0.05, 0.14, [0.62, 0.575, 0], mc)
    r.box(0.35, 0.12, 0.2, [0.45, 0.06, 0.02], mb, rot=[0, 14, 0])
    r.box(0.25, 0.08, 0.15, [-0.28, 0.04, -0.01], mb, rot=[0, -8, 0])
    r.box(0.18, 0.06, 0.12, [0.0, 0.03, 0.03], mb, rot=[0, 40, 0])
    r.lod1([
        {"op": "box", "size": [2.0, 0.55, 0.15], "pos": [0, 0.275, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "box", "size": [0.7, 0.08, 0.16], "pos": [-0.5, 0.59, 0], "mat": mc},
        {"op": "box", "size": [0.6, 0.12, 0.2], "pos": [0.3, 0.06, 0.02], "mat": mb},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 0.62, 0.17], "pos": [0, 0.31, 0], "mat": mi},
    ])
    r.variant("grey_streaked", ["#cfc9b8", "#b98868", "#a8a49a"])
    r.variant("pink_faded", ["#d9b0b8", "#a87858", "#a8a49a"])
    return r.finish()


def broken_c() -> R:
    r = R("rooftop.parapet.broken.c", "Parapet Stub Section",
          ["rooftop", "parapet", "exterior", "residential", "worn", "ruin"],
          "1m stub left where the demolition/extension stopped — plaster on one side, raw brick shear face on the other.",
          bbox=[1.0, 0.85, 0.18])
    mi = r.mat(m_plaster("#e9e4d6", 0.95))
    mb = r.mat(m_brick())
    r.box(0.55, 0.82, 0.15, [-0.22, 0.41, 0], mi, uv={"scale": [1, 2]})
    r.box(0.4, 0.5, 0.15, [0.3, 0.25, 0], mb, uv={"scale": [1, 2]})
    r.box(0.12, 0.2, 0.15, [0.08, 0.72, 0], mi)
    r.box(0.1, 0.1, 0.13, [-0.05, 0.05, 0.04], mb, rot=[0, 30, 0])
    r.lod1([
        {"op": "box", "size": [0.55, 0.82, 0.15], "pos": [-0.22, 0.41, 0], "mat": mi},
        {"op": "box", "size": [0.4, 0.5, 0.15], "pos": [0.3, 0.25, 0], "mat": mb},
        {"op": "box", "size": [0.12, 0.2, 0.15], "pos": [0.08, 0.72, 0], "mat": mi},
    ])
    r.lod2([
        {"op": "box", "size": [0.95, 0.82, 0.15], "pos": [0.0, 0.41, 0], "mat": mi},
    ])
    r.variant("chuna", ["#e9e4d6", "#b98868"])
    r.variant("pink_faded", ["#d9b0b8", "#a87858"])
    return r.finish()


# --------------------------------------------------------------------------
# kangura merlon sets (fort-scale per W18, residential smaller)
# --------------------------------------------------------------------------

def _merlon_run(rid: str, label: str, tags: List[str], notes: str,
                base_h: float, merlon_w: float, merlon_h: float, count: int,
                gap: float, total_len: float, weathered: bool = False,
                missing: List[int] | None = None, klass: str = "class:default") -> R:
    r = R(rid, label, tags + [klass], notes)
    mi = r.mat(m_plaster("#d9b0b8", 0.92))
    ms = r.mat(m_plaster("#c99a78", 0.88))
    r.box(total_len, base_h, 0.12, [0, base_h / 2, 0], mi, uv={"scale": [3, 1]})
    r.box(total_len, 0.04, 0.14, [0, base_h + 0.02, 0], ms)
    pitch = total_len / count
    for i in range(count):
        if missing and i in missing:
            continue
        x = -total_len / 2 + pitch * (i + 0.5)
        r.extrude(merlon_shape(merlon_w, merlon_h), 0.10, [x, base_h + 0.04, -0.05], ms, _keep1=True, _keep2=True)
    if weathered:
        r.box(total_len * 0.9, 0.1, 0.002, [0, base_h * 0.55, 0.061], mi)
    lod1_parts: List[Dict[str, Any]] = [
        {"op": "box", "size": [total_len, base_h, 0.12], "pos": [0, base_h / 2, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "box", "size": [total_len, 0.04, 0.14], "pos": [0, base_h + 0.02, 0], "mat": ms},
    ]
    lod2_parts: List[Dict[str, Any]] = [
        {"op": "box", "size": [total_len, base_h + merlon_h * 0.7, 0.12], "pos": [0, (base_h + merlon_h * 0.7) / 2, 0], "mat": mi},
    ]
    if not missing:
        lod1_parts.append({"op": "box", "size": [total_len, merlon_h * 0.8, 0.1],
                           "pos": [0, base_h + 0.04 + merlon_h * 0.4, 0], "mat": ms})
    r.lod1(lod1_parts)
    r.lod2(lod2_parts)
    r.variant("sandstone", ["#d9b0b8", "#c99a78"])
    r.variant("red_sandstone", ["#c98a78", "#b57a54"])
    r.variant("painted_pink", ["#e8a0ac", "#d9a088"])
    r.variant("chuna", ["#e9e4d6", "#d8c8a8"])
    return r.finish()


def merlon_a() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.a", "Kangura Merlon Parapet Set (Heritage)",
        ["rooftop", "parapet", "heritage", "exterior"],
        "Rajasthani kangura (crenellation) set on low base — matches the W18 fort merlon scale (0.30m merlons, 0.28m wide). Ref: Jaigarh ramparts and haveli terrace edges; used for temple/haveli roofs in Part-2.",
        base_h=0.5, merlon_w=0.28, merlon_h=0.30, count=7, gap=0.02, total_len=2.0)


def merlon_b() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.b", "Fort-Scale Kangura Merlons",
        ["rooftop", "parapet", "heritage", "fort"],
        "Heavy fort merlons 0.45m tall x 0.4m wide on 0.6m base — W18 Nahargarh rampart scale for monumental roofs.",
        base_h=0.6, merlon_w=0.40, merlon_h=0.45, count=5, gap=0.02, total_len=2.0)


def merlon_c() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.c", "Merlons on Full Parapet (1.05m)",
        ["rooftop", "parapet", "heritage", "exterior"],
        "Full 1.05m guard wall crowned with 0.25m kangura — haveli look (Johari Bazaar upper terraces).",
        base_h=1.05, merlon_w=0.26, merlon_h=0.25, count=7, gap=0.02, total_len=2.0)


def merlon_d() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.d", "Damaged Merlon Set (2 Missing)",
        ["rooftop", "parapet", "heritage", "worn", "ruin"],
        "Merlon run with 2 merlons lost + weathered faces — age damage. Ref: real havelis where kangura stones fall into the lane.",
        base_h=0.5, merlon_w=0.28, merlon_h=0.30, count=7, gap=0.02, total_len=2.0,
        missing=[2, 5])


def merlon_e() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.e", "Long Merlon Run (4m)",
        ["rooftop", "parapet", "heritage", "fort"],
        "4m fort-run module (10 merlons, 0.4m pitch) for long rampart edges — stays in default budget at 340 tris.",
        base_h=0.55, merlon_w=0.28, merlon_h=0.32, count=10, gap=0.02, total_len=4.0)


def merlon_f() -> R:
    return _merlon_run(
        "rooftop.parapet.merlon.f", "Small Residential Merlons",
        ["rooftop", "parapet", "heritage", "residential"],
        "Petite 0.22m kangura on a 0.9m wall — the scaled-down temple/mandir terrace look of new heritage-style construction.",
        base_h=0.9, merlon_w=0.20, merlon_h=0.22, count=9, gap=0.02, total_len=2.0)


def merlon_corner() -> R:
    r = R("rooftop.parapet.merlon.corner", "Merlon Parapet Corner (L)",
          ["rooftop", "parapet", "heritage", "corner"],
          "Corner junction of kangura runs — corner merlon rotated 90°, turning the fort parapet around a roof corner.",
          bbox=[2.2, 0.85, 2.2])
    mi = r.mat(m_plaster("#d9b0b8", 0.92))
    ms = r.mat(m_plaster("#c99a78", 0.88))
    r.box(1.4, 0.5, 0.12, [-0.4, 0.25, 1.0], mi, uv={"scale": [2, 1]})
    r.box(0.12, 0.5, 1.4, [1.0, 0.25, -0.4], mi, uv={"scale": [2, 1]})
    r.box(0.12, 0.5, 0.12, [1.0, 0.25, 1.0], mi)
    for i in range(4):
        x = -1.0 + 0.28 + i * 0.30
        r.extrude(merlon_shape(0.26, 0.30), 0.10, [x, 0.5, 0.95], ms, _keep1=True)
    for i in range(4):
        z = -1.0 + 0.28 + i * 0.30
        r.extrude(merlon_shape(0.26, 0.30), 0.10, [0.95, 0.5, z], ms, _keep1=True)
    r.extrude(merlon_shape(0.26, 0.30), 0.10, [1.0, 0.5, 1.0], ms, _keep1=True, rot=[0, 90, 0])
    r.lod1([
        {"op": "box", "size": [1.4, 0.5, 0.12], "pos": [-0.4, 0.25, 1.0], "mat": mi},
        {"op": "box", "size": [0.12, 0.5, 1.4], "pos": [1.0, 0.25, -0.4], "mat": mi},
        {"op": "box", "size": [1.4, 0.24, 0.12], "pos": [-0.4, 0.62, 1.0], "mat": ms},
        {"op": "box", "size": [0.12, 0.24, 1.4], "pos": [1.0, 0.62, -0.4], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [1.4, 0.74, 0.12], "pos": [-0.4, 0.37, 1.0], "mat": mi},
        {"op": "box", "size": [0.12, 0.74, 1.4], "pos": [1.0, 0.37, -0.4], "mat": mi},
        {"op": "box", "size": [0.12, 0.74, 0.12], "pos": [1.0, 0.37, 1.0], "mat": mi},
    ])
    r.variant("sandstone", ["#d9b0b8", "#c99a78"])
    r.variant("red_sandstone", ["#c98a78", "#b57a54"])
    r.variant("chuna", ["#e9e4d6", "#d8c8a8"])
    return r.finish()


# --------------------------------------------------------------------------
# jaali / trellis parapets
# --------------------------------------------------------------------------

def jaali_a() -> R:
    r = R("rooftop.parapet.jaali.a", "MS Trellis Parapet with Jaali Panels",
          ["rooftop", "parapet", "jaali", "exterior", "residential"],
          "Tubular posts + precast GRC jaali panels (diamond lattice cutout) between them, top MS rail. Ref: modern 'heritage-look' Jaipur terraces (Malviya Nagar rebuilds), 0.9m guard.",
          bbox=[2.0, 0.92, 0.08])
    ms = r.mat(m_steel_galv())
    mj = r.mat(m_cutout("rooftop/jaali_diamond_cutout", "#c9a088"))
    for x in (-0.9, 0.0, 0.9):
        r.box(0.05, 0.86, 0.05, [x, 0.43, 0], ms)
    for cx in (-0.45, 0.45):
        r.plane(0.82, 0.72, [cx, 0.46, 0], mj, uv={"scale": [2, 2]}, _keep1=True, _keep2=True)
    r.box(2.0, 0.05, 0.06, [0, 0.9, 0], ms)
    r.box(2.0, 0.04, 0.05, [0, 0.06, 0], ms)
    r.lod1([
        {"op": "box", "size": [0.05, 0.86, 0.05], "pos": [-0.9, 0.43, 0], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.05, 0.86, 0.05], "pos": [0, 0.43, 0], "mat": ms},
        {"op": "plane", "size": [0.82, 0.72], "pos": [-0.45, 0.46, 0], "mat": mj, "uv": {"scale": [2, 2]}, "mirror": "x"},
        {"op": "box", "size": [2.0, 0.05, 0.06], "pos": [0, 0.9, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "plane", "size": [1.9, 0.75], "pos": [0, 0.46, 0], "mat": mj, "uv": {"scale": [4, 2]}},
        {"op": "box", "size": [0.08, 0.9, 0.08], "pos": [-0.9, 0.45, 0], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.08, 0.9, 0.08], "pos": [0, 0.45, 0], "mat": ms},
        {"op": "box", "size": [2.0, 0.05, 0.06], "pos": [0, 0.9, 0], "mat": ms},
    ])
    r.variant("stone_tint", [None, "#c9a088"])
    r.variant("painted_pink", [None, "#e8a0ac"])
    r.variant("white", [None, "#e9e4d6"])
    r.variant("teal", [None, "#4e8a8b"])
    return r.finish()


def jaali_b() -> R:
    r = R("rooftop.parapet.jaali.b", "Sandstone Jaali Screen Parapet",
          ["rooftop", "parapet", "jaali", "heritage", "exterior"],
          "Full-height jaali screen on a 0.15m plinth — haveli terrace edge. Reuses the gold-standard samples/jaali_lattice_cutout (star-and-cross pattern) at parapet scale.",
          bbox=[2.02, 1.1, 0.18])
    mp = r.mat(m_plaster("#c99a78", 0.88))
    mj = r.mat(m_cutout("samples/jaali_lattice_cutout", "#d8c8a8"))
    md = r.mat(m_dark("#161210"))
    r.box(2.0, 0.15, 0.16, [0, 0.075, 0], mp, uv={"scale": [3, 1]})
    r.plane(1.9, 0.9, [0, 0.6, 0.01], mj, uv={"scale": [4, 2]}, _keep1=True, _keep2=True)
    r.plane(1.9, 0.9, [0, 0.6, -0.06], md)
    r.box(2.0, 0.06, 0.18, [0, 1.07, 0], mp)
    for x in (-0.95, 0.95):
        r.box(0.1, 1.05, 0.1, [x, 0.525, 0], mp)
    r.lod1([
        {"op": "box", "size": [2.0, 0.15, 0.16], "pos": [0, 0.075, 0], "mat": mp, "uv": {"scale": [3, 1]}},
        {"op": "plane", "size": [1.9, 0.9], "pos": [0, 0.6, 0.01], "mat": mj, "uv": {"scale": [4, 2]}},
        {"op": "box", "size": [2.0, 0.06, 0.18], "pos": [0, 1.07, 0], "mat": mp},
    ])
    r.lod2([
        {"op": "plane", "size": [1.95, 0.92], "pos": [0, 0.61, 0], "mat": mj, "uv": {"scale": [4, 2]}},
        {"op": "box", "size": [2.02, 0.16, 0.16], "pos": [0, 0.08, 0], "mat": mp},
        {"op": "box", "size": [2.0, 0.06, 0.18], "pos": [0, 1.07, 0], "mat": mp},
    ])
    r.variant("sandstone", ["#c99a78", "#d8c8a8", None])
    r.variant("painted_pink", ["#e8a0ac", "#e8a8b5", None])
    r.variant("white", ["#e9e4d6", "#efe9dc", None])
    return r.finish()


def jaali_c() -> R:
    r = R("rooftop.parapet.jaali.c", "Steel Lattice Screen Parapet",
          ["rooftop", "parapet", "jaali", "exterior"],
          "Mild-steel square lattice panels in a box frame — the security/laundry-screen parapet of utility terraces (0.9m).",
          bbox=[2.0, 0.92, 0.07])
    ms = r.mat(m_paint_worn("#3f4348", 0.55, 0.6))
    mj = r.mat(m_cutout("rooftop/parapet_lattice_cutout", "#9aa0a4"))
    r.box(2.0, 0.05, 0.05, [0, 0.9, 0], ms)
    r.box(2.0, 0.05, 0.05, [0, 0.05, 0], ms)
    for x in (-0.98, 0.98):
        r.box(0.05, 0.9, 0.05, [x, 0.45, 0], ms)
    r.plane(1.9, 0.8, [0, 0.47, 0], mj, uv={"scale": [3, 2]}, _keep1=True, _keep2=True)
    r.lod1([
        {"op": "plane", "size": [1.9, 0.8], "pos": [0, 0.47, 0], "mat": mj, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.0, 0.05, 0.05], "pos": [0, 0.9, 0], "mat": ms},
        {"op": "box", "size": [0.05, 0.9, 0.05], "pos": [-0.98, 0.45, 0], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [1.9, 0.83], "pos": [0, 0.48, 0], "mat": mj, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.0, 0.05, 0.05], "pos": [0, 0.9, 0], "mat": ms},
    ])
    r.variant("graphite", ["#3f4348", "#9aa0a4"])
    r.variant("jaipur_pink", ["#b5657a", "#c9a09a"])
    r.variant("teal", ["#3f7f86", "#a8c0c0"])
    return r.finish()


def jaali_tall() -> R:
    r = R("rooftop.parapet.jaali.tall", "Tall Jaali Privacy Screen",
          ["rooftop", "parapet", "jaali", "exterior", "privacy"],
          "1.5m tall jaali partition (privacy between neighbouring terraces of the same building) on steel posts. New-build look.",
          bbox=[2.0, 1.52, 0.08])
    ms = r.mat(m_paint_worn("#7a8288", 0.5, 0.5))
    mj = r.mat(m_cutout("rooftop/jaali_diamond_cutout", "#e8a0ac"))
    for x in (-0.97, 0, 0.97):
        r.box(0.06, 1.5, 0.06, [x, 0.75, 0], ms)
    r.plane(1.88, 1.4, [0, 0.76, 0], mj, uv={"scale": [4, 3]}, _keep1=True, _keep2=True)
    r.box(2.0, 0.06, 0.07, [0, 1.49, 0], ms)
    r.lod1([
        {"op": "plane", "size": [1.88, 1.4], "pos": [0, 0.76, 0], "mat": mj, "uv": {"scale": [4, 3]}},
        {"op": "box", "size": [0.06, 1.5, 0.06], "pos": [-0.97, 0.75, 0], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.06, 1.5, 0.06], "pos": [0, 0.75, 0], "mat": ms},
        {"op": "box", "size": [2.0, 0.06, 0.07], "pos": [0, 1.49, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "plane", "size": [1.9, 1.44], "pos": [0, 0.77, 0], "mat": mj, "uv": {"scale": [4, 3]}},
        {"op": "box", "size": [2.0, 0.06, 0.07], "pos": [0, 1.49, 0], "mat": ms},
    ])
    r.variant("jaipur_pink", [None, "#e8a0ac"])
    r.variant("white", [None, "#e9e4d6"])
    r.variant("teal", [None, "#4e8a8b"])
    r.variant("indigo", [None, "#4a5f82"])
    return r.finish()


# --------------------------------------------------------------------------
# GI pipe railings
# --------------------------------------------------------------------------

def railing_a() -> R:
    r = R("rooftop.parapet.railing.a", "GI Pipe Railing (3 Rails)",
          ["rooftop", "railing", "parapet", "exterior", "industrial"],
          "25mm GI pipe rails on square posts every 0.65m — the utility-roof guard (cheaper than a wall, code-legal for service terraces).",
          bbox=[2.0, 0.95, 0.1])
    mg = r.mat(m_paint_worn("#2e4a34", 0.45, 0.7))
    for x in (-0.98, -0.33, 0.33, 0.98):
        r.box(0.04, 0.9, 0.04, [x, 0.45, 0], mg)
    for y, rr in ((0.88, 0.021), (0.62, 0.016), (0.36, 0.016)):
        r.cyl(rr, rr, 2.0, [0, y, 0], mg, seg=6, rot=[0, 0, 90])
    r.box(2.0, 0.05, 0.05, [0, 0.03, 0], mg)
    r.lod1([
        {"op": "box", "size": [0.04, 0.9, 0.04], "pos": [-0.98, 0.45, 0], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.04, 0.9, 0.04], "pos": [0.33, 0.45, 0], "mat": mg, "mirror": "x"},
        {"op": "cyl", "size": [0.021, 0.021, 2.0], "pos": [0, 0.88, 0], "rot": [0, 0, 90], "seg": 4, "mat": mg},
        {"op": "box", "size": [2.0, 0.04, 0.04], "pos": [0, 0.62, 0], "mat": mg},
        {"op": "box", "size": [2.0, 0.04, 0.04], "pos": [0, 0.36, 0], "mat": mg},
        {"op": "box", "size": [2.0, 0.05, 0.05], "pos": [0, 0.03, 0], "mat": mg},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.021, 0.021, 2.0], "pos": [0, 0.88, 0], "rot": [0, 0, 90], "seg": 3, "mat": mg},
        {"op": "box", "size": [2.0, 0.05, 0.05], "pos": [0, 0.5, 0], "mat": mg},
        {"op": "box", "size": [0.06, 0.9, 0.06], "pos": [-0.98, 0.45, 0], "mat": mg},
        {"op": "box", "size": [0.06, 0.9, 0.06], "pos": [0.33, 0.45, 0], "mat": mg},
    ])
    r.variant("municipal_green", ["#2e4a34"])
    r.variant("graphite", ["#3f4348"])
    r.variant("jaipur_pink", ["#b5657a"])
    r.variant("saffron", ["#c07830"])
    return r.finish()


def railing_b() -> R:
    r = R("rooftop.parapet.railing.b", "Rusty Pipe Railing with Braces",
          ["rooftop", "railing", "parapet", "worn", "exterior"],
          "Neglected GI railing: rust bleed at the post feet, knee braces, flaked paint. Ref: water-tank terraces nobody visits but the pump man.",
          bbox=[2.0, 0.9, 0.16])
    mg = r.mat(m_rust())
    for x in (-0.9, 0.0, 0.9):
        r.box(0.05, 0.85, 0.05, [x, 0.425, 0], mg)
    r.cyl(0.021, 0.021, 2.0, [0, 0.83, 0], mg, seg=6, rot=[0, 0, 90])
    r.cyl(0.016, 0.016, 2.0, [0, 0.42, 0], mg, seg=6, rot=[0, 0, 90])
    for x in (-0.45, 0.45):
        r.cyl(0.012, 0.012, 0.4, [x, 0.21, 0], mg, seg=4, rot=[0, 0, 32], mirror="x")
    r.lod1([
        {"op": "box", "size": [0.05, 0.85, 0.05], "pos": [-0.9, 0.425, 0], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.05, 0.85, 0.05], "pos": [0, 0.425, 0], "mat": mg},
        {"op": "cyl", "size": [0.021, 0.021, 2.0], "pos": [0, 0.83, 0], "rot": [0, 0, 90], "seg": 4, "mat": mg},
        {"op": "box", "size": [2.0, 0.04, 0.04], "pos": [0, 0.42, 0], "mat": mg},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 0.06, 0.06], "pos": [0, 0.84, 0], "mat": mg},
        {"op": "box", "size": [0.08, 0.85, 0.08], "pos": [-0.9, 0.425, 0], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.08, 0.85, 0.08], "pos": [0, 0.425, 0], "mat": mg},
        {"op": "box", "size": [2.0, 0.04, 0.04], "pos": [0, 0.42, 0], "mat": mg},
    ])
    r.variant("rust", [None])
    r.variant("faded_blue", ["#3a5f7d"])
    r.variant("grey_prime", ["#8a8f94"])
    return r.finish()


def railing_c() -> R:
    r = R("rooftop.parapet.railing.c", "Steel Rod Railing (Verticals)",
          ["rooftop", "railing", "parapet", "exterior", "residential"],
          "12mm vertical rods @ 60mm C/C in a flat-bar frame — the standard modern Jaipur staircase/terrace railing (00s construction).",
          bbox=[2.0, 1.0, 0.06])
    mg = r.mat(m_paint_worn("#3f4348", 0.5, 0.65))
    r.box(2.0, 0.05, 0.04, [0, 0.98, 0], mg)
    r.box(2.0, 0.04, 0.03, [0, 0.08, 0], mg)
    for x in (-0.97, 0.97):
        r.box(0.05, 1.0, 0.05, [x, 0.5, 0], mg)
    for i in range(16):
        x = -0.93 + i * 0.124
        r.cyl(0.008, 0.008, 0.88, [x, 0.52, 0], mg, seg=4)
    r.lod1([
        {"op": "box", "size": [2.0, 0.05, 0.04], "pos": [0, 0.98, 0], "mat": mg},
        {"op": "box", "size": [2.0, 0.04, 0.03], "pos": [0, 0.08, 0], "mat": mg},
        {"op": "box", "size": [0.05, 1.0, 0.05], "pos": [-0.97, 0.5, 0], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.5, 0.88, 0.02], "pos": [-0.48, 0.52, 0], "mat": mg, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 0.05, 0.04], "pos": [0, 0.98, 0], "mat": mg},
        {"op": "box", "size": [2.0, 0.9, 0.03], "pos": [0, 0.53, 0], "mat": mg},
    ])
    r.variant("graphite", ["#3f4348"])
    r.variant("jaipur_pink", ["#b5657a"])
    r.variant("teal", ["#3f7f86"])
    r.variant("saffron", ["#c07830"])
    return r.finish()


def railing_d() -> R:
    r = R("rooftop.parapet.railing.d", "Mesh Panel Railing",
          ["rooftop", "railing", "parapet", "exterior", "industrial"],
          "Expanded mesh panel in angle-iron frame (0.9m) — school/hostel terrace edges where they don't trust kids with pipes.",
          bbox=[2.0, 0.94, 0.06])
    mg = r.mat(m_paint_worn("#2e4a34", 0.6, 0.4))
    mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#8a9094"))
    r.box(2.0, 0.05, 0.05, [0, 0.91, 0], mg)
    r.box(2.0, 0.05, 0.05, [0, 0.04, 0], mg)
    for x in (-0.98, 0, 0.98):
        r.box(0.05, 0.92, 0.05, [x, 0.46, 0], mg)
    r.plane(1.9, 0.82, [0, 0.47, 0], mj, uv={"scale": [6, 3]}, _keep1=True, _keep2=True)
    r.lod1([
        {"op": "plane", "size": [1.9, 0.82], "pos": [0, 0.47, 0], "mat": mj, "uv": {"scale": [6, 3]}},
        {"op": "box", "size": [2.0, 0.05, 0.05], "pos": [0, 0.91, 0], "mat": mg},
        {"op": "box", "size": [0.05, 0.92, 0.05], "pos": [-0.98, 0.46, 0], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.05, 0.92, 0.05], "pos": [0, 0.46, 0], "mat": mg},
    ])
    r.lod2([
        {"op": "plane", "size": [1.9, 0.85], "pos": [0, 0.48, 0], "mat": mj, "uv": {"scale": [6, 3]}},
        {"op": "box", "size": [2.0, 0.06, 0.06], "pos": [0, 0.91, 0], "mat": mg},
    ])
    r.variant("municipal_green", ["#2e4a34", "#8a9094"])
    r.variant("graphite", ["#3f4348", "#9aa0a4"])
    return r.finish()


def railing_corner() -> R:
    r = R("rooftop.parapet.railing.corner", "GI Pipe Railing Corner (L)",
          ["rooftop", "railing", "corner", "exterior"],
          "Railing corner module — two 1m legs meeting at a square corner post with knee braces.",
          bbox=[2.0, 0.95, 2.0])
    mg = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    r.box(0.05, 0.9, 0.05, [0.5, 0.45, 0.5], mg)
    for x in (-0.5, 0.5):
        r.box(0.04, 0.9, 0.04, [x, 0.45, 0.5], mg)
    for z in (-0.5, 0.5):
        r.box(0.04, 0.9, 0.04, [0.5, 0.45, z], mg)
    r.box(0.04, 0.9, 0.04, [-0.5, 0.45, -0.5], mg)
    for y, rr in ((0.87, 0.02), (0.5, 0.016)):
        r.cyl(rr, rr, 1.5, [-0.25, y, 0.5], mg, seg=5, rot=[0, 0, 90])
    for y, rr in ((0.87, 0.02), (0.5, 0.016)):
        r.cyl(rr, rr, 1.5, [0.5, y, -0.25], mg, seg=5, rot=[90, 0, 0])
    r.lod1([
        {"op": "box", "size": [0.05, 0.9, 0.05], "pos": [0.5, 0.45, 0.5], "mat": mg},
        {"op": "cyl", "size": [0.02, 0.02, 1.5], "pos": [-0.25, 0.87, 0.5], "rot": [0, 0, 90], "seg": 4, "mat": mg},
        {"op": "cyl", "size": [0.02, 0.02, 1.5], "pos": [0.5, 0.87, -0.25], "rot": [90, 0, 0], "seg": 4, "mat": mg},
        {"op": "box", "size": [0.04, 0.9, 0.04], "pos": [-0.5, 0.45, 0.5], "mat": mg},
        {"op": "box", "size": [0.04, 0.9, 0.04], "pos": [0.5, 0.45, -0.5], "mat": mg},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.02, 0.02, 1.5], "pos": [-0.25, 0.87, 0.5], "rot": [0, 0, 90], "seg": 3, "mat": mg},
        {"op": "cyl", "size": [0.02, 0.02, 1.5], "pos": [0.5, 0.87, -0.25], "rot": [90, 0, 0], "seg": 3, "mat": mg},
        {"op": "box", "size": [0.1, 0.9, 0.1], "pos": [0.5, 0.45, 0.5], "mat": mg},
        {"op": "box", "size": [0.08, 0.9, 0.08], "pos": [-0.5, 0.45, 0.5], "mat": mg},
        {"op": "box", "size": [0.08, 0.9, 0.08], "pos": [0.5, 0.45, -0.5], "mat": mg},
    ])
    r.variant("graphite", ["#3f4348"])
    r.variant("municipal_green", ["#2e4a34"])
    r.variant("jaipur_pink", ["#b5657a"])
    return r.finish()


def railing_kick() -> R:
    r = R("rooftop.parapet.railing.kick", "Parapet Kicker Wall with Pipe Rail",
          ["rooftop", "railing", "parapet", "exterior", "residential"],
          "0.45m masonry kicker + pipe rail to 1.0m — the composite guard: solid at laundry height, see-through above.",
          bbox=[2.0, 1.02, 0.16])
    mi = r.mat(m_plaster("#e9e4d6"))
    mg = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    r.box(2.0, 0.45, 0.15, [0, 0.225, 0], mi, uv={"scale": [3, 1]})
    r.box(2.02, 0.05, 0.17, [0, 0.47, 0], mi)
    for x in (-0.7, 0.7):
        r.box(0.04, 0.5, 0.04, [x, 0.73, 0], mg)
    r.cyl(0.02, 0.02, 2.0, [0, 0.97, 0], mg, seg=6, rot=[0, 0, 90])
    r.cyl(0.015, 0.015, 2.0, [0, 0.7, 0], mg, seg=5, rot=[0, 0, 90])
    r.lod1([
        {"op": "box", "size": [2.0, 0.45, 0.15], "pos": [0, 0.225, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "box", "size": [2.02, 0.05, 0.17], "pos": [0, 0.47, 0], "mat": mi},
        {"op": "cyl", "size": [0.02, 0.02, 2.0], "pos": [0, 0.97, 0], "rot": [0, 0, 90], "seg": 4, "mat": mg},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.02, 0.15], "pos": [0, 0.51, 0], "mat": mi},
    ])
    _paint_variants(r, mi)
    r.variant("graphite_kick", [None, "#3f4348"])
    r.variant("green_kick", [None, "#2e4a34"])
    return r.finish()


# --------------------------------------------------------------------------
# accessories on parapets
# --------------------------------------------------------------------------

def anchor_a() -> R:
    r = R("rooftop.parapet.anchor.a", "Parapet Anchor Bracket Row",
          ["rooftop", "anchor", "hardware", "exterior", "micro"],
          "L-brackets with eyebolts bolted to the parapet — tie-off points for clotheslines, kite reels, dish guys. 3 hooks @ 0.6m.",
          bbox=[1.9, 0.3, 0.3])
    mi = r.mat(m_plaster("#e9e4d6"))
    mg = r.mat(m_steel_galv())
    r.box(1.8, 0.22, 0.15, [0, 0.11, 0], mi, uv={"scale": [3, 1]})
    for x in (-0.6, 0.0, 0.6):
        r.box(0.05, 0.05, 0.18, [x, 0.14, 0.02], mg)
        r.tube([[x - 0.02, 0.2, 0.09], [x + 0.02, 0.2, 0.09], [x + 0.02, 0.2, 0.05], [x - 0.02, 0.2, 0.05]], 0.008, mg, seg=3)
    r.lod1([
        {"op": "box", "size": [1.8, 0.22, 0.15], "pos": [0, 0.11, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "box", "size": [0.05, 0.05, 0.18], "pos": [-0.6, 0.14, 0.02], "mat": mg, "mirror": "x"},
        {"op": "box", "size": [0.05, 0.05, 0.18], "pos": [0, 0.14, 0.02], "mat": mg},
    ])
    r.lod2([
        {"op": "box", "size": [1.8, 0.22, 0.15], "pos": [0, 0.11, 0], "mat": mi},
        {"op": "box", "size": [1.9, 0.05, 0.18], "pos": [0, 0.16, 0.02], "mat": mg},
    ])
    r.variant("chuna", [None, None])
    r.variant("pink", ["#e8a0ac", None])
    return r.finish()


def drain_spout() -> R:
    r = R("rooftop.parapet.drain.spout.a", "Parapet Drain Spouts",
          ["rooftop", "drain", "plumbing", "exterior", "micro"],
          "Two 50mm PVC rain spouts through the parapet with drip elbows + lead flashing collar. Ref: terrace rainwater outlets to chajja drains, Jaipur monsoon design.",
          bbox=[1.96, 0.4, 0.3])
    mi = r.mat(m_plaster("#e9e4d6"))
    mp = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
    ml = r.mat(m_steel_galv())
    r.box(1.9, 0.36, 0.15, [0, 0.18, 0], mi, uv={"scale": [3, 1]})
    for x in (-0.5, 0.5):
        r.cyl(0.025, 0.025, 0.2, [x, 0.24, 0.08], mp, seg=8, rot=[90, 0, 0])
        r.cyl(0.025, 0.025, 0.12, [x, 0.17, 0.17], mp, seg=8)
        r.box(0.12, 0.12, 0.02, [x, 0.24, 0.0], ml)
    r.lod1([
        {"op": "box", "size": [1.9, 0.36, 0.15], "pos": [0, 0.18, 0], "mat": mi, "uv": {"scale": [3, 1]}},
        {"op": "cyl", "size": [0.025, 0.025, 0.2], "pos": [-0.5, 0.24, 0.08], "rot": [90, 0, 0], "seg": 5, "mat": mp, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [1.9, 0.36, 0.15], "pos": [0, 0.18, 0], "mat": mi},
        {"op": "box", "size": [1.0, 0.08, 0.24], "pos": [0, 0.24, 0.06], "mat": mp},
    ])
    r.variant("chuna", [None, "#d8dcd8", None])
    r.variant("grey", [None, "#8a9094", None])
    return r.finish()


ALL = [plain_a, plain_b, plain_c, plain_d, plain_e, plain_f, plain_g, plain_h,
       plain_low, broken_a, broken_b, broken_c,
       merlon_a, merlon_b, merlon_c, merlon_d, merlon_e, merlon_f, merlon_corner,
       jaali_a, jaali_b, jaali_c, jaali_tall,
       railing_a, railing_b, railing_c, railing_d, railing_corner, railing_kick,
       anchor_a, drain_spout]


def main() -> int:
    n = 0
    for fn in ALL:
        if fn():
            n += 1
    print(f"parapet family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
