#!/usr/bin/env python3
"""
Pass 8 — Hero Landmarks, Man Sagar Waterfront & Skyline Night-Glow Masterpiece
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Upgrades 9 high-impact hero, lake, skyline, and surgical-polish areas identified via native vision:
  1. z07_sky02_lake_north_vista (c13_4): populate barren left/right lakeside plains with Jaipur terracotta veranda
     blocks, waterfront chhatris, warm Jal Mahal heritage streetlamps (day+night glow) & 48+ flowering trees.
  2. z07_l06_lake_seam_east (c13_4): remove lone mid-plaza carpet rack; build cohesive waterfront promenade.
  3. z07_l05_lake_terrace (c13_4): remove park bench sitting on asphalt road; dress promenade edge.
  4. z07_l04_lake_ghat_north (c13_4): dress bare ghat apron with Mughal flowerbeds, stone benches, lamps & trees.
  5. z03_h01_jaivana_hero (c11_0): frame Jaivana plaza perimeter (strictly >16m buffer) with flowerbeds & trees.
  6. z03_h04_dungar_darwaza (c11_0): enrich Dungar Darwaza royal forecourt with flowerbeds, racks, lamps & trees.
  7. z03_h05_diya_burj (c11_0): enrich Diya Burj watchtower courtyard with flowerbeds, braziers, lamps & trees.
  8. z03_h10_rainwater_tanka (c11_1): forest the 80%-bare grey hillside & valley slopes around Jaigarh Tanka.
  9. Surgical Pass-7 touch-ups: remove boulder on paved toll plaza (z03_d02), remove mid-square electric meter pole
     (z07_d06), and dress hilltop chhatri terrace foreground (z07_d03).

100% idempotent (strips prior `[P5W3-P8]` tagged placements before rebuilding).
"""
import glob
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
P8_TAG = "[P5W3-P8] "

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


class Pass8Builder:
    def __init__(self):
        self.chunks = {}
        self.boxes = {}
        self.road_boxes = {}
        self.added = 0
        self.skipped = 0
        self.removed = 0
        self._var_cache = {}
        self._build_variant_map()
        self._load_all()

    def _build_variant_map(self):
        for p in glob.glob(os.path.join(REPO, "public", "assets", "objects", "catalog", "**", "*.json"), recursive=True):
            with open(p) as rf:
                d = json.load(rf)
            if isinstance(d, dict) and "id" in d:
                v = d.get("variants") or {}
                self._var_cache[d["id"]] = (
                    list(v.keys()) if isinstance(v, dict)
                    else [x["name"] for x in v if isinstance(x, dict) and "name" in x]
                ) or ["default"]

    def _load_all(self):
        for ch in sorted(OWNED_CHUNKS):
            z = zone_for_chunk(ch)
            path = os.path.join(REPO, "public", "world", "part2", z, "chunks", f"{ch}.json")
            with open(path) as f:
                data = json.load(f)
            kept = []
            for p in data.get("placements", []):
                if p.get("why", "").startswith(P8_TAG):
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
        # z07_l05: remove bench sitting smack on asphalt road
        if ch == "c13_4" and 1558.0 <= x <= 1562.0 and -2276.0 <= z <= -2272.0:
            if ref == "street.bench.castiron.garden.a":
                return True
        # z07_l06: remove lone carpet rack sitting in empty plaza
        if ch == "c13_4" and 1592.0 <= x <= 1596.0 and -2048.0 <= z <= -2044.0:
            if ref == "market.display.carpet.roll.rack.a":
                return True
        # z03_d02: remove boulder sitting on top of paved concrete toll plaza tiles
        if ch == "c13_0" and 1492.0 <= x <= 1496.0 and -3733.0 <= z <= -3730.0:
            if ref == "vegetation.rock.boulder_flat_sit":
                return True
        # z07_d06: remove ugly thin electric meter pole in the middle of the foreground square
        if ch == "c13_3" and 1454.5 <= x <= 1457.5 and -2656.5 <= z <= -2653.5:
            if ref == "micro_details.bundle.jugaad_electric_corner.a":
                return True
        return False

    def _collides(self, ch: str, ref: str, b, check_roads: bool = True) -> bool:
        if check_roads:
            for rch, rlist in self.road_boxes.items():
                for rb in rlist:
                    if boxes_overlap(b, rb, pad=0.8):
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
            "why": f"{P8_TAG}{why}",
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


def fix_1_lake_north_vista(wb: Pass8Builder):
    # z07_sky02 (1565,-2030) h=315 (looking NW: -x, -z): populate barren left/right lakeside plains + warm night lamps
    # Left/West plain (x=1470..1535, z=-2085..-2030) & Right/North plain (x=1510..1575, z=-2145..-2075)
    veranda_spots = [
        (1515.0, -2042.0, 45.0), (1502.0, -2050.0, 45.0), (1489.0, -2058.0, 45.0),
        (1526.0, -2058.0, 135.0), (1512.0, -2068.0, 135.0), (1498.0, -2078.0, 135.0),
        (1552.0, -2082.0, 225.0), (1540.0, -2095.0, 225.0), (1528.0, -2108.0, 225.0),
        (1562.0, -2102.0, 225.0), (1550.0, -2116.0, 225.0), (1536.0, -2130.0, 225.0),
        (1478.0, -2072.0, 45.0), (1485.0, -2092.0, 135.0),
    ]
    for i, (bx, bz, ry) in enumerate(veranda_spots):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=ry, scale=1.02,
               variant=var, why="Jaipur terracotta waterfront veranda block enriching Lake North skyline")
    # Lakeside chhatris & warm Jal Mahal heritage streetlamps for glowing night skyline
    for cx, cz, ry in [
        (1542.0, -2054.0, 315.0), (1556.0, -2064.0, 315.0),
        (1524.0, -2084.0, 315.0), (1548.0, -2100.0, 315.0),
    ]:
        wb.add("heritage.water.ghat.chhatri.a", cx, cz, rotY=ry, scale=1.0,
               why="Sandstone lakeside chhatri pavilion anchoring Lake North vista")
    for lx, lz in [
        (1548.0, -2044.0), (1534.0, -2048.0), (1520.0, -2052.0), (1506.0, -2060.0),
        (1544.0, -2066.0), (1532.0, -2074.0), (1558.0, -2076.0), (1548.0, -2088.0),
        (1536.0, -2098.0), (1522.0, -2110.0), (1556.0, -2110.0), (1544.0, -2122.0),
    ]:
        wb.add("lights.post.heritage.jalmahal.a", lx, lz, rotY=315.0, scale=1.04,
               why="Warm Jal Mahal heritage streetlamp illuminating Lake North night skyline")
    # Lush flowering avenue & waterfront trees across the vista
    wb.forest_cone(801, 1565.0, -2030.0, 315.0, 18.0, 145.0, 34.0, 56, 8,
                   "Flowering Gulmohar, Amaltas and Neem canopy enriching Lake North vista",
                   "Aravalli landscaped lakeside boulder along Man Sagar promenade", include_gulmohar=True)


def fix_2_lake_seam_east(wb: Pass8Builder):
    # z07_l06 (1575,-2060) h=130 (fwd=+0.77,+0.64): transform empty paved east seam into lively waterfront promenade
    wb.add("heritage.water.ghat.chhatri.a", 1586.5, -2050.5, rotY=130.0, scale=1.02,
           why="Waterfront sandstone chhatri anchoring Man Sagar Lake east seam promenade")
    wb.add("heritage.chhatri.garden.bench.a", 1584.0, -2056.5, rotY=220.0, scale=1.0,
           why="Shaded sandstone promenade bench overlooking Man Sagar Lake east seam")
    wb.add("market.cart.chai.tapri.a", 1588.5, -2044.5, rotY=310.0, scale=1.02,
           why="Lakeside evening masala chai tapri along Man Sagar east promenade")
    wb.add("market.cart.bicycle.fruit.a", 1592.5, -2047.5, rotY=310.0, scale=1.02,
           why="Seasonal fruit cart along Man Sagar Lake east promenade")
    for fx, fz in [(1582.5, -2052.0), (1586.0, -2055.0), (1590.0, -2052.5)]:
        wb.add("vegetation.flowerbed.palace_sandstone_2m", fx, fz, rotY=130.0, scale=1.02,
               why="Carved sandstone Mughal flowerbed lining Man Sagar east promenade")
    for lx, lz in [(1581.0, -2054.5), (1589.5, -2057.5), (1594.5, -2051.5), (1585.5, -2043.0)]:
        wb.add("lights.post.heritage.jalmahal.a", lx, lz, rotY=130.0, scale=1.04,
               why="Warm Jal Mahal heritage streetlamp lighting Man Sagar east promenade")
    wb.forest_cone(802, 1575.0, -2060.0, 128.0, 16.0, 44.0, 26.0, 18, 4,
                   "Flowering Gulmohar and Amaltas trees shading Man Sagar east seam promenade",
                   "Sandstone landscaping boulder along Man Sagar waterfront", include_gulmohar=True)


def fix_3_lake_ghat_and_terrace(wb: Pass8Builder):
    # z07_l04 (1546,-2150) h=90 (fwd=+1.0,0.0): dress bare concrete ghat apron
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1553.5, -2153.2, rotY=90.0, scale=1.02,
           why="Symmetrical sandstone flowerbed framing Man Sagar north ghat pavilion apron")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1553.5, -2146.8, rotY=90.0, scale=1.02,
           why="Symmetrical sandstone flowerbed framing Man Sagar north ghat pavilion apron")
    wb.add("street.bench.stone.slab.e", 1551.5, -2155.8, rotY=0.0, scale=1.0,
           why="Carved sandstone visitor bench on Man Sagar north ghat terrace")
    wb.add("street.bench.stone.slab.e", 1551.5, -2144.2, rotY=180.0, scale=1.0,
           why="Paired sandstone visitor bench on Man Sagar north ghat terrace")
    wb.add("lights.post.heritage.jalmahal.a", 1556.5, -2154.0, rotY=90.0, scale=1.04,
           why="Warm Jal Mahal heritage lamp lighting Man Sagar north ghat steps")
    wb.add("lights.post.heritage.jalmahal.a", 1556.5, -2146.0, rotY=90.0, scale=1.04,
           why="Paired Jal Mahal heritage lamp lighting Man Sagar north ghat steps")
    wb.add("vegetation.tree.amaltas.boulevard", 1558.0, -2158.5, rotY=30.0, scale=1.04,
           why="Golden Amaltas tree framing Man Sagar north ghat chhatris")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1558.0, -2141.5, rotY=110.0, scale=1.04,
           why="Crimson Gulmohar tree framing Man Sagar north ghat chhatris")
    # z07_l05 (1554,-2280): road bench removed; dress promenade edge off road
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1561.5, -2284.5, rotY=110.0, scale=1.02,
           why="Sandstone flowerbed edging Man Sagar lakeside terrace promenade")
    wb.add("vegetation.tree.amaltas.boulevard", 1566.5, -2294.5, rotY=45.0, scale=1.04,
           why="Golden Amaltas tree framing Man Sagar lakeside terrace skyline")


def fix_4_jaivana_dungar_diyaburj(wb: Pass8Builder):
    # z03_h01 Jaivana hero (522,-3922) h=42: enrich plaza perimeter strictly outside 16m Jaivana sacred buffer
    for fx, fz, ry in [
        (519.5, -3927.0, 42.0), (528.0, -3921.0, 42.0),
        (516.5, -3933.0, 42.0), (534.5, -3916.5, 42.0),
    ]:
        wb.add("vegetation.flowerbed.palace_sandstone_2m", fx, fz, rotY=ry, scale=1.02,
               why="Carved sandstone Mughal flowerbed framing Jaivana Cannon viewing plaza perimeter")
    # Flowering Ashoka & Amaltas trees peeking over the outer fort ramparts behind Jaivana (>26m from center)
    for tx, tz, ref in [
        (548.0, -3966.0, "vegetation.tree.pruned.ashoka_tall"),
        (555.0, -3964.0, "vegetation.tree.amaltas.boulevard"),
        (563.0, -3956.0, "vegetation.tree.pruned.ashoka_tall"),
        (534.0, -3967.0, "vegetation.tree.gulmohar.boulevard_hero"),
    ]:
        wb.add(ref, tx, tz, rotY=42.0, scale=1.08,
               why="Royal fort garden tree rising behind Jaivana bastion perimeter rampart")

    # z03_h04 Dungar Darwaza (442,-3912) h=48: enrich royal forecourt & flanking hillsides
    for fx, fz in [(448.5, -3917.5), (452.5, -3911.5), (446.0, -3921.5)]:
        wb.add("vegetation.flowerbed.palace_sandstone_2m", fx, fz, rotY=48.0, scale=1.02,
               why="Carved sandstone Mughal flowerbed lining Dungar Darwaza royal forecourt")
    wb.add("handmade_p5w3.fort.cannonball_rack.a", 451.5, -3920.5, rotY=48.0, scale=1.02,
           why="Cast-iron ordnance cannonball rack guarding Dungar Darwaza bastion entry")
    wb.add("decor.diya.deepstambh_five_tier", 448.0, -3913.5, rotY=48.0, scale=1.04,
           why="Ceremonial brass deepstambh welcoming visitors at Dungar Darwaza")
    wb.forest_cone(803, 442.0, -3912.0, 62.0, 24.0, 68.0, 26.0, 22, 6,
                   "Aravalli trees peeking above Dungar Darwaza ramparts and eastern flank",
                   "Aravalli quartzite boulder beside Dungar Darwaza bastion", include_gulmohar=True)

    # z03_h05 Diya Burj (502,-3800) h=52: enrich watchtower courtyard & outer rampart trees
    for fx, fz in [(509.5, -3808.0), (513.5, -3805.0), (516.5, -3811.5)]:
        wb.add("vegetation.flowerbed.palace_sandstone_2m", fx, fz, rotY=52.0, scale=1.02,
               why="Carved sandstone Mughal flowerbed softening Diya Burj watchtower courtyard")
    wb.add("handmade_p5w3.fort.cannonball_rack.a", 514.5, -3813.0, rotY=52.0, scale=1.02,
           why="Cast-iron cannonball ordnance rack flanking Diya Burj watchtower")
    wb.add("lights.post.heritage.chhatri.a", 510.5, -3812.0, rotY=52.0, scale=1.02,
           why="Warm sandstone chhatri lantern illuminating Diya Burj watchtower courtyard")
    wb.forest_cone(804, 502.0, -3800.0, 52.0, 28.0, 72.0, 30.0, 24, 6,
                   "Aravalli Neem, Amaltas and Gulmohar trees rising behind Diya Burj ramparts",
                   "Aravalli quartzite outcrop outside Diya Burj watchtower", include_gulmohar=True)


def fix_5_rainwater_tanka_and_d03(wb: Pass8Builder):
    # z03_h10 Rainwater Tanka (666,-3532) h=125 (fwd=+0.82,+0.57): forest 80%-bare hillside & valley slopes
    wb.add("lights.post.heritage.chhatri.a", 675.0, -3536.0, rotY=125.0, scale=1.02,
           why="Sandstone heritage lantern illuminating Jaigarh Rainwater Tanka terrace")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 673.5, -3538.5, rotY=125.0, scale=1.02,
           why="Sandstone Mughal flowerbed edging Jaigarh Rainwater Tanka overlook")
    wb.forest_cone(805, 666.0, -3532.0, 125.0, 14.0, 135.0, 34.0, 60, 18,
                   "Lush Aravalli woodland blanketing bare slopes around Jaigarh Rainwater Tanka",
                   "Aravalli quartzite crag anchoring Jaigarh Rainwater Tanka hillside", include_gulmohar=True)

    # z07_d03 hilltop chhatri foreground polish (255.0,-2335.2) h=128 (fwd=+0.79,+0.62)
    fx, fz = math.sin(math.radians(128.0)), -math.cos(math.radians(128.0))
    rx, rz = -fz, fx
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 255.0 + 7.2*fx - 2.2*rx, -2335.2 + 7.2*fz - 2.2*rz,
           rotY=128.0, scale=1.02, why="Foreground sandstone flowerbed framing c10_4 hilltop shrine terrace")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 255.0 + 7.2*fx + 2.4*rx, -2335.2 + 7.2*fz + 2.4*rz,
           rotY=128.0, scale=1.02, why="Paired foreground sandstone flowerbed framing c10_4 hilltop shrine terrace")
    wb.add("street.bench.stone.slab.e", 255.0 + 8.5*fx + 4.4*rx, -2335.2 + 8.5*fz + 4.4*rz,
           rotY=38.0, scale=1.0, why="Carved stone pilgrim bench on c10_4 hilltop terrace foreground")


def main():
    wb = Pass8Builder()
    fix_1_lake_north_vista(wb)
    fix_2_lake_seam_east(wb)
    fix_3_lake_ghat_and_terrace(wb)
    fix_4_jaivana_dungar_diyaburj(wb)
    fix_5_rainwater_tanka_and_d03(wb)
    wb.save_all()
    print(f"Pass 8 complete: removed={wb.removed}, added={wb.added}, skipped_collision={wb.skipped}")


if __name__ == "__main__":
    main()
