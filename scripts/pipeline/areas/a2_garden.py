#!/usr/bin/env python3
"""a2_garden.py — W2 mission 3: Kanak Vrindavan, the terraced garden.

Site (w2-analysis.md section 4): the valley at (1678.6,-3366.5), abs
425 m, benches stepping S from the temple flat (~422 m) down to the
lake shore (~414 m). The real garden is a terraced royal garden; the
DEM already benches exactly where the terraces belong, so this follows
the terrain (chunk data cannot re-grade).

Terrace rectangles (world m, E-W bands down the valley):
  T1 x[1616,1780] z[-3640,-3450]  ~422 m (temple bench: Natawat mandir,
     Govind Devji temple at its foot; spans the c14_0/c14_1 boundary)
  T2 x[1620,1780] z[-3440,-3310]  ~419 m
  T3 x[1640,1840] z[-3300,-3150]  ~414.5 m (to the lake's NW bight)

Emits (chunks c14_0 + c14_1 + c14_2 — records go to the chunk of their
centroid; zones are split at every chunk z-boundary they cross):
  1. zn park polys over each terrace (t=0 -> ground sampler tints the
     garden floor green; existing park polys stay)
  2. terrace plinth walls framing each rectangle: N/E/W strips pink_plain
     hM 1.6-1.8 (Jaipur garden compound walls) + the downhill S face
     red_sandstone hM 2.2-2.5 (the terrace fronts seen from below, like
     the real Amber/Maota terraces), all cr:1 (royal-garden crenellated
     parapets), 6 m axial gap on N/S walls
  3. 2 axial pavilions (5x5 m, red_sandstone, h 4.2 m, ch:2) on the
     axis x=1690
  4. tree grid: broadleaf rows (kind 0) - double axis row every 9 m +
     N/S perimeter rows every 8 m with the axis gap kept clear + the
     entrance avenue along the garden road; palm pairs (kind 1) at
     platform corners. ~250-260 new trees; caps 400/chunk enforced;
     positions within 4 m of an existing tree or inside a building
     footprint are skipped.

Idempotent: records carry marker w2g (stripped on re-run); trees are
recomputed deterministically - last run's trees fall within 1.5 m of
this run's positions and are deduped out, so re-runs converge to the
identical set (byte-identical chunks, gzip mtime=0).

Usage: python3 a2_garden.py [--dry-run]
"""
from __future__ import annotations

import json
import math
import os
import sys

import a2_common as C

DRY = "--dry-run" in sys.argv
MARK = "w2g"
# every chunk a w2g record/zone/tree can land in (T3's south front z=-3150
# and its zone sliver z>-3200 fall in c14_2 by centroid — the strip phase
# MUST cover it or re-runs duplicate the T3 south wall there)
CHUNKS = ("c14_0", "c14_1", "c14_2")
AXIS_X = 1690.0
GAP_HALF = 3.0           # 6 m axial step gap
WALL_W = 1.1             # plinth wall thickness
PINK = (0xd9, 0xa5, 0x88)
SAND = (0xc4, 0x7a, 0x62)

T1 = (1616.0, -3640.0, 1780.0, -3450.0)
T2 = (1620.0, -3440.0, 1780.0, -3310.0)
T3 = (1640.0, -3300.0, 1840.0, -3150.0)
TERRACES = [T1, T2, T3]

PAVILIONS = [
    (1690.0, -3560.0, "Kanak Axis Pavilion"),
    (1690.0, -3375.0, "Kanak Garden Pavilion"),
]


def chunk_of_point(x, z):
    return f"c{int((x + 4000) // 400)}_{int((z + 4000) // 400)}"


def strip_poly(x0, z0, x1, z1, w):
    """axis-aligned wall strip footprint with thickness w"""
    if abs(z1 - z0) < 0.01:  # E-W run
        return [(x0, z0 - w / 2), (x1, z1 - w / 2), (x1, z1 + w / 2), (x0, z0 + w / 2)]
    return [(x0 - w / 2, z0), (x0 - w / 2, z1), (x1 + w / 2, z1), (x1 + w / 2, z0)]


def add_rec(pts, h_cm, extra):
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    cid = chunk_of_point(cx, cz)
    i, j = C.chunk_of(cid)
    x0, z0 = C.chunk_origin(i, j)
    loc = []
    for x, z in pts:
        loc += [round((x - x0) * 100), round((z - z0) * 100)]
    # no hx (06_heroes.py would strip it on re-run) — own MARK only
    rec = {"p": loc, "h": h_cm, "f": 1, "r": 6, "cr": 1, MARK: 1}
    rec.update(extra)
    ch = C.load_chunk(cid)
    ch.setdefault("b", []).append(rec)
    if not DRY:
        C.save_chunk(cid, ch)
    return cid


def main():
    # ---- strip old w2g records + zones ----
    if not DRY:
        n = 0
        for cid in CHUNKS:
            ch = C.load_chunk(cid)
            bs = ch.get("b", [])
            keep = [b for b in bs if not b.get(MARK)]
            n += len(bs) - len(keep)
            ch["b"] = keep
            zs = ch.get("zn", [])
            zk = [z for z in zs if not z.get(MARK)]
            n += len(zs) - len(zk)
            ch["zn"] = zk
            C.save_chunk(cid, ch)
        print(f"stripped {n} old w2g records+zones")

    # ---- terrace walls ----
    walls = 0
    for ti, (x0, z0, x1, z1) in enumerate(TERRACES):
        # N wall (pink 1.6 m), split at the axis gap
        for a, b in ((x0, AXIS_X - GAP_HALF), (AXIS_X + GAP_HALF, x1)):
            if b - a < 6:
                continue
            add_rec(strip_poly(a, z0, b, z0, WALL_W), 160,
                    {"t": "pink_plain", "rc": list(PINK)})
            walls += 1
        # S wall: red_sandstone terrace front, 2.2 m (T3: 2.5 m balustrade)
        hs = 250 if ti == 2 else 220
        for a, b in ((x0, AXIS_X - GAP_HALF), (AXIS_X + GAP_HALF, x1)):
            if b - a < 6:
                continue
            add_rec(strip_poly(a, z1, b, z1, WALL_W), hs,
                    {"t": "red_sandstone", "rc": list(SAND)})
            walls += 1
        # E + W walls (pink 1.8 m), inset 6 m from the corners
        for xx in (x0, x1):
            add_rec(strip_poly(xx, z0 + 6, xx, z1 - 6, WALL_W), 180,
                    {"t": "pink_plain", "rc": list(PINK)})
            walls += 1
    # axial pavilions
    for px, pz, nm in PAVILIONS:
        add_rec([(px - 2.5, pz - 2.5), (px + 2.5, pz - 2.5),
                 (px + 2.5, pz + 2.5), (px - 2.5, pz + 2.5)], 420,
                {"t": "red_sandstone", "rt": "sandstone_slab", "ch": 2,
                 "rc": list(SAND), "nm": nm})
        walls += 1
    print(f"walls + pavilions: {walls}")

    # ---- zn park polys (split at every chunk z-boundary crossed) ----
    zones = 0
    for x0, z0, x1, z1 in TERRACES:
        cuts = [b for b in (-3600.0, -3200.0) if z0 < b < z1]
        edges = [z0] + cuts + [z1]
        segs = [(a, b) for a, b in zip(edges, edges[1:]) if b - a >= 20]
        for za, zb in segs:
            if zb - za < 20:
                continue
            cid = chunk_of_point((x0 + x1) / 2, (za + zb) / 2)
            i, j = C.chunk_of(cid)
            ox, oz = C.chunk_origin(i, j)
            ch = C.load_chunk(cid)
            ch.setdefault("zn", []).append({
                "p": [round((x0 - ox) * 100), round((za - oz) * 100),
                      round((x1 - ox) * 100), round((za - oz) * 100),
                      round((x1 - ox) * 100), round((zb - oz) * 100),
                      round((x0 - ox) * 100), round((zb - oz) * 100)],
                "t": 0, MARK: 1})
            if not DRY:
                C.save_chunk(cid, ch)
            zones += 1
    print(f"zn park polys: {zones}")

    # ---- tree grid ----
    state = {}
    for cid in CHUNKS:
        ch = C.load_chunk(cid)
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        fps = [C.rec_world(b, x0, z0) for b in ch.get("b", [])
               if b.get("p") and len(b["p"]) >= 6]
        state[cid] = {"orig_n": len(ch.get("tr", [])),
                      "tr": list(ch.get("tr", [])), "fps": fps,
                      "x0": x0, "z0": z0}
    added = {c: 0 for c in CHUNKS}

    def try_tree(x, z, kind, scale):
        cid = chunk_of_point(x, z)
        if cid not in state:
            return False
        st = state[cid]
        lx, lz = round((x - st["x0"]) * 100), round((z - st["z0"]) * 100)
        if len(st["tr"]) >= 400:
            return False
        for t in st["tr"]:
            if (t[0] - lx) ** 2 + (t[1] - lz) ** 2 < 400 * 400:
                return False            # within 4 m of an existing/new tree
        for poly in st["fps"]:
            if C.point_in_poly(x, z, poly):
                return False            # inside a building footprint
        st["tr"].append([lx, lz, scale, kind])
        added[cid] += 1
        return True

    n = 0
    for x0, z0, x1, z1 in TERRACES:     # palm pairs at platform corners
        for cx in (x0 + 5, x1 - 5):
            for cz in (z0 + 6, z1 - 6):
                for d in (-2.2, 2.2):
                    if try_tree(cx + d, cz, 1, 90 + int((cx + cz) % 30)):
                        n += 1
    print(f"corner palms: {n}")
    n = 0
    z = -3620.0                        # axis double row, every 9 m
    while z <= -3170:
        for ax in (AXIS_X - 4.0, AXIS_X + 4.0):
            if try_tree(ax, z, 0, 95 + int((z * 7) % 40)):
                n += 1
        z += 9.0
    print(f"axis rows: {n}")
    n = 0
    for x0, z0, x1, z1 in TERRACES:     # N/S perimeter rows every 7 m
        for zz in (z0 + 7, z1 - 7):
            x = x0 + 6
            while x <= x1 - 6:
                if abs(x - AXIS_X) > GAP_HALF + 1.5:
                    if try_tree(x, zz, 0, 90 + int((x * 3 + zz) % 45)):
                        n += 1
                x += 7.0
    print(f"perimeter rows: {n}")
    n = 0
    for x0, z0, x1, z1 in TERRACES:     # E/W perimeter rows every 9 m
        for xx in (x0 + 6, x1 - 6):
            z = z0 + 12
            while z <= z1 - 12:
                if try_tree(xx, z, 0, 85 + int((z * 5 + xx) % 45)):
                    n += 1
                z += 9.0
    print(f"ew rows: {n}")
    n = 0                               # entrance avenue along the garden road
    ax_, az_ = 1651.0, -3600.0
    bx_, bz_ = 1646.0, -3692.0
    L = math.hypot(bx_ - ax_, bz_ - az_)
    ux, uz = (bx_ - ax_) / L, (bz_ - az_) / L
    for k in range(int(L // 10) + 1):
        t = min(1.0, k * 10.0 / L)
        px, pz = ax_ + (bx_ - ax_) * t, az_ + (bz_ - az_) * t
        for s in (-1, 1):
            if try_tree(px - uz * 5.5 * s, pz + ux * 5.5 * s, 0, 100 + (k * 7) % 35):
                n += 1
    for px, pz in ((ax_ - uz * 8, az_ + ux * 8), (ax_ + uz * 8, az_ - ux * 8),
                   (bx_ - uz * 8, bz_ + ux * 8), (bx_ + uz * 8, bz_ - ux * 8)):
        if try_tree(px, pz, 1, 110):    # gateway palms
            n += 1
    print(f"avenue: {n}")

    # persist trees (dedup last run's copies at 1.5 m, cap 400)
    for cid in CHUNKS:
        st = state[cid]
        ch = C.load_chunk(cid)
        old = ch.get("tr", [])
        newset = st["tr"][st["orig_n"]:]
        keep = [t for t in old
                if not any((t[0] - q[0]) ** 2 + (t[1] - q[1]) ** 2 < 150 * 150
                           for q in newset)]
        final = (keep + newset)[:400]
        ch["tr"] = final
        if not DRY:
            C.save_chunk(cid, ch)
        print(f"{cid}: tr {len(old)} -> {len(final)} (+{len(final) - len(old)})")

    rep = {"walls": walls, "zones": zones,
           "trees": {c: len(state[c]["tr"]) for c in CHUNKS},
           "treesAdded": added}
    print(json.dumps(rep))
    if not DRY:
        with open(os.path.join(C.ROOT, "research", "qa", "areas", "a2-garden.json"), "w") as fh:
            json.dump(rep, fh, indent=1)


if __name__ == "__main__":
    main()
