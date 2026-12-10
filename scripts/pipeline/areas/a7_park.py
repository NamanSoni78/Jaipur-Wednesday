#!/usr/bin/env python3
"""a7_park.py — W7 Central Park zone expansion + plantation grid (a7).

Central Park's captured area (world z 3809..4000 band, between Bhagwandas
Road x~73 and the forest strips x~800): the ground sampler needs park `zn`
polys to tint green. The pipeline left holes between the forest strips —
this script fills them with park polygons (c10_19, c11_19, c12_19).

Tree work: the real park has big open lawns + tree belts, so the random
forest scatter inside the lawn center (c11_19) is CLEARED and replaced by a
plantation GRID (22 x 17 m cells, jittered) over the park band minus the
lawn rect — plus palm accents along the west gate (Bhagwandas side).

Exclusions for grid nodes: lawn rect, buildings (+3 m), road corridors
(w/2 + 2 m), water, existing trees within 2.5 m. Cap 400/chunk.

Idempotent: park zones carry t=0 and are matched/deduped by their bbox;
grid trees are recomputed wholesale (existing scatter inside the grid band
is preserved; the script only removes lawn-rect trees).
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
CS = 400.0
WORLD = 8000.0
CAP = 400

# world-meter rects: (chunk, x0, z0, x1, z1) park zone fills
PARK_ZONES = [
    ("c10_19", 60, 3855, 268, 4000),    # west band (Statue Circle -> forest strip)
    ("c11_19", 642, 3809, 690, 3970),   # gap between forest core and east forest
    ("c12_19", 800, 3809, 856, 4000),   # gap east of park core (Moti Dungri green)
]

# plantation grid (world rect) + the open lawn kept clear
GRID_RECT = (90, 3860, 645, 3995)
LAWN_RECT = (435, 3835, 605, 3950)
GRID_DX, GRID_DZ = 22.0, 17.0
LAKE_X, LAKE_Z, LAKE_R = -997.2, 3543.2, 50.0  # (informational; lake script owns it)

PARK_CHUNKS = ["c10_19", "c11_19"]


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


def main():
    zones_added = {}
    for (cid, zx0, zz0, zx1, zz1) in PARK_ZONES:
        ch = load_chunk(cid)
        x0, z0 = origin(cid)
        # skip if an equivalent zone already covers the rect center
        cx, cz = (zx0 + zx1) / 2, (zz0 + zz1) / 2
        already = False
        for z in ch.get("zn", []):
            if z.get("t") != 0:
                continue
            pts = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                   for k in range(0, len(z["p"]), 2)]
            xs = [p[0] for p in pts]
            zs = [p[1] for p in pts]
            if min(xs) - 5 <= cx <= max(xs) + 5 and min(zs) - 5 <= cz <= max(zs) + 5:
                already = True
                break
        if already:
            zones_added[cid] = "already covered"
            continue
        p = []
        for (px, pz) in ((zx0, zz0), (zx1, zz0), (zx1, zz1), (zx0, zz1)):
            p.append(int(round((px - x0) * 100)))
            p.append(int(round((pz - z0) * 100)))
        ch.setdefault("zn", []).append({"p": p, "t": 0})
        save_chunk(cid, ch)
        zones_added[cid] = f"added {zx0},{zz0} -> {zx1},{zz1}"

    # plantation grid + lawn clearing + west-gate palms
    summary = {}
    for cid in PARK_CHUNKS:
        ch = load_chunk(cid)
        x0, z0 = origin(cid)
        tr = ch.get("tr", [])
        # lawn clear
        before = len(tr)
        kept = []
        for t in tr:
            wx, wz = x0 + t[0] / 100.0, z0 + t[1] / 100.0
            if (LAWN_RECT[0] <= wx <= LAWN_RECT[2] and LAWN_RECT[1] <= wz <= LAWN_RECT[3]):
                continue
            kept.append(t)
        tr = kept
        cleared = before - len(tr)

        # collision data
        buildings = []
        for b in ch.get("b", []):
            xs = [x0 + b["p"][k] / 100.0 for k in range(0, len(b["p"]), 2)]
            zs = [z0 + b["p"][k + 1] / 100.0 for k in range(0, len(b["p"]), 2)]
            buildings.append((min(xs) - 3, min(zs) - 3, max(xs) + 3, max(zs) + 3))
        roads = []
        for rd in ch.get("rd", []):
            roads.append(([(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                           for k in range(0, len(rd["pts"]), 2)],
                          (rd.get("w", 0) or 350) / 100.0))
        water = []
        for w in ch.get("wa", []):
            water.append([(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0)
                          for k in range(0, len(w["p"]), 2)])
        existing = [(x0 + t[0] / 100.0, z0 + t[1] / 100.0) for t in tr]

        def blocked(px, pz):
            if not (x0 <= px <= x0 + 400 and z0 <= pz <= z0 + 400):
                return True
            gx0, gz0, gx1, gz1 = GRID_RECT
            if not (gx0 <= px <= gx1 and gz0 <= pz <= gz1):
                return True
            lx0, lz0, lx1, lz1 = LAWN_RECT
            if lx0 <= px <= lx1 and lz0 <= pz <= lz1:
                return True
            for (bx0, bz0, bx1, bz1) in buildings:
                if bx0 <= px <= bx1 and bz0 <= pz <= bz1:
                    return True
            for pts, w in roads:
                need = w / 2.0 + 2.0
                for k in range(len(pts) - 1):
                    if seg_dist(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]) < need:
                        return True
            for poly in water:
                n = len(poly)
                inside = False
                j2 = n - 1
                for i2 in range(n):
                    xi, zi = poly[i2]
                    xj, zj = poly[j2]
                    if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
                        inside = not inside
                    j2 = i2
                if inside:
                    return True
            for (ex, ez) in existing:
                if math.hypot(px - ex, pz - ez) < 2.5:
                    return True
            return False

        rnd = random.Random(97 + int(cid[1:cid.index('_')]) * 31 + int(cid[cid.index('_') + 1:]))
        gx0, gz0, gx1, gz1 = GRID_RECT
        added = 0
        gx = gx0 + rnd.uniform(0, GRID_DX)
        while gx < gx1:
            gz = gz0 + rnd.uniform(0, GRID_DZ)
            while gz < gz1:
                px = gx + (rnd.random() * 6 - 3)
                pz = gz + (rnd.random() * 6 - 3)
                if 0 <= px - x0 <= 400 and 0 <= pz - z0 <= 400:
                    if not blocked(px, pz):
                        tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                                   int(round(105 + rnd.random() * 40)), 0])
                        existing.append((px, pz))
                        added += 1
                gz += GRID_DZ
            gx += GRID_DX

        # west-gate palms (Bhagwandas side of the park)
        palms = 0
        pz = 3870.0
        while pz < 3995:
            px, pz2 = 95.0, pz + rnd.uniform(-3, 3)
            if not blocked(px, pz2):
                tr.append([int(round((px - x0) * 100)), int(round((pz2 - z0) * 100)),
                           int(round(110 + rnd.random() * 25)), 1])
                palms += 1
            pz += 18.0

        # cap
        if len(tr) > CAP:
            tr = tr[:CAP]
        ch["tr"] = tr
        save_chunk(cid, ch)
        summary[cid] = {"lawnCleared": cleared, "gridTrees": added, "gatePalms": palms,
                        "treesNow": len(tr)}

    print("zones:", json.dumps(zones_added))
    print("park:", json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
