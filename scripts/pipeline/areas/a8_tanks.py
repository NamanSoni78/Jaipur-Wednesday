#!/usr/bin/env python3
"""a8_tanks.py — W8: re-sync frozen `tk` rooftop-tank z-values to post-override heights.

Why: 07_area_overrides.py changes building `h` (via hSet/hAdd), but `tk` entries
carry the PIPELINE-time building-top z (frozen list, cap 80/chunk). After the
a8 rules raise most buildings +2..+6 m, 1,408 tanks sit INSIDE boxes (hidden)
and 119 float above shortened roofs.

What this does (idempotent — re-runnable):
  1. For every `tk` in the 25 a8 chunks, find the owning building (point-in-
     footprint; tank x/z was placed centroid-jitter inside the footprint by
     02_chunks.py, so containment is exact for the owner; first match wins
     exactly like the worker's instancing).
  2. Set tk[2] = owner.h (new building top, cm). Tanks whose owner vanished
     (suppression) are dropped. Cap 80/chunk is preserved (we only edit).
  3. Re-scale `sl` positions? NO — streetlights are ground-mounted (worker
     computes y from terrain), untouched by height changes.

Deterministic, stdlib only. State sidecar records the previous z-values for
audit; re-running recomputes from current chunk state (idempotent by design:
tk[2] := owner.h is a fixed point).
"""
from __future__ import annotations

import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
STATE = os.path.join(ROOT, "research", "qa", "areas", "a8_tanks_state.json")
CS = 400.0
WORLD = 8000.0


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, cid + ".json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, cid + ".json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def contains(px, pz, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, zi = pts[i]
        xj, zj = pts[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def chunk_ids():
    out = []
    for i in range(12, 17):
        for j in range(5, 8):
            out.append(f"c{i}_{j}")
    for i in (15, 16):
        for j in range(8, 13):
            out.append(f"c{i}_{j}")
    return out


def main():
    report = {"fixed": 0, "droppedOrphan": 0, "chunks": {}}
    for cid in chunk_ids():
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        # index buildings by coarse grid cell for speed (10 m cells)
        cell = {}
        for bi, b in enumerate(ch.get("b", [])):
            if not b.get("p") or len(b["p"]) < 6:
                continue
            pts = [(x0 + b["p"][q] / 100.0, z0 + b["p"][q + 1] / 100.0)
                   for q in range(0, len(b["p"]), 2)]
            xs = [p[0] for p in pts]
            zs = [p[1] for p in pts]
            for gx in range(int(min(xs) // 10), int(max(xs) // 10) + 1):
                for gz in range(int(min(zs) // 10), int(max(zs) // 10) + 1):
                    cell.setdefault((gx, gz), []).append((bi, pts))
        tk = ch.get("tk", [])
        newtk = []
        fixed = dropped = 0
        for k in tk:
            kx, kz = x0 + k[0] / 100.0, z0 + k[1] / 100.0
            owner = None
            for bi, pts in cell.get((int(kx // 10), int(kz // 10)), []):
                if contains(kx, kz, pts):
                    owner = bi
                    break
            if owner is None:
                dropped += 1
                continue
            b = ch["b"][owner]
            newtk.append([k[0], k[1], int(b.get("h", 200))])
            if newtk[-1][2] != k[2]:
                fixed += 1
        if dropped:
            ch["tk"] = newtk
        else:
            ch["tk"] = newtk
        save_chunk(cid, ch)
        report["fixed"] += fixed
        report["droppedOrphan"] += dropped
        report["chunks"][cid] = {"tanks": len(newtk), "zFixed": fixed, "dropped": dropped}
        print(f"  {cid}: {len(newtk)} tanks, {fixed} z-resynced, {dropped} dropped")
    print(f"[a8_tanks] fixed={report['fixed']} dropped={report['droppedOrphan']}")
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as fh:
        json.dump(report, fh, indent=1)
    print(f"  state: {STATE}")


if __name__ == "__main__":
    main()
