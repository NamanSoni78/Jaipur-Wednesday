#!/usr/bin/env python3
"""a6_tanks.py — W6 rooftop-tank regeneration for area a6.

The worker places tanks at heightAt(x,z) - 0.4 + tk[2]/100, so tk[2] must
equal the building's height in cm. The district rules change thousands of
heights (hSet), which leaves the pipeline's tk entries floating or sunk —
so this script REBUILDS the tk array for every a6 chunk from the FINAL
building data:

  eligible: role in {0,1,2} (residential/shop/commercial), h >= 600 cm,
            footprint >= 25 m2, not a W6-injected structure (ov w6-*)
  chance:   50 % (work order: Bani Park tk 50 %; applied area-wide for
            consistency)
  position: centroid + jitter (+-25 % of bbox, kept >= 1.5 m inside the
            footprint) — pipeline recipe
  cap:      80 / chunk

Deterministic per-building seed (mulberry32, worker-identical formula).
Usage: python3 scripts/pipeline/areas/a6_tanks.py [--dry-run]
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
TK_CAP = 80
CHANCE = 0.5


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

    total = 0
    for cid in sorted(owned):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        tk = []
        for b in ch.get("b", []):
            p = b.get("p") or []
            if len(p) < 6:
                continue
            ov = b.get("ov") or ""
            if ov.startswith("w6-"):
                continue
            if (b.get("r") or 0) not in (0, 1, 2):
                continue
            h = b.get("h") or 0
            if h < 600:
                continue
            pts = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0)
                   for k in range(0, len(p), 2)]
            a2 = 0.0
            for k in range(len(pts)):
                m = (k + 1) % len(pts)
                a2 += pts[k][0] * pts[m][1] - pts[m][0] * pts[k][1]
            if abs(a2) / 2.0 < 25:
                continue
            cx = sum(p2[0] for p2 in pts) / len(pts)
            cz = sum(p2[1] for p2 in pts) / len(pts)
            seed = round(cx * 100 + cz * 100)
            rnd = mulberry32(seed)
            if rnd() > CHANCE:
                continue
            minX = min(p2[0] for p2 in pts); maxX = max(p2[0] for p2 in pts)
            minZ = min(p2[1] for p2 in pts); maxZ = max(p2[1] for p2 in pts)
            jx = (rnd() * 2 - 1) * (maxX - minX) * 0.25
            jz = (rnd() * 2 - 1) * (maxZ - minZ) * 0.25
            tx = min(max(cx + jx, minX + 1.5), maxX - 1.5)
            tz = min(max(cz + jz, minZ + 1.5), maxZ - 1.5)
            if len(tk) >= TK_CAP:
                break
            tk.append([int(round((tx - x0) * 100)), int(round((tz - z0) * 100)), h])
        old = len(ch.get("tk", []))
        ch["tk"] = tk
        total += len(tk)
        if not args.dry_run:
            save_chunk(cid, ch)
    print(f"[a6_tanks] {'DRY-RUN' if args.dry_run else 'APPLIED'}: "
          f"{total} tanks (50% rule, post-rule heights)")


if __name__ == "__main__":
    main()
