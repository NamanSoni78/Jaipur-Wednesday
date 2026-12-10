#!/usr/bin/env python3
"""a1_forest.py — W1 tree & vegetation enrichment for area a1 (Nahargarh Ridge
& Northwest Wilds). Work order 1, mission 2.

Enriches the `tr` arrays of the 97 a1 chunks:

  * valleys + north-facing slopes + forest zones -> dense broadleaf (kind 0)
  * ridge tops -> scrub (kind 2) + scattered dhok/khejri forms (kind 3,
    low scale — rendered tall/thin by TREE_KIND_SCALE, reads as dry-forest)
  * near villages/roads -> palm clusters (kind 1, groups of 3-7)
  * farmland -> solitary big shade trees + palm clusters at farmyards

DESIGN (re-runnable, deterministic, never hand-placed):
  * Existing pipeline trees are NEVER deleted or moved (except the Sunset
    Point 25 m clearing, which a1_landmarks.py does before this runs).
  * New candidates are a PURE function of static inputs: heightmap.bin,
    chunk zn/rd/b geometry, and constants below. A jittered 13.33 m grid
    (30x30 candidates per chunk) is classified by zone + terrain; each
    candidate consumes draws from mulberry32(round(wx*100+wz*100)) — the
    same seed rule the worker uses per building (seed taken at the
    UN-jittered grid point, so it is stable).
  * Merge rule: keep existing trees, then take candidates in deterministic
    priority order, skipping any candidate < MIN_DIST m from an
    already-kept tree, until the 400/chunk cap. This is idempotent by
    construction: run 1 output = E + A. Re-run with existing = E+A: every
    candidate is either near E (rejected both times), in A (near itself),
    or beyond cap — so the second run adds nothing; output is byte-identical.
  * Footprint-changing steps must run BEFORE this script (canonical order):
    07_area_overrides rules -> a1_landmarks.py -> a1_forest.py -> a1_props.py.

Usage:
  python3 scripts/pipeline/areas/a1_forest.py --stats    # current tr state
  python3 scripts/pipeline/areas/a1_forest.py --dry-run  # report only
  python3 scripts/pipeline/areas/a1_forest.py            # apply
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(PIPE, "..", ".."))

sys.path.insert(0, PIPE)
from importlib import import_module
_ov = import_module("07_area_overrides")  # module name starts with a digit

CS = 400.0
WORLD = 8000.0

# ---------------- constants (tuned for the a1 wilderness) ----------------

CAP = 400                 # SPEC-WORLD-DATA tr cap per chunk
MIN_DIST = 4.0            # min spacing between any two kept trees (m)
GRID_N = 30               # 30x30 jittered candidates per chunk (13.33 m)
SUNSET_XY = (-485.7, 675.0)   # Sunset Point plaza clearing (mission 4)
SUNSET_R = 25.0
BUILDING_BUFFER = 1.0     # skip trees within 1 m of footprints (spec rule)
ROAD_BUFFER = 1.0         # skip trees on road surface (w/2 + buffer)
ZONE_PRIO = [5, 1, 0, 3, 2, 4, 6]  # spec: water>forest>park>farm>scrub>barren>urban
ZONE_NAMES = ["park", "forest", "scrub", "farmland", "barren", "water", "urban"]

# classification tables: (kind, p, scale_lo, scale_hi) per context.
# kind: 0 broadleaf, 1 palm, 2 scrub, 3 pine (dhok/khejri dry-forest form)
RULES = {
    "forest":     [(0, 0.88, 90, 150)],
    "park":       [(0, 0.30, 95, 150), (1, 0.05, 95, 135)],
    "scrub":      [(2, 0.60, 60, 100), (3, 0.10, 55, 85)],
    "farmland":   [(0, 0.055, 120, 175)],
    "barren":     [(2, 0.16, 55, 90), (3, 0.05, 55, 80)],
    "urban":      [(0, 0.16, 95, 155)],
    # terrain-driven (no zone poly covers the point)
    "valleynorth": [(0, 0.85, 95, 165)],  # valley + north-facing slope: dense
    "valley":     [(0, 0.45, 90, 160)],   # flat valley floor
    "northslope": [(0, 0.45, 90, 150)],
    "ridge":      [(2, 0.50, 60, 95), (3, 0.10, 55, 80)],
    "wild":       [(0, 0.12, 90, 145), (2, 0.20, 55, 90)],
}

# palm cluster pass
PALM_ROAD_STEP = 60.0     # cluster seed every 60 m along roads cl<=7
PALM_ROAD_P = 0.42
PALM_ROAD_OFFSET = 5.0    # lateral offset beyond road half-width (m)
PALM_VILL_CELL = 80.0     # village courtyard cluster cells
PALM_VILL_MINB = 12       # buildings per cell to qualify as courtyard
PALM_VILL_P = 0.38

# terrain thresholds (m)
VALLEY_RELIEF = 6.0       # center lower than 120 m ring mean by this much
NORTH_GRAD = 0.04         # dh/dz > 0 => surface tilts north (moister side)
SLOPE_MIN = 0.05          # |grad| needed to call it a slope at all
RIDGE_RELIEF = -8.0       # center higher than ring mean
RIDGE_MIN_ELEV = 100.0

# ---------------- heightmap ----------------

_HM = None
_HM_RES = 1024


def _hm():
    global _HM
    if _HM is None:
        import array as _a
        buf = _a.array("H")
        with open(os.path.join(ROOT, "public", "world", "heightmap.bin"), "rb") as fh:
            buf.fromfile(fh, _HM_RES * _HM_RES)
        _HM = buf
    return _HM


def h_at(x: float, z: float) -> float:
    """bilinear height (meters, relative) — mirrors the worker's heightAt."""
    hm = _hm()
    fx = (x + WORLD / 2) / WORLD * _HM_RES - 0.5
    fz = (z + WORLD / 2) / WORLD * _HM_RES - 0.5
    x0 = min(_HM_RES - 2, max(0, int(math.floor(fx))))
    z0 = min(_HM_RES - 2, max(0, int(math.floor(fz))))
    tx = min(1.0, max(0.0, fx - x0))
    tz = min(1.0, max(0.0, fz - z0))
    g = lambda c, r: hm[r * _HM_RES + c] / 100.0
    return (g(x0, z0) * (1 - tx) * (1 - tz) + g(x0 + 1, z0) * tx * (1 - tz)
            + g(x0, z0 + 1) * (1 - tx) * tz + g(x0 + 1, z0 + 1) * tx * tz)


# ---------------- geometry helpers ----------------

def point_in_poly(px, pz, poly):
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    if l2 == 0:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def ring_area(pts):
    a = 0.0
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def bbox_of(poly):
    xs = [q[0] for q in poly]
    zs = [q[1] for q in poly]
    return min(xs), max(xs), min(zs), max(zs)


# ---------------- chunk context ----------------

BCELL = 50.0   # building spatial index cell (m)


class ChunkCtx:
    """Static per-chunk lookup structures (zones, roads, footprints, trees)."""

    def __init__(self, cid, ch):
        self.cid = cid
        self.ch = ch
        self.i, self.j = (int(v) for v in cid[1:].split("_"))
        self.x0 = self.i * CS - WORLD / 2
        self.z0 = self.j * CS - WORLD / 2
        # zones: (type, world poly) sorted spec-priority, largest first
        zs = []
        for z in ch.get("zn", []):
            poly = [(self.x0 + z["p"][k] / 100.0, self.z0 + z["p"][k + 1] / 100.0)
                    for k in range(0, len(z["p"]), 2)]
            if len(poly) >= 3:
                zs.append((z.get("t", -1), poly, ring_area(poly)))
        zs.sort(key=lambda t: (ZONE_PRIO.index(t[0]) if t[0] in ZONE_PRIO else 99, -t[2]))
        self.zones = zs
        # roads: (pts world m, width m, class)
        self.roads = []
        for rd in ch.get("rd", []):
            pts = [(self.x0 + rd["pts"][k] / 100.0, self.z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            if len(pts) >= 2:
                self.roads.append((pts, (rd.get("w", 500)) / 100.0, rd.get("cl", 0)))
        # building footprints in a coarse spatial index
        self.bgrid = defaultdict(list)
        self.bpolys = []
        for b in ch.get("b", []):
            p = b.get("p")
            if not p or len(p) < 6:
                continue
            poly = [(self.x0 + p[k] / 100.0, self.z0 + p[k + 1] / 100.0)
                    for k in range(0, len(p), 2)]
            x0, x1, z0, z1 = bbox_of(poly)
            rec = (poly, x0 - BUILDING_BUFFER, x1 + BUILDING_BUFFER,
                   z0 - BUILDING_BUFFER, z1 + BUILDING_BUFFER)
            self.bpolys.append(rec)
            for gx in range(int((x0 - BUILDING_BUFFER) // BCELL), int((x1 + BUILDING_BUFFER) // BCELL) + 1):
                for gz in range(int((z0 - BUILDING_BUFFER) // BCELL), int((z1 + BUILDING_BUFFER) // BCELL) + 1):
                    self.bgrid[(gx, gz)].append(len(self.bpolys) - 1)
        # existing trees (world m) in a spatial index for proximity queries
        self.trees = [(t[0] / 100.0 + self.x0, t[1] / 100.0 + self.z0) for t in ch.get("tr", [])]

    # ---- queries ----

    def zone_at(self, x, z):
        for t, poly, _a in self.zones:
            if point_in_poly(x, z, poly):
                return t
        return None

    def near_building(self, x, z):
        """inside a footprint or within BUILDING_BUFFER of its edges."""
        for idx in self.bgrid.get((int(x // BCELL), int(z // BCELL)), ()):
            poly, bx0, bx1, bz0, bz1 = self.bpolys[idx]
            if x < bx0 or x > bx1 or z < bz0 or z > bz1:
                continue
            if point_in_poly(x, z, poly):
                return True
            for k in range(len(poly)):
                q = poly[(k + 1) % len(poly)]
                if seg_dist(x, z, poly[k][0], poly[k][1], q[0], q[1]) <= BUILDING_BUFFER:
                    return True
        return False

    def on_road(self, x, z):
        for pts, w, cl in self.roads:
            half = w / 2 + ROAD_BUFFER
            for k in range(len(pts) - 1):
                if seg_dist(x, z, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]) <= half:
                    return True
        return False


# ---------------- terrain classification ----------------

def terrain_class(x, z, elev):
    """valleynorth / valley / northslope / ridge / wild — from heightmap."""
    d = 15.0
    gx = (h_at(x + d, z) - h_at(x - d, z)) / (2 * d)
    gz = (h_at(x, z + d) - h_at(x, z - d)) / (2 * d)
    slope = math.hypot(gx, gz)
    acc = 0.0
    for k in range(8):
        a = 2 * math.pi * k / 8
        acc += h_at(x + 120 * math.cos(a), z + 120 * math.sin(a))
    relief = acc / 8 - elev
    north = slope > SLOPE_MIN and gz > NORTH_GRAD
    if relief < RIDGE_RELIEF and elev > RIDGE_MIN_ELEV:
        return "ridge"
    if relief > VALLEY_RELIEF:
        return "valleynorth" if north else "valley"
    if north:
        return "northslope"
    return "wild"


# ---------------- candidate generation ----------------

def gen_candidates(ctx):
    """jittered-grid candidates, deterministic cap order. Pure per statics."""
    out = []
    step = CS / GRID_N
    for gx in range(GRID_N):
        for gz in range(GRID_N):
            bx = ctx.x0 + (gx + 0.5) * step
            bz = ctx.z0 + (gz + 0.5) * step
            seed = round(bx * 100 + bz * 100)      # worker seed rule (grid pt)
            rng = _ov.mulberry32(seed)
            prio = rng()                           # deterministic cap order
            jx = (rng() - 0.5) * step * 0.9
            jz = (rng() - 0.5) * step * 0.9
            wx = min(ctx.x0 + CS - 0.01, max(ctx.x0, bx + jx))
            wz = min(ctx.z0 + CS - 0.01, max(ctx.z0, bz + jz))
            out.append((wx, wz, prio, rng))
    out.sort(key=lambda c: (c[2], c[0], c[1]))
    return out


def classify(ctx, wx, wz, rng):
    """(kind, scale) or None — consumes rng draws deterministically."""
    if math.hypot(wx - SUNSET_XY[0], wz - SUNSET_XY[1]) <= SUNSET_R:
        return None                      # Sunset Point plaza clearing
    zt = ctx.zone_at(wx, wz)
    if zt == 5:
        return None                      # water
    if ctx.near_building(wx, wz) or ctx.on_road(wx, wz):
        return None
    if zt is None:
        table = RULES[terrain_class(wx, wz, h_at(wx, wz))]
    else:
        table = RULES[ZONE_NAMES[zt]]
    for kind, p, lo, hi in table:
        r = rng()
        if r <= p:
            scale = lo + rng() * (hi - lo)
            return (kind, int(round(scale)))
    return None


# ---------------- palm clusters ----------------

def palm_clusters(ctx):
    """kind-1 palm clusters (3-7) near roads and village courtyards — pure."""
    palms = []   # (wx, wz, scale)

    def try_palm(x, z, rng, n_lo, n_hi, spread, s_lo, s_hi):
        for _ in range(n_lo + int(rng() * (n_hi - n_lo + 1))):
            ox = (rng() - 0.5) * spread
            oz = (rng() - 0.5) * spread
            px, pz = x + ox, z + oz
            if not (ctx.x0 <= px < ctx.x0 + CS and ctx.z0 <= pz < ctx.z0 + CS):
                continue
            if ctx.near_building(px, pz) or ctx.on_road(px, pz):
                continue
            if ctx.zone_at(px, pz) == 5:
                continue
            if math.hypot(px - SUNSET_XY[0], pz - SUNSET_XY[1]) <= SUNSET_R:
                continue
            palms.append((px, pz, int(round(s_lo + rng() * (s_hi - s_lo)))))

    # (a) road frontages
    for pts, w, cl in ctx.roads:
        if cl > 7:
            continue
        acc = 0.0
        for k in range(len(pts) - 1):
            ax, az = pts[k]
            bx, bz = pts[k + 1]
            seg = math.hypot(bx - ax, bz - az)
            if seg < 0.01:
                continue
            n = max(0, int((acc + seg) // PALM_ROAD_STEP) - int(acc // PALM_ROAD_STEP))
            for s in range(n):
                t = ((int(acc // PALM_ROAD_STEP) + 1 + s) * PALM_ROAD_STEP - acc) / seg
                t = min(0.999, max(0.001, t))
                px, pz = ax + (bx - ax) * t, az + (bz - az) * t
                dx, dz = (bx - ax) / seg, (bz - az) / seg
                side = 1.0 if (round(px * 100 + pz * 100) % 2) == 0 else -1.0
                off = (w / 2 + PALM_ROAD_OFFSET) * side
                cx, cz = px - dz * off, pz + dx * off
                if not (ctx.x0 <= cx < ctx.x0 + CS and ctx.z0 <= cz < ctx.z0 + CS):
                    continue
                rng = _ov.mulberry32(round(cx * 100 + cz * 100))
                if rng() > PALM_ROAD_P:
                    continue
                if ctx.zone_at(cx, cz) in (5, 1):
                    continue     # not in water / closed forest
                try_palm(cx, cz, rng, 3, 7, 14.0, 95, 145)
            acc += seg

    # (b) village courtyard cells
    cells = defaultdict(list)
    for poly, bx0, bx1, bz0, bz1 in ctx.bpolys:
        cx = sum(q[0] for q in poly) / len(poly)
        cz = sum(q[1] for q in poly) / len(poly)
        cells[(int(cx // PALM_VILL_CELL), int(cz // PALM_VILL_CELL))].append((cx, cz))
    for (gx, gz), bs in sorted(cells.items()):
        if len(bs) < PALM_VILL_MINB:
            continue
        cx = sum(b[0] for b in bs) / len(bs)
        cz = sum(b[1] for b in bs) / len(bs)
        rng = _ov.mulberry32(round(cx * 100 + cz * 100))
        if rng() > PALM_VILL_P:
            continue
        try_palm(cx, cz, rng, 3, 6, 60.0, 90, 140)
    return palms


# ---------------- merge (the idempotent core) ----------------

def merge_chunk(ctx):
    """existing trees + accepted candidates + palms, capped, min-dist filtered."""
    kept = list(ctx.trees)                       # (wx, wz) world m
    meta = list(ctx.trees)                        # positions only; kinds below
    kinds = [t[3] if len(t) > 3 else 0 for t in ctx.ch.get("tr", [])]
    scales = [t[2] if len(t) > 2 else 100 for t in ctx.ch.get("tr", [])]
    if len(kept) > CAP:
        kept, kinds, scales = kept[:CAP], kinds[:CAP], scales[:CAP]
        meta = kept

    # spatial hash of kept trees for proximity tests
    tgrid = defaultdict(list)
    for idx, (tx, tz) in enumerate(kept):
        tgrid[(int(tx // MIN_DIST), int(tz // MIN_DIST))].append(idx)

    def occupied(x, z):
        gx, gz = int(x // MIN_DIST), int(z // MIN_DIST)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for idx in tgrid.get((gx + dx, gz + dz), ()):
                    tx, tz = kept[idx]
                    if (tx - x) ** 2 + (tz - z) ** 2 < MIN_DIST * MIN_DIST:
                        return True
        return False

    accepted = 0

    def try_add(wx, wz, kind, scale):
        nonlocal accepted, kept, kinds, scales
        if len(kept) >= CAP:
            return False
        if occupied(wx, wz):
            return False
        kept.append((wx, wz))
        kinds.append(kind)
        scales.append(scale)
        tgrid[(int(wx // MIN_DIST), int(wz // MIN_DIST))].append(len(kept) - 1)
        accepted += 1
        return True

    # grid candidates in deterministic priority order
    for wx, wz, _prio, rng in gen_candidates(ctx):
        cls = classify(ctx, wx, wz, rng)
        if cls is None:
            continue
        try_add(wx, wz, cls[0], cls[1])
    # palm clusters — same merge rule (deterministic candidate list)
    for wx, wz, scale in palm_clusters(ctx):
        if math.hypot(wx - SUNSET_XY[0], wz - SUNSET_XY[1]) <= SUNSET_R:
            continue
        try_add(wx, wz, 1, scale)

    # serialize: [x, y, scale, kind] chunk-local cm ints
    tr = []
    for (wx, wz), k, s in zip(kept, kinds, scales):
        tr.append([int(round((wx - ctx.x0) * 100)), int(round((wz - ctx.z0) * 100)),
                   int(s), int(k)])
    return tr, accepted


# ---------------- main ----------------

def main():
    ap = argparse.ArgumentParser(description="a1 tree/vegetation enrichment")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stats", action="store_true", help="current tr state only")
    args = ap.parse_args()

    area = _ov.find_area("a1")
    chunks = sorted(area["chunks"])
    report = {"area": "a1", "dryRun": args.dry_run, "chunks": {}}
    tot_before = tot_after = tot_added = 0
    kind_before = Counter()
    kind_after = Counter()

    for cid in chunks:
        ch = _ov.load_chunk(cid)
        ctx = ChunkCtx(cid, ch)
        n_before = len(ch.get("tr", []))
        for t in ch.get("tr", []):
            kind_before[t[3] if len(t) > 3 else 0] += 1
        tot_before += n_before
        if args.stats:
            continue
        tr, added = merge_chunk(ctx)
        tot_added += added
        tot_after += len(tr)
        for t in tr:
            kind_after[t[3]] += 1
        report["chunks"][cid] = {"before": n_before, "after": len(tr), "added": added}
        if not args.dry_run and len(tr) != n_before:
            ch["tr"] = tr
            _ov.save_chunk(cid, ch)

    if args.stats:
        print(f"a1 tree stats: total={tot_before} kinds={dict(kind_before)}")
        return
    report["totalBefore"] = tot_before
    report["totalAfter"] = tot_after
    report["totalAdded"] = tot_added
    report["kindsBefore"] = dict(kind_before)
    report["kindsAfter"] = dict(kind_after)
    rp = os.path.join(ROOT, "research", "qa", "areas", "a1-forest-report.json")
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    with open(rp, "w") as fh:
        json.dump(report, fh, indent=1)
    print(f"[a1_forest] {'DRY-RUN' if args.dry_run else 'APPLIED'}: "
          f"trees {tot_before} -> {tot_after} (+{tot_added})")
    print(f"  kinds before: {dict(kind_before)}")
    print(f"  kinds after:  {dict(kind_after)}")
    lows = [(cid, v["before"], v["after"]) for cid, v in report["chunks"].items()
            if v["after"] < 100]
    if lows:
        print(f"  chunks still <100 trees: {lows}")
    print(f"  report: {rp}")


if __name__ == "__main__":
    main()
