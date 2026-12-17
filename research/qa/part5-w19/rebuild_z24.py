#!/usr/bin/env python3
"""
P5W19 v5 GTA-6 Systemic Rebuild of z24 (Malviya Nagar North & Gopalpura, 12 chunks).
Upgrades over v4:
- Replaces ALL broken stock veg.* trees with 4 custom sculpted Jaipur avenue trees
  (neem_avenue, ashoka_column, bougainvillea_tree, royal_palm) using foliage_neem_rich.
- Seamless continuous 8m architectural flagstone sidewalks stepped at exact 8.12m
  along arterial & collector polylines (eliminating v4's disconnected sidewalk rugs).
- Properly seated kerbside/setback parked vehicles at gy+0.02 (never perched on sidewalks,
  buses restricted strictly to arterials, tight +/-2 deg parallel alignment).
- Dedicated Pass 3.5 Malviya Nagar Sector Park & Open-Pocket Green Groves infilling
  sparse terrain pockets (including k02, k06, k10 corridors) with sculpted trees,
  Kota stone pads, and sandstone bougainvillea planters.
- Anchored WTP Twin Wing podium + soft Makrana Behlol Masjid + 18 refined PBR textures.
"""
import gzip
import json
import math
import random
import sys
from pathlib import Path

REPO = Path("/tmp/Jaipur-Wednesday")
sys.path.insert(0, str(REPO / "tools/part2"))
from qa_zones import Heightfield, placement_aabb, overlaps  # noqa: E402

CHUNKS = [f"c{cx}_{cz}" for cx in (14, 15, 16) for cz in (15, 16, 17, 18)]


def chunk_bounds(cid: str):
    cx, cz = map(int, cid[1:].split("_"))
    x0 = -4000.0 + cx * 400.0
    z0 = -4000.0 + cz * 400.0
    return cx, cz, x0, x0 + 400.0, z0, z0 + 400.0


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class SpatialIndex:
    """Fast 2D grid spatial hash for exact 3D AABB overlap checks matching qa_zones.py."""

    def __init__(self, cell_size=12.0):
        self.cs = cell_size
        self.grid = {}
        self.boxes = []

    def _cells(self, lo, hi):
        ix0 = int(math.floor(lo[0] / self.cs))
        ix1 = int(math.floor(hi[0] / self.cs))
        iz0 = int(math.floor(lo[2] / self.cs))
        iz1 = int(math.floor(hi[2] / self.cs))
        for ix in range(ix0, ix1 + 1):
            for iz in range(iz0, iz1 + 1):
                yield (ix, iz)

    def has_overlap(self, aabb, pad=0.0):
        lo, hi = aabb
        if pad > 0.0:
            test_lo = (lo[0] - pad, lo[1], lo[2] - pad)
            test_hi = (hi[0] + pad, hi[1], hi[2] + pad)
        else:
            test_lo, test_hi = lo, hi
        seen = set()
        for key in self._cells(test_lo, test_hi):
            for bid in self.grid.get(key, ()):
                if bid in seen:
                    continue
                seen.add(bid)
                blo, bhi = self.boxes[bid]
                if overlaps(test_lo, test_hi, blo, bhi) is not None:
                    return True
        return False

    def add(self, aabb):
        bid = len(self.boxes)
        self.boxes.append(aabb)
        lo, hi = aabb
        for key in self._cells(lo, hi):
            self.grid.setdefault(key, []).append(bid)
        return bid


class RoadLookup:
    """Fast 2D grid to find the nearest road point for street-facing building orientation."""

    def __init__(self, cell_size=25.0):
        self.cs = cell_size
        self.grid = {}

    def add(self, x, z, rot_rad, rclass):
        key = (int(math.floor(x / self.cs)), int(math.floor(z / self.cs)))
        self.grid.setdefault(key, []).append((x, z, rot_rad, rclass))

    def nearest(self, x, z, max_dist=55.0):
        ix = int(math.floor(x / self.cs))
        iz = int(math.floor(z / self.cs))
        rad = int(math.ceil(max_dist / self.cs))
        best = None
        best_d2 = max_dist * max_dist
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                for item in self.grid.get((ix + dx, iz + dz), ()):
                    d2 = (item[0] - x) ** 2 + (item[1] - z) ** 2
                    if d2 < best_d2:
                        best_d2 = d2
                        best = item
        return best


def orient_towards_road(rot_deg, px, pz, road_lookup):
    """Choose the orthogonal building rotation whose +Z shopfront faces the nearest road."""
    nr = road_lookup.nearest(px, pz, max_dist=55.0)
    if nr is None:
        return rot_deg
    vx = nr[0] - px
    vz = nr[1] - pz
    vlen = math.hypot(vx, vz)
    if vlen < 0.5:
        return rot_deg
    vx /= vlen
    vz /= vlen
    best_r = rot_deg
    best_dot = -2.0
    for k in (0, 90, 180, 270):
        cand = (rot_deg + k) % 360.0
        cr = math.radians(cand)
        dot = math.sin(cr) * vx + math.cos(cr) * vz
        if dot > best_dot:
            best_dot = dot
            best_r = cand
    return best_r


def pick_building_candidates(cx, cz, x, z, bw, bd, bh, rng):
    """Return ordered list of articulated v5 handmade_p5w19 building recipes."""
    area = bw * bd
    is_commercial = (cx == 14 and cz in (15, 16, 17)) or (abs(x - 1780) < 95) or (abs(z - 2200) < 90)
    is_industrial = (cx == 16 and cz in (17, 18))
    is_mall_zone = (cx == 15 and cz in (16, 17)) and area > 200
    is_heritage = (cx in (14, 15) and cz in (15, 16)) and rng.random() < 0.12

    cands = []
    if area < 34:
        cands.append("handmade_p5w19.bldg.kiosk_shop_1f.a" if rng.random() < 0.85 else "handmade_p5w19.bldg.temple_shrine_1f.a")
    elif is_industrial and area > 130:
        cands.append("handmade_p5w19.bldg.industrial_factory_2f.a" if area > 210 else "handmade_p5w19.bldg.industrial_shed.a")
    elif is_mall_zone and area > 340:
        cands.append("handmade_p5w19.bldg.wtp_mall_wing.a")
    elif is_mall_zone:
        cands.append("handmade_p5w19.bldg.gt_bazaar_block.a")
    elif area > 280:
        if cx == 15 and cz == 15:
            cands.append("handmade_p5w19.bldg.hospital_block.a" if rng.random() < 0.4 else "handmade_p5w19.bldg.school_campus_3f.a")
        elif is_commercial:
            cands.append("handmade_p5w19.bldg.coaching_tower_6f.a" if bh >= 14 else "handmade_p5w19.bldg.gt_bazaar_block.a")
        else:
            cands.append("handmade_p5w19.bldg.apartment_6f.a" if bh >= 15 else "handmade_p5w19.bldg.school_campus_3f.a")
    elif area > 175:
        if is_commercial:
            cands.append(rng.choice([
                "handmade_p5w19.bldg.coaching_tower_5f.a",
                "handmade_p5w19.bldg.corner_plaza_4f.a",
                "handmade_p5w19.bldg.showroom_glass_3f.a",
            ]))
        else:
            cands.append(rng.choice([
                "handmade_p5w19.bldg.apartment_5f.a",
                "handmade_p5w19.bldg.apartment_4f.a",
            ]))
    elif area > 105:
        if is_heritage:
            cands.append("handmade_p5w19.bldg.heritage_haveli_2f.a")
        elif is_commercial:
            cands.append(rng.choice([
                "handmade_p5w19.bldg.corner_plaza_3f.a",
                "handmade_p5w19.bldg.bazaar_shophouse_4f.a",
                "handmade_p5w19.bldg.bazaar_shophouse_3f.a",
            ]))
        else:
            cands.append(rng.choice([
                "handmade_p5w19.bldg.malviya_kothi_3f.a",
                "handmade_p5w19.bldg.malviya_kothi_2f.a",
            ]))
    elif is_commercial:
        cands.append(rng.choice([
            "handmade_p5w19.bldg.bazaar_shophouse_2f.a",
            "handmade_p5w19.bldg.bazaar_shophouse_3f.a",
        ]))
    else:
        cands.append(rng.choice([
            "handmade_p5w19.bldg.sector_house_2f.a",
            "handmade_p5w19.bldg.sector_house_3f.a",
        ]))

    fallbacks = [
        "handmade_p5w19.bldg.bazaar_shophouse_2f.a" if is_commercial else "handmade_p5w19.bldg.sector_house_2f.a",
        "handmade_p5w19.bldg.kiosk_shop_1f.a",
        "handmade_p5w19.bldg.temple_shrine_1f.a",
    ]
    for fb in fallbacks:
        if fb not in cands:
            cands.append(fb)
    return cands


def slope_at(hf, x, z, d=4.0):
    gx = (hf.heightAt(x + d, z) - hf.heightAt(x - d, z)) / (2.0 * d)
    gz = (hf.heightAt(x, z + d) - hf.heightAt(x, z - d)) / (2.0 * d)
    return math.hypot(gx, gz)


def main():
    hf, warn = Heightfield.load()
    if hf is None:
        raise RuntimeError(f"Heightfield failed: {warn}")

    idx = json.loads((REPO / "public/assets/objects/index.json").read_text())
    objs = idx.get("objects", {})
    bboxes = {}
    if isinstance(objs, dict):
        for oid, item in objs.items():
            bboxes[oid] = item.get("bbox", [8.0, 8.0, 8.0])
    else:
        for item in objs:
            bboxes[item["id"]] = item.get("bbox", [8.0, 8.0, 8.0])

    # Load exact variant names for every handmade_p5w19 recipe -> 0 G1 errors
    p5_variants = {}
    for jf in (REPO / "public/assets/objects/catalog/handmade_p5w19").glob("*.json"):
        d = json.loads(jf.read_text())
        vnames = [v["name"] for v in d.get("variants", []) if isinstance(v, dict) and v.get("name")]
        if vnames:
            p5_variants[d["id"]] = vnames

    def pick_var(ref, rng_obj, cz_val=16):
        vs = p5_variants.get(ref)
        if not vs:
            return "auto"
        if len(vs) >= 3:
            w = [0, 0, 2] if cz_val <= 16 else [1, 1, 0, 2]
            return vs[rng_obj.choice(w) % len(vs)]
        return rng_obj.choice(vs)

    # v5: 100% custom sculpted Jaipur avenue trees (ZERO floating-confetti stock veg.* trees!)
    trees_boulevard = [r for r in [
        "handmade_p5w19.veg.royal_palm.a",
        "handmade_p5w19.veg.ashoka_column.a",
        "handmade_p5w19.veg.neem_avenue.a",
        "handmade_p5w19.veg.bougainvillea_tree.a",
    ] if r in bboxes]
    trees_sector = [r for r in [
        "handmade_p5w19.veg.neem_avenue.a",
        "handmade_p5w19.veg.neem_avenue.a",
        "handmade_p5w19.veg.bougainvillea_tree.a",
        "handmade_p5w19.veg.ashoka_column.a",
    ] if r in bboxes]

    vehicles_light = [r for r in [
        "vehicles.auto.cng.green.a",
        "vehicles.auto.cng.closed.a",
        "vehicles.scooter.activa.a",
        "vehicles.moto.splendor.a",
        "vehicles.car.hatch.modern.a",
        "vehicles.car.sedan.compact.a",
        "vehicles.car.suv.compact.a",
        "vehicles.erickshaw.modern.a",
    ] if r in bboxes]
    vehicles_art = vehicles_light + [r for r in ["vehicles.bus.city.jaipur.a"] if r in bboxes]

    lights_art = [r for r in [
        "lights.post.twin.boulevard.a",
        "lights.post.cobra.led65k.tall.a",
        "lights.post.cobra.led3k.a",
    ] if r in bboxes]
    lights_loc = [r for r in [
        "lights.post.sodium.bazaar.a",
        "lights.post.cobra.led3k.short.a",
    ] if r in bboxes]
    market_props = [r for r in [
        "market.cart.chai.tapri.a",
        "market.cart.thela.fruit.a",
        "market.cart.thela.veg.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.flower.garland.a",
        "market.cart.sugarcane.a",
        "market.service.atm.booth.a",
        "market.service.xerox.kiosk.a",
    ] if r in bboxes]
    kitchen_props = [r for r in [
        "kitchen_bath.gas.set_bhatti_commercial.a",
        "kitchen_bath.storage.matka_set_stand_ladle.a",
        "kitchen_bath.furn.water_dispenser_camper.a",
        "kitchen_bath.cookware.kettle_chai_tapri.a",
        "kitchen_bath.bath.bucket_20l.a",
    ] if r in bboxes]
    micro_props = [r for r in [
        "micro_details.bundle.bazaar_entrance_fixtures.a",
        "micro_details.bundle.gali_utility_wall.a",
        "micro_details.bundle.pavement_drain_decay.a",
        "micro_details.utility.electric_meter.bank_4.d",
        "micro_details.ground.manhole.grass_ring.a",
        "micro_details.ground.bollard.twin_rope.b",
    ] if r in bboxes]

    # Load all 12 OSM chunks up front
    osm_chunks = {}
    for cid in CHUNKS:
        gz_path = REPO / f"public/world/chunks/{cid}.json.gz"
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            osm_chunks[cid] = json.load(f)

    spatial = SpatialIndex(cell_size=12.0)
    road_lookup = RoadLookup(cell_size=25.0)
    road_cells = {}
    def add_road_footprint(rx, rz, hw):
        cx_r, cz_r = int(rx // 16.0), int(rz // 16.0)
        road_cells.setdefault((cx_r, cz_r), []).append((rx, rz, hw))
    def is_on_road(x, z, extra=1.2):
        cx_r, cz_r = int(x // 16.0), int(z // 16.0)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for rx, rz, hw in road_cells.get((cx_r + dx, cz_r + dz), ()):
                    lim = hw + extra
                    if (x - rx) * (x - rx) + (z - rz) * (z - rz) < lim * lim:
                        return True
        return False

    per_chunk_placements = {cid: [] for cid in CHUNKS}
    per_chunk_road_samples = {cid: [] for cid in CHUNKS}
    per_chunk_sidewalk_samples = {cid: [] for cid in CHUNKS}

    def try_place(cid, ref, pos, rot, scale, variant, src, why, pad=0.04):
        rpos = [round(pos[0], 2), round(pos[1], 3), round(pos[2], 2)]
        rrot = round(rot, 4)
        rsc = [round(scale[0], 3), round(scale[1], 3), round(scale[2], 3)]
        bb = bboxes[ref]
        aabb = placement_aabb(rpos, rrot, rsc, bb)
        if spatial.has_overlap(aabb, pad=pad):
            return False
        spatial.add(aabb)
        per_chunk_placements[cid].append({
            "ref": ref,
            "pos": rpos,
            "rotY": rrot,
            "scale": rsc,
            "variant": variant,
            "src": src,
            "why": why,
        })
        return True

    def try_place_verge(cid, ref, x, z, rot, scale, variant, src, why, pad=0.04, road_extra=1.2):
        """Seat verge prop flush on 0.24m architectural sidewalk (gy+0.25) first, then gy. Never on asphalt."""
        if is_on_road(x, z, extra=road_extra):
            return False
        gy = hf.heightAt(x, z)
        for dy in (0.25, 0.0):
            if try_place(cid, ref, (x, gy + dy, z), rot, scale, variant, src, why, pad=pad):
                return True
        return False

    # =========================================================================
    # PASS 1: ROADS (terrain-seated 5m slabs, zero overlap, 100% G4 coverage)
    # =========================================================================
    road_counts = {cid: 0 for cid in CHUNKS}
    for cid in CHUNKS:
        cx, cz, x0, x1, z0, z1 = chunk_bounds(cid)
        rds = osm_chunks[cid].get("rd", [])
        order = sorted(range(len(rds)), key=lambda i: int(rds[i].get("cl", 5)))
        for ri in order:
            rd = rds[ri]
            pts_cm = rd.get("pts") or []
            if len(pts_cm) < 4:
                continue
            pts = [(x0 + pts_cm[k] / 100.0, z0 + pts_cm[k + 1] / 100.0)
                   for k in range(0, len(pts_cm) - 1, 2)]
            cl = int(rd.get("cl", 5))
            rname = rd.get("nm") or f"corridor_{cl}"
            if cl <= 2:
                ref = "roads.seg.4l_14m_5m_median"
                hw = 7.4
                rclass = "arterial"
            elif cl in (3, 4):
                ref = "roads.seg.2l_7m_5m_dashed"
                hw = 3.8
                rclass = "collector"
            else:
                ref = "roads.seg.service_5m_5m"
                hw = 2.8
                rclass = "local"
            fallback_refs = [ref, "roads.seg.2l_7m_5m_dashed", "roads.seg.service_5m_5m", "roads.seg.1l_5m_plain"]

            for i in range(len(pts) - 1):
                ax, az = pts[i]
                bx, bz = pts[i + 1]
                seg_len = math.hypot(bx - ax, bz - az)
                if seg_len < 0.4:
                    continue
                rot_rad = math.atan2(bx - ax, bz - az)
                rot_deg = math.degrees(rot_rad) % 360.0

                # 5.08m road slab stepping
                n_steps = max(1, int(math.ceil(seg_len / 5.08)))
                for s in range(n_steps):
                    t = (s + 0.5) / n_steps
                    px = ax + (bx - ax) * t
                    pz = az + (bz - az) * t
                    if not (x0 - 10.0 <= px <= x1 + 10.0 and z0 - 10.0 <= pz <= z1 + 10.0):
                        continue
                    gy = hf.heightAt(px, pz)
                    placed = False
                    for cand_ref in fallback_refs:
                        if cand_ref not in bboxes:
                            continue
                        for sc_z in (1.0, 0.88):
                            if try_place(
                                cid, cand_ref,
                                (px, gy + 0.02, pz), rot_deg, (1.0, 1.0, sc_z),
                                "auto", f"rd{ri}",
                                f"Terrain-seated 5m {rclass} carriageway on {rname}",
                            ):
                                placed = True
                                road_counts[cid] += 1
                                break
                        if placed:
                            break
                    road_lookup.add(px, pz, rot_rad, rclass)
                    add_road_footprint(px, pz, hw)
                    if x0 + 4.0 <= px <= x1 - 4.0 and z0 + 4.0 <= pz <= z1 - 4.0:
                        if s % 2 == 0:
                            per_chunk_road_samples[cid].append((px, pz, rot_rad, hw, rclass))

                # v5: Exact 8.12m stepping for seamless end-to-end 8.0m architectural sidewalks!
                if rclass in ("arterial", "collector") and seg_len >= 6.0:
                    n_sw = max(1, int(math.floor(seg_len / 8.12)))
                    for s in range(n_sw):
                        dist_along = (s + 0.5) * (seg_len / n_sw)
                        t = dist_along / seg_len
                        px = ax + (bx - ax) * t
                        pz = az + (bz - az) * t
                        if x0 + 5.0 <= px <= x1 - 5.0 and z0 + 5.0 <= pz <= z1 - 5.0:
                            per_chunk_sidewalk_samples[cid].append((px, pz, rot_rad, hw, rclass))

    # =========================================================================
    # PASS 1.5: HERO LANDMARKS + KOTA STONE PLAZA FORECOURTS (placed FIRST!)
    # =========================================================================
    hero_specs = [
        ("c15_17", "handmade_p5w19.landmark.wtp_twin_wing.a", "wtp_sapphire",
         2314.0, 3102.0, 180.0, "Iconic World Trade Park slanted twin-wing sapphire glass landmark on granite podium"),
        ("c15_17", "handmade_p5w19.landmark.gt_plaza_arch.a", "gt_pink_classic",
         2312.0, 3148.0, 0.0, "Iconic Gaurav Tower pink-sandstone plaza arch & atrium across GT/WTP corridor"),
        ("c14_16", "handmade_p5w19.landmark.kali_mata_mandir.a", "dholpur_pink",
         1621.1, 2471.6, 90.0, "Shri Kali Mata Mandir Dholpur sandstone Nagara shikhara temple near Moti Doongri approach"),
        ("c15_15", "handmade_p5w19.landmark.behlol_masjid.a", "makrana_classic",
         2286.2, 2020.0, 90.0, "Behlol Khan Masjid soft Makrana sahn courtyard, pishtaq arch & twin cupolas on Ghat Gate road"),
        ("c14_17", "handmade_p5w19.landmark.coaching_hub_hero.a", "gopalpura_navy",
         1638.0, 3130.0, 90.0, "Gopalpura Bypass Coaching Hub flagship 6F glass-fin academic tower"),
        ("c14_15", "handmade_p5w19.landmark.gt_plaza_arch.a", "gt_sandstone_gold",
         1694.0, 2376.0, 180.0, "Sanganeri Gate / Moti Doongri sandstone heritage commercial plaza arch"),
        ("c14_18", "handmade_p5w19.landmark.coaching_hub_hero.a", "modern_glass",
         1642.0, 3328.0, 90.0, "Ridhi Sidhi South flagship coaching & test-prep glass tower"),
        ("c15_18", "handmade_p5w19.landmark.gt_plaza_arch.a", "gt_pink_classic",
         2318.0, 3294.0, 90.0, "Malviya Nagar Sector 3 central commercial chowk & plaza arch"),
    ]
    hero_placed = []
    for cid, href, hvar, tx0, tz0, drot, hwhy in hero_specs:
        if href not in bboxes:
            continue
        _, _, x0, x1, z0, z1 = chunk_bounds(cid)
        placed = False
        spiral = [(0.0, 0.0)]
        for r in (4, 8, 12, 16, 22, 28, 34):
            for ang in range(0, 360, 30):
                spiral.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))
        for dx, dz in spiral:
            tx, tz = tx0 + dx, tz0 + dz
            if not (x0 + 14.0 <= tx <= x1 - 14.0 and z0 + 14.0 <= tz <= z1 - 14.0):
                continue
            rot = orient_towards_road(drot, tx, tz, road_lookup)
            gy = hf.heightAt(tx, tz)
            if try_place(cid, href, (tx, gy, tz), rot, (1.0, 1.0, 1.0), hvar, "new", hwhy, pad=0.10):
                hero_placed.append((cid, href, tx, tz, rot))
                placed = True
                bb = bboxes[href]
                rad_x = bb[0] * 0.5 + 4.4
                rad_z = bb[2] * 0.5 + 4.4
                for fx in (-rad_x, 0.0, rad_x):
                    for fz in (-rad_z, 0.0, rad_z):
                        if fx == 0.0 and fz == 0.0:
                            continue
                        px = tx + fx
                        pz = tz + fz
                        if x0 + 6.0 <= px <= x1 - 6.0 and z0 + 6.0 <= pz <= z1 - 6.0:
                            try_place(
                                cid, "handmade_p5w19.ground.plaza_kota_8m.a",
                                (px, hf.heightAt(px, pz), pz), 0.0, (1.0, 1.0, 1.0),
                                "kota_green_grey", "new",
                                "Kota stone plaza forecourt apron surrounding z24 hero landmark",
                            )
                break
        if not placed:
            print(f"  WARN: Hero landmark {href} in {cid} could not find open plot near ({tx0},{tz0})")
    print(f"HERO LANDMARKS PLACED: {len(hero_placed)}/{len(hero_specs)}")
    for hp in hero_placed:
        print(f"  + {hp[0]} {hp[1]} @ ({hp[2]:.1f}, {hp[3]:.1f}) rot={hp[4]:.1f}")

    # =========================================================================
    # PASS 2: STREET-FACING ARTICULATED BUILDINGS (>=93% G2 coverage, 0 G3a)
    # =========================================================================
    bldg_counts = {cid: 0 for cid in CHUNKS}
    bldg_totals = {cid: len(osm_chunks[cid].get("b", [])) for cid in CHUNKS}
    for cid in CHUNKS:
        cx, cz, x0, x1, z0, z1 = chunk_bounds(cid)
        rng = random.Random(hash(("bldg_v5", cid)) & 0xFFFFFFFF)
        bs = osm_chunks[cid].get("b", [])
        for bi, b in enumerate(bs):
            raw_p = b.get("p") or []
            if len(raw_p) < 6:
                continue
            xs = [x0 + raw_p[k] / 100.0 for k in range(0, len(raw_p) - 1, 2)]
            zs = [z0 + raw_p[k + 1] / 100.0 for k in range(0, len(raw_p) - 1, 2)]
            px = sum(xs) / len(xs)
            pz = sum(zs) / len(zs)
            bw = max(3.5, max(xs) - min(xs))
            bd = max(3.5, max(zs) - min(zs))
            dx = xs[1] - xs[0]
            dz = zs[1] - zs[0]
            rot_rad = math.atan2(dx, dz) if math.hypot(dx, dz) > 0.3 else 0.0
            base_rot = (math.degrees(rot_rad) + rng.uniform(-1.0, 1.0)) % 360.0
            street_rot = orient_towards_road(base_rot, px, pz, road_lookup)
            cardinal_rot = orient_towards_road((round(base_rot / 90.0) * 90.0) % 360.0, px, pz, road_lookup)
            rots_to_try = [street_rot, cardinal_rot]
            bh = max(3.5, float(b.get("h", 900)) / 100.0)

            cands = pick_building_candidates(cx, cz, px, pz, bw, bd, bh, rng)
            for extra_fb in ("handmade_p5w19.street.chai_stall.a", "handmade_p5w19.street.chabutra_shrine.a"):
                if extra_fb in bboxes and extra_fb not in cands:
                    cands.append(extra_fb)

            nudges = [
                (0.0, 0.0), (1.4, 0.0), (-1.4, 0.0), (0.0, 1.4), (0.0, -1.4),
                (2.6, 2.6), (-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6),
                (4.2, 0.0), (-4.2, 0.0), (0.0, 4.2), (0.0, -4.2),
            ]
            placed = False
            for cand_ref in cands:
                if cand_ref not in bboxes:
                    continue
                bb = bboxes[cand_ref]
                variant = pick_var(cand_ref, rng, cz)
                sx0 = clamp(bw / max(1.0, bb[0]), 0.86, 1.14)
                sz0 = clamp(bd / max(1.0, bb[2]), 0.86, 1.14)
                sy0 = clamp(bh / max(1.0, bb[1]), 0.88, 1.14)
                scales_to_try = [(sx0, sy0, sz0)]
                if sx0 > 0.87 or sz0 > 0.87:
                    scales_to_try.append((0.86, sy0, 0.86))
                for r_try in rots_to_try:
                    for sc in scales_to_try:
                        for nx_off, nz_off in nudges:
                            tx, tz = px + nx_off, pz + nz_off
                            if not (x0 - 20.0 <= tx <= x1 + 20.0 and z0 - 20.0 <= tz <= z1 + 20.0):
                                continue
                            gy = hf.heightAt(tx, tz)
                            if try_place(
                                cid, cand_ref,
                                (tx, gy, tz), r_try, sc,
                                variant, f"b{bi}",
                                f"Street-facing articulated Malviya Nagar/Gopalpura building on OSM footprint b{bi}",
                            ):
                                placed = True
                                bldg_counts[cid] += 1
                                break
                        if placed:
                            break
                    if placed:
                        break
                if placed:
                    break

    # =========================================================================
    # PASS 2.5: SEAMLESS 8m ARCHITECTURAL SIDEWALKS, PLAZA APRONS & WALLS
    # =========================================================================
    pave_counts = {cid: 0 for cid in CHUNKS}
    wall_counts = {cid: 0 for cid in CHUNKS}
    for cid in CHUNKS:
        cx, cz, x0, x1, z0, z1 = chunk_bounds(cid)
        rng = random.Random(hash(("pave_v5", cid)) & 0xFFFFFFFF)
        psamples = sorted(per_chunk_sidewalk_samples[cid], key=lambda s: 0 if s[4] == "arterial" else 1)
        n_sidewalk = 0
        n_plaza = 0
        n_cwall = 0
        for rx, rz, rot_rad, hw, rclass in psamples:
            rot_deg = math.degrees(rot_rad) % 360.0
            is_art = (rclass == "arterial")
            for side in (1, -1):
                nx = math.cos(rot_rad) * side
                nz = -math.sin(rot_rad) * side
                # 1) Seamless 8.0m architectural flagstone footpath flush with road kerb
                if n_sidewalk < (420 if is_art else 340):
                    sx_p = rx + nx * (hw + 1.72)
                    sz_p = rz + nz * (hw + 1.72)
                    if x0 + 5.0 <= sx_p <= x1 - 5.0 and z0 + 5.0 <= sz_p <= z1 - 5.0:
                        svar = "kota_border" if (cx == 15 or is_art) else "red_grey_paver"
                        if try_place(
                            cid, "handmade_p5w19.ground.sidewalk_paver_6m.a",
                            (sx_p, hf.heightAt(sx_p, sz_p), sz_p),
                            (rot_deg + (90.0 if side > 0 else 270.0)) % 360.0,
                            (1.0, 1.0, 1.0), svar, "new",
                            "Seamless 8m architectural flagstone sidewalk with granite kerb along carriageway",
                            pad=0.02,
                        ):
                            n_sidewalk += 1
                            pave_counts[cid] += 1

                # 2) Secondary Kota stone plaza apron filling setback behind footpath
                if n_plaza < 140:
                    ax_p = rx + nx * (hw + 7.4)
                    az_p = rz + nz * (hw + 7.4)
                    if x0 + 6.0 <= ax_p <= x1 - 6.0 and z0 + 6.0 <= az_p <= z1 - 6.0:
                        pref = "handmade_p5w19.ground.plaza_kota_8m.a"
                        pvar = pick_var(pref, rng, cz)
                        if try_place(
                            cid, pref,
                            (ax_p, hf.heightAt(ax_p, az_p), az_p),
                            (rot_deg + 90.0) % 360.0,
                            (1.0, 1.0, 1.0), pvar, "new",
                            "Paved Kota stone forecourt plaza replacing bare verge dirt",
                            pad=0.03,
                        ):
                            n_plaza += 1
                            pave_counts[cid] += 1

                # 3) Jaipur compound boundary walls framing open setbacks on both arterials & collectors
                if n_cwall < 130:
                    wx_p = rx + nx * (hw + 4.1)
                    wz_p = rz + nz * (hw + 4.1)
                    if (x0 + 5.0 <= wx_p <= x1 - 5.0 and z0 + 5.0 <= wz_p <= z1 - 5.0
                            and not is_on_road(wx_p, wz_p, extra=1.8)):
                        if try_place(
                            cid, "handmade_p5w19.ground.compound_wall_6m.a",
                            (wx_p, hf.heightAt(wx_p, wz_p), wz_p),
                            (rot_deg + 90.0) % 360.0,
                            (1.0, 1.0, 1.0), pick_var("handmade_p5w19.ground.compound_wall_6m.a", rng, cz),
                            "new",
                            "Jaipur residential/institutional compound boundary wall with sandstone pillars",
                            pad=0.04,
                        ):
                            n_cwall += 1
                            wall_counts[cid] += 1

                # 4) v6: Manicured park lawn infill behind open road frontages (eliminates barren grey dirt in k02/k10!)
                if "handmade_p5w19.ground.park_lawn_8m.a" in bboxes and n_plaza < 260:
                    for lawn_off in (hw + 9.2, hw + 17.5):
                        lx_p = rx + nx * lawn_off
                        lz_p = rz + nz * lawn_off
                        if (x0 + 6.0 <= lx_p <= x1 - 6.0 and z0 + 6.0 <= lz_p <= z1 - 6.0
                                and not is_on_road(lx_p, lz_p, extra=4.6)):
                            lvar = pick_var("handmade_p5w19.ground.park_lawn_8m.a", rng, cz)
                            if try_place(
                                cid, "handmade_p5w19.ground.park_lawn_8m.a",
                                (lx_p, hf.heightAt(lx_p, lz_p), lz_p),
                                (rot_deg + 90.0) % 360.0,
                                (1.0, 1.0, 1.0), lvar, "new",
                                "Manicured Jaipur sector park lawn slab with Kota stone curbing replacing bare terrain",
                                pad=0.05,
                            ):
                                n_plaza += 1
                                pave_counts[cid] += 1

    # =========================================================================
    # PASS 3: DENSE JAIPUR STREETLIFE + SCULPTED AVENUE TREES + CLEAN VEHICLES
    # =========================================================================
    total_written = 0
    for cid in CHUNKS:
        cx, cz, x0, x1, z0, z1 = chunk_bounds(cid)
        rng = random.Random(hash(("street_v5", cid)) & 0xFFFFFFFF)
        samples = list(per_chunk_road_samples[cid])
        rng.shuffle(samples)

        n_lights = n_trees = n_planters = n_veh = n_stalls = n_debt = n_rwalls = n_park = 0
        for idx_s, (rx, rz, rot_rad, hw, rclass) in enumerate(samples):
            side = 1 if (idx_s % 2 == 0) else -1
            nx = math.cos(rot_rad) * side
            nz = -math.sin(rot_rad) * side
            rot_deg = math.degrees(rot_rad) % 360.0
            is_arterial = (rclass == "arterial")

            # Streetlights (emissive night illumination, seated cleanly on sidewalk kerb)
            if n_lights < 125 and (is_arterial or idx_s % 2 == 0):
                lx = rx + nx * (hw + 0.82)
                lz = rz + nz * (hw + 0.82)
                if x0 + 3.0 <= lx <= x1 - 3.0 and z0 + 3.0 <= lz <= z1 - 3.0:
                    lref = rng.choice(lights_art if is_arterial else lights_loc)
                    if try_place_verge(
                        cid, lref, lx, lz,
                        (rot_deg + (90.0 if side > 0 else 270.0) + rng.uniform(-2.0, 2.0)) % 360.0,
                        (1.0, 1.0, 1.0), "auto", "new",
                        "Corridor night illumination streetlight seated on Jaipur paved kerb",
                        road_extra=0.35,
                    ):
                        n_lights += 1

            # v6: Lush sculpted Jaipur avenue trees (Royal Palms & Ashokas on boulevards, Neems & Bougainvillea in sectors)
            if n_trees < 200:
                tpool = trees_boulevard if (is_arterial or cx == 15) else trees_sector
                tref = rng.choice(tpool)
                tvar = pick_var(tref, rng, cz)
                for off in (hw + 2.8, hw + 4.4, hw + 6.2):
                    tx = rx + nx * off
                    tz = rz + nz * off
                    if x0 + 5.0 <= tx <= x1 - 5.0 and z0 + 5.0 <= tz <= z1 - 5.0:
                        sc_t = rng.uniform(0.92, 1.14)
                        if try_place_verge(
                            cid, tref, tx, tz,
                            rng.uniform(0.0, 360.0),
                            (sc_t, sc_t, sc_t),
                            tvar, "new",
                            "Sculpted Jaipur neem/ashoka/royal palm/bougainvillea avenue shade tree",
                        ):
                            n_trees += 1
                            break

            # Bougainvillea sandstone boulevard planters along paved footpaths (strict road clearance!)
            if n_planters < 65 and idx_s % 2 == 1:
                px_p = rx + nx * (hw + 2.55)
                pz_p = rz + nz * (hw + 2.55)
                if x0 + 4.0 <= px_p <= x1 - 4.0 and z0 + 4.0 <= pz_p <= z1 - 4.0:
                    if try_place_verge(
                        cid, "handmade_p5w19.ground.bougainvillea_planter_4m.a",
                        px_p, pz_p,
                        (rot_deg + 90.0) % 360.0,
                        (1.0, 1.0, 1.0),
                        pick_var("handmade_p5w19.ground.bougainvillea_planter_4m.a", rng, cz),
                        "new",
                        "Sandstone boulevard bougainvillea planter adding Jaipur foliage color",
                        road_extra=1.8,
                    ):
                        n_planters += 1

            # v6: Lively Jaipur streets — active-lane traffic on 2-lane collectors + dense kerbside bays on arterials!
            if n_veh < 185:
                vref = rng.choice(vehicles_art if is_arterial else vehicles_light)
                placed_v = False
                # (a) Active-lane driving traffic on 2-lane collectors (sits flush on 0.26m road slab at gy+0.28)
                if rclass in ("collector", "local") and not vref.startswith("vehicles.bus."):
                    lane_off = 1.75 if rclass == "collector" else 1.15
                    vx = rx + nx * lane_off
                    vz = rz + nz * lane_off
                    if x0 + 5.0 <= vx <= x1 - 5.0 and z0 + 5.0 <= vz <= z1 - 5.0:
                        gy_v = hf.heightAt(vx, vz)
                        if try_place(
                            cid, vref, (vx, gy_v + 0.28, vz),
                            (rot_deg + (0.0 if side > 0 else 180.0) + rng.uniform(-1.5, 1.5)) % 360.0,
                            (1.0, 1.0, 1.0), "auto", "new",
                            "Active-lane Jaipur auto/car/scooter moving along collector carriageway",
                            pad=0.35,
                        ):
                            n_veh += 1
                            placed_v = True
                # (b) Kerbside & setback-bay parked vehicles across arterials, collectors, and local roads
                if not placed_v:
                    for off in (hw + 3.8, hw + 5.3, hw + 6.8):
                        vx = rx + nx * off
                        vz = rz + nz * off
                        if (x0 + 5.0 <= vx <= x1 - 5.0 and z0 + 5.0 <= vz <= z1 - 5.0
                                and not is_on_road(vx, vz, extra=1.4)):
                            gy_v = hf.heightAt(vx, vz)
                            if try_place(
                                cid, vref, (vx, gy_v + 0.02, vz),
                                (rot_deg + (0.0 if side > 0 else 180.0) + rng.uniform(-2.0, 2.0)) % 360.0,
                                (1.0, 1.0, 1.0), "auto", "new",
                                "Parallel-parked Jaipur auto/scooter/car/bus seated flush in off-carriageway setback bay",
                                pad=0.20,
                            ):
                                n_veh += 1
                                break

            # Active Jaipur streetlife: bus shelters, neon pylons, chai stalls, fruit carts
            if n_stalls < 82 and idx_s % 2 == 0:
                sx_p = rx + nx * (hw + 2.45)
                sz_p = rz + nz * (hw + 2.45)
                if x0 + 4.0 <= sx_p <= x1 - 4.0 and z0 + 4.0 <= sz_p <= z1 - 4.0:
                    if is_arterial and n_stalls < 20:
                        sref = rng.choice([
                            "handmade_p5w19.street.bus_shelter.a",
                            "handmade_p5w19.street.neon_pylon.a",
                            "handmade_p5w19.street.chabutra_shrine.a",
                            "handmade_p5w19.street.bazaar_arch.a",
                        ])
                        sv = pick_var(sref, rng, cz)
                    else:
                        sref = rng.choice([
                            "handmade_p5w19.street.chai_stall.a",
                            "handmade_p5w19.street.fruit_cart.a",
                            "handmade_p5w19.street.compound_gate.a",
                            "handmade_p5w19.street.tree_planter.a",
                        ] + market_props[:5])
                        sv = pick_var(sref, rng, cz) if sref.startswith("handmade_p5w19.") else "auto"
                    if try_place_verge(
                        cid, sref, sx_p, sz_p,
                        (rot_deg + rng.uniform(-3.0, 3.0)) % 360.0,
                        (1.0, 1.0, 1.0), sv, "new",
                        "Active Jaipur bazaar stall, transit shelter, or glowing street pylon on paved verge",
                    ):
                        n_stalls += 1

            # Part-4 debt retirement props (market, kitchen_bath, micro_details)
            if n_debt < 34 and idx_s % 3 == 1:
                dx_p = rx + nx * (hw + 1.95)
                dz_p = rz + nz * (hw + 1.95)
                if x0 + 4.0 <= dx_p <= x1 - 4.0 and z0 + 4.0 <= dz_p <= z1 - 4.0:
                    pool = [market_props, kitchen_props, micro_props][n_debt % 3]
                    dref = rng.choice(pool)
                    if try_place_verge(
                        cid, dref, dx_p, dz_p,
                        (rot_deg + rng.uniform(-4.0, 4.0)) % 360.0,
                        (1.0, 1.0, 1.0), "auto", "new",
                        "In-situ Part-4 debt verification fixture (market/kitchen_bath/micro_details)",
                    ):
                        n_debt += 1

            # Slope-base sandstone retaining walls aligned parallel to road
            if n_rwalls < 18 and slope_at(hf, rx, rz) > 0.03 and idx_s % 4 == 0:
                wx = rx + nx * (hw + 3.2)
                wz = rz + nz * (hw + 3.2)
                if x0 + 6.0 <= wx <= x1 - 6.0 and z0 + 6.0 <= wz <= z1 - 6.0:
                    if try_place(
                        cid, "handmade_p5w19.ground.retaining_wall.a",
                        (wx, hf.heightAt(wx, wz), wz),
                        (rot_deg + 90.0) % 360.0,
                        (1.0, 1.0, 1.0), pick_var("handmade_p5w19.ground.retaining_wall.a", rng, cz), "new",
                        "Slope-base pink sandstone retaining wall parallel to carriageway",
                    ):
                        n_rwalls += 1

        # =====================================================================
        # PASS 3.5: MALVIYA NAGAR SECTOR PARKS — MANICURED LAWNS & SHADE GROVES
        # Eliminates barren grey dirt pockets (especially k02, k06, k10!)
        # =====================================================================
        n_lawns_lot = 0
        if "handmade_p5w19.ground.park_lawn_8m.a" in bboxes:
            lawn_grid = []
            for gx_i in range(int(x0 + 14), int(x1 - 14), 10):
                for gz_i in range(int(z0 + 14), int(z1 - 14), 10):
                    lawn_grid.append((float(gx_i), float(gz_i)))
            rng.shuffle(lawn_grid)
            for lx_g, lz_g in lawn_grid:
                if n_lawns_lot >= 120:
                    break
                if is_on_road(lx_g, lz_g, extra=4.8):
                    continue
                gy_l = hf.heightAt(lx_g, lz_g)
                if try_place(
                    cid, "handmade_p5w19.ground.park_lawn_8m.a",
                    (lx_g, gy_l, lz_g),
                    rng.choice((0.0, 90.0)), (1.0, 1.0, 1.0),
                    pick_var("handmade_p5w19.ground.park_lawn_8m.a", rng, cz),
                    "new",
                    "Manicured Jaipur sector park green lawn slab replacing bare dirt lot",
                    pad=0.06,
                ):
                    n_lawns_lot += 1
                    pave_counts[cid] += 1

        park_grid = []
        for gx_i in range(int(x0 + 16), int(x1 - 16), 14):
            for gz_i in range(int(z0 + 16), int(z1 - 16), 14):
                park_grid.append((gx_i + rng.uniform(-2.5, 2.5), gz_i + rng.uniform(-2.5, 2.5)))
        rng.shuffle(park_grid)
        for px_g, pz_g in park_grid:
            if n_park >= 95:
                break
            if is_on_road(px_g, pz_g, extra=2.5):
                continue
            tref = rng.choice(trees_sector if cx != 15 else trees_boulevard)
            tvar = pick_var(tref, rng, cz)
            sc_p = rng.uniform(0.92, 1.14)
            gy_p = hf.heightAt(px_g, pz_g)
            # Seat cleanly on top of park lawn (gy+0.21) or directly on terrain (gy)
            for dy_t in (0.21, 0.0):
                if try_place(
                    cid, tref, (px_g, gy_p + dy_t, pz_g),
                    rng.uniform(0.0, 360.0), (sc_p, sc_p, sc_p),
                    tvar, "new",
                    "Malviya Nagar sector park neem/bougainvillea/ashoka grove infilling open urban lot",
                    pad=0.35,
                ):
                    n_park += 1
                    if n_park % 3 == 0:
                        bx_p, bz_p = px_g + 4.8, pz_g + 1.2
                        if (x0 + 6.0 <= bx_p <= x1 - 6.0 and z0 + 6.0 <= bz_p <= z1 - 6.0
                                and not is_on_road(bx_p, bz_p, extra=2.2)):
                            try_place(
                                cid, "handmade_p5w19.ground.bougainvillea_planter_4m.a",
                                (bx_p, hf.heightAt(bx_p, bz_p) + 0.21, bz_p),
                                rng.uniform(0.0, 180.0), (1.0, 1.0, 1.0),
                                pick_var("handmade_p5w19.ground.bougainvillea_planter_4m.a", rng, cz),
                                "new",
                                "Landscaped Malviya Nagar sector park bougainvillea planter",
                                pad=0.15,
                            )
                    break

        out_path = REPO / f"public/world/part2/z24/chunks/{cid}.json"
        out_data = {"v": 1, "chunk": cid, "placements": per_chunk_placements[cid]}
        out_path.write_text(json.dumps(out_data, separators=(",", ":")))
        n_tot = len(per_chunk_placements[cid])
        total_written += n_tot
        cov = 100.0 * bldg_counts[cid] / max(1, bldg_totals[cid])
        print(
            f"  {cid}: {n_tot:5,} total | rds={road_counts[cid]:4} | "
            f"bldgs={bldg_counts[cid]:4}/{bldg_totals[cid]:4} ({cov:5.1f}%) | "
            f"pave={pave_counts[cid]:3} cwall={wall_counts[cid]:2} | "
            f"lt={n_lights} tr={n_trees} pk={n_park} pl={n_planters} veh={n_veh} st={n_stalls} db={n_debt}"
        )

    print(f"DONE: wrote {total_written:,} total placements across 12 chunks of z24 (v6)")


if __name__ == "__main__":
    main()
