#!/usr/bin/env python3
"""Copy & record 29 vision-inspected frames (r01_night..cu05_golden) into vision-ledger.jsonl."""
import json
import os
import shutil

SRC = "/dev/shm/w21_after"
DST = "/tmp/p5w21/research/qa/part5-w21/after"
LEDGER = "/tmp/p5w21/fleet/part5/w21/vision-ledger.jsonl"

ENTRIES = [
    ("r01_c2_15_rooftops_night.png", "r01_c2_15_rooftops", "c2_15", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (83.5K TRIS, 19 FPS): readable deep-blue Jaipur night sky, warm glowing windows on distant colony roofs, grounded terracotta parapets, water tanks, asphalt strip below."),
    ("r02_c3_14_rooftops_day.png", "r02_c3_14_rooftops", "c3_14", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (234.0K TRIS, P6): elevated rooftop panorama over Kanvar Kanan grassy park lawn and dense Jaipur pink/sage/cream residential neighborhood with water tanks, parapets, and parked vehicle."),
    ("r02_c3_14_rooftops_golden.png", "r02_c3_14_rooftops", "c3_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (237.3K TRIS, P6): warm sunset lighting across Kanvar Kanan park lawn and dense c3_14 residential rooftops, parapets, and paved colony streets."),
    ("r02_c3_14_rooftops_night.png", "r02_c3_14_rooftops", "c3_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (237.3K TRIS, P6): glowing amber windows across c3_14 Jaipur colony overlooking Kanvar Kanan lawn, readable night sky, zero floating artifacts."),
    ("r03_c4_15_rooftops_day.png", "r03_c4_15_rooftops", "c4_15", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (94.5K TRIS): dense Jaipur residential skyline over c4_15 with terracotta-trimmed cream/mint houses, rooftop water tanks, grounded vehicles below, concrete ground."),
    ("r03_c4_15_rooftops_golden.png", "r03_c4_15_rooftops", "c4_15", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (94.4K TRIS, P3): warm sunset light over c4_15 colony rooftops, water tanks, grounded autos/vehicles, zero bare dirt."),
    ("r03_c4_15_rooftops_night.png", "r03_c4_15_rooftops", "c4_15", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (97.8K TRIS, P3): warm amber and white glowing windows across c4_15 Jaipur colony, terracotta parapets, water tanks, readable night sky."),
    ("sky01_east_looking_west_day.png", "sky01_east_looking_west", "c4_15", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (283.1K TRIS, P3): sweeping z26 skyline looking west from east arterial — dense Jaipur blocks, grassy park belt, asphalt avenue, grounded structures across horizon."),
    ("sky01_east_looking_west_golden.png", "sky01_east_looking_west", "c4_15", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (283.1K TRIS, P3): warm golden-hour sunset over full z26 skyline looking west with Jaipur residential/commercial fabric and grassy park corridor."),
    ("sky01_east_looking_west_night.png", "sky01_east_looking_west", "c4_15", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (286.5K TRIS, P3): illuminated z26 skyline with warm amber/white glowing windows across dozens of blocks and readable twilight-blue night sky."),
    ("sky02_north_looking_south_day.png", "sky02_north_looking_south", "c2_14", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (162.5K TRIS, P1): aerial view of Science Park / commercial hub with terraced glass-and-terracotta institutional blocks and lush green Science Park hillside."),
    ("sky02_north_looking_south_golden.png", "sky02_north_looking_south", "c2_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (170.1K TRIS, P3): golden-hour aerial over Science Park commercial hub and green hillside, crisp building roofs and road network."),
    ("sky02_north_looking_south_night.png", "sky02_north_looking_south", "c2_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (173.4K TRIS, P3): warmly illuminated institutional and commercial windows across Science Park hub against deep-blue night sky."),
    ("sky03_south_looking_north_day.png", "sky03_south_looking_north", "c2_16", "day", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 day FAIL (41.3K TRIS, P0): camera at (-2800, 2880) sits 80m outside z26 south boundary (z=2800), showing only distant fog at rd=140. Moved inside c2_16 (-2800, 2720) for r2."),
    ("sky03_south_looking_north_golden.png", "sky03_south_looking_north", "c2_16", "golden", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 golden FAIL (44.6K TRIS, P0): camera outside z26 south boundary in fog. Moved inside c2_16 (-2800, 2720) for r2."),
    ("sky03_south_looking_north_night.png", "sky03_south_looking_north", "c2_16", "night", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 night FAIL (44.6K TRIS, P0): camera outside z26 south boundary in fog. Moved inside c2_16 (-2800, 2720) for r2."),
    ("cu01_wall_base_day.png", "cu01_wall_base", "c2_15", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (110.9K TRIS, P3): close-up of sage-green Jaipur wall base with terracotta plinth sitting flush on concrete paving, parked car and street frame grounded cleanly."),
    ("cu01_wall_base_golden.png", "cu01_wall_base", "c2_15", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (114.2K TRIS, P6): warm golden light on grounded terracotta plinth, sage wall, concrete paving, and parked car."),
    ("cu01_wall_base_night.png", "cu01_wall_base", "c2_15", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (114.2K TRIS, P6): readable night illumination on grounded plinth, parked car, and distant streetlamp glow."),
    ("cu02_kerb_road_seam_golden.png", "cu02_kerb_road_seam", "c0_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (54.5K TRIS, P3): close-up of Ajmer Road kerb-to-road seam — interlocking concrete pavers meeting pink sandstone kerb, clean asphalt deck with white edge line, yellow median kerb, green NH-48 gantry, and rebuilt delivery scooter."),
    ("cu02_kerb_road_seam_night.png", "cu02_kerb_road_seam", "c0_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (54.5K TRIS, P3): crisp night kerb-road seam with glowing delivery scooter headlight, clean asphalt/paver junction, readable night sky."),
    ("cu03_ground_material_day.png", "cu03_ground_material", "c2_14", "day", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 day FAIL (60.1K TRIS, P3): camera at (-2962, 1882) clipped against blue-grey building corner. Nudging cu03 onto open paved surface for r2."),
    ("cu03_ground_material_golden.png", "cu03_ground_material", "c2_14", "golden", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 golden FAIL (265.5K TRIS, P6): camera clipped against building corner. Nudging cu03 onto open paved surface for r2."),
    ("cu03_ground_material_night.png", "cu03_ground_material", "c2_14", "night", "p1_v2_5", "FAIL", "FAIL",
     "V2.5 night FAIL (268.9K TRIS, P6): camera clipped against building corner. Nudging cu03 onto open paved surface for r2."),
    ("cu04_shopfront_signage_day.png", "cu04_shopfront_signage", "c4_14", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (49.6K TRIS, P3): close-up of interlocking concrete paver street meeting paved road channel with terracotta kerbs and grounded pink Jaipur shophouse plinths."),
    ("cu04_shopfront_signage_golden.png", "cu04_shopfront_signage", "c4_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (245.5K TRIS, P6): warm golden sunset on interlocking paver bazaar street, terracotta kerbs, pink shophouse walls, and receding market buildings."),
    ("cu04_shopfront_signage_night.png", "cu04_shopfront_signage", "c4_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (245.5K TRIS, P6): glowing shophouse windows down bazaar lane, clean interlocking pavers and terracotta kerbs, readable night sky."),
    ("cu05_night_windows_day.png", "cu05_night_windows", "c4_15", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (180.3K TRIS, P3): sage-green Jaipur residence with terracotta trim, blooming amaltas tree, wooden bench, turquoise e-rickshaw, asphalt strip and concrete paving."),
    ("cu05_night_windows_golden.png", "cu05_night_windows", "c4_15", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (180.3K TRIS, P6): warm golden sunset over c4_15 residential street, blooming tree, bench, turquoise e-rickshaw, grounded road and buildings."),
]

os.makedirs(DST, exist_ok=True)
existing = set()
with open(LEDGER, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            obj = json.loads(line)
            k = obj.get("frame") or obj.get("file") or obj.get("path")
            if k:
                existing.add(k)

added = 0
with open(LEDGER, "a", encoding="utf-8") as f:
    for fname, cam, chunk, tod, p_tag, verdict, hard, notes in ENTRIES:
        rel = f"research/qa/part5-w21/after/{fname}"
        src_p = os.path.join(SRC, fname)
        dst_p = os.path.join(DST, fname)
        if os.path.exists(src_p):
            shutil.copy2(src_p, dst_p)
        assert os.path.exists(dst_p), f"Missing {dst_p}"
        if rel not in existing:
            e = {
                "frame": rel,
                "cam": cam,
                "chunk": chunk,
                "tod": tod,
                "pass": p_tag,
                "verdict": verdict,
                "hard_3_4_5_12": hard,
                "notes": notes,
            }
            f.write(json.dumps(e) + "\n")
            added += 1

print(f"Copied & appended {added} entries. Total ledger entries: {len(existing) + added}")

# Also update sky03 and cu03 in cameras.json for r2
cam_p = "/tmp/p5w21/research/qa/part5-w21/cameras.json"
cfg = json.load(open(cam_p))
for c in cfg["cameras"]:
    if c["id"] == "sky03_south_looking_north":
        c["pos"] = [-2800, 2720]
        c["alt"] = 78.0
        c["pitch"] = -14
    elif c["id"] == "cu03_ground_material":
        c["pos"] = [-2940, 1895]
        c["heading"] = 90
        c["pitch"] = -18
json.dump(cfg, open(cam_p, "w"), indent=2)
print("Updated sky03 and cu03 cameras for r2.")
