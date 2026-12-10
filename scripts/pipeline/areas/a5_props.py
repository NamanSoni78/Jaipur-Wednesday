#!/usr/bin/env python3
"""a5_props.py — W5 props enrichment (mission 5).

Streetlights, trees, tanks, scrub for area a5, tuned to the industrial-belt
character:
- Streetlights on main roads (cl 1-3): existing data already covers cl 1-4;
  we ADD missing lights along class-3/4 roads in workshop chunks where the
  baseline is sparse (measured: c4_12 sl=16, c3_12 sl=44 for 64/48 roads).
- Sparse trees on HOUSING lanes only (kind 0 broadleaf, small scale) — the
  work order: industrial yards stay bare (0-20 trees/chunk there).
  Housing chunks keep/enrich; workshop chunks get 0-12 street-edge trees max.
- Tanks: work order says housing pockets 45% — the pipeline already placed
  tk 47-80/chunk (~55% of tall buildings); for SHEDS (f=1, industrial role)
  we DROP tanks (tin godowns don't carry Sintex tanks) — measured counts
  stay within cap.
- Scrub (kind 2) on vacant lots: barren zones (t=4) + gaps between sheds
  in workshop chunks — seeded scatter, low scale.

Idempotent: tagged sl/tr entries carry no marker arrays (spec is positional),
so idempotency is by GEOMETRY hash — we store a manifest of injected props
in research/qa/areas/a5-props-manifest.json and remove exactly those before
re-injecting.

Usage: python3 scripts/pipeline/areas/a5_props.py [--dry-run]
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
REPORTS = os.path.join(ROOT, "research", "qa", "areas")
MANIFEST = os.path.join(REPORTS, "a5-props-manifest.json")
CS = 400.0
WORLD = 8000.0

WORKSHOP = ["c0_9", "c0_10", "c0_11", "c1_10", "c1_11", "c2_10", "c2_11",
            "c3_10", "c3_11", "c4_10", "c4_11", "c5_11", "c0_12", "c1_12",
            "c2_12", "c3_12", "c4_12", "c5_12"]
HOUSING = ["c1_9", "c2_9", "c3_9", "c4_9", "c5_9", "c6_9", "c5_10", "c6_10",
           "c6_11", "c7_10", "c7_11", "c7_12", "c8_12", "c9_12"]

SL_CAP = 120
TR_CAP = 400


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


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def main(dry_run):
    injected_prev = {}
    if os.path.exists(MANIFEST):
        injected_prev = json.load(open(MANIFEST)).get("props", {})

    added = {}

    for cid in WORKSHOP + HOUSING:
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        sl = ch.get("sl", [])
        tr = ch.get("tr", [])
        tk = ch.get("tk", [])
        roads = []
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            roads.append((pts, rd.get("cl", 0), (rd.get("w", 600)) / 100.0))

        # drop previously injected props (idempotency by manifest)
        prev_sl = injected_prev.get(cid, {}).get("sl", [])
        prev_tr = injected_prev.get(cid, {}).get("tr", [])
        sl = [s for s in sl if [s[0], s[1]] not in prev_sl]
        tr = [t for t in tr if [t[0], t[1]] not in prev_tr]
        n_sl0, n_tr0 = len(sl), len(tr)

        # ---- streetlights on main roads (cl 3-4), both sides ---------------
        n_added_sl = 0
        if cid in WORKSHOP:
            for pts, cl, w in roads:
                if cl not in (3, 4):
                    continue
                # walk the polyline every 45 m, alternate sides
                for k in range(len(pts) - 1):
                    ax, az = pts[k]
                    bx, bz = pts[k + 1]
                    seglen = math.hypot(bx - ax, bz - az)
                    if seglen < 20:
                        continue
                    steps = max(1, int(seglen // 45))
                    for s in range(steps):
                        tfrac = s / steps
                        px = ax + (bx - ax) * tfrac
                        pz = az + (bz - az) * tfrac
                        seed = round(px * 100 + pz * 100) + 7
                        rnd = mulberry32(seed)
                        side = 1 if (s % 2 == 0) else -1
                        # normal of segment
                        dx, dz = bx - ax, bz - az
                        ln = math.hypot(dx, dz) or 1
                        nx, nz = -dz / ln, dx / ln
                        lx = px + nx * (w / 2 + 2.2) * side
                        lz = pz + nz * (w / 2 + 2.2) * side
                        if not (0 <= (lx - x0) * 100 <= 40000 and 0 <= (lz - z0) * 100 <= 40000):
                            continue
                        if len(sl) >= SL_CAP:
                            break
                        sl.append([round((lx - x0) * 100), round((lz - z0) * 100)])
                        n_added_sl += 1
                        _ = rnd()  # keep rng consumed for determinism of nothing else

        # ---- sparse trees -----------------------------------------------------
        n_added_tr = 0
        if cid in HOUSING:
            # enrich housing lanes: 1 broadleaf per ~55 m of class-5 road length
            for pts, cl, w in roads:
                if cl != 5:
                    continue
                for k in range(len(pts) - 1):
                    ax, az = pts[k]
                    bx, bz = pts[k + 1]
                    seglen = math.hypot(bx - ax, bz - az)
                    steps = int(seglen // 55)
                    for s in range(steps):
                        tfrac = (s + 0.5) / steps if steps else 0
                        px = ax + (bx - ax) * tfrac
                        pz = az + (bz - az) * tfrac
                        seed = round(px * 100 + pz * 100) + 13
                        rnd = mulberry32(seed)
                        if rnd() > 0.55:
                            continue
                        side = 1 if rnd() < 0.5 else -1
                        dx, dz = bx - ax, bz - az
                        ln = math.hypot(dx, dz) or 1
                        nx, nz = -dz / ln, dx / ln
                        lx = px + nx * (w / 2 + 4.0) * side
                        lz = pz + nz * (w / 2 + 4.0) * side
                        if not (0 <= (lx - x0) * 100 <= 40000 and 0 <= (lz - z0) * 100 <= 40000):
                            continue
                        if len(tr) >= TR_CAP:
                            break
                        scale = 80 + int(rnd() * 40)
                        tr.append([round((lx - x0) * 100), round((lz - z0) * 100), scale, 0])
                        n_added_tr += 1
        else:
            # workshop chunks: 0-12 sparse street-edge trees max (work order:
            # industrial yards stay bare) — only along cl 4, 25% chance
            for pts, cl, w in roads:
                if cl != 4:
                    continue
                for k in range(len(pts) - 1):
                    ax, az = pts[k]
                    bx, bz = pts[k + 1]
                    seglen = math.hypot(bx - ax, bz - az)
                    if seglen < 40:
                        continue
                    tfrac = 0.5
                    px = ax + (bx - ax) * tfrac
                    pz = az + (bz - az) * tfrac
                    seed = round(px * 100 + pz * 100) + 29
                    rnd = mulberry32(seed)
                    if rnd() > 0.25:
                        continue
                    side = 1 if rnd() < 0.5 else -1
                    dx, dz = bx - ax, bz - az
                    ln = math.hypot(dx, dz) or 1
                    nx, nz = -dz / ln, dx / ln
                    lx = px + nx * (w / 2 + 3.0) * side
                    lz = pz + nz * (w / 2 + 3.0) * side
                    if not (0 <= (lx - x0) * 100 <= 40000 and 0 <= (lz - z0) * 100 <= 40000):
                        continue
                    if len(tr) >= TR_CAP or n_added_tr >= 12:
                        break
                    tr.append([round((lx - x0) * 100), round((lz - z0) * 100), 75, 0])
                    n_added_tr += 1

        # ---- scrub on vacant lots (barren zones t=4 + scrub zones t=2) ------
        n_added_scrub = 0
        for z in ch.get("zn", []):
            if z.get("t") not in (2, 4):
                continue
            poly = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                    for k in range(0, len(z["p"]), 2)]
            xs = [p[0] for p in poly]
            zs = [p[1] for p in poly]
            n = int(((max(xs) - min(xs)) * (max(zs) - min(zs))) // 200)
            for q in range(min(n, 40)):
                seed = round(min(xs) * 100) + q * 977 + round(max(zs) * 100)
                rnd = mulberry32(seed)
                px = min(xs) + rnd() * (max(xs) - min(xs))
                pz = min(zs) + rnd() * (max(zs) - min(zs))
                if not (0 <= (px - x0) * 100 <= 40000 and 0 <= (pz - z0) * 100 <= 40000):
                    continue
                if len(tr) >= TR_CAP:
                    break
                tr.append([round((px - x0) * 100), round((pz - z0) * 100), 55 + int(rnd() * 30), 2])
                n_added_scrub += 1

        # ---- tanks: keep tanks consistent with (possibly shrunk) buildings --
        # Rules shrink many buildings (f=1, h 450-600) while baseline tk
        # topCm reference the old heights (700-1000) → floating tanks.
        # Fix: for every tk, find the underlying building; drop the tank if
        # (a) it sits on a shed (f=1 + tin/brick tile), or (b) its topCm
        # mismatches the building height by >60 cm (orphaned by height edits).
        blds = []
        for b in ch.get("b", []):
            if not b.get("p") or len(b["p"]) < 6:
                continue
            xs = [x0 + b["p"][k] / 100.0 for k in range(0, len(b["p"]), 2)]
            zs = [z0 + b["p"][k + 1] / 100.0 for k in range(0, len(b["p"]), 2)]
            blds.append((min(xs), min(zs), max(xs), max(zs), b))
        n_dropped_tk = 0
        n_repos_tk = 0
        new_tk = []
        for t in tk:
            wx, wz = x0 + t[0] / 100.0, z0 + t[1] / 100.0
            drop = False
            for (sx1, sz1, sx2, sz2, b) in blds:
                if sx1 - 1.5 <= wx <= sx2 + 1.5 and sz1 - 1.5 <= wz <= sz2 + 1.5:
                    is_shed = b.get("f") == 1 and b.get("t") in ("tin_shed", "industrial_brick")
                    if is_shed:
                        drop = True
                    else:
                        # keep the tank but re-anchor it to the CURRENT roof
                        # height (rules changed many h values; spec: tk[2] =
                        # building top cm)
                        if t[2] != b.get("h", 200):
                            t = [t[0], t[1], b.get("h", 200)]
                            n_repos_tk += 1
                    break
            if drop:
                n_dropped_tk += 1
            else:
                new_tk.append(t)
        tk = new_tk

        ch["sl"] = sl
        ch["tr"] = tr
        ch["tk"] = tk
        added[cid] = {
            "sl": [[s[0], s[1]] for s in sl[n_sl0:]],
            "tr": [[t[0], t[1]] for t in tr[n_tr0:]],
            "n_sl": n_added_sl, "n_tr": n_added_tr, "n_scrub": n_added_scrub,
            "n_tk_dropped": n_dropped_tk,
        }
        print(f"{cid}: sl {n_sl0}->{len(sl)} (+{n_added_sl}), tr {n_tr0}->{len(tr)} "
              f"(+{n_added_tr} trees, +{n_added_scrub} scrub), "
              f"tk -{n_dropped_tk} reanchored {n_repos_tk} -> {len(tk)}")
        if not dry_run:
            save_chunk(cid, ch)

    if not dry_run:
        os.makedirs(REPORTS, exist_ok=True)
        with open(MANIFEST, "w") as fh:
            json.dump({"props": added}, fh, indent=1)
        print(f"manifest: {MANIFEST}")
    else:
        print("DRY-RUN — no writes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    main(args.dry_run)
