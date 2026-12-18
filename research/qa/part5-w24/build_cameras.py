#!/usr/bin/env python3
"""Generate the permanent fixed camera grid for Zone z29 (Sanganer & Airport South).
Produces research/qa/part5-w24/cameras.json with:
  - 46 base cameras x 3 ToDs (10, 17.5, 21.5) = 138 base shots
  - 12 detail closeups (wall-base, kerb/road, ground, signage, night window, street light pool,
    power lines, market goods, rooftop life, worst-spot fix, Sanganer block-print, airport corridor)
  - 10 Part-4 debt in-situ closeups (kitchen_bath x4, micro_details x3, market x3)
  - 4 skyline frames from outside z29 rect looking IN
Total = 164 distinct camera shots.
All altitudes are computed from exact groundMeshHeightAt(x, z) + agl so no camera spawns underground.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from grade_z29 import ground_mesh_height_at

# Base cameras: (id, category, x, z, agl, heading, pitch, desc, before_pair)
BASE_CAMS = [
    # --- 16 Street-level bazaar / craft / arterial views across all 15 chunks ---
    ("st01_c5_17_station_rd",     "street", -1820, 2940, 3.2,  95, -5, "c5_17 Station Road transit & craft workshops", True),
    ("st02_c5_17_hasanpura_n",    "street", -1740, 3110, 3.0, 185, -5, "c5_17 Hasanpura north craft karkhana lane", False),
    ("st03_c5_18_hasanpura_core", "street", -1810, 3380, 3.0,  20, -6, "c5_18 Hasanpura Road block-print craft street", True),
    ("st04_c5_18_dye_yard",       "street", -1690, 3490, 2.8, 260, -5, "c5_18 Sanganer cloth-drying & dye-drum lane", False),
    ("st05_c5_19_tulsi_setu",     "street", -1780, 3760, 4.0, 130, -6, "c5_19 Acharya Shri Tulsi Setu airport approach", True),
    ("st06_c5_19_jacob_rd",       "street", -1880, 3860, 3.0,  60, -5, "c5_19 Jacob Road residential-commuter edge", False),
    ("st07_c6_17_mi_west",        "street", -1420, 2960, 3.2,  90, -5, "c6_17 MI Road west arcade & transit hotels", False),
    ("st08_c6_18_sanjay_marg",    "street", -1410, 3390, 3.0, 175, -5, "c6_18 Sanjay Marg craft mohalla & awnings", False),
    ("st09_c6_19_ajmer_med",      "street", -1440, 3750, 3.2, 105, -5, "c6_19 Ajmer Road medical strip & bus shelter", False),
    ("st10_c7_17_mi_bazaar",      "street", -1010, 2990, 3.2,  85, -5, "c7_17 Mirza Ismail Road heritage bazaar spine", True),
    ("st11_c7_17_church_rd",      "street",  -940, 3120, 3.0, 175, -5, "c7_17 Church Road shophouse corridor", False),
    ("st12_c7_18_somani_marg",    "street", -1070, 3420, 3.0, 145, -5, "c7_18 Harikisan Somani Marg print karkhana street", False),
    ("st13_c7_19_prithviraj_w",   "street", -1020, 3810, 3.2,  90, -5, "c7_19 Prithviraj Road leafy C-Scheme avenue", False),
    ("st14_c8_17_chameliwala",    "street",  -580, 2980, 3.0, 110, -5, "c8_17 Chameliwala Market silver & textile lane", True),
    ("st15_c8_19_subhash_marg",   "street",  -560, 3780, 3.2,  10, -5, "c8_19 Subhash Marg walled bungalows & shade", False),
    ("st16_c9_17_mi_east",        "street",  -220, 2960, 3.2, 265, -5, "c9_17 MI Road east pink colonnades & shops", False),
    ("st17_c9_18_lajpat_marg",    "street",  -240, 3420, 3.0, 190, -5, "c9_18 Lajpat Marg C-Scheme bungalow street", False),
    ("st18_c9_19_sarojini_marg",  "street",  -210, 3790, 3.2, 275, -5, "c9_19 Sarojini Marg southern airport fringe", False),

    # --- 8 Hero landmark / setpiece views (all 5 heroes covered) ---
    ("lm01_amrapali_front",       "landmark", -615, 3238, 3.5, 180, -4, "c8_18 Amrapali Museum north ceremonial pol frontage", True),
    ("lm02_amrapali_angle",       "landmark", -585, 3250, 4.5, 240, -6, "c8_18 Amrapali Museum 3/4 view & Ashok Marg", False),
    ("lm03_sagar_lake_ghat",      "landmark", -996, 3578, 3.5,   0, -7, "c7_18 Sagar Lake Ghat stepped kund & chhatris", True),
    ("lm04_sagar_ghat_east",      "landmark", -962, 3545, 3.2, 270, -5, "c7_18 Sagar Lake Ghat aarti yard & drying lines", False),
    ("lm05_real_connect_church",  "landmark", -945, 3349, 3.5,  90, -5, "c7_18 Real Connect Church sanctuary & courtyard", True),
    ("lm06_full_gospel_church",   "landmark",  -75, 3122, 3.5, 155, -5, "c9_17 Full Gospel Church forecourt & walls", False),
    ("lm07_sevyam_hospital",      "landmark",-1348, 3678, 3.8, 180, -5, "c6_19 Sevyam Dr BRC Hospital & 108 ambulance bay", True),
    ("lm08_ahinsa_circle",        "landmark", -200, 3245, 4.5,   0, -7, "c9_18 Ahinsa Circle roundabout chhatri & high-mast", False),

    # --- 6 Major intersections ---
    ("ix01_panch_batti",          "intersection", -660, 3040, 4.5, 120, -8, "c8_17 Panch Batti MI Road x Sansar Chandra junction", False),
    ("ix02_khasa_kothi",          "intersection",-1650, 2970, 5.0, 220, -8, "c5_17 Khasa Kothi Flyover & Station Road junction", False),
    ("ix03_ajmer_sardar",         "intersection",-1240, 3570, 4.5,  45, -8, "c6_18/c7_18 Ajmer Road & Sardar Patel junction", False),
    ("ix04_ashok_sardar",         "intersection", -690, 3340, 4.2, 135, -7, "c8_18 Ashok Marg x Sardar Patel intersection", False),
    ("ix05_prithviraj_subhash",   "intersection", -510, 3840, 4.0, 300, -7, "c8_19 Prithviraj Road x Subhash Marg junction", False),
    ("ix06_airport_south_gate",   "intersection",-1540, 3910, 4.2,  85, -6, "c6_19 Airport South approach corridor & gantry", True),

    # --- 5 Rooftop / terrace elevated views ---
    ("rt01_sanganer_roofs",       "rooftop", -1760, 3340, 18.0, 125, -18, "c5_18 Rooftop view over Sanganer karkhana gantries", False),
    ("rt02_mi_road_spine",        "rooftop",  -880, 2960, 20.0,  90, -16, "c7_17 Rooftop terrace along MI Road pink arcades", False),
    ("rt03_cscheme_canopy",       "rooftop",  -720, 3680, 19.0, 140, -18, "c8_19 Rooftop view over C-Scheme bungalow canopy", False),
    ("rt04_hospital_campus",      "rooftop", -1390, 3660, 18.0, 145, -18, "c6_19 Elevated view over Sevyam Hospital & Ajmer Rd", False),
    ("rt05_chameli_east",         "rooftop",  -310, 3050, 20.0, 240, -16, "c9_17 Elevated view over Chameliwala & Ahinsa", False),

    # --- 4 Ground-level contact / road grade closeups (across ToDs) ---
    ("gr01_road_kerb_c5_18",      "ground",  -1805, 3370, 1.4,  30, -16, "c5_18 Ground-level kerb, footpath & road slab contact", False),
    ("gr02_road_kerb_c7_17",      "ground",  -1005, 2995, 1.4,  88, -15, "c7_17 MI Road asphalt, pink kerb & paver apron", False),
    ("gr03_wall_base_c8_19",      "ground",   -580, 3760, 1.4, 210, -14, "c8_19 Bungalow compound wall-base ground contact", False),
    ("gr04_airport_fence_c6_19",  "ground",  -1520, 3915, 1.6,  90, -12, "c6_19 Airport approach perimeter fence & shoulder", False),

    # --- 3 Water / garden / yard views ---
    ("wy01_sagar_kund_water",     "water_yard", -996, 3558, 2.2,   0, -14, "c7_18 Sagar Lake kund water surface & ghat steps", False),
    ("wy02_amrapali_garden",      "water_yard", -625, 3252, 2.2, 145, -10, "c8_18 Amrapali Museum bougainvillea & sandstone garden", False),
    ("wy03_karkhana_courtyard",   "water_yard",-1840, 3420, 2.2, 110, -10, "c5_18 Sanganer block-printing workshop drying yard", False),

    # --- 2 Territory-edge skylines looking IN ---
    ("sk01_west_edge_in",         "skyline", -1980, 3400, 42.0,  90, -14, "West border (x=-1980) looking east across z29", False),
    ("sk02_south_edge_in",        "skyline", -1000, 3985, 45.0,   0, -14, "South border (z=3985) looking north into z29", False),
]

# 12 dedicated closeups (single ToD chosen for best inspection)
CLOSEUPS = [
    ("cu01_wall_base_contact",    "closeup",  -620, 3255, 1.2, 175, -18, 10.0, "Wall-base earth contact at Amrapali compound"),
    ("cu02_kerb_road_seam",       "closeup", -1415, 3385, 1.1, 180, -22, 10.0, "Kerb-to-road seam on Sanjay Marg c6_18"),
    ("cu03_ground_material",      "closeup",  -990, 3560, 1.3, 330, -24, 10.0, "Ground material & Kota stone paving at Sagar Ghat"),
    ("cu04_shopfront_signage",    "closeup",  -590, 2975, 2.3, 105,  -4, 17.5, "Chameliwala Market shopfront signage & awnings"),
    ("cu05_night_window_wall",    "closeup",  -615, 3242, 3.2, 180,   2, 21.5, "Night window glow on Amrapali & Ashok Marg facades"),
    ("cu06_streetlight_pool",     "closeup", -1010, 2990, 2.5,  85, -12, 21.5, "Night warm sodium/heritage street-light pools on MI Road"),
    ("cu07_power_lines",          "closeup", -1795, 3385, 5.5,  45,   8, 17.5, "Overhead PCC poles & drop wires in Hasanpura c5_18"),
    ("cu08_market_goods",         "closeup",  -575, 2985, 1.8, 130, -12, 10.0, "Bazaar market goods, bangle & chai carts in c8_17"),
    ("cu09_rooftop_life",         "closeup", -1765, 3355, 12.5, 110, -15, 17.5, "Sanganer rooftop cloth-drying gantries & water tanks"),
    ("cu10_worst_spot_fixed",     "closeup", -1315, 3175, 2.0, 220, -12, 10.0, "Worst V0.21 burial/overlap spot in c6_17 fixed"),
    ("cu11_sanganer_blockprint",  "closeup", -1825, 3395, 1.8, 120, -12, 10.0, "Sanganer bespoke block-print table, paper rack & indigo vats"),
    ("cu12_airport_corridor_night","closeup",-1540, 3915, 3.5,  85,  -4, 21.5, "Airport approach gantry, security fence & LED corridor night"),
]

# 10 Part-4 in-situ debt closeups (kitchen_bath x4, micro_details x3, market x3)
DEBT_CLOSEUPS = [
    ("debt01_kb_dye_drums_c5_17", "debt_kitchen_bath", -1850, 2920, 1.6, 140, -15, 10.0, "Part-4 debt: kitchen_bath 200L dye drums in c5_17"),
    ("debt02_kb_dye_drums_c5_18", "debt_kitchen_bath", -1815, 3390, 1.6,  60, -15, 17.5, "Part-4 debt: kitchen_bath open dye vats in c5_18"),
    ("debt03_kb_drums_c6_18",     "debt_kitchen_bath", -1395, 3485, 1.6, 110, -15, 10.0, "Part-4 debt: kitchen_bath blue drums in c6_18"),
    ("debt04_kb_drums_c7_18",     "debt_kitchen_bath", -1010, 3530, 1.6, 200, -15, 17.5, "Part-4 debt: kitchen_bath washing drums near Sagar Ghat"),
    ("debt05_md_wear_c5_18",      "debt_micro_details",-1805, 3385, 1.4,  45, -18, 10.0, "Part-4 debt: micro_details lived-in wear in Hasanpura c5_18"),
    ("debt06_md_wear_c8_17",      "debt_micro_details", -585, 2985, 1.4, 120, -18, 17.5, "Part-4 debt: micro_details bazaar curb scatter in c8_17"),
    ("debt07_md_wear_c6_19",      "debt_micro_details",-1340, 3690, 1.4, 175, -18, 10.0, "Part-4 debt: micro_details hospital frontage wear in c6_19"),
    ("debt08_mkt_chai_c5_18",     "debt_market",       -1670, 3265, 1.8,  90, -10, 17.5, "Part-4 debt: market chai tapri & snacks in c5_18"),
    ("debt09_mkt_jalebi_c6_17",   "debt_market",       -1580, 3060, 1.8, 180, -10, 21.5, "Part-4 debt: market jalebi & paan carts night in c6_17"),
    ("debt10_mkt_bazaar_c9_17",   "debt_market",        -215, 2965, 1.8, 260, -10, 10.0, "Part-4 debt: market bangle & fruit thelas in c9_17"),
]

# 4 external skylines from outside z29 rect looking IN
SKYLINES = [
    ("sky01_north_outside_day",   "skyline_ext", -1000, 2680, 52.0, 180, -12, 10.0, "Outside north border (z=2680) looking south into z29 (day)"),
    ("sky02_east_outside_golden", "skyline_ext",   140, 3350, 52.0, 270, -12, 17.5, "Outside east border (x=+140) looking west into z29 (golden)"),
    ("sky03_west_outside_night",  "skyline_ext", -2140, 3450, 50.0,  90, -12, 21.5, "Outside west border (x=-2140) looking east into z29 (night)"),
    ("sky04_south_outside_golden","skyline_ext",  -900, 4120, 55.0,   0, -12, 17.5, "Outside south border (z=4120) looking north into z29 (golden)"),
]

def main():
    cameras = []
    # Base cameras (each renders 3 ToDs: day=10, golden=17.5, night=21.5)
    for cid, cat, x, z, agl, hdg, pitch, desc, before_pair in BASE_CAMS:
        gm = ground_mesh_height_at(x, z)
        cameras.append({
            "id": cid,
            "category": cat,
            "x": x,
            "z": z,
            "alt": round(gm + agl, 2),
            "agl": agl,
            "heading": hdg,
            "pitch": pitch,
            "tods": [10.0, 17.5, 21.5],
            "rd": 550 if cat in ("skyline", "rooftop") else 420,
            "desc": desc,
            "before_pair": before_pair,
        })
    for cid, cat, x, z, agl, hdg, pitch, tod, desc in CLOSEUPS + DEBT_CLOSEUPS + SKYLINES:
        gm = ground_mesh_height_at(x, z)
        cameras.append({
            "id": cid,
            "category": cat,
            "x": x,
            "z": z,
            "alt": round(gm + agl, 2),
            "agl": agl,
            "heading": hdg,
            "pitch": pitch,
            "tods": [tod],
            "rd": 650 if cat == "skyline_ext" else 360,
            "desc": desc,
            "before_pair": False,
        })
    out = Path(__file__).parent / "cameras.json"
    with open(out, "w") as f:
        json.dump(cameras, f, indent=2)
    total_shots = sum(len(c["tods"]) for c in cameras)
    day_n = sum(1 for c in cameras for t in c["tods"] if t == 10.0)
    gold_n = sum(1 for c in cameras for t in c["tods"] if t == 17.5)
    night_n = sum(1 for c in cameras for t in c["tods"] if t == 21.5)
    bp_n = sum(1 for c in cameras if c.get("before_pair"))
    print(f"Wrote {out}: {len(cameras)} camera positions -> {total_shots} total distinct shots (day={day_n}, golden={gold_n}, night={night_n}, before_pairs={bp_n})")

if __name__ == "__main__":
    main()
