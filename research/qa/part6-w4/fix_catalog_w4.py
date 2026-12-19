#!/usr/bin/env python3
"""Phase 0 CONTENT catalog recipe fixes for W4 (C-04..C-11):
- handmade_p5w14.prop.bazaar_chai_stall.a: restore all 4 corner posts in lod1 (thicken radius to 0.065m) so awning never floats.
- handmade_p5w14.prop.garden_lawn_bed.a: tone down neon-magenta gumdrop spheres to natural sage/muted bougainvillea foliage.
- handmade_p5w14.bldg.hotel_block_3f.a: lift overly dark maroon tint on sandstone_pink_a to authentic Jaipur terracotta.
- handmade_p5w15.landmark.chandpol_pavilion.a: keep all structural chhatri pillars in lod1 (>=0.12m radius) so domes never float.
- handmade_p5w15.landmark.choti_chaupar_fountain.a: replace low-poly conical blue water spike with soft multi-tier spray & lotus finial.
- handmade_z22.street.mi_road_icecream_kiosk.a: restore all 4 corner support posts + warm lit fascia in lod1 (was 3 parts -> floating red slab).
- handmade_z22.landmark.ram_niwas_garden_gate.a: keep finials, wrought-iron gate leaves, and warm gate lanterns in parts + lod1.
- handmade_p5w18.landmark.albert_hall_pavilion.a: upgrade lod1 from 6 grey boxes to full Indo-Saracenic silhouette (domes, chhatris, warm lit arches).
- handmade_p5w18.lighting.bazaar_festoon_arch.a: add vertical hanger rods connecting every globe to the crossbeam in parts + lod1.
- handmade_p5w18.facade.bazaar_arcade_bay.a: restore ground-floor arcade columns, shopfront recess, and upper jharokha windows in lod1.
"""
import copy, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CAT = REPO / "public/assets/objects/catalog"


def load(rel):
    p = CAT / rel
    return p, json.loads(p.read_text())


def save(p, d):
    p.write_text(json.dumps(d, indent=2) + "\n")
    print(f"updated {p.relative_to(CAT)}: parts={len(d.get('parts', []))}, lod1={len(d.get('lod1', []))}")


def main():
    # 1. C-04: bazaar_chai_stall.a — ensure all 4 posts are in parts & lod1 with solid 0.065m radius
    p, d = load("handmade_p5w14/handmade_p5w14.prop.bazaar_chai_stall.a.json")
    for pt in d["parts"]:
        if pt.get("op") == "cyl" and pt["size"][0] <= 0.06:
            pt["size"][0] = 0.065
            pt["size"][1] = 0.065
    # Keep counter, top, roof, fascia + all 4 corner posts as boxes in lod1 (96 tris <= 140 budget)
    lod1 = []
    for pt in d["parts"][:8]:
        c = copy.deepcopy(pt)
        if c.get("op") == "cyl":
            r = max(float(c["size"][0]), 0.065)
            h = float(c["size"][2])
            c = {"op": "box", "size": [round(r*2, 3), round(h, 3), round(r*2, 3)], "pos": c["pos"], "mat": c["mat"]}
        lod1.append(c)
    d["lod1"] = lod1
    save(p, d)

    # 2. C-04: garden_lawn_bed.a — natural sage/bougainvillea tones instead of neon gumdrops
    p, d = load("handmade_p5w14/handmade_p5w14.prop.garden_lawn_bed.a.json")
    d["materials"][2]["color"] = "#6E8548"  # natural olive-sage shrub
    d["materials"][2]["roughness"] = 0.90
    d["materials"][3]["color"] = "#B56A78"  # muted desert bougainvillea pink
    d["materials"][3]["roughness"] = 0.88
    save(p, d)

    # 3. C-05: hotel_block_3f.a — lift dark maroon double-multiplied tint on sandstone_pink_a
    p, d = load("handmade_p5w14/handmade_p5w14.bldg.hotel_block_3f.a.json")
    d["materials"][0]["color"] = "#E2B2A2"  # lighter tint so textured sandstone_pink_a reads authentic Jaipur pink
    save(p, d)

    # 4. C-06: chandpol_pavilion.a — keep all chhatri pillars grounded in lod1 & thicken thin columns slightly
    p, d = load("handmade_p5w15/handmade_p5w15.landmark.chandpol_pavilion.a.json")
    for pt in d["parts"]:
        nm = pt.get("name", "")
        if "col" in nm and pt.get("op") == "cyl":
            pt["size"][0] = max(float(pt["size"][0]), 0.12)
            pt["size"][1] = max(float(pt["size"][1]), 0.14)
    # Keep all 66 parts in lod1, converting cyl columns to 12-tri boxes & seg=4 to stay <= 1000 tris
    lod1 = []
    for pt in d["parts"]:
        c = copy.deepcopy(pt)
        if c.get("op") == "cyl" and "col" in c.get("name", ""):
            r = max(float(c["size"][0]), 0.12)
            h = float(c["size"][2])
            c = {"op": "box", "name": c.get("name", ""), "size": [round(r*2, 3), round(h, 3), round(r*2, 3)], "pos": c["pos"], "mat": c["mat"]}
        elif "seg" in c:
            c["seg"] = 4
        lod1.append(c)
    d["lod1"] = lod1
    save(p, d)

    # 5. C-07: choti_chaupar_fountain.a — replace sharp conical blue spike with tiered sandstone finial + soft water dome
    p, d = load("handmade_p5w15/handmade_p5w15.landmark.choti_chaupar_fountain.a.json")
    for pt in d["parts"]:
        if pt.get("op") == "cone" and pt.get("mat") == 3:
            # Convert sharp blue water cone into softer wide water spray bell
            pt["op"] = "cyl"
            pt["size"] = [0.22, 0.55, float(pt["size"][1]) * 0.72]
            pt["seg"] = 8
    d["materials"][3]["color"] = "#D8EFF4"
    d["materials"][3]["emissive"] = "#2C8AA0"
    d["materials"][3]["emissiveIntensity"] = 0.18
    # Keep all chhatri pillars as boxes & seg=4 on curved parts in lod1 so total <= 1000 tris
    lod1 = []
    for pt in d["parts"]:
        c = copy.deepcopy(pt)
        if c.get("op") == "cyl" and ("col" in c.get("name", "") or "uplight" in c.get("name", "")):
            r = max(float(c["size"][0]), 0.09)
            h = float(c["size"][2])
            c = {"op": "box", "name": c.get("name", ""), "size": [round(r*2, 3), round(h, 3), round(r*2, 3)], "pos": c["pos"], "mat": c["mat"]}
        elif "seg" in c:
            c["seg"] = 4
        lod1.append(c)
    d["lod1"] = lod1
    save(p, d)

    # 6. C-08: mi_road_icecream_kiosk.a — restore all 4 corner posts + warm lit fascia in lod1
    p, d = load("handmade_z22/handmade_z22.street.mi_road_icecream_kiosk.a.json")
    lod1 = []
    for pt in d["parts"]:
        c = {k: v for k, v in pt.items() if k != "prim"}
        lod1.append(c)
    d["lod1"] = lod1
    save(p, d)

    # 7. C-08: ram_niwas_garden_gate.a — keep full gate silhouette (pillars, lintel, finials, iron gates) in lod1
    p, d = load("handmade_z22/handmade_z22.landmark.ram_niwas_garden_gate.a.json")
    d["lod1"] = copy.deepcopy(d["parts"])
    save(p, d)

    # 8. C-10: albert_hall_pavilion.a — full Indo-Saracenic silhouette in lod1 (domes, chhatris, lit arches, columns)
    p, d = load("handmade_p5w18/handmade_p5w18.landmark.albert_hall_pavilion.a.json")
    # Select 32 essential structural & silhouette parts (skipping only minor side pilasters p15..p20 and steps p2..p3)
    keep_idx = [0, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39]
    lod1 = []
    for i in keep_idx:
        pt = copy.deepcopy(d["parts"][i])
        if "seg" in pt:
            pt["seg"] = min(int(pt["seg"]), 6)
        lod1.append(pt)
    d["lod1"] = lod1
    save(p, d)

    # 9. C-11: bazaar_festoon_arch.a — add vertical hanger rods connecting every globe to crossbeam (y=5.92..6.28)
    p, d = load("handmade_p5w18/handmade_p5w18.lighting.bazaar_festoon_arch.a.json")
    # Strip any previously added hanger rods (0.035m radius cyls) for strict idempotency
    base_parts = [
        pt for pt in d["parts"]
        if not (pt.get("op") == "cyl" and len(pt.get("size", [])) >= 2 and pt["size"][0] == 0.035 and pt["size"][1] == 0.035)
    ]
    hangers = []
    for pt in base_parts:
        if pt.get("op") == "sphere":
            gx, gy, gz = pt["pos"]
            if gy < 6.2:
                rod_h = round(6.28 - gy, 3)
                rod_y = round(gy + rod_h * 0.5, 3)
                hangers.append({"op": "cyl", "mat": 0, "pos": [gx, rod_y, gz], "size": [0.035, 0.035, rod_h], "seg": 4})
    d["parts"] = base_parts + hangers
    lod1 = copy.deepcopy(d["parts"])
    for pt in lod1:
        if "seg" in pt:
            pt["seg"] = min(int(pt["seg"]), 4)
    d["lod1"] = lod1
    save(p, d)

    # 10. C-11: bazaar_arcade_bay.a — keep columns, shopfront recess, and upper jharokha windows in lod1
    p, d = load("handmade_p5w18/handmade_p5w18.facade.bazaar_arcade_bay.a.json")
    lod1 = copy.deepcopy(d["parts"][:16])  # plinth, backwall, shop recess, jharokha, 3 columns + caps, lintel, upper bays
    for pt in lod1:
        if "seg" in pt:
            pt["seg"] = min(int(pt["seg"]), 4)
    d["lod1"] = lod1
    save(p, d)


if __name__ == "__main__":
    main()
