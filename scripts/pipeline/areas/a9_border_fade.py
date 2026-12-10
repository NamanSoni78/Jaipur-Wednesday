#!/usr/bin/env python3
"""a9_border_fade.py — W9 eastern border fade (work order §5).

"Last chunks (i19 band): thin the fabric (suppress 20% of smallest
buildings), let scrub/farmland zones take over — the world should fade,
not cliff."

07_area_overrides.py suppress is radius-only (no size/conditional delete),
so this helper performs the seeded 20% deletion of the smallest buildings
(<= 60 m2 footprint) across the i19 band. Protected records are NEVER
deleted: hx/up (heroes/monuments), a9-school-wall / a9-school-gate
(compound pieces), role 4/6 (religious/monument).

Idempotent: deletion decisions are made against the CURRENT chunk state
with a per-chunk seed and recorded in the chunk JSON marker "a9d" (worker
ignores unknown keys). Re-runs recompute from the marker list: a building
is deleted at most once (markers prevent re-deletion cascades: once marked,
the index set is removed from future consideration by matching on
centroid, not index).

Usage: python3 scripts/pipeline/areas/a9_border_fade.py [--dry-run]
"""
from __future__ import annotations

import argparse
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
BORDER_CHUNKS = [f"c19_{j}" for j in range(5, 20)]
MARKER = "a9d"  # centroids (world m, rounded cm) of already-deleted records
MAX_AREA_M2 = 60.0
DELETE_P = 0.20


def ring_area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def centroid_cm(b, x0, z0):
    n = len(b["p"]) // 2
    cx = x0 + sum(b["p"][0::2]) / n / 100.0
    cz = z0 + sum(b["p"][1::2]) / n / 100.0
    return round(cx * 100), round(cz * 100)


def protected(b):
    if b.get("hx") or b.get("up"):
        return True
    if b.get("ov") in ("a9-school-wall", "a9-school-gate", "a9-school"):
        return True
    if b.get("ov", "").startswith("a9-galta"):  # market stalls + temple-town rows
        return True
    if b.get("r") in (4, 6):
        return True
    if b.get("nm"):
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    total_deleted = 0
    report = {}
    for cid in BORDER_CHUNKS:
        path = os.path.join(CHUNKS, f"{cid}.json.gz")
        with gzip.open(path, "rt") as fh:
            ch = json.load(fh)
        i, j = 19, int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        rng = random.Random(f"a9fade-{cid}")
        done = set(tuple(m) for m in ch.get(MARKER, []))
        bs = ch.get("b", [])
        keep = []
        deleted = 0
        for b in bs:
            if protected(b) or len(b.get("p", [])) < 6:
                keep.append(b)
                continue
            area = ring_area_m2(b, x0, z0)
            ccm = centroid_cm(b, x0, z0)
            if area <= MAX_AREA_M2 and ccm not in done:
                # per-CENTROID draw (hash-seeded) so deletion decisions are
                # independent of iteration order / previously deleted rows:
                # re-running never re-rolls the survivors.
                crng = random.Random(f"a9fade-{cid}-{ccm[0]}-{ccm[1]}")
                if crng.random() < DELETE_P:
                    done.add(ccm)
                    deleted += 1
                    continue
            keep.append(b)
        if deleted:
            ch["b"] = keep
            ch[MARKER] = sorted(list(done))
            report[cid] = {"deleted": deleted, "remain": len(keep)}
            total_deleted += deleted
            if not args.dry_run:
                with gzip.open(path, "wt", compresslevel=6) as fh:
                    json.dump(ch, fh, separators=(",", ":"))
    print(f"[a9-border-fade] {'DRY-RUN' if args.dry_run else 'APPLIED'} "
          f"deleted={total_deleted}")
    for cid, r in sorted(report.items()):
        print(f"  {cid}: -{r['deleted']} -> {r['remain']} buildings")
    with open(os.path.join(ROOT, "fleet", "reports", "w9-border-fade-report.json"), "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
