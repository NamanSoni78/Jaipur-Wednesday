#!/usr/bin/env python3
"""a4_props.py — W4 props enrichment for area a4 (streetlife layer).

1. Mohalla neem rows: broadleaf street trees along cl 5/6/7 lanes in the
   dense west chunks that are currently barren (c10_12 has 775 buildings and
   ZERO trees).
2. Palm pairs at temple gates: Govind Dev Ji forecourt, Shiva Temple,
   Ishwar Singh Ji Chatri, Gaitor east approach.
3. Gaitor enclosure garden trees (broadleaf scatter, platform-avoiding).
4. Pondrik Park: park zone + tree fill.
5. Corridor streetlight gap-fill: densify Amer Road / Moti Katla Bazaar /
   New Rambah / Brahmpuri Road to ~21 m spacing (cap-aware, no duplicates).
6. Rooftop tank regeneration for ALL 25 chunks — heights were retuned by
   a4_rules.json, so pipeline-era tk heights no longer match the roofs.
   Same recipe as SPEC-WORLD-DATA §5 (55% west / 60% concrete-infill east),
   deterministic per-building seed, cap 80/chunk.

Run order: AFTER a4_rules.json, a4_heroes.py, a4_circle.py.
Deterministic; safe to re-run (tk fully regenerated, trees/lights only added
where spacing checks pass against the current arrays).
"""
from __future__ import annotations

import gzip
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
CS, WORLD = 400.0, 8000.0

AREA_CHUNKS = [f"c{i}_{j}" for i in range(10, 15) for j in range(8, 13)]
MOHALLA_TREE_CHUNKS = ["c10_11", "c10_12", "c11_9", "c11_10", "c11_11",
                       "c11_12", "c12_9", "c12_10", "c12_11"]
CORRIDOR_NAMES = {"amer road", "moti katla bazaar", "new rambah road", "brahmpuri road"}


def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def origin(cid):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    return i * CS - WORLD / 2, j * CS - WORLD / 2


def bpolys_world(ch, ox, oz):
    """Building footprints in world meters (for containment checks)."""
    out = []
    for b in ch.get("b", []):
        p = b.get("p", [])
        if len(p) >= 6:
            out.append([(ox + p[k] / 100.0, oz + p[k + 1] / 100.0)
                        for k in range(0, len(p), 2)])
    return out


def point_in_poly(px, pz, poly):
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def edge_dist(px, pz, poly):
    best = 1e9
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dz * dz
        t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
        best = min(best, math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz)))
    return best


def blocked(px, pz, polys, water, buffer_m=1.0):
    """inside a building footprint, within buffer of one, or inside water?"""
    for poly in polys:
        if point_in_poly(px, pz, poly):
            return True
        if edge_dist(px, pz, poly) < buffer_m:
            return True
    for poly in water:
        if point_in_poly(px, pz, poly):
            return True
    return False


def roads_world(ch, ox, oz):
    out = []
    for rd in ch.get("rd", []):
        pts = [(ox + rd["pts"][k] / 100.0, oz + rd["pts"][k + 1] / 100.0)
               for k in range(0, len(rd["pts"]), 2)]
        if len(pts) >= 2:
            out.append((pts, (rd.get("w", 500)) / 100.0, rd.get("cl", 0),
                        (rd.get("nm") or "").lower()))
    return out


def seg_dist(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
    return math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz))


def local_int(ox, oz, x, z):
    lx, lz = int(round((x - ox) * 100)), int(round((z - oz) * 100))
    if not (0 <= lx < 40000 and 0 <= lz < 40000):
        return None
    return lx, lz


# ------------------------------------------------------------------ trees

def add_mohalla_rows(cid, stats):
    ch = load(cid)
    ox, oz = origin(cid)
    polys = bpolys_world(ch, ox, oz)
    water = [[(ox + w["p"][k] / 100.0, oz + w["p"][k + 1] / 100.0)
              for k in range(0, len(w["p"]), 2)] for w in ch.get("wa", [])]
    tr = ch.get("tr", [])
    tr_w = [(ox + t[0] / 100.0, oz + t[1] / 100.0) for t in tr]
    rds = roads_world(ch, ox, oz)
    rng = random.Random(f"a4-rows-{cid}")
    added = 0
    for pts, w, cl, nm in rds:
        if cl not in (5, 6, 7):
            continue
        # walk arclength
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 8:
                continue
            ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, nz = uz, -ux
            d = 0.0
            side = 1
            while d < L:
                d += 17.0 + rng.random() * 8.0
                if d >= L:
                    break
                if rng.random() > 0.42:
                    side = -side
                    continue
                off = w / 2 + 3.6 + rng.random() * 1.6
                px = a[0] + ux * d + nx * off * side
                pz = a[1] + uz * d + nz * off * side
                if blocked(px, pz, polys, water):
                    side = -side
                    continue
                if any(math.hypot(px - tx, pz - tz) < 5.5 for (tx, tz) in tr_w):
                    continue
                ll = local_int(ox, oz, px, pz)
                if not ll:
                    continue
                if len(tr) >= 400:
                    break
                tr.append([ll[0], ll[1], 85 + int(rng.random() * 40), 0])
                tr_w.append((px, pz))
                added += 1
                side = -side
        if len(tr) >= 400:
            break
    ch["tr"] = tr
    save(cid, ch)
    stats[cid]["trees_added"] = added
    stats[cid]["trees_total"] = len(tr)


PALM_SITES = [
    # (label, [(x, z) candidates in preference order])
    ("govind-forecourt", [(940.0, 1055.0), (940.0, 1070.0), (951.0, 1044.0),
                          (951.0, 1080.0), (955.0, 1062.0)]),
    ("shiva-temple", [(701.0, 449.0), (701.0, 473.0)]),
    ("ishwar-chatri", [(716.0, 1163.0), (731.0, 1187.0)]),
    ("gaitor-entry", [(452.0, -420.0), (452.0, -440.0), (460.0, -430.0)]),
]

GAITOR_GARDEN_RECT = (374.0, -460.0, 426.0, -398.0)  # scatter zone
# GLB chhatri exclusion circles (x, z, r+margin) — trees must not grow
# through the hero meshes (they are not building records)
GAITOR_GLB_ZONES = [
    (403.5, -428.0, 4.6), (386.0, -436.0, 3.9), (417.0, -439.0, 3.4),
    (410.0, -414.0, 3.5), (390.0, -418.0, 3.0), (397.0, -452.0, 4.2),
]

PONDRIK_ZONE = (802.0, 415.0, 852.0, 455.0)  # park rect near (817,407), inside c12_11


def add_palms_and_parks(stats):
    # --- Gaitor garden + palms (chunks c10_8, c11_8, c11_9) ---
    for cid in ("c10_8", "c11_8", "c11_9"):
        ch = load(cid)
        ox, oz = origin(cid)
        polys = bpolys_world(ch, ox, oz)
        water = [[(ox + w["p"][k] / 100.0, oz + w["p"][k + 1] / 100.0)
                  for k in range(0, len(w["p"]), 2)] for w in ch.get("wa", [])]
        rds = roads_world(ch, ox, oz)
        tr = ch.get("tr", [])
        tr_w = [(ox + t[0] / 100.0, oz + t[1] / 100.0) for t in tr]
        rng = random.Random(f"a4-gaitor-{cid}")
        added = 0

        def try_place(px, pz, kind, scale_lo, scale_hi):
            nonlocal tr, added
            if len(tr) >= 400:
                return False
            if blocked(px, pz, polys, water):
                return False
            if any(math.hypot(px - gx, pz - gz) < gr for (gx, gz, gr) in GAITOR_GLB_ZONES):
                return False
            if any(math.hypot(px - tx, pz - tz) < 5.0 for (tx, tz) in tr_w):
                return False
            for pts, w, _cl, _nm in rds:  # keep off road pavement
                for k in range(len(pts) - 1):
                    if seg_dist(px, pz, pts[k], pts[k + 1]) < w / 2 + 1.0:
                        return False
            ll = local_int(ox, oz, px, pz)
            if not ll:
                return False
            tr.append([ll[0], ll[1], scale_lo + int(rng.random() * (scale_hi - scale_lo)), kind])
            tr_w.append((px, pz))
            added += 1
            return True

        # garden broadleaf scatter inside the enclosure zone
        for _ in range(60):
            px = rng.uniform(GAITOR_GARDEN_RECT[0], GAITOR_GARDEN_RECT[2])
            pz = rng.uniform(GAITOR_GARDEN_RECT[1], GAITOR_GARDEN_RECT[3])
            try_place(px, pz, 0, 90, 125)
        # palm pair at the east approach
        for site in PALM_SITES:
            if site[0] == "gaitor-entry":
                for (px, pz) in site[1]:
                    try_place(px, pz, 1, 95, 115)
        ch["tr"] = tr
        save(cid, ch)
        stats[cid]["gaitor_added"] = added
        stats[cid]["trees_total"] = len(tr)

    # --- temple palm pairs (c11_11, c11_12, c12_12) ---
    for cid in ("c11_11", "c11_12", "c12_12"):
        ch = load(cid)
        ox, oz = origin(cid)
        polys = bpolys_world(ch, ox, oz)
        water = [[(ox + w["p"][k] / 100.0, oz + w["p"][k + 1] / 100.0)
                  for k in range(0, len(w["p"]), 2)] for w in ch.get("wa", [])]
        rds = roads_world(ch, ox, oz)
        tr = ch.get("tr", [])
        tr_w = [(ox + t[0] / 100.0, oz + t[1] / 100.0) for t in tr]
        rng = random.Random(f"a4-palms-{cid}")
        added = 0

        def try_place2(px, pz, kind, scale_lo, scale_hi):
            nonlocal tr, added
            if len(tr) >= 400:
                return False
            if blocked(px, pz, polys, water):
                return False
            if any(math.hypot(px - tx, pz - tz) < 4.5 for (tx, tz) in tr_w):
                return False
            for pts, w, _cl, _nm in rds:
                for k in range(len(pts) - 1):
                    if seg_dist(px, pz, pts[k], pts[k + 1]) < w / 2 + 1.0:
                        return False
            ll = local_int(ox, oz, px, pz)
            if not ll:
                return False
            tr.append([ll[0], ll[1], scale_lo + int(rng.random() * (scale_hi - scale_lo)), kind])
            tr_w.append((px, pz))
            added += 1
            return True

        for site in PALM_SITES:
            if site[0] in ("govind-forecourt",) and cid == "c12_12":
                for (px, pz) in site[1]:
                    try_place2(px, pz, 1, 95, 115)
            if site[0] in ("shiva-temple",) and cid == "c11_11":
                for (px, pz) in site[1]:
                    try_place2(px, pz, 1, 95, 115)
            if site[0] in ("ishwar-chatri",) and cid == "c11_12":
                for (px, pz) in site[1]:
                    try_place2(px, pz, 1, 95, 115)
        # a few neem in the temple yard
        if cid == "c12_12":
            for (px, pz) in [(957.0, 1054.0), (957.0, 1070.0), (930.0, 1090.0), (905.0, 1095.0)]:
                try_place2(px, pz, 0, 95, 130)
        ch["tr"] = tr
        save(cid, ch)
        stats[cid]["palms_added"] = added
        stats[cid]["trees_total"] = len(tr)

    # --- Pondrik Park: zone + trees (landmark (817,407) sits in c12_11;
    #     rect clipped fully inside that chunk) ---
    ch = load("c12_11")
    ox, oz = origin("c12_11")
    x0, z0, x1, z1 = PONDRIK_ZONE
    poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    zp = []
    for (x, z) in poly:
        ll = local_int(ox, oz, x, z)
        if not ll:
            raise SystemExit(f"PONDRIK_ZONE point ({x},{z}) outside c12_11 — fix the rect")
        zp += [ll[0], ll[1]]
    zn = ch.get("zn", [])
    # drop old park zones whose centroid is inside the new rect (idempotent)
    zn = [z for z in zn if not (z.get("t") == 0 and _zone_in_rect(z, ox, oz, x0, z0, x1, z1))]
    zn.append({"p": zp, "t": 0})
    ch["zn"] = zn
    polys = bpolys_world(ch, ox, oz)
    water = [[(ox + w["p"][k] / 100.0, oz + w["p"][k + 1] / 100.0)
              for k in range(0, len(w["p"]), 2)] for w in ch.get("wa", [])]
    tr = ch.get("tr", [])
    tr_w = [(ox + t[0] / 100.0, oz + t[1] / 100.0) for t in tr]
    rng = random.Random("a4-pondrik")
    added = 0
    for _ in range(80):
        px = rng.uniform(x0 + 2, x1 - 2)
        pz = rng.uniform(z0 + 2, z1 - 2)
        if len(tr) >= 400 or blocked(px, pz, polys, water):
            continue
        if any(math.hypot(px - tx, pz - tz) < 5.0 for (tx, tz) in tr_w):
            continue
        ll = local_int(ox, oz, px, pz)
        if not ll:
            continue
        kind = 1 if rng.random() < 0.15 else 0
        tr.append([ll[0], ll[1], 90 + int(rng.random() * 40), kind])
        tr_w.append((px, pz))
        added += 1
    ch["tr"] = tr
    save("c12_11", ch)
    stats["c12_11"]["pondrik_trees"] = added
    stats["c12_11"]["trees_total"] = len(tr)


def _zone_in_rect(z, ox, oz, x0, z0, x1, z1):
    p = z.get("p", [])
    if len(p) < 6:
        return False
    gx = ox + sum(p[0::2]) / (len(p) // 2) / 100.0
    gz = oz + sum(p[1::2]) / (len(p) // 2) / 100.0
    return x0 <= gx <= x1 and z0 <= gz <= z1


# ------------------------------------------------------------------ lights

def fill_corridor_lights(stats):
    for cid in ("c13_8", "c13_9", "c13_10", "c13_11", "c13_12", "c14_11",
                "c10_10", "c10_11", "c11_9", "c11_10", "c11_11", "c11_12"):
        ch = load(cid)
        ox, oz = origin(cid)
        rds = roads_world(ch, ox, oz)
        sl = ch.get("sl", [])
        sl_w = [(ox + s[0] / 100.0, oz + s[1] / 100.0) for s in sl]
        polys = bpolys_world(ch, ox, oz)
        rng = random.Random(f"a4-lights-{cid}")
        added = 0
        for pts, w, cl, nm in rds:
            if cl not in (3, 4) and nm not in CORRIDOR_NAMES:
                continue
            if nm not in CORRIDOR_NAMES and cl == 4:
                continue  # only named corridors + cl-3 (Amer Rd arms)
            for k in range(len(pts) - 1):
                a, b = pts[k], pts[k + 1]
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < 6:
                    continue
                ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                nx, nz = uz, -ux
                d = 0.0
                side = 1
                while d < L:
                    d += 10.0 + rng.random() * 5.0
                    if d >= L:
                        break
                    off = w / 2 + 2.2
                    px = a[0] + ux * d + nx * off * side
                    pz = a[1] + uz * d + nz * off * side
                    # too close to an existing light? (pipeline 35 m grid)
                    if any(math.hypot(px - sx, pz - sz) < 13.0 for (sx, sz) in sl_w):
                        side = -side
                        continue
                    if blocked(px, pz, polys, []):
                        side = -side
                        continue
                    ll = local_int(ox, oz, px, pz)
                    if not ll:
                        side = -side
                        continue
                    if len(sl) >= 120:
                        break
                    sl.append([ll[0], ll[1]])
                    sl_w.append((px, pz))
                    added += 1
                    side = -side
            if len(sl) >= 120:
                break
        ch["sl"] = sl
        save(cid, ch)
        stats[cid]["lights_added"] = added
        stats[cid]["lights_total"] = len(sl)


# ------------------------------------------------------------------ tanks

def regen_tanks(stats):
    for cid in AREA_CHUNKS:
        ch = load(cid)
        ox, oz = origin(cid)
        bs = ch.get("b", [])
        cand = []
        for bi, b in enumerate(bs):
            p = b.get("p", [])
            if len(p) < 6:
                continue
            if (b.get("r", 0)) not in (0, 1, 2):
                continue
            h = b.get("h", 200)
            if h < 600:
                continue
            n = len(p) // 2
            cx = ox + sum(p[0::2]) / n / 100.0
            cz = oz + sum(p[1::2]) / n / 100.0
            # worker-identical seed
            seed = round(cx * 100 + cz * 100)
            rng = random.Random(seed)
            rate = 0.55 if cx < 1000.0 else 0.60
            if rng.random() > rate:
                continue
            xs = [ox + v / 100.0 for v in p[0::2]]
            zs = [oz + v / 100.0 for v in p[1::2]]
            bw, bd = max(xs) - min(xs), max(zs) - min(zs)
            # jittered position, >= 1.5 m inside the bbox
            for _ in range(6):
                jx = cx + (rng.random() - 0.5) * bw * 0.5
                jz = cz + (rng.random() - 0.5) * bd * 0.5
                poly = list(zip(xs, zs))
                if point_in_poly(jx, jz, poly) and edge_dist(jx, jz, poly) > 1.5:
                    cand.append([bi, jx, jz, h])
                    break
        # cap 80, deterministic stride
        if len(cand) > 80:
            step = len(cand) / 80.0
            cand = [cand[int(k * step)] for k in range(80)]
        tk = []
        for _bi, jx, jz, h in cand:
            ll = local_int(ox, oz, jx, jz)
            if ll:
                tk.append([ll[0], ll[1], h])
        old = len(ch.get("tk", []))
        ch["tk"] = tk
        save(cid, ch)
        stats[cid]["tanks"] = f"{old}->{len(tk)}"


def main():
    stats = {cid: {} for cid in AREA_CHUNKS}
    for cid in MOHALLA_TREE_CHUNKS:
        add_mohalla_rows(cid, stats)
    add_palms_and_parks(stats)
    fill_corridor_lights(stats)
    regen_tanks(stats)
    print(f"{'chunk':8} {'trees+':>7} {'tr tot':>7} {'lights+':>8} {'sl tot':>7} {'tanks':>10}")
    for cid in AREA_CHUNKS:
        s = stats[cid]
        print(f"{cid:8} {str(s.get('trees_added', 0) + s.get('gaitor_added', 0) + s.get('palms_added', 0) + s.get('pondrik_trees', 0)):>7} "
              f"{str(s.get('trees_total', '-')):>7} {str(s.get('lights_added', 0)):>8} "
              f"{str(s.get('lights_total', '-')):>7} {s.get('tanks', '-'):>10}")


if __name__ == "__main__":
    main()
