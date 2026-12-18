#!/usr/bin/env python3
"""V2.5 Visual Quality Fix: Remove opaque handmade_p5w21.light.street_pool_warm.a ground squares.

Native vision on s18_c4_15_east_arterial_{day,golden,night} caught that
handmade_p5w21.light.street_pool_warm.a renders as opaque floating grey-tan
diagonal triangles/squares on sloped ground in day/golden and flat bright yellow
opaque squares at night. Engine streetlamps, lit building windows, and park lamps
already provide clean night illumination without ground-square artifacts.
"""
import glob
import json
import os

CHUNK_DIR = "/tmp/p5w21/public/world/part2/z26/chunks"
TARGET_REF = "handmade_p5w21.light.street_pool_warm.a"

total_removed = 0
total_remaining = 0

for path in sorted(glob.glob(os.path.join(CHUNK_DIR, "*.json"))):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    placements = data.get("placements", [])
    kept = [p for p in placements if p.get("ref") != TARGET_REF]
    removed = len(placements) - len(kept)
    if removed > 0:
        data["placements"] = kept
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        print(f"{os.path.basename(path)}: removed {removed} {TARGET_REF} (now {len(kept)})")
    total_removed += removed
    total_remaining += len(kept)

print(f"TOTAL REMOVED: {total_removed} | TOTAL PLACEMENTS: {total_remaining}")
