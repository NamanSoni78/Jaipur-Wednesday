#!/usr/bin/env python3
"""a7_walls.py — W7 low plinth boundary walls (compound platforms) for a7.

The C-Scheme identity: white bungalows set inside low crenellated compound
walls on green plots. Data-wise we emit one thin "platform" building record
per bungalow plot: the building bbox expanded by a setback, h = 1.05-1.2 m,
cr = 1 (worker renders merlon caps along the ring = the compound wall),
weathered_white walls, green-tinted flat cap (reads as the garden deck at
game distance). Institutional campuses get the same at h 1.4 m with a
gray deck (paved yard + gate plinths).

Skips a plot when the expanded rect would: touch a road corridor (closer
than roadHalf + 0.8 m to any centerline), contain another building's
centroid, sit within 60 m of Statue Circle (that ring is authored by
a7_circle.py), or breach the chunk bounds.

Deterministic: seed = round(centroid_x*100 + centroid_z*100) per building.
Idempotent: existing records with ov == "a7-walls" are stripped on re-run.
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
CIRCLE_X, CIRCLE_Z = 57.4, 3932.4
WALL_OV = "a7-walls"

# chunk -> eligible bungalow rule ids (marked by a7_rules.json)
BUNGALOW_CHUNKS = {
    "c9_18": None, "c9_19": None, "c10_19": (0.0, 80.0),  # x world < 80
    "c7_19": None, "c8_19": None,  # patel-marg belt
}
BUNGALOW_OVS = {"cscheme-bungalow-gabled", "cscheme-bungalow-parapet",
                "cscheme-bungalow-single", "patel-marg-bungalows"}

# institutional campuses: (chunk, world x0, z0, x1, z1, setbackM)
CAMPUSES = [
    ("c12_19", 1020, 3600, 1192, 3827),   # SMS Hospital (east of Motidungri, north of the SE lane)
    ("c12_19", 918, 3815, 981, 3853),     # Surya Hospitals (north of Adinath Marg, west of Sawai Mansingh)
    ("c12_19", 796, 3790, 848, 3845),     # KCJ Diagnostic
    ("c11_19", 484, 3599, 548, 3624),     # Heart & General (north of Vivekanand Marg)
    ("c8_18", -608, 3264, -562, 3306),   # Amrapali Museum (east of the service lane that bisects the plot)
]
CAP_PER_CHUNK = 90


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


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


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def rect_road_clearance(rx0, rz0, rx1, rz1, roads):
    """min distance from rect perimeter (sampled) to any road segment - half width."""
    worst = 1e9
    steps = 12
    pxs = [rx0 + (rx1 - rx0) * k / steps for k in range(steps + 1)]
    pzs = [rz0 + (rz1 - rz0) * k / steps for k in range(steps + 1)]
    samples = ([(x, rz0) for x in pxs] + [(x, rz1) for x in pxs] +
               [(rx0, z) for z in pzs] + [(rx1, z) for z in pzs])
    for pts, cl, w in roads:
        half = w / 2.0
        need = half + 0.8
        for k in range(len(pts) - 1):
            for (sx, sz) in samples:
                d = seg_dist(sx, sz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                if d - need < worst:
                    worst = d - need
                    if worst <= 0:
                        return worst
    return worst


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


def make_platform(cid, rect_w, rnd, ov, h_lo, h_hi, rc_pal, r_role):
    """rect_w: world-meter rect (x0, z0, x1, z1) -> chunk record dict."""
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    rx0, rz0, rx1, rz1 = rect_w
    # clip to chunk bounds (0..40000 cm local)
    lx = [int(round((v - x0) * 100)) for v in (rx0, rx1)]
    lz = [int(round((v - z0) * 100)) for v in (rz0, rz1)]
    lx0, lx1 = max(0, min(40000, min(lx))), min(40000, max(0, max(lx)))
    lz0, lz1 = max(0, min(40000, min(lz))), min(40000, max(0, max(lz)))
    if lx1 - lx0 < 200 or lz1 - lz0 < 200:
        return None
    h = int(round(h_lo + rnd.random() * (h_hi - h_lo)))
    c = [236, 231, 220]
    for k in range(3):
        cj = int(round(c[k] * (1 + (rnd.random() * 2 - 1) * 0.04)))
        c[k] = max(0, min(255, cj))
    rc = rc_pal[int(rnd.random() * len(rc_pal)) % len(rc_pal)]
    rc = [max(0, min(255, int(round(v * (1 + (rnd.random() * 2 - 1) * 0.05))))) for v in rc]
    return {
        "p": [lx0, lz0, lx1, lz0, lx1, lz1, lx0, lz1],
        "h": h, "f": 1, "c": c, "rc": rc, "r": r_role,
        "cr": 1, "t": "weathered_white", "rt": "gravel_flat", "ov": ov,
    }


GREEN_RC = [(104, 122, 84), (112, 130, 92), (96, 114, 76)]
GRAY_RC = [(138, 133, 128), (146, 141, 136)]


def main():
    made = {}
    for cid in sorted(set(list(BUNGALOW_CHUNKS) + [c[0] for c in CAMPUSES])):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        # strip previous wall records (idempotent)
        bs = [b for b in bs if b.get("ov") != WALL_OV and b.get("ov") != "a7-campus-wall"
              and b.get("ov") != "a7-circle-wall"]
        roads = []
        for rd in ch.get("rd", []):
            roads.append((
                [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                 for k in range(0, len(rd["pts"]), 2)],
                rd.get("cl", 0), (rd.get("w", 0) or 350) / 100.0))
        water = []
        for w in ch.get("wa", []):
            water.append([(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0)
                          for k in range(0, len(w["p"]), 2)])
        centroids = [(centroid_m(b, x0, z0)) for b in bs]
        new_recs = []
        n_walls = 0

        def try_platform(rect_w, src_b, h_lo, h_hi, rc_pal, role, ov=WALL_OV,
                         skip_centroid_idx=None, big=False, skip_centroids=False):
            rx0, rz0, rx1, rz1 = rect_w
            if math.hypot((rx0 + rx1) / 2 - CIRCLE_X, (rz0 + rz1) / 2 - CIRCLE_Z) < 62:
                if os.environ.get("A7W_DEBUG"): print("    rej: circle")
                return False
            if rect_road_clearance(rx0, rz0, rx1, rz1, roads) <= 0:
                if os.environ.get("A7W_DEBUG"): print(f"    rej: road {rect_road_clearance(rx0, rz0, rx1, rz1, roads):.1f}")
                return False
            if not skip_centroids:
                for bi2, (cx, cz) in enumerate(centroids):
                    if skip_centroid_idx is not None and bi2 == skip_centroid_idx:
                        continue
                    if rx0 < cx < rx1 and rz0 < cz < rz1:
                        return False
            for poly in water:
                if point_in_poly((rx0 + rx1) / 2, (rz0 + rz1) / 2, poly):
                    return False
            if not big and ((rx1 - rx0) > 60 or (rz1 - rz0) > 60):
                if os.environ.get("A7W_DEBUG"): print("    rej: size")
                return False
            if big and ((rx1 - rx0) > 200 or (rz1 - rz0) > 260):
                if os.environ.get("A7W_DEBUG"): print("    rej: big-size")
                return False
            seed = src_b if isinstance(src_b, int) else round((rx0 + rx1) * 50 + (rz0 + rz1) * 50)
            rnd = random.Random(seed & 0x7FFFFFFF)
            rec = make_platform(cid, rect_w, rnd, ov, h_lo, h_hi, rc_pal, role)
            if not rec and os.environ.get("A7W_DEBUG"):
                print(f"    rej: make_platform {rect_w}")
            if rec:
                new_recs.append(rec)
            return rec is not None

        if cid in BUNGALOW_CHUNKS:
            xlim = BUNGALOW_CHUNKS[cid]
            for bi, b in enumerate(bs):
                ov = b.get("ov")
                if ov not in BUNGALOW_OVS:
                    continue
                cx, cz = centroids[bi]
                if xlim and not (xlim[0] <= cx <= xlim[1]):
                    continue
                a = ring_area_m2(b, x0, z0)
                if not (40 <= a <= 900):
                    continue
                hM = (b.get("h", 200)) / 100.0
                if not (4.5 <= hM <= 11.0):
                    continue
                bx0, bz0, bx1, bz1 = bbox_m(b, x0, z0)
                if not try_platform((bx0 - 3.4, bz0 - 3.4, bx1 + 3.4, bz1 + 3.4),
                                    round(cx * 100 + cz * 100), 105, 120, GREEN_RC, 0,
                                    skip_centroid_idx=bi):
                    try_platform((bx0 - 2.0, bz0 - 2.0, bx1 + 2.0, bz1 + 2.0),
                                 round(cx * 100 + cz * 100), 105, 120, GREEN_RC, 0,
                                 skip_centroid_idx=bi)
            n_walls = len(new_recs)

        for (ccid, cx0, cz0, cx1, cz1) in CAMPUSES:
            if ccid != cid:
                continue
            # campus platform around the campus rect (already includes blocks)
            # auto-shrink the campus rect toward its center until it clears all
            # road corridors by 0.35 m (compound walls sit at the road edge)
            rx0, rz0, rx1, rz1 = cx0, cz0, cx1, cz1
            for _ in range(30):
                cl_ = rect_road_clearance(rx0, rz0, rx1, rz1, roads)
                if cl_ >= 0.35 or (rx1 - rx0) < 24 or (rz1 - rz0) < 24:
                    break
                rx0, rz0, rx1, rz1 = rx0 + 1.0, rz0 + 1.0, rx1 - 1.0, rz1 - 1.0
            okc = try_platform((rx0, rz0, rx1, rz1),
                               round((rx0 + rx1) * 50 + (rz0 + rz1) * 50), 135, 150,
                               GRAY_RC, 3, ov="a7-campus-wall", big=True,
                               skip_centroids=True)
            if not okc:
                print(f"  campus {cid} ({cx0},{cz0}) rejected", flush=True)

        if new_recs:
            keep = new_recs[:CAP_PER_CHUNK]
            bs.extend(keep)
            ch["b"] = bs
            save_chunk(cid, ch)
            made[cid] = {"bungalowWalls": n_walls, "campusWalls": len(keep) - n_walls,
                         "buildings": len(bs)}
        else:
            made[cid] = {"bungalowWalls": 0, "campusWalls": 0, "buildings": len(bs)}

    print(json.dumps(made, indent=1))


if __name__ == "__main__":
    main()
