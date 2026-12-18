#!/usr/bin/env python3
"""Generate handmade_p5w20 bespoke textures and 5 architectural/ground recipes for z25."""
import json, math, os, random
from PIL import Image, ImageDraw

ROOT = "/tmp/w20"
TEX_DIR = os.path.join(ROOT, "public/assets/objects/tex/handmade_p5w20")
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w20")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(CAT_DIR, exist_ok=True)


def make_textures():
    rng = random.Random(20250520)

    # 1. jaipur_haveli_pink_a.png (128x128) — terracotta-pink sandstone ashlar with white chuna lime trim bands
    img = Image.new("RGB", (128, 128), (196, 118, 108))
    px = img.load()
    for y in range(128):
        for x in range(128):
            n = rng.randint(-12, 12)
            # Subtle horizontal stone courses every 16px
            mortar = (y % 16 == 0) or ((x + (y // 16) * 16) % 32 == 0)
            if mortar:
                px[x, y] = (158, 92, 84)
            else:
                px[x, y] = (
                    max(0, min(255, 196 + n)),
                    max(0, min(255, 118 + int(n * 0.8))),
                    max(0, min(255, 108 + int(n * 0.7))),
                )
    draw = ImageDraw.Draw(img)
    # Traditional Jaipur white chuna border line
    draw.rectangle([0, 6, 127, 8], fill=(238, 232, 220))
    draw.rectangle([0, 120, 127, 122], fill=(238, 232, 220))
    img.save(os.path.join(TEX_DIR, "jaipur_haveli_pink_a.png"))

    # 2. raja_park_stucco_a.png (128x128) — warm cream-ochre plastered stucco with fine weather grain
    img2 = Image.new("RGB", (128, 128), (226, 214, 192))
    px2 = img2.load()
    for y in range(128):
        for x in range(128):
            n = rng.randint(-10, 10)
            streak = int(6 * math.sin(x * 0.15) * (y / 128.0))
            px2[x, y] = (
                max(0, min(255, 226 + n - streak)),
                max(0, min(255, 214 + n - streak)),
                max(0, min(255, 192 + n - streak)),
            )
    draw2 = ImageDraw.Draw(img2)
    draw2.rectangle([0, 0, 127, 5], fill=(198, 182, 158))
    draw2.rectangle([0, 122, 127, 127], fill=(168, 156, 138))
    img2.save(os.path.join(TEX_DIR, "raja_park_stucco_a.png"))

    # 3. aravalli_rubble_stone_a.png (128x128) — dressed Aravalli quartzite/sandstone retaining wall blocks
    img3 = Image.new("RGB", (128, 128), (138, 124, 106))
    draw3 = ImageDraw.Draw(img3)
    for row in range(8):
        y0 = row * 16
        off = (row % 2) * 14
        x = -off
        while x < 128:
            w = rng.randint(20, 34)
            tone = rng.randint(-22, 22)
            col = (
                max(0, min(255, 146 + tone)),
                max(0, min(255, 128 + tone)),
                max(0, min(255, 108 + int(tone * 0.8))),
            )
            draw3.rectangle([x + 1, y0 + 1, x + w - 2, y0 + 14], fill=col)
            x += w
    img3.save(os.path.join(TEX_DIR, "aravalli_rubble_stone_a.png"))
    print("Generated 3 textures in", TEX_DIR)


def write_recipe(rec):
    path = os.path.join(CAT_DIR, f"{rec['id']}.json")
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    print("Wrote", rec["id"])


def make_recipes():
    # 1. handmade_p5w20.heritage.garden_chhatri.a — solid 4-pillar chhatri replacing floating heritage.chhatri.garden.a
    write_recipe({
        "id": "handmade_p5w20.heritage.garden_chhatri.a",
        "label": "Grounded Jaipur 4-Pillar Garden Chhatri Pavilion",
        "category": "handmade_p5w20",
        "tags": ["heritage", "chhatri", "pavilion", "park", "temple", "z25", "exterior", "class:hero"],
        "bbox": [3.8, 5.04, 3.8],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#c97468", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/carved_lotus_band_a", "color": "#e3b6a4", "roughness": 0.80, "metalness": 0.0},
            {"tex": "heritage/dome_plaster_fluted_a", "color": "#f2ece0", "roughness": 0.72, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#e6be4c", "roughness": 0.28, "metalness": 0.88},
            {"color": "#ffcf7a", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.4}
        ],
        "parts": [
            # Stepped grounded plinth
            {"op": "box", "pos": [0.0, 0.14, 0.0], "size": [3.6, 0.28, 3.6], "mat": 0},
            {"op": "box", "pos": [0.0, 0.34, 0.0], "size": [3.2, 0.12, 3.2], "mat": 1},
            # 4 solid corner pedestals + shafts + capitals (explicit, no missing mirror!)
            {"op": "box", "pos": [-1.2, 0.56, -1.2], "size": [0.42, 0.32, 0.42], "mat": 0},
            {"op": "box", "pos": [1.2, 0.56, -1.2], "size": [0.42, 0.32, 0.42], "mat": 0},
            {"op": "box", "pos": [-1.2, 0.56, 1.2], "size": [0.42, 0.32, 0.42], "mat": 0},
            {"op": "box", "pos": [1.2, 0.56, 1.2], "size": [0.42, 0.32, 0.42], "mat": 0},
            {"op": "cyl", "pos": [-1.2, 1.62, -1.2], "size": [0.14, 0.16, 1.80], "mat": 0},
            {"op": "cyl", "pos": [1.2, 1.62, -1.2], "size": [0.14, 0.16, 1.80], "mat": 0},
            {"op": "cyl", "pos": [-1.2, 1.62, 1.2], "size": [0.14, 0.16, 1.80], "mat": 0},
            {"op": "cyl", "pos": [1.2, 1.62, 1.2], "size": [0.14, 0.16, 1.80], "mat": 0},
            {"op": "box", "pos": [-1.2, 2.60, -1.2], "size": [0.46, 0.18, 0.46], "mat": 1},
            {"op": "box", "pos": [1.2, 2.60, -1.2], "size": [0.46, 0.18, 0.46], "mat": 1},
            {"op": "box", "pos": [-1.2, 2.60, 1.2], "size": [0.46, 0.18, 0.46], "mat": 1},
            {"op": "box", "pos": [1.2, 2.60, 1.2], "size": [0.46, 0.18, 0.46], "mat": 1},
            # Solid architrave lintels + cantilevered chhajja eaves resting FLUSH on capitals (y=2.69)
            {"op": "box", "pos": [0.0, 2.83, 0.0], "size": [3.0, 0.28, 3.0], "mat": 0},
            {"op": "box", "pos": [0.0, 2.74, 0.0], "size": [3.76, 0.10, 3.76], "mat": 1},
            # Drum + fluted marble dome + brass kalash finial
            {"op": "cyl", "pos": [0.0, 3.12, 0.0], "size": [1.18, 1.24, 0.32], "mat": 0},
            {"op": "sphere", "pos": [0.0, 3.56, 0.0], "size": [1.06], "mat": 2},
            {"op": "cyl", "pos": [0.0, 4.78, 0.0], "size": [0.04, 0.14, 0.44], "mat": 3},
            # Warm hanging lantern under dome for night readability
            {"op": "cyl", "pos": [0.0, 2.48, 0.0], "size": [0.16, 0.16, 0.34], "mat": 4},
        ],
        "anchors": {"lightEmit": [0.0, 2.48, 0.0]},
        "variants": [
            {"name": "jaipur_sandstone", "partColors": ["#c97468", "#e3b6a4", "#f2ece0", "#e6be4c", "#ffcf7a"]},
            {"name": "geru_terracotta", "partColors": ["#b85e52", "#d9a28e", "#eee6d8", "#e6be4c", "#ffcf7a"]},
            {"name": "ochre_haveli", "partColors": ["#c9965c", "#e4c99b", "#f4efe4", "#e6be4c", "#ffcf7a"]},
            {"name": "cream_marble", "partColors": ["#d9cbb8", "#ece2d2", "#f6f3ec", "#e6be4c", "#ffcf7a"]},
        ],
    })

    # 2. handmade_p5w20.heritage.jaipur_haveli_facade.a — 2-storey Jaipur pink bazaar haveli block (8m x 7.4m x 5.2m)
    write_recipe({
        "id": "handmade_p5w20.heritage.jaipur_haveli_facade.a",
        "label": "Jaipur Pink Sandstone Two-Storey Bazaar Haveli Block",
        "category": "handmade_p5w20",
        "tags": ["building", "haveli", "bazaar", "heritage", "jaipur_pink", "z25", "exterior", "class:major"],
        "bbox": [8.0, 7.4, 5.72],
        "materials": [
            {"tex": "handmade_p5w20/jaipur_haveli_pink_a", "color": "#cf7d72", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/carved_lotus_band_a", "color": "#ece2d6", "roughness": 0.78, "metalness": 0.0},
            {"color": "#4f3a32", "roughness": 0.75, "metalness": 0.15},
            {"color": "#ffe0a3", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffb454", "emissiveIntensity": 1.8},
            {"tex": "heritage/sandstone_pink_a", "color": "#a85c52", "roughness": 0.88, "metalness": 0.0},
        ],
        "parts": [
            # Ground plinth
            {"op": "box", "pos": [0.0, 0.18, 0.0], "size": [8.0, 0.36, 5.2], "mat": 4},
            # Main solid 2-storey building mass (enclosed all 4 sides, zero gaps!)
            {"op": "box", "pos": [0.0, 3.48, -0.3], "size": [7.8, 6.24, 4.4], "mat": 0},
            # Ground-floor bazaar verandah piers (front z = +2.3)
            {"op": "box", "pos": [-3.55, 1.78, 2.25], "size": [0.65, 2.84, 0.55], "mat": 0},
            {"op": "box", "pos": [-1.2, 1.78, 2.25], "size": [0.55, 2.84, 0.55], "mat": 0},
            {"op": "box", "pos": [1.2, 1.78, 2.25], "size": [0.55, 2.84, 0.55], "mat": 0},
            {"op": "box", "pos": [3.55, 1.78, 2.25], "size": [0.65, 2.84, 0.55], "mat": 0},
            # Ground-floor shopfront lintel & overhanging chhajja eave
            {"op": "box", "pos": [0.0, 3.34, 2.25], "size": [7.9, 0.34, 0.65], "mat": 1},
            {"op": "box", "pos": [0.0, 3.55, 2.48], "size": [8.0, 0.12, 0.72], "mat": 4},
            # Ground-floor shop bays (warm lit shop interiors behind shutters)
            {"op": "box", "pos": [-2.38, 1.65, 1.92], "size": [1.75, 2.35, 0.08], "mat": 3},
            {"op": "box", "pos": [0.0, 1.65, 1.92], "size": [1.85, 2.35, 0.08], "mat": 2},
            {"op": "box", "pos": [2.38, 1.65, 1.92], "size": [1.75, 2.35, 0.08], "mat": 3},
            # Upper-floor projecting jharokha balcony + carved bracket + warm windows
            {"op": "box", "pos": [0.0, 4.02, 2.22], "size": [3.2, 0.16, 0.76], "mat": 1},
            {"op": "box", "pos": [0.0, 4.92, 2.22], "size": [2.8, 1.64, 0.62], "mat": 0},
            {"op": "box", "pos": [0.0, 4.92, 2.54], "size": [1.6, 1.12, 0.06], "mat": 3},
            {"op": "box", "pos": [-2.65, 4.92, 1.92], "size": [1.15, 1.35, 0.08], "mat": 3},
            {"op": "box", "pos": [2.65, 4.92, 1.92], "size": [1.15, 1.35, 0.08], "mat": 3},
            # Upper cornice + crenellated Jaipur parapet (flush on top of mass, zero air gap!)
            {"op": "box", "pos": [0.0, 6.66, 0.0], "size": [8.0, 0.18, 5.1], "mat": 1},
            {"op": "box", "pos": [0.0, 7.05, 2.28], "size": [7.9, 0.62, 0.24], "mat": 0},
            {"op": "box", "pos": [0.0, 7.05, -2.38], "size": [7.9, 0.62, 0.24], "mat": 0},
            {"op": "box", "pos": [-3.82, 7.05, -0.05], "size": [0.24, 0.62, 4.6], "mat": 0},
            {"op": "box", "pos": [3.82, 7.05, -0.05], "size": [0.24, 0.62, 4.6], "mat": 0},
        ],
        "anchors": {"lightEmit": [0.0, 2.6, 2.3]},
        "variants": [
            {"name": "jaipur_pink", "partColors": ["#cf7d72", "#ece2d6", "#4f3a32", "#ffe0a3", "#a85c52"]},
            {"name": "terracotta_old", "partColors": ["#bc685c", "#e6d8c8", "#47342c", "#ffd68a", "#964d44"]},
            {"name": "ochre_sandstone", "partColors": ["#cf9c66", "#efe5d4", "#543e30", "#ffe2a8", "#a87444"]},
            {"name": "chuna_rose", "partColors": ["#d99488", "#f2ece2", "#523d36", "#ffdfa0", "#b26c62"]},
        ],
    })

    # 3. handmade_p5w20.heritage.raja_park_shophouse.a — 2-storey Raja Park / Bapu Nagar commercial-residential shophouse (8m x 7.2m x 5.2m)
    write_recipe({
        "id": "handmade_p5w20.heritage.raja_park_shophouse.a",
        "label": "Raja Park Two-Storey Commercial Shophouse with Backlit Fascia",
        "category": "handmade_p5w20",
        "tags": ["building", "shophouse", "commercial", "raja_park", "bapu_nagar", "z25", "exterior", "class:major"],
        "bbox": [8.0, 7.2, 5.44],
        "materials": [
            {"tex": "handmade_p5w20/raja_park_stucco_a", "color": "#e2d6c0", "roughness": 0.82, "metalness": 0.0},
            {"color": "#3d5e58", "roughness": 0.65, "metalness": 0.25},
            {"color": "#2f4e78", "roughness": 0.35, "metalness": 0.1, "emissive": "#4a7ec7", "emissiveIntensity": 1.3},
            {"color": "#fff0c4", "roughness": 0.22, "metalness": 0.0, "emissive": "#ffca6e", "emissiveIntensity": 1.9},
            {"color": "#94887a", "roughness": 0.88, "metalness": 0.0},
        ],
        "parts": [
            {"op": "box", "pos": [0.0, 0.16, 0.0], "size": [8.0, 0.32, 5.2], "mat": 4},
            {"op": "box", "pos": [0.0, 3.42, -0.25], "size": [7.8, 6.20, 4.5], "mat": 0},
            # Ground-floor rolling shop shutter + warm open shopfront
            {"op": "box", "pos": [-2.0, 1.56, 2.02], "size": [3.1, 2.48, 0.10], "mat": 3},
            {"op": "box", "pos": [2.0, 1.56, 2.02], "size": [3.1, 2.48, 0.10], "mat": 1},
            # Backlit shop fascia signboard + metal awning
            {"op": "box", "pos": [0.0, 3.24, 2.18], "size": [7.4, 0.72, 0.22], "mat": 2},
            {"op": "box", "pos": [0.0, 2.86, 2.38], "size": [7.6, 0.10, 0.64], "mat": 1},
            # Upper-floor balcony slab + parapet railing + glowing windows
            {"op": "box", "pos": [0.0, 3.82, 2.26], "size": [7.7, 0.16, 0.68], "mat": 4},
            {"op": "box", "pos": [0.0, 4.38, 2.52], "size": [7.6, 0.96, 0.14], "mat": 0},
            {"op": "box", "pos": [-2.3, 5.12, 2.02], "size": [1.8, 1.42, 0.08], "mat": 3},
            {"op": "box", "pos": [0.0, 5.12, 2.02], "size": [1.5, 1.42, 0.08], "mat": 3},
            {"op": "box", "pos": [2.3, 5.12, 2.02], "size": [1.8, 1.42, 0.08], "mat": 3},
            # Solid roof parapet (flush on top!)
            {"op": "box", "pos": [0.0, 6.60, 0.0], "size": [8.0, 0.18, 5.1], "mat": 4},
            {"op": "box", "pos": [0.0, 6.94, 2.38], "size": [7.9, 0.50, 0.22], "mat": 0},
            {"op": "box", "pos": [0.0, 6.94, -2.38], "size": [7.9, 0.50, 0.22], "mat": 0},
        ],
        "anchors": {"lightEmit": [0.0, 3.24, 2.45]},
        "variants": [
            {"name": "cream_sage", "partColors": ["#e2d6c0", "#3d5e58", "#2f4e78", "#fff0c4", "#94887a"]},
            {"name": "mint_plaster", "partColors": ["#cde0d2", "#35544a", "#8c3a32", "#fff0c4", "#8c847a"]},
            {"name": "warm_ochre", "partColors": ["#e3c89c", "#5e4a38", "#2d6048", "#ffe8b4", "#968674"]},
            {"name": "sand_white", "partColors": ["#ebe5da", "#4a5868", "#a8522e", "#fff2cc", "#8e8880"]},
        ],
    })

    # 4. handmade_p5w20.ground.retaining_wall_6m.a — Aravalli dressed-stone retaining wall for Galtaji slopes
    write_recipe({
        "id": "handmade_p5w20.ground.retaining_wall_6m.a",
        "label": "Aravalli Dressed Stone Retaining Wall 6m",
        "category": "handmade_p5w20",
        "tags": ["ground", "retaining_wall", "slope", "aravalli", "galtaji", "z25", "exterior", "class:structural"],
        "bbox": [6.0, 1.85, 0.72],
        "materials": [
            {"tex": "handmade_p5w20/aravalli_rubble_stone_a", "color": "#9a8a74", "roughness": 0.92, "metalness": 0.0},
            {"tex": "heritage/sandstone_pink_a", "color": "#ba7868", "roughness": 0.86, "metalness": 0.0},
        ],
        "parts": [
            {"op": "box", "pos": [0.0, 0.84, 0.0], "size": [6.0, 1.68, 0.64], "mat": 0},
            {"op": "box", "pos": [0.0, 1.76, 0.0], "size": [6.0, 0.18, 0.72], "mat": 1},
            {"op": "box", "pos": [-2.7, 0.84, 0.30], "size": [0.48, 1.68, 0.12], "mat": 0},
            {"op": "box", "pos": [0.0, 0.84, 0.30], "size": [0.48, 1.68, 0.12], "mat": 0},
            {"op": "box", "pos": [2.7, 0.84, 0.30], "size": [0.48, 1.68, 0.12], "mat": 0},
        ],
        "variants": [
            {"name": "aravalli_ochre", "partColors": ["#9a8a74", "#ba7868"]},
            {"name": "jaipur_pink_trim", "partColors": ["#a48876", "#cc7c70"]},
            {"name": "granite_grey", "partColors": ["#84827e", "#a29688"]},
            {"name": "monsoon_weathered", "partColors": ["#7e7664", "#9e6e5c"]},
        ],
    })

    # 5. handmade_p5w20.ground.kota_plaza_6x6.a — Grounded Kota stone / sandstone plaza apron
    write_recipe({
        "id": "handmade_p5w20.ground.kota_plaza_6x6.a",
        "label": "Kota Stone & Pink Sandstone Courtyard Plaza Slab 6x6m",
        "category": "handmade_p5w20",
        "tags": ["ground", "plaza", "apron", "kota_stone", "courtyard", "z25", "exterior", "class:structural"],
        "bbox": [6.0, 0.14, 6.0],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#c89a86", "roughness": 0.82, "metalness": 0.0},
            {"tex": "handmade_p5w20/aravalli_rubble_stone_a", "color": "#8e9a92", "roughness": 0.78, "metalness": 0.0},
        ],
        "parts": [
            {"op": "box", "pos": [0.0, 0.06, 0.0], "size": [6.0, 0.12, 6.0], "mat": 1},
            {"op": "box", "pos": [0.0, 0.13, -2.86], "size": [6.0, 0.02, 0.28], "mat": 0},
            {"op": "box", "pos": [0.0, 0.13, 2.86], "size": [6.0, 0.02, 0.28], "mat": 0},
            {"op": "box", "pos": [-2.86, 0.13, 0.0], "size": [0.28, 0.02, 5.44], "mat": 0},
            {"op": "box", "pos": [2.86, 0.13, 0.0], "size": [0.28, 0.02, 5.44], "mat": 0},
        ],
        "variants": [
            {"name": "kota_green_border", "partColors": ["#c89a86", "#8e9a92"]},
            {"name": "pink_sandstone", "partColors": ["#b4685c", "#d29282"]},
            {"name": "ochre_courtyard", "partColors": ["#b88456", "#d8be96"]},
            {"name": "slate_temple", "partColors": ["#c67a6c", "#848c8c"]},
        ],
    })


if __name__ == "__main__":
    make_textures()
    make_recipes()
