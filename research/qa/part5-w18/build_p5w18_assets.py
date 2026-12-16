#!/usr/bin/env python3
"""Build 10 custom handmade_p5w18 Jaipur recipes (PART1-OBJECT-SPEC v1.0) and 5 organic 64x64 textures."""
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

    # 1. Terracotta pink Jaipur lime plaster with subtle hand-trowel variation & white border band
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            wave = math.sin(x * 0.28) * 5 + math.cos(y * 0.35) * 5 + math.sin((x + y) * 0.16) * 6
            n = rng.randint(-12, 12)
            if 3 <= y <= 5 or 58 <= y <= 60:
                r, g, b = 238 + n // 2, 226 + n // 2, 212 + n // 2
            elif y % 16 == 0 and (x // 4) % 2 == 0:
                r, g, b = 180 + n, 95 + n // 2, 82 + n // 2
            else:
                r = 204 + wave + n
                g = 114 + wave * 0.7 + n * 0.7
                b = 98 + wave * 0.6 + n * 0.6
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "jaipur_pink_plaster.png"), optimize=True)

    # 2. Dholpur / Albert Hall buff-cream coursed sandstone blocks
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        row = y // 8
        mortar_y = (y % 8) in (0, 7)
        for x in range(N):
            off = (row % 2) * 8
            mortar_x = ((x + off) % 16) in (0, 15)
            n = rng.randint(-10, 10)
            block_tint = ((row * 7 + (x + off) // 16 * 13) % 19) - 9
            if mortar_y or mortar_x:
                r, g, b = 162 + n, 146 + n, 124 + n
            else:
                r = 224 + block_tint + n
                g = 204 + block_tint + n
                b = 172 + block_tint + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "dholpur_sandstone.png"), optimize=True)

    # 3. Kota stone & red sandstone diamond-grid chowk paving
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        for x in range(N):
            gx, gy = x % 16, y % 16
            grout = gx in (0, 15) or gy in (0, 15)
            tx, ty = x // 16, y // 16
            n = rng.randint(-11, 11)
            if grout:
                r, g, b = 88 + n, 82 + n, 76 + n
            elif (tx + ty) % 2 == 0:
                r, g, b = 132 + n, 138 + n, 134 + n
            else:
                r, g, b = 164 + n, 116 + n, 98 + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "kota_plaza_paving.png"), optimize=True)

    # 4. Warm Jaipur bazaar shopfront fascia
    img = Image.new("RGB", (N, N), (236, 224, 198))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, N - 1, N - 1], outline=(168, 72, 58), width=3)
    draw.rectangle([4, 4, N - 5, N - 5], outline=(196, 134, 62), width=1)
    for yy in (14, 28, 44):
        draw.line([(9, yy), (55, yy)], fill=(48, 34, 28), width=2)
        for xx in range(11, 54, 5):
            h = rng.randint(4, 8)
            draw.rectangle([xx, yy, xx + 2, yy + h], fill=(56, 38, 30))
    px = img.load()
    for y in range(N):
        for x in range(N):
            r, g, b = px[x, y]
            n = rng.randint(-7, 7)
            px[x, y] = (clamp(r + n), clamp(g + n), clamp(b + n))
    img.save(os.path.join(TEX_DIR, "bazaar_sign_fascia.png"), optimize=True)

    # 5. Red sandstone retaining masonry
    img = Image.new("RGB", (N, N))
    px = img.load()
    for y in range(N):
        row = y // 8
        my = (y % 8) == 0
        for x in range(N):
            off = (row % 2) * 7
            mx = ((x + off) % 14) == 0
            n = rng.randint(-12, 12)
            t = ((row * 11 + (x + off) // 14 * 17) % 24) - 12
            if my or mx:
                r, g, b = 120 + n, 92 + n, 82 + n
            else:
                r = 172 + t + n
                g = 96 + t // 2 + n
                b = 76 + t // 2 + n
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    img.save(os.path.join(TEX_DIR, "red_sandstone_masonry.png"), optimize=True)


def write_recipe(obj):
    path = os.path.join(CAT_DIR, f"{obj['id']}.json")
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def build_recipes():
    # Clean any stale files in CAT_DIR
    for old in glob.glob(os.path.join(CAT_DIR, "*.json")):
        os.remove(old)

    # 1. Albert Hall Museum Pavilion (hero)
    write_recipe({
        "id": "handmade_p5w18.landmark.albert_hall_pavilion.a",
        "label": "Albert Hall Indo-Saracenic Pavilion",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:hero", "landmark", "jaipur", "albert_hall", "indo_saracenic"],
        "bbox": [36.0, 21.2, 28.0],
        "materials": [
            {"color": "#DFC9A4", "roughness": 0.78, "tex": "handmade_p5w18/dholpur_sandstone"},
            {"color": "#B37A62", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#F2EAD9", "roughness": 0.55},
            {"color": "#C99A44", "roughness": 0.35, "metalness": 0.7},
            {"color": "#FFE0A3", "roughness": 0.25, "emissive": "#FFAA44", "emissiveIntensity": 2.4},
        ],
        "parts": [
            {"op": "box", "mat": 1, "pos": [0, 0.95, 0], "size": [36.0, 1.9, 22.0]},
            {"op": "box", "mat": 0, "pos": [0, 2.0, 11.8], "size": [12.0, 0.6, 2.4]},
            {"op": "box", "mat": 0, "pos": [0, 1.3, 12.8], "size": [14.0, 0.7, 1.8]},
            {"op": "box", "mat": 0, "pos": [0, 6.2, 0], "size": [18.0, 8.6, 15.0]},
            {"op": "box", "mat": 0, "pos": [-13.0, 5.2, 0], "size": [8.6, 6.6, 12.6]},
            {"op": "box", "mat": 0, "pos": [13.0, 5.2, 0], "size": [8.6, 6.6, 12.6]},
            {"op": "box", "mat": 4, "pos": [0, 5.4, 7.6], "size": [13.0, 3.6, 0.3]},
            {"op": "box", "mat": 4, "pos": [-13.0, 4.6, 6.4], "size": [6.4, 2.8, 0.3]},
            {"op": "box", "mat": 4, "pos": [13.0, 4.6, 6.4], "size": [6.4, 2.8, 0.3]},
            {"op": "box", "mat": 4, "pos": [0, 5.4, -7.6], "size": [13.0, 3.6, 0.3]},
            {"op": "box", "mat": 0, "pos": [-6.0, 5.5, 7.8], "size": [1.2, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [-2.0, 5.5, 7.8], "size": [1.2, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [2.0, 5.5, 7.8], "size": [1.2, 7.2, 1.0]},
            {"op": "box", "mat": 0, "pos": [6.0, 5.5, 7.8], "size": [1.2, 7.2, 1.0]},
            {"op": "box", "mat": 1, "pos": [0, 10.6, 0], "size": [19.4, 0.5, 16.4]},
            {"op": "box", "mat": 1, "pos": [-13.0, 8.6, 0], "size": [9.4, 0.45, 13.4]},
            {"op": "box", "mat": 1, "pos": [13.0, 8.6, 0], "size": [9.4, 0.45, 13.4]},
            {"op": "cyl", "mat": 0, "pos": [0, 12.1, 0], "size": [4.8, 5.2, 3.0], "seg": 10},
            {"op": "sphere", "mat": 2, "pos": [0, 14.8, 0], "size": [4.5], "seg": 10},
            {"op": "cone", "mat": 3, "pos": [0, 19.8, 0], "size": [0.45, 2.0], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [-15.2, 10.2, 4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [-15.2, 12.2, 4.4], "size": [1.7], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [15.2, 10.2, 4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [15.2, 12.2, 4.4], "size": [1.7], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [-15.2, 10.2, -4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [-15.2, 12.2, -4.4], "size": [1.7], "seg": 8},
            {"op": "cyl", "mat": 0, "pos": [15.2, 10.2, -4.4], "size": [1.8, 2.0, 3.0], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [15.2, 12.2, -4.4], "size": [1.7], "seg": 8},
        ],
    })

    # 2. Pink City Southern Pol Gate (Sanganeri / Ajmeri / New / Ghat Gate)
    write_recipe({
        "id": "handmade_p5w18.landmark.pink_city_gate.a",
        "label": "Pink City Southern Pol Gate",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:hero", "landmark", "gate", "pink_city", "jaipur"],
        "bbox": [26.0, 15.2, 7.0],
        "materials": [
            {"color": "#CC7362", "roughness": 0.78, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#EFE5D6", "roughness": 0.65},
            {"color": "#A36452", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#F0E4D2", "roughness": 0.55},
            {"color": "#FFE3A8", "roughness": 0.2, "emissive": "#FFB042", "emissiveIntensity": 2.8},
        ],
        "parts": [
            {"op": "box", "mat": 2, "pos": [-7.4, 0.95, 0], "size": [5.0, 1.9, 6.2]},
            {"op": "box", "mat": 2, "pos": [7.4, 0.95, 0], "size": [5.0, 1.9, 6.2]},
            {"op": "box", "mat": 0, "pos": [-7.4, 5.2, 0], "size": [4.8, 7.6, 5.8]},
            {"op": "box", "mat": 0, "pos": [7.4, 5.2, 0], "size": [4.8, 7.6, 5.8]},
            {"op": "box", "mat": 0, "pos": [0, 8.2, 0], "size": [19.6, 3.8, 5.6]},
            {"op": "box", "mat": 1, "pos": [0, 10.2, 0], "size": [20.4, 0.45, 6.2]},
            {"op": "box", "mat": 0, "pos": [0, 10.8, 2.7], "size": [19.6, 1.0, 0.5]},
            {"op": "box", "mat": 0, "pos": [0, 10.8, -2.7], "size": [19.6, 1.0, 0.5]},
            {"op": "cyl", "mat": 0, "pos": [-10.2, 4.55, 0], "size": [2.4, 2.7, 9.1], "seg": 10},
            {"op": "cyl", "mat": 0, "pos": [10.2, 4.55, 0], "size": [2.4, 2.7, 9.1], "seg": 10},
            {"op": "cyl", "mat": 1, "pos": [-10.2, 10.1, 0], "size": [1.5, 1.6, 2.2], "seg": 8},
            {"op": "sphere", "mat": 3, "pos": [-10.2, 11.4, 0], "size": [1.55], "seg": 8},
            {"op": "cyl", "mat": 1, "pos": [10.2, 10.1, 0], "size": [1.5, 1.6, 2.2], "seg": 8},
            {"op": "sphere", "mat": 3, "pos": [10.2, 11.4, 0], "size": [1.55], "seg": 8},
            {"op": "box", "mat": 1, "pos": [0, 11.5, 0], "size": [4.2, 2.2, 3.2]},
            {"op": "sphere", "mat": 3, "pos": [0, 13.0, 0], "size": [1.9], "seg": 8},
            {"op": "box", "mat": 4, "pos": [-5.0, 4.6, 2.95], "size": [0.45, 0.7, 0.3]},
            {"op": "box", "mat": 4, "pos": [5.0, 4.6, 2.95], "size": [0.45, 0.7, 0.3]},
            {"op": "box", "mat": 4, "pos": [-5.0, 4.6, -2.95], "size": [0.45, 0.7, 0.3]},
            {"op": "box", "mat": 4, "pos": [5.0, 4.6, -2.95], "size": [0.45, 0.7, 0.3]},
            {"op": "box", "mat": 4, "pos": [0, 8.2, 2.85], "size": [5.2, 1.4, 0.2]},
            {"op": "box", "mat": 4, "pos": [0, 8.2, -2.85], "size": [5.2, 1.4, 0.2]},
        ],
    })

    # 3. Pink City Bazaar Arcade Bay
    write_recipe({
        "id": "handmade_p5w18.facade.bazaar_arcade_bay.a",
        "label": "Pink City Bazaar Arcade Bay",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "facade", "bazaar", "johari", "bapu", "pink_city"],
        "bbox": [8.4, 7.6, 5.6],
        "materials": [
            {"color": "#CC7463", "roughness": 0.78, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#F0E6D8", "roughness": 0.65},
            {"color": "#A66A56", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#EFE2C8", "roughness": 0.55, "tex": "handmade_p5w18/bazaar_sign_fascia", "emissive": "#FFCC7A", "emissiveIntensity": 0.85},
            {"color": "#FFE4AD", "roughness": 0.3, "emissive": "#FFAA40", "emissiveIntensity": 2.3},
            {"color": "#C95A42", "roughness": 0.8, "tex": "soft_cloth/awning_stripe_a"},
        ],
        "parts": [
            {"op": "box", "mat": 2, "pos": [0, 0.35, 0], "size": [8.0, 0.7, 3.6]},
            {"op": "box", "mat": 0, "pos": [0, 3.8, -1.4], "size": [8.0, 6.8, 0.8]},
            {"op": "box", "mat": 4, "pos": [0, 2.0, -0.95], "size": [6.8, 2.6, 0.2]},
            {"op": "box", "mat": 0, "pos": [-3.6, 2.1, 1.3], "size": [0.8, 3.6, 0.8]},
            {"op": "box", "mat": 0, "pos": [0.0, 2.1, 1.3], "size": [0.8, 3.6, 0.8]},
            {"op": "box", "mat": 0, "pos": [3.6, 2.1, 1.3], "size": [0.8, 3.6, 0.8]},
            {"op": "box", "mat": 0, "pos": [0, 4.1, 1.3], "size": [8.0, 0.9, 1.0]},
            {"op": "box", "mat": 3, "pos": [0, 4.15, 1.84], "size": [7.2, 0.72, 0.12]},
            {"op": "box", "mat": 5, "pos": [0, 3.55, 2.15], "size": [7.4, 0.14, 1.1], "rot": [0.32, 0, 0]},
            {"op": "box", "mat": 0, "pos": [0, 5.9, 0.2], "size": [8.0, 2.8, 2.8]},
            {"op": "box", "mat": 1, "pos": [0, 5.8, 1.75], "size": [2.2, 1.8, 0.55]},
            {"op": "box", "mat": 4, "pos": [0, 5.8, 2.05], "size": [1.5, 1.1, 0.08]},
            {"op": "box", "mat": 1, "pos": [0, 7.35, 0.3], "size": [8.3, 0.3, 3.2]},
        ],
    })

    # 4. Haveli Jharokha Infill Wall
    write_recipe({
        "id": "handmade_p5w18.facade.haveli_jharokha_wall.a",
        "label": "Jaipur Haveli Jharokha Street Wall",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "facade", "wall", "haveli", "pink_city"],
        "bbox": [10.4, 5.8, 2.1],
        "materials": [
            {"color": "#CA7160", "roughness": 0.8, "tex": "handmade_p5w18/jaipur_pink_plaster"},
            {"color": "#9E6352", "roughness": 0.88, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#EFE4D4", "roughness": 0.65},
            {"color": "#FFDEA2", "roughness": 0.25, "emissive": "#FF9E38", "emissiveIntensity": 2.0},
        ],
        "parts": [
            {"op": "box", "mat": 1, "pos": [0, 0.55, 0], "size": [10.0, 1.1, 1.6]},
            {"op": "box", "mat": 0, "pos": [0, 3.2, 0], "size": [10.0, 4.4, 1.3]},
            {"op": "box", "mat": 2, "pos": [0, 5.5, 0], "size": [10.3, 0.35, 1.65]},
            {"op": "box", "mat": 2, "pos": [-2.8, 3.4, 0.75], "size": [1.8, 1.6, 0.45]},
            {"op": "box", "mat": 3, "pos": [-2.8, 3.4, 1.0], "size": [1.1, 1.0, 0.08]},
            {"op": "box", "mat": 2, "pos": [2.8, 3.4, 0.75], "size": [1.8, 1.6, 0.45]},
            {"op": "box", "mat": 3, "pos": [2.8, 3.4, 1.0], "size": [1.1, 1.0, 0.08]},
        ],
    })

    # 5. Bazaar Overhead Festoon Light Arch
    write_recipe({
        "id": "handmade_p5w18.lighting.bazaar_festoon_arch.a",
        "label": "Jaipur Bazaar Festoon Light Arch",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "lighting", "festoon", "night", "bazaar"],
        "bbox": [12.4, 6.4, 0.9],
        "materials": [
            {"color": "#2C2E32", "roughness": 0.55, "metalness": 0.65},
            {"color": "#B37A62", "roughness": 0.85, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFF0C2", "roughness": 0.15, "emissive": "#FFB338", "emissiveIntensity": 3.5},
            {"color": "#FFD1DC", "roughness": 0.15, "emissive": "#FF6A88", "emissiveIntensity": 2.6},
        ],
        "parts": [
            {"op": "box", "mat": 1, "pos": [-5.8, 0.45, 0], "size": [0.7, 0.9, 0.7]},
            {"op": "box", "mat": 1, "pos": [5.8, 0.45, 0], "size": [0.7, 0.9, 0.7]},
            {"op": "cyl", "mat": 0, "pos": [-5.8, 3.5, 0], "size": [0.1, 0.14, 5.6], "seg": 6},
            {"op": "cyl", "mat": 0, "pos": [5.8, 3.5, 0], "size": [0.1, 0.14, 5.6], "seg": 6},
            {"op": "box", "mat": 0, "pos": [0, 6.2, 0], "size": [11.8, 0.08, 0.08]},
            {"op": "sphere", "mat": 2, "pos": [-4.2, 5.95, 0], "size": [0.22], "seg": 6},
            {"op": "sphere", "mat": 3, "pos": [-2.8, 5.8, 0], "size": [0.22], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [-1.4, 5.7, 0], "size": [0.24], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [0.0, 5.65, 0], "size": [0.26], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [1.4, 5.7, 0], "size": [0.24], "seg": 6},
            {"op": "sphere", "mat": 3, "pos": [2.8, 5.8, 0], "size": [0.22], "seg": 6},
            {"op": "sphere", "mat": 2, "pos": [4.2, 5.95, 0], "size": [0.22], "seg": 6},
        ],
    })

    # 6. Heritage Double-Globe Jaipur Lamp Post
    write_recipe({
        "id": "handmade_p5w18.lighting.heritage_lamp_post.a",
        "label": "Jaipur Heritage Double-Globe Street Lamp",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:detail", "lighting", "lamp", "night", "street"],
        "bbox": [1.6, 5.2, 0.7],
        "materials": [
            {"color": "#262B2E", "roughness": 0.5, "metalness": 0.7},
            {"color": "#A66A56", "roughness": 0.82, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#FFF3CC", "roughness": 0.15, "emissive": "#FFB845", "emissiveIntensity": 3.4},
        ],
        "parts": [
            {"op": "box", "mat": 1, "pos": [0, 0.375, 0], "size": [0.6, 0.75, 0.6]},
            {"op": "cyl", "mat": 0, "pos": [0, 2.7, 0], "size": [0.09, 0.15, 4.2], "seg": 8},
            {"op": "box", "mat": 0, "pos": [0, 4.7, 0], "size": [1.3, 0.1, 0.1]},
            {"op": "sphere", "mat": 2, "pos": [-0.58, 4.92, 0], "size": [0.24], "seg": 8},
            {"op": "sphere", "mat": 2, "pos": [0.58, 4.92, 0], "size": [0.24], "seg": 8},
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
            {"color": "#6E472B", "roughness": 0.85},
            {"color": "#C94E38", "roughness": 0.82, "tex": "soft_cloth/awning_stripe_a"},
            {"color": "#E2A93B", "roughness": 0.78},
            {"color": "#B8336A", "roughness": 0.78},
            {"color": "#D4A446", "roughness": 0.35, "metalness": 0.75},
            {"color": "#FFF0BF", "roughness": 0.2, "emissive": "#FFB43A", "emissiveIntensity": 3.0},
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
            {"op": "sphere", "mat": 5, "pos": [0, 2.25, 0.2], "size": [0.14], "seg": 6},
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
            {"color": "#B8ADA0", "roughness": 0.85, "tex": "handmade_p5w18/kota_plaza_paving"},
            {"color": "#B06D58", "roughness": 0.86, "tex": "handmade_p5w18/red_sandstone_masonry"},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.08, 0], "size": [11.8, 0.16, 11.8]},
            {"op": "box", "mat": 1, "pos": [0, 0.14, 5.95], "size": [12.0, 0.28, 0.28]},
            {"op": "box", "mat": 1, "pos": [0, 0.14, -5.95], "size": [12.0, 0.28, 0.28]},
        ],
    })

    # 9. Stepped Red-Sandstone Retaining Wall
    write_recipe({
        "id": "handmade_p5w18.ground.stepped_retaining_wall.a",
        "label": "Red Sandstone Stepped Retaining Wall",
        "category": "handmade_p5w18",
        "tags": ["handmade_p5w18", "class:default", "ground", "retaining_wall", "sandstone"],
        "bbox": [10.2, 2.2, 1.1],
        "materials": [
            {"color": "#A96350", "roughness": 0.88, "tex": "handmade_p5w18/red_sandstone_masonry"},
            {"color": "#D9C3A3", "roughness": 0.78, "tex": "handmade_p5w18/dholpur_sandstone"},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.75, 0], "size": [10.0, 1.5, 0.9]},
            {"op": "box", "mat": 1, "pos": [0, 1.56, 0], "size": [10.2, 0.18, 1.08]},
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
            {"color": "#7B4F2E", "roughness": 0.84},
            {"color": "#34373B", "roughness": 0.55, "metalness": 0.6},
            {"color": "#D9A84A", "roughness": 0.35, "metalness": 0.75},
            {"color": "#DCEAF2", "roughness": 0.18},
            {"color": "#FFF0BE", "roughness": 0.2, "emissive": "#FFAE33", "emissiveIntensity": 3.0},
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
            {"op": "sphere", "mat": 4, "pos": [0, 2.2, -0.1], "size": [0.12], "seg": 6},
        ],
    })


if __name__ == "__main__":
    gen_textures()
    build_recipes()
    print("Built 5 64x64 textures and 10 handmade_p5w18 recipes.")
