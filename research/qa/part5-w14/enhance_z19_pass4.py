#!/usr/bin/env python3
"""
Pass-4 Citywide Streetscape & Architectural Enrichment for z19 (Civil Lines & Sindhi Camp Approach).
1. Migrates renamed building refs (shophouse_2f -> bazaar_shop_2f, mohalla_house_2f -> mohalla_block_2f)
   so zero buildings trigger the SurfaceTable blue-pane override.
2. Fixes 2 vision-caught grounding defects (c9_12 floating scooter on steep crease; c9_13 buried fruit cart -> chai stall).
3. Places RSRTC interstate buses cleanly on the Sindhi Camp concourse apron.
4. Systematically populates flat-mesh road verges (mesh_diff <= 0.025, 4.5m seam margin) across all 10 chunks
   with collision-checked, heightmap-snapped Jaipur avenue trees, parked curbside vehicles, and streetscape props.
Idempotent: strips any prior '[P4]' placements before regenerating.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_z19 import Heightfield

REPO = Path(__file__).resolve().parents[3]
CHUNKS_DIR = REPO / "public" / "world" / "part2" / "z19" / "chunks"
INDEX_PATH = REPO / "public" / "assets" / "objects" / "index.json"


class Heightmap:
    def __init__(self):
        self.hf = Heightfield()

    def mesh_diff(self, x: float, z: float) -> float:
        h1 = self.hf.height_at(x, z)
        h2 = self.hf.ground_mesh_height_at(x, z) if hasattr(self.hf, "ground_mesh_height_at") else h1
        return abs(h1 - h2)

    def height_at(self, x: float, z: float) -> float:
        h1 = self.hf.height_at(x, z)
        h2 = self.hf.ground_mesh_height_at(x, z) if hasattr(self.hf, "ground_mesh_height_at") else h1
        return max(h1, h2) + 0.005

    def slope_mag(self, x: float, z: float) -> float:
        dx = (self.height_at(x + 2.0, z) - self.height_at(x - 2.0, z)) / 4.0
        dz = (self.height_at(x, z + 2.0) - self.height_at(x, z - 2.0)) / 4.0
        return math.hypot(dx, dz)


def load_bboxes() -> dict[str, tuple[float, float, float]]:
    idx = json.loads(INDEX_PATH.read_text())
    objs = idx.get("objects", idx) if isinstance(idx, dict) else idx
    out = {}
    if isinstance(objs, dict):
        for k, v in objs.items():
            b = v.get("bbox", [1.0, 1.0, 1.0])
            out[k] = (float(b[0]), float(b[1]), float(b[2]))
    else:
        for v in objs:
            b = v.get("bbox", [1.0, 1.0, 1.0])
            out[v["id"]] = (float(b[0]), float(b[1]), float(b[2]))
    return out


def aabb_2d(x: float, z: float, w: float, d: float, rot_deg: float, pad: float = 0.25) -> tuple[float, float, float, float]:
    rad = math.radians(rot_deg)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    hx = 0.5 * (w * c + d * s) + pad
    hz = 0.5 * (w * s + d * c) + pad
    return (x - hx, z - hz, x + hx, z + hz)


class SpatialGrid:
    def __init__(self, cell: float = 16.0):
        self.cell = cell
        self.buckets: dict[tuple[int, int], list[tuple[float, float, float, float, str]]] = {}

    def _cells(self, x0: float, z0: float, x1: float, z1: float):
        cx0, cz0 = int(math.floor(x0 / self.cell)), int(math.floor(z0 / self.cell))
        cx1, cz1 = int(math.floor(x1 / self.cell)), int(math.floor(z1 / self.cell))
        for cx in range(cx0, cx1 + 1):
            for cz in range(cz0, cz1 + 1):
                yield (cx, cz)

    def add(self, box: tuple[float, float, float, float], tag: str):
        item = (*box, tag)
        for k in self._cells(*box):
            self.buckets.setdefault(k, []).append(item)

    def overlaps(self, box: tuple[float, float, float, float], ignore_tags: set[str] | None = None) -> bool:
        x0, z0, x1, z1 = box
        for k in self._cells(x0, z0, x1, z1):
            for bx0, bz0, bx1, bz1, tag in self.buckets.get(k, ()):
                if ignore_tags and tag in ignore_tags:
                    continue
                if x0 < bx1 and x1 > bx0 and z0 < bz1 and z1 > bz0:
                    return True
        return False


TREE_REFS = [
    "vegetation.tree.amaltas.slender",
    "vegetation.tree.gulmohar.compact",
    "vegetation.tree.amaltas.park",
    "vegetation.tree.date_palm.fruiting",
    "vegetation.tree.jamun.courtyard",
    "vegetation.tree.date_palm.tall_leaning",
    "vegetation.tree.gulmohar.young",
    "vegetation.tree.amaltas.young",
    "vegetation.tree.arjuna.young",
    "vegetation.tree.jamun.young",
    "vegetation.tree.date_palm.single",
    "vegetation.tree.palm.avenue_slim",
]

VEHICLE_REFS = [
    "vehicles.car.ambassador.classic.a",
    "vehicles.car.hatch.small.a",
    "vehicles.car.sedan.compact.a",
    "vehicles.auto.cng.green.a",
    "vehicles.auto.decorated.a",
    "vehicles.scooter.activa.a",
    "vehicles.scooter.chetak.vintage.a",
    "vehicles.cyclerickshaw.decorated.a",
    "vehicles.moto.enfield.classic.a",
    "vehicles.car.hatch.modern.a",
    "vehicles.car.ambassador.vintage.a",
    "vehicles.scooter.vespa.retro.a",
]

PROP_REFS = [
    "handmade_p5w14.prop.garden_lawn_bed.a",
    "handmade_p5w14.prop.bazaar_chai_stall.a",
    "street.bench.castiron.garden.a",
    "street.bench.castiron.garden.b",
    "street.bench.castiron.garden.c",
    "vegetation.potted.bougainvillea_sandstone",
    "vegetation.potted.areca_terracotta",
    "vegetation.flowerbed.marigold_2m",
    "street.utility.handpump.a",
    "street.bench.wood.slat.a",
    "vegetation.potted.bougainvillea_terracotta",
    "vegetation.potted.marigold_terracotta",
]

CHUNK_BOUNDS = {
    "c5_12": (-2000.0, -1600.0, 800.0, 1200.0),
    "c5_13": (-2000.0, -1600.0, 1200.0, 1600.0),
    "c6_12": (-1600.0, -1200.0, 800.0, 1200.0),
    "c6_13": (-1600.0, -1200.0, 1200.0, 1600.0),
    "c7_12": (-1200.0, -800.0, 800.0, 1200.0),
    "c7_13": (-1200.0, -800.0, 1200.0, 1600.0),
    "c8_12": (-800.0, -400.0, 800.0, 1200.0),
    "c8_13": (-800.0, -400.0, 1200.0, 1600.0),
    "c9_12": (-400.0, 0.0, 800.0, 1200.0),
    "c9_13": (-400.0, 0.0, 1200.0, 1600.0),
}


def main():
    hm = Heightmap()
    bboxes = load_bboxes()
    rng = random.Random(14042026)

    total_renamed = 0
    total_added = 0

    for chunk_name, (x_min, x_max, z_min, z_max) in sorted(CHUNK_BOUNDS.items()):
        cpath = CHUNKS_DIR / f"{chunk_name}.json"
        data = json.loads(cpath.read_text())
        raw_pls = data.get("placements", [])

        pls = []
        for pl in raw_pls:
            if str(pl.get("why", "")).startswith("[P4]"):
                continue
            ref = pl["ref"]
            # Fix vision-caught c9_12 floating scooter on steep crease
            if chunk_name == "c9_12" and ref == "vehicles.scooter.chetak.vintage.a" and abs(pl["pos"][0] - (-187.5)) < 1.0:
                continue
            # Fix vision-caught c9_13 buried fruit cart -> swap to grounded chai stall
            if chunk_name == "c9_13" and ref == "market.cart.bicycle.fruit.a" and abs(pl["pos"][0] - (-240.0)) < 1.0:
                pl["ref"] = "handmade_p5w14.prop.bazaar_chai_stall.a"
                pl["pos"][1] = round(hm.height_at(pl["pos"][0], pl["pos"][2]), 4)
                pl["rotY"] = 180.0
                pl["variant"] = "auto"
                pl["why"] = "[P5W14-P4] Grounded Jaipur chai & namkeen stall along Vishnu Marg Purani Basti"
            elif ref == "handmade_p5w14.bldg.shophouse_2f.a":
                pl["ref"] = "handmade_p5w14.bldg.bazaar_shop_2f.a"
                total_renamed += 1
            elif ref == "handmade_p5w14.bldg.mohalla_house_2f.a":
                pl["ref"] = "handmade_p5w14.bldg.mohalla_block_2f.a"
                total_renamed += 1
            pls.append(pl)

        grid = SpatialGrid(16.0)
        road_segs = []
        for pl in pls:
            ref = pl["ref"]
            px, py, pz = pl["pos"]
            rot = float(pl.get("rotY", 0.0))
            sc = pl.get("scale", 1.0)
            if isinstance(sc, list):
                sx, sz = float(sc[0]), float(sc[2])
            else:
                sx = sz = float(sc)
            bw, _, bd = bboxes.get(ref, (2.0, 2.0, 2.0))
            bw *= sx
            bd *= sz
            if ref.startswith("roads.seg."):
                road_segs.append((px, pz, bw, bd, rot, ref))
                grid.add(aabb_2d(px, pz, bw, bd, rot, pad=0.45), "road")
            elif "plaza_kota" in ref:
                grid.add(aabb_2d(px, pz, bw, bd, rot, pad=0.0), "plaza")
            else:
                grid.add(aabb_2d(px, pz, bw, bd, rot, pad=0.45), "solid")

        added_here = 0

        def try_place(ref: str, x: float, z: float, rot: float, variant: str, why: str, pad: float = 0.45, allow_on_road: bool = False) -> bool:
            nonlocal added_here
            if not (x_min + 4.5 <= x <= x_max - 4.5 and z_min + 4.5 <= z <= z_max - 4.5):
                return False
            if hm.slope_mag(x, z) > 0.12 or hm.mesh_diff(x, z) > 0.025:
                return False
            bw, _, bd = bboxes.get(ref, (2.0, 2.0, 2.0))
            box = aabb_2d(x, z, bw, bd, rot, pad=pad)
            ignore = {"plaza", "road"} if allow_on_road else {"plaza"}
            if grid.overlaps(box, ignore_tags=ignore):
                return False
            y = round(hm.height_at(x, z), 4)
            pls.append({
                "ref": ref,
                "pos": [round(x, 3), y, round(z, 3)],
                "rotY": round(rot % 360.0, 1),
                "scale": 1.0,
                "variant": variant,
                "src": "new",
                "why": f"[P4] {why}",
            })
            grid.add(box, "solid")
            added_here += 1
            return True

        if chunk_name == "c8_13":
            sindhi_bus_targets = [
                (-612.0, 1412.5, 90.0, "rsrtc_express", "RSRTC Express bus parked at Sindhi Camp departure apron"),
                (-615.0, 1393.0, 90.0, "rsrtc_deluxe_blue", "RSRTC Deluxe blue bus parked at Sindhi Camp north apron"),
                (-626.0, 1404.0, 0.0, "rsrtc_volvo_gold", "RSRTC Volvo Gold bus arriving at Sindhi Camp west bay"),
                (-602.0, 1394.0, 90.0, "rsrtc_express", "RSRTC Express bus queuing at Sindhi Camp east bay"),
            ]
            for bx, bz, brot, bvar, bwhy in sindhi_bus_targets:
                placed_b = False
                for r in (0.0, 1.5, 3.0, 4.5, 6.0, 8.0):
                    for ang in range(0, 360, 45):
                        tx = bx + r * math.cos(math.radians(ang))
                        tz = bz + r * math.sin(math.radians(ang))
                        if try_place("handmade_p5w14.vehicle.rsrtc_bus.a", tx, tz, brot, bvar, bwhy, pad=0.35, allow_on_road=False):
                            placed_b = True
                            break
                    if placed_b:
                        break

        rng.shuffle(road_segs)
        tree_idx = veh_idx = prop_idx = 0
        is_lush = chunk_name in ("c5_12", "c5_13", "c6_12", "c6_13", "c7_13")
        max_trees = 44 if is_lush else 28
        max_vehs = 26 if chunk_name in ("c8_13", "c7_13", "c6_13", "c9_13") else 18
        max_props = 24 if chunk_name in ("c8_13", "c7_13", "c9_13", "c6_12") else 16
        t_placed = v_placed = p_placed = 0
        placed_tree_pts: list[tuple[float, float]] = []

        for rx, rz, rw, rd, rrot, rref in road_segs:
            if t_placed >= max_trees and v_placed >= max_vehs and p_placed >= max_props:
                break
            rad = math.radians(rrot)
            nx, nz = math.cos(rad), -math.sin(rad)
            road_hw = 0.5 * min(rw, rd)

            for side in (-1.0, 1.0):
                if t_placed < max_trees and rng.random() < 0.55:
                    tref = TREE_REFS[tree_idx % len(TREE_REFS)]
                    tbw, _, tbd = bboxes.get(tref, (4.0, 6.0, 4.0))
                    off = road_hw + 0.5 * max(tbw, tbd) + 0.85 + rng.uniform(0.0, 1.5)
                    tx = rx + side * nx * off + rng.uniform(-1.2, 1.2)
                    tz = rz + side * nz * off + rng.uniform(-1.2, 1.2)
                    if all((tx - px) ** 2 + (tz - pz) ** 2 >= 13.0 ** 2 for px, pz in placed_tree_pts):
                        if try_place(tref, tx, tz, rng.uniform(0, 360), "auto", f"Avenue canopy tree lining {chunk_name} street verge", pad=0.35):
                            placed_tree_pts.append((tx, tz))
                            t_placed += 1
                            tree_idx += 1
                            continue

                if v_placed < max_vehs and rng.random() < 0.28:
                    off = road_hw + 1.85 + rng.uniform(0.0, 0.7)
                    vx = rx + side * nx * off
                    vz = rz + side * nz * off
                    vref = VEHICLE_REFS[veh_idx % len(VEHICLE_REFS)]
                    vrot = (rrot + (0.0 if side > 0 else 180.0) + rng.uniform(-4.0, 4.0)) % 360.0
                    if try_place(vref, vx, vz, vrot, "auto", f"Curbside Jaipur vehicle parked along {chunk_name} carriageway", pad=0.45):
                        v_placed += 1
                        veh_idx += 1
                        continue

                if p_placed < max_props and rng.random() < 0.24:
                    off = road_hw + 2.3 + rng.uniform(0.0, 1.0)
                    px = rx + side * nx * off
                    pz = rz + side * nz * off
                    pref = PROP_REFS[prop_idx % len(PROP_REFS)]
                    prot = (rrot + (90.0 if side > 0 else -90.0) + rng.uniform(-5.0, 5.0)) % 360.0
                    if try_place(pref, px, pz, prot, "auto", f"Jaipur streetscape furniture/planter on {chunk_name} verge", pad=0.45):
                        p_placed += 1
                        prop_idx += 1

        data["placements"] = pls
        cpath.write_text(json.dumps(data, separators=(",", ":")) + "\n")
        total_added += added_here
        print(f"  {chunk_name}: total={len(pls)} (+{added_here}: trees={t_placed}, vehs={v_placed}, props={p_placed})")

    print(f"Pass-4 complete: renamed {total_renamed} building refs, added {total_added} citywide streetscape placements.")


if __name__ == "__main__":
    main()
