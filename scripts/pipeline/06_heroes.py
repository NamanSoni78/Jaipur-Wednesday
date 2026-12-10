#!/usr/bin/env python3
"""V0.11 hero landmarks — inject detailed monument geometry into the chunks.

Idempotent: hero records carry hx=1 and are stripped + re-injected each run.

  1. Fort walls: trace DEM elevation contours around Nahargarh & Jaigarh +
     the ridge connector wall (walked with a z-window), as crenellated
     thin-wall building records (tile red_sandstone, cr=1).
  2. Hawa Mahal: Overture has no footprint at the site — build the 5-tier
     pyramidal screen procedurally on the exact real coordinates.
  3. Jal Mahal: replace the wrong Overture footprint with the real 46x30 m
     base; 4 roof chhatris.
  4. Name-based monument upgrades (Nahargarh palace, City Palace, Albert
     Hall, gates): taller + red_sandstone tile + chhatris. Marked up=1 so
     hero suppression never eats an upgraded monument.
  5. Suppress generic buildings colliding with hero sites.

Chunk record fields consumed by chunkWorker.js:
  t = forced facade tile, cr = crenellated parapet, ch = chhatri count,
  hx = hero marker, mh = base raise (cm), up = upgrade marker.

Run AFTER the real pipeline:  python3 scripts/pipeline/06_heroes.py
"""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(ROOT, "scripts", "pipeline", "cache")
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
GRID = 20
CS = 400.0
WORLD = GRID * CS
N = 1024
PX = WORLD / N


def w2i(x):  # world x/z -> grid index
    return int(round((x + WORLD / 2) / PX))


def g2w(i, j):
    return i * PX - WORLD / 2 + PX / 2, j * PX - WORLD / 2 + PX / 2


def largest_blob_mask(mask):
    lbl = np.zeros_like(mask, dtype=np.int32)
    cur, best, best_size = 0, 0, 0
    for j in range(N):
        for i in range(N):
            if mask[j, i] and lbl[j, i] == 0:
                cur += 1
                q = deque([(j, i)])
                lbl[j, i] = cur
                size = 0
                while q:
                    y, x = q.popleft()
                    size += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < N and 0 <= xx < N and mask[yy, xx] and lbl[yy, xx] == 0:
                                lbl[yy, xx] = cur
                                q.append((yy, xx))
                if size > best_size:
                    best, best_size = cur, size
    return lbl == best if best else mask & False


def boundary_points(m):
    # boundary = True cells with at least one False 4-neighbor (UNION, not
    # intersection — the old version required ALL neighbors False)
    interior = m.copy()
    interior[1:, :] &= m[:-1, :]
    interior[:-1, :] &= m[1:, :]
    interior[:, 1:] &= m[:, :-1]
    interior[:, :-1] &= m[:, 1:]
    b = m & ~interior
    ys, xs = np.where(b)
    return np.stack([xs, ys], 1).astype(np.float32)


def order_ring(pts, max_pts=1400):
    if len(pts) < 4:
        return []
    from collections import defaultdict
    cell = defaultdict(list)
    K = 8
    for k, (px, py) in enumerate(pts):
        cell[(int(py // K), int(px // K))].append(k)
    used = np.zeros(len(pts), bool)
    used[0] = True
    order = [0]
    for _ in range(min(len(pts) - 1, max_pts)):
        px, py = pts[order[-1]]
        found, bd = -1, 1e18
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                for k in cell.get((int(py // K) + dy, int(px // K) + dx), ()):
                    if used[k]:
                        continue
                    d = (pts[k, 0] - px) ** 2 + (pts[k, 1] - py) ** 2
                    if d < bd:
                        bd, found = d, k
        if found < 0:
            break
        used[found] = True
        order.append(found)
    return [(int(pts[k, 0]), int(pts[k, 1])) for k in order]


def rdp(points, eps):
    if len(points) < 3:
        return points
    keep = [0, len(points) - 1]
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        dmax, idx = 0.0, -1
        pa, pb = points[a], points[b]
        for k in range(a + 1, b):
            d = abs((pb[0] - pa[0]) * (points[k][1] - pa[1]) -
                    (pb[1] - pa[1]) * (points[k][0] - pa[0]))
            if d > dmax:
                dmax, idx = d, k
        if dmax > eps and idx > 0:
            keep.append(idx)
            stack.extend([(a, idx), (idx, b)])
    return [points[k] for k in sorted(set(keep))]


def wall_record(p0, p1, width, height_m, tile="red_sandstone"):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    if L < 3:
        return None
    ux, uz = dx / L, dz / L
    nx, nz = -uz, ux
    hh = width / 2
    quad = [(p0[0] - nx * hh, p0[1] - nz * hh), (p1[0] - nx * hh, p1[1] - nz * hh),
            (p1[0] + nx * hh, p1[1] + nz * hh), (p0[0] + nx * hh, p0[1] + nz * hh)]
    return {"p": quad, "h": int(height_m * 100), "f": 2, "r": 6,
            "t": tile, "cr": 1, "hx": 1, "wall": 1}


def tower_record(cx, cz, r, h_m):
    oct_ = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4),
             cz + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    return {"p": oct_, "h": int(h_m * 100), "f": 2, "r": 6,
            "t": "red_sandstone", "cr": 1, "hx": 1}


def hawa_mahal_records(cx, cz):
    """5-tier pyramidal screen facing EAST (+x), 48 m along z, ~15 m tall."""
    out = []
    tiers = [(18.0, 4.5), (14.0, 2.6), (10.0, 2.6), (7.0, 2.6), (5.0, 2.6)]
    y = 0.0
    for k, (dep, hgt) in enumerate(tiers):
        ln = 48.0 - k * 2.0
        z0 = cz - ln / 2
        x0 = cx - dep / 2 - k * 1.2
        out.append({
            "p": [(x0, z0), (x0 + dep, z0), (x0 + dep, z0 + ln), (x0, z0 + ln)],
            "h": int(hgt * 100), "f": 1, "r": 6, "t": "red_sandstone",
            "ch": 3 if k == len(tiers) - 1 else 0, "hx": 1, "mh": int(y * 100),
        })
        y += hgt
    out.append({
        "p": [(cx - 34, cz - 22), (cx - 9, cz - 22), (cx - 9, cz + 22), (cx - 34, cz + 22)],
        "h": 700, "f": 2, "r": 6, "t": "red_sandstone", "hx": 1,
    })
    return out


def jal_mahal_records(cx, cz):
    return [{
        "p": [(cx - 15, cz - 23), (cx + 15, cz - 23), (cx + 15, cz + 23), (cx - 15, cz + 23)],
        "h": 620, "f": 1, "r": 6, "t": "red_sandstone", "ch": 4, "hx": 1,
    }]


def centroid(b, x0, z0):
    """World-meter centroid of a chunk record (p offsets are CENTIMETERS)."""
    n = len(b["p"]) // 2
    return x0 + sum(b["p"][0::2]) / n / 100.0, z0 + sum(b["p"][1::2]) / n / 100.0


def main():
    h = np.load(os.path.join(CACHE, "heightgrid_abs.npy"))
    heroes = []

    # ---- 1. Nahargarh ring wall (contour ~575 m) ----
    ii, jj = np.meshgrid(np.arange(N), np.arange(N))
    xs = ii * PX - WORLD / 2
    zs = jj * PX - WORLD / 2
    for (cx, cz, r, thr, step, tag) in [
        (-202, 468, 620, 575.0, 22.0, "nahargarh"),
        (1150, -3680, 700, 505.0, 24.0, "jaigarh"),
    ]:
        m = (h > thr) & ((xs - cx) ** 2 + (zs - cz) ** 2 <= r * r)
        m = largest_blob_mask(m)
        ring = order_ring(boundary_points(m))
        if len(ring) > 8:
            ring_w = rdp([g2w(i, j) for i, j in ring], step)
            ring_w.append(ring_w[0])
            for a, b in zip(ring_w[:-1], ring_w[1:]):
                w = wall_record(a, b, 2.8, 6.5)
                if w:
                    heroes.append(w)
            for k in range(0, len(ring_w) - 1, max(1, len(ring_w) // 6)):
                heroes.append(tower_record(*ring_w[k], 3.4, 9.0))
            print(f"{tag} wall: {len(ring_w)} pts")

    # ---- 2. ridge connector wall Nahargarh -> Jaigarh ----
    i0, i1 = w2i(-202), w2i(1150)
    j = w2i(468)  # start at the fort
    path = []
    for i in range(i0, i1 + 1, 10):  # ~78 m steps along the ridge
        lo, hi = max(0, j - 100), min(N, j + 101)  # +/- ~780 m window
        if lo >= hi:
            path.append(g2w(i, j))
            continue
        jj_ = lo + int(np.argmax(h[lo:hi, i]))
        j = lo + jj_
        path.append(g2w(i, j))
    path = rdp(path, 24.0)
    for a, b in zip(path[:-1], path[1:]):
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 4:
            heroes.append(wall_record(a, b, 2.2, 5.5))
    print(f"connector wall: {len(path)} pts")

    # ---- 3/4. Hawa Mahal + Jal Mahal ----
    heroes += hawa_mahal_records(1359.6, 1476.9)
    heroes += jal_mahal_records(1974.9, -2305.1)

    suppress = [(1359.6, 1476.9, 40), (1974.9, -2305.1, 46),
                (-202, 468, 20), (1150, -3680, 24)]

    # ---- 5. name-based upgrades (before suppression; marks up=1) ----
    import pandas as pd
    from shapely import wkb as _wkb
    df = pd.read_parquet(os.path.join(CACHE, "processed", "buildings.parquet"))
    named = df[df["nm"].notna()]
    upgrades = {
        "Nahargah Fort": dict(h=2000, ch=3), "Chandra Mahal": dict(h=2100, ch=4),
        "Mubarak Mahal": dict(h=1400, ch=2), "Diwan-i-Khas": dict(ch=2),
        "Diwan-i-Aam": dict(ch=1), "Albert Hall Museum": dict(h=1600, ch=4),
        "Chandpole": dict(h=1400, ch=2), "Ajmeri Gate": dict(h=1450, ch=2),
        "Sanganeri Gate": dict(h=1500, ch=2), "Hathroi Fort": dict(h=1600, ch=2),
    }
    up_by_chunk = {}
    for _, row in named.iterrows():
        up = upgrades.get(row["nm"])
        if not up:
            continue
        g = _wkb.loads(row["geometry"])
        c = g.centroid
        ci = int((c.x + WORLD / 2) // CS)
        cj = int((c.y + WORLD / 2) // CS)
        up_by_chunk.setdefault((ci, cj), []).append((c.x, c.y, up, row["nm"]))

    up_n = 0
    for (ci, cj), targets in up_by_chunk.items():
        f = os.path.join(CHUNKS, f"c{ci}_{cj}.json.gz")
        with gzip.open(f, "rt") as fh:
            ch = json.load(fh)
        x0, z0 = ci * CS - WORLD / 2, cj * CS - WORLD / 2
        hit = False
        for wx, wz, up, nm in targets:
            done = False
            for b in ch.get("b", []):
                if b.get("hx") or b.get("up"):
                    continue
                bx, bz = centroid(b, x0, z0)
                if (bx - wx) ** 2 + (bz - wz) ** 2 < 12 * 12:
                    if "h" in up:
                        b["h"] = up["h"]
                        b["f"] = max(1, round(up["h"] / 100 / 3.2))
                    if "ch" in up:
                        b["ch"] = up["ch"]
                    b["r"] = 6
                    b["t"] = "red_sandstone"
                    b["up"] = 1
                    hit = True
                    up_n += 1
        if hit:
            with gzip.open(f, "wt", compresslevel=6) as fh:
                json.dump(ch, fh, separators=(",", ":"))
    print(f"named monuments upgraded: {up_n}")

    # ---- 6. inject hero records + suppression ----
    n_recs = n_ch = 0
    for ci in range(GRID):
        for cj in range(GRID):
            x0, z0 = ci * CS - WORLD / 2, cj * CS - WORLD / 2
            new = []
            for rec in heroes:
                # each record belongs to exactly ONE chunk (its anchor point's
                # chunk) so adjacent chunks never emit duplicate geometry
                ax, az = rec["p"][0]
                if not (x0 <= ax < x0 + CS and z0 <= az < z0 + CS):
                    continue
                loc = dict(rec)
                loc["p"] = []
                for p in rec["p"]:
                    loc["p"] += [round((p[0] - x0) * 100), round((p[1] - z0) * 100)]
                new.append(loc)
            f = os.path.join(CHUNKS, f"c{ci}_{cj}.json.gz")
            if not os.path.exists(f):
                continue
            with gzip.open(f, "rt") as fh:
                ch = json.load(fh)
            bs = ch.get("b") or []
            bs = [b for b in bs if not b.get("hx")]  # strip old hero records
            if new:
                bs += new
                n_recs += len(new)
                n_ch += 1
            keep = []
            for b in bs:
                if b.get("up") or b.get("hx"):
                    # upgraded monuments and hero records never suppressed
                    keep.append(b)
                    continue
                bx, bz = centroid(b, x0, z0)
                dead = any((bx - sx) ** 2 + (bz - sz) ** 2 < rr * rr
                           for sx, sz, rr in suppress)
                if not dead:
                    keep.append(b)
            ch["b"] = keep
            with gzip.open(f, "wt", compresslevel=6) as fh:
                json.dump(ch, fh, separators=(",", ":"))
    print(f"hero records injected: {n_recs} across {n_ch} chunks")
    print("HEROES DONE")


if __name__ == "__main__":
    main()
