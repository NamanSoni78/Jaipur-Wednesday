#!/usr/bin/env python3
"""Step 01 — project all layers to the local X/Z frame, clean, tag, assign
deterministic fallback heights/colors/roles (docs/SPEC-WORLD-DATA.md §5).

Writes cache/processed/{buildings,roads,water,zones}.parquet (wkb geometries in
LOCAL meters) + cache/heightgrid_abs.npy (1024x1024 absolute meters) +
cache/meta.json (transform values, mapping tables used, counts, coverage stats).

Column mapping tables actually found in Overture release 2026-11-18.0 are logged
to stdout and stored in meta.json (see MAPPING_* constants below).
"""
import gc
import math
import os
import random
import re
import sys
from collections import Counter

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from shapely import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from common import Dem, heightmap_grid  # noqa: E402

OUT = os.path.join(common.CACHE, "processed")
WORLD_BOX = box(-common.SIZE_M / 2, -common.SIZE_M / 2,
                common.SIZE_M / 2, common.SIZE_M / 2)

# ------------------------------------------------------------------ tables ---
ROAD_CLASS_MAP = {  # overture segment class -> manifest.roadClasses idx
    "motorway": 0, "trunk": 1, "primary": 2, "secondary": 3, "tertiary": 4,
    "residential": 5, "living_street": 5, "unclassified": 6, "unknown": 6,
    "service": 7, "track": 8, "pedestrian": 9, "footway": 9, "path": 9,
    "steps": 9, "cycleway": 9,
}
ROAD_SKIP_CLASSES = {None, "standard_gauge", "subway", "rail", "proposed",
                     "construction"}          # rail + proposed skipped
LC_MAP = {"forest": 1, "barren": 4, "shrub": 2, "crop": 3, "grass": 2, "urban": 6}
LU_PARK_SUB = {"park", "recreation", "horticulture"}
LU_PARK_CLASS = {"park", "garden", "grass", "pitch", "playground",
                 "recreation_ground", "golf", "cemetery"}
LU_FARM_SUB = {"agriculture"}
LU_FARM_CLASS = {"agriculture", "farmland", "orchard", "plantation", "vineyard",
                 "farmyard", "allotments"}
LU_FOREST_SUB = {"protected"}
LU_BARREN_CLASS = {"brownfield", "greenfield"}
LU_URBAN_SUB = {"residential", "commercial", "industrial", "developed",
                "education", "medical", "pedestrian", "transportation",
                "construction", "entertainment", "religious"}
LU_URBAN_CLASS = {"residential", "commercial", "industrial", "school",
                  "hospital", "plaza", "pedestrian", "track", "university",
                  "retail"}

MONUMENT_RE = re.compile(r"(fort|mahal|palace|mandir|temple|jaigarh|nahargarh|hawa|albert|jal)", re.I)

# palettes (spec §5)
PINK = [(216, 156, 146), (212, 144, 132), (222, 165, 154), (207, 136, 120), (224, 168, 150)]
CREAM = [(232, 220, 196), (221, 210, 184), (230, 207, 168), (217, 201, 168)]
COMMERCIAL = [(200, 196, 188), (184, 188, 196)]
SANDSTONE = [(200, 132, 106), (184, 120, 92), (212, 154, 122)]
INDUSTRIAL_COL = [(176, 168, 160)]
ROOFCOLS = [(138, 133, 128), (207, 160, 144), (184, 131, 106), (154, 164, 172)]

# walled city ring (spec §5) in lat/lon -> local frame
WALLED_LATLON = [(26.9253, 75.8170), (26.9284, 75.8215), (26.9290, 75.8265),
                 (26.9245, 75.8320), (26.9150, 75.8277), (26.9085, 75.8133),
                 (26.9130, 75.8090), (26.9205, 75.8125)]
WALLED_RING = shapely.Polygon([common.ll_to_xz(la, lo) for la, lo in WALLED_LATLON])


def wgs_to_local(coords):
    """(n,2) lon/lat degrees -> (n,2) local meters (X east-ish, Z south-ish)."""
    e, n = common._T_FWD.transform(coords[:, 0], coords[:, 1])
    de, dn = e - common.CX, n - common.CY
    xe = de * common._COS_N - dn * common._SIN_N
    yn = de * common._SIN_N + dn * common._COS_N
    return np.column_stack([xe, -yn])


def to_local(geoms):
    return shapely.transform(np.asarray(geoms), wgs_to_local)


def load_theme(theme, columns):
    return pq.read_table(os.path.join(common.CACHE, f"{theme}.parquet"),
                         columns=columns)


def geom_column(table):
    return shapely.from_wkb(np.asarray(table.column("geometry").to_pylist()))


def primary_name(entry):
    if not entry:
        return None
    nm = entry.get("primary")
    if nm and len(nm) > 48:
        nm = nm[:48]
    return nm


def parse_hex(v):
    if isinstance(v, str) and re.fullmatch(r"#?[0-9a-fA-F]{6}", v.strip()):
        v = v.lstrip("#")
        return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
    return None


def split_largest(geoms):
    """MultiPolygon/GeometryCollection -> single largest Polygon each."""
    if len(geoms) == 0:
        return geoms
    out = np.empty(len(geoms), dtype=object)
    for i, g in enumerate(geoms):
        if shapely.get_type_id(g) == 4:
            g = max(g.geoms, key=lambda p: p.area)
        out[i] = g
    return out


def split_parts(geoms):
    """Split MultiPolygons into individual Polygons (flat list of polygons)."""
    parts = []
    for g in geoms:
        if shapely.get_type_id(g) == 4:
            parts.extend(g.geoms)
        elif shapely.get_type_id(g) == 3:
            parts.append(g)
    return parts


# ================================================================ main =======
def main():
    os.makedirs(OUT, exist_ok=True)
    meta = common.read_meta()

    # ---------------- phase 0: DEM grid (defines the relative datum) ----------
    dem = Dem()
    grid_abs = heightmap_grid(dem)
    h_min_abs = float(grid_abs.min())
    h_max_rel = float(grid_abs.max()) - h_min_abs
    np.save(os.path.join(common.CACHE, "heightgrid_abs.npy"),
            grid_abs.astype(np.float32))
    print(f"[01] DEM grid 1024x1024: hMinAbs={h_min_abs:.2f} m "
          f"hMaxRel={h_max_rel:.2f} m (abs window {dem.z.min():.1f}..{dem.z.max():.1f})")
    for nm_, la, lo in [("Hawa Mahal", 26.9239, 75.8267),
                        ("Nahargarh Fort", 26.9412, 75.8153),
                        ("Jal Mahal", 26.9534, 75.8463)]:
        x, z = common.ll_to_xz(la, lo)
        print(f"[01]   {nm_}: abs {dem.sample_abs_xz(np.array([x]), np.array([z]))[0]:.1f} m")

    # ---------------- phase 1: roads ------------------------------------------
    t = load_theme("segment", ["class", "subclass", "width_rules", "road_flags",
                               "names", "geometry"])
    cls = t.column("class").to_pylist()
    sub = t.column("subclass").to_pylist()
    wrules = t.column("width_rules").to_pylist()
    flags = t.column("road_flags").to_pylist()
    names = t.column("names").to_pylist()
    geoms = geom_column(t)
    keep = []
    for k in range(len(cls)):
        c = cls[k]
        if c in ROAD_SKIP_CLASSES or c not in ROAD_CLASS_MAP:
            continue
        if sub[k] in ("proposed", "construction"):
            continue
        fl = set()
        for rule in (flags[k] or []):
            fl.update(rule.get("values", []))
        if "is_tunnel" in fl or "is_indoor" in fl:
            continue
        keep.append(k)
    geoms = to_local(geoms[np.asarray(keep, dtype=np.int64)])
    cl_arr, w_arr, nm_arr = [], [], []
    n_width_tag = 0
    for k, kk in enumerate(keep):
        cl = ROAD_CLASS_MAP[cls[kk]]
        w_m = common.ROAD_WIDTHS_M[cl]
        for r in (wrules[kk] or []):
            if r.get("value") is not None and r.get("between") is None:
                w_m = float(r["value"])
                n_width_tag += 1
                break
        w_m = min(25.0, max(1.5, w_m))
        cl_arr.append(cl)
        w_arr.append(int(round(w_m * 100)))
        nm_arr.append(primary_name(names[kk]))
    clipped = shapely.intersection(geoms, WORLD_BOX)
    ok = (shapely.get_type_id(clipped) == 1) & (shapely.length(clipped) > 1.0)
    idx = np.where(ok)[0]
    clipped = shapely.simplify(clipped[idx], 0.2)
    cl_arr = np.asarray(cl_arr)[idx]
    w_arr = np.asarray(w_arr)[idx]
    nm_arr = [nm_arr[i] for i in idx]
    road_count = len(clipped)
    pq.write_table(pa.Table.from_pandas(pd.DataFrame({
        "cl": cl_arr.astype(np.uint8), "w": w_arr.astype(np.uint16),
        "nm": nm_arr, "geometry": shapely.to_wkb(clipped)}), preserve_index=False),
        os.path.join(OUT, "roads.parquet"))
    print(f"[01] roads: {road_count} kept of {len(cls)} "
          f"(skipped rail/proposed/tunnel/short; width tag used on {n_width_tag})")
    primary_geoms = clipped[np.isin(cl_arr, [0, 1, 2])]
    del t, cls, sub, wrules, flags, names, geoms, keep, ok, idx
    gc.collect()

    # ---------------- phase 2: buildings ---------------------------------------
    t = load_theme("building", ["names", "height", "num_floors", "min_height",
                                "subtype", "class", "facade_color", "roof_color",
                                "roof_shape", "geometry"])
    nm_col = [primary_name(v) for v in t.column("names").to_pylist()]
    h_col = t.column("height").to_pylist()
    fl_col = t.column("num_floors").to_pylist()
    mh_col = t.column("min_height").to_pylist()
    sub_col = t.column("subtype").to_pylist()
    cls_col = t.column("class").to_pylist()
    fac_col = t.column("facade_color").to_pylist()
    roof_col = t.column("roof_color").to_pylist()
    rshape_col = t.column("roof_shape").to_pylist()
    geoms = geom_column(t)
    del t
    geoms = to_local(geoms)
    n_raw = len(geoms)
    # keep polygonal only; MultiPolygon -> largest polygon part (rare)
    tid0 = shapely.get_type_id(geoms)
    poly_keep = np.isin(tid0, [3, 4])
    geoms = geoms[poly_keep]
    geoms = split_largest(geoms)
    geoms = shapely.simplify(geoms, 0.2)
    cents = shapely.centroid(geoms)
    cx = shapely.get_x(cents)
    cz = shapely.get_y(cents)
    inside = ((cx >= -4000) & (cx <= 4000) & (cz >= -4000) & (cz <= 4000)
              & (shapely.area(geoms) >= 4.0) & (shapely.get_type_id(geoms) == 3))
    idx = np.where(inside)[0]
    geoms, cx, cz = geoms[idx], cx[idx], cz[idx]
    cents = cents[idx]
    nm_col = [nm_col[i] for i in idx]
    h_col = [h_col[i] for i in idx]
    fl_col = [fl_col[i] for i in idx]
    mh_col = [mh_col[i] for i in idx]
    sub_col = [sub_col[i] for i in idx]
    cls_col = [cls_col[i] for i in idx]
    fac_col = [fac_col[i] for i in idx]
    roof_col = [roof_col[i] for i in idx]
    rshape_col = [rshape_col[i] for i in idx]
    del tid0, poly_keep, inside, idx
    gc.collect()
    if len(primary_geoms):
        tree = shapely.STRtree(primary_geoms)
        li, _ = tree.query_nearest(cents, max_distance=60.0)
        near_primary = np.zeros(len(geoms), dtype=bool)
        near_primary[li] = True
    else:
        near_primary = np.zeros(len(geoms), dtype=bool)
    walled = shapely.contains_xy(WALLED_RING, cx, cz)
    print(f"[01] buildings: {len(geoms)} of {n_raw} inside square "
          f"(walled={int(walled.sum())}, near-primary={int(near_primary.sum())})")

    n = len(geoms)
    h_cm = np.zeros(n, dtype=np.uint16)
    f_arr = np.zeros(n, dtype=np.uint8)
    mh_a = np.zeros(n, dtype=np.uint16)
    cr = np.zeros(n, dtype=np.uint8); cg = np.zeros(n, dtype=np.uint8); cb = np.zeros(n, dtype=np.uint8)
    rr = np.zeros(n, dtype=np.uint8); rg = np.zeros(n, dtype=np.uint8); rb = np.zeros(n, dtype=np.uint8)
    role_a = np.zeros(n, dtype=np.uint8)
    rf_a = np.zeros(n, dtype=np.uint8)
    n_height_tag = n_floors_tag = n_fallback = 0

    pal_by_role = {0: CREAM, 1: COMMERCIAL, 2: COMMERCIAL, 3: COMMERCIAL,
                   4: SANDSTONE, 5: INDUSTRIAL_COL, 6: SANDSTONE}
    sub_map = {"commercial": 1, "entertainment": 1}
    cls_map = {"commercial": 1, "office": 1, "hotel": 1, "retail": 2, "school": 3,
               "temple": 4, "church": 4, "mosque": 4, "industrial": 5, "warehouse": 5}

    for i in range(n):
        seed = int(round(cx[i] * 100 + cz[i] * 100))
        rng = random.Random(seed)
        nm_ = nm_col[i]
        s = sub_col[i] or ""
        c = cls_col[i] or ""
        if nm_ and MONUMENT_RE.search(nm_):
            role = 6
        elif s in sub_map:
            role = sub_map[s]
        elif s in ("education", "medical", "civic"):
            role = 3
        elif s == "religious":
            role = 4
        elif s == "industrial":
            role = 5
        else:
            role = cls_map.get(c, 0)
        h_tag = h_col[i]
        fl_tag = fl_col[i]
        if h_tag is not None and 2.0 <= float(h_tag) <= 300.0:
            h_m = float(h_tag)
            n_height_tag += 1
        elif fl_tag is not None and int(fl_tag) >= 1:
            h_m = int(fl_tag) * 3.2
            n_floors_tag += 1
        else:
            if walled[i]:
                base = rng.uniform(7, 12)
            elif role == 6:
                base = rng.uniform(12, 20)
            elif role == 5:
                base = rng.uniform(5, 8)
            elif role in (1, 2):
                if near_primary[i] and rng.random() < 0.25:
                    base = rng.uniform(15, 21)
                else:
                    base = rng.uniform(8, 15)
            elif role in (3, 4):
                base = rng.uniform(6, 12)
            else:
                base = rng.uniform(6, 10)
            h_m = base * (1.0 + (rng.random() * 0.2 - 0.1))
            n_fallback += 1
        h_m = min(300.0, max(2.0, h_m))
        floors = int(fl_tag) if (fl_tag is not None and int(fl_tag) >= 1) \
            else max(1, int(round(h_m / 3.2)))
        if walled[i]:
            c3 = PINK[rng.randrange(len(PINK))]
        else:
            c3 = parse_hex(fac_col[i])
            if c3 is None:
                pal = pal_by_role[role]
                c3 = pal[rng.randrange(len(pal))]
        rc3 = parse_hex(roof_col[i])
        if rc3 is None:
            rc3 = ROOFCOLS[rng.randrange(4)]
        rs = rshape_col[i]
        if rs == "flat":
            rf = 0
        elif rs in ("gabled", "hipped"):
            rf = 2
        else:
            rf = rng.choices([0, 1, 2], weights=[70, 25, 5])[0]
        h_cm[i] = int(round(h_m * 100))
        f_arr[i] = min(120, max(1, floors))
        mh_a[i] = int(round(float(mh_col[i]) * 100)) if mh_col[i] is not None else 0
        cr[i], cg[i], cb[i] = c3
        rr[i], rg[i], rb[i] = rc3
        role_a[i] = role
        rf_a[i] = rf

    ci = np.clip(((cx + 4000) // 400).astype(np.int32), 0, 19).astype(np.uint8)
    cj = np.clip(((cz + 4000) // 400).astype(np.int32), 0, 19).astype(np.uint8)
    df_b = pd.DataFrame({
        "ci": ci, "cj": cj, "h": h_cm, "f": f_arr, "mh": mh_a,
        "cr": cr, "cg": cg, "cb": cb, "rr": rr, "rg": rg, "rb": rb,
        "r": role_a, "rf": rf_a, "nm": nm_col,
        "geometry": shapely.to_wkb(geoms)})
    del geoms, near_primary, walled
    gc.collect()

    # ---- building parts (separate Overture table; emitted with mh) -----------
    n_parts = 0
    pp = os.path.join(common.CACHE, "building_part.parquet")
    if os.path.exists(pp):
        tp = pq.read_table(pp, columns=["names", "height", "min_height", "geometry"])
        if tp.num_rows:
            g = to_local(shapely.from_wkb(np.asarray(tp.column("geometry").to_pylist())))
            tid = shapely.get_type_id(g)
            keepp = np.where(tid == 3)[0]
            g = split_largest(g[keepp])
            pn = [primary_name(tp.column("names").to_pylist()[i]) for i in keepp]
            ph = [tp.column("height").to_pylist()[i] for i in keepp]
            pm = [tp.column("min_height").to_pylist()[i] for i in keepp]
            rows = []
            for k in range(len(g)):
                if g[k].area < 4:
                    continue
                cc = shapely.centroid(g[k])
                x0, z0 = cc.x, cc.y
                if not (-4000 <= x0 <= 4000 and -4000 <= z0 <= 4000):
                    continue
                rng = random.Random(int(round(x0 * 100 + z0 * 100)))
                role = 6 if (pn[k] and MONUMENT_RE.search(pn[k])) else 0
                inside_wall = WALLED_RING.contains(cc)
                if ph[k] is not None and 2.0 <= float(ph[k]) <= 300.0:
                    h_m = float(ph[k])
                else:
                    base = rng.uniform(7, 12) if inside_wall else rng.uniform(6, 10)
                    h_m = base * (1.0 + (rng.random() * 0.2 - 0.1))
                if inside_wall:
                    c3 = PINK[rng.randrange(len(PINK))]
                elif role == 6:
                    c3 = SANDSTONE[rng.randrange(len(SANDSTONE))]
                else:
                    c3 = CREAM[rng.randrange(len(CREAM))]
                rows.append({
                    "ci": min(19, max(0, int((x0 + 4000) // 400))),
                    "cj": min(19, max(0, int((z0 + 4000) // 400))),
                    "h": int(round(h_m * 100)), "f": max(1, int(round(h_m / 3.2))),
                    "mh": int(round(float(pm[k]) * 100)) if pm[k] is not None else 0,
                    "cr": c3[0], "cg": c3[1], "cb": c3[2],
                    "rr": ROOFCOLS[rng.randrange(4)][0],
                    "rg": ROOFCOLS[rng.randrange(4)][1],
                    "rb": ROOFCOLS[rng.randrange(4)][2],
                    "r": role, "rf": 0, "nm": pn[k],
                    "geometry": shapely.to_wkb(g[k])})
            if rows:
                df_b = pd.concat([df_b, pd.DataFrame(rows)], ignore_index=True)
                n_parts = len(rows)
    pq.write_table(pa.Table.from_pandas(df_b, preserve_index=False),
                   os.path.join(OUT, "buildings.parquet"))
    n_build = len(df_b)
    water_count = 0
    water_lvl_range = (0, 0)
    del df_b
    gc.collect()
    print(f"[01] buildings: {n_build} emitted (incl. {n_parts} building_parts); "
          f"heightTag={n_height_tag}, floorsTag={n_floors_tag}, "
          f"fallback={n_fallback}")

    # ---------------- phase 3: water -------------------------------------------
    t = load_theme("water", ["subtype", "geometry"])
    geoms = geom_column(t)
    del t
    geoms = np.asarray(split_parts(geoms), dtype=object)
    geoms = to_local(geoms)
    geoms = shapely.intersection(geoms, WORLD_BOX)
    geoms = np.asarray(split_parts(geoms), dtype=object)
    geoms = geoms[(shapely.get_type_id(geoms) == 3) & (shapely.area(geoms) >= 10.0)]
    lvl_cm = []
    for g in geoms:
        ring = shapely.get_exterior_ring(g)
        nseg = max(2, int(ring.length // 30))
        ds = np.linspace(0.0, ring.length, nseg, endpoint=False)
        pts = shapely.line_interpolate_point(ring, ds)
        elev = dem.sample_abs_xz(shapely.get_x(pts), shapely.get_y(pts))
        lvl_cm.append(int(round((float(np.median(elev)) - h_min_abs) * 100)))
    df_w = pd.DataFrame({"lvl": lvl_cm, "geometry": shapely.to_wkb(geoms)})
    pq.write_table(pa.Table.from_pandas(df_w, preserve_index=False),
                   os.path.join(OUT, "water.parquet"))
    water_count = len(df_w)
    if lvl_cm:
        water_lvl_range = (min(lvl_cm), max(lvl_cm))
    print(f"[01] water: {water_count} polygons (lvl {water_lvl_range[0] / 100:.1f}"
          f"..{water_lvl_range[1] / 100:.1f} m rel)")
    del geoms, df_w
    gc.collect()

    # ---------------- phase 4: zones -------------------------------------------
    zs, zt = [], []
    t = load_theme("land_cover", ["subtype", "geometry"])
    geoms = geom_column(t)
    subs = t.column("subtype").to_pylist()
    del t
    for i in range(len(geoms)):
        if subs[i] not in LC_MAP:
            continue
        for g in split_parts(np.asarray([geoms[i]])):
            zs.append(g)
            zt.append(LC_MAP[subs[i]])
    del geoms, subs
    gc.collect()

    t = load_theme("land_use", ["subtype", "class", "geometry"])
    geoms = geom_column(t)
    subs = t.column("subtype").to_pylist()
    clss = t.column("class").to_pylist()
    del t

    def lu_zone(s, c):
        s, c = s or "", c or ""
        if s in LU_PARK_SUB or c in LU_PARK_CLASS:
            return 0
        if s in LU_FARM_SUB or c in LU_FARM_CLASS:
            return 3
        if s in LU_FOREST_SUB:
            return 1
        if c in LU_BARREN_CLASS:
            return 4
        if s in LU_URBAN_SUB or c in LU_URBAN_CLASS:
            return 6
        return None

    for i in range(len(geoms)):
        z = lu_zone(subs[i], clss[i])
        if z is None:
            continue
        for g in split_parts(np.asarray([geoms[i]])):
            zs.append(g)
            zt.append(z)
    del geoms, subs, clss
    gc.collect()

    # to local frame, clip to world square, split to parts (tags follow parts)
    zs_local = to_local(np.asarray(zs, dtype=object))
    zs_clipped = shapely.intersection(zs_local, WORLD_BOX)
    zs_parts, zt_parts = [], []
    for g, z in zip(zs_clipped, zt):
        for p in split_parts(np.asarray([g])):
            zs_parts.append(p)
            zt_parts.append(z)
    del zs, zt, zs_local, zs_clipped
    gc.collect()
    zs = np.asarray(zs_parts, dtype=object)
    zt = np.asarray(zt_parts, dtype=np.uint8)
    keepz = shapely.area(zs) >= 10.0
    zs, zt = zs[keepz], zt[keepz]
    zone_count = int(keepz.sum())
    df_z = pd.DataFrame({"t": zt, "geometry": shapely.to_wkb(zs)})
    pq.write_table(pa.Table.from_pandas(df_z, preserve_index=False),
                   os.path.join(OUT, "zones.parquet"))
    print(f"[01] zones: {len(zs)} polygons {dict(Counter(zt.tolist()))}")
    del zs, zt, df_z
    gc.collect()

    # ---------------- meta ------------------------------------------------------
    meta.update({
        "thetaDeg": round(math.degrees(common.THETA), 6),
        "rotationDeg": round(common.ROTATION_DEG, 6),
        "hMinAbsM": round(h_min_abs, 3),
        "hMaxRelM": round(h_max_rel, 3),
        "heightCoveragePct": round(100.0 * (n_height_tag + n_floors_tag) / max(1, n_build), 4),
        "heightStats": {"heightTag": n_height_tag, "floorsTag": n_floors_tag,
                        "fallback": n_fallback, "parts": n_parts, "total": int(n_build)},
        "processedCounts": {"buildings": int(n_build), "roads": int(road_count),
                            "waterPolys": int(water_count), "zones": zone_count},
        "waterLvlRangeCm": [int(water_lvl_range[0]), int(water_lvl_range[1])],
        "mappings": {
            "roadClass": {k: common.ROAD_CLASSES[v] for k, v in ROAD_CLASS_MAP.items()},
            "roadSkip": sorted([str(x) for x in ROAD_SKIP_CLASSES]),
            "landCover": LC_MAP,
            "landUseParkSub": sorted(LU_PARK_SUB), "landUseParkClass": sorted(LU_PARK_CLASS),
            "landUseFarmSub": sorted(LU_FARM_SUB), "landUseFarmClass": sorted(LU_FARM_CLASS),
            "landUseForestSub": sorted(LU_FOREST_SUB), "landUseBarrenClass": sorted(LU_BARREN_CLASS),
            "landUseUrbanSub": sorted(LU_URBAN_SUB), "landUseUrbanClass": sorted(LU_URBAN_CLASS),
        },
    })
    common.write_meta(meta)
    print("[01] DONE. meta.json written.")


if __name__ == "__main__":
    main()
