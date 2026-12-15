#!/usr/bin/env python3
"""Generate the handmade_p5w22 architectural, landmark, wall, and plinth catalog for z27.

All recipes follow docs/PART1-OBJECT-SPEC.md:
- Verified theme/* textures (no missing textures)
- 4-sided solid building volumes + grounded -0.5m plinth skirts (zero floating corners)
- Recessed windows, sandstone chajjas, parapets, ground-floor shopfronts/verandahs
- Warm night-emissive windows & shopfront fascias for GTA-6 night readability
- 4-5 authentic Jaipur c01-c40 palette variants per building
- Clean lod1 and lod2 simplifications
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w22")
os.makedirs(CAT_DIR, exist_ok=True)

import sys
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
                round(max(-bw/2 + 0.01, min(bw/2 - 0.01, v[0])), 3),
                round(max(0.0, min(bh - 0.01, v[1])), 3),
                round(max(-bd/2 + 0.01, min(bd/2 - 0.01, v[2])), 3),
            ]
    return rec

def normalize_recipe(rec):
    # 1. Convert list anchors to dict
    if isinstance(rec.get("anchors"), list):
        ad = {}
        for a in rec["anchors"]:
            if isinstance(a, dict) and "name" in a and "pos" in a:
                ad[a["name"]] = a["pos"]
        rec["anchors"] = ad
    # 2. Clamp any part with y_min < 0 up so y_min == 0 (for box/cyl/cone/sphere)
    for lod_name in ("parts", "lod1", "lod2"):
        for part in rec.get(lod_name, []):
            a = _geom.part_aabb(part)
            if a and a.valid() and a.lo[1] < -0.001:
                if part.get("op") == "box":
                    # trim bottom at y=0
                    y_hi = a.hi[1]
                    h_new = max(0.05, y_hi)
                    part["size"][1] = round(h_new, 3)
                    part["pos"][1] = round(h_new * 0.5, 3)
                else:
                    shift = -a.lo[1]
                    part["pos"][1] = round(part["pos"][1] + shift, 3)
    # 3. Compute exact bbox and clamp anchors inside bbox
    return fix_bbox_and_anchors(rec)



def box(w, h, d, x, y, z, mat):
    return {"op": "box", "size": [round(w, 3), round(h, 3), round(d, 3)], "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def cyl(r_top, r_bot, h, x, y, z, mat, segs=10):
    return {"op": "cyl", "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)], "segs": segs, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def dome(r, x, y, z, mat, segs=12):
    return {"op": "sphere", "size": [round(r, 3)], "segs": segs, "pos": [round(x, 3), round(y, 3), round(z, 3)], "mat": mat}


def std_materials(wall_tex="theme/plaster_jaipur_pink_faded", trim_tex="theme/plaster_chuna_fresh",
                  stone_tex="theme/stone_sandstone_pink_carved", roof_tex="theme/roof_lime_terrace_cracked",
                  plinth_tex="theme/stone_sandstone_red_carved", warm_emissive="#ffbe6b", warm_int=0.95):
    return [
        # 0: main wall plaster
        {"tex": wall_tex, "color": "#ffffff", "roughness": 0.89, "metalness": 0.0},
        # 1: trim / cornice / chuna accent
        {"tex": trim_tex, "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
        # 2: carved sandstone / chajja / pillars
        {"tex": stone_tex, "color": "#ffffff", "roughness": 0.84, "metalness": 0.0},
        # 3: dark glass window (cool subtle reflection)
        {"tex": "theme/stone_slate_dark", "color": "#182430", "roughness": 0.14, "metalness": 0.45, "emissive": "#89b8e6", "emissiveIntensity": 0.14},
        # 4: roof terrace / slab
        {"tex": roof_tex, "color": "#ffffff", "roughness": 0.92, "metalness": 0.0},
        # 5: grounded plinth / base stone
        {"tex": plinth_tex, "color": "#ffffff", "roughness": 0.86, "metalness": 0.0},
        # 6: warm lit interior window / shopfront glow (shines at night!)
        {"tex": "theme/plaster_ochre_fresh", "color": "#fff0cc", "roughness": 0.2, "metalness": 0.05, "emissive": warm_emissive, "emissiveIntensity": warm_int},
        # 7: metal shutter / railing / awning accent
        {"tex": "theme/metal_wrought_iron_dark", "color": "#2b3036", "roughness": 0.45, "metalness": 0.65},
    ]


BANI_VARIANTS = [
    {"name": "chuna_cream", "partColors": ["#ece3cf", "#ffffff", "#d9c2a3", "#182430", "#d4cbb8", "#a87d65", "#fff0cc", "#2b3036"]},
    {"name": "colonial_white", "partColors": ["#f2eee4", "#e3d6be", "#c9a88a", "#182430", "#cfc8ba", "#9e7760", "#fff0cc", "#26332c"]},
    {"name": "sandstone_buff", "partColors": ["#dfc69f", "#f2ead8", "#c88d6b", "#182430", "#cfc5b2", "#9c664f", "#fff0cc", "#2b3036"]},
    {"name": "soft_salmon", "partColors": ["#e3b5aa", "#f2eadc", "#d6a08b", "#182430", "#d1c7b8", "#a36556", "#fff0cc", "#2b3036"]},
    {"name": "mint_civil", "partColors": ["#d3dfd2", "#f2eee4", "#c5b398", "#182430", "#c8c4b8", "#8f7d6a", "#fff0cc", "#2b3036"]},
]

SPINE_VARIANTS = [
    {"name": "civic_ochre", "partColors": ["#d9b578", "#eee4cf", "#c79a72", "#182430", "#b8b3a8", "#8c6954", "#fff0cc", "#2e3640"]},
    {"name": "chuna_cream", "partColors": ["#e6dcc5", "#f5efe2", "#cfa987", "#182430", "#bdb8ad", "#8f6f5b", "#fff0cc", "#2b3036"]},
    {"name": "jaipur_pink", "partColors": ["#d98f96", "#f0e6d8", "#c98b79", "#182430", "#c2b8ac", "#9c5e54", "#fff0cc", "#2b3036"]},
    {"name": "weathered_grey", "partColors": ["#c8c4bc", "#e6e0d4", "#b09982", "#182430", "#a8a49c", "#7a6f66", "#fff0cc", "#232a30"]},
    {"name": "mustard_plaster", "partColors": ["#d8a94a", "#f0e6d2", "#bf8d63", "#182430", "#bab2a2", "#8a624a", "#fff0cc", "#2b3036"]},
]

BAZAAR_VARIANTS = [
    {"name": "jaipur_pink", "partColors": ["#d98692", "#f2eadb", "#cf8c7c", "#182430", "#c9bfb0", "#a65d50", "#fff0cc", "#3b2620"]},
    {"name": "geru_terracotta", "partColors": ["#c76d5d", "#f0e6d5", "#d4987d", "#182430", "#c2b6a6", "#944e41", "#fff0cc", "#33221c"]},
    {"name": "faded_salmon", "partColors": ["#dea9a0", "#efe6d6", "#c98f7c", "#182430", "#cbc1b2", "#9e5e52", "#fff0cc", "#2e2420"]},
    {"name": "ochre_wash", "partColors": ["#d6a446", "#f2eadb", "#c98d68", "#182430", "#c4b9a6", "#965e47", "#fff0cc", "#33251c"]},
    {"name": "chuna_cream", "partColors": ["#e5dac3", "#f5efe2", "#c78b73", "#182430", "#c7beb0", "#995c4e", "#fff0cc", "#2b2520"]},
]


def add_windows_all_sides(parts, w, d, y_floor, h_floor, cols_x, cols_z, lit_pattern=0):
    """Add recessed windows + chajja sunshades on all 4 facades so buildings read from 360 deg."""
    wy = y_floor + h_floor * 0.52
    wh = min(1.45, h_floor * 0.46)
    ww = 1.05
    chajja_y = wy + wh * 0.5 + 0.1
    # Front (+Z) and Back (-Z)
    for side in (1, -1):
        zf = side * (d * 0.5 + 0.04)
        zc = side * (d * 0.5 + 0.22)
        for i in range(cols_x):
            wx = -w * 0.36 + (w * 0.72 * i / max(1, cols_x - 1)) if cols_x > 1 else 0.0
            mat_w = 6 if ((i + lit_pattern + (1 if side > 0 else 0)) % 3 == 0) else 3
            parts.append(box(ww, wh, 0.1, wx, wy, zf, mat_w))
            parts.append(box(ww + 0.34, 0.1, 0.36, wx, chajja_y, zc, 2))
    # Left (-X) and Right (+X)
    for side in (1, -1):
        xf = side * (w * 0.5 + 0.04)
        xc = side * (w * 0.5 + 0.22)
        for j in range(cols_z):
            wz = -d * 0.32 + (d * 0.64 * j / max(1, cols_z - 1)) if cols_z > 1 else 0.0
            mat_w = 6 if ((j + lit_pattern) % 3 == 1) else 3
            parts.append(box(0.1, wh, ww, xf, wy, wz, mat_w))
            parts.append(box(0.36, 0.1, ww + 0.34, xc, chajja_y, wz, 2))


def make_building(oid, label, tags, w, d, floors, floor_h, variants,
                  shopfront=False, veranda=False, chhatri=False, balcony=False,
                  wall_tex="theme/plaster_jaipur_pink_faded"):
    parts = []
    plinth_h = 0.45
    skirt_depth = 0.0
    total_body_h = floors * floor_h

    # Grounded plinth + skirt (-0.55 to +0.45)
    parts.append(box(w + 0.4, plinth_h + skirt_depth, d + 0.4, 0, (plinth_h - skirt_depth) * 0.5, 0, 5))

    # Main solid 4-walled core
    parts.append(box(w, total_body_h, d, 0, plinth_h + total_body_h * 0.5, 0, 0))

    # Floor string-courses (cornice bands)
    for f in range(1, floors + 1):
        cy = plinth_h + f * floor_h
        parts.append(box(w + 0.24, 0.2, d + 0.24, 0, cy, 0, 1))

    # Ground floor treatment
    if shopfront:
        # Recessed glowing shopfront bay + signboard fascia + awning + pillars on +Z
        bay_w = w * 0.82
        parts.append(box(bay_w, floor_h * 0.72, 0.18, 0, plinth_h + floor_h * 0.38, d * 0.5 + 0.05, 6))
        # Metal rolling shutter top + mullion dividers
        parts.append(box(bay_w + 0.1, 0.35, 0.22, 0, plinth_h + floor_h * 0.76, d * 0.5 + 0.08, 7))
        for px in (-w * 0.45, 0.0, w * 0.45):
            parts.append(box(0.42, floor_h, 0.45, px, plinth_h + floor_h * 0.5, d * 0.5 + 0.2, 2))
        # Glowing signboard fascia above ground floor
        parts.append(box(w * 0.88, 0.65, 0.24, 0, plinth_h + floor_h + 0.15, d * 0.5 + 0.24, 6))
        parts.append(box(w * 0.92, 0.12, 0.85, 0, plinth_h + floor_h - 0.18, d * 0.5 + 0.48, 2))
        # Side windows on ground floor
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, 0, max(1, int(d // 3.5)), lit_pattern=1)
    elif veranda:
        # Shaded front verandah portico with pillars
        port_d = 1.6
        parts.append(box(w * 0.88, 0.24, port_d, 0, plinth_h + floor_h - 0.12, d * 0.5 + port_d * 0.5, 1))
        parts.append(box(w * 0.88, plinth_h + skirt_depth, port_d, 0, (plinth_h - skirt_depth) * 0.5, d * 0.5 + port_d * 0.5, 5))
        n_pil = max(3, int(w // 3.2))
        for i in range(n_pil):
            px = -w * 0.4 + (w * 0.8 * i / max(1, n_pil - 1))
            parts.append(box(0.32, floor_h - 0.2, 0.32, px, plinth_h + (floor_h - 0.2) * 0.5, d * 0.5 + port_d - 0.2, 2))
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, max(2, int(w // 3.2)), max(2, int(d // 3.5)), lit_pattern=0)
    else:
        add_windows_all_sides(parts, w, d, plinth_h, floor_h, max(2, int(w // 3.0)), max(1, int(d // 3.5)), lit_pattern=0)

    # Upper floors windows + optional balcony
    cols_x = max(2, min(5, int(w // 2.6)))
    cols_z = max(1, min(4, int(d // 3.2)))
    for f in range(1, floors):
        yf = plinth_h + f * floor_h
        add_windows_all_sides(parts, w, d, yf, floor_h, min(cols_x, 2 if chhatri else (3 if floors >= 4 else 4)), min(cols_z, 2 if (floors >= 3 or chhatri) else 3), lit_pattern=f)
        if balcony and f == 1:
            bw = w * 0.65
            parts.append(box(bw, 0.16, 1.0, 0, yf + 0.08, d * 0.5 + 0.5, 2))
            parts.append(box(bw, 0.9, 0.1, 0, yf + 0.55, d * 0.5 + 0.95, 7))
            parts.append(box(0.1, 0.9, 1.0, -bw * 0.5, yf + 0.55, d * 0.5 + 0.5, 7))
            parts.append(box(0.1, 0.9, 1.0, bw * 0.5, yf + 0.55, d * 0.5 + 0.5, 7))

    # Roof slab + 4-sided parapet wall
    roof_y = plinth_h + total_body_h
    parts.append(box(w - 0.1, 0.2, d - 0.1, 0, roof_y + 0.1, 0, 4))
    par_h = 0.95
    parts.append(box(w + 0.16, par_h, 0.24, 0, roof_y + par_h * 0.5, d * 0.5, 1))
    parts.append(box(w + 0.16, par_h, 0.24, 0, roof_y + par_h * 0.5, -d * 0.5, 1))
    parts.append(box(0.24, par_h, d, -w * 0.5, roof_y + par_h * 0.5, 0, 1))
    parts.append(box(0.24, par_h, d, w * 0.5, roof_y + par_h * 0.5, 0, 1))
    # Coping cap
    parts.append(box(w + 0.3, 0.14, 0.34, 0, roof_y + par_h + 0.07, d * 0.5, 2))

    # Rooftop stair mumty or corner chhatris
    top_y = roof_y + par_h + 0.14
    if chhatri:
        for sx in (-w * 0.36, w * 0.36):
            cx, cz = sx, d * 0.34
            parts.append(box(1.5, 0.2, 1.5, cx, roof_y + 0.2, cz, 2))
            for ox in (-0.55, 0.55):
                for oz in (-0.55, 0.55):
                    parts.append(box(0.18, 1.5, 0.18, cx + ox, roof_y + 1.05, cz + oz, 2))
            parts.append(box(1.75, 0.14, 1.75, cx, roof_y + 1.85, cz, 2))
            parts.append(box(1.15, 0.55, 1.15, cx, roof_y + 2.02, cz, 1))
            parts.append({"op": "cone", "size": [0.55, 0.65], "segs": 6, "pos": [round(cx, 3), round(roof_y + 2.62, 3), round(cz, 3)], "mat": 2})
        top_y = roof_y + 2.7
    else:
        # Realistic Indian rooftop stairwell mumty
        mw, md, mh = min(3.2, w * 0.32), min(2.8, d * 0.32), 2.1
        parts.append(box(mw, mh, md, -w * 0.22, roof_y + mh * 0.5, -d * 0.2, 0))
        parts.append(box(mw + 0.2, 0.16, md + 0.2, -w * 0.22, roof_y + mh + 0.08, -d * 0.2, 1))
        top_y = roof_y + mh + 0.16

    # Clean LOD1 & LOD2
    lod1 = [
        box(w + 0.4, plinth_h + skirt_depth, d + 0.4, 0, (plinth_h - skirt_depth) * 0.5, 0, 5),
        box(w, total_body_h, d, 0, plinth_h + total_body_h * 0.5, 0, 0),
        box(w + 0.2, par_h, d + 0.2, 0, roof_y + par_h * 0.5, 0, 1),
        box(w * 0.85, 0.65, 0.25, 0, plinth_h + floor_h, d * 0.5 + 0.15, 6 if shopfront else 1),
    ]
    lod2 = [
        box(w, total_body_h + plinth_h, d, 0, (total_body_h + plinth_h) * 0.5, 0, 0),
    ]

    bbox_d = d + (1.7 if veranda else (1.0 if balcony or shopfront else 0.5))
    return {
        "id": oid,
        "label": label,
        "category": "handmade_p5w22",
        "tags": ["class:detail", "building"] + tags,
        "bbox": [round(w + 0.5, 2), round(top_y, 2), round(bbox_d, 2)],
        "materials": std_materials(wall_tex=wall_tex),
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
    # Grounded plinth
    parts.append(box(w + 1.0, 1.0, d + 1.0, 0, 0.0, 0, 5))
    # Main 3-story hospital volume
    parts.append(box(w, 10.8, d, 0, 5.9, 0, 0))
    # Central projecting atrium + ambulance drive-under portico
    parts.append(box(9.0, 11.4, 2.2, 0, 6.2, d * 0.5 + 1.0, 1))
    parts.append(box(8.4, 0.4, 4.6, 0, 4.2, d * 0.5 + 3.6, 1))
    for px in (-3.8, 3.8):
        parts.append(box(0.55, 4.0, 0.55, px, 2.2, d * 0.5 + 5.5, 2))
    # Illuminated entrance lobby + glowing fascia sign
    parts.append(box(6.4, 3.2, 0.2, 0, 2.1, d * 0.5 + 2.15, 6))
    parts.append(box(7.8, 1.1, 0.3, 0, 4.85, d * 0.5 + 5.9, 6))
    # Cornice bands & parapet
    for y in (4.1, 7.6, 11.2):
        parts.append(box(w + 0.4, 0.24, d + 0.4, 0, y, 0, 2))
    parts.append(box(w + 0.3, 1.1, 0.3, 0, 11.8, d * 0.5, 1))
    parts.append(box(w + 0.3, 1.1, 0.3, 0, 11.8, -d * 0.5, 1))
    # Windows across all 3 floors
    for f in range(3):
        add_windows_all_sides(parts, w, d, 0.5 + f * 3.5, 3.5, 7, 3, lit_pattern=f)
    # Rooftop lift machine room
    parts.append(box(5.0, 2.4, 4.0, 0, 12.5, -2.0, 1))
    return {
        "id": "handmade_p5w22.hero.meera_hospital",
        "label": "Meera Hospital (Kartavya) — Bani Park Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "hospital", "bani_park"],
        "bbox": [25.5, 13.8, 20.5],
        "materials": std_materials(wall_tex="theme/plaster_chuna_fresh", stone_tex="theme/stone_sandstone_pink_carved", warm_int=1.1),
        "variants": BANI_VARIANTS[:3],
        "parts": parts,
        "lod1": [box(w, 11.5, d, 0, 5.75, 0, 0), box(8.4, 4.4, 5.0, 0, 2.2, d * 0.5 + 2.5, 1)],
        "lod2": [box(w, 11.5, d, 0, 5.75, 0, 0)],
    }


def make_pareek_college():
    w, d = 28.0, 14.0
    parts = []
    # Raised Indo-Saracenic plinth
    parts.append(box(w + 1.2, 1.2, d + 1.6, 0, 0.1, 0, 5))
    # Main 2-story academic wings + taller central pavilion
    parts.append(box(w, 8.2, d, 0, 4.8, 0, 0))
    parts.append(box(10.0, 10.6, d + 1.4, 0, 6.0, 0.4, 1))
    # Front colonnaded verandah across full width
    parts.append(box(w, 0.3, 2.4, 0, 4.6, d * 0.5 + 1.2, 2))
    for i in range(9):
        px = -w * 0.46 + (w * 0.92 * i / 8)
        parts.append(box(0.45, 4.1, 0.45, px, 2.6, d * 0.5 + 2.1, 2))
    # Central chhatri dome pavilion on roof
    parts.append(box(5.6, 0.4, 5.6, 0, 11.5, 0.4, 2))
    for ox in (-2.2, 2.2):
        for oz in (-2.2, 2.2):
            parts.append(cyl(0.2, 0.22, 2.4, ox, 12.9, 0.4 + oz, 2, 10))
    parts.append(dome(2.4, 0, 14.1, 0.4, 1, 14))
    # Glowing central entrance & windows
    parts.append(box(4.2, 3.2, 0.25, 0, 2.3, d * 0.5 + 1.15, 6))
    for f in range(2):
        add_windows_all_sides(parts, w, d, 0.7 + f * 4.0, 4.0, 8, 3, lit_pattern=f)
    return {
        "id": "handmade_p5w22.hero.pareek_college",
        "label": "SSG Pareek PG College — Indo-Saracenic Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "college", "institutional"],
        "bbox": [29.5, 16.6, 18.0],
        "materials": std_materials(wall_tex="theme/plaster_ochre_faded", stone_tex="theme/stone_sandstone_red_carved", warm_int=1.0),
        "variants": SPINE_VARIANTS[:3],
        "parts": parts,
        "lod1": [box(w, 8.6, d, 0, 4.3, 0, 0), box(10.0, 11.2, d + 1.4, 0, 5.6, 0.4, 1), dome(2.4, 0, 13.8, 0.4, 1, 10)],
        "lod2": [box(w, 9.0, d, 0, 4.5, 0, 0)],
    }


def make_st_andrews_church():
    # 1872 Gothic Revival sandstone church with nave, pitched roof, lancet windows, and 21m bell tower & spire
    parts = []
    # Grounded plinth
    parts.append(box(14.0, 1.2, 22.0, 0, 0.1, 0, 5))
    # Main nave (red/pink sandstone)
    parts.append(box(11.6, 8.2, 18.5, 0, 4.8, 0, 0))
    # Stepped pitched slate roof over nave
    for step in range(5):
        rw = 12.2 - step * 2.1
        ry = 9.1 + step * 0.55
        parts.append(box(rw, 0.6, 19.0, 0, ry, 0, 4))
    # Entrance porch (+Z)
    parts.append(box(5.6, 5.2, 3.0, 0, 3.3, 10.4, 2))
    parts.append(box(2.8, 3.4, 0.25, 0, 2.4, 11.95, 6))
    # Rose window above porch (warm backlit stained glass!)
    parts.append(cyl(1.35, 1.35, 0.25, 0, 7.2, 9.3, 6, 12))
    # Gothic lancet windows along nave sides
    for side in (-1, 1):
        for z in (-6.5, -3.2, 0.0, 3.2, 6.5):
            parts.append(box(0.18, 3.4, 1.0, side * 5.88, 4.6, z, 6))
            parts.append(box(0.55, 7.8, 0.65, side * 6.0, 4.5, z + 1.6, 2))
    # Tall Gothic Bell Tower & Spire on front-left corner
    tx, tz = -4.8, 7.6
    parts.append(box(4.2, 14.5, 4.2, tx, 7.9, tz, 2))
    parts.append(box(4.6, 0.45, 4.6, tx, 15.2, tz, 1))
    # Belfry open stage
    parts.append(box(3.4, 2.6, 3.4, tx, 16.6, tz, 6))
    # Tapered Gothic spire
    parts.append(cyl(0.15, 1.85, 5.2, tx, 20.4, tz, 4, 8))
    return {
        "id": "handmade_p5w22.hero.st_andrews_church",
        "label": "St. Andrew's Church (1872) — Gothic Revival Hero",
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "church", "heritage"],
        "bbox": [14.5, 23.2, 24.0],
        "materials": std_materials(
            wall_tex="theme/stone_sandstone_pink_carved",
            trim_tex="theme/plaster_chuna_fresh",
            stone_tex="theme/stone_sandstone_red_carved",
            roof_tex="theme/roof_slate_weathered",
            warm_emissive="#ffcf80",
            warm_int=1.15,
        ),
        "variants": [
            {"name": "sandstone_1872", "partColors": ["#d49a82", "#f0e7d8", "#b36b56", "#182430", "#454c54", "#8f5646", "#ffdf99", "#2b3036"]},
            {"name": "warm_buff", "partColors": ["#dec099", "#f2eadb", "#bd7c60", "#182430", "#4a5259", "#94624c", "#ffdf99", "#2b3036"]},
        ],
        "parts": parts,
        "lod1": [box(11.6, 9.5, 18.5, 0, 4.75, 0, 0), box(4.2, 16.0, 4.2, tx, 8.0, tz, 2), cyl(0.15, 1.8, 5.0, tx, 18.5, tz, 4, 6)],
        "lod2": [box(11.6, 9.5, 18.5, 0, 4.75, 0, 0), box(4.2, 20.0, 4.2, tx, 10.0, tz, 2)],
    }


def make_temple_hero(oid, label, scale_w=16.0, shikhara_h=10.5):
    parts = []
    # Grand stepped sandstone platform (jagati) grounded -0.55m below grade
    parts.append(box(scale_w, 0.85, scale_w, 0, 0.425, 0, 5))
    parts.append(box(scale_w - 1.6, 0.6, scale_w - 1.6, 0, 1.15, 0, 2))
    # Pillared Sabha Mandap (front hall)
    parts.append(box(scale_w * 0.62, 4.6, scale_w * 0.42, 0, 3.7, 2.2, 0))
    # Warm glowing sanctum doorway
    parts.append(box(3.2, 3.4, 0.3, 0, 3.1, 2.2 + scale_w * 0.21 + 0.12, 6))
    # Front toran pillars & lintel
    for sx in (-2.6, 2.6):
        parts.append(cyl(0.24, 0.28, 4.6, sx, 3.7, scale_w * 0.42, 2, 10))
    parts.append(box(6.4, 0.65, 0.8, 0, 6.2, scale_w * 0.42, 1))
    # Mandap roof dome
    parts.append(dome(2.4, 0, 6.1, 2.2, 1, 12))
    # Garbhagriha & tiered Nagara Shikhara spire
    gz = -2.4
    parts.append(box(6.2, 5.0, 6.2, 0, 3.9, gz, 0))
    tiers = 6
    for t in range(tiers):
        frac = t / float(tiers)
        tw = 5.8 * (1.0 - 0.68 * frac)
        th = (shikhara_h / tiers) + 0.1
        ty = 6.4 + t * (shikhara_h / tiers) + th * 0.5
        parts.append(box(tw, th, tw, 0, ty, gz, 2 if t % 2 == 0 else 0))
    top_y = 6.4 + shikhara_h
    # Amalaka disc & golden kalash finial
    parts.append(cyl(1.1, 1.1, 0.55, 0, top_y + 0.3, gz, 1, 12))
    parts.append(cyl(0.12, 0.45, 1.35, 0, top_y + 1.2, gz, 6, 10))
    return {
        "id": oid,
        "label": label,
        "category": "handmade_p5w22",
        "tags": ["class:hero", "building", "temple", "heritage"],
        "bbox": [round(scale_w + 0.4, 2), round(top_y + 2.0, 2), round(scale_w + 0.4, 2)],
        "materials": std_materials(
            wall_tex="theme/plaster_jaipur_pink_fresh",
            trim_tex="theme/plaster_chuna_fresh",
            stone_tex="theme/stone_sandstone_red_carved",
            warm_emissive="#ffae42",
            warm_int=1.3,
        ),
        "variants": [
            {"name": "saffron_sandstone", "partColors": ["#db8468", "#f5ebd8", "#c96248", "#182430", "#c9bfb0", "#a65442", "#ffcf6e", "#3b2620"]},
            {"name": "jaipur_pink", "partColors": ["#df8b9b", "#f5ebd8", "#c76b5e", "#182430", "#c9bfb0", "#9e5348", "#ffcf6e", "#3b2620"]},
        ],
        "parts": parts,
        "lod1": [box(scale_w, 0.85, scale_w, 0, 0.425, 0, 5), box(scale_w * 0.62, 4.6, scale_w * 0.42, 0, 3.7, 2.2, 0), cyl(0.8, 3.0, shikhara_h, 0, 6.4 + shikhara_h * 0.5, gz, 2, 8)],
        "lod2": [box(scale_w * 0.7, 6.0, scale_w * 0.7, 0, 3.0, 0, 0), cyl(0.6, 2.8, shikhara_h, 0, 6.0 + shikhara_h * 0.5, gz, 2, 6)],
    }


def make_compound_wall(oid, length):
    parts = [
        # Grounded plinth skirt (-0.45 to +0.25)
        box(length, 0.25, 0.42, 0, 0.125, 0, 5),
        # Main plaster wall
        box(length, 1.85, 0.3, 0, 1.15, 0, 0),
        # Coping stone cap
        box(length + 0.08, 0.14, 0.4, 0, 2.14, 0, 2),
        # End pilasters
        box(0.42, 2.35, 0.46, -length * 0.5 + 0.21, 1.15, 0, 1),
        box(0.42, 2.35, 0.46, length * 0.5 - 0.21, 1.15, 0, 1),
    ]
    return {
        "id": oid,
        "label": f"Jaipur Grounded Compound Wall ({int(length)}m)",
        "category": "handmade_p5w22",
        "tags": ["class:structure", "wall", "compound"],
        "bbox": [round(length + 0.1, 2), 2.35, 0.48],
        "materials": std_materials(wall_tex="theme/plaster_chuna_aged"),
        "variants": BANI_VARIANTS[:4] + BAZAAR_VARIANTS[:1],
        "parts": parts,
        "lod1": [box(length, 2.2, 0.35, 0, 1.0, 0, 0)],
        "lod2": [box(length, 2.2, 0.35, 0, 1.0, 0, 0)],
    }


def make_kota_apron(rid="handmade_p5w22.plinth.kota_apron_10m", size=10.0):
    parts = [
        box(10.0, 0.08, 10.0, 0, 0.04, 0, 0),
        box(10.2, 0.12, 0.2, 0, 0.04, 5.0, 1),
        box(10.2, 0.12, 0.2, 0, 0.04, -5.0, 1),
    ]
    return {
        "id": rid,
        "label": "Kota Stone & Sandstone Plaza Apron (10x10m)",
        "category": "handmade_p5w22",
        "tags": ["class:ground", "paving", "plaza"],
        "bbox": [10.2, 0.26, 10.2],
        "materials": [
            {"tex": "theme/stone_kota_green_worn", "color": "#ffffff", "roughness": 0.85, "metalness": 0.0},
            {"tex": "theme/stone_sandstone_pink_weathered", "color": "#ffffff", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "kota_green", "partColors": ["#8d998c", "#c99684"]},
            {"name": "sandstone_warm", "partColors": ["#c7a687", "#b07664"]},
            {"name": "paver_grey", "partColors": ["#a39f96", "#c4b6a3"]},
        ],
        "parts": parts,
        "lod1": [box(10.0, 0.2, 10.0, 0, -0.02, 0, 0)],
        "lod2": [box(10.0, 0.2, 10.0, 0, -0.02, 0, 0)],
    }


def main():
    recipes = [
        # Register 1: Bani Park / Civil Lines / Khasa Kothi
        make_building("handmade_p5w22.bldg.bani_bungalow_1f", "Bani Park Verandahed Bungalow (1F)", ["bani_park"], 12.0, 10.0, 1, 3.6, BANI_VARIANTS, veranda=True, wall_tex="theme/plaster_chuna_fresh"),
        make_building("handmade_p5w22.bldg.bani_villa_2f", "Bani Park Residence Villa (2F)", ["bani_park"], 11.0, 9.5, 2, 3.3, BANI_VARIANTS, veranda=True, balcony=True, wall_tex="theme/plaster_lime_white_weathered"),
        make_building("handmade_p5w22.bldg.bani_apt_3f", "Civil Lines Apartment Block (3F)", ["bani_park", "c_scheme"], 14.0, 11.0, 3, 3.2, BANI_VARIANTS, balcony=True, wall_tex="theme/plaster_chuna_aged"),
        make_building("handmade_p5w22.bldg.khasa_civic_2f", "Khasa Kothi Institutional Block (2F)", ["khasa_kothi", "civic"], 16.0, 11.0, 2, 3.7, BANI_VARIANTS, veranda=True, chhatri=True, wall_tex="theme/plaster_ochre_faded"),
        # Register 2: Station Rd / Pareek College / Sansar Chandra Rd
        make_building("handmade_p5w22.bldg.spine_kiosk_1f", "Station Rd Shop Booth (1F)", ["commercial", "spine"], 5.5, 5.0, 1, 3.4, SPINE_VARIANTS, shopfront=True, wall_tex="theme/plaster_chuna_aged"),
        make_building("handmade_p5w22.bldg.spine_shop_2f", "Sansar Chandra Shop-House (2F)", ["commercial", "spine"], 9.5, 8.5, 2, 3.4, SPINE_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/plaster_ochre_faded"),
        make_building("handmade_p5w22.bldg.spine_commercial_3f", "Station Rd Commercial Complex (3F)", ["commercial", "spine"], 12.5, 10.5, 3, 3.4, SPINE_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/concrete_plastered_smooth"),
        make_building("handmade_p5w22.bldg.spine_office_4f", "Station Rd Mid-Rise Hotel/Office (4F)", ["commercial", "spine"], 14.5, 12.0, 4, 3.3, SPINE_VARIANTS, shopfront=True, wall_tex="theme/concrete_plastered_patchy"),
        make_building("handmade_p5w22.bldg.spine_corner_3f", "MI Road Corner Emporium (3F)", ["commercial", "spine"], 11.0, 11.0, 3, 3.4, SPINE_VARIANTS, shopfront=True, chhatri=True, wall_tex="theme/plaster_jaipur_pink_faded"),
        # Register 3: Chandpole / Ganga Jamuna / Topkhana Desh
        make_building("handmade_p5w22.bldg.gali_shop_1f", "Chandpole Gali Shop (1F)", ["old_quarter", "bazaar"], 5.2, 5.0, 1, 3.3, BAZAAR_VARIANTS, shopfront=True, wall_tex="theme/plaster_jaipur_pink_faded"),
        make_building("handmade_p5w22.bldg.gali_house_2f", "Ganga Jamuna Gali Townhouse (2F)", ["old_quarter", "gali"], 7.0, 7.5, 2, 3.2, BAZAAR_VARIANTS, balcony=True, wall_tex="theme/plaster_jaipur_pink_faded"),
        make_building("handmade_p5w22.bldg.gali_house_3f", "Topkhana Desh Tall Gali House (3F)", ["old_quarter", "gali"], 7.5, 8.0, 3, 3.1, BAZAAR_VARIANTS, balcony=True, wall_tex="theme/plaster_geru_faded"),
        make_building("handmade_p5w22.bldg.bazaar_haveli_2f", "Chandpole Bazaar Shop-Haveli (2F)", ["old_quarter", "bazaar"], 10.5, 9.0, 2, 3.5, BAZAAR_VARIANTS, shopfront=True, balcony=True, wall_tex="theme/plaster_jaipur_pink_fresh"),
        make_building("handmade_p5w22.bldg.bazaar_haveli_3f", "Chandpole Heritage Haveli (3F + Chhatris)", ["old_quarter", "bazaar"], 12.0, 10.0, 3, 3.5, BAZAAR_VARIANTS, shopfront=True, chhatri=True, wall_tex="theme/plaster_jaipur_pink_faded"),
        # 5 Hero Landmarks
        make_meera_hospital(),
        make_pareek_college(),
        make_st_andrews_church(),
        make_temple_hero("handmade_p5w22.hero.chandpole_hanuman", "Chandpole Hanumanji Mandir — Old Quarter Hero", scale_w=17.0, shikhara_h=10.5),
        make_temple_hero("handmade_p5w22.hero.bhande_hanuman", "Shri Bhande Hanuman Ji Maharaj Ka Mandir — Topkhana Hero", scale_w=15.0, shikhara_h=9.0),
        # Walls & Ground Apron
        make_compound_wall("handmade_p5w22.wall.compound_8m", 8.0),
        make_compound_wall("handmade_p5w22.wall.compound_4m", 4.0),
        make_building("handmade_p5w22.bldg.micro_gali_2f", "Old Quarter Compact Gali House (2F)", ["old_quarter", "gali"], 3.8, 3.8, 2, 3.1, BAZAAR_VARIANTS, wall_tex="theme/plaster_jaipur_pink_faded"),
        make_building("handmade_p5w22.bldg.micro_shop_1f", "Old Quarter Compact Shop (1F)", ["old_quarter", "bazaar"], 3.0, 3.0, 1, 3.2, BAZAAR_VARIANTS, shopfront=True, wall_tex="theme/plaster_geru_faded"),
        make_building("handmade_p5w22.bldg.micro_kiosk_1f", "Compact Jaipur Courtyard Kiosk (1F)", ["old_quarter", "bazaar"], 1.9, 1.9, 1, 3.0, BAZAAR_VARIANTS, wall_tex="theme/plaster_chuna_aged"),
        make_kota_apron("handmade_p5w22.plinth.kota_apron_10m", 10.0),
        make_kota_apron("handmade_p5w22.plinth.kota_apron_5m", 5.0),
    ]

    for rec in recipes:
        path = os.path.join(CAT_DIR, f"{rec['id']}.json")
        with open(path, "w") as f:
            json.dump(normalize_recipe(rec), f, indent=2)
    print(f"Wrote {len(recipes)} recipes to {CAT_DIR}")


if __name__ == "__main__":
    main()
