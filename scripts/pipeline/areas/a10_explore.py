#!/usr/bin/env python3
"""a10_explore.py — W10 deep-dive exploration of area a10 (Southeast Dense Core).

Produces the data behind fleet/reports/w10-analysis.md:
  1. per-chunk building counts / floors / heights / roof colors
  2. wall-color histogram (is it a monoculture? which?)
  3. street-front inventory: buildings within N m of class<=6 roads
  4. named buildings (religious anchors etc.)
  5. zone polygons (parks) + road inventory by class
  6. ten candidate street-audit segments (for the variety audit)

Read-only. stdlib only.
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
    qx, qz = ax + t * dx, az + t * dz
    return math.hypot(px - qx, pz - qz)


def main():
    area = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a10":
            area = a
    chunks = area["chunks"]

    per_chunk = {}
    wall_colors = Counter()
    roof_colors = Counter()
    named = []
    zone_polys = []
    roads_by_class = defaultdict(list)   # class -> list of (chunk, pts_m, name)
    front_count = Counter()              # distance buckets
    tk_counts = Counter()
    tr_counts = Counter()
    sl_counts = Counter()

    for cid in sorted(chunks):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        roads_m = []
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            roads_m.append((pts, rd.get("cl", 0), rd.get("nm")))
            roads_by_class[rd.get("cl", 0)].append((cid, pts, rd.get("nm")))
        fc = Counter()
        hmax = 0
        for b in bs:
            if not b.get("p") or len(b["p"]) < 6:
                continue
            cx, cz = centroid_m(b, x0, z0)
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            fc[f] += 1
            hmax = max(hmax, hM)
            c = b.get("c")
            if c:
                # quantize to 16-level buckets to spot monocultures
                wall_colors[(c[0] // 16 * 16, c[1] // 16 * 16, c[2] // 16 * 16)] += 1
            rc = b.get("rc")
            if rc:
                roof_colors[(rc[0] // 16 * 16, rc[1] // 16 * 16, rc[2] // 16 * 16)] += 1
            if b.get("nm"):
                named.append((cid, b["nm"], round(cx), round(cz), f, round(hM, 1),
                              b.get("r", 0), round(ring_area_m2(b, x0, z0))))
            # street frontage distance (class <= 6)
            best = 1e9
            for pts, cl, _nm in roads_m:
                if cl > 6:
                    continue
                for k in range(len(pts) - 1):
                    d = seg_dist(cx, cz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                    if d < best:
                        best = d
            if best < 8:
                front_count["d<8m"] += 1
            elif best < 12:
                front_count["8-12m"] += 1
            elif best < 20:
                front_count["12-20m"] += 1
            elif best < 40:
                front_count["20-40m"] += 1
            else:
                front_count["d>40m"] += 1
        tk_counts[cid] = len(ch.get("tk", []))
        tr_counts[cid] = len(ch.get("tr", []))
        sl_counts[cid] = len(ch.get("sl", []))
        per_chunk[cid] = {"n": len(bs), "floors": dict(sorted(fc.items())),
                          "hMaxM": round(hmax, 1)}
        for z in ch.get("zn", []):
            if z.get("t") in (0, 1, 2, 3, 4):
                zone_polys.append((cid, z["t"], len(z["p"]) // 2))

    print("=== PER-CHUNK ===")
    for cid, v in per_chunk.items():
        print(f"  {cid}: n={v['n']:4d} floors={v['floors']} hMax={v['hMaxM']}m "
              f"tk={tk_counts[cid]} tr={tr_counts[cid]} sl={sl_counts[cid]}")

    print("\n=== WALL COLORS (16-level buckets, top 20) ===")
    for (r, g, b), n in wall_colors.most_common(20):
        print(f"  ({r:3d},{g:3d},{b:3d})  {n:6d}  {'#' + format(r, '02x') + format(g, '02x') + format(b, '02x')}")
    print(f"  distinct 16-level buckets: {len(wall_colors)}  total: {sum(wall_colors.values())}")

    print("\n=== ROOF COLORS (top 10) ===")
    for (r, g, b), n in roof_colors.most_common(10):
        print(f"  ({r:3d},{g:3d},{b:3d})  {n:6d}")

    print("\n=== STREET-FRONT BUILDINGS (nearest class<=6 road) ===")
    print(" ", dict(front_count))

    print("\n=== ROAD INVENTORY BY CLASS ===")
    for cl in sorted(roads_by_class):
        segs = roads_by_class[cl]
        km = 0.0
        for _cid, pts, _nm in segs:
            for k in range(len(pts) - 1):
                km += math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
        names = Counter(nm for _c, _p, nm in segs if nm)
        print(f"  class {cl}: {len(segs)} segs, {km/1000:.1f} km, names={dict(list(names.items())[:6])}")

    print("\n=== NAMED BUILDINGS (all, sorted by area) ===")
    for row in sorted(named, key=lambda r: -r[7])[:40]:
        print(f"  {row[0]} {row[1][:44]:<44} ({row[2]},{row[3]}) f{row[4]} h{row[5]}m "
              f"role{row[6]} A{row[7]}m2")

    print("\n=== NON-URBAN ZONES (park/forest/etc) ===")
    for z in zone_polys:
        print(f"  {z[0]} t={z[1]} pts={z[2]}")

    # ten-street audit candidates: longest class-5/6 named or unnamed segments spread over the area
    print("\n=== STREET-AUDIT CANDIDATES (10 spread across area) ===")
    cands = []
    for cl in (5, 6, 4, 2, 1):
        for cid, pts, nm in roads_by_class.get(cl, []):
            length = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                         for k in range(len(pts) - 1))
            midx = sum(p[0] for p in pts) / len(pts)
            midz = sum(p[1] for p in pts) / len(pts)
            cands.append((length, cl, cid, round(midx), round(midz), nm))
    cands.sort(reverse=True)
    picked = []
    for c in cands:
        if len(picked) >= 10:
            break
        if all(math.hypot(c[3] - p[3], c[4] - p[4]) > 350 for p in picked):
            picked.append(c)
    for c in picked:
        print(f"  len={c[0]:.0f}m class={c[1]} {c[2]} mid=({c[3]},{c[4]}) {c[5] or ''}")


if __name__ == "__main__":
    main()
