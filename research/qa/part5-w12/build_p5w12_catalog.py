#!/usr/bin/env python3
"""Build handmade_p5w12 catalog recipes and texture for Galtaji South & Agra Road (z17).
Note: Engine per-instance variant tinting applies to materials[0]. Every multi-variant
building places its primary facade masonry at materials[0] with neutral plaster texture
and color #ffffff so all 6 Jaipur palette variants render distinctly across the city."""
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
    # 1. Pilgrim Lodge 2-Storey (8.0 x 7.8 x 6.8 m)
    # mat 0 = primary facade wall (variant-tinted!), mat 1 = basalt plinth, mat 2 = upper chuna cream,
    # mat 3 = sandstone cornice/chhajja, mat 4 = carved wood door, mat 5 = warm night window,
    # mat 6 = iron railing, mat 7 = Sintex tank, mat 8 = bazaar awning cloth
    lodge_parts = [
        box([0, 0.22, 0], [8.0, 0.44, 6.4], 1),             # stone plinth
        box([0, 1.95, 0], [7.6, 3.02, 5.8], 0),             # ground floor (mat 0 tinted)
        box([0, 3.55, 0], [8.0, 0.22, 6.3], 3),             # mid cornice + chhajja overhang
        box([0, 5.05, 0], [7.4, 2.78, 5.6], 2),             # upper floor
        box([0, 6.52, 0], [7.8, 0.18, 6.0], 3),             # roof slab + chhajja
        box([0, 6.95, 2.85], [7.6, 0.70, 0.18], 0),         # front parapet (mat 0 tinted)
        box([0, 6.95, -2.85], [7.6, 0.70, 0.18], 0),        # back parapet
        box([-3.71, 6.95, 0], [0.18, 0.70, 5.52], 0),       # left parapet
        box([3.71, 6.95, 0], [0.18, 0.70, 5.52], 0),        # right parapet
        box([-2.2, 7.05, -1.5], [1.8, 1.10, 1.8], 2),       # mumty
        cyl([2.4, 7.10, -1.6], 0.55, 0.55, 1.0, 7, 10),     # Sintex tank
        box([0, 1.55, 2.94], [1.5, 2.20, 0.14], 4),         # carved door
        box([0, 2.82, 3.12], [4.6, 0.14, 0.54], 8),         # ground shop awning
        box([-2.2, 1.90, 2.94], [1.2, 1.10, 0.12], 5),      # win L1
        box([2.2, 1.90, 2.94], [1.2, 1.10, 0.12], 5),       # win R1
        box([-2.1, 5.00, 2.84], [1.1, 1.05, 0.12], 5),      # win L2
        box([0.0, 5.00, 2.84], [1.1, 1.05, 0.12], 5),       # win C2
        box([2.1, 5.00, 2.84], [1.1, 1.05, 0.12], 5),       # win R2
        box([0, 3.68, 3.12], [3.6, 0.14, 0.56], 3),         # balcony slab
        box([0, 4.18, 3.36], [3.6, 0.86, 0.08], 6),         # balcony rail
    ]
    save_recipe("handmade_p5w12.bldg.pilgrim_lodge_2f.a", {
        "id": "handmade_p5w12.bldg.pilgrim_lodge_2f.a",
        "label": "Agra Road 2-Storey Pilgrim Lodge",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "pilgrim", "class:detail"],
        "bbox": [8.2, 7.8, 6.8],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ffffff", "roughness": 0.86},
            {"tex": "heritage/stepwell_stone_a", "color": "#8a7a68", "roughness": 0.90},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ebe0cc", "roughness": 0.85},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6b68e", "roughness": 0.80},
            {"tex": "doors/wood_carved_a", "color": "#7a5238", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffab44", "emissiveIntensity": 0.85},
            {"color": "#3d3f42", "roughness": 0.55, "metalness": 0.65},
            {"color": "#26282a", "roughness": 0.45},
            {"tex": "heritage/fabric_saffron_a", "color": "#d46a34", "roughness": 0.78},
        ],
        "variants": [
            {"name": "jaipur_pink", "partColors": ["#d98d7a", None, None, None, None, None, None, None, None]},
            {"name": "sandstone_ochre", "partColors": ["#d8ae78", None, None, None, None, None, None, None, None]},
            {"name": "chuna_cream", "partColors": ["#e6dbc6", None, None, None, None, None, None, None, None]},
            {"name": "terracotta_rose", "partColors": ["#c47462", None, None, None, None, None, None, None, None]},
            {"name": "jaipur_blue_wash", "partColors": ["#b4cad8", None, None, None, None, None, None, None, None]},
            {"name": "mint_lime", "partColors": ["#c2d4c2", None, None, None, None, None, None, None, None]},
        ],
        "parts": lodge_parts,
        "anchors": {"lightEmit": [0, 3.1, 3.2]},
        "notes": "2-storey pilgrim lodge / dharamshala for Agra Road & Galtaji approach.",
    })

    # 2. Mohalla House 2-Storey (6.2 x 7.0 x 5.6 m)
    house_parts = [
        box([0, 0.18, 0], [6.0, 0.36, 5.4], 1),             # plinth
        box([0, 1.75, 0], [5.7, 2.78, 5.0], 0),             # ground floor (mat 0 tinted)
        box([0, 3.22, 0], [6.0, 0.18, 5.3], 3),             # mid cornice + chhajja
        box([0, 4.55, 0], [5.5, 2.48, 4.8], 2),             # upper floor
        box([0, 5.88, 0], [5.8, 0.16, 5.1], 3),             # roof slab
        box([0, 6.26, 2.42], [5.6, 0.60, 0.16], 0),         # front parapet (mat 0 tinted)
        box([0, 6.26, -2.42], [5.6, 0.60, 0.16], 0),        # back parapet
        box([-2.72, 6.26, 0], [0.16, 0.60, 4.68], 0),       # left parapet
        box([2.72, 6.26, 0], [0.16, 0.60, 4.68], 0),        # right parapet
        box([1.4, 6.36, -1.2], [1.4, 0.88, 1.4], 2),        # mumty
        box([0, 1.40, 2.54], [1.1, 2.05, 0.12], 4),         # wood door
        box([0, 2.56, 2.62], [1.5, 0.12, 0.34], 3),         # door chhajja
        box([-1.7, 1.75, 2.54], [0.95, 0.95, 0.10], 5),     # win L1
        box([1.7, 1.75, 2.54], [0.95, 0.95, 0.10], 5),      # win R1
        box([-1.4, 4.55, 2.44], [0.95, 0.95, 0.10], 5),     # win L2
        box([1.4, 4.55, 2.44], [0.95, 0.95, 0.10], 5),      # win R2
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_house_2f.a", {
        "id": "handmade_p5w12.bldg.mohalla_house_2f.a",
        "label": "Mohalla 2-Storey Residential House",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "residential"],
        "bbox": [6.2, 7.0, 5.6],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ffffff", "roughness": 0.88},
            {"tex": "heritage/fort_rubble_a", "color": "#8a7b6a", "roughness": 0.90},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e8decb", "roughness": 0.85},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6be9c", "roughness": 0.82},
            {"tex": "doors/teak_weathered_a", "color": "#6e4b34", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28c", "roughness": 0.35, "emissive": "#ffaa44", "emissiveIntensity": 0.72},
        ],
        "variants": [
            {"name": "jaipur_pink", "partColors": ["#d68d7b", None, None, None, None, None]},
            {"name": "chuna_white", "partColors": ["#e5dcc9", None, None, None, None, None]},
            {"name": "sandstone_ochre", "partColors": ["#d6a974", None, None, None, None, None]},
            {"name": "jaipur_blue", "partColors": ["#b5c8d6", None, None, None, None, None]},
            {"name": "terracotta_warm", "partColors": ["#c2715e", None, None, None, None, None]},
            {"name": "mint_plaster", "partColors": ["#c5d4c2", None, None, None, None, None]},
        ],
        "parts": house_parts,
        "anchors": {"lightEmit": [0, 2.8, 2.8]},
    })

    # 3. Mohalla Shop / Bazaar 1-Storey (6.2 x 4.0 x 5.2 m)
    shop_parts = [
        box([0, 0.15, 0], [6.0, 0.30, 5.0], 1),             # plinth
        box([0, 1.72, 0], [5.8, 2.84, 4.7], 0),             # shop box (mat 0 tinted)
        box([0, 3.24, 0], [6.1, 0.20, 5.0], 2),             # roof slab + chhajja
        box([0, 3.55, 2.38], [5.9, 0.45, 0.14], 0),         # parapet
        box([0, 1.45, 2.40], [3.6, 2.25, 0.10], 3),         # rolling shutter
        box([0, 2.90, 2.44], [4.4, 0.55, 0.12], 4),         # illuminated signboard
        box([0, 2.52, 2.58], [4.6, 0.12, 0.42], 5),         # striped awning
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_shop_1f.a", {
        "id": "handmade_p5w12.bldg.mohalla_shop_1f.a",
        "label": "Agra Road Shop & Bazaar 1F",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "commercial"],
        "bbox": [6.2, 4.0, 5.6],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ffffff", "roughness": 0.87},
            {"tex": "roads/concrete_kerb_a", "color": "#8c8278", "roughness": 0.90},
            {"tex": "heritage/sandstone_buff_a", "color": "#cfbeaa", "roughness": 0.82},
            {"tex": "market/shutter_slats_a", "color": "#5e6a74", "roughness": 0.48, "metalness": 0.65},
            {"color": "#f0c878", "roughness": 0.45, "emissive": "#ffb84d", "emissiveIntensity": 0.80},
            {"tex": "heritage/fabric_saffron_a", "color": "#d87030", "roughness": 0.78},
        ],
        "variants": [
            {"name": "kirana_pink", "partColors": ["#d48a78", None, None, None, None, None]},
            {"name": "workshop_grey", "partColors": ["#b8b3aa", None, None, None, None, None]},
            {"name": "lodge_ochre", "partColors": ["#d6a974", None, None, None, None, None]},
            {"name": "bazaar_cream", "partColors": ["#e6dcc8", None, None, None, None, None]},
            {"name": "blue_shop", "partColors": ["#aec4d4", None, None, None, None, None]},
        ],
        "parts": shop_parts,
        "anchors": {"lightEmit": [0, 2.9, 2.5]},
    })

    # 4. Hanuman Mandap Shrine (5.6 x 6.4 x 5.6 m)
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
        box([0, 0.18, 0], [5.4, 0.36, 5.4], 1),             # plinth 1
        box([0, 0.52, 0], [4.6, 0.32, 4.6], 1),             # plinth 2
        cyl([-1.7, 2.05, -1.7], 0.16, 0.20, 2.74, 0, 8),    # 4 pillars (mat 0 tinted)
        cyl([1.7, 2.05, -1.7], 0.16, 0.20, 2.74, 0, 8),
        cyl([-1.7, 2.05, 1.7], 0.16, 0.20, 2.74, 0, 8),
        cyl([1.7, 2.05, 1.7], 0.16, 0.20, 2.74, 0, 8),
        box([0, 3.55, 0], [4.4, 0.28, 4.4], 2),             # chhajja / roof slab
        lathe([0, 3.69, 0], mandap_dome_profile, 3, 12),    # dome
        cyl([0, 5.42, 0], 0.05, 0.16, 0.52, 4, 8),          # kalash spire
        box([0, 1.30, 0], [1.2, 1.25, 1.2], 5),             # garbhagriha altar
        cyl([0, 2.12, 0], 0.22, 0.34, 0.42, 6, 8),          # vermilion murti
    ]
    save_recipe("handmade_p5w12.bldg.hanuman_mandap.a", {
        "id": "handmade_p5w12.bldg.hanuman_mandap.a",
        "label": "Galtaji Hanuman Mandap Shrine",
        "category": "handmade_p5w12",
        "tags": ["exterior", "heritage", "temple", "class:detail"],
        "bbox": [5.6, 6.4, 5.6],
        "materials": [
            {"tex": "heritage/sandstone_buff_a", "color": "#ffffff", "roughness": 0.78},
            {"tex": "heritage/stepwell_stone_a", "color": "#a87958", "roughness": 0.85},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6a477", "roughness": 0.75},
            {"tex": "heritage/dome_plaster_fluted_a", "color": "#e8dfd2", "roughness": 0.70},
            {"color": "#d4a638", "roughness": 0.25, "metalness": 0.85},
            {"tex": "heritage/sandstone_red_a", "color": "#b87a52", "roughness": 0.80},
            {"color": "#e8541e", "roughness": 0.55, "emissive": "#ff621f", "emissiveIntensity": 0.45},
        ],
        "variants": [
            {"name": "vermilion_pink", "partColors": ["#cf7d65", None, None, None, None, None, None]},
            {"name": "sandstone_ochre", "partColors": ["#d8b07e", None, None, None, None, None, None]},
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
        "bbox": [12.2, 0.22, 12.2],
        "materials": [
            {"tex": "roads/kota_slab_a", "color": "#ffffff", "roughness": 0.78},
            {"tex": "heritage/sandstone_buff_a", "color": "#c29268", "roughness": 0.82},
        ],
        "variants": [
            {"name": "kota_green", "partColors": ["#7b8780", None]},
            {"name": "kota_sandstone", "partColors": ["#b89a7a", None]},
        ],
        "parts": [
            box([0, 0.05, 0], [12.0, 0.10, 12.0], 1),
            box([0, 0.11, 0], [11.2, 0.08, 11.2], 0),
        ],
    })

    # 5b. Slope-Hugging Kota Stone Plaza Tile 6x6 m
    save_recipe("handmade_p5w12.ground.kota_plaza_6x6.a", {
        "id": "handmade_p5w12.ground.kota_plaza_6x6.a",
        "label": "Kota Stone Slope-Hugging Plaza Tile 6m",
        "category": "handmade_p5w12",
        "tags": ["exterior", "ground", "paving"],
        "bbox": [6.1, 0.14, 6.1],
        "materials": [
            {"tex": "roads/kota_slab_a", "color": "#ffffff", "roughness": 0.78},
            {"tex": "heritage/sandstone_buff_a", "color": "#c29268", "roughness": 0.82},
        ],
        "variants": [
            {"name": "kota_sandstone", "partColors": ["#7d8882", None]},
            {"name": "kota_green", "partColors": ["#6f7f78", None]},
        ],
        "parts": [
            box([0, 0.04, 0], [6.0, 0.08, 6.0], 1),
            box([0, 0.09, 0], [5.5, 0.06, 5.5], 0),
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
        "variants": [{"name": "galta_kund", "partColors": ["#c5986e", None]}],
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
        "variants": [{"name": "sandstone_ghat", "partColors": ["#c29268", None]}],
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
            {"tex": "heritage/fort_rubble_a", "color": "#ffffff", "roughness": 0.92},
            {"tex": "heritage/sandstone_buff_a", "color": "#c49468", "roughness": 0.80},
        ],
        "variants": [
            {"name": "aravalli_rubble", "partColors": ["#948270", None]},
            {"name": "quartzite_grey", "partColors": ["#8a8b88", None]},
            {"name": "sandstone_warm", "partColors": ["#b59472", None]},
        ],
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
            {"tex": "heritage/fabric_saffron_a", "color": "#ffffff", "roughness": 0.75},
            {"tex": "doors/teak_weathered_a", "color": "#6e472b", "roughness": 0.78},
            {"tex": "soft_cloth/marigold_garland_a", "color": "#ff9e1a", "roughness": 0.65},
            {"color": "#ffe1a6", "roughness": 0.30, "emissive": "#ffaa33", "emissiveIntensity": 0.95},
        ],
        "variants": [
            {"name": "saffron_prasad", "partColors": ["#e87e24", None, None, None]},
            {"name": "crimson_bangle", "partColors": ["#c94238", None, None, None]},
            {"name": "marigold_chai", "partColors": ["#e6a524", None, None, None]},
        ],
        "parts": [
            box([0, 0.45, 0], [2.4, 0.90, 1.4], 1),
            box([-1.05, 1.35, -0.55], [0.14, 1.80, 0.14], 1),
            box([1.05, 1.35, -0.55], [0.14, 1.80, 0.14], 1),
            box([-1.05, 1.35, 0.55], [0.14, 1.80, 0.14], 1),
            box([1.05, 1.35, 0.55], [0.14, 1.80, 0.14], 1),
            box([0, 2.35, 0], [2.7, 0.16, 1.8], 0),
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
        "variants": [{"name": "jaipur_pink_torana", "partColors": ["#c97e6b", None, None]}],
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

    # 11. Dharamshala 3-Storey (10.4 x 11.2 x 7.8 m)
    dharam_parts = [
        box([0, 0.24, 0], [10.2, 0.48, 7.0], 1),            # stone plinth
        box([0, 1.95, 0], [9.8, 2.94, 6.4], 0),             # ground floor (mat 0 tinted)
        box([0, 3.52, 0], [10.2, 0.22, 6.9], 3),            # 1st cornice
        box([0, 5.05, 0], [9.6, 2.84, 6.2], 2),             # 2nd floor
        box([0, 6.58, 0], [10.0, 0.22, 6.7], 3),            # 2nd cornice
        box([0, 7.95, -0.3], [9.0, 2.52, 5.4], 2),          # 3rd floor recessed
        box([0, 9.30, -0.3], [9.4, 0.18, 5.8], 3),          # roof slab
        box([0, 9.72, 2.46], [9.2, 0.66, 0.18], 0),         # front parapet
        box([0, 9.72, -3.06], [9.2, 0.66, 0.18], 0),        # back parapet
        box([-4.51, 9.72, -0.3], [0.18, 0.66, 5.34], 0),    # left parapet
        box([4.51, 9.72, -0.3], [0.18, 0.66, 5.34], 0),     # right parapet
        box([-3.2, 9.95, 1.5], [1.4, 1.1, 1.4], 3),         # corner chhatri base
        lathe([-3.2, 10.50, 1.5], chhatri_dome, 3, 10),     # corner chhatri dome
        box([0, 1.65, 3.24], [1.8, 2.40, 0.14], 4),         # main arched gate door
        box([0, 2.95, 3.52], [6.2, 0.14, 0.72], 7),         # ground awning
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
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ffffff", "roughness": 0.85},
            {"tex": "heritage/stepwell_stone_a", "color": "#8c7a66", "roughness": 0.90},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#eee1cb", "roughness": 0.84},
            {"tex": "heritage/sandstone_buff_a", "color": "#d6b389", "roughness": 0.80},
            {"tex": "doors/wood_carved_a", "color": "#6e472b", "roughness": 0.72},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffaa40", "emissiveIntensity": 0.88},
            {"color": "#3d3f42", "roughness": 0.55, "metalness": 0.65},
            {"tex": "heritage/fabric_saffron_a", "color": "#cc5a2c", "roughness": 0.78},
        ],
        "variants": [
            {"name": "pink_sandstone", "partColors": ["#d68674", None, None, None, None, None, None, None]},
            {"name": "ochre_lime", "partColors": ["#d6a66e", None, None, None, None, None, None, None]},
            {"name": "chuna_ivory", "partColors": ["#e8dec8", None, None, None, None, None, None, None]},
            {"name": "terracotta_chuna", "partColors": ["#bf705e", None, None, None, None, None, None, None]},
            {"name": "blue_haveli", "partColors": ["#b4c9d6", None, None, None, None, None, None, None]},
        ],
        "parts": dharam_parts,
        "anchors": {"lightEmit": [0, 3.2, 3.6]},
    })

    # 12. Auto Workshop Bay (8.6 x 4.8 x 6.8 m)
    workshop_parts = [
        box([0, 0.14, 0], [8.4, 0.28, 6.0], 1),             # concrete apron plinth
        box([0, 2.05, -0.3], [8.0, 3.54, 5.0], 0),          # masonry bay box (mat 0 tinted)
        box([0, 3.92, 0.2], [8.3, 0.24, 6.2], 2),           # roof slab + front overhang
        box([0, 4.30, -2.7], [8.2, 0.52, 0.18], 0),         # back parapet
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
            {"tex": "walls_gates/brick_painted_worn_a", "color": "#ffffff", "roughness": 0.88},
            {"tex": "walls_gates/concrete_precast_a", "color": "#8e8c87", "roughness": 0.90},
            {"color": "#5d6870", "roughness": 0.65, "metalness": 0.45},
            {"color": "#384754", "roughness": 0.55, "metalness": 0.65},
            {"color": "#d84c2e", "roughness": 0.45, "emissive": "#ff7b3b", "emissiveIntensity": 0.55},
            {"color": "#ffe9b8", "roughness": 0.25, "emissive": "#ffc566", "emissiveIntensity": 0.95},
        ],
        "variants": [
            {"name": "industrial_ochre", "partColors": ["#cfb48c", None, None, None, None, None]},
            {"name": "weathered_grey", "partColors": ["#b8b5ae", None, None, None, None, None]},
            {"name": "kiln_terracotta", "partColors": ["#c68874", None, None, None, None, None]},
            {"name": "steel_blue_wash", "partColors": ["#aebec9", None, None, None, None, None]},
        ],
        "parts": workshop_parts,
        "anchors": {"lightEmit": [0, 3.5, 2.9]},
    })

    # 13. Mohalla House 1-Storey (5.2 x 4.4 x 4.6 m)
    house1_parts = [
        box([0, 0.16, 0], [5.0, 0.32, 4.4], 1),             # plinth
        box([0, 1.72, 0], [4.7, 2.80, 4.0], 0),             # walls (mat 0 tinted)
        box([0, 3.20, 0], [5.0, 0.18, 4.3], 2),             # roof slab + chhajja
        box([0, 3.58, 2.02], [4.85, 0.58, 0.16], 0),        # front parapet
        box([0, 3.58, -2.02], [4.85, 0.58, 0.16], 0),       # back parapet
        box([-2.34, 3.58, 0], [0.16, 0.58, 3.88], 0),       # left parapet
        box([2.34, 3.58, 0], [0.16, 0.58, 3.88], 0),        # right parapet
        box([-0.9, 1.42, 2.04], [1.1, 2.00, 0.12], 3),      # door
        box([1.1, 1.72, 2.04], [1.0, 1.00, 0.12], 4),       # window
        cyl([1.4, 3.72, -1.1], 0.42, 0.42, 0.85, 5, 8),     # water tank
    ]
    save_recipe("handmade_p5w12.bldg.mohalla_house_1f.a", {
        "id": "handmade_p5w12.bldg.mohalla_house_1f.a",
        "label": "East Jaipur 1-Storey Mohalla House",
        "category": "handmade_p5w12",
        "tags": ["exterior", "building", "residential", "class:detail"],
        "bbox": [5.2, 4.4, 4.6],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ffffff", "roughness": 0.87},
            {"tex": "heritage/stepwell_stone_a", "color": "#8c7a66", "roughness": 0.90},
            {"tex": "heritage/sandstone_buff_a", "color": "#d4b48c", "roughness": 0.82},
            {"tex": "doors/wood_carved_a", "color": "#734b30", "roughness": 0.74},
            {"tex": "windows/interior_curtain_warm_a", "color": "#ffd28a", "roughness": 0.35, "emissive": "#ffaa44", "emissiveIntensity": 0.75},
            {"color": "#26282a", "roughness": 0.45},
        ],
        "variants": [
            {"name": "pink_chuna", "partColors": ["#d89280", None, None, None, None, None]},
            {"name": "cream_lime", "partColors": ["#e6dbc6", None, None, None, None, None]},
            {"name": "ochre_plaster", "partColors": ["#d6a672", None, None, None, None, None]},
            {"name": "brick_lime", "partColors": ["#c27460", None, None, None, None, None]},
            {"name": "jaipur_blue", "partColors": ["#b4c9d6", None, None, None, None, None]},
            {"name": "mint_wash", "partColors": ["#c2d4c0", None, None, None, None, None]},
        ],
        "parts": house1_parts,
        "anchors": {"lightEmit": [0, 2.8, 2.2]},
    })

    # 14. Galta Gate Archway (12.2 x 9.2 x 4.2 m)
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
        "variants": [{"name": "jaipur_pink_gate", "partColors": ["#cd7c69", None, None, None]}],
        "parts": gate_parts,
        "anchors": {"lightEmit": [0, 5.1, 1.9]},
    })


if __name__ == "__main__":
    make_kund_water_texture()
    build_recipes()
    print("Built handmade_p5w12 texture and 15 catalog recipes.")
