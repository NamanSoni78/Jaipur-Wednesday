#!/usr/bin/env python3
"""Author 12 high-craft handmade_p5w10 architectural recipes for z14 (Nahargarh Fort & Jhotwara East)."""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w10")
os.makedirs(CAT_DIR, exist_ok=True)


def box(x, y, z, w, h, d, mat, rot=None):
    p = {"op": "box", "size": [round(w, 3), round(h, 3), round(d, 3)], "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}
    if rot:
        p["rot"] = rot
    return p


def cyl(x, y, z, r_top, r_bot, h, seg, mat):
    return {"op": "cyl", "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)], "seg": seg, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def sphere(x, y, z, r, seg, mat):
    return {"op": "sphere", "size": [round(r, 3)], "seg": seg, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def write_recipe(rec):
    path = os.path.join(CAT_DIR, f"{rec['id']}.json")
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    print(f"Wrote {rec['id']} ({len(rec['parts'])} parts, {len(rec.get('variants', []))} variants)")


def make_pink_bazaar():
    # 8.0 x 6.4 x 8.0m Jaipur Pink City ground-floor bazaar + upper floor + parapet
    W, H, D = 8.0, 6.4, 8.0
    mats = [
        {"color": "#c97a63", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_pink_a"},      # 0 main pink facade
        {"color": "#d8c4a8", "roughness": 0.82, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},      # 1 sandstone trim/chhajja/plinth
        {"color": "#2b211c", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark recessed shop/window shadow
        {"color": "#ffbe6b", "roughness": 0.35, "metalness": 0.0, "emissive": "#ff9e3d", "emissiveIntensity": 1.8},  # 3 warm shopfront/window glow
        {"color": "#8b8378", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 roof slab & dark plinth base
        {"color": "#e8dfd2", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/lime_plaster_aged_a"},   # 5 white Jaipur trim band
    ]
    parts = [
        # Base plinth & main structural core
        box(0, 0.22, 0, 7.9, 0.44, 7.9, 4),
        box(0, 3.05, 0, 7.6, 5.25, 7.6, 0),
        # Ground floor recessed arcade panels (front +Z and back -Z)
        box(-2.1, 1.55, 3.82, 1.9, 2.2, 0.14, 2),
        box(0.0, 1.55, 3.82, 1.9, 2.2, 0.14, 2),
        box(2.1, 1.55, 3.82, 1.9, 2.2, 0.14, 2),
        # Warm glowing shopfront interiors (front +Z)
        box(-2.1, 1.55, 3.88, 1.4, 1.45, 0.06, 3),
        box(0.0, 1.55, 3.88, 1.4, 1.45, 0.06, 3),
        box(2.1, 1.55, 3.88, 1.4, 1.45, 0.06, 3),
        # Ground floor white arcade pilasters
        box(-3.2, 1.65, 3.86, 0.36, 2.45, 0.2, 5),
        box(-1.05, 1.65, 3.86, 0.3, 2.45, 0.2, 5),
        box(1.05, 1.65, 3.86, 0.3, 2.45, 0.2, 5),
        box(3.2, 1.65, 3.86, 0.36, 2.45, 0.2, 5),
        # Projecting sandstone chhajja eave between floors (all 4 sides)
        box(0, 3.05, 0, 7.98, 0.22, 7.98, 1),
        # Upper floor trim band
        box(0, 3.25, 0, 7.72, 0.18, 7.72, 5),
        # Upper floor recessed windows (front +Z, back -Z, sides +/-X)
        box(-2.1, 4.45, 3.84, 1.15, 1.45, 0.12, 2),
        box(0.0, 4.45, 3.84, 1.15, 1.45, 0.12, 2),
        box(2.1, 4.45, 3.84, 1.15, 1.45, 0.12, 2),
        box(-2.1, 4.45, 3.89, 0.85, 1.1, 0.05, 3),
        box(2.1, 4.45, 3.89, 0.85, 1.1, 0.05, 3),
        # Back windows (-Z)
        box(-1.9, 4.45, -3.84, 1.1, 1.35, 0.12, 2),
        box(1.9, 4.45, -3.84, 1.1, 1.35, 0.12, 2),
        box(-1.9, 4.45, -3.89, 0.8, 1.0, 0.05, 3),
        # Side windows (+/-X)
        box(3.84, 4.45, -1.6, 0.12, 1.3, 1.1, 2),
        box(3.84, 4.45, 1.6, 0.12, 1.3, 1.1, 2),
        box(-3.84, 4.45, -1.6, 0.12, 1.3, 1.1, 2),
        box(-3.84, 4.45, 1.6, 0.12, 1.3, 1.1, 2),
        box(3.89, 4.45, 1.6, 0.05, 0.95, 0.8, 3),
        box(-3.89, 4.45, -1.6, 0.05, 0.95, 0.8, 3),
        # Roof cornice + slab + 4-sided parapet
        box(0, 5.72, 0, 7.96, 0.22, 7.96, 1),
        box(0, 5.88, 0, 7.5, 0.14, 7.5, 4),
        box(0, 6.12, 3.76, 7.8, 0.52, 0.26, 0),
        box(0, 6.12, -3.76, 7.8, 0.52, 0.26, 0),
        box(3.76, 6.12, 0, 0.26, 0.52, 7.3, 0),
        box(-3.76, 6.12, 0, 0.26, 0.52, 7.3, 0),
        box(0, 6.36, 3.76, 7.88, 0.08, 0.32, 5),
        box(0, 6.36, -3.76, 7.88, 0.08, 0.32, 5),
    ]
    lod1 = [box(0, 0.22, 0, 7.9, 0.44, 7.9, 4), box(0, 3.1, 0, 7.6, 5.4, 7.6, 0), box(0, 3.05, 0, 7.98, 0.22, 7.98, 1), box(0, 6.08, 0, 7.8, 0.62, 7.8, 0)]
    lod2 = [box(0, 3.15, 0, 7.8, 6.3, 7.8, 0)]
    variants = [
        {"name": "jaipur_pink", "partColors": ["#c97a63", "#d8c4a8", "#2b211c", "#ffbe6b", "#8b8378", "#e8dfd2"]},
        {"name": "geru_terracotta", "partColors": ["#b5634b", "#d4be9e", "#2b211c", "#ffba63", "#857d72", "#eee4d4"]},
        {"name": "ochre_bazaar", "partColors": ["#cfa269", "#dfd0b4", "#2b211c", "#ffc473", "#888076", "#f0e8da"]},
        {"name": "chuna_rose", "partColors": ["#d69a88", "#d8c8b0", "#2b211c", "#ffbe6b", "#8c847a", "#f2ebe0"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.pink_bazaar.a",
        "label": "Jaipur Pink City Bazaar Building with Lit Shopfronts",
        "category": "handmade_p5w10",
        "tags": ["building", "bazaar", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_ochre_haveli():
    W, H, D = 8.0, 6.4, 8.0
    mats = [
        {"color": "#d4a86e", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},      # 0 ochre haveli walls
        {"color": "#b88a56", "roughness": 0.88, "metalness": 0.02, "tex": "windows/sandstone_jaipur_a"},     # 1 sandstone pilasters/cornices
        {"color": "#2c221b", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark recessed windows
        {"color": "#ffc675", "roughness": 0.35, "metalness": 0.0, "emissive": "#ffa33d", "emissiveIntensity": 1.6},  # 3 warm window glow
        {"color": "#7f7970", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 plinth & roof
        {"color": "#61422c", "roughness": 0.82, "metalness": 0.04, "tex": "windows/teak_weathered_a"},       # 5 carved teak door/shutters
    ]
    parts = [
        box(0, 0.25, 0, 7.9, 0.5, 7.9, 4),
        box(0, 3.1, 0, 7.55, 5.3, 7.55, 0),
        # Corner pilasters
        box(-3.68, 3.1, 3.68, 0.42, 5.3, 0.42, 1),
        box(3.68, 3.1, 3.68, 0.42, 5.3, 0.42, 1),
        box(-3.68, 3.1, -3.68, 0.42, 5.3, 0.42, 1),
        box(3.68, 3.1, -3.68, 0.42, 5.3, 0.42, 1),
        # Mid stringcourse & balcony ledge
        box(0, 3.15, 0, 7.92, 0.22, 7.92, 1),
        box(0, 3.55, 3.85, 3.4, 0.65, 0.24, 1),
        # Central haveli teak door
        box(0, 1.55, 3.82, 1.45, 2.1, 0.14, 5),
        # Ground & upper windows with warm glow
        box(-2.2, 1.75, 3.82, 1.0, 1.3, 0.12, 2),
        box(2.2, 1.75, 3.82, 1.0, 1.3, 0.12, 2),
        box(-2.2, 1.75, 3.87, 0.72, 0.98, 0.05, 3),
        box(-2.2, 4.5, 3.82, 1.1, 1.4, 0.12, 2),
        box(0.0, 4.5, 3.82, 1.2, 1.45, 0.12, 2),
        box(2.2, 4.5, 3.82, 1.1, 1.4, 0.12, 2),
        box(0.0, 4.5, 3.87, 0.9, 1.1, 0.05, 3),
        box(2.2, 4.5, 3.87, 0.78, 1.05, 0.05, 3),
        # Side & rear windows
        box(3.82, 4.5, 0, 0.12, 1.35, 1.3, 2),
        box(-3.82, 4.5, 0, 0.12, 1.35, 1.3, 2),
        box(0, 4.5, -3.82, 1.3, 1.35, 0.12, 2),
        box(3.87, 4.5, 0, 0.05, 0.95, 0.95, 3),
        # Cornice + roof + parapet
        box(0, 5.78, 0, 7.96, 0.22, 7.96, 1),
        box(0, 5.92, 0, 7.4, 0.12, 7.4, 4),
        box(0, 6.14, 3.74, 7.76, 0.5, 0.26, 0),
        box(0, 6.14, -3.74, 7.76, 0.5, 0.26, 0),
        box(3.74, 6.14, 0, 0.26, 0.5, 7.26, 0),
        box(-3.74, 6.14, 0, 0.26, 0.5, 7.26, 0),
    ]
    lod1 = [box(0, 0.25, 0, 7.9, 0.5, 7.9, 4), box(0, 3.1, 0, 7.6, 5.3, 7.6, 0), box(0, 3.15, 0, 7.92, 0.22, 7.92, 1), box(0, 6.1, 0, 7.8, 0.58, 7.8, 0)]
    lod2 = [box(0, 3.15, 0, 7.8, 6.3, 7.8, 0)]
    variants = [
        {"name": "ochre_haveli", "partColors": ["#d4a86e", "#b88a56", "#2c221b", "#ffc675", "#7f7970", "#61422c"]},
        {"name": "sandstone_buff", "partColors": ["#c9b08b", "#a88d67", "#2c221b", "#ffc675", "#7d776e", "#5b3e29"]},
        {"name": "sun_faded_pink", "partColors": ["#cc8e7a", "#b47360", "#2c221b", "#ffbe6b", "#827a72", "#593b27"]},
        {"name": "chuna_cream", "partColors": ["#dfd2bc", "#c2b196", "#2c221b", "#ffc878", "#847e75", "#5f412b"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.ochre_haveli.a",
        "label": "Jaipur Ochre & Sandstone Haveli Building",
        "category": "handmade_p5w10",
        "tags": ["building", "haveli", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_chuna_mohalla():
    W, H, D = 8.0, 6.0, 8.0
    mats = [
        {"color": "#e0d6c5", "roughness": 0.85, "metalness": 0.02, "tex": "theme/concrete_plastered_smooth"},  # 0 stucco walls
        {"color": "#b8ada0", "roughness": 0.88, "metalness": 0.02, "tex": "theme/concrete_precast_weathered"}, # 1 sunshades/trim
        {"color": "#2a2d33", "roughness": 0.85, "metalness": 0.06},                                             # 2 recessed window frames
        {"color": "#ffd28a", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffad4d", "emissiveIntensity": 1.6},  # 3 warm home interior light
        {"color": "#7b7772", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},     # 4 plinth & roof
        {"color": "#4f687a", "roughness": 0.72, "metalness": 0.25},                                             # 5 metal door/gate
    ]
    parts = [
        box(0, 0.22, 0, 7.9, 0.44, 7.9, 4),
        box(0, 2.9, 0, 7.55, 4.95, 7.55, 0),
        # Ground door + windows
        box(-2.0, 1.45, 3.82, 1.3, 2.0, 0.14, 5),
        box(0.6, 1.65, 3.82, 1.4, 1.25, 0.12, 2),
        box(2.5, 1.65, 3.82, 1.2, 1.25, 0.12, 2),
        box(0.6, 1.65, 3.87, 1.05, 0.92, 0.05, 3),
        # Mid concrete band + sunshades
        box(0, 2.95, 0, 7.88, 0.2, 7.88, 1),
        box(-1.9, 4.95, 3.84, 1.5, 0.14, 0.28, 1),
        box(1.9, 4.95, 3.84, 1.5, 0.14, 0.28, 1),
        # Upper floor windows
        box(-1.9, 4.2, 3.82, 1.35, 1.25, 0.12, 2),
        box(1.9, 4.2, 3.82, 1.35, 1.25, 0.12, 2),
        box(-1.9, 4.2, 3.87, 1.0, 0.92, 0.05, 3),
        box(1.9, 4.2, 3.87, 1.0, 0.92, 0.05, 3),
        # Side & rear windows
        box(3.82, 4.2, 0, 0.12, 1.2, 1.4, 2),
        box(-3.82, 4.2, 0, 0.12, 1.2, 1.4, 2),
        box(0, 4.2, -3.82, 1.5, 1.2, 0.12, 2),
        box(-3.87, 4.2, 0, 0.05, 0.88, 1.05, 3),
        # Roof slab + parapet
        box(0, 5.42, 0, 7.86, 0.18, 7.86, 1),
        box(0, 5.55, 0, 7.4, 0.12, 7.4, 4),
        box(0, 5.75, 3.74, 7.72, 0.48, 0.24, 0),
        box(0, 5.75, -3.74, 7.72, 0.48, 0.24, 0),
        box(3.74, 5.75, 0, 0.24, 0.48, 7.26, 0),
        box(-3.74, 5.75, 0, 0.24, 0.48, 7.26, 0),
    ]
    lod1 = [box(0, 0.22, 0, 7.9, 0.44, 7.9, 4), box(0, 2.9, 0, 7.6, 5.0, 7.6, 0), box(0, 5.72, 0, 7.76, 0.54, 7.76, 0)]
    lod2 = [box(0, 2.95, 0, 7.8, 5.9, 7.8, 0)]
    variants = [
        {"name": "chuna_cream", "partColors": ["#e0d6c5", "#b8ada0", "#2a2d33", "#ffd28a", "#7b7772", "#4f687a"]},
        {"name": "pastel_mint", "partColors": ["#c6d4c8", "#a8b5aa", "#2a2d33", "#ffd28a", "#7b7772", "#4c6170"]},
        {"name": "powder_blue", "partColors": ["#c2ced9", "#a4b0bc", "#2a2d33", "#ffd28a", "#7b7772", "#495d6e"]},
        {"name": "warm_sand", "partColors": ["#d9c5a7", "#baa588", "#2a2d33", "#ffca7a", "#7b7772", "#59483b"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.chuna_mohalla.a",
        "label": "Shastri Nagar & Jhotwara East Residential House",
        "category": "handmade_p5w10",
        "tags": ["building", "residential", "mohalla", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_foothill_house():
    W, H, D = 7.0, 6.0, 7.0
    mats = [
        {"color": "#9b8974", "roughness": 0.92, "metalness": 0.02, "tex": "heritage/fort_rubble_a"},         # 0 tall Aravalli rubble plinth
        {"color": "#c4846b", "roughness": 0.88, "metalness": 0.02, "tex": "theme/brick_painted_peeling"},    # 1 foothill masonry/plaster wall
        {"color": "#2b231e", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark recessed window
        {"color": "#ffbf66", "roughness": 0.35, "metalness": 0.0, "emissive": "#ff9933", "emissiveIntensity": 1.6},  # 3 warm evening light
        {"color": "#877f76", "roughness": 0.90, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 concrete lintel/roof
    ]
    parts = [
        # Deep Aravalli rubble foundation plinth (0..1.4m)
        box(0, 0.7, 0, 6.9, 1.4, 6.9, 0),
        # Main masonry body (1.4..5.4m)
        box(0, 3.4, 0, 6.55, 4.0, 6.55, 1),
        # Concrete drip ledge
        box(0, 3.45, 0, 6.86, 0.16, 6.86, 4),
        # Windows front & back
        box(-1.5, 2.5, 3.32, 1.0, 1.1, 0.12, 2),
        box(1.5, 2.5, 3.32, 1.0, 1.1, 0.12, 2),
        box(1.5, 2.5, 3.37, 0.72, 0.8, 0.05, 3),
        box(-1.5, 4.4, 3.32, 1.05, 1.1, 0.12, 2),
        box(1.5, 4.4, 3.32, 1.05, 1.1, 0.12, 2),
        box(-1.5, 4.4, 3.37, 0.76, 0.8, 0.05, 3),
        box(0, 4.4, -3.32, 1.2, 1.1, 0.12, 2),
        box(3.32, 4.4, 0, 0.12, 1.1, 1.2, 2),
        box(-3.32, 4.4, 0, 0.12, 1.1, 1.2, 2),
        # Roof & parapet
        box(0, 5.45, 0, 6.75, 0.14, 6.75, 4),
        box(0, 5.74, 3.24, 6.66, 0.48, 0.22, 1),
        box(0, 5.74, -3.24, 6.66, 0.48, 0.22, 1),
        box(3.24, 5.74, 0, 0.22, 0.48, 6.26, 1),
        box(-3.24, 5.74, 0, 0.22, 0.48, 6.26, 1),
    ]
    lod1 = [box(0, 0.7, 0, 6.9, 1.4, 6.9, 0), box(0, 3.65, 0, 6.6, 4.6, 6.6, 1)]
    lod2 = [box(0, 2.95, 0, 6.8, 5.9, 6.8, 1)]
    variants = [
        {"name": "raw_brick", "partColors": ["#9b8974", "#b56952", "#2b231e", "#ffbf66", "#877f76"]},
        {"name": "weathered_ochre", "partColors": ["#9b8974", "#c99f68", "#2b231e", "#ffbf66", "#877f76"]},
        {"name": "terracotta_lime", "partColors": ["#9b8974", "#c47c64", "#2b231e", "#ffbf66", "#877f76"]},
        {"name": "dusty_cream", "partColors": ["#9b8974", "#d6cbb8", "#2b231e", "#ffca78", "#877f76"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.foothill_house.a",
        "label": "Aravalli Foothill Stepped Rubble-Plinth Residence",
        "category": "handmade_p5w10",
        "tags": ["building", "foothill", "sanjay_nagar", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_palace():
    W, H, D = 10.0, 8.2, 10.0
    mats = [
        {"color": "#9c876a", "roughness": 0.92, "metalness": 0.02, "tex": "heritage/fort_rubble_a"},         # 0 rubble fort plinth
        {"color": "#d6ab69", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},      # 1 Nahargarh golden-ochre palace wall
        {"color": "#b87a52", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_pink_a"},      # 2 sandstone chhajja & trim
        {"color": "#2c2018", "roughness": 0.90, "metalness": 0.04},                                           # 3 dark recessed palace arches
        {"color": "#ffbb5c", "roughness": 0.35, "metalness": 0.0, "emissive": "#ff962e", "emissiveIntensity": 1.8},  # 4 warm heritage fort uplight
        {"color": "#e6dbc6", "roughness": 0.82, "metalness": 0.02, "tex": "heritage/lime_plaster_aged_a"},   # 5 white chuna merlon cap
    ]
    parts = [
        # Heavy battered fort plinth (0..1.8m)
        box(0, 0.9, 0, 9.9, 1.8, 9.9, 0),
        # Palace wall block (1.8..7.2m)
        box(0, 4.5, 0, 9.4, 5.4, 9.4, 1),
        # Mid sandstone chhajja & upper cornice
        box(0, 4.5, 0, 9.85, 0.26, 9.85, 2),
        box(0, 7.15, 0, 9.9, 0.28, 9.9, 2),
        # Recessed Rajput arched bays with warm heritage night glow (front & back)
        box(-2.8, 3.1, 4.74, 1.5, 2.0, 0.14, 3),
        box(0.0, 3.1, 4.74, 1.7, 2.1, 0.14, 3),
        box(2.8, 3.1, 4.74, 1.5, 2.0, 0.14, 3),
        box(0.0, 3.1, 4.8, 1.25, 1.55, 0.06, 4),
        box(-2.8, 5.75, 4.74, 1.4, 1.6, 0.14, 3),
        box(0.0, 5.75, 4.74, 1.5, 1.65, 0.14, 3),
        box(2.8, 5.75, 4.74, 1.4, 1.6, 0.14, 3),
        box(-2.8, 5.75, 4.8, 1.0, 1.2, 0.06, 4),
        box(2.8, 5.75, 4.8, 1.0, 1.2, 0.06, 4),
        # Back & side lit arches
        box(-2.4, 5.75, -4.74, 1.4, 1.5, 0.14, 3),
        box(2.4, 5.75, -4.74, 1.4, 1.5, 0.14, 3),
        box(2.4, 5.75, -4.8, 1.0, 1.15, 0.06, 4),
        box(4.74, 5.75, 0, 0.14, 1.5, 1.6, 3),
        box(-4.74, 5.75, 0, 0.14, 1.5, 1.6, 3),
        box(4.8, 5.75, 0, 0.06, 1.15, 1.2, 4),
        # Roof terrace + parapet + Rajput merlons along front & back
        box(0, 7.34, 0, 9.2, 0.16, 9.2, 0),
        box(0, 7.62, 4.66, 9.5, 0.56, 0.36, 1),
        box(0, 7.62, -4.66, 9.5, 0.56, 0.36, 1),
        box(4.66, 7.62, 0, 0.36, 0.56, 9.0, 1),
        box(-4.66, 7.62, 0, 0.36, 0.56, 9.0, 1),
    ]
    for mx in (-3.8, -1.9, 0.0, 1.9, 3.8):
        parts.append(box(mx, 8.02, 4.66, 0.95, 0.32, 0.34, 5))
        parts.append(box(mx, 8.02, -4.66, 0.95, 0.32, 0.34, 5))
    lod1 = [box(0, 0.9, 0, 9.9, 1.8, 9.9, 0), box(0, 4.5, 0, 9.4, 5.4, 9.4, 1), box(0, 7.6, 0, 9.6, 0.85, 9.6, 1)]
    lod2 = [box(0, 4.0, 0, 9.6, 8.0, 9.6, 1)]
    variants = [
        {"name": "nahargarh_ochre", "partColors": ["#9c876a", "#d6ab69", "#b87a52", "#2c2018", "#ffbb5c", "#e6dbc6"]},
        {"name": "madhavendra_gold", "partColors": ["#9a8568", "#dfb46b", "#c28658", "#2c2018", "#ffc266", "#eee4d0"]},
        {"name": "sandstone_aged", "partColors": ["#8d7b63", "#c49e72", "#a67554", "#2c2018", "#ffae4d", "#dfd3be"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.fort_palace.a",
        "label": "Nahargarh Fort Rajput Palace Wing (Madhavendra / Wax Museum)",
        "category": "handmade_p5w10",
        "tags": ["fort", "palace", "nahargarh", "heritage", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_rampart():
    W, H, D = 10.0, 6.2, 2.2
    mats = [
        {"color": "#948066", "roughness": 0.93, "metalness": 0.02, "tex": "heritage/fort_rubble_a"},
        {"color": "#c9a574", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},
        {"color": "#e3d8c4", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/lime_plaster_aged_a"},
    ]
    parts = [
        box(0, 1.2, 0, 10.0, 2.4, 2.15, 0),
        box(0, 3.7, 0, 10.0, 2.6, 1.75, 1),
        box(0, 5.12, 0, 10.0, 0.26, 1.98, 1),
        box(0, 5.45, 0.72, 10.0, 0.45, 0.42, 1),
        box(0, 5.45, -0.72, 10.0, 0.45, 0.42, 1),
    ]
    for mx in (-4.1, -2.45, -0.82, 0.82, 2.45, 4.1):
        parts.append(box(mx, 5.9, 0.72, 1.0, 0.52, 0.4, 2))
    lod1 = [box(0, 1.2, 0, 10.0, 2.4, 2.15, 0), box(0, 4.1, 0, 10.0, 3.6, 1.8, 1)]
    lod2 = [box(0, 3.0, 0, 10.0, 6.0, 2.0, 1)]
    variants = [
        {"name": "aravalli_rubble", "partColors": ["#948066", "#c9a574", "#e3d8c4"]},
        {"name": "ochre_plaster", "partColors": ["#9b8669", "#d4ab6e", "#ece1cc"]},
        {"name": "weathered_fort", "partColors": ["#85735c", "#b8966b", "#d8ccb8"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.fort.rampart_wall.a",
        "label": "Nahargarh Fort Battered Sandstone Rampart Wall",
        "category": "handmade_p5w10",
        "tags": ["fort", "rampart", "wall", "nahargarh", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_bastion():
    W, H, D = 8.0, 10.0, 8.0
    mats = [
        {"color": "#948066", "roughness": 0.93, "metalness": 0.02, "tex": "heritage/fort_rubble_a"},
        {"color": "#d1a66c", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},
        {"color": "#e5dac5", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/lime_plaster_aged_a"},
        {"color": "#ffbc5e", "roughness": 0.35, "metalness": 0.0, "emissive": "#ff962e", "emissiveIntensity": 1.6},
    ]
    parts = [
        cyl(0, 1.5, 0, 3.6, 3.95, 3.0, 8, 0),
        cyl(0, 5.2, 0, 3.25, 3.55, 4.4, 8, 1),
        cyl(0, 7.6, 0, 3.65, 3.35, 0.55, 8, 2),
        cyl(0, 7.95, 0, 3.55, 3.55, 0.16, 8, 3),
        cyl(0, 8.75, 0, 3.45, 3.5, 1.45, 8, 1),
        cyl(0, 9.68, 0, 3.5, 3.5, 0.55, 8, 2),
    ]
    lod1 = [cyl(0, 1.5, 0, 3.6, 3.95, 3.0, 8, 0), cyl(0, 6.4, 0, 3.4, 3.55, 6.8, 8, 1)]
    lod2 = [cyl(0, 4.9, 0, 3.5, 3.9, 9.8, 6, 1)]
    variants = [
        {"name": "kali_burj_ochre", "partColors": ["#948066", "#d1a66c", "#e5dac5", "#ffbc5e"]},
        {"name": "rubble_stone", "partColors": ["#8a775f", "#b8966b", "#dcd0bc", "#ffae4d"]},
        {"name": "palace_sandstone", "partColors": ["#9c876c", "#ddb476", "#eee4d2", "#ffc46b"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.fort.bastion_tower.a",
        "label": "Nahargarh Fort Octagonal Bastion Tower (Kali Burj)",
        "category": "handmade_p5w10",
        "tags": ["fort", "bastion", "kali_burj", "nahargarh", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_retaining_wall():
    W, H, D = 10.0, 3.6, 1.8
    mats = [
        {"color": "#8f7e68", "roughness": 0.94, "metalness": 0.02, "tex": "heritage/fort_rubble_a"},
        {"color": "#baa58a", "roughness": 0.88, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},
    ]
    parts = [
        box(0, 0.85, 0, 10.0, 1.7, 1.78, 0),
        box(0, 2.45, 0, 10.0, 1.5, 1.42, 0),
        box(0, 3.38, 0, 10.0, 0.38, 1.56, 1),
    ]
    lod1 = [box(0, 1.7, 0, 10.0, 3.4, 1.6, 0)]
    lod2 = [box(0, 1.7, 0, 10.0, 3.4, 1.6, 0)]
    variants = [
        {"name": "aravalli_stone", "partColors": ["#8f7e68", "#baa58a"]},
        {"name": "dressed_sandstone", "partColors": ["#a38c6e", "#c9b292"]},
        {"name": "rubble_aged", "partColors": ["#7d6f5d", "#a6947c"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.ground.retaining_wall.a",
        "label": "Aravalli Battered Stone Retaining Wall",
        "category": "handmade_p5w10",
        "tags": ["ground", "retaining_wall", "slope", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_compound_wall():
    W, H, D = 8.0, 2.3, 0.48
    mats = [
        {"color": "#877f76", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},
        {"color": "#d18b76", "roughness": 0.86, "metalness": 0.02, "tex": "theme/brick_painted_pink"},
        {"color": "#e6ddd0", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/lime_plaster_aged_a"},
    ]
    parts = [
        box(0, 0.22, 0, 7.98, 0.44, 0.44, 0),
        box(0, 1.25, 0, 7.96, 1.64, 0.34, 1),
        box(0, 2.15, 0, 7.98, 0.16, 0.42, 2),
        # 3 pilasters
        box(-3.76, 1.15, 0, 0.46, 2.28, 0.46, 2),
        box(0.0, 1.15, 0, 0.42, 2.28, 0.46, 2),
        box(3.76, 1.15, 0, 0.46, 2.28, 0.46, 2),
    ]
    lod1 = [box(0, 1.12, 0, 7.98, 2.24, 0.42, 1)]
    lod2 = [box(0, 1.12, 0, 7.98, 2.24, 0.42, 1)]
    variants = [
        {"name": "jaipur_pink", "partColors": ["#877f76", "#d18b76", "#e6ddd0"]},
        {"name": "chuna_white", "partColors": ["#877f76", "#e2dacb", "#c9bba6"]},
        {"name": "ochre_stucco", "partColors": ["#877f76", "#d4ad74", "#ebe2d2"]},
        {"name": "red_brick", "partColors": ["#877f76", "#a85d49", "#d9cebe"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.wall.compound_pink.a",
        "label": "Continuous Jaipur Compound Wall with Pilasters",
        "category": "handmade_p5w10",
        "tags": ["wall", "compound", "streetwall", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_mosque_hall():
    # Unified grounded mosque prayer hall (Bilal Masjid & Firdaus Masjid) — ZERO floating domes!
    W, H, D = 14.0, 13.5, 12.0
    mats = [
        {"color": "#949a92", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/tile_court_a"},         # 0 Kota stone raised plinth
        {"color": "#f0ece4", "roughness": 0.72, "metalness": 0.02, "tex": "heritage/marble_makrana_a"},     # 1 Makrana white marble walls & domes
        {"color": "#b85644", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/sandstone_red_a"},      # 2 Jaipur red sandstone arch trim
        {"color": "#261f1a", "roughness": 0.90, "metalness": 0.04},                                          # 3 recessed prayer arch shadow
        {"color": "#ffd280", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffae42", "emissiveIntensity": 2.0},  # 4 warm sanctuary interior glow
        {"color": "#d4af37", "roughness": 0.35, "metalness": 0.85, "tex": "heritage/brass_gilded_a"},       # 5 gilded finials
    ]
    parts = [
        # Wide raised Kota-stone plinth (0..0.8m)
        box(0, 0.4, 0, 13.8, 0.8, 11.8, 0),
        # Solid unified prayer hall walls (0.8..6.8m)
        box(0, 3.8, -0.4, 12.6, 6.0, 10.2, 1),
        # Red sandstone base dado & cornice band
        box(0, 1.25, -0.4, 12.76, 0.9, 10.36, 2),
        box(0, 6.72, -0.4, 12.9, 0.32, 10.5, 2),
        # Central monumental Pishtaq entrance frame (+Z)
        box(0, 4.3, 4.78, 4.6, 6.8, 0.48, 2),
        box(0, 3.3, 4.92, 3.2, 4.6, 0.28, 3),
        box(0, 3.3, 5.0, 2.5, 3.8, 0.12, 4),
        # Flanking pointed arches (+Z)
        box(-4.1, 3.1, 4.78, 2.3, 3.8, 0.26, 3),
        box(4.1, 3.1, 4.78, 2.3, 3.8, 0.26, 3),
        box(-4.1, 3.1, 4.86, 1.7, 3.0, 0.1, 4),
        box(4.1, 3.1, 4.86, 1.7, 3.0, 0.1, 4),
        # Parapet + 4 corner guldasta turrets
        box(0, 7.25, 4.62, 12.6, 0.72, 0.32, 1),
        box(0, 7.25, -5.42, 12.6, 0.72, 0.32, 1),
        cyl(-6.1, 7.6, 4.6, 0.36, 0.42, 2.0, 8, 1),
        cyl(6.1, 7.6, 4.6, 0.36, 0.42, 2.0, 8, 1),
        cyl(-6.1, 7.6, -5.4, 0.36, 0.42, 2.0, 8, 1),
        cyl(6.1, 7.6, -5.4, 0.36, 0.42, 2.0, 8, 1),
        # Central octagonal drum (6.8..8.4m) + main onion dome seated solidly on drum (8.4..12.2m)
        cyl(0, 7.6, -0.4, 2.85, 3.05, 1.6, 8, 2),
        sphere(0, 9.7, -0.4, 2.65, 12, 1),
        cyl(0, 12.5, -0.4, 0.08, 0.24, 0.9, 8, 5),
        # Flanking side domes seated solidly on roof
        cyl(-4.1, 7.2, -0.4, 1.45, 1.55, 0.9, 8, 2),
        sphere(-4.1, 8.5, -0.4, 1.45, 10, 1),
        cyl(-4.1, 10.1, -0.4, 0.06, 0.16, 0.55, 8, 5),
        cyl(4.1, 7.2, -0.4, 1.45, 1.55, 0.9, 8, 2),
        sphere(4.1, 8.5, -0.4, 1.45, 10, 1),
        cyl(4.1, 10.1, -0.4, 0.06, 0.16, 0.55, 8, 5),
    ]
    lod1 = [box(0, 0.4, 0, 13.8, 0.8, 11.8, 0), box(0, 3.8, -0.4, 12.6, 6.0, 10.2, 1), sphere(0, 9.6, -0.4, 2.65, 8, 1)]
    lod2 = [box(0, 3.8, -0.4, 12.8, 6.8, 10.4, 1), sphere(0, 9.5, -0.4, 2.6, 6, 1)]
    variants = [
        {"name": "makrana_white", "partColors": ["#949a92", "#f0ece4", "#b85644", "#261f1a", "#ffd280", "#d4af37"]},
        {"name": "jaipur_sandstone", "partColors": ["#9e9588", "#e8dfd0", "#c46b54", "#261f1a", "#ffd280", "#d4af37"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.landmark.mosque_hall.a",
        "label": "Jaipur Neighborhood Masjid Unified Prayer Hall & Domes",
        "category": "handmade_p5w10",
        "tags": ["mosque", "landmark", "bilal_masjid", "firdaus_masjid", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_temple_shikhara():
    W, H, D = 8.0, 11.5, 8.0
    mats = [
        {"color": "#c98b6b", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/shikhara_stone_a"},      # 0 carved sandstone shikhara
        {"color": "#d6b083", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},      # 1 jagati plinth & mandapa
        {"color": "#ffaa33", "roughness": 0.30, "metalness": 0.0, "emissive": "#ff8811", "emissiveIntensity": 2.2},  # 2 warm sanctum glow
        {"color": "#d4af37", "roughness": 0.32, "metalness": 0.85, "tex": "heritage/brass_gilded_a"},       # 3 kalash finial
        {"color": "#e05a1e", "roughness": 0.78, "metalness": 0.02, "tex": "heritage/fabric_saffron_a"},      # 4 saffron dhwaja
    ]
    parts = [
        # Stepped jagati plinth (0..1.2m)
        box(0, 0.3, 0, 7.8, 0.6, 7.8, 1),
        box(0, 0.9, 0, 6.8, 0.6, 6.8, 1),
        # Garbhagriha sanctum walls (1.2..4.8m)
        box(0, 3.0, 0, 5.4, 3.6, 5.4, 0),
        box(0, 2.5, 2.74, 1.8, 2.5, 0.16, 2),
        # Cornice band
        box(0, 4.9, 0, 5.9, 0.28, 5.9, 1),
        # 4-tier stepped Nagara shikhara spire (5.0..9.6m)
        box(0, 5.65, 0, 4.6, 1.25, 4.6, 0),
        box(0, 6.85, 0, 3.6, 1.15, 3.6, 0),
        box(0, 7.95, 0, 2.6, 1.05, 2.6, 0),
        box(0, 8.95, 0, 1.65, 0.95, 1.65, 0),
        # Amalaka + golden kalash + saffron flag
        cyl(0, 9.7, 0, 0.95, 1.05, 0.52, 10, 1),
        cyl(0, 10.45, 0, 0.1, 0.42, 0.98, 8, 3),
        box(0.55, 10.85, 0, 0.9, 0.55, 0.06, 4),
    ]
    lod1 = [box(0, 0.6, 0, 7.6, 1.2, 7.6, 1), box(0, 3.0, 0, 5.4, 3.6, 5.4, 0), box(0, 7.2, 0, 3.4, 4.6, 3.4, 0)]
    lod2 = [box(0, 5.2, 0, 5.6, 10.2, 5.6, 0)]
    variants = [
        {"name": "pink_sandstone", "partColors": ["#c98b6b", "#d6b083", "#ffaa33", "#d4af37", "#e05a1e"]},
        {"name": "buff_sandstone", "partColors": ["#cfa574", "#dec298", "#ffaa33", "#d4af37", "#e05a1e"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.landmark.temple_shikhara.a",
        "label": "Jaipur Nagara Shikhara Neighborhood Temple",
        "category": "handmade_p5w10",
        "tags": ["temple", "landmark", "shikhara", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_plaza_kota():
    W, H, D = 10.0, 0.28, 10.0
    mats = [
        {"color": "#9ea39b", "roughness": 0.84, "metalness": 0.02, "tex": "heritage/tile_court_a"},
        {"color": "#c9a882", "roughness": 0.86, "metalness": 0.02, "tex": "heritage/sandstone_buff_a"},
    ]
    parts = [
        box(0, 0.12, 0, 9.96, 0.24, 9.96, 0),
        box(0, 0.14, 4.86, 9.96, 0.28, 0.26, 1),
        box(0, 0.14, -4.86, 9.96, 0.28, 0.26, 1),
        box(4.86, 0.14, 0, 0.26, 0.28, 9.48, 1),
        box(-4.86, 0.14, 0, 0.26, 0.28, 9.48, 1),
    ]
    lod1 = [box(0, 0.12, 0, 9.96, 0.24, 9.96, 0)]
    lod2 = [box(0, 0.12, 0, 9.96, 0.24, 9.96, 0)]
    variants = [
        {"name": "kota_stone", "partColors": ["#9ea39b", "#c9a882"]},
        {"name": "jaipur_sandstone", "partColors": ["#c79b78", "#b37c5c"]},
        {"name": "herringbone_brick", "partColors": ["#b5725a", "#c9b398"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.ground.plaza_kota.a",
        "label": "Jaipur Kota Stone & Sandstone Courtyard Plaza Slab",
        "category": "handmade_p5w10",
        "tags": ["ground", "plaza", "courtyard", "kota", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def main():
    make_pink_bazaar()
    make_ochre_haveli()
    make_chuna_mohalla()
    make_foothill_house()
    make_fort_palace()
    make_fort_rampart()
    make_fort_bastion()
    make_retaining_wall()
    make_compound_wall()
    make_mosque_hall()
    make_temple_shikhara()
    make_mohalla_compact()
    make_bazaar_kiosk()
    make_plaza_kota()
    print("ALL 12 handmade_p5w10 RECIPES GENERATED.")




def make_mohalla_compact():
    """Compact 4.2x5.2x4.2m 2-storey Jaipur mohalla house for tight gali footprints."""
    W, H, D = 4.2, 5.2, 4.2
    mats = [
        {"color": "#d8a088", "roughness": 0.87, "metalness": 0.02, "tex": "theme/plaster_jaipur_pink_faded"}, # 0 walls
        {"color": "#b89f86", "roughness": 0.88, "metalness": 0.02, "tex": "theme/concrete_precast_weathered"}, # 1 trim/chhajja
        {"color": "#262326", "roughness": 0.88, "metalness": 0.05},                                             # 2 window recess
        {"color": "#ffcb78", "roughness": 0.32, "metalness": 0.0, "emissive": "#ffa23d", "emissiveIntensity": 1.65}, # 3 lit window
        {"color": "#7b7670", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},     # 4 plinth/roof
        {"color": "#4f6473", "roughness": 0.72, "metalness": 0.25},                                             # 5 door
    ]
    parts = [
        box(0, 0.20, 0, 4.14, 0.40, 4.14, 4),
        box(0, 2.55, 0, 3.92, 4.30, 3.92, 0),
        box(-0.75, 1.30, 1.98, 1.05, 1.80, 0.10, 5),
        box(0.85, 1.55, 1.98, 1.00, 1.05, 0.10, 2),
        box(0.85, 1.55, 2.02, 0.72, 0.75, 0.04, 3),
        box(0, 2.62, 0, 4.12, 0.16, 4.12, 1),
        box(-0.85, 3.65, 1.98, 1.00, 1.05, 0.10, 2),
        box(0.85, 3.65, 1.98, 1.00, 1.05, 0.10, 2),
        box(-0.85, 3.65, 2.02, 0.72, 0.76, 0.04, 3),
        box(1.98, 3.65, 0, 0.10, 1.00, 1.05, 2),
        box(-1.98, 3.65, 0, 0.10, 1.00, 1.05, 2),
        box(0, 3.65, -1.98, 1.10, 1.00, 0.10, 2),
        box(0, 4.70, 0, 4.12, 0.16, 4.12, 1),
        box(0, 4.82, 0, 3.80, 0.10, 3.80, 4),
        box(0, 4.98, 1.92, 4.02, 0.38, 0.18, 0),
        box(0, 4.98, -1.92, 4.02, 0.38, 0.18, 0),
        box(1.92, 4.98, 0, 0.18, 0.38, 3.66, 0),
        box(-1.92, 4.98, 0, 0.18, 0.38, 3.66, 0),
    ]
    lod1 = [box(0, 0.20, 0, 4.14, 0.40, 4.14, 4), box(0, 2.65, 0, 3.96, 4.50, 3.96, 0), box(0, 4.98, 0, 4.04, 0.40, 4.04, 0)]
    lod2 = [box(0, 2.58, 0, 4.05, 5.16, 4.05, 0)]
    variants = [
        {"name": "mohalla_pink", "partColors": ["#d8a088", "#b89f86", "#262326", "#ffcb78", "#7b7670", "#4f6473"]},
        {"name": "mohalla_cream", "partColors": ["#dfd5c3", "#bdb09c", "#262326", "#ffd28a", "#7b7670", "#48606e"]},
        {"name": "mohalla_ochre", "partColors": ["#cfa56e", "#b08956", "#262326", "#ffc470", "#7b7670", "#5e412c"]},
        {"name": "mohalla_mint", "partColors": ["#c3d2c6", "#a3b3a6", "#262326", "#ffd085", "#7b7670", "#455b69"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.mohalla_compact.a",
        "label": "Compact Jaipur Mohalla Gali House (2F)",
        "category": "handmade_p5w10",
        "tags": ["building", "residential", "mohalla", "compact", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_bazaar_kiosk():
    """Compact 3.6x3.8x3.6m 1-storey Jaipur corner shop / bazaar kiosk with lit awning."""
    W, H, D = 3.6, 3.8, 3.6
    mats = [
        {"color": "#c97966", "roughness": 0.86, "metalness": 0.02, "tex": "theme/plaster_jaipur_pink_fresh"}, # 0 walls
        {"color": "#e9dfd0", "roughness": 0.84, "metalness": 0.02, "tex": "theme/plaster_chuna_fresh"},       # 1 trim
        {"color": "#2f3942", "roughness": 0.65, "metalness": 0.45},                                           # 2 shutter
        {"color": "#ffd27d", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffaa3b", "emissiveIntensity": 1.8}, # 3 lit shop sign/interior
        {"color": "#7c7770", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},    # 4 plinth/roof
        {"color": "#a84432", "roughness": 0.80, "metalness": 0.04},                                           # 5 awning
    ]
    parts = [
        box(0, 0.18, 0, 3.54, 0.36, 3.54, 4),
        box(0, 1.82, 0, 3.36, 2.92, 3.36, 0),
        box(0, 1.45, 1.70, 2.30, 2.15, 0.12, 2),
        box(0, 1.45, 1.73, 1.85, 1.45, 0.05, 3),
        box(0, 2.74, 1.70, 2.80, 0.38, 0.12, 3),
        box(0, 2.98, 1.72, 3.30, 0.14, 0.16, 5),
        box(0, 3.30, 0, 3.52, 0.16, 3.52, 1),
        box(0, 3.42, 0, 3.24, 0.10, 3.24, 4),
        box(0, 3.60, 1.64, 3.44, 0.36, 0.18, 0),
        box(0, 3.60, -1.64, 3.44, 0.36, 0.18, 0),
        box(1.64, 3.60, 0, 0.18, 0.36, 3.10, 0),
        box(-1.64, 3.60, 0, 0.18, 0.36, 3.10, 0),
    ]
    lod1 = [box(0, 0.18, 0, 3.54, 0.36, 3.54, 4), box(0, 1.95, 0, 3.42, 3.20, 3.42, 0), box(0, 3.60, 0, 3.48, 0.36, 3.48, 0)]
    lod2 = [box(0, 1.88, 0, 3.48, 3.76, 3.48, 0)]
    variants = [
        {"name": "kiosk_pink", "partColors": ["#c97966", "#e9dfd0", "#2f3942", "#ffd27d", "#7c7770", "#a84432"]},
        {"name": "kiosk_ochre", "partColors": ["#d19c63", "#ece2d3", "#2f3942", "#ffc96e", "#7c7770", "#2f6b5c"]},
        {"name": "kiosk_cream", "partColors": ["#dfd4c1", "#f0e8da", "#34414d", "#ffd88a", "#7c7770", "#3a5678"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.bazaar_kiosk.a",
        "label": "Compact Jaipur Corner Shop Kiosk (1F)",
        "category": "handmade_p5w10",
        "tags": ["building", "shop", "bazaar", "compact", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


if __name__ == "__main__":
    main()
