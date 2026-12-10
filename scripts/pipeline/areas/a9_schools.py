#!/usr/bin/env python3
"""a9_schools.py — W9 school-compound upgrades for a9's three schools.

Per work order §4 (eastern sprawl regularization): schools get
t:"commercial" f 2-3 + compound walls + gate plinths (cr:1).

Actions:
  1. Tag the main school building(s) at each landmark: commercial facade,
     f=3, cr=1 (crenellated plinth parapet), civic role, pale cream paint.
  2. Inject a compound WALL ring (height 2.4 m, width ~0.6 m) around each
     school block, ~14 m offset box around the main building, with a gate
     gap on the road-facing side. Walls are injected as normal buildings
     (role 0, h 240, f 1) with weathered_white/plaster tiles, marked
     a9Wall=1 so re-runs strip and re-inject (idempotent), and NEVER
     suppressed by hero rules (they carry mark key).
  3. Gate plinth: a wider pillar pair at the gate gap (h 3.4 m, cr 1).

Idempotent: strips previously injected walls (marker "a9w" index list)
before re-adding. Uses the SAME chunk-local cm format as the pipeline.

Usage: python3 scripts/pipeline/areas/a9_schools.py [--dry-run]
"""
from __future__ import annotations

import argparse
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")

CS = 400.0
WORLD = 8000.0
WALL_MARKER = "a9w"  # list of injected building indices in chunk JSON
WALL_H_CM = 240
GATE_H_CM = 340

SCHOOLS = {
    "Hera English School": {
        "chunk": "c18_13", "main": 37, "extra": [36],
        "center": (3208.4, 1443.6), "ring": 26.0, "gate": "S",  # gate faces south lane
    },
    "Rekha Public Sr. Sec. School": {
        "chunk": "c17_17", "main": 245, "extra": [244],
        "center": (3131.3, 2876.7), "ring": 34.0, "gate": "N",
    },
    "Milieu Field High School": {
        "chunk": "c18_13", "main": 179, "extra": [263],
        "center": (3478.6, 1263.4), "ring": 28.0, "gate": "S",
    },
}

SCHOOL_OPS = {
    "t": "commercial",
    "c": [233, 226, 205],  # pale institutional cream
    "rc": [168, 160, 148],
    "rt": "gravel_flat",
    "f": 3,
    "h": 960,  # chunk record op (cm) — NOT hSet (that is a rules-file op)
    "cr": 1,
    "r": 3,
}


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def wall_ring(center, ring, gate_side, step_m=7.0):
    """Yield wall segments (as footprint rects) around a square ring with a
    gate gap (2 segments wide) on the given side. Each segment = one
    building record with a thin rect footprint."""
    cx, cz = center
    half = ring / 2
    # square ring perimeter positions: 4 corners at +-half
    segs = []
    # south edge (z = cz + half): gate if gate == 'S'
    def edge(x0, x1, z0, z1, has_gate):
        L = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
        n = max(1, int(L // step_m))
        pts = []
        for k in range(n):
            t0 = k / n
            t1 = (k + 1) / n
            mx0 = x0 + (x1 - x0) * t0
            mz0 = z0 + (z1 - z0) * t0
            mx1 = x0 + (x1 - x0) * t1
            mz1 = z0 + (z1 - z0) * t1
            pts.append((mx0, mz0, mx1, mz1))
        if has_gate:
            # drop the middle segment(s) -> gate gap
            mid = n // 2
            pts = pts[:mid] + pts[mid + 1:]
        return pts

    segs += edge(cx - half, cx + half, cz + half, cz + half, gate_side == "S")
    segs += edge(cx - half, cx + half, cz - half, cz - half, gate_side == "N")
    segs += edge(cx - half, cx - half, cz - half, cz + half, gate_side == "W")
    segs += edge(cx + half, cx + half, cz - half, cz + half, gate_side == "E")
    return segs


def rect_footprint(x0, z0, x1, z1, width_m=0.6):
    """Axis-aligned wall footprint (closed ring, no repeated last point),
    chunk-local cm ints, thickened by width perpendicular to its long axis."""
    dx, dz = x1 - x0, z1 - z0
    L = (dx * dx + dz * dz) ** 0.5
    if L < 0.01:
        return None
    # perpendicular
    px, pz = -dz / L * width_m / 2, dx / L * width_m / 2
    pts = [
        (x0 - px, z0 - pz), (x1 - px, z1 - pz),
        (x1 + px, z1 + pz), (x0 + px, z0 + pz),
    ]
    return pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    per_chunk = {}
    for name, sc in SCHOOLS.items():
        cid = sc["chunk"]
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        ox, oz = i * CS - WORLD / 2, j * CS - WORLD / 2

        # ---- strip previously injected wall/gate pieces (idempotent).
        # Match by ov marker, NOT by an index list: two schools can share a
        # chunk and each re-run must only strip wall/gate records.
        slug = name.lower().replace(" ", "-").replace(".", "")
        before = len(ch["b"])
        ch["b"] = [b for b in ch["b"]
                   if not (b.get("ov") in ("a9-school-wall", "a9-school-gate")
                           and b.get("mk") == slug)]
        stripped = before - len(ch["b"])
        # legacy pieces (no mk key) from earlier versions belong to this
        # school only if no other school shares the chunk; strip them too
        # when their centroid sits inside this school's ring
        keep = []
        cx_c, cz_c = sc["center"]
        half = sc["ring"] / 2 + 6
        for b in ch["b"]:
            if b.get("ov") in ("a9-school-wall", "a9-school-gate") and "mk" not in b:
                n = len(b["p"]) // 2
                bx = ox + sum(b["p"][0::2]) / n / 100.0
                bz = oz + sum(b["p"][1::2]) / n / 100.0
                if abs(bx - cx_c) <= half and abs(bz - cz_c) <= half:
                    stripped += 1
                    continue
            keep.append(b)
        ch["b"] = keep
        ch.pop(WALL_MARKER, None)  # legacy index marker from earlier versions

        # ---- 1. tag main + extra school blocks ----
        ops = dict(SCHOOL_OPS)
        ops["nm"] = name
        for bi in [sc["main"]] + sc["extra"]:
            if bi is not None and 0 <= bi < len(ch["b"]):
                ch["b"][bi].update(ops)
                # strip any stale hSet key from earlier runs
                ch["b"][bi].pop("hSet", None)
                ch["b"][bi]["ov"] = "a9-school"

        # ---- 2. compound wall ring ----
        added = 0
        for (x0, z0, x1, z1) in wall_ring(sc["center"], sc["ring"], sc["gate"]):
            fp = rect_footprint(x0, z0, x1, z1)
            if fp is None:
                continue
            loc = []
            for (px, pz) in fp:
                lx = int(round((px - ox) * 100))
                lz = int(round((pz - oz) * 100))
                loc.extend([lx, lz])
            ch["b"].append({
                "p": loc, "h": WALL_H_CM, "f": 1,
                "c": [222, 214, 196], "rc": [190, 182, 166],
                "r": 0, "rf": 0, "t": "weathered_white",
                "nm": None, "ov": "a9-school-wall", "mk": slug,
            })
            added += 1
        # ---- 3. gate plinths at the gap center ----
        gx, gz = sc["center"]
        half = sc["ring"] / 2
        if sc["gate"] == "S":
            gate_pos = [(gx - 1.6, gz + half), (gx + 1.6, gz + half)]
        elif sc["gate"] == "N":
            gate_pos = [(gx - 1.6, gz - half), (gx + 1.6, gz - half)]
        elif sc["gate"] == "W":
            gate_pos = [(gx - half, gz - 1.6), (gx - half, gz + 1.6)]
        else:
            gate_pos = [(gx + half, gz - 1.6), (gx + half, gz + 1.6)]
        for (px, pz) in gate_pos:
            fp = rect_footprint(px - 1.1, pz - 1.1, px + 1.1, pz + 1.1, 2.2)
            loc = []
            for (qx, qz) in fp:
                loc.extend([int(round((qx - ox) * 100)), int(round((qz - oz) * 100))])
            ch["b"].append({
                "p": loc, "h": GATE_H_CM, "f": 1,
                "c": [214, 150, 120], "rc": [184, 131, 106],
                "r": 3, "rf": 0, "t": "red_sandstone", "cr": 1,
                "nm": None, "ov": "a9-school-gate", "mk": slug,
            })
            added += 1

        # wall/gate pieces are identified by their ov markers (strip on next
        # run); no index bookkeeping needed.
        per_chunk[cid] = per_chunk.get(cid, 0) + added
        if not args.dry_run:
            save_chunk(cid, ch)
        print(f"[a9-schools] {name}: tagged main+{len(sc['extra'])} extra, "
              f"stripped {stripped}, wall/gate pieces {added} "
              f"({'DRY' if args.dry_run else 'APPLIED'})")

    out = os.path.join(ROOT, "fleet", "reports", "w9-schools-report.json")
    with open(out, "w") as fh:
        json.dump(per_chunk, fh, indent=1)
    print(f"report: {out}")


if __name__ == "__main__":
    main()
