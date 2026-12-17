#!/usr/bin/env python3
"""Author 14 architecturally rich, textured Jaipur Old City recipes in
public/assets/objects/catalog/handmade_p5w15/ for Part 5 Work Order 15.

Uses custom 512x512 procedural textures in public/assets/objects/tex/handmade_p5w15/
with authentic Jaipur Pink City details: bazaar veranda arcades, striped canvas awnings,
carved sandstone chhajjas, projecting jharokha balconies, perforated jaali screens,
crenellated kangura parapets, rooftop marble chhatri domes, Jaipur pink-and-white
bazaar fascia signboards, and warm amber night emissive windows/lanterns.
"""
import json
from pathlib import Path

OUT = Path("/tmp/jw15/public/assets/objects/catalog/handmade_p5w15")
OUT.mkdir(parents=True, exist_ok=True)


def box(name, pos, size, mat, rot=None):
    p = {"op": "box", "name": name, "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": mat}
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(name, pos, r_top, r_bot, h, segs, mat, rot=None):
    p = {
        "op": "cyl", "name": name, "pos": [round(v, 3) for v in pos],
        "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)],
        "seg": int(segs), "mat": mat,
    }
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cone(name, pos, r, h, segs, mat):
    return {"op": "cone", "name": name, "pos": [round(v, 3) for v in pos], "size": [round(r, 3), round(h, 3)], "seg": int(segs), "mat": mat}


def sphere(name, pos, r, mat, segs=6):
    return {"op": "sphere", "name": name, "pos": [round(v, 3) for v in pos], "size": [round(r, 3)], "seg": int(segs), "mat": mat}


def compute_bbox(parts):
    xs, ys, zs = [], [], []
    for p in parts:
        cx, cy, cz = p["pos"]
        op = p["op"]
        sz = p["size"]
        if op == "box":
            w, h, d = sz
            xs += [cx - w / 2, cx + w / 2]
            ys += [cy - h / 2, cy + h / 2]
            zs += [cz - d / 2, cz + d / 2]
        elif op == "cyl":
            r = max(sz[0], sz[1])
            h = sz[2]
            xs += [cx - r, cx + r]
            ys += [cy - h / 2, cy + h / 2]
            zs += [cz - r, cz + r]
        elif op == "cone":
            r, h = sz[0], sz[1]
            xs += [cx - r, cx + r]
            ys += [cy - h / 2, cy + h / 2]
            zs += [cz - r, cz + r]
        elif op == "sphere":
            r = sz[0]
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
            zs += [cz - r, cz + r]
    w = round(2.0 * max(abs(x) for x in xs), 3)
    h = round(max(ys) - min(0.0, min(ys)), 3)
    d = round(2.0 * max(abs(z) for z in zs), 3)
    return [w, h, d]


def add_kangura_parapet(parts, w, d, y_base, n_front, mat_wall, mat_trim):
    """Add Jaipur crenellated parapet wall + rhythmic kangura merlons + corner finials."""
    # Solid parapet perimeter
    parts.append(box("para_f", [0, y_base + 0.32, d / 2 - 0.14], [w, 0.64, 0.28], mat_wall))
    parts.append(box("para_b", [0, y_base + 0.32, -d / 2 + 0.14], [w, 0.64, 0.28], mat_wall))
    parts.append(box("para_l", [-w / 2 + 0.14, y_base + 0.32, 0], [0.28, 0.64, d - 0.56], mat_wall))
    parts.append(box("para_r", [w / 2 - 0.14, y_base + 0.32, 0], [0.28, 0.64, d - 0.56], mat_wall))
    # Crisp white chuna parapet coping
    parts.append(box("para_cap_f", [0, y_base + 0.67, d / 2 - 0.12], [w + 0.08, 0.08, 0.32], mat_trim))
    parts.append(box("para_cap_b", [0, y_base + 0.67, -d / 2 + 0.12], [w + 0.08, 0.08, 0.32], mat_trim))
    # Rhythmic crenellated kangura merlons along street front
    span = w - 0.9
    for i in range(n_front):
        x = -span / 2 + (span * i / max(1, n_front - 1))
        parts.append(box(f"merlon_{i}", [x, y_base + 0.86, d / 2 - 0.12], [0.42, 0.32, 0.18], mat_wall))
        parts.append(box(f"merlon_tip_{i}", [x, y_base + 1.04, d / 2 - 0.12], [0.24, 0.08, 0.14], mat_trim))
    # Corner sandstone kalash finials
    for si, sx in enumerate((-w / 2 + 0.18, w / 2 - 0.18)):
        parts.append(cone(f"finial_{si}", [sx, y_base + 0.96, d / 2 - 0.16], 0.14, 0.42, 6, mat_trim))


def add_jharokha(parts, name, x, y_base, z_face, mat_wall, mat_trim, mat_jaali, mat_glow):
    """Add a sculpted projecting Rajasthani jharokha balcony with brackets, jaali, pillars & hood."""
    # Carved corbel base slab
    parts.append(box(f"{name}_base", [x, y_base, z_face + 0.24], [1.45, 0.18, 0.52], mat_trim))
    parts.append(box(f"{name}_br1", [x - 0.52, y_base - 0.16, z_face + 0.18], [0.16, 0.22, 0.36], mat_wall))
    parts.append(box(f"{name}_br2", [x + 0.52, y_base - 0.16, z_face + 0.18], [0.16, 0.22, 0.36], mat_wall))
    # Jaali balustrade + recessed warm glowing interior + carved screen
    parts.append(box(f"{name}_rail", [x, y_base + 0.34, z_face + 0.44], [1.38, 0.50, 0.12], mat_jaali))
    parts.append(box(f"{name}_glow", [x, y_base + 0.96, z_face + 0.14], [1.14, 0.92, 0.14], mat_glow))
    parts.append(box(f"{name}_jaali", [x, y_base + 0.96, z_face + 0.42], [1.18, 0.88, 0.08], mat_jaali))
    # Twin slender jharokha pillars
    parts.append(box(f"{name}_p1", [x - 0.62, y_base + 0.92, z_face + 0.42], [0.12, 1.32, 0.14], mat_trim))
    parts.append(box(f"{name}_p2", [x + 0.62, y_base + 0.92, z_face + 0.42], [0.12, 1.32, 0.14], mat_trim))
    # Curved bangaldar overhanging roof hood
    parts.append(box(f"{name}_hood", [x, y_base + 1.62, z_face + 0.28], [1.62, 0.14, 0.68], mat_wall, rot=[0.18, 0, 0]))
    parts.append(box(f"{name}_crest", [x, y_base + 1.76, z_face + 0.22], [1.22, 0.16, 0.40], mat_trim))


def add_chhatri_cupola(parts, name, x, y_base, z, r, mat_stone, mat_dome, mat_gold):
    """Add a 4-pillar Rajasthani domed chhatri pavilion."""
    parts.append(box(f"{name}_plinth", [x, y_base + 0.14, z], [r * 2.0, 0.28, r * 2.0], mat_stone))
    off = r * 0.72
    for i, (dx, dz) in enumerate([(-off, -off), (off, -off), (-off, off), (off, off)]):
        parts.append(cyl(f"{name}_col_{i}", [x + dx, y_base + 0.96, z + dz], 0.08, 0.10, 1.36, 6, mat_stone))
    parts.append(box(f"{name}_eave", [x, y_base + 1.68, z], [r * 2.35, 0.14, r * 2.35], mat_stone))
    parts.append(cyl(f"{name}_drum", [x, y_base + 1.88, z], r * 0.78, r * 0.84, 0.30, 6, mat_stone))
    parts.append(sphere(f"{name}_dome", [x, y_base + 2.26, z], r * 0.78, mat_dome, segs=6))
    parts.append(cone(f"{name}_kalash", [x, y_base + 2.26 + r * 0.78 + 0.18, z], 0.09, 0.36, 6, mat_gold))



def add_side_back_windows(parts, w, d, y_floors, mat_jaali, mat_trim, mat_glow, mat_wall=0, mat_dark=6, y_roof=None):
    """Ensure NO side or back wall is ever a blank box — ground-floor doors/pilasters + upper jaali windows + rooftop mumty."""
    # Ground-floor side arched doors/windows + projecting sandstone chhajjas (eliminates blank lower side/back walls!)
    for si, sx in enumerate((-w / 2 - 0.04, w / 2 + 0.04)):
        parts.append(box(f"gf_sdoor_{si}", [sx, 1.85, 0.0], [0.10, 2.05, 1.12], mat_dark))
        parts.append(box(f"gf_sframe_{si}", [sx * 0.992, 1.88, 0.0], [0.08, 2.18, 1.28], mat_trim))
        parts.append(box(f"gf_schaj_{si}", [sx * 1.025, 3.04, 0.0], [0.34, 0.10, 1.65], mat_trim))
    # Back wall ground-floor doorway + jaali vent + chhajja
    parts.append(box("gf_bdoor", [0.0, 1.85, -d / 2 - 0.04], [1.22, 2.05, 0.10], mat_dark))
    parts.append(box("gf_bframe", [0.0, 1.88, -d / 2 - 0.02], [1.38, 2.18, 0.08], mat_trim))
    parts.append(box("gf_bchaj", [0.0, 3.04, -d / 2 - 0.14], [1.80, 0.10, 0.34], mat_trim))
    for fi, yf in enumerate(y_floors):
        # Wrap crisp white chuna string course around all 4 sides
        parts.append(box(f"band_f{fi}", [0, yf - 1.18, 0], [w + 0.14, 0.12, d + 0.14], mat_trim))
        # Left & right side arched jaali windows + sandstone sills + warm night glow
        for si, sx in enumerate((-w / 2 - 0.04, w / 2 + 0.04)):
            for zi, sz in enumerate((-d * 0.22, d * 0.22)):
                parts.append(box(f"sw_glow_{fi}_{si}_{zi}", [sx * 0.985, yf, sz], [0.08, 0.96, 0.86], mat_glow))
                parts.append(box(f"sw_jaali_{fi}_{si}_{zi}", [sx, yf, sz], [0.08, 1.04, 0.94], mat_jaali))
                parts.append(box(f"sw_sill_{fi}_{si}_{zi}", [sx * 1.015, yf - 0.56, sz], [0.18, 0.10, 1.10], mat_trim))
        # Back wall jaali windows + sills
        for xi, bx in enumerate((-w * 0.24, w * 0.24)):
            parts.append(box(f"bw_glow_{fi}_{xi}", [bx, yf, -d / 2 - 0.02], [0.86, 0.96, 0.08], mat_glow))
            parts.append(box(f"bw_jaali_{fi}_{xi}", [bx, yf, -d / 2 - 0.04], [0.94, 1.04, 0.08], mat_jaali))
            parts.append(box(f"bw_sill_{fi}_{xi}", [bx, yf - 0.56, -d / 2 - 0.08], [1.10, 0.10, 0.18], mat_trim))
    # Rooftop stairhead mumty cabin for authentic lived-in Jaipur Old City skyline!
    if y_roof is not None:
        mx, mz = -w * 0.24, -d * 0.18
        parts.append(box("mumty_body", [mx, y_roof + 0.92, mz], [1.55, 1.72, 1.45], mat_wall))
        parts.append(box("mumty_cap", [mx, y_roof + 1.84, mz], [1.72, 0.14, 1.62], mat_trim))
        parts.append(box("mumty_door", [mx, y_roof + 0.72, mz + 0.74], [0.68, 1.32, 0.06], mat_dark))

def std_bldg_mats(wall_hex="#e69e8c", wall_tex="handmade_p5w15/jaipur_pink_plaster", trim_hex="#f8f2e8"):
    return [
        {"name": "wall", "color": wall_hex, "tex": wall_tex, "roughness": 0.84, "metalness": 0.0},
        {"name": "plinth", "color": "#b87462", "tex": "handmade_p5w15/jaipur_carved_plinth", "roughness": 0.88, "metalness": 0.0},
        {"name": "trim", "color": trim_hex, "roughness": 0.76, "metalness": 0.0},
        {"name": "jaali", "color": "#f6e6d2", "tex": "handmade_p5w15/jaipur_jaali_screen", "roughness": 0.80, "metalness": 0.0},
        {"name": "awning", "color": "#ffffff", "tex": "handmade_p5w15/jaipur_awning_stripe", "roughness": 0.86, "metalness": 0.0},
        {"name": "fascia", "color": "#ffffff", "tex": "handmade_p5w15/jaipur_sign_fascia", "roughness": 0.58, "metalness": 0.0, "emissive": "#ffc280", "emissiveIntensity": 0.55},
        {"name": "dark_shop", "color": "#2e201b", "roughness": 0.90, "metalness": 0.0},
        {"name": "glow_win", "color": "#ffe2a8", "roughness": 0.32, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 1.45},
        {"name": "marble", "color": "#f8f4ec", "roughness": 0.42, "metalness": 0.0},
        {"name": "brass", "color": "#e2b24a", "roughness": 0.32, "metalness": 0.7},
        {"name": "terrace", "color": "#d8be9e", "tex": "handmade_p5w15/jaipur_kota_paver", "roughness": 0.90, "metalness": 0.0},
    ]


def _part_tris(p):
    op = p["op"]
    if op == "box":
        return 12
    if op == "cyl":
        s = int(p.get("seg", 8))
        return s * 4
    if op == "cone":
        s = int(p.get("seg", 8))
        return s * 2
    if op == "sphere":
        s = int(p.get("seg", 6))
        return 2 * s * s
    return 12


def _part_priority(p):
    """Score parts so LOD1 keeps high-impact Jaipur silhouettes (chhatris, jharokhas, awnings, water, merlons)."""
    n = p.get("name", "")
    op = p["op"]
    sz = p["size"]
    if op == "box":
        vol = sz[0] * sz[1] * sz[2]
    elif op == "cyl":
        vol = 3.14 * max(sz[0], sz[1]) ** 2 * sz[2]
    elif op == "cone":
        vol = 1.05 * (sz[0] ** 2) * sz[1]
    elif op == "sphere":
        vol = 4.18 * (sz[0] ** 3)
    else:
        vol = 0.5
    boost = 1.0
    if any(k in n for k in ("water", "jet", "lotus", "dome", "chhatri", "kund_ch_", "plinth", "body", "awning", "fascia", "jharokha", "jh_", "para_f", "merlon_", "sign", "lantern", "globe", "canopy", "mumty", "gf_sdoor", "gf_bdoor", "sw_jaali", "bw_jaali")):
        boost = 6.0
    if any(k in n for k in ("tip", "br1", "br2", "rail", "uplight", "finial")):
        boost = 0.4
    return vol * boost


def _build_smart_lod(parts, tri_budget):
    # Simplify segs on round primitives for LOD1/LOD2 to pack even more silhouette detail!
    scored = []
    for idx, p in enumerate(parts):
        q = dict(p)
        if q["op"] in ("cyl", "cone") and int(q.get("seg", 8)) > 6:
            q["seg"] = 6
        elif q["op"] == "sphere" and int(q.get("seg", 6)) > 4:
            q["seg"] = 4
        scored.append((_part_priority(q), idx, q, _part_tris(q)))
    scored.sort(key=lambda t: (-t[0], t[1]))
    kept = []
    used = 0
    for prio, idx, q, tr in scored:
        if used + tr <= tri_budget:
            kept.append((idx, q))
            used += tr
    kept.sort(key=lambda t: t[0])
    return [q for _, q in kept]


def write_recipe(rec):
    base_colors = [m["color"] for m in rec["materials"]]
    fixed_vars = []
    for v in rec.get("variants", []):
        pc = list(base_colors)
        for idx, ov in v.get("matOverrides", {}).items():
            if isinstance(ov, dict) and "color" in ov:
                pc[int(idx)] = ov["color"]
        fixed_vars.append({"name": v["name"], "partColors": pc})
    rec["variants"] = fixed_vars
    rec["bbox"] = compute_bbox(rec["parts"])
    tags = set(rec.get("tags", []))
    if "class:hero" in tags:
        b1, b2 = 960, 320
    elif "class:detail" in tags:
        b1, b2 = 430, 165
    else:
        b1, b2 = 130, 56
    rec["lod1"] = _build_smart_lod(rec["parts"], b1)
    rec["lod2"] = _build_smart_lod(rec["parts"], b2)
    out_p = OUT / f"{rec['id']}.json"
    out_p.write_text(json.dumps(rec, separators=(",", ":")))
    t0 = sum(_part_tris(p) for p in rec["parts"])
    t1 = sum(_part_tris(p) for p in rec["lod1"])
    t2 = sum(_part_tris(p) for p in rec["lod2"])
    print(f"  wrote {rec['id']} (tris={t0}/{t1}/{t2}, bbox={rec['bbox']})")


def build_all():
    # =========================================================================
    # 1. bazaar_shop_2f.a — 2-storey Jaipur Bazaar arcade shop with awning, fascia & jharokha
    # =========================================================================
    parts = [
        box("plinth", [0, 0.32, 0], [6.0, 0.64, 5.2], 1),
        box("body_1f", [0, 2.10, -0.25], [5.84, 2.92, 4.50], 0),
        box("body_2f", [0, 5.18, 0], [5.88, 3.24, 5.04], 0),
        box("roof_slab", [0, 6.86, 0], [5.80, 0.16, 4.96], 10),
        # Ground-floor 3-bay bazaar colonnade veranda
        box("veranda_floor", [0, 0.56, 2.18], [5.92, 0.16, 0.84], 1),
        box("shop_recess_l", [-1.65, 1.88, 2.02], [1.45, 2.24, 0.16], 6),
        box("shop_recess_c", [0.0, 1.88, 2.02], [1.55, 2.24, 0.16], 7),  # warm lit open shop bay
        box("shop_recess_r", [1.65, 1.88, 2.02], [1.45, 2.24, 0.16], 6),
        box("pil_1", [-2.72, 1.98, 2.42], [0.34, 2.68, 0.34], 0),
        box("pil_2", [-0.90, 1.98, 2.42], [0.32, 2.68, 0.32], 0),
        box("pil_3", [0.90, 1.98, 2.42], [0.32, 2.68, 0.32], 0),
        box("pil_4", [2.72, 1.98, 2.42], [0.34, 2.68, 0.34], 0),
        box("arcade_beam", [0, 3.44, 2.38], [5.96, 0.36, 0.44], 0),
        box("chuna_band_1", [0, 3.66, 2.54], [6.04, 0.10, 0.14], 2),
        # Sloped striped bazaar canvas awning projecting over street
        box("awning", [0, 3.12, 2.94], [5.30, 0.08, 1.12], 4, rot=[0.32, 0, 0]),
        # Iconic Jaipur pink-and-white bazaar fascia signboard
        box("fascia_sign", [0, 4.02, 2.58], [4.40, 0.72, 0.14], 5),
        # Carved sandstone chhajja eave above 2nd floor
        box("chhajja_top", [0, 6.66, 2.68], [6.08, 0.10, 0.56], 2, rot=[0.22, 0, 0]),
        # 2nd floor side carved jaali windows + warm night glow backing
        box("win_l_glow", [-1.92, 5.42, 2.48], [0.92, 1.18, 0.10], 7),
        box("win_l_jaali", [-1.92, 5.42, 2.55], [0.98, 1.24, 0.06], 3),
        box("win_r_glow", [1.92, 5.42, 2.48], [0.92, 1.18, 0.10], 7),
        box("win_r_jaali", [1.92, 5.42, 2.55], [0.98, 1.24, 0.06], 3),
        # Side & rear windows so all 4 sides look architectural
        box("win_side_l", [-2.96, 5.35, 0.0], [0.08, 1.10, 1.05], 3),
        box("win_side_r", [2.96, 5.35, 0.0], [0.08, 1.10, 1.05], 3),
        box("win_back", [0.0, 5.35, -2.54], [1.15, 1.10, 0.08], 3),
        # Rooftop staircase mumty
        box("mumty", [-1.35, 7.62, -1.10], [1.90, 1.45, 1.70], 0),
        box("mumty_cap", [-1.35, 8.38, -1.10], [2.04, 0.10, 1.84], 2),
    ]
    add_jharokha(parts, "jhar_c", 0.0, 4.72, 2.52, 0, 2, 3, 7)
    add_kangura_parapet(parts, 5.92, 5.08, 6.86, 6, 0, 2)
    write_recipe({
        "id": "handmade_p5w15.bldg.bazaar_shop_2f.a",
        "category": "handmade_p5w15",
        "label": "Chandpole Bazaar 2-Storey Arcade Shop",
        "tags": ["building", "bazaar", "jaipur", "p5w15", "class:detail"],
        "materials": std_bldg_mats("#d27462", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "jaipur_pink_fresh", "matOverrides": {0: {"color": "#e89e8c"}}},
            {"name": "jaipur_pink_aged", "matOverrides": {0: {"color": "#d88a78"}}},
            {"name": "geru_terracotta", "matOverrides": {0: {"color": "#cf7d6a"}}},
            {"name": "ochre_sandstone", "matOverrides": {0: {"color": "#e6c090", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 2. bazaar_haveli_3f.a — Grand 3-storey Jaipur Bazaar Haveli with chhatri cupola
    # =========================================================================
    parts = [
        box("plinth", [0, 0.36, 0], [7.5, 0.72, 5.8], 1),
        box("body_1f", [0, 2.24, -0.28], [7.34, 3.04, 5.04], 0),
        box("body_2f", [0, 5.44, 0], [7.38, 3.36, 5.64], 0),
        box("body_3f", [0, 8.64, 0], [7.30, 3.04, 5.56], 0),
        box("roof_slab", [0, 10.22, 0], [7.24, 0.16, 5.48], 2),
        # Ground-floor 4-pillar bazaar veranda
        box("veranda_floor", [0, 0.62, 2.44], [7.42, 0.18, 0.92], 1),
        box("shop_l", [-2.15, 2.02, 2.26], [1.75, 2.38, 0.16], 7),
        box("shop_c", [0.0, 2.02, 2.26], [1.85, 2.38, 0.16], 6),
        box("shop_r", [2.15, 2.02, 2.26], [1.75, 2.38, 0.16], 7),
        box("pil_1", [-3.38, 2.12, 2.70], [0.38, 2.86, 0.38], 0),
        box("pil_2", [-1.14, 2.12, 2.70], [0.36, 2.86, 0.36], 0),
        box("pil_3", [1.14, 2.12, 2.70], [0.36, 2.86, 0.36], 0),
        box("pil_4", [3.38, 2.12, 2.70], [0.38, 2.86, 0.38], 0),
        box("arcade_beam", [0, 3.68, 2.66], [7.48, 0.38, 0.46], 0),
        box("chuna_1", [0, 3.92, 2.84], [7.56, 0.10, 0.14], 2),
        # Striped canvas awning + Jaipur fascia board
        box("awning", [0, 3.30, 3.24], [6.60, 0.08, 1.18], 4, rot=[0.30, 0, 0]),
        box("fascia", [0, 4.30, 2.86], [5.40, 0.78, 0.14], 5),
        # Floor stringcourses & chhajjas
        box("chuna_2", [0, 7.12, 2.86], [7.54, 0.12, 0.16], 2),
        box("chhajja_3f", [0, 10.02, 2.98], [7.58, 0.12, 0.62], 2, rot=[0.22, 0, 0]),
        # 3rd floor arched jaali windows with warm night glow
        box("w3_l_g", [-2.25, 8.68, 2.74], [1.06, 1.32, 0.10], 7),
        box("w3_l_j", [-2.25, 8.68, 2.81], [1.12, 1.38, 0.06], 3),
        box("w3_c_g", [0.0, 8.68, 2.74], [1.14, 1.32, 0.10], 7),
        box("w3_c_j", [0.0, 8.68, 2.81], [1.20, 1.38, 0.06], 3),
        box("w3_r_g", [2.25, 8.68, 2.74], [1.06, 1.32, 0.10], 7),
        box("w3_r_j", [2.25, 8.68, 2.81], [1.12, 1.38, 0.06], 3),
        # Side & rear windows
        box("ws_l1", [-3.70, 5.55, 0.0], [0.08, 1.20, 1.15], 3),
        box("ws_l2", [-3.70, 8.65, 0.0], [0.08, 1.20, 1.15], 7),
        box("ws_r1", [3.70, 5.55, 0.0], [0.08, 1.20, 1.15], 3),
        box("ws_r2", [3.70, 8.65, 0.0], [0.08, 1.20, 1.15], 7),
        box("wb_1", [0.0, 8.65, -2.80], [1.40, 1.20, 0.08], 3),
    ]
    # Twin 2nd-floor projecting jharokhas!
    add_jharokha(parts, "jhar_l", -1.95, 5.00, 2.82, 0, 2, 3, 7)
    add_jharokha(parts, "jhar_r", 1.95, 5.00, 2.82, 0, 2, 3, 7)
    add_kangura_parapet(parts, 7.36, 5.62, 10.22, 7, 0, 2)
    # Corner rooftop marble-domed chhatri!
    add_side_back_windows(parts, 7.64, 6.24, [5.25, 8.35], 3, 2, 7, y_roof=10.28)
    add_chhatri_cupola(parts, "roof_chhatri", 2.15, 10.28, 1.35, 0.85, 0, 8, 9)
    write_recipe({
        "id": "handmade_p5w15.bldg.bazaar_haveli_3f.a",
        "category": "handmade_p5w15",
        "label": "Chandpole Grand 3-Storey Bazaar Haveli",
        "tags": ["building", "haveli", "bazaar", "jaipur", "p5w15", "class:hero"],
        "materials": std_bldg_mats("#d47462", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "chaupar_pink", "matOverrides": {0: {"color": "#e69c8a"}}},
            {"name": "heritage_terracotta", "matOverrides": {0: {"color": "#d48470"}}},
            {"name": "haveli_buff", "matOverrides": {0: {"color": "#e8c494", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
            {"name": "monsoon_pink", "matOverrides": {0: {"color": "#dc9488"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 3. bazaar_row_wide.a (NEW!) — Continuous 5-bay 10.8m Jaipur Bazaar Colonnade Row
    # =========================================================================
    parts = [
        box("plinth", [0, 0.34, 0], [10.8, 0.68, 5.4], 1),
        box("body_1f", [0, 2.18, -0.26], [10.64, 3.00, 4.68], 0),
        box("body_2f", [0, 5.34, 0], [10.68, 3.32, 5.24], 0),
        box("roof_slab", [0, 7.06, 0], [10.60, 0.16, 5.16], 2),
        box("veranda_floor", [0, 0.58, 2.26], [10.72, 0.18, 0.88], 1),
        # 5 recessed bazaar shop bays (alternating warm lit & shadowed)
        box("bay_1", [-3.85, 1.96, 2.08], [1.65, 2.34, 0.16], 7),
        box("bay_2", [-1.92, 1.96, 2.08], [1.65, 2.34, 0.16], 6),
        box("bay_3", [0.0, 1.96, 2.08], [1.65, 2.34, 0.16], 7),
        box("bay_4", [1.92, 1.96, 2.08], [1.65, 2.34, 0.16], 6),
        box("bay_5", [3.85, 1.96, 2.08], [1.65, 2.34, 0.16], 7),
        # 6 rhythmic arcade pillars
        *[box(f"pil_{i}", [-4.95 + i * 1.98, 2.06, 2.52], [0.34, 2.80, 0.34], 0) for i in range(6)],
        box("arcade_beam", [0, 3.58, 2.48], [10.76, 0.36, 0.46], 0),
        box("chuna_1", [0, 3.82, 2.66], [10.84, 0.10, 0.14], 2),
        # Twin striped awnings + twin Jaipur bazaar fascia boards
        box("awning_l", [-2.65, 3.22, 3.04], [4.75, 0.08, 1.14], 4, rot=[0.30, 0, 0]),
        box("awning_r", [2.65, 3.22, 3.04], [4.75, 0.08, 1.14], 4, rot=[0.30, 0, 0]),
        box("fascia_l", [-2.70, 4.18, 2.68], [4.20, 0.72, 0.14], 5),
        box("fascia_r", [2.70, 4.18, 2.68], [4.20, 0.72, 0.14], 5),
        # Top chhajja eave
        box("chhajja_top", [0, 6.84, 2.80], [10.88, 0.12, 0.60], 2, rot=[0.22, 0, 0]),
        # Upper floor jaali windows flanking central jharokha
        *[box(f"w_g_{i}", [x, 5.56, 2.58], [0.96, 1.24, 0.10], 7) for i, x in enumerate([-4.15, -2.25, 2.25, 4.15])],
        *[box(f"w_j_{i}", [x, 5.56, 2.65], [1.02, 1.30, 0.06], 3) for i, x in enumerate([-4.15, -2.25, 2.25, 4.15])],
        box("ws_l", [-5.36, 5.50, 0.0], [0.08, 1.15, 1.10], 3),
        box("ws_r", [5.36, 5.50, 0.0], [0.08, 1.15, 1.10], 3),
    ]
    add_jharokha(parts, "jhar_c", 0.0, 4.86, 2.62, 0, 2, 3, 7)
    add_kangura_parapet(parts, 10.72, 5.28, 7.06, 9, 0, 2)
    write_recipe({
        "id": "handmade_p5w15.bldg.bazaar_row_wide.a",
        "category": "handmade_p5w15",
        "label": "Chandpole Continuous 5-Bay Bazaar Colonnade",
        "tags": ["building", "bazaar", "jaipur", "p5w15", "class:hero"],
        "materials": std_bldg_mats("#d47462", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "chandpole_pink", "matOverrides": {0: {"color": "#e69c8a"}}},
            {"name": "tripolia_terracotta", "matOverrides": {0: {"color": "#d68672"}}},
            {"name": "gangauri_ochre", "matOverrides": {0: {"color": "#e6be8e", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 4. corner_haveli_3f.a — 3-storey corner haveli with octagonal turret & marble chhatri
    # =========================================================================
    parts = [
        box("plinth", [0, 0.34, 0], [5.8, 0.68, 5.6], 1),
        box("body_1f", [0, 2.14, 0], [5.64, 2.92, 5.44], 0),
        box("body_2f", [0, 5.14, 0], [5.68, 3.08, 5.48], 0),
        box("body_3f", [0, 8.04, 0], [5.60, 2.72, 5.40], 0),
        box("roof_slab", [0, 9.46, 0], [5.52, 0.16, 5.32], 2),
        # Ground-floor arched entry pol + shop window
        box("pol_frame", [0, 1.88, 2.74], [1.96, 2.48, 0.22], 2),
        box("pol_door", [0, 1.78, 2.78], [1.52, 2.24, 0.14], 6),
        box("awning_f", [0, 3.24, 3.12], [4.60, 0.08, 0.96], 4, rot=[0.30, 0, 0]),
        box("chuna_1", [0, 3.64, 0], [5.84, 0.12, 5.64], 2),
        box("chuna_2", [0, 6.72, 0], [5.84, 0.12, 5.64], 2),
        box("chhajja_f", [0, 9.28, 2.92], [5.92, 0.10, 0.54], 2, rot=[0.22, 0, 0]),
        box("chhajja_r", [2.98, 9.28, 0], [0.54, 0.10, 5.72], 2, rot=[0, 0, -0.22]),
        # Dual street-facing carved jaali windows + warm night glow
        box("wf2_g", [-1.42, 5.18, 2.70], [0.96, 1.22, 0.10], 7),
        box("wf2_j", [-1.42, 5.18, 2.77], [1.02, 1.28, 0.06], 3),
        box("wf3_g", [-1.42, 8.06, 2.66], [0.96, 1.18, 0.10], 7),
        box("wf3_j", [-1.42, 8.06, 2.73], [1.02, 1.24, 0.06], 3),
        box("wr2_g", [2.80, 5.18, -0.95], [0.10, 1.22, 0.96], 7),
        box("wr2_j", [2.86, 5.18, -0.95], [0.06, 1.28, 1.02], 3),
        box("wr3_g", [2.76, 8.06, -0.95], [0.10, 1.18, 0.96], 7),
        box("wr3_j", [2.83, 8.06, -0.95], [0.06, 1.24, 1.02], 3),
        # Corner octagonal projecting turret
        cyl("turret_body", [2.42, 6.50, 2.34], 0.92, 0.92, 5.60, 8, 0),
        cyl("turret_band", [2.42, 6.72, 2.34], 0.98, 0.98, 0.14, 8, 2),
        cyl("turret_eave", [2.42, 9.34, 2.34], 1.16, 1.04, 0.16, 8, 2),
    ]
    add_jharokha(parts, "jhar_f", 0.55, 4.76, 2.74, 0, 2, 3, 7)
    add_kangura_parapet(parts, 5.64, 5.44, 9.46, 5, 0, 2)
    add_side_back_windows(parts, 6.32, 6.12, [4.85, 7.75], 3, 2, 7, y_roof=9.42)
    add_chhatri_cupola(parts, "corner_chhatri", 2.42, 9.42, 2.34, 0.86, 0, 8, 9)
    write_recipe({
        "id": "handmade_p5w15.bldg.corner_haveli_3f.a",
        "category": "handmade_p5w15",
        "label": "Purani Basti 3-Storey Corner Haveli with Chhatri",
        "tags": ["building", "haveli", "jaipur", "p5w15", "class:hero"],
        "materials": std_bldg_mats("#d69a62", "handmade_p5w15/jaipur_ochre_haveli"),
        "variants": [
            {"name": "haveli_pink", "matOverrides": {0: {"color": "#e69c8a", "tex": "handmade_p5w15/jaipur_pink_plaster"}}},
            {"name": "haveli_ochre", "matOverrides": {0: {"color": "#e6be8e"}}},
            {"name": "haveli_terracotta", "matOverrides": {0: {"color": "#d07f6c", "tex": "handmade_p5w15/jaipur_pink_plaster"}}},
            {"name": "haveli_chuna", "matOverrides": {0: {"color": "#f0e2ce"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 5. mohalla_house_2f.a — Authentic Purani Basti 2-storey residential pol-house
    # =========================================================================
    parts = [
        box("plinth", [0, 0.30, 0], [5.2, 0.60, 4.8], 1),
        box("chabutra_step", [0, 0.20, 2.66], [2.40, 0.40, 0.56], 1),
        box("body_1f", [0, 1.98, 0], [5.06, 2.76, 4.64], 0),
        box("body_2f", [0, 4.78, 0], [5.10, 2.84, 4.68], 0),
        box("roof_slab", [0, 6.26, 0], [5.02, 0.14, 4.60], 2),
        # Ground floor carved timber door + side jaali window
        box("door_frame", [-0.85, 1.66, 2.34], [1.26, 2.16, 0.16], 2),
        box("door_leaf", [-0.85, 1.62, 2.38], [1.02, 2.02, 0.12], 6),
        box("g_win_g", [1.25, 1.88, 2.30], [0.96, 1.12, 0.10], 7),
        box("g_win_j", [1.25, 1.88, 2.36], [1.02, 1.18, 0.06], 3),
        # Chuna floor band & chhajja overhang
        box("chuna_1", [0, 3.38, 0], [5.24, 0.10, 4.82], 2),
        box("chhajja_1", [0, 3.24, 2.58], [5.28, 0.10, 0.48], 2, rot=[0.22, 0, 0]),
        box("chhajja_2", [0, 6.10, 2.60], [5.30, 0.10, 0.50], 2, rot=[0.22, 0, 0]),
        # Upper floor jaali windows + warm night glow
        box("u_win_r_g", [1.45, 4.86, 2.32], [0.92, 1.16, 0.10], 7),
        box("u_win_r_j", [1.45, 4.86, 2.38], [0.98, 1.22, 0.06], 3),
        box("ws_l", [-2.56, 4.80, 0], [0.08, 1.10, 0.96], 3),
        box("ws_r", [2.56, 4.80, 0], [0.08, 1.10, 0.96], 3),
        # Rooftop water tank (grounded ON roof_slab!)
        cyl("roof_tank", [-1.35, 6.76, -1.25], 0.44, 0.44, 0.88, 8, 6),
    ]
    add_jharokha(parts, "balc", -0.82, 4.24, 2.34, 0, 2, 3, 7)
    add_kangura_parapet(parts, 5.12, 4.70, 6.26, 5, 0, 2)
    write_recipe({
        "id": "handmade_p5w15.bldg.mohalla_house_2f.a",
        "category": "handmade_p5w15",
        "label": "Purani Basti 2-Storey Mohalla Pol-House",
        "tags": ["building", "residential", "jaipur", "p5w15", "class:detail"],
        "materials": std_bldg_mats("#cc7060", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "pink_plaster", "matOverrides": {0: {"color": "#e29886"}}},
            {"name": "chuna_lime", "matOverrides": {0: {"color": "#f2e4d0", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
            {"name": "sandstone_buff", "matOverrides": {0: {"color": "#e6c294", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
            {"name": "geru_aged", "matOverrides": {0: {"color": "#cc7c6c"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 6. pol_kiosk_1f.a — 1-storey Jaipur gali shop kiosk with striped awning & fascia
    # =========================================================================
    parts = [
        box("plinth", [0, 0.26, 0], [3.9, 0.52, 3.7], 1),
        box("body", [0, 1.98, 0], [3.76, 2.92, 3.56], 0),
        box("roof", [0, 3.50, 0], [3.72, 0.14, 3.52], 2),
        box("shutter_glow", [-0.55, 1.62, 1.78], [1.52, 2.12, 0.12], 7),
        box("side_jaali", [1.02, 1.82, 1.80], [0.84, 1.06, 0.08], 3),
        box("awning", [0, 2.86, 2.16], [3.40, 0.08, 0.88], 4, rot=[0.30, 0, 0]),
        box("fascia", [0, 3.24, 1.84], [3.10, 0.54, 0.12], 5),
        box("chhajja", [0, 3.44, 2.02], [3.94, 0.10, 0.42], 2, rot=[0.20, 0, 0]),
    ]
    add_kangura_parapet(parts, 3.80, 3.60, 3.50, 4, 0, 2)
    write_recipe({
        "id": "handmade_p5w15.bldg.pol_kiosk_1f.a",
        "category": "handmade_p5w15",
        "label": "Jaipur Gali Corner Shop Kiosk",
        "tags": ["building", "shop", "jaipur", "p5w15", "class:detail"],
        "materials": std_bldg_mats("#d27664", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "gali_pink", "matOverrides": {0: {"color": "#e69c8a"}}},
            {"name": "chuna_cream", "matOverrides": {0: {"color": "#f2e4ce", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
            {"name": "sandstone_ochre", "matOverrides": {0: {"color": "#e4bc8c", "tex": "handmade_p5w15/jaipur_ochre_haveli"}}},
            {"name": "geru_rust", "matOverrides": {0: {"color": "#ce7c6a"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 7. landmark.chandpol_pavilion.a — Monumental Chandpol Gate Flanking Bastion Pavilion
    # =========================================================================
    parts = [
        box("plinth", [0, 0.44, 0], [9.4, 0.88, 5.9], 1),
        # Left & right fortress piers framing a deep arched gateway portal
        box("pier_l", [-3.05, 4.10, 0], [3.10, 6.44, 5.50], 0),
        box("pier_r", [3.05, 4.10, 0], [3.10, 6.44, 5.50], 0),
        box("arch_bridge", [0, 6.42, 0], [3.30, 1.80, 5.30], 0),
        box("portal_recess", [0, 3.10, 0], [2.90, 4.84, 5.00], 6),
        box("arch_trim_f", [0, 5.62, 2.70], [3.24, 0.22, 0.20], 2),
        box("chuna_mid", [0, 5.84, 0], [9.48, 0.14, 5.72], 2),
        box("chhajja_f", [0, 7.26, 3.04], [9.62, 0.14, 0.68], 2, rot=[0.22, 0, 0]),
        box("roof_deck", [0, 7.40, 0], [9.24, 0.18, 5.54], 2),
        # Flanking octagonal corner bastions (burj)
        cyl("burj_l", [-4.25, 4.12, 2.35], 1.05, 1.15, 6.56, 8, 0),
        cyl("burj_r", [4.25, 4.12, 2.35], 1.05, 1.15, 6.56, 8, 0),
        # Carved jaali alcoves on piers
        box("alc_l_g", [-3.05, 4.65, 2.72], [1.10, 1.38, 0.10], 7),
        box("alc_l_j", [-3.05, 4.65, 2.79], [1.16, 1.44, 0.06], 3),
        box("alc_r_g", [3.05, 4.65, 2.72], [1.10, 1.38, 0.10], 7),
        box("alc_r_j", [3.05, 4.65, 2.79], [1.16, 1.44, 0.06], 3),
    ]
    add_kangura_parapet(parts, 9.28, 5.58, 7.40, 8, 0, 2)
    # Triple rooftop Rajasthani marble-domed chhatris!
    add_chhatri_cupola(parts, "ch_c", 0.0, 7.48, 0.0, 1.12, 0, 8, 9)
    add_chhatri_cupola(parts, "ch_l", -3.15, 7.48, 0.0, 0.82, 0, 8, 9)
    add_chhatri_cupola(parts, "ch_r", 3.15, 7.48, 0.0, 0.82, 0, 8, 9)
    write_recipe({
        "id": "handmade_p5w15.landmark.chandpol_pavilion.a",
        "category": "handmade_p5w15",
        "label": "Chandpol Gate Flanking Bastion & Triple Chhatri Pavilion",
        "tags": ["landmark", "heritage", "jaipur", "p5w15", "class:hero"],
        "materials": std_bldg_mats("#e49886", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "chandpol_1727_pink", "matOverrides": {0: {"color": "#e69a88"}}},
            {"name": "chandpol_weathered", "matOverrides": {0: {"color": "#d28474"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 8. landmark.choti_chaupar_fountain.a — HERO Choti Chaupar Royal Kund Fountain
    # =========================================================================
    f_mats = [
        {"name": "kota_base", "color": "#c8c2b6", "tex": "handmade_p5w15/jaipur_kota_paver", "roughness": 0.82, "metalness": 0.0},
        {"name": "pink_stone", "color": "#e8a090", "tex": "handmade_p5w15/jaipur_pink_plaster", "roughness": 0.80, "metalness": 0.0},
        {"name": "marble", "color": "#f6f2ea", "roughness": 0.35, "metalness": 0.0},
        {"name": "water", "color": "#ffffff", "tex": "handmade_p5w15/jaipur_kund_water", "roughness": 0.14, "metalness": 0.15, "emissive": "#1c8da6", "emissiveIntensity": 0.25},
        {"name": "gold_uplight", "color": "#ffd88a", "roughness": 0.30, "metalness": 0.4, "emissive": "#ffb444", "emissiveIntensity": 1.1},
        {"name": "carved_red", "color": "#c47868", "tex": "handmade_p5w15/jaipur_carved_plinth", "roughness": 0.86, "metalness": 0.0},
    ]
    parts = [
        # Wide stepped octagonal Kota & red-sandstone royal kund terrace
        cyl("step_1", [0, 0.14, 0], 4.20, 4.35, 0.28, 8, 0),
        cyl("step_2", [0, 0.38, 0], 3.72, 3.88, 0.24, 8, 5),
        # Outer white-marble coping rim around turquoise water pool
        cyl("basin_rim", [0, 0.62, 0], 3.35, 3.42, 0.36, 8, 2),
        # Shimmering turquoise octagonal water pool!
        cyl("water_pool", [0, 0.78, 0], 3.05, 3.05, 0.12, 8, 3),
        # Central tiered pink-sandstone & Makrana marble fountain pedestal
        cyl("tier_1", [0, 1.08, 0], 1.55, 1.75, 0.62, 8, 1),
        cyl("tier_1_cap", [0, 1.44, 0], 1.68, 1.60, 0.12, 8, 2),
        cyl("tier_2", [0, 1.84, 0], 0.96, 1.15, 0.72, 8, 1),
        cyl("lotus_bowl", [0, 2.32, 0], 1.12, 0.56, 0.30, 8, 2),
        cyl("upper_stem", [0, 2.74, 0], 0.30, 0.42, 0.60, 8, 2),
        sphere("lotus_finial", [0, 3.16, 0], 0.28, 4, segs=8),
        # Sparkling turquoise-white fountain jet plume
        cone("water_jet", [0, 3.78, 0], 0.22, 1.05, 8, 3),
    ]
    # 4 corner carved sandstone & marble miniature chhatri kiosks on the terrace!
    for i, (dx, dz) in enumerate([(-2.55, -2.55), (2.55, -2.55), (-2.55, 2.55), (2.55, 2.55)]):
        add_chhatri_cupola(parts, f"kund_ch_{i}", dx, 0.50, dz, 0.58, 1, 2, 4)
        # Warm night uplight lantern collar
        parts.append(cyl(f"uplight_{i}", [dx * 0.78, 0.88, dz * 0.78], 0.12, 0.14, 0.24, 6, 4))
    write_recipe({
        "id": "handmade_p5w15.landmark.choti_chaupar_fountain.a",
        "category": "handmade_p5w15",
        "label": "Choti Chaupar Royal Kund & 4-Chhatri Marble Fountain",
        "tags": ["landmark", "fountain", "heritage", "jaipur", "p5w15", "class:hero"],
        "materials": f_mats,
        "variants": [
            {"name": "chaupar_royal_kund", "matOverrides": {}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 9. prop.bazaar_canopy_stall.a (NEW!) — Street-side Jaipur Bazaar Canopy Stall
    # =========================================================================
    parts = [
        box("counter_base", [0, 0.42, 0], [2.40, 0.84, 1.32], 1),
        box("counter_top", [0, 0.88, 0], [2.56, 0.08, 1.46], 2),
        # 4 bamboo/wood canopy poles
        box("p1", [-1.18, 1.32, -0.64], [0.08, 2.48, 0.08], 1),
        box("p2", [1.18, 1.32, -0.64], [0.08, 2.48, 0.08], 1),
        box("p3", [-1.18, 1.22, 0.64], [0.08, 2.28, 0.08], 1),
        box("p4", [1.18, 1.22, 0.64], [0.08, 2.28, 0.08], 1),
        # Sloped striped cotton canopy
        box("canopy", [0, 2.44, 0.0], [2.76, 0.08, 1.88], 4, rot=[0.16, 0, 0]),
        # Goods baskets (marigold / spices / textiles) + warm hanging night bulb!
        cyl("basket_1", [-0.68, 1.06, 0.12], 0.30, 0.22, 0.28, 8, 9),
        cyl("basket_2", [0.02, 1.06, 0.12], 0.30, 0.22, 0.28, 8, 0),
        cyl("basket_3", [0.72, 1.06, 0.12], 0.30, 0.22, 0.28, 8, 2),
        sphere("hanging_bulb", [0.0, 2.16, 0.25], 0.10, 7, segs=6),
    ]
    write_recipe({
        "id": "handmade_p5w15.prop.bazaar_canopy_stall.a",
        "category": "handmade_p5w15",
        "label": "Chandpole Street Bazaar Striped Canopy Stall",
        "tags": ["market", "prop", "bazaar", "jaipur", "p5w15", "class:detail"],
        "materials": std_bldg_mats("#d27462", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "textile_saffron", "matOverrides": {}},
            {"name": "spice_terracotta", "matOverrides": {9: {"color": "#d65a2a"}}},
        ],
        "parts": parts,
    })

    # =========================================================================
    # 10. ground.kota_plaza.a — Honed Kota stone & red sandstone plaza apron
    # =========================================================================
    write_recipe({
        "id": "handmade_p5w15.ground.kota_plaza.a",
        "category": "handmade_p5w15",
        "label": "Jaipur Kota & Red Sandstone Chowk Plaza Slab",
        "tags": ["ground", "plaza", "jaipur", "p5w15", "class:default"],
        "materials": [
            {"name": "kota", "color": "#d4d0c6", "tex": "handmade_p5w15/jaipur_kota_paver", "roughness": 0.84, "metalness": 0.0},
            {"name": "border", "color": "#b85c4a", "tex": "handmade_p5w15/jaipur_carved_plinth", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "kota_sandstone_plaza", "matOverrides": {}},
            {"name": "red_sandstone_chowk", "matOverrides": {0: {"color": "#c87864"}}},
            {"name": "marble_charbagh", "matOverrides": {0: {"color": "#ebe4d8"}}},
        ],
        "parts": [
            box("slab", [0, 0.05, 0], [9.6, 0.10, 9.6], 0),
            box("trim_n", [0, 0.06, -4.85], [10.0, 0.12, 0.30], 1),
            box("trim_s", [0, 0.06, 4.85], [10.0, 0.12, 0.30], 1),
            box("trim_w", [-4.85, 0.06, 0], [0.30, 0.12, 9.4], 1),
            box("trim_e", [4.85, 0.06, 0], [0.30, 0.12, 9.4], 1),
        ],
    })

    # =========================================================================
    # 11. ground.bazaar_footpath.a — Raised sandstone bazaar footpath + Jaipur pink kerb
    # =========================================================================
    write_recipe({
        "id": "handmade_p5w15.ground.bazaar_footpath.a",
        "category": "handmade_p5w15",
        "label": "Jaipur Bazaar Raised Sandstone Footpath & Pink Kerb",
        "tags": ["ground", "footpath", "jaipur", "p5w15", "class:default"],
        "materials": [
            {"name": "paver", "color": "#d6ccbc", "tex": "handmade_p5w15/jaipur_kota_paver", "roughness": 0.85, "metalness": 0.0},
            {"name": "kerb", "color": "#cc6e5e", "tex": "handmade_p5w15/jaipur_pink_plaster", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "sandstone_kerb_buff", "matOverrides": {}},
            {"name": "kota_grey_kerb", "matOverrides": {0: {"color": "#b8c0bc"}}},
        ],
        "parts": [
            box("walkway", [0, 0.07, 0], [8.0, 0.14, 2.12], 0),
            box("kerb_front", [0, 0.08, 1.13], [8.0, 0.16, 0.18], 1),
            box("kerb_back", [0, 0.08, -1.13], [8.0, 0.16, 0.18], 1),
        ],
    })

    # =========================================================================
    # 12. ground.retaining_wall.a — Nahargarh foothill rubble retaining wall
    # =========================================================================
    write_recipe({
        "id": "handmade_p5w15.ground.retaining_wall.a",
        "category": "handmade_p5w15",
        "label": "Nahargarh Foothill Dressed Rubble Retaining Wall",
        "tags": ["ground", "retaining", "jaipur", "p5w15", "class:default"],
        "materials": [
            {"name": "rubble", "color": "#a8765c", "tex": "handmade_p5w15/jaipur_carved_plinth", "roughness": 0.92, "metalness": 0.0},
            {"name": "cap", "color": "#d8c2a2", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "nahargarh_rubble", "matOverrides": {}},
            {"name": "weathered_quartzite", "matOverrides": {0: {"color": "#948474"}}},
        ],
        "parts": [
            box("wall_base", [0, 0.40, 0], [8.0, 0.80, 1.04], 0),
            box("wall_upper", [0, 1.08, -0.06], [7.9, 0.64, 0.84], 0),
            box("coping", [0, 1.46, -0.06], [8.1, 0.14, 0.96], 1),
        ],
    })

    # =========================================================================
    # 13. light.bazaar_lantern_arch.a — Ornate Jaipur Pink Heritage Bazaar Streetlamp
    # =========================================================================
    write_recipe({
        "id": "handmade_p5w15.light.bazaar_lantern_arch.a",
        "category": "handmade_p5w15",
        "label": "Jaipur Heritage Pink Bazaar Sodium Streetlamp",
        "tags": ["light", "street", "jaipur", "p5w15", "class:default"],
        "materials": [
            {"name": "post", "color": "#c86254", "tex": "handmade_p5w15/jaipur_pink_plaster", "roughness": 0.72, "metalness": 0.15},
            {"name": "brass", "color": "#d4a444", "roughness": 0.35, "metalness": 0.75},
            {"name": "lantern_glow", "color": "#ffdf9e", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffb040", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "jaipur_pink_sodium", "matOverrides": {}},
            {"name": "chaupar_brass_warm", "matOverrides": {0: {"color": "#a45042"}}},
        ],
        "parts": [
            box("plinth", [0, 0.28, 0], [0.56, 0.56, 0.56], 0),
            cyl("shaft", [0, 2.26, 0], 0.08, 0.14, 3.40, 8, 0),
            cyl("collar", [0, 4.02, 0], 0.22, 0.14, 0.16, 8, 1),
            cyl("glass_lantern", [0, 4.34, 0], 0.20, 0.17, 0.52, 6, 2),
            cone("chhatri_cap", [0, 4.74, 0], 0.28, 0.32, 6, 0),
        ],
    })

    # =========================================================================
    # 14. sign.chandpole_board.a — Iconic Jaipur Pink-Ground Illuminated Bazaar Signboard
    # =========================================================================
    write_recipe({
        "id": "handmade_p5w15.sign.chandpole_board.a",
        "category": "handmade_p5w15",
        "label": "Chandpole Heritage Pink-and-White Illuminated Shop Sign",
        "tags": ["signage", "bazaar", "jaipur", "p5w15", "class:detail"],
        "materials": [
            {"name": "frame", "color": "#b85448", "roughness": 0.75, "metalness": 0.1},
            {"name": "face", "color": "#ffffff", "tex": "handmade_p5w15/jaipur_sign_fascia", "roughness": 0.55, "metalness": 0.0, "emissive": "#ffba78", "emissiveIntensity": 1.8},
            {"name": "post", "color": "#483834", "roughness": 0.70, "metalness": 0.5},
        ],
        "variants": [
            {"name": "chandpole_marble_mart", "matOverrides": {}},
            {"name": "chaupar_sweets_glow", "matOverrides": {1: {"emissive": "#ffc868"}}},
            {"name": "gangauri_textiles", "matOverrides": {0: {"color": "#a84c42"}}},
        ],
        "parts": [
            cyl("leg_l", [-1.25, 1.30, 0], 0.05, 0.06, 2.60, 6, 2),
            cyl("leg_r", [1.25, 1.30, 0], 0.05, 0.06, 2.60, 6, 2),
            box("board_frame", [0, 2.95, 0], [3.20, 0.96, 0.16], 0),
            box("board_face_f", [0, 2.95, 0.09], [3.04, 0.82, 0.04], 1),
            box("board_face_b", [0, 2.95, -0.09], [3.04, 0.82, 0.04], 1),
        ],
    })


    # =========================================================================
    # 15. bldg.tripolia_arcade_3f.a — Grand 12.4m 3-Storey Royal Jaipur Bazaar Colonnade
    # =========================================================================
    parts = [
        box("plinth", [0, 0.34, 0], [12.40, 0.68, 6.00], 1),
        box("body_1f", [0, 2.24, -0.35], [12.20, 3.12, 5.10], 0),
        box("body_2f", [0, 5.44, 0.0], [12.28, 3.28, 5.84], 0),
        box("body_3f", [0, 8.64, -0.10], [12.20, 3.12, 5.64], 0),
        box("roof_slab", [0, 10.28, -0.10], [12.10, 0.16, 5.56], 10),
        # Ground-floor continuous 5-bay royal veranda colonnade
        box("veranda_floor", [0, 0.60, 2.55], [12.32, 0.18, 0.90], 1),
        box("fascia_board", [0, 3.68, 2.94], [11.90, 0.56, 0.12], 5),
        box("chhajja_main", [0, 3.98, 3.24], [12.40, 0.12, 0.68], 2, rot=[0.16, 0, 0]),
    ]
    for i, px in enumerate([-5.85, -3.51, -1.17, 1.17, 3.51, 5.85]):
        parts.append(box(f"pier_{i}", [px, 2.15, 2.76], [0.46, 3.04, 0.46], 0))
        parts.append(box(f"pier_cap_{i}", [px, 3.42, 2.76], [0.56, 0.16, 0.56], 2))
    for i, bx in enumerate([-4.68, -2.34, 0.0, 2.34, 4.68]):
        parts.append(box(f"shop_{i}", [bx, 1.88, 2.18], [1.78, 2.32, 0.16], 6 if i % 2 == 0 else 7))
        parts.append(box(f"awning_{i}", [bx, 3.08, 3.30], [2.10, 0.10, 0.96], 4, rot=[0.24, 0, 0]))
        parts.append(box(f"win2_g_{i}", [bx, 5.45, 2.86], [0.98, 1.18, 0.08], 7))
        parts.append(box(f"win2_j_{i}", [bx, 5.45, 2.94], [1.06, 1.26, 0.08], 3))
        parts.append(box(f"win3_g_{i}", [bx, 8.60, 2.68], [0.92, 1.12, 0.08], 7))
        parts.append(box(f"win3_j_{i}", [bx, 8.60, 2.74], [1.00, 1.20, 0.08], 3))
    add_jharokha(parts, "jh_l", -3.51, 4.78, 2.92, 0, 2, 3, 7)
    add_jharokha(parts, "jh_c", 0.0, 7.92, 2.72, 0, 2, 3, 7)
    add_jharokha(parts, "jh_r", 3.51, 4.78, 2.92, 0, 2, 3, 7)
    add_side_back_windows(parts, 12.28, 5.84, [5.45, 8.60], 3, 2, 7, y_roof=10.36)
    add_kangura_parapet(parts, 12.20, 5.64, 10.36, 13, 0, 2)
    add_chhatri_cupola(parts, "ch_l", -4.40, 10.36, 1.65, 0.88, 0, 8, 9)
    add_chhatri_cupola(parts, "ch_r", 4.40, 10.36, 1.65, 0.88, 0, 8, 9)
    write_recipe({
        "id": "handmade_p5w15.bldg.tripolia_arcade_3f.a",
        "category": "handmade_p5w15",
        "label": "Tripolia & Chandpole Grand 3-Storey 5-Bay Royal Bazaar Colonnade",
        "tags": ["building", "bazaar", "arcade", "heritage", "jaipur", "p5w15", "class:hero"],
        "materials": std_bldg_mats("#e69c8a", "handmade_p5w15/jaipur_pink_plaster"),
        "variants": [
            {"name": "tripolia_pink", "matOverrides": {0: {"color": "#e89e8c"}}},
            {"name": "chandpole_rose", "matOverrides": {0: {"color": "#dc9080"}}},
            {"name": "sargasuli_buff", "matOverrides": {0: {"color": "#e8c494"}}},
        ],
        "parts": parts,
    })

if __name__ == "__main__":
    print("Building 14 upgraded Jaipur architectural recipes in handmade_p5w15/ ...")
    build_all()
    print("DONE building 14 recipes.")
