#!/usr/bin/env python3
"""a5_analysis.py — deep-dive stats for area a5 (Northwest Industrial Belt).

Separates workshop clusters from housing pockets via height histograms,
footprint-area distributions and elongation, per chunk; prints tile mixes
and road classes. Output feeds fleet/reports/w5-analysis.md.

Usage: python3 scripts/pipeline/areas/a5_analysis.py [--hist]
"""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
CS = 400.0
WORLD = 8000.0

A5_CHUNKS = None


def mulberry32(seed):
    a = seed & 0xFFFFFFFF
    state = [a]

    def rnd():
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = state[0]
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = ((t + ((((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF))) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return rnd


def pick_facade(rnd, role, hM, floors, c):
    pink = c and len(c) >= 3 and c[0] > c[1]
    if pink and role <= 2:
        return "pink_jharokha" if rnd() < 0.7 else "pink_plain"
    if role in (6, 4):
        return "red_sandstone"
    if hM > 18:
        return "office_glass"
    if role in (1, 3):
        return "commercial"
    if role == 2:
        return "shopfront" if floors <= 2 else "commercial"
    if role == 5:
        return "industrial_brick" if rnd() < 0.5 else "tin_shed"
    return ["plaster_cream", "plaster_pastel", "ochre_residential",
            "weathered_white"][int(rnd() * 4) % 4]


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def ring_area_m2(b):
    pts = [(b["p"][k] / 100.0, b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def bbox_and_elongation(b):
    xs = b["p"][0::2]
    zs = b["p"][1::2]
    w = (max(xs) - min(xs)) / 100.0
    d = (max(zs) - min(zs)) / 100.0
    lo, hi = min(w, d), max(w, d)
    return w, d, (hi / lo if lo > 0 else 1.0)


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def main():
    areas = json.load(open(AREAS))
    a5 = [a for a in areas["areas"] if a["id"] == "a5"][0]
    chunks = a5["chunks"]

    per_chunk = {}
    heights_all = Counter()
    area_bins = Counter()
    elong_bins = Counter()
    colors = Counter()

    for cid in chunks:
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        hh = Counter()
        small = large = longsheds = 0
        a2s = []
        for b in ch.get("b", []):
            if not b.get("p") or len(b["p"]) < 6:
                continue
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            am = ring_area_m2(b)
            _w, _d, el = bbox_and_elongation(b)
            hh[int(hM)] += 1
            heights_all[int(hM)] += 1
            area_bins[("tiny<40" if am < 40 else "40-120" if am < 120 else
                       "120-250" if am < 250 else "250-500" if am < 500 else
                       "500-1000" if am < 1000 else ">=1000")] += 1
            elong_bins[("<1.5" if el < 1.5 else "1.5-2.5" if el < 2.5 else
                       "2.5-4" if el < 4 else ">=4")] += 1
            a2s.append(am)
            if am >= 200:
                large += 1
                if el >= 2.0:
                    longsheds += 1
            else:
                small += 1
            c = b.get("c")
            if c:
                colors[tuple(c)] += 1
        rd_km = Counter()
        for rd in ch.get("rd", []):
            pts = [(rd["pts"][k] / 100.0, rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            for k in range(len(pts) - 1):
                rd_km[rd.get("cl", 0)] += math.hypot(
                    pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) / 1000.0
        tr = len(ch.get("tr", []))
        sl = len(ch.get("sl", []))
        tk = len(ch.get("tk", []))
        per_chunk[cid] = dict(hh=hh, small=small, large=large,
                              longsheds=longsheds, rd=rd_km, tr=tr, sl=sl,
                              tk=tk, n=len(a2s),
                              med_area=sorted(a2s)[len(a2s) // 2] if a2s else 0)

    print("=== PER-CHUNK: n, median footprint m2, small<200m2 / large>=200m2 / long(>=2x) sheds, height hist, trees/lights/tanks ===")
    for cid in chunks:
        d = per_chunk[cid]
        hh = " ".join(f"{k}m:{v}" for k, v in sorted(d["hh"].items()))
        rd = " ".join(f"cl{k}:{round(v, 1)}km" for k, v in sorted(d["rd"].items()) if v > 0.05)
        print(f"{cid:7s} n={d['n']:4d} medA={d['med_area']:6.0f}m2 "
              f"small={d['small']:4d} large={d['large']:3d} long={d['longsheds']:3d} | {hh} | "
              f"tr={d['tr']:3d} sl={d['sl']:3d} tk={d['tk']:3d} | {rd}")

    print("\n=== HEIGHT HISTOGRAM (all a5) ===")
    tot = sum(heights_all.values())
    for k in sorted(heights_all):
        print(f"  {k}m: {heights_all[k]:5d} ({100.0 * heights_all[k] / tot:.1f}%)")

    print("\n=== FOOTPRINT AREA BINS ===")
    for k, v in area_bins.most_common():
        print(f"  {k}: {v} ({100.0 * v / tot:.1f}%)")

    print("\n=== ELONGATION (bbox long/short) ===")
    for k, v in sorted(elong_bins.items(), key=lambda kv: kv[0]):
        print(f"  {k}: {v} ({100.0 * v / tot:.1f}%)")

    print("\n=== TOP CURRENT WALL COLORS (r,g,b -> count) ===")
    for k, v in colors.most_common(12):
        print(f"  {k}: {v}")

    # Height x area cross-tab: are big footprints short (sheds) and small tall (housing)?
    cross = Counter()
    for cid in chunks:
        ch = load_chunk(cid)
        for b in ch.get("b", []):
            if not b.get("p") or len(b["p"]) < 6:
                continue
            hM = (b.get("h", 200)) / 100.0
            am = ring_area_m2(b)
            cross[(("<7m" if hM < 7 else "7-9m" if hM < 9 else ">=9m"),
                   ("<120" if am < 120 else "120-250" if am < 250 else ">=250"))] += 1
    print("\n=== HEIGHT x AREA CROSS-TAB ===")
    print("        " + "".join(f"{c:>10s}" for c in ("<120", "120-250", ">=250")))
    for r in ("<7m", "7-9m", ">=9m"):
        print(f"{r:>7s} " + "".join(f"{cross[(r, c)]:>10d}" for c in ("<120", "120-250", ">=250")))

    # zone types present in which chunks
    print("\n=== ZONES per chunk (t: park0 forest1 scrub2 farmland3 barren4 water5 urban6) ===")
    for cid in chunks:
        ch = load_chunk(cid)
        zc = Counter(z.get("t", -1) for z in ch.get("zn", []))
        if zc:
            print(f"  {cid}: {dict(sorted(zc.items()))}")


if __name__ == "__main__":
    main()
