#!/usr/bin/env python3
"""
Pass-6 Stage 1: High-Craft Architectural, Hero Landmark & Compact Streetscape Upgrade for z13.
- Generates 5 crisp 64x64 seamless textures in public/assets/objects/tex/handmade_p5w9/ (0 warnings in tex:qa)
- Upgrades handmade_p5w9.hero.kanwatia_fountain -> 8.6m tall grand Rajasthani Chhatri + 3-tier lotus fountain
- Upgrades handmade_z13.hero.sarua_haveli_gatehouse -> 3D cusped torana arch + twin projecting jharokha balconies
- Upgrades handmade_z13.hero.imperial_hospital_main -> glass curtain-wall bays + horizontal brise-soleil + rooftop beacon
- Upgrades all non-hero handmade_z13 buildings -> 3D corner pilasters, projecting chajjas & cornices (preserving original bbox!)
- Creates 3 compact streetscape recipes in handmade_p5w9/:
  * handmade_p5w9.street.sidewalk_neem_planter (bbox 2.6 x 5.4 x 2.6, 3 variants: neem, amaltas, gulmohar)
  * handmade_p5w9.bazaar.bazaar_canopy_stall (bbox 2.8 x 2.75 x 1.9, 4 vibrant awning variants)
  * handmade_p5w9.street.bazaar_flag_pole (bbox 1.1 x 4.8 x 0.9, 3 festive pennant variants)
"""
import json, math, os, random
from PIL import Image, ImageDraw

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
TEX_DIR = os.path.join(REPO, "public/assets/objects/tex/handmade_p5w9")
Z13_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_z13")
P5_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_p5w9")


def generate_textures():
    os.makedirs(TEX_DIR, exist_ok=True)
    rng = random.Random(609)

    # 1. jaipur_plinth_stone_a.png (64x64 dressed Rajasthani sandstone ashlar)
    img = Image.new("RGB", (64, 64), (144, 124, 108))
    courses = [(0, 16), (16, 32), (32, 48), (48, 64)]
    for ci, (y0, y1) in enumerate(courses):
        offset = (ci % 2) * 16
        for bx in range(-16, 64, 32):
            x0 = (bx + offset) % 64
            base_r = rng.randint(142, 174)
            base_g = rng.randint(114, 138)
            base_b = rng.randint(96, 118)
            for py in range(y0 + 1, y1 - 1):
                for dx in range(30):
                    px = (x0 + 1 + dx) % 64
                    n = rng.randint(-9, 9)
                    bevel = 10 if py == y0 + 1 else (-10 if py == y1 - 2 else 0)
                    img.putpixel((px, py), (
                        max(0, min(255, base_r + n + bevel)),
                        max(0, min(255, base_g + n + bevel)),
                        max(0, min(255, base_b + n + bevel)),
                    ))
            for dx in range(32):
                px = (x0 + dx) % 64
                img.putpixel((px, y0), (84, 72, 64))
                img.putpixel((px, y1 - 1), (98, 86, 78))
            for py in range(y0, y1):
                img.putpixel((x0 % 64, py), (82, 70, 62))
    img.save(os.path.join(TEX_DIR, "jaipur_plinth_stone_a.png"), optimize=True)

    # 2. bazaar_sign_strip_a.png (64x64 crisp painted Jaipur bazaar signboard)
    img2 = Image.new("RGB", (64, 64), (246, 236, 210))
    d2 = ImageDraw.Draw(img2)
    d2.rectangle([0, 0, 63, 7], fill=(182, 44, 36))
    d2.rectangle([0, 8, 63, 12], fill=(236, 162, 42))
    d2.rectangle([0, 52, 63, 56], fill=(236, 162, 42))
    d2.rectangle([0, 57, 63, 63], fill=(182, 44, 36))
    d2.line([3, 20, 60, 20], fill=(22, 42, 104), width=2)
    for sx in range(6, 57, 7):
        h = rng.randint(12, 17)
        d2.rectangle([sx, 21, sx + 3, 21 + h], fill=(22, 42, 104))
        d2.rectangle([sx + 2, 25, sx + 5, 30], fill=(178, 36, 30))
    d2.line([8, 44, 55, 44], fill=(178, 36, 30), width=2)
    for sx in range(10, 54, 5):
        d2.rectangle([sx, 45, sx + 2, 49], fill=(34, 56, 112))
    img2.save(os.path.join(TEX_DIR, "bazaar_sign_strip_a.png"), optimize=True)

    # 3. bougainvillea_hedge_a.png (64x64 lush green foliage + magenta & marigold blooms)
    img3 = Image.new("RGB", (64, 64), (42, 88, 38))
    for y in range(64):
        for x in range(64):
            img3.putpixel((x, y), (
                rng.randint(28, 56),
                rng.randint(72, 122),
                rng.randint(24, 48),
            ))
    d3 = ImageDraw.Draw(img3)
    for _ in range(110):
        x, y = rng.randint(0, 60), rng.randint(0, 60)
        d3.ellipse([x, y, x + 4, y + 3], fill=(rng.randint(52, 82), rng.randint(118, 158), rng.randint(38, 62)))
    for _ in range(34):
        x, y = rng.randint(1, 58), rng.randint(1, 58)
        d3.ellipse([x, y, x + 5, y + 4], fill=(rng.randint(212, 245), rng.randint(32, 74), rng.randint(120, 162)))
    for _ in range(18):
        x, y = rng.randint(1, 59), rng.randint(1, 59)
        d3.ellipse([x, y, x + 4, y + 3], fill=(rng.randint(238, 255), rng.randint(150, 190), rng.randint(20, 44)))
    img3.save(os.path.join(TEX_DIR, "bougainvillea_hedge_a.png"), optimize=True)

    # 4. jaipur_jharokha_carved_a.png (64x64 carved sandstone jali lattice & cusped arch)
    img4 = Image.new("RGB", (64, 64), (206, 134, 112))
    d4 = ImageDraw.Draw(img4)
    d4.rectangle([8, 10, 55, 58], fill=(64, 38, 34))
    d4.rectangle([2, 2, 61, 61], outline=(244, 232, 218), width=2)
    d4.rectangle([6, 6, 57, 59], outline=(168, 92, 74), width=2)
    d4.pieslice([8, 8, 55, 36], 180, 360, fill=(214, 142, 118), outline=(244, 232, 218))
    d4.ellipse([18, 14, 45, 34], fill=(56, 32, 28))
    for gy in range(28, 57, 6):
        d4.line([10, gy, 53, gy], fill=(198, 126, 104), width=1)
    for gx in range(12, 54, 6):
        d4.line([gx, 26, gx, 57], fill=(198, 126, 104), width=1)
    d4.rectangle([22, 30, 41, 46], fill=(118, 76, 52))
    for gy in range(30, 48, 4):
        d4.line([22, gy, 41, gy], fill=(196, 124, 102), width=1)
    for gx in range(24, 42, 4):
        d4.line([gx, 30, gx, 46], fill=(196, 124, 102), width=1)
    img4.save(os.path.join(TEX_DIR, "jaipur_jharokha_carved_a.png"), optimize=True)

    # 5. hospital_glass_curtain_a.png (64x64 modern architectural teal glass + silver mullions)
    img5 = Image.new("RGB", (64, 64), (48, 118, 134))
    d5 = ImageDraw.Draw(img5)
    for y in range(64):
        t = y / 63.0
        r = int(52 + 34 * (1 - t))
        g = int(124 + 44 * (1 - t))
        b = int(146 + 40 * (1 - t))
        for x in range(64):
            diag = int(12 * math.sin((x + y) * 0.14))
            img5.putpixel((x, y), (
                max(0, min(255, r + diag)),
                max(0, min(255, g + diag)),
                max(0, min(255, b + diag)),
            ))
    for x in (0, 1, 31, 32, 62, 63):
        d5.line([x, 0, x, 63], fill=(196, 206, 214), width=1)
    for y in (0, 1, 21, 22, 43, 44, 62, 63):
        d5.line([0, y, 63, y], fill=(184, 196, 206), width=1)
    d5.rectangle([2, 45, 30, 51], fill=(32, 64, 78))
    d5.rectangle([33, 45, 61, 51], fill=(32, 64, 78))
    img5.save(os.path.join(TEX_DIR, "hospital_glass_curtain_a.png"), optimize=True)
    print("Generated 5 crisp 64x64 textures in handmade_p5w9/")


def add_material(recipe, mat_def):
    mats = recipe["materials"]
    idx = len(mats)
    mats.append(mat_def)
    for v in recipe.get("variants", []):
        pc = v.get("partColors")
        if isinstance(pc, list):
            while len(pc) < len(mats):
                pc.append(None)
    return idx


def get_main_body_box(recipe):
    best = None
    best_vol = 0.0
    for p in recipe.get("parts", []):
        if p.get("op") == "box" and len(p.get("size", [])) == 3:
            sx, sy, sz = p["size"]
            vol = sx * sy * sz
            if vol > best_vol and sy >= 2.2:
                best_vol = vol
                best = p
    return best


def upgrade_kanwatia_fountain():
    """Rebuild Kanwatia Circle fountain into an unmistakable 8.6m Rajasthani Chhatri + 3-tier Lotus Fountain."""
    fountain = {
        "id": "handmade_p5w9.hero.kanwatia_fountain",
        "label": "Kanwatia Circle Heritage Chhatri Lotus Fountain",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "hero", "landmark", "fountain", "chhatri", "emissive", "z13", "class:hero"],
        "bbox": [11.2, 8.7, 11.2],
        "materials": [
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#dc8c70", "roughness": 0.78, "metalness": 0.03},
            {"tex": "handmade_p5w9/jaipur_plinth_stone_a", "color": "#c97a60", "roughness": 0.84, "metalness": 0.02},
            {"color": "#24a8cc", "roughness": 0.12, "metalness": 0.16, "emissive": "#1684a8", "emissiveIntensity": 0.65},
            {"tex": "handmade_p5w9/bougainvillea_hedge_a", "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
            {"color": "#262a32", "roughness": 0.40, "metalness": 0.76},
            {"color": "#e2b24a", "roughness": 0.26, "metalness": 0.82},
            {"color": "#fff4d2", "roughness": 0.16, "metalness": 0.0, "emissive": "#ffbe48", "emissiveIntensity": 3.6},
            {"color": "#f6eee2", "roughness": 0.80, "metalness": 0.02},
            {"color": "#b85642", "roughness": 0.78, "metalness": 0.03},
        ],
        "variants": [{"name": "a", "partColors": [None] * 9}],
        "parts": [
            {"op": "cyl", "size": [5.4, 5.5, 0.42], "pos": [0.0, 0.21, 0.0], "mat": 1, "segs": 16},
            {"op": "cyl", "size": [4.95, 5.05, 0.54], "pos": [0.0, 0.58, 0.0], "mat": 3, "segs": 16},
            {"op": "cyl", "size": [4.25, 4.35, 0.22], "pos": [0.0, 0.90, 0.0], "mat": 7, "segs": 16},
            {"op": "cyl", "size": [3.95, 3.95, 0.36], "pos": [0.0, 0.94, 0.0], "mat": 2, "segs": 16},
            {"op": "cyl", "size": [1.55, 1.80, 1.25], "pos": [0.0, 1.48, 0.0], "mat": 0, "segs": 12},
            {"op": "cyl", "size": [2.45, 1.55, 0.46], "pos": [0.0, 2.28, 0.0], "mat": 8, "segs": 12},
            {"op": "cyl", "size": [2.25, 2.25, 0.14], "pos": [0.0, 2.50, 0.0], "mat": 2, "segs": 12},
            {"op": "cyl", "size": [0.76, 0.92, 1.20], "pos": [0.0, 3.12, 0.0], "mat": 7, "segs": 12},
            {"op": "cyl", "size": [1.38, 0.84, 0.40], "pos": [0.0, 3.86, 0.0], "mat": 0, "segs": 12},
            {"op": "cyl", "size": [1.20, 1.20, 0.12], "pos": [0.0, 4.04, 0.0], "mat": 2, "segs": 12},
            {"op": "cyl", "size": [0.18, 0.32, 0.85], "pos": [0.0, 4.50, 0.0], "mat": 2, "segs": 8},
            {"op": "sphere", "size": [0.28], "pos": [0.0, 4.96, 0.0], "mat": 5, "segs": 8},
            # 4 Grand Rajasthani Chhatri pillars
            {"op": "cyl", "size": [0.22, 0.26, 4.35], "pos": [2.15, 3.22, 2.15], "mat": 0, "segs": 10, "mirror": "x"},
            {"op": "cyl", "size": [0.22, 0.26, 4.35], "pos": [2.15, 3.22, -2.15], "mat": 0, "segs": 10, "mirror": "x"},
            {"op": "box", "size": [0.58, 0.28, 0.58], "pos": [2.15, 1.18, 2.15], "mat": 7, "mirror": "x"},
            {"op": "box", "size": [0.58, 0.28, 0.58], "pos": [2.15, 1.18, -2.15], "mat": 7, "mirror": "x"},
            {"op": "box", "size": [0.54, 0.26, 0.54], "pos": [2.15, 5.26, 2.15], "mat": 7, "mirror": "x"},
            {"op": "box", "size": [0.54, 0.26, 0.54], "pos": [2.15, 5.26, -2.15], "mat": 7, "mirror": "x"},
            # Chhatri entablature + eaves + warm under-dome glow
            {"op": "cyl", "size": [3.25, 3.35, 0.36], "pos": [0.0, 5.56, 0.0], "mat": 8, "segs": 8},
            {"op": "cyl", "size": [3.45, 3.75, 0.24], "pos": [0.0, 5.76, 0.0], "mat": 7, "segs": 8},
            {"op": "cyl", "size": [2.25, 2.25, 0.14], "pos": [0.0, 5.34, 0.0], "mat": 6, "segs": 8},
            # Octagonal drum + grand pink-sandstone chhatri dome + gilded kalash finial
            {"op": "cyl", "size": [2.65, 2.85, 0.48], "pos": [0.0, 6.08, 0.0], "mat": 0, "segs": 8},
            {"op": "sphere", "size": [2.20], "pos": [0.0, 6.32, 0.0], "mat": 0, "segs": 12, "scale": [1.0, 0.58, 1.0]},
            {"op": "cyl", "size": [0.62, 0.95, 0.24], "pos": [0.0, 7.56, 0.0], "mat": 7, "segs": 10},
            {"op": "sphere", "size": [0.30], "pos": [0.0, 7.82, 0.0], "mat": 5, "segs": 8},
            {"op": "cone", "size": [0.16, 0.44], "pos": [0.0, 8.20, 0.0], "mat": 5, "segs": 8},
            # 4 Heritage cast-iron roundabout lamp standards
            {"op": "cyl", "size": [0.08, 0.13, 2.85], "pos": [3.65, 2.25, 3.65], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.22, 0.15, 0.46], "pos": [3.65, 3.85, 3.65], "mat": 6, "segs": 8, "mirror": "x"},
            {"op": "cone", "size": [0.30, 0.24], "pos": [3.65, 4.20, 3.65], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.08, 0.13, 2.85], "pos": [3.65, 2.25, -3.65], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.22, 0.15, 0.46], "pos": [3.65, 3.85, -3.65], "mat": 6, "segs": 8, "mirror": "x"},
            {"op": "cone", "size": [0.30, 0.24], "pos": [3.65, 4.20, -3.65], "mat": 4, "segs": 8, "mirror": "x"},
        ],
        "lod1": [
            {"op": "cyl", "size": [5.4, 5.5, 0.9], "pos": [0.0, 0.45, 0.0], "mat": 1, "segs": 10},
            {"op": "cyl", "size": [3.9, 3.9, 0.3], "pos": [0.0, 0.95, 0.0], "mat": 2, "segs": 10},
            {"op": "cyl", "size": [2.2, 2.4, 4.2], "pos": [0.0, 3.2, 0.0], "mat": 0, "segs": 8},
            {"op": "cyl", "size": [3.5, 3.7, 0.35], "pos": [0.0, 5.65, 0.0], "mat": 7, "segs": 8},
            {"op": "sphere", "size": [2.1], "pos": [0.0, 6.4, 0.0], "mat": 0, "segs": 8, "scale": [1.0, 0.58, 1.0]},
            {"op": "cone", "size": [0.22, 0.65], "pos": [0.0, 7.95, 0.0], "mat": 5, "segs": 6},
        ],
        "lod2": [
            {"op": "cyl", "size": [5.2, 5.4, 1.0], "pos": [0.0, 0.5, 0.0], "mat": 1, "segs": 8},
            {"op": "cyl", "size": [2.3, 2.5, 5.2], "pos": [0.0, 3.5, 0.0], "mat": 0, "segs": 6},
            {"op": "cone", "size": [2.2, 2.0], "pos": [0.0, 7.1, 0.0], "mat": 0, "segs": 6},
        ],
        "notes": "Pass-6 grand 8.6m Rajasthani Chhatri + 3-tier lotus fountain for Kanwatia Circle."
    }
    json.dump(fountain, open(os.path.join(P5_CAT, "handmade_p5w9.hero.kanwatia_fountain.json"), "w"), indent=2)
    print("Upgraded handmade_p5w9.hero.kanwatia_fountain -> 8.6m Chhatri Lotus Fountain")


def upgrade_hero_z13():
    # 1. Sarua Haveli Gatehouse: strictly inside bbox [-3.225, 3.225] & < 2950 tris
    p_sarua = os.path.join(Z13_CAT, "handmade_z13.hero.sarua_haveli_gatehouse.json")
    rs = json.load(open(p_sarua))
    rs["parts"] = [p for p in rs["parts"] if not p.get("_p6")]
    m_jhar = add_material(rs, {"tex": "handmade_p5w9/jaipur_jharokha_carved_a", "color": "#ffffff", "roughness": 0.72, "metalness": 0.04})
    m_lime = add_material(rs, {"color": "#f6eee2", "roughness": 0.80, "metalness": 0.02})
    m_red = add_material(rs, {"color": "#b95440", "roughness": 0.78, "metalness": 0.03})
    m_gold = add_material(rs, {"color": "#e2b24a", "roughness": 0.28, "metalness": 0.80})
    m_glow = add_material(rs, {"color": "#fff2cc", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffba48", "emissiveIntensity": 3.0})

    for z_sign in (1, -1):
        zf = z_sign * 2.34
        # Projecting cusped torana arch pediment over gateway
        rs["parts"].append({"op": "box", "size": [4.9, 0.34, 0.56], "pos": [0.0, 4.64, zf], "mat": m_lime, "_p6": True})
        rs["parts"].append({"op": "box", "size": [4.2, 0.48, 0.42], "pos": [0.0, 5.02, zf], "mat": m_red, "_p6": True})
        rs["parts"].append({"op": "box", "size": [0.36, 0.36, 0.36], "pos": [0.0, 5.42, zf], "mat": m_gold, "_p6": True})
        # Twin projecting 3D Jharokha balconies flanking portal (mirror x, strictly <= 3.16m in z!)
        jz = z_sign * 2.58
        rs["parts"].append({"op": "box", "size": [1.85, 0.24, 0.86], "pos": [-3.65, 5.15, jz], "mat": m_lime, "mirror": "x", "_p6": True})
        rs["parts"].append({"op": "box", "size": [1.55, 1.95, 0.68], "pos": [-3.65, 6.24, jz], "mat": m_jhar, "mirror": "x", "_p6": True})
        rs["parts"].append({"op": "box", "size": [1.95, 0.18, 0.92], "pos": [-3.65, 7.28, jz], "mat": m_red, "mirror": "x", "_p6": True})
        # Stepped chhatri hood box + gold finial (low poly, high silhouette!)
        rs["parts"].append({"op": "box", "size": [1.12, 0.44, 0.72], "pos": [-3.65, 7.58, jz], "mat": m_lime, "mirror": "x", "_p6": True})
        rs["parts"].append({"op": "box", "size": [0.24, 0.28, 0.24], "pos": [-3.65, 7.92, jz], "mat": m_gold, "mirror": "x", "_p6": True})
        rs["parts"].append({"op": "box", "size": [0.65, 0.08, 0.22], "pos": [-3.65, 5.00, jz], "mat": m_glow, "mirror": "x", "_p6": True})
    json.dump(rs, open(p_sarua, "w"), indent=2)

    # 2. Imperial Hospital Main: strictly inside existing bbox [-4.50, 4.50]
    p_hosp = os.path.join(Z13_CAT, "handmade_z13.hero.imperial_hospital_main.json")
    rh = json.load(open(p_hosp))
    rh["parts"] = [p for p in rh["parts"] if not p.get("_p6")]
    m_glass = add_material(rh, {
        "tex": "handmade_p5w9/hospital_glass_curtain_a",
        "color": "#e8f8ff", "roughness": 0.16, "metalness": 0.36,
        "emissive": "#224a5e", "emissiveIntensity": 0.45
    })
    m_brise = add_material(rh, {"color": "#e6ecf0", "roughness": 0.42, "metalness": 0.35})
    m_teal_dark = add_material(rh, {"color": "#1e5c56", "roughness": 0.48, "metalness": 0.22})
    m_beacon_red = add_material(rh, {"color": "#ff3232", "roughness": 0.2, "metalness": 0.0, "emissive": "#ff2424", "emissiveIntensity": 3.8})
    m_beacon_w = add_material(rh, {"color": "#f6fcff", "roughness": 0.2, "metalness": 0.0, "emissive": "#d6f2ff", "emissiveIntensity": 2.2})

    bw, bh, bd = rh["bbox"]
    max_z = bd / 2.0 - 0.06  # 4.44m
    # Main hospital body is ~7.0m deep (z in [-3.5, 3.5]); place curtain wall at +/-3.65m and brise-soleil at +/-3.88m
    for z_sign in (-1, 1):
        zf = z_sign * 3.68
        rh["parts"].append({"op": "box", "size": [3.4, 6.4, 0.18], "pos": [0.0, 6.8, zf], "mat": m_glass, "_p6": True})
        rh["parts"].append({"op": "box", "size": [2.6, 6.4, 0.16], "pos": [-4.2, 6.8, zf], "mat": m_glass, "mirror": "x", "_p6": True})
        for fy in (4.5, 6.8, 9.1):
            bz_pos = z_sign * min(max_z - 0.22, 3.92)
            rh["parts"].append({"op": "box", "size": [12.4, 0.18, 0.42], "pos": [0.0, fy, bz_pos], "mat": m_brise, "_p6": True})
    # Crisp rooftop architectural crown + illuminated medical cross billboard (inside bh!)
    crown_y = min(bh - 1.15, 11.2)
    cz = min(max_z - 0.18, 3.65)
    rh["parts"].append({"op": "box", "size": [12.4, 0.48, 0.30], "pos": [0.0, crown_y, cz], "mat": m_teal_dark, "mirror": "z", "_p6": True})
    rh["parts"].append({"op": "box", "size": [4.2, 0.86, 0.22], "pos": [0.0, crown_y + 0.58, cz + 0.04], "mat": m_beacon_w, "mirror": "z", "_p6": True})
    rh["parts"].append({"op": "box", "size": [0.90, 0.26, 0.28], "pos": [0.0, crown_y + 0.58, cz + 0.06], "mat": m_beacon_red, "mirror": "z", "_p6": True})
    rh["parts"].append({"op": "box", "size": [0.26, 0.90, 0.28], "pos": [0.0, crown_y + 0.58, cz + 0.06], "mat": m_beacon_red, "mirror": "z", "_p6": True})
    json.dump(rh, open(p_hosp, "w"), indent=2)
    print("Upgraded Sarua Haveli Gatehouse & Imperial Hospital Main (Pass-6)")


def upgrade_z13_buildings():
    """Add 3D corner pilasters, projecting chajjas & cornices strictly INSIDE original bbox (0 G3a impact!)."""
    upgraded = 0
    for fn in sorted(os.listdir(Z13_CAT)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(Z13_CAT, fn)
        r = json.load(open(path))
        rid = r["id"]
        if ".hero." in rid or any(k in rid for k in ["bus_shelter", "rehri_cluster", "temple_shrine"]):
            continue

        r["parts"] = [p for p in r["parts"] if not p.get("_p6")]
        body = get_main_body_box(r)
        if not body:
            continue

        bw, bh, bd = r["bbox"]
        bx, by, bz = body["pos"]
        sx, sy, sz = body["size"]
        y_top = min(bh - 0.16, by + sy / 2.0)

        # Strict interior clamp to existing bbox [-bw/2, bw/2] x [0, bh] x [-bd/2, bd/2]
        x_lim = bw / 2.0 - 0.04
        z_lim = bd / 2.0 - 0.04

        x_lo = max(-x_lim + 0.14, bx - sx / 2.0)
        x_hi = min(x_lim - 0.14, bx + sx / 2.0)
        z_lo = max(-z_lim + 0.14, bz - sz / 2.0)
        z_hi = min(z_lim - 0.14, bz + sz / 2.0)
        pil_x = round(min(abs(x_lo), abs(x_hi)), 2)

        m_pilaster = add_material(r, {"color": "#e8d6c2", "roughness": 0.80, "metalness": 0.02})
        m_chajja = add_material(r, {"color": "#b85c46", "roughness": 0.82, "metalness": 0.03})

        pil_h = round(max(2.0, min(y_top - 0.14, bh - 0.24)), 2)
        pil_y = round(pil_h / 2.0 + 0.08, 2)

        # Front 2 corner pilasters (always) + rear 2 corner pilasters (unless near 1200 tri cap)
        r["parts"].append({
            "op": "box", "size": [0.26, pil_h, 0.26],
            "pos": [-pil_x, pil_y, round(z_hi, 2)],
            "mat": m_pilaster, "mirror": "x", "_p6": True
        })
        if "shophouse_3f_corner" not in rid:
            r["parts"].append({
                "op": "box", "size": [0.26, pil_h, 0.26],
                "pos": [-pil_x, pil_y, round(z_lo, 2)],
                "mat": m_pilaster, "mirror": "x", "_p6": True
            })

        # Front projecting chajja (clamped inside z_lim)
        chajja_y = round(min(y_top - 0.55, 3.35), 2)
        chajja_w = round(min(bw - 0.12, sx + 0.24), 2)
        chajja_cx = round(max(-x_lim + chajja_w / 2.0, min(x_lim - chajja_w / 2.0, bx)), 2)
        if chajja_y >= 2.2 and "shophouse_3f_corner" not in rid:
            fz = round(min(z_lim - 0.18, z_hi + 0.12), 2)
            r["parts"].append({
                "op": "box", "size": [chajja_w, 0.16, 0.34],
                "pos": [chajja_cx, chajja_y, fz],
                "mat": m_chajja, "_p6": True
            })
            rz = round(max(-z_lim + 0.18, z_lo - 0.12), 2)
            if abs(rz - (bz - sz / 2.0)) < 0.35:
                r["parts"].append({
                    "op": "box", "size": [chajja_w, 0.16, 0.34],
                    "pos": [chajja_cx, chajja_y, rz],
                    "mat": m_chajja, "_p6": True
                })

        # Crisp rooftop parapet cornice band strictly inside bbox
        corn_w = round(min(bw - 0.10, sx + 0.22), 2)
        corn_d = round(min(bd - 0.10, sz + 0.22), 2)
        corn_cx = round(max(-x_lim + corn_w / 2.0, min(x_lim - corn_w / 2.0, bx)), 2)
        corn_cz = round(max(-z_lim + corn_d / 2.0, min(z_lim - corn_d / 2.0, bz)), 2)
        corn_y = round(min(bh - 0.11, y_top + 0.04), 2)
        r["parts"].append({
            "op": "box", "size": [corn_w, 0.16, corn_d],
            "pos": [corn_cx, corn_y, corn_cz],
            "mat": m_pilaster, "_p6": True
        })

        # Commercial / bazaar sign fascia on front face (skip on 3f_corner to stay under 1200 tris)
        if ("shophouse_3f_corner" not in rid and "shophouse_3f_commercial" not in rid and
                any(k in rid for k in ["bazaar", "shop", "arcade", "clinic", "market", "timber", "dhaba", "hotel", "plaza"])):
            m_sign = add_material(r, {
                "tex": "handmade_p5w9/bazaar_sign_strip_a",
                "color": "#fff8e8", "roughness": 0.48, "metalness": 0.04,
                "emissive": "#ffdfa6", "emissiveIntensity": 1.4
            })
            sign_w = round(min(bw - 0.5, sx - 0.6, 5.0), 2)
            sign_z = round(min(z_lim - 0.08, z_hi + 0.06), 2)
            if sign_w >= 1.8 and chajja_y >= 2.4 and chajja_y + 0.68 <= bh - 0.04:
                r["parts"].append({
                    "op": "box", "size": [sign_w, 0.52, 0.10],
                    "pos": [chajja_cx, round(chajja_y + 0.38, 2), sign_z],
                    "mat": m_sign, "_p6": True
                })

        json.dump(r, open(path, "w"), indent=2)
        upgraded += 1
    print(f"Upgraded {upgraded} handmade_z13 buildings cleanly inside original bboxes")


def create_compact_streetscape_recipes():
    # 1. Compact Sidewalk Neem / Amaltas / Gulmohar Tree Planter (bbox 2.6 x 5.4 x 2.6, low-poly lush canopy)
    tree = {
        "id": "handmade_p5w9.street.sidewalk_neem_planter",
        "label": "Jaipur Sidewalk Neem & Flowering Tree Planter",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "street", "tree", "greenery", "planter", "z13", "class:detail"],
        "bbox": [2.6, 5.4, 2.6],
        "materials": [
            {"tex": "handmade_p5w9/jaipur_plinth_stone_a", "color": "#d4886c", "roughness": 0.84, "metalness": 0.02},
            {"color": "#584232", "roughness": 0.92, "metalness": 0.0},
            {"color": "#5c4330", "roughness": 0.90, "metalness": 0.0},
            {"color": "#2f6e34", "roughness": 0.82, "metalness": 0.0},
            {"color": "#458e40", "roughness": 0.80, "metalness": 0.0},
            {"color": "#5aa84a", "roughness": 0.78, "metalness": 0.0},
        ],
        "variants": [
            {"name": "neem", "partColors": [None, None, None, "#2c6832", "#42883e", "#5aa44a"]},
            {"name": "amaltas", "partColors": [None, None, None, "#347236", "#d8a828", "#f4ce3a"]},
            {"name": "gulmohar", "partColors": [None, None, None, "#306c34", "#d64830", "#f26438"]},
        ],
        "parts": [
            {"op": "cyl", "size": [0.68, 0.72, 0.36], "pos": [0.0, 0.18, 0.0], "mat": 0, "segs": 8},
            {"op": "cyl", "size": [0.56, 0.56, 0.08], "pos": [0.0, 0.35, 0.0], "mat": 1, "segs": 8},
            {"op": "cyl", "size": [0.13, 0.21, 2.65], "pos": [0.0, 1.62, 0.0], "mat": 2, "segs": 6},
            {"op": "cyl", "size": [0.07, 0.11, 1.25], "pos": [0.32, 2.95, 0.16], "rot": [0.18, 0.0, -0.45], "mat": 2, "segs": 5},
            {"op": "cyl", "size": [0.07, 0.11, 1.18], "pos": [-0.30, 2.88, -0.20], "rot": [-0.22, 0.0, 0.42], "mat": 2, "segs": 5},
            # Sculpted multi-lobe leafy canopy (segs=6 keeps total ~940 tris < 1200!)
            {"op": "sphere", "size": [1.05], "pos": [0.0, 3.85, 0.0], "mat": 3, "segs": 7, "scale": [1.10, 0.85, 1.10]},
            {"op": "sphere", "size": [0.74], "pos": [0.52, 3.65, 0.30], "mat": 4, "segs": 6, "scale": [1.0, 0.82, 1.0]},
            {"op": "sphere", "size": [0.72], "pos": [-0.50, 3.72, -0.32], "mat": 4, "segs": 6, "scale": [1.0, 0.84, 1.0]},
            {"op": "sphere", "size": [0.66], "pos": [-0.36, 4.15, 0.46], "mat": 5, "segs": 6, "scale": [1.0, 0.80, 1.0]},
            {"op": "sphere", "size": [0.64], "pos": [0.40, 4.32, -0.40], "mat": 5, "segs": 6, "scale": [1.0, 0.80, 1.0]},
            {"op": "sphere", "size": [0.60], "pos": [0.0, 4.66, 0.0], "mat": 5, "segs": 6, "scale": [1.05, 0.78, 1.05]},
        ],
        "lod1": [
            {"op": "cyl", "size": [0.68, 0.72, 0.36], "pos": [0.0, 0.18, 0.0], "mat": 0, "segs": 6},
            {"op": "cyl", "size": [0.14, 0.21, 2.8], "pos": [0.0, 1.65, 0.0], "mat": 2, "segs": 5},
            {"op": "sphere", "size": [1.20], "pos": [0.0, 3.95, 0.0], "mat": 4, "segs": 6, "scale": [1.02, 0.92, 1.02]},
        ],
        "lod2": [
            {"op": "cyl", "size": [0.16, 0.22, 2.8], "pos": [0.0, 1.4, 0.0], "mat": 2, "segs": 4},
            {"op": "cone", "size": [1.18, 2.2], "pos": [0.0, 3.9, 0.0], "mat": 4, "segs": 6},
        ],
        "notes": "Pass-6 compact sidewalk tree planter (Neem / Amaltas / Gulmohar) sized for dense Jaipur street avenues."
    }
    json.dump(tree, open(os.path.join(P5_CAT, "handmade_p5w9.street.sidewalk_neem_planter.json"), "w"), indent=2)

    # 2. Compact Jaipur Bazaar Canopy Stall (bbox 2.8 x 2.75 x 1.9)
    stall = {
        "id": "handmade_p5w9.bazaar.bazaar_canopy_stall",
        "label": "Sikar Road Bazaar Awning Stall",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "stall", "market", "emissive", "z13", "class:detail"],
        "bbox": [2.8, 2.75, 1.9],
        "materials": [
            {"color": "#5e3d28", "roughness": 0.84, "metalness": 0.04},
            {"color": "#343e4a", "roughness": 0.45, "metalness": 0.70},
            {"color": "#d65232", "roughness": 0.78, "metalness": 0.02},
            {"color": "#f4dfa8", "roughness": 0.80, "metalness": 0.02},
            {"color": "#e6962c", "roughness": 0.74, "metalness": 0.05},
            {"color": "#2e7c58", "roughness": 0.76, "metalness": 0.04},
            {"color": "#fff2cc", "roughness": 0.16, "metalness": 0.0, "emissive": "#ffbe48", "emissiveIntensity": 3.4},
        ],
        "variants": [
            {"name": "saffron", "partColors": [None, None, "#d85430", "#f6dca2", "#e89828", "#2e7c58", None]},
            {"name": "indigo", "partColors": [None, None, "#264e8c", "#f4ece0", "#d84838", "#e8a832", None]},
            {"name": "emerald", "partColors": [None, None, "#247452", "#f4dfa4", "#e66238", "#c8962e", None]},
            {"name": "crimson", "partColors": [None, None, "#a82c38", "#f6e0aa", "#368256", "#e6982c", None]},
        ],
        "parts": [
            {"op": "box", "size": [2.55, 0.88, 1.15], "pos": [0.0, 0.44, -0.15], "mat": 0},
            {"op": "cyl", "size": [0.04, 0.04, 2.35], "pos": [-1.24, 1.18, -0.72], "mat": 1, "segs": 6, "mirror": "x"},
            {"op": "cyl", "size": [0.04, 0.04, 2.15], "pos": [-1.24, 1.08, 0.74], "mat": 1, "segs": 6, "mirror": "x"},
            {"op": "box", "size": [2.72, 0.08, 1.78], "pos": [0.0, 2.32, 0.02], "rot": [0.14, 0.0, 0.0], "mat": 2},
            {"op": "box", "size": [2.72, 0.24, 0.06], "pos": [0.0, 2.08, 0.88], "mat": 3},
            {"op": "box", "size": [0.72, 0.38, 0.56], "pos": [-0.75, 1.07, -0.12], "mat": 4},
            {"op": "box", "size": [0.68, 0.42, 0.54], "pos": [0.02, 1.09, -0.14], "mat": 5},
            {"op": "box", "size": [0.66, 0.34, 0.52], "pos": [0.76, 1.05, -0.10], "mat": 4},
            {"op": "sphere", "size": [0.11], "pos": [0.0, 2.02, 0.52], "mat": 6, "segs": 6},
        ],
        "lod1": [
            {"op": "box", "size": [2.55, 0.92, 1.18], "pos": [0.0, 0.46, -0.14], "mat": 0},
            {"op": "box", "size": [2.72, 0.14, 1.78], "pos": [0.0, 2.30, 0.02], "rot": [0.14, 0.0, 0.0], "mat": 2},
        ],
        "lod2": [
            {"op": "box", "size": [2.6, 2.3, 1.5], "pos": [0.0, 1.15, 0.0], "mat": 2},
        ],
        "notes": "Pass-6 compact Jaipur bazaar awning stall for dense market sidewalks and plazas."
    }
    json.dump(stall, open(os.path.join(P5_CAT, "handmade_p5w9.bazaar.bazaar_canopy_stall.json"), "w"), indent=2)

    # 3. Heritage Bazaar Lantern & Festive Pennant Pole (bbox 1.25 x 4.8 x 0.9)
    pole = {
        "id": "handmade_p5w9.street.bazaar_flag_pole",
        "label": "Jaipur Heritage Lantern & Festive Pennant Post",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "street", "lantern", "bazaar", "emissive", "z13", "class:detail"],
        "bbox": [1.25, 4.8, 0.9],
        "materials": [
            {"color": "#262c34", "roughness": 0.40, "metalness": 0.78},
            {"color": "#e2b24a", "roughness": 0.28, "metalness": 0.80},
            {"color": "#fff2cc", "roughness": 0.16, "metalness": 0.0, "emissive": "#ffba42", "emissiveIntensity": 3.8},
            {"color": "#e86228", "roughness": 0.74, "metalness": 0.04},
        ],
        "variants": [
            {"name": "saffron", "partColors": [None, None, None, "#e86824"]},
            {"name": "crimson", "partColors": [None, None, None, "#b82834"]},
            {"name": "marigold", "partColors": [None, None, None, "#e8a822"]},
        ],
        "parts": [
            {"op": "cyl", "size": [0.22, 0.30, 0.65], "pos": [0.0, 0.325, 0.0], "mat": 0, "segs": 8},
            {"op": "cyl", "size": [0.07, 0.11, 3.65], "pos": [0.0, 2.45, 0.0], "mat": 0, "segs": 8},
            {"op": "cyl", "size": [0.14, 0.14, 0.10], "pos": [0.0, 3.92, 0.0], "mat": 1, "segs": 8},
            {"op": "sphere", "size": [0.22], "pos": [0.0, 4.30, 0.0], "mat": 2, "segs": 8},
            {"op": "cone", "size": [0.28, 0.24], "pos": [0.0, 4.62, 0.0], "mat": 0, "segs": 8},
            {"op": "box", "size": [0.54, 0.05, 0.05], "pos": [0.28, 3.55, 0.0], "mat": 0},
            {"op": "box", "size": [0.44, 1.05, 0.04], "pos": [0.30, 3.00, 0.0], "mat": 3},
        ],
        "lod1": [
            {"op": "cyl", "size": [0.09, 0.18, 4.2], "pos": [0.0, 2.1, 0.0], "mat": 0, "segs": 6},
            {"op": "sphere", "size": [0.22], "pos": [0.0, 4.35, 0.0], "mat": 2, "segs": 6},
            {"op": "box", "size": [0.44, 1.0, 0.05], "pos": [0.30, 3.0, 0.0], "mat": 3},
        ],
        "lod2": [
            {"op": "cyl", "size": [0.10, 0.16, 4.5], "pos": [0.0, 2.25, 0.0], "mat": 0, "segs": 5},
        ],
        "notes": "Pass-6 slim heritage lantern + festive bazaar banner post."
    }
    json.dump(pole, open(os.path.join(P5_CAT, "handmade_p5w9.street.bazaar_flag_pole.json"), "w"), indent=2)
    print("Created 3 compact streetscape recipes in handmade_p5w9/")


if __name__ == "__main__":
    generate_textures()
    upgrade_kanwatia_fountain()
    upgrade_hero_z13()
    upgrade_z13_buildings()
    create_compact_streetscape_recipes()
    print("Pass-6 craft upgrade complete!")
