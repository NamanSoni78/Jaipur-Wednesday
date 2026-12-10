#!/usr/bin/env python3
"""fam_final.py — final coverage batch: remaining real-variation objects that
close every gap in the rooftop brief (parapet modules, junction combos, rows,
duos, micro props). Each object has distinct geometry."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, merge, m_plaster, m_concrete, m_brick, m_paint_worn, m_rust,
                m_steel_galv, m_bamboo, m_dark, m_cutout, m_plastic, m_wood,
                pot_profile, merlon_shape)
from frags import (frag_tank, frag_stand, frag_bucket, frag_dish_offset,
                   frag_mast_bamboo, frag_booster, frag_ac, frag_cooler,
                   frag_solar_array, frag_etc, frag_clothesline, frag_pots,
                   frag_pump, frag_stool, frag_wire_run)
from fam_kit import _mom_room_frag

PAINT = ["jaipur_pink", "chuna_white", "ochre", "indigo", "teal", "maroon"]
PAINT_C = ["#d98a9a", "#e9e4d6", "#d9a441", "#4a5f82", "#4e8a8b", "#7a2e2e"]
TV = [("black", "#26282a"), ("green", "#2e5e3a"), ("blue", "#3a5f7d"),
      ("white", "#d8d6ce"), ("yellow", "#d8c22e")]


def _f(rid, label, notes, klass, tags, build, post=None) -> R:
    r = R(rid, label, tags + [klass], notes)
    build(r)
    if post:
        post(r)
    r.slim_lods()
    return r.finish()


def _tvar(r):
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plastic_tank" in m["tex"]:
            for nm, c in TV:
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


def _pvar(r):
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plaster_pink" in m["tex"]:
            for nm, c in zip(PAINT, PAINT_C):
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


# ================================================================ parapet ext

def parapet_plain_i() -> R:
    r = R("rooftop.parapet.plain.i", "Plastered Parapet 1.0m with Tile Cap",
          ["rooftop", "parapet", "exterior", "residential"],
          "1.0m plastered parapet with single-row tile coping — the tidy "
          "middle option between concrete and full terracotta.",
          bbox=[2.04, 1.18, 0.19])
    mi = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#c8c2b6"))
    r.box(2.0, 1.0, 0.15, [0, 0.5, 0], mi, uv={"scale": [3, 2]})
    r.box(2.04, 0.06, 0.18, [0, 1.03, 0], mc)
    r.cyl(0.04, 0.04, 2.04, [0, 1.08, 0], r.mat({"tex": "rooftop/clay_pot_a", "color": "#c25a38", "roughness": 0.85}), seg=6, rot=[0, 0, 90])
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.15], "pos": [0, 0.5, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.04, 0.1, 0.18], "pos": [0, 1.05, 0], "mat": mc},
    ])
    r.lod2([{"op": "box", "size": [2.0, 1.1, 0.15], "pos": [0, 0.55, 0], "mat": mi}])
    _pvar(r)
    return r.finish()


def parapet_plain_j() -> R:
    r = R("rooftop.parapet.plain.j", "Painted Parapet 0.95m with Dado Band",
          ["rooftop", "parapet", "exterior", "residential", "painted"],
          "0.95m with a painted dado line at 0.7 — the cheap refresh job.",
          bbox=[2.02, 0.98, 0.17])
    mi = r.mat(m_plaster("#d9a441"))
    mw = r.mat(m_plaster("#7a2e2e", 0.9))
    r.box(2.0, 0.9, 0.15, [0, 0.45, 0], mi, uv={"scale": [3, 2]})
    r.box(2.0, 0.06, 0.155, [0, 0.7, 0], mw)
    r.box(2.02, 0.05, 0.16, [0, 0.925, 0], mi)
    r.lod1([
        {"op": "box", "size": [2.0, 0.9, 0.15], "pos": [0, 0.45, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [2.0, 0.06, 0.155], "pos": [0, 0.7, 0], "mat": mw},
    ])
    r.lod2([{"op": "box", "size": [2.0, 0.95, 0.15], "pos": [0, 0.475, 0], "mat": mi}])
    _pvar(r)
    return r.finish()


def railing_mesh_pipe() -> R:
    r = R("rooftop.parapet.railing.meshpipe", "Mesh + Pipe Composite Railing",
          ["rooftop", "railing", "parapet", "exterior"],
          "Pipe top rail over mesh panel — the composite guard.",
          bbox=[2.0, 0.95, 0.07])
    mg = r.mat(m_paint_worn("#2e4a34", 0.5, 0.6))
    mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#8a9094"))
    r.cyl(0.021, 0.021, 2.0, [0, 0.92, 0], mg, seg=6, rot=[0, 0, 90])
    r.plane(1.9, 0.78, [0, 0.46, 0], mj, uv={"scale": [6, 3]}, _keep1=True, _keep2=True)
    for x in (-0.98, 0, 0.98):
        r.box(0.05, 0.9, 0.05, [x, 0.45, 0], mg)
    r.lod1([
        {"op": "plane", "size": [1.9, 0.78], "pos": [0, 0.46, 0], "mat": mj, "uv": {"scale": [6, 3]}},
        {"op": "cyl", "size": [0.021, 0.021, 2.0], "pos": [0, 0.92, 0], "rot": [0, 0, 90], "seg": 4, "mat": mg},
        {"op": "box", "size": [0.05, 0.9, 0.05], "pos": [-0.98, 0.45, 0], "mat": mg, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [1.9, 0.8], "pos": [0, 0.47, 0], "mat": mj, "uv": {"scale": [6, 3]}},
    ])
    r.variant("green", ["#2e4a34", "#8a9094"])
    r.variant("graphite", ["#3f4348", "#9aa0a4"])
    return r.finish()


# ================================================================ utility trios

def combo_tank_solar_dish() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-1.7, 0, -0.5))
        merge(r, frag_solar_array(2, 1, "rooftop/solar_poly_a", "#b0c0dc"), (0.9, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (1.0, 0, 1.2), yaw=140)
    return _f("rooftop.combo.tank.solar.dish", "Tank + Solar + Dish Corner",
              "The triple utility corner: water, power, TV — one placement.",
              "class:detail", ["rooftop", "combo", "tank", "solar", "dish"], build, _tvar)


def combo_tank_dish_mast() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-1.0, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (0.3, 0, 0.6), yaw=120)
        merge(r, frag_mast_bamboo(3.4, False), (0.9, 0, -0.5))
    return _f("rooftop.combo.tank.dish.mast", "Tank + Dish + Bare Mast",
              "Tank with dish and the retired mast still standing.",
              "class:detail", ["rooftop", "combo", "tank", "dish", "mast"], build, _tvar)


def combo_tank_etc_dish() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-1.3, 0, 0))
        merge(r, frag_etc(14, 1.2), (0.5, 0, 0))
        merge(r, frag_dish_offset("#e2e0d8"), (1.5, 0, 1.0), yaw=-60)
    return _f("rooftop.combo.tank.etc.dish", "Tank + Heater + Dish",
              "Cold tank, hot tank, and the dish — the full water-and-news "
              "corner.", "class:detail",
              ["rooftop", "combo", "tank", "solar", "dish"], build, _tvar)


def combo_cooler_bucket_stool() -> R:
    def build(r: R):
        merge(r, frag_cooler("#8a8f94"), (-0.4, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.5, 0, 0.25))
        merge(r, frag_stool(), (0.9, 0, -0.3))
    return _f("rooftop.combo.cooler.stool", "Cooler + Bucket + Stool",
              "Cooler with bucket and the sit-and-wait stool.",
              "class:default", ["rooftop", "combo", "cooler", "bucket", "stool"], build)


def combo_pump_manifold() -> R:
    def build(r: R):
        merge(r, frag_pump(), (-0.6, 0, 0))
        ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        r.tube([[0.05, 1.0, 0], [0.3, 1.2, 0.1], [0.5, 1.2, -0.3]], 0.02, ms, seg=5)
        r.cyl(0.04, 0.04, 0.1, [0.3, 1.2, 0.1], ms, seg=6, rot=[0, 90, 0])
    return _f("rooftop.combo.pump.manifold", "Pump + Pipe Manifold",
              "Pump with the overhead manifold + valve.",
              "class:default", ["rooftop", "combo", "pump", "pipes", "water"], build)


def combo_meter_cable() -> R:
    def build(r: R):
        mb = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
        ms = r.mat(m_rust())
        mp = r.mat(m_plaster("#e9e4d6"))
        r.box(0.02, 2.4, 1.2, [0, 1.2, -0.08], mp, uv={"scale": [2, 3]})  # wall strip
        r.box(0.3, 0.4, 0.14, [0, 1.6, 0], mb)
        r.cyl(0.01, 0.01, 1.2, [0.1, 0.9, 0.05], ms, seg=5)
        for i in range(3):
            r.tube([[0.05, 1.4, 0], [0.3 + i * 0.1, 1.1, 0.05], [0.4 + i * 0.1, 0.3, 0.1]], 0.006, ms, seg=3)
        r.lod1([
            {"op": "box", "size": [0.3, 0.4, 0.14], "pos": [0, 1.6, 0], "mat": mb},
            {"op": "box", "size": [0.02, 2.4, 1.2], "pos": [0, 1.2, -0.08], "mat": mp, "uv": {"scale": [2, 3]}},
            {"op": "box", "size": [0.3, 0.9, 0.05], "pos": [0.25, 0.75, 0.05], "mat": ms},
        ])
        r.lod2([
            {"op": "box", "size": [0.3, 0.4, 0.16], "pos": [0, 1.6, 0], "mat": mb},
            {"op": "box", "size": [0.02, 2.4, 1.2], "pos": [0, 1.2, -0.08], "mat": mp},
        ])
    return _f("rooftop.combo.meter.cables", "Meter Box + Cable Runs",
              "Meter box with 3 cable runs down the wall — the terrace "
              "power hub.", "class:default",
              ["rooftop", "combo", "meter", "cable", "electrical"], build)


def combo_junk_corner() -> R:
    def build(r: R):
        mjk = r.mat(m_paint_worn("#4e8a8b", 0.6, 0.6))
        mc = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.6))
        mc2 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.6))
        ms = r.mat(m_rust())
        r.box(1.0, 1.85, 0.5, [-0.55, 0.93, 0], mjk, uv={"scale": [2, 3]})  # almirah
        rows = [(-0.05, 0), (0.5, 0), (0.22, 0.32)]
        for x, y in rows:
            r.box(0.55, 0.3, 0.4, [x, y + 0.15, 0], mc if y == 0 else mc2, rot=[0, 6 if y == 0 else -4, 0])
        r.cyl(0.012, 0.012, 1.4, [0.9, 0.7, 0.2], m_wood := r.mat({"color": "#c9a26a", "roughness": 0.85, "metalness": 0.0}), seg=4, rot=[0, 0, 7])
        r.cone(0.08, 0.22, [0.99, 0.11, 0.27], m_wood, seg=5, rot=[0, 0, 83])
        r.lod1([
            {"op": "box", "size": [1.0, 1.85, 0.5], "pos": [-0.55, 0.93, 0], "mat": mjk, "uv": {"scale": [2, 3]}},
            {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [-0.05, 0.15, 0], "rot": [0, 6, 0], "mat": mc},
            {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.5, 0.15, 0], "rot": [0, 6, 0], "mat": mc, "mirror": "x"},
            {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.22, 0.47, 0], "rot": [0, -4, 0], "mat": mc2},
        ])
        r.lod2([
            {"op": "box", "size": [1.0, 1.9, 0.52], "pos": [-0.55, 0.95, 0], "mat": mjk},
            {"op": "box", "size": [1.2, 0.65, 0.42], "pos": [0.25, 0.32, 0], "mat": mc},
        ])
    return _f("rooftop.combo.junk.corner", "Junk Corner (Almirah + Crates + Broom)",
              "The terrace junk pile — retired almirah, crates, broom.",
              "class:detail", ["rooftop", "combo", "junk", "storage"], build)


def combo_garden_corner() -> R:
    def build(r: R):
        merge(r, frag_pots(4), (-0.4, 0, 0))
        merge(r, frag_stool(), (0.7, 0, 0.4))
        ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
        r.box(1.4, 0.05, 0.04, [0.2, 1.2, -0.3], ms)
        r.box(0.05, 1.2, 0.05, [-0.45, 0.6, -0.3], ms)
        r.box(0.05, 1.2, 0.05, [0.85, 0.6, -0.3], ms)
    return _f("rooftop.combo.garden.corner", "Gardening Corner with Trellis",
              "Pot row + stool + wall trellis frame — the terrace garden "
              "corner (creeper comes from vegetation).",
              "class:detail", ["rooftop", "combo", "pot", "garden", "trellis"], build)


def combo_pet_corner() -> R:
    def build(r: R):
        mw = r.mat({"tex": "samples/teak_panel_a", "color": "#a8845a", "roughness": 0.8, "metalness": 0.0})
        mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b08a6a", "roughness": 0.6, "metalness": 0.5})
        ms = r.mat(m_steel_galv())
        mb = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
        r.box(0.9, 0.5, 0.6, [0, 0.25, 0], mw)
        r.box(0.9, 0.06, 0.7, [0, 0.53, 0], mt, rot=[10, 0, 0])
        r.box(0.3, 0.34, 0.05, [0, 0.17, 0.3], m_dark := r.mat({"color": "#12100e", "roughness": 1.0, "metalness": 0.0}))
        r.cyl(0.02, 0.02, 0.5, [0.7, 0.25, 0.4], ms, seg=5)
        r.lathe([[0, 0], [0.11, 0.004], [0.13, 0.06], [0.13, 0.1], [0.0, 0.101]], [0.45, 0, 0.5], mb, seg=8)
        r.lod1([
            {"op": "box", "size": [0.9, 0.56, 0.6], "pos": [0, 0.28, 0], "mat": mw},
            {"op": "box", "size": [0.9, 0.06, 0.7], "pos": [0, 0.53, 0], "rot": [10, 0, 0], "mat": mt},
            {"op": "cyl", "size": [0.13, 0.13, 0.1], "pos": [0.45, 0.05, 0.5], "seg": 5, "mat": mb},
        ])
        r.lod2([
            {"op": "box", "size": [0.9, 0.6, 0.65], "pos": [0, 0.3, 0], "mat": mw},
        ])
    return _f("rooftop.combo.pet.corner", "Dog Kennel + Bowl + Chain Post",
              "Kennel with food bowl and the chain post — the terrace guard's "
              "spot.", "class:default", ["rooftop", "combo", "doghouse", "pet"], build)


def combo_night_light() -> R:
    def build(r: R):
        mb = r.mat(m_bamboo())
        ml = r.mat({"color": "#fff2d0", "roughness": 0.2, "metalness": 0.0,
                    "emissive": "#ffd9a0", "emissiveIntensity": 2.4})
        ms = r.mat(m_rust())
        r.cyl(0.02, 0.03, 2.4, [0, 1.2, 0], mb, seg=6, uv={"scale": [1, 2]})
        r.cyl(0.008, 0.008, 0.5, [0.15, 2.25, 0], mb, seg=4, rot=[0, 0, -20])
        r.cyl(0.035, 0.035, 0.09, [0.32, 2.44, 0], ml, seg=6)
        r.tube([[0.06, 2.24, 0], [0.06, 0.5, 0.05], [0.06, 0.1, 0.3]], 0.003, ms, seg=3)
        merge(r, frag_stool(), (0.5, 0, 0.3))
        r.anchor("lightEmit", [0.32, 2.44, 0])
        r.lod1([
            {"op": "cyl", "size": [0.02, 0.03, 2.4], "pos": [0, 1.2, 0], "seg": 4, "mat": mb},
            {"op": "cyl", "size": [0.035, 0.035, 0.09], "pos": [0.32, 2.44, 0], "seg": 4, "mat": ml},
            {"op": "cyl", "size": [0.16, 0.16, 0.04], "pos": [0.5, 0.28, 0.3], "seg": 4, "mat": mb},
        ])
        r.lod2([
            {"op": "box", "size": [0.05, 2.4, 0.05], "pos": [0, 1.2, 0], "mat": mb},
            {"op": "box", "size": [0.08, 0.1, 0.08], "pos": [0.32, 2.44, 0], "mat": ml},
        ])
    return _f("rooftop.combo.night.light", "Bulb Pole + Stool Corner",
              "Night bulb over the sitting stool — the terrace evening spot "
              "(emissive at night).", "class:default",
              ["rooftop", "combo", "light", "emissive"], build)


def combo_flag_bulbs() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#e8e6e0", 0.5, 0.7))
        mf = r.mat({"tex": "samples/fabric_weave_a", "color": "#e07820", "roughness": 0.9, "metalness": 0.0})
        ml = r.mat({"color": "#fff2d0", "roughness": 0.2, "metalness": 0.0,
                    "emissive": "#ffd9a0", "emissiveIntensity": 2.4})
        mc = r.mat(m_concrete("#a8a49a"))
        r.cyl(0.035, 0.045, 3.2, [0, 1.6, 0], ms, seg=7)
        r.sphere(0.05, [0, 3.25, 0], ms, seg=5)
        r.plane(0.6, 0.4, [0.32, 2.6, 0], mf, rot=[0, 90, 0])
        r.box(0.45, 0.3, 0.45, [0, 0.15, 0], mc)
        for i in range(4):
            t = (i + 1) / 5.0
            r.sphere(0.025, [0.32, 3.0 - t * 1.9, 0], ml, seg=4)
        r.lod1([
            {"op": "cyl", "size": [0.035, 0.045, 3.2], "pos": [0, 1.6, 0], "seg": 4, "mat": ms},
            {"op": "box", "size": [0.45, 0.3, 0.45], "pos": [0, 0.15, 0], "mat": mc},
        ])
        r.lod2([
            {"op": "cyl", "size": [0.04, 0.05, 3.2], "pos": [0, 1.6, 0], "seg": 3, "mat": ms},
            {"op": "box", "size": [0.45, 0.3, 0.45], "pos": [0, 0.15, 0], "mat": mc},
        ])
    return _f("rooftop.combo.flag.bulbs", "Flag Pole with Festival Bulbs",
              "Flag pole + hanging bulb chain — August 15th on the terrace.",
              "class:default", ["rooftop", "combo", "flag", "festival", "emissive"], build)


# ================================================================ rows & duos

def ac_row6() -> R:
    def build(r: R):
        for i in range(6):
            x = -2.75 + i * 1.1
            merge(r, frag_ac(0.87, "#d8d4cc"), (x, 0, 0))
    return _f("rooftop.ac.row6", "AC Row x6 (Hotel Bank)",
              "Six AC outdoor units in a row — the hotel floor's condenser "
              "bank.", "class:detail", ["rooftop", "ac", "hvac", "row"], build)


def cooler_pair() -> R:
    def build(r: R):
        merge(r, frag_cooler("#8a8f94"), (-0.38, 0, 0))
        merge(r, frag_cooler("#7a94a8"), (0.38, 0, 0))
    return _f("rooftop.cooler.pair", "Twin Desert Coolers",
              "Two coolers side by side — one per wing of the flat.",
              "class:detail", ["rooftop", "cooler", "hvac", "pair"], build)


def dish_row4() -> R:
    def build(r: R):
        for i in range(4):
            x = -1.05 + i * 0.7
            merge(r, frag_dish_offset("#9aa0a4" if i % 2 == 0 else "#e2e0d8"), (x, 0, 0), yaw=90)
    return _f("rooftop.dish.row4", "Dish Row x4",
              "Four dishes on the parapet — the four-family wall.",
              "class:detail", ["rooftop", "dish", "tv", "row"], build)


def dish_booster_wires() -> R:
    def build(r: R):
        merge(r, frag_dish_offset("#9aa0a4"), (-0.7, 0, 0), yaw=90)
        merge(r, frag_booster(), (0.6, 0, 0))
        merge(r, frag_wire_run([[-0.7, 0.8, 0.1], [0.1, 0.6, 0.15], [0.4, 0.5, 0.1]]), (0, 0, 0))
        merge(r, frag_wire_run([[0.6, 1.5, 0], [0.7, 0.4, 0.1], [0.9, 0.05, 0.2]]), (0, 0, 0))
    return _f("rooftop.combo.dish.booster.wires", "Dish + Booster + Wire Runs",
              "Dish + booster pole with cable drops — the connectivity pole.",
              "class:detail", ["rooftop", "combo", "dish", "booster", "cable"], build)


def pots_row8() -> R:
    def build(r: R):
        mp = r.mat({"tex": "rooftop/clay_pot_a", "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
        for i in range(8):
            x = -1.4 + i * 0.4
            rr = 0.12 + (i % 3) * 0.02
            r.lathe(pot_profile(rr, 0.26 + (i % 2) * 0.06), [x, 0, 0], mp, seg=6)
        r.lod1([{"op": "cyl", "size": [0.13, 0.15, 0.28], "pos": [x, 0.14, 0], "seg": 4, "mat": mp}
                for x in (-1.4, -0.6, 0.2, 1.0)])
        r.lod2([{"op": "box", "size": [3.0, 0.3, 0.3], "pos": [0, 0.15, 0], "mat": mp}])
    return _f("rooftop.pot.row.8", "Pot Row x8 (Long Border)",
              "Eight pots of mixed size — the full parapet garden border.",
              "class:detail", ["rooftop", "pot", "terrace", "row"], build)


def buckets_nested() -> R:
    def build(r: R):
        m1 = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
        m2 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.55))
        r.lathe([[0, 0], [0.127, 0.002], [0.155, 0.3], [0.16, 0.33], [0.0, 0.331]], [0, 0, 0], m1, seg=8)
        r.lathe([[0, 0], [0.115, 0.002], [0.14, 0.26], [0.145, 0.28], [0.0, 0.281]], [0.02, 0.28, 0.01], m2, seg=7, rot=[0, 0, 4])
        r.lod1([
            {"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [0, 0.165, 0], "seg": 5, "mat": m1},
            {"op": "cyl", "size": [0.13, 0.14, 0.28], "pos": [0.02, 0.42, 0.01], "rot": [0, 0, 4], "seg": 4, "mat": m2},
        ])
        r.lod2([{"op": "cyl", "size": [0.15, 0.16, 0.6], "pos": [0, 0.3, 0], "seg": 4, "mat": m1}])
    return _f("rooftop.bucket.nested", "Nested Bucket Pair",
              "Buckets nested for storage — the after-washing state.",
              "class:default", ["rooftop", "bucket", "water", "household"], build)


def mats_wall_shelf() -> R:
    def build(r: R):
        mc = r.mat({"tex": "rooftop/clay_pot_a", "color": "#a85a34", "roughness": 0.85, "metalness": 0.0})
        mw = r.mat(m_wood())
        r.box(1.0, 0.04, 0.3, [0, 0.75, 0], mw)  # shelf
        r.box(0.05, 0.75, 0.3, [-0.47, 0.375, 0], mw, mirror="x")
        r.lathe([[0, 0], [0.14, 0.004], [0.2, 0.1], [0.23, 0.24], [0.19, 0.32], [0.17, 0.34], [0, 0.341]], [-0.25, 0.77, 0], mc, seg=7)
        r.lathe([[0, 0], [0.12, 0.004], [0.18, 0.09], [0.2, 0.2], [0.16, 0.27], [0.14, 0.29], [0, 0.291]], [0.25, 0.77, 0], mc, seg=7)
        r.cyl(0.04, 0.03, 0.09, [0.05, 0.81, 0], r.mat({"color": "#c8ccd0", "roughness": 0.2, "metalness": 0.9}), seg=5)
        r.lod1([
            {"op": "box", "size": [1.0, 0.04, 0.3], "pos": [0, 0.75, 0], "mat": mw},
            {"op": "cyl", "size": [0.2, 0.22, 0.34], "pos": [-0.25, 0.94, 0], "seg": 5, "mat": mc, "mirror": "x"},
        ])
        r.lod2([
            {"op": "box", "size": [1.0, 0.04, 0.3], "pos": [0, 0.75, 0], "mat": mw},
            {"op": "box", "size": [0.9, 0.3, 0.25], "pos": [0, 0.9, 0], "mat": mc},
        ])
    return _f("rooftop.pot.matka.shelf", "Matka Shelf on Brackets",
              "Wooden shelf + matka + surahi + glass — the water-drinking "
              "station.", "class:default",
              ["rooftop", "pot", "matka", "water", "household"], build)


def tiles_border_strip() -> R:
    def build(r: R):
        mt = r.mat({"tex": "rooftop/terrace_mosaic_a", "color": "#ffffff", "roughness": 0.85, "metalness": 0.0})
        r.box(2.5, 0.018, 0.4, [0, 0.01, 0], mt, uv={"scale": [4, 1]})
        r.lod1([{"op": "box", "size": [2.5, 0.02, 0.4], "pos": [0, 0.01, 0], "mat": mt, "uv": {"scale": [4, 1]}}])
        r.lod2([{"op": "box", "size": [2.5, 0.02, 0.4], "pos": [0, 0.01, 0], "mat": mt}])
    return _f("rooftop.terrace.tile.border", "China Mosaic Border Strip",
              "2.5m mosaic border strip — edging the terrace or the mandir "
              "corner.", "class:default",
              ["rooftop", "terrace", "floor", "decal", "mosaic"], build)


def pipes_single_down() -> R:
    def build(r: R):
        mp = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        mb = r.mat(m_paint_worn("#3f4348", 0.5, 0.6))
        r.cyl(0.025, 0.025, 2.4, [0, 1.2, 0], mp, seg=6)
        r.cyl(0.025, 0.025, 0.18, [0, 2.45, 0.08], mp, seg=6, rot=[90, 0, 0])
        for y in (0.6, 1.3, 2.0):
            r.box(0.06, 0.04, 0.06, [0, y, 0.045], mb)
        r.lod1([{"op": "cyl", "size": [0.025, 0.025, 2.4], "pos": [0, 1.2, 0], "seg": 4, "mat": mp},
                {"op": "box", "size": [0.06, 0.04, 0.06], "pos": [0, 0.6, 0.045], "mat": mb}])
        r.lod2([{"op": "box", "size": [0.06, 2.5, 0.06], "pos": [0, 1.25, 0], "mat": mp}])
    return _f("rooftop.pipes.down.single", "Single Down-Run Pipe",
              "One 50mm PVC down-run with elbow and 3 brackets.",
              "class:default", ["rooftop", "pipes", "plumbing", "drain"], build)


def pipes_floor_drain_single() -> R:
    def build(r: R):
        mp = r.mat(m_paint_worn("#d8dcd8", 0.5, 0.0))
        mg = r.mat(m_concrete("#8a8478"))
        r.cyl(0.12, 0.12, 0.04, [0, 0.02, 0], mg, seg=7)
        r.sphere(0.07, [0, 0.05, 0], mp, seg=6)
        r.lod1([{"op": "cyl", "size": [0.12, 0.12, 0.04], "pos": [0, 0.02, 0], "seg": 5, "mat": mg},
                {"op": "cyl", "size": [0.07, 0.07, 0.06], "pos": [0, 0.03, 0], "seg": 4, "mat": mp}])
        r.lod2([{"op": "box", "size": [0.26, 0.08, 0.26], "pos": [0, 0.04, 0], "mat": mg}])
    return _f("rooftop.pipes.drainpoint.single", "Floor Drain Point (Single)",
              "Single drain point with gravel collar + dome grate.",
              "class:default", ["rooftop", "pipes", "drain", "micro"], build)


def turbo_pair() -> R:
    def build(r: R):
        ms = r.mat(m_steel_galv())
        for x in (-0.35, 0.35):
            r.cyl(0.14, 0.14, 0.4, [x, 0.2, 0], ms, seg=7)
            r.lathe([[0, 0], [0.13, 0.02], [0.15, 0.1], [0.12, 0.16], [0, 0.17]], [x, 0.4, 0], ms, seg=7)
            for k in range(6):
                a = 60.0 * k
                xx = x + 0.11 * math.cos(math.radians(a))
                zz = 0.11 * math.sin(math.radians(a))
                r.box(0.04, 0.12, 0.02, [xx, 0.48, zz], ms, rot=[0, -a + 90, 20])
        r.lod1([
            {"op": "cyl", "size": [0.14, 0.14, 0.4], "pos": [-0.35, 0.2, 0], "seg": 5, "mat": ms, "mirror": "x"},
            {"op": "cyl", "size": [0.15, 0.14, 0.2], "pos": [-0.35, 0.5, 0], "seg": 5, "mat": ms, "mirror": "x"},
        ])
        r.lod2([{"op": "box", "size": [0.95, 0.65, 0.3], "pos": [0, 0.32, 0], "mat": ms}])
    return _f("rooftop.vent.turbo.pair", "Turbo Ventilator Pair",
              "Two turbo vents — the standard pair install.",
              "class:detail", ["rooftop", "vent", "ventilator", "pair"], build)


def chimney_ridge() -> R:
    def build(r: R):
        mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
        r.cyl(0.11, 0.11, 2.2, [0, 1.1, 0], mp, seg=8)
        r.cone(0.16, 0.18, [0, 2.25, 0], mp, seg=7)
        r.cyl(0.02, 0.02, 0.12, [0, 2.35, 0], mp, seg=4)
        for y in (0.5, 1.3):
            r.box(0.04, 0.04, 0.24, [0, y, 0.1], mp)
        r.lod1([
            {"op": "cyl", "size": [0.11, 0.11, 2.2], "pos": [0, 1.1, 0], "seg": 5, "mat": mp},
            {"op": "cone", "size": [0.16, 0.18], "pos": [0, 2.25, 0], "seg": 5, "mat": mp},
        ])
        r.lod2([{"op": "box", "size": [0.22, 2.4, 0.22], "pos": [0, 1.2, 0], "mat": mp}])
    return _f("rooftop.chimney.ridge", "Ridge Chimney Stack (Tall)",
              "2.2m ridge chimney with cowl — the long kitchen run.",
              "class:default", ["rooftop", "chimney", "kitchen"], build)


def cowl_row_ridge() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
        for x in (-0.8, -0.27, 0.27, 0.8):
            r.cyl(0.09, 0.1, 0.4, [x, 0.2, 0], ms, seg=7)
            r.lathe([[0, 0], [0.12, 0.02], [0.13, 0.1], [0.05, 0.16], [0, 0.17]], [x, 0.4, 0], ms, seg=7)
        r.lod1([
            {"op": "cyl", "size": [0.09, 0.1, 0.4], "pos": [x, 0.2, 0], "seg": 4, "mat": ms} for x in (-0.8, -0.27, 0.27, 0.8)
        ])
        r.lod2([{"op": "box", "size": [2.0, 0.55, 0.24], "pos": [0, 0.28, 0], "mat": ms}])
    return _f("rooftop.vent.cowl.row", "Bathroom Vent Cowl Row (4)",
              "Four static vent cowls — the bathroom shaft terminations in a "
              "row.", "class:detail", ["rooftop", "vent", "ventilator", "row"], build)


def ladder_aluminum() -> R:
    def build(r: R):
        ms = r.mat(m_steel_galv())
        for sx in (-1, 1):
            r.box(0.05, 1.8, 0.03, [sx * 0.22, 0.9, 0], ms, rot=[0, 0, sx * 8])
        for i in range(5):
            r.cyl(0.012, 0.012, 0.44, [0, 0.3 + i * 0.35, 0.03], ms, seg=4, rot=[0, 0, 90])
        r.lod1([
            {"op": "box", "size": [0.05, 1.8, 0.03], "pos": [-0.22, 0.9, 0], "rot": [0, 0, 8], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [0.44, 0.03, 0.03], "pos": [0, 1.0, 0.03], "mat": ms},
        ])
        r.lod2([{"op": "box", "size": [0.45, 1.8, 0.06], "pos": [0, 0.9, 0], "mat": ms}])
    return _f("rooftop.ladder.aluminum", "Aluminum Step Ladder",
              "Aluminium ladder leaning at the wall (the tank-cleaning "
              "ladder).", "class:default", ["rooftop", "ladder", "hardware"], build)


def wash_pump_stn() -> R:
    def build(r: R):
        mc = r.mat(m_concrete("#a8a49a"))
        r.box(1.1, 0.6, 0.7, [-0.5, 0.3, -0.35], mc, uv={"scale": [2, 1]})
        merge(r, frag_pump(), (0.7, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (-0.75, 0.6, 0.1))
    return _f("rooftop.combo.wash.pump", "Washing Platform + Pump",
              "Platform + pump + bucket — the powered washing corner.",
              "class:detail", ["rooftop", "combo", "washing", "pump", "water"], build)


def quilt_rack() -> R:
    def build(r: R):
        mq = r.mat({"tex": "samples/fabric_weave_a", "color": "#b05a4a", "roughness": 0.95, "metalness": 0.0})
        ms = r.mat(m_rust())
        # wall stub + horizontal rail
        mi = r.mat(m_plaster("#e9e4d6"))
        r.box(1.8, 0.9, 0.1, [0, 0.45, 0], mi, uv={"scale": [2, 2]})
        r.box(1.6, 0.04, 0.04, [0, 0.75, 0.12], ms)
        r.box(0.04, 0.75, 0.04, [-0.78, 0.375, 0.1], ms, mirror="x")
        # quilts over the rail
        r.box(0.7, 0.5, 0.16, [-0.35, 0.5, 0.12], mq, rot=[0, 3, 0])
        r.box(0.6, 0.45, 0.14, [0.35, 0.52, 0.12], mq, rot=[0, -4, 0])
        r.lod1([
            {"op": "box", "size": [1.8, 0.9, 0.1], "pos": [0, 0.45, 0], "mat": mi, "uv": {"scale": [2, 2]}},
            {"op": "box", "size": [1.3, 0.45, 0.16], "pos": [0, 0.5, 0.12], "mat": mq},
        ])
        r.lod2([
            {"op": "box", "size": [1.8, 0.9, 0.1], "pos": [0, 0.45, 0], "mat": mi},
            {"op": "box", "size": [1.3, 0.5, 0.16], "pos": [0, 0.5, 0.12], "mat": mq},
        ])
    return _f("rooftop.drying.quilts.rail", "Quilts Drying on Rail",
              "Quilts over a wall-mounted rail — the sunny-January sight.",
              "class:default", ["rooftop", "drying", "textile", "household"], build)


def decoy_pair() -> R:
    def build(r: R):
        mp = r.mat(m_paint_worn("#b59a6a", 0.6, 0.2))
        md = r.mat(m_dark("#26282a"))
        for x in (-0.25, 0.25):
            r.lathe([[0, 0], [0.07, 0.02], [0.1, 0.12], [0.05, 0.28], [0, 0.281]], [x, 0.5, 0], mp, seg=7)
            r.sphere(0.06, [x, 0.78, 0], mp, seg=5)
            r.cone(0.015, 0.04, [x, 0.84, 0.05], md, seg=4)
            r.sphere(0.014, [x - 0.035, 0.8, 0.03], md, seg=4, mirror="x")
            r.box(0.04, 0.5, 0.04, [x, 0.25, 0], mp)
        r.lod1([
            {"op": "cyl", "size": [0.09, 0.08, 0.3], "pos": [-0.25, 0.62, 0], "seg": 5, "mat": mp, "mirror": "x"},
            {"op": "box", "size": [0.04, 0.5, 0.04], "pos": [-0.25, 0.25, 0], "mat": mp, "mirror": "x"},
        ])
        r.lod2([
            {"op": "box", "size": [0.12, 0.3, 0.12], "pos": [-0.25, 0.65, 0], "mat": mp, "mirror": "x"},
            {"op": "box", "size": [0.04, 0.5, 0.04], "pos": [-0.25, 0.25, 0], "mat": mp, "mirror": "x"},
        ])
    return _f("rooftop.bird.decoy.pair", "Twin Owl Decoys",
              "Two plastic owls — escalation in the pigeon war.",
              "class:detail", ["rooftop", "bird", "deterrent", "micro"], build)


ALL = [parapet_plain_i, parapet_plain_j, railing_mesh_pipe,
       combo_tank_solar_dish, combo_tank_dish_mast, combo_tank_etc_dish,
       combo_cooler_bucket_stool, combo_pump_manifold, combo_meter_cable,
       combo_junk_corner, combo_garden_corner, combo_pet_corner,
       combo_night_light, combo_flag_bulbs,
       ac_row6, cooler_pair, dish_row4, dish_booster_wires, pots_row8,
       buckets_nested, mats_wall_shelf, tiles_border_strip,
       pipes_single_down, pipes_floor_drain_single,
       turbo_pair, chimney_ridge, cowl_row_ridge, ladder_aluminum,
       wash_pump_stn, quilt_rack, decoy_pair]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"final family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
