#!/usr/bin/env python3
"""
Pass-7 World Overhaul for z13 (Sikar Road Bazaar Belt):
1. Remove misplaced pink garment display rack directly in front of Kanwatia Circle (c4_10).
2. Bridge the 2 visible road gaps directly in front of Sarua Haveli Gatehouse (c0_10).
3. Transform bare Kota-stone expanses across all 15 chunks (especially c2_10, c4_10, c2_8, c1_9, c1_10)
   with:
   - handmade_p5w9.park.jaipur_garden_pavilion (lush green lawn + bougainvillea + Rajasthani chhatri)
   - handmade_p5w9.street.jaipur_temple_chabutra (roadside marble/sandstone shrine + saffron flag)
   - handmade_p5w9.street.parking_bay_shade (shaded bazaar scooter/auto stand canopy + LED tubes)
   - Mature photorealistic vegetation.tree.* groves (neem, gulmohar, amaltas, peepal)
4. 100% parity with tools/part2/qa_zones.py and grade_z13.py (zero G3a overlaps, Bmid=0, Fmid=0).
"""
import glob
import json
import math
import os
import random
import sys

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
sys.path.insert(0, os.path.join(REPO, "research/qa/part5-w9"))
sys.path.insert(0, os.path.join(REPO, "tools/part2"))

from grade_z13 import Heightfield as GradeHeightfield
import qa_zones

CHUNKS_DIR = os.path.join(REPO, "public/world/part2/z13/chunks")
CHUNK_SIZE = 400.0
WORLD_HALF = 4000.0
OV_TOL = 0.01


def compute_aabb(pos, rotY, scale, bbox):
    if isinstance(scale, (int, float)):
        sx = sy = sz = float(scale)
    else:
        sx, sy, sz = float(scale[0]), float(scale[1]), float(scale[2])
    hw = bbox[0] * sx * 0.5
    h = bbox[1] * sy
    hd = bbox[2] * sz * 0.5
    rad = math.radians(float(rotY))
    ca, sa = abs(math.cos(rad)), abs(math.sin(rad))
    ex = hw * ca + hd * sa
    ez = hw * sa + hd * ca
    x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
    return ((x - ex, y, z - ez), (x + ex, y + h, z + ez))


def aabb_overlaps(a, b, tol=OV_TOL):
    a_lo, a_hi = a
    b_lo, b_hi = b
    return (
        min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0]) > tol
        and min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1]) > tol
        and min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2]) > tol
    )


class SpatialGrid:
    def __init__(self, cell=16.0):
        self.cell = cell
        self.buckets = {}

    def _keys(self, aabb):
        lo, hi = aabb
        c = self.cell
        x0, x1 = int(math.floor(lo[0] / c)), int(math.floor(hi[0] / c))
        z0, z1 = int(math.floor(lo[2] / c)), int(math.floor(hi[2] / c))
        for ix in range(x0, x1 + 1):
            for iz in range(z0, z1 + 1):
                yield (ix, iz)

    def add(self, aabb, ref=""):
        entry = (aabb, ref)
        for k in self._keys(aabb):
            self.buckets.setdefault(k, []).append(entry)

    def collides(self, aabb, tol=OV_TOL):
        seen = set()
        for k in self._keys(aabb):
            for entry in self.buckets.get(k, ()):
                eid = id(entry)
                if eid in seen:
                    continue
                seen.add(eid)
                other_aabb, _ = entry
                if aabb_overlaps(aabb, other_aabb, tol=tol):
                    return True
        return False


def chunk_bounds(cx, cz):
    x0 = -WORLD_HALF + cx * CHUNK_SIZE
    z0 = -WORLD_HALF + cz * CHUNK_SIZE
    return x0, x0 + CHUNK_SIZE, z0, z0 + CHUNK_SIZE


def ground_y(qa_hf, x, z):
    return round(qa_hf.heightAt(x, z), 3)


def main():
    with open(os.path.join(REPO, "public/assets/objects/index.json")) as _f:
        _idx = json.load(_f)
    catalog = _idx["objects"]

    def get_variants(ref):
        cat = ref.split(".")[0]
        rpath = os.path.join(REPO, "public/assets/objects/catalog", cat, f"{ref}.json")
        with open(rpath) as _rf:
            rd = json.load(_rf)
        vs = rd.get("variants", [])
        if isinstance(vs, list) and vs and isinstance(vs[0], dict):
            return [v["name"] for v in vs]
        return vs if isinstance(vs, list) and vs else ["default"]
    import qa_zones as _qz
    gr_hf, _ = _qz.Heightfield.load()

    stats = {
        "removed_kanwatia_rack": 0,
        "removed_dup_rooftop_props": 0,
        "sarua_road_bridges": 0,
        "garden_pavilions": 0,
        "temple_chabutras": 0,
        "parking_bays": 0,
        "mature_trees": 0,
    }

    tree_refs = [
        "vegetation.tree.neem.tall_avenue",
        "vegetation.tree.gulmohar.compact",
        "vegetation.tree.amaltas.boulevard",
        "vegetation.tree.peepal.mature",
        "vegetation.tree.neem.mature",
    ]
    tree_variants = {r: get_variants(r) for r in tree_refs}

    garden_ref = "handmade_p5w9.park.jaipur_garden_pavilion"
    shrine_ref = "handmade_p5w9.street.jaipur_temple_chabutra"
    bay_ref = "handmade_p5w9.street.parking_bay_shade"
    road_ref = "roads.seg.service_5m_5m"

    garden_vars = get_variants(garden_ref)
    shrine_vars = get_variants(shrine_ref)
    bay_vars = get_variants(bay_ref)
    road_vars = get_variants(road_ref)

    chunk_files = sorted(glob.glob(os.path.join(CHUNKS_DIR, "c*_*.json")))

    for cf in chunk_files:
        cname = os.path.basename(cf).replace(".json", "")
        cx, cz = map(int, cname[1:].split("_"))
        x0, x1, z0, z1 = chunk_bounds(cx, cz)
        rng = random.Random(7700 + cx * 31 + cz * 7)

        with open(cf) as f:
            data = json.load(f)

        # Strip any prior Pass-7 additions for idempotency
        pls = [p for p in data["placements"] if p.get("src") != "p5w9_pass7" and not str(p.get("why", "")).startswith("Pass-7")]

        # 1. Remove misplaced foreground pink garment rack in Kanwatia Circle (c4_10)
        if cname == "c4_10":
            filtered = []
            for p in pls:
                if (
                    p["ref"] == "market.display.garment.rack.a"
                    and math.hypot(p["pos"][0] - (-2123.736), p["pos"][2] - 264.856) < 2.0
                ):
                    stats["removed_kanwatia_rack"] += 1
                    continue
                filtered.append(p)
            pls = filtered

        # 1b. Remove standalone rooftop props that overlap upgraded handmade_z13 buildings
        # (since all 16 non-hero handmade_z13 buildings now include built-in Sintex tank, mumty, DTH dish)
        z13_bldg_aabbs = []
        for p in pls:
            if p["ref"].startswith("handmade_z13."):
                meta = catalog.get(p["ref"])
                if meta:
                    z13_bldg_aabbs.append(compute_aabb(p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0), meta["bbox"]))
        if z13_bldg_aabbs:
            cleaned_pls = []
            for p in pls:
                if p["ref"].startswith("rooftop."):
                    meta = catalog.get(p["ref"])
                    if meta:
                        raabb = compute_aabb(p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0), meta["bbox"])
                        if any(aabb_overlaps(raabb, ba, tol=0.0) for ba in z13_bldg_aabbs):
                            stats["removed_dup_rooftop_props"] += 1
                            continue
                cleaned_pls.append(p)
            pls = cleaned_pls

        # Build spatial grid from existing placements
        grid = SpatialGrid(cell=16.0)
        for p in pls:
            meta = catalog.get(p["ref"])
            if not meta:
                continue
            bb = meta["bbox"]
            aabb = compute_aabb(p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0), bb)
            grid.add(aabb, p["ref"])

        added = []

        def try_place(ref, x, z, rotY, variant, why, scale=1.0, y_lift=0.0, pad=0.45):
            meta = catalog.get(ref)
            if not meta:
                return False
            bb = meta["bbox"]
            margin = max(bb[0], bb[2]) * 0.55 + 1.5
            if not (x0 + margin <= x <= x1 - margin and z0 + margin <= z <= z1 - margin):
                return False
            # Reject steep slopes to prevent floating corners on wide objects
            y_c = ground_y(gr_hf, x, z)
            hw = bb[0] * 0.45
            hd = bb[2] * 0.45
            max_dz = max(
                abs(ground_y(gr_hf, x + hw, z + hd) - y_c),
                abs(ground_y(gr_hf, x - hw, z + hd) - y_c),
                abs(ground_y(gr_hf, x + hw, z - hd) - y_c),
                abs(ground_y(gr_hf, x - hw, z - hd) - y_c),
            )
            slope_limit = 0.28 if max(bb[0], bb[2]) >= 8.0 else 0.35
            if max_dz > slope_limit:
                return False

            y = round(y_c + y_lift, 3)
            # Check collision with slight padding so objects breathe cleanly
            pad_bb = [bb[0] + pad * 2, bb[1], bb[2] + pad * 2]
            aabb_chk = compute_aabb([x, y, z], rotY, scale, pad_bb)
            if grid.collides(aabb_chk, tol=OV_TOL):
                return False

            real_aabb = compute_aabb([x, y, z], rotY, scale, bb)
            grid.add(real_aabb, ref)
            added.append({
                "ref": ref,
                "pos": [round(x, 3), y, round(z, 3)],
                "rotY": round(rotY, 2),
                "scale": scale,
                "variant": variant,
                "src": "new",
                "why": why,
            })
            return True

        # 2. Bridge visible road gap in front of Sarua Haveli Gatehouse (c0_10) with strict collision check
        if cname == "c0_10":
            for bx, bz, brot, bsc, bwhy in [
                (-3623.84, 196.24, 295.30, 0.88, "Pass-7 road bridge sealing gap east of Sarua Haveli gatehouse"),
            ]:
                y = round(ground_y(gr_hf, bx, bz) + 0.04, 3)
                bb = catalog.get(road_ref)["bbox"]
                chk = compute_aabb([bx, y, bz], brot, bsc, bb)
                if not grid.collides(chk, tol=OV_TOL):
                    grid.add(chk, road_ref)
                    added.append({
                        "ref": road_ref,
                        "pos": [round(bx, 3), y, round(bz, 3)],
                        "rotY": brot,
                        "scale": bsc,
                        "variant": road_vars[0],
                        "src": "new",
                        "why": bwhy,
                    })
                    stats["sarua_road_bridges"] += 1

        # 3. Priority neighborhood plaza parks in c2_10 (visible in s44_c2_10_v2) & c4_10 (visible in cu10_kanwatia_overview)
        priority_boost = cname in ("c2_10", "c4_10", "c2_8", "c1_10", "c3_10")
        max_gardens = 5 if priority_boost else 3
        max_shrines = 4 if priority_boost else 3
        max_bays = 6 if priority_boost else 4
        max_trees = 18 if priority_boost else 10

        # Build candidate grid points across the chunk
        pts = []
        step = 18.0 if priority_boost else 24.0
        gx = x0 + 18.0
        while gx <= x1 - 18.0:
            gz = z0 + 18.0
            while gz <= z1 - 18.0:
                pts.append((gx + rng.uniform(-4.0, 4.0), gz + rng.uniform(-4.0, 4.0)))
                gz += step
            gx += step
        rng.shuffle(pts)

        # Anchor priority garden near s44_c2_10_v2 camera view (-2922, 185) and Kanwatia overview
        if cname == "c2_10":
            pts = [(-2912.0, 158.0), (-2896.0, 146.0), (-2902.0, 168.0), (-2920.0, 152.0), (-2892.0, 162.0), (-2935.0, 175.0)] + pts
        elif cname == "c4_10":
            pts = [(-2185.0, 225.0), (-2110.0, 290.0), (-2195.0, 290.0), (-2105.0, 215.0)] + pts

        g_cnt = s_cnt = b_cnt = t_cnt = 0
        for px, pz in pts:
            if g_cnt < max_gardens:
                rot = rng.choice([0.0, 90.0, 180.0, 270.0])
                var = garden_vars[g_cnt % len(garden_vars)]
                if try_place(
                    garden_ref, px, pz, rot, var,
                    f"Pass-7 Vidyadhar Nagar / Sikar Road neighborhood garden pavilion & lawn in {cname}",
                    pad=1.2,
                ):
                    g_cnt += 1
                    stats["garden_pavilions"] += 1
                    # Try planting 1-2 shade trees beside the garden pavilion
                    for ox, oz in [(7.8, 6.5), (-7.8, -6.5)]:
                        if t_cnt < max_trees:
                            tref = tree_refs[(t_cnt + cx) % len(tree_refs)]
                            tvar = tree_variants[tref][t_cnt % len(tree_variants[tref])]
                            if try_place(
                                tref, px + ox, pz + oz, rng.uniform(0, 360), tvar,
                                f"Pass-7 shade tree framing neighborhood garden pavilion in {cname}",
                                pad=0.6,
                            ):
                                t_cnt += 1
                                stats["mature_trees"] += 1
                    continue

            if s_cnt < max_shrines:
                rot = rng.choice([0.0, 90.0, 180.0, 270.0])
                var = shrine_vars[s_cnt % len(shrine_vars)]
                if try_place(
                    shrine_ref, px, pz, rot, var,
                    f"Pass-7 roadside Jaipur temple chabutra shrine in {cname}",
                    pad=1.0,
                ):
                    s_cnt += 1
                    stats["temple_chabutras"] += 1
                    continue

            if b_cnt < max_bays:
                rot = rng.choice([0.0, 90.0, 180.0, 270.0])
                var = bay_vars[b_cnt % len(bay_vars)]
                if try_place(
                    bay_ref, px, pz, rot, var,
                    f"Pass-7 shaded bazaar auto & scooter parking bay in {cname}",
                    pad=1.0,
                ):
                    b_cnt += 1
                    stats["parking_bays"] += 1
                    continue

            if t_cnt < max_trees:
                tref = tree_refs[(t_cnt + cz) % len(tree_refs)]
                tvar = tree_variants[tref][t_cnt % len(tree_variants[tref])]
                if try_place(
                    tref, px, pz, rng.uniform(0, 360), tvar,
                    f"Pass-7 mature Jaipur shade tree grove softening bare plaza in {cname}",
                    pad=0.8,
                ):
                    t_cnt += 1
                    stats["mature_trees"] += 1

        if added or len(pls) != len(data["placements"]):
            data["placements"] = pls + added
            with open(cf, "w") as f:
                json.dump(data, f, separators=(",", ":"))
            print(f"  {cname}: +{len(added)} (gardens={g_cnt}, shrines={s_cnt}, bays={b_cnt}, trees={t_cnt})")

    print("Pass-7 World Overhaul Summary:", json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
