#!/usr/bin/env python3
"""Generate exact terrain-grounded 52-camera grid for Zone z30 (Part 5 W25)."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from grade_z30 import Heightfield, ROOT

hf = Heightfield(ROOT / "public/world/heightmap.bin", 1025, 8000.0)

# (name, group, chunk, x, z, agl, heading_deg, pitch_deg, rd, notes)
RAW_CAMERAS = [
    # --- LANDMARKS & HERO SETPIECES (8) ---
    ("lm01_statue_circle_hero", "landmark", "c10_19", 28.0, 3923.0, 3.2, 90, -4, 550, "Statue Circle plaza & Maharaja Sawai Jai Singh II marble statue facing east"),
    ("lm02_statue_circle_north", "landmark", "c10_19", 56.0, 3895.0, 3.5, 180, -6, 550, "Statue Circle from Bhagwandas Rd north approach looking into circular garden"),
    ("lm03_central_park_flag", "landmark", "c11_19", 492.0, 3972.0, 3.5, 130, 8, 600, "Central Park 206-ft National Flag Mast over civic lawn"),
    ("lm04_central_park_fountain", "landmark", "c11_19", 468.0, 3968.0, 2.8, 118, -4, 550, "Central Park Musical Fountain plaza with flowerbeds and benches"),
    ("lm05_central_park_chhatri", "landmark", "c11_19", 532.0, 3970.0, 2.5, 128, -2, 550, "Central Park Civic Lawn Sandstone Chhatri pavilion & jogging track"),
    ("lm06_surya_hospital", "landmark", "c12_19", 942.0, 3846.0, 3.2, 180, -2, 550, "Surya Hospitals Jaipur dark-granite forecourt & 108 ambulances"),
    ("lm07_metro_tonk_viaduct", "landmark", "c12_19", 996.0, 3780.0, 5.5, 172, -3, 600, "Jaipur Metro Orange Line T-piers along Tonk Road 4-lane boulevard"),
    ("lm08_anandpuri_park", "landmark", "c14_19", 1916.0, 3748.0, 2.5, 0, -2, 550, "Anandpuri Park south gate bougainvillea arch, stone sculpture & pavilion"),

    # --- STREET-LEVEL CORRIDORS (14) ---
    ("st01_bhagwandas_north", "street", "c10_19", 68.0, 3660.0, 2.2, 180, -2, 500, "Bhagwandas Rd north approach descending toward Statue Circle"),
    ("st02_bhagwandas_east", "street", "c10_19", 180.0, 3934.0, 2.2, 92, -2, 500, "Bhagwandas Rd eastbound boulevard toward Central Park Gate 2"),
    ("st03_mahavir_marg", "street", "c10_19", 240.0, 3655.0, 2.2, 132, -2, 500, "Mahavir Marg C-Scheme glass showrooms & bungalows"),
    ("st04_prithviraj_park_edge", "street", "c11_19", 560.0, 3958.0, 2.2, 100, -2, 500, "Prithviraj Rd arterial bordering Central Park lawns"),
    ("st05_cscheme_janpath", "street", "c11_19", 685.0, 3820.0, 2.2, 180, -2, 500, "Janpath N-S bungalow corridor in C-Scheme Civil Lines"),
    ("st06_tonk_road_north", "street", "c12_19", 974.0, 3645.0, 2.8, 170, -2, 550, "Tonk Road / Sawai Mansingh Rd commercial boulevard looking south"),
    ("st07_tonk_road_south", "street", "c12_19", 1018.0, 3930.0, 2.8, 350, -2, 550, "Tonk Road south looking north along Metro piers & showrooms"),
    ("st08_sms_institutional", "street", "c13_19", 1290.0, 3720.0, 2.2, 175, -2, 500, "SMS Medical Campus institutional boulevard east of Tonk Rd"),
    ("st09_bapu_nagar_lanes", "street", "c13_19", 1525.0, 3820.0, 2.2, 95, -2, 500, "Bapu Nagar residential kothi & villa lane"),
    ("st10_moti_doongri_rd", "street", "c14_19", 1688.0, 3690.0, 2.2, 180, -2, 500, "Moti Doongri Road commercial shophouse spine"),
    ("st11_anandpuri_marg", "street", "c14_19", 1780.0, 3750.0, 2.2, 90, -2, 500, "Anandpuri Marg east-west avenue toward Anandpuri Park"),
    ("st12_adarsh_nagar_marg", "street", "c15_19", 2110.0, 3742.0, 2.2, 90, -2, 500, "Adarsh Nagar Marg bazaar spine shophouses & awnings"),
    ("st13_bhag_singh_rd", "street", "c15_19", 2150.0, 3860.0, 2.2, 0, -2, 500, "Bhag Singh Road north-south residential collector"),
    ("st14_sewa_sadan_marg", "street", "c16_19", 2580.0, 3724.0, 2.2, 90, -2, 500, "Sewa Sadan Marg commercial arterial in Adarsh Nagar East"),

    # --- INTERSECTIONS (4) ---
    ("ix01_statue_circle_ring", "intersection", "c10_19", 88.0, 3928.0, 4.5, 265, -8, 550, "Statue Circle roundabout approach & radiating signals"),
    ("ix02_vivekanand_roundabout", "intersection", "c10_19", 358.0, 3798.0, 4.5, 92, -8, 500, "Vivekanand Marg / Mahavir Marg eastern roundabout"),
    ("ix03_tonk_surya_junction", "intersection", "c12_19", 990.0, 3862.0, 4.5, 270, -8, 550, "Tonk Rd x Surya Hospital Approach junction"),
    ("ix04_adarsh_nagar_circle", "intersection", "c16_19", 2422.0, 3728.0, 4.5, 90, -8, 550, "Adarsh Nagar Circle roundabout linking Adarsh Nagar Marg & Sewa Sadan Marg"),

    # --- ROOFTOPS & TERRACES (4) ---
    ("rf01_cscheme_rooftops", "rooftop", "c10_19", 180.0, 3780.0, 18.0, 225, -16, 650, "C-Scheme West rooftop view toward Statue Circle"),
    ("rf02_central_park_terrace", "rooftop", "c11_19", 540.0, 3880.0, 18.0, 185, -15, 650, "Elevated terrace view over C-Scheme into Central Park"),
    ("rf03_tonk_rd_terrace", "rooftop", "c12_19", 1070.0, 3770.0, 20.0, 255, -15, 650, "Elevated terrace overlooking Tonk Rd Metro corridor & Surya Hospital"),
    ("rf04_adarsh_nagar_rooftops", "rooftop", "c15_19", 2240.0, 3700.0, 18.0, 155, -15, 650, "Adarsh Nagar West rooftop view over diagonal Sewa Sadan sector"),

    # --- SKYLINES FROM TERRITORY EDGE LOOKING IN (4) ---
    ("sk01_west_edge_in", "skyline", "c10_19", -35.0, 3910.0, 36.0, 88, -14, 750, "Outside west border looking into Statue Circle & Central Park skyline"),
    ("sk02_north_tonk_in", "skyline", "c12_19", 965.0, 3545.0, 40.0, 175, -14, 750, "Outside north border looking south down Tonk Rd civic spine"),
    ("sk03_north_anandpuri_in", "skyline", "c14_19", 1840.0, 3550.0, 38.0, 175, -14, 750, "Outside north border looking into Anandpuri Park & Moti Doongri"),
    ("sk04_east_edge_in", "skyline", "c16_19", 2845.0, 3730.0, 42.0, 270, -14, 750, "Outside east border looking west across Adarsh Nagar East & Sewa Sadan"),

    # --- WATER / GARDEN / YARD (3) ---
    ("gd01_central_park_west", "garden", "c11_19", 435.0, 3982.0, 2.2, 100, -4, 500, "Central Park West Stone Park lawn, sculptures & chhatri"),
    ("gd02_central_park_rambagh", "garden", "c11_19", 650.0, 3982.0, 2.2, 260, -4, 500, "Central Park eastern jogging promenade & Rambagh golf-course edge"),
    ("gd03_anandpuri_grove", "garden", "c14_19", 1902.0, 3716.0, 2.2, 105, -3, 500, "Anandpuri Park shaded walkway grove & flowerbeds"),

    # --- CLOSEUP SERIES & PART-4 IN-SITU DEBT VERIFICATION (15) ---
    ("cu01_wall_base_contact", "closeup", "c10_19", 62.0, 3948.0, 1.3, 210, -12, 400, "Closeup: Statue Circle outer sandstone wall-base ground contact"),
    ("cu02_kerb_road_seam", "closeup", "c11_19", 510.0, 3955.0, 1.1, 100, -18, 400, "Closeup: Prithviraj Rd kerb/road seam & Central Park footpath"),
    ("cu03_ground_jogging_track", "closeup", "c11_19", 500.0, 3984.0, 1.4, 85, -18, 400, "Closeup: Central Park Kota stone jogging track & lawn ground material"),
    ("cu04_shopfront_signage", "closeup", "c14_19", 1692.0, 3740.0, 2.0, 270, -4, 400, "Closeup: Moti Doongri Rd shopfront signage & glowing fascia"),
    ("cu05_night_window_wall", "closeup", "c12_19", 972.0, 3790.0, 3.0, 260, 4, 450, "Closeup: Tonk Road showroom glass & night window glow wall"),
    ("cu06_streetlight_pool", "closeup", "c10_19", 58.0, 3908.0, 2.2, 165, -10, 450, "Closeup: Statue Circle heritage globe street-light pool"),
    ("cu07_power_lines_street", "closeup", "c15_19", 2152.0, 3748.0, 3.2, 85, 6, 450, "Closeup: Adarsh Nagar Marg bazaar power lines & overhead wiring"),
    ("cu08_debt_market_statue", "closeup_debt", "c10_19", 72.0, 3918.0, 1.6, 250, -8, 400, "Debt(market): Statue Circle evening chai/kulfi/ice-cream pushcarts"),
    ("cu09_debt_market_parkgate", "closeup_debt", "c11_19", 548.0, 3966.0, 1.6, 170, -8, 400, "Debt(market): Central Park Gate 2 coconut/juice/chai carts"),
    ("cu10_debt_market_anandpuri", "closeup_debt", "c14_19", 1910.0, 3745.0, 1.6, 45, -8, 400, "Debt(market): Anandpuri Park gate golgappa/flower/fruit carts"),
    ("cu11_debt_market_adarsh", "closeup_debt", "c15_19", 2145.0, 3744.0, 1.6, 115, -8, 400, "Debt(market): Adarsh Nagar Marg bazaar vegetable/chai carts"),
    ("cu12_debt_micro_details_a", "closeup_debt", "c12_19", 950.0, 3862.0, 1.4, 210, -14, 400, "Debt(micro_details): Surya Hospital kerbside grates, AC drip & moss decals"),
    ("cu13_debt_micro_details_b", "closeup_debt", "c15_19", 2135.0, 3740.0, 1.4, 25, -12, 400, "Debt(micro_details): Adarsh Nagar shophouse wall-base wear, meter box & street debris"),
    ("cu14_debt_kitchen_bath_a", "closeup_debt", "c10_19", 76.0, 3926.0, 1.5, 280, -10, 400, "Debt(kitchen_bath): Statue Circle open chai tapri stove, steel vessels & water drum"),
    ("cu15_debt_kitchen_bath_b", "closeup_debt", "c14_19", 1684.0, 3758.0, 1.5, 95, -10, 400, "Debt(kitchen_bath): Moti Doongri Rd open dhaba/tea stall counter, utensils & washbasin"),
    ("cu16_worst_burial_spot", "closeup", "c12_19", 1018.0, 3918.0, 1.6, 200, -14, 450, "Worst burial spot: c12_19[54] Tonk Rd -0.325m buried slab before/after"),
]

cameras = []
for name, group, chunk, x, z, agl, heading, pitch, rd, notes in RAW_CAMERAS:
    gy = hf.ground(x, z)
    cameras.append({
        "name": name,
        "group": group,
        "chunk": chunk,
        "x": round(x, 2),
        "z": round(z, 2),
        "groundY": round(gy, 2),
        "alt": round(gy + agl, 2),
        "agl": agl,
        "heading": heading,
        "pitch": pitch,
        "rd": rd,
        "notes": notes,
    })

out = ROOT / "research/qa/part5-w25/cameras.json"
out.write_text(json.dumps(cameras, indent=2) + "\n")
print(f"Wrote {len(cameras)} cameras ({len(cameras)*3} total ToD frames) to {out}")
