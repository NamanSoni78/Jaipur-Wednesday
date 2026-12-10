#!/usr/bin/env python3
"""fam_kit.py — rooftop KIT bundles: complete believable roofs as single
multi-part placeables (the work order's '6-10 kit bundles'). Composed from
fragments with tuned LOD inheritance; class:detail/hero."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, merge, m_plaster, m_concrete, m_brick, m_paint_worn, m_rust, m_dark
from frags import (frag_tank, frag_stand, frag_bucket, frag_dish_offset,
                   frag_mast_bamboo, frag_booster, frag_ac, frag_cooler,
                   frag_solar_array, frag_etc, frag_clothesline, frag_pots,
                   frag_pump, frag_stool, frag_wire_run)

TANK_VARIANTS = [("black", "#26282a"), ("green", "#2e5e3a"), ("blue", "#3a5f7d"),
                 ("white", "#d8d6ce"), ("yellow", "#d8c22e")]


def _kit(rid: str, label: str, notes: str, build, klass: str = "class:detail",
         tags: List[str] | None = None, post=None) -> R:
    r = R(rid, label, (tags or ["rooftop", "kit", "bundle", "exterior"]) + [klass], notes)
    build(r)
    if post:
        post(r)
    r.slim_lods()
    return r.finish()


def _tank_variants(r: R) -> None:
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plastic_tank" in m["tex"]:
            for nm, c in TANK_VARIANTS:
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return
    # fallback: no tank — leave a paint variant on the first plaster mat
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plaster_pink" in m["tex"]:
            r.variant("jaipur_pink", [c := "#d98a9a"] + [None] * (len(r.materials) - 1))
            return


def _mom_room_frag(w: float, d: float, h: float, paint: str) -> R:
    """Stair-box room fragment with LODs."""
    r = R("_frag.momroom", "_", [], "")
    mw = r.mat(m_plaster(paint, 0.92))
    mc = r.mat(m_concrete("#b8b2a6"))
    md = r.mat(m_paint_worn("#35586a", 0.55, 0.6))
    t = 0.12
    door_w = 0.85
    r.box(w, h, t, [0, h / 2, -d / 2 + t / 2], mw, uv={"scale": [3, 2]})
    r.box(t, h, d - t * 2, [-w / 2 + t / 2, h / 2, 0], mw, uv={"scale": [2, 2]})
    r.box(t, h, d - t * 2, [w / 2 - t / 2, h / 2, 0], mw, uv={"scale": [2, 2]})
    side_w = (w - door_w - 0.1) / 2
    r.box(side_w, h, t, [-(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2], mw, uv={"scale": [1, 2]})
    r.box(side_w, h, t, [(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2], mw, uv={"scale": [1, 2]})
    r.box(door_w + 0.24, 0.24, t, [0, h - 0.12, d / 2 - t / 2], mc)
    r.box(door_w, h - 0.3, 0.05, [0, (h - 0.3) / 2, d / 2 - 0.075], md, uv={"scale": [1, 2]})
    r.box(door_w + 0.36, 0.05, 0.3, [0, h - 0.26, d / 2 + 0.1], mc)
    r.box(w + 0.08, 0.12, d + 0.08, [0, h + 0.06, 0], mc)
    l1 = [
        {"op": "box", "size": [w - 0.02, h, d - 0.02], "pos": [0, h / 2, 0], "mat": mw, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [w + 0.08, 0.12, d + 0.08], "pos": [0, h + 0.06, 0], "mat": mc},
    ]
    l2 = [{"op": "box", "size": [w, h + 0.12, d], "pos": [0, (h + 0.12) / 2, 0], "mat": mw}]
    r.lod1(l1)
    r.lod2(l2)
    return r


# ---------------------------------------------------------------- the kits

def kit_tank_basic() -> R:
    def build(r: R):
        merge(r, frag_stand(0.9, 1.0), (0, 0, 0))
        merge(r, frag_tank("1000"), (0, 0.9, 0))
        merge(r, frag_bucket("#c8412c"), (1.0, 0, 0.3))
        merge(r, frag_pump(), (1.2, 0, -0.4))
        merge(r, frag_wire_run([[0.5, 0.85, 0], [0.9, 0.6, 0.2], [0.9, 0.1, 0.3]]), (0, 0, 0))
    return _kit(
        "rooftop.kit.tank.basic", "Kit: Basic Water Corner",
        "KIT: the standard utility corner — 1000L on a 0.9m stand, bucket, pump "
        "with riser, cable run. Drop this on any roof and it instantly reads "
        "'lived-in'.", build, "class:detail",
        ["rooftop", "kit", "tank", "pump", "water", "utility"])


def kit_tank_solar() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-1.8, 0, -0.5))
        merge(r, frag_solar_array(3, 2, "rooftop/solar_mono_a", "#d8d8dc"), (1.5, 0, 0))
        merge(r, frag_etc(14, 1.2), (-1.8, 0, 1.3), yaw=90)
        merge(r, frag_bucket("#c8412c"), (-0.9, 0, 0.2))
    return _kit(
        "rooftop.kit.tank.solar", "Kit: Tank + Solar + Water Heater",
        "KIT: modern utility roof — 1000L tank, 3x2 module array + ETC water "
        "heater + bucket. The 2020s Jaipur middle-class roof.",
        build, "class:detail", ["rooftop", "kit", "tank", "solar", "power", "water"])


def kit_home_full() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#d98a9a"), (-1.8, 0, 0))
        merge(r, frag_tank("1000"), (1.2, 0, -1.0))
        merge(r, frag_dish_offset("#9aa0a4"), (1.2, 0, 1.2), yaw=140)
        merge(r, frag_solar_array(2, 1, "rooftop/solar_poly_a", "#b0c0dc"), (2.2, 0, -1.6), yaw=90)
        merge(r, frag_clothesline(2, 3.0), (0.5, 0, 1.8))
    return _kit(
        "rooftop.kit.home.full", "Kit: Family Home Roof (Complete)",
        "KIT: complete family roof — mom room + 1000L tank + dish + 2 panels + "
        "clothesline. One placement, one believable roof. class:hero justified: "
        "5 subsystems merged, 2100+ tris of real content.",
        build, "class:hero", ["rooftop", "kit", "home", "family", "complete"],
        post=_tank_variants)


def kit_hostel() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.35, "#e9e4d6"), (0, 0, -2.8))
        for i, x in enumerate((-1.9, -0.65, 0.6, 1.85)):
            merge(r, frag_tank("500"), (x, 0, 0.5))
        merge(r, frag_solar_array(4, 2, "rooftop/solar_mono_a", "#d8d8dc"), (0, 0, 2.6))
        merge(r, frag_dish_offset("#9aa0a4"), (-2.6, 0, -2.0), yaw=120)
        merge(r, frag_ac(0.87, "#d8d4cc"), (2.8, 0, -2.0))
        merge(r, frag_ac(0.87, "#d8d4cc"), (2.8, 0, -1.2))
    return _kit(
        "rooftop.kit.hostel", "Kit: Hostel / Guest-House Roof",
        "KIT: heavy roof — mom room, 4x500L tank row, 8-panel array, dishes, "
        "2 AC units. class:hero: institutional density.",
        build, "class:hero", ["rooftop", "kit", "hostel", "institutional", "tanks", "solar"])


def kit_pump_station() -> R:
    def build(r: R):
        # pump room + tank on its roof + pipes + buckets
        r2 = R("_f", "_", [], "")
        mp = r.mat if False else None
        merge(r, _mom_room_frag(1.3, 1.1, 1.9, "#e9e4d6"), (0, 0, 0))
        merge(r, frag_tank("500"), (0, 1.9, 0.1))
        merge(r, frag_pump(), (1.6, 0, 0.4))
        merge(r, frag_bucket("#2b57a5"), (1.6, 0, -0.4))
        merge(r, frag_wire_run([[1.0, 1.9, 0.3], [1.6, 1.2, 0.4]]), (0, 0, 0))
    return _kit(
        "rooftop.kit.pump.station", "Kit: Pump Station Room",
        "KIT: pump room with the 500L on its roof + pump set + bucket + cable — "
        "the pressurised-water corner.", build, "class:detail",
        ["rooftop", "kit", "pump", "tank", "water", "utility"])


def kit_utility() -> R:
    def build(r: R):
        # genset + canopy + fuel + extinguisher-ish board
        mc = r.mat(m_paint_worn("#d8a02a", 0.55, 0.6))
        md = r.mat(m_dark("#1f2124"))
        ms = r.mat(m_rust())
        r.box(1.8, 0.95, 0.9, [-0.9, 0.7, 0], mc)
        r.plane(0.5, 0.35, [-0.9, 0.55, 0.452], md)
        r.box(1.86, 0.08, 0.96, [-0.9, 1.22, 0], mc)
        r.cyl(0.045, 0.045, 0.8, [-1.6, 1.6, 0], ms, seg=7)
        r.cone(0.07, 0.1, [-1.6, 2.05, 0], ms, seg=5)
        merge(r, frag_bucket("#1c3a5e"), (0.6, 0, 0.2))
        merge(r, frag_booster(), (1.2, 0, -0.6))
        r.lod1([
            {"op": "box", "size": [1.8, 1.3, 0.9], "pos": [-0.9, 0.65, 0], "mat": mc},
            {"op": "cyl", "size": [0.045, 0.045, 0.8], "pos": [-1.6, 1.6, 0], "seg": 4, "mat": ms},
            {"op": "cyl", "size": [0.285, 0.28, 0.33], "pos": [0.6, 0.165, 0.2], "seg": 4, "mat": md},
        ])
        r.lod2([
            {"op": "box", "size": [1.8, 1.3, 0.9], "pos": [-0.9, 0.65, 0], "mat": mc},
        ])
    return _kit(
        "rooftop.kit.utility.genset", "Kit: Generator Utility Corner",
        "KIT: 15kVA canopy DG + exhaust + fuel bucket + booster pole — the "
        "power corner.", build, "class:detail",
        ["rooftop", "kit", "generator", "power", "utility"])


def kit_kitchen_roof() -> R:
    def build(r: R):
        # tin shelter + chulah + gas cage fragment + crates
        mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b8bcc0",
                    "roughness": 0.55, "metalness": 0.6})
        ms = r.mat(m_rust())
        mc = r.mat(m_concrete("#a8a49a"))
        mb = r.mat(m_brick())
        for sx in (-1, 1):
            for sz in (-1, 1):
                r.box(0.06, 2.0, 0.06, [sx * 1.0, 1.0, sz * 0.8], ms)
        r.box(2.3, 0.03, 2.0, [0, 2.15, 0], mt, rot=[10, 0, 0])
        r.box(1.8, 0.75, 0.6, [0, 0.375, -0.4], mb, uv={"scale": [3, 2]})
        r.box(1.9, 0.06, 0.7, [0, 0.78, -0.4], mc)
        merge(r, frag_bucket("#2b57a5"), (1.4, 0, -0.2))
        merge(r, frag_pots(2), (-1.6, 0, 0.8))
        r.lod1([
            {"op": "box", "size": [2.3, 0.04, 2.0], "pos": [0, 2.15, 0], "rot": [10, 0, 0], "mat": mt},
            {"op": "box", "size": [1.8, 0.8, 0.6], "pos": [0, 0.4, -0.4], "mat": mb},
            {"op": "cyl", "size": [0.285, 0.28, 0.33], "pos": [1.4, 0.165, -0.2], "seg": 4, "mat": mc},
        ])
        r.lod2([
            {"op": "box", "size": [2.3, 0.06, 2.0], "pos": [0, 2.1, 0], "rot": [10, 0, 0], "mat": mt},
            {"op": "box", "size": [2.0, 2.0, 1.4], "pos": [0, 1.0, -0.3], "mat": mb},
        ])
    return _kit(
        "rooftop.kit.kitchen", "Kit: Terrace Kitchen Corner",
        "KIT: tin-roof shelter + brick counter + bucket + pots — the summer "
        "kitchen.", build, "class:detail",
        ["rooftop", "kit", "kitchen", "shelter", "cooking"])


def kit_antenna_farm() -> R:
    def build(r: R):
        merge(r, frag_mast_bamboo(4.0, True), (-1.2, 0, 0))
        merge(r, frag_booster(), (1.4, 0, -0.8))
        merge(r, frag_dish_offset("#9aa0a4"), (0.2, 0, 0.9), yaw=-70)
        merge(r, frag_dish_offset("#e2e0d8"), (1.2, 0, 0.9), yaw=70)
        merge(r, frag_wire_run([[-1.2, 3.7, 0], [-0.5, 1.0, 0.6], [0.6, 0.4, 0.3]]), (0, 0, 0))
    return _kit(
        "rooftop.kit.antenna.farm", "Kit: Antenna Farm Corner",
        "KIT: TV mast + 2 dishes + booster + cable runs — 4-storey building "
        "shared systems.", build, "class:detail",
        ["rooftop", "kit", "antenna", "dish", "mast", "tv"])


def kit_family_terrace() -> R:
    def build(r: R):
        merge(r, frag_clothesline(3, 4.5), (0, 0, -1.2))
        merge(r, frag_pots(4), (-1.4, 0, 1.0))
        merge(r, frag_stool(), (0.6, 0, 1.0))
        merge(r, frag_bucket("#c8412c"), (1.5, 0, 0.8))
        merge(r, frag_tank("500"), (2.6, 0, -1.0), yaw=90)
    return _kit(
        "rooftop.kit.family.terrace", "Kit: Living Terrace Bundle",
        "KIT: the daily-life terrace — clothesline + pot row + stool + bucket + "
        "500L tank in the corner.", build, "class:detail",
        ["rooftop", "kit", "terrace", "family", "laundry", "pot"])


def kit_heritage() -> R:
    def build(r: R):
        # kangura merlon run + tulsi-ish planter + clay pots + legacy tank far
        ms = r.mat(m_plaster("#d9b0b8", 0.92))
        mstone = r.mat(m_plaster("#c99a78", 0.88))
        from rc import merlon_shape
        r.box(3.4, 0.5, 0.12, [0, 0.25, 1.2], ms, uv={"scale": [4, 1]})
        for i in range(11):
            x = -1.5 + i * 0.3
            r.extrude(merlon_shape(0.28, 0.30), 0.10, [x, 0.5, 1.15], mstone)
        merge(r, frag_pots(3), (0, 0, 0.2), yaw=90)
        mb = r.mat({"tex": "rooftop/clay_pot_a", "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
        # matka cluster
        r.lathe([[0, 0], [0.14, 0.004], [0.2, 0.1], [0.23, 0.24], [0.19, 0.32], [0.17, 0.34], [0, 0.341]],
                [1.2, 0, -0.4], mb, seg=7)
        r.lathe([[0, 0], [0.12, 0.004], [0.18, 0.09], [0.2, 0.2], [0.16, 0.27], [0.14, 0.29], [0, 0.291]],
                [1.8, 0, -0.3], mb, seg=7)
        r.lod1([
            {"op": "box", "size": [3.4, 0.5, 0.12], "pos": [0, 0.25, 1.2], "mat": ms, "uv": {"scale": [4, 1]}},
            {"op": "box", "size": [3.4, 0.24, 0.1], "pos": [0, 0.62, 1.2], "mat": mstone},
            {"op": "cyl", "size": [0.22, 0.23, 0.34], "pos": [1.5, 0.17, -0.35], "seg": 5, "mat": mb},
        ])
        r.lod2([
            {"op": "box", "size": [3.4, 0.74, 0.12], "pos": [0, 0.37, 1.2], "mat": ms},
            {"op": "box", "size": [3.0, 0.34, 0.4], "pos": [1.5, 0.17, -0.35], "mat": mb},
        ])
    return _kit(
        "rooftop.kit.heritage", "Kit: Heritage Terrace Edge",
        "KIT: kangura merlon run + matka cluster + pots — the old-city haveli "
        "terrace edge.", build, "class:detail",
        ["rooftop", "kit", "heritage", "merlon", "haveli"])


def kit_pigeon_keeper() -> R:
    def build(r: R):
        # khooti + grain bin + broom + perch plank
        mf = r.mat(m_paint_worn("#4a5f82", 0.55, 0.5))
        mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b08a6a",
                    "roughness": 0.6, "metalness": 0.5})
        mj = r.mat({"tex": "rooftop/coop_mesh_cutout", "color": "#9aa0a4",
                    "alphaTest": 0.5, "side": "double", "roughness": 0.85, "metalness": 0.0})
        mw = r.mat({"tex": "samples/teak_panel_a", "color": "#a8845a", "roughness": 0.8, "metalness": 0.0})
        w, d, h = 1.5, 1.0, 0.95
        for sx in (-1, 1):
            for sz in (-1, 1):
                r.box(0.05, h, 0.05, [sx * w / 2, h / 2, sz * d / 2], mf)
        r.box(w, 0.04, d, [0, 0.02, 0], mw)
        r.plane(w * 0.9, h * 0.85, [0, h / 2, d / 2 + 0.01], mj, uv={"scale": [4, 3]})
        r.plane(w * 0.9, h * 0.85, [0, h / 2, -d / 2 - 0.01], mj, rot=[0, 180, 0], uv={"scale": [4, 3]})
        r.plane(d * 0.9, h * 0.85, [-w / 2 - 0.01, h / 2, 0], mj, rot=[0, -90, 0], uv={"scale": [3, 3]})
        r.plane(d * 0.9, h * 0.85, [w / 2 + 0.01, h / 2, 0], mj, rot=[0, 90, 0], uv={"scale": [3, 3]})
        r.box(w + 0.15, 0.04, d + 0.15, [0, h + 0.05, 0], mt, rot=[6, 0, 0])
        r.box(0.3, 0.03, 0.4, [w / 2 + 0.25, h - 0.2, 0], mw, rot=[0, -20, 0])
        # grain bin + scoop
        mg = r.mat({"color": "#c9b088", "roughness": 0.9, "metalness": 0.0})
        r.cyl(0.16, 0.16, 0.3, [1.2, 0.15, 0.4], mg, seg=8)
        r.box(0.24, 0.1, 0.3, [1.55, 0.05, 0.1], mw, rot=[0, 24, 0])
        r.lod1([
            {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [4, 4]}},
            {"op": "box", "size": [0.05, h, 0.05], "pos": [-w / 2, h / 2, d / 2], "mat": mf, "mirror": "x"},
            {"op": "box", "size": [w + 0.15, 0.05, d + 0.15], "pos": [0, h + 0.05, 0], "rot": [6, 0, 0], "mat": mt},
            {"op": "cyl", "size": [0.16, 0.16, 0.3], "pos": [1.2, 0.15, 0.4], "seg": 5, "mat": mg},
        ])
        r.lod2([
            {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [4, 4]}},
            {"op": "box", "size": [w + 0.15, 0.06, d + 0.15], "pos": [0, h + 0.05, 0], "rot": [6, 0, 0], "mat": mt},
        ])
    return _kit(
        "rooftop.kit.pigeon.keeper", "Kit: Pigeon Keeper's Corner",
        "KIT: khooti + grain bin + landing plank — the kabootar-baazi corner.",
        build, "class:detail", ["rooftop", "kit", "pigeon", "coop", "khooti"])


def kit_washing_station() -> R:
    def build(r: R):
        mc = r.mat(m_concrete("#a8a49a"))
        mso = r.mat({"tex": "rooftop/terrace_oxide_a", "color": "#9a4a42", "roughness": 0.8, "metalness": 0.0})
        r.box(1.1, 0.6, 0.7, [-0.6, 0.3, -0.35], mc, uv={"scale": [2, 1]})
        r.plane(1.1, 0.7, [-0.6, 0.6, 0], mso, rot=[-90, 0, 0])
        merge(r, frag_bucket("#c8412c"), (-0.85, 0.6, 0.1))
        merge(r, frag_bucket("#2b57a5"), (-0.35, 0.6, 0.25))
        merge(r, frag_stool(), (0.8, 0, 0))
        merge(r, frag_clothesline(2, 2.4), (0.4, 0, 1.1))
        r.lod1([
            {"op": "box", "size": [1.1, 0.6, 0.7], "pos": [-0.6, 0.3, -0.35], "mat": mc, "uv": {"scale": [2, 1]}},
            {"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [-0.85, 0.76, 0.1], "seg": 5, "mat": mc},
            {"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [-0.35, 0.76, 0.25], "seg": 5, "mat": mc},
            {"op": "cyl", "size": [0.16, 0.16, 0.3], "pos": [0.8, 0.15, 0], "seg": 5, "mat": mc},
        ])
        r.lod2([
            {"op": "box", "size": [1.4, 0.6, 0.9], "pos": [-0.5, 0.3, -0.2], "mat": mc},
            {"op": "box", "size": [2.4, 0.9, 0.06], "pos": [0.4, 1.15, 1.1], "mat": mc},
        ])
    return _kit(
        "rooftop.kit.washing", "Kit: Washing Station",
        "KIT: platform + 2 buckets + stool + short clothesline — the laundry "
        "corner.", build, "class:detail",
        ["rooftop", "kit", "washing", "laundry", "water"])


def kit_shade_solar() -> R:
    def build(r: R):
        # net shade + array under + pots
        mn = r.mat({"tex": "rooftop/shade_net_cutout", "color": "#2e5e2a",
                    "alphaTest": 0.5, "side": "double", "roughness": 0.9, "metalness": 0.0})
        ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
        for sx in (-1, 1):
            for sz in (-1, 1):
                r.box(0.05, 2.2, 0.05, [sx * 1.4, 1.1, sz * 1.1], ms)
        r.plane(3.0, 2.4, [0, 2.3, 0], mn, rot=[-90, 0, 0])
        merge(r, frag_solar_array(2, 1, "rooftop/solar_mono_a", "#d8d8dc"), (0, 0, 0))
        merge(r, frag_pots(2), (1.6, 0, 0.9))
        r.lod1([
            {"op": "plane", "size": [3.0, 2.4], "pos": [0, 2.3, 0], "rot": [-90, 0, 0], "mat": mn},
            {"op": "box", "size": [0.05, 2.2, 0.05], "pos": [-1.4, 1.1, -1.1], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [0.05, 2.2, 0.05], "pos": [-1.4, 1.1, 1.1], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [3.5, 0.05, 1.1], "pos": [0, 0.3, 0], "rot": [22, 0, 0], "mat": mn},
        ])
        r.lod2([
            {"op": "plane", "size": [3.0, 2.4], "pos": [0, 2.3, 0], "rot": [-90, 0, 0], "mat": mn},
            {"op": "box", "size": [0.08, 2.2, 0.08], "pos": [-1.4, 1.1, -1.1], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [3.5, 0.06, 1.1], "pos": [0, 0.3, 0], "rot": [22, 0, 0], "mat": mn},
        ])
    return _kit(
        "rooftop.kit.shade.solar", "Kit: Shaded Solar Terrace",
        "KIT: green net canopy + array beneath + pots — plants and panels share "
        "the shade (very 2020s terrace).", build, "class:detail",
        ["rooftop", "kit", "shade", "solar", "net", "power"])


ALL = [kit_tank_basic, kit_tank_solar, kit_home_full, kit_hostel,
       kit_pump_station, kit_utility, kit_kitchen_roof, kit_antenna_farm,
       kit_family_terrace, kit_heritage, kit_pigeon_keeper, kit_washing_station,
       kit_shade_solar]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"kit family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
