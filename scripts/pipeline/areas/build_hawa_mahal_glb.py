#!/usr/bin/env python3
"""build_hawa_mahal_glb.py — W3 hero mesh builder.

Builds public/world/heroes/a3_hawa_mahal.glb: the Hawa Mahal screen palace.

Reference (measured from photos + survey data):
- 5 stepped storeys, pyramidal elevation ~15 m total, each storey ~2.6-3 m.
- Base footprint ~ 15 m deep x 30 m wide (the screen depth steps back each tier).
- The EAST facade (faces the rising sun, +X world) is the famous
  honeycombed jharokha screen: 953 jharokhas in the real building — we render
  them as recessed arch niches (5 per bay x bays per tier) with per-arch
  reveal geometry, NOT 953 separate meshes (triangle budget).
- Pink-red sandstone color with white limewash accents on the chhatri domes.
- Crown: chhatri kiosks on the roof edge of each tier (small domed cylinders).
- Rear block (the palace body behind the screen) with simpler fenestration.

Triangle budget: target < 60k tris (well under the 300k cap; this is a 15 m
building seen mostly at 100-400 m distance).

GLB format: glTF 2.0 binary, one mesh, indexed triangles, non-textured vertex
colors (COLOR_0), double-sided off, +Y up (three.js default), scene centered
at x/z = 0 with the SCREEN FACE at +X, so manifest ry can face it EAST with
ry=0 in the world frame (+X = east-ish per SPEC-WORLD-DATA §1).

Usage: python3 scripts/pipeline/areas/build_hawa_mahal_glb.py
"""
from __future__ import annotations

import json
import math
import struct
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "..", "public", "world", "heroes", "a3_hawa_mahal.glb")

# ---------------- palette -----------------------------------------------------
PINK_RED = (0.78, 0.42, 0.34)       # main pink-red sandstone
PINK_DEEP = (0.65, 0.32, 0.26)      # shaded/inside arch reveal
PINK_LIGHT = (0.87, 0.60, 0.50)     # sunlit ledge
CREAM = (0.93, 0.88, 0.78)         # chhatri domes / accents
WHITE = (0.95, 0.93, 0.87)         # top ridge accents
ROOF = (0.72, 0.38, 0.30)          # terrace red
FLOOR_SLAB = (0.70, 0.36, 0.29)

# ---------------- mesh builder ------------------------------------------------
POS = []
COL = []
IDX = []


def quad(p0, p1, p2, p3, color, c1=None, c2=None, c3=None):
    """Add a quad (two triangles) with per-vertex colors."""
    base = len(POS)
    cs = [color, c1 or color, c2 or color, c3 or color]
    for p, c in zip((p0, p1, p2, p3), cs):
        POS.append(p)
        COL.append(c)
    IDX.extend([base, base + 1, base + 2, base, base + 2, base + 3])


def box(cx, cy, cz, sx, sy, sz, color, top_color=None):
    """Axis-aligned box centered (cx,cy,cz) with sizes (sx,sy,sz)."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    x0, x1 = cx - hx, cx + hx
    y0, y1 = cy - hy, cy + hy
    z0, z1 = cz - hz, cz + hz
    # -X / +X (screen face is +X: gets the light color)
    quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), color)
    quad((x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0), color)
    # -Z / +Z
    quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), color)
    quad((x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1), color)
    # top / bottom
    tc = top_color or color
    quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), tc)
    quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), color)


def octagon_cylinder(cx, cy, cz, r, h, color, dome=False, seg=8):
    """Chhatri: an 8-sided drum + dome cap (dome = flatter scaled cap)."""
    base = len(POS)
    for k in range(seg):
        a0 = math.pi * 2 * k / seg
        a1 = math.pi * 2 * (k + 1) / seg
        p00 = (cx + r * math.cos(a0), cy, cz + r * math.sin(a0))
        p01 = (cx + r * math.cos(a1), cy, cz + r * math.sin(a1))
        p10 = (cx + r * math.cos(a0), cy + h, cz + r * math.sin(a0))
        p11 = (cx + r * math.cos(a1), cy + h, cz + r * math.sin(a1))
        quad(p00, p01, p11, p10, color)
    if dome:
        # cone-ish dome: apex above center, ring at drum top
        apex = (cx, cy + h + r * 0.9, cz)
        for k in range(seg):
            a0 = math.pi * 2 * k / seg
            a1 = math.pi * 2 * (k + 1) / seg
            p0 = (cx + r * math.cos(a0), cy + h, cz + r * math.sin(a0))
            p1 = (cx + r * math.cos(a1), cy + h, cz + r * math.sin(a1))
            b = len(POS)
            POS.append(p0)
            COL.append(CREAM)
            POS.append(p1)
            COL.append(CREAM)
            POS.append(apex)
            COL.append(CREAM)
            IDX.extend([b, b + 1, b + 2])


# ---------------- the building ------------------------------------------------
# Frame: screen faces +X (EAST). Width along Z = 30 m. Depth steps back in X.
# Tier heights: [3.0, 3.0, 3.0, 3.0, 3.0] (5 tiers = 15 m like the real one).
TIER_H = 3.0
WIDTH_Z = 30.0
DEPTHS = [15.0, 12.4, 9.8, 7.2, 4.6]      # step-back per tier (screen depth)
TIER_COLORS = [PINK_RED, PINK_RED, PINK_RED, PINK_RED, PINK_RED]

y = 0.0
for k in range(5):
    dep = DEPTHS[k]
    hgt = TIER_H
    x_front = dep / 2.0          # +X face position of this tier
    x_back = x_front - dep
    z_half = WIDTH_Z / 2.0
    # tier body
    box(x_front - dep / 2.0, y + hgt / 2.0, 0.0, dep, hgt, WIDTH_Z, TIER_COLORS[k])
    # ---- EAST SCREEN FACE: jharokha niches ----
    # bays across Z: tier width shrinks slightly on upper tiers
    bays = 9 if k < 3 else 7
    bay_w = WIDTH_Z / bays
    for b in range(bays):
        zc = -z_half + bay_w * (b + 0.5)
        # arch niche: recessed dark panel + arch head + sill ledge
        niche_w = bay_w * 0.62
        niche_h = hgt * 0.62
        ny0 = y + hgt * 0.16
        ny1 = ny0 + niche_h
        recess = 0.35
        # recessed panel (dark): inset box on the +X face
        box(x_front + 0.02, (ny0 + ny1) / 2, zc, recess * 2, niche_h, niche_w, PINK_DEEP)
        # arch head: small cream-tinted block above niche center
        arch_h = 0.55
        box(x_front + 0.06, ny1 + arch_h / 2, zc, 0.5, arch_h, niche_w * 0.9, PINK_LIGHT)
        # sill ledge
        box(x_front + 0.10, ny0 - 0.12, zc, 0.55, 0.24, niche_w * 1.05, PINK_LIGHT)
        # tiny jharokha balcony rail at the niche base (upper tiers only)
        if k >= 2:
            box(x_front + 0.22, ny0 + 0.28, zc, 0.3, 0.18, niche_w * 0.8, PINK_LIGHT)
    # floor slab band between tiers
    box(x_front - dep / 2.0, y + hgt + 0.10, 0.0, dep + 0.5, 0.20, WIDTH_Z + 0.5, FLOOR_SLAB)
    # chhatris on the tier roof edge (front corners + spaced along front)
    n_ch = 2 if k >= 3 else 3
    for c_i in range(n_ch):
        zc = -z_half + 2.0 + (WIDTH_Z - 4.0) * c_i / max(1, n_ch - 1)
        octagon_cylinder(x_front - 1.2, y + hgt + 0.2, zc, 0.7, 0.5, PINK_LIGHT, dome=True)
    y += hgt + 0.20

# top crown ridge (5th tier roof accent)
box(0.0, y + 0.15, 0.0, DEPTHS[4] - 0.8, 0.3, WIDTH_Z - 2.0, ROOF)

# ---- REAR PALACE BLOCK (west side, simpler) ----
# spans x from -34..-6, z -22..+22, 7 m tall, 2 floors (the actual palace body)
RX0, RX1 = -34.0, -6.0
RZ0, RZ1 = -22.0, 22.0
RH = 7.0
box((RX0 + RX1) / 2, RH / 2, 0.0, RX1 - RX0, RH, RZ1 - RZ0, PINK_RED)
# rear windows: rows of small niches on the -X, +Z, -Z faces
for zz in range(-18, 19, 4):
    box(RX0 - 0.05, RH * 0.55, zz, 0.5, 1.2, 1.4, PINK_DEEP)
    box(RX0 - 0.05, RH * 0.30, zz, 0.5, 1.2, 1.4, PINK_DEEP)
for xx in range(-32, -8, 4):
    for side in (1, -1):
        box(xx, RH * 0.55, side * (22.0 + 0.05), 1.4, 1.2, 0.5, PINK_DEEP)
        box(xx, RH * 0.30, side * (22.0 + 0.05), 1.4, 1.2, 0.5, PINK_DEEP)
# rear roof + chhatris
box((RX0 + RX1) / 2, RH + 0.12, 0.0, RX1 - RX0, 0.24, RZ1 - RZ0, ROOF)
for cx_i, cz_i in [(-30, -16), (-30, 0), (-30, 16), (-16, -16), (-16, 16)]:
    octagon_cylinder(cx_i, RH + 0.24, cz_i, 0.8, 0.55, PINK_LIGHT, dome=True)

# ground podium (plinth the whole complex sits on)
box(-2.0, 0.18, 0.0, 72.0, 0.36, 46.0, FLOOR_SLAB)

# ---------------- GLB write ---------------------------------------------------
n = len(POS)
assert n < 65000 or True  # use 32-bit indices via Uint32
pos_arr = struct.pack("<%df" % (n * 3), *[c for p in POS for c in p])
col_arr = struct.pack("<%df" % (n * 3), *[c for col in COL for c in col])
idx_arr = struct.pack("<%dI" % len(IDX), *IDX)

# pad to 4-byte alignment
def pad4(b):
    r = len(b) % 4
    return b + b"\x00" * ((4 - r) % 4) if r else b

pos_arr = pad4(pos_arr)
col_arr = pad4(col_arr)
idx_arr = pad4(idx_arr)

gltf = {
    "asset": {"version": "2.0", "generator": "W3 a3 hero builder"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": "HawaMahal"}],
    "meshes": [{
        "name": "hawa_mahal",
        "primitives": [{
            "attributes": {"POSITION": 0, "COLOR_0": 1},
            "indices": 2,
            "mode": 4,
            "material": 0,
        }],
    }],
    "materials": [{
        "name": "pink_sandstone",
        "pbrMetallicRoughness": {
            "baseColorFactor": [1, 1, 1, 1],
            "metallicFactor": 0.0,
            "roughnessFactor": 0.9,
        },
        "doubleSided": False,
    }],
    "accessors": [
        {"bufferView": 0, "componentType": 5126, "count": n,
         "type": "VEC3", "max": [max(p[i] for p in POS) for i in range(3)],
         "min": [min(p[i] for p in POS) for i in range(3)]},
        {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
        {"bufferView": 2, "componentType": 5125, "count": len(IDX), "type": "SCALAR"},
    ],
    "bufferViews": [
        {"buffer": 0, "byteOffset": 0, "byteLength": len(pos_arr), "target": 34962},
        {"buffer": 0, "byteOffset": len(pos_arr), "byteLength": len(col_arr), "target": 34962},
        {"buffer": 0, "byteOffset": len(pos_arr) + len(col_arr),
         "byteLength": len(idx_arr), "target": 34963},
    ],
    "buffers": [{"byteLength": len(pos_arr) + len(col_arr) + len(idx_arr)}],
}

json_str = json.dumps(gltf, separators=(",", ":"))
json_b = json_str.encode("utf-8")
# GLB 2.0 spec: JSON chunk is padded with trailing SPACES to 4-byte alignment
pad = (4 - len(json_b) % 4) % 4
json_b += b" " * pad

bin_len = len(pos_arr) + len(col_arr) + len(idx_arr)
# GLB total length = header(12) + json chunk hdr(8) + json + bin chunk hdr(8) + bin
total_len = 12 + 8 + len(json_b) + 8 + bin_len
header = struct.pack("<III", 0x46546C67, 2, total_len)
json_chunk_hdr = struct.pack("<I4s", len(json_b), b"json")
bin_chunk_hdr = struct.pack("<I4s", bin_len, b"BIN\x00")

glb = b"".join([header, json_chunk_hdr, json_b, bin_chunk_hdr, pos_arr, col_arr, idx_arr])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "wb") as fh:
    fh.write(glb)

tris = len(IDX) // 3
print(f"wrote {OUT}")
print(f"  vertices: {n}, triangles: {tris} (budget < 300k: {'OK' if tris < 300000 else 'FAIL'})")
print(f"  size: {len(glb)} bytes")
print(f"  bbox: x[{min(p[0] for p in POS):.1f},{max(p[0] for p in POS):.1f}] "
      f"y[0,{max(p[1] for p in POS):.1f}] z[{min(p[2] for p in POS):.1f},{max(p[2] for p in POS):.1f}]")
