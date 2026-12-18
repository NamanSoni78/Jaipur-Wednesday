#!/usr/bin/env python3
"""Wave 3 GTA-6 Jaipur Architectural & Street Recipe Overhaul for z25 (handmade_p5w20).
- Generates 2 new authentic Jaipur textures (pink-white chuna bordered plaster + painted shop fascia).
- Upgrades bazaar_arcade_block, jaipur_haveli_facade, raja_park_shophouse, raja_park_plaza_block
  to rich multi-story Jaipur architecture with awnings, jharokhas, signboards, kangura parapets,
  and warm glowing night windows/shopfronts.
- Adds 2 new hero/street recipes:
    * handmade_p5w20.heritage.surajpol_torana_arch.a (grand Pink City ceremonial bazaar gate)
    * handmade_p5w20.street.bazaar_festoon_arch.a (overhead warm 3000K bazaar string lights & bunting)
- Updates public/assets/objects/index.json cleanly.
"""
import json, math, random
from pathlib import Path
from PIL import Image

REPO = Path("/dev/shm/w20")
TEX_DIR = REPO / "public/assets/objects/tex/handmade_p5w20"
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w20"
INDEX_PATH = REPO / "public/assets/objects/index.json"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def make_wave3_textures():
    rng = random.Random(202523)

    # 1. jaipur_pink_bordered_a.png — authentic Jaipur geru terracotta pink with crisp white chuna border lines
    img = Image.new("RGB", (128, 128))
    px = img.load()
    for y in range(128):
        for x in range(128):
            border = (y in (3, 4, 5, 122, 123, 124) or x in (3, 4, 123, 124))
            inner_trim = (y in (10, 11, 116, 117) and 10 <= x <= 117) or (x in (10, 11, 116, 117) and 10 <= y <= 117)
            if border or inner_trim:
                base = (244, 236, 224)
            else:
                base = (204, 114, 94)
            grain = rng.randint(-8, 8) + int(5 * math.sin((x * 0.13 + y * 0.19)))
            px[x, y] = tuple(max(0, min(255, c + grain)) for c in base)
    img.save(TEX_DIR / "jaipur_pink_bordered_a.png")

    # 2. jaipur_shop_signboard_a.png — hand-painted Indian bazaar shop fascia (maroon/saffron + cream-gold border)
    img2 = Image.new("RGB", (128, 128))
    px2 = img2.load()
    for y in range(128):
        for x in range(128):
            if y < 10 or y >= 118 or x < 8 or x >= 120:
                base = (238, 198, 102)  # gold/cream outer border
            elif y < 16 or y >= 112:
                base = (246, 238, 220)  # inner cream pinstripe
            elif 42 <= y <= 86 and ((x // 6) % 2 == 0) and (16 <= x <= 112):
                # stylized Devanagari/sign lettering silhouette bar
                base = (248, 232, 186) if (y in (42, 43, 44) or ((x + y) % 5 != 0)) else (138, 34, 34)
            else:
                base = (146, 36, 36)  # rich Jaipur bazaar maroon
            n = rng.randint(-5, 5)
            px2[x, y] = tuple(max(0, min(255, c + n)) for c in base)
    img2.save(TEX_DIR / "jaipur_shop_signboard_a.png")
    print("Generated 2 Wave-3 textures.")


def box(pos, size, mat, rot=None):
    p = {"op": "box", "pos": pos, "size": size, "mat": mat}
    if rot:
        p["rot"] = rot
    return p


def cyl(pos, r, h, mat, segs=8):
    return {"op": "cyl", "pos": pos, "size": [r, r, h], "mat": mat, "segs": segs}


def sph(pos, r, mat, segs=10):
    return {"op": "sphere", "pos": pos, "size": [r], "mat": mat, "segs": segs}


def save_recipe(rec):
    out = CAT_DIR / f"{rec['id']}.json"
    out.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"Wrote {out.name} ({len(rec['parts'])} parts)")


def build_bazaar_arcade_block():
    # Rich 2-story Jaipur Pink City Bazaar Arcade (8.0m x 8.2m x 6.0m)
    mats = [
        {"tex": "handmade_p5w20/jaipur_pink_bordered_a", "color": "#cc725e", "roughness": 0.85, "metalness": 0.0},  # 0 pink bordered plaster
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#d6886c", "roughness": 0.82, "metalness": 0.0}, # 1 sandstone pillars/jharokha
        {"color": "#7c6c62", "roughness": 0.90, "metalness": 0.0},  # 2 dark stone plinth
        {"color": "#f4ece0", "roughness": 0.78, "metalness": 0.0},  # 3 crisp white Jaipur chuna trim
        {"tex": "handmade_p5w20/jaipur_bazaar_awning_a", "color": "#d86b3a", "roughness": 0.84, "metalness": 0.0},  # 4 striped awning
        {"tex": "handmade_p5w20/jaipur_shop_signboard_a", "color": "#9a2a2a", "roughness": 0.70, "metalness": 0.05}, # 5 shop fascia signboard
        {"color": "#ffcf84", "roughness": 0.40, "metalness": 0.0, "emissive": "#ffb454", "emissiveIntensity": 1.35}, # 6 warm night window/shop glow
        {"color": "#2f2422", "roughness": 0.80, "metalness": 0.10},  # 7 dark recessed shop frame
    ]
    parts = [
        # Ground stone plinth
        box([0, 0.20, 0], [8.0, 0.40, 6.0], 2),
        # Ground-floor core body recessed behind front arcade verandah
        box([0, 1.95, -0.55], [7.8, 3.10, 4.70], 0),
        # 4 Front sandstone arcade pillars + plinth bases + capitals
        box([-3.6, 1.85, 2.55], [0.55, 2.90, 0.55], 1),
        box([-1.2, 1.85, 2.55], [0.55, 2.90, 0.55], 1),
        box([ 1.2, 1.85, 2.55], [0.55, 2.90, 0.55], 1),
        box([ 3.6, 1.85, 2.55], [0.55, 2.90, 0.55], 1),
        # 3 Recessed glowing ground-floor shop bays + dark frames
        box([-2.4, 1.70, 1.85], [1.75, 2.25, 0.16], 7),
        box([-2.4, 1.75, 1.92], [1.50, 1.95, 0.10], 6),
        box([ 0.0, 1.70, 1.85], [1.75, 2.25, 0.16], 7),
        box([ 0.0, 1.75, 1.92], [1.50, 1.95, 0.10], 6),
        box([ 2.4, 1.70, 1.85], [1.75, 2.25, 0.16], 7),
        box([ 2.4, 1.75, 1.92], [1.50, 1.95, 0.10], 6),
        # Front arcade lintel beam + white Jaipur chuna trim band
        box([0, 3.45, 2.55], [8.0, 0.45, 0.70], 1),
        box([0, 3.72, 2.68], [8.0, 0.12, 0.50], 3),
        # Hand-painted Jaipur shop fascia signboard across arcade front
        box([0, 3.42, 2.94], [6.6, 0.52, 0.10], 5),
        # Striped canvas bazaar awnings sloping forward over footpath
        box([-2.4, 2.75, 2.88], [2.10, 0.12, 0.72], 4, [0.32, 0, 0]),
        box([ 0.0, 2.75, 2.88], [2.10, 0.12, 0.72], 4, [0.32, 0, 0]),
        box([ 2.4, 2.75, 2.88], [2.10, 0.12, 0.72], 4, [0.32, 0, 0]),
        # Upper-floor pink-bordered facade
        box([0, 5.45, 0.05], [7.9, 3.30, 5.60], 0),
        # Projecting stone chhajja eave above ground floor & upper cornice
        box([0, 3.85, 2.92], [8.0, 0.14, 0.42], 1, [0.22, 0, 0]),
        box([0, 7.12, 2.92], [8.0, 0.18, 0.46], 1, [0.18, 0, 0]),
        box([0, 7.28, 2.82], [8.0, 0.12, 0.22], 3),
        # 3 Upper-floor carved jharokha windows (warm night glow + sandstone frames + sills)
        box([-2.4, 5.40, 2.88], [1.25, 1.55, 0.24], 1),
        box([-2.4, 5.42, 2.98], [0.85, 1.15, 0.10], 6),
        box([ 0.0, 5.45, 2.94], [1.55, 1.75, 0.34], 1),  # central projecting jharokha bay
        box([ 0.0, 5.48, 3.08], [1.05, 1.25, 0.10], 6),
        box([ 2.4, 5.40, 2.88], [1.25, 1.55, 0.24], 1),
        box([ 2.4, 5.42, 2.98], [0.85, 1.15, 0.10], 6),
        # Rooftop parapet + crenellated kangura merlons + twin corner finial turrets
        box([0, 7.55, 2.72], [7.9, 0.45, 0.28], 0),
        box([0, 7.82, 2.72], [7.9, 0.10, 0.30], 3),
        box([-3.6, 7.92, 2.72], [0.55, 0.55, 0.55], 1),
        box([ 3.6, 7.92, 2.72], [0.55, 0.55, 0.55], 1),
        box([-1.8, 7.90, 2.72], [0.65, 0.35, 0.26], 3),
        box([ 0.0, 7.95, 2.72], [0.85, 0.42, 0.28], 3),
        box([ 1.8, 7.90, 2.72], [0.65, 0.35, 0.26], 3),
    ]
    lod1 = [
        box([0, 0.20, 0], [8.0, 0.40, 6.0], 2),
        box([0, 3.75, 0], [7.9, 6.90, 5.70], 0),
        box([0, 3.42, 2.94], [6.6, 0.52, 0.10], 5),
        box([0, 2.75, 2.88], [7.2, 0.14, 0.72], 4, [0.30, 0, 0]),
        box([0, 7.28, 2.82], [8.0, 0.16, 0.30], 3),
        box([0, 5.45, 2.92], [5.8, 1.25, 0.12], 6),
    ]
    lod2 = [
        box([0, 3.85, 0], [8.0, 7.70, 5.90], 0),
        box([0, 7.65, 2.80], [8.0, 0.25, 0.35], 3),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.bazaar_arcade_block.a",
        "label": "Jaipur Pink City Two-Storey Bazaar Arcade Block",
        "category": "handmade_p5w20",
        "tags": ["building", "bazaar", "arcade", "heritage", "jaipur_pink", "z25", "exterior", "class:hero"],
        "bbox": [8.0, 8.2, 6.5],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "terracotta_pink", "partColors": ["#cc725e", "#d6886c", "#7c6c62", "#f4ece0", "#d86b3a", "#9a2a2a", "#ffcf84", "#2f2422"]},
            {"name": "ochre_sandstone", "partColors": ["#d49660", "#dfa874", "#867668", "#f6efe0", "#cc7434", "#8e2c26", "#ffd88e", "#342824"]},
            {"name": "weathered_rose",  "partColors": ["#b8685c", "#c87b6d", "#746860", "#ece4d8", "#c25842", "#7e2628", "#ffc67a", "#2c2220"]},
            {"name": "festival_pink",   "partColors": ["#da7d6e", "#e29080", "#88766e", "#f8f2e8", "#e2683a", "#a82e2e", "#ffd88a", "#302422"]},
        ],
    })


def build_jaipur_haveli_facade():
    # 3-Story Pink City Haveli with projecting jharokha & rooftop chhatri (8.0m x 10.6m x 5.4m)
    mats = [
        {"tex": "handmade_p5w20/jaipur_pink_bordered_a", "color": "#c8705c", "roughness": 0.85, "metalness": 0.0},  # 0 pink bordered facade
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#d88a6e", "roughness": 0.82, "metalness": 0.0}, # 1 carved sandstone
        {"color": "#7a6b60", "roughness": 0.90, "metalness": 0.0},  # 2 stone plinth
        {"color": "#f4ece0", "roughness": 0.78, "metalness": 0.0},  # 3 white chuna trim
        {"color": "#ffcf86", "roughness": 0.40, "metalness": 0.0, "emissive": "#ffb454", "emissiveIntensity": 1.35}, # 4 warm night windows
        {"color": "#3d2820", "roughness": 0.75, "metalness": 0.05},  # 5 carved wooden doorway
        {"color": "#eee4d4", "roughness": 0.70, "metalness": 0.0},  # 6 chhatri dome
    ]
    parts = [
        box([0, 0.25, 0], [8.0, 0.50, 5.4], 2),
        # Main 3-story haveli body
        box([0, 4.75, -0.10], [7.8, 8.50, 5.00], 0),
        # White Jaipur chuna floor stringcourses
        box([0, 3.20, 2.44], [7.9, 0.14, 0.16], 3),
        box([0, 6.20, 2.44], [7.9, 0.14, 0.16], 3),
        box([0, 9.02, 2.44], [7.9, 0.16, 0.22], 3),
        # Ground-floor carved haveli gate + flanking stone pilasters
        box([0, 1.75, 2.46], [2.10, 2.50, 0.22], 1),
        box([0, 1.65, 2.54], [1.55, 2.20, 0.14], 5),
        box([-2.5, 1.85, 2.46], [1.10, 1.40, 0.16], 1),
        box([-2.5, 1.85, 2.52], [0.75, 1.05, 0.10], 4),
        box([ 2.5, 1.85, 2.46], [1.10, 1.40, 0.16], 1),
        box([ 2.5, 1.85, 2.52], [0.75, 1.05, 0.10], 4),
        # 2nd-floor projecting carved sandstone jharokha bay + chhajja
        box([0, 4.75, 2.66], [2.40, 2.10, 0.62], 1),
        box([0, 4.80, 2.94], [1.70, 1.35, 0.12], 4),
        box([0, 5.90, 2.86], [2.60, 0.14, 0.56], 1, [0.20, 0, 0]),
        box([-2.6, 4.75, 2.48], [1.20, 1.50, 0.20], 1),
        box([-2.6, 4.75, 2.56], [0.82, 1.10, 0.10], 4),
        box([ 2.6, 4.75, 2.48], [1.20, 1.50, 0.20], 1),
        box([ 2.6, 4.75, 2.56], [0.82, 1.10, 0.10], 4),
        # 3rd-floor arched windows + upper chhajja cornice
        box([-2.2, 7.60, 2.48], [1.30, 1.55, 0.20], 1),
        box([-2.2, 7.60, 2.56], [0.90, 1.15, 0.10], 4),
        box([ 0.0, 7.60, 2.48], [1.50, 1.65, 0.22], 1),
        box([ 0.0, 7.60, 2.58], [1.05, 1.25, 0.10], 4),
        box([ 2.2, 7.60, 2.48], [1.30, 1.55, 0.20], 1),
        box([ 2.2, 7.60, 2.56], [0.90, 1.15, 0.10], 4),
        box([0, 8.85, 2.64], [8.0, 0.16, 0.44], 1, [0.20, 0, 0]),
        # Rooftop parapet + 4-pillar sandstone mini-chhatri on terrace
        box([0, 9.30, 2.38], [7.8, 0.45, 0.24], 0),
        box([0, 9.15, 0.40], [2.2, 0.22, 2.2], 1),
        box([-0.80, 9.75, -0.40], [0.22, 1.05, 0.22], 1),
        box([ 0.80, 9.75, -0.40], [0.22, 1.05, 0.22], 1),
        box([-0.80, 9.75,  1.20], [0.22, 1.05, 0.22], 1),
        box([ 0.80, 9.75,  1.20], [0.22, 1.05, 0.22], 1),
        box([0, 10.30, 0.40], [2.1, 0.18, 2.1], 3),
        box([0, 10.48, 0.40], [1.35, 0.24, 1.35], 6),
    ]
    lod1 = [
        box([0, 4.60, 0], [7.9, 9.20, 5.20], 0),
        box([0, 4.75, 2.66], [2.40, 2.10, 0.62], 1),
        box([0, 9.02, 2.44], [7.9, 0.20, 0.26], 3),
        box([0, 9.85, 0.40], [1.9, 1.30, 1.9], 1),
    ]
    lod2 = [
        box([0, 4.65, 0], [8.0, 9.30, 5.30], 0),
        box([0, 9.75, 0.40], [1.9, 1.10, 1.9], 6),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.jaipur_haveli_facade.a",
        "label": "Jaipur Three-Storey Pink City Haveli Facade",
        "category": "handmade_p5w20",
        "tags": ["building", "haveli", "heritage", "jaipur_pink", "z25", "exterior", "class:hero"],
        "bbox": [8.0, 10.6, 6.4],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "terracotta_pink", "partColors": ["#c8705c", "#d88a6e", "#7a6b60", "#f4ece0", "#ffcf86", "#3d2820", "#eee4d4"]},
            {"name": "sandstone_ochre", "partColors": ["#d09260", "#dfa874", "#827266", "#f6efe0", "#ffd88e", "#442c22", "#f2ead8"]},
            {"name": "weathered_rose",  "partColors": ["#b4665a", "#c4786a", "#72665e", "#ece4d8", "#ffc478", "#36221c", "#e6ddd0"]},
        ],
    })


def build_raja_park_shophouse():
    # Modern Jaipur Raja Park / Govind Marg 2-story commercial shophouse (7.2m x 7.4m x 5.2m)
    mats = [
        {"tex": "handmade_p5w20/raja_park_stucco_a", "color": "#e6dcc8", "roughness": 0.84, "metalness": 0.0},   # 0 cream stucco
        {"color": "#c9765e", "roughness": 0.82, "metalness": 0.0},  # 1 terracotta accent band
        {"color": "#1e5a6e", "roughness": 0.65, "metalness": 0.08}, # 2 modern commercial signboard teal
        {"color": "#ffda92", "roughness": 0.35, "metalness": 0.05, "emissive": "#ffbc5e", "emissiveIntensity": 1.30}, # 3 warm glowing storefront/windows
        {"color": "#2b3238", "roughness": 0.60, "metalness": 0.35}, # 4 dark iron balcony railing & frames
        {"color": "#807a72", "roughness": 0.88, "metalness": 0.0},  # 5 concrete plinth
    ]
    parts = [
        box([0, 0.18, 0], [7.2, 0.36, 5.2], 5),
        box([0, 3.65, -0.15], [7.0, 6.60, 4.70], 0),
        # Ground-floor recessed glass shopfront + warm interior glow + dark mullions
        box([0, 1.60, 2.22], [6.2, 2.40, 0.16], 4),
        box([-1.55, 1.60, 2.28], [2.65, 2.05, 0.10], 3),
        box([ 1.55, 1.60, 2.28], [2.65, 2.05, 0.10], 3),
        # Bold commercial fascia signboard + projecting sunshade
        box([0, 3.15, 2.38], [6.8, 0.68, 0.24], 2),
        box([0, 3.56, 2.52], [7.1, 0.16, 0.56], 1),
        # Upper balcony slab + iron railing + terracotta accent piers
        box([0, 3.68, 2.56], [6.8, 0.16, 0.68], 0),
        box([0, 4.22, 2.86], [6.7, 0.08, 0.06], 4),
        box([-3.3, 3.96, 2.86], [0.06, 0.56, 0.06], 4),
        box([ 0.0, 3.96, 2.86], [0.06, 0.56, 0.06], 4),
        box([ 3.3, 3.96, 2.86], [0.06, 0.56, 0.06], 4),
        box([-3.35, 5.25, 2.26], [0.55, 3.10, 0.26], 1),
        box([ 3.35, 5.25, 2.26], [0.55, 3.10, 0.26], 1),
        # Upper glowing windows
        box([-1.50, 5.30, 2.24], [1.95, 1.45, 0.14], 4),
        box([-1.50, 5.30, 2.29], [1.70, 1.20, 0.08], 3),
        box([ 1.50, 5.30, 2.24], [1.95, 1.45, 0.14], 4),
        box([ 1.50, 5.30, 2.29], [1.70, 1.20, 0.08], 3),
        # Rooftop parapet & terracotta coping
        box([0, 7.12, 2.18], [7.1, 0.42, 0.28], 1),
        box([0, 7.36, 2.18], [7.2, 0.10, 0.34], 0),
    ]
    lod1 = [
        box([0, 3.65, 0], [7.1, 7.20, 5.00], 0),
        box([0, 3.15, 2.42], [6.8, 0.68, 0.24], 2),
        box([0, 7.18, 2.18], [7.1, 0.42, 0.30], 1),
    ]
    lod2 = [box([0, 3.70, 0], [7.2, 7.40, 5.10], 0)]
    save_recipe({
        "id": "handmade_p5w20.heritage.raja_park_shophouse.a",
        "label": "Raja Park Two-Storey Commercial Shophouse",
        "category": "handmade_p5w20",
        "tags": ["building", "commercial", "shophouse", "raja_park", "z25", "exterior", "class:hero"],
        "bbox": [7.4, 7.4, 5.9],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "cream_teal",      "partColors": ["#e6dcc8", "#c9765e", "#1e5a6e", "#ffda92", "#2b3238", "#807a72"]},
            {"name": "warm_ochre",      "partColors": ["#ead6b2", "#b8644c", "#8e2d2d", "#ffd484", "#2c2a28", "#7e766e"]},
            {"name": "sage_modern",     "partColors": ["#dce2d6", "#c47a5e", "#2b4d6e", "#ffe0a0", "#283036", "#7a7a78"]},
            {"name": "terracotta_gold", "partColors": ["#e2cfc0", "#cf6e52", "#c87a24", "#ffd688", "#2a2826", "#827870"]},
        ],
    })


def build_raja_park_plaza_block():
    # 3-Story Raja Park / Bapu Nagar modern commercial plaza (10.0m x 10.2m x 6.0m)
    mats = [
        {"tex": "handmade_p5w20/raja_park_stucco_a", "color": "#e4dac6", "roughness": 0.84, "metalness": 0.0},
        {"color": "#c6725a", "roughness": 0.82, "metalness": 0.0},
        {"color": "#7c262a", "roughness": 0.65, "metalness": 0.08},
        {"color": "#ffd88e", "roughness": 0.35, "metalness": 0.05, "emissive": "#ffba58", "emissiveIntensity": 1.30},
        {"color": "#2a3036", "roughness": 0.58, "metalness": 0.35},
        {"color": "#7e7870", "roughness": 0.88, "metalness": 0.0},
    ]
    parts = [
        box([0, 0.20, 0], [10.0, 0.40, 6.0], 5),
        box([0, 5.05, -0.15], [9.8, 9.40, 5.50], 0),
        # Ground-floor showroom glass bays
        box([0, 1.75, 2.62], [8.8, 2.60, 0.16], 4),
        box([-2.8, 1.75, 2.68], [2.4, 2.20, 0.10], 3),
        box([ 0.0, 1.75, 2.68], [2.4, 2.20, 0.10], 3),
        box([ 2.8, 1.75, 2.68], [2.4, 2.20, 0.10], 3),
        # Commercial fascia band + chhajja
        box([0, 3.40, 2.74], [9.4, 0.72, 0.24], 2),
        box([0, 3.84, 2.86], [9.8, 0.16, 0.52], 1),
        # 2nd & 3rd floor vertical terracotta fins + glowing window ribbons
        box([-4.6, 6.75, 2.68], [0.65, 5.80, 0.28], 1),
        box([ 0.0, 6.75, 2.68], [0.65, 5.80, 0.28], 1),
        box([ 4.6, 6.75, 2.68], [0.65, 5.80, 0.28], 1),
        box([-2.3, 5.35, 2.64], [3.4, 1.50, 0.16], 4),
        box([-2.3, 5.35, 2.70], [3.1, 1.25, 0.08], 3),
        box([ 2.3, 5.35, 2.64], [3.4, 1.50, 0.16], 4),
        box([ 2.3, 5.35, 2.70], [3.1, 1.25, 0.08], 3),
        box([-2.3, 8.05, 2.64], [3.4, 1.50, 0.16], 4),
        box([-2.3, 8.05, 2.70], [3.1, 1.25, 0.08], 3),
        box([ 2.3, 8.05, 2.64], [3.4, 1.50, 0.16], 4),
        box([ 2.3, 8.05, 2.70], [3.1, 1.25, 0.08], 3),
        # Rooftop parapet & cornice
        box([0, 9.92, 2.58], [9.9, 0.48, 0.30], 1),
    ]
    lod1 = [
        box([0, 5.00, 0], [9.9, 9.80, 5.70], 0),
        box([0, 3.40, 2.76], [9.4, 0.72, 0.24], 2),
        box([0, 9.92, 2.58], [9.9, 0.48, 0.30], 1),
    ]
    lod2 = [box([0, 5.10, 0], [10.0, 10.2, 5.90], 0)]
    save_recipe({
        "id": "handmade_p5w20.heritage.raja_park_plaza_block.a",
        "label": "Raja Park Three-Storey Commercial Plaza Block",
        "category": "handmade_p5w20",
        "tags": ["building", "commercial", "plaza", "raja_park", "z25", "exterior", "class:hero"],
        "bbox": [10.0, 10.2, 6.4],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "cream_maroon", "partColors": ["#e4dac6", "#c6725a", "#7c262a", "#ffd88e", "#2a3036", "#7e7870"]},
            {"name": "sand_navy",    "partColors": ["#e8d8be", "#be6e52", "#1f4868", "#ffe09a", "#262c32", "#7a746c"]},
            {"name": "ivory_ochre",  "partColors": ["#ece4d6", "#cc824e", "#b86820", "#ffd480", "#2c2824", "#827a72"]},
        ],
    })


def build_surajpol_torana_arch():
    # NEW HERO: Grand Jaipur Pink City Ceremonial Bazaar Gateway spanning 14m (clear 8.8m x 5.6m carriageway)
    mats = [
        {"tex": "handmade_p5w20/jaipur_pink_bordered_a", "color": "#cc705c", "roughness": 0.84, "metalness": 0.0},  # 0 pink bordered masonry
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#d88a6e", "roughness": 0.80, "metalness": 0.0}, # 1 carved sandstone
        {"color": "#7c6b60", "roughness": 0.90, "metalness": 0.0},  # 2 stone plinth
        {"color": "#f6eee2", "roughness": 0.76, "metalness": 0.0},  # 3 crisp white chuna trim & dome
        {"color": "#ffe09c", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffbe58", "emissiveIntensity": 1.80}, # 4 warm hanging lantern glow
    ]
    parts = [
        # Twin grounded sandstone bastions (outer span x=-7..+7, clear inner carriageway x=-4.4..+4.4)
        box([-5.7, 0.25, 0], [2.6, 0.50, 3.2], 2),
        box([ 5.7, 0.25, 0], [2.6, 0.50, 3.2], 2),
        box([-5.7, 4.10, 0], [2.4, 7.20, 2.8], 0),
        box([ 5.7, 4.10, 0], [2.4, 7.20, 2.8], 0),
        # White chuna horizontal trim bands on bastions
        box([-5.7, 3.60, 0], [2.5, 0.14, 2.9], 3),
        box([ 5.7, 3.60, 0], [2.5, 0.14, 2.9], 3),
        # Stepped Jaipur corbel arch haunches + upper bridge span (y=5.6..7.8)
        box([-4.2, 5.20, 0], [0.85, 0.90, 2.4], 1),
        box([ 4.2, 5.20, 0], [0.85, 0.90, 2.4], 1),
        box([0, 6.75, 0], [10.4, 2.10, 2.6], 0),
        box([0, 5.72, 0], [9.2, 0.16, 2.7], 3),
        box([0, 7.75, 0], [14.0, 0.22, 3.1], 1),
        box([0, 7.92, 0], [14.0, 0.12, 3.0], 3),
        # Twin hanging warm lanterns under arch
        box([-3.6, 5.35, 0], [0.30, 0.55, 0.30], 4),
        box([ 3.6, 5.35, 0], [0.30, 0.55, 0.30], 4),
        # 3 Rooftop 4-pillar chhatris (center + twin bastions) — SOLID box pillars!
        # Center chhatri (x=0)
        box([-0.75, 8.45, -0.75], [0.22, 0.95, 0.22], 1),
        box([ 0.75, 8.45, -0.75], [0.22, 0.95, 0.22], 1),
        box([-0.75, 8.45,  0.75], [0.22, 0.95, 0.22], 1),
        box([ 0.75, 8.45,  0.75], [0.22, 0.95, 0.22], 1),
        box([0, 9.00, 0], [2.0, 0.18, 2.0], 1),
        box([0, 9.28, 0], [1.4, 0.42, 1.4], 3),
        box([0, 9.52, 0], [0.6, 0.16, 0.6], 1),
        # Left bastion chhatri (x=-5.7)
        box([-6.3, 8.40, -0.6], [0.20, 0.85, 0.20], 1),
        box([-5.1, 8.40, -0.6], [0.20, 0.85, 0.20], 1),
        box([-6.3, 8.40,  0.6], [0.20, 0.85, 0.20], 1),
        box([-5.1, 8.40,  0.6], [0.20, 0.85, 0.20], 1),
        box([-5.7, 8.90, 0], [1.65, 0.16, 1.65], 1),
        box([-5.7, 9.16, 0], [1.10, 0.36, 1.10], 3),
        # Right bastion chhatri (x=+5.7)
        box([ 5.1, 8.40, -0.6], [0.20, 0.85, 0.20], 1),
        box([ 6.3, 8.40, -0.6], [0.20, 0.85, 0.20], 1),
        box([ 5.1, 8.40,  0.6], [0.20, 0.85, 0.20], 1),
        box([ 6.3, 8.40,  0.6], [0.20, 0.85, 0.20], 1),
        box([ 5.7, 8.90, 0], [1.65, 0.16, 1.65], 1),
        box([ 5.7, 9.16, 0], [1.10, 0.36, 1.10], 3),
    ]
    lod1 = [
        box([-5.7, 3.90, 0], [2.5, 7.80, 3.0], 0),
        box([ 5.7, 3.90, 0], [2.5, 7.80, 3.0], 0),
        box([0, 6.80, 0], [10.4, 2.20, 2.7], 0),
        box([0, 7.90, 0], [14.0, 0.22, 3.0], 3),
        box([0, 8.80, 0], [1.8, 1.40, 1.8], 3),
    ]
    lod2 = [
        box([-5.7, 3.90, 0], [2.6, 7.80, 3.0], 0),
        box([ 5.7, 3.90, 0], [2.6, 7.80, 3.0], 0),
        box([0, 6.85, 0], [10.4, 2.20, 2.8], 0),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.surajpol_torana_arch.a",
        "label": "Jaipur Pink City Ceremonial Bazaar Torana Arch",
        "category": "handmade_p5w20",
        "tags": ["landmark", "gate", "torana", "heritage", "jaipur_pink", "z25", "exterior", "class:hero"],
        "bbox": [14.0, 9.6, 3.2],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "terracotta_pink", "partColors": ["#cc705c", "#d88a6e", "#7c6b60", "#f6eee2", "#ffe09c"]},
            {"name": "royal_sandstone", "partColors": ["#d49260", "#dfa874", "#827266", "#f8f2e4", "#ffe4a4"]},
        ],
    })


def build_bazaar_festoon_arch():
    # NEW STREET: Overhead Jaipur bazaar festival string-light & saffron/pink bunting span (10.0m x 5.4m x 0.8m)
    mats = [
        {"color": "#c8705c", "roughness": 0.82, "metalness": 0.0},  # 0 terracotta sandstone pole
        {"color": "#7a6a60", "roughness": 0.88, "metalness": 0.0},  # 1 stone plinth
        {"color": "#e88a2a", "roughness": 0.78, "metalness": 0.0},  # 2 saffron bunting pennant
        {"color": "#df5278", "roughness": 0.78, "metalness": 0.0},  # 3 pink marigold/festive pennant
        {"color": "#ffe296", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffc052", "emissiveIntensity": 2.20}, # 4 warm 3000K fairy bulb
    ]
    parts = [
        # Left & right grounded sandstone poles (x=-4.8, +4.8)
        box([-4.8, 0.25, 0], [0.46, 0.50, 0.46], 1),
        box([ 4.8, 0.25, 0], [0.46, 0.50, 0.46], 1),
        box([-4.8, 2.85, 0], [0.22, 4.70, 0.22], 0),
        box([ 4.8, 2.85, 0], [0.22, 4.70, 0.22], 0),
        # Overhead cable bar + saffron/pink pennants + warm 3000K fairy-light bulbs
        box([0, 5.10, 0], [9.6, 0.06, 0.06], 1),
        box([-3.6, 4.88, 0], [0.55, 0.36, 0.06], 2),
        box([-2.4, 4.82, 0], [0.55, 0.36, 0.06], 3),
        box([-1.2, 4.78, 0], [0.55, 0.36, 0.06], 2),
        box([ 0.0, 4.76, 0], [0.55, 0.36, 0.06], 3),
        box([ 1.2, 4.78, 0], [0.55, 0.36, 0.06], 2),
        box([ 2.4, 4.82, 0], [0.55, 0.36, 0.06], 3),
        box([ 3.6, 4.88, 0], [0.55, 0.36, 0.06], 2),
        box([-3.0, 5.02, 0], [0.18, 0.18, 0.18], 4),
        box([-1.8, 4.98, 0], [0.18, 0.18, 0.18], 4),
        box([-0.6, 4.96, 0], [0.18, 0.18, 0.18], 4),
        box([ 0.6, 4.96, 0], [0.18, 0.18, 0.18], 4),
        box([ 1.8, 4.98, 0], [0.18, 0.18, 0.18], 4),
        box([ 3.0, 5.02, 0], [0.18, 0.18, 0.18], 4),
    ]
    lod1 = [
        box([-4.8, 2.65, 0], [0.24, 5.20, 0.24], 0),
        box([ 4.8, 2.65, 0], [0.24, 5.20, 0.24], 0),
        box([0, 4.95, 0], [9.6, 0.28, 0.12], 4),
    ]
    lod2 = [
        box([-4.8, 2.65, 0], [0.26, 5.20, 0.26], 0),
        box([ 4.8, 2.65, 0], [0.26, 5.20, 0.26], 0),
        box([0, 4.95, 0], [9.6, 0.24, 0.12], 2),
    ]
    save_recipe({
        "id": "handmade_p5w20.street.bazaar_festoon_arch.a",
        "label": "Jaipur Bazaar Overhead Festival String-Light & Bunting Arch",
        "category": "handmade_p5w20",
        "tags": ["street", "lighting", "festoon", "bazaar", "z25", "exterior", "class:default"],
        "bbox": [10.2, 5.4, 0.8],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": [
            {"name": "diwali_saffron", "partColors": ["#c8705c", "#7a6a60", "#e88a2a", "#df5278", "#ffe296"]},
            {"name": "marigold_gold",  "partColors": ["#d48868", "#827266", "#f0a424", "#e46828", "#ffea9e"]},
        ],
    })


def update_index():
    idx = json.loads(INDEX_PATH.read_text())
    objs = idx["objects"]
    for fp in sorted(CAT_DIR.glob("*.json")):
        rec = json.loads(fp.read_text())
        objs[rec["id"]] = {
            "path": f"catalog/handmade_p5w20/{fp.name}",
            "category": rec["category"],
            "label": rec["label"],
            "tags": rec["tags"],
            "bbox": rec["bbox"],
            "variants": [v["name"] for v in rec.get("variants", [])],
        }
    idx["count"] = len(objs)
    INDEX_PATH.write_text(json.dumps(idx, separators=(",", ":")) + "\n")
    print(f"Updated index.json -> {len(objs)} objects.")


if __name__ == "__main__":
    make_wave3_textures()
    build_bazaar_arcade_block()
    build_jaipur_haveli_facade()
    build_raja_park_shophouse()
    build_raja_park_plaza_block()
    build_surajpol_torana_arch()
    build_bazaar_festoon_arch()
    update_index()
