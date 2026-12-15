#!/usr/bin/env python3
"""Generate 8 PBR textures and 18 custom recipes for namespace handmade_p5w21."""
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path("/tmp/p5w21")
TEX_DIR = REPO / "public/assets/objects/tex/handmade_p5w21"
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w21"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def gen_textures():
    rng = random.Random(21026)

    # 1. asphalt_jaipur_a.png
    img = Image.new("RGB", (128, 128))
    px = img.load()
    for y in range(128):
        for x in range(128):
            track = -6 if (22 < x < 48 or 80 < x < 106) else 0
            n = rng.randint(-10, 10)
            speck = 14 if rng.random() < 0.05 else 0
            base = 44 + track + n + speck
            px[x, y] = (clamp(base), clamp(base + 1), clamp(base + 3))
    img.save(TEX_DIR / "asphalt_jaipur_a.png")

    # 2. paver_interlock_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(152, 146, 138))
    for row in range(0, 128, 16):
        off = 8 if (row // 16) % 2 else 0
        for col in range(-16, 144, 16):
            is_band = (col + off) % 64 < 16
            if is_band:
                c = (168 + rng.randint(-6, 6), 96 + rng.randint(-5, 5), 76 + rng.randint(-5, 5))
            else:
                v = 158 + rng.randint(-10, 10)
                c = (v, v - 3, v - 8)
            d.rectangle([col + off + 1, row + 1, col + off + 14, row + 14], fill=c, outline=(105, 100, 94))
    img.save(TEX_DIR / "paver_interlock_a.png")

    # 3. kota_stone_plaza_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(110, 118, 114))
    for r in range(0, 128, 32):
        for c in range(0, 128, 32):
            dv = rng.randint(-8, 8)
            fill = (clamp(124 + dv), clamp(134 + dv), clamp(128 + dv))
            d.rectangle([c + 1, r + 1, c + 30, r + 30], fill=fill, outline=(88, 94, 90))
    px = img.load()
    for y in range(128):
        for x in range(128):
            if rng.random() < 0.25:
                r0, g0, b0 = px[x, y]
                j = rng.randint(-5, 5)
                px[x, y] = (clamp(r0 + j), clamp(g0 + j), clamp(b0 + j))
    img.save(TEX_DIR / "kota_stone_plaza_a.png")

    # 4. sandstone_jaipur_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(142, 92, 74))
    for row in range(0, 128, 16):
        off = 16 if (row // 16) % 2 else 0
        for col in range(-32, 160, 32):
            dv = rng.randint(-9, 9)
            fill = (clamp(192 + dv), clamp(126 + dv // 2), clamp(96 + dv // 2))
            d.rectangle([col + off + 1, row + 1, col + off + 30, row + 14], fill=fill, outline=(128, 84, 68))
    img.save(TEX_DIR / "sandstone_jaipur_a.png")

    # 5. plaster_compound_a.png
    img = Image.new("RGB", (128, 128))
    px = img.load()
    for y in range(128):
        splash = -28 if y > 106 else (-10 if y > 96 else 0)
        for x in range(128):
            n = rng.randint(-6, 6)
            px[x, y] = (clamp(218 + splash + n), clamp(198 + splash + n), clamp(172 + splash + n))
    img.save(TEX_DIR / "plaster_compound_a.png")

    # 6. shop_sign_glow_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(235, 168, 42))
    d.rectangle([4, 4, 123, 123], fill=(208, 52, 38), outline=(255, 224, 128), width=3)
    d.rectangle([14, 24, 114, 30], fill=(255, 244, 200))
    for x in range(18, 110, 10):
        h = rng.randint(18, 28)
        d.rectangle([x, 30, x + 5, 30 + h], fill=(255, 244, 200))
    d.rectangle([18, 76, 110, 84], fill=(255, 220, 96))
    d.rectangle([26, 94, 102, 104], fill=(255, 248, 232))
    img.save(TEX_DIR / "shop_sign_glow_a.png")

    # 7. window_warm_glow_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(54, 46, 40))
    for r in range(2):
        for c in range(3):
            x0, y0 = 6 + c * 40, 8 + r * 58
            glow = (255, 224 - r * 14, 152 - c * 8)
            d.rectangle([x0, y0, x0 + 34, y0 + 50], fill=glow)
            d.rectangle([x0 + 2, y0 + 2, x0 + 32, y0 + 18], fill=(255, 238, 186))
    img.save(TEX_DIR / "window_warm_glow_a.png")

    # 8. park_walkway_red_a.png
    img = Image.new("RGB", (128, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 127, 127], fill=(122, 68, 56))
    for r in range(0, 128, 32):
        off = 16 if (r // 32) % 2 else 0
        for c in range(-32, 160, 32):
            dv = rng.randint(-8, 8)
            fill = (clamp(174 + dv), clamp(94 + dv // 2), clamp(76 + dv // 2))
            d.rectangle([c + off + 1, r + 1, c + off + 30, r + 30], fill=fill, outline=(104, 58, 48))
    img.save(TEX_DIR / "park_walkway_red_a.png")


def make_recipe(rid, label, bbox, materials, parts, variants=None, tags=None, lod1=None, lod2=None):
    rec = {
        "v": 1,
        "id": rid,
        "category": "handmade_p5w21",
        "label": label,
        "bbox": bbox,
        "origin": "ground_center",
        "tags": tags or ["class:default", "p5w21"],
        "materials": materials,
        "parts": parts,
        "lod1": lod1 if lod1 is not None else parts[: max(1, min(4, len(parts)))],
        "lod2": lod2 if lod2 is not None else parts[:1],
        "variants": variants or [
            {"name": "default", "partColors": [None] * len(materials)},
            {"name": "weathered", "partColors": [None] * len(materials)},
        ],
    }
    out = CAT_DIR / f"{rid}.json"
    with open(out, "w") as f:
        json.dump(rec, f, indent=2)
    return out


def gen_recipes():
    T = lambda name: f"handmade_p5w21/{name}"

    # 1-3. Flush asphalt bridges (bbox height = 0.019m <= 0.02m G3a threshold)
    for width, tag_w, label in [
        (14.0, "14m", "4-lane Ajmer Road"),
        (7.0, "7m", "2-lane arterial"),
        (5.0, "5m", "1-lane service"),
    ]:
        mats = [
            {"name": "asphalt", "color": "#383b40", "roughness": 0.88, "metalness": 0.04, "tex": T("asphalt_jaipur_a"), "uvScale": [2.0, 2.0]},
            {"name": "stripe_white", "color": "#e4e0d4", "roughness": 0.72, "metalness": 0.0},
            {"name": "stripe_yellow", "color": "#dfb038", "roughness": 0.72, "metalness": 0.0},
        ]
        parts = [
            {"op": "box", "mat": 0, "pos": [0, 0.008, 0], "size": [width, 0.016, 10.0]},
        ]
        if width >= 7.0:
            parts.append({"op": "box", "mat": 1, "pos": [0, 0.0175, -2.5], "size": [0.16, 0.003, 3.0]})
            parts.append({"op": "box", "mat": 1, "pos": [0, 0.0175, 2.5], "size": [0.16, 0.003, 3.0]})
            parts.append({"op": "box", "mat": 2, "pos": [-(width / 2 - 0.35), 0.0175, 0], "size": [0.14, 0.003, 9.8]})
            parts.append({"op": "box", "mat": 2, "pos": [(width / 2 - 0.35), 0.0175, 0], "size": [0.14, 0.003, 9.8]})
        if width >= 14.0:
            parts.append({"op": "box", "mat": 1, "pos": [-3.5, 0.0175, 0], "size": [0.14, 0.003, 3.6]})
            parts.append({"op": "box", "mat": 1, "pos": [3.5, 0.0175, 0], "size": [0.14, 0.003, 3.6]})
        suffixes = ("a", "b", "c", "d", "e", "f", "g", "h") if tag_w == "5m" else ("a", "b", "c", "d")
        for sfx in suffixes:
            make_recipe(
                f"handmade_p5w21.paving.asphalt_bridge_{tag_w}.{sfx}",
                f"Flush Asphalt Connector ({label} {sfx.upper()})",
                [width, 0.019, 10.0],
                mats,
                parts,
                variants=[
                    {"name": "fresh", "partColors": ["#34373c", "#e8e4d8", "#e6b43a"]},
                    {"name": "worn", "partColors": ["#44464a", "#c8c2b4", "#c49c42"]},
                    {"name": "dusty", "partColors": ["#524e48", "#c0b8a8", "#b8964a"]},
                ],
            )

    # 4. Sidewalk paver apron (.a, .b, .c)
    for sfx in ("a", "b", "c"):
      make_recipe(
        f"handmade_p5w21.paving.sidewalk_paver_10m.{sfx}",
        "Jaipur Interlocking Paver Footpath Apron 10m",
        [2.6, 0.019, 10.0],
        [
            {"name": "paver", "color": "#aba49a", "roughness": 0.86, "metalness": 0.02, "tex": T("paver_interlock_a"), "uvScale": [1.5, 5.0]},
            {"name": "kerb_band", "color": "#b86852", "roughness": 0.84, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [2.6, 0.017, 10.0]},
            {"op": "box", "mat": 1, "pos": [-1.15, 0.0175, 0], "size": [0.28, 0.003, 10.0]},
        ],
        variants=[
            {"name": "grey_terracotta", "partColors": ["#aba49a", "#b86852"]},
            {"name": "warm_sand", "partColors": ["#bfb29e", "#c47a58"]},
        ],
    )

    # 5. Kota stone plaza tile (.a, .b, .c, .d)
    for sfx in ("a", "b", "c", "d"):
      make_recipe(
        f"handmade_p5w21.paving.kota_plaza_12m.{sfx}",
        "Rajasthan Kota Stone Plaza Apron 12x12m",
        [12.0, 0.019, 12.0],
        [
            {"name": "kota", "color": "#8a948e", "roughness": 0.72, "metalness": 0.05, "tex": T("kota_stone_plaza_a"), "uvScale": [4.0, 4.0]},
            {"name": "border_sandstone", "color": "#c88668", "roughness": 0.82, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [12.0, 0.017, 12.0]},
            {"op": "box", "mat": 1, "pos": [0, 0.0175, -5.75], "size": [12.0, 0.003, 0.48]},
            {"op": "box", "mat": 1, "pos": [0, 0.0175, 5.75], "size": [12.0, 0.003, 0.48]},
            {"op": "box", "mat": 1, "pos": [-5.75, 0.0175, 0], "size": [0.48, 0.003, 11.0]},
            {"op": "box", "mat": 1, "pos": [5.75, 0.0175, 0], "size": [0.48, 0.003, 11.0]},
        ],
        variants=[
            {"name": "kota_sage", "partColors": ["#8a948e", "#c88668"]},
            {"name": "kota_blue", "partColors": ["#7e8c92", "#d09272"]},
        ],
    )

    # 6. Park red sandstone walkway
    make_recipe(
        "handmade_p5w21.paving.park_walkway_8m.a",
        "Kanvar Kanan Dholpur Red Sandstone Walkway 8m",
        [2.8, 0.019, 8.0],
        [
            {"name": "red_stone", "color": "#b46250", "roughness": 0.84, "metalness": 0.02, "tex": T("park_walkway_red_a"), "uvScale": [1.5, 4.0]},
            {"name": "cream_edging", "color": "#d6c8b2", "roughness": 0.86, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [2.8, 0.017, 8.0]},
            {"op": "box", "mat": 1, "pos": [-1.28, 0.0175, 0], "size": [0.22, 0.003, 8.0]},
            {"op": "box", "mat": 1, "pos": [1.28, 0.0175, 0], "size": [0.22, 0.003, 8.0]},
        ],
        variants=[
            {"name": "dholpur_red", "partColors": ["#b46250", "#d6c8b2"]},
            {"name": "ochre_flagstone", "partColors": ["#c68a62", "#d4c4aa"]},
        ],
    )

    # 7. Asphalt junction apron
    make_recipe(
        "handmade_p5w21.paving.junction_apron_14m.a",
        "Asphalt Intersection Apron 14x14m",
        [14.0, 0.019, 14.0],
        [
            {"name": "asphalt", "color": "#383b40", "roughness": 0.88, "metalness": 0.04, "tex": T("asphalt_jaipur_a"), "uvScale": [3.0, 3.0]},
            {"name": "stop_bar", "color": "#dcd6c8", "roughness": 0.74, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [14.0, 0.017, 14.0]},
            {"op": "box", "mat": 1, "pos": [0, 0.0175, -6.4], "size": [11.0, 0.003, 0.32]},
            {"op": "box", "mat": 1, "pos": [0, 0.0175, 6.4], "size": [11.0, 0.003, 0.32]},
        ],
        variants=[
            {"name": "highway", "partColors": ["#36393e", "#dcd6c8"]},
            {"name": "colony", "partColors": ["#44464a", "#c8c2b4"]},
        ],
    )

    # 8. Painted kerb + gravel shoulder
    kerb_parts = [
        {"op": "box", "mat": 2, "pos": [0.12, 0.03, 0], "size": [0.30, 0.06, 10.0]},
    ]
    for i in range(10):
        z = -4.5 + i * 1.0
        kerb_parts.append({"op": "box", "mat": 0 if i % 2 == 0 else 1, "pos": [-0.14, 0.08, z], "size": [0.24, 0.16, 0.98]})
    make_recipe(
        "handmade_p5w21.ground.kerb_shoulder_10m.a",
        "Jaipur Painted Black-White Kerb & Gravel Shoulder 10m",
        [0.55, 0.16, 10.0],
        [
            {"name": "kerb_white", "color": "#e2ddd0", "roughness": 0.80, "metalness": 0.0},
            {"name": "kerb_black", "color": "#2b2d30", "roughness": 0.84, "metalness": 0.02},
            {"name": "verge_gravel", "color": "#8e8274", "roughness": 0.94, "metalness": 0.0},
        ],
        kerb_parts,
        lod1=[
            {"op": "box", "mat": 0, "pos": [-0.14, 0.08, 0], "size": [0.24, 0.16, 10.0]},
            {"op": "box", "mat": 2, "pos": [0.12, 0.03, 0], "size": [0.30, 0.06, 10.0]},
        ],
        lod2=[{"op": "box", "mat": 0, "pos": [0, 0.08, 0], "size": [0.55, 0.16, 10.0]}],
        variants=[
            {"name": "bw_highway", "partColors": ["#e2ddd0", "#2b2d30", "#8e8274"]},
            {"name": "yb_urban", "partColors": ["#e2b838", "#2b2d30", "#968a7c"]},
        ],
    )

    # 9. Dressed sandstone retaining wall
    make_recipe(
        "handmade_p5w21.ground.retaining_wall_10m.a",
        "Jaipur Sandstone Slope Retaining Wall 10m",
        [0.8, 1.35, 10.0],
        [
            {"name": "sandstone", "color": "#bc7a5e", "roughness": 0.88, "metalness": 0.02, "tex": T("sandstone_jaipur_a"), "uvScale": [4.0, 1.5]},
            {"name": "coping", "color": "#d8be9e", "roughness": 0.82, "metalness": 0.0},
            {"name": "weep_dark", "color": "#2a2624", "roughness": 0.9, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.62, 0], "size": [0.68, 1.24, 10.0]},
            {"op": "box", "mat": 1, "pos": [0, 1.29, 0], "size": [0.80, 0.12, 10.0]},
            {"op": "box", "mat": 0, "pos": [0, 0.62, -4.75], "size": [0.76, 1.24, 0.45]},
            {"op": "box", "mat": 0, "pos": [0, 0.62, 0.0], "size": [0.76, 1.24, 0.45]},
            {"op": "box", "mat": 0, "pos": [0, 0.62, 4.75], "size": [0.76, 1.24, 0.45]},
            {"op": "box", "mat": 2, "pos": [0.35, 0.35, -2.5], "size": [0.06, 0.14, 0.14]},
            {"op": "box", "mat": 2, "pos": [0.35, 0.35, 2.5], "size": [0.06, 0.14, 0.14]},
        ],
        variants=[
            {"name": "pink_sandstone", "partColors": ["#bc7a5e", "#d8be9e", "#2a2624"]},
            {"name": "grey_rubble", "partColors": ["#8c867e", "#b8b0a4", "#2a2624"]},
        ],
    )

    # 10. Continuous Jaipur colony compound wall
    make_recipe(
        "handmade_p5w21.wall.colony_compound_10m.a",
        "Jaipur Colony Plastered Compound Wall 10m",
        [0.45, 2.05, 10.0],
        [
            {"name": "plaster", "color": "#d8c4a8", "roughness": 0.86, "metalness": 0.0, "tex": T("plaster_compound_a"), "uvScale": [4.0, 1.0]},
            {"name": "plinth_stone", "color": "#a46a54", "roughness": 0.88, "metalness": 0.02, "tex": T("sandstone_jaipur_a"), "uvScale": [4.0, 0.5]},
            {"name": "coping", "color": "#c67e62", "roughness": 0.82, "metalness": 0.0},
        ],
        [
            {"op": "box", "mat": 1, "pos": [0, 0.22, 0], "size": [0.38, 0.44, 10.0]},
            {"op": "box", "mat": 0, "pos": [0, 1.16, 0], "size": [0.28, 1.44, 9.9]},
            {"op": "box", "mat": 2, "pos": [0, 1.94, 0], "size": [0.38, 0.12, 10.0]},
            {"op": "box", "mat": 0, "pos": [0, 1.02, -4.78], "size": [0.42, 2.04, 0.42]},
            {"op": "box", "mat": 0, "pos": [0, 1.02, 0.0], "size": [0.42, 2.04, 0.42]},
            {"op": "box", "mat": 0, "pos": [0, 1.02, 4.78], "size": [0.42, 2.04, 0.42]},
        ],
        variants=[
            {"name": "bani_cream", "partColors": ["#dfd0b8", "#a46a54", "#c67e62"]},
            {"name": "jaipur_pink", "partColors": ["#d69a84", "#985846", "#e4d4c2"]},
            {"name": "mint_plaster", "partColors": ["#c6d4c4", "#8e887e", "#a4b4a2"]},
            {"name": "ochre_sand", "partColors": ["#dec090", "#9e684c", "#c48458"]},
        ],
    )

    # 11. Balaji Mandir terracotta sandstone compound wall with kangura parapet & pillar lanterns
    temple_parts = [
        {"op": "box", "mat": 0, "pos": [0, 1.02, 0], "size": [0.36, 2.04, 10.0]},
        {"op": "box", "mat": 1, "pos": [0, 2.10, 0], "size": [0.46, 0.12, 10.0]},
        {"op": "box", "mat": 0, "pos": [0, 1.12, -4.75], "size": [0.48, 2.24, 0.48]},
        {"op": "box", "mat": 0, "pos": [0, 1.12, 4.75], "size": [0.48, 2.24, 0.48]},
        {"op": "box", "mat": 2, "pos": [0, 2.28, -4.75], "size": [0.16, 0.16, 0.16]},
        {"op": "box", "mat": 2, "pos": [0, 2.28, 4.75], "size": [0.16, 0.16, 0.16]},
    ]
    for k in range(8):
        z = -3.85 + k * 1.1
        temple_parts.append({"op": "box", "mat": 1, "pos": [0, 2.24, z], "size": [0.22, 0.18, 0.55]})
    make_recipe(
        "handmade_p5w21.wall.temple_compound_10m.a",
        "Balaji Mandir Terracotta Sandstone Compound Wall 10m",
        [0.5, 2.36, 10.0],
        [
            {"name": "terracotta_wall", "color": "#c67258", "roughness": 0.84, "metalness": 0.02, "tex": T("sandstone_jaipur_a"), "uvScale": [4.0, 1.2]},
            {"name": "white_trim", "color": "#efe4d4", "roughness": 0.78, "metalness": 0.0},
            {"name": "pillar_lamp", "color": "#fff0c4", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba52", "emissiveIntensity": 2.4},
        ],
        temple_parts,
        lod1=temple_parts[:4],
        lod2=[{"op": "box", "mat": 0, "pos": [0, 1.05, 0], "size": [0.42, 2.1, 10.0]}],
        variants=[
            {"name": "balaji_terracotta", "partColors": ["#c67258", "#efe4d4", "#fff0c4"]},
            {"name": "heritage_ochre", "partColors": ["#d4925c", "#f0e6d2", "#fff0c4"]},
        ],
    )

    # 12. Kanvar Kanan Park dwarf wall + iron railings
    park_parts = [
        {"op": "box", "mat": 0, "pos": [0, 0.36, 0], "size": [0.34, 0.72, 10.0]},
        {"op": "box", "mat": 0, "pos": [0, 0.90, -4.8], "size": [0.38, 1.80, 0.38]},
        {"op": "box", "mat": 0, "pos": [0, 0.90, 0.0], "size": [0.38, 1.80, 0.38]},
        {"op": "box", "mat": 0, "pos": [0, 0.90, 4.8], "size": [0.38, 1.80, 0.38]},
        {"op": "box", "mat": 1, "pos": [0, 1.66, 0], "size": [0.06, 0.06, 9.6]},
        {"op": "box", "mat": 1, "pos": [0, 0.86, 0], "size": [0.06, 0.06, 9.6]},
    ]
    for z in [-4.0, -3.0, -2.0, -1.0, 1.0, 2.0, 3.0, 4.0]:
        park_parts.append({"op": "box", "mat": 1, "pos": [0, 1.26, z], "size": [0.04, 0.92, 0.04]})
    make_recipe(
        "handmade_p5w21.wall.park_railing_10m.a",
        "Kanvar Kanan Park Sandstone Wall & Iron Railing 10m",
        [0.4, 1.85, 10.0],
        [
            {"name": "sandstone", "color": "#c88666", "roughness": 0.86, "metalness": 0.0, "tex": T("sandstone_jaipur_a"), "uvScale": [4.0, 0.8]},
            {"name": "wrought_iron", "color": "#262c28", "roughness": 0.45, "metalness": 0.78},
        ],
        park_parts,
        lod1=park_parts[:6],
        lod2=[{"op": "box", "mat": 0, "pos": [0, 0.36, 0], "size": [0.34, 0.72, 10.0]}],
        variants=[
            {"name": "park_green_iron", "partColors": ["#c88666", "#223428"]},
            {"name": "black_iron", "partColors": ["#c88666", "#242628"]},
        ],
    )

    # 13. Colony / Civic double wrought-iron gate with glowing pillar lanterns
    make_recipe(
        "handmade_p5w21.wall.colony_gate_4m.a",
        "Jaipur Colony & Park Iron Gate with Pillar Lamps",
        [4.2, 2.65, 0.7],
        [
            {"name": "pillar", "color": "#dfd0b8", "roughness": 0.84, "metalness": 0.0, "tex": T("plaster_compound_a"), "uvScale": [1.0, 1.5]},
            {"name": "iron_gate", "color": "#24282e", "roughness": 0.42, "metalness": 0.82},
            {"name": "globe_lamp", "color": "#fff2cc", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbe5c", "emissiveIntensity": 2.6},
            {"name": "brass_accent", "color": "#d4a848", "roughness": 0.32, "metalness": 0.85},
        ],
        [
            {"op": "box", "mat": 0, "pos": [-1.82, 1.18, 0], "size": [0.54, 2.36, 0.54]},
            {"op": "box", "mat": 0, "pos": [1.82, 1.18, 0], "size": [0.54, 2.36, 0.54]},
            {"op": "box", "mat": 2, "pos": [-1.82, 2.49, 0], "size": [0.26, 0.26, 0.26]},
            {"op": "box", "mat": 2, "pos": [1.82, 2.49, 0], "size": [0.26, 0.26, 0.26]},
            {"op": "box", "mat": 1, "pos": [-0.82, 0.96, 0], "size": [1.46, 1.72, 0.08]},
            {"op": "box", "mat": 1, "pos": [0.82, 0.96, 0], "size": [1.46, 1.72, 0.08]},
            {"op": "box", "mat": 3, "pos": [-0.82, 1.05, 0], "size": [1.32, 0.08, 0.10]},
            {"op": "box", "mat": 3, "pos": [0.82, 1.05, 0], "size": [1.32, 0.08, 0.10]},
        ],
        variants=[
            {"name": "cream_black", "partColors": ["#dfd0b8", "#24282e", "#fff2cc", "#d4a848"]},
            {"name": "pink_heritage", "partColors": ["#d69a84", "#222e28", "#fff2cc", "#d4a848"]},
        ],
    )

    # 14. Glowing backlit Jaipur bazaar shopfront fascia sign
    make_recipe(
        "handmade_p5w21.light.shopfront_fascia_6m.a",
        "Illuminated Jaipur Bazaar Shopfront Signboard 6m",
        [6.0, 1.15, 0.35],
        [
            {"name": "frame", "color": "#383c42", "roughness": 0.52, "metalness": 0.72},
            {"name": "sign_glow", "color": "#ffdd88", "roughness": 0.35, "metalness": 0.0, "tex": T("shop_sign_glow_a"), "emissive": "#ff9e38", "emissiveIntensity": 2.2},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.57, -0.04], "size": [6.0, 1.14, 0.24]},
            {"op": "box", "mat": 1, "pos": [0, 0.57, 0.10], "size": [5.84, 0.98, 0.06]},
        ],
        variants=[
            {"name": "saffron_bazaar", "partColors": ["#383c42", "#ffdd88"]},
            {"name": "teal_medical", "partColors": ["#383c42", "#92f0e4"]},
            {"name": "crimson_sweets", "partColors": ["#383c42", "#ff9a8a"]},
            {"name": "amber_dhaba", "partColors": ["#383c42", "#ffd066"]},
        ],
    )

    # 15. Dhaba / Bazaar festoon string lights on twin poles (clean low-poly boxes, <=150 tris)
    str_parts = [
        {"op": "box", "mat": 0, "pos": [-3.88, 1.68, 0], "size": [0.10, 3.36, 0.10]},
        {"op": "box", "mat": 0, "pos": [3.88, 1.68, 0], "size": [0.10, 3.36, 0.10]},
        {"op": "box", "mat": 0, "pos": [0, 3.24, 0], "size": [7.8, 0.04, 0.04]},
    ]
    for i in range(9):
        x = -3.2 + i * 0.8
        sag = 0.24 * (1.0 - ((x / 3.6) ** 2))
        str_parts.append({"op": "box", "mat": 1, "pos": [x, 3.16 - sag, 0], "size": [0.15, 0.15, 0.15]})
    make_recipe(
        "handmade_p5w21.light.dhaba_string_lights_8m.a",
        "Highway Dhaba & Bazaar Warm String Lights 8m",
        [8.0, 3.4, 0.5],
        [
            {"name": "steel_pole", "color": "#3c4046", "roughness": 0.55, "metalness": 0.78},
            {"name": "warm_bulb", "color": "#fff4cc", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffb444", "emissiveIntensity": 3.2},
        ],
        str_parts,
        lod1=str_parts[:6],
        lod2=str_parts[:3],
        variants=[
            {"name": "warm_gold", "partColors": ["#3c4046", "#fff4cc"]},
            {"name": "festive_marigold", "partColors": ["#3c4046", "#ffbe52"]},
        ],
    )

    # 16. Warm lit window module
    make_recipe(
        "handmade_p5w21.light.window_glow_panel.a",
        "Warm Interior Lit Window Module",
        [2.2, 1.6, 0.12],
        [
            {"name": "sill_frame", "color": "#443c36", "roughness": 0.72, "metalness": 0.15},
            {"name": "lit_glass", "color": "#ffe6a8", "roughness": 0.25, "metalness": 0.1, "tex": T("window_warm_glow_a"), "emissive": "#ffba64", "emissiveIntensity": 1.9},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.8, -0.02], "size": [2.2, 1.6, 0.08]},
            {"op": "box", "mat": 1, "pos": [0, 0.8, 0.03], "size": [2.04, 1.44, 0.04]},
        ],
        variants=[
            {"name": "tungsten_warm", "partColors": ["#443c36", "#ffe6a8"]},
            {"name": "soft_cream", "partColors": ["#443c36", "#fff2d0"]},
        ],
    )

    # 17. Streetlight warm ground glow pool
    make_recipe(
        "handmade_p5w21.light.street_pool_warm.a",
        "Streetlight Warm Ground Reflection Pool",
        [4.5, 0.019, 4.5],
        [
            {"name": "pool", "color": "#645644", "roughness": 0.65, "metalness": 0.05, "emissive": "#d48a38", "emissiveIntensity": 0.55, "opacity": 0.35},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.009, 0], "size": [4.2, 0.016, 4.2]},
        ],
        variants=[
            {"name": "sodium_amber", "partColors": ["#645644"]},
            {"name": "led_warm", "partColors": ["#686258"]},
        ],
    )

    # 18. Science Park West Planetarium stepped Kota stone plaza (clean architectural square-terrace)
    make_recipe(
        "handmade_p5w21.civic.planetarium_plaza_ring.a",
        "Science Park West Planetarium Stepped Kota Stone Plaza",
        [18.0, 0.65, 18.0],
        [
            {"name": "kota_plaza", "color": "#8a948e", "roughness": 0.72, "metalness": 0.05, "tex": T("kota_stone_plaza_a"), "uvScale": [6.0, 6.0]},
            {"name": "sandstone_step", "color": "#c88668", "roughness": 0.82, "metalness": 0.0, "tex": T("sandstone_jaipur_a"), "uvScale": [6.0, 0.6]},
            {"name": "brass_inlay", "color": "#d4a848", "roughness": 0.30, "metalness": 0.85},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.08, 0], "size": [17.8, 0.16, 17.8]},
            {"op": "box", "mat": 1, "pos": [0, 0.22, 0], "size": [15.0, 0.14, 15.0]},
            {"op": "box", "mat": 0, "pos": [0, 0.34, 0], "size": [12.4, 0.10, 12.4]},
            {"op": "box", "mat": 1, "pos": [0, 0.44, -8.1], "size": [4.2, 0.42, 0.65]},
            {"op": "box", "mat": 1, "pos": [0, 0.44, 8.1], "size": [4.2, 0.42, 0.65]},
            {"op": "box", "mat": 1, "pos": [-8.1, 0.44, 0], "size": [0.65, 0.42, 4.2]},
            {"op": "box", "mat": 1, "pos": [8.1, 0.44, 0], "size": [0.65, 0.42, 4.2]},
            {"op": "box", "mat": 2, "pos": [0, 0.40, 0], "size": [11.8, 0.03, 11.8]},
        ],
        tags=["class:default", "p5w21"],
        variants=[
            {"name": "kota_sandstone", "partColors": ["#8a948e", "#c88668", "#d4a848"]},
            {"name": "warm_civic", "partColors": ["#929a94", "#d29472", "#d4a848"]},
        ],
    )


if __name__ == "__main__":
    gen_textures()
    gen_recipes()
    print("Generated 8 textures and 18 handmade_p5w21 recipes.")
