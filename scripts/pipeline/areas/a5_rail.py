#!/usr/bin/env python3
"""a5_rail.py — W5 railway + yard-edge godowns (mission 3), v2.

Facts measured in the analysis pass:
- The rail corridor is not in road data. The dead-straight unnamed service
  road chain (-2328,815)->(-2000,883) in c4_12 marks it (bearing 11.7 deg).
- The yard band around it is NOT empty: Overture already has long low rows
  (36x36 m godown-scale blocks) roughly parallel to the corridor.

Design:
1) RETUNE existing buildings within 35 m of the corridor line into railway
   godowns: t=industrial_brick, f=1, h 5-6 m, rt=gravel_flat (flat gray
   roofs), rc gray palette. Tag ov=a5-rail-retune (idempotent re-run).
2) INJECT new godown rows only in measured free stretches so nothing
   overlaps existing footprints: rows parallel to the corridor bearing,
   42x14 m footprints, 24 m pitch, tagged ov=a5-rail.

Only touches chunks owned by a5 (c4_11, c4_12, c5_12).

Usage: python3 scripts/pipeline/areas/a5_rail.py [--dry-run]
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
CS = 400.0
WORLD = 8000.0

ANG = math.radians(11.7)
UX, UZ = math.cos(ANG), math.sin(ANG)
NX, NZ = -math.sin(ANG), math.cos(ANG)
CORRIDOR_A = (-2328.0, 815.0)
CORRIDOR_B = (-2000.0, 883.0)
CORRIDOR_DIR = (CORRIDOR_B[0] - CORRIDOR_A[0], CORRIDOR_B[1] - CORRIDOR_A[1])

RETUNE_DIST_M = 35.0
GODOWN_L, GODOWN_W = 42.0, 14.0
INJECTIONS = [
    # (row normal offset m, phase m, along-start, along-end)
    (-18.0, 156.0, 156.0, 180.0),
    (-18.0, 276.0, 276.0, 372.0),
    (94.0, 516.0, 516.0, 540.0),
]

WALL_PALETTE = [(0x9a, 0x94, 0x8c), (0x8a, 0x84, 0x7c), (0x7d, 0x7a, 0x76),
                (0x9d, 0x96, 0x8e), (0x86, 0x80, 0x78)]
ROOF_GRAY = [(0x8a, 0x85, 0x80), (0x7d, 0x7a, 0x76), (0x94, 0x90, 0x8b)]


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


def dist_to_corridor(cx, cz):
    """distance from point to the corridor line (unclamped beyond B — the
    corridor bearing continues east as the yard edge; measured: 43 more
    godown-scale rows sit along the extended line in c5_12)."""
    dx, dz = CORRIDOR_DIR
    l2 = dx * dx + dz * dz
    t = max(0.0, ((cx - CORRIDOR_A[0]) * dx + (cz - CORRIDOR_A[1]) * dz) / l2)
    qx, qz = CORRIDOR_A[0] + t * dx, CORRIDOR_A[1] + t * dz
    return math.hypot(cx - qx, cz - qz)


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


def to_local(cx, cz, cid):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    return [round((cx - x0) * 100), round((cz - z0) * 100)]


def chunk_of(cx, cz):
    return f"c{int((cx + WORLD / 2) // CS)}_{int((cz + WORLD / 2) // CS)}"


def injected_rows():
    out = []
    for off, phase, a0, a1 in INJECTIONS:
        a = a0 + phase * 0.0  # phase folded into a0 by caller data
        a = a0
        while a <= a1:
            cx = CORRIDOR_A[0] + a * UX + off * NX
            cz = CORRIDOR_A[1] + a * UZ + off * NZ
            out.append((cx, cz))
            a += 24.0
    return out


def rect_ring(cx, cz):
    hl, hw = GODOWN_L / 2.0, GODOWN_W / 2.0
    return [
        (cx + hl * UX - hw * NX, cz + hl * UZ - hw * NZ),
        (cx + hl * UX + hw * NX, cz + hl * UZ + hw * NZ),
        (cx - hl * UX + hw * NX, cz - hl * UZ + hw * NZ),
        (cx - hl * UX - hw * NX, cz - hl * UZ - hw * NZ),
    ]


def main(dry_run):
    owned = json.load(open(os.path.join(ROOT, "public", "world", "areas.json")))
    a5 = [a for a in owned["areas"] if a["id"] == "a5"][0]
    owned_set = set(a5["chunks"])

    rows = injected_rows()
    touched = set()
    for cx, cz in rows:
        for x, z in rect_ring(cx, cz):
            touched.add(chunk_of(x, z))
    retune_chunks = {"c4_11", "c4_12", "c5_12"}
    touched |= retune_chunks
    for cid in touched:
        if cid not in owned_set:
            raise SystemExit(f"{cid} not owned by a5 — aborting")

    print(f"retuning corridor-adjacent buildings in {sorted(retune_chunks)}; "
          f"injecting {len(rows)} godowns in {sorted(touched - retune_chunks | {c for c in touched if c in retune_chunks})}")

    for cid in sorted(touched):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        n_retune = 0
        n_inject = 0
        n_drop = 0

        # 1) retune near-corridor existing buildings (any record without
        # hx/up markers — including ones already tagged by my a5-* rules:
        # rail identity overrides shed identity)
        new_bs = []
        for b in bs:
            if b.get("ov") == "a5-rail":
                n_drop += 1
                continue
            if b.get("p") and len(b["p"]) >= 6 and not b.get("hx") and not b.get("up"):
                cx, cz = centroid_m(b, x0, z0)
                if dist_to_corridor(cx, cz) <= RETUNE_DIST_M:
                    seed = round(cx * 100 + cz * 100)
                    rnd = mulberry32(seed)
                    b = dict(b)
                    b["t"] = "industrial_brick"
                    b["f"] = 1
                    b["h"] = round((5.0 + rnd() * 1.0) * 100)
                    b["rt"] = "gravel_flat"
                    roof = ROOF_GRAY[int(rnd() * 3) % 3]
                    b["rc"] = list(roof)
                    wall = WALL_PALETTE[int(rnd() * len(WALL_PALETTE)) % len(WALL_PALETTE)]
                    b["c"] = list(wall)
                    b["r"] = 5
                    b["ov"] = "a5-rail-retune"
                    n_retune += 1
            new_bs.append(b)
        bs = new_bs

        # 2) inject rows for this chunk
        for cx, cz in rows:
            if chunk_of(cx, cz) != cid:
                continue
            seed = round(cx * 100 + cz * 100)
            rnd = mulberry32(seed)
            wall = WALL_PALETTE[int(rnd() * len(WALL_PALETTE)) % len(WALL_PALETTE)]
            roof = ROOF_GRAY[int(rnd() * 3) % 3]
            pts = []
            for x, z in rect_ring(cx, cz):
                pts.extend(to_local(x, z, cid))
            bs.append({
                "p": pts,
                "h": round((5.0 + rnd() * 1.0) * 100),
                "f": 1,
                "c": list(wall),
                "rc": list(roof),
                "r": 5,
                "t": "industrial_brick",
                "rt": "gravel_flat",
                "ov": "a5-rail",
            })
            n_inject += 1
        ch["b"] = bs
        print(f"  {cid}: retuned {n_retune}, injected {n_inject}, dropped {n_drop} old, total {len(bs)}")
        if not dry_run:
            save_chunk(cid, ch)
    if dry_run:
        print("DRY-RUN — no writes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    main(args.dry_run)
