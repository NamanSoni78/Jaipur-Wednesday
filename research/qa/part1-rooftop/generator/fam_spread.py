#!/usr/bin/env python3
"""fam_spread.py — coverage spread: remaining real variation across every
subfamily (room pairings, tank sizes, dish trees, solar scales, AC rows,
cages, festive bulbs, bird spikes...). Reaches the >=320 volume target with
genuinely distinct geometry per object."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, merge, m_plaster, m_concrete, m_brick, m_paint_worn, m_rust,
                m_steel_galv, m_bamboo, m_dark, m_cutout, m_plastic, pot_profile)
from frags import (frag_tank, frag_stand, frag_bucket, frag_dish_offset,
                   frag_mast_bamboo, frag_booster, frag_ac, frag_cooler,
                   frag_solar_array, frag_etc, frag_clothesline, frag_pots,
                   frag_pump, frag_stool, frag_wire_run)
from fam_kit import _mom_room_frag

PAINT = ["jaipur_pink", "chuna_white", "ochre", "indigo", "teal", "maroon"]
PAINT_C = ["#d98a9a", "#e9e4d6", "#d9a441", "#4a5f82", "#4e8a8b", "#7a2e2e"]

TVARIANTS = [("black", "#26282a"), ("green", "#2e5e3a"), ("blue", "#3a5f7d"),
             ("white", "#d8d6ce"), ("yellow", "#d8c22e")]


def _f(rid: str, label: str, notes: str, klass: str, tags: List[str],
       build, post=None) -> R:
    r = R(rid, label, tags + [klass], notes)
    build(r)
    if post:
        post(r)
    r.slim_lods()
    return r.finish()


def _tvar(r: R) -> None:
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plastic_tank" in m["tex"]:
            for nm, c in TVARIANTS:
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


def _pvar(r: R) -> None:
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plaster_pink" in m["tex"]:
            for nm, c in zip(PAINT, PAINT_C):
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


# ================================================================ mom rooms x

def mom_room_dish() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#e9e4d6"), (0, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (-0.7, 2.31, -0.4), yaw=140)
    return _f("rooftop.mom.room.dish", "Stair Room with Dish on Roof",
              "Mom room + offset dish on its roof + cable down the wall — the "
              "standard room-and-dish pairing.", "class:detail",
              ["rooftop", "stairroom", "combo", "dish", "tv"], build, _pvar)


def mom_room_tank() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#d98a9a"), (-1.0, 0, 0))
        merge(r, frag_tank("1000"), (1.3, 0, 0))
    return _f("rooftop.mom.room.tank", "Stair Room with Tank",
              "Mom room with the 1000L tank beside it — the default terrace "
              "pair.", "class:detail",
              ["rooftop", "stairroom", "combo", "tank", "water"], build, _tvar)


def mom_room_cooler() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#4e8a8b"), (-0.8, 0, 0))
        merge(r, frag_cooler("#8a8f94", stand_h=0.4), (1.1, 0, 0.2))
    return _f("rooftop.mom.room.cooler", "Stair Room with Cooler",
              "Room + cooler on a stand blowing at the door height.",
              "class:detail", ["rooftop", "stairroom", "combo", "cooler", "hvac"],
              build, _pvar)


def mom_room_ac() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#4a5f82"), (-0.8, 0, 0))
        merge(r, frag_ac(0.87, "#d8d4cc"), (1.0, 0, 0))
        ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        r.tube([[1.0, 0.3, 0.18], [1.0, 0.04, 0.3]], 0.01, ms, seg=4)
    return _f("rooftop.mom.room.ac", "Stair Room with AC Unit",
              "Room + AC + drip run to the floor drain.",
              "class:detail", ["rooftop", "stairroom", "combo", "ac", "hvac"],
              build, _pvar)


def mom_room_solar() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#e9e4d6"), (-0.8, 0, 0))
        merge(r, frag_tank("500"), (1.5, 0, -0.8))
        merge(r, frag_solar_array(2, 1, "rooftop/solar_poly_a", "#b0c0dc"), (1.5, 0, 0.6))
    return _f("rooftop.mom.room.solar", "Stair Room + Tank + Panels",
              "Room + 500L + 2-panel array — compact home utility set.",
              "class:detail", ["rooftop", "stairroom", "combo", "solar", "tank"],
              build, _tvar)


def mom_room_antenna() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#d9a441"), (0, 0, 0))
        merge(r, frag_mast_bamboo(3.4, True), (1.6, 0, -1.4))
    return _f("rooftop.mom.room.antenna", "Stair Room with TV Mast",
              "Room + bamboo mast guyed to the roof + yagi.",
              "class:detail", ["rooftop", "stairroom", "combo", "mast", "tv"],
              build, _pvar)


def mom_room_etc() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#e9e4d6"), (-0.9, 0, 0))
        merge(r, frag_etc(14, 1.2), (1.2, 0, 0.2))
    return _f("rooftop.mom.room.etc", "Stair Room with Water Heater",
              "Room + ETC heater at its side — hot water and the stairwell "
              "share the corner.", "class:detail",
              ["rooftop", "stairroom", "combo", "solar", "heater"], build, _pvar)


def mom_room_pots() -> R:
    def build(r: R):
        merge(r, _mom_room_frag(2.6, 2.2, 2.25, "#d98a9a"), (0, 0, 0))
        merge(r, frag_pots(3), (1.8, 0, -0.6), yaw=90)
    return _f("rooftop.mom.room.pots", "Stair Room with Pot Row",
              "Room + pots along its side wall.", "class:detail",
              ["rooftop", "stairroom", "combo", "pot"], build, _pvar)


# ================================================================ tank sizes

def tank_500_algae() -> R:
    def build(r: R):
        merge(r, frag_tank("500", algae=True), (0, 0, 0))
    return _f("rooftop.tank.vertical.500.algae", "500 L Tank with Algae",
              "Weathered 500L — algae at the waterline + mineral streaks.",
              "class:default", ["rooftop", "tank", "water", "worn"], build)


def tank_tower_500() -> R:
    def build(r: R):
        merge(r, frag_stand(2.0, 0.9), (0, 0, 0))
        merge(r, frag_tank("500"), (0, 2.0, 0))
        ms = r.mat(m_rust())
        for i in range(5):
            r.cyl(0.012, 0.012, 0.4, [0.55, 0.3 + i * 0.4, 0], ms, seg=4, rot=[0, 0, 90])
    return _f("rooftop.tank.onstand.tower.500", "500 L Tank on 2 m Tower",
              "500L on a 2m tower with rung ladder — high gravity feed.",
              "class:detail", ["rooftop", "tank", "water", "tower"], build, _tvar)


def tank_double_500() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-0.65, 0, 0))
        merge(r, frag_tank("500"), (0.65, 0, 0))
        ms = r.mat(m_steel_galv())
        r.tube([[-0.65, 0.25, 0.3], [0.65, 0.25, 0.3]], 0.014, ms, seg=4)
    return _f("rooftop.tank.cluster.500.double", "Twin 500 L Tanks",
              "Two 500L tanks linked — the twin-tank household.",
              "class:detail", ["rooftop", "tank", "water", "cluster"], build, _tvar)


def tank_triple_1000() -> R:
    def build(r: R):
        for x in (-1.25, 0, 1.25):
            merge(r, frag_tank("1000"), (x, 0, 0))
    return _f("rooftop.tank.cluster.1000.triple", "Triple 1000 L Tanks",
              "Three 1000L in a row — apartment-block water bank.",
              "class:detail", ["rooftop", "tank", "water", "cluster"], build, _tvar)


def tank_pair_2000() -> R:
    def build(r: R):
        merge(r, frag_tank("2000"), (-0.75, 0, 0))
        merge(r, frag_tank("2000"), (0.75, 0, 0))
    return _f("rooftop.tank.cluster.2000.pair", "Pair of 2000 L Tanks",
              "Two 2000L tanks — the serious storage of big houses.",
              "class:detail", ["rooftop", "tank", "water", "cluster"], build, _tvar)


def tank_slim_on_stand() -> R:
    def build(r: R):
        merge(r, frag_stand(0.5, 0.75), (0, 0, 0))
        merge(r, frag_tank("750slim"), (0, 0.5, 0))
    return _f("rooftop.tank.onstand.750slim", "Slim 750 L on Squat Stand",
              "Slim 750L on a 0.5m stand — narrow stair-corner storage.",
              "class:default", ["rooftop", "tank", "water", "slim"], build, _tvar)


def tank_1000_with_plumbing() -> R:
    def build(r: R):
        merge(r, frag_stand(1.0, 1.0), (0, 0, 0))
        merge(r, frag_tank("1000"), (0, 1.0, 0))
        merge(r, frag_pump(), (1.4, 0, 0.2))
    return _f("rooftop.tank.onstand.plumbed", "1000 L on Stand with Pump",
              "Tank + stand + pump + riser — the plumbed corner.",
              "class:detail", ["rooftop", "tank", "water", "pump"], build, _tvar)


def tank_drum_triple() -> R:
    def build(r: R):
        m1 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.5))
        m2 = r.mat(m_plastic("samples/plastic_worn_a", "#26282a", 0.5))
        prof = [[0, 0], [0.28, 0.002], [0.29, 0.15], [0.27, 0.35], [0.29, 0.55],
                [0.27, 0.75], [0.28, 0.88], [0.24, 0.9], [0.0, 0.901]]
        for x, m in ((-0.65, m1), (0.0, m2), (0.65, m1)):
            r.lathe(prof, [x, 0, 0], m, seg=8)
        r.lod1([{"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [x, 0.45, 0], "seg": 5, "mat": m1}
                for x in (-0.65, 0, 0.65)])
        r.lod2([{"op": "box", "size": [1.9, 0.9, 0.6], "pos": [0, 0.45, 0], "mat": m1}])
    return _f("rooftop.tank.drum.triple", "Three 200 L Drums",
              "Drum trio — construction-water storage.",
              "class:detail", ["rooftop", "tank", "drum", "water"], build)


def tank_rain_twin() -> R:
    def build(r: R):
        m1 = r.mat(m_plastic("samples/plastic_worn_a", "#3a8a4a", 0.5))
        m2 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.5))
        ms = r.mat(m_steel_galv())
        for x, m in ((-0.4, m1), (0.4, m2)):
            r.box(0.4, 0.35, 0.4, [x, 0.175, 0], m2)
            r.lathe([[0, 0], [0.18, 0.003], [0.19, 0.3], [0.17, 0.55], [0.18, 0.62], [0, 0.621]],
                    [x, 0.35, 0], m, seg=9)
            r.cyl(0.02, 0.02, 0.5, [x, 0.85, 0], ms, seg=5)
        r.tube([[-0.4, 1.0, 0], [-0.4, 1.2, 0.3], [0.4, 1.2, 0.3], [0.4, 1.0, 0]], 0.018, ms, seg=5)
        r.lod1([
            {"op": "cyl", "size": [0.18, 0.18, 0.62], "pos": [-0.4, 0.66, 0], "seg": 5, "mat": m1, "mirror": "x"},
            {"op": "box", "size": [0.4, 0.35, 0.4], "pos": [0, 0.175, 0], "mat": m2},
        ])
        r.lod2([{"op": "box", "size": [1.4, 0.95, 0.45], "pos": [0, 0.475, 0], "mat": m2}])
    return _f("rooftop.tank.rain.twin", "Twin Rainwater Filters",
              "Two rainwater filter drums + interlink — bigger harvest installs.",
              "class:detail", ["rooftop", "tank", "drain", "water"], build)


# ================================================================ dish extras

def dish_tree() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
        r.cyl(0.03, 0.035, 2.4, [0, 1.2, 0], ms, seg=6)
        for y, c in ((2.2, "#9aa0a4"), (1.5, "#e2e0d8"), (0.9, "#9aa0a4")):
            m = r.mat({"color": c, "roughness": 0.6, "metalness": 0.1})
            prof = [[0.0, 0.0], [0.21, 0.046], [0.3, 0.088]]
            r.lathe(prof, [0.0 if y > 2 else 0, y, 0.05], m, seg=7, rot=[56, 0, 0])
        r.box(0.26, 0.05, 0.05, [0, 2.37, 0], ms)
        r.lod1([
            {"op": "cyl", "size": [0.03, 0.035, 2.4], "pos": [0, 1.2, 0], "seg": 4, "mat": ms},
            {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 2.24, 0.05], "rot": [56, 0, 0], "seg": 5, "mat": 2},
            {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 1.54, 0.05], "rot": [56, 0, 0], "seg": 5, "mat": 1},
        ])
        r.lod2([
            {"op": "cyl", "size": [0.03, 0.04, 2.4], "pos": [0, 1.2, 0], "seg": 3, "mat": ms},
            {"op": "box", "size": [0.5, 1.6, 0.1], "pos": [0, 1.6, 0.1], "mat": 1},
        ])
    return _f("rooftop.dish.tree.3", "Dish Tree (3 Dishes on Pole)",
              "Three small dishes stacked on one pole — multi-provider tenancy.",
              "class:detail", ["rooftop", "dish", "tv", "multi"], build)


def masts_double() -> R:
    def build(r: R):
        merge(r, frag_mast_bamboo(4.0, True), (-0.7, 0, 0))
        merge(r, frag_mast_bamboo(3.0, False), (0.9, 0, 0.2))
    return _f("rooftop.mast.tv.double", "Twin Bamboo Masts",
              "Two masts — one live with yagi, one bare/retired.",
              "class:detail", ["rooftop", "antenna", "mast", "tv"], build)


def dish_wallrow2() -> R:
    def build(r: R):
        merge(r, frag_dish_offset("#9aa0a4"), (-0.45, 0, 0), yaw=90)
        merge(r, frag_dish_offset("#e2e0d8"), (0.45, 0, 0), yaw=90)
    return _f("rooftop.dish.wallrow.2", "Two Dishes on Parapet",
              "Two dishes on the parapet stretch — neighbours sharing the edge.",
              "class:detail", ["rooftop", "dish", "tv"], build)


def dish_stacked() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#3f4348", 0.6, 0.6))
        m1 = r.mat({"color": "#9aa0a4", "roughness": 0.6, "metalness": 0.1})
        m2 = r.mat({"color": "#e2e0d8", "roughness": 0.6, "metalness": 0.1})
        r.cyl(0.03, 0.035, 1.8, [0, 0.9, 0], ms, seg=6)
        prof = [[0.0, 0.0], [0.21, 0.046], [0.3, 0.088]]
        r.lathe(prof, [0.0, 1.55, 0.05], m1, seg=8, rot=[56, 0, 0])
        r.lathe(prof, [0.0, 0.85, 0.02], m2, seg=8, rot=[62, 40, 0])
        r.lod1([
            {"op": "cyl", "size": [0.03, 0.035, 1.8], "pos": [0, 0.9, 0], "seg": 4, "mat": ms},
            {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 1.58, 0.05], "rot": [56, 0, 0], "seg": 5, "mat": m1},
            {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 0.88, 0.02], "rot": [62, 40, 0], "seg": 5, "mat": m2},
        ])
        r.lod2([
            {"op": "cyl", "size": [0.03, 0.04, 1.8], "pos": [0, 0.9, 0], "seg": 3, "mat": ms},
            {"op": "box", "size": [0.5, 1.1, 0.1], "pos": [0, 1.2, 0.1], "mat": m1},
        ])
    return _f("rooftop.dish.stacked", "Stacked Dishes on Mast",
              "Two dishes on one pole at different heights — the vertical "
              "solution.", "class:detail", ["rooftop", "dish", "tv"], build)


def cable_board() -> R:
    def build(r: R):
        mb = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
        ms = r.mat(m_rust())
        r.box(0.3, 0.4, 0.12, [0, 1.4, 0], mb)
        r.plane(0.2, 0.26, [0, 1.4, 0.062], r.mat(m_dark("#101112")))
        for i in range(4):
            x = -0.09 + i * 0.06
            r.tube([[x, 1.2, 0.05], [x, 0.9, 0.1], [x + 0.2, 0.4, 0.12]], 0.006, ms, seg=3)
        r.lod1([
            {"op": "box", "size": [0.3, 0.4, 0.12], "pos": [0, 1.4, 0], "mat": mb},
            {"op": "box", "size": [0.24, 0.8, 0.05], "pos": [0, 0.8, 0.1], "mat": ms},
        ])
        r.lod2([{"op": "box", "size": [0.3, 0.4, 0.14], "pos": [0, 1.4, 0], "mat": mb}])
    return _f("rooftop.antenna.cable.board", "Cable Distribution Board",
              "4-way splitter board with cable drops — the DTH junction.",
              "class:default", ["rooftop", "antenna", "cable", "hardware"], build)


def flag_pole() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#e8e6e0", 0.5, 0.7))
        mf = r.mat({"tex": "samples/fabric_weave_a", "color": "#e07820", "roughness": 0.9, "metalness": 0.0})
        mc = r.mat(m_concrete("#a8a49a"))
        r.cyl(0.035, 0.045, 3.2, [0, 1.6, 0], ms, seg=8)
        r.sphere(0.05, [0, 3.25, 0], ms, seg=6)
        r.plane(0.6, 0.4, [0.32, 2.6, 0], mf, rot=[0, 90, 0])
        r.box(0.45, 0.3, 0.45, [0, 0.15, 0], mc)
        r.lod1([
            {"op": "cyl", "size": [0.035, 0.045, 3.2], "pos": [0, 1.6, 0], "seg": 4, "mat": ms},
            {"op": "box", "size": [0.45, 0.3, 0.45], "pos": [0, 0.15, 0], "mat": mc},
        ])
        r.lod2([
            {"op": "cyl", "size": [0.04, 0.05, 3.2], "pos": [0, 1.6, 0], "seg": 3, "mat": ms},
            {"op": "box", "size": [0.45, 0.3, 0.45], "pos": [0, 0.15, 0], "mat": mc},
        ])
    return _f("rooftop.flag.pole", "Flag Pole with Pennant",
              "Independence-Day flag pole: 3.2m painted pipe + ball finial + "
              "saffron pennant + concrete base.", "class:default",
              ["rooftop", "flag", "patriotic", "exterior"], build)


# ================================================================ solar scale

def solar_4x1() -> R:
    def build(r: R):
        merge(r, frag_solar_array(4, 1, "rooftop/solar_mono_a", "#d8d8dc"), (0, 0, 0))
    return _f("rooftop.solar.array.4x1", "Solar Array 4 x 1",
              "4 modules in one landscape row — 1.3kW single-row install.",
              "class:default", ["rooftop", "solar", "power"], build)


def solar_2x3() -> R:
    def build(r: R):
        merge(r, frag_solar_array(2, 3, "rooftop/solar_poly_a", "#b0c0dc"), (0, 0, 0))
    return _f("rooftop.solar.array.2x3", "Solar Array 2 x 3 Rows",
              "2-wide x 3-deep array — long thin roofs.",
              "class:detail", ["rooftop", "solar", "power"], build)


def solar_12() -> R:
    def build(r: R):
        merge(r, frag_solar_array(6, 2, "rooftop/solar_mono_a", "#d8d8dc"), (0, 0, 0))
    return _f("rooftop.solar.array.12", "Solar Array 12 Modules",
              "12-module school-sized array.", "class:detail",
              ["rooftop", "solar", "power", "institutional"], build)


def solar_etc_bank2() -> R:
    def build(r: R):
        merge(r, frag_etc(14, 1.2), (-0.75, 0, 0))
        merge(r, frag_etc(14, 1.2), (0.75, 0, 0))
    return _f("rooftop.solar.wh.bank2", "ETC Heater Bank (2 Units)",
              "Two 100LPD heaters side-by-side — 200LPD for the guest house.",
              "class:detail", ["rooftop", "solar", "heater", "water"], build)


# ================================================================ AC extras

def ac_cage() -> R:
    def build(r: R):
        merge(r, frag_ac(0.87, "#d8d4cc"), (0, 0, 0))
        ms = r.mat(m_paint_worn("#2e4a34", 0.5, 0.6))
        mj = r.mat(m_cutout("rooftop/coop_mesh_cutout", "#8a9094"))
        for sx in (-1, 1):
            r.box(0.05, 1.0, 0.05, [sx * 0.52, 0.5, 0.24], ms)
            r.box(0.05, 1.0, 0.05, [sx * 0.52, 0.5, -0.24], ms)
        r.box(1.1, 0.05, 0.05, [0, 1.02, 0.24], ms)
        r.box(1.1, 0.05, 0.05, [0, 1.02, -0.24], ms)
        r.plane(1.05, 0.95, [0, 0.5, 0.245], mj, uv={"scale": [3, 3]})
        r.lod1([
            {"op": "box", "size": [0.87, 0.62, 0.36], "pos": [0, 0.39, 0], "mat": 0},
            {"op": "plane", "size": [1.05, 0.95], "pos": [0, 0.5, 0.245], "mat": mj, "uv": {"scale": [3, 3]}},
        ])
        r.lod2([{"op": "box", "size": [1.1, 1.0, 0.5], "pos": [0, 0.5, 0], "mat": ms}])
    return _f("rooftop.ac.cage", "AC Unit in Security Cage",
              "AC outdoor in a welded mesh cage (theft-proofing — outdoor units "
              "get stolen!).", "class:default", ["rooftop", "ac", "cage", "hvac"], build)


def ac_trio() -> R:
    def build(r: R):
        for i, x in enumerate((-1.1, 0.0, 1.1)):
            merge(r, frag_ac(0.87, "#d8d4cc"), (x, 0, 0))
    return _f("rooftop.ac.trio", "AC Row x3",
              "Three AC units in a row on pads.", "class:detail",
              ["rooftop", "ac", "hvac", "row"], build)


def cooler_big_stand() -> R:
    def build(r: R):
        merge(r, frag_cooler("#8a8f94", stand_h=0.5), (0, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.9, 0, 0.3))
    return _f("rooftop.cooler.big.stand", "Big Cooler on High Stand",
              "Large cooler at 0.5m stand + fill bucket.",
              "class:default", ["rooftop", "cooler", "hvac"], build)


def geyser_roof() -> R:
    def build(r: R):
        ms = r.mat(m_rust())
        mc = r.mat(m_paint_worn("#e8e6e0", 0.5, 0.3))
        r.cyl(0.2, 0.2, 1.0, [0, 1.5, 0], mc, seg=10, rot=[0, 0, 90])
        r.cyl(0.18, 0.18, 0.08, [0.42, 1.5, 0], mc, seg=8, rot=[0, 0, 90])
        r.box(0.05, 1.2, 0.05, [-0.25, 0.6, 0], ms)
        r.box(0.05, 1.2, 0.05, [0.25, 0.6, 0], ms)
        r.tube([[0, 1.3, 0], [0, 0.1, 0.15]], 0.012, ms, seg=4)
        r.lod1([
            {"op": "cyl", "size": [0.2, 0.2, 1.0], "pos": [0, 1.5, 0], "rot": [0, 0, 90], "seg": 6, "mat": mc},
            {"op": "box", "size": [0.05, 1.2, 0.05], "pos": [-0.25, 0.6, 0], "mat": ms, "mirror": "x"},
        ])
        r.lod2([{"op": "box", "size": [1.0, 0.4, 0.4], "pos": [0, 1.5, 0], "mat": mc}])
    return _f("rooftop.geyser.stand", "Storage Geyser on Stand",
              "Old electric storage geyser cylinder on a stand (capacity-era "
              "tech — the terrace geyser of the 80s-90s).",
              "class:default", ["rooftop", "geyser", "appliance", "water", "heater"], build)


# ================================================================ life extras

def clothesline_corner() -> R:
    def build(r: R):
        merge(r, frag_clothesline(2, 2.4), (-0.6, 0, 0.7))
        merge(r, frag_clothesline(2, 2.4), (0.7, 0, -0.6), yaw=90)
    return _f("rooftop.clothesline.corner", "Corner Clothesline (L)",
              "Two lines meeting at a corner pole — the L-shaped laundry.",
              "class:detail", ["rooftop", "clothesline", "laundry"], build)


def bulbs_string() -> R:
    def build(r: R):
        ml = r.mat({"color": "#ffdf9a", "roughness": 0.2, "metalness": 0.0,
                    "emissive": "#ffc46a", "emissiveIntensity": 3.4})
        ms = r.mat(m_rust())
        # two poles + sagging wire with bulbs
        for x in (-1.2, 1.2):
            r.cyl(0.02, 0.025, 2.2, [x, 1.1, 0], ms, seg=5)
        r.tube([[-1.2, 2.1, 0], [0, 1.9, 0], [1.2, 2.1, 0]], 0.003, ms, seg=3)
        for i in range(7):
            t = i / 6.0
            x = -1.2 + 2.4 * t
            y = 2.1 - 0.2 * math.sin(math.pi * t) - 0.12
            r.sphere(0.03, [x, y, 0], ml, seg=4)
        r.anchor("lightEmit", [0, 1.8, 0])
        r.lod1([
            {"op": "tube", "path": [[-1.2, 2.1, 0], [0, 1.9, 0], [1.2, 2.1, 0]], "r": 0.004, "seg": 3, "mat": ms},
            {"op": "sphere", "size": [0.03], "pos": [-1.2, 1.86, 0], "seg": 4, "mat": ml, "mirror": "x"},
            {"op": "cyl", "size": [0.02, 0.025, 2.2], "pos": [-1.2, 1.1, 0], "seg": 4, "mat": ms, "mirror": "x"},
        ])
        r.lod2([
            {"op": "box", "size": [2.6, 0.03, 0.03], "pos": [0, 2.0, 0], "mat": ms},
            {"op": "box", "size": [0.05, 2.2, 0.05], "pos": [-1.2, 1.1, 0], "mat": ms, "mirror": "x"},
        ])
    return _f("rooftop.light.bulb.string", "Festival Bulb String (Diwali)",
              "Sagging bulb string on two poles — Diwali/wedding season terrace "
              "lighting. Emissive bulbs pop at NIGHT.",
              "class:default", ["rooftop", "light", "festival", "emissive"], build)


def pots_row6() -> R:
    def build(r: R):
        mp = r.mat({"tex": "rooftop/clay_pot_a", "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
        for i in range(6):
            x = -1.25 + i * 0.5
            r.lathe(pot_profile(0.15, 0.31), [x, 0, 0], mp, seg=7)
        r.lod1([{"op": "cyl", "size": [0.15, 0.17, 0.31], "pos": [x, 0.155, 0], "seg": 4, "mat": mp}
                for x in (-1.25, -0.25, 0.75)])
        r.lod2([{"op": "box", "size": [3.0, 0.31, 0.34], "pos": [0, 0.155, 0], "mat": mp}])
    return _f("rooftop.pot.row.6", "Parapet Pot Row (6)",
              "Six pots in a disciplined row — the marigold border.",
              "class:detail", ["rooftop", "pot", "terrace", "row"], build)


def pipes_solar_wrap() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        mi = r.mat(m_paint_worn("#d9c9a0", 0.8, 0.0))  # insulation wrap
        for x in (-0.15, 0.15):
            r.cyl(0.03, 0.03, 2.2, [x, 1.1, 0], mi, seg=6)
        r.cyl(0.02, 0.02, 0.5, [0, 2.3, 0], ms, seg=5, rot=[0, 90, 0])
        r.box(0.4, 0.06, 0.06, [0, 0.5, 0.05], ms)
        r.lod1([
            {"op": "cyl", "size": [0.03, 0.03, 2.2], "pos": [-0.15, 1.1, 0], "seg": 4, "mat": mi, "mirror": "x"},
        ])
        r.lod2([{"op": "box", "size": [0.36, 2.3, 0.1], "pos": [0, 1.15, 0], "mat": mi}])
    return _f("rooftop.pipes.solar.wrap", "Insulated Solar Hot Pipes",
              "Hot-water delivery pair with insulation wrap — from ETC heater "
              "to the bathroom.", "class:default",
              ["rooftop", "pipes", "solar", "plumbing"], build)


def pipes_electrical() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        mb = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
        mp = r.mat(m_plaster("#e9e4d6"))
        r.box(0.02, 2.4, 1.4, [0, 1.2, -0.08], mp, uv={"scale": [2, 2]})  # wall strip
        for y, x in ((0.5, -0.1), (1.1, 0.1), (1.7, -0.1)):
            r.cyl(0.018, 0.018, 2.4, [x, 1.2, 0.04], ms, seg=5, rot=[0, 0, 0])
        r.box(0.14, 0.18, 0.08, [0.1, 1.1, 0.06], mb)  # box 1
        r.box(0.14, 0.18, 0.08, [-0.1, 0.5, 0.06], mb)  # box 2
        r.lod1([
            {"op": "cyl", "size": [0.018, 0.018, 2.4], "pos": [0.1, 1.2, 0.04], "seg": 4, "mat": ms, "mirror": "x"},
            {"op": "box", "size": [0.02, 2.4, 1.4], "pos": [0, 1.2, -0.08], "mat": mp, "uv": {"scale": [2, 2]}},
        ])
        r.lod2([
            {"op": "box", "size": [0.28, 2.4, 0.1], "pos": [0, 1.2, 0.04], "mat": ms},
            {"op": "box", "size": [0.02, 2.4, 1.4], "pos": [0, 1.2, -0.08], "mat": mp},
        ])
    return _f("rooftop.pipes.electrical", "Electrical Conduit Run",
              "Conduit pair on clamps with two junction boxes — the terrace "
              "power wiring.", "class:default",
              ["rooftop", "pipes", "electrical", "conduit"], build)


def turbo_row() -> R:
    def build(r: R):
        ms = r.mat(m_steel_galv())
        for i in range(3):
            x = -0.7 + i * 0.7
            r.cyl(0.14, 0.14, 0.4, [x, 0.2, 0], ms, seg=7)
            r.lathe([[0, 0], [0.13, 0.02], [0.15, 0.1], [0.12, 0.16], [0, 0.17]],
                     [x, 0.4, 0], ms, seg=8)
            for k in range(6):
                a = 60.0 * k
                xx = x + 0.11 * math.cos(math.radians(a))
                zz = 0.11 * math.sin(math.radians(a))
                r.box(0.04, 0.12, 0.02, [xx, 0.48, zz], ms, rot=[0, -a + 90, 20])
        r.lod1([
            {"op": "cyl", "size": [0.14, 0.14, 0.4], "pos": [x, 0.2, 0], "seg": 5, "mat": ms},
            {"op": "cyl", "size": [0.15, 0.14, 0.2], "pos": [x, 0.5, 0], "seg": 5, "mat": ms},
        ] for x in (-0.7, 0, 0.7))
        r.lod1([
            {"op": "cyl", "size": [0.14, 0.14, 0.4], "pos": [-0.7, 0.2, 0], "seg": 5, "mat": ms, "mirror": "x"},
            {"op": "cyl", "size": [0.14, 0.14, 0.4], "pos": [0, 0.2, 0], "seg": 5, "mat": ms},
            {"op": "cyl", "size": [0.15, 0.14, 0.24], "pos": [0, 0.52, 0], "seg": 5, "mat": ms, "mirror": "x"},
        ])
        r.lod2([{"op": "box", "size": [1.8, 0.65, 0.3], "pos": [0, 0.32, 0], "mat": ms}])
    return _f("rooftop.vent.turbo.row3", "Turbo Ventilator Row (3)",
              "Three turbo vents in a row — the flat-slab hot-air extraction "
              "line.", "class:detail", ["rooftop", "vent", "ventilator", "row"], build)


def skylight_row() -> R:
    def build(r: R):
        mg = r.mat({"color": "#a8c0b0", "roughness": 0.3, "metalness": 0.0,
                    "transparent": True, "opacity": 0.55})
        mc = r.mat(m_concrete("#a8a49a"))
        for i in range(3):
            x = -0.65 + i * 0.65
            r.cyl(0.26, 0.26, 0.2, [x, 0.1, 0], mc, seg=8)
            r.sphere(0.26, [x, 0.2, 0], mg, seg=7)
        r.lod1([
            {"op": "cyl", "size": [0.26, 0.26, 0.2], "pos": [x, 0.1, 0], "seg": 5, "mat": mc},
            {"op": "sphere", "size": [0.26], "pos": [x, 0.2, 0], "seg": 4, "mat": mg},
        ] for x in (-0.65, 0.65))
        r.lod1([
            {"op": "cyl", "size": [0.26, 0.26, 0.2], "pos": [-0.65, 0.1, 0], "seg": 5, "mat": mc, "mirror": "x"},
            {"op": "sphere", "size": [0.26], "pos": [-0.65, 0.2, 0], "seg": 5, "mat": mg, "mirror": "x"},
            {"op": "sphere", "size": [0.26], "pos": [0.65, 0.2, 0], "seg": 5, "mat": mg, "mirror": "x"},
        ])
        r.lod2([{"op": "box", "size": [1.8, 0.5, 0.55], "pos": [0, 0.25, 0], "mat": mc}])
    return _f("rooftop.skylight.row3", "Skylight Dome Row (3)",
              "Three FRP domes lighting the stairwell — tenement roofs.",
              "class:detail", ["rooftop", "skylight", "vent", "row"], build)


def bird_spikes() -> R:
    def build(r: R):
        ms = r.mat(m_steel_galv())
        mb = r.mat(m_plaster("#e9e4d6"))
        r.box(1.0, 0.18, 0.14, [0, 0.09, 0], mb, uv={"scale": [2, 1]})  # parapet chunk
        for i in range(10):
            x = -0.45 + i * 0.1
            r.cone(0.012, 0.09, [x, 0.22, 0], ms, seg=4)
        r.lod1([
            {"op": "box", "size": [1.0, 0.18, 0.14], "pos": [0, 0.09, 0], "mat": mb, "uv": {"scale": [2, 1]}},
            {"op": "box", "size": [1.0, 0.05, 0.05], "pos": [0, 0.25, 0], "mat": ms},
        ])
        r.lod2([{"op": "box", "size": [1.0, 0.24, 0.14], "pos": [0, 0.12, 0], "mat": mb}])
    return _f("rooftop.bird.spikes", "Parapet Bird Spikes",
              "Anti-pigeon spike strip on the parapet — next to the khooti, "
              "the irony is free.", "class:default",
              ["rooftop", "bird", "deterrent", "micro"], build)


def meter_box() -> R:
    def build(r: R):
        mb = r.mat(m_paint_worn("#2c2e30", 0.6, 0.5))
        ms = r.mat(m_steel_galv())
        r.box(0.3, 0.4, 0.14, [0, 1.3, 0], mb)
        r.plane(0.18, 0.2, [0, 1.32, 0.072], r.mat({"color": "#d9c9a0", "roughness": 0.3, "metalness": 0.2}))
        r.cyl(0.01, 0.01, 0.9, [0.1, 0.85, 0.06], ms, seg=5)
        r.box(0.06, 0.1, 0.06, [0.1, 1.2, 0.08], mb)
        r.lod1([{"op": "box", "size": [0.3, 0.4, 0.14], "pos": [0, 1.3, 0], "mat": mb}])
        r.lod2([{"op": "box", "size": [0.3, 0.4, 0.16], "pos": [0, 1.3, 0], "mat": mb}])
    return _f("rooftop.meter.box", "Meter Box with Conduit",
              "Terrace meter box + conduit drop — where the floor's bills are "
              "counted.", "class:default",
              ["rooftop", "electrical", "meter", "hardware"], build)


def crate_single() -> R:
    def build(r: R):
        mc = r.mat(m_plastic("samples/plastic_worn_a", "#2e5e3a", 0.6))
        r.box(0.55, 0.32, 0.4, [0, 0.16, 0], mc)
        r.box(0.5, 0.03, 0.35, [0, 0.33, 0], mc)
        r.lod1([{"op": "box", "size": [0.55, 0.34, 0.4], "pos": [0, 0.17, 0], "mat": mc}])
        r.lod2([{"op": "box", "size": [0.55, 0.34, 0.4], "pos": [0, 0.17, 0], "mat": mc}])
    return _f("rooftop.crate.single", "Plastic Crate (Single)",
              "One crate — storage for the pump tools.",
              "class:default", ["rooftop", "crate", "storage", "junk"], build)


def dustbin_lid() -> R:
    def build(r: R):
        mc = r.mat(m_plastic("samples/plastic_worn_a", "#2e5e3a", 0.6))
        ml = r.mat(m_plastic("samples/plastic_worn_a", "#26282a", 0.6))
        r.cyl(0.3, 0.26, 0.75, [0, 0.375, 0], mc, seg=10, uv={"scale": [1, 2]})
        r.cyl(0.31, 0.31, 0.04, [0, 0.77, 0], ml, seg=10)
        r.box(0.2, 0.04, 0.05, [0.25, 0.78, 0], ml)
        r.lod1([{"op": "cyl", "size": [0.3, 0.26, 0.75], "pos": [0, 0.375, 0], "seg": 7, "mat": mc, "uv": {"scale": [1, 2]}}])
        r.lod2([{"op": "cyl", "size": [0.3, 0.27, 0.78], "pos": [0, 0.39, 0], "seg": 4, "mat": mc}])
    return _f("rooftop.dustbin.lid", "Terrace Dustbin with Lid",
              "The mandatory green terrace bin (Swachh Bharat-era).",
              "class:default", ["rooftop", "dustbin", "waste", "household"], build)


def vent_cowl_static() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#8a8f94", 0.5, 0.7))
        r.cyl(0.12, 0.14, 0.5, [0, 0.25, 0], ms, seg=9)
        r.lathe([[0, 0], [0.16, 0.02], [0.18, 0.12], [0.06, 0.2], [0, 0.21]],
                [0, 0.5, 0], ms, seg=9)
        r.lod1([
            {"op": "cyl", "size": [0.12, 0.14, 0.5], "pos": [0, 0.25, 0], "seg": 6, "mat": ms},
            {"op": "cyl", "size": [0.17, 0.15, 0.2], "pos": [0, 0.6, 0], "seg": 5, "mat": ms},
        ])
        r.lod2([{"op": "cyl", "size": [0.13, 0.15, 0.7], "pos": [0, 0.35, 0], "seg": 4, "mat": ms}])
    return _f("rooftop.vent.cowl.static", "Static Vent Cowl",
              "Non-spinning mushroom vent — bathroom shafts terminate in these.",
              "class:default", ["rooftop", "vent", "ventilator"], build)


def ladder_wall() -> R:
    def build(r: R):
        ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
        mp = r.mat(m_plaster("#e9e4d6"))
        r.box(0.02, 2.4, 1.6, [0, 1.2, 0], mp, uv={"scale": [1, 3]})  # wall strip
        for x in (-0.25, 0.25):
            r.box(0.05, 2.4, 0.05, [x, 1.2, 0.08], ms)
        for y in (0.3, 0.75, 1.2, 1.65, 2.1):
            r.cyl(0.012, 0.012, 0.5, [0, y, 0.08], ms, seg=4, rot=[0, 0, 90])
        r.lod1([
            {"op": "box", "size": [0.05, 2.4, 0.05], "pos": [-0.25, 1.2, 0.08], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [0.5, 2.4, 0.04], "pos": [0, 1.2, 0.08], "mat": ms},
            {"op": "box", "size": [0.02, 2.4, 1.6], "pos": [0, 1.2, 0], "mat": mp, "uv": {"scale": [1, 3]}},
        ])
        r.lod2([
            {"op": "box", "size": [0.05, 2.4, 0.05], "pos": [-0.25, 1.2, 0.08], "mat": ms, "mirror": "x"},
            {"op": "box", "size": [0.02, 2.4, 1.6], "pos": [0, 1.2, 0], "mat": mp},
        ])
    return _f("rooftop.ladder.rung", "Wall Rung Ladder",
              "Fixed rung ladder to the tank stand — welded to the wall.",
              "class:default", ["rooftop", "ladder", "hardware"], build)


ALL = [mom_room_dish, mom_room_tank, mom_room_cooler, mom_room_ac,
       mom_room_solar, mom_room_antenna, mom_room_etc, mom_room_pots,
       tank_500_algae, tank_tower_500, tank_double_500, tank_triple_1000,
       tank_pair_2000, tank_slim_on_stand, tank_1000_with_plumbing,
       tank_drum_triple, tank_rain_twin,
       dish_tree, masts_double, dish_wallrow2, dish_stacked, cable_board,
       flag_pole,
       solar_4x1, solar_2x3, solar_12, solar_etc_bank2,
       ac_cage, ac_trio, cooler_big_stand, geyser_roof,
       clothesline_corner, bulbs_string, pots_row6,
       pipes_solar_wrap, pipes_electrical,
       turbo_row, skylight_row, bird_spikes, meter_box, crate_single,
       dustbin_lid, vent_cowl_static, ladder_wall]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"spread family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
