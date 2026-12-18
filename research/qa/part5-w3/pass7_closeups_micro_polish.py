#!/usr/bin/env python3
"""
Pass 7 — Final Closeup, Micro-Detail & Courtyard Framing Overhaul
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Upgrades all 10 Part-4 closeup cameras (`z03_d01..d04`, `z07_d01..d06`) based on native-vision audit:
  1. z03_d01_market_dungar (c10_0): forest bald grey hillside behind Dungar ridge road + shade trees & lantern.
  2. z03_d02_market_toll (c13_0): dress empty toll plaza flanks with Jaipur veranda blocks, stalls & forest bald hills.
  3. z03_d03_kitchen_palace (c11_1): remove awkward bathroom pedestal sink/bowl on lawn; enclose Subhat Niwas terrace
     with continuous sandstone arcade, chhatri lamps, Mughal flowerbeds & tall Ashoka/Amaltas trees.
  4. z03_d04_micro_foundry (c11_0): enclose empty left/back Topkhana foundry terrace with sandstone fort ramparts,
     cannonball racks, braziers, heritage lanterns & Aravalli trees peeking over walls.
  5. z07_d01_market_valley (c12_3): frame sparse Indrapuri chai chowk with Jaipur veranda shopfronts, shade trees,
     sandstone flowerbeds, heritage lanterns & companion market carts.
  6. z07_d02_market_amer (c13_4): remove lone mid-plaza vertical pink wall panel; frame entire Amer Road market square
     behind fruit/bangle carts with terracotta veranda shopfronts, bamboo stalls, Gulmohar/Amaltas trees & lamps.
  7. z07_d03_kitchen_c10_4 (c10_4): transform completely barren grey hilltop plateau & ridge SE of camera into a lush
     Aravalli hilltop heritage chhatri terrace, sandstone parapet, water-matka rest point & 35+ Aravalli trees.
  8. z07_d04_kitchen_khazana & z07_d05_micro_khazana (c12_4): remove scattered indoor clutter/floating props on open grass
     (folding screens, cane chair, diwan, floating fixture bundles, oversized pot); frame courtyard with Mughal flowerbeds,
     carved sandstone benches, heritage arcade & flowering perimeter trees.
  9. z07_d06_micro_amer_shop (c13_3): remove floating awning & lone mid-plaza drip pole; frame Amer Road commercial
     square with terracotta veranda shopfronts, tea/fruit stalls, avenue trees & forest bald right hillside.

100% idempotent (strips prior `[P5W3-P7]` tagged placements before rebuilding).
"""
import json
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade_w3 import Heightfield

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
Z03_CHUNKS = {f"c{cx}_{cz}" for cx in range(10, 14) for cz in range(0, 3)}
Z07_CHUNKS = {f"c{cx}_{cz}" for cx in range(10, 14) for cz in range(3, 5)}
OWNED_CHUNKS = Z03_CHUNKS | Z07_CHUNKS

JAIVANA_CENTER = (540.0, -3940.0)
JAIVANA_BUFFER_M = 16.0
P7_TAG = "[P5W3-P7] "

with open(os.path.join(REPO, "public", "world", "manifest.json")) as _mf:
    _man = json.load(_mf)
HM = Heightfield(
    Path(os.path.join(REPO, "public", "world", "heightmap.bin")),
    int(_man["heightmap"]["res"]),
    float(_man["sizeM"]),
)

with open(os.path.join(REPO, "public", "assets", "objects", "index.json")) as f:
    CATALOG = json.load(f)["objects"]

TREE_REFS = [
    "vegetation.tree.kikar.mature_wide",
    "vegetation.tree.neem.gnarled",
    "vegetation.tree.amaltas.boulevard",
    "vegetation.tree.gulmohar.boulevard_hero",
]
ROCK_REFS = [
    "vegetation.rock.boulder_large_aravalli",
    "vegetation.rock.boulder_crag_3m",
]


def chunk_for(x: float, z: float) -> str:
    cx = math.floor((x + 4000.0) / 400.0)
    cz = math.floor((z + 4000.0) / 400.0)
    return f"c{cx}_{cz}"


def zone_for_chunk(ch: str) -> str:
    if ch in Z03_CHUNKS:
        return "z03"
    if ch in Z07_CHUNKS:
        return "z07"
    raise ValueError(f"Chunk {ch} is OUTSIDE W3 territory!")


def aabb_of(ref: str, pos, rotY: float, scale):
    bbox = CATALOG.get(ref, {}).get("bbox", [1.0, 1.0, 1.0])
    if isinstance(scale, (list, tuple)):
        sx, sy, sz = float(scale[0]), float(scale[1]), float(scale[2])
    else:
        sx = sy = sz = float(scale or 1.0)
    w, h, d = bbox[0] * sx, bbox[1] * sy, bbox[2] * sz
    rad = math.radians(rotY or 0.0)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    hx = 0.5 * (w * c + d * s)
    hz = 0.5 * (w * s + d * c)
    x, y, z = pos
    return (x - hx, x + hx, y, y + h, z - hz, z + hz)


def boxes_overlap(a, b, pad: float = 0.08) -> bool:
    return (
        a[0] < b[1] + pad and a[1] + pad > b[0] and
        a[2] < b[3] + 0.02 and a[3] + 0.02 > b[2] and
        a[4] < b[5] + pad and a[5] + pad > b[4]
    )


def safe_ground_y(x: float, z: float) -> float:
    h_raw = HM.height(x, z)
    h_grd = HM.ground(x, z)
    y = max(h_raw + 0.01, min(h_grd + 0.01, h_raw + 0.26))
    return round(y, 3)


def is_road_ref(ref: str) -> bool:
    return ref.startswith("roads.")


class Pass7Builder:
    def __init__(self):
        self.chunks = {}
        self.boxes = {}
        self.road_boxes = {}
        self.added = 0
        self.skipped = 0
        self.removed = 0
        self._load_all()

    def _load_all(self):
        for ch in sorted(OWNED_CHUNKS):
            z = zone_for_chunk(ch)
            path = os.path.join(REPO, "public", "world", "part2", z, "chunks", f"{ch}.json")
            with open(path) as f:
                data = json.load(f)
            kept = []
            for p in data.get("placements", []):
                if p.get("why", "").startswith(P7_TAG):
                    continue
                if self._should_remove(ch, p):
                    self.removed += 1
                    continue
                kept.append(p)
            data["placements"] = kept
            self.chunks[ch] = (path, data)
            self.boxes[ch] = []
            self.road_boxes[ch] = []
            for p in kept:
                b = aabb_of(p["ref"], p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0))
                self.boxes[ch].append((p["ref"], b))
                if is_road_ref(p["ref"]):
                    self.road_boxes[ch].append(b)

    def _should_remove(self, ch: str, p: dict) -> bool:
        ref = p.get("ref", "")
        x, y, z = p.get("pos", [0.0, 0.0, 0.0])
        # z03_d03: remove modern porcelain bathroom sink & wash bowl on open palace grass
        if ch == "c11_1" and 638.0 <= x <= 642.0 and -3557.0 <= z <= -3552.0:
            if ref in ("kitchen_bath.bath.basin_pedestal_aged.a", "kitchen_bath.bath.basin_counter_bowl.a"):
                return True
        # z07_d02: remove lone disconnected vertical pink wall panel standing in empty square
        if ch == "c13_4" and 1467.0 <= x <= 1472.0 and -2292.0 <= z <= -2287.0:
            if ref == "walls_gates.wall.pink_fresh.h250_w3":
                return True
        # z07_d04 & z07_d05: remove scattered indoor furniture & floating fixture bundles on Khazana lawn
        if ch == "c12_4" and 1030.0 <= x <= 1040.0 and -2127.0 <= z <= -2118.0:
            if ref in (
                "furniture.screen.jaali.3panel",
                "furniture.chair.cane_antique_verandah",
                "furniture.diwan.cane_heritage",
                "micro_details.bundle.bazaar_entrance_fixtures.a",
                "micro_details.bundle.chulha_kitchen_wall.a",
                "vegetation.potted.areca_ceramic",
            ):
                return True
        # z07_d06: remove floating awning detached from wall & lone mid-plaza AC drip pole
        if ch == "c13_3" and 1454.0 <= x <= 1460.0 and -2660.0 <= z <= -2651.0:
            if ref in (
                "soft_cloth.awning.striped_shop_300.a",
                "micro_details.bundle.leaking_ac.a",
            ):
                return True
        return False

    def _collides(self, ch: str, ref: str, b, check_roads: bool = True) -> bool:
        if check_roads:
            for rch, rlist in self.road_boxes.items():
                for rb in rlist:
                    if boxes_overlap(b, rb, pad=0.7):
                        return True
        for och, blist in self.boxes.items():
            for oref, ob in blist:
                if is_road_ref(oref):
                    continue
                if boxes_overlap(b, ob, pad=0.14):
                    return True
        return False

    def add(self, ref: str, x: float, z: float, rotY: float = 0.0, scale: float = 1.0,
            variant: str = "default", why: str = "", y_override=None, check_roads: bool = True) -> bool:
        if ref not in CATALOG:
            print(f"WARN: unknown ref {ref}")
            return False
        ch = chunk_for(x, z)
        if ch not in OWNED_CHUNKS:
            return False
        if math.hypot(x - JAIVANA_CENTER[0], z - JAIVANA_CENTER[1]) < JAIVANA_BUFFER_M:
            return False
        scale = max(0.88, min(1.14, float(scale)))
        y = safe_ground_y(x, z) if y_override is None else round(float(y_override), 3)
        pos = [round(x, 3), y, round(z, 3)]
        b = aabb_of(ref, pos, rotY, scale)
        if self._collides(ch, ref, b, check_roads=check_roads):
            self.skipped += 1
            return False
        if not hasattr(self, "_var_cache"):
            import glob as _glob
            self._var_cache = {}
            for _p in _glob.glob(os.path.join(REPO, "public", "assets", "objects", "catalog", "**", "*.json"), recursive=True):
                with open(_p) as _rf:
                    _d = json.load(_rf)
                if isinstance(_d, dict) and "id" in _d:
                    _v = _d.get("variants") or {}
                    self._var_cache[_d["id"]] = (
                        list(_v.keys()) if isinstance(_v, dict)
                        else [x["name"] for x in _v if isinstance(x, dict) and "name" in x]
                    ) or ["default"]
        valid_vars = self._var_cache.get(ref) or ["default"]
        if variant not in valid_vars:
            variant = valid_vars[self.added % len(valid_vars)]
        rec = {
            "ref": ref,
            "pos": pos,
            "rotY": round(float(rotY) % 360.0, 2),
            "scale": round(scale, 3),
            "variant": variant,
            "src": "new",
            "why": f"{P7_TAG}{why}",
        }
        self.chunks[ch][1]["placements"].append(rec)
        self.boxes[ch].append((ref, b))
        self.added += 1
        return True

    def forest_cone(self, seed: int, ox: float, oz: float, hdg_deg: float,
                    min_d: float, max_d: float, half_angle_deg: float,
                    n_trees: int, n_rocks: int, why_tree: str, why_rock: str,
                    include_gulmohar: bool = True):
        rng = random.Random(seed)
        trees = TREE_REFS if include_gulmohar else TREE_REFS[:3]
        for i in range(n_trees):
            d = rng.uniform(min_d, max_d)
            ang = math.radians(hdg_deg + rng.uniform(-half_angle_deg, half_angle_deg))
            tx = ox + math.sin(ang) * d
            tz = oz - math.cos(ang) * d
            ref = trees[i % len(trees)]
            self.add(ref, tx, tz, rotY=rng.uniform(0, 360),
                     scale=rng.uniform(0.92, 1.13), why=why_tree)
        for i in range(n_rocks):
            d = rng.uniform(min_d, max_d)
            ang = math.radians(hdg_deg + rng.uniform(-half_angle_deg, half_angle_deg))
            bx = ox + math.sin(ang) * d
            bz = oz - math.cos(ang) * d
            self.add(ROCK_REFS[i % len(ROCK_REFS)], bx, bz, rotY=rng.uniform(0, 360),
                     scale=rng.uniform(0.94, 1.13), why=why_rock)

    def save_all(self):
        for ch, (path, data) in self.chunks.items():
            with open(path, "w") as f:
                json.dump(data, f, indent=2)


def fix_1_z03_d01_dungar_market(wb: Pass7Builder):
    # z03_d01 (327,-3708) h=75 (fwd=+0.97,-0.26): dress chai stall + forest bald grey ridge hillside behind road
    wb.add("lights.post.heritage.chhatri.a", 334.8, -3710.8, rotY=75.0, scale=1.02,
           variant="buff_sandstone", why="Sandstone heritage lantern lighting Dungar ridge chai viewpoint")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 333.5, -3713.8, rotY=75.0, scale=1.0,
           why="Sandstone planter framing Dungar ridge chai stall")
    wb.add("vegetation.tree.amaltas.boulevard", 331.2, -3716.2, rotY=30.0, scale=1.02,
           why="Flowering golden Amaltas tree shading Dungar ridge chai stall")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 339.0, -3700.5, rotY=120.0, scale=1.04,
           why="Flowering Gulmohar canopy framing Dungar ridge bazaar turnout")
    # Blanket the visible bald grey hillside across the ridge road (x=348..485, z=-3770..-3665)
    wb.forest_cone(701, 327.0, -3708.0, 75.0, 26.0, 145.0, 28.0, 52, 16,
                   "Lush Aravalli woodland blanketing bald ridge hillside behind Dungar chai stall",
                   "Aravalli quartzite outcrop anchoring Jaigarh ridge hillside", include_gulmohar=True)


def fix_2_z03_d02_toll_market(wb: Pass7Builder):
    # z03_d02 (1492,-3726) h=35 (fwd=+0.57,-0.82): frame empty toll plaza flanks & forest bald left hills
    # Left/west edge of toll plaza with Jaipur terracotta veranda shopfronts & shade trees
    for i, (bx, bz, ry) in enumerate([
        (1484.5, -3739.0, 125.0),
        (1491.0, -3749.0, 125.0),
        (1497.5, -3759.5, 125.0),
    ]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=ry, scale=1.0,
               variant=var, why="Jaipur terracotta veranda shopfront framing Amer Road Ghati Toll plaza")
    wb.add("market.cart.bicycle.fruit.a", 1492.5, -3736.5, rotY=125.0, scale=1.02,
           why="Roadside seasonal fruit cart beside Amer Road Ghati Toll plaza")
    wb.add("lights.post.heritage.chhatri.a", 1495.5, -3736.0, rotY=35.0, scale=1.02,
           variant="buff_sandstone", why="Sandstone heritage lantern illuminating Amer Road Ghati Toll plaza")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1491.8, -3733.0, rotY=35.0, scale=1.0,
           why="Sandstone planter bordering Amer Road Ghati Toll plaza")
    # Forest bald left/north hills behind toll plaza
    wb.forest_cone(702, 1492.0, -3726.0, 22.0, 20.0, 115.0, 26.0, 42, 12,
                   "Aravalli hillside forest clothing bald slopes behind Amer Road Ghati Toll",
                   "Aravalli quartzite boulder on Amer Road Ghati Toll flank", include_gulmohar=True)
    wb.forest_cone(703, 1492.0, -3726.0, 52.0, 24.0, 95.0, 18.0, 24, 8,
                   "Aravalli avenue & hillside trees framing eastern approach of Ghati Toll",
                   "Aravalli boulder along Ghati Toll eastern embankment", include_gulmohar=True)


def fix_3_z03_d03_palace_courtyard(wb: Pass7Builder):
    # z03_d03 (636,-3554) h=90 (fwd=+1.0, 0.0): bathroom sink removed; dress royal terrace & enclose cliff void ahead
    wb.add("vegetation.planter.sandstone_pedestal", 640.2, -3554.4, rotY=90.0, scale=1.02,
           why="Carved Jaipur sandstone lotus planter replacing awkward courtyard basin in Subhat Niwas")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 644.8, -3551.8, rotY=90.0, scale=1.02,
           why="Symmetrical Mughal sandstone flowerbed lining Subhat Niwas royal courtyard")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 644.8, -3556.8, rotY=90.0, scale=1.02,
           why="Symmetrical Mughal sandstone flowerbed lining Subhat Niwas royal courtyard")
    wb.add("lights.post.heritage.chhatri.a", 648.5, -3550.5, rotY=90.0, scale=1.02,
           variant="buff_sandstone", why="Carved sandstone chhatri lantern framing Subhat Niwas terrace")
    wb.add("lights.post.heritage.chhatri.a", 648.5, -3557.8, rotY=90.0, scale=1.02,
           variant="buff_sandstone", why="Paired sandstone chhatri lantern framing Subhat Niwas terrace")
    # Enclose the empty eastern cliff/sky void directly ahead (x=652..662, z=-3566..-3542)
    for wz in (-3564.0, -3559.5, -3555.0, -3550.5, -3546.0):
        wb.add("heritage.fort.wall.section.b", 654.0, wz, rotY=90.0, scale=1.0,
               variant="buff_sandstone", why="Continuous Jaigarh sandstone rampart enclosing Subhat Niwas east terrace")
    wb.add("heritage.chhatri.baradari.a", 651.2, -3554.0, rotY=90.0, scale=0.96,
           variant="buff_sandstone", why="Open sandstone baradari pavilion anchoring Subhat Niwas eastern skyline")
    # Royal Ashoka & Amaltas trees rising behind the sandstone rampart
    for tx, tz, ref in [
        (658.5, -3560.5, "vegetation.tree.pruned.ashoka_tall"),
        (658.5, -3555.5, "vegetation.tree.pruned.ashoka_tall"),
        (658.5, -3550.0, "vegetation.tree.pruned.ashoka_tall"),
        (661.0, -3544.5, "vegetation.tree.amaltas.boulevard"),
        (661.0, -3564.5, "vegetation.tree.gulmohar.boulevard_hero"),
    ]:
        wb.add(ref, tx, tz, rotY=45.0, scale=1.06,
               why="Royal palace garden tree rising behind Subhat Niwas east rampart")


def fix_4_z03_d04_foundry_courtyard(wb: Pass7Builder):
    # z03_d04 (582,-3656) h=60 (fwd=+0.87,-0.50): enclose bare left/back Topkhana foundry terrace
    # Continuous sandstone rampart enclosing the northern/eastern foundry courtyard edge
    for wx, wz, ry in [
        (586.0, -3669.0, 0.0), (590.5, -3669.0, 0.0), (595.0, -3669.0, 0.0),
        (599.5, -3669.0, 0.0), (604.0, -3667.5, 45.0), (607.0, -3664.0, 90.0),
        (607.0, -3659.5, 90.0), (607.0, -3655.0, 90.0),
    ]:
        wb.add("heritage.fort.wall.section.b", wx, wz, rotY=ry, scale=1.0,
               variant="buff_sandstone", why="Jaigarh sandstone rampart enclosing Topkhana cannon foundry terrace")
    # Ordnance & ceremonial foundry detail along the terrace
    wb.add("handmade_p5w3.fort.cannonball_rack.a", 594.5, -3663.5, rotY=60.0, scale=1.02,
           why="Cast-iron cannonball ordnance rack lining Topkhana foundry courtyard")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 598.0, -3661.0, rotY=60.0, scale=1.04,
           why="Forged-iron fire brazier illuminating Topkhana foundry terrace")
    wb.add("lights.post.heritage.chhatri.a", 596.5, -3665.8, rotY=60.0, scale=1.02,
           variant="buff_sandstone", why="Sandstone heritage lantern lighting Topkhana foundry perimeter")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 601.5, -3664.0, rotY=60.0, scale=1.02,
           why="Sandstone planter softening Topkhana foundry courtyard edge")
    # Aravalli trees peeking above the rampart walls
    wb.forest_cone(704, 582.0, -3656.0, 56.0, 24.0, 68.0, 26.0, 26, 8,
                   "Aravalli Neem, Amaltas and Gulmohar trees peeking over Topkhana foundry ramparts",
                   "Aravalli boulder below Topkhana foundry rampart", include_gulmohar=True)


def fix_5_z07_d01_valley_market(wb: Pass7Builder):
    # z07_d01 (1148,-2478) h=85 (fwd=+1.0,-0.09): frame Indrapuri chai chowk with Jaipur verandas & shade trees
    for i, (bx, bz, ry) in enumerate([
        (1171.0, -2487.5, 265.0),
        (1172.0, -2474.5, 265.0),
        (1168.0, -2495.5, 175.0),
        (1182.0, -2482.0, 265.0),
    ]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=ry, scale=1.0,
               variant=var, why="Jaipur terracotta veranda shopfront framing Indrapuri valley chai chowk")
    wb.add("market.cart.bicycle.fruit.a", 1157.8, -2484.2, rotY=265.0, scale=1.02,
           why="Companion seasonal fruit cart livelying Indrapuri valley chai chowk")
    wb.add("lights.post.heritage.chhatri.a", 1156.5, -2474.8, rotY=85.0, scale=1.02,
           variant="buff_sandstone", why="Warm heritage sandstone lantern lighting Indrapuri chai chowk")
    wb.add("lights.post.heritage.chhatri.a", 1164.5, -2485.0, rotY=85.0, scale=1.02,
           variant="buff_sandstone", why="Paired heritage lantern lighting Indrapuri chai chowk")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1158.0, -2481.5, rotY=85.0, scale=1.0,
           why="Sandstone planter bordering Indrapuri chai chowk seating")
    wb.forest_cone(705, 1148.0, -2478.0, 85.0, 14.0, 62.0, 30.0, 24, 6,
                   "Flowering Gulmohar, Amaltas and Neem shade trees framing Indrapuri chai chowk",
                   "Aravalli stone outcrop bordering Indrapuri valley square", include_gulmohar=True)


def fix_6_z07_d02_amer_market(wb: Pass7Builder):
    # z07_d02 (1454,-2290) h=95 (fwd=+1.0,+0.09): lone pink wall removed; frame Amer Road market square
    for i, (bx, bz, ry) in enumerate([
        (1474.0, -2296.5, 275.0),
        (1473.0, -2283.5, 275.0),
        (1472.0, -2271.5, 275.0),
        (1485.0, -2291.0, 275.0),
        (1484.0, -2278.5, 275.0),
    ]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=ry, scale=1.02,
               variant=var, why="Jaipur terracotta veranda shopfront framing Amer Road Parasrampuri bazaar square")
    wb.add("market.struct.bamboo.stall.a", 1465.5, -2294.5, rotY=275.0, scale=1.02,
           why="Shaded bamboo bazaar stall anchoring Amer Road market square")
    wb.add("market.cart.chai.tapri.a", 1465.5, -2282.5, rotY=275.0, scale=1.02,
           why="Masala chai tapri flanking fruit and bangle carts on Amer Road square")
    wb.add("lights.post.heritage.chhatri.a", 1463.5, -2292.5, rotY=95.0, scale=1.02,
           variant="buff_sandstone", why="Sandstone heritage lantern illuminating Amer Road market square")
    wb.add("lights.post.heritage.chhatri.a", 1463.5, -2285.0, rotY=95.0, scale=1.02,
           variant="buff_sandstone", why="Paired heritage lantern illuminating Amer Road market square")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1466.5, -2288.8, rotY=95.0, scale=1.02,
           why="Sandstone flowerbed anchoring center of Amer Road market square")
    wb.forest_cone(706, 1454.0, -2290.0, 95.0, 14.0, 68.0, 32.0, 26, 6,
                   "Lush Gulmohar, Amaltas and Neem avenue trees framing Amer Road bazaar square",
                   "Aravalli landscaping boulder bordering Amer Road bazaar square", include_gulmohar=True)


def fix_7_z07_d03_hilltop_shrine_grove(wb: Pass7Builder):
    # z07_d03 (255.0,-2335.2) h=128 (fwd=+0.79,+0.62): transform barren grey plateau & ridge into hilltop chhatri grove
    fx, fz = math.sin(math.radians(128.0)), -math.cos(math.radians(128.0))
    rx, rz = -fz, fx
    # Focal hilltop sandstone chhatri pavilion & rest terrace right in view (12..24m ahead)
    wb.add("heritage.chhatri.baradari.a", 255.0 + 16.5*fx + 1.5*rx, -2335.2 + 16.5*fz + 1.5*rz,
           rotY=128.0, scale=1.0, variant="buff_sandstone",
           why="Sandstone hilltop chhatri pavilion crowning c10_4 Aravalli shrine ridge")
    wb.add("heritage.chhatri.garden.bench.a", 255.0 + 11.0*fx - 3.5*rx, -2335.2 + 11.0*fz - 3.5*rz,
           rotY=218.0, scale=1.0, variant="buff_sandstone",
           why="Shaded sandstone pilgrim bench on c10_4 hilltop shrine terrace")
    wb.add("decor.diya.deepstambh_five_tier", 255.0 + 10.5*fx + 2.8*rx, -2335.2 + 10.5*fz + 2.8*rz,
           rotY=128.0, scale=1.04, why="Ceremonial brass deepstambh beside c10_4 hilltop chhatri terrace")
    wb.add("lights.post.heritage.chhatri.a", 255.0 + 13.5*fx - 4.8*rx, -2335.2 + 13.5*fz - 4.8*rz,
           rotY=128.0, scale=1.02, variant="buff_sandstone",
           why="Warm heritage sandstone lantern lighting c10_4 hilltop terrace")
    wb.add("lights.post.heritage.chhatri.a", 255.0 + 14.0*fx + 5.5*rx, -2335.2 + 14.0*fz + 5.5*rz,
           rotY=128.0, scale=1.02, variant="buff_sandstone",
           why="Paired heritage lantern lighting c10_4 hilltop terrace")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 255.0 + 11.5*fx + 0.2*rx, -2335.2 + 11.5*fz + 0.2*rz,
           rotY=128.0, scale=1.04, why="Carved sandstone flowerbed bordering c10_4 hilltop shrine courtyard")
    # Low sandstone terrace parapet along far ridge edge (25m ahead)
    for off in (-9.0, -4.5, 0.0, 4.5, 9.0):
        wb.add("heritage.fort.wall.section.b",
               255.0 + 25.5*fx + off*rx, -2335.2 + 25.5*fz + off*rz,
               rotY=38.0, scale=0.94, variant="buff_sandstone",
               why="Sandstone hilltop parapet wall framing c10_4 shrine overlook")
    # Dense lush Aravalli sacred grove blanketing plateau & entire grey ridge behind
    wb.forest_cone(707, 255.0, -2335.2, 128.0, 14.0, 115.0, 34.0, 56, 18,
                   "Lush Aravalli sacred grove blanketing c10_4 hilltop plateau and ridge",
                   "Aravalli quartzite outcrop anchoring c10_4 hilltop grove", include_gulmohar=True)


def fix_8_z07_d04_d05_khazana_courtyard(wb: Pass7Builder):
    # z07_d04 (1028,-2118) h=110 & z07_d05 (1034,-2122) h=45: indoor clutter removed; add regal Mughal garden framing
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1037.2, -2122.2, rotY=45.0, scale=1.02,
           why="Carved sandstone Mughal flowerbed replacing indoor clutter in Khazana Mahal courtyard")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1034.2, -2125.6, rotY=0.0, scale=1.02,
           why="Symmetrical sandstone flowerbed bordering Khazana Mahal north arcade")
    wb.add("street.bench.stone.slab.e", 1037.8, -2125.4, rotY=180.0, scale=1.0,
           why="Carved sandstone museum garden bench along Khazana Mahal north courtyard")
    wb.add("vegetation.planter.sandstone_pedestal", 1038.6, -2119.5, rotY=90.0, scale=1.0,
           why="Carved sandstone lotus planter anchoring Khazana Mahal east courtyard")
    wb.add("lights.post.heritage.chhatri.a", 1039.8, -2121.8, rotY=45.0, scale=1.02,
           variant="buff_sandstone", why="Sandstone heritage chhatri lantern lighting Khazana Mahal courtyard")
    # Flowering royal trees ringing just outside the east & north walls so skyline reads lush
    for tx, tz, ref in [
        (1042.5, -2133.5, "vegetation.tree.amaltas.boulevard"),
        (1047.5, -2133.5, "vegetation.tree.gulmohar.boulevard_hero"),
        (1036.0, -2139.8, "vegetation.tree.pruned.ashoka_tall"),
        (1041.0, -2139.8, "vegetation.tree.pruned.ashoka_tall"),
        (1046.5, -2108.5, "vegetation.tree.amaltas.boulevard"),
        (1053.0, -2118.5, "vegetation.tree.gulmohar.boulevard_hero"),
    ]:
        wb.add(ref, tx, tz, rotY=30.0, scale=1.04,
               why="Royal flowering garden tree framing Khazana Mahal courtyard skyline")


def fix_9_z07_d06_amer_shop_square(wb: Pass7Builder):
    # z07_d06 (1452,-2655) h=90 (fwd=+1.0, 0.0): floating awning & drip pole removed; frame Amer Rd bazaar strip
    for i, (bx, bz, ry) in enumerate([
        (1473.0, -2663.5, 180.0),
        (1485.0, -2663.5, 180.0),
        (1478.0, -2644.0, 0.0),
        (1491.0, -2655.0, 270.0),
    ]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=ry, scale=1.02,
               variant=var, why="Jaipur terracotta veranda shopfront framing Amer Road Gujarghati commercial strip")
    wb.add("market.cart.chai.tapri.a", 1463.5, -2657.8, rotY=180.0, scale=1.02,
           why="Roadside masala chai tapri enlivening Amer Road shopfront plaza")
    wb.add("market.cart.bicycle.fruit.a", 1467.5, -2658.2, rotY=180.0, scale=1.02,
           why="Seasonal fruit cart beside Amer Road shopfront plaza")
    wb.add("lights.post.heritage.chhatri.a", 1464.5, -2653.5, rotY=90.0, scale=1.02,
           variant="buff_sandstone", why="Warm heritage sandstone lantern lighting Amer Road shopfront plaza")
    wb.add("lights.post.heritage.chhatri.a", 1474.5, -2653.5, rotY=90.0, scale=1.02,
           variant="buff_sandstone", why="Paired heritage lantern lighting Amer Road commercial strip")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1468.5, -2654.2, rotY=90.0, scale=1.02,
           why="Sandstone planter framing Amer Road shopfront pedestrian verge")
    # Forest the bald right hillside & boulevard edges
    wb.forest_cone(708, 1452.0, -2655.0, 108.0, 20.0, 95.0, 26.0, 36, 10,
                   "Lush Aravalli hillside & avenue trees clothing bald right slope by Amer Road",
                   "Aravalli quartzite outcrop on Amer Road eastern hillside", include_gulmohar=True)


def main():
    wb = Pass7Builder()
    fix_1_z03_d01_dungar_market(wb)
    fix_2_z03_d02_toll_market(wb)
    fix_3_z03_d03_palace_courtyard(wb)
    fix_4_z03_d04_foundry_courtyard(wb)
    fix_5_z07_d01_valley_market(wb)
    fix_6_z07_d02_amer_market(wb)
    fix_7_z07_d03_hilltop_shrine_grove(wb)
    fix_8_z07_d04_d05_khazana_courtyard(wb)
    fix_9_z07_d06_amer_shop_square(wb)
    wb.save_all()
    print(f"Pass 7 complete: removed={wb.removed}, added={wb.added}, skipped_collision={wb.skipped}")


if __name__ == "__main__":
    main()
