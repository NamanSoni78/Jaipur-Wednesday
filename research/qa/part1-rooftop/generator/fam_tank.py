#!/usr/bin/env python3
"""fam_tank.py — the Sintex universe: vertical/horizontal tanks, stands,
clusters, drums, buckets, pump sets. Real dims in shapes.TANK_DIMS."""
from __future__ import annotations

import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, m_plastic, m_steel_galv, m_rust, m_concrete, m_brick, m_paint_worn,
                m_plaster, m_dark)
from shapes import (TANK_DIMS, TANK_COLORS, TANK_HEX, add_vertical_tank, add_stand_4leg,
                    add_stand_3leg, add_bucket, add_mug, add_pipe_run,
                    add_tank_lod1_body, add_tank_lod2_body)


def _tank_variants(r: R, mat_idx: int, extra_len: int = 0):
    for nm, c in zip(TANK_COLORS, TANK_HEX):
        cols = [c] + [None] * (len(r.materials) - 1)
        r.variant(nm, cols)


def vertical_base(rid: str, label: str, size: str, extra_notes: str,
                  tex: str = "rooftop/plastic_tank_a",
                  tags: List[str] | None = None) -> R:
    """A bare vertical Sintex tank standing on the roof slab (with custom LODs)."""
    r = R(rid, label, tags or ["rooftop", "tank", "water", "utility", "exterior"],
          f"Sintex-style {size}L vertical loft tank, Ø{TANK_DIMS[size][0]*2:.2f}m x "
          f"{TANK_DIMS[size][1]:.2f}m H (real product dims; 1000L = the gold-sample "
          f"1120x1220mm). {extra_notes}")
    mat = r.mat(m_plastic(tex, "#26282a", 0.55))
    add_vertical_tank(r, 0, 0, size, mat)
    # custom LODs via a throwaway helper recipe (same material spec)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": tex, "color": "#26282a", "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, size, hm)
    l1 = list(helper.parts)
    helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, size, hm)
    l2 = list(helper.parts)
    r.lod1(l1)
    r.lod2(l2)
    _tank_variants(r, mat)
    return r


def vertical_500() -> R:
    r = vertical_base("rooftop.tank.vertical.500", "500 L Vertical Water Tank (Black)", "500",
                      "The standard 500L black loft tank — the single most common object on "
                      "any Indian roof. Sits directly on the terrace slab.")
    return r.finish()


def vertical_750slim() -> R:
    r = vertical_base("rooftop.tank.vertical.750slim", "750 L Slim Vertical Water Tank", "750slim",
                      "Slim 0.75m-dia tall tank for tight stair-box corners.")
    return r.finish()


def vertical_1000() -> R:
    r = vertical_base("rooftop.tank.vertical.1000", "1000 L Vertical Water Tank", "1000",
                      "Exactly the gold-standard sample geometry (1120x1220mm) minus the stand "
                      "— for direct-on-slab placement.")
    return r.finish()


def vertical_2000() -> R:
    r = vertical_base("rooftop.tank.vertical.2000", "2000 L Vertical Water Tank", "2000",
                      "The big 2000L family/hostel tank (Ø1.32 x 1.68m).")
    return r.finish()


def vertical_1000_algae() -> R:
    r = R("rooftop.tank.vertical.1000.algae", "1000 L Water Tank with Algae Streaks",
          ["rooftop", "tank", "water", "utility", "exterior", "worn"],
          "1000L tank after 8 monsoons: green algae streaks from the lid seam, mineral "
          "limescale runs, darker base ring. Ref: every tank older than 5 years in Jaipur.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_algae_a", "#26282a", 0.6))
    add_vertical_tank(r, 0, 0, "1000", mat)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_algae_a", "color": "#26282a",
                     "roughness": 0.6, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_1000_label() -> R:
    r = R("rooftop.tank.vertical.1000.label", "1000 L Water Tank with Label Plate",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "1000L tank with the brand label plate on the belly (STORWELL 1000 L) and "
          "sun-bleached body. Label is a plane decal so it reads at LOD0 distance.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#3a5f7d", 0.55))
    add_vertical_tank(r, 0, 0, "1000", mat, label=True)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#3a5f7d",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_1000_nozzle() -> R:
    r = R("rooftop.tank.vertical.1000.nozzle", "1000 L Tank with Float Valve Inlet",
          ["rooftop", "tank", "water", "utility", "plumbing", "exterior", "class:detail"],
          "Tank with the float-valve inlet assembly: 15mm CPVC inlet bent over the neck, "
          "brass ball-cock arm + float ball inside the neck line, plus the drip shield disc "
          "under the overflow stub.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_steel_galv())
    mb = r.mat({"color": "#c9a23a", "roughness": 0.3, "metalness": 0.9})
    add_vertical_tank(r, 0, 0, "1000", mat)
    rr, h = TANK_DIMS["1000"]
    neck = max(0.2, rr * 0.42)
    # inlet pipe rising outside and bending over the neck
    add_pipe_run(r, [[-rr - 0.25, 0.0, rr + 0.15], [-rr - 0.25, h + 0.12, rr + 0.15],
                     [-0.05, h + 0.12, rr + 0.15]], 0.012, ms, seg=5)
    # ball cock arm + float
    r.cyl(0.01, 0.01, 0.16, [-0.03, h + 0.1, rr + 0.1], mb, seg=4, rot=[0, 90, 0])
    r.sphere(0.045, [-0.13, h + 0.04, rr + 0.1], mb, seg=7)
    # drip shield under overflow
    r.cyl(0.05, 0.05, 0.02, [rr * 0.62, h * 0.68, rr * 0.62], ms, seg=6)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    l1.append({"op": "cyl", "size": [0.012, 0.012, h + 0.3], "pos": [-rr - 0.25, (h + 0.3) / 2, rr + 0.15], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_1000_openlid() -> R:
    r = R("rooftop.tank.vertical.1000.openlid", "1000 L Tank, Lid Ajar with Mug",
          ["rooftop", "tank", "water", "utility", "exterior", "worn"],
          "Lid leaning against the tank + steel mug on the neck rim — the daily-use state "
          "(someone just drew water for the kitchen).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    mm = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    add_vertical_tank(r, 0, 0, "1000", mat, lid_open=True)
    add_mug(r, 0.08, 0.06, TANK_DIMS["1000"][1] + 0.06, mm)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_1000_cracked() -> R:
    r = R("rooftop.tank.vertical.1000.cracked", "1000 L Tank with Crack Repair",
          ["rooftop", "tank", "water", "utility", "exterior", "worn"],
          "Hairline stress crack at the shoulder with the classic m-seal/duct-tape repair "
          "band — tanks get patched, not replaced.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    mt = r.mat({"color": "#b8b09a", "roughness": 0.8, "metalness": 0.0})
    md = r.mat(m_dark("#141416"))
    add_vertical_tank(r, 0, 0, "1000", mat)
    rr, h = TANK_DIMS["1000"]
    # crack decal (dark zigzag line on the shoulder) + repair band
    r.plane(0.02, 0.5, [rr * 0.86, h * 0.62, rr * 0.4], md, rot=[0, 25, 0])
    r.cyl(rr * 1.02, rr * 1.02, 0.09, [0, h * 0.62, 0], mt, seg=8)  # band wrap
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_2000_manhole() -> R:
    r = R("rooftop.tank.vertical.2000.manhole", "2000 L Tank with Side Manhole",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "2000L with the service manhole ring + bolt plate on the side (big tanks have "
          "clean-out access).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#2e5e3a", 0.55))
    add_vertical_tank(r, 0, 0, "2000", mat)
    rr, h = TANK_DIMS["2000"]
    mh = r.mat({"color": "#1c1e20", "roughness": 0.6, "metalness": 0.0})
    r.cyl(0.14, 0.14, 0.06, [rr * 0.97, h * 0.25, 0], mh, seg=8, rot=[0, 90, 0])
    for a in (-40, 0, 40):
        import math as _m
        ax = rr * 0.99 * _m.cos(_m.radians(a))
        az = rr * 0.99 * _m.sin(_m.radians(a))
        r.sphere(0.012, [ax, h * 0.25, az], mh, seg=4)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#2e5e3a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "2000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "2000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def vertical_500_plinth() -> R:
    r = R("rooftop.tank.vertical.500.plinth", "500 L Tank on Brick Plinth",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "500L on a 0.15m brick plinth ring — kept off the slab for clean-out and level.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#d8d6ce", 0.55))
    mb = r.mat(m_brick())
    add_vertical_tank(r, 0, 0, "500", mat)
    rr, h = TANK_DIMS["500"]
    r.box(rr * 2 + 0.14, 0.15, rr * 2 + 0.14, [0, 0.075, 0], mb, uv={"scale": [3, 1]})
    # shift tank up onto the plinth
    for p in r.parts:
        if p.get("op") in ("lathe", "cyl"):
            p["pos"][1] += 0.15 if p["pos"][1] < h else 0
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#d8d6ce",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "500", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 0.15
    l1.insert(0, {"op": "box", "size": [rr * 2 + 0.14, 0.15, rr * 2 + 0.14], "pos": [0, 0.075, 0], "mat": mb})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


# ---------------------------------------------------------------- horizontal

def horizontal_base(rid: str, label: str, dia: float, length: float, leg_h: float,
                    pipes: bool, algae: bool = False) -> R:
    r = R(rid, label,
          ["rooftop", "tank", "water", "utility", "loft", "exterior", ("class:detail" if pipes else "class:default")],
          f"Horizontal loft tank Ø{dia}m x {length}m on a welded 4-leg stand {leg_h}m "
          f"(the loft-tank shape used when headroom matters)."
          + (" With inlet/outlet plumbing." if pipes else "")
          + (" Weathered with algae." if algae else ""))
    tex = "rooftop/plastic_tank_algae_a" if algae else "rooftop/plastic_tank_a"
    mat = r.mat(m_plastic(tex, "#26282a", 0.55))
    ms = r.mat(m_rust())
    # body: lathe profile rotated to horizontal (axis along X)
    prof = [
        [0.0, 0.0],
        [dia / 2 * 0.92, 0.003],
        [dia / 2, length * 0.28],
        [dia / 2 * 0.97, length * 0.75],
        [dia / 2 * 0.8, length * 0.94],
        [dia / 2 * 0.62, length * 0.985],
        [0.0, length],
    ]
    r.lathe(prof, [0, dia / 2 + leg_h, 0], mat, seg=10, rot=[0, 0, 90])
    # manhole lid at top center
    r.cyl(0.12, 0.12, 0.05, [0, dia + leg_h + 0.02, 0], mat, seg=8, rot=[0, 90, 0])
    # legs
    add_stand_4leg(r, 0, 0, length * 0.55, dia * 0.8, leg_h, ms, braces=False)
    if pipes:
        add_pipe_run(r, [[length / 2 + 0.12, leg_h + dia / 2, 0], [length / 2 + 0.3, leg_h + dia / 2, 0.2],
                         [length / 2 + 0.3, 0.05, 0.2]], 0.015, ms, seg=5)
        add_pipe_run(r, [[-length / 2 - 0.12, leg_h + dia * 0.3, 0], [-length / 2 - 0.25, leg_h + dia * 0.3, -0.1],
                         [-length / 2 - 0.25, 0.05, -0.1]], 0.015, ms, seg=5)
    # LODs
    l1 = [
        {"op": "cyl", "size": [dia / 2, dia / 2, length], "pos": [0, dia / 2 + leg_h, 0], "rot": [0, 0, 90], "seg": 6, "mat": mat},
        {"op": "box", "size": [length * 0.55, leg_h, dia * 0.8], "pos": [0, leg_h / 2, 0], "mat": ms},
    ]
    l2 = [
        {"op": "cyl", "size": [dia / 2, dia / 2, length], "pos": [0, dia / 2 + leg_h, 0], "rot": [0, 0, 90], "seg": 4, "mat": mat},
        {"op": "box", "size": [length * 0.55, leg_h, dia * 0.8], "pos": [0, leg_h / 2, 0], "mat": ms},
    ]
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def horizontal_750() -> R:
    return horizontal_base("rooftop.tank.horizontal.750", "Horizontal Loft Tank 750 L",
                           0.76, 1.6, 0.35, pipes=False)


def horizontal_1000() -> R:
    return horizontal_base("rooftop.tank.horizontal.1000", "Horizontal Loft Tank 1000 L",
                           0.90, 2.1, 0.42, pipes=False)


def horizontal_1000_pipes() -> R:
    return horizontal_base("rooftop.tank.horizontal.1000.pipes", "Horizontal Loft Tank with Plumbing",
                           0.90, 2.1, 0.42, pipes=True)


def horizontal_750_algae() -> R:
    return horizontal_base("rooftop.tank.horizontal.750.algae", "Weathered Horizontal Loft Tank 750 L",
                           0.76, 1.6, 0.35, pipes=False, algae=True)


# ---------------------------------------------------------------- on stands

def onstand_3leg_500() -> R:
    r = R("rooftop.tank.onstand.3leg.500", "500 L Tank on Tripod Stand",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "500L on a 1.6m tripod ring stand — gravity-feed pressure for the ground floor. "
          "Ref: the classic 'tank on 3-leg tower' of older homes.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_rust())
    rr, h = TANK_DIMS["500"]
    add_stand_3leg(r, 0, 0, 0.5, 1.6, ms)
    for p in r.parts:
        pass
    # tank on top of stand
    add_vertical_tank(r, 0, 0, "500", mat)
    for p in r.parts[-3:]:
        if p.get("op") == "lathe" or p.get("op") == "cyl":
            p["pos"][1] += 1.6
    # hmm: add_vertical_tank adds body lathe + lid lathe + stub cyl; shift the LAST 3 parts
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "500", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 1.6
    l1.append({"op": "box", "size": [0.95, 1.6, 0.95], "pos": [0, 0.8, 0], "mat": ms})
    l2.append({"op": "box", "size": [0.95, 1.6, 0.95], "pos": [0, 0.8, 0], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def onstand_4leg_1000() -> R:
    r = R("rooftop.tank.onstand.4leg.1000", "1000 L Tank on Cross-Braced Stand",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "1000L on a taller (1.1m) cross-braced angle stand — the workhorse arrangement "
          "(gold-sample family, taller variant for first-floor head pressure).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_rust())
    rr, h = TANK_DIMS["1000"]
    add_stand_4leg(r, 0, 0, 1.0, 1.0, 1.1, ms, braces=True)
    add_vertical_tank(r, 0, 0, "1000", mat)
    for p in r.parts:
        if p.get("op") == "lathe" and p["profile"][0] == [0.0, 0.0] and len(p["profile"]) > 6:
            p["pos"][1] += 1.1
        elif p.get("op") in ("lathe", "cyl"):
            p["pos"][1] += 1.1
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 1.1
    l1.append({"op": "box", "size": [1.0, 1.1, 1.0], "pos": [0, 0.55, 0], "mat": ms})
    l2.append({"op": "box", "size": [1.0, 1.1, 1.0], "pos": [0, 0.55, 0], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def onstand_tower_1000() -> R:
    r = R("rooftop.tank.onstand.tower.1000", "1000 L Tank on High Tower Stand",
          ["rooftop", "tank", "water", "utility", "exterior", "class:detail"],
          "1000L on a 2.6m 4-leg tower with double cross-bracing + service rung ladder — "
          "the over-stair-box tower for 2nd-floor pressure. class:detail for the braced "
          "frame lattice.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_rust())
    add_stand_4leg(r, 0, 0, 0.95, 0.95, 2.6, ms, braces=False)
    # cross braces as thin tubes
    for sz in (-1, 1):
        r.tube([[0, 0.1, sz * 0.45], [0, 2.5, sz * 0.45]], 0.018, ms, seg=4)
        r.tube([[-0.45, 0.1, 0], [0.45, 1.35, 0]], 0.018, ms, seg=4)
    # ladder rungs
    for i in range(7):
        y = 0.25 + i * 0.34
        r.cyl(0.012, 0.012, 0.4, [0, y, 0.55], ms, seg=4, rot=[0, 0, 90])
    add_vertical_tank(r, 0, 0, "1000", mat)
    for p in r.parts:
        if p.get("op") == "lathe" or (p.get("op") == "cyl" and p.get("size", [0, 0, 0])[2] < 0.3):
            if p["pos"][1] < 2.6:
                p["pos"][1] += 2.6
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "1000", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 2.6
    l1.append({"op": "box", "size": [0.9, 2.6, 0.9], "pos": [0, 1.3, 0], "mat": ms})
    l2.append({"op": "box", "size": [0.9, 2.6, 0.9], "pos": [0, 1.3, 0], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def onstand_4leg_500() -> R:
    r = R("rooftop.tank.onstand.4leg.500", "500 L Tank on Squat Stand",
          ["rooftop", "tank", "water", "utility", "exterior"],
          "500L on a squat 0.45m stand — just enough height for the pump to gravity-top.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#2e5e3a", 0.55))
    ms = r.mat(m_rust())
    add_stand_4leg(r, 0, 0, 0.85, 0.85, 0.45, ms, braces=False)
    add_vertical_tank(r, 0, 0, "500", mat)
    for p in r.parts:
        if p.get("op") == "lathe" or (p.get("op") == "cyl" and p.get("size", [0, 0, 0])[2] < 0.3):
            p["pos"][1] += 0.45
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#2e5e3a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, 0, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, 0, 0, "500", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 0.45
    l1.append({"op": "box", "size": [0.85, 0.45, 0.85], "pos": [0, 0.225, 0], "mat": ms})
    l2.append({"op": "box", "size": [0.85, 0.45, 0.85], "pos": [0, 0.225, 0], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def onstand_dual_500() -> R:
    r = R("rooftop.tank.onstand.dual.500", "Twin 500 L Tanks on Shared Stand",
          ["rooftop", "tank", "water", "utility", "exterior", "class:detail"],
          "Two 500L tanks side-by-side on one wide 1.2m stand with a balance pipe between "
          "— the sibling-household split arrangement.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_rust())
    add_stand_4leg(r, -0.62, 0, 0.5, 0.5, 0.5, ms, braces=False)
    add_stand_4leg(r, 0.62, 0, 0.5, 0.5, 0.5, ms, braces=False)
    add_vertical_tank(r, -0.62, 0, "500", mat)
    add_vertical_tank(r, 0.62, 0, "500", mat)
    for p in r.parts:
        if p.get("op") == "lathe" or (p.get("op") == "cyl" and p.get("size", [0, 0, 0])[2] < 0.3):
            p["pos"][1] += 0.5
    # balance pipe between necks
    r.tube([[-0.62, 1.15, 0], [0.62, 1.15, 0]], 0.014, ms, seg=4)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, -0.62, 0, "500", hm)
    add_tank_lod1_body(helper, 0.62, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, -0.62, 0, "500", hm)
    add_tank_lod2_body(helper, 0.62, 0, "500", hm)
    l2 = list(helper.parts)
    for l in (l1, l2):
        for p in l:
            p["pos"][1] += 0.5
    l1.append({"op": "box", "size": [2.0, 0.5, 0.7], "pos": [0, 0.25, 0], "mat": ms})
    l2.append({"op": "box", "size": [2.0, 0.5, 0.7], "pos": [0, 0.25, 0], "mat": ms})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def cluster_1000_double() -> R:
    r = R("rooftop.tank.cluster.1000.double", "Double 1000 L Tank Cluster",
          ["rooftop", "tank", "water", "utility", "cluster", "exterior", "class:detail"],
          "Two 1000L tanks in a linked cluster with the connecting 25mm pipe + valve — "
          "flats with 16+ people.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_steel_galv())
    add_vertical_tank(r, -0.75, 0, "1000", mat)
    add_vertical_tank(r, 0.75, 0, "1000", mat)
    r.tube([[-0.75, 0.3, 0.35], [0.75, 0.3, 0.35]], 0.014, ms, seg=4)
    r.cyl(0.05, 0.05, 0.14, [0, 0.3, 0.35], ms, seg=6, rot=[0, 0, 90])
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, -0.75, 0, "1000", hm)
    add_tank_lod1_body(helper, 0.75, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, -0.75, 0, "1000", hm)
    add_tank_lod2_body(helper, 0.75, 0, "1000", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def cluster_500_triple() -> R:
    r = R("rooftop.tank.cluster.500.triple", "Triple 500 L Tank Cluster",
          ["rooftop", "tank", "water", "utility", "cluster", "exterior", "class:detail"],
          "Three 500L in a row (joint family terrace) with link pipes.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_steel_galv())
    for x in (-0.98, 0, 0.98):
        add_vertical_tank(r, x, 0, "500", mat)
    r.tube([[-0.98, 0.25, 0.3], [0.98, 0.25, 0.3]], 0.014, ms, seg=4)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    for x in (-0.98, 0, 0.98):
        add_tank_lod1_body(helper, x, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    for x in (-0.98, 0, 0.98):
        add_tank_lod2_body(helper, x, 0, "500", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def cluster_mixed() -> R:
    r = R("rooftop.tank.cluster.mixed", "Mixed Tank Cluster (1000 + 500)",
          ["rooftop", "tank", "water", "utility", "cluster", "exterior", "class:detail"],
          "1000L + 500L pair with link pipe — the incremental upgrade (add a small tank "
          "when the family grows).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    ms = r.mat(m_steel_galv())
    add_vertical_tank(r, -0.6, 0, "1000", mat)
    add_vertical_tank(r, 0.75, 0, "500", mat)
    r.tube([[-0.6, 0.25, 0.32], [0.75, 0.25, 0.3]], 0.014, ms, seg=4)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, -0.6, 0, "1000", hm)
    add_tank_lod1_body(helper, 0.75, 0, "500", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, -0.6, 0, "1000", hm)
    add_tank_lod2_body(helper, 0.75, 0, "500", hm)
    l2 = list(helper.parts)
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def loft_slab_a() -> R:
    r = R("rooftop.tank.loft.slab.a", "Loft Tank Slab Cluster",
          ["rooftop", "tank", "water", "utility", "cluster", "exterior", "class:detail"],
          "The classic loft: 4 brick columns + RCC slab at 0.55m with TWO 1000L tanks "
          "squatting under it (headroom-efficient storage — the 'loft tank' arrangement "
          "described by Sintex installers).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    mb = r.mat(m_brick())
    mc = r.mat(m_concrete("#b8b2a6"))
    # columns
    for x in (-1.1, 1.1):
        for z in (-0.75, 0.75):
            r.box(0.23, 0.55, 0.23, [x, 0.275, z], mb, uv={"scale": [1, 2]})
    r.box(2.5, 0.07, 1.9, [0, 0.585, 0], mc)
    add_vertical_tank(r, -0.55, 0, "1000", mat)
    add_vertical_tank(r, 0.55, 0, "1000", mat)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, -0.55, 0, "1000", hm)
    add_tank_lod1_body(helper, 0.55, 0, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, -0.55, 0, "1000", hm)
    add_tank_lod2_body(helper, 0.55, 0, "1000", hm)
    l2 = list(helper.parts)
    l1 = [{"op": "box", "size": [2.5, 0.07, 1.9], "pos": [0, 0.585, 0], "mat": mc},
           {"op": "box", "size": [0.23, 0.55, 0.23], "pos": [-1.1, 0.275, -0.75], "mat": mb, "mirror": "x"},
           {"op": "box", "size": [0.23, 0.55, 0.23], "pos": [-1.1, 0.275, 0.75], "mat": mb, "mirror": "x"}] + l1
    l2 = [{"op": "box", "size": [2.5, 0.07, 1.9], "pos": [0, 0.585, 0], "mat": mc},
          {"op": "box", "size": [0.23, 0.55, 0.23], "pos": [-1.1, 0.275, -0.75], "mat": mb, "mirror": "x"},
          {"op": "box", "size": [0.23, 0.55, 0.23], "pos": [-1.1, 0.275, 0.75], "mat": mb, "mirror": "x"}] + l2
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


def loft_room() -> R:
    r = R("rooftop.tank.loft.room", "Loft Tank Room (Open Front)",
          ["rooftop", "tank", "water", "utility", "shelter", "exterior", "class:detail"],
          "Covered tank room: 3 walls + slab roof, open front with two 1000L inside and "
          "the fill pipe running over the wall — keeps sun off the plastic (UV rule of "
          "thumb: shaded tanks last 2x).")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    mp = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#b8b2a6"))
    ms = r.mat(m_steel_galv())
    # walls: back + 2 sides, door-height front open
    r.box(2.6, 1.9, 0.12, [0, 0.95, -1.05], mp, uv={"scale": [3, 2]})
    r.box(0.12, 1.9, 2.1, [-1.24, 0.95, 0], mp, uv={"scale": [3, 2]})
    r.box(0.12, 1.9, 2.1, [1.24, 0.95, 0], mp, uv={"scale": [3, 2]})
    r.box(2.6, 0.08, 2.3, [0, 1.94, -0.05], mc)  # roof slab
    add_vertical_tank(r, -0.45, -0.25, "1000", mat)
    add_vertical_tank(r, 0.45, -0.25, "1000", mat)
    # fill pipe over the back wall
    add_pipe_run(r, [[0, 0, 1.15], [0, 1.5, 1.15], [0, 1.5, -0.6], [0, 1.28, -0.45]], 0.015, ms, seg=5)
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    add_tank_lod1_body(helper, -0.45, -0.25, "1000", hm)
    add_tank_lod1_body(helper, 0.45, -0.25, "1000", hm)
    l1 = list(helper.parts); helper.parts.clear()
    add_tank_lod2_body(helper, -0.45, -0.25, "1000", hm)
    add_tank_lod2_body(helper, 0.45, -0.25, "1000", hm)
    l2 = list(helper.parts)
    shell_l1 = [
        {"op": "box", "size": [2.6, 1.9, 0.12], "pos": [0, 0.95, -1.05], "mat": mp, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [0.12, 1.9, 2.1], "pos": [-1.24, 0.95, 0], "mat": mp, "mirror": "x"},
        {"op": "box", "size": [2.6, 0.08, 2.3], "pos": [0, 1.94, -0.05], "mat": mc},
    ]
    shell_l2 = [
        {"op": "box", "size": [2.6, 1.9, 0.12], "pos": [0, 0.95, -1.05], "mat": mp},
        {"op": "box", "size": [0.12, 1.9, 2.1], "pos": [-1.24, 0.95, 0], "mat": mp, "mirror": "x"},
        {"op": "box", "size": [2.6, 0.08, 2.3], "pos": [0, 1.94, -0.05], "mat": mc},
    ]
    r.lod1(shell_l1 + l1); r.lod2(shell_l2 + l2)
    _tank_variants(r, mat)
    return r.finish()


def cluster_bench() -> R:
    r = R("rooftop.tank.cluster.bench", "Tank Bench Cluster (4 x 500 L)",
          ["rooftop", "tank", "water", "utility", "cluster", "exterior", "class:detail"],
          "Long masonry bench (0.4m) carrying four 500L squat tanks — the guest-house "
          "row.")
    mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    mp = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#b8b2a6"))
    r.box(4.4, 0.4, 1.2, [0, 0.2, 0], mp, uv={"scale": [6, 1]})
    r.box(4.4, 0.05, 1.3, [0, 0.425, 0], mc)
    for i, x in enumerate((-1.65, -0.55, 0.55, 1.65)):
        add_vertical_tank(r, x, 0, "500", mat)
        for p in r.parts[-3:]:
            if p.get("op") in ("lathe", "cyl"):
                p["pos"][1] += 0.45
    helper = R("_h", "_", [], "")
    hm = helper.mat({"tex": "rooftop/plastic_tank_a", "color": "#26282a",
                     "roughness": 0.55, "metalness": 0.0})
    l1 = [{"op": "cyl", "size": [0.42, 0.4, 1.05], "pos": [x, 0.96, 0], "seg": 5, "mat": mat}
          for x in (-1.65, -0.55, 0.55, 1.65)]
    l2 = [{"op": "cyl", "size": [0.42, 0.4, 1.05], "pos": [x, 0.96, 0], "seg": 4, "mat": mat}
          for x in (-1.65, -0.55, 0.55, 1.65)]
    l2.append({"op": "box", "size": [4.4, 0.45, 1.3], "pos": [0, 0.225, 0], "mat": mp})
    r.lod1(l1); r.lod2(l2)
    _tank_variants(r, mat)
    return r.finish()


# ---------------------------------------------------------------- drums

def drum_single() -> R:
    r = R("rooftop.tank.drum.blue", "200 L Blue Plastic Drum",
          ["rooftop", "tank", "drum", "water", "utility", "exterior"],
          "200L blue drum (Ø0.58 x 0.9m) with ribs and ring lids — spare water storage "
          "and construction water on Indian terraces.")
    mat = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.5))
    prof = [[0, 0], [0.28, 0.002], [0.29, 0.15], [0.27, 0.35], [0.29, 0.55],
            [0.27, 0.75], [0.28, 0.88], [0.24, 0.9], [0.0, 0.901]]
    r.lathe(prof, [0, 0, 0], mat, seg=10)
    r.cyl(0.2, 0.2, 0.03, [0, 0.915, 0], mat, seg=8)
    l1 = [{"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0, 0.45, 0], "seg": 6, "mat": mat}]
    l2 = [{"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0, 0.45, 0], "seg": 4, "mat": mat}]
    r.lod1(l1); r.lod2(l2)
    r.variant("blue", ["#2b57a5"])
    r.variant("black", ["#26282a"])
    r.variant("white", ["#d8d6ce"])
    r.variant("green", ["#2e5e3a"])
    return r.finish()


def drum_pair() -> R:
    r = R("rooftop.tank.drum.pair", "Pair of 200 L Drums with Funnel",
          ["rooftop", "tank", "drum", "water", "utility", "exterior", "class:detail"],
          "Two drums (one faded) + the steel funnel used to fill them.")
    mat = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.5))
    mat2 = r.mat(m_plastic("samples/plastic_worn_a", "#7a9ab8", 0.6))
    ms = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    prof = [[0, 0], [0.28, 0.002], [0.29, 0.15], [0.27, 0.35], [0.29, 0.55],
            [0.27, 0.75], [0.28, 0.88], [0.24, 0.9], [0.0, 0.901]]
    r.lathe(prof, [-0.35, 0, 0], mat, seg=10)
    r.lathe(prof, [0.35, 0, 0], mat2, seg=10)
    # funnel on top
    r.cone(0.12, 0.18, [0.35, 0.99, 0], ms, seg=8)
    r.cyl(0.02, 0.02, 0.1, [0.35, 0.88, 0], ms, seg=5)
    l1 = [{"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [-0.35, 0.45, 0], "seg": 6, "mat": mat},
          {"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0.35, 0.45, 0], "seg": 6, "mat": mat2}]
    l2 = [{"op": "box", "size": [1.3, 0.9, 0.6], "pos": [0, 0.45, 0], "mat": mat}]
    r.lod1(l1); r.lod2(l2)
    r.variant("blue_faded", ["#2b57a5", "#7a9ab8"])
    r.variant("black_white", ["#26282a", "#d8d6ce"])
    return r.finish()


def rain_filter() -> R:
    r = R("rooftop.tank.rain.filter", "Rainwater Harvesting Filter Set",
          ["rooftop", "tank", "drain", "water", "utility", "exterior"],
          "Rainwater filter: 100L drum filter housing on stand + inlet from roof drain + "
          "outlet to the tank. Ref: Jaipur's rainwater-harvesting mandate for new builds.")
    mat = r.mat(m_plastic("samples/plastic_worn_a", "#3a8a4a", 0.5))
    ms = r.mat(m_steel_galv())
    mb = r.mat(m_brick())
    r.box(0.5, 0.45, 0.5, [0, 0.225, 0], mb)  # brick pedestal
    r.lathe([[0, 0], [0.2, 0.003], [0.21, 0.3], [0.19, 0.55], [0.2, 0.62], [0.0, 0.621]],
            [0, 0.45, 0], mat, seg=10)
    # inlet pipe with elbow from above
    add_pipe_run(r, [[0, 1.1, 0], [0, 0.85, 0]], 0.025, ms, seg=6)
    add_pipe_run(r, [[0, 1.1, 0], [0.4, 1.1, 0.2], [0.4, 1.1, 0.5]], 0.025, ms, seg=6)
    # outlet to tank
    add_pipe_run(r, [[0.15, 0.5, 0.18], [0.15, 0.1, 0.18]], 0.018, ms, seg=5)
    l1 = [{"op": "cyl", "size": [0.2, 0.2, 0.62], "pos": [0, 0.76, 0], "seg": 6, "mat": mat},
          {"op": "box", "size": [0.5, 0.45, 0.5], "pos": [0, 0.225, 0], "mat": mb},
          {"op": "cyl", "size": [0.025, 0.025, 1.0], "pos": [0, 0.55, 0], "seg": 4, "mat": ms}]
    l2 = [{"op": "cyl", "size": [0.21, 0.21, 0.62], "pos": [0, 0.76, 0], "seg": 4, "mat": mat},
          {"op": "box", "size": [0.5, 0.45, 0.5], "pos": [0, 0.225, 0], "mat": mb}]
    r.lod1(l1); r.lod2(l2)
    r.variant("green", ["#3a8a4a"])
    r.variant("blue", ["#3a5f7d"])
    r.variant("black", ["#26282a"])
    return r.finish()


# ---------------------------------------------------------------- buckets etc

def bucket_single() -> R:
    r = R("rooftop.tank.bucket.a", "Plastic Bucket with Steel Mug",
          ["rooftop", "bucket", "water", "household", "micro"],
          "15L plastic balti (Ø0.31 x 0.33m) with the steel mug floating — the rooftop "
          "washing kit.")
    mat = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
    mm = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    add_bucket(r, 0, 0, mat)
    add_mug(r, 0.05, 0.04, 0.06, mm)
    l1 = [{"op": "cyl", "size": [0.15, 0.16, 0.31], "pos": [0, 0.165, 0], "seg": 6, "mat": mat}]
    l2 = [{"op": "cyl", "size": [0.15, 0.16, 0.33], "pos": [0, 0.165, 0], "seg": 4, "mat": mat}]
    r.lod1(l1); r.lod2(l2)
    r.variant("red", ["#c8412c"])
    r.variant("blue", ["#2b57a5"])
    r.variant("green", ["#2e5e3a"])
    r.variant("pink", ["#d97b8f"])
    return r.finish()


def bucket_row() -> R:
    r = R("rooftop.tank.bucket.row", "Bucket Row (3 Colours)",
          ["rooftop", "bucket", "water", "household", "micro"],
          "Three buckets in a row — red/blue/green — the clothes-washing station.")
    m1 = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
    m2 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.55))
    m3 = r.mat(m_plastic("samples/plastic_worn_a", "#2e5e3a", 0.55))
    add_bucket(r, -0.36, 0, m1)
    add_bucket(r, 0, 0.04, m2)
    add_bucket(r, 0.36, 0.02, m3)
    l1 = [{"op": "cyl", "size": [0.15, 0.16, 0.31], "pos": [x, 0.165, z], "seg": 5, "mat": m}
          for x, z, m in ((-0.36, 0, m1), (0, 0.04, m2), (0.36, 0.02, m3))]
    l2 = [{"op": "box", "size": [1.1, 0.33, 0.34], "pos": [0, 0.165, 0.01], "mat": m1}]
    r.lod1(l1); r.lod2(l2)
    r.variant("wash_day", [None, None, None])
    r.variant("all_red", ["#c8412c", "#c8412c", "#c8412c"])
    return r.finish()


def bucket_metal() -> R:
    r = R("rooftop.tank.bucket.metal", "Rusty GI Bucket with Mug",
          ["rooftop", "bucket", "water", "household", "worn", "micro"],
          "Old galvanized-iron bucket, rust freckled, dented rim + mug.")
    mat = r.mat(m_rust())
    mm = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    r.lathe([[0, 0], [0.14, 0.002], [0.15, 0.28], [0.155, 0.3], [0.0, 0.301]], [0, 0, 0], mat, seg=10)
    r.tube([[-0.15, 0.18, 0], [0, 0.42, 0], [0.15, 0.18, 0]], 0.007, mat, seg=3)
    add_mug(r, 0.05, 0.05, 0.05, mm)
    l1 = [{"op": "cyl", "size": [0.15, 0.15, 0.3], "pos": [0, 0.15, 0], "seg": 6, "mat": mat}]
    l2 = [{"op": "cyl", "size": [0.15, 0.15, 0.3], "pos": [0, 0.15, 0], "seg": 4, "mat": mat}]
    r.lod1(l1); r.lod2(l2)
    r.variant("rust", [None])
    r.variant("galv", ["#c8ccd0"])
    return r.finish()


def overflow_set() -> R:
    r = R("rooftop.tank.overflow.set", "Tank Overflow Pipe Set",
          ["rooftop", "tank", "plumbing", "utility", "micro"],
          "Overflow kit: 20mm down-run from tank height with elbow + splash shield + the "
          "green algae stain decal where it hits the floor.")
    ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
    ma = r.mat(m_plastic("rooftop/plastic_tank_algae_a", "#8a9a7a", 0.7))
    add_pipe_run(r, [[0, 1.2, 0], [0, 0.6, 0], [0.1, 0.08, 0.1]], 0.013, ms, seg=6)
    r.cyl(0.05, 0.05, 0.02, [0, 0.64, 0], ms, seg=6)  # collar
    r.plane(0.5, 0.6, [0.15, 0.01, 0.18], ma, rot=[-90, 0, 0])  # stain decal
    l1 = [{"op": "cyl", "size": [0.013, 0.013, 1.2], "pos": [0, 0.6, 0], "seg": 5, "mat": ms}]
    l2 = [{"op": "box", "size": [0.03, 1.2, 0.03], "pos": [0, 0.6, 0], "mat": ms}]
    r.lod1(l1); r.lod2(l2)
    r.variant("pvc_white", ["#d8dcd8"])
    r.variant("grey", ["#8a9094"])
    return r.finish()


def lids_stacked() -> R:
    r = R("rooftop.tank.lids.stacked", "Spare Tank Lids Stack",
          ["rooftop", "tank", "spare", "utility", "micro"],
          "Two spare lids + a broken half lid propped — the graveyard of replaced tanks.")
    mat = r.mat(m_plastic("samples/plastic_worn_a", "#26282a", 0.55))
    r.lathe([[0, 0], [0.2, 0.003], [0.195, 0.05], [0.0, 0.061]], [0, 0.03, 0], mat, seg=8)
    r.lathe([[0, 0], [0.2, 0.003], [0.195, 0.05], [0.0, 0.061]], [0.06, 0.09, 0], mat, seg=8, rot=[0, 8, 0])
    r.lathe([[0, 0], [0.15, 0.003], [0.145, 0.04], [0, 0.05]], [0.22, 0.12, 0.05], mat, seg=8, rot=[0, 0, 70])
    l1 = [{"op": "cyl", "size": [0.2, 0.19, 0.1], "pos": [0, 0.05, 0], "seg": 6, "mat": mat},
          {"op": "cyl", "size": [0.15, 0.14, 0.05], "pos": [0.22, 0.1, 0.05], "rot": [0, 0, 70], "seg": 5, "mat": mat}]
    l2 = [{"op": "cyl", "size": [0.2, 0.19, 0.1], "pos": [0, 0.05, 0], "seg": 4, "mat": mat}]
    r.lod1(l1); r.lod2(l2)
    r.variant("black", ["#26282a"])
    r.variant("green", ["#2e5e3a"])
    r.variant("blue", ["#3a5f7d"])
    return r.finish()


def base_plinth() -> R:
    r = R("rooftop.tank.base.plinth", "Brick Tank Plinth Pad",
          ["rooftop", "tank", "plinth", "utility", "micro"],
          "1.2 x 1.2m brick plinth pad (2 courses) for setting a tank on — level and "
          "above the waterproofing.")
    mb = r.mat(m_brick())
    r.box(1.2, 0.18, 1.2, [0, 0.09, 0], mb, uv={"scale": [4, 1]})
    r.box(1.1, 0.02, 1.1, [0, 0.19, 0], mb, uv={"scale": [4, 1]})
    l1 = [{"op": "box", "size": [1.2, 0.2, 1.2], "pos": [0, 0.1, 0], "mat": mb, "uv": {"scale": [4, 1]}}]
    l2 = [{"op": "box", "size": [1.2, 0.2, 1.2], "pos": [0, 0.1, 0], "mat": mb}]
    r.lod1(l1); r.lod2(l2)
    r.variant("brick", ["#b98868"])
    r.variant("plastered", ["#e9e4d6"])
    return r.finish()


# ---------------------------------------------------------------- pumps

def pump_set() -> R:
    r = R("rooftop.tank.pump.set", "Monoblock Pump Set with Pipe Riser",
          ["rooftop", "pump", "water", "utility", "plumbing", "exterior"],
          "1HP centrifugal monoblock (0.42 x 0.2 x 0.25m) on an anti-vibration pad + "
          "50mm suction from below + riser pipe toward the tank + starter box. Ref: "
          "CRI/Crompton monoblock dimensions.")
    mp = r.mat(m_paint_worn("#2e4a5c", 0.45, 0.8))
    ms = r.mat(m_steel_galv())
    me = r.mat({"color": "#d9c22a", "roughness": 0.5, "metalness": 0.0})  # starter box
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(0.5, 0.06, 0.5, [0, 0.03, 0], mc)  # pad
    r.box(0.42, 0.2, 0.22, [0, 0.17, 0], mp)  # pump body
    r.cyl(0.055, 0.055, 0.14, [0, 0.17, 0.18], mp, seg=8, rot=[0, 90, 0])  # volute
    r.cyl(0.03, 0.03, 0.24, [-0.2, 0.2, 0], ms, seg=6, rot=[0, 90, 0])  # suction
    r.cyl(0.025, 0.025, 0.85, [0.26, 0.6, 0], ms, seg=6, rot=[0, 0, 12])  # riser
    r.box(0.16, 0.2, 0.1, [0.45, 0.6, 0], me)  # starter box
    r.tube([[0.45, 0.6, -0.06], [0.45, 0.6, -0.2]], 0.01, ms, seg=4)  # conduit
    l1 = [
        {"op": "box", "size": [0.42, 0.2, 0.22], "pos": [0, 0.17, 0], "mat": mp},
        {"op": "box", "size": [0.5, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc},
        {"op": "cyl", "size": [0.025, 0.025, 0.85], "pos": [0.26, 0.6, 0], "rot": [0, 0, 12], "seg": 4, "mat": ms},
    ]
    l2 = [
        {"op": "box", "size": [0.42, 0.22, 0.25], "pos": [0, 0.18, 0], "mat": mp},
        {"op": "box", "size": [0.5, 0.06, 0.5], "pos": [0, 0.03, 0], "mat": mc},
    ]
    r.lod1(l1); r.lod2(l2)
    r.variant("navy", ["#2e4a5c"])
    r.variant("grey", ["#8a9094"])
    r.variant("green", ["#2e5e3a"])
    r.variant("red", ["#a03028"])
    return r.finish()


ALL = [vertical_500, vertical_750slim, vertical_1000, vertical_2000,
       vertical_1000_algae, vertical_1000_label, vertical_1000_nozzle,
       vertical_1000_openlid, vertical_1000_cracked, vertical_2000_manhole,
       vertical_500_plinth,
       horizontal_750, horizontal_1000, horizontal_1000_pipes, horizontal_750_algae,
       onstand_3leg_500, onstand_4leg_1000, onstand_tower_1000, onstand_4leg_500,
       onstand_dual_500,
       cluster_1000_double, cluster_500_triple, cluster_mixed,
       loft_slab_a, loft_room, cluster_bench,
       drum_single, drum_pair, rain_filter,
       bucket_single, bucket_row, bucket_metal, overflow_set, lids_stacked,
       base_plinth, pump_set]


def main() -> int:
    n = 0
    for fn in ALL:
        if fn():
            n += 1
    print(f"tank family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
