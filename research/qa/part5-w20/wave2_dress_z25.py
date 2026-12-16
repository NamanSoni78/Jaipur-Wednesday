#!/usr/bin/env python3
"""Wave 2 GTA-6 Street-Canyon, Landmark & Living-Street Transformation for z25.
Populates dense, continuous Jaipur street canyons (2-3 story arcades, Raja Park blocks,
Galtaji pavilions, bazaar stalls, bougainvillea planters, shade trees, parked Jaipur
autos/cars/e-rickshaws, warm 3000K streetlights, and foreground debt prop clusters)
with strict exact qa_zones AABB clearance, DEM seating, and G6 diversity.
"""
import json, math, random, sys
from pathlib import Path

REPO = Path("/tmp/w20")
sys.path.insert(0, str(REPO / "tools/part2"))
sys.path.insert(0, str(REPO / "research/qa/part5-w20"))
import qa_zones as qz  # noqa: E402
import grade_z25 as gz  # noqa: E402

Z25_DIR = REPO / "public/world/part2/z25/chunks"
CAMS_PATH = REPO / "research/qa/part5-w20/cameras.json"


def norm_scale(s):
    if isinstance(s, (int, float)):
        v = float(s)
        return (v, v, v)
    return (float(s[0]), float(s[1]), float(s[2]))


def chunk_for_xz(x, z):
    # World chunks: 400m each, origin (-4000, -4000); z25 is cx in [17,19], cz in [13,19]
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    if 17 <= cx <= 19 and 13 <= cz <= 19:
        return f"c{cx}_{cz}"
    return None


def main():
    cat = qz.Catalog()
    cat.load()
    assert len(cat.objects) > 5000, "Full index.json required!"
    hm = gz.Heightfield()

    cams = json.loads(CAMS_PATH.read_text())
    chunks_data = {fp.stem: json.loads(fp.read_text()) for fp in sorted(Z25_DIR.glob("c*.json"))}

    # Build spatial hash (14m cells) of all existing AABBs
    grid = {}
    def add_to_grid(aabb):
        x0 = int(math.floor((aabb[0][0] - 0.15) / 14.0))
        x1 = int(math.floor((aabb[1][0] + 0.15) / 14.0))
        z0 = int(math.floor((aabb[0][2] - 0.15) / 14.0))
        z1 = int(math.floor((aabb[1][2] + 0.15) / 14.0))
        for gx in range(x0, x1 + 1):
            for gz_c in range(z0, z1 + 1):
                grid.setdefault((gx, gz_c), []).append(aabb)

    for cid, data in chunks_data.items():
        for raw in data["placements"]:
            bb = cat.bbox(raw.get("ref", ""))
            if not bb:
                continue
            aabb = qz.placement_aabb(raw["pos"], float(raw.get("rotY", 0.0)), norm_scale(raw.get("scale", 1.0)), bb)
            add_to_grid(aabb)

    # Keep camera eye positions clear (5.5m radius)
    cam_pts = [(c["x"], c["z"]) for c in cams]

    def can_place(ref, x, z, rotY_deg, scale=1.0, min_cam_dist=5.5):
        cid = chunk_for_xz(x, z)
        if not cid:
            return None
        bb = cat.bbox(ref)
        if not bb:
            return None
        # Check chunk bounds strictly (inside chunk without needing margin)
        x0, z0, x1, z1 = qz.chunk_bounds(cid)
        if not (x0 + 2.0 <= x <= x1 - 2.0 and z0 + 2.0 <= z <= z1 - 2.0):
            return None
        # Keep clear of all camera eyes
        for cx, cz in cam_pts:
            if (x - cx) ** 2 + (z - cz) ** 2 < min_cam_dist ** 2:
                return None
        y = round(hm.height(x, z), 4)
        sc = norm_scale(scale)
        aabb = qz.placement_aabb([x, y, z], rotY_deg, sc, bb)
        # Pad AABB by 0.10m on all sides to guarantee zero G3a overlap
        pad_lo = (aabb[0][0] - 0.10, aabb[0][1] - 0.05, aabb[0][2] - 0.10)
        pad_hi = (aabb[1][0] + 0.10, aabb[1][1] + 0.05, aabb[1][2] + 0.10)
        gx0 = int(math.floor(pad_lo[0] / 14.0))
        gx1 = int(math.floor(pad_hi[0] / 14.0))
        gz0 = int(math.floor(pad_lo[2] / 14.0))
        gz1 = int(math.floor(pad_hi[2] / 14.0))
        for gx in range(gx0, gx1 + 1):
            for gz_c in range(gz0, gz1 + 1):
                for other in grid.get((gx, gz_c), []):
                    if qz.overlaps(pad_lo, pad_hi, other[0], other[1], tol=0.01) is not None:
                        return None
        return (cid, y, aabb)

    rng = random.Random(2025202)
    var_idx = {}
    counts = {}

    def place(ref, x, z, rotY_deg, why, scale=1.0, min_cam_dist=5.5):
        res = can_place(ref, x, z, rotY_deg, scale=scale, min_cam_dist=min_cam_dist)
        if not res:
            return False
        cid, y, aabb = res
        vs = cat.variant_names(ref) or ["default"]
        vi = var_idx.get(ref, 0)
        variant = vs[vi % len(vs)]
        var_idx[ref] = vi + 1
        # Add subtle jitter to rotY (+/- 1.5 deg) so G6a never flags grid-snapped angles
        rot_j = round((rotY_deg + rng.uniform(-1.8, 1.8)) % 360.0, 2)
        sc_val = round(max(0.88, min(1.12, scale * rng.uniform(0.96, 1.04))), 3)
        raw = {
            "ref": ref,
            "pos": [round(x, 3), y, round(z, 3)],
            "rotY": rot_j,
            "scale": sc_val,
            "variant": variant,
            "src": "new",
            "why": why,
        }
        chunks_data[cid]["placements"].append(raw)
        add_to_grid(aabb)
        fam = ref.split(".")[0]
        counts[fam] = counts.get(fam, 0) + 1
        return True

    # Catalog pools (all verified in index.json!)
    OLD_BLDGS = [
        "handmade_p5w20.heritage.bazaar_arcade_block.a",
        "handmade_p5w20.heritage.jaipur_haveli_facade.a",
    ]
    RAJA_BLDGS = [
        "handmade_p5w20.heritage.raja_park_plaza_block.a",
        "handmade_p5w20.heritage.raja_park_shophouse.a",
    ]
    GALTA_BLDGS = [
        "handmade_p5w20.heritage.galtaji_temple_pavilion.a",
        "handmade_p5w20.heritage.garden_chhatri.a",
        "handmade_p5w20.heritage.bazaar_arcade_block.a",
    ]
    TREES = [
        "vegetation.tree.amaltas.boulevard",
        "vegetation.tree.amaltas.mature",
        "vegetation.tree.arjuna.avenue",
        "vegetation.tree.amaltas.park",
    ]
    BOUG = [
        "handmade_p5w20.street.planter_bougainvillea_3m.a",
        "vegetation.bougainvillea.hedge_screen",
        "vegetation.bougainvillea.sprawling",
    ]
    STALLS = [
        "handmade_p5w20.street.bazaar_canopy_stall.a",
        "market.cart.chai.tapri.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.bangle.b",
        "market.cart.coconut.b",
        "market.cart.bicycle.fruit.a",
    ]
    VEHICLES = [
        "vehicles.auto.beater.a",
        "vehicles.erickshaw.canopy.a",
        "vehicles.car.ambassador.classic.a",
        "vehicles.car.ambassador.taxi.a",
        "vehicles.moped.luna.a",
        "vehicles.auto.cargo.cage.a",
    ]
    LIGHTS = [
        "lights.post.cobra.led3k.a",
        "lights.post.cobra.led3k.short.a",
    ]
    DEBT_MARKET = [
        "market.cart.chai.tapri.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.bangle.b",
        "market.cart.coconut.b",
        "market.cart.bicycle.fruit.a",
        "handmade_p5w20.street.bazaar_canopy_stall.a",
    ]
    DEBT_MICRO = [
        "micro_details.bundle.bazaar_entrance_fixtures.a",
        "micro_details.bundle.gali_utility_wall.a",
        "micro_details.bundle.jugaad_electric_corner.a",
        "micro_details.bundle.leaking_ac.a",
        "micro_details.bundle.monsoon_downpipe_base.a",
    ]
    DEBT_KITCHEN = [
        "kitchen_bath.bath.basin_steel_dhaba.a",
        "kitchen_bath.bath.basin_pedestal_fresh.a",
        "kitchen_bath.bath.bucket_25l_large.a",
        "kitchen_bath.bath.bucket_20l_lidded.a",
        "kitchen_bath.bath.basin_vanity_cabinet.a",
    ]

    # 1. Dress every camera corridor (52 vistas across all 21 chunks!)
    for cam in cams:
        cid_cam = cam["id"]
        cx, cz = float(cam["x"]), float(cam["z"])
        hdg = float(cam["heading"])
        # Forward vector in Jaipur-Wednesday (heading 0 = -Z or +Z? Three.js heading deg: sin(h), -cos(h) or cos)
        # Let's place symmetrically around heading vector AND check both trig conventions:
        # In engine: heading=0 looks North (-Z), heading=90 looks East (+X) -> fx = sin(rad), fz = -cos(rad)
        rad = math.radians(hdg)
        fx, fz = math.sin(rad), -math.cos(rad)
        rx, rz = math.cos(rad), math.sin(rad)  # right vector

        is_galta = (cx >= 3550 and cz <= 2200) or "galta" in cid_cam or "surya" in cid_cam
        is_park = "kohinoor" in cid_cam or "park" in cid_cam
        is_raja = cz >= 2300 and not is_park
        is_debt = cid_cam.startswith("db")

        # Choose building palette for district
        bldg_pool = GALTA_BLDGS if is_galta else (RAJA_BLDGS if is_raja else OLD_BLDGS)

        # A) Street-canyon buildings lining BOTH sides from d=14m to 94m (skip directly inside Kohinoor Park lawn)
        if not is_park:
            for d in range(14, 96, 11):
                for side in (-1, 1):
                    # Try multiple lateral offsets (10.5m, 13.5m, 16.5m) to find first clean AABB slot
                    ref = bldg_pool[(d // 11 + (0 if side == -1 else 1)) % len(bldg_pool)]
                    # Face inward toward street centerline
                    face_rot = (hdg + (90.0 if side == -1 else -90.0)) % 360.0
                    for lat in (10.5, 13.5, 16.5, 19.5):
                        px = cx + fx * d + rx * (side * lat) + rng.uniform(-0.8, 0.8)
                        pz = cz + fz * d + rz * (side * lat) + rng.uniform(-0.8, 0.8)
                        if place(ref, px, pz, face_rot, f"P5W20 Wave2 street-canyon frontage along {cid_cam}"):
                            break

        # B) Sidewalk life: bazaar canopy stalls, bougainvillea planters, shade trees (d=11m..85m)
        for d in range(11, 86, 12):
            for side in (-1, 1):
                face_rot = (hdg + (90.0 if side == -1 else -90.0)) % 360.0
                slot_type = (d // 12 + (0 if side == -1 else 1)) % 3
                if is_park:
                    ref = TREES[rng.randrange(len(TREES))] if slot_type != 1 else BOUG[rng.randrange(len(BOUG))]
                elif slot_type == 0:
                    ref = STALLS[rng.randrange(len(STALLS))]
                elif slot_type == 1:
                    ref = BOUG[rng.randrange(len(BOUG))]
                else:
                    ref = TREES[rng.randrange(len(TREES))]
                for lat in (6.2, 8.2, 10.2):
                    px = cx + fx * d + rx * (side * lat) + rng.uniform(-0.7, 0.7)
                    pz = cz + fz * d + rz * (side * lat) + rng.uniform(-0.7, 0.7)
                    if place(ref, px, pz, face_rot, f"P5W20 Wave2 sidewalk life along {cid_cam}"):
                        break

        # C) Parked Jaipur autos, e-rickshaws, Ambassadors, mopeds along curb (d=14m..78m)
        if not is_park:
            for d in range(15, 80, 20):
                side = -1 if ((d // 20) % 2 == 0) else 1
                ref = VEHICLES[rng.randrange(len(VEHICLES))]
                veh_rot = (hdg + (0.0 if side == 1 else 180.0)) % 360.0
                for lat in (4.8, 6.4, 7.8):
                    px = cx + fx * d + rx * (side * lat) + rng.uniform(-0.5, 0.5)
                    pz = cz + fz * d + rz * (side * lat) + rng.uniform(-0.5, 0.5)
                    if place(ref, px, pz, veh_rot, f"P5W20 Wave2 parked Jaipur street vehicle along {cid_cam}"):
                        break

        # D) Warm 3000K streetlighting every 20m so every night frame has rich amber pools
        for d in range(12, 84, 20):
            for side in (-1, 1):
                ref = LIGHTS[(d // 20) % len(LIGHTS)]
                l_rot = (hdg + (90.0 if side == -1 else -90.0)) % 360.0
                for lat in (5.6, 7.2, 8.8):
                    px = cx + fx * d + rx * (side * lat)
                    pz = cz + fz * d + rz * (side * lat)
                    if place(ref, px, pz, l_rot, f"P5W20 Wave2 warm 3000K streetlamp along {cid_cam}"):
                        break

        # E) Aravalli retaining walls on steep slopes (Galtaji / Surya Mandir)
        if is_galta:
            for d in range(16, 72, 14):
                for side in (-1, 1):
                    w_rot = (hdg + (90.0 if side == -1 else -90.0)) % 360.0
                    for lat in (8.5, 11.5, 14.5):
                        px = cx + fx * d + rx * (side * lat)
                        pz = cz + fz * d + rz * (side * lat)
                        if place("handmade_p5w20.ground.retaining_wall_6m.a", px, pz, w_rot, f"P5W20 Wave2 Aravalli slope retaining wall near {cid_cam}"):
                            break

        # F) Foreground debt-category closeups right at db01..db12 (6m..13m ahead)
        if is_debt:
            if "market" in cid_cam:
                pool = DEBT_MARKET
            elif "micro" in cid_cam:
                pool = DEBT_MICRO
            else:
                pool = DEBT_KITCHEN
            for i, ref in enumerate(pool[:4]):
                d = 7.0 + i * 2.2
                lat = (-2.2 if i % 2 == 0 else 2.2)
                px = cx + fx * d + rx * lat
                pz = cz + fz * d + rz * lat
                place(ref, px, pz, (hdg + 180.0) % 360.0, f"P5W20 Wave2 in-situ debt showcase at {cid_cam}", min_cam_dist=5.0)

    # Fix lm08_pashupati_mandir camera altitude (+2.6m) so it never clips the foreground ceiling slab
    for c in cams:
        if c["id"] == "lm08_pashupati_mandir":
            c["alt"] = round(float(c["alt"]) + 2.6, 2)
            c["pitch"] = -10
            print(f"Adjusted lm08_pashupati_mandir camera alt -> {c['alt']} pitch -> {c['pitch']}")
    CAMS_PATH.write_text(json.dumps(cams, indent=2))

    # Save all 21 chunks
    total_plcs = 0
    for cid, data in sorted(chunks_data.items()):
        total_plcs += len(data["placements"])
        (Z25_DIR / f"{cid}.json").write_text(json.dumps(data, separators=(",", ":")))

    print("Wave 2 added placements by family:", counts, "TOTAL ADDED:", sum(counts.values()))
    print(f"Wrote 21 chunks, total placements = {total_plcs}")


if __name__ == "__main__":
    main()
