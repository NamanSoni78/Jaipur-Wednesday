#!/usr/bin/env python3
"""frags.py — composable rooftop fragments (full R objects with their own LODs,
never written to disk). fam_combo.py and fam_kit.py assemble these into the
junction props and full-roof kits.

Every fragment: parts + hand-tuned lod1/lod2 + own materials; `compose()`
merges them (materials deduped, mat indices remapped, yaw+offset applied to
every LOD level)."""
from __future__ import annotations

import math
import sys
from typing import List, Optional

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, m_plastic, m_paint_worn, m_steel_galv, m_rust, m_concrete, \
    m_brick, m_plaster, m_bamboo, m_dark, tank_profile, pot_profile
from shapes import TANK_DIMS, add_tank_lod1_body, add_tank_lod2_body

TUBE = {"cyl", "cone", "sphere", "lathe", "tube"}


# ---------------------------------------------------------------- tanks

def frag_tank(size: str = "1000", algae: bool = False, mat_color: str = "#26282a") -> R:
    tex = "rooftop/plastic_tank_algae_a" if algae else "rooftop/plastic_tank_a"
    r = R("_frag.tank", "_", [], "")
    mat = r.mat({"tex": tex, "color": mat_color, "roughness": 0.55, "metalness": 0.0})
    rr, h = TANK_DIMS[size]
    r.lathe(tank_profile(rr, h), [0, 0, 0], mat, seg=10)
    neck = max(0.2, rr * 0.42)
    r.lathe([[0.0, 0.0], [neck, 0.002], [neck * 0.94, 0.05], [0.0, 0.06]],
            [0, h - 0.02, 0], mat, seg=6)
    r.cyl(0.018, 0.018, 0.22, [rr * 0.62, h * 0.82, rr * 0.62], mat, seg=4, rot=[90, 45, 0])
    add_tank_lod1_body(r, 0, 0, size, mat)
    l1 = list(r.parts[-2:])
    r.parts = r.parts[:-2]
    add_tank_lod2_body(r, 0, 0, size, mat)
    l2 = list(r.parts[-2:])
    r.parts = r.parts[:-2]
    r.lod1(l1)
    r.lod2(l2)
    r._frag_variant_base = mat_color
    return r


def frag_stand(height: float = 0.35, footprint: float = 1.0) -> R:
    r = R("_frag.stand", "_", [], "")
    ms = r.mat(m_rust())
    t = 0.05
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(t, height, t, [sx * footprint / 2, height / 2, sz * footprint / 2], ms)
    r.box(footprint + t, t, t, [0, height - t / 2, -footprint / 2], ms)
    r.box(footprint + t, t, t, [0, height - t / 2, footprint / 2], ms)
    r.box(t, t, footprint + t, [-footprint / 2, height - t / 2, 0], ms)
    r.box(t, t, footprint + t, [footprint / 2, height - t / 2, 0], ms)
    l1 = [{"op": "box", "size": [footprint, height, footprint], "pos": [0, height / 2, 0], "mat": ms}]
    l2 = [{"op": "box", "size": [footprint, height, footprint], "pos": [0, height / 2, 0], "mat": ms}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_bucket(color: str = "#c8412c") -> R:
    r = R("_frag.bucket", "_", [], "")
    mat = r.mat({"tex": "samples/plastic_worn_a", "color": color, "roughness": 0.55, "metalness": 0.0})
    r.lathe([[0, 0], [0.127, 0.002], [0.155, 0.30], [0.16, 0.33], [0.0, 0.331]],
            [0, 0, 0], mat, seg=8)
    r.lod1([{"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [0, 0.165, 0], "seg": 5, "mat": mat}])
    r.lod2([{"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [0, 0.165, 0], "seg": 4, "mat": mat}])
    return r


# ---------------------------------------------------------------- dishes/masts

def frag_dish_offset(color: str = "#9aa0a4") -> R:
    r = R("_frag.dish", "_", [], "")
    md = r.mat({"color": color, "roughness": 0.6, "metalness": 0.1})
    mb = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
    prof = [[0.0, 0.0], [0.3, 0.066], [0.42, 0.132]]
    r.lathe(prof, [0, 0.62, 0.05], md, seg=8, rot=[56, 0, 0])
    r.tube([[0, 0.55, 0.12], [0, 0.78, 0.35]], 0.012, mb, seg=4)
    r.cyl(0.025, 0.025, 0.08, [0, 0.8, 0.37], mb, seg=5, rot=[70, 0, 0])
    r.box(0.04, 0.5, 0.04, [0, 0.45, -0.12], mb, rot=[24, 0, 0])
    r.box(0.04, 0.5, 0.04, [0, 0.45, -0.12], mb, rot=[-14, 0, 0])
    r.lod1([{"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 0.66, 0.12], "rot": [56, 0, 0], "seg": 5, "mat": md},
            {"op": "box", "size": [0.05, 0.7, 0.05], "pos": [0, 0.35, -0.12], "mat": mb}])
    r.lod2([{"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 0.66, 0.12], "rot": [56, 0, 0], "seg": 4, "mat": md},
            {"op": "box", "size": [0.05, 0.8, 0.05], "pos": [0, 0.4, -0.12], "mat": mb}])
    return r


def frag_mast_bamboo(h: float = 4.0, yagi: bool = True) -> R:
    r = R("_frag.mast", "_", [], "")
    mb = r.mat(m_bamboo())
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.035, 0.045, h, [0, h / 2, 0], mb, seg=7, uv={"scale": [1, 3]})
    r.box(0.4, 0.25, 0.4, [0, 0.125, 0], mc)
    if yagi:
        r.box(0.9, 0.03, 0.03, [0, h - 0.25, 0], ms)
        for i in range(6):
            dx = -0.36 + i * 0.145
            r.cyl(0.006, 0.006, 0.42 - i * 0.03, [dx, h - 0.25, 0], ms, seg=4, rot=[0, 0, 90])
    l1 = [{"op": "cyl", "size": [0.04, 0.045, h], "pos": [0, h / 2, 0], "seg": 4, "mat": mb},
          {"op": "box", "size": [0.4, 0.25, 0.4], "pos": [0, 0.125, 0], "mat": mc}]
    if yagi:
        l1.append({"op": "box", "size": [0.9, 0.42, 0.05], "pos": [0, h - 0.25, 0], "mat": ms})
    l2 = [{"op": "cyl", "size": [0.04, 0.05, h], "pos": [0, h / 2, 0], "seg": 3, "mat": mb},
          {"op": "box", "size": [0.4, 0.25, 0.4], "pos": [0, 0.125, 0], "mat": mc}]
    if yagi:
        l2.append({"op": "box", "size": [0.9, 0.45, 0.06], "pos": [0, h - 0.25, 0], "mat": ms})
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_booster() -> R:
    r = R("_frag.booster", "_", [], "")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    mw = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
    r.cyl(0.025, 0.03, 3.0, [0, 1.5, 0], mp, seg=6)
    r.box(0.5, 0.32, 0.04, [0, 2.85, 0], mw)
    l1 = [{"op": "cyl", "size": [0.025, 0.03, 3.0], "pos": [0, 1.5, 0], "seg": 4, "mat": mp},
          {"op": "box", "size": [0.5, 0.32, 0.05], "pos": [0, 2.85, 0], "mat": mw}]
    l2 = [{"op": "box", "size": [0.05, 3.0, 0.05], "pos": [0, 1.5, 0], "mat": mp},
          {"op": "box", "size": [0.5, 0.35, 0.06], "pos": [0, 2.85, 0], "mat": mw}]
    r.lod1(l1)
    r.lod2(l2)
    return r


# ---------------------------------------------------------------- appliances

def frag_ac(w: float = 0.87, color: str = "#d8d4cc") -> R:
    r = R("_frag.ac", "_", [], "")
    mat = r.mat(m_paint_worn(color, 0.5, 0.55))
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#3a4045", "roughness": 0.5, "metalness": 0.3})
    r.box(w, 0.62, 0.36, [0, 0.39, 0], mat)
    r.plane(w * 0.42, 0.44, [-w * 0.22, 0.39, 0.186], mf)
    r.box(w * 0.5, 0.4, 0.02, [w * 0.2, 0.39, -0.19], mat)
    l1 = [{"op": "box", "size": [w, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat},
          {"op": "plane", "size": [w * 0.42, 0.44], "pos": [-w * 0.22, 0.39, 0.186], "mat": mf}]
    l2 = [{"op": "box", "size": [w, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": mat}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_cooler(color: str = "#8a8f94", stand_h: float = 0.0) -> R:
    r = R("_frag.cooler", "_", [], "")
    mat = r.mat(m_paint_worn(color, 0.55, 0.5))
    mw = r.mat({"tex": "rooftop/woodwool_pad_a", "color": "#c9b088", "roughness": 0.9, "metalness": 0.0})
    mf = r.mat({"tex": "rooftop/ac_fan_a", "color": "#2c3134", "roughness": 0.6, "metalness": 0.3})
    ms = r.mat(m_steel_galv())
    r.box(0.6, 0.95, 0.45, [0, stand_h + 0.475, 0], mat)
    r.plane(0.36, 0.72, [-0.305, stand_h + 0.475, 0], mw, rot=[0, -90, 0])
    r.plane(0.36, 0.72, [0.305, stand_h + 0.475, 0], mw, rot=[0, 90, 0])
    r.plane(0.48, 0.72, [0, stand_h + 0.475, -0.228], mw, rot=[0, 180, 0])
    r.plane(0.4, 0.6, [0, stand_h + 0.475, 0.228], mf)
    if stand_h > 0:
        for sx in (-1, 1):
            r.box(0.05, stand_h, 0.05, [sx * 0.24, stand_h / 2, 0.18], ms)
            r.box(0.05, stand_h, 0.05, [sx * 0.24, stand_h / 2, -0.18], ms)
    l1 = [{"op": "box", "size": [0.6, 0.95, 0.45], "pos": [0, stand_h + 0.475, 0], "mat": mat},
          {"op": "plane", "size": [0.4, 0.6], "pos": [0, stand_h + 0.475, 0.228], "mat": mf}]
    l2 = [{"op": "box", "size": [0.6, 0.95 + stand_h, 0.45], "pos": [0, (0.95 + stand_h) / 2, 0], "mat": mat}]
    r.lod1(l1)
    r.lod2(l2)
    return r


# ---------------------------------------------------------------- solar

def frag_solar_array(cols: int, rows: int, tex: str = "rooftop/solar_mono_a",
                     color: str = "#d8d8dc") -> R:
    """PV array (1.65m landscape modules, 2 per row) with hand LODs."""
    r = R("_frag.solar", "_", [], "")
    mf = r.mat({"tex": tex, "color": color, "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    T = math.radians(22)
    for row in range(rows):
        z = (row - (rows - 1) / 2) * 1.06
        for col in range(cols):
            x = (col - (cols - 1) / 2) * 1.72
            cy = 0.10 + 0.495 * math.sin(T)
            r.box(1.65, 0.035, 0.99, [x, cy, z], mf, rot=[22, 0, 0])
    # legs only on outer modules (keeps tris low, reads same)
    for row in range(rows):
        z = (row - (rows - 1) / 2) * 1.06
        for x in ((cols - 1) / 2 * 1.72 if cols > 1 else 0, -(cols - 1) / 2 * 1.72 if cols > 1 else 0):
            r.box(0.05, 0.1, 0.05, [x, 0.05, z + 0.42], ms)
            r.box(0.05, 0.4, 0.05, [x, 0.2, z - 0.42], ms)
    w = cols * 1.72 + 0.1
    l1 = [{"op": "box", "size": [w, 0.05, rows * 1.06], "pos": [0, 0.30, 0], "rot": [22, 0, 0], "mat": mf},
          {"op": "box", "size": [0.08, 0.4, 0.08], "pos": [-(cols - 1) / 2 * 1.72 if cols > 1 else 0, 0.2, 0], "mat": ms}]
    l2 = [{"op": "box", "size": [w, 0.06, rows * 1.06], "pos": [0, 0.30, 0], "rot": [22, 0, 0], "mat": mf}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_etc(tubes: int = 14, span: float = 1.2) -> R:
    r = R("_frag.etc", "_", [], "")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_steel_galv())
    for i in range(tubes):
        x = -span / 2 + (span / tubes) * (i + 0.5)
        r.cyl(0.028, 0.028, 1.27, [x, 0.5, 0.03], mt, seg=4, rot=[-57, 0, 0])
    r.cyl(0.16, 0.16, span, [0, 1.02, -0.35], mk, seg=6, rot=[0, 0, 90])
    r.box(0.05, 1.0, 0.05, [-span / 2 + 0.1, 0.5, -0.35], mk, mirror="x")
    r.box(span, 0.04, 0.04, [0, 0.16, 0.56], mk)
    l1 = [{"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.5, 0.03], "rot": [-57, 0, 0], "seg": 4, "mat": mt}
          for x in (-span * 0.3, 0, span * 0.3)]
    l1.append({"op": "cyl", "size": [0.16, 0.16, span], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 5, "mat": mk})
    l2 = [{"op": "box", "size": [span, 0.06, 1.1], "pos": [0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt},
          {"op": "cyl", "size": [0.16, 0.16, span], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 4, "mat": mk}]
    r.lod1(l1)
    r.lod2(l2)
    return r


# ---------------------------------------------------------------- life

def frag_clothesline(posts: int = 2, length: float = 3.0) -> R:
    r = R("_frag.clothesline", "_", [], "")
    mp = r.mat(m_bamboo())
    mw = r.mat(m_rust())
    h = 1.6
    for i in range(posts):
        x = -length / 2 + i * (length / (posts - 1))
        r.cyl(0.025, 0.035, h, [x, h / 2, 0], mp, seg=5, uv={"scale": [1, 2]})
        r.cyl(0.012, 0.012, 0.5, [x, h - 0.03, 0], mp, seg=4, rot=[90, 0, 0])
    for zo in (-0.2, 0, 0.2):
        r.tube([[-length / 2, h - 0.05, zo], [length / 2, h - 0.05, zo]], 0.003, mw, seg=3)
    xs = [-length / 2 + i * (length / (posts - 1)) for i in range(posts)]
    l1 = [{"op": "cyl", "size": [0.03, 0.035, h], "pos": [x, h / 2, 0], "seg": 4, "mat": mp} for x in xs]
    l1.append({"op": "box", "size": [length, 0.02, 0.02], "pos": [0, h - 0.05, 0], "mat": mw})
    l2 = [{"op": "box", "size": [length, 0.9, 0.04], "pos": [0, h - 0.45, 0], "mat": mp}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_pots(n: int = 3) -> R:
    r = R("_frag.pots", "_", [], "")
    mp = r.mat({"tex": "rooftop/clay_pot_a", "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
    sizes = [(0.13, 0.28), (0.16, 0.33), (0.11, 0.22), (0.19, 0.38)]
    for i in range(min(n, 4)):
        rr, h = sizes[i]
        x = -0.3 * (min(n, 4) - 1) / 2 + i * 0.3
        r.lathe(pot_profile(rr, h), [x, 0, 0], mp, seg=7)
    l1 = [{"op": "cyl", "size": [0.14, 0.17, 0.33], "pos": [-0.3 * (min(n, 4) - 1) / 2 + i * 0.3, 0.165, 0], "seg": 4, "mat": mp}
          for i in range(min(n, 4))]
    l2 = [{"op": "box", "size": [n * 0.3, 0.33, 0.42], "pos": [0, 0.165, 0], "mat": mp}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_pump() -> R:
    r = R("_frag.pump", "_", [], "")
    mp = r.mat(m_paint_worn("#2e4a5c", 0.45, 0.8))
    ms = r.mat(m_steel_galv())
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(0.5, 0.06, 0.5, [0, 0.03, 0], mc)
    r.box(0.42, 0.2, 0.22, [0, 0.17, 0], mp)
    r.cyl(0.055, 0.055, 0.14, [0, 0.17, 0.18], mp, seg=7, rot=[0, 90, 0])
    r.cyl(0.025, 0.025, 0.85, [0.26, 0.6, 0], ms, seg=5, rot=[0, 0, 12])
    l1 = [{"op": "box", "size": [0.42, 0.22, 0.25], "pos": [0, 0.17, 0], "mat": mp},
          {"op": "box", "size": [0.5, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc},
          {"op": "cyl", "size": [0.025, 0.025, 0.85], "pos": [0.26, 0.6, 0], "rot": [0, 0, 12], "seg": 4, "mat": ms}]
    l2 = [{"op": "box", "size": [0.42, 0.22, 0.25], "pos": [0, 0.17, 0], "mat": mp},
          {"op": "box", "size": [0.5, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_stool() -> R:
    r = R("_frag.stool", "_", [], "")
    mp = r.mat({"tex": "samples/plastic_worn_a", "color": "#c8412c", "roughness": 0.55, "metalness": 0.0})
    r.cyl(0.16, 0.16, 0.04, [0, 0.28, 0], mp, seg=8)
    for a in (0, 120, 240):
        x = 0.13 * math.cos(math.radians(a))
        z = 0.13 * math.sin(math.radians(a))
        r.box(0.035, 0.28, 0.035, [x, 0.14, z], mp, rot=[0, -a, 3])
    l1 = [{"op": "cyl", "size": [0.16, 0.16, 0.3], "pos": [0, 0.15, 0], "seg": 5, "mat": mp}]
    l2 = [{"op": "cyl", "size": [0.16, 0.16, 0.3], "pos": [0, 0.15, 0], "seg": 4, "mat": mp}]
    r.lod1(l1)
    r.lod2(l2)
    return r


def frag_wire_run(pts: List[List[float]]) -> R:
    r = R("_frag.wire", "_", [], "")
    ms = r.mat(m_rust())
    r.tube(pts, 0.005, ms, seg=3)
    l1 = [{"op": "tube", "path": pts, "r": 0.005, "seg": 3, "mat": ms}]
    r.lod1(l1)
    r.lod2([])
    return r
