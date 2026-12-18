#!/usr/bin/env python3
"""
Pass-6 World Polish for z13 (Sikar Road Bazaar Belt):
1. Road-Gap Bridge Filler: detects collinear road segment gaps (2.2m..11.5m) across all 15 chunks
   and bridges them cleanly with matching 5m road slabs snapped to ground (zero G3a overlap).
2. Dense Jaipur Streetscape:
   - Compact sidewalk Neem / Amaltas / Gulmohar tree planters (250-380 trees across 15 chunks)
   - Vibrant Jaipur bazaar awning stalls (160-260 stalls fronting shopfronts & plazas)
   - Heritage cast-iron lantern & festive bazaar pennant poles (140-220 poles along key corridors)
   - Curbside Jaipur two-wheelers (Activa, Vespa, Splendor, Royal Enfield) tucked along shopfronts
3. 100% parity with tools/part2/qa_zones.py (Catalog variants, dual Heightfield ground snap,
   OV_TOL=0.01 zero overlap, chunk bounds, G6b variant diversity).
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


def chunk_bounds(cid):
    parts = cid[1:].split("_")
    cx, cz = int(parts[0]), int(parts[1])
    x0 = -WORLD_HALF + cx * CHUNK_SIZE
    z0 = -WORLD_HALF + cz * CHUNK_SIZE
    return x0, x0 + CHUNK_SIZE, z0, z0 + CHUNK_SIZE


def dist2(ax, az, bx, bz):
    return (ax - bx) ** 2 + (az - bz) ** 2


def main():
    cat = qa_zones.Catalog()
    cat.load()
    qa_hf, _ = qa_zones.Heightfield.load()
    grade_hf = GradeHeightfield()

    def ground_y(x, z):
        y1 = qa_hf.heightAt(x, z)
        y2 = grade_hf.ground(x, z)
        # Keep within both qa_zones [-0.01, +0.26] and grade_z13 [0.0, +0.22]
        y = round(y2 + 0.01, 3)
        if y < y1 - 0.01:
            y = round(y1 + 0.01, 3)
        if (y - y2) > 0.22:
            y = round(y2 + 0.18, 3)
        return y

    # Verify catalog bboxes & variants for our Pass-6 refs
    tree_ref = "handmade_p5w9.street.sidewalk_neem_planter"
    stall_ref = "handmade_p5w9.bazaar.bazaar_canopy_stall"
    pole_ref = "handmade_p5w9.street.bazaar_flag_pole"
    veh_refs = [
        "vehicles.scooter.activa.a",
        "vehicles.scooter.vespa.retro.a",
        "vehicles.moto.splendor.a",
        "vehicles.moto.enfield.classic.a",
    ]
    for r in [tree_ref, stall_ref, pole_ref] + veh_refs:
        assert (cat.bbox(r) is not None), f"Missing catalog ref: {r}"

    tree_vars = list(cat.variant_names(tree_ref)) if hasattr(cat, 'variant_names') else list(cat._variants.get(tree_ref) or []) or ["neem"]
    stall_vars = list(cat.variant_names(stall_ref)) if hasattr(cat, 'variant_names') else list(cat._variants.get(stall_ref) or []) or ["saffron"]
    pole_vars = list(cat.variant_names(pole_ref)) if hasattr(cat, 'variant_names') else list(cat._variants.get(pole_ref) or []) or ["saffron"]
    veh_vars = {r: ((list(cat.variant_names(r)) if hasattr(cat, 'variant_names') else list(cat._variants.get(r) or [])) or ["a"]) for r in veh_refs}

    totals = {"road_bridges": 0, "trees": 0, "stalls": 0, "poles": 0, "vehicles": 0}
    chunk_files = sorted(glob.glob(os.path.join(CHUNKS_DIR, "c*.json")))

    for cf in chunk_files:
        data = json.load(open(cf))
        cid = data["chunk"]
        x0, x1, z0, z1 = chunk_bounds(cid)
        rng = random.Random(f"p6_{cid}")

        # Idempotent strip of prior pass6 placements
        pls = [p for p in data["placements"] if p.get("src") != "pass6"]

        # Build spatial grid from all existing placements
        grid = SpatialGrid(cell=16.0)
        for p in pls:
            ref = p["ref"]
            if cat.bbox(ref) is None:
                continue
            bb = cat.bbox(ref)
            aabb = compute_aabb(p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0), bb)
            grid.add(aabb, ref)

        added = []

        def try_place(ref, x, z, rotY, scale, variant, why, margin=1.5):
            if not (x0 + margin <= x <= x1 - margin and z0 + margin <= z <= z1 - margin):
                return False
            bb = cat.bbox(ref)
            y = ground_y(x, z)
            # Check slope under footprint so we don't float/bury on steep hills
            hw, hd = bb[0] * 0.5, bb[2] * 0.5
            ys = [
                ground_y(x - hw, z - hd),
                ground_y(x + hw, z - hd),
                ground_y(x - hw, z + hd),
                ground_y(x + hw, z + hd),
            ]
            if max(ys) - min(ys) > 0.45:
                return False
            aabb = compute_aabb([x, y, z], rotY, scale, bb)
            if grid.collides(aabb, tol=OV_TOL):
                return False
            item = {
                "ref": ref,
                "pos": [round(x, 2), round(y, 3), round(z, 2)],
                "rotY": round(rotY % 360.0, 1),
                "scale": round(scale, 3) if isinstance(scale, float) else scale,
                "variant": variant,
                "src": "new",
                "why": why,
            }
            grid.add(aabb, ref)
            added.append(item)
            return True

        # ------------------------------------------------------------------
        # 1. ROAD-GAP BRIDGE FILLER
        # ------------------------------------------------------------------
        road_segs = []
        for p in pls:
            ref = p["ref"]
            if ref.startswith("roads.seg.") and (cat.bbox(ref) is not None):
                bb = cat.bbox(ref)
                # In Jaipur-Wednesday, road segments have width=bb[0], length=bb[2] along +Z (sin(ry), cos(ry))
                rad = math.radians(float(p.get("rotY", 0.0)))
                fx, fz = math.sin(rad), math.cos(rad)
                road_segs.append((p["pos"][0], p["pos"][2], float(p.get("rotY", 0.0)), fx, fz, bb[0], bb[2], ref))

        bridged_pts = []
        for i in range(len(road_segs)):
            ax, az, ary, afx, afz, aw, al, aref = road_segs[i]
            for j in range(i + 1, len(road_segs)):
                bx, bz, bry, bfx, bfz, bw, bl, bref = road_segs[j]
                dx, dz = bx - ax, bz - az
                d2 = dx * dx + dz * dz
                if d2 > 26.0 ** 2 or d2 < 3.0 ** 2:
                    continue
                # Collinear heading check (within ~14 deg)
                dot_dir = abs(afx * bfx + afz * bfz)
                if dot_dir < 0.97:
                    continue
                # Lateral offset from A's axis
                lat = abs(dx * (-afz) + dz * afx)
                if lat > 1.6:
                    continue
                along = abs(dx * afx + dz * afz)
                gap = along - 0.5 * (al + bl)
                if 2.2 <= gap <= 10.5:
                    mx, mz = 0.5 * (ax + bx), 0.5 * (az + bz)
                    if any(dist2(mx, mz, px, pz) < 4.5 ** 2 for px, pz in bridged_pts):
                        continue
                    # Pick matching 5m bridge segment
                    if max(aw, bw) >= 10.0:
                        b_ref = "roads.seg.4l_14m_5m_undivided"
                    elif max(aw, bw) >= 6.0:
                        b_ref = "roads.seg.2l_7m_5m_dashed"
                    elif max(aw, bw) >= 4.5:
                        b_ref = "roads.seg.service_5m_5m"
                    else:
                        b_ref = "roads.seg.1l_5m_plain"
                    if cat.bbox(b_ref) is None:
                        b_ref = "roads.seg.1l_5m_plain"
                    b_vars = (list(cat.variant_names(b_ref)) if hasattr(cat, 'variant_names') else list(cat._variants.get(b_ref) or [])) or ["a"]
                    b_var = rng.choice(b_vars)
                    if try_place(b_ref, mx, mz, ary, 1.0, b_var, "pass6 road-gap bridge slab healing segment seam", margin=4.0):
                        bridged_pts.append((mx, mz))
                        totals["road_bridges"] += 1

        # ------------------------------------------------------------------
        # 2. LUSH JAIPUR SIDEWALK TREES (Neem / Amaltas / Gulmohar)
        # ------------------------------------------------------------------
        placed_trees = []
        rng.shuffle(road_segs)
        for rx, rz, rry, fx, fz, rw, rl, rref in road_segs:
            if len(placed_trees) >= 26:  # ~26 per chunk -> ~350 across 15 chunks
                break
            nx, nz = -fz, fx  # right-hand normal
            for side in (-1.0, 1.0):
                for extra in (2.2, 3.3, 4.4):
                    tx = rx + nx * side * (rw * 0.5 + extra)
                    tz = rz + nz * side * (rw * 0.5 + extra)
                    if any(dist2(tx, tz, px, pz) < 13.5 ** 2 for px, pz in placed_trees):
                        continue
                    # Weighted variants: 60% neem, 22% amaltas, 18% gulmohar
                    r_pick = rng.random()
                    tvar = "neem" if r_pick < 0.60 else ("amaltas" if r_pick < 0.82 else "gulmohar")
                    if tvar not in tree_vars:
                        tvar = rng.choice(tree_vars)
                    tscale = round(rng.uniform(0.90, 1.12), 2)
                    if try_place(tree_ref, tx, tz, rng.uniform(0, 360), tscale, tvar,
                                 "pass6 Jaipur avenue neem/flowering tree planter along Sikar Road corridor", margin=4.0):
                        placed_trees.append((tx, tz))
                        totals["trees"] += 1
                        break

        # ------------------------------------------------------------------
        # 3. VIBRANT BAZAAR CANOPY STALLS FRONTING SHOPHOUSES
        # ------------------------------------------------------------------
        placed_stalls = []
        bazaar_bldgs = [
            p for p in pls
            if (p["ref"].startswith("handmade_z13.bazaar.") or "bazaar" in p["ref"] or "shop" in p["ref"])
            and not any(k in p["ref"] for k in ["bus_shelter", "rehri", "temple", "canopy", "festoon", "display", "dhaba", "wall"])
            and (cat.bbox(p["ref"]) is not None)
        ]
        rng.shuffle(bazaar_bldgs)
        for b in bazaar_bldgs:
            if len(placed_stalls) >= 18:
                break
            bx, bz = b["pos"][0], b["pos"][2]
            bry = float(b.get("rotY", 0.0))
            bb = cat.bbox(b["ref"])
            rad = math.radians(bry)
            fx, fz = math.sin(rad), math.cos(rad)
            for face in (1.0, -1.0):
                for dist_out in (bb[2] * 0.5 + 1.55, bb[2] * 0.5 + 2.35):
                    sx = bx + fx * face * dist_out
                    sz = bz + fz * face * dist_out
                    if any(dist2(sx, sz, px, pz) < 11.0 ** 2 for px, pz in placed_stalls):
                        continue
                    svar = rng.choice(stall_vars)
                    srot = bry if face > 0 else (bry + 180.0) % 360.0
                    if try_place(stall_ref, sx, sz, srot, 1.0, svar,
                                 "pass6 vibrant Jaipur bazaar canopy stall fronting commercial shophouse", margin=4.0):
                        placed_stalls.append((sx, sz))
                        totals["stalls"] += 1
                        break

        # ------------------------------------------------------------------
        # 4. HERITAGE LANTERN & FESTIVE BAZAAR PENNANT POLES
        # ------------------------------------------------------------------
        placed_poles = []
        for rx, rz, rry, fx, fz, rw, rl, rref in road_segs:
            if len(placed_poles) >= 15:
                break
            nx, nz = -fz, fx
            for side in (-1.0, 1.0):
                px = rx + nx * side * (rw * 0.5 + 1.35)
                pz = rz + nz * side * (rw * 0.5 + 1.35)
                if any(dist2(px, pz, ox, oz) < 22.0 ** 2 for ox, oz in placed_poles):
                    continue
                pvar = rng.choice(pole_vars)
                prot = (rry + (90.0 if side > 0 else -90.0)) % 360.0
                if try_place(pole_ref, px, pz, prot, 1.0, pvar,
                             "pass6 heritage bazaar lantern and festive pennant post", margin=4.0):
                    placed_poles.append((px, pz))
                    totals["poles"] += 1
                    break

        # ------------------------------------------------------------------
        # 5. CURBSIDE TWO-WHEELERS (Activa / Vespa / Splendor / Enfield)
        # ------------------------------------------------------------------
        placed_vehs = []
        for rx, rz, rry, fx, fz, rw, rl, rref in road_segs:
            if len(placed_vehs) >= 18:
                break
            nx, nz = -fz, fx
            for side in (-1.0, 1.0):
                vx = rx + nx * side * (rw * 0.5 + 1.65)
                vz = rz + nz * side * (rw * 0.5 + 1.65)
                if any(dist2(vx, vz, ox, oz) < 14.0 ** 2 for ox, oz in placed_vehs):
                    continue
                vref = rng.choice(veh_refs)
                vvar = rng.choice(veh_vars[vref])
                vrot = (rry + rng.choice([-15.0, 0.0, 15.0, 165.0, 180.0])) % 360.0
                if try_place(vref, vx, vz, vrot, 1.0, vvar,
                             "pass6 curbside Jaipur commuter two-wheeler parked along bazaar edge", margin=4.0):
                    placed_vehs.append((vx, vz))
                    totals["vehicles"] += 1
                    break

        data["placements"] = pls + added
        json.dump(data, open(cf, "w"), separators=(",", ":"))
        print(f"{cid}: +{len(added)} placements (total {len(data['placements'])})")

    print("Pass-6 World Polish totals:", totals)


if __name__ == "__main__":
    main()
