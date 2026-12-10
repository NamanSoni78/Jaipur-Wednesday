#!/usr/bin/env python3
"""a7_trees.py — W7 mature tree canopy: avenue rows along a7's lanes.

The identity of the C-Scheme quarter is the tree canopy: broadleaf avenue
rows (scale 1.2-1.6) lining the Marg lanes, palm accents on the main streets
and at gates. This walks every drivable road polyline (class 4/5/6/7) in all
24 a7 chunks at 13.5 m spacing and drops paired trees at offset
w/2 + 4.2 m on both sides.

Exclusions per tree: road corridors of ANY class (w/2 + 2.2 m), building
footprints (+1.5 m), water, existing trees within 2.5 m, the Statue Circle
garden (r 62, authored by a7_circle.py), the Central Park lawn rect
(authored by a7_park.py), the Sagar Lake shore band (r 55, a7_lake.py), and
out-of-chunk coordinates.

Kinds: broadleaf by default; palms at 20% on class-4 named streets
(Prithviraj/Bhagwandas/Ashok/Sardar Patel/Jacob), 8% elsewhere.
Cap: 400 trees/chunk total (existing kept first; if over cap, existing trees
with the smallest scale are dropped to make room for the designed rows).

Deterministic: per-chunk seed = crc32(chunk id). Idempotent: trees added by
a previous run are NOT tagged (the tr format has no slot), so re-running can
stack duplicates — run this LAST among the a7_* tree scripts and only once
per world rebuild.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import random
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")

CS = 400.0
WORLD = 8000.0
CAP = 400
SPACING = 13.5
OFFSET = 4.2
ROAD_CLASSES = (4, 5, 6, 7)
PALM_STREETS = ("prithviraj", "bhagwandas", "ashok", "sardar patel", "jacob",
                "motidungri", "sawai mansingh")
CIRCLE_X, CIRCLE_Z, CIRCLE_R = 57.4, 3932.4, 62.0
LAWN = (435, 3835, 605, 3950)
LAKE_X, LAKE_Z, LAKE_R = -997.2, 3543.2, 55.0


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def origin(cid):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    return -4000 + 400 * i, -4000 + 400 * j


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def point_in_poly(px, pz, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def main():
    areas = json.load(open(AREAS))
    area = [a for a in areas["areas"] if a["id"] == "a7"][0]
    out = {}
    for cid in area["chunks"]:
        ch = load_chunk(cid)
        x0, z0 = origin(cid)
        tr = ch.get("tr", [])
        buildings = []
        for b in ch.get("b", []):
            xs = [x0 + b["p"][k] / 100.0 for k in range(0, len(b["p"]), 2)]
            zs = [z0 + b["p"][k + 1] / 100.0 for k in range(0, len(b["p"]), 2)]
            buildings.append((min(xs) - 1.5, min(zs) - 1.5, max(xs) + 1.5, max(zs) + 1.5))
        roads = []
        for rd in ch.get("rd", []):
            roads.append(([(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                           for k in range(0, len(rd["pts"]), 2)],
                          rd.get("cl", 0), (rd.get("w", 0) or 350) / 100.0,
                          (rd.get("nm") or "").lower()))
        water = []
        for w in ch.get("wa", []):
            water.append([(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0)
                          for k in range(0, len(w["p"]), 2)])

        def blocked(px, pz):
            if math.hypot(px - CIRCLE_X, pz - CIRCLE_Z) < CIRCLE_R:
                return True
            if math.hypot(px - LAKE_X, pz - LAKE_Z) < LAKE_R:
                return True
            if LAWN[0] <= px <= LAWN[2] and LAWN[1] <= pz <= LAWN[3]:
                return True
            if not (x0 <= px <= x0 + 400 and z0 <= pz <= z0 + 400):
                return True
            for (bx0, bz0, bx1, bz1) in buildings:
                if bx0 <= px <= bx1 and bz0 <= pz <= bz1:
                    return True
            for pts, cl, w, nm in roads:
                need = w / 2.0 + 2.2
                for k in range(len(pts) - 1):
                    if seg_dist(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]) < need:
                        return True
            for poly in water:
                if point_in_poly(px, pz, poly):
                    return True
            for t in tr:
                if math.hypot(x0 + t[0] / 100.0 - px, z0 + t[1] / 100.0 - pz) < 2.5:
                    return True
            return False

        rnd = random.Random(zlib.crc32(cid.encode()))
        added = [0, 0]  # broadleaf, palm
        for pts, cl, w, nm in roads:
            if cl not in ROAD_CLASSES or w < 3.0 or len(pts) < 2:
                continue
            palm_p = 0.20 if (cl == 4 and any(s in nm for s in PALM_STREETS)) else \
                     (0.12 if cl == 4 else 0.08)
            # arclength walk
            length = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                         for k in range(len(pts) - 1))
            n = max(1, int(length / SPACING))
            for s in range(n):
                target = (s + 0.5) * length / n
                # locate the point at arclength `target`
                acc = 0.0
                px = pz = None
                for k in range(len(pts) - 1):
                    seg = math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                    if acc + seg >= target or k == len(pts) - 2:
                        u = 0.0 if seg == 0 else (target - acc) / seg
                        u = max(0.0, min(1.0, u))
                        px = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * u
                        pz = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * u
                        dx, dz = (pts[k + 1][0] - pts[k][0]) / seg if seg else 1.0, \
                                 (pts[k + 1][1] - pts[k][1]) / seg if seg else 0.0
                        break
                    acc += seg
                if px is None:
                    continue
                nx, nz = -dz, dx
                off = w / 2.0 + OFFSET + rnd.uniform(-1.2, 1.2)
                for side in (1.0, -1.0):
                    qx = px + nx * off * side + (rnd.random() * 2 - 1)
                    qz = pz + nz * off * side + (rnd.random() * 2 - 1)
                    if blocked(qx, qz):
                        continue
                    if rnd.random() < palm_p:
                        kind, scale = 1, 110 + rnd.random() * 30
                    else:
                        kind, scale = 0, 120 + rnd.random() * 45
                    tr.append([int(round((qx - x0) * 100)), int(round((qz - z0) * 100)),
                               int(round(scale)), kind])
                    added[kind] += 1

        # cap: designed rows appended last; if over, drop existing smallest scale
        if len(tr) > CAP:
            designed = tr[len(tr) - (added[0] + added[1]):]
            existing = tr[:len(tr) - (added[0] + added[1])]
            existing_sorted = sorted(existing, key=lambda t: -(t[2] if len(t) > 2 else 100))
            tr = designed + existing_sorted[:max(0, CAP - len(designed))]
        ch["tr"] = tr
        save_chunk(cid, ch)
        out[cid] = {"existing": len(ch.get("tr", [])) - (added[0] + added[1]),
                    "addedBroadleaf": added[0], "addedPalm": added[1],
                    "treesNow": len(tr)}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
