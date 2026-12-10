#!/usr/bin/env python3
"""a1_props.py — W1 props pass (work order 1, mission 5).

STREETLIGHTS (sl) — fort approach road only:
  The approach = the >= 200 m class-5 road chain in chunks c9_7..c9_11
  (the ridge road [0,-1123] -> [-127,-800] -> [-266,-400] -> [-145,0] ->
  [-239,400] -> [-400,613], passing 10 m from the fort ring). Lights every
  35 m, alternating sides, lateral offset w/2 + 2.2 m (pipeline recipe),
  deduped against existing lights within 6 m. Cap 120/chunk (spec).
  NOT placed anywhere else in the wilderness (mission constraint).

ROOFTOP TANKS (tk) — village houses, ~40% coverage:
  For every residential building (role 0) without an existing tank inside
  its bbox, seeded p targets 40% per chunk; position = centroid + jitter
  kept inside the footprint bbox (pipeline recipe), value = building top cm.
  Cap 80/chunk (spec §5 — chunks already at cap keep their tanks).

Re-runnable: lights are deduped by position against existing sl; tanks are
deduped by building bbox, so re-runs add nothing. Static inputs only.

Canonical order: 07 rules -> a1_landmarks.py -> a1_forest.py -> this.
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

APPROACH_CHUNKS = ["c9_7", "c9_8", "c9_9", "c9_10", "c9_11"]
APPROACH_MIN_LEN = 200.0
SL_STEP = 35.0
SL_OFFSET = 2.2
SL_CAP = 120
SL_DEDUPE = 6.0

TK_TARGET = 0.40
TK_CAP = 80

FORT = (-245.6, 473.4)


def chunk_origin(cid):
    i, j = (int(v) for v in cid[1:].split("_"))
    return i * CS - WORLD / 2, j * CS - WORLD / 2


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    if l2 == 0:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def streetlights(dry=False):
    added = 0
    for cid in APPROACH_CHUNKS:
        ch = _ov.load_chunk(cid)
        x0, z0 = chunk_origin(cid)
        sl = list(ch.get("sl", []))
        for rd in ch.get("rd", []):
            if rd.get("cl", 0) != 5:
                continue
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            L = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                    for k in range(len(pts) - 1))
            if L < APPROACH_MIN_LEN:
                continue
            w = (rd.get("w", 500)) / 100.0
            acc = 0.0
            n_lights = 0
            for k in range(len(pts) - 1):
                ax, az = pts[k]
                bx, bz = pts[k + 1]
                seg = math.hypot(bx - ax, bz - az)
                if seg < 0.01:
                    continue
                n = max(0, int((acc + seg) // SL_STEP) - int(acc // SL_STEP))
                for s in range(n):
                    t = ((int(acc // SL_STEP) + 1 + s) * SL_STEP - acc) / seg
                    t = min(0.999, max(0.001, t))
                    px, pz = ax + (bx - ax) * t, az + (bz - az) * t
                    idx = int(acc // SL_STEP) + 1 + s
                    side = 1.0 if idx % 2 == 0 else -1.0
                    off = (w / 2 + SL_OFFSET) * side
                    lx = px - (bz - az) / seg * off
                    lz = pz + (bx - ax) / seg * off
                    if not (x0 <= lx < x0 + CS and z0 <= lz < z0 + CS):
                        continue
                    if any(abs(s2[0] - (lx - x0) * 100) + abs(s2[1] - (lz - z0) * 100)
                           < SL_DEDUPE * 100 for s2 in sl):
                        continue
                    if len(sl) >= SL_CAP:
                        break
                    sl.append([int(round((lx - x0) * 100)), int(round((lz - z0) * 100))])
                    n_lights += 1
                acc += seg
            if n_lights:
                print(f"  {cid}: +{n_lights} streetlights (road L={L:.0f} m)")
                added += n_lights
        if not dry and sl != ch.get("sl", []):
            ch["sl"] = sl
            _ov.save_chunk(cid, ch)
    return added


def tanks(dry=False):
    added = 0
    area = _ov.find_area("a1")
    for cid in sorted(area["chunks"]):
        ch = _ov.load_chunk(cid)
        x0, z0 = chunk_origin(cid)
        tk = list(ch.get("tk", []))
        if len(tk) >= TK_CAP:
            continue
        bld = [b for b in ch.get("b", []) if b.get("r", 0) == 0 and not b.get("hx")]
        if not bld:
            continue
        # world-space tank points + building bboxes
        tw = [(x0 + k[0] / 100.0, z0 + k[1] / 100.0) for k in tk]
        boxes = []
        for b in bld:
            p = b.get("p")
            if not p or len(p) < 6:
                continue
            xs = [x0 + p[m] / 100.0 for m in range(0, len(p), 2)]
            zs = [z0 + p[m + 1] / 100.0 for m in range(0, len(p), 2)]
            boxes.append((b, min(xs), max(xs), min(zs), max(zs),
                          sum(xs) / len(xs), sum(zs) / len(zs)))
        target = int(round(TK_TARGET * len(boxes)))
        deficit = target - len(tk)
        if deficit <= 0:
            continue
        n_add = 0
        for b, bx0, bx1, bz0, bz1, cx, cz in boxes:
            if len(tk) >= TK_CAP or n_add >= deficit:
                break
            # building already has a tank inside its bbox?
            if any(bx0 - 1.0 <= tx <= bx1 + 1.0 and bz0 - 1.0 <= tz <= bz1 + 1.0
                   for tx, tz in tw):
                continue
            rng = _ov.mulberry32(round(cx * 100 + cz * 100))
            if rng() > TK_TARGET / (1.0 + 0.25):   # ~0.32 draw, topped to 40% by deficit
                continue
            jx = (rng() - 0.5) * 0.5 * (bx1 - bx0)
            jz = (rng() - 0.5) * 0.5 * (bz1 - bz0)
            kx = min(bx1 - 1.5, max(bx0 + 1.5, cx + jx))
            kz = min(bz1 - 1.5, max(bz0 + 1.5, cz + jz))
            tk.append([int(round((kx - x0) * 100)), int(round((kz - z0) * 100)),
                       int(b.get("h", 400))])
            tw.append((kx, kz))
            n_add += 1
        if n_add:
            print(f"  {cid}: +{n_add} tanks (now {len(tk)}, target {target})")
            added += n_add
            if not dry:
                ch["tk"] = tk
                _ov.save_chunk(cid, ch)
    return added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    if args.stats:
        area = _ov.find_area("a1")
        for cid in sorted(area["chunks"]):
            ch = _ov.load_chunk(cid)
            if ch.get("sl") or ch.get("tk"):
                print(f"  {cid}: sl={len(ch.get('sl', []))} tk={len(ch.get('tk', []))}")
        return
    print("streetlights (fort approach road):")
    nsl = streetlights(args.dry_run)
    print(f"  total added: {nsl}")
    print("rooftop tanks (village houses, 40% target, cap 80/chunk):")
    ntk = tanks(args.dry_run)
    print(f"  total added: {ntk}")


if __name__ == "__main__":
    main()
