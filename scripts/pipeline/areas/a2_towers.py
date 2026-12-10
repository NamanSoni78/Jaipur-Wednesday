#!/usr/bin/env python3
"""a2_towers.py — W2 mission 2 chunk-data work: Jaigarh rampart towers,
fort-interior godowns, streetlights on the Jaigarh approach road.

Adds building records to a2-owned chunks ONLY (public/world/areas.json).

1. TOWERS — repair/complete the Jaigarh rampart read:
   - reconstruct the hx ring-wall chain (wall records from 06_heroes.py)
     by greedy endpoint matching;
   - place a watch tower every 8th wall segment (midpoint), skipping
     spots within 25 m of an existing tower (the 6 from 06_heroes.py);
   - tower spec (work order): t red_sandstone, cr 1, octagonal footprint
     5-7 m across (r 2.55-3.35 m seeded), hM 8-10 (h 800-1000 seeded).

2. GODOWNS — fort interior, parade-ground flatness: long low ranges
   (t red_sandstone, rt sandstone_slab, hM 4-5, r 6) placed only after a
   worker-identical flatness probe (max-min terrain over the footprint
   must stay < h - 0.6 so no corner buries the roof into the hillside).

3. STREETLIGHTS — along the Jaigarh approach road (the cl-5 road that
   climbs from the fort village (1200,-2884) north to the rampart at
   (1200,-3454)), every 30 m, alternating sides, lateral offset w/2+2.2 m.

Idempotency: every injected record carries the marker key `w2t: 1`
(towers/godowns); re-running strips those records first, then re-adds.
The streetlight set is recomputed deterministically: existing `sl`
entries within 1.0 m of a to-add position are dropped first, so re-runs
converge to the identical list. Pipeline order: run AFTER 06_heroes.py
and 07_area_overrides.py (06 re-runs would strip all hx records,
including these - re-run this script afterwards).

Usage: python3 a2_towers.py [--dry-run]
"""
from __future__ import annotations

import json
import math
import os
import sys

import a2_common as C

DRY = "--dry-run" in sys.argv
A2 = C.area_chunks("a2")
OWNED = set(A2["chunks"])
MARK = "w2t"  # idempotency marker key on records

# ---- godown search: find flat rectangles INSIDE the ring (>505 m blob),
# then place the 4 best-spaced (>=120 m apart). Fixed sites proved too
# steep at footprint scale (spread up to 17 m) - the fort interior is much
# rougher than the 100 m DEM grid suggests.
GODOWN_WANT = 4
GODOWN_MIN_SEP = 120.0
GODOWN_SPREAD_MAX = 3.0     # m of terrain spread tolerated under a 4.6-4.8 m box
GODOWN_SIZES = [(44, 13), (38, 12), (34, 12), (30, 11)]
GODOWN_RYS = [0, 45, 90, 135]
# Jaivana cannon plaza keep-out (the a2_jaivana.py GLB site, DEM peak):
JAIVANA_XY = (535.7, -3937.4)
JAIVANA_KEEP = 34.0


def quad_pts(rec, x0, z0):
    return C.rec_world(rec, x0, z0)


def wall_ends(rec, x0, z0):
    """wall_record layout: p = [A-n, B-n, B+n, A+n] -> (A, B) world m."""
    p = C.rec_world(rec, x0, z0)
    A = ((p[0][0] + p[3][0]) / 2.0, (p[0][1] + p[3][1]) / 2.0)
    B = ((p[1][0] + p[2][0]) / 2.0, (p[1][1] + p[2][1]) / 2.0)
    return A, B


def chain_walls():
    """All hx wall records across a2 -> ordered list of (A,B,chunk)."""
    recs = []
    for cid in sorted(OWNED):
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for b in ch.get("b", []):
            if b.get("hx") and b.get("wall"):
                A, B = wall_ends(b, x0, z0)
                recs.append({"A": A, "B": B, "chunk": cid, "h": b.get("h")})
    # greedy chain: start at recs[0], repeatedly append the record whose A
    # is within tol of the current B (or whose B is within tol of current A
    # -> reversed)
    tol = 3.0
    unused = recs[:]
    chain = [unused.pop(0)]
    # extend forward
    while True:
        cur = chain[-1]["B"]
        best, bd, rev = None, tol, False
        for k, r in enumerate(unused):
            for a, b, flip in ((r["A"], r["B"], False), (r["B"], r["A"], True)):
                d = math.hypot(a[0] - cur[0], a[1] - cur[1])
                if d < bd:
                    best, bd, rev = k, d, flip
        if best is None:
            break
        r = unused.pop(best)
        if rev:
            r = {"A": r["B"], "B": r["A"], "chunk": r["chunk"], "h": r["h"]}
        chain.append(r)
    # extend backward
    while True:
        cur = chain[0]["A"]
        best, bd, rev = None, tol, False
        for k, r in enumerate(unused):
            for a, b, flip in ((r["B"], r["A"], False), (r["A"], r["B"], True)):
                d = math.hypot(a[0] - cur[0], a[1] - cur[1])
                if d < bd:
                    best, bd, rev = k, d, flip
        if best is None:
            break
        r = unused.pop(best)
        if rev:
            r = {"A": r["B"], "B": r["A"], "chunk": r["chunk"], "h": r["h"]}
        chain.insert(0, r)
    return chain, unused


def existing_towers():
    out = []
    for cid in sorted(OWNED):
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for b in ch.get("b", []):
            if b.get("hx") and not b.get("wall") and len(b.get("p", [])) == 16 and not b.get(MARK):
                c = C.rec_centroid_m(b, x0, z0)
                out.append(c)
    return out


def octagon(cx, cz, r):
    return [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4),
             cz + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def make_record(cid, pts, h_cm, extra):
    i, j = C.chunk_of(cid)
    x0, z0 = C.chunk_origin(i, j)
    loc = []
    for x, z in pts:
        loc += [round((x - x0) * 100), round((z - z0) * 100)]
    # NOTE: no hx here — 06_heroes.py strips ALL hx records on re-run and
    # only re-injects its own; our MARK alone both protects (07_area_overrides
    # only matches ov-marked/un-marked via matchers, never deletes marked)
    # and enables idempotent strip-and-reinject. The worker never reads hx.
    rec = {"p": loc, "h": h_cm, "f": 2, "r": 6, "t": "red_sandstone",
           "cr": 1, MARK: 1}
    rec.update(extra)
    return rec


def add_to_chunk(cid, rec):
    i, j = C.chunk_of(cid)
    x0, z0 = C.chunk_origin(i, j)
    ch = C.load_chunk(cid)
    ch.setdefault("b", []).append(rec)
    if not DRY:
        C.save_chunk(cid, ch)
    return cid


def chunk_of_point(x, z):
    return f"c{int((x + 4000) // 400)}_{int((z + 4000) // 400)}"


def flatness(cx, cz, ln, wid, ry_deg):
    """(spread, ymin) over the rectangle footprint - worker-identical
    bilinear samples at a 5x5 grid."""
    a = math.radians(ry_deg)
    ux, uz = math.cos(a), math.sin(a)
    vx, vz = -math.sin(a), math.cos(a)
    ys = []
    for su in (-1, -0.5, 0, 0.5, 1):
        for sv in (-1, -0.5, 0, 0.5, 1):
            x = cx + ux * ln / 2 * su + vx * wid / 2 * sv
            z = cz + uz * ln / 2 * su + vz * wid / 2 * sv
            ys.append(C.height_at(x, z))
    return max(ys) - min(ys), min(ys)


def find_godown_sites():
    """scan the Jaigarh interior (terrain abs > 508 m = inside the 505 m
    contour blob the ring traces) for flat footprints."""
    import numpy as np
    H = C.load_heightmap()
    arr = np.array(H, dtype=np.float64).reshape(1024, 1024) / 100.0  # m, rel
    absmin = 386.03
    # interior window (world m): x 380..1000, z -4000..-2900 at 4 m steps
    best = []
    for cx in range(400, 1001, 8):
        for cz in range(-3990, -2910, 8):
            # quick inside-blob check at the center (grid sample)
            gi = int(round((cx + 4000) / 8000 * 1023))
            gj = int(round((cz + 4000) / 8000 * 1023))
            if arr[gj, gi] + absmin <= 515.0:
                continue
            for ln, wid in GODOWN_SIZES:
                for ry in GODOWN_RYS:
                    spread, ymin = flatness(cx, cz, ln, wid, ry)
                    if spread <= GODOWN_SPREAD_MAX and ymin + absmin > 508.0:
                        best.append((spread, cx, cz, ln, wid, ry))
    best.sort()
    # prefer LONG ranges first (the "long godown" read), then flatness:
    # a 44 m range on 2 m of spread reads as a plinth-cut hillside store,
    # which is exactly how the real fort's terraced ranges sit.
    best.sort(key=lambda t: (-t[3], t[0]))
    picked = []
    for spread, cx, cz, ln, wid, ry in best:
        if math.hypot(cx - JAIVANA_XY[0], cz - JAIVANA_XY[1]) < JAIVANA_KEEP:
            continue  # never build over the Jaivana cannon plaza
        if all(math.hypot(cx - p[1], cz - p[2]) >= GODOWN_MIN_SEP for p in picked):
            picked.append((spread, cx, cz, ln, wid, ry))
        if len(picked) >= GODOWN_WANT:
            break
    return picked


def strip_markers():
    n = 0
    for cid in sorted(OWNED):
        ch = C.load_chunk(cid)
        bs = ch.get("b", [])
        keep = [b for b in bs if not b.get(MARK)]
        if len(keep) != len(bs):
            ch["b"] = keep
            n += len(bs) - len(keep)
            if not DRY:
                C.save_chunk(cid, ch)
    return n


def approach_road():
    """the cl-5 road polyline climbing to the fort, south->north, world m.
    c12_2 carries 3 cl-5 segments (the 328 m approach + two 41/53 m village
    spurs) and c12_1 the 276 m upper leg; only segments > 200 m are the
    approach road. The shared endpoint (1148,-3200) dedupes at 1 m."""
    pts = []
    for cid in ("c12_2", "c12_1"):
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for rd in ch.get("rd", []):
            if rd.get("cl") != 5:
                continue
            seg = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            L = sum(math.hypot(seg[k + 1][0] - seg[k][0], seg[k + 1][1] - seg[k][1])
                    for k in range(len(seg) - 1))
            if L < 200.0:
                continue
            for p in seg:
                if not pts or math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1.0:
                    pts.append(p)
    return pts


def main():
    if not DRY:
        stripped = strip_markers()
        print(f"stripped {stripped} old w2t records")
    report = {"towers": [], "godowns": [], "lights": 0}

    # ---------- 1. towers ----------
    chain, unused = chain_walls()
    ring = [r for r in chain if r["h"] != 550]
    print(f"wall chain: {len(chain)} records, {len(unused)} unmatched;"
          f" ring(650cm)={len(ring)}")
    towers = existing_towers()
    print(f"existing towers: {len(towers)}")
    new_towers = 0
    for k in range(7, len(ring), 8):  # every 8th segment (0-based: 8th = idx 7)
        r = ring[k]
        mx, mz = (r["A"][0] + r["B"][0]) / 2, (r["A"][1] + r["B"][1]) / 2
        if any(math.hypot(mx - t[0], mz - t[1]) < 25 for t in towers):
            continue
        seed = round(mx * 100 + mz * 100)
        rnd = C.mulberry32(seed)
        r_m = 2.55 + rnd() * 0.8           # 5.1-6.7 m across
        h_cm = 800 + int(rnd() * 5) * 50   # 8.0-10.0 m
        pts = octagon(mx, mz, r_m)
        cid = chunk_of_point(mx, mz)
        if cid not in OWNED:
            continue
        rec = make_record(cid, pts, h_cm, {})
        add_to_chunk(cid, rec)
        towers.append((mx, mz))
        new_towers += 1
        report["towers"].append({"chunk": cid, "x": round(mx, 1), "z": round(mz, 1),
                                  "r": round(r_m, 2), "h": h_cm / 100})
    print(f"new towers: {new_towers} (every-8th of {len(ring)} ring segments)")

    # ---------- 2. godowns ----------
    sites = find_godown_sites()
    print(f"godown sites found: {len(sites)} (want {GODOWN_WANT}, "
          f"spread<={GODOWN_SPREAD_MAX}m, sep>={GODOWN_MIN_SEP:.0f}m)")
    for gi_, (spread, cx, cz, ln, wid, ry) in enumerate(sites):
        name = "armory" if gi_ == 0 else f"store_{chr(97 + gi_ - 1)}"
        h_cm = 480 if spread < 1.0 else 460
        print(f"godown {name:8} ({cx},{cz}) {ln}x{wid} ry={ry} spread={spread:.2f}m")
        a = math.radians(ry)
        ux, uz = math.cos(a), math.sin(a)
        vx, vz = -math.sin(a), math.cos(a)
        pts = [(cx + ux * ln / 2 + vx * wid / 2, cz + uz * ln / 2 + vz * wid / 2),
               (cx - ux * ln / 2 + vx * wid / 2, cz - uz * ln / 2 + vz * wid / 2),
               (cx - ux * ln / 2 - vx * wid / 2, cz - uz * ln / 2 - vz * wid / 2),
               (cx + ux * ln / 2 - vx * wid / 2, cz + uz * ln / 2 - vz * wid / 2)]
        seed = round(cx * 100 + cz * 100)
        rnd = C.mulberry32(seed)
        j = (rnd() * 2 - 1) * 0.05
        wall = [max(0, min(255, round(v * (1 + j)))) for v in (0xc4, 0x7a, 0x62)]
        cid = chunk_of_point(cx, cz)
        rec = make_record(cid, pts, h_cm,
                          {"f": 1, "rt": "sandstone_slab", "c": wall,
                           "rc": [0xb8, 0x83, 0x6a], "nm": f"Jaigarh {name}"})
        add_to_chunk(cid, rec)
        report["godowns"].append({"name": name, "chunk": cid, "x": cx, "z": cz,
                                  "len": ln, "wid": wid, "h": h_cm / 100,
                                  "spread": round(spread, 2)})

    # ---------- 3. approach-road streetlights ----------
    road = approach_road()
    L = 0.0
    for k in range(len(road) - 1):
        L += math.hypot(road[k + 1][0] - road[k][0], road[k + 1][1] - road[k][1])
    print(f"approach road length: {L:.0f} m ({len(road)} pts)")
    step = 30.0
    off = 5.2  # w6/2 + 2.2
    added = {}
    acc = step  # first light 30 m in
    side = 0
    for k in range(len(road) - 1):
        ax, az = road[k]
        bx, bz = road[k + 1]
        seg = math.hypot(bx - ax, bz - az)
        while acc <= seg:
            t = acc / seg
            px, pz = ax + (bx - ax) * t, az + (bz - az) * t
            dx, dz = (bx - ax) / seg, (bz - az) / seg
            s = -1 if side % 2 == 0 else 1
            lx, lz = px - dz * off * s, pz + dx * off * s
            cid = chunk_of_point(lx, lz)
            if cid in OWNED:
                added.setdefault(cid, []).append((lx, lz))
            side += 1
            acc += step
        acc -= seg
    n_lights = 0
    for cid, pts in sorted(added.items()):
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        sl = ch.get("sl", [])
        want = [(round((x - x0) * 100), round((z - z0) * 100)) for x, z in pts]
        # drop existing sl within 1 m of a to-add position (idempotent re-add)
        def near(w):
            return any((s[0] - w[0]) ** 2 + (s[1] - w[1]) ** 2 < 10000 for s in sl)
        keep = [s for s in sl if not near(s)]
        final = keep + want
        if len(final) > 120:
            final = final[:120]
        ch["sl"] = final
        n_lights += len(want)
        if not DRY:
            C.save_chunk(cid, ch)
        print(f"  {cid}: +{len(want)} sl (chunk now {len(final)})")
    report["lights"] = n_lights

    out = os.path.join(C.ROOT, "research", "qa", "areas", "a2-towers.json")
    if not DRY:
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
        print(f"wrote {out}")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v)
                      for k, v in report.items()}))


if __name__ == "__main__":
    main()
