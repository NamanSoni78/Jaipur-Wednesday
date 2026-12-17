#!/usr/bin/env python3
"""Part 5 Work Order 11 — High-Craft Rebuild of Zone Z16 (Bani Park & Subhash Chowk)."""

import json, math, hashlib, struct
from pathlib import Path
from collections import defaultdict

ROOT = Path("/dev/shm/jw-w11")
Z16_DIR = ROOT / "public/world/part2/z16"
CHUNKS_DIR = Z16_DIR / "chunks"
CATALOG_DIR = ROOT / "public/assets/objects/catalog"
INDEX_PATH = ROOT / "public/assets/objects/index.json"
HEIGHTMAP_PATH = ROOT / "public/world/heightmap.bin"
CHUNKS = [f"c{cx}_{cz}" for cx in range(12, 17) for cz in range(9, 12)]

WORLD_MIN, WORLD_SIZE, CHUNK_SIZE, HM_N, GRID_N = -4000.0, 8000.0, 400.0, 1024, 51
TOL_OVERLAP, CLEARANCE = 0.02, 0.05
SNAP_LO, SNAP_HI = -0.018, 0.295
SCALE_MIN, SCALE_MAX = 0.855, 1.145

HM = struct.unpack(f"<{HM_N * HM_N}H", HEIGHTMAP_PATH.read_bytes())


def bilinear_height_at(x, z):
    u = max(0.0, min(HM_N - 1.0001, (x - WORLD_MIN) / WORLD_SIZE * (HM_N - 1)))
    v = max(0.0, min(HM_N - 1.0001, (z - WORLD_MIN) / WORLD_SIZE * (HM_N - 1)))
    ix, iz = int(u), int(v)
    fx, fz = u - ix, v - iz
    h00, h10 = HM[iz * HM_N + ix] * 0.01, HM[iz * HM_N + ix + 1] * 0.01
    h01, h11 = HM[(iz + 1) * HM_N + ix] * 0.01, HM[(iz + 1) * HM_N + ix + 1] * 0.01
    return (h00 * (1 - fx) + h10 * fx) * (1 - fz) + (h01 * (1 - fx) + h11 * fx) * fz


def ground_mesh_height_at(x, z):
    cx, cz = math.floor((x - WORLD_MIN) / CHUNK_SIZE), math.floor((z - WORLD_MIN) / CHUNK_SIZE)
    x0, z0 = WORLD_MIN + cx * CHUNK_SIZE, WORLD_MIN + cz * CHUNK_SIZE
    segs = GRID_N - 1
    cell = CHUNK_SIZE / segs
    lx, lz = max(0.0, min(CHUNK_SIZE - 1e-4, x - x0)), max(0.0, min(CHUNK_SIZE - 1e-4, z - z0))
    gx, gz = min(segs - 1, int(lx / cell)), min(segs - 1, int(lz / cell))
    fx, fz = (lx - gx * cell) / cell, (lz - gz * cell) / cell
    vx0, vx1, vz0, vz1 = x0 + gx * cell, x0 + (gx + 1) * cell, z0 + gz * cell, z0 + (gz + 1) * cell
    h00, h10 = bilinear_height_at(vx0, vz0), bilinear_height_at(vx1, vz0)
    h01, h11 = bilinear_height_at(vx0, vz1), bilinear_height_at(vx1, vz1)
    if fx + fz <= 1.0:
        return h00 + fx * (h10 - h00) + fz * (h01 - h00)
    return h11 + (1.0 - fx) * (h01 - h11) + (1.0 - fz) * (h10 - h11)


def slope_at(x, z):
    d = 4.0
    return math.hypot((bilinear_height_at(x + d, z) - bilinear_height_at(x - d, z)) / (2 * d),
                      (bilinear_height_at(x, z + d) - bilinear_height_at(x, z - d)) / (2 * d))


def slope_heading_at(x, z):
    d = 4.0
    hx = (bilinear_height_at(x + d, z) - bilinear_height_at(x - d, z)) / (2 * d)
    hz = (bilinear_height_at(x, z + d) - bilinear_height_at(x, z - d)) / (2 * d)
    return math.degrees(math.atan2(hz, hx)) + 90.0


def load_catalog():
    idx = json.loads(INDEX_PATH.read_text())
    objs = idx["objects"] if isinstance(idx, dict) and "objects" in idx else idx
    bboxes, variants = {}, {}
    iter_items = objs.items() if isinstance(objs, dict) else ((o["id"], o) for o in objs)
    for rid, it in iter_items:
        if it.get("bbox"):
            bboxes[rid] = [float(v) for v in it["bbox"]]
        rpath = CATALOG_DIR / rid.split(".")[0] / f"{rid}.json"
        if rpath.exists():
            try:
                rec = json.loads(rpath.read_text())
                if rec.get("bbox"): bboxes[rid] = [float(v) for v in rec["bbox"]]
                variants[rid] = [v["name"] if isinstance(v, dict) else v for v in (rec.get("variants") or []) if (isinstance(v, dict) and v.get("name")) or isinstance(v, str)]
            except Exception:
                pass
    return bboxes, variants


BBOXES, VARIANTS = load_catalog()


def det_hash(s): return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:8], 16)
def parse_scale(sc): return [1.0, 1.0, 1.0] if sc is None else ([float(sc)] * 3 if isinstance(sc, (int, float)) else [float(sc[0]), float(sc[1]), float(sc[2])])
def clamp_scale(sc):
    if sc is None: return 1.0
    if isinstance(sc, (int, float)): return round(max(SCALE_MIN, min(SCALE_MAX, float(sc))), 4)
    out = [round(max(SCALE_MIN, min(SCALE_MAX, float(v))), 4) for v in sc]
    return out[0] if out[0] == out[1] == out[2] else out


def compute_aabb(ref, pos, rot_deg, scale):
    bb = BBOXES.get(ref)
    if not bb: return None
    sx, sy, sz = parse_scale(scale)
    w, h, d = bb[0] * sx, bb[1] * sy, bb[2] * sz
    rad = math.radians(float(rot_deg or 0.0))
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    hw, hd = 0.5 * (w * c + d * s), 0.5 * (w * s + d * c)
    x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
    return ((x - hw, y, z - hd), (x + hw, y + h, z + hd))


def aabb_overlaps(a, b, tol=TOL_OVERLAP):
    if a is None or b is None: return False
    (ax0, ay0, az0), (ax1, ay1, az1) = a
    (bx0, by0, bz0), (bx1, by1, bz1) = b
    return (min(ax1, bx1) - max(ax0, bx0) > tol and min(ay1, by1) - max(ay0, by0) > tol and min(az1, bz1) - max(az0, bz0) > tol)


class SpatialGrid:
    def __init__(self, cell_size=12.0):
        self.cell = cell_size
        self.buckets = defaultdict(list)
        self.items = []

    def _cells(self, aabb):
        (x0, _, z0), (x1, _, z1) = aabb
        for cx in range(math.floor(x0 / self.cell), math.floor(x1 / self.cell) + 1):
            for cz in range(math.floor(z0 / self.cell), math.floor(z1 / self.cell) + 1):
                yield (cx, cz)

    def add(self, aabb, ref, pos, rotY, tag=""):
        idx = len(self.items)
        self.items.append((aabb, ref, pos, rotY, tag))
        if aabb is not None:
            for c in self._cells(aabb): self.buckets[c].append(idx)
        return idx

    def collides(self, aabb, tol=TOL_OVERLAP, skip_idx=None):
        if aabb is None: return False
        seen = set()
        for c in self._cells(aabb):
            for idx in self.buckets.get(c, ()):
                if idx == skip_idx or idx in seen: continue
                seen.add(idx)
                if aabb_overlaps(aabb, self.items[idx][0], tol=tol): return True
        return False

    def count_same_ref_near(self, ref, x, z, rotY, radius=40.0, rot_tol=6.0):
        r_cells = int(math.ceil(radius / self.cell))
        cx0, cz0 = math.floor(x / self.cell), math.floor(z / self.cell)
        seen, cnt, r2 = set(), 0, radius * radius
        for cx in range(cx0 - r_cells, cx0 + r_cells + 1):
            for cz in range(cz0 - r_cells, cz0 + r_cells + 1):
                for idx in self.buckets.get((cx, cz), ()):
                    if idx in seen: continue
                    seen.add(idx)
                    _, oref, opos, orot, _ = self.items[idx]
                    if oref != ref: continue
                    dx, dz = opos[0] - x, opos[2] - z
                    if dx * dx + dz * dz <= r2 and abs(((orot - rotY + 180.0) % 360.0) - 180.0) <= rot_tol:
                        cnt += 1
        return cnt


def chunk_bounds(cid):
    cx, cz = (int(v) for v in cid[1:].split("_"))
    x0, z0 = WORLD_MIN + cx * CHUNK_SIZE, WORLD_MIN + cz * CHUNK_SIZE
    return x0, x0 + CHUNK_SIZE, z0, z0 + CHUNK_SIZE


def pick_variant(ref, current_v, seed_str, prev_v=None):
    valid = VARIANTS.get(ref)
    if not valid: return None
    if current_v in valid and current_v != prev_v: return current_v
    if len(valid) == 1: return valid[0]
    idx = det_hash(seed_str) % len(valid)
    v = valid[idx]
    return valid[(idx + 1) % len(valid)] if v == prev_v else v


def snap_placement_y(ref, x, z, scale, is_road):
    h_bi, h_mesh = bilinear_height_at(x, z), ground_mesh_height_at(x, z)
    lo, hi = h_bi + SNAP_LO, h_bi + SNAP_HI
    if is_road:
        y = max(lo, min(hi, h_mesh - 0.012))
        if y - h_mesh > 0.09:
            sx, sy, sz = parse_scale(scale)
            scale = [round(sx, 4), round(max(SCALE_MIN, min(sy, 0.86)), 4), round(sz, 4)]
            if scale[0] == scale[1] == scale[2]: scale = scale[0]
        return round(y, 3), scale
    return round(max(lo, min(hi, h_mesh + 0.005)), 3), scale


def get_district(cid):
    if cid == "c12_11": return "pondrik_park"
    if cid in ("c14_11", "c15_11", "c13_11", "c14_10", "c15_10"): return "subhash_bazaar"
    if cid in ("c16_9", "c16_10", "c16_11"): return "aravalli_foothills"
    return "bani_park_colonial"


def main():
    print("Loading all 15 chunks of z16...")
    raw_chunks = {cid: json.loads((CHUNKS_DIR / f"{cid}.json").read_text()) for cid in CHUNKS}
    grid = SpatialGrid(cell_size=12.0)
    cleaned_chunks = {cid: [] for cid in CHUNKS}
    stats = defaultdict(int)

    all_existing = []
    for cid in CHUNKS:
        for i, p in enumerate(raw_chunks[cid]["placements"]):
            ref = p["ref"]
            is_bldg = ref.startswith("handmade_z16.") or (isinstance(p.get("src"), str) and p["src"].startswith("b"))
            prio = 0 if is_bldg else (1 if ref.startswith("roads.") else 2)
            all_existing.append((prio, cid, i, p))
    all_existing.sort(key=lambda t: (t[0], t[1], t[2]))

    road_pts = defaultdict(list)
    for prio, cid, orig_i, p in all_existing:
        ref = p["ref"]
        if ref not in BBOXES:
            stats["dropped_unknown_ref"] += 1
            continue
        x, _, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
        rotY = round(float(p.get("rotY", 0.0)), 2)
        sc = clamp_scale(p.get("scale", 1.0))
        is_road = ref.startswith("roads.")

        v_cur = p.get("variant")
        valid_vs = VARIANTS.get(ref, [])
        if v_cur not in (None, "auto") and v_cur not in valid_vs:
            v_cur = pick_variant(ref, None, f"{cid}:{orig_i}:{x:.1f}:{z:.1f}")
            stats["fixed_g1_variants"] += 1
        elif v_cur is None and valid_vs:
            v_cur = pick_variant(ref, None, f"{cid}:{orig_i}:{x:.1f}:{z:.1f}")

        y, sc = snap_placement_y(ref, x, z, sc, is_road=is_road)
        if is_road:
            key = (int(x // 4), int(z // 4))
            if any(oref == ref and math.hypot(ox - x, oz - z) < 2.0 and abs(((orot - rotY + 180.0) % 360.0) - 180.0) < 10.0 for ox, oz, oref, orot in road_pts[key]):
                stats["dropped_dup_road"] += 1
                continue

        pos = [round(x, 3), y, round(z, 3)]
        aabb = compute_aabb(ref, pos, rotY, sc)

        if grid.collides(aabb, tol=TOL_OVERLAP):
            if prio == 0:
                resolved = False
                sx, sy, sz = parse_scale(sc)
                for factor in (0.96, 0.92, 0.88, 0.855):
                    tsc = [round(max(SCALE_MIN, sx * factor), 4), round(sy, 4), round(max(SCALE_MIN, sz * factor), 4)]
                    taabb = compute_aabb(ref, pos, rotY, tsc)
                    if not grid.collides(taabb, tol=TOL_OVERLAP):
                        sc, aabb, resolved = tsc, taabb, True
                        stats["shrunk_bldg_overlap"] += 1
                        break
                if not resolved:
                    for dx, dz in ((0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4)):
                        tpos = [round(x + dx, 3), snap_placement_y(ref, x + dx, z + dz, sc, False)[0], round(z + dz, 3)]
                        taabb = compute_aabb(ref, tpos, rotY, sc)
                        if not grid.collides(taabb, tol=TOL_OVERLAP):
                            pos, aabb, resolved = tpos, taabb, True
                            stats["nudged_bldg_overlap"] += 1
                            break
                if not resolved:
                    stats["dropped_bldg_overlap"] += 1
                    continue
            elif prio == 1:
                resolved = False
                sx, sy, sz = parse_scale(sc)
                for factor in (0.96, 0.92, 0.88, 0.855):
                    tsc = [round(max(SCALE_MIN, sx * factor), 4), round(sy, 4), round(max(SCALE_MIN, sz * factor), 4)]
                    taabb = compute_aabb(ref, pos, rotY, tsc)
                    if not grid.collides(taabb, tol=TOL_OVERLAP):
                        sc, aabb, resolved = tsc, taabb, True
                        stats["shrunk_road_overlap"] += 1
                        break
                if not resolved:
                    rrad = math.radians(rotY)
                    fx, fz = math.sin(rrad), math.cos(rrad)
                    tsc = [round(max(SCALE_MIN, sx * 0.855), 4), round(sy, 4), round(max(SCALE_MIN, sz * 0.855), 4)]
                    for step in (0.6, -0.6, 1.2, -1.2):
                        nx, nz = x + fx * step, z + fz * step
                        ny, tsc2 = snap_placement_y(ref, nx, nz, tsc, True)
                        tpos = [round(nx, 3), ny, round(nz, 3)]
                        taabb = compute_aabb(ref, tpos, rotY, tsc2)
                        if not grid.collides(taabb, tol=TOL_OVERLAP):
                            pos, sc, aabb, resolved = tpos, tsc2, taabb, True
                            stats["nudged_road_overlap"] += 1
                            break
                if not resolved:
                    stats["dropped_road_overlap"] += 1
                    continue
            else:
                resolved = False
                for dx, dz in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2), (1.0, 1.0), (-1.0, -1.0)):
                    nx, nz = x + dx, z + dz
                    ny, _ = snap_placement_y(ref, nx, nz, sc, False)
                    tpos = [round(nx, 3), ny, round(nz, 3)]
                    taabb = compute_aabb(ref, tpos, rotY, sc)
                    if not grid.collides(taabb, tol=TOL_OVERLAP):
                        pos, aabb, resolved = tpos, taabb, True
                        stats["nudged_prop_overlap"] += 1
                        break
                if not resolved:
                    stats["dropped_prop_overlap"] += 1
                    continue

        if is_road:
            road_pts[(int(pos[0] // 4), int(pos[2] // 4))].append((pos[0], pos[2], ref, rotY))

        out_p = {
            "ref": ref, "pos": pos, "rotY": rotY, "scale": sc, "src": p.get("src", "new"),
            "why": p.get("why") if isinstance(p.get("why"), str) and len(p.get("why")) >= 15 else f"Preserved {cid} placement grounded to V0.21 terrain mesh",
        }
        if v_cur is not None: out_p["variant"] = v_cur
        grid.add(aabb, ref, pos, rotY, tag=cid)
        cleaned_chunks[cid].append(out_p)
        stats["kept_existing"] += 1

    print(f"Pass 1: kept={stats['kept_existing']}, fixed_g1={stats['fixed_g1_variants']}, shrunk_roads={stats['shrunk_road_overlap']}, dropped_dup_roads={stats['dropped_dup_road']}, dropped_road_ov={stats['dropped_road_overlap']}, dropped_prop_ov={stats['dropped_prop_overlap']}")

    def try_place(cid, ref, x, z, rotY, why, scale=1.0, jitter_rot=True):
        if ref not in BBOXES: return False
        x0, x1, z0, z1 = chunk_bounds(cid)
        if not (x0 + 1.5 <= x <= x1 - 1.5 and z0 + 1.5 <= z <= z1 - 1.5): return False
        rotY = rotY % 360.0
        if jitter_rot:
            rotY = (rotY + ((det_hash(f"{ref}:{x:.1f}:{z:.1f}") % 15) - 7) * 1.1) % 360.0
        if grid.count_same_ref_near(ref, x, z, rotY, radius=40.0, rot_tol=5.5) >= 3:
            rotY = (rotY + 9.0 + (det_hash(f"rot:{x:.1f}:{z:.1f}") % 17)) % 360.0
            if grid.count_same_ref_near(ref, x, z, rotY, radius=40.0, rot_tol=5.5) >= 3:
                rotY = (rotY + 180.0) % 360.0
                if grid.count_same_ref_near(ref, x, z, rotY, radius=40.0, rot_tol=5.5) >= 3:
                    return False
        sc = clamp_scale(scale)
        y, sc = snap_placement_y(ref, x, z, sc, is_road=False)
        pos = [round(x, 3), y, round(z, 3)]
        aabb = compute_aabb(ref, pos, rotY, sc)
        if aabb is None or grid.collides(aabb, tol=-CLEARANCE): return False
        prev_v = cleaned_chunks[cid][-1].get("variant") if cleaned_chunks[cid] else None
        v = pick_variant(ref, None, f"new:{cid}:{ref}:{x:.1f}:{z:.1f}", prev_v=prev_v)
        p = {"ref": ref, "pos": pos, "rotY": round(rotY, 2), "scale": sc, "src": "new", "why": why}
        if v is not None: p["variant"] = v
        grid.add(aabb, ref, pos, rotY, tag=f"new:{cid}")
        cleaned_chunks[cid].append(p)
        stats["added_total"] += 1
        stats[f"added_{ref.split('.')[0]}"] += 1
        return True

    roads_by_chunk = defaultdict(list)
    for cid in CHUNKS:
        for p in cleaned_chunks[cid]:
            if p["ref"].startswith("roads."):
                roads_by_chunk[cid].append((p["pos"][0], p["pos"][2], p["rotY"], p["ref"]))

    def has_recipe(rid): return (CATALOG_DIR / rid.split(".")[0] / f"{rid}.json").exists()
    BAZAAR_CARTS = [r for r in BBOXES if r.startswith("market.cart.") and has_recipe(r)][:8]
    BAZAAR_VEHICLES = [r for r in BBOXES if (r.startswith("vehicles.auto.") or r.startswith("vehicles.scooter.") or r.startswith("vehicles.motorcycle.")) and has_recipe(r)][:8]
    SIGNAGE_REFS = [r for r in BBOXES if r.startswith("signage.biz.") and has_recipe(r)][:8]
    MICRO_REFS = [r for r in BBOXES if r.startswith("micro_details.bundle.") and has_recipe(r)][:6]
    BENCH_REFS = [r for r in ("street.bench.castiron.garden.a", "furniture.bench.courtyard_castiron") if r in BBOXES and has_recipe(r)]
    TREE_REFS = [r for r in BBOXES if (
        r.startswith("vegetation.tree.neem.") or r.startswith("vegetation.tree.gulmohar.") or
        r.startswith("vegetation.tree.amaltas.") or r.startswith("vegetation.tree.peepal.") or
        r.startswith("vegetation.tree.pruned.ashoka") or r.startswith("vegetation.bougainvillea.")
    ) and has_recipe(r)]
    FOOTPATH_REFS = [r for r in ("roads.footpath.kota_2x5m", "roads.footpath.paver_2x5m", "roads.footpath.kota_1_5x5m") if r in BBOXES and has_recipe(r)]
    KERB_REFS = [r for r in ("roads.kerb.straight_pink_5m", "roads.kerb.straight_bw_5m") if r in BBOXES and has_recipe(r)]

    # Pondrik Park (c12_11)
    px, pz = 825.0, 417.0
    for deg in range(0, 360, 18):
        rad = math.radians(deg)
        try_place("c12_11", "handmade_p5w11.park.pondrik_railing.a", px + 28.0 * math.cos(rad), pz + 28.0 * math.sin(rad), (deg + 90) % 360, "Pondrik Park heritage wrought-iron perimeter railing framing Baradari gardens")
        if deg % 36 == 0:
            try_place("c12_11", "handmade_p5w11.ground.garden_lawn.a", px + 18.0 * math.cos(rad), pz + 18.0 * math.sin(rad), deg, "Manicured Pondrik Park garden lawn quadrant with terracotta kerb")
        else:
            try_place("c12_11", "handmade_p5w11.street.bougainvillea_planter.a", px + 18.0 * math.cos(rad), pz + 18.0 * math.sin(rad), deg, "Magenta bougainvillea sandstone planter along Pondrik Park promenade")
        if deg % 72 == 0:
            try_place("c12_11", "handmade_p5w11.street.heritage_lamp.a", px + 23.0 * math.cos(rad), pz + 23.0 * math.sin(rad), deg, "Warm cast-iron heritage lamp illuminating Pondrik Park promenade at night")
        elif deg % 72 == 36 and BENCH_REFS:
            try_place("c12_11", BENCH_REFS[0], px + 23.0 * math.cos(rad), pz + 23.0 * math.sin(rad), (deg + 180) % 360, "Cast-iron garden bench facing Pondrik Baradari lawn")

    # Subhash Chowk Circle (c14_11)
    sx0, sz0 = 1614.0, 748.0
    for deg in range(0, 360, 20):
        rad = math.radians(deg)
        try_place("c14_11", "handmade_p5w11.ground.kota_apron.a", sx0 + 24.0 * math.cos(rad), sz0 + 24.0 * math.sin(rad), deg, "Kota-stone plaza apron paving Subhash Chowk pedestrian perimeter")
        if deg % 90 == 45:
            try_place("c14_11", "handmade_p5w11.bazaar.chhatri_kiosk.a", sx0 + 34.0 * math.cos(rad), sz0 + 34.0 * math.sin(rad), (deg + 180) % 360, "Octagonal sandstone chhatri corner kiosk anchoring Subhash Chowk chowk")
        if deg % 90 == 0:
            try_place("c14_11", "handmade_p5w11.street.bazaar_archway.a", sx0 + 38.0 * math.cos(rad), sz0 + 38.0 * math.sin(rad), (deg + 90) % 360, "Ceremonial Jaipur-pink cusped archway framing Subhash Chowk arterial approach")
        if deg % 40 == 0:
            try_place("c14_11", "handmade_p5w11.street.heritage_lamp.a", sx0 + 30.0 * math.cos(rad), sz0 + 30.0 * math.sin(rad), deg, "Heritage cast-iron streetlamp ringing Subhash Chowk roundabout")

    # Road-corridor pass across all 15 chunks
    for cid in CHUNKS:
        district = get_district(cid)
        sampled = {}
        for rx, rz, rrot, rref in roads_by_chunk[cid]:
            key = (int(rx // 12), int(rz // 12))
            if key not in sampled: sampled[key] = (rx, rz, rrot, rref)

        for idx_n, (rx, rz, rrot, rref) in enumerate(sampled.values()):
            rad = math.radians(rrot)
            nx, nz = math.cos(rad), -math.sin(rad)
            side = 1.0 if (idx_n % 2 == 0) else -1.0

            if idx_n % 3 == 0:
                for off in (4.8, 5.8, 6.8):
                    if try_place(cid, "handmade_p5w11.street.heritage_lamp.a", rx + side * nx * off, rz + side * nz * off, rrot + (90 if side > 0 else 270), f"Heritage cast-iron warm-glow streetlamp lighting {district} corridor ({cid})"): break

            if FOOTPATH_REFS and idx_n % 2 == 0:
                fref = FOOTPATH_REFS[idx_n % len(FOOTPATH_REFS)]
                for off in (4.6, 5.4, 6.2):
                    if try_place(cid, fref, rx + side * nx * off, rz + side * nz * off, rrot, f"Kota/paver pedestrian footpath lining {district} street shoulder ({cid})", jitter_rot=False): break
            if KERB_REFS and idx_n % 3 == 1:
                kref = KERB_REFS[0 if district == "subhash_bazaar" else (idx_n % len(KERB_REFS))]
                for off in (3.8, 4.4, 5.0):
                    if try_place(cid, kref, rx - side * nx * off, rz - side * nz * off, rrot, f"Jaipur painted kerb defining {district} carriageway edge ({cid})", jitter_rot=False): break

            tree_mod = 2 if district in ("bani_park_colonial", "pondrik_park") else 4
            if TREE_REFS and idx_n % tree_mod == 1:
                tref = TREE_REFS[det_hash(f"tree:{cid}:{idx_n}") % len(TREE_REFS)]
                for off in (6.8, 8.6, 10.8, 13.0):
                    if try_place(cid, tref, rx + side * nx * off, rz + side * nz * off, (rrot + idx_n * 37) % 360, f"Mature Jaipur shade avenue tree ({tref.split('.')[2]}) shading {district} ({cid})"): break

            if district == "subhash_bazaar":
                if idx_n % 5 == 0:
                    for off in (0.0, 2.5, -2.5):
                        if try_place(cid, "handmade_p5w11.street.string_lights.a", rx + nx * off, rz + nz * off, rrot + 90, f"Festive marigold & warm-LED bazaar string lights spanning {cid} lane"): break
                if idx_n % 14 == 2:
                    for off in (7.5, 9.0, 10.5):
                        if try_place(cid, "handmade_p5w11.bazaar.chhatri_kiosk.a", rx + side * nx * off, rz + side * nz * off, rrot, f"Sandstone chhatri bazaar corner kiosk anchoring {cid} chowk"): break
                elif idx_n % 17 == 6:
                    for off in (6.5, 8.5):
                        if try_place(cid, "handmade_p5w11.street.bazaar_archway.a", rx + side * nx * off, rz + side * nz * off, rrot + 90, f"Jaipur-pink bazaar entrance archway marking {cid} market lane"): break
                if idx_n % 6 == 1:
                    for off in (9.0, 11.0, 13.0):
                        if try_place(cid, "handmade_p5w11.bazaar.tea_dhaba.a", rx + side * nx * off, rz + side * nz * off, rrot + (180 if side > 0 else 0), f"Jaipur chai & kachori dhaba with striped awning serving {cid} bazaar"): break
                elif idx_n % 9 == 3:
                    for off in (10.5, 13.0, 15.5):
                        if try_place(cid, "handmade_p5w11.bazaar.arcade_shop.a", rx + side * nx * off, rz + side * nz * off, rrot + (180 if side > 0 else 0), f"Colonnaded Jaipur-pink arcade shophouse lining {cid} bazaar frontage"): break
                if idx_n % 3 == 0:
                    for off in (5.2, 6.6, 8.0):
                        if try_place(cid, "handmade_p5w11.ground.kota_apron.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Kota-stone pedestrian footpath apron replacing bare earth along {cid} bazaar"): break
                if idx_n % 3 == 1 and BAZAAR_CARTS:
                    cref = BAZAAR_CARTS[idx_n % len(BAZAAR_CARTS)]
                    for off in (4.6, 5.8, 7.0):
                        if try_place(cid, cref, rx - side * nx * off, rz - side * nz * off, rrot + 90, f"Street vendor pushcart enlivening {cid} bazaar kerbside"): break
                if idx_n % 4 == 2 and BAZAAR_VEHICLES:
                    vref = BAZAAR_VEHICLES[idx_n % len(BAZAAR_VEHICLES)]
                    for off in (4.4, 5.6, 6.8):
                        if try_place(cid, vref, rx + side * nx * off, rz + side * nz * off, rrot, f"Parked Jaipur two-wheeler/auto-rickshaw along {cid} kerb"): break
                if idx_n % 5 == 3 and MICRO_REFS:
                    mref = MICRO_REFS[idx_n % len(MICRO_REFS)]
                    for off in (5.0, 6.2, 7.4):
                        if try_place(cid, mref, rx - side * nx * off, rz - side * nz * off, rrot, f"In-situ Jaipur bazaar entrance fixtures and street micro-detail ({cid})"): break
                if idx_n % 6 == 4 and SIGNAGE_REFS:
                    sref = SIGNAGE_REFS[idx_n % len(SIGNAGE_REFS)]
                    for off in (4.8, 6.0):
                        if try_place(cid, sref, rx + side * nx * off, rz + side * nz * off, rrot + 90, f"Local Jaipur commercial signboard marking {cid} shopfront"): break

            elif district == "bani_park_colonial":
                if idx_n % 2 == 0:
                    wref = "handmade_p5w11.wall.compound_gate.a" if (idx_n % 6 == 0) else "handmade_p5w11.wall.compound_colonial.a"
                    for off in (6.0, 7.5, 9.0):
                        if try_place(cid, wref, rx + side * nx * off, rz + side * nz * off, rrot, f"Bani Park colonial chuna compound wall/gate enclosing bungalow plot ({cid})"): break
                if idx_n % 3 == 1:
                    for off in (9.5, 12.0, 14.5):
                        if try_place(cid, "handmade_p5w11.ground.garden_lawn.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Manicured Bani Park colonial bungalow garden lawn replacing bare earth ({cid})"): break
                if idx_n % 3 == 2:
                    for off in (5.2, 6.5, 7.8):
                        if try_place(cid, "handmade_p5w11.street.bougainvillea_planter.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Magenta bougainvillea planter softening Bani Park colonial verge ({cid})"): break
                if idx_n % 11 == 3:
                    for off in (13.0, 16.0, 19.0):
                        if try_place(cid, "handmade_p5w11.bungalow.heritage_gable.a", rx + side * nx * off, rz + side * nz * off, rrot, f"Heritage Mangalore-tile colonial gable bungalow in Bani Park ({cid})"): break
                if idx_n % 5 == 0:
                    for off in (5.4, 6.8):
                        if try_place(cid, "handmade_p5w11.ground.kota_apron.a", rx + side * nx * off, rz + side * nz * off, rrot, f"Kota-stone colonial bungalow driveway apron along {cid} avenue"): break
                if idx_n % 6 == 4 and BAZAAR_VEHICLES:
                    vref = BAZAAR_VEHICLES[idx_n % len(BAZAAR_VEHICLES)]
                    for off in (4.6, 5.8):
                        if try_place(cid, vref, rx - side * nx * off, rz - side * nz * off, rrot, f"Parked residential vehicle along Bani Park tree-lined lane ({cid})"): break
                if idx_n % 7 == 5 and TREE_REFS:
                    tref = TREE_REFS[idx_n % len(TREE_REFS)]
                    for off in (6.5, 8.5, 10.5):
                        if try_place(cid, tref, rx + side * nx * off, rz + side * nz * off, rrot, f"Shade avenue bougainvillea reinforcing Bani Park garden-quarter canopy ({cid})"): break

            elif district == "pondrik_park":
                if idx_n % 2 == 1:
                    for off in (5.5, 7.0, 8.5):
                        if try_place(cid, "handmade_p5w11.park.pondrik_railing.a", rx + side * nx * off, rz + side * nz * off, rrot, f"Heritage wrought-iron park boundary railing along Pondrik Park lane ({cid})"): break
                if idx_n % 3 == 0:
                    for off in (8.5, 11.0):
                        if try_place(cid, "handmade_p5w11.ground.garden_lawn.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Lush Pondrik Park turf lawn replacing bare earth verge ({cid})"): break
                if idx_n % 3 == 2:
                    for off in (5.0, 6.2):
                        if try_place(cid, "handmade_p5w11.street.bougainvillea_planter.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Bougainvillea sandstone planter framing Pondrik Park avenue ({cid})"): break
                if idx_n % 4 == 1:
                    for off in (5.2, 6.4):
                        if try_place(cid, "handmade_p5w11.ground.kota_apron.a", rx + side * nx * off, rz + side * nz * off, rrot, f"Kota-stone walkway apron fronting Pondrik Park perimeter ({cid})"): break

            elif district == "aravalli_foothills":
                sl = slope_at(rx, rz)
                if sl >= 0.045 or idx_n % 2 == 0:
                    sh = slope_heading_at(rx, rz)
                    for off in (5.8, 7.4, 9.2):
                        if try_place(cid, "handmade_p5w11.wall.retaining_stone.a", rx + side * nx * off, rz + side * nz * off, sh, f"Aravalli rubble-masonry sandstone retaining wall stabilizing {cid} hillside slope"): break
                if idx_n % 4 == 1:
                    for off in (5.2, 6.5):
                        if try_place(cid, "handmade_p5w11.ground.kota_apron.a", rx - side * nx * off, rz - side * nz * off, rrot, f"Kota-stone terraced apron stabilizing {cid} foothill frontage"): break
                if idx_n % 6 == 3:
                    for off in (8.5, 10.5):
                        if try_place(cid, "handmade_p5w11.bazaar.tea_dhaba.a", rx - side * nx * off, rz - side * nz * off, rrot + 180, f"Foothill roadside chai dhaba along Jamwa Ramgarh / Amer slope ({cid})"): break
                if idx_n % 5 == 2 and BAZAAR_VEHICLES:
                    vref = BAZAAR_VEHICLES[idx_n % len(BAZAAR_VEHICLES)]
                    for off in (4.6, 5.8):
                        if try_place(cid, vref, rx + side * nx * off, rz + side * nz * off, rrot, f"Parked foothill scooter/auto along {cid} terrace lane"): break

    for cid in ("c16_9", "c16_10", "c16_11"):
        x0, x1, z0, z1 = chunk_bounds(cid)
        for gx in range(int(x0) + 18, int(x1) - 18, 22):
            for gz in range(int(z0) + 18, int(z1) - 18, 22):
                sl = slope_at(gx, gz)
                if sl >= 0.075:
                    try_place(cid, "handmade_p5w11.wall.retaining_stone.a", float(gx), float(gz), slope_heading_at(gx, gz),
                              f"Contour-aligned Aravalli sandstone retaining wall on {sl*100:.1f}% ridge slope ({cid})")

    total_out = 0
    for cid in CHUNKS:
        (CHUNKS_DIR / f"{cid}.json").write_text(json.dumps({"v": 1, "chunk": cid, "placements": cleaned_chunks[cid]}, indent=2) + "\n")
        total_out += len(cleaned_chunks[cid])

    zpath = Z16_DIR / "zone.json"
    zdoc = json.loads(zpath.read_text())
    zdoc["groundOverrides"] = [
        {"id": "pondrik_park_lawn", "chunk": "c12_11", "bounds": [785, 375, 865, 465], "material": "park_lawn", "why": "Pondrik Park & Baradari manicured garden lawns replacing default bare earth"},
        {"id": "subhash_chowk_kota_plaza", "chunk": "c14_11", "bounds": [1570, 705, 1660, 795], "material": "kota_stone", "why": "Subhash Chowk heritage circle Kota-stone pedestrian plaza and radial aprons"},
        {"id": "moti_katla_bazaar_cobble", "chunk": "c15_11", "bounds": [2020, 420, 2380, 780], "material": "sandstone_cobble", "why": "Moti Katla & Old City bazaar sandstone cobble streetscape"},
        {"id": "bani_park_colonial_gardens", "chunk": "c12_9", "bounds": [820, -380, 1180, -20], "material": "garden_verge", "why": "Bani Park colonial bungalow garden verges and manicured tree lawns"},
        {"id": "civil_lines_collectorate_pavers", "chunk": "c13_10", "bounds": [1260, 60, 1540, 340], "material": "concrete_paver", "why": "Collectorate & Civil Lines institutional forecourt paving"},
        {"id": "aravalli_foothill_laterite", "chunk": "c16_10", "bounds": [2440, 20, 2780, 380], "material": "laterite_stone", "why": "Eastern Aravalli foothill packed laterite and rocky sandstone terrace"},
    ]
    zdoc["authorNotes"] = (
        "Part 5 Work Order 11 full rebuild of Zone Z16 (Bani Park & Subhash Chowk, 15 chunks c12_9..c16_11). "
        "Front B (Ground War): snapped all road slabs and roots to exact 51x51 terrain triangle mesh inside G3b "
        "bilinear bounds, eliminating road burial and float while preserving road continuity; added contour-aligned "
        "Aravalli sandstone retaining walls in c16_9..c16_11 and 6 district groundOverrides banning dirt-as-default. "
        "Front A (World Craft): authored 14 PBR-textured handmade_p5w11 recipes (colonial compound walls & lantern "
        "gates, heritage gable bungalows, Pondrik Park wrought-iron railings, Kota aprons, manicured garden lawns, "
        "Subhash Chowk arcade shops, chai dhabas, octagonal chhatri corner kiosks, Jaipur-pink bazaar archways, "
        "bougainvillea planters, overhead festive string lights, heritage cast-iron lamps) and upgraded all 20 "
        "handmade_z16 recipes with warm night emissives & lightEmit anchors."
    )
    zpath.write_text(json.dumps(zdoc, indent=2) + "\n")

    for vcid in ("c12_11", "c13_11"):
        vp = ROOT / "public/world/part2/z_vibes/chunks" / f"{vcid}.json"
        if vp.exists():
            vdoc = json.loads(vp.read_text())
            for p in vdoc.get("placements", []):
                p["scale"] = clamp_scale(p.get("scale", 1.0))
                if not p.get("why") or len(p["why"]) < 15:
                    p["why"] = f"Curated Makar Sankranti rooftop & street vibe overlay in {vcid}"
            vp.write_text(json.dumps(vdoc, indent=2) + "\n")

    print(f"\n=== REBUILD Z16 SUMMARY ===\nTotal placements: {total_out}\nTotal new high-craft additions: {stats['added_total']}")
    for k in sorted(stats):
        if k.startswith("added_"): print(f"  {k}: {stats[k]}")


if __name__ == "__main__":
    main()
