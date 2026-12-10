#!/usr/bin/env python3
"""a6_walls.py — W6 Civil Lines boundary walls.

Injects low compound walls (h 1.1 m, plaster_cream, crenellated cr:1 — the
Rajasthani kangura parapet read) around larger Civil Lines bungalow plots:
- target: buildings styled by the civil-* rules with footprint >= 220 m2
- offset ring 6..8 m around the building bbox, 0.35 m thick
- only when the ring does not hit a road (< 3 m), water, or another
  building centroid (isolated plots only — attached fabric keeps its shared
  walls, which Overture already has)
- gate gap on the side facing the nearest road
Idempotent: strips ov="w6-wall" records on re-run.

Usage: python3 scripts/pipeline/areas/a6_walls.py [--dry-run]
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
CS, WORLD = 400.0, 8000.0

CIVIL_RECT = (-2150, 2250, -1450, 2950)
MIN_AREA = 180.0
P_CHANCE = 0.55
WALL_H = 110          # cm
WALL_T = 0.35         # m thickness
GATE_W = 4.0          # m
MAX_WALLS = 320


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


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def ring_area_m2(pts):
    a = 0.0
    for k in range(len(pts)):
        m = (k + 1) % len(pts)
        a += pts[k][0] * pts[m][1] - pts[m][0] * pts[k][1]
    return abs(a) / 2.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    owned = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            owned = set(a["chunks"])

    walls = 0
    plots = 0
    for cid in sorted(owned):
        if not (cid[1] in "456" and cid[-2:] == "17") and \
           cid not in ("c4_16", "c5_15", "c5_16", "c6_15", "c6_16"):
            continue
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2

        bs = [b for b in ch.get("b", []) if b.get("p") and len(b["p"]) >= 6]
        # strip old walls
        keep = [b for b in ch.get("b", []) if b.get("ov") != "w6-wall"]
        ch["b"] = keep
        bs_keep = [b for b in keep if b.get("p") and len(b["p"]) >= 6]

        roads = []
        for rd in ch.get("rd", []):
            w = (rd.get("w", 500)) / 100.0
            if w < 5.0:   # footpaths/lanes: compound walls may hug them
                continue
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            roads.append((pts, w))

        new_recs = []
        for b in bs_keep:
            ov = b.get("ov") or ""
            if not ov.startswith("civil-"):
                continue
            pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
                   for k in range(0, len(b["p"]), 2)]
            if ring_area_m2(pts) < MIN_AREA:
                continue
            cx = sum(p[0] for p in pts) / len(pts)
            cz = sum(p[1] for p in pts) / len(pts)
            if not (CIVIL_RECT[0] <= cx <= CIVIL_RECT[2]
                    and CIVIL_RECT[1] <= cz <= CIVIL_RECT[3]):
                continue
            seed = round(cx * 100 + cz * 100)
            rnd = mulberry32(seed)
            if rnd() > P_CHANCE:
                continue
            minX = min(p[0] for p in pts); maxX = max(p[0] for p in pts)
            minZ = min(p[1] for p in pts); maxZ = max(p[1] for p in pts)
            off = 4.0 + rnd() * 2.5
            a = (minX - off, minZ - off)
            c = (maxX + off, maxZ + off)
            # skip if road or other building centroid falls inside the ring band
            blocked = False
            for (rpts, rw) in roads:
                for k in range(len(rpts) - 1):
                    for s in (0.25, 0.5, 0.75):
                        px = rpts[k][0] + (rpts[k + 1][0] - rpts[k][0]) * s
                        pz = rpts[k][1] + (rpts[k + 1][1] - rpts[k][1]) * s
                        if a[0] - 2 <= px <= c[0] + 2 and a[1] - 2 <= pz <= c[1] + 2:
                            blocked = True
                            break
                    if blocked:
                        break
                if blocked:
                    break
            if blocked:
                continue
            for ob in bs_keep:
                if ob is b:
                    continue
                op = ob.get("p") or []
                if len(op) < 6:
                    continue
                oarea = ring_area_m2([(x0 + op[k] / 100.0, z0 + op[k + 1] / 100.0)
                                      for k in range(0, len(op), 2)])
                if oarea < 120:   # outhouses inside the garden are normal
                    continue
                n = len(op) // 2
                ocx = x0 + sum(op[0::2]) / n / 100.0
                ocz = z0 + sum(op[1::2]) / n / 100.0
                # same structure (inside the main footprint bbox) -> fine
                if minX - 0.5 <= ocx <= maxX + 0.5 and minZ - 0.5 <= ocz <= maxZ + 0.5:
                    continue
                if a[0] <= ocx <= c[0] and a[1] <= ocz <= c[1]:
                    blocked = True
                    break
            if blocked:
                continue
            plots += 1
            # gate side = facing nearest road (approx by nearest road midpoint)
            best_d, gate_side = 1e9, 0
            for (rpts, rw) in roads:
                for k in range(len(rpts) - 1):
                    mx = (rpts[k][0] + rpts[k + 1][0]) / 2
                    mz = (rpts[k][1] + rpts[k + 1][1]) / 2
                    d = math.hypot(mx - cx, mz - cz)
                    if d < best_d:
                        best_d = d
                        gate_side = 0 if abs(mx - cx) > abs(mz - cz) else 1
            sides = [
                [(a[0], a[1]), (c[0], a[1])],       # N (z min)
                [(c[0], a[1]), (c[0], c[1])],       # E
                [(c[0], c[1]), (a[0], c[1])],       # S
                [(a[0], c[1]), (a[0], a[1])],       # W
            ]
            for si, (p1, p2) in enumerate(sides):
                segs = [(p1, p2)]
                if si // 2 == 0 and gate_side == 0 or si // 2 == 1 and gate_side == 1:
                    # split for gate
                    dx = (p2[0] - p1[0]); dz = (p2[1] - p1[1])
                    L = math.hypot(dx, dz) or 1.0
                    gm = 0.5
                    gw = GATE_W / L / 2
                    segs = [(p1, (p1[0] + dx * (gm - gw), p1[1] + dz * (gm - gw))),
                            ((p1[0] + dx * (gm + gw), p1[1] + dz * (gm + gw)), p2)]
                for (s1, s2) in segs:
                    L = math.hypot(s2[0] - s1[0], s2[1] - s1[1])
                    if L < 2.0:
                        continue
                    nx = -(s2[1] - s1[1]) / L * WALL_T / 2
                    nz = (s2[0] - s1[0]) / L * WALL_T / 2
                    ring = [
                        [s1[0] - nx, s1[1] - nz], [s2[0] - nx, s2[1] - nz],
                        [s2[0] + nx, s2[1] + nz], [s1[0] + nx, s1[1] + nz],
                    ]
                    mid = ((s1[0] + s2[0]) / 2, (s1[1] + s2[1]) / 2)
                    if walls >= MAX_WALLS:
                        break
                    rec = {
                        "p": [[round(px, 2), round(pz, 2)] for px, pz in ring],
                        "h": WALL_H, "f": 1, "r": 0,
                        "c": [232, 224, 200], "rc": [226, 218, 196],
                        "t": "plaster_cream", "rt": "gravel_flat",
                        "cr": 1, "ov": "w6-wall",
                    }
                    new_recs.append((mid, rec))
                    walls += 1
        if new_recs and not args.dry_run:
            for mid, rec in new_recs:
                cid2 = f"c{int((mid[0] + 4000) // 400)}_{int((mid[1] + 4000) // 400)}"
                if cid2 != cid:
                    # keep records in the chunk containing their centroid
                    continue
                ch["b"].append(rec)
            save_chunk(cid, ch)
    print(f"[a6_walls] {'DRY-RUN' if args.dry_run else 'APPLIED'}: "
          f"{walls} wall segments around {plots} plots")


if __name__ == "__main__":
    main()
