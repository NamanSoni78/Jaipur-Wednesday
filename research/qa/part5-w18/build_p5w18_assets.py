#!/usr/bin/env python3
"""Build 10 high-craft handmade_p5w18 Jaipur Pink City recipes (PART1-OBJECT-SPEC v1.0)
and 5 luminous 64x64 textures (true color="#FFFFFF" so Three.js never dark-multiplies)."""
import glob
import json
import math
import os
import random
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
TEX_DIR = os.path.join(ROOT, "public/assets/objects/tex/handmade_p5w18")
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w18")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(CAT_DIR, exist_ok=True)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def gen_textures():
    rng = random.Random(18023)
    N = 64  # 64x64 passes qa_textures.py with 0 errors and 0 warnings

    # 1. Authentic Jaipur Terracotta-Salmon Pink lime plaster (#D88B77) + crisp lime-white Rajasthani stencil bands
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            wave = math.sin(x * 0.25) * 5 + math.cos(y * 0.31) * 5 + math.sin((x + y) * 0.14) * 5
            n = rng.randint(-9, 9)
            # Crisp lime-white horizontal stencil bands near top/bottom + delicate geometric scallop dots
            if y in (2, 3, 4, 59, 60, 61):
                r, g, b = 246 + n // 3, 238 + n // 3, 226 + n // 3
            elif (y in (7, 56)) and ((x // 4) % 2 == 0):
                r, g, b = 242 + n // 3, 232 + n // 3, 218 + n // 3
            elif y == 32 and (x % 8) in (2, 3, 4):
                r, g, b = 240 + n // 3, 228 + n // 3, 214 + n // 3
            else:
                r = 218 + wave + n
                g = 140 + wave * 0.7 + n * 0.7
                b = 120 + wave * 0.6 + n * 0.6
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "jaipur_pink_plaster.png"), optimize=True)

    # 2. Warm golden-buff Dholpur sandstone ashlar (Albert Hall Museum)
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        row = y // 8
        mortar_y = (y % 8) == 0
        for x in range(N):
            off = (row % 2) * 8
            mortar_x = ((x + off) % 16) == 0
            n = rng.randint(-8, 8)
            block_tint = ((row * 7 + (x + off) // 16 * 13) % 15) - 7
            if mortar_y or mortar_x:
                r, g, b = 186 + n, 168 + n, 138 + n
            else:
                r = 234 + block_tint + n
                g = 212 + block_tint + n
                b = 172 + block_tint + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "dholpur_sandstone.png"), optimize=True)

    # 3. Kota stone & buff sandstone heritage chowk paving
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            gx, gy = x % 16, y % 16
            grout = gx in (0, 15) or gy in (0, 15)
            tx, ty = x // 16, y // 16
            n = rng.randint(-9, 9)
            if grout:
                r, g, b = 104 + n, 98 + n, 92 + n
            elif (tx + ty) % 2 == 0:
                r, g, b = 156 + n, 162 + n, 158 + n
            else:
                r, g, b = 196 + n, 154 + n, 132 + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "kota_plaza_paving.png"), optimize=True)

    # 4. Authentic Jaipur uniform heritage bazaar signboard (terracotta pink ground + crisp white border & lettering)
    img = Image.new("RGB", (N, N), (196, 108, 92))
    draw = ImageDraw.Draw(img)
    draw.rectangle([1, 1, N - 2, N - 2], outline=(248, 242, 232), width=2)
    draw.rectangle([5, 5, N - 6, N - 6], outline=(242, 212, 148), width=1)
    # Bold white Devanagari/merchant header bar & strokes
    for yy in (16, 34, 48):
        draw.line([(10, yy), (54, yy)], fill=(250, 246, 238), width=2)
        for xx in range(11, 53, 5):
            h = rng.randint(4, 8)
            draw.rectangle([xx, yy, xx + 2, yy + h], fill=(248, 242, 230))
    px = img.load()
    for y in range(N):
        for x in range(N):
            r, g, b = px[x, y]
            n = rng.randint(-6, 6)
            px[x, y] = (clamp(r + n), clamp(g + n), clamp(b + n))
    img.save(os.path.join(TEX_DIR, "bazaar_sign_fascia.png"), optimize=True)

    # 5. Warm Karauli/Agra red sandstone dressed plinth masonry
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        row = y // 8
        my = (y % 8) == 0
        for x in range(N):
            off = (row % 2) * 7
            mx = ((x + off) % 14) == 0
            n = rng.randint(-9, 9)
            t = ((row * 11 + (x + off) // 14 * 17) % 18) - 9
            if my or mx:
                r, g, b = 152 + n, 114 + n, 98 + n
            else:
                r = 198 + t + n
                g = 122 + t // 2 + n
                b = 98 + t // 2 + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "red_sandstone_masonry.png"), optimize=True)


def write_recipe(obj):
    path = os.path.join(CAT_DIR, f"{obj['id']}.json")
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def build_recipes():
    for old in glob.glob(os.path.join(CAT_DIR, "*.json")):
        os.remove(old)

    # 1. Albert Hall Museum Pavilion (hero — Indo-Saracenic detail on ALL 4 SIDES!)
    write_recipe({
        "id": "handmade_p5w18.landmark.albert_hall_pavilion.a",
        "label": "Albert Hall Indo-Saracenic Pavilion",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:hero", "landmark", "jaipur", "albert_hall", "indo_saracenic"],
        "bbox": [36.0, 22.0, 28.0],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/dholpur_sandstone"},
            {"color": "#FFFFFF", "roughness": 0.84, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#F7F2E8", "roughness": 0.48},
            {"color": "#D4A64A", "roughness": 0.32, "metalness": 0.72},
            {"color": "#FFE6B3", "roughness": 0.22, "emissive": "#FFAE42", "emissiveIntensity": 2.6},
            {"color": "#3A2C24", "roughness": 0.8},
        ],
        "parts": [
            # Grand dressed red-sandstone terrace plinth + front ceremonial steps
            {"op": "box", "mat": 1, "pos": [0, 1.0, 0], "size": [35.6, 2.0, 22.0]},
            {"op": "box", "mat": 2, "pos": [0, 2.08, 0], "size": [35.8, 0.2, 22.2]},
            {"op": "box", "mat": 0, "pos": [0, 1.8, 11.8], "size": [13.0, 0.55, 2.2]},
            {"op": "box", "mat": 0, "pos": [0, 1.15, 12.9], "size": [15.0, 0.65, 1.8]},
            # Central hall + east & west wings (Dholpur buff sandstone)
            {"op": "box", "mat": 0, "pos": [0, 6.4, 0], "size": [18.0, 8.8, 15.0]},
            {"op": "box", "mat": 0, "pos": [-12.8, 5.4, 0], "size": [8.8, 6.8, 13.0]},
            {"op": "box", "mat": 0, "pos": [12.8, 5.4, 0], "size": [8.8, 6.8, 13.0]},
            # Warm glowing arched museum galleries on ALL 4 FACADES (N, S, E, W!)
            {"op": "box", "mat": 4, "pos": [0, 5.5, 7.62], "size": [13.6, 3.8, 0.25]},
            {"op": "box", "mat": 4, "pos": [-12.8, 4.8, 6.62], "size": [6.4, 2.9, 0.25]},
            {"op": "box", "mat": 4, "pos": [12.8, 4.8, 6.62], "size": [6.4, 2.9, 0.25]},
            {"op": "box", "mat": 4, "pos": [0, 5.5, -7.62], "size": [13.6, 3.8, 0.25]},
            {"op": "box", "mat": 4, "pos": [-12.8, 4.8, -6.62], "size": [6.4, 2.9, 0.25]},
            {"op": "box", "mat": 4, "pos": [12.8, 4.8, -6.62], "size": [6.4, 2.9, 0.25]},
            # East (+X) and West (-X) wing arched windows + pilasters so side views shine!
            {"op": "box", "mat": 4, "pos": [17.3, 4.9, 0], "size": [0.25, 3.2, 8.6]},
            {"op": "box", "mat": 4, "pos": [-17.3, 4.9, 0], "size": [0.25, 3.2, 8.6]},
            {"op": "box", "mat": 2, "pos": [17.4, 5.2, -3.2], "size": [0.45, 6.2, 0.7]},
            {"op": "box", "mat": 2, "pos": [17.4, 5.2, 0.0], "size": [0.45, 6.2, 0.7]},
            {"op": "box", "mat": 2, "pos": [17.4, 5.2, 3.2], "size": [0.45, 6.2, 0.7]},
            {"op": "box", "mat": 2, "pos": [-17.4, 5.2, -3.2], "size": [0.45, 6.2, 0.7]},
            {"op": "box", "mat": 2, "pos": [-17.4, 5.2, 0.0], "size": [0.45, 6.2, 0.7]},
            {"op": "box", "mat": 2, "pos": [-17.4, 5.2, 3.2], "size": [0.45, 6.2, 0.7]},
            # Front & back portico colonnade piers
            {"op": "box", "mat": 0, "pos": [-6.0, 5.6, 7.85], "size": [1.15, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [-2.0, 5.6, 7.85], "size": [1.15, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [2.0, 5.6, 7.85], "size": [1.15, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [6.0, 5.6, 7.85], "size": [1.15, 7.2, 1.0]},
            # Deep red-sandstone chhajja eaves + white carved cornice
            {"op": "box", "mat": 1, "pos": [0, 10.9, 0], "size": [19.4, 0.5, 16.4]},
            {"op": "box", "mat": 2, "pos": [0, 11.3, 0], "size": [18.8, 0.35, 15.8]},
            {"op": "box", "mat": 1, "pos": [-12.8, 8.9, 0], "size": [9.6, 0.45, 13.8]},
            {"op": "box", "mat": 1, "pos": [12.8, 8.9, 0], "size": [9.6, 0.45, 13.8]},
            # Central drum + grand Makrana marble Mughal dome + gilded kalash finial
            {"op": "cyl", "mat": 0, "pos": [0, 12.6, 0], "size": [4.9, 5.3, 3.0], "seg": 10},
            {"op": "sphere", "mat": 2, "pos": [0, 15.4, 0], "size": [4.6], "seg": 12},
            {"op": "cone", "mat": 3, "pos": [0, 20.6, 0], "size": [0.48, 2.2], "seg": 8},
            # 4 corner chhatri pavilions + gilded finials
            {"op": "cyl", "mat": 0, "pos": [-15.2, 10.5, 4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [-15.2, 12.6, 4.4], "size": [1.75], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [15.2, 10.5, 4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [15.2, 12.6, 4.4], "size": [1.75], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [-15.2, 10.5, -4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [-15.2, 12.6, -4.4], "size": [1.75], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [15.2, 10.5, -4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [15.2, 12.6, -4.4], "size": [1.75], "seg": 8},
        ],
    })

    # 2. Pink City Southern Pol Gate (Sanganeri / Ajmeri / New / Ghat Gate)
    write_recipe({
        "id": "handmade_p5w18.landmark.pink_city_gate.a",
        "label": "Pink City Southern Pol Gate",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:hero", "landmark", "gate", "pink_city", "jaipur"],
        "bbox": [26.0, 15.6, 7.0],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#F6EFE4", "roughness": 0.6},
            {"color": "#FFFFFF", "roughness": 0.84, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#F7F0E4", "roughness": 0.48},
            {"color": "#FFE6B0", "roughness": 0.2, "emissive": "#FFB342", "emissiveIntensity": 3.0},
            {"color": "#D4A64A", "roughness": 0.35, "metalness": 0.7},
        ],
        "parts": [
            {"op": "box", "mat": 2, "pos": [-7.4, 0.95, 0], "size": [5.0, 1.9, 6.2]},
            {"op": "box", "mat": 2, "pos": [7.4, 0.95, 0], "size": [5.0, 1.9, 6.2]},
            {"op": "box", "mat": 0, "pos": [-7.4, 5.2, 0], "size": [4.8, 7.6, 5.8]},
            {"op": "box", "mat": 0, "pos": [7.4, 5.2, 0], "size": [4.8, 7.6, 5.8]},
            {"op": "box", "mat": 0, "pos": [0, 8.2, 0], "size": [19.6, 3.8, 5.6]},
            # Crisp white Rajasthani arch surround on both faces
            {"op": "box", "mat": 1, "pos": [0, 6.4, 2.86], "size": [10.4, 0.45, 0.25]},
            {"op": "box", "mat": 1, "pos": [0, 6.4, -2.86], "size": [10.4, 0.45, 0.25]},
            {"op": "box", "mat": 1, "pos": [0, 10.2, 0], "size": [20.6, 0.48, 6.3]},
            {"op": "box", "mat": 0, "pos": [0, 10.85, 2.7], "size": [19.6, 1.0, 0.5]},
            {"op": "box", "mat": 0, "pos": [0, 10.85, -2.7], "size": [19.6, 1.0, 0.5]},
            # Twin flanking bastions + white domed chhatris
            {"op": "cyl", "mat": 0, "pos": [-10.2, 4.55, 0], "size": [2.4, 2.7, 9.1], "seg": 10},
            {"op": "cyl", "mat": 0, "pos": [10.2, 4.55, 0], "size": [2.4, 2.7, 9.1], "seg": 10},
            {"op": "cyl", "mat": 1, "pos": [-10.2, 10.1, 0], "size": [1.5, 1.6, 2.2], "seg": 8},
            {"op": "sphere", "mat": 3, "pos": [-10.2, 11.4, 0], "size": [1.55], "seg": 8},
            {"op": "cyl", "mat": 1, "pos": [10.2, 10.1, 0], "size": [1.5, 1.6, 2.2], "seg": 8},
            {"op": "sphere", "mat": 3, "pos": [10.2, 11.4, 0], "size": [1.55], "seg": 8},
            # Central rooftop chhatri + gilded finial
            {"op": "box", "mat": 1, "pos": [0, 11.5, 0], "size": [4.4, 2.2, 3.2]},
            {"op": "sphere", "mat": 3, "pos": [0, 13.0, 0], "size": [1.95], "seg": 10},
            {"op": "cone", "mat": 5, "pos": [0, 15.1, 0], "size": [0.22, 0.85], "seg": 6},
            # Warm gateway lanterns & glowing upper jharokha gallery on both sides
            {"op": "box", "mat": 4, "pos": [-5.0, 4.6, 2.95], "size": [0.55, 0.85, 0.3]},
            {"op": "box", "mat": 4, "pos": [5.0, 4.6, 2.95], "size": [0.55, 0.85, 0.3]},
            {"op": "box", "mat": 4, "pos": [-5.0, 4.6, -2.95], "size": [0.55, 0.85, 0.3]},
            {"op": "box", "mat": 4, "pos": [5.0, 4.6, -2.95], "size": [0.55, 0.85, 0.3]},
            {"op": "box", "mat": 4, "pos": [0, 8.2, 2.86], "size": [5.8, 1.6, 0.2]},
            {"op": "box", "mat": 4, "pos": [0, 8.2, -2.86], "size": [5.8, 1.6, 0.2]},
        ],
    })

    # 3. Pink City Bazaar Arcade Bay (luminous salmon-pink + crisp white trim + glowing shopfront + uniform fascia!)
    write_recipe({
        "id": "handmade_p5w18.facade.bazaar_arcade_bay.a",
        "label": "Pink City Bazaar Arcade Bay",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "facade", "bazaar", "johari", "bapu", "pink_city"],
        "bbox": [8.4, 7.8, 5.6],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#F7F0E4", "roughness": 0.58},
            {"color": "#FFFFFF", "roughness": 0.84, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFFFFF", "roughness": 0.52, "tex": "handmade_p5w18/bazaar_sign_fascia", "emissive": "#FFBE6B", "emissiveIntensity": 0.9},
            {"color": "#FFE8B8", "roughness": 0.24, "emissive": "#FFAB38", "emissiveIntensity": 2.6},
            {"color": "#FFFFFF", "roughness": 0.8, "tex": "soft_cloth/awning_stripe_a"},
        ],
        "parts": [
            # Dressed red-sandstone verandah plinth
            {"op": "box", "mat": 2, "pos": [0, 0.4, 0], "size": [8.0, 0.8, 3.8]},
            # Back wall + luminous warm-glowing shopfront interior (visible through verandah arches)
            {"op": "box", "mat": 0, "pos": [0, 3.9, -1.45], "size": [8.0, 6.8, 0.8]},
            {"op": "box", "mat": 4, "pos": [0, 2.2, -0.98], "size": [6.8, 2.7, 0.2]},
            # Back-side white jharokha so even rear angles read as Pink City architecture!
            {"op": "box", "mat": 1, "pos": [0, 5.6, -1.92], "size": [2.2, 1.5, 0.3]},
            {"op": "box", "mat": 4, "pos": [0, 5.6, -2.08], "size": [1.4, 0.9, 0.08]},
            # 3 colonnade piers + crisp white capitals & arch lintel
            {"op": "box", "mat": 0, "pos": [-3.55, 2.2, 1.3], "size": [0.85, 3.5, 0.85]},
            {"op": "box", "mat": 0, "pos": [0.0, 2.2, 1.3], "size": [0.85, 3.5, 0.85]},
            {"op": "box", "mat": 0, "pos": [3.55, 2.2, 1.3], "size": [0.85, 3.5, 0.85]},
            {"op": "box", "mat": 1, "pos": [-3.55, 3.85, 1.3], "size": [1.02, 0.22, 1.02]},
            {"op": "box", "mat": 1, "pos": [0.0, 3.85, 1.3], "size": [1.02, 0.22, 1.02]},
            {"op": "box", "mat": 1, "pos": [3.55, 3.85, 1.3], "size": [1.02, 0.22, 1.02]},
            {"op": "box", "mat": 0, "pos": [0, 4.3, 1.3], "size": [8.0, 0.9, 1.0]},
            # Authentic Jaipur uniform heritage shopfront signboard fascia + striped awning
            {"op": "box", "mat": 3, "pos": [0, 4.32, 1.86], "size": [7.4, 0.78, 0.14]},
            {"op": "box", "mat": 5, "pos": [0, 3.62, 2.15], "size": [7.5, 0.14, 1.05], "rot": [0.32, 0, 0]},
            # Upper story Pink City wall + twin white-trimmed jharokha balconies with warm glow
            {"op": "box", "mat": 0, "pos": [0, 6.0, 0.2], "size": [8.0, 2.8, 2.9]},
            {"op": "box", "mat": 1, "pos": [-2.0, 5.9, 1.78], "size": [2.0, 1.7, 0.5]},
            {"op": "box", "mat": 4, "pos": [-2.0, 5.9, 2.06], "size": [1.3, 1.05, 0.08]},
            {"op": "box", "mat": 1, "pos": [2.0, 5.9, 1.78], "size": [2.0, 1.7, 0.5]},
            {"op": "box", "mat": 4, "pos": [2.0, 5.9, 2.06], "size": [1.3, 1.05, 0.08]},
            # Crisp white scalloped cornice + parapet
            {"op": "box", "mat": 1, "pos": [0, 7.5, 0.25], "size": [8.3, 0.35, 3.3]},
        ],
    })

    # 4. Haveli Jharokha Street Wall (DOUBLE-SIDED detail so BOTH faces are rich Jaipur Pink City!)
    write_recipe({
        "id": "handmade_p5w18.facade.haveli_jharokha_wall.a",
        "label": "Jaipur Haveli Jharokha Street Wall",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "facade", "wall", "haveli", "pink_city"],
        "bbox": [10.4, 6.2, 2.4],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#FFFFFF", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#F7F0E4", "roughness": 0.58},
            {"color": "#FFE6B0", "roughness": 0.22, "emissive": "#FFA538", "emissiveIntensity": 2.4},
            {"color": "#FFFFFF", "roughness": 0.52, "tex": "handmade_p5w18/bazaar_sign_fascia", "emissive": "#FFBE6B", "emissiveIntensity": 0.7},
        ],
        "parts": [
            # Dressed red-sandstone dado base
            {"op": "box", "mat": 1, "pos": [0, 0.6, 0], "size": [10.0, 1.2, 1.65]},
            # Main luminous terracotta-pink haveli wall
            {"op": "box", "mat": 0, "pos": [0, 3.4, 0], "size": [10.0, 4.4, 1.35]},
            # Crisp white horizontal stringcourse + roof cornice
            {"op": "box", "mat": 2, "pos": [0, 2.35, 0], "size": [10.15, 0.18, 1.52]},
            {"op": "box", "mat": 2, "pos": [0, 5.72, 0], "size": [10.35, 0.36, 1.75]},
            # Front (+Z) twin white jharokha balconies + central heritage signboard + glowing windows
            {"op": "box", "mat": 2, "pos": [-2.8, 3.8, 0.82], "size": [1.9, 1.7, 0.48]},
            {"op": "box", "mat": 3, "pos": [-2.8, 3.8, 1.09], "size": [1.2, 1.05, 0.08]},
            {"op": "box", "mat": 2, "pos": [2.8, 3.8, 0.82], "size": [1.9, 1.7, 0.48]},
            {"op": "box", "mat": 3, "pos": [2.8, 3.8, 1.09], "size": [1.2, 1.05, 0.08]},
            {"op": "box", "mat": 4, "pos": [0.0, 1.75, 0.84], "size": [3.6, 0.72, 0.14]},
            # Back (-Z) twin white jharokha balconies + central heritage signboard + glowing windows
            {"op": "box", "mat": 2, "pos": [-2.8, 3.8, -0.82], "size": [1.9, 1.7, 0.48]},
            {"op": "box", "mat": 3, "pos": [-2.8, 3.8, -1.09], "size": [1.2, 1.05, 0.08]},
            {"op": "box", "mat": 2, "pos": [2.8, 3.8, -0.82], "size": [1.9, 1.7, 0.48]},
            {"op": "box", "mat": 3, "pos": [2.8, 3.8, -1.09], "size": [1.2, 1.05, 0.08]},
            {"op": "box", "mat": 4, "pos": [0.0, 1.75, -0.84], "size": [3.6, 0.72, 0.14]},
        ],
    })

    # 5. Festive Jaipur Heritage Bazaar Arch (replaces bare black goalpost with Pink City gateway festoon!)
    write_recipe({
        "id": "handmade_p5w18.lighting.bazaar_festoon_arch.a",
        "label": "Jaipur Bazaar Festive Light Arch",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "lighting", "festoon", "night", "bazaar"],
        "bbox": [12.4, 6.8, 1.0],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#FFFFFF", "roughness": 0.84, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFF2C8", "roughness": 0.14, "emissive": "#FFB838", "emissiveIntensity": 3.8},
            {"color": "#FFD6E0", "roughness": 0.14, "emissive": "#FF7596", "emissiveIntensity": 2.8},
            {"color": "#F7F0E4", "roughness": 0.55},
        ],
        "parts": [
            # Dressed sandstone plinths + Pink City heritage columns with white capitals
            {"op": "box", "mat": 1, "pos": [-5.8, 0.48, 0], "size": [0.76, 0.96, 0.76]},
            {"op": "box", "mat": 1, "pos": [5.8, 0.48, 0], "size": [0.76, 0.96, 0.76]},
            {"op": "cyl", "mat": 0, "pos": [-5.8, 3.5, 0], "size": [0.16, 0.2, 5.2], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [5.8, 3.5, 0], "size": [0.16, 0.2, 5.2], "seg": 8},
            {"op": "box", "mat": 4, "pos": [-5.8, 6.2, 0], "size": [0.55, 0.24, 0.55]},
            {"op": "box", "mat": 4, "pos": [5.8, 6.2, 0], "size": [0.55, 0.24, 0.55]},
            # Festive pink-and-white overhead heritage banner beam + central glowing medallion
            {"op": "box", "mat": 0, "pos": [0, 6.32, 0], "size": [11.8, 0.32, 0.22]},
            {"op": "box", "mat": 4, "pos": [0, 6.54, 0], "size": [12.0, 0.12, 0.28]},
            # Rich warm-gold & rose-pink hanging Diwali/bazaar lantern festoon
            {"op": "sphere", "mat": 2, "pos": [-4.4, 5.92, 0], "size": [0.24], "seg": 6},
            {"op": "sphere", "mat": 3, "pos": [-3.0, 5.74, 0], "size": [0.24], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [-1.5, 5.62, 0], "size": [0.26], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [0.0, 5.56, 0], "size": [0.30], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [1.5, 5.62, 0], "size": [0.26], "seg": 6},
            {"op": "sphere", "mat": 3, "pos": [3.0, 5.74, 0], "size": [0.24], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [4.4, 5.92, 0], "size": [0.24], "seg": 6},
        ],
    })

    # 6. Heritage Double-Globe Jaipur Lamp Post
    write_recipe({
        "id": "handmade_p5w18.lighting.heritage_lamp_post.a",
        "label": "Jaipur Heritage Double-Globe Street Lamp",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "lighting", "lamp", "night", "street"],
        "bbox": [1.7, 5.2, 0.7],
        "materials": [
            {"color": "#262B2E", "roughness": 0.48, "metalness": 0.72},
            {"color": "#FFFFFF", "roughness": 0.82, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFF4D0", "roughness": 0.14, "emissive": "#FFBC45", "emissiveIntensity": 3.6},
        ],
        "parts": [
            {"op": "box", "mat": 1, "pos": [0, 0.375, 0], "size": [0.62, 0.75, 0.62]},
            {"op": "cyl", "mat": 0, "pos": [0, 2.7, 0], "size": [0.09, 0.15, 4.2], "seg": 8},
            {"op": "box", "mat": 0, "pos": [0, 4.7, 0], "size": [1.3, 0.1, 0.1]},
            {"op": "sphere", "mat": 2, "pos": [-0.58, 4.92, 0], "size": [0.25], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [0.58, 4.92, 0], "size": [0.25], "seg": 8},
        ],
    })

    # 7. Jeweller & Bandhani Textile Bazaar Stall
    write_recipe({
        "id": "handmade_p5w18.market.jeweller_textile_stall.a",
        "label": "Jaipur Bandhani & Brass Market Stall",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "market", "stall", "bazaar", "textile"],
        "bbox": [3.2, 2.8, 2.2],
        "materials": [
            {"color": "#7B4F2E", "roughness": 0.84},
            {"color": "#FFFFFF", "roughness": 0.82, "tex": "soft_cloth/awning_stripe_a"},
            {"color": "#EAB03C", "roughness": 0.78},
            {"color": "#C93B72", "roughness": 0.78},
            {"color": "#D9AA48", "roughness": 0.34, "metalness": 0.76},
            {"color": "#FFF0BF", "roughness": 0.18, "emissive": "#FFB43A", "emissiveIntensity": 3.2},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.45, 0], "size": [2.8, 0.9, 1.4]},
            {"op": "cyl", "mat": 0, "pos": [-1.35, 1.35, -0.65], "size": [0.06, 0.06, 2.7], "seg": 6},
            {"op": "cyl", "mat": 0, "pos": [1.35, 1.35, -0.65], "size": [0.06, 0.06, 2.7], "seg": 6},
            {"op": "cyl", "mat": 0, "pos": [-1.35, 1.2, 0.65], "size": [0.06, 0.06, 2.4], "seg": 6},
            {"op": "cyl", "mat": 0, "pos": [1.35, 1.2, 0.65], "size": [0.06, 0.06, 2.4], "seg": 6},
            {"op": "box", "mat": 1, "pos": [0, 2.55, 0], "size": [3.1, 0.1, 2.0], "rot": [0.18, 0, 0]},
            {"op": "box", "mat": 2, "pos": [-0.8, 1.05, 0.1], "size": [0.7, 0.3, 0.6]},
            {"op": "box", "mat": 3, "pos": [0.0, 1.08, 0.1], "size": [0.7, 0.35, 0.6]},
            {"op": "cyl", "mat": 4, "pos": [0.85, 1.06, 0.1], "size": [0.18, 0.22, 0.32], "seg": 8},
            {"op": "cyl", "mat": 4, "pos": [1.1, 1.02, -0.2], "size": [0.14, 0.16, 0.24], "seg": 8},
            {"op": "sphere", "mat": 5, "pos": [0, 2.25, 0.2], "size": [0.15], "seg": 6},
        ],
    })

    # 8. Kota Stone & Red Sandstone Chowk Plaza Slab
    write_recipe({
        "id": "handmade_p5w18.ground.kota_plaza_slab.a",
        "label": "Kota & Red Sandstone Chowk Plaza Slab",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:default", "ground", "paving", "kota", "plaza"],
        "bbox": [12.0, 0.4, 12.2],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.84, "tex": "handmade_p5w18/kota_plaza_paving"},
            {"color": "#FFFFFF", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.08, 0], "size": [11.8, 0.16, 11.8]},
            {"op": "box", "mat": 1, "pos": [0, 0.14, 5.95], "size": [12.0, 0.28, 0.28]},
            {"op": "box", "mat": 1, "pos": [0, 0.14, -5.95], "size": [12.0, 0.28, 0.28]},
        ],
    })

    # 9. Stepped Red-Sandstone Retaining Wall (2.2m tall — closes slope gaps cleanly!)
    write_recipe({
        "id": "handmade_p5w18.ground.stepped_retaining_wall.a",
        "label": "Red Sandstone Stepped Retaining Wall",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:default", "ground", "retaining_wall", "sandstone"],
        "bbox": [10.4, 2.2, 1.4],
        "materials": [
            {"color": "#FFFFFF", "roughness": 0.86, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFFFFF", "roughness": 0.76, "tex": "handmade_p5w18/dholpur_sandstone"},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.95, 0], "size": [10.0, 1.9, 1.15]},
            {"op": "box", "mat": 1, "pos": [0, 2.0, 0], "size": [10.2, 0.2, 1.32]},
        ],
    })

    # 10. Jaipur Chai & Jalebi Street Thela Cart
    write_recipe({
        "id": "handmade_p5w18.market.chai_sweet_cart.a",
        "label": "Jaipur Chai & Jalebi Thela Cart",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "market", "thela", "chai", "street_food"],
        "bbox": [2.4, 2.4, 1.9],
        "materials": [
            {"color": "#825432", "roughness": 0.84},
            {"color": "#34373B", "roughness": 0.55, "metalness": 0.6},
            {"color": "#E0B04C", "roughness": 0.34, "metalness": 0.76},
            {"color": "#E0EEF5", "roughness": 0.18},
            {"color": "#FFF0BE", "roughness": 0.18, "emissive": "#FFAE33", "emissiveIntensity": 3.2},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.85, 0], "size": [2.2, 0.18, 1.1]},
            {"op": "cyl", "mat": 1, "pos": [-0.7, 0.38, 0.55], "size": [0.36, 0.36, 0.1], "rot": [1.57, 0, 0], "seg": 8},
            {"op": "cyl", "mat": 1, "pos": [0.7, 0.38, 0.55], "size": [0.36, 0.36, 0.1], "rot": [1.57, 0, 0], "seg": 8},
            {"op": "cyl", "mat": 1, "pos": [-0.7, 0.38, -0.55], "size": [0.36, 0.36, 0.1], "rot": [1.57, 0, 0], "seg": 8},
            {"op": "cyl", "mat": 1, "pos": [0.7, 0.38, -0.55], "size": [0.36, 0.36, 0.1], "rot": [1.57, 0, 0], "seg": 8},
            {"op": "cyl", "mat": 2, "pos": [-0.55, 1.15, 0], "size": [0.22, 0.26, 0.42], "seg": 8},
            {"op": "box", "mat": 3, "pos": [0.45, 1.25, 0], "size": [0.9, 0.62, 0.7]},
            {"op": "cyl", "mat": 1, "pos": [0, 1.55, -0.45], "size": [0.03, 0.03, 1.4], "seg": 6},
            {"op": "sphere", "mat": 4, "pos": [0, 2.2, -0.1], "size": [0.13], "seg": 6},
        ],
    })


if __name__ == "__main__":
    gen_textures()
    build_recipes()
    print("Built 5 luminous 64x64 textures and 10 upgraded handmade_p5w18 recipes.")
