#!/usr/bin/env python3
"""Build handmade_p5w12 catalog recipes and texture for Galtaji South & Agra Road (z17)."""
import json
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w12"
TEX_DIR = ROOT / "public/assets/objects/tex/handmade_p5w12"


def write_png_rgb(path: Path, width: int, height: int, pixels: bytes):
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw_rows = bytearray()
    stride = width * 3
    for y in range(height):
        raw_rows.append(0)
        raw_rows.extend(pixels[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), 6)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def make_kund_water_texture():
    w, h = 64, 64
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            fx = x / w * 2.0 * math.pi
            fy = y / h * 2.0 * math.pi
            ripple = 0.5 + 0.25 * math.sin(fx * 3.0 + math.cos(fy * 2.0)) + 0.25 * math.cos(fy * 4.0 - math.sin(fx * 2.0))
            r = int(28 + 18 * ripple)
            g = int(86 + 34 * ripple)
            b = int(78 + 26 * ripple)
            idx = (y * w + x) * 3
            buf[idx : idx + 3] = bytes((r, g, b))
    write_png_rgb(TEX_DIR / "kund_water_sacred.png", w, h, bytes(buf))


def box(pos, size, mat, **extra):
    d = {"op": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": mat}
    d.update(extra)
    return d


def cyl(pos, r_top, r_bot, h, mat, seg=10, **extra):
    d = {"op": "cyl", "pos": [round(v, 3) for v in pos], "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)], "seg": seg, "mat": mat}
    d.update(extra)
    return d


def lathe(pos, profile, mat, seg=10):
    return {"op": "lathe", "pos": [round(v, 3) for v in pos], "profile": [[round(r, 3), round(y, 3)] for r, y in profile], "seg": seg, "mat": mat}


def save_recipe(ref: str, recipe: dict):
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    (CAT_DIR / f"{ref}.json").write_text(json.dumps(recipe, indent=2) + "\n")


def build_recipes():
    # 1. Pilgrim Lodge 2-Storey (8.0 x 7.8 x 6.6 m)
    lodge_parts = [
        box([0, 0.22, 0], [8.0, 0.44, 6.4], 0),             # 0 stone plinth
        box([0, 1.95, 0], [7.6, 3.02, 5.8], 1),             # 1 ground floor
        box([0, 3.55, 0], [7.9, 0.22, 6.2], 3),             # 2 mid cornice
        box([0, 5.05, 0], [7.4, 2.78, 5.6], 2),             # 3 upper floor
        box([0, 6.52, 0], [7.7, 0.18, 5.9], 3),             # 4 roof slab
        box([0, 6.95, 2.85], [7.6, 0.70, 0.18], 1),         # 5 front parapet
        box([0, 6.95, -2.85], [7.6, 0.70, 0.18], 1),        # 6 back parapet
        box([-3.71, 6.95, 0], [0.18, 0.70, 5.52], 1),       # 7 left parapet
        box([3.71, 6.95, 0], [0.18, 0.70, 5.52], 1),        # 8 right parapet
        box([-2.2, 7.05, -1.5], [1.8, 1.10, 1.8], 2),       # 9 mumty
        cyl([2.4, 7.10, -1.6], 0.55, 0.55, 1.0, 7, 10),     # 10 Sintex tank
        box([0, 1.55, 2.94], [1.5, 2.20, 0.14], 4),         # 11 door
        box([-2.2, 1.90, 2.94], [1.2, 1.10, 0.12], 5),      # 12 win L1
        box([2.2, 1.90, 2.94], [1.2, 1.10, 0.12], 5),       # 13 win R1
        box([-2.1, 5.00, 2.84], [1.1, 1.05, 0.12], 5),      # 14 win L2
        box([0.0, 5.00, 2.84], [1.1, 1.05, 0.12], 5),       # 15 win C2
        box([2.1, 5.00, 2.84], [1.1, 1.05, 0.12], 5),       # 16 win R2
        box([0, 3.68, 3.12], [3.6, 0.14, 0.56], 3),         # 17 balcony slab
        box([0, 4.18, 3.36], [3.6, 0.86, 0.08], 6),         # 18 balcony rail
    ]
    save_recipe("handmade_p5w12.bldg.pilgrim_lodge_2f.a", {
        "id": "handmade_p5w12.bldg.pilgrim_lodge_2f.a",
        "label": "Agra Road 2-Storey Pilgrim Lodge",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "pilgrim", "class:detail"],
        "bbox": [8.2, 7.8, 6.8],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#9c8772", "roughness": 0.90},
            {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#d4907e", "roughness": 0.86},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e5d5be", "roughness": 0.85},
            {"tex": "heritage/sandstone_buff_a", "color": "#d4b48c", "roughness": 0.80},
            {"tex": "doors/wood_carved_a", "color": "#7a5238", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffab44", "emissiveIntensity": 0.85},
            {"color": "#3d3f42", "roughness": 0.55, "metalness": 0.65},
            {"color": "#26282a", "roughness": 0.45},
        ],
        "variants": [
            {"name": "pink_weathered", "partColors": ["#9c8772", "#d4907e", "#e5d5be", "#d4b48c", "#7a5238", "#ffd28a", "#3d3f42", "#26282a"]},
            {"name": "sandstone_ochre", "partColors": ["#9c8772", "#cfa270", "#ead6b8", "#d4b48c", "#7a5238", "#ffd28a", "#3d3f42", "#26282a"]},
            {"name": "lime_cream", "partColors": ["#9c8772", "#dcd2be", "#ede6d6", "#cbb898", "#7a5238", "#ffd28a", "#3d3f42", "#26282a"]},
            {"name": "terracotta_pink", "partColors": ["#9c8772", "#bf7260", "#dfb7a2", "#d4b48c", "#7a5238", "#ffd28a", "#3d3f42", "#26282a"]},
        ],
        "parts": lodge_parts,
        "anchors": {"lightEmit": [0, 3.1, 3.2]},
        "notes": "2-storey pilgrim lodge / dharamshala for Agra Road & Galtaji approach.",
    })

    # 2. Mohalla House 2-Storey (6.2 x 7.0 x 5.6 m)
    house_parts = [
        box([0, 0.18, 0], [6.0, 0.36, 5.4], 0),
        box([0, 1.75, 0], [5.7, 2.78, 5.0], 1),
        box([0, 3.22, 0], [5.9, 0.18, 5.2], 3),
        box([0, 4.55, 0], [5.5, 2.48, 4.8], 2),
        box([0, 5.88, 0], [5.7, 0.16, 5.0], 3),
        box([0, 6.26, 2.42], [5.6, 0.60, 0.16], 1),
        box([0, 6.26, -2.42], [5.6, 0.60, 0.16], 1),
        box([-2.72, 6.26, 0], [0.16, 0.60, 4.68], 1),
        box([2.72, 6.26, 0], [0.16, 0.60, 4.68], 1),
        box([1.4, 6.36, -1.2], [1.4, 0.88, 1.4], 2),
        box([0, 1.40, 2.54], [1.1, 2.05, 0.12], 4),
        box([-1.7, 1.75, 2.54], [0.95, 0.95, 0.10], 5),
        box([1.7, 1.75, 2.54], [0.95, 0.95, 0.10], 5),
        box([-1.4, 4.55, 2.44], [0.95, 0.95, 0.10], 5),
        box([1.4, 4.55, 2.44], [0.95, 0.95, 0.10], 5),
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_house_2f.a", {
        "id": "handmade_p5w12.bldg.mohalla_house_2f.a",
        "label": "Mohalla 2-Storey Residential House",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "residential"],
        "bbox": [6.2, 7.0, 5.6],
        "materials": [
            {"tex": "heritage/fort_rubble_a", "color": "#948270", "roughness": 0.90},
            {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#cf8c7a", "roughness": 0.88},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e4d8c4", "roughness": 0.85},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6be9c", "roughness": 0.82},
            {"tex": "doors/teak_weathered_a", "color": "#6e4b34", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28c", "roughness": 0.35, "emissive": "#ffaa44", "emissiveIntensity": 0.70},
        ],
        "variants": [
            {"name": "jaipur_pink", "partColors": ["#948270", "#cf8c7a", "#e4d8c4", "#d6be9c", "#6e4b34", "#ffd28c"]},
            {"name": "chuna_white", "partColors": ["#948270", "#dfd8c8", "#ece6d8", "#cbb898", "#6e4b34", "#ffd28c"]},
            {"name": "kiln_brick", "partColors": ["#948270", "#b2634f", "#d8bca4", "#c8b090", "#6e4b34", "#ffd28c"]},
            {"name": "stone_rubble", "partColors": ["#8a7b68", "#a49480", "#d0c2ac", "#bca88e", "#6e4b34", "#ffd28c"]},
        ],
        "parts": house_parts,
        "anchors": {"lightEmit": [0, 2.8, 2.8]},
    })

    # 3. Mohalla Shop / Auto Workshop 1-Storey (6.2 x 4.0 x 5.2 m)
    shop_parts = [
        box([0, 0.15, 0], [6.0, 0.30, 5.0], 0),
        box([0, 1.72, 0], [5.8, 2.84, 4.7], 1),
        box([0, 3.24, 0], [6.0, 0.20, 4.9], 2),
        box([0, 3.55, 2.38], [5.9, 0.45, 0.14], 1),
        box([0, 1.45, 2.40], [3.6, 2.25, 0.10], 3),
        box([0, 2.90, 2.44], [4.4, 0.55, 0.12], 4),
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_shop_1f.a", {
        "id": "handmade_p5w12.bldg.mohalla_shop_1f.a",
        "label": "Agra Road Shop & Workshop 1F",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "commercial"],
        "bbox": [6.2, 4.0, 5.2],
        "materials": [
            {"tex": "roads/concrete_kerb_a", "color": "#8c8278", "roughness": 0.90},
            {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#cc8672", "roughness": 0.87},
            {"tex": "heritage/sandstone_buff_a", "color": "#cfbeaa", "roughness": 0.82},
            {"tex": "market/shutter_slats_a", "color": "#6c7680", "roughness": 0.48, "metalness": 0.65},
            {"color": "#f0c878", "roughness": 0.45, "emissive": "#ffb84d", "emissiveIntensity": 0.75},
        ],
        "variants": [
            {"name": "kirana_pink", "partColors": ["#8c8278", "#cc8672", "#cfbeaa", "#6c7680", "#f0c878"]},
            {"name": "workshop_grey", "partColors": ["#8c8278", "#9e9890", "#bcb6ae", "#5b6770", "#7ab8e8"]},
            {"name": "lodge_ochre", "partColors": ["#8c8278", "#cfa470", "#dfd0b8", "#6c7680", "#eb9558"]},
        ],
        "parts": shop_parts,
        "anchors": {"lightEmit": [0, 2.9, 2.5]},
    })

    # 4. Hanuman Mandap Shrine (5.6 x 6.4 x 5.6 m) - lathe dome keeps tris low!
    mandap_dome_profile = [
        [1.75, 0.0],
        [1.70, 0.25],
        [1.48, 0.60],
        [1.08, 0.95],
        [0.52, 1.22],
        [0.14, 1.38],
        [0.02, 1.45],
    ]
    mandap_parts = [
        box([0, 0.18, 0], [5.4, 0.36, 5.4], 0),             # plinth 1
        box([0, 0.52, 0], [4.6, 0.32, 4.6], 0),             # plinth 2
        cyl([-1.7, 2.05, -1.7], 0.16, 0.20, 2.74, 1, 8),    # 4 pillars
        cyl([1.7, 2.05, -1.7], 0.16, 0.20, 2.74, 1, 8),
        cyl([-1.7, 2.05, 1.7], 0.16, 0.20, 2.74, 1, 8),
        cyl([1.7, 2.05, 1.7], 0.16, 0.20, 2.74, 1, 8),
        box([0, 3.55, 0], [4.4, 0.28, 4.4], 2),             # chhajja / roof slab
        lathe([0, 3.69, 0], mandap_dome_profile, 3, 12),    # dome
        cyl([0, 5.42, 0], 0.05, 0.16, 0.52, 4, 8),          # kalash spire
        box([0, 1.30, 0], [1.2, 1.25, 1.2], 5),             # garbhagriha altar
        cyl([0, 2.12, 0], 0.22, 0.34, 0.42, 6, 8),          # vermilion murti/shrine idol
    ]
    save_recipe("handmade_p5w12.bldg.hanuman_mandap.a", {
        "id": "handmade_p5w12.bldg.hanuman_mandap.a",
        "label": "Galtaji Hanuman Mandap Shrine",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "temple", "class:detail"],
        "bbox": [5.6, 6.4, 5.6],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#a87958", "roughness": 0.85},
            {"tex": "heritage/sandstone_pink_a", "color": "#c98f66", "roughness": 0.78},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6a477", "roughness": 0.75},
            {"tex": "heritage/dome_plaster_fluted_a", "color": "#e8dfd2", "roughness": 0.70},
            {"color": "#d4a638", "roughness": 0.25, "metalness": 0.85},
            {"tex": "heritage/sandstone_red_a", "color": "#b87a52", "roughness": 0.80},
            {"color": "#e8541e", "roughness": 0.55, "emissive": "#ff621f", "emissiveIntensity": 0.45},
        ],
        "variants": [
            {"name": "karauli_red", "partColors": ["#a87958", "#b9674f", "#c97d63", "#e8dfd2", "#d4a638", "#b87a52", "#e8541e"]},
            {"name": "dholpur_ochre", "partColors": ["#a87958", "#cfa274", "#deb88d", "#efe6d8", "#d4a638", "#b87a52", "#e8541e"]},
        ],
        "parts": mandap_parts,
        "anchors": {"lightEmit": [0, 3.2, 0]},
        "notes": "class:detail open-pillared sandstone mandap with lathe dome and kalash.",
    })

    # 5. Kota Stone Plaza 12x12 m
    save_recipe("handmade_p5w12.ground.kota_plaza_12x12.a", {
        "id": "handmade_p5w12.ground.kota_plaza_12x12.a",
        "label": "Kota Stone & Sandstone Courtyard 12m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "ground", "paving"],
        "bbox": [12.2, 0.35, 12.2],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#c29268", "roughness": 0.82},
            {"tex": "roads/kota_slab_a", "color": "#747d7a", "roughness": 0.78},
        ],
        "variants": [{"name": "kota_sandstone", "partColors": ["#c29268", "#747d7a"]}],
        "parts": [
            box([0, 0.08, 0], [12.0, 0.16, 12.0], 0),
            box([0, 0.12, 0], [11.2, 0.16, 11.2], 1),
        ],
    })

    # 6. Sacred Kund Pool 10x10 m
    save_recipe("handmade_p5w12.ground.kund_pool_10x10.a", {
        "id": "handmade_p5w12.ground.kund_pool_10x10.a",
        "label": "Galtaji Sacred Kund Pool 10m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "water"],
        "bbox": [10.2, 0.8, 10.2],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#c5986e", "roughness": 0.82},
            {"tex": "handmade_p5w12/kund_water_sacred", "color": "#459c88", "roughness": 0.15, "metalness": 0.15},
        ],
        "variants": [{"name": "galta_kund", "partColors": ["#c5986e", "#459c88"]}],
        "parts": [
            box([0, 0.15, 0], [10.0, 0.30, 10.0], 0),
            box([0, 0.34, 0], [8.8, 0.12, 8.8], 1),
            box([0, 0.45, 4.75], [10.0, 0.42, 0.50], 0),
            box([0, 0.45, -4.75], [10.0, 0.42, 0.50], 0),
            box([-4.75, 0.45, 0], [0.50, 0.42, 9.0], 0),
            box([4.75, 0.45, 0], [0.50, 0.42, 9.0], 0),
        ],
    })

    # 7. Ghat Steps 6m
    save_recipe("handmade_p5w12.ground.ghat_steps_6m.a", {
        "id": "handmade_p5w12.ground.ghat_steps_6m.a",
        "label": "Galtaji Sandstone Ghat Steps 6m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "stairs"],
        "bbox": [6.2, 1.4, 4.2],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#c29268", "roughness": 0.84},
            {"color": "#45494e", "roughness": 0.50, "metalness": 0.70},
        ],
        "variants": [{"name": "sandstone_ghat", "partColors": ["#c29268", "#45494e"]}],
        "parts": [
            box([0, 0.14, 1.5], [6.0, 0.28, 1.0], 0),
            box([0, 0.28, 0.5], [6.0, 0.56, 1.0], 0),
            box([0, 0.42, -0.5], [6.0, 0.84, 1.0], 0),
            box([0, 0.56, -1.5], [6.0, 1.12, 1.0], 0),
            box([-2.85, 0.75, 0], [0.10, 0.85, 3.8], 1),
            box([2.85, 0.75, 0], [0.10, 0.85, 3.8], 1),
        ],
    })

    # 8. Retaining Wall 6m
    save_recipe("handmade_p5w12.ground.retaining_wall_6m.a", {
        "id": "handmade_p5w12.ground.retaining_wall_6m.a",
        "label": "Aravalli Rubble Retaining Wall 6m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "wall", "terrain"],
        "bbox": [6.2, 2.2, 1.0],
        "materials": [
            {"tex": "heritage/fort_rubble_a", "color": "#8c7b68", "roughness": 0.92},
            {"tex": "heritage/sandstone_buff_a", "color": "#c49468", "roughness": 0.80},
        ],
        "variants": [{"name": "aravalli_rubble", "partColors": ["#8c7b68", "#c49468"]}],
        "parts": [
            box([0, 0.90, 0], [6.0, 1.80, 0.85], 0),
            box([0, 1.90, 0], [6.1, 0.20, 0.92], 1),
        ],
    })

    # 9. Prasad & Chai Kiosk
    save_recipe("handmade_p5w12.prop.prasad_kiosk.a", {
        "id": "handmade_p5w12.prop.prasad_kiosk.a",
        "label": "Galtaji Prasad & Chai Kiosk",
        "category": "handmade_p5w12",
        "tags": ["exterior", "market", "temple"],
        "bbox": [2.8, 2.8, 2.0],
        "materials": [
            {"tex": "doors/teak_weathered_a", "color": "#6e472b", "roughness": 0.78},
            {"tex": "heritage/fabric_saffron_a", "color": "#e87e24", "roughness": 0.75},
            {"tex": "soft_cloth/marigold_garland_a", "color": "#ff9e1a", "roughness": 0.65},
            {"color": "#ffe1a6", "roughness": 0.30, "emissive": "#ffaa33", "emissiveIntensity": 0.95},
        ],
        "variants": [{"name": "saffron_prasad", "partColors": ["#6e472b", "#e87e24", "#ff9e1a", "#ffe1a6"]}],
        "parts": [
            box([0, 0.45, 0], [2.4, 0.90, 1.4], 0),
            cyl([-1.05, 1.35, -0.55], 0.05, 0.05, 1.80, 0, 6),
            cyl([1.05, 1.35, -0.55], 0.05, 0.05, 1.80, 0, 6),
            cyl([-1.05, 1.35, 0.55], 0.05, 0.05, 1.80, 0, 6),
            cyl([1.05, 1.35, 0.55], 0.05, 0.05, 1.80, 0, 6),
            box([0, 2.35, 0], [2.7, 0.16, 1.8], 1),
            box([0, 0.98, 0.50], [2.0, 0.18, 0.25], 2),
            cyl([0, 2.15, 0.30], 0.12, 0.12, 0.18, 3, 8),
        ],
        "anchors": {"lightEmit": [0, 2.1, 0.4]},
    })

    # 10. Ceremonial Gateway Arch / Torana 6m
    chhatri_dome = [
        [0.45, 0.0],
        [0.42, 0.12],
        [0.26, 0.28],
        [0.08, 0.36],
        [0.01, 0.40],
    ]
    save_recipe("handmade_p5w12.prop.arch_torana_6m.a", {
        "id": "handmade_p5w12.prop.arch_torana_6m.a",
        "label": "Galtaji Ceremonial Sandstone Torana 6m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "gate", "class:detail"],
        "bbox": [6.4, 5.6, 1.6],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#c97e6b", "roughness": 0.82},
            {"tex": "heritage/sandstone_buff_a", "color": "#e5d7c3", "roughness": 0.78},
            {"color": "#d4a638", "roughness": 0.30, "metalness": 0.80},
        ],
        "variants": [{"name": "jaipur_pink_torana", "partColors": ["#c97e6b", "#e5d7c3", "#d4a638"]}],
        "parts": [
            box([-2.4, 2.0, 0], [1.2, 4.0, 1.2], 0),
            box([2.4, 2.0, 0], [1.2, 4.0, 1.2], 0),
            box([0, 4.35, 0], [6.2, 0.75, 1.3], 0),
            box([0, 4.80, 0], [6.3, 0.18, 1.4], 1),
            lathe([-2.4, 4.89, 0], chhatri_dome, 1, 10),
            lathe([2.4, 4.89, 0], chhatri_dome, 1, 10),
            cyl([-2.4, 5.38, 0], 0.03, 0.09, 0.22, 2, 6),
            cyl([2.4, 5.38, 0], 0.03, 0.09, 0.22, 2, 6),
        ],
    })



    # 11. Dharamshala 3-Storey (10.4 x 10.6 x 7.2 m)
    dharam_parts = [
        box([0, 0.24, 0], [10.2, 0.48, 7.0], 0),            # stone plinth
        box([0, 1.95, 0], [9.8, 2.94, 6.4], 1),             # ground floor
        box([0, 3.52, 0], [10.1, 0.22, 6.8], 3),            # 1st cornice
        box([0, 5.05, 0], [9.6, 2.84, 6.2], 2),             # 2nd floor
        box([0, 6.58, 0], [9.9, 0.22, 6.6], 3),             # 2nd cornice
        box([0, 7.95, -0.3], [9.0, 2.52, 5.4], 2),          # 3rd floor recessed
        box([0, 9.30, -0.3], [9.3, 0.18, 5.7], 3),          # roof slab
        box([0, 9.72, 2.46], [9.2, 0.66, 0.18], 1),         # front parapet
        box([0, 9.72, -3.06], [9.2, 0.66, 0.18], 1),        # back parapet
        box([-4.51, 9.72, -0.3], [0.18, 0.66, 5.34], 1),    # left parapet
        box([4.51, 9.72, -0.3], [0.18, 0.66, 5.34], 1),     # right parapet
        box([-3.2, 9.95, 1.5], [1.4, 1.1, 1.4], 3),         # corner chhatri base
        lathe([-3.2, 10.50, 1.5], chhatri_dome, 3, 10),     # corner chhatri dome
        box([0, 1.65, 3.24], [1.8, 2.40, 0.14], 4),         # main arched gate door
        box([-3.0, 1.95, 3.24], [1.4, 1.25, 0.12], 5),      # win G-L
        box([3.0, 1.95, 3.24], [1.4, 1.25, 0.12], 5),       # win G-R
        box([0, 3.68, 3.45], [5.4, 0.14, 0.65], 3),         # 2F balcony slab
        box([0, 4.18, 3.74], [5.4, 0.86, 0.08], 6),         # 2F railing
        box([-2.8, 5.05, 3.14], [1.3, 1.15, 0.12], 5),      # win 2-L
        box([0.0, 5.05, 3.14], [1.3, 1.15, 0.12], 5),       # win 2-C
        box([2.8, 5.05, 3.14], [1.3, 1.15, 0.12], 5),       # win 2-R
        box([-2.2, 7.95, 2.44], [1.2, 1.05, 0.12], 5),      # win 3-L
        box([2.2, 7.95, 2.44], [1.2, 1.05, 0.12], 5),       # win 3-R
    ]
    save_recipe("handmade_p5w12.bldg.dharamshala_3f.a", {
        "id": "handmade_p5w12.bldg.dharamshala_3f.a",
        "label": "Agra Road 3-Storey Pilgrim Dharamshala",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "pilgrim", "class:detail"],
        "bbox": [10.4, 11.2, 7.8],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#9c8772", "roughness": 0.90},
            {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#d18472", "roughness": 0.85},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#eadbc5", "roughness": 0.84},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6b389", "roughness": 0.80},
            {"tex": "doors/wood_carved_a", "color": "#6e472b", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffaa40", "emissiveIntensity": 0.88},
            {"color": "#3d3f42", "roughness": 0.55, "metalness": 0.65},
        ],
        "variants": [
            {"name": "pink_sandstone", "partColors": ["#9c8772", "#d18472", "#eadbc5", "#d6b389", "#6e472b", "#ffd28a", "#3d3f42"]},
            {"name": "ochre_lime", "partColors": ["#9c8772", "#cf9d66", "#efe1c9", "#d6b389", "#6e472b", "#ffd28a", "#3d3f42"]},
            {"name": "terracotta_chuna", "partColors": ["#9c8772", "#bc6d5b", "#e3c5b4", "#d6b389", "#6e472b", "#ffd28a", "#3d3f42"]},
        ],
        "parts": dharam_parts,
        "anchors": {"lightEmit": [0, 3.2, 3.6]},
    })

    # 12. Auto Workshop Bay (8.4 x 4.6 x 6.0 m)
    workshop_parts = [
        box([0, 0.14, 0], [8.4, 0.28, 6.0], 0),             # concrete apron plinth
        box([0, 2.05, -0.3], [8.0, 3.54, 5.0], 1),          # brick/concrete bay box
        box([0, 3.92, 0.2], [8.3, 0.24, 6.2], 2),           # roof slab + front overhang
        box([0, 4.30, -2.7], [8.2, 0.52, 0.18], 1),         # back parapet
        box([-2.2, 1.55, 2.24], [2.6, 2.60, 0.14], 3),      # left steel shutter
        box([2.2, 1.55, 2.24], [2.6, 2.60, 0.14], 3),       # right steel shutter
        box([0, 3.35, 2.32], [7.2, 0.55, 0.14], 4),         # illuminated workshop signboard
        cyl([0, 3.65, 2.85], 0.18, 0.18, 0.16, 5, 8),       # work lamp
    ]
    save_recipe("handmade_p5w12.bldg.auto_workshop_bay.a", {
        "id": "handmade_p5w12.bldg.auto_workshop_bay.a",
        "label": "Automobile Nagar Service & Repair Bay",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "workshop", "class:detail"],
        "bbox": [8.6, 4.8, 6.8],
        "materials": [
            {"tex": "walls_gates/concrete_precast_a", "color": "#8e8c87", "roughness": 0.90},
            {"tex": "walls_gates/brick_painted_worn_a", "color": "#c9b38f", "roughness": 0.88},
            {"color": "#5d6870", "roughness": 0.65, "metalness": 0.45},
            {"color": "#384754", "roughness": 0.55, "metalness": 0.65},
            {"color": "#d84c2e", "roughness": 0.45, "emissive": "#ff7b3b", "emissiveIntensity": 0.45},
            {"color": "#ffe9b8", "roughness": 0.25, "emissive": "#ffc566", "emissiveIntensity": 0.95},
        ],
        "variants": [
            {"name": "industrial_ochre", "partColors": ["#8e8c87", "#c9b38f", "#5d6870", "#384754", "#d84c2e", "#ffe9b8"]},
            {"name": "weathered_grey", "partColors": ["#8e8c87", "#b8b5ae", "#5d6870", "#3f4a56", "#2c6ea3", "#ffe9b8"]},
        ],
        "parts": workshop_parts,
        "anchors": {"lightEmit": [0, 3.5, 2.9]},
    })

    # 13. Mohalla House 1-Storey (5.0 x 4.2 x 4.4 m)
    house1_parts = [
        box([0, 0.16, 0], [5.0, 0.32, 4.4], 0),
        box([0, 1.72, 0], [4.7, 2.80, 4.0], 1),
        box([0, 3.20, 0], [4.95, 0.18, 4.25], 2),
        box([0, 3.58, 2.02], [4.85, 0.58, 0.16], 1),
        box([0, 3.58, -2.02], [4.85, 0.58, 0.16], 1),
        box([-2.34, 3.58, 0], [0.16, 0.58, 3.88], 1),
        box([2.34, 3.58, 0], [0.16, 0.58, 3.88], 1),
        box([-0.9, 1.42, 2.04], [1.1, 2.00, 0.12], 3),
        box([1.1, 1.72, 2.04], [1.0, 1.00, 0.12], 4),
        cyl([1.4, 3.72, -1.1], 0.42, 0.42, 0.85, 5, 8),
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_house_1f.a", {
        "id": "handmade_p5w12.bldg.mohalla_house_1f.a",
        "label": "East Jaipur 1-Storey Mohalla House",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "residential", "class:detail"],
        "bbox": [5.2, 4.4, 4.6],
        "materials": [
            {"tex": "heritage/stepwell_stone_a", "color": "#96826d", "roughness": 0.90},
            {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#d69280", "roughness": 0.87},
            {"tex": "heritage/sandstone_buff_a", "color": "#d4b48c", "roughness": 0.82},
            {"tex": "doors/wood_carved_a", "color": "#734b30", "roughness": 0.74},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffaa44", "emissiveIntensity": 0.75},
            {"color": "#26282a", "roughness": 0.45},
        ],
        "variants": [
            {"name": "pink_chuna", "partColors": ["#96826d", "#d69280", "#d4b48c", "#734b30", "#ffd28a", "#26282a"]},
            {"name": "cream_lime", "partColors": ["#96826d", "#e4d8c2", "#c8b290", "#734b30", "#ffd28a", "#26282a"]},
            {"name": "ochre_plaster", "partColors": ["#96826d", "#cfa06e", "#d4b48c", "#734b30", "#ffd28a", "#26282a"]},
            {"name": "brick_lime", "partColors": ["#96826d", "#be6e59", "#d4b48c", "#734b30", "#ffd28a", "#26282a"]},
        ],
        "parts": house1_parts,
        "anchors": {"lightEmit": [0, 2.8, 2.2]},
    })

    # 14. Galta Gate Archway (12.0 x 9.2 x 4.2 m)
    gate_parts = [
        box([-4.3, 3.0, 0], [3.2, 6.0, 3.8], 0),             # left bastion
        box([4.3, 3.0, 0], [3.2, 6.0, 3.8], 0),              # right bastion
        box([0, 6.2, 0], [11.8, 1.5, 3.4], 0),               # upper bridge gallery
        box([0, 7.05, 0], [12.0, 0.22, 3.6], 1),             # cornice
        box([0, 7.48, 1.65], [11.8, 0.65, 0.22], 0),         # front kangura parapet
        box([0, 7.48, -1.65], [11.8, 0.65, 0.22], 0),        # back parapet
        box([-4.3, 7.65, 0], [1.6, 1.1, 1.6], 1),            # left chhatri base
        box([4.3, 7.65, 0], [1.6, 1.1, 1.6], 1),             # right chhatri base
        lathe([-4.3, 8.20, 0], chhatri_dome, 1, 10),         # left chhatri dome
        lathe([4.3, 8.20, 0], chhatri_dome, 1, 10),          # right chhatri dome
        cyl([-4.3, 8.68, 0], 0.03, 0.09, 0.24, 2, 6),        # left kalash
        cyl([4.3, 8.68, 0], 0.03, 0.09, 0.24, 2, 6),         # right kalash
        cyl([0, 5.25, 1.78], 0.14, 0.14, 0.20, 3, 8),        # gate lantern
    ]
    save_recipe("handmade_p5w12.bldg.galta_gate_arch.a", {
        "id": "handmade_p5w12.bldg.galta_gate_arch.a",
        "label": "Monumental Pink Sandstone Galta Gate Arch",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "gate", "class:detail"],
        "bbox": [12.2, 9.2, 4.2],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#cd7c69", "roughness": 0.82},
            {"tex": "heritage/sandstone_buff_a", "color": "#e5d5bf", "roughness": 0.78},
            {"color": "#d4a638", "roughness": 0.30, "metalness": 0.80},
            {"color": "#ffe1a6", "roughness": 0.25, "emissive": "#ffaa33", "emissiveIntensity": 0.95},
        ],
        "variants": [{"name": "pink_sandstone", "partColors": ["#cd7c69", "#e5d5bf", "#d4a638", "#ffe1a6"]}],
        "parts": gate_parts,
        "anchors": {"lightEmit": [0, 5.1, 1.9]},
    })


if __name__ == "__main__":
    make_kund_water_texture()
    build_recipes()
    print("Built handmade_p5w12 texture and 14 catalog recipes.")
