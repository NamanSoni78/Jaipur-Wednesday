#!/usr/bin/env python3
"""a2_shore_probe.py — W2 mission 4 design probe: Man Sagar west shore.

Assembles the 9 Man Sagar `wa` polygons (lvl 2644 cm = abs 412.47 m) in
world coords, then per z-slice (8 m) finds:
  - the westmost water boundary x  (ray-sample point-in-poly union)
  - the terrain = 412.47 m contour x (visual waterline, from DEM)
  - terrain heights at the boundary and at +4/+9/+15 m inland (east)
  - nearest building footprint distance inland (ghat skip logic)

Also probes the lake's north tip (the c15_1/c15_2 bight at x 2295-2400,
z -3368..-3200) with x-slices.

Output: research/qa/areas/a2-shore-probe.json (design input for
a2_shore.py) + a printed table.

Usage: python3 a2_shore_probe.py
"""
from __future__ import annotations

import json
import os
import sys

import a2_common as C

# the 9 Man Sagar chunks (analysis: lvl 26.44 m everywhere; c12_2 is a
# different pond at 49.61 m — excluded)
LAKE_CHUNKS = ("c14_2", "c14_3", "c14_4", "c15_1", "c15_2", "c15_3",
               "c15_4", "c16_2", "c17_3")
WL_REL = 26.44           # water plane, meters relative to min terrain
                           # (height_at() frame; = abs 412.47 m)
Z0, Z1, DZ = -3380.0, -2040.0, 8.0   # west-shore z-slice sweep
X_MIN, X_MAX, DX = 1560.0, 2920.0, 2.0  # ray-sample sweep for water


def load_lake_polys():
    polys = []
    for cid in LAKE_CHUNKS:
        d = C.load_chunk(cid)
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        for w in d.get("wa", []):
            if abs(w["lvl"] - 2644) > 5:      # cm tolerance
                continue
            p = w["p"]
            pts = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0)
                   for k in range(0, len(p), 2)]
            polys.append(pts)
    return polys


def inside_any(polys, x, z):
    return any(C.point_in_poly(x, z, poly) for poly in polys)


def westmost_water_x(polys, z):
    """westmost x where (x, z) is inside the lake union, else None."""
    x = X_MIN
    while x <= X_MAX:
        if inside_any(polys, x, z):
            return x
        x += DX
    return None


def terrain_contour_x(z, x_lo, x_hi, target):
    """westmost x in [x_lo, x_hi] where terrain crosses target (descend
    from the high inland side to the water)."""
    x = x_lo
    prev = C.height_at(x, z)
    while x <= x_hi:
        x += DX
        h = C.height_at(x, z)
        if prev >= target >= h:
            # linear interp crossing
            t = (prev - target) / max(prev - h, 1e-6)
            return x - DX + DX * t
        prev = h
    return None


def buildings_near(cid_list, x, z, reach=30.0):
    """nearest distance from (x,z) to any building footprint edge in the
    given chunks (world m; None if none within reach)."""
    best = None
    for cid in cid_list:
        d = C.load_chunk(cid)
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        for b in d.get("b", []):
            if b.get("hx") or b.get("up"):
                continue
            pts = C.rec_world(b, x0, z0)
            n = len(pts)
            for k in range(n):
                a = pts[k]
                bb = pts[(k + 1) % n]
                dd = C.seg_dist(x, z, a[0], a[1], bb[0], bb[1])
                if best is None or dd < best:
                    best = dd
    return best


def main():
    polys = load_lake_polys()
    shore = []
    z = Z0
    while z <= Z1:
        wx = westmost_water_x(polys, z)
        if wx is None:
            z += DZ
            continue
        tx = terrain_contour_x(z, wx - 40.0, wx + 40.0, WL_REL)
        h_wl = C.height_at(wx, z)
        # bank is WEST of waX on the west shore (lake interior is east):
        # inland offsets are wx - off, not wx + off
        h_in = [C.height_at(wx - off, z) for off in (4.0, 9.0, 15.0)]
        shore.append({
            "z": round(z, 1),
            "waX": round(wx, 1),
            "terrainX": None if tx is None else round(tx, 1),
            "hWa": round(h_wl, 2),
            "hIn4": round(h_in[0], 2), "hIn9": round(h_in[1], 2),
            "hIn15": round(h_in[2], 2),
        })
        z += DZ

    # north tip probe: for x-slices find the northmost water z
    tip = []
    x = 2280.0
    while x <= 2460.0:
        z = -3400.0
        north = None
        while z <= -3150.0:
            if inside_any(polys, x, z):
                north = z
                break
            z += 2.0
        if north is not None:
            tip.append({"x": round(x, 1), "zNorth": round(north, 1),
                        "h": round(C.height_at(x, north), 2)})
        x += 8.0

    # building proximity along the west shore (sample 10 m INLAND = west)
    near = []
    for s in shore:
        if -3200 <= s["z"] < -2800:
            cids = ("c14_2", "c15_2")
        elif -2800 <= s["z"] < -2400:
            cids = ("c14_3", "c15_3")
        else:
            cids = ("c14_4", "c15_4")
        bd = buildings_near(cids, s["waX"] - 10.0, s["z"])
        near.append(None if bd is None else round(bd, 1))

    # arm south-shore probe (c16_2 lobe): for x-slices find the southernmost
    # water z in the band -3200..-3000 (the lobe's south boundary)
    arm = []
    x = 2380.0
    while x <= 2620.0:
        zs = -3000.0
        south = None
        while zs >= -3200.0:
            if inside_any(polys, x, zs):
                south = zs
                break
            zs -= 2.0
        if south is not None:
            arm.append({"x": round(x, 1), "zSouth": round(south, 1),
                        "h": round(C.height_at(x, south), 2)})
        x += 8.0

    out = {"waterLevelRelM": WL_REL, "westShore": shore,
           "northTip": tip, "armSouth": arm, "buildingDistIn10m": near}
    path = os.path.join(C.ROOT, "research", "qa", "areas",
                        "a2-shore-probe.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)

    print(f"{'z':>7} {'waX':>7} {'terrX':>7} {'h@wl':>6} {'h+4':>6} "
          f"{'h+9':>6} {'h+15':>6} {'bldD':>6}")
    for s, bd in zip(shore, near):
        print(f"{s['z']:>7.0f} {s['waX']:>7.1f} "
              f"{(s['terrainX'] or float('nan')):>7.1f} {s['hWa']:>6.2f} "
              f"{s['hIn4']:>6.2f} {s['hIn9']:>6.2f} {s['hIn15']:>6.2f} "
              f"{(bd if bd is not None else -1):>6.1f}")
    print(f"\nnorth tip (x, northmost water z, terrain there):")
    for t in tip:
        print(f"  x={t['x']:.0f} z={t['zNorth']:.0f} h={t['h']:.2f}")
    print(f"\narm south shore (x, southernmost water z, terrain there):")
    for t in arm:
        print(f"  x={t['x']:.0f} z={t['zSouth']:.0f} h={t['h']:.2f}")
    print(f"\nwrote {path} ({len(shore)} shore slices, {len(tip)} tip, "
          f"{len(arm)} arm slices)")


if __name__ == "__main__":
    main()
