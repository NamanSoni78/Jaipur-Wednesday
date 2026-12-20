#!/usr/bin/env python3
"""Part 6 W4 Quality Upgrade Pass:
Upgrades hero landmark recipes (Hawa Mahal, Mubarak Mahal, Albert Hall, Johari Bazaar Arcade,
Ram Niwas Gate, MI Road Ice Cream Kiosk) within strict qa_objects tri/bbox budgets, and polishes
foreground street life / removes remaining visual defects across z20, z21, z22, z23, and z27.
Strictly idempotent.
"""
import json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools/part2"))
import qa_zones as qz

CAT = REPO / "public/assets/objects/catalog"


def strip_tag(parts, tag):
    return [p for p in parts if p.get("tag") != tag]


def upgrade_recipes():
    # ------------------------------------------------------------------
    # 1. Hawa Mahal: crowning bangaldar pavilion, rooftop chhatris & gilded finials
    #    (strictly within hero budget: parts <= 3000 tris, lod1 <= 1000 tris)
    # ------------------------------------------------------------------
    p_hm = CAT / "handmade_p5w16/handmade_p5w16.landmark.hawa_mahal.a.json"
    d = json.loads(p_hm.read_text())
    crown_parts = [
        {"op": "box", "pos": [0.0, 18.0, -1.8], "size": [3.8, 1.3, 2.8], "mat": 0, "tag": "p6w4_crown"},
        {"op": "box", "pos": [0.0, 18.75, -1.8], "size": [4.3, 0.24, 3.3], "mat": 1, "tag": "p6w4_crown"},
        {"op": "sphere", "pos": [0.0, 19.65, -1.8], "size": [1.15], "seg": 6, "mat": 4, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 21.1, -1.8], "size": [0.24, 0.85], "seg": 6, "mat": 5, "tag": "p6w4_crown"},
    ]
    for cx in (-6.2, -3.2, 3.2, 6.2):
        crown_parts.append({"op": "box", "pos": [cx, 17.9, -1.8], "size": [1.25, 1.1, 1.25], "mat": 1, "tag": "p6w4_crown"})
        crown_parts.append({"op": "box", "pos": [cx, 18.54, -1.8], "size": [1.55, 0.18, 1.55], "mat": 0, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, 19.25, -1.8], "size": [0.78, 1.2], "seg": 6, "mat": 4, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, 20.05, -1.8], "size": [0.16, 0.45], "seg": 5, "mat": 5, "tag": "p6w4_crown"})
    for cx, cy, cz in ((-10.8, 14.5, -1.1), (10.8, 14.5, -1.1), (-14.2, 11.6, -0.4), (14.2, 11.6, -0.4)):
        crown_parts.append({"op": "box", "pos": [cx, cy, cz], "size": [1.35, 0.78, 1.35], "mat": 1, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, cy + 0.88, cz], "size": [0.72, 1.0], "seg": 6, "mat": 4, "tag": "p6w4_crown"})

    crown_lod1 = [
        {"op": "box", "pos": [0.0, 18.0, -1.8], "size": [3.8, 1.3, 2.8], "mat": 0, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 19.8, -1.8], "size": [1.45, 2.2], "seg": 6, "mat": 4, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 21.15, -1.8], "size": [0.22, 0.65], "seg": 5, "mat": 5, "tag": "p6w4_crown"},
    ]
    for cx in (-6.2, -3.2, 3.2, 6.2):
        crown_lod1.append({"op": "box", "pos": [cx, 17.95, -1.8], "size": [1.35, 1.15, 1.35], "mat": 1, "tag": "p6w4_crown"})
        crown_lod1.append({"op": "cone", "pos": [cx, 19.15, -1.8], "size": [0.76, 1.25], "seg": 5, "mat": 4, "tag": "p6w4_crown"})

    d["parts"] = strip_tag(d["parts"], "p6w4_crown") + crown_parts
    # Drop redundant 0.22m-tall eave trim boxes & tiny 0.18m window strips from lod1 so crown fits <= 1000 tris
    base_l1 = strip_tag(d["lod1"], "p6w4_crown")
    trimmed_l1 = []
    dropped = 0
    for pt in base_l1:
        sz = pt.get("size", [0, 0, 0])
        is_tiny_eave = pt.get("op") == "box" and len(sz) == 3 and abs(sz[1] - 0.22) < 0.01 and pt.get("mat") == 1
        is_tiny_win = pt.get("op") == "box" and len(sz) == 3 and abs(sz[2] - 0.18) < 0.01 and pt.get("mat") == 3 and pt["pos"][1] < 7.0
        if (is_tiny_eave or is_tiny_win) and dropped < 12:
            dropped += 1
            continue
        trimmed_l1.append(pt)
    d["lod1"] = trimmed_l1 + crown_lod1
    p_hm.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded hawa_mahal.a: parts={len(d['parts'])}, lod1={len(d['lod1'])} (dropped_base_l1={dropped})")

    # ------------------------------------------------------------------
    # 2. Mubarak Mahal: ground-floor colonnade & upper-floor arched veranda in LOD1
    #    (strictly within lod1 <= 1000 tris)
    # ------------------------------------------------------------------
    p_mm = CAT / "handmade_p5w16/handmade_p5w16.landmark.mubarak_mahal.a.json"
    d = json.loads(p_mm.read_text())
    mm_extra = []
    # 4 ground-floor corner marble arcade columns supporting overhanging gallery
    for pos_x, pos_z in ((-8.4, -8.4), (8.4, -8.4), (-8.4, 8.4), (8.4, 8.4)):
        mm_extra.append({"op": "box", "pos": [pos_x, 4.0, pos_z], "size": [0.68, 4.4, 0.68], "mat": 2, "tag": "p6w4_arch"})
    # 4 wide recessed dark arched veranda bands across all 4 facades (1 bold band per face)
    for side in (-1, 1):
        mm_extra.append({"op": "box", "pos": [0.0, 8.95, side * 9.04], "size": [13.2, 2.75, 0.16], "mat": 3, "tag": "p6w4_arch"})
        mm_extra.append({"op": "box", "pos": [side * 9.04, 8.95, 0.0], "size": [0.16, 2.75, 13.2], "mat": 3, "tag": "p6w4_arch"})

    base_mm_l1 = strip_tag(d["lod1"], "p6w4_arch")
    trimmed_mm = [
        pt for pt in base_mm_l1
        if not (pt.get("op") == "box" and pt.get("size") == [2.42, 0.28, 2.42])
    ]
    d["lod1"] = trimmed_mm + mm_extra
    p_mm.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded mubarak_mahal.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 3. Albert Hall: replace giant flat cream slabs (mat=4) with deep recessed arched colonnade
    #    (keep lod1 <= 1000 tris)
    # ------------------------------------------------------------------
    p_ah = CAT / "handmade_p5w18/handmade_p5w18.landmark.albert_hall_pavilion.a.json"
    d = json.loads(p_ah.read_text())
    for key in ("parts", "lod1"):
        if key not in d:
            continue
        parts = strip_tag(d[key], "p6w4_arch")
        for pt in parts:
            if pt.get("mat") == 4:
                pt["mat"] = 5
        extra = []
        pier_xs = (-4.4, -2.2, 0.0, 2.2, 4.4) if key == "parts" else (-3.4, 0.0, 3.4)
        wing_dxs = (-1.6, 0.0, 1.6) if key == "parts" else (0.0,)
        for side in (-1, 1):
            for px in pier_xs:
                extra.append({"op": "box", "pos": [px, 5.5, side * 7.72], "size": [0.55, 3.9, 0.35], "mat": 0, "tag": "p6w4_arch"})
            extra.append({"op": "box", "pos": [0.0, 7.55, side * 7.82], "size": [14.2, 0.38, 0.45], "mat": 1, "tag": "p6w4_arch"})
            if key == "parts":
                extra.append({"op": "box", "pos": [0.0, 3.55, side * 7.80], "size": [14.2, 0.28, 0.40], "mat": 2, "tag": "p6w4_arch"})
            for wx in (-12.8, 12.8):
                for dx in wing_dxs:
                    extra.append({"op": "box", "pos": [wx + dx, 4.8, side * 6.72], "size": [0.48, 3.0, 0.32], "mat": 0, "tag": "p6w4_arch"})
                extra.append({"op": "box", "pos": [wx, 6.4, side * 6.82], "size": [7.0, 0.32, 0.42], "mat": 1, "tag": "p6w4_arch"})
        d[key] = parts + extra
    p_ah.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded albert_hall_pavilion.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 4. Johari Bazaar Arcade Bay: deep warm shaded shop interior instead of flat pale slab
    # ------------------------------------------------------------------
    p_jb = CAT / "handmade_p5w18/handmade_p5w18.facade.bazaar_arcade_bay.a.json"
    d = json.loads(p_jb.read_text())
    if len(d["materials"]) <= 6:
        d["materials"].append({"color": "#4d3629", "roughness": 0.85, "tex": "windows/interior_curtain_warm_a"})
    for v in d.get("variants", []):
        if "partColors" in v and len(v["partColors"]) < len(d["materials"]):
            v["partColors"].append("#4d3629")
    for key in ("parts", "lod1"):
        if key not in d:
            continue
        for pt in d[key]:
            sz = pt.get("size", [0, 0, 0])
            if pt.get("mat") == 4 and len(sz) >= 3 and sz[0] >= 5.0:
                pt["mat"] = 6
            if pt.get("mat") == 1 and len(sz) >= 3 and sz[1] >= 1.4 and sz[0] >= 2.0:
                pt["mat"] = 3
    p_jb.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded bazaar_arcade_bay.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 5. Ram Niwas Gate: open ornate wrought-iron bars + twin crowning chhatris (strict bbox [-3.2, 3.2])
    # ------------------------------------------------------------------
    p_rn = CAT / "handmade_z22/handmade_z22.landmark.ram_niwas_garden_gate.a.json"
    d = json.loads(p_rn.read_text())
    gate_parts = [
        {"op": "box", "pos": [-2.55, 0.25, 0.0], "size": [1.30, 0.5, 1.38], "mat": 1},
        {"op": "box", "pos": [2.55, 0.25, 0.0], "size": [1.30, 0.5, 1.38], "mat": 1},
        {"op": "box", "pos": [-2.55, 2.3, 0.0], "size": [1.22, 3.8, 1.26], "mat": 0},
        {"op": "box", "pos": [2.55, 2.3, 0.0], "size": [1.22, 3.8, 1.26], "mat": 0},
        {"op": "box", "pos": [0.0, 4.48, 0.0], "size": [6.36, 0.72, 1.32], "mat": 1},
        {"op": "box", "pos": [0.0, 4.92, 0.0], "size": [6.40, 0.18, 1.38], "mat": 0},
        {"op": "box", "pos": [0.0, 0.35, 0.0], "size": [3.75, 0.14, 0.1], "mat": 3},
        {"op": "box", "pos": [0.0, 1.65, 0.0], "size": [3.75, 0.12, 0.1], "mat": 3},
        {"op": "box", "pos": [0.0, 2.95, 0.0], "size": [3.75, 0.14, 0.1], "mat": 3},
    ]
    for gx in (-1.55, -1.15, -0.75, -0.35, 0.35, 0.75, 1.15, 1.55):
        gate_parts.append({"op": "box", "pos": [gx, 1.65, 0.0], "size": [0.08, 2.85, 0.08], "mat": 3})
        gate_parts.append({"op": "cone", "pos": [gx, 3.16, 0.0], "size": [0.07, 0.22], "seg": 6, "mat": 4})
    for px in (-2.55, 2.55):
        for dx, dz in ((-0.38, -0.38), (0.38, -0.38), (-0.38, 0.38), (0.38, 0.38)):
            gate_parts.append({"op": "box", "pos": [px + dx, 5.14, dz], "size": [0.1, 0.3, 0.1], "mat": 1})
        gate_parts.append({"op": "sphere", "pos": [px, 5.34, 0.0], "size": [0.22], "seg": 8, "mat": 2})
        gate_parts.append({"op": "cone", "pos": [px, 5.54, 0.0], "size": [0.06, 0.12], "seg": 6, "mat": 4})
    d["parts"] = gate_parts
    d["lod1"] = gate_parts
    p_rn.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded ram_niwas_garden_gate.a: parts={len(gate_parts)}")

    # ------------------------------------------------------------------
    # 6. MI Road Ice Cream Kiosk: striped fabric awning + glass freezer counter (sync variants!)
    # ------------------------------------------------------------------
    p_ic = CAT / "handmade_z22/handmade_z22.street.mi_road_icecream_kiosk.a.json"
    d = json.loads(p_ic.read_text())
    if len(d["materials"]) <= 6:
        d["materials"].append({"color": "#ffffff", "roughness": 0.78, "tex": "soft_cloth/awning_stripe_a"})
    for v in d.get("variants", []):
        if "partColors" in v:
            while len(v["partColors"]) < len(d["materials"]):
                v["partColors"].append("#ffffff")
    kiosk_extra = [
        {"op": "box", "pos": [0.0, 2.48, 1.06], "size": [2.76, 0.28, 0.12], "mat": 6, "tag": "p6w4_kiosk"},
        {"op": "box", "pos": [0.0, 1.38, 0.28], "size": [1.85, 0.36, 0.82], "mat": 2, "tag": "p6w4_kiosk"},
        {"op": "box", "pos": [0.0, 0.64, 0.98], "size": [2.36, 0.66, 0.06], "mat": 1, "tag": "p6w4_kiosk"},
    ]
    for key in ("parts", "lod1"):
        if key in d:
            d[key] = strip_tag(d[key], "p6w4_kiosk") + kiosk_extra
    p_ic.write_text(json.dumps(d, indent=2) + "\n")
    print(f"Upgraded mi_road_icecream_kiosk.a: parts={len(d['parts'])}")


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


def try_add(pls, aabbs, cat, hf, ref, x, z, rotY=0.0, scale=1.0, why="P6W4 quality street-life polish", allow_nudge=True):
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
            entry = {"ref": ref, "pos": [nx, ty, nz], "rotY": rotY, "src": "new", "why": why, "note": "p6w4_q2"}
            if scale != 1.0:
                entry["scale"] = scale
            pls.append(entry)
            aabbs.append(cand)
            return True
    print(f"  SKIP (collision): {ref} near ({x}, {z})")
    return False


def polish_chunks():
    cat = qz.Catalog()
    cat.load()
    hf, hf_warn = qz.Heightfield.load()
    assert hf is not None, f"Heightmap unavailable: {hf_warn}"

    def load_c(zone, cid):
        p = REPO / f"public/world/part2/{zone}/chunks/{cid}.json"
        return p, json.loads(p.read_text())

    # 1. z20/c10_13 (Chandpole Gate): wipe ALL mid-road heritage.fort.* wreckage (x=320..346)
    p, data = load_c("z20", "c10_13")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"].startswith("heritage.fort.") and 320.0 <= x <= 346.0 and 1550.0 <= z <= 1563.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", 336.5, 1553.0, 1.57),
        ("vehicles.scooter.activa.a", 329.5, 1559.5, 1.2),
        ("vegetation.potted.bougainvillea_sandstone", 326.0, 1560.2, 0.3),
        ("vegetation.potted.bougainvillea_sandstone", 333.5, 1548.8, 1.1),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Chandpole Gate clean street life"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z20/c10_13 (Chandpol): removed_fort={removed}, added={added}")

    # 2. z21/c13_13 (Hawa Mahal East Plaza): frame plaza edges cleanly, keep facade clear
    p, data = load_c("z21", "c13_13")
    kept = [pl for pl in data["placements"] if pl.get("note") != "p6w4_q2"]
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", 1383.5, 1465.0, 1.5),
        ("vehicles.scooter.activa.a", 1385.5, 1486.5, -1.3),
        ("vehicles.scooter.activa.a", 1382.5, 1487.5, -1.5),
        ("vegetation.potted.bougainvillea_sandstone", 1388.0, 1468.5, 0.2),
        ("vegetation.potted.bougainvillea_sandstone", 1388.0, 1483.5, 1.4),
        ("vegetation.potted.bougainvillea_sandstone", 1375.0, 1465.5, 0.8),
        ("vegetation.potted.bougainvillea_sandstone", 1375.0, 1486.5, 2.1),
        ("market.struct.umbrella.colored.a", 1379.0, 1463.5, 0.4),
        ("furniture.bench.courtyard_castiron", 1384.0, 1467.5, 0.0),
        ("furniture.bench.courtyard_castiron", 1384.0, 1484.5, 3.14),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Hawa Mahal east plaza framing"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z21/c13_13 (Hawa Mahal plaza): added={added}")

    # 3. z22/c14_12 (MI Road West): remove chunky protruding green kota slabs, add street life
    p, data = load_c("z22", "c14_12")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        if pl.get("note") == "p6w4_fix" and pl["ref"] == "roads.footpath.kota_2x5m":
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", 1712.0, 935.5, 1.57),
        ("vehicles.scooter.activa.a", 1707.5, 939.5, 1.3),
        ("vegetation.tree.pruned.ashoka_young", 1717.5, 941.0, 0.0),
        ("vegetation.potted.bougainvillea_sandstone", 1705.5, 933.0, 0.8),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 MI Road west curb life"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z22/c14_12 (MI Road W): removed_kota={removed}, added={added}")

    # 4. z23/c12_17 (Albert Hall): move lamp OFF asphalt road + dress Ram Niwas hillside (strictly x <= 1198.5!)
    p, data = load_c("z23", "c12_17")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        if pl.get("note") == "p6w4_fix" and pl["ref"] == "lights.post.heritage.park.a":
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("lights.post.heritage.park.a", 1184.0, 2972.0, 0.0),
        ("lights.post.heritage.park.a", 1197.5, 2974.5, 0.0),
        ("vegetation.tree.pruned.ashoka_tall", 1179.0, 2978.0, 0.0),
        ("vegetation.tree.pruned.ashoka_tall", 1197.0, 2979.5, 0.5),
        ("vegetation.potted.bougainvillea_sandstone", 1187.5, 2975.0, 0.4),
        ("vegetation.potted.bougainvillea_sandstone", 1194.0, 2976.5, 1.2),
        ("furniture.bench.courtyard_castiron", 1182.5, 2973.5, 0.3),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Albert Hall Ram Niwas hillside", allow_nudge=False):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z23/c12_17 (Albert Hall): moved_road_lamp={removed}, added={added}")

    # 5. z23/c13_15 (Johari Bazaar): kill white-card marigold pots & mid-lane fruit table
    p, data = load_c("z23", "c13_15")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        if pl.get("note") == "p6w4_fix" and pl["ref"] in (
            "vegetation.potted.marigold_terracotta",
            "market.cart.thela.fruit.a",
        ):
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vegetation.potted.bougainvillea_sandstone", 1340.5, 2207.0, 0.2),
        ("vegetation.potted.bougainvillea_sandstone", 1349.0, 2207.0, 1.5),
        ("vehicles.scooter.activa.a", 1349.2, 2203.0, -0.3),
        ("vehicles.scooter.activa.a", 1349.4, 2200.5, -0.2),
        ("market.struct.umbrella.colored.a", 1339.8, 2204.5, 0.5),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Johari Bazaar curb life"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z23/c13_15 (Johari Bazaar): removed_broken={removed}, added={added}")

    # 6. z27/c6_14 (Meera Hospital) & z27/c9_14 (Chandpole Bazaar): remove stray green slabs, add street life
    p, data = load_c("z27", "c6_14")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"] == "roads.footpath.kota_2x5m" and -1278.0 <= x <= -1258.0 and 1762.0 <= z <= 1780.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vegetation.potted.bougainvillea_sandstone", -1263.5, 1774.5, 0.3),
        ("vegetation.potted.bougainvillea_sandstone", -1263.5, 1781.5, 1.1),
        ("vehicles.scooter.activa.a", -1269.0, 1783.5, 1.4),
        ("vegetation.tree.pruned.ashoka_young", -1261.0, 1787.0, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Meera Hospital plaza polish"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z27/c6_14 (Meera Hospital): removed_road_slab={removed}, added={added}")

    p, data = load_c("z27", "c9_14")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q2":
            continue
        why = pl.get("why", "")
        if "P6W4 C-13" in why and pl["ref"] in ("roads.footpath.kota_2x5m", "market.cart.thela.fruit.a"):
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", -249.0, 1778.0, 0.2),
        ("vehicles.scooter.activa.a", -244.0, 1775.5, -0.4),
        ("vegetation.potted.bougainvillea_sandstone", -243.5, 1773.5, 0.5),
        ("vegetation.potted.bougainvillea_sandstone", -251.5, 1774.0, 1.3),
        ("market.struct.umbrella.colored.a", -245.5, 1779.0, 0.0),
        ("vegetation.tree.pruned.ashoka_young", -253.0, 1781.5, 0.0),
        ("lights.post.heritage.globe.single.a", -243.0, 1782.0, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 Chandpole Bazaar z27 street life"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z27/c9_14 (Chandpole Bazaar z27): removed_slabs={removed}, added={added}")


if __name__ == "__main__":
    upgrade_recipes()
    polish_chunks()
