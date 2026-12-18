#!/usr/bin/env python3
"""Generate 12 bespoke Aravalli Sanctuary & Rajput Fort recipes under handmade_p5w2."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "public/assets/objects/catalog/handmade_p5w2"
OUT.mkdir(parents=True, exist_ok=True)


import sys
sys.path.insert(0, str(ROOT / "tools" / "objects"))
import _geom


def write_recipe(rec: dict):
    # Normalize ops to exact PART1-OBJECT-SPEC schema
    for pt in rec["parts"]:
        op = pt["op"]
        if op == "cylinder":
            pt["op"] = "cyl"
            rt = pt.pop("rTop", pt.get("r", 0.5))
            rb = pt.pop("rBot", pt.get("r", 0.5))
            pt.pop("r", None)
            h = pt.pop("h", 1.0)
            pt["size"] = [round(float(rt), 4), round(float(rb), 4), round(float(h), 4)]
            pt["seg"] = int(pt.get("seg", 8))
        elif op == "sphere":
            r = pt.pop("r", 0.5)
            pt.pop("wSeg", None)
            pt.pop("hSeg", None)
            pt["size"] = [round(float(r), 4)]
            pt["seg"] = int(min(pt.get("seg", 8), 8))
        elif op == "cone":
            r = max(pt.pop("rBot", 0), pt.pop("rTop", 0), pt.pop("r", 0.5))
            h = pt.pop("h", 0.5)
            pt["size"] = [round(float(r), 4), round(float(h), 4)]
            pt["seg"] = int(pt.get("seg", 8))

    # Compute exact AABB via _geom
    bb = _geom.Aabb()
    for pt in rec["parts"]:
        pbb = _geom.part_aabb(pt)
        assert pbb is not None and pbb.valid(), f"Invalid AABB for {rec['id']} part {pt}"
        bb.add(pbb)

    # Shift minY to 0.0
    min_y = bb.lo[1]
    if abs(min_y) > 1e-4:
        for pt in rec["parts"]:
            pt["pos"][1] = round(pt["pos"][1] - min_y, 4)
        if "anchors" in rec:
            for k, v in rec["anchors"].items():
                if isinstance(v, list) and len(v) == 3:
                    v[1] = round(v[1] - min_y, 4)
        bb = _geom.Aabb()
        for pt in rec["parts"]:
            bb.add(_geom.part_aabb(pt))

    # Symmetric bbox around origin in X and Z (and include anchors)
    max_x = max(abs(bb.lo[0]), abs(bb.hi[0]))
    max_z = max(abs(bb.lo[2]), abs(bb.hi[2]))
    max_y = bb.hi[1]
    if "anchors" in rec:
        for k, v in rec["anchors"].items():
            if isinstance(v, list) and len(v) == 3:
                max_x = max(max_x, abs(v[0]))
                max_y = max(max_y, v[1])
                max_z = max(max_z, abs(v[2]))

    rec["bbox"] = [round(max_x * 2.0, 3), round(max_y, 3), round(max_z * 2.0, 3)]
    tris = _geom.parts_tri_count(rec["parts"])
    tags = [t for t in rec.get("tags", []) if not t.startswith("class:")]
    if tris > 1200:
        tags.append("class:hero")
    elif tris > 350:
        tags.append("class:detail")
    rec["tags"] = tags
    rec["category"] = "handmade_p5w2"
    path = OUT / f"{rec['id']}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")


# 1. Dressed Sandstone Courtyard Plaza (10x10m with deep 1.6m retaining skirt)
write_recipe({
    "id": "handmade_p5w2.ground.sandstone_plaza_10x10.a",
    "label": "Aravalli Dressed Sandstone Courtyard Terrace 10x10m",
    "tags": ["ground", "plaza", "sandstone", "courtyard", "aravalli", "class:arch"],
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#b89b72", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/tile_court_a", "color": "#d6b992", "roughness": 0.85, "metalness": 0.0},
        {"tex": "heritage/sandstone_red_a", "color": "#b25f4a", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "aravalli_buff", "partColors": ["#b89b72", "#d6b992", "#b25f4a"]},
        {"name": "jaipur_pink", "partColors": ["#b78374", "#d9a094", "#a95244"]},
        {"name": "kota_slate", "partColors": ["#8d8a7e", "#9aa097", "#7d6859"]},
    ],
    "parts": [
        # Deep battered retaining base (y: 0..1.45)
        {"op": "box", "pos": [0, 0.725, 0], "size": [10.0, 1.45, 10.0], "mat": 0},
        # Upper dressed sandstone paving deck (y: 1.45..1.60)
        {"op": "box", "pos": [0, 1.525, 0], "size": [10.2, 0.15, 10.2], "mat": 1},
        # Perimeter red-sandstone coping trim (4 edges)
        {"op": "box", "pos": [0, 1.66, 4.95], "size": [10.2, 0.12, 0.32], "mat": 2},
        {"op": "box", "pos": [0, 1.66, -4.95], "size": [10.2, 0.12, 0.32], "mat": 2},
        {"op": "box", "pos": [4.95, 1.66, 0], "size": [0.32, 0.12, 9.6], "mat": 2},
        {"op": "box", "pos": [-4.95, 1.66, 0], "size": [0.32, 0.12, 9.6], "mat": 2},
    ],
})

# 2. Stepped Sandstone Shrine Jagati Plinth (6x6m, 1.2m tall)
write_recipe({
    "id": "handmade_p5w2.ground.sandstone_plinth_6x6.a",
    "label": "Stepped Jaipur Sandstone Shrine Jagati Plinth 6x6m",
    "tags": ["ground", "plinth", "shrine", "jagati", "sandstone", "class:arch"],
    "materials": [
        {"tex": "heritage/stepwell_stone_a", "color": "#c6a376", "roughness": 0.9, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#d68d82", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/tile_court_a", "color": "#e2cda8", "roughness": 0.82, "metalness": 0.0},
    ],
    "variants": [
        {"name": "jaipur_pink", "partColors": ["#c6a376", "#d68d82", "#e2cda8"]},
        {"name": "buff_sandstone", "partColors": ["#b89b72", "#d0b284", "#e4d5b7"]},
        {"name": "red_sandstone", "partColors": ["#9d5a46", "#b8644c", "#d8b498"]},
    ],
    "parts": [
        {"op": "box", "pos": [0, 0.45, 0], "size": [6.4, 0.90, 6.4], "mat": 0},
        {"op": "box", "pos": [0, 1.00, 0], "size": [6.0, 0.20, 6.0], "mat": 1},
        {"op": "box", "pos": [0, 1.16, 0], "size": [5.8, 0.12, 5.8], "mat": 2},
        # Front entrance steps (+Z)
        {"op": "box", "pos": [0, 0.96, 3.25], "size": [2.2, 0.18, 0.55], "mat": 1},
        {"op": "box", "pos": [0, 0.78, 3.65], "size": [2.4, 0.18, 0.55], "mat": 0},
        # 4 corner lotus bollards
        {"op": "cylinder", "pos": [2.75, 1.42, 2.75], "rTop": 0.14, "rBot": 0.18, "h": 0.42, "mat": 1},
        {"op": "cylinder", "pos": [-2.75, 1.42, 2.75], "rTop": 0.14, "rBot": 0.18, "h": 0.42, "mat": 1},
        {"op": "cylinder", "pos": [2.75, 1.42, -2.75], "rTop": 0.14, "rBot": 0.18, "h": 0.42, "mat": 1},
        {"op": "cylinder", "pos": [-2.75, 1.42, -2.75], "rTop": 0.14, "rBot": 0.18, "h": 0.42, "mat": 1},
    ],
})

# 3. Aravalli Stepped Stone Mountain Trail Slab (3.2x4.0m with kerbs & deep pitching)
write_recipe({
    "id": "handmade_p5w2.ground.trail_step_slab_3x4.a",
    "label": "Aravalli Hand-Dressed Stone Trail Step 3.2x4m",
    "tags": ["ground", "trail", "stone", "kerb", "aravalli", "class:arch"],
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#9f8767", "roughness": 0.94, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#c7b190", "roughness": 0.88, "metalness": 0.0},
        {"tex": "roads/concrete_kerb_a", "color": "#b49e84", "roughness": 0.90, "metalness": 0.0},
    ],
    "variants": [
        {"name": "aravalli_quartzite", "partColors": ["#9f8767", "#c7b190", "#b49e84"]},
        {"name": "kota_dressed", "partColors": ["#8b8779", "#a3a79c", "#b8aa96"]},
        {"name": "red_sandstone", "partColors": ["#9c634f", "#ba7a62", "#c8a98d"]},
    ],
    "parts": [
        # Deep pitched rubble foundation
        {"op": "box", "pos": [0, 0.30, 0], "size": [3.2, 0.60, 4.0], "mat": 0},
        # Dressed stone walking surface
        {"op": "box", "pos": [0, 0.64, 0], "size": [2.8, 0.08, 4.0], "mat": 1},
        # Raised stone kerbs left & right
        {"op": "box", "pos": [-1.52, 0.69, 0], "size": [0.24, 0.18, 4.0], "mat": 2},
        {"op": "box", "pos": [1.52, 0.69, 0], "size": [0.24, 0.18, 4.0], "mat": 2},
    ],
})

# 4. Aravalli Compacted Murrum & Kerb Trail Pad (4.0x4.0m)
write_recipe({
    "id": "handmade_p5w2.ground.trail_gravel_pad_4x4.a",
    "label": "Aravalli Murrum & Stone-Kerb Trail Segment 4x4m",
    "tags": ["ground", "trail", "gravel", "kerb", "aravalli", "class:arch"],
    "materials": [
        {"tex": "roads/embankment_slope_a", "color": "#9c8364", "roughness": 0.95, "metalness": 0.0},
        {"tex": "roads/kankar_dirt_a", "color": "#bca07c", "roughness": 0.93, "metalness": 0.0},
        {"tex": "heritage/fort_rubble_a", "color": "#a78c6a", "roughness": 0.91, "metalness": 0.0},
    ],
    "variants": [
        {"name": "aravalli_murrum", "partColors": ["#9c8364", "#bca07c", "#a78c6a"]},
        {"name": "dry_kankar", "partColors": ["#a89476", "#c6b292", "#9e8e76"]},
        {"name": "forest_loam", "partColors": ["#84745c", "#9e8c6e", "#8d7c64"]},
    ],
    "parts": [
        {"op": "box", "pos": [0, 0.25, 0], "size": [4.0, 0.50, 4.0], "mat": 0},
        {"op": "box", "pos": [0, 0.54, 0], "size": [3.5, 0.08, 4.0], "mat": 1},
        {"op": "box", "pos": [-1.85, 0.58, 0], "size": [0.30, 0.16, 4.0], "mat": 2},
        {"op": "box", "pos": [1.85, 0.58, 0], "size": [0.30, 0.16, 4.0], "mat": 2},
    ],
})

# 5. Rajasthan Forest Department Aravalli Chowki Office Building (9x6x3.8m)
write_recipe({
    "id": "handmade_p5w2.bldg.forest_chowki_office.a",
    "label": "Rajasthan Forest Department Aravalli Chowki Office",
    "tags": ["building", "chowki", "forest", "verandah", "aravalli", "class:arch"],
    "anchors": {"lightEmit": [0.0, 2.95, 2.25]},
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#a88d68", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/lime_plaster_aged_a", "color": "#e5cda2", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/sandstone_red_a", "color": "#9f4b3a", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#4f3a28", "roughness": 0.78, "metalness": 0.0},
        {"color": "#ffcf78", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffb84d", "emissiveIntensity": 2.2},
    ],
    "variants": [
        {"name": "forest_ochre", "partColors": ["#a88d68", "#e5cda2", "#9f4b3a", "#4f3a28", "#ffcf78"]},
        {"name": "jaipur_terracotta", "partColors": ["#a28268", "#d89c88", "#8f4235", "#4a3324", "#ffcf78"]},
        {"name": "lime_white", "partColors": ["#9d8b74", "#ebe4d4", "#9c4e3e", "#463526", "#ffcf78"]},
    ],
    "parts": [
        # Heavy stone plinth (0..0.8m)
        {"op": "box", "pos": [0, 0.4, 0], "size": [9.2, 0.8, 6.4], "mat": 0},
        # Main office masonry body (back 4.2m)
        {"op": "box", "pos": [0, 2.2, -0.9], "size": [8.6, 2.8, 4.2], "mat": 1},
        # Sloped roof / parapet cornice slab
        {"op": "box", "pos": [0, 3.72, 0.1], "size": [9.4, 0.24, 6.6], "mat": 2},
        # Rooftop parapet rim
        {"op": "box", "pos": [0, 4.02, -3.05], "size": [9.2, 0.36, 0.24], "mat": 1},
        {"op": "box", "pos": [0, 4.02, 3.25], "size": [9.2, 0.36, 0.24], "mat": 1},
        {"op": "box", "pos": [-4.5, 4.02, 0.1], "size": [0.24, 0.36, 6.1], "mat": 1},
        {"op": "box", "pos": [4.5, 4.02, 0.1], "size": [0.24, 0.36, 6.1], "mat": 1},
        # 4 verandah sandstone columns
        {"op": "box", "pos": [-3.9, 2.2, 2.85], "size": [0.34, 2.8, 0.34], "mat": 2},
        {"op": "box", "pos": [-1.3, 2.2, 2.85], "size": [0.34, 2.8, 0.34], "mat": 2},
        {"op": "box", "pos": [1.3, 2.2, 2.85], "size": [0.34, 2.8, 0.34], "mat": 2},
        {"op": "box", "pos": [3.9, 2.2, 2.85], "size": [0.34, 2.8, 0.34], "mat": 2},
        # Front wooden door + warm glowing windows
        {"op": "box", "pos": [0, 1.85, 1.24], "size": [1.3, 2.1, 0.12], "mat": 3},
        {"op": "box", "pos": [-2.6, 2.15, 1.24], "size": [1.2, 1.1, 0.12], "mat": 4},
        {"op": "box", "pos": [2.6, 2.15, 1.24], "size": [1.2, 1.1, 0.12], "mat": 4},
        # Verandah warm ceiling lantern bulb
        {"op": "sphere", "pos": [0, 3.25, 2.25], "r": 0.16, "mat": 4},
        # Front steps down from verandah
        {"op": "box", "pos": [0, 0.45, 3.45], "size": [2.4, 0.3, 0.6], "mat": 0},
        {"op": "box", "pos": [0, 0.15, 3.95], "size": [2.6, 0.3, 0.6], "mat": 0},
    ],
})

# 6. Hathni Kund Valley Ashram Dharamshala Hall (11x7x4.4m)
write_recipe({
    "id": "handmade_p5w2.bldg.ashram_dharamshala.a",
    "label": "Hathni Kund Valley Ashram Dharamshala Hall",
    "tags": ["building", "ashram", "heritage", "aravalli", "class:arch"],
    "anchors": {"lightEmit": [0.0, 3.3, 2.8]},
    "materials": [
        {"tex": "heritage/stepwell_stone_a", "color": "#bfa177", "roughness": 0.9, "metalness": 0.0},
        {"tex": "heritage/lime_plaster_aged_a", "color": "#f1eadc", "roughness": 0.87, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#d4857a", "roughness": 0.85, "metalness": 0.0},
        {"tex": "heritage/brass_gilded_a", "color": "#d6a84f", "roughness": 0.38, "metalness": 0.72},
        {"color": "#ffd27d", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffae3d", "emissiveIntensity": 2.4},
    ],
    "variants": [
        {"name": "ashram_lime_pink", "partColors": ["#bfa177", "#f1eadc", "#d4857a", "#d6a84f", "#ffd27d"]},
        {"name": "saffron_ochre", "partColors": ["#b5936a", "#ebd5ae", "#c76c52", "#d6a84f", "#ffd27d"]},
        {"name": "sandstone_buff", "partColors": ["#ab8f68", "#e8ddc6", "#c49c6e", "#d6a84f", "#ffd27d"]},
    ],
    "parts": [
        # Stepped stone plinth (0..1.1m)
        {"op": "box", "pos": [0, 0.55, 0], "size": [11.2, 1.1, 7.2], "mat": 0},
        # Main lime-white hall (back 5.0m)
        {"op": "box", "pos": [0, 2.75, -0.9], "size": [10.4, 3.3, 4.8], "mat": 1},
        # Red/pink sandstone chhajja eave overhang
        {"op": "box", "pos": [0, 4.5, 0.2], "size": [11.4, 0.24, 7.4], "mat": 2},
        # Parapet & 4 corner chhatri dome finials
        {"op": "box", "pos": [0, 4.86, 3.65], "size": [11.0, 0.5, 0.28], "mat": 1},
        {"op": "box", "pos": [0, 4.86, -3.25], "size": [11.0, 0.5, 0.28], "mat": 1},
        {"op": "box", "pos": [-5.35, 4.86, 0.2], "size": [0.28, 0.5, 6.7], "mat": 1},
        {"op": "box", "pos": [5.35, 4.86, 0.2], "size": [0.28, 0.5, 6.7], "mat": 1},
        {"op": "sphere", "pos": [-5.2, 5.45, 3.5], "r": 0.42, "mat": 1},
        {"op": "sphere", "pos": [5.2, 5.45, 3.5], "r": 0.42, "mat": 1},
        {"op": "sphere", "pos": [-5.2, 5.45, -3.1], "r": 0.42, "mat": 1},
        {"op": "sphere", "pos": [5.2, 5.45, -3.1], "r": 0.42, "mat": 1},
        {"op": "cone", "pos": [-5.2, 5.98, 3.5], "rBot": 0.10, "rTop": 0.01, "h": 0.35, "mat": 3},
        {"op": "cone", "pos": [5.2, 5.98, 3.5], "rBot": 0.10, "rTop": 0.01, "h": 0.35, "mat": 3},
        # 5 verandah arcade pillars
        {"op": "box", "pos": [-4.8, 2.75, 3.1], "size": [0.38, 3.3, 0.38], "mat": 2},
        {"op": "box", "pos": [-2.4, 2.75, 3.1], "size": [0.38, 3.3, 0.38], "mat": 2},
        {"op": "box", "pos": [0.0, 2.75, 3.1], "size": [0.38, 3.3, 0.38], "mat": 2},
        {"op": "box", "pos": [2.4, 2.75, 3.1], "size": [0.38, 3.3, 0.38], "mat": 2},
        {"op": "box", "pos": [4.8, 2.75, 3.1], "size": [0.38, 3.3, 0.38], "mat": 2},
        # Warm glowing ashram doorway & windows
        {"op": "box", "pos": [0, 2.2, 1.54], "size": [1.6, 2.2, 0.12], "mat": 4},
        {"op": "box", "pos": [-3.2, 2.6, 1.54], "size": [1.3, 1.2, 0.12], "mat": 4},
        {"op": "box", "pos": [3.2, 2.6, 1.54], "size": [1.3, 1.2, 0.12], "mat": 4},
        # Entrance steps (+Z)
        {"op": "box", "pos": [0, 0.72, 3.85], "size": [3.0, 0.36, 0.65], "mat": 0},
        {"op": "box", "pos": [0, 0.36, 4.45], "size": [3.2, 0.36, 0.65], "mat": 0},
    ],
})

# 7. Aravalli Stone & Timber Forest Rest Hut (7x5x3.4m)
write_recipe({
    "id": "handmade_p5w2.bldg.forest_rest_hut.a",
    "label": "Aravalli Stone & Timber Forest Rest Hut",
    "tags": ["building", "hut", "forest", "aravalli", "class:arch"],
    "anchors": {"lightEmit": [0.0, 2.6, 2.1]},
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#a88f6c", "roughness": 0.93, "metalness": 0.0},
        {"tex": "heritage/sandstone_red_a", "color": "#a7523f", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#553b27", "roughness": 0.80, "metalness": 0.0},
        {"color": "#ffd27a", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffae3d", "emissiveIntensity": 2.2},
    ],
    "variants": [
        {"name": "aravalli_stone", "partColors": ["#a88f6c", "#a7523f", "#553b27", "#ffd27a"]},
        {"name": "weathered_ochre", "partColors": ["#b89c72", "#9e5942", "#4e3826", "#ffd27a"]},
        {"name": "pink_sandstone", "partColors": ["#b88376", "#a84f40", "#513726", "#ffd27a"]},
    ],
    "parts": [
        {"op": "box", "pos": [0, 0.45, 0], "size": [7.2, 0.9, 5.4], "mat": 0},
        {"op": "box", "pos": [0, 2.0, -0.7], "size": [6.4, 2.2, 3.6], "mat": 0},
        # Pitched terracotta tile roof (stepped gable)
        {"op": "box", "pos": [0, 3.22, 0.1], "size": [7.6, 0.24, 5.8], "mat": 1},
        {"op": "box", "pos": [0, 3.55, 0.1], "size": [5.6, 0.42, 4.2], "mat": 1},
        # Timber verandah posts
        {"op": "box", "pos": [-3.0, 2.0, 2.3], "size": [0.24, 2.2, 0.24], "mat": 2},
        {"op": "box", "pos": [-1.0, 2.0, 2.3], "size": [0.24, 2.2, 0.24], "mat": 2},
        {"op": "box", "pos": [1.0, 2.0, 2.3], "size": [0.24, 2.2, 0.24], "mat": 2},
        {"op": "box", "pos": [3.0, 2.0, 2.3], "size": [0.24, 2.2, 0.24], "mat": 2},
        # Door + warm glowing windows + porch lantern
        {"op": "box", "pos": [0, 1.8, 1.14], "size": [1.1, 1.8, 0.10], "mat": 2},
        {"op": "box", "pos": [-2.0, 2.05, 1.14], "size": [1.0, 0.9, 0.10], "mat": 3},
        {"op": "box", "pos": [2.0, 2.05, 1.14], "size": [1.0, 0.9, 0.10], "mat": 3},
        {"op": "sphere", "pos": [0, 2.85, 2.05], "r": 0.14, "mat": 3},
    ],
})

# 8. Kacchawa Shikargah Fortified Hunting Terrace & Bastion Plinth (10x8x2.4m)
write_recipe({
    "id": "handmade_p5w2.bldg.shikargah_pavilion_base.a",
    "label": "Kacchawa Shikargah Fortified Stone Terrace 10x8m",
    "tags": ["building", "heritage", "fort", "shikargah", "terrace", "class:arch"],
    "anchors": {"lightEmit": [0.0, 2.8, 3.6]},
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#b99a6c", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/sandstone_buff_a", "color": "#d6b888", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/merlon_slit_a", "color": "#c9a676", "roughness": 0.88, "metalness": 0.0},
        {"color": "#ffb84d", "roughness": 0.2, "metalness": 0.0, "emissive": "#ff9524", "emissiveIntensity": 2.6},
    ],
    "variants": [
        {"name": "jaigarh_ochre", "partColors": ["#b99a6c", "#d6b888", "#c9a676", "#ffb84d"]},
        {"name": "nahargarh_buff", "partColors": ["#c2a57a", "#dec497", "#d0b284", "#ffb84d"]},
        {"name": "red_sandstone", "partColors": ["#9e5f48", "#bd7a5e", "#b26d52", "#ffb84d"]},
    ],
    "parts": [
        # Heavy battered stone terrace base (0..1.8m)
        {"op": "box", "pos": [0, 0.9, 0], "size": [10.4, 1.8, 8.4], "mat": 0},
        # Dressed sandstone top deck (1.8..2.0m)
        {"op": "box", "pos": [0, 1.9, 0], "size": [10.6, 0.2, 8.6], "mat": 1},
        # Merlon battlements on back & sides
        {"op": "box", "pos": [0, 2.45, -4.0], "size": [10.2, 0.9, 0.45], "mat": 2},
        {"op": "box", "pos": [-4.95, 2.45, 0], "size": [0.45, 0.9, 7.6], "mat": 2},
        {"op": "box", "pos": [4.95, 2.45, 0], "size": [0.45, 0.9, 7.6], "mat": 2},
        # Front grand steps (+Z)
        {"op": "box", "pos": [0, 1.35, 4.65], "size": [3.2, 0.9, 0.9], "mat": 1},
        {"op": "box", "pos": [0, 0.45, 5.45], "size": [3.4, 0.9, 0.9], "mat": 0},
        # 2 glowing mashal fire-bowls flanking steps
        {"op": "cylinder", "pos": [-2.1, 2.35, 3.85], "rTop": 0.26, "rBot": 0.20, "h": 0.7, "mat": 1},
        {"op": "sphere", "pos": [-2.1, 2.82, 3.85], "r": 0.22, "mat": 3},
        {"op": "cylinder", "pos": [2.1, 2.35, 3.85], "rTop": 0.26, "rBot": 0.20, "h": 0.7, "mat": 1},
        {"op": "sphere", "pos": [2.1, 2.82, 3.85], "r": 0.22, "mat": 3},
    ],
})

# 9. Battered Aravalli Retaining Wall (6x2.4x0.9m)
write_recipe({
    "id": "handmade_p5w2.wall.aravalli_retaining_6m.a",
    "label": "Aravalli Battered Stone Retaining Wall 6m",
    "tags": ["wall", "retaining", "ground", "aravalli", "class:arch"],
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#a78c68", "roughness": 0.94, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#c9b08a", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "aravalli_rubble", "partColors": ["#a78c68", "#c9b08a"]},
        {"name": "quartzite_grey", "partColors": ["#8d877a", "#b2aa9a"]},
        {"name": "ochre_lime", "partColors": ["#b99a6d", "#d9c199"]},
    ],
    "parts": [
        {"op": "box", "pos": [0, 0.65, 0], "size": [6.0, 1.3, 0.95], "mat": 0},
        {"op": "box", "pos": [0, 1.75, 0], "size": [6.0, 0.9, 0.72], "mat": 0},
        {"op": "box", "pos": [0, 2.30, 0], "size": [6.08, 0.20, 0.84], "mat": 1},
    ],
})

# 10. Continuous Rajput Fort Rampart Wall with Merlons (6x3.6x1.2m)
write_recipe({
    "id": "handmade_p5w2.wall.rajput_fort_rampart_6m.a",
    "label": "Rajput Fort Sandstone Rampart Wall with Merlons 6m",
    "tags": ["wall", "fort", "heritage", "rampart", "merlon", "class:arch"],
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#ba9a6b", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/merlon_slit_a", "color": "#d4b584", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/lime_plaster_aged_a", "color": "#ebe2cf", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "nahargarh_ochre", "partColors": ["#ba9a6b", "#d4b584", "#ebe2cf"]},
        {"name": "jaigarh_amber", "partColors": ["#b18b5a", "#cb9f6a", "#e4d7be"]},
        {"name": "red_sandstone", "partColors": ["#9d5a45", "#b86d54", "#e5d5c0"]},
    ],
    "parts": [
        # Main battered fort wall
        {"op": "box", "pos": [0, 1.3, 0], "size": [6.0, 2.6, 1.2], "mat": 0},
        # White lime string-course molding
        {"op": "box", "pos": [0, 2.68, 0], "size": [6.06, 0.16, 1.28], "mat": 2},
        # 4 distinct kangura merlons across 6m
        {"op": "box", "pos": [-2.25, 3.18, 0.35], "size": [1.15, 0.84, 0.42], "mat": 1},
        {"op": "box", "pos": [-0.75, 3.18, 0.35], "size": [1.15, 0.84, 0.42], "mat": 1},
        {"op": "box", "pos": [0.75, 3.18, 0.35], "size": [1.15, 0.84, 0.42], "mat": 1},
        {"op": "box", "pos": [2.25, 3.18, 0.35], "size": [1.15, 0.84, 0.42], "mat": 1},
    ],
})

# 11. Forest Department Solar Chowki Light Mast (4.5m tall, warm LED night pool)
write_recipe({
    "id": "handmade_p5w2.light.solar_chowki_mast.a",
    "label": "Forest Department Solar Compound Light Mast 4.5m",
    "tags": ["light", "solar", "chowki", "night", "class:prop"],
    "anchors": {"lightEmit": [0.0, 4.15, 0.55]},
    "materials": [
        {"tex": "roads/concrete_kerb_a", "color": "#8f8c82", "roughness": 0.90, "metalness": 0.0},
        {"color": "#3d4a44", "roughness": 0.52, "metalness": 0.65},
        {"color": "#1c2d4a", "roughness": 0.25, "metalness": 0.35},
        {"color": "#fff0c4", "roughness": 0.15, "metalness": 0.0, "emissive": "#ffcf73", "emissiveIntensity": 3.0},
    ],
    "variants": [
        {"name": "forest_green_pole", "partColors": ["#8f8c82", "#3d4a44", "#1c2d4a", "#fff0c4"]},
        {"name": "galvanized_steel", "partColors": ["#8f8c82", "#7b8286", "#1c2d4a", "#fff0c4"]},
        {"name": "weathered_iron", "partColors": ["#8f8c82", "#524a44", "#1c2d4a", "#fff0c4"]},
    ],
    "parts": [
        # Concrete footing
        {"op": "box", "pos": [0, 0.25, 0], "size": [0.55, 0.50, 0.55], "mat": 0},
        # Steel pole
        {"op": "cylinder", "pos": [0, 2.35, 0], "rTop": 0.055, "rBot": 0.075, "h": 4.2, "mat": 1},
        # Battery box
        {"op": "box", "pos": [0, 2.75, -0.18], "size": [0.32, 0.42, 0.24], "mat": 1},
        # Solar panel at top
        {"op": "box", "pos": [0, 4.52, 0], "size": [0.85, 0.06, 0.65], "mat": 2},
        # Cantilever arm + warm LED luminaire head
        {"op": "box", "pos": [0, 4.22, 0.32], "size": [0.08, 0.08, 0.68], "mat": 1},
        {"op": "box", "pos": [0, 4.14, 0.58], "size": [0.34, 0.10, 0.26], "mat": 3},
    ],
})

# 12. Traditional Jaipur Sandstone Mashal / Deep-Stambh Pillar (2.4m, warm fire glow)
write_recipe({
    "id": "handmade_p5w2.light.stone_mashal_pillar.a",
    "label": "Jaipur Sandstone Mashal Fire-Bowl Pillar 2.4m",
    "tags": ["light", "heritage", "mashal", "shrine", "night", "class:prop"],
    "anchors": {"lightEmit": [0.0, 2.25, 0.0]},
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf867a", "roughness": 0.87, "metalness": 0.0},
        {"tex": "heritage/carved_lotus_band_a", "color": "#dfbfa0", "roughness": 0.84, "metalness": 0.0},
        {"color": "#362e29", "roughness": 0.60, "metalness": 0.72},
        {"color": "#ffbc47", "roughness": 0.18, "metalness": 0.0, "emissive": "#ff8c1a", "emissiveIntensity": 3.2},
    ],
    "variants": [
        {"name": "jaipur_pink", "partColors": ["#cf867a", "#dfbfa0", "#362e29", "#ffbc47"]},
        {"name": "buff_sandstone", "partColors": ["#c8a97c", "#e2cca2", "#362e29", "#ffbc47"]},
        {"name": "red_sandstone", "partColors": ["#ab5b46", "#cfa488", "#362e29", "#ffbc47"]},
    ],
    "parts": [
        # Stepped pedestal base
        {"op": "box", "pos": [0, 0.22, 0], "size": [0.72, 0.44, 0.72], "mat": 0},
        {"op": "box", "pos": [0, 0.54, 0], "size": [0.54, 0.20, 0.54], "mat": 1},
        # Carved octagonal shaft
        {"op": "cylinder", "pos": [0, 1.32, 0], "rTop": 0.16, "rBot": 0.21, "h": 1.36, "mat": 0},
        # Lotus capital
        {"op": "cylinder", "pos": [0, 2.06, 0], "rTop": 0.28, "rBot": 0.16, "h": 0.16, "mat": 1},
        # Iron brazier bowl + glowing flame core
        {"op": "cylinder", "pos": [0, 2.18, 0], "rTop": 0.30, "rBot": 0.18, "h": 0.14, "mat": 2},
        {"op": "sphere", "pos": [0, 2.30, 0], "r": 0.20, "mat": 3},
    ],
})

print(f"Generated 12 handmade_p5w2 recipes in {OUT}")
