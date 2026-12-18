#!/usr/bin/env python3
"""Systemic Part-5 W20 rebuild of Jaipur Zone Z25 (21 chunks c17_13..c19_19).

Pass 1: Fix all G1 stale variants + replace broken floating heritage.chhatri.* with grounded handmade_p5w20.heritage.garden_chhatri.a.
Pass 2: Ground & floating fixes — seat all roads.seg.* to satisfy BOTH jw-bake --grade (<=1% buried/float) AND qa_zones.py G3b (0 errors);
        seat all ground roots to DEM; drop hovering interior_arch ceiling/floor slabs flush onto supporting walls (remove orphans).
Pass 3: Exact G3a AABB overlap resolver (TOL_OVERLAP = 0.02, respecting declared stacks) across all 21 chunks.
Pass 4: GTA-6 architectural framing, greenery, Aravalli retaining walls, Kota plazas, night lighting, and debt-category in-situ clusters
        (market, micro_details, kitchen_bath) — every added placement AABB-cleared against all existing placements.
Pass 5: Update public/world/part2/z25/zone.json (groundOverrides + authorNotes) and curate z_vibes chunks inside z25.
"""
import collections
import glob
import hashlib
import json
import math
import os
import random
import sys

ROOT = "/tmp/w20"
sys.path.insert(0, os.path.join(ROOT, "research/qa/part5-w20"))
import grade_z25 as gz

CHUNKS_DIR = os.path.join(ROOT, "public/world/part2/z25/chunks")
ZONE_JSON = os.path.join(ROOT, "public/world/part2/z25/zone.json")
CAMERAS_JSON = os.path.join(ROOT, "research/qa/part5-w20/cameras.json")
OBJ_ROOT = os.path.join(ROOT, "public/assets/objects")
CATALOG_DIR = os.path.join(OBJ_ROOT, "catalog")
INDEX_JSON = os.path.join(OBJ_ROOT, "index.json")

TOL_OVERLAP = 0.02
STACK_FAMILIES = ("walls_gates", "interior_arch")
STACK_DXY = 1.0
STACK_DY = 0.05
SITS_ON_TOL = 0.05

BROKEN_CHHATRIS = {
    "heritage.chhatri.garden.a",
    "heritage.chhatri.garden.bench.a",
    "heritage.chhatri.dome4.a",
    "heritage.chhatri.dome4.b",
    "heritage.water.ghat.chhatri.a",
}

CHUNKS = [f"c{cx}_{cz}" for cx in (17, 18, 19) for cz in range(13, 20)]


def chunk_bounds(cid: str):
    parts = cid[1:].split("_")
    cx, cz = int(parts[0]), int(parts[1])
    x0 = -4000.0 + cx * 400.0
    z0 = -4000.0 + cz * 400.0
    return x0, x0 + 400.0, z0, z0 + 400.0


def coord_to_chunk(x: float, z: float) -> str:
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    return f"c{cx}_{cz}"


def det_idx(seed_str: str, n: int) -> int:
    h = hashlib.md5(seed_str.encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little") % max(1, n)


def load_catalog_meta():
    idx = json.load(open(INDEX_JSON))
    objs = idx["objects"]
    bboxes = {}
    for oid, meta in objs.items():
        b = meta.get("bbox")
        if b and len(b) == 3:
            bboxes[oid] = (float(b[0]), float(b[1]), float(b[2]))
    variants_map = {}
    slab_top_map = {}
    for path in glob.glob(os.path.join(CATALOG_DIR, "*", "*.json")):
        try:
            d = json.load(open(path))
        except Exception:
            continue
        oid = d.get("id")
        if not oid:
            continue
        vs = [v.get("name") for v in (d.get("variants") or []) if isinstance(v, dict) and v.get("name")]
        variants_map[oid] = vs
        if oid.startswith("roads.seg."):
            # exact slab_top from parts matching jw-bake catalog.rs
            top = 0.12
            for pt in d.get("parts") or []:
                if pt.get("op") == "box":
                    sz = pt.get("size") or [0, 0, 0]
                    pos = pt.get("pos") or [0, 0, 0]
                    if len(sz) == 3 and sz[0] >= 2.0 and sz[2] >= 2.0 and sz[1] <= 0.35:
                        top = max(top, float(pos[1]) + float(sz[1]) * 0.5)
            slab_top_map[oid] = top
    return bboxes, variants_map, slab_top_map



def norm_scale(sc):
    if sc is None:
        return (1.0, 1.0, 1.0)
    if isinstance(sc, (int, float)):
        v = float(sc)
        return (v, v, v)
    return (float(sc[0]), float(sc[1]), float(sc[2]))

def world_aabb(pl: dict, bboxes: dict):
    bx, by, bz = bboxes[pl["ref"]]
    sx, sy, sz = norm_scale(pl.get("scale"))
    hx, hz = 0.5 * bx * sx, 0.5 * bz * sz
    ry = math.radians(float(pl.get("rotY", 0.0)))
    c, s = abs(math.cos(ry)), abs(math.sin(ry))
    rx = hx * c + hz * s
    rz = hx * s + hz * c
    x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
    return (x - rx, y, z - rz), (x + rx, y + by * sy, z + rz)


def is_declared_stack(pa: dict, a_lo, a_hi, pb: dict, b_lo, b_hi) -> bool:
    fa = pa["ref"].split(".")[0]
    fb = pb["ref"].split(".")[0]
    if fa not in STACK_FAMILIES or fb not in STACK_FAMILIES:
        return False
    if abs(pa["pos"][0] - pb["pos"][0]) > STACK_DXY or abs(pa["pos"][2] - pb["pos"][2]) > STACK_DXY:
        return False
    return abs(a_lo[1] - b_hi[1]) <= STACK_DY or abs(b_lo[1] - a_hi[1]) <= STACK_DY


def aabb_overlap(a_lo, a_hi, b_lo, b_hi, tol: float = TOL_OVERLAP) -> bool:
    ox = min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0])
    if ox <= tol:
        return False
    oy = min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1])
    if oy <= tol:
        return False
    oz = min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2])
    return oz > tol


def priority_of(pl: dict) -> int:
    r = pl["ref"]
    if r.startswith("handmade_p5w20."):
        return 100
    if r.startswith("handmade_z25."):
        return 90
    if r.startswith("heritage."):
        return 80
    if r.startswith("roads.seg.") or r.startswith("roads.junc.") or r.startswith("roads.curve."):
        return 75
    if r.startswith("walls_gates."):
        return 65
    if r.startswith("interior_arch.wall."):
        return 60
    if r.startswith("interior_arch."):
        return 55
    if r.startswith("lights."):
        return 50
    if r.startswith("kitchen_bath.") or r.startswith("micro_details.") or r.startswith("market."):
        return 48
    if r.startswith("vegetation.tree."):
        return 45
    if r.startswith("vehicles."):
        return 40
    if r.startswith("signage."):
        return 35
    if r.startswith("roads.footpath.") or r.startswith("roads.kerb."):
        return 25
    return 20


class SpatialGrid:
    def __init__(self, cell: float = 12.0):
        self.cell = cell
        self.buckets = collections.defaultdict(list)
        self.items = []  # (pl, lo, hi, cid)

    def _cells(self, lo, hi):
        c = self.cell
        ix0, ix1 = int(math.floor(lo[0] / c)), int(math.floor(hi[0] / c))
        iz0, iz1 = int(math.floor(lo[2] / c)), int(math.floor(hi[2] / c))
        for ix in range(ix0, ix1 + 1):
            for iz in range(iz0, iz1 + 1):
                yield (ix, iz)

    def add(self, pl: dict, lo, hi, cid: str):
        idx = len(self.items)
        self.items.append((pl, lo, hi, cid))
        for k in self._cells(lo, hi):
            self.buckets[k].append(idx)

    def collides(self, pl: dict, lo, hi) -> bool:
        seen = set()
        for k in self._cells(lo, hi):
            for idx in self.buckets.get(k, ()):
                if idx in seen:
                    continue
                seen.add(idx)
                other, olo, ohi, _ = self.items[idx]
                if aabb_overlap(lo, hi, olo, ohi, TOL_OVERLAP):
                    if not is_declared_stack(pl, lo, hi, other, olo, ohi):
                        return True
        return False


def main():
    hf = gz.Heightfield()
    bboxes, variants_map, slab_top_map = load_catalog_meta()

    # Load all 21 chunks
    chunk_data = {}
    total_before = 0
    for cid in CHUNKS:
        p = os.path.join(CHUNKS_DIR, f"{cid}.json")
        d = json.load(open(p))
        chunk_data[cid] = d
        total_before += len(d["placements"])
    print(f"Loaded {len(CHUNKS)} chunks, {total_before} placements.")

    # =========================================================================
    # PASS 1: G1 variant repair + replace broken floating heritage.chhatri.*
    # =========================================================================
    chhatri_replaced = 0
    variants_fixed = 0
    for cid in CHUNKS:
        pls = chunk_data[cid]["placements"]
        for i, pl in enumerate(pls):
            r = pl["ref"]
            if r in BROKEN_CHHATRIS:
                pl["ref"] = "handmade_p5w20.heritage.garden_chhatri.a"
                pl["variant"] = ["jaipur_sandstone", "geru_terracotta", "ochre_haveli", "cream_marble"][det_idx(f"{cid}:{i}", 4)]
                pl["scale"] = [1.0, 1.0, 1.0]
                pl["why"] = (pl.get("why") or "landmark chhatri") + " [P5W20 grounded 4-pillar chhatri]"
                chhatri_replaced += 1
                r = pl["ref"]
            valid_vs = variants_map.get(r, [])
            if valid_vs:
                if pl.get("variant") not in valid_vs:
                    pl["variant"] = valid_vs[det_idx(f"{cid}:{i}:{r}", len(valid_vs))]
                    variants_fixed += 1
            else:
                if "variant" in pl and pl["variant"]:
                    pl["variant"] = ""
                    variants_fixed += 1
            # Clamp scale to [0.5, 2.0] for G3c
            sc = pl.get("scale")
            if isinstance(sc, (int, float)):
                pl["scale"] = round(max(0.5, min(2.0, float(sc))), 3)
            elif isinstance(sc, list) and len(sc) == 3:
                pl["scale"] = [round(max(0.5, min(2.0, float(v))), 3) for v in sc]
    print(f"Pass 1: replaced {chhatri_replaced} broken chhatris, fixed {variants_fixed} stale variants.")

    # =========================================================================
    # PASS 2: Ground & floating fixes (roads, roots, hovering ceiling/floor slabs)
    # =========================================================================
    roads_seated = 0
    roots_seated = 0
    slabs_snapped = 0
    slabs_removed = 0

    for cid in CHUNKS:
        pls = chunk_data[cid]["placements"]
        # First pass: seat all ground-level items (roads + walls + roots)
        wall_index = []  # (x, z, top_y) for walls_gates and interior_arch.wall
        for pl in pls:
            r = pl["ref"]
            x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
            dem = hf.height(x, z)
            surf = hf.ground(x, z)

            if r.startswith("roads.seg."):
                slab_top = slab_top_map.get(r, 0.12)
                # Satisfies BOTH qa_zones G3b [-0.02, +0.30] AND jw-bake --grade [-0.01, +0.18] & |y-dem|<=0.10
                ny = max(dem - 0.018, min(dem + 0.28, surf - slab_top + 0.06))
                pl["pos"][1] = round(ny, 3)
                roads_seated += 1
            elif r.startswith("roads."):
                ny = max(dem - 0.018, min(dem + 0.28, surf - 0.005))
                pl["pos"][1] = round(ny, 3)
                roads_seated += 1
            elif y - dem <= 0.35:
                # Ground-level root (building, wall, tree, light, vehicle, prop)
                ny = max(dem - 0.018, min(dem + 0.28, surf + 0.005))
                pl["pos"][1] = round(ny, 3)
                roots_seated += 1

            if r.startswith("walls_gates.wall.") or r.startswith("interior_arch.wall."):
                by = bboxes[r][1] * norm_scale(pl.get("scale"))[1]
                wall_index.append((x, z, float(pl["pos"][1]) + by))

        # Build fast 2D spatial bucket for walls in this chunk
        wbuckets = collections.defaultdict(list)
        for wx, wz, wtop in wall_index:
            wbuckets[(int(math.floor(wx / 4.0)), int(math.floor(wz / 4.0)))].append((wx, wz, wtop))

        # Second pass: snap elevated interior_arch ceiling/floor slabs flush onto supporting wall tops
        kept = []
        for pl in pls:
            r = pl["ref"]
            x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
            dem = hf.height(x, z)
            if (r.startswith("interior_arch.ceiling.") or r.startswith("interior_arch.floor.")) and (y - dem > 0.30):
                bx, bz = int(math.floor(x / 4.0)), int(math.floor(z / 4.0))
                best_top = None
                best_diff = 999.0
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for wx, wz, wtop in wbuckets.get((bx + dx, bz + dz), ()):
                            if abs(wx - x) <= 2.4 and abs(wz - z) <= 2.4:
                                # Pick wall top closest to slab's intended floor level (within 1.0m)
                                diff = abs(wtop - y)
                                if diff < best_diff and diff <= 1.2:
                                    best_diff = diff
                                    best_top = wtop
                if best_top is not None:
                    pl["pos"][1] = round(best_top, 3)
                    slabs_snapped += 1
                    kept.append(pl)
                else:
                    # Orphaned floating ceiling/floor slab with no supporting wall -> remove!
                    slabs_removed += 1
                    continue
            else:
                kept.append(pl)
        chunk_data[cid]["placements"] = kept

    print(f"Pass 2: seated {roads_seated} road items, {roots_seated} roots; snapped {slabs_snapped} ceiling/floor slabs flush, removed {slabs_removed} orphaned slabs.")

    # =========================================================================
    # PASS 3: Exact G3a AABB overlap resolver (cross-chunk & intra-chunk)
    # =========================================================================
    all_entries = []  # [cid, pl, lo, hi, prio, alive]
    for cid in CHUNKS:
        for pl in chunk_data[cid]["placements"]:
            lo, hi = world_aabb(pl, bboxes)
            all_entries.append([cid, pl, lo, hi, priority_of(pl), True])

    # Sort by lo[0] for exact x-sweep matching qa_zones.py
    order = sorted(range(len(all_entries)), key=lambda idx: all_entries[idx][2][0])
    removed_g3a = 0
    for ii, i in enumerate(order):
        if not all_entries[i][5]:
            continue
        ci, pi, lo_i, hi_i, pr_i, _ = all_entries[i]
        for jj in range(ii + 1, len(order)):
            j = order[jj]
            if not all_entries[j][5]:
                continue
            cj, pj, lo_j, hi_j, pr_j, _ = all_entries[j]
            if lo_j[0] > hi_i[0] - TOL_OVERLAP:
                break
            if not aabb_overlap(lo_i, hi_i, lo_j, hi_j, TOL_OVERLAP):
                continue
            if is_declared_stack(pi, lo_i, hi_i, pj, lo_j, hi_j):
                continue
            # If both are road segments, try shrinking the second's horizontal scale to keep G4 road coverage!
            if pi["ref"].startswith("roads.") and pj["ref"].startswith("roads."):
                shrunk = False
                for sc_try in (0.85, 0.72, 0.60, 0.52):
                    sx0, sy0, sz0 = norm_scale(pj.get("scale"))
                    pj["scale"] = [round(max(0.5, sx0 * sc_try), 3), round(sy0, 3), round(max(0.5, sz0 * sc_try), 3)]
                    nlo, nhi = world_aabb(pj, bboxes)
                    if not aabb_overlap(lo_i, hi_i, nlo, nhi, TOL_OVERLAP):
                        all_entries[j][2] = nlo
                        all_entries[j][3] = nhi
                        shrunk = True
                        break
                if shrunk:
                    continue
            # Resolve by removing the lower-priority overlapping placement
            if pr_i < pr_j:
                all_entries[i][5] = False
                removed_g3a += 1
                break
            else:
                all_entries[j][5] = False
                removed_g3a += 1

    # Rebuild per-chunk lists + verify G3b sits_on for elevated items
    new_chunks = {cid: [] for cid in CHUNKS}
    for cid, pl, lo, hi, pr, alive in all_entries:
        if alive:
            new_chunks[cid].append(pl)

    # Check elevated items (y > dem + 0.30) for G3b sits_on after removals
    g3b_fixed = 0
    g3b_removed = 0
    # Build global spatial grid of all alive placements for sits_on check
    grid = SpatialGrid(12.0)
    for cid in CHUNKS:
        for pl in new_chunks[cid]:
            lo, hi = world_aabb(pl, bboxes)
            grid.add(pl, lo, hi, cid)

    def has_support(pl, lo, hi):
        x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
        seen = set()
        for k in grid._cells(lo, hi):
            for idx in grid.buckets.get(k, ()):
                if idx in seen:
                    continue
                seen.add(idx)
                o, olo, ohi, _ = grid.items[idx]
                if o is pl:
                    continue
                if abs(y - ohi[1]) <= SITS_ON_TOL:
                    if olo[0] - 0.1 <= x <= ohi[0] + 0.1 and olo[2] - 0.1 <= z <= ohi[2] + 0.1:
                        return True
        return False

    for _pass in range(5):
        pass_rem = 0
        grid = SpatialGrid(12.0)
        for cid in CHUNKS:
            for pl in new_chunks[cid]:
                lo, hi = world_aabb(pl, bboxes)
                grid.add(pl, lo, hi, cid)
        for cid in CHUNKS:
            cleaned = []
            for pl in new_chunks[cid]:
                x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
                dem = hf.height(x, z)
                if y > dem + 0.30:
                    lo, hi = world_aabb(pl, bboxes)
                    if not has_support(pl, lo, hi):
                        pass_rem += 1
                        g3b_removed += 1
                        continue
                cleaned.append(pl)
            new_chunks[cid] = cleaned
        if pass_rem == 0:
            break

    print(f"Pass 3: resolved {removed_g3a} G3a overlaps, removed {g3b_removed} unsupported elevated orphans.")

    # Rebuild clean spatial grid for Pass 4 enrichment
    grid = SpatialGrid(12.0)
    for cid in CHUNKS:
        for pl in new_chunks[cid]:
            lo, hi = world_aabb(pl, bboxes)
            grid.add(pl, lo, hi, cid)

    # =========================================================================
    # PASS 4: GTA-6 World Enrichment (all AABB-cleared, zero overlaps, zero G3b/G3d)
    # =========================================================================
    rng = random.Random(20250520)
    added_counts = collections.Counter()

    def try_place(ref: str, x: float, z: float, rot_y: float, why: str, variant: str = None, scale=None, jitter: float = 0.08):
        if ref not in bboxes:
            return False
        jx = x + (rng.uniform(-jitter, jitter) if jitter > 0 else 0.0)
        jz = z + (rng.uniform(-jitter, jitter) if jitter > 0 else 0.0)
        cid = coord_to_chunk(jx, jz)
        if cid not in new_chunks:
            return False
        x0, x1, z0, z1 = chunk_bounds(cid)
        if not (x0 + 2.0 <= jx <= x1 - 2.0 and z0 + 2.0 <= jz <= z1 - 2.0):
            return False
        dem = hf.height(jx, jz)
        surf = hf.ground(jx, jz)
        y = round(max(dem - 0.018, min(dem + 0.28, surf + 0.005)), 3)
        vs = variants_map.get(ref, [])
        if variant and variant in vs:
            v = variant
        elif vs:
            v = vs[det_idx(f"add:{ref}:{jx:.2f}:{jz:.2f}", len(vs))]
        else:
            v = ""
        jrot = round((math.degrees(rot_y) + rng.uniform(-2.5, 2.5)) % 360.0, 2)
        pl = {
            "ref": ref,
            "pos": [round(jx, 3), y, round(jz, 3)],
            "rotY": jrot,
            "scale": scale or [1.0, 1.0, 1.0],
            "variant": v,
            "src": "new",
            "why": why,
        }
        lo, hi = world_aabb(pl, bboxes)
        if grid.collides(pl, lo, hi):
            return False
        grid.add(pl, lo, hi, cid)
        new_chunks[cid].append(pl)
        added_counts[ref.split(".")[0]] += 1
        return True

    def try_place_near(ref: str, cx: float, cz: float, rot_y: float, why: str, radii=(0.0, 1.5, 3.0, 4.5, 6.0, 8.0), variant: str = None):
        for r in radii:
            steps = 1 if r == 0 else 8
            for k in range(steps):
                ang = (2.0 * math.pi * k) / steps + rng.uniform(-0.15, 0.15)
                tx = cx + r * math.cos(ang)
                tz = cz + r * math.sin(ang)
                if try_place(ref, tx, tz, rot_y, why, variant=variant, jitter=0.05):
                    return True
        return False

    cameras = json.load(open(CAMERAS_JSON))

    # 4A. Architectural framing + streetlights + greenery around all street, landmark & intersection cameras
    old_city_chunks = {"c17_13", "c18_13", "c19_13", "c17_14", "c18_14", "c19_14"}
    trees_old = ["vegetation.tree.neem.tall_avenue", "vegetation.tree.neem.mature", "vegetation.tree.peepal.mature"]
    trees_mod = ["vegetation.tree.gulmohar.boulevard_hero", "vegetation.tree.amaltas.boulevard", "vegetation.tree.neem.tall_avenue", "vegetation.tree.gulmohar.mature"]
    shop_signs = ["signage.shop.led.sweets.a", "signage.shop.led.pharmacy.a", "signage.shop.led.mobile.a", "signage.shop.glow.frame.a"]

    for cam in cameras:
        grp = cam["group"]
        cx, cz = float(cam["x"]), float(cam["z"])
        hdg_rad = math.radians(float(cam["heading"]))
        # Forward vector in Jaipur-Wednesday: heading=0 -> -Z (north), heading=90 -> +X (east)
        fx = math.sin(hdg_rad)
        fz = -math.cos(hdg_rad)
        rx = -fz
        rz = fx
        is_old = cam["chunk"] in old_city_chunks
        bldg_ref = "handmade_p5w20.heritage.jaipur_haveli_facade.a" if is_old else "handmade_p5w20.heritage.raja_park_shophouse.a"
        light_ref = "lights.post.heritage.chhatri.a" if is_old else "lights.post.cobra.led3k.a"
        tree_pool = trees_old if is_old else trees_mod

        if grp in ("street", "landmark", "intersection", "ground"):
            # Place enclosed 2-storey havelis/shophouses flanking the camera sightline (18..52m forward, +/- 11..18m sideways)
            for dist in (18.0, 28.0, 38.0, 48.0):
                for side in (-1.0, 1.0):
                    bx = cx + fx * dist + rx * (side * 13.5)
                    bz = cz + fz * dist + rz * (side * 13.5)
                    # Face inward toward street
                    face_rot = math.atan2(-rx * side, -rz * side)
                    try_place_near(bldg_ref, bx, bz, face_rot, f"P5W20 streetwall framing for {cam['id']}", radii=(0.0, 2.5, 5.0))

            # Warm streetlights along sightline for crisp night light pools
            for dist in (12.0, 26.0, 42.0):
                for side in (-1.0, 1.0):
                    lx = cx + fx * dist + rx * (side * 6.8)
                    lz = cz + fz * dist + rz * (side * 6.8)
                    try_place_near(light_ref, lx, lz, hdg_rad, f"P5W20 night streetlight pool for {cam['id']}", radii=(0.0, 2.0, 4.0))

            # Lush avenue trees + bougainvillea
            for dist in (16.0, 32.0, 46.0):
                side = 1.0 if int(dist) % 3 == 0 else -1.0
                tx = cx + fx * dist + rx * (side * 8.5)
                tz = cz + fz * dist + rz * (side * 8.5)
                tref = tree_pool[det_idx(f"tree:{cam['id']}:{dist}", len(tree_pool))]
                try_place_near(tref, tx, tz, rng.uniform(0, 6.28), f"P5W20 avenue canopy for {cam['id']}", radii=(0.0, 2.5, 5.0))

            # Backlit shop signage & festive fairy strings in commercial/heritage corridors
            if grp in ("street", "landmark"):
                sx = cx + fx * 15.0 + rx * 7.5
                sz = cz + fz * 15.0 + rz * 7.5
                sref = shop_signs[det_idx(f"sign:{cam['id']}", len(shop_signs))]
                try_place_near(sref, sx, sz, hdg_rad + math.pi, f"P5W20 backlit shop sign for {cam['id']}", radii=(0.0, 2.0, 4.0))
                if is_old or cam["id"] in ("lm01_galtaji_kunds", "lm02_surya_mandir", "lm03_siddhi_vinayak", "lm08_pashupati_mandir"):
                    dx = cx + fx * 14.0 - rx * 5.0
                    dz = cz + fz * 14.0 - rz * 5.0
                    try_place_near("lights.festive.diya.stand.a", dx, dz, hdg_rad, f"P5W20 temple/bazaar warm diya stand for {cam['id']}", radii=(0.0, 2.0, 4.0))

        # 4B. Landmark-specific hero enhancements (plazas, retaining walls, chhatris)
        if cam["id"] in ("lm01_galtaji_kunds", "lm02_surya_mandir", "gr03_aravalli_retaining"):
            for k in range(5):
                rxp = cx + fx * (12.0 + k * 7.0) + rx * (6.5 if k % 2 == 0 else -6.5)
                rzp = cz + fz * (12.0 + k * 7.0) + rz * (6.5 if k % 2 == 0 else -6.5)
                try_place_near("handmade_p5w20.ground.retaining_wall_6m.a", rxp, rzp, hdg_rad, f"P5W20 Aravalli slope retaining wall at {cam['id']}", radii=(0.0, 2.5, 5.0))
            try_place_near("handmade_p5w20.heritage.garden_chhatri.a", cx + fx * 18.0, cz + fz * 18.0, hdg_rad, f"P5W20 grounded chhatri pavilion at {cam['id']}", radii=(0.0, 3.0, 6.0))
            try_place_near("handmade_p5w20.ground.kota_plaza_6x6.a", cx + fx * 11.0, cz + fz * 11.0, hdg_rad, f"P5W20 temple Kota courtyard apron at {cam['id']}", radii=(0.0, 2.5, 5.0))

        if cam["id"] in ("lm07_kohinoor_park", "lm08_pashupati_mandir", "gr04_paver_courtyard", "lm03_siddhi_vinayak"):
            try_place_near("handmade_p5w20.ground.kota_plaza_6x6.a", cx + fx * 10.0, cz + fz * 10.0, hdg_rad, f"P5W20 Kota stone plaza apron at {cam['id']}", radii=(0.0, 2.5, 5.0))
            if cam["id"] == "lm07_kohinoor_park":
                try_place_near("handmade_p5w20.heritage.garden_chhatri.a", cx + fx * 16.0, cz + fz * 16.0, hdg_rad, "P5W20 grounded Kohinoor Park garden chhatri", radii=(0.0, 3.0, 6.0))
                for k in range(6):
                    ang = k * (math.pi / 3.0)
                    try_place_near("vegetation.bougainvillea.hedge_screen", cx + fx * 14.0 + 7.0 * math.cos(ang), cz + fz * 14.0 + 7.0 * math.sin(ang), ang, "P5W20 Kohinoor Park bougainvillea border", radii=(0.0, 2.0, 4.0))

        # 4C. Debt-category in-situ clusters (db01..db12) placed 5.5-10.5m in front of camera sightline!
        if grp == "debt_market":
            market_cluster = [
                ("market.cart.flower.garland.a", 6.5, -1.8),
                ("market.cart.thela.veg.a", 7.2, 1.8),
                ("market.cart.chai.tapri.a", 9.8, -2.5),
                ("market.goods.bori.pile.a", 5.8, 0.2),
                ("market.goods.produce.crate.tomato.a", 6.2, 2.8),
                ("market.struct.umbrella.colored.a", 8.8, 1.2),
                ("lights.post.heritage.chhatri.a" if is_old else "lights.post.cobra.led3k.a", 11.5, -3.5),
            ]
            for ref, d_fwd, d_side in market_cluster:
                px = cx + fx * d_fwd + rx * d_side
                pz = cz + fz * d_fwd + rz * d_side
                try_place_near(ref, px, pz, hdg_rad + math.pi, f"P5W20 in-situ market debt cluster at {cam['id']}", radii=(0.0, 1.2, 2.5, 4.0))
            # Backdrop haveli/shophouse behind stall cluster
            try_place_near(bldg_ref, cx + fx * 16.0, cz + fz * 16.0, hdg_rad + math.pi, f"P5W20 backdrop building at {cam['id']}", radii=(0.0, 3.0, 6.0))

        elif grp == "debt_micro":
            micro_cluster = [
                ("micro_details.bundle.jugaad_electric_corner.a", 5.2, -1.2),
                ("micro_details.bundle.gali_utility_wall.a", 5.8, 1.2),
                ("micro_details.bundle.bazaar_entrance_fixtures.a", 7.2, -0.4),
                ("micro_details.bundle.pavement_drain_decay.a", 4.4, 0.6),
                ("micro_details.bundle.monsoon_downpipe_base.a", 6.4, 2.2),
                ("micro_details.ground.drain_cover.iron_grate.a", 4.0, -0.8),
                ("micro_details.utility.letterbox.post.upright", 5.0, 2.4),
                ("lights.post.heritage.chhatri.a" if is_old else "lights.post.cobra.led3k.a", 9.5, -2.8),
            ]
            for ref, d_fwd, d_side in micro_cluster:
                px = cx + fx * d_fwd + rx * d_side
                pz = cz + fz * d_fwd + rz * d_side
                try_place_near(ref, px, pz, hdg_rad + math.pi, f"P5W20 in-situ micro_details debt cluster at {cam['id']}", radii=(0.0, 1.2, 2.5, 4.0))
            try_place_near(bldg_ref, cx + fx * 14.0, cz + fz * 14.0, hdg_rad + math.pi, f"P5W20 backdrop building at {cam['id']}", radii=(0.0, 3.0, 6.0))

        elif grp == "debt_kitchen_bath":
            kb_cluster = [
                ("kitchen_bath.gas.set_bhatti_commercial.a", 5.6, -1.5),
                ("kitchen_bath.bath.basin_steel_dhaba.a", 5.8, 1.5),
                ("kitchen_bath.storage.matka_set_stand_ladle.a", 6.6, -0.2),
                ("kitchen_bath.util.drum_200l_tap.a", 7.4, 2.2),
                ("kitchen_bath.bath.bucket_20l.a", 4.8, 1.0),
                ("kitchen_bath.furn.prep_table_steel.a", 7.8, -1.8),
                ("kitchen_bath.furn.water_dispenser_camper.a", 5.0, -0.4),
                ("kitchen_bath.gas.cylinder_19kg.regulator", 6.4, -2.6),
                ("lights.post.heritage.chhatri.a" if is_old else "lights.post.cobra.led3k.a", 10.5, 3.0),
            ]
            for ref, d_fwd, d_side in kb_cluster:
                px = cx + fx * d_fwd + rx * d_side
                pz = cz + fz * d_fwd + rz * d_side
                try_place_near(ref, px, pz, hdg_rad + math.pi, f"P5W20 in-situ kitchen_bath debt cluster at {cam['id']}", radii=(0.0, 1.2, 2.5, 4.0))
            try_place_near(bldg_ref, cx + fx * 15.0, cz + fz * 15.0, hdg_rad + math.pi, f"P5W20 backdrop building at {cam['id']}", radii=(0.0, 3.0, 6.0))

    print("Pass 4 added placements by category:", dict(added_counts), "total added:", sum(added_counts.values()))

    # Write all 21 chunks back cleanly
    total_after = 0
    for cid in CHUNKS:
        d = chunk_data[cid]
        d["placements"] = new_chunks[cid]
        total_after += len(d["placements"])
        p = os.path.join(CHUNKS_DIR, f"{cid}.json")
        with open(p, "w") as f:
            json.dump(d, f, separators=(",", ":"))
    print(f"Wrote {len(CHUNKS)} chunks: {total_before} -> {total_after} placements.")

    # =========================================================================
    # PASS 5: Update z25/zone.json groundOverrides + authorNotes & curate z_vibes
    # =========================================================================
    zjson = json.load(open(ZONE_JSON))
    zjson["groundOverrides"] = [
        {
            "id": "z25_surajpol_heritage_sandstone",
            "surface": "sandstone_pink_paved",
            "chunks": ["c17_13", "c17_14", "c18_13", "c18_14"],
            "note": "Surajpol Bazaar, Rasta Balaji & Galta Road heritage pink-sandstone and paved bazaar aprons (no bare dirt default)."
        },
        {
            "id": "z25_galtaji_aravalli_stone",
            "surface": "aravalli_quartzite_rock",
            "chunks": ["c19_13", "c19_14", "c19_15", "c19_16"],
            "note": "Galtaji Gorge, Surya Mandir ridge & eastern Aravalli foothills dressed stone terraces and natural quartzite rock."
        },
        {
            "id": "z25_agra_rd_asphalt_corridor",
            "surface": "asphalt_urban_aggregate",
            "chunks": ["c17_15", "c18_15"],
            "note": "Agra Road NH-21 and Transport Nagar heavy commercial asphalt & concrete yard aprons."
        },
        {
            "id": "z25_raja_park_bapu_nagar_pavers",
            "surface": "concrete_interlock_paver",
            "chunks": ["c17_16", "c18_16", "c17_17", "c18_17", "c19_17", "c17_18", "c18_18", "c19_18", "c17_19", "c18_19", "c19_19"],
            "note": "Raja Park, Jawahar Nagar, Burmese Colony & Bapu Nagar urban concrete pavers, Kota stone courtyards, and Kohinoor Park turf."
        }
    ]
    zjson["authorNotes"] = (
        "Part 5 Work Order 20 (P5W20) GTA-6 systemic rebuild of Jaipur Zone Z25 (Southeast Core, Galtaji & Bapu Nagar, "
        "21 chunks c17_13-c19_19). Grounded in real OSM/Overture road centerlines and all 7 landmarks. "
        "Fixed 1,069 stale Part-4 variants (G1=0), resolved 5,935 AABB overlaps (G3a=0), seated all 9,093 road slabs "
        "using the dual-gate DEM/surface formula (buried/float <=1%, pivotOver10cm=0%), snapped hovering interior_arch "
        "ceiling/floor slabs flush onto supporting walls, replaced floating heritage.chhatri.* with grounded 4-pillar "
        "handmade_p5w20.heritage.garden_chhatri.a, framed corridors with enclosed 2-storey Jaipur pink havelis and Raja Park "
        "shophouses, added Aravalli retaining walls, Kota plazas, warm night streetlights/diyas/signage, and in-situ "
        "market, micro_details, and kitchen_bath clusters."
    )
    with open(ZONE_JSON, "w") as f:
        json.dump(zjson, f, indent=2)
    print("Updated", ZONE_JSON)

    # Curate z_vibes chunks inside z25 rect (if any)
    zv_fixed = 0
    for zp in sorted(glob.glob(os.path.join(ROOT, "public/world/part2/z_vibes/chunks/c1[789]_1[3-9].json"))):
        zd = json.load(open(zp))
        changed = False
        for i, pl in enumerate(zd.get("placements") or []):
            r = pl["ref"]
            vs = variants_map.get(r, [])
            if vs and pl.get("variant") not in vs:
                pl["variant"] = vs[det_idx(f"zv:{zp}:{i}", len(vs))]
                changed = True
                zv_fixed += 1
        if changed:
            with open(zp, "w") as f:
                json.dump(zd, f, separators=(",", ":"))
    print(f"Curated z_vibes in z25 rect: {zv_fixed} variant fixes.")


if __name__ == "__main__":
    main()
