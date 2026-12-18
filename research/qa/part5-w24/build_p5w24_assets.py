#!/usr/bin/env python3
"""Generate textures and 6 bespoke handmade_p5w24 recipes for Sanganer craft streets & Airport South."""
import json, math, os, random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/dev/shm/jw-w24")
TEX_DIR = ROOT / "public/assets/objects/tex/handmade_p5w24"
CAT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w24"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)

rng = random.Random(242026)

def add_noise(img, amp=14, alpha=False):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            n = int((rng.random() - 0.5) * 2 * amp)
            if alpha:
                px[x, y] = (
                    max(0, min(255, p[0] + n)),
                    max(0, min(255, p[1] + n)),
                    max(0, min(255, p[2] + n)),
                    p[3],
                )
            else:
                px[x, y] = (
                    max(0, min(255, p[0] + n)),
                    max(0, min(255, p[1] + n)),
                    max(0, min(255, p[2] + n)),
                )

def gen_textures():
    # 1. sanganer_blockprint_cloth.png (64x64) — ivory handloom cotton with Sanganeri indigo/madder floral buti & border
    im = Image.new("RGB", (64, 64), (232, 222, 202))
    d = ImageDraw.Draw(im)
    # Border bands
    d.rectangle([0, 0, 63, 6], fill=(38, 62, 108))
    d.rectangle([0, 57, 63, 63], fill=(38, 62, 108))
    d.rectangle([0, 7, 63, 9], fill=(168, 52, 46))
    d.rectangle([0, 54, 63, 56], fill=(168, 52, 46))
    # Floral buti motifs in staggered grid
    for row in range(3):
        for col in range(4):
            cx = 8 + col * 16 + (8 if row % 2 else 0)
            cy = 18 + row * 14
            if cx >= 60: cx -= 60
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(172, 48, 44))
            d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(225, 180, 65))
            d.line([cx, cy + 3, cx, cy + 6], fill=(56, 98, 58), width=1)
            d.point([(cx - 2, cy + 5), (cx + 2, cy + 5)], fill=(56, 98, 58))
    add_noise(im, 14)
    im.save(TEX_DIR / "sanganer_blockprint_cloth.png")

    # 2. kagzi_paper_sheet.png (64x64) — fibrous handmade cotton-rag paper with deckle & marigold flecks
    im = Image.new("RGB", (64, 64), (224, 212, 188))
    d = ImageDraw.Draw(im)
    for _ in range(45):
        x0, y0 = rng.randint(0, 63), rng.randint(0, 63)
        x1 = x0 + rng.randint(-10, 10)
        y1 = y0 + rng.randint(-6, 6)
        c = rng.choice([(206, 192, 166), (236, 226, 206), (188, 168, 136), (212, 152, 62)])
        d.line([x0, y0, x1, y1], fill=c, width=1)
    # Slight damp stain gradient at bottom
    d.rectangle([0, 52, 63, 63], fill=(198, 182, 156))
    add_noise(im, 12)
    im.save(TEX_DIR / "kagzi_paper_sheet.png")

    # 3. dye_vat_plaster.png (64x64) — weathered lime plaster & brick stained with indigo/madder dye splashes
    im = Image.new("RGB", (64, 64), (176, 142, 122))
    d = ImageDraw.Draw(im)
    # Brick courses peeking through plaster
    for y in range(0, 64, 8):
        d.line([0, y, 63, y], fill=(128, 96, 82), width=1)
        off = 8 if (y // 8) % 2 else 0
        for x in range(off, 64, 16):
            d.line([x, y, x, y + 7], fill=(128, 96, 82), width=1)
    # Indigo & madder dye drips
    for _ in range(12):
        sx = rng.randint(4, 58)
        sy = rng.randint(2, 40)
        col = rng.choice([(32, 46, 88), (138, 42, 38), (64, 72, 92)])
        d.ellipse([sx - 4, sy - 2, sx + 4, sy + 6], fill=col)
        d.line([sx, sy + 4, sx, min(63, sy + rng.randint(8, 22))], fill=col, width=2)
    add_noise(im, 16)
    im.save(TEX_DIR / "dye_vat_plaster.png")

    # 4. airport_gantry_sign.png (64x64) — crisp green reflective highway gantry sign with white text bands & arrow
    im = Image.new("RGB", (64, 64), (18, 108, 64))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 61, 61], outline=(238, 240, 235), width=2)
    # Top line: "AIRPORT" bars + airplane icon
    d.rectangle([8, 10, 44, 16], fill=(242, 244, 240))
    d.polygon([(52, 10), (57, 15), (52, 16), (48, 15)], fill=(245, 210, 62))
    # Mid divider
    d.line([6, 24, 58, 24], fill=(220, 232, 224), width=1)
    # Second line: "SANGANER" bars
    d.rectangle([8, 30, 48, 36], fill=(238, 240, 235))
    # Bottom directional arrow ->
    d.rectangle([16, 46, 42, 50], fill=(245, 215, 72))
    d.polygon([(42, 42), (52, 48), (42, 54)], fill=(245, 215, 72))
    add_noise(im, 8)
    im.save(TEX_DIR / "airport_gantry_sign.png")

    # 5. security_mesh_cutout.png (64x64 RGBA) — diamond chain-link fence cutout
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(-64, 128, 8):
        d.line([k, 0, k + 64, 64], fill=(138, 146, 152, 235), width=2)
        d.line([k, 64, k + 64, 0], fill=(116, 124, 130, 235), width=2)
    # Top & bottom tension wire
    d.rectangle([0, 0, 63, 2], fill=(104, 110, 116, 255))
    d.rectangle([0, 61, 63, 63], fill=(104, 110, 116, 255))
    add_noise(im, 10, alpha=True)
    im.save(TEX_DIR / "security_mesh_cutout.png")

    # 6. weathered_precast.png (64x64) — sun-baked Rajasthan precast concrete with dust skirt & stain streaks
    im = Image.new("RGB", (64, 64), (178, 172, 162))
    d = ImageDraw.Draw(im)
    for y in range(16, 64, 16):
        d.line([0, y, 63, y], fill=(142, 136, 128), width=1)
    # Bottom dust/splash band
    d.rectangle([0, 50, 63, 63], fill=(148, 134, 114))
    for _ in range(10):
        x = rng.randint(2, 61)
        d.line([x, 0, x, rng.randint(15, 48)], fill=(134, 128, 118), width=1)
    add_noise(im, 15)
    im.save(TEX_DIR / "weathered_precast.png")

def save_recipe(r):
    p = CAT_DIR / f"{r['id']}.json"
    with open(p, "w") as f:
        json.dump(r, f, indent=2)
    print(f"Wrote {p.name}")

def gen_recipes():
    # 1. Sanganeri Block-Printing Table
    save_recipe({
        "id": "handmade_p5w24.craft.blockprint_table.a",
        "label": "Sanganeri Chhapa Block-Printing Table",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "craft", "sanganer", "exterior", "class:default"],
        "bbox": [2.8, 0.92, 1.15],
        "materials": [
            {"tex": "handmade_p5w24/sanganer_blockprint_cloth", "color": "#ffffff", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#7c583c", "roughness": 0.82, "metalness": 0.0},
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#2a3e6e", "roughness": 0.55, "metalness": 0.05},
            {"tex": "handmade_p5w24/weathered_precast", "color": "#a8764c", "roughness": 0.72, "metalness": 0.0},
        ],
        "variants": [
            {"name": "indigo_floral", "partColors": ["#ffffff", "#7c583c", "#2a3e6e", "#a8764c"]},
            {"name": "madder_buti", "partColors": ["#f5e2d6", "#6e4c34", "#98322c", "#9c6a42"]},
            {"name": "mustard_jaal", "partColors": ["#f6ecd2", "#755238", "#b88224", "#8e603c"]},
            {"name": "geru_bagru", "partColors": ["#eadcd0", "#65442e", "#7a3028", "#885838"]},
        ],
        "parts": [
            # 4 stout teak legs + stretchers
            {"op": "box", "size": [0.10, 0.76, 0.10], "pos": [-1.25, 0.38, -0.46], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [0.10, 0.76, 0.10], "pos": [-1.25, 0.38,  0.46], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [2.42, 0.07, 0.06], "pos": [0.0, 0.22, -0.46], "mat": 1},
            {"op": "box", "size": [2.42, 0.07, 0.06], "pos": [0.0, 0.22,  0.46], "mat": 1},
            {"op": "box", "size": [0.07, 0.07, 0.88], "pos": [-1.25, 0.22, 0.0], "mat": 1, "mirror": "x"},
            # Heavy plank table top
            {"op": "box", "size": [2.76, 0.06, 1.10], "pos": [0.0, 0.79, 0.0], "mat": 1},
            # Padded Sanganeri printed cotton runner + draped ends
            {"op": "box", "size": [2.50, 0.03, 0.96], "pos": [0.0, 0.835, 0.0], "mat": 0, "uv": {"scale": [2, 1]}},
            {"op": "box", "size": [0.04, 0.30, 0.94], "pos": [-1.36, 0.68, 0.0], "mat": 0},
            {"op": "box", "size": [0.04, 0.24, 0.94], "pos": [ 1.36, 0.71, 0.0], "mat": 0},
            # Wooden dye tray (daab) with pigment pad
            {"op": "box", "size": [0.42, 0.06, 0.34], "pos": [0.85, 0.86, 0.28], "mat": 1},
            {"op": "box", "size": [0.36, 0.03, 0.28], "pos": [0.85, 0.89, 0.28], "mat": 2},
            # 3 carved teak printing blocks (chhapa)
            {"op": "box", "size": [0.14, 0.07, 0.14], "pos": [0.32, 0.88, -0.18], "mat": 3},
            {"op": "box", "size": [0.12, 0.07, 0.12], "pos": [-0.25, 0.88, 0.15], "mat": 3},
            {"op": "box", "size": [0.16, 0.06, 0.12], "pos": [0.55, 0.88, -0.22], "mat": 3},
        ],
        "notes": "Bespoke Sanganer craft-street wooden chhapa block-printing table for Part 5 W24.",
    })

    # 2. Sanganer Handmade Paper Drying Rack
    save_recipe({
        "id": "handmade_p5w24.craft.paper_drying_rack.a",
        "label": "Sanganer Kagzi Paper Drying Rack",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "craft", "sanganer", "exterior", "class:default"],
        "bbox": [2.4, 1.95, 0.90],
        "materials": [
            {"tex": "handmade_p5w24/kagzi_paper_sheet", "color": "#ffffff", "roughness": 0.95, "metalness": 0.0, "side": "double"},
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#94744e", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "raw_cotton", "partColors": ["#ffffff", "#94744e"]},
            {"name": "ochre_tinted", "partColors": ["#efd9b0", "#846442"]},
            {"name": "marigold_petal", "partColors": ["#f5e2ba", "#7c5e3e"]},
        ],
        "parts": [
            # Timber A-frame legs (mirrored X)
            {"op": "box", "size": [0.07, 1.92, 0.07], "pos": [-1.12, 0.96, -0.22], "rot": [8, 0, 0], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [0.07, 1.92, 0.07], "pos": [-1.12, 0.96,  0.22], "rot": [-8, 0, 0], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [0.06, 0.06, 0.66], "pos": [-1.12, 0.55, 0.0], "mat": 1, "mirror": "x"},
            # 3 horizontal bamboo drying bars
            {"op": "cyl", "size": [0.025, 0.025, 2.34], "pos": [0.0, 1.84, 0.0], "rot": [0, 0, 90], "seg": 8, "mat": 1},
            {"op": "cyl", "size": [0.022, 0.022, 2.34], "pos": [0.0, 1.24, -0.14], "rot": [0, 0, 90], "seg": 8, "mat": 1},
            {"op": "cyl", "size": [0.022, 0.022, 2.34], "pos": [0.0, 1.24,  0.14], "rot": [0, 0, 90], "seg": 8, "mat": 1},
            # Hanging cotton-rag paper sheets (upper row)
            {"op": "box", "size": [0.46, 0.52, 0.015], "pos": [-0.76, 1.56, 0.0], "mat": 0},
            {"op": "box", "size": [0.46, 0.50, 0.015], "pos": [-0.24, 1.57, 0.02], "mat": 0},
            {"op": "box", "size": [0.46, 0.52, 0.015], "pos": [ 0.28, 1.56, -0.01], "mat": 0},
            {"op": "box", "size": [0.46, 0.49, 0.015], "pos": [ 0.78, 1.57, 0.01], "mat": 0},
            # Hanging cotton-rag paper sheets (lower rows)
            {"op": "box", "size": [0.48, 0.52, 0.015], "pos": [-0.62, 0.96, -0.15], "mat": 0},
            {"op": "box", "size": [0.48, 0.50, 0.015], "pos": [ 0.02, 0.97, -0.14], "mat": 0},
            {"op": "box", "size": [0.48, 0.52, 0.015], "pos": [ 0.64, 0.96, -0.15], "mat": 0},
            {"op": "box", "size": [0.48, 0.50, 0.015], "pos": [-0.54, 0.97,  0.15], "mat": 0},
            {"op": "box", "size": [0.48, 0.52, 0.015], "pos": [ 0.46, 0.96,  0.15], "mat": 0},
        ],
        "notes": "Bespoke Sanganer Kagzi handmade-paper drying rack for Part 5 W24.",
    })

    # 3. Sanganer Brick Indigo & Madder Dye Vat Cluster
    save_recipe({
        "id": "handmade_p5w24.craft.indigo_vat_cluster.a",
        "label": "Sanganer Brick Indigo & Madder Dye Vats",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "craft", "sanganer", "exterior", "class:default"],
        "bbox": [2.6, 1.15, 1.4],
        "materials": [
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#ffffff", "roughness": 0.90, "metalness": 0.0},
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#1e3264", "roughness": 0.25, "metalness": 0.05},
            {"tex": "handmade_p5w24/dye_vat_plaster", "color": "#8c2624", "roughness": 0.28, "metalness": 0.05},
            {"tex": "handmade_p5w24/sanganer_blockprint_cloth", "color": "#d8d4e8", "roughness": 0.92, "metalness": 0.0},
        ],
        "variants": [
            {"name": "indigo_madder", "partColors": ["#ffffff", "#1e3264", "#8c2624", "#d8d4e8"]},
            {"name": "deep_neel", "partColors": ["#e8d8c8", "#162652", "#283e72", "#c8d0e4"]},
            {"name": "turmeric_geru", "partColors": ["#f0dfd0", "#b87e1c", "#8e3226", "#f2e2be"]},
        ],
        "parts": [
            # Stepped masonry base plinth
            {"op": "box", "size": [2.56, 0.18, 1.36], "pos": [0.0, 0.09, 0.0], "mat": 0},
            {"op": "box", "size": [2.36, 0.62, 1.18], "pos": [0.0, 0.49, 0.0], "mat": 0},
            # Rim curbs around twin dye vats
            {"op": "cyl", "size": [0.48, 0.50, 0.16], "pos": [-0.58, 0.86, 0.0], "seg": 12, "mat": 0},
            {"op": "cyl", "size": [0.48, 0.50, 0.16], "pos": [ 0.58, 0.86, 0.0], "seg": 12, "mat": 0},
            # Liquid indigo & madder vat surfaces
            {"op": "cyl", "size": [0.40, 0.40, 0.04], "pos": [-0.58, 0.93, 0.0], "seg": 12, "mat": 1},
            {"op": "cyl", "size": [0.40, 0.40, 0.04], "pos": [ 0.58, 0.93, 0.0], "seg": 12, "mat": 2},
            # Wooden stirring pole leaning on rim
            {"op": "cyl", "size": [0.025, 0.025, 1.10], "pos": [-0.25, 0.60, 0.48], "rot": [18, 0, -24], "seg": 8, "mat": 0},
            # Wet folded cotton bale waiting to be dipped
            {"op": "box", "size": [0.48, 0.22, 0.38], "pos": [0.02, 0.91, -0.36], "mat": 3},
        ],
        "notes": "Bespoke Sanganer brick-lined indigo and madder dye vat station for Part 5 W24.",
    })

    # 4. Airport Approach Overhead Directional Gantry (Emissive night corridor)
    save_recipe({
        "id": "handmade_p5w24.airport.approach_gantry.a",
        "label": "Jaipur Airport South Approach Gantry",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "airport", "signage", "exterior", "class:detail"],
        "bbox": [9.6, 6.2, 1.1],
        "materials": [
            {"tex": "handmade_p5w24/weathered_precast", "color": "#8c969e", "roughness": 0.48, "metalness": 0.72},
            {"tex": "handmade_p5w24/airport_gantry_sign", "color": "#ffffff", "roughness": 0.35, "metalness": 0.1, "emissive": "#88d4a4", "emissiveIntensity": 1.8},
            {"tex": "handmade_p5w24/weathered_precast", "color": "#c8beb0", "roughness": 0.90, "metalness": 0.0},
            {"color": "#fff2d4", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffdf9e", "emissiveIntensity": 2.6},
        ],
        "variants": [
            {"name": "highway_green", "partColors": ["#8c969e", "#ffffff", "#c8beb0", "#fff2d4"]},
            {"name": "airport_blue", "partColors": ["#7e8a94", "#a8ccff", "#c2b8aa", "#e8f4ff"]},
            {"name": "heritage_pink_trim", "partColors": ["#8c969e", "#ffffff", "#d89c8a", "#ffdf9e"]},
        ],
        "parts": [
            # Concrete column plinths (mirrored X)
            {"op": "box", "size": [0.76, 0.65, 0.76], "pos": [-4.4, 0.325, 0.0], "mat": 2, "mirror": "x"},
            # Twin steel vertical columns
            {"op": "cyl", "size": [0.18, 0.22, 5.45], "pos": [-4.4, 3.35, 0.0], "seg": 10, "mat": 0, "mirror": "x"},
            # Overhead truss chords
            {"op": "box", "size": [9.2, 0.16, 0.16], "pos": [0.0, 5.85, -0.18], "mat": 0},
            {"op": "box", "size": [9.2, 0.16, 0.16], "pos": [0.0, 5.85,  0.18], "mat": 0},
            {"op": "box", "size": [9.2, 0.14, 0.14], "pos": [0.0, 4.95, -0.18], "mat": 0},
            {"op": "box", "size": [9.2, 0.14, 0.14], "pos": [0.0, 4.95,  0.18], "mat": 0},
            # Main reflective illuminated signboards (front & back faces)
            {"op": "box", "size": [6.8, 1.25, 0.12], "pos": [0.0, 5.42, 0.0], "mat": 1},
            # Overhead floodlight strip illuminating the sign at night
            {"op": "box", "size": [5.8, 0.10, 0.22], "pos": [0.0, 6.08, 0.34], "mat": 3},
            {"op": "box", "size": [5.8, 0.10, 0.22], "pos": [0.0, 6.08, -0.34], "mat": 3},
        ],
        "anchors": {"lightEmit": [0.0, 5.9, 0.35]},
        "notes": "Bespoke Jaipur International Airport / Sanganer South directional overhead gantry with night illumination.",
    })

    # 5. Airport Approach Precast Concrete & Chain-Link Security Fence
    save_recipe({
        "id": "handmade_p5w24.airport.perimeter_fence.a",
        "label": "Airport South Perimeter Security Fence",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "airport", "walls_gates", "exterior", "class:default"],
        "bbox": [3.0, 2.40, 0.36],
        "materials": [
            {"tex": "handmade_p5w24/weathered_precast", "color": "#ffffff", "roughness": 0.90, "metalness": 0.0},
            {"tex": "handmade_p5w24/security_mesh_cutout", "color": "#d8e0e6", "roughness": 0.55, "metalness": 0.65, "alphaTest": 0.45, "side": "double"},
            {"tex": "handmade_p5w24/weathered_precast", "color": "#78828a", "roughness": 0.50, "metalness": 0.72},
        ],
        "variants": [
            {"name": "weathered_concrete", "partColors": ["#ffffff", "#d8e0e6", "#78828a"]},
            {"name": "jaipur_pink_base", "partColors": ["#d99e8c", "#d8e0e6", "#78828a"]},
            {"name": "airport_white_band", "partColors": ["#e8e4dc", "#cfd8df", "#6c767e"]},
        ],
        "parts": [
            # Solid precast base wall
            {"op": "box", "size": [2.96, 1.05, 0.22], "pos": [0.0, 0.525, 0.0], "mat": 0},
            # Coping lip
            {"op": "box", "size": [2.98, 0.07, 0.28], "pos": [0.0, 1.08, 0.0], "mat": 0},
            # End concrete pillars
            {"op": "box", "size": [0.24, 2.08, 0.28], "pos": [-1.38, 1.04, 0.0], "mat": 0, "mirror": "x"},
            # Upper chain-link security mesh cutout
            {"op": "plane", "size": [2.56, 0.92], "pos": [0.0, 1.58, 0.0], "mat": 1, "uv": {"scale": [2, 1]}},
            # Top angle-iron rail + Y-arm security brackets
            {"op": "box", "size": [2.96, 0.05, 0.05], "pos": [0.0, 2.06, 0.0], "mat": 2},
            {"op": "box", "size": [0.05, 0.34, 0.05], "pos": [-1.38, 2.22, 0.08], "rot": [28, 0, 0], "mat": 2, "mirror": "x"},
            {"op": "box", "size": [0.05, 0.34, 0.05], "pos": [-1.38, 2.22, -0.08], "rot": [-28, 0, 0], "mat": 2, "mirror": "x"},
            {"op": "box", "size": [2.96, 0.03, 0.03], "pos": [0.0, 2.34, 0.14], "mat": 2},
            {"op": "box", "size": [2.96, 0.03, 0.03], "pos": [0.0, 2.34, -0.14], "mat": 2},
        ],
        "notes": "Grounded precast + chain-link airport approach perimeter security fence for Part 5 W24.",
    })

    # 6. Airport Approach Dual-Arm LED Corridor Mast
    save_recipe({
        "id": "handmade_p5w24.airport.corridor_mast.a",
        "label": "Airport Approach Dual-Arm LED Mast",
        "category": "handmade_p5w24",
        "tags": ["handmade_p5w24", "airport", "lights", "exterior", "class:default"],
        "bbox": [2.6, 8.5, 0.56],
        "materials": [
            {"tex": "handmade_p5w24/weathered_precast", "color": "#9ca6ae", "roughness": 0.42, "metalness": 0.78},
            {"tex": "handmade_p5w24/weathered_precast", "color": "#d6927c", "roughness": 0.75, "metalness": 0.1},
            {"color": "#fff0cc", "roughness": 0.15, "metalness": 0.0, "emissive": "#ffda94", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "galvanized_steel", "partColors": ["#9ca6ae", "#d6927c", "#fff0cc"]},
            {"name": "airport_grey", "partColors": ["#7e8892", "#c8c2b8", "#f0f6ff"]},
            {"name": "heritage_collar", "partColors": ["#8a949c", "#cf7f6c", "#ffd88a"]},
        ],
        "parts": [
            # Chamfered concrete base plinth
            {"op": "box", "size": [0.52, 0.55, 0.52], "pos": [0.0, 0.275, 0.0], "mat": 1},
            # Tapered octagonal steel pole
            {"op": "cyl", "size": [0.075, 0.135, 7.85], "pos": [0.0, 4.45, 0.0], "seg": 8, "mat": 0},
            # Reflective Jaipur-pink mid collar
            {"op": "cyl", "size": [0.125, 0.135, 0.60], "pos": [0.0, 1.80, 0.0], "seg": 8, "mat": 1},
            # Dual cantilevered luminaire arms
            {"op": "box", "size": [1.15, 0.08, 0.08], "pos": [-0.58, 8.28, 0.0], "rot": [0, 0, -10], "mat": 0, "mirror": "x"},
            # LED housings
            {"op": "box", "size": [0.48, 0.10, 0.24], "pos": [-1.06, 8.38, 0.0], "mat": 0, "mirror": "x"},
            # Emissive warm-white LED lenses
            {"op": "box", "size": [0.42, 0.04, 0.18], "pos": [-1.06, 8.32, 0.0], "mat": 2, "mirror": "x"},
        ],
        "anchors": {"lightEmit": [0.0, 8.2, 0.0]},
        "notes": "Dual-arm LED highway corridor light mast for Sanganer & Jaipur Airport South night approach.",
    })

if __name__ == "__main__":
    gen_textures()
    gen_recipes()
    print("Generated 6 textures + 6 handmade_p5w24 recipes.")
