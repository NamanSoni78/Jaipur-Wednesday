#!/usr/bin/env python3
"""a2_common.py — shared helpers for the W2 (area a2) pipeline scripts.

Stdlib only (same rule as 07_area_overrides.py). All W2 scripts import this.

Coordinate frames (docs/SPEC-WORLD-DATA.md §1/§4):
  world: X east-ish, Z south-ish, Y up (relative m; min terrain = 0)
  chunk (i, j): X0 = -4000 + 400*i, Z0 = -4000 + 400*j; record coords are
  chunk-local CENTIMETERS (integers 0..40000).

heightAt() replicates public/workers/chunkWorker.js heightAt() EXACTLY
(bilinear over the 1024x1024 uint16 heightmap with (res-1) edge mapping),
so any base/top math in these scripts matches what the worker will build.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import sys
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
HEIGHTMAP = os.path.join(ROOT, "public", "world", "heightmap.bin")
CS = 400.0
WORLD = 8000.0
GRID = 20
HRES = 1024  # heightmap resolution

_H = None  # array('H') lazily loaded


def load_heightmap():
    global _H
    if _H is None:
        with open(HEIGHTMAP, "rb") as fh:
            _H = array("H")
            _H.frombytes(fh.read())
        if sys.byteorder != "little":
            _H.byteswap()  # file is little-endian raw; array is native order
    return _H


def height_at(wx, wz):
    """Worker-identical bilinear height sample (returns METERS, world Y)."""
    H = load_heightmap()
    fx = min(max(((wx + WORLD / 2) / WORLD) * (HRES - 1), 0), HRES - 1.0001)
    fz = min(max(((wz + WORLD / 2) / WORLD) * (HRES - 1), 0), HRES - 1.0001)
    cx = int(fx)
    cz = int(fz)
    tx = fx - cx
    tz = fz - cz
    i = cz * HRES + cx
    a = H[i]
    b = H[i + 1]
    c = H[i + HRES]
    d = H[i + HRES + 1]
    top = a + (b - a) * tx
    bot = c + (d - c) * tx
    return (top + (bot - top) * tz) / 100.0


def chunk_origin(i, j):
    return -WORLD / 2 + CS * i, -WORLD / 2 + CS * j


def chunk_of(cid):
    """'c12_3' -> (12, 3)"""
    k = cid.index("_")
    return int(cid[1:k]), int(cid[k + 1:])


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    """gzip level 9, mtime=0 -> byte-identical re-runs (02_chunks.py rule)."""
    blob = json.dumps(data, separators=(",", ":")).encode("utf-8")
    with open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wb") as fh:
        fh.write(gzip.compress(blob, compresslevel=9, mtime=0))


def area_chunks(area_id):
    areas = json.load(open(AREAS))
    for a in areas["areas"]:
        if a["id"] == area_id:
            return a
    raise SystemExit(f"area {area_id} not found")


def rec_world(b, x0, z0):
    """record footprint -> list of world (x, z) meter tuples"""
    p = b["p"]
    return [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0) for k in range(0, len(p), 2)]


def rec_centroid_m(b, x0, z0):
    pts = rec_world(b, x0, z0)
    n = len(pts)
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


def ring_area_m2(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def point_in_poly(px, pz, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def poly_world(zn, x0, z0):
    p = zn["p"]
    return [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0) for k in range(0, len(p), 2)]


def footprint_base(pts):
    """worker base: min corner terrain - 0.4 sink (meters)."""
    base = min(height_at(x, z) for x, z in pts)
    return base - 0.4


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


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


def hex2rgb(v):
    v = v.strip().lstrip("#")
    return tuple(int(v[k:k + 2], 16) for k in (0, 2, 4))
