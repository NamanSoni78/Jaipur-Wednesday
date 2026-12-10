#!/usr/bin/env python3
"""a1_landmarks.py — W1 ridge WATCHTOWERS + Sunset Point viewing plaza
(work order 1, missions 4).

WATCHTOWERS (~10):
  * Crest-line walk from the Nahargarh fort ring heading WEST with momentum
    (max-elevation greedy walk over heightmap.bin, 100 m steps, no
    backtracking), unioned with strict DEM local maxima (100 m window) in
    the corridor west of the fort.
  * Sites are greedy-selected by elevation with >= 280 m spacing, capped at
    10, and skipped if they overlap any existing building footprint (bbox
    test) — never on roads/walls.
  * Each tower = one building record: 4x4 m box rotated to face the crest
    walk direction, h 650-800 cm (hM 6-8), f 2, role 6, t red_sandstone,
    cr 1 (crenellated parapet), nm "Ridge Watchtower", marker wt=1.

SUNSET POINT PLAZA:
  * Clear `tr` and `sl` clutter within 25 m of (-485.7, 675.0).
  * Low plinth wall ring, 12 m diameter: 12 segments (30 deg each) at
    radius 6 m, ~3.1 m chord x 1.2 m deep, h 120 cm (hM 1.2), f 1, role 6,
    t red_sandstone, cr 1, nm "Sunset Point Plinth", marker sp=1.

Re-runnable: scripts skip work whose marker records (wt / sp) already exist;
the tr/sl clearing is a no-op on re-run. Building footprints it creates are
static, so a1_forest.py (which runs AFTER this) stays deterministic.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(PIPE, "..", ".."))
sys.path.insert(0, PIPE)
from importlib import import_module
_ov = import_module("07_area_overrides")

CS = 400.0
WORLD = 8000.0

FORT = (-245.6, 473.4)
SUNSET = (-485.7, 675.0)
SUNSET_R = 25.0
NTOWERS = 10
TOWER_SPACING = 280.0
TOWER_SIZE = 4.0        # footprint 4x4 m
CORRIDOR = {"x0": -2400.0, "x1": -200.0, "z0": -1700.0, "z1": 900.0}
PLAZA_R = 6.0           # 12 m diameter
PLAZA_SEGS = 12
PLAZA_WIDTH = 1.2

_HM = None


def _hm():
    global _HM
    if _HM is None:
        import array as _a
        buf = _a.array("H")
        with open(os.path.join(ROOT, "public", "world", "heightmap.bin"), "rb") as fh:
            buf.fromfile(fh, 1024 * 1024)
        _HM = buf
    return _HM


def h_at(x, z):
    hm = _hm()
    c = min(1023, max(0, int((x + WORLD / 2) / WORLD * 1024)))
    r = min(1023, max(0, int((z + WORLD / 2) / WORLD * 1024)))
    return hm[r * 1024 + c] / 100.0


def chunk_of(x, z):
    i = int((x + WORLD / 2) // CS)
    j = int((z + WORLD / 2) // CS)
    return f"c{i}_{j}"


# ---------------- crest walk ----------------

def crest_walk(start, heading, max_steps=60):
    """max-elevation greedy walk with direction momentum (100 m grid)."""
    path = [start]
    px, pz = start
    dx, dz = heading
    for _ in range(max_steps):
        best = None
        for k in range(16):
            a = math.atan2(dz, dx) + (k - 7.5) * (math.pi / 12)   # +-90 deg cone
            cx, cz = px + 100 * math.cos(a), pz + 100 * math.sin(a)
            if not (CORRIDOR["x0"] <= cx <= CORRIDOR["x1"] and CORRIDOR["z0"] <= cz <= CORRIDOR["z1"]):
                continue
            score = h_at(cx, cz) + 30.0 * (math.cos(a) * dx + math.sin(a) * dz)
            if best is None or score > best[0]:
                best = (score, cx, cz)
        if best is None:
            break
        _, nx, nz = best
        if math.hypot(nx - FORT[0], nz - FORT[1]) > 3000:
            break
        dx, dz = (nx - px) / 100.0, (nz - pz) / 100.0     # renormalized below
        n = math.hypot(dx, dz)
        dx, dz = dx / n, dz / n
        px, pz = nx, nz
        path.append((px, pz))
    return path


def dem_maxima():
    """strict local maxima (100 m window) in the corridor, elev > 125 m."""
    peaks = []
    for gx in range(int(CORRIDOR["x0"] // 100) + 1, int(CORRIDOR["x1"] // 100)):
        for gz in range(int(CORRIDOR["z0"] // 100) + 1, int(CORRIDOR["z1"] // 100)):
            wx, wz = gx * 100 + 50, gz * 100 + 50
            h = h_at(wx, wz)
            if h < 125:
                continue
            best = True
            for dx in (-2, -1, 0, 1, 2):
                for dz in (-2, -1, 0, 1, 2):
                    if dx or dz:
                        if h_at(wx + dx * 100, wz + dz * 100) >= h:
                            best = False
            if best:
                peaks.append((wx, wz, h))
    return peaks


# ---------------- building overlap test ----------------

def load_footprints(area_chunks):
    """world-space bboxes of every building in the area (for tower siting).

    Own marker records (wt / sp) are excluded so tower selection is a pure
    function of the PRE-EXISTING world — re-runs pick the same 10 sites."""
    boxes = []
    for cid in area_chunks:
        ch = _ov.load_chunk(cid)
        i, j = (int(v) for v in cid[1:].split("_"))
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for b in ch.get("b", []):
            if b.get("wt") or b.get("sp"):
                continue
            p = b.get("p")
            if not p or len(p) < 6:
                continue
            xs = [x0 + p[k] / 100.0 for k in range(0, len(p), 2)]
            zs = [z0 + p[k + 1] / 100.0 for k in range(0, len(p), 2)]
            boxes.append((min(xs), max(xs), min(zs), max(zs)))
    return boxes


def overlaps(boxes, x, z, pad=2.0):
    for bx0, bx1, bz0, bz1 in boxes:
        if bx0 - pad <= x <= bx1 + pad and bz0 - pad <= z <= bz1 + pad:
            return True
    return False


# ---------------- record emission ----------------

def box_record(cx, cz, ang, w, d, ops):
    """rectangle footprint rotated to `ang`, emitted as chunk-local cm ints."""
    cid = chunk_of(cx, cz)
    i, j = (int(v) for v in cid[1:].split("_"))
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    ca, sa = math.cos(ang), math.sin(ang)
    flat = []
    for ux, uz in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        px, pz = cx + ux * ca - uz * sa, cz + ux * sa + uz * ca
        flat.extend([int(round((px - x0) * 100)), int(round((pz - z0) * 100))])
    rec = {"p": flat}
    rec.update(ops)
    return cid, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    area = _ov.find_area("a1")
    chunks = sorted(area["chunks"])
    boxes = load_footprints(chunks)

    # ---- watchtowers ----
    path = crest_walk((FORT[0] - 100, FORT[1] - 50), (-0.85, -0.52))   # head WNW
    peaks = dem_maxima()
    cands = [(x, z, h_at(x, z)) for (x, z) in path[2:]] + peaks
    cands = [c for c in cands if CORRIDOR["x0"] <= c[0] <= CORRIDOR["x1"]]
    cands.sort(key=lambda c: -c[2])
    towers = []
    for wx, wz, h in cands:
        if len(towers) >= NTOWERS:
            break
        if h < 125:
            continue
        if all(math.hypot(wx - tx, wz - tz) >= TOWER_SPACING for tx, tz, _th, _a in towers):
            if overlaps(boxes, wx, wz, pad=TOWER_SIZE):
                continue
            # walk direction at this point for the box orientation
            ang = math.atan2(wz - FORT[1], wx - FORT[0])
            towers.append((wx, wz, h, ang))
    print(f"watchtower sites: {len(towers)}")
    for t in towers:
        print(f"  ({t[0]:.0f},{t[1]:.0f}) elev {t[2]:.1f} m")

    # ---- sunset plaza ----
    plaza = []
    for k in range(PLAZA_SEGS):
        ang = 2 * math.pi * k / PLAZA_SEGS
        mx, mz = SUNSET[0] + PLAZA_R * math.cos(ang), SUNSET[1] + PLAZA_R * math.sin(ang)
        tang = ang + math.pi / 2
        cid, rec = box_record(mx, mz, tang, 3.1, PLAZA_WIDTH, {
            "h": 120, "f": 1, "r": 6, "t": "red_sandstone", "cr": 1,
            "c": [186, 132, 102], "rc": [184, 131, 106],
            "nm": "Sunset Point Plinth", "sp": 1})
        plaza.append((cid, rec))

    if args.dry_run:
        print(f"plaza segments: {len(plaza)} (chunk {plaza[0][0]})")
        return

    # ---- write towers (skip if wt marker already present) ----
    bychunk = {}
    for wx, wz, h, ang in towers:
        cid, rec = box_record(wx, wz, ang, TOWER_SIZE, TOWER_SIZE, {
            "h": int(650 + (round(wx * 100 + wz * 100) % 150)),  # 650-800, seeded
            "f": 2, "r": 6, "t": "red_sandstone", "cr": 1,
            "c": [186, 132, 102], "rc": [184, 131, 106],
            "nm": "Ridge Watchtower", "wt": 1})
        bychunk.setdefault(cid, []).append(rec)

    n_added = 0
    for cid, recs in sorted(bychunk.items()):
        ch = _ov.load_chunk(cid)
        existing_wt = sum(1 for b in ch.get("b", []) if b.get("wt"))
        if existing_wt:
            print(f"  {cid}: {existing_wt} watchtowers already present — skip")
            continue
        ch.setdefault("b", []).extend(recs)
        _ov.save_chunk(cid, ch)
        n_added += len(recs)
        print(f"  {cid}: +{len(recs)} watchtowers")
    print(f"watchtowers added: {n_added}")

    # ---- sunset plaza + clearing ----
    cid = chunk_of(*SUNSET)
    ch = _ov.load_chunk(cid)
    i, j = (int(v) for v in cid[1:].split("_"))
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    existing_sp = sum(1 for b in ch.get("b", []) if b.get("sp"))
    if not existing_sp:
        ch.setdefault("b", []).extend(rec for _c, rec in plaza)
        print(f"  {cid}: +{len(plaza)} plaza segments")
    else:
        print(f"  {cid}: {existing_sp} plaza segments already present — skip")
    # clear tr / sl within SUNSET_R
    tr0 = len(ch.get("tr", []))
    ch["tr"] = [t for t in ch.get("tr", [])
                if math.hypot(x0 + t[0] / 100.0 - SUNSET[0], z0 + t[1] / 100.0 - SUNSET[1]) > SUNSET_R]
    sl0 = len(ch.get("sl", []))
    ch["sl"] = [s for s in ch.get("sl", [])
                if math.hypot(x0 + s[0] / 100.0 - SUNSET[0], z0 + s[1] / 100.0 - SUNSET[1]) > SUNSET_R]
    print(f"  {cid}: cleared {tr0 - len(ch['tr'])} trees, {sl0 - len(ch['sl'])} lights within {SUNSET_R} m")
    _ov.save_chunk(cid, ch)


if __name__ == "__main__":
    main()
