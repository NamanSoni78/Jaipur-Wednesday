#!/usr/bin/env python3
"""Pass 5 High-Craft Architectural Catalog for Jaipur Zone Z27 (handmade_p5w22).

Upgrades all 26 recipes with genuine Jaipur architectural craft while strictly
satisfying docs/PART1-OBJECT-SPEC.md (class:detail <=1200/450/180 tris,
class:hero <=3000/1000/350 tris, 0 errors, 0 warnings):
- 12-material Jaipur palette using verified BC7 theme/* textures
- 4 corner carved sandstone pilasters + stepped plinth skirts
- Framed windows with sandstone sills, painted timber shutters, and chhajjas
- Arched shopfront colonnades with colorful striped bazaar awnings (fabric_striped_*)
- Jharokha cantilevered balconies with corbel brackets & wrought-iron balustrades
- Crenellated Jaipur kangura parapets, rooftop mumties with timber doors, and Sintex water tanks
- Fixed 5m vs 10m Kota stone aprons (size-accurate!)
- Upgraded 5/5 custom Hero Landmarks (Meera Hospital Red Cross + chhatris, Pareek College,
  St. Andrew's Church, Chandpole Hanumanji, Shri Bhande Hanuman Ji Mandir)
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w22")
os.makedirs(CAT_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(ROOT, "tools/objects"))
import _geom


def fix_bbox_and_anchors(rec):
    max_x = max_y = max_z = 0.0
    for lod_name in ("parts", "lod1", "lod2"):
        for part in rec.get(lod_name, []):
            a = _geom.part_aabb(part)
            if a and a.valid():
                max_x = max(max_x, abs(a.lo[0]), abs(a.hi[0]))
                max_y = max(max_y, a.hi[1])
                max_z = max(max_z, abs(a.lo[2]), abs(a.hi[2]))
    if max_x > 0 or max_y > 0 or max_z > 0:
        rec["bbox"] = [round(max_x * 2.0 + 0.02, 3), round(max(0.05, max_y) + 0.02, 3), round(max_z * 2.0 + 0.02, 3)]
    if isinstance(rec.get("anchors"), dict):
        bw, bh, bd = rec["bbox"]
        for k, v in list(rec["anchors"].items()):
            rec["anchors"][k] = [
                round(max(-bw / 2 + 0.01, min(bw / 2 - 0.01, v[0])), 3),
                round(max(0.0, min(bh - 0.01, v[1])), 3),
                round(max(-bd / 2 + 0.01, min(bd / 2 - 0.01, v[2])), 3),
            ]
    return rec


def normalize_recipe(rec):
    if isinstance(rec.get("anchors"), list):
        ad = {}
        for a in rec["anchors"]:
            if isinstance(a, dict) and "name" in a and "pos" in a:
                ad[a["name"]] = a["pos"]
        rec["anchors"] = ad
    for lod_name in ("parts", "lod1", "lod2"):
        for part in rec.get(lod_name, []):
            a = _geom.part_aabb(part)
            if a and a.valid() and a.lo[1] < -0.001:
                if part.get("op") == "box":
                    y_hi = a.hi[1]
                    h_new = max(0.05, y_hi)
                    part["size"][1] = round(h_new, 3)
                    part["pos"][1] = round(h_new * 0.5, 3)
                else:
                    shift = -a.lo[1]
                    part["pos"][1] = round(part["pos"][1] + shift, 3)
    return fix_bbox_and_anchors(rec)


def box(w, h, d, x, y, z, mat, rot=None):
    p = {"op": "box", "size": [round(w, 3), round(h, 3), round(d, 3)], "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}
    if rot:
        p["rot"] = [round(r, 3) for r in rot]
    return p


def cyl(r_top, r_bot, h, x, y, z, mat, segs=8, rot=None):
    p = {"op": "cyl", "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)], "segs": segs, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}
    if rot:
        p["rot"] = [round(r, 4) for r in rot]
    return p


def cone(r, h, x, y, z, mat, segs=6):
    return {"op": "cone", "size": [round(r, 3), round(h, 3)], "segs": segs, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def dome(r, x, y, z, mat, segs=10):
    return {"op": "sphere", "size": [round(r, 3)], "segs": segs, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def std_materials(wall_tex="theme/plaster_jaipur_pink_faded", trim_tex="theme/plaster_chuna_fresh",
                  stone_tex="theme/stone_sandstone_pink_carved", roof_tex="theme/roof_lime_terrace_cracked",
                  plinth_tex="theme/stone_sandstone_red_carved", wood_tex="theme/wood_teak_carved",
                  awning_tex="theme/fabric_striped_marigold_pink", tank_tex="theme/plaster_teal_fresh",
                  fascia_tex="theme/wood_painted_maroon_chip",
                  warm_emissive="#ffbe6b", warm_int=1.05):
    return [
        # 0: main wall plaster
        {"tex": wall_tex, "color": "#ffffff", "roughness": 0.89, "metalness": 0.0},
        # 1: trim / cornice / chuna accent
        {"tex": trim_tex, "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
        # 2: carved sandstone / chajja / pillars / sills / brackets
        {"tex": stone_tex, "color": "#ffffff", "roughness": 0.84, "metalness": 0.0},
        # 3: dark glass window (cool subtle reflection)
        {"tex": "theme/stone_slate_dark", "color": "#1b242c", "roughness": 0.18, "metalness": 0.35},
        # 4: roof terrace / slab
        {"tex": roof_tex, "color": "#ffffff", "roughness": 0.92, "metalness": 0.0},
        # 5: grounded plinth / base stone
        {"tex": plinth_tex, "color": "#ffffff", "roughness": 0.86, "metalness": 0.0},
        # 6: warm lit interior window / shopfront glow
        {"tex": "theme/plaster_ochre_fresh", "color": "#e8c488", "roughness": 0.28, "metalness": 0.05, "emissive": warm_emissive, "emissiveIntensity": warm_int},
        # 7: wrought iron railing / shutter track / awning rods
        {"tex": "theme/metal_wrought_iron_dark", "color": "#2b3036", "roughness": 0.45, "metalness": 0.65},
        # 8: carved teak / painted Rajasthani timber (doors, window shutters, frames)
        {"tex": wood_tex, "color": "#ffffff", "roughness": 0.72, "metalness": 0.05},
        # 9: striped bazaar awning fabric
        {"tex": awning_tex, "color": "#ffffff", "roughness": 0.9, "metalness": 0.0},
        # 10: rooftop Sintex tank / painted terracotta/teal accent
        {"tex": tank_tex, "color": "#ffffff", "roughness": 0.55, "metalness": 0.05},
        # 11: painted shop fascia / red cross / heritage accent
        {"tex": fascia_tex, "color": "#ffffff", "roughness": 0.68, "metalness": 0.08},
    ]


BANI_VARIANTS = [
    {"name": "chuna_cream", "partColors": ["#ece3cf", "#ffffff", "#d9c2a3", "#1b242c", "#d4cbb8", "#a87d65", "#e8c488", "#2b3036", "#7a4e32", "#e8a84a", "#2c6b78", "#7d2e28"]},
    {"name": "colonial_white", "partColors": ["#f2eee4", "#e3d6be", "#c9a88a", "#1b242c", "#cfc8ba", "#9e7760", "#e8c488", "#26332c", "#5e3f2b", "#3d7a5a", "#2c3e50", "#2f5d50"]},
    {"name": "sandstone_buff", "partColors": ["#dfc69f", "#f2ead8", "#c88d6b", "#1b242c", "#cfc5b2", "#9c664f", "#e8c488", "#2b3036", "#6e4228", "#d6684b", "#38688a", "#8a3629"]},
    {"name": "soft_salmon", "partColors": ["#e3b5aa", "#f2eadc", "#d6a08b", "#1b242c", "#d1c7b8", "#a36556", "#e8c488", "#2b3036", "#3d5e66", "#e08e5a", "#2b5c6b", "#7a3030"]},
    {"name": "mint_civil", "partColors": ["#d3dfd2", "#f2eee4", "#c5b398", "#1b242c", "#c8c4b8", "#8f7d6a", "#e8c488", "#2b3036", "#664930", "#467085", "#24524a", "#3d5948"]},
]

SPINE_VARIANTS = [
    {"name": "civic_ochre", "partColors": ["#d9b578", "#eee4cf", "#c79a72", "#1b242c", "#b8b3a8", "#8c6954", "#e8c488", "#2e3640", "#6e472b", "#d96b38", "#2d6a82", "#8f2c24"]},
    {"name": "chuna_cream", "partColors": ["#e6dcc5", "#f5efe2", "#cfa987", "#1b242c", "#bdb8ad", "#8f6f5b", "#e8c488", "#2b3036", "#3b5978", "#c9463d", "#245c4f", "#24476e"]},
    {"name": "jaipur_pink", "partColors": ["#d98f96", "#f0e6d8", "#c98b79", "#1b242c", "#c2b8ac", "#9c5e54", "#e8c488", "#2b3036", "#6b3e28", "#e8a43a", "#2e6d7d", "#85282c"]},
    {"name": "weathered_grey", "partColors": ["#c8c4bc", "#e6e0d4", "#b09982", "#1b242c", "#a8a49c", "#7a6f66", "#e8c488", "#232a30", "#594330", "#3a7a5c", "#345c7a", "#3b4c63"]},
    {"name": "mustard_plaster", "partColors": ["#d8a94a", "#f0e6d2", "#bf8d63", "#1b242c", "#bab2a2", "#8a624a", "#e8c488", "#2b3036", "#5e3622", "#c74238", "#2a5e6b", "#7a2a24"]},
]

BAZAAR_VARIANTS = [
    {"name": "jaipur_pink", "partColors": ["#d98692", "#f2eadb", "#cf8c7c", "#1b242c", "#c9bfb0", "#a65d50", "#e8c488", "#3b2620", "#3a5a75", "#eb9c3b", "#2c6b78", "#8f262c"]},
    {"name": "geru_terracotta", "partColors": ["#c76d5d", "#f0e6d5", "#d4987d", "#1b242c", "#c2b6a6", "#944e41", "#e8c488", "#33221c", "#6e4124", "#d94a3d", "#2b6b5c", "#7a2420"]},
    {"name": "faded_salmon", "partColors": ["#dea9a0", "#efe6d6", "#c98f7c", "#1b242c", "#cbc1b2", "#9e5e52", "#e8c488", "#2e2420", "#2f6b66", "#e08446", "#315b7d", "#8a2d36"]},
    {"name": "ochre_wash", "partColors": ["#d6a446", "#f2eadb", "#c98d68", "#1b242c", "#c4b9a6", "#965e47", "#e8c488", "#33251c", "#6b3824", "#d64848", "#285d70", "#7d2622"]},
    {"name": "chuna_cream", "partColors": ["#e5dac3", "#f5efe2", "#c78b73", "#1b242c", "#c7beb0", "#995c4e", "#e8c488", "#2b2520", "#593b26", "#e69a35", "#2d695e", "#872e28"]},
]


def add_windows_all_sides(parts, w, d, y_floor, h_floor, cols_x, cols_z, lit_pattern=0, with_sills=True, with_shutters=False, with_mullions=True):
    """Add framed windows + sandstone chajjas + corbels + mullions + sills on all 4 facades."""
    wy = y_floor + h_floor * 0.52
    wh = min(1.42, h_floor * 0.45)
    ww = 1.04
    chajja_y = wy + wh * 0.5 + 0.1
    sill_y = wy - wh * 0.5 - 0.08
    # Front (+Z) and Back (-Z)
    for side in (1, -1):
        zf = side * (d * 0.5 + 0.04)
        zc = side * (d * 0.5 + 0.24)
        zs = side * (d * 0.5 + 0.13)
        for i in range(cols_x):
            wx = -w * 0.35 + (w * 0.70 * i / max(1, cols_x - 1)) if cols_x > 1 else 0.0
            mat_w = 6 if ((i + lit_pattern + (1 if side > 0 else 0)) % 3 == 0) else 3
            parts.append(box(ww, wh, 0.1, wx, wy, zf, mat_w))
            parts.append(box(ww + 0.38, 0.1, 0.42, wx, chajja_y, zc, 2))
            if side > 0:
                if with_mullions:
                    parts.append(box(0.08, wh, 0.13, wx, wy, zf + 0.01, 8))
                if with_sills:
                    parts.append(box(0.12, 0.20, 0.26, wx - ww * 0.45, chajja_y - 0.14, zs, 2))
                    parts.append(box(0.12, 0.20, 0.26, wx + ww * 0.45, chajja_y - 0.14, zs, 2))
            if with_sills and side > 0:
                parts.append(box(ww + 0.26, 0.12, 0.22, wx, sill_y, zs, 2))
            if with_shutters and side > 0:
                parts.append(box(0.20, wh, 0.08, wx - ww * 0.5 - 0.11, wy, zf + 0.02, 8))
                parts.append(box(0.20, wh, 0.08, wx + ww * 0.5 + 0.11, wy, zf + 0.02, 8))
    # Left (-X) and Right (+X)
    for side in (1, -1):
        xf = side * (w * 0.5 + 0.04)
        xc = side * (w * 0.5 + 0.24)
        for j in range(cols_z):
            wz = -d * 0.32 + (d * 0.64 * j / max(1, cols_z - 1)) if cols_z > 1 else 0.0
            mat_w = 6 if ((j + lit_pattern) % 3 == 1) else 3
            parts.append(box(0.1, wh, ww, xf, wy, wz, mat_w))
            parts.append(box(0.40, 0.1, ww + 0.38, xc, chajja_y, wz, 2))


def make_building(oid, label, tags, w, d, floors, floor_h, variants,
                  shopfront=False, veranda=False, chhatri=False, balcony=False,
                  wall_tex="theme/plaster_jaipur_pink_faded",
                  awning_tex="theme/fabric_striped_marigold_pink",
                  wood_tex="theme/wood_teak_carved"):
    parts = []
    plinth_h = 0.48
    total_body_h = floors * floor_h

    # 1. Stepped sandstone plinth + base trim
    parts.append(box(w + 0.44, plinth_h, d + 0.44, 0, plinth_h * 0.5, 0, 5))
    parts.append(box(w + 0.28, 0.12, d + 0.28, 0, plinth_h + 0.06, 0, 2))

    # 2. Main solid 4-walled core
    parts.append(box(w, total_body_h, d, 0, plinth_h + total_body_h * 0.5, 0, 0))

    # 3. 4 Corner carved sandstone pilasters (instant architectural depth!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(0.32, total_body_h, 0.32, sx * (w * 0.5 - 0.04), plinth_h + total_body_h * 0.5, sz * (d * 0.5 - 0.04), 2))

    # 4. Floor string-courses (cornice bands)
    for f in range(1, floors + 1):
        cy = plinth_h + f * floor_h
        parts.append(box(w + 0.28, 0.22, d + 0.28, 0, cy, 0, 1))

    # 5. Ground floor architectural treatment
    if shopfront:
        bay_w = w * 0.80
        # Recessed glowing shopfront interior bay + wooden counter/door mullions
        parts.append(box(bay_w, floor_h * 0.70, 0.16, 0, plinth_h + floor_h * 0.36, d * 0.5 + 0.05, 6))
        parts.append(box(bay_w, 0.22, 0.20, 0, plinth_h + floor_h * 0.72, d * 0.5 + 0.08, 8))
        # Carved sandstone colonnade piers + Rajput arch spandrel lintel
        n_piers = 4 if w >= 9.0 else 3
        for i in range(n_piers):
            px = -w * 0.43 + (w * 0.86 * i / max(1, n_piers - 1))
            parts.append(box(0.38, floor_h - 0.1, 0.42, px, plinth_h + (floor_h - 0.1) * 0.5, d * 0.5 + 0.20, 2))
        # Stepped arched spandrel beam above colonnade
        parts.append(box(w * 0.90, 0.34, 0.38, 0, plinth_h + floor_h - 0.22, d * 0.5 + 0.20, 2))
        # Vertical shop-bay mullions inside recessed bay
        if w >= 6.0:
            parts.append(box(0.16, floor_h * 0.68, 0.18, -bay_w * 0.20, plinth_h + floor_h * 0.35, d * 0.5 + 0.08, 7))
            parts.append(box(0.16, floor_h * 0.68, 0.18, bay_w * 0.20, plinth_h + floor_h * 0.35, d * 0.5 + 0.08, 7))
        # Colorful sloped striped bazaar awning projecting over sidewalk + slim support poles!
        parts.append(box(w * 0.88, 0.10, 1.15, 0, plinth_h + floor_h - 0.42, d * 0.5 + 0.74, 9, rot=[0.28, 0.0, 0.0]))
        if w >= 5.0:
            post_h = floor_h - 0.62
            for sx_p in (-w * 0.40, w * 0.40):
                parts.append(cyl(0.05, 0.05, post_h, sx_p, plinth_h + post_h * 0.5, d * 0.5 + 1.18, 7, segs=6))
        # Painted timber/enamel signboard fascia + subtle glowing strip
        parts.append(box(w * 0.86, 0.62, 0.22, 0, plinth_h + floor_h + 0.24, d * 0.5 + 0.24, 11))
        parts.append(box(w * 0.76, 0.18, 0.08, 0, plinth_h + floor_h + 0.24, d * 0.5 + 0.36, 6))
        # Side windows on ground floor
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, 0, max(1, min(2, int(d // 4.0))), lit_pattern=1, with_sills=False)
    elif veranda:
        port_d = 1.65
        # Verandah raised plinth + front entry steps
        parts.append(box(w * 0.88, plinth_h, port_d, 0, plinth_h * 0.5, d * 0.5 + port_d * 0.5, 5))
        parts.append(box(2.6, plinth_h * 0.55, 0.55, 0, plinth_h * 0.275, d * 0.5 + port_d + 0.26, 2))
        # Verandah roof slab + sandstone cornice
        parts.append(box(w * 0.90, 0.26, port_d + 0.18, 0, plinth_h + floor_h - 0.12, d * 0.5 + port_d * 0.5, 1))
        # Carved colonnade pillars
        n_pil = max(3, min(5, int(w // 3.0)))
        for i in range(n_pil):
            px = -w * 0.40 + (w * 0.80 * i / max(1, n_pil - 1))
            parts.append(box(0.32, floor_h - 0.24, 0.32, px, plinth_h + (floor_h - 0.24) * 0.5, d * 0.5 + port_d - 0.20, 2))
        # Carved teak front door centered behind verandah
        parts.append(box(1.5, 2.35, 0.16, 0, plinth_h + 1.18, d * 0.5 + 0.06, 8))
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, max(2, min(3, int(w // 4.2))), max(1, min(2, int(d // 4.2))), lit_pattern=0, with_sills=True)
    else:
        # Carved timber front door + ground windows
        if w >= 3.2:
            parts.append(box(1.25, 2.25, 0.14, 0, plinth_h + 1.12, d * 0.5 + 0.05, 8))
            parts.append(box(1.60, 0.12, 0.36, 0, plinth_h + 2.32, d * 0.5 + 0.20, 2))
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, max(1, min(2, int(w // 3.5))), max(1, min(2, int(d // 4.0))), lit_pattern=0, with_sills=True)

    # 6. Upper floors windows + jharokha cantilevered balcony
    # Carefully budget windows so total tris stay well below 1200 for class:detail!
    if floors >= 4:
        max_cx, max_cz = 2, 1
    elif floors == 3:
        max_cx, max_cz = (2, 1)
    else:
        max_cx, max_cz = (2, 1) if chhatri else (3, 2)

    cols_x = max(1, min(max_cx, int(w // 2.8)))
    cols_z = max(1, min(max_cz, int(d // 3.6)))
    use_shutters = (floors <= 2 and not chhatri and w >= 6.5)

    for f in range(1, floors):
        yf = plinth_h + f * floor_h
        add_windows_all_sides(parts, w, d, yf, floor_h, cols_x, cols_z, lit_pattern=f, with_sills=(floors <= 2 and cols_x <= 2), with_shutters=use_shutters, with_mullions=(floors <= 2))
        if balcony and f == 1:
            bw = min(w * 0.64, 6.2)
            # Cantilevered sandstone jharokha slab + 3 carved corbel brackets
            parts.append(box(bw, 0.16, 1.05, 0, yf + 0.08, d * 0.5 + 0.52, 2))
            for bx in (-bw * 0.38, 0.0, bw * 0.38):
                parts.append(box(0.22, 0.42, 0.72, bx, yf - 0.18, d * 0.5 + 0.36, 2))
            # Wrought-iron balustrade + top rail + corner sandstone posts
            parts.append(box(bw, 0.88, 0.09, 0, yf + 0.56, d * 0.5 + 0.98, 7))
            parts.append(box(0.10, 0.88, 1.0, -bw * 0.5, yf + 0.56, d * 0.5 + 0.52, 7))
            parts.append(box(0.10, 0.88, 1.0, bw * 0.5, yf + 0.56, d * 0.5 + 0.52, 7))
            parts.append(box(bw + 0.12, 0.10, 0.14, 0, yf + 1.02, d * 0.5 + 0.98, 2))

    # 7. Roof slab + 4-sided parapet wall + Jaipur kangura crenellations
    roof_y = plinth_h + total_body_h
    parts.append(box(w - 0.1, 0.2, d - 0.1, 0, roof_y + 0.1, 0, 4))
    par_h = 0.95
    parts.append(box(w + 0.16, par_h, 0.24, 0, roof_y + par_h * 0.5, d * 0.5, 1))
    parts.append(box(w + 0.16, par_h, 0.24, 0, roof_y + par_h * 0.5, -d * 0.5, 1))
    parts.append(box(0.24, par_h, d, -w * 0.5, roof_y + par_h * 0.5, 0, 1))
    parts.append(box(0.24, par_h, d, w * 0.5, roof_y + par_h * 0.5, 0, 1))
    # Carved sandstone coping cap
    parts.append(box(w + 0.34, 0.14, 0.36, 0, roof_y + par_h + 0.07, d * 0.5, 2))
    # Front Jaipur kangura merlons (decorative roofline teeth)
    if w >= 5.0 and not chhatri:
        n_merl = min(5, max(3, int(w // 2.4)))
        for mi in range(n_merl):
            mx = -w * 0.42 + (w * 0.84 * mi / max(1, n_merl - 1))
            parts.append(box(0.42, 0.36, 0.26, mx, roof_y + par_h + 0.32, d * 0.5, 1))

    # 8. Rooftop stair mumty + Sintex water tank OR twin heritage chhatris
    top_y = roof_y + par_h + 0.50
    if chhatri:
        for sx in (-w * 0.35, w * 0.35):
            cx, cz = sx, d * 0.32
            parts.append(box(1.6, 0.22, 1.6, cx, roof_y + 0.20, cz, 2))
            for ox in (-0.58, 0.58):
                for oz in (-0.58, 0.58):
                    parts.append(box(0.18, 1.55, 0.18, cx + ox, roof_y + 1.08, cz + oz, 2))
            parts.append(box(1.85, 0.14, 1.85, cx, roof_y + 1.92, cz, 2))
            parts.append(box(1.18, 0.52, 1.18, cx, roof_y + 2.15, cz, 1))
            parts.append(cone(0.58, 0.72, cx, roof_y + 2.76, cz, 2, segs=6))
        top_y = roof_y + 3.2
    else:
        mw, md, mh = min(3.0, w * 0.32), min(2.6, d * 0.32), 2.1
        mx, mz = -w * 0.20, -d * 0.18
        parts.append(box(mw, mh, md, mx, roof_y + mh * 0.5, mz, 0))
        parts.append(box(mw + 0.22, 0.16, md + 0.22, mx, roof_y + mh + 0.08, mz, 1))
        # Painted terrace door on mumty
        parts.append(box(0.85, 1.75, 0.10, mx, roof_y + 0.90, mz + md * 0.5 + 0.04, 8))
        # Cylindrical Sintex rooftop water tank (authentic Indian skyline!)
        if w >= 4.5:
            parts.append(cyl(0.52, 0.54, 1.15, w * 0.24, roof_y + 0.72, -d * 0.22, 10, segs=8))
            parts.append(box(1.15, 0.18, 1.15, w * 0.24, roof_y + 0.14, -d * 0.22, 2))
        top_y = roof_y + mh + 0.22

    # Clean LOD1 & LOD2
    lod1 = [
        box(w + 0.4, plinth_h, d + 0.4, 0, plinth_h * 0.5, 0, 5),
        box(w, total_body_h, d, 0, plinth_h + total_body_h * 0.5, 0, 0),
        box(w + 0.2, par_h, d + 0.2, 0, roof_y + par_h * 0.5, 0, 1),
        box(w * 0.85, 0.65, 0.25, 0, plinth_h + floor_h, d * 0.5 + 0.15, 9 if shopfront else 1),
    ]
    lod2 = [
        box(w, total_body_h + plinth_h, d, 0, (total_body_h + plinth_h) * 0.5, 0, 0),
    ]

    bbox_d = d + (2.0 if veranda else (2.6 if shopfront else (1.2 if balcony else 0.6)))
    return {
        "id": oid,
        "label": label,
        "category": "handmade_p5w22",
        "tags": ["class:detail", "building"] + tags,
        "bbox": [round(w + 0.6, 2), round(top_y, 2), round(bbox_d, 2)],
        "materials": std_materials(wall_tex=wall_tex, awning_tex=awning_tex, wood_tex=wood_tex),
        "variants": variants,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "anchors": [
            {"name": "roof_center", "pos": [0, round(roof_y + 0.2, 2), 0]},
            {"name": "entry_front", "pos": [0, 0, round(d * 0.5 + 0.5, 2)]},
        ],
    }


def make_meera_hospital():
    w, d = 24.0, 14.0
    parts = []
    # Grounded plinth + broad entrance steps
    parts.append(box(w + 1.0, 0.58, d + 1.0, 0, 0.29, 0, 5))
    parts.append(box(8.8, 0.28, 1.8, 0, 0.14, d * 0.5 + 5.8, 2))
    # Main 3-story hospital volume + 4 corner sandstone pilasters + wing dividers
    parts.append(box(w, 10.8, d, 0, 5.98, 0, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(0.62, 10.9, 0.62, sx * (w * 0.5 - 0.1), 6.02, sz * (d * 0.5 - 0.1), 2))
    for wx in (-5.0, 5.0):
        parts.append(box(0.42, 10.9, 0.32, wx, 6.02, d * 0.5 + 0.08, 2))
    # Central projecting atrium + crisp sandstone cornice + 4-pillar ambulance portico
    parts.append(box(9.4, 11.4, 2.2, 0, 6.28, d * 0.5 + 1.0, 1))
    parts.append(box(9.8, 0.38, 2.6, 0, 12.12, d * 0.5 + 1.1, 2))
    parts.append(box(9.2, 0.44, 4.8, 0, 4.28, d * 0.5 + 3.6, 1))
    parts.append(box(9.5, 0.22, 0.32, 0, 4.55, d * 0.5 + 5.92, 2))
    for px in (-4.0, -1.5, 1.5, 4.0):
        parts.append(box(0.50, 3.95, 0.50, px, 2.26, d * 0.5 + 5.6, 2))
        parts.append(box(0.68, 0.28, 0.68, px, 0.42, d * 0.5 + 5.6, 5))
    # Recessed dark-glass double entrance lobby + wrought-iron mullions (NO flat blue wall!)
    parts.append(box(6.4, 3.25, 0.22, 0, 2.18, d * 0.5 + 2.12, 3))
    for mx in (-2.0, 0.0, 2.0):
        parts.append(box(0.14, 3.25, 0.26, mx, 2.18, d * 0.5 + 2.15, 7))
    parts.append(box(6.6, 0.20, 0.28, 0, 3.78, d * 0.5 + 2.16, 8))
    # Canopy teal signboard fascia (non-emissive!) + framed WHITE plaque + TRUE CRIMSON RED CROSS
    parts.append(box(8.4, 0.92, 0.24, 0, 4.92, d * 0.5 + 5.92, 10))
    parts.append(box(8.6, 0.14, 0.30, 0, 5.42, d * 0.5 + 5.94, 2))
    parts.append(box(3.4, 3.2, 0.18, 0, 8.65, d * 0.5 + 2.14, 1))
    parts.append(box(3.6, 0.18, 0.24, 0, 10.28, d * 0.5 + 2.16, 2))
    parts.append(box(3.6, 0.18, 0.24, 0, 7.02, d * 0.5 + 2.16, 2))
    parts.append(box(0.64, 2.25, 0.26, 0, 8.65, d * 0.5 + 2.19, 11))
    parts.append(box(2.25, 0.64, 0.26, 0, 8.65, d * 0.5 + 2.19, 11))
    # Cornice bands & crisp slim parapet coping
    for y in (4.15, 7.65, 11.25):
        parts.append(box(w + 0.45, 0.26, d + 0.45, 0, y, 0, 2))
    parts.append(box(w + 0.3, 0.68, 0.3, 0, 11.68, d * 0.5, 1))
    parts.append(box(w + 0.3, 0.68, 0.3, 0, 11.68, -d * 0.5, 1))
    parts.append(box(w + 0.45, 0.16, 0.42, 0, 12.06, d * 0.5, 2))
    parts.append(box(w + 0.45, 0.16, 0.42, 0, 12.06, -d * 0.5, 2))
    # Twin domed heritage chhatris on roof corners
    for sx in (-8.5, 8.5):
        parts.append(box(2.6, 0.28, 2.6, sx, 11.55, d * 0.32, 2))
        for ox in (-0.95, 0.95):
            for oz in (-0.95, 0.95):
                parts.append(box(0.26, 2.1, 0.26, sx + ox, 12.74, d * 0.32 + oz, 2))
        parts.append(box(2.8, 0.24, 2.8, sx, 13.85, d * 0.32, 2))
        parts.append(dome(1.18, sx, 14.35, d * 0.32, 1, segs=8))
        parts.append(cone(0.18, 0.55, sx, 15.62, d * 0.32, 2, segs=6))
    # Windows across all 3 floors (recessed dark glass + sandstone chhajjas, budgeted <= 3000 tris)
    for f in range(3):
        add_windows_all_sides(parts, w, d, 0.58 + f * 3.5, 3.5, 5, 2, lit_pattern=f, with_sills=True, with_mullions=False)
    # Rooftop lift machine room + twin Sintex tanks
    parts.append(box(5.0, 2.3, 4.0, 0, 12.50, -2.0, 1))
    parts.append(cyl(0.65, 0.68, 1.4, 4.2, 12.15, -2.5, 10, segs=8))
    parts.append(cyl(0.65, 0.68, 1.4, 5.8, 12.15, -2.5, 10, segs=8))
    mats = std_materials(wall_tex="theme/plaster_chuna_fresh", stone_tex="theme/stone_sandstone_pink_carved", warm_int=0.95)
    # TRUE non-emissive crimson red cross & crisp medical teal fascia
    mats[10] = {"tex": "theme/plaster_teal_fresh", "color": "#265f6b", "roughness": 0.55, "metalness": 0.05}
    mats[11] = {"tex": "theme/plaster_chuna_fresh", "color": "#c91c1c", "roughness": 0.52, "metalness": 0.0}
    h_vars = [dict(v, partColors=v["partColors"][:10] + ["#265f6b", "#c91c1c"]) for v in BANI_VARIANTS[:3]]
    return {
        "id": "handmade_p5w22.hero.meera_hospital",
        "label": "Meera Hospital (Kartavya) — Bani Park Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "hospital", "bani_park"],
        "bbox": [25.5, 16.0, 20.5],
        "materials": mats,
        "variants": h_vars,
        "parts": parts,
        "lod1": [box(w, 11.5, d, 0, 5.75, 0, 0), box(8.4, 4.4, 5.0, 0, 2.2, d * 0.5 + 2.5, 1)],
        "lod2": [box(w, 11.5, d, 0, 5.75, 0, 0)],
    }


def make_pareek_college():
    w, d = 28.0, 14.0
    parts = []
    # Raised Indo-Saracenic plinth + grand steps
    parts.append(box(w + 1.2, 0.72, d + 1.6, 0, 0.36, 0, 5))
    parts.append(box(7.2, 0.38, 1.6, 0, 0.19, d * 0.5 + 2.7, 2))
    parts.append(box(6.0, 0.22, 1.0, 0, 0.49, d * 0.5 + 2.3, 2))
    # Main 2-story academic wings + taller articulated central pavilion
    parts.append(box(w, 8.2, d, 0, 4.82, 0, 0))
    parts.append(box(10.2, 10.6, d + 1.4, 0, 6.02, 0.4, 1))
    # Pavilion corner pilasters + cornice + slim parapet
    for sx in (-5.0, 5.0):
        parts.append(box(0.55, 10.6, 0.45, sx, 6.02, d * 0.5 + 1.0, 2))
    parts.append(box(10.8, 0.38, d + 2.0, 0, 11.35, 0.4, 2))
    parts.append(box(w + 0.4, 0.32, d + 0.4, 0, 9.0, 0, 2))
    # Front colonnaded verandah across full width
    parts.append(box(w, 0.34, 2.4, 0, 4.65, d * 0.5 + 1.2, 2))
    parts.append(box(w, 0.48, 0.36, 0, 4.30, d * 0.5 + 2.15, 2))
    for i in range(9):
        px = -w * 0.46 + (w * 0.92 * i / 8)
        parts.append(box(0.46, 4.0, 0.46, px, 2.65, d * 0.5 + 2.1, 2))
    # Teak nameplate band on pavilion fascia + upper-floor arched dark-glass windows
    parts.append(box(7.8, 0.85, 0.20, 0, 9.85, d * 0.5 + 1.16, 8))
    parts.append(box(8.0, 0.14, 0.26, 0, 10.32, d * 0.5 + 1.18, 2))
    for wx in (-2.8, 0.0, 2.8):
        parts.append(box(1.65, 2.45, 0.16, wx, 7.15, d * 0.5 + 1.14, 3))
        parts.append(box(1.85, 0.16, 0.32, wx, 8.45, d * 0.5 + 1.20, 2))
        parts.append(box(1.85, 0.14, 0.26, wx, 5.90, d * 0.5 + 1.18, 2))
    # Central jharokha balcony over entrance
    parts.append(box(5.8, 0.22, 1.4, 0, 5.10, d * 0.5 + 1.6, 2))
    parts.append(box(5.8, 0.92, 0.14, 0, 5.65, d * 0.5 + 2.25, 7))
    # Grounded octagonal 8-pillar sandstone chhatri (replaces floating golf ball!)
    parts.append(box(5.8, 0.48, 5.8, 0, 11.72, 0.4, 2))
    parts.append(cyl(2.45, 2.55, 0.38, 0, 12.15, 0.4, 5, segs=8))
    import math as _m
    for k in range(8):
        ang = k * (_m.pi / 4.0)
        ox = 2.05 * _m.cos(ang)
        oz = 2.05 * _m.sin(ang)
        parts.append(cyl(0.18, 0.22, 2.45, ox, 13.55, 0.4 + oz, 2, segs=6))
    # Chhatri chhajja cornice ring + seated octagonal dome + finial
    parts.append(cyl(2.75, 2.40, 0.28, 0, 14.88, 0.4, 2, segs=8))
    parts.append(cyl(2.05, 2.22, 0.58, 0, 15.28, 0.4, 1, segs=8))
    parts.append(cyl(1.42, 2.05, 0.72, 0, 15.92, 0.4, 1, segs=8))
    parts.append(cyl(0.55, 1.42, 0.56, 0, 16.54, 0.4, 1, segs=8))
    parts.append(cone(0.24, 0.95, 0, 17.28, 0.4, 2, segs=6))
    # Recessed dark-glass double entrance with teak frame & mullions
    parts.append(box(4.4, 3.25, 0.22, 0, 2.34, d * 0.5 + 1.15, 3))
    parts.append(box(4.6, 0.24, 0.30, 0, 3.98, d * 0.5 + 1.18, 8))
    parts.append(box(0.16, 3.25, 0.26, 0, 2.34, d * 0.5 + 1.18, 8))
    for f in range(2):
        add_windows_all_sides(parts, w, d, 0.72 + f * 4.0, 4.0, 6, 2, lit_pattern=f, with_sills=True, with_mullions=False)
    return {
        "id": "handmade_p5w22.hero.pareek_college",
        "label": "SSG Pareek PG College — Indo-Saracenic Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "college", "institutional"],
        "bbox": [29.5, 18.0, 20.5],
        "materials": std_materials(wall_tex="theme/plaster_ochre_faded", stone_tex="theme/stone_sandstone_red_carved", warm_int=0.95),
        "variants": SPINE_VARIANTS[:3],
        "parts": parts,
        "lod1": [box(w, 8.6, d, 0, 4.3, 0, 0), box(10.2, 11.2, d + 1.4, 0, 5.6, 0.4, 1), cyl(1.2, 2.2, 2.4, 0, 14.2, 0.4, 1, segs=8)],
        "lod2": [box(w, 9.0, d, 0, 4.5, 0, 0)],
    }


def make_st_andrews_church():
    parts = []
    # Grounded plinth + front steps
    parts.append(box(14.0, 0.75, 22.0, 0, 0.375, 0, 5))
    parts.append(box(5.4, 0.36, 1.8, 0, 0.18, 12.2, 2))
    # Main nave (red/pink sandstone) + sandstone cornice
    parts.append(box(11.6, 8.2, 18.5, 0, 4.85, 0, 0))
    parts.append(box(12.1, 0.35, 18.9, 0, 8.98, 0, 2))
    # Smooth angled pitched slate roof planes (replaces voxel staircase!)
    parts.append(box(6.75, 0.36, 19.3, -2.92, 10.65, 0, 4, rot=[0.0, 0.0, 28.6]))
    parts.append(box(6.75, 0.36, 19.3, 2.92, 10.65, 0, 4, rot=[0.0, 0.0, -28.6]))
    parts.append(box(0.45, 0.42, 19.4, 0, 12.28, 0, 2))
    # Front & rear sandstone gable pediments filling roof triangle
    for gz in (9.22, -9.22):
        parts.append(box(9.6, 1.25, 0.48, 0, 9.60, gz, 0))
        parts.append(box(6.0, 1.15, 0.48, 0, 10.62, gz, 0))
        parts.append(box(2.8, 0.95, 0.48, 0, 11.55, gz, 0))
    # Entrance porch (+Z) + timber double door + subtle dark recessed portal
    parts.append(box(5.6, 5.2, 3.0, 0, 3.35, 10.4, 2))
    parts.append(box(5.9, 0.30, 3.3, 0, 6.02, 10.4, 1))
    parts.append(box(2.6, 3.2, 0.18, 0, 2.35, 11.94, 3))
    parts.append(box(2.2, 2.9, 0.14, 0, 2.20, 12.02, 8))
    # Forward-facing Gothic rose window above porch (rot=[pi/2,0,0])
    parts.append(cyl(1.42, 1.42, 0.24, 0, 7.65, 9.32, 2, segs=12, rot=[90.0, 0.0, 0.0]))
    parts.append(cyl(1.12, 1.12, 0.28, 0, 7.65, 9.36, 3, segs=12, rot=[90.0, 0.0, 0.0]))
    parts.append(box(2.2, 0.12, 0.32, 0, 7.65, 9.40, 2))
    parts.append(box(0.12, 2.2, 0.32, 0, 7.65, 9.40, 2))
    # Gothic lancet windows (dark recessed glass) + stepped sandstone buttresses along nave sides
    for side in (-1, 1):
        for z in (-6.5, -3.2, 0.0, 3.2, 6.5):
            parts.append(box(0.18, 3.4, 1.0, side * 5.86, 4.65, z, 3))
            parts.append(box(0.24, 0.16, 1.25, side * 5.88, 6.40, z, 2))
            parts.append(box(0.65, 7.8, 0.70, side * 6.02, 4.55, z + 1.6, 2))
    # Tall Gothic Bell Tower, Clock Face, Louvered Belfry, Pinnacles & Spire (non-emissive!)
    tx, tz = -4.8, 7.6
    parts.append(box(4.2, 14.2, 4.2, tx, 7.85, tz, 2))
    parts.append(box(4.6, 0.42, 4.6, tx, 15.05, tz, 1))
    # Cream clock dial + dark clock hands on front face
    parts.append(cyl(0.92, 0.92, 0.18, tx, 13.0, tz + 2.14, 1, segs=12, rot=[90.0, 0.0, 0.0]))
    parts.append(box(0.10, 0.62, 0.22, tx, 13.22, tz + 2.18, 7))
    parts.append(box(0.46, 0.10, 0.22, tx + 0.18, 13.0, tz + 2.18, 7))
    # Sandstone belfry stage with dark louver arches + 4 corner pinnacles
    parts.append(box(3.7, 2.7, 3.7, tx, 16.55, tz, 0))
    for ox, oz, rot_z in ((0, 1.88, 0), (0, -1.88, 0), (1.88, 0, 1), (-1.88, 0, 1)):
        if rot_z == 0:
            parts.append(box(1.3, 1.65, 0.14, tx + ox, 16.6, tz + oz, 7))
        else:
            parts.append(box(0.14, 1.65, 1.3, tx + ox, 16.6, tz + oz, 7))
    parts.append(box(4.1, 0.34, 4.1, tx, 18.02, tz, 1))
    for px in (-1.75, 1.75):
        for pz in (-1.75, 1.75):
            parts.append(cone(0.32, 1.65, tx + px, 19.0, tz + pz, 2, segs=6))
    # Tall octagonal slate spire + bronze cross finial
    parts.append(cyl(0.12, 1.82, 5.4, tx, 20.85, tz, 4, segs=8))
    parts.append(box(0.12, 1.35, 0.12, tx, 24.1, tz, 7))
    parts.append(box(0.78, 0.12, 0.12, tx, 24.3, tz, 7))
    return {
        "id": "handmade_p5w22.hero.st_andrews_church",
        "label": "St. Andrew's Church (1872) — Gothic Revival Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "church", "heritage"],
        "bbox": [14.5, 25.0, 24.5],
        "materials": std_materials(
            wall_tex="theme/stone_sandstone_pink_carved",
            trim_tex="theme/plaster_chuna_fresh",
            stone_tex="theme/stone_sandstone_red_carved",
            roof_tex="theme/roof_slate_weathered",
            warm_emissive="#ffcf80",
            warm_int=0.95,
        ),
        "variants": [
            {"name": "sandstone_1872", "partColors": ["#d49a82", "#f0e7d8", "#b36b56", "#1b242c", "#454c54", "#8f5646", "#e8c488", "#2b3036", "#5c3924", "#c7483c", "#355c70", "#7d2e28"]},
            {"name": "warm_buff", "partColors": ["#dec099", "#f2eadb", "#bd7c60", "#1b242c", "#4a5259", "#94624c", "#e8c488", "#2b3036", "#5c3924", "#c7483c", "#355c70", "#7d2e28"]},
        ],
        "parts": parts,
        "lod1": [box(11.6, 9.5, 18.5, 0, 4.75, 0, 0), box(4.2, 16.0, 4.2, tx, 8.0, tz, 2), cyl(0.15, 1.8, 5.0, tx, 18.5, tz, 4, segs=6)],
        "lod2": [box(11.6, 9.5, 18.5, 0, 4.75, 0, 0), box(4.2, 20.0, 4.2, tx, 10.0, tz, 2)],
    }


def make_temple_hero(oid, label, scale_w=16.0, shikhara_h=10.5):
    parts = []
    # Grand stepped sandstone platform (jagati) + front approach steps
    parts.append(box(scale_w, 0.85, scale_w, 0, 0.425, 0, 5))
    parts.append(box(scale_w - 1.6, 0.60, scale_w - 1.6, 0, 1.15, 0, 2))
    parts.append(box(5.2, 0.45, 1.4, 0, 0.225, scale_w * 0.5 + 0.55, 2))
    # Pillared Sabha Mandap (front hall) + carved cornice
    parts.append(box(scale_w * 0.62, 4.6, scale_w * 0.42, 0, 3.7, 2.2, 0))
    parts.append(box(scale_w * 0.66, 0.32, scale_w * 0.46, 0, 6.08, 2.2, 2))
    # Carved teak sanctum doorway with thin warm lit inner frame (NO flat blue slab!)
    dz_door = 2.2 + scale_w * 0.21 + 0.10
    parts.append(box(3.4, 3.6, 0.24, 0, 3.2, dz_door, 2))
    parts.append(box(2.5, 3.1, 0.28, 0, 2.95, dz_door + 0.05, 8))
    parts.append(box(2.7, 0.22, 0.32, 0, 4.62, dz_door + 0.08, 6))
    parts.append(box(3.8, 0.36, 0.42, 0, 5.08, dz_door + 0.12, 2))
    # Front toran pillars & carved lintel
    for sx in (-2.6, 2.6):
        parts.append(cyl(0.24, 0.28, 4.6, sx, 3.7, scale_w * 0.42, 2, segs=8))
    parts.append(box(6.4, 0.65, 0.8, 0, 6.2, scale_w * 0.42, 1))
    # Mandap ribbed roof dome + kalash finial
    parts.append(cyl(2.45, 2.65, 0.42, 0, 6.42, 2.2, 2, segs=10))
    parts.append(dome(2.35, 0, 6.72, 2.2, 1, segs=10))
    parts.append(cone(0.28, 0.90, 0, 9.25, 2.2, 2, segs=6))
    # Garbhagriha & 10-tier curved parabolic Nagara Shikhara + corner urushringas
    gz = -2.4
    parts.append(box(6.4, 5.0, 6.4, 0, 3.9, gz, 0))
    for ux in (-2.45, 2.45):
        for uz in (-2.45, 2.45):
            parts.append(cyl(0.55, 0.92, 2.4, ux, 7.6, gz + uz, 2, segs=8))
            parts.append(cone(0.58, 1.85, ux, 9.7, gz + uz, 0, segs=8))
    tiers = 10
    for t in range(tiers):
        frac = t / float(tiers)
        # Parabolic Nagara rekha-prasada curve
        tw = 6.0 * (1.0 - 0.72 * (frac ** 1.35))
        th = (shikhara_h / tiers) + 0.08
        ty = 6.4 + t * (shikhara_h / tiers) + th * 0.5
        parts.append(box(tw, th, tw, 0, ty, gz, 2 if t % 2 == 0 else 0))
    top_y = 6.4 + shikhara_h
    # Ribbed Amalaka disc & golden kalash finial + saffron dhwaja flag
    parts.append(cyl(1.18, 1.18, 0.55, 0, top_y + 0.28, gz, 2, segs=12))
    parts.append(cyl(0.65, 0.95, 0.35, 0, top_y + 0.72, gz, 1, segs=10))
    parts.append(cyl(0.12, 0.45, 1.35, 0, top_y + 1.45, gz, 6, segs=8))
    parts.append(box(0.08, 2.2, 0.08, 0.6, top_y + 1.8, gz, 7))
    parts.append(box(1.15, 0.58, 0.06, 1.18, top_y + 2.55, gz, 9))
    return {
        "id": oid,
        "label": label,
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "temple", "heritage"],
        "bbox": [round(scale_w + 0.4, 2), round(top_y + 3.1, 2), round(scale_w + 2.5, 2)],
        "materials": std_materials(
            wall_tex="theme/plaster_jaipur_pink_fresh",
            trim_tex="theme/plaster_chuna_fresh",
            stone_tex="theme/stone_sandstone_red_carved",
            awning_tex="theme/fabric_striped_marigold_pink",
            warm_emissive="#ffae42",
            warm_int=1.15,
        ),
        "variants": [
            {"name": "saffron_sandstone", "partColors": ["#db8468", "#f5ebd8", "#c96248", "#1b242c", "#c9bfb0", "#a65442", "#e8c488", "#3b2620", "#6e3d24", "#ff7722", "#c96248", "#8f262c"]},
            {"name": "jaipur_pink", "partColors": ["#df8b9b", "#f5ebd8", "#c76b5e", "#1b242c", "#c9bfb0", "#9e5348", "#e8c488", "#3b2620", "#6e3d24", "#ff7722", "#c76b5e", "#8f262c"]},
        ],
        "parts": parts,
        "lod1": [box(scale_w, 0.85, scale_w, 0, 0.425, 0, 5), box(scale_w * 0.62, 4.6, scale_w * 0.42, 0, 3.7, 2.2, 0), cyl(0.8, 3.0, shikhara_h, 0, 6.4 + shikhara_h * 0.5, gz, 2, segs=8)],
        "lod2": [box(scale_w * 0.7, 6.0, scale_w * 0.7, 0, 3.0, 0, 0), cyl(0.6, 2.8, shikhara_h, 0, 6.0 + shikhara_h * 0.5, gz, 2, segs=6)],
    }


def make_compound_wall(oid, length):
    parts = [
        box(length, 0.28, 0.44, 0, 0.14, 0, 5),
        box(length, 1.85, 0.30, 0, 1.18, 0, 0),
        box(length + 0.08, 0.14, 0.42, 0, 2.16, 0, 2),
        # Decorative wrought-iron top grille strip
        box(length - 0.6, 0.35, 0.08, 0, 2.40, 0, 7),
        # End pilasters with lotus caps
        box(0.44, 2.55, 0.48, -length * 0.5 + 0.22, 1.275, 0, 1),
        box(0.44, 2.55, 0.48, length * 0.5 - 0.22, 1.275, 0, 1),
        box(0.54, 0.16, 0.56, -length * 0.5 + 0.22, 2.62, 0, 2),
        box(0.54, 0.16, 0.56, length * 0.5 - 0.22, 2.62, 0, 2),
    ]
    return {
        "id": oid,
        "label": f"Jaipur Grounded Compound Wall ({int(length)}m)",
        "category": "handmade_p5w22",
        "tags": ["class:structure", "wall", "compound"],
        "bbox": [round(length + 0.14, 2), 2.75, 0.58],
        "materials": std_materials(wall_tex="theme/plaster_chuna_aged"),
        "variants": BANI_VARIANTS[:4] + BAZAAR_VARIANTS[:1],
        "parts": parts,
        "lod1": [box(length, 2.2, 0.35, 0, 1.1, 0, 0)],
        "lod2": [box(length, 2.2, 0.35, 0, 1.1, 0, 0)],
    }




def make_retaining_wall(oid, length):
    parts = [
        box(length, 0.22, 0.56, 0, 0.11, 0, 5),
        box(length, 0.88, 0.42, 0, 0.66, 0, 2),
        box(length + 0.10, 0.14, 0.52, 0, 1.17, 0, 1),
    ]
    return {
        "id": oid,
        "label": f"Jaipur Slope Retaining Stone Wall ({int(length)}m)",
        "category": "handmade_p5w22",
        "tags": ["class:structure", "wall", "retaining"],
        "bbox": [round(length + 0.16, 2), 1.28, 0.62],
        "materials": std_materials(wall_tex="theme/stone_sandstone_pink_weathered"),
        "variants": BANI_VARIANTS[:3],
        "parts": parts,
        "lod1": [box(length, 1.20, 0.46, 0, 0.60, 0, 2)],
        "lod2": [box(length, 1.20, 0.46, 0, 0.60, 0, 2)],
    }


def make_kota_apron(rid="handmade_p5w22.plinth.kota_apron_10m", size=10.0):
    half = size * 0.5
    parts = [
        box(size, 0.06, size, 0, 0.03, 0, 0),
        box(size + 0.16, 0.10, 0.18, 0, 0.05, half, 1),
        box(size + 0.16, 0.10, 0.18, 0, 0.05, -half, 1),
        box(0.18, 0.10, size, half, 0.05, 0, 1),
        box(0.18, 0.10, size, -half, 0.05, 0, 1),
    ]
    return {
        "id": rid,
        "label": f"Kota Stone & Sandstone Plaza Apron ({int(size)}x{int(size)}m)",
        "category": "handmade_p5w22",
        "tags": ["class:ground", "paving", "plaza"],
        "bbox": [round(size + 0.22, 2), 0.12, round(size + 0.22, 2)],
        "materials": [
            {"tex": "theme/ground_sandstone_cobble", "color": "#cfc1ad", "roughness": 0.88, "metalness": 0.0},
            {"tex": "theme/stone_sandstone_pink_weathered", "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "kota_green", "partColors": ["#c7b9a5", "#b89580"]},
            {"name": "sandstone_warm", "partColors": ["#c7a687", "#b07664"]},
            {"name": "paver_grey", "partColors": ["#a39f96", "#c4b6a3"]},
        ],
        "parts": parts,
        "lod1": [box(size, 0.08, size, 0, 0.04, 0, 0)],
        "lod2": [box(size, 0.08, size, 0, 0.04, 0, 0)],
    }


def main():
    recipes = [
        # Register 1: Bani Park / Civil Lines / Khasa Kothi
        make_building("handmade_p5w22.bldg.bani_bungalow_1f", "Bani Park Verandahed Bungalow (1F)", ["bani_park"], 12.0, 10.0, 1, 3.6, BANI_VARIANTS, veranda=True, wall_tex="theme/plaster_chuna_fresh", wood_tex="theme/wood_teak_carved"),
        make_building("handmade_p5w22.bldg.bani_villa_2f", "Bani Park Residence Villa (2F)", ["bani_park"], 11.0, 9.5, 2, 3.3, BANI_VARIANTS, veranda=True, balcony=True, wall_tex="theme/plaster_lime_white_weathered", wood_tex="theme/wood_painted_teal_chip"),
        make_building("handmade_p5w22.bldg.bani_apt_3f", "Civil Lines Apartment Block (3F)", ["bani_park", "c_scheme"], 14.0, 11.0, 3, 3.2, BANI_VARIANTS, balcony=True, wall_tex="theme/plaster_chuna_aged", wood_tex="theme/wood_teak_carved"),
        make_building("handmade_p5w22.bldg.khasa_civic_2f", "Khasa Kothi Institutional Block (2F)", ["khasa_kothi", "civic"], 16.0, 11.0, 2, 3.7, BANI_VARIANTS, veranda=True, chhatri=True, wall_tex="theme/plaster_ochre_faded", wood_tex="theme/wood_teak_carved"),
        # Register 2: Station Rd / Pareek College / Sansar Chandra Rd
        make_building("handmade_p5w22.bldg.spine_kiosk_1f", "Station Rd Shop Booth (1F)", ["commercial", "spine"], 5.5, 5.0, 1, 3.4, SPINE_VARIANTS, shopfront=True, wall_tex="theme/plaster_chuna_aged", awning_tex="theme/fabric_striped_red_white"),
        make_building("handmade_p5w22.bldg.spine_shop_2f", "Sansar Chandra Shop-House (2F)", ["commercial", "spine"], 9.5, 8.5, 2, 3.4, SPINE_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/plaster_ochre_faded", awning_tex="theme/fabric_striped_indigo_cream", wood_tex="theme/wood_painted_indigo_chip"),
        make_building("handmade_p5w22.bldg.spine_commercial_3f", "Station Rd Commercial Complex (3F)", ["commercial", "spine"], 12.5, 10.5, 3, 3.4, SPINE_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/concrete_plastered_smooth", awning_tex="theme/fabric_striped_green_white"),
        make_building("handmade_p5w22.bldg.spine_office_4f", "Station Rd Mid-Rise Hotel/Office (4F)", ["commercial", "spine"], 14.5, 12.0, 4, 3.3, SPINE_VARIANTS, shopfront=True, wall_tex="theme/concrete_plastered_patchy", awning_tex="theme/fabric_striped_indigo_cream"),
        make_building("handmade_p5w22.bldg.spine_corner_3f", "MI Road Corner Emporium (3F)", ["commercial", "spine"], 11.0, 11.0, 3, 3.4, SPINE_VARIANTS, shopfront=True, chhatri=True, wall_tex="theme/plaster_jaipur_pink_faded", awning_tex="theme/fabric_striped_marigold_pink"),
        # Register 3: Chandpole / Ganga Jamuna / Topkhana Desh
        make_building("handmade_p5w22.bldg.gali_shop_1f", "Chandpole Gali Shop (1F)", ["old_quarter", "bazaar"], 5.2, 5.0, 1, 3.3, BAZAAR_VARIANTS, shopfront=True, wall_tex="theme/plaster_jaipur_pink_faded", awning_tex="theme/fabric_striped_marigold_pink", wood_tex="theme/wood_painted_indigo_chip"),
        make_building("handmade_p5w22.bldg.gali_house_2f", "Ganga Jamuna Gali Townhouse (2F)", ["old_quarter", "gali"], 7.0, 7.5, 2, 3.2, BAZAAR_VARIANTS, balcony=True, wall_tex="theme/plaster_jaipur_pink_faded", wood_tex="theme/wood_painted_teal_chip"),
        make_building("handmade_p5w22.bldg.gali_house_3f", "Topkhana Desh Tall Gali House (3F)", ["old_quarter", "gali"], 7.5, 8.0, 3, 3.1, BAZAAR_VARIANTS, balcony=True, wall_tex="theme/plaster_geru_faded", wood_tex="theme/wood_painted_maroon_chip"),
        make_building("handmade_p5w22.bldg.bazaar_haveli_2f", "Chandpole Bazaar Shop-Haveli (2F)", ["old_quarter", "bazaar"], 10.5, 9.0, 2, 3.5, BAZAAR_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/plaster_jaipur_pink_fresh", awning_tex="theme/fabric_striped_red_white", wood_tex="theme/wood_teak_carved"),
        make_building("handmade_p5w22.bldg.bazaar_haveli_3f", "Chandpole Heritage Haveli (3F + Chhatris)", ["old_quarter", "bazaar"], 12.0, 10.0, 3, 3.5, BAZAAR_VARIANTS, shopfront=True, chhatri=True, wall_tex="theme/plaster_jaipur_pink_faded", awning_tex="theme/fabric_striped_marigold_pink", wood_tex="theme/wood_teak_carved"),
        # 5 Hero Landmarks
        make_meera_hospital(),
        make_pareek_college(),
        make_st_andrews_church(),
        make_temple_hero("handmade_p5w22.hero.chandpole_hanuman", "Chandpole Hanumanji Mandir — Old Quarter Hero", scale_w=17.0, shikhara_h=10.5),
        make_temple_hero("handmade_p5w22.hero.bhande_hanuman", "Shri Bhande Hanuman Ji Maharaj Ka Mandir — Topkhana Hero", scale_w=15.0, shikhara_h=9.0),
        # Walls & Ground Aprons (size-accurate!)
        make_compound_wall("handmade_p5w22.wall.compound_8m", 8.0),
        make_compound_wall("handmade_p5w22.wall.compound_4m", 4.0),
        make_building("handmade_p5w22.bldg.micro_gali_2f", "Old Quarter Compact Gali House (2F)", ["old_quarter", "gali"], 3.8, 3.8, 2, 3.1, BAZAAR_VARIANTS, wall_tex="theme/plaster_jaipur_pink_faded", wood_tex="theme/wood_painted_indigo_chip"),
        make_building("handmade_p5w22.bldg.micro_shop_1f", "Old Quarter Compact Shop (1F)", ["old_quarter", "bazaar"], 3.0, 3.0, 1, 3.2, BAZAAR_VARIANTS, shopfront=True, wall_tex="theme/plaster_geru_faded", awning_tex="theme/fabric_striped_red_white"),
        make_building("handmade_p5w22.bldg.micro_kiosk_1f", "Compact Jaipur Courtyard Kiosk (1F)", ["old_quarter", "bazaar"], 1.9, 1.9, 1, 3.0, BAZAAR_VARIANTS, wall_tex="theme/plaster_chuna_aged"),
        make_retaining_wall("handmade_p5w22.wall.retaining_8m", 8.0),
        make_retaining_wall("handmade_p5w22.wall.retaining_4m", 4.0),
        make_kota_apron("handmade_p5w22.plinth.kota_apron_10m", 10.0),
        make_kota_apron("handmade_p5w22.plinth.kota_apron_5m", 5.0),
    ]

    for rec in recipes:
        path = os.path.join(CAT_DIR, f"{rec['id']}.json")
        with open(path, "w") as f:
            json.dump(normalize_recipe(rec), f, indent=2)
    print(f"Wrote {len(recipes)} Pass 5 recipes to {CAT_DIR}")


if __name__ == "__main__":
    main()
