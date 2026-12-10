#!/usr/bin/env python3
"""a5_civic.py — W5 Science Centre civic island (mission 4).

Regional Science Centre and Science Park, world (-2030.2, 729.2), chunk c4_11.
Measured: no generic buildings within 25 m of the site (the closest generic
is 30 m out) — the work order's "suppress within 25 m" is a no-op here; the
site is genuinely open ground crossed by pedestrian paths (cl9 at 1-5 m) and
a service road (cl7 at 5-31 m). c4_11 has 0 baseline trees and no baseline
park/urban zone polygons other than the full-chunk urban blanket (t=6).

Builds (all tagged ov=a5-civic, idempotent — every run drops previous
injections by tag/geometry first):
- Main exhibition block: glass_v2 facade, f 3, 11.8 m, named.
- Annexe / workshop block: commercial, f 2, 8.2 m.
- Planetarium drum: round footprint, commercial, f 1, 6.4 m, named.
- Campus park zone (t=0) + urban ring zone (t=6).
- Palm grid (tr kind 1) framing the SW approach plaza.
- Rooftop tank on the annexe (tk = [x, y, topCm], 3 values per spec).

Only touches c4_11 (owned by a5).

Usage: python3 scripts/pipeline/areas/a5_civic.py [--dry-run]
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
CID = "c4_11"
CS = 400.0
WORLD = 8000.0
I, J = 4, 11
X0, Z0 = I * CS - WORLD / 2, J * CS - WORLD / 2

SC = (-2030.2, 729.2)
# campus box (world m) for idempotent geometry filters
CAMPUS = (SC[0] - 75, SC[1] - 75, SC[0] + 85, SC[1] + 85)


def cm(cx, cz):
    return [round((cx - X0) * 100), round((cz - Z0) * 100)]


def rect_poly(cx, cz, w, d):
    pts = [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2),
           (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)]
    out = []
    for x, z in pts:
        out.extend(cm(x, z))
    return out


def ring(cx, cz, r, n):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        out.extend(cm(cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def poly_world(zn_rec):
    return [(X0 + zn_rec["p"][k] / 100.0, Z0 + zn_rec["p"][k + 1] / 100.0)
            for k in range(0, len(zn_rec["p"]), 2)]


def inside_campus(x, z):
    return CAMPUS[0] <= x <= CAMPUS[2] and CAMPUS[1] <= z <= CAMPUS[3]


def main(dry_run):
    path = os.path.join(CHUNKS, f"{CID}.json.gz")
    with gzip.open(path, "rt") as fh:
        ch = json.load(fh)

    # ---- idempotent cleanup ---------------------------------------------------
    bs = [b for b in ch.get("b", []) if b.get("ov") != "a5-civic"]
    n_drop_b = len(ch.get("b", [])) - len(bs)
    # drop civic park zones: small t=0 zones fully inside the campus box
    zn = []
    n_drop_z = 0
    for z in ch.get("zn", []):
        pw = poly_world(z)
        if z.get("t") == 0 and all(inside_campus(x, zz) for x, zz in pw):
            n_drop_z += 1
            continue
        zn.append(z)
    # drop palms inside the campus box (c4_11 baseline has 0 trees, so any
    # palm there is ours)
    tr = [t for t in ch.get("tr", []) if not inside_campus(X0 + t[0] / 100.0, Z0 + t[1] / 100.0)]
    n_drop_t = len(ch.get("tr", [])) - len(tr)
    # drop tanks tagged by annexe position: keep spec-format [x,y,topCm];
    # our tank sits at ann_cx+3, ann_cz+2 with top 820 — geometry filter
    tk = [t for t in ch.get("tk", []) if not (
        abs(t[0] - round((SC[0] - 26 + 3 - X0) * 100)) <= 1 and
        abs(t[1] - round((SC[1] + 14 + 2 - Z0) * 100)) <= 1 and t[2] == 820)]

    # ---- buildings -----------------------------------------------------------
    main_cx, main_cz = SC[0] + 12, SC[1] - 8
    bs.append({
        "p": rect_poly(main_cx, main_cz, 56, 22),
        "h": 1180, "f": 3,
        "c": [176, 184, 192], "rc": [138, 142, 146],
        "r": 3, "t": "glass_v2", "g": "glass_v2", "rt": "gravel_flat",
        "nm": "Regional Science Centre",
        "ov": "a5-civic",
    })
    ann_cx, ann_cz = SC[0] - 26, SC[1] + 14
    bs.append({
        "p": rect_poly(ann_cx, ann_cz, 26, 16),
        "h": 820, "f": 2,
        "c": [200, 196, 188], "rc": [138, 135, 128],
        "r": 3, "t": "commercial", "g": "commercial", "rt": "gravel_flat",
        "ov": "a5-civic",
    })
    pl_cx, pl_cz = SC[0] + 38, SC[1] + 22
    bs.append({
        "p": ring(pl_cx, pl_cz, 11, 12),
        "h": 640, "f": 1,
        "c": [206, 202, 194], "rc": [150, 146, 140],
        "r": 3, "t": "commercial", "rt": "gravel_flat",
        "nm": "Planetarium",
        "ov": "a5-civic",
    })

    # ---- zones ----------------------------------------------------------------
    zn.append({"p": rect_poly(SC[0] + 8, SC[1] + 6, 104, 104), "t": 0})
    zn.append({"p": rect_poly(SC[0] + 8, SC[1] + 6, 150, 150), "t": 6})

    # ---- palm grid (kind 1) ---------------------------------------------------
    for gx in range(5):
        for gz in range(4):
            px = SC[0] - 44 + gx * 22
            pz = SC[1] + 34 - gz * 22
            tr.append([*cm(px, pz), 85 + (gx * 7 + gz * 11) % 30, 1])

    # ---- rooftop tank on the annexe (spec: [x, y, topCm]) ---------------------
    tk.append([*cm(ann_cx + 3, ann_cz + 2), 820])

    ch["b"] = bs
    ch["zn"] = zn
    ch["tr"] = tr
    ch["tk"] = tk

    print(f"{CID}: dropped {n_drop_b} civic b, {n_drop_z} zones, {n_drop_t} trees; "
          f"now b={len(bs)} zn={len(zn)} tr={len(tr)} tk={len(tk)}")
    if not dry_run:
        with gzip.open(path, "wt", compresslevel=6) as fh:
            json.dump(ch, fh, separators=(",", ":"))
        print("written")
    else:
        print("DRY-RUN — no writes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    main(args.dry_run)
