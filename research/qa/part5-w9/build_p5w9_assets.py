#!/usr/bin/env python3
"""
Builds the 6 custom 64x64 seamless textures and 8 bespoke PART1-OBJECT-SPEC v1.0
handmade_p5w9 recipes for Part 5 W9 (z13 Sikar Road Bazaar).
"""
import json, math, os, random, struct, zlib

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
TEX_DIR = os.path.join(REPO, "public/assets/objects/tex/handmade_p5w9")
CAT_DIR = os.path.join(REPO, "public/assets/objects/catalog/handmade_p5w9")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(CAT_DIR, exist_ok=True)


def write_png(path, width, height, rgb_rows):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for row in rgb_rows:
        raw.append(0)
        for r, g, b in row:
            raw.extend((max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b)))))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def make_textures():
    W = H = 64
    rng = random.Random(509)

    # 1. kota_paver_a.png
    rows = []
    for y in range(H):
        row = []
        ty = y // 16
        for x in range(W):
            ox = (x + (8 if ty % 2 else 0)) % W
            tx = ox // 16
            joint = (y % 16 == 0) or (ox % 16 == 0)
            if joint:
                n = rng.randint(-6, 6)
                row.append((64 + n, 68 + n, 66 + n))
            else:
                tb = ((tx * 17 + ty * 31) % 13) - 6
                g = int(4 * math.sin(x * 0.4 + y * 0.25)) + rng.randint(-5, 5)
                row.append((108 + tb + g, 118 + tb + g, 116 + tb + g))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "kota_paver_a.png"), W, H, rows)

    # 2. sandstone_plaza_a.png
    rows = []
    for y in range(H):
        row = []
        ty = y // 16
        for x in range(W):
            ox = (x + (12 if ty % 2 else 0)) % W
            tx = ox // 21
            joint = (y % 16 == 0) or (ox % 21 == 0)
            if joint:
                n = rng.randint(-5, 5)
                row.append((118 + n, 88 + n, 72 + n))
            else:
                tb = ((tx * 19 + ty * 29) % 15) - 7
                g = rng.randint(-6, 6) + int(3 * math.sin(x * 0.3 + y * 0.35))
                row.append((196 + tb + g, 146 + tb + g, 118 + tb + g))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "sandstone_plaza_a.png"), W, H, rows)

    # 3. aravalli_rubble_a.png
    rows = []
    for y in range(H):
        row = []
        course = y // 10
        for x in range(W):
            ox = (x + course * 7) % W
            stone_w = 14 + (course % 3) * 3
            joint = (y % 10 == 0) or (ox % stone_w == 0)
            if joint:
                n = rng.randint(-6, 6)
                row.append((96 + n, 88 + n, 78 + n))
            else:
                st = (ox // stone_w) * 23 + course * 11
                shade = (st % 26) - 13
                g = rng.randint(-7, 7)
                row.append((154 + shade + g, 134 + shade + g, 110 + shade + g))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "aravalli_rubble_a.png"), W, H, rows)

    # 4. jaipur_compound_plaster_a.png
    rows = []
    for y in range(H):
        row = []
        bf = int(10 * (y / H))
        for x in range(W):
            streak = int(5 * math.sin(x * 0.45) * math.cos(y * 0.15))
            n = rng.randint(-6, 6)
            row.append((204 - bf + streak + n, 128 - bf + streak + n, 102 - bf + streak + n))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "jaipur_compound_plaster_a.png"), W, H, rows)

    # 5. bazaar_tin_awning_a.png
    rows = []
    for y in range(H):
        row = []
        for x in range(W):
            rib = math.sin(x * math.pi / 4.0)
            rust = 1 if ((x * 7 + y * 13) % 37 == 0) else 0
            n = rng.randint(-5, 5)
            if rust:
                row.append((136 + n, 86 + n, 62 + n))
            else:
                c = int(20 * rib) + n
                row.append((118 + c, 132 + c, 144 + c))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "bazaar_tin_awning_a.png"), W, H, rows)

    # 6. bazaar_sign_sikar_a.png
    rows = []
    for y in range(H):
        row = []
        for x in range(W):
            border = (x < 4 or x >= W - 4 or y < 4 or y >= H - 4)
            band = (18 <= y <= 46)
            glyph = band and (10 <= x <= W - 10) and ((x // 5 + y // 6) % 2 == 0) and (24 <= y <= 40)
            n = rng.randint(-4, 4)
            if border:
                row.append((224 + n, 178 + n, 76 + n))
            elif glyph:
                row.append((246 + n, 238 + n, 220 + n))
            elif band:
                row.append((168 + n, 48 + n, 38 + n))
            else:
                row.append((44 + n, 62 + n, 92 + n))
        rows.append(row)
    write_png(os.path.join(TEX_DIR, "bazaar_sign_sikar_a.png"), W, H, rows)


def box(size, pos, mat, rot=None, uv_scale=None):
    d = {"op": "box", "size": size, "pos": pos, "mat": mat}
    if rot:
        d["rot"] = rot
    if uv_scale:
        d["uv"] = {"scale": uv_scale}
    return d


def cyl(r, h, pos, mat, segs=8, rot=None):
    d = {"op": "cyl", "size": [r, r, h], "segs": segs, "pos": pos, "mat": mat}
    if rot:
        d["rot"] = rot
    return d


def save_recipe(rid, obj):
    with open(os.path.join(CAT_DIR, f"{rid}.json"), "w") as f:
        json.dump(obj, f, indent=2)


def make_recipes():
    # 1. Kota stone footpath 10m
    lod0 = [
        box([2.0, 0.14, 10.0], [0.0, 0.07, 0.0], 0, uv_scale=[1.5, 6.0]),
        box([0.20, 0.16, 10.0], [-1.0, 0.08, 0.0], 1, uv_scale=[0.5, 5.0]),
        box([0.21, 0.04, 1.5], [-1.0, 0.145, -3.5], 2),
        box([0.21, 0.04, 1.5], [-1.0, 0.145, 0.0], 2),
        box([0.21, 0.04, 1.5], [-1.0, 0.145, 3.5], 2),
    ]
    save_recipe("handmade_p5w9.ground.kota_footpath_10m", {
        "id": "handmade_p5w9.ground.kota_footpath_10m",
        "label": "Kota Stone Bazaar Footpath 10m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "ground", "footpath", "kota", "z13", "class:default"],
        "bbox": [2.2, 0.17, 10.0],
        "materials": [
            {"tex": "handmade_p5w9/kota_paver_a", "color": "#b8c2c0", "roughness": 0.78, "metalness": 0.04},
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#d6b498", "roughness": 0.85, "metalness": 0.02},
            {"color": "#26282a", "roughness": 0.85, "metalness": 0.0}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None]},
            {"name": "b", "partColors": ["#a8b0ac", None, None]}
        ],
        "parts": lod0,
        "lod1": lod0[:2],
        "lod2": [box([2.2, 0.15, 10.0], [0.0, 0.075, 0.0], 0)],
        "notes": "Honed Kota stone bazaar footpath with sandstone kerb and painted black curb stripes for z13 Sikar Road."
    })

    # 2. Sandstone Plaza 12m
    lod0 = [
        box([12.0, 0.14, 12.0], [0.0, 0.07, 0.0], 0, uv_scale=[6.0, 6.0]),
        box([12.0, 0.16, 0.45], [0.0, 0.08, -5.775], 1, uv_scale=[4.0, 0.5]),
        box([12.0, 0.16, 0.45], [0.0, 0.08, 5.775], 1, uv_scale=[4.0, 0.5]),
        box([0.45, 0.16, 11.1], [5.775, 0.08, 0.0], 1, uv_scale=[0.5, 4.0]),
        box([0.45, 0.16, 11.1], [-5.775, 0.08, 0.0], 1, uv_scale=[0.5, 4.0]),
        box([3.6, 0.03, 3.6], [0.0, 0.155, 0.0], 2, uv_scale=[2.0, 2.0]),
    ]
    save_recipe("handmade_p5w9.ground.sandstone_plaza_12m", {
        "id": "handmade_p5w9.ground.sandstone_plaza_12m",
        "label": "Jaipur Sandstone Plaza Slab 12m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "ground", "plaza", "sandstone", "z13", "class:default"],
        "bbox": [12.0, 0.18, 12.0],
        "materials": [
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#dbb094", "roughness": 0.84, "metalness": 0.02},
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#b27c60", "roughness": 0.86, "metalness": 0.02},
            {"tex": "handmade_p5w9/kota_paver_a", "color": "#9ca8a6", "roughness": 0.78, "metalness": 0.04}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None]},
            {"name": "b", "partColors": ["#e2bc9c", None, None]}
        ],
        "parts": lod0,
        "lod1": [lod0[0], lod0[5]],
        "lod2": [lod0[0]],
        "notes": "Dholpur sandstone courtyard & forecourt plaza slab with Kota inlay for Sarua Haveli, Imperial Hospital, and Kanwatia Circle."
    })

    # 3. Aravalli Rubble Retaining Wall 10m
    lod0 = [
        box([10.0, 0.7, 0.85], [0.0, 0.35, 0.0], 0, uv_scale=[5.0, 0.7]),
        box([10.0, 1.25, 0.62], [0.0, 1.325, -0.05], 0, uv_scale=[5.0, 1.2]),
        box([10.1, 0.15, 0.74], [0.0, 2.025, -0.05], 1, uv_scale=[5.0, 0.5]),
        box([0.48, 1.8, 0.82], [-4.6, 0.9, 0.0], 0),
        box([0.48, 1.8, 0.82], [0.0, 0.9, 0.0], 0),
        box([0.48, 1.8, 0.82], [4.6, 0.9, 0.0], 0),
        cyl(0.05, 0.68, [-2.5, 0.65, 0.05], 2, segs=6, rot=[1.57, 0.0, 0.0]),
        cyl(0.05, 0.68, [2.5, 0.65, 0.05], 2, segs=6, rot=[1.57, 0.0, 0.0]),
    ]
    save_recipe("handmade_p5w9.ground.retaining_wall_10m", {
        "id": "handmade_p5w9.ground.retaining_wall_10m",
        "label": "Aravalli Rubble Retaining Wall 10m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "ground", "retaining_wall", "slope", "z13", "class:default"],
        "bbox": [10.1, 2.1, 0.86],
        "materials": [
            {"tex": "handmade_p5w9/aravalli_rubble_a", "color": "#c8b69c", "roughness": 0.92, "metalness": 0.02},
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#d4ad8e", "roughness": 0.85, "metalness": 0.02},
            {"color": "#3c3a36", "roughness": 0.9, "metalness": 0.1}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None]},
            {"name": "b", "partColors": ["#b4a28a", None, None]}
        ],
        "parts": lod0,
        "lod1": lod0[:3],
        "lod2": [box([10.0, 2.05, 0.80], [0.0, 1.025, 0.0], 0)],
        "notes": "Coursed Aravalli quartzite rubble retaining wall with buttresses and weep pipes for Bhatta Basti c4_8 slopes."
    })

    # 4. Jaipur Bazaar Compound Wall 8m
    lod0 = [
        box([8.0, 0.42, 0.42], [0.0, 0.21, 0.0], 1, uv_scale=[4.0, 0.4]),
        box([7.7, 1.65, 0.30], [0.0, 1.245, 0.0], 0, uv_scale=[4.0, 1.2]),
        box([8.0, 0.14, 0.38], [0.0, 2.14, 0.0], 2),
        box([0.46, 2.22, 0.46], [-3.77, 1.11, 0.0], 0),
        box([0.46, 2.22, 0.46], [3.77, 1.11, 0.0], 0),
        box([0.52, 0.13, 0.52], [-3.77, 2.285, 0.0], 2),
        box([0.52, 0.13, 0.52], [3.77, 2.285, 0.0], 2),
        box([7.5, 0.08, 0.33], [0.0, 1.88, 0.0], 2),
    ]
    save_recipe("handmade_p5w9.wall.bazaar_compound_8m", {
        "id": "handmade_p5w9.wall.bazaar_compound_8m",
        "label": "Jaipur Bazaar Compound Wall 8m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "wall", "compound", "bazaar", "z13", "class:default"],
        "bbox": [8.1, 2.35, 0.52],
        "materials": [
            {"tex": "handmade_p5w9/jaipur_compound_plaster_a", "color": "#e09c82", "roughness": 0.86, "metalness": 0.02},
            {"tex": "handmade_p5w9/aravalli_rubble_a", "color": "#b6a490", "roughness": 0.9, "metalness": 0.02},
            {"color": "#efe4d4", "roughness": 0.8, "metalness": 0.02}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None]},
            {"name": "b", "partColors": ["#e4b28e", None, None]},
            {"name": "c", "partColors": ["#e2d7c5", None, None]}
        ],
        "parts": lod0,
        "lod1": lod0[:5],
        "lod2": [box([8.0, 2.2, 0.42], [0.0, 1.1, 0.0], 0)],
        "notes": "Continuous Jaipur geru-terracotta plaster compound wall with rubble plinth, white lime trim, and end piers."
    })

    # 5. Jaipur Compound Iron Gate 5m
    lod0 = [
        box([0.58, 2.55, 0.58], [-2.21, 1.275, 0.0], 0),
        box([0.58, 2.55, 0.58], [2.21, 1.275, 0.0], 0),
        box([0.66, 0.14, 0.66], [-2.21, 2.62, 0.0], 1),
        box([0.66, 0.14, 0.66], [2.21, 2.62, 0.0], 1),
        box([0.22, 0.22, 0.22], [-2.21, 2.80, 0.0], 3),
        box([0.22, 0.22, 0.22], [2.21, 2.80, 0.0], 3),
        box([1.85, 1.85, 0.08], [-0.95, 1.05, 0.0], 2),
        box([1.85, 1.85, 0.08], [0.95, 1.05, 0.0], 2),
        box([3.8, 0.10, 0.11], [0.0, 2.02, 0.0], 2),
        box([4.9, 0.10, 0.55], [0.0, 0.05, 0.0], 1),
    ]
    save_recipe("handmade_p5w9.wall.compound_gate_5m", {
        "id": "handmade_p5w9.wall.compound_gate_5m",
        "label": "Jaipur Compound Iron Gate 5m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "wall", "gate", "compound", "emissive", "z13", "class:default"],
        "bbox": [5.1, 2.91, 0.66],
        "materials": [
            {"tex": "handmade_p5w9/jaipur_compound_plaster_a", "color": "#e09c82", "roughness": 0.85, "metalness": 0.02},
            {"color": "#efe4d4", "roughness": 0.8, "metalness": 0.02},
            {"color": "#273038", "roughness": 0.52, "metalness": 0.72},
            {"color": "#ffdf9e", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffb84d", "emissiveIntensity": 2.4}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None, None]},
            {"name": "b", "partColors": [None, None, "#2f4a3c", None]}
        ],
        "parts": lod0,
        "lod1": [lod0[0], lod0[1], lod0[4], lod0[5], lod0[6], lod0[7]],
        "lod2": [lod0[0], lod0[1], box([3.8, 1.9, 0.12], [0.0, 1.0, 0.0], 2)],
        "notes": "Compound double iron gate between plastered piers topped with warm emissive globe lamps."
    })

    # 6. Corrugated Bazaar Arcade Canopy 8m
    lod0 = [
        cyl(0.05, 3.1, [-3.75, 1.55, 1.05], 1, segs=6),
        cyl(0.05, 3.1, [0.0, 1.55, 1.05], 1, segs=6),
        cyl(0.05, 3.1, [3.75, 1.55, 1.05], 1, segs=6),
        box([7.9, 0.12, 0.12], [0.0, 3.05, 1.05], 1),
        box([7.9, 0.12, 0.12], [0.0, 3.45, -1.05], 1),
        box([8.0, 0.08, 2.55], [0.0, 3.30, 0.0], 0, rot=[0.18, 0.0, 0.0], uv_scale=[4.0, 1.5]),
        box([7.4, 0.62, 0.10], [0.0, 3.46, 1.18], 2),
        box([1.8, 0.06, 0.08], [-2.0, 2.98, 0.45], 3),
        box([1.8, 0.06, 0.08], [2.0, 2.98, 0.45], 3),
    ]
    save_recipe("handmade_p5w9.bazaar.arcade_canopy_8m", {
        "id": "handmade_p5w9.bazaar.arcade_canopy_8m",
        "label": "Sikar Road Bazaar Arcade Canopy 8m",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "canopy", "signage", "emissive", "z13", "class:default"],
        "bbox": [8.0, 3.85, 2.6],
        "materials": [
            {"tex": "handmade_p5w9/bazaar_tin_awning_a", "color": "#a8b4be", "roughness": 0.65, "metalness": 0.45},
            {"color": "#36404a", "roughness": 0.55, "metalness": 0.68},
            {"tex": "handmade_p5w9/bazaar_sign_sikar_a", "color": "#f4eadc", "roughness": 0.5, "metalness": 0.05, "emissive": "#ffcf8a", "emissiveIntensity": 0.9},
            {"color": "#fff5dc", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffe2a6", "emissiveIntensity": 2.8}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None, None]},
            {"name": "b", "partColors": ["#7d96aa", None, None, None]}
        ],
        "parts": lod0,
        "lod1": [lod0[0], lod0[2], lod0[5], lod0[6], lod0[7]],
        "lod2": [lod0[5], lod0[6]],
        "notes": "Corrugated tin shopfront awning with painted Sikar Road signboard fascia and warm under-canopy tube lights."
    })

    # 7. Open Dhaba Stall
    lod0 = [
        box([4.3, 0.14, 2.8], [0.0, 0.07, 0.0], 3),
        box([2.6, 0.92, 0.78], [-0.55, 0.60, 0.35], 0),
        box([2.66, 0.06, 0.84], [-0.55, 1.09, 0.35], 1),
        cyl(0.38, 0.96, [1.35, 0.62, 0.25], 3, segs=6),
        cyl(0.22, 0.06, [1.35, 1.10, 0.25], 5, segs=6),
        box([0.07, 2.55, 0.07], [-2.05, 1.40, 1.25], 1),
        box([0.07, 2.55, 0.07], [2.05, 1.40, 1.25], 1),
        box([0.07, 2.75, 0.07], [-2.05, 1.50, -1.25], 1),
        box([0.07, 2.75, 0.07], [2.05, 1.50, -1.25], 1),
        box([4.4, 0.08, 2.95], [0.0, 2.76, 0.0], 2, rot=[0.10, 0.0, 0.0], uv_scale=[2.0, 1.2]),
        box([0.16, 0.16, 0.16], [-0.8, 2.48, 0.3], 4),
        box([0.16, 0.16, 0.16], [0.9, 2.48, 0.3], 4),
    ]
    save_recipe("handmade_p5w9.bazaar.dhaba_stall_open", {
        "id": "handmade_p5w9.bazaar.dhaba_stall_open",
        "label": "Sikar Road Open Dhaba Stall",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "bazaar", "dhaba", "food", "emissive", "z13", "class:default"],
        "bbox": [4.4, 2.95, 3.0],
        "materials": [
            {"color": "#6f4b32", "roughness": 0.82, "metalness": 0.04},
            {"color": "#9ea7ae", "roughness": 0.35, "metalness": 0.78},
            {"tex": "handmade_p5w9/bazaar_tin_awning_a", "color": "#9ca8b4", "roughness": 0.65, "metalness": 0.45},
            {"color": "#b45e40", "roughness": 0.88, "metalness": 0.02},
            {"color": "#fff2cc", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbe55", "emissiveIntensity": 3.2},
            {"color": "#ff6a22", "roughness": 0.4, "metalness": 0.0, "emissive": "#ff5511", "emissiveIntensity": 2.4}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None, None, None, None]},
            {"name": "b", "partColors": [None, None, "#a46a5a", None, None, None]}
        ],
        "parts": lod0,
        "lod1": [lod0[0], lod0[1], lod0[3], lod0[9], lod0[10]],
        "lod2": [lod0[0], lod0[1], lod0[9]],
        "notes": "Roadside Jaipur dhaba stall with steel-topped counter, glowing clay tandoor, corrugated canopy, and hanging warm bulbs."
    })

    # 8. Kanwatia Circle Hero Sandstone Fountain
    lod0 = [
        cyl(4.8, 0.35, [0.0, 0.175, 0.0], 0, segs=12),
        cyl(4.2, 0.85, [0.0, 0.775, 0.0], 0, segs=12),
        cyl(3.8, 0.08, [0.0, 1.12, 0.0], 2, segs=12),
        cyl(1.1, 1.45, [0.0, 1.75, 0.0], 1, segs=10),
        cyl(2.1, 0.42, [0.0, 2.55, 0.0], 0, segs=10),
        cyl(0.55, 1.35, [0.0, 3.35, 0.0], 1, segs=8),
        cyl(1.15, 0.32, [0.0, 4.05, 0.0], 0, segs=8),
        cyl(0.28, 0.75, [0.0, 4.55, 0.0], 3, segs=8),
        box([0.35, 0.25, 0.35], [0.0, 1.28, -3.5], 4),
        box([0.35, 0.25, 0.35], [0.0, 1.28, 3.5], 4),
        box([0.35, 0.25, 0.35], [3.5, 1.28, 0.0], 4),
        box([0.35, 0.25, 0.35], [-3.5, 1.28, 0.0], 4),
    ]
    save_recipe("handmade_p5w9.hero.kanwatia_fountain", {
        "id": "handmade_p5w9.hero.kanwatia_fountain",
        "label": "Kanwatia Circle Heritage Sandstone Fountain",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "hero", "landmark", "fountain", "emissive", "z13", "class:hero"],
        "bbox": [9.6, 5.1, 9.6],
        "materials": [
            {"tex": "handmade_p5w9/sandstone_plaza_a", "color": "#d89c7c", "roughness": 0.82, "metalness": 0.04},
            {"color": "#d9a284", "roughness": 0.78, "metalness": 0.04},
            {"color": "#3d8aa4", "roughness": 0.12, "metalness": 0.2},
            {"color": "#c89d4c", "roughness": 0.34, "metalness": 0.82},
            {"color": "#ffe8b0", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffba42", "emissiveIntensity": 3.0}
        ],
        "variants": [
            {"name": "a", "partColors": [None, None, None, None, None]}
        ],
        "parts": lod0,
        "lod1": [lod0[0], lod0[1], lod0[2], lod0[3], lod0[4], lod0[6], lod0[8], lod0[9]],
        "lod2": [lod0[1], lod0[3], lod0[4]],
        "notes": "Two-tier carved Jaipur sandstone roundabout fountain with brass kalash finial and four basin uplights for Kanwatia Circle (c4_10)."
    })


if __name__ == "__main__":
    make_textures()
    make_recipes()
    print("Built 6 textures + 8 PART1-SPEC v1.0 recipes in handmade_p5w9.")
