#!/usr/bin/env python3
"""a6_station_glb.py — builds public/world/heroes/a6_station.glb + a6.json.

Jaipur Junction headhouse, Indo-Saracenic read (procedural, vertex-colored,
one PBR material, ~10k triangles — far under the 150k budget):

- 320 m pink-wash headhouse with a repeating blind-arch arcade, cream string
  courses and a kangura (crenellated) parapet
- central entrance porch: 3 tall arched openings, chhatri domes, sign band,
  steps down to the forecourt apron
- trackside platform deck (500 m, terrain-sampled top) + 3 tin canopy strips
  on piers, continuing the chunk-data platform slabs that stop at the a6
  boundary
- forecourt apron (terrain-sampled) on the facade side

Placement (see fleet/reports/w6-analysis.md §2.1): the REAL station
building (OSM way 163423842) is at world (-2286..-1957, 3212..3335) — NOT
at the misplaced Overture POI (-3345.6, 2908). The model origin sits on the
building centroid (-2122, 3273); ry aligns the long axis with the building
(facade faces NNE toward the forecourt); y = min terrain along the facade
line - 0.2 so the porch meets the forecourt grade (the track side buries —
correct, the concourse sits above the tracks).

The GLB envelope fully contains a7's Overture "Jaipur Junction" box
((-2271..-2000, 3217..3335), h 9.66 m) so the two cannot z-fight.

Usage: python3 scripts/pipeline/areas/a6_station_glb.py
"""
from __future__ import annotations

import json
import math
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HEROES = os.path.join(ROOT, "public", "world", "heroes")
HM = os.path.join(ROOT, "public", "world", "heightmap.bin")

# ---- world placement ---------------------------------------------------------
OX, OZ = -2122.0, 3273.0          # model origin (building centroid, world m)
RY = 2.7811                       # rad: facade -> NNE (0.3528, -0.9359)
COS, SIN = math.cos(RY), math.sin(RY)

# real building facade line (world) for terrain sampling
FACADE_LINE = [(-2278, 3212), (-2214, 3236), (-2140, 3263), (-2050, 3296),
               (-1957, 3333)]

# ---- palette (sRGB 0-255) -----------------------------------------------------
PINK = (0xd9, 0x8e, 0x74)
PINK_D = (0xc4, 0x7a, 0x62)
CREAM = (0xec, 0xdf, 0xc8)
DARK = (0x7a, 0x42, 0x36)
RED = (0x9c, 0x3a, 0x2e)
DECK = (0x9a, 0x93, 0x8a)
DECK_E = (0x86, 0x80, 0x78)
TIN = (0x8a, 0x5c, 0x44)
TIN_D = (0x74, 0x4c, 0x3a)
PIER = (0x6e, 0x66, 0x5c)
APRON = (0xb5, 0xae, 0xa2)
APRON_D = (0x8f, 0x88, 0x7c)
WHITE = (0xf4, 0xf0, 0xe6)

# ---- heightmap ----------------------------------------------------------------
_HM = None
_HMRES = 1024


def height_at(x, z):
    """Bilinear heightfield sample (meters, relative datum) — engine-identical."""
    global _HM
    if _HM is None:
        with open(HM, "rb") as fh:
            _HM = fh.read()
    def px(ix, iz):
        v = struct.unpack_from("<H", _HM, (iz * _HMRES + ix) * 2)[0]
        return v / 100.0
    fx = (x + 4000.0) / 8000.0 * (_HMRES - 1)
    fz = (z + 4000.0) / 8000.0 * (_HMRES - 1)
    x0, z0 = int(math.floor(fx)), int(math.floor(fz))
    x1, z1 = min(x0 + 1, _HMRES - 1), min(z0 + 1, _HMRES - 1)
    tx, tz = fx - x0, fz - z0
    return (px(x0, z0) * (1 - tx) * (1 - tz) + px(x1, z0) * tx * (1 - tz)
            + px(x0, z1) * (1 - tx) * tz + px(x1, z1) * tx * tz)


def world_of(lx, ly, lz):
    """Local model coords -> world (for terrain sampling)."""
    wx = OX + lx * COS + lz * SIN
    wz = OZ - lx * SIN + lz * COS
    return wx, wz


# ---- mesh builder --------------------------------------------------------------
class Mesh:
    def __init__(self):
        self.pos = []
        self.nor = []
        self.col = []
        self.idx = []
        self._v = 0

    def _srgb(self, c):
        return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045
                     else (v / 255.0) / 12.92 for v in c)

    def tri(self, a, b, c, color, n=None):
        if n is None:
            ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
            vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
            nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
            L = math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
            n = (nx/L, ny/L, nz/L)
        col = self._srgb(color)
        for p in (a, b, c):
            self.pos.extend(p)
            self.nor.extend(n)
            self.col.extend(col)
        self.idx.extend([self._v, self._v+1, self._v+2])
        self._v += 3

    def quad(self, a, b, c, d, color, n=None):
        """CCW quad a->b->c->d viewed from the normal side."""
        self.tri(a, b, c, color, n)
        self.tri(a, c, d, color, n)

    def box(self, x0, y0, z0, x1, y1, z1, color, skip=()):
        if "top" not in skip:
            self.quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), color, (0, 1, 0))
        if "bottom" not in skip:
            self.quad((x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0), color, (0, -1, 0))
        if "south" not in skip:  # z min
            self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), color, (0, 0, -1))
        if "north" not in skip:  # z max
            self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), color, (0, 0, 1))
        if "west" not in skip:   # x min
            self.quad((x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1), color, (-1, 0, 0))
        if "east" not in skip:   # x max
            self.quad((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0), color, (1, 0, 0))

    def tri_count(self):
        return len(self.idx) // 3


def arc_strip(m, cx, cy, cz, r0, r1, a0, a1, segs, color, axis="z"):
    """Arch face strip from angle a0..a1 (radians, 0=+x, CCW up), radii r0..r1
    extruded along +-axis by cz thickness sign; axis 'z' faces the facade."""
    pts_out, pts_in = [], []
    for s in range(segs + 1):
        a = a0 + (a1 - a0) * s / segs
        dx, dy = math.cos(a), math.sin(a)
        pts_out.append((cx + dx * r1, cy + dy * r1))
        pts_in.append((cx + dx * r0, cy + dy * r0))
    for s in range(segs):
        ax, ay = pts_out[s]
        bx, by = pts_out[s + 1]
        cx2, cy2 = pts_in[s + 1]
        dx2, dy2 = pts_in[s]
        if axis == "z":
            m.quad((ax, ay, cz), (bx, by, cz), (cx2, cy2, cz), (dx2, dy2, cz), color)
        else:  # extrude along x (facing +/- x)
            m.quad((cz, ax, ay), (cz, bx, by), (cz, cx2, cy2), (cz, dx2, dy2), color)


# ---- GLB writer -----------------------------------------------------------------
def write_glb(path, m: Mesh):
    n = m._v
    pos = struct.pack(f"<{n*3}f", *m.pos)
    nor = struct.pack(f"<{n*3}f", *m.nor)
    col = struct.pack(f"<{n*3}f", *m.col)
    idx = struct.pack(f"<{len(m.idx)}I", *m.idx)

    def pad(b):
        return b + b"\x00" * ((4 - len(b) % 4) % 4)

    blob = bytearray()
    views = []

    def add_view(data):
        off = len(blob)
        blob.extend(data)
        views.append((off, len(data)))
        return len(views) - 1

    v_pos = add_view(pos)
    v_nor = add_view(nor)
    v_col = add_view(col)
    v_idx = add_view(idx)
    # glTF requires buffer lengths aligned? Views may be tightly packed; pad tail
    bin_len = len(blob)

    xs = m.pos[0::3]; ys = m.pos[1::3]; zs = m.pos[2::3]
    gltf = {
        "asset": {"version": "2.0", "generator": "jaipur-wednesday a6_station_glb"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "JaipurJunction"}],
        "meshes": [{"primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
            "indices": 3, "material": 0, "mode": 4}]}],
        "materials": [{
            "name": "station",
            "pbrMetallicRoughness": {
                "baseColorFactor": [1, 1, 1, 1],
                "metallicFactor": 0.0, "roughnessFactor": 0.9},
            "doubleSided": False}],
        "buffers": [{"byteLength": bin_len}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": views[0][0], "byteLength": views[0][1],
             "target": 34962},
            {"buffer": 0, "byteOffset": views[1][0], "byteLength": views[1][1],
             "target": 34962},
            {"buffer": 0, "byteOffset": views[2][0], "byteLength": views[2][1],
             "target": 34962},
            {"buffer": 0, "byteOffset": views[3][0], "byteLength": views[3][1],
             "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3",
             "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]},
            {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 3, "componentType": 5125, "count": len(m.idx),
             "type": "SCALAR"},
        ],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, total))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A))
        fh.write(js)
        fh.write(struct.pack("<II", len(blob), 0x004E4942))
        fh.write(blob)
    return n, len(m.idx) // 3


# ---- build the station ------------------------------------------------------------
def main():
    m = Mesh()

    # origin world Y: min terrain along the facade line, slightly sunk
    fy = min(height_at(*p) for p in FACADE_LINE) - 0.2
    manifest_y = round(fy, 2)

    def ground_y(lx, lz):
        wx, wz = world_of(lx, 0, lz)
        return height_at(wx, wz) - manifest_y

    # ---------------- headhouse main block (local frame) ----------------
    # long axis X (-160..160), facade at +Z (z=+22), track side z=-22
    L, D, H = 160.0, 22.0, 11.0
    m.box(-L, -6.0, -D, L, H, D, PINK, skip=("bottom",))
    # plinth skirt (cream base course)
    m.box(-L - 0.4, -6.0, -D - 0.4, L + 0.4, 1.1, D + 0.4, CREAM, skip=("bottom",))

    # ---------------- facade arcade (blind arches, +Z face) --------------
    bay = 5.6
    n_bays = int(2 * L / bay)  # ~57
    zc = D + 0.001
    for k in range(n_bays):
        cx = -L + (k + 0.5) * bay
        # recessed dark panel
        pw, ph = 3.6, 6.2
        m.box(cx - pw/2, 2.2, zc - 0.18, cx + pw/2, 2.2 + ph, zc, DARK,
              skip=("bottom",))
        # arch head (multi-segment) in cream, slightly proud
        arc_strip(m, cx, 2.2 + ph, zc + 0.12, 0.0, pw / 2 + 0.55,
                  0.0, math.pi, 10, CREAM)
        # archivolt outline (thin darker ring)
        arc_strip(m, cx, 2.2 + ph, zc + 0.24, pw / 2 + 0.35, pw / 2 + 0.62,
                  0.15, math.pi - 0.15, 8, PINK_D)
        # spandrel above arch
        m.box(cx - pw/2 - 0.55, 2.2 + ph + pw/2 + 0.15, zc,
              cx + pw/2 + 0.55, H - 1.4, zc + 0.16, PINK)
        # pilaster strips between bays
        if k:
            px = -L + k * bay
            m.box(px - 0.55, 1.1, zc, px + 0.55, H - 1.2, zc + 0.42, CREAM)
    # string courses
    m.box(-L - 0.3, 8.1, D - 0.1, L + 0.3, 8.6, D + 0.5, CREAM)
    m.box(-L - 0.3, 1.9, D - 0.1, L + 0.3, 2.3, D + 0.5, CREAM)
    # red accent band under parapet
    m.box(-L - 0.25, H - 1.35, D - 0.05, L + 0.25, H - 0.95, D + 0.4, RED)

    # ---------------- parapet + kangura crenellations ---------------------
    pw, ph = 0.45, 1.15
    for (x0, x1, z0, z1) in [(-L, L, D - 0.2, D + pw - 0.2),
                             (-L, L, -D - pw + 0.2, -D + 0.2),
                             (-L - pw + 0.2, -L + 0.2, -D, D),
                             (L - 0.2, L + pw - 0.2, -D, D)]:
        m.box(x0, H, z0, x1, H + ph, z1, CREAM, skip=("bottom",))
    step = 2.9
    xx = -L + 1.0
    while xx < L - 1.0:
        m.box(xx, H + ph, D - 0.05, xx + 1.5, H + ph + 0.85, D + pw - 0.05, CREAM)
        m.box(xx, H + ph, -D - pw + 0.05, xx + 1.5, H + ph + 0.85, -D + 0.05, CREAM)
        xx += step

    # ---------------- central entrance porch -------------------------------
    pcx, pwd, pdd, phh = -30.0, 52.0, 9.0, 15.5
    pz0, pz1 = D, D + pdd
    m.box(pcx - pwd/2, -6.0, pz0, pcx + pwd/2, phh, pz1, PINK, skip=("bottom",))
    m.box(pcx - pwd/2 - 0.5, -6.0, pz0, pcx + pwd/2 + 0.5, 1.3, pz1 + 0.5, CREAM,
          skip=("bottom",))
    # 3 tall arched openings on the porch front
    for ax in (pcx - 15.0, pcx, pcx + 15.0):
        aw = 5.2
        # opening: recessed dark box (sits inside porch front wall)
        m.box(ax - aw/2, 2.0, pz1 - 0.65, ax + aw/2, 9.2, pz1 - 0.02, DARK,
              skip=("bottom", "top"))
        arc_strip(m, ax, 9.2, pz1 - 0.02, 0.0, aw/2 + 0.75, 0.0, math.pi, 10, DARK)
        # cream archivolt around it
        arc_strip(m, ax, 9.2, pz1 + 0.14, aw/2 + 0.5, aw/2 + 0.95,
                  0.1, math.pi - 0.1, 10, CREAM)
        m.box(ax - aw/2 - 0.95, 9.2, pz1, ax + aw/2 + 0.95, 11.4, pz1 + 0.3, PINK)
        m.box(ax - aw/2 - 0.5, 1.3, pz1 - 0.2, ax + aw/2 + 0.5, 2.0, pz1 + 0.2, CREAM)
    # porch string course + parapet
    m.box(pcx - pwd/2 - 0.3, 11.6, pz0 - 0.1, pcx + pwd/2 + 0.3, 12.1, pz1 + 0.5, CREAM)
    m.box(pcx - pwd/2, phh, pz0, pcx + pwd/2, phh + 1.1, pz1 + 0.35, CREAM,
          skip=("bottom",))
    xx = pcx - pwd/2 + 1.0
    while xx < pcx + pwd/2 - 1.0:
        m.box(xx, phh + 1.1, pz1 - 0.02, xx + 1.4, phh + 1.85, pz1 + 0.33, CREAM)
        xx += 2.9
    # sign band (white) + red accent
    m.box(pcx - 16.0, 12.6, pz1 + 0.36, pcx + 16.0, 14.4, pz1 + 0.55, WHITE)
    m.box(pcx - 16.2, 12.4, pz1 + 0.33, pcx + 16.2, 12.6, pz1 + 0.58, RED)
    # chhatris on the porch roof
    def chhatri(cx, cz, r, base_y):
        drum_h = 1.1
        m.box(cx - r, base_y, cz - r, cx + r, base_y + drum_h, cz + r, CREAM,
              skip=("bottom",))
        # dome (spherical cap)
        segs, rings = 14, 6
        prev = None
        for ri in range(rings):
            t0 = math.pi * 0.52 * (ri / rings)
            t1 = math.pi * 0.52 * ((ri + 1) / rings)
            r0 = r * math.sin(t0); y0 = base_y + drum_h + r * 0.72 * (1 - math.cos(t0))
            r1 = r * math.sin(t1); y1 = base_y + drum_h + r * 0.72 * (1 - math.cos(t1))
            for s in range(segs):
                a0 = 2 * math.pi * s / segs
                a1 = 2 * math.pi * (s + 1) / segs
                p00 = (cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0))
                p01 = (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1))
                p10 = (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0))
                p11 = (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1))
                m.quad(p10, p11, p01, p00, CREAM)
        # finial
        m.box(cx - 0.22, base_y + drum_h + r * 0.75, cz - 0.22,
              cx + 0.22, base_y + drum_h + r * 0.75 + 1.1, cz + 0.22, CREAM)
    chhatri(pcx - 17.5, pz0 + pdd * 0.5, 2.6, phh + 1.1)
    chhatri(pcx + 17.5, pz0 + pdd * 0.5, 2.6, phh + 1.1)
    chhatri(pcx, pz0 + pdd * 0.5, 1.7, phh + 1.1)
    # steps down to the apron
    for s in range(3):
        m.box(pcx - 22.0, 0.9 - s * 0.45, pz1 + s * 0.75,
              pcx + 22.0, 1.15 - s * 0.45, pz1 + 0.75 + s * 0.75, CREAM)

    # ---------------- side porch (WNW wing) ---------------------------------
    scx = 78.0
    m.box(scx - 13.0, -6.0, D, scx + 13.0, 12.6, D + 5.5, PINK, skip=("bottom",))
    m.box(scx - 13.0, 12.6, D, scx + 13.0, 13.5, D + 5.85, CREAM, skip=("bottom",))
    ax = scx
    m.box(ax - 2.6, 2.0, D + 5.48, ax + 2.6, 7.4, D + 5.5, DARK)
    arc_strip(m, ax, 7.4, D + 5.52, 0.0, 3.3, 0.0, math.pi, 8, CREAM)
    chhatri(scx, D + 2.6, 1.6, 13.5)

    # ---------------- trackside platform deck -------------------------------
    # local x from -160 (ESE end) to +366 (WNW edge, meets chunk slabs at the
    # a6 boundary); z from -22 (building) to -112; top sampled terrain+1.2
    DX0, DX1 = -160.0, 366.0
    DZ0, DZ1 = -22.0, -112.0
    nx, nz = 26, 9
    def deck_top(lx, lz):
        return ground_y(lx, lz) + 1.2
    for ix in range(nx):
        for iz in range(nz):
            x0 = DX0 + (DX1 - DX0) * ix / nx
            x1 = DX0 + (DX1 - DX0) * (ix + 1) / nx
            z0 = DZ0 + (DZ1 - DZ0) * iz / nz
            z1 = DZ0 + (DZ1 - DZ0) * (iz + 1) / nz
            y00, y10 = deck_top(x0, z0), deck_top(x1, z0)
            y01, y11 = deck_top(x0, z1), deck_top(x1, z1)
            # yellow safety line along the two long edges of the station deck
            edge = (iz == 1 or iz == nz - 2)
            col = (0xc2, 0x9a, 0x3a) if edge else DECK
            m.quad((x0, y00, z0), (x1, y10, z0), (x1, y11, z1), (x0, y01, z1), col, (0, 1, 0))
            # skirt on outer border
            if iz == 0:
                m.quad((x1, y10 - 3.5, z0), (x0, y00 - 3.5, z0), (x0, y00, z0),
                       (x1, y10, z0), DECK_E, (0, 0, 1))
            if iz == nz - 1:
                m.quad((x0, y01 - 3.5, z1), (x1, y11 - 3.5, z1), (x1, y11, z1),
                       (x0, y01, z1), DECK_E, (0, 0, -1))
    m.quad((DX0, deck_top(DX0, DZ0) - 3.5, DZ0), (DX0, deck_top(DX0, DZ1) - 3.5, DZ1),
           (DX0, deck_top(DX0, DZ1), DZ1), (DX0, deck_top(DX0, DZ0), DZ0), DECK_E, (-1, 0, 0))
    m.quad((DX1, deck_top(DX1, DZ1) - 3.5, DZ1), (DX1, deck_top(DX1, DZ0) - 3.5, DZ0),
           (DX1, deck_top(DX1, DZ0), DZ0), (DX1, deck_top(DX1, DZ1), DZ1), DECK_E, (1, 0, 0))

    # ---------------- platform canopies (3 strips on piers) ------------------
    for cz in (-44.0, -69.0, -94.0):
        cw = 13.0
        x = DX0 + 8.0
        while x < DX1 - 8.0:
            x1 = min(x + 24.0, DX1 - 8.0)
            # sloped tin roof: high at building side, low outward
            ya = ground_y(x, cz) + 5.6
            yb = ground_y(x1, cz) + 5.6
            m.quad((x, ya, cz - cw/2), (x1, yb, cz - cw/2),
                   (x1, yb - 0.8, cz + cw/2), (x, ya - 0.8, cz + cw/2), TIN)
            # fascia skirts
            m.quad((x, ya - 1.0, cz - cw/2), (x1, yb - 1.0, cz - cw/2),
                   (x1, yb - 0.8, cz - cw/2 + 0.35), (x, ya - 0.8, cz - cw/2 + 0.35), TIN_D)
            # piers every 24 m
            for px in (x + 2.0, x1 - 2.0):
                py = ground_y(px, cz - cw/2 + 1.2)
                m.box(px - 0.45, py, cz - cw/2, px + 0.45, py + 4.6, cz - cw/2 + 0.9, PIER)
                py2 = ground_y(px, cz + cw/2 - 1.2)
                m.box(px - 0.45, py2, cz + cw/2 - 0.9, px + 0.45, py2 + 4.6, cz + cw/2, PIER)
            x = x1

    # ---------------- forecourt apron ----------------------------------------
    AX0, AX1, AZ0, AZ1 = -150.0, 110.0, D + 0.2, 118.0
    nax, naz = 13, 5
    for ix in range(nax):
        for iz in range(naz):
            x0 = AX0 + (AX1 - AX0) * ix / nax
            x1 = AX0 + (AX1 - AX0) * (ix + 1) / nax
            z0 = AZ0 + (AZ1 - AZ0) * iz / naz
            z1 = AZ0 + (AZ1 - AZ0) * (iz + 1) / naz
            y00 = ground_y(x0, z0) + 0.12
            y10 = ground_y(x1, z0) + 0.12
            y01 = ground_y(x0, z1) + 0.12
            y11 = ground_y(x1, z1) + 0.12
            # darker drive lane strip down the middle
            lane = -30.0 < (x0 + x1) / 2 < 6.0
            col = APRON_D if lane else APRON
            m.quad((x0, y00, z0), (x1, y10, z0), (x1, y11, z1), (x0, y01, z1), col, (0, 1, 0))
    # apron kerb front edge
    yk0 = ground_y(AX0, AZ1) + 0.12
    yk1 = ground_y(AX1, AZ1) + 0.12
    m.quad((AX1, yk1 - 0.35, AZ1), (AX0, yk0 - 0.35, AZ1), (AX0, yk0, AZ1),
           (AX1, yk1, AZ1), APRON_D, (0, 0, -1))

    verts, tris = write_glb(os.path.join(HEROES, "a6_station.glb"), m)
    manifest = {
        "v": 1,
        "items": [{
            "name": "Jaipur Junction Station",
            "file": "a6_station.glb",
            "x": OX, "z": OZ, "y": manifest_y, "ry": round(RY, 4), "s": 1,
        }],
    }
    with open(os.path.join(HEROES, "a6.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    print(f"a6_station.glb: {verts} verts, {tris} tris; manifest y={manifest_y} "
          f"ry={RY:.4f} at ({OX}, {OZ})")


if __name__ == "__main__":
    main()
