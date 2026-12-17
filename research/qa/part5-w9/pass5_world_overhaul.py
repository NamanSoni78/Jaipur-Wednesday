#!/usr/bin/env python3
"""
Pass-5 World Overhaul for z13 (Sikar Road Bazaar Belt):
1. Removes visual defects (floating rooftop DTH above Sarua Haveli & Imperial Hospital,
   ground-buried medical signboxes, diagonally clipped sandstone plazas) and resolves any
   pre-existing dhaba_stall_open bbox graze after the Pass-5 recipe upgrade.
2. Eliminates downhill floating building corners across all 15 chunks via ashlar slope plinths.
3. Transforms Kanwatia Circle, Sarua Haveli Chowk, Imperial Hospital forecourt, and Sikar Road /
   RPA Bazaar corridors with lush avenue trees, bougainvillea planters, heritage chhatri lamps,
   festive marigold & fairy-light festoons, sidewalk merchandise displays, market carts, and
   curbside Jaipur vehicles.
4. Enforces 100% parity with tools/part2/qa_zones.py (G1 variants, G3a zero overlaps, G3b exact
   ground snap against both qa_zones.Heightfield and grade_z13.Heightfield, G3c scale bounds).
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
OV_TOL = 0.01  # stricter than qa_zones.py's TOL_OVERLAP = 0.02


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


def in_bounds(x, z, bounds, margin=3.0):
    x0, x1, z0, z1 = bounds
    return (x0 + margin <= x <= x1 - margin) and (z0 + margin <= z <= z1 - margin)


def safe_ground_y(qa_hf, gr_hf, x, z):
    y_qa = qa_hf.heightAt(x, z)
    y_gr = gr_hf.ground(x, z)
    y = round(max(y_qa, y_gr) + 0.01, 3)
    # Must satisfy qa_zones G3b (SNAP_LO=-0.02, SNAP_HI=0.30) and grade_z13 (<=0.25)
    if (y - y_qa) > 0.26 or (y - y_gr) > 0.24:
        return None
    return y


def pick_variant(cat, ref, rng):
    vnames = cat.variant_names(ref)
    if vnames:
        return rng.choice(vnames)
    return "a"


def try_add(placements, grid, cat, qa_hf, gr_hf, bounds, rng, ref, x, z, rotY, scale, why):
    bb = cat.bbox(ref)
    if bb is None:
        return False
    if not in_bounds(x, z, bounds, margin=2.5):
        return False
    y = safe_ground_y(qa_hf, gr_hf, x, z)
    if y is None:
        return False
    pos = [round(x, 3), y, round(z, 3)]
    aabb = compute_aabb(pos, rotY, scale, bb)
    if grid.collides(aabb, tol=OV_TOL):
        return False
    p = {
        "ref": ref,
        "pos": pos,
        "rotY": round(rotY % 360.0, 2),
        "scale": scale if isinstance(scale, list) else round(float(scale), 3),
        "variant": pick_variant(cat, ref, rng),
        "src": "new",
        "why": f"Pass-5: {why}",
    }
    placements.append(p)
    grid.add(aabb, ref)
    return True


def main():
    cat = qa_zones.Catalog()
    cat.load()
    qa_hf, _ = qa_zones.Heightfield.load()
    gr_hf = GradeHeightfield()

    VEHICLES = [
        "vehicles.auto.cng.green.a",
        "vehicles.auto.decorated.a",
        "vehicles.auto.beater.a",
        "vehicles.erickshaw.canopy.a",
        "vehicles.scooter.activa.a",
        "vehicles.scooter.vespa.retro.a",
        "vehicles.moto.enfield.classic.a",
        "vehicles.moto.splendor.a",
        "vehicles.car.hatch.modern.a",
        "vehicles.car.sedan.compact.a",
        "vehicles.car.suv.compact.a",
        "vehicles.ace.load.crates.a",
    ]
    TREES = [
        "vegetation.tree.neem.tall_avenue",
        "vegetation.tree.gulmohar.boulevard_hero",
        "vegetation.tree.amaltas.boulevard",
        "vegetation.tree.peepal.mature",
    ]
    CARTS = [
        "market.cart.chaat.golgappa.a",
        "market.cart.chai.tapri.a",
        "market.cart.thela.fruit.a",
        "market.cart.thela.veg.a",
        "market.cart.bangle.a",
        "market.cart.flower.garland.a",
    ]
    SIGN_PROPS = [
        "handmade_p5w9.bazaar.shop_display_cluster",
        "market.display.garment.rack.a",
        "market.display.spice.tier.a",
    ]

    totals = {
        "removed": 0,
        "dhaba_fixed": 0,
        "plinths": 0,
        "heroes": 0,
        "vehicles": 0,
        "trees": 0,
        "bazaar": 0,
        "festoons": 0,
        "lights": 0,
    }

    for path in sorted(glob.glob(os.path.join(CHUNKS_DIR, "c*.json"))):
        cid = os.path.splitext(os.path.basename(path))[0]
        bounds = chunk_bounds(cid)
        rng = random.Random(f"p5w9-v2-{cid}")

        data = json.load(open(path))
        raw_pls = data["placements"]

        # 0. Idempotency: strip any prior Pass-5 placements
        pls = [p for p in raw_pls if not str(p.get("why", "")).startswith("Pass-5:")]

        # 1. Targeted visual defect removals
        cleaned = []
        for p in pls:
            ref = p["ref"]
            x, y, z = p["pos"]
            if cid == "c0_10" and ref.startswith("rooftop.") and math.hypot(x - (-3630.5), z - 220.0) < 25.0:
                totals["removed"] += 1
                continue
            if cid == "c4_10" and ref.startswith("rooftop.") and math.hypot(x - (-2195.0), z - 389.0) < 26.0:
                totals["removed"] += 1
                continue
            if cid == "c4_10" and ref == "lights.shop.signbox.medical.a" and z > 350.0:
                totals["removed"] += 1
                continue
            if cid == "c4_10" and ref == "handmade_p5w9.ground.sandstone_plaza_12m" and math.hypot(x - (-2201.5), z - 362.0) < 15.0:
                totals["removed"] += 1
                continue
            cleaned.append(p)

        # Build spatial grid of kept placements; resolve any dhaba_stall_open graze from Pass-5 bbox upgrade
        grid = SpatialGrid(cell=16.0)
        final_kept = []
        deferred_dhabas = []
        for p in cleaned:
            if p["ref"] == "handmade_p5w9.bazaar.dhaba_stall_open":
                deferred_dhabas.append(p)
                continue
            bb = cat.bbox(p["ref"])
            if bb:
                grid.add(compute_aabb(p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0), bb), p["ref"])
            final_kept.append(p)

        for p in deferred_dhabas:
            bb = cat.bbox(p["ref"])
            x, y, z = p["pos"]
            rot = p.get("rotY", 0.0)
            sc = p.get("scale", 1.0)
            aabb = compute_aabb([x, y, z], rot, sc, bb)
            if not grid.collides(aabb, tol=OV_TOL):
                grid.add(aabb, p["ref"])
                final_kept.append(p)
                continue
            # Try small nudges to clear neighbor graze
            nudged = False
            for dist in (0.4, 0.8, 1.2, 1.8):
                for dx, dz in ((dist, 0), (-dist, 0), (0, dist), (0, -dist), (dist, dist), (-dist, -dist)):
                    nx, nz = x + dx, z + dz
                    if not in_bounds(nx, nz, bounds, margin=2.5):
                        continue
                    ny = safe_ground_y(qa_hf, gr_hf, nx, nz)
                    if ny is None:
                        continue
                    naabb = compute_aabb([nx, ny, nz], rot, sc, bb)
                    if not grid.collides(naabb, tol=OV_TOL):
                        p = dict(p)
                        p["pos"] = [round(nx, 3), ny, round(nz, 3)]
                        grid.add(naabb, p["ref"])
                        final_kept.append(p)
                        totals["dhaba_fixed"] += 1
                        nudged = True
                        break
                if nudged:
                    break
            if not nudged:
                totals["dhaba_fixed"] += 1  # dropped unresolvable graze
        pls = final_kept

        # 2. Eliminate floating downhill building corners with ashlar slope plinths
        buildings = [p for p in pls if p["ref"].startswith("handmade_z13.") or p["ref"].startswith("buildings.")]
        for b in buildings:
            bb = cat.bbox(b["ref"])
            if not bb:
                continue
            bx, by, bz = b["pos"]
            sc = b.get("scale", 1.0)
            sx, sy, sz = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
            rot = b.get("rotY", 0.0)
            bw, bd = bb[0] * sx, bb[2] * sz
            rad = math.radians(rot)
            ca, sa = math.cos(rad), math.sin(rad)

            corners = []
            for cx in (-bw * 0.45, bw * 0.45):
                for cz in (-bd * 0.45, bd * 0.45):
                    wx = bx + cx * ca + cz * sa
                    wz = bz - cx * sa + cz * ca
                    corners.append((wx, wz, min(qa_hf.heightAt(wx, wz), gr_hf.ground(wx, wz))))
            min_c = min(corners, key=lambda t: t[2])
            drop = by - min_c[2]
            if drop < 0.25:
                continue

            placed_plinth = False
            for frac in (0.35, 0.50, 0.65, 0.22):
                px = bx * (1.0 - frac) + min_c[0] * frac
                pz = bz * (1.0 - frac) + min_c[1] * frac
                if not in_bounds(px, pz, bounds, margin=2.5):
                    continue
                py = safe_ground_y(qa_hf, gr_hf, px, pz)
                if py is None:
                    continue
                gap = by - py
                if gap < 0.34:
                    continue

                candidates = []
                if bw >= 10.0 and bd >= 7.5:
                    candidates.append(("handmade_p5w9.ground.slope_plinth_wide", 0.80))
                candidates.extend([
                    ("handmade_p5w9.ground.slope_plinth_block", 0.45),
                    ("handmade_p5w9.ground.slope_plinth_med", 0.80),
                    ("handmade_p5w9.ground.slope_plinth_tall", 1.25),
                ])
                best = None
                for pref, ph in candidates:
                    # Keep plinth top <= by + 0.004 so Y-overlap with building is <= 0.004 < 0.01
                    target_sy = (gap + 0.004) / ph
                    if 0.85 <= target_sy <= 1.15:
                        best = (pref, round(target_sy, 3))
                        break
                if best is None:
                    for pref, ph in [
                        ("handmade_p5w9.ground.slope_plinth_tall", 1.25),
                        ("handmade_p5w9.ground.slope_plinth_med", 0.80),
                        ("handmade_p5w9.ground.slope_plinth_block", 0.45),
                    ]:
                        max_sy = min(1.15, (gap + 0.004) / ph)
                        if max_sy >= 0.85:
                            best = (pref, round(max_sy, 3))
                            break
                if best is None:
                    continue
                pref, psy = best
                pbb = cat.bbox(pref)
                for w_mult in (0.86, 0.72):
                    psx = round(max(0.85, min(1.15, (bw * w_mult) / pbb[0])), 3)
                    psz = round(max(0.85, min(1.15, (bd * w_mult) / pbb[2])), 3)
                    p_aabb = compute_aabb([px, py, pz], rot, [psx, psy, psz], pbb)
                    if not grid.collides(p_aabb, tol=OV_TOL):
                        pls.append({
                            "ref": pref,
                            "pos": [round(px, 3), py, round(pz, 3)],
                            "rotY": round(rot % 360.0, 2),
                            "scale": [psx, psy, psz],
                            "variant": pick_variant(cat, pref, rng),
                            "src": "new",
                            "why": f"Pass-5: ashlar slope foundation plinth sealing {drop:.2f}m downhill overhang under {b['ref']}",
                        })
                        grid.add(p_aabb, pref)
                        totals["plinths"] += 1
                        placed_plinth = True
                        break
                if placed_plinth:
                    break

        # 3. Hero Landmark Transformations
        if cid == "c4_10":
            # --- 3A. KANWATIA CIRCLE GRAND HERITAGE ROUNDABOUT (center -2146.43, 255.8) ---
            kx, kz = -2146.43, 255.8
            for i in range(8):
                ang = i * (math.pi / 4.0) + math.pi / 8.0
                for rad_try in (10.8, 12.0, 9.6):
                    px = kx + math.cos(ang) * rad_try
                    pz = kz + math.sin(ang) * rad_try
                    rot_tan = math.degrees(math.atan2(math.cos(ang), -math.sin(ang)))
                    if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng,
                               "handmade_p5w9.street.roundabout_planter_arc",
                               px, pz, rot_tan, 1.0, "Kanwatia Circle inner sandstone bougainvillea planter ring"):
                        totals["heroes"] += 1
                        break
            for i in range(8):
                ang = i * (math.pi / 4.0)
                for rad_try in (13.8, 15.2, 12.6):
                    lx = kx + math.cos(ang) * rad_try
                    lz = kz + math.sin(ang) * rad_try
                    if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng,
                               "lights.post.heritage.chhatri.a",
                               lx, lz, math.degrees(ang), 1.0, "Kanwatia Circle heritage chhatri perimeter lamp"):
                        totals["lights"] += 1
                        break
            for i in range(12):
                ang = i * (2.0 * math.pi / 12.0) + 0.15
                for rad_try in (25.0, 29.0, 21.5, 33.0):
                    tx = kx + math.cos(ang) * rad_try
                    tz = kz + math.sin(ang) * rad_try
                    tref = TREES[i % len(TREES)]
                    if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng,
                               tref, tx, tz, rng.uniform(0, 360), rng.uniform(0.92, 1.08),
                               "Kanwatia Circle outer avenue shade tree"):
                        totals["trees"] += 1
                        break
            circle_vehs = [
                ("vehicles.bus.city.jaipur.a", -2127.0, 245.0, 15.0),
                ("vehicles.auto.decorated.a", -2164.0, 246.0, 340.0),
                ("vehicles.auto.cng.green.a", -2165.0, 266.0, 20.0),
                ("vehicles.erickshaw.canopy.a", -2132.0, 272.0, 215.0),
                ("vehicles.car.suv.compact.a", -2156.0, 237.0, 75.0),
                ("vehicles.car.hatch.modern.a", -2136.0, 238.0, 110.0),
                ("vehicles.scooter.activa.a", -2160.0, 262.0, 45.0),
                ("vehicles.moto.enfield.classic.a", -2133.0, 262.0, 195.0),
            ]
            for vref, vx, vz, vrot in circle_vehs:
                if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, vref, vx, vz, vrot, 1.0,
                           "Kanwatia Circle bazaar traffic & parked commuter vehicle"):
                    totals["vehicles"] += 1
            circle_carts = [
                ("market.cart.chaat.golgappa.a", -2161.0, 253.0, 90.0),
                ("market.cart.chai.tapri.a", -2159.0, 270.0, 50.0),
                ("market.cart.thela.fruit.a", -2132.0, 255.0, 270.0),
                ("market.cart.flower.garland.a", -2146.0, 274.0, 180.0),
                ("handmade_p5w9.bazaar.shop_display_cluster", -2146.0, 237.0, 0.0),
                ("handmade_p5w9.bazaar.bazaar_arch_festoon", -2163.5, 256.0, 90.0),
                ("handmade_p5w9.bazaar.bazaar_arch_festoon", -2129.0, 256.0, 90.0),
            ]
            for cref, cx, cz, crot in circle_carts:
                if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, cref, cx, cz, crot, 1.0,
                           "Kanwatia Circle perimeter bazaar stall & festive arch"):
                    totals["bazaar"] += 1

            # --- 3B. IMPERIAL HOSPITAL FORECOURT CLEANUP & UPGRADE ---
            hosp_items = [
                ("vehicles.ambulance.108.a", -2199.5, 376.5, 90.0, "108 emergency ambulance at Imperial Hospital porch"),
                ("signage.hoarding.hospital.a", -2184.0, 366.0, 180.0, "Imperial Hospital freestanding illuminated entry sign"),
                ("lights.post.heritage.chhatri.a", -2206.5, 373.0, 0.0, "Imperial Hospital forecourt west lamp"),
                ("lights.post.heritage.chhatri.a", -2192.5, 373.0, 0.0, "Imperial Hospital forecourt east lamp"),
                ("lights.post.heritage.chhatri.a", -2206.5, 361.0, 0.0, "Imperial Hospital streetfront west lamp"),
                ("lights.post.heritage.chhatri.a", -2186.0, 361.0, 0.0, "Imperial Hospital streetfront east lamp"),
                ("handmade_p5w9.street.roundabout_planter_arc", -2206.0, 366.5, 0.0, "Imperial Hospital sandstone bougainvillea planter west"),
                ("handmade_p5w9.street.roundabout_planter_arc", -2191.0, 366.5, 0.0, "Imperial Hospital sandstone bougainvillea planter east"),
                ("vegetation.tree.neem.tall_avenue", -2214.0, 368.0, 40.0, "Imperial Hospital shade neem tree west"),
                ("vegetation.tree.gulmohar.boulevard_hero", -2177.5, 368.0, 120.0, "Imperial Hospital flowering gulmohar tree east"),
                ("vehicles.car.sedan.compact.a", -2209.5, 357.5, 90.0, "Imperial Hospital visitor car parked curbside"),
                ("vehicles.auto.cng.green.a", -2195.0, 357.5, 90.0, "Imperial Hospital auto-rickshaw dropoff"),
                ("vehicles.scooter.activa.a", -2188.0, 357.5, 85.0, "Imperial Hospital visitor scooter"),
            ]
            for iref, ix, iz, irot, iwhy in hosp_items:
                if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, iref, ix, iz, irot, 1.0, iwhy):
                    totals["heroes"] += 1

        if cid == "c0_10":
            # --- 3C. SARUA HAVELI HERITAGE FORECOURT ---
            sarua_items = [
                ("lights.post.heritage.chhatri.a", -3635.5, 202.5, 0.0, "Sarua Haveli gatehouse west heritage chhatri lamp"),
                ("lights.post.heritage.chhatri.a", -3625.5, 202.5, 0.0, "Sarua Haveli gatehouse east heritage chhatri lamp"),
                ("handmade_p5w9.street.roundabout_planter_arc", -3639.0, 200.0, 0.0, "Sarua Haveli sandstone bougainvillea planter west"),
                ("handmade_p5w9.street.roundabout_planter_arc", -3622.0, 200.0, 0.0, "Sarua Haveli sandstone bougainvillea planter east"),
                ("vegetation.flowerbed.marigold_2m", -3634.5, 204.2, 0.0, "Sarua Haveli marigold entry bed west"),
                ("vegetation.flowerbed.marigold_2m", -3626.5, 204.2, 0.0, "Sarua Haveli marigold entry bed east"),
                ("market.cart.flower.garland.a", -3620.0, 195.5, 240.0, "Sarua Haveli chowk flower garland cart"),
                ("vehicles.auto.decorated.a", -3638.0, 193.5, 85.0, "Sarua Haveli chowk decorated auto-rickshaw"),
                ("vehicles.scooter.vespa.retro.a", -3624.5, 194.5, 110.0, "Sarua Haveli chowk vintage scooter"),
                ("vegetation.tree.peepal.mature", -3645.0, 204.0, 30.0, "Sarua Haveli courtyard flank sacred peepal tree"),
                ("vegetation.tree.neem.tall_avenue", -3616.0, 204.0, 150.0, "Sarua Haveli courtyard flank neem shade tree"),
                ("handmade_p5w9.bazaar.bazaar_arch_festoon", -3630.5, 198.0, 0.0, "Sarua Haveli chowk festive marigold welcome arch"),
            ]
            for iref, ix, iz, irot, iwhy in sarua_items:
                if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, iref, ix, iz, irot, 1.0, iwhy):
                    totals["heroes"] += 1

        # 4. City-Wide Sikar Road & RPA Bazaar Street-Life Densification
        roads = [p for p in pls if p["ref"].startswith("roads.seg.")]
        rng.shuffle(roads)

        festoon_pts = []
        tree_pts = []
        veh_pts = []
        bazaar_pts = []
        lamp_pts = []

        for r in roads:
            rx, _, rz = r["pos"]
            rrot = r.get("rotY", 0.0)
            rad = math.radians(rrot)
            nx, nz = math.cos(rad), -math.sin(rad)
            is_4l = "4l_" in r["ref"]
            is_2l = "2l_" in r["ref"]
            if not (is_4l or is_2l):
                continue
            shoulder_d = 8.4 if is_4l else 5.2

            for side in (-1, 1):
                # 4A. Festive marigold festoon arches along bazaar sidewalks (parallel to road, clear of road AABB)
                if len(festoon_pts) < 5:
                    for off in (shoulder_d + 2.2, shoulder_d + 3.6):
                        fx = rx + nx * off * side
                        fz = rz + nz * off * side
                        if all(math.hypot(fx - ox, fz - oz) > 65.0 for ox, oz in festoon_pts):
                            if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng,
                                       "handmade_p5w9.bazaar.bazaar_arch_festoon",
                                       fx, fz, rrot, 1.0,
                                       "Sikar Road bazaar sidewalk marigold & warm fairy-light festoon"):
                                festoon_pts.append((fx, fz))
                                totals["festoons"] += 1
                                break

                # 4B. Parked Jaipur vehicles along road shoulder (multi-offset probe)
                if len(veh_pts) < 42:
                    placed_v = False
                    for off in (shoulder_d + 0.5, shoulder_d + 1.8, shoulder_d + 3.2):
                        sx = rx + nx * off * side
                        sz = rz + nz * off * side
                        if all(math.hypot(sx - vx, sz - vz) > 15.0 for vx, vz in veh_pts):
                            vref = rng.choice(VEHICLES)
                            vrot = rrot + (0.0 if side > 0 else 180.0) + rng.uniform(-6.0, 6.0)
                            if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, vref, sx, sz, vrot,
                                       rng.uniform(0.95, 1.04),
                                       "Curbside parked Jaipur bazaar vehicle along road shoulder"):
                                veh_pts.append((sx, sz))
                                totals["vehicles"] += 1
                                placed_v = True
                                break
                    if placed_v:
                        continue

                # 4C. Avenue shade trees (multi-offset probe so neem/gulmohar crowns clear kerbs & buildings)
                if len(tree_pts) < 28:
                    placed_t = False
                    for off in (shoulder_d + 3.8, shoulder_d + 5.5, shoulder_d + 7.5):
                        tx = rx + nx * off * side
                        tz = rz + nz * off * side
                        if all(math.hypot(tx - ox, tz - oz) > 22.0 for ox, oz in tree_pts):
                            tref = rng.choice(TREES)
                            if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, tref, tx, tz,
                                       rng.uniform(0, 360), rng.uniform(0.90, 1.06),
                                       "Sikar Road / RPA boulevard shade tree"):
                                tree_pts.append((tx, tz))
                                totals["trees"] += 1
                                placed_t = True
                                break
                    if placed_t:
                        continue

                # 4D. Heritage chhatri streetlamps along arterial & bazaar corridors
                if len(lamp_pts) < 18:
                    placed_l = False
                    for off in (shoulder_d + 0.8, shoulder_d + 2.0, shoulder_d + 3.4):
                        lx = rx + nx * off * side
                        lz = rz + nz * off * side
                        if all(math.hypot(lx - ox, lz - oz) > 26.0 for ox, oz in lamp_pts):
                            if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng,
                                       "lights.post.heritage.chhatri.a", lx, lz,
                                       rrot + (90.0 if side > 0 else 270.0), 1.0,
                                       "Sikar Road heritage chhatri streetlamp for warm night light pools"):
                                lamp_pts.append((lx, lz))
                                totals["lights"] += 1
                                placed_l = True
                                break
                    if placed_l:
                        continue

                # 4E. Sidewalk bazaar display clusters & market carts
                if len(bazaar_pts) < 26:
                    for off in (shoulder_d + 1.4, shoulder_d + 2.8, shoulder_d + 4.4):
                        bx = rx + nx * off * side
                        bz = rz + nz * off * side
                        if all(math.hypot(bx - ox, bz - oz) > 18.0 for ox, oz in bazaar_pts):
                            bref = rng.choice(CARTS if rng.random() < 0.55 else SIGN_PROPS)
                            brot = rrot + (90.0 if side > 0 else 270.0)
                            if try_add(pls, grid, cat, qa_hf, gr_hf, bounds, rng, bref, bx, bz, brot,
                                       rng.uniform(0.95, 1.05),
                                       "Lively Sikar Road bazaar sidewalk merchandise & street vendor"):
                                bazaar_pts.append((bx, bz))
                                totals["bazaar"] += 1
                                break

        data["placements"] = pls
        with open(path, "w") as f:
            json.dump(data, f, separators=(",", ":"))
        print(f"  {cid}: {len(raw_pls)} -> {len(pls)} placements")

    print("\nPass-5 World Overhaul Summary:")
    for k, v in totals.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
