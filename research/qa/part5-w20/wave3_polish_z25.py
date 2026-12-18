#!/usr/bin/env python3
"""Wave 3B GTA-6 Dense Jaipur Street-Canyon, Ceremonial Torana Arches, Overhead Festoons,
Lush Boulevard Trees & Kerb-Parked Vehicles for z25 — using exact qa_zones.overlaps()
and supporting-slab-top seating (y = max(ground, slab_top + 0.01) <= ground + 0.26m)
so G3a & G3b stay at 0 errors!
"""
import json, math, random, sys
from pathlib import Path

REPO = Path("/dev/shm/w20")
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
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    if 17 <= cx <= 19 and 13 <= cz <= 19:
        return f"c{cx}_{cz}"
    return None


def main():
    cat = qz.Catalog()
    cat.load()
    hm = gz.Heightfield()
    cams = json.loads(CAMS_PATH.read_text())
    cam_by_id = {c["id"]: c for c in cams}
    chunks_data = {fp.stem: json.loads(fp.read_text()) for fp in sorted(Z25_DIR.glob("c*.json"))}

    # Build exact spatial hash of all existing AABBs (14m cells)
    grid = {}
    def add_to_grid(aabb):
        x0 = int(math.floor((aabb[0][0] - 0.10) / 14.0))
        x1 = int(math.floor((aabb[1][0] + 0.10) / 14.0))
        z0 = int(math.floor((aabb[0][2] - 0.10) / 14.0))
        z1 = int(math.floor((aabb[1][2] + 0.10) / 14.0))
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

    cam_pts = [(c["x"], c["z"]) for c in cams]

    def try_place_seated(ref, x, z, rotY_deg, scale=1.0, min_cam_dist=6.5):
        """Find clean ground or slab-top Y in [ground, ground+0.26] with ZERO qa_zones.overlaps."""
        cid = chunk_for_xz(x, z)
        if not cid:
            return None
        bb = cat.bbox(ref)
        if not bb:
            return None
        x0, z0, x1, z1 = qz.chunk_bounds(cid)
        if not (x0 + 3.0 <= x <= x1 - 3.0 and z0 + 3.0 <= z <= z1 - 3.0):
            return None
        for cx, cz in cam_pts:
            if (x - cx) ** 2 + (z - cz) ** 2 < min_cam_dist * min_cam_dist:
                return None

        gy = hm.ground(x, z)
        # Gather candidate nearby AABBs in XZ
        probe = qz.placement_aabb([x, gy, z], rotY_deg, norm_scale(scale), bb)
        gx0 = int(math.floor((probe[0][0] - 0.10) / 14.0))
        gx1 = int(math.floor((probe[1][0] + 0.10) / 14.0))
        gz0 = int(math.floor((probe[0][2] - 0.10) / 14.0))
        gz1 = int(math.floor((probe[1][2] + 0.10) / 14.0))
        cand_others = []
        seen_ids = set()
        for gx in range(gx0, gx1 + 1):
            for gz_c in range(gz0, gz1 + 1):
                for other in grid.get((gx, gz_c), ()):
                    oid = id(other)
                    if oid not in seen_ids:
                        seen_ids.add(oid)
                        # Quick XZ check
                        if min(probe[1][0], other[1][0]) - max(probe[0][0], other[0][0]) > 0.015 and \
                           min(probe[1][2], other[1][2]) - max(probe[0][2], other[0][2]) > 0.015:
                            cand_others.append(other)

        # Compute minimum required Y to clear any flat road/footpath slab (<= gy + 0.25)
        y = gy
        for other in cand_others:
            if other[1][1] <= gy + 0.25:
                y = max(y, other[1][1] + 0.01)
            else:
                # Taller structure occupies this XZ footprint -> reject immediately
                return None
        if y > gy + 0.26:
            return None

        pos = [round(x, 2), round(y, 2), round(z, 2)]
        aabb = qz.placement_aabb(pos, rotY_deg, norm_scale(scale), bb)
        for other in cand_others:
            if qz.overlaps(aabb[0], aabb[1], other[0], other[1], tol=0.015) is not None:
                return None
        return cid, pos, aabb

    rng = random.Random(20252039)
    added = 0
    counts = {}

    def add_item(ref, x, z, rotY_deg, variant, why, scale=1.0, min_cam_dist=6.5):
        nonlocal added
        rx = x + rng.uniform(-0.14, 0.14)
        rz = z + rng.uniform(-0.14, 0.14)
        rrot = round((rotY_deg + rng.uniform(-1.5, 1.5)) % 360.0, 2)
        res = try_place_seated(ref, rx, rz, rrot, scale=scale, min_cam_dist=min_cam_dist)
        if not res:
            return False
        cid, pos, aabb = res
        chunks_data[cid]["placements"].append({
            "ref": ref,
            "pos": pos,
            "rotY": rrot,
            "scale": scale,
            "variant": variant,
            "src": "p5w20_wave3",
            "why": why,
        })
        add_to_grid(aabb)
        added += 1
        counts[ref] = counts.get(ref, 0) + 1
        return True

    heritage_cams = [
        "st01_surajpol_bazaar", "st02_galta_rd_west", "st03_rasta_balaji",
        "st04_galta_rd_east", "st05_agra_rd_west", "st06_agra_rd_east",
        "ix01_transport_flyover", "ix02_surajpol_chowk", "ix03_galta_gate_junc",
    ]
    modern_cams = [
        "st07_govind_marg", "st08_raja_park_lane", "st09_bapu_nagar_main",
        "st10_jawahar_nagar", "st11_transport_nagar", "st12_bapu_nagar_south",
        "ix04_raja_park_chowk", "ix05_bapu_nagar_circle",
    ]

    arcade_vars = ["terracotta_pink", "ochre_sandstone", "weathered_rose", "festival_pink"]
    haveli_vars = ["terracotta_pink", "sandstone_ochre", "weathered_rose"]
    rp_shop_vars = ["cream_teal", "warm_ochre", "sage_modern", "terracotta_gold"]
    rp_plaza_vars = ["cream_maroon", "sand_navy", "ivory_ochre"]
    festoon_vars = ["diwali_saffron", "marigold_gold"]
    torana_vars = ["terracotta_pink", "royal_sandstone"]

    # 1. Hero Ceremonial Pink City Torana Arches framing iconic Jaipur avenues
    for idx, cid_cam in enumerate(["st01_surajpol_bazaar", "st02_galta_rd_west", "st05_agra_rd_west", "ix02_surajpol_chowk"]):
        c = cam_by_id.get(cid_cam)
        if not c:
            continue
        hdg = math.radians(c["heading"])
        fx, fz = math.sin(hdg), -math.cos(hdg)
        rx, rz = math.cos(hdg), math.sin(hdg)
        placed_arch = False
        for dist in [24.0, 28.0, 32.0, 36.0, 20.0, 42.0]:
            for lat in [0.0, -2.0, 2.0, -4.0, 4.0]:
                tx = c["x"] + fx * dist + rx * lat
                tz = c["z"] + fz * dist + rz * lat
                if add_item(
                    "handmade_p5w20.heritage.surajpol_torana_arch.a",
                    tx, tz, c["heading"],
                    torana_vars[idx % len(torana_vars)],
                    f"P5W20 Wave3 ceremonial Pink City torana archway framing {cid_cam}",
                    scale=1.0, min_cam_dist=12.0,
                ):
                    placed_arch = True
                    break
            if placed_arch:
                break

    # 2. Dense Continuous 2-3 Story Jaipur Street Canyons + Overhead Festoons + Trees + Planters + Vehicles
    for group_idx, cam_list in enumerate([heritage_cams, modern_cams]):
        is_heritage = (group_idx == 0)
        for ci, cam_id in enumerate(cam_list):
            c = cam_by_id.get(cam_id)
            if not c:
                continue
            hdg = math.radians(c["heading"])
            fx, fz = math.sin(hdg), -math.cos(hdg)
            rx, rz = math.cos(hdg), math.sin(hdg)

            # Overhead warm 3000K Jaipur festival string-light arches along the street
            for fi, dist in enumerate([16.0, 36.0, 56.0]):
                for lat in [0.0, -1.5, 1.5]:
                    tx = c["x"] + fx * dist + rx * lat
                    tz = c["z"] + fz * dist + rz * lat
                    if add_item(
                        "handmade_p5w20.street.bazaar_festoon_arch.a",
                        tx, tz, c["heading"],
                        festoon_vars[(ci + fi) % len(festoon_vars)],
                        f"P5W20 Wave3 overhead warm 3000K Jaipur festival string-light arch on {cam_id}",
                        scale=1.0, min_cam_dist=10.0,
                    ):
                        break

            # Continuous 2-3 story street walls along BOTH sides (left=-1, right=+1)
            for step_i, dist in enumerate(range(10, 94, 9)):
                for side in (-1, 1):
                    face_rot = (c["heading"] + (90.0 if side == -1 else -90.0)) % 360.0
                    for lat in (8.5, 10.5, 12.5, 14.5, 17.0, 20.0):
                        bx = c["x"] + fx * dist + rx * (side * lat)
                        bz = c["z"] + fz * dist + rz * (side * lat)
                        if is_heritage:
                            if (step_i + ci) % 3 == 0:
                                ref = "handmade_p5w20.heritage.jaipur_haveli_facade.a"
                                var = haveli_vars[(step_i + ci + (1 if side > 0 else 0)) % len(haveli_vars)]
                            else:
                                ref = "handmade_p5w20.heritage.bazaar_arcade_block.a"
                                var = arcade_vars[(step_i + ci + (2 if side > 0 else 0)) % len(arcade_vars)]
                        else:
                            if (step_i + ci) % 2 == 0:
                                ref = "handmade_p5w20.heritage.raja_park_shophouse.a"
                                var = rp_shop_vars[(step_i + ci + (1 if side > 0 else 0)) % len(rp_shop_vars)]
                            else:
                                ref = "handmade_p5w20.heritage.raja_park_plaza_block.a"
                                var = rp_plaza_vars[(step_i + ci + (2 if side > 0 else 0)) % len(rp_plaza_vars)]
                        if add_item(ref, bx, bz, face_rot, var, f"P5W20 Wave3 continuous street canyon facade along {cam_id}"):
                            break

            # Living street furniture: bougainvillea planters, shade trees, bazaar canopy stalls, kerb-parked vehicles
            for step_i, dist in enumerate(range(9, 75, 10)):
                for side in (-1, 1):
                    face_rot = (c["heading"] + (90.0 if side == -1 else -90.0)) % 360.0
                    for lat in (5.2, 6.6, 8.0):
                        px = c["x"] + fx * dist + rx * (side * lat)
                        pz = c["z"] + fz * dist + rz * (side * lat)
                        slot = (step_i + ci + (1 if side > 0 else 0)) % 4
                        if slot == 0:
                            ok = add_item("handmade_p5w20.street.planter_bougainvillea_3m.a", px, pz, face_rot, ["pink_bloom", "magenta_bloom"][step_i % 2], f"P5W20 Wave3 kerbside bougainvillea planter on {cam_id}")
                        elif slot == 1:
                            ok = add_item(["vegetation.tree.amaltas.boulevard", "vegetation.tree.arjuna.avenue"][step_i % 2], px, pz, rng.uniform(0, 360), "default", f"P5W20 Wave3 boulevard shade tree on {cam_id}")
                        elif slot == 2:
                            ok = add_item("handmade_p5w20.street.bazaar_canopy_stall.a", px, pz, face_rot, ["saffron_crimson", "terracotta_gold"][step_i % 2], f"P5W20 Wave3 bazaar canopy stall on {cam_id}")
                        else:
                            vref = ["vehicles.auto.cng.green.a", "vehicles.auto.cng.night.a", "vehicles.auto.beater.a", "vehicles.ace.box.a"][(step_i + ci) % 4]
                            ok = add_item(vref, px, pz, c["heading"] + (0 if side > 0 else 180), "default", f"P5W20 Wave3 kerb-parked Jaipur vehicle on {cam_id}")
                        if ok:
                            break

    total_plcs = 0
    for cid, data in chunks_data.items():
        total_plcs += len(data["placements"])
        (Z25_DIR / f"{cid}.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")

    print(f"Wave 3B COMPLETE: +{added} dense street-canyon/hero placements -> {total_plcs} total placements.")
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {v:4d}  {k}")


if __name__ == "__main__":
    main()
