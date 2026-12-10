#!/usr/bin/env python3
"""a2_shore.py — W2 mission 4: Man Sagar north/west-shore ghats + palms.

Design (from research/qa/areas/a2-shore-probe.json, re-probed fine here):
the lake's visual waterline is the `wa` polygon boundary (water plane
26.44 m rel = abs 412.47 m; the DEM contour wobbles +/-20 m around it on
banks this flat, so the wa curve — not the contour — is the line the eye
follows). The bank rises gently WEST/NORTH of the boundary; ghats step
UP inland like the real Man Sagar / Maota embankments.

Runs (all records t:red_sandstone, cr:1, r:6, marker w2s — NEVER hx,
06_heroes re-runs strip hx; see a2_towers.py note):
  A  z -3288..-3100  arm west shore + bight diagonal (water E/SE of the
     boundary; 690 m) — 3 stepped lines, offsets 4/9/15 m inland,
     h 200/250/300 cm
  B  z -3092..-2152  main west shore past Jal Mahal to the south dam
     (932 m) — same 3 lines; the bight-mouth corner (z -3100..-3092,
     a flat mudflat where the shore swings 88 m west) is left open
  T  tip arc x 2296..2392 (water S; 100 m) — 2 lines, offsets 4/10,
     h 220/300
  L  lobe north shore x 2456..2545 (water S; 90 m; the mudflat gap
     x 2392..2456 has no distinct shore — skipped) — 1 line, offset 5,
     h 240
  +  ceremonial stair blocks (offset 2..16, h 280) every ~200 m on run B
     (z -3000/-2800/-2600/-2400/-2200) and at 30%/70% arc of run A;
     line segments within 5 m of a stair z are skipped (the stair cuts
     the steps, as at real ghats)
  +  palm clusters (kind 1, scale 90-130) every ~80 m of shoreline,
     3-5 palms at 5-15 m inland, on land only, clear of buildings
     (2.5 m), ghat quads (1.5 m) and existing trees (4 m)

Segment skip: any building footprint edge (ALL records incl. heroes and
other w2 markers — e.g. the Kanak garden T3 south wall at z=-3150)
within 2.0 m of a quad kills that quad.

The `wa` polygons themselves are NEVER touched (W11 owns water).

Idempotent: w2s records are stripped from every possible chunk and
re-injected; palm positions are deterministic (seeded per anchor) and
deduped against existing trees, so re-runs add 0 palms and chunks stay
byte-identical (gzip mtime=0).

Dependency note (risk): if W11 re-shapes the lake `wa` polys, re-run
this script to re-trace the shoreline.

Usage: python3 a2_shore.py [--dry-run]
"""
from __future__ import annotations

import json
import math
import os
import sys

import a2_common as C

DRY = "--dry-run" in sys.argv
MARK = "w2s"
# every chunk a w2s record or shore palm can land in (centroid assignment;
# c16_1 included: the lobe line at z=-3205 crosses the seam — a2-owned)
CHUNKS = ("c14_2", "c14_3", "c14_4", "c15_1", "c15_2", "c16_1", "c16_2")
LAKE_CHUNKS = ("c14_2", "c14_3", "c14_4", "c15_1", "c15_2", "c15_3",
               "c15_4", "c16_2", "c17_3")
WL = 26.44                     # water plane, m rel (probe constant)
SAND = (0xc4, 0x7a, 0x62)      # matches garden terrace fronts
WALL_W = 1.4                   # ghat wall thickness (m), 0.7 each side
SEG_LEN = 44.0                 # merge target (m)
CLEAR_B = 2.0                  # building clear distance (m)

# runs: z-runs (id, "z", z_lo, z_hi, step, hint, lines) trace the WESTMOST
# water x per z-slice (N-S shores); x-runs (id, "x", x_lo, x_hi, step,
# z_lo, z_hi, lines) trace the NORTHMOST water z per x-slice (E-W shores).
# A bight north shore is ~55:1 (nearly E-W) — a z-sweep cannot track it,
# hence the x-run A1; the arm west shoulder is N-S — z-run A2.
# lines = [(offset_m, h_cm)].
Z_RUNS = [
    ("A2", "z", -3288.0, -3184.0, 4.0, 2290.0, ((4, 220),)),
    ("B", "z", -3092.0, -2152.0, 4.0, 1650.0,
     ((4, 200), (9, 250), (15, 300))),
]
X_RUNS = [
    ("A1", "x", 1628.0, 2292.0, 4.0, -3220.0, -3060.0,
     ((4, 200), (9, 250), (15, 300))),
    ("T", "x", 2296.0, 2392.0, 4.0, -3380.0, -3150.0,
     ((4, 220), (10, 300))),
    ("L", "x", 2456.0, 2545.0, 4.0, -3260.0, -3120.0, ((5, 240),)),
]
STAIRS_B = (-3000.0, -2800.0, -2600.0, -2400.0, -2200.0)
STAIRS_A1_FRAC = (0.25, 0.5, 0.75)
PALM_STEP = 80.0               # anchor spacing along the shoreline (m)


def load_lake_polys():
    polys = []
    for cid in LAKE_CHUNKS:
        d = CACHE.get(cid) or C.load_chunk(cid)
        CACHE[cid] = d
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        for w in d.get("wa", []):
            if abs(w["lvl"] - 2644) > 5:
                continue
            p = w["p"]
            polys.append([(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0)
                          for k in range(0, len(p), 2)])
    return polys


CACHE = {}                     # cid -> chunk dict (mutated, saved at end)


def inside(polys, x, z):
    return any(C.point_in_poly(x, z, poly) for poly in polys)


def westmost(polys, z, hint):
    """westmost water x at z, scanning a +/-60 m window around hint."""
    x = hint - 60.0
    while x <= hint + 60.0:
        if inside(polys, x, z):
            return x
        x += 1.0
    return None


def northmost(polys, x, lo, hi):
    """northmost (min) water z at x, scanning z in [lo, hi] (1 m steps)."""
    z = lo
    while z <= hi:
        if inside(polys, x, z):
            return z
        z += 1.0
    return None


def shoreline(rid, kind, lo, hi, step, a, b, polys):
    """ordered shore points [(x, z), ...] for a run.
    z-runs: a = westmost-scan hint; x-runs: a,b = z-scan band."""
    pts = []
    if kind == "z":
        hint = a
        z = lo
        while z <= hi + 0.01:
            x = westmost(polys, z, hint)
            if x is not None:
                pts.append((x, z))
                hint = x          # narrow the next scan
            z += step
    else:
        zlo, zhi = a, b
        x = lo
        while x <= hi + 0.01:
            z = northmost(polys, x, zlo, zhi)
            if z is not None:
                pts.append((x, z))
            x += step
    return pts


def segments(pts, target):
    """merge shore points into ~target-length segments [(A, B), ...]"""
    out = []
    i = 0
    n = len(pts)
    while i < n - 1:
        j = i + 1
        while j < n - 1 and math.dist(pts[i], pts[j + 1]) <= target:
            j += 1
        out.append((pts[i], pts[j]))
        i = j
    return out


def split_at_stairs(segs, stair_pts, gap=2.5):
    """Cut a 2*gap m opening in the segment list at every stair anchor
    lying on a segment (the stair block pierces the lines, like a real
    ghat flight). Returns a new [(A, B), ...] list."""
    out = []
    for A, B in segs:
        ax, az = A
        bx, bz = B
        dx, dz = bx - ax, bz - az
        ln = math.hypot(dx, dz) or 1.0
        ux, uz = dx / ln, dz / ln
        # stair anchors lying within 4 m of this segment, as t-params
        cuts = []
        for sx, sz in stair_pts:
            t = ((sx - ax) * ux + (sz - az) * uz)
            if t < gap or t > ln - gap:
                continue
            px, pz = ax + ux * t, az + uz * t
            if math.hypot(sx - px, sz - pz) < 4.0:
                cuts.append(t)
        if not cuts:
            out.append((A, B))
            continue
        cuts.sort()
        # build sub-segments, leaving a gap around each cut
        pieces = []
        start = 0.0
        for t in cuts:
            pieces.append((start, t - gap))
            start = t + gap
        pieces.append((start, ln))
        for s, e in pieces:
            if e - s < 6.0:        # too short to stand alone
                continue
            out.append(((ax + ux * s, az + uz * s),
                        (ax + ux * e, az + uz * e)))
    return out


def split_at_buildings(segs, clear=CLEAR_B, pad=1.5, min_len=6.0):
    """Cut segments around any building footprint within `clear` of the
    line (sampled every 0.5 m; blocked runs widened by `pad`). Pieces
    shorter than min_len drop. Ghat lines thus part around shore houses
    instead of slicing through them (the corner-only collision bug was
    caught by research/qa/areas/verify_ghats.js)."""
    out = []
    for A, B in segs:
        ax, az = A
        dx, dz = B[0] - ax, B[1] - az
        ln = math.hypot(dx, dz) or 1.0
        ux, uz = dx / ln, dz / ln
        nsamp = int(ln * 2) + 1
        blocked = [point_blocked(ax + ux * (i * 0.5), az + uz * (i * 0.5),
                                 clear) for i in range(nsamp)]
        if not any(blocked):
            out.append((A, B))
            continue
        pieces = []
        start = 0.0
        i = 0
        while i < nsamp:
            if blocked[i]:
                j = i
                while j + 1 < nsamp and blocked[j + 1]:
                    j += 1
                t0 = max(0.0, i * 0.5 - pad)
                t1 = min(ln, j * 0.5 + pad)
                pieces.append((start, t0))
                start = t1
                i = j + 1
            else:
                i += 1
        pieces.append((start, ln))
        for s, e in pieces:
            if e - s >= min_len:
                out.append(((ax + ux * s, az + uz * s),
                            (ax + ux * e, az + uz * e)))
    return out


def inward_normal(polys, A, B):
    """unit normal of AB pointing to LAND (away from the lake union)."""
    dx, dz = B[0] - A[0], B[1] - A[1]
    ln = math.hypot(dx, dz) or 1.0
    nx, nz = -dz / ln, dx / ln
    mx, mz = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
    if inside(polys, mx + nx * 2.5, mz + nz * 2.5):
        nx, nz = -nx, -nz        # that side is water -> flip
    return nx, nz


def quad(A, B, n, off, w=WALL_W):
    """offset quad (4 world pts) for wall segment AB pushed `off` inland."""
    ax, az = A[0] + n[0] * off, A[1] + n[1] * off
    bx, bz = B[0] + n[0] * off, B[1] + n[1] * off
    return [(ax + n[0] * w / 2, az + n[1] * w / 2),
            (bx + n[0] * w / 2, bz + n[1] * w / 2),
            (bx - n[0] * w / 2, bz - n[1] * w / 2),
            (ax - n[0] * w / 2, az - n[1] * w / 2)]


# ---- collision model (world-coordinate footprints, cached) ----
_FOOT = None


def footprints():
    global _FOOT
    if _FOOT is None:
        _FOOT = []
        for cid in CHUNKS:
            d = CACHE.get(cid) or C.load_chunk(cid)
            CACHE[cid] = d
            i, j = C.chunk_of(cid)
            x0, z0 = C.chunk_origin(i, j)
            for b in d.get("b", []):
                pts = C.rec_world(b, x0, z0)
                if len(pts) >= 3:
                    _FOOT.append(pts)
    return _FOOT


def quad_blocked(qp):
    """True if any footprint edge comes within CLEAR_B of the quad.
    Samples every quad EDGE at <=1 m intervals (corner-only testing misses
    mid-span obstacles on 40 m walls — caught by verify_ghats.js)."""
    # sample points along the quad perimeter
    samples = []
    n = len(qp)
    for k in range(n):
        a = qp[k]
        b = qp[(k + 1) % n]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        steps = max(1, int(math.ceil(ln)))
        for s in range(steps + 1):
            t = s / steps
            samples.append((a[0] + (b[0] - a[0]) * t,
                            a[1] + (b[1] - a[1]) * t))
    for fp in footprints():
        fmin_x = min(p[0] for p in fp) - CLEAR_B
        fmax_x = max(p[0] for p in fp) + CLEAR_B
        fmin_z = min(p[1] for p in fp) - CLEAR_B
        fmax_z = max(p[1] for p in fp) + CLEAR_B
        if (max(p[0] for p in qp) < fmin_x or min(p[0] for p in qp) > fmax_x
                or max(p[1] for p in qp) < fmin_z
                or min(p[1] for p in qp) > fmax_z):
            continue              # bbox reject
        m = len(fp)
        for k in range(m):
            a = fp[k]
            bb = fp[(k + 1) % m]
            for px, pz in samples:
                if C.seg_dist(px, pz, a[0], a[1], bb[0], bb[1]) < CLEAR_B:
                    return True
    return False


def point_blocked(x, z, r):
    for fp in footprints():
        fmin_x = min(p[0] for p in fp) - r
        fmax_x = max(p[0] for p in fp) + r
        fmin_z = min(p[1] for p in fp) - r
        fmax_z = max(p[1] for p in fp) + r
        if not (fmin_x <= x <= fmax_x and fmin_z <= z <= fmax_z):
            continue
        n = len(fp)
        for k in range(n):
            a = fp[k]
            bb = fp[(k + 1) % n]
            if C.seg_dist(x, z, a[0], a[1], bb[0], bb[1]) < r:
                return True
    return False


# ---- chunk emission ----
def add_rec(pts, h_cm, extra):
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    ci = int((cx + 4000) // 400)
    cj = int((cz + 4000) // 400)
    cid = f"c{ci}_{cj}"
    if cid not in CHUNKS:
        raise SystemExit(f"record centroid escaped CHUNKS: {cid} at "
                         f"({cx:.1f},{cz:.1f})")
    i, j = C.chunk_of(cid)
    x0, z0 = C.chunk_origin(i, j)
    loc = []
    for x, z in pts:
        loc += [round((x - x0) * 100), round((z - z0) * 100)]
    rec = {"p": loc, "h": h_cm, "f": 1, "r": 6, "t": "red_sandstone",
           "cr": 1, "rc": list(SAND), MARK: 1}
    rec.update(extra)
    CACHE.setdefault(cid, C.load_chunk(cid) if cid not in CACHE else CACHE[cid])
    CACHE[cid].setdefault("b", []).append(rec)
    return cid


def add_tree(wx, wz, scale, kind=1):
    ci = int((wx + 4000) // 400)
    cj = int((wz + 4000) // 400)
    cid = f"c{ci}_{cj}"
    if cid not in CHUNKS:
        return None
    ch = CACHE.setdefault(cid, C.load_chunk(cid))
    tr = ch.setdefault("tr", [])
    if len(tr) >= 400:
        return None
    i, j = C.chunk_of(cid)
    x0, z0 = C.chunk_origin(i, j)
    tr.append([round((wx - x0) * 100), round((wz - z0) * 100),
               scale, kind])
    return cid


def existing_trees():
    out = []
    for cid in CHUNKS:
        ch = CACHE.get(cid) or C.load_chunk(cid)
        CACHE[cid] = ch
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        for t in ch.get("tr", []):
            out.append((x0 + t[0] / 100.0, z0 + t[1] / 100.0))
    return out


def main():
    # ---- 1. strip old w2s records ----
    stripped = 0
    for cid in CHUNKS:
        ch = CACHE.get(cid) or C.load_chunk(cid)
        CACHE[cid] = ch
        bs = ch.get("b", [])
        keep = [b for b in bs if not b.get(MARK)]
        stripped += len(bs) - len(keep)
        ch["b"] = keep
    print(f"stripped {stripped} old {MARK} records")

    polys = load_lake_polys()

    # ---- 2. trace shorelines ----
    runs = []
    for spec in Z_RUNS + X_RUNS:
        rid, kind, lo, hi, step = spec[:5]
        if kind == "z":
            a, b, lines = spec[5], None, spec[6]
        else:
            a, b, lines = spec[5], spec[6], spec[7]
        pts = shoreline(rid, kind, lo, hi, step, a, b, polys)
        segs = segments(pts, SEG_LEN)
        runs.append({"id": rid, "pts": pts, "segs": segs, "lines": lines})
        length = sum(math.dist(p, q) for p, q in segs)
        print(f"run {rid}: {len(pts)} shore pts, {len(segs)} segments, "
              f"{length:.0f} m of shoreline")

    # stair anchors: fixed z on run B (interpolated onto the shore curve)
    # + arc fractions on run A1
    stair_pts = []                # (x, z) world anchor per stair
    rb = next(r for r in runs if r["id"] == "B")
    ra = next(r for r in runs if r["id"] == "A1")
    for zc in STAIRS_B:
        # interpolate shoreline x at zc
        x = None
        for (ax, az), (bx, bz) in rb["segs"]:
            if min(az, bz) <= zc <= max(az, bz):
                t = 0.0 if az == bz else (zc - az) / (bz - az)
                x = ax + (bx - ax) * t
                break
        if x is not None:
            stair_pts.append((x, zc))
    for frac in STAIRS_A1_FRAC:
        stair_pts.append(arc_point(ra["pts"], frac))
    print(f"stair anchors: {len(stair_pts)}")

    # cut a 5 m gap in every run's segments at each stair anchor lying on
    # them (the stair block pierces all three lines, as at real ghats),
    # then split around buildings (ghats part around shore structures)
    for r in runs:
        r["segs"] = split_at_stairs(r["segs"], stair_pts)
        r["segs"] = split_at_buildings(r["segs"])

    # ---- 3. ghat lines + stairs ----
    stats = {"lines": 0, "stairs": 0, "skipped": 0}
    quads = []                    # emitted quads (for palm clearance)
    for r in runs:
        for si, (A, B) in enumerate(r["segs"]):
            n = inward_normal(polys, A, B)
            zc = (A[1] + B[1]) / 2
            for off, h_cm in r["lines"]:
                qp = quad(A, B, n, off)
                if quad_blocked(qp):
                    stats["skipped"] += 1
                    continue
                # subtle per-segment tone jitter (style bar: no repetition)
                g = C.mulberry32(si * 7919 + off * 100 + int(zc))
                jit = int((g() - 0.5) * 12)
                rc = [max(0, min(255, SAND[0] + jit)),
                      max(0, min(255, SAND[1] + jit // 2)),
                      SAND[2]]
                add_rec(qp, h_cm, {"rc": rc})
                quads.append(qp)
                stats["lines"] += 1
    for sx, sz in stair_pts:
        # stairs belong to run B (main shore) or run A (diagonal); find the
        # local inward normal from the run's nearest segment
        r = rb if sz >= -3100 else ra
        best, bd = None, 1e9
        for A, B in r["segs"]:
            d = C.seg_dist(sx, sz, A[0], A[1], B[0], B[1])
            if d < bd:
                bd, best = d, (A, B)
        A, B = best
        n = inward_normal(polys, A, B)
        tx, tz = -n[1], n[0]      # along-shore tangent
        # stair quad: 4 m wide (along shore), from offset 2 to 16 inland
        qp = [(sx + n[0] * 16 + tx * 2, sz + n[1] * 16 + tz * 2),
              (sx + n[0] * 2 + tx * 2, sz + n[1] * 2 + tz * 2),
              (sx + n[0] * 2 - tx * 2, sz + n[1] * 2 - tz * 2),
              (sx + n[0] * 16 - tx * 2, sz + n[1] * 16 - tz * 2)]
        if not quad_blocked(qp):
            add_rec(qp, 280, {})
            quads.append(qp)
            stats["stairs"] += 1

    # ---- 4. palm clusters ----
    trees = existing_trees()
    palm_added = 0
    anchors = 0
    for r in runs:
        pts = r["pts"]
        total = sum(math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1))
        k = 0
        acc = PALM_STEP / 2
        while k < len(pts) - 1:
            seglen = math.dist(pts[k], pts[k + 1])
            while acc >= seglen:
                acc -= seglen
                k += 1
                if k >= len(pts) - 1:
                    break
            if k >= len(pts) - 1:
                break
            t = acc / seglen
            ax = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t
            az = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t
            acc += PALM_STEP
            anchors += 1
            g = C.mulberry32(int(ax * 100 + az * 100) & 0xFFFF)
            n_in = inward_normal(polys, pts[k], pts[k + 1])
            for _ in range(4 + int(g() * 4)):
                # palms mix water-edge / between-steps / promenade spots
                # (lines occupy 4..16 m inland, 1.4 m thick; the 1.2 m
                # quad clearance keeps palms out of the walls themselves).
                # ALL rng draws happen unconditionally so the candidate
                # stream is acceptance-independent -> re-runs regenerate
                # identical candidates and dedup to zero (idempotency).
                off = 5.0 + g() * 21.0
                al = (g() - 0.5) * 12.0
                scale = 90 + int(g() * 41)
                px = ax + n_in[0] * off - n_in[1] * al
                pz = az + n_in[1] * off + n_in[0] * al
                if inside(polys, px, pz):
                    continue                       # must be on land
                if point_blocked(px, pz, 2.5):
                    continue
                if any(math.dist((px, pz), q) < 4.0 for q in trees):
                    continue
                if any(C.seg_dist(px, pz,
                                  qp[m][0], qp[m][1],
                                  qp[(m + 1) % 4][0], qp[(m + 1) % 4][1]) < 1.2
                       for qp in quads for m in range(4)):
                    continue
                cid = add_tree(px, pz, scale)
                if cid:
                    trees.append((px, pz))
                    palm_added += 1

    # ---- 5. report + save ----
    print(f"ghat line segments: {stats['lines']} (skipped {stats['skipped']})")
    print(f"stairs: {stats['stairs']}  palms added: {palm_added} "
          f"({anchors} anchors)")
    rep = {"runs": [{"id": r["id"],
                     "segments": len(r["segs"]),
                     "shorelineM": round(sum(math.dist(a, b)
                                             for a, b in r["segs"]), 1)}
                    for r in runs],
           "lines": stats["lines"], "skipped": stats["skipped"],
           "stairs": stats["stairs"], "palmsAdded": palm_added,
           "palmAnchors": anchors,
           "recordsPerChunk": {}, "treesPerChunk": {}}
    for cid in CHUNKS:
        ch = CACHE.get(cid)
        if ch is None:
            continue
        rep["recordsPerChunk"][cid] = sum(
            1 for b in ch.get("b", []) if b.get(MARK))
        rep["treesPerChunk"][cid] = len(ch.get("tr", []))
    path = os.path.join(C.ROOT, "research", "qa", "areas", "a2-shore.json")
    with open(path, "w") as fh:
        json.dump(rep, fh, indent=1)
    if not DRY:
        for cid in CHUNKS:
            if cid in CACHE:
                C.save_chunk(cid, CACHE[cid])
    print(f"wrote {path}")
    print(json.dumps(rep["recordsPerChunk"], indent=1))
    print(json.dumps(rep["treesPerChunk"], indent=1))


def arc_point(pts, frac):
    total = sum(math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1))
    target = total * frac
    acc = 0.0
    for k in range(len(pts) - 1):
        d = math.dist(pts[k], pts[k + 1])
        if acc + d >= target:
            t = (target - acc) / d
            return (pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t,
                    pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t)
        acc += d
    return pts[-1]


if __name__ == "__main__":
    main()
