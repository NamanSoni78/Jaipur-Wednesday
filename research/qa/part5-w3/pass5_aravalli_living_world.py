#!/usr/bin/env python3
"""
Pass 5 GTA-6 Living Aravalli Wilderness, Fortified Escarpments & Dense Neighborhood Streets
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Eliminates ALL remaining barren dirt hills, empty paved lots & desert plateaus found in the
Pass-5 native-vision audit across 10 ground, escarpment, and rampart cameras:
  1. z03_h11_rampart_north (c11_0): lush Aravalli forest & boulders flanking North Rampart.
  2. z03_g01_c13_2_burial (c13_2): dense Jaipur foothill terraced bazaar & boulevard trees.
  3. z03_g03_ghati_switchback (c12_1): forested Aravalli ghati escarpment + ridge watchtower.
  4. z03_g04_c11_2_ridge_wall (c11_2): forested Jaigarh south ridge + mid-slope watchtower.
  5. z07_g01_c13_3_burial (c13_3): lively Gujarghati neighborhood veranda street & market carts.
  6. z07_g02_c13_3_float (c13_3): Amer Road market corner verandas, bamboo stalls & shade trees.
  7. z07_g03_khazano_hairpin_n (c11_3): forested Aravalli valley overlook + hilltop chhatri terrace.
  8. z07_g04_khazano_hairpin_s (c11_4): dense Aravalli hillside woodland + ridge watchtower.
  9. z07_g05_escarpment_c10_3 (c10_3): Jaigarh West Forest Reserve + sacred hilltop shrine grove.
 10. z07_g06_escarpment_c10_4 (c10_4): Aravalli Hilltop Fort Outpost & woodland sanctuary.

100% idempotent (strips prior `[P5W3-P5]` tagged placements before rebuilding).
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
P5_TAG = "[P5W3-P5] "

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


class Pass5Builder:
    def __init__(self):
        self.chunks = {}
        self.boxes = {}
        self.added = 0
        self.skipped = 0
        self.removed = 0
        for ch in sorted(OWNED_CHUNKS):
            z = zone_for_chunk(ch)
            path = os.path.join(REPO, "public", "world", "part2", z, "chunks", f"{ch}.json")
            with open(path) as f:
                data = json.load(f)
            before = len(data["placements"])
            data["placements"] = [
                p for p in data["placements"]
                if not str(p.get("why", "")).startswith(P5_TAG)
            ]
            self.removed += before - len(data["placements"])
            self.chunks[ch] = (path, data)
            self._rebuild_boxes(ch)

    def _rebuild_boxes(self, ch: str):
        _, data = self.chunks[ch]
        self.boxes[ch] = [
            aabb_of(p["ref"], p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0))
            for p in data["placements"]
        ]

    def _collides(self, ch: str, box) -> bool:
        for b in self.boxes[ch]:
            if boxes_overlap(box, b, pad=0.06):
                return True
        return False

    def add(self, ref: str, x: float, z: float, rotY: float = 0.0, scale: float = 1.0,
            variant: str = None, why: str = "", nudge: bool = True, max_nudge: float = 3.5) -> bool:
        if ref not in CATALOG:
            raise KeyError(f"Catalog ref not found: {ref}")
        scale = max(0.88, min(1.14, float(scale)))
        offsets = [(0.0, 0.0)]
        if nudge:
            for r in (1.0, 2.0, max_nudge):
                for ang in range(0, 360, 45):
                    offsets.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))

        for ox, oz in offsets:
            tx, tz = x + ox, z + oz
            if math.hypot(tx - JAIVANA_CENTER[0], tz - JAIVANA_CENTER[1]) < JAIVANA_BUFFER_M:
                continue
            ch = chunk_for(tx, tz)
            if ch not in OWNED_CHUNKS:
                continue
            ty = safe_ground_y(tx, tz)
            box = aabb_of(ref, (tx, ty, tz), rotY, scale)
            if self._collides(ch, box):
                continue
            entry = {
                "ref": ref,
                "pos": [round(tx, 3), ty, round(tz, 3)],
                "rotY": round(rotY % 360.0, 2),
                "scale": round(scale, 3),
                "src": "new",
                "why": P5_TAG + why,
            }
            if variant:
                entry["variant"] = variant
            self.chunks[ch][1]["placements"].append(entry)
            self.boxes[ch].append(box)
            self.added += 1
            return True

        self.skipped += 1
        return False

    def forest_cone(self, seed: int, cx: float, cz: float, hdg_deg: float,
                    d_min: float, d_max: float, spread_deg: float,
                    n_trees: int, n_rocks: int, why_tree: str, why_rock: str,
                    include_gulmohar: bool = False):
        """Scatter Aravalli trees & boulders cleanly within camera viewing frustum."""
        rng = random.Random(seed)
        tpool = TREE_REFS if include_gulmohar else TREE_REFS[:3]
        for i in range(n_trees):
            d = rng.uniform(d_min, d_max)
            ang = math.radians(hdg_deg + rng.uniform(-spread_deg, spread_deg))
            tx = cx + d * math.sin(ang)
            tz = cz - d * math.cos(ang)
            self.add(tpool[i % len(tpool)], tx, tz, rotY=rng.uniform(0, 360),
                     scale=rng.uniform(0.94, 1.14), why=why_tree)
        for i in range(n_rocks):
            d = rng.uniform(d_min + 2.0, d_max * 0.85)
            ang = math.radians(hdg_deg + rng.uniform(-spread_deg * 0.9, spread_deg * 0.9))
            bx = cx + d * math.sin(ang)
            bz = cz - d * math.cos(ang)
            self.add(ROCK_REFS[i % len(ROCK_REFS)], bx, bz, rotY=rng.uniform(0, 360),
                     scale=rng.uniform(0.95, 1.13), why=why_rock)

    def save_all(self):
        for ch, (path, data) in self.chunks.items():
            with open(path, "w") as f:
                json.dump(data, f, indent=2)


def fix_1_north_rampart_hills(wb: Pass5Builder):
    # z03_h11 (592,-3882) hdg 95: forest left (north) & distant right bare hillsides
    wb.forest_cone(501, 592.0, -3882.0, 62.0, 18.0, 95.0, 26.0, 36, 12,
                   "Aravalli hillside forest clothing Jaigarh north rampart outer flank",
                   "Aravalli quartzite outcrop along Jaigarh north rampart slope")
    wb.forest_cone(502, 592.0, -3882.0, 114.0, 32.0, 105.0, 22.0, 24, 8,
                   "Aravalli ridge forest clothing Jaigarh east hillside beyond north rampart",
                   "Aravalli quartzite boulder on Jaigarh east slope")


def fix_2_c13_2_foothill_bazaar(wb: Pass5Builder):
    # z03_g01 (1326,-2884) hdg 40: transform empty paved slope into Jaipur foothill bazaar
    fx, fz = math.sin(math.radians(40.0)), -math.cos(math.radians(40.0))
    rx, rz = -fz, fx
    for i, d in enumerate([16.0, 28.0, 40.0]):
        var_l = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        var_r = ["ochre_haveli", "jaipur_geru", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
               1326.0 + d*fx - 12.0*rx, -2884.0 + d*fz - 12.0*rz, rotY=130.0, scale=0.96,
               variant=var_l, why="Jaigarh foothill west-side terracotta Jaipur veranda block")
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
               1326.0 + d*fx + 12.0*rx, -2884.0 + d*fz + 12.0*rz, rotY=310.0, scale=0.96,
               variant=var_r, why="Jaigarh foothill east-side ochre Jaipur veranda block")
    # Street life, shade trees & heritage double lanterns
    wb.add("market.cart.chai.tapri.a", 1326.0 + 13.0*fx + 5.5*rx, -2884.0 + 13.0*fz + 5.5*rz,
           rotY=310.0, scale=1.02, why="Foothill plaza masala chai tapri stall")
    wb.add("market.cart.flower.garland.a", 1326.0 + 18.0*fx - 5.5*rx, -2884.0 + 18.0*fz - 5.5*rz,
           rotY=130.0, scale=1.0, why="Marigold flower garland cart on foothill bazaar terrace")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1326.0 + 22.0*fx + 7.0*rx, -2884.0 + 22.0*fz + 7.0*rz,
           rotY=40.0, scale=1.05, why="Crimson Gulmohar hero tree shading foothill bazaar")
    wb.add("vegetation.tree.amaltas.boulevard", 1326.0 + 25.0*fx - 7.0*rx, -2884.0 + 25.0*fz - 7.0*rz,
           rotY=120.0, scale=1.05, why="Golden Amaltas shade tree framing foothill street")
    wb.add("lights.post.heritage.lantern.double.a", 1326.0 + 15.0*fx + 5.8*rx, -2884.0 + 15.0*fz + 5.8*rz,
           rotY=310.0, scale=1.02, variant="charcoal_black", why="Foothill bazaar heritage double lantern")
    wb.add("lights.post.heritage.lantern.double.a", 1326.0 + 24.0*fx - 5.8*rx, -2884.0 + 24.0*fz - 5.8*rz,
           rotY=130.0, scale=1.02, variant="bronze_patina", why="Foothill bazaar paired heritage double lantern")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1326.0 + 11.0*fx - 4.5*rx, -2884.0 + 11.0*fz - 4.5*rz,
           rotY=40.0, scale=1.04, why="Sandstone planter grounding foothill terrace foreground")


def fix_3_ghati_switchback_forest(wb: Pass5Builder):
    # z03_g03 (1045,-3455) hdg 210: transform 95%-bare dirt mound into forested fortified ghati
    wb.forest_cone(503, 1045.0, -3455.0, 210.0, 14.0, 95.0, 34.0, 48, 16,
                   "Dense Aravalli forest blanketing Jaigarh ghati switchback escarpment",
                   "Aravalli quartzite crag boulder on ghati switchback slope", include_gulmohar=True)
    # Mid-slope defensive watchtower & chhatri lookout
    fx, fz = math.sin(math.radians(210.0)), -math.cos(math.radians(210.0))
    wb.add("heritage.fort.bastion.round.full.a", 1045.0 + 30.0*fx - 4.0, -3455.0 + 30.0*fz,
           rotY=210.0, scale=1.08, variant="aged_ochre",
           why="Aravalli ghati switchback defensive sandstone watchtower bastion")
    wb.add("heritage.chhatri.dome8.b", 1045.0 + 22.0*fx + 6.0, -3455.0 + 22.0*fz,
           rotY=210.0, scale=1.02, variant="buff_sandstone",
           why="Hillside sandstone sentry chhatri overlooking ghati switchback")


def fix_4_c11_2_ridge_forest(wb: Pass5Builder):
    # z03_g04 (640,-3040) hdg 25: transform bald grey south ridge into lush forested ridge
    wb.forest_cone(504, 640.0, -3040.0, 25.0, 14.0, 105.0, 34.0, 52, 18,
                   "Lush Aravalli ridge forest clothing Jaigarh south approach slope",
                   "Aravalli quartzite outcrop anchoring Jaigarh south ridge", include_gulmohar=True)
    fx, fz = math.sin(math.radians(25.0)), -math.cos(math.radians(25.0))
    wb.add("heritage.fort.bastion.round.full.a", 640.0 + 34.0*fx + 8.0, -3040.0 + 34.0*fz,
           rotY=25.0, scale=1.08, variant="buff_sandstone",
           why="Mid-slope defensive bastion guarding Jaigarh south ridge approach")


def fix_5_c13_3_gujarghati_street(wb: Pass5Builder):
    # z07_g01 (1384,-2524) hdg 40: dress empty paved lot & dead-end road into vibrant Jaipur street
    fx, fz = math.sin(math.radians(40.0)), -math.cos(math.radians(40.0))
    rx, rz = -fz, fx
    for i, d in enumerate([16.0, 28.0, 40.0]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
               1384.0 + d*fx + 11.5*rx, -2524.0 + d*fz + 11.5*rz, rotY=310.0, scale=0.96,
               variant=var, why="Gujarghati-Amer Rd east-side Jaipur veranda shopfront block")
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
           1384.0 + 26.0*fx - 12.5*rx, -2524.0 + 26.0*fz - 12.5*rz, rotY=130.0, scale=0.96,
           variant="ochre_haveli", why="Gujarghati-Amer Rd west-side Jaipur veranda block")
    wb.add("market.struct.bamboo.stall.a", 1384.0 + 13.0*fx + 5.5*rx, -2524.0 + 13.0*fz + 5.5*rz,
           rotY=310.0, scale=1.02, why="Gujarghati neighborhood handicraft bamboo stall")
    wb.add("market.cart.chai.tapri.a", 1384.0 + 19.0*fx + 5.0*rx, -2524.0 + 19.0*fz + 5.0*rz,
           rotY=310.0, scale=1.02, why="Gujarghati roadside masala chai tapri")
    wb.add("market.cart.thela.fruit.b", 1384.0 + 16.0*fx - 5.5*rx, -2524.0 + 16.0*fz - 5.5*rz,
           rotY=130.0, scale=1.0, why="Fresh fruit thela cart along Gujarghati street")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1384.0 + 23.0*fx + 6.5*rx, -2524.0 + 23.0*fz + 6.5*rz,
           rotY=60.0, scale=1.06, why="Crimson Gulmohar shade tree lining Gujarghati street")
    wb.add("vegetation.tree.amaltas.boulevard", 1384.0 + 21.0*fx - 6.5*rx, -2524.0 + 21.0*fz - 6.5*rz,
           rotY=140.0, scale=1.05, why="Golden Amaltas boulevard tree in Gujarghati")
    wb.add("lights.post.heritage.lantern.double.a", 1384.0 + 15.0*fx + 5.2*rx, -2524.0 + 15.0*fz + 5.2*rz,
           rotY=310.0, scale=1.02, variant="charcoal_black", why="Gujarghati neighborhood heritage double lantern")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1384.0 + 10.5*fx + 3.5*rx, -2524.0 + 10.5*fz + 3.5*rz,
           rotY=40.0, scale=1.04, why="Sandstone planter framing Gujarghati street foreground")


def fix_6_c13_3_market_corner(wb: Pass5Builder):
    # z07_g02 (1495,-2760) hdg 40: enclose bare lot around brick walls into lively market corner
    fx, fz = math.sin(math.radians(40.0)), -math.cos(math.radians(40.0))
    rx, rz = -fz, fx
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
           1495.0 + 22.0*fx - 9.0*rx, -2760.0 + 22.0*fz - 9.0*rz, rotY=130.0, scale=0.96,
           variant="jaipur_geru", why="Amer Road market corner north-side Jaipur veranda shopfront")
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a",
           1495.0 + 28.0*fx + 9.0*rx, -2760.0 + 28.0*fz + 9.0*rz, rotY=310.0, scale=0.96,
           variant="ochre_haveli", why="Amer Road market corner east-side Jaipur veranda shopfront")
    wb.add("market.struct.bamboo.stall.b", 1495.0 + 16.0*fx + 8.5*rx, -2760.0 + 16.0*fz + 8.5*rz,
           rotY=310.0, scale=1.02, why="Amer Road bazaar stall activating market corner")
    wb.add("market.cart.bangle.a", 1495.0 + 13.0*fx - 6.0*rx, -2760.0 + 13.0*fz - 6.0*rz,
           rotY=130.0, scale=1.02, why="Jaipur lac bangle cart at Amer Road market corner")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1495.0 + 19.0*fx + 10.5*rx, -2760.0 + 19.0*fz + 10.5*rz,
           rotY=45.0, scale=1.05, why="Crimson Gulmohar tree shading Amer Road market corner")
    wb.add("lights.post.heritage.lantern.double.a", 1495.0 + 12.0*fx + 6.0*rx, -2760.0 + 12.0*fz + 6.0*rz,
           rotY=310.0, scale=1.02, variant="bronze_patina", why="Heritage double lantern lighting Amer Road corner")


def fix_7_khazano_hairpin_n(wb: Pass5Builder):
    # z07_g03 (615,-2605) hdg 130: forested Aravalli overlook + hilltop chhatri terrace
    wb.forest_cone(507, 615.0, -2605.0, 130.0, 15.0, 95.0, 34.0, 48, 16,
                   "Lush Aravalli woodland blanketing Khazano upper hairpin escarpment",
                   "Aravalli quartzite outcrop on Khazano upper escarpment", include_gulmohar=True)
    fx, fz = math.sin(math.radians(130.0)), -math.cos(math.radians(130.0))
    wb.add("heritage.chhatri.dome8.b", 615.0 + 16.0*fx + 4.0, -2605.0 + 16.0*fz - 2.0,
           rotY=130.0, scale=1.04, variant="buff_sandstone",
           why="Carved sandstone valley-overlook chhatri crowning Khazano upper hairpin")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 615.0 + 11.5*fx + 1.5, -2605.0 + 11.5*fz - 1.5,
           rotY=130.0, scale=1.0, variant="amber_flame",
           why="Forged-iron ceremonial brazier framing Khazano valley overlook")
    wb.add("lights.post.heritage.chhatri.a", 615.0 + 12.0*fx - 3.5, -2605.0 + 12.0*fz + 3.5,
           rotY=130.0, scale=1.02, variant="buff_sandstone",
           why="Heritage sandstone chhatri lantern illuminating Khazano overlook trail")


def fix_8_khazano_hairpin_s(wb: Pass5Builder):
    # z07_g04 (675,-2255) hdg 115: dense Aravalli woodland + ridge watchtower
    wb.forest_cone(508, 675.0, -2255.0, 115.0, 13.0, 95.0, 34.0, 52, 18,
                   "Dense Aravalli forest clothing Khazano lower hairpin hillside",
                   "Aravalli quartzite crag boulder anchoring Khazano hillside", include_gulmohar=True)
    fx, fz = math.sin(math.radians(115.0)), -math.cos(math.radians(115.0))
    wb.add("heritage.fort.bastion.round.full.a", 675.0 + 28.0*fx, -2255.0 + 28.0*fz - 6.0,
           rotY=115.0, scale=1.06, variant="aged_ochre",
           why="Stone valley watchtower bastion guarding Khazano lower hairpin")


def fix_9_escarpment_c10_3_reserve(wb: Pass5Builder):
    # z07_g05 (220,-2600) hdg 100: transform empty desert plateau into sacred forest reserve & shrine
    wb.forest_cone(509, 220.0, -2600.0, 100.0, 14.0, 100.0, 36.0, 56, 18,
                   "Jaigarh West Aravalli Forest Reserve woodland canopy",
                   "Aravalli red quartzite outcrop in western escarpment forest", include_gulmohar=True)
    fx, fz = math.sin(math.radians(100.0)), -math.cos(math.radians(100.0))
    wb.add("handmade_p5w3.temple.charan_mandir.a", 220.0 + 24.0*fx, -2600.0 + 24.0*fz,
           rotY=280.0, scale=0.98, variant="ochre_hill_shrine",
           why="Aravalli forest hilltop shikhara shrine anchoring c10_3 escarpment sanctuary")
    wb.add("heritage.chhatri.garden.bench.a", 220.0 + 14.0*fx - 2.0, -2600.0 + 14.0*fz - 5.5,
           rotY=160.0, scale=1.02, variant="buff_sandstone",
           why="Shaded sandstone rest pavilion along Aravalli forest trail")
    wb.add("lights.post.heritage.chhatri.a", 220.0 + 15.0*fx + 1.0, -2600.0 + 15.0*fz + 4.5,
           rotY=100.0, scale=1.02, variant="buff_sandstone",
           why="Sandstone heritage trail lantern guiding pilgrims to escarpment shrine")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 220.0 + 18.0*fx, -2600.0 + 18.0*fz - 3.0,
           rotY=100.0, scale=1.04, why="Sandstone marigold flowerbed bordering forest shrine approach")


def fix_10_escarpment_c10_4_outpost(wb: Pass5Builder):
    # z07_g06 (240,-2200) hdg 95: transform empty desert plateau into hilltop fort outpost & grove
    wb.forest_cone(510, 240.0, -2200.0, 95.0, 14.0, 100.0, 36.0, 56, 18,
                   "Aravalli escarpment woodland blanketing c10_4 hilltop plateau",
                   "Aravalli quartzite crag boulder on c10_4 escarpment plateau", include_gulmohar=True)
    fx, fz = math.sin(math.radians(95.0)), -math.cos(math.radians(95.0))
    wb.add("heritage.fort.bastion.round.full.a", 240.0 + 24.0*fx, -2200.0 + 24.0*fz - 4.0,
           rotY=275.0, scale=1.08, variant="aged_ochre",
           why="Jaigarh outer-ring hilltop fort watchtower anchoring c10_4 escarpment")
    wb.add("heritage.chhatri.baradari.a", 240.0 + 22.0*fx, -2200.0 + 22.0*fz + 7.5,
           rotY=275.0, scale=1.02, variant="buff_sandstone",
           why="Open-pillared Rajput hilltop baradari pavilion beside c10_4 watchtower")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 240.0 + 15.0*fx, -2200.0 + 15.0*fz - 2.5,
           rotY=95.0, scale=1.0, variant="amber_flame",
           why="Forged-iron watchfire brazier marking c10_4 hilltop fort outpost")
    wb.add("lights.post.heritage.chhatri.a", 240.0 + 15.0*fx, -2200.0 + 15.0*fz + 4.5,
           rotY=95.0, scale=1.02, variant="buff_sandstone",
           why="Heritage sandstone lantern lighting c10_4 escarpment outpost")


def main():
    wb = Pass5Builder()
    fix_1_north_rampart_hills(wb)
    fix_2_c13_2_foothill_bazaar(wb)
    fix_3_ghati_switchback_forest(wb)
    fix_4_c11_2_ridge_forest(wb)
    fix_5_c13_3_gujarghati_street(wb)
    fix_6_c13_3_market_corner(wb)
    fix_7_khazano_hairpin_n(wb)
    fix_8_khazano_hairpin_s(wb)
    fix_9_escarpment_c10_3_reserve(wb)
    fix_10_escarpment_c10_4_outpost(wb)
    wb.save_all()
    print(f"Pass 5 complete: +{wb.added} added, -{wb.removed} removed, {wb.skipped} collision-skipped")


if __name__ == "__main__":
    main()
