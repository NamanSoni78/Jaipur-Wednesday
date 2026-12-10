#!/usr/bin/env python3
"""a10_sites.py — W10 landmark-site + sparse-chunk inspection.

Finds buildings around each sacred anchor, prints footprint/height data,
and inspects c15_16 (sparse chunk) + big-building inventory.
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

ANCHORS = [
    ("Shri Kali Mata Mandir", 1621.1, 2471.6),
    ("Behlol Khan Masjid", 2286.2, 2023.7),
    ("Gulzar Masjid", 2530.7, 1870.8),
]


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def chunk_of(x, z):
    i = int((x + WORLD / 2) // CS)
    j = int((z + WORLD / 2) // CS)
    return f"c{i}_{j}"


def ring_area_m2(pts):
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def inspect_site(name, ax, az, radius=40):
    cid = chunk_of(ax, az)
    ch = load_chunk(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    print(f"\n=== {name} @ ({ax},{az}) — chunk {cid} (x0={x0}, z0={z0}) ===")
    near = []
    for b in ch.get("b", []):
        if not b.get("p") or len(b["p"]) < 6:
            continue
        n = len(b["p"]) // 2
        cx = x0 + sum(b["p"][0::2]) / n / 100.0
        cz = z0 + sum(b["p"][1::2]) / n / 100.0
        d = math.hypot(cx - ax, cz - az)
        if d <= radius:
            pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
                   for k in range(0, len(b["p"]), 2)]
            near.append((d, cx, cz, b.get("h", 0) / 100.0, b.get("f"),
                         ring_area_m2(pts), b.get("r", 0), b.get("nm"),
                         len(pts), b.get("t"), b.get("g")))
    near.sort()
    for d, cx, cz, hM, f, a, r, nm, npts, t, g in near[:14]:
        print(f"  d={d:5.1f}m ({cx:.0f},{cz:.0f}) h={hM:4.1f}m f={f} A={a:6.0f}m2 "
              f"role={r} pts={npts} t={t} g={g} nm={nm}")
    print(f"  total within {radius}m: {len(near)}")


def inspect_chunk(cid):
    ch = load_chunk(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    print(f"\n=== {cid} DEEP DIVE (x0={x0} z0={z0}) ===")
    big = []
    for b in ch.get("b", []):
        if not b.get("p") or len(b["p"]) < 6:
            continue
        n = len(b["p"]) // 2
        cx = x0 + sum(b["p"][0::2]) / n / 100.0
        cz = z0 + sum(b["p"][1::2]) / n / 100.0
        pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
               for k in range(0, len(b["p"]), 2)]
        big.append((ring_area_m2(pts), cx, cz, b.get("h", 0) / 100.0, b.get("f"), b.get("r", 0)))
    big.sort(reverse=True)
    for a, cx, cz, hM, f, r in big[:8]:
        print(f"  A={a:7.0f}m2 ({cx:.0f},{cz:.0f}) h={hM:4.1f} f={f} role={r}")
    rd_names = [(rd.get("nm"), rd.get("cl"), len(rd["pts"]) // 2) for rd in ch.get("rd", [])]
    print("  roads:", rd_names[:12])


if __name__ == "__main__":
    for nm, x, z in ANCHORS:
        inspect_site(nm, x, z)
    inspect_chunk("c15_16")
    inspect_chunk("c14_19")   # Anandpuri Park chunk
