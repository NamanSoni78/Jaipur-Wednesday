#!/usr/bin/env python3
"""a10_props.py — W10 props rebuild for area a10 (runs AFTER a10_rules.json).

1. TANKS (tk): the rules raised thousands of buildings; old tk entries carry
   stale building-top cm (BUG-0030: tanks would float mid-facade). Rebuild
   every chunk's tk array from the FINAL heights:
     - f >= 4 slabs: 65% chance (work order: tanks on >= 60% of slab roofs)
     - f == 3: 45%; f == 2: 25%
     - position: centroid + seeded jitter within bbox shrunk 1.5 m, must be
       strictly inside the footprint polygon (up to 8 tries, point-in-poly)
     - z = building h cm (worker: tankY = heightAt - 0.4 + h)
     - cap 240/chunk (spec cap 80 exceeded BY DESIGN for this dense area -
       tanks are ring-1-only and one InstancedMesh per chunk; documented in
       w10-analysis.md 2.9 and w10-report.md)
2. TREES (tr): the area shipped with 103 trees across 21 chunks.
     - park zones (zn t=0): 1 broadleaf per 250 m2 of polygon area
     - Anandpuri Park landmark (1917.8, 3721.3): circle r=55 m, 1/200 m2
     - class-4 avenues (Moti Doongri Rd, Sanjay Bazaar, ...): every 30 m,
       45% chance per side, offset w/2+5.5 m, 85% broadleaf / 15% palm
     - merged with existing tr (deduped), cap 400/chunk
3. Streetlights (sl): untouched.

Idempotent: re-running after a fresh rules application reproduces the same
arrays (all randomness is worker-style mulberry32 seeded from position).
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
CAP_TR = 400
CAP_TK = 240
ANANDPURI = (1917.8, 3721.3, 55.0)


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


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def ring_area_pts(pts):
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def point_in_poly(px, pz, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def seg_pt(t, ax, az, bx, bz):
    return ax + (bx - ax) * t, az + (bz - az) * t


def main():
    areas = json.load(open(os.path.join(ROOT, "public", "world", "areas.json")))
    a10 = next(a for a in areas["areas"] if a["id"] == "a10")
    tanks_total = trees_total = 0
    slab_total = slab_tanked = 0
    for cid in sorted(a10["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2

        # ---------------- tanks rebuild ----------------
        # Slab-first priority: f>=4 roofs get their tanks before the f3/f2
        # tiers so the 240/chunk cap never starves the signature slab roofs.
        candidates = []  # (tier, lx, lz, h_cm)
        for b in ch.get("b", []):
            p = b.get("p")
            if not p or len(p) < 6:
                continue
            h_cm = b.get("h", 200)
            f = b.get("f") or max(1, round(h_cm / 100 / 3.2))
            tier = 0 if f >= 4 else (1 if f == 3 else 2)
            chance = (0.65, 0.45, 0.25)[tier]
            n = len(p) // 2
            cx = sum(p[0::2]) / n
            cz = sum(p[1::2]) / n
            seed = round((x0 + cx / 100.0) * 100 + (z0 + cz / 100.0) * 100)
            rnd = mulberry32(seed)
            if f >= 4:
                slab_total += 1
            if rnd() > chance:
                continue
            poly = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0)
                    for k in range(0, len(p), 2)]
            xs = [q[0] for q in poly]
            zs = [q[1] for q in poly]
            pad = 1.6
            bx0, bx1 = min(xs) + pad, max(xs) - pad
            bz0, bz1 = min(zs) + pad, max(zs) - pad
            px = pz = None
            for _try in range(8):
                tx = bx0 + rnd() * (bx1 - bx0) if bx1 > bx0 else x0 + cx / 100.0
                tz = bz0 + rnd() * (bz1 - bz0) if bz1 > bz0 else z0 + cz / 100.0
                if point_in_poly(tx, tz, poly):
                    px, pz = tx, tz
                    break
            if px is None:
                continue
            candidates.append((tier, int(round((px - x0) * 100)),
                                int(round((pz - z0) * 100)), int(h_cm)))
        candidates.sort(key=lambda c: c[0])          # slabs (tier 0) first
        tk = []
        for tier, lx, lz, h_cm in candidates:
            if len(tk) >= CAP_TK:
                break
            if tier == 0:
                slab_tanked += 1
            tk.append([lx, lz, h_cm])
        ch["tk"] = tk
        tanks_total += len(tk)

        # ---------------- trees ----------------
        existing = {(t[0], t[1]) for t in ch.get("tr", [])}
        tr = [list(t) for t in ch.get("tr", [])]
        added = 0

        def add_tree(wx, wz, rnd, scale_lo=80, scale_hi=130, kind=0):
            nonlocal added
            lx, lz = int(round((wx - x0) * 100)), int(round((wz - z0) * 100))
            if (lx, lz) in existing or len(tr) >= CAP_TR:
                return
            existing.add((lx, lz))
            tr.append([lx, lz, int(scale_lo + rnd() * (scale_hi - scale_lo)), kind])
            added += 1

        # park zones: 1 broadleaf / 250 m2
        for z in ch.get("zn", []):
            if z.get("t") != 0:
                continue
            poly = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                    for k in range(0, len(z["p"]), 2)]
            if len(poly) < 3:
                continue
            area = ring_area_pts(poly)
            n_t = int(area / 250.0)
            xs = [q[0] for q in poly]
            zs = [q[1] for q in poly]
            rnd = mulberry32(round(xs[0] * 100 + zs[0] * 100 + 7))
            for k in range(n_t):
                tx = min(xs) + rnd() * (max(xs) - min(xs))
                tz = min(zs) + rnd() * (max(zs) - min(zs))
                if point_in_poly(tx, tz, poly):
                    add_tree(tx, tz, rnd)

        # Anandpuri Park circle
        ax_, az_, ar = ANANDPURI
        if (x0 <= ax_ + ar and x0 + CS >= ax_ - ar
                and z0 <= az_ + ar and z0 + CS >= az_ - ar):
            rnd = mulberry32(round(ax_ * 100 + az_ * 100))
            n_t = int(3.14159 * ar * ar / 200.0)
            for k in range(n_t):
                ang = rnd() * 2 * math.pi
                rr = math.sqrt(rnd()) * ar
                add_tree(ax_ + math.cos(ang) * rr, az_ + math.sin(ang) * rr, rnd)

        # class-4 avenue trees
        for rd in ch.get("rd", []):
            if rd.get("cl") != 4:
                continue
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            if len(pts) < 2:
                continue
            wM = (rd.get("w", 500)) / 100.0
            off = wM / 2 + 5.5
            rnd = mulberry32(round(pts[0][0] * 100 + pts[0][1] * 100 + 31))
            # walk the polyline every 30 m, alternate sides
            dist = 0.0
            k = 0
            side = 1.0
            while k < len(pts) - 1:
                (axp, azp), (bxp, bzp) = pts[k], pts[k + 1]
                seg_len = math.hypot(bxp - axp, bzp - azp)
                if seg_len < 1e-6:
                    k += 1
                    continue
                while dist <= seg_len:
                    tx, tz = seg_pt(dist / seg_len, axp, azp, bxp, bzp)
                    dx, dz = (bxp - axp) / seg_len, (bzp - azp) / seg_len
                    nx, nz = -dz, dx
                    if rnd() < 0.45:
                        add_tree(tx + nx * off * side, tz + nz * off * side, rnd,
                                 kind=1 if rnd() < 0.15 else 0)
                    side = -side
                    dist += 30.0
                dist -= seg_len
                k += 1
        ch["tr"] = tr
        trees_total += added

        save_chunk(cid, ch)
        print(f"  {cid}: tk={len(tk):3d}  tr={len(tr):3d} (+{added})")
    print(f"\nTOTAL tanks: {tanks_total} (slab roofs tanked: "
          f"{100 * slab_tanked / max(1, slab_total):.1f}% of {slab_total} slabs)")
    print(f"TOTAL trees added: {trees_total}")


if __name__ == "__main__":
    main()
