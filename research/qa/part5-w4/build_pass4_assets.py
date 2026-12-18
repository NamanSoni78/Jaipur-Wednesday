#!/usr/bin/env python3
"""
Pass 4 Mastercraft Asset Pipeline for Part 5 W4:
1. Generates 6 new bespoke 256x256 procedural PBR PNG textures in public/assets/objects/tex/handmade_p5w4/
2. Upgrades all 6 handmade_z04 + 10 handmade_z05 recipes with authentic textures, variants, and night lightEmit
3. Upgrades the 4 Pass 3 handmade_p5w4 recipes to use dedicated Pass 4 textures
4. Authors 4 brand-new handmade_p5w4 hero recipes (12 -> 16 total, 32 custom W4 recipes total)
"""
import json, math, os, random, struct, zlib, glob

TEX_DIR = "public/assets/objects/tex/handmade_p5w4"
os.makedirs(TEX_DIR, exist_ok=True)


def write_png(path, width, height, rgb_fn):
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            r, g, b = rgb_fn(x, y, width, height)
            raw.append(max(0, min(255, int(r))))
            raw.append(max(0, min(255, int(g))))
            raw.append(max(0, min(255, int(b))))

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def h2d(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def generate_textures():
    W = H = 256

    # 1. Jaipur terracotta-pink weathered lime plaster
    def pink_plaster(x, y, w, h):
        n1 = h2d(x // 4, y // 4, 11)
        n2 = h2d(x // 16, y // 16, 12)
        streak = math.sin(x * 0.08 + n2 * 3.0) * 6.0 * (y / h)
        border = 1 if (y < 14 or y > h - 14) else 0
        if border:
            return (242 - n1 * 18, 234 - n1 * 16, 220 - n1 * 16)
        r = 198 + (n1 - 0.5) * 20 + (n2 - 0.5) * 18 - streak
        g = 112 + (n1 - 0.5) * 16 + (n2 - 0.5) * 14 - streak * 0.8
        b = 94 + (n1 - 0.5) * 14 + (n2 - 0.5) * 12 - streak * 0.7
        return (r, g, b)

    # 2. Veined Makrana white marble
    def makrana_marble(x, y, w, h):
        v = math.sin((x * 0.045 + y * 0.025) + math.sin(y * 0.06) * 2.2)
        vein = max(0.0, 1.0 - abs(v) * 6.5)
        n = h2d(x // 4, y // 4, 21)
        tile = 1 if (x % 64 < 2 or y % 64 < 2) else 0
        base = 238 - vein * 28 - tile * 24 + (n - 0.5) * 8
        return (base, base - 4, base - 10)

    # 3. Corrugated weathered industrial tin
    def corrugated_tin(x, y, w, h):
        ridge = math.sin(x * 0.39) * 24.0
        n = h2d(x // 8, y // 8, 31)
        rust = max(0.0, h2d(x // 12, y // 12, 32) - 0.72) * 3.2
        seam = 1 if (y % 128 < 2) else 0
        r = 132 + ridge + rust * 55 - seam * 35 + (n - 0.5) * 12
        g = 144 + ridge + rust * 10 - seam * 35 + (n - 0.5) * 12
        b = 156 + ridge - rust * 30 - seam * 35 + (n - 0.5) * 12
        return (r, g, b)

    # 4. Rough stacked Aravalli quartzite fort stone
    def amagarh_quartzite(x, y, w, h):
        row = y // 24
        off = (row % 2) * 22
        bx = (x + off) // 44
        mortar = (y % 24 < 3) or ((x + off) % 44 < 3)
        n = h2d(bx, row, 41)
        fine = h2d(x // 3, y // 3, 42)
        if mortar:
            return (110 + fine * 16, 98 + fine * 14, 82 + fine * 12)
        r = 152 + (n - 0.5) * 36 + (fine - 0.5) * 18
        g = 128 + (n - 0.5) * 30 + (fine - 0.5) * 16
        b = 98 + (n - 0.5) * 24 + (fine - 0.5) * 14
        return (r, g, b)

    # 5. Vibrant painted Rajasthani dhaba / chai tapri fascia
    def painted_dhaba(x, y, w, h):
        n = h2d(x // 4, y // 4, 51)
        if y < 28 or y > h - 28:
            # Saffron / marigold decorative band
            pat = 1 if ((x // 16 + y // 16) % 2 == 0) else 0
            return (230 - pat * 25 + (n - 0.5) * 12, 138 + pat * 30, 32 + pat * 15)
        if y < 40 or y > h - 40:
            # White & teal border stripe
            return (240 - n * 14, 236 - n * 14, 224 - n * 14)
        # Deep Rajasthani royal blue / red-orange body
        band = (x // 32) % 2
        r = (205 if band else 188) + (n - 0.5) * 16
        g = (62 if band else 48) + (n - 0.5) * 14
        b = (42 if band else 36) + (n - 0.5) * 12
        return (r, g, b)

    # 6. Carved Karauli / Bansi Paharpur fluted sandstone
    def carved_sandstone(x, y, w, h):
        flute = math.sin(x * 0.25) * 14.0
        course = 1 if (y % 48 < 2) else 0
        n = h2d(x // 4, y // 4, 61)
        r = 196 + flute - course * 28 + (n - 0.5) * 16
        g = 148 + flute * 0.85 - course * 24 + (n - 0.5) * 14
        b = 104 + flute * 0.7 - course * 18 + (n - 0.5) * 12
        return (r, g, b)

    specs = [
        ("jaipur_pink_plaster.png", pink_plaster),
        ("makrana_marble_veined.png", makrana_marble),
        ("corrugated_industrial_tin.png", corrugated_tin),
        ("amagarh_quartzite_ruin.png", amagarh_quartzite),
        ("painted_dhaba_signage.png", painted_dhaba),
        ("carved_ghat_sandstone.png", carved_sandstone),
    ]
    for name, fn in specs:
        write_png(os.path.join(TEX_DIR, name), W, H, fn)
    print(f"Generated {len(specs)} bespoke 256x256 PBR textures in {TEX_DIR}")


def upgrade_existing_handmade():
    # Texture mapping heuristics by recipe id + material color luminance
    z04_tex = {
        "handmade_z04.biopark.entry_arch.a": ("tex/handmade_p5w4/carved_ghat_sandstone.png", "tex/handmade_p5w4/amagarh_quartzite_ruin.png", True),
        "handmade_z04.biopark.watchtower.a": ("tex/handmade_p5w4/amagarh_quartzite_ruin.png", "tex/handmade_p5w4/dhaba_tin_roof.png", True),
        "handmade_z04.kanak.govind_deoji_mandapa.a": ("tex/handmade_p5w4/makrana_marble_veined.png", "tex/handmade_p5w4/carved_ghat_sandstone.png", True),
        "handmade_z04.kanak.parikrama_fountain.a": ("tex/handmade_p5w4/makrana_marble_veined.png", "tex/handmade_p5w4/carved_ghat_sandstone.png", True),
        "handmade_z04.kanak.terrace_channel.a": ("tex/handmade_p5w4/carved_ghat_sandstone.png", "tex/handmade_p5w4/kota_plaza_pavers.png", False),
        "handmade_z04.quarry.crusher_hopper.a": ("tex/handmade_p5w4/corrugated_industrial_tin.png", "tex/handmade_p5w4/amagarh_quartzite_ruin.png", True),
    }
    z05_tex = {
        "handmade_z05.fort.amagarh_watchtower.ruin.a": ("tex/handmade_p5w4/amagarh_quartzite_ruin.png", "tex/handmade_p5w4/aravalli_rubble_fort.png", True),
        "handmade_z05.gate.amagarh_reserve.arch.a": ("tex/handmade_p5w4/jaipur_pink_plaster.png", "tex/handmade_p5w4/carved_ghat_sandstone.png", True),
        "handmade_z05.highway.dhaba_charpai_canopy.a": ("tex/handmade_p5w4/painted_dhaba_signage.png", "tex/handmade_p5w4/dhaba_tin_roof.png", True),
        "handmade_z05.highway.dharamkanta_gantry.a": ("tex/handmade_p5w4/corrugated_industrial_tin.png", "tex/handmade_p5w4/sh55_highway_sign.png", True),
        "handmade_z05.highway.petrol_canopy.sh55.a": ("tex/handmade_p5w4/corrugated_industrial_tin.png", "tex/handmade_p5w4/painted_dhaba_signage.png", True),
        "handmade_z05.industrial.marble_slab_rack.a": ("tex/handmade_p5w4/makrana_marble_veined.png", "tex/handmade_p5w4/corrugated_industrial_tin.png", False),
        "handmade_z05.industrial.stone_gangsaw_shed.a": ("tex/handmade_p5w4/corrugated_industrial_tin.png", "tex/handmade_p5w4/amagarh_quartzite_ruin.png", True),
        "handmade_z05.reserve.leopard_machan_tower.a": ("tex/handmade_p5w4/amagarh_quartzite_ruin.png", "tex/handmade_p5w4/dhaba_tin_roof.png", False),
        "handmade_z05.temple.vaishno_torana.gate.a": ("tex/handmade_p5w4/jaipur_pink_plaster.png", "tex/handmade_p5w4/carved_ghat_sandstone.png", True),
        "handmade_z05.village.shamshan_pyre_platform.a": ("tex/handmade_p5w4/carved_ghat_sandstone.png", "tex/handmade_p5w4/kota_plaza_pavers.png", False),
    }

    upgraded = 0
    for cat, mapping in [("handmade_z04", z04_tex), ("handmade_z05", z05_tex)]:
        for rid, (tex0, tex1, add_light) in mapping.items():
            path = f"public/assets/objects/catalog/{cat}/{rid}.json"
            if not os.path.exists(path):
                continue
            j = json.load(open(path))
            mats = j.get("materials", [])
            if len(mats) >= 1 and "map" not in mats[0]:
                mats[0]["map"] = tex0
            if len(mats) >= 2 and "map" not in mats[1] and not mats[1].get("emissive"):
                mats[1]["map"] = tex1
            # Ensure variants exist (at least 3 named variants)
            if not j.get("variants") or not isinstance(j.get("variants"), list):
                base_colors = [m.get("color", "#C89B74") if not m.get("emissive") else None for m in mats]
                v2 = list(base_colors)
                v3 = list(base_colors)
                if v2: v2[0] = "#C99A63"
                if v3: v3[0] = "#C77D68"
                j["variants"] = [
                    {"name": "jaipur_default", "partColors": base_colors},
                    {"name": "amber_ochre", "partColors": v2},
                    {"name": "weathered_pink", "partColors": v3},
                ]
            # Ensure lightEmit anchor for night-lit structures
            if add_light:
                anchors = j.get("anchors") or {}
                if "lightEmit" not in anchors:
                    bb = j.get("bbox", [4.0, 4.0, 4.0])
                    anchors["lightEmit"] = [0.0, round(min(bb[1] * 0.78, bb[1] - 0.35), 2), 0.0]
                j["anchors"] = anchors
            with open(path, "w") as f:
                json.dump(j, f, indent=2)
                f.write("\n")
            upgraded += 1

    # Also upgrade the 4 Pass 3 handmade_p5w4 recipes to use dedicated Pass 4 textures
    p3_tex_upgrades = {
        "handmade_p5w4.bazaar.chai_tapri_kiosk.a": {0: "tex/handmade_p5w4/painted_dhaba_signage.png", 4: "tex/handmade_p5w4/corrugated_industrial_tin.png"},
        "handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a": {0: "tex/handmade_p5w4/carved_ghat_sandstone.png"},
        "handmade_p5w4.fort.amber_stepped_bastion.a": {0: "tex/handmade_p5w4/amagarh_quartzite_ruin.png", 1: "tex/handmade_p5w4/carved_ghat_sandstone.png"},
        "handmade_p5w4.highway.agra_road_dhaba_sign.a": {0: "tex/handmade_p5w4/painted_dhaba_signage.png", 1: "tex/handmade_p5w4/corrugated_industrial_tin.png"},
    }
    for rid, m_updates in p3_tex_upgrades.items():
        path = f"public/assets/objects/catalog/handmade_p5w4/{rid}.json"
        if os.path.exists(path):
            j = json.load(open(path))
            for idx, tex in m_updates.items():
                if idx < len(j["materials"]):
                    j["materials"][idx]["map"] = tex
            with open(path, "w") as f:
                json.dump(j, f, indent=2)
                f.write("\n")
            upgraded += 1

    print(f"Upgraded {upgraded} existing handmade_z04/z05/p5w4 recipes with textures, variants & lightEmit")


def build_pass4_new_recipes():
    out_dir = "public/assets/objects/catalog/handmade_p5w4"
    recipes = [
        # 1. Amber Baori Pavilion (stepped heritage stepwell chhatri)
        {
            "id": "handmade_p5w4.heritage.amber_baori_pavilion.a",
            "label": "Amber Baori Stepped Chhatri Pavilion",
            "category": "handmade_p5w4",
            "tags": ["heritage", "baori", "chhatri", "amber", "jaipur"],
            "bbox": [4.2, 4.4, 4.2],
            "materials": [
                {"color": "#C99A6A", "roughness": 0.84, "metalness": 0.0, "map": "tex/handmade_p5w4/carved_ghat_sandstone.png"},
                {"color": "#C9755E", "roughness": 0.82, "metalness": 0.0, "map": "tex/handmade_p5w4/jaipur_pink_plaster.png"},
                {"color": "#EDE5D4", "roughness": 0.62, "metalness": 0.0, "map": "tex/handmade_p5w4/makrana_marble_veined.png"},
                {"color": "#D49B35", "roughness": 0.35, "metalness": 0.78},
                {"color": "#FFF2BD", "roughness": 0.14, "metalness": 0.0, "emissive": "#FF9E2C", "emissiveIntensity": 2.8},
            ],
            "variants": {
                "amber_sandstone": {"0": "#C99A6A", "1": "#C9755E"},
                "pink_jaipur": {"0": "#C9755E", "1": "#B5624E"},
                "makrana_cream": {"0": "#E5DBC8", "1": "#C99A6A"},
            },
            "parts": [
                {"op": "box", "pos": [0, 0.22, 0], "size": [4.1, 0.44, 4.1], "mat": 0},
                {"op": "box", "pos": [0, 0.56, 0], "size": [3.5, 0.24, 3.5], "mat": 2},
                {"op": "box", "pos": [-1.3, 1.68, -1.3], "size": [0.34, 2.0, 0.34], "mat": 0},
                {"op": "box", "pos": [1.3, 1.68, -1.3], "size": [0.34, 2.0, 0.34], "mat": 0},
                {"op": "box", "pos": [-1.3, 1.68, 1.3], "size": [0.34, 2.0, 0.34], "mat": 0},
                {"op": "box", "pos": [1.3, 1.68, 1.3], "size": [0.34, 2.0, 0.34], "mat": 0},
                {"op": "box", "pos": [0, 2.74, -1.3], "size": [3.0, 0.26, 0.38], "mat": 1},
                {"op": "box", "pos": [0, 2.74, 1.3], "size": [3.0, 0.26, 0.38], "mat": 1},
                {"op": "box", "pos": [-1.3, 2.74, 0], "size": [0.38, 0.26, 3.0], "mat": 1},
                {"op": "box", "pos": [1.3, 2.74, 0], "size": [0.38, 0.26, 3.0], "mat": 1},
                {"op": "box", "pos": [0, 2.98, 0], "size": [3.7, 0.22, 3.7], "mat": 0},
                {"op": "cyl", "pos": [0, 3.45, 0], "size": [0.9, 1.45, 0.72], "seg": 8, "mat": 2},
                {"op": "cyl", "pos": [0, 3.95, 0], "size": [0.16, 0.88, 0.32], "seg": 8, "mat": 2},
                {"op": "cyl", "pos": [0, 4.24, 0], "size": [0.04, 0.12, 0.28], "seg": 6, "mat": 3},
                {"op": "box", "pos": [0, 2.38, 0], "size": [0.34, 0.38, 0.34], "mat": 4},
            ],
            "lod1": [
                {"op": "box", "pos": [0, 0.34, 0], "size": [4.1, 0.68, 4.1], "mat": 0},
                {"op": "box", "pos": [0, 1.78, 0], "size": [3.0, 2.2, 3.0], "mat": 1},
                {"op": "cyl", "pos": [0, 3.55, 0], "size": [0.3, 1.45, 1.3], "seg": 6, "mat": 2},
            ],
            "lod2": [
                {"op": "box", "pos": [0, 1.5, 0], "size": [3.8, 3.0, 3.8], "mat": 0},
                {"op": "box", "pos": [0, 3.6, 0], "size": [2.2, 1.2, 2.2], "mat": 2},
            ],
            "anchors": {"lightEmit": [0.0, 2.38, 0.0]},
            "notes": "Pass 4 Jaipur baori/stepwell chhatri pavilion with carved sandstone base, Makrana dome, brass kalash, and hanging diya lantern.",
        },
        # 2. Jaipur Auto-Rickshaw Stand Shelter
        {
            "id": "handmade_p5w4.street.jaipur_auto_stand_shelter.a",
            "label": "Jaipur Auto-Rickshaw Stand Shelter",
            "category": "handmade_p5w4",
            "tags": ["street", "transit", "auto_stand", "jaipur", "corridor"],
            "bbox": [4.6, 2.9, 2.2],
            "materials": [
                {"color": "#2E7D52", "roughness": 0.52, "metalness": 0.38, "map": "tex/handmade_p5w4/corrugated_industrial_tin.png"},
                {"color": "#D4886A", "roughness": 0.78, "metalness": 0.0, "map": "tex/handmade_p5w4/jaipur_pink_plaster.png"},
                {"color": "#C94E35", "roughness": 0.68, "metalness": 0.1, "map": "tex/handmade_p5w4/painted_dhaba_signage.png"},
                {"color": "#B8A994", "roughness": 0.88, "metalness": 0.0, "map": "tex/handmade_p5w4/kota_plaza_pavers.png"},
                {"color": "#414852", "roughness": 0.48, "metalness": 0.68},
                {"color": "#F5FAFF", "roughness": 0.12, "metalness": 0.0, "emissive": "#FFE6B0", "emissiveIntensity": 2.6},
            ],
            "variants": {
                "jaipur_auto_green": {"0": "#2E7D52", "2": "#C94E35"},
                "jctsl_blue": {"0": "#2E5B88", "2": "#D98A2B"},
                "heritage_terracotta": {"0": "#A8563E", "2": "#C98D32"},
            },
            "parts": [
                {"op": "box", "pos": [0, 0.09, 0], "size": [4.5, 0.18, 2.1], "mat": 3},
                {"op": "box", "pos": [-2.05, 1.32, -0.82], "size": [0.14, 2.3, 0.14], "mat": 4},
                {"op": "box", "pos": [2.05, 1.32, -0.82], "size": [0.14, 2.3, 0.14], "mat": 4},
                {"op": "box", "pos": [-2.05, 1.28, 0.78], "size": [0.14, 2.22, 0.14], "mat": 4},
                {"op": "box", "pos": [2.05, 1.28, 0.78], "size": [0.14, 2.22, 0.14], "mat": 4},
                {"op": "box", "pos": [0, 1.15, -0.86], "size": [4.1, 1.85, 0.12], "mat": 1},
                {"op": "box", "pos": [0, 0.56, -0.45], "size": [3.5, 0.1, 0.55], "mat": 4},
                {"op": "box", "pos": [-1.5, 0.34, -0.45], "size": [0.12, 0.38, 0.45], "mat": 4},
                {"op": "box", "pos": [0.0, 0.34, -0.45], "size": [0.12, 0.38, 0.45], "mat": 4},
                {"op": "box", "pos": [1.5, 0.34, -0.45], "size": [0.12, 0.38, 0.45], "mat": 4},
                {"op": "box", "pos": [0, 2.52, 0.0], "size": [4.55, 0.14, 2.15], "mat": 0},
                {"op": "box", "pos": [0, 2.68, 0.94], "size": [4.35, 0.38, 0.12], "mat": 2},
                {"op": "box", "pos": [0, 2.36, 0.15], "size": [1.8, 0.08, 0.14], "mat": 5},
                {"op": "box", "pos": [-2.05, 1.55, 0.86], "size": [0.42, 0.56, 0.08], "mat": 2},
            ],
            "lod1": [
                {"op": "box", "pos": [0, 0.1, 0], "size": [4.5, 0.2, 2.1], "mat": 3},
                {"op": "box", "pos": [0, 1.2, -0.82], "size": [4.2, 2.1, 0.2], "mat": 1},
                {"op": "box", "pos": [0, 2.58, 0], "size": [4.55, 0.36, 2.15], "mat": 0},
            ],
            "lod2": [
                {"op": "box", "pos": [0, 1.4, 0], "size": [4.5, 2.8, 2.1], "mat": 0},
            ],
            "anchors": {"lightEmit": [0.0, 2.32, 0.15]},
            "notes": "Pass 4 Jaipur auto-rickshaw transit shelter for Amer Road, SH-55, and Agra Road junctions with overhead tube light and painted fascia.",
        },
        # 3. Aravalli Retaining Parapet Wall (for steep slope cuts)
        {
            "id": "handmade_p5w4.wall.aravalli_retaining_parapet.a",
            "label": "Aravalli Quartzite Retaining Parapet Wall",
            "category": "handmade_p5w4",
            "tags": ["wall", "retaining", "aravalli", "slope", "ground"],
            "bbox": [6.0, 2.4, 1.2],
            "materials": [
                {"color": "#9B8366", "roughness": 0.92, "metalness": 0.0, "map": "tex/handmade_p5w4/amagarh_quartzite_ruin.png"},
                {"color": "#C49568", "roughness": 0.85, "metalness": 0.0, "map": "tex/handmade_p5w4/carved_ghat_sandstone.png"},
                {"color": "#7E6D5A", "roughness": 0.94, "metalness": 0.0, "map": "tex/handmade_p5w4/aravalli_rubble_fort.png"},
            ],
            "variants": {
                "aravalli_quartzite": {"0": "#9B8366", "1": "#C49568"},
                "amber_sandstone": {"0": "#B28E67", "1": "#D0A172"},
                "dark_hill_rubble": {"0": "#7B6B58", "1": "#A68768"},
            },
            "parts": [
                {"op": "box", "pos": [0, 0.45, 0], "size": [5.95, 0.9, 1.15], "mat": 2},
                {"op": "box", "pos": [0, 1.32, 0], "size": [5.9, 0.86, 0.88], "mat": 0},
                {"op": "box", "pos": [-2.75, 1.15, 0.05], "size": [0.46, 2.25, 1.08], "mat": 1},
                {"op": "box", "pos": [0.0, 1.15, 0.05], "size": [0.44, 2.25, 1.05], "mat": 1},
                {"op": "box", "pos": [2.75, 1.15, 0.05], "size": [0.46, 2.25, 1.08], "mat": 1},
                {"op": "box", "pos": [0, 1.88, 0], "size": [5.96, 0.24, 0.96], "mat": 1},
                {"op": "box", "pos": [-1.85, 2.16, 0], "size": [0.85, 0.34, 0.64], "mat": 0},
                {"op": "box", "pos": [-0.62, 2.16, 0], "size": [0.85, 0.34, 0.64], "mat": 0},
                {"op": "box", "pos": [0.62, 2.16, 0], "size": [0.85, 0.34, 0.64], "mat": 0},
                {"op": "box", "pos": [1.85, 2.16, 0], "size": [0.85, 0.34, 0.64], "mat": 0},
            ],
            "lod1": [
                {"op": "box", "pos": [0, 1.05, 0], "size": [5.95, 2.1, 1.05], "mat": 0},
                {"op": "box", "pos": [0, 2.2, 0], "size": [5.95, 0.32, 0.8], "mat": 1},
            ],
            "lod2": [
                {"op": "box", "pos": [0, 1.15, 0], "size": [5.95, 2.3, 1.05], "mat": 0},
            ],
            "notes": "Pass 4 heavy quartzite masonry retaining wall with buttressed piers and crenellated parapet for Aravalli slope road cuts.",
        },
        # 4. Kanak Mughal Garden Chabutra
        {
            "id": "handmade_p5w4.garden.kanak_mughal_chabutra.a",
            "label": "Kanak Vrindavan Mughal Garden Chabutra",
            "category": "handmade_p5w4",
            "tags": ["garden", "mughal", "chabutra", "kanak", "heritage"],
            "bbox": [3.6, 2.3, 3.6],
            "materials": [
                {"color": "#ECE4D5", "roughness": 0.58, "metalness": 0.0, "map": "tex/handmade_p5w4/makrana_marble_veined.png"},
                {"color": "#C9755E", "roughness": 0.82, "metalness": 0.0, "map": "tex/handmade_p5w4/jaipur_pink_plaster.png"},
                {"color": "#C49568", "roughness": 0.84, "metalness": 0.0, "map": "tex/handmade_p5w4/carved_ghat_sandstone.png"},
                {"color": "#D49B35", "roughness": 0.36, "metalness": 0.78},
                {"color": "#FFF0B8", "roughness": 0.14, "metalness": 0.0, "emissive": "#FFAA38", "emissiveIntensity": 2.7},
            ],
            "variants": {
                "makrana_pink": {"0": "#ECE4D5", "1": "#C9755E"},
                "amber_sandstone": {"0": "#DFD1B8", "1": "#C49568"},
                "palace_cream": {"0": "#F2ECE0", "1": "#B56A54"},
            },
            "parts": [
                {"op": "cyl", "pos": [0, 0.24, 0], "size": [1.72, 1.78, 0.48], "seg": 8, "mat": 2},
                {"op": "cyl", "pos": [0, 0.58, 0], "size": [1.52, 1.58, 0.2], "seg": 8, "mat": 0},
                {"op": "box", "pos": [0, 0.86, -1.35], "size": [1.3, 0.36, 0.18], "mat": 1},
                {"op": "box", "pos": [0, 0.86, 1.35], "size": [1.3, 0.36, 0.18], "mat": 1},
                {"op": "box", "pos": [-1.35, 0.86, 0], "size": [0.18, 0.36, 1.3], "mat": 1},
                {"op": "box", "pos": [1.35, 0.86, 0], "size": [0.18, 0.36, 1.3], "mat": 1},
                {"op": "cyl", "pos": [0, 1.02, 0], "size": [0.32, 0.44, 0.68], "seg": 8, "mat": 0},
                {"op": "cyl", "pos": [0, 1.56, 0], "size": [0.12, 0.24, 0.42], "seg": 6, "mat": 3},
                {"op": "box", "pos": [0, 1.94, 0], "size": [0.34, 0.36, 0.34], "mat": 4},
                {"op": "cyl", "pos": [0, 2.2, 0], "size": [0.04, 0.26, 0.18], "seg": 6, "mat": 3},
            ],
            "lod1": [
                {"op": "cyl", "pos": [0, 0.34, 0], "size": [1.68, 1.75, 0.68], "seg": 6, "mat": 2},
                {"op": "cyl", "pos": [0, 1.45, 0], "size": [0.25, 0.42, 1.55], "seg": 6, "mat": 0},
            ],
            "lod2": [
                {"op": "box", "pos": [0, 0.35, 0], "size": [3.2, 0.7, 3.2], "mat": 2},
                {"op": "box", "pos": [0, 1.45, 0], "size": [0.7, 1.5, 0.7], "mat": 0},
            ],
            "anchors": {"lightEmit": [0.0, 1.94, 0.0]},
            "notes": "Pass 4 octagonal Makrana marble & Jaipur pink Mughal garden chabutra with brass lantern finial for Kanak Vrindavan and Jal Mahal lawns.",
        },
    ]
    for r in recipes:
        if isinstance(r.get("variants"), dict):
            base_cols = [m.get("color") if not m.get("emissive") else None for m in r["materials"]]
            vlist = []
            for vname, overrides in r["variants"].items():
                cols = list(base_cols)
                for k, val in overrides.items():
                    cols[int(k)] = val
                vlist.append({"name": vname, "partColors": cols})
            r["variants"] = vlist
        p = os.path.join(out_dir, f"{r['id']}.json")
        with open(p, "w") as f:
            json.dump(r, f, indent=2)
            f.write("\n")
    print(f"Wrote {len(recipes)} brand-new Pass 4 hero recipes in {out_dir}")


if __name__ == "__main__":
    generate_textures()
    upgrade_existing_handmade()
    build_pass4_new_recipes()
