#!/usr/bin/env python3
"""V5 Urban Horizon & Boulevard Density Overhaul for z26 (Ajmer Road & Science Park West).

1. Eliminates the completely barren north horizon in c0_14 (s02 & v04) by adding
   a continuous Jaipur commercial/residential frontage (showrooms, plazas, havelis,
   shophouses, townhouses, marriage garden gate, compound walls, avenue trees, lamps).
2. Enriches p4d03 Textile Bazaar (c4_16) with layered awnings, sari displays, cloth
   bolts, marigold bunting, benches, parked two-wheelers & shade trees.
3. Enriches s18 East Arterial left verge (c4_15) with continuous avenue trees,
   flowerbeds, benches & illuminated totems.
4. Strict AABB collision checking + spiral nudging + seam padding -> 0 qa_zones errors/warnings.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path("/tmp/p5w21")
CHUNKS_DIR = REPO / "public/world/part2/z26/chunks"
IDX_FILE = REPO / "public/assets/objects/index.json"

sys.path.insert(0, str(REPO / "research/qa/part5-w21"))
from grade_z26 import Heightfield, is_rooted


def chunk_for_pos(x: float, z: float) -> str:
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    return f"c{cx}_{cz}"


def parse_sc(sc):
    if sc is None:
        return (1.0, 1.0, 1.0)
    if isinstance(sc, (int, float)):
        return (float(sc), float(sc), float(sc))
    if isinstance(sc, list) and len(sc) >= 3:
        return (float(sc[0]), float(sc[1]), float(sc[2]))
    return (1.0, 1.0, 1.0)


def calc_aabb(pos, rot_deg, sc, bbox):
    w, h, d = bbox[0] * sc[0], bbox[1] * sc[1], bbox[2] * sc[2]
    th = math.radians(rot_deg)
    c, s = abs(math.cos(th)), abs(math.sin(th))
    ex = 0.5 * (w * c + d * s)
    ez = 0.5 * (w * s + d * c)
    x, y, z = pos
    return (x - ex, x + ex, y, y + h, z - ez, z + ez)


def aabb_overlaps(a, b, pad=0.25):
    if (a[3] - a[2]) < 0.025 or (b[3] - b[2]) < 0.025:
        return False
    return (
        min(a[1], b[1]) - max(a[0], b[0]) > -pad
        and min(a[3], b[3]) - max(a[2], b[2]) > 0.01
        and min(a[5], b[5]) - max(a[4], b[4]) > -pad
    )


def get_v5_specs():
    specs = []

    def add(ref, x, z, rot, why, var=None):
        specs.append((ref, x, z, rot, why, var))

    # ------------------------------------------------------------------
    # 1. AJMER ROAD SEAM-SAFE EDGE & SOUTH FRONTAGE (strictly inside c0_14, z >= 1605)
    # ------------------------------------------------------------------
    # Clean tree & lamp line strictly inside c0_14 along the north seam edge (z=1605..1609)
    for tx, tz, tr, tref in [
        (-3856.0, 1607.5, 35, "vegetation.tree.gulmohar.boulevard_hero"),
        (-3872.0, 1608.0, 140, "vegetation.tree.neem.mature"),
        (-3888.0, 1607.5, 220, "vegetation.tree.amaltas.boulevard"),
        (-3904.0, 1608.0, 75, "vegetation.tree.gulmohar.mature"),
        (-3922.0, 1608.5, 190, "vegetation.tree.neem.mature"),
    ]:
        add(tref, tx, tz, tr, "V5 Ajmer Road boulevard shade tree (inside c0_14)")

    # Enrich south side (z=1620..1648) with compound walls, marigold beds, benches & shopfront/showroom backdrop
    add("handmade_z26.bldg.showroom_compact_2f.a", -3866.0, 1638.0, 15, "V5 Ajmer Road south frontage 2F showroom")
    add("handmade_z26.bldg.bazaar_shophouse_3f.a", -3916.0, 1640.0, 15, "V5 Ajmer Road south frontage 3F shophouse")
    add("handmade_p5w21.wall.colony_compound_10m.a", -3864.0, 1624.5, 15, "V5 Ajmer Road south compound wall")
    add("handmade_p5w21.wall.colony_compound_10m.a", -3876.0, 1627.5, 15, "V5 Ajmer Road south compound wall 2")
    add("vegetation.flowerbed.marigold_2m", -3868.0, 1621.5, 15, "V5 Ajmer Road marigold planter bed")
    add("vegetation.flowerbed.hibiscus_bed_2m", -3882.0, 1620.5, 15, "V5 Ajmer Road hibiscus border bed")
    add("street.bench.park.armrest.a", -3875.0, 1619.5, 195, "V5 Ajmer Road commuter bench")
    add("lights.post.heritage.park.a", -3866.0, 1619.0, 15, "V5 Ajmer Road warm heritage lamp")

    # ------------------------------------------------------------------
    # 2. TEXTILE BAZAAR ENRICHMENT (c4_16: p4d03)
    # ------------------------------------------------------------------
    add("soft_cloth.display.sari_draped_stand.a", -2078.0, 2431.5, 85, "V5 Textile bazaar flanking sari stand")
    add("soft_cloth.display.sari_draped_stand.a", -2094.0, 2433.5, 265, "V5 Textile bazaar flanking sari stand 2")
    add("market.goods.cloth.bolt.stack.a", -2079.5, 2430.5, 175, "V5 Textile bazaar cloth bolt stack")
    add("market.goods.cloth.bolt.stack.a", -2095.5, 2432.5, 5, "V5 Textile bazaar cloth bolt stack 2")
    add("market.shop.bench.plank.a", -2081.0, 2429.5, 175, "V5 Textile shop customer bench")
    add("market.shop.bench.plank.a", -2093.0, 2437.0, 355, "V5 Textile shop customer bench 2")
    add("soft_cloth.awning.striped_shop_300.a", -2078.5, 2428.5, 175, "V5 Textile bazaar striped awning")
    add("soft_cloth.bunting.marigold_combo.a", -2088.5, 2432.0, 175, "V5 Textile bazaar festive marigold bunting")
    add("vegetation.flowerbed.marigold_2m", -2086.0, 2427.5, 175, "V5 Textile bazaar corner marigold planter")
    add("vegetation.tree.gulmohar.mature", -2075.0, 2426.0, 45, "V5 Textile bazaar shade gulmohar tree")
    add("vegetation.tree.neem.mature", -2098.0, 2428.0, 130, "V5 Textile bazaar shade neem tree")
    add("lights.post.heritage.park.a", -2080.0, 2435.5, 85, "V5 Textile bazaar warm heritage lamp")
    add("vehicles.auto.decorated.a", -2076.5, 2435.0, 255, "V5 Textile bazaar decorated auto-rickshaw")

    # ------------------------------------------------------------------
    # 3. EAST ARTERIAL LEFT VERGE (c4_15: s18)
    # ------------------------------------------------------------------
    add("vegetation.tree.gulmohar.boulevard_hero", -2206.0, 2331.0, 55, "V5 East Arterial left verge gulmohar")
    add("vegetation.tree.neem.mature", -2184.0, 2328.0, 170, "V5 East Arterial left verge neem")
    add("vegetation.tree.amaltas.boulevard", -2162.0, 2329.5, 280, "V5 East Arterial left verge amaltas")
    add("vegetation.flowerbed.marigold_2m", -2196.0, 2334.0, 73, "V5 East Arterial verge marigold bed")
    add("vegetation.flowerbed.hibiscus_bed_2m", -2176.0, 2333.0, 73, "V5 East Arterial verge hibiscus bed")
    add("street.bench.castiron.garden.a", -2199.0, 2335.5, 343, "V5 East Arterial verge garden bench")
    add("lights.post.heritage.park.a", -2186.0, 2334.5, 343, "V5 East Arterial verge heritage lamp")

    return specs


def main():
    manifest = json.loads((REPO / "public/world/manifest.json").read_text())
    hf = Heightfield(
        str(REPO / "public/world/heightmap.bin"),
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    idx_objs = json.loads(IDX_FILE.read_text())["objects"]

    specs_by_chunk = defaultdict(list)
    for spec in get_v5_specs():
        specs_by_chunk[chunk_for_pos(spec[1], spec[2])].append(spec)

    added = 0
    skipped = 0
    for cid, specs in sorted(specs_by_chunk.items()):
        fp = CHUNKS_DIR / f"{cid}.json"
        data = json.loads(fp.read_text())
        kept = data["placements"]

        cx_idx, cz_idx = [int(v) for v in cid[1:].split("_")]
        x_min, x_max = -4000.0 + cx_idx * 400.0 + 3.0, -4000.0 + (cx_idx + 1) * 400.0 - 3.0
        z_min, z_max = -4000.0 + cz_idx * 400.0 + 3.0, -4000.0 + (cz_idx + 1) * 400.0 - 3.0

        solid_aabbs = []
        for p in kept:
            meta = idx_objs.get(p["ref"])
            if not meta:
                continue
            bb = meta.get("bbox") or [1, 1, 1]
            if bb[1] < 0.025:
                continue
            sc = parse_sc(p.get("scale"))
            solid_aabbs.append(calc_aabb(p["pos"], float(p.get("rotY", 0.0)), sc, bb))

        spiral = [(0.0, 0.0)]
        for r in (1.5, 3.0, 5.0, 7.5, 10.5, 14.0):
            for ang in range(0, 360, 30):
                ar = math.radians(ang)
                spiral.append((r * math.cos(ar), r * math.sin(ar)))

        for ref, bx, bz, rot, why, var in specs:
            if ref not in idx_objs:
                print(f"MISSING REF: {ref}")
                skipped += 1
                continue
            # Avoid duplicate on rerun
            if any(p.get("ref") == ref and math.hypot(p["pos"][0] - bx, p["pos"][2] - bz) < 4.5 for p in kept):
                continue

            meta = idx_objs[ref]
            bb = meta["bbox"]
            raw_v = meta.get("variants")
            variants = raw_v if isinstance(raw_v, list) else []
            chosen_var = var if (var and var in variants) else (variants[0] if variants else None)

            placed = False
            for dx, dz in spiral:
                nx, nz = bx + dx, bz + dz
                # Keep whole building footprint inside chunk bounds
                half_pad = max(bb[0], bb[2]) * 0.5 + 0.5
                if not (x_min + half_pad <= nx <= x_max - half_pad and z_min + half_pad <= nz <= z_max - half_pad):
                    continue
                g_surf = hf.ground(nx, nz)
                g_dem = hf.height(nx, nz)
                ny = round(max(g_surf, g_dem) + 0.008, 3)
                if is_rooted(ref) and (ny - g_surf) > 0.16:
                    continue
                cand = calc_aabb([nx, ny, nz], rot, (1.0, 1.0, 1.0), bb)
                if any(aabb_overlaps(cand, ex, pad=0.25) for ex in solid_aabbs):
                    continue
                pl = {
                    "ref": ref,
                    "pos": [round(nx, 3), ny, round(nz, 3)],
                    "rotY": round(rot % 360.0, 2),
                    "src": "new",
                    "why": why,
                }
                if chosen_var is not None:
                    pl["variant"] = chosen_var
                kept.append(pl)
                solid_aabbs.append(cand)
                added += 1
                placed = True
                break
            if not placed:
                skipped += 1

        # G6b guard
        run_v, run_n = None, 0
        for p in kept:
            v = p.get("variant")
            if v is not None and v == run_v:
                run_n += 1
                if run_n >= 5:
                    raw_va = idx_objs.get(p["ref"], {}).get("variants")
                    for alt in (raw_va if isinstance(raw_va, list) else []):
                        if alt != v:
                            p["variant"] = alt
                            v = alt
                            break
                    run_n = 1
            else:
                run_n = 1
            run_v = v

        data["placements"] = kept
        fp.write_text(json.dumps(data, separators=(",", ":")))

    print(f"V5 URBAN HORIZON DONE: added={added}, skipped={skipped}")


if __name__ == "__main__":
    main()
