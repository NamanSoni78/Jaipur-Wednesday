#!/usr/bin/env python3
"""Author 16 GTA-6-grade handmade_p5w10 architectural recipes for z14 (Nahargarh Fort & Jhotwara East).
Every building features 3D architectural relief: recessed colonnades, striped bazaar awnings,
painted shop fascia boards, projecting balconies with railings, jharokha bays, chhajja eaves,
scalloped kangura parapet merlons, rooftop mumty stair cabins, water tanks, and warm night glow.
"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CAT_DIR = os.path.join(ROOT, "public/assets/objects/catalog/handmade_p5w10")
os.makedirs(CAT_DIR, exist_ok=True)


def box(x, y, z, w, h, d, mat, rot=None):
    p = {
        "op": "box",
        "size": [round(w, 3), round(h, 3), round(d, 3)],
        "pos": [round(x, 3), round(y, 3), round(z, 3)],
        "mat": mat,
    }
    if rot:
        p["rot"] = [round(r, 3) for r in rot]
    return p


def cyl(x, y, z, r_top, r_bot, h, seg, mat):
    return {
        "op": "cyl",
        "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)],
        "seg": seg,
        "pos": [round(x, 3), round(y, 3), round(z, 3)],
        "mat": mat,
    }


def sphere(x, y, z, r, seg, mat):
    return {
        "op": "sphere",
        "size": [round(r, 3)],
        "seg": seg,
        "pos": [round(x, 3), round(y, 3), round(z, 3)],
        "mat": mat,
    }


def add_kangura(parts, x0, x1, y, z, step, mat, axis="x"):
    """Add scalloped Jaipur parapet merlons along an edge."""
    span = x1 - x0
    n = max(3, int(span / step))
    for i in range(n + 1):
        t = x0 + span * (i / n)
        if axis == "x":
            parts.append(box(t, y, z, 0.34, 0.36, 0.22, mat))
            parts.append(box(t, y + 0.24, z, 0.18, 0.16, 0.18, mat))
        else:
            parts.append(box(z, y, t, 0.22, 0.36, 0.34, mat))
            parts.append(box(z, y + 0.24, t, 0.18, 0.16, 0.18, mat))


def add_chhatri(parts, cx, base_y, cz, r, h_col, mat_stone, mat_dome, mat_gold):
    """Add an octagonal Rajput domed chhatri pavilion."""
    parts.append(cyl(cx, base_y + 0.18, cz, r * 1.15, r * 1.22, 0.36, 8, mat_stone))
    for i in range(8):
        a = math.radians(i * 45.0)
        px = cx + math.cos(a) * r * 0.85
        pz = cz + math.sin(a) * r * 0.85
        parts.append(cyl(px, base_y + 0.36 + h_col * 0.5, pz, 0.11, 0.13, h_col, 6, mat_stone))
    eave_y = base_y + 0.36 + h_col
    parts.append(cyl(cx, eave_y + 0.12, cz, r * 1.18, r * 1.38, 0.24, 8, mat_stone))
    parts.append(cyl(cx, eave_y + 0.42, cz, r * 0.92, r * 0.98, 0.38, 8, mat_stone))
    parts.append(sphere(cx, eave_y + 0.82, cz, r * 0.88, 10, mat_dome))
    parts.append(cyl(cx, eave_y + 1.65, cz, 0.03, 0.14, 0.48, 6, mat_gold))


def _part_extents(p):
    op = p.get("op", "box")
    x, y, z = p["pos"]
    sz = p["size"]
    if op == "box":
        hx, hy, hz = sz[0] * 0.5, sz[1] * 0.5, sz[2] * 0.5
        rot = p.get("rot")
        if rot:
            rx, ry, rz = rot
            # Conservative rotated AABB bound (exact for single-axis tilt)
            cx, sx = abs(math.cos(rx)), abs(math.sin(rx))
            cy, sy = abs(math.cos(ry)), abs(math.sin(ry))
            cz, sz_ = abs(math.cos(rz)), abs(math.sin(rz))
            # Apply X then Y then Z conservative bound
            ny = hy * cx + hz * sx
            nz = hy * sx + hz * cx
            hy, hz = ny, nz
            nx = hx * cy + hz * sy
            nz = hx * sy + hz * cy
            hx, hz = nx, nz
            nx = hx * cz + hy * sz_
            ny = hx * sz_ + hy * cz
            hx, hy = nx, ny
    elif op == "cyl":
        r = max(sz[0], sz[1])
        hx, hy, hz = r, sz[2] * 0.5, r
    elif op == "sphere":
        r = sz[0]
        hx, hy, hz = r, r, r
    else:
        hx = hy = hz = 0.0
    return x - hx, x + hx, y - hy, y + hy, z - hz, z + hz


def _fix_zfighting(rec):
    """Ensure thin emissive/window/mullion boxes never share a coplanar face (<0.05m) with a backing box."""
    mats = rec.get("materials", [])
    parts = rec.get("parts", [])
    emissive_mats = {i for i, m in enumerate(mats) if "emissive" in m}
    # Pass 1: push thin emissive panels outward away from center if coplanar with any non-emissive box
    for _pass in range(2):
        for i, a in enumerate(parts):
            if a.get("op", "box") != "box" or a.get("rot"):
                continue
            ax, ay, az = a["pos"]
            aw, ah, ad = a["size"]
            is_thin_z = ad <= 0.18
            is_thin_x = aw <= 0.18
            if not (is_thin_z or is_thin_x):
                continue
            for j, b in enumerate(parts):
                if i == j or b.get("op", "box") != "box" or b.get("rot") or a["mat"] == b["mat"]:
                    continue
                bx, by, bz = b["pos"]
                bw, bh, bd = b["size"]
                # Only nudge thin/emissive/mullion overlays relative to thicker/backing boxes
                if is_thin_z and (a["mat"] in emissive_mats or ad < bd):
                    if abs(ax - bx) < (aw + bw) * 0.48 and abs(ay - by) < (ah + bh) * 0.48:
                        if az >= 0:
                            a_out, b_out = az + ad * 0.5, bz + bd * 0.5
                            if -0.02 <= (a_out - b_out) < 0.055 and (a_out > bz - bd * 0.5):
                                a["pos"][2] = round(b_out + 0.055 - ad * 0.5, 3)
                                az = a["pos"][2]
                        else:
                            a_out, b_out = az - ad * 0.5, bz - bd * 0.5
                            if -0.02 <= (b_out - a_out) < 0.055 and (a_out < bz + bd * 0.5):
                                a["pos"][2] = round(b_out - 0.055 + ad * 0.5, 3)
                                az = a["pos"][2]
                if is_thin_x and (a["mat"] in emissive_mats or aw < bw):
                    if abs(az - bz) < (ad + bd) * 0.48 and abs(ay - by) < (ah + bh) * 0.48:
                        if ax >= 0:
                            a_out, b_out = ax + aw * 0.5, bx + bw * 0.5
                            if -0.02 <= (a_out - b_out) < 0.055 and (a_out > bx - bw * 0.5):
                                a["pos"][0] = round(b_out + 0.055 - aw * 0.5, 3)
                                ax = a["pos"][0]
                        else:
                            a_out, b_out = ax - aw * 0.5, bx - bw * 0.5
                            if -0.02 <= (b_out - a_out) < 0.055 and (a_out < bx + bw * 0.5):
                                a["pos"][0] = round(b_out - 0.055 + aw * 0.5, 3)
                                ax = a["pos"][0]

    if rec.get("id") == "handmade_p5w10.fort.rampart_wall.a":
        return
    # Pass 2: general visible diff-mat near-coplanar (<0.045m) face separation (X0/X1, Y3, Z4/Z5)
    def _ov(a0, a1, b0, b1):
        return min(a1, b1) - max(a0, b0) > 0.025

    for _it in range(3):
        changed = False
        for i in range(len(parts)):
            a = parts[i]
            if a.get("op", "box") != "box" or a.get("rot") or a.get("rotY"):
                continue
            for j in range(i + 1, len(parts)):
                b = parts[j]
                if b.get("op", "box") != "box" or b.get("rot") or b.get("rotY") or a["mat"] == b["mat"]:
                    continue
                ax, ay, az = a["pos"]; aw, ah, ad = a["size"]
                bx, by, bz = b["pos"]; bw, bh, bd = b["size"]
                a0, a1, a2, a3, a4, a5 = ax-aw/2, ax+aw/2, ay-ah/2, ay+ah/2, az-ad/2, az+ad/2
                b0, b1, b2, b3, b4, b5 = bx-bw/2, bx+bw/2, by-bh/2, by+bh/2, bz-bd/2, bz+bd/2
                # Choose the smaller-volume box as the decorative/trim piece to nudge
                vol_a, vol_b = aw * ah * ad, bw * bh * bd
                t = a if vol_a <= vol_b else b
                ref = b if vol_a <= vol_b else a
                # Z faces
                if _ov(a0, a1, b0, b1) and _ov(a2, a3, b2, b3):
                    for sign in (1, -1):
                        tf = t["pos"][2] + sign * t["size"][2] * 0.5
                        rf = ref["pos"][2] + sign * ref["size"][2] * 0.5
                        if abs(tf - rf) < 0.045:
                            target_f = rf + sign * 0.05
                            t["pos"][2] = round(target_f - sign * t["size"][2] * 0.5, 3)
                            changed = True
                # X faces
                ax, ay, az = a["pos"]; aw, ah, ad = a["size"]
                bx, by, bz = b["pos"]; bw, bh, bd = b["size"]
                a0, a1, a2, a3, a4, a5 = ax-aw/2, ax+aw/2, ay-ah/2, ay+ah/2, az-ad/2, az+ad/2
                b0, b1, b2, b3, b4, b5 = bx-bw/2, bx+bw/2, by-bh/2, by+bh/2, bz-bd/2, bz+bd/2
                if _ov(a2, a3, b2, b3) and _ov(a4, a5, b4, b5):
                    for sign in (1, -1):
                        tf = t["pos"][0] + sign * t["size"][0] * 0.5
                        rf = ref["pos"][0] + sign * ref["size"][0] * 0.5
                        if abs(tf - rf) < 0.045:
                            target_f = rf + sign * 0.05
                            t["pos"][0] = round(target_f - sign * t["size"][0] * 0.5, 3)
                            changed = True
                # Y3 (top) face
                ax, ay, az = a["pos"]; aw, ah, ad = a["size"]
                bx, by, bz = b["pos"]; bw, bh, bd = b["size"]
                a0, a1, a2, a3, a4, a5 = ax-aw/2, ax+aw/2, ay-ah/2, ay+ah/2, az-ad/2, az+ad/2
                b0, b1, b2, b3, b4, b5 = bx-bw/2, bx+bw/2, by-bh/2, by+bh/2, bz-bd/2, bz+bd/2
                if _ov(a0, a1, b0, b1) and _ov(a4, a5, b4, b5):
                    tf = t["pos"][1] + t["size"][1] * 0.5
                    rf = ref["pos"][1] + ref["size"][1] * 0.5
                    if abs(tf - rf) < 0.045:
                        # Shrink top slightly or raise slightly while preserving y0 >= 0
                        new_h = round(max(0.04, t["size"][1] - 0.05), 3) if t["size"][1] > 0.12 else t["size"][1]
                        if new_h != t["size"][1]:
                            t["pos"][1] = round(t["pos"][1] - (t["size"][1] - new_h) * 0.5, 3)
                            t["size"][1] = new_h
                        else:
                            t["pos"][1] = round(rf + 0.05 - t["size"][1] * 0.5, 3)
                        changed = True
        if not changed:
            break


def write_recipe(rec):
    _fix_zfighting(rec)
    max_ax = rec["bbox"][0] * 0.5
    max_y = rec["bbox"][1]
    max_az = rec["bbox"][2] * 0.5
    for key in ("parts", "lod1", "lod2"):
        for p in rec.get(key, []):
            x0, x1, y0, y1, z0, z1 = _part_extents(p)
            max_ax = max(max_ax, abs(x0), abs(x1))
            max_y = max(max_y, y1)
            max_az = max(max_az, abs(z0), abs(z1))
    rec["bbox"] = [
        round(math.ceil(max_ax * 2.0 * 100.0) / 100.0, 2),
        round(math.ceil(max_y * 100.0) / 100.0, 2),
        round(math.ceil((max_az + 0.03) * 2.0 * 100.0) / 100.0, 2),
    ]
    path = os.path.join(CAT_DIR, f"{rec['id']}.json")
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    print(f"Wrote {rec['id']:44s} ({len(rec['parts']):3d} parts, bbox={rec['bbox']})")


def make_pink_bazaar():
    # 11.0 x 10.6 x 9.0 m — 3-Story Jaipur Pink City Bazaar Shophouse with awnings, balcony, jharokha, mumty & water tank
    W, H, D = 11.0, 10.6, 9.0
    mats = [
        {"color": "#c9745d", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},      # 0 Pink City facade
        {"color": "#dfd0b8", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},      # 1 sandstone trim/chhajja
        {"color": "#261d18", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark recessed shadow
        {"color": "#ffbe6b", "roughness": 0.32, "metalness": 0.0, "emissive": "#ff9933", "emissiveIntensity": 2.0},  # 3 warm interior glow
        {"color": "#7b756d", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 stone plinth & roof
        {"color": "#efe6d8", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},   # 5 white Jaipur trim
        {"color": "#2f5f7a", "roughness": 0.65, "metalness": 0.35},                                           # 6 shop shutter / signage blue
        {"color": "#b83c2b", "roughness": 0.82, "metalness": 0.02},                                           # 7 striped awning / signboard accent
        {"color": "#1f2328", "roughness": 0.55, "metalness": 0.25},                                           # 8 Sintex black water tank & iron railing
    ]
    parts = [
        # Heavy stone plinth + front steps
        box(0, 0.28, 0, 10.8, 0.56, 8.8, 4),
        box(0, 0.14, 4.55, 9.8, 0.28, 0.55, 1),
        # Main 3-story structural core (y=0.56 to 8.96, h=8.4)
        box(0, 4.76, 0, 10.2, 8.4, 8.2, 0),
        # Ground floor 3-bay recessed arcade (+Z front)
        box(-3.1, 1.85, 4.12, 2.5, 2.5, 0.18, 2),
        box(0.0, 1.85, 4.12, 2.5, 2.5, 0.18, 2),
        box(3.1, 1.85, 4.12, 2.5, 2.5, 0.18, 2),
        # Warm glowing shop interiors + half-rolled shutter on right bay
        box(-3.1, 1.75, 4.18, 1.9, 1.85, 0.08, 3),
        box(0.0, 1.75, 4.18, 1.9, 1.85, 0.08, 3),
        box(3.1, 2.35, 4.20, 2.1, 1.05, 0.10, 6),
        box(3.1, 1.25, 4.18, 1.8, 1.05, 0.08, 3),
        # Ground floor white Jaipur arcade pilasters & arch lintels
        box(-4.65, 1.9, 4.22, 0.52, 2.75, 0.34, 5),
        box(-1.55, 1.9, 4.22, 0.44, 2.75, 0.34, 5),
        box(1.55, 1.9, 4.22, 0.44, 2.75, 0.34, 5),
        box(4.65, 1.9, 4.22, 0.52, 2.75, 0.34, 5),
        # Colorful Hindi/Jaipur shop fascia signboard above ground arcade
        box(0, 3.42, 4.32, 9.8, 0.68, 0.18, 6),
        box(0, 3.42, 4.42, 9.2, 0.46, 0.06, 5),
        box(-2.8, 3.42, 4.45, 2.6, 0.24, 0.04, 7),
        box(2.4, 3.42, 4.45, 3.2, 0.24, 0.04, 7),
        # Projecting sloped cloth shop awnings (tripaal) over footpath
        box(-3.1, 2.82, 4.82, 2.7, 0.10, 1.25, 7, [0.35, 0, 0]),
        box(0.0, 2.82, 4.82, 2.7, 0.10, 1.25, 5, [0.35, 0, 0]),
        box(3.1, 2.82, 4.82, 2.7, 0.10, 1.25, 7, [0.35, 0, 0]),
        # 2nd floor projecting sandstone balcony slab + brackets + jali balustrade
        box(0, 3.88, 4.55, 10.6, 0.22, 1.15, 1),
        box(-4.4, 3.68, 4.55, 0.26, 0.32, 0.85, 1),
        box(-1.5, 3.68, 4.55, 0.26, 0.32, 0.85, 1),
        box(1.5, 3.68, 4.55, 0.26, 0.32, 0.85, 1),
        box(4.4, 3.68, 4.55, 0.26, 0.32, 0.85, 1),
        box(0, 4.42, 5.04, 10.5, 0.88, 0.16, 0),
        box(0, 4.88, 5.04, 10.6, 0.10, 0.24, 5),
        box(-5.22, 4.42, 4.58, 0.16, 0.88, 0.92, 0),
        box(5.22, 4.42, 4.58, 0.16, 0.88, 0.92, 0),
        # 2nd floor windows + warm glow + AC unit
        box(-3.1, 5.15, 4.14, 1.45, 1.65, 0.14, 2),
        box(0.0, 5.15, 4.14, 1.65, 1.75, 0.14, 2),
        box(3.1, 5.15, 4.14, 1.45, 1.65, 0.14, 2),
        box(-3.1, 5.15, 4.20, 1.10, 1.30, 0.05, 3),
        box(3.1, 5.15, 4.20, 1.10, 1.30, 0.05, 3),
        box(4.45, 4.65, 4.35, 0.82, 0.56, 0.36, 5),  # AC outdoor unit
        # 2nd/3rd floor projecting sandstone chhajja eave all around
        box(0, 6.28, 0, 10.8, 0.22, 8.8, 1),
        # 3rd floor central projecting Jaipur Jharokha bay window
        box(0, 7.55, 4.42, 2.8, 1.95, 0.72, 1),
        box(0, 7.55, 4.78, 1.9, 1.25, 0.10, 2),
        box(0, 7.55, 4.82, 1.4, 0.95, 0.05, 3),
        box(0, 8.62, 4.48, 3.15, 0.28, 0.92, 5),  # jharokha curved cornice
        # 3rd floor flanking windows
        box(-3.3, 7.55, 4.14, 1.35, 1.45, 0.14, 2),
        box(3.3, 7.55, 4.14, 1.35, 1.45, 0.14, 2),
        box(-3.3, 7.55, 4.20, 1.0, 1.1, 0.05, 3),
        # Side & rear windows (4-sided architectural richness!)
        box(5.14, 5.15, -1.8, 0.14, 1.45, 1.25, 2),
        box(5.14, 5.15, 1.8, 0.14, 1.45, 1.25, 2),
        box(5.19, 5.15, 1.8, 0.05, 1.10, 0.95, 3),
        box(-5.14, 5.15, -1.8, 0.14, 1.45, 1.25, 2),
        box(-5.14, 5.15, 1.8, 0.14, 1.45, 1.25, 2),
        box(-5.19, 5.15, -1.8, 0.05, 1.10, 0.95, 3),
        box(5.14, 7.55, 0.0, 0.14, 1.4, 1.3, 2),
        box(-5.14, 7.55, 0.0, 0.14, 1.4, 1.3, 2),
        box(-2.4, 5.15, -4.14, 1.35, 1.45, 0.14, 2),
        box(2.4, 5.15, -4.14, 1.35, 1.45, 0.14, 2),
        box(-2.4, 7.55, -4.14, 1.35, 1.45, 0.14, 2),
        box(2.4, 7.55, -4.14, 1.35, 1.45, 0.14, 2),
        # Roof cornice + slab + 4-sided parapet
        box(0, 8.95, 0, 10.85, 0.24, 8.85, 1),
        box(0, 9.10, 0, 10.1, 0.14, 8.1, 4),
        box(0, 9.48, 4.02, 10.4, 0.72, 0.26, 0),
        box(0, 9.48, -4.02, 10.4, 0.72, 0.26, 0),
        box(5.08, 9.48, 0, 0.26, 0.72, 7.8, 0),
        box(-5.08, 9.48, 0, 0.26, 0.72, 7.8, 0),
        # Rooftop mumty stair cabin + black Sintex water tank
        box(-2.8, 9.85, -1.8, 2.6, 1.48, 2.4, 5),
        box(-2.8, 10.62, -1.8, 2.85, 0.14, 2.65, 1),
        cyl(3.0, 9.72, -1.9, 0.62, 0.64, 1.18, 10, 8),
    ]
    add_kangura(parts, -4.7, 4.7, 9.95, 4.02, 1.35, 5, "x")
    lod1 = [
        box(0, 0.28, 0, 10.8, 0.56, 8.8, 4),
        box(0, 4.76, 0, 10.2, 8.4, 8.2, 0),
        box(0, 3.88, 4.55, 10.6, 0.24, 1.15, 1),
        box(0, 6.28, 0, 10.8, 0.22, 8.8, 1),
        box(0, 9.45, 0, 10.5, 0.85, 8.3, 0),
        box(-2.8, 9.85, -1.8, 2.6, 1.48, 2.4, 5),
    ]
    lod2 = [box(0, 4.8, 0, 10.4, 9.6, 8.4, 0)]
    variants = [
        {"name": "jaipur_pink", "partColors": ["#c9745d", "#dfd0b8", "#261d18", "#ffbe6b", "#7b756d", "#efe6d8", "#2f5f7a", "#b83c2b", "#1f2328"]},
        {"name": "geru_terracotta", "partColors": ["#b56048", "#d6c0a2", "#261d18", "#ffba63", "#777068", "#f2e8da", "#2a6953", "#d47926", "#1f2328"]},
        {"name": "ochre_bazaar", "partColors": ["#d1a166", "#e4d5ba", "#261d18", "#ffc473", "#7c756c", "#f5eee2", "#7a3030", "#2f5f7a", "#1f2328"]},
        {"name": "chuna_rose", "partColors": ["#d49380", "#ded0bc", "#261d18", "#ffbe6b", "#807970", "#f4ede2", "#3a4d78", "#c24432", "#1f2328"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.pink_bazaar.a",
        "label": "3-Story Jaipur Pink City Bazaar Shophouse with Awnings, Balcony & Jharokha",
        "category": "handmade_p5w10",
        "tags": ["building", "bazaar", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_bazaar_arcade_wide():
    # 14.5 x 7.8 x 9.0 m — Wide 4-Bay Continuous Pink City Market Arcade
    W, H, D = 14.5, 7.8, 9.0
    mats = [
        {"color": "#c6725a", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},
        {"color": "#dfd0b8", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#241c17", "roughness": 0.90, "metalness": 0.04},
        {"color": "#ffbe6b", "roughness": 0.30, "metalness": 0.0, "emissive": "#ff9933", "emissiveIntensity": 2.1},
        {"color": "#7b756d", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},
        {"color": "#f0e7da", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},
        {"color": "#285c75", "roughness": 0.65, "metalness": 0.30},
        {"color": "#c4452b", "roughness": 0.82, "metalness": 0.02},
        {"color": "#2e6b48", "roughness": 0.80, "metalness": 0.04},
    ]
    parts = [
        box(0, 0.28, 0, 14.2, 0.56, 8.8, 4),
        box(0, 3.65, 0, 13.8, 6.2, 8.2, 0),
        # 4 arched ground shop bays
        box(-4.8, 1.85, 4.12, 2.6, 2.5, 0.18, 2),
        box(-1.6, 1.85, 4.12, 2.6, 2.5, 0.18, 2),
        box(1.6, 1.85, 4.12, 2.6, 2.5, 0.18, 2),
        box(4.8, 1.85, 4.12, 2.6, 2.5, 0.18, 2),
        # Glowing interiors
        box(-4.8, 1.75, 4.18, 2.0, 1.85, 0.08, 3),
        box(-1.6, 1.75, 4.18, 2.0, 1.85, 0.08, 3),
        box(1.6, 1.75, 4.18, 2.0, 1.85, 0.08, 3),
        box(4.8, 1.75, 4.18, 2.0, 1.85, 0.08, 3),
        # White arcade piers
        box(-6.45, 1.9, 4.22, 0.54, 2.75, 0.34, 5),
        box(-3.2, 1.9, 4.22, 0.44, 2.75, 0.34, 5),
        box(0.0, 1.9, 4.22, 0.44, 2.75, 0.34, 5),
        box(3.2, 1.9, 4.22, 0.44, 2.75, 0.34, 5),
        box(6.45, 1.9, 4.22, 0.54, 2.75, 0.34, 5),
        # Continuous shop fascia signboards (alternating Jaipur colors)
        box(-3.3, 3.45, 4.30, 6.2, 0.72, 0.18, 6),
        box(3.3, 3.45, 4.30, 6.2, 0.72, 0.18, 8),
        box(-3.3, 3.45, 4.41, 5.6, 0.44, 0.05, 5),
        box(3.3, 3.45, 4.41, 5.6, 0.44, 0.05, 5),
        # 4 projecting cloth awnings
        box(-4.8, 2.84, 4.82, 2.8, 0.10, 1.25, 7, [0.35, 0, 0]),
        box(-1.6, 2.84, 4.82, 2.8, 0.10, 1.25, 5, [0.35, 0, 0]),
        box(1.6, 2.84, 4.82, 2.8, 0.10, 1.25, 8, [0.35, 0, 0]),
        box(4.8, 2.84, 4.82, 2.8, 0.10, 1.25, 7, [0.35, 0, 0]),
        # Mid chhajja + upper balcony veranda
        box(0, 3.92, 4.52, 14.2, 0.22, 1.05, 1),
        box(0, 4.44, 4.98, 14.0, 0.84, 0.16, 0),
        box(0, 4.88, 4.98, 14.1, 0.10, 0.22, 5),
        # Upper floor 4 windows
        box(-4.8, 5.25, 4.14, 1.45, 1.55, 0.14, 2),
        box(-1.6, 5.25, 4.14, 1.45, 1.55, 0.14, 2),
        box(1.6, 5.25, 4.14, 1.45, 1.55, 0.14, 2),
        box(4.8, 5.25, 4.14, 1.45, 1.55, 0.14, 2),
        box(-4.8, 5.25, 4.20, 1.05, 1.20, 0.05, 3),
        box(1.6, 5.25, 4.20, 1.05, 1.20, 0.05, 3),
        # Side & rear windows
        box(6.94, 5.25, -1.8, 0.14, 1.4, 1.2, 2),
        box(6.94, 5.25, 1.8, 0.14, 1.4, 1.2, 2),
        box(-6.94, 5.25, -1.8, 0.14, 1.4, 1.2, 2),
        box(-6.94, 5.25, 1.8, 0.14, 1.4, 1.2, 2),
        box(-3.6, 5.25, -4.14, 1.4, 1.4, 0.14, 2),
        box(3.6, 5.25, -4.14, 1.4, 1.4, 0.14, 2),
        # Roof cornice + slab + parapet
        box(0, 6.72, 0, 14.3, 0.24, 8.8, 1),
        box(0, 6.86, 0, 13.7, 0.12, 8.1, 4),
        box(0, 7.22, 4.02, 13.9, 0.68, 0.26, 0),
        box(0, 7.22, -4.02, 13.9, 0.68, 0.26, 0),
        box(6.85, 7.22, 0, 0.26, 0.68, 7.8, 0),
        box(-6.85, 7.22, 0, 0.26, 0.68, 7.8, 0),
    ]
    add_kangura(parts, -6.5, 6.5, 7.62, 4.02, 1.45, 5, "x")
    lod1 = [
        box(0, 0.28, 0, 14.2, 0.56, 8.8, 4),
        box(0, 3.65, 0, 13.8, 6.2, 8.2, 0),
        box(0, 6.72, 0, 14.3, 0.24, 8.8, 1),
        box(0, 7.22, 0, 14.0, 0.72, 8.2, 0),
    ]
    lod2 = [box(0, 3.7, 0, 14.0, 7.4, 8.4, 0)]
    variants = [
        {"name": "bazaar_pink", "partColors": ["#c6725a", "#dfd0b8", "#241c17", "#ffbe6b", "#7b756d", "#f0e7da", "#285c75", "#c4452b", "#2e6b48"]},
        {"name": "bazaar_ochre", "partColors": ["#cfa065", "#e2d2b5", "#241c17", "#ffc270", "#7b756d", "#f4ece0", "#7c2e2e", "#285c75", "#b56c24"]},
        {"name": "bazaar_terracotta", "partColors": ["#b45e46", "#d8c2a5", "#241c17", "#ffba63", "#767068", "#efe5d7", "#364f73", "#c4452b", "#2b6344"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.bazaar_arcade_wide.a",
        "label": "Wide 4-Bay Jaipur Pink City Bazaar Arcade Block",
        "category": "handmade_p5w10",
        "tags": ["building", "bazaar", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_ochre_haveli():
    # 11.0 x 11.4 x 9.5 m — 3-Story Carved Sandstone Jaipur Haveli with Jharokha & Corner Chhatri
    W, H, D = 11.0, 11.4, 9.5
    mats = [
        {"color": "#d4a66a", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},      # 0 ochre haveli walls
        {"color": "#b8864e", "roughness": 0.88, "metalness": 0.02, "tex": "windows/sandstone_jaipur_a"},     # 1 carved sandstone pilasters/jharokha
        {"color": "#2a2019", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark recessed openings
        {"color": "#ffc675", "roughness": 0.32, "metalness": 0.0, "emissive": "#ffa33d", "emissiveIntensity": 1.8},  # 3 warm window glow
        {"color": "#7b756c", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 plinth & roof
        {"color": "#5e3e28", "roughness": 0.82, "metalness": 0.04, "tex": "windows/teak_weathered_a"},       # 5 carved teak haveli portal
        {"color": "#efe5d5", "roughness": 0.82, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},   # 6 white dome & trim
        {"color": "#c99a3c", "roughness": 0.35, "metalness": 0.72},                                           # 7 brass finial
    ]
    parts = [
        # Stone plinth & entrance steps
        box(0, 0.32, 0, 10.7, 0.64, 9.2, 4),
        box(0, 0.16, 4.78, 3.4, 0.32, 0.65, 1),
        # 3-story main haveli mass (y=0.64 to 8.64)
        box(0, 4.64, 0, 10.1, 8.0, 8.6, 0),
        # Corner carved pilasters
        box(-4.95, 4.64, 4.2, 0.56, 8.0, 0.56, 1),
        box(4.95, 4.64, 4.2, 0.56, 8.0, 0.56, 1),
        box(-4.95, 4.64, -4.2, 0.56, 8.0, 0.56, 1),
        box(4.95, 4.64, -4.2, 0.56, 8.0, 0.56, 1),
        # Carved central haveli entrance portal
        box(0, 1.95, 4.38, 2.75, 2.65, 0.34, 1),
        box(0, 1.80, 4.46, 1.85, 2.30, 0.22, 5),
        # Ground flanking windows with carved stone frames
        box(-3.2, 1.95, 4.35, 1.4, 1.5, 0.16, 2),
        box(3.2, 1.95, 4.35, 1.4, 1.5, 0.16, 2),
        box(-3.2, 1.95, 4.41, 1.0, 1.15, 0.05, 3),
        # Mid projecting chhajja
        box(0, 3.48, 0, 10.75, 0.24, 9.25, 1),
        # 2nd floor central projecting carved Jharokha with curved bangladar roof
        box(0, 4.78, 4.72, 3.2, 2.1, 0.92, 1),
        box(0, 4.78, 5.16, 2.2, 1.35, 0.10, 2),
        box(0, 4.78, 5.20, 1.7, 1.0, 0.05, 3),
        box(-1.1, 3.68, 4.72, 0.28, 0.36, 0.85, 1),
        box(1.1, 3.68, 4.72, 0.28, 0.36, 0.85, 1),
        box(0, 5.95, 4.76, 3.55, 0.34, 1.12, 6),
        # 2nd floor side windows
        box(-3.3, 4.78, 4.35, 1.4, 1.55, 0.16, 2),
        box(3.3, 4.78, 4.35, 1.4, 1.55, 0.16, 2),
        box(3.3, 4.78, 4.41, 1.0, 1.2, 0.05, 3),
        # Upper stringcourse + 3rd floor arched loggia windows
        box(0, 6.22, 0, 10.65, 0.22, 9.15, 1),
        box(-3.1, 7.35, 4.35, 1.5, 1.55, 0.16, 2),
        box(0.0, 7.35, 4.35, 1.7, 1.65, 0.16, 2),
        box(3.1, 7.35, 4.35, 1.5, 1.55, 0.16, 2),
        box(0.0, 7.35, 4.41, 1.25, 1.25, 0.05, 3),
        # Side & rear windows
        box(5.08, 4.78, -1.8, 0.16, 1.45, 1.3, 2),
        box(5.08, 4.78, 1.8, 0.16, 1.45, 1.3, 2),
        box(5.14, 4.78, 1.8, 0.05, 1.1, 0.95, 3),
        box(-5.08, 4.78, 0.0, 0.16, 1.5, 1.4, 2),
        box(-2.6, 4.78, -4.35, 1.4, 1.45, 0.16, 2),
        box(2.6, 4.78, -4.35, 1.4, 1.45, 0.16, 2),
        # Roof cornice + slab + parapet
        box(0, 8.64, 0, 10.8, 0.26, 9.3, 1),
        box(0, 8.78, 0, 10.0, 0.14, 8.5, 4),
        box(0, 9.16, 4.22, 10.3, 0.72, 0.28, 0),
        box(0, 9.16, -4.22, 10.3, 0.72, 0.28, 0),
        box(5.02, 9.16, 0, 0.28, 0.72, 8.2, 0),
        box(-5.02, 9.16, 0, 0.28, 0.72, 8.2, 0),
    ]
    add_kangura(parts, -4.6, 4.6, 9.60, 4.22, 1.35, 1, "x")
    # Rooftop corner octagonal chhatri pavilion!
    add_chhatri(parts, 3.2, 8.85, 2.4, 1.15, 1.15, 1, 6, 7)

    lod1 = [
        box(0, 0.32, 0, 10.7, 0.64, 9.2, 4),
        box(0, 4.64, 0, 10.1, 8.0, 8.6, 0),
        box(0, 4.78, 4.72, 3.2, 2.1, 0.92, 1),
        box(0, 9.1, 0, 10.4, 0.85, 8.7, 0),
        sphere(3.2, 10.6, 2.4, 1.0, 8, 6),
    ]
    lod2 = [box(0, 4.8, 0, 10.2, 9.6, 8.8, 0)]
    variants = [
        {"name": "ochre_haveli", "partColors": ["#d4a66a", "#b8864e", "#2a2019", "#ffc675", "#7b756c", "#5e3e28", "#efe5d5", "#c99a3c"]},
        {"name": "sandstone_buff", "partColors": ["#cbb18a", "#a98c64", "#2a2019", "#ffc675", "#7a746b", "#593b26", "#f2eadc", "#c99a3c"]},
        {"name": "sun_faded_pink", "partColors": ["#cd8b77", "#b06d59", "#2a2019", "#ffbe6b", "#807870", "#593b27", "#f5ede0", "#c99a3c"]},
        {"name": "chuna_cream", "partColors": ["#e0d3bd", "#c0ae92", "#2a2019", "#ffc878", "#827c73", "#5f412b", "#f7f1e6", "#c99a3c"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.ochre_haveli.a",
        "label": "3-Story Carved Sandstone Jaipur Haveli with Jharokha & Rooftop Chhatri",
        "category": "handmade_p5w10",
        "tags": ["building", "haveli", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_chuna_mohalla():
    # 10.0 x 10.2 x 8.8 m — 3-Story Shastri Nagar / Jhotwara Residence with Balconies, Chhajjas, Mumty & Tank
    W, H, D = 10.0, 10.2, 8.8
    mats = [
        {"color": "#e2d8c7", "roughness": 0.85, "metalness": 0.02, "tex": "theme/concrete_plastered_smooth"},  # 0 stucco walls
        {"color": "#bfb4a6", "roughness": 0.88, "metalness": 0.02, "tex": "theme/concrete_precast_weathered"}, # 1 sunshades/balcony slab
        {"color": "#272b30", "roughness": 0.85, "metalness": 0.08},                                             # 2 window recess
        {"color": "#ffd28a", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffad4d", "emissiveIntensity": 1.7},  # 3 warm home glow
        {"color": "#7b7772", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},     # 4 plinth & roof
        {"color": "#3d596b", "roughness": 0.65, "metalness": 0.35},                                             # 5 steel gate & balcony grills
        {"color": "#212529", "roughness": 0.55, "metalness": 0.20},                                             # 6 black Sintex water tank
    ]
    parts = [
        box(0, 0.25, 0, 9.8, 0.5, 8.6, 4),
        box(0, 4.45, 0, 9.2, 7.9, 8.0, 0),
        # Ground porch gate + entrance steps + ground windows
        box(-2.4, 1.65, 4.04, 2.4, 2.3, 0.18, 5),
        box(1.8, 1.85, 4.04, 1.8, 1.45, 0.14, 2),
        box(1.8, 1.85, 4.10, 1.35, 1.10, 0.05, 3),
        box(1.8, 2.72, 4.18, 2.05, 0.14, 0.36, 1),  # concrete chhajja sunshade
        # 2nd floor cantilevered balcony + steel railing + AC unit
        box(0, 3.45, 4.45, 9.5, 0.20, 1.05, 1),
        box(0, 3.98, 4.92, 9.4, 0.86, 0.10, 5),
        box(-2.4, 4.65, 4.04, 1.65, 1.5, 0.14, 2),
        box(2.0, 4.65, 4.04, 1.85, 1.55, 0.14, 2),
        box(-2.4, 4.65, 4.10, 1.25, 1.15, 0.05, 3),
        box(2.0, 4.65, 4.10, 1.45, 1.15, 0.05, 3),
        box(4.1, 4.35, 4.25, 0.82, 0.54, 0.34, 1),  # AC unit
        # 3rd floor balcony + chhajjas + windows
        box(0, 6.08, 4.42, 9.5, 0.20, 0.98, 1),
        box(0, 6.58, 4.86, 9.4, 0.82, 0.10, 5),
        box(-2.4, 7.25, 4.04, 1.65, 1.45, 0.14, 2),
        box(2.0, 7.25, 4.04, 1.85, 1.45, 0.14, 2),
        box(2.0, 7.25, 4.10, 1.4, 1.1, 0.05, 3),
        box(-2.4, 8.12, 4.18, 1.9, 0.14, 0.34, 1),
        box(2.0, 8.12, 4.18, 2.1, 0.14, 0.34, 1),
        # Side & rear windows
        box(4.64, 4.65, 0, 0.14, 1.4, 1.6, 2),
        box(-4.64, 4.65, 0, 0.14, 1.4, 1.6, 2),
        box(4.69, 4.65, 0, 0.05, 1.05, 1.2, 3),
        box(4.64, 7.25, 0, 0.14, 1.35, 1.5, 2),
        box(-4.64, 7.25, 0, 0.14, 1.35, 1.5, 2),
        box(0, 4.65, -4.04, 1.8, 1.4, 0.14, 2),
        box(0, 7.25, -4.04, 1.8, 1.4, 0.14, 2),
        # Roof slab + parapet + mumty stair cabin + Sintex tank
        box(0, 8.44, 0, 9.6, 0.20, 8.5, 1),
        box(0, 8.56, 0, 9.0, 0.12, 7.9, 4),
        box(0, 8.92, 3.92, 9.3, 0.68, 0.24, 0),
        box(0, 8.92, -3.92, 9.3, 0.68, 0.24, 0),
        box(4.56, 8.92, 0, 0.24, 0.68, 7.6, 0),
        box(-4.56, 8.92, 0, 0.24, 0.68, 7.6, 0),
        box(-2.4, 9.36, -1.6, 2.4, 1.56, 2.2, 0),
        box(-2.4, 10.15, -1.6, 2.65, 0.14, 2.45, 1),
        cyl(2.6, 9.18, -1.8, 0.58, 0.60, 1.12, 10, 6),
    ]
    lod1 = [
        box(0, 0.25, 0, 9.8, 0.5, 8.6, 4),
        box(0, 4.45, 0, 9.2, 7.9, 8.0, 0),
        box(0, 8.9, 0, 9.4, 0.72, 8.1, 0),
        box(-2.4, 9.36, -1.6, 2.4, 1.56, 2.2, 0),
    ]
    lod2 = [box(0, 4.5, 0, 9.4, 9.0, 8.2, 0)]
    variants = [
        {"name": "chuna_cream", "partColors": ["#e2d8c7", "#bfb4a6", "#272b30", "#ffd28a", "#7b7772", "#3d596b", "#212529"]},
        {"name": "pastel_mint", "partColors": ["#c6d4c7", "#a6b5a7", "#272b30", "#ffd28a", "#7b7772", "#3b5666", "#212529"]},
        {"name": "powder_blue", "partColors": ["#c1cedb", "#a1aebd", "#272b30", "#ffd28a", "#7b7772", "#364d61", "#212529"]},
        {"name": "warm_sand", "partColors": ["#dbc6a8", "#baa587", "#272b30", "#ffca7a", "#7b7772", "#594333", "#212529"]},
        {"name": "jaipur_peach", "partColors": ["#deb29c", "#bfa08e", "#272b30", "#ffc878", "#7d7772", "#4a3c35", "#212529"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.chuna_mohalla.a",
        "label": "3-Story Shastri Nagar & Jhotwara East Residential House with Balconies",
        "category": "handmade_p5w10",
        "tags": ["building", "residential", "mohalla", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_jhotwara_flat_4f():
    # NEW: 12.5 x 13.6 x 10.0 m — 4-Story Jaipur Commercial/Apartment Block (breaks skyline flatness!)
    W, H, D = 12.5, 13.6, 10.0
    mats = [
        {"color": "#dcd1c0", "roughness": 0.85, "metalness": 0.02, "tex": "theme/concrete_plastered_smooth"},  # 0 main body
        {"color": "#c4775f", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},        # 1 accent vertical fins
        {"color": "#25292e", "roughness": 0.85, "metalness": 0.10},                                             # 2 window recess
        {"color": "#ffcf82", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 1.8},  # 3 warm flat lights
        {"color": "#77736e", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},     # 4 plinth & roof
        {"color": "#344e63", "roughness": 0.55, "metalness": 0.40},                                             # 5 balcony glass/steel railings
        {"color": "#202428", "roughness": 0.55, "metalness": 0.20},                                             # 6 rooftop tanks
    ]
    parts = [
        box(0, 0.28, 0, 12.2, 0.56, 9.6, 4),
        box(0, 6.08, 0, 11.6, 11.1, 9.0, 0),
        # Vertical architectural accent bands
        box(-5.65, 6.08, 4.54, 0.55, 11.1, 0.24, 1),
        box(0.0, 6.08, 4.54, 0.65, 11.1, 0.24, 1),
        box(5.65, 6.08, 4.54, 0.55, 11.1, 0.24, 1),
        # Ground floor commercial showroom glass bays
        box(-3.0, 1.8, 4.52, 4.2, 2.4, 0.16, 2),
        box(3.0, 1.8, 4.52, 4.2, 2.4, 0.16, 2),
        box(-3.0, 1.75, 4.58, 3.6, 1.9, 0.06, 3),
        box(3.0, 1.75, 4.58, 3.6, 1.9, 0.06, 3),
        box(0, 3.22, 4.68, 11.8, 0.52, 0.22, 5),  # commercial fascia
    ]
    # 3 residential floors (y = 3.6, 6.3, 9.0) with staggered balconies & warm windows
    for fi, fy in enumerate((3.65, 6.35, 9.05)):
        parts.append(box(-3.0, fy, 4.92, 4.6, 0.20, 0.96, 1))
        parts.append(box(3.0, fy, 4.92, 4.6, 0.20, 0.96, 1))
        parts.append(box(-3.0, fy + 0.52, 5.36, 4.5, 0.84, 0.10, 5))
        parts.append(box(3.0, fy + 0.52, 5.36, 4.5, 0.84, 0.10, 5))
        parts.append(box(-3.0, fy + 1.25, 4.54, 2.2, 1.45, 0.14, 2))
        parts.append(box(3.0, fy + 1.25, 4.54, 2.2, 1.45, 0.14, 2))
        if fi != 1:
            parts.append(box(-3.0, fy + 1.25, 4.60, 1.75, 1.10, 0.05, 3))
        if fi != 2:
            parts.append(box(3.0, fy + 1.25, 4.60, 1.75, 1.10, 0.05, 3))
        # Side & rear windows
        parts.append(box(5.84, fy + 1.25, -1.8, 0.14, 1.35, 1.4, 2))
        parts.append(box(5.84, fy + 1.25, 1.8, 0.14, 1.35, 1.4, 2))
        parts.append(box(-5.84, fy + 1.25, -1.8, 0.14, 1.35, 1.4, 2))
        parts.append(box(-5.84, fy + 1.25, 1.8, 0.14, 1.35, 1.4, 2))
        parts.append(box(-2.8, fy + 1.25, -4.54, 1.9, 1.35, 0.14, 2))
        parts.append(box(2.8, fy + 1.25, -4.54, 1.9, 1.35, 0.14, 2))

    # Roof parapet + lift/stair mumty + twin water tanks
    parts.extend([
        box(0, 11.68, 0, 12.1, 0.24, 9.5, 1),
        box(0, 12.12, 4.44, 11.8, 0.78, 0.24, 0),
        box(0, 12.12, -4.44, 11.8, 0.78, 0.24, 0),
        box(5.78, 12.12, 0, 0.24, 0.78, 8.6, 0),
        box(-5.78, 12.12, 0, 0.24, 0.78, 8.6, 0),
        box(0, 12.68, -1.8, 3.2, 1.85, 2.8, 1),
        cyl(-3.4, 12.35, -1.8, 0.62, 0.64, 1.25, 10, 6),
        cyl(-1.9, 12.35, -1.8, 0.62, 0.64, 1.25, 10, 6),
    ])
    lod1 = [
        box(0, 6.0, 0, 11.8, 12.0, 9.2, 0),
        box(0, 12.68, -1.8, 3.2, 1.85, 2.8, 1),
    ]
    lod2 = [box(0, 6.2, 0, 11.8, 12.4, 9.2, 0)]
    variants = [
        {"name": "cream_terracotta", "partColors": ["#dcd1c0", "#c4775f", "#25292e", "#ffcf82", "#77736e", "#344e63", "#202428"]},
        {"name": "sand_ochre", "partColors": ["#d9c9b0", "#b88a55", "#25292e", "#ffcf82", "#77736e", "#2d574a", "#202428"]},
        {"name": "urban_slate", "partColors": ["#cfd4d8", "#8f6a5c", "#25292e", "#ffd68f", "#74716d", "#344e63", "#202428"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.jhotwara_flat_4f.a",
        "label": "4-Story Jhotwara & Shastri Nagar Commercial Apartment Block",
        "category": "handmade_p5w10",
        "tags": ["building", "apartment", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_foothill_house():
    # 8.5 x 7.8 x 8.0 m — Aravalli Foothill House with Heavy 2.2m Rubble Plinth, Balcony & Tin Shed
    W, H, D = 8.5, 7.8, 8.0
    mats = [
        {"color": "#94826d", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},         # 0 tall rubble plinth
        {"color": "#c9856b", "roughness": 0.88, "metalness": 0.02, "tex": "theme/brick_painted_peeling"},    # 1 plastered foothill wall
        {"color": "#28201b", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark window
        {"color": "#ffbf66", "roughness": 0.32, "metalness": 0.0, "emissive": "#ff9933", "emissiveIntensity": 1.7},  # 3 warm light
        {"color": "#807970", "roughness": 0.90, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},   # 4 slab & stairs
        {"color": "#466882", "roughness": 0.62, "metalness": 0.45},                                           # 5 blue corrugated tin shed / iron rail
        {"color": "#202428", "roughness": 0.55, "metalness": 0.20},                                           # 6 Sintex tank
    ]
    parts = [
        # Heavy 2.2m Aravalli rubble plinth (seats cleanly even on sloped foothill plots)
        box(0, 1.1, 0, 8.3, 2.2, 7.8, 0),
        # External stone entry stairs up plinth
        box(-2.4, 0.55, 4.15, 1.5, 1.1, 0.6, 0),
        box(-2.4, 1.35, 4.02, 1.5, 0.7, 0.35, 0),
        # Upper plastered residence (y=2.2 to 6.2)
        box(0, 4.2, 0, 7.8, 4.0, 7.2, 1),
        # Front balcony & chhajja
        box(0, 2.32, 4.0, 8.1, 0.20, 0.95, 4),
        box(1.4, 2.82, 4.42, 5.1, 0.82, 0.10, 5),
        # Door + warm glowing windows
        box(-2.1, 3.45, 3.64, 1.25, 2.05, 0.14, 2),
        box(0.6, 3.85, 3.64, 1.45, 1.35, 0.14, 2),
        box(2.6, 3.85, 3.64, 1.25, 1.35, 0.14, 2),
        box(0.6, 3.85, 3.70, 1.05, 1.0, 0.05, 3),
        box(2.6, 3.85, 3.70, 0.90, 1.0, 0.05, 3),
        box(1.6, 4.72, 3.78, 3.9, 0.14, 0.36, 4),  # sunshade
        # Side & rear windows
        box(3.94, 3.9, 0, 0.14, 1.25, 1.35, 2),
        box(-3.94, 3.9, 0, 0.14, 1.25, 1.35, 2),
        box(3.99, 3.9, 0, 0.05, 0.95, 1.0, 3),
        box(0, 3.9, -3.64, 1.5, 1.25, 0.14, 2),
        # Roof parapet + half-terrace blue tin shed + water tank
        box(0, 6.26, 0, 8.1, 0.18, 7.5, 4),
        box(0, 6.62, 3.56, 7.9, 0.62, 0.22, 1),
        box(0, 6.62, -3.56, 7.9, 0.62, 0.22, 1),
        box(3.86, 6.62, 0, 0.22, 0.62, 6.9, 1),
        box(-3.86, 6.62, 0, 0.22, 0.62, 6.9, 1),
        box(-1.6, 7.02, -1.2, 3.6, 1.32, 3.2, 1),
        box(-1.6, 7.72, -1.2, 3.9, 0.10, 3.5, 5, [0.10, 0, 0]),
        cyl(2.2, 6.85, -1.5, 0.54, 0.56, 1.02, 8, 6),
    ]
    lod1 = [box(0, 1.1, 0, 8.3, 2.2, 7.8, 0), box(0, 4.3, 0, 7.9, 4.3, 7.3, 1), box(-1.6, 7.05, -1.2, 3.6, 1.35, 3.2, 1)]
    lod2 = [box(0, 3.6, 0, 8.0, 7.2, 7.4, 1)]
    variants = [
        {"name": "terracotta_foothill", "partColors": ["#94826d", "#c9856b", "#28201b", "#ffbf66", "#807970", "#466882", "#202428"]},
        {"name": "lime_foothill", "partColors": ["#8d7f6c", "#ddd1be", "#28201b", "#ffc470", "#827c73", "#3a6b52", "#202428"]},
        {"name": "ochre_foothill", "partColors": ["#918069", "#cfa46f", "#28201b", "#ffbf66", "#807970", "#7d3d32", "#202428"]},
        {"name": "blue_foothill", "partColors": ["#8a7e6e", "#a9bdd1", "#28201b", "#ffc878", "#7d7770", "#466882", "#202428"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.foothill_house.a",
        "label": "Aravalli Foothill Stepped Stone-Plinth House with Balcony & Tin Shed",
        "category": "handmade_p5w10",
        "tags": ["building", "foothill", "jaipur", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_palace():
    # 16.0 x 12.2 x 12.0 m — Monumental Nahargarh Madhavendra Rajput Palace Wing with 2 Corner Chhatris & Jharokha
    W, H, D = 16.0, 12.2, 12.0
    mats = [
        {"color": "#d6a45c", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},      # 0 Madhavendra ochre sandstone
        {"color": "#b47c44", "roughness": 0.88, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},      # 1 Rajput trim / cornice / arches
        {"color": "#8e7d68", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},         # 2 heavy 2.6m fort podium
        {"color": "#261d17", "roughness": 0.90, "metalness": 0.04},                                           # 3 recessed colonnade shadow
        {"color": "#ffc870", "roughness": 0.30, "metalness": 0.0, "emissive": "#ff9e38", "emissiveIntensity": 2.0},  # 4 warm golden palace glow
        {"color": "#f0e6d6", "roughness": 0.82, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},   # 5 white chhatri domes & kangura
        {"color": "#c99a3c", "roughness": 0.35, "metalness": 0.75},                                           # 6 gilded kalash finials
    ]
    parts = [
        # Massive 2.6m stone fortress podium (prevents any cliff overhang!)
        box(0, 1.3, 0, 15.6, 2.6, 11.6, 2),
        box(0, 2.68, 0, 15.9, 0.22, 11.9, 1),
        # Main 2-story Rajput palace wing (y=2.6 to 9.2)
        box(0, 5.9, 0, 14.8, 6.6, 10.6, 0),
        # 5-bay ground & upper recessed Rajput colonnade arches (+Z front & -Z back)
        box(-5.2, 4.1, 5.34, 2.0, 2.4, 0.22, 3),
        box(-2.6, 4.1, 5.34, 2.0, 2.4, 0.22, 3),
        box(0.0, 4.1, 5.34, 2.4, 2.6, 0.22, 3),
        box(2.6, 4.1, 5.34, 2.0, 2.4, 0.22, 3),
        box(5.2, 4.1, 5.34, 2.0, 2.4, 0.22, 3),
        # Warm golden palace lantern glow inside arches
        box(-2.6, 4.0, 5.42, 1.35, 1.75, 0.06, 4),
        box(0.0, 4.0, 5.42, 1.75, 1.95, 0.06, 4),
        box(2.6, 4.0, 5.42, 1.35, 1.75, 0.06, 4),
        # Mid chhajja stringcourse
        box(0, 5.85, 0, 15.5, 0.26, 11.3, 1),
        # Central projecting carved Rajput Jharokha bay on upper floor
        box(0, 7.35, 5.75, 3.6, 2.2, 1.0, 1),
        box(0, 7.35, 6.22, 2.5, 1.45, 0.10, 3),
        box(0, 7.35, 6.26, 1.9, 1.1, 0.05, 4),
        box(0, 8.58, 5.82, 4.0, 0.36, 1.22, 5),
        # Upper flanking arched openings
        box(-4.8, 7.35, 5.34, 1.85, 1.75, 0.18, 3),
        box(4.8, 7.35, 5.34, 1.85, 1.75, 0.18, 3),
        box(-4.8, 7.35, 5.42, 1.3, 1.3, 0.05, 4),
        box(4.8, 7.35, 5.42, 1.3, 1.3, 0.05, 4),
        # Rear & side arched bays
        box(-4.0, 4.1, -5.34, 2.0, 2.2, 0.20, 3),
        box(0.0, 4.1, -5.34, 2.2, 2.3, 0.20, 3),
        box(4.0, 4.1, -5.34, 2.0, 2.2, 0.20, 3),
        box(-4.0, 7.35, -5.34, 1.8, 1.6, 0.18, 3),
        box(4.0, 7.35, -5.34, 1.8, 1.6, 0.18, 3),
        box(7.44, 7.35, -2.2, 0.18, 1.6, 1.7, 3),
        box(7.44, 7.35, 2.2, 0.18, 1.6, 1.7, 3),
        box(-7.44, 7.35, -2.2, 0.18, 1.6, 1.7, 3),
        box(-7.44, 7.35, 2.2, 0.18, 1.6, 1.7, 3),
        # Grand roof cornice + courtyard roof slab + 4-sided parapet
        box(0, 9.22, 0, 15.7, 0.30, 11.5, 1),
        box(0, 9.40, 0, 14.6, 0.14, 10.4, 2),
        box(0, 9.82, 5.20, 15.0, 0.80, 0.36, 0),
        box(0, 9.82, -5.20, 15.0, 0.80, 0.36, 0),
        box(7.32, 9.82, 0, 0.36, 0.80, 10.1, 0),
        box(-7.32, 9.82, 0, 0.36, 0.80, 10.1, 0),
    ]
    add_kangura(parts, -6.8, 6.8, 10.32, 5.20, 1.35, 5, "x")
    add_kangura(parts, -6.8, 6.8, 10.32, -5.20, 1.35, 5, "x")
    # Twin octagonal domed corner chhatris!
    add_chhatri(parts, -5.4, 9.48, 3.2, 1.25, 1.20, 1, 5, 6)
    add_chhatri(parts, 5.4, 9.48, 3.2, 1.25, 1.20, 1, 5, 6)

    lod1 = [
        box(0, 1.3, 0, 15.6, 2.6, 11.6, 2),
        box(0, 5.9, 0, 14.8, 6.6, 10.6, 0),
        box(0, 9.8, 0, 15.2, 0.9, 10.8, 0),
        sphere(-5.4, 11.2, 3.2, 1.1, 8, 5),
        sphere(5.4, 11.2, 3.2, 1.1, 8, 5),
    ]
    lod2 = [box(0, 5.0, 0, 15.2, 10.0, 11.0, 0)]
    variants = [
        {"name": "madhavendra_ochre", "partColors": ["#d6a45c", "#b47c44", "#8e7d68", "#261d17", "#ffc870", "#f0e6d6", "#c99a3c"]},
        {"name": "fort_sandstone", "partColors": ["#c79b65", "#a47644", "#857664", "#261d17", "#ffc468", "#eee4d4", "#c99a3c"]},
        {"name": "royal_cream", "partColors": ["#e2d0ad", "#bfa47a", "#8d7e6b", "#261d17", "#ffca75", "#f5efe4", "#c99a3c"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.fort_palace.a",
        "label": "Monumental Nahargarh Fort Madhavendra Rajput Palace Wing with Twin Chhatris",
        "category": "handmade_p5w10",
        "tags": ["building", "fort", "palace", "heritage", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_mohalla_compact():
    # 6.2 x 7.6 x 6.2 m — Narrow Jaipur Gali 2-Story Townhouse with Balcony, Awning & Water Tank
    W, H, D = 6.2, 7.6, 6.2
    mats = [
        {"color": "#d49a84", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},
        {"color": "#dfd0b8", "roughness": 0.85, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#27221e", "roughness": 0.90, "metalness": 0.04},
        {"color": "#ffca78", "roughness": 0.32, "metalness": 0.0, "emissive": "#ffa340", "emissiveIntensity": 1.7},
        {"color": "#7b756d", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},
        {"color": "#345d75", "roughness": 0.65, "metalness": 0.35},
        {"color": "#1f2328", "roughness": 0.55, "metalness": 0.20},
    ]
    parts = [
        box(0, 0.24, 0, 6.0, 0.48, 6.0, 4),
        box(0, 3.24, 0, 5.6, 5.52, 5.6, 0),
        # Ground shuttered shop + awning
        box(-0.9, 1.55, 2.84, 2.0, 2.15, 0.16, 2),
        box(-0.9, 1.50, 2.90, 1.5, 1.65, 0.06, 3),
        box(1.5, 1.55, 2.84, 1.3, 2.15, 0.16, 5),
        box(0, 2.75, 3.25, 4.8, 0.09, 0.95, 5, [0.32, 0, 0]),
        # Upper balcony + railing + windows
        box(0, 3.15, 3.12, 5.9, 0.18, 0.82, 1),
        box(0, 3.62, 3.48, 5.8, 0.76, 0.10, 5),
        box(-1.3, 4.45, 2.84, 1.3, 1.4, 0.14, 2),
        box(1.3, 4.45, 2.84, 1.3, 1.4, 0.14, 2),
        box(1.3, 4.45, 2.90, 0.95, 1.05, 0.05, 3),
        # Side & rear windows
        box(2.84, 4.45, 0, 0.14, 1.3, 1.3, 2),
        box(-2.84, 4.45, 0, 0.14, 1.3, 1.3, 2),
        box(0, 4.45, -2.84, 1.4, 1.3, 0.14, 2),
        # Parapet + rooftop water tank
        box(0, 6.04, 0, 5.95, 0.18, 5.95, 1),
        box(0, 6.42, 2.74, 5.7, 0.62, 0.22, 0),
        box(0, 6.42, -2.74, 5.7, 0.62, 0.22, 0),
        box(2.74, 6.42, 0, 0.22, 0.62, 5.3, 0),
        box(-2.74, 6.42, 0, 0.22, 0.62, 5.3, 0),
        cyl(1.4, 6.72, -1.2, 0.52, 0.54, 1.0, 8, 6),
    ]
    lod1 = [box(0, 3.2, 0, 5.8, 6.4, 5.8, 0)]
    lod2 = [box(0, 3.2, 0, 5.8, 6.4, 5.8, 0)]
    variants = [
        {"name": "rose_plaster", "partColors": ["#d49a84", "#dfd0b8", "#27221e", "#ffca78", "#7b756d", "#345d75", "#1f2328"]},
        {"name": "ochre_gali", "partColors": ["#d2a86c", "#e0d2ba", "#27221e", "#ffca78", "#7b756d", "#8c382b", "#1f2328"]},
        {"name": "mint_gali", "partColors": ["#bfd0c3", "#d4ddd5", "#27221e", "#ffd28a", "#7b756d", "#2d594b", "#1f2328"]},
        {"name": "cream_gali", "partColors": ["#e0d5c3", "#c8bca8", "#27221e", "#ffca78", "#7b756d", "#3c546b", "#1f2328"]},
        {"name": "powder_blue", "partColors": ["#bccbd9", "#d2dbe3", "#27221e", "#ffd28a", "#7b756d", "#344e66", "#1f2328"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.mohalla_compact.a",
        "label": "Compact 2-Story Jaipur Gali Townhouse with Balcony & Water Tank",
        "category": "handmade_p5w10",
        "tags": ["building", "residential", "mohalla", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_bazaar_kiosk():
    # 4.5 x 4.2 x 4.2 m — Jaipur Corner Paan / Kirana / Chai Kiosk with Awning & Signboard
    W, H, D = 4.5, 4.2, 4.2
    mats = [
        {"color": "#c8775f", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},
        {"color": "#e8dfd2", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},
        {"color": "#261f1a", "roughness": 0.90, "metalness": 0.04},
        {"color": "#ffc670", "roughness": 0.30, "metalness": 0.0, "emissive": "#ff9e38", "emissiveIntensity": 2.0},
        {"color": "#7b756d", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},
        {"color": "#28617a", "roughness": 0.65, "metalness": 0.30},
        {"color": "#c9462c", "roughness": 0.82, "metalness": 0.02},
    ]
    parts = [
        box(0, 0.20, 0, 4.3, 0.40, 4.0, 4),
        box(0, 1.85, 0, 3.9, 2.9, 3.6, 0),
        box(0, 1.72, 1.84, 2.7, 1.85, 0.14, 2),
        box(0, 1.72, 1.90, 2.2, 1.40, 0.06, 3),
        box(0, 1.02, 2.08, 2.9, 0.14, 0.45, 1),  # shop counter ledge
        box(0, 3.02, 1.95, 3.8, 0.62, 0.16, 5),  # signboard
        box(0, 3.02, 2.04, 3.3, 0.38, 0.05, 1),
        box(0, 2.55, 2.38, 4.1, 0.08, 1.0, 6, [0.35, 0, 0]),  # cloth awning
        box(0, 3.42, 0, 4.3, 0.18, 4.0, 1),
        box(0, 3.74, 1.78, 4.0, 0.46, 0.20, 0),
        box(0, 3.74, -1.78, 4.0, 0.46, 0.20, 0),
        box(1.92, 3.74, 0, 0.20, 0.46, 3.4, 0),
        box(-1.92, 3.74, 0, 0.20, 0.46, 3.4, 0),
    ]
    lod1 = [box(0, 1.95, 0, 4.1, 3.9, 3.8, 0)]
    lod2 = [box(0, 1.95, 0, 4.1, 3.9, 3.8, 0)]
    variants = [
        {"name": "pink_kirana", "partColors": ["#c8775f", "#e8dfd2", "#261f1a", "#ffc670", "#7b756d", "#28617a", "#c9462c"]},
        {"name": "ochre_chai", "partColors": ["#d1a266", "#efe5d5", "#261f1a", "#ffc670", "#7b756d", "#2b6948", "#c9462c"]},
        {"name": "blue_paan", "partColors": ["#b8cad8", "#edf1f5", "#261f1a", "#ffd085", "#7b756d", "#7d2c2c", "#28617a"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.bldg.bazaar_kiosk.a",
        "label": "Jaipur Corner Bazaar Shop Kiosk with Awning & Signboard",
        "category": "handmade_p5w10",
        "tags": ["building", "kiosk", "bazaar", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_rampart_wall():
    W, H, D = 16.0, 6.8, 3.4
    mats = [
        {"color": "#b49770", "roughness": 0.90, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
        {"color": "#c9a878", "roughness": 0.88, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#7c6e5c", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
        {"color": "#261f1a", "roughness": 0.92, "metalness": 0.04},
    ]
    parts = [
        box(0, 1.4, 0, 15.9, 2.8, 3.3, 2),   # battered stone lower base
        box(0, 4.1, 0, 15.8, 2.8, 2.7, 0),   # upper wall
        box(0, 5.58, 0, 16.0, 0.24, 3.0, 1), # parapet cornice
        # Arrow slit embrasures
        box(-4.8, 4.4, 1.38, 0.24, 0.85, 0.14, 3),
        box(0.0, 4.4, 1.38, 0.24, 0.85, 0.14, 3),
        box(4.8, 4.4, 1.38, 0.24, 0.85, 0.14, 3),
        # Buttress piers
        box(-7.5, 2.8, 1.55, 0.95, 5.5, 0.55, 2),
        box(0.0, 2.8, 1.55, 0.85, 5.5, 0.50, 2),
        box(7.5, 2.8, 1.55, 0.95, 5.5, 0.55, 2),
    ]
    # Crenellated kangura merlons along top
    for mx in (-7.0, -5.25, -3.5, -1.75, 0.0, 1.75, 3.5, 5.25, 7.0):
        parts.append(box(mx, 6.22, 1.25, 1.12, 1.05, 0.46, 1))
        parts.append(box(mx, 6.72, 1.25, 0.72, 0.18, 0.36, 1))
    lod1 = [box(0, 3.0, 0, 15.9, 6.0, 3.1, 0), box(0, 6.3, 1.2, 15.6, 0.9, 0.5, 1)]
    lod2 = [box(0, 3.2, 0, 15.9, 6.4, 3.1, 0)]
    variants = [
        {"name": "fort_sandstone", "partColors": ["#b49770", "#c9a878", "#7c6e5c", "#261f1a"]},
        {"name": "aravalli_rubble", "partColors": ["#9c8a72", "#b79e7c", "#736757", "#261f1a"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.fort.rampart_wall.a",
        "label": "Nahargarh Fort Crenellated Stone Rampart Wall with Buttresses",
        "category": "handmade_p5w10",
        "tags": ["fort", "wall", "heritage", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_fort_bastion_tower():
    W, H, D = 10.0, 12.0, 10.0
    mats = [
        {"color": "#b49770", "roughness": 0.90, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
        {"color": "#cfa974", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#7e705d", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
        {"color": "#f0e6d6", "roughness": 0.82, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},
        {"color": "#c99a3c", "roughness": 0.35, "metalness": 0.72},
    ]
    parts = [
        cyl(0, 2.0, 0, 4.6, 4.95, 4.0, 14, 2),  # massive battered stone base
        cyl(0, 6.0, 0, 4.35, 4.6, 4.0, 14, 0),  # upper drum
        cyl(0, 8.2, 0, 4.65, 4.45, 0.42, 14, 1), # cornice ring
        cyl(0, 8.85, 0, 4.45, 4.55, 0.95, 14, 1), # parapet ring
    ]
    for i in range(12):
        a = math.radians(i * 30.0)
        mx, mz = math.cos(a) * 4.35, math.sin(a) * 4.35
        parts.append(box(mx, 9.52, mz, 0.82, 0.68, 0.42, 1, rot=[0, -a + math.pi * 0.5, 0]))
    add_chhatri(parts, 0, 9.05, 0, 1.65, 1.35, 1, 3, 4)
    lod1 = [cyl(0, 4.4, 0, 4.5, 4.9, 8.8, 10, 0), sphere(0, 10.9, 0, 1.45, 8, 3)]
    lod2 = [cyl(0, 4.8, 0, 4.5, 4.9, 9.6, 8, 0)]
    variants = [
        {"name": "fort_sandstone", "partColors": ["#b49770", "#cfa974", "#7e705d", "#f0e6d6", "#c99a3c"]},
        {"name": "aravalli_rubble", "partColors": ["#9c8971", "#ba9e78", "#746858", "#ece2d2", "#c99a3c"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.fort.bastion_tower.a",
        "label": "Nahargarh Fort Circular Watch Bastion with Crowned Chhatri",
        "category": "handmade_p5w10",
        "tags": ["fort", "bastion", "heritage", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_retaining_wall():
    W, H, D = 10.0, 3.6, 2.0
    mats = [
        {"color": "#8f7f6b", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
        {"color": "#b79b76", "roughness": 0.88, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
    ]
    parts = [
        box(0, 1.6, 0, 9.9, 3.2, 1.9, 0),
        box(0, 3.38, 0, 10.0, 0.36, 2.0, 1),
        box(-3.6, 1.6, 0.95, 0.72, 3.2, 0.32, 0),
        box(0.0, 1.6, 0.95, 0.72, 3.2, 0.32, 0),
        box(3.6, 1.6, 0.95, 0.72, 3.2, 0.32, 0),
    ]
    lod1 = [box(0, 1.75, 0, 9.9, 3.5, 1.95, 0)]
    lod2 = [box(0, 1.75, 0, 9.9, 3.5, 1.95, 0)]
    variants = [
        {"name": "aravalli_rubble", "partColors": ["#8f7f6b", "#b79b76"]},
        {"name": "dressed_sandstone", "partColors": ["#a98e6b", "#c5a77d"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.ground.retaining_wall.a",
        "label": "Aravalli Hillside Stone Retaining Wall with Buttresses",
        "category": "handmade_p5w10",
        "tags": ["ground", "wall", "retaining", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_plaza_kota():
    W, H, D = 12.0, 0.33, 12.0
    mats = [
        {"color": "#d8d4ca", "roughness": 0.88, "metalness": 0.02, "tex": "handmade_p5w10/kota_checker_plaza"},
        {"color": "#cfa978", "roughness": 0.88, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#8e8577", "roughness": 0.92, "metalness": 0.02, "tex": "handmade_p5w10/fort_rubble_battered"},
    ]
    parts = [
        box(0, 0.11, 0, 11.9, 0.22, 11.9, 2),
        box(0, 0.25, 0, 11.1, 0.06, 11.1, 0),
        box(0, 0.28, 5.76, 11.9, 0.10, 0.38, 1),
        box(0, 0.28, -5.76, 11.9, 0.10, 0.38, 1),
        box(5.76, 0.28, 0, 0.38, 0.10, 11.14, 1),
        box(-5.76, 0.28, 0, 0.38, 0.10, 11.14, 1),
        # Central carved sandstone medallion inlay (flush-stepped at y_top=0.33m)
        box(0, 0.30, 0, 2.8, 0.04, 2.8, 1),
        box(0, 0.315, 0, 2.2, 0.03, 2.2, 0),
    ]
    lod1 = [box(0, 0.18, 0, 11.9, 0.36, 11.9, 0)]
    lod2 = [box(0, 0.18, 0, 11.9, 0.36, 11.9, 0)]
    variants = [
        {"name": "kota_green", "partColors": ["#a8afa4", "#c9b392", "#8e887b"]},
        {"name": "sandstone_buff", "partColors": ["#c8b393", "#b89c74", "#8e8474"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.ground.plaza_kota.a",
        "label": "Matte Kota Stone & Sandstone Dressed Courtyard Plaza",
        "category": "handmade_p5w10",
        "tags": ["ground", "plaza", "kota", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_compound_pink():
    W, H, D = 8.0, 2.35, 0.55
    mats = [
        {"color": "#c97b64", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},
        {"color": "#e8dfd2", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/chuna_plaster_warm"},
        {"color": "#877f75", "roughness": 0.92, "metalness": 0.02, "tex": "theme/concrete_raw_weathered"},
    ]
    parts = [
        box(0, 0.16, 0, 7.9, 0.32, 0.48, 2),
        box(0, 1.18, 0, 7.7, 1.72, 0.34, 0),
        box(0, 2.10, 0, 7.95, 0.14, 0.44, 1),
        box(-3.82, 1.15, 0, 0.46, 2.24, 0.52, 0),
        box(-3.82, 2.30, 0, 0.54, 0.10, 0.56, 1),
        box(0.0, 1.15, 0, 0.40, 2.20, 0.46, 0),
        box(3.82, 1.15, 0, 0.46, 2.24, 0.52, 0),
        box(3.82, 2.30, 0, 0.54, 0.10, 0.56, 1),
    ]
    lod1 = [box(0, 1.15, 0, 7.9, 2.2, 0.44, 0)]
    lod2 = [box(0, 1.15, 0, 7.9, 2.2, 0.44, 0)]
    variants = [
        {"name": "jaipur_pink", "partColors": ["#c97b64", "#e8dfd2", "#877f75"]},
        {"name": "chuna_cream", "partColors": ["#ded3c2", "#f2ece2", "#877f75"]},
        {"name": "sandstone_ochre", "partColors": ["#cba16a", "#e8dcc8", "#877f75"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.wall.compound_pink.a",
        "label": "Jaipur Pink Compound Boundary Wall with Sandstone Piers",
        "category": "handmade_p5w10",
        "tags": ["wall", "compound", "jaipur", "p5w10", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_mosque_hall():
    # 18.0 x 12.6 x 13.0 m — Monumental Unified Jaipur Masjid (Cusped Pishtaq, Carved Jali Bays, 3 Onion Domes, Kangura)
    W, H, D = 18.0, 12.6, 13.0
    mats = [
        {"color": "#f4eee4", "roughness": 0.78, "metalness": 0.02, "tex": "handmade_p5w10/makrana_marble_veined"},  # 0 Makrana veined marble
        {"color": "#b8493c", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},      # 1 red/pink sandstone pishtaq & trim
        {"color": "#201c1a", "roughness": 0.90, "metalness": 0.04},                                           # 2 dark arched sanctuary recess
        {"color": "#ffcf7d", "roughness": 0.30, "metalness": 0.0, "emissive": "#ffa33d", "emissiveIntensity": 2.0},  # 3 warm brass chandelier glow
        {"color": "#d4c8b4", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},      # 4 carved jali lattice & marble plinth
        {"color": "#c99a3c", "roughness": 0.32, "metalness": 0.78},                                           # 5 gilded kalash spires
    ]
    parts = [
        # Stepped marble podium
        box(0, 0.30, 0, 17.6, 0.60, 12.6, 4),
        box(0, 0.15, 6.55, 7.6, 0.30, 0.85, 0),
        # Main prayer hall
        box(0, 3.65, 0, 16.6, 6.1, 11.4, 0),
        # Red sandstone dado & frieze bands
        box(0, 0.98, 0, 16.85, 0.75, 11.65, 1),
        box(0, 6.45, 0, 16.95, 0.42, 11.75, 1),
        # Towering central Mughal Pishtaq archway (+Z front, clean >=0.06m depth stepping)
        box(0, 4.45, 5.90, 6.2, 7.7, 0.56, 1),
        box(0, 4.45, 6.26, 5.4, 6.9, 0.14, 0),
        box(0, 3.35, 6.40, 3.8, 4.9, 0.14, 2),
        # Stepped cusped Mughal arch spandrels
        box(-1.55, 5.45, 6.44, 0.72, 0.72, 0.10, 1),
        box(1.55, 5.45, 6.44, 0.72, 0.72, 0.10, 1),
        # Warm chandelier sanctuary glow + arch mullions (cleanly proud, zero z-fighting)
        box(0, 3.05, 6.53, 2.8, 3.6, 0.06, 3),
        box(-0.7, 3.05, 6.62, 0.14, 3.8, 0.08, 4),
        box(0.7, 3.05, 6.62, 0.14, 3.8, 0.08, 4),
        box(0.0, 3.85, 6.62, 3.0, 0.14, 0.08, 4),
        # Flanking carved sandstone arched jali bays (NO flat plain yellow stickers!)
        box(-5.5, 3.4, 5.78, 3.2, 4.2, 0.24, 1),
        box(5.5, 3.4, 5.78, 3.2, 4.2, 0.24, 1),
        box(-5.5, 3.3, 5.92, 2.5, 3.4, 0.12, 2),
        box(5.5, 3.3, 5.92, 2.5, 3.4, 0.12, 2),
        box(-5.5, 3.2, 5.97, 2.1, 2.9, 0.05, 3),
        box(5.5, 3.2, 5.97, 2.1, 2.9, 0.05, 3),
        # Carved jali stone lattice mullions across flanking bays
        box(-5.5, 3.2, 6.02, 0.14, 3.1, 0.08, 4),
        box(-6.15, 3.2, 6.02, 0.12, 3.1, 0.08, 4),
        box(-4.85, 3.2, 6.02, 0.12, 3.1, 0.08, 4),
        box(-5.5, 2.6, 6.02, 2.3, 0.12, 0.08, 4),
        box(-5.5, 3.8, 6.02, 2.3, 0.12, 0.08, 4),
        box(5.5, 3.2, 6.02, 0.14, 3.1, 0.08, 4),
        box(4.85, 3.2, 6.02, 0.12, 3.1, 0.08, 4),
        box(6.15, 3.2, 6.02, 0.12, 3.1, 0.08, 4),
        box(5.5, 2.6, 6.02, 2.3, 0.12, 0.08, 4),
        box(5.5, 3.8, 6.02, 2.3, 0.12, 0.08, 4),
        # 4 corner guldasta pinnacles on parapet
        cyl(-8.1, 7.65, 5.55, 0.30, 0.36, 2.2, 8, 0),
        sphere(-8.1, 8.95, 5.55, 0.34, 8, 5),
        cyl(8.1, 7.65, 5.55, 0.30, 0.36, 2.2, 8, 0),
        sphere(8.1, 8.95, 5.55, 0.34, 8, 5),
        cyl(-8.1, 7.65, -5.55, 0.30, 0.36, 2.2, 8, 0),
        sphere(-8.1, 8.95, -5.55, 0.34, 8, 5),
        cyl(8.1, 7.65, -5.55, 0.30, 0.36, 2.2, 8, 0),
        sphere(8.1, 8.95, -5.55, 0.34, 8, 5),
        # Central grand onion dome on octagonal drum + lotus cap + kalash spire
        cyl(0, 7.25, 0, 3.35, 3.50, 1.15, 12, 1),
        sphere(0, 9.25, 0, 3.25, 12, 0),
        cyl(0, 12.15, 0, 0.05, 0.24, 0.95, 8, 5),
        # Twin flanking domes + drums + kalash spires
        cyl(-5.4, 7.05, 0, 1.85, 1.95, 0.80, 10, 1),
        sphere(-5.4, 8.35, 0, 1.80, 12, 0),
        cyl(-5.4, 10.25, 0, 0.04, 0.16, 0.65, 8, 5),
        cyl(5.4, 7.05, 0, 1.85, 1.95, 0.80, 10, 1),
        sphere(5.4, 8.35, 0, 1.80, 12, 0),
        cyl(5.4, 10.25, 0, 0.04, 0.16, 0.65, 8, 5),
    ]
    add_kangura(parts, -7.4, -3.4, 6.95, 5.65, 0.95, 0, "x")
    add_kangura(parts, 3.4, 7.4, 6.95, 5.65, 0.95, 0, "x")
    add_kangura(parts, -2.5, 2.5, 8.48, 5.95, 0.95, 0, "x")
    # 360-degree carved sandstone arched jali bays on side (-X, +X) and rear (-Z) walls
    for sx in (-8.38, 8.38):
        sgn = -1.0 if sx < 0 else 1.0
        for sz in (-3.2, 0.0, 3.2):
            parts.append(box(sx, 3.55, sz, 0.22, 3.8, 2.4, 1))
            parts.append(box(sx + sgn * 0.08, 3.45, sz, 0.12, 3.1, 1.8, 2))
            parts.append(box(sx + sgn * 0.12, 3.40, sz, 0.05, 2.6, 1.4, 3))
            parts.append(box(sx + sgn * 0.15, 3.40, sz, 0.06, 2.7, 0.12, 4))
    for rx in (-5.2, 0.0, 5.2):
        parts.append(box(rx, 3.55, -5.78, 3.0, 3.9, 0.22, 1))
        parts.append(box(rx, 3.45, -5.86, 2.3, 3.2, 0.12, 2))
        parts.append(box(rx, 3.40, -5.90, 1.9, 2.7, 0.05, 3))
        parts.append(box(rx, 3.40, -5.93, 0.12, 2.8, 0.06, 4))

    lod1 = [
        box(0, 3.6, 0, 16.8, 6.8, 11.6, 0),
        box(0, 4.4, 5.9, 6.2, 7.6, 0.6, 1),
        sphere(0, 9.25, 0, 3.2, 12, 0),
        sphere(-5.4, 8.35, 0, 1.8, 10, 0),
        sphere(5.4, 8.35, 0, 1.8, 10, 0),
    ]
    lod2 = [box(0, 3.6, 0, 16.8, 6.8, 11.6, 0), sphere(0, 9.2, 0, 3.2, 8, 0)]
    variants = [
        {"name": "makrana_ivory", "partColors": ["#f2ece2", "#b8493c", "#201c1a", "#ffcf7d", "#d4c8b4", "#c99a3c"]},
        {"name": "chuna_cream", "partColors": ["#ebe2d1", "#2c6b4f", "#201c1a", "#ffd282", "#d4c8b4", "#c99a3c"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.landmark.mosque_hall.a",
        "label": "Monumental Jaipur Masjid with Cusped Pishtaq, Carved Jali Bays & 3 Onion Domes",
        "category": "handmade_p5w10",
        "tags": ["landmark", "mosque", "heritage", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def make_temple_shikhara():
    W, H, D = 10.5, 11.8, 10.5
    mats = [
        {"color": "#d59e67", "roughness": 0.84, "metalness": 0.02, "tex": "handmade_p5w10/sandstone_carved_ashlar"},
        {"color": "#bf6c54", "roughness": 0.86, "metalness": 0.02, "tex": "handmade_p5w10/jaipur_pink_trim"},
        {"color": "#261d17", "roughness": 0.90, "metalness": 0.04},
        {"color": "#ffbc58", "roughness": 0.28, "metalness": 0.0, "emissive": "#ff8c24", "emissiveIntensity": 2.2},
        {"color": "#d4a63e", "roughness": 0.30, "metalness": 0.78},
        {"color": "#e66424", "roughness": 0.75, "metalness": 0.02},  # saffron temple flag
    ]
    parts = [
        # Stepped jagati plinth + entry stairs
        box(0, 0.35, 0, 10.2, 0.70, 10.2, 1),
        box(0, 0.85, 0, 9.2, 0.34, 9.2, 0),
        box(0, 0.45, 5.15, 3.2, 0.90, 0.85, 0),
        # Garbhagriha sanctum + pillared mandapa porch
        box(0, 2.8, -0.8, 6.2, 3.6, 6.2, 0),
        box(0, 2.4, 2.38, 2.3, 2.7, 0.20, 2),
        box(0, 2.35, 2.55, 1.55, 2.05, 0.08, 3),  # warm diya sanctum glow (+0.07m proud, zero z-fighting)
        # Carved sandstone torana lintel & lotus pillar capitals
        box(0, 3.85, 2.58, 2.8, 0.32, 0.34, 1),
        box(-2.4, 4.18, 3.8, 0.68, 0.22, 0.68, 0),
        box(2.4, 4.18, 3.8, 0.68, 0.22, 0.68, 0),
        # 4 corner urushringa mini-spires on Nagara shikhara
        box(-2.4, 5.85, -3.2, 0.95, 1.8, 0.95, 0),
        box(2.4, 5.85, -3.2, 0.95, 1.8, 0.95, 0),
        box(-2.4, 5.85, 1.6, 0.95, 1.8, 0.95, 0),
        box(2.4, 5.85, 1.6, 0.95, 1.8, 0.95, 0),
        # Mandapa pillars + roof
        cyl(-2.4, 2.6, 3.8, 0.24, 0.28, 3.2, 8, 1),
        cyl(2.4, 2.6, 3.8, 0.24, 0.28, 3.2, 8, 1),
        cyl(-2.4, 2.6, 2.2, 0.24, 0.28, 3.2, 8, 1),
        cyl(2.4, 2.6, 2.2, 0.24, 0.28, 3.2, 8, 1),
        box(0, 4.35, 3.0, 5.8, 0.36, 2.8, 1),
        box(0, 4.82, 3.0, 4.6, 0.58, 2.2, 0),
        # Stepped Nagara Shikhara tower
        box(0, 5.15, -0.8, 5.4, 1.15, 5.4, 1),
        box(0, 6.25, -0.8, 4.5, 1.10, 4.5, 0),
        box(0, 7.30, -0.8, 3.6, 1.05, 3.6, 1),
        box(0, 8.28, -0.8, 2.7, 0.95, 2.7, 0),
        box(0, 9.15, -0.8, 1.85, 0.82, 1.85, 1),
        # Amalaka + gilded Kalash + saffron Dhwaja flag
        cyl(0, 9.78, -0.8, 1.05, 1.15, 0.45, 12, 0),
        cyl(0, 10.55, -0.8, 0.05, 0.36, 1.15, 10, 4),
        cyl(0.55, 10.85, -0.8, 0.03, 0.03, 1.6, 6, 4),
        box(1.15, 11.28, -0.8, 1.15, 0.58, 0.06, 5),
    ]
    lod1 = [box(0, 2.6, 0, 6.6, 4.6, 7.6, 0), box(0, 7.2, -0.8, 3.8, 4.8, 3.8, 1)]
    lod2 = [box(0, 4.8, 0, 6.6, 9.6, 6.6, 0)]
    variants = [
        {"name": "jaipur_sandstone", "partColors": ["#d59e67", "#bf6c54", "#261d17", "#ffbc58", "#d4a63e", "#e66424"]},
        {"name": "marble_shrine", "partColors": ["#efe8dc", "#c9765f", "#261d17", "#ffc266", "#d4a63e", "#e66424"]},
    ]
    write_recipe({
        "id": "handmade_p5w10.landmark.temple_shikhara.a",
        "label": "Carved Jaipur Nagara Shikhara Temple with Pillared Mandapa & Saffron Flag",
        "category": "handmade_p5w10",
        "tags": ["landmark", "temple", "heritage", "p5w10", "emissive", "class:hero"],
        "bbox": [W, H, D],
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
    })


def main():
    make_pink_bazaar()
    make_bazaar_arcade_wide()
    make_ochre_haveli()
    make_chuna_mohalla()
    make_jhotwara_flat_4f()
    make_foothill_house()
    make_fort_palace()
    make_mohalla_compact()
    make_bazaar_kiosk()
    make_fort_rampart_wall()
    make_fort_bastion_tower()
    make_retaining_wall()
    make_plaza_kota()
    make_compound_pink()
    make_mosque_hall()
    make_temple_shikhara()
    print("Built all 16 GTA-6-grade handmade_p5w10 recipes.")


if __name__ == "__main__":
    main()
