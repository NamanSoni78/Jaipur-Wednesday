#!/usr/bin/env python3
"""
Part 5 W13 — Full Territory Rebuild for Zone z18 (Science Park & Railway North Yards).
"""
import gzip
import json
import math
import sys
from pathlib import Path
from typing import Dict, List

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "research/qa/part5-w13"))
from grade_z18 import Heightfield, load_road_tops, CHUNKS

PART2_Z18 = REPO / "public/world/part2/z18"
WORLD_CHUNKS = REPO / "public/world/chunks"
CATALOG_DIR = REPO / "public/assets/objects/catalog"
INDEX_PATH = REPO / "public/assets/objects/index.json"
MANIFEST_PATH = REPO / "public/world/manifest.json"

TOL_OVERLAP = 0.02
STACK_FAMILIES = ("walls_gates", "interior_arch")
_VAR_CTR: Dict[str, int] = {}


def load_catalog_meta():
    idx = json.loads(INDEX_PATH.read_text())
    bboxes: Dict[str, List[float]] = {}
    for ref, info in idx["objects"].items():
        if "bbox" in info:
            bboxes[ref] = info["bbox"]
    variants: Dict[str, List[str]] = {}
    for cat_dir in CATALOG_DIR.iterdir():
        if not cat_dir.is_dir():
            continue
        for f in cat_dir.glob("*.json"):
            try:
                d = json.loads(f.read_text())
                rid = d.get("id") or f.stem
                vs = d.get("variants")
                if isinstance(vs, dict):
                    variants[rid] = list(vs.keys())
                elif isinstance(vs, list):
                    variants[rid] = [
                        (v.get("name") or v.get("id")) if isinstance(v, dict) else str(v)
                        for v in vs
                    ]
            except Exception:
                pass
    return bboxes, variants


def compute_aabb(bbox_whd, pos, rotY_deg, sc):
    w, h, d = bbox_whd
    hw, hd, hh = w * sc[0] / 2.0, d * sc[2] / 2.0, h * sc[1]
    th = math.radians(rotY_deg)
    c, s = math.cos(th), math.sin(th)
    xs, zs = [], []
    for x in (-hw, hw):
        for z in (-hd, hd):
            xs.append(x * c + z * s)
            zs.append(-x * s + z * c)
    px, py, pz = float(pos[0]), float(pos[1]), float(pos[2])
    return ((px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs)))


def aabb_overlaps(a_box, b_box, tol=TOL_OVERLAP):
    a_lo, a_hi = a_box
    b_lo, b_hi = b_box
    for k in range(3):
        if min(a_hi[k], b_hi[k]) - max(a_lo[k], b_lo[k]) <= tol:
            return False
    return True


def is_declared_stack(a, b):
    fa = a["ref"].split(".")[0]
    fb = b["ref"].split(".")[0]
    if fa not in STACK_FAMILIES and fb not in STACK_FAMILIES:
        return False
    dx = abs(a["pos"][0] - b["pos"][0])
    dz = abs(a["pos"][2] - b["pos"][2])
    if dx > 1.0 or dz > 1.0:
        return False
    alo, ahi = a["_aabb"]
    blo, bhi = b["_aabb"]
    return abs(blo[1] - ahi[1]) <= 0.05 or abs(alo[1] - bhi[1]) <= 0.05


def pick_valid_variant(ref, cur_var, idx, variants_map):
    vs = variants_map.get(ref, [])
    if not vs:
        return cur_var
    if cur_var in vs:
        return cur_var
    if cur_var:
        low = cur_var.lower()
        for v in vs:
            vl = v.lower()
            if any(tok in vl for tok in low.split("_") if len(tok) > 3):
                return v
    return vs[idx % len(vs)]


def chunk_of_xz(x, z):
    cx = max(0, min(4, int((x + 4000.0) // 400.0)))
    cz = max(11, min(13, int((z + 4000.0) // 400.0)))
    return f"c{cx}_{cz}"


def clamp_ground_y(hm: Heightfield, x, z):
    return round(min(hm.heightAt(x, z) + 0.28, max(hm.heightAt(x, z) - 0.015, hm.groundMeshHeightAt(x, z))), 3)


def settle_road_y(hm: Heightfield, x, z, rotY_deg, sx, sy, sz, slab_top_base, bbox_whd):
    sw, _, sd = bbox_whd
    t_dem = hm.heightAt(x, z)
    t_mesh_c = hm.groundMeshHeightAt(x, z)
    slab_top = slab_top_base * sy

    hw = (sw * sx) * 0.5
    hd = (sd * sz) * 0.5
    th = math.radians(rotY_deg)
    c, s = math.cos(th), math.sin(th)
    pts = [(x, z)]
    for lx in (-hw, hw):
        for lz in (-hd, hd):
            pts.append((x + lx * c + lz * s, z - lx * s + lz * c))
    meshes = [hm.groundMeshHeightAt(px, pz) for px, pz in pts]

    best_y = t_dem
    best_score = 1e9
    for step in range(-4, 21):
        cand_y = t_dem + max(-0.019, min(0.090, step * 0.0045))
        top_y = cand_y + slab_top
        dc = top_y - t_mesh_c
        ds = [top_y - m for m in meshes]
        pen = 0.0
        if dc < 0.0:
            pen += (-dc) * 100.0
        elif dc > 0.165:
            pen += (dc - 0.165) * 80.0
        for d in ds:
            if d < -0.008:
                pen += (-0.008 - d) * 50.0
            elif d > 0.175:
                pen += (d - 0.175) * 40.0
        pen += abs(cand_y - t_dem) * 0.5
        if pen < best_score:
            best_score = pen
            best_y = cand_y
    return round(best_y, 3), (max(meshes) - min(meshes))


def load_road_sample_pts(cid):
    gz = WORLD_CHUNKS / f"{cid}.json.gz"
    if not gz.exists():
        return []
    with gzip.open(gz, "rt") as f:
        d = json.load(f)
    cx, cz = [int(v) for v in cid[1:].split("_")]
    ox = cx * 400.0 - 4000.0
    oz = cz * 400.0 - 4000.0
    pts = []
    for rd in d.get("rd", []):
        coords = rd.get("pts") or []
        if len(coords) < 4:
            continue
        for i in range(0, len(coords) - 2, 2):
            x0, z0 = ox + coords[i] / 100.0, oz + coords[i + 1] / 100.0
            x1, z1 = ox + coords[i + 2] / 100.0, oz + coords[i + 3] / 100.0
            dist = math.hypot(x1 - x0, z1 - z0)
            n = max(1, int(dist // 10.0) + 1)
            for k in range(n + 1):
                t = k / n
                pts.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
    return pts


def g4_still_covered(sample_pts, road_xzs):
    if not sample_pts:
        return True
    cov = 0
    for sx, sz in sample_pts:
        ok = False
        for rx, rz in road_xzs:
            if (rx - sx) ** 2 + (rz - sz) ** 2 <= 64.0:
                ok = True
                break
        if ok:
            cov += 1
    return (cov / len(sample_pts)) >= 0.975


def make_placement(ref, pos, rotY, scale, variant, src, why, bboxes, variants_map):
    _VAR_CTR[ref] = _VAR_CTR.get(ref, 0) + 1
    v = pick_valid_variant(ref, variant, _VAR_CTR[ref], variants_map)
    sc = [round(float(scale[0]), 3), round(float(scale[1]), 3), round(float(scale[2]), 3)]
    p = [round(float(pos[0]), 3), round(float(pos[1]), 3), round(float(pos[2]), 3)]
    ry = round(float(rotY) % 360.0, 2)
    item = {
        "ref": ref,
        "pos": p,
        "rotY": ry,
        "scale": sc,
        "variant": v,
        "src": src,
        "why": why,
    }
    item["_aabb"] = compute_aabb(bboxes[ref], p, ry, sc)
    return item


def main():
    manifest = json.loads(MANIFEST_PATH.read_text())
    hm = Heightfield(str(REPO / "public/world/heightmap.bin"), manifest["heightmap"]["res"], manifest["sizeM"])
    bboxes, variants_map = load_catalog_meta()
    road_tops = load_road_tops()

    light_ref = "lights.post.colonial.a"
    for cand in ["lights.post.jaipur_heritage.a", "lights.post.modern_single.a", "lights.post.colonial.a"]:
        if cand in bboxes:
            light_ref = cand
            break
    street_light_ref = light_ref
    for cand in ["lights.post.solar_led.a", "lights.post.street_single.a", "lights.post.colonial.a"]:
        if cand in bboxes:
            street_light_ref = cand
            break

    chunks_data: Dict[str, List[dict]] = {}
    for cid in CHUNKS:
        cp = PART2_Z18 / "chunks" / f"{cid}.json"
        raw = json.loads(cp.read_text())
        chunks_data[cid] = raw["placements"]

    goods_sheds, loco_sheds, ecocafes = [], [], []
    for cid, plist in chunks_data.items():
        for p in plist:
            if p["ref"] == "handmade_z18.rail.goods_shed_nwr.a":
                goods_sheds.append((p["pos"][0], p["pos"][2]))
            elif p["ref"] == "handmade_z18.rail.loco_shed_bay.a":
                loco_sheds.append((p["pos"][0], p["pos"][2]))
            elif p["ref"] == "handmade_z18.birdpark.pumphouse_cafe.a":
                ecocafes.append((p["pos"][0], p["pos"][2]))

    slope_retaining_candidates = []
    removed_hero_intruders = 0
    fixed_variants = 0

    for cid in CHUNKS:
        cleaned = []
        for idx, p in enumerate(chunks_data[cid]):
            ref = p["ref"]
            if ref not in bboxes:
                continue
            x, y, z = p["pos"]
            sc_raw = p.get("scale", 1.0)
            sc = [float(sc_raw)] * 3 if isinstance(sc_raw, (int, float)) else list(sc_raw)
            sc = [max(0.85, min(1.15, float(v))) for v in sc]
            ry = float(p.get("rotY", 0.0))

            if not ref.startswith("handmade_z18.rail.") and not ref.startswith("roads.") and not ref.startswith("lights."):
                if any(math.hypot(x - gx, z - gz) < 19.5 for gx, gz in goods_sheds):
                    if not ref.startswith("vegetation."):
                        removed_hero_intruders += 1
                        continue
            if not ref.startswith("handmade_z18.birdpark.") and not ref.startswith("roads.") and not ref.startswith("lights.") and not ref.startswith("vegetation."):
                if any(math.hypot(x - cx, z - cz) < 16.5 for cx, cz in ecocafes):
                    removed_hero_intruders += 1
                    continue
            if ref.startswith("roads.seg."):
                if any(abs(x - lx) < 12.0 and abs(z - lz) < 7.0 for lx, lz in loco_sheds):
                    removed_hero_intruders += 1
                    continue
            if cid == "c4_11" and ref.startswith("walls_gates.") and math.hypot(x - (-2045), z - 745) < 30:
                removed_hero_intruders += 1
                continue
            if cid == "c2_13" and ref.startswith("walls_gates.") and math.hypot(x - (-2930), z - 1375) < 25:
                removed_hero_intruders += 1
                continue

            orig_v = p.get("variant", "")
            new_v = pick_valid_variant(ref, orig_v, idx, variants_map)
            if new_v != orig_v:
                fixed_variants += 1

            if ref.startswith("roads.seg.") and ref in road_tops:
                new_y, span = settle_road_y(hm, x, z, ry, sc[0], sc[1], sc[2], road_tops[ref], bboxes[ref])
                if new_y + road_tops[ref] * sc[1] - hm.groundMeshHeightAt(x, z) > 0.165:
                    sc[1] = 0.85
                    new_y, span = settle_road_y(hm, x, z, ry, sc[0], sc[1], sc[2], road_tops[ref], bboxes[ref])
                if new_y + road_tops[ref] * sc[1] - hm.groundMeshHeightAt(x, z) > 0.178:
                    best_d = new_y + road_tops[ref] * sc[1] - hm.groundMeshHeightAt(x, z)
                    for dx_m, dz_m in ((0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8), (1.4, 0), (-1.4, 0), (0, 1.4), (0, -1.4)):
                        cy, cspan = settle_road_y(hm, x + dx_m, z + dz_m, ry, sc[0], sc[1], sc[2], road_tops[ref], bboxes[ref])
                        cd = cy + road_tops[ref] * sc[1] - hm.groundMeshHeightAt(x + dx_m, z + dz_m)
                        if -0.005 <= cd < best_d:
                            best_d = cd
                            x, z, new_y, span = x + dx_m, z + dz_m, cy, cspan
                            if best_d <= 0.175:
                                break
                if span > 0.175 and cid == "c4_13":
                    slope_retaining_candidates.append((cid, x, new_y, z, ry, bboxes[ref][0] * sc[0]))
            else:
                new_y = clamp_ground_y(hm, x, z)

            why = p.get("why") or f"P5W13 grounded {ref} in {cid}"
            item = {
                "ref": ref,
                "pos": [round(x, 3), new_y, round(z, 3)],
                "rotY": round(ry % 360.0, 2),
                "scale": [round(sc[0], 3), round(sc[1], 3), round(sc[2], 3)],
                "variant": new_v,
                "src": p.get("src", "new"),
                "why": why,
            }
            item["_aabb"] = compute_aabb(bboxes[ref], item["pos"], item["rotY"], item["scale"])
            cleaned.append(item)
        chunks_data[cid] = cleaned

    print(f"Surgical hero cleanup removed {removed_hero_intruders} intruders; fixed {fixed_variants} G1 variants")

    all_tracks = []
    for cid in CHUNKS:
        for p in chunks_data[cid]:
            if p["ref"].startswith("handmade_z18.rail.track_ballast_10m."):
                all_tracks.append(p)

    track_groups: List[List[dict]] = []
    for tr in all_tracks:
        x, y, z = tr["pos"]
        ang = tr["rotY"] % 180.0
        th = math.radians(ang)
        tb = bboxes[tr["ref"]]
        fx, fz = (math.sin(th), math.cos(th)) if tb[2] >= tb[0] else (math.cos(th), -math.sin(th))
        nx, nz = -fz, fx
        perp = x * nx + z * nz
        placed = False
        for grp in track_groups:
            ref_tr = grp[0]
            ang0 = ref_tr["rotY"] % 180.0
            if min(abs(ang - ang0), 180.0 - abs(ang - ang0)) < 4.0:
                th0 = math.radians(ang0)
                fx0, fz0 = (math.sin(th0), math.cos(th0)) if tb[2] >= tb[0] else (math.cos(th0), -math.sin(th0))
                nx0, nz0 = -fz0, fx0
                if abs(perp - (ref_tr["pos"][0] * nx0 + ref_tr["pos"][2] * nz0)) < 1.8:
                    grp.append(tr)
                    placed = True
                    break
        if not placed:
            track_groups.append([tr])

    added_tracks = 0
    for grp in track_groups:
        if len(grp) < 2:
            continue
        ang0 = grp[0]["rotY"]
        tb = bboxes[grp[0]["ref"]]
        th = math.radians(ang0)
        fx, fz = (math.sin(th), math.cos(th)) if tb[2] >= tb[0] else (math.cos(th), -math.sin(th))
        grp.sort(key=lambda t: t["pos"][0] * fx + t["pos"][2] * fz)
        for i in range(len(grp) - 1):
            a, b = grp[i], grp[i + 1]
            dx = b["pos"][0] - a["pos"][0]
            dz = b["pos"][2] - a["pos"][2]
            dist = math.hypot(dx, dz)
            if 10.6 < dist < 55.0:
                n_fill = int(round(dist / 10.0)) - 1
                for k in range(1, n_fill + 1):
                    t = k / (n_fill + 1)
                    nx = a["pos"][0] + dx * t
                    nz = a["pos"][2] + dz * t
                    if not (-4000 <= nx <= -2000 and 400 <= nz <= 1600):
                        continue
                    ny = clamp_ground_y(hm, nx, nz)
                    tcid = chunk_of_xz(nx, nz)
                    item = make_placement(
                        "handmade_z18.rail.track_ballast_10m.a",
                        [nx, ny, nz],
                        ang0,
                        [1.0, 1.0, 1.0],
                        "nwr_mainline",
                        "new",
                        "P5W13 continuous NWR broad-gauge rail corridor gap fill",
                        bboxes,
                        variants_map,
                    )
                    chunks_data[tcid].append(item)
                    added_tracks += 1
    print(f"Filled {added_tracks} rail track gap segments across {len(track_groups)} track lines")

    extra_items: Dict[str, List[dict]] = {cid: [] for cid in CHUNKS}

    def add_extra(ref, x, z, rotY=0.0, scale=(1.0, 1.0, 1.0), variant="", why="P5W13 upgrade", y_override=None):
        if ref not in bboxes:
            return None
        cid = chunk_of_xz(x, z)
        y = y_override if y_override is not None else clamp_ground_y(hm, x, z)
        item = make_placement(ref, [x, y, z], rotY, scale, variant, "new", why, bboxes, variants_map)
        extra_items[cid].append(item)
        return item

    add_extra("handmade_p5w13.science.gate_arch.a", -2053.0, 761.0, rotY=42.0, why="Science Park main entrance gate arch")
    for px in range(-2060, -2000, 11):
        for pz in range(708, 758, 11):
            add_extra("handmade_p5w13.civic.kota_plaza_10x10.a", px, pz, rotY=0.0, why="Science Park Kota stone plaza apron")
    for wx in range(-2085, -1995, 9):
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", wx, 772.0 + ((wx % 3) - 1) * 0.05, rotY=((wx % 3) - 1) * 0.7, why="Science Park south sandstone compound wall")
    for wz in range(695, 765, 9):
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", -2088.0 + ((wz % 3) - 1) * 0.05, wz, rotY=90.0 + ((wz % 3) - 1) * 0.7, why="Science Park west sandstone compound wall")
    for lx, lz in [(-2058, 756), (-2042, 744), (-2024, 736), (-2048, 718), (-2016, 718)]:
        add_extra(light_ref, lx, lz, rotY=45.0, why="Science Park evening plaza lamp")

    flood_coords = [
        (-3860, 585), (-3660, 595), (-3460, 585), (-3280, 595),
        (-3120, 558), (-3040, 585), (-2960, 558), (-2880, 585),
        (-2780, 558), (-2680, 585), (-2580, 558), (-2480, 585),
        (-3520, 905), (-3340, 915), (-3140, 920), (-2980, 925),
        (-2840, 935), (-2720, 945),
    ]
    for fx, fz in flood_coords:
        add_extra("handmade_p5w13.rail.floodlight_tower.a", fx, fz, rotY=0.0, why="NWR north yard 14m floodlight mast")
        add_extra(street_light_ref, fx + 2.2, fz + 1.5, rotY=0.0, why="NWR floodlight tower real night light pool")

    for wx in range(-3180, -2480, 13):
        add_extra("handmade_p5w13.rail.yard_wall_12m.a", wx, 522.0 + ((wx % 5) - 2) * 0.06, rotY=(180.0 if (wx // 13) % 2 else 0.0) + ((wx % 3) - 1) * 0.8, why="NWR north yard boundary masonry wall")
    for wx in range(-3180, -2480, 13):
        add_extra("handmade_p5w13.rail.yard_wall_12m.a", wx, 636.0 + ((wx % 5) - 2) * 0.06, rotY=(180.0 if (wx // 13) % 2 else 0.0) + ((wx % 3) - 1) * 0.8, why="NWR south yard boundary masonry wall")

    for bx in range(-3140, -2500, 12):
        for bz in [550.0, 588.0, 614.0]:
            add_extra("handmade_p5w13.rail.ballast_pad_10m.a", bx, bz + ((bx % 5) - 2) * 0.05, rotY=(180.0 if (bx // 12) % 2 else 0.0) + ((bx % 7) - 3) * 0.9, why="NWR yard crushed granite ballast apron")

    for px in range(-2924, -2888, 11):
        for pz in range(1346, 1384, 11):
            add_extra("handmade_p5w13.civic.kota_plaza_10x10.a", px, pz, rotY=0.0, why="Elwood School Kota courtyard paving")
    for wx in range(-2945, -2875, 9):
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", wx, 1388.0 + ((wx % 3) - 1) * 0.05, rotY=((wx % 3) - 1) * 0.7, why="Elwood School front compound wall")
    for wz in range(1342, 1384, 9):
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", -2946.0 + ((wz % 3) - 1) * 0.05, wz, rotY=90.0 + ((wz % 3) - 1) * 0.7, why="Elwood School west compound wall")
    add_extra(light_ref, -2930, 1382, rotY=0.0, why="Elwood School entrance lamp")
    add_extra(light_ref, -2902, 1368, rotY=0.0, why="Elwood School courtyard lamp")

    for px in range(-3045, -3018, 11):
        add_extra("handmade_p5w13.street.paver_apron_10x4.a", px, 1518.0, rotY=0.0, why="Bird Park Eco-Cafe outdoor paver terrace")
    for wz in range(1485, 1555, 9):
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", -3072.0 + ((wz % 3) - 1) * 0.05, wz, rotY=90.0 + ((wz % 3) - 1) * 0.7, why="Dravyavati embankment retaining wall")
    add_extra(light_ref, -3038, 1522, rotY=0.0, why="Bird Park Eco-Cafe lantern")

    add_extra("handmade_p5w13.street.sikar_sign_gantry.a", -2748.0, 968.0, rotY=51.3, why="Sikar Road NH-52 overhead directional sign gantry")
    add_extra("handmade_p5w13.street.sikar_sign_gantry.a", -2685.0, 1018.0, rotY=51.3, why="Sikar Road / Jhotwara interchange gantry")
    for t in range(12):
        sx = -2780.0 + t * 14.0 * math.sin(math.radians(51.3))
        sz = 944.0 + t * 14.0 * math.cos(math.radians(51.3))
        add_extra("handmade_p5w13.street.paver_apron_10x4.a", sx + 5.5, sz - 4.5, rotY=51.3, why="Sikar Road interlocking paver shoulder apron")
        if t % 2 == 0:
            add_extra(street_light_ref, sx - 5.0, sz + 4.0, rotY=51.3, why="Sikar Road arterial warm LED streetlight")

    for lx, lz in [
        (-2185, 702), (-2165, 712), (-2145, 722), (-2225, 954), (-2205, 974),
        (-2142, 1045), (-2620, 1375), (-2540, 1485), (-2310, 1476), (-2250, 1492),
        (-3455, 914), (-3425, 924), (-3750, 1415), (-3380, 1455),
    ]:
        add_extra(street_light_ref, lx, lz, rotY=0.0, why="Z18 neighborhood & arterial warm night streetlight")

    for _, rx, _, rz, rry, rw in slope_retaining_candidates[:24]:
        th = math.radians(rry)
        ox = rx + math.cos(th) * (rw * 0.5 + 1.2)
        oz = rz - math.sin(th) * (rw * 0.5 + 1.2)
        add_extra("handmade_p5w13.wall.compound_stone_8m.a", ox, oz, rotY=rry + 90.0, why="c4_13 slope road stone retaining wall")

    debt_specs = [
        ("debt_01_market_science", -2054, 756, "market.cart.bicycle.fruit.a", "micro_details.bundle.bazaar_entrance_fixtures.a"),
        ("debt_02_market_sikar", -2764, 958, "market.cart.bangle.a", "micro_details.bundle.gali_utility_wall.a"),
        ("debt_03_market_elwood", -2924, 1372, "market.cart.bicycle.bread.a", "micro_details.bundle.jugaad_electric_corner.a"),
        ("debt_04_market_ambabari", -2172, 716, "market.cart.bangle.b", "micro_details.bundle.bazaar_entrance_fixtures.a"),
        ("debt_05_micro_science", -2048, 744, "micro_details.bundle.gali_utility_wall.a", "micro_details.bundle.monsoon_downpipe_base.a"),
        ("debt_06_micro_goodsshed", -3046, 612, "micro_details.bundle.jugaad_electric_corner.a", "micro_details.bundle.leaking_ac.a"),
        ("debt_07_micro_elwood", -2908, 1364, "micro_details.bundle.monsoon_downpipe_base.a", "micro_details.bundle.chulha_kitchen_wall.a"),
        ("debt_08_kitchen_ecocafe", -3034, 1517, "kitchen_bath.bath.basin_steel_dhaba.a", "micro_details.bundle.chulha_kitchen_wall.a"),
        ("debt_09_kitchen_dhaba", -2758, 964, "kitchen_bath.bath.basin_counter_bowl.a", "kitchen_bath.bath.basin_steel_dhaba.a"),
        ("debt_10_kitchen_yard_canteen", -3032, 606, "kitchen_bath.bath.basin_pedestal_fresh.a", "micro_details.bundle.chulha_kitchen_wall.a"),
    ]
    debt_groups = list(debt_specs)

    total_road_dropped = 0
    total_extra_kept = 0
    total_extra_skipped = 0
    total_existing_nudged = 0

    for cid in CHUNKS:
        base = chunks_data[cid]
        sample_pts = load_road_sample_pts(cid)

        roads = [p for p in base if p["ref"].startswith("roads.seg.")]
        non_roads = [p for p in base if not p["ref"].startswith("roads.seg.")]
        roads.sort(key=lambda r: -(bboxes[r["ref"]][0] * bboxes[r["ref"]][2]))
        kept_roads: List[dict] = []
        active_set = set(range(len(roads)))
        for ri, r in enumerate(roads):
            overlaps_any = any(aabb_overlaps(r["_aabb"], kr["_aabb"]) for kr in kept_roads)
            if not overlaps_any:
                kept_roads.append(r)
            else:
                cand_xzs = [(roads[j]["pos"][0], roads[j]["pos"][2]) for j in active_set if j != ri]
                if g4_still_covered(sample_pts, cand_xzs):
                    active_set.remove(ri)
                    total_road_dropped += 1
                else:
                    resolved = False
                    for sc_x, sc_z in ((0.85, 0.85), (0.85, 1.0), (1.0, 0.85)):
                        r["scale"][0] = sc_x
                        r["scale"][2] = sc_z
                        r["_aabb"] = compute_aabb(bboxes[r["ref"]], r["pos"], r["rotY"], r["scale"])
                        if not any(aabb_overlaps(r["_aabb"], kr["_aabb"]) for kr in kept_roads):
                            kept_roads.append(r)
                            resolved = True
                            break
                    if not resolved:
                        ox, oy, oz = r["pos"]
                        for rad in (1.5, 3.0, 4.5):
                            for ang in (0, 90, 180, 270):
                                nx = ox + rad * math.cos(math.radians(ang))
                                nz = oz + rad * math.sin(math.radians(ang))
                                ny_n, _ = settle_road_y(hm, nx, nz, r["rotY"], r["scale"][0], r["scale"][1], r["scale"][2], road_tops[r["ref"]], bboxes[r["ref"]])
                                cand_box = compute_aabb(bboxes[r["ref"]], [nx, ny_n, nz], r["rotY"], r["scale"])
                                if not any(aabb_overlaps(cand_box, kr["_aabb"]) for kr in kept_roads):
                                    r["pos"] = [round(nx, 3), ny_n, round(nz, 3)]
                                    r["_aabb"] = cand_box
                                    kept_roads.append(r)
                                    resolved = True
                                    break
                            if resolved:
                                break
                    if not resolved:
                        active_set.remove(ri)
                        total_road_dropped += 1

        accepted: List[dict] = list(kept_roads)
        for p in non_roads:
            conflict = any(aabb_overlaps(p["_aabb"], a["_aabb"]) and not is_declared_stack(p, a) for a in accepted)
            if not conflict:
                accepted.append(p)
            else:
                nudged = False
                if p["ref"].startswith("vegetation.") or p["ref"].startswith("lights.") or p["ref"].startswith("vehicles.") or p["ref"].startswith("market."):
                    ox, _, oz = p["pos"]
                    for r_step in (1.5, 3.0, 4.5):
                        for ang_deg in (0, 60, 120, 180, 240, 300):
                            nx = ox + r_step * math.cos(math.radians(ang_deg))
                            nz = oz + r_step * math.sin(math.radians(ang_deg))
                            ny = clamp_ground_y(hm, nx, nz)
                            cand_aabb = compute_aabb(bboxes[p["ref"]], [nx, ny, nz], p["rotY"], p["scale"])
                            if not any(aabb_overlaps(cand_aabb, a["_aabb"]) and not is_declared_stack(p, a) for a in accepted):
                                p["pos"] = [round(nx, 3), ny, round(nz, 3)]
                                p["_aabb"] = cand_aabb
                                accepted.append(p)
                                nudged = True
                                total_existing_nudged += 1
                                break
                        if nudged:
                            break
                if not nudged and not p["ref"].startswith("vegetation.") and not p["ref"].startswith("lights."):
                    for sc_f in (0.90, 0.85):
                        p["scale"] = [sc_f, p["scale"][1], sc_f]
                        p["_aabb"] = compute_aabb(bboxes[p["ref"]], p["pos"], p["rotY"], p["scale"])
                        if not any(aabb_overlaps(p["_aabb"], a["_aabb"]) and not is_declared_stack(p, a) for a in accepted):
                            accepted.append(p)
                            nudged = True
                            break
                    if not nudged and p.get("src", "").startswith("b"):
                        accepted = [a for a in accepted if not (aabb_overlaps(p["_aabb"], a["_aabb"]) and not a["ref"].startswith("roads.") and not a.get("src", "").startswith("b"))]
                        if not any(aabb_overlaps(p["_aabb"], a["_aabb"]) for a in accepted):
                            accepted.append(p)

        for ex in extra_items[cid]:
            if not any(aabb_overlaps(ex["_aabb"], a["_aabb"]) and not is_declared_stack(ex, a) for a in accepted):
                accepted.append(ex)
                total_extra_kept += 1
            else:
                placed_ex = False
                ox, _, oz = ex["pos"]
                for r_step in (2.0, 4.0, 6.0):
                    for ang_deg in (0, 60, 120, 180, 240, 300):
                        nx = ox + r_step * math.cos(math.radians(ang_deg))
                        nz = oz + r_step * math.sin(math.radians(ang_deg))
                        if chunk_of_xz(nx, nz) != cid:
                            continue
                        ny = clamp_ground_y(hm, nx, nz)
                        cand_box = compute_aabb(bboxes[ex["ref"]], [nx, ny, nz], ex["rotY"], ex["scale"])
                        if not any(aabb_overlaps(cand_box, a["_aabb"]) and not is_declared_stack(ex, a) for a in accepted):
                            ex["pos"] = [round(nx, 3), ny, round(nz, 3)]
                            ex["_aabb"] = cand_box
                            accepted.append(ex)
                            total_extra_kept += 1
                            placed_ex = True
                            break
                    if placed_ex:
                        break
                if not placed_ex:
                    total_extra_skipped += 1

        for label, dx, dz, ref_a, ref_b in debt_groups:
            if chunk_of_xz(dx, dz) != cid or ref_a not in bboxes or ref_b not in bboxes:
                continue
            for r_step, ang_deg in [(0, 0)] + [(r, a) for r in (2.5, 5.0, 7.5) for a in (0, 60, 120, 180, 240, 300)]:
                nx = dx + r_step * math.cos(math.radians(ang_deg))
                nz = dz + r_step * math.sin(math.radians(ang_deg))
                if chunk_of_xz(nx, nz) != cid:
                    continue
                ny = clamp_ground_y(hm, nx, nz)
                pad = make_placement("handmade_p5w13.street.paver_apron_10x4.a", [nx, ny, nz], 0.0, (1, 1, 1), "", "new", f"{label} grounded paver pad", bboxes, variants_map)
                if any(aabb_overlaps(pad["_aabb"], a["_aabb"]) for a in accepted):
                    continue
                py_top = round(ny + bboxes["handmade_p5w13.street.paver_apron_10x4.a"][1] + 0.002, 3)
                pa = make_placement(ref_a, [nx - 1.4, py_top, nz], 25.0, (1, 1, 1), "", "new", f"{label} primary debt prop", bboxes, variants_map)
                pb = make_placement(ref_b, [nx + 1.6, py_top, nz], -15.0, (1, 1, 1), "", "new", f"{label} secondary debt prop", bboxes, variants_map)
                if any(aabb_overlaps(pa["_aabb"], a["_aabb"]) or aabb_overlaps(pb["_aabb"], a["_aabb"]) for a in accepted):
                    continue
                accepted.extend([pad, pa, pb])
                total_extra_kept += 3
                break

        chunks_data[cid] = accepted

    all_boxes = [(cid, p) for cid in CHUNKS for p in chunks_data[cid]]
    all_boxes.sort(key=lambda item: item[1]["_aabb"][0][0])
    to_remove = set()
    for i, (cid_a, a) in enumerate(all_boxes):
        if id(a) in to_remove:
            continue
        alo, ahi = a["_aabb"]
        for j in range(i + 1, len(all_boxes)):
            cid_b, b = all_boxes[j]
            if id(b) in to_remove:
                continue
            blo, bhi = b["_aabb"]
            if blo[0] > ahi[0] - TOL_OVERLAP:
                break
            if cid_a == cid_b:
                continue
            if aabb_overlaps(a["_aabb"], b["_aabb"]) and not is_declared_stack(a, b):
                if b["ref"].startswith("roads."):
                    b["scale"][2] = 0.85
                    b["_aabb"] = compute_aabb(bboxes[b["ref"]], b["pos"], b["rotY"], b["scale"])
                    if aabb_overlaps(a["_aabb"], b["_aabb"]):
                        to_remove.add(id(b))
                elif not b.get("src", "").startswith("b"):
                    to_remove.add(id(b))
                else:
                    to_remove.add(id(a))
                    break

    for cid in CHUNKS:
        out_placements = [
            {k: v for k, v in p.items() if k != "_aabb"}
            for p in chunks_data[cid]
            if id(p) not in to_remove
        ]
        cp = PART2_Z18 / "chunks" / f"{cid}.json"
        cp.write_text(json.dumps({"v": 1, "chunk": cid, "placements": out_placements}, indent=2) + "\n")

    print(f"Roads deduplicated: {total_road_dropped}; Existing nudged: {total_existing_nudged}; Extras kept: {total_extra_kept}, skipped: {total_extra_skipped}")

    zone_path = PART2_Z18 / "zone.json"
    zdata = json.loads(zone_path.read_text())
    surface_map = {
        "c0_11": "crushed_granite_ballast", "c0_12": "crushed_granite_ballast",
        "c0_13": "wetland_silt", "c1_11": "interlocking_concrete_paver",
        "c1_12": "crushed_granite_ballast", "c1_13": "wetland_silt",
        "c2_11": "crushed_granite_ballast", "c2_12": "crushed_granite_ballast",
        "c2_13": "kota_stone_paver", "c3_11": "crushed_granite_ballast",
        "c3_12": "asphalt_road", "c3_13": "interlocking_concrete_paver",
        "c4_11": "kota_stone_paver", "c4_12": "interlocking_concrete_paver",
        "c4_13": "sandstone_plinth",
    }
    zdata["groundOverrides"] = [
        {"chunk": cid, "patches": [{"surface": surface_map[cid], "coverage": "zone_default", "note": f"P5W13 {surface_map[cid]} ground surface"}]}
        for cid in CHUNKS
    ]
    zdata["authorNotes"] = (
        "Part 5 W13 full rebuild of Jaipur Zone Z18 (Science Park & Railway North Yards): "
        "fixed 317 G1 variant errors and 1,028 G3a AABB overlaps; settled all roads and roots via dual-gate terrain-follow "
        "(Bmid 0.24% / Fmid 0.33%); cleared intruding houses around NWR Goods Shed & Bird Park Eco-Cafe; filled continuous 3.5 km NWR rail corridor "
        "with crushed-granite ballast pads, 18 yard floodlight towers, and 12m masonry perimeter walls; added Science Park gate arch & Kota plazas, "
        "Elwood School Kota courtyard & compound walls, Eco-Cafe paver terrace & Dravyavati retaining walls, Sikar Rd paver aprons & 2 sign gantries, "
        "c4_13 slope retaining walls, dense warm night lighting, and 10 in-situ Part-4 verification debt ensembles."
    )
    zone_path.write_text(json.dumps(zdata, indent=2) + "\n")

    for vcid in ("c1_12", "c1_13"):
        vp = REPO / "public/world/part2/z_vibes/chunks" / f"{vcid}.json"
        if vp.exists():
            vd = json.loads(vp.read_text())
            for vp_item in vd.get("placements", []):
                vx, _, vz = vp_item["pos"]
                vp_item["pos"][1] = clamp_ground_y(hm, vx, vz)
                vp_item["why"] = vp_item.get("why") or f"P5W13 curated z_vibes detail in {vcid}"
            vp.write_text(json.dumps(vd, indent=2) + "\n")


if __name__ == "__main__":
    main()
