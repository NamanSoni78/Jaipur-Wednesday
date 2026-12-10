#!/usr/bin/env python3
"""a6_inventory.py — current colors, prop counts, corridor occupancy inventory."""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
CS, WORLD = 400.0, 8000.0

# rail corridor centerline (from OSM, world meters) - a6 section
CORRIDOR = [
    (-4000, 2620), (-3780, 2742), (-3710, 2769), (-3638, 2785), (-3545, 2797),
    (-3473, 2814), (-3411, 2838), (-3311, 2853), (-3182, 2891), (-3064, 2944),
    (-2991, 2973), (-2925, 2996), (-2823, 3042), (-2771, 3062), (-2687, 3090),
    (-2513, 3161), (-2420, 3188), (-2312, 3206), (-2226, 3267),
]


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def ring_area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def corridor_dist(px, pz):
    best = 1e9
    for k in range(len(CORRIDOR) - 1):
        d = seg_dist(px, pz, *CORRIDOR[k], *CORRIDOR[k + 1])
        best = min(best, d)
    return best


def main():
    area = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            area = a
    print(f"{'chunk':8} {'nB':>5} {'tr':>4} {'sl':>4} {'tk':>4} "
          f"{'pink%':>6} {'onCorr':>6} {'<60m2%':>6}  top-colors")
    tot_corr = 0
    for cid in sorted(area["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        pink = 0
        small = 0
        on_corr = 0
        cols = Counter()
        for b in bs:
            if not b.get("p") or len(b["p"]) < 6:
                continue
            cx, cz = centroid_m(b, x0, z0)
            c = b.get("c") or [0, 0, 0]
            cols[f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"] += 1
            if c[0] > c[1]:
                pink += 1
            if ring_area_m2(b, x0, z0) < 60:
                small += 1
            if corridor_dist(cx, cz) < 90:
                on_corr += 1
        tot_corr += on_corr
        n = len(bs)
        print(f"{cid:8} {n:>5} {len(ch.get('tr', [])):>4} {len(ch.get('sl', [])):>4} "
              f"{len(ch.get('tk', [])):>4} {100 * pink / max(1, n):>5.0f}% "
              f"{on_corr:>6} {100 * small / max(1, n):>5.0f}%  "
              + " ".join(f"{k}:{v}" for k, v in cols.most_common(3)))
    print(f"\nbuildings within 90 m of corridor centerline: {tot_corr}")

    # height coverage: how many have real Overture heights vs fallback?
    # check h distribution in one Civil Lines chunk + one Bani Park chunk
    for cid in ("c5_16", "c4_15", "c7_13"):
        ch = load_chunk(cid)
        hs = Counter(round(b.get("h", 200) / 100) for b in ch.get("b", []) if b.get("p"))
        print(f"{cid} heights(m): {dict(sorted(hs.items()))}")


if __name__ == "__main__":
    main()
