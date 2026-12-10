#!/usr/bin/env python3
"""a6_trees.py — W6 greenery pass for area a6.

1. Injects REAL park/garden zone polys (from the OSM extracts —
   Collectorate Circle Park, Indoor Park, recreation grounds, Kanvar Kanan
   edges) as `zn` t=0 records so the ground tint goes green.
2. Adds the tree canopy:
   - Civil Lines quarter: mature broadleaf canopy, 60-150/chunk
     (garden clusters around bungalows + street rows)
   - Bani Park + north dense housing: street trees kind 0, 40-80/chunk
   - Dravyavati Bird Park + Kanvar Kanan: dense park canopy
3. Respects: cap 400/chunk, no trees inside building footprints (+1 m),
   on roads (< w/2 + 1.5 m), in water (+2 m), or within 4 m of an existing
   tree. Deterministic per-chunk seeds.
Idempotent via the sidecar state (scripts/pipeline/areas/a6_tr_state.json):
per chunk it records how many trailing tr entries this script added and the
first of them; on re-run those are stripped and re-grown. After a fresh
pipeline rebuild the marker mismatches and nothing is stripped.

Usage: python3 scripts/pipeline/areas/a6_trees.py [--dry-run]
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
STATE = os.path.join(HERE, "a6_tr_state.json")
CS, WORLD = 400.0, 8000.0
TR_CAP = 400

CIVIL_RECT = (-2150, 2250, -1450, 2950)
BP_RECT = (-2900, 1350, -1650, 2250)
NORTH_RECT = (-4000, 1200, -1100, 1650)
BIRD_PARK = (-3210, 1420, -3010, 1610)
KANVAR_KANAN = (-2640, 1810, -2440, 1940)
ST_ANDREWS = (-660, 1820, -470, 1970)

# real OSM parks/gardens (world m, from scripts/osm_*.xml) -> zn t=0
PARK_POLYS = [
    # Collectorate Circle Park (Civil Lines)
    [(-1932, 2400), (-1812, 2400), (-1812, 2520), (-1932, 2520)],
    # garden west of the court
    [(-1941, 2115), (-1898, 2115), (-1898, 2161), (-1941, 2161)],
    # Indoor park (Bani Park south)
    [(-2158, 2034), (-1994, 2034), (-1994, 2121), (-2158, 2121)],
    # park between Civil Lines lanes
    [(-1379, 2156), (-1247, 2156), (-1247, 2293), (-1379, 2293)],
    # sri ram colony park
    [(-724, 2328), (-674, 2328), (-674, 2392), (-724, 2392)],
    # recreation ground (Pareek college campus)
    [(-1063, 1890), (-883, 1890), (-883, 2072), (-1063, 2072)],
    # St Andrew's churchyard
    [(-620, 1840), (-500, 1840), (-500, 1950), (-620, 1950)],
    # park by the station approach
    [(-2115, 3188), (-2028, 3188), (-2028, 3200), (-2115, 3200)],
]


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


def point_in_poly(px, pz, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def clip_poly_rect(poly, x0, z0, x1, z1):
    """Sutherland-Hodgman clip of a world poly to a chunk rect."""
    def clip_edge(pts, keep_inside):
        out = []
        n = len(pts)
        if n == 0:
            return out
        for k in range(n):
            cur = pts[k]
            nxt = pts[(k + 1) % n]
            cin = keep_inside(cur)
            nin = keep_inside(nxt)
            if cin:
                out.append(cur)
            if cin != nin:
                # intersect edge cur->nxt with the line keep_inside==0
                # linear search along the edge
                lo, hi = 0.0, 1.0
                for _ in range(24):
                    mid = (lo + hi) / 2
                    px = cur[0] + (nxt[0] - cur[0]) * mid
                    pz = cur[1] + (nxt[1] - cur[1]) * mid
                    if keep_inside((px, pz)):
                        lo = mid
                    else:
                        hi = mid
                out.append((cur[0] + (nxt[0] - cur[0]) * lo,
                            cur[1] + (nxt[1] - cur[1]) * lo))
        return out
    for edge in (lambda p: p[0] >= x0, lambda p: p[0] <= x1,
                 lambda p: p[1] >= z0, lambda p: p[1] <= z1):
        poly = clip_edge(poly, edge)
    return poly


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    owned = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            owned = set(a["chunks"])

    total_trees = 0
    zones_added = 0
    state = {}
    if os.path.exists(STATE):
        try:
            state = json.load(open(STATE))
        except Exception:
            state = {}

    for cid in sorted(owned):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        x1, z1 = x0 + 400, z0 + 400
        dirty = False

        # --- park zones (clipped to this chunk)
        zn = ch.setdefault("zn", [])
        if len(zn) < 22:
            for poly in PARK_POLYS:
                clipped = clip_poly_rect(poly, x0, z0, x1, z1)
                if len(clipped) >= 3:
                    # bbox must actually overlap and be inside a6
                    bx0 = min(p[0] for p in clipped); bx1 = max(p[0] for p in clipped)
                    bz0 = min(p[1] for p in clipped); bz1 = max(p[1] for p in clipped)
                    if bx1 - bx0 < 4 and bz1 - bz0 < 4:
                        continue
                    lp = []
                    for px, pz in clipped:
                        lp.extend([int(round((px - x0) * 100)),
                                   int(round((pz - z0) * 100))])
                    zn.append({"p": lp, "t": 0})
                    zones_added += 1
                    dirty = True

        # --- trees: strip previous w6 injections (sidecar state)
        tr = ch.get("tr", [])
        prev = state.get(cid)
        if prev and prev["n"] <= len(tr) and tr[len(tr) - prev["n"]] == prev["first"]:
            tr = tr[:len(tr) - prev["n"]]
        added = 0

        # build occupancy: building polys (bbox test), roads, water
        bld_bboxes = []
        for b in ch.get("b", []):
            p = b.get("p") or []
            if len(p) < 6:
                continue
            xs = [x0 + p[k] / 100.0 for k in range(0, len(p), 2)]
            zs = [z0 + p[k + 1] / 100.0 for k in range(0, len(p), 2)]
            bld_bboxes.append((min(xs) - 1, min(zs) - 1, max(xs) + 1, max(zs) + 1,
                               [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0)
                                for k in range(0, len(p), 2)]))
        roads = []
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            roads.append((pts, (rd.get("w", 500)) / 100.0))
        waters = []
        for wa in ch.get("wa", []):
            poly = [(x0 + wa["p"][k] / 100.0, z0 + wa["p"][k + 1] / 100.0)
                    for k in range(0, len(wa["p"]), 2)]
            if len(poly) >= 3:
                waters.append(poly)
        existing = [(x0 + t[0] / 100.0, z0 + t[1] / 100.0) for t in tr]

        def free(px, pz):
            for (bx0, bz0, bx1, bz1, poly) in bld_bboxes:
                if bx0 <= px <= bx1 and bz0 <= pz <= bz1:
                    if point_in_poly(px, pz, poly):
                        return False
            for (pts, w) in roads:
                hw = w / 2 + 1.5
                for k in range(len(pts) - 1):
                    if seg_dist(px, pz, pts[k][0], pts[k][1],
                                pts[k + 1][0], pts[k + 1][1]) < hw:
                        return False
            for poly in waters:
                if point_in_poly(px, pz, poly):
                    return False
            for (ex, ez) in existing:
                if (ex - px) ** 2 + (ez - pz) ** 2 < 16:
                    return False
            return True

        def add_tree(px, pz, scale, kind):
            nonlocal added, existing
            if len(tr) + added >= TR_CAP:
                return False
            if not (x0 <= px < x1 and z0 <= pz < z1):
                return False
            if not free(px, pz):
                return False
            tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                       int(scale), kind])
            existing.append((px, pz))
            added += 1
            return True

        # growth targets per zone (fraction of chunk covered)
        def frac_in_rect(r):
            ix0 = max(r[0], x0); ix1 = min(r[2], x1)
            iz0 = max(r[1], z0); iz1 = min(r[3], z1)
            if ix1 <= ix0 or iz1 <= iz0:
                return 0.0
            return (ix1 - ix0) * (iz1 - iz0) / (400.0 * 400.0)

        seed = i * 100 + j + 7777
        rnd = mulberry32(seed)

        # Civil Lines: clusters around gabled white bungalows + rows on lanes
        f_civil = frac_in_rect(CIVIL_RECT)
        if f_civil > 0.02:
            target = int(60 + 90 * f_civil)  # 60..150 by coverage
            tries = 0
            while added < target * f_civil * 2 and tries < target * 30:
                tries += 1
                px = x0 + rnd() * 400
                pz = z0 + rnd() * 400
                if not (CIVIL_RECT[0] <= px <= CIVIL_RECT[2]
                        and CIVIL_RECT[1] <= pz <= CIVIL_RECT[3]):
                    continue
                # bias: near a civil building corner (garden edge)
                near = None
                for (bx0, bz0, bx1, bz1, poly) in bld_bboxes:
                    if bx1 - bx0 > 60 or bz1 - bz0 > 60:
                        continue
                    if bx0 - 9 <= px <= bx1 + 9 and bz0 - 9 <= pz <= bz1 + 9:
                        near = (bx0, bz0, bx1, bz1)
                        break
                if near and rnd() < 0.72:
                    add_tree(px, pz, 110 + rnd() * 45, 0)
                elif not near:
                    # street row candidate: keep only if within 12 m of a lane
                    ok = False
                    for (pts, w) in roads:
                        if w > 8:
                            continue
                        for k in range(len(pts) - 1):
                            d = seg_dist(px, pz, pts[k][0], pts[k][1],
                                         pts[k + 1][0], pts[k + 1][1])
                            if d < 14:
                                ok = True
                                break
                        if ok:
                            break
                    if ok and rnd() < 0.5:
                        add_tree(px, pz, 100 + rnd() * 40, 0)

        # Bani Park + north housing: street trees
        for rect, lo, hi in ((BP_RECT, 40, 80), (NORTH_RECT, 40, 80)):
            f = frac_in_rect(rect)
            if f <= 0.02:
                continue
            target = int((lo + (hi - lo) * f) * f)
            tries = 0
            while added < target * 3 and tries < target * 40:
                # sample along a lane: pick a road point, offset perpendicular
                tries += 1
                if not roads:
                    break
                pts, w = roads[int(rnd() * len(roads))]
                if len(pts) < 2 or w > 8:
                    continue
                k = int(rnd() * (len(pts) - 1))
                ax, az = pts[k]
                bx, bz = pts[k + 1]
                L = math.hypot(bx - ax, bz - az) or 1.0
                s = rnd()
                px = ax + (bx - ax) * s
                pz = az + (bz - az) * s
                off = w / 2 + 3.5 + rnd() * 2.0
                side = 1 if rnd() < 0.5 else -1
                px += (bz - az) / L * off * side
                pz += -(bx - ax) / L * off * side
                if not (rect[0] <= px <= rect[2] and rect[1] <= pz <= rect[3]):
                    continue
                add_tree(px, pz, 95 + rnd() * 35, 0)

        # Bird park + Kanvar Kanan + park polys: canopy fill
        for rect, dens in ((BIRD_PARK, 90), (KANVAR_KANAN, 70), (ST_ANDREWS, 14)):
            f = frac_in_rect(rect)
            if f <= 0.02:
                continue
            target = int(dens * f)
            tries = 0
            got = 0
            while got < target and tries < target * 12:
                tries += 1
                px = rect[0] + rnd() * (rect[2] - rect[0])
                pz = rect[1] + rnd() * (rect[3] - rect[1])
                if add_tree(px, pz, 105 + rnd() * 50, 0):
                    got += 1

        # park polys from this chunk: light canopy
        for z in zn:
            if z.get("t") != 0:
                continue
            poly = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                    for k in range(0, len(z["p"]), 2)]
            if len(poly) < 3:
                continue
            cx = sum(p[0] for p in poly) / len(poly)
            cz = sum(p[1] for p in poly) / len(poly)
            if not (x0 <= cx < x1 and z0 <= cz < z1):
                continue
            for _ in range(26):
                px = cx + (rnd() - 0.5) * 34
                pz = cz + (rnd() - 0.5) * 34
                if point_in_poly(px, pz, poly) or rnd() < 0.3:
                    add_tree(px, pz, 105 + rnd() * 45, 0)

        if added:
            ch["tr"] = tr
            state[cid] = {"n": added, "first": tr[len(tr) - added]}
            dirty = True
        elif cid in state:
            ch["tr"] = tr
            del state[cid]
            dirty = True

        if dirty and not args.dry_run:
            save_chunk(cid, ch)
        total_trees += added

    if not args.dry_run:
        with open(STATE, "w") as fh:
            json.dump(state, fh, indent=1)
    print(f"[a6_trees] {'DRY-RUN' if args.dry_run else 'APPLIED'}: "
          f"{total_trees} trees injected, {zones_added} park zone polys")


if __name__ == "__main__":
    main()
