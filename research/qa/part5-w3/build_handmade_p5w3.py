#!/usr/bin/env python3
"""
Part 5 W3 — Author 8 bespoke GTA-6-grade hero recipes in handmade_p5w3
with seamless 128x128 textures in public/assets/objects/tex/handmade_p5w3/.
"""
import os, json, math, random
from PIL import Image, ImageDraw

CAT_DIR = "public/assets/objects/catalog/handmade_p5w3"
TEX_DIR = "public/assets/objects/tex/handmade_p5w3"
os.makedirs(CAT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def make_textures():
    rng = random.Random(503)

    # 1. jaipur_terracotta_arcade.png — authentic Jaipur geru terracotta with white lime arch trim
    im = Image.new("RGB", (128, 128), (182, 106, 86))
    px = im.load()
    for y in range(128):
        for x in range(128):
            n = rng.randint(-12, 12)
            course = -10 if (y % 16 == 0) else 0
            r = max(0, min(255, 182 + n + course))
            g = max(0, min(255, 106 + n // 2 + course))
            b = max(0, min(255, 86 + n // 2 + course))
            px[x, y] = (r, g, b)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 4, 127, 8], fill=(238, 230, 214))
    d.rectangle([0, 118, 127, 122], fill=(238, 230, 214))
    for cx in (32, 96):
        d.arc([cx - 24, 24, cx + 24, 96], 180, 360, fill=(240, 232, 216), width=3)
        d.line([cx - 24, 60, cx - 24, 114], fill=(240, 232, 216), width=2)
        d.line([cx + 24, 60, cx + 24, 114], fill=(240, 232, 216), width=2)
    im.save(f"{TEX_DIR}/jaipur_terracotta_arcade.png")

    # 2. tanka_water_slate.png — deep Jaipur reservoir water with subtle ripples
    im = Image.new("RGB", (128, 128), (28, 62, 76))
    px = im.load()
    for y in range(128):
        for x in range(128):
            wave = int(12 * math.sin(x * 0.19 + y * 0.08) + 8 * math.cos(y * 0.25 - x * 0.1))
            n = rng.randint(-5, 5)
            r = max(0, min(255, 26 + wave // 2 + n))
            g = max(0, min(255, 64 + wave + n))
            b = max(0, min(255, 80 + wave + n))
            px[x, y] = (r, g, b)
    im.save(f"{TEX_DIR}/tanka_water_slate.png")

    # 3. royal_canopy_saffron.png — rich Rajput saffron & crimson striped shamiyana cloth
    im = Image.new("RGB", (128, 128), (196, 98, 36))
    px = im.load()
    for y in range(128):
        for x in range(128):
            stripe = (x // 16) % 2
            base = (196, 98, 34) if stripe == 0 else (154, 42, 34)
            weave = 6 if ((x + y) % 2 == 0) else -6
            n = rng.randint(-6, 6)
            px[x, y] = tuple(max(0, min(255, c + weave + n)) for c in base)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 114, 127, 122], fill=(214, 174, 68))
    im.save(f"{TEX_DIR}/royal_canopy_saffron.png")

    # 4. ghat_sandstone_steps.png — warm weathered buff sandstone ashlar with mossy water line
    im = Image.new("RGB", (128, 128), (192, 162, 118))
    px = im.load()
    for y in range(128):
        for x in range(128):
            row = y // 16
            off = (row % 2) * 16
            mortar = (y % 16 == 0) or ((x + off) % 32 == 0)
            n = rng.randint(-12, 12)
            damp = max(0, (y - 96) / 32.0)
            if mortar:
                c = (132, 114, 86)
            else:
                c = (
                    int(194 * (1 - 0.25 * damp) + n),
                    int(164 * (1 - 0.20 * damp) + n),
                    int(118 * (1 - 0.30 * damp) + n),
                )
            px[x, y] = tuple(max(0, min(255, v)) for v in c)
    im.save(f"{TEX_DIR}/ghat_sandstone_steps.png")


def box(w, h, d, pos, mat, rot=None):
    p = {"op": "box", "size": [round(w, 3), round(h, 3), round(d, 3)], "pos": [round(v, 3) for v in pos], "mat": mat}
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(r_top, r_bot, h, pos, mat, seg=10):
    return {"op": "cyl", "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)], "pos": [round(v, 3) for v in pos], "mat": mat, "seg": seg}


def sph(r, pos, mat, seg=8):
    return {"op": "sphere", "size": [round(r, 3)], "pos": [round(v, 3) for v in pos], "mat": mat, "seg": seg}


def save_recipe(rec):
    path = os.path.join(CAT_DIR, f"{rec['id']}.json")
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    print(f"  wrote {path}")


def build_recipes():
    # 1. Cannonball Rack
    balls_hi = [
        box(2.2, 0.22, 1.4, [0, 0.11, 0], 0),
        box(1.9, 0.18, 1.15, [0, 0.31, 0], 0),
        box(1.75, 0.08, 1.0, [0, 0.44, 0], 2),
        box(0.55, 0.24, 0.06, [0, 0.26, 0.62], 2),
    ]
    for bx in (-0.48, 0.0, 0.48):
        for bz in (-0.24, 0.24):
            balls_hi.append(sph(0.22, [bx, 0.66, bz], 1, seg=6))
    for bx in (-0.24, 0.24):
        balls_hi.append(sph(0.22, [bx, 0.96, 0.0], 1, seg=6))
    balls_hi.append(sph(0.22, [0.0, 1.24, 0.0], 1, seg=6))

    save_recipe({
        "id": "handmade_p5w3.fort.cannonball_rack.a",
        "label": "Jaigarh Cast-Iron Cannonball Pyramid on Sandstone Plinth",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "fort", "jaigarh", "cannon", "military", "class:detail"],
        "bbox": [2.2, 1.46, 1.4],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#c9a678", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/bronze_patina_a", "color": "#2f3338", "roughness": 0.48, "metalness": 0.78},
            {"tex": "heritage/brass_gilded_a", "color": "#c89e3c", "roughness": 0.30, "metalness": 0.85},
        ],
        "variants": [
            {"name": "weathered_iron", "partColors": ["#c9a678", "#2f3338", "#c89e3c"]},
            {"name": "bronze_ordnance", "partColors": ["#b89268", "#4d5542", "#d4ae48"]},
            {"name": "red_sandstone", "partColors": ["#a85c48", "#282b30", "#c49836"]},
        ],
        "parts": balls_hi,
        "lod1": [box(2.2, 0.44, 1.4, [0, 0.22, 0], 0), sph(0.45, [0, 0.85, 0], 1, seg=5)],
        "lod2": [box(2.2, 1.2, 1.4, [0, 0.6, 0], 0)],
        "notes": "Custom P5W3 recipe: cast-iron cannonball pyramid on carved buff-sandstone plinth for Jaivana Bastion and Topkhana Foundry.",
    })

    # 2. Refined Rajput Mashaal Brazier (sleek forged iron fire-bowl + glowing embers, not oversized)
    brazier_hi = [
        box(0.76, 0.20, 0.76, [0, 0.10, 0], 0),
        box(0.58, 0.18, 0.58, [0, 0.29, 0], 0),
        cyl(0.11, 0.15, 0.96, [0, 0.86, 0], 0, seg=8),
        cyl(0.24, 0.16, 0.10, [0, 1.38, 0], 1, seg=8),
        cyl(0.36, 0.22, 0.20, [0, 1.52, 0], 1, seg=10),
        # Forged iron cage bars around the bowl
        *[box(0.04, 0.26, 0.04, [0.28 * math.cos(a), 1.66, 0.28 * math.sin(a)], 1) for a in (0, 1.57, 3.14, 4.71)],
        # Sleek glowing ember core + small tapered flame
        cyl(0.26, 0.22, 0.08, [0, 1.64, 0], 2, seg=8),
        cyl(0.02, 0.14, 0.28, [0, 1.80, 0], 2, seg=8),
    ]
    save_recipe({
        "id": "handmade_p5w3.fort.mashaal_brazier.a",
        "label": "Jaigarh Fort Sandstone & Iron Mashaal Fire Brazier",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "fort", "jaigarh", "light", "night", "class:detail"],
        "bbox": [0.8, 2.0, 0.8],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#c49f72", "roughness": 0.86, "metalness": 0.0},
            {"color": "#262422", "roughness": 0.48, "metalness": 0.78},
            {"color": "#ff8e28", "emissive": "#ff6a10", "emissiveIntensity": 2.4, "roughness": 0.25, "metalness": 0.0},
        ],
        "variants": [
            {"name": "amber_flame", "partColors": ["#c49f72", "#262422", "#ff8e28"]},
            {"name": "red_stone_torch", "partColors": ["#a65a46", "#232120", "#ff9a34"]},
            {"name": "golden_diya", "partColors": ["#d1b386", "#3a3022", "#ffb442"]},
        ],
        "parts": brazier_hi,
        "lod1": [box(0.76, 0.38, 0.76, [0, 0.19, 0], 0), cyl(0.13, 0.13, 1.15, [0, 0.95, 0], 0, seg=6), cyl(0.32, 0.20, 0.24, [0, 1.62, 0], 1, seg=6)],
        "lod2": [box(0.76, 1.6, 0.76, [0, 0.8, 0], 0), box(0.32, 0.32, 0.32, [0, 1.72, 0], 2)],
        "lightEmit": [{"pos": [0, 1.85, 0], "color": "#ff9d3b", "intensity": 2.4, "distance": 14.0}],
        "notes": "Custom P5W3 recipe (Pass 3 refined): sleek forged-iron mashaal brazier with ember bowl and subtle flame for Jaigarh ramparts and courtyards.",
    })

    # 3. Royal Rajput Viewing Canopy / Shamiyana Pavilion
    canopy_hi = [
        box(5.6, 0.28, 5.6, [0, 0.14, 0], 0),
        box(5.2, 0.16, 5.2, [0, 0.36, 0], 0),
        *[cyl(0.15, 0.17, 2.8, [sx, 1.84, sz], 1, seg=8) for sx in (-2.2, 2.2) for sz in (-2.2, 2.2)],
        *[box(0.42, 0.24, 0.42, [sx, 0.56, sz], 0) for sx in (-2.2, 2.2) for sz in (-2.2, 2.2)],
        box(5.4, 0.22, 5.4, [0, 3.30, 0], 1),
        cyl(0.08, 2.75, 1.35, [0, 4.08, 0], 2, seg=4),
        sph(0.20, [0, 4.82, 0], 3, seg=6),
        cyl(0.03, 0.03, 0.65, [0, 2.95, 0], 3, seg=6),
        sph(0.18, [0, 2.55, 0], 4, seg=6),
    ]
    save_recipe({
        "id": "handmade_p5w3.fort.royal_canopy.a",
        "label": "Royal Rajput Saffron Shamiyana Viewing Canopy",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "fort", "jaigarh", "pavilion", "canopy", "class:detail"],
        "bbox": [5.6, 5.05, 5.6],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#d0b288", "roughness": 0.82, "metalness": 0.0},
            {"tex": "heritage/wood_carved_haveli_a", "color": "#7b482e", "roughness": 0.72, "metalness": 0.0},
            {"tex": "handmade_p5w3/royal_canopy_saffron", "color": "#d46c2a", "roughness": 0.85, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#d8ae42", "roughness": 0.28, "metalness": 0.86},
            {"color": "#ffcf70", "emissive": "#ffaa30", "emissiveIntensity": 2.2, "roughness": 0.2, "metalness": 0.0},
        ],
        "variants": [
            {"name": "saffron_royal", "partColors": ["#d0b288", "#7b482e", "#d46c2a", "#d8ae42", "#ffcf70"]},
            {"name": "crimson_darbar", "partColors": ["#c6a47a", "#693b26", "#a8322c", "#d0a438", "#ffc45c"]},
            {"name": "ivory_court", "partColors": ["#dfd2bc", "#7a4e32", "#e2d4b8", "#d8b44c", "#ffe08a"]},
        ],
        "parts": canopy_hi,
        "lod1": [box(5.6, 0.44, 5.6, [0, 0.22, 0], 0), box(5.2, 0.25, 5.2, [0, 3.3, 0], 1), cyl(0.08, 2.75, 1.35, [0, 4.08, 0], 2, seg=4)],
        "lod2": [box(5.6, 4.4, 5.6, [0, 2.2, 0], 2)],
        "lightEmit": [{"pos": [0, 2.55, 0], "color": "#ffbe55", "intensity": 2.2, "distance": 14.0}],
        "notes": "Custom P5W3 recipe: royal Rajput shaded shamiyana canopy with brass finial and warm palace lantern.",
    })

    # 4. Jaigarh Rainwater Tanka Stone Basin
    tanka_hi = [
        box(12.2, 4.6, 12.2, [0, -2.3, 0], 0),  # deep hillside retaining foundation
        box(12.0, 1.15, 0.9, [0, 0.575, -5.55], 0),
        box(12.0, 1.15, 0.9, [0, 0.575, 5.55], 0),
        box(0.9, 1.15, 10.2, [-5.55, 0.575, 0], 0),
        box(0.9, 1.15, 10.2, [5.55, 0.575, 0], 0),
        box(10.6, 0.55, 0.65, [0, 0.275, -4.85], 0),
        box(10.6, 0.55, 0.65, [0, 0.275, 4.85], 0),
        box(10.2, 0.16, 10.2, [0, 0.48, 0], 1),
        *[box(1.15, 1.65, 1.15, [sx, 0.825, sz], 0) for sx in (-5.5, 5.5) for sz in (-5.5, 5.5)],
        *[sph(0.32, [sx, 1.82, sz], 2, seg=6) for sx in (-5.5, 5.5) for sz in (-5.5, 5.5)],
    ]
    save_recipe({
        "id": "handmade_p5w3.fort.tanka_basin.a",
        "label": "Jaigarh Rainwater Tanka Stone Reservoir Basin",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "fort", "jaigarh", "water", "tanka", "class:hero"],
        "bbox": [12.2, 2.15, 12.2],
        "materials": [
            {"tex": "handmade_p5w3/ghat_sandstone_steps", "color": "#c6a476", "roughness": 0.86, "metalness": 0.0},
            {"tex": "handmade_p5w3/tanka_water_slate", "color": "#285e74", "roughness": 0.12, "metalness": 0.18},
            {"tex": "heritage/sandstone_red_a", "color": "#a85642", "roughness": 0.80, "metalness": 0.0},
        ],
        "variants": [
            {"name": "monsoon_full", "partColors": ["#c6a476", "#285e74", "#a85642"]},
            {"name": "winter_clear", "partColors": ["#ccb086", "#224e66", "#b2624c"]},
            {"name": "weathered_stone", "partColors": ["#b4946a", "#306470", "#964c3a"]},
        ],
        "parts": tanka_hi,
        "lod1": [box(12.0, 1.15, 12.0, [0, 0.575, 0], 0), box(10.2, 0.18, 10.2, [0, 1.12, 0], 1)],
        "lod2": [box(12.0, 1.15, 12.0, [0, 0.575, 0], 0)],
        "notes": "Custom P5W3 recipe: stepped stone rainwater catchment tanka reservoir for Jaigarh Fort.",
    })

    # 5. Low-Profile Open-Sightline Man Sagar Lake North Ghat Terrace (Pass 3 refined: NEVER blocks lake/Jal Mahal view!)
    ghat_hi = [
        # Broad open promenade terrace descending gently toward +Z (max step height 0.72m!)
        box(10.0, 0.18, 4.4, [0, 0.09, 0.0], 0),
        box(10.0, 0.18, 3.4, [0, 0.27, -0.5], 0),
        box(10.0, 0.18, 2.4, [0, 0.45, -1.0], 0),
        box(10.0, 0.18, 1.4, [0, 0.63, -1.5], 0),
        # Low carved pink sandstone side wing-piers (height 1.15m so vista stays wide open)
        box(0.72, 1.15, 4.4, [-4.75, 0.575, 0.0], 1),
        box(0.72, 1.15, 4.4, [4.75, 0.575, 0.0], 1),
        # Brass lotus finials & glowing night diya orbs on piers
        sph(0.22, [-4.75, 1.32, 1.8], 2, seg=6),
        sph(0.22, [4.75, 1.32, 1.8], 2, seg=6),
        sph(0.18, [-4.75, 1.32, -1.8], 3, seg=6),
        sph(0.18, [4.75, 1.32, -1.8], 3, seg=6),
    ]
    save_recipe({
        "id": "handmade_p5w3.lake.ghat_terrace_steps.a",
        "label": "Man Sagar Lake North Low-Profile Stepped Sandstone Ghat",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "lake", "ghat", "waterfront", "jaipur", "class:detail"],
        "bbox": [10.3, 1.55, 4.5],
        "materials": [
            {"tex": "handmade_p5w3/ghat_sandstone_steps", "color": "#ceb082", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/sandstone_pink_a", "color": "#bc745e", "roughness": 0.82, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#d6aa3e", "roughness": 0.28, "metalness": 0.85},
            {"color": "#ffbf58", "emissive": "#ff9624", "emissiveIntensity": 2.4, "roughness": 0.2, "metalness": 0.0},
        ],
        "variants": [
            {"name": "buff_ghat", "partColors": ["#ceb082", "#bc745e", "#d6aa3e", "#ffbf58"]},
            {"name": "pink_heritage", "partColors": ["#c69b78", "#b46854", "#cca036", "#ffb64c"]},
            {"name": "weathered_lake", "partColors": ["#baa078", "#a86250", "#c49634", "#ffc866"]},
        ],
        "parts": ghat_hi,
        "lod1": [box(10.0, 0.65, 4.4, [0, 0.325, 0], 0), box(0.72, 1.15, 4.4, [-4.75, 0.575, 0], 1), box(0.72, 1.15, 4.4, [4.75, 0.575, 0], 1)],
        "lod2": [box(10.3, 0.85, 4.4, [0, 0.425, 0], 0)],
        "lightEmit": [{"pos": [0, 1.45, -1.8], "color": "#ffb248", "intensity": 2.0, "distance": 13.0}],
        "notes": "Custom P5W3 recipe (Pass 3 refined): low-profile open-sightline stepped sandstone ghat for Man Sagar Lake North.",
    })

    # 6. Jaipur Terracotta 2-Story Bazaar Veranda Block
    shop_hi = [
        box(8.4, 0.35, 6.2, [0, 0.175, 0], 1),
        box(8.2, 6.4, 4.8, [0, 3.55, -0.6], 0),
        *[box(0.52, 3.0, 0.52, [px, 1.85, 2.55], 0) for px in (-3.6, -1.2, 1.2, 3.6)],
        box(8.5, 0.28, 6.4, [0, 3.45, 0.05], 1),
        box(8.3, 0.95, 0.25, [0, 4.05, 2.65], 1),
        *[box(1.15, 1.55, 0.18, [wx, 5.15, 1.82], 2) for wx in (-2.4, 0.0, 2.4)],
        *[box(1.65, 2.15, 0.18, [wx, 1.48, 1.82], 2) for wx in (-2.4, 0.0, 2.4)],
        box(8.4, 0.72, 0.30, [0, 7.05, 1.75], 1),
        box(8.4, 0.72, 0.30, [0, 7.05, -2.95], 1),
        cyl(0.05, 0.55, 0.75, [-3.6, 7.75, 1.75], 1, seg=8),
        cyl(0.05, 0.55, 0.75, [3.6, 7.75, 1.75], 1, seg=8),
    ]
    save_recipe({
        "id": "handmade_p5w3.bazaar.jaipur_veranda_block.a",
        "label": "Jaipur 2-Story Terracotta Bazaar Arcade & Veranda Block",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "bazaar", "jaipur", "building", "shopfront", "class:hero"],
        "bbox": [8.6, 8.2, 6.5],
        "materials": [
            {"tex": "handmade_p5w3/jaipur_terracotta_arcade", "color": "#b86b58", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/lime_plaster_aged_a", "color": "#e6dcc8", "roughness": 0.86, "metalness": 0.0},
            {"color": "#ffcf76", "emissive": "#ffab38", "emissiveIntensity": 1.6, "roughness": 0.25, "metalness": 0.0},
        ],
        "variants": [
            {"name": "jaipur_geru", "partColors": ["#b86b58", "#e6dcc8", "#ffcf76"]},
            {"name": "ochre_haveli", "partColors": ["#c89458", "#ebe0ca", "#ffd482"]},
            {"name": "sandstone_bazaar", "partColors": ["#be7e62", "#e2d6c0", "#ffc868"]},
        ],
        "parts": shop_hi,
        "lod1": [box(8.4, 6.8, 5.8, [0, 3.4, -0.2], 0), box(8.5, 0.32, 6.4, [0, 3.45, 0.05], 1), box(7.2, 1.4, 0.2, [0, 5.15, 2.7], 2)],
        "lod2": [box(8.4, 7.2, 6.0, [0, 3.6, -0.1], 0)],
        "lightEmit": [{"pos": [0, 2.6, 2.9], "color": "#ffbc58", "intensity": 2.4, "distance": 16.0}],
        "notes": "Custom P5W3 recipe: authentic 2-story Jaipur terracotta bazaar arcade with ground-floor veranda, glowing windows, and chhatri finials.",
    })

    # 7. NEW Hero Recipe: Charan Mandir Hilltop Rajasthani Shikhara Temple
    temple_hi = [
        # Stepped jagati plinth
        box(8.4, 0.50, 8.4, [0, 0.25, 0], 0),
        box(7.4, 0.45, 7.4, [0, 0.725, 0], 0),
        # Sanctum garbhagriha chamber
        box(4.6, 3.8, 4.6, [0, 2.85, -1.0], 1),
        # Pillared front mandapa pavilion
        *[cyl(0.18, 0.22, 3.1, [px, 2.50, pz], 0, seg=8) for px in (-2.2, 2.2) for pz in (1.4, 3.1)],
        box(5.4, 0.35, 3.2, [0, 4.20, 2.1], 2),
        # Mandapa stepped pyramid roof
        box(4.6, 0.45, 2.6, [0, 4.60, 2.1], 1),
        box(3.4, 0.45, 1.9, [0, 5.05, 2.1], 1),
        box(2.0, 0.40, 1.2, [0, 5.48, 2.1], 1),
        # Glowing sanctum entrance doorway
        box(1.4, 2.3, 0.20, [0, 2.10, 1.32], 4),
        # Rising carved Nagara shikhara spire over garbhagriha
        box(4.2, 1.1, 4.2, [0, 5.30, -1.0], 1),
        box(3.5, 1.1, 3.5, [0, 6.40, -1.0], 1),
        box(2.7, 1.1, 2.7, [0, 7.50, -1.0], 1),
        box(1.9, 1.0, 1.9, [0, 8.55, -1.0], 1),
        # Ribbed amalaka disc + gilded kalasha finial
        cyl(0.85, 0.85, 0.42, [0, 9.26, -1.0], 0, seg=12),
        cyl(0.12, 0.40, 0.75, [0, 9.84, -1.0], 3, seg=8),
        sph(0.18, [0, 10.30, -1.0], 3, seg=6),
    ]
    save_recipe({
        "id": "handmade_p5w3.temple.charan_mandir.a",
        "label": "Charan Mandir Hilltop Rajasthani Shikhara Temple",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "temple", "heritage", "jaigarh", "landmark", "class:hero"],
        "bbox": [8.6, 10.6, 8.6],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#cfa978", "roughness": 0.82, "metalness": 0.0},
            {"tex": "heritage/shikhara_stone_a", "color": "#d8be98", "roughness": 0.80, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#b25a46", "roughness": 0.82, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#e0b440", "roughness": 0.25, "metalness": 0.88},
            {"color": "#ffcb6b", "emissive": "#ff9d2e", "emissiveIntensity": 2.2, "roughness": 0.22, "metalness": 0.0},
        ],
        "variants": [
            {"name": "makrana_sandstone", "partColors": ["#cfa978", "#d8be98", "#b25a46", "#e0b440", "#ffcb6b"]},
            {"name": "pink_jaipur_mandir", "partColors": ["#c48a6e", "#d4987e", "#a4503e", "#d8aa38", "#ffc258"]},
            {"name": "ochre_hill_shrine", "partColors": ["#c6a272", "#d2b484", "#9e5440", "#dfb244", "#ffd072"]},
        ],
        "parts": temple_hi,
        "lod1": [box(8.4, 0.95, 8.4, [0, 0.475, 0], 0), box(4.6, 4.0, 4.6, [0, 2.95, -1.0], 1), cyl(0.4, 2.2, 5.0, [0, 7.45, -1.0], 1, seg=4)],
        "lod2": [box(8.4, 4.6, 8.4, [0, 2.3, 0], 1), cyl(0.3, 2.2, 5.2, [0, 7.2, -1.0], 1, seg=4)],
        "lightEmit": [{"pos": [0, 2.6, 2.2], "color": "#ffae3d", "intensity": 2.6, "distance": 18.0}],
        "notes": "Custom P5W3 recipe (Pass 3): authentic Nagara-style Rajasthani hilltop temple with carved shikhara, mandapa, and glowing sanctum for Charan Mandir.",
    })

    # 8. NEW Hero Recipe: Fortified Steep-Slope Overlook Bastion Terrace
    deck_hi = [
        # Deep battered retaining foundation plinth (anchored into steep hillside)
        box(11.6, 2.6, 9.6, [0, 1.30, 0], 0),
        # Upper paved sandstone viewing deck
        box(12.0, 0.32, 10.0, [0, 2.76, 0], 1),
        # Front (+Z) & side crenellated stone parapet walls
        box(11.8, 1.05, 0.55, [0, 3.44, 4.68], 0),
        box(0.55, 1.05, 9.4, [-5.68, 3.44, 0.0], 0),
        box(0.55, 1.05, 9.4, [5.68, 3.44, 0.0], 0),
        # Merlons along front rim
        *[box(0.95, 0.55, 0.55, [mx, 4.24, 4.68], 0) for mx in (-4.8, -3.2, -1.6, 0.0, 1.6, 3.2, 4.8)],
        # Corner lantern piers with glowing finials
        *[box(0.85, 1.75, 0.85, [cx, 3.78, 4.65], 2) for cx in (-5.6, 5.6)],
        *[sph(0.24, [cx, 4.82, 4.65], 3, seg=6) for cx in (-5.6, 5.6)],
    ]
    save_recipe({
        "id": "handmade_p5w3.fort.overlook_bastion_deck.a",
        "label": "Jaigarh Cliffside Fortified Overlook Bastion Terrace",
        "category": "handmade_p5w3",
        "tags": ["handmade_p5w3", "fort", "jaigarh", "terrace", "bastion", "class:hero"],
        "bbox": [12.1, 5.1, 10.1],
        "materials": [
            {"tex": "heritage/fort_rubble_a", "color": "#b49064", "roughness": 0.88, "metalness": 0.0},
            {"tex": "handmade_p5w3/ghat_sandstone_steps", "color": "#cbb084", "roughness": 0.82, "metalness": 0.0},
            {"tex": "heritage/sandstone_red_a", "color": "#a85a46", "roughness": 0.82, "metalness": 0.0},
            {"color": "#ffbc52", "emissive": "#ff8f20", "emissiveIntensity": 2.3, "roughness": 0.22, "metalness": 0.0},
        ],
        "variants": [
            {"name": "aravalli_fort", "partColors": ["#b49064", "#cbb084", "#a85a46", "#ffbc52"]},
            {"name": "buff_citadel", "partColors": ["#c4a072", "#d4ba90", "#b2644e", "#ffc45e"]},
            {"name": "weathered_cliff", "partColors": ["#9e805a", "#baa078", "#924e3c", "#ffb446"]},
        ],
        "parts": deck_hi,
        "lod1": [box(11.8, 2.9, 9.8, [0, 1.45, 0], 0), box(11.8, 1.2, 0.55, [0, 3.5, 4.68], 0)],
        "lod2": [box(12.0, 3.6, 10.0, [0, 1.8, 0], 0)],
        "lightEmit": [{"pos": [0, 4.6, 4.6], "color": "#ffa83b", "intensity": 2.2, "distance": 16.0}],
        "notes": "Custom P5W3 recipe (Pass 3): fortified cliffside retaining bastion terrace with crenellated parapet and lantern piers for Amer Overlook.",
    })


if __name__ == "__main__":
    make_textures()
    build_recipes()
    print("Done building 8 handmade_p5w3 hero recipes + 4 seamless 128px textures.")
