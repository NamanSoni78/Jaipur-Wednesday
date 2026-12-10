#!/usr/bin/env python3
"""fam_appliance.py — rooftop appliances: AC outdoor units, desert coolers,
water coolers, generators, stabilizers. Real dims in notes."""
from __future__ import annotations

import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, m_paint_worn, m_steel_galv, m_rust, m_concrete, m_plastic, m_dark


def add_ac_unit(r: R, x: float, z: float, w: float, d: float, h: float,
                mat: int, mat_fan: int, mat_lou: int, y0: float = 0.0) -> None:
    """One AC outdoor unit: body + fan face on BOTH long sides (real units show
    the fan on the front + louvers on the side), pipe stubs, feet."""
    # body
    r.box(w, h, d, [x, y0 + 0.08 + h / 2, z], mat)
    # fan face (front, +z) and louver face (back)
    r.plane(w * 0.42, h * 0.7, [x - w * 0.22, y0 + 0.08 + h * 0.5, z + d / 2 + 0.006], mat_fan)
    r.plane(w * 0.5, h * 0.75, [x + w * 0.2, y0 + 0.08 + h * 0.5, z - d / 2 - 0.006],
            mat_lou, rot=[0, 180, 0])
    # side louver strip
    r.plane(d * 0.7, h * 0.5, [x - w / 2 - 0.006, y0 + 0.08 + h * 0.5, z], mat_lou, rot=[0, -90, 0])
    # service pipes (2 stubs + insulation wrap)
    r.cyl(0.014, 0.014, 0.12, [x + w * 0.38, y0 + 0.08 + h * 0.45, z + d / 2], mat, seg=5, rot=[0, 90, 0])
    r.cyl(0.02, 0.02, 0.14, [x + w * 0.38, y0 + 0.08 + h * 0.3, z + d / 2], mat_lou, seg=5, rot=[0, 90, 0])
    # feet
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.06, 0.08, 0.06, [x + sx * (w / 2 - 0.07), y0 + 0.04, z + sz * (d / 2 - 0.07)], mat)


def ac_single() -> R:
    r = R("rooftop.ac.outdoor.a", "AC Outdoor Unit 1.5 Ton",
          ["rooftop", "ac", "appliance", "hvac", "exterior"],
          "Split AC outdoor unit, 1.5T (0.87 x 0.36 x 0.62m — real O'General/Voltas "
          "dims): fan face + louvres + insulated pipe stubs on concrete pads.")
    mat = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#4a5054", "roughness": 0.6, "metalness": 0.3})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(0.4, 0.06, 0.5, [0, 0.03, 0], mc)  # pad
    add_ac_unit(r, 0, 0, 0.87, 0.36, 0.62, mat, mf, ml)
    r.lod1([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
        {"op": "plane", "size": [0.37, 0.43], "pos": [-0.19, 0.39, 0.186], "mat": mf},
        {"op": "box", "size": [0.4, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
    ])
    r.variant("ivory", ["#d8d4cc"])
    r.variant("white", ["#e8e6e0"])
    r.variant("graphite", ["#3f4348"])
    r.variant("beige_old", ["#c9c2b0"])
    return r.finish()


def ac_on_stand() -> R:
    r = R("rooftop.ac.outdoor.stand", "AC Outdoor Unit on Wall Stand",
          ["rooftop", "ac", "appliance", "hvac", "exterior"],
          "Unit on a galvanised wall stand 0.5m up (above the terrace flood line).")
    mat = r.mat(m_paint_worn("#e8e6e0", 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#4a5054", "roughness": 0.6, "metalness": 0.3})
    ms = r.mat(m_steel_galv())
    r.box(0.04, 0.05, 0.04, [-0.35, 0.27, -0.12], ms)
    r.box(0.04, 0.05, 0.04, [-0.35, 0.27, 0.12], ms)
    r.box(0.04, 0.05, 0.04, [0.35, 0.27, -0.12], ms)
    r.box(0.04, 0.05, 0.04, [0.35, 0.27, 0.12], ms)
    r.box(0.8, 0.04, 0.34, [0, 0.52, 0], ms)
    add_ac_unit(r, 0, 0, 0.87, 0.36, 0.62, mat, mf, ml, y0=0.54)
    r.lod1([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.93, 0], "mat": mat},
        {"op": "box", "size": [0.8, 0.55, 0.3], "pos": [0, 0.27, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [0.87, 1.16, 0.36], "pos": [0, 0.68, 0], "mat": mat},
    ])
    r.variant("white", ["#e8e6e0"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def ac_pair() -> R:
    r = R("rooftop.ac.outdoor.pair", "AC Outdoor Units x2 (Two Rooms)",
          ["rooftop", "ac", "appliance", "hvac", "exterior", "class:detail"],
          "Two 1.5T units on one long stand — two-room households.")
    mat = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#4a5054", "roughness": 0.6, "metalness": 0.3})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(2.0, 0.06, 0.5, [0, 0.03, 0], mc)
    add_ac_unit(r, -0.55, 0, 0.87, 0.36, 0.62, mat, mf, ml)
    add_ac_unit(r, 0.55, 0, 0.87, 0.36, 0.62, mat, mf, ml)
    r.lod1([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [-0.55, 0.39, 0], "mat": mat, "mirror": "x"},
        {"op": "box", "size": [2.0, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.9, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
    ])
    r.variant("ivory", ["#d8d4cc"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def ac_row4() -> R:
    r = R("rooftop.ac.outdoor.row4", "AC Row x4 on Long Stand",
          ["rooftop", "ac", "appliance", "hvac", "exterior", "class:detail"],
          "Four 1.5T units in a row (guest-house floor).")
    mat = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#4a5054", "roughness": 0.6, "metalness": 0.3})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(4.0, 0.06, 0.5, [0, 0.03, 0], mc)
    for i, x in enumerate((-1.65, -0.55, 0.55, 1.65)):
        add_ac_unit(r, x, 0, 0.87, 0.36, 0.62, mat, mf, ml)
    r.lod1([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [x, 0.39, 0], "mat": mat}
        for x in (-1.65, -0.55, 0.55, 1.65)
    ] + [{"op": "box", "size": [4.0, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc}])
    r.lod2([
        {"op": "box", "size": [3.9, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
    ])
    r.variant("ivory", ["#d8d4cc"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def ac_old_rusty() -> R:
    r = R("rooftop.ac.outdoor.rusty", "Rusty Old AC Outdoor Unit",
          ["rooftop", "ac", "appliance", "hvac", "exterior", "worn"],
          "20-year-old unit: rust bleed from every seam, grille dented, pad cracked. "
          "'Still cools fine.'")
    mat = r.mat(m_rust())
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#4a3428", "roughness": 0.7, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#5a3a28", "roughness": 0.8, "metalness": 0.2})
    mc = r.mat(m_concrete("#8a8478"))
    r.box(0.4, 0.06, 0.5, [0, 0.03, 0], mc)
    add_ac_unit(r, 0, 0, 0.87, 0.36, 0.62, mat, mf, ml)
    r.lod1([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
    ])
    r.lod2([
        {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
    ])
    r.variant("rust", [None])
    r.variant("grey_prime", ["#8a8f94"])
    return r.finish()


def ac_big() -> R:
    r = R("rooftop.ac.outdoor.2ton", "AC Outdoor Unit 2 Ton Cabinet",
          ["rooftop", "ac", "appliance", "hvac", "exterior"],
          "2-ton side-discharge cabinet (1.07 x 0.38 x 0.79m) — hall units.")
    mat = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    ml = r.mat({"tex": "rooftop/ac_louver_a", "color": "#4a5054", "roughness": 0.6, "metalness": 0.3})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(0.5, 0.06, 0.6, [0, 0.03, 0], mc)
    add_ac_unit(r, 0, 0, 1.07, 0.38, 0.79, mat, mf, ml)
    r.lod1([
        {"op": "box", "size": [1.07, 0.79, 0.38], "pos": [0, 0.475, 0], "mat": mat},
        {"op": "box", "size": [0.5, 0.06, 0.6], "pos": [0, 0.03, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.07, 0.79, 0.38], "pos": [0, 0.475, 0], "mat": mat},
    ])
    r.variant("ivory", ["#d8d4cc"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


# ---------------------------------------------------------------- desert coolers

def desert_cooler(rid: str, label: str, notes: str, body_w: float, body_h: float,
                  body_d: float, stand_h: float, fiber: bool, old: bool) -> R:
    r = R(rid, label, ["rooftop", "cooler", "appliance", "hvac", "exterior"],
          notes)
    if fiber:
        mat = r.mat(m_paint_worn("#7a94a8", 0.5, 0.1))
    else:
        mat = r.mat(m_paint_worn("#8a8f94", 0.55, 0.5))
    if old:
        mat = r.mat(m_rust())
    mw = r.mat({"tex": "rooftop/woodwool_pad_a", "color": "#c9b088", "roughness": 0.9, "metalness": 0.0})
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#2c3134", "roughness": 0.6, "metalness": 0.3})
    mb = r.mat(m_paint_worn("#26282a", 0.5, 0.3))  # fan shroud
    ms = r.mat(m_steel_galv())
    # body (3-side wood wool pads + front fan)
    r.box(body_w, body_h, body_d, [0, stand_h + body_h / 2, 0], mat)
    # wood wool pads: left, right, back
    r.plane(body_d * 0.85, body_h * 0.8, [-body_w / 2 - 0.005, stand_h + body_h / 2, 0], mw, rot=[0, -90, 0])
    r.plane(body_d * 0.85, body_h * 0.8, [body_w / 2 + 0.005, stand_h + body_h / 2, 0], mw, rot=[0, 90, 0])
    r.plane(body_w * 0.85, body_h * 0.8, [0, stand_h + body_h / 2, -body_d / 2 - 0.005], mw, rot=[0, 180, 0])
    # front: fan shroud + fan face
    r.plane(body_w * 0.7, body_h * 0.7, [0, stand_h + body_h / 2, body_d / 2 + 0.01], mf)
    # water tank lip + fill hatch on top
    r.box(body_w + 0.03, 0.06, body_d + 0.03, [0, stand_h + body_h + 0.03, 0], mat)
    # legs / stand
    if stand_h > 0:
        for sx in (-1, 1):
            r.box(0.05, stand_h, 0.05, [sx * (body_w / 2 - 0.06), stand_h / 2, body_d / 2 - 0.06], ms)
            r.box(0.05, stand_h, 0.05, [sx * (body_w / 2 - 0.06), stand_h / 2, -body_d / 2 + 0.06], ms)
    else:
        for sx in (-1, 1):
            r.box(0.06, 0.08, 0.06, [sx * (body_w / 2 - 0.07), 0.04, body_d / 2 - 0.07], ms)
            r.box(0.06, 0.08, 0.06, [sx * (body_w / 2 - 0.07), 0.04, -body_d / 2 + 0.07], ms)
    l1 = [
        {"op": "box", "size": [body_w, body_h, body_d], "pos": [0, stand_h + body_h / 2, 0], "mat": mat},
        {"op": "plane", "size": [body_w * 0.7, body_h * 0.7], "pos": [0, stand_h + body_h / 2, body_d / 2 + 0.01], "mat": mf},
    ]
    l2 = [
        {"op": "box", "size": [body_w, body_h, body_d], "pos": [0, stand_h + body_h / 2, 0], "mat": mat},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("metal_grey", ["#8a8f94"])
    r.variant("fiber_blue", ["#7a94a8"])
    r.variant("rusty", ["#b08a6a"])
    return r.finish()


def cooler_desert_a() -> R:
    return desert_cooler(
        "rooftop.cooler.desert.a", "Desert Cooler (Wood Wool 3-Side)",
        "Personal desert cooler 0.6 x 0.45 x 0.95m: wood-wool pads on 3 sides, big "
        "front fan, water tank at the base — the sound of every Jaipur summer.",
        0.6, 0.95, 0.45, 0.0, fiber=False, old=False)


def cooler_desert_stand() -> R:
    return desert_cooler(
        "rooftop.cooler.desert.stand", "Desert Cooler on Roof Stand",
        "Cooler on a 0.4m steel stand — blows through the stair-room window at "
        "first-floor height.",
        0.6, 0.95, 0.45, 0.4, fiber=False, old=False)


def cooler_fiber() -> R:
    return desert_cooler(
        "rooftop.cooler.desert.fiber", "Fiberglass Desert Cooler (Faded Blue)",
        "Fiber-body cooler, sun-faded blue plastic shell (Symphony-style).",
        0.62, 0.98, 0.5, 0.0, fiber=True, old=False)


def cooler_old() -> R:
    return desert_cooler(
        "rooftop.cooler.desert.old", "Rusty Old Desert Cooler",
        "20-year-old sheet-metal cooler, rust at every seam, pad frame sagging.",
        0.58, 0.9, 0.42, 0.0, fiber=False, old=True)


def cooler_industrial() -> R:
    r = R("rooftop.cooler.desert.big", "Industrial Double-Fan Cooler",
          ["rooftop", "cooler", "appliance", "hvac", "exterior", "class:detail"],
          "1.2 x 1.0 x 1.4m double-fan blower on a heavy stand — cafe/workshop "
          "terrace coolers.")
    mat = r.mat(m_paint_worn("#8a8f94", 0.55, 0.5))
    mw = r.mat({"tex": "rooftop/woodwool_pad_a", "color": "#c9b088", "roughness": 0.9, "metalness": 0.0})
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#2c3134", "roughness": 0.6, "metalness": 0.3})
    ms = r.mat(m_steel_galv())
    r.box(1.2, 1.4, 1.0, [0, 0.75, 0], mat)
    r.plane(0.85, 1.1, [-0.605, 0.75, 0], mw, rot=[0, -90, 0])
    r.plane(0.85, 1.1, [0.605, 0.75, 0], mw, rot=[0, 90, 0])
    r.plane(1.0, 1.1, [0, 0.75, -0.505], mw, rot=[0, 180, 0])
    # two fans front
    r.plane(0.42, 0.42, [-0.25, 0.85, 0.505], mf)
    r.plane(0.42, 0.42, [0.25, 0.85, 0.505], mf)
    r.box(1.26, 0.07, 1.06, [0, 1.45, 0], mat)
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.06, 0.1, 0.06, [sx * 0.55, 0.05, sz * 0.45], ms)
    r.lod1([
        {"op": "box", "size": [1.2, 1.4, 1.0], "pos": [0, 0.75, 0], "mat": mat},
        {"op": "plane", "size": [0.9, 0.9], "pos": [0, 0.85, 0.51], "mat": mf},
    ])
    r.lod2([
        {"op": "box", "size": [1.2, 1.5, 1.0], "pos": [0, 0.75, 0], "mat": mat},
    ])
    r.variant("metal_grey", ["#8a8f94"])
    r.variant("rusty", ["#b08a6a"])
    return r.finish()


def cooler_window() -> R:
    r = R("rooftop.cooler.window", "Window Khadda Cooler (Box-in-Wall)",
          ["rooftop", "cooler", "appliance", "hvac", "window", "exterior"],
          "Window cooler box protruding 0.35m outside the wall: pad sides + fan "
          "blowing IN through the window opening. Ref: the classic khadda cooler "
          "of single rooms.")
    mat = r.mat(m_paint_worn("#8a8f94", 0.55, 0.5))
    mw = r.mat({"tex": "rooftop/woodwool_pad_a", "color": "#c9b088", "roughness": 0.9, "metalness": 0.0})
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#2c3134", "roughness": 0.6, "metalness": 0.3})
    # wall stub + box poking out
    mp = r.mat({"tex": "samples/plaster_pink_a", "color": "#e9e4d6", "roughness": 0.92, "metalness": 0.0})
    r.box(1.2, 1.4, 0.12, [0, 0.7, 0.22], mp, uv={"scale": [2, 2]})
    r.box(0.7, 0.62, 0.42, [0, 0.7, -0.06], mat)
    r.plane(0.34, 0.5, [-0.355, 0.7, -0.06], mw, rot=[0, -90, 0])
    r.plane(0.34, 0.5, [0.355, 0.7, -0.06], mw, rot=[0, 90, 0])
    r.plane(0.5, 0.5, [0, 0.72, 0.215], mf)
    r.box(0.74, 0.05, 0.46, [0, 1.02, -0.06], mat)
    r.lod1([
        {"op": "box", "size": [0.7, 0.62, 0.42], "pos": [0, 0.7, -0.06], "mat": mat},
        {"op": "plane", "size": [0.5, 0.5], "pos": [0, 0.72, 0.215], "mat": mf},
        {"op": "box", "size": [1.2, 1.4, 0.12], "pos": [0, 0.7, 0.22], "mat": mp},
    ])
    r.lod2([
        {"op": "box", "size": [0.7, 0.62, 0.42], "pos": [0, 0.7, -0.06], "mat": mat},
        {"op": "box", "size": [1.2, 1.4, 0.12], "pos": [0, 0.7, 0.22], "mat": mp},
    ])
    r.variant("metal_grey", ["#8a8f94", None, None, None])
    r.variant("fiber_blue", ["#7a94a8", None, None, None])
    return r.finish()


def water_cooler_ss() -> R:
    r = R("rooftop.cooler.water", "Stainless Drinking Water Cooler",
          ["rooftop", "cooler", "appliance", "water", "utility", "exterior"],
          "SS water cooler 0.45 x 0.45 x 1.15m with two taps + blue front panel — "
          "the office/school terrace fixture.")
    ms = r.mat({"tex": "samples/steel_brush_a", "color": "#d0d4d8", "roughness": 0.3, "metalness": 0.9})
    mb = r.mat(m_paint_worn("#2b57a5", 0.5, 0.2))
    mt = r.mat({"color": "#c8ccd0", "roughness": 0.25, "metalness": 0.9})
    r.box(0.45, 1.15, 0.45, [0, 0.575, 0], ms)
    r.plane(0.34, 0.5, [0, 0.62, 0.226], mb)
    r.cyl(0.012, 0.012, 0.08, [-0.08, 0.55, 0.22], mt, seg=5, rot=[90, 0, 0])
    r.cyl(0.012, 0.012, 0.08, [0.08, 0.55, 0.22], mt, seg=5, rot=[90, 0, 0])
    r.cyl(0.05, 0.05, 0.06, [-0.08, 0.47, 0.22], mt, seg=6)
    r.cyl(0.05, 0.05, 0.06, [0.08, 0.47, 0.22], mt, seg=6)
    r.lod1([
        {"op": "box", "size": [0.45, 1.15, 0.45], "pos": [0, 0.575, 0], "mat": ms},
        {"op": "plane", "size": [0.34, 0.5], "pos": [0, 0.62, 0.226], "mat": mb},
    ])
    r.lod2([
        {"op": "box", "size": [0.45, 1.15, 0.45], "pos": [0, 0.575, 0], "mat": ms},
    ])
    r.variant("steel_blue", ["#d0d4d8", "#2b57a5"])
    r.variant("steel_green", ["#d0d4d8", "#2e5e3a"])
    return r.finish()


# ---------------------------------------------------------------- generators

def genset_small() -> R:
    r = R("rooftop.gen.set.small", "Portable Generator 1.5 kVA",
          ["rooftop", "generator", "appliance", "power", "exterior"],
          "1.5kVA portable genset (0.46 x 0.36 x 0.39m — Honda/Comap class): tubular "
          "frame, fuel tank, muffler, pull handle.")
    mf = r.mat(m_paint_worn("#2b57a5", 0.5, 0.5))
    md = r.mat(m_dark("#1f2124"))
    mt = r.mat({"color": "#c8ccd0", "roughness": 0.4, "metalness": 0.9})
    r.box(0.4, 0.28, 0.3, [0, 0.24, 0], mf)  # engine block
    r.cyl(0.08, 0.08, 0.22, [0.05, 0.24, 0.18], md, seg=8, rot=[0, 90, 0])  # alt
    r.cyl(0.035, 0.035, 0.14, [-0.22, 0.36, 0], mt, seg=6, rot=[0, 0, 90])  # muffler
    r.box(0.1, 0.06, 0.16, [0.12, 0.42, 0], mf)  # fuel tank
    # tubular frame
    r.box(0.05, 0.46, 0.05, [-0.19, 0.23, -0.15], mt)
    r.box(0.05, 0.46, 0.05, [-0.19, 0.23, 0.15], mt)
    r.box(0.05, 0.46, 0.05, [0.19, 0.23, -0.15], mt)
    r.box(0.05, 0.46, 0.05, [0.19, 0.23, 0.15], mt)
    r.box(0.46, 0.05, 0.05, [0, 0.46, -0.15], mt, mirror="z")
    r.lod1([
        {"op": "box", "size": [0.42, 0.44, 0.34], "pos": [0, 0.24, 0], "mat": mf},
    ])
    r.lod2([
        {"op": "box", "size": [0.42, 0.46, 0.34], "pos": [0, 0.24, 0], "mat": mf},
    ])
    r.variant("blue", ["#2b57a5"])
    r.variant("red", ["#a03028"])
    r.variant("yellow", ["#d8c22e"])
    return r.finish()


def genset_canopy() -> R:
    r = R("rooftop.gen.set.canopy", "DG Set 15 kVA in Canopy",
          ["rooftop", "generator", "appliance", "power", "exterior", "class:detail"],
          "15kVA canopy diesel genset (1.8 x 0.9 x 1.25m) on anti-vibration pads + "
          "exhaust with rain cap + fuel line to the day tank.")
    mc = r.mat(m_paint_worn("#d8a02a", 0.55, 0.6))
    md = r.mat(m_dark("#1f2124"))
    ms = r.mat(m_rust())
    r.box(1.8, 0.95, 0.9, [0, 0.7, 0], mc)  # canopy
    r.plane(0.5, 0.35, [0, 0.55, 0.452], md)  # louvre face
    r.box(1.86, 0.08, 0.96, [0, 1.22, 0], mc)  # roof
    r.cyl(0.045, 0.045, 0.8, [-0.7, 1.6, 0], ms, seg=8)  # exhaust
    r.cone(0.07, 0.1, [-0.7, 2.05, 0], ms, seg=6)  # rain cap
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.12, 0.1, 0.12, [sx * 0.8, 0.05, sz * 0.38], ms)
    r.lod1([
        {"op": "box", "size": [1.8, 1.3, 0.9], "pos": [0, 0.65, 0], "mat": mc},
        {"op": "cyl", "size": [0.045, 0.045, 0.8], "pos": [-0.7, 1.6, 0], "seg": 5, "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [1.8, 1.3, 0.9], "pos": [0, 0.65, 0], "mat": mc},
        {"op": "cyl", "size": [0.05, 0.05, 0.8], "pos": [-0.7, 1.6, 0], "seg": 3, "mat": ms},
    ])
    r.variant("yellow_canopy", ["#d8a02a"])
    r.variant("green_canopy", ["#2e5e3a"])
    r.variant("grey_canopy", ["#8a8f94"])
    return r.finish()


def genset_fuel() -> R:
    r = R("rooftop.gen.set.fuel", "Generator Fuel Corner (Drums + Funnel)",
          ["rooftop", "generator", "fuel", "utility", "exterior"],
          "Two 200L diesel drums + funnel + rag — the rooftop fuel corner beside "
          "the DG.")
    md = r.mat(m_paint_worn("#1c3a5e", 0.5, 0.4))
    md2 = r.mat(m_paint_worn("#8a6a3a", 0.6, 0.4))
    mt = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    prof = [[0, 0], [0.28, 0.002], [0.29, 0.15], [0.27, 0.35], [0.29, 0.55],
            [0.27, 0.75], [0.28, 0.88], [0.24, 0.9], [0.0, 0.901]]
    r.lathe(prof, [-0.35, 0, 0], md, seg=9)
    r.lathe(prof, [0.35, 0, 0.05], md2, seg=9)
    r.cone(0.12, 0.2, [0.35, 0.98, 0.05], mt, seg=8)
    r.box(0.3, 0.02, 0.3, [0, 0.01, 0.38], md2)  # drip pan
    l1 = [{"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [-0.35, 0.45, 0], "seg": 6, "mat": md},
          {"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0.35, 0.45, 0.05], "seg": 6, "mat": md2}]
    l2 = [{"op": "box", "size": [1.3, 0.9, 0.62], "pos": [0, 0.45, 0], "mat": md}]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("navy_rust", ["#1c3a5e", "#8a6a3a"])
    r.variant("black_red", ["#26282a", "#a03028"])
    return r.finish()


def stabilizer_wall() -> R:
    r = R("rooftop.stabilizer.wall", "Wall Voltage Stabilizer (Cylinder)",
          ["rooftop", "appliance", "power", "hardware", "exterior", "micro"],
          "Old copper-wound cylinder stabilizer mounted on the wall + conduit down "
          "— pre-UPS tech still soldiering on.")
    mc = r.mat(m_paint_worn("#2e5e3a", 0.5, 0.6))
    ms = r.mat(m_steel_galv())
    r.cyl(0.16, 0.16, 0.35, [0, 1.5, 0], mc, seg=10, rot=[0, 0, 90])
    r.cyl(0.08, 0.08, 0.4, [0, 1.5, 0], mc, seg=8, rot=[0, 0, 90])
    r.box(0.08, 0.12, 0.16, [0, 1.62, -0.16], mc)
    r.tube([[0, 1.35, 0], [0, 1.0, 0]], 0.012, ms, seg=4)
    r.lod1([
        {"op": "cyl", "size": [0.16, 0.16, 0.35], "pos": [0, 1.5, 0], "rot": [0, 0, 90], "seg": 6, "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [0.32, 0.35, 0.32], "pos": [0, 1.5, 0], "mat": mc},
    ])
    r.variant("green", ["#2e5e3a"])
    r.variant("grey", ["#8a8f94"])
    r.variant("maroon", ["#7a2e2e"])
    return r.finish()


ALL = [ac_single, ac_on_stand, ac_pair, ac_row4, ac_old_rusty, ac_big,
       cooler_desert_a, cooler_desert_stand, cooler_fiber, cooler_old,
       cooler_industrial, cooler_window, water_cooler_ss,
       genset_small, genset_canopy, genset_fuel, stabilizer_wall]


def main() -> int:
    n = 0
    for fn in ALL:
        if fn():
            n += 1
    print(f"appliance family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
