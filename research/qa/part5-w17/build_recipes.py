#!/usr/bin/env python3
"""Generate 12 bespoke handmade_p5w17 architectural, ground, wall, landmark, and lighting recipes
for z22 (MI Road & Ram Niwas East), plus upgrade handmade_z22 heritage lamp with emissives."""
import json
from pathlib import Path

REPO = Path("/tmp/p5w17_repo")
OUT = REPO / "public/assets/objects/catalog/handmade_p5w17"
OUT.mkdir(parents=True, exist_ok=True)


def write_recipe(rec):
    path = OUT / f"{rec['id']}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"  wrote {rec['id']}")


def box(w, h, d, x, y, z, mat):
    return {"op": "box", "size": [round(w, 3), round(h, 3), round(d, 3)], "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def cyl(rt, rb, h, x, y, z, mat, seg=10):
    return {"op": "cyl", "size": [round(rt, 3), round(rb, 3), round(h, 3)], "seg": seg, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def sphere(r, x, y, z, mat, seg=10):
    return {"op": "sphere", "size": [round(r, 3)], "seg": seg, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


# 1. Kota stone & pink sandstone plaza tile (16x0.16x16)
write_recipe({
    "id": "handmade_p5w17.ground.kota_plaza_tile.a",
    "label": "Jaipur Kota Stone & Pink Sandstone Plaza Slab",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "plaza", "kota_stone", "exterior", "class:hero"],
    "bbox": [16.0, 0.16, 16.0],
    "materials": [
        {"tex": "heritage/tile_court_a", "color": "#b7b2a4", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#c97a7e", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#8e887a", "roughness": 0.9, "metalness": 0.0},
    ],
    "variants": [
        {"name": "chaupar_kota", "partColors": ["#b9b3a4", "#c97a7e", "#8e887a"]},
        {"name": "mandir_buff", "partColors": ["#d2c2a3", "#c46d5e", "#9e8e74"]},
        {"name": "masjid_slate", "partColors": ["#a5a8a3", "#c97a7e", "#7d827e"]},
    ],
    "parts": [
        box(16.0, 0.14, 16.0, 0, 0.07, 0, 0),
        box(16.0, 0.02, 0.6, 0, 0.15, 7.7, 1),
        box(16.0, 0.02, 0.6, 0, 0.15, -7.7, 1),
        box(0.6, 0.02, 14.8, 7.7, 0.15, 0, 1),
        box(0.6, 0.02, 14.8, -7.7, 0.15, 0, 1),
        box(4.2, 0.02, 4.2, 0, 0.15, 0, 2),
    ],
    "lod1": [box(16.0, 0.14, 16.0, 0, 0.07, 0, 0), box(4.2, 0.02, 4.2, 0, 0.15, 0, 1)],
    "lod2": [box(16.0, 0.14, 16.0, 0, 0.07, 0, 0)],
    "notes": "Kota stone courtyard & chaupar plaza slab with pink sandstone perimeter border.",
})

# 2. Ram Niwas East manicured lawn pad with pink sandstone garden walk border (18x0.16x18)
write_recipe({
    "id": "handmade_p5w17.ground.ram_niwas_lawn_pad.a",
    "label": "Ram Niwas East Garden Lawn & Sandstone Border Pad",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "garden", "ram_niwas", "exterior", "class:hero"],
    "bbox": [18.0, 0.16, 18.0],
    "materials": [
        {"tex": "vegetation/hedge_dense_a", "color": "#4f7a3e", "roughness": 0.94, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#cc7c78", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/sandstone_buff_a", "color": "#cbb694", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "monsoon_lawn", "partColors": ["#4f7a3e", "#cc7c78", "#cbb694"]},
        {"name": "winter_lawn", "partColors": ["#5e8446", "#c5736e", "#d2be9c"]},
    ],
    "parts": [
        box(18.0, 0.12, 18.0, 0, 0.06, 0, 2),
        box(15.6, 0.04, 15.6, 0, 0.14, 0, 0),
        box(18.0, 0.04, 0.5, 0, 0.14, 8.75, 1),
        box(18.0, 0.04, 0.5, 0, 0.14, -8.75, 1),
        box(0.5, 0.04, 17.0, 8.75, 0.14, 0, 1),
        box(0.5, 0.04, 17.0, -8.75, 0.14, 0, 1),
    ],
    "lod1": [box(18.0, 0.12, 18.0, 0, 0.06, 0, 2), box(15.6, 0.04, 15.6, 0, 0.14, 0, 0)],
    "lod2": [box(18.0, 0.14, 18.0, 0, 0.07, 0, 0)],
    "notes": "Ram Niwas East lawn parterre with pink sandstone edging and buff stone walk.",
})

# 3. Interlocking footpath paver with pink Jaipur kerbstone (10x0.22x3.0)
write_recipe({
    "id": "handmade_p5w17.ground.footpath_paver.a",
    "label": "MI Road Interlocking Footpath with Pink Jaipur Kerb",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "footpath", "kerb", "mi_road", "exterior", "class:detail"],
    "bbox": [10.0, 0.22, 3.0],
    "materials": [
        {"tex": "heritage/tile_court_a", "color": "#b4afa4", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#ce787b", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#7f7b72", "roughness": 0.92, "metalness": 0.0},
    ],
    "variants": [
        {"name": "mi_road_pink_kerb", "partColors": ["#b4afa4", "#ce787b", "#7f7b72"]},
        {"name": "bazaar_kota_kerb", "partColors": ["#a8a59b", "#c56b6e", "#747068"]},
    ],
    "parts": [
        box(10.0, 0.18, 2.75, 0, 0.09, -0.12, 0),
        box(10.0, 0.22, 0.26, 0, 0.11, 1.37, 1),
        box(10.0, 0.14, 0.18, 0, 0.07, -1.41, 2),
    ],
    "lod1": [box(10.0, 0.18, 2.8, 0, 0.09, 0, 0), box(10.0, 0.22, 0.26, 0, 0.11, 1.37, 1)],
    "lod2": [box(10.0, 0.18, 3.0, 0, 0.09, 0, 0)],
    "notes": "Footpath & kerb shoulder along MI Road and bazaar streets.",
})

# 4. Solid enclosed Jaipur pink-terracotta haveli (7.5x8.2x6.5) with warm emissive windows
haveli_parts = [
    box(7.5, 0.45, 6.5, 0, 0.225, 0, 2),        # stone plinth
    box(7.3, 3.4, 6.2, 0, 2.15, 0, 0),          # ground floor enclosed volume
    box(7.3, 3.3, 6.2, 0, 5.50, 0, 0),          # upper floor enclosed volume
    box(7.5, 0.28, 6.5, 0, 3.88, 0, 1),         # chajja cornice band
    box(7.5, 0.30, 6.5, 0, 7.20, 0, 1),         # roof cornice
    box(7.3, 0.85, 0.35, 0, 7.75, 2.95, 0),     # front parapet
    box(7.3, 0.85, 0.35, 0, 7.75, -2.95, 0),    # back parapet
    box(0.35, 0.85, 5.55, 3.48, 7.75, 0, 0),    # east parapet
    box(0.35, 0.85, 5.55, -3.48, 7.75, 0, 0),   # west parapet
    # front arched veranda piers
    box(0.55, 3.1, 0.55, -2.8, 2.0, 3.18, 1),
    box(0.55, 3.1, 0.55, 0.0, 2.0, 3.18, 1),
    box(0.55, 3.1, 0.55, 2.8, 2.0, 3.18, 1),
    # recessed timber doors & glowing windows
    box(1.5, 2.3, 0.16, -1.4, 1.6, 3.12, 3),
    box(1.5, 2.3, 0.16, 1.4, 1.6, 3.12, 3),
    box(1.3, 1.5, 0.16, -2.1, 5.5, 3.12, 4),    # glowing window L
    box(1.3, 1.5, 0.16, 0.0, 5.5, 3.12, 4),     # glowing window C (jharokha)
    box(1.3, 1.5, 0.16, 2.1, 5.5, 3.12, 4),     # glowing window R
    box(1.8, 0.22, 0.55, 0.0, 4.65, 3.30, 1),   # jharokha sill
    box(1.8, 0.25, 0.60, 0.0, 6.38, 3.32, 1),   # jharokha chajja
    # rear glowing windows for 360 degree night readability
    box(1.2, 1.4, 0.14, -1.8, 5.5, -3.12, 4),
    box(1.2, 1.4, 0.14, 1.8, 5.5, -3.12, 4),
]
write_recipe({
    "id": "handmade_p5w17.building.jaipur_haveli_solid.a",
    "label": "Enclosed Two-Storey Jaipur Pink Haveli",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "haveli", "jaipur", "exterior", "class:hero"],
    "bbox": [7.5, 8.2, 7.3],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#efe6d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#8c8478", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#5c3b28", "roughness": 0.82, "metalness": 0.0},
        {"color": "#ffcf86", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba5a", "emissiveIntensity": 2.2},
    ],
    "variants": [
        {"name": "terracotta_pink", "partColors": ["#cf767a", "#efe6d8", "#8c8478", "#5c3b28", None]},
        {"name": "old_jaipur_rose", "partColors": ["#c66a6e", "#f2eadc", "#847c70", "#543522", None]},
        {"name": "warm_ochre_haveli", "partColors": ["#d6a972", "#f0e6d2", "#8a8276", "#5e3d28", None]},
        {"name": "lime_cream_haveli", "partColors": ["#dcd2be", "#c97478", "#868076", "#5a3a26", None]},
    ],
    "parts": haveli_parts,
    "lod1": [box(7.5, 0.45, 6.5, 0, 0.225, 0, 2), box(7.3, 6.75, 6.2, 0, 3.82, 0, 0), box(7.5, 0.3, 6.5, 0, 7.2, 0, 1)],
    "lod2": [box(7.3, 7.4, 6.2, 0, 3.7, 0, 0)],
    "notes": "Fully enclosed 2-storey Jaipur haveli with stone plinth, chajja bands, jharokha, and warm emissive windows.",
})

# 5. Solid enclosed MI Road Commercial Arcade Block (9.0x8.8x7.0)
arcade_parts = [
    box(9.0, 0.42, 7.0, 0, 0.21, 0, 2),         # plinth
    box(8.8, 3.6, 5.4, 0, 2.22, -0.7, 0),       # ground floor recessed shop core
    box(8.8, 3.8, 6.8, 0, 5.92, 0.0, 0),        # upper floor overhanging arcade
    # 4 arcade verandah columns along front
    box(0.55, 3.6, 0.55, -3.9, 2.22, 3.1, 1),
    box(0.55, 3.6, 0.55, -1.3, 2.22, 3.1, 1),
    box(0.55, 3.6, 0.55, 1.3, 2.22, 3.1, 1),
    box(0.55, 3.6, 0.55, 3.9, 2.22, 3.1, 1),
    # arcade lintel & glowing backlit shop fascia
    box(9.0, 0.38, 7.0, 0, 4.05, 0, 1),
    box(7.6, 0.72, 0.18, 0, 4.48, 3.45, 4),     # glowing MI Road fascia board
    # recessed glowing ground shopfronts
    box(2.2, 2.5, 0.16, -2.6, 1.75, 2.02, 4),
    box(2.2, 2.5, 0.16, 0.0, 1.75, 2.02, 4),
    box(2.2, 2.5, 0.16, 2.6, 1.75, 2.02, 4),
    # upper floor windows + trim
    box(1.5, 1.6, 0.16, -2.8, 6.1, 3.42, 3),
    box(1.5, 1.6, 0.16, 0.0, 6.1, 3.42, 4),
    box(1.5, 1.6, 0.16, 2.8, 6.1, 3.42, 3),
    # roof parapet
    box(9.0, 0.32, 7.0, 0, 7.95, 0, 1),
    box(8.8, 0.70, 0.35, 0, 8.45, 3.22, 0),
    box(8.8, 0.70, 0.35, 0, 8.45, -3.22, 0),
]
write_recipe({
    "id": "handmade_p5w17.building.mi_road_arcade_block.a",
    "label": "MI Road Heritage Colonnade Commercial Arcade",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "mi_road", "arcade", "commercial", "exterior", "class:hero"],
    "bbox": [9.0, 8.8, 7.2],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#d47d82", "roughness": 0.87, "metalness": 0.0},
        {"tex": "heritage/lime_plaster_aged_a", "color": "#efe6d6", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878177", "roughness": 0.92, "metalness": 0.0},
        {"color": "#3d5364", "roughness": 0.18, "metalness": 0.15},
        {"color": "#ffe0a3", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbe5c", "emissiveIntensity": 2.6},
    ],
    "variants": [
        {"name": "mi_road_pink", "partColors": ["#d47d82", "#efe6d6", "#878177", None, None]},
        {"name": "mi_road_cream", "partColors": ["#dfd4bf", "#d0767b", "#857e74", None, None]},
        {"name": "mi_road_terracotta", "partColors": ["#c66c65", "#f0e8d8", "#7d776e", None, None]},
    ],
    "parts": arcade_parts,
    "lod1": [box(9.0, 0.42, 7.0, 0, 0.21, 0, 2), box(8.8, 7.4, 6.8, 0, 4.12, 0, 0), box(9.0, 0.32, 7.0, 0, 7.95, 0, 1)],
    "lod2": [box(8.8, 8.0, 6.8, 0, 4.0, 0, 0)],
    "notes": "Enclosed MI Road commercial colonnade block with covered pedestrian verandah and illuminated signage fascia.",
})

# 6. Solid enclosed Mohalla Residence (6.0x6.2x5.5)
mohalla_parts = [
    box(6.0, 0.40, 5.5, 0, 0.20, 0, 2),
    box(5.8, 5.10, 5.3, 0, 2.95, 0, 0),
    box(6.0, 0.24, 5.5, 0, 3.10, 0, 1),
    box(6.0, 0.26, 5.5, 0, 5.55, 0, 1),
    box(5.8, 0.55, 0.30, 0, 5.92, 2.50, 0),
    box(5.8, 0.55, 0.30, 0, 5.92, -2.50, 0),
    box(0.30, 0.55, 4.70, 2.75, 5.92, 0, 0),
    box(0.30, 0.55, 4.70, -2.75, 5.92, 0, 0),
    box(1.3, 2.2, 0.16, 0.0, 1.50, 2.66, 3),
    box(1.1, 1.3, 0.16, -1.6, 4.3, 2.66, 4),
    box(1.1, 1.3, 0.16, 1.6, 4.3, 2.66, 4),
    box(1.1, 1.3, 0.16, 0.0, 4.3, -2.66, 4),
]
write_recipe({
    "id": "handmade_p5w17.building.mohalla_house_solid.a",
    "label": "Enclosed Old-City Jaipur Mohalla Residence",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "residential", "mohalla", "exterior", "class:hero"],
    "bbox": [6.0, 6.2, 5.5],
    "materials": [
        {"tex": "heritage/lime_plaster_aged_a", "color": "#d6b88e", "roughness": 0.90, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#ce787d", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#888076", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#5d3c27", "roughness": 0.82, "metalness": 0.0},
        {"color": "#ffd48f", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffb454", "emissiveIntensity": 2.0},
    ],
    "variants": [
        {"name": "sandstone_ochre", "partColors": ["#d6b88e", "#ce787d", "#888076", "#5d3c27", None]},
        {"name": "jaipur_pink_plaster", "partColors": ["#d37b80", "#efe5d5", "#888076", "#5a3925", None]},
        {"name": "weathered_cream", "partColors": ["#d9d0be", "#c77474", "#867f75", "#563826", None]},
        {"name": "muted_terracotta", "partColors": ["#c8826b", "#efe4d2", "#847c72", "#593824", None]},
    ],
    "parts": mohalla_parts,
    "lod1": [box(6.0, 0.40, 5.5, 0, 0.20, 0, 2), box(5.8, 5.10, 5.3, 0, 2.95, 0, 0)],
    "lod2": [box(5.8, 5.6, 5.3, 0, 2.8, 0, 0)],
    "notes": "Enclosed 2-storey mohalla house for inner lanes of z22.",
})

# 7. Solid enclosed Bazaar Shop Row (8.0x5.4x5.6)
shop_parts = [
    box(8.0, 0.36, 5.6, 0, 0.18, 0, 2),
    box(7.8, 4.20, 5.3, 0, 2.46, 0, 0),
    box(8.0, 0.26, 5.6, 0, 4.65, 0, 1),
    box(7.8, 0.60, 0.32, 0, 5.08, 2.50, 0),
    box(7.8, 0.60, 0.32, 0, 5.08, -2.50, 0),
    # awning canopy
    box(7.8, 0.12, 1.15, 0, 3.15, 3.10, 3),
    # twin glowing bazaar shopfronts
    box(2.8, 2.35, 0.16, -1.9, 1.55, 2.66, 4),
    box(2.8, 2.35, 0.16, 1.9, 1.55, 2.66, 4),
    # dividing masonry piers
    box(0.55, 2.9, 0.45, -3.6, 1.80, 2.72, 1),
    box(0.55, 2.9, 0.45, 0.0, 1.80, 2.72, 1),
    box(0.55, 2.9, 0.45, 3.6, 1.80, 2.72, 1),
]
write_recipe({
    "id": "handmade_p5w17.building.bazaar_shop_row.a",
    "label": "Ramganj & Ghat Gate Bazaar Shopfront Row",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "bazaar", "shop", "exterior", "class:hero"],
    "bbox": [8.0, 5.4, 7.4],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#d1757a", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#f0e7d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878077", "roughness": 0.92, "metalness": 0.0},
        {"color": "#3c5e74", "roughness": 0.75, "metalness": 0.15},
        {"color": "#ffdfa0", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 2.4},
    ],
    "variants": [
        {"name": "pink_blue_awning", "partColors": ["#d1757a", "#f0e7d8", "#878077", "#3c5e74", None]},
        {"name": "pink_saffron_awning", "partColors": ["#cc6e74", "#f2eadc", "#847d74", "#c9742b", None]},
        {"name": "cream_green_awning", "partColors": ["#dad0bd", "#cf757a", "#857e75", "#3b6b4c", None]},
    ],
    "parts": shop_parts,
    "lod1": [box(8.0, 0.36, 5.6, 0, 0.18, 0, 2), box(7.8, 4.4, 5.3, 0, 2.56, 0, 0)],
    "lod2": [box(7.8, 4.8, 5.3, 0, 2.4, 0, 0)],
    "notes": "Enclosed bazaar shop row with awning canopy and warm night interior glow.",
})

# 8. Continuous Jaipur Compound Wall Run (8.0x2.3x0.45)
write_recipe({
    "id": "handmade_p5w17.wall.jaipur_compound_run.a",
    "label": "Jaipur Pink Sandstone Compound Wall 8m Run",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "wall", "compound", "jaipur", "exterior", "class:detail"],
    "bbox": [8.0, 2.3, 0.45],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767b", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#efe6d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878076", "roughness": 0.92, "metalness": 0.0},
    ],
    "variants": [
        {"name": "pink_terracotta", "partColors": ["#cf767b", "#efe6d8", "#878076"]},
        {"name": "aged_ochre", "partColors": ["#d3b386", "#f0e7d6", "#867f75"]},
        {"name": "ram_niwas_red", "partColors": ["#b85e58", "#efe4d2", "#7f786f"]},
    ],
    "parts": [
        box(8.0, 0.42, 0.45, 0, 0.21, 0, 2),
        box(8.0, 1.62, 0.34, 0, 1.23, 0, 0),
        box(8.0, 0.16, 0.42, 0, 2.12, 0, 1),
        box(0.45, 2.26, 0.45, -3.78, 1.13, 0, 1),
        box(0.45, 2.26, 0.45, 0.0, 1.13, 0, 1),
        box(0.45, 2.26, 0.45, 3.78, 1.13, 0, 1),
    ],
    "lod1": [box(8.0, 2.15, 0.38, 0, 1.075, 0, 0), box(8.0, 0.16, 0.42, 0, 2.12, 0, 1)],
    "lod2": [box(8.0, 2.2, 0.40, 0, 1.1, 0, 0)],
    "notes": "Continuous 8m Jaipur compound wall with stone plinth, pilasters, and coping.",
})

# 9. Coursed Sandstone Retaining Terrace Wall (8.0x1.2x0.65)
write_recipe({
    "id": "handmade_p5w17.wall.retaining_terrace.a",
    "label": "Coursed Sandstone Retaining Wall 8m",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "wall", "retaining", "ground", "exterior", "class:detail"],
    "bbox": [8.0, 1.2, 0.65],
    "materials": [
        {"tex": "heritage/fort_rubble_a", "color": "#9b8c7a", "roughness": 0.93, "metalness": 0.0},
        {"tex": "heritage/sandstone_buff_a", "color": "#c7b190", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "rubble_buff", "partColors": ["#9b8c7a", "#c7b190"]},
        {"name": "rubble_pink", "partColors": ["#9c857c", "#c97a7e"]},
    ],
    "parts": [
        box(8.0, 1.04, 0.62, 0, 0.52, 0, 0),
        box(8.0, 0.16, 0.65, 0, 1.12, 0, 1),
    ],
    "lod1": [box(8.0, 1.2, 0.62, 0, 0.6, 0, 0)],
    "lod2": [box(8.0, 1.2, 0.62, 0, 0.6, 0, 0)],
    "notes": "Retaining wall for sloped street shoulders and raised plinths.",
})

# 10. Ram Niwas East / Albert Hall Grand Indo-Saracenic Pavilion (11.0x10.5x9.0)
pav_parts = [
    box(11.0, 0.85, 9.0, 0, 0.425, 0, 2),       # raised sandstone podium
    box(9.6, 4.4, 7.6, 0, 3.05, 0, 0),          # main pavilion hall
    box(10.2, 0.35, 8.2, 0, 5.42, 0, 1),        # grand chajja eaves
    box(9.4, 0.70, 7.4, 0, 5.95, 0, 0),         # parapet gallery
    # central drum & ribbed dome
    cyl(2.1, 2.3, 1.6, 0, 7.1, 0, 1, 12),
    sphere(2.15, 0, 8.35, 0, 3, 12),
    cyl(0.08, 0.16, 0.9, 0, 10.1, 0, 4, 8),     # brass kalash grounded on dome apex
    # 4 corner chhatris
    cyl(0.65, 0.72, 1.8, -3.6, 6.8, 2.7, 1, 8),
    sphere(0.75, -3.6, 7.9, 2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, 3.6, 6.8, 2.7, 1, 8),
    sphere(0.75, 3.6, 7.9, 2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, -3.6, 6.8, -2.7, 1, 8),
    sphere(0.75, -3.6, 7.9, -2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, 3.6, 6.8, -2.7, 1, 8),
    sphere(0.75, 3.6, 7.9, -2.7, 3, 8),
    # illuminated Indo-Saracenic arched bays (front + back + sides)
    box(1.8, 2.8, 0.22, -2.6, 2.6, 3.82, 5),
    box(2.2, 3.1, 0.22, 0.0, 2.75, 3.82, 5),
    box(1.8, 2.8, 0.22, 2.6, 2.6, 3.82, 5),
    box(2.2, 3.1, 0.22, 0.0, 2.75, -3.82, 5),
    box(0.22, 2.8, 2.0, 4.82, 2.6, 0.0, 5),
    box(0.22, 2.8, 2.0, -4.82, 2.6, 0.0, 5),
]
write_recipe({
    "id": "handmade_p5w17.landmark.albert_hall_pavilion_east.a",
    "label": "Ram Niwas East Indo-Saracenic Heritage Pavilion",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "landmark", "ram_niwas", "albert_hall", "heritage", "exterior", "class:hero"],
    "bbox": [11.0, 10.6, 9.0],
    "materials": [
        {"tex": "heritage/sandstone_buff_a", "color": "#d8bc8e", "roughness": 0.85, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#cf7874", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#968a78", "roughness": 0.90, "metalness": 0.0},
        {"tex": "heritage/dome_plaster_fluted_a", "color": "#efe6d4", "roughness": 0.78, "metalness": 0.0},
        {"tex": "heritage/brass_gilded_a", "color": "#d8a846", "roughness": 0.28, "metalness": 0.85},
        {"color": "#ffe1a6", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbb55", "emissiveIntensity": 2.8},
    ],
    "variants": [
        {"name": "albert_hall_golden", "partColors": ["#d8bc8e", "#cf7874", "#968a78", "#efe6d4", "#d8a846", None]},
        {"name": "ram_niwas_rose", "partColors": ["#d2847e", "#efe4d2", "#908575", "#f2ead8", "#d8a846", None]},
    ],
    "anchors": {"lightEmit": [0.0, 4.2, 4.4]},
    "parts": pav_parts,
    "lod1": [box(11.0, 0.85, 9.0, 0, 0.425, 0, 2), box(9.6, 5.2, 7.6, 0, 3.45, 0, 0), sphere(2.15, 0, 8.35, 0, 3, 8)],
    "lod2": [box(9.6, 6.0, 7.6, 0, 3.0, 0, 0), sphere(2.1, 0, 8.2, 0, 3, 6)],
    "notes": "Indo-Saracenic Ram Niwas East pavilion with grounded podium, 4 corner chhatris, fluted central dome, and warm arched glow.",
})

# 11. Heritage Twin-Arm Jaipur Streetlamp with bright warm sodium globes + lightEmit
write_recipe({
    "id": "handmade_p5w17.light.mi_road_bazaar_lamp.a",
    "label": "MI Road Heritage Twin-Arm Sodium Streetlamp",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "light", "streetlamp", "mi_road", "night", "exterior", "class:detail"],
    "bbox": [2.0, 5.6, 0.8],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
        {"color": "#283038", "roughness": 0.42, "metalness": 0.72},
        {"color": "#d6a442", "roughness": 0.30, "metalness": 0.82},
        {"color": "#fff0c4", "roughness": 0.15, "metalness": 0.0, "emissive": "#ffc864", "emissiveIntensity": 4.2},
    ],
    "variants": [
        {"name": "warm_sodium", "partColors": ["#cf767a", "#283038", "#d6a442", None]},
        {"name": "warm_white", "partColors": ["#c8bfb0", "#262e36", "#d6a442", None]},
    ],
    "anchors": {"lightEmit": [0.0, 5.15, 0.0]},
    "parts": [
        box(0.62, 0.88, 0.62, 0, 0.44, 0, 0),
        cyl(0.08, 0.12, 4.10, 0, 2.93, 0, 1, 8),
        box(1.62, 0.10, 0.10, 0, 4.88, 0, 1),
        sphere(0.24, -0.72, 5.15, 0, 3, 8),
        sphere(0.24, 0.72, 5.15, 0, 3, 8),
        cyl(0.04, 0.18, 0.18, -0.72, 5.42, 0, 2, 8),
        cyl(0.04, 0.18, 0.18, 0.72, 5.42, 0, 2, 8),
        cyl(0.04, 0.14, 0.34, 0, 5.18, 0, 2, 8),
    ],
    "lod1": [box(0.62, 0.88, 0.62, 0, 0.44, 0, 0), cyl(0.08, 0.12, 4.10, 0, 2.93, 0, 1, 6), sphere(0.24, -0.72, 5.15, 0, 3, 6), sphere(0.24, 0.72, 5.15, 0, 3, 6)],
    "lod2": [cyl(0.10, 0.14, 4.9, 0, 2.45, 0, 1, 6), box(1.5, 0.35, 0.35, 0, 5.1, 0, 3)],
    "notes": "Twin-arm Jaipur streetlamp with warm glowing globes and lightEmit anchor for night light pools.",
})

# 12. Illuminated MI Road / Ramganj Bazaar Shop Signboard (3.2x0.9x0.25)
write_recipe({
    "id": "handmade_p5w17.street.glowing_shop_sign.a",
    "label": "MI Road Backlit Heritage Shop Signboard",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "street", "signage", "mi_road", "night", "exterior", "class:detail"],
    "bbox": [3.2, 0.9, 0.46],
    "materials": [
        {"color": "#2b3036", "roughness": 0.48, "metalness": 0.65},
        {"color": "#fff3d6", "roughness": 0.22, "metalness": 0.0, "emissive": "#ffca6e", "emissiveIntensity": 3.0},
        {"color": "#c94c52", "roughness": 0.45, "metalness": 0.0, "emissive": "#e05a52", "emissiveIntensity": 1.6},
    ],
    "variants": [
        {"name": "jaipur_pink_sign", "partColors": ["#2b3036", None, "#c94c52"]},
        {"name": "saffron_sweet_sign", "partColors": ["#2b3036", None, "#d97a26"]},
        {"name": "teal_jeweller_sign", "partColors": ["#2b3036", None, "#2a7578"]},
    ],
    "anchors": {"lightEmit": [0.0, 0.45, 0.22]},
    "parts": [
        box(3.2, 0.9, 0.18, 0, 0.45, 0, 0),
        box(3.0, 0.72, 0.06, 0, 0.45, 0.10, 1),
        box(2.7, 0.24, 0.04, 0, 0.56, 0.13, 2),
    ],
    "lod1": [box(3.2, 0.9, 0.20, 0, 0.45, 0, 0), box(3.0, 0.72, 0.06, 0, 0.45, 0.10, 1)],
    "lod2": [box(3.2, 0.9, 0.20, 0, 0.45, 0, 1)],
    "notes": "Illuminated MI Road & bazaar shop signboard for street-level night readability.",
})

# Upgrade handmade_z22.street.jaipur_heritage_lamp.a.json to emit warm night light!
lamp_path = REPO / "public/assets/objects/catalog/handmade_z22/handmade_z22.street.jaipur_heritage_lamp.a.json"
lamp = json.loads(lamp_path.read_text())
lamp["materials"][3] = {"color": "#ffefc2", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffc65c", "emissiveIntensity": 3.8}
lamp["anchors"] = {"lightEmit": [0.0, 4.46, 0.0]}
lamp_path.write_text(json.dumps(lamp, indent=2) + "\n")
print("  upgraded handmade_z22.street.jaipur_heritage_lamp.a with warm emissive globes + lightEmit")
