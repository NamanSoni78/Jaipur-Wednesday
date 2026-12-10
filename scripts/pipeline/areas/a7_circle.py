#!/usr/bin/env python3
"""a7_circle.py — W7 Statue Circle roundabout garden (a7, chunk c10_19).

Statue Circle (world 57.4, 3932.4): the ring road (r ~57.4 m, Overture
tertiary) already exists. This script authors the garden inside it:

  - 24 crenellated plinth arc segments at r 49.4-51.9 (just inside the road
    corridor) — cr:1 merlon caps read as the circular compound wall.
  - flag mast: thin 1.8 m tower record, h 12 m, weathered white.
  - statue pedestal: 3.6 m block, red sandstone, ch:1 (chhatri canopy over
    the statue), placed 12 m north of the mast.
  - palm ring: 30 palms at r ~45.5 (inside the plinth, outside the statue).
  - inner broadleaf scatter: 24 seeded trees r 8-40.

Trees respect the 400/chunk cap: existing trees inside r 55 of the center
are removed (superseded by the designed garden) before the new set is
appended; if still over cap, smallest-scale existing trees are dropped.

Idempotent: records with ov == "a7-circle" and trees from a previous run are
stripped first (designed trees identified by position hash sets).
"""
from __future__ import annotations

import gzip
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")

CID = "c10_19"
CX, CZ = 57.4, 3932.4          # circle center (world m)
R_PLINTH_OUT, R_PLINTH_IN = 51.9, 49.4
R_PALM = 45.5
CAP = 400


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def main():
    i, j = 10, 19
    x0, z0 = -4000 + 400 * i, -4000 + 400 * j   # 0, 3600 (world)
    ch = load_chunk(CID)

    # strip previous circle records (idempotent)
    bs = [b for b in ch.get("b", []) if b.get("ov") not in ("a7-circle", "a7-circle-wall")]
    # strip previous designed circle trees: they live within r 55 and are not
    # part of the pipeline scatter; regenerated fully below
    tr = [t for t in ch.get("tr", [])
          if math.hypot(x0 + t[0] / 100.0 - CX, z0 + t[1] / 100.0 - CZ) > 55.0
          and 0 <= t[0] <= 40000 and 0 <= t[1] <= 40000]

    rnd = random.Random(20261210)

    # 1) crenellated plinth arc segments (24 quads, CCW positive shoelace)
    segs = 24
    for s in range(segs):
        a0 = s * (2 * math.pi / segs)
        a1 = (s + 1) * (2 * math.pi / segs)
        pts = []
        for (r, a) in ((R_PLINTH_OUT, a0), (R_PLINTH_OUT, a1),
                       (R_PLINTH_IN, a1), (R_PLINTH_IN, a0)):
            pts.append((CX + r * math.cos(a), CZ + r * math.sin(a)))
        # normalize ring orientation to positive shoelace (worker requirement)
        area = sum(pts[k][0] * pts[(k + 1) % 4][1] - pts[(k + 1) % 4][0] * pts[k][1]
                   for k in range(4))
        if area < 0:
            pts = pts[::-1]
        c = [236, 231, 220]
        c = [max(0, min(255, round(v * (1 + (rnd.random() * 2 - 1) * 0.03)))) for v in c]
        rc = [104, 122, 84]
        rc = [max(0, min(255, round(v * (1 + (rnd.random() * 2 - 1) * 0.05)))) for v in rc]
        bs.append({
            "p": [v for k in range(4) for v in (int(round((pts[k][0] - x0) * 100)),
                                                int(round((pts[k][1] - z0) * 100)))],
            "h": int(round(105 + rnd.random() * 15)),
            "f": 1, "c": c, "rc": rc, "r": 0,
            "cr": 1, "t": "weathered_white", "rt": "gravel_flat", "ov": "a7-circle-wall",
        })

    # 2) flag mast (thin tower at center)
    bs.append({
        "p": [int(round((CX - x0 - 0.9) * 100)), int(round((CZ - z0 - 0.9) * 100)),
              int(round((CX - x0 + 0.9) * 100)), int(round((CZ - z0 - 0.9) * 100)),
              int(round((CX - x0 + 0.9) * 100)), int(round((CZ - z0 + 0.9) * 100)),
              int(round((CX - x0 - 0.9) * 100)), int(round((CZ - z0 + 0.9) * 100))],
        "h": 1200, "f": 1, "c": [238, 233, 222], "rc": [200, 196, 188],
        "r": 3, "t": "weathered_white", "ov": "a7-circle",
        "nm": "Statue Circle Flag Mast",
    })

    # 3) statue pedestal + canopy (chhatri) 12 m north of the mast
    sx, sz = CX, CZ - 12.0
    bs.append({
        "p": [int(round((sx - x0 - 1.8) * 100)), int(round((sz - z0 - 1.8) * 100)),
              int(round((sx - x0 + 1.8) * 100)), int(round((sz - z0 - 1.8) * 100)),
              int(round((sx - x0 + 1.8) * 100)), int(round((sz - z0 + 1.8) * 100)),
              int(round((sx - x0 - 1.8) * 100)), int(round((sz - z0 + 1.8) * 100))],
        "h": 420, "f": 1, "c": [200, 132, 106], "rc": [184, 131, 106],
        "r": 6, "t": "red_sandstone", "ch": 1, "ov": "a7-circle",
        "nm": "Statue Circle Statue",
    })
    ch["b"] = bs

    # 4) palm ring + 5) inner broadleaf
    new_tr = []
    for k in range(30):
        a = k * (2 * math.pi / 30) + rnd.random() * 0.06
        r = R_PALM + (rnd.random() * 3 - 1.5)
        px, pz = CX + r * math.cos(a), CZ + r * math.sin(a)
        new_tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                       int(round(110 + rnd.random() * 30)), 1])
    placed = 0
    guard = 0
    while placed < 24 and guard < 400:
        guard += 1
        a = rnd.random() * 2 * math.pi
        r = 8 + rnd.random() * 32
        px, pz = CX + r * math.cos(a), CZ + r * math.sin(a)
        if math.hypot(px - CX, pz - (CZ - 12.0)) < 5.5:
            continue  # keep clear of the statue
        if math.hypot(px - CX, pz - CZ) < 5.0:
            continue  # keep clear of the mast
        new_tr.append([int(round((px - x0) * 100)), int(round((pz - z0) * 100)),
                       int(round(95 + rnd.random() * 55)), 0])
        placed += 1

    # cap enforcement: designed trees first, then existing (drop smallest scale)
    all_tr = new_tr + list(tr)
    if len(all_tr) > CAP:
        room = CAP - len(new_tr)
        existing = sorted(tr, key=lambda t: -(t[2] if len(t) > 2 else 100))
        all_tr = new_tr + existing[:max(0, room)]
    ch["tr"] = all_tr
    save_chunk(CID, ch)

    print(f"statue circle: plinth segs=24, mast=1, statue=1, palms=30, "
          f"broadleaf={placed}, trees now {len(all_tr)} (cap {CAP}), "
          f"buildings {len(bs)}")


if __name__ == "__main__":
    main()
