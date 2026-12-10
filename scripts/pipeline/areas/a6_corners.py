#!/usr/bin/env python3
"""a6_corners.py — W6 corner towers on the Ajmer Rd / Station Rd commercial
strips. Runs AFTER 07_area_overrides.py (needs post-rule floor counts).

A building gets a corner tower (f+1, +1 bay of height) when it is a
commercial-frontage building sitting within 20 m of TWO DIFFERENT named
arterial roads (a junction plot). Idempotent via the w6tower mark.

Usage: python3 scripts/pipeline/areas/a6_corners.py [--dry-run]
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

RECTS = [(-2050, 2650, 0, 3200),      # Ajmer Rd / MI Rd / Station Rd wedge
         (-2000, 1800, -400, 2650)]   # Station Rd spine
CORNER_DIST = 20.0
COMM_OVS = ("comm-front-", "comm-spine-", "civil-edge-shop")


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def in_rects(cx, cz):
    return any(r[0] <= cx <= r[2] and r[1] <= cz <= r[3] for r in RECTS)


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

    towers = 0
    for cid in sorted(owned):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        # named arterial polylines grouped by name
        by_name = {}
        for rd in ch.get("rd", []):
            nm = rd.get("nm") or ""
            if not nm or rd.get("cl", 0) > 4:
                continue
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            by_name.setdefault(nm, []).extend(
                (pts[k], pts[k + 1]) for k in range(len(pts) - 1))
        if len(by_name) < 2:
            continue
        dirty = False
        for b in ch.get("b", []):
            if b.get("w6tower") or not b.get("p") or len(b["p"]) < 6:
                continue
            ov = b.get("ov") or ""
            if not ov.startswith(COMM_OVS):
                continue
            n = len(b["p"]) // 2
            cx = x0 + sum(b["p"][0::2]) / n / 100.0
            cz = z0 + sum(b["p"][1::2]) / n / 100.0
            if not in_rects(cx, cz):
                continue
            near_names = set()
            for nm, segs in by_name.items():
                for (a1, a2) in segs:
                    if seg_dist(cx, cz, a1[0], a1[1], a2[0], a2[1]) <= CORNER_DIST:
                        near_names.add(nm)
                        break
            if len(near_names) < 2:
                continue
            f = b.get("f") or 2
            b["f"] = f + 1
            b["h"] = (f + 1) * 320 + 50
            b["w6tower"] = 1
            towers += 1
            dirty = True
        if dirty and not args.dry_run:
            save_chunk(cid, ch)
    print(f"[a6_corners] {'DRY-RUN' if args.dry_run else 'APPLIED'}: "
          f"{towers} corner towers")


if __name__ == "__main__":
    main()
