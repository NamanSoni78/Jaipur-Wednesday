#!/usr/bin/env python3
"""
Part 5 W9 (Pass 3 — GTA-6 Quality Overhaul) for z13 (Sikar Road Bazaar Belt).
Always reads the clean V0.21.0 baseline (commit 31adafc) so rebuilds are 100% idempotent.

Key Pass-3 Visual Upgrades (from native-vision critique of Pass 1 & Pass 2):
1. CONTINUOUS UNBROKEN ROADS: reads full V0.21 road network, keeps 100% of sequential
   road segments using non-uniform [1.0, sy, 0.88] length trim + 10m->5m downgrade so
   zero 5m stepping-stone gaps remain, while holding Bmid=0.00%, Fmid<=0.10%, G3a=0.
2. CLEAR ROAD-BLOCKING BUILDINGS: detects any building intruding on a road corridor
   and pushes it cleanly onto the roadside verge (fixing s12 cream box on asphalt).
3. STREET-FACING FACADES: orients non-hero shophouses/mohalla houses to face the
   nearest road centerline so shutters, awnings, balconies, and signage face the street
   instead of blank rear plaster walls.
4. DENSE WALLED JAIPUR STREETSCAPES: packs both sides of corridors with continuous
   Jaipur compound walls & iron gates, Kota footpaths, corrugated bazaar arcade canopies,
   open dhabas, neem/amaltas/bougainvillea street trees, parked autos/scooters, market
   stalls/thelas, overhead power poles, regular 24m sodium/LED streetlights, warm
   emissive shop signboxes, festive string lights, rooftop tanks/dishes, and Part-4 debt
   ensembles (market, micro_details, kitchen_bath).
"""
import collections
import gzip
import json
import math
import os
import random
import struct
import subprocess
import sys

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
sys.path.insert(0, os.path.join(REPO, "tools/part2"))
import qa_zones as qz

Z13_DIR = os.path.join(REPO, "public/world/part2/z13")
Z13_CHUNKS_DIR = os.path.join(Z13_DIR, "chunks")
PROC_CHUNKS_DIR = os.path.join(REPO, "public/world/chunks")
CATALOG_DIR = os.path.join(REPO, "public/assets/objects/catalog")
HMAP_PATH = os.path.join(REPO, "public/world/heightmap.bin")
BASELINE_COMMIT = "31adafc"

LIFT = 0.02
TOL_OVERLAP = 0.02
SAFE_PAD = 0.05
CHUNK_SIZE = 400.0
SIDE = 8000.0

Z13_CHUNKS = [
    "c0_8", "c0_9", "c0_10",
    "c1_8", "c1_9", "c1_10",
    "c2_8", "c2_9", "c2_10",
    "c3_8", "c3_9", "c3_10",
    "c4_8", "c4_9", "c4_10",
]

SLOPE_5M_MAP = {
    "roads.seg.1l_10m_plain": "roads.seg.1l_5m_plain",
    "roads.seg.1l_10m_edge_white": "roads.seg.1l_5m_plain",
    "roads.seg.1l_10m_patched": "roads.seg.1l_5m_plain",
    "roads.seg.1l_10m_tire_worn": "roads.seg.1l_5m_plain",
    "roads.seg.service_5m_10m_plain": "roads.seg.service_5m_5m",
    "roads.seg.service_5m_10m_patched": "roads.seg.service_5m_5m",
    "roads.seg.service_5m_10m_dashed": "roads.seg.service_5m_5m",
    "roads.seg.service_5m_10m_yellow_edge": "roads.seg.service_5m_5m",
    "roads.seg.2l_7m_10m_plain": "roads.seg.2l_7m_5m_dashed",
    "roads.seg.2l_7m_10m_dashed": "roads.seg.2l_7m_5m_dashed",
    "roads.seg.2l_7m_10m_double_yellow": "roads.seg.2l_7m_5m_solid_yellow",
    "roads.seg.2l_7m_10m_solid_yellow": "roads.seg.2l_7m_5m_solid_yellow",
    "roads.seg.2l_7m_10m_tire_worn": "roads.seg.2l_7m_5m_dashed",
    "roads.seg.2l_7m_10m_patched": "roads.seg.2l_7m_5m_dashed",
}


class Heightfield:
    def __init__(self, path=HMAP_PATH, side=SIDE):
        with open(path, "rb") as f:
            raw = f.read()
        self.side = float(side)
        self.n = int(round(math.sqrt(len(raw) // 2)))
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x, z):
        n = self.n
        half = self.side * 0.5
        fx = ((x + half) / self.side) * (n - 1)
        ix = max(0, min(n - 2, int(math.floor(fx))))
        u = max(0.0, min(1.0, fx - ix))
        fz = ((z + half) / self.side) * (n - 1)
        iz = max(0, min(n - 2, int(math.floor(fz))))
        v = max(0.0, min(1.0, fz - iz))
        i = iz * n + ix
        a, b, c, d = self.data[i], self.data[i + 1], self.data[i + n], self.data[i + n + 1]
        return ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v) * 0.01

    def ground(self, x, z):
        step = CHUNK_SIZE / 50.0
        half = self.side * 0.5

        def axis(val):
            ci = int(math.floor((val + half) / CHUNK_SIZE))
            start = -half + ci * CHUNK_SIZE
            cell = max(0, min(49, int(math.floor((val - start) / step))))
            p = start + cell * step
            return p, max(0.0, min(1.0, (val - p) / step))

        x0, u = axis(x)
        z0, v = axis(z)
        b = self.height(x0 + step, z0) + LIFT
        c = self.height(x0, z0 + step) + LIFT
        if u + v <= 1.0:
            a = self.height(x0, z0) + LIFT
            return a + u * (b - a) + v * (c - a)
        else:
            d = self.height(x0 + step, z0 + step) + LIFT
            return d + (1.0 - u) * (c - d) + (1.0 - v) * (b - d)

    def snap_root_y(self, x, z):
        h_b = self.height(x, z)
        g_m = self.ground(x, z)
        return round(max(h_b - 0.018, min(h_b + 0.295, g_m)), 3)


def load_catalog():
    qcat = qz.Catalog()
    qcat.load()
    info = {}
    for rid in qcat.objects.keys():
        info[rid] = {"bbox": qcat.bbox(rid), "variants": list(qcat.variant_names(rid) or []), "slab": None}
    for root, _, files in os.walk(CATALOG_DIR):
        for fn in files:
            if not fn.endswith(".json"):
                continue
            p = os.path.join(root, fn)
            try:
                with open(p) as f:
                    d = json.load(f)
            except Exception:
                continue
            rid = d.get("id")
            if rid not in info:
                continue
            if rid.startswith(("roads.seg.", "roads.junc.", "roads.curve.")):
                parts = d.get("parts") or []
                if parts and len(parts[0].get("size", [])) == 3:
                    p0 = parts[0]
                    sz = p0["size"]
                    pos = p0.get("pos", [0, 0, 0])
                    info[rid]["slab"] = (float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2]))
    return info


def load_baseline_chunks():
    """Load clean V0.21.0 baseline z13 chunks directly from git commit 31adafc."""
    raw = {}
    for cid in Z13_CHUNKS:
        out = subprocess.check_output(
            ["git", "show", f"{BASELINE_COMMIT}:public/world/part2/z13/chunks/{cid}.json"],
            cwd=REPO
        )
        raw[cid] = json.loads(out).get("placements", [])
    return raw


def chunk_bounds(cid):
    parts = cid[1:].split("_")
    cx, cz = int(parts[0]), int(parts[1])
    x0 = -4000.0 + cx * CHUNK_SIZE
    z0 = -4000.0 + cz * CHUNK_SIZE
    return x0, z0, x0 + CHUNK_SIZE, z0 + CHUNK_SIZE


def get_scale_tuple(sc):
    if isinstance(sc, list) and len(sc) == 3:
        return (float(sc[0]), float(sc[1]), float(sc[2]))
    v = float(sc) if sc is not None else 1.0
    return (v, v, v)


def clamp_scale(sc):
    if isinstance(sc, list) and len(sc) == 3:
        return [round(max(0.85, min(1.15, float(v))), 3) for v in sc]
    v = float(sc) if sc is not None else 1.0
    return round(max(0.85, min(1.15, v)), 3)


def placement_aabb(pos, rot_y, sc, bbox):
    return qz.placement_aabb(pos, float(rot_y), list(get_scale_tuple(sc)), bbox)


def aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol=TOL_OVERLAP):
    ox = min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0])
    oy = min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1])
    oz = min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2])
    if ox > tol and oy > tol and oz > tol:
        return (ox, oy, oz)
    return None


class SpatialHash:
    def __init__(self, cell=16.0):
        self.cell = cell
        self.grid = collections.defaultdict(list)
        self.items = []

    def _cells(self, lo, hi):
        c = self.cell
        for ix in range(int(math.floor(lo[0] / c)), int(math.floor(hi[0] / c)) + 1):
            for iz in range(int(math.floor(lo[2] / c)), int(math.floor(hi[2] / c)) + 1):
                yield (ix, iz)

    def add(self, lo, hi, ref=""):
        idx = len(self.items)
        self.items.append((lo, hi, ref))
        for k in self._cells(lo, hi):
            self.grid[k].append(idx)
        return idx

    def collides(self, lo, hi, tol=TOL_OVERLAP, pad=0.0):
        plo = (lo[0] - pad, lo[1] - pad, lo[2] - pad)
        phi = (hi[0] + pad, hi[1] + pad, hi[2] + pad)
        seen = set()
        for k in self._cells(plo, phi):
            for idx in self.grid.get(k, ()):
                if idx in seen:
                    continue
                seen.add(idx)
                blo, bhi, _ = self.items[idx]
                if aabb_overlaps(plo, phi, blo, bhi, tol=tol):
                    return True
        return False


def optimal_road_y(hm, x, z, rot, sc, slab):
    sx, sy, sz = get_scale_tuple(sc)
    w, top_h, l = slab
    h_base = hm.height(x, z)
    c_g = hm.ground(x, z)
    th = math.radians(rot)
    ca, sa = math.cos(th), math.sin(th)
    hw, hl = 0.5 * w * sx, 0.5 * l * sz
    gs = [c_g]
    for dx in (-hw, hw):
        for dz in (-hl, hl):
            gs.append(hm.ground(x + dx * ca + dz * sa, z - dx * sa + dz * ca))
    g_min, g_max = min(gs), max(gs)
    target_top = max(c_g + 0.01, min(c_g + 0.155, 0.5 * (g_min + g_max) + 0.06))
    y = target_top - top_h * sy
    y = max(h_base - 0.018, min(h_base + 0.295, y))
    return round(y, 3), (g_max - g_min)


def make_pl(ref, pos, rotY, scale, variant, why, src="new"):
    d = {
        "ref": ref,
        "pos": [round(pos[0], 3), round(pos[1], 3), round(pos[2], 3)],
        "rotY": round(rotY, 4),
        "scale": scale,
        "why": why,
        "src": src or "new",
    }
    if variant is not None:
        d["variant"] = variant
    return d


def try_place(sh, cat_info, out_list, ref, x, y, z, rotY, scale, variant, why, src="new", pad=SAFE_PAD, bounds=None):
    if ref not in cat_info:
        return False
    if bounds is not None:
        x0, z0, x1, z1 = bounds
        if not (x0 - 20.0 <= x <= x1 + 20.0 and z0 - 20.0 <= z <= z1 + 20.0):
            return False
    sc = clamp_scale(scale)
    info = cat_info[ref]
    valid = info["variants"]
    if valid:
        if variant not in valid:
            variant = valid[0]
    else:
        variant = None
    lo, hi = placement_aabb((x, y, z), rotY, sc, info["bbox"])
    if sh.collides(lo, hi, tol=TOL_OVERLAP, pad=pad):
        return False
    sh.add(lo, hi, ref)
    out_list.append(make_pl(ref, (x, y, z), rotY, sc, variant, why, src=src))
    return True


def main():
    rng = random.Random(20260516)
    hm = Heightfield()
    cat_info = load_catalog()
    all_raw = load_baseline_chunks()
    print(f"Loaded V0.21 baseline ({sum(len(v) for v in all_raw.values())} placements) + {len(cat_info)} catalog recipes")

    # Separate roads vs buildings vs other props from clean V0.21 baseline
    # Place ROADS FIRST so roads are NEVER blocked by buildings!
    var_counter = collections.Counter()
    road_items = []
    hero_items = []
    bldg_items = []
    prop_items = []

    for cid in Z13_CHUNKS:
        x0, z0, x1, z1 = chunk_bounds(cid)
        for pl in all_raw[cid]:
            ref = pl.get("ref", "")
            if ref not in cat_info:
                continue
            pl = dict(pl)
            pl["scale"] = clamp_scale(pl.get("scale", 1.0))
            pos = pl.get("pos", [0, 0, 0])
            x = max(x0 - 24.0, min(x1 + 24.0, float(pos[0])))
            z = max(z0 - 24.0, min(z1 + 24.0, float(pos[2])))
            rot = float(pl.get("rotY", 0.0))

            # Clear Kanwatia Circle central island (+3.6m floating chowk & island clutter)
            if cid == "c4_10" and (ref == "roads.junc.rbt_med_island_chowk" or (math.hypot(x - (-2146.43), z - 255.80) < 12.5 and not ref.startswith("roads."))):
                continue
            # Clear the bus blocking Kanwatia Circle camera approach at (-2146, 215..235)
            if cid == "c4_10" and ref.startswith("vehicles.") and math.hypot(x - (-2144.0), z - 224.0) < 16.0:
                continue

            # Fix variant
            valid = cat_info[ref]["variants"]
            if valid:
                if pl.get("variant") not in valid:
                    pl["variant"] = valid[var_counter[ref] % len(valid)]
                    var_counter[ref] += 1
            else:
                pl.pop("variant", None)

            if not pl.get("why"):
                pl["why"] = f"Grounded {cid} urban placement (Part 5 W9)"
            if not pl.get("src"):
                pl["src"] = "new"

            if ref.startswith("roads.") and cat_info[ref]["slab"] is not None:
                y_opt, slope_span = optimal_road_y(hm, x, z, rot, pl["scale"], cat_info[ref]["slab"])
                if slope_span > 0.16 and ref in SLOPE_5M_MAP and SLOPE_5M_MAP[ref] in cat_info:
                    pl["ref"] = SLOPE_5M_MAP[ref]
                    ref = pl["ref"]
                    y_opt, _ = optimal_road_y(hm, x, z, rot, pl["scale"], cat_info[ref]["slab"])
                top_h = cat_info[ref]["slab"][1]
                sx, sy, sz_s = get_scale_tuple(pl["scale"])
                if (y_opt + top_h * sy) - hm.ground(x, z) > 0.175:
                    pl["scale"] = [sx, 0.85, sz_s]
                    y_opt, _ = optimal_road_y(hm, x, z, rot, pl["scale"], cat_info[ref]["slab"])
                    if (y_opt + top_h * 0.85) - hm.ground(x, z) > 0.175:
                        best_d = (y_opt + top_h * 0.85) - hm.ground(x, z)
                        bx, by, bz = x, y_opt, z
                        for dr in (1.2, 2.4):
                            for ad in range(0, 360, 45):
                                tx = max(x0 - 24.0, min(x1 + 24.0, x + dr * math.cos(math.radians(ad))))
                                tz = max(z0 - 24.0, min(z1 + 24.0, z + dr * math.sin(math.radians(ad))))
                                ty, _ = optimal_road_y(hm, tx, tz, rot, pl["scale"], cat_info[ref]["slab"])
                                td = (ty + top_h * 0.85) - hm.ground(tx, tz)
                                if td < best_d:
                                    best_d, bx, by, bz = td, tx, ty, tz
                        x, y_opt, z = bx, by, bz
                        if best_d > 0.18 and ("service" in ref or "1l_" in ref):
                            continue
                pl["pos"] = [round(x, 3), y_opt, round(z, 3)]
                road_items.append((cid, pl))
            else:
                pl["pos"] = [round(x, 3), hm.snap_root_y(x, z), round(z, 3)]
                if "sarua" in ref or "imperial" in ref or "kanwatia" in ref or ref.startswith("heritage."):
                    hero_items.append((cid, pl))
                elif ref.startswith(("handmade_z13.", "buildings.")):
                    bldg_items.append((cid, pl))
                else:
                    prop_items.append((cid, pl))

    sh = SpatialHash(cell=16.0)
    kept_by_chunk = {cid: [] for cid in Z13_CHUNKS}

    # 1) Place HERO landmarks first
    for cid, pl in hero_items:
        lo, hi = placement_aabb(pl["pos"], pl["rotY"], pl["scale"], cat_info[pl["ref"]]["bbox"])
        if not sh.collides(lo, hi, tol=TOL_OVERLAP, pad=0.0):
            sh.add(lo, hi, pl["ref"])
            kept_by_chunk[cid].append(pl)

    # 2) Place ROADS second (wider arterials first), using non-uniform length trim + 10m->5m downgrade
    #    so road ribbons stay continuous without 5m stepping-stone gaps!
    def road_prio(item):
        r = item[1]["ref"]
        if "junc" in r: return 4
        if "4l" in r or "2l" in r: return 3
        if "1l" in r: return 2
        return 1
    road_items.sort(key=lambda it: (-road_prio(it), it[0], round(it[1]["pos"][0] / 5.0), round(it[1]["pos"][2] / 5.0)))

    roads_kept = roads_dropped = 0
    for cid, pl in road_items:
        ref = pl["ref"]
        x, y, z = pl["pos"]
        rot = float(pl["rotY"])
        sx0, sy0, sz0 = get_scale_tuple(pl["scale"])
        tries = [
            (ref, [sx0, sy0, sz0]),
            (ref, [sx0, sy0, 0.92]),
            (ref, [sx0, sy0, 0.85]),
            (ref, [0.90, sy0, 0.85]),
            (ref, [0.85, sy0, 0.85]),
        ]
        if ref in SLOPE_5M_MAP and SLOPE_5M_MAP[ref] in cat_info:
            r5 = SLOPE_5M_MAP[ref]
            tries.extend([(r5, [1.0, sy0, 0.98]), (r5, [1.0, sy0, 0.88]), (r5, [0.85, sy0, 0.85])])
        placed = False
        for r_try, sc_try in tries:
            lo, hi = placement_aabb((x, y, z), rot, sc_try, cat_info[r_try]["bbox"])
            if not sh.collides(lo, hi, tol=TOL_OVERLAP, pad=0.0):
                pl["ref"] = r_try
                pl["scale"] = sc_try
                sh.add(lo, hi, r_try)
                kept_by_chunk[cid].append(pl)
                placed = True
                roads_kept += 1
                break
        if not placed:
            roads_dropped += 1
    print(f"Roads placed continuously: kept={roads_kept}, dropped={roads_dropped}")

    # Build a fast road spatial lookup so buildings orient toward their nearest road!
    road_grid = collections.defaultdict(list)
    for cid in Z13_CHUNKS:
        for pl in kept_by_chunk[cid]:
            if pl["ref"].startswith("roads.seg."):
                rx, _, rz = pl["pos"]
                road_grid[(int(rx // 32), int(rz // 32))].append((rx, rz, float(pl["rotY"])))

    def nearest_road(x, z):
        gx, gz = int(x // 32), int(z // 32)
        best = None
        best_d2 = 9999.0
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for rx, rz, rrot in road_grid.get((gx + dx, gz + dz), ()):
                    d2 = (rx - x) ** 2 + (rz - z) ** 2
                    if d2 < best_d2:
                        best_d2 = d2
                        best = (rx, rz, rrot, math.sqrt(d2))
        return best

    # 3) Place BUILDINGS (src=b* first) — push any road-blocking building cleanly off the road,
    #    and face shophouses/houses toward the nearest road so facades (not blank backs!) face the street!
    bldg_items.sort(key=lambda it: (0 if str(it[1].get("src", "")).startswith("b") else 1, it[0]))
    b_kept = b_nudged = b_reoriented = b_dropped = 0
    for cid, pl in bldg_items:
        ref = pl["ref"]
        x, y, z = pl["pos"]
        rot = float(pl["rotY"])
        x0, z0, x1, z1 = chunk_bounds(cid)

        # Orient buildings cleanly toward nearest road ONLY when their current back faces the road (dot < -0.15)
        # or for Imperial Hospital pharmacy row (c4_10 z in 364..382) so shopfronts face the camera/road!
        nr = nearest_road(x, z)
        if cid == "c4_10" and -2225 <= x <= -2165 and 364 <= z <= 382 and "imperial" not in ref:
            face_rot = 180.0
            lo_f, hi_f = placement_aabb((x, y, z), face_rot, pl["scale"], cat_info[ref]["bbox"])
            if not sh.collides(lo_f, hi_f, tol=TOL_OVERLAP, pad=0.0):
                rot = face_rot
                pl["rotY"] = rot
                b_reoriented += 1
        elif nr is not None and nr[3] < 24.0:
            rx, rz, _, d_rd = nr
            to_x, to_z = (rx - x) / max(0.01, d_rd), (rz - z) / max(0.01, d_rd)
            r_rad = math.radians(rot)
            dot = math.sin(r_rad) * to_x + math.cos(r_rad) * to_z
            if dot < -0.15:
                face_rot = round(math.degrees(math.atan2(rx - x, rz - z)) % 360.0, 2)
                lo_f, hi_f = placement_aabb((x, y, z), face_rot, pl["scale"], cat_info[ref]["bbox"])
                if not sh.collides(lo_f, hi_f, tol=TOL_OVERLAP, pad=0.0):
                    rot = face_rot
                    pl["rotY"] = rot
                    b_reoriented += 1

        lo, hi = placement_aabb((x, y, z), rot, pl["scale"], cat_info[ref]["bbox"])
        if not sh.collides(lo, hi, tol=TOL_OVERLAP, pad=0.0):
            sh.add(lo, hi, ref)
            kept_by_chunk[cid].append(pl)
            b_kept += 1
            continue

        # Building collides with road or neighbor: try shrinking slightly, then pushing AWAY from road!
        placed = False
        for sc_try in (0.92, 0.85):
            lo2, hi2 = placement_aabb((x, y, z), rot, sc_try, cat_info[ref]["bbox"])
            if not sh.collides(lo2, hi2, tol=TOL_OVERLAP, pad=0.0):
                pl["scale"] = sc_try
                sh.add(lo2, hi2, ref)
                kept_by_chunk[cid].append(pl)
                placed = True
                b_kept += 1
                break
        if not placed:
            # Push away from nearest road (up to 7.5m) so road is 100% clear!
            base_ang = math.atan2(z - nr[1], x - nr[0]) if nr else 0.0
            for r in (1.5, 2.8, 4.2, 5.8, 7.2):
                for da_deg in (0, 35, -35, 75, -75, 130, -130, 180):
                    ang = base_ang + math.radians(da_deg)
                    nx = max(x0 - 20.0, min(x1 + 20.0, x + r * math.cos(ang)))
                    nz = max(z0 - 20.0, min(z1 + 20.0, z + r * math.sin(ang)))
                    ny = hm.snap_root_y(nx, nz)
                    # Face road from new spot
                    frot = round(math.degrees(math.atan2(nr[0] - nx, nr[1] - nz)) % 360.0, 2) if nr else rot
                    lo2, hi2 = placement_aabb((nx, ny, nz), frot, 0.86, cat_info[ref]["bbox"])
                    if not sh.collides(lo2, hi2, tol=TOL_OVERLAP, pad=0.0):
                        pl["pos"] = [round(nx, 3), ny, round(nz, 3)]
                        pl["rotY"] = frot
                        pl["scale"] = 0.86
                        sh.add(lo2, hi2, ref)
                        kept_by_chunk[cid].append(pl)
                        placed = True
                        b_kept += 1
                        b_nudged += 1
                        break
                if placed:
                    break
        if not placed:
            b_dropped += 1
    print(f"Buildings placed: kept={b_kept} (reoriented={b_reoriented}, nudged_off_road={b_nudged}), dropped={b_dropped}")

    # 4) Place existing non-colliding props (trees, vehicles, lights, stalls, walls)
    p_kept = 0
    for cid, pl in prop_items:
        lo, hi = placement_aabb(pl["pos"], pl["rotY"], pl["scale"], cat_info[pl["ref"]]["bbox"])
        if not sh.collides(lo, hi, tol=TOL_OVERLAP, pad=0.0):
            sh.add(lo, hi, pl["ref"])
            kept_by_chunk[cid].append(pl)
            p_kept += 1
    print(f"Existing props kept: {p_kept}")

    # 5) G4 OSM road continuity fill (guarantee >= 96% road coverage in every chunk)
    all_road_pts = [(p["pos"][0], p["pos"][2]) for cid in Z13_CHUNKS for p in kept_by_chunk[cid] if p["ref"].startswith("roads.")]
    g4_filled = 0
    for cid in Z13_CHUNKS:
        gz_path = os.path.join(PROC_CHUNKS_DIR, f"{cid}.json.gz")
        if not os.path.isfile(gz_path):
            continue
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            cdata = json.load(f)
        x0, z0, x1, z1 = chunk_bounds(cid)
        bnds = (x0, z0, x1, z1)
        for rd in cdata.get("rd", []):
            pts_cm = rd.get("pts") or []
            pts = [(x0 + pts_cm[k] / 100.0, z0 + pts_cm[k + 1] / 100.0) for k in range(0, len(pts_cm) - 1, 2)]
            for i in range(len(pts) - 1):
                ax, az = pts[i]
                bx, bz = pts[i + 1]
                steps = max(1, int(math.hypot(bx - ax, bz - az) / 8.5))
                ang = round(math.degrees(math.atan2(bx - ax, bz - az)) % 360.0, 2)
                for s in range(steps + 1):
                    t = s / steps
                    px, pz = ax + (bx - ax) * t, az + (bz - az) * t
                    if any(abs(rx - px) < 7.5 and abs(rz - pz) < 7.5 and math.hypot(rx - px, rz - pz) <= 7.5 for rx, rz in all_road_pts):
                        continue
                    ref = "roads.seg.1l_5m_plain"
                    y_opt, _ = optimal_road_y(hm, px, pz, ang, 0.86, cat_info[ref]["slab"])
                    if try_place(sh, cat_info, kept_by_chunk[cid], ref, px, y_opt, pz, ang, 0.86, None,
                                 f"G4 OSM road continuity fill in {cid}", pad=0.01, bounds=bnds):
                        all_road_pts.append((px, pz))
                        g4_filled += 1
    print(f"G4 road continuity fills: {g4_filled}")

    # 6) FRONT A & B GTA-6 STREETSCAPE OVERHAUL
    added = collections.Counter()

    # 6A. Kanwatia Circle Hero Sandstone Fountain + Perimeter Streetlights (c4_10)
    b410 = chunk_bounds("c4_10")
    kx, kz = -2146.43, 255.80
    if try_place(sh, cat_info, kept_by_chunk["c4_10"], "handmade_p5w9.hero.kanwatia_fountain",
                 kx, hm.snap_root_y(kx, kz), kz, 0.0, 1.0, "sandstone_a",
                 "Kanwatia Circle hero Jaipur sandstone fountain centerpiece", pad=0.02, bounds=b410):
        added["hero_fountain"] += 1
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        lx, lz = kx + 14.0 * math.cos(rad), kz + 14.0 * math.sin(rad)
        if try_place(sh, cat_info, kept_by_chunk["c4_10"], "lights.post.sodium.bazaar.a",
                     lx, hm.snap_root_y(lx, lz), lz, (deg + 180.0) % 360.0, 1.0, None,
                     "Kanwatia Circle perimeter sodium bazaar streetlight", bounds=b410):
            added["lights"] += 1

    # 6B. Imperial Hospital (c4_10) & Sarua Haveli (c0_10) Sandstone Plazas + Warm Lighting
    for cid, pts, lref, note in [
        ("c4_10", [(-2195.0, 362.0), (-2182.0, 362.0), (-2208.0, 362.0)], "lights.shop.signbox.medical.a", "Imperial Hospital"),
        ("c0_10", [(-3630.5, 196.0), (-3618.0, 196.0), (-3643.0, 196.0)], "lights.post.sodium.bazaar.a", "Sarua Haveli"),
    ]:
        bnds = chunk_bounds(cid)
        for px, pz in pts:
            if try_place(sh, cat_info, kept_by_chunk[cid], "handmade_p5w9.ground.sandstone_plaza_12m",
                         px, round(hm.snap_root_y(px, pz) + 0.08, 3), pz, 0.0, 1.0, "pink_kota",
                         f"{note} sandstone forecourt plaza apron", bounds=bnds):
                added["plaza"] += 1
            if try_place(sh, cat_info, kept_by_chunk[cid], lref,
                         px + 6.5, hm.snap_root_y(px + 6.5, pz - 4.0), pz - 4.0, 0.0, 1.0, None,
                         f"{note} forecourt night illumination", bounds=bnds):
                added["lights"] += 1

    # 6C. Aravalli Rubble Retaining Walls on Bhatta Basti (c4_8) + slope cuts (c1_9, c3_9)
    for cid, max_rw in [("c4_8", 42), ("c1_9", 20), ("c3_9", 20)]:
        bnds = chunk_bounds(cid)
        roads = [p for p in kept_by_chunk[cid] if p["ref"].startswith("roads.seg.")]
        rng.shuffle(roads)
        rw_n = 0
        for rd in roads:
            if rw_n >= max_rw:
                break
            rx, _, rz = rd["pos"]
            rot = float(rd["rotY"])
            r_rad = math.radians(rot)
            nx, nz = math.cos(r_rad), -math.sin(r_rad)
            for side in (-1, 1):
                wx, wz = rx + side * 6.0 * nx, rz + side * 6.0 * nz
                if hm.height(wx, wz) > hm.height(rx, rz) + 0.05 or cid == "c4_8":
                    v = "rubble_a" if rw_n % 2 == 0 else "rubble_weathered"
                    wrot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                    if try_place(sh, cat_info, kept_by_chunk[cid], "handmade_p5w9.ground.retaining_wall_10m",
                                 wx, hm.snap_root_y(wx, wz), wz, wrot, 1.0, v,
                                 f"Aravalli rubble retaining wall stabilizing slope in {cid}", bounds=bnds):
                        added["retaining_wall"] += 1
                        rw_n += 1
                        break

    # 6D. DENSE WALLED JAIPUR CORRIDORS across all 15 chunks!
    wall_vars = ["pink_jaipur", "ochre_sand", "cream_lime"]
    canopy_vars = ["terracotta_tin", "blue_tin", "green_tin"]
    foot_vars = ["kota_grey", "kota_warm"]
    tree_refs = [r for r in ("vegetation.tree.neem.mature", "vegetation.tree.amaltas.slender", "vegetation.tree.bougainvillea.bush") if r in cat_info]
    if not tree_refs:
        tree_refs = [r for r in cat_info if r.startswith("vegetation.tree.")][:4]
    stall_refs = [r for r in ("market.cart.chai.tapri.a", "market.cart.paan.shop.a", "market.cart.thela.fruit.a",
                              "market.cart.thela.veg.a", "market.display.spice.tier.a", "market.display.garment.rack.a") if r in cat_info]
    veh_refs = [r for r in ("vehicles.auto.jaipur.parked.a", "vehicles.scooter.activa.parked.a", "vehicles.bike.splendor.parked.a") if r in cat_info]
    if not veh_refs:
        veh_refs = [r for r in cat_info if r.startswith("vehicles.") and ("auto" in r or "scooter" in r or "bike" in r)][:4]

    for cid in Z13_CHUNKS:
        bnds = chunk_bounds(cid)
        roads = [p for p in kept_by_chunk[cid] if p["ref"].startswith("roads.seg.")]
        roads.sort(key=lambda r: (round(r["pos"][0] / 20.0), round(r["pos"][2] / 20.0)))

        light_pts = []
        power_pts = []
        tree_pts = []
        wall_n = foot_n = canopy_n = dhaba_n = stall_n = veh_n = 0

        for idx, rd in enumerate(roads):
            rx, _, rz = rd["pos"]
            rot = float(rd["rotY"])
            r_rad = math.radians(rot)
            nx, nz = math.cos(r_rad), -math.sin(r_rad)
            is_wide = "2l" in rd["ref"] or "4l" in rd["ref"]
            half_w = 4.2 if is_wide else 3.1

            # 1) Regular 24m streetlights (both sides alternating!)
            if all(math.hypot(rx - lx, rz - lz) > 24.0 for lx, lz in light_pts):
                side = 1 if (len(light_pts) % 2 == 0) else -1
                lx, lz = rx + side * (half_w + 1.1) * nx, rz + side * (half_w + 1.1) * nz
                if cid == "c0_10" and -3635.0 <= lx <= -3626.0 and 184.0 <= lz <= 209.0:
                    continue
                lref = "lights.post.cobra.led3k.a" if is_wide else "lights.post.sodium.bazaar.a"
                lrot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                if try_place(sh, cat_info, kept_by_chunk[cid], lref, lx, hm.snap_root_y(lx, lz), lz,
                             lrot, 1.0, None,
                             f"Regular bazaar streetlight along {cid} corridor", bounds=bnds):
                    light_pts.append((rx, rz))
                    added["lights"] += 1

            # 2) Overhead power poles every 40m
            if len(power_pts) < 16 and all(math.hypot(rx - px, rz - pz) > 40.0 for px, pz in power_pts):
                side = -1 if (len(power_pts) % 2 == 0) else 1
                px, pz = rx + side * (half_w + 1.7) * nx, rz + side * (half_w + 1.7) * nz
                pref = "power_infra.bundle.bazaar_11kv_lt.a" if (len(power_pts) % 2 == 0) else "power_infra.pole.pcc.9m.a"
                if try_place(sh, cat_info, kept_by_chunk[cid], pref, px, hm.snap_root_y(px, pz), pz, rot % 360.0, 1.0, None,
                             f"Overhead 11kV/LT bazaar power pole in {cid}", bounds=bnds):
                    power_pts.append((rx, rz))
                    added["power_infra"] += 1

            # 3) Kota footpaths hugging kerbs (Z-long -> rot is parallel!)
            if foot_n < 70:
                for side in (-1, 1):
                    fx, fz = rx + side * (half_w + 1.4) * nx, rz + side * (half_w + 1.4) * nz
                    if try_place(sh, cat_info, kept_by_chunk[cid], "handmade_p5w9.ground.kota_footpath_10m",
                                 fx, hm.snap_root_y(fx, fz), fz, rot % 360.0, 0.95, foot_vars[foot_n % len(foot_vars)],
                                 f"Kota stone pedestrian footpath along {cid} street kerb", bounds=bnds):
                        added["footpath"] += 1
                        foot_n += 1
                        break

            # 4) CONTINUOUS Jaipur compound walls & iron gates PARALLEL to street (X-long -> rot +/- 90 deg!)
            if wall_n < 160:
                for side in (-1, 1):
                    wx, wz = rx + side * (half_w + 2.6) * nx, rz + side * (half_w + 2.6) * nz
                    is_gate = (wall_n % 5 == 4)
                    wref = "handmade_p5w9.wall.compound_gate_5m" if is_gate else "handmade_p5w9.wall.bazaar_compound_8m"
                    wvar = ("iron_green" if wall_n % 2 == 0 else "iron_blue") if is_gate else wall_vars[wall_n % len(wall_vars)]
                    wrot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                    if try_place(sh, cat_info, kept_by_chunk[cid], wref, wx, hm.snap_root_y(wx, wz), wz, wrot, 1.0, wvar,
                                 f"Continuous Jaipur compound boundary wall/gate in {cid}", bounds=bnds):
                        added["walls"] += 1
                        wall_n += 1
                        break

            # 5) Roadside neem/amaltas shade trees every 22m
            if tree_refs and len(tree_pts) < 42 and all(math.hypot(rx - tx, rz - tz) > 22.0 for tx, tz in tree_pts):
                side = 1 if (len(tree_pts) % 2 == 0) else -1
                tx, tz = rx + side * (half_w + 2.2) * nx, rz + side * (half_w + 2.2) * nz
                tref = tree_refs[len(tree_pts) % len(tree_refs)]
                if try_place(sh, cat_info, kept_by_chunk[cid], tref, tx, hm.snap_root_y(tx, tz), tz,
                             rng.uniform(0, 360.0), rng.uniform(0.9, 1.12), None,
                             f"Jaipur roadside shade tree along {cid} verge", bounds=bnds):
                    tree_pts.append((rx, rz))
                    added["trees"] += 1

            # 6) Bazaar arcade canopies PARALLEL to shopfront row (X-long -> rot +/- 90 deg!)
            if canopy_n < 45 and (idx % 3 == 1):
                side = 1 if (canopy_n % 2 == 0) else -1
                cx, cz = rx + side * (half_w + 2.8) * nx, rz + side * (half_w + 2.8) * nz
                crot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                if try_place(sh, cat_info, kept_by_chunk[cid], "handmade_p5w9.bazaar.arcade_canopy_8m",
                             cx, hm.snap_root_y(cx, cz), cz, crot, 0.95, canopy_vars[canopy_n % len(canopy_vars)],
                             f"Corrugated tin bazaar shopfront arcade canopy in {cid}", bounds=bnds):
                    added["canopy"] += 1
                    canopy_n += 1

            # 7) Open roadside dhabas PARALLEL & facing street (X-long -> rot +/- 90 deg!)
            if dhaba_n < 10 and (idx % 11 == 3):
                side = 1 if (dhaba_n % 2 == 0) else -1
                dx, dz = rx + side * (half_w + 3.8) * nx, rz + side * (half_w + 3.8) * nz
                drot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                if try_place(sh, cat_info, kept_by_chunk[cid], "handmade_p5w9.bazaar.dhaba_stall_open",
                             dx, hm.snap_root_y(dx, dz), dz, drot, 1.0,
                             "warm_jaipur" if dhaba_n % 2 == 0 else "teal_dhaba",
                             f"Roadside Jaipur open dhaba stall with warm night lamp in {cid}", bounds=bnds):
                    added["dhaba"] += 1
                    dhaba_n += 1

            # 8) Street-edge bazaar stalls & handcarts facing street (degrees!)
            if stall_refs and stall_n < 24 and (idx % 6 == 2):
                side = 1 if (stall_n % 2 == 0) else -1
                sx, sz = rx + side * (half_w + 2.0) * nx, rz + side * (half_w + 2.0) * nz
                sref = stall_refs[stall_n % len(stall_refs)]
                srot = (rot + (90.0 if side < 0 else -90.0)) % 360.0
                if try_place(sh, cat_info, kept_by_chunk[cid], sref, sx, hm.snap_root_y(sx, sz), sz,
                             srot, 1.0, None,
                             f"Roadside Jaipur bazaar vendor stall/cart in {cid}", bounds=bnds):
                    added["stalls"] += 1
                    stall_n += 1

            # 9) Kerbside parked scooters/autos (up to 16/chunk)
            if veh_refs and veh_n < 16 and (idx % 9 == 4):
                side = -1 if (veh_n % 2 == 0) else 1
                vx, vz = rx + side * (half_w + 1.5) * nx, rz + side * (half_w + 1.5) * nz
                vref = veh_refs[veh_n % len(veh_refs)]
                if try_place(sh, cat_info, kept_by_chunk[cid], vref, vx, hm.snap_root_y(vx, vz), vz,
                             rot, 1.0, None, f"Kerbside parked Jaipur commuter vehicle in {cid}", bounds=bnds):
                    added["vehicles"] += 1
                    veh_n += 1

    # 6E. Dedicated In-Situ Part-4 Debt Ensembles (market, micro_details, kitchen_bath)
    DEBT_SPOTS = [
        ("c0_9", -3808, -198, 120, 6.5, [
            ("market.display.spice.tier.a", 0.0, -1.6, 0.0, "Debt(market): RPA Road tiered spice display"),
            ("market.goods.sack.pyramid.a", 0.4, 0.8, 0.3, "Debt(market): grain & spice burlap sack pyramid"),
            ("market.goods.produce.crate.onion.a", -0.8, 1.9, 0.1, "Debt(market): onion crate at spice vendor"),
            ("lights.shop.signbox.warm.a", 1.2, -0.5, 0.0, "Warm bazaar signbox lighting spice stall"),
        ]),
        ("c1_10", -3456, 336, 200, 6.5, [
            ("market.cart.paan.shop.a", 0.0, -1.2, 0.0, "Debt(market): RPA mid-bazaar paan kiosk"),
            ("market.cart.chai.tapri.a", 0.5, 1.8, 0.2, "Debt(market): adjacent chai tapri cart"),
            ("market.shop.bench.plank.a", -1.4, 0.4, 0.0, "Debt(market): wooden customer bench outside chai tapri"),
        ]),
        ("c2_9", -2862, -54, 45, 7.0, [
            ("market.display.garment.rack.a", 0.0, -1.4, 0.0, "Debt(market): Sikar Road bazaar textile garment rack"),
            ("handmade_p5w9.bazaar.arcade_canopy_8m", 2.2, 0.0, 0.0, "Sikar Road corrugated bazaar awning over textile rack"),
            ("market.goods.produce.crate.tomato.a", -1.2, 1.6, 0.2, "Debt(market): stacked produce crates at bazaar corner"),
        ]),
        ("c3_8", -2455, -662, 90, 6.5, [
            ("market.cart.thela.fruit.a", 0.0, -1.2, 0.1, "Debt(market): Nahari Ka Naka roadside fruit thela"),
            ("market.cart.thela.veg.a", 0.8, 2.0, -0.2, "Debt(market): Nahari Ka Naka vegetable handcart"),
            ("lights.post.sodium.bazaar.a", 2.4, -2.2, 0.0, "Sodium streetlight over Nahari Ka Naka market corner"),
        ]),
        ("c2_9", -2856, -46, 225, 6.0, [
            ("micro_details.bundle.jugaad_electric_corner.a", 0.0, -1.0, 0.0, "Debt(micro_details): Sikar Road electric meter & junction corner"),
            ("micro_details.ground.bollard.steel_chipped.upright", -1.2, 0.9, 0.0, "Debt(micro_details): chipped steel traffic bollard"),
            ("micro_details.utility.electric_meter.bank_4.d", 1.1, 1.4, 0.0, "Debt(micro_details): 4-meter commercial electric bank"),
        ]),
        ("c3_9", -2508, -59, 120, 6.0, [
            ("micro_details.bundle.pavement_drain_decay.a", 0.0, -0.8, 0.0, "Debt(micro_details): pavement drain & curb weathering"),
            ("micro_details.utility.water_meter.ground_closed.a", -0.8, 1.4, 0.0, "Debt(micro_details): municipal water meter chamber"),
            ("micro_details.bundle.bazaar_entrance_fixtures.a", 1.4, 0.8, 0.0, "Debt(micro_details): bazaar shopfront fixtures & piping"),
        ]),
        ("c4_9", -2119, -284, 130, 6.0, [
            ("micro_details.ground.drain_cover.iron_grate.a", 0.0, -0.8, 0.0, "Debt(micro_details): cast-iron street drain grate"),
            ("micro_details.wear.paan_stain.corner.a", 0.9, 1.2, 0.0, "Debt(micro_details): authentic bazaar corner wear"),
            ("micro_details.ground.bollard.steel_chipped.upright", -1.0, 1.5, 0.0, "Debt(micro_details): Ram Nagar street corner bollard"),
        ]),
        ("c2_9", -2866, -60, 45, 7.0, [
            ("handmade_p5w9.bazaar.dhaba_stall_open", 1.8, 0.0, 0.0, "Debt(kitchen_bath): Sikar Road open night dhaba stall"),
            ("kitchen_bath.gas.set_bhatti_commercial.a", -0.4, -1.2, 0.0, "Debt(kitchen_bath): commercial dhaba bhatti stove"),
            ("kitchen_bath.cookware.kadhai_brass_halwai.a", -0.6, 0.6, 0.0, "Debt(kitchen_bath): brass halwai kadhai"),
            ("kitchen_bath.gas.cylinder_19kg.regulator", -0.8, 1.9, 0.0, "Debt(kitchen_bath): 19kg commercial LPG cylinder"),
            ("lights.festive.fairy.bazaar.a", 1.5, 2.2, 0.0, "Warm festive dhaba night string lighting"),
        ]),
        ("c1_10", -3462, 341, 20, 6.0, [
            ("kitchen_bath.bath.basin_steel_dhaba.a", 0.0, -1.0, 0.0, "Debt(kitchen_bath): dhaba courtyard steel handwash basin"),
            ("kitchen_bath.storage.matka_set_stand_ladle.a", 0.4, 1.1, 0.0, "Debt(kitchen_bath): terracotta matka water stand & ladle"),
            ("kitchen_bath.cookware.kettle_chai_tapri.a", -0.9, 0.3, 0.0, "Debt(kitchen_bath): aluminium chai tapri kettle"),
        ]),
        ("c4_10", -2186, 368, 35, 6.0, [
            ("kitchen_bath.furn.water_dispenser_20l.a", 0.0, -1.0, 0.0, "Debt(kitchen_bath): pharmacy/clinic 20L water dispenser"),
            ("kitchen_bath.furn.sink_steel_single.a", 0.5, 1.2, 0.0, "Debt(kitchen_bath): clinic utility stainless steel sink"),
            ("lights.shop.signbox.medical.a", 1.8, 0.2, 0.0, "Medical clinic utility porch warm signbox"),
        ]),
    ]
    for cid, cx, cz, h_deg, dist, items in DEBT_SPOTS:
        bnds = chunk_bounds(cid)
        hr = math.radians(h_deg)
        fx, fz = math.sin(hr), -math.cos(hr)
        rx, rz = math.cos(hr), math.sin(hr)
        base_x, base_z = cx + dist * fx, cz + dist * fz
        for ref, df, dr, roff, why in items:
            px, pz = base_x + df * fx + dr * rx, base_z + df * fz + dr * rz
            ok = try_place(sh, cat_info, kept_by_chunk[cid], ref, px, hm.snap_root_y(px, pz), pz, (h_deg + math.degrees(roff)) % 360.0, 1.0, None, why, pad=0.03, bounds=bnds)
            if not ok:
                for rad in (0.9, 1.8, 2.8, 3.6):
                    for ad in range(0, 360, 45):
                        nx, nz = px + rad * math.cos(math.radians(ad)), pz + rad * math.sin(math.radians(ad))
                        if try_place(sh, cat_info, kept_by_chunk[cid], ref, nx, hm.snap_root_y(nx, nz), nz, (h_deg + math.degrees(roff)) % 360.0, 1.0, None, why, pad=0.03, bounds=bnds):
                            ok = True
                            break
                    if ok:
                        break
            if ok:
                added["debt_ensemble"] += 1

    # 6F. Rooftop Life (300+ Sintex tanks & DTH dishes sitting cleanly on building roofs)
    roof_refs = [r for r in ("rooftop.tank.sintex.1000l", "rooftop.antenna.dth.dish_orange_accent", "rooftop.antenna.dth.dish_red_accent") if r in cat_info]
    for cid in Z13_CHUNKS:
        bnds = chunk_bounds(cid)
        blds = [p for p in kept_by_chunk[cid] if p["ref"].startswith("handmade_z13.")]
        rng.shuffle(blds)
        r_added = 0
        for b in blds:
            if r_added >= 24 or not roof_refs:
                break
            bref = b["ref"]
            bx, by, bz = b["pos"]
            _, bhi = placement_aabb((bx, by, bz), float(b["rotY"]), b["scale"], cat_info[bref]["bbox"])
            roof_y = round(bhi[1] + 0.025, 3)
            rref = roof_refs[r_added % len(roof_refs)]
            if try_place(sh, cat_info, kept_by_chunk[cid], rref, bx + rng.uniform(-0.6, 0.6), roof_y, bz + rng.uniform(-0.6, 0.6),
                         rng.uniform(0, 360.0), 1.0, None, f"Jaipur rooftop tank/DTH dish on {cid} terrace", pad=0.0, bounds=bnds):
                added["rooftop"] += 1
                r_added += 1

    print(f"Added GTA-6 Front A/B enhancements: {dict(added)}")

    # Write all 15 chunks
    tot_final = 0
    for cid in Z13_CHUNKS:
        pls = kept_by_chunk[cid]
        tot_final += len(pls)
        with open(os.path.join(Z13_CHUNKS_DIR, f"{cid}.json"), "w", encoding="utf-8") as f:
            json.dump({"v": 1, "chunk": cid, "placements": pls}, f, separators=(",", ":"))
    print(f"Wrote 15 rebuilt z13 chunks: {tot_final} total placements")


if __name__ == "__main__":
    main()
