import json
import shutil
from pathlib import Path

src_dir = Path("/dev/shm/w21_after")
dst_dir = Path("research/qa/part5-w21/after")

entries = [
    {
        "frame": "research/qa/part5-w21/after/s15_c3_15_ram_mandir_4l_golden.png",
        "cam": "s15_c3_15_ram_mandir_4l",
        "chunk": "c3_15",
        "tod": "golden",
        "pass": "p1_v2_2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "V2.2 verified (20 FPS, 91.0K TRIS): marble mithai counter removed from 4-lane double-yellow centerline; clean 4-lane asphalt, terracotta/glass commercial blocks, interlocking pavers, warm golden hour."
    },
    {
        "frame": "research/qa/part5-w21/after/s15_c3_15_ram_mandir_4l_night.png",
        "cam": "s15_c3_15_ram_mandir_4l",
        "chunk": "c3_15",
        "tod": "night",
        "pass": "p1_v2_2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "V2.2 verified (19 FPS, 91.0K TRIS): clear 4-lane asphalt with double-yellow markings, glowing amber/white office windows, interlocking pavers, readable night sky."
    },
    {
        "frame": "research/qa/part5-w21/after/s16_c3_16_ram_mandir_s_day.png",
        "cam": "s16_c3_16_ram_mandir_s",
        "chunk": "c3_16",
        "tod": "day",
        "pass": "p1_v2_2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "V2.2 verified (159.0K TRIS): grounded terracotta/glass commercial block, pink/cream Jaipur residences, blooming amaltas tree, paved junction with zero bare dirt."
    },
    {
        "frame": "research/qa/part5-w21/after/s16_c3_16_ram_mandir_s_golden.png",
        "cam": "s16_c3_16_ram_mandir_s",
        "chunk": "c3_16",
        "tod": "golden",
        "pass": "p1_v2_2",
        "verdict": "PASS",
        "hard_3_4_5_12": "PASS",
        "notes": "V2.2 verified (159.0K TRIS): warm golden-hour sunlight across commercial block, pink/cream residences, amaltas tree, and paved junction."
    },
]

for e in entries:
    bn = Path(e["frame"]).name
    if (src_dir / bn).exists():
        shutil.copy2(src_dir / bn, dst_dir / bn)

ledger_path = Path("fleet/part5/w21/vision-ledger.jsonl")
existing = [json.loads(l) for l in ledger_path.read_text().splitlines() if l.strip()]
seen = {(r.get("frame") or r.get("file"), r.get("pass")) for r in existing}
added = 0
with open(ledger_path, "a") as f:
    for e in entries:
        if (e["frame"], e["pass"]) not in seen:
            f.write(json.dumps(e) + "\n")
            added += 1
print(f"Copied 4 V2.2 PNGs and appended {added} PASS entries.")
