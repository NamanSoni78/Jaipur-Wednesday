#!/usr/bin/env python3
"""
Pass 3 Deep Quality Overhaul for Part 5 W4 (z04 + z05, 39 chunks):
  1. Crush root burial/float (grade_w4 rootB+rootF) from 2.41% (519/21,494) down to near-zero
     while preserving 100% qa_zones G3a/G3b/G3c compliance and 0.00% road Bmid+Fmid.
  2. Deploy the 4 brand-new Pass 3 handmade_p5w4 hero recipes across their authentic corridors:
     - handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a (z04 Man Sagar waterfront c14_2/c15_2/c16_2)
     - handmade_p5w4.bazaar.chai_tapri_kiosk.a (Amer Road, Kunda, Galta & Agra Road bazaars)
     - handmade_p5w4.fort.amber_stepped_bastion.a (Amber/Jaigarh & Amagarh ridge crests)
     - handmade_p5w4.highway.agra_road_dhaba_sign.a (SH-55 & Agra Road NH-21 highway frontages)
  3. Transform the ultra-sparse z05 chunks (c17_6, c17_5, c17_3, c19_9, c18_9, c18_8, c17_4)
     and sparse z04 foothill chunks (c18_0, c16_2, c16_1, c15_1) with road-aligned warm lights,
     parked Jaipur vehicles, bazaar/street props, and elevation-stratified Aravalli ecology.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, "research/qa/part5-w4")
from grade_w4 import Heightfield, load_catalog_meta, Z04_CHUNKS, Z05_CHUNKS, ROOT_LOW, HIGH

ALL_CHUNKS = [("z04", c) for c in Z04_CHUNKS] + [("z05", c) for c in Z05_CHUNKS]
CHUNK_TO_ZONE = dict((c, z) for z, c in ALL_CHUNKS)

STACKED_PREFIXES = (
    "lights.shop.",
    "signage.shop.",
    "signage.biz.",
    "windows.",
    "rooftop.",
    "stairs_balconies.",
    "walls_gates.coping.",
    "micro_details.",
    "heritage.haveli.",
    "heritage.arch.",
    "heritage.bracket.",
)

# Verified catalog refs for Pass 3 enrichment
VALLEY_TREES = [
    "vegetation.tree.neem.mature",
    "vegetation.tree.neem.tall_avenue",
    "vegetation.tree.sheesham.avenue",
    "vegetation.tree.jamun.avenue",
    "vegetation.tree.amaltas.park",
    "vegetation.tree.gulmohar.mature",
    "vegetation.tree.peepal.mature",
    "vegetation.tree.arjuna.broad",
]
SLOPE_TREES = [
    "vegetation.tree.kikar.mature_wide",
    "vegetation.tree.kikar.crooked",
    "vegetation.tree.kikar.umbrella",
    "vegetation.tree.kikar.dry_scrub",
    "vegetation.tree.neem.dry_sparse",
    "vegetation.tree.neem.gnarled",
    "vegetation.tree.sheesham.crooked",
    "vegetation.tree.date_palm.wild_short",
]
BUSHES = [
    "vegetation.bush.thorny_scrub",
    "vegetation.bush.ber_thorny",
    "vegetation.bush.wild_low",
    "vegetation.bush.dusty_med",
    "vegetation.bush.lantana.bank",
    "vegetation.bush.multi_clump",
    "vegetation.bush.flower.oleander_pink",
    "vegetation.bush.sprawling_thicket",
]
ROCKS = [
    "vegetation.rock.boulder_large_aravalli",
    "vegetation.rock.boulder_angular",
    "vegetation.rock.boulder_crag_3m",
    "vegetation.rock.boulder_hillock",
    "vegetation.rock.boulder_sandstone",
    "vegetation.rock.boulder_twin",
    "vegetation.rock.stone_cluster",
    "vegetation.rock.rubble_pile",
]
CACTI_GRASS = [
    "vegetation.cactus.thor_cluster",
    "vegetation.cactus.prickly_cluster",
    "vegetation.cactus.barrel_cluster",
    "vegetation.agave.large",
    "vegetation.grass.dry_med",
    "vegetation.grass.tall_wild",
]
STREET_LIGHTS = [
    "lights.post.sodium.classic.a",
    "lights.post.sodium.curved.a",
    "lights.post.cobra.led3k.a",
    "lights.post.heritage.lantern.hex.a",
    "lights.post.solar.rural.a",
]
HERITAGE_LIGHTS = [
    "lights.post.heritage.chhatri.a",
    "lights.post.heritage.jalmahal.a",
    "lights.post.heritage.lantern.double.a",
    "lights.post.sodium.bazaar.a",
]
VEHICLES_TOWN = [
    "vehicles.auto.cng.green.a",
    "vehicles.auto.cng.dusty.a",
    "vehicles.scooter.activa.a",
    "vehicles.moto.splendor.a",
    "vehicles.moto.enfield.classic.a",
    "vehicles.car.hatch.small.a",
    "vehicles.car.sedan.compact.a",
    "vehicles.erickshaw.canopy.a",
]
VEHICLES_HIGHWAY = [
    "vehicles.truck.goods.7m.a",
    "vehicles.truck.goods.dusty.a",
    "vehicles.pickup.large.tarp.a",
    "vehicles.car.suv.midsize.a",
    "vehicles.bus.city.jaipur.a",
    "vehicles.auto.cargo.tarp.a",
    "vehicles.moto.commuter.125.a",
    "vehicles.car.muv.innova.a",
]
BAZAAR_PROPS = [
    "market.cart.chai.tapri.a",
    "market.cart.thela.fruit.a",
    "market.cart.thela.veg.a",
    "market.cart.sugarcane.a",
    "street.bench.stone.slab.a",
    "street.bench.concrete.twin.a",
    "street.utility.pyau.a",
    "street.utility.handpump.a",
    "street.waste.twinbin.a",
]


def load_bboxes():
    idx = json.load(open("public/assets/objects/index.json"))["objects"]
    out = {}
    for rid, info in idx.items():
        if isinstance(info, dict) and "bbox" in info:
            bb = info["bbox"]
            out[rid] = (float(bb[0]), float(bb[1]), float(bb[2]))
    return out


def chunk_origin(ch):
    cx, cz = map(int, ch[1:].split("_"))
    return -4000.0 + cx * 400.0, -4000.0 + cz * 400.0


def placement_aabb(pl, bboxes):
    ref = pl["ref"]
    bx, by, bz = bboxes.get(ref, (1.0, 1.0, 1.0))
    sc = pl.get("scale", 1.0)
    if isinstance(sc, (list, tuple)):
        sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
    else:
        sx = sy = sz = float(sc)
    rot = float(pl.get("rotY", 0.0))
    c, s = abs(math.cos(rot)), abs(math.sin(rot))
    hx = 0.5 * (bx * sx * c + bz * sz * s)
    hz = 0.5 * (bx * sx * s + bz * sz * c)
    x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
    return (x - hx, x + hx, y, y + by * sy, z - hz, z + hz)


def aabb_overlap(a, b, pad=0.0):
    return (
        (a[0] - pad) < b[1] and (a[1] + pad) > b[0]
        and (a[2] - pad) < b[3] and (a[3] + pad) > b[2]
        and (a[4] - pad) < b[5] and (a[5] + pad) > b[4]
    )


class SpatialGrid:
    def __init__(self, cell=12.0):
        self.cell = cell
        self.buckets = {}

    def _keys(self, box):
        c = self.cell
        x0, x1 = int(math.floor(box[0] / c)), int(math.floor(box[1] / c))
        z0, z1 = int(math.floor(box[4] / c)), int(math.floor(box[5] / c))
        for ix in range(x0, x1 + 1):
            for iz in range(z0, z1 + 1):
                yield (ix, iz)

    def add(self, idx_id, box):
        for k in self._keys(box):
            self.buckets.setdefault(k, []).append((idx_id, box))

    def remove(self, idx_id, box):
        for k in self._keys(box):
            arr = self.buckets.get(k)
            if arr:
                self.buckets[k] = [(i, b) for i, b in arr if i != idx_id]

    def collides(self, box, skip_id=None, pad=0.05):
        seen = set()
        for k in self._keys((box[0] - pad, box[1] + pad, box[2], box[3], box[4] - pad, box[5] + pad)):
            for i, b in self.buckets.get(k, ()):
                if i == skip_id or i in seen:
                    continue
                seen.add(i)
                if aabb_overlap(box, b, pad=pad):
                    return True
        return False


def dual_safe_y(hf, x, z):
    """Return (lo, hi, target) where y in [lo, hi] satisfies BOTH qa_zones G3b and grade_w4 root."""
    t = hf.height(x, z)
    g = hf.ground(x, z)
    lo = max(t - 0.015, g - 0.115)
    hi = min(t + 0.295, g + 0.175)
    if lo <= hi:
        target = min(max(g + 0.01, lo), hi)
        return lo, hi, round(target, 3)
    return lo, hi, None


def nearest_grid_vertex(x, z):
    # Chunk origin is multiple of 400; 51-grid step = 8.0m
    vx = round((x + 4000.0) / 8.0) * 8.0 - 4000.0
    vz = round((z + 4000.0) / 8.0) * 8.0 - 4000.0
    return vx, vz


def main():
    hf = Heightfield()
    meta = load_catalog_meta()
    bboxes = load_bboxes()

    # Load all 39 chunks into memory
    chunks_data = {}
    for zone, ch in ALL_CHUNKS:
        path = f"public/world/part2/{zone}/chunks/{ch}.json"
        chunks_data[ch] = json.load(open(path))

    # Build a single unified SpatialGrid across all 39 chunks so cross-chunk boundary checks are exact
    grid = SpatialGrid(cell=12.0)
    box_map = {}
    for zone, ch in ALL_CHUNKS:
        for i, pl in enumerate(chunks_data[ch]["placements"]):
            uid = (ch, i)
            b = placement_aabb(pl, bboxes)
            box_map[uid] = b
            grid.add(uid, b)

    # =========================================================================
    # STAGE 1: Crush root burial & float across all 39 chunks
    # =========================================================================
    settled_y = 0
    nudged_xy = 0
    skipped_stacked = 0
    unresolved = 0

    for zone, ch in ALL_CHUNKS:
        x0, z0 = chunk_origin(ch)
        pls = chunks_data[ch]["placements"]
        for i, pl in enumerate(pls):
            ref = pl["ref"]
            is_road = meta.get(ref, (ref.startswith(("roads.seg.", "roads.curve.", "roads.junc.")), 0, 0, 0))[0]
            if is_road:
                continue
            x, y, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
            g = hf.ground(x, z)
            d = y - g
            if d > 1.2 or (ROOT_LOW <= d <= HIGH):
                continue

            t = hf.height(x, z)
            if ref.startswith(STACKED_PREFIXES) or (y - t > 0.85):
                skipped_stacked += 1
                continue

            uid = (ch, i)
            old_box = box_map[uid]
            lo, hi, target_y = dual_safe_y(hf, x, z)

            if target_y is not None:
                cand_pl = dict(pl, pos=[round(x, 3), target_y, round(z, 3)])
                cand_box = placement_aabb(cand_pl, bboxes)
                if not grid.collides(cand_box, skip_id=uid, pad=0.04):
                    grid.remove(uid, old_box)
                    pl["pos"][1] = target_y
                    box_map[uid] = cand_box
                    grid.add(uid, cand_box)
                    settled_y += 1
                    continue

            # Steep slope or vertical collision: try nudging non-building props toward nearest 8m vertex
            src = pl.get("src", "")
            if not src.startswith("b"):
                vx, vz = nearest_grid_vertex(x, z)
                fixed = False
                # Try interpolating toward (vx, vz) and small radial offsets around (vx, vz)
                cands = []
                for frac in (0.35, 0.65, 1.0):
                    cands.append((x + (vx - x) * frac, z + (vz - z) * frac))
                for r in (0.8, 1.6, 2.5, 3.5):
                    for ang_i in range(8):
                        ang = ang_i * (math.pi / 4.0)
                        cands.append((vx + r * math.cos(ang), vz + r * math.sin(ang)))
                for nx, nz in cands:
                    if not (x0 + 1.5 <= nx <= x0 + 398.5 and z0 + 1.5 <= nz <= z0 + 398.5):
                        continue
                    _, _, ty = dual_safe_y(hf, nx, nz)
                    if ty is None:
                        continue
                    cand_pl = dict(pl, pos=[round(nx, 3), ty, round(nz, 3)])
                    cand_box = placement_aabb(cand_pl, bboxes)
                    if not grid.collides(cand_box, skip_id=uid, pad=0.06):
                        grid.remove(uid, old_box)
                        pl["pos"] = [round(nx, 3), ty, round(nz, 3)]
                        box_map[uid] = cand_box
                        grid.add(uid, cand_box)
                        nudged_xy += 1
                        fixed = True
                        break
                if fixed:
                    continue

            unresolved += 1

    print(f"Stage 1 Root Fix: settled_y={settled_y}, nudged_xy={nudged_xy}, skipped_stacked={skipped_stacked}, unresolved={unresolved}")

    # =========================================================================
    # STAGE 2: Deploy 4 New Hero Recipes & Transform Sparse Chunks
    # =========================================================================
    rng = random.Random(20260504)
    added_by_chunk = {}
    uid_counter = 1000000

    def try_place(ch, ref, x, z, rotY, scale, variant, why, pad=0.35):
        nonlocal uid_counter
        x0, z0 = chunk_origin(ch)
        if not (x0 + 4.0 <= x <= x0 + 396.0 and z0 + 4.0 <= z <= z0 + 396.0):
            return False
        _, _, ty = dual_safe_y(hf, x, z)
        if ty is None:
            # snap slightly toward nearest 8m vertex
            vx, vz = nearest_grid_vertex(x, z)
            x, z = x + (vx - x) * 0.75, z + (vz - z) * 0.75
            if not (x0 + 4.0 <= x <= x0 + 396.0 and z0 + 4.0 <= z <= z0 + 396.0):
                return False
            _, _, ty = dual_safe_y(hf, x, z)
            if ty is None:
                return False
        pl = {
            "ref": ref,
            "pos": [round(x, 3), ty, round(z, 3)],
            "rotY": round(rotY, 3),
            "scale": round(scale, 3),
            "variant": variant,
            "src": "new",
            "why": why,
        }
        b = placement_aabb(pl, bboxes)
        if grid.collides(b, pad=pad):
            return False
        uid_counter += 1
        uid = ("new", uid_counter)
        grid.add(uid, b)
        chunks_data[ch]["placements"].append(pl)
        added_by_chunk[ch] = added_by_chunk.get(ch, 0) + 1
        return True

    def get_road_anchors(ch):
        pts = []
        for pl in chunks_data[ch]["placements"]:
            if pl["ref"].startswith(("roads.seg.", "roads.curve.")):
                pts.append((float(pl["pos"][0]), float(pl["pos"][2]), float(pl.get("rotY", 0.0))))
        return pts

    # --- 2A: Deploy the 4 NEW Pass 3 handmade_p5w4 hero recipes ---
    hero_stats = {
        "jal_mahal_ghat_lamp": 0,
        "chai_tapri_kiosk": 0,
        "amber_stepped_bastion": 0,
        "agra_road_dhaba_sign": 0,
    }

    # 1) Jal Mahal Paal Sandstone Ghat Lamp along z04 waterfront chunks (c14_2, c15_2, c16_2)
    for ch, area_name in (
        ("c14_2", "Amer Road lakeside promenade"),
        ("c15_2", "Jal Mahal eastern paal embankment"),
        ("c16_2", "Kanak Vrindavan shore terrace"),
    ):
        rds = get_road_anchors(ch)
        rng.shuffle(rds)
        placed = 0
        for rx, rz, rot in rds:
            if placed >= 5:
                break
            # Place 5.5m off road centerline
            nx = rx + math.cos(rot) * 5.8
            nz = rz - math.sin(rot) * 5.8
            why = f"P5W4 carved sandstone ghat lamp #{placed+1} illuminating {area_name} ({ch} @ {int(nx)},{int(nz)})"
            if try_place(ch, "handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a", nx, nz, rot, rng.uniform(0.95, 1.05), placed % 3, why, pad=0.6):
                placed += 1
                hero_stats["jal_mahal_ghat_lamp"] += 1

    # 2) Jaipur Roadside Chai Tapri Kiosk along bazaars & road settlements in z04 & z05
    chai_chunks = [
        ("c14_2", "Amer Road bazaar frontage"),
        ("c15_2", "Jal Mahal visitor strip"),
        ("c16_2", "Kanak Ghati tea turnout"),
        ("c16_1", "Kunda foothill junction"),
        ("c18_0", "Kunda village road edge"),
        ("c17_4", "Agra Road northern commuter stop"),
        ("c17_5", "Galta valley roadside turnout"),
        ("c17_7", "Ghat Ki Guni approach bazaar"),
        ("c18_8", "Agra Road hillside market strip"),
        ("c19_4", "SH-55 eastern corridor halt"),
    ]
    for ch, area_name in chai_chunks:
        rds = get_road_anchors(ch)
        rng.shuffle(rds)
        placed = 0
        for rx, rz, rot in rds:
            if placed >= 2:
                break
            side = 1 if (placed % 2 == 0) else -1
            nx = rx + math.cos(rot) * 6.8 * side
            nz = rz - math.sin(rot) * 6.8 * side
            why = f"P5W4 roadside chai tapri kiosk #{placed+1} serving {area_name} ({ch} @ {int(nx)},{int(nz)})"
            if try_place(ch, "handmade_p5w4.bazaar.chai_tapri_kiosk.a", nx, nz, rot + (0.0 if side > 0 else math.pi), rng.uniform(0.94, 1.06), placed % 3, why, pad=0.8):
                placed += 1
                hero_stats["chai_tapri_kiosk"] += 1

    # 3) Amber & Amagarh Stepped Hilltop Watch-Bastion on high Aravalli ridges
    bastion_chunks = [
        ("c15_0", "Amber Fort eastern rampart spur", 95.0),
        ("c16_0", "Jaigarh-Amber ridge crest", 105.0),
        ("c17_0", "Northeast Aravalli high ridge", 110.0),
        ("c17_6", "Amagarh northern watch ridge", 95.0),
        ("c18_9", "Galta southern hill overlook", 100.0),
        ("c19_9", "Sisodia-Amagarh summit promontory", 125.0),
        ("c19_8", "Eastern Aravalli watchpoint", 130.0),
    ]
    for ch, area_name, min_elev in bastion_chunks:
        x0, z0 = chunk_origin(ch)
        # Find highest local 8m grid vertices in chunk
        peaks = []
        for gx in range(32, 368, 24):
            for gz in range(32, 368, 24):
                wx, wz = x0 + gx, z0 + gz
                h = hf.height(wx, wz)
                if h >= min_elev:
                    peaks.append((h, wx, wz))
        peaks.sort(reverse=True)
        placed = 0
        used_pts = []
        for h, wx, wz in peaks:
            if placed >= 2:
                break
            if any(math.hypot(wx - ux, wz - uz) < 95.0 for ux, uz in used_pts):
                continue
            why = f"P5W4 stepped quartzite hilltop bastion #{placed+1} crowning {area_name} at {int(h)}m ({ch} @ {int(wx)},{int(wz)})"
            if try_place(ch, "handmade_p5w4.fort.amber_stepped_bastion.a", wx, wz, rng.uniform(0, math.tau), rng.uniform(0.95, 1.08), placed % 3, why, pad=1.2):
                placed += 1
                used_pts.append((wx, wz))
                hero_stats["amber_stepped_bastion"] += 1

    # 4) Agra Road & SH-55 Illuminated Dhaba Highway Gantry Sign
    dhaba_sign_chunks = [
        ("c17_4", "Agra Road northern highway frontage"),
        ("c17_5", "Galta highway turnout"),
        ("c17_7", "Ghat Ki Guni approach"),
        ("c17_8", "NH-21 Agra Road corridor"),
        ("c17_9", "Sisodia highway junction"),
        ("c18_8", "Agra Road hillside dhaba strip"),
        ("c19_3", "SH-55 northern highway entry"),
        ("c19_4", "SH-55 eastern dhaba cluster"),
        ("c18_0", "Kunda highway approach"),
    ]
    for ch, area_name in dhaba_sign_chunks:
        rds = get_road_anchors(ch)
        rng.shuffle(rds)
        placed = 0
        for rx, rz, rot in rds:
            if placed >= 2:
                break
            side = 1 if (placed % 2 == 0) else -1
            nx = rx + math.cos(rot) * 7.5 * side
            nz = rz - math.sin(rot) * 7.5 * side
            why = f"P5W4 illuminated highway dhaba gantry sign #{placed+1} along {area_name} ({ch} @ {int(nx)},{int(nz)})"
            if try_place(ch, "handmade_p5w4.highway.agra_road_dhaba_sign.a", nx, nz, rot, rng.uniform(0.94, 1.06), placed % 3, why, pad=0.9):
                placed += 1
                hero_stats["agra_road_dhaba_sign"] += 1

    print(f"Stage 2A New Hero Recipes Placed: {hero_stats}")

    # --- 2B: Transform Ultra-Sparse z05 & Foothill z04 Chunks ---
    # Target minimum densities so NO chunk feels barren
    sparse_targets = {
        # z05 ultra-sparse chunks
        "c17_6": ("Amagarh northern hillslope", 270, True),
        "c17_5": ("Galta northern valley & approach", 270, True),
        "c17_3": ("Eastern foothill scrub & village lane", 285, True),
        "c19_9": ("Amagarh-Sisodia upper ridge", 310, False),
        "c18_9": ("Galta southern ridge & shrines", 320, False),
        "c18_8": ("Agra Road hillside settlement", 345, True),
        "c17_4": ("Agra Road northern commuter corridor", 355, True),
        "c19_8": ("Eastern Aravalli escarpment", 325, False),
        # z04 foothill / waterfront chunks
        "c18_0": ("Kunda foothill plain", 420, True),
        "c16_2": ("Kanak Vrindavan & Jal Mahal east shore", 435, True),
        "c16_1": ("Amber valley foothill terrace", 420, True),
        "c15_1": ("Amber eastern valley slope", 435, True),
    }

    for ch, (label, target_total, has_road_focus) in sparse_targets.items():
        cur = len(chunks_data[ch]["placements"])
        need = max(0, target_total - cur)
        if need == 0:
            continue
        x0, z0 = chunk_origin(ch)
        rds = get_road_anchors(ch)

        # 1) Road-corridor lighting, parked vehicles, and street life
        if has_road_focus and rds:
            rng.shuffle(rds)
            light_budget = min(14, max(4, need // 12))
            veh_budget = min(12, max(4, need // 14))
            prop_budget = min(10, max(3, need // 16))
            is_z04 = CHUNK_TO_ZONE[ch] == "z04"
            light_pool = HERITAGE_LIGHTS if ch in ("c16_2", "c15_1") else STREET_LIGHTS
            veh_pool = VEHICLES_TOWN if is_z04 else VEHICLES_HIGHWAY

            # Lights
            lp = 0
            for idx_r, (rx, rz, rot) in enumerate(rds):
                if lp >= light_budget:
                    break
                side = 1 if (idx_r % 2 == 0) else -1
                nx = rx + math.cos(rot) * 5.2 * side
                nz = rz - math.sin(rot) * 5.2 * side
                ref = light_pool[lp % len(light_pool)]
                why = f"Warm corridor streetlamp L{lp+1} lighting {label} roadway ({ch} @ {int(nx)},{int(nz)})"
                if try_place(ch, ref, nx, nz, rot, rng.uniform(0.95, 1.05), lp % 4, why, pad=0.5):
                    lp += 1

            # Parked Jaipur vehicles along road shoulders
            vp = 0
            for idx_r, (rx, rz, rot) in enumerate(rds[1:]):
                if vp >= veh_budget:
                    break
                side = -1 if (idx_r % 2 == 0) else 1
                nx = rx + math.cos(rot) * 5.6 * side
                nz = rz - math.sin(rot) * 5.6 * side
                ref = veh_pool[vp % len(veh_pool)]
                why = f"Parked local vehicle V{vp+1} along {label} verge ({ch} @ {int(nx)},{int(nz)})"
                if try_place(ch, ref, nx, nz, rot + (0.0 if side > 0 else math.pi), rng.uniform(0.96, 1.04), vp % 4, why, pad=0.7):
                    vp += 1

            # Bazaar / street furniture props
            pp = 0
            for idx_r, (rx, rz, rot) in enumerate(rds[2:]):
                if pp >= prop_budget:
                    break
                side = 1 if (idx_r % 2 == 0) else -1
                nx = rx + math.cos(rot) * 6.4 * side
                nz = rz - math.sin(rot) * 6.4 * side
                ref = BAZAAR_PROPS[pp % len(BAZAAR_PROPS)]
                why = f"Street life fixture S{pp+1} grounding {label} verge ({ch} @ {int(nx)},{int(nz)})"
                if try_place(ch, ref, nx, nz, rot + rng.uniform(-0.3, 0.3), rng.uniform(0.94, 1.06), pp % 3, why, pad=0.6):
                    pp += 1

        # 2) Elevation-stratified Aravalli woodland, boulders, scrub & hill shrines
        # Fill remaining need using clustered natural groves centered on 8m grid vertices
        remaining = max(0, target_total - len(chunks_data[ch]["placements"]))
        attempts = 0
        placed_eco = 0
        last_ref = None
        # Generate natural grove centers
        grove_centers = [
            (x0 + rng.uniform(24, 376), z0 + rng.uniform(24, 376))
            for _ in range(max(12, remaining // 6))
        ]

        while placed_eco < remaining and attempts < remaining * 12:
            attempts += 1
            gcx, gcz = grove_centers[attempts % len(grove_centers)]
            wx = gcx + rng.gauss(0, 22.0)
            wz = gcz + rng.gauss(0, 22.0)
            # Snap close to 8m grid vertex so steep slopes still settle cleanly
            vx, vz = nearest_grid_vertex(wx, wz)
            wx = wx * 0.35 + vx * 0.65
            wz = wz * 0.35 + vz * 0.65
            if not (x0 + 8.0 <= wx <= x0 + 392.0 and z0 + 8.0 <= wz <= z0 + 392.0):
                continue

            elev = hf.height(wx, wz)
            roll = rng.random()
            if elev < 45.0:
                if roll < 0.45:
                    pool, kind = VALLEY_TREES, "valley shade tree"
                elif roll < 0.75:
                    pool, kind = BUSHES, "foothill shrub"
                elif roll < 0.90:
                    pool, kind = ROCKS, "foothill outcrop"
                else:
                    pool, kind = CACTI_GRASS, "verge clump"
            elif elev < 95.0:
                if roll < 0.36:
                    pool, kind = SLOPE_TREES, "Aravalli slope tree"
                elif roll < 0.64:
                    pool, kind = ROCKS, "quartzite boulder"
                elif roll < 0.86:
                    pool, kind = BUSHES, "hillside scrub"
                else:
                    pool, kind = CACTI_GRASS, "arid cactus cluster"
            else:
                if roll < 0.40:
                    pool, kind = ROCKS, "ridge quartzite crag"
                elif roll < 0.68:
                    pool, kind = SLOPE_TREES, "windswept ridge kikar"
                elif roll < 0.88:
                    pool, kind = BUSHES, "summit scrub"
                else:
                    pool, kind = CACTI_GRASS, "high-ridge agave"

            ref = pool[(placed_eco + attempts) % len(pool)]
            if ref == last_ref:
                ref = pool[(placed_eco + attempts + 1) % len(pool)]

            why = f"Aravalli {kind} #{placed_eco+1} at {int(elev)}m on {label} ({ch} @ {int(wx)},{int(wz)})"
            if try_place(ch, ref, wx, wz, rng.uniform(0, math.tau), rng.uniform(0.88, 1.12), (placed_eco + attempts) % 4, why, pad=0.45):
                placed_eco += 1
                last_ref = ref

    # Save all modified chunks
    for zone, ch in ALL_CHUNKS:
        path = f"public/world/part2/{zone}/chunks/{ch}.json"
        with open(path, "w") as f:
            json.dump(chunks_data[ch], f, separators=(",", ":"))

    total_added = sum(added_by_chunk.values())
    print(f"Stage 2B Total Added across sparse chunks & hero corridors: {total_added}")
    for ch, cnt in sorted(added_by_chunk.items(), key=lambda kv: -kv[1]):
        print(f"  {ch} ({CHUNK_TO_ZONE[ch]}): +{cnt} -> now {len(chunks_data[ch]['placements'])}")


if __name__ == "__main__":
    main()
