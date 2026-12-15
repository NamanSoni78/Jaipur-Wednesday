#!/usr/bin/env python3
"""Generate terrain-anchored camera definitions for Part 5 W2 (z02 + z06)."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_w2 import Heightfield, HEIGHTMAP_PATH

hf = Heightfield(HEIGHTMAP_PATH)

def cam(cid, group, zone, chunk, x, z, eye_h, heading, pitch, tods, tags, before=False, desc=""):
    g = hf.ground(x, z)
    return {
        "id": cid,
        "group": group,
        "zone": zone,
        "chunk": chunk,
        "x": round(x, 2),
        "y": round(g + eye_h, 2),
        "z": round(z, 2),
        "groundY": round(g, 2),
        "eyeH": eye_h,
        "heading": heading,
        "pitch": pitch,
        "tods": tods,
        "tags": tags,
        "before": before,
        "desc": desc,
    }

def look_at(x, z, tx, tz, eye_h=2.2, target_h=1.5):
    dx = tx - x
    dz = tz - z
    # Three.js camera looks down -Z when heading=0, +X when heading=90 (rotY = -headingDeg)
    # Wait: in engine.ts: camera.rotation.y = degToRad(-headingDeg).
    # Forward vector for rotY = -h is (sin(h), 0, -cos(h)).
    heading = math.degrees(math.atan2(dx, -dz)) % 360.0
    dist = max(0.1, math.hypot(dx, dz))
    gy = hf.ground(x, z) + eye_h
    ty = hf.ground(tx, tz) + target_h
    pitch = math.degrees(math.atan2(ty - gy, dist))
    return round(heading, 1), round(max(-65.0, min(45.0, pitch)), 1)

def aimed(cid, group, zone, chunk, x, z, tx, tz, eye_h, target_h, tods, tags, before=False, desc=""):
    h, p = look_at(x, z, tx, tz, eye_h, target_h)
    return cam(cid, group, zone, chunk, x, z, eye_h, h, p, tods, tags, before, desc)

cameras = []

# === GROUP 1: z02 c5_0..c5_2 Western Trailhead & Hanuman Shrine ===
cameras += [
    aimed("z02_c5_0_cairn", "g01_z02_west", "z02", "c5_0", -1968, -3775, -1982, -3788, 2.5, 1.5, ["day", "golden", "night"], ["landmark", "z02"], False, "NW Escarpment Shepherd Watch-Cairn"),
    aimed("z02_c5_1_trail", "g01_z02_west", "z02", "c5_1", -1962, -3270, -1978, -3250, 2.2, 0.8, ["day", "golden", "night"], ["road", "ground", "z02"], True, "c5_1 Western Forest Trail & Embankment"),
    aimed("z02_c5_2_shrine", "g01_z02_west", "z02", "c5_2", -1956, -3105, -1972, -3120, 2.2, 1.8, ["day", "golden", "night"], ["hero", "shrine", "z02"], True, "c5_2 Trailhead Hanuman Shrine & Pilgrim Glade"),
    aimed("z02_c5_2_road_cu", "g01_z02_west", "z02", "c5_2", -1976, -3150, -1982, -3170, 1.8, 0.2, ["golden", "night"], ["closeup", "ground", "road", "z02"], False, "c5_2 Trailhead Road Kerb & Retaining Wall Closeup"),
    aimed("z02_c5_2_market_cu", "g01_z02_west", "z02", "c5_2", -1961, -3114, -1966, -3121, 1.7, 1.0, ["day"], ["closeup", "debt_market", "z02"], False, "c5_2 Trailhead Prasad & Chai Stall (market debt closeup)"),
]

# === GROUP 2: z02 c6_0..c6_2 Peepal Saddle & Leopard Ravine ===
cameras += [
    aimed("z02_c6_0_cairn", "g02_z02_midwest", "z02", "c6_0", -1242, -3692, -1255, -3708, 2.5, 1.2, ["day", "golden", "night"], ["landmark", "z02"], False, "c6_0 Fire-Watch Cairn & Salt-Lick Clearing"),
    aimed("z02_c6_1_peepal", "g02_z02_midwest", "z02", "c6_1", -1332, -3532, -1346, -3548, 2.4, 2.0, ["day", "golden", "night"], ["hero", "shrine", "z02"], True, "c6_1 Sacred Peepal Saddle & Pilgrim Rest"),
    aimed("z02_c6_1_plinth_cu", "g02_z02_midwest", "z02", "c6_1", -1338, -3540, -1346, -3548, 1.6, 0.8, ["golden", "night"], ["closeup", "ground", "wall", "z02"], False, "c6_1 Peepal Saddle Plinth & Diya Pool Closeup"),
    aimed("z02_c6_2_ravine", "g02_z02_midwest", "z02", "c6_2", -1392, -3002, -1410, -3018, 3.0, 1.0, ["day", "golden", "night"], ["forest", "ravine", "z02"], False, "c6_2 Leopard Den Overhang & Monsoon Chute"),
]

# === GROUP 3: z02 c7_0..c7_2 North Ridge Chowki & Fire-Line ===
cameras += [
    aimed("z02_c7_0_chowki", "g03_z02_center", "z02", "c7_0", -1000, -3744, -1018, -3762, 2.5, 1.8, ["day", "golden", "night"], ["hero", "compound", "z02"], True, "c7_0 Rajasthan Forest Dept North Ridge Chowki"),
    aimed("z02_c7_0_wall_cu", "g03_z02_center", "z02", "c7_0", -1004, -3754, -1016, -3761, 1.7, 1.0, ["golden", "night"], ["closeup", "wall", "ground", "z02"], False, "c7_0 North Chowki Compound Wall & Gate Closeup"),
    aimed("z02_c7_0_kb_cu", "g03_z02_center", "z02", "c7_0", -1012, -3757, -1018, -3762, 1.6, 0.9, ["day"], ["closeup", "debt_kitchen_bath", "z02"], False, "c7_0 North Chowki Ranger Mess & Wash (kitchen_bath debt closeup)"),
    aimed("z02_c7_0_micro_cu", "g03_z02_center", "z02", "c7_0", -1009, -3752, -1015, -3758, 1.5, 0.6, ["day"], ["closeup", "debt_micro_details", "z02"], False, "c7_0 North Chowki Utility & Debris (micro_details debt closeup)"),
    aimed("z02_c7_1_fireline", "g03_z02_center", "z02", "c7_1", -1004, -3430, -1018, -3446, 2.6, 1.0, ["day", "golden", "night"], ["forest", "fireline", "z02"], False, "c7_1 Fire-Line Fork Milestone & Clearing"),
    aimed("z02_c7_2_checkdam", "g03_z02_center", "z02", "c7_2", -814, -2998, -828, -3012, 2.5, 0.8, ["day", "golden", "night"], ["ravine", "z02"], False, "c7_2 Check-Dam & Creekside Sacred Tree Crossing"),
]

# === GROUP 4: z02 c8_0..c8_2 Hathni-Kund Nullah & Ravine Shrines ===
cameras += [
    aimed("z02_c8_0_shiva", "g04_z02_mideast", "z02", "c8_0", -432, -3820, -448, -3835, 2.4, 1.8, ["day", "golden", "night"], ["hero", "shrine", "z02"], True, "c8_0 Nullah Shiva & Nandi Shrine Courtyard"),
    aimed("z02_c8_0_plinth_cu", "g04_z02_mideast", "z02", "c8_0", -438, -3828, -448, -3835, 1.6, 0.8, ["golden", "night"], ["closeup", "ground", "wall", "z02"], False, "c8_0 Shiva Shrine Jagati Steps & Retaining Plinth Closeup"),
    aimed("z02_c8_0_market_cu", "g04_z02_mideast", "z02", "c8_0", -436, -3824, -443, -3830, 1.6, 0.9, ["day"], ["closeup", "debt_market", "z02"], False, "c8_0 Nullah Shrine Prasad Table (market debt closeup)"),
    aimed("z02_c8_1_ravine", "g04_z02_mideast", "z02", "c8_1", -545, -3540, -558, -3554, 2.4, 1.0, ["day", "golden", "night"], ["forest", "ravine", "z02"], False, "c8_1 Hathni-Kund Pilgrim Ravine Waystation"),
    aimed("z02_c8_2_spring", "g04_z02_mideast", "z02", "c8_2", -734, -2938, -752, -2948, 2.2, 1.4, ["day", "golden", "night"], ["hero", "shrine", "z02"], False, "c8_2 Hathni-Kund Spring Basin & Shrine"),
    aimed("z02_c8_2_micro_cu", "g04_z02_mideast", "z02", "c8_2", -742, -2942, -750, -2948, 1.5, 0.6, ["day"], ["closeup", "debt_micro_details", "z02"], False, "c8_2 Spring Shrine Stone Drain & Offerings (micro_details debt closeup)"),
]

# === GROUP 5: z02 c9_0..c9_2 Shikargah Royal Hunting Pavilion ===
cameras += [
    aimed("z02_c9_0_spur", "g05_z02_east", "z02", "c9_0", -35, -3945, -18, -3962, 2.8, 1.6, ["day", "golden", "night"], ["heritage", "wall", "z02"], False, "c9_0 Kacchawa Royal Hunting Boundary Spur"),
    aimed("z02_c9_1_ridge", "g05_z02_east", "z02", "c9_1", -48, -3358, -32, -3370, 2.8, 1.2, ["day", "golden", "night"], ["forest", "ridge", "z02"], False, "c9_1 Shikargah Approach Ridge"),
    aimed("z02_c9_2_shikargah", "g05_z02_east", "z02", "c9_2", -34, -2926, -54, -2948, 3.0, 2.5, ["day", "golden", "night"], ["hero", "heritage", "z02"], True, "c9_2 Kacchawa Shikargah Royal Hunting Pavilion"),
    aimed("z02_c9_2_bastion_cu", "g05_z02_east", "z02", "c9_2", -44, -2936, -54, -2948, 1.8, 1.2, ["golden", "night"], ["closeup", "wall", "ground", "z02"], False, "c9_2 Shikargah Bastion Plinth & Hunting Wall Closeup"),
    aimed("z02_c9_2_micro_cu", "g05_z02_east", "z02", "c9_2", -47, -2940, -54, -2947, 1.6, 0.7, ["day"], ["closeup", "debt_micro_details", "z02"], False, "c9_2 Shikargah Weathered Stonework & Lanterns (micro_details debt closeup)"),
]

# === GROUP 6: z06 c5_3..c5_5 Beed Papad Forest Chowki ===
cameras += [
    aimed("z06_c5_3_slope", "g06_z06_west", "z06", "c5_3", -1780, -2580, -1810, -2610, 3.0, 1.2, ["day", "golden", "night"], ["forest", "z06"], False, "c5_3 North Beed Papad Dhok Woodland Slope"),
    aimed("z06_c5_4_chowki", "g06_z06_west", "z06", "c5_4", -1914, -2106, -1938, -2129, 2.8, 2.0, ["day", "golden", "night"], ["hero", "compound", "z06"], True, "c5_4 Beed Papad West Forest Chowki Compound"),
    aimed("z06_c5_4_gate_cu", "g06_z06_west", "z06", "c5_4", -1924, -2116, -1938, -2129, 1.8, 1.2, ["golden", "night"], ["closeup", "wall", "ground", "z06"], False, "c5_4 Chowki Compound Gate, Wall & Solar Light Pool Closeup"),
    aimed("z06_c5_4_road_cu", "g06_z06_west", "z06", "c5_4", -1820, -2280, -1845, -2300, 1.9, 0.3, ["day", "golden"], ["closeup", "road", "ground", "z06"], False, "c5_4 Hathni Kund Trailhead Road & Kerb Grade Closeup"),
    aimed("z06_c5_4_kb_cu", "g06_z06_west", "z06", "c5_4", -1930, -2121, -1939, -2129, 1.6, 1.0, ["day"], ["closeup", "debt_kitchen_bath", "z06"], False, "c5_4 Chowki Ranger Kitchen & Bath Station (kitchen_bath debt closeup)"),
    aimed("z06_c5_4_market_cu", "g06_z06_west", "z06", "c5_4", -1922, -2119, -1931, -2126, 1.6, 1.0, ["day"], ["closeup", "debt_market", "z06"], False, "c5_4 Trailhead Ranger Chai & Water Kiosk (market debt closeup)"),
    aimed("z06_c5_5_foothill", "g06_z06_west", "z06", "c5_5", -1780, -1780, -1810, -1810, 3.0, 1.2, ["day", "golden", "night"], ["forest", "z06"], False, "c5_5 Southwest Foothill Scrub & Boulders"),
]

# === GROUP 7: z06 c6_3..c6_5 Hathni Kund Valley Ashram & Mid-Valley Trail ===
cameras += [
    aimed("z06_c6_3_ashram", "g07_z06_midwest", "z06", "c6_3", -1422, -2526, -1445, -2548, 2.8, 2.2, ["day", "golden", "night"], ["hero", "compound", "shrine", "z06"], True, "c6_3 Hathni Kund Valley Ashram & Mahadev Temple"),
    aimed("z06_c6_3_wall_cu", "g07_z06_midwest", "z06", "c6_3", -1430, -2535, -1444, -2547, 1.7, 1.1, ["golden", "night"], ["closeup", "wall", "ground", "z06"], False, "c6_3 Ashram Lime-White Compound Wall & Temple Steps Closeup"),
    aimed("z06_c6_3_kb_cu", "g07_z06_midwest", "z06", "c6_3", -1436, -2540, -1445, -2548, 1.6, 0.9, ["day"], ["closeup", "debt_kitchen_bath", "z06"], False, "c6_3 Ashram Bhandara Kitchen & Snan Ghat (kitchen_bath debt closeup)"),
    aimed("z06_c6_4_trail", "g07_z06_midwest", "z06", "c6_4", -1385, -2295, -1410, -2310, 2.2, 0.6, ["day", "golden", "night"], ["road", "ground", "z06"], True, "c6_4 Hathni Kund Mid-Valley Trekking Trail"),
    aimed("z06_c6_4_road_cu", "g07_z06_midwest", "z06", "c6_4", -1392, -2300, -1408, -2308, 1.7, 0.2, ["day", "golden"], ["closeup", "road", "ground", "z06"], False, "c6_4 Mid-Valley Trail Stone Pitching & Shoulder Closeup"),
    aimed("z06_c6_5_wash", "g07_z06_midwest", "z06", "c6_5", -1380, -1780, -1410, -1810, 3.0, 1.0, ["day", "golden", "night"], ["forest", "ravine", "z06"], False, "c6_5 Dry Monsoon Nalla Boulder Wash"),
]

# === GROUP 8: z06 c7_3..c7_5 Sadhu Shrine Clearing & Central Valley ===
cameras += [
    aimed("z06_c7_3_canopy", "g08_z06_center", "z06", "c7_3", -980, -2580, -1010, -2610, 3.5, 1.5, ["day", "golden", "night"], ["forest", "z06"], False, "c7_3 Dense Aravalli Dhok & Neem Valley Canopy"),
    aimed("z06_c7_4_sadhu", "g08_z06_center", "z06", "c7_4", -902, -2182, -918, -2198, 2.2, 1.6, ["day", "golden", "night"], ["hero", "shrine", "z06"], True, "c7_4 Wayside Sadhu Shrine Clearing"),
    aimed("z06_c7_4_shrine_cu", "g08_z06_center", "z06", "c7_4", -908, -2189, -918, -2197, 1.6, 0.8, ["golden", "night"], ["closeup", "ground", "shrine", "z06"], False, "c7_4 Sadhu Shrine Plinth, Dhuni & Diya Glow Closeup"),
    aimed("z06_c7_4_market_cu", "g08_z06_center", "z06", "c7_4", -906, -2186, -914, -2194, 1.6, 0.9, ["day"], ["closeup", "debt_market", "z06"], False, "c7_4 Sadhu Clearing Tea & Prasad Mat Stall (market debt closeup)"),
    aimed("z06_c7_4_kb_cu", "g08_z06_center", "z06", "c7_4", -910, -2190, -919, -2198, 1.5, 0.8, ["day"], ["closeup", "debt_kitchen_bath", "z06"], False, "c7_4 Sadhu Clearing Water Matka & Cooking Hearth (kitchen_bath debt closeup)"),
    aimed("z06_c7_5_ridge", "g08_z06_center", "z06", "c7_5", -980, -1780, -1010, -1810, 3.0, 1.2, ["day", "golden", "night"], ["forest", "ridge", "z06"], False, "c7_5 South Valley Ridge Fire-Line"),
]

# === GROUP 9: z06 c8_3..c8_5 Sikaar Oudi & Nahargarh West Watchtower ===
cameras += [
    aimed("z06_c8_3_sikaar", "g09_z06_mideast", "z06", "c8_3", -682, -2538, -700, -2555, 2.8, 2.2, ["day", "golden", "night"], ["hero", "heritage", "z06"], True, "c8_3 Sikaar Oudi Rajput Hunting Pavilion"),
    aimed("z06_c8_3_wall_cu", "g09_z06_mideast", "z06", "c8_3", -690, -2546, -700, -2555, 1.7, 1.1, ["golden", "night"], ["closeup", "wall", "ground", "z06"], False, "c8_3 Sikaar Oudi Ashlar Wall & Plinth Closeup"),
    aimed("z06_c8_4_switchback", "g09_z06_mideast", "z06", "c8_4", -680, -2060, -710, -2085, 2.5, 0.5, ["day", "golden", "night"], ["road", "ground", "z06"], False, "c8_4 Central Nahargarh Climb Switchbacks"),
    aimed("z06_c8_4_road_cu", "g09_z06_mideast", "z06", "c8_4", -692, -2070, -708, -2082, 1.7, 0.2, ["day", "golden"], ["closeup", "road", "ground", "z06"], False, "c8_4 Switchback Stepped Stone Trail & Retaining Wall Closeup"),
    aimed("z06_c8_5_watchtower", "g09_z06_mideast", "z06", "c8_5", -742, -1660, -762, -1680, 3.2, 2.5, ["day", "golden", "night"], ["hero", "heritage", "z06"], True, "c8_5 Fortified Nahargarh West Ridge Watchtower"),
    aimed("z06_c8_5_bastion_cu", "g09_z06_mideast", "z06", "c8_5", -750, -1668, -762, -1680, 1.8, 1.2, ["golden", "night"], ["closeup", "wall", "ground", "z06"], False, "c8_5 Watchtower Bastion, Merlons & Cannon Torchlight Closeup"),
    aimed("z06_c8_5_micro_cu", "g09_z06_mideast", "z06", "c8_5", -754, -1672, -762, -1680, 1.6, 0.7, ["day"], ["closeup", "debt_micro_details", "z06"], False, "c8_5 Watchtower Stonework Cracks & Utility Props (micro_details debt closeup)"),
]

# === GROUP 10: z06 c9_3..c9_5 Upper Plateau, Rest Hut & Trail-Fork Shrine Plaza ===
cameras += [
    aimed("z06_c9_3_plateau", "g10_z06_east", "z06", "c9_3", -180, -2580, -220, -2610, 3.5, 1.5, ["day", "golden", "night"], ["forest", "ridge", "z06"], False, "c9_3 Upper Nahargarh Rampart-View Plateau"),
    aimed("z06_c9_4_meditation", "g10_z06_east", "z06", "c9_4", -170, -2182, -183, -2195, 2.2, 1.2, ["day", "golden", "night"], ["landmark", "z06"], False, "c9_4 Upper Plateau Meditation Clearing"),
    aimed("z06_c9_5_plaza", "g10_z06_east", "z06", "c9_5", -294, -1868, -312, -1886, 2.6, 1.8, ["day", "golden", "night"], ["hero", "shrine", "z06"], True, "c9_5 Charan-Approach Trail-Fork Shrine Plaza & Rest Hut"),
    aimed("z06_c9_5_road_cu", "g10_z06_east", "z06", "c9_5", -300, -1875, -312, -1886, 1.7, 0.3, ["golden", "night"], ["closeup", "road", "ground", "z06"], False, "c9_5 Trail-Fork Kota & Red-Oxide Paving & Kerbs Closeup"),
    aimed("z06_c9_5_kb_cu", "g10_z06_east", "z06", "c9_5", -304, -1878, -314, -1888, 1.6, 0.9, ["day"], ["closeup", "debt_kitchen_bath", "z06"], False, "c9_5 Forest Rest Hut Pantry & Wash Basin (kitchen_bath debt closeup)"),
    aimed("z06_c9_5_market_cu", "g10_z06_east", "z06", "c9_5", -301, -1879, -310, -1887, 1.6, 0.9, ["day"], ["closeup", "debt_market", "z06"], False, "c9_5 Trail-Fork Pilgrim Tea & Flower Stall (market debt closeup)"),
    aimed("z06_c9_5_micro_cu", "g10_z06_east", "z06", "c9_5", -306, -1881, -313, -1888, 1.5, 0.6, ["day"], ["closeup", "debt_micro_details", "z06"], False, "c9_5 Rest Hut Drain, Stones & Trail Sign (micro_details debt closeup)"),
]

# === GROUP 11: SKYLINE & DISTANT FOREST CANOPY LOD2 VIEWS (from outside our 30-chunk rect looking IN) ===
cameras += [
    aimed("sky_west_to_z02", "g11_skyline", "skyline", "outside_w", -2350, -3200, -1400, -3200, 45.0, 20.0, ["day", "golden"], ["skyline", "lod2", "z02"], True, "Skyline from z01 looking east across z02 Upper Ridge Forest"),
    aimed("sky_east_jaigarh_to_z02", "g11_skyline", "skyline", "outside_e", 350, -3000, -600, -3050, 50.0, 15.0, ["day", "golden"], ["skyline", "lod2", "z02"], True, "Skyline from Jaigarh ridge (z03) looking west into z02 Shikargah & forest"),
    aimed("sky_east_nahargarh_to_z06", "g11_skyline", "skyline", "outside_e", 350, -1950, -650, -2100, 55.0, 15.0, ["day", "golden"], ["skyline", "lod2", "z06"], True, "Skyline from Nahargarh ramparts (z07) looking west across z06 forest"),
    aimed("sky_south_to_z06", "g11_skyline", "skyline", "outside_s", -1000, -1250, -1000, -2200, 45.0, 20.0, ["day", "golden"], ["skyline", "lod2", "z06"], True, "Skyline from Vidyadhar Nagar (z11) looking north at z06 Aravalli ridge"),
    aimed("sky_west_to_z06", "g11_skyline", "skyline", "outside_w", -2350, -2250, -1300, -2250, 45.0, 15.0, ["day", "golden"], ["skyline", "lod2", "z06"], False, "Skyline from z05 looking east into z06 Hathni Kund valley"),
]


# === GROUP 12: Seam Checks & Elevated Panoramas (+18 frames -> 161 total) ===
cameras += [
    aimed("z02_c5_0_seam", "g01_z02_west", "z02", "c5_0", -1982, -3982, -1995, -3995, 2.2, 0.5, ["day", "golden", "night"], ["road", "seam", "z02"], False, "c5_0 NW z01-z02 Trail Seam Check"),
    aimed("z02_c9_2_overview", "g05_z02_east", "z02", "c9_2", -25, -2910, -75, -2960, 14.0, 2.0, ["day", "golden", "night"], ["overview", "hero", "z02"], False, "c9_2 Elevated Overview of Shikargah Pavilion & Forest"),
    aimed("z06_c5_4_seam", "g06_z06_west", "z06", "c5_4", -1978, -2375, -1995, -2388, 2.2, 0.5, ["day", "golden", "night"], ["road", "seam", "z06"], False, "c5_4 West z05-z06 Hathni Kund Trail Seam Check"),
    aimed("z06_c6_3_waterfall", "g07_z06_midwest", "z06", "c6_3", -1410, -2515, -1452, -2552, 6.0, 2.0, ["day", "golden", "night"], ["overview", "hero", "z06"], False, "c6_3 Elevated View of Hathni Kund Valley Ashram & Cascade"),
    aimed("z06_c8_5_overview", "g09_z06_mideast", "z06", "c8_5", -728, -1648, -764, -1682, 12.0, 3.0, ["day", "golden", "night"], ["overview", "hero", "z06"], False, "c8_5 Elevated Panorama of Nahargarh West Watchtower"),
    aimed("z06_c9_5_seam", "g10_z06_east", "z06", "c9_5", -25, -1625, -5, -1605, 2.2, 0.5, ["day", "golden", "night"], ["road", "seam", "z06"], False, "c9_5 East z06-z07 Charan Mandir Trail Seam Check"),
]

# Tally
total_frames = sum(len(c["tods"]) for c in cameras)
by_tod = {"day": 0, "golden": 0, "night": 0}
before_frames = 0
for c in cameras:
    for t in c["tods"]:
        by_tod[t] += 1
    if c["before"]:
        before_frames += len(c["tods"])

out_path = Path(__file__).resolve().parent / "cameras_w2.json"
out_path.write_text(json.dumps(cameras, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {len(cameras)} cameras ({total_frames} total AFTER frames): {by_tod}")
print(f"BEFORE subset: {sum(1 for c in cameras if c['before'])} cameras ({before_frames} frames)")
print(f"Debt closeups: kb={sum(1 for c in cameras if 'debt_kitchen_bath' in c['tags'])}, "
      f"micro={sum(1 for c in cameras if 'debt_micro_details' in c['tags'])}, "
      f"market={sum(1 for c in cameras if 'debt_market' in c['tags'])}")
print(f"Ground/wall closeups: {sum(1 for c in cameras if 'closeup' in c['tags'] and ('ground' in c['tags'] or 'wall' in c['tags']))}")
print(f"Skyline views: {sum(1 for c in cameras if 'skyline' in c['tags'])}")
