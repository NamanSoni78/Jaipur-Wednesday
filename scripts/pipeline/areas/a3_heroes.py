#!/usr/bin/env python3
"""a3_heroes.py — W3 helper: hero-record surgery for the GLB handoff.

The V0.11 procedural Hawa Mahal (6 hx records in c13_13: 5 stepped tiers +
rear palace block) is REPLACED by a hand-authored GLB
(public/world/heroes/a3_hawa_mahal.glb via public/world/heroes/a3.json).

SHARED_RULES §3 says hx records must never be DELETED by suppression — this
script is the documented exception path the work order grants W3: it strips
ONLY the V0.11 Hawa Mahal hx records in c13_13 (centroid within 45 m of
(1359.6, 1476.9)) so the GLB doesn't fight the box blockout. All other hx/up
records in all chunks are untouched.

Also suppresses generic buildings in the Jantar Mantar GLB site that the
rules' suppress already removed (idempotent no-op there).

Idempotent: safe to re-run (the records are gone after the first run).
Run AFTER 07_area_overrides.py (suppress already cleared the site).

Usage: python3 scripts/pipeline/areas/a3_heroes.py [--stats]
"""
from __future__ import annotations

import argparse
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")

HAWA_XY = (1359.6, 1476.9)
HAWA_RADIUS = 45.0  # the V0.11 blockout spans z 1453..1501, x 1332..1370


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def main(stats_only=False):
    cid = "c13_13"  # x0=1200 z0=1200 (owned by a3)
    i, j = 13, 13
    x0, z0 = i * 400 - 8000 / 2, j * 400 - 8000 / 2
    path = os.path.join(CHUNKS, f"{cid}.json.gz")
    with gzip.open(path, "rt") as fh:
        ch = json.load(fh)

    bs = ch.get("b", [])
    removed = []
    keep = []
    for b in bs:
        if not b.get("hx"):
            keep.append(b)
            continue
        cx, cz = centroid_m(b, x0, z0)
        if (cx - HAWA_XY[0]) ** 2 + (cz - HAWA_XY[1]) ** 2 <= HAWA_RADIUS ** 2:
            removed.append((round(cx, 1), round(cz, 1), b.get("h")))
        else:
            keep.append(b)

    print(f"[a3_heroes] c13_13: {len(bs)} records, {len(removed)} V0.11 Hawa hx records "
          f"{'FOUND (strip)' if removed else 'already gone'}")
    for r in removed:
        print(f"    stripped hx @({r[0]},{r[1]}) h={r[2]}cm")
    remaining_hx = sum(1 for b in keep if b.get("hx"))
    print(f"    remaining hx records in c13_13: {remaining_hx} (expected 0)")
    if removed and not stats_only:
        ch["b"] = keep
        with gzip.open(path, "wt", compresslevel=6) as fh:
            json.dump(ch, fh, separators=(",", ":"))
        print("    chunk saved")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    main(args.stats)
