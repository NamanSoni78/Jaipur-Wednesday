#!/usr/bin/env python3
"""
Generate 36 articulated GTA-6-grade architectural & streetscape recipes
in public/assets/objects/catalog/handmade_p5w19/ using canonical schema,
real theme/* textures, emissive night signage/windows, and 3 Jaipur variants.
"""
import json
import os
from pathlib import Path

REPO = Path("/tmp/Jaipur-Wednesday")
OUT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w19"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def m(color, tex=None, rough=0.82, metal=0.0, emissive=None, em_int=None):
    d = {"color": color, "roughness": rough, "metalness": metal}
    if tex:
        d["tex"] = tex
    if emissive:
        d["emissive"] = emissive
        d["emissiveIntensity"] = em_int if em_int is not None else 2.2
    return d


def box(size, pos, mat, rot=None):
    p = {
        "op": "box",
        "size": [round(float(x), 3) for x in size],
        "pos": [round(float(x), 3) for x in pos],
        "mat": int(mat),
    }
    if rot:
        p["rot"] = [round(float(x), 4) for x in rot]
    return p


def cyl(r, h, pos, mat, seg=8, rTop=None, rot=None):
    rt = round(float(r if rTop is None else rTop), 3)
    rb = round(float(r), 3)
    p = {
        "op": "cyl",
        "size": [rt, rb, round(float(h), 3)],
        "pos": [round(float(x), 3) for x in pos],
        "seg": int(seg),
        "mat": int(mat),
    }
    if rot:
        p["rot"] = [round(float(x), 4) for x in rot]
    return p


def sphere(r, pos, mat, seg=8):
    return {
        "op": "sphere",
        "size": [round(float(r), 3)],
        "pos": [round(float(x), 3) for x in pos],
        "seg": int(seg),
        "mat": int(mat),
    }


def cone(r, h, pos, mat, seg=8):
    return {
        "op": "cone",
        "size": [round(float(r), 3), round(float(h), 3)],
        "pos": [round(float(x), 3) for x in pos],
        "seg": int(seg),
        "mat": int(mat),
    }


def compute_bbox(parts):
    import sys, math
    sys.path.insert(0, str(REPO / "tools/objects"))
    import _geom
    min_x = min_y = min_z = 1e9
    max_x = max_y = max_z = -1e9
    for p in parts:
        ab = _geom.part_aabb(p)
        if ab is None:
            continue
        min_x = min(min_x, ab.lo[0]); max_x = max(max_x, ab.hi[0])
        min_y = min(min_y, ab.lo[1]); max_y = max(max_y, ab.hi[1])
        min_z = min(min_z, ab.lo[2]); max_z = max(max_z, ab.hi[2])
    # qa_objects expects bbox centered in X/Z ([-w/2, +w/2]) and Y from [0, h]
    w = math.ceil(max(0.2, 2.0 * max(abs(min_x), abs(max_x))) * 100.0) / 100.0
    h = math.ceil(max(0.2, max_y) * 100.0) / 100.0
    d = math.ceil(max(0.2, 2.0 * max(abs(min_z), abs(max_z))) * 100.0) / 100.0
    return [round(w, 2), round(h, 2), round(d, 2)]


def write_recipe(rid, label, tags, materials, variants, parts, notes="P5W19 Malviya Nagar & Gopalpura GTA-6 recipe"):
    # Ensure every variant has exact len(materials) partColors
    for v in variants:
        assert len(v["partColors"]) == len(materials), f"{rid} variant {v['name']} len mismatch"
    rec = {
        "id": rid,
        "label": label,
        "category": "handmade_p5w19",
        "tags": ["handmade_p5w19"] + tags,
        "bbox": compute_bbox(parts),
        "materials": materials,
        "variants": variants,
        "parts": parts,
        "notes": notes,
    }
    path = OUT_DIR / f"{rid}.json"
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    return rid


# Standard 10-material architectural palette for articulated buildings:
# 0: main stucco wall
# 1: plinth & sandstone trim
# 2: cornice / band / chhajja trim
# 3: dark architectural glass
# 4: warm glowing night window
# 5: wrought iron / railing / frames
# 6: striped shop awning / accent
# 7: glowing shopfront / coaching fascia sign
# 8: rooftop concrete / parapet / AC white
# 9: water tank / accent trim
def std_bldg_mats(
    wall_hex="#e2c8b0", wall_tex="theme/plaster_chuna_fresh",
    plinth_hex="#c6806c", plinth_tex="theme/stone_sandstone_pink_carved",
    trim_hex="#f3efe6", trim_tex="theme/plaster_lime_white_fresh",
    glass_hex="#1c2d3b",
    lit_hex="#ffd27d", lit_em="#ffb84d", lit_int=2.4,
    iron_hex="#23282e",
    awning_hex="#c8443c", awning_tex="theme/fabric_striped_red_white",
    sign_hex="#fff2cc", sign_em="#ffd970", sign_int=2.8,
    roof_hex="#d8d2c6",
    tank_hex="#2c6fa8",
):
    return [
        m(wall_hex, wall_tex, 0.84, 0.0),
        m(plinth_hex, plinth_tex, 0.86, 0.0),
        m(trim_hex, trim_tex, 0.78, 0.0),
        m(glass_hex, None, 0.16, 0.35),
        m(lit_hex, None, 0.25, 0.0, lit_em, lit_int),
        m(iron_hex, "theme/metal_wrought_iron_dark", 0.55, 0.72),
        m(awning_hex, awning_tex, 0.88, 0.0),
        m(sign_hex, None, 0.20, 0.0, sign_em, sign_int),
        m(roof_hex, "theme/concrete_plastered_smooth", 0.85, 0.0),
        m(tank_hex, "theme/metal_tin_fading_blue", 0.45, 0.20),
    ]


def std_bldg_variants(base_mats, alt1_wall, alt1_plinth, alt1_awning, alt1_sign, alt2_wall, alt2_plinth, alt2_awning, alt2_sign):
    c0 = [x["color"] for x in base_mats]
    c1 = list(c0); c1[0] = alt1_wall; c1[1] = alt1_plinth; c1[6] = alt1_awning; c1[7] = alt1_sign
    c2 = list(c0); c2[0] = alt2_wall; c2[1] = alt2_plinth; c2[6] = alt2_awning; c2[7] = alt2_sign
    return [
        {"name": "jaipur_warm", "partColors": c0},
        {"name": "modern_south", "partColors": c1},
        {"name": "sandstone_ochre", "partColors": c2},
    ]


def build_articulated_building(
    w, d, floors, floor_h=3.15,
    shopfront=True, corner=False, balconies=True,
    glass_bay=False, roof_mumty=True, industrial=False,
    heritage_chhatri=False, hospital_cross=False,
):
    """Build a solid, richly articulated 4-wall Jaipur building with zero floating pieces."""
    parts = []
    plinth_h = 0.55 if not industrial else 0.45
    total_body_h = floors * floor_h

    # 1. Stepped plinth & entrance steps (sits cleanly at y=0)
    parts.append(box([w + 0.35, plinth_h, d + 0.35], [0, plinth_h * 0.5, 0], 1))
    step_w = min(w * 0.38, 3.6)
    parts.append(box([step_w, plinth_h * 0.52, 0.55], [0, plinth_h * 0.26, d * 0.5 + 0.38], 1))

    # 2. Solid 4-wall core massing (no hollow gaps from any angle)
    parts.append(box([w, total_body_h, d], [0, plinth_h + total_body_h * 0.5, 0], 0))

    # 3. Corner pilasters (adds crisp architectural vertical shadow lines)
    pil_s = min(0.45, w * 0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(
                [pil_s, total_body_h + 0.15, pil_s],
                [sx * (w * 0.5 - pil_s * 0.3), plinth_h + total_body_h * 0.5, sz * (d * 0.5 - pil_s * 0.3)],
                2,
            ))

    # 4. Horizontal string-course / floor bands on all 4 walls
    for fl in range(1, floors + 1):
        by = plinth_h + fl * floor_h
        parts.append(box([w + 0.28, 0.22, d + 0.28], [0, by, 0], 2))

    # 5. Ground-floor shopfront arcade (front +Z, and +X if corner)
    if shopfront:
        gf_h = floor_h - 0.35
        gf_y = plinth_h + gf_h * 0.5
        # Recessed shop vitrine band (dark glass) + warm glowing interior panel
        parts.append(box([w * 0.84, gf_h * 0.72, 0.18], [0, gf_y - 0.12, d * 0.5 + 0.04], 3))
        parts.append(box([w * 0.36, gf_h * 0.56, 0.12], [-w * 0.20, gf_y - 0.12, d * 0.5 + 0.08], 4))
        # Glowing shopfront fascia signboard above arcade
        fascia_y = plinth_h + floor_h - 0.34
        parts.append(box([w * 0.88, 0.56, 0.26], [0, fascia_y, d * 0.5 + 0.14], 7))
        # Striped sloped canvas awning projecting over footpath
        parts.append(box([w * 0.86, 0.14, 1.05], [0, fascia_y - 0.42, d * 0.5 + 0.56], 6, rot=[0.26, 0, 0]))
        # Shopfront vertical columns
        n_cols = max(2, min(4, int(w // 3.5) + 1))
        for i in range(n_cols):
            cx = -w * 0.42 + i * (w * 0.84 / max(1, n_cols - 1))
            parts.append(box([0.30, gf_h, 0.32], [cx, gf_y, d * 0.5 + 0.10], 1))
        if corner:
            parts.append(box([0.18, gf_h * 0.72, d * 0.80], [w * 0.5 + 0.04, gf_y - 0.12, 0], 3))
            parts.append(box([0.26, 0.56, d * 0.84], [w * 0.5 + 0.14, fascia_y, 0], 7))
            parts.append(box([1.00, 0.14, d * 0.82], [w * 0.5 + 0.54, fascia_y - 0.42, 0], 6, rot=[0, 0, -0.26]))
    elif not industrial:
        # Residential porch canopy & recessed entry door
        door_h = min(2.35, floor_h * 0.78)
        parts.append(box([1.4, door_h, 0.18], [0, plinth_h + door_h * 0.5, d * 0.5 + 0.04], 5))
        parts.append(box([min(w * 0.42, 3.8), 0.18, 1.15], [0, plinth_h + door_h + 0.18, d * 0.5 + 0.58], 2))
        if hospital_cross:
            parts.append(box([min(w * 0.55, 6.0), 0.72, 0.28], [0, plinth_h + floor_h - 0.2, d * 0.5 + 0.25], 7))
            parts.append(box([0.42, 1.35, 0.22], [0, plinth_h + floor_h + 1.1, d * 0.5 + 0.14], 6))
            parts.append(box([1.35, 0.42, 0.22], [0, plinth_h + floor_h + 1.1, d * 0.5 + 0.14], 6))

    # 6. Upper floors: recessed windows, glowing night windows, chhajja sunshades, balconies, AC units
    n_bays_x = max(2, min(5, int(w // 3.4)))
    n_bays_z = max(1, min(4, int(d // 4.0)))
    start_fl = 1 if (shopfront or hospital_cross) else 0

    for fl in range(start_fl, floors):
        fy = plinth_h + fl * floor_h
        win_y = fy + floor_h * 0.54
        win_h = min(1.55, floor_h * 0.48)
        win_w = min(1.55, (w * 0.72) / n_bays_x)

        # Front (+Z) and Back (-Z) facades
        for side_z in (1, -1):
            z_face = side_z * (d * 0.5 + 0.05)
            for bi in range(n_bays_x):
                bx = -w * 0.36 + (bi + 0.5) * (w * 0.72 / n_bays_x)
                # Alternate dark glass and warm lit night windows
                is_lit = ((fl + bi + (0 if side_z > 0 else 1)) % 3 == 0)
                wmat = 4 if is_lit else 3
                parts.append(box([win_w, win_h, 0.14], [bx, win_y, z_face], wmat))
                # Chhajja sunshade over front windows
                if side_z > 0 and not glass_bay:
                    parts.append(box([win_w + 0.34, 0.12, 0.48], [bx, win_y + win_h * 0.5 + 0.08, side_z * (d * 0.5 + 0.24)], 2))
            # Projecting balcony on front facade
            if side_z > 0 and balconies and fl >= 1:
                bal_w = min(w * 0.62, 7.5)
                bal_d = 0.92
                bal_y = fy + 0.10
                parts.append(box([bal_w, 0.16, bal_d], [0, bal_y, d * 0.5 + bal_d * 0.5], 2))
                # Wrought-iron balcony railing (front bar + side returns)
                parts.append(box([bal_w, 0.88, 0.08], [0, bal_y + 0.50, d * 0.5 + bal_d - 0.05], 5))
                parts.append(box([0.08, 0.88, bal_d], [-bal_w * 0.5 + 0.04, bal_y + 0.50, d * 0.5 + bal_d * 0.5], 5))
                parts.append(box([0.08, 0.88, bal_d], [bal_w * 0.5 - 0.04, bal_y + 0.50, d * 0.5 + bal_d * 0.5], 5))
                # Split-AC outdoor condenser unit mounted beside balcony
                if fl % 2 == 1 and w >= 7.0:
                    parts.append(box([0.78, 0.54, 0.34], [bal_w * 0.5 + 0.45, fy + 1.0, d * 0.5 + 0.18], 8))

        # Side (+X, -X) facades — keep crisp windows so side views never look blank!
        for side_x in (1, -1):
            x_face = side_x * (w * 0.5 + 0.05)
            for bi in range(n_bays_z):
                bz = -d * 0.34 + (bi + 0.5) * (d * 0.68 / n_bays_z)
                is_lit = ((fl + bi) % 3 == 1)
                parts.append(box([0.14, win_h, min(1.5, d * 0.55 / n_bays_z)], [x_face, win_y, bz], 4 if is_lit else 3))

    # 7. Vertical glass curtain bay on modern coaching / mall / showroom towers
    if glass_bay:
        gb_h = (floors - 1) * floor_h if shopfront else total_body_h * 0.85
        gb_y = plinth_h + (floor_h if shopfront else 0.3) + gb_h * 0.5
        parts.append(box([w * 0.48, gb_h, 0.24], [0, gb_y, d * 0.5 + 0.12], 3))
        # Glowing crown signage strip on top floor
        parts.append(box([w * 0.78, 0.62, 0.28], [0, plinth_h + total_body_h - 0.35, d * 0.5 + 0.18], 7))

    # 8. Roof parapet walls (4 sides) + mumty stair tower + overhead water tank
    roof_y = plinth_h + total_body_h
    if not industrial:
        par_h = 0.92
        par_t = 0.26
        parts.append(box([w + 0.16, par_h, par_t], [0, roof_y + par_h * 0.5, d * 0.5 - par_t * 0.4], 1))
        parts.append(box([w + 0.16, par_h, par_t], [0, roof_y + par_h * 0.5, -d * 0.5 + par_t * 0.4], 1))
        parts.append(box([par_t, par_h, d], [w * 0.5 - par_t * 0.4, roof_y + par_h * 0.5, 0], 1))
        parts.append(box([par_t, par_h, d], [-w * 0.5 + par_t * 0.4, roof_y + par_h * 0.5, 0], 1))
        if roof_mumty:
            mw = min(3.2, w * 0.32)
            md = min(3.0, d * 0.30)
            mh = 2.45
            mx = -w * 0.22
            mz = -d * 0.18
            parts.append(box([mw, mh, md], [mx, roof_y + mh * 0.5, mz], 8))
            parts.append(box([mw + 0.32, 0.18, md + 0.32], [mx, roof_y + mh + 0.09, mz], 2))
            # Overhead blue Sintex-style water tank on mumty roof
            parts.append(cyl(0.62, 1.15, [mx + 0.35, roof_y + mh + 0.75, mz], 9, seg=8))
        if heritage_chhatri:
            # Corner sandstone chhatri cupola on rooftop
            cx, cz = w * 0.30, d * 0.26
            parts.append(box([2.2, 0.35, 2.2], [cx, roof_y + 0.18, cz], 1))
            for dx in (-0.8, 0.8):
                for dz in (-0.8, 0.8):
                    parts.append(cyl(0.12, 1.7, [cx + dx, roof_y + 1.15, cz + dz], 1, seg=6))
            parts.append(box([2.4, 0.18, 2.4], [cx, roof_y + 2.05, cz], 2))
            parts.append(sphere(0.95, [cx, roof_y + 2.45, cz], 2, seg=8))
    else:
        # Pitched corrugated GI industrial roof
        parts.append(box([w + 0.5, 0.24, d * 0.56], [0, roof_y + 0.65, d * 0.26], 9, rot=[0.24, 0, 0]))
        parts.append(box([w + 0.5, 0.24, d * 0.56], [0, roof_y + 0.65, -d * 0.26], 9, rot=[-0.24, 0, 0]))
        parts.append(box([w * 0.65, 0.55, 0.22], [0, plinth_h + total_body_h - 0.5, d * 0.5 + 0.12], 7))

    return parts


def main():
    # Clean old files in handmade_p5w19
    for old in OUT_DIR.glob("*.json"):
        old.unlink()

    created = []

    # --- 24 ARTICULATED BUILDING RECIPES ---
    bldg_specs = [
        ("handmade_p5w19.bldg.bazaar_shophouse_2f.a", "Gopalpura 2F Bazaar Shophouse", ["building", "commercial", "shophouse", "class:hero"],
         dict(w=8.0, d=8.0, floors=2, floor_h=3.2, shopfront=True, balconies=True),
         std_bldg_mats("#e3b6a2", "theme/plaster_jaipur_pink_fresh", "#c27462", "theme/stone_sandstone_pink_carved", "#f5efe6", "theme/plaster_lime_white_fresh", "#1b2c3a", "#ffd382", "#ffb444", 2.5, "#23282e", "#cc3b34", "theme/fabric_striped_red_white", "#fff0c2", "#ffd25c", 3.0),
         ("#e8d9be", "#b88a68", "#2b8a5c", "#c8f2ff"), ("#dfc39a", "#b66956", "#d87a2a", "#ffe49e")),

        ("handmade_p5w19.bldg.bazaar_shophouse_3f.a", "Gopalpura 3F Bazaar Shophouse", ["building", "commercial", "shophouse", "class:hero"],
         dict(w=9.0, d=9.0, floors=3, floor_h=3.15, shopfront=True, balconies=True),
         std_bldg_mats("#e5c8aa", "theme/plaster_chuna_fresh", "#c47a66", "theme/stone_sandstone_pink_carved", "#f4f0e8", "theme/plaster_lime_white_fresh", "#1a2b38", "#ffd484", "#ffb548", 2.5, "#252930", "#2f7f58", "theme/fabric_striped_green_white", "#e8f8ff", "#78d4ff", 2.9),
         ("#e1b29d", "#b96e5c", "#c83b34", "#ffebc2"), ("#d9cebd", "#9d7a64", "#364f8a", "#ffd97d")),

        ("handmade_p5w19.bldg.bazaar_shophouse_4f.a", "Tonk Rd 4F Commercial Shophouse", ["building", "commercial", "shophouse", "class:hero"],
         dict(w=10.0, d=10.0, floors=4, floor_h=3.15, shopfront=True, balconies=True),
         std_bldg_mats("#e9decb", "theme/plaster_chuna_fresh", "#b97360", "theme/stone_sandstone_pink_carved", "#f5f2ea", "theme/plaster_lime_white_fresh", "#182938", "#ffd586", "#ffb74a", 2.5, "#22262c", "#324c88", "theme/fabric_striped_indigo_cream", "#fff2cc", "#ffd566", 3.1),
         ("#dfaf9a", "#b86b58", "#d04338", "#d6f5ff"), ("#d5e0d4", "#8c7b6b", "#d88a28", "#ffdf8c")),

        ("handmade_p5w19.bldg.corner_plaza_3f.a", "Ridhi Sidhi 3F Corner Plaza", ["building", "commercial", "corner", "class:hero"],
         dict(w=12.0, d=12.0, floors=3, floor_h=3.25, shopfront=True, corner=True, balconies=True),
         std_bldg_mats("#e6c4ac", "theme/plaster_jaipur_pink_faded", "#bd715e", "theme/stone_sandstone_pink_carved", "#f6f2ea", "theme/plaster_lime_white_fresh", "#1b2e3f", "#ffd480", "#ffb240", 2.5, "#22272d", "#d86428", "theme/fabric_striped_marigold_pink", "#fff0be", "#ffcf58", 3.1),
         ("#ebe3d2", "#a27f69", "#2a7c58", "#d2f4ff"), ("#dce4de", "#7e766e", "#c93b34", "#ffe296")),

        ("handmade_p5w19.bldg.corner_plaza_4f.a", "Gopalpura 4F Corner Plaza", ["building", "commercial", "corner", "class:hero"],
         dict(w=14.0, d=14.0, floors=4, floor_h=3.25, shopfront=True, corner=True, balconies=True, glass_bay=True),
         std_bldg_mats("#ebe2d2", "theme/concrete_plastered_smooth", "#8e7d70", "theme/stone_granite_grey_rough", "#f6f4ee", "theme/plaster_lime_white_fresh", "#163046", "#ffd88a", "#ffba50", 2.6, "#20262c", "#2d4b88", "theme/fabric_striped_indigo_cream", "#d8f6ff", "#68d0ff", 3.2),
         ("#e4beaa", "#b66d5c", "#c83c34", "#fff0be"), ("#dce3db", "#6f777a", "#2b8259", "#ffe08e")),

        ("handmade_p5w19.bldg.coaching_tower_5f.a", "Gopalpura 5F Coaching Hub", ["building", "commercial", "coaching", "class:hero"],
         dict(w=16.0, d=13.0, floors=5, floor_h=3.25, shopfront=True, balconies=False, glass_bay=True),
         std_bldg_mats("#ede6d8", "theme/concrete_plastered_smooth", "#787470", "theme/stone_granite_grey_rough", "#f8f6f0", "theme/plaster_lime_white_fresh", "#15324a", "#ffda8c", "#ffbc52", 2.6, "#1f252c", "#c83b34", "theme/fabric_striped_red_white", "#ffe680", "#ffc83d", 3.3),
         ("#dbe5ec", "#667480", "#2f5394", "#c8f2ff"), ("#e6c8b2", "#a86b58", "#d47626", "#ffedb8")),

        ("handmade_p5w19.bldg.coaching_tower_6f.a", "Tonk Rd 6F Flagship Tower", ["building", "commercial", "tower", "class:hero"],
         dict(w=18.0, d=14.0, floors=6, floor_h=3.3, shopfront=True, balconies=False, glass_bay=True),
         std_bldg_mats("#e4e8ec", "theme/concrete_precast_clean", "#5d646b", "theme/stone_granite_black_flamed", "#f6f7f9", "theme/plaster_lime_white_fresh", "#12324c", "#ffdc90", "#ffbe54", 2.7, "#1b2229", "#284c88", "theme/fabric_striped_indigo_cream", "#c8f4ff", "#58ccff", 3.4),
         ("#eee5d6", "#887668", "#c83d35", "#ffe488"), ("#dde6df", "#6c766e", "#2b825b", "#ffedc0")),

        ("handmade_p5w19.bldg.malviya_kothi_2f.a", "Malviya Nagar 2F Residential Kothi", ["building", "residential", "kothi", "class:hero"],
         dict(w=10.0, d=11.5, floors=2, floor_h=3.25, shopfront=False, balconies=True),
         std_bldg_mats("#f0e6d6", "theme/plaster_chuna_fresh", "#c6826e", "theme/stone_sandstone_pink_carved", "#f7f4ec", "theme/plaster_lime_white_fresh", "#1c2d3b", "#ffd27a", "#ffb442", 2.2, "#252a30", "#c87d44", "theme/fabric_canvas_natural", "#fff0c4", "#ffd260", 2.0),
         ("#d6e5da", "#a68470", "#3a6e54", "#ffe8b4"), ("#e8c6b2", "#bd7462", "#b8503c", "#ffe6ac")),

        ("handmade_p5w19.bldg.malviya_kothi_3f.a", "Malviya Nagar 3F Sector Kothi", ["building", "residential", "kothi", "class:hero"],
         dict(w=11.0, d=12.5, floors=3, floor_h=3.2, shopfront=False, balconies=True),
         std_bldg_mats("#eee3d0", "theme/plaster_chuna_fresh", "#bd7b66", "theme/stone_sandstone_pink_carved", "#f8f5ee", "theme/plaster_lime_white_fresh", "#1b2c3a", "#ffd37e", "#ffb546", 2.3, "#242930", "#2f7a58", "theme/fabric_striped_green_white", "#fff0c4", "#ffd260", 2.0),
         ("#dde6e8", "#7d8890", "#355388", "#ffe8b4"), ("#e7ccb0", "#b87a58", "#c84638", "#ffe6ac")),

        ("handmade_p5w19.bldg.sector_house_2f.a", "Malviya Sector 2F Row House", ["building", "residential", "house", "class:hero"],
         dict(w=7.0, d=9.0, floors=2, floor_h=3.1, shopfront=False, balconies=True),
         std_bldg_mats("#e9d8c2", "theme/plaster_chuna_aged", "#c47e6a", "theme/stone_sandstone_pink_raw", "#f5f1e8", "theme/plaster_lime_white_fresh", "#1c2c38", "#ffd078", "#ffb03e", 2.2, "#262a30", "#cc483c", "theme/fabric_striped_red_white", "#fff0c4", "#ffd260", 2.0),
         ("#d2e2d8", "#9a8272", "#2d7c58", "#ffe8b4"), ("#e2beaa", "#b66c5c", "#c87a32", "#ffe6ac")),

        ("handmade_p5w19.bldg.sector_house_3f.a", "Malviya Sector 3F Row House", ["building", "residential", "house", "class:hero"],
         dict(w=8.0, d=10.0, floors=3, floor_h=3.1, shopfront=False, balconies=True),
         std_bldg_mats("#ebe0ce", "theme/plaster_chuna_fresh", "#bc7864", "theme/stone_sandstone_pink_carved", "#f6f3eb", "theme/plaster_lime_white_fresh", "#1c2c39", "#ffd27c", "#ffb242", 2.3, "#252930", "#32528a", "theme/fabric_striped_indigo_cream", "#fff0c4", "#ffd260", 2.0),
         ("#e4beaa", "#b56c5a", "#cc4036", "#ffe8b4"), ("#d8e2d4", "#8a7f70", "#2f7e58", "#ffe6ac")),

        ("handmade_p5w19.bldg.apartment_4f.a", "Malviya Nagar 4F Apartment Block", ["building", "residential", "apartment", "class:hero"],
         dict(w=15.0, d=12.0, floors=4, floor_h=3.2, shopfront=False, balconies=True),
         std_bldg_mats("#ede3d2", "theme/plaster_chuna_fresh", "#b97966", "theme/stone_sandstone_pink_carved", "#f7f4ec", "theme/plaster_lime_white_fresh", "#1b2d3b", "#ffd380", "#ffb444", 2.4, "#23282e", "#2d7a56", "theme/fabric_striped_green_white", "#fff0c4", "#ffd260", 2.0),
         ("#dbe5df", "#7e857e", "#35548a", "#ffe8b4"), ("#e6c9b2", "#ad715c", "#c84438", "#ffe6ac")),

        ("handmade_p5w19.bldg.apartment_5f.a", "JLN Marg 5F Residency Block", ["building", "residential", "apartment", "class:hero"],
         dict(w=17.5, d=13.0, floors=5, floor_h=3.2, shopfront=False, balconies=True),
         std_bldg_mats("#efe7da", "theme/concrete_plastered_smooth", "#8c7a6e", "theme/stone_granite_grey_rough", "#f8f6f0", "theme/plaster_lime_white_fresh", "#192d3d", "#ffd584", "#ffb648", 2.5, "#21262c", "#345288", "theme/fabric_striped_indigo_cream", "#fff0c4", "#ffd260", 2.2),
         ("#e4cab4", "#ad705c", "#c8483a", "#ffe8b4"), ("#dde6e2", "#75807d", "#2c7c58", "#ffe6ac")),

        ("handmade_p5w19.bldg.apartment_6f.a", "Modern South 6F High-Rise", ["building", "residential", "apartment", "class:hero"],
         dict(w=19.5, d=13.5, floors=6, floor_h=3.2, shopfront=False, balconies=True, glass_bay=True),
         std_bldg_mats("#eaeef0", "theme/concrete_precast_clean", "#687078", "theme/stone_granite_grey_rough", "#f6f8fa", "theme/plaster_lime_white_fresh", "#163046", "#ffd688", "#ffb84c", 2.6, "#1e242a", "#2b528c", "theme/fabric_striped_indigo_cream", "#d8f5ff", "#6ed4ff", 2.8),
         ("#eee4d4", "#987c68", "#c84638", "#ffeaac"), ("#dfe7e0", "#727c74", "#2d7e58", "#ffe49e")),

        ("handmade_p5w19.bldg.wtp_mall_wing.a", "WTP / JLN Marg Glass Mall Wing", ["building", "commercial", "mall", "landmark", "class:hero"],
         dict(w=26.0, d=18.0, floors=5, floor_h=3.5, shopfront=True, corner=True, balconies=False, glass_bay=True),
         std_bldg_mats("#dce6ee", "theme/concrete_precast_clean", "#c27a66", "theme/stone_sandstone_pink_carved", "#f5f7fa", "theme/plaster_lime_white_fresh", "#103554", "#ffe096", "#ffc254", 2.9, "#1c242c", "#265094", "theme/fabric_striped_indigo_cream", "#c8f5ff", "#58d4ff", 3.5),
         ("#eee6d8", "#b87462", "#c83c34", "#ffe680"), ("#e2e8ec", "#68727a", "#2a7e5c", "#ffccf0")),

        ("handmade_p5w19.bldg.gt_bazaar_block.a", "Gaurav Tower Commercial Arcade", ["building", "commercial", "mall", "class:hero"],
         dict(w=22.0, d=15.0, floors=4, floor_h=3.4, shopfront=True, corner=True, balconies=True, glass_bay=True),
         std_bldg_mats("#e8c4ae", "theme/plaster_jaipur_pink_fresh", "#c0725e", "theme/stone_sandstone_pink_carved", "#f7f3eb", "theme/plaster_lime_white_fresh", "#15324a", "#ffd888", "#ffba4e", 2.8, "#22272d", "#d86428", "theme/fabric_striped_marigold_pink", "#fff0ba", "#ffd054", 3.4),
         ("#ede5d6", "#9a7a66", "#2c7c58", "#ccf4ff"), ("#dfe6e8", "#747e86", "#c83b34", "#ffe494")),

        ("handmade_p5w19.bldg.hospital_block.a", "JLN Marg Clinical Hospital Block", ["building", "institutional", "hospital", "class:hero"],
         dict(w=20.0, d=14.0, floors=4, floor_h=3.4, shopfront=False, balconies=False, glass_bay=True, hospital_cross=True),
         std_bldg_mats("#f0f4f5", "theme/plaster_lime_white_fresh", "#5c7a7e", "theme/stone_granite_grey_polished", "#e2ecee", "theme/concrete_plastered_smooth", "#163548", "#e8fbff", "#88e6ff", 2.5, "#233036", "#d42f2f", "theme/plaster_geru_fresh", "#d8f8ff", "#64e0ff", 3.2),
         ("#edf3ef", "#4e7468", "#d42f2f", "#e0fff4"), ("#f2f0ea", "#707a82", "#c92c2c", "#fff4cc")),

        ("handmade_p5w19.bldg.showroom_glass_3f.a", "Tonk Rd 3F Glass Showroom", ["building", "commercial", "showroom", "class:hero"],
         dict(w=16.0, d=12.0, floors=3, floor_h=3.6, shopfront=True, corner=True, balconies=False, glass_bay=True),
         std_bldg_mats("#e6e9ec", "theme/concrete_precast_clean", "#525860", "theme/stone_granite_black_polished", "#f6f7f9", "theme/plaster_lime_white_fresh", "#123450", "#ffe092", "#ffc04e", 2.8, "#1b2128", "#c83830", "theme/fabric_striped_red_white", "#d4f6ff", "#62d2ff", 3.4),
         ("#eee5d6", "#7a7066", "#2a508e", "#ffe688"), ("#e2c6b2", "#a86c5a", "#d47228", "#ffefb8")),

        ("handmade_p5w19.bldg.school_campus_3f.a", "Malviya Institutional Campus Wing", ["building", "institutional", "school", "class:hero"],
         dict(w=24.0, d=13.5, floors=3, floor_h=3.4, shopfront=False, balconies=True),
         std_bldg_mats("#e4beaa", "theme/plaster_jaipur_pink_faded", "#bd705c", "theme/stone_sandstone_pink_carved", "#f6f2ea", "theme/plaster_lime_white_fresh", "#1b2d3b", "#ffd380", "#ffb442", 2.2, "#242930", "#c87a34", "theme/fabric_canvas_natural", "#fff0c4", "#ffd260", 2.2),
         ("#eee2cc", "#b67e5c", "#2d7a58", "#ffe8b4"), ("#e8d6be", "#a4745c", "#345288", "#ffe6ac")),

        ("handmade_p5w19.bldg.industrial_shed.a", "Malviya Industrial Area GI Shed", ["building", "industrial", "warehouse", "class:hero"],
         dict(w=18.0, d=12.0, floors=2, floor_h=3.3, shopfront=False, balconies=False, roof_mumty=False, industrial=True),
         std_bldg_mats("#d8d3c8", "theme/brick_cement_block_raw", "#7a746c", "theme/concrete_raw_fresh", "#e6e2da", "theme/concrete_plastered_smooth", "#1e2c36", "#ffd88a", "#ffb84e", 2.2, "#2c3138", "#3d6a94", "theme/metal_gi_corrugated_blue", "#fff0c4", "#ffd466", 2.6, "#d2cec4", "#34648e"),
         ("#cfd4d6", "#6c7276", "#58765e", "#d6f2ff"), ("#dfd0be", "#8a7260", "#9c5442", "#ffe8a4")),

        ("handmade_p5w19.bldg.industrial_factory_2f.a", "Malviya Industrial 2F Workshop", ["building", "industrial", "factory", "class:hero"],
         dict(w=21.0, d=13.5, floors=2, floor_h=3.6, shopfront=False, balconies=False, roof_mumty=False, industrial=True),
         std_bldg_mats("#ddd8ce", "theme/concrete_board_formed_fresh", "#76726c", "theme/concrete_raw_streaked", "#eae6de", "theme/concrete_plastered_smooth", "#1d2b35", "#ffd686", "#ffb64c", 2.3, "#2a2f36", "#36628c", "theme/metal_gi_corrugated_blue", "#fff0c4", "#ffd466", 2.7, "#d4d0c8", "#3b6b96"),
         ("#d2d8da", "#646d72", "#4c7258", "#d4f2ff"), ("#e2d2c0", "#8e705c", "#8e4e3c", "#ffe6a2")),

        ("handmade_p5w19.bldg.heritage_haveli_2f.a", "Jaipur Pink Sandstone Haveli", ["building", "heritage", "haveli", "class:hero"],
         dict(w=12.0, d=12.0, floors=2, floor_h=3.5, shopfront=False, balconies=True, heritage_chhatri=True),
         std_bldg_mats("#d88f7a", "theme/plaster_jaipur_pink_fresh", "#b86754", "theme/stone_sandstone_pink_carved", "#f5ede2", "theme/plaster_lime_white_fresh", "#221e1b", "#ffcf76", "#ffad38", 2.4, "#2c221d", "#c94238", "theme/fabric_striped_marigold_pink", "#ffebc0", "#ffc852", 2.4),
         ("#e4b996", "#bc7856", "#cc5a2c", "#ffe6ac"), ("#e8d4b8", "#b66d58", "#b83c34", "#ffe4a4")),

        ("handmade_p5w19.bldg.kiosk_shop_1f.a", "Jaipur 1F Kirana & Chai Shop", ["building", "commercial", "kiosk", "class:detail"],
         dict(w=5.6, d=5.0, floors=1, floor_h=3.2, shopfront=True, balconies=False, roof_mumty=False),
         std_bldg_mats("#e5c2aa", "theme/plaster_jaipur_pink_faded", "#bc7462", "theme/stone_sandstone_pink_raw", "#f4efe6", "theme/plaster_lime_white_fresh", "#1b2b38", "#ffd482", "#ffb444", 2.6, "#24282e", "#cc3b34", "theme/fabric_striped_red_white", "#fff2c6", "#ffd664", 3.1),
         ("#e8dec8", "#9a7c66", "#2b8058", "#d4f6ff"), ("#d8e4dc", "#7a7870", "#d87628", "#ffe494")),
    ]

    for rid, label, tags, kw, mats, v1, v2 in bldg_specs:
        parts = build_articulated_building(**kw)
        variants = std_bldg_variants(mats, *v1, *v2)
        created.append(write_recipe(rid, label, tags, mats, variants, parts))

    # 24. Neighborhood Temple Shrine (1F sandstone mandir with stepped shikhara + gold kalash)
    shrine_mats = [
        m("#c87862", "theme/stone_sandstone_pink_carved", 0.84, 0.0),
        m("#f4efe6", "theme/stone_marble_white_polished", 0.35, 0.0),
        m("#e0a63a", "theme/metal_brass_aged", 0.30, 0.82),
        m("#ffcf74", None, 0.20, 0.0, "#ffaa32", 3.2),
        m("#c8442c", "theme/plaster_geru_fresh", 0.85, 0.0),
    ]
    shrine_parts = [
        box([6.0, 0.65, 6.0], [0, 0.325, 0], 0),
        box([5.2, 0.22, 5.2], [0, 0.76, 0], 1),
        box([2.2, 0.35, 0.8], [0, 0.175, 3.3], 0),
        # Sanctum walls
        box([3.8, 2.7, 3.8], [0, 2.22, -0.2], 0),
        # Glowing diya sanctum portal
        box([1.45, 2.0, 0.25], [0, 1.92, 1.75], 3),
        # Front mandapa columns
        cyl(0.18, 2.5, [-1.6, 2.12, 2.0], 1, seg=8),
        cyl(0.18, 2.5, [1.6, 2.12, 2.0], 1, seg=8),
        box([4.2, 0.28, 4.6], [0, 3.55, 0.1], 0),
        # Stepped shikhara spire
        box([3.0, 0.85, 3.0], [0, 4.10, -0.2], 0),
        box([2.2, 0.85, 2.2], [0, 4.95, -0.2], 0),
        box([1.45, 0.80, 1.45], [0, 5.75, -0.2], 4),
        cone(0.95, 1.1, [0, 6.65, -0.2], 0, seg=8),
        sphere(0.32, [0, 7.35, -0.2], 2, seg=8),
    ]
    created.append(write_recipe(
        "handmade_p5w19.bldg.temple_shrine_1f.a", "Jaipur Sandstone Mandir Shrine",
        ["building", "heritage", "temple", "shrine", "class:detail"],
        shrine_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#c87862", "#f4efe6", "#e0a63a", "#ffcf74", "#c8442c"]},
            {"name": "marble_white", "partColors": ["#efeae0", "#f8f6f0", "#e6b042", "#ffd680", "#d45a32"]},
            {"name": "ochre_sandstone", "partColors": ["#d49a6a", "#f2ece2", "#dda236", "#ffcf74", "#c44028"]},
        ],
        shrine_parts,
    ))

    # --- 12 STREETSCAPE, GROUND & LANDMARK RECIPES ---
    # 25. Kota Plaza
    kota_mats = [
        m("#6c7c72", "theme/stone_kota_green_polished", 0.62, 0.05),
        m("#c67c68", "theme/stone_sandstone_pink_carved", 0.84, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.kota_plaza.a", "Kota Stone Courtyard Plaza",
        ["ground", "plaza", "kota", "class:default"],
        kota_mats,
        [
            {"name": "kota_green", "partColors": ["#6c7c72", "#c67c68"]},
            {"name": "kota_brown", "partColors": ["#8c7666", "#c67c68"]},
            {"name": "sandstone_cobble", "partColors": ["#b98572", "#9e6856"]},
        ],
        [
            box([12.0, 0.34, 12.0], [0, 0.17, 0], 1),
            box([11.2, 0.38, 11.2], [0, 0.19, 0], 0),
        ],
    ))

    # 26. Interlocking Paver Apron / Footpath
    paver_mats = [
        m("#b56c58", "theme/brick_herringbone_paving", 0.86, 0.0),
        m("#c8c2b6", "theme/concrete_precast_clean", 0.84, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.paver_apron.a", "Interlocking Paver Footpath Apron",
        ["ground", "paver", "footpath", "class:default"],
        paver_mats,
        [
            {"name": "terracotta_paver", "partColors": ["#b56c58", "#c8c2b6"]},
            {"name": "grey_interlock", "partColors": ["#8d8f90", "#d0cac0"]},
            {"name": "sandstone_apron", "partColors": ["#c6846e", "#b07462"]},
        ],
        [
            box([8.0, 0.22, 3.6], [0, 0.11, 0], 0),
            box([8.0, 0.28, 0.34], [0, 0.14, 1.82], 1),
        ],
    ))

    # 27. Dressed Sandstone Retaining Wall
    rw_mats = [
        m("#bd7460", "theme/stone_sandstone_pink_carved", 0.88, 0.0),
        m("#d8b69e", "theme/stone_sandstone_pink_raw", 0.84, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.retaining_wall.a", "Pink Sandstone Retaining Wall",
        ["ground", "wall", "retaining", "class:default"],
        rw_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#bd7460", "#d8b69e"]},
            {"name": "grey_granite", "partColors": ["#787a7c", "#9c9ea0"]},
            {"name": "ochre_stone", "partColors": ["#c4926a", "#dec09e"]},
        ],
        [
            box([10.0, 1.55, 0.56], [0, 0.775, 0], 0),
            box([10.2, 0.18, 0.68], [0, 1.62, 0], 1),
            box([0.65, 1.75, 0.68], [-4.8, 0.875, 0], 1),
            box([0.65, 1.75, 0.68], [4.8, 0.875, 0], 1),
        ],
    ))

    # 28. Jaipur Pink-Sandstone Ceremonial Bazaar Arch
    arch_mats = [
        m("#cc7864", "theme/plaster_jaipur_pink_fresh", 0.82, 0.0),
        m("#f5f0e6", "theme/plaster_lime_white_fresh", 0.76, 0.0),
        m("#ffe28c", None, 0.20, 0.0, "#ffc244", 3.4),
        m("#d8a038", "theme/metal_brass_aged", 0.32, 0.80),
    ]
    arch_parts = [
        box([1.8, 5.4, 1.5], [-5.2, 2.7, 0], 0),
        box([1.8, 5.4, 1.5], [5.2, 2.7, 0], 0),
        box([2.05, 0.45, 1.75], [-5.2, 0.225, 0], 1),
        box([2.05, 0.45, 1.75], [5.2, 0.225, 0], 1),
        box([12.4, 1.35, 1.35], [0, 5.95, 0], 0),
        box([12.8, 0.28, 1.55], [0, 6.72, 0], 1),
        box([8.4, 0.52, 0.24], [0, 5.95, 0.72], 2),
        box([8.4, 0.52, 0.24], [0, 5.95, -0.72], 2),
        sphere(0.45, [-5.2, 7.2, 0], 1, seg=8),
        sphere(0.45, [5.2, 7.2, 0], 1, seg=8),
        sphere(0.58, [0, 7.35, 0], 3, seg=8),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.bazaar_arch.a", "Jaipur Pink Ceremonial Welcome Arch",
        ["street", "arch", "landmark", "class:detail"],
        arch_mats,
        [
            {"name": "jaipur_pink", "partColors": ["#cc7864", "#f5f0e6", "#ffe28c", "#d8a038"]},
            {"name": "sandstone_ochre", "partColors": ["#d49a6c", "#f6f0e4", "#ffea98", "#d8a038"]},
            {"name": "modern_white", "partColors": ["#ede7dc", "#c47460", "#cceeff", "#d8a038"]},
        ],
        arch_parts,
    ))

    # 29. JCTSL Bus Shelter with glowing light-box
    bus_mats = [
        m("#2a343d", "theme/metal_wrought_iron_dark", 0.50, 0.75),
        m("#c84438", "theme/plaster_jaipur_pink_fresh", 0.75, 0.15),
        m("#eef8ff", None, 0.18, 0.0, "#a8e0ff", 3.0),
        m("#78746c", "theme/concrete_precast_clean", 0.85, 0.0),
    ]
    bus_parts = [
        box([6.0, 0.20, 2.2], [0, 0.10, 0], 3),
        box([0.14, 2.8, 0.14], [-2.7, 1.5, -0.85], 0),
        box([0.14, 2.8, 0.14], [2.7, 1.5, -0.85], 0),
        box([0.14, 2.8, 0.14], [0.0, 1.5, -0.85], 0),
        box([6.2, 0.18, 2.4], [0, 2.95, 0.05], 1, rot=[0.08, 0, 0]),
        box([5.4, 1.75, 0.16], [0, 1.55, -0.88], 2),
        box([3.8, 0.12, 0.52], [-0.4, 0.58, -0.32], 0),
        box([0.12, 0.45, 0.44], [-1.9, 0.34, -0.32], 0),
        box([0.12, 0.45, 0.44], [1.1, 0.34, -0.32], 0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.bus_shelter.a", "JCTSL Jaipur Bus Shelter",
        ["street", "transit", "bus_shelter", "class:detail"],
        bus_mats,
        [
            {"name": "jctsl_pink", "partColors": ["#2a343d", "#c84438", "#eef8ff", "#78746c"]},
            {"name": "jctsl_blue", "partColors": ["#24303c", "#2b5d94", "#fff0c4", "#78746c"]},
            {"name": "jctsl_green", "partColors": ["#26322e", "#2d7c58", "#e8ffef", "#78746c"]},
        ],
        bus_parts,
    ))

    # 30. Glowing Commercial Neon Totem Pylon
    pylon_mats = [
        m("#242b33", "theme/metal_wrought_iron_dark", 0.45, 0.78),
        m("#d2f6ff", None, 0.18, 0.0, "#5ad4ff", 3.5),
        m("#ffe688", None, 0.18, 0.0, "#ffc444", 3.5),
        m("#8c8880", "theme/concrete_precast_clean", 0.84, 0.0),
    ]
    pylon_parts = [
        box([1.6, 0.45, 1.0], [0, 0.225, 0], 3),
        box([1.25, 7.0, 0.55], [0, 3.95, 0], 0),
        box([1.05, 2.4, 0.62], [0, 5.8, 0], 1),
        box([1.05, 1.6, 0.62], [0, 3.4, 0], 2),
        box([1.05, 1.1, 0.62], [0, 1.7, 0], 1),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.neon_pylon.a", "Tonk Rd Illuminated Totem Pylon",
        ["street", "signage", "neon", "lights", "class:default"],
        pylon_mats,
        [
            {"name": "cyan_amber", "partColors": ["#242b33", "#d2f6ff", "#ffe688", "#8c8880"]},
            {"name": "warm_gold", "partColors": ["#282422", "#ffe688", "#ffb866", "#8c8880"]},
            {"name": "emerald_white", "partColors": ["#222c28", "#b8ffd8", "#ffffff", "#8c8880"]},
        ],
        pylon_parts,
    ))

    # 31. Kothi Compound Gate with Glowing Pillar Lamps
    gate_mats = [
        m("#c67e6a", "theme/stone_sandstone_pink_carved", 0.85, 0.0),
        m("#22262c", "theme/metal_wrought_iron_dark", 0.52, 0.76),
        m("#ffe49a", None, 0.20, 0.0, "#ffbc42", 3.0),
        m("#f4efe6", "theme/plaster_lime_white_fresh", 0.78, 0.0),
    ]
    gate_parts = [
        box([0.75, 2.35, 0.75], [-2.5, 1.175, 0], 0),
        box([0.75, 2.35, 0.75], [2.5, 1.175, 0], 0),
        box([0.88, 0.16, 0.88], [-2.5, 2.42, 0], 3),
        box([0.88, 0.16, 0.88], [2.5, 2.42, 0], 3),
        sphere(0.22, [-2.5, 2.70, 0], 2, seg=8),
        sphere(0.22, [2.5, 2.70, 0], 2, seg=8),
        # Wrought iron gate leaves
        box([2.05, 1.65, 0.10], [-1.08, 1.05, 0], 1),
        box([2.05, 1.65, 0.10], [1.08, 1.05, 0], 1),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.compound_gate.a", "Malviya Kothi Sandstone Gate",
        ["street", "gate", "walls_gates", "class:default"],
        gate_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#c67e6a", "#22262c", "#ffe49a", "#f4efe6"]},
            {"name": "cream_stucco", "partColors": ["#ebe0ce", "#24282e", "#ffe49a", "#c67e6a"]},
            {"name": "modern_grey", "partColors": ["#84888c", "#1e2228", "#e8f6ff", "#e8eaec"]},
        ],
        gate_parts,
    ))

    # 32. Sandstone Roadside Tree Planter Surround
    pl_mats = [
        m("#c27662", "theme/stone_sandstone_pink_carved", 0.86, 0.0),
        m("#6c523e", "theme/ground_dry_earth_cracked", 0.94, 0.0),
        m("#42723c", "theme/plaster_mint_civil", 0.88, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.tree_planter.a", "Sandstone Avenue Tree Planter",
        ["street", "planter", "vegetation", "class:default"],
        pl_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#c27662", "#6c523e", "#42723c"]},
            {"name": "precast_grey", "partColors": ["#96948e", "#6c523e", "#487c40"]},
            {"name": "terracotta_brick", "partColors": ["#b4624c", "#6c523e", "#3d6e38"]},
        ],
        [
            box([2.2, 0.52, 2.2], [0, 0.26, 0], 0),
            box([1.8, 0.56, 1.8], [0, 0.28, 0], 1),
            sphere(0.65, [-0.35, 0.72, 0.25], 2, seg=6),
            sphere(0.55, [0.40, 0.68, -0.25], 2, seg=6),
        ],
    ))

    # 33. Vibrant Jaipur Roadside Chai & Samosa Stall
    chai_mats = [
        m("#8c5634", "theme/wood_teak_fresh", 0.78, 0.0),
        m("#cc3a32", "theme/fabric_striped_red_white", 0.88, 0.0),
        m("#c8cdd2", "theme/metal_ss_brushed_clean", 0.35, 0.78),
        m("#ffe48c", None, 0.20, 0.0, "#ffbe40", 3.2),
        m("#2a7e56", "theme/metal_tin_fading_green", 0.65, 0.25),
    ]
    chai_parts = [
        box([3.0, 0.95, 1.5], [0, 0.475, 0], 0),
        box([3.1, 0.12, 1.6], [0, 0.98, 0], 2),
        # 4 corner bamboo/iron posts
        cyl(0.06, 2.6, [-1.45, 1.3, -0.72], 4, seg=6),
        cyl(0.06, 2.6, [1.45, 1.3, -0.72], 4, seg=6),
        cyl(0.06, 2.6, [-1.45, 1.3, 0.72], 4, seg=6),
        cyl(0.06, 2.6, [1.45, 1.3, 0.72], 4, seg=6),
        # Sloped striped canopy
        box([3.5, 0.14, 2.4], [0, 2.68, 0.05], 1, rot=[0.14, 0, 0]),
        # Brass/SS tea kettle & warm hanging bulb
        cyl(0.24, 0.35, [-0.6, 1.20, 0.1], 2, seg=8),
        box([1.1, 0.52, 0.58], [0.65, 1.30, 0.1], 2),
        sphere(0.16, [0, 2.35, 0.2], 3, seg=6),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.chai_stall.a", "Jaipur Roadside Chai & Samosa Tapri",
        ["street", "market", "stall", "class:detail"],
        chai_mats,
        [
            {"name": "red_stripe", "partColors": ["#8c5634", "#cc3a32", "#c8cdd2", "#ffe48c", "#2a7e56"]},
            {"name": "green_stripe", "partColors": ["#7e4e30", "#2c8256", "#c8cdd2", "#ffe48c", "#c84638"]},
            {"name": "marigold_tarp", "partColors": ["#8c5634", "#e08a24", "#c8cdd2", "#ffe48c", "#2c548c"]},
        ],
        chai_parts,
    ))

    # 34. Wooden Thela Fruit / Flower Cart
    cart_mats = [
        m("#7c4e2c", "theme/wood_weathered_grey_dry", 0.85, 0.0),
        m("#262a30", "theme/metal_wrought_iron_dark", 0.55, 0.70),
        m("#e88c24", "theme/plaster_mustard_fresh", 0.85, 0.0),
        m("#3c843c", "theme/plaster_mint_civil", 0.85, 0.0),
        m("#c83b34", "theme/fabric_striped_marigold_pink", 0.88, 0.0),
    ]
    cart_parts = [
        box([2.2, 0.22, 1.3], [0, 0.78, 0], 0),
        cyl(0.36, 0.10, [-0.75, 0.36, 0.68], 1, seg=8, rot=[1.5708, 0, 0]),
        cyl(0.36, 0.10, [0.75, 0.36, 0.68], 1, seg=8, rot=[1.5708, 0, 0]),
        cyl(0.36, 0.10, [-0.75, 0.36, -0.68], 1, seg=8, rot=[1.5708, 0, 0]),
        cyl(0.36, 0.10, [0.75, 0.36, -0.68], 1, seg=8, rot=[1.5708, 0, 0]),
        # Produce mounds
        sphere(0.42, [-0.55, 1.08, 0], 2, seg=6),
        sphere(0.40, [0.05, 1.06, 0.1], 3, seg=6),
        sphere(0.38, [0.62, 1.05, -0.05], 4, seg=6),
        # Shade umbrella
        cyl(0.04, 1.45, [0, 1.55, 0], 1, seg=6),
        cone(1.15, 0.42, [0, 2.32, 0], 4, seg=8),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.fruit_cart.a", "Jaipur Roadside Fruit & Marigold Thela",
        ["street", "market", "cart", "class:detail"],
        cart_mats,
        [
            {"name": "marigold_citrus", "partColors": ["#7c4e2c", "#262a30", "#e88c24", "#3c843c", "#c83b34"]},
            {"name": "vegetable_green", "partColors": ["#72482a", "#262a30", "#d44632", "#2f7836", "#2c5c94"]},
            {"name": "mango_summer", "partColors": ["#825432", "#262a30", "#f0b428", "#488c3a", "#d86424"]},
        ],
        cart_parts,
    ))

    # 35. Roadside Peepal Chabutra & Vermilion Shrine
    chab_mats = [
        m("#c67b66", "theme/stone_sandstone_pink_carved", 0.85, 0.0),
        m("#f4efe6", "theme/stone_marble_white_honed", 0.55, 0.0),
        m("#d84c28", "theme/plaster_geru_fresh", 0.84, 0.0),
        m("#ffe088", None, 0.20, 0.0, "#ffaa30", 3.2),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.chabutra_shrine.a", "Roadside Sandstone Chabutra Shrine",
        ["street", "heritage", "shrine", "class:default"],
        chab_mats,
        [
            {"name": "pink_vermilion", "partColors": ["#c67b66", "#f4efe6", "#d84c28", "#ffe088"]},
            {"name": "marble_saffron", "partColors": ["#ebe5da", "#f8f6f0", "#e06224", "#ffe494"]},
            {"name": "ochre_shrine", "partColors": ["#cfa072", "#f4efe6", "#cc4426", "#ffe088"]},
        ],
        [
            box([3.2, 0.55, 3.2], [0, 0.275, 0], 0),
            box([2.8, 0.14, 2.8], [0, 0.62, 0], 1),
            box([1.35, 1.65, 1.25], [0, 1.50, -0.35], 2),
            box([0.65, 0.95, 0.20], [0, 1.32, 0.30], 3),
            cone(0.90, 1.05, [0, 2.85, -0.35], 0, seg=6),
        ],
    ))

    # 36. Arterial Road Median Planter Divider
    med_mats = [
        m("#d8d4ca", "theme/concrete_precast_clean", 0.84, 0.0),
        m("#e8b62c", "theme/plaster_mustard_fresh", 0.78, 0.0),
        m("#22262a", "theme/stone_slate_dark", 0.82, 0.0),
        m("#3c743a", "theme/plaster_mint_civil", 0.88, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.median_divider.a", "Arterial Median Planter Kerb",
        ["street", "roads", "median", "class:default"],
        med_mats,
        [
            {"name": "jaipur_yellow_black", "partColors": ["#d8d4ca", "#e8b62c", "#22262a", "#3c743a"]},
            {"name": "sandstone_green", "partColors": ["#c47c68", "#e8b62c", "#22262a", "#447e3e"]},
            {"name": "clean_concrete", "partColors": ["#c8c4bc", "#f2f0e8", "#2a2e32", "#386e38"]},
        ],
        [
            box([8.0, 0.42, 1.05], [0, 0.21, 0], 0),
            box([2.0, 0.46, 1.09], [-2.0, 0.23, 0], 1),
            box([2.0, 0.46, 1.09], [2.0, 0.23, 0], 2),
            sphere(0.45, [-2.2, 0.65, 0], 3, seg=6),
            sphere(0.48, [0.0, 0.68, 0], 3, seg=6),
            sphere(0.45, [2.2, 0.65, 0], 3, seg=6),
        ],
    ))

    print(f"Generated {len(created)} recipes in {OUT_DIR}")


if __name__ == "__main__":
    main()
