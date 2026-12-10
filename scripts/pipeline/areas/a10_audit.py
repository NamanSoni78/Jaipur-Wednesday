#!/usr/bin/env python3
"""a10_audit.py — W10 ten-street variety audit (the anti-repetition gate).

For each of 10 street segments spread across area a10, collect the street
front (buildings within 12 m of the segment, ordered along the street axis)
and verify the W10 variety contract:

  1. adjacent buildings differ in tile OR wall color OR height profile
     (color "differs" = max RGB delta >= 8/255 OR different tile OR floors);
  2. no run of 5+ consecutive buildings sharing tile AND color family AND
     floors (the "5 identical facades" fail line);
  3. per-street tile histogram: no single tile above 45% of the frontage
     ("the same tile never dominates a street").

Also prints the area-wide final tile/color/floor distributions.

Read-only. Run AFTER applying a10_rules.json.
"""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
CS = 400.0
WORLD = 8000.0

# 10 audit streets (mid-point of the segment, spread >= 350 m apart; picked
# by a10_explore.py from real road geometry across the area)
STREETS = [
    ("A-metro-16-13",  (2567, 1475), "class 6 lane, NE cluster"),
    ("A-balaji",       (2577, 2199), "class 5, Rasta Balaji Ki Kothi"),
    ("A-metro-15-13",  (2197, 1469), "class 6 lane, N cluster"),
    ("A-metro-14-13",  (1800, 1522), "class 6, west pocket north"),
    ("A-temple-st",    (1971, 2641), "class 5, temple quarter"),
    ("A-miroad",       (2199, 2357), "class 1 artery, Mirza Ismail Road"),
    ("A-anandpuri",    (1867, 3712), "class 5, Anandpuri Park south"),
    ("A-sanjay",       (2558, 2642), "class 4, Sanjay Bazaar side"),
    ("A-bhag-singh",   (2694, 3914), "class 5, Bhag Singh Rd, south edge"),
    ("A-moti-dongri",  (1620, 2741), "class 4 artery, Moti Doongri Rd"),
]
NEAR_M = 12.0


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def chunks_near(x, z):
    i0 = int((x + WORLD / 2) // CS)
    j0 = int((z + WORLD / 2) // CS)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = i0 + di, j0 + dj
            if 14 <= i <= 16 and 13 <= j <= 19:
                yield f"c{i}_{j}", i, j


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def collect_street(mid_x, mid_z):
    """Gather road segment points near mid, then front buildings ordered
    along the street direction."""
    segs = []
    for cid, i, j in chunks_near(mid_x, mid_z):
        ch = load_chunk(cid)
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            for k in range(len(pts) - 1):
                mx = (pts[k][0] + pts[k + 1][0]) / 2
                mz = (pts[k][1] + pts[k + 1][1]) / 2
                if math.hypot(mx - mid_x, mz - mid_z) < 120:
                    segs.append((pts[k], pts[k + 1]))
    if not segs:
        return mid_x, mid_z, (1, 0), []
    # dominant street direction = longest nearby segment
    a, b = max(segs, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz) or 1
    ux, uz = dx / L, dz / L
    front = []
    for cid, i, j in chunks_near(mid_x, mid_z):
        ch = load_chunk(cid)
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for bi, b2 in enumerate(ch.get("b", [])):
            p = b2.get("p")
            if not p or len(p) < 6:
                continue
            n = len(p) // 2
            cx = x0 + sum(p[0::2]) / n / 100.0
            cz = z0 + sum(p[1::2]) / n / 100.0
            dmin = min(seg_dist(cx, cz, s[0][0], s[0][1], s[1][0], s[1][1]) for s in segs)
            if dmin <= NEAR_M and math.hypot(cx - mid_x, cz - mid_z) < 220:
                s_along = (cx - a[0]) * ux + (cz - a[1]) * uz
                front.append((s_along, cx, cz, b2))
    front.sort(key=lambda r: r[0])
    return mid_x, mid_z, (ux, uz), front


def color_dist(c1, c2):
    if not c1 or not c2:
        return 255
    return max(abs(c1[k] - c2[k]) for k in range(3))


def main():
    print("W10 TEN-STREET VARIETY AUDIT (post-rules + polish)")
    print("contract (SHARED_RULES 8): adjacent buildings differ in >=1 of:")
    print("  wall color / facade tile / roof tile / street floor g / floors")
    total_pairs = viol_pairs = 0
    worst = []
    all_tiles = Counter()
    all_floors = Counter()
    all_g = Counter()
    for name, (mx, mz), note in STREETS:
        _mx, _mz, (ux, uz), front = collect_street(mx, mz)
        tiles = Counter()
        runs_bad = 0
        max_run = cur_run = 1
        v = 0
        for k in range(1, len(front)):
            b0, b1 = front[k - 1][3], front[k][3]
            t0, t1 = b0.get("t"), b1.get("t")
            c0, c1 = b0.get("c"), b1.get("c")
            f0 = b0.get("f") or max(1, round((b0.get("h", 200) / 100) / 3.2))
            f1 = b1.get("f") or max(1, round((b1.get("h", 200) / 100) / 3.2))
            # SHARED_RULES 8: differ in >=1 of wall color / facade tile /
            # roof tile / street floor (g) / height profile
            gap = math.hypot(front[k][1] - front[k - 1][1],
                             front[k][2] - front[k - 1][2])
            if gap > 30:
                continue   # different street segments - not adjacent facades
            differ = ((t0 != t1) or (color_dist(c0, c1) >= 8) or (f0 != f1)
                      or (b0.get("g") != b1.get("g"))
                      or (b0.get("rt") != b1.get("rt")))
            same_all = ((t0 == t1) and color_dist(c0, c1) < 8 and (f0 == f1)
                        and (b0.get("g") == b1.get("g"))
                        and (b0.get("rt") == b1.get("rt")))
            cur_run = cur_run + 1 if same_all else 1
            max_run = max(max_run, cur_run)
            if not differ:
                v += 1
            total_pairs += 1
        for _s, _cx, _cz, b2 in front:
            tiles[b2.get("t") or "(seeded)"] += 1
            all_tiles[b2.get("t") or "(seeded)"] += 1
            f = b2.get("f") or max(1, round((b2.get("h", 200) / 100) / 3.2))
            all_floors[f] += 1
            if b2.get("g"):
                all_g[b2["g"]] += 1
        viol_pairs += v
        dom, dom_n = (tiles.most_common(1)[0] if tiles else (("-", 0)))
        share = dom_n / max(1, len(front))
        flag = "FAIL" if (v > 0 or max_run >= 5 or share > 0.45) else "ok"
        print(f"  {name:16s} n={len(front):3d} tileDom={dom:17s} {share:4.0%}  "
              f"maxIdenticalRun={max_run}  adjacentViol={v:3d}  [{flag}] {note}")
        worst.append((name, v, max_run, share))
    print(f"\n  TOTAL adjacent pairs: {total_pairs}, violations: {viol_pairs}"
          f" ({100 * viol_pairs / max(1, total_pairs):.1f}%)")

    print("\nAREA-WIDE final facade tiles (10-street sample):")
    for t, n in all_tiles.most_common():
        print(f"  {t or '(seeded)':20s} {n:5d}  {100 * n / max(1, sum(all_tiles.values())):4.1f}%")
    print("floor distribution (sample):", dict(sorted(all_floors.items())))
    print("ground-floor g tiles:", dict(all_g))

    fails = [w for w in worst if w[1] > 0 or w[2] >= 5 or w[3] > 0.45]
    print(f"\nAUDIT: {'PASS' if not fails else 'FAIL ' + str(fails)}")


if __name__ == "__main__":
    main()
