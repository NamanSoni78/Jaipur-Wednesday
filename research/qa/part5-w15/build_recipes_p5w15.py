#!/usr/bin/env python3
"""Generate 10 high-craft volumetric Jaipur Walled City recipes in handmade_p5w15."""
import json
from pathlib import Path

OUT = Path("/tmp/jw15/public/assets/objects/catalog/handmade_p5w15")
OUT.mkdir(parents=True, exist_ok=True)

def save(rec):
    # Auto-compute exact symmetric-X/Z bbox from parts so qa_objects.py bbox check is 100% exact
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    for p in rec["parts"]:
        op = p["op"]
        px, py, pz = p["pos"]
        sz = p["size"]
        if op == "box":
            hx, hy, hz = sz[0] * 0.5, sz[1] * 0.5, sz[2] * 0.5
        elif op == "cyl":
            r = max(sz[0], sz[1])
            hx, hy, hz = r, sz[2] * 0.5, r
        elif op == "sphere":
            r = sz[0]
            hx = hy = hz = r
        else:
            hx = hy = hz = sz[0] * 0.5
        minx = min(minx, px - hx); maxx = max(maxx, px + hx)
        miny = min(miny, py - hy); maxy = max(maxy, py + hy)
        minz = min(minz, pz - hz); maxz = max(maxz, pz + hz)
    bx = round(2.0 * max(abs(minx), abs(maxx)), 3)
    by = round(maxy - min(0.0, miny), 3)
    bz = round(2.0 * max(abs(minz), abs(maxz)), 3)
    rec["bbox"] = [bx, by, bz]
    fp = OUT / f"{rec['id']}.json"
    fp.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"Wrote {fp.name}: parts={len(rec['parts'])}, bbox={rec['bbox']}")

# 1. SOLID 2-STOREY JAIPUR BAZAAR ARCADE BUILDING
def make_bazaar_shop_2f():
    parts = [
        {"op": "box", "size": [6.0, 0.45, 5.2], "pos": [0.0, 0.225, 0.0], "mat": 1},
        {"op": "box", "size": [5.8, 3.1, 3.9], "pos": [0.0, 1.95, -0.55], "mat": 0},
        {"op": "box", "size": [0.46, 3.0, 0.46], "pos": [-2.65, 1.9, 2.25], "mat": 0},
        {"op": "box", "size": [0.46, 3.0, 0.46], "pos": [-0.90, 1.9, 2.25], "mat": 0},
        {"op": "box", "size": [0.46, 3.0, 0.46], "pos": [0.90, 1.9, 2.25], "mat": 0},
        {"op": "box", "size": [0.46, 3.0, 0.46], "pos": [2.65, 1.9, 2.25], "mat": 0},
        {"op": "box", "size": [6.0, 0.55, 0.52], "pos": [0.0, 3.35, 2.25], "mat": 0},
        {"op": "box", "size": [6.04, 0.14, 5.24], "pos": [0.0, 3.62, 0.0], "mat": 2},
        {"op": "box", "size": [6.1, 0.12, 0.75], "pos": [0.0, 3.55, 2.65], "mat": 1},
        {"op": "box", "size": [5.9, 3.0, 5.0], "pos": [0.0, 5.15, 0.0], "mat": 0},
        {"op": "box", "size": [1.05, 1.55, 0.12], "pos": [-1.85, 5.15, 2.52], "mat": 2},
        {"op": "box", "size": [0.78, 1.30, 0.14], "pos": [-1.85, 5.12, 2.54], "mat": 4},
        {"op": "box", "size": [1.05, 1.55, 0.12], "pos": [0.0, 5.15, 2.52], "mat": 2},
        {"op": "box", "size": [0.78, 1.30, 0.14], "pos": [0.0, 5.12, 2.54], "mat": 4},
        {"op": "box", "size": [1.05, 1.55, 0.12], "pos": [1.85, 5.15, 2.52], "mat": 2},
        {"op": "box", "size": [0.78, 1.30, 0.14], "pos": [1.85, 5.12, 2.54], "mat": 4},
        {"op": "box", "size": [1.3, 2.1, 0.14], "pos": [-1.75, 1.5, 1.42], "mat": 3},
        {"op": "box", "size": [1.3, 2.1, 0.14], "pos": [0.0, 1.5, 1.42], "mat": 4},
        {"op": "box", "size": [1.3, 2.1, 0.14], "pos": [1.75, 1.5, 1.42], "mat": 3},
        {"op": "box", "size": [6.06, 0.22, 5.26], "pos": [0.0, 6.72, 0.0], "mat": 2},
        {"op": "box", "size": [6.0, 0.72, 0.24], "pos": [0.0, 7.15, 2.48], "mat": 0},
        {"op": "box", "size": [6.0, 0.58, 0.24], "pos": [0.0, 7.08, -2.48], "mat": 0},
        {"op": "box", "size": [0.24, 0.58, 4.72], "pos": [-2.88, 7.08, 0.0], "mat": 0},
        {"op": "box", "size": [0.24, 0.58, 4.72], "pos": [2.88, 7.08, 0.0], "mat": 0},
    ]
    save({
        "id": "handmade_p5w15.bldg.bazaar_shop_2f.a",
        "label": "Chandpole Bazaar 2-Storey Volumetric Arcade Shop",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "building", "bazaar", "jaipur", "arcade", "exterior", "class:structure"],
        "anchors": {"lightEmit": [0.0, 3.1, 2.1]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#cf8674", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a85644", "roughness": 0.86, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f4ece0", "roughness": 0.86, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#6a442d", "roughness": 0.76, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffebb8", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffcf82", "emissiveIntensity": 1.6},
        ],
        "variants": [
            {"name": "jaipur_pink_fresh", "partColors": ["#cf8674", "#a85644", "#f4ece0", "#6a442d", "#ffebb8"]},
            {"name": "jaipur_pink_aged", "partColors": ["#be7a6a", "#9c5242", "#e8dfd2", "#5c3b28", "#ffebb8"]},
            {"name": "geru_terracotta", "partColors": ["#b8634f", "#8f4536", "#efe5d8", "#543422", "#ffebb8"]},
            {"name": "ochre_sandstone", "partColors": ["#cfa074", "#a46a46", "#f2e8da", "#603f2b", "#ffebb8"]},
        ],
        "parts": parts,
    })

# 2. SOLID 3-STOREY CHANDPOLE / CHOTI CHAUPAR MERCHANT HAVELI
def make_bazaar_haveli_3f():
    parts = [
        {"op": "box", "size": [7.4, 0.5, 5.8], "pos": [0.0, 0.25, 0.0], "mat": 1},
        {"op": "box", "size": [7.2, 3.2, 4.3], "pos": [0.0, 2.05, -0.65], "mat": 0},
        {"op": "box", "size": [0.5, 3.2, 0.5], "pos": [-3.35, 2.05, 2.55], "mat": 0},
        {"op": "box", "size": [0.5, 3.2, 0.5], "pos": [-1.12, 2.05, 2.55], "mat": 0},
        {"op": "box", "size": [0.5, 3.2, 0.5], "pos": [1.12, 2.05, 2.55], "mat": 0},
        {"op": "box", "size": [0.5, 3.2, 0.5], "pos": [3.35, 2.05, 2.55], "mat": 0},
        {"op": "box", "size": [7.4, 0.55, 0.56], "pos": [0.0, 3.55, 2.55], "mat": 0},
        {"op": "box", "size": [7.5, 0.14, 0.85], "pos": [0.0, 3.72, 2.95], "mat": 1},
        {"op": "box", "size": [7.3, 6.1, 5.6], "pos": [0.0, 6.85, 0.0], "mat": 0},
        {"op": "box", "size": [7.42, 0.15, 5.72], "pos": [0.0, 3.85, 0.0], "mat": 2},
        {"op": "box", "size": [7.42, 0.15, 5.72], "pos": [0.0, 6.85, 0.0], "mat": 2},
        {"op": "box", "size": [7.46, 0.20, 5.78], "pos": [0.0, 9.95, 0.0], "mat": 2},
        {"op": "box", "size": [2.2, 0.25, 0.9], "pos": [0.0, 4.15, 3.15], "mat": 1},
        {"op": "box", "size": [2.0, 1.9, 0.72], "pos": [0.0, 5.2, 3.05], "mat": 2},
        {"op": "box", "size": [1.2, 1.2, 0.14], "pos": [0.0, 5.25, 3.40], "mat": 4},
        {"op": "box", "size": [2.3, 0.16, 0.95], "pos": [0.0, 6.22, 3.15], "mat": 1},
        {"op": "box", "size": [1.0, 1.5, 0.14], "pos": [-2.35, 5.3, 2.82], "mat": 4},
        {"op": "box", "size": [1.0, 1.5, 0.14], "pos": [2.35, 5.3, 2.82], "mat": 4},
        {"op": "box", "size": [1.0, 1.45, 0.14], "pos": [-2.35, 8.35, 2.82], "mat": 4},
        {"op": "box", "size": [1.0, 1.45, 0.14], "pos": [0.0, 8.35, 2.82], "mat": 4},
        {"op": "box", "size": [1.0, 1.45, 0.14], "pos": [2.35, 8.35, 2.82], "mat": 4},
        {"op": "box", "size": [1.5, 2.2, 0.14], "pos": [-2.2, 1.6, 1.52], "mat": 4},
        {"op": "box", "size": [1.5, 2.2, 0.14], "pos": [0.0, 1.6, 1.52], "mat": 3},
        {"op": "box", "size": [1.5, 2.2, 0.14], "pos": [2.2, 1.6, 1.52], "mat": 4},
        {"op": "box", "size": [7.36, 0.78, 0.24], "pos": [0.0, 10.42, 2.74], "mat": 0},
        {"op": "box", "size": [7.36, 0.65, 0.24], "pos": [0.0, 10.35, -2.74], "mat": 0},
        {"op": "box", "size": [0.24, 0.65, 5.24], "pos": [-3.56, 10.35, 0.0], "mat": 0},
        {"op": "box", "size": [0.24, 0.65, 5.24], "pos": [3.56, 10.35, 0.0], "mat": 0},
    ]
    save({
        "id": "handmade_p5w15.bldg.bazaar_haveli_3f.a",
        "label": "Choti Chaupar 3-Storey Volumetric Merchant Haveli",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "building", "haveli", "bazaar", "jaipur", "exterior", "class:structure"],
        "anchors": {"lightEmit": [0.0, 3.2, 2.4]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#cc816f", "roughness": 0.87, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a45141", "roughness": 0.85, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f5ede1", "roughness": 0.85, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#643e29", "roughness": 0.75, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffe9b2", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffcc7a", "emissiveIntensity": 1.65},
        ],
        "variants": [
            {"name": "chaupar_pink", "partColors": ["#cc816f", "#a45141", "#f5ede1", "#643e29", "#ffe9b2"]},
            {"name": "heritage_terracotta", "partColors": ["#b96754", "#924637", "#ede2d4", "#593623", "#ffe9b2"]},
            {"name": "haveli_buff", "partColors": ["#d1a980", "#a66c49", "#f4eadc", "#623d28", "#ffe9b2"]},
            {"name": "monsoon_pink", "partColors": ["#b57263", "#8a483b", "#e3d9cb", "#523221", "#ffe9b2"]},
        ],
        "parts": parts,
    })

# 3. SOLID 2-STOREY MOHALLA HOUSE WITH STEPPED FOUNDATION
def make_mohalla_house_2f():
    parts = [
        {"op": "box", "size": [5.1, 0.7, 4.7], "pos": [0.0, 0.35, 0.0], "mat": 1},
        {"op": "box", "size": [4.9, 5.2, 4.5], "pos": [0.0, 3.25, 0.0], "mat": 0},
        {"op": "box", "size": [5.02, 0.14, 4.62], "pos": [0.0, 3.35, 0.0], "mat": 2},
        {"op": "box", "size": [5.06, 0.18, 4.66], "pos": [0.0, 5.92, 0.0], "mat": 2},
        {"op": "box", "size": [1.2, 2.1, 0.16], "pos": [-1.0, 1.75, 2.26], "mat": 3},
        {"op": "box", "size": [0.95, 1.25, 0.14], "pos": [1.15, 2.0, 2.26], "mat": 4},
        {"op": "box", "size": [0.95, 1.35, 0.14], "pos": [-1.15, 4.65, 2.26], "mat": 4},
        {"op": "box", "size": [0.95, 1.35, 0.14], "pos": [1.15, 4.65, 2.26], "mat": 4},
        {"op": "box", "size": [4.94, 0.62, 0.22], "pos": [0.0, 6.3, 2.15], "mat": 0},
        {"op": "box", "size": [4.94, 0.62, 0.22], "pos": [0.0, 6.3, -2.15], "mat": 0},
        {"op": "box", "size": [0.22, 0.62, 4.1], "pos": [-2.36, 6.3, 0.0], "mat": 0},
        {"op": "box", "size": [0.22, 0.62, 4.1], "pos": [2.36, 6.3, 0.0], "mat": 0},
    ]
    save({
        "id": "handmade_p5w15.bldg.mohalla_house_2f.a",
        "label": "Purani Basti 2-Storey Volumetric Mohalla House",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "building", "mohalla", "residential", "jaipur", "exterior", "class:structure"],
        "materials": [
            {"tex": "walls_gates/brick_painted_worn_a", "color": "#c98574", "roughness": 0.9, "metalness": 0.0},
            {"tex": "heritage/fort_rubble_a", "color": "#9a7d66", "roughness": 0.92, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f0e7da", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#5f3d28", "roughness": 0.78, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffe8b4", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffc875", "emissiveIntensity": 1.4},
        ],
        "variants": [
            {"name": "pink_plaster", "partColors": ["#c98574", "#9a7d66", "#f0e7da", "#5f3d28", "#ffe8b4"]},
            {"name": "chuna_lime", "partColors": ["#e5dccb", "#967b65", "#f6efe4", "#5c3b26", "#ffe8b4"]},
            {"name": "sandstone_buff", "partColors": ["#cfa67c", "#95765c", "#f0e6d8", "#5e3d28", "#ffe8b4"]},
            {"name": "geru_aged", "partColors": ["#b56756", "#8c705b", "#e8dfd2", "#523322", "#ffe8b4"]},
        ],
        "parts": parts,
    })

# 4. HERO CHANDPOL GATE FORTIFIED ARCH & CHHATRI PAVILION
def make_chandpol_pavilion():
    parts = [
        {"op": "box", "size": [2.5, 6.2, 5.0], "pos": [-3.35, 3.1, 0.0], "mat": 0},
        {"op": "box", "size": [2.5, 6.2, 5.0], "pos": [3.35, 3.1, 0.0], "mat": 0},
        {"op": "box", "size": [2.7, 0.65, 5.2], "pos": [-3.35, 0.325, 0.0], "mat": 1},
        {"op": "box", "size": [2.7, 0.65, 5.2], "pos": [3.35, 0.325, 0.0], "mat": 1},
        {"op": "box", "size": [9.2, 2.1, 4.8], "pos": [0.0, 6.85, 0.0], "mat": 0},
        {"op": "box", "size": [9.35, 0.18, 5.0], "pos": [0.0, 7.95, 0.0], "mat": 2},
        {"op": "box", "size": [9.4, 0.14, 0.6], "pos": [0.0, 5.85, 2.65], "mat": 1},
        {"op": "box", "size": [9.4, 0.14, 0.6], "pos": [0.0, 5.85, -2.65], "mat": 1},
        {"op": "box", "size": [9.2, 0.72, 0.28], "pos": [0.0, 8.38, 2.3], "mat": 0},
        {"op": "box", "size": [9.2, 0.72, 0.28], "pos": [0.0, 8.38, -2.3], "mat": 0},
        {"op": "cyl", "size": [0.14, 0.14, 1.3], "pos": [-0.85, 8.65, 0.0], "mat": 2, "seg": 8},
        {"op": "cyl", "size": [0.14, 0.14, 1.3], "pos": [0.85, 8.65, 0.0], "mat": 2, "seg": 8},
        {"op": "cyl", "size": [0.14, 0.14, 1.3], "pos": [0.0, 8.65, 0.85], "mat": 2, "seg": 8},
        {"op": "cyl", "size": [0.14, 0.14, 1.3], "pos": [0.0, 8.65, -0.85], "mat": 2, "seg": 8},
        {"op": "sphere", "size": [1.15], "pos": [0.0, 9.65, 0.0], "mat": 3, "seg": 12},
        {"op": "cyl", "size": [0.08, 0.18, 0.65], "pos": [0.0, 10.95, 0.0], "mat": 4, "seg": 8},
        {"op": "box", "size": [0.35, 0.55, 0.35], "pos": [-2.0, 4.4, 2.2], "mat": 5},
        {"op": "box", "size": [0.35, 0.55, 0.35], "pos": [2.0, 4.4, 2.2], "mat": 5},
    ]
    save({
        "id": "handmade_p5w15.landmark.chandpol_pavilion.a",
        "label": "Chandpol Gate Monumental Fortified Arch Pavilion",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "landmark", "gate", "chandpol", "heritage", "exterior", "class:hero"],
        "anchors": {"lightEmit": [0.0, 5.2, 0.0]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#c97b68", "roughness": 0.86, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a24f3e", "roughness": 0.86, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f5ede1", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/dome_plaster_fluted_a", "color": "#f2ece2", "roughness": 0.72, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#d4a43a", "roughness": 0.3, "metalness": 0.88},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffefc2", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffd486", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "chandpol_1727_pink", "partColors": ["#c97b68", "#a24f3e", "#f5ede1", "#f2ece2", "#d4a43a", "#ffefc2"]},
            {"name": "chandpol_weathered", "partColors": ["#b86e5c", "#924637", "#e8dfd2", "#e8e2d6", "#c49632", "#ffefc2"]},
        ],
        "parts": parts,
    })

# 5. GROUNDED KOTA-STONE / RED SANDSTONE PLAZA PAVING SLAB
def make_kota_plaza():
    save({
        "id": "handmade_p5w15.ground.kota_plaza.a",
        "label": "Jaipur Kota-Stone & Red Sandstone Plaza Paver",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "ground", "plaza", "paver", "kota", "exterior", "class:ground"],
        "materials": [
            {"tex": "heritage/tile_court_a", "color": "#d2c4b0", "roughness": 0.86, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#b26352", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "kota_sandstone_plaza", "partColors": ["#d2c4b0", "#b26352"]},
            {"name": "red_sandstone_chowk", "partColors": ["#c68974", "#9e5141"]},
            {"name": "marble_charbagh", "partColors": ["#dfd9ce", "#b8745e"]},
        ],
        "parts": [
            {"op": "box", "size": [10.0, 0.10, 10.0], "pos": [0.0, 0.05, 0.0], "mat": 0},
            {"op": "box", "size": [10.0, 0.12, 0.45], "pos": [0.0, 0.06, 4.775], "mat": 1},
            {"op": "box", "size": [10.0, 0.12, 0.45], "pos": [0.0, 0.06, -4.775], "mat": 1},
        ],
    })

# 6. KERBED RED-SANDSTONE BAZAAR FOOTPATH APRON
def make_bazaar_footpath():
    save({
        "id": "handmade_p5w15.ground.bazaar_footpath.a",
        "label": "Kerbed Jaipur Bazaar Sandstone Footpath Apron",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "ground", "footpath", "kerb", "bazaar", "exterior", "class:ground"],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#ccb698", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a85444", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "sandstone_kerb_buff", "partColors": ["#ccb698", "#a85444"]},
            {"name": "kota_grey_kerb", "partColors": ["#bab8b2", "#9e4f40"]},
        ],
        "parts": [
            {"op": "box", "size": [8.0, 0.14, 2.1], "pos": [0.0, 0.07, -0.15], "mat": 0},
            {"op": "box", "size": [8.0, 0.16, 0.30], "pos": [0.0, 0.08, 1.05], "mat": 1},
        ],
    })

# 7. JAIPUR HERITAGE BAZAAR LAMP POST WITH WARM NIGHT POOL
def make_bazaar_lantern():
    save({
        "id": "handmade_p5w15.light.bazaar_lantern_arch.a",
        "label": "Chandpole Heritage Pink & Brass Bazaar Lamp Post",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "light", "lamp", "bazaar", "heritage", "exterior", "class:light"],
        "anchors": {"lightEmit": [0.0, 4.35, 0.0]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#c97a68", "roughness": 0.78, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#d4a43a", "roughness": 0.32, "metalness": 0.85},
            {"tex": "lights/led_matrix_warm_a", "color": "#fff2d0", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffd480", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "jaipur_pink_sodium", "partColors": ["#c97a68", "#d4a43a", "#fff2d0"]},
            {"name": "chaupar_brass_warm", "partColors": ["#b56756", "#e0b246", "#fff2d0"]},
        ],
        "parts": [
            {"op": "box", "size": [0.58, 0.52, 0.58], "pos": [0.0, 0.26, 0.0], "mat": 0},
            {"op": "cyl", "size": [0.10, 0.14, 3.45], "pos": [0.0, 2.24, 0.0], "mat": 0, "seg": 8},
            {"op": "box", "size": [0.46, 0.10, 0.46], "pos": [0.0, 3.98, 0.0], "mat": 1},
            {"op": "box", "size": [0.36, 0.52, 0.36], "pos": [0.0, 4.29, 0.0], "mat": 2},
            {"op": "cyl", "size": [0.04, 0.28, 0.36], "pos": [0.0, 4.72, 0.0], "mat": 0, "seg": 8},
        ],
    })

# 8. JAIPUR WALLED CITY HERITAGE SHOP FASCIA SIGN BOARD
def make_chandpole_board():
    save({
        "id": "handmade_p5w15.sign.chandpole_board.a",
        "label": "Chandpole Bazaar Heritage Pink-and-White Shop Fascia Board",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "signage", "bazaar", "jaipur", "exterior", "class:detail"],
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#c87462", "roughness": 0.65, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#faf4ea", "roughness": 0.6, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#fff0c8", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffd88a", "emissiveIntensity": 1.8},
        ],
        "variants": [
            {"name": "chandpole_marble_mart", "partColors": ["#c87462", "#faf4ea", "#fff0c8"]},
            {"name": "chaupar_sweets_glow", "partColors": ["#b95f4e", "#faf4ea", "#fff0c8"]},
            {"name": "gangauri_textiles", "partColors": ["#c66d5a", "#f5ede0", "#fff0c8"]},
        ],
        "parts": [
            {"op": "box", "size": [3.2, 0.92, 0.14], "pos": [0.0, 0.46, 0.0], "mat": 0},
            {"op": "box", "size": [3.04, 0.76, 0.16], "pos": [0.0, 0.46, 0.01], "mat": 1},
            {"op": "box", "size": [2.90, 0.62, 0.17], "pos": [0.0, 0.46, 0.015], "mat": 0},
            {"op": "box", "size": [3.10, 0.08, 0.18], "pos": [0.0, 0.90, 0.04], "mat": 2},
        ],
    })

# 9. STEPPED JAIPUR STONE RETAINING WALL FOR NAHARGARH / KACHHI BASTI SLOPES
def make_retaining_wall():
    save({
        "id": "handmade_p5w15.ground.retaining_wall.a",
        "label": "Nahargarh Foothill Rubble-Stone Retaining Wall",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "ground", "wall", "retaining", "slope", "exterior", "class:structure"],
        "materials": [
            {"tex": "heritage/fort_rubble_a", "color": "#9b7e64", "roughness": 0.92, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a85644", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "nahargarh_rubble", "partColors": ["#9b7e64", "#a85644"]},
            {"name": "weathered_quartzite", "partColors": ["#8d7660", "#995140"]},
        ],
        "parts": [
            {"op": "box", "size": [8.0, 1.35, 0.90], "pos": [0.0, 0.675, 0.0], "mat": 0},
            {"op": "box", "size": [8.1, 0.18, 0.98], "pos": [0.0, 1.44, 0.0], "mat": 1},
            {"op": "box", "size": [0.65, 1.55, 1.05], "pos": [-3.7, 0.775, 0.0], "mat": 0},
            {"op": "box", "size": [0.65, 1.55, 1.05], "pos": [3.7, 0.775, 0.0], "mat": 0},
        ],
    })

# 10. CHOTI CHAUPAR ROYAL KUND / FOUNTAIN CENTERPIECE
def make_choti_chaupar_fountain():
    save({
        "id": "handmade_p5w15.landmark.choti_chaupar_fountain.a",
        "label": "Choti Chaupar Royal Sandstone & Marble Kund Fountain",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "landmark", "fountain", "chaupar", "heritage", "exterior", "class:hero"],
        "anchors": {"lightEmit": [0.0, 2.2, 0.0]},
        "materials": [
            {"tex": "heritage/sandstone_red_a", "color": "#ab5442", "roughness": 0.84, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f4ede2", "roughness": 0.80, "metalness": 0.0},
            {"tex": "heritage/tile_court_a", "color": "#3d8f96", "roughness": 0.18, "metalness": 0.1, "emissive": "#1e5c64", "emissiveIntensity": 0.75},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffefc0", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffd480", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "chaupar_royal_kund", "partColors": ["#ab5442", "#f4ede2", "#3d8f96", "#ffefc0"]},
        ],
        "parts": [
            {"op": "box", "size": [7.6, 0.45, 7.6], "pos": [0.0, 0.225, 0.0], "mat": 0},
            {"op": "box", "size": [6.8, 0.52, 6.8], "pos": [0.0, 0.71, 0.0], "mat": 1},
            {"op": "box", "size": [5.8, 0.16, 5.8], "pos": [0.0, 0.95, 0.0], "mat": 2},
            {"op": "cyl", "size": [1.05, 1.35, 1.1], "pos": [0.0, 1.5, 0.0], "mat": 0, "seg": 8},
            {"op": "cyl", "size": [0.55, 0.85, 0.85], "pos": [0.0, 2.45, 0.0], "mat": 1, "seg": 8},
            {"op": "sphere", "size": [0.42], "pos": [0.0, 3.1, 0.0], "mat": 3, "seg": 10},
            {"op": "box", "size": [0.36, 0.9, 0.36], "pos": [-3.2, 1.4, -3.2], "mat": 0},
            {"op": "box", "size": [0.36, 0.9, 0.36], "pos": [3.2, 1.4, -3.2], "mat": 0},
            {"op": "box", "size": [0.36, 0.9, 0.36], "pos": [-3.2, 1.4, 3.2], "mat": 0},
            {"op": "box", "size": [0.36, 0.9, 0.36], "pos": [3.2, 1.4, 3.2], "mat": 0},
            {"op": "box", "size": [0.28, 0.34, 0.28], "pos": [-3.2, 2.02, -3.2], "mat": 3},
            {"op": "box", "size": [0.28, 0.34, 0.28], "pos": [3.2, 2.02, -3.2], "mat": 3},
            {"op": "box", "size": [0.28, 0.34, 0.28], "pos": [-3.2, 2.02, 3.2], "mat": 3},
            {"op": "box", "size": [0.28, 0.34, 0.28], "pos": [3.2, 2.02, 3.2], "mat": 3},
        ],
    })


# 11. COMPACT 1-STOREY POL HOUSE / GALI SHOP (3.8 x 4.1 x 3.6 m)
def make_pol_kiosk_1f():
    parts = [
        {"op": "box", "size": [3.8, 0.55, 3.6], "pos": [0.0, 0.275, 0.0], "mat": 1},
        {"op": "box", "size": [3.65, 2.95, 3.45], "pos": [0.0, 1.95, 0.0], "mat": 0},
        {"op": "box", "size": [3.76, 0.16, 3.56], "pos": [0.0, 3.48, 0.0], "mat": 2},
        {"op": "box", "size": [3.8, 0.12, 0.55], "pos": [0.0, 3.32, 1.92], "mat": 1},
        {"op": "box", "size": [1.45, 2.05, 0.14], "pos": [-0.55, 1.55, 1.74], "mat": 4},
        {"op": "box", "size": [0.95, 1.35, 0.14], "pos": [0.95, 1.9, 1.74], "mat": 3},
        {"op": "box", "size": [3.68, 0.52, 0.20], "pos": [0.0, 3.82, 1.64], "mat": 0},
        {"op": "box", "size": [3.68, 0.52, 0.20], "pos": [0.0, 3.82, -1.64], "mat": 0},
        {"op": "box", "size": [0.20, 0.52, 3.08], "pos": [-1.74, 3.82, 0.0], "mat": 0},
        {"op": "box", "size": [0.20, 0.52, 3.08], "pos": [1.74, 3.82, 0.0], "mat": 0},
    ]
    save({
        "id": "handmade_p5w15.bldg.pol_kiosk_1f.a",
        "label": "Walled City Compact 1-Storey Volumetric Pol Shop",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "building", "pol", "shop", "jaipur", "exterior", "class:structure"],
        "anchors": {"lightEmit": [0.0, 2.9, 1.85]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#c97e6d", "roughness": 0.89, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a25140", "roughness": 0.87, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f2e9dc", "roughness": 0.86, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#613d28", "roughness": 0.78, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffe9b5", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffcc7a", "emissiveIntensity": 1.55},
        ],
        "variants": [
            {"name": "gali_pink", "partColors": ["#c97e6d", "#a25140", "#f2e9dc", "#613d28", "#ffe9b5"]},
            {"name": "chuna_cream", "partColors": ["#e3d9c8", "#9d5a46", "#f5ede0", "#5b3925", "#ffe9b5"]},
            {"name": "sandstone_ochre", "partColors": ["#cfa173", "#9b603f", "#f0e6d8", "#5f3b26", "#ffe9b5"]},
            {"name": "geru_rust", "partColors": ["#b46250", "#8a4233", "#ebe1d3", "#523220", "#ffe9b5"]},
        ],
        "parts": parts,
    })

# 12. 3-STOREY JAIPUR CORNER HAVELI WITH DUAL-FACE WINDOWS & JHAROKHA (5.6 x 9.6 x 5.4 m)
def make_corner_haveli_3f():
    parts = [
        {"op": "box", "size": [5.6, 0.55, 5.4], "pos": [0.0, 0.275, 0.0], "mat": 1},
        {"op": "box", "size": [5.4, 8.2, 5.2], "pos": [0.0, 4.6, 0.0], "mat": 0},
        {"op": "box", "size": [5.52, 0.14, 5.32], "pos": [0.0, 3.4, 0.0], "mat": 2},
        {"op": "box", "size": [5.52, 0.14, 5.32], "pos": [0.0, 6.1, 0.0], "mat": 2},
        {"op": "box", "size": [5.56, 0.18, 5.36], "pos": [0.0, 8.75, 0.0], "mat": 2},
        # Front projecting jharokha + 1F/3F lit windows
        {"op": "box", "size": [1.85, 1.85, 0.65], "pos": [0.0, 4.75, 2.85], "mat": 2},
        {"op": "box", "size": [1.05, 1.15, 0.14], "pos": [0.0, 4.78, 3.16], "mat": 4},
        {"op": "box", "size": [1.4, 2.1, 0.14], "pos": [-1.2, 1.6, 2.62], "mat": 4},
        {"op": "box", "size": [1.4, 2.1, 0.14], "pos": [1.2, 1.6, 2.62], "mat": 3},
        {"op": "box", "size": [0.95, 1.35, 0.14], "pos": [-1.45, 7.4, 2.62], "mat": 4},
        {"op": "box", "size": [0.95, 1.35, 0.14], "pos": [1.45, 7.4, 2.62], "mat": 4},
        # Side face windows so corner views read richly from 360 degrees
        {"op": "box", "size": [0.14, 1.35, 0.95], "pos": [2.72, 4.75, -1.1], "mat": 4},
        {"op": "box", "size": [0.14, 1.35, 0.95], "pos": [2.72, 4.75, 1.1], "mat": 4},
        {"op": "box", "size": [0.14, 1.35, 0.95], "pos": [2.72, 7.4, 0.0], "mat": 4},
        # 4-sided parapet
        {"op": "box", "size": [5.46, 0.72, 0.22], "pos": [0.0, 9.2, 2.52], "mat": 0},
        {"op": "box", "size": [5.46, 0.62, 0.22], "pos": [0.0, 9.15, -2.52], "mat": 0},
        {"op": "box", "size": [0.22, 0.62, 4.82], "pos": [-2.62, 9.15, 0.0], "mat": 0},
        {"op": "box", "size": [0.22, 0.62, 4.82], "pos": [2.62, 9.15, 0.0], "mat": 0},
    ]
    save({
        "id": "handmade_p5w15.bldg.corner_haveli_3f.a",
        "label": "Walled City 3-Storey Volumetric Corner Haveli",
        "category": "handmade_p5w15",
        "tags": ["handmade_p5w15", "building", "haveli", "corner", "jaipur", "exterior", "class:structure"],
        "anchors": {"lightEmit": [0.0, 3.0, 2.6]},
        "materials": [
            {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#cc8270", "roughness": 0.87, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a65342", "roughness": 0.86, "metalness": 0.0},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f4ece0", "roughness": 0.85, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#643f2a", "roughness": 0.76, "metalness": 0.0},
            {"tex": "lights/led_matrix_warm_a", "color": "#ffebb8", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffcf80", "emissiveIntensity": 1.65},
        ],
        "variants": [
            {"name": "haveli_pink", "partColors": ["#cc8270", "#a65342", "#f4ece0", "#643f2a", "#ffebb8"]},
            {"name": "haveli_ochre", "partColors": ["#d1a578", "#a46845", "#f3e9db", "#623d28", "#ffebb8"]},
            {"name": "haveli_terracotta", "partColors": ["#b86653", "#904637", "#ede2d4", "#583523", "#ffebb8"]},
            {"name": "haveli_chuna", "partColors": ["#e4dac9", "#9e5c48", "#f6efe3", "#5b3926", "#ffebb8"]},
        ],
        "parts": parts,
    })

if __name__ == "__main__":
    make_bazaar_shop_2f()
    make_bazaar_haveli_3f()
    make_mohalla_house_2f()
    make_chandpol_pavilion()
    make_kota_plaza()
    make_bazaar_footpath()
    make_bazaar_lantern()
    make_chandpole_board()
    make_retaining_wall()
    make_choti_chaupar_fountain()
    make_pol_kiosk_1f()
    make_corner_haveli_3f()
