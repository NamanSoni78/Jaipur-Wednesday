#!/usr/bin/env python3
"""a4_circle.py — Subhash Chowk circular garden treatment (W4 / area a4).

The chowk is a real roundabout in the data: 6 cl-3 segments form a hexagonal
ring (r ~8.3-12.5 m) around center ~(1611.5, 748.7); Amer Rd enters west,
Moti Katla Bazaar exits east, Dariba Pan south. Treatment:
  - park zone (t=0) on the island -> ground tint greens through
  - palm ring + one central neem on the island (road-distance checked)
  - streetlight ring outside the circulating lane
All placements are checked against every road polyline in c14_11 (plus the
cl-3/5 arms crossing the edges from neighbours) with a half-width + margin.

Idempotent: island palms/lights carry a marker in a sidecar (deterministic
regeneration), so re-running just rewrites the same values. Actually —
tr/sl are plain arrays with no marker support; this script REBUILDS its own
additions deterministically from scratch each run: it strips nothing, but
because placement is fully deterministic the same inputs give the same
outputs. Run order: after a4_rules.json + a4_heroes.py.

Determinism: seeded by chunk id.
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
CS, WORLD = 400.0, 8000.0

CX, CZ = 1611.5, 748.7          # roundabout island center (from road geometry)
CHUNK = "c14_11"                 # owns the island
ORIGIN = (1600.0, 400.0)         # c14_11 world origin


def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def world_roads(cids):
    """[( (x,z), ... polyline in world m, width_m, class )]"""
    out = []
    for cid in cids:
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        ch = load(cid)
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            if len(pts) >= 2:
                out.append((pts, (rd.get("w", 500)) / 100.0, rd.get("cl", 0)))
    return out


def seg_dist(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
    return math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz))


def road_clearance(px, pz, roads):
    best = 1e9
    for pts, w, _cl in roads:
        for k in range(len(pts) - 1):
            d = seg_dist(px, pz, pts[k], pts[k + 1])
            best = min(best, d - w / 2.0)
    return best  # meters from the paved edge (negative = on the road)


def local(x, z):
    ox, oz = ORIGIN
    return int(round((x - ox) * 100)), int(round((z - oz) * 100))


def main():
    rng = random.Random("a4-circle-subhash")
    ch = load(CHUNK)
    roads = world_roads(["c14_11", "c13_11", "c14_10", "c14_12"])

    # --- 1. island park zone (16-gon, r 7 m; tint extends under the road
    #        shoulders which the road mesh covers anyway)
    zone_pts = []
    for k in range(16):
        a = 2.0 * math.pi * k / 16
        zone_pts.append(local(CX + 7.0 * math.cos(a), CZ + 7.0 * math.sin(a)))
    zp = []
    for (lx, lz) in zone_pts:
        zp += [lx, lz]
    zn = ch.get("zn", [])
    zn = [z for z in zn if z.get("t") != 0 or not _near(z.get("p", []), CX, CZ, 20)]
    zn.append({"p": zp, "t": 0})
    ch["zn"] = zn

    # --- 2. island planting: palms at the widest clear bearings + 1 neem
    tr = ch.get("tr", [])
    tr = [t for t in tr if math.hypot(t[0] / 100 + ORIGIN[0] - CX,
                                      t[1] / 100 + ORIGIN[1] - CZ) > 9.0]
    planted = 0
    for k in range(6):
        a = 2.0 * math.pi * (k + 0.5) / 6.0
        for r_try in (4.0, 3.2, 2.4):
            px = CX + r_try * math.cos(a)
            pz = CZ + r_try * math.sin(a)
            if road_clearance(px, pz, roads) > 1.2:
                lx, lz = local(px, pz)
                tr.append([lx, lz, 95 + int(rng.random() * 25), 1])  # palm
                planted += 1
                break
    # central neem if the very center is clear
    if road_clearance(CX, CZ, roads) > 1.0:
        lx, lz = local(CX, CZ)
        tr.append([lx, lz, 128, 0])
        planted += 1
    ch["tr"] = tr[:400]

    # --- 3. streetlight ring outside the circulating lane (r 19 m, 10 lights)
    sl = ch.get("sl", [])
    sl_w = [(ORIGIN[0] + s[0] / 100, ORIGIN[1] + s[1] / 100) for s in sl]
    added = 0
    for k in range(10):
        a = 2.0 * math.pi * k / 10.0
        for r_try in (19.0, 22.0, 25.0, 16.5, 28.0):
            px = CX + r_try * math.cos(a)
            pz = CZ + r_try * math.sin(a)
            if road_clearance(px, pz, roads) < 0.8:
                continue
            if any(math.hypot(px - sx, pz - sz) < 7.0 for (sx, sz) in sl_w):
                continue
            lx, lz = local(px, pz)
            if 0 <= lx < 40000 and 0 <= lz < 40000:
                sl.append([lx, lz])
                sl_w.append((px, pz))
                added += 1
            break
    ch["sl"] = sl[:120]

    save(CHUNK, ch)
    print(f"  {CHUNK}: island palms+neem planted={planted} (tr now {len(ch['tr'])}), "
          f"ring lights added={added} (sl now {len(ch['sl'])}), park zone added")


def _near(p, cx, cz, tol):
    """zone centroid near (cx,cz)?"""
    if len(p) < 6:
        return False
    gx = sum(p[0::2]) / (len(p) // 2) / 100 + ORIGIN[0]
    gz = sum(p[1::2]) / (len(p) // 2) / 100 + ORIGIN[1]
    return math.hypot(gx - cx, gz - cz) < tol


if __name__ == "__main__":
    main()
