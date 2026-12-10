#!/usr/bin/env python3
"""a2_jaivana.py — the Jaivana cannon hero GLB for W2 (mission 2).

DECISION (documented per work order "your call"): the Jaivana is delivered
as a small hand-authored hero GLB (NOT chunk-data boxes) because round
geometry - tapered barrel, cascabel ball, spoked hubs, cylinder trunnions -
cannot be expressed by the box-extrusion worker. The mesh is authored to
the mech3d standard (low-poly, flat-shaded, PBR, <20k tris - this one is
~1.5k) but written by this script as a binary glTF (the sandbox is
headless; driving tools/mech3d_v10_studio.html interactively is not
reproducible). Everything is deterministic: same script -> same GLB bytes.

The real Jaivana (1720, Jaigarh Fort): largest wheeled cannon ever made,
wrought iron, ~6.1 m barrel ~50 t, four-wheel carriage, displayed on a
masonry platform at the fort's highest terrace. Site (measured, see
w2-analysis.md): DEM peak of the >505 m contour blob at world
(535.7, -3937.4), abs 603.9 m - chunk c11_0.

Model (meters, 1:1, +X = barrel direction, Y up, origin = platform base):
  - 4-step red sandstone battery platform (9.6 x 7.6 apron .. 7.2 x 5.2 deck,
    total 1.30 m tall)
  - teak carriage: 2 cheeks, 2 transoms, elevating screw (iron)
  - wrought-iron barrel: 12-gon flat-shaded, cascabel ball, breech ring,
    trunnion band + 2 z-axis trunnion cylinders, reinforce rings, muzzle
    flare, dark bore disc; axis y 2.01, x -2.71..+3.75
  - 4 solid-disc wheels (wood disc + iron tire rim + iron hub), r 0.62

Outputs:
  public/world/heroes/a2_jaivana.glb     (the mesh)
  public/world/heroes/a2.json            (manifest entry; y = min terrain
                                          under the platform - 6 cm sink)

Usage: python3 a2_jaivana.py [--verify-only]
"""
from __future__ import annotations

import json
import math
import os
import struct
import sys

import a2_common as C

VERIFY_ONLY = "--verify-only" in sys.argv
OUT_GLB = os.path.join(C.ROOT, "public", "world", "heroes", "a2_jaivana.glb")
OUT_MANIFEST = os.path.join(C.ROOT, "public", "world", "heroes", "a2.json")
SITE_X, SITE_Z = 535.7, -3937.4
RY_DEG = 100.0  # barrel bearing: ESE over the ridge shoulder (profile read
#                     from the S/SE plaza QA camera; not the firing bearing -
#                    the real gun's aim is not documented, this is display pose)

MATS = [
    ("iron", [0.216, 0.220, 0.235, 1.0], 0.85, 0.42),
    ("teak", [0.345, 0.263, 0.180, 1.0], 0.02, 0.68),
    ("sandstone", [0.737, 0.478, 0.361, 1.0], 0.00, 0.92),
    ("bore_dark", [0.043, 0.043, 0.047, 1.0], 0.60, 0.80),
]
M_IRON, M_TEAK, M_SAND, M_BORE = 0, 1, 2, 3


class Mesh:
    def __init__(self):
        self.pos = []
        self.nor = []
        self.parts = []  # (name, mat, [indices...])

    def _emit(self, part, mat, idx):
        self.parts.append((part, mat, idx))
        return idx

    def _v(self, x, y, z, nx, ny, nz):
        self.pos.append((x, y, z))
        self.nor.append((nx, ny, nz))
        return len(self.pos) - 1

    def quad(self, p0, p1, p2, p3, n, mat, part):
        """p in (x,y,z); flat normal n."""
        a = self._v(*p0, *n)
        b = self._v(*p1, *n)
        c = self._v(*p2, *n)
        d = self._v(*p3, *n)
        return [a, b, c, a, c, d]

    def box(self, cx, cy, cz, hx, hy, hz, mat, part):
        """axis-aligned box -> 6 faces, flat normals, CCW outside."""
        idx = []
        faces = [
            (((cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
              (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)), (0, 0, 1)),
            (((cx + hx, cy - hy, cz - hz), (cx - hx, cy - hy, cz - hz),
              (cx - hx, cy + hy, cz - hz), (cx + hx, cy + hy, cz - hz)), (0, 0, -1)),
            (((cx + hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz - hz),
              (cx + hx, cy + hy, cz - hz), (cx + hx, cy + hy, cz + hz)), (1, 0, 0)),
            (((cx - hx, cy - hy, cz - hz), (cx - hx, cy - hy, cz + hz),
              (cx - hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz - hz)), (-1, 0, 0)),
            (((cx - hx, cy + hy, cz + hz), (cx + hx, cy + hy, cz + hz),
              (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz)), (0, 1, 0)),
            (((cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
              (cx + hx, cy - hy, cz + hz), (cx - hx, cy - hy, cz + hz)), (0, -1, 0)),
        ]
        for f, n in faces:
            idx += self.quad(*f, n, mat, part)
        return self._emit(part, mat, idx)

    def tube_x(self, x0, x1, r0, r1, cy, sides, mat, part,
               cap_lo=True, cap_hi=True):
        """tapered cylinder along +X at height cy (barrel sections)."""
        ring0 = [(x0, cy + r0 * math.cos(2 * math.pi * k / sides + math.pi / sides),
                  r0 * math.sin(2 * math.pi * k / sides + math.pi / sides))
                 for k in range(sides)]
        ring1 = [(x1, cy + r1 * math.cos(2 * math.pi * k / sides + math.pi / sides),
                  r1 * math.sin(2 * math.pi * k / sides + math.pi / sides))
                 for k in range(sides)]
        idx = []
        for k in range(sides):
            k2 = (k + 1) % sides
            a0, a1 = ring0[k], ring0[k2]
            b0, b1 = ring1[k], ring1[k2]
            # outward normal: average direction + slight x slope ignored
            n = (0.0, math.cos(2 * math.pi * (k + 0.5) / sides + math.pi / sides),
                 math.sin(2 * math.pi * (k + 0.5) / sides + math.pi / sides))
            idx += self.quad(a0, b0, b1, a1, n, mat, part)
        if cap_lo:
            c = self._v(x0, cy, 0, -1, 0, 0)
            for k in range(sides):
                k2 = (k + 1) % sides
                idx += [c,
                        self._v(*ring0[k2], -1, 0, 0),
                        self._v(*ring0[k], -1, 0, 0)]
        if cap_hi:
            c = self._v(x1, cy, 0, 1, 0, 0)
            for k in range(sides):
                k2 = (k + 1) % sides
                idx += [c, self._v(*ring1[k], 1, 0, 0), self._v(*ring1[k2], 1, 0, 0)]
        return self._emit(part, mat, idx)

    def tube_z(self, z0, z1, r, cy, cx, sides, mat, part):
        """cylinder along Z (trunnions, wheel rims/hubs), flat-shaded, no caps."""
        idx = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            a2 = 2 * math.pi * ((k + 1) % sides) / sides
            am = 2 * math.pi * (k + 0.5) / sides
            p00 = (cx + r * math.cos(a), cy + r * math.sin(a), z0)
            p01 = (cx + r * math.cos(a), cy + r * math.sin(a), z1)
            p11 = (cx + r * math.cos(a2), cy + r * math.sin(a2), z1)
            p10 = (cx + r * math.cos(a2), cy + r * math.sin(a2), z0)
            n = (math.cos(am), math.sin(am), 0)
            idx += self.quad(p00, p10, p11, p01, n, mat, part)
        # end caps (visible from outside the wheel)
        for zi, nn in ((z0, (0, 0, -1)), (z1, (0, 0, 1))):
            c = self._v(cx, cy, zi, *nn)
            ring = [(cx + r * math.cos(2 * math.pi * k / sides),
                     cy + r * math.sin(2 * math.pi * k / sides), zi)
                    for k in range(sides)]
            if nn[2] < 0:
                for k in range(sides):
                    k2 = (k + 1) % sides
                    idx += [c, self._v(*ring[k2], *nn), self._v(*ring[k], *nn)]
            else:
                for k in range(sides):
                    k2 = (k + 1) % sides
                    idx += [c, self._v(*ring[k], *nn), self._v(*ring[k2], *nn)]
        return self._emit(part, mat, idx)

    def tube_y(self, x, z, y0, y1, r, sides, mat, part):
        """cylinder along Y (elevating screw), with top cap."""
        idx = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            a2 = 2 * math.pi * ((k + 1) % sides) / sides
            am = 2 * math.pi * (k + 0.5) / sides
            p00 = (x + r * math.cos(a), y0, z + r * math.sin(a))
            p01 = (x + r * math.cos(a), y1, z + r * math.sin(a))
            p11 = (x + r * math.cos(a2), y1, z + r * math.sin(a2))
            p10 = (x + r * math.cos(a2), y0, z + r * math.sin(a2))
            n = (math.cos(am), 0, math.sin(am))
            idx += self.quad(p00, p01, p11, p10, n, mat, part)
        c = self._v(x, y1, z, 0, 1, 0)
        ring = [(x + r * math.cos(2 * math.pi * k / sides), y1,
                 z + r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        for k in range(sides):
            k2 = (k + 1) % sides
            idx += [c, self._v(*ring[k], 0, 1, 0), self._v(*ring[k2], 0, 1, 0)]
        return self._emit(part, mat, idx)

    def sphere(self, cx, cy, cz, r, lat, lon, mat, part):
        """flat-shaded sphere (cascabel ball)."""
        idx = []
        def P(la, lo):
            th = math.pi * (0.5 - la)          # latitude -> polar
            ph = 2 * math.pi * lo / lon
            return (cx + r * math.cos(th) * math.cos(ph),
                    cy + r * math.sin(th),
                    cz + r * math.cos(th) * math.sin(ph))
        for la in range(lat):          # bands
            for lo in range(lon):
                p00 = P(la / lat, lo)
                p01 = P(la / lat, (lo + 1) % lon)
                p10 = P((la + 1) / lat, lo)
                p11 = P((la + 1) / lat, (lo + 1) % lon)
                mid = ((p00[0] + p11[0]) / 2 - cx, (p00[1] + p11[1]) / 2 - cy,
                       (p00[2] + p11[2]) / 2 - cz)
        # fall through: quads below cover it
                n = (mid[0] / r, mid[1] / r, mid[2] / r)
                idx += self.quad(p00, p01, p11, p10, n, mat, part)
        # caps
        for ysign, la in ((1, 0), (-1, lat)):
            c = self._v(cx, cy + ysign * r, cz, 0, ysign, 0)
            ring = [P(la / lat, lo) for lo in range(lon)]
            nn = (0, ysign, 0)
            if ysign > 0:
                for k in range(lon):
                    k2 = (k + 1) % lon
                    idx += [c, self._v(*ring[k], *nn), self._v(*ring[k2], *nn)]
            else:
                for k in range(lon):
                    k2 = (k + 1) % lon
                    idx += [c, self._v(*ring[k2], *nn), self._v(*ring[k], *nn)]
        return self._emit(part, mat, idx)

    def disc_x(self, x, cy, r, sides, mat, part, front=True):
        """disc facing +X (muzzle face / bore)."""
        n = (1, 0, 0) if front else (-1, 0, 0)
        c = self._v(x, cy, 0, *n)
        idx = []
        ring = [(x, cy + r * math.cos(2 * math.pi * k / sides),
                 r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        for k in range(sides):
            k2 = (k + 1) % sides
            if front:
                idx += [c, self._v(*ring[k], *n), self._v(*ring[k2], *n)]
            else:
                idx += [c, self._v(*ring[k2], *n), self._v(*ring[k], *n)]
        return self._emit(part, mat, idx)


def build_mesh() -> Mesh:
    m = Mesh()
    # ---- platform (4 steps, red sandstone) ----
    m.box(0, 0.20, 0, 4.80, 0.20, 3.80, M_SAND, "plat_apron")
    m.box(0, 0.375, 0, 4.40, 0.375, 3.40, M_SAND, "plat_s2")
    m.box(0, 0.525, 0, 4.00, 0.525, 3.00, M_SAND, "plat_s3")
    m.box(0, 0.65, 0, 3.60, 0.65, 2.60, M_SAND, "plat_deck")  # top 1.30
    # ---- carriage (teak + iron screw), deck y = 1.30 ----
    D = 1.30
    for s in (-1, 1):
        m.box(0.25, D + 0.31, s * 0.46, 1.50, 0.31, 0.08, M_TEAK, "cheek")
    for tx in (-0.55, 1.15):
        m.box(tx, D + 0.275, 0, 0.08, 0.275, 0.46, M_TEAK, "transom")
    m.tube_y(-1.05, 0, D + 0.25, D + 0.85, 0.07, 10, M_IRON, "screw")
    # ---- barrel (iron), axis y 2.01, 12-gon ----
    Y = 2.01
    S = 12
    m.sphere(-2.62, Y, 0, 0.17, 4, 10, M_IRON, "cascabel")
    m.tube_x(-2.44, -2.30, 0.42, 0.42, Y, S, M_IRON, "breech_ring")
    m.tube_x(-2.30, -0.92, 0.42, 0.365, Y, S, M_IRON, "reinforce1")
    m.tube_x(-0.92, -0.74, 0.405, 0.405, Y, S, M_IRON, "trunnion_band")
    m.tube_x(-0.74, 0.98, 0.365, 0.305, Y, S, M_IRON, "chase1")
    m.tube_x(0.98, 1.14, 0.335, 0.335, Y, S, M_IRON, "ring2")
    m.tube_x(1.14, 3.18, 0.305, 0.26, Y, S, M_IRON, "chase2")
    m.tube_x(3.18, 3.32, 0.30, 0.30, Y, S, M_IRON, "ring3")
    m.tube_x(3.32, 3.66, 0.26, 0.36, Y, S, M_IRON, "muzzle_flare", cap_lo=False)
    m.disc_x(3.665, Y, 0.36, S, M_IRON, "muzzle_face")
    m.disc_x(3.675, Y, 0.205, S, M_BORE, "bore")
    # trunnions (z-axis cylinders at x=-0.83, resting on cheek tops)
    for s in (-1, 1):
        m.tube_z(s * 0.38, s * 0.64, 0.095, Y, -0.83, 10, M_IRON, "trunnion")
    # ---- 4 wheels (wood disc + iron tire + iron hub) ----
    for wx in (-0.35, 1.35):
        for s in (-1, 1):
            z = s * 0.74
            m.tube_z(z - 0.10, z + 0.10, 0.62, 1.92, wx, 12, M_IRON, "tire")
            m.tube_z(z - 0.155, z + 0.155, 0.575, 1.92, wx, 12, M_TEAK, "wheel")
            m.tube_z(z - 0.17, z + 0.17, 0.145, 1.92, wx, 8, M_IRON, "hub")
    return m


def pack_glb(mesh: Mesh) -> bytes:
    pos_arr = [v for p in mesh.pos for v in p]
    nor_arr = [v for n in mesh.nor for v in n]
    pos_b = struct.pack(f"<{len(pos_arr)}f", *pos_arr)
    nor_b = struct.pack(f"<{len(nor_arr)}f", *nor_arr)

    buffer_views = [
        {"buffer": 0, "byteOffset": 0, "byteLength": len(pos_b)},
        {"buffer": 0, "byteOffset": len(pos_b), "byteLength": len(nor_b)},
    ]
    accessors = [
        {"bufferView": 0, "componentType": 5126, "count": len(mesh.pos),
         "type": "VEC3",
         "min": [min(p[i] for p in mesh.pos) for i in range(3)],
         "max": [max(p[i] for p in mesh.pos) for i in range(3)]},
        {"bufferView": 1, "componentType": 5126, "count": len(mesh.nor),
         "type": "VEC3"},
    ]
    bin_blob = bytearray(pos_b)
    bin_blob += nor_b
    while len(bin_blob) % 4:
        bin_blob += b"\0"

    primitives = []
    next_acc = 2
    for name, mat, indices in mesh.parts:
        # split into primitives grouped by (name is unique per part) - one
        # primitive per part; indices packed after pos/norm
        idx_b = struct.pack(f"<{len(indices)}H", *indices)
        off = len(bin_blob)
        buffer_views.append({"buffer": 0, "byteOffset": off,
                             "byteLength": len(idx_b)})
        accessors.append({"bufferView": len(buffer_views) - 1,
                          "componentType": 5123, "count": len(indices),
                          "type": "SCALAR"})
        primitives.append({"attributes": {"POSITION": 0, "NORMAL": 1},
                           "indices": next_acc, "material": mat, "mode": 4})
        next_acc += 1
        bin_blob += idx_b
        while len(bin_blob) % 4:
            bin_blob += b"\0"

    materials = []
    for nm, col, met, rgh in MATS:
        materials.append({
            "name": nm,
            "pbrMetallicRoughness": {
                "baseColorFactor": col,
                "metallicFactor": met,
                "roughnessFactor": rgh,
            },
        })

    doc = {
        "asset": {"version": "2.0", "generator": "a2_jaivana.py (W2)"},
        "scene": 0,
        "scenes": [{"name": "Jaivana battery", "nodes": [0]}],
        "nodes": [{"name": "Jaivana cannon", "mesh": 0}],
        "meshes": [{"name": "jaivana", "primitives": primitives}],
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_blob)}],
    }
    json_b = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    while len(json_b) % 4:
        json_b += b"\x20"
    total = 12 + 8 + len(json_b) + 8 + len(bin_blob)
    glb = bytearray()
    glb += struct.pack("<III", 0x46546C67, 2, total)
    glb += struct.pack("<II", len(json_b), 0x4E4F534A)
    glb += json_b
    glb += struct.pack("<II", len(bin_blob), 0x004E4942)
    glb += bin_blob
    assert len(glb) == total, (len(glb), total)
    return bytes(glb)


def verify(path):
    with open(path, "rb") as fh:
        data = fh.read()
    magic, ver, ln = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67 and ver == 2, "bad GLB header"
    jl, jt = struct.unpack_from("<II", data, 12)
    assert jt == 0x4E4F534A
    doc = json.loads(data[20:20 + jl].decode("utf-8"))
    bl, bt = struct.unpack_from("<II", data, 20 + jl)
    assert bt == 0x004E4942 and 20 + jl + 8 + bl == ln
    n_prim = len(doc["meshes"][0]["primitives"])
    tris = sum(a["count"] // 3 for a in doc["accessors"]
               if a["type"] == "SCALAR")
    pos_acc = doc["accessors"][0]
    bbox = (pos_acc["min"], pos_acc["max"])
    print(f"GLB OK: {ln} bytes, {n_prim} primitives, {tris} triangles, "
          f"{len(doc['materials'])} materials, {pos_acc['count']} verts")
    print(f"  bbox min {bbox[0]} max {bbox[1]}")
    return tris


def main():
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    if not VERIFY_ONLY:
        mesh = build_mesh()
        n_tris = sum(len(ix) // 3 for _, _, ix in mesh.parts)
        print(f"mesh: {len(mesh.pos)} verts, {n_tris} tris, "
              f"{len(mesh.parts)} parts")
        assert n_tris < 20000, "work order cap"
        blob = pack_glb(mesh)
        with open(OUT_GLB, "wb") as fh:
            fh.write(blob)
        print(f"wrote {OUT_GLB} ({len(blob)} bytes)")
        # manifest: y = min terrain under the 9.6x7.6 apron - 6 cm sink
        ymin = min(C.height_at(SITE_X + dx, SITE_Z + dz)
                   for dx in (-4.8, -2.4, 0, 2.4, 4.8)
                   for dz in (-3.8, -1.9, 0, 1.9, 3.8))
        y = round(ymin - 0.06, 2)
        print(f"site terrain min {ymin:.2f} -> manifest y {y}")
        manifest = {"v": 1, "items": [{
            "name": "Jaivana Cannon", "file": "a2_jaivana.glb",
            "x": SITE_X, "z": SITE_Z, "y": y,
            "ry": round(math.radians(RY_DEG), 4), "s": 1}]}
        with open(OUT_MANIFEST, "w") as fh:
            json.dump(manifest, fh, indent=1)
        print(f"wrote {OUT_MANIFEST}: {manifest['items'][0]}")
    verify(OUT_GLB)


if __name__ == "__main__":
    main()
