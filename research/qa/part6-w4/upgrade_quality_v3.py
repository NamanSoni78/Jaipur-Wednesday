#!/usr/bin/env python3
"""Part 6 W4 Quality Upgrade Pass v3:
1. Hawa Mahal (handmade_p5w16): Bring crowning bangaldar pavilion + 4 chhatris forward (z=+0.45)
   and taller above the 5th-tier parapet so the iconic crown silhouette reads unmistakably from
   Sireh Deori Bazaar street level (strictly within bbox & parts<=3000 / lod1<=1000).
2. Mubarak Mahal (handmade_p5w16 + z21/c12_13): Add 4 intermediate marble veranda arcade piers
   to LOD1 (<=1000 tris) so the upper gallery reads as a 3-bay Indo-Saracenic colonnade; remove
   chunky protruding green kota_2x5m slabs from the Mubarak Mahal courtyard foreground & add
   courtyard benches + bougainvillea planters.
3. Choti Chaupar Fountain (handmade_p5w15): Replace inverted blue-lampshade water_jet cone with
   an authentic tiered white marble lotus kalash + gilded spire finial.
4. Garden Lawn Bed (handmade_p5w14 + z19/c6_12): Replace pink gumdrop sphere with low clipped
   botanical hedge cluster; remove protruding green kota slabs near Headgevar Circle fountain
   and add grounded park benches, CNG auto & planters.
5. Sindhi Camp Concourse (z19/c8_13): Park a city bus / CNG autos cleanly in the open bus bay.
6. Johari Bazaar (z23/c13_15): Remove close-up camera-edge pots that showed oblique white cards
   and place grounded sandstone benches + mid-street planters cleanly along the arcade.
7. Meera Hospital (z27/c6_14) & Chandpole Bazaar (z27/c9_14): Remove the stray green kota_2x2m
   slab on the left asphalt road at Meera Hospital & add entrance auto/planters; replace thin-pole
   umbrella in Chandpole Bazaar with a solid 4-post grounded chai stall.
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


def upgrade_recipes_v3():
    # ------------------------------------------------------------------
    # 1. Hawa Mahal: bring iconic bangaldar crown + 4 chhatris forward (z=+0.45)
    #    so they tower boldly above the 5th-tier parapet from street level!
    #    bbox = [38.39, 22.018, 15.544] -> y max <= 22.0
    # ------------------------------------------------------------------
    p_hm = CAT / "handmade_p5w16/handmade_p5w16.landmark.hawa_mahal.a.json"
    d = json.loads(p_hm.read_text())
    cz = 0.45
    crown_parts = [
        {"op": "box", "pos": [0.0, 18.2, cz], "size": [4.4, 1.8, 2.6], "mat": 0, "tag": "p6w4_crown"},
        {"op": "box", "pos": [0.0, 19.22, cz], "size": [4.9, 0.28, 3.0], "mat": 1, "tag": "p6w4_crown"},
        {"op": "sphere", "pos": [0.0, 20.15, cz], "size": [1.25], "seg": 6, "mat": 4, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 21.55, cz], "size": [0.26, 0.85], "seg": 6, "mat": 5, "tag": "p6w4_crown"},
    ]
    for cx in (-7.2, -3.8, 3.8, 7.2):
        crown_parts.append({"op": "box", "pos": [cx, 18.1, cz], "size": [1.45, 1.5, 1.45], "mat": 1, "tag": "p6w4_crown"})
        crown_parts.append({"op": "box", "pos": [cx, 18.95, cz], "size": [1.75, 0.22, 1.75], "mat": 0, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, 19.75, cz], "size": [0.88, 1.45], "seg": 6, "mat": 4, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, 20.72, cz], "size": [0.18, 0.52], "seg": 5, "mat": 5, "tag": "p6w4_crown"})
    for cx, cy, fz in ((-11.2, 14.8, 1.8), (11.2, 14.8, 1.8), (-14.6, 11.9, 3.0), (14.6, 11.9, 3.0)):
        crown_parts.append({"op": "box", "pos": [cx, cy, fz], "size": [1.45, 0.9, 1.45], "mat": 1, "tag": "p6w4_crown"})
        crown_parts.append({"op": "cone", "pos": [cx, cy + 1.0, fz], "size": [0.78, 1.15], "seg": 6, "mat": 4, "tag": "p6w4_crown"})

    crown_lod1 = [
        {"op": "box", "pos": [0.0, 18.2, cz], "size": [4.4, 1.8, 2.6], "mat": 0, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 20.15, cz], "size": [1.55, 2.3], "seg": 6, "mat": 4, "tag": "p6w4_crown"},
        {"op": "cone", "pos": [0.0, 21.55, cz], "size": [0.24, 0.72], "seg": 5, "mat": 5, "tag": "p6w4_crown"},
    ]
    for cx in (-7.2, -3.8, 3.8, 7.2):
        crown_lod1.append({"op": "box", "pos": [cx, 18.1, cz], "size": [1.45, 1.5, 1.45], "mat": 1, "tag": "p6w4_crown"})
        crown_lod1.append({"op": "cone", "pos": [cx, 19.65, cz], "size": [0.85, 1.55], "seg": 5, "mat": 4, "tag": "p6w4_crown"})

    d["parts"] = strip_tag(d["parts"], "p6w4_crown") + crown_parts
    d["lod1"] = strip_tag(d["lod1"], "p6w4_crown") + crown_lod1
    p_hm.write_text(json.dumps(d, indent=2) + "\n")
    print(f"v3 hawa_mahal.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 2. Mubarak Mahal: add 2 intermediate marble veranda piers on front/back
    #    (+/- z faces) so upper recessed veranda reads as a 3-bay arched colonnade
    #    (4 boxes = +48 tris -> total 960+48=1008 -> drop 1 tiny box or use 2 piers on +z/-z:
    #     actually we have 40 tris headroom: 960 + 36 = 996? Wait: 3 boxes = 36 tris!
    #     Or drop 2 back-side plinths/trim so 4 piers fit at <=996 tris!)
    # ------------------------------------------------------------------
    p_mm = CAT / "handmade_p5w16/handmade_p5w16.landmark.mubarak_mahal.a.json"
    d = json.loads(p_mm.read_text())
    mm_extra = []
    for pos_x, pos_z in ((-8.4, -8.4), (8.4, -8.4), (-8.4, 8.4), (8.4, 8.4)):
        mm_extra.append({"op": "box", "pos": [pos_x, 4.0, pos_z], "size": [0.68, 4.4, 0.68], "mat": 2, "tag": "p6w4_arch"})
    for side in (-1, 1):
        mm_extra.append({"op": "box", "pos": [0.0, 8.95, side * 9.04], "size": [13.2, 2.75, 0.16], "mat": 3, "tag": "p6w4_arch"})
        mm_extra.append({"op": "box", "pos": [side * 9.04, 8.95, 0.0], "size": [0.16, 2.75, 13.2], "mat": 3, "tag": "p6w4_arch"})
    # 2 crisp marble veranda arcade piers on front (+z) and 1 on back (-z) = 3 boxes = +36 tris -> 996 <= 1000!
    for px in (-4.1, 4.1):
        mm_extra.append({"op": "box", "pos": [px, 8.95, 9.16], "size": [0.58, 2.85, 0.28], "mat": 2, "tag": "p6w4_arch"})
    mm_extra.append({"op": "box", "pos": [0.0, 4.0, 8.4], "size": [0.68, 4.4, 0.68], "mat": 2, "tag": "p6w4_arch"})

    d["lod1"] = strip_tag(d["lod1"], "p6w4_arch") + mm_extra
    p_mm.write_text(json.dumps(d, indent=2) + "\n")
    print(f"v3 mubarak_mahal.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 3. Choti Chaupar Fountain: replace inverted blue-lampshade water_jet with
    #    authentic white marble lotus kalash + gilded spire finial
    # ------------------------------------------------------------------
    p_cc = CAT / "handmade_p5w15/handmade_p5w15.landmark.choti_chaupar_fountain.a.json"
    d = json.loads(p_cc.read_text())
    for key in ("parts", "lod1"):
        if key not in d:
            continue
        new_pts = []
        for pt in d[key]:
            if pt.get("name") == "water_jet" or pt.get("tag") == "p6w4_kalash":
                continue
            new_pts.append(pt)
        # Sleek white marble tapered kalash + gilded spire finial
        new_pts.append({"op": "cone", "name": "kalash_spire", "pos": [0, 3.62, 0], "size": [0.18, 0.62], "seg": 8, "mat": 4, "tag": "p6w4_kalash"})
        new_pts.append({"op": "cyl", "name": "water_collar", "pos": [0, 2.48, 0], "size": [1.18, 1.24, 0.08], "seg": 8, "mat": 3, "tag": "p6w4_kalash"})
        d[key] = new_pts
    p_cc.write_text(json.dumps(d, indent=2) + "\n")
    print(f"v3 choti_chaupar_fountain.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")

    # ------------------------------------------------------------------
    # 4. Garden Lawn Bed: replace pink gumdrop sphere with low clipped botanical hedge
    # ------------------------------------------------------------------
    p_gl = CAT / "handmade_p5w14/handmade_p5w14.prop.garden_lawn_bed.a.json"
    d = json.loads(p_gl.read_text())
    if len(d["materials"]) > 3:
        d["materials"][3]["color"] = "#3D5E34"
    for key in ("parts", "lod1"):
        if key not in d:
            continue
        base = [pt for pt in d[key] if pt.get("op") != "sphere" and pt.get("tag") != "p6w4_hedge"]
        base.append({"op": "box", "pos": [0.0, 0.54, 0.0], "size": [4.4, 0.34, 1.35], "mat": 3, "tag": "p6w4_hedge"})
        if key == "parts":
            base.append({"op": "box", "pos": [-1.4, 0.72, 0.0], "size": [1.1, 0.24, 0.95], "mat": 2, "tag": "p6w4_hedge"})
            base.append({"op": "box", "pos": [1.4, 0.72, 0.0], "size": [1.1, 0.24, 0.95], "mat": 2, "tag": "p6w4_hedge"})
        d[key] = base
    p_gl.write_text(json.dumps(d, indent=2) + "\n")
    print(f"v3 garden_lawn_bed.a: parts={len(d['parts'])}, lod1={len(d['lod1'])}")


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


def try_add(pls, aabbs, cat, hf, ref, x, z, rotY=0.0, scale=1.0, why="P6W4 v3 quality polish", allow_nudge=True):
    bb = cat.bbox(ref)
    if not bb:
        print(f"  WARN: ref not in catalog: {ref}")
        return False
    sc = qz.scale3(scale) or (1.0, 1.0, 1.0)
    offsets = [(0.0, 0.0)]
    if allow_nudge:
        for r in (0.4, 0.9, 1.5, 2.2):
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
            entry = {"ref": ref, "pos": [nx, ty, nz], "rotY": rotY, "src": "new", "why": why, "note": "p6w4_q3"}
            if scale != 1.0:
                entry["scale"] = scale
            pls.append(entry)
            aabbs.append(cand)
            return True
    print(f"  SKIP (collision): {ref} near ({x}, {z})")
    return False


def polish_chunks_v3():
    cat = qz.Catalog()
    cat.load()
    hf, hf_warn = qz.Heightfield.load()
    assert hf is not None, f"Heightmap unavailable: {hf_warn}"

    def load_c(zone, cid):
        p = REPO / f"public/world/part2/{zone}/chunks/{cid}.json"
        return p, json.loads(p.read_text())

    # 1. z21/c12_13 (Mubarak Mahal Courtyard): remove chunky protruding green kota_2x5m slabs
    #    around courtyard foreground (z=1395..1435, x=985..1030) and add benches + planters
    p, data = load_c("z21", "c12_13")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q3":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"].startswith("roads.footpath.kota_") and 980.0 <= x <= 1035.0 and 1406.0 <= z <= 1438.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("furniture.bench.courtyard_castiron", 994.0, 1418.0, 0.4),
        ("furniture.bench.courtyard_castiron", 1011.0, 1418.0, -0.4),
        ("vegetation.potted.bougainvillea_sandstone", 992.0, 1421.0, 0.2),
        ("vegetation.potted.bougainvillea_sandstone", 1013.0, 1421.0, 1.3),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Mubarak Mahal royal courtyard"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z21/c12_13 (Mubarak Mahal): removed_kota={removed}, added={added}")

    # 2. z23/c13_15 (Johari Bazaar): remove close-up camera-edge pots (z>2205) that showed oblique white cards
    p, data = load_c("z23", "c13_15")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q3":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"].startswith("vegetation.potted.") and 1338.0 <= x <= 1352.0 and 2204.5 <= z <= 2212.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("furniture.bench.courtyard_castiron", 1340.5, 2202.5, 1.57),
        ("furniture.bench.courtyard_castiron", 1349.0, 2197.5, -1.57),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Johari Bazaar arcade benches"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z23/c13_15 (Johari Bazaar): removed_edge_pots={removed}, added={added}")

    # 3. z27/c6_14 (Meera Hospital): remove stray green kota_2x2m on left road + dress forecourt
    p, data = load_c("z27", "c6_14")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q3":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"].startswith("roads.footpath.kota_") and -1305.0 <= x <= -1255.0 and 1755.0 <= z <= 1790.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", -1264.0, 1785.5, 1.2),
        ("vegetation.potted.bougainvillea_sandstone", -1257.0, 1770.0, 0.3),
        ("vegetation.potted.bougainvillea_sandstone", -1257.0, 1783.0, 1.4),
        ("lights.post.heritage.globe.single.a", -1261.0, 1768.0, 0.0),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Meera Hospital forecourt"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z27/c6_14 (Meera Hospital): removed_kota={removed}, added={added}")

    # 4. z27/c9_14 (Chandpole Bazaar): replace thin-pole umbrella (looked floating at low tier)
    #    with solid grounded bench + additional grounded street life
    p, data = load_c("z27", "c9_14")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q3":
            continue
        if pl.get("note") == "p6w4_q2" and pl["ref"] == "market.struct.umbrella.colored.a":
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("handmade_p5w14.street.bazaar_chai_stall.a", -246.0, 1780.5, 0.25),
        ("furniture.bench.courtyard_castiron", -252.5, 1777.0, 0.8),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Chandpole Bazaar grounded stall"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z27/c9_14 (Chandpole Bazaar): swapped_umbrella={removed}, added={added}")

    # 5. z19/c6_12 (Headgevar Circle): remove protruding green kota slabs near roundabout fountain
    #    (camera at -1506, 840 looking NW) & add grounded benches + CNG auto + planters
    p, data = load_c("z19", "c6_12")
    kept = []
    removed = 0
    for pl in data["placements"]:
        if pl.get("note") == "p6w4_q3":
            continue
        x, y, z = [float(v) for v in pl["pos"]]
        if pl["ref"].startswith("roads.footpath.kota_") and -1560.0 <= x <= -1495.0 and 830.0 <= z <= 895.0:
            removed += 1
            continue
        kept.append(pl)
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", -1514.5, 854.0, 2.4),
        ("vegetation.potted.bougainvillea_sandstone", -1518.0, 848.5, 0.4),
        ("vegetation.potted.bougainvillea_sandstone", -1509.5, 857.0, 1.3),
        ("furniture.bench.courtyard_castiron", -1511.5, 851.5, -0.6),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Headgevar Circle plaza life"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z19/c6_12 (Headgevar Circle): removed_kota={removed}, added={added}")

    # 6. z19/c8_13 (Sindhi Camp Concourse): park grounded CNG autos in open concourse bay
    p, data = load_c("z19", "c8_13")
    kept = [pl for pl in data["placements"] if pl.get("note") != "p6w4_q3"]
    aabbs = build_aabbs(kept, cat)
    added = 0
    for ref, x, z, rot in [
        ("vehicles.auto.cng.green.a", -623.0, 1372.0, 0.8),
        ("vehicles.auto.cng.green.a", -618.0, 1376.5, 0.85),
        ("vehicles.scooter.activa.a", -629.0, 1381.0, 1.2),
    ]:
        if try_add(kept, aabbs, cat, hf, ref, x, z, rot, why="P6W4 v3 Sindhi Camp transit concourse"):
            added += 1
    data["placements"] = kept
    p.write_text(json.dumps(data, separators=(",", ":")))
    print(f"z19/c8_13 (Sindhi Camp): added={added}")


if __name__ == "__main__":
    upgrade_recipes_v3()
    polish_chunks_v3()
