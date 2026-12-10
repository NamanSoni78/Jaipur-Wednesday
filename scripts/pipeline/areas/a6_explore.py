#!/usr/bin/env python3
"""a6_explore.py — W6 area exploration for a6 (Railway, Civil Lines & Ajmer Rd).

Dumps per-chunk geography so district bands can be mapped to worldRects:
road names + extents, long/flat railway footprints, parks, water, named
buildings, big buildings (godowns), and per-chunk height/area profiles.

Usage: python3 scripts/pipeline/areas/a6_explore.py [--chunk c1_17 ...]
"""
from __future__ import annotations

import argparse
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

ZONE_NAMES = ["park", "forest", "scrub", "farmland", "barren", "water", "urban"]
CLS_NAMES = ["motorway", "trunk", "primary", "secondary", "tertiary",
             "residential", "unclassified", "service", "track", "pedestrian"]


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


def bbox_m(b, x0, z0):
    xs = [x0 + b["p"][k] / 100.0 for k in range(0, len(b["p"]), 2)]
    zs = [z0 + b["p"][k + 1] / 100.0 for k in range(0, len(b["p"]), 2)]
    return min(xs), min(zs), max(xs), max(zs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", nargs="*", default=None)
    args = ap.parse_args()

    area = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            area = a
    chunks = args.chunk or area["chunks"]

    road_names = defaultdict(lambda: [1e9, 1e9, -1e9, -1e9, 0.0, Counter()])
    named_buildings = []
    zone_boxes = defaultdict(list)
    water_boxes = []
    per_chunk = []

    for cid in sorted(chunks):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        n = len(bs)
        areas = []
        heights = []
        long_flat = 0
        big = []
        for b in bs:
            if not b.get("p") or len(b["p"]) < 6:
                continue
            cx, cz = centroid_m(b, x0, z0)
            am = ring_area_m2(b, x0, z0)
            hM = b.get("h", 200) / 100.0
            areas.append(am)
            heights.append(hM)
            x1, z1, x2, z2 = bbox_m(b, x0, z0)
            elong = max(x2 - x1, z2 - z1)
            if am > 800 and elong > 30 and hM <= 8:
                long_flat += 1
            if am > 600:
                big.append((am, round(cx), round(cz), hM, b.get("nm", "")))
            if b.get("nm"):
                named_buildings.append((b["nm"], round(cx, 1), round(cz, 1),
                                        round(hM, 1), round(am), cid))
        areas.sort()
        med_a = areas[len(areas) // 2] if areas else 0
        med_h = heights[len(heights) // 2] if heights else 0
        big.sort(reverse=True)
        per_chunk.append((cid, n, med_a, med_h, long_flat, big[:3]))
        for rd in ch.get("rd", []):
            nm = rd.get("nm")
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            for k in range(len(pts) - 1):
                road_names[nm][4] += math.hypot(pts[k + 1][0] - pts[k][0],
                                                pts[k + 1][1] - pts[k][1])
            road_names[nm][5][rd.get("cl", 0)] += 1
            if nm:
                r = road_names[nm]
                for px, pz in pts:
                    r[0] = min(r[0], px); r[1] = min(r[1], pz)
                    r[2] = max(r[2], px); r[3] = max(r[3], pz)
        for zn in ch.get("zn", []):
            poly = [(x0 + zn["p"][k] / 100.0, z0 + zn["p"][k + 1] / 100.0)
                    for k in range(0, len(zn["p"]), 2)]
            if len(poly) >= 3:
                zone_boxes[zn.get("t", -1)].append(
                    (cid, round(min(p[0] for p in poly)), round(min(p[1] for p in poly)),
                     round(max(p[0] for p in poly)), round(max(p[1] for p in poly))))
        for wa in ch.get("wa", []):
            poly = [(x0 + wa["p"][k] / 100.0, z0 + wa["p"][k + 1] / 100.0)
                    for k in range(0, len(wa["p"]), 2)]
            if len(poly) >= 3:
                water_boxes.append(
                    (cid, round(min(p[0] for p in poly)), round(min(p[1] for p in poly)),
                     round(max(p[0] for p in poly)), round(max(p[1] for p in poly)),
                     wa.get("lvl", 0) / 100.0))

    print("=== ROADS (named, >200 m total) ===")
    for nm, (x1, z1, x2, z2, km, cls) in sorted(
            road_names.items(), key=lambda kv: -kv[1][4]):
        if nm and km > 200:
            cls_s = ",".join(CLS_NAMES[c] for c in sorted(cls))
            print(f"  {nm:<42} {km/1000:5.2f} km  bbox=({x1},{z1})..({x2},{z2})  [{cls_s}]")

    print("\n=== ZONES (bbox per poly, by type) ===")
    for t, boxes in sorted(zone_boxes.items()):
        print(f"  {t} ({ZONE_NAMES[t] if 0 <= t < 7 else '?'}): {len(boxes)} polys")
        for bb in boxes[:14]:
            print(f"      {bb[0]}  ({bb[1]},{bb[2]})..({bb[3]},{bb[4]})")

    print("\n=== WATER ===")
    for w in water_boxes:
        print(f"  {w}")

    print("\n=== PER-CHUNK PROFILE (n / median m2 / median h / long-flat godowns) ===")
    for cid, n, ma, mh, lf, big in per_chunk:
        bs = ", ".join(f"{a:.0f}m2@({x},{z}) h{h:.0f} {nm[:24]}" for a, x, z, h, nm in big)
        print(f"  {cid}  n={n:<5} medA={ma:<6.0f} medH={mh:<4.1f} lf={lf:<3} {bs}")

    print("\n=== NAMED BUILDINGS (all) ===")
    for nm, cx, cz, h, am, cid in sorted(named_buildings, key=lambda t: t[1]):
        print(f"  {cid} ({cx:>6},{cz:>6}) h={h:>5} a={am:>5} {nm[:56]}")


if __name__ == "__main__":
    main()
