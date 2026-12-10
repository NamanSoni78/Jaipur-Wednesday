#!/usr/bin/env python3
"""shapes.py — shared rooftop sub-builders (tanks, stands, buckets, dishes...)
used by family modules AND kit composition."""
from __future__ import annotations

import sys
from typing import Any, Dict, List, Optional

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import R, m_plastic, m_steel_galv, m_rust, tank_profile, pot_profile

# Sintex-style real product dims (Ø × H):
#   500L  = 0.87 x 1.07 | 750L slim = 0.75 x 1.45 | 1000L = 1.12 x 1.22 (gold sample)
#   2000L = 1.32 x 1.68 | horizontal 750 = Ø0.76 x 1.6L | horizontal 1000 = Ø0.90 x 2.1L
TANK_DIMS = {
    "500": (0.435, 1.07),
    "750slim": (0.375, 1.45),
    "1000": (0.56, 1.22),
    "2000": (0.66, 1.68),
}

# real palette of Indian rooftop tanks
TANK_COLORS = ["black", "green", "blue", "white", "yellow", "maroon"]
TANK_HEX = ["#26282a", "#2e5e3a", "#3a5f7d", "#d8d6ce", "#d8c22e", "#7a2e2e"]


def add_vertical_tank(r: R, x: float, z: float, size: str = "1000",
                      mat: int | None = None, seg: int = 10,
                      label: bool = False, lid_open: bool = False,
                      mat_lid: int | None = None) -> int:
    """Adds a Sintex-style vertical loft tank at (x, z) on y=0. Returns mat idx.
    Body = 9-point lathe profile (base bead/belly/shoulder/neck), lid = small
    lathe, overflow stub on the shoulder."""
    rr, h = TANK_DIMS[size]
    if mat is None:
        mat = r.mat(m_plastic("rooftop/plastic_tank_a", "#26282a", 0.55))
    if mat_lid is None:
        mat_lid = mat
    r.lathe(tank_profile(rr, h), [x, 0, z], mat, seg=seg)
    neck = max(0.20, rr * 0.42)
    if lid_open:
        # lid leaned against tank side
        r.cyl(neck, neck, 0.04, [x + rr + neck * 0.4, h * 0.12, z], mat_lid, seg=8, rot=[90, 0, 60])
    else:
        r.lathe([[0.0, 0.0], [neck, 0.002], [neck * 0.94, 0.05], [0.0, 0.06]],
                 [x, h - 0.02, z], mat_lid, seg=6)
    # overflow stub on shoulder
    r.cyl(0.018, 0.018, 0.22, [x + rr * 0.62, h * 0.82, z + rr * 0.62], mat_lid,
          seg=4, rot=[90, 45, 0])
    if label:
        ml = r.mat({"tex": "rooftop/tank_label_a", "color": "#ffffff",
                    "roughness": 0.6, "metalness": 0.0})
        r.plane(0.34, 0.24, [x, h * 0.45, z + rr * 0.97], ml)
    return mat


def add_stand_4leg(r: R, cx: float, cz: float, w: float, d: float, h: float,
                   mat: int | None = None, braces: bool = True) -> int:
    """Welded angle-iron 4-leg stand (legs + top frame + optional knee braces)."""
    if mat is None:
        mat = r.mat(m_rust())
    t = 0.05
    for sx in (-1, 1):
        for sz in (-1, 1):
            r.box(t, h, t, [cx + sx * w / 2, h / 2, cz + sz * d / 2], mat)
    r.box(w + t, t, t, [cx, h - t / 2, cz - d / 2], mat)
    r.box(w + t, t, t, [cx, h - t / 2, cz + d / 2], mat)
    r.box(t, t, d + t, [cx - w / 2, h - t / 2, cz], mat)
    r.box(t, t, d + t, [cx + w / 2, h - t / 2, cz], mat)
    if braces:  # diagonal knee braces (visual approximation: slanted struts)
        for sx in (-1, 1):
            r.box(0.04, h * 0.5, 0.04, [cx + sx * w / 2 * 0.8, h * 0.55, cz], mat, rot=[0, 0, -12 * sx])
    return mat


def add_stand_3leg(r: R, cx: float, cz: float, rad: float, h: float,
                   mat: int | None = None) -> int:
    """Tripod stand (3 legs + ring)."""
    if mat is None:
        mat = r.mat(m_rust())
    import math as _m
    for i in range(3):
        a = _m.radians(120 * i + 30)
        lx = cx + rad * _m.cos(a)
        lz = cz + rad * _m.sin(a)
        r.box(0.05, h, 0.05, [lx, h / 2, lz], mat)
    r.cyl(rad * 0.95, rad * 0.95, 0.05, [cx, h - 0.03, cz], mat, seg=6)  # ring
    return mat


def add_bucket(r: R, x: float, z: float, mat: int | None = None,
               scale: float = 1.0, tipped: bool = False) -> int:
    """15L plastic balti (Ø0.31 x 0.33) with rim + handle."""
    if mat is None:
        mat = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
    rr = 0.155 * scale
    h = 0.33 * scale
    if tipped:
        r.lathe([[0, 0], [rr * 0.8, 0.002], [rr, h * 0.9], [rr * 1.02, h], [0.0, h + 0.001]],
                [x, 0.1, z], mat, seg=8, rot=[90, 0, 0])
    else:
        r.lathe([[0, 0], [rr * 0.82, 0.002], [rr, h * 0.92], [rr * 1.03, h], [0.0, h + 0.001]],
                [x, 0, z], mat, seg=8)
    # wire handle
    r.tube([[x - rr, h * 0.6, z], [x, h * 1.25, z], [x + rr, h * 0.6, z]], 0.006, mat, seg=3)
    return mat


def add_mug(r: R, x: float, z: float, y: float, mat: int | None = None) -> int:
    """Steel lota/mug (Ø0.1 x 0.12) with handle."""
    if mat is None:
        mat = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    r.lathe([[0, 0], [0.05, 0.002], [0.052, 0.11], [0.056, 0.12], [0.0, 0.121]], [x, y, z], mat, seg=8)
    r.tube([[x + 0.055, y + 0.02, z], [x + 0.07, y + 0.06, z]], 0.005, mat, seg=3)
    return mat


def add_pipe_run(r: R, pts: List[List[float]], r_out: float, mat: int | None = None,
                 seg: int = 6) -> int:
    """GI/CNC pipe run through elbow joints (one tube per straight segment)."""
    if mat is None:
        mat = r.mat(m_steel_galv())
    for i in range(len(pts) - 1):
        r.tube([pts[i], pts[i + 1]], r_out, mat, seg=seg)
    # joint balls at elbows
    for p in pts[1:-1]:
        r.sphere(r_out * 1.25, p, mat, seg=5)
    return mat


def add_tank_lod1_body(r: R, x: float, z: float, size: str, mat: int,
                        stand_box: bool = False, stand_w: float = 0.9,
                        stand_h: float = 0.3, stand_mat: int = 0) -> None:
    """LOD1 simplification of a vertical tank (fewer profile points + 6 seg)."""
    rr, h = TANK_DIMS[size]
    r.lathe([[0, 0], [rr, 0.002], [rr * 0.99, h * 0.4], [rr * 0.965, h * 0.6],
             [max(0.2, rr * 0.6), h * 0.95], [0, h]], [x, 0, z], mat, seg=6)
    r.cone(max(0.2, rr * 0.42), 0.05, [x, h + 0.02, z], mat, seg=6)
    if stand_box:
        r.box(stand_w, stand_h, stand_w, [x, stand_h / 2, z], stand_mat)


def add_tank_lod2_body(r: R, x: float, z: float, size: str, mat: int,
                       stand_box: bool = False, stand_w: float = 0.9,
                       stand_h: float = 0.3, stand_mat: int = 0) -> None:
    rr, h = TANK_DIMS[size]
    r.cyl(rr, rr * 0.96, h, [x, h / 2, z], mat, seg=6)
    r.cyl(max(0.2, rr * 0.42), max(0.2, rr * 0.42), 0.05, [x, h + 0.02, z], mat, seg=5)
    if stand_box:
        r.box(stand_w, stand_h, stand_w, [x, stand_h / 2, z], stand_mat)
