#!/usr/bin/env python3
"""
Pass 6 GTA-6 Skyline Forestation, Rampart Flanks & Mountain Highway Overlook
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Upgrades all 6 audited rampart, highway, and aerial skyline frames:
  1. z03_h12_rampart_west (c11_1): forest both flanks of West Rampart + hillside sentry chhatri.
  2. z03_h13_rampart_east (c12_0): blanket the 65%-bald right hillside with Aravalli woodland & boulders.
  3. z03_g02_c10_2_float (c10_2): scenic Nahargarh-Jaigarh highway overlook (chhatri, chai tapri, trees, lamps).
  4. z03_sky01_fort_crown_east (c13_1): populate barren foreground-left plaza with Jaipur verandas & hill forest.
  5. z03_sky02_fort_ridge_south (c11_2): mantle the massive bare south ridge mountainsides in 110+ Aravalli trees.
  6. z07_sky01_valley_from_ridge (c11_3): mantle the foreground/midground Khazana valley walls in 100+ Aravalli trees.

100% idempotent (strips prior `[P5W3-P6]` tagged placements before rebuilding).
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
P6_TAG = "[P5W3-P6] "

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


class Pass6Builder:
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
                if not str(p.get("why", "")).startswith(P6_TAG)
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
        for och, blist in self.boxes.items():
            for b in blist:
                if boxes_overlap(box, b, pad=0.08):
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
                "why": P6_TAG + why,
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
        rng = random.Random(seed)
        tpool = TREE_REFS if include_gulmohar else TREE_REFS[:3]
        for i in range(n_trees):
            d = rng.uniform(d_min, d_max)
            ang = math.radians(hdg_deg + rng.uniform(-spread_deg, spread_deg))
            tx = cx + d * math.sin(ang)
            tz = cz - d * math.cos(ang)
            self.add(tpool[i % len(tpool)], tx, tz, rotY=rng.uniform(0, 360),
                     scale=rng.uniform(0.95, 1.14), why=why_tree)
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


def fix_1_west_rampart(wb: Pass6Builder):
    # z03_h12 (495,-3515) hdg 15: forest right (east) inner slope & left outer flank
    wb.forest_cone(601, 495.0, -3515.0, 36.0, 12.0, 75.0, 18.0, 28, 10,
                   "Aravalli hillside forest clothing Jaigarh West Rampart inner flank",
                   "Aravalli quartzite outcrop beside Jaigarh West Rampart", include_gulmohar=True)
    wb.forest_cone(602, 495.0, -3515.0, 352.0, 14.0, 75.0, 14.0, 18, 6,
                   "Aravalli ridge forest clothing Jaigarh West Rampart outer slope",
                   "Aravalli boulder anchoring Jaigarh West Rampart outer flank")
    wb.add("heritage.chhatri.dome8.b", 507.5, -3532.0, rotY=15.0, scale=1.0,
           variant="buff_sandstone", why="Sandstone sentry chhatri overlooking Jaigarh West Rampart")


def fix_2_east_rampart(wb: Pass6Builder):
    # z03_h13 (872,-3842) hdg 110: forest the huge 65%-bald right hillside (SE)
    wb.forest_cone(603, 872.0, -3842.0, 128.0, 12.0, 95.0, 26.0, 40, 14,
                   "Lush Aravalli woodland blanketing Jaigarh East Rampart southern hillside",
                   "Aravalli quartzite crag boulder along Jaigarh East Rampart flank", include_gulmohar=True)
    wb.add("heritage.chhatri.dome8.b", 894.0, -3858.0, rotY=110.0, scale=1.02,
           variant="buff_sandstone", why="Lookout sandstone chhatri on Jaigarh East Rampart spur")


def fix_3_c10_2_highway_overlook(wb: Pass6Builder):
    # z03_g02 (300,-3014) hdg 48: dress Nahargarh-Jaigarh scenic highway overlook
    fx, fz = math.sin(math.radians(48.0)), -math.cos(math.radians(48.0))
    rx, rz = -fz, fx
    # Foreground-left & shoulder scenic overlook props (off asphalt road)
    wb.add("heritage.chhatri.garden.bench.a", 300.0 + 13.0*fx - 5.5*rx, -3014.0 + 13.0*fz - 5.5*rz,
           rotY=138.0, scale=1.0, variant="buff_sandstone",
           why="Shaded sandstone scenic overlook chhatri bench along Nahargarh-Jaigarh road")
    wb.add("market.cart.chai.tapri.a", 300.0 + 18.0*fx - 6.0*rx, -3014.0 + 18.0*fz - 6.0*rz,
           rotY=138.0, scale=1.02, why="Hilltop masala chai tapri serving Nahargarh-Jaigarh scenic highway")
    wb.add("lights.post.heritage.chhatri.a", 300.0 + 11.0*fx - 4.2*rx, -3014.0 + 11.0*fz - 4.2*rz,
           rotY=48.0, scale=1.02, variant="buff_sandstone",
           why="Heritage sandstone lantern lighting Nahargarh-Jaigarh scenic highway")
    wb.add("lights.post.heritage.chhatri.a", 300.0 + 23.0*fx - 4.5*rx, -3014.0 + 23.0*fz - 4.5*rz,
           rotY=48.0, scale=1.02, variant="buff_sandstone",
           why="Paired sandstone lantern lighting Nahargarh-Jaigarh scenic highway")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 300.0 + 15.5*fx - 4.0*rx, -3014.0 + 15.5*fz - 4.0*rz,
           rotY=48.0, scale=1.04, why="Sandstone planter framing Nahargarh-Jaigarh highway overlook")
    # Lush Aravalli trees on both highway embankments
    wb.forest_cone(604, 300.0, -3014.0, 26.0, 14.0, 75.0, 16.0, 26, 8,
                   "Aravalli hillside trees shading west embankment of Nahargarh-Jaigarh highway",
                   "Aravalli quartzite boulder along Nahargarh-Jaigarh highway", include_gulmohar=True)
    wb.forest_cone(605, 300.0, -3014.0, 68.0, 22.0, 85.0, 16.0, 22, 8,
                   "Aravalli valley trees clothing east dropoff below Nahargarh-Jaigarh highway",
                   "Aravalli boulder on highway dropoff slope")


def fix_4_sky01_fort_crown_east(wb: Pass6Builder):
    # z03_sky01 (1420,-3520) hdg 265 (looking West -x): populate barren foreground-left plaza & hills
    # Foreground-left urban terrace (SW of camera: x=1330..1398, z=-3512..-3465)
    for i, (bx, bz) in enumerate([
        (1388.0, -3496.0), (1376.0, -3492.0), (1364.0, -3488.0),
        (1385.0, -3480.0), (1372.0, -3476.0), (1358.0, -3474.0),
        (1346.0, -3486.0), (1334.0, -3484.0),
    ]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=175.0, scale=1.02,
               variant=var, why="Jaigarh foothill terracotta veranda block filling east skyline foreground")
    # Lush boulevard & hillside trees across the foreground-left and mid-distance hills
    wb.forest_cone(606, 1420.0, -3520.0, 245.0, 22.0, 140.0, 24.0, 48, 12,
                   "Gulmohar, Amaltas and Neem trees enriching Jaigarh east skyline foreground",
                   "Aravalli quartzite outcrop in east skyline foreground", include_gulmohar=True)
    wb.forest_cone(607, 1420.0, -3520.0, 268.0, 120.0, 320.0, 28.0, 56, 14,
                   "Dense Aravalli forest mantling Jaigarh Fort eastern approach hills",
                   "Aravalli ridge boulder on Jaigarh eastern hills")


def fix_5_sky02_fort_ridge_south(wb: Pass6Builder):
    # z03_sky02 (620,-2850) hdg 355 (looking North -z): mantle bare south ridge mountainsides
    wb.forest_cone(608, 620.0, -2850.0, 355.0, 30.0, 340.0, 38.0, 110, 24,
                   "Aravalli forest canopy mantling Jaigarh Fort south ridge skyline",
                   "Aravalli quartzite crag on Jaigarh south mountain flank", include_gulmohar=True)


def fix_6_sky01_valley_from_ridge(wb: Pass6Builder):
    # z07_sky01 (560,-2450) hdg 95 (looking East +x): mantle bare foreground/midground valley slopes
    wb.forest_cone(609, 560.0, -2450.0, 95.0, 28.0, 280.0, 38.0, 105, 22,
                   "Dense Aravalli valley forest clothing Khazana western escarpment walls",
                   "Aravalli quartzite outcrop on Khazana valley escarpment", include_gulmohar=True)


def main():
    wb = Pass6Builder()
    fix_1_west_rampart(wb)
    fix_2_east_rampart(wb)
    fix_3_c10_2_highway_overlook(wb)
    fix_4_sky01_fort_crown_east(wb)
    fix_5_sky02_fort_ridge_south(wb)
    fix_6_sky01_valley_from_ridge(wb)
    wb.save_all()
    print(f"Pass 6 complete: +{wb.added} added, -{wb.removed} removed, {wb.skipped} collision-skipped")


if __name__ == "__main__":
    main()
