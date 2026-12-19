#!/usr/bin/env python3
"""Phase 0 CONTENT chunk-level fixes for W4 across z19, z20, z22, z23 (C-05, C-06, C-09, C-10, C-11):
- C-05 (z19/c8_13 Sindhi Camp): remove stray asphalt kitchen/bath props (#929..931) & add grounded heritage lamps.
- C-06 (z20/c10_13 Chandpol Gate): remove 4 colliding legacy fort parts right in front of chandpol_pavilion.a
        & add grounded heritage streetlamps flanking the west approach.
- C-09 (z22/c14_12 MI Road West): bridge road gap near (1699..1718, 932..942) with grounded Kota footpath slabs,
        heritage streetlamps, and sandstone bougainvillea planters.
- C-10 (z23/c12_17 Albert Hall): remove overhanging hillside kota slabs, cantilevered retaining walls, and overhanging
        walled_4m road segment on the south/west slope (x=1170..1197, z=2970..2983) while keeping foreground road intact.
- C-11 (z23/c13_15 Johari Bazaar): add grounded bazaar life (CNG auto, flower/fruit carts, marigold planters)
        along the open roadway (x=1341..1348, z=2196..2210).
"""
import json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools/part2"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_zones as qz


def load_chunk(zone, cid):
    p = REPO / f"public/world/part2/{zone}/chunks/{cid}.json"
    return p, json.loads(p.read_text())


def build_aabbs(pls, cat):
    out = []
    for pl in pls:
        bb = cat.bbox(pl["ref"])
        if bb:
            sc = qz.scale3(pl.get("scale", 1.0)) or (1.0, 1.0, 1.0)
            out.append(qz.placement_aabb(pl["pos"], float(pl.get("rotY", 0.0)), sc, bb))
        else:
            out.append(None)
    return out


def try_add(pls, aabbs, cat, hf, ref, x, z, rotY=0.0, scale=1.0, allow_nudge=True):
    bb = cat.bbox(ref)
    if not bb:
        print(f"  WARN: ref not in catalog: {ref}")
        return False
    sc = qz.scale3(scale) or (1.0, 1.0, 1.0)
    offsets = [(0.0, 0.0)]
    if allow_nudge:
        for r in (0.4, 0.8, 1.2, 1.8, 2.5):
            for ang in range(0, 360, 45):
                rad = math.radians(ang)
                offsets.append((round(r * math.cos(rad), 2), round(r * math.sin(rad), 2)))
    for dx, dz in offsets:
        nx, nz = round(x + dx, 2), round(z + dz, 2)
        ty = round(hf.heightAt(nx, nz), 3)
        cand = qz.placement_aabb([nx, ty, nz], rotY, sc, bb)
        hit = False
        for ea in aabbs:
            if ea is not None and qz.overlaps(cand[0], cand[1], ea[0], ea[1], tol=0.019) is not None:
                hit = True
                break
        if not hit:
            entry = {"ref": ref, "pos": [nx, ty, nz], "rotY": rotY, "note": "p6w4_fix"}
            if scale != 1.0:
                entry["scale"] = scale
            pls.append(entry)
            aabbs.append(cand)
            return True
    print(f"  SKIP (collision): {ref} near ({x}, {z})")
    return False


def main():
    cat = qz.Catalog()
    cat.load()
    hf, hf_warn = qz.Heightfield.load()
    assert hf is not None, f"Heightmap unavailable: {hf_warn}"

    # ------------------------------------------------------------------
    # 1. C-05: z19/c8_13 (Sindhi Camp Concourse)
    # ------------------------------------------------------------------
    p, data = load_chunk("z19", "c8_13")
    pls = [pl for pl in data["placements"] if pl.get("note") != "p6w4_fix"]
    removed_z19 = 0
    kept = []
    for pl in pls:
        ref = pl["ref"]
        x, y, z = [float(v) for v in pl["pos"]]
        if (
            ref in (
                "kitchen_bath.storage.matka_set_stand_ladle.a",
                "kitchen_bath.bath.bucket_steel_balti.a",
                "kitchen_bath.bath.tap_longbody_brass.a",
            )
            and -645 <= x <= -625
            and 1390 <= z <= 1410
        ):
            removed_z19 += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added_z19 = 0
    for ref, x, z, rot in [
        ("lights.post.heritage.globe.single.a", -630.5, 1384.0, 0.0),
        ("lights.post.heritage.globe.single.a", -622.0, 1392.0, 1.57),
        ("lights.post.heritage.globe.single.a", -635.5, 1397.5, 3.14),
        ("vegetation.potted.bougainvillea_sandstone", -631.5, 1394.5, 0.5),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot):
            added_z19 += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z19/c8_13: removed={removed_z19}, added={added_z19}, total={len(kept)}")

    # ------------------------------------------------------------------
    # 2. C-06: z20/c10_13 (Chandpol Gate West)
    # ------------------------------------------------------------------
    p, data = load_chunk("z20", "c10_13")
    pls = [pl for pl in data["placements"] if pl.get("note") != "p6w4_fix"]
    removed_z20 = 0
    kept = []
    for pl in pls:
        ref = pl["ref"]
        x, y, z = [float(v) for v in pl["pos"]]
        if (
            ref.startswith("heritage.fort.")
            and 320.0 <= x <= 333.0
            and 1552.0 <= z <= 1562.0
        ):
            removed_z20 += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added_z20 = 0
    for ref, x, z, rot in [
        ("lights.post.heritage.lantern.double.a", 319.5, 1548.5, 0.0),
        ("lights.post.heritage.lantern.double.a", 319.5, 1560.5, 0.0),
        ("vegetation.potted.bougainvillea_sandstone", 322.0, 1549.0, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot):
            added_z20 += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z20/c10_13: removed={removed_z20}, added={added_z20}, total={len(kept)}")

    # ------------------------------------------------------------------
    # 3. C-09: z22/c14_12 (MI Road West)
    # ------------------------------------------------------------------
    p, data = load_chunk("z22", "c14_12")
    kept = [pl for pl in data["placements"] if pl.get("note") != "p6w4_fix"]
    aabbs = build_aabbs(kept, cat)
    added_z22 = 0
    for ref, x, z, rot in [
        ("roads.footpath.kota_2x5m", 1703.5, 938.5, 1.5708),
        ("roads.footpath.kota_2x5m", 1708.8, 938.5, 1.5708),
        ("roads.footpath.kota_2x5m", 1714.1, 938.5, 1.5708),
        ("lights.post.heritage.globe.single.a", 1705.0, 941.2, 0.0),
        ("lights.post.heritage.globe.single.a", 1715.5, 941.2, 0.0),
        ("lights.post.heritage.globe.single.a", 1710.0, 931.5, 3.1416),
        ("vegetation.potted.bougainvillea_sandstone", 1707.5, 940.8, 0.4),
        ("vegetation.potted.bougainvillea_sandstone", 1713.0, 940.8, 1.2),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot):
            added_z22 += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z22/c14_12: added={added_z22}, total={len(kept)}")

    # ------------------------------------------------------------------
    # 4. C-10: z23/c12_17 (Albert Hall South/West Hillside)
    # ------------------------------------------------------------------
    p, data = load_chunk("z23", "c12_17")
    pls = [pl for pl in data["placements"] if pl.get("note") != "p6w4_fix"]
    removed_z23_ah = 0
    kept = []
    for pl in pls:
        ref = pl["ref"]
        x, y, z = [float(v) for v in pl["pos"]]
        if 1168.0 <= x <= 1198.0 and 2969.5 <= z <= 2983.5:
            if ref in (
                "roads.footpath.kota_2x5m",
                "handmade_p5w18.ground.stepped_retaining_wall.a",
            ):
                removed_z23_ah += 1
                continue
            if ref == "roads.seg.walled_4m_10m_worn" and z >= 2973.0:
                removed_z23_ah += 1
                continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added_z23_ah = 0
    for ref, x, z, rot in [
        ("vegetation.bush.park_mound", 1184.0, 2974.0, 0.5),
        ("vegetation.bush.park_mound", 1191.0, 2976.5, 1.3),
        ("lights.post.heritage.park.a", 1191.5, 2968.0, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot):
            added_z23_ah += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z23/c12_17: removed={removed_z23_ah}, added={added_z23_ah}, total={len(kept)}")

    # ------------------------------------------------------------------
    # 5. C-11: z23/c13_15 (Johari Bazaar Foreground Life)
    # ------------------------------------------------------------------
    p, data = load_chunk("z23", "c13_15")
    kept = [pl for pl in data["placements"] if pl.get("note") != "p6w4_fix"]
    aabbs = build_aabbs(kept, cat)
    added_z23_jb = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", 1343.2, 2204.5, 0.12),
        ("vehicles.auto.cng.green.a", 1346.2, 2196.5, 3.05),
        ("market.cart.flower.garland.a", 1340.8, 2201.5, 1.57),
        ("market.cart.thela.fruit.a", 1348.2, 2203.0, -1.57),
        ("vegetation.potted.marigold_terracotta", 1341.2, 2207.5, 0.0),
        ("vegetation.potted.marigold_terracotta", 1348.0, 2207.5, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot):
            added_z23_jb += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z23/c13_15: added={added_z23_jb}, total={len(kept)}")


if __name__ == "__main__":
    main()
