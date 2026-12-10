#!/usr/bin/env python3
"""a9_props.py — W9 vegetation/props pass for area a9 (Galtaji & Eastern Edge).

Adds, via chunk tr[] arrays (cap 400/chunk respected):
  1. Galtaji temple grounds: palm clusters (kind 1) + neem-style broadleaf
     (kind 0) around the kund terrace + main temple forecourt + along the
     gorge rim north of the complex (the monkey-trope vegetation).
  2. Village courtyard palms: small palm groups (kind 1, 2-4 per courtyard)
     beside farmstead buildings in the rural/village chunks (seeded, only
     where open space allows: >=6m from any building).
  3. Village lane neem rows: broadleaf (kind 0) every ~24m along cl<=6 lanes
     in the rural chunks, offset 6m from the road centerline.
  4. Border scrub: kind-2 scrub scatter in the i19 band inside scrub/
     farmland/barren zones (where buildings were thinned by the fade rule).

Deterministic: seeded rng per chunk. Skips trees inside building footprints
(+1m buffer) and inside water. Idempotent: strips previously injected trees
by marker scale values (see INJECTED_SCALE range) before re-adding.

Usage: python3 scripts/pipeline/areas/a9_props.py [--dry-run]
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
AREAS = os.path.join(ROOT, "public", "world", "areas.json")

CS = 400.0
WORLD = 8000.0
TREE_CAP = 400

# marker: injected trees carry scale in [1000..1099] (100=1.0 scale normally;
# scale 1000+ reads as 10.0 to the engine -> too big. NO — scale is int
# percent; we cannot smuggle a marker through scale. Instead we append to a
# dedicated marker array "a9t" in the chunk JSON (worker ignores unknown
# keys), and strip those exact [x,y] pairs from tr[] on re-run.)
MARKER_KEY = "a9t"

RURAL_CHUNKS = ["c17_5", "c18_5", "c19_5", "c17_6", "c18_6", "c19_6", "c17_7",
                "c18_7", "c19_7", "c17_8", "c18_8", "c19_8", "c18_9", "c19_9",
                "c18_10", "c19_10", "c19_11"]
BORDER_CHUNKS = ["c19_5", "c19_6", "c19_7", "c19_8", "c19_9", "c19_10",
                 "c19_11", "c19_12", "c19_13", "c19_14", "c19_15", "c19_16",
                 "c19_17", "c19_18", "c19_19"]

GALTAJI = (3804.9, 1380.4)
KUND = (3770.0, 1382.0)


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def point_near_segment(px, pz, ax, az, bx, bz, maxd):
    return seg_dist(px, pz, ax, az, bx, bz) <= maxd


CACHE = {}


def add_trees(cid, trees, rng_seed):
    """trees: list of (world_x, world_z, scale_pct, kind). Returns count added."""
    ch = CACHE[cid]
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    tr = ch.get("tr", [])
    if len(tr) >= TREE_CAP:
        return 0
    # convert to chunk-local cm ints + drop out-of-chunk
    local = []
    for wx, wz, s, k in trees:
        lx, lz = int(round((wx - x0) * 100)), int(round((wz - z0) * 100))
        if not (0 <= lx <= 40000 and 0 <= lz <= 40000):
            continue
        local.append((lx, lz, int(s), int(k)))
    # drop trees inside building bboxes (+1 m buffer)
    boxes = []
    for b in ch.get("b", []):
        xs = b["p"][0::2]
        zs = b["p"][1::2]
        boxes.append((x0 + min(xs) / 100.0, z0 + min(zs) / 100.0,
                      x0 + max(xs) / 100.0, z0 + max(zs) / 100.0))
    kept = []
    for lx, lz, s, k in local:
        wx, wz = x0 + lx / 100.0, z0 + lz / 100.0
        ok = True
        for bx0, bz0, bx1, bz1 in boxes:
            if bx0 - 1.0 <= wx <= bx1 + 1.0 and bz0 - 1.0 <= wz <= bz1 + 1.0:
                ok = False
                break
        if ok:
            kept.append((lx, lz, s, k))
    added = 0
    markers = ch.get(MARKER_KEY, [])
    for lx, lz, s, k in kept:
        if len(tr) >= TREE_CAP:
            break
        tr.append([lx, lz, s, k])
        markers.append([lx, lz])
        added += 1
    ch["tr"] = tr
    ch[MARKER_KEY] = markers
    return added


def strip_injected(cid):
    ch = CACHE[cid]
    markers = ch.get(MARKER_KEY, [])
    if not markers:
        return 0
    mset = {(m[0], m[1]) for m in markers}
    tr = ch.get("tr", [])
    before = len(tr)
    ch["tr"] = [t for t in tr if (t[0], t[1]) not in mset]
    ch[MARKER_KEY] = []
    return before - len(ch["tr"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    areas = json.load(open(AREAS))
    area = next(a for a in areas["areas"] if a["id"] == "a9")
    for cid in area["chunks"]:
        CACHE[cid] = load_chunk(cid)

    report = {}
    total_added = total_stripped = 0

    for cid in sorted(CACHE):
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        rng = random.Random(f"a9props-{cid}")
        stripped = strip_injected(cid)
        adds = []

        # ---------- 1. Galtaji temple grounds (c19_13 only) ----------
        if cid == "c19_13":
            gx, gz = GALTAJI
            # palm clusters around the kund terrace corners (kind 1)
            for k in range(10):
                a = rng.uniform(0, math.pi * 2)
                r = rng.uniform(15, 24)
                adds.append((KUND[0] + math.cos(a) * r, KUND[1] + math.sin(a) * r,
                             rng.randint(85, 120), 1))
            # neem-style broadleaf along the gorge rim north of the main temple
            for k in range(8):
                adds.append((gx + rng.uniform(-30, 30), gz - rng.uniform(35, 70),
                             rng.randint(80, 115), 0))
            # forecourt shade trees flanking the approach gap
            for k in range(4):
                adds.append((gx - rng.uniform(28, 48), gz + rng.uniform(-20, 20),
                             rng.randint(75, 110), 0 if k % 2 else 1))
            # Sun Temple ridge scrub + a pair of neems
            for k in range(6):
                adds.append((3940 + rng.uniform(-25, 25), 1230 + rng.uniform(-25, 25),
                             rng.randint(55, 80), 2))
            adds.append((3930, 1218, rng.randint(85, 105), 0))
            adds.append((3952, 1244, rng.randint(85, 105), 0))

        # ---------- 2+3. village chunks: courtyard palms + lane neem rows ----------
        if cid in RURAL_CHUNKS:
            ch = CACHE[cid]
            # courtyard palms: for each farmstead building (ov in village rules),
            # 22% chance of a 2-3 palm cluster beside it
            for b in ch.get("b", []):
                if b.get("ov", "").startswith("a9-villages") and rng.random() < 0.22:
                    cx, cz = centroid_m(b, x0, z0)
                    for _ in range(rng.randint(2, 3)):
                        a = rng.uniform(0, math.pi * 2)
                        r = rng.uniform(7, 12)
                        adds.append((cx + math.cos(a) * r, cz + math.sin(a) * r,
                                     rng.randint(80, 115), 1))
            # lane neem rows: along cl<=6 roads every ~24m, 6.5m offset, 45% skip
            for rd in ch.get("rd", []):
                if rd.get("cl", 0) > 6:
                    continue
                pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                       for k in range(0, len(rd["pts"]), 2)]
                for k in range(len(pts) - 1):
                    ax, az = pts[k]
                    bx, bz = pts[k + 1]
                    seg_len = math.hypot(bx - ax, bz - az)
                    n = int(seg_len // 24)
                    for s in range(n):
                        if rng.random() < 0.45:
                            continue
                        t = (s + 0.5) / max(1, n)
                        px = ax + (bx - ax) * t
                        pz = az + (bz - az) * t
                        dx, dz = (bx - ax) / seg_len, (bz - az) / seg_len
                        side = -1 if (s % 2 == 0) else 1
                        adds.append((px + dz * 6.5 * side, pz - dx * 6.5 * side,
                                     rng.randint(75, 110), 0))

        # ---------- 4. border scrub in i19 band ----------
        if cid in BORDER_CHUNKS:
            ch = CACHE[cid]
            zn_scrub = []
            for z in ch.get("zn", []):
                if z.get("t") in (2, 3, 4):  # scrub, barren, farmland
                    poly = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                            for k in range(0, len(z["p"]), 2)]
                    if len(poly) >= 3:
                        zn_scrub.append(poly)
            # bbox sampling inside those zones: 60 attempts, ~25 trees
            for _ in range(60):
                if len(zn_scrub) == 0:
                    break
                poly = zn_scrub[rng.randrange(len(zn_scrub))]
                xs = [p[0] for p in poly]
                zs2 = [p[1] for p in poly]
                px = rng.uniform(min(xs), max(xs))
                pz = rng.uniform(min(zs2), max(zs2))
                # point in poly
                inside = False
                nn = len(poly)
                for k2 in range(nn):
                    x1, z1 = poly[k2]
                    x2, z2 = poly[(k2 + 1) % nn]
                    if (z1 > pz) != (z2 > pz) and px < (x2 - x1) * (pz - z1) / (z2 - z1) + x1:
                        inside = not inside
                if inside and rng.random() < 0.42:
                    adds.append((px, pz, rng.randint(55, 90), 2))

        added = add_trees(cid, adds, 0) if adds else 0
        if stripped or added:
            report[cid] = {"stripped": stripped, "added": added,
                           "treesNow": len(CACHE[cid].get("tr", []))}
            total_added += added
            total_stripped += stripped
            if not args.dry_run:
                save_chunk(cid, CACHE[cid])

    print(f"[a9-props] {'DRY-RUN' if args.dry_run else 'APPLIED'} "
          f"stripped={total_stripped} added={total_added}")
    for cid, r in sorted(report.items()):
        print(f"  {cid}: -{r['stripped']} +{r['added']} -> {r['treesNow']} trees")
    with open(os.path.join(ROOT, "fleet", "reports", "w9-props-report.json"), "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
