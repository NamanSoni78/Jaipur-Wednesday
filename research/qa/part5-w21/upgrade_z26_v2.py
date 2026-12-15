#!/usr/bin/env python3
"""Part 5 W21 — V2 Visual Quality Overhaul for Zone z26.

Directly fixes every visual flaw caught by native-vision inspection:
1. Splits 10m steep asphalt bridges into TWO overlapping 5.6m half-slabs
   (asphalt_short_{5m,7m,14m}) each lifted to its own 5x5 local g_max + 0.035m
   -> eliminates disconnected black stepping stones on hills (i02_c3_15).
2. Re-lifts all Kota stone plaza tiles (kota_plaza_12m) using 5x5 g_max + 0.055m
   -> eliminates grey terrain poke-through triangles on Science Park & Balaji plazas.
3. Adds continuous road-aligned sidewalks (sidewalk_paver_10m.a..f) + wide urban
   verge aprons (urban_apron_8m.a..f) along major roads and hero corridors
   -> eliminates barren grey dirt moonscape beside Ajmer Road (cu02, s01) & i02.
4. Enriches hero corridors (Ajmer Road c0_14, Science Park West c2_14, Slope Junction
   c3_15) with compound walls, retaining walls, trees, benches, civic totem signs,
   planters, vendor carts, night emissives, and rebuilt Indian vehicles — all with
   strict 0-overlap AABB checks.
"""
import json
import math
import random
import sys
from pathlib import Path

REPO = Path("/tmp/p5w21")
sys.path.insert(0, str(REPO / "research/qa/part5-w21"))
from grade_z26 import Heightfield, parse_scale  # noqa: E402

Z26_CHUNKS = [
    "c0_14", "c0_15", "c0_16",
    "c1_14", "c1_15", "c1_16",
    "c2_14", "c2_15", "c2_16",
    "c3_14", "c3_15", "c3_16",
    "c4_14", "c4_15", "c4_16",
]
TOL_OVERLAP = 0.02


def load_index():
    with open(REPO / "public/assets/objects/index.json") as f:
        objs = json.load(f)["objects"]
    var_map = {}
    for fp in (REPO / "public/assets/objects/catalog").rglob("*.json"):
        try:
            with open(fp) as rf:
                rec = json.load(rf)
            rid = rec.get("id")
            v = rec.get("variants")
            if rid and isinstance(v, list) and v:
                names = [item["name"] for item in v if isinstance(item, dict) and "name" in item]
                if names:
                    var_map[rid] = names
            elif rid and isinstance(v, dict) and v:
                var_map[rid] = list(v.keys())
        except Exception:
            pass
    for ref, meta in objs.items():
        if ref in var_map:
            meta["variants"] = var_map[ref]
        elif isinstance(meta.get("variants"), int) or not meta.get("variants"):
            meta["variants"] = []
    return objs


def placement_aabb(pos, rotY_deg, sc, bbox_whd):
    w, h, d = bbox_whd
    hw, hd, hh = w * sc[0] * 0.5, d * sc[2] * 0.5, h * sc[1]
    th = math.radians(rotY_deg)
    c, s = math.cos(th), math.sin(th)
    xs = [x * c + z * s for x in (-hw, hw) for z in (-hd, hd)]
    zs = [-x * s + z * c for x in (-hw, hw) for z in (-hd, hd)]
    px, py, pz = float(pos[0]), float(pos[1]), float(pos[2])
    return ((px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs)))


def aabb_overlaps(a, b, tol=TOL_OVERLAP):
    for k in range(3):
        if min(a[1][k], b[1][k]) - max(a[0][k], b[0][k]) <= tol:
            return False
    return True


def grid_cells(ab):
    x0 = int(math.floor(ab[0][0] / 20.0))
    x1 = int(math.floor(ab[1][0] / 20.0))
    z0 = int(math.floor(ab[0][2] / 20.0))
    z1 = int(math.floor(ab[1][2] / 20.0))
    for gx in range(x0, x1 + 1):
        for gz in range(z0, z1 + 1):
            yield (gx, gz)


def chunk_for_xz(x: float, z: float) -> str:
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    return f"c{cx}_{cz}"


def sample_5x5_gmax(hf: Heightfield, x: float, z: float, rotY: float, w: float, d: float):
    rad = math.radians(rotY)
    c, s = math.cos(rad), math.sin(rad)
    gmax = hf.ground(x, z)
    for i in (-2, -1, 0, 1, 2):
        for j in (-2, -1, 0, 1, 2):
            u = i * w * 0.25
            v = j * d * 0.25
            g = hf.ground(x + c * u + s * v, z - s * u + c * v)
            if g > gmax:
                gmax = g
    return gmax


def main():
    with open(REPO / "public/world/manifest.json") as f:
        mf = json.load(f)
    hf = Heightfield(str(REPO / "public/world/heightmap.bin"), int(mf["heightmap"]["res"]), float(mf["sizeM"]))
    obj_index = load_index()

    chunks = {}
    for cid in Z26_CHUNKS:
        p = REPO / "public/world/part2/z26/chunks" / f"{cid}.json"
        with open(p) as f:
            chunks[cid] = json.load(f)

    stats = {
        "bridges_split_to_short": 0,
        "kota_relifted": 0,
        "paving_added": 0,
        "solid_craft_added": 0,
    }

    short_aliases = {
        "5m": [f"handmade_p5w21.paving.asphalt_short_5m.{s}" for s in ("a", "b", "c", "d", "e", "f", "g", "h")],
        "7m": [f"handmade_p5w21.paving.asphalt_short_7m.{s}" for s in ("a", "b", "c", "d")],
        "14m": [f"handmade_p5w21.paving.asphalt_short_14m.{s}" for s in ("a", "b", "c", "d")],
    }
    sidewalk_aliases = [f"handmade_p5w21.paving.sidewalk_paver_10m.{s}" for s in ("a", "b", "c", "d", "e", "f")]
    apron_aliases = [f"handmade_p5w21.paving.urban_apron_8m.{s}" for s in ("a", "b", "c", "d", "e", "f")]

    # Step 1: Split every 10m asphalt_bridge_* into TWO overlapping 5.6m asphalt_short_* halves
    # AND re-lift every kota_plaza_12m using dense 5x5 g_max + 0.055m
    alias_counter = 0
    for cid in Z26_CHUNKS:
        old_list = chunks[cid]["placements"]
        new_list = []
        for pl in old_list:
            ref = pl["ref"]
            if ref.startswith("handmade_p5w21.paving.asphalt_bridge_"):
                tag_w = "14m" if "_14m." in ref else ("7m" if "_7m." in ref else "5m")
                w = 14.0 if tag_w == "14m" else (7.0 if tag_w == "7m" else 5.0)
                x, _, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
                rotY = float(pl.get("rotY", 0.0))
                rad = math.radians(rotY)
                # Forward vector along local +Z after rotY: (sin(rotY), cos(rotY))
                fx, fz = math.sin(rad), math.cos(rad)
                als = short_aliases[tag_w]
                for half_idx, off in enumerate((-2.35, 2.35)):
                    hx = x + fx * off
                    hz = z + fz * off
                    h_cid = chunk_for_xz(hx, hz)
                    if h_cid != cid:
                        # Clamp inside current chunk so chunk ownership stays exact
                        hx, hz = x + fx * (off * 0.4), z + fz * (off * 0.4)
                    aref = als[alias_counter % len(als)]
                    flip = 180.0 if ((alias_counter // len(als)) % 2 == 1) else 0.0
                    hrot = round((rotY + flip) % 360.0, 2)
                    dem = hf.height(hx, hz)
                    gmax = sample_5x5_gmax(hf, hx, hz, hrot, w, 5.6)
                    hy = round(max(dem - 0.015, min(dem + 0.275, gmax + 0.038)), 3)
                    vlist = obj_index[aref]["variants"]
                    new_list.append({
                        "ref": aref,
                        "pos": [round(hx, 3), hy, round(hz, 3)],
                        "rotY": hrot,
                        "scale": [1.0, 1.0, 1.0],
                        "variant": vlist[alias_counter % len(vlist)],
                        "src": "new",
                        "why": "Slope-following 5.6m half-span asphalt deck eliminating stepping-stone terrain gaps",
                    })
                    alias_counter += 1
                stats["bridges_split_to_short"] += 1
                continue

            if ref.startswith("handmade_p5w21.paving.kota_plaza_12m."):
                x, _, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
                rotY = float(pl.get("rotY", 0.0))
                dem = hf.height(x, z)
                gmax = sample_5x5_gmax(hf, x, z, rotY, 12.0, 12.0)
                pl["pos"][1] = round(max(dem - 0.015, min(dem + 0.275, gmax + 0.055)), 3)
                stats["kota_relifted"] += 1
            elif ref.startswith("handmade_p5w21.paving.sidewalk_paver_10m."):
                x, _, z = float(pl["pos"][0]), float(pl["pos"][1]), float(pl["pos"][2])
                rotY = float(pl.get("rotY", 0.0))
                dem = hf.height(x, z)
                gmax = sample_5x5_gmax(hf, x, z, rotY, 2.6, 10.0)
                pl["pos"][1] = round(max(dem - 0.015, min(dem + 0.275, gmax + 0.038)), 3)

            new_list.append(pl)
        chunks[cid]["placements"] = new_list

    # Build global solid spatial index for 0-overlap guarantees
    sgrid = {}
    for cid in Z26_CHUNKS:
        for pl in chunks[cid]["placements"]:
            sc = parse_scale(pl.get("scale"))
            bb = obj_index[pl["ref"]]["bbox"]
            if bb[1] * sc[1] <= TOL_OVERLAP:
                continue
            ab = placement_aabb(pl["pos"], float(pl.get("rotY", 0.0)), sc, bb)
            it = {"cid": cid, "p": pl, "aabb": ab}
            for cell in grid_cells(ab):
                sgrid.setdefault(cell, []).append(it)

    # Track thin paving spatial deduplication (avoid stacking two paving slabs within 3m)
    pave_cells = set()

    def add_paving(aliases, x, z, rotY, why, min_cell=4.0, lift=0.036):
        nonlocal alias_counter
        cid = chunk_for_xz(x, z)
        if cid not in chunks:
            return False
        ck = (int(math.floor(x / min_cell)), int(math.floor(z / min_cell)))
        if ck in pave_cells:
            return False
        ref = aliases[alias_counter % len(aliases)]
        flip = 180.0 if ((alias_counter // len(aliases)) % 2 == 1) else 0.0
        r_use = round((rotY + flip) % 360.0, 2)
        bb = obj_index[ref]["bbox"]
        dem = hf.height(x, z)
        gmax = sample_5x5_gmax(hf, x, z, r_use, bb[0], bb[2])
        y = round(max(dem - 0.015, min(dem + 0.275, gmax + lift)), 3)
        vlist = obj_index[ref]["variants"]
        rec = {
            "ref": ref,
            "pos": [round(x, 3), y, round(z, 3)],
            "rotY": r_use,
            "scale": [1.0, 1.0, 1.0],
            "src": "new",
            "why": why,
        }
        if vlist:
            rec["variant"] = vlist[alias_counter % len(vlist)]
        chunks[cid]["placements"].append(rec)
        pave_cells.add(ck)
        alias_counter += 1
        stats["paving_added"] += 1
        return True

    def try_add_solid(ref, x, z, rotY, why, variant=None, scale=None):
        cid = chunk_for_xz(x, z)
        if cid not in chunks or ref not in obj_index:
            return False
        meta = obj_index[ref]
        bb = meta["bbox"]
        sc = parse_scale(scale if scale is not None else [1.0, 1.0, 1.0])
        dem = hf.height(x, z)
        surf = hf.ground(x, z)
        y = round(max(dem - 0.018, min(dem + 0.28, surf)), 3)
        ab = placement_aabb([x, y, z], rotY, sc, bb)
        if bb[1] * sc[1] > TOL_OVERLAP:
            for cell in grid_cells(ab):
                for other in sgrid.get(cell, ()):
                    if aabb_overlaps(ab, other["aabb"]):
                        return False
        vlist = meta.get("variants") or []
        rec = {
            "ref": ref,
            "pos": [round(x, 3), y, round(z, 3)],
            "rotY": round(rotY % 360.0, 2),
            "scale": [round(sc[0], 3), round(sc[1], 3), round(sc[2], 3)],
            "src": "new",
            "why": why,
        }
        if vlist:
            rec["variant"] = variant if (variant in vlist) else vlist[stats["solid_craft_added"] % len(vlist)]
        chunks[cid]["placements"].append(rec)
        if bb[1] * sc[1] > TOL_OVERLAP:
            it = {"cid": cid, "p": rec, "aabb": ab}
            for cell in grid_cells(ab):
                sgrid.setdefault(cell, []).append(it)
        stats["solid_craft_added"] += 1
        return True

    def try_add_nearby(ref, x, z, rotY, why, variant=None, scale=None, radii=(0.0, 1.2, 2.4, 3.6, 5.0)):
        for r in radii:
            if r == 0.0:
                if try_add_solid(ref, x, z, rotY, why, variant=variant, scale=scale):
                    return True
            else:
                for k in range(8):
                    a = k * (math.pi / 4.0)
                    if try_add_solid(ref, x + r * math.cos(a), z + r * math.sin(a), rotY, why, variant=variant, scale=scale):
                        return True
        return False

    rng = random.Random(210262)

    # Step 2: Universal Sidewalks & Highway Verge Aprons along 4-lane & 2-lane roads in z26!
    road_anchors = []
    for cid in Z26_CHUNKS:
        for pl in chunks[cid]["placements"]:
            ref = pl["ref"]
            if ("4l_14m" in ref) or ("asphalt_short_14m" in ref):
                road_anchors.append((14.0, float(pl["pos"][0]), float(pl["pos"][2]), float(pl.get("rotY", 0.0))))
            elif ("2l_7m" in ref) or ("asphalt_short_7m" in ref):
                road_anchors.append((7.0, float(pl["pos"][0]), float(pl["pos"][2]), float(pl.get("rotY", 0.0))))

    for idx, (rw, rx, rz, rrot) in enumerate(road_anchors):
        rad = math.radians(rrot)
        # Normal vector perpendicular to road forward (sin, cos) -> (cos, -sin)
        nx, nz = math.cos(rad), -math.sin(rad)
        side_off = (rw * 0.5) + 1.45
        for sgn in (-1.0, 1.0):
            add_paving(
                sidewalk_aliases,
                rx + sgn * nx * side_off,
                rz + sgn * nz * side_off,
                rrot,
                "Continuous road-aligned interlocking paver footpath eliminating bare roadside dirt",
                min_cell=6.0,
                lift=0.036,
            )
            if rw >= 14.0:
                apron_off = (rw * 0.5) + 5.6
                add_paving(
                    apron_aliases,
                    rx + sgn * nx * apron_off,
                    rz + sgn * nz * apron_off,
                    rrot,
                    "Wide Ajmer Road / arterial urban forecourt paver apron replacing bare dirt shoulder",
                    min_cell=7.0,
                    lift=0.036,
                )

    # Step 3: Dense GTA-6 Hero Corridor Upgrade — c0_14 Ajmer Road & Metro Viaduct (cu02 & s01)
    aj_dir = math.radians(287.0)
    ux, uz = math.sin(aj_dir), math.cos(aj_dir)
    nx, nz = -uz, ux
    for step in range(-9, 14):
        bx = -3880.0 + ux * (step * 9.5)
        bz = 1608.0 + uz * (step * 9.5)
        rot = 287.0
        for sgn in (-1.0, 1.0):
            # Wide double-depth paved forecourt covering the entire visible highway verge
            add_paving(apron_aliases, bx + sgn * nx * 12.5, bz + sgn * nz * 12.5, rot,
                       "Ajmer Road outer commercial forecourt apron", min_cell=5.5, lift=0.038)
            add_paving(apron_aliases, bx + sgn * nx * 18.5, bz + sgn * nz * 18.5, rot,
                       "Ajmer Road extended service yard paving", min_cell=5.5, lift=0.038)
            # Continuous compound walls along outer highway perimeter
            if step % 1 == 0:
                try_add_nearby(
                    "handmade_p5w21.wall.colony_compound_10m.a",
                    bx + sgn * nx * 21.5, bz + sgn * nz * 21.5,
                    rot + (step % 3) * 1.1,
                    "Ajmer Road continuous plastered compound wall framing highway frontage",
                )
            # Shade trees & highway lights every 2nd bay
            if step % 2 == 0:
                tree_ref = "vegetation.tree.gulmohar.boulevard_hero" if (step % 4 == 0) else "vegetation.tree.neem.tall_avenue"
                try_add_nearby(tree_ref, bx + sgn * nx * 14.5, bz + sgn * nz * 14.5, rng.uniform(0, 350),
                               "Ajmer Road boulevard shade tree lining paved verge")
                try_add_nearby("lights.post.twin.highway.warm.a", bx + sgn * nx * 10.5, bz + sgn * nz * 10.5, rot,
                               "Ajmer Road twin warm sodium highway streetlight")
                try_add_solid("handmade_p5w21.light.street_pool_warm.a", bx + sgn * nx * 8.5, bz + sgn * nz * 8.5, rot,
                              "Ajmer Road warm night street light pool")
            # Commercial shopfront signage, dhaba string lights, stalls & parked vehicles every 3rd bay
            if step % 3 == 0:
                try_add_nearby("handmade_p5w21.light.shopfront_fascia_6m.a",
                               bx + sgn * nx * 19.0, bz + sgn * nz * 19.0,
                               rot + (90.0 if sgn > 0 else 270.0),
                               "Ajmer Road highway commercial illuminated fascia signboard")
                veh_pool = [
                    "vehicles.auto.cng.green.a",
                    "vehicles.truck.goods.art.a",
                    "vehicles.ace.tarp.a",
                    "vehicles.scooter.activa.a",
                    "vehicles.moto.enfield.classic.a",
                    "vehicles.bus.city.jaipur.a",
                ]
                vref = veh_pool[(step + (0 if sgn > 0 else 3)) % len(veh_pool)]
                try_add_nearby(vref, bx + sgn * nx * 11.2, bz + sgn * nz * 11.2,
                               rot if sgn > 0 else (rot + 180.0),
                               "Rebuilt Indian vehicle parked cleanly on Ajmer Road paved shoulder")

    # Step 4: Enrich Science Park West Planetarium Plaza (s08 around [-2951.2, 1887.5])
    sp_x, sp_z = -2951.2, 1887.5
    # Illuminated civic totem signboards framing plaza axis
    try_add_nearby("handmade_p5w21.light.plaza_totem_sign.a", sp_x - 21.0, sp_z - 5.5, 255.0,
                   "Science Park West illuminated civic totem signboard (north)", variant="science_park")
    try_add_nearby("handmade_p5w21.light.plaza_totem_sign.a", sp_x - 21.0, sp_z + 5.5, 255.0,
                   "Science Park West illuminated civic totem signboard (south)", variant="science_park")
    # Plaza benches, sandstone palm planters, bollard lights, kulfi cart, twin dustbins
    for dx, dz, rot in [
        (-16, -9, 165), (-16, 9, 345), (-8, -11, 165), (-8, 11, 345), (-25, -4, 75), (-25, 4, 75),
    ]:
        try_add_nearby("street.bench.castiron.garden.a", sp_x + dx, sp_z + dz, rot,
                       "Science Park West Kota plaza cast-iron visitor bench")
    for dx, dz in [(-28, -9), (-28, 9), (-12, -14), (-12, 14), (-4, -14), (-4, 14)]:
        try_add_nearby("vegetation.potted.sandstone_palm_trough", sp_x + dx, sp_z + dz, rng.uniform(0, 350),
                       "Science Park West Jaipur sandstone palm planter trough")
        try_add_nearby("lights.wall.bollard.heritage.a", sp_x + dx + 2.2, sp_z + dz, 0.0,
                       "Science Park West heritage walkway bollard light")
    try_add_nearby("market.cart.kulfi.a", sp_x - 29.0, sp_z + 11.0, 75.0,
                   "Jaipur kulfi & snack cart serving Science Park West visitors")
    try_add_nearby("street.waste.twinbin.a", sp_x - 23.0, sp_z - 10.5, 90.0,
                   "Municipal twin waste bin on Science Park West plaza")
    try_add_nearby("vehicles.scooter.activa.a", sp_x - 33.5, sp_z - 6.0, 15.0,
                   "Visitor Honda Activa parked by Science Park West gate")

    # Step 5: Transform i02 Slope Junction (c3_15 around [-2700, 2228]) from bare dirt to Jaipur street
    i2_x, i2_z = -2700.0, 2228.0
    for step in range(-4, 6):
        sy = i2_z + step * 9.0
        for sgn in (-1.0, 1.0):
            add_paving(sidewalk_aliases, i2_x + sgn * 5.2, sy, 175.0,
                       "c3_15 Ram Mandir slope street interlocking paver footpath", min_cell=4.5, lift=0.040)
            add_paving(apron_aliases, i2_x + sgn * 9.5, sy, 175.0,
                       "c3_15 slope street paved frontage apron eliminating bare dirt", min_cell=5.5, lift=0.040)
        if step % 2 == 0:
            try_add_nearby("handmade_p5w21.ground.retaining_wall_10m.a", i2_x - 8.2, sy, 175.0 + step * 0.9,
                           "Dressed Jaipur sandstone retaining wall along c3_15 slope verge")
            try_add_nearby("lights.post.sodium.bazaar.a", i2_x + 6.5, sy, 265.0,
                           "c3_15 Ram Mandir slope street warm sodium lamp post")
            try_add_solid("handmade_p5w21.light.street_pool_warm.a", i2_x + 4.5, sy, 175.0,
                          "c3_15 warm evening streetlight ground pool")
            try_add_nearby("vegetation.tree.neem.mature", i2_x - 10.5, sy, rng.uniform(0, 350),
                           "c3_15 roadside neem shade tree")
    try_add_nearby("market.cart.thela.fruit.a", i2_x + 6.8, i2_z + 12.0, 265.0,
                   "Fruit vendor thela cart on c3_15 paved footpath")
    try_add_nearby("vehicles.auto.cng.green.a", i2_x + 5.8, i2_z + 20.0, 175.0,
                   "Rebuilt CNG auto parked along c3_15 kerb")
    try_add_nearby("vehicles.scooter.activa.a", i2_x - 5.6, i2_z + 14.0, 355.0,
                   "Rebuilt Honda Activa parked along c3_15 footpath")

    # Write all 15 chunks back and update zone.json counts
    total_placements = 0
    distinct_refs = set()
    for cid in Z26_CHUNKS:
        p = REPO / "public/world/part2/z26/chunks" / f"{cid}.json"
        plist = chunks[cid]["placements"]
        total_placements += len(plist)
        for pl in plist:
            distinct_refs.add(pl["ref"])
        with open(p, "w") as f:
            json.dump(chunks[cid], f, indent=2)

    zjson_path = REPO / "public/world/part2/z26/zone.json"
    with open(zjson_path) as f:
        zjson = json.load(f)
    zjson["placements_total"] = total_placements
    zjson["distinct_refs"] = len(distinct_refs)
    with open(zjson_path, "w") as f:
        json.dump(zjson, f, indent=2)

    print("V2 UPGRADE COMPLETE:", json.dumps(stats, indent=2))
    print(f"Total placements: {total_placements}, distinct_refs: {len(distinct_refs)}")


if __name__ == "__main__":
    main()
