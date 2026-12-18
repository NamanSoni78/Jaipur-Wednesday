import json

entries = [
    {
        "frame": "research/qa/part5-w21/after/cu02_kerb_road_seam_day.png",
        "cam": "cu02_kerb_road_seam",
        "chunk": "c0_14",
        "tod": "day",
        "pass": "p1_v2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "54.1K TRIS; crisp 4-lane asphalt with yellow/white dashes, black-yellow kerb, rebuilt delivery scooter & red scooter seated on concrete shoulder, NH-48 gantry plinths grounded, glass-terracotta showroom."
    },
    {
        "frame": "research/qa/part5-w21/after/s13_c3_14_park_walkway_night.png",
        "cam": "s13_c3_14_park_walkway",
        "chunk": "c3_14",
        "tod": "night",
        "pass": "p1_v2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "401.3K TRIS; night park view with red sandstone & iron railing, glowing street lamps casting warm light pools on lawn, blooming amaltas, pink pavilion, lit red kiosk, illuminated Jaipur skyline."
    },
    {
        "frame": "research/qa/part5-w21/after/s14_c2_14_science_garden_day.png",
        "cam": "s14_c2_14_science_garden",
        "chunk": "c2_14",
        "tod": "day",
        "pass": "p1_v2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "65.0K TRIS; blooming orange gulmohar foreground, clean Kota stone plaza with pink border and red sandstone & iron railing, Jaipur terracotta/ochre/pink buildings grounded on paving."
    },
    {
        "frame": "research/qa/part5-w21/after/s14_c2_14_science_garden_golden.png",
        "cam": "s14_c2_14_science_garden",
        "chunk": "c2_14",
        "tod": "golden",
        "pass": "p1_v2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "65.0K TRIS; warm golden hour sunlight across gulmohar blossoms, Kota stone plaza, pink borders, red sandstone & iron railing, and grounded Jaipur residences."
    },
    {
        "frame": "research/qa/part5-w21/after/s14_c2_14_science_garden_night.png",
        "cam": "s14_c2_14_science_garden",
        "chunk": "c2_14",
        "tod": "night",
        "pass": "p1_v2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "65.0K TRIS; readable deep-blue night sky, warm glowing shophouse/residential windows, clean Kota stone plaza & red sandstone railing, zero unlit black void."
    }
]

with open("fleet/part5/w21/vision-ledger.jsonl", "a") as f:
    for e in entries:
        f.write(json.dumps(e) + "\n")

print(f"Appended {len(entries)} entries.")
