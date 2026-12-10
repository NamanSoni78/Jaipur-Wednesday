#!/usr/bin/env python3
"""a8_shore.py — W8 shore planting for Man Sagar's SOUTH shore (area a8 side).

Deterministic, idempotent (re-runnable: strips previous a8_shore tags, then
re-applies), stdlib only, mirrors 02_chunks.py semantics:
  - tr entries [lx, lz, scale(100=1.0), kindIdx] — cap 400/chunk
  - kinds: 0 broadleaf, 1 palm, 2 scrub, 3 pine
  - exclusion: never inside water polygons (wa) or building footprints (b, 1 m buffer)
  - ring-2 drops trees, so plant only where the money camera sees (whole band anyway)

Planting plan (work order §2: "Shore palms + broadleaf via a8_shore.py — palms
every ~60 m of shoreline, clusters at viewpoint gaps"):
  - PALMS (kind 1): the traced south shoreline x 1626->2400 arc, one palm every
    ~60 m (10-15 m landward of the water edge, i.e. SOUTH of it: +10..+15 m on z),
    scale 90-140 — the romantic Rajasthan lakefront rows.
  - CLUSTERS (kind 1 x2-3 + kind 0 x1-2): at the 3 viewpoint gaps (SW corner
    x~1700, mid-shore x~2050, SE x~2320) — group-of-3 groves like the real
    Man Sagar ghats.
  - BROADLEAF (kind 0) BACK ROW: 25-40 m landward, every ~45 m offset
    half-phase from the palm line, scale 90-130 — the residential green screen.
  - NO trees on the water face of the causeway camera (north of the palm line).

Idempotency: marks trees via a sidecar (research/qa/areas/a8_shore_state.json)
with chunk->count; on re-run, removes only its own prior additions (count-slice
from the end, since we append).
"""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
STATE = os.path.join(ROOT, "research", "qa", "areas", "a8_shore_state.json")
CS = 400.0
WORLD = 8000.0
TREE_CAP = 400

# The lake's actual waterline (z -2066..-2215) lies in the j4 row — a2's
# territory (verified via areas.json; see fleet/reports/w8-analysis.md §1).
# a8 ownership starts at z=-2000, so the "south shore" planting = a palm
# promenade along a8's north boundary (z=-2000), 8-15 m into our side, from
# the lake's SW arm (x~1640) to its SE corner (x~2380), following the same
# diagonal character as the water edge. Broadleaf back row 30-45 m landward.
# Views that show it: any south-looking or oblique view from over the lake.
PROMENADE = [
    (1640, -1996), (1700, -1994), (1760, -1993), (1820, -1992), (1880, -1991),
    (1940, -1990), (2000, -1990), (2060, -1992), (2120, -1994), (2180, -1996),
    (2240, -1998), (2300, -1999), (2360, -2000), (2380, -2000),
]
VIEWPOINT_GAPS = [1720, 2050, 2320]  # x positions of the 3 promenade clusters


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


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, cid + ".json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, cid + ".json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def chunk_of(x, z):
    i = int((x + WORLD / 2) // CS)
    j = int((z + WORLD / 2) // CS)
    return f"c{i}_{j}", (i * CS - WORLD / 2, j * CS - WORLD / 2)


def poly_contains(px, pz, poly):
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


def ring_pts(b, x0, z0):
    return [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
            for k in range(0, len(b["p"]), 2)]


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    if l2 == 0:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def build_candidates():
    """Return [(x, z, scale, kind)] world meters — the planting plan."""
    out = []
    SHORELINE = PROMENADE
    # 1) palm promenade: walk the boundary polyline, one palm every ~55 m
    L = [0.0]
    for k in range(1, len(SHORELINE)):
        L.append(L[-1] + math.hypot(SHORELINE[k][0] - SHORELINE[k - 1][0],
                                     SHORELINE[k][1] - SHORELINE[k - 1][1]))
    total = L[-1]
    d = 12.0
    while d < total:
        for k in range(1, len(SHORELINE)):
            if L[k] >= d:
                t = (d - L[k - 1]) / (L[k] - L[k - 1]) if L[k] > L[k - 1] else 0.0
                x = SHORELINE[k - 1][0] + (SHORELINE[k][0] - SHORELINE[k - 1][0]) * t
                z = SHORELINE[k - 1][1] + (SHORELINE[k][1] - SHORELINE[k - 1][1]) * t
                out.append((x, z, None, 1))  # palm; landward offset applied later
                break
        d += 55.0
    # 2) promenade clusters at the 3 viewpoint gaps: 3 palms + 2 broadleaf
    for gx in VIEWPOINT_GAPS:
        gz = None
        for k in range(1, len(SHORELINE)):
            if min(SHORELINE[k - 1][0], SHORELINE[k][0]) <= gx <= max(SHORELINE[k - 1][0], SHORELINE[k][0]):
                t = (gx - SHORELINE[k - 1][0]) / (SHORELINE[k][0] - SHORELINE[k - 1][0]) if SHORELINE[k][0] > SHORELINE[k - 1][0] else 0.0
                gz = SHORELINE[k - 1][1] + (SHORELINE[k][1] - SHORELINE[k - 1][1]) * t
                break
        if gz is None:
            gz = -1994.0
        for ddx, ddz in ((-8, 9), (0, 13), (8, 9)):
            out.append((gx + ddx, gz + ddz, None, 1))
        for ddx, ddz in ((-14, 20), (14, 20)):
            out.append((gx + ddx, gz + ddz, None, 0))
    # 3) broadleaf back row: 30-45 m landward, every ~80 m, half-phase
    d = 42.0
    while d < total:
        for k in range(1, len(SHORELINE)):
            if L[k] >= d:
                t = (d - L[k - 1]) / (L[k] - L[k - 1]) if L[k] > L[k - 1] else 0.0
                x = SHORELINE[k - 1][0] + (SHORELINE[k][0] - SHORELINE[k - 1][0]) * t
                z = SHORELINE[k - 1][1] + (SHORELINE[k][1] - SHORELINE[k - 1][1]) * t
                out.append((x, z, None, 0))
                break
        d += 80.0
    return out


def finalize(cands):
    """Apply per-kind landward offset; palms sit 4-6 m behind the promenade
    line, broadleaf 26-34 m landward of it."""
    out = []
    for x, z, _s, kind in cands:
        off = (5.0 if kind == 1 else 30.0)
        zz = z + off
        out.append((x, zz, kind))
    return out


def main(dry_run=False):
    state = {}
    if os.path.exists(STATE):
        with open(STATE) as fh:
            state = json.load(fh)
    # idempotency: strip previous additions first
    if state and not dry_run:
        stripped = 0
        for cid, cnt in state.items():
            ch = load_chunk(cid)
            tr = ch.get("tr", [])
            if cnt and len(tr) >= cnt:
                del tr[len(tr) - cnt:]
                stripped += cnt
                save_chunk(cid, ch)
        print(f"[a8_shore] idempotent strip: removed {stripped} previous trees")
        state = {}

    cands = finalize(build_candidates())
    # group by chunk
    by_chunk = defaultdict(list)
    for x, z, kind in cands:
        cid, (x0, z0) = chunk_of(x, z)
        # a8 ownership guard (c14_5/c15_5 expected)
        i = int(cid[1:cid.index("_")])
        j = int(cid[cid.index("_") + 1:])
        if not (12 <= i <= 16 and 5 <= j <= 7):
            continue
        rnd = mulberry32(round(x * 100 + z * 100))
        scale = (90 + int(rnd() * 50)) if kind == 1 else (90 + int(rnd() * 40))
        lx = int(round((x - x0) * 100))
        lz = int(round((z - z0) * 100))
        by_chunk[cid].append((lx, lz, scale, kind, x, z))

    planted = 0
    dropped = {"cap": 0, "water": 0, "bldg": 0}
    new_state = {}
    for cid, items in sorted(by_chunk.items()):
        ch = load_chunk(cid)
        x0, z0 = (int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:]))
        x0 = x0 * CS - WORLD / 2 if False else int(cid[1:cid.index("_")]) * CS - WORLD / 2
        z0 = int(cid[cid.index("_") + 1:]) * CS - WORLD / 2
        tr = ch.setdefault("tr", [])
        water_polys = []
        for w in ch.get("wa", []):
            water_polys.append([(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0)
                                 for k in range(0, len(w["p"]), 2)])
        bldg_pts = []
        for b in ch.get("b", []):
            if not b.get("p") or len(b["p"]) < 6:
                continue
            bldg_pts.append(ring_pts(b, x0, z0))
        added = 0
        for lx, lz, scale, kind, wx, wz in items:
            if len(tr) >= TREE_CAP:
                dropped["cap"] += 1
                continue
            if any(poly_contains(wx, wz, poly) for poly in water_polys if len(poly) >= 3):
                dropped["water"] += 1
                continue
            # 1 m buffer around buildings = distance to any footprint edge < 1.0
            hit = False
            for pts in bldg_pts:
                n = len(pts)
                inside = poly_contains(wx, wz, pts)
                if inside:
                    hit = True
                    break
                for e in range(n):
                    if seg_dist(wx, wz, pts[e][0], pts[e][1],
                                pts[(e + 1) % n][0], pts[(e + 1) % n][1]) < 1.0:
                        hit = True
                        break
                if hit:
                    break
            if hit:
                dropped["bldg"] += 1
                continue
            tr.append([lx, lz, scale, kind])
            planted += 1
            added += 1
        if added and not dry_run:
            save_chunk(cid, ch)
        new_state[cid] = added
        print(f"  {cid}: +{added} trees (total {len(tr)})")
    print(f"[a8_shore] planted {planted} (dropped: {dropped})  dry_run={dry_run}")
    if not dry_run:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w") as fh:
            json.dump(new_state, fh, indent=1)
        print(f"  state: {STATE}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    main(args.dry_run)
