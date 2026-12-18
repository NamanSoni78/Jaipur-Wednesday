#!/usr/bin/env python3
"""
P5W19 v4 GTA-6 Quality Overhaul — 45 Richly Articulated Jaipur Recipes
in public/assets/objects/catalog/handmade_p5w19/:
  - Uses 16 custom 64x64 PBR textures under tex/handmade_p5w19/ with proper UV tiling
  - Deep 3D architectural relief on ALL 4 facades (carved plinths, framed mullion windows,
    projecting sills + chhajja hoods, cantilevered jali/iron balconies, shopfront arcades
    with corrugated shutters, striped awnings, glowing Jaipur/coaching signboards,
    crenellated/coped parapets, rooftop mumties, Sintex tanks, solar panels, chhatris)
  - 5 Hero Landmarks (class:hero): WTP Twin-Wing, Gaurav Tower Plaza, Shri Kali Mata Mandir,
    Behlol Khan Masjid, Gopalpura Coaching Hub Tower
  - 4 Ground-Reshaping Paving & Boundary Recipes: interlocking paver sidewalks, Kota plazas,
    Jaipur compound walls with iron grills, bougainvillea street planters
  - All rotations in DEGREES per PART1-OBJECT-SPEC.md
"""
import json
import math
import sys
from pathlib import Path

REPO = Path("/tmp/Jaipur-Wednesday")
OUT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w19"
OUT_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "tools/objects"))
import _geom  # noqa: E402


def m(color, tex=None, rough=0.82, metal=0.0, emissive=None, em_int=None):
    d = {"color": color, "roughness": rough, "metalness": metal}
    if tex:
        d["tex"] = tex
    if emissive:
        d["emissive"] = emissive
        d["emissiveIntensity"] = em_int if em_int is not None else 2.2
    return d


def box(size, pos, mat, rot=None, uv=None):
    p = {
        "op": "box",
        "size": [round(float(x), 3) for x in size],
        "pos": [round(float(x), 3) for x in pos],
        "mat": int(mat),
    }
    if rot:
        p["rot"] = [round(float(x), 2) for x in rot]
    if uv:
        p["uv"] = {"scale": [round(float(uv[0]), 2), round(float(uv[1]), 2)]}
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
        p["rot"] = [round(float(x), 2) for x in rot]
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


def lathe(profile, pos, mat, seg=12):
    return {
        "op": "lathe",
        "profile": [[round(float(r), 3), round(float(y), 3)] for r, y in profile],
        "pos": [round(float(x), 3) for x in pos],
        "seg": int(seg),
        "mat": int(mat),
    }


def compute_bbox(parts):
    min_x = min_y = min_z = 1e9
    max_x = max_y = max_z = -1e9
    for p in parts:
        ab = _geom.part_aabb(p)
        if ab is None:
            continue
        min_x = min(min_x, ab.lo[0]); max_x = max(max_x, ab.hi[0])
        min_y = min(min_y, ab.lo[1]); max_y = max(max_y, ab.hi[1])
        min_z = min(min_z, ab.lo[2]); max_z = max(max_z, ab.hi[2])
    w = math.ceil(max(0.2, 2.0 * max(abs(min_x), abs(max_x))) * 100.0) / 100.0
    h = math.ceil(max(0.2, max_y) * 100.0) / 100.0
    d = math.ceil(max(0.2, 2.0 * max(abs(min_z), abs(max_z))) * 100.0) / 100.0
    return [round(w, 2), round(h, 2), round(d, 2)]


def write_recipe(rid, label, tags, materials, variants, parts, notes="P5W19 v4 Malviya Nagar & Gopalpura GTA-6 recipe"):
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


# 12-material rich architectural PBR palette (all textured with custom handmade_p5w19/* + theme/*):
#  0: main facade wall (textured & UV-tiled)
#  1: carved sandstone plinth / arcade columns
#  2: cornice / chhajja / sill / parapet coping trim
#  3: mullioned dark architectural glass (glass_window_mullion or glass_curtain_wtp)
#  4: warm glowing night mullioned window (window_lit_warm)
#  5: wrought iron / railing / frames / AC grill
#  6: striped shop awning / accent fabric
#  7: glowing Jaipur bazaar or coaching signboard (sign_bazaar_jaipur or sign_coaching_hub)
#  8: rooftop concrete / mumty / AC box
#  9: water tank / blue industrial metal
# 10: corrugated rolling shop shutter (shutter_corrugated)
# 11: carved sandstone jali screen (jali_sandstone)
def v4_bldg_mats(
    wall_hex="#f6ebe2", wall_tex="handmade_p5w19/jaipur_pink_ashlar",
    plinth_hex="#f0dfd4", plinth_tex="handmade_p5w19/sandstone_carved_plinth",
    trim_hex="#f5efe4", trim_tex="theme/plaster_lime_white_fresh",
    glass_tex="handmade_p5w19/glass_window_mullion", glass_hex="#e6f0fa",
    lit_hex="#ffdf9a", lit_em="#ffbc4c", lit_int=2.2,
    iron_hex="#262b32",
    awning_hex="#d44a3c", awning_tex="theme/fabric_striped_red_white",
    sign_tex="handmade_p5w19/sign_bazaar_jaipur", sign_hex="#ffffff", sign_em="#ffd27a", sign_int=2.4,
    roof_hex="#ded8cc",
    tank_hex="#2c6fa8",
    shutter_hex="#e4e8ec",
    jali_hex="#f4e6dc",
):
    return [
        m(wall_hex, wall_tex, 0.84, 0.0),
        m(plinth_hex, plinth_tex, 0.86, 0.0),
        m(trim_hex, trim_tex, 0.78, 0.0),
        m(glass_hex, glass_tex, 0.14, 0.35),
        m(lit_hex, "handmade_p5w19/window_lit_warm", 0.25, 0.0, lit_em, lit_int),
        m(iron_hex, "theme/metal_wrought_iron_dark", 0.52, 0.75),
        m(awning_hex, awning_tex, 0.88, 0.0),
        m(sign_hex, sign_tex, 0.22, 0.0, sign_em, sign_int),
        m(roof_hex, "handmade_p5w19/modern_stucco_cream", 0.86, 0.0),
        m(tank_hex, "handmade_p5w19/corrugated_industrial_blue", 0.45, 0.25),
        m(shutter_hex, "handmade_p5w19/shutter_corrugated", 0.58, 0.42),
        m(jali_hex, "handmade_p5w19/jali_sandstone", 0.85, 0.0),
    ]


def v4_bldg_variants(base_mats, w1, p1, a1, s1, w2, p2, a2, s2):
    c0 = [x["color"] for x in base_mats]
    c1 = list(c0); c1[0] = w1; c1[1] = p1; c1[6] = a1; c1[7] = s1
    c2 = list(c0); c2[0] = w2; c2[1] = p2; c2[6] = a2; c2[7] = s2
    return [
        {"name": "jaipur_warm", "partColors": c0},
        {"name": "modern_south", "partColors": c1},
        {"name": "sandstone_ochre", "partColors": c2},
    ]


def build_v4_building(
    w, d, floors, floor_h=3.15,
    shopfront=True, corner=False, balconies=True,
    glass_bay=False, roof_mumty=True, industrial=False,
    heritage_chhatri=False, hospital_cross=False,
    jharokha=False,
):
    """
    Build a deeply articulated GTA-6-grade 4-wall Jaipur building within class:detail (<=1200 tris).
    Every wall is UV-tiled; every facade has framed mullion windows + projecting sills + chhajjas;
    commercial fronts have colonnaded arcades, rolling shutters, glowing signboards, and 16-deg awnings;
    rooftops have 4-sided coped parapets, corner piers, mumties, water tanks, and chhatris.
    """
    parts = []
    plinth_h = 0.62 if not industrial else 0.48
    total_body_h = floors * floor_h

    # 1. Carved stepped sandstone plinth & front steps (sits solidly at y=0)
    parts.append(box([w + 0.42, plinth_h, d + 0.42], [0, plinth_h * 0.5, 0], 1, uv=[max(2, round(w / 2.2)), 1]))
    parts.append(box([w + 0.52, 0.12, d + 0.52], [0, plinth_h + 0.04, 0], 2))  # plinth lip molding
    step_w = min(w * 0.42, 4.0)
    parts.append(box([step_w, plinth_h * 0.55, 0.62], [0, plinth_h * 0.275, d * 0.5 + 0.44], 1, uv=[2, 1]))

    # 2. Main UV-tiled 4-wall core massing
    uv_wx = max(2, round(w / 3.2))
    uv_wy = max(2, round(total_body_h / 3.0))
    parts.append(box([w, total_body_h, d], [0, plinth_h + total_body_h * 0.5, 0], 0, uv=[uv_wx, uv_wy]))

    # 3. Articulated corner pilasters with bases & capitals
    pil_s = min(0.48, max(0.32, w * 0.048))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box(
                [pil_s, total_body_h + 0.24, pil_s],
                [sx * (w * 0.5 - pil_s * 0.22), plinth_h + total_body_h * 0.5 + 0.06, sz * (d * 0.5 - pil_s * 0.22)],
                2,
            ))

    # 4. Crisp horizontal floor string-courses / cornice bands around all 4 walls
    for fl in range(1, floors + 1):
        by = plinth_h + fl * floor_h
        proj = 0.36 if fl == floors else 0.26
        bh = 0.26 if fl == floors else 0.18
        parts.append(box([w + proj, bh, d + proj], [0, by, 0], 2))

    # 5. Ground-floor shopfront arcade (with rolling shutters, vitrines, columns, signage, 16-deg awnings)
    if shopfront:
        gf_h = floor_h - 0.32
        gf_y = plinth_h + gf_h * 0.5
        n_shops = max(2, min(4, int(w // 3.4)))
        shop_span = (w * 0.86) / n_shops
        for si in range(n_shops):
            sx_pos = -w * 0.43 + (si + 0.5) * shop_span
            # Alternate glazed open shop vitrine (with warm glow) & corrugated rolling shutter
            if si % 2 == 0:
                parts.append(box([shop_span * 0.82, gf_h * 0.74, 0.18], [sx_pos, gf_y - 0.10, d * 0.5 + 0.05], 4, uv=[2, 1]))
            else:
                parts.append(box([shop_span * 0.82, gf_h * 0.76, 0.18], [sx_pos, gf_y - 0.08, d * 0.5 + 0.05], 10, uv=[1, 1]))
        # Arcade columns between shops
        for ci in range(n_shops + 1):
            cx = -w * 0.43 + ci * shop_span
            parts.append(box([0.34, gf_h, 0.42], [cx, gf_y, d * 0.5 + 0.16], 1))
        # Glowing Jaipur / Coaching shopfront fascia signboard
        fascia_y = plinth_h + floor_h - 0.34
        parts.append(box([w * 0.90, 0.68, 0.30], [0, fascia_y, d * 0.5 + 0.18], 7, uv=[max(2, round(w / 4.2)), 1]))
        # 16-degree sloped striped fabric shop awning projecting over footpath
        parts.append(box([w * 0.88, 0.10, 1.18], [0, fascia_y - 0.48, d * 0.5 + 0.68], 6, rot=[16, 0, 0], uv=[max(2, round(w / 2.0)), 1]))

        if corner:
            # Wrap arcade around +X street facade too
            parts.append(box([0.18, gf_h * 0.74, d * 0.40], [w * 0.5 + 0.05, gf_y - 0.10, d * 0.21], 4, uv=[2, 1]))
            parts.append(box([0.18, gf_h * 0.74, d * 0.38], [w * 0.5 + 0.05, gf_y - 0.10, -d * 0.21], 10, uv=[1, 1]))
            parts.append(box([0.30, 0.68, d * 0.86], [w * 0.5 + 0.18, fascia_y, 0], 7, uv=[2, 1]))
            parts.append(box([1.12, 0.10, d * 0.84], [w * 0.5 + 0.64, fascia_y - 0.48, 0], 6, rot=[0, 0, -16], uv=[2, 1]))
    elif not industrial:
        # Residential carved porch canopy, double door & flanking sandstone pillars
        door_h = min(2.45, floor_h * 0.80)
        parts.append(box([1.55, door_h, 0.18], [0, plinth_h + door_h * 0.5, d * 0.5 + 0.05], 5))
        porch_w = min(w * 0.46, 4.2)
        parts.append(box([porch_w, 0.22, 1.35], [0, plinth_h + door_h + 0.18, d * 0.5 + 0.68], 2))
        parts.append(box([0.28, door_h + 0.1, 0.28], [-porch_w * 0.44, plinth_h + door_h * 0.5, d * 0.5 + 1.12], 1))
        parts.append(box([0.28, door_h + 0.1, 0.28], [porch_w * 0.44, plinth_h + door_h * 0.5, d * 0.5 + 1.12], 1))
        if hospital_cross:
            parts.append(box([min(w * 0.62, 6.8), 0.82, 0.30], [0, plinth_h + floor_h - 0.2, d * 0.5 + 0.25], 7, uv=[2, 1]))
            parts.append(box([0.46, 1.45, 0.22], [0, plinth_h + floor_h + 1.15, d * 0.5 + 0.15], 6))
            parts.append(box([1.45, 0.46, 0.22], [0, plinth_h + floor_h + 1.15, d * 0.5 + 0.15], 6))

    # 6. Upper floors: articulated mullion windows + sills + chhajjas + balconies + jharokhas
    # Keep tri count safely under 1200 (<= ~95 boxes total)
    n_bays_x = max(2, min(4, int(w // 3.8)))
    n_bays_z = max(1, min(3, int(d // 4.5)))
    start_fl = 1 if (shopfront or hospital_cross) else 0

    for fl in range(start_fl, floors):
        fy = plinth_h + fl * floor_h
        win_y = fy + floor_h * 0.54
        win_h = min(1.62, floor_h * 0.50)
        win_w = min(1.75, (w * 0.72) / n_bays_x)

        if glass_bay:
            # Continuous modern curtain-wall glass bay with vertical architectural fins
            uv_gx = max(2, round(w / 2.4))
            parts.append(box([w * 0.86, win_h + 0.48, 0.20], [0, win_y, d * 0.5 + 0.06], 3, uv=[uv_gx, 1]))
            parts.append(box([w * 0.82, win_h + 0.30, 0.16], [0, win_y, -d * 0.5 - 0.05], 3, uv=[uv_gx, 1]))
            # Warm lit interior band on alternating floors
            if fl % 2 == 1:
                parts.append(box([w * 0.34, win_h * 0.82, 0.24], [w * 0.18, win_y, d * 0.5 + 0.07], 4, uv=[2, 1]))
            # Side curtain-wall strips
            parts.append(box([0.18, win_h + 0.36, d * 0.78], [w * 0.5 + 0.06, win_y, 0], 3, uv=[max(2, round(d / 2.6)), 1]))
            parts.append(box([0.18, win_h + 0.36, d * 0.78], [-w * 0.5 - 0.06, win_y, 0], 3, uv=[max(2, round(d / 2.6)), 1]))
            # Projecting aluminum sun-fin overhang
            parts.append(box([w * 0.90, 0.14, 0.52], [0, win_y + win_h * 0.5 + 0.24, d * 0.5 + 0.24], 2))
        else:
            # Front (+Z) articulated windows with sills + chhajja hoods
            if floors >= 4 or w >= 15.5:
                parts.append(box([w * 0.78, win_h, 0.16], [0, win_y, d * 0.5 + 0.05], 4 if fl % 2 == 1 else 3, uv=[n_bays_x, 1]))
                parts.append(box([w * 0.82, 0.12, 0.28], [0, win_y - win_h * 0.5 - 0.06, d * 0.5 + 0.12], 2))
                parts.append(box([w * 0.86, 0.14, 0.52], [0, win_y + win_h * 0.5 + 0.08, d * 0.5 + 0.24], 2))
            else:
                for bi in range(n_bays_x):
                    bx = -w * 0.36 + (bi + 0.5) * (w * 0.72 / n_bays_x)
                    is_lit = ((fl + bi) % 3 == 0)
                    wmat = 4 if is_lit else 3
                    parts.append(box([win_w, win_h, 0.16], [bx, win_y, d * 0.5 + 0.05], wmat))
                    # Projecting stone sill + chhajja hood
                    parts.append(box([win_w + 0.24, 0.12, 0.28], [bx, win_y - win_h * 0.5 - 0.06, d * 0.5 + 0.12], 2))
                    parts.append(box([win_w + 0.36, 0.14, 0.52], [bx, win_y + win_h * 0.5 + 0.08, d * 0.5 + 0.24], 2))

            # Back (-Z) articulated window band (saves boxes while keeping rear rich)
            parts.append(box([w * 0.72, win_h, 0.14], [0, win_y, -d * 0.5 - 0.04], 3 if fl % 2 == 0 else 4, uv=[n_bays_x, 1]))
            parts.append(box([w * 0.76, 0.12, 0.36], [0, win_y + win_h * 0.5 + 0.06, -d * 0.5 - 0.16], 2))

            # Side (+X, -X) articulated mullioned window strips with chhajjas (NEVER blank side walls!)
            for sx in (1, -1):
                parts.append(box([0.16, win_h, d * 0.70], [sx * (w * 0.5 + 0.05), win_y, 0], 4 if (fl + (1 if sx > 0 else 0)) % 3 == 0 else 3, uv=[n_bays_z, 1]))
                parts.append(box([0.42, 0.12, d * 0.74], [sx * (w * 0.5 + 0.18), win_y + win_h * 0.5 + 0.06, 0], 2))

            # Projecting cantilevered balcony on front (+Z)
            if balconies and fl >= 1 and w >= 7.5:
                bal_w = min(w * 0.56, 6.2)
                bal_d = 1.10
                # Slab + jali/iron balustrade + top handrail
                parts.append(box([bal_w, 0.16, bal_d], [0, fy + 0.08, d * 0.5 + bal_d * 0.5], 2))
                bal_mat = 11 if (jharokha or heritage_chhatri) else 5
                parts.append(box([bal_w - 0.08, 0.92, 0.12], [0, fy + 0.62, d * 0.5 + bal_d - 0.06], bal_mat, uv=[max(2, round(bal_w / 1.5)), 1]))
                parts.append(box([bal_w, 0.08, 0.14], [0, fy + 1.08, d * 0.5 + bal_d - 0.06], 2))
                # Side railing returns
                parts.append(box([0.10, 0.92, bal_d], [-bal_w * 0.5 + 0.05, fy + 0.62, d * 0.5 + bal_d * 0.5], bal_mat))
                parts.append(box([0.10, 0.92, bal_d], [bal_w * 0.5 - 0.05, fy + 0.62, d * 0.5 + bal_d * 0.5], bal_mat))

            # Heritage Jharokha projecting bay on fl==1
            if jharokha and fl == 1 and w >= 8.0:
                parts.append(box([2.2, 0.22, 0.95], [0, fy + 0.25, d * 0.5 + 0.48], 1))
                parts.append(box([2.0, 1.85, 0.82], [0, fy + 1.28, d * 0.5 + 0.42], 11, uv=[2, 2]))
                parts.append(box([2.35, 0.18, 1.05], [0, fy + 2.28, d * 0.5 + 0.52], 2))
                parts.append(cone(1.15, 0.68, [0, fy + 2.70, d * 0.5 + 0.46], 1, seg=6))

            # Exterior split-AC unit on front-right
            if not industrial and fl == 1:
                parts.append(box([0.78, 0.54, 0.34], [w * 0.38, fy + 1.35, d * 0.5 + 0.18], 8))

    # 7. Rooftop skyline: 4-sided raised parapet wall with coping, corner piers, mumty, Sintex tank, solar, chhatri
    roof_y = plinth_h + total_body_h
    if industrial:
        # Pitched corrugated blue industrial gable roof + ridge vent
        parts.append(box([w + 0.5, 0.22, d * 0.55], [0, roof_y + 0.82, d * 0.26], 9, rot=[16, 0, 0], uv=[max(2, round(w / 2.5)), 2]))
        parts.append(box([w + 0.5, 0.22, d * 0.55], [0, roof_y + 0.82, -d * 0.26], 9, rot=[-16, 0, 0], uv=[max(2, round(w / 2.5)), 2]))
        parts.append(box([w + 0.3, 0.32, 0.42], [0, roof_y + 1.62, 0], 2))
    else:
        par_h = 1.05
        par_mat = 11 if (jharokha or heritage_chhatri) else 1
        # 4-sided parapet walls (never a flat box top!)
        parts.append(box([w + 0.16, par_h, 0.24], [0, roof_y + par_h * 0.5, d * 0.5 - 0.04], par_mat, uv=[max(3, round(w / 2.0)), 1]))
        parts.append(box([w + 0.16, par_h, 0.24], [0, roof_y + par_h * 0.5, -d * 0.5 + 0.04], 1, uv=[max(3, round(w / 2.0)), 1]))
        parts.append(box([0.24, par_h, d - 0.24], [w * 0.5 - 0.04, roof_y + par_h * 0.5, 0], 1, uv=[max(2, round(d / 2.0)), 1]))
        parts.append(box([0.24, par_h, d - 0.24], [-w * 0.5 + 0.04, roof_y + par_h * 0.5, 0], 1, uv=[max(2, round(d / 2.0)), 1]))
        # Crisp white stone coping along front parapet + corner finials
        parts.append(box([w + 0.30, 0.14, 0.36], [0, roof_y + par_h + 0.06, d * 0.5 - 0.04], 2))
        for sx in (-1, 1):
            parts.append(box([0.52, par_h + 0.38, 0.52], [sx * (w * 0.5 - 0.12), roof_y + (par_h + 0.38) * 0.5, d * 0.5 - 0.12], 2))

        if roof_mumty and w >= 6.5:
            mw = min(3.4, w * 0.30)
            md = min(3.4, d * 0.30)
            parts.append(box([mw, 2.45, md], [-w * 0.20, roof_y + 1.225, -d * 0.18], 8, uv=[2, 1]))
            parts.append(box([mw + 0.38, 0.20, md + 0.38], [-w * 0.20, roof_y + 2.52, -d * 0.18], 2))
            # Blue Sintex water tank on brick stand
            parts.append(box([1.1, 0.35, 1.1], [w * 0.24, roof_y + 0.175, -d * 0.20], 1))
            parts.append(cyl(0.60, 1.22, [w * 0.24, roof_y + 0.96, -d * 0.20], 9, seg=8))
            # Rooftop solar panel rack
            if w >= 10.0:
                parts.append(box([2.8, 0.10, 1.5], [w * 0.18, roof_y + 0.68, d * 0.15], 3, rot=[22, 0, 0]))

        if heritage_chhatri:
            # Iconic Jaipur rooftop sandstone Chhatri pavilion (4 pillars + cornice + ribbed dome + brass kalash)
            ch_y = roof_y
            for px in (-1.05, 1.05):
                for pz in (-1.05, 1.05):
                    parts.append(cyl(0.14, 2.25, [px, ch_y + 1.125, pz], 2, seg=6))
            parts.append(box([2.95, 0.22, 2.95], [0, ch_y + 2.34, 0], 1))
            parts.append(lathe([[1.22, 0.0], [1.28, 0.45], [0.95, 1.05], [0.42, 1.48], [0.12, 1.72], [0.0, 1.98]], [0, ch_y + 2.42, 0], 2, seg=10))

    return parts


def build_hero_landmarks():
    """Author 5 unmistakable class:hero Jaipur landmarks for z24."""
    created = []

    # 1. World Trade Park (WTP) Twin-Wing Iconic Slanted Sapphire-Glass Mall (c15_17)
    wtp_mats = [
        m("#eef6ff", "handmade_p5w19/glass_curtain_wtp", 0.10, 0.45),     # 0: iconic blue curtain glass
        m("#e4e8ee", "handmade_p5w19/modern_stucco_cream", 0.72, 0.10),   # 1: white composite cladding
        m("#c8d0d8", "handmade_p5w19/kota_stone_plaza", 0.55, 0.0),       # 2: grand Kota stone plaza base
        m("#80e8ff", None, 0.15, 0.0, "#38d0ff", 3.4),                    # 3: glowing cyan architectural LED ribs
        m("#ffe688", None, 0.18, 0.0, "#ffbe3c", 3.2),                    # 4: warm gold atrium & WTP signage glow
        m("#222b36", "theme/metal_wrought_iron_dark", 0.40, 0.80),        # 5: dark structural steel truss
    ]
    wtp_parts = [
        # Grand stepped Kota stone forecourt plaza + solid grounded 2-story mall podium (anchors tilted wings!)
        box([25.8, 0.90, 17.8], [0, 0.45, 0], 2, uv=[8, 6]),
        box([24.0, 3.20, 14.8], [0, 2.05, 0], 1, uv=[8, 2]),
        box([24.4, 0.36, 15.2], [0, 3.70, 0], 5),
        box([14.0, 0.42, 2.4], [0, 0.21, 9.3], 2, uv=[5, 1]),
        # Left slanted sapphire-glass wing (tilted dramatically!)
        box([9.2, 17.5, 13.8], [-6.8, 9.4, 0], 0, rot=[0, 0, -9], uv=[4, 6]),
        box([9.6, 0.45, 14.2], [-6.8, 9.4, 0], 1, rot=[0, 0, -9]),
        box([9.8, 0.42, 14.4], [-8.0, 18.0, 0], 1, rot=[0, 0, -9]),
        # Right slanted sapphire-glass wing (mirrored dramatic tilt!)
        box([9.2, 17.5, 13.8], [6.8, 9.4, 0], 0, rot=[0, 0, 9], uv=[4, 6]),
        box([9.6, 0.45, 14.2], [6.8, 9.4, 0], 1, rot=[0, 0, 9]),
        box([9.8, 0.42, 14.4], [8.0, 18.0, 0], 1, rot=[0, 0, 9]),
        # Iconic elevated central glass sky-bridge connecting twin wings
        box([9.2, 4.4, 8.8], [0, 11.8, 0], 0, uv=[4, 2]),
        box([9.6, 0.38, 9.2], [0, 9.5, 0], 5),
        box([9.6, 0.38, 9.2], [0, 14.1, 0], 1),
        # Ground-floor glowing mall atrium & grand glass canopy
        box([8.4, 5.2, 11.2], [0, 3.3, -0.5], 4, uv=[3, 2]),
        box([10.5, 0.32, 4.2], [0, 5.9, 6.8], 5),
        # Glowing cyan vertical LED architectural accent ribs on front facade
        box([0.32, 17.2, 0.35], [-10.4, 9.3, 7.1], 3, rot=[0, 0, -9]),
        box([0.32, 17.2, 0.35], [-3.2, 9.3, 7.1], 3, rot=[0, 0, -9]),
        box([0.32, 17.2, 0.35], [3.2, 9.3, 7.1], 3, rot=[0, 0, 9]),
        box([0.32, 17.2, 0.35], [10.4, 9.3, 7.1], 3, rot=[0, 0, 9]),
        # Illuminated WTP crown fascia sign on sky-bridge
        box([7.8, 1.35, 0.40], [0, 12.2, 4.55], 4),
        box([8.2, 0.24, 0.48], [0, 13.0, 4.55], 3),
        # Rooftop glass dome accent
        lathe([[3.2, 0.0], [3.0, 0.8], [2.1, 1.7], [0.8, 2.3], [0.0, 2.5]], [0, 14.2, 0], 0, seg=12),
    ]
    created.append(write_recipe(
        "handmade_p5w19.landmark.wtp_twin_wing.a", "World Trade Park Iconic Twin-Wing Mall",
        ["building", "landmark", "mall", "wtp", "class:hero"],
        wtp_mats,
        [
            {"name": "wtp_sapphire", "partColors": [x["color"] for x in wtp_mats]},
            {"name": "wtp_twilight", "partColors": ["#d6ecff", "#dde4ec", "#c4ccd4", "#58e0ff", "#ffd468", "#1e2630"]},
            {"name": "wtp_gold_accent", "partColors": ["#e8f2fc", "#eee6d8", "#d0c8bc", "#ffdc78", "#ffe494", "#28282c"]},
        ],
        wtp_parts,
        notes="Hero landmark: iconic World Trade Park (WTP) slanted twin blue-glass wings & sky-bridge in Malviya Nagar (c15_17).",
    ))

    # 2. Gaurav Tower (GT) Grand Jaipur Sandstone Plaza & Archway (c15_17)
    gt_mats = [
        m("#f4e2d4", "handmade_p5w19/jaipur_pink_ashlar", 0.80, 0.0),      # 0: Jaipur pink sandstone
        m("#f8f2e8", "theme/plaster_lime_white_fresh", 0.74, 0.0),         # 1: white marble/lime trim
        m("#e6f2ff", "handmade_p5w19/glass_curtain_wtp", 0.14, 0.35),      # 2: retail atrium glass
        m("#ffe086", "handmade_p5w19/sign_bazaar_jaipur", 0.20, 0.0, "#ffbe44", 3.0),  # 3: glowing GT signage
        m("#c8d0d0", "handmade_p5w19/kota_stone_plaza", 0.58, 0.0),        # 4: plaza floor
        m("#d8a038", "theme/metal_brass_aged", 0.30, 0.85),                # 5: brass finials
    ]
    gt_parts = [
        box([19.0, 0.65, 13.5], [0, 0.325, 0], 4, uv=[6, 4]),
        # Main 3-storey Jaipur sandstone shopping block
        box([17.6, 10.2, 11.4], [0, 5.75, -0.4], 0, uv=[6, 3]),
        box([18.2, 0.32, 12.0], [0, 4.1, -0.4], 1),
        box([18.2, 0.32, 12.0], [0, 7.5, -0.4], 1),
        box([18.4, 0.38, 12.2], [0, 10.95, -0.4], 1),
        # Central glazed atrium bay + glowing GT marquee
        box([7.4, 8.8, 1.2], [0, 5.2, 5.3], 2, uv=[3, 3]),
        box([9.2, 1.35, 0.55], [0, 10.2, 5.95], 3, uv=[3, 1]),
        # Flanking side glass shopfront bays
        box([4.2, 3.0, 0.30], [-6.0, 2.25, 5.35], 2, uv=[2, 1]),
        box([4.2, 3.0, 0.30], [6.0, 2.25, 5.35], 2, uv=[2, 1]),
        box([4.4, 0.72, 0.32], [-6.0, 4.1, 5.50], 3, uv=[2, 1]),
        box([4.4, 0.72, 0.32], [6.0, 4.1, 5.50], 3, uv=[2, 1]),
        # Twin corner octagonal sandstone chhatri towers
        box([3.0, 12.4, 3.0], [-7.8, 6.85, 4.4], 0, uv=[2, 4]),
        box([3.0, 12.4, 3.0], [7.8, 6.85, 4.4], 0, uv=[2, 4]),
        lathe([[1.4, 0.0], [1.45, 0.5], [1.0, 1.2], [0.3, 1.7], [0.0, 2.1]], [-7.8, 13.1, 4.4], 1, seg=10),
        lathe([[1.4, 0.0], [1.45, 0.5], [1.0, 1.2], [0.3, 1.7], [0.0, 2.1]], [7.8, 13.1, 4.4], 1, seg=10),
        # Central clock/sign crown pavilion
        box([4.6, 2.6, 2.6], [0, 12.3, 4.2], 0, uv=[2, 1]),
        box([3.6, 1.2, 0.30], [0, 12.4, 5.55], 3),
        lathe([[1.8, 0.0], [1.85, 0.6], [1.2, 1.4], [0.4, 1.9], [0.0, 2.4]], [0, 13.65, 4.2], 5, seg=10),
    ]
    created.append(write_recipe(
        "handmade_p5w19.landmark.gt_plaza_arch.a", "Gaurav Tower (GT) Jaipur Plaza",
        ["building", "landmark", "mall", "gt", "class:hero"],
        gt_mats,
        [
            {"name": "gt_pink_classic", "partColors": [x["color"] for x in gt_mats]},
            {"name": "gt_sandstone_gold", "partColors": ["#ecd2b0", "#f8f2e8", "#e2f0fc", "#ffe490", "#c8d0d0", "#e0a838"]},
            {"name": "gt_festive_night", "partColors": ["#f0dcd2", "#ffffff", "#d8ecff", "#ffdf78", "#c8d0d0", "#e8b440"]},
        ],
        gt_parts,
        notes="Hero landmark: Gaurav Tower (GT) Jaipur sandstone plaza with twin corner chhatris & illuminated crown (c15_17).",
    ))

    # 3. Shri Kali Mata Mandir — 5-Tier Nagara Shikhara & Pillared Mandapa (c14_16 at 1621.1, 2471.6)
    tem_mats = [
        m("#f2dad0", "handmade_p5w19/sandstone_carved_plinth", 0.82, 0.0),  # 0: Dholpur pink sandstone
        m("#e8e2d8", "handmade_p5w19/marble_makrana_soft", 0.74, 0.0),      # 1: Makrana warm marble
        m("#f0c696", "handmade_p5w19/ochre_plaster_worn", 0.78, 0.0),       # 2: carved sandstone ochre
        m("#e6aa34", "theme/metal_brass_aged", 0.25, 0.88),                 # 3: gilded brass kalash/trishul
        m("#ffde84", None, 0.18, 0.0, "#ff9824", 3.4),                      # 4: warm glowing garbhagriha sanctum
        m("#e85820", "theme/fabric_striped_marigold_pink", 0.88, 0.0),               # 5: saffron dhwaja temple flag
    ]
    tem_parts = [
        # Elevated red-sandstone Jagati plinth + broad entrance stairs
        box([14.4, 1.35, 14.4], [0, 0.675, 0], 0, uv=[5, 1]),
        box([14.8, 0.18, 14.8], [0, 1.40, 0], 1),
        box([5.2, 0.90, 1.4], [0, 0.45, 7.6], 1),
        box([5.2, 0.45, 0.9], [0, 0.225, 8.5], 0),
        # Garbhagriha sanctum hall (rear) with glowing darshan doorway
        box([7.6, 5.2, 7.6], [0, 4.0, -2.0], 0, uv=[3, 2]),
        box([2.6, 3.2, 0.4], [0, 3.1, 1.85], 4),
        # 5-tier stepped Nagara Shikhara tower above Garbhagriha
        box([6.6, 1.8, 6.6], [0, 7.5, -2.0], 2, uv=[3, 1]),
        box([5.4, 1.8, 5.4], [0, 9.3, -2.0], 0, uv=[3, 1]),
        box([4.2, 1.7, 4.2], [0, 11.05, -2.0], 2, uv=[2, 1]),
        box([3.0, 1.5, 3.0], [0, 12.65, -2.0], 0, uv=[2, 1]),
        box([2.0, 1.1, 2.0], [0, 13.95, -2.0], 1),
        # Carved Amalaka disk + Golden Kalash + Trishul spire (lathe!)
        lathe([[1.35, 0.0], [1.45, 0.35], [1.10, 0.65], [0.55, 0.85], [0.78, 1.25], [0.35, 1.75], [0.12, 2.2], [0.0, 3.1]], [0, 14.5, -2.0], 3, seg=12),
        # 4 Corner Urushringa miniature shikhara turrets
        cone(1.05, 2.8, [-3.0, 8.0, -5.0], 2, seg=6),
        cone(1.05, 2.8, [3.0, 8.0, -5.0], 2, seg=6),
        cone(1.05, 2.8, [-3.0, 8.0, 1.0], 2, seg=6),
        cone(1.05, 2.8, [3.0, 8.0, 1.0], 2, seg=6),
        # Open pillared Mandapa assembly pavilion (front)
        cyl(0.26, 4.0, [-3.4, 3.45, 5.6], 1, seg=8),
        cyl(0.26, 4.0, [3.4, 3.45, 5.6], 1, seg=8),
        cyl(0.26, 4.0, [-1.4, 3.45, 5.6], 1, seg=8),
        cyl(0.26, 4.0, [1.4, 3.45, 5.6], 1, seg=8),
        cyl(0.26, 4.0, [-3.4, 3.45, 2.6], 1, seg=8),
        cyl(0.26, 4.0, [3.4, 3.45, 2.6], 1, seg=8),
        box([8.4, 0.45, 5.2], [0, 5.65, 4.1], 0, uv=[4, 1]),
        box([8.8, 0.20, 5.6], [0, 5.95, 4.1], 1),
        # Stepped pyramidal Mandapa Samvarana roof
        box([6.4, 1.0, 3.8], [0, 6.55, 4.1], 2),
        box([4.4, 0.9, 2.6], [0, 7.50, 4.1], 1),
        cone(1.4, 1.6, [0, 8.75, 4.1], 3, seg=8),
        # Tall Dhwaja Stambha flagpole with saffron flag
        cyl(0.08, 6.5, [5.4, 4.7, 5.6], 3, seg=6),
        box([1.8, 0.95, 0.08], [6.3, 7.3, 5.6], 5),
        # Perimeter dwarf compound parapet walls
        box([14.4, 1.05, 0.35], [0, 2.0, -7.0], 0, uv=[6, 1]),
        box([0.35, 1.05, 14.0], [-7.0, 2.0, 0], 0, uv=[6, 1]),
        box([0.35, 1.05, 14.0], [7.0, 2.0, 0], 0, uv=[6, 1]),
    ]
    created.append(write_recipe(
        "handmade_p5w19.landmark.kali_mata_mandir.a", "Shri Kali Mata Mandir Nagara Shikhara",
        ["building", "landmark", "heritage", "temple", "class:hero"],
        tem_mats,
        [
            {"name": "dholpur_pink", "partColors": [x["color"] for x in tem_mats]},
            {"name": "makrana_marble", "partColors": ["#f4efe8", "#ffffff", "#e8d6bc", "#e8b038", "#ffe490", "#e85820"]},
            {"name": "sandstone_ochre", "partColors": ["#e2b68a", "#f8f4ec", "#d89c68", "#e6aa34", "#ffde84", "#d84422"]},
        ],
        tem_parts,
        notes="Hero landmark: Shri Kali Mata Mandir (c14_16) with 5-tier Nagara shikhara, amalaka, golden kalash, pillared mandapa & saffron dhwaja.",
    ))

    # 4. Behlol Khan Masjid — Makrana Onion Dome, Pishtaq Iwan & 4 Minarets (c15_15 at 2286.2, 2020.0)
    msq_mats = [
        m("#e4ded4", "handmade_p5w19/marble_makrana_soft", 0.76, 0.0),     # 0: Soft veined Makrana marble (no daylight blow-out)
        m("#f0dcd2", "handmade_p5w19/jaipur_pink_ashlar", 0.80, 0.0),      # 1: Jaipur pink sandstone pishtaq
        m("#f4e8dc", "handmade_p5w19/jali_sandstone", 0.84, 0.0),          # 2: carved sandstone jali screens
        m("#e4ac34", "theme/metal_brass_aged", 0.24, 0.90),                # 3: gilded crescent finials
        m("#ffe498", None, 0.20, 0.0, "#ffbe48", 2.8),                     # 4: warm glowing prayer hall interior
        m("#3c8ca8", "handmade_p5w19/glass_curtain_wtp", 0.12, 0.15),      # 5: central ablution hauz water pool
    ]
    msq_parts = [
        # Paved Makrana sahn courtyard plinth (16 x 16m)
        box([16.0, 0.85, 16.0], [0, 0.425, 0], 0, uv=[6, 6]),
        # Central ablution Hauz water tank in courtyard
        box([3.4, 0.45, 3.4], [0, 1.08, 3.6], 1),
        box([2.8, 0.48, 2.8], [0, 1.10, 3.6], 5),
        # Main Prayer Hall (rear) + glowing arched iwan niches
        box([13.2, 6.4, 6.8], [0, 4.05, -3.6], 0, uv=[5, 2]),
        box([4.2, 5.2, 0.45], [0, 3.45, -0.1], 4),
        box([2.4, 3.8, 0.40], [-4.2, 2.75, -0.1], 4),
        box([2.4, 3.8, 0.40], [4.2, 2.75, -0.1], 4),
        # Grand Jaipur-pink Pishtaq central portal rising above roofline
        box([5.8, 8.4, 1.2], [0, 5.05, -0.2], 1, uv=[2, 3]),
        box([6.2, 0.32, 1.45], [0, 9.35, -0.2], 0),
        # Iconic Makrana-white Onion Dome (lathe!) + gilded crescent spire
        lathe([
            [3.2, 0.0], [3.55, 0.8], [3.65, 1.6], [3.2, 2.6], [2.2, 3.5], [1.0, 4.2], [0.25, 4.6], [0.0, 4.9]
        ], [0, 7.25, -3.6], 0, seg=14),
        cyl(0.08, 1.35, [0, 12.6, -3.6], 3, seg=6),
        sphere(0.28, [0, 12.2, -3.6], 3, seg=8),
        # Twin flanking smaller cupolas
        lathe([[1.45, 0.0], [1.60, 0.45], [1.30, 1.05], [0.55, 1.6], [0.0, 2.0]], [-4.6, 7.25, -3.6], 0, seg=10),
        lathe([[1.45, 0.0], [1.60, 0.45], [1.30, 1.05], [0.55, 1.6], [0.0, 2.0]], [4.6, 7.25, -3.6], 0, seg=10),
        # 4 Corner Minarets (base -> shaft -> balcony -> domed chhatri -> gold finial)
    ]
    for mx, mz, mh in ((-7.2, -7.0, 11.2), (7.2, -7.0, 11.2), (-7.2, 7.0, 12.6), (7.2, 7.0, 12.6)):
        msq_parts.append(box([1.35, 1.6, 1.35], [mx, 1.65, mz], 1))
        msq_parts.append(cyl(0.48, mh - 2.6, [mx, 2.45 + (mh - 2.6) * 0.5, mz], 0, seg=8, rTop=0.38))
        msq_parts.append(cyl(0.76, 0.28, [mx, mh - 0.1, mz], 1, seg=8))
        msq_parts.append(lathe([[0.58, 0.0], [0.62, 0.35], [0.35, 0.85], [0.0, 1.35]], [mx, mh + 0.05, mz], 0, seg=8))
        msq_parts.append(sphere(0.16, [mx, mh + 1.48, mz], 3, seg=6))
    # Carved sandstone jali courtyard perimeter walls
    msq_parts.append(box([0.35, 2.2, 13.0], [-7.6, 1.95, 0], 2, uv=[6, 1]))
    msq_parts.append(box([0.35, 2.2, 13.0], [7.6, 1.95, 0], 2, uv=[6, 1]))
    msq_parts.append(box([5.0, 2.2, 0.35], [-4.8, 1.95, 7.6], 2, uv=[3, 1]))
    msq_parts.append(box([5.0, 2.2, 0.35], [4.8, 1.95, 7.6], 2, uv=[3, 1]))

    created.append(write_recipe(
        "handmade_p5w19.landmark.behlol_masjid.a", "Behlol Khan Masjid & Twin Minarets",
        ["building", "landmark", "heritage", "mosque", "class:hero"],
        msq_mats,
        [
            {"name": "makrana_classic", "partColors": [x["color"] for x in msq_mats]},
            {"name": "jaipur_sandstone", "partColors": ["#f5efe6", "#e4b29e", "#ecd6c4", "#e4ac34", "#ffe498", "#3c8ca8"]},
            {"name": "cream_heritage", "partColors": ["#f6f2e8", "#e8ccb0", "#f2e2d2", "#e8b43c", "#ffe088", "#38849e"]},
        ],
        msq_parts,
        notes="Hero landmark: Behlol Khan Masjid (c15_15) with Makrana-white onion dome, Jaipur-pink pishtaq, 4 corner minarets, sahn hauz & jali walls.",
    ))

    # 5. Gopalpura Coaching Hub Hero Tower (6F Glass-Fin + Illuminated Rooftop Hoardings, c14_17)
    ch_mats = [
        m("#f2eee6", "handmade_p5w19/modern_stucco_cream", 0.78, 0.0),      # 0: architectural cream precast
        m("#f0dcd0", "handmade_p5w19/sandstone_carved_plinth", 0.82, 0.0),  # 1: sandstone plinth
        m("#e6f2ff", "handmade_p5w19/glass_curtain_wtp", 0.12, 0.40),       # 2: blue reflective curtain glass
        m("#ffffff", "handmade_p5w19/sign_coaching_hub", 0.18, 0.0, "#ffe48a", 3.2),  # 3: glowing coaching billboard
        m("#ffdf94", "handmade_p5w19/window_lit_warm", 0.22, 0.0, "#ffbc44", 2.4),    # 4: warm glowing classrooms
        m("#222a34", "theme/metal_wrought_iron_dark", 0.45, 0.78),          # 5: structural steel frames
    ]
    ch_parts = [
        box([19.6, 0.75, 14.6], [0, 0.375, 0], 1, uv=[6, 1]),
        box([19.0, 19.2, 13.8], [0, 10.35, 0], 0, uv=[6, 6]),
        # Curtain-wall glass strips across all 4 faces
        box([17.4, 15.0, 0.25], [0, 11.8, 6.98], 2, uv=[6, 5]),
        box([17.4, 14.5, 0.22], [0, 11.8, -6.98], 2, uv=[6, 5]),
        box([0.24, 14.5, 12.0], [9.58, 11.8, 0], 2, uv=[4, 5]),
        box([0.24, 14.5, 12.0], [-9.58, 11.8, 0], 2, uv=[4, 5]),
        # Warm lit classroom bands
        box([16.8, 2.2, 0.30], [0, 7.6, 7.0], 4, uv=[6, 1]),
        box([16.8, 2.2, 0.30], [0, 14.0, 7.0], 4, uv=[6, 1]),
        # Ground-floor triple-height coaching reception & entrance canopy
        box([16.2, 3.6, 0.28], [0, 2.55, 7.0], 4, uv=[5, 1]),
        box([10.5, 0.28, 2.4], [0, 4.5, 8.1], 5),
        box([17.6, 1.15, 0.40], [0, 4.95, 7.15], 3, uv=[4, 1]),
        # Dramatic vertical sandstone/cream architectural fins on front
    ]
    for fx in (-8.2, -4.1, 0.0, 4.1, 8.2):
        ch_parts.append(box([0.48, 18.8, 0.85], [fx, 10.4, 7.15], 0))
    # Horizontal slab ledges
    for fy in (7.0, 10.2, 13.4, 16.6, 19.95):
        ch_parts.append(box([19.6, 0.28, 14.4], [0, fy, 0], 0))
    # Monumental illuminated rooftop coaching hoardings (front + side!)
    ch_parts.append(box([15.6, 3.4, 0.38], [0, 22.0, 6.4], 3, uv=[3, 1]))
    ch_parts.append(box([0.38, 3.2, 10.2], [9.1, 21.9, 0], 3, uv=[2, 1]))
    ch_parts.append(box([0.22, 3.8, 0.22], [-7.2, 21.8, 6.1], 5))
    ch_parts.append(box([0.22, 3.8, 0.22], [7.2, 21.8, 6.1], 5))
    ch_parts.append(box([0.22, 3.8, 0.22], [0.0, 21.8, 6.1], 5))

    created.append(write_recipe(
        "handmade_p5w19.landmark.coaching_hub_hero.a", "Gopalpura Coaching Hub Flagship Tower",
        ["building", "landmark", "coaching", "commercial", "class:hero"],
        ch_mats,
        [
            {"name": "gopalpura_navy", "partColors": [x["color"] for x in ch_mats]},
            {"name": "modern_glass", "partColors": ["#e6eef2", "#d8d4cc", "#dcf0ff", "#ffffff", "#ffe6a0", "#222a34"]},
            {"name": "jaipur_ochre", "partColors": ["#efe0c8", "#e8c4b0", "#e2f0fa", "#fff8dc", "#ffdf94", "#26282e"]},
        ],
        ch_parts,
        notes="Hero landmark: 6-storey Gopalpura Bypass Coaching Hub flagship tower with vertical fins & illuminated rooftop hoardings (c14_17).",
    ))

    return created


def build_ground_kit():
    """Author 4 ground-reshaping paving & boundary recipes to eliminate barren dirt verges."""
    created = []

    # 1. Interlocking Red-Grey Footpath Sidewalk Slab with Dholpur Kerb (6m x 3m)
    sw_mats = [
        m("#f4eee8", "handmade_p5w19/paver_interlock", 0.88, 0.0),
        m("#e8d4c8", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.sidewalk_paver_6m.a", "Jaipur Interlocking Paver Sidewalk 6m",
        ["ground", "footpath", "roads", "class:default"],
        sw_mats,
        [
            {"name": "red_grey_paver", "partColors": ["#f4eee8", "#e8d4c8"]},
            {"name": "kota_border", "partColors": ["#dfe4df", "#d8d0c4"]},
            {"name": "terracotta_warm", "partColors": ["#f2dfd6", "#d49888"]},
        ],
        [
            box([8.0, 0.18, 2.8], [0, 0.09, 0], 0, uv=[5, 2]),
            box([8.0, 0.24, 0.30], [0, 0.12, 1.48], 1, uv=[5, 1]),
        ],
    ))

    # 2. Polished Kota Stone Plaza Apron (8m x 8m)
    kz_mats = [
        m("#eef2ee", "handmade_p5w19/kota_stone_plaza", 0.62, 0.0),
        m("#ebd6c8", "handmade_p5w19/sandstone_carved_plinth", 0.84, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.plaza_kota_8m.a", "Kota Stone Commercial Plaza Apron 8m",
        ["ground", "plaza", "footpath", "class:default"],
        kz_mats,
        [
            {"name": "kota_green_grey", "partColors": ["#eef2ee", "#ebd6c8"]},
            {"name": "sandstone_warm", "partColors": ["#f0dfd2", "#d69482"]},
            {"name": "modern_granite", "partColors": ["#dadce0", "#b8bcc2"]},
        ],
        [
            box([7.8, 0.14, 7.8], [0, 0.07, 0], 0, uv=[4, 4]),
            box([8.0, 0.18, 0.24], [0, 0.09, 3.88], 1, uv=[4, 1]),
            box([8.0, 0.18, 0.24], [0, 0.09, -3.88], 1, uv=[4, 1]),
        ],
    ))

    # 3. Jaipur Residential/Institutional Compound Boundary Wall with Pillars & Iron Grill (6m)
    cw_mats = [
        m("#f4ece2", "handmade_p5w19/modern_stucco_cream", 0.84, 0.0),
        m("#ecd6ca", "handmade_p5w19/sandstone_carved_plinth", 0.86, 0.0),
        m("#242830", "theme/metal_wrought_iron_dark", 0.50, 0.76),
        m("#f6f2ea", "theme/plaster_lime_white_fresh", 0.78, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.compound_wall_6m.a", "Jaipur Compound Boundary Wall 6m",
        ["ground", "walls_gates", "boundary", "class:default"],
        cw_mats,
        [
            {"name": "jaipur_pink_wall", "partColors": ["#e8b8a8", "#ecd6ca", "#242830", "#f6f2ea"]},
            {"name": "malviya_cream", "partColors": ["#f4ece2", "#d8c8bc", "#242830", "#f6f2ea"]},
            {"name": "ochre_colony", "partColors": ["#ecd2a8", "#dfc4b0", "#242830", "#f6f2ea"]},
        ],
        [
            box([6.0, 0.45, 0.38], [0, 0.225, 0], 1, uv=[3, 1]),
            box([5.4, 1.05, 0.28], [0, 0.975, 0], 0, uv=[3, 1]),
            box([5.4, 0.12, 0.34], [0, 1.54, 0], 3),
            # End pillars with caps
            box([0.52, 2.05, 0.52], [-2.74, 1.025, 0], 1),
            box([0.52, 2.05, 0.52], [2.74, 1.025, 0], 1),
            box([0.64, 0.14, 0.64], [-2.74, 2.10, 0], 3),
            box([0.64, 0.14, 0.64], [2.74, 2.10, 0], 3),
            # Top wrought-iron security grill
            box([4.9, 0.06, 0.06], [0, 2.02, 0], 2),
            box([4.9, 0.06, 0.06], [0, 1.72, 0], 2),
            box([0.05, 0.48, 0.05], [-1.6, 1.82, 0], 2),
            box([0.05, 0.48, 0.05], [0.0, 1.82, 0], 2),
            box([0.05, 0.48, 0.05], [1.6, 1.82, 0], 2),
        ],
    ))

    # 4. Bougainvillea Kerbside Planter Bed (4m)
    bp_mats = [
        m("#ebd6c8", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
        m("#5a8e4a", "handmade_p5w19/foliage_neem_rich", 0.90, 0.0),
        m("#d83878", "theme/fabric_striped_marigold_pink", 0.88, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.bougainvillea_planter_4m.a", "Bougainvillea Sandstone Boulevard Planter",
        ["ground", "vegetation", "planter", "class:vegetation"],
        bp_mats,
        [
            {"name": "magenta_pink", "partColors": ["#ebd6c8", "#386c36", "#d83878"]},
            {"name": "saffron_orange", "partColors": ["#ebd6c8", "#3d7238", "#e87c24"]},
            {"name": "marigold_gold", "partColors": ["#d8d2c8", "#366834", "#f0b424"]},
        ],
        [
            box([4.0, 0.52, 1.25], [0, 0.26, 0], 0, uv=[3, 1]),
            sphere(0.62, [-1.15, 0.78, 0], 1, seg=6),
            sphere(0.68, [0.0, 0.84, 0], 1, seg=6),
            sphere(0.60, [1.15, 0.76, 0], 1, seg=6),
            sphere(0.32, [-0.85, 1.12, 0.18], 2, seg=6),
            sphere(0.35, [0.20, 1.18, -0.12], 2, seg=6),
            sphere(0.30, [1.05, 1.08, 0.14], 2, seg=6),
        ],
    ))


    # 5. Manicured Jaipur Sector Park Lawn Slab with Kota Stone Border (8m x 8m)
    pl_mats = [
        m("#6b8c52", "handmade_p5w19/foliage_neem_rich", 0.94, 0.0),
        m("#dcd6cc", "handmade_p5w19/kota_stone_plaza", 0.80, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.ground.park_lawn_8m.a", "Jaipur Sector Park Lawn & Kota Curb 8m",
        ["ground", "park", "vegetation", "class:default"],
        pl_mats,
        [
            {"name": "park_monsoon_green", "partColors": ["#6b8c52", "#dcd6cc"]},
            {"name": "park_summer_olive", "partColors": ["#7b9458", "#e2d4c4"]},
            {"name": "park_shaded_moss", "partColors": ["#5c7d48", "#d0cec8"]},
        ],
        [
            box([7.8, 0.14, 7.8], [0, 0.07, 0], 0, uv=[4, 4]),
            box([8.0, 0.20, 0.22], [0, 0.10, 3.89], 1, uv=[4, 1]),
            box([8.0, 0.20, 0.22], [0, 0.10, -3.89], 1, uv=[4, 1]),
            box([0.22, 0.20, 7.6], [-3.89, 0.10, 0], 1, uv=[1, 4]),
            box([0.22, 0.20, 7.6], [3.89, 0.10, 0], 1, uv=[1, 4]),
        ],
    ))

    return created




def build_vegetation_kit():
    """Author 4 realistic, organic sculpted Jaipur avenue trees (class:vegetation) with grounded trunks."""
    created = []

    # 1. Broad Shady Jaipur Neem Avenue Tree (deep olive canopy + sturdy gnarled trunk & limbs)
    neem_mats = [
        m("#563e2c", "theme/wood_weathered_grey_dry", 0.94, 0.0),           # 0: furrowed neem bark
        m("#6c8e54", "handmade_p5w19/foliage_neem_rich", 0.90, 0.0),        # 1: main deep neem canopy
        m("#82a264", "handmade_p5w19/foliage_neem_rich", 0.88, 0.0),        # 2: sunlit upper crown
        m("#d8c4b4", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),  # 3: sandstone tree pit curb
    ]
    neem_parts = [
        box([1.85, 0.34, 1.85], [0, 0.17, 0], 3),
        cyl(0.32, 3.4, [0, 1.85, 0], 0, seg=7, rTop=0.22),
        cyl(0.16, 1.8, [-0.65, 3.6, 0.25], 0, seg=6, rTop=0.10, rot=[10, 0, 28]),
        cyl(0.16, 1.8, [0.65, 3.6, -0.25], 0, seg=6, rTop=0.10, rot=[-10, 0, -28]),
        cyl(0.14, 1.6, [0.10, 3.7, 0.60], 0, seg=6, rTop=0.09, rot=[26, 0, -6]),
        # Rich organic spreading neem canopy
        sphere(2.10, [0.0, 5.1, 0.0], 1, seg=8),
        sphere(1.60, [-1.45, 4.6, 0.55], 1, seg=7),
        sphere(1.55, [1.45, 4.7, -0.45], 1, seg=7),
        sphere(1.45, [0.35, 4.5, 1.30], 1, seg=7),
        sphere(1.40, [-0.30, 6.1, -0.25], 2, seg=7),
    ]
    created.append(write_recipe(
        "handmade_p5w19.veg.neem_avenue.a", "Jaipur Shady Neem Avenue Tree",
        ["vegetation", "tree", "neem", "class:vegetation"],
        neem_mats,
        [
            {"name": "neem_summer", "partColors": ["#563e2c", "#6c8e54", "#82a264", "#d8c4b4"]},
            {"name": "neem_monsoon", "partColors": ["#4e3828", "#5c8248", "#74985a", "#d2c4b8"]},
            {"name": "peepal_warm", "partColors": ["#5e4632", "#749252", "#8ca664", "#dcc8b8"]},
        ],
        neem_parts,
        notes="v6 organic sculpted Jaipur Neem avenue tree with deep olive foliage & sandstone pit.",
    ))

    # 2. Slender Ornamental Jaipur Ashoka / Polyalthia Avenue Tree (NO Christmas-tree pine cones!)
    ash_mats = [
        m("#563e2c", "theme/wood_weathered_grey_dry", 0.94, 0.0),
        m("#5c824a", "handmade_p5w19/foliage_neem_rich", 0.90, 0.0),
        m("#709658", "handmade_p5w19/foliage_neem_rich", 0.88, 0.0),
        m("#d8c4b4", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
    ]
    ash_parts = [
        box([1.40, 0.34, 1.40], [0, 0.17, 0], 3),
        cyl(0.24, 3.6, [0, 1.95, 0], 0, seg=6, rTop=0.16),
        sphere(1.15, [0.0, 3.6, 0.0], 1, seg=7),
        sphere(1.05, [0.0, 4.9, 0.0], 1, seg=7),
        sphere(0.92, [0.0, 6.1, 0.0], 2, seg=6),
        sphere(0.72, [0.0, 7.1, 0.0], 2, seg=6),
        sphere(0.46, [0.0, 7.9, 0.0], 2, seg=5),
    ]
    created.append(write_recipe(
        "handmade_p5w19.veg.ashoka_column.a", "JLN Marg Columnar Ashoka Tree",
        ["vegetation", "tree", "ashoka", "class:vegetation"],
        ash_mats,
        [
            {"name": "ashoka_emerald", "partColors": ["#563e2c", "#5c824a", "#709658", "#d8c4b4"]},
            {"name": "ashoka_deep", "partColors": ["#4c3626", "#4e7440", "#62884e", "#d0c8c0"]},
            {"name": "ashoka_sunlit", "partColors": ["#5e4430", "#688e50", "#7ea460", "#dcc8b8"]},
        ],
        ash_parts,
        notes="v6 organic slender Jaipur Ashoka avenue tree (rounded layered crown, clear bark trunk).",
    ))

    # 3. Flowering Jaipur Gulmohar / Bougainvillea Shade Tree (recessed organic blossom accents, no giant ears!)
    bg_mats = [
        m("#563e2c", "theme/wood_weathered_grey_dry", 0.94, 0.0),
        m("#62864e", "handmade_p5w19/foliage_neem_rich", 0.90, 0.0),
        m("#c84a54", "theme/fabric_striped_marigold_pink", 0.88, 0.0),
        m("#d8c4b4", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
    ]
    bg_parts = [
        box([1.65, 0.36, 1.65], [0, 0.18, 0], 3),
        cyl(0.32, 3.2, [0, 1.75, 0], 0, seg=6, rTop=0.22),
        cyl(0.15, 1.5, [-0.50, 3.1, 0.15], 0, seg=5, rTop=0.09, rot=[8, 0, 26]),
        cyl(0.15, 1.5, [0.50, 3.1, -0.15], 0, seg=5, rTop=0.09, rot=[-8, 0, -26]),
        # Dense spreading deep-green canopy
        sphere(1.75, [0.0, 4.1, 0.0], 1, seg=7),
        sphere(1.35, [-1.15, 3.8, 0.45], 1, seg=6),
        sphere(1.30, [1.15, 3.9, -0.35], 1, seg=6),
        sphere(1.15, [0.10, 4.7, 0.15], 1, seg=6),
        # Subtle organic blossom clusters tucked into outer canopy
        sphere(0.50, [-1.10, 4.3, 0.75], 2, seg=5),
        sphere(0.48, [1.05, 4.4, 0.45], 2, seg=5),
        sphere(0.45, [-0.15, 5.0, -0.65], 2, seg=5),
        sphere(0.44, [0.35, 4.5, 1.05], 2, seg=5),
    ]
    created.append(write_recipe(
        "handmade_p5w19.veg.bougainvillea_tree.a", "Jaipur Flowering Gulmohar & Bougainvillea Tree",
        ["vegetation", "tree", "bougainvillea", "class:vegetation"],
        bg_mats,
        [
            {"name": "gulmohar_crimson", "partColors": ["#563e2c", "#62864e", "#cc483c", "#d8c4b4"]},
            {"name": "bougainvillea_rose", "partColors": ["#563e2c", "#5e824c", "#c84474", "#d8c4b4"]},
            {"name": "amaltas_gold", "partColors": ["#543c2a", "#5c804a", "#e4ae2c", "#d4ccc2"]},
        ],
        bg_parts,
        notes="v6 organic Jaipur Gulmohar/Bougainvillea/Amaltas shade tree with recessed blossom accents.",
    ))

    # 4. Malviya Nagar / WTP Boulevard Royal Palm
    palm_mats = [
        m("#7c6c5a", "theme/wood_weathered_grey_dry", 0.92, 0.0),
        m("#648c4e", "handmade_p5w19/foliage_neem_rich", 0.88, 0.0),
        m("#d8c4b4", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
    ]
    palm_parts = [
        box([1.45, 0.38, 1.45], [0, 0.19, 0], 2),
        cyl(0.26, 3.6, [0, 2.0, 0], 0, seg=7, rTop=0.20),
        cyl(0.20, 3.6, [0, 5.4, 0], 0, seg=7, rTop=0.15),
        cyl(0.19, 1.0, [0, 7.5, 0], 1, seg=6, rTop=0.17),
        # 6 arched palm fronds
        box([0.55, 0.10, 2.6], [0.0, 8.1, 1.25], 1, rot=[22, 0, 0]),
        box([0.55, 0.10, 2.6], [0.0, 8.1, -1.25], 1, rot=[-22, 0, 0]),
        box([2.6, 0.10, 0.55], [1.25, 8.1, 0.0], 1, rot=[0, 0, -22]),
        box([2.6, 0.10, 0.55], [-1.25, 8.1, 0.0], 1, rot=[0, 0, 22]),
        box([0.50, 0.10, 2.3], [0.85, 8.3, 0.85], 1, rot=[18, 45, 0]),
        box([0.50, 0.10, 2.3], [-0.85, 8.3, -0.85], 1, rot=[-18, 45, 0]),
    ]
    created.append(write_recipe(
        "handmade_p5w19.veg.royal_palm.a", "Malviya Nagar Boulevard Royal Palm",
        ["vegetation", "tree", "palm", "class:vegetation"],
        palm_mats,
        [
            {"name": "palm_fresh", "partColors": ["#7c6c5a", "#648c4e", "#d8c4b4"]},
            {"name": "palm_dusty", "partColors": ["#867664", "#5c8048", "#d2c8be"]},
            {"name": "palm_golden", "partColors": ["#786858", "#6e9452", "#decab8"]},
        ],
        palm_parts,
        notes="v6 sculpted boulevard Royal Palm for WTP/GT Plaza & Malviya Nagar.",
    ))

    return created


def main():
    created = []

    # 24 upgraded articulated buildings (preserving all 24 existing IDs!)
    specs = [
        # (id, label, w, d, floors, floor_h, shop, corner, balc, glass, mumty, ind, chhatri, hosp, jharokha, wall_tex, sign_tex, wall_hex)
        ("handmade_p5w19.bldg.bazaar_shophouse_2f.a", "Jaipur Bazaar Shophouse 2F", 9.0, 8.0, 2, 3.2, True, False, True, False, True, False, False, False, True, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f6e6dc"),
        ("handmade_p5w19.bldg.bazaar_shophouse_3f.a", "Jaipur Bazaar Shophouse 3F", 10.0, 8.5, 3, 3.15, True, False, True, False, True, False, False, False, True, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f4e2d8"),
        ("handmade_p5w19.bldg.bazaar_shophouse_4f.a", "Jaipur Bazaar Shophouse 4F", 11.0, 9.0, 4, 3.10, True, False, True, False, True, False, False, False, False, "handmade_p5w19/ochre_plaster_worn", "handmade_p5w19/sign_bazaar_jaipur", "#f6ead8"),
        ("handmade_p5w19.bldg.corner_plaza_3f.a", "Corner Commercial Plaza 3F", 12.0, 11.0, 3, 3.25, True, True, True, False, True, False, True, False, False, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f6e8de"),
        ("handmade_p5w19.bldg.corner_plaza_4f.a", "Corner Commercial Plaza 4F", 13.5, 11.5, 4, 3.20, True, True, True, True, True, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_coaching_hub", "#f4efe6"),
        ("handmade_p5w19.bldg.coaching_tower_5f.a", "Gopalpura Coaching Tower 5F", 15.0, 12.0, 5, 3.25, True, True, False, True, True, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_coaching_hub", "#f2eee6"),
        ("handmade_p5w19.bldg.coaching_tower_6f.a", "Gopalpura Coaching Tower 6F", 17.0, 13.0, 6, 3.25, True, True, False, True, True, False, False, False, False, "handmade_p5w19/modern_stucco_mint", "handmade_p5w19/sign_coaching_hub", "#eaf2ee"),
        ("handmade_p5w19.bldg.showroom_glass_3f.a", "Tonk Rd Glass Auto Showroom 3F", 14.0, 11.5, 3, 3.45, True, True, False, True, False, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_coaching_hub", "#f0f2f4"),
        ("handmade_p5w19.bldg.wtp_mall_wing.a", "WTP Modern Glass Mall Wing", 20.0, 15.0, 5, 3.50, True, True, False, True, False, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_coaching_hub", "#eef2f6"),
        ("handmade_p5w19.bldg.gt_bazaar_block.a", "Gaurav Tower Commercial Block", 16.0, 12.5, 4, 3.30, True, True, True, False, True, False, True, False, False, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f6e4d8"),
        ("handmade_p5w19.bldg.malviya_kothi_2f.a", "Malviya Nagar Plotted Kothi 2F", 11.0, 10.0, 2, 3.25, False, False, True, False, True, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_bazaar_jaipur", "#f8f2e8"),
        ("handmade_p5w19.bldg.malviya_kothi_3f.a", "Malviya Nagar Plotted Kothi 3F", 12.0, 10.5, 3, 3.20, False, False, True, False, True, False, False, False, False, "handmade_p5w19/modern_stucco_mint", "handmade_p5w19/sign_bazaar_jaipur", "#eef6f0"),
        ("handmade_p5w19.bldg.apartment_4f.a", "Malviya Builder Apartment 4F", 14.0, 11.5, 4, 3.10, False, False, True, False, True, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_bazaar_jaipur", "#f6f0e4"),
        ("handmade_p5w19.bldg.apartment_5f.a", "Malviya Builder Apartment 5F", 15.5, 12.0, 5, 3.05, False, False, True, False, True, False, False, False, False, "handmade_p5w19/ochre_plaster_worn", "handmade_p5w19/sign_bazaar_jaipur", "#f6ead8"),
        ("handmade_p5w19.bldg.apartment_6f.a", "Malviya High-Rise Apartment 6F", 17.5, 13.0, 6, 3.05, False, False, True, False, True, False, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_bazaar_jaipur", "#f2eee6"),
        ("handmade_p5w19.bldg.sector_house_2f.a", "Jaipur Sector House 2F", 8.5, 8.0, 2, 3.10, False, False, True, False, True, False, False, False, False, "handmade_p5w19/ochre_plaster_worn", "handmade_p5w19/sign_bazaar_jaipur", "#f4e6d2"),
        ("handmade_p5w19.bldg.sector_house_3f.a", "Jaipur Sector House 3F", 9.0, 8.5, 3, 3.05, False, False, True, False, True, False, False, False, False, "handmade_p5w19/modern_stucco_mint", "handmade_p5w19/sign_bazaar_jaipur", "#ecf4ee"),
        ("handmade_p5w19.bldg.heritage_haveli_2f.a", "Sanganeri Heritage Haveli 2F", 12.0, 10.0, 2, 3.40, True, False, True, False, False, False, True, False, True, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f6e4da"),
        ("handmade_p5w19.bldg.hospital_block.a", "Jaipur Multi-Specialty Hospital", 18.0, 13.5, 4, 3.35, False, False, False, True, True, False, False, True, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_coaching_hub", "#f6f8fa"),
        ("handmade_p5w19.bldg.school_campus_3f.a", "Institutional Campus Block 3F", 18.5, 12.0, 3, 3.30, False, False, False, False, True, False, True, False, False, "handmade_p5w19/brick_lakhori_warm", "handmade_p5w19/sign_coaching_hub", "#f4e2d6"),
        ("handmade_p5w19.bldg.industrial_shed.a", "Malviya Industrial Factory Shed", 15.0, 11.5, 1, 5.20, False, False, False, False, False, True, False, False, False, "handmade_p5w19/modern_stucco_cream", "handmade_p5w19/sign_bazaar_jaipur", "#dfe4e8"),
        ("handmade_p5w19.bldg.industrial_factory_2f.a", "Malviya Industrial Block 2F", 16.5, 12.0, 2, 3.60, False, False, False, False, False, True, False, False, False, "handmade_p5w19/brick_lakhori_warm", "handmade_p5w19/sign_bazaar_jaipur", "#e8dcd4"),
        ("handmade_p5w19.bldg.kiosk_shop_1f.a", "Jaipur Kirana & Dairy Kiosk 1F", 5.2, 4.8, 1, 3.20, True, False, False, False, False, False, False, False, False, "handmade_p5w19/jaipur_pink_ashlar", "handmade_p5w19/sign_bazaar_jaipur", "#f6e6dc"),
        ("handmade_p5w19.bldg.temple_shrine_1f.a", "Neighborhood Marble & Sandstone Shrine", 5.5, 5.5, 1, 3.10, False, False, False, False, False, False, True, False, False, "handmade_p5w19/sandstone_carved_plinth", "handmade_p5w19/sign_bazaar_jaipur", "#f6e4da"),
    ]

    for (rid, label, w, d, fl, fh, shop, corner, balc, glass, mumty, ind, chhatri, hosp, jhar, wtex, stex, whex) in specs:
        gtex = "handmade_p5w19/glass_curtain_wtp" if glass else "handmade_p5w19/glass_window_mullion"
        mats = v4_bldg_mats(
            wall_hex=whex, wall_tex=wtex,
            glass_tex=gtex, sign_tex=stex,
        )
        variants = v4_bldg_variants(
            mats,
            "#eff4f2", "#e2dcd4", "#2e6ca4", "#f0f6ff",
            "#f6e4c8", "#e8c4ae", "#d87a2c", "#fff0cc",
        )
        parts = build_v4_building(
            w, d, fl, fh,
            shopfront=shop, corner=corner, balconies=balc,
            glass_bay=glass, roof_mumty=mumty, industrial=ind,
            heritage_chhatri=chhatri, hospital_cross=hosp, jharokha=jhar,
        )
        cls_tag = "class:hero" if rid in ("handmade_p5w19.bldg.apartment_6f.a", "handmade_p5w19.bldg.gt_bazaar_block.a") else "class:detail"
        created.append(write_recipe(rid, label, ["building", "architecture", cls_tag], mats, variants, parts))

    # 3 retaining walls (25..27) upgraded with custom carved sandstone & Kota textures
    for idx_rw, (rid, label, rw, rh) in enumerate([
        ("handmade_p5w19.retaining.sandstone_10m.a", "Sandstone Slope Retaining Wall 10m", 10.0, 2.2),
        ("handmade_p5w19.retaining.sandstone_6m.a", "Sandstone Slope Retaining Wall 6m", 6.0, 1.8),
        ("handmade_p5w19.retaining.concrete_8m.a", "Concrete & Sandstone Retaining Wall 8m", 8.0, 2.4),
    ]):
        rw_mats = [
            m("#efd8cc", "handmade_p5w19/sandstone_carved_plinth", 0.86, 0.0),
            m("#f4efe6", "theme/plaster_lime_white_fresh", 0.78, 0.0),
            m("#c6cac6", "handmade_p5w19/kota_stone_plaza", 0.76, 0.0),
        ]
        rw_parts = [
            box([rw, rh, 0.72], [0, rh * 0.5, 0], 0 if idx_rw < 2 else 2, uv=[max(2, round(rw / 2.2)), 1]),
            box([rw + 0.16, 0.18, 0.88], [0, rh + 0.09, 0], 1),
            box([0.62, rh + 0.28, 0.92], [-rw * 0.45, (rh + 0.28) * 0.5, 0], 0),
            box([0.62, rh + 0.28, 0.92], [rw * 0.45, (rh + 0.28) * 0.5, 0], 0),
        ]
        created.append(write_recipe(
            rid, label, ["retaining", "ground", "walls_gates", "class:default"],
            rw_mats,
            [
                {"name": "pink_sandstone", "partColors": ["#efd8cc", "#f4efe6", "#c6cac6"]},
                {"name": "ochre_stone", "partColors": ["#e8ccb0", "#f4efe6", "#c6cac6"]},
                {"name": "modern_concrete", "partColors": ["#d6d4cc", "#f4efe6", "#b8bcb8"]},
            ],
            rw_parts,
        ))

    # 28..36 Streetscape & Civic Props (with ALL rotations fixed to DEGREES + custom textures!)
    # 28. Ceremonial Jaipur Welcome Arch
    arch_mats = [
        m("#f4ddd2", "handmade_p5w19/jaipur_pink_ashlar", 0.80, 0.0),
        m("#f8f3ea", "theme/plaster_lime_white_fresh", 0.74, 0.0),
        m("#ffffff", "handmade_p5w19/sign_bazaar_jaipur", 0.18, 0.0, "#ffc244", 3.2),
        m("#e0a636", "theme/metal_brass_aged", 0.28, 0.85),
    ]
    arch_parts = [
        box([1.85, 5.5, 1.55], [-5.2, 2.75, 0], 0, uv=[1, 3]),
        box([1.85, 5.5, 1.55], [5.2, 2.75, 0], 0, uv=[1, 3]),
        box([2.15, 0.48, 1.80], [-5.2, 0.24, 0], 1),
        box([2.15, 0.48, 1.80], [5.2, 0.24, 0], 1),
        box([12.4, 1.45, 1.38], [0, 6.0, 0], 0, uv=[5, 1]),
        box([12.9, 0.30, 1.62], [0, 6.82, 0], 1),
        box([8.6, 0.68, 0.26], [0, 6.0, 0.74], 2, uv=[3, 1]),
        box([8.6, 0.68, 0.26], [0, 6.0, -0.74], 2, uv=[3, 1]),
        lathe([[0.62, 0.0], [0.68, 0.25], [0.42, 0.65], [0.0, 0.95]], [-5.2, 6.95, 0], 1, seg=8),
        lathe([[0.62, 0.0], [0.68, 0.25], [0.42, 0.65], [0.0, 0.95]], [5.2, 6.95, 0], 1, seg=8),
        lathe([[0.82, 0.0], [0.88, 0.35], [0.52, 0.85], [0.0, 1.30]], [0, 6.95, 0], 3, seg=10),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.bazaar_arch.a", "Jaipur Pink Ceremonial Welcome Arch",
        ["street", "arch", "landmark", "class:detail"],
        arch_mats,
        [
            {"name": "jaipur_pink", "partColors": ["#f4ddd2", "#f8f3ea", "#ffffff", "#e0a636"]},
            {"name": "sandstone_ochre", "partColors": ["#ead2b4", "#f8f3ea", "#fff6dc", "#e0a636"]},
            {"name": "modern_white", "partColors": ["#f2ede4", "#d89280", "#e6f6ff", "#e0a636"]},
        ],
        arch_parts,
    ))

    # 29. JCTSL Bus Shelter (fixed rot to 5 degrees, Kota base, coaching ad lightbox)
    bus_mats = [
        m("#2a343d", "theme/metal_wrought_iron_dark", 0.48, 0.76),
        m("#d2483c", "handmade_p5w19/jaipur_pink_ashlar", 0.76, 0.12),
        m("#ffffff", "handmade_p5w19/sign_coaching_hub", 0.18, 0.0, "#b8e4ff", 2.8),
        m("#e2e6e2", "handmade_p5w19/kota_stone_plaza", 0.70, 0.0),
    ]
    bus_parts = [
        box([6.2, 0.22, 2.3], [0, 0.11, 0], 3, uv=[3, 1]),
        box([0.14, 2.85, 0.14], [-2.75, 1.52, -0.85], 0),
        box([0.14, 2.85, 0.14], [2.75, 1.52, -0.85], 0),
        box([0.14, 2.85, 0.14], [0.0, 1.52, -0.85], 0),
        box([6.3, 0.18, 2.45], [0, 2.98, 0.05], 1, rot=[5, 0, 0]),
        box([5.4, 1.75, 0.16], [0, 1.55, -0.88], 2, uv=[2, 1]),
        box([3.8, 0.12, 0.52], [-0.4, 0.58, -0.32], 0),
        box([0.12, 0.45, 0.44], [-1.9, 0.34, -0.32], 0),
        box([0.12, 0.45, 0.44], [1.1, 0.34, -0.32], 0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.bus_shelter.a", "JCTSL Jaipur Bus Shelter",
        ["street", "transit", "bus_shelter", "class:detail"],
        bus_mats,
        [
            {"name": "jctsl_pink", "partColors": ["#2a343d", "#d2483c", "#ffffff", "#e2e6e2"]},
            {"name": "jctsl_blue", "partColors": ["#24303c", "#2b5d94", "#fff4d8", "#e2e6e2"]},
            {"name": "jctsl_green", "partColors": ["#26322e", "#2d7c58", "#ecfff2", "#e2e6e2"]},
        ],
        bus_parts,
    ))

    # 30. Illuminated Commercial Neon Totem Pylon
    pylon_mats = [
        m("#242b33", "theme/metal_wrought_iron_dark", 0.44, 0.78),
        m("#ffffff", "handmade_p5w19/sign_coaching_hub", 0.18, 0.0, "#6ad8ff", 3.2),
        m("#ffffff", "handmade_p5w19/sign_bazaar_jaipur", 0.18, 0.0, "#ffc444", 3.2),
        m("#e2d4c8", "handmade_p5w19/sandstone_carved_plinth", 0.84, 0.0),
    ]
    pylon_parts = [
        box([1.7, 0.48, 1.05], [0, 0.24, 0], 3),
        box([1.28, 7.1, 0.55], [0, 4.0, 0], 0),
        box([1.08, 2.4, 0.62], [0, 5.85, 0], 1),
        box([1.08, 1.65, 0.62], [0, 3.45, 0], 2),
        box([1.08, 1.15, 0.62], [0, 1.75, 0], 1),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.neon_pylon.a", "Tonk Rd Illuminated Totem Pylon",
        ["street", "signage", "neon", "lights", "class:default"],
        pylon_mats,
        [
            {"name": "cyan_amber", "partColors": ["#242b33", "#ffffff", "#ffffff", "#e2d4c8"]},
            {"name": "warm_gold", "partColors": ["#282422", "#fff2cc", "#ffe2a8", "#e2d4c8"]},
            {"name": "emerald_white", "partColors": ["#222c28", "#d8ffea", "#ffffff", "#d8d8d4"]},
        ],
        pylon_parts,
    ))

    # 31. Kothi Compound Gate with Glowing Pillar Lamps
    gate_mats = [
        m("#efd8cc", "handmade_p5w19/sandstone_carved_plinth", 0.84, 0.0),
        m("#22262c", "theme/metal_wrought_iron_dark", 0.50, 0.78),
        m("#ffe69a", None, 0.18, 0.0, "#ffbc42", 3.0),
        m("#f6f2ea", "theme/plaster_lime_white_fresh", 0.76, 0.0),
    ]
    gate_parts = [
        box([0.78, 2.40, 0.78], [-2.5, 1.20, 0], 0),
        box([0.78, 2.40, 0.78], [2.5, 1.20, 0], 0),
        box([0.92, 0.16, 0.92], [-2.5, 2.46, 0], 3),
        box([0.92, 0.16, 0.92], [2.5, 2.46, 0], 3),
        sphere(0.24, [-2.5, 2.74, 0], 2, seg=8),
        sphere(0.24, [2.5, 2.74, 0], 2, seg=8),
        box([2.05, 1.65, 0.10], [-1.08, 1.05, 0], 1),
        box([2.05, 1.65, 0.10], [1.08, 1.05, 0], 1),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.compound_gate.a", "Malviya Kothi Sandstone Gate",
        ["street", "gate", "walls_gates", "class:default"],
        gate_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#efd8cc", "#22262c", "#ffe69a", "#f6f2ea"]},
            {"name": "cream_stucco", "partColors": ["#f2e8d8", "#24282e", "#ffe69a", "#d48c78"]},
            {"name": "modern_grey", "partColors": ["#b8bcc0", "#1e2228", "#e8f6ff", "#f2f4f6"]},
        ],
        gate_parts,
    ))

    # 32. Sandstone Avenue Tree Planter
    pl_mats = [
        m("#edd6c8", "handmade_p5w19/sandstone_carved_plinth", 0.85, 0.0),
        m("#6c523e", "theme/ground_dry_earth_cracked", 0.94, 0.0),
        m("#3c7438", "theme/plaster_mint_civil", 0.88, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.tree_planter.a", "Sandstone Avenue Tree Planter",
        ["street", "planter", "vegetation", "class:default"],
        pl_mats,
        [
            {"name": "pink_sandstone", "partColors": ["#edd6c8", "#6c523e", "#3c7438"]},
            {"name": "precast_grey", "partColors": ["#c8c6c0", "#6c523e", "#447e3c"]},
            {"name": "terracotta_brick", "partColors": ["#e2b8a4", "#6c523e", "#3a6e36"]},
        ],
        [
            box([2.2, 0.54, 2.2], [0, 0.27, 0], 0),
            box([1.8, 0.58, 1.8], [0, 0.29, 0], 1),
            sphere(0.65, [-0.35, 0.74, 0.25], 2, seg=6),
            sphere(0.55, [0.40, 0.70, -0.25], 2, seg=6),
        ],
    ))

    # 33. Vibrant Jaipur Chai & Samosa Stall (fixed rot to 10 degrees!)
    chai_mats = [
        m("#8c5634", "theme/wood_teak_fresh", 0.78, 0.0),
        m("#d24034", "theme/fabric_striped_red_white", 0.88, 0.0),
        m("#d0d5da", "theme/metal_ss_brushed_clean", 0.34, 0.78),
        m("#ffe48c", None, 0.20, 0.0, "#ffbe40", 3.2),
        m("#2a7e56", "theme/metal_tin_fading_green", 0.65, 0.25),
    ]
    chai_parts = [
        box([3.0, 0.95, 1.5], [0, 0.475, 0], 0),
        box([3.1, 0.12, 1.6], [0, 0.98, 0], 2),
        cyl(0.06, 2.6, [-1.45, 1.3, -0.72], 4, seg=6),
        cyl(0.06, 2.6, [1.45, 1.3, -0.72], 4, seg=6),
        cyl(0.06, 2.6, [-1.45, 1.3, 0.72], 4, seg=6),
        cyl(0.06, 2.6, [1.45, 1.3, 0.72], 4, seg=6),
        box([3.5, 0.12, 2.4], [0, 2.68, 0.05], 1, rot=[10, 0, 0]),
        cyl(0.24, 0.35, [-0.6, 1.20, 0.1], 2, seg=8),
        box([1.1, 0.52, 0.58], [0.65, 1.30, 0.1], 2),
        sphere(0.16, [0, 2.35, 0.2], 3, seg=6),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.chai_stall.a", "Jaipur Roadside Chai & Samosa Tapri",
        ["street", "market", "stall", "class:detail"],
        chai_mats,
        [
            {"name": "red_stripe", "partColors": ["#8c5634", "#d24034", "#d0d5da", "#ffe48c", "#2a7e56"]},
            {"name": "green_stripe", "partColors": ["#7e4e30", "#2c8256", "#d0d5da", "#ffe48c", "#c84638"]},
            {"name": "marigold_tarp", "partColors": ["#8c5634", "#e08a24", "#d0d5da", "#ffe48c", "#2c548c"]},
        ],
        chai_parts,
    ))

    # 34. Wooden Thela Fruit / Flower Cart (fixed wheel rot to 90 degrees!)
    cart_mats = [
        m("#7c4e2c", "theme/wood_weathered_grey_dry", 0.85, 0.0),
        m("#262a30", "theme/metal_wrought_iron_dark", 0.55, 0.70),
        m("#e88c24", "theme/plaster_mustard_fresh", 0.85, 0.0),
        m("#3c843c", "theme/plaster_mint_civil", 0.85, 0.0),
        m("#c83b34", "theme/fabric_striped_marigold_pink", 0.88, 0.0),
    ]
    cart_parts = [
        box([2.2, 0.22, 1.3], [0, 0.78, 0], 0),
        cyl(0.36, 0.10, [-0.75, 0.36, 0.68], 1, seg=8, rot=[90, 0, 0]),
        cyl(0.36, 0.10, [0.75, 0.36, 0.68], 1, seg=8, rot=[90, 0, 0]),
        cyl(0.36, 0.10, [-0.75, 0.36, -0.68], 1, seg=8, rot=[90, 0, 0]),
        cyl(0.36, 0.10, [0.75, 0.36, -0.68], 1, seg=8, rot=[90, 0, 0]),
        sphere(0.42, [-0.55, 1.08, 0], 2, seg=6),
        sphere(0.40, [0.05, 1.06, 0.1], 3, seg=6),
        sphere(0.38, [0.62, 1.05, -0.05], 4, seg=6),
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

    # 35. Roadside Peepal Chabutra & Vermilion Shrine (upgraded with lathe dome)
    chab_mats = [
        m("#efd8cc", "handmade_p5w19/sandstone_carved_plinth", 0.84, 0.0),
        m("#f8f4ec", "theme/stone_marble_white_honed", 0.50, 0.0),
        m("#d84c28", "theme/plaster_geru_fresh", 0.84, 0.0),
        m("#ffe088", None, 0.20, 0.0, "#ffaa30", 3.2),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.chabutra_shrine.a", "Roadside Sandstone Chabutra Shrine",
        ["street", "heritage", "shrine", "class:default"],
        chab_mats,
        [
            {"name": "pink_vermilion", "partColors": ["#efd8cc", "#f8f4ec", "#d84c28", "#ffe088"]},
            {"name": "marble_saffron", "partColors": ["#f2ece2", "#ffffff", "#e06224", "#ffe494"]},
            {"name": "ochre_shrine", "partColors": ["#e8ccb0", "#f8f4ec", "#cc4426", "#ffe088"]},
        ],
        [
            box([3.2, 0.55, 3.2], [0, 0.275, 0], 0),
            box([2.8, 0.14, 2.8], [0, 0.62, 0], 1),
            box([1.35, 1.65, 1.25], [0, 1.50, -0.35], 2),
            box([0.65, 0.95, 0.20], [0, 1.32, 0.30], 3),
            lathe([[0.78, 0.0], [0.82, 0.32], [0.55, 0.78], [0.18, 1.15], [0.0, 1.42]], [0, 2.32, -0.35], 1, seg=8),
        ],
    ))

    # 36. Arterial Road Median Planter Divider
    med_mats = [
        m("#e2ded6", "handmade_p5w19/kota_stone_plaza", 0.82, 0.0),
        m("#e8b62c", "theme/plaster_mustard_fresh", 0.78, 0.0),
        m("#22262a", "theme/stone_slate_dark", 0.82, 0.0),
        m("#3c743a", "theme/plaster_mint_civil", 0.88, 0.0),
    ]
    created.append(write_recipe(
        "handmade_p5w19.street.median_divider.a", "Arterial Median Planter Kerb",
        ["street", "roads", "median", "class:default"],
        med_mats,
        [
            {"name": "jaipur_yellow_black", "partColors": ["#e2ded6", "#e8b62c", "#22262a", "#3c743a"]},
            {"name": "sandstone_green", "partColors": ["#e2c4b4", "#e8b62c", "#22262a", "#447e3e"]},
            {"name": "clean_concrete", "partColors": ["#d4d0c8", "#f2f0e8", "#2a2e32", "#386e38"]},
        ],
        [
            box([8.0, 0.42, 1.05], [0, 0.21, 0], 0),
            box([2.0, 0.46, 1.09], [-2.0, 0.23, 0], 1),
            box([2.0, 0.46, 1.09], [2.0, 0.23, 0], 2),
            sphere(0.48, [-2.2, 0.68, 0], 3, seg=6),
            sphere(0.52, [0.0, 0.72, 0], 3, seg=6),
            sphere(0.48, [2.2, 0.68, 0], 3, seg=6),
        ],
    ))

    # Add 5 Hero Landmarks + 4 Ground-Reshaping Paving/Boundary Recipes + 4 Sculpted Jaipur Avenue Trees
    created.extend(build_hero_landmarks())
    created.extend(build_ground_kit())
    created.extend(build_vegetation_kit())

    print(f"Generated {len(created)} v4 GTA-6 recipes in {OUT_DIR}")


if __name__ == "__main__":
    main()
