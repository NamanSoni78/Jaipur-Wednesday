#!/usr/bin/env python3
"""fam_combo.py — junction props: the real pairings you photograph on any
Jaipur roof (tank+dish, cooler+bucket, AC+stabilizer, dish+mast, pump+tank...).
Composed from frags.py with tuned LOD inheritance."""
from __future__ import annotations

import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, merge, m_plastic, m_paint_worn, m_rust, m_dark
from frags import (frag_tank, frag_stand, frag_bucket, frag_dish_offset,
                   frag_mast_bamboo, frag_booster, frag_ac, frag_cooler,
                   frag_solar_array, frag_etc, frag_clothesline, frag_pots,
                   frag_pump, frag_stool, frag_wire_run)

TANK_VARIANTS = [("black", "#26282a"), ("green", "#2e5e3a"), ("blue", "#3a5f7d"),
                 ("white", "#d8d6ce"), ("yellow", "#d8c22e")]


def _combo(rid: str, label: str, notes: str, klass: str,
           build, tags: List[str] | None = None) -> R:
    r = R(rid, label, (tags or ["rooftop", "combo", "exterior"]) + [klass], notes)
    build(r)
    r.slim_lods()
    return r.finish()


def _tank_variants_on(r: R, mat_idx_guess: int) -> None:
    """Attach the standard 5 tank colours to the tank material (first spec
    carrying the plastic_tank_a texture)."""
    for i, m in enumerate(r.materials):
        if isinstance(m.get("tex"), str) and "plastic_tank" in m["tex"]:
            for nm, c in TANK_VARIANTS:
                cols = [None] * len(r.materials)
                cols[i] = c
                r.variant(nm, cols)
            return


# ---------------------------------------------------------------- tank pairings

def combo_tank_dish() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-0.75, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (0.95, 0, 0.3))
    return _combo(
        "rooftop.combo.tank.dish", "1000 L Tank with Offset Dish",
        "The default utility corner: 1000L tank + 60cm dish beside it + wire "
        "run down the stand leg.", "class:default", build,
        ["rooftop", "combo", "tank", "dish", "tv", "utility"])


def combo_tank_two_dish() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-0.8, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (0.85, 0, 0.35), yaw=-30)
        merge(r, frag_dish_offset("#e2e0d8"), (0.85, 0, -0.35), yaw=30)
    return _combo(
        "rooftop.combo.tank.dish2", "Tank with Twin Dishes",
        "Tank flanked by two dishes (two set-top boxes, one landlord).",
        "class:detail", build, ["rooftop", "combo", "tank", "dish", "tv", "utility"])


def combo_tank_stand_dish() -> R:
    def build(r: R):
        merge(r, frag_stand(1.1, 1.0), (0, 0, 0))
        merge(r, frag_tank("500"), (0, 1.1, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (0.8, 0, 0.4), yaw=40)
    return _combo(
        "rooftop.combo.tank.stand.dish", "500 L Tank on Stand with Dish",
        "500L on a 1.1m stand with the dish at its foot — the gravity-feed corner.",
        "class:detail", build, ["rooftop", "combo", "tank", "dish", "utility"])


def combo_tank_bucket() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-0.4, 0, 0))
        merge(r, frag_bucket("#c8412c"), (0.55, 0, 0.15))
    return _combo(
        "rooftop.combo.tank.bucket", "500 L Tank with Bucket",
        "Tank + the drawing bucket beside it — morning water logistics.",
        "class:default", build, ["rooftop", "combo", "tank", "bucket", "water"])


def combo_tank_solar() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-1.5, 0, -0.4))
        merge(r, frag_solar_array(2, 1, "rooftop/solar_poly_a", "#b0c0dc"), (0.8, 0, 0))
    return _combo(
        "rooftop.combo.tank.solar", "Tank + 2-Panel Solar",
        "The subsidy-era utility corner: 1000L tank + 2-panel array + wire run.",
        "class:detail", build, ["rooftop", "combo", "tank", "solar", "power", "utility"])


def combo_tank_etc() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-1.1, 0, 0), yaw=90)
        merge(r, frag_etc(14, 1.2), (0.4, 0, 0))
    return _combo(
        "rooftop.combo.tank.etc", "500 L Tank beside ETC Heater",
        "Cold tank next to the hot one: 500L feeding tank + 100LPD ETC heater — "
        "the complete water system corner.",
        "class:detail", build, ["rooftop", "combo", "tank", "solar", "water", "heater"])


def combo_tank_pump() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-0.7, 0, 0))
        merge(r, frag_pump(), (0.9, 0, 0.2))
        merge(r, frag_bucket("#2b57a5"), (0.3, 0, -0.5))
    return _combo(
        "rooftop.combo.tank.pump", "Tank + Pump Set + Bucket",
        "The full pumping corner: tank + monoblock pump with riser + bucket.",
        "class:detail", build, ["rooftop", "combo", "tank", "pump", "water"])


def combo_tank_pair_plumbing() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-0.75, 0, 0))
        merge(r, frag_tank("500"), (0.75, 0, 0))
    return _combo(
        "rooftop.combo.tank.pair", "Twin 500 L Tanks Pair",
        "Two 500L tanks working together (one for each floor).",
        "class:detail", build, ["rooftop", "combo", "tank", "water"])


def combo_tank_drums() -> R:
    def build(r: R):
        merge(r, frag_tank("1000"), (-0.85, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.5, 0, 0.2))
        merge(r, frag_bucket("#2e5e3a"), (0.9, 0, 0.05))
    return _combo(
        "rooftop.combo.tank.buckets2", "Tank with Bucket Pair",
        "Tank + blue and green buckets — washing + cleaning stations.",
        "class:detail", build, ["rooftop", "combo", "tank", "bucket", "water"])


# ---------------------------------------------------------------- dish/mast pairings

def combo_mast_dish_booster() -> R:
    def build(r: R):
        merge(r, frag_mast_bamboo(3.6, True), (-0.6, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (0.8, 0, 0.3), yaw=-50)
        merge(r, frag_booster(), (0.4, 0, -0.6))
    return _combo(
        "rooftop.combo.antenna.farm.small", "Bamboo Mast + Dish + Booster",
        "The antenna corner: TV mast + DTH dish + signal booster — 3 systems, "
        "one family.", "class:detail", build,
        ["rooftop", "combo", "antenna", "dish", "mast", "tv"])


def combo_mast_two_dish() -> R:
    def build(r: R):
        merge(r, frag_mast_bamboo(4.0, True), (0, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (1.0, 0, 0.5), yaw=-30)
        merge(r, frag_dish_offset("#b8bcae"), (1.0, 0, -0.5), yaw=30)
    return _combo(
        "rooftop.combo.mast.dish2", "Mast Flanked by Two Dishes",
        "Yagi mast + two offset dishes — cable TV era + dish TV era coexisting.",
        "class:detail", build, ["rooftop", "combo", "antenna", "dish", "mast", "tv"])


def combo_dish_row() -> R:
    def build(r: R):
        for i, (x, c) in enumerate(((-0.7, "#9aa0a4"), (0, "#e2e0d8"), (0.7, "#9aa0a4"))):
            merge(r, frag_dish_offset(c), (x, 0, 0), yaw=90)
    return _combo(
        "rooftop.combo.dish.row3", "Dish Row (3 on Parapet)",
        "Three dishes on one parapet stretch — three tenants, one wall.",
        "class:detail", build, ["rooftop", "combo", "dish", "tv"])


def combo_dish_wire() -> R:
    def build(r: R):
        merge(r, frag_dish_offset("#9aa0a4"), (0, 0, 0))
        merge(r, frag_wire_run([[0.1, 0.6, 0], [0.6, 0.5, 0.2], [0.6, 0.05, 0.3]]), (0, 0, 0))
    return _combo(
        "rooftop.combo.dish.wire", "Dish with Cable Run",
        "Dish + coax running down the wall to the junction box.",
        "class:default", build, ["rooftop", "combo", "dish", "cable", "tv"])


# ---------------------------------------------------------------- appliance pairings

def combo_cooler_bucket() -> R:
    def build(r: R):
        merge(r, frag_cooler("#8a8f94"), (-0.35, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.45, 0, 0.1))
    return _combo(
        "rooftop.combo.cooler.bucket", "Desert Cooler + Fill Bucket",
        "Cooler with its fill bucket — the daily 3-bucket routine.",
        "class:default", build, ["rooftop", "combo", "cooler", "bucket", "hvac"])


def combo_cooler_tank_feed() -> R:
    def build(r: R):
        merge(r, frag_cooler("#8a8f94", stand_h=0.4), (0.4, 0, 0))
        merge(r, frag_tank("500"), (-0.85, 0, 0), yaw=90)
    return _combo(
        "rooftop.combo.cooler.tank", "Cooler Fed by 500 L Tank",
        "Cooler on a stand gravity-fed from the 500L tank — the plumbed-in "
        "summer setup.", "class:detail", build,
        ["rooftop", "combo", "cooler", "tank", "hvac", "water"])


def combo_ac_stabilizer() -> R:
    def build(r: R):
        merge(r, frag_ac(0.87, "#d8d4cc"), (-0.3, 0, 0))
        # wall stabilizer (built inline)
        ms = r.mat(m_rust())
        mc = r.mat(m_paint_worn("#2e5e3a", 0.5, 0.6))
        r.cyl(0.16, 0.16, 0.35, [0.75, 1.5, 0], mc, seg=9, rot=[0, 0, 90])
        r.box(0.08, 0.12, 0.16, [0.75, 1.62, -0.16], mc)
        r.tube([[0.75, 1.35, 0], [0.75, 0.9, 0]], 0.012, ms, seg=4)
    return _combo(
        "rooftop.combo.ac.stabilizer", "AC Outdoor + Voltage Stabilizer",
        "AC unit + cylinder stabilizer on the wall + conduit — the old-school "
        "voltage protection pair.", "class:detail", build,
        ["rooftop", "combo", "ac", "stabilizer", "power", "hvac"])


def combo_ac_pair_drip() -> R:
    def build(r: R):
        merge(r, frag_ac(0.87, "#d8d4cc"), (-0.55, 0, 0))
        merge(r, frag_ac(0.87, "#e8e6e0"), (0.55, 0, 0))
        # shared drip pipe to drain
        ms = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
        r.tube([[0.55, 0.3, 0.2], [0.55, 0.05, 0.4], [0.85, 0.03, 0.45]], 0.01, ms, seg=4)
    return _combo(
        "rooftop.combo.ac.drip", "Twin AC Units with Drip Run",
        "Two AC units with a shared drip pipe to the floor drain — the wet "
        "corner every terrace has.", "class:detail", build,
        ["rooftop", "combo", "ac", "hvac", "plumbing"])


def combo_gen_fuel() -> R:
    def build(r: R):
        # small genset + fuel drum
        mf = r.mat(m_paint_worn("#2b57a5", 0.5, 0.5))
        md = r.mat(m_dark("#1f2124"))
        mt = r.mat({"color": "#c8ccd0", "roughness": 0.4, "metalness": 0.9})
        r.box(0.4, 0.28, 0.3, [-0.5, 0.24, 0], mf)
        r.cyl(0.08, 0.08, 0.22, [-0.45, 0.24, 0.18], md, seg=7, rot=[0, 90, 0])
        r.cyl(0.035, 0.035, 0.14, [-0.72, 0.36, 0], mt, seg=5, rot=[0, 0, 90])
        # fuel drum
        md2 = r.mat(m_paint_worn("#1c3a5e", 0.5, 0.4))
        prof = [[0, 0], [0.28, 0.002], [0.29, 0.15], [0.27, 0.35], [0.29, 0.55],
                [0.27, 0.75], [0.28, 0.88], [0.24, 0.9], [0.0, 0.901]]
        r.lathe(prof, [0.5, 0, 0], md2, seg=9)
        r.lod1([
            {"op": "box", "size": [0.42, 0.44, 0.34], "pos": [-0.5, 0.24, 0], "mat": mf},
            {"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0.5, 0.45, 0], "seg": 6, "mat": md2},
        ])
        r.lod2([
            {"op": "box", "size": [0.44, 0.46, 0.36], "pos": [-0.5, 0.24, 0], "mat": mf},
            {"op": "cyl", "size": [0.285, 0.28, 0.9], "pos": [0.5, 0.45, 0], "seg": 4, "mat": md2},
        ])
    return _combo(
        "rooftop.combo.gen.fuel", "Genset with Fuel Drum",
        "1.5kVA genset + 200L diesel drum beside it — load-shedding corner.",
        "class:detail", build, ["rooftop", "combo", "generator", "fuel", "power"])


def combo_pump_pipes() -> R:
    def build(r: R):
        merge(r, frag_pump(), (-0.5, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.4, 0, 0.1))
    return _combo(
        "rooftop.combo.pump.bucket", "Pump Set + Bucket",
        "Pump + bucket + the foot-valve string — the water lifting kit.",
        "class:default", build, ["rooftop", "combo", "pump", "bucket", "water"])


# ---------------------------------------------------------------- life pairings

def combo_clothesline_pots() -> R:
    def build(r: R):
        merge(r, frag_clothesline(2, 3.0), (0, 0, -0.3))
        merge(r, frag_pots(3), (0.6, 0, 0.5), yaw=90)
    return _combo(
        "rooftop.combo.clothesline.pots", "Clothesline with Pot Row",
        "Laundry line + pots lined under it (they get watered by the drip).",
        "class:detail", build, ["rooftop", "combo", "clothesline", "pot", "laundry"])


def combo_pots_stool() -> R:
    def build(r: R):
        merge(r, frag_pots(3), (-0.3, 0, 0))
        merge(r, frag_stool(), (0.45, 0, 0.15))
    return _combo(
        "rooftop.combo.pots.stool", "Pot Cluster with Stool",
        "Pots + the gardener's stool — evening terrace gardening corner.",
        "class:detail", build, ["rooftop", "combo", "pot", "stool", "terrace"])


def combo_drying_bucket() -> R:
    def build(r: R):
        merge(r, frag_bucket("#c8412c"), (-0.3, 0, 0))
        merge(r, frag_bucket("#2b57a5"), (0.05, 0, 0.15))
        merge(r, frag_bucket("#2e5e3a"), (0.4, 0, -0.05))
    return _combo(
        "rooftop.combo.buckets3", "Bucket Trio (Wash Station)",
        "Three buckets + mugs — the clothes-washing station.",
        "class:detail", build, ["rooftop", "combo", "bucket", "washing", "water"])


def combo_solar_dish() -> R:
    def build(r: R):
        merge(r, frag_solar_array(2, 1, "rooftop/solar_mono_a", "#d8d8dc"), (0.4, 0, 0))
        merge(r, frag_dish_offset("#9aa0a4"), (-0.9, 0, 0.5), yaw=140)
    return _combo(
        "rooftop.combo.solar.dish", "Solar Array + Dish",
        "Solar array + dish sharing the south corner — power and TV in one "
        "field.", "class:detail", build,
        ["rooftop", "combo", "solar", "dish", "power", "tv"])


def combo_etc_dish() -> R:
    def build(r: R):
        merge(r, frag_etc(14, 1.2), (-0.5, 0, 0))
        merge(r, frag_dish_offset("#e2e0d8"), (0.9, 0, 0.4), yaw=-60)
    return _combo(
        "rooftop.combo.etc.dish", "ETC Heater + Dish",
        "Water heater + dish — hot water and hot news, same corner.",
        "class:detail", build, ["rooftop", "combo", "solar", "dish", "water", "tv"])


def combo_booster_ac() -> R:
    def build(r: R):
        merge(r, frag_booster(), (-0.6, 0, 0))
        merge(r, frag_ac(0.87, "#d8d4cc"), (0.5, 0, 0))
    return _combo(
        "rooftop.combo.booster.ac", "Booster + AC Outdoor",
        "Signal booster pole + AC unit — power and connectivity, the modern "
        "pair.", "class:default", build,
        ["rooftop", "combo", "booster", "ac", "tv", "hvac"])


def combo_mast_pots() -> R:
    def build(r: R):
        merge(r, frag_mast_bamboo(3.2, False), (0, 0, 0))
        merge(r, frag_pots(2), (0.8, 0, 0.4))
    return _combo(
        "rooftop.combo.mast.pots", "Dead Mast with Pots",
        "The retired mast reused as a plant support — pots tied to the bamboo. "
        "Very real repurposing.", "class:default", build,
        ["rooftop", "combo", "mast", "pot", "terrace"])


def combo_ac_cooler() -> R:
    def build(r: R):
        merge(r, frag_ac(0.87, "#d8d4cc"), (-0.55, 0, 0))
        merge(r, frag_cooler("#7a94a8"), (0.5, 0, 0))
    return _combo(
        "rooftop.combo.ac.cooler", "AC + Cooler Pair",
        "AC outdoor + desert cooler — the both-worlds household (AC at night, "
        "cooler all day).", "class:detail", build,
        ["rooftop", "combo", "ac", "cooler", "hvac"])


def combo_tank_mast() -> R:
    def build(r: R):
        merge(r, frag_tank("500"), (-0.6, 0, 0))
        merge(r, frag_mast_bamboo(3.4, True), (0.7, 0, 0))
    return _combo(
        "rooftop.combo.tank.mast", "Tank + TV Mast",
        "Tank with the TV mast guyed to its stand leg — real roofs just do this.",
        "class:detail", build, ["rooftop", "combo", "tank", "mast", "tv"])


def combo_dish_pump() -> R:
    def build(r: R):
        merge(r, frag_dish_offset("#9aa0a4"), (-0.6, 0, 0.2))
        merge(r, frag_pump(), (0.5, 0, 0))
    return _combo(
        "rooftop.combo.dish.pump", "Dish + Pump Set",
        "Dish + pump set sharing the corner bracket wall.",
        "class:default", build, ["rooftop", "combo", "dish", "pump", "tv", "water"])


def combo_etc_pots() -> R:
    def build(r: R):
        merge(r, frag_etc(14, 1.2), (0, 0, -0.3))
        merge(r, frag_pots(2), (0.9, 0, 0.5))
    return _combo(
        "rooftop.combo.etc.pots", "ETC Heater with Pot Cluster",
        "Water heater + pots — hot water and holy basil, the classic terrace pair.",
        "class:detail", build, ["rooftop", "combo", "solar", "pot", "terrace"])


def combo_solar_bucket() -> R:
    def build(r: R):
        merge(r, frag_solar_array(2, 1, "rooftop/solar_mono_a", "#d8d8dc"), (0.2, 0, 0))
        merge(r, frag_bucket("#c8412c"), (-0.9, 0, 0.4))
    return _combo(
        "rooftop.combo.solar.bucket", "Solar Array + Cleaning Bucket",
        "Array + the cleaning bucket (panels get wiped every morning).",
        "class:default", build, ["rooftop", "combo", "solar", "bucket", "power"])


def combo_stool_pots_wire() -> R:
    def build(r: R):
        merge(r, frag_stool(), (-0.4, 0, 0))
        merge(r, frag_pots(2), (0.35, 0, 0.1))
        merge(r, frag_wire_run([[-0.4, 0.3, 0], [0.2, 1.0, 0], [0.9, 1.0, 0.1]]), (0, 0, 0))
    return _combo(
        "rooftop.combo.stool.pots.wire", "Gardening Corner with Wire Run",
        "Stool + pots + the wire that feeds the pump — the full terrace garden "
        "corner.", "class:default", build,
        ["rooftop", "combo", "pot", "stool", "cable", "terrace"])


# add the standard tank colour variants where a tank fragment is present
_TANKY = [combo_tank_dish, combo_tank_two_dish, combo_tank_stand_dish,
          combo_tank_bucket, combo_tank_solar, combo_tank_etc, combo_tank_pump,
          combo_tank_pair_plumbing, combo_tank_drums, combo_cooler_tank_feed,
          combo_tank_mast]


def main() -> int:
    n = 0
    fns = [combo_tank_dish, combo_tank_two_dish, combo_tank_stand_dish,
           combo_tank_bucket, combo_tank_solar, combo_tank_etc, combo_tank_pump,
           combo_tank_pair_plumbing, combo_tank_drums,
           combo_mast_dish_booster, combo_mast_two_dish, combo_dish_row,
           combo_dish_wire,
           combo_cooler_bucket, combo_cooler_tank_feed, combo_ac_stabilizer,
           combo_ac_pair_drip, combo_gen_fuel, combo_pump_pipes,
           combo_clothesline_pots, combo_pots_stool, combo_drying_bucket,
           combo_solar_dish, combo_etc_dish, combo_booster_ac, combo_mast_pots,
           combo_ac_cooler, combo_tank_mast, combo_dish_pump, combo_etc_pots,
           combo_solar_bucket, combo_stool_pots_wire]
    for fn in fns:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"combo family: {n}/{len(fns)} objects")
    return n


if __name__ == "__main__":
    main()
