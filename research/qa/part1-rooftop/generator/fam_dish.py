#!/usr/bin/env python3
"""fam_dish.py — rooftop antennas: C-band dishes, offset DTH dishes, bamboo
TV masts, mobile boosters, cable runs. Real dims in notes."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, m_steel_galv, m_paint_worn, m_rust, m_bamboo, m_dark, m_concrete, m_brick


def add_offset_dish(r: R, cx: float, cy: float, cz: float, dia: float,
                    mat: int, yaw: float = 0.0, tilt: float = 34.0) -> None:
    """Small solid offset dish (lathe shallow bowl) facing south-up. Dish axis
    points up-forward: bowl = lathe profile, rim at top."""
    prof = []
    for i in range(7):
        t = i / 6.0
        y = t * dia * 0.22
        rr = math.sqrt(max(0.0, t)) * dia / 2
        prof.append([rr, y])
    if prof[-1][0] == 0:
        prof[-1] = [0.001, prof[-1][1]]
    r.lathe(prof, [cx, cy, cz], mat, seg=8, rot=[90 - tilt, yaw, 0])


def add_yagi(r: R, x: float, y: float, z: float, mat: int, boom_len: float = 0.9,
             elements: int = 7, yaw: float = 0.0) -> None:
    """Classic TV yagi: horizontal boom + parallel rod elements + reflector."""
    r.box(boom_len, 0.03, 0.03, [x, y, z], mat, rot=[0, yaw, 0])
    import math as _m
    for i in range(elements):
        dx = -boom_len / 2 + i * (boom_len - 0.12) / (elements - 1)
        el_len = 0.42 - i * 0.03
        # elements perpendicular to boom (vertical rods)
        r.cyl(0.006, 0.006, el_len, [x + dx, y, z], mat, seg=4, rot=[0, 0, 90])
    # mast clamp
    r.box(0.06, 0.08, 0.06, [x - boom_len / 2 - 0.05, y, z], mat, rot=[0, yaw, 0])


# ---------------------------------------------------------------- C-band

def dish_cband(rid: str, label: str, dia: float, notes: str) -> R:
    r = R(rid, label,
          ["rooftop", "dish", "antenna", "tv", "exterior", "class:detail"],
          notes)
    md = r.mat({"tex": "rooftop/dish_mesh_a", "color": "#c8ccc9", "roughness": 0.7, "metalness": 0.5})
    ms = r.mat(m_rust())
    # dish: deep lathe bowl facing up-south
    prof = []
    for i in range(8):
        t = i / 7.0
        prof.append([dia / 2 * math.sqrt(t), t * dia * 0.30])
    prof.append([0.02, dia * 0.301])
    r.lathe(prof, [0, 1.05, 0.1], md, seg=10, rot=[90 - 38, 0, 0])
    # feed tripod + feed horn
    for a in (0, 120, 240):
        ax = 0.35 * math.cos(math.radians(a))
        az = 0.35 * math.sin(math.radians(a))
        r.box(0.03, 0.55, 0.03, [ax, 1.5, 0.1 + az], ms, rot=[12 if az > 0 else -12, 0, 0])
    r.cyl(0.06, 0.06, 0.16, [0, 1.78, 0.1], ms, seg=6)
    r.cone(0.05, 0.1, [0, 1.9, 0.1], ms, seg=6)
    # mount pole + tripod legs
    r.cyl(0.04, 0.04, 1.0, [0, 0.55, 0.1], ms, seg=6)
    for a in (0, 120, 240):
        lx = 0.5 * math.cos(math.radians(a))
        lz = 0.5 * math.sin(math.radians(a))
        r.box(0.05, 0.7, 0.05, [lx * 0.6, 0.3, 0.1 + lz * 0.6], ms, rot=[0, -a + 90, 14])
    l1 = [
        {"op": "lathe", "profile": [[0.0, 0.0], [dia / 2 * 0.5, dia * 0.15], [dia / 2, dia * 0.30]],
         "pos": [0, 1.05, 0.1], "seg": 6, "mat": md, "rot": [90 - 38, 0, 0]},
        {"op": "cyl", "size": [0.04, 0.04, 1.0], "pos": [0, 0.55, 0.1], "seg": 4, "mat": ms},
        {"op": "cyl", "size": [0.06, 0.06, 0.5], "pos": [0, 1.75, 0.1], "seg": 4, "mat": ms},
    ]
    l2 = [
        {"op": "cyl", "size": [dia / 2, dia / 2, 0.1], "pos": [0, 1.05, 0.1], "rot": [52, 0, 0], "seg": 6, "mat": md},
        {"op": "cyl", "size": [0.04, 0.04, 1.0], "pos": [0, 0.55, 0.1], "seg": 3, "mat": ms},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("mesh_grey", ["#c8ccc9", None])
    r.variant("faded_white", ["#d8d6ce", None])
    r.variant("rusty_rim", ["#b08a70", None])
    return r.finish()


def dish_cband_6ft() -> R:
    return dish_cband(
        "rooftop.dish.cband.6ft", "C-Band Mesh Dish 6ft",
        1.8, "1.8m (6ft) galvanised mesh C-band dish on a tripod mount — the 1990s "
        "cable-era relics still on terrace corners. Feed tripod + LNB cone at focus.")


def dish_cband_8ft() -> R:
    return dish_cband(
        "rooftop.dish.cband.8ft", "C-Band Mesh Dish 8ft",
        2.4, "2.4m (8ft) big mesh dish — whole-building DD/dish TV shared feeds; "
        "the largest thing you'll see on a Jaipur roof besides tanks.")


# ---------------------------------------------------------------- offset dishes

def dish_offset(rid: str, label: str, dia: float, color: str, tex: str | None,
                worn: bool, notes: str, on_pole: bool) -> R:
    r = R(rid, label, ["rooftop", "dish", "antenna", "tv", "exterior"],
          notes)
    spec: dict = {"color": color, "roughness": 0.6, "metalness": 0.1}
    if tex:
        spec["tex"] = tex
    md = r.mat(spec)
    ms = r.mat(m_rust())
    mb = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
    add_offset_dish(r, 0, 0.62, 0.05, dia, md)
    # LNB arm (thin tube from dish bottom to focal point)
    r.tube([[0, 0.55, 0.12], [0, 0.78, 0.35]], 0.012, mb, seg=4)
    r.cyl(0.025, 0.025, 0.08, [0, 0.8, 0.37], mb, seg=5, rot=[70, 0, 0])
    if on_pole:
        r.cyl(0.03, 0.03, 1.0, [0, 0.5, -0.25], mb, seg=6)
        r.box(0.24, 0.04, 0.04, [0, 0.98, -0.25], mb)
    else:
        # wall bracket: 2 arms + plate
        r.box(0.04, 0.5, 0.04, [0, 0.45, -0.12], mb, rot=[24, 0, 0])
        r.box(0.04, 0.5, 0.04, [0, 0.45, -0.12], mb, rot=[-14, 0, 0])
        r.box(0.16, 0.24, 0.03, [0, 0.42, -0.16], mb)
    if worn:
        mw = r.mat({"tex": "rooftop/plastic_tank_algae_a", "color": "#b8b09a", "roughness": 0.75, "metalness": 0.0})
        r.plane(dia * 0.8, dia * 0.6, [0, 0.66, 0.1], mw, rot=[56, 0, 0])
    l1 = [
        {"op": "lathe", "profile": [[0.0, 0.0], [dia * 0.35, dia * 0.11], [dia / 2, dia * 0.22]],
         "pos": [0, 0.62, 0.05], "seg": 6, "mat": md, "rot": [56, 0, 0]},
        {"op": "box", "size": [0.05, 0.7, 0.05], "pos": [0, 0.35, -0.12], "mat": mb},
    ]
    l2 = [
        {"op": "cyl", "size": [dia / 2, dia / 2, 0.05], "pos": [0, 0.66, 0.12], "rot": [56, 0, 0], "seg": 6, "mat": md},
        {"op": "box", "size": [0.05, 0.8, 0.05], "pos": [0, 0.4, -0.12], "mat": mb},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("grey", ["#9aa0a4"])
    r.variant("white", ["#e2e0d8"])
    r.variant("faded", ["#b8bcae"])
    return r.finish()


def dish_offset_grey() -> R:
    return dish_offset(
        "rooftop.dish.offset.grey", "DTH Offset Dish 60cm (Grey)",
        0.6, "#9aa0a4", None, False,
        "60x45cm solid offset dish on a wall bracket — the DD Direct / dish TV "
        "standard of every middle-class roof. Grey solid face, LNB on the arm.", False)


def dish_offset_white() -> R:
    return dish_offset(
        "rooftop.dish.offset.white", "DTH Offset Dish 60cm (White)",
        0.6, "#e2e0d8", "samples/paint_worn_a", False,
        "White-painted offset dish — sun-bleached, the second-most-common dish colour.",
        False)


def dish_offset_faded() -> R:
    return dish_offset(
        "rooftop.dish.offset.faded", "DTH Offset Dish, Sun-Faded",
        0.6, "#b8bcae", "samples/paint_worn_a", True,
        "Faded + algae-streaked dish — 10 years of monsoons on the north side.",
        False)


def dish_offset_pole() -> R:
    return dish_offset(
        "rooftop.dish.offset.pole", "DTH Dish on Pipe Mast",
        0.6, "#9aa0a4", None, False,
        "Offset dish on a 1m pipe mast off the parapet — better elevation for the "
        "second-floor TV.", True)


def dish_small() -> R:
    r = R("rooftop.dish.offset.small", "Mini Dish 45cm",
          ["rooftop", "dish", "antenna", "tv", "exterior", "micro"],
          "45cm mini dish (single-set-top-box homes, top-floor tenants).")
    md = r.mat({"color": "#e2e0d8", "roughness": 0.6, "metalness": 0.1})
    mb = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
    add_offset_dish(r, 0, 0.45, 0.04, 0.45, md)
    r.tube([[0, 0.4, 0.08], [0, 0.55, 0.26]], 0.01, mb, seg=4)
    r.box(0.04, 0.35, 0.04, [0, 0.3, -0.1], mb, rot=[20, 0, 0])
    l1 = [{"op": "cyl", "size": [0.22, 0.22, 0.04], "pos": [0, 0.47, 0.08], "rot": [56, 0, 0], "seg": 6, "mat": md},
          {"op": "box", "size": [0.04, 0.4, 0.04], "pos": [0, 0.2, -0.1], "mat": mb}]
    l2 = [{"op": "box", "size": [0.42, 0.42, 0.05], "pos": [0, 0.48, 0.1], "rot": [56, 0, 0], "mat": md}]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("white", ["#e2e0d8"])
    r.variant("grey", ["#9aa0a4"])
    return r.finish()


def dish_pair() -> R:
    r = R("rooftop.dish.pair", "Twin Dishes on Shared Mast",
          ["rooftop", "dish", "antenna", "tv", "exterior", "class:detail"],
          "Two offset dishes on one 1.4m mast (two providers, one landlord) + wire "
          "stay to the parapet.")
    md = r.mat({"color": "#9aa0a4", "roughness": 0.6, "metalness": 0.1})
    md2 = r.mat({"color": "#e2e0d8", "roughness": 0.6, "metalness": 0.1})
    mb = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
    r.cyl(0.03, 0.03, 1.5, [0, 0.75, 0], mb, seg=6)
    add_offset_dish(r, 0, 1.2, 0.05, 0.6, md)
    add_offset_dish(r, 0, 0.65, 0.05, 0.55, md2)
    r.tube([[0, 0.55, 0.08], [0, 0.78, 0.35]], 0.012, mb, seg=4)
    r.tube([[0, 1.1, 0.08], [0, 1.36, 0.35]], 0.012, mb, seg=4)
    r.box(0.26, 0.05, 0.05, [0, 1.48, 0], mb)
    r.tube([[0, 1.45, 0], [0.5, 0.1, 0.4]], 0.004, mb, seg=3)
    l1 = [
        {"op": "cyl", "size": [0.03, 0.03, 1.5], "pos": [0, 0.75, 0], "seg": 4, "mat": mb},
        {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 1.24, 0.12], "rot": [56, 0, 0], "seg": 5, "mat": md},
        {"op": "cyl", "size": [0.27, 0.27, 0.04], "pos": [0, 0.68, 0.12], "rot": [56, 0, 0], "seg": 5, "mat": md2},
    ]
    l2 = [
        {"op": "cyl", "size": [0.03, 0.03, 1.5], "pos": [0, 0.75, 0], "seg": 3, "mat": mb},
        {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 1.24, 0.12], "rot": [56, 0, 0], "seg": 4, "mat": md},
        {"op": "cyl", "size": [0.27, 0.27, 0.04], "pos": [0, 0.68, 0.12], "rot": [56, 0, 0], "seg": 4, "mat": md2},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("grey_white", ["#9aa0a4", "#e2e0d8"])
    r.variant("both_grey", ["#9aa0a4", "#9aa0a4"])
    return r.finish()


# ---------------------------------------------------------------- TV masts

def mast_bamboo(rid: str, label: str, h: float, guys: int, yagi: bool,
                notes: str) -> R:
    r = R(rid, label, ["rooftop", "antenna", "mast", "tv", "exterior", "class:detail"],
          notes)
    mb = r.mat(m_bamboo())
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    # mast
    r.cyl(0.035, 0.045, h, [0, h / 2, 0], mb, seg=8, uv={"scale": [1, 3]})
    # concrete anchor block
    r.box(0.4, 0.25, 0.4, [0, 0.125, 0], mc)
    if yagi:
        add_yagi(r, 0, h - 0.25, 0, ms)
        # cross-pol second yagi smaller
        add_yagi(r, 0, h - 0.55, 0, ms, boom_len=0.6, elements=5, yaw=90)
    # guy wires to roof anchors
    for i in range(guys):
        a = 360.0 / guys * i
        gx = 1.3 * math.cos(math.radians(a))
        gz = 1.3 * math.sin(math.radians(a))
        r.tube([[0, h - 0.4, 0], [gx * 0.7, h * 0.45, gz * 0.7], [gx, 0.28, gz]], 0.005, ms, seg=3)
        r.box(0.12, 0.12, 0.12, [gx, 0.06, gz], mc)
    l1 = [
        {"op": "cyl", "size": [0.04, 0.045, h], "pos": [0, h / 2, 0], "seg": 4, "mat": mb},
        {"op": "box", "size": [0.4, 0.25, 0.4], "pos": [0, 0.125, 0], "mat": mc},
    ]
    if yagi:
        l1.append({"op": "box", "size": [0.9, 0.42, 0.05], "pos": [0, h - 0.25, 0], "mat": ms})
        l1.append({"op": "box", "size": [0.05, 0.4, 0.6], "pos": [0, h - 0.55, 0], "mat": ms})
    l2 = [
        {"op": "cyl", "size": [0.04, 0.05, h], "pos": [0, h / 2, 0], "seg": 3, "mat": mb},
        {"op": "box", "size": [0.4, 0.25, 0.4], "pos": [0, 0.125, 0], "mat": mc},
    ]
    if yagi:
        l2.append({"op": "box", "size": [0.9, 0.45, 0.06], "pos": [0, h - 0.25, 0], "mat": ms})
    r.lod1(l1)
    r.lod2(l2)
    r.variant("bamboo", ["#c8a06a"])
    r.variant("dark_bamboo", ["#8a6a44"])
    return r.finish()


def mast_bamboo_4m() -> R:
    return mast_bamboo(
        "rooftop.mast.tv.bamboo.4m", "Bamboo TV Mast 4m with Yagi",
        4.0, 3, True,
        "4m bamboo pole (Ø40-50mm — real street-side bamboo stock) + fishbone yagi "
        "on top + 3 galvanised guy wires to concrete anchor blocks. The classic "
        "Indian TV antenna, still everywhere in the old city.")


def mast_bamboo_6m() -> R:
    return mast_bamboo(
        "rooftop.mast.tv.bamboo.6m", "Tall Lashed Bamboo Mast 6m",
        6.0, 4, True,
        "6m double-lashed bamboo mast, 4 guy wires — poor-man's tall mast for "
        "first-floor tenants behind taller buildings.")


def mast_bamboo_bare() -> R:
    return mast_bamboo(
        "rooftop.mast.tv.bamboo.bare", "Dead Bamboo Mast (Antenna Gone)",
        3.6, 2, False,
        "Bare bamboo pole, 2 rotten guys — the antenna was replaced by dish TV "
        "years ago; the mast remains (removing it is someone else's job).")


def mast_pipe() -> R:
    r = R("rooftop.mast.tv.pipe", "GI Pipe TV Mast with Yagi",
          ["rooftop", "antenna", "mast", "tv", "exterior"],
          "5m GI pipe mast on a concrete base with 4 guy wires + yagi + reflector "
          "mesh grid — the 'permanent' version.")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.03, 0.04, 5.0, [0, 2.5, 0], mp, seg=8)
    r.box(0.5, 0.3, 0.5, [0, 0.15, 0], mc)
    add_yagi(r, 0, 4.75, 0, ms)
    # mesh grid reflector behind
    r.plane(0.5, 0.35, [0, 4.75, -0.18], ms)
    for i in range(4):
        a = 90.0 * i
        gx = 1.1 * math.cos(math.radians(a))
        gz = 1.1 * math.sin(math.radians(a))
        r.tube([[0, 4.6, 0], [gx * 0.7, 2.2, gz * 0.7], [gx, 0.3, gz]], 0.005, ms, seg=3)
        r.box(0.12, 0.12, 0.12, [gx, 0.06, gz], mc)
    l1 = [
        {"op": "cyl", "size": [0.03, 0.04, 5.0], "pos": [0, 2.5, 0], "seg": 4, "mat": mp},
        {"op": "box", "size": [0.9, 0.42, 0.06], "pos": [0, 4.75, 0], "mat": ms},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ]
    l2 = [
        {"op": "cyl", "size": [0.035, 0.05, 5.0], "pos": [0, 2.5, 0], "seg": 3, "mat": mp},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("galv", ["#8a8f94"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def mast_combo() -> R:
    r = R("rooftop.mast.tv.combo", "Combo Mast: Dish + Yagi",
          ["rooftop", "antenna", "mast", "dish", "tv", "exterior", "class:detail"],
          "GI mast with offset dish at top + yagi below + wire guys — the "
          "everything-bagel mast of a home with both cable and DD.")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    md = r.mat({"color": "#9aa0a4", "roughness": 0.6, "metalness": 0.1})
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.03, 0.04, 4.5, [0, 2.25, 0], mp, seg=8)
    r.box(0.5, 0.3, 0.5, [0, 0.15, 0], mc)
    add_offset_dish(r, 0, 4.3, 0.05, 0.6, md)
    add_yagi(r, 0, 3.4, 0, ms)
    for i in range(4):
        a = 90.0 * i + 45
        gx = 1.0 * math.cos(math.radians(a))
        gz = 1.0 * math.sin(math.radians(a))
        r.tube([[0, 4.1, 0], [gx, 1.6, gz], [gx, 0.28, gz]], 0.005, ms, seg=3)
        r.box(0.12, 0.12, 0.12, [gx, 0.06, gz], mc)
    l1 = [
        {"op": "cyl", "size": [0.03, 0.04, 4.5], "pos": [0, 2.25, 0], "seg": 4, "mat": mp},
        {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 4.34, 0.12], "rot": [56, 0, 0], "seg": 5, "mat": md},
        {"op": "box", "size": [0.9, 0.42, 0.06], "pos": [0, 3.4, 0], "mat": ms},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ]
    l2 = [
        {"op": "cyl", "size": [0.035, 0.05, 4.5], "pos": [0, 2.25, 0], "seg": 3, "mat": mp},
        {"op": "box", "size": [0.9, 0.42, 0.06], "pos": [0, 3.4, 0], "mat": ms},
        {"op": "box", "size": [0.5, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mc},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("galv", ["#8a8f94", "#9aa0a4"])
    r.variant("graphite", ["#3f4348", "#9aa0a4"])
    return r.finish()


# ---------------------------------------------------------------- boosters

def booster_panel() -> R:
    r = R("rooftop.mast.booster.panel", "Mobile Signal Booster Panel",
          ["rooftop", "antenna", "booster", "mobile", "exterior"],
          "Signal-booster pole with the flat panel antenna + junction box — the "
          "one-bar-room fix, 3m GI mast.")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    mw = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.025, 0.03, 3.0, [0, 1.5, 0], mp, seg=8)
    r.box(0.5, 0.32, 0.04, [0, 2.85, 0], mw)
    r.box(0.16, 0.2, 0.1, [0.3, 1.6, 0], mw)  # junction box
    r.tube([[0.3, 1.7, 0], [0.05, 2.6, 0]], 0.008, mp, seg=4)
    r.box(0.35, 0.2, 0.35, [0, 0.1, 0], mc)
    l1 = [
        {"op": "cyl", "size": [0.025, 0.03, 3.0], "pos": [0, 1.5, 0], "seg": 4, "mat": mp},
        {"op": "box", "size": [0.5, 0.32, 0.05], "pos": [0, 2.85, 0], "mat": mw},
    ]
    l2 = [
        {"op": "cyl", "size": [0.025, 0.035, 3.0], "pos": [0, 1.5, 0], "seg": 3, "mat": mp},
        {"op": "box", "size": [0.5, 0.35, 0.06], "pos": [0, 2.85, 0], "mat": mw},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("grey", ["#8a8f94", "#2c2e30"])
    r.variant("white", ["#d8d4cc", "#2c2e30"])
    return r.finish()


def booster_whips() -> R:
    r = R("rooftop.mast.booster.whips", "Twin Whip Booster Antennas",
          ["rooftop", "antenna", "booster", "mobile", "exterior"],
          "Two 1.8m whip antennas on a cross-arm + junction box — the rooftop "
          "internet-router booster.")
    mp = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    mw = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.025, 0.03, 1.2, [0, 0.6, 0], mp, seg=6)
    r.box(0.6, 0.04, 0.04, [0, 1.22, 0], mp)
    for x in (-0.25, 0.25):
        r.cyl(0.012, 0.012, 1.8, [x, 2.12, 0], mw, seg=6)
    r.box(0.14, 0.18, 0.1, [0, 0.5, 0.12], mw)
    r.box(0.35, 0.2, 0.35, [0, 0.1, 0], mc)
    l1 = [
        {"op": "cyl", "size": [0.025, 0.03, 1.2], "pos": [0, 0.6, 0], "seg": 4, "mat": mp},
        {"op": "cyl", "size": [0.012, 0.012, 1.8], "pos": [-0.25, 2.12, 0], "seg": 4, "mat": mw, "mirror": "x"},
    ]
    l2 = [
        {"op": "box", "size": [0.05, 3.0, 0.05], "pos": [0, 1.5, 0], "mat": mp},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("graphite", ["#3f4348", "#2c2e30"])
    return r.finish()


def cable_run() -> R:
    r = R("rooftop.antenna.cable.run", "Antenna Cable Run with Clamps",
          ["rooftop", "antenna", "cable", "hardware", "exterior", "micro"],
          "Coax run down the parapet: 3 cable clips + drip loop before entering "
          "the junction box.")
    ms = r.mat(m_paint_worn("#d8d4cc", 0.6, 0.1))
    mb = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
    r.tube([[0, 1.6, 0], [0, 0.4, 0.02]], 0.008, ms, seg=4)
    for y in (1.5, 1.0, 0.5):
        r.box(0.05, 0.04, 0.03, [0, y, 0.03], mb)
    # drip loop + box
    r.tube([[0, 0.4, 0.02], [0.08, 0.28, 0.05], [0, 0.22, 0.05]], 0.008, ms, seg=4)
    r.box(0.12, 0.14, 0.08, [0, 0.14, 0.06], mb)
    l1 = [{"op": "cyl", "size": [0.008, 0.008, 1.4], "pos": [0, 0.7, 0.01], "seg": 4, "mat": ms},
          {"op": "box", "size": [0.12, 0.14, 0.08], "pos": [0, 0.14, 0.06], "mat": mb}]
    l2 = [{"op": "box", "size": [0.03, 1.6, 0.03], "pos": [0, 0.8, 0.01], "mat": ms}]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("white_coax", ["#d8d4cc", "#2c2e30"])
    r.variant("black_coax", ["#26282a", "#2c2e30"])
    return r.finish()


ALL = [dish_cband_6ft, dish_cband_8ft,
       dish_offset_grey, dish_offset_white, dish_offset_faded, dish_offset_pole,
       dish_small, dish_pair,
       mast_bamboo_4m, mast_bamboo_6m, mast_bamboo_bare, mast_pipe, mast_combo,
       booster_panel, booster_whips, cable_run]


def main() -> int:
    n = 0
    for fn in ALL:
        if fn():
            n += 1
    print(f"dish family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
