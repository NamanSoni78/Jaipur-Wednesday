#!/usr/bin/env python3
"""a4_glb.py — minimal GLB 2.0 writer + procedural mesh builders for W4 heroes
(white-marble chhatris for Gaitor, Nagara shikhara for Govind Dev Ji).

Pure stdlib. Produces triangle meshes with smooth (lathe) or flat (prism)
normals, multiple materials per file.

Usage: imported by a4_heroes.py (see that file for the placement manifest).
"""
from __future__ import annotations

import json
import math
import struct


# ---------------------------------------------------------------- mesh core

class Part:
    """One primitive = one material."""

    def __init__(self, mat: int):
        self.mat = mat
        self.pos: list[float] = []
        self.nor: list[float] = []
        self.idx: list[int] = []

    def vcount(self):
        return len(self.pos) // 3

    def tri_count(self):
        return len(self.idx) // 3

    def quad(self, ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz, nx, ny, nz):
        """Two triangles A-C-B, A-D-C (CCW when the flat normal faces the
        viewer) — winding matches the provided normal."""
        i = self.vcount()
        self.pos += [ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz]
        for _ in range(4):
            self.nor += [nx, ny, nz]
        self.idx += [i, i + 2, i + 1, i, i + 3, i + 2]


def _push_lathe_ring(part: Part, profile, ring_idx, seg, smooth_normals):
    """Add one ring of vertices from a profile point; return base index."""


def lathe(part: Part, profile, seg, cap_bottom=False, cap_top=False):
    """Revolve profile [(r, y), ...] (bottom->top, r may hit 0) around Y.

    Smooth normals derived from the profile tangent. Rings share vertices via
    the idx list (welded per ring column). cap_* close the ends if r > 0.
    """
    n_pf = len(profile)
    base = part.vcount()
    # compute per-profile-point tangents (central differences)
    tang = []
    for i in range(n_pf):
        i0 = max(0, i - 1)
        i1 = min(n_pf - 1, i + 1)
        dr = profile[i1][0] - profile[i0][0]
        dy = profile[i1][1] - profile[i0][1]
        L = math.hypot(dr, dy) or 1.0
        # outward normal of the surface (dr, dy) rotated: (dy, -dr)
        tang.append((dy / L, -dr / L))
    for i, (r, y) in enumerate(profile):
        for s in range(seg):
            a = 2.0 * math.pi * s / seg
            nx0, ny0 = tang[i]
            nx = nx0 * math.cos(a)
            nz = nx0 * math.sin(a)
            part.pos.append(r * math.cos(a))
            part.pos.append(y)
            part.pos.append(r * math.sin(a))
            part.nor += [nx, ny0, nz]
    for i in range(n_pf - 1):
        for s in range(seg):
            s1 = (s + 1) % seg
            a = base + i * seg + s
            b = base + i * seg + s1
            c = base + (i + 1) * seg + s1
            d = base + (i + 1) * seg + s
            # CCW seen from outside (matches the outward smooth normals)
            part.idx += [a, c, b, a, d, c]
    # caps (flat, fan) — normals straight down/up
    if cap_bottom and profile[0][0] > 1e-6:
        ci = part.vcount()
        part.pos += [0.0, profile[0][1], 0.0]
        part.nor += [0.0, -1.0, 0.0]
        for s in range(seg):
            a = 2.0 * math.pi * s / seg
            part.pos.append(profile[0][0] * math.cos(a))
            part.pos.append(profile[0][1])
            part.pos.append(profile[0][0] * math.sin(a))
            part.nor += [0.0, -1.0, 0.0]
        for s in range(seg):
            s1 = (s + 1) % seg
            part.idx += [ci, ci + 1 + s, ci + 1 + s1]
    if cap_top and profile[-1][0] > 1e-6:
        ci = part.vcount()
        part.pos += [0.0, profile[-1][1], 0.0]
        part.nor += [0.0, 1.0, 0.0]
        for s in range(seg):
            a = 2.0 * math.pi * s / seg
            part.pos.append(profile[-1][0] * math.cos(a))
            part.pos.append(profile[-1][1])
            part.pos.append(profile[-1][0] * math.sin(a))
            part.nor += [0.0, 1.0, 0.0]
        for s in range(seg):
            s1 = (s + 1) % seg
            part.idx += [ci, ci + 1 + s1, ci + 1 + s]


def prism(part: Part, poly, y0, y1, n_up=None, cap_bottom=False, cap_top=True):
    """Extrude a CCW polygon [(x, z), ...] between y0 and y1 with flat side
    normals; top cap fan (flat up)."""
    n = len(poly)
    # side walls
    for i in range(n):
        j = (i + 1) % n
        ax, az = poly[i]
        bx, bz = poly[j]
        ex, ez = bx - ax, bz - az
        L = math.hypot(ex, ez) or 1.0
        nx, nz = ez / L, -ex / L  # outward for CCW
        part.quad(ax, y0, az, bx, y0, bz, bx, y1, bz, ax, y1, az, nx, 0, nz)
    if cap_top:
        ci = part.vcount()
        cx = sum(p[0] for p in poly) / n
        cz = sum(p[1] for p in poly) / n
        part.pos += [cx, y1, cz]
        part.nor += [0.0, 1.0, 0.0]
        for (x, z) in poly:
            part.pos += [x, y1, z]
            part.nor += [0.0, 1.0, 0.0]
        for i in range(n):
            j = (i + 1) % n
            part.idx += [ci, ci + 1 + j, ci + 1 + i]
    if cap_bottom:
        ci = part.vcount()
        cx = sum(p[0] for p in poly) / n
        cz = sum(p[1] for p in poly) / n
        part.pos += [cx, y0, cz]
        part.nor += [0.0, -1.0, 0.0]
        for (x, z) in poly:
            part.pos += [x, y0, z]
            part.nor += [0.0, -1.0, 0.0]
        for i in range(n):
            j = (i + 1) % n
            part.idx += [ci, ci + 1 + i, ci + 1 + j]


def regular_poly(r, sides, rot=0.0):
    """CCW regular polygon (x, z) around origin."""
    return [(r * math.cos(rot + 2.0 * math.pi * k / sides),
             r * math.sin(rot + 2.0 * math.pi * k / sides)) for k in range(sides)]


def cylinder(part: Part, r0, r1, y0, y1, seg, cap_bottom=False, cap_top=False):
    lathe(part, [(r0, y0), (r1, y1)], seg, cap_bottom, cap_top)


def sphere(part: Part, r, cy, seg=16, rings=8, squash_y=1.0):
    prof = []
    for i in range(rings + 1):
        t = math.pi * i / rings
        prof.append((r * math.sin(t), cy + r * squash_y * math.cos(t)))
    lathe(part, prof, seg)


# ---------------------------------------------------------------- GLB writer

def write_glb(path, parts, materials):
    """parts: [Part]; materials: [{baseColor:[r,g,b,a], metallic, roughness}]"""
    # build binary payload: positions (f32), normals (f32), indices (u16 or u32)
    views = []   # (buffer_offset, length)
    accessors = []
    blob = bytearray()
    mesh_prims = []

    def add_view(data: bytes):
        off = len(blob)
        blob.extend(data)
        while len(blob) % 4:
            blob.append(0)
        return off, len(data)

    for p in parts:
        n_v = p.vcount()
        # indices
        big = n_v > 65535 or max(p.idx, default=0) > 65535
        fmt = "I" if big else "H"
        off, ln = add_view(struct.pack(f"<{len(p.idx)}{fmt}", *p.idx))
        views.append((off, ln))
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": len(views) - 1,
            "componentType": 5125 if big else 5123,
            "count": len(p.idx),
            "type": "SCALAR",
            "min": [min(p.idx)],
            "max": [max(p.idx)],
        })
        # positions
        off, ln = add_view(struct.pack(f"<{len(p.pos)}f", *p.pos))
        views.append((off, ln))
        acc_pos = len(accessors)
        xs = p.pos[0::3]
        ys = p.pos[1::3]
        zs = p.pos[2::3]
        accessors.append({
            "bufferView": len(views) - 1,
            "componentType": 5126,
            "count": n_v,
            "type": "VEC3",
            "min": [min(xs), min(ys), min(zs)],
            "max": [max(xs), max(ys), max(zs)],
        })
        # normals
        off, ln = add_view(struct.pack(f"<{len(p.nor)}f", *p.nor))
        views.append((off, ln))
        acc_nor = len(accessors)
        accessors.append({
            "bufferView": len(views) - 1,
            "componentType": 5126,
            "count": n_v,
            "type": "VEC3",
        })
        mesh_prims.append({
            "attributes": {"POSITION": acc_pos, "NORMAL": acc_nor},
            "indices": acc_idx,
            "material": p.mat,
        })

    gltf = {
        "asset": {"version": "2.0", "generator": "jaipur-wednesday a4 pipeline"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "hero"}],
        "meshes": [{"primitives": mesh_prims}],
        "materials": [
            {
                "name": m.get("name", f"mat{i}"),
                "pbrMetallicRoughness": {
                    "baseColorFactor": m["baseColor"],
                    "metallicFactor": m.get("metallic", 0.0),
                    "roughnessFactor": m.get("roughness", 0.6),
                },
                "doubleSided": m.get("doubleSided", False),
            }
            for i, m in enumerate(materials)
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": off, "byteLength": ln} for (off, ln) in views
        ],
        "accessors": accessors,
        "buffers": [{"byteLength": len(blob)}],
    }

    js = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(js) % 4:
        js += b" "
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, total))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A))
        fh.write(js)
        fh.write(struct.pack("<II", len(blob), 0x004E4942))
        fh.write(bytes(blob))
    tris = sum(p.tri_count() for p in parts)
    return {"path": path, "bytes": total, "tris": tris}
