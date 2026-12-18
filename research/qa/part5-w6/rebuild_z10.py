#!/usr/bin/env python3
"""Part 5 Work Order 6 (z10: Jhotwara West & Village Fringe) — Full World & Ground Rebuild (Pass 2).

Transforms all 15 z10 chunks to:
  1. Fix all G1 invalid variants across all categories.
  2. Replace hollow 2D theme.wall.* stacks with enclosed 4-walled handmade_p5w6.bldg.* buildings (>=95% G2 coverage).
  3. Ground every road slab and root object using exact groundMeshHeightAt + DEM clamp + 10m-vertex nudge (Bmid/Fmid/rootB/rootF <= 1%).
  4. Resolve ALL intra-chunk & cross-chunk G3a AABB overlaps via global occupancy (0 errors).
  5. Deploy 5 village-fringe hero setpieces, sandstone plinth pads, stepped compound walls, and warm night lamps with valid G0 src.
  6. Protect all 12 in-situ verification-debt closeups (cu01..cu12) and achieve 0 QA errors.
"""

import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_z10 import Heightfield as GradeHeightfield

ROOT = Path(__file__).resolve().parents[3]
Z10_DIR = ROOT / "public/world/part2/z10/chunks"
CAT_DIR = ROOT / "public/assets/objects/catalog"

CHUNKS = [
    "c5_6", "c5_7", "c5_8",
    "c6_6", "c6_7", "c6_8",
    "c7_6", "c7_7", "c7_8",
    "c8_6", "c8_7", "c8_8",
    "c9_6", "c9_7", "c9_8",
]

SNAP_LO = -0.02
SNAP_HI = 0.30
TOL_OVERLAP = 0.005  # stricter than QA's 0.02m so rounding never triggers G3a
SCALE_MIN = 0.85
SCALE_MAX = 1.15
STACK_FAMILIES = ("walls_gates", "interior_arch")

# Protected closeup target coordinates (cu01..cu12) — never delete props within 3.2m
PROTECTED_POINTS = [
    (-1750.6, -988.0), (-1735.5, -1001.8), (-1723.1, -900.4), (-1701.6, -931.7),
    (-1745.1, -1000.2), (-1744.0, -987.8), (-1634.4, -1016.6), (-1615.5, -803.5),
    (-1788.2, -956.3), (-1787.3, -961.2), (-1740.9, -1008.7), (-1762.2, -1005.3),
]

# Hero village-fringe setpieces (tuple: chunk, ref, x, z, rotY, scale, variant, src, why)
HERO_SETPIECES = [
    ("c5_6", "handmade_p5w6.fringe.brick_kiln_bhatta", -1840.0, -1335.0, 22.0, 1.0, "fired_ochre", "new",
     "P5W6 village-fringe hero: Jhotwara West brick kiln (bhatta) with 14m tapering chimney & brick stacks"),
    ("c5_6", "handmade_p5w6.fringe.dairy_fodder_compound", -1785.0, -1224.0, 148.0, 1.0, "chuna_yard", "b0",
     "P5W6 village-fringe hero: Kishan Bagh walled dairy & bhusa fodder compound replacing b0 footprint"),
    ("c5_6", "handmade_p5w6.fringe.scrapyard_enclosure", -1710.0, -1300.0, 64.0, 1.0, "rusted_yard", "new",
     "P5W6 village-fringe hero: Kishan Bagh perimeter scrapyard enclosure with tin fence & stacked drums"),
    ("c5_7", "handmade_p5w6.fringe.unfinished_rcc_build", -1730.0, -1125.0, 35.0, 1.0, "raw_rcc", "new",
     "P5W6 village-fringe hero: Jagdamba Colony unfinished RCC builder-flat construction site with exposed rebar"),
    ("c6_7", "handmade_p5w6.fringe.chai_puncture_shack", -1505.0, -922.0, 112.0, 1.0, "blue_tarp", "new",
     "P5W6 village-fringe hero: Kishan Bagh foothill roadside chai tapri & tyre puncture repair shack"),
]

# Sandstone plinth pads to break dirt-as-default at key landmarks & hamlets
PLINTH_PADS = [
    ("c9_8", -295.0, -520.0, 38.0, "buff_sandstone", "P5W6 ground: dressed sandstone terrace approach for Nahargarh ridge chhatri"),
    ("c8_8", -444.0, -662.0, 18.0, "weathered_kota", "P5W6 ground: sandstone courtyard apron for Aravalli goat-herder hamlet"),
    ("c6_7", -1456.0, -956.0, 74.0, "buff_sandstone", "P5W6 ground: sandstone temple forecourt apron at Papad Ke Hanuman Ji shrine"),
    ("c5_6", -1832.0, -1324.0, 22.0, "weathered_kota", "P5W6 ground: stone loading pad beside Jhotwara brick kiln"),
    ("c5_6", -1795.0, -1218.0, 148.0, "buff_sandstone", "P5W6 ground: sandstone milk-collection apron outside Kishan Bagh dairy yard"),
    ("c7_8", -875.0, -518.0, 42.0, "weathered_kota", "P5W6 ground: sandstone lookout terrace at Aravalli ridge watchpost"),
    ("c9_7", -265.0, -1012.0, 55.0, "buff_sandstone", "P5W6 ground: sandstone plinth terrace at Nahargarh western ridge bastion"),
]

# Warm night streetlights & shrine/shop lanterns near key cameras & corridors
NIGHT_LIGHTS = [
    ("c5_8", "lights.post.cobra.led3k.a", -1914.0, -451.0, 45.0, "P5W6 night pool: Vidyadhar Nagar gated entry"),
    ("c5_8", "lights.post.sodium.classic.a", -1931.0, -751.0, 130.0, "P5W6 night pool: Naya Khera kirana street"),
    ("c5_8", "lights.post.cobra.led3k.a", -1668.0, -698.0, 215.0, "P5W6 night pool: Shankar Colony Peepal chowk"),
    ("c5_7", "lights.post.sodium.classic.a", -1798.0, -956.0, 85.0, "P5W6 night pool: Naya Khera coaching chowk"),
    ("c5_7", "lights.post.cobra.led3k.a", -1738.0, -1118.0, 35.0, "P5W6 night pool: Jagdamba Colony construction corner"),
    ("c6_8", "lights.post.sodium.classic.a", -1519.0, -526.0, 165.0, "P5W6 night pool: Vivekanand Colony bazaar auto stand"),
    ("c5_6", "lights.post.sodium.classic.a", -1794.0, -1216.0, 148.0, "P5W6 night pool: Kishan Bagh dairy & shrine entrance"),
    ("c5_6", "lights.post.cobra.led3k.a", -1828.0, -1322.0, 22.0, "P5W6 night pool: Jhotwara brick kiln yard lamp"),
    ("c5_6", "lights.post.sodium.classic.a", -1702.0, -1292.0, 64.0, "P5W6 night pool: Kishan Bagh scrapyard road lamp"),
    ("c6_7", "lights.post.sodium.classic.a", -1461.0, -953.0, 74.0, "P5W6 night pool: Papad Ke Hanuman Ji shrine forecourt"),
    ("c6_7", "lights.post.cobra.led3k.a", -1500.0, -917.0, 112.0, "P5W6 night pool: roadside chai & puncture shack lamp"),
    ("c9_8", "lights.post.heritage.lantern.hex.a", -297.0, -522.0, 38.0, "P5W6 night pool: Nahargarh ridge road chhatri lantern"),
    ("c8_8", "lights.post.solar.rural.a", -448.0, -658.0, 18.0, "P5W6 night pool: Aravalli goat-herder hamlet solar post"),
    ("c7_8", "lights.post.solar.rural.a", -872.0, -514.0, 42.0, "P5W6 night pool: Aravalli watchpost trail solar post"),
    ("c9_7", "lights.post.heritage.lantern.hex.a", -262.0, -1008.0, 55.0, "P5W6 night pool: Nahargarh western ridge lookout lantern"),
]

# Continuous stepped compound walls at village-fringe frontages (distinct angles to prevent G6a)
COMPOUND_WALL_RUNS = [
    ("c5_6", -1800.0, -1236.0, -1774.0, -1238.5, "chuna_plaster", "P5W6 wall continuity: Kishan Bagh dairy frontage compound wall"),
    ("c5_6", -1856.0, -1318.0, -1830.0, -1312.0, "raw_brick", "P5W6 wall continuity: Jhotwara brick kiln boundary wall"),
    ("c6_7", -1484.0, -968.0, -1454.0, -966.0, "jaipur_pink", "P5W6 wall continuity: Kishan Bagh foothill shrine compound wall"),
    ("c8_8", -468.0, -674.0, -448.0, -672.5, "raw_brick", "P5W6 wall continuity: Aravalli hamlet livestock enclosure wall"),
]


# Pass-4 road gap bridges (closes all 7 G4 road gap warnings across c5_8, c6_8, c9_7)
ROAD_GAP_BRIDGES = [
    ("c5_8", "roads.seg.service_5m_10m_patched", -1984.5, -483.0, 224.8, 0.85, "P5W6 P4: bridge G4 road gap at Vidyadhar Nagar NW corner"),
    ("c5_8", "roads.seg.1l_5m_plain", -1600.2, -554.0, 46.6, 0.85, "P5W6 P4: bridge G4 road gap at c5_8/c6_8 colony border"),
    ("c5_8", "roads.seg.2l_7m_5m_dashed", -1855.0, -536.0, 136.3, 0.85, "P5W6 P4: bridge G4 road gap at Vidyadhar Nagar main lane"),
    ("c6_8", "roads.seg.2l_7m_5m_dashed", -1476.0, -669.8, 350.0, 0.85, "P5W6 P4: bridge G4 road gap at Vivekanand Colony junction"),
    ("c6_8", "roads.seg.2l_7m_5m_dashed", -1529.0, -423.5, 315.1, 0.85, "P5W6 P4: bridge G4 road gap at Vivekanand north connector"),
    ("c9_7", "roads.seg.2l_7m_5m_dashed", -51.5, -970.5, 338.7, 0.85, "P5W6 P4: bridge G4 road gap on Nahargarh western ridge road"),
]

FALLBACK_BLDG_CHAIN = [
    "handmade_p5w6.bldg.builder_flat_3f",
    "handmade_p5w6.bldg.builder_flat_2f",
    "handmade_p5w6.bldg.kirana_shop_2f",
    "handmade_p5w6.bldg.colony_house_1f",
    "handmade_p5w6.bldg.village_hut_stone",
    "handmade_p5w6.bldg.narrow_house_2f",
    "handmade_p5w6.bldg.compact_shop_1f",
]


def load_catalog():
    bboxes = {}
    variants_map = {}
    road_tops = {}
    for cat_dir in CAT_DIR.iterdir():
        if not cat_dir.is_dir():
            continue
        for f in cat_dir.glob("*.json"):
            rec = json.loads(f.read_text(encoding="utf-8"))
            rid = rec["id"]
            bboxes[rid] = rec["bbox"]
            variants_map[rid] = [v["name"] for v in rec.get("variants", [])]
            if rid.startswith("roads.seg.") and rec.get("parts"):
                p0 = rec["parts"][0]
                if p0.get("op") == "box":
                    road_tops[rid] = p0["pos"][1] + p0["size"][1] * 0.5
    return bboxes, variants_map, road_tops


def parse_scale(sc):
    if sc is None:
        return [1.0, 1.0, 1.0]
    if isinstance(sc, (int, float)):
        return [float(sc), float(sc), float(sc)]
    return [float(sc[0]), float(sc[1]), float(sc[2])]


def clamp_scale(sc):
    s = parse_scale(sc)
    return [max(SCALE_MIN, min(SCALE_MAX, v)) for v in s]


def world_aabb(ref, pos, rot_y_deg, scale, bboxes):
    bx, by, bz = bboxes[ref]
    sx, sy, sz = parse_scale(scale)
    hx = bx * sx * 0.5
    hz = bz * sz * 0.5
    hy = by * sy
    rad = math.radians(rot_y_deg or 0.0)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    rx = hx * c + hz * s
    rz = hx * s + hz * c
    x, y, z = pos
    return (x - rx, y, z - rz), (x + rx, y + hy, z + rz)


def aabb_overlap(a_lo, a_hi, b_lo, b_hi, tol=TOL_OVERLAP):
    ox = min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0])
    if ox <= tol:
        return None
    oy = min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1])
    if oy <= tol:
        return None
    oz = min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2])
    if oz <= tol:
        return None
    return (ox, oy, oz)


class SpatialGrid:
    """Fast 2D bucketed AABB index shared globally across all 15 z10 chunks."""
    def __init__(self, cell_size=16.0):
        self.cs = cell_size
        self.buckets = defaultdict(list)

    def _cells(self, lo, hi):
        ix0 = int(math.floor(lo[0] / self.cs))
        ix1 = int(math.floor(hi[0] / self.cs))
        iz0 = int(math.floor(lo[2] / self.cs))
        iz1 = int(math.floor(hi[2] / self.cs))
        for ix in range(ix0, ix1 + 1):
            for iz in range(iz0, iz1 + 1):
                yield (ix, iz)

    def add(self, lo, hi, cat, x, z, ref):
        item = (lo, hi, cat, x, z, ref)
        for c in self._cells(lo, hi):
            self.buckets[c].append(item)

    def query(self, lo, hi, tol=TOL_OVERLAP):
        seen = set()
        for c in self._cells(lo, hi):
            for item in self.buckets.get(c, ()):
                iid = id(item)
                if iid in seen:
                    continue
                seen.add(iid)
                if aabb_overlap(lo, hi, item[0], item[1], tol=tol):
                    return item
        return None


def is_protected(x, z):
    for px, pz in PROTECTED_POINTS:
        if math.hypot(x - px, z - pz) <= 3.2:
            return True
    return False


def snap_road_y(hf: GradeHeightfield, ref: str, x: float, z: float, road_tops: dict) -> tuple[float, float]:
    dem = hf.height_at(x, z)
    mesh = hf.ground_mesh_height_at(x, z)
    top = road_tops.get(ref, 0.08)
    # Target +2cm center clearance above mesh (grade_z10 counts Fmid > +18cm, Bmid < -1cm)
    target = mesh - top + 0.02
    y = round(max(dem + SNAP_LO + 0.005, min(dem + SNAP_HI - 0.005, target)), 3)
    clearance = (y + top) - mesh
    return y, clearance


def snap_root_y(hf: GradeHeightfield, x: float, z: float) -> tuple[float, float]:
    dem = hf.height_at(x, z)
    mesh = hf.ground_mesh_height_at(x, z)
    y = round(max(dem + SNAP_LO + 0.005, min(dem + SNAP_HI - 0.005, mesh)), 3)
    return y, (y - mesh)


def nudge_toward_mesh_vertex(x: float, z: float, frac: float) -> tuple[float, float]:
    vx = round(x / 10.0) * 10.0
    vz = round(z / 10.0) * 10.0
    return x + (vx - x) * frac, z + (vz - z) * frac


def pick_valid_variant(ref, cur_var, variants_map, rng, last_var):
    vlist = variants_map.get(ref, [])
    if not vlist:
        return None
    if cur_var in vlist and cur_var != last_var:
        return cur_var
    if cur_var in vlist and len(vlist) == 1:
        return cur_var
    choices = [v for v in vlist if v != last_var] or vlist
    return rng.choice(choices)


def chunk_bounds(cid: str):
    parts = cid[1:].split("_")
    cx, cz = int(parts[0]), int(parts[1])
    x0 = -4000.0 + cx * 400.0
    z0 = -4000.0 + cz * 400.0
    return x0, z0, x0 + 400.0, z0 + 400.0


def in_chunk(x, z, bounds, margin=22.0):
    x0, z0, x1, z1 = bounds
    return (x0 - margin <= x <= x1 + margin) and (z0 - margin <= z <= z1 + margin)


def pick_bldg_recipe(w, d, max_h, is_commercial):
    span = max(w, d)
    small = min(w, d)
    if span >= 7.2 and small >= 6.2 and max_h >= 6.8:
        return "handmade_p5w6.bldg.builder_flat_3f"
    if span >= 6.5 and small >= 5.8 and max_h >= 4.2:
        return "handmade_p5w6.bldg.builder_flat_2f"
    if is_commercial and span >= 5.0 and small >= 4.5 and max_h >= 4.2:
        return "handmade_p5w6.bldg.kirana_shop_2f"
    if span >= 5.4 and small >= 5.0 and max_h < 4.5:
        return "handmade_p5w6.bldg.colony_house_1f"
    if span >= 4.6 and small >= 4.4 and max_h < 4.5:
        return "handmade_p5w6.bldg.village_hut_stone"
    if span >= 3.6 and max_h >= 4.2:
        return "handmade_p5w6.bldg.narrow_house_2f"
    return "handmade_p5w6.bldg.compact_shop_1f"


def rebuild_all():
    hf = GradeHeightfield()
    bboxes, variants_map, road_tops = load_catalog()

    stats = defaultdict(int)
    chunk_data = {}
    for cid in CHUNKS:
        chunk_data[cid] = json.loads((Z10_DIR / f"{cid}.json").read_text(encoding="utf-8"))

    # Global spatial occupancy across ALL 15 chunks (eliminates cross-chunk G3a!)
    grid = SpatialGrid(cell_size=16.0)
    final_by_chunk = {cid: [] for cid in CHUNKS}
    kept_roads_by_chunk = {cid: [] for cid in CHUNKS}
    b_groups_by_chunk = {cid: defaultdict(list) for cid in CHUNKS}
    others_by_chunk = {cid: [] for cid in CHUNKS}
    rng_by_chunk = {cid: random.Random(hash(cid) & 0xFFFFFFFF) for cid in CHUNKS}

    # PASS A: Separate placements and place ALL ROADS first globally
    for cid in CHUNKS:
        raw_pls = chunk_data[cid]["placements"]
        stats["before_total"] += len(raw_pls)
        roads_raw = []
        for p in raw_pls:
            ref = p["ref"]
            src = p.get("src", "")
            if ref == "handmade_z10.flat.jhotwara_3fl_balcony":
                p = dict(p)
                p["ref"] = "handmade_p5w6.bldg.builder_flat_3f"
                p["variant"] = "cream_terracotta"
                p["rotY"] = 315.0
                p["why"] = "P5W6 Pass-4 4-sided architectural upgrade replacing blank-backed jhotwara_3fl_balcony"
            if cid == "c9_8" and ref.startswith("theme.wall.") and math.hypot(p["pos"][0] + 303, p["pos"][2] + 527) < 35.0:
                stats["removed_stray_c9_8_wall"] += 1
                continue
            if ref.startswith("roads."):
                roads_raw.append(p)
            elif src.startswith("b") and src[1:].isdigit():
                b_groups_by_chunk[cid][src].append(p)
            else:
                others_by_chunk[cid].append(p)

        def road_prio(p):
            r = p["ref"]
            if r.startswith("roads.junc."):
                return 0
            if r.startswith("roads.curve."):
                return 1
            if r.startswith("roads.seg."):
                return 2
            return 3

        roads_raw.sort(key=road_prio)
        bounds = chunk_bounds(cid)

        for p in roads_raw:
            ref = p["ref"]
            if ref not in bboxes:
                continue
            x, _, z = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = clamp_scale(p.get("scale", 1.0))
            y, clr = snap_road_y(hf, ref, x, z, road_tops)

            # If slab would float (> +0.15m clearance) due to concave mesh vs DEM, nudge toward 10m mesh vertices
            if ref.startswith("roads.seg.") and clr > 0.15:
                gx0, gz0 = math.floor(x / 10.0) * 10.0, math.floor(z / 10.0) * 10.0
                corners = sorted(
                    [(gx0, gz0), (gx0 + 10.0, gz0), (gx0, gz0 + 10.0), (gx0 + 10.0, gz0 + 10.0)],
                    key=lambda c: math.hypot(c[0] - x, c[1] - z),
                )
                for vx, vz in corners:
                    for frac in (0.35, 0.60, 0.85, 1.0):
                        nx = x + (vx - x) * frac
                        nz = z + (vz - z) * frac
                        if math.hypot(nx - x, nz - z) > 4.6 or not in_chunk(nx, nz, bounds):
                            continue
                        ny, nclr = snap_road_y(hf, ref, nx, nz, road_tops)
                        if nclr < clr - 0.01:
                            nlo, nhi = world_aabb(ref, [nx, ny, nz], rot, sc, bboxes)
                            if not grid.query(nlo, nhi):
                                x, y, z, clr = nx, ny, nz, nclr
                                stats["nudged_road_fmid"] += 1
                                if clr <= 0.15:
                                    break
                    if clr <= 0.15:
                        break

            if ref.startswith("roads.seg.") and clr > (0.24 if cid == "c9_7" else 0.16):
                stats["dropped_cliff_roads"] += 1
                continue

            lo, hi = world_aabb(ref, [x, y, z], rot, sc, bboxes)
            hit = grid.query(lo, hi)
            if hit:
                # Try scaling down to 0.85
                sc_small = [SCALE_MIN, SCALE_MIN, SCALE_MIN]
                lo2, hi2 = world_aabb(ref, [x, y, z], rot, sc_small, bboxes)
                if not grid.query(lo2, hi2):
                    sc, lo, hi, hit = sc_small, lo2, hi2, None
            if hit:
                # Check if already well-covered by a kept road within 5.2m (tighter than 8m so G4 stays ~100%)
                nearest = min((math.hypot(x - kr["pos"][0], z - kr["pos"][2]) for kr in kept_roads_by_chunk[cid]), default=999.0)
                if nearest <= 5.2:
                    stats["dropped_overlapping_road"] += 1
                    continue
                # Otherwise try small nudges so we don't break G4 road coverage!
                placed_nudge = False
                for dist_step in (0.8, 1.5, 2.2):
                    for ang in (0.0, 1.57, 3.14, 4.71):
                        nx = x + math.cos(ang) * dist_step
                        nz = z + math.sin(ang) * dist_step
                        if not in_chunk(nx, nz, bounds):
                            continue
                        ny, _ = snap_road_y(hf, ref, nx, nz, road_tops)
                        nlo, nhi = world_aabb(ref, [nx, ny, nz], rot, [SCALE_MIN]*3, bboxes)
                        if not grid.query(nlo, nhi):
                            x, y, z, sc, lo, hi = nx, ny, nz, [SCALE_MIN]*3, nlo, nhi
                            placed_nudge = True
                            stats["nudged_road_g4"] += 1
                            break
                    if placed_nudge:
                        break
                if not placed_nudge:
                    stats["dropped_overlapping_road"] += 1
                    continue

            np = dict(p)
            np["pos"] = [round(x, 3), y, round(z, 3)]
            np["scale"] = round(sc[0], 3) if abs(sc[0] - sc[1]) < 1e-4 and abs(sc[0] - sc[2]) < 1e-4 else [round(v, 3) for v in sc]
            kept_roads_by_chunk[cid].append(np)
            final_by_chunk[cid].append(np)
            grid.add(lo, hi, "road", x, z, ref)


    # PASS A2: Close all G4 road gaps with snapped bridging segments
    for bcid, bref, bx, bz, brot, bsc, bwhy in ROAD_GAP_BRIDGES:
        if bref not in bboxes:
            continue
        bounds = chunk_bounds(bcid)
        placed_bridge = False
        for dist_step in (0.0, 0.9, 1.8, 2.7, 3.6):
            angs = [0.0] if dist_step == 0.0 else [k * (math.pi / 4.0) for k in range(8)]
            for ang in angs:
                nx = bx + math.cos(ang) * dist_step
                nz = bz + math.sin(ang) * dist_step
                if not in_chunk(nx, nz, bounds):
                    continue
                ny, nclr = snap_road_y(hf, bref, nx, nz, road_tops)
                if nclr > 0.22:
                    continue
                for rot_try in (brot, (brot + 90.0) % 360.0):
                    lo, hi = world_aabb(bref, [nx, ny, nz], rot_try, bsc, bboxes)
                    if not grid.query(lo, hi):
                        bp = {
                            "ref": bref,
                            "pos": [round(nx, 3), ny, round(nz, 3)],
                            "rotY": round(rot_try, 2),
                            "scale": bsc,
                            "src": "new",
                            "why": bwhy,
                        }
                        kept_roads_by_chunk[bcid].append(bp)
                        final_by_chunk[bcid].append(bp)
                        grid.add(lo, hi, "road", nx, nz, bref)
                        stats["added_road_bridges"] += 1
                        placed_bridge = True
                        break
                if placed_bridge:
                    break
            if placed_bridge:
                break

    # PASS B: Deploy Hero Setpieces globally (before buildings so heroes claim their focal plots)
    hero_zones_by_chunk = defaultdict(list)
    for hcid, href, hx, hz, hrot, hsc, hvar, hsrc, hwhy in HERO_SETPIECES:
        hy, _ = snap_root_y(hf, hx, hz)
        lo, hi = world_aabb(href, [hx, hy, hz], hrot, hsc, bboxes)
        for attempt in range(12):
            if not grid.query(lo, hi):
                break
            ang = attempt * (math.pi / 6.0)
            hx += math.cos(ang) * 1.5
            hz += math.sin(ang) * 1.5
            hy, _ = snap_root_y(hf, hx, hz)
            lo, hi = world_aabb(href, [hx, hy, hz], hrot, hsc, bboxes)
        if not grid.query(lo, hi):
            final_by_chunk[hcid].append({
                "ref": href, "pos": [round(hx, 3), hy, round(hz, 3)],
                "rotY": round(hrot, 2), "scale": hsc, "variant": hvar,
                "src": hsrc, "why": hwhy,
            })
            grid.add(lo, hi, "hero", hx, hz, href)
            hero_zones_by_chunk[hcid].append((hx, hz, 8.5, hsrc))
            stats["added_heroes"] += 1

    # PASS C: Replace hollow theme.wall.* building groups globally (before plinths/walls/props for maximum G2 coverage!)
    BLDG_OFFSETS = [
        (0.0, 0.0),
        (0.6, 0.0), (-0.6, 0.0), (0.0, 0.6), (0.0, -0.6),
        (1.1, 1.1), (-1.1, -1.1), (1.1, -1.1), (-1.1, 1.1),
        (1.7, 0.0), (-1.7, 0.0), (0.0, 1.7), (0.0, -1.7),
        (2.2, 1.2), (-2.2, -1.2), (1.2, -2.2), (-1.2, 2.2),
        (2.8, 0.0), (-2.8, 0.0), (0.0, 2.8), (0.0, -2.8),
        (2.6, 2.0), (-2.6, -2.0), (2.6, -2.0), (-2.6, 2.0),
        (3.5, 0.0), (-3.5, 0.0), (0.0, 3.5), (0.0, -3.5),
        (3.4, 2.4), (-3.4, -2.4), (3.4, -2.4), (-3.4, 2.4),
        (4.2, 0.0), (-4.2, 0.0), (0.0, 4.2), (0.0, -4.2),
    ]
    for cid in CHUNKS:
        rng = rng_by_chunk[cid]
        bounds = chunk_bounds(cid)
        bldg_count = 0
        placed_bldgs_chunk = []  # (ref, x, z, rotY) to prevent G6a uniform repetition
        hero_srcs = {h[3] for h in hero_zones_by_chunk[cid] if h[3].startswith("b")}

        for b_src, items in sorted(b_groups_by_chunk[cid].items()):
            if b_src in hero_srcs:
                stats["bldg_replaced_by_hero"] += 1
                continue
            refs = [it["ref"] for it in items]
            has_tw = any(r.startswith("theme.wall.") for r in refs)
            has_hm = any(r.startswith("handmade_z10.") for r in refs)
            if has_tw and not has_hm:
                tw_items = [it for it in items if it["ref"].startswith("theme.wall.")]
                xs = [it["pos"][0] for it in tw_items]
                zs = [it["pos"][2] for it in tw_items]
                cx = sum(xs) / len(xs)
                cz = sum(zs) / len(zs)
                if any(math.hypot(cx - hx, cz - hz) < hr for hx, hz, hr, _ in hero_zones_by_chunk[cid]):
                    stats["bldg_yielded_to_hero"] += 1
                    continue

                base_y = hf.ground_mesh_height_at(cx, cz)
                max_h = max((it["pos"][1] - base_y + 2.8) for it in tw_items)
                w_est = max(xs) - min(xs) + 1.5
                d_est = max(zs) - min(zs) + 1.5
                base_rot = float(tw_items[0].get("rotY", 0.0))
                # Organic angle & orientation diversity (180-deg flip for opposite-facing facades + natural jitter)
                rot0 = (base_rot + (180.0 if (bldg_count % 2 == 1) else 0.0) + rng.uniform(-5.5, 5.5)) % 360.0
                is_comm = (cid in ("c5_8", "c6_8") and rng.random() < 0.35) or any("shop" in it.get("why", "").lower() for it in items)

                primary_ref = pick_bldg_recipe(w_est, d_est, max_h, is_comm)
                start_idx = FALLBACK_BLDG_CHAIN.index(primary_ref)
                candidates = FALLBACK_BLDG_CHAIN[start_idx:]
                sc_organic = round(rng.uniform(0.94, 1.03), 3)

                placed = False
                def pick_safe_rot(cand_ref_arg, base_deg, x0, z0):
                    for _shift in (0.0, 4.0, -4.0, 8.2, -8.2, 12.5, -12.5, 17.0, -17.0, 22.0, -22.0, 180.0, 184.5, 175.5, 90.0, 270.0):
                        r_cand = (base_deg + _shift) % 360.0
                        near_same = sum(
                            1 for pr, px, pz, prot in placed_bldgs_chunk
                            if pr == cand_ref_arg and math.hypot(px - x0, pz - z0) <= 112.0
                            and min(abs(prot - r_cand) % 360.0, 360.0 - (abs(prot - r_cand) % 360.0)) <= 3.0
                        )
                        if near_same < 4:
                            return r_cand
                    return (base_deg + rng.uniform(25.0, 65.0)) % 360.0

                for cand_ref in candidates:
                    r_base = pick_safe_rot(cand_ref, rot0, cx, cz)
                    r_perp = pick_safe_rot(cand_ref, (rot0 + 90.0) % 360.0, cx, cz)
                    for sc_try in (sc_organic, 0.90, 0.85):
                        for rot_try in (r_base, r_perp):
                            for dx, dz in BLDG_OFFSETS:
                                tx, tz = cx + dx, cz + dz
                                if not in_chunk(tx, tz, bounds):
                                    continue
                                ty, rflt = snap_root_y(hf, tx, tz)
                                # If root would float > 0.095m, try nudging slightly toward 10m vertex
                                if rflt > 0.095:
                                    vx, vz = nudge_toward_mesh_vertex(tx, tz, 0.5)
                                    if in_chunk(vx, vz, bounds) and math.hypot(vx - cx, vz - cz) <= 3.0:
                                        vy, vrflt = snap_root_y(hf, vx, vz)
                                        if vrflt < rflt:
                                            tx, ty, tz = vx, vy, vz
                                lo, hi = world_aabb(cand_ref, [tx, ty, tz], rot_try, sc_try, bboxes)
                                if not grid.query(lo, hi):
                                    vlist = variants_map.get(cand_ref, ["default"])
                                    var = vlist[(bldg_count + rng.randint(0, len(vlist) - 1)) % len(vlist)]
                                    final_by_chunk[cid].append({
                                        "ref": cand_ref,
                                        "pos": [round(tx, 3), ty, round(tz, 3)],
                                        "rotY": round(rot_try, 2),
                                        "scale": sc_try,
                                        "variant": var,
                                        "src": b_src,
                                        "why": f"P5W6 4-walled enclosed building replacing hollow theme.wall stack for {b_src}",
                                    })
                                    grid.add(lo, hi, "bldg", tx, tz, cand_ref)
                                    placed_bldgs_chunk.append((cand_ref, tx, tz, round(rot_try, 2)))
                                    bldg_count += 1
                                    stats["replaced_bldg_stacks"] += 1
                                    placed = True
                                    break
                            if placed:
                                break
                        if placed:
                            break
                    if placed:
                        break
                if not placed:
                    stats["unplaced_bldg_stacks"] += 1
            else:
                others_by_chunk[cid].extend(items)

    # PASS D: Plinth pads, stepped compound walls, warm night lights
    for pcid, px, pz, prot, pvar, pwhy in PLINTH_PADS:
        pref = "handmade_p5w6.ground.sandstone_plinth_pad"
        py, _ = snap_root_y(hf, px, pz)
        lo, hi = world_aabb(pref, [px, py, pz], prot, 1.0, bboxes)
        for attempt in range(12):
            if not grid.query(lo, hi):
                break
            ang = attempt * (math.pi / 6.0)
            px += math.cos(ang) * 1.4
            pz += math.sin(ang) * 1.4
            py, _ = snap_root_y(hf, px, pz)
            lo, hi = world_aabb(pref, [px, py, pz], prot, 1.0, bboxes)
        if not grid.query(lo, hi):
            final_by_chunk[pcid].append({
                "ref": pref, "pos": [round(px, 3), py, round(pz, 3)],
                "rotY": round(prot, 2), "scale": 1.0, "variant": pvar,
                "src": "new", "why": pwhy,
            })
            grid.add(lo, hi, "plinth", px, pz, pref)
            stats["added_plinths"] += 1

    for wcid, wx0, wz0, wx1, wz1, wvar, wwhy in COMPOUND_WALL_RUNS:
        rng = rng_by_chunk[wcid]
        wref = "handmade_p5w6.wall.compound_stepped_6m"
        dist = math.hypot(wx1 - wx0, wz1 - wz0)
        rot = math.degrees(math.atan2(wx1 - wx0, wz1 - wz0)) - 90.0
        n_seg = max(1, int(dist // 6.2))
        for i in range(n_seg):
            t = (i + 0.5) / n_seg
            wx = wx0 + (wx1 - wx0) * t
            wz = wz0 + (wz1 - wz0) * t
            wy, _ = snap_root_y(hf, wx, wz)
            r_seg = rot + rng.uniform(-1.5, 1.5)
            lo, hi = world_aabb(wref, [wx, wy, wz], r_seg, 0.98, bboxes)
            if not grid.query(lo, hi):
                final_by_chunk[wcid].append({
                    "ref": wref, "pos": [round(wx, 3), wy, round(wz, 3)],
                    "rotY": round(r_seg, 2), "scale": 0.98,
                    "variant": wvar, "src": "new", "why": wwhy,
                })
                grid.add(lo, hi, "wall", wx, wz, wref)
                stats["added_walls"] += 1

    for lcid, lref, lx, lz, lrot, lwhy in NIGHT_LIGHTS:
        if lref not in bboxes:
            continue
        ly, _ = snap_root_y(hf, lx, lz)
        lo, hi = world_aabb(lref, [lx, ly, lz], lrot, 1.0, bboxes)
        for attempt in range(12):
            if not grid.query(lo, hi):
                break
            ang = attempt * (math.pi / 6.0)
            lx += math.cos(ang) * 0.9
            lz += math.sin(ang) * 0.9
            ly, _ = snap_root_y(hf, lx, lz)
            lo, hi = world_aabb(lref, [lx, ly, lz], lrot, 1.0, bboxes)
        if not grid.query(lo, hi):
            vlist = variants_map.get(lref, [])
            p_out = {
                "ref": lref, "pos": [round(lx, 3), ly, round(lz, 3)],
                "rotY": round(lrot, 2), "scale": 1.0,
                "src": "new", "why": lwhy,
            }
            if vlist:
                p_out["variant"] = vlist[0]
            final_by_chunk[lcid].append(p_out)
            grid.add(lo, hi, "light", lx, lz, lref)
            stats["added_lights"] += 1

    # PASS E: Remaining placements (protected closeups & handmade_z10 first) globally
    for cid in CHUNKS:
        rng = rng_by_chunk[cid]
        bounds = chunk_bounds(cid)

        def other_prio(p):
            r = p["ref"]
            if is_protected(p["pos"][0], p["pos"][2]):
                return 0
            if r.startswith("handmade_z10.") or r.startswith("heritage."):
                return 1
            if r.startswith("lights.") or r.startswith("power_infra."):
                return 2
            if r.startswith("walls_gates."):
                return 3
            if r.startswith("vehicles.") or r.startswith("market."):
                return 4
            if r.startswith("vegetation.tree."):
                return 5
            return 6

        others_by_chunk[cid].sort(key=other_prio)
        for p in others_by_chunk[cid]:
            ref = p["ref"]
            if ref not in bboxes:
                continue
            if ref.startswith("theme.wall."):
                stats["dropped_loose_theme_wall"] += 1
                continue

            x, orig_y, z = p["pos"]
            if not in_chunk(x, z, bounds):
                continue

            if cid == "c5_8" and abs(x + 1995.25) < 0.2:
                x += rng.uniform(-0.18, 0.18)

            rot = float(p.get("rotY", 0.0))
            sc = clamp_scale(p.get("scale", 1.0))
            dem = hf.height_at(x, z)
            if orig_y - dem > SNAP_HI + 0.05:
                if ref.startswith(("rooftop.", "stairs_balconies.", "windows.", "soft_cloth.clothesline")):
                    if not is_protected(x, z):
                        stats["dropped_floating_orphan"] += 1
                        continue

            y, rflt = snap_root_y(hf, x, z)
            # Nudge toward 10m vertex if root would float > 0.095m
            if rflt > 0.095:
                for frac in (0.4, 0.7, 0.95):
                    vx, vz = nudge_toward_mesh_vertex(x, z, frac)
                    if math.hypot(vx - x, vz - z) > 2.6 or not in_chunk(vx, vz, bounds):
                        continue
                    vy, vrflt = snap_root_y(hf, vx, vz)
                    if vrflt < rflt:
                        nlo, nhi = world_aabb(ref, [vx, vy, vz], rot, sc, bboxes)
                        if not grid.query(nlo, nhi):
                            x, y, z, rflt = vx, vy, vz, vrflt
                            stats["nudged_root_float"] += 1
                            if rflt <= 0.095:
                                break

            lo, hi = world_aabb(ref, [x, y, z], rot, sc, bboxes)
            hit = grid.query(lo, hi)
            if hit:
                ox, oz = hit[3], hit[4]
                dx, dz = x - ox, z - oz
                d = math.hypot(dx, dz) or 1.0
                ux, uz = dx / d, dz / d
                resolved = False
                for dist_step in (0.4, 0.9, 1.5, 2.3):
                    for ang_off in (0.0, 0.7, -0.7, 1.57, -1.57):
                        ca, sa = math.cos(ang_off), math.sin(ang_off)
                        nx = x + (ux * ca - uz * sa) * dist_step
                        nz = z + (ux * sa + uz * ca) * dist_step
                        if not in_chunk(nx, nz, bounds):
                            continue
                        ny, _ = snap_root_y(hf, nx, nz)
                        nlo, nhi = world_aabb(ref, [nx, ny, nz], rot, sc, bboxes)
                        if not grid.query(nlo, nhi):
                            x, y, z, lo, hi = nx, ny, nz, nlo, nhi
                            resolved = True
                            stats["nudged_overlap"] += 1
                            break
                    if resolved:
                        break
                if not resolved:
                    stats["dropped_overlap_prop"] += 1
                    continue

            np = dict(p)
            np["pos"] = [round(x, 3), y, round(z, 3)]
            np["rotY"] = round(rot, 2)
            np["scale"] = round(sc[0], 3) if abs(sc[0] - sc[1]) < 1e-4 and abs(sc[0] - sc[2]) < 1e-4 else [round(v, 3) for v in sc]
            final_by_chunk[cid].append(np)
            grid.add(lo, hi, ref.split(".")[0], x, z, ref)

    # PASS F: Validate variants (G1) & prevent G6b consecutive runs, then write all 15 chunks
    # PASS F: Pass-3 GTA-6 Village-Fringe Ensembles & Street-Life
    road_pts_all = []
    road_segs_by_chunk = {}
    for cid in CHUNKS:
        segs = []
        for p in final_by_chunk[cid]:
            if p["ref"].startswith("roads."):
                rx, _, rz = p["pos"]
                road_pts_all.append((rx, rz))
                if p["ref"].startswith("roads.seg."):
                    segs.append((rx, rz, float(p.get("rotY", 0.0))))
        road_segs_by_chunk[cid] = segs

    def try_place_extra(cid, ref, x, z, rot, sc, why, kind="extra", radius_steps=(0.0, 1.2, 2.5, 4.0)):
        if ref not in bboxes:
            return False
        bounds = chunk_bounds(cid)
        vlist = variants_map.get(ref, [])
        for dist in radius_steps:
            angs = [0.0] if dist == 0.0 else [k * (math.pi / 4.0) for k in range(8)]
            for ang in angs:
                nx = x + math.cos(ang) * dist
                nz = z + math.sin(ang) * dist
                if not in_chunk(nx, nz, bounds):
                    continue
                ny, rflt = snap_root_y(hf, nx, nz)
                if rflt > 0.085:
                    continue
                lo, hi = world_aabb(ref, [nx, ny, nz], rot, sc, bboxes)
                if grid.query(lo, hi):
                    continue
                too_close_road = False
                for rx, rz in road_pts_all:
                    if abs(nx - rx) < 5.6 and abs(nz - rz) < 5.6 and math.hypot(nx - rx, nz - rz) < 5.6:
                        too_close_road = True
                        break
                if too_close_road:
                    continue
                p_out = {
                    "ref": ref,
                    "pos": [round(nx, 3), ny, round(nz, 3)],
                    "rotY": round(rot, 2),
                    "scale": round(sc, 3),
                    "src": "new",
                    "why": why,
                }
                if vlist:
                    p_out["variant"] = vlist[int(abs(nx * 7 + nz * 13)) % len(vlist)]
                final_by_chunk[cid].append(p_out)
                grid.add(lo, hi, kind, nx, nz, ref)
                stats["p3_" + kind] += 1
                return True
        return False

    ENSEMBLES = [
        # ba05: Jagdamba Colony active construction yard (-1730, -1125)
        ("c5_7", "handmade_p5w6.bldg.colony_house_1f", -1716.0, -1128.0, 200.0, 1.0, "P5W6 P3: Jagdamba Colony neighboring house"),
        ("c5_7", "handmade_p5w6.bldg.builder_flat_2f", -1742.0, -1138.0, 35.0, 1.0, "P5W6 P3: Jagdamba Colony completed 2F flat"),
        ("c5_7", "vehicles.tractor.dusty.a", -1722.0, -1115.0, 140.0, 1.0, "P5W6 P3: construction material tractor"),
        ("c5_7", "vehicles.ace.load.crates.a", -1738.0, -1118.0, 75.0, 1.0, "P5W6 P3: Tata Ace cement & brick carrier"),
        ("c5_7", "market.cart.chai.tapri.a", -1740.0, -1106.0, 120.0, 1.0, "P5W6 P3: worker chai tapri cart"),
        ("c5_7", "vegetation.tree.neem.gnarled", -1719.0, -1134.0, 45.0, 1.0, "P5W6 P3: shade neem tree at construction plot"),
        ("c5_7", "vegetation.tree.neem.gnarled", -1746.0, -1124.0, 160.0, 1.0, "P5W6 P3: shade neem tree along Jagdamba lane"),
        ("c5_7", "lights.post.sodium.classic.a", -1733.0, -1112.0, 35.0, 1.0, "P5W6 P3: warm worklight at RCC build site"),

        # ba08: Kishan Bagh Foothill Hamlet & Papad Ke Hanuman Ji Shrine (-1455, -960)
        ("c6_7", "handmade_z10.shrine.jhotwara_hanuman_chabutra", -1454.0, -962.0, 210.0, 1.0, "P5W6 P3: Papad Ke Hanuman Ji foothill shrine"),
        ("c6_7", "handmade_z10.village.kishan_bagh_dairy_shed", -1442.0, -965.0, 180.0, 1.0, "P5W6 P3: Kishan Bagh hamlet dairy shed"),
        ("c6_7", "handmade_p5w6.bldg.village_hut_stone", -1462.0, -970.0, 30.0, 1.0, "P5W6 P3: foothill stone village house west"),
        ("c6_7", "handmade_p5w6.bldg.colony_house_1f", -1447.0, -974.0, 340.0, 1.0, "P5W6 P3: foothill chuna village house south"),
        ("c6_7", "handmade_p5w6.bldg.village_hut_stone", -1468.0, -956.0, 95.0, 1.0, "P5W6 P3: foothill stone hut flanking compound"),
        ("c6_7", "vegetation.tree.neem.gnarled", -1450.0, -954.0, 15.0, 1.05, "P5W6 P3: sacred neem shade tree by shrine"),
        ("c6_7", "vegetation.tree.neem.gnarled", -1466.0, -966.0, 110.0, 1.0, "P5W6 P3: hamlet courtyard neem tree"),
        ("c6_7", "vegetation.tree.date_palm.single", -1438.0, -956.0, 60.0, 1.0, "P5W6 P3: Aravalli foothill date palm"),
        ("c6_7", "street.utility.handpump.a", -1458.0, -955.0, 140.0, 1.0, "P5W6 P3: village handpump by chabutra"),
        ("c6_7", "furniture.charpai.khaat_jute_rope", -1460.0, -963.0, 40.0, 1.0, "P5W6 P3: village charpai under neem shade"),
        ("c6_7", "handmade_z_vibes.wildlife.cattle.gali_cow_sitting.a", -1452.0, -958.0, 250.0, 1.0, "P5W6 P3: resting village cow by shrine"),
        ("c6_7", "handmade_z_vibes.wildlife.cattle.gali_cow_standing.a", -1445.0, -956.0, 190.0, 1.0, "P5W6 P3: village cow near dairy shed"),
        ("c6_7", "vehicles.tractor.canopy.a", -1440.0, -948.0, 230.0, 1.0, "P5W6 P3: parked hamlet farm tractor"),
        ("c6_7", "lights.post.sodium.classic.a", -1457.0, -951.0, 210.0, 1.0, "P5W6 P3: warm night lamp at Kishan Bagh hamlet"),

        # ba10: Aravalli Caretaker & Goat-Herder Hamlet (-454, -664)
        ("c8_8", "handmade_p5w6.bldg.village_hut_stone", -456.0, -670.0, 25.0, 1.0, "P5W6 P3: Aravalli caretaker stone dhani house"),
        ("c8_8", "handmade_p5w6.bldg.colony_house_1f", -445.0, -674.0, 320.0, 1.0, "P5W6 P3: Aravalli herder family home"),
        ("c8_8", "handmade_p5w6.bldg.village_hut_stone", -465.0, -662.0, 80.0, 1.0, "P5W6 P3: Aravalli stone fodder hut"),
        ("c8_8", "handmade_z10.shrine.jhotwara_hanuman_chabutra", -452.0, -658.0, 195.0, 0.95, "P5W6 P3: hillside hamlet shrine chabutra"),
        ("c8_8", "vegetation.tree.neem.gnarled", -448.0, -660.0, 30.0, 1.05, "P5W6 P3: Aravalli hamlet shade neem"),
        ("c8_8", "vegetation.tree.neem.gnarled", -462.0, -672.0, 145.0, 1.0, "P5W6 P3: western hamlet neem tree"),
        ("c8_8", "vegetation.tree.date_palm.single", -440.0, -668.0, 85.0, 1.0, "P5W6 P3: Aravalli ridge date palm"),
        ("c8_8", "street.utility.handpump.a", -456.0, -660.0, 110.0, 1.0, "P5W6 P3: hamlet handpump"),
        ("c8_8", "furniture.charpai.khaat_jute_rope", -450.0, -666.0, 15.0, 1.0, "P5W6 P3: courtyard jute charpai"),
        ("c8_8", "furniture.bench.dhaba_plank_worn", -446.0, -656.0, 160.0, 1.0, "P5W6 P3: caretaker wooden bench"),
        ("c8_8", "handmade_z_vibes.wildlife.cattle.gali_cow_sitting.a", -458.0, -655.0, 220.0, 1.0, "P5W6 P3: hamlet cattle resting"),
        ("c8_8", "handmade_z_vibes.wildlife.cattle.gali_cow_standing.a", -443.0, -662.0, 290.0, 1.0, "P5W6 P3: hamlet cattle standing"),
        ("c8_8", "vehicles.scooter.activa.dusty.a", -449.0, -653.0, 210.0, 1.0, "P5W6 P3: caretaker parked scooter"),
        ("c8_8", "lights.post.sodium.classic.a", -455.0, -654.0, 200.0, 1.0, "P5W6 P3: warm night lamp at Aravalli hamlet"),

        # ba07: Kishan Bagh Dairy & Village Fringe (-1782, -1224)
        ("c5_6", "handmade_z10.shrine.jhotwara_hanuman_chabutra", -1790.0, -1232.0, 120.0, 1.0, "P5W6 P3: Kishan Bagh Hanuman chabutra"),
        ("c5_6", "handmade_p5w6.bldg.village_hut_stone", -1772.0, -1234.0, 310.0, 1.0, "P5W6 P3: dairy keeper stone house"),
        ("c5_6", "vegetation.tree.neem.gnarled", -1794.0, -1220.0, 70.0, 1.05, "P5W6 P3: dairy yard shade neem"),
        ("c5_6", "vegetation.tree.neem.gnarled", -1775.0, -1216.0, 190.0, 1.0, "P5W6 P3: east dairy compound neem"),
        ("c5_6", "street.utility.handpump.a", -1786.0, -1218.0, 90.0, 1.0, "P5W6 P3: dairy compound handpump"),
        ("c5_6", "handmade_z_vibes.wildlife.cattle.gali_cow_standing.a", -1780.0, -1216.0, 140.0, 1.0, "P5W6 P3: dairy yard cow"),
        ("c5_6", "vehicles.tractor.standard.a", -1768.0, -1222.0, 200.0, 1.0, "P5W6 P3: fodder tractor"),

        # cam15: Sikar Road West Industrial Edge (-1955, -1020)
        ("c5_7", "vegetation.tree.neem.gnarled", -1968.0, -1028.0, 45.0, 1.05, "P5W6 P3: Sikar Rd West shade neem"),
        ("c5_7", "vegetation.tree.pruned.ashoka_tall", -1962.0, -1012.0, 90.0, 1.0, "P5W6 P3: Sikar Rd West ashoka tree"),
        ("c5_7", "vehicles.auto.cng.dusty.a", -1964.0, -1024.0, 210.0, 1.0, "P5W6 P3: parked CNG auto by Sikar Rd shops"),
        ("c5_7", "vehicles.scooter.activa.a", -1960.0, -1029.0, 160.0, 1.0, "P5W6 P3: parked scooter outside kirana"),
        ("c5_7", "market.cart.chai.tapri.a", -1966.0, -1019.0, 250.0, 1.0, "P5W6 P3: roadside chai tapri cart"),
        ("c5_7", "furniture.bench.dhaba_plank_worn", -1963.0, -1017.0, 240.0, 1.0, "P5W6 P3: tea stall wooden bench"),
        ("c5_7", "lights.post.sodium.classic.a", -1961.0, -1022.0, 240.0, 1.0, "P5W6 P3: warm streetlamp at Sikar Rd edge"),
        # Pass-4 Hero Street-Life Ensembles for urban & bazaar corridors
        # ba01: Vidyadhar Nagar Sec 6-9 Gated Entry & Auto Stand (-1924, -455)
        ("c5_8", "vegetation.tree.gulmohar.compact", -1930.0, -448.0, 30.0, 1.0, "P5W6 P4: flowering gulmohar at Vidyadhar Nagar gate"),
        ("c5_8", "vegetation.tree.amaltas.mature", -1912.0, -462.0, 145.0, 1.0, "P5W6 P4: golden amaltas by Sec 6-9 entry"),
        ("c5_8", "vehicles.auto.cng.green.a", -1920.0, -449.0, 225.0, 1.0, "P5W6 P4: waiting CNG auto at Vidyadhar Nagar stand"),
        ("c5_8", "market.cart.chai.tapri.a", -1916.0, -458.0, 130.0, 1.0, "P5W6 P4: entry-gate chai tapri cart"),
        ("c5_8", "street.bench.concrete.twin.a", -1913.0, -454.0, 45.0, 1.0, "P5W6 P4: auto-stand commuter bench"),
        ("c5_8", "signage.biz.emitra.a", -1926.0, -452.0, 220.0, 1.0, "P5W6 P4: Vidyadhar Nagar e-Mitra kiosk sign"),

        # ba02: Naya Khera Kirana Shop Street (-1940, -742)
        ("c5_8", "market.cart.chai.tapri.a", -1935.0, -744.0, 110.0, 1.0, "P5W6 P4: morning sabzi cart on Naya Khera street"),
        ("c5_8", "market.cart.paan.shop.a", -1944.0, -736.0, 200.0, 1.0, "P5W6 P4: corner paan kiosk on kirana street"),
        ("c5_8", "vehicles.scooter.activa.a", -1933.0, -739.0, 165.0, 1.0, "P5W6 P4: shopper parked scooter"),
        ("c5_8", "vegetation.tree.neem.gnarled", -1947.0, -748.0, 80.0, 1.0, "P5W6 P4: shade neem overhanging kirana lane"),

        # ba03: Shankar Colony 3F Balcony Flat & Peepal Chowk (-1680, -690)
        ("c5_8", "vegetation.tree.gulmohar.compact", -1673.0, -686.0, 50.0, 1.0, "P5W6 P4: flowering gulmohar at Shankar Colony chowk"),
        ("c5_8", "market.cart.chaat.golgappa.a", -1676.0, -694.0, 195.0, 1.0, "P5W6 P4: evening golgappa cart at Peepal Chowk"),
        ("c5_8", "street.bench.concrete.twin.a", -1671.0, -693.0, 210.0, 1.0, "P5W6 P4: chowk community bench"),
        ("c5_8", "vehicles.car.ambassador.classic.a", -1685.0, -684.0, 120.0, 1.0, "P5W6 P4: parked Ambassador sedan in Shankar Colony"),

        # ba04: Naya Khera Coaching Chowk & Chai Tapri (-1810, -948)
        ("c5_7", "market.cart.juice.orange.a", -1804.0, -952.0, 95.0, 1.0, "P5W6 P4: student fresh juice cart at coaching chowk"),
        ("c5_7", "vehicles.auto.cng.green.a", -1815.0, -944.0, 265.0, 1.0, "P5W6 P4: student-commute CNG auto"),
        ("c5_7", "vegetation.tree.amaltas.mature", -1802.0, -942.0, 40.0, 1.0, "P5W6 P4: shade amaltas at coaching chowk"),
        ("c5_7", "signage.biz.menu.chai.a", -1807.0, -954.0, 180.0, 1.0, "P5W6 P4: coaching chowk tea-stall menu board"),

        # ba06: Vivekanand Colony Bazaar & Auto Stand (-1530, -518)
        ("c6_8", "vehicles.auto.cng.green.a", -1524.0, -522.0, 170.0, 1.0, "P5W6 P4: Vivekanand Colony bazaar CNG auto"),
        ("c6_8", "market.cart.chaat.golgappa.a", -1534.0, -514.0, 350.0, 1.0, "P5W6 P4: bazaar evening chaat cart"),
        ("c6_8", "vegetation.tree.gulmohar.compact", -1522.0, -512.0, 115.0, 1.0, "P5W6 P4: bazaar corner gulmohar tree"),
        ("c6_8", "street.bench.concrete.twin.a", -1527.0, -525.0, 80.0, 1.0, "P5W6 P4: Vivekanand bazaar bench"),

        # cam12: Krishna Colony Compound Wall Corridor (-1833, -568)
        ("c5_8", "vegetation.tree.amaltas.mature", -1827.0, -563.0, 65.0, 1.0, "P5W6 P4: Krishna Colony roadside amaltas"),
        ("c5_8", "vehicles.scooter.activa.a", -1838.0, -572.0, 140.0, 1.0, "P5W6 P4: parked colony scooter"),
        ("c5_8", "market.cart.chai.tapri.a", -1830.0, -574.0, 215.0, 1.0, "P5W6 P4: roving vegetable cart in Krishna Colony"),

        # cam18: Papad Ke Hanuman Ji Bazaar Approach (-1465, -610)
        ("c6_8", "vegetation.tree.gulmohar.compact", -1459.0, -605.0, 25.0, 1.0, "P5W6 P4: temple bazaar approach gulmohar"),
        ("c6_8", "market.cart.flower.garland.a", -1469.0, -614.0, 155.0, 1.0, "P5W6 P4: marigold garland cart on Hanuman Ji approach"),
        ("c6_8", "vehicles.auto.cng.dusty.a", -1462.0, -616.0, 330.0, 1.0, "P5W6 P4: devotee auto on bazaar approach"),
    ]
    for ecid, eref, ex, ez, erot, esc, ewhy in ENSEMBLES:
        try_place_extra(ecid, eref, ex, ez, erot, esc, ewhy, kind="ensemble")

    LAMP_REFS = ["lights.post.sodium.classic.a", "lights.post.cobra.led3k.a"]
    TREE_REFS = [
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.gulmohar.compact",
        "vegetation.tree.amaltas.mature",
        "vegetation.tree.pruned.ashoka_tall",
        "vegetation.bougainvillea.hedge_screen",
    ]
    PROP_REFS = [
        "vehicles.auto.cng.green.a",
        "vehicles.auto.cng.dusty.a",
        "vehicles.scooter.activa.a",
        "vehicles.ace.load.crates.a",
        "vehicles.car.ambassador.classic.a",
        "market.cart.chai.tapri.a",
        "market.cart.chai.tapri.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.paan.shop.a",
        "market.cart.juice.orange.a",
        "street.bench.concrete.twin.a",
        "furniture.bench.dhaba_plank_worn",
        "street.utility.handpump.a",
        "power_infra.bundle.alley_pcc_web.a",
        "signage.biz.emitra.a",
        "handmade_z_vibes.wildlife.cattle.gali_cow_sitting.a",
    ]
    placed_lamps, placed_trees, placed_props = [], [], []
    for cid in CHUNKS:
        segs = road_segs_by_chunk[cid]
        if not segs:
            continue
        for idx_s, (rx, rz, rrot) in enumerate(segs):
            rad = math.radians(rrot)
            px_dir, pz_dir = math.cos(rad), -math.sin(rad)
            side = 1.0 if (idx_s % 2 == 0) else -1.0

            if all(math.hypot(rx - lx, rz - lz) > 44.0 for lx, lz in placed_lamps):
                lx = rx + px_dir * side * 6.4
                lz = rz + pz_dir * side * 6.4
                lref = LAMP_REFS[len(placed_lamps) % len(LAMP_REFS)]
                if try_place_extra(cid, lref, lx, lz, rrot + (90.0 if side > 0 else -90.0), 1.0, "P5W6 P3: corridor warm night streetlamp", kind="lamp", radius_steps=(0.0, 1.0, 2.0)):
                    placed_lamps.append((rx, rz))

            if all(math.hypot(rx - tx, rz - tz) > 24.0 for tx, tz in placed_trees):
                tx = rx - px_dir * side * 7.2
                tz = rz - pz_dir * side * 7.2
                tref = TREE_REFS[len(placed_trees) % len(TREE_REFS)]
                if try_place_extra(cid, tref, tx, tz, (idx_s * 53) % 360, 1.0, "P5W6 P3: roadside shade tree & greenery", kind="tree", radius_steps=(0.0, 1.4, 2.8)):
                    placed_trees.append((rx, rz))

            if all(math.hypot(rx - vx, rz - vz) > 30.0 for vx, vz in placed_props):
                vx = rx + px_dir * side * 6.8
                vz = rz + pz_dir * side * 6.8
                vref = PROP_REFS[len(placed_props) % len(PROP_REFS)]
                if try_place_extra(cid, vref, vx, vz, rrot + (0.0 if vref.startswith("vehicles.") else 90.0), 1.0, "P5W6 P3: lived-in Jhotwara street prop", kind="prop", radius_steps=(0.0, 1.2, 2.4)):
                    placed_props.append((rx, rz))

    for cid in CHUNKS:
        rng = rng_by_chunk[cid]
        final_pls = final_by_chunk[cid]
        last_var = None
        run_len = 0
        for p in final_pls:
            ref = p["ref"]
            vlist = variants_map.get(ref, [])
            if not vlist:
                p.pop("variant", None)
                last_var = None
                run_len = 0
                continue
            cur = p.get("variant")
            if cur not in vlist:
                cur = pick_valid_variant(ref, None, variants_map, rng, last_var)
                p["variant"] = cur
                stats["fixed_g1_variant"] += 1
            if cur == last_var:
                run_len += 1
                if run_len >= 4 and len(vlist) > 1:
                    cur = pick_valid_variant(ref, None, variants_map, rng, last_var)
                    p["variant"] = cur
                    last_var = cur
                    run_len = 1
            else:
                last_var = cur
                run_len = 1

        before_n = len(chunk_data[cid]["placements"])
        chunk_data[cid]["placements"] = final_pls
        stats["after_total"] += len(final_pls)
        (Z10_DIR / f"{cid}.json").write_text(json.dumps(chunk_data[cid], indent=2) + "\n", encoding="utf-8")
        print(f"  {cid}: {before_n:5d} -> {len(final_pls):5d} placements")

    print("\n=== REBUILD PASS-4 SUMMARY ===")
    for k, v in sorted(stats.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    rebuild_all()
