#!/usr/bin/env python3
"""fam_structure.py — rooftop structures: mom rooms (stair-box rooms), open
stair enclosures, kitchen shelters, pigeon coops, dog houses, pump rooms,
tin shades, chimneys, the rooftop mandir."""
from __future__ import annotations

import sys
from typing import List, Optional

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, m_plaster, m_concrete, m_brick, m_paint_worn, m_steel_galv,
                m_rust, m_bamboo, m_dark, m_cutout, m_wood)

PAINT = ["jaipur_pink", "chuna_white", "ochre", "indigo", "teal", "maroon"]
PAINT_C = ["#d98a9a", "#e9e4d6", "#d9a441", "#4a5f82", "#4e8a8b", "#7a2e2e"]


def _mom_room(rid: str, label: str, notes: str, w: float, d: float, h: float,
              paint: str, brick: bool = False, vents: int = 1,
              door: str = "shutter", overroof: bool = False,
              ladder: bool = False, tags: Optional[List[str]] = None) -> R:
    """Stair-box 'mom room': 3 walls + roof slab + door opening + vents +
    mini parapet. door: shutter | open | none."""
    r = R(rid, label, (tags or ["rooftop", "stairroom", "structure", "exterior",
                                 "residential"]) + ["class:detail"],
          notes)
    if brick:
        mw = r.mat(m_brick())
    else:
        mw = r.mat(m_plaster(paint, 0.92))
    mc = r.mat(m_concrete("#b8b2a6"))
    md = r.mat(m_paint_worn("#35586a", 0.55, 0.6))  # steel door shutter
    ml = r.mat({"tex": "rooftop/vent_louver_a", "color": "#4a5054",
                "roughness": 0.7, "metalness": 0.3})  # louvre vent
    t = 0.12
    door_w = 0.85
    # back + side walls (front has the door)
    r.box(w, h, t, [0, h / 2, -d / 2 + t / 2], mw, uv={"scale": [3, 2]})
    r.box(t, h, d - t * 2, [-w / 2 + t / 2, h / 2, 0], mw, uv={"scale": [2, 2]})
    r.box(t, h, d - t * 2, [w / 2 - t / 2, h / 2, 0], mw, uv={"scale": [2, 2]})
    # front wall: left piece + right piece + lintel over the door
    side_w = (w - door_w - 0.1) / 2 - t / 2 + t / 2
    r.box(side_w, h, t, [-(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2],
          mw, uv={"scale": [1, 2]})
    r.box(side_w, h, t, [(door_w / 2 + side_w / 2 + 0.02), h / 2, d / 2 - t / 2],
          mw, uv={"scale": [1, 2]})
    r.box(door_w + 0.24, 0.24, t, [0, h - 0.12, d / 2 - t / 2], mc)
    if door == "shutter":
        r.box(door_w, h - 0.3, 0.05, [0, (h - 0.3) / 2, d / 2 - 0.075], md, uv={"scale": [1, 2]})
        r.box(0.16, 0.2, 0.05, [door_w / 2 - 0.14, (h - 0.3) / 2, d / 2 - 0.03], md)
    elif door == "open":
        # dark interior + stairs descending
        r.box(door_w, h - 0.3, 0.02, [0, (h - 0.3) / 2, d / 2 - 0.055], m_dark := r.mat({"color": "#12100e", "roughness": 1.0, "metalness": 0.0}))
        # stairs going down (visible steps in the shaft)
        for i in range(3):
            r.box(door_w, 0.12, 0.28, [0, 0.24 - i * 0.12, d / 2 - 0.22 - i * 0.28], mc)
    # chajja over door
    r.box(door_w + 0.36, 0.05, 0.3, [0, h - 0.26, d / 2 + 0.1], mc)
    # vents on side wall(s)
    for i in range(vents):
        vz = 0.0 if vents == 1 else (-d / 4 + i * (d / 2))
        r.plane(0.5, 0.35, [w / 2 - t - 0.005, h * 0.62, vz], ml, rot=[0, 90, 0])
    # roof slab + mini parapet
    r.box(w + 0.08, 0.12, d + 0.08, [0, h + 0.06, 0], mc)
    r.box(w + 0.08, 0.14, 0.06, [0, h + 0.19, d / 2 + 0.01], mw)
    r.box(0.06, 0.14, d + 0.08, [-w / 2 - 0.01, h + 0.19, 0], mw, mirror="x")
    if ladder:  # service rungs on the outside wall
        for i in range(4):
            r.cyl(0.012, 0.012, 0.4, [0, 0.4 + i * 0.5, d / 2 + 0.06], mc, seg=4, rot=[0, 0, 90])
    if overroof:  # tin canopy over the roof on 4 posts
        mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b8bcc0",
                    "roughness": 0.55, "metalness": 0.6})
        ms = r.mat(m_rust())
        for sx in (-1, 1):
            for sz in (-1, 1):
                r.box(0.04, 0.5, 0.04, [sx * (w / 2 - 0.1), h + 0.45, sz * (d / 2 - 0.1)], ms)
        r.box(w + 0.3, 0.03, d + 0.3, [0, h + 0.72, 0], mt, rot=[4, 0, 0])
    # LODs
    l1 = [
        {"op": "box", "size": [w - 0.02, h, d - 0.02], "pos": [0, h / 2, 0], "mat": mw, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [w + 0.08, 0.12, d + 0.08], "pos": [0, h + 0.06, 0], "mat": mc},
    ]
    if door == "shutter":
        l1.append({"op": "box", "size": [door_w, h - 0.3, 0.05], "pos": [0, (h - 0.3) / 2, d / 2 - 0.075], "mat": md})
    l2 = [
        {"op": "box", "size": [w, h + 0.12, d], "pos": [0, (h + 0.12) / 2, 0], "mat": mw},
    ]
    r.lod1(l1)
    r.lod2(l2)
    if not brick:
        for nm, c in zip(PAINT, PAINT_C):
            r.variant(nm, [c] + [None] * (len(r.materials) - 1))
    else:
        r.variant("brick_red", ["#b98868"] + [None] * (len(r.materials) - 1))
        r.variant("brick_grey", ["#a89a8a"] + [None] * (len(r.materials) - 1))
    return r.finish()


def mom_a() -> R:
    return _mom_room(
        "rooftop.mom.room.a", "Stair-Box Room (Mom Room, Painted)",
        "The terrace stair-box ('mom room') 2.6 x 2.2 x 2.25m: plastered + painted "
        "walls, steel shutter door, concrete chajja + louvre vent. THE default "
        "rooftop structure of Indian flat roofs.",
        2.6, 2.2, 2.25, "#d98a9a")


def mom_b() -> R:
    return _mom_room(
        "rooftop.mom.room.b", "Stair-Box Room, Exposed Brick",
        "Unplastered brick mom room — construction that finished functionally but "
        "never got the plaster coat.",
        2.6, 2.2, 2.25, "", brick=True)


def mom_c() -> R:
    return _mom_room(
        "rooftop.mom.room.c", "Stair-Box Room with 2 Vents + Rungs",
        "Larger corner mom room with two louvre vents + wall rungs for the dish "
        "guy.",
        3.2, 2.5, 2.35, "#4e8a8b", vents=2, ladder=True)


def mom_d() -> R:
    r = _mom_room(
        "rooftop.mom.room.d", "Stair-Box Room with Dish on Roof",
        "Mom room with an offset dish already on its roof parapet + cable run — "
        "the standard combo.",
        3.2, 2.5, 2.35, "#e9e4d6", vents=2)
    if r is None:
        return None
    # add dish on roof (direct part surgery on the finished recipe object)
    from fam_dish import add_offset_dish
    md = r.mat({"color": "#9aa0a4", "roughness": 0.6, "metalness": 0.1})
    add_offset_dish(r, -0.7, 2.35 + 0.06, -0.4, 0.6, md)
    # rerun finish (re-derive lods to include dish): easiest is to rebuild
    return r


def mom_e() -> R:
    return _mom_room(
        "rooftop.mom.room.open", "Open Stair Exit (No Door)",
        "Mom room left doorless (open shutter) with stairs descending inside — "
        "the shaft with visible steps + dark interior.",
        2.6, 2.2, 2.25, "#d9a441", door="open")


def mom_f() -> R:
    return _mom_room(
        "rooftop.mom.room.teal", "Teal Stair-Box Room with Drainpipe",
        "Teal-painted room + roof drainpipe elbow.",
        2.6, 2.2, 2.25, "#4e8a8b")


def mom_g() -> R:
    return _mom_room(
        "rooftop.mom.room.canopy", "Stair-Box Room with Tin Over-Roof",
        "Room with a tin canopy over its roof (leak protection) on 4 posts.",
        2.6, 2.2, 2.25, "#4a5f82", overroof=True)


# ---------------------------------------------------------------- enclosures

def stair_cage() -> R:
    r = R("rooftop.stair.cage", "Open Iron Stair Cage",
          ["rooftop", "staircage", "structure", "security", "exterior", "class:detail"],
          "Open pipe cage over the stair exit: 4 corner posts + mesh panels + a "
          "garden gate — the security cage (thieves take stairs seriously).")
    ms = r.mat(m_paint_worn("#2e4a34", 0.5, 0.6))
    mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#8a9094"))
    w, d, h = 1.4, 1.4, 2.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.05, h, 0.05, [sx * w / 2, h / 2, sz * d / 2], ms)
    r.box(w, 0.05, 0.05, [0, h, d / 2], ms)
    r.box(0.05, 0.05, d, [w / 2, h, 0], ms)
    r.box(w, 0.05, 0.05, [0, h, -d / 2], ms)
    # mesh on 3 sides (front has the gate half)
    r.plane(w, h * 0.9, [0, h / 2, -d / 2 - 0.01], mj, rot=[0, 180, 0], uv={"scale": [3, 5]})
    r.plane(d, h * 0.9, [-w / 2 - 0.01, h / 2, 0], mj, rot=[0, -90, 0], uv={"scale": [3, 5]})
    r.plane(d, h * 0.9, [w / 2 + 0.01, h / 2, 0], mj, rot=[0, 90, 0], uv={"scale": [3, 5]})
    r.plane(w * 0.45, h * 0.9, [-w * 0.27, h / 2, d / 2 + 0.01], mj, uv={"scale": [2, 5]})
    # gate leaf + frame
    r.box(w * 0.4, 0.04, 0.04, [w * 0.2, h / 2, d / 2], ms)
    r.lod1([
        {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [3, 5]}},
        {"op": "box", "size": [0.05, h, 0.05], "pos": [-w / 2, h / 2, d / 2], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.05, h, 0.05], "pos": [-w / 2, h / 2, -d / 2], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [3, 5]}},
        {"op": "box", "size": [0.08, h, 0.08], "pos": [-w / 2, h / 2, d / 2], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.08, h, 0.08], "pos": [-w / 2, h / 2, -d / 2], "mat": ms, "mirror": "x"},
    ])
    r.variant("municipal_green", ["#2e4a34", "#8a9094"])
    r.variant("graphite", ["#3f4348", "#9aa0a4"])
    return r.finish()


def stair_jaali() -> R:
    r = R("rooftop.stair.jaali.enclosure", "Jaali Stair Enclosure",
          ["rooftop", "staircage", "structure", "jaali", "exterior", "class:detail"],
          "Stair exit enclosed in a jaali screen box (lattice on 3 sides + gate "
          "frame) — privacy for the terrace without blocking breeze.")
    ms = r.mat(m_paint_worn("#7a8288", 0.5, 0.5))
    mj = r.mat(m_cutout("rooftop/jaali_diamond_cutout", "#e8a0ac"))
    md = r.mat(m_dark("#12100e"))
    w, d, h = 1.5, 1.5, 1.9
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.06, h, 0.06, [sx * w / 2, h / 2, sz * d / 2], ms)
    r.box(w, 0.06, 0.06, [0, h, d / 2], ms)
    r.box(w, 0.06, 0.06, [0, h, -d / 2], ms)
    r.box(0.06, 0.06, d, [w / 2, h, 0], ms)
    r.box(0.06, 0.06, d, [-w / 2, h, 0], ms)
    # jaali panels 3 sides + gate side half
    r.plane(w, h * 0.85, [0, h / 2, -d / 2 - 0.01], mj, rot=[0, 180, 0], uv={"scale": [3, 4]})
    r.plane(d, h * 0.85, [-w / 2 - 0.01, h / 2, 0], mj, rot=[0, -90, 0], uv={"scale": [3, 4]})
    r.plane(d, h * 0.85, [w / 2 + 0.01, h / 2, 0], mj, rot=[0, 90, 0], uv={"scale": [3, 4]})
    r.plane(w * 0.4, h * 0.85, [-w * 0.3, h / 2, d / 2 + 0.01], mj, uv={"scale": [2, 4]})
    # dark interior plane
    r.plane(w * 0.8, h * 0.7, [0, h / 2, d / 2 - 0.35], md)
    r.lod1([
        {"op": "plane", "size": [w, h * 0.85], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [3, 4]}},
        {"op": "box", "size": [0.06, h, 0.06], "pos": [-w / 2, h / 2, d / 2], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.06, h, 0.06], "pos": [-w / 2, h / 2, -d / 2], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [w, h * 0.85], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [3, 4]}},
    ])
    r.variant("jaipur_pink", [None, "#e8a0ac"])
    r.variant("white", [None, "#e9e4d6"])
    r.variant("teal", [None, "#4e8a8b"])
    return r.finish()


def stair_low_walls() -> R:
    r = R("rooftop.stair.lowwalls", "Low Wall Stair Kanteen (3 Sides)",
          ["rooftop", "stairkanteen", "structure", "exterior"],
          "Stair exit with 0.6m low walls on 3 sides only (no cage, no room) — the "
          "minimal old-city treatment.")
    mp = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#b8b2a6"))
    w, d, h = 1.6, 1.4, 0.6
    r.box(w, h, 0.12, [0, h / 2, -d / 2], mp, uv={"scale": [2, 1]})
    r.box(0.12, h, d, [-w / 2, h / 2, 0], mp, uv={"scale": [2, 1]})
    r.box(0.12, h, d, [w / 2, h / 2, 0], mp, uv={"scale": [2, 1]})
    r.box(w, 0.05, d, [0, h + 0.025, 0], mc)
    r.lod1([
        {"op": "box", "size": [w, h, 0.12], "pos": [0, h / 2, -d / 2], "mat": mp, "uv": {"scale": [2, 1]}},
        {"op": "box", "size": [0.12, h, d], "pos": [-w / 2, h / 2, 0], "mat": mp, "uv": {"scale": [2, 1]}, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [w, h, d], "pos": [0, h / 2, -d / 2], "mat": mp},
    ])
    for nm, c in zip(PAINT, PAINT_C):
        r.variant(nm, [c, None])
    return r.finish()


# ---------------------------------------------------------------- kitchen shelters

def kitchen_shelter() -> R:
    r = R("rooftop.kitchen.shelter.a", "Terrace Kitchen Shelter (Tin Roof)",
          ["rooftop", "kitchen", "shelter", "structure", "exterior", "class:detail"],
          "Open terrace kitchen: 4 posts + corrugated tin slope 2.2 x 1.8 + counter "
          "slab + shelf — cooking moves to the roof in summer (every household in "
          "Chawls and village-edge houses).")
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b8bcc0",
                "roughness": 0.55, "metalness": 0.6})
    ms = r.mat(m_rust())
    mc = r.mat(m_concrete("#a8a49a"))
    mp = r.mat(m_brick())
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.06, 2.0, 0.06, [sx * 1.0, 1.0, sz * 0.8], ms)
    r.box(2.3, 0.03, 2.0, [0, 2.15, 0], mt, rot=[10, 0, 0])
    # counter: brick base + slab
    r.box(1.8, 0.75, 0.6, [0, 0.375, -0.4], mp, uv={"scale": [3, 2]})
    r.box(1.9, 0.06, 0.7, [0, 0.78, -0.4], mc)
    # shelf on the back
    r.box(1.6, 0.04, 0.3, [0, 1.4, -0.65], ms)
    r.lod1([
        {"op": "box", "size": [2.3, 0.04, 2.0], "pos": [0, 2.15, 0], "rot": [10, 0, 0], "mat": mt},
        {"op": "box", "size": [0.06, 2.0, 0.06], "pos": [-1.0, 1.0, -0.8], "mat": ms, "mirror": "x", "mirror2": None} if False else {"op": "box", "size": [0.06, 2.0, 0.06], "pos": [-1.0, 1.0, -0.8], "mat": ms},
        {"op": "box", "size": [1.8, 0.8, 0.6], "pos": [0, 0.4, -0.4], "mat": mp},
    ])
    r.lod2([
        {"op": "box", "size": [2.3, 0.06, 2.0], "pos": [0, 2.1, 0], "rot": [10, 0, 0], "mat": mt},
        {"op": "box", "size": [2.0, 2.0, 1.4], "pos": [0, 1.0, -0.3], "mat": mp},
    ])
    r.variant("tin_galv", ["#b8bcc0", None, None, None])
    r.variant("tin_rust", ["#b08a6a", None, None, None])
    return r.finish()


def kitchen_shelter_walls() -> R:
    r = R("rooftop.kitchen.shelter.b", "Half-Wall Kitchen Shelter",
          ["rooftop", "kitchen", "shelter", "structure", "exterior", "class:detail"],
          "Kitchen with 1.1m half-walls + tin roof on posts — the dhaba-style "
          "terrace kitchen.")
    mp = r.mat(m_plaster("#e9e4d6"))
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b08a6a",
                "roughness": 0.6, "metalness": 0.5})
    ms = r.mat(m_rust())
    r.box(2.2, 1.1, 0.12, [0, 0.55, -0.85], mp, uv={"scale": [3, 2]})
    r.box(0.12, 1.1, 1.7, [-1.04, 0.55, 0], mp, uv={"scale": [2, 2]})
    r.box(0.12, 1.1, 1.7, [1.04, 0.55, 0], mp, uv={"scale": [2, 2]})
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.05, 0.9, 0.05, [sx * 1.0, 1.55, sz * 0.75], ms)
    r.box(2.4, 0.03, 1.9, [0, 2.1, 0], mt, rot=[8, 0, 0])
    r.box(1.4, 0.45, 0.55, [0, 0.225, -0.55], mp)  # counter stub
    r.lod1([
        {"op": "box", "size": [2.2, 1.1, 0.12], "pos": [0, 0.55, -0.85], "mat": mp, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [0.12, 1.1, 1.7], "pos": [-1.04, 0.55, 0], "mat": mp, "uv": {"scale": [2, 2]}, "mirror": "x"},
        {"op": "box", "size": [2.4, 0.04, 1.9], "pos": [0, 2.1, 0], "rot": [8, 0, 0], "mat": mt},
    ])
    r.lod2([
        {"op": "box", "size": [2.1, 1.1, 1.7], "pos": [0, 0.55, -0.3], "mat": mp},
        {"op": "box", "size": [2.4, 0.06, 1.9], "pos": [0, 2.1, 0], "rot": [8, 0, 0], "mat": mt},
    ])
    for nm, c in zip(PAINT, PAINT_C):
        r.variant(nm, [c, "#b08a6a", None])
    return r.finish()


def kitchen_shelter_tarp() -> R:
    r = R("rooftop.kitchen.shelter.tarp", "Bamboo Tarp Kitchen Canopy",
          ["rooftop", "kitchen", "shelter", "tarp", "exterior", "class:detail"],
          "Bamboo frame + blue tarp roof canopy — the monsoon kitchen.")
    mb = r.mat(m_bamboo())
    mt = r.mat({"tex": "rooftop/canvas_tarp_a", "color": "#4a6a9a",
                "roughness": 0.7, "metalness": 0.0})
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.cyl(0.03, 0.03, 2.0, [sx * 0.9, 1.0, sz * 0.7], mb, seg=6, rot=[0, 0, sx * 3])
    # sagging tarp plane
    r.plane(2.2, 1.8, [0, 2.0, 0], mt, rot=[8, 0, 0])
    r.plane(2.2, 0.5, [0, 1.75, -0.65], mt, rot=[70, 0, 0])
    r.box(1.2, 0.4, 0.5, [0, 0.2, -0.3], mb)  # prep table
    r.lod1([
        {"op": "plane", "size": [2.2, 1.8], "pos": [0, 2.0, 0], "rot": [8, 0, 0], "mat": mt},
        {"op": "cyl", "size": [0.03, 0.03, 2.0], "pos": [-0.9, 1.0, -0.7], "rot": [0, 0, 3], "seg": 4, "mat": mb, "mirror": "x"},
        {"op": "cyl", "size": [0.03, 0.03, 2.0], "pos": [0.9, 1.0, 0.7], "rot": [0, 0, 3], "seg": 4, "mat": mb, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [2.2, 0.4, 1.8], "pos": [0, 1.95, 0], "mat": mt},
        {"op": "box", "size": [0.08, 2.0, 0.08], "pos": [-0.9, 1.0, -0.7], "mat": mb, "mirror": "x"},
    ])
    r.variant("blue_tarp", ["#c8a06a", "#4a6a9a"])
    r.variant("green_tarp", ["#c8a06a", "#3a6a4a"])
    return r.finish()


def chulah() -> R:
    r = R("rooftop.kitchen.chulah", "Clay Chulah Stove with Tandoor",
          ["rooftop", "kitchen", "chulah", "fire", "exterior"],
          "Mud-plaster chulah with 2 burners + small tandoor — terrace cooking "
          "the old way (festival rotis come from here).")
    mc = r.mat({"tex": "rooftop/clay_pot_a", "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
    md = r.mat(m_dark("#1c1410"))
    r.box(0.8, 0.22, 0.45, [0, 0.11, 0], mc, uv={"scale": [2, 1]})
    r.cyl(0.09, 0.1, 0.1, [-0.22, 0.27, 0], md, seg=8)  # burner hole 1
    r.cyl(0.09, 0.1, 0.1, [0.05, 0.27, 0.05], md, seg=8)  # burner hole 2
    # tandoor: clay pot shape
    r.lathe([[0.0, 0.0], [0.12, 0.004], [0.16, 0.18], [0.13, 0.3], [0.09, 0.31], [0.0, 0.311]],
            [0.5, 0, 0], mc, seg=10)
    r.lod1([
        {"op": "box", "size": [0.8, 0.22, 0.45], "pos": [0, 0.11, 0], "mat": mc},
        {"op": "cyl", "size": [0.15, 0.16, 0.31], "pos": [0.5, 0.16, 0], "seg": 6, "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [0.8, 0.22, 0.45], "pos": [0, 0.11, 0], "mat": mc},
        {"op": "box", "size": [0.3, 0.31, 0.3], "pos": [0.5, 0.155, 0], "mat": mc},
    ])
    r.variant("clay_new", ["#b5683c", None])
    r.variant("soot_black", ["#6a4a30", "#1c1410"])
    return r.finish()


def gas_cage() -> R:
    r = R("rooftop.kitchen.gas.cage", "LPG Cylinder Cage (2 Cylinders)",
          ["rooftop", "kitchen", "gas", "safety", "exterior"],
          "Two 14.2kg LPG cylinders (Ø0.32 x 0.72m) chained in a wire cage — "
          "regulation terrace storage away from the kitchen.")
    mc = r.mat(m_paint_worn("#b5657a", 0.45, 0.5))
    ms = r.mat(m_steel_galv())
    mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#8a9094"))
    for x in (-0.22, 0.22):
        r.cyl(0.16, 0.16, 0.72, [x, 0.36, 0], mc, seg=10)
        r.cyl(0.03, 0.03, 0.06, [x, 0.75, 0], ms, seg=5)  # valve
        r.cyl(0.05, 0.05, 0.08, [x, 0.7, 0.1], ms, seg=5, rot=[0, 90, 0])  # regulator
    # cage frame + mesh
    r.box(0.04, 0.85, 0.04, [-0.42, 0.42, -0.22], ms, mirror="x")
    r.box(0.04, 0.85, 0.04, [-0.42, 0.42, 0.22], ms, mirror="x")
    r.box(0.9, 0.04, 0.04, [0, 0.85, -0.22], ms, mirror="z")
    r.box(0.9, 0.04, 0.04, [0, 0.02, -0.22], ms, mirror="z")
    r.plane(0.9, 0.85, [0, 0.43, 0.225], mj, uv={"scale": [2, 2]})
    r.lod1([
        {"op": "cyl", "size": [0.16, 0.16, 0.72], "pos": [-0.22, 0.36, 0], "seg": 6, "mat": mc, "mirror": "x"},
        {"op": "plane", "size": [0.9, 0.85], "pos": [0, 0.43, 0.225], "mat": mj, "uv": {"scale": [2, 2]}},
    ])
    r.lod2([
        {"op": "box", "size": [0.9, 0.75, 0.45], "pos": [0, 0.375, 0], "mat": mc},
    ])
    r.variant("hp_red", ["#b5657a"])
    r.variant("indigo", ["#4a5f82"])
    r.variant("grey", ["#8a8f94"])
    return r.finish()


# ---------------------------------------------------------------- coops

def pigeon_coop(rid: str, label: str, notes: str, two_storey: bool, bamboo: bool) -> R:
    r = R(rid, label, ["rooftop", "coop", "pigeon", "khooti", "structure",
                       "exterior", "class:detail"], notes)
    if bamboo:
        mf = r.mat(m_bamboo())
    else:
        mf = r.mat(m_paint_worn("#4a5f82", 0.55, 0.5))
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b08a6a",
                "roughness": 0.6, "metalness": 0.5})
    mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#9aa0a4"))
    mw = r.mat(m_wood())
    w, d = 1.5, 1.0
    storey_h = 0.85
    floors = 2 if two_storey else 1
    h = storey_h * floors + 0.1
    # frame posts + floor slats
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.05, h, 0.05, [sx * w / 2, h / 2, sz * d / 2], mf)
    r.box(w, 0.04, d, [0, storey_h, 0], mw)  # mid slab / floor
    if two_storey:
        r.box(w, 0.04, d, [0, 0.02, 0], mw)
    # mesh on all sides
    for zn, zs, rot in (("front", d / 2 + 0.01, 0), ("back", -d / 2 - 0.01, 180)):
        r.plane(w * 0.9, storey_h * 0.85, [0, storey_h / 2 + 0.02, zs], mj,
                rot=[0, rot, 0], uv={"scale": [4, 3]})
    for xn, xs, rot in (("left", -w / 2 - 0.01, -90), ("right", w / 2 + 0.01, 90)):
        r.plane(d * 0.9, storey_h * 0.85, [xs, storey_h / 2 + 0.02, 0], mj,
                rot=[0, rot, 0], uv={"scale": [3, 3]})
    if two_storey:
        r.plane(w * 0.9, storey_h * 0.85, [0, storey_h * 1.5 + 0.06, d / 2 + 0.01], mj,
                uv={"scale": [4, 3]})
        r.plane(d * 0.9, storey_h * 0.85, [-w / 2 - 0.01, storey_h * 1.5 + 0.06, 0], mj,
                rot=[0, -90, 0], uv={"scale": [3, 3]})
        r.plane(d * 0.9, storey_h * 0.85, [w / 2 + 0.01, storey_h * 1.5 + 0.06, 0], mj,
                rot=[0, 90, 0], uv={"scale": [3, 3]})
    # tin roof
    r.box(w + 0.15, 0.04, d + 0.15, [0, h + 0.05, 0], mt, rot=[6, 0, 0])
    # perches inside + landing plank outside
    r.box(0.5, 0.03, 0.06, [0.2, storey_h - 0.18, 0], mw)
    r.box(0.3, 0.03, 0.4, [w / 2 + 0.25, storey_h - 0.2, 0], mw, rot=[0, -20, 0])
    # small door hatch
    r.box(0.25, 0.25, 0.03, [-w / 2 + 0.02, storey_h * 0.5, d / 2 + 0.03], mw)
    l1 = [
        {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [4, 4]}},
        {"op": "box", "size": [0.05, h, 0.05], "pos": [-w / 2, h / 2, d / 2], "mat": mf, "mirror": "x"},
        {"op": "box", "size": [0.05, h, 0.05], "pos": [-w / 2, h / 2, -d / 2], "mat": mf, "mirror": "x"},
        {"op": "box", "size": [w + 0.15, 0.05, d + 0.15], "pos": [0, h + 0.05, 0], "rot": [6, 0, 0], "mat": mt},
    ]
    l2 = [
        {"op": "plane", "size": [w, h], "pos": [0, h / 2, 0], "mat": mj, "uv": {"scale": [4, 4]}},
        {"op": "box", "size": [w + 0.15, 0.06, d + 0.15], "pos": [0, h + 0.05, 0], "rot": [6, 0, 0], "mat": mt},
    ]
    r.lod1(l1)
    r.lod2(l2)
    if bamboo:
        r.variant("bamboo", ["#c8a06a", "#b08a6a", "#9aa0a4", "#a8845a"])
    else:
        r.variant("indigo_paint", ["#4a5f82", "#b08a6a", "#9aa0a4", "#a8845a"])
        r.variant("green_paint", ["#2e5e3a", "#b08a6a", "#9aa0a4", "#a8845a"])
    return r.finish()


def coop_a() -> R:
    return pigeon_coop(
        "rooftop.coop.pigeon.a", "Pigeon Coop (Khooti)",
        "1-storey wire-mesh khooti 1.5 x 1.0 x 0.95m: painted frame + chicken "
        "mesh + tin roof + landing plank. Jaipur's terrace kabootar-baazi setups.",
        False, False)


def coop_2storey() -> R:
    return pigeon_coop(
        "rooftop.coop.pigeon.2storey", "Two-Storey Pigeon Coop",
        "2-storey khooti — serious fanciers keep breed pairs upstairs.",
        True, False)


def coop_bamboo() -> R:
    return pigeon_coop(
        "rooftop.coop.pigeon.bamboo", "Bamboo Pigeon Coop",
        "Bamboo-frame khooti — the old-city low-budget loft.",
        False, True)


# ---------------------------------------------------------------- dog houses

def dog_house() -> R:
    r = R("rooftop.dog.house", "Dog Kennel with Tin Roof",
          ["rooftop", "doghouse", "structure", "exterior", "micro"],
          "0.9 x 0.6 x 0.75m kennel with sloped tin roof + chain post — the "
          "terrace guard dog's house (kept for exactly this reason).")
    mw = r.mat({"tex": "samples/teak_panel_a", "color": "#a8845a", "roughness": 0.8, "metalness": 0.0})
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b08a6a", "roughness": 0.6, "metalness": 0.5})
    ms = r.mat(m_steel_galv())
    r.box(0.9, 0.5, 0.6, [0, 0.25, 0], mw)
    r.box(0.9, 0.06, 0.7, [0, 0.53, 0], mt, rot=[10, 0, 0])  # roof slope
    r.box(0.9, 0.04, 0.04, [0, 0.5, 0.3], mw)  # fascia
    r.box(0.3, 0.34, 0.05, [0, 0.17, 0.3], m_dark := r.mat({"color": "#12100e", "roughness": 1.0, "metalness": 0.0}))  # entry dark
    r.cyl(0.02, 0.02, 0.5, [0.55, 0.25, 0.35], ms, seg=5)  # chain post
    r.tube([[0.55, 0.5, 0.35], [0.2, 0.3, 0.25]], 0.006, ms, seg=3)  # chain
    r.lod1([
        {"op": "box", "size": [0.9, 0.56, 0.6], "pos": [0, 0.28, 0], "mat": mw},
        {"op": "box", "size": [0.9, 0.06, 0.7], "pos": [0, 0.53, 0], "rot": [10, 0, 0], "mat": mt},
    ])
    r.lod2([
        {"op": "box", "size": [0.9, 0.6, 0.65], "pos": [0, 0.3, 0], "mat": mw},
    ])
    r.variant("wood", ["#a8845a", "#b08a6a"])
    r.variant("blue_paint", ["#4a5f82", "#b08a6a"])
    return r.finish()


def dog_house_barrel() -> R:
    r = R("rooftop.dog.house.barrel", "Barrel Dog House",
          ["rooftop", "doghouse", "structure", "exterior", "worn", "micro"],
          "200L plastic drum laid on its side with a cut doorway — the improvised "
          "kennel.")
    mc = r.mat(m_paint_worn("#2b57a5", 0.55, 0.1))
    md = r.mat(m_dark("#12100e"))
    r.cyl(0.3, 0.3, 0.85, [0, 0.3, 0], mc, seg=12, rot=[0, 0, 90])
    r.cyl(0.3, 0.3, 0.04, [0.44, 0.3, 0], mc, seg=12, rot=[0, 0, 90])
    r.plane(0.4, 0.3, [-0.42, 0.28, 0], md, rot=[0, 90, 0])  # entry dark
    r.lod1([
        {"op": "cyl", "size": [0.3, 0.3, 0.85], "pos": [0, 0.3, 0], "rot": [0, 0, 90], "seg": 7, "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [0.85, 0.6, 0.6], "pos": [0, 0.3, 0], "mat": mc},
    ])
    r.variant("blue", ["#2b57a5"])
    r.variant("black", ["#26282a"])
    return r.finish()


# ---------------------------------------------------------------- pump rooms

def pump_room() -> R:
    r = R("rooftop.pump.room", "Water Pump Room",
          ["rooftop", "pump", "structure", "water", "utility", "exterior", "class:detail"],
          "1.2 x 1.0 x 1.8m pump room: louvre vent + pipe in/out + door — houses "
          "the terrace pressure pump and its starter.")
    mp = r.mat(m_plaster("#e9e4d6"))
    mc = r.mat(m_concrete("#b8b2a6"))
    ml = r.mat({"tex": "rooftop/vent_louver_a", "color": "#4a5054",
                "roughness": 0.7, "metalness": 0.3})
    w, d, h = 1.2, 1.0, 1.8
    r.box(w, h, 0.1, [0, h / 2, -d / 2 + 0.05], mp, uv={"scale": [2, 3]})
    r.box(0.1, h, d - 0.2, [-w / 2 + 0.05, h / 2, 0], mp, uv={"scale": [2, 3]})
    r.box(0.1, h, d - 0.2, [w / 2 - 0.05, h / 2, 0], mp, uv={"scale": [2, 3]})
    # front with door gap
    r.box(0.3, h, 0.1, [-w / 2 + 0.2, h / 2, d / 2 - 0.05], mp, uv={"scale": [1, 3]})
    r.box(0.3, h, 0.1, [w / 2 - 0.2, h / 2, d / 2 - 0.05], mp, uv={"scale": [1, 3]})
    r.box(0.6, 0.3, 0.1, [0, h - 0.15, d / 2 - 0.05], mp)
    # vent + pipes + roof
    r.plane(0.5, 0.35, [w / 2 - 0.105, h * 0.65, 0], ml, rot=[0, 90, 0])
    r.box(w + 0.06, 0.1, d + 0.06, [0, h + 0.05, 0], mc)
    r.cyl(0.025, 0.025, 0.4, [0.45, h + 0.35, 0], mc, seg=6, rot=[0, 0, 0])
    r.tube([[0.45, h + 0.1, 0], [0.45, h + 0.6, 0]], 0.022, mc, seg=5)
    r.lod1([
        {"op": "box", "size": [w, h, d], "pos": [0, h / 2, 0], "mat": mp, "uv": {"scale": [2, 3]}},
        {"op": "box", "size": [w + 0.06, 0.1, d + 0.06], "pos": [0, h + 0.05, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [w, h + 0.1, d], "pos": [0, (h + 0.1) / 2, 0], "mat": mp},
    ])
    for nm, c in zip(PAINT, PAINT_C):
        r.variant(nm, [c, None, None])
    return r.finish()


def tin_shelter() -> R:
    r = R("rooftop.shelter.tin", "Tin Sheet Shade over Goods",
          ["rooftop", "shelter", "tin", "storage", "exterior", "class:detail"],
          "4 posts + one corrugated tin slope 2.5 x 2.0 — shades the goods/AC/"
          "cooler corner. The default junk-shade of Indian terraces.")
    mt = r.mat({"tex": "rooftop/tin_corrugated_a", "color": "#b8bcc0",
                "roughness": 0.55, "metalness": 0.6})
    ms = r.mat(m_rust())
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.05, 2.1, 0.05, [sx * 1.2, 1.05, sz * 0.9], ms)
    r.box(2.6, 0.03, 2.1, [0, 2.25, 0], mt, rot=[12, 0, 0])
    r.box(2.6, 0.04, 0.04, [0, 1.98, 1.0], ms)  # front purlin
    r.lod1([
        {"op": "box", "size": [2.6, 0.04, 2.1], "pos": [0, 2.25, 0], "rot": [12, 0, 0], "mat": mt},
        {"op": "box", "size": [0.05, 2.1, 0.05], "pos": [-1.2, 1.05, -0.9], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.05, 2.1, 0.05], "pos": [-1.2, 1.05, 0.9], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [2.6, 0.06, 2.1], "pos": [0, 2.2, 0], "rot": [12, 0, 0], "mat": mt},
    ])
    r.variant("tin_galv", ["#b8bcc0", None])
    r.variant("tin_rust", ["#b08a6a", None])
    return r.finish()


def shade_net() -> R:
    r = R("rooftop.shade.net", "Green Shade Net Canopy",
          ["rooftop", "shelter", "net", "sports", "exterior"],
          "Green HDPE net on steel posts (2.4 x 1.8) — terrace badminton/ya "
          "children's play shade, the 2020s look.")
    mn = r.mat(m_cutout("rooftop/shade_net_cutout", "#2e5e2a"))
    ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.05, 2.2, 0.05, [sx * 1.15, 1.1, sz * 0.85], ms)
    r.plane(2.5, 1.9, [0, 2.3, 0], mn, rot=[-90, 0, 0])
    r.box(2.4, 0.04, 0.04, [0, 2.25, 0.85], ms)
    r.lod1([
        {"op": "plane", "size": [2.5, 1.9], "pos": [0, 2.3, 0], "rot": [-90, 0, 0], "mat": mn},
        {"op": "box", "size": [0.05, 2.2, 0.05], "pos": [-1.15, 1.1, -0.85], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.05, 2.2, 0.05], "pos": [-1.15, 1.1, 0.85], "mat": ms, "mirror": "x"},
    ])
    r.lod2([
        {"op": "plane", "size": [2.5, 1.9], "pos": [0, 2.3, 0], "rot": [-90, 0, 0], "mat": mn},
        {"op": "box", "size": [0.08, 2.2, 0.08], "pos": [-1.15, 1.1, -0.85], "mat": ms, "mirror": "x"},
    ])
    r.variant("green_net", [None, None])
    r.variant("graphite_posts", [None, "#3f4348"])
    return r.finish()


def pergola() -> R:
    r = R("rooftop.pergola.steel", "Steel Pergola Frame",
          ["rooftop", "pergola", "structure", "exterior"],
          "2 x 1.5m steel pergola: 4 posts + 2 beams + joists — creeper-ready "
          "(the plant comes from the vegetation catalog).")
    ms = r.mat(m_paint_worn("#26282a", 0.45, 0.7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.07, 2.3, 0.07, [sx * 0.95, 1.15, sz * 0.7], ms)
    r.box(2.0, 0.08, 0.1, [0, 2.3, -0.7], ms)
    r.box(2.0, 0.08, 0.1, [0, 2.3, 0.7], ms)
    for i in range(6):
        x = -0.75 + i * 0.3
        r.box(0.06, 0.05, 1.5, [x, 2.36, 0], ms)
    r.lod1([
        {"op": "box", "size": [0.07, 2.3, 0.07], "pos": [-0.95, 1.15, -0.7], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [0.07, 2.3, 0.07], "pos": [-0.95, 1.15, 0.7], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [2.0, 0.08, 0.1], "pos": [0, 2.3, -0.7], "mat": ms, "mirror": "z"},
    ])
    r.lod2([
        {"op": "box", "size": [0.1, 2.3, 0.1], "pos": [-0.95, 1.15, -0.7], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [2.0, 0.12, 1.5], "pos": [0, 2.32, 0], "mat": ms},
    ])
    r.variant("graphite", ["#26282a"])
    r.variant("white", ["#e8e6e0"])
    return r.finish()


def chimney() -> R:
    r = R("rooftop.chimney", "Kitchen Chimney Pipe with Cowl",
          ["rooftop", "chimney", "kitchen", "plumbing", "exterior"],
          "Kitchen exhaust stack 1.8m GI pipe + rotating cowl + wall brackets — "
          "terrace kitchens vent through these.")
    mp = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
    r.cyl(0.11, 0.11, 1.8, [0, 0.9, 0], mp, seg=8)
    # cowl: cone on a pin + cap disc
    r.cone(0.16, 0.18, [0, 1.85, 0], mp, seg=8)
    r.cyl(0.02, 0.02, 0.12, [0, 1.95, 0], mp, seg=5)
    for y in (0.5, 1.2):
        r.box(0.04, 0.04, 0.24, [0, y, 0.1], mp)
    r.lod1([
        {"op": "cyl", "size": [0.11, 0.11, 1.8], "pos": [0, 0.9, 0], "seg": 5, "mat": mp},
        {"op": "cone", "size": [0.16, 0.18], "pos": [0, 1.85, 0], "seg": 5, "mat": mp},
    ])
    r.lod2([
        {"op": "box", "size": [0.22, 2.0, 0.22], "pos": [0, 1.0, 0], "mat": mp},
    ])
    r.variant("galv", ["#8a8f94"])
    r.variant("rust", ["#b08a6a"])
    r.variant("black", ["#26282a"])
    return r.finish()


def mandir_mini() -> R:
    r = R("rooftop.mandir.mini", "Rooftop Mandir Shrine",
          ["rooftop", "mandir", "temple", "heritage", "exterior", "class:detail"],
          "Rooftop mandir 0.8 x 0.8 x 1.5m: chhatri canopy dome + kalash finial + "
          "bell + saffron flag on a pole + offering shelf. Nearly every terrace in "
          "the old city has one — GTA-from-above detail.")
    ms = r.mat({"tex": "samples/plaster_pink_a", "color": "#e8a0ac", "roughness": 0.9, "metalness": 0.0})
    mo = r.mat({"color": "#d9a02a", "roughness": 0.4, "metalness": 0.8})  # brass/finial
    mb = r.mat(m_brick())
    mf = r.mat({"tex": "samples/fabric_weave_a", "color": "#e07820", "roughness": 0.9, "metalness": 0.0})  # flag
    # plinth + shrine body
    r.box(0.8, 0.15, 0.8, [0, 0.075, 0], mb, uv={"scale": [2, 1]})
    r.box(0.6, 0.9, 0.6, [0, 0.6, 0], ms, uv={"scale": [2, 2]})
    # chhatri: floor slab + 4 columns + entablature ring + dome
    r.box(0.72, 0.06, 0.72, [0, 1.08, 0], ms)  # chhatri floor slab on body top
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.cyl(0.045, 0.045, 0.38, [sx * 0.3, 1.30, sz * 0.3], ms, seg=6)
    r.box(0.78, 0.05, 0.78, [0, 1.51, 0], ms)  # entablature over column tops
    r.lathe([[0.0, 0.0], [0.34, 0.003], [0.32, 0.08], [0.20, 0.22], [0.06, 0.30], [0.0, 0.31]],
            [0, 1.535, 0], ms, seg=10)  # dome
    r.cyl(0.015, 0.015, 0.18, [0, 1.88, 0], mo, seg=5)  # kalash pole
    r.sphere(0.045, [0, 1.96, 0], mo, seg=7)  # kalash ball
    # bell on the front
    r.cone(0.05, 0.08, [0, 1.0, 0.32], mo, seg=6, rot=[180, 0, 0])
    # flag pole + pennant
    r.cyl(0.012, 0.012, 1.4, [0.4, 0.85, 0.4], ms, seg=5)
    r.plane(0.35, 0.22, [0.58, 1.35, 0.4], mf)
    r.lod1([
        {"op": "box", "size": [0.6, 0.9, 0.6], "pos": [0, 0.6, 0], "mat": ms},
        {"op": "lathe", "profile": [[0.0, 0.0], [0.3, 0.003], [0.28, 0.08], [0.18, 0.2], [0.0, 0.3]],
         "pos": [0, 1.45, 0], "seg": 6, "mat": ms},
        {"op": "box", "size": [0.8, 0.15, 0.8], "pos": [0, 0.075, 0], "mat": mb},
    ])
    l2 = [
        {"op": "box", "size": [0.6, 0.9, 0.6], "pos": [0, 0.6, 0], "mat": ms},
        {"op": "cyl", "size": [0.3, 0.3, 0.3], "pos": [0, 1.62, 0], "seg": 5, "mat": ms},
        {"op": "box", "size": [0.8, 0.15, 0.8], "pos": [0, 0.075, 0], "mat": mb},
    ]
    r.lod2(l2)
    r.variant("pink_white", ["#e8a0ac", "#d9a02a", "#b98868", "#e07820"])
    r.variant("yellow_orange", ["#d9a02a", "#d9a02a", "#b98868", "#e07820"])
    r.variant("white", ["#e9e4d6", "#d9a02a", "#b98868", "#e07820"])
    return r.finish()


def lift_machine_room() -> R:
    r = R("rooftop.lift.room", "Lift Machine Room",
          ["rooftop", "structure", "lift", "mechanical", "exterior", "class:detail"],
          "2.6 x 2.2 x 2.4m lift machine room: louvre vents both sides, steel "
          "door, guard rails on the roof — flats with lifts have this box.")
    mp = r.mat(m_paint_worn("#d8d4cc", 0.6, 0.1))
    ml = r.mat({"tex": "rooftop/vent_louver_a", "color": "#4a5054",
                "roughness": 0.7, "metalness": 0.3})
    mc = r.mat(m_concrete("#b8b2a6"))
    md = r.mat(m_paint_worn("#35586a", 0.55, 0.6))
    w, d, h = 2.6, 2.2, 2.4
    r.box(w, h, 0.12, [0, h / 2, -d / 2 + 0.06], mp, uv={"scale": [3, 3]})
    r.box(0.12, h, d - 0.24, [-w / 2 + 0.06, h / 2, 0], mp, uv={"scale": [3, 3]})
    r.box(0.12, h, d - 0.24, [w / 2 - 0.06, h / 2, 0], mp, uv={"scale": [3, 3]})
    r.box(1.0, h, 0.12, [-0.8, h / 2, d / 2 - 0.06], mp, uv={"scale": [1, 3]})
    r.box(1.0, h, 0.12, [0.8, h / 2, d / 2 - 0.06], mp, uv={"scale": [1, 3]})
    r.box(0.9, 0.3, 0.12, [0, h - 0.15, d / 2 - 0.06], mp)
    r.box(0.9, h - 0.3, 0.05, [0, (h - 0.3) / 2, d / 2 - 0.1], md)  # steel door
    # louvre vents both side walls
    r.plane(0.8, 0.5, [w / 2 - 0.125, h * 0.55, 0], ml, rot=[0, 90, 0])
    r.plane(0.8, 0.5, [-w / 2 + 0.125, h * 0.55, 0], ml, rot=[0, -90, 0])
    r.plane(0.8, 0.5, [0, h * 0.55, d / 2 - 0.125], ml, rot=[0, 180, 0])
    # roof slab + guard rail
    r.box(w + 0.1, 0.14, d + 0.1, [0, h + 0.07, 0], mc)
    r.box(w + 0.1, 0.05, 0.05, [0, h + 0.25, d / 2 + 0.05], mc)
    r.box(0.05, 0.05, d + 0.1, [-w / 2 - 0.05, h + 0.25, 0], mc, mirror="x")
    r.lod1([
        {"op": "box", "size": [w - 0.02, h, d - 0.02], "pos": [0, h / 2, 0], "mat": mp, "uv": {"scale": [3, 3]}},
        {"op": "plane", "size": [0.8, 0.5], "pos": [w / 2 - 0.125, h * 0.55, 0], "rot": [0, 90, 0], "mat": ml},
        {"op": "box", "size": [w + 0.1, 0.14, d + 0.1], "pos": [0, h + 0.07, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [w, h + 0.14, d], "pos": [0, (h + 0.14) / 2, 0], "mat": mp},
    ])
    r.variant("ivory", ["#d8d4cc"])
    r.variant("grey", ["#8a8f94"])
    return r.finish()


def overhead_tank_legacy() -> R:
    r = R("rooftop.tank.overhead.legacy", "Legacy Brick Overhead Tank on Columns",
          ["rooftop", "tank", "heritage", "structure", "exterior", "class:detail"],
          "1950s-80s overhead tank: brick drum on 4 columns + cap slab + ladder — "
          "the pre-Sintex skyline of old Jaipur, still on the oldest houses.")
    mb = r.mat(m_brick())
    mp = r.mat(m_plaster("#cfc9b8", 0.95))
    ms = r.mat(m_rust())
    # 4 slender columns
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(0.28, 2.2, 0.28, [sx * 0.95, 1.1, sz * 0.95], mb, uv={"scale": [1, 3]})
    # cross braces
    r.box(2.2, 0.2, 0.24, [0, 1.9, 0.95], mb)
    r.box(2.2, 0.2, 0.24, [0, 1.9, -0.95], mb)
    # drum: brick cylinder + plastered band + cap
    r.cyl(1.35, 1.35, 1.3, [0, 2.85, 0], mb, seg=12, uv={"scale": [6, 2]})
    r.cyl(1.42, 1.42, 0.25, [0, 3.6, 0], mp, seg=12)
    # delivery pipe down + ladder
    r.cyl(0.04, 0.04, 4.2, [1.5, 2.1, 0], ms, seg=6)
    for i in range(9):
        r.cyl(0.012, 0.012, 0.5, [1.2, 0.35 + i * 0.45, 0], ms, seg=4, rot=[0, 0, 90])
    r.lod1([
        {"op": "cyl", "size": [1.35, 1.35, 1.3], "pos": [0, 2.85, 0], "seg": 8, "mat": mb},
        {"op": "box", "size": [0.28, 2.2, 0.28], "pos": [-0.95, 1.1, -0.95], "mat": mb, "mirror": "x"},
        {"op": "box", "size": [0.28, 2.2, 0.28], "pos": [-0.95, 1.1, 0.95], "mat": mb, "mirror": "x"},
        {"op": "cyl", "size": [1.42, 1.42, 0.25], "pos": [0, 3.6, 0], "seg": 7, "mat": mp},
    ])
    l2 = [
        {"op": "cyl", "size": [1.35, 1.35, 1.3], "pos": [0, 2.85, 0], "seg": 5, "mat": mb},
        {"op": "box", "size": [0.3, 2.2, 0.3], "pos": [-0.95, 1.1, -0.95], "mat": mb, "mirror": "x"},
        {"op": "box", "size": [0.3, 2.2, 0.3], "pos": [-0.95, 1.1, 0.95], "mat": mb, "mirror": "x"},
    ]
    r.lod2(l2)
    r.variant("brick", ["#b98868", "#cfc9b8"])
    r.variant("plastered", ["#a89a8a", "#e9e4d6"])
    return r.finish()


ALL = [mom_a, mom_b, mom_c, mom_e, mom_f, mom_g,
       stair_cage, stair_jaali, stair_low_walls,
       kitchen_shelter, kitchen_shelter_walls, kitchen_shelter_tarp,
       chulah, gas_cage,
       coop_a, coop_2storey, coop_bamboo,
       dog_house, dog_house_barrel,
       pump_room, tin_shelter, shade_net, pergola, chimney,
       mandir_mini, lift_machine_room, overhead_tank_legacy]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"structure family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
