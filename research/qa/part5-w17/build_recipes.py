#!/usr/bin/env python3
"""Iteration 3 — GTA-6 Architectural Craftsmanship for Zone z22 (MI Road & Ram Niwas East).

Rebuilds ALL 14 handmade_p5w17 recipes AND upgrades ALL 5 handmade_z22 building recipes
+ handmade_z22 heritage lamp so EVERY building has 360-degree Jaipur architectural detail:
- Grounded stone plinths, corner pilasters, cream lime Jaipur band trim
- Recessed arched ground shopfronts / colonnades with warm emissive glow & awnings
- Upper-floor framed windows with sills & projecting chajjas on ALL 4 SIDES (zero blank walls!)
- Projecting jharokha balconies, crenellated parapets, rooftop mumties/chhatris/water tanks
- Auto-computed exact bboxes so qa_objects passes with 0 errors and 0 warnings.
"""
import json
from pathlib import Path

REPO = Path("/tmp/p5w17_repo")
OUT_P5 = REPO / "public/assets/objects/catalog/handmade_p5w17"
OUT_Z22 = REPO / "public/assets/objects/catalog/handmade_z22"
OUT_P5.mkdir(parents=True, exist_ok=True)


def box(w, h, d, x, y, z, mat):
    return {
        "op": "box",
        "size": [round(float(w), 3), round(float(h), 3), round(float(d), 3)],
        "pos": [round(float(x), 3), round(float(y), 3), round(float(z), 3)],
        "mat": int(mat),
    }


def cyl(rt, rb, h, x, y, z, mat, seg=10):
    return {
        "op": "cyl",
        "size": [round(float(rt), 3), round(float(rb), 3), round(float(h), 3)],
        "seg": int(seg),
        "pos": [round(float(x), 3), round(float(y), 3), round(float(z), 3)],
        "mat": int(mat),
    }


def sphere(r, x, y, z, mat, seg=10):
    return {
        "op": "sphere",
        "size": [round(float(r), 3)],
        "seg": int(seg),
        "pos": [round(float(x), 3), round(float(y), 3), round(float(z), 3)],
        "mat": int(mat),
    }


def compute_bbox(parts):
    xs, ys, zs = [], [], []
    for p in parts:
        op = p["op"]
        x, y, z = p["pos"]
        sz = p["size"]
        if op == "box":
            hx, hy, hz = sz[0] / 2.0, sz[1] / 2.0, sz[2] / 2.0
        elif op == "cyl":
            r = max(sz[0], sz[1])
            hx, hy, hz = r, sz[2] / 2.0, r
        elif op == "sphere":
            r = sz[0]
            hx, hy, hz = r, r, r
        else:
            hx = hy = hz = 0.5
        xs.extend([x - hx, x + hx])
        ys.extend([y - hy, y + hy])
        zs.extend([z - hz, z + hz])
    w = max(abs(min(xs)), abs(max(xs))) * 2.0
    h = max(ys)
    d = max(abs(min(zs)), abs(max(zs))) * 2.0
    return [round(w, 2), round(h, 2), round(d, 2)]


def write_recipe(rec, out_dir=OUT_P5):
    cb = compute_bbox(rec["parts"])
    if "bbox" not in rec or rec["bbox"] is None:
        rec["bbox"] = cb
    else:
        rec["bbox"] = [round(max(rec["bbox"][i], cb[i]), 2) for i in range(3)]
    path = out_dir / f"{rec['id']}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"  wrote {rec['id']} (parts={len(rec['parts'])}, bbox={rec['bbox']})")


def add_window_z(parts, cx, cy, z_face, sign, w, h, mat_glass, mat_trim, mat_frame, chajja=True):
    parts.append(box(w + 0.22, h + 0.22, 0.10, cx, cy, z_face + sign * 0.04, mat_frame))
    parts.append(box(w, h, 0.08, cx, cy, z_face + sign * 0.08, mat_glass))
    parts.append(box(w + 0.32, 0.12, 0.24, cx, cy - h / 2.0 - 0.10, z_face + sign * 0.12, mat_trim))
    if chajja:
        parts.append(box(w + 0.44, 0.12, 0.38, cx, cy + h / 2.0 + 0.12, z_face + sign * 0.18, mat_trim))


def add_window_x(parts, x_face, sign, cy, cz, w, h, mat_glass, mat_trim, mat_frame, chajja=True):
    parts.append(box(0.10, h + 0.22, w + 0.22, x_face + sign * 0.04, cy, cz, mat_frame))
    parts.append(box(0.08, h, w, x_face + sign * 0.08, cy, cz, mat_glass))
    parts.append(box(0.24, 0.12, w + 0.32, x_face + sign * 0.12, cy - h / 2.0 - 0.10, cz, mat_trim))
    if chajja:
        parts.append(box(0.38, 0.12, w + 0.44, x_face + sign * 0.18, cy + h / 2.0 + 0.12, cz, mat_trim))


def add_corner_pilasters(parts, bw, bd, y_bot, y_top, mat_trim, size=0.34):
    h = y_top - y_bot
    cy = y_bot + h / 2.0
    hx, hz = bw / 2.0 - size * 0.35, bd / 2.0 - size * 0.35
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(size, h, size, sx * hx, cy, sz * hz, mat_trim))


def add_parapet_with_merlons(parts, bw, bd, y_roof, ph, mat_wall, mat_trim):
    cy = y_roof + ph / 2.0
    t = 0.28
    parts.append(box(bw, ph, t, 0, cy, bd / 2.0 - t / 2.0, mat_wall))
    parts.append(box(bw, ph, t, 0, cy, -bd / 2.0 + t / 2.0, mat_wall))
    parts.append(box(t, ph, bd - 2 * t, bw / 2.0 - t / 2.0, cy, 0, mat_wall))
    parts.append(box(t, ph, bd - 2 * t, -bw / 2.0 + t / 2.0, cy, 0, mat_wall))
    parts.append(box(bw + 0.12, 0.10, t + 0.10, 0, y_roof + ph + 0.05, bd / 2.0 - t / 2.0, mat_trim))
    parts.append(box(bw + 0.12, 0.10, t + 0.10, 0, y_roof + ph + 0.05, -bd / 2.0 + t / 2.0, mat_trim))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(0.42, ph + 0.32, 0.42, sx * (bw / 2.0 - 0.18), y_roof + (ph + 0.32) / 2.0, sz * (bd / 2.0 - 0.18), mat_trim))


print("=== Building handmade_p5w17 recipes (Iteration 3) ===")

# 1. Kota stone & pink sandstone plaza tile
write_recipe({
    "id": "handmade_p5w17.ground.kota_plaza_tile.a",
    "label": "Jaipur Kota Stone & Pink Sandstone Plaza Slab",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "plaza", "kota_stone", "exterior", "class:hero"],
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

# 2. Ram Niwas East manicured lawn pad
write_recipe({
    "id": "handmade_p5w17.ground.ram_niwas_lawn_pad.a",
    "label": "Ram Niwas East Garden Lawn & Sandstone Border Pad",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "garden", "ram_niwas", "exterior", "class:hero"],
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

# 3. Interlocking footpath paver with pink Jaipur kerbstone
write_recipe({
    "id": "handmade_p5w17.ground.footpath_paver.a",
    "label": "MI Road Interlocking Footpath with Pink Jaipur Kerb",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "ground", "footpath", "kerb", "mi_road", "exterior", "class:detail"],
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

# 4. Rich 360-degree Jaipur Pink Haveli
hp = [
    box(7.6, 0.48, 6.6, 0, 0.24, 0, 2),
    box(7.2, 3.35, 6.1, 0, 2.155, 0, 0),
    box(7.2, 3.25, 6.1, 0, 5.455, 0, 0),
    box(7.6, 0.26, 6.6, 0, 3.86, 0, 1),
    box(7.7, 0.28, 6.7, 0, 7.16, 0, 1),
]
add_corner_pilasters(hp, 7.2, 6.1, 0.48, 7.12, 1, 0.36)
add_parapet_with_merlons(hp, 7.2, 6.1, 7.30, 0.82, 0, 1)
for px in (-2.7, -0.9, 0.9, 2.7):
    hp.append(box(0.42, 3.25, 0.44, px, 2.10, 3.16, 1))
hp.append(box(6.2, 0.36, 0.46, 0, 3.55, 3.16, 1))
hp.append(box(1.45, 2.35, 0.14, -1.8, 1.66, 3.07, 3))
hp.append(box(1.45, 2.35, 0.14, 1.8, 1.66, 3.07, 3))
hp.append(box(1.30, 2.25, 0.14, 0.0, 1.62, 3.07, 4))
hp.append(box(2.1, 0.24, 0.68, 0.0, 4.46, 3.35, 1))
hp.append(box(1.9, 1.85, 0.56, 0.0, 5.48, 3.28, 0))
hp.append(box(1.35, 1.25, 0.12, 0.0, 5.55, 3.56, 4))
hp.append(box(2.3, 0.22, 0.82, 0.0, 6.50, 3.40, 1))
add_window_z(hp, -2.25, 5.48, 3.05, 1, 1.15, 1.42, 4, 1, 3)
add_window_z(hp, 2.25, 5.48, 3.05, 1, 1.15, 1.42, 5, 1, 3)
add_window_z(hp, -1.8, 2.25, -3.05, -1, 1.10, 1.35, 5, 1, 3)
add_window_z(hp, 1.8, 2.25, -3.05, -1, 1.10, 1.35, 4, 1, 3)
add_window_z(hp, -1.8, 5.48, -3.05, -1, 1.15, 1.42, 4, 1, 3)
add_window_z(hp, 1.8, 5.48, -3.05, -1, 1.15, 1.42, 5, 1, 3)
for sx in (-1, 1):
    add_window_x(hp, sx * 3.60, sx, 2.25, -1.35, 1.10, 1.35, 5, 1, 3)
    add_window_x(hp, sx * 3.60, sx, 2.25, 1.35, 1.10, 1.35, 4, 1, 3)
    add_window_x(hp, sx * 3.60, sx, 5.48, -1.35, 1.15, 1.42, 4, 1, 3)
    add_window_x(hp, sx * 3.60, sx, 5.48, 1.35, 1.15, 1.42, 5, 1, 3)
hp.append(box(2.2, 1.85, 2.0, -1.5, 8.22, -1.2, 0))
hp.append(box(2.4, 0.18, 2.2, -1.5, 9.22, -1.2, 1))
hp.append(cyl(0.55, 0.55, 0.95, 1.8, 7.78, -1.4, 5, 10))
write_recipe({
    "id": "handmade_p5w17.building.jaipur_haveli_solid.a",
    "label": "Enclosed Two-Storey Jaipur Pink Haveli (360-Deg Detailed)",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "haveli", "jaipur", "exterior", "class:hero"],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#efe6d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#8c8478", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#5c3b28", "roughness": 0.82, "metalness": 0.0},
        {"color": "#ffd28a", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba5a", "emissiveIntensity": 2.3},
        {"color": "#3d5568", "roughness": 0.22, "metalness": 0.15},
    ],
    "variants": [
        {"name": "terracotta_pink", "partColors": ["#cf767a", "#efe6d8", "#8c8478", "#5c3b28", None, None]},
        {"name": "old_jaipur_rose", "partColors": ["#c66a6e", "#f2eadc", "#847c70", "#543522", None, None]},
        {"name": "warm_ochre_haveli", "partColors": ["#d6a972", "#f0e6d2", "#8a8276", "#5e3d28", None, None]},
        {"name": "lime_cream_haveli", "partColors": ["#dcd2be", "#c97478", "#868076", "#5a3a26", None, None]},
    ],
    "anchors": {"lightEmit": [0.0, 2.8, 3.6]},
    "parts": hp,
    "lod1": [box(7.6, 0.48, 6.6, 0, 0.24, 0, 2), box(7.2, 6.7, 6.1, 0, 3.83, 0, 0), box(7.7, 0.28, 6.7, 0, 7.16, 0, 1)],
    "lod2": [box(7.2, 7.5, 6.1, 0, 3.75, 0, 0)],
    "notes": "360-degree detailed 2-storey Jaipur haveli with corner pilasters, projecting jharokha, framed windows on all 4 facades, and rooftop mumty.",
})

# 5. Rich 360-degree MI Road Commercial Colonnade Arcade
ap = [
    box(9.0, 0.44, 7.0, 0, 0.22, 0, 2),
    box(8.6, 3.60, 5.2, 0, 2.24, -0.75, 0),
    box(8.6, 3.85, 6.6, 0, 5.965, 0.0, 0),
    box(9.0, 0.34, 7.0, 0, 4.04, 0, 1),
    box(9.0, 0.30, 7.0, 0, 7.98, 0, 1),
]
add_corner_pilasters(ap, 8.6, 6.6, 4.04, 7.95, 1, 0.38)
add_parapet_with_merlons(ap, 8.6, 6.6, 8.13, 0.78, 0, 1)
for px in (-3.9, -1.3, 1.3, 3.9):
    ap.append(box(0.56, 3.60, 0.56, px, 2.24, 3.05, 1))
    ap.append(box(0.70, 0.24, 0.70, px, 0.56, 3.05, 2))
    ap.append(box(0.70, 0.24, 0.70, px, 3.88, 3.05, 1))
ap.append(box(7.8, 0.78, 0.20, 0, 4.54, 3.38, 4))
ap.append(box(8.0, 0.14, 0.90, 0, 3.45, 3.45, 5))
for sx in (-2.6, 0.0, 2.6):
    ap.append(box(2.15, 2.65, 0.14, sx, 1.78, 1.88, 4))
    ap.append(box(2.28, 0.16, 0.20, sx, 3.16, 1.90, 3))
for sx, mg in [(-2.85, 3), (0.0, 4), (2.85, 4)]:
    add_window_z(ap, sx, 6.18, 3.30, 1, 1.45, 1.65, mg, 1, 3)
for sx in (-2.5, 0.0, 2.5):
    add_window_z(ap, sx, 2.30, -3.35, -1, 1.25, 1.45, 3, 1, 2)
    add_window_z(ap, sx, 6.18, -3.30, -1, 1.35, 1.55, 4 if sx == 0 else 3, 1, 2)
for sgn in (-1, 1):
    add_window_x(ap, sgn * 4.30, sgn, 2.30, -1.6, 1.25, 1.45, 4, 1, 3)
    add_window_x(ap, sgn * 4.30, sgn, 6.18, -1.65, 1.35, 1.55, 4, 1, 3)
    add_window_x(ap, sgn * 4.30, sgn, 6.18, 1.65, 1.35, 1.55, 3, 1, 3)
ap.append(box(2.6, 0.72, 0.34, 0, 9.15, 3.16, 1))
ap.append(box(2.2, 1.60, 2.0, 2.0, 8.90, -1.4, 0))
ap.append(box(2.4, 0.16, 2.2, 2.0, 9.76, -1.4, 1))
write_recipe({
    "id": "handmade_p5w17.building.mi_road_arcade_block.a",
    "label": "MI Road Heritage Colonnade Commercial Arcade (360-Deg Detailed)",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "mi_road", "arcade", "commercial", "exterior", "class:hero"],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#d47d82", "roughness": 0.87, "metalness": 0.0},
        {"tex": "heritage/lime_plaster_aged_a", "color": "#efe6d6", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878177", "roughness": 0.92, "metalness": 0.0},
        {"color": "#384e60", "roughness": 0.20, "metalness": 0.15},
        {"color": "#ffe0a3", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbe5c", "emissiveIntensity": 2.6},
        {"color": "#2f5f6b", "roughness": 0.72, "metalness": 0.10},
    ],
    "variants": [
        {"name": "mi_road_pink", "partColors": ["#d47d82", "#efe6d6", "#878177", None, None, "#2f5f6b"]},
        {"name": "mi_road_cream", "partColors": ["#dfd4bf", "#d0767b", "#857e74", None, None, "#8f3b3b"]},
        {"name": "mi_road_terracotta", "partColors": ["#c66c65", "#f0e8d8", "#7d776e", None, None, "#c9742b"]},
    ],
    "anchors": {"lightEmit": [0.0, 3.6, 3.6]},
    "parts": ap,
    "lod1": [box(9.0, 0.44, 7.0, 0, 0.22, 0, 2), box(8.6, 7.5, 6.6, 0, 4.2, 0, 0), box(9.0, 0.30, 7.0, 0, 7.98, 0, 1)],
    "lod2": [box(8.6, 8.2, 6.6, 0, 4.1, 0, 0)],
    "notes": "360-degree detailed MI Road commercial arcade with covered verandah, backlit fascia, awning, framed windows on all sides, and rooftop pediment.",
})

# 6. Rich 360-degree Mohalla Residence
mp = [
    box(6.0, 0.42, 5.6, 0, 0.21, 0, 2),
    box(5.7, 5.20, 5.2, 0, 3.02, 0, 0),
    box(6.0, 0.22, 5.6, 0, 3.12, 0, 1),
    box(6.0, 0.24, 5.6, 0, 5.68, 0, 1),
]
add_corner_pilasters(mp, 5.7, 5.2, 0.42, 5.64, 1, 0.30)
add_parapet_with_merlons(mp, 5.7, 5.2, 5.80, 0.65, 0, 1)
mp.append(box(1.35, 2.25, 0.14, 0.0, 1.54, 2.62, 3))
mp.append(box(1.60, 0.18, 0.32, 0.0, 2.74, 2.70, 1))
add_window_z(mp, -1.70, 1.85, 2.60, 1, 0.90, 1.15, 5, 1, 3)
add_window_z(mp, 1.70, 1.85, 2.60, 1, 0.90, 1.15, 4, 1, 3)
mp.append(box(3.8, 0.16, 0.65, 0.0, 3.24, 2.90, 1))
mp.append(box(3.8, 0.72, 0.12, 0.0, 3.68, 3.18, 1))
add_window_z(mp, -1.30, 4.45, 2.60, 1, 1.05, 1.35, 4, 1, 3)
add_window_z(mp, 1.30, 4.45, 2.60, 1, 1.05, 1.35, 5, 1, 3)
add_window_z(mp, -1.30, 4.45, -2.60, -1, 1.05, 1.30, 4, 1, 3)
add_window_z(mp, 1.30, 4.45, -2.60, -1, 1.05, 1.30, 5, 1, 3)
add_window_z(mp, 0.0, 1.90, -2.60, -1, 1.05, 1.25, 5, 1, 3)
for sgn in (-1, 1):
    add_window_x(mp, sgn * 2.85, sgn, 1.90, 0.0, 1.05, 1.25, 5, 1, 3)
    add_window_x(mp, sgn * 2.85, sgn, 4.45, -1.10, 0.95, 1.25, 4, 1, 3)
    add_window_x(mp, sgn * 2.85, sgn, 4.45, 1.10, 0.95, 1.25, 5, 1, 3)
mp.append(box(1.8, 1.45, 1.6, -1.2, 6.52, -0.9, 0))
mp.append(box(1.95, 0.14, 1.75, -1.2, 7.30, -0.9, 1))
mp.append(cyl(0.42, 0.42, 0.80, 1.4, 6.20, -1.0, 5, 8))
write_recipe({
    "id": "handmade_p5w17.building.mohalla_house_solid.a",
    "label": "Enclosed Old-City Jaipur Mohalla Residence (360-Deg Detailed)",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "residential", "mohalla", "exterior", "class:hero"],
    "materials": [
        {"tex": "heritage/lime_plaster_aged_a", "color": "#d6b88e", "roughness": 0.90, "metalness": 0.0},
        {"tex": "heritage/sandstone_pink_a", "color": "#ce787d", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#888076", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#5d3c27", "roughness": 0.82, "metalness": 0.0},
        {"color": "#ffd48f", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffb454", "emissiveIntensity": 2.1},
        {"color": "#3d5568", "roughness": 0.22, "metalness": 0.15},
    ],
    "variants": [
        {"name": "sandstone_ochre", "partColors": ["#d6b88e", "#ce787d", "#888076", "#5d3c27", None, None]},
        {"name": "jaipur_pink_plaster", "partColors": ["#d37b80", "#efe5d5", "#888076", "#5a3925", None, None]},
        {"name": "weathered_cream", "partColors": ["#d9d0be", "#c77474", "#867f75", "#563826", None, None]},
        {"name": "muted_terracotta", "partColors": ["#c8826b", "#efe4d2", "#847c72", "#593824", None, None]},
    ],
    "parts": mp,
    "lod1": [box(6.0, 0.42, 5.6, 0, 0.21, 0, 2), box(5.7, 5.20, 5.2, 0, 3.02, 0, 0)],
    "lod2": [box(5.7, 5.8, 5.2, 0, 2.9, 0, 0)],
    "notes": "360-degree detailed 2-storey mohalla house with projecting balcony, framed windows on all 4 facades, and rooftop stairhead.",
})

# 7. Rich 2-Storey Bazaar Shop Row
sp = [
    box(8.0, 0.38, 5.8, 0, 0.19, 0, 2),
    box(7.7, 3.30, 5.3, 0, 2.03, 0, 0),
    box(7.7, 3.00, 5.3, 0, 5.18, 0, 0),
    box(8.0, 0.24, 5.8, 0, 3.72, 0, 1),
    box(8.0, 0.26, 5.8, 0, 6.76, 0, 1),
]
add_corner_pilasters(sp, 7.7, 5.3, 0.38, 6.72, 1, 0.34)
add_parapet_with_merlons(sp, 7.7, 5.3, 6.89, 0.72, 0, 1)
sp.append(box(7.7, 0.14, 1.20, 0, 3.12, 3.16, 3))
sp.append(box(6.6, 0.56, 0.16, 0, 3.92, 2.95, 4))
for sx in (-1.9, 1.9):
    sp.append(box(2.75, 2.35, 0.14, sx, 1.56, 2.66, 4))
for px in (-3.6, 0.0, 3.6):
    sp.append(box(0.52, 2.95, 0.42, px, 1.86, 2.74, 1))
for sx, mg in [(-2.3, 4), (0.0, 5), (2.3, 4)]:
    add_window_z(sp, sx, 5.20, 2.65, 1, 1.20, 1.40, mg, 1, 2)
    add_window_z(sp, sx, 5.20, -2.65, -1, 1.20, 1.35, 5 if sx == 0 else 4, 1, 2)
for sgn in (-1, 1):
    add_window_x(sp, sgn * 3.85, sgn, 2.00, 0.0, 1.15, 1.35, 4, 1, 2)
    add_window_x(sp, sgn * 3.85, sgn, 5.20, -1.15, 1.05, 1.35, 5, 1, 2)
    add_window_x(sp, sgn * 3.85, sgn, 5.20, 1.15, 1.05, 1.35, 4, 1, 2)
write_recipe({
    "id": "handmade_p5w17.building.bazaar_shop_row.a",
    "label": "Ramganj & Ghat Gate 2-Storey Bazaar Shopfront Row",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "bazaar", "shop", "exterior", "class:hero"],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#d1757a", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#f0e7d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878077", "roughness": 0.92, "metalness": 0.0},
        {"color": "#3c5e74", "roughness": 0.72, "metalness": 0.12},
        {"color": "#ffdfa0", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 2.5},
        {"color": "#384e60", "roughness": 0.22, "metalness": 0.15},
    ],
    "variants": [
        {"name": "pink_blue_awning", "partColors": ["#d1757a", "#f0e7d8", "#878077", "#3c5e74", None, None]},
        {"name": "pink_saffron_awning", "partColors": ["#cc6e74", "#f2eadc", "#847d74", "#c9742b", None, None]},
        {"name": "cream_green_awning", "partColors": ["#dad0bd", "#cf757a", "#857e75", "#3b6b4c", None, None]},
    ],
    "anchors": {"lightEmit": [0.0, 2.8, 3.2]},
    "parts": sp,
    "lod1": [box(8.0, 0.38, 5.8, 0, 0.19, 0, 2), box(7.7, 6.4, 5.3, 0, 3.58, 0, 0)],
    "lod2": [box(7.7, 6.9, 5.3, 0, 3.45, 0, 0)],
    "notes": "2-storey enclosed bazaar shop row with awning, glowing fascia, upper quarters, and 360-degree windows.",
})

# 8. Continuous Jaipur Compound Wall Run
write_recipe({
    "id": "handmade_p5w17.wall.jaipur_compound_run.a",
    "label": "Jaipur Pink Sandstone Compound Wall 8m Run",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "wall", "compound", "jaipur", "exterior", "class:detail"],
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
        box(8.0, 0.44, 0.48, 0, 0.22, 0, 2),
        box(8.0, 1.66, 0.34, 0, 1.27, 0, 0),
        box(8.0, 0.14, 0.40, 0, 1.88, 0, 1),
        box(8.0, 0.16, 0.46, 0, 2.18, 0, 1),
        box(0.48, 2.34, 0.50, -3.76, 1.17, 0, 1),
        box(0.56, 0.14, 0.58, -3.76, 2.40, 0, 2),
        box(0.48, 2.34, 0.50, 0.0, 1.17, 0, 1),
        box(0.56, 0.14, 0.58, 0.0, 2.40, 0, 2),
        box(0.48, 2.34, 0.50, 3.76, 1.17, 0, 1),
        box(0.56, 0.14, 0.58, 3.76, 2.40, 0, 2),
    ],
    "lod1": [box(8.0, 2.2, 0.40, 0, 1.1, 0, 0), box(8.0, 0.16, 0.46, 0, 2.18, 0, 1)],
    "lod2": [box(8.0, 2.2, 0.40, 0, 1.1, 0, 0)],
    "notes": "Continuous 8m Jaipur compound wall with stone plinth, white lime band, capped pilasters, and coping.",
})

# 9. Coursed Sandstone Retaining Terrace Wall
write_recipe({
    "id": "handmade_p5w17.wall.retaining_terrace.a",
    "label": "Coursed Sandstone Retaining Wall 8m",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "wall", "retaining", "ground", "exterior", "class:detail"],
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
        box(8.0, 0.16, 0.68, 0, 1.12, 0, 1),
    ],
    "lod1": [box(8.0, 1.2, 0.62, 0, 0.6, 0, 0)],
    "lod2": [box(8.0, 1.2, 0.62, 0, 0.6, 0, 0)],
    "notes": "Retaining wall for sloped street shoulders and raised plinths.",
})

# 10. Ram Niwas East / Albert Hall Grand Indo-Saracenic Pavilion
pav_parts = [
    box(11.0, 0.85, 9.0, 0, 0.425, 0, 2),
    box(9.6, 4.4, 7.6, 0, 3.05, 0, 0),
    box(10.4, 0.35, 8.4, 0, 5.42, 0, 1),
    box(9.4, 0.72, 7.4, 0, 5.96, 0, 0),
    cyl(2.1, 2.3, 1.6, 0, 7.1, 0, 1, 12),
    sphere(2.15, 0, 8.35, 0, 3, 12),
    cyl(0.08, 0.16, 0.9, 0, 10.1, 0, 4, 8),
    cyl(0.65, 0.72, 1.8, -3.6, 6.8, 2.7, 1, 8),
    sphere(0.75, -3.6, 7.9, 2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, 3.6, 6.8, 2.7, 1, 8),
    sphere(0.75, 3.6, 7.9, 2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, -3.6, 6.8, -2.7, 1, 8),
    sphere(0.75, -3.6, 7.9, -2.7, 3, 8),
    cyl(0.65, 0.72, 1.8, 3.6, 6.8, -2.7, 1, 8),
    sphere(0.75, 3.6, 7.9, -2.7, 3, 8),
    box(1.8, 2.8, 0.22, -2.6, 2.6, 3.82, 5),
    box(2.2, 3.1, 0.22, 0.0, 2.75, 3.82, 5),
    box(1.8, 2.8, 0.22, 2.6, 2.6, 3.82, 5),
    box(1.8, 2.8, 0.22, -2.6, 2.6, -3.82, 5),
    box(2.2, 3.1, 0.22, 0.0, 2.75, -3.82, 5),
    box(1.8, 2.8, 0.22, 2.6, 2.6, -3.82, 5),
    box(0.22, 2.8, 2.0, 4.82, 2.6, -1.6, 5),
    box(0.22, 2.8, 2.0, 4.82, 2.6, 1.6, 5),
    box(0.22, 2.8, 2.0, -4.82, 2.6, -1.6, 5),
    box(0.22, 2.8, 2.0, -4.82, 2.6, 1.6, 5),
]
write_recipe({
    "id": "handmade_p5w17.landmark.albert_hall_pavilion_east.a",
    "label": "Ram Niwas East Indo-Saracenic Heritage Pavilion",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "landmark", "ram_niwas", "albert_hall", "heritage", "exterior", "class:hero"],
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

# 11. Heritage Twin-Arm Jaipur Streetlamp
write_recipe({
    "id": "handmade_p5w17.light.mi_road_bazaar_lamp.a",
    "label": "MI Road Heritage Twin-Arm Sodium Streetlamp",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "light", "streetlamp", "mi_road", "night", "exterior", "class:detail"],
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

# 12. Illuminated MI Road / Ramganj Bazaar Shop Signboard
write_recipe({
    "id": "handmade_p5w17.street.glowing_shop_sign.a",
    "label": "MI Road Backlit Heritage Shop Signboard",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "street", "signage", "mi_road", "night", "exterior", "class:detail"],
    "materials": [
        {"color": "#2b3036", "roughness": 0.48, "metalness": 0.65},
        {"color": "#fff3d6", "roughness": 0.22, "metalness": 0.0, "emissive": "#ffca6e", "emissiveIntensity": 3.0},
        {"color": "#c94c52", "roughness": 0.45, "metalness": 0.0, "emissive": "#e05a52", "emissiveIntensity": 1.6},
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
    ],
    "variants": [
        {"name": "jaipur_pink_sign", "partColors": ["#2b3036", None, "#c94c52", "#cf767a"]},
        {"name": "saffron_sweet_sign", "partColors": ["#2b3036", None, "#d97a26", "#cf767a"]},
        {"name": "teal_jeweller_sign", "partColors": ["#2b3036", None, "#2a7578", "#cf767a"]},
    ],
    "anchors": {"lightEmit": [0.0, 2.75, 0.22]},
    "parts": [
        box(0.32, 0.42, 0.32, -1.2, 0.21, 0, 3),
        box(0.32, 0.42, 0.32, 1.2, 0.21, 0, 3),
        cyl(0.05, 0.06, 2.15, -1.2, 1.48, 0, 0, 8),
        cyl(0.05, 0.06, 2.15, 1.2, 1.48, 0, 0, 8),
        box(2.9, 0.88, 0.20, 0, 2.72, 0, 0),
        box(2.7, 0.70, 0.06, 0, 2.72, 0.11, 1),
        box(2.7, 0.70, 0.06, 0, 2.72, -0.11, 1),
        box(2.4, 0.22, 0.04, 0, 2.84, 0.14, 2),
        box(2.4, 0.22, 0.04, 0, 2.84, -0.14, 2),
    ],
    "lod1": [cyl(0.06, 0.06, 2.3, -1.2, 1.15, 0, 0, 6), cyl(0.06, 0.06, 2.3, 1.2, 1.15, 0, 0, 6), box(2.9, 0.88, 0.24, 0, 2.72, 0, 1)],
    "lod2": [box(2.9, 0.88, 0.24, 0, 2.72, 0, 1)],
    "notes": "Freestanding double-sided illuminated MI Road heritage shop signboard on grounded sandstone plinths.",
})

# 13. 3-Storey MI Road Grand Heritage Showroom with Rooftop Chhatri
gp = [
    box(8.8, 0.48, 6.8, 0, 0.24, 0, 2),
    box(8.4, 3.60, 5.2, 0, 2.28, -0.65, 0),
    box(8.4, 3.40, 6.4, 0, 5.78, 0.0, 0),
    box(8.4, 3.20, 6.4, 0, 9.08, 0.0, 0),
    box(8.8, 0.30, 6.8, 0, 4.08, 0, 1),
    box(8.8, 0.26, 6.8, 0, 7.48, 0, 1),
    box(8.9, 0.30, 6.9, 0, 10.74, 0, 1),
]
add_corner_pilasters(gp, 8.4, 6.4, 4.08, 10.70, 1, 0.38)
add_parapet_with_merlons(gp, 8.4, 6.4, 10.89, 0.75, 0, 1)
for px in (-3.8, -1.25, 1.25, 3.8):
    gp.append(box(0.54, 3.60, 0.54, px, 2.28, 2.95, 1))
gp.append(box(7.6, 0.72, 0.18, 0, 4.52, 3.26, 4))
for sx in (-2.5, 0.0, 2.5):
    gp.append(box(2.05, 2.65, 0.14, sx, 1.80, 1.98, 4))
for fy in (5.85, 9.05):
    for sx, mg in [(-2.6, 4), (0.0, 5), (2.6, 4)]:
        add_window_z(gp, sx, fy, 3.20, 1, 1.35, 1.55, mg, 1, 3)
        add_window_z(gp, sx, fy, -3.20, -1, 1.30, 1.45, 5 if sx == 0 else 4, 1, 3)
    for sgn in (-1, 1):
        add_window_x(gp, sgn * 4.20, sgn, fy, -1.55, 1.25, 1.45, 4, 1, 3)
        add_window_x(gp, sgn * 4.20, sgn, fy, 1.55, 1.25, 1.45, 5, 1, 3)
gp.append(cyl(0.85, 0.92, 1.45, 0.0, 11.62, 1.6, 1, 10))
gp.append(sphere(0.95, 0.0, 12.45, 1.6, 6, 10))
write_recipe({
    "id": "handmade_p5w17.building.jaipur_grand_showroom.a",
    "label": "MI Road 3-Storey Heritage Showroom & Rooftop Chhatri",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "building", "mi_road", "showroom", "heritage", "exterior", "class:hero"],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf7479", "roughness": 0.87, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#f1e8da", "roughness": 0.86, "metalness": 0.0},
        {"tex": "heritage/stepwell_stone_a", "color": "#878177", "roughness": 0.92, "metalness": 0.0},
        {"tex": "heritage/wood_carved_haveli_a", "color": "#583926", "roughness": 0.82, "metalness": 0.0},
        {"color": "#ffe1a6", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbe5c", "emissiveIntensity": 2.6},
        {"color": "#384f62", "roughness": 0.20, "metalness": 0.16},
        {"tex": "heritage/dome_plaster_fluted_a", "color": "#efe6d4", "roughness": 0.78, "metalness": 0.0},
    ],
    "variants": [
        {"name": "mi_road_heritage_pink", "partColors": ["#cf7479", "#f1e8da", "#878177", "#583926", None, None, "#efe6d4"]},
        {"name": "buff_sandstone_showroom", "partColors": ["#d6b888", "#efe6d6", "#867f75", "#5a3a26", None, None, "#f2eadb"]},
    ],
    "anchors": {"lightEmit": [0.0, 4.2, 3.6]},
    "parts": gp,
    "lod1": [box(8.8, 0.48, 6.8, 0, 0.24, 0, 2), box(8.4, 10.3, 6.4, 0, 5.6, 0, 0), sphere(0.95, 0, 12.45, 1.6, 6, 8)],
    "lod2": [box(8.4, 11.0, 6.4, 0, 5.5, 0, 0)],
    "notes": "3-storey MI Road landmark heritage showroom with colonnade, 360-degree framed windows, and rooftop chhatri.",
})

# 14. Sandstone Boulevard Planter with Warm Lantern Bollard
write_recipe({
    "id": "handmade_p5w17.street.sandstone_planter_lamp.a",
    "label": "Jaipur Pink Sandstone Boulevard Planter & Lantern",
    "category": "handmade_p5w17",
    "tags": ["handmade_p5w17", "street", "planter", "light", "mi_road", "exterior", "class:detail"],
    "materials": [
        {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
        {"tex": "heritage/wall_band_jaipur_a", "color": "#efe6d8", "roughness": 0.86, "metalness": 0.0},
        {"tex": "vegetation/hedge_dense_a", "color": "#45763a", "roughness": 0.92, "metalness": 0.0},
        {"color": "#ffefc0", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffc65c", "emissiveIntensity": 3.5},
    ],
    "variants": [
        {"name": "pink_planter", "partColors": ["#cf767a", "#efe6d8", "#45763a", None]},
        {"name": "buff_planter", "partColors": ["#cfb58c", "#f0e7d6", "#4d7e3f", None]},
    ],
    "anchors": {"lightEmit": [0.0, 1.85, 0.0]},
    "parts": [
        box(1.36, 0.22, 1.36, 0, 0.11, 0, 1),
        box(1.22, 0.62, 1.22, 0, 0.53, 0, 0),
        box(1.36, 0.14, 1.36, 0, 0.91, 0, 1),
        sphere(0.46, -0.24, 1.22, 0.18, 2, 8),
        sphere(0.42, 0.26, 1.18, -0.18, 2, 8),
        cyl(0.06, 0.08, 0.85, 0, 1.35, 0, 1, 8),
        sphere(0.18, 0, 1.88, 0, 3, 8),
    ],
    "lod1": [box(1.3, 0.95, 1.3, 0, 0.475, 0, 0), sphere(0.48, 0, 1.25, 0, 2, 6)],
    "lod2": [box(1.3, 1.1, 1.3, 0, 0.55, 0, 0)],
    "notes": "Pink sandstone boulevard planter box with lush foliage and warm evening lantern.",
})

print("\n=== Upgrading handmade_z22 building recipes (Iteration 3) ===")

def build_compact_jaipur_building(
    rec_id, label, tags, bw, bd, h1, h2, materials, variants,
    has_awning=False, has_jharokha=False, has_domelet=False, notes=""
):
    parts = [
        box(bw, 0.40, bd, 0, 0.20, 0, 2),
        box(bw - 0.24, h1, bd - 0.24, 0, 0.40 + h1 / 2.0, 0, 0),
        box(bw - 0.24, h2, bd - 0.24, 0, 0.40 + h1 + h2 / 2.0, 0, 0),
        box(bw + 0.06, 0.22, bd + 0.06, 0, 0.40 + h1, 0, 1),
        box(bw + 0.08, 0.24, bd + 0.08, 0, 0.40 + h1 + h2, 0, 1),
    ]
    cw, cd = bw - 0.24, bd - 0.24
    y_mid = 0.40 + h1
    y_top = 0.40 + h1 + h2
    add_corner_pilasters(parts, cw, cd, 0.40, y_top, 1, 0.28)
    add_parapet_with_merlons(parts, cw, cd, y_top + 0.12, 0.62, 0, 1)

    parts.append(box(cw * 0.64, h1 * 0.68, 0.14, 0.0, 0.40 + h1 * 0.36, cd / 2.0 + 0.04, 4))
    parts.append(box(0.38, h1 * 0.88, 0.32, -cw * 0.38, 0.40 + h1 * 0.44, cd / 2.0 + 0.10, 1))
    parts.append(box(0.38, h1 * 0.88, 0.32, cw * 0.38, 0.40 + h1 * 0.44, cd / 2.0 + 0.10, 1))
    if has_awning:
        parts.append(box(cw * 0.92, 0.12, 0.72, 0.0, y_mid - 0.36, cd / 2.0 + 0.36, 3))
    else:
        parts.append(box(cw * 0.72, 0.44, 0.14, 0.0, y_mid + 0.28, cd / 2.0 + 0.12, 4))

    uy = y_mid + h2 * 0.50
    if has_jharokha:
        parts.append(box(1.55, 0.20, 0.52, 0.0, uy - 0.72, cd / 2.0 + 0.22, 1))
        parts.append(box(1.38, 1.35, 0.42, 0.0, uy, cd / 2.0 + 0.18, 0))
        parts.append(box(0.95, 0.95, 0.10, 0.0, uy + 0.05, cd / 2.0 + 0.40, 4))
        parts.append(box(1.68, 0.18, 0.62, 0.0, uy + 0.78, cd / 2.0 + 0.26, 1))
        add_window_z(parts, -cw * 0.33, uy, cd / 2.0, 1, 0.82, 1.15, 5, 1, 3, chajja=False)
        add_window_z(parts, cw * 0.33, uy, cd / 2.0, 1, 0.82, 1.15, 4, 1, 3, chajja=False)
    else:
        add_window_z(parts, -cw * 0.25, uy, cd / 2.0, 1, 1.05, 1.30, 4, 1, 3)
        add_window_z(parts, cw * 0.25, uy, cd / 2.0, 1, 1.05, 1.30, 5, 1, 3)

    add_window_z(parts, -cw * 0.24, 0.40 + h1 * 0.52, -cd / 2.0, -1, 0.92, 1.15, 5, 1, 3)
    add_window_z(parts, cw * 0.24, 0.40 + h1 * 0.52, -cd / 2.0, -1, 0.92, 1.15, 4, 1, 3)
    add_window_z(parts, -cw * 0.24, uy, -cd / 2.0, -1, 0.96, 1.22, 4, 1, 3)
    add_window_z(parts, cw * 0.24, uy, -cd / 2.0, -1, 0.96, 1.22, 5, 1, 3)

    for sgn in (-1, 1):
        add_window_x(parts, sgn * (cw / 2.0), sgn, 0.40 + h1 * 0.52, 0.0, 0.96, 1.18, 4, 1, 3)
        add_window_x(parts, sgn * (cw / 2.0), sgn, uy, -cd * 0.22, 0.88, 1.18, 5, 1, 3)
        add_window_x(parts, sgn * (cw / 2.0), sgn, uy, cd * 0.22, 0.88, 1.18, 4, 1, 3)

    if has_domelet:
        parts.append(cyl(0.62, 0.68, 0.95, 0.0, y_top + 0.62, 0.0, 1, 8))
        parts.append(sphere(0.68, 0.0, y_top + 1.25, 0.0, 1, 8))

    write_recipe({
        "id": rec_id,
        "label": label,
        "category": "handmade_z22",
        "tags": tags,
        "materials": materials,
        "variants": variants,
        "anchors": {"lightEmit": [0.0, 2.2, cd / 2.0 + 0.5]},
        "parts": parts,
        "lod1": [box(bw, 0.40, bd, 0, 0.20, 0, 2), box(cw, h1 + h2, cd, 0, 0.40 + (h1 + h2) / 2.0, 0, 0)],
        "lod2": [box(cw, h1 + h2 + 0.4, cd, 0, (h1 + h2 + 0.4) / 2.0, 0, 0)],
        "notes": notes,
    }, out_dir=OUT_Z22)


std_mats = [
    {"tex": "heritage/sandstone_pink_a", "color": "#cf767a", "roughness": 0.88, "metalness": 0.0},
    {"tex": "heritage/wall_band_jaipur_a", "color": "#efe6d8", "roughness": 0.86, "metalness": 0.0},
    {"tex": "heritage/stepwell_stone_a", "color": "#888177", "roughness": 0.92, "metalness": 0.0},
    {"tex": "heritage/wood_carved_haveli_a", "color": "#583926", "roughness": 0.82, "metalness": 0.0},
    {"color": "#ffda96", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbc5a", "emissiveIntensity": 2.4},
    {"color": "#384e60", "roughness": 0.22, "metalness": 0.15},
]

build_compact_jaipur_building(
    "handmade_z22.building.chaupar_corner_shop.a",
    "Ramganj Chaupar Corner Heritage Shop",
    ["handmade_z22", "building", "chaupar", "bazaar", "exterior", "class:hero"],
    5.2, 5.2, 3.0, 2.8, std_mats,
    [
        {"name": "jaipur_pink_corner", "partColors": ["#cf767a", "#efe6d8", "#888177", "#583926", None, None]},
        {"name": "geru_corner", "partColors": ["#c66a65", "#f1e8d8", "#827b71", "#543522", None, None]},
    ],
    has_awning=True, has_domelet=True,
    notes="Upgraded 360-deg Ramganj Chaupar corner shop with awning, warm emissive windows on all 4 facades, and rooftop cupola.",
)

build_compact_jaipur_building(
    "handmade_z22.building.haldion_jeweller_haveli.a",
    "Haldion Ka Rasta Jeweller Haveli",
    ["handmade_z22", "building", "haveli", "bazaar", "exterior", "class:hero"],
    5.0, 4.5, 3.1, 2.9, std_mats,
    [
        {"name": "johari_pink", "partColors": ["#d1757a", "#f0e7d8", "#878076", "#583926", None, None]},
        {"name": "karauli_sandstone", "partColors": ["#c46e64", "#efe4d2", "#847c72", "#523420", None, None]},
        {"name": "buff_haveli", "partColors": ["#d6b68a", "#efe6d8", "#867f75", "#5a3a26", None, None]},
    ],
    has_jharokha=True,
    notes="Upgraded 360-deg jeweller haveli with projecting jharokha, framed windows on all 4 facades, and warm night glow.",
)

build_compact_jaipur_building(
    "handmade_z22.building.mi_road_70s_block.a",
    "MI Road 1970s Commercial Block",
    ["handmade_z22", "building", "mi_road", "commercial", "exterior", "class:hero"],
    5.8, 4.6, 3.2, 3.0, std_mats,
    [
        {"name": "mi_road_cream", "partColors": ["#dcd2be", "#cf767a", "#867f75", "#3c5e74", None, None]},
        {"name": "jaipur_pink_70s", "partColors": ["#d27b80", "#f0e7d8", "#878076", "#2f5f6b", None, None]},
        {"name": "ochre_modernist", "partColors": ["#d6b282", "#efe6d6", "#847c72", "#583926", None, None]},
    ],
    has_awning=False,
    notes="Upgraded 360-deg MI Road 1970s commercial block with backlit fascia and framed windows on all 4 facades.",
)

build_compact_jaipur_building(
    "handmade_z22.building.mi_road_restaurant_block.a",
    "MI Road Heritage Restaurant & Sweet House",
    ["handmade_z22", "building", "mi_road", "commercial", "exterior", "class:hero"],
    6.0, 4.6, 3.3, 3.1, std_mats,
    [
        {"name": "mi_road_classic", "partColors": ["#d47c81", "#f2eadc", "#867f75", "#8c3a3a", None, None]},
        {"name": "ochre_terrazzo", "partColors": ["#d7b484", "#f0e7d8", "#857e74", "#3b6b4c", None, None]},
    ],
    has_awning=True, has_jharokha=True,
    notes="Upgraded 360-deg MI Road restaurant block with awning, jharokha, warm night interior glow, and 4-sided fenestration.",
)

build_compact_jaipur_building(
    "handmade_z22.building.ramganj_bazaar_bay.a",
    "Ramganj Bazaar Pink Colonnade Bay",
    ["handmade_z22", "building", "bazaar", "ramganj", "exterior", "class:hero"],
    5.2, 4.4, 2.9, 2.7, std_mats,
    [
        {"name": "jaipur_pink", "partColors": ["#d0757a", "#efe6d8", "#878076", "#3c5e74", None, None]},
        {"name": "terracotta_aged", "partColors": ["#c46c64", "#f0e6d6", "#827b71", "#c9742b", None, None]},
        {"name": "ochre_wash", "partColors": ["#d5b184", "#efe5d5", "#867f75", "#583926", None, None]},
    ],
    has_awning=True,
    notes="Upgraded 360-deg Ramganj Bazaar bay with colored awning, glowing shopfront, and windows on all 4 facades.",
)

lamp_path = OUT_Z22 / "handmade_z22.street.jaipur_heritage_lamp.a.json"
lamp = json.loads(lamp_path.read_text())
lamp["materials"][3] = {"color": "#ffefc2", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffc65c", "emissiveIntensity": 3.8}
lamp["anchors"] = {"lightEmit": [0.0, 4.46, 0.0]}
lamp_path.write_text(json.dumps(lamp, indent=2) + "\n")
print("  upgraded handmade_z22.street.jaipur_heritage_lamp.a")
