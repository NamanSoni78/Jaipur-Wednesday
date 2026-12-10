#!/usr/bin/env python3
"""fam_solar.py — rooftop solar: PV modules/arrays + ETC water heaters.

Real dims: 325W poly module 1.65x0.99m; 540W mono 2.28x1.13m; Jaipur tilt
~22 deg (lat 26.9); ETC 100 LPD = 20 x Ø58mm x 1.5m tubes + Ø0.36 tank."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, m_steel_galv, m_paint_worn, m_rust, m_concrete, m_glass, m_dark

TILT = 22.0  # degrees — Jaipur home-install tilt


def add_pv_module(r: R, cx: float, cz: float, w: float, h: float, tilt: float,
                  mat_face: int, mat_frame: int, y0: float = 0.0,
                  facing: float = 0.0) -> None:
    """One PV module on 2 support chocks. rot=[+tilt] tips the local +Z (panel
    top) toward -Z (north): panel faces up-south; low south edge rests on the
    front chock, high north edge on the rear chock — nothing floats."""
    T = math.radians(tilt)
    cy = y0 + 0.10 + (h / 2) * math.sin(T)
    # panel plane: [w, thickness, h] with the long side on local Z
    r.box(w, 0.035, h, [cx, cy, cz], mat_face, rot=[tilt, facing, 0])
    # chocks under the low (south, +z) and high (north, -z) edges
    front_z = cz + (h / 2) * math.cos(T)
    rear_z = cz - (h / 2) * math.cos(T)
    high_h = 0.10 + h * math.sin(T)
    for sx in (-w / 2 + 0.12, w / 2 - 0.12):
        r.box(0.05, 0.10, 0.05, [cx + sx, y0 + 0.05, front_z], mat_frame)
        r.box(0.05, high_h, 0.05, [cx + sx, y0 + high_h / 2, rear_z], mat_frame)


def panel_single(rid: str, label: str, w: float, h: float, tilt: float,
                 tex: str, tags: List[str], notes: str, klass: str = "class:default") -> R:
    r = R(rid, label, tags + [klass], notes)
    mf = r.mat({"tex": tex, "color": "#b0c0dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    add_pv_module(r, 0, 0, w, h, tilt, mf, ms)
    r.lod1([
        {"op": "box", "size": [w, 0.05, h], "pos": [0, 0.10 + (h / 2) * math.sin(math.radians(tilt)), 0],
         "rot": [tilt, 0, 0], "mat": mf},
        {"op": "box", "size": [0.06, 0.4, 0.06], "pos": [0, 0.2, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [w, 0.06, h], "pos": [0, 0.10 + (h / 2) * math.sin(math.radians(tilt)), 0],
         "rot": [tilt, 0, 0], "mat": mf},
    ])
    r.variant("blue_poly", ["#b0c0dc", None])
    r.variant("black_mono", ["#d8d8dc", None])
    r.variant("dusty", ["#c4baa0", None])
    return r.finish()


def panel_a() -> R:
    return panel_single(
        "rooftop.solar.panel.a", "Solar PV Module 325 W on Frame",
        0.99, 1.65, TILT, "rooftop/solar_poly_a",
        ["rooftop", "solar", "power", "utility", "exterior"],
        "325W polycrystalline module (1.65x0.99m — real module dims) on a 2-chock MS "
        "frame at 22 deg (Jaipur latitude install). Panel face = solar_poly_a cell grid.")


def panel_b() -> R:
    return panel_single(
        "rooftop.solar.panel.b", "Solar PV Module 540 W Mono on 4-Post Frame",
        1.13, 2.28, 18.0, "rooftop/solar_mono_a",
        ["rooftop", "solar", "power", "utility", "exterior"],
        "540W mono-PERC module (2.28x1.13m) on a 4-post galvanised frame at 18 deg — "
        "the 2020s home upgrade (subsidy-era installs).")


def panel_dusty() -> R:
    return panel_single(
        "rooftop.solar.panel.dusty", "Dusty Solar PV Module",
        0.99, 1.65, TILT, "rooftop/solar_mono_dusty_a",
        ["rooftop", "solar", "power", "utility", "exterior", "worn"],
        "Panel after a dusty May: dust film + bird droppings cut output ~15% (real "
        "Jaipur summer problem, panels get cleaned weekly in the season).")


def panel_flat() -> R:
    r = R("rooftop.solar.panel.flat", "Flat Ballasted PV Panel",
          ["rooftop", "solar", "power", "utility", "exterior"],
          "Flat-mounted panel on concrete ballast blocks (roofs that can't take "
          "penetrating frames).")
    mf = r.mat({"tex": "rooftop/solar_mono_a", "color": "#d8d8dc", "roughness": 0.3, "metalness": 0.1})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(1.0, 0.04, 1.65, [0, 0.22, 0], mf)
    for x in (-0.4, 0.4):
        r.box(0.2, 0.2, 0.3, [x, 0.1, -0.3], mc)
        r.box(0.2, 0.2, 0.3, [x, 0.1, 0.3], mc)
    r.lod1([
        {"op": "box", "size": [1.0, 0.05, 1.65], "pos": [0, 0.22, 0], "mat": mf},
        {"op": "box", "size": [0.2, 0.2, 0.6], "pos": [-0.4, 0.1, 0], "mat": mc, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [1.0, 0.07, 1.65], "pos": [0, 0.23, 0], "mat": mf},
    ])
    r.variant("black", ["#d8d8dc"])
    r.variant("blue", ["#b0c0dc"])
    return r.finish()


def panel_pair() -> R:
    r = R("rooftop.solar.panel.pair", "Solar PV Pair on Shared Rails",
          ["rooftop", "solar", "power", "utility", "exterior"],
          "Two portrait modules on one shared rail frame (1.1kW set — the typical "
          "single-room subsidy install).")
    mf = r.mat({"tex": "rooftop/solar_poly_a", "color": "#b0c0dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    for x in (-0.52, 0.52):
        add_pv_module(r, x, 0, 0.99, 1.65, TILT, mf, ms)
    r.lod1([
        {"op": "box", "size": [2.1, 0.05, 1.65], "pos": [0, 0.10 + (1.65 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
        {"op": "box", "size": [0.08, 0.4, 0.08], "pos": [-0.8, 0.2, 0], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [2.1, 0.06, 1.65], "pos": [0, 0.10 + (1.65 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
    ])
    r.variant("blue_poly", ["#b0c0dc", None])
    r.variant("black_mono", ["#d8d8dc", None])
    return r.finish()


def array_2x2() -> R:
    r = R("rooftop.solar.array.2x2", "Solar PV Array 2x2 (1.3 kW)",
          ["rooftop", "solar", "power", "utility", "exterior", "class:detail"],
          "4-module landscape array on a 3-post rail frame — the 1.3kW home array "
          "(runs fans + fridge through the day). class:detail for the array frame.")
    mf = r.mat({"tex": "rooftop/solar_poly_a", "color": "#b0c0dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    # 2 landscape rows x 2 modules
    for row, z in ((-0.55, -0.28), (0.55, 0.28)):
        for x in (-0.87, 0.87):
            add_pv_module(r, x, z, 1.65, 0.99, TILT, mf, ms)
    r.lod1([
        {"op": "box", "size": [3.5, 0.05, 1.85], "pos": [0, 0.10 + (1.85 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
        {"op": "box", "size": [0.08, 0.4, 0.08], "pos": [-1.6, 0.2, 0], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [3.5, 0.06, 1.85], "pos": [0, 0.10 + (1.85 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
    ])
    r.variant("blue_poly", ["#b0c0dc", None])
    r.variant("black_mono", ["#d8d8dc", None])
    r.variant("dusty", ["#c4baa0", None])
    return r.finish()


def array_6() -> R:
    r = R("rooftop.solar.array.6", "Solar PV Array 3x2 (2 kW)",
          ["rooftop", "solar", "power", "utility", "exterior", "class:detail"],
          "6-module array (2kW — with the subsidy, this is the standard 2021+ Jaipur "
          "home install running a 1.5-ton AC through the day).")
    mf = r.mat({"tex": "rooftop/solar_mono_a", "color": "#d8d8dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    for row, z in ((-0.55, -0.3), (0.55, 0.3)):
        for x in (-1.85, 0.0, 1.85):
            add_pv_module(r, x, z, 1.65, 0.99, TILT, mf, ms)
    r.lod1([
        {"op": "box", "size": [5.4, 0.05, 1.9], "pos": [0, 0.10 + (1.9 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
        {"op": "box", "size": [0.08, 0.4, 0.08], "pos": [-2.5, 0.2, 0], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [5.4, 0.06, 1.9], "pos": [0, 0.10 + (1.9 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
    ])
    r.variant("black_mono", ["#d8d8dc", None])
    r.variant("blue_poly", ["#b0c0dc", None])
    r.variant("dusty", ["#c4baa0", None])
    return r.finish()


def array_8() -> R:
    r = R("rooftop.solar.array.8", "Solar PV Array 4x2 (3 kW)",
          ["rooftop", "solar", "power", "utility", "exterior", "class:detail"],
          "8-module 3kW array on tall legs clearing the parapet — net-metered homes.")
    mf = r.mat({"tex": "rooftop/solar_mono_a", "color": "#d8d8dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    for row, z in ((-0.6, -0.32), (0.6, 0.32)):
        for x in (-2.45, -0.82, 0.82, 2.45):
            add_pv_module(r, x, z, 1.65, 0.99, TILT, mf, ms)
    r.lod1([
        {"op": "box", "size": [7.0, 0.05, 2.0], "pos": [0, 0.10 + (2.0 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
        {"op": "box", "size": [0.08, 0.4, 0.08], "pos": [-3.2, 0.2, 0], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [7.0, 0.06, 2.0], "pos": [0, 0.10 + (2.0 / 2) * math.sin(math.radians(TILT)), 0], "rot": [TILT, 0, 0], "mat": mf},
    ])
    r.variant("black_mono", ["#d8d8dc", None])
    r.variant("blue_poly", ["#b0c0dc", None])
    return r.finish()


def array_ew() -> R:
    r = R("rooftop.solar.array.ew", "East-West Dual-Tilt Array",
          ["rooftop", "solar", "power", "utility", "exterior", "class:detail"],
          "Modern dual-tilt (east+west faces) ballasted array — 2023+ commercial "
          "rooftops, no penetration, uniform generation curve.")
    mf = r.mat({"tex": "rooftop/solar_mono_a", "color": "#d8d8dc", "roughness": 0.3, "metalness": 0.1})
    ms = r.mat(m_steel_galv())
    # two back-to-back tilted planes
    r.box(4.2, 0.04, 1.1, [0, 0.5, 0.42], mf, rot=[-12, 0, 0])
    r.box(4.2, 0.04, 1.1, [0, 0.5, -0.42], mf, rot=[12, 0, 0])
    # center spine + ballast feet
    r.box(4.2, 0.16, 0.1, [0, 0.42, 0], ms)
    for x in (-1.9, 0, 1.9):
        r.box(0.3, 0.34, 0.9, [x, 0.17, 0], ms)
    r.lod1([
        {"op": "box", "size": [4.2, 0.5, 1.9], "pos": [0, 0.35, 0], "mat": mf},
    ])
    r.lod2([
        {"op": "box", "size": [4.2, 0.55, 1.9], "pos": [0, 0.35, 0], "mat": mf},
    ])
    r.variant("black_mono", ["#d8d8dc", None])
    r.variant("blue_poly", ["#b0c0dc", None])
    return r.finish()


def panel_leaning() -> R:
    r = R("rooftop.solar.panel.lean", "Spare PV Panel Leaning on Parapet",
          ["rooftop", "solar", "spare", "utility", "exterior"],
          "Spare/replacement module leaned against the parapet — waiting for the "
          "electrician who promised to come Tuesday.")
    mf = r.mat({"tex": "rooftop/solar_mono_dusty_a", "color": "#c4baa0", "roughness": 0.3, "metalness": 0.5})
    ms = r.mat(m_rust())
    r.box(1.13, 0.04, 2.28, [0, 1.14, 0.12], mf, rot=[-24, 0, 0])
    r.box(0.06, 0.5, 0.06, [-0.9, 0.25, -0.5], ms)
    r.lod1([
        {"op": "box", "size": [1.13, 0.05, 2.28], "pos": [0, 1.14, 0.12], "rot": [-24, 0, 0], "mat": mf},
    ])
    r.lod2([
        {"op": "box", "size": [1.13, 0.06, 2.28], "pos": [0, 1.14, 0.12], "rot": [-24, 0, 0], "mat": mf},
    ])
    r.variant("dusty", ["#c4baa0"])
    r.variant("black", ["#d8d8dc"])
    return r.finish()


def inverter_box() -> R:
    r = R("rooftop.solar.inverter", "Solar Inverter + DC Conduit",
          ["rooftop", "solar", "power", "utility", "hardware", "exterior"],
          "Grid-tie inverter on the stair-room wall: IP65 box + DC conduit from "
          "the array + earthing strip. Ref: 3kW Growatt/Su-Kam wall units.")
    mb = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.3))
    ms = r.mat(m_steel_galv())
    mc = r.mat(m_paint_worn("#8a5a2a", 0.6, 0.4))  # earthing strip copper-ish
    r.box(0.42, 0.6, 0.18, [0, 1.4, 0], mb)  # inverter body
    r.plane(0.3, 0.12, [0, 1.62, 0.095], m_dark := r.mat({"color": "#14161a", "roughness": 0.8, "metalness": 0.0}))  # display
    r.tube([[0, 1.7, 0.1], [0, 2.1, 0.1], [0.6, 2.1, 0.1]], 0.016, ms, seg=4)  # DC conduit up
    r.tube([[0, 1.1, 0.1], [0, 0.7, 0.1]], 0.016, ms, seg=4)
    r.box(0.02, 1.8, 0.06, [0.24, 1.2, 0], mc)  # earth strip
    r.lod1([
        {"op": "box", "size": [0.42, 0.6, 0.18], "pos": [0, 1.4, 0], "mat": mb},
        {"op": "cyl", "size": [0.016, 0.016, 1.5], "pos": [0, 1.45, 0.1], "seg": 4, "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [0.42, 0.6, 0.2], "pos": [0, 1.4, 0], "mat": mb},
    ])
    r.variant("white", ["#d8d4cc"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


# --------------------------------------------------------------------------
# ETC solar water heaters
# --------------------------------------------------------------------------

def add_etc_heater(r: R, cx: float, cz: float, tubes: int, span: float,
                   mat_tube: int, mat_tank: int, mat_frame: int, klass_note: str = "",
                   tube_seg: int = 5) -> None:
    """Evacuated-tube collector bank + horizontal tank. Tubes tilt 33 deg
    (rx = -(90-33) tips a vertical cylinder's top toward -Z/north); tube
    bottoms rest on the front rail, tops enter the tank above."""
    tube_len = 1.27
    pitch = span / tubes
    for i in range(tubes):
        x = cx - span / 2 + pitch * (i + 0.5)
        # tube axis from bottom (x, 0.16, +0.56) to top (x, 0.87, -0.50)
        r.cyl(0.028, 0.028, tube_len, [x, 0.50, 0.03], mat_tube,
              seg=tube_seg, rot=[-57, 0, 0])
    # tank above the back ends
    r.cyl(0.18, 0.18, span, [cx, 1.02, -0.35], mat_tank, seg=8, rot=[0, 0, 90])
    r.sphere(0.18, [cx - span / 2, 1.02, -0.35], mat_tank, seg=6)
    r.sphere(0.18, [cx + span / 2, 1.02, -0.35], mat_tank, seg=6)
    # frame: 2 legs + cross
    r.box(0.05, 1.0, 0.05, [cx - span / 2 + 0.1, 0.5, -0.35], mat_frame)
    r.box(0.05, 1.0, 0.05, [cx + span / 2 - 0.1, 0.5, -0.35], mat_frame)
    r.box(span, 0.04, 0.04, [cx, 1.02, -0.35], mat_frame)
    # front support rail under tube bottoms
    r.box(span, 0.04, 0.04, [cx, 0.16, 0.56], mat_frame)
    for x in (cx - span / 2 + 0.15, cx + span / 2 - 0.15):
        r.box(0.04, 0.14, 0.04, [x, 0.07, 0.56], mat_frame)


def etc_100lpd() -> R:
    r = R("rooftop.solar.wh.100lpd", "ETC Solar Water Heater 100 LPD",
          ["rooftop", "solar", "water", "heater", "utility", "exterior", "class:detail"],
          "Evacuated-tube collector, 100 litres/day: 20 x Ø58mm x 1.5m tubes tilted "
          "33 deg + Ø0.36m x 1.55m horizontal tank. Ref: Surya/Racold ETC 100 LPD "
          "(the single most common rooftop heater in Jaipur).")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_steel_galv())
    add_etc_heater(r, 0, 0, 20, 1.55, mt, mk, mk)
    # hand LODs: 10 tubes seg4 + tank + frame
    l1 = [
        {"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.50, 0.03],
         "rot": [-57, 0, 0], "mat": mt, "seg": 4}
        for x in (-0.7, -0.54, -0.38, -0.22, -0.06, 0.10, 0.26, 0.42, 0.58, 0.74)
    ]
    l1.append({"op": "cyl", "size": [0.18, 0.18, 1.55], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 6, "mat": mk})
    l1.append({"op": "box", "size": [0.05, 1.0, 0.05], "pos": [-0.68, 0.5, -0.35], "mat": mk, "mirror": "x"})
    l2 = [
        {"op": "box", "size": [1.55, 0.06, 1.1], "pos": [0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt},
        {"op": "cyl", "size": [0.18, 0.18, 1.55], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 4, "mat": mk},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("glass_blue", ["#16233e", None])
    r.variant("aged", ["#3a4a6a", None])
    return r.finish()


def etc_200lpd() -> R:
    r = R("rooftop.solar.wh.200lpd", "ETC Solar Water Heater 200 LPD",
          ["rooftop", "solar", "water", "heater", "utility", "exterior", "class:detail"],
          "200 LPD twin-bank heater with wider tank (Ø0.42m x 1.8m) — bigger families.")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_steel_galv())
    add_etc_heater(r, 0, 0, 24, 1.8, mt, mk, mk)
    l1 = [
        {"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.50, 0.03], "rot": [-57, 0, 0], "mat": mt, "seg": 4}
        for x in (-0.72, -0.24, 0.24, 0.72)
    ]
    l1.append({"op": "cyl", "size": [0.21, 0.21, 1.8], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 6, "mat": mk})
    l1.append({"op": "box", "size": [0.05, 1.0, 0.05], "pos": [-0.8, 0.5, -0.35], "mat": mk, "mirror": "x"})
    l2 = [
        {"op": "box", "size": [1.8, 0.06, 1.1], "pos": [0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt},
        {"op": "cyl", "size": [0.21, 0.21, 1.8], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 4, "mat": mk},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("glass_blue", ["#16233e", None])
    r.variant("aged", ["#3a4a6a", None])
    return r.finish()


def etc_banked() -> R:
    r = R("rooftop.solar.wh.bank", "ETC Heater Bank (2 x 100 LPD)",
          ["rooftop", "solar", "water", "heater", "utility", "exterior", "class:detail"],
          "Two 100LPD heaters side-by-side with the link pipe — hostel/guest-house "
          "banks of 2-4 units.")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_steel_galv())
    add_etc_heater(r, -1.0, 0, 20, 1.55, mt, mk, mk, tube_seg=4)
    add_etc_heater(r, 1.0, 0, 20, 1.55, mt, mk, mk, tube_seg=4)
    r.tube([[-1.0, 1.05, -0.35], [1.0, 1.05, -0.35]], 0.015, mk, seg=4)
    l1 = [
        {"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.50, 0.03], "rot": [-57, 0, 0], "mat": mt, "seg": 4}
        for x in (-1.6, -1.0, -0.4, 0.4, 1.0, 1.6)
    ]
    l1.append({"op": "cyl", "size": [0.18, 0.18, 1.55], "pos": [-1.0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 5, "mat": mk, "mirror": "x"})
    l2 = [
        {"op": "box", "size": [1.55, 0.06, 1.1], "pos": [-1.0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt, "mirror": "x"},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("glass_blue", ["#16233e", None])
    return r.finish()


def etc_broken() -> R:
    r = R("rooftop.solar.wh.broken", "ETC Heater with 2 Broken Tubes",
          ["rooftop", "solar", "water", "heater", "utility", "exterior", "worn", "class:detail"],
          "Heater missing 2 tubes (burst in a hailstorm 3 years back) + a spare tube "
          "propped against the frame — output halved, family still 'meaning to fix it'.")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mk = r.mat(m_rust())
    add_etc_heater(r, 0, 0, 20, 1.55, mt, mk, mk)
    # remove 2 tubes (drop 2 of the 20): easier — mark by rebuilding those indexes
    # (we rebuild instead: keep as-is and remove via list surgery below)
    tube_parts = [p for p in r.parts if p.get("op") == "cyl" and p.get("size", [0, 0])[0] == 0.028]
    for p in tube_parts[5:7]:
        r.parts.remove(p)
    # spare tube leaning
    r.cyl(0.03, 0.03, 1.4, [0.95, 0.6, 0.35], mt, seg=5, rot=[0, 0, 72])
    l1 = [
        {"op": "cyl", "size": [0.028, 0.028, 1.27], "pos": [x, 0.50, 0.03], "rot": [-57, 0, 0], "mat": mt, "seg": 4}
        for x in (-0.7, -0.155, 0.155, 0.7)
    ]
    l1.append({"op": "cyl", "size": [0.18, 0.18, 1.55], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 5, "mat": mk})
    l2 = [
        {"op": "box", "size": [1.55, 0.06, 1.1], "pos": [0, 0.55, 0.03], "rot": [-33, 0, 0], "mat": mt},
        {"op": "cyl", "size": [0.18, 0.18, 1.55], "pos": [0, 1.02, -0.35], "rot": [0, 0, 90], "seg": 4, "mat": mk},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("glass_blue", ["#16233e", None])
    return r.finish()


def etc_spares() -> R:
    r = R("rooftop.solar.wh.spares", "Spare ETC Tubes Bundle",
          ["rooftop", "solar", "spare", "utility", "micro"],
          "5 spare evacuated tubes in a wooden channel against the parapet — bought "
          "after the hailstorm, waiting.")
    mt = r.mat({"color": "#16233e", "roughness": 0.2, "metalness": 0.1,
                "transparent": True, "opacity": 0.85})
    mw = r.mat({"tex": "samples/teak_panel_a", "color": "#a8845a", "roughness": 0.8, "metalness": 0.0})
    r.box(1.6, 0.08, 0.5, [0, 0.04, 0], mw)  # channel base
    for i in range(5):
        x = -0.6 + i * 0.15
        r.cyl(0.03, 0.03, 1.5, [x, 0.12, 0], mt, seg=5, rot=[0, 0, 88])
    r.box(1.6, 0.06, 0.44, [0, 0.12, 0], mw)  # top channel
    l1 = [
        {"op": "cyl", "size": [0.03, 0.03, 1.5], "pos": [x, 0.12, 0], "rot": [0, 0, 88], "seg": 4, "mat": mt}
        for x in (-0.5, -0.2, 0.1, 0.4)
    ]
    l2 = [{"op": "box", "size": [1.6, 0.14, 0.44], "pos": [0, 0.12, 0], "mat": mt}]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("glass_blue", ["#16233e", "#a8845a"])
    return r.finish()


ALL = [panel_a, panel_b, panel_dusty, panel_flat, panel_pair,
       array_2x2, array_6, array_8, array_ew, panel_leaning, inverter_box,
       etc_100lpd, etc_200lpd, etc_banked, etc_broken, etc_spares]


def main() -> int:
    n = 0
    for fn in ALL:
        if fn():
            n += 1
    print(f"solar family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
