#!/usr/bin/env python3
"""Record remaining after/ frames into vision-ledger.jsonl."""
import json
import os
import shutil

SRC = "/dev/shm/w21_after"
DST = "/tmp/p5w21/research/qa/part5-w21/after"
LEDGER = "/tmp/p5w21/fleet/part5/w21/vision-ledger.jsonl"

ENTRIES = [
    ("p4d09_micro_park_golden.png", "p4d09_micro_park", "c3_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (127.9K TRIS, P6): Kanvar Kanan Park lush grass lawn, benches, blooming amaltas tree, sandstone kerb in warm sunset light."),
    ("p4d09_micro_park_night.png", "p4d09_micro_park", "c3_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (127.9K TRIS, P6): park lamps, lit colony windows behind, benches, and readable night sky."),
    ("p4d10_micro_street_day.png", "p4d10_micro_street", "c2_16", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (74.7K TRIS, P1): cast-iron drain grate flush at terracotta kerb, yellow tempo, colony houses."),
    ("p4d10_micro_street_golden.png", "p4d10_micro_street", "c2_16", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (125.7K TRIS, P6): drain grate flush at terracotta kerb, warm sunset light on Jaipur colony houses."),
    ("p4d10_micro_street_night.png", "p4d10_micro_street", "c2_16", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (129.1K TRIS, P6): drain grate, glowing colony windows, lit streetlamps, readable night sky."),
    ("s01b_c0_14_metro_viaduct_clear_day.png", "s01b_c0_14_metro_viaduct_clear", "c0_14", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (48.5K TRIS, P3): clean Metro viaduct T-pier, brick retaining wall with white coping, Ajmer Rd 4L, vehicles."),
    ("s01b_c0_14_metro_viaduct_clear_golden.png", "s01b_c0_14_metro_viaduct_clear", "c0_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (51.8K TRIS, P3): golden-hour Metro viaduct T-pier, brick retaining wall, and Ajmer Rd 4L."),
    ("s01b_c0_14_metro_viaduct_clear_night.png", "s01b_c0_14_metro_viaduct_clear", "c0_14", "night", "p1_v2_5", "PASS", "PASS",
     "V2.5 night (51.8K TRIS, P3): lit streetlamps along Ajmer Rd 4L, Metro viaduct T-pier, retaining wall, readable night sky."),
    ("s17b_c4_14_bazaar_street_clear_day.png", "s17b_c4_14_bazaar_street_clear", "c4_14", "day", "p1_v2_5", "PASS", "PASS",
     "V2.5 day (259.8K TRIS, P3): Jaipur bazaar terracotta & cream buildings with window sills/trim, awning & striped shopfront mat grounded on paved street, scooter."),
    ("s17b_c4_14_bazaar_street_clear_golden.png", "s17b_c4_14_bazaar_street_clear", "c4_14", "golden", "p1_v2_5", "PASS", "PASS",
     "V2.5 golden (268.2K TRIS, P6): warm golden-hour sunlight on bazaar facades, striped shopfront mat, scooter, and paved street."),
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
            os.remove(src_p)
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
