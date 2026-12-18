#!/usr/bin/env python3
"""
Pass-5 Stage 1: Architectural Recipe & Texture Overhaul for z13 (Sikar Road Bazaar).
- Generates 3 crisp 64x64 seamless textures in public/assets/objects/tex/handmade_p5w9/
- Upgrades all 21 non-hero handmade_z13 buildings with 4-sided windows, chajjas,
  Jaipur cornice bands, and rooftop silhouettes (zero blank walls!)
- Upgrades Sarua Haveli Gatehouse & Imperial Hospital Main hero recipes
- Upgrades Kanwatia Fountain, Dhaba Stall, and Arcade Canopy
- Creates 4 new handmade_p5w9 recipes:
  * handmade_p5w9.ground.slope_plinth_block
  * handmade_p5w9.bazaar.bazaar_arch_festoon
  * handmade_p5w9.bazaar.shop_display_cluster
  * handmade_p5w9.street.roundabout_planter_arc
"""
import json, math, os, random
from PIL import Image, ImageDraw

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
TEX_DIR = os.path.join(REPO, "public/assets/objects/tex/handmade_p5w9")
Z13_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_z13")
P5_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_p5w9")


def generate_textures():
    os.makedirs(TEX_DIR, exist_ok=True)
    rng = random.Random(509)

    # 1. jaipur_plinth_stone_a.png (64x64 dressed sandstone/Kota ashlar courses)
    img = Image.new("RGB", (64, 64), (138, 126, 114))
    draw = ImageDraw.Draw(img)
    courses = [(0, 16), (16, 32), (32, 48), (48, 64)]
    for ci, (y0, y1) in enumerate(courses):
        offset = (ci % 2) * 16
        for bx in range(-16, 64, 32):
            x0 = (bx + offset) % 64
            base_r = rng.randint(132, 162)
            base_g = rng.randint(114, 138)
            base_b = rng.randint(100, 122)
            for py in range(y0 + 1, y1 - 1):
                for dx in range(30):
                    px = (x0 + 1 + dx) % 64
                    n = rng.randint(-8, 8)
                    img.putpixel((px, py), (
                        max(0, min(255, base_r + n)),
                        max(0, min(255, base_g + n)),
                        max(0, min(255, base_b + n)),
                    ))
            # mortar horizontal & vertical
            for dx in range(32):
                px = (x0 + dx) % 64
                img.putpixel((px, y0), (92, 84, 76))
                img.putpixel((px, y1 - 1), (104, 96, 88))
            for py in range(y0, y1):
                img.putpixel((x0 % 64, py), (90, 82, 74))
    img.save(os.path.join(TEX_DIR, "jaipur_plinth_stone_a.png"), optimize=True)

    # 2. bazaar_sign_strip_a.png (64x64 Jaipur painted bazaar signboard)
    img2 = Image.new("RGB", (64, 64), (242, 232, 206))
    d2 = ImageDraw.Draw(img2)
    # Top terracotta-red border & saffron band
    d2.rectangle([0, 0, 63, 7], fill=(176, 52, 42))
    d2.rectangle([0, 8, 63, 12], fill=(228, 152, 44))
    d2.rectangle([0, 52, 63, 56], fill=(228, 152, 44))
    d2.rectangle([0, 57, 63, 63], fill=(176, 52, 42))
    # Decorative Devanagari-inspired calligraphic strokes (navy & crimson)
    d2.line([4, 21, 59, 21], fill=(28, 48, 108), width=2)
    for sx in range(7, 56, 7):
        h = rng.randint(10, 16)
        d2.rectangle([sx, 22, sx + 3, 22 + h], fill=(28, 48, 108))
        d2.rectangle([sx + 2, 26, sx + 5, 30], fill=(168, 38, 34))
    # Lower subtitle bar
    d2.line([10, 44, 53, 44], fill=(168, 38, 34), width=2)
    for sx in range(12, 52, 5):
        d2.rectangle([sx, 45, sx + 2, 49], fill=(42, 62, 112))
    img2.save(os.path.join(TEX_DIR, "bazaar_sign_strip_a.png"), optimize=True)

    # 3. bougainvillea_hedge_a.png (64x64 lush green foliage with magenta & marigold blooms)
    img3 = Image.new("RGB", (64, 64), (48, 92, 44))
    for y in range(64):
        for x in range(64):
            g = rng.randint(76, 124)
            r = rng.randint(34, 62)
            b = rng.randint(28, 52)
            img3.putpixel((x, y), (r, g, b))
    d3 = ImageDraw.Draw(img3)
    # Leaf highlights
    for _ in range(90):
        x, y = rng.randint(0, 61), rng.randint(0, 61)
        d3.ellipse([x, y, x + 3, y + 2], fill=(rng.randint(58, 86), rng.randint(118, 152), rng.randint(44, 66)))
    # Magenta bougainvillea clusters
    for _ in range(28):
        x, y = rng.randint(1, 59), rng.randint(1, 59)
        d3.ellipse([x, y, x + 4, y + 4], fill=(rng.randint(205, 238), rng.randint(38, 78), rng.randint(118, 156)))
    # Marigold orange accents
    for _ in range(14):
        x, y = rng.randint(1, 60), rng.randint(1, 60)
        d3.ellipse([x, y, x + 3, y + 3], fill=(rng.randint(235, 250), rng.randint(145, 185), rng.randint(24, 48)))
    img3.save(os.path.join(TEX_DIR, "bougainvillea_hedge_a.png"), optimize=True)
    print("Generated 3 new 64x64 textures in handmade_p5w9/")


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
    """Find the largest box part to anchor 4-sided windows and cornices accurately."""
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


def upgrade_z13_buildings():
    upgraded = 0
    for fn in sorted(os.listdir(Z13_CAT)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(Z13_CAT, fn)
        r = json.load(open(path))
        rid = r["id"]

        # Skip non-building small street props
        if any(k in rid for k in ["bus_shelter", "rehri_cluster", "temple_shrine"]):
            continue
        # Handle heroes separately
        if ".hero." in rid:
            continue

        # Remove any previous pass5-injected parts (idempotent re-runs)
        r["parts"] = [p for p in r["parts"] if not p.get("_p5")]

        bw, bh, bd = r["bbox"]
        body = get_main_body_box(r)
        if not body:
            continue

        bx, by, bz = body["pos"]
        sx, sy, sz = body["size"]
        # Determine full building wall bounds from all large boxes
        xs_min, xs_max = bx - sx / 2, bx + sx / 2
        zs_min, zs_max = bz - sz / 2, bz + sz / 2
        y_top = min(bh - 0.12, by + sy / 2)
        for p in r["parts"]:
            if p.get("op") == "box" and len(p.get("size", [])) == 3:
                psx, psy, psz = p["size"]
                px, py, pz = p["pos"]
                if psx >= sx * 0.7 and psz >= sz * 0.6 and psy >= 2.0:
                    y_top = max(y_top, min(bh - 0.12, py + psy / 2))

        # Add clean architectural materials
        m_trim = add_material(r, {"color": "#f2e9dc", "roughness": 0.84, "metalness": 0.02})
        m_chajja = add_material(r, {"color": "#c96d54", "roughness": 0.82, "metalness": 0.04})
        m_glass_warm = add_material(r, {
            "color": "#4a5d6e", "roughness": 0.25, "metalness": 0.15,
            "emissive": "#ffcf84", "emissiveIntensity": 0.85
        })
        m_glass_dark = add_material(r, {"color": "#2b3844", "roughness": 0.28, "metalness": 0.18})
        m_tank = add_material(r, {"color": "#1f2730", "roughness": 0.48, "metalness": 0.12})
        m_sign = add_material(r, {
            "tex": "handmade_p5w9/bazaar_sign_strip_a",
            "color": "#fff8e8", "roughness": 0.45, "metalness": 0.04,
            "emissive": "#ffe0a8", "emissiveIntensity": 1.65
        })

        new_parts = []
        def clamped_box(x0, x1, y_mid, y_h, z0, z1, mat_id):
            cx0 = max(-bw / 2 + 0.015, x0)
            cx1 = min(bw / 2 - 0.015, x1)
            cz0 = max(-bd / 2 + 0.015, z0)
            cz1 = min(bd / 2 - 0.015, z1)
            return {
                "op": "box",
                "size": [round(max(0.05, cx1 - cx0), 3), round(y_h, 3), round(max(0.05, cz1 - cz0), 3)],
                "pos": [round((cx0 + cx1) / 2, 3), round(y_mid, 3), round((cz0 + cz1) / 2, 3)],
                "mat": mat_id, "_p5": True
            }

        # 1. Wrap-around Jaipur white chuna cornice band just below roof line
        cy = min(bh - 0.18, y_top - 0.12)
        if cy > 2.2:
            new_parts.append(clamped_box(xs_min - 0.08, xs_max + 0.08, cy, 0.18, zs_min - 0.08, zs_max + 0.08, m_trim))

        # Mid-floor stringcourse for multi-story buildings (H >= 6.0)
        if bh >= 6.0:
            new_parts.append(clamped_box(xs_min - 0.05, xs_max + 0.05, 3.28, 0.12, zs_min - 0.05, zs_max + 0.05, m_trim))

        # 2. Side-wall windows (-X and +X using mirror: "x") so side walls are NEVER blank!
        # Ensure we stay well inside bbox X and Z
        side_x = xs_max + 0.03
        if side_x + 0.08 <= bw / 2 - 0.02:
            floors = [1.85]
            if bh >= 6.0:
                floors.append(4.65)
            if bh >= 9.0:
                floors.append(7.45)

            # 2 windows along Z on each floor if depth >= 4.5, else 1
            z_offsets = [bz - sz * 0.24, bz + sz * 0.24] if sz >= 4.4 else [bz]
            for fi, wy in enumerate(floors):
                if wy + 0.75 > y_top - 0.25:
                    continue
                for zi, wz in enumerate(z_offsets):
                    if abs(wz) + 0.55 > bd / 2 - 0.05:
                        continue
                    wmat = m_glass_warm if (fi + zi) % 2 == 1 else m_glass_dark
                    # Frame
                    new_parts.append({
                        "op": "box", "size": [0.06, 1.18, 0.92],
                        "pos": [round(side_x, 3), round(wy, 3), round(wz, 3)],
                        "mat": m_trim, "mirror": "x", "_p5": True
                    })
                    # Glass pane
                    new_parts.append({
                        "op": "box", "size": [0.08, 0.96, 0.72],
                        "pos": [round(side_x + 0.01, 3), round(wy, 3), round(wz, 3)],
                        "mat": wmat, "mirror": "x", "_p5": True
                    })
                    # Projecting terracotta chajja sunshade above window
                    if side_x + 0.17 <= bw / 2 - 0.015:
                        new_parts.append({
                            "op": "box", "size": [0.18, 0.08, 1.04],
                            "pos": [round(side_x + 0.06, 3), round(wy + 0.64, 3), round(wz, 3)],
                            "mat": m_chajja, "mirror": "x", "_p5": True
                        })

        # 3. Rear-wall (-Z) windows so backs of buildings never look like blank cubes!
        rear_z = zs_min - 0.03
        if abs(rear_z) + 0.08 <= bd / 2 - 0.02 and "shophouse_3f_commercial" not in rid:
            floors = [1.85]
            if bh >= 6.0:
                floors.append(4.65)
            x_offsets = [bx - sx * 0.25, bx + sx * 0.25] if sx >= 4.8 else [bx]
            for fi, wy in enumerate(floors):
                if wy + 0.75 > y_top - 0.25:
                    continue
                for xi, wx in enumerate(x_offsets):
                    if abs(wx) + 0.55 > bw / 2 - 0.05:
                        continue
                    wmat = m_glass_warm if (fi + xi) % 2 == 0 else m_glass_dark
                    new_parts.append({
                        "op": "box", "size": [0.96, 1.12, 0.06],
                        "pos": [round(wx, 3), round(wy, 3), round(rear_z, 3)],
                        "mat": m_trim, "_p5": True
                    })
                    new_parts.append({
                        "op": "box", "size": [0.76, 0.90, 0.08],
                        "pos": [round(wx, 3), round(wy, 3), round(rear_z - 0.01, 3)],
                        "mat": wmat, "_p5": True
                    })

        # 4. Bazaar shopfront illuminated painted signboard for shophouses & clinic
        if ("shophouse" in rid or "clinic" in rid or "arcade_block" in rid) and zs_max + 0.14 <= bd / 2 - 0.02:
            sign_w = min(bw - 0.4, sx * 0.76)
            sign_y = 3.12 if bh >= 5.5 else min(bh - 0.65, 2.95)
            sign_z = min(bd / 2 - 0.10, zs_max + 0.12)
            # Only place if it won't collide with roof
            if sign_y + 0.35 < bh - 0.1:
                new_parts.append({
                    "op": "box", "size": [round(sign_w, 3), 0.56, 0.10],
                    "pos": [round(bx, 3), round(sign_y, 3), round(sign_z, 3)],
                    "mat": m_sign, "_p5": True
                })

        # 5. Rooftop Sintex black water tank silhouette if headroom exists inside bbox
        headroom = bh - y_top
        if headroom >= 1.05 and sx >= 4.5 and sz >= 4.0 and "godown" not in rid and "workshop" not in rid:
            tank_h = min(0.95, headroom - 0.12)
            tank_r = 0.42
            tx = bx - sx * 0.24
            tz = bz - sz * 0.22
            if abs(tx) + tank_r < bw / 2 - 0.1 and abs(tz) + tank_r < bd / 2 - 0.1:
                new_parts.append({
                    "op": "cyl", "size": [tank_r, tank_r, round(tank_h, 3)],
                    "pos": [round(tx, 3), round(y_top + tank_h / 2, 3), round(tz, 3)],
                    "mat": m_tank, "segs": 10, "_p5": True
                })

        r["parts"].extend(new_parts)
        with open(path, "w") as f:
            json.dump(r, f, indent=2)
        upgraded += 1
    print(f"Upgraded {upgraded} handmade_z13 building recipes with 4-sided windows, cornices & bazaar signage")


def upgrade_hero_recipes():
    # 1. Upgrade Sarua Haveli Gatehouse: recessed carved teak doors + brass bosses + warm lanterns
    p_sarua = os.path.join(Z13_CAT, "handmade_z13.hero.sarua_haveli_gatehouse.json")
    rs = json.load(open(p_sarua))
    rs["parts"] = [p for p in rs["parts"] if not p.get("_p5")]
    m_teak = add_material(rs, {"color": "#3d2215", "roughness": 0.72, "metalness": 0.08})
    m_brass = add_material(rs, {"color": "#e8be56", "roughness": 0.30, "metalness": 0.75})
    m_glow = add_material(rs, {
        "color": "#fff2cc", "roughness": 0.20, "metalness": 0.0,
        "emissive": "#ffba48", "emissiveIntensity": 3.0
    })
    m_sand = add_material(rs, {"color": "#d68470", "roughness": 0.80, "metalness": 0.02})
    # Carved double teak doors on both +Z and -Z faces of the central portal (so it never looks like a flat blue box!)
    for z_face in (2.15, -2.15):
        rs["parts"].append({"op": "box", "size": [3.5, 4.1, 0.18], "pos": [0.0, 2.25, z_face], "mat": m_teak, "_p5": True})
        # Brass door panels & central molding
        rs["parts"].append({"op": "box", "size": [0.12, 4.1, 0.24], "pos": [0.0, 2.25, z_face], "mat": m_brass, "_p5": True})
        # Carved arch lintel header
        rs["parts"].append({"op": "box", "size": [4.4, 0.34, 0.42], "pos": [0.0, 4.42, z_face], "mat": m_sand, "_p5": True})
        # Flanking brass gateway lanterns (mirror x)
        rs["parts"].append({"op": "cyl", "size": [0.16, 0.12, 0.46], "pos": [-2.35, 3.65, z_face + (0.28 if z_face > 0 else -0.28)], "mat": m_glow, "segs": 8, "mirror": "x", "_p5": True})
        rs["parts"].append({"op": "box", "size": [0.24, 0.12, 0.24], "pos": [-2.35, 3.94, z_face + (0.28 if z_face > 0 else -0.28)], "mat": m_brass, "mirror": "x", "_p5": True})
    with open(p_sarua, "w") as f:
        json.dump(rs, f, indent=2)

    # 2. Upgrade Imperial Hospital Main: cantilevered ambulance porch + vertical fins + glowing cross & fascia
    p_hosp = os.path.join(Z13_CAT, "handmade_z13.hero.imperial_hospital_main.json")
    rh = json.load(open(p_hosp))
    rh["parts"] = [p for p in rh["parts"] if not p.get("_p5")]
    m_teal = add_material(rh, {"color": "#2f7d72", "roughness": 0.55, "metalness": 0.12})
    m_steel = add_material(rh, {"color": "#b8c2cc", "roughness": 0.35, "metalness": 0.72})
    m_red_glow = add_material(rh, {"color": "#ff3030", "roughness": 0.25, "metalness": 0.0, "emissive": "#ff2a2a", "emissiveIntensity": 3.4})
    m_porch_glow = add_material(rh, {"color": "#f4fcff", "roughness": 0.2, "metalness": 0.0, "emissive": "#cceeff", "emissiveIntensity": 2.4})
    # Cantilevered ambulance entry canopy on +Z and -Z (hospital faces -Z/S180 in c4_10)
    for z_dir in (-1, 1):
        cz = z_dir * 3.85
        # Canopy roof slab
        rh["parts"].append({"op": "box", "size": [6.8, 0.24, 1.15], "pos": [0.0, 3.65, cz], "mat": m_teal, "_p5": True})
        # Under-canopy warm LED soffit strip
        rh["parts"].append({"op": "box", "size": [5.8, 0.06, 0.65], "pos": [0.0, 3.50, cz], "mat": m_porch_glow, "_p5": True})
        # Steel porch columns (mirror x)
        rh["parts"].append({"op": "cyl", "size": [0.14, 0.14, 3.55], "pos": [-3.05, 1.775, cz + z_dir * 0.35], "mat": m_steel, "segs": 8, "mirror": "x", "_p5": True})
        # Glowing Red Cross emblem on canopy fascia
        rh["parts"].append({"op": "box", "size": [0.85, 0.26, 0.08], "pos": [0.0, 3.98, cz + z_dir * 0.52], "mat": m_red_glow, "_p5": True})
        rh["parts"].append({"op": "box", "size": [0.26, 0.85, 0.08], "pos": [0.0, 3.98, cz + z_dir * 0.52], "mat": m_red_glow, "_p5": True})
    # Vertical architectural teal fins on side walls (mirror x)
    for fz in (-2.4, 0.0, 2.4):
        rh["parts"].append({"op": "box", "size": [0.22, 9.6, 0.38], "pos": [-6.72, 5.1, fz], "mat": m_teal, "mirror": "x", "_p5": True})
    with open(p_hosp, "w") as f:
        json.dump(rh, f, indent=2)
    print("Upgraded Sarua Haveli Gatehouse & Imperial Hospital Main hero recipes")


def upgrade_and_create_p5w9_recipes():
    # 1. Upgrade Kanwatia Fountain into a grand Jaipur heritage roundabout monument
    fountain = {
        "id": "handmade_p5w9.hero.kanwatia_fountain",
        "label": "Kanwatia Circle Heritage Lotus Fountain",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "hero", "landmark", "fountain", "emissive", "z13", "class:hero"],
        "bbox": [11.2, 5.6, 11.2],
        "materials": [
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#d88c72", "roughness": 0.80, "metalness": 0.03},
            {"tex": "handmade_p5w9/jaipur_plinth_stone_a", "color": "#c97a60", "roughness": 0.84, "metalness": 0.02},
            {"color": "#2698b8", "roughness": 0.14, "metalness": 0.15, "emissive": "#1b7898", "emissiveIntensity": 0.55},
            {"tex": "handmade_p5w9/bougainvillea_hedge_a", "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
            {"color": "#2b2f36", "roughness": 0.42, "metalness": 0.72},
            {"color": "#d8a84e", "roughness": 0.28, "metalness": 0.78},
            {"color": "#fff2cc", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffbe4a", "emissiveIntensity": 3.4},
            {"color": "#f4ece0", "roughness": 0.82, "metalness": 0.02}
        ],
        "variants": [{"name": "a", "partColors": [None] * 8}],
        "parts": [
            # Outer stepped sandstone roundabout plinth
            {"op": "cyl", "size": [5.4, 5.5, 0.42], "pos": [0.0, 0.21, 0.0], "mat": 1, "segs": 16},
            # Concentric bougainvillea & marigold planter ring
            {"op": "cyl", "size": [4.9, 5.0, 0.56], "pos": [0.0, 0.58, 0.0], "mat": 3, "segs": 16},
            # White sandstone coping lip
            {"op": "cyl", "size": [4.1, 4.2, 0.22], "pos": [0.0, 0.92, 0.0], "mat": 7, "segs": 16},
            # Main lower turquoise water basin
            {"op": "cyl", "size": [3.85, 3.85, 0.36], "pos": [0.0, 0.94, 0.0], "mat": 2, "segs": 16},
            # Central carved red-sandstone pedestal
            {"op": "cyl", "size": [1.35, 1.55, 1.25], "pos": [0.0, 1.45, 0.0], "mat": 0, "segs": 12},
            # Mid lotus bowl + water
            {"op": "cyl", "size": [2.25, 1.45, 0.44], "pos": [0.0, 2.25, 0.0], "mat": 0, "segs": 14},
            {"op": "cyl", "size": [2.05, 2.05, 0.14], "pos": [0.0, 2.46, 0.0], "mat": 2, "segs": 14},
            # Upper fluted column
            {"op": "cyl", "size": [0.68, 0.82, 1.15], "pos": [0.0, 3.02, 0.0], "mat": 7, "segs": 12},
            # Top carved bowl + water + gilded kalash finial
            {"op": "cyl", "size": [1.28, 0.78, 0.38], "pos": [0.0, 3.74, 0.0], "mat": 0, "segs": 12},
            {"op": "cyl", "size": [1.10, 1.10, 0.10], "pos": [0.0, 3.92, 0.0], "mat": 2, "segs": 12},
            {"op": "cyl", "size": [0.22, 0.34, 0.65], "pos": [0.0, 4.28, 0.0], "mat": 5, "segs": 10},
            {"op": "sphere", "size": [0.34], "pos": [0.0, 4.78, 0.0], "mat": 5, "segs": 10},
            {"op": "cone", "size": [0.18, 0.44], "pos": [0.0, 5.26, 0.0], "mat": 5, "segs": 8},
            # Warm night uplight ring around mid bowl
            {"op": "cyl", "size": [0.14, 0.14, 0.22], "pos": [1.55, 2.55, 0.0], "mat": 6, "segs": 6, "mirror": "x"},
            {"op": "cyl", "size": [0.14, 0.14, 0.22], "pos": [0.0, 2.55, 1.55], "mat": 6, "segs": 6, "mirror": "z"},
            # 4 Heritage cast-iron roundabout lamp standards around rim
            {"op": "cyl", "size": [0.08, 0.13, 2.65], "pos": [3.55, 2.15, 3.55], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.20, 0.14, 0.42], "pos": [3.55, 3.65, 3.55], "mat": 6, "segs": 8, "mirror": "x"},
            {"op": "cone", "size": [0.28, 0.24], "pos": [3.55, 3.98, 3.55], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.08, 0.13, 2.65], "pos": [3.55, 2.15, -3.55], "mat": 4, "segs": 8, "mirror": "x"},
            {"op": "cyl", "size": [0.20, 0.14, 0.42], "pos": [3.55, 3.65, -3.55], "mat": 6, "segs": 8, "mirror": "x"},
            {"op": "cone", "size": [0.28, 0.24], "pos": [3.55, 3.98, -3.55], "mat": 4, "segs": 8, "mirror": "x"},
        ],
        "lod1": [
            {"op": "cyl", "size": [5.4, 5.5, 0.9], "pos": [0.0, 0.45, 0.0], "mat": 1, "segs": 10},
            {"op": "cyl", "size": [3.8, 3.8, 0.3], "pos": [0.0, 0.95, 0.0], "mat": 2, "segs": 10},
            {"op": "cyl", "size": [1.8, 2.1, 2.6], "pos": [0.0, 2.3, 0.0], "mat": 0, "segs": 8},
            {"op": "sphere", "size": [0.45], "pos": [0.0, 4.6, 0.0], "mat": 5, "segs": 6},
        ],
        "lod2": [
            {"op": "cyl", "size": [5.2, 5.4, 1.0], "pos": [0.0, 0.5, 0.0], "mat": 1, "segs": 8},
            {"op": "cyl", "size": [1.6, 1.9, 3.2], "pos": [0.0, 2.6, 0.0], "mat": 0, "segs": 6},
        ],
        "notes": "Pass-5 grand heritage lotus fountain with bougainvillea planter ring and 4 cast-iron lanterns for Kanwatia Circle."
    }
    json.dump(fountain, open(os.path.join(P5_CAT, "handmade_p5w9.hero.kanwatia_fountain.json"), "w"), indent=2)

    # 2. Upgrade Dhaba Stall Open (checkered counter, brass kettle, glowing tandoor, painted signboard, stools, warm bulbs)
    dhaba = {
        "id": "handmade_p5w9.bazaar.dhaba_stall_open",
        "label": "Sikar Road Open Dhaba & Chai Stall",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "dhaba", "food", "emissive", "z13", "class:detail"],
        "bbox": [4.6, 3.1, 3.2],
        "materials": [
            {"color": "#6f442a", "roughness": 0.80, "metalness": 0.04},
            {"color": "#3d4c5c", "roughness": 0.40, "metalness": 0.72},
            {"tex": "handmade_p5w9/bazaar_tin_awning_a", "color": "#a8b4be", "roughness": 0.62, "metalness": 0.42},
            {"color": "#c65838", "roughness": 0.86, "metalness": 0.02},
            {"color": "#fff2cc", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffbe50", "emissiveIntensity": 3.4},
            {"color": "#ff6a22", "roughness": 0.35, "metalness": 0.0, "emissive": "#ff5511", "emissiveIntensity": 2.8},
            {"tex": "handmade_p5w9/bazaar_sign_strip_a", "color": "#fff8e8", "roughness": 0.45, "metalness": 0.04, "emissive": "#ffdfa6", "emissiveIntensity": 1.8},
            {"color": "#e2b24c", "roughness": 0.25, "metalness": 0.82},
            {"color": "#2864a8", "roughness": 0.55, "metalness": 0.05}
        ],
        "variants": [
            {"name": "a", "partColors": [None] * 9},
            {"name": "b", "partColors": [None, None, "#b2705a", None, None, None, None, None, "#c83e32"]}
        ],
        "parts": [
            # Stepped plinth floor
            {"op": "box", "size": [4.4, 0.14, 2.9], "pos": [0.0, 0.07, 0.0], "mat": 3},
            # 4 steel posts (mirror x)
            {"op": "box", "size": [0.09, 2.55, 0.09], "pos": [-2.05, 1.38, -1.25], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [0.09, 2.75, 0.09], "pos": [-2.05, 1.48, 1.25], "mat": 1, "mirror": "x"},
            # Sloped corrugated tin roof
            {"op": "box", "size": [4.5, 0.09, 3.05], "pos": [0.0, 2.78, 0.0], "rot": [-0.08, 0.0, 0.0], "mat": 2},
            # Painted backlit dhaba signboard fascia on front
            {"op": "box", "size": [4.2, 0.48, 0.10], "pos": [0.0, 2.72, 1.38], "mat": 6},
            # Main wood counter + steel counter top
            {"op": "box", "size": [2.4, 0.92, 0.78], "pos": [-0.45, 0.60, 0.52], "mat": 0},
            {"op": "box", "size": [2.48, 0.06, 0.84], "pos": [-0.45, 1.08, 0.52], "mat": 1},
            # Brass chai kettle & kulhad stack on counter
            {"op": "cyl", "size": [0.16, 0.19, 0.28], "pos": [-0.95, 1.25, 0.48], "mat": 7, "segs": 6},
            {"op": "cyl", "size": [0.14, 0.14, 0.24], "pos": [-0.25, 1.23, 0.52], "mat": 7, "segs": 6},
            {"op": "box", "size": [0.68, 0.42, 0.34], "pos": [0.35, 1.32, 0.52], "mat": 1},
            # Clay tandoor drum with glowing coal mouth
            {"op": "cyl", "size": [0.46, 0.50, 0.96], "pos": [1.35, 0.62, 0.35], "mat": 3, "segs": 6},
            {"op": "cyl", "size": [0.28, 0.28, 0.08], "pos": [1.35, 1.12, 0.35], "mat": 5, "segs": 6},
            # Rear storage shelf
            {"op": "box", "size": [3.4, 1.35, 0.42], "pos": [0.0, 0.82, -1.02], "mat": 0},
            # 3 colorful plastic customer stools in front
            {"op": "box", "size": [0.36, 0.44, 0.36], "pos": [-1.2, 0.36, 1.18], "mat": 8},
            {"op": "box", "size": [0.36, 0.44, 0.36], "pos": [-0.4, 0.36, 1.18], "mat": 8},
            {"op": "box", "size": [0.36, 0.44, 0.36], "pos": [0.4, 0.36, 1.18], "mat": 8},
            # Warm hanging tungsten bulbs (mirror x)
            {"op": "box", "size": [0.18, 0.18, 0.18], "pos": [-1.05, 2.38, 0.85], "mat": 4, "mirror": "x"},
        ],
        "lod1": [
            {"op": "box", "size": [4.4, 0.14, 2.9], "pos": [0.0, 0.07, 0.0], "mat": 3},
            {"op": "box", "size": [4.5, 0.10, 3.05], "pos": [0.0, 2.78, 0.0], "mat": 2},
            {"op": "box", "size": [4.2, 0.48, 0.10], "pos": [0.0, 2.72, 1.38], "mat": 6},
            {"op": "box", "size": [2.4, 0.96, 0.80], "pos": [-0.45, 0.62, 0.52], "mat": 0},
            {"op": "cyl", "size": [0.48, 0.48, 0.96], "pos": [1.35, 0.62, 0.35], "mat": 3, "segs": 6},
        ],
        "lod2": [
            {"op": "box", "size": [4.4, 2.8, 2.9], "pos": [0.0, 1.4, 0.0], "mat": 2},
        ],
        "notes": "Pass-5 lively Jaipur dhaba & chai stall with tandoor glow, brass kettle, stools, painted fascia, and warm tungsten bulbs."
    }
    json.dump(dhaba, open(os.path.join(P5_CAT, "handmade_p5w9.bazaar.dhaba_stall_open.json"), "w"), indent=2)

    # 3. NEW Recipes: handmade_p5w9.ground.slope_plinth_block (8x1.4x6.5) & slope_plinth_wide (12.5x1.6x9.5)
    for pid, lbl, bw, bh, bd in [
        ("handmade_p5w9.ground.slope_plinth_block", "Dressed Jaipur Ashlar Slope Foundation Plinth (6.4m low)", 6.4, 0.45, 5.2),
        ("handmade_p5w9.ground.slope_plinth_med", "Dressed Jaipur Ashlar Slope Foundation Plinth (6.4m med)", 6.4, 0.80, 5.2),
        ("handmade_p5w9.ground.slope_plinth_tall", "Dressed Jaipur Ashlar Slope Foundation Plinth (6.4m tall)", 6.4, 1.25, 5.2),
        ("handmade_p5w9.ground.slope_plinth_wide", "Dressed Jaipur Ashlar Wide Slope Foundation Plinth (10.2m med)", 10.2, 0.80, 8.0),
    ]:
        plinth = {
            "id": pid,
            "label": lbl,
            "category": "handmade_p5w9",
            "tags": ["handmade_p5w9", "ground", "plinth", "foundation", "z13", "class:default"],
            "bbox": [bw, bh, bd],
            "materials": [
                {"tex": "handmade_p5w9/jaipur_plinth_stone_a", "color": "#d2c4b4", "roughness": 0.88, "metalness": 0.02},
                {"color": "#e8dfd2", "roughness": 0.84, "metalness": 0.02}
            ],
            "variants": [
                {"name": "a", "partColors": [None, None]},
                {"name": "b", "partColors": ["#c49a86", None]}
            ],
            "parts": [
                {"op": "box", "size": [bw, round(bh - 0.12, 3), bd], "pos": [0.0, round((bh - 0.12) / 2, 3), 0.0], "mat": 0},
                {"op": "box", "size": [bw, 0.12, bd], "pos": [0.0, round(bh - 0.06, 3), 0.0], "mat": 1}
            ],
            "lod1": [{"op": "box", "size": [bw, bh, bd], "pos": [0.0, round(bh / 2, 3), 0.0], "mat": 0}],
            "lod2": [{"op": "box", "size": [bw, bh, bd], "pos": [0.0, round(bh / 2, 3), 0.0], "mat": 0}],
            "notes": "Ashlar stone foundation plinth placed under sloped buildings to eliminate downhill corner overhangs."
        }
        json.dump(plinth, open(os.path.join(P5_CAT, f"{pid}.json"), "w"), indent=2)

    # 4. NEW Recipe: handmade_p5w9.bazaar.bazaar_arch_festoon (overhead marigold & fairy-light span)
    festoon = {
        "id": "handmade_p5w9.bazaar.bazaar_arch_festoon",
        "label": "Sikar Road Bazaar Overhead Marigold & Fairy-Light Arch",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "festive", "emissive", "z13", "class:default"],
        "bbox": [10.4, 5.4, 0.8],
        "materials": [
            {"color": "#2f353d", "roughness": 0.48, "metalness": 0.72},
            {"color": "#f08c1e", "roughness": 0.78, "metalness": 0.0},
            {"color": "#e03848", "roughness": 0.72, "metalness": 0.0},
            {"color": "#fff4cc", "roughness": 0.15, "metalness": 0.0, "emissive": "#ffbe44", "emissiveIntensity": 3.5}
        ],
        "variants": [{"name": "a", "partColors": [None] * 4}],
        "parts": [
            # Twin side iron poles (mirror x)
            {"op": "cyl", "size": [0.07, 0.10, 5.2], "pos": [-4.95, 2.6, 0.0], "mat": 0, "segs": 6, "mirror": "x"},
            # Top cross-cable & draped marigold bunting
            {"op": "box", "size": [9.9, 0.06, 0.06], "pos": [0.0, 5.15, 0.0], "mat": 0},
            {"op": "box", "size": [9.6, 0.24, 0.16], "pos": [0.0, 4.92, 0.0], "mat": 1},
            # Hanging festive pennants & glowing warm fairy bulbs across span (mirror x)
            {"op": "box", "size": [0.36, 0.42, 0.08], "pos": [-3.6, 4.62, 0.0], "mat": 2, "mirror": "x"},
            {"op": "box", "size": [0.36, 0.42, 0.08], "pos": [-1.8, 4.56, 0.0], "mat": 1, "mirror": "x"},
            {"op": "box", "size": [0.42, 0.48, 0.08], "pos": [0.0, 4.52, 0.0], "mat": 2},
            {"op": "box", "size": [0.18, 0.18, 0.18], "pos": [-4.0, 4.82, 0.0], "mat": 3, "mirror": "x"},
            {"op": "box", "size": [0.18, 0.18, 0.18], "pos": [-2.7, 4.76, 0.0], "mat": 3, "mirror": "x"},
            {"op": "box", "size": [0.18, 0.18, 0.18], "pos": [-1.35, 4.72, 0.0], "mat": 3, "mirror": "x"},
            {"op": "box", "size": [0.20, 0.20, 0.20], "pos": [0.0, 4.70, 0.0], "mat": 3},
        ],
        "lod1": [
            {"op": "cyl", "size": [0.08, 0.10, 5.2], "pos": [-4.95, 2.6, 0.0], "mat": 0, "segs": 6, "mirror": "x"},
            {"op": "box", "size": [9.8, 0.30, 0.16], "pos": [0.0, 4.95, 0.0], "mat": 1},
            {"op": "box", "size": [8.6, 0.12, 0.12], "pos": [0.0, 4.75, 0.0], "mat": 3},
        ],
        "lod2": [
            {"op": "box", "size": [10.0, 0.36, 0.20], "pos": [0.0, 4.95, 0.0], "mat": 1},
        ],
        "notes": "Overhead Jaipur bazaar marigold & warm fairy-light festoon spanning Sikar Road & RPA bazaar streets."
    }
    json.dump(festoon, open(os.path.join(P5_CAT, "handmade_p5w9.bazaar.bazaar_arch_festoon.json"), "w"), indent=2)

    # 5. NEW Recipe: handmade_p5w9.bazaar.shop_display_cluster (sidewalk bazaar merchandise & crates)
    display = {
        "id": "handmade_p5w9.bazaar.shop_display_cluster",
        "label": "Bazaar Sidewalk Merchandise & Textile Display Cluster",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "market", "prop", "z13", "class:default"],
        "bbox": [3.4, 2.1, 1.5],
        "materials": [
            {"color": "#7c5234", "roughness": 0.84, "metalness": 0.02},
            {"color": "#d84438", "roughness": 0.72, "metalness": 0.0},
            {"color": "#e8a828", "roughness": 0.68, "metalness": 0.0},
            {"color": "#2872a8", "roughness": 0.64, "metalness": 0.05},
            {"color": "#d4a84c", "roughness": 0.28, "metalness": 0.78},
            {"color": "#4e8c42", "roughness": 0.78, "metalness": 0.0},
            {"color": "#3c424a", "roughness": 0.45, "metalness": 0.68}
        ],
        "variants": [
            {"name": "a", "partColors": [None] * 7},
            {"name": "b", "partColors": [None, "#c43878", "#388852", "#d87828", None, None, None]}
        ],
        "parts": [
            # Wooden display table
            {"op": "box", "size": [1.55, 0.72, 0.82], "pos": [-0.72, 0.36, 0.0], "mat": 0},
            # Stacked textile/saree folds & brass pots on table
            {"op": "box", "size": [0.46, 0.24, 0.52], "pos": [-1.15, 0.84, 0.0], "mat": 1},
            {"op": "box", "size": [0.46, 0.22, 0.52], "pos": [-0.62, 0.83, 0.0], "mat": 2},
            {"op": "cyl", "size": [0.14, 0.16, 0.28], "pos": [-0.15, 0.86, 0.05], "mat": 4, "segs": 8},
            # Hanging textile steel rack on right
            {"op": "cyl", "size": [0.03, 0.03, 1.92], "pos": [0.35, 0.96, 0.0], "mat": 6, "segs": 6},
            {"op": "cyl", "size": [0.03, 0.03, 1.92], "pos": [1.45, 0.96, 0.0], "mat": 6, "segs": 6},
            {"op": "box", "size": [1.16, 0.05, 0.05], "pos": [0.90, 1.92, 0.0], "mat": 6},
            {"op": "box", "size": [0.28, 1.15, 0.08], "pos": [0.58, 1.32, 0.0], "mat": 1},
            {"op": "box", "size": [0.28, 1.15, 0.08], "pos": [0.90, 1.32, 0.0], "mat": 2},
            {"op": "box", "size": [0.28, 1.15, 0.08], "pos": [1.22, 1.32, 0.0], "mat": 3},
            # Stacked plastic produce crates on ground in front
            {"op": "box", "size": [0.52, 0.36, 0.42], "pos": [-0.95, 0.18, 0.52], "mat": 3},
            {"op": "box", "size": [0.46, 0.32, 0.38], "pos": [-0.32, 0.16, 0.52], "mat": 5},
        ],
        "lod1": [
            {"op": "box", "size": [1.6, 0.95, 0.88], "pos": [-0.72, 0.475, 0.0], "mat": 0},
            {"op": "box", "size": [1.15, 1.85, 0.25], "pos": [0.90, 0.925, 0.0], "mat": 1},
        ],
        "lod2": [
            {"op": "box", "size": [3.0, 1.4, 0.9], "pos": [0.0, 0.7, 0.0], "mat": 1},
        ],
        "notes": "Lively Jaipur bazaar sidewalk merchandise cluster (fabric rolls, brass pots, hanging textile rack, produce crates)."
    }
    json.dump(display, open(os.path.join(P5_CAT, "handmade_p5w9.bazaar.shop_display_cluster.json"), "w"), indent=2)

    # 6. NEW Recipe: handmade_p5w9.street.roundabout_planter_arc (sandstone kerb + bougainvillea hedge)
    planter = {
        "id": "handmade_p5w9.street.roundabout_planter_arc",
        "label": "Jaipur Sandstone Kerb Bougainvillea Planter",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "street", "vegetation", "planter", "z13", "class:default"],
        "bbox": [6.2, 1.45, 1.6],
        "materials": [
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#d4866c", "roughness": 0.82, "metalness": 0.02},
            {"color": "#f2eae0", "roughness": 0.84, "metalness": 0.02},
            {"tex": "handmade_p5w9/bougainvillea_hedge_a", "color": "#ffffff", "roughness": 0.88, "metalness": 0.0}
        ],
        "variants": [{"name": "a", "partColors": [None, None, None]}],
        "parts": [
            # Red sandstone planter box with white chuna coping lip
            {"op": "box", "size": [6.0, 0.52, 1.38], "pos": [0.0, 0.26, 0.0], "mat": 0},
            {"op": "box", "size": [6.12, 0.10, 1.48], "pos": [0.0, 0.56, 0.0], "mat": 1},
            # Lush bougainvillea & marigold shrub clusters
            {"op": "box", "size": [5.6, 0.62, 1.10], "pos": [0.0, 0.88, 0.0], "mat": 2},
            {"op": "box", "size": [1.35, 0.34, 0.92], "pos": [-2.0, 1.24, 0.0], "mat": 2, "mirror": "x"},
            {"op": "box", "size": [1.65, 0.40, 0.98], "pos": [0.0, 1.24, 0.0], "mat": 2},
        ],
        "lod1": [
            {"op": "box", "size": [6.0, 0.58, 1.4], "pos": [0.0, 0.29, 0.0], "mat": 0},
            {"op": "box", "size": [5.6, 0.70, 1.12], "pos": [0.0, 0.92, 0.0], "mat": 2},
        ],
        "lod2": [
            {"op": "box", "size": [6.0, 1.1, 1.4], "pos": [0.0, 0.55, 0.0], "mat": 2},
        ],
        "notes": "Red-sandstone kerbed bougainvillea & marigold planter for Kanwatia Circle, Sarua Haveli Chowk, and Sikar Road dividers."
    }
    json.dump(planter, open(os.path.join(P5_CAT, "handmade_p5w9.street.roundabout_planter_arc.json"), "w"), indent=2)
    print("Upgraded Kanwatia Fountain + Dhaba Stall, and created 4 new handmade_p5w9 recipes")


if __name__ == "__main__":
    generate_textures()
    upgrade_z13_buildings()
    upgrade_hero_recipes()
    upgrade_and_create_p5w9_recipes()
