#!/usr/bin/env python3
"""Step 02 — slice processed layers into 400 gzipped chunk JSON files
(public/world/chunks/c{i}_{j}.json.gz) per docs/SPEC-WORLD-DATA.md §4/§5.

- buildings assigned by centroid (footprint clipped to its chunk box so all
  coords stay within [0,40000] cm as the spec requires)
- roads / water / zones clipped at chunk boundaries (shared-edge points land
  in BOTH neighbouring chunks so the engine can weld)
- zone priority per point: water > forest > park > farmland > scrub > barren > urban
- trees / streetlights / rooftop tanks: deterministic per-chunk RNG, caps
  400 / 120 / 80 enforced by skip-every-kth
- gzip level 9 with mtime=0 -> byte-identical re-runs
"""
import gc
import gzip
import json
import math
import os
import random
import sys
from collections import defaultdict

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import shapely
from shapely import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from common import Dem  # noqa: E402

CHUNK_SEED_BASE = 20260000          # chunk seed = base + i*100 + j (documented)
ZONE_PRIORITY = [5, 1, 0, 3, 2, 4, 6]  # water > forest > park > farmland > scrub > barren > urban
TREE_CAP, LIGHT_CAP, TANK_CAP, ZONE_CAP = 400, 120, 80, 24
MIN_PIECE_AREA = 10.0               # m², for zone/water pieces inside a chunk
MIN_WATER_AREA = 4.0                # m², water slivers below this are dropped
HILL_TREES_REL_M = 120.0            # hill-slope scrub threshold (elevRel > 120 m)

TREE_DENSITY = {1: 45.0, 2: 60.0, 0: 250.0}   # zone type -> m² per tree

# ---------------------------------------------------------------- helpers ---


def load_parquet(name):
    df = pq.read_table(os.path.join(common.CACHE, "processed", name)).to_pandas()
    return df


def dedupe_flat(lx, lz):
    """int cm coordinate arrays -> flat [x,y,...] list without consecutive dups."""
    out = []
    prev = None
    for k in range(len(lx)):
        pt = (int(lx[k]), int(lz[k]))
        if pt != prev:
            out.extend(pt)
            prev = pt
    return out


def ring_flat(g, x0, z0):
    """Exterior ring of polygon g (world m) -> chunk-local cm flat list or None."""
    ring = shapely.get_exterior_ring(g)
    a = shapely.get_coordinates(ring)
    lx = np.round((a[:, 0] - x0) * 100.0).astype(np.int64)
    lz = np.round((a[:, 1] - z0) * 100.0).astype(np.int64)
    flat = dedupe_flat(lx, lz)
    if len(flat) >= 6:
        # drop trailing point if identical to the first (closed ring, no repeat)
        if flat[0] == flat[-2] and flat[1] == flat[-1]:
            flat = flat[:-2]
        if len(flat) >= 6:
            return [min(40000, max(0, v)) for v in flat]
    return None


def line_parts(g):
    """Iterable of LineStrings from a clipped line geometry."""
    tid = shapely.get_type_id(g)
    if tid == 1:
        return [g]
    if tid == 5:
        return list(g.geoms)
    return []


def line_flat(g, x0, z0):
    a = shapely.get_coordinates(g)
    lx = np.round((a[:, 0] - x0) * 100.0).astype(np.int64)
    lz = np.round((a[:, 1] - z0) * 100.0).astype(np.int64)
    flat = dedupe_flat(lx, lz)
    if len(flat) >= 4:
        return [min(40000, max(0, v)) for v in flat]
    return None


def poly_parts(g, min_area):
    tid = shapely.get_type_id(g)
    if tid == 3:
        return [g] if g.area >= min_area else []
    if tid == 4:
        return [p for p in g.geoms if p.area >= min_area]
    return []


def cap_skip_kth(items, cap):
    n = len(items)
    if n <= cap:
        return items
    k = -(-n // cap)
    out = [items[idx] for idx in range(0, n, k)]
    return out[:cap]


def walk_placements(line, step, rng, jitter=0.0, chance=None):
    """Deterministic walk along a line. Returns list of (d, side) placements."""
    L = line.length
    if L < 1.0:
        return []
    out = []
    d = step / 2.0
    k = 0
    while d < L:
        if chance is None or rng.random() < chance:
            dd = min(max(d + rng.uniform(-jitter, jitter), 0.0), L) if jitter else d
            out.append((dd, 1 if k % 2 == 0 else -1))
            k += 1
        d += step
    return out


def offset_point(line, d, side, off):
    """Point at arclength d moved laterally by off (positive = left of dir)."""
    p1 = shapely.line_interpolate_point(line, max(0.0, d - 0.5))
    p2 = shapely.line_interpolate_point(line, min(line.length, d + 0.5))
    x1, y1 = p1.x, p1.y
    x2, y2 = p2.x, p2.y
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    if n < 1e-9:
        return None
    dx, dy = dx / n, dy / n
    p = shapely.line_interpolate_point(line, d)
    return p.x - dy * off * side, p.y + dx * off * side



def _largest_poly(g):
    if g is None or g.is_empty:
        return None
    tid = shapely.get_type_id(g)
    if tid == 3:
        return g
    if tid in (4, 7):
        polys = [p for p in g.geoms if shapely.get_type_id(p) == 3]
        if polys:
            return max(polys, key=lambda p: p.area)
    return None


def dedup_chunk_buildings(b_list, min_overlap_m2=1.0, min_area_m2=4.0):
    """W11 (BUG-0024): deterministic, idempotent shapely pairwise overlap
    resolution per chunk (chunk-local cm footprints).

    - Ignores intersections < min_overlap_m2 (default 1.0 m^2).
    - Never drops or modifies upper-story building_parts (mh > 0) or hero
      records (hx / up).
    - Priority: protected (hx/up) first, then larger area, then centroid (x,z).
    - If smaller's centroid is inside larger and overlap >= 50% of smaller -> drop.
    - Otherwise clips smaller against larger (+2 cm guard against cm quantization
      re-overlap), keeping largest polygon part, or dropping if < min_area_m2.
    Returns (deduped_list, dropped_count, trimmed_count).
    """
    n = len(b_list)
    if n < 2:
        return b_list, 0, 0

    geoms = [None] * n
    areas = [0.0] * n
    protected = [False] * n
    for idx, b in enumerate(b_list):
        if b.get("mh", 0) > 0:
            protected[idx] = True
            continue
        p = b.get("p", [])
        if len(p) < 6:
            continue
        coords = [(p[k] / 100.0, p[k + 1] / 100.0) for k in range(0, len(p), 2)]
        g = shapely.Polygon(coords)
        if not g.is_valid:
            g = _largest_poly(shapely.make_valid(g))
        if g is None or g.area < min_area_m2:
            continue
        geoms[idx] = g
        areas[idx] = g.area
        if b.get("hx") or b.get("up"):
            protected[idx] = True

    active = [idx for idx in range(n) if geoms[idx] is not None]
    if len(active) < 2:
        return b_list, 0, 0

    order = sorted(
        active,
        key=lambda idx: (
            0 if protected[idx] else 1,
            -areas[idx],
            round(geoms[idx].centroid.x, 3),
            round(geoms[idx].centroid.y, 3),
        ),
    )

    active_geoms = [geoms[idx] for idx in order]
    tree = shapely.STRtree(active_geoms)
    left, right = tree.query(active_geoms, predicate="intersects")

    blockers = defaultdict(list)
    for a, b_pos in zip(left, right):
        if a < b_pos:
            blockers[b_pos].append(a)

    dropped = set()
    trimmed = set()
    for pos_lo in sorted(blockers.keys()):
        idx_lo = order[pos_lo]
        if protected[idx_lo]:
            continue
        g_lo = geoms[idx_lo]
        if g_lo is None:
            continue
        changed = False
        for pos_hi in blockers[pos_lo]:
            idx_hi = order[pos_hi]
            if idx_hi in dropped:
                continue
            g_hi = geoms[idx_hi]
            if g_hi is None or not g_lo.intersects(g_hi):
                continue
            inter = g_lo.intersection(g_hi)
            if inter.area < min_overlap_m2:
                continue
            if g_hi.contains(g_lo.centroid) and inter.area >= 0.5 * g_lo.area:
                g_lo = None
                dropped.add(idx_lo)
                break
            diff = _largest_poly(g_lo.difference(g_hi.buffer(0.02)))
            if diff is None or diff.area < min_area_m2:
                g_lo = None
                dropped.add(idx_lo)
                break
            g_lo = diff
            changed = True
        if g_lo is not None and changed:
            geoms[idx_lo] = g_lo
            trimmed.add(idx_lo)

    out = []
    for idx, b in enumerate(b_list):
        if idx in dropped:
            continue
        if idx in trimmed:
            g = _largest_poly(shapely.simplify(geoms[idx], 0.1))
            if g is None or g.area < min_area_m2:
                dropped.add(idx)
                continue
            coords = list(g.exterior.coords)[:-1]
            lx = [min(40000, max(0, int(round(x * 100)))) for x, _ in coords]
            lz = [min(40000, max(0, int(round(z * 100)))) for _, z in coords]
            flat = dedupe_flat(lx, lz)
            if len(flat) >= 6 and flat[0] == flat[-2] and flat[1] == flat[-1]:
                flat = flat[:-2]
            if len(flat) < 6:
                dropped.add(idx)
                continue
            b2 = dict(b)
            b2["p"] = flat
            out.append(b2)
        else:
            out.append(b)
    return out, len(dropped), len(trimmed)


def dedup_existing_chunks(dry_run=False, report_path=None):
    """Standalone idempotent pass over public/world/chunks/c*_*.json.gz."""
    per_chunk = {}
    tot_dropped = tot_trimmed = 0
    for j in range(common.GRID_N):
        for i in range(common.GRID_N):
            fp = os.path.join(common.CHUNKS, f"c{i}_{j}.json.gz")
            if not os.path.exists(fp):
                continue
            with gzip.open(fp, "rt", encoding="utf-8") as f:
                obj = json.load(f)
            bs = obj.get("b", [])
            new_bs, d, t = dedup_chunk_buildings(bs)
            if d or t:
                per_chunk[f"c{i}_{j}"] = {"dropped": d, "trimmed": t, "before": len(bs), "after": len(new_bs)}
                tot_dropped += d
                tot_trimmed += t
                if not dry_run:
                    obj["b"] = new_bs
                    data = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
                    blob = gzip.compress(data, compresslevel=9, mtime=0)
                    with open(fp, "wb") as f:
                        f.write(blob)
    summary = {
        "dry_run": dry_run,
        "chunks_modified": len(per_chunk),
        "total_dropped": tot_dropped,
        "total_trimmed": tot_trimmed,
        "per_chunk": per_chunk,
    }
    if report_path:
        os.makedirs(os.path.dirname(os.path.abspath(report_path)), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
    print(f"[02-dedup] dry_run={dry_run} chunks={len(per_chunk)} dropped={tot_dropped} trimmed={tot_trimmed}")
    return summary


# ================================================================ main =======
def main():
    meta = common.read_meta()
    h_min_abs = float(meta["hMinAbsM"])
    dem = Dem()

    # ---------------- load processed layers ----------------------------------
    bdf = load_parquet("buildings.parquet")
    b_geom = shapely.from_wkb(np.asarray(bdf["geometry"].tolist()))
    b_cx = shapely.get_x(shapely.centroid(b_geom))
    b_cz = shapely.get_y(shapely.centroid(b_geom))
    bdf = bdf.drop(columns=["geometry"])
    by_chunk = defaultdict(list)
    for k in range(len(bdf)):
        by_chunk[(int(bdf["ci"].iloc[k]), int(bdf["cj"].iloc[k]))].append(k)
    # faster column access
    bcols = {c: bdf[c].to_numpy() for c in bdf.columns}

    rdf = load_parquet("roads.parquet")
    r_geom = shapely.from_wkb(np.asarray(rdf["geometry"].tolist()))
    r_cl = rdf["cl"].to_numpy()
    r_w = rdf["w"].to_numpy()
    r_nm = rdf["nm"].tolist()
    r_tree = shapely.STRtree(r_geom)

    wdf = load_parquet("water.parquet")
    w_geom = shapely.from_wkb(np.asarray(wdf["geometry"].tolist()))
    w_lvl = wdf["lvl"].to_numpy()
    w_tree = shapely.STRtree(w_geom)

    zdf = load_parquet("zones.parquet")
    z_geom = shapely.from_wkb(np.asarray(zdf["geometry"].tolist()))
    z_t = zdf["t"].to_numpy()
    z_tree = shapely.STRtree(z_geom)

    os.makedirs(common.CHUNKS, exist_ok=True)

    stats = {"buildings": 0, "roads": 0, "waterPolys": 0, "trees": 0,
             "streetlights": 0}
    emitted_road_feats = set()
    emitted_water_feats = set()
    size_list = []

    for j in range(common.GRID_N):
        for i in range(common.GRID_N):
            X0 = -4000 + common.CHUNK_M * i
            Z0 = -4000 + common.CHUNK_M * j
            cbox = box(X0, Z0, X0 + common.CHUNK_M, Z0 + common.CHUNK_M)
            rng = random.Random(CHUNK_SEED_BASE + i * 100 + j)

            b_list, rd_list, wa_list, zn_list = [], [], [], []
            water_pieces = []      # (geom, lvl) for exclusion + zones

            # ---------------- buildings (by centroid, clipped to chunk) --------
            for k in by_chunk.get((i, j), []):
                g = b_geom[k]
                b = shapely.bounds(g)
                if b[0] < X0 or b[1] < Z0 or b[2] > X0 + 400 or b[3] > Z0 + 400:
                    g = shapely.intersection(g, cbox)
                    if shapely.get_type_id(g) != 3 or g.area < 4.0:
                        g = None
                    else:
                        g = shapely.make_valid(g)
                        if shapely.get_type_id(g) != 3:
                            parts = poly_parts(g, 4.0)
                            g = parts[0] if parts else None
                if g is None:
                    continue
                p = ring_flat(g, X0, Z0)
                if p is None:
                    continue
                e = {"p": p, "h": int(bcols["h"][k]), "f": int(bcols["f"][k]),
                     "mh": int(bcols["mh"][k]),
                     "c": [int(bcols["cr"][k]), int(bcols["cg"][k]), int(bcols["cb"][k])],
                     "rc": [int(bcols["rr"][k]), int(bcols["rg"][k]), int(bcols["rb"][k])],
                     "r": int(bcols["r"][k]), "rf": int(bcols["rf"][k])}
                nm = bcols["nm"][k]
                if isinstance(nm, str) and nm:
                    e["nm"] = nm[:48]
                b_list.append(e)
            b_list, _dd, _dt = dedup_chunk_buildings(b_list)
            stats["buildings"] += len(b_list)

            # ---------------- roads (clipped; shared edges in both chunks) ------
            chunk_roads = []       # (line, cl, w) for trees/lights
            for k in sorted(r_tree.query(cbox).tolist()):
                g = shapely.intersection(r_geom[k], cbox)
                for part in line_parts(g):
                    if part.length < 0.5:
                        continue
                    p = line_flat(part, X0, Z0)
                    if p is None:
                        continue
                    e = {"pts": p, "w": int(r_w[k]), "cl": int(r_cl[k]), "ow": 0}
                    if isinstance(r_nm[k], str) and r_nm[k]:
                        e["nm"] = r_nm[k][:48]
                    rd_list.append(e)
                    chunk_roads.append((part, int(r_cl[k]), int(r_w[k]) / 100.0))
                    emitted_road_feats.add(k)

            # ---------------- water (clipped; lvl from feature) ------------------
            for k in sorted(w_tree.query(cbox).tolist()):
                g = shapely.intersection(w_geom[k], cbox)
                for part in poly_parts(g, MIN_WATER_AREA):
                    p = ring_flat(part, X0, Z0)
                    if p is None:
                        continue
                    wa_list.append({"p": p, "lvl": int(w_lvl[k])})
                    water_pieces.append(part)
                    emitted_water_feats.add(k)

            # ---------------- zones (clip + priority + cap 24) -----------------
            pieces = []           # (t, geom, order_idx)
            order = 0
            for k in sorted(z_tree.query(cbox).tolist()):
                g = shapely.intersection(z_geom[k], cbox)
                for part in poly_parts(g, MIN_PIECE_AREA):
                    pieces.append((int(z_t[k]), part, order))
                    order += 1
            for part in water_pieces:
                if part.area >= MIN_PIECE_AREA:
                    pieces.append((5, part, order))
                    order += 1

            kept_zones = []
            acc = None
            for t in ZONE_PRIORITY:
                tp = [pc for pc in pieces if pc[0] == t]
                if not tp:
                    continue
                tp.sort(key=lambda pc: (-pc[1].area, pc[2]))
                for t_, g0, o in tp:
                    g2 = g0 if acc is None else g0.difference(acc)
                    if g2.area < MIN_PIECE_AREA:
                        continue
                    for part in poly_parts(g2, MIN_PIECE_AREA):
                        kept_zones.append((t_, part, o))
                lvl_union = shapely.union_all([pc[1] for pc in tp])
                acc = lvl_union if acc is None else shapely.union(acc, lvl_union)
            kept_zones.sort(key=lambda zc: (-zc[1].area, zc[2]))
            kept_zones = kept_zones[:ZONE_CAP]
            kept_zones.sort(key=lambda zc: (ZONE_PRIORITY.index(zc[0]), zc[2]))
            for t_, g0, _o in kept_zones:
                p = ring_flat(g0, X0, Z0)
                if p is not None:
                    zn_list.append({"p": p, "t": t_})

            # ---------------- trees ------------------------------------------------
            tree_cand = []       # (x, z, scale, kind) world meters
            # (a) zone trees
            for t_, g0, _o in kept_zones:
                dens = TREE_DENSITY.get(t_)
                if dens is None:
                    continue
                n = int(g0.area // dens)
                if n <= 0:
                    continue
                if t_ == 1:
                    kinds, kw, smin, smax = [0], [1.0], 80, 130
                elif t_ == 2:
                    kinds, kw, smin, smax = [2], [1.0], 60, 100
                else:
                    kinds, kw, smin, smax = [0, 1], [0.85, 0.15], 80, 130
                minx, miny, maxx, maxy = g0.bounds
                shapely.prepare(g0)
                got = 0
                attempts = max(30, n * 6)
                for _ in range(attempts):
                    if got >= n:
                        break
                    x = rng.uniform(minx, maxx)
                    z = rng.uniform(miny, maxy)
                    if shapely.contains_xy(g0, x, z):
                        tree_cand.append((x, z, rng.randint(smin, smax),
                                          rng.choices(kinds, kw)[0]))
                        got += 1
            # (b) roadside trees: trunk/primary/secondary (cl 1,2,3)
            for line, cl, wm in chunk_roads:
                if cl not in (1, 2, 3):
                    continue
                for d, side in walk_placements(line, 28.0, rng, jitter=6.0, chance=0.45):
                    pt = offset_point(line, d, side, wm / 2.0 + 5.5)
                    if pt:
                        tree_cand.append((pt[0], pt[1], rng.randint(80, 130),
                                          rng.choices([0, 1], [0.85, 0.15])[0]))
            # (c) hill-slope scrub (elevRel > 120 m): 1 per 220 m²
            gx = X0 + 10 + 20.0 * np.arange(20)
            gz = Z0 + 10 + 20.0 * np.arange(20)
            zz, xx = np.meshgrid(gz, gx, indexing="ij")
            rel = dem.sample_rel_xz(xx.ravel(), zz.ravel(), h_min_abs)
            above = int((rel > HILL_TREES_REL_M).sum())
            n_hill = int((above * 400.0) // 220.0)
            if n_hill > 0:
                attempts = n_hill * 8 + 20
                got = 0
                for _ in range(attempts):
                    if got >= n_hill:
                        break
                    x = rng.uniform(X0, X0 + 400)
                    z = rng.uniform(Z0, Z0 + 400)
                    if dem.sample_rel_xz(np.array([x]), np.array([z]), h_min_abs)[0] > HILL_TREES_REL_M:
                        tree_cand.append((x, z, rng.randint(60, 100), 2))
                        got += 1
            # exclusion: buildings (buffer 1 m) + water
            if tree_cand:
                excl = None
                if water_pieces:
                    excl = shapely.union_all(water_pieces)
                bgs = []
                for k in by_chunk.get((i, j), []):
                    g = b_geom[k]
                    bb = shapely.bounds(g)
                    if bb[0] < X0 or bb[1] < Z0 or bb[2] > X0 + 400 or bb[3] > Z0 + 400:
                        g = shapely.intersection(g, cbox)
                    if shapely.get_type_id(g) == 3 and g.area >= 4.0:
                        bgs.append(g)
                if bgs:
                    bu = shapely.buffer(shapely.union_all(bgs), 1.0)
                    excl = bu if excl is None else shapely.union(excl, bu)
                if excl is not None:
                    shapely.prepare(excl)
                    xs = np.array([tc[0] for tc in tree_cand])
                    zs = np.array([tc[1] for tc in tree_cand])
                    inside = shapely.contains_xy(excl, xs, zs)
                    tree_cand = [tc for tc, ins in zip(tree_cand, inside) if not ins]
                tree_cand = cap_skip_kth(tree_cand, TREE_CAP)
            tr_list = []
            for x, z, s, kd in tree_cand:
                lx = min(40000, max(0, int(round((x - X0) * 100))))
                lz = min(40000, max(0, int(round((z - Z0) * 100))))
                tr_list.append([lx, lz, s, kd])
            stats["trees"] += len(tr_list)

            # ---------------- streetlights ----------------------------------------
            sl_cand = []
            for line, cl, wm in chunk_roads:
                if cl in (1, 2, 3):
                    for d, side in walk_placements(line, 35.0, rng):
                        pt = offset_point(line, d, side, wm / 2.0 + 2.2)
                        if pt:
                            sl_cand.append(pt)
                elif cl in (4, 5):
                    for d, _side in walk_placements(line, 60.0, rng):
                        pt = offset_point(line, d, 1, wm / 2.0 + 2.2)
                        if pt:
                            sl_cand.append(pt)
            sl_cand = cap_skip_kth(sl_cand, LIGHT_CAP)
            sl_list = [[min(40000, max(0, int(round((p[0] - X0) * 100)))),
                        min(40000, max(0, int(round((p[1] - Z0) * 100))))] for p in sl_cand]
            stats["streetlights"] += len(sl_list)

            # ---------------- rooftop tanks ---------------------------------------
            tk_list = []
            tk_cand = []
            for k in by_chunk.get((i, j), []):
                if int(bcols["r"][k]) not in (0, 1, 2):
                    continue
                h_top = int(bcols["h"][k]) + int(bcols["mh"][k])
                if h_top < 600:
                    continue
                brng = random.Random(int(round(b_cx[k] * 100 + b_cz[k] * 100)) + 777)
                if brng.random() >= 0.55:
                    continue
                g = b_geom[k]
                bb = shapely.bounds(g)
                if bb[0] < X0 or bb[1] < Z0 or bb[2] > X0 + 400 or bb[3] > Z0 + 400:
                    g = shapely.intersection(g, cbox)
                if shapely.get_type_id(g) != 3 or g.area < 4.0:
                    continue
                inner = g.buffer(-1.5)
                if inner.is_empty:
                    continue
                minx, miny, maxx, maxy = g.bounds
                wj = 0.25 * (maxx - minx)
                hj = 0.25 * (maxy - miny)
                px = py = None
                for _ in range(4):
                    cxj = b_cx[k] + brng.uniform(-wj, wj)
                    czj = b_cz[k] + brng.uniform(-hj, hj)
                    if shapely.contains_xy(inner, cxj, czj):
                        px, py = cxj, czj
                        break
                if px is None and shapely.contains_xy(inner, b_cx[k], b_cz[k]):
                    px, py = b_cx[k], b_cz[k]
                if px is not None:
                    tk_cand.append((px, py, h_top))
            tk_cand = cap_skip_kth(tk_cand, TANK_CAP)
            tk_list = [[min(40000, max(0, int(round((c[0] - X0) * 100)))),
                        min(40000, max(0, int(round((c[1] - Z0) * 100)))),
                        int(c[2])] for c in tk_cand]

            # ---------------- write chunk ------------------------------------------
            obj = {"v": 1, "i": i, "j": j, "b": b_list, "rd": rd_list, "wa": wa_list,
                   "zn": zn_list, "tr": tr_list, "sl": sl_list, "tk": tk_list}
            data = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            blob = gzip.compress(data, compresslevel=9, mtime=0)
            with open(os.path.join(common.CHUNKS, f"c{i}_{j}.json.gz"), "wb") as f:
                f.write(blob)
            size_list.append(len(blob))

        print(f"[02] chunk row j={j} done "
              f"({stats['buildings']} bld, {stats['trees']} trees so far)", flush=True)

    stats["roads"] = len(emitted_road_feats)
    stats["waterPolys"] = len(emitted_water_feats)
    stats["heightCoveragePct"] = float(meta.get("heightCoveragePct", 0.0))

    m = common.manifest_base()
    m["stats"] = stats
    m["heightmap"]["hMinAbsM"] = round(float(meta["hMinAbsM"]), 2)
    m["heightmap"]["hMaxRelM"] = round(float(meta["hMaxRelM"]), 1)
    common.write_manifest(m)

    total = sum(size_list)
    print(f"[02] DONE: 400 chunks, {total / 1e6:.1f} MB total, "
          f"avg {total / 400 / 1024:.1f} KiB, max {max(size_list) / 1024:.1f} KiB")
    print(f"[02] stats: {stats}")


if __name__ == "__main__":
    if "--dedup-existing" in sys.argv:
        dry = "--dry-run" in sys.argv
        rep = None
        if "--report" in sys.argv:
            ridx = sys.argv.index("--report")
            if ridx + 1 < len(sys.argv):
                rep = sys.argv[ridx + 1]
        dedup_existing_chunks(dry_run=dry, report_path=rep)
    else:
        main()
