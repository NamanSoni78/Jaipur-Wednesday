#!/usr/bin/env python3
"""
Pass 5 quality fix for z08 (Jal Mahal & Man Sagar Lake).
Fixes root visual issues identified in native vision audit of Pass-4 screenshots:
1. True Man Sagar waterline is 26.44 m (not 25.80 m): purge open-water balustrades,
   flooded chhatris, and underwater non-aquatic Pass-4 props in c14_3 / c14_4.
2. Remove 101 crooked footpath.kota_promenade_* overlay slabs in c14_4 and settle
   only the 11 props that rested on them cleanly onto terrain height h(x, z).
3. Remove freestanding kota_apron_12m rectangles in c14_4 (65) and c16_4 (10).
4. Remove blocky vegetation.hedge.topiary_cube blocks in c14_4 (8) and c15_4 (2).
5. Remove clipping Ambassador taxi at [1622.8, -2540.1] in c14_3 and shift loud
   lakeside rolling_shutter variants to terracotta_brown (preserves wall stacks).
6. Save chunk JSONs minified (matching repository convention).
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "part2"))
from qa_zones import Heightfield  # exact terrain sampler used by G3b

Z08_CHUNKS = os.path.join(ROOT, "public", "world", "part2", "z08", "chunks")
WATER_Y = 26.44

HF, _warn = Heightfield.load()
if HF is None:
    raise RuntimeError(f"Failed to load heightmap: {_warn}")


def sample_h(x, z):
    return HF.heightAt(x, z)


def load_chunk(name):
    with open(os.path.join(Z08_CHUNKS, f"{name}.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def save_chunk(name, data):
    with open(os.path.join(Z08_CHUNKS, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))


def is_aquatic_or_boat(ref):
    rl = ref.lower()
    return any(k in rl for k in (
        "boat", "lotus", "lily", "reed", "water.", "jalmahal",
        "bird", "duck", "swan", "flamingo", "jetty", "pier",
        "balustrade", "dam.", "plinth_skirt",
    ))


def near_any(x, z, pts, r=1.0):
    return any(abs(x - px) < r and abs(z - pz) < r for px, pz in pts)


# Exact (x, z) of the 11 props left floating when crooked kota_promenade_* slabs were removed in c14_4
C14_4_SETTLE_PTS = [
    (1615.4, -2331.2),
    (1624.6, -2316.5),
    (1625.1, -2296.4),
    (1626.4, -2291.2),
    (1624.8, -2281.2),
    (1632.8, -2232.4),
    (1633.4, -2222.8),
    (1636.4, -2196.2),
    (1635.2, -2179.8),
    (1638.4, -2156.2),
    (1641.2, -2154.8),
]

# Exact (x, z) of the 6 props in c14_3 left floating over water (<26.44m) when wet promenade slabs were removed
C14_3_DROP_WET_PTS = [
    (1626.3, -2759.6),
    (1624.2, -2749.1),
    (1626.4, -2752.3),
    (1626.5, -2774.5),
    (1621.7, -2678.6),
    (1624.0, -2764.6),
]


def main():
    summary = {}

    # --- c14_3 ---
    d = load_chunk("c14_3")
    before = len(d["placements"])
    kept = []
    stats = {"underwater": 0, "wet_orphans": 0, "taxi": 0, "shutter_recolor": 0}
    for p in d["placements"]:
        ref = p["ref"]
        x, y, z = p["pos"]
        src = p.get("src", "")
        if "ambassador" in ref.lower() and abs(x - 1622.8) < 2.0 and abs(z - (-2540.1)) < 2.0:
            stats["taxi"] += 1
            continue
        if near_any(x, z, C14_3_DROP_WET_PTS, r=0.5):
            stats["wet_orphans"] += 1
            continue
        if ("p5w5" in src or ref.startswith("handmade_p5w5.")) and not is_aquatic_or_boat(ref):
            if sample_h(x, z) < WATER_Y + 0.08:
                stats["underwater"] += 1
                continue
        if "rolling_shutter_small.half_open_220" in ref:
            if p.get("variant") != "terracotta_brown":
                p["variant"] = "terracotta_brown"
                stats["shutter_recolor"] += 1
        kept.append(p)
    d["placements"] = kept
    save_chunk("c14_3", d)
    summary["c14_3"] = (before, len(kept), stats)

    # --- c14_4 ---
    d = load_chunk("c14_4")
    before = len(d["placements"])
    kept = []
    stats = {"balustrade_water": 0, "chhatri_water": 0, "footpath": 0, "apron": 0, "topiary": 0, "underwater": 0, "settled": 0}
    for p in d["placements"]:
        ref = p["ref"]
        x, y, z = p["pos"]
        src = p.get("src", "")
        gh = sample_h(x, z)
        if "balustrade.jaipur_promenade_10m" in ref and x > 1650:
            stats["balustrade_water"] += 1
            continue
        if "chhatri" in ref.lower() and x > 1655 and gh < WATER_Y + 0.15:
            stats["chhatri_water"] += 1
            continue
        if "handmade_p5w5.footpath.kota_promenade_" in ref:
            stats["footpath"] += 1
            continue
        if "handmade_p5w5.paving.kota_apron_12m" in ref:
            stats["apron"] += 1
            continue
        if "vegetation.hedge.topiary_cube" in ref:
            stats["topiary"] += 1
            continue
        if ("p5w5" in src or ref.startswith("handmade_p5w5.")) and not is_aquatic_or_boat(ref):
            if gh < WATER_Y + 0.08:
                stats["underwater"] += 1
                continue
        if near_any(x, z, C14_4_SETTLE_PTS, r=0.5):
            p["pos"][1] = round(gh, 3)
            stats["settled"] += 1
        kept.append(p)
    d["placements"] = kept
    save_chunk("c14_4", d)
    summary["c14_4"] = (before, len(kept), stats)

    # --- c15_4 ---
    d = load_chunk("c15_4")
    before = len(d["placements"])
    kept = []
    stats = {"topiary": 0}
    for p in d["placements"]:
        if "vegetation.hedge.topiary_cube" in p["ref"]:
            stats["topiary"] += 1
            continue
        kept.append(p)
    d["placements"] = kept
    save_chunk("c15_4", d)
    summary["c15_4"] = (before, len(kept), stats)

    # --- c16_4 ---
    d = load_chunk("c16_4")
    before = len(d["placements"])
    kept = []
    stats = {"apron": 0}
    for p in d["placements"]:
        if "handmade_p5w5.paving.kota_apron_12m" in p["ref"]:
            stats["apron"] += 1
            continue
        kept.append(p)
    d["placements"] = kept
    save_chunk("c16_4", d)
    summary["c16_4"] = (before, len(kept), stats)

    for k, (b, a, st) in summary.items():
        print(f"{k}: {b} -> {a} ({st})")


if __name__ == "__main__":
    main()
