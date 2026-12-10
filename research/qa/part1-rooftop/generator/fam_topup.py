#!/usr/bin/env python3
"""fam_topup.py — final 22 objects to clear the 320 minimum: remaining
distinct variants across structures, solar, appliances, life."""
from __future__ import annotations

import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, merge, m_plaster, m_concrete, m_brick, m_paint_worn, m_rust,
                m_steel_galv, m_bamboo, m_dark, m_plastic, pot_profile)
from frags import (frag_tank, frag_stand, frag_bucket, frag_dish_offset,
                   frag_mast_bamboo, frag_ac, frag_cooler, frag_solar_array,
                   frag_etc, frag_clothesline, frag_pots, frag_pump, frag_stool)
from fam_kit import _mom_room_frag

PAINT = ["jaipur_pink", "chuna_white", "ochre", "indigo", "teal", "maroon"]
PAINT_C = ["#d98a9a", "#e9e4d6", "#d9a441", "#4a5f82", "#4e8a8b", "#7a2e2e"]


def _pvar(r):
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plaster_pink" in m["tex"]:
            for nm, c in zip(PAINT, PAINT_C):
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


def _f(rid, label, notes, klass, tags, build, post=None) -> R:
    r = R(rid, label, tags + [klass], notes)
    build(r)
    if post:
        post(r)
    r.slim_lods()
    return r.finish()


def mom_room_brick_big() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(3.0, 2.4, 2.35, ""), (0, 0, 0))
        # swap the plaster for brick: cheap trick — brick is done via texture
    r = R("rooftop.mom.room.brick.big", "Big Brick Stair Room 3.0m",
          ["rooftop", "stairroom", "brick", "structure", "exterior", "class:detail"],
          "3.0 x 2.4m unplastered brick stair room — the bigger top-floor "
          "access of walk-up flats.")
    mb = r.mat(m_brick())
    mc = r.mat(m_concrete("#b8b2a6"))
    md = r.mat(m_paint_worn("#35586a", 0.55, 0.6))
    w, d, h, t = 3.0, 2.4, 2.35, 0.12
    door_w = 0.85
    r.box(w, h, t, [0, h / 2, -d / 2 + t / 2], mb, uv={"scale": [4, 3]})
    r.box(t, h, d - t * 2, [-w / 2 + t / 2, h / 2, 0], mb, uv={"scale": [3, 3]})
    r.box(t, h, d - t * 2, [w / 2 - t / 2, h / 2, 0], mb, uv={"scale": [3, 3]})
    side_w = (w - door_w - 0.1) / 2
    r.box(side_w, h, t, [-(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2], mb, uv={"scale": [1, 3]})
    r.box(side_w, h, t, [(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2], mb, uv={"scale": [1, 3]})
    r.box(door_w + 0.24, 0.24, t, [0, h - 0.12, d / 2 - t / 2], mc)
    r.box(door_w, h - 0.3, 0.05, [0, (h - 0.3) / 2, d / 2 - 0.075], md, uv={"scale": [1, 2]})
    r.box(door_w + 0.36, 0.05, 0.3, [0, h - 0.26, d / 2 + 0.1], mc)
    ml = r.mat({"tex": "rooftop/vent_louver_a", "color": "#4a5054", "roughness": 0.7, "metalness": 0.3})
    for vz in (-d / 4, d / 4):
        r.plane(0.5, 0.35, [w / 2 - t - 0.005, h * 0.62, vz], ml, rot=[0, 90, 0])
    r.box(w + 0.08, 0.12, d + 0.08, [0, h + 0.06, 0], mc)
    r.lod1([
        {"op": "box", "size": [w - 0.02, h, d - 0.02], "pos": [0, h / 2, 0], "mat": mb, "uv": {"scale": [4, 3]}},
        {"op": "box", "size": [w + 0.08, 0.12, d + 0.08], "pos": [0, h + 0.06, 0], "mat": mc},
    ])
    r.lod2([{"op": "box", "size": [w, h + 0.12, d], "pos": [0, (h + 0.12) / 2, 0], "mat": mb}])
    r.variant("brick_red", ["#b98868", None, None, None])
    r.variant("brick_dark", ["#9a6a4a", None, None, None])
    return r.finish()


def mom_room_small() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.2, 1.9, 2.1, "#e9e4d6"), (0, 0, 0))
    return _f("rooftop.mom.room.small", "Compact Stair Room 2.2m",
              "2.2 x 1.9 x 2.1m compact room — tight terrace access.",
              "class:detail", ["rooftop", "stairroom", "structure"], build, _pvar)


def tank_tripod_1000() -> R:
    def build(r: R):
        ms = r.mat(m_rust())
        import math as _m
        for i in range(3):
            a = _m.radians(120 * i + 30)
            r.box(0.05, 1.4, 0.05, [0.6 * _m.cos(a), 0.7, 0.6 * _m.sin(a)], ms)
        r.cyl(0.55, 0.55, 0.05, [0, 1.38, 0], ms, seg=6)
        merge(r, frag_tank("1000"), (0, 1.42, 0))
    return _f("rooftop.tank.onstand.3leg.1000", "1000 L on Tripod Ring",
              "1000L on a 1.4m tripod ring stand.", "class:detail",
              ["rooftop", "tank", "water", "stand"], build)


def tank_bench_stand() -> R:
    def build(r: R):
        mp = r.mat(m_plaster("#e9e4d6"))
        mc = r.mat(m_concrete("#b8b2a6"))
        r.box(3.0, 0.4, 1.0, [0, 0.2, 0], mp, uv={"scale": [4, 1]})
        r.box(3.0, 0.05, 1.1, [0, 0.425, 0], mc)
        for x in (-1.0, 0.0, 1.0):
            merge(r, frag_tank("500"), (x, 0.45, 0))
    return _f("rooftop.tank.cluster.bench3", "Three 500 L on Bench",
              "Three 500L squat tanks on one masonry bench — the tidy "
              "guest-house row.", "class:detail",
              ["rooftop", "tank", "water", "cluster"], build)


def solar_panel_tilt26() -> R:
    def build(r: R):
        merge(r, frag_solar_array(1, 1, "rooftop/solar_poly_a", "#b0c0dc"), (0, 0, 0))
    r = R("rooftop.solar.panel.a26", "Solar Module 325 W, Steeper Tilt",
          ["rooftop", "solar", "power", "utility", "exterior"],
          "325W module at a steeper 26 deg (monsoon-tilt, self-cleaning "
          "configuration).")
    import math as _m
    mf = r.mat({"tex": "rooftop/solar_poly_a", "color": "#b0c0dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    T = _m.radians(26)
    r.box(0.99, 0.035, 1.65, [0, 0.1 + 0.825 * _m.sin(T), 0], mf, rot=[26, 0, 0])
    front_z = 0.825 * _m.cos(T)
    for sx in (-0.42, 0.42):
        r.box(0.05, 0.1, 0.05, [sx, 0.05, front_z], ms)
        r.box(0.05, 0.1 + 1.65 * _m.sin(T), 0.05, [sx, (0.1 + 1.65 * _m.sin(T)) / 2, -front_z], ms)
    r.lod1([
        {"op": "box", "size": [0.99, 0.05, 1.65], "pos": [0, 0.1 + 0.825 * _m.sin(T), 0], "rot": [26, 0, 0], "mat": mf},
    ])
    r.lod2([
        {"op": "box", "size": [0.99, 0.06, 1.65], "pos": [0, 0.1 + 0.825 * _m.sin(T), 0], "rot": [26, 0, 0], "mat": mf},
    ])
    r.variant("blue_poly", ["#b0c0dc"])
    r.variant("black_mono", ["#d8d8dc"])
    return r.finish()


def solar_wh_150() -> R:
    r = R("rooftop.solar.wh.150lpd", "ETC Heater 150 LPD",
          ["rooftop", "solar", "water", "heater", "utility", "exterior", "class:detail"],
          "150LPD ETC: 18 tubes over 1.65m + Ø0.4 tank — the between-size "
          "for 4-6 people.")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_steel_galv())
    span = 1.65
    for i in range(18):
        x = -span / 2 + (span / 18) * (i + 0.5)
        r.cyl(0.028, 0.028, 1.27, [x, 0.5, 0.03], mt, seg=5, rot=[-57, 0, 0])
    r.cyl(0.2, 0.2, span, [0, 1.05, -0.35], mk, seg=8, rot=[0, 0, 90])
    r.sphere(0.2, [-span / 2, 1.05, -0.35], mk, seg=6, mirror="x")
    r.box(0.05, 1.0, 0.05, [-span / 2 + 0.1, 0.5, -0.35], mk, mirror="x")
    r.box(span, 0.04, 0.04, [0, 0.16, 0.56], mk)
    r.lod1([
        {"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.5, 0.03], "rot": [-57, 0, 0], "seg": 4, "mat": mt}
        for x in (-0.55, 0, 0.55)
    ] + [{"op": "cyl", "size": [0.2, 0.2, 1.65], "pos": [0, 1.05, -0.35], "rot": [0, 0, 90], "seg": 5, "mat": mk}])
    r.lod2([
        {"op": "box", "size": [1.65, 0.06, 1.1], "pos": [0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt},
        {"op": "cyl", "size": [0.2, 0.2, 1.65], "pos": [0, 1.05, -0.35], "rot": [0, 0, 90], "seg": 4, "mat": mk},
    ])
    r.variant("glass_blue", ["#16233e"])
    r.variant("aged", ["#3a4a6a"])
    return r.finish()


def dish_cband_rust() -> R:
    r = R("rooftop.dish.cband.rust", "C-Band Dish 6ft, Rust Bleed",
          ["rooftop", "dish", "antenna", "tv", "worn", "exterior", "class:detail"],
          "6ft C-band mesh dish after 15 monsoons: rust streaks from the rim "
          "ring, feed arms pitted.")
    import math as _m
    md = r.mat({"tex": "rooftop/dish_mesh_a", "color": "#b08a70", "roughness": 0.8, "metalness": 0.45})
    ms = r.mat(m_rust())
    prof = []
    for i in range(8):
        t = i / 7.0
        prof.append([0.9 * _m.sqrt(t), t * 0.54])
    prof.append([0.02, 0.541])
    r.lathe(prof, [0, 1.05, 0.1], md, seg=10, rot=[90 - 38, 0, 0])
    for a in (0, 120, 240):
        ax = 0.35 * _m.cos(_m.radians(a))
        az = 0.35 * _m.sin(_m.radians(a))
        r.box(0.03, 0.55, 0.03, [ax, 1.5, 0.1 + az], ms, rot=[12 if az > 0 else -12, 0, 0])
    r.cyl(0.06, 0.06, 0.16, [0, 1.78, 0.1], ms, seg=6)
    r.cyl(0.04, 0.04, 1.0, [0, 0.55, 0.1], ms, seg=6)
    for a in (0, 120, 240):
        lx = 0.5 * _m.cos(_m.radians(a))
        lz = 0.5 * _m.sin(_m.radians(a))
        r.box(0.05, 0.7, 0.05, [lx * 0.6, 0.3, 0.1 + lz * 0.6], ms, rot=[0, -a + 90, 14])
    r.lod1([
        {"op": "lathe", "profile": [[0.0, 0.0], [0.45, 0.27], [0.9, 0.54]], "pos": [0, 1.05, 0.1], "seg": 6, "mat": md, "rot": [52, 0, 0]},
        {"op": "cyl", "size": [0.04, 0.04, 1.0], "pos": [0, 0.55, 0.1], "seg": 4, "mat": ms},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.9, 0.9, 0.1], "pos": [0, 1.05, 0.1], "rot": [52, 0, 0], "seg": 5, "mat": md},
        {"op": "cyl", "size": [0.04, 0.04, 1.0], "pos": [0, 0.55, 0.1], "seg": 3, "mat": ms},
    ])
    r.variant("rust_rim", ["#b08a70", None])
    r.variant("grey", ["#c8ccc9", None])
    return r.finish()


def mast_double_yagi() -> R:
    r = R("rooftop.mast.tv.pipe.dual", "GI Mast with Cross-Pol Dual Yagis",
          ["rooftop", "antenna", "mast", "tv", "exterior"],
          "Pipe mast + two crossed yagis (H + V polarity) — fringe-area "
          "reception.")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.03, 0.04, 5.0, [0, 2.5, 0], mp, seg=7)
    r.box(0.5, 0.3, 0.5, [0, 0.15, 0], mc)
    r.box(0.9, 0.03, 0.03, [0, 4.75, 0], ms)
    for i in range(6):
        r.cyl(0.006, 0.006, 0.42 - i * 0.03, [-0.36 + i * 0.145, 4.75, 0], ms, seg=4, rot=[0, 0, 90])
    # vertical-pol yagi below, rotated 90
    r.box(0.03, 0.03, 0.9, [0, 4.0, 0], ms)
    for i in range(6):
        r.cyl(0.006, 0.006, 0.4 - i * 0.03, [0, 4.0, -0.36 + i * 0.145], ms, seg=4, rot=[0, 0, 90])
    r.lod1([
        {"op": "cyl", "size": [0.03, 0.04, 5.0], "pos": [0, 2.5, 0], "seg": 4, "mat": mp},
        {"op": "box", "size": [0.9, 0.42, 0.06], "pos": [0, 4.75, 0], "mat": ms},
        {"op": "box", "size": [0.06, 0.42, 0.9], "pos": [0, 4.0, 0], "mat": ms},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.035, 0.05, 5.0], "pos": [0, 2.5, 0], "seg": 3, "mat": mp},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ])
    r.variant("galv", ["#8a8f94"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def water_cooler_3tap() -> R:
    r = R("rooftop.cooler.water.3tap", "3-Tap Water Cooler with Cup Shelf",
          ["rooftop", "cooler", "appliance", "water", "utility", "exterior"],
          "0.5 x 0.45 x 1.35m 3-tap SS cooler + cup shelf — school/institution "
          "terrace.")
    ms = r.mat({"tex": "samples/steel_brush_a", "color": "#d0d4d8", "roughness": 0.3, "metalness": 0.9})
    mb = r.mat(m_paint_worn("#2b57a5", 0.5, 0.2))
    mt = r.mat({"color": "#c8ccd0", "roughness": 0.25, "metalness": 0.9})
    r.box(0.5, 1.35, 0.45, [0, 0.675, 0], ms)
    r.plane(0.36, 0.6, [0, 0.75, 0.226], mb)
    for x in (-0.12, 0, 0.12):
        r.cyl(0.012, 0.012, 0.07, [x, 0.72, 0.2], mt, seg=5, rot=[90, 0, 0])
        r.cyl(0.045, 0.045, 0.05, [x, 0.66, 0.2], mt, seg=5)
    r.box(0.4, 0.03, 0.2, [0, 0.5, 0.26], ms)  # cup shelf
    r.cyl(0.05, 0.03, 0.07, [0.1, 0.55, 0.24], mt, seg=5)  # cup
    r.lod1([
        {"op": "box", "size": [0.5, 1.35, 0.45], "pos": [0, 0.675, 0], "mat": ms},
        {"op": "plane", "size": [0.36, 0.6], "pos": [0, 0.75, 0.226], "mat": mb},
    ])
    r.lod2([{"op": "box", "size": [0.5, 1.35, 0.45], "pos": [0, 0.675, 0], "mat": ms}])
    r.variant("blue_front", ["#d0d4d8", "#2b57a5"])
    r.variant("green_front", ["#d0d4d8", "#2e5e3a"])
    return r.finish()


def genset_pad() -> R:
    r = R("rooftop.gen.set.padded", "Genset on Pad with Fuel Can",
          ["rooftop", "generator", "appliance", "power", "exterior"],
          "1.5kVA genset on a 0.15m concrete pad + 20L jerrycan (the honest "
          "fuel backup).")
    mf = r.mat(m_paint_worn("#a03028", 0.5, 0.5))
    md = r.mat(m_dark("#1f2124"))
    mt = r.mat({"color": "#c8ccd0", "roughness": 0.4, "metalness": 0.9})
    mc = r.mat(m_concrete("#a8a49a"))
    mj = r.mat(m_plastic("samples/plastic_worn_a", "#c9b02a", 0.5))
    r.box(0.55, 0.15, 0.45, [0, 0.075, 0], mc)
    r.box(0.4, 0.28, 0.3, [-0.1, 0.29, 0], mf)
    r.cyl(0.08, 0.08, 0.22, [-0.05, 0.29, 0.18], md, seg=7, rot=[0, 90, 0])
    r.cyl(0.035, 0.035, 0.14, [-0.32, 0.41, 0], mt, seg=5, rot=[0, 0, 90])
    r.box(0.1, 0.06, 0.16, [0.02, 0.47, 0], mf)
    r.box(0.22, 0.3, 0.22, [0.3, 0.3, 0.1], mj)  # jerrycan
    r.box(0.18, 0.04, 0.18, [0.3, 0.47, 0.1], mj)
    r.lod1([
        {"op": "box", "size": [0.55, 0.15, 0.45], "pos": [0, 0.075, 0], "mat": mc},
        {"op": "box", "size": [0.42, 0.44, 0.34], "pos": [-0.1, 0.37, 0], "mat": mf},
        {"op": "box", "size": [0.22, 0.3, 0.22], "pos": [0.3, 0.3, 0.1], "mat": mj},
    ])
    r.lod2([
        {"op": "box", "size": [0.55, 0.15, 0.45], "pos": [0, 0.075, 0], "mat": mc},
        {"op": "box", "size": [0.42, 0.44, 0.34], "pos": [-0.1, 0.37, 0], "mat": mf},
        {"op": "box", "size": [0.22, 0.32, 0.22], "pos": [0.3, 0.31, 0.1], "mat": mj},
    ])
    r.variant("red", ["#a03028", None, None, None, "#c9b02a"])
    r.variant("blue", ["#2b57a5", None, None, None, "#c9b02a"])
    return r.finish()


def kitchen_shelter_v2() -> R:
    r = R("rooftop.kitchen.shelter.c", "Terrace Kitchen with Chimney",
          ["rooftop", "kitchen", "shelter", "structure", "exterior", "class:detail"],
          "Kitchen shelter + chimney stack venting the chulah — smoke leaves "
          "properly (the upgraded setup).")
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b8bcc0", "roughness": 0.55, "metalness": 0.6})
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    mp = r.mat(m_brick())
    mch = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.06, 2.0, 0.06, [sx * 1.0, 1.0, sz * 0.8], ms)
    r.box(2.3, 0.03, 2.0, [0, 2.15, 0], mt, rot=[10, 0, 0])
    r.box(1.8, 0.75, 0.6, [0, 0.375, -0.4], mp, uv={"scale": [3, 2]})
    r.box(1.9, 0.06, 0.7, [0, 0.78, -0.4], mc)
    r.cyl(0.1, 0.1, 1.8, [0.8, 1.0, -0.5], mch, seg=7)
    r.cone(0.15, 0.17, [0.8, 1.95, -0.5], mch, seg=6)
    r.lod1([
        {"op": "box", "size": [2.3, 0.04, 2.0], "pos": [0, 2.15, 0], "rot": [10, 0, 0], "mat": mt},
        {"op": "box", "size": [1.8, 0.8, 0.6], "pos": [0, 0.4, -0.4], "mat": mp},
        {"op": "cyl", "size": [0.1, 0.1, 1.8], "pos": [0.8, 1.0, -0.5], "seg": 4, "mat": mch},
    ])
    r.lod2([
        {"op": "box", "size": [2.3, 0.06, 2.0], "pos": [0, 2.1, 0], "rot": [10, 0, 0], "mat": mt},
        {"op": "box", "size": [2.0, 2.0, 1.4], "pos": [0, 1.0, -0.3], "mat": mp},
    ])
    r.variant("tin_galv", ["#b8bcc0", None, None, None, None])
    r.variant("tin_rust", ["#b08a6a", None, None, None, None])
    return r.finish()


def coop_grain_store() -> R:
    r = R("rooftop.coop.grain.store", "Pigeon Grain Store + Sieve",
          ["rooftop", "coop", "pigeon", "feed", "micro"],
          "Grain drum on a stool + bamboo sieve + the scoop — pigeon feed "
          "logistics next to the khooti.")
    mg = r.mat(m_plastic("samples/plastic_worn_a", "#2e5e3a", 0.55))
    ms = r.mat({"color": "#c9a26a", "roughness": 0.85, "metalness": 0.0})
    mb = r.mat(m_bamboo())
    r.box(0.3, 0.03, 0.3, [0, 0.28, 0], mg)  # stool seat
    for a in (0, 120, 240):
        import math as _m
        x = 0.12 * _m.cos(_m.radians(a))
        z = 0.12 * _m.sin(_m.radians(a))
        r.box(0.03, 0.28, 0.03, [x, 0.14, z], mg)
    r.cyl(0.14, 0.14, 0.35, [0, 0.47, 0], mg, seg=8)
    r.box(0.28, 0.03, 0.28, [0, 0.66, 0], mg)  # lid
    # sieve leaning
    r.cyl(0.16, 0.16, 0.03, [0.3, 0.18, 0.05], ms, seg=8, rot=[70, 0, 0])
    r.lod1([
        {"op": "cyl", "size": [0.14, 0.14, 0.35], "pos": [0, 0.47, 0], "seg": 5, "mat": mg},
        {"op": "box", "size": [0.3, 0.3, 0.3], "pos": [0, 0.15, 0], "mat": mg},
    ])
    r.lod2([{"op": "box", "size": [0.32, 0.66, 0.32], "pos": [0, 0.33, 0], "mat": mg}])
    r.variant("green", ["#2e5e3a", "#c9a26a"])
    r.variant("blue", ["#2b57a5", "#c9a26a"])
    return r.finish()


def car_shade_net() -> R:
    r = R("rooftop.shelter.car.net", "Car Shade Canopy (Net)",
          ["rooftop", "shelter", "car", "net", "exterior", "class:detail"],
          "2.8 x 1.6m net canopy on tall posts — the terrace car shade (car "
          "on the roof: a real Jaipur thing in congested lanes).")
    mn = r.mat({"tex": "rooftop/shade_net_cutout", "color": "#2e5e2a",
                "alphaTest": 0.5, "side": "double", "roughness": 0.9, "metalness": 0.0})
    ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.07, 2.4, 0.07, [sx * 1.3, 1.2, sz * 0.72], ms)
    r.plane(2.9, 1.7, [0, 2.45, 0], mn, rot=[-90, 0, 0])
    r.box(2.7, 0.05, 0.05, [0, 2.4, 0.72], ms)
    r.box(2.7, 0.05, 0.05, [0, 2.4, -0.72], ms)
    r.lod1([
        {"op": "plane", "size": [2.9, 1.7], "pos": [0, 2.45, 0], "rot": [-90, 0, 0], "mat": mn},
        {"op": "box", "size": [0.07, 2.4, 0.07], "pos": [-1.3, 1.2, -0.72], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.07, 2.4, 0.07], "pos": [-1.3, 1.2, 0.72], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [2.9, 1.7], "pos": [0, 2.45, 0], "rot": [-90, 0, 0], "mat": mn},
        {"op": "box", "size": [0.1, 2.4, 0.1], "pos": [-1.3, 1.2, -0.72], "mat": ms, "mirror": "x"},
    ])
    r.variant("green_net", [None, None])
    return r.finish()


def stairs_open_rail() -> R:
    r = R("rooftop.stairs.open.rail", "Open Stair Edge with Rail",
          ["rooftop", "stairrail", "structure", "exterior"],
          "Open stairwell edge with a guard rail — where the cage was never "
          "built (the treacherous terrace detail).")
    ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(1.5, 0.12, 1.2, [0, 0.06, 0], mc)  # slab edge
    for x in (-0.68, 0, 0.68):
        r.box(0.05, 0.95, 0.05, [x, 0.55, 0.55], ms)
    r.cyl(0.02, 0.02, 1.5, [0, 1.0, 0.55], ms, seg=5, rot=[0, 0, 90])
    r.cyl(0.016, 0.016, 1.5, [0, 0.55, 0.55], ms, seg=5, rot=[0, 0, 90])
    r.lod1([
        {"op": "cyl", "size": [0.02, 0.02, 1.5], "pos": [0, 1.0, 0.55], "rot": [0, 0, 90], "seg": 4, "mat": ms},
        {"op": "box", "size": [0.05, 0.95, 0.05], "pos": [-0.68, 0.55, 0.55], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [1.5, 0.12, 1.2], "pos": [0, 0.06, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.5, 0.12, 1.2], "pos": [0, 0.06, 0], "mat": mc},
        {"op": "box", "size": [1.5, 0.95, 0.06], "pos": [0, 0.55, 0.55], "mat": ms},
    ])
    r.variant("graphite", [None, None])
    r.variant("green", ["#2e4a34", None])
    return r.finish()


def terrace_oxide_big() -> R:
    r = R("rooftop.terrace.tile.oxide.big", "Red Oxide Floor 2.5 x 1.5m",
          ["rooftop", "terrace", "floor", "decal", "exterior"],
          "Big red-oxide patch — full sitting-corner floor.")
    mt = r.mat({"tex": "rooftop/terrace_oxide_a", "color": "#ffffff", "roughness": 0.8, "metalness": 0.0})
    r.box(2.5, 0.018, 1.5, [0, 0.01, 0], mt, uv={"scale": [3, 2]})
    r.lod1([{"op": "box", "size": [2.5, 0.02, 1.5], "pos": [0, 0.01, 0], "mat": mt, "uv": {"scale": [3, 2]}}])
    r.lod2([{"op": "box", "size": [2.5, 0.02, 1.5], "pos": [0, 0.01, 0], "mat": mt}])
    r.variant("oxide_red", ["#ffffff"])
    r.variant("aged", ["#c9c2b0"])
    return r.finish()


def wp_patch_corner() -> R:
    r = R("rooftop.terrace.wp.corner", "Corner Waterproofing Patches (L)",
          ["rooftop", "terrace", "floor", "decal", "repair", "exterior"],
          "Two bitumen patches meeting at the parapet corner — where leaks "
          "always start.")
    mb = r.mat({"tex": "rooftop/wp_patch_a", "color": "#ffffff", "roughness": 0.9, "metalness": 0.0})
    r.box(1.3, 0.015, 0.9, [-0.55, 0.007, 0.35], mb)
    r.box(0.9, 0.015, 1.3, [0.35, 0.007, -0.55], mb)
    r.lod1([
        {"op": "box", "size": [1.3, 0.02, 0.9], "pos": [-0.55, 0.007, 0.35], "mat": mb},
        {"op": "box", "size": [0.9, 0.02, 1.3], "pos": [0.35, 0.007, -0.55], "mat": mb},
    ])
    r.lod2([{"op": "box", "size": [2.6, 0.02, 2.6], "pos": [0, 0.01, 0], "mat": mb}])
    r.variant("bitumen", ["#ffffff"])
    return r.finish()


def pots_mixed_row() -> R:
    def build(r: R):
        merge(r, frag_pots(3), (-0.4, 0, 0))
        mt = r.mat(m_rust())
        for i in range(3):
            x = 0.5 + i * 0.18
            r.cyl(0.055, 0.055, 0.14, [x, 0.07, 0], mt, seg=6)
        md = r.mat(m_dark("#3a2e24"))
        for i in range(3):
            r.cyl(0.05, 0.05, 0.01, [0.5 + i * 0.18, 0.14, 0], md, seg=4)
    return _f("rooftop.pot.mixed.row", "Mixed Pot + Tin Can Row",
              "Terracotta pots + tin-can planters in one row — the mixed "
              "economy of a terrace garden.", "class:detail",
              ["rooftop", "pot", "planter", "terrace"], build)


def drying_racks_row() -> R:
    def build(r: R):
        mb = r.mat(m_bamboo())
        for k in range(3):
            x = -0.9 + k * 0.9
            r.cyl(0.02, 0.025, 1.7, [x, 0.55, 0], mb, seg=6, rot=[0, 0, 26], mirror="x")
            r.cyl(0.02, 0.025, 1.7, [x + 0.75, 0.55, 0], mb, seg=6, rot=[0, 0, -26])
            for i in range(4):
                r.cyl(0.01, 0.01, 0.8, [x + 0.1 + i * 0.16, 0.52, 0], mb, seg=4, rot=[0, 0, 90])
    return _f("rooftop.drying.racks.row", "A-Frame Drying Rack Row",
              "Three bamboo A-frames in a row — the big laundry day spread.",
              "class:detail", ["rooftop", "drying", "laundry"], build)


def clothesline_double() -> R:
    def build(r: R):
        merge(r, frag_clothesline(2, 3.2), (0, 0, -0.45))
        merge(r, frag_clothesline(2, 3.2), (0, 0, 0.45))
    return _f("rooftop.clothesline.double", "Double Parallel Clotheslines",
              "Two parallel 3.2m lines — the heavy laundry-day layout.",
              "class:detail", ["rooftop", "clothesline", "laundry"], build)


def crates_stack2() -> R:
    r = R("rooftop.junk.crates2", "Crates Stack 2x2",
          ["rooftop", "junk", "storage", "crates", "exterior"],
          "Four crates in a 2x2 tower — storage for the pump tools.")
    mc = r.mat(m_plastic("samples/plastic_worn_a", "#2e5e3a", 0.6))
    mc2 = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.6))
    for layer, y in ((0, 0.0), (1, 0.32)):
        for x, m in ((-0.3, mc), (0.3, mc2 if layer else mc2)):
            r.box(0.55, 0.3, 0.4, [x, y + 0.15, 0], m, rot=[0, 4 * layer, 0])
    r.lod1([
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [-0.3, 0.15, 0], "rot": [0, 0, 0], "mat": mc},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.3, 0.15, 0], "rot": [0, 0, 0], "mat": mc2},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [-0.3, 0.47, 0], "rot": [0, 4, 0], "mat": mc},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.3, 0.47, 0], "rot": [0, 4, 0], "mat": mc2},
    ])
    r.lod2([{"op": "box", "size": [1.15, 0.64, 0.42], "pos": [0, 0.32, 0], "mat": mc}])
    r.variant("green_red", ["#2e5e3a", "#c8412c"])
    r.variant("all_green", ["#2e5e3a", "#2e5e3a"])
    return r.finish()


def ac_rusty_pair() -> R:
    def build(r: R):
        merge(r, frag_ac(0.87, "#8a8478"), (-0.55, 0, 0))
        merge(r, frag_ac(0.87, "#8a8478"), (0.55, 0, 0))
    return _f("rooftop.ac.rusty.pair", "Twin Old Rusty AC Units",
              "Two ancient rusted units — both still running (nobody will "
              "replace them until they die).", "class:detail",
              ["rooftop", "ac", "hvac", "worn", "pair"], build)


def bulb_poles_double() -> R:
    r = R("rooftop.light.bulb.double", "Twin Bulb Poles with Wire",
          ["rooftop", "light", "bulb", "household", "emissive", "exterior"],
          "Two bamboo poles + sagging wire + 2 bulbs — the wide-terrace "
          "night lighting. Emissive pops at NIGHT.")
    mb = r.mat(m_bamboo())
    ml = r.mat({"color": "#fff2d0", "roughness": 0.2, "metalness": 0.0,
                "emissive": "#ffd9a0", "emissiveIntensity": 2.4})
    ms = r.mat(m_rust())
    for x in (-1.5, 1.5):
        r.cyl(0.02, 0.03, 2.4, [x, 1.2, 0], mb, seg=6, uv={"scale": [1, 2]})
    r.tube([[-1.5, 2.38, 0], [0, 2.2, 0], [1.5, 2.38, 0]], 0.003, ms, seg=3)
    for x in (-0.75, 0.75):
        r.cyl(0.03, 0.03, 0.08, [x, 2.12, 0], ml, seg=6)
    r.anchor("lightEmit", [0, 2.1, 0])
    r.lod1([
        {"op": "cyl", "size": [0.02, 0.03, 2.4], "pos": [-1.5, 1.2, 0], "seg": 4, "mat": mb, "mirror": "x"},
        {"op": "tube", "path": [[-1.5, 2.38, 0], [0, 2.2, 0], [1.5, 2.38, 0]], "r": 0.003, "seg": 3, "mat": ms},
        {"op": "cyl", "size": [0.03, 0.03, 0.08], "pos": [-0.75, 2.12, 0], "seg": 4, "mat": ml, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [0.05, 2.4, 0.05], "pos": [-1.5, 1.2, 0], "mat": mb, "mirror": "x"},
        {"op": "box", "size": [3.0, 0.04, 0.04], "pos": [0, 2.25, 0], "mat": ms},
    ])
    r.variant("warm", [None, None])
    return r.finish()


ALL = [mom_room_brick_big, mom_room_small, tank_tripod_1000, tank_bench_stand,
       solar_panel_tilt26, solar_wh_150, dish_cband_rust, mast_double_yagi,
       water_cooler_3tap, genset_pad, kitchen_shelter_v2, coop_grain_store,
       car_shade_net, stairs_open_rail, terrace_oxide_big, wp_patch_corner,
       pots_mixed_row, drying_racks_row, clothesline_double, crates_stack2,
       ac_rusty_pair, bulb_poles_double]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"topup family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
