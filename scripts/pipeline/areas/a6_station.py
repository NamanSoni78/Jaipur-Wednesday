#!/usr/bin/env python3
"""a6_station.py — W6 railway lands builder for area a6.

Runs AFTER 06_heroes.py and BEFORE 07_area_overrides.py. Idempotent: strips
its own injected records (ov prefix "w6-") on re-run.

What it does (all inside a6-owned chunks only):
1. CLEARS the real rail corridor: deletes generic Overture buildings (never
   hx/up records) whose centroid is inside the OSM landuse=railway polygon
   (way 375890432, world-converted) OR within 40 m of the corridor
   centerline west of the polygon (2-3-track band from the west edge).
2. INJECTS platform slabs (7 parallel strips, 3 terrain-following segments
   each) along the real platform band from the yard throat to the headhouse,
   + tin canopies over the 3 middle platforms + slim columns.
3. CLEARS a passenger strip beside the platforms (small colony buildings
   only) and adds the station approach road (cl 3, 9 m) linking the Station
   Road stub (-1958,3199) to the forecourt, + forecourt streetlights.

Geography (see fleet/reports/w6-analysis.md):
- real Jaipur Junction headhouse: world (-2286..-1957, 3212..3335)
  (OSM way 163423842) — the a6 side owns the platforms + yard throat.
- corridor centerline (OSM main lines, world m):
  (-4000,2620) (-3710,2769) (-3411,2838) (-3064,2944) (-2771,3062)
  (-2513,3161) (-2226,3267)
- landuse=railway polygon: 58 points (below, world m, Z positive south).

Usage: python3 scripts/pipeline/areas/a6_station.py [--dry-run]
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
OWNED = None

# --- real geography (world meters) -------------------------------------------

CORRIDOR = [
    (-4000, 2620), (-3710, 2769), (-3638, 2785), (-3545, 2797),
    (-3473, 2814), (-3411, 2838), (-3311, 2853), (-3182, 2891),
    (-3064, 2944), (-2991, 2973), (-2925, 2996), (-2823, 3042),
    (-2771, 3062), (-2687, 3090), (-2513, 3161), (-2420, 3188),
    (-2312, 3206),
]
CORRIDOR_HW = 45.0  # right-of-way half-width around the centerline

# landuse=railway (OSM way 375890432), world m (Z+ south) — Z already negated
RAIL_POLY = [
    (-2507, 3026), (-2595, 2816), (-2619, 2827), (-2635, 2834),
    (-2730, 2841), (-2728, 2879), (-2875, 2887), (-2887, 2914),
    (-2926, 2901), (-2910, 2834), (-2951, 2814), (-2995, 2861),
    (-3035, 2833), (-3082, 2910), (-3143, 2887), (-3215, 2867),
    (-3435, 2802), (-3616, 2761), (-3644, 2750), (-3656, 2804),
    (-3617, 2816), (-3554, 2816), (-3265, 2884), (-3179, 2910),
    (-3211, 2991), (-3016, 3068), (-2748, 3167), (-2686, 3203),
    (-2662, 3267), (-2651, 3297), (-2577, 3265), (-2535, 3266),
    (-2520, 3240), (-2469, 3268), (-2481, 3298), (-2467, 3318),
    (-2378, 3348), (-2351, 3346), (-2320, 3357), (-2300, 3378),
    (-2272, 3400), (-2223, 3471), (-2203, 3458), (-2109, 3569),
    (-1898, 3421), (-1867, 3432), (-1837, 3409), (-1860, 3374),
    (-1891, 3362), (-1872, 3270), (-2395, 3068),
]

# platform band: axis + perpendicular (unit), from throat C1 along u
U = (0.927, 0.375)          # NW -> SE along the platforms
N = (0.375, -0.927)         # toward NE (forecourt side)
C1 = (-2804, 3048)          # throat center (world m)
BAND_S0 = 12                # band start along u (m)
BAND_Z_MAX = 3198           # keep slab CENTROIDS north of the a6 boundary
SLAB_T = (-39, -26, -13, 0, 13, 26, 39)   # 7 platform offsets along N
SLAB_HALF_W = 4.0
TRACK_T = (-32.5, -19.5, -6.5, 6.5, 19.5, 32.5)  # trackbeds between platforms
TRACK_HALF_W = 2.0
CANOPY_T = (-13, 0, 13)
CANOPY_S0 = 180
CANOPY_HALF_W = 6.0

FORECOURT_CLEAR = (-2310, 3150, -1990, 3200)  # x0,z0,x1,z1 passenger strip

# corridor flanks (world m): buildings 40..170 m from the centerline
FLANK_MIN, FLANK_MAX = 40.0, 170.0
GODOWN_MIN_AREA = 350.0

# Panipech industrial belt (OSM landuse=industrial way 375890431 bbox, world)
INDUSTRIAL_RECT = (-3660, 2550, -3430, 3210)

APPROACH_ROAD = [  # world m polyline: Station Rd stub -> forecourt (cl 3, 9 m)
    (-1958, 3199), (-2000, 3198), (-2100, 3196), (-2170, 3195), (-2230, 3195),
]
ROAD_W_CM, ROAD_CL = 900, 3

PLAZA_LIGHTS = [  # world m
    (-1985, 3205), (-2060, 3201), (-2135, 3199), (-2205, 3197),
    (-2015, 3188), (-2090, 3186), (-2165, 3185),
]


# --- geometry helpers ---------------------------------------------------------

def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def corridor_dist(px, pz):
    best = 1e9
    for k in range(len(CORRIDOR) - 1):
        best = min(best, seg_dist(px, pz, *CORRIDOR[k], *CORRIDOR[k + 1]))
    return best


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


def on_rail_land(px, pz):
    if point_in_poly(px, pz, RAIL_POLY):
        return True
    # surveyed right-of-way: 45 m each side of the real main-line trace
    # (the OSM landuse polygon edge is ragged around Panipech)
    if corridor_dist(px, pz) < CORRIDOR_HW:
        return True
    return False


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def ring_area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    a = 0.0
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def band_point(s, t):
    return (C1[0] + U[0] * s + N[0] * t, C1[1] + U[1] * s + N[1] * t)


def band_s_max(t):
    """Max s so the slab at offset t stays (centroid) inside a6 (Z<=BAND_Z_MAX)."""
    # z(s, t) = C1z + Uz*s + Nz*t  ->  s = (BAND_Z_MAX - C1z - Nz*t) / Uz
    return (BAND_Z_MAX - C1[1] - N[1] * t) / U[1]


def quad_ring(s0, s1, t, half):
    """Parallelogram ring (world m) for a strip along the band."""
    a = band_point(s0, t - half)
    b = band_point(s1, t - half)
    c = band_point(s1, t + half)
    d = band_point(s0, t + half)
    return [a, b, c, d]


def chunk_of(x, z):
    i = min(19, max(0, int((x + 4000) // 400)))
    j = min(19, max(0, int((z + 4000) // 400)))
    return f"c{i}_{j}"


def to_local(pts, x0, z0):
    """World m ring -> chunk-local cm ints (closed ring, no repeat)."""
    out = []
    for x, z in pts:
        lx = int(round((x - x0) * 100))
        lz = int(round((z - z0) * 100))
        if out and out[-2] == lx and out[-1] == lz:
            continue
        out.extend([lx, lz])
    return out


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def owned_chunks():
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            return set(a["chunks"])
    raise SystemExit("a6 not found")


# --- main ---------------------------------------------------------------------

def main():
    global OWNED
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    OWNED = owned_chunks()

    stats = {"cleared": 0, "forecourt": 0, "platforms": 0, "canopies": 0,
             "columns": 0, "lights": 0, "roads": 0, "stripped": 0,
             "godowns": 0, "colony": 0, "tracks": 0}
    touched = set()

    # group injections by chunk first
    inject_b = {}   # cid -> list of building records
    inject_rd = {}  # cid -> list of road records
    inject_sl = {}  # cid -> list of [x,y] cm

    # -- main-line trackbeds west of the throat (3 parallel strips along the
    #    surveyed corridor polyline; each polyline segment = one record)
    def polyline_strip(points, off, half):
        recs = []
        for k in range(len(points) - 1):
            ax, az = points[k]
            bx, bz = points[k + 1]
            L = math.hypot(bx - ax, bz - az) or 1.0
            nx, nz = (bz - az) / L, -(bx - ax) / L
            ring = [
                (ax + nx * (off - half), az + nz * (off - half)),
                (bx + nx * (off - half), bz + nz * (off - half)),
                (bx + nx * (off + half), bz + nz * (off + half)),
                (ax + nx * (off + half), az + nz * (off + half)),
            ]
            recs.append(ring)
        return recs

    for off in (-6.5, 0.0, 6.5):
        for ring in polyline_strip(CORRIDOR, off, 1.8):
            cx = sum(p[0] for p in ring) / 4
            cz = sum(p[1] for p in ring) / 4
            cid = chunk_of(cx, cz)
            if cid not in OWNED:
                continue
            rec = {
                "p": ring, "h": 60, "f": 1, "r": 5,
                "c": [88, 86, 82], "rc": [96, 94, 90],
                "t": "commercial", "rt": "gravel_flat",
                "ov": "w6-track",
            }
            inject_b.setdefault(cid, []).append(rec)
            stats["tracks"] += 1

    # -- platform slabs: 3 terrain-following segments each, extent per offset
    for t in SLAB_T:
        smax = band_s_max(t)
        bounds = [BAND_S0 + (smax - BAND_S0) * k / 3.0 for k in range(4)]
        for (s0, s1) in zip(bounds, bounds[1:]):
            ring = quad_ring(s0, s1, t, SLAB_HALF_W)
            cx = sum(p[0] for p in ring) / 4
            cz = sum(p[1] for p in ring) / 4
            cid = chunk_of(cx, cz)
            if cid not in OWNED:
                continue
            rec = {
                "p": ring, "h": 120, "f": 1, "r": 5,
                "c": [150, 147, 140], "rc": [128, 125, 119],
                "t": "commercial", "rt": "gravel_flat",
                "nm": "Platform", "ov": "w6-platform",
            }
            inject_b.setdefault(cid, []).append(rec)
            stats["platforms"] += 1

    # -- trackbed strips between the platform slabs (dark ballast read)
    for t in TRACK_T:
        smax = band_s_max(t)
        bounds = [BAND_S0 + (smax - BAND_S0) * k / 3.0 for k in range(4)]
        for (s0, s1) in zip(bounds, bounds[1:]):
            ring = quad_ring(s0, s1, t, TRACK_HALF_W)
            cx = sum(p[0] for p in ring) / 4
            cz = sum(p[1] for p in ring) / 4
            cid = chunk_of(cx, cz)
            if cid not in OWNED:
                continue
            rec = {
                "p": ring, "h": 60, "f": 1, "r": 5,
                "c": [88, 86, 82], "rc": [96, 94, 90],
                "t": "commercial", "rt": "gravel_flat",
                "ov": "w6-track",
            }
            inject_b.setdefault(cid, []).append(rec)
            stats["tracks"] += 1

    # -- canopies (floating tin roofs over the middle platforms)
    for t in CANOPY_T:
        smax = band_s_max(t)
        if smax <= CANOPY_S0 + 60:
            continue
        mid = (CANOPY_S0 + smax) / 2.0
        for (s0, s1) in ((CANOPY_S0, mid), (mid, smax)):
            ring = quad_ring(s0, s1, t, CANOPY_HALF_W)
            cx = sum(p[0] for p in ring) / 4
            cz = sum(p[1] for p in ring) / 4
            cid = chunk_of(cx, cz)
            if cid not in OWNED:
                continue
            rec = {
                "p": ring, "h": 55, "f": 1, "r": 5, "mh": 475,
                "c": [172, 163, 142], "rc": [140, 96, 70],
                "t": "tin_shed", "rt": "tin_rusted",
                "nm": "Platform canopy", "ov": "w6-canopy",
            }
            inject_b.setdefault(cid, []).append(rec)
            stats["canopies"] += 1

    # -- canopy columns (slim piers every 24 m)
    for t in CANOPY_T:
        smax = band_s_max(t)
        s = CANOPY_S0 + 12
        while s < smax - 6:
            for off in (-CANOPY_HALF_W + 1.0, CANOPY_HALF_W - 1.0):
                x, z = band_point(s, t + off)
                cid = chunk_of(x, z)
                if cid not in OWNED:
                    continue
                rec = {
                    "p": [[x - 0.35, z - 0.35], [x + 0.35, z - 0.35],
                          [x + 0.35, z + 0.35], [x - 0.35, z + 0.35]],
                    "h": 475, "f": 1, "r": 5,
                    "c": [130, 120, 105], "rc": [120, 110, 95],
                    "t": "commercial", "rt": "gravel_flat", "ov": "w6-col",
                }
                inject_b.setdefault(cid, []).append(rec)
                stats["columns"] += 1
            s += 24

    # -- approach road: split at chunk boundaries (SPEC: shared-edge points)
    for k in range(len(APPROACH_ROAD) - 1):
        a = APPROACH_ROAD[k]
        b = APPROACH_ROAD[k + 1]
        cids = {chunk_of(*a), chunk_of(*b)}
        # ensure both chunks carry the segment with edge-clipped endpoints
        for cid in cids:
            if cid not in OWNED:
                continue
            i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
            x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
            pts = [a, b]
            # clip to chunk bbox: insert boundary crossings
            clipped = []
            for p_idx in range(len(pts)):
                px, pz = pts[p_idx]
                if p_idx > 0:
                    qx, qz = pts[p_idx - 1]
                    # crossing X edges
                    for xe in (x0, x0 + 400):
                        if (qx - xe) * (px - xe) < 0:
                            tt = (xe - qx) / (px - qx)
                            clipped.append((xe, qz + tt * (pz - qz)))
                    for ze in (z0, z0 + 400):
                        if (qz - ze) * (pz - ze) < 0:
                            tt = (ze - qz) / (pz - qz)
                            clipped.append((qx + tt * (px - qx), ze))
                in_x = x0 - 0.01 <= px <= x0 + 400.01
                in_z = z0 - 0.01 <= pz <= z0 + 400.01
                if in_x and in_z:
                    clipped.append((px, pz))
            if len(clipped) < 2:
                continue
            rec = {
                "pts": to_local(clipped, x0, z0),
                "w": ROAD_W_CM, "cl": ROAD_CL, "ow": 0,
                "nm": "Station Approach",
            }
            inject_rd.setdefault(cid, []).append(rec)
            stats["roads"] += 1

    # -- plaza lights
    for lx, lz in PLAZA_LIGHTS:
        cid = chunk_of(lx, lz)
        if cid not in OWNED:
            continue
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        inject_sl.setdefault(cid, []).append(
            [int(round((lx - x0) * 100)), int(round((lz - z0) * 100))])
        stats["lights"] += 1

    # -- pass 2: apply to chunks
    for cid in sorted(OWNED):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        # strip ONLY our injected record types (w6-godown/w6-colony are STYLE
        # marks on real Overture buildings and must survive re-runs)
        INJECT_OVS = {"w6-platform", "w6-canopy", "w6-col", "w6-track", "w6-wall"}
        keep = []
        for b in bs:
            if b.get("ov") in INJECT_OVS:
                stats["stripped"] += 1
                continue
            keep.append(b)
        bs = keep

        out = []
        for b in bs:
            if not b.get("p") or len(b["p"]) < 6:
                out.append(b)
                continue
            if b.get("hx") or b.get("up"):
                out.append(b)
                continue
            cx, cz = centroid_m(b, x0, z0)
            if on_rail_land(cx, cz):
                stats["cleared"] += 1
                touched.add(cid)
                continue
            fc = FORECOURT_CLEAR
            if (fc[0] <= cx <= fc[2] and fc[1] <= cz <= fc[3]
                    and ring_area_m2(b, x0, z0) < 500):
                stats["forecourt"] += 1
                touched.add(cid)
                continue
            # -- corridor-flank styling (distance-based; rules engine has no
            #    corridor matcher). Never touch already-marked records.
            if not b.get("ov"):
                am = ring_area_m2(b, x0, z0)
                d = corridor_dist(cx, cz)
                ir = INDUSTRIAL_RECT
                in_ind = (ir[0] <= cx <= ir[2] and ir[1] <= cz <= ir[3])
                if (FLANK_MIN <= d <= FLANK_MAX or in_ind) and am >= GODOWN_MIN_AREA:
                    big = am >= 900
                    b["t"] = "industrial_brick"
                    b["rt"] = "tin_rusted"
                    b["r"] = 5
                    b["f"] = 1 if big else 2
                    b["h"] = 620 if big else 660
                    b["c"] = [168, 106, 78] if big else [158, 98, 72]
                    b["rc"] = [122, 74, 56]
                    b["ov"] = "w6-godown"
                    stats["godowns"] += 1
                    touched.add(cid)
                elif (FLANK_MIN <= d <= FLANK_MAX) and am < GODOWN_MIN_AREA:
                    # railway colony rows hugging the yard
                    b["t"] = "plaster_cream"
                    b["rt"] = "tin_rusted"
                    b["f"] = 2
                    b["h"] = 640
                    b["c"] = [216, 203, 168]
                    b["rc"] = [138, 106, 82]
                    b["ov"] = "w6-colony"
                    stats["colony"] += 1
                    touched.add(cid)
            out.append(b)
        ch["b"] = out

        for rec in inject_b.get(cid, []):
            ring = to_local(rec["p"], x0, z0)
            if len(ring) >= 6:
                rec2 = dict(rec)
                rec2["p"] = ring
                ch["b"].append(rec2)
                touched.add(cid)
        for rec in inject_rd.get(cid, []):
            ch.setdefault("rd", []).append(rec)
            touched.add(cid)
        for s in inject_sl.get(cid, []):
            sl = ch.setdefault("sl", [])
            if len(sl) < 120:
                sl.append(s)
                touched.add(cid)

        if cid in touched and not args.dry_run:
            save_chunk(cid, ch)

    mode = "DRY-RUN" if args.dry_run else "APPLIED"
    print(f"[a6_station] {mode}: rail-land cleared {stats['cleared']}, "
          f"forecourt cleared {stats['forecourt']}, platforms {stats['platforms']}, "
          f"canopies {stats['canopies']}, columns {stats['columns']}, "
          f"road segs {stats['roads']}, lights {stats['lights']}, "
          f"tracks {stats['tracks']}, godowns {stats['godowns']}, colony {stats['colony']}, "
          f"stripped old w6-* records {stats['stripped']}")


if __name__ == "__main__":
    main()
