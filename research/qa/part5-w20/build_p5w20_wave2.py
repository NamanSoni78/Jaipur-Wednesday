#!/usr/bin/env python3
"""Wave 2 custom catalog expansion for z25 (handmade_p5w20):
Adds 2 bespoke 128x128 textures + 5 hero Jaipur architectural & street modules
matching exact Part-1 object recipe schema (qa_objects.py: 0 errors, 0 warnings).
"""
import json, math, random
from pathlib import Path
from PIL import Image

REPO = Path("/tmp/w20")
TEX_DIR = REPO / "public/assets/objects/tex/handmade_p5w20"
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w20"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def make_textures():
    rng = random.Random(202520)

    # 1. jaipur_bazaar_awning_a.png — woven saffron, crimson & cream Jaipur bazaar awning cloth
    img = Image.new("RGB", (128, 128))
    px = img.load()
    for y in range(128):
        for x in range(128):
            stripe = (x // 16) % 4
            base = [(198, 62, 46), (232, 168, 56), (242, 228, 198), (178, 54, 48)][stripe]
            weave = ((x % 2) * 5 - 2) + ((y % 2) * 4 - 2) + rng.randint(-6, 6)
            fade = int(8 * math.sin(y * 0.08))
            px[x, y] = tuple(max(0, min(255, c + weave + fade)) for c in base)
    img.save(TEX_DIR / "jaipur_bazaar_awning_a.png")

    # 2. jaipur_carved_sandstone_a.png — carved pink-terracotta sandstone blocks with white lime trim
    img2 = Image.new("RGB", (128, 128))
    px2 = img2.load()
    for y in range(128):
        row = y // 16
        for x in range(128):
            ox = (x + (row % 2) * 16) % 32
            oy = y % 16
            if oy == 0 or ox == 0:
                base = (162, 98, 82)
            elif y in (6, 7, 120, 121):
                base = (240, 232, 218)
            else:
                base = (212, 134, 108)
            grain = rng.randint(-9, 9) + int(6 * math.sin((x + y) * 0.17))
            px2[x, y] = tuple(max(0, min(255, c + grain)) for c in base)
    img2.save(TEX_DIR / "jaipur_carved_sandstone_a.png")
    print("Generated 2 bespoke 128x128 textures.")


def box(pos, size, mat, rot=None):
    p = {"op": "box", "pos": pos, "size": size, "mat": mat}
    if rot:
        p["rot"] = rot
    return p


def cyl(pos, r, h, mat, segs=10):
    return {"op": "cyl", "pos": pos, "size": [r, r, h], "mat": mat, "segs": segs}


def sph(pos, r, mat, segs=12):
    return {"op": "sphere", "pos": pos, "size": [r], "mat": mat, "segs": segs}


def save_recipe(rec):
    out = CAT_DIR / f"{rec['id']}.json"
    out.write_text(json.dumps(rec, indent=2))
    print(f"Wrote {out.name} ({len(rec['parts'])} parts)")


def build_recipes():
    # 1. handmade_p5w20.heritage.bazaar_arcade_block.a — 2-story Jaipur Bazaar Arcade Block
    mats1 = [
        {"tex": "handmade_p5w20/jaipur_haveli_pink_a", "color": "#c9745d", "roughness": 0.86, "metalness": 0.0},
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#d4866c", "roughness": 0.82, "metalness": 0.0},
        {"color": "#8e7b6e", "roughness": 0.90, "metalness": 0.0},
        {"color": "#f2eadc", "roughness": 0.78, "metalness": 0.0},
        {"tex": "handmade_p5w20/jaipur_bazaar_awning_a", "color": "#d66838", "roughness": 0.85, "metalness": 0.0},
        {"color": "#ffcf86", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 1.6},
        {"color": "#fff2d0", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffd070", "emissiveIntensity": 1.8},
    ]
    parts1 = [
        box([0.0, 0.25, 0.0], [7.90, 0.50, 5.40], 2),
        box([0.0, 3.80, -0.35], [7.80, 6.60, 4.50], 0),
        box([-3.52, 1.95, 2.22], [0.70, 3.00, 0.70], 1),
        box([-1.18, 1.95, 2.22], [0.66, 3.00, 0.70], 1),
        box([1.18, 1.95, 2.22], [0.66, 3.00, 0.70], 1),
        box([3.52, 1.95, 2.22], [0.70, 3.00, 0.70], 1),
        box([-2.35, 1.80, 1.88], [1.62, 2.50, 0.14], 5),
        box([0.0, 1.80, 1.88], [1.62, 2.50, 0.14], 5),
        box([2.35, 1.80, 1.88], [1.62, 2.50, 0.14], 5),
        box([-2.35, 3.20, 2.42], [1.88, 0.16, 0.88], 4, [0.20, 0.0, 0.0]),
        box([0.0, 3.20, 2.42], [1.88, 0.16, 0.88], 4, [0.20, 0.0, 0.0]),
        box([2.35, 3.20, 2.42], [1.88, 0.16, 0.88], 4, [0.20, 0.0, 0.0]),
        box([0.0, 3.55, 2.34], [7.88, 0.22, 0.56], 3),
        box([0.0, 3.82, 2.46], [7.90, 0.16, 0.76], 1, [0.14, 0.0, 0.0]),
        box([0.0, 4.20, 2.16], [4.60, 0.56, 0.14], 6),
        box([-2.35, 5.45, 2.08], [1.68, 1.72, 0.48], 1),
        box([2.35, 5.45, 2.08], [1.68, 1.72, 0.48], 1),
        box([-2.35, 5.45, 2.34], [1.02, 1.12, 0.08], 5),
        box([0.0, 5.45, 1.92], [1.18, 1.22, 0.08], 5),
        box([2.35, 5.45, 2.34], [1.02, 1.12, 0.08], 5),
        box([0.0, 6.95, 2.06], [7.90, 0.24, 0.68], 3),
        box([0.0, 7.24, 1.92], [7.82, 0.34, 0.32], 1),
        box([-3.1, 7.46, 1.92], [0.54, 0.22, 0.26], 3),
        box([-1.55, 7.46, 1.92], [0.54, 0.22, 0.26], 3),
        box([0.0, 7.46, 1.92], [0.54, 0.22, 0.26], 3),
        box([1.55, 7.46, 1.92], [0.54, 0.22, 0.26], 3),
        box([3.1, 7.46, 1.92], [0.54, 0.22, 0.26], 3),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.bazaar_arcade_block.a",
        "label": "Jaipur Pink City Two-Storey Bazaar Arcade Block",
        "category": "handmade_p5w20",
        "tags": ["building", "bazaar", "arcade", "heritage", "jaipur_pink", "z25", "exterior", "class:major"],
        "bbox": [8.0, 7.65, 6.0],
        "materials": mats1,
        "parts": parts1,
        "anchors": {"lightEmit": [0.0, 3.4, 2.65]},
        "variants": [
            {"name": "terracotta_pink", "partColors": ["#c9745d", "#d4866c", "#8e7b6e", "#f2eadc", "#d66838", "#ffcf86", "#fff2d0"]},
            {"name": "ochre_sandstone", "partColors": ["#d69a62", "#dfb07a", "#8d7c6a", "#f4ecd8", "#d47c32", "#ffda92", "#fff4d6"]},
            {"name": "weathered_rose", "partColors": ["#b8685c", "#c67b6d", "#84746a", "#ece4d8", "#c25842", "#ffc67a", "#ffebd0"]},
            {"name": "festival_pink", "partColors": ["#da7d6e", "#e09080", "#927e74", "#f8f2e8", "#e2683a", "#ffd88a", "#fff6d8"]},
        ],
    })

    # 2. handmade_p5w20.heritage.raja_park_plaza_block.a — 3-story Raja Park commercial block
    mats2 = [
        {"tex": "handmade_p5w20/raja_park_stucco_a", "color": "#e6d8be", "roughness": 0.84, "metalness": 0.0},
        {"color": "#b86b52", "roughness": 0.80, "metalness": 0.0},
        {"color": "#7f7a72", "roughness": 0.90, "metalness": 0.0},
        {"color": "#2f3338", "roughness": 0.55, "metalness": 0.60},
        {"color": "#1e5da8", "roughness": 0.45, "metalness": 0.0},
        {"color": "#ffe2a6", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba55", "emissiveIntensity": 1.6},
        {"color": "#f0f6ff", "roughness": 0.25, "metalness": 0.0, "emissive": "#9ad0ff", "emissiveIntensity": 1.5},
    ]
    parts2 = [
        box([0.0, 0.22, 0.0], [8.88, 0.44, 5.72], 2),
        box([0.0, 4.55, -0.22], [8.76, 8.20, 5.14], 0),
        box([-4.02, 1.85, 2.44], [0.64, 2.84, 0.50], 1),
        box([0.0, 1.85, 2.44], [0.64, 2.84, 0.50], 1),
        box([4.02, 1.85, 2.44], [0.64, 2.84, 0.50], 1),
        box([-2.0, 1.80, 2.38], [3.16, 2.48, 0.12], 5),
        box([2.0, 1.80, 2.38], [3.16, 2.48, 0.12], 5),
        box([0.0, 3.42, 2.52], [8.86, 0.30, 0.52], 1),
        box([0.0, 3.84, 2.70], [5.70, 0.56, 0.14], 6),
        box([0.0, 5.96, 2.52], [8.82, 0.20, 0.58], 1),
        box([0.0, 6.42, 2.74], [8.64, 0.70, 0.08], 3),
        box([-2.48, 4.94, 2.36], [1.88, 1.32, 0.10], 5),
        box([2.48, 4.94, 2.36], [1.88, 1.32, 0.10], 5),
        box([-2.48, 7.34, 2.36], [1.88, 1.32, 0.10], 5),
        box([2.48, 7.34, 2.36], [1.88, 1.32, 0.10], 5),
        box([0.0, 8.86, -0.18], [8.80, 0.50, 5.20], 1),
        box([-2.20, 9.25, -1.15], [2.16, 0.62, 1.96], 0),
        cyl([2.20, 9.25, -1.00], 0.56, 0.66, 4, segs=10),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.raja_park_plaza_block.a",
        "label": "Raja Park Three-Storey Commercial Shophouse Block",
        "category": "handmade_p5w20",
        "tags": ["building", "commercial", "shophouse", "raja_park", "z25", "exterior", "class:major"],
        "bbox": [9.0, 9.7, 6.0],
        "materials": mats2,
        "parts": parts2,
        "anchors": {"lightEmit": [0.0, 3.6, 2.85]},
        "variants": [
            {"name": "cream_terracotta", "partColors": ["#e6d8be", "#b86b52", "#7f7a72", "#2f3338", "#1e5da8", "#ffe2a6", "#f0f6ff"]},
            {"name": "warm_sand", "partColors": ["#dec49c", "#a95f44", "#7a746c", "#2d3136", "#1d589e", "#ffda92", "#fff0d0"]},
            {"name": "sage_modern", "partColors": ["#cfd6c4", "#7a8676", "#767874", "#2b2f34", "#2162b0", "#ffe6b2", "#e8f4ff"]},
            {"name": "blush_stucco", "partColors": ["#e4c8be", "#b86a62", "#827874", "#32353a", "#1e5da8", "#ffdfa0", "#fff2dc"]},
        ],
    })

    # 3. handmade_p5w20.heritage.galtaji_temple_pavilion.a — Stepped Galtaji sandstone pavilion
    mats3 = [
        {"tex": "handmade_p5w20/aravalli_rubble_stone_a", "color": "#8b7c6e", "roughness": 0.90, "metalness": 0.0},
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#c97458", "roughness": 0.84, "metalness": 0.0},
        {"color": "#efe5d4", "roughness": 0.76, "metalness": 0.0},
        {"color": "#f6f2ea", "roughness": 0.38, "metalness": 0.0},
        {"color": "#e2b242", "roughness": 0.30, "metalness": 0.78},
        {"color": "#ffbd59", "roughness": 0.25, "metalness": 0.0, "emissive": "#ff9524", "emissiveIntensity": 1.9},
    ]
    parts3 = [
        box([0.0, 0.22, 0.0], [6.70, 0.44, 5.70], 0),
        box([0.0, 0.62, 0.0], [5.80, 0.36, 4.80], 1),
        cyl([-2.20, 2.35, 1.80], 0.28, 3.10, 1, segs=10),
        cyl([2.20, 2.35, 1.80], 0.28, 3.10, 1, segs=10),
        cyl([-2.20, 2.35, -1.80], 0.28, 3.10, 1, segs=10),
        cyl([2.20, 2.35, -1.80], 0.28, 3.10, 1, segs=10),
        box([0.0, 2.35, -1.92], [4.36, 3.10, 0.54], 1),
        box([0.0, 1.85, -1.52], [1.56, 1.76, 0.24], 5),
        box([0.0, 4.10, 0.0], [5.32, 0.42, 4.32], 1),
        box([0.0, 4.38, 0.0], [6.00, 0.18, 5.00], 2),
        cyl([0.0, 4.82, 0.0], 1.62, 0.72, 1, segs=12),
        sph([0.0, 5.72, 0.0], 1.44, 3, segs=12),
        cyl([0.0, 7.08, 0.0], 0.14, 0.50, 4, segs=8),
    ]
    save_recipe({
        "id": "handmade_p5w20.heritage.galtaji_temple_pavilion.a",
        "label": "Galtaji Aravalli Sandstone Temple Pavilion",
        "category": "handmade_p5w20",
        "tags": ["heritage", "temple", "pavilion", "galtaji", "z25", "exterior", "class:hero"],
        "bbox": [7.0, 7.5, 6.0],
        "materials": mats3,
        "parts": parts3,
        "anchors": {"lightEmit": [0.0, 2.2, 0.0]},
        "variants": [
            {"name": "galtaji_pink", "partColors": ["#8b7c6e", "#c97458", "#efe5d4", "#f6f2ea", "#e2b242", "#ffbd59"]},
            {"name": "surya_ochre", "partColors": ["#8e806e", "#d49860", "#f2ead8", "#f8f4ec", "#e8ba46", "#ffc864"]},
            {"name": "aged_aravalli", "partColors": ["#7b6e62", "#b46854", "#e4dac8", "#ece6dc", "#d4a43a", "#ffb44c"]},
            {"name": "marble_shrine", "partColors": ["#8a7e72", "#d88a72", "#f6f0e6", "#ffffff", "#ebc04e", "#ffd072"]},
        ],
    })

    # 4. handmade_p5w20.street.bazaar_canopy_stall.a — Colorful Jaipur street bazaar stall
    mats4 = [
        {"color": "#7c5234", "roughness": 0.86, "metalness": 0.0},
        {"tex": "handmade_p5w20/jaipur_bazaar_awning_a", "color": "#d86438", "roughness": 0.84, "metalness": 0.0},
        {"color": "#e59824", "roughness": 0.80, "metalness": 0.0},
        {"color": "#c92d68", "roughness": 0.78, "metalness": 0.0},
        {"color": "#24888e", "roughness": 0.78, "metalness": 0.0},
        {"color": "#ffe296", "roughness": 0.20, "metalness": 0.0, "emissive": "#ffb840", "emissiveIntensity": 2.0},
    ]
    parts4 = [
        cyl([-1.52, 1.25, 0.92], 0.06, 2.50, 0, segs=6),
        cyl([1.52, 1.25, 0.92], 0.06, 2.50, 0, segs=6),
        cyl([-1.52, 1.35, -0.92], 0.06, 2.70, 0, segs=6),
        cyl([1.52, 1.35, -0.92], 0.06, 2.70, 0, segs=6),
        box([0.0, 2.66, 0.0], [3.46, 0.14, 2.24], 1, [0.10, 0.0, 0.0]),
        box([0.0, 0.48, 0.24], [2.96, 0.96, 0.92], 0),
        box([-0.92, 1.14, 0.28], [0.68, 0.36, 0.56], 2),
        box([0.0, 1.14, 0.28], [0.68, 0.36, 0.56], 3),
        box([0.92, 1.14, 0.28], [0.68, 0.36, 0.56], 4),
        box([0.0, 2.28, 0.32], [0.22, 0.28, 0.22], 5),
    ]
    save_recipe({
        "id": "handmade_p5w20.street.bazaar_canopy_stall.a",
        "label": "Jaipur Street Bazaar Striped Canopy Stall",
        "category": "handmade_p5w20",
        "tags": ["street", "market", "bazaar", "stall", "z25", "exterior"],
        "bbox": [3.6, 2.95, 2.5],
        "materials": mats4,
        "parts": parts4,
        "anchors": {"lightEmit": [0.0, 2.2, 0.35]},
        "variants": [
            {"name": "saffron_crimson", "partColors": ["#7c5234", "#d86438", "#e59824", "#c92d68", "#24888e", "#ffe296"]},
            {"name": "marigold_indigo", "partColors": ["#724c30", "#d89c36", "#d85032", "#2b5aa0", "#388e5c", "#ffe6a0"]},
            {"name": "rose_textiles", "partColors": ["#845a3a", "#cc4c54", "#e8b434", "#d43884", "#287696", "#ffde8c"]},
            {"name": "spice_merchant", "partColors": ["#6c462c", "#c85e32", "#d87a1c", "#b82828", "#6c8c2c", "#ffe08e"]},
        ],
    })

    # 5. handmade_p5w20.street.planter_bougainvillea_3m.a — Pink sandstone planter + bougainvillea
    mats5 = [
        {"tex": "handmade_p5w20/jaipur_carved_sandstone_a", "color": "#cc7c64", "roughness": 0.85, "metalness": 0.0},
        {"color": "#4f3a2a", "roughness": 0.96, "metalness": 0.0},
        {"color": "#386e34", "roughness": 0.82, "metalness": 0.0},
        {"color": "#d8287c", "roughness": 0.72, "metalness": 0.0},
        {"color": "#f05ea4", "roughness": 0.72, "metalness": 0.0},
    ]
    parts5 = [
        box([0.0, 0.34, 0.0], [3.04, 0.68, 1.12], 0),
        box([0.0, 0.64, 0.0], [2.78, 0.10, 0.88], 1),
        box([-0.82, 1.12, 0.0], [1.02, 0.88, 0.86], 2, [0.0, 0.25, 0.0]),
        box([0.0, 1.28, 0.0], [1.18, 1.05, 0.94], 2, [0.0, -0.18, 0.0]),
        box([0.82, 1.12, 0.0], [1.02, 0.88, 0.86], 2, [0.0, 0.32, 0.0]),
        box([-0.92, 1.54, 0.16], [0.58, 0.46, 0.54], 3, [0.15, 0.4, 0.0]),
        box([-0.14, 1.82, 0.10], [0.64, 0.52, 0.58], 4, [-0.1, 0.2, 0.1]),
        box([0.74, 1.56, -0.10], [0.60, 0.48, 0.54], 3, [0.1, -0.35, 0.0]),
        box([0.24, 1.48, 0.24], [0.48, 0.40, 0.46], 4, [0.0, 0.5, 0.1]),
        box([-0.48, 1.66, -0.18], [0.50, 0.42, 0.46], 3, [0.1, 0.15, 0.0]),
    ]
    save_recipe({
        "id": "handmade_p5w20.street.planter_bougainvillea_3m.a",
        "label": "Carved Sandstone Bougainvillea Street Planter",
        "category": "handmade_p5w20",
        "tags": ["street", "planter", "vegetation", "bougainvillea", "z25", "exterior"],
        "bbox": [3.2, 2.3, 1.4],
        "materials": mats5,
        "parts": parts5,
        "variants": [
            {"name": "magenta_bloom", "partColors": ["#cc7c64", "#4f3a2a", "#386e34", "#d8287c", "#f05ea4"]},
            {"name": "coral_bloom", "partColors": ["#cc7c64", "#4f3a2a", "#3c7436", "#e44c38", "#f48454"]},
            {"name": "white_jasmine", "partColors": ["#c6765e", "#4b3828", "#346830", "#f4f0e4", "#fff8ea"]},
            {"name": "royal_purple", "partColors": ["#d2846c", "#4f3a2a", "#366c32", "#9e2488", "#c852b4"]},
        ],
    })


if __name__ == "__main__":
    make_textures()
    build_recipes()
