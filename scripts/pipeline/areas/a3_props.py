#!/usr/bin/env python3
"""a3_props.py — W3 helper: a3-only chunk prop/record patches that the rule
engine cannot express (records to ADD, not existing records to modify).

Runs ONLY on the 24 a3 chunks (ownership from public/world/areas.json).

1. TANKS: top up rooftop `tk` arrays to ~50% of eligible buildings
   (h >= 600 cm, non-monument) — deterministic seed, cap 80/chunk.
2. CITY PALACE PERIMETER WALL: crenellated wall records (cr:1, h 400 cm)
   around the City Palace block boundary (rect from the up-record extents),
   marked hx so suppression protects them.
3. FLAG MASTS at Tripolia Gate: two thin hM 12 towers, t weathered_white
   (work order §6: "thin hM 12 towers").
4. COURTYARD ZONE: zn urban polygon inside the palace wall (ground read).
5. CITY PALACE COURTYARD WALL GATE record (the Tripolia arch itself).

Idempotent: strips its OWN previous records first (marker key `w3p: 1`),
never touches hx/up from 06_heroes.py or the rules' ov records.

Usage: python3 scripts/pipeline/areas/a3_props.py [--stats]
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
CS = 400.0
WORLD = 8000.0

# City Palace complex rect (from measured up-record extents: Chandra Mahal
# (941.6,1278.3) to the Mubarak Mahal (1002.4,1398.6) + wall record
# (1009.6,1390.1) — the palace occupies the block x[930..1070] z[1260..1420]).
PALACE_RECT = (930.0, 1260.0, 1070.0, 1420.0)
TRIPOLIA_XY = (988.0, 1608.9)

MARK = "w3p"  # our record marker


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


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def cid_bounds(cid):
    i = int(cid[1:cid.index("_")])
    j = int(cid[cid.index("_") + 1:])
    return i, j, i * CS - WORLD / 2, j * CS - WORLD / 2


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def rect_records(x0, z0, x1, z1, h_cm, f, t, tag, cr=0, ch=0, r=6):
    """Wall records as thin rectangles along a rect perimeter (world meters)."""
    out = []
    THICK = 1.6
    spans = [
        ("S", (x0, z0), (x1, z0)),
        ("E", (x1, z0), (x1, z1)),
        ("N", (x1, z1), (x0, z1)),
        ("W", (x0, z1), (x0, z0)),
    ]
    for name, a, b in spans:
        ax, az = a
        bx, bz = b
        dx, dz = bx - ax, bz - az
        L = math.hypot(dx, dz)
        if L < 2:
            continue
        ux, uz = dx / L, dz / L
        # split into <= 24 m segments so each is a clean record
        nseg = max(1, int(L // 24))
        for k in range(nseg):
            sx = ax + ux * (L * k / nseg)
            sz = az + uz * (L * k / nseg)
            ex = ax + ux * (L * (k + 1) / nseg)
            ez = az + uz * (L * (k + 1) / nseg)
            # rectangle with thickness perpendicular
            nx, nz = -uz, ux
            hx, hz = nx * THICK / 2, nz * THICK / 2
            ring = [
                (sx - hx, sz - hz), (ex - hx, ez - hz),
                (ex + hx, ez + hz), (sx + hx, sz + hz),
            ]
            out.append({
                "p": [],
                "_ring": ring,
                "h": h_cm, "f": f, "r": r, "t": t, "cr": cr, "ch": ch,
                "hx": 1, MARK: tag,
            })
    return out


def world_to_local_ring(ring, x0, z0):
    return [v for pt in ring for v in (int(round((pt[0] - x0) * 100)), int(round((pt[1] - z0) * 100)))]


def main(stats_only=False):
    areas = json.load(open(AREAS))
    a3 = next(a for a in areas["areas"] if a["id"] == "a3")
    owned = a3["chunks"]

    report = {"chunks": 0, "tanksAdded": 0, "wallsAdded": 0, "mastsAdded": 0, "zonesAdded": 0}

    for cid in sorted(owned):
        i, j, x0, z0 = cid_bounds(cid)
        ch = load_chunk(cid)
        bs = ch.get("b", [])
        dirty = False

        # ---- 0. strip OUR previous records (idempotent) ----
        keep = [b for b in bs if not b.get(MARK)]
        if len(keep) != len(bs):
            bs = keep
            ch["b"] = bs
            dirty = True
        # strip our previous zone records (marked via w3z key)
        zn = [z for z in ch.get("zn", []) if not z.get("w3z")]
        if len(zn) != len(ch.get("zn", [])):
            ch["zn"] = zn
            dirty = True

        # ---- 1. TANKS top-up (~50% of eligible, cap 80) ----
        tk = ch.get("tk", [])
        CAP = 80
        existing_tk = set((t[0], t[1]) for t in tk)
        candidates = []
        for b in bs:
            if b.get("hx") or b.get("up") or b.get(MARK):
                continue
            hM = b.get("h", 200) / 100.0
            if hM < 6.0:
                continue
            cx, cz = centroid_m(b, x0, z0)
            seed = round(cx * 100 + cz * 100)
            rnd = mulberry32(seed)
            if rnd() < 0.5:
                # position: centroid + jitter kept 1.5 m inside bbox
                xs = [x0 + p / 100 for p in b["p"][0::2]]
                zs = [z0 + p / 100 for p in b["p"][1::2]]
                bx = (min(xs) + max(xs)) / 2
                bz = (min(zs) + max(zs)) / 2
                lx = int(round((bx - x0) * 100))
                lz = int(round((bz - z0) * 100))
                if (lx, lz) in existing_tk:
                    continue
                candidates.append((lx, lz, b.get("h", 600)))
        for c in candidates:
            if len(tk) >= CAP:
                break
            tk.append([c[0], c[1], c[2]])
            existing_tk.add((c[0], c[1]))
            report["tanksAdded"] += 1
        if tk:
            ch["tk"] = tk
            dirty = True

        # ---- 2. City Palace perimeter wall (only c12_13 owns the rect) ----
        if cid == "c12_13":
            px0, pz0, px1, pz1 = PALACE_RECT
            walls = rect_records(px0, pz0, px1, pz1, 400, 1, "red_sandstone",
                                 "palace-wall", cr=1, ch=0)
            for w in walls:
                ring = w.pop("_ring")
                w.pop("p", None)
                w["p"] = world_to_local_ring(ring, x0, z0)
                bs.append(w)
                report["wallsAdded"] += 1
            # courtyard zone (urban) inside the wall
            zpoly = [
                (px0 + 3, pz0 + 3), (px1 - 3, pz0 + 3),
                (px1 - 3, pz1 - 3), (px0 + 3, pz1 - 3),
            ]
            ch.setdefault("zn", []).append({
                "p": world_to_local_ring(zpoly, x0, z0),
                "t": 6, "w3z": 1,
            })
            report["zonesAdded"] += 1
            dirty = True

        # ---- 3. Flag masts at Tripolia Gate (c12_14 owns it) ----
        if cid == "c12_14":
            tx, tz = TRIPOLIA_XY
            for k, (mx, mz) in enumerate([(tx - 6, tz - 6), (tx + 6, tz + 6)]):
                THICK = 0.5
                ring = [
                    (mx - THICK, mz - THICK), (mx + THICK, mz - THICK),
                    (mx + THICK, mz + THICK), (mx - THICK, mz + THICK),
                ]
                bs.append({
                    "p": world_to_local_ring(ring, x0, z0),
                    "h": 1200, "f": 4, "r": 6, "t": "weathered_white",
                    "ch": 1, "hx": 1, MARK: "flag-mast",
                })
                report["mastsAdded"] += 1
            dirty = True

        if dirty and not stats_only:
            save_chunk(cid, ch)
            report["chunks"] += 1

    print(f"[a3_props] {'STATS' if stats_only else 'APPLIED'} — {json.dumps(report)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    main(args.stats)
