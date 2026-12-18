#!/usr/bin/env python3
"""
Builds 8 bespoke handmade_p5w4 recipes (exact Part-1 schema) + 8 crisp 512x512
procedural textures for Part 5 W4 (z04 Amber Ridge Wilds + z05 Eastern Hills & Agra Road Wilds).
"""
import glob, json, os, random
from PIL import Image, ImageDraw

TEX_DIR = "public/assets/objects/tex/handmade_p5w4"
CAT_DIR = "public/assets/objects/catalog/handmade_p5w4"
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(CAT_DIR, exist_ok=True)


def noise_px(img, amp=8, seed=42):
    rng = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            d = rng.randint(-amp, amp)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))


def make_textures():
    # 1. Kanak sandstone jaali & Jaipur pink plaster
    img = Image.new("RGB", (512, 512), (206, 126, 108))
    dr = ImageDraw.Draw(img)
    for y in range(0, 512, 64):
        dr.line([(0, y), (512, y)], fill=(238, 224, 206), width=3)
    for y in range(16, 512, 64):
        for x in range(16, 512, 64):
            dr.rectangle([x, y, x + 36, y + 36], outline=(245, 232, 214), width=3)
            dr.polygon([(x + 18, y + 4), (x + 32, y + 18), (x + 18, y + 32), (x + 4, y + 18)], fill=(150, 82, 68), outline=(245, 232, 214))
    noise_px(img, 7, 101)
    img.save(f"{TEX_DIR}/kanak_sandstone_jaali.png")

    # 2. Amer bazaar terracotta-ochre striped awning
    img = Image.new("RGB", (512, 512), (186, 68, 44))
    dr = ImageDraw.Draw(img)
    colors = [(186, 68, 44), (232, 186, 98), (154, 46, 36), (242, 228, 198)]
    for i, x in enumerate(range(0, 512, 32)):
        dr.rectangle([x, 0, x + 31, 512], fill=colors[i % len(colors)])
    for y in range(460, 512, 16):
        dr.line([(0, y), (512, y)], fill=(120, 32, 24), width=4)
    noise_px(img, 6, 102)
    img.save(f"{TEX_DIR}/amer_bazaar_awning.png")

    # 3. SH-55 highway directional gantry sign
    img = Image.new("RGB", (512, 512), (18, 104, 58))
    dr = ImageDraw.Draw(img)
    dr.rectangle([16, 16, 496, 496], outline=(245, 248, 245), width=12)
    dr.rectangle([44, 60, 468, 150], fill=(242, 246, 240))
    dr.rectangle([44, 185, 360, 235], fill=(242, 246, 240))
    dr.rectangle([44, 270, 420, 320], fill=(248, 212, 64))
    dr.rectangle([44, 360, 260, 410], fill=(242, 246, 240))
    dr.polygon([(390, 385), (455, 385), (430, 350), (475, 398), (430, 445), (455, 410), (390, 410)], fill=(248, 248, 248))
    noise_px(img, 4, 103)
    img.save(f"{TEX_DIR}/sh55_highway_sign.png")

    # 4. Aravalli quartzite rubble fort masonry
    img = Image.new("RGB", (512, 512), (126, 114, 98))
    dr = ImageDraw.Draw(img)
    rng = random.Random(104)
    y = 0
    while y < 508:
        rh = rng.randint(28, 48)
        x = 0
        while x < 508:
            rw = rng.randint(44, 96)
            tone = rng.randint(-22, 22)
            col = (max(60, min(210, 146 + tone)), max(55, min(195, 130 + tone)), max(48, min(175, 108 + tone)))
            x1 = min(511, x + rw - 2)
            y1 = min(511, y + rh - 2)
            if x1 > x + 2 and y1 > y + 2:
                dr.rectangle([x + 2, y + 2, x1, y1], fill=col, outline=(78, 70, 60), width=3)
            x += rw
        y += rh
    noise_px(img, 10, 104)
    img.save(f"{TEX_DIR}/aravalli_rubble_fort.png")

    # 5. Kota stone & red-sandstone heritage plaza pavers
    img = Image.new("RGB", (512, 512), (168, 152, 136))
    dr = ImageDraw.Draw(img)
    for row in range(8):
        for col_i in range(8):
            x0, y0 = col_i * 64, row * 64
            is_border = (row == 0 or row == 7 or col_i == 0 or col_i == 7)
            fill = (182, 108, 92) if is_border else ((172, 166, 154) if (row + col_i) % 2 == 0 else (158, 152, 142))
            dr.rectangle([x0 + 2, y0 + 2, x0 + 62, y0 + 62], fill=fill, outline=(110, 102, 94), width=2)
    noise_px(img, 8, 105)
    img.save(f"{TEX_DIR}/kota_plaza_pavers.png")

    # 6. Asphalt & painted black/white Jaipur kerb apron
    img = Image.new("RGB", (512, 512), (54, 56, 60))
    dr = ImageDraw.Draw(img)
    for x in range(0, 512, 64):
        c = (232, 232, 226) if (x // 64) % 2 == 0 else (38, 40, 44)
        dr.rectangle([x, 0, x + 63, 72], fill=c)
        dr.rectangle([x, 440, x + 63, 512], fill=c)
    dr.line([(0, 256), (512, 256)], fill=(235, 198, 72), width=10)
    noise_px(img, 9, 106)
    img.save(f"{TEX_DIR}/road_kerb_asphalt.png")

    # 7. Corrugated galvanized dhaba roof
    img = Image.new("RGB", (512, 512), (138, 144, 150))
    dr = ImageDraw.Draw(img)
    for x in range(0, 512, 16):
        dr.rectangle([x, 0, x + 7, 512], fill=(166, 172, 178))
        dr.rectangle([x + 8, 0, x + 15, 512], fill=(108, 114, 120))
    rng = random.Random(107)
    for _ in range(18):
        rx, ry = rng.randint(0, 460), rng.randint(0, 460)
        dr.ellipse([rx, ry, rx + rng.randint(18, 50), ry + rng.randint(12, 36)], fill=(142, 92, 64))
    noise_px(img, 6, 107)
    img.save(f"{TEX_DIR}/dhaba_tin_roof.png")

    # 8. Carved buff sandstone shrine masonry
    img = Image.new("RGB", (512, 512), (218, 192, 148))
    dr = ImageDraw.Draw(img)
    for y in range(0, 512, 64):
        dr.line([(0, y), (512, y)], fill=(158, 132, 96), width=3)
        off = 32 if (y // 64) % 2 else 0
        for x in range(off, 512, 64):
            dr.line([(x, y), (x, y + 64)], fill=(158, 132, 96), width=2)
    noise_px(img, 7, 108)
    img.save(f"{TEX_DIR}/buff_sandstone_shrine.png")


def mk_recipe(rid, label, bbox, materials, variants, parts, tags):
    return {
        "id": rid,
        "label": label,
        "category": "handmade_p5w4",
        "tags": tags,
        "bbox": bbox,
        "materials": materials,
        "variants": variants,
        "parts": parts,
    }


def make_recipes():
    # Clean any stale files
    for p in glob.glob(os.path.join(CAT_DIR, "*.json")):
        os.remove(p)

    T = "tex/handmade_p5w4"
    recipes = [
        # 1. Kanak Heritage Torana Arch
        mk_recipe(
            "handmade_p5w4.gate.kanak_heritage_arch.a",
            "Kanak Vrindavan Heritage Torana Arch",
            [7.4, 5.8, 1.6],
            [
                {"color": "#CE7E6C", "roughness": 0.82, "metalness": 0.0, "map": f"{T}/kanak_sandstone_jaali.png"},
                {"color": "#F0E0CC", "roughness": 0.72, "metalness": 0.0},
                {"color": "#E6D2B8", "roughness": 0.65, "metalness": 0.05},
                {"color": "#FFD47A", "roughness": 0.22, "metalness": 0.0, "emissive": "#FFAA33", "emissiveIntensity": 2.4},
            ],
            [
                {"name": "jaipur_pink_fresh", "partColors": ["#CE7E6C", "#F0E0CC", "#E6D2B8", None]},
                {"name": "sandstone_warm", "partColors": ["#C89D72", "#EFE2CE", "#DEC9A8", None]},
                {"name": "terracotta_heritage", "partColors": ["#BA6A56", "#EAD6BE", "#DFC6A6", None]},
            ],
            [
                {"op": "box", "pos": [-3.0, 2.2, 0.0], "size": [1.2, 4.4, 1.2], "mat": 0},
                {"op": "box", "pos": [3.0, 2.2, 0.0], "size": [1.2, 4.4, 1.2], "mat": 0},
                {"op": "box", "pos": [0.0, 4.55, 0.0], "size": [7.2, 1.1, 1.4], "mat": 0},
                {"op": "box", "pos": [0.0, 5.25, 0.0], "size": [7.4, 0.3, 1.6], "mat": 1},
                {"op": "box", "pos": [-3.0, 5.55, 0.0], "size": [0.75, 0.5, 0.75], "mat": 2},
                {"op": "box", "pos": [3.0, 5.55, 0.0], "size": [0.75, 0.5, 0.75], "mat": 2},
                {"op": "box", "pos": [-2.3, 3.3, 0.65], "size": [0.35, 0.55, 0.35], "mat": 3},
                {"op": "box", "pos": [2.3, 3.3, 0.65], "size": [0.35, 0.55, 0.35], "mat": 3},
            ],
            ["heritage", "gate", "z04", "emissive", "exterior"],
        ),
        # 2. Amer Valley Bazaar Canopy Stall
        mk_recipe(
            "handmade_p5w4.bazaar.amer_canopy_stall.a",
            "Amer Valley Bazaar Canopy Stall",
            [4.6, 3.5, 3.0],
            [
                {"color": "#B8A896", "roughness": 0.88, "metalness": 0.0, "map": f"{T}/kota_plaza_pavers.png"},
                {"color": "#D48470", "roughness": 0.84, "metalness": 0.0, "map": f"{T}/kanak_sandstone_jaali.png"},
                {"color": "#9E6444", "roughness": 0.78, "metalness": 0.0},
                {"color": "#C85A3A", "roughness": 0.85, "metalness": 0.0, "map": f"{T}/amer_bazaar_awning.png"},
                {"color": "#FFE099", "roughness": 0.25, "metalness": 0.0, "emissive": "#FFAA38", "emissiveIntensity": 2.2},
            ],
            [
                {"name": "amer_terracotta", "partColors": ["#B8A896", "#D48470", "#9E6444", "#C85A3A", None]},
                {"name": "saffron_awning", "partColors": ["#B2A492", "#CA7B68", "#8D563A", "#D6822E", None]},
                {"name": "indigo_craft", "partColors": ["#ABA090", "#D08674", "#7C4C34", "#3E5A88", None]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.2, 0.0], "size": [4.6, 0.4, 3.0], "mat": 0},
                {"op": "box", "pos": [0.0, 1.5, -1.25], "size": [4.4, 2.4, 0.3], "mat": 1},
                {"op": "box", "pos": [-2.1, 1.5, 0.0], "size": [0.22, 2.4, 2.6], "mat": 1},
                {"op": "box", "pos": [2.1, 1.5, 0.0], "size": [0.22, 2.4, 2.6], "mat": 1},
                {"op": "box", "pos": [0.0, 0.9, 0.9], "size": [4.0, 0.9, 0.7], "mat": 2},
                {"op": "box", "pos": [0.0, 2.95, 0.15], "size": [4.6, 0.25, 3.0], "mat": 3},
                {"op": "box", "pos": [0.0, 3.25, 1.35], "size": [3.8, 0.5, 0.18], "mat": 4},
            ],
            ["bazaar", "market", "z04", "z05", "emissive", "exterior"],
        ),
        # 3. SH-55 Highway Milestone Pylon & Gantry Sign
        mk_recipe(
            "handmade_p5w4.highway.sh55_milestone_pylon.a",
            "SH-55 Jamwa Ramgarh Highway Sign Pylon",
            [3.6, 5.2, 0.9],
            [
                {"color": "#8E8A84", "roughness": 0.9, "metalness": 0.0},
                {"color": "#6E747A", "roughness": 0.55, "metalness": 0.6},
                {"color": "#1E6E42", "roughness": 0.45, "metalness": 0.1, "map": f"{T}/sh55_highway_sign.png"},
                {"color": "#FFF2CC", "roughness": 0.2, "metalness": 0.0, "emissive": "#FFD27D", "emissiveIntensity": 2.6},
            ],
            [
                {"name": "sh55_green_std", "partColors": ["#8E8A84", "#6E747A", "#1E6E42", None]},
                {"name": "sh55_weathered", "partColors": ["#847E76", "#646A70", "#246440", None]},
                {"name": "nh_blue_accent", "partColors": ["#928E88", "#747A80", "#1E5284", None]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.25, 0.0], "size": [2.6, 0.5, 0.9], "mat": 0},
                {"op": "box", "pos": [-1.0, 2.5, 0.0], "size": [0.22, 4.6, 0.22], "mat": 1},
                {"op": "box", "pos": [1.0, 2.5, 0.0], "size": [0.22, 4.6, 0.22], "mat": 1},
                {"op": "box", "pos": [0.0, 4.0, 0.05], "size": [3.4, 1.6, 0.18], "mat": 2},
                {"op": "box", "pos": [0.0, 4.95, 0.35], "size": [2.6, 0.16, 0.25], "mat": 3},
            ],
            ["highway", "signage", "z04", "z05", "emissive", "exterior"],
        ),
        # 4. Aravalli Rubble Fort Bastion & Retaining Wall
        mk_recipe(
            "handmade_p5w4.fort.aravalli_bastion_wall.a",
            "Aravalli Quartzite Fort Rampart Wall",
            [8.0, 3.6, 1.6],
            [
                {"color": "#9A8B76", "roughness": 0.92, "metalness": 0.0, "map": f"{T}/aravalli_rubble_fort.png"},
                {"color": "#8C7D68", "roughness": 0.92, "metalness": 0.0, "map": f"{T}/aravalli_rubble_fort.png"},
                {"color": "#A6967E", "roughness": 0.9, "metalness": 0.0, "map": f"{T}/aravalli_rubble_fort.png"},
            ],
            [
                {"name": "amagarh_quartzite", "partColors": ["#9A8B76", "#8C7D68", "#A6967E"]},
                {"name": "nahargarh_buff", "partColors": ["#B29D7E", "#9E8A6E", "#BEA888"]},
                {"name": "monsoon_lichen", "partColors": ["#867E6E", "#787062", "#948C7C"]},
            ],
            [
                {"op": "box", "pos": [0.0, 1.4, 0.0], "size": [8.0, 2.8, 1.4], "mat": 0},
                {"op": "box", "pos": [-3.4, 1.3, 0.1], "size": [1.2, 2.6, 1.6], "mat": 1},
                {"op": "box", "pos": [3.4, 1.3, 0.1], "size": [1.2, 2.6, 1.6], "mat": 1},
                {"op": "box", "pos": [-2.8, 3.2, 0.0], "size": [1.2, 0.8, 1.2], "mat": 2},
                {"op": "box", "pos": [0.0, 3.2, 0.0], "size": [1.2, 0.8, 1.2], "mat": 2},
                {"op": "box", "pos": [2.8, 3.2, 0.0], "size": [1.2, 0.8, 1.2], "mat": 2},
            ],
            ["fort", "wall", "retaining", "z04", "z05", "exterior"],
        ),
        # 5. Kota Stone & Red-Sandstone Heritage Plaza Apron
        mk_recipe(
            "handmade_p5w4.ground.kota_plaza_slab.a",
            "Kota & Red-Sandstone Heritage Plaza Slab",
            [8.0, 0.28, 8.0],
            [
                {"color": "#B8A99A", "roughness": 0.86, "metalness": 0.0, "map": f"{T}/kota_plaza_pavers.png"},
            ],
            [
                {"name": "kota_heritage_a", "partColors": ["#B8A99A"]},
                {"name": "kota_warm_sand", "partColors": ["#C4B09B"]},
                {"name": "kota_weathered", "partColors": ["#A4998D"]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.12, 0.0], "size": [8.0, 0.24, 8.0], "mat": 0},
            ],
            ["ground", "plaza", "paver", "z04", "z05", "exterior"],
        ),
        # 6. Heavy Asphalt & Kerb Shoulder Apron
        mk_recipe(
            "handmade_p5w4.ground.road_kerb_apron.a",
            "Jaipur Kerb & Asphalt Shoulder Apron",
            [8.0, 0.34, 4.0],
            [
                {"color": "#484A4E", "roughness": 0.88, "metalness": 0.0, "map": f"{T}/road_kerb_asphalt.png"},
            ],
            [
                {"name": "asphalt_fresh", "partColors": ["#484A4E"]},
                {"name": "asphalt_dusty", "partColors": ["#5C5A56"]},
                {"name": "asphalt_worn", "partColors": ["#525356"]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.14, 0.0], "size": [8.0, 0.28, 4.0], "mat": 0},
            ],
            ["ground", "road", "kerb", "z04", "z05", "exterior"],
        ),
        # 7. SH-55 Highway Dhaba Dining Pavilion
        mk_recipe(
            "handmade_p5w4.dhaba.highway_pavilion.a",
            "SH-55 Highway Dhaba Pavilion",
            [7.2, 3.9, 5.4],
            [
                {"color": "#AFA394", "roughness": 0.88, "metalness": 0.0, "map": f"{T}/kota_plaza_pavers.png"},
                {"color": "#D4886A", "roughness": 0.86, "metalness": 0.0},
                {"color": "#585E64", "roughness": 0.6, "metalness": 0.5},
                {"color": "#8E949A", "roughness": 0.72, "metalness": 0.35, "map": f"{T}/dhaba_tin_roof.png"},
                {"color": "#FFE088", "roughness": 0.22, "metalness": 0.0, "emissive": "#FF9E2C", "emissiveIntensity": 2.4},
                {"color": "#C4B49E", "roughness": 0.8, "metalness": 0.0},
            ],
            [
                {"name": "sh55_punjabi_dhaba", "partColors": ["#AFA394", "#D4886A", "#585E64", "#8E949A", None, "#C4B49E"]},
                {"name": "marwari_bhojanalaya", "partColors": ["#A89C8E", "#C87A5C", "#52585E", "#848A90", None, "#B8A892"]},
                {"name": "chai_highway_stop", "partColors": ["#B4A898", "#CE9268", "#5E646A", "#949AA0", None, "#CABAA4"]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.2, 0.0], "size": [7.0, 0.4, 5.2], "mat": 0},
                {"op": "box", "pos": [0.0, 1.6, -2.35], "size": [6.8, 2.6, 0.32], "mat": 1},
                {"op": "box", "pos": [-3.1, 1.75, 2.2], "size": [0.18, 3.1, 0.18], "mat": 2},
                {"op": "box", "pos": [0.0, 1.75, 2.2], "size": [0.18, 3.1, 0.18], "mat": 2},
                {"op": "box", "pos": [3.1, 1.75, 2.2], "size": [0.18, 3.1, 0.18], "mat": 2},
                {"op": "box", "pos": [0.0, 3.35, 0.0], "size": [7.2, 0.22, 5.4], "mat": 3},
                {"op": "box", "pos": [0.0, 3.65, 2.55], "size": [5.4, 0.48, 0.18], "mat": 4},
                {"op": "box", "pos": [-1.8, 0.85, -1.5], "size": [2.4, 0.9, 0.9], "mat": 5},
            ],
            ["dhaba", "highway", "z05", "emissive", "exterior"],
        ),
        # 8. Aravalli Buff-Sandstone Shrine Chhatri Pavilion
        mk_recipe(
            "handmade_p5w4.temple.aravalli_shrine_chhatri.a",
            "Aravalli Buff-Sandstone Shrine Chhatri",
            [4.2, 5.2, 4.2],
            [
                {"color": "#D4B98E", "roughness": 0.84, "metalness": 0.0, "map": f"{T}/buff_sandstone_shrine.png"},
                {"color": "#DEC49A", "roughness": 0.8, "metalness": 0.0},
                {"color": "#E6D2AE", "roughness": 0.72, "metalness": 0.0},
                {"color": "#D4A438", "roughness": 0.35, "metalness": 0.7},
                {"color": "#FFE299", "roughness": 0.2, "metalness": 0.0, "emissive": "#FF9822", "emissiveIntensity": 2.6},
            ],
            [
                {"name": "aravalli_buff", "partColors": ["#D4B98E", "#DEC49A", "#E6D2AE", "#D4A438", None]},
                {"name": "makrana_ivory", "partColors": ["#E6DFD2", "#ECE6DA", "#F2EDE2", "#D4A438", None]},
                {"name": "karauli_red", "partColors": ["#B86B58", "#C67A66", "#D28A76", "#D4A438", None]},
            ],
            [
                {"op": "box", "pos": [0.0, 0.35, 0.0], "size": [4.2, 0.7, 4.2], "mat": 0},
                {"op": "box", "pos": [-1.4, 1.9, -1.4], "size": [0.36, 2.6, 0.36], "mat": 1},
                {"op": "box", "pos": [1.4, 1.9, -1.4], "size": [0.36, 2.6, 0.36], "mat": 1},
                {"op": "box", "pos": [-1.4, 1.9, 1.4], "size": [0.36, 2.6, 0.36], "mat": 1},
                {"op": "box", "pos": [1.4, 1.9, 1.4], "size": [0.36, 2.6, 0.36], "mat": 1},
                {"op": "box", "pos": [0.0, 3.35, 0.0], "size": [3.9, 0.36, 3.9], "mat": 0},
                {"op": "box", "pos": [0.0, 4.15, 0.0], "size": [2.6, 1.25, 2.6], "mat": 2},
                {"op": "box", "pos": [0.0, 4.98, 0.0], "size": [0.3, 0.42, 0.3], "mat": 3},
                {"op": "box", "pos": [0.0, 1.15, 0.0], "size": [0.9, 0.7, 0.9], "mat": 4},
            ],
            ["temple", "heritage", "chhatri", "z04", "z05", "emissive", "exterior"],
        ),
    ]
    for r in recipes:
        fname = r["id"] + ".json"
        with open(os.path.join(CAT_DIR, fname), "w") as f:
            json.dump(r, f, indent=2)
    print(f"Wrote {len(recipes)} bespoke handmade_p5w4 recipes and 8 textures.")


if __name__ == "__main__":
    make_textures()
    make_recipes()
