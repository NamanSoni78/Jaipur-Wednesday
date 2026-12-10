#!/usr/bin/env python3
"""build_jantar_glbs.py — W3: Jantar Mantar masonry instruments (3 GLBs).

Samrat Yantra: the giant equatorial sundial — a long masonry ramp (gnomon)
rising at the polar angle, flanked by two quadrant walls. Real one is 73 ft
(22 m); rendered at 12 m ramp so it reads at street level without swallowing
the park. Cream-washed masonry.

Jai Prakash: two hemispherical bowls (we render one) with a wire crosshair
and graduated marble surface; 4 m radius, sunk ring.

Misra Yantra: composite of 5 instruments — rendered as 3 graduated semicircle
walls (marble-faced).

All: non-textured vertex colors, < 15k tris each, centered at origin,
+Y up. Positions set in a3.json (site 1114.7,1477.2 area, suppress radius
45 m already cleared the generics).

Usage: python3 scripts/pipeline/areas/build_jantar_glbs.py
"""
from __future__ import annotations

import json
import math
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
HEROES = os.path.abspath(os.path.join(HERE, "..", "..", "..", "public", "world", "heroes"))

CREAM = (0.92, 0.87, 0.76)
CREAM_DEEP = (0.80, 0.74, 0.62)
RED = (0.75, 0.32, 0.22)  # Jaipur red sandstone accents
GREY = (0.55, 0.53, 0.48)


class Mesh:
    def __init__(self):
        self.pos = []
        self.col = []
        self.idx = []

    def quad(self, p0, p1, p2, p3, color):
        b = len(self.pos)
        for p in (p0, p1, p2, p3):
            self.pos.append(p)
            self.col.append(color)
        self.idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])

    def box(self, cx, cy, cz, sx, sy, sz, color):
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        x0, x1, y0, y1, z0, z1 = cx - hx, cx + hx, cy - hy, cy + hy, cz - hz, cz + hz
        c = color
        self.quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), c)
        self.quad((x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0), c)
        self.quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), c)
        self.quad((x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1), c)
        self.quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), c)
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), c)

    def ring_wall(self, cx, cy, cz, r, h, color, seg=24, a0=0.0, a1=2 * math.pi):
        """Circular arc wall segment band (vertical quad strip)."""
        n = max(4, int(seg * (a1 - a0) / (2 * math.pi)))
        prev = None
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            p = (cx + r * math.cos(a), cy, cz + r * math.sin(a))
            if prev is not None:
                self.quad((prev[0], cy, prev[1]), (p[0], cy, p[1]),
                         (p[0], cy + h, p[1]), (prev[0], cy + h, prev[1]), color)
            prev = (p[0], p[1])


def write_glb(mesh, path, name):
    n = len(mesh.pos)
    pos_arr = struct.pack("<%df" % (n * 3), *[c for p in mesh.pos for c in p])
    col_arr = struct.pack("<%df" % (n * 3), *[c for col in mesh.col for c in col])
    idx_arr = struct.pack("<%dI" % len(mesh.idx), *mesh.idx)

    def pad4(b):
        r = len(b) % 4
        return b + b"\x00" * ((4 - r) % 4)

    pos_arr = pad4(pos_arr)
    col_arr = pad4(col_arr)
    idx_arr = pad4(idx_arr)
    bin_len = len(pos_arr) + len(col_arr) + len(idx_arr)

    gltf = {
        "asset": {"version": "2.0", "generator": "W3 a3 jantar builder"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": name}],
        "meshes": [{
            "name": name,
            "primitives": [{
                "attributes": {"POSITION": 0, "COLOR_0": 1},
                "indices": 2, "mode": 4, "material": 0,
            }],
        }],
        "materials": [{
            "name": "masonry_cream",
            "pbrMetallicRoughness": {
                "baseColorFactor": [1, 1, 1, 1],
                "metallicFactor": 0.0, "roughnessFactor": 0.95,
            },
            "doubleSided": False,
        }],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3",
             "max": [max(p[i] for p in mesh.pos) for i in range(3)],
             "min": [min(p[i] for p in mesh.pos) for i in range(3)]},
            {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(mesh.idx),
             "type": "SCALAR"},
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos_arr), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos_arr), "byteLength": len(col_arr),
             "target": 34962},
            {"buffer": 0, "byteOffset": len(pos_arr) + len(col_arr),
             "byteLength": len(idx_arr), "target": 34963},
        ],
        "buffers": [{"byteLength": bin_len}],
    }

    json_b = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    json_b += b" " * ((4 - len(json_b) % 4) % 4)
    total_len = 12 + 8 + len(json_b) + 8 + bin_len
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    glb = b"".join([
        header,
        struct.pack("<I4s", len(json_b), b"JSON"), json_b,
        struct.pack("<I4s", bin_len, b"BIN\x00"),
        pos_arr, col_arr, idx_arr,
    ])
    with open(path, "wb") as fh:
        fh.write(glb)
    print(f"wrote {path}: {n} verts, {len(mesh.idx)//3} tris, {len(glb)} bytes")


# ---------------- Samrat Yantra: the giant gnomon ramp ----------------
samrat = Mesh()
# base plinth
samrat.box(0, 0.3, 0, 18, 0.6, 10, CREAM_DEEP)
# the ramp (gnomon) rising toward -Z at ~27 deg (equatorial angle for Jaipur lat 26.9)
L = 12.0
rise = 5.4
steps = 14
for k in range(steps):
    t0 = k / steps
    t1 = (k + 1) / steps
    x0 = -L / 2 + L * t0
    x1 = -L / 2 + L * t1
    y0 = rise * t0
    y1 = rise * t1
    # ramp slab segments (staircase read)
    samrat.box(x0 + (x1 - x0) / 2, 0.6 + y0 + (y1 - y0) / 2, 0,
               (x1 - x0) * 0.98, (y1 - y0) + 0.35, 1.8, CREAM)
# gnomon spine (the raised wall on the ramp center)
for k in range(steps):
    t0 = k / steps
    t1 = (k + 1) / steps
    x0 = -L / 2 + L * t0
    x1 = -L / 2 + L * t1
    y0 = rise * t0
    y1 = rise * t1
    samrat.box(x0 + (x1 - x0) / 2, 0.6 + y0 + (y1 - y0) / 2 + 0.5, 0,
               (x1 - x0) * 0.9, 0.7, 0.9, RED)
# flanking quadrant walls (the two curved arcs the shadow reads on)
for side in (1, -1):
    samrat.ring_wall(0, 0.6, side * 4.0, 4.5, 0.5, CREAM_DEEP,
                     a0=-0.9, a1=0.9) if False else None
# simpler: two low quadrant benches flanking the ramp base
for side in (1, -1):
    samrat.box(0, 0.55, side * 4.2, 16, 0.9, 2.2, CREAM_DEEP)
# graduated edge stripes on the quadrant tops (red accent marks)
for side in (1, -1):
    for gx in range(-7, 8, 2):
        samrat.box(gx, 1.02, side * 4.2, 0.3, 0.06, 2.2, RED)

# ---------------- Jai Prakash: sunken bowl ----------------
jp = Mesh()
R = 4.0
jp.box(0, 0.25, 0, R * 2 + 1, 0.5, R * 2 + 1, CREAM_DEEP)
# bowl: ring wall sunk below grade + interior ring benches
jp.ring_wall(0, 0.5, 0, R, 1.2, CREAM, seg=32)
# interior graduation: an inner ring slightly lower
jp.ring_wall(0, 0.5, 0, R - 0.9, 0.8, CREAM_DEEP, seg=32)
# crosshair wires: two thin boxes across
jp.box(0, 1.5, 0, R * 2 - 0.5, 0.05, 0.05, RED)
jp.box(0, 1.5, 0, 0.05, 0.05, R * 2 - 0.5, RED)
# central pillar
jp.box(0, 0.9, 0, 0.5, 1.4, 0.5, RED)

# ---------------- Misra Yantra: graduated semicircle walls ----------------
misra = Mesh()
misra.box(0, 0.3, 0, 8, 0.6, 6, CREAM_DEEP)
# three semicircular graduated walls, radii 3.4 / 2.5 / 1.6
for r, h in ((3.4, 1.4), (2.5, 1.8), (1.6, 2.2)):
    misra.ring_wall(0, 0.6, 0, r, h, CREAM, seg=24, a0=math.pi, a1=2 * math.pi)
# red graduated marks on the middle wall
for k in range(10):
    a = math.pi + math.pi * k / 9
    misra.box(2.5 * math.cos(a), 0.9, 2.5 * math.sin(a), 0.18, 0.08, 0.18, RED)
# center gnomon
misra.box(0, 1.6, 0, 0.4, 3.2, 0.4, RED)

write_glb(samrat, os.path.join(HEROES, "a3_jantar_samrat.glb"), "SamratYantra")
write_glb(jp, os.path.join(HEROES, "a3_jantar_jaiprakash.glb"), "JaiPrakash")
write_glb(misra, os.path.join(HEROES, "a3_jantar_misra.glb"), "MisraYantra")
