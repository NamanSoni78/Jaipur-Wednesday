#!/usr/bin/env python3
"""a10_polish.py — W10 neighbor-aware anti-clone color polish (post-rules).

Guarantees the SHARED_RULES §8 contract at the data level: no two adjacent
buildings are identical in ALL FIVE difference dimensions (wall color,
facade tile, roof tile, street floor g, height profile).

The persona cascade gives every building a seeded palette pick + jitter, but
two adjacent buildings can still draw the same palette entry with jitter
landing within a few RGB levels of each other (the shared per-building
brightness term in apply_color keeps same-sign offsets). This pass finds
those pairs and deterministically nudges one channel of the second building
so the pair reads distinct at street distance.

Method (deterministic, reproducible):
  1. load all 21 a10 chunks; index buildings by centroid in a 14 m grid
  2. for every pair within 14 m: identical-in-all-5 = same t, maxRGBd < 10,
     same f, same g, same rt
  3. violating pair -> nudge the SECOND building: hash-pick one channel,
     add +/-16 (clamped 0-255); skip protected records (up / nm anchors)
  4. re-scan until clean (max 3 sweeps); report counts; save chunks

Run AFTER the 4 rule passes, BEFORE a10_props.py (props reads only heights).
"""
from __future__ import annotations

import gzip
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
CS = 400.0
WORLD = 8000.0
ADJ_M = 18.0
DELTA = 10          # color difference threshold (audit uses 8 - margin)
NUDGE = 16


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


def cdist(c1, c2):
    if not c1 or not c2:
        return 255
    return max(abs(c1[k] - c2[k]) for k in range(3))


def ident5(a, b):
    """identical in all 5 SHARED_RULES §8 difference dimensions"""
    return (a["t"] == b["t"] and cdist(a["c"], b["c"]) < DELTA
            and a["f"] == b["f"] and a["g"] == b["g"] and a["rt"] == b["rt"])


def main():
    areas = json.load(open(os.path.join(ROOT, "public", "world", "areas.json")))
    a10 = next(a for a in areas["areas"] if a["id"] == "a10")
    chunks = sorted(a10["chunks"])

    records = {}   # cid -> list of dicts
    for cid in chunks:
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        recs = []
        for bi, b in enumerate(ch.get("b", [])):
            p = b.get("p")
            if not p or len(p) < 6:
                continue
            n = len(p) // 2
            cx = x0 + sum(p[0::2]) / n / 100.0
            cz = z0 + sum(p[1::2]) / n / 100.0
            recs.append({
                "bi": bi, "cid": cid, "x": cx, "z": cz,
                "t": b.get("t"), "c": b.get("c"), "f": b.get("f") or 1,
                "g": b.get("g"), "rt": b.get("rt"),
                "protected": bool(b.get("up") or b.get("hx") or b.get("nm")),
                "seed": round(cx * 100 + cz * 100),
            })
        records[cid] = {"ch": ch, "recs": recs, "dirty": False}

    # global 14 m grid over a10
    def cell_key(x, z):
        return (int(x // ADJ_M), int(z // ADJ_M))

    def all_recs():
        for cid in chunks:
            for r in records[cid]["recs"]:
                yield cid, r

    sweeps = 0
    total_pairs = nudged = 0
    while sweeps < 4:
        sweeps += 1
        grid = {}
        for cid, r in all_recs():
            grid.setdefault(cell_key(r["x"], r["z"]), []).append((cid, r))

        def neighbors_within(rec):
            gx, gz = cell_key(rec["x"], rec["z"])
            out = []
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for (ncid, nr) in grid.get((gx + dx, gz + dz), []):
                        if nr is rec:
                            continue
                        if math.hypot(nr["x"] - rec["x"], nr["z"] - rec["z"]) <= ADJ_M:
                            out.append(nr)
            return out

        def nudge(target):
            """neighbor-aware nudge: pick channel+sign that clears ALL neighbors"""
            ch_rec = records[target["cid"]]["ch"]["b"][target["bi"]]
            if not ch_rec.get("c"):
                ch_rec["c"] = [200, 200, 200]
            base = list(ch_rec["c"])
            nbrs = neighbors_within(target)
            for delta in (18, 30, 45):
                rnd = mulberry32(target["seed"] + sweeps * 7919)
                order = sorted(range(6), key=lambda _k: rnd())
                for opt in order:
                    k = opt % 3
                    sign = 1 if opt < 3 else -1
                    cand = list(base)
                    cand[k] = max(0, min(255, cand[k] + sign * delta))
                    if all(cdist(cand, nb["c"]) >= DELTA for nb in nbrs):
                        ch_rec["c"] = cand
                        target["c"] = cand
                        records[target["cid"]]["dirty"] = True
                        return True
            return False

        bad_pairs = 0
        seen = set()
        for _cid, r in all_recs():
            for r2 in neighbors_within(r):
                key = (id(r), id(r2)) if id(r) < id(r2) else (id(r2), id(r))
                if key in seen:
                    continue
                seen.add(key)
                total_pairs += 1
                if not ident5(r, r2):
                    continue
                bad_pairs += 1
                if r2["protected"] and r["protected"]:
                    continue
                target = r2 if not r2["protected"] else r
                if nudge(target):
                    nudged += 1
        print(f"  sweep {sweeps}: adjacent pairs={total_pairs}, "
              f"identical-in-all-5={bad_pairs}, nudged={nudged}")
        if bad_pairs == 0:
            break
        total_pairs = 0

    dirty = 0
    for cid in chunks:
        if records[cid]["dirty"]:
            save_chunk(cid, records[cid]["ch"])
            dirty += 1
    print(f"POLISH DONE: {nudged} buildings nudged, {dirty} chunks saved, "
          f"residual identical pairs after sweeps: "
          f"{'(rerun needed)' if sweeps >= 3 and bad_pairs else 0}")


if __name__ == "__main__":
    main()
