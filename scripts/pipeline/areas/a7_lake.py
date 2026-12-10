#!/usr/bin/env python3
"""a7_lake.py — W7 Sagar Lake pocket: shore fabric only (a7, chunk c7_18).

Sagar Lake (world -997.2, 3543.2): the water polygon is W11's domain — this
script touches ONLY the shore: a park `zn` disc (r 46 m) so the lake bed +
immediate shore tints green instead of gray urban, a mixed palm/broadleaf
shore ring at r 48-57, and scrub spots at r 58-68 (the dry shore edge).

Trees skip building footprints (+1.5 m), road corridors (w/2 + 2 m) and
existing trees within 2.5 m. Cap 400/chunk. Idempotent: zone disc matched by
centroid; ring trees are recomputed wholesale (previous ring identified by
distance bands 47-70 m from the lake center).
"""
from __future__ import annotations

import gzip
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")

CID = "c7_18"
LX, LZ = -997.2, 3543.2
R_ZONE = 48.0
R_RING_IN, R_RING_OUT = 40.0, 52.0
R_SCRUB_IN, R_SCRUB_OUT = 53.0, 66.0
CAP = 400


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def main():
    i, j = 7, 18
    x0, z0 = -4000 + 400 * i, -4000 + 400 * j
    ch = load_chunk(CID)

    # --- zone disc (idempotent: reuse if a park zone already covers the center)
    covered = False
    for z in ch.get("zn", []):
        if z.get("t") != 0:
            continue
        pts = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
               for k in range(0, len(z["p"]), 2)]
        if any(math.hypot(px - LX, pz - LZ) < 5 for (px, pz) in pts) or (
                min(p[0] for p in pts) <= LX <= max(p[0] for p in pts) and
                min(p[1] for p in pts) <= LZ <= max(p[1] for p in pts)):
            covered = True
            break
    zone_action = "already covered"
    if not covered:
        disc = []
        for k in range(20):
            a = k * (2 * math.pi / 20)
            disc.append((LX + R_ZONE * math.cos(a), LZ + R_ZONE * math.sin(a)))
        p = []
        for pt in disc:
            p.append(int(round((pt[0] - x0) * 100)))
            p.append(int(round((pt[1] - z0) * 100)))
        ch.setdefault("zn", []).append({"p": p, "t": 0})
        zone_action = f"added disc r={R_ZONE}"

    # --- trees: strip previous ring (r 47..70 band), then rebuild
    tr = []
    stripped = 0
    for t in ch.get("tr", []):
        wx, wz = x0 + t[0] / 100.0, z0 + t[1] / 100.0
        d = math.hypot(wx - LX, wz - LZ)
        if 39.0 <= d <= 67.0:
            stripped += 1
            continue
        tr.append(t)

    buildings = []
    for b in ch.get("b", []):
        xs = [x0 + b["p"][k] / 100.0 for k in range(0, len(b["p"]), 2)]
        zs = [z0 + b["p"][k + 1] / 100.0 for k in range(0, len(b["p"]), 2)]
        buildings.append((min(xs) - 1.5, min(zs) - 1.5, max(xs) + 1.5, max(zs) + 1.5))
    roads = []
    for rd in ch.get("rd", []):
        roads.append(([(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                       for k in range(0, len(rd["pts"]), 2)],
                      (rd.get("w", 0) or 350) / 100.0))

    def blocked(px, pz, road_margin=2.0, tree_gap=2.5):
        for (bx0, bz0, bx1, bz1) in buildings:
            if bx0 <= px <= bx1 and bz0 <= pz <= bz1:
                return True
        for pts, w in roads:
            need = w / 2.0 + road_margin
            for k in range(len(pts) - 1):
                if seg_dist(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]) < need:
                    return True
        for t in tr:
            if math.hypot(x0 + t[0] / 100.0 - px, z0 + t[1] / 100.0 - pz) < tree_gap:
                return True
        return False

    rnd = random.Random(75531)
    ring, scrub = 0, 0
    # continuous shore ring: every ~7.5 m of arc
    circum = 2 * math.pi * ((R_RING_IN + R_RING_OUT) / 2)
    n = int(circum / 6.0)
    for k in range(n):
        a = k * (2 * math.pi / n) + rnd.uniform(-0.05, 0.05)
        r = R_RING_IN + rnd.random() * (R_RING_OUT - R_RING_IN)
        px, pz = LX + r * math.cos(a), LZ + r * math.sin(a)
        if blocked(px, pz, road_margin=0.6, tree_gap=2.0):
            continue
        kind = 1 if rnd.random() < 0.45 else 0
        scale = 110 + rnd.random() * 30 if kind == 1 else 120 + rnd.random() * 40
        tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                   int(round(scale)), kind])
        ring += 1
    for k in range(12):
        a = rnd.random() * 2 * math.pi
        r = R_SCRUB_IN + rnd.random() * (R_SCRUB_OUT - R_SCRUB_IN)
        px, pz = LX + r * math.cos(a), LZ + r * math.sin(a)
        if blocked(px, pz, road_margin=1.0, tree_gap=2.0):
            continue
        tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                   int(round(65 + rnd.random() * 25)), 2])
        scrub += 1

    if len(tr) > CAP:
        tr = tr[:CAP]
    ch["tr"] = tr
    save_chunk(CID, ch)
    print(f"sagar lake: zone={zone_action}, ring trees={ring}, scrub={scrub}, "
          f"stripped={stripped}, trees now {len(tr)}/{CAP}")


if __name__ == "__main__":
    main()
