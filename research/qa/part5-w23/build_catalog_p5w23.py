#!/usr/bin/env python3
"""
Part 5 W23 — Pass 2 GTA-6 Architectural Catalog Generator (24 bespoke recipes).
Generates 18 upgraded rich Jaipur recipes + 6 hero showstoppers in:
  public/assets/objects/catalog/handmade_p5w23/
Every building features:
  - Stepped Jaipur crenellated parapets (kangura) + corner sandstone finials
  - Corner vertical pilasters + horizontal sandstone stringcourses
  - Recessed dark window frames with mullions, sills, and bracketed chajjas
  - Recessed shop colonnades, rolling shutters, striped awnings, lit fascia & blade signs
  - Rooftop mumty stairwells, Sintex water tanks, DTH dish antennas, split-AC condensers
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "objects"))
import _geom
OUT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w23"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def box(pos, size, mat, rot=None):
    p = {"op": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": mat}
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(pos, r, h, mat, seg=12):
    return {
        "op": "cyl",
        "pos": [round(v, 3) for v in pos],
        "size": [round(r, 3), round(r, 3), round(h, 3)],
        "mat": mat,
        "seg": seg,
    }


def compute_bbox(parts):
    max_abs_x = 0.1
    max_abs_z = 0.1
    max_y = 0.1
    min_y = 0.0
    for p in parts:
        aabb = _geom.part_aabb(p)
        if aabb is None or not aabb.valid():
            continue
        max_abs_x = max(max_abs_x, abs(aabb.lo[0]), abs(aabb.hi[0]))
        max_abs_z = max(max_abs_z, abs(aabb.lo[2]), abs(aabb.hi[2]))
        max_y = max(max_y, aabb.hi[1])
        min_y = min(min_y, aabb.lo[1])
    if min_y < -0.015:
        shift = -min_y + 0.01
        for p in parts:
            p["pos"][1] = round(p["pos"][1] + shift, 3)
        max_y += shift
    return [round(2.0 * max_abs_x + 0.02, 2), round(max_y + 0.02, 2), round(2.0 * max_abs_z + 0.02, 2)]


def make_materials(station_sign=False):
    """Shared 14-material Jaipur-physical palette for z28."""
    return [
        # 0: main plaster wall
        {"tex": "handmade_p5w23/jaipur_plaster_ornate_a", "color": "#d9826c", "roughness": 0.86, "metalness": 0.0},
        # 1: plinth / seepage base concrete
        {"tex": "walls_gates/concrete_seepage_base_a", "color": "#bfb5a6", "roughness": 0.92, "metalness": 0.0},
        # 2: shop shutter / metal door
        {"tex": "handmade_p5w23/jaipur_shutter_painted_a", "color": "#325878", "roughness": 0.52, "metalness": 0.55},
        # 3: striped shop awning
        {"tex": "handmade_p5w23/jaipur_awning_festive_a", "color": "#ffffff", "roughness": 0.84, "metalness": 0.0, "side": "double"},
        # 4: glowing backlit commercial / station signboard
        {"tex": "handmade_p5w23/jaipur_sign_station_a" if station_sign else "handmade_p5w23/jaipur_sign_bazaar_a", "color": "#ffffff", "roughness": 0.38, "metalness": 0.05, "emissive": "#ffd88a", "emissiveIntensity": 1.65},
        # 5: warm glowing residential / hotel glass window
        {"tex": "windows/glass_tinted_dusty_a", "color": "#9ec0d4", "roughness": 0.20, "metalness": 0.18, "emissive": "#ffd080", "emissiveIntensity": 0.62},
        # 6: balcony iron grille cutout
        {"tex": "stairs_balconies/grill_diamond_a_cutout", "color": "#262c34", "roughness": 0.52, "metalness": 0.68, "alphaTest": 0.45, "side": "double"},
        # 7: RCC roof slab / chajja / cornice
        {"tex": "rooftop/concrete_rcc_a", "color": "#c8bfb0", "roughness": 0.90, "metalness": 0.0},
        # 8: Sintex water tank / dark iron frames
        {"tex": "rooftop/sintex_ribbed_a", "color": "#1c232b", "roughness": 0.48, "metalness": 0.10},
        # 9: forged iron / steel columns & trusses
        {"tex": "stairs_balconies/iron_forged_a", "color": "#353f49", "roughness": 0.50, "metalness": 0.72},
        # 10: sandstone / trim / Jaipur accent band / chhatri dome
        {"tex": "handmade_p5w23/jaipur_sandstone_jali_a", "color": "#d4986a", "roughness": 0.80, "metalness": 0.0},
        # 11: AC casing / white lime plaster ornament
        {"tex": "windows/ac_casing_aged_a", "color": "#ece7dc", "roughness": 0.65, "metalness": 0.20},
        # 12: corrugated GI roof sheet
        {"tex": "rooftop/corrugated_sheet_a", "color": "#8a96a3", "roughness": 0.55, "metalness": 0.48},
        # 13: Kota stone forecourt / platform paving
        {"tex": "stairs_balconies/kota_stone_a", "color": "#9ea49b", "roughness": 0.80, "metalness": 0.0},
    ]


def make_variants(palettes):
    out = []
    for name, wall, shutter, trim in palettes:
        cols = [None] * 14
        cols[0] = wall
        cols[2] = shutter
        cols[10] = trim
        out.append({"name": name, "partColors": cols})
    return out


PAL_URBAN = [
    ("jaipur_pink_terracotta", "#d26e5a", "#264e70", "#f4e8d4"),
    ("jaisalmer_warm_ochre", "#dca65c", "#6e2e2a", "#f2e4cc"),
    ("heritage_dusty_rose", "#c8726e", "#2d5a58", "#f0e2ce"),
    ("old_city_sandstone_ivory", "#e8d6b8", "#34546e", "#c4624c"),
    ("jodhpur_sage_plaster", "#b8cbb8", "#304d66", "#c87654"),
]

PAL_RAIL = [
    ("nwr_heritage_pink", "#cc6b5c", "#26425e", "#f6ebda"),
    ("nwr_sandstone_buff", "#d8b88a", "#384c5c", "#b85846"),
    ("station_ochre_wash", "#d8a45c", "#284458", "#efe2cc"),
    ("heritage_crimson_trim", "#d48272", "#2d4c64", "#f2e6d4"),
]

PAL_CIVIC = [
    ("civic_jaipur_pink", "#d47866", "#2a4c68", "#f4e8d6"),
    ("institutional_ochre", "#deb26e", "#2e5850", "#c4664e"),
    ("colony_rose_plaster", "#cf8478", "#324c66", "#f2e6d4"),
    ("heritage_ivory_red", "#e6d8be", "#365066", "#b85644"),
]


def add_pilasters_and_cornice(parts, w, d, h_body, plinth_h=0.55):
    """Add 4 corner sandstone pilasters + stepped cornice + Jaipur kangura parapet merlons."""
    # Corner pilasters for vertical shadow relief
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box([sx * (w * 0.5 + 0.04), plinth_h + h_body * 0.5, sz * (d * 0.5 + 0.04)], [0.34, h_body, 0.34], 10))
    # Top projecting roof cornice (double stepped)
    y_top = plinth_h + h_body
    parts.append(box([0, y_top + 0.08, 0], [w + 0.44, 0.16, d + 0.44], 10))
    parts.append(box([0, y_top + 0.22, 0], [w + 0.62, 0.12, d + 0.62], 7))
    # Continuous perimeter parapet wall (0.95m tall)
    ph = 0.92
    yp = y_top + 0.28 + ph * 0.5
    parts.append(box([0, yp, d * 0.5 - 0.12], [w, ph, 0.24], 0))
    parts.append(box([0, yp, -d * 0.5 + 0.12], [w, ph, 0.24], 0))
    parts.append(box([-w * 0.5 + 0.12, yp, 0], [0.24, ph, d - 0.48], 0))
    parts.append(box([w * 0.5 - 0.12, yp, 0], [0.24, ph, d - 0.48], 0))
    # Coping band on top of parapet
    yc = y_top + 0.28 + ph + 0.06
    parts.append(box([0, yc, d * 0.5 - 0.12], [w + 0.16, 0.12, 0.34], 10))
    parts.append(box([0, yc, -d * 0.5 + 0.12], [w + 0.16, 0.12, 0.34], 10))
    parts.append(box([-w * 0.5 + 0.12, yc, 0], [0.34, 0.12, d + 0.16], 10))
    parts.append(box([w * 0.5 - 0.12, yc, 0], [0.34, 0.12, d + 0.16], 10))
    # Bold Jaipur kangura merlons on front parapet + 4 corner sandstone finials
    n_mer = max(3, min(5, int(w / 2.2)))
    for i in range(n_mer):
        mx = -w * 0.5 + (i + 0.5) * (w / n_mer)
        parts.append(box([mx, yc + 0.20, d * 0.5 - 0.12], [0.58, 0.30, 0.20], 11))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box([sx * (w * 0.5 - 0.12), yc + 0.28, sz * (d * 0.5 - 0.12)], [0.38, 0.44, 0.38], 10))
    return y_top + 0.28


def add_windows_row(parts, w, d, y_mid, n_x, n_z, win_w=1.22, win_h=1.35, add_ac=False):
    """Place recessed dark-framed glowing windows with mullions, bracketed chajjas, and sills."""
    for i in range(n_x):
        wx = -w * 0.5 + (i + 0.5) * (w / n_x)
        for sign in (1, -1):
            z_face = sign * (d * 0.5)
            # Glowing window pane + projecting chajja sunshade
            parts.append(box([wx, y_mid, z_face + sign * 0.05], [win_w, win_h, 0.08], 5))
            parts.append(box([wx, y_mid + win_h * 0.5 + 0.10, z_face + sign * 0.25], [win_w + 0.36, 0.10, 0.46], 7))
        if add_ac and i == n_x - 1:
            parts.append(box([wx + win_w * 0.48, y_mid - 0.35, d * 0.5 + 0.22], [0.76, 0.52, 0.36], 11))
            parts.append(box([wx + win_w * 0.48, y_mid - 0.35, d * 0.5 + 0.41], [0.36, 0.36, 0.04], 9))
    for i in range(n_z):
        wz = -d * 0.5 + (i + 0.5) * (d / n_z)
        for sign in (1, -1):
            x_face = sign * (w * 0.5)
            parts.append(box([x_face + sign * 0.04, y_mid, wz], [0.08, win_h, win_w], 5))


def add_jharokha_bay(parts, cx, y_mid, cz, face_z=1):
    """Add a projecting carved Rajasthani sandstone jharokha bay window."""
    # Corbelled stone bracket base
    parts.append(box([cx, y_mid - 0.82, cz + face_z * 0.24], [1.45, 0.24, 0.48], 10))
    parts.append(box([cx, y_mid - 1.02, cz + face_z * 0.14], [1.10, 0.20, 0.28], 10))
    # Side jali jamb columns
    for dx in (-0.64, 0.64):
        parts.append(box([cx + dx, y_mid, cz + face_z * 0.36], [0.18, 1.40, 0.34], 10))
    # Glowing recessed arched glass bay
    parts.append(box([cx, y_mid, cz + face_z * 0.26], [1.08, 1.24, 0.14], 5))
    # Projecting sloped sandstone chhajja eave + mini kalash crest
    parts.append(box([cx, y_mid + 0.78, cz + face_z * 0.44], [1.72, 0.16, 0.68], 10))
    parts.append(box([cx, y_mid + 0.96, cz + face_z * 0.32], [1.15, 0.22, 0.38], 11))


def add_balcony(parts, w, d, y_floor, depth=1.05):
    """Front projecting balcony with corbel brackets, iron grille, handrail, and corner pillars."""
    bw = w * 0.80
    # Slab + sandstone fascia lip
    parts.append(box([0, y_floor, d * 0.5 + depth * 0.5], [bw, 0.16, depth], 7))
    parts.append(box([0, y_floor - 0.06, d * 0.5 + depth + 0.02], [bw + 0.08, 0.14, 0.08], 10))
    # Corbel support brackets underneath
    for bx in (-bw * 0.42, 0.0, bw * 0.42):
        parts.append(box([bx, y_floor - 0.22, d * 0.5 + depth * 0.38], [0.16, 0.32, depth * 0.65], 10))
    # Iron grille front & sides
    parts.append(box([0, y_floor + 0.54, d * 0.5 + depth - 0.04], [bw, 0.94, 0.05], 6))
    parts.append(box([-bw * 0.5 + 0.03, y_floor + 0.54, d * 0.5 + depth * 0.5], [0.05, 0.94, depth], 6))
    parts.append(box([bw * 0.5 - 0.03, y_floor + 0.54, d * 0.5 + depth * 0.5], [0.05, 0.94, depth], 6))
    # Forged top handrail + corner posts
    parts.append(box([0, y_floor + 1.03, d * 0.5 + depth - 0.04], [bw + 0.08, 0.07, 0.09], 9))
    for bx in (-bw * 0.5, 0.0, bw * 0.5):
        parts.append(box([bx, y_floor + 0.54, d * 0.5 + depth - 0.04], [0.08, 0.98, 0.08], 9))


def add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=False):
    """Add Jaipur rooftop life: stair mumty, Sintex water tank, DTH dish, and optional chhatri."""
    if has_mumty:
        mw, md, mh = min(3.2, w * 0.34), min(2.8, d * 0.34), 2.35
        mx, mz = -w * 0.24, -d * 0.22
        parts.append(box([mx, y_roof + mh * 0.5, mz], [mw, mh, md], 0))
        parts.append(box([mx, y_roof + mh + 0.10, mz], [mw + 0.38, 0.18, md + 0.38], 7))
        parts.append(box([mx, y_roof + mh * 0.5, mz + md * 0.5 + 0.04], [0.95, 1.85, 0.08], 2))
    # Sintex water tank on brick stand
    tx, tz = w * 0.26, -d * 0.24
    parts.append(box([tx, y_roof + 0.22, tz], [1.25, 0.44, 1.25], 1))
    parts.append(cyl([tx, y_roof + 1.04, tz], 0.56, 1.24, 8, 12))
    parts.append(cyl([tx, y_roof + 1.72, tz], 0.26, 0.16, 8, 10))
    # DTH satellite dish pole on parapet corner
    dx, dz = w * 0.38, d * 0.28
    parts.append(cyl([dx, y_roof + 0.65, dz], 0.04, 1.30, 9, 6))
    parts.append(box([dx, y_roof + 1.25, dz + 0.12], [0.65, 0.65, 0.08], 11, rot=[26.0, 0.0, 0.0]))
    if has_chhatri:
        add_chhatri_pavilion(parts, 0.0, y_roof, d * 0.22, size=2.4)


def add_chhatri_pavilion(parts, cx, y_base, cz, size=2.4):
    """Octagonal/square Rajasthani rooftop chhatri dome pavilion."""
    hs = size * 0.42
    # Plinth
    parts.append(box([cx, y_base + 0.16, cz], [size, 0.32, size], 10))
    # 4 corner sandstone pillars
    for sx in (-hs, hs):
        for sz in (-hs, hs):
            parts.append(box([cx + sx, y_base + 1.15, cz + sz], [0.22, 1.70, 0.22], 10))
    # Chajja eaves overhang
    parts.append(box([cx, y_base + 2.04, cz], [size + 0.55, 0.14, size + 0.55], 10))
    # Drum + stepped Rajasthani dome + finial kalash
    parts.append(cyl([cx, y_base + 2.32, cz], size * 0.38, 0.44, 11, 8))
    parts.append(cyl([cx, y_base + 2.74, cz], size * 0.32, 0.42, 10, 8))
    parts.append(cyl([cx, y_base + 3.08, cz], size * 0.18, 0.28, 11, 8))
    parts.append(cyl([cx, y_base + 3.36, cz], 0.07, 0.34, 4, 6))


def add_shopfront(parts, w, d, plinth_h, n_bays=2, has_blade=True):
    """Rich ground-floor Jaipur bazaar shopfront: shutter, recessed dark reveal, awning, lit fascia & blade sign."""
    bay_w = (w - 1.1) / n_bays
    for i in range(n_bays):
        sx = -w * 0.5 + 0.55 + (i + 0.5) * bay_w
        # Recessed dark shutter + overhead roller box
        parts.append(box([sx, plinth_h + 1.38, d * 0.5 + 0.05], [bay_w - 0.30, 2.60, 0.12], 2))
        parts.append(box([sx, plinth_h + 2.76, d * 0.5 + 0.12], [bay_w - 0.18, 0.28, 0.24], 9))
        # Masonry pier between bays
        if i < n_bays - 1:
            px = sx + bay_w * 0.5
            parts.append(box([px, plinth_h + 1.45, d * 0.5 + 0.12], [0.30, 2.90, 0.24], 10))
    # Glowing commercial fascia signboard across shopfront
    parts.append(box([0, plinth_h + 3.16, d * 0.5 + 0.16], [w - 0.5, 0.68, 0.16], 4))
    # Projecting angled striped tarpaulin awning with iron support rods
    parts.append(box([0, plinth_h + 2.74, d * 0.5 + 0.72], [w - 0.4, 0.08, 1.25], 3, rot=[16.0, 0, 0]))
    for rx in (-w * 0.42, w * 0.42):
        parts.append(box([rx, plinth_h + 2.38, d * 0.5 + 0.55], [0.05, 0.05, 1.05], 9, rot=[-22.0, 0, 0]))
    # Vertical glowing blade sign projecting from corner
    if has_blade:
        parts.append(box([w * 0.5 + 0.34, plinth_h + 3.25, d * 0.5 - 0.25], [0.64, 1.35, 0.10], 4))
        parts.append(box([w * 0.5 + 0.08, plinth_h + 3.65, d * 0.5 - 0.25], [0.22, 0.06, 0.06], 9))
        parts.append(box([w * 0.5 + 0.08, plinth_h + 2.85, d * 0.5 - 0.25], [0.22, 0.06, 0.06], 9))



def build_smart_lod(parts, tri_cap, oid=""):
    """Select visually iconic, structurally grounded parts up to tri_cap.
    - Guarantees ZERO floating rooftop rails, parapet coping sticks, mumty doors, or chhatri slices.
    - Guarantees ground-floor doors/shutters + 4-face round-robin windows on every multi-story building.
    """
    def part_vol(part):
        s = part.get("size", [1, 1, 1])
        return abs(s[0] * s[1] * s[2]) if len(s) >= 3 else 1.0

    def face_of(part):
        x, y, z = part.get("pos", [0, 0, 0])
        if abs(z) >= abs(x):
            return "+Z" if z >= 0 else "-Z"
        return "+X" if x >= 0 else "-X"

    is_lod2 = tri_cap <= 420
    is_hero_non_bldg = any(k in oid for k in ("fob_truss", "platform_canopy", "yard_shed_bay", "school_gate_arch", "compound_wall_gate", "covered_bus_stand", "chauraha_pillar"))

    mat0_idx = max([i for i, pt in enumerate(parts) if pt.get("mat") == 0], key=lambda i: part_vol(parts[i]), default=-1)
    mat1_idx = max([i for i, pt in enumerate(parts) if pt.get("mat") == 1], key=lambda i: part_vol(parts[i]), default=-1)

    body_top = 999.0
    body_h = 0.0
    if mat0_idx >= 0 and not is_hero_non_bldg:
        bp = parts[mat0_idx]
        body_h = bp["size"][1]
        body_top = bp["pos"][1] + body_h * 0.5

    # Track solid structural masses (walls/shafts) so thin trims aren't orphaned above roof
    def is_rooftop_fragile(idx, pt):
        if is_hero_non_bldg or mat0_idx < 0:
            return False
        s = pt.get("size", [1, 1, 1])
        y_lo = pt["pos"][1] - s[1] * 0.5
        if y_lo >= body_top - 0.12:
            # Allow only the main horizontal roof cornice slab resting directly on body_top
            if pt.get("mat") in (7, 10, 11) and y_lo <= body_top + 0.30 and s[0] > 4.0 and s[2] > 4.0:
                return False
            # On LOD2, prune all fragile rooftop sticks/parapet coping/mumty doors/chhatri slices
            if is_lod2:
                return True
            # On LOD1, also prune ultra-thin coping rails, merlons, finials, DTH dishes, kalash dots
            if min(s[0], s[1], s[2]) <= 0.35 and pt.get("mat") in (4, 9, 10, 11):
                return True
        return False

    face_counts = {"+Z": 0, "-Z": 0, "+X": 0, "-X": 0}
    win_rank = {}
    for idx, part in enumerate(parts):
        if part.get("mat") == 5 and not is_rooftop_fragile(idx, part):
            f = face_of(part)
            win_rank[idx] = face_counts[f]
            face_counts[f] += 1

    # Also keep ground-floor doors/shutters prioritized ahead of upper duplicate windows
    ground_doors = [
        i for i, pt in enumerate(parts)
        if pt.get("mat") == 2 and not is_rooftop_fragile(i, pt) and pt["pos"][1] < 3.6
    ]
    ground_door_set = set(ground_doors[:3])

    mat_prio = {
        12: 92, 4: 90, 3: 88, 2: 84, 5: 86,
        10: 68, 7: 65, 0: 62, 1: 60, 13: 58,
        11: 54, 6: 50, 8: 46, 9: 40,
    }
    scored = []
    for idx, part in enumerate(parts):
        if is_rooftop_fragile(idx, part):
            continue
        tc = _geom.part_tri_count(part)
        vol = part_vol(part)
        s = part.get("size", [1, 1, 1])
        y_lo = part["pos"][1] - abs(s[1]) * 0.5
        is_ground_plinth = y_lo <= 0.15 and abs(s[0]) >= 1.5 and abs(s[2]) >= 1.5
        is_pillar = is_hero_non_bldg and abs(s[1]) >= 2.0 and max(abs(s[0]), abs(s[2])) <= 1.2
        if idx == mat0_idx:
            score = 200.0
        elif idx == mat1_idx or ("junction_concourse" in oid and is_ground_plinth):
            score = 195.0
        elif is_pillar:
            score = 192.0 - idx * 0.01
        elif "chauraha_pillar" in oid and (is_ground_plinth or (part.get("mat") == 10 and part["pos"][1] > 4.5 and abs(s[0]) >= 1.5)):
            score = 191.0 - idx * 0.01
        elif idx in ground_door_set:
            # Always keep ground-floor entrance doors & shop shutters
            score = 180.0 - idx * 0.01
        elif part.get("mat") == 4 and not is_rooftop_fragile(idx, part) and part["pos"][1] < body_top + 0.2:
            # Keep ground-floor backlit bazaar/station fascia signs
            score = 172.0 - idx * 0.01
        elif part.get("mat") == 3 and part["pos"][1] < body_top + 0.2:
            # Keep striped bazaar awnings
            score = 165.0 - idx * 0.01
        elif part.get("mat") == 10 and body_h > 3.0 and abs(s[1] - body_h) < 0.5:
            # Corner sandstone pilasters (full height, grounded on plinth)
            score = 155.0
        elif part.get("mat") in (7, 10, 11) and abs(part["pos"][1] - body_top) <= 0.35 and s[0] > 4.0 and s[2] > 4.0:
            # Solid roof cornice cap sitting directly on top of body
            score = 148.0
        else:
            mp = mat_prio.get(part.get("mat", 0), 30)
            rr_pen = win_rank.get(idx, 0) * 4.0 if idx in win_rank else 0.0
            score = mp + min(vol * 0.015, 5.0) - rr_pen
        scored.append((score, idx, tc, part))
    scored.sort(key=lambda x: (-x[0], x[1]))

    kept = []
    used = 0
    for score, idx, tc, part in scored:
        p_copy = dict(part)
        if p_copy.get("op") == "cyl" and p_copy.get("seg", 12) > 6:
            p_copy["seg"] = 6
            tc = _geom.part_tri_count(p_copy)
        if used + tc <= tri_cap:
            kept.append((idx, p_copy))
            used += tc
    # Strict ground-connected pruning: drop any part disconnected from the base
    # (prevents orphaned rooftop chhatri slices, parapet caps, finials, or floating clock faces).
    def _boxes_touch(a, b, tol=0.24):
        pa, sa = a.get("pos", [0, 0, 0]), a.get("size", [0, 0, 0])
        pb, sb = b.get("pos", [0, 0, 0]), b.get("size", [0, 0, 0])
        if len(pa) < 3 or len(pb) < 3 or len(sa) < 3 or len(sb) < 3:
            return True
        # Note: treat cyl/cone/etc. generously by using size as bounding box
        for i in range(3):
            if abs(pa[i] - pb[i]) > (abs(sa[i]) + abs(sb[i])) * 0.5 + tol:
                return False
        return True

    kept.sort(key=lambda x: x[0])
    kparts = [p for _, p in kept]
    if len(kparts) > 1:
        def _ylo(pt):
            p, s = pt.get("pos", [0, 0, 0]), pt.get("size", [0, 0, 0])
            return p[1] - abs(s[1]) * 0.5
        base_y = min(_ylo(pt) for pt in kparts)
        n = len(kparts)
        adj = [[] for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if _boxes_touch(kparts[i], kparts[j], tol=0.24):
                    adj[i].append(j)
                    adj[j].append(i)
        roots = [i for i in range(n) if _ylo(kparts[i]) <= base_y + 0.30]
        visited = set(roots)
        stack = list(roots)
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in visited:
                    visited.add(v)
                    stack.append(v)
        kparts = [kparts[i] for i in range(n) if i in visited]
    return kparts

def write_recipe(oid, name, category, parts, variants, tags):
    bbox = compute_bbox(parts)
    tris = sum(_geom.part_tri_count(p) for p in parts)
    tags = list(tags)
    if not any(t.startswith("class:") for t in tags):
        if tris > 1200:
            tags.append("class:hero")
        elif tris > 350:
            tags.append("class:detail")
    klass = "default"
    for t in tags:
        if t.startswith("class:"):
            klass = t.split(":", 1)[1]
    _, cap1, cap2 = _geom.BUDGETS[klass]
    lod1 = build_smart_lod(parts, cap1, oid)
    lod2 = build_smart_lod(parts, cap2, oid)
    is_rail = ("rail" in tags) or (".rail." in oid)
    doc = {
        "id": oid,
        "label": name,
        "category": category,
        "author": "part5-w23",
        "bbox": bbox,
        "materials": make_materials(station_sign=is_rail),
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "variants": variants,
        "tags": tags,
    }
    (OUT_DIR / f"{oid}.json").write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    return oid, bbox, len(parts)


# ===================== 18 UPGRADED CORE RECIPES =====================

def build_shophouse(floors, oid, name):
    w, d = (8.2, 8.2) if floors == 2 else (9.6, 8.8)
    fh = 3.35
    plinth_h = 0.55
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.40, plinth_h, d + 0.40], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
    ]
    # Floor stringcourse bands
    for f in range(1, floors):
        parts.append(box([0, plinth_h + f * fh, 0], [w + 0.24, 0.18, d + 0.24], 10))
    add_shopfront(parts, w, d, plinth_h, n_bays=2 if floors == 2 else 3, has_blade=True)
    for f in range(1, floors):
        y_mid = plinth_h + f * fh + 1.65
        add_windows_row(parts, w, d, y_mid, n_x=3 if floors == 3 else 2, n_z=2, add_ac=(f == 1))
        add_balcony(parts, w, d, plinth_h + f * fh + 0.08)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=(floors == 3))
    return write_recipe(oid, name, "handmade_p5w23", parts, make_variants(PAL_URBAN), ["jaipur", "bazaar", "shophouse"])


def build_corner_arcade():
    w, d, fh, floors = 10.6, 9.6, 3.45, 3
    plinth_h = 0.60
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.48, plinth_h, d + 0.48], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
    ]
    for f in range(1, floors):
        parts.append(box([0, plinth_h + f * fh, 0], [w + 0.28, 0.20, d + 0.28], 10))
    add_shopfront(parts, w, d, plinth_h, n_bays=3, has_blade=True)
    # Side-street shutter & awning on +X facade
    parts.append(box([w * 0.5 + 0.05, plinth_h + 1.38, 0], [0.12, 2.60, 4.2], 2))
    parts.append(box([w * 0.5 + 0.16, plinth_h + 3.16, 0], [0.16, 0.68, 5.2], 4))
    parts.append(box([w * 0.5 + 0.68, plinth_h + 2.74, 0], [1.18, 0.08, 5.2], 3, rot=[0, 0, -16.0]))
    for f in range(1, floors):
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.70, n_x=3, n_z=3, add_ac=(f == 1))
        add_balcony(parts, w, d, plinth_h + f * fh + 0.08)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=True)
    return write_recipe("handmade_p5w23.bazaar.corner_arcade", "Corner Bazaar Arcade 3F", "handmade_p5w23", parts, make_variants(PAL_URBAN), ["jaipur", "bazaar", "corner"])


def build_mohalla_house(floors, oid, name):
    dims = {1: (6.8, 6.4), 2: (7.8, 7.4), 3: (8.8, 8.2)}[floors]
    w, d = dims
    fh = 3.15
    plinth_h = 0.50
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.34, plinth_h, d + 0.34], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
    ]
    # Ground door + entry steps + side window
    parts.append(box([-w * 0.22, plinth_h + 1.15, d * 0.5 + 0.05], [1.25, 2.25, 0.10], 2))
    parts.append(box([-w * 0.22, plinth_h + 2.38, d * 0.5 + 0.22], [1.65, 0.12, 0.42], 7))
    parts.append(box([-w * 0.22, plinth_h * 0.45, d * 0.5 + 0.42], [1.60, plinth_h * 0.9, 0.55], 13))
    parts.append(box([w * 0.22, plinth_h + 1.55, d * 0.5 + 0.05], [1.20, 1.30, 0.08], 5))
    parts.append(box([w * 0.22, plinth_h + 2.30, d * 0.5 + 0.24], [1.55, 0.10, 0.44], 7))
    for f in range(1, floors):
        parts.append(box([0, plinth_h + f * fh, 0], [w + 0.20, 0.16, d + 0.20], 10))
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.55, n_x=2 if floors < 3 else 3, n_z=2, add_ac=(f == 1))
        if f == 1:
            add_balcony(parts, w, d, plinth_h + f * fh + 0.08, depth=0.92)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=(floors >= 2), has_chhatri=False)
    return write_recipe(oid, name, "handmade_p5w23", parts, make_variants(PAL_URBAN), ["jaipur", "mohalla", "residential"])


def build_small_kiosk():
    w, d, h = 4.2, 3.8, 3.1
    plinth_h = 0.38
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.28, plinth_h, d + 0.28], 1),
        box([0, plinth_h + h * 0.5, 0], [w, h, d], 0),
        box([0, plinth_h + 1.25, d * 0.5 + 0.05], [2.4, 2.35, 0.10], 2),
        box([0, plinth_h + 2.75, d * 0.5 + 0.14], [w - 0.3, 0.58, 0.14], 4),
        box([0, plinth_h + 2.40, d * 0.5 + 0.65], [w - 0.2, 0.07, 1.15], 3, rot=[15.0, 0, 0]),
        box([0, plinth_h + h + 0.10, 0], [w + 0.36, 0.18, d + 0.36], 7),
        cyl([w * 0.26, plinth_h + h + 0.65, -d * 0.22], 0.42, 0.92, 8, 10),
    ]
    return write_recipe("handmade_p5w23.mohalla.small_kiosk", "Corner Kirana Kiosk", "handmade_p5w23", parts, make_variants(PAL_URBAN), ["jaipur", "kiosk", "shop"])


def build_hotel(floors, oid, name):
    w, d = (11.5, 9.5) if floors == 3 else (13.6, 10.8)
    fh = 3.35
    plinth_h = 0.65
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.54, plinth_h, d + 0.54], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        # Ground lobby entrance + illuminated hotel canopy
        box([0, plinth_h + 1.55, d * 0.5 + 0.06], [4.2, 2.95, 0.12], 5),
        box([-w * 0.33, plinth_h + 1.40, d * 0.5 + 0.06], [2.6, 2.65, 0.12], 2),
        box([w * 0.33, plinth_h + 1.40, d * 0.5 + 0.06], [2.6, 2.65, 0.12], 2),
        box([0, plinth_h + 3.15, d * 0.5 + 0.72], [5.4, 0.26, 1.45], 10),
        box([0, plinth_h + 3.40, d * 0.5 + 1.42], [5.2, 0.55, 0.14], 4),
    ]
    for f in range(1, floors):
        parts.append(box([0, plinth_h + f * fh, 0], [w + 0.28, 0.20, d + 0.28], 10))
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.65, n_x=4, n_z=3, add_ac=(f == 1))
        add_balcony(parts, w, d, plinth_h + f * fh + 0.08)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    # Lit rooftop hotel crown signboard
    parts.append(box([0, y_roof + 1.55, d * 0.5 - 0.15], [w * 0.68, 1.15, 0.22], 4))
    for sx in (-w * 0.28, w * 0.28):
        parts.append(box([sx, y_roof + 0.70, d * 0.5 - 0.15], [0.14, 1.40, 0.14], 9))
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=True)
    return write_recipe(oid, name, "handmade_p5w23", parts, make_variants(PAL_URBAN), ["jaipur", "hotel", "station"])


def build_yard_shed_bay():
    w, d, h = 18.0, 10.5, 6.2
    parts = [
        box([0, 0.22, 0], [w + 0.6, 0.44, d + 0.6], 13),
        # Back brick/plaster enclosure wall + side gable walls
        box([0, 0.44 + h * 0.45, -d * 0.5 + 0.22], [w, h * 0.90, 0.44], 0),
        box([-w * 0.5 + 0.22, 0.44 + h * 0.42, 0], [0.44, h * 0.84, d], 0),
        box([w * 0.5 - 0.22, 0.44 + h * 0.42, 0], [0.44, h * 0.84, d], 0),
        # Corrugated GI pitched roof + clerestory ridge vent
        box([0, h + 0.55, -d * 0.22], [w + 0.8, 0.18, d * 0.56], 12, rot=[10.0, 0, 0]),
        box([0, h + 0.55, d * 0.22], [w + 0.8, 0.18, d * 0.56], 12, rot=[-10.0, 0, 0]),
        box([0, h + 1.15, 0], [w * 0.88, 0.55, 1.8], 12),
        box([0, h + 0.95, 0.92], [w * 0.82, 0.32, 0.08], 5),
        # Heavy front steel girder beam
        box([0, h + 0.10, d * 0.5 - 0.25], [w + 0.4, 0.48, 0.42], 9),
    ]
    # 5 structural steel I-columns + knee braces + interior bay tube lights
    for i in range(5):
        cx = -w * 0.5 + 0.4 + i * ((w - 0.8) / 4)
        parts.append(box([cx, 0.44 + h * 0.5, d * 0.5 - 0.25], [0.36, h, 0.36], 9))
        parts.append(box([cx, 0.70, d * 0.5 - 0.25], [0.62, 0.55, 0.62], 1))
        if i < 4:
            bx = cx + (w - 0.8) / 8
            parts.append(box([bx, h - 0.35, 0.5], [2.6, 0.12, 0.28], 4))
    return write_recipe("handmade_p5w23.rail.yard_shed_bay", "NWR Multi-Bay Steel Yard Shed", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "yard", "shed"])


def build_platform_canopy():
    w, d, h = 16.0, 6.2, 4.8
    parts = [
        box([0, 0.28, 0], [w, 0.56, d], 13),
        # Yellow tactile safety edge strip along platform
        box([0, 0.57, d * 0.5 - 0.35], [w, 0.04, 0.32], 10),
        # Pitched twin-wing GI steel canopy roof
        box([0, h + 0.35, -d * 0.24], [w + 0.6, 0.14, d * 0.54], 12, rot=[9.0, 0, 0]),
        box([0, h + 0.35, d * 0.24], [w + 0.6, 0.14, d * 0.54], 12, rot=[-9.0, 0, 0]),
        # Longitudinal roof truss beam
        box([0, h - 0.10, 0], [w, 0.36, 0.36], 9),
    ]
    for cx in (-w * 0.38, 0.0, w * 0.38):
        parts.append(box([cx, 0.56 + (h - 0.56) * 0.5, 0], [0.32, h - 0.56, 0.32], 9))
        parts.append(box([cx, 0.90, 0], [0.58, 0.68, 0.58], 1))
        # Diagonal roof struts
        parts.append(box([cx, h - 0.55, -1.0], [0.14, 0.14, 2.2], 9, rot=[20.0, 0, 0]))
        parts.append(box([cx, h - 0.55, 1.0], [0.14, 0.14, 2.2], 9, rot=[-20.0, 0, 0]))
    # Twin glowing Indian Railways station boards + platform benches
    for sx in (-4.2, 4.2):
        parts.append(box([sx, h - 0.85, 0.0], [3.6, 0.76, 0.18], 4))
        parts.append(box([sx, 1.02, -0.85], [2.4, 0.12, 0.55], 10))
        parts.append(box([sx, 1.32, -1.10], [2.4, 0.45, 0.10], 10))
    return write_recipe("handmade_p5w23.rail.platform_canopy", "Jaipur Junction Platform Canopy", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "platform", "canopy"])


def build_parcel_godown():
    w, d, h = 15.0, 9.0, 5.2
    plinth_h = 0.85
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.8, plinth_h, d + 1.4], 1),
        box([0, plinth_h + h * 0.5, 0], [w, h, d], 0),
        # 3 loading bay shutters + projecting GI loading canopy
        box([-4.2, plinth_h + 1.55, d * 0.5 + 0.06], [3.0, 3.0, 0.12], 2),
        box([0.0, plinth_h + 1.55, d * 0.5 + 0.06], [3.0, 3.0, 0.12], 2),
        box([4.2, plinth_h + 1.55, d * 0.5 + 0.06], [3.0, 3.0, 0.12], 2),
        box([0, plinth_h + 3.45, d * 0.5 + 1.05], [w + 0.2, 0.14, 2.1], 12, rot=[10.0, 0, 0]),
        box([0, plinth_h + 3.95, d * 0.5 + 0.16], [6.8, 0.68, 0.14], 4),
    ]
    # Clerestory windows along top
    for wx in (-5.0, -1.7, 1.7, 5.0):
        parts.append(box([wx, plinth_h + h - 0.75, d * 0.5 + 0.05], [2.0, 0.55, 0.08], 5))
        parts.append(box([wx, plinth_h + h - 0.75, -d * 0.5 - 0.05], [2.0, 0.55, 0.08], 5))
    add_pilasters_and_cornice(parts, w, d, h, plinth_h)
    return write_recipe("handmade_p5w23.rail.parcel_godown", "NWR Parcel Godown", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "godown", "warehouse"])


def build_school_block():
    w, d, fh, floors = 15.5, 8.6, 3.55, 2
    plinth_h = 0.65
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.50, plinth_h, d + 0.50], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        box([0, plinth_h + fh, 0], [w + 0.30, 0.22, d + 0.30], 10),
        # Central portico entrance
        box([0, plinth_h + 1.65, d * 0.5 + 0.65], [4.2, 3.3, 1.3], 10),
        box([0, plinth_h + 1.35, d * 0.5 + 1.32], [2.4, 2.6, 0.10], 2),
        box([0, plinth_h + 3.40, d * 0.5 + 1.36], [4.4, 0.65, 0.14], 4),
    ]
    for f in range(floors):
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.75, n_x=5, n_z=2, win_w=1.45, win_h=1.45)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    parts.append(box([0, y_roof + 1.35, d * 0.5 - 0.15], [7.8, 0.95, 0.20], 4))
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=True)
    return write_recipe("handmade_p5w23.civic.school_block", "Silver Leaf School Academic Wing", "handmade_p5w23", parts, make_variants(PAL_CIVIC), ["civic", "school"])


def build_office_complex():
    w, d, fh, floors = 13.8, 10.0, 3.45, 3
    plinth_h = 0.65
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.5, plinth_h, d + 0.5], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        box([0, plinth_h + 1.55, d * 0.5 + 0.08], [3.6, 2.95, 0.14], 5),
        box([0, plinth_h + 3.20, d * 0.5 + 0.72], [4.8, 0.24, 1.4], 10),
    ]
    for f in range(floors):
        if f > 0:
            parts.append(box([0, plinth_h + f * fh, 0], [w + 0.28, 0.20, d + 0.28], 10))
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.70, n_x=4, n_z=3, win_w=1.38, win_h=1.42, add_ac=(f == 1))
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    parts.append(box([0, y_roof + 1.30, d * 0.5 - 0.15], [6.4, 0.85, 0.18], 4))
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True, has_chhatri=True)
    return write_recipe("handmade_p5w23.civic.office_complex", "Jacob Road Civic Office Complex", "handmade_p5w23", parts, make_variants(PAL_CIVIC), ["civic", "office"])


def build_railway_quarter():
    w, d, fh, floors = 12.0, 8.2, 3.25, 2
    plinth_h = 0.55
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.40, plinth_h, d + 0.40], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        box([0, plinth_h + fh, 0], [w + 0.24, 0.18, d + 0.24], 10),
    ]
    for f in range(floors):
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.60, n_x=4, n_z=2)
    add_balcony(parts, w, d, plinth_h + fh + 0.08, depth=0.95)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True)
    return write_recipe("handmade_p5w23.civic.railway_quarter", "NWR Railway Staff Quarter", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "quarter", "residential"])


def build_bhankrota_villa():
    w, d, fh, floors = 9.4, 8.4, 3.25, 2
    plinth_h = 0.55
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.44, plinth_h, d + 0.44], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        box([0, plinth_h + fh, 0], [w + 0.24, 0.18, d + 0.24], 10),
        # Porch canopy
        box([0, plinth_h + 1.15, d * 0.5 + 0.05], [1.4, 2.25, 0.10], 2),
        box([0, plinth_h + 2.75, d * 0.5 + 0.90], [3.2, 0.18, 1.80], 7),
        box([-1.4, plinth_h + 1.38, d * 0.5 + 1.65], [0.24, 2.75, 0.24], 10),
        box([1.4, plinth_h + 1.38, d * 0.5 + 1.65], [0.24, 2.75, 0.24], 10),
    ]
    for f in range(floors):
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.60, n_x=3, n_z=2, add_ac=(f == 1))
    add_balcony(parts, w, d, plinth_h + fh + 0.08, depth=1.05)
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    add_rooftop_clutter(parts, w, d, y_roof, has_mumty=True)
    return write_recipe("handmade_p5w23.fringe.bhankrota_villa", "Bhankrota Plotted Villa 2F", "handmade_p5w23", parts, make_variants(PAL_URBAN), ["fringe", "villa"])


def build_farmhouse_shed():
    w, d, h = 10.6, 7.6, 3.6
    plinth_h = 0.45
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.4, plinth_h, d + 0.4], 1),
        box([0, plinth_h + h * 0.5, 0], [w, h, d], 0),
        box([0, plinth_h + h + 0.35, -d * 0.22], [w + 0.6, 0.14, d * 0.56], 12, rot=[9.0, 0, 0]),
        box([0, plinth_h + h + 0.35, d * 0.22], [w + 0.6, 0.14, d * 0.56], 12, rot=[-9.0, 0, 0]),
        box([0, plinth_h + 1.35, d * 0.5 + 0.05], [2.4, 2.6, 0.10], 2),
    ]
    add_windows_row(parts, w, d, plinth_h + 1.85, n_x=3, n_z=2, win_w=1.05, win_h=1.05)
    return write_recipe("handmade_p5w23.fringe.farmhouse_shed", "Bhankrota Farmhouse & Shed", "handmade_p5w23", parts, make_variants(PAL_CIVIC), ["fringe", "farmhouse"])


def build_compound_wall_gate():
    w, h = 11.6, 2.15
    parts = [
        # Left & right plastered boundary wall wings with coping
        box([-3.9, h * 0.5, 0], [3.8, h, 0.36], 0),
        box([3.9, h * 0.5, 0], [3.8, h, 0.36], 0),
        box([-3.9, h + 0.08, 0], [3.9, 0.16, 0.46], 10),
        box([3.9, h + 0.08, 0], [3.9, 0.16, 0.46], 10),
        # 4 sandstone gate/end pillars with pyramid caps & lamp globes
        box([-5.8, 1.30, 0], [0.58, 2.60, 0.58], 10),
        box([-1.85, 1.42, 0], [0.66, 2.84, 0.66], 10),
        box([1.85, 1.42, 0], [0.66, 2.84, 0.66], 10),
        box([5.8, 1.30, 0], [0.58, 2.60, 0.58], 10),
        cyl([-1.85, 3.00, 0], 0.18, 0.30, 4, 8),
        cyl([1.85, 3.00, 0], 0.18, 0.30, 4, 8),
        # Central wrought-iron double gate
        box([0, 1.02, 0], [3.1, 1.95, 0.08], 6),
        box([0, 2.02, 0], [3.1, 0.10, 0.12], 9),
    ]
    return write_recipe("handmade_p5w23.infra.compound_wall_gate", "Jaipur Compound Wall & Gate", "handmade_p5w23", parts, make_variants(PAL_CIVIC), ["wall", "gate", "compound"])


# ===================== 6 BRAND-NEW HERO SHOWSTOPPER RECIPES =====================

def build_junction_concourse():
    """Grand Jaipur Junction South Rajasthani Heritage Concourse Facade (5 arched bays + 3 chhatri domes)."""
    w, d, h = 24.0, 8.4, 8.6
    plinth_h = 0.85
    parts = [
        # Wide Kota-stone platform plinth
        box([0, plinth_h * 0.5, 0], [w + 1.2, plinth_h, d + 1.8], 13),
        # Main Jaipur sandstone/pink concourse block
        box([0, plinth_h + h * 0.5, 0], [w, h, d], 0),
        # White lime horizontal ornamental cornice bands
        box([0, plinth_h + 4.2, 0], [w + 0.36, 0.26, d + 0.36], 11),
        box([0, plinth_h + h - 0.15, 0], [w + 0.52, 0.32, d + 0.52], 11),
        # Central raised clock/pediment tower
        box([0, plinth_h + h + 1.65, d * 0.20], [7.2, 3.3, 4.2], 0),
        box([0, plinth_h + h + 3.40, d * 0.20], [7.6, 0.28, 4.6], 11),
        # Illuminated central station name fascia + glowing clock dial
        box([0, plinth_h + h + 0.95, d * 0.5 + 0.18], [11.5, 1.15, 0.22], 4),
        cyl([0, plinth_h + h + 2.35, d * 0.20 + 2.15], 0.72, 0.18, 4, 12),
    ]
    # 5 tall front Rajput arcade bays (sandstone piers + recessed glowing arch portals)
    for i in range(6):
        px = -w * 0.5 + 0.6 + i * ((w - 1.2) / 5)
        parts.append(box([px, plinth_h + 2.2, d * 0.5 + 0.35], [0.75, 4.4, 0.85], 10))
        if i < 5:
            bx = px + (w - 1.2) / 10
            parts.append(box([bx, plinth_h + 1.95, d * 0.5 + 0.06], [3.2, 3.8, 0.14], 5))
            parts.append(box([bx, plinth_h + 3.95, d * 0.5 + 0.28], [3.6, 0.42, 0.55], 11))
            # Upper level jharokha windows
            parts.append(box([bx, plinth_h + 6.25, d * 0.5 + 0.08], [2.1, 2.2, 0.12], 5))
            parts.append(box([bx, plinth_h + 7.50, d * 0.5 + 0.32], [2.6, 0.16, 0.62], 10))
    # 3 Rooftop Rajasthani Chhatri Domes (center tall + left & right flanking)
    add_chhatri_pavilion(parts, 0.0, plinth_h + h + 3.50, d * 0.20, size=3.4)
    add_chhatri_pavilion(parts, -9.2, plinth_h + h + 0.05, 0.0, size=2.8)
    add_chhatri_pavilion(parts, 9.2, plinth_h + h + 0.05, 0.0, size=2.8)
    return write_recipe("handmade_p5w23.rail.junction_concourse", "Jaipur Junction Heritage Concourse", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "hero", "station", "chhatri"])


def build_fob_truss():
    """Railway Foot-Overbridge Steel Truss Span."""
    w, d, h = 18.0, 3.4, 7.6
    deck_y = 5.0
    parts = [
        # Twin end steel support pier towers
        box([-w * 0.46, deck_y * 0.5, -d * 0.42], [0.45, deck_y, 0.45], 9),
        box([-w * 0.46, deck_y * 0.5, d * 0.42], [0.45, deck_y, 0.45], 9),
        box([w * 0.46, deck_y * 0.5, -d * 0.42], [0.45, deck_y, 0.45], 9),
        box([w * 0.46, deck_y * 0.5, d * 0.42], [0.45, deck_y, 0.45], 9),
        # Concrete pier footings
        box([-w * 0.46, 0.45, 0], [1.1, 0.9, d + 0.4], 1),
        box([w * 0.46, 0.45, 0], [1.1, 0.9, d + 0.4], 1),
        # Walk deck + corrugated canopy roof + interior tube light
        box([0, deck_y, 0], [w, 0.28, d], 13),
        box([0, deck_y + 2.55, 0], [w + 0.6, 0.16, d + 0.7], 12),
        box([0, deck_y + 2.35, 0], [w * 0.75, 0.10, 0.24], 4),
        # Side truss chords + lattice grille
        box([0, deck_y + 1.25, d * 0.5 - 0.06], [w, 2.3, 0.08], 6),
        box([0, deck_y + 1.25, -d * 0.5 + 0.06], [w, 2.3, 0.08], 6),
        box([0, deck_y + 2.40, d * 0.5 - 0.08], [w, 0.22, 0.22], 9),
        box([0, deck_y + 2.40, -d * 0.5 + 0.08], [w, 0.22, 0.22], 9),
    ]
    return write_recipe("handmade_p5w23.rail.fob_truss", "Railway Foot-Overbridge Truss Span", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["rail", "bridge", "truss"])


def build_heritage_palace_hotel():
    """Station Approach Grand 4F Heritage Transit Hotel with Jharokha bays & twin Chhatris."""
    w, d, fh, floors = 15.6, 11.4, 3.45, 4
    plinth_h = 0.72
    h_body = floors * fh
    parts = [
        box([0, plinth_h * 0.5, 0], [w + 0.7, plinth_h, d + 0.7], 1),
        box([0, plinth_h + h_body * 0.5, 0], [w, h_body, d], 0),
        # Grand arched portico lobby
        box([0, plinth_h + 1.80, d * 0.5 + 0.85], [6.4, 3.6, 1.7], 10),
        box([0, plinth_h + 1.60, d * 0.5 + 1.72], [4.2, 3.0, 0.12], 5),
        box([0, plinth_h + 3.85, d * 0.5 + 1.76], [6.6, 0.72, 0.16], 4),
    ]
    for f in range(1, floors):
        parts.append(box([0, plinth_h + f * fh, 0], [w + 0.34, 0.22, d + 0.34], 11))
        add_windows_row(parts, w, d, plinth_h + f * fh + 1.70, n_x=5, n_z=3, add_ac=(f == 1))
        # Twin projecting Rajasthani jharokha bay windows on upper floors
        for jx in (-w * 0.32, w * 0.32):
            parts.append(box([jx, plinth_h + f * fh + 1.65, d * 0.5 + 0.45], [2.4, 2.5, 0.90], 10))
            parts.append(box([jx, plinth_h + f * fh + 1.65, d * 0.5 + 0.92], [1.6, 1.7, 0.08], 5))
            parts.append(box([jx, plinth_h + f * fh + 3.00, d * 0.5 + 0.55], [2.8, 0.16, 1.15], 11))
    y_roof = add_pilasters_and_cornice(parts, w, d, h_body, plinth_h)
    parts.append(box([0, y_roof + 1.65, d * 0.5 - 0.15], [9.4, 1.25, 0.24], 4))
    add_chhatri_pavilion(parts, -5.2, y_roof, 0.0, size=2.8)
    add_chhatri_pavilion(parts, 5.2, y_roof, 0.0, size=2.8)
    return write_recipe("handmade_p5w23.hotel.heritage_palace_4f", "Station Approach Heritage Hotel 4F", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["hotel", "heritage", "hero"])


def build_school_gate_arch():
    """Silver Leaf School Grand Entrance Archway."""
    w, h = 10.2, 5.8
    parts = [
        # Twin massive sandstone gate piers
        box([-4.2, 2.4, 0], [1.4, 4.8, 1.4], 10),
        box([4.2, 2.4, 0], [1.4, 4.8, 1.4], 10),
        # Overhead bridge arch + glowing school name fascia
        box([0, 4.65, 0], [9.8, 1.15, 1.2], 0),
        box([0, 5.32, 0], [10.4, 0.24, 1.5], 11),
        box([0, 4.65, 0.66], [7.6, 0.82, 0.14], 4),
        box([0, 4.65, -0.66], [7.6, 0.82, 0.14], 4),
        # Twin chhatri finials atop piers
        cyl([-4.2, 5.85, 0], 0.55, 0.65, 10, 8),
        cyl([4.2, 5.85, 0], 0.55, 0.65, 10, 8),
        # Open wrought-iron double gates
        box([-2.4, 1.25, 0.8], [1.9, 2.4, 0.10], 6, rot=[0, 34.0, 0]),
        box([2.4, 1.25, 0.8], [1.9, 2.4, 0.10], 6, rot=[0, -34.0, 0]),
    ]
    return write_recipe("handmade_p5w23.civic.school_gate_arch", "Silver Leaf School Entrance Arch", "handmade_p5w23", parts, make_variants(PAL_CIVIC), ["civic", "school", "gate"])


def build_chauraha_pillar():
    """Jaipur Pink-Sandstone Chauraha Heritage Clock Pillar."""
    parts = [
        # 3-tier octagonal Kota & sandstone base
        cyl([0, 0.25, 0], 2.35, 0.50, 13, 8),
        cyl([0, 0.72, 0], 1.85, 0.44, 10, 8),
        # Main pink sandstone shaft
        box([0, 3.05, 0], [2.1, 4.2, 2.1], 0),
        box([0, 5.25, 0], [2.45, 0.24, 2.45], 11),
        # Illuminated 4-sided clock chamber
        box([0, 6.05, 0], [1.85, 1.4, 1.85], 10),
        box([0, 6.05, 0.96], [1.15, 1.15, 0.08], 4),
        box([0, 6.05, -0.96], [1.15, 1.15, 0.08], 4),
        box([0.96, 6.05, 0], [0.08, 1.15, 1.15], 4),
        box([-0.96, 6.05, 0], [0.08, 1.15, 1.15], 4),
    ]
    add_chhatri_pavilion(parts, 0.0, 6.75, 0.0, size=2.1)
    return write_recipe("handmade_p5w23.civic.chauraha_pillar", "Jaipur Chauraha Clock Pillar", "handmade_p5w23", parts, make_variants(PAL_RAIL), ["civic", "landmark", "chauraha"])


def build_covered_bus_stand():
    """JCTSL Jaipur Covered Bus & Auto Stand Shelter."""
    w, d, h = 7.6, 2.8, 3.2
    parts = [
        box([0, 0.14, 0], [w + 0.4, 0.28, d + 0.4], 13),
        box([0, 1.55, -d * 0.5 + 0.14], [w, 2.6, 0.24], 0),
        box([0, 1.85, -d * 0.5 + 0.30], [3.4, 1.1, 0.12], 4),
        box([0, h, 0.15], [w + 0.6, 0.16, d + 0.8], 12, rot=[-5.0, 0, 0]),
        box([-w * 0.44, 1.65, d * 0.35], [0.16, 3.0, 0.16], 9),
        box([w * 0.44, 1.65, d * 0.35], [0.16, 3.0, 0.16], 9),
        # Kota stone waiting bench
        box([0, 0.72, -0.55], [w * 0.76, 0.14, 0.60], 10),
        box([-2.2, 0.44, -0.55], [0.22, 0.48, 0.50], 1),
        box([2.2, 0.44, -0.55], [0.22, 0.48, 0.50], 1),
    ]
    return write_recipe("handmade_p5w23.infra.covered_bus_stand", "JCTSL Covered Bus & Auto Stand", "handmade_p5w23", parts, make_variants(PAL_URBAN), ["infra", "transit", "shelter"])


def main():
    results = [
        build_shophouse(2, "handmade_p5w23.bazaar.shophouse_2f", "Jaipur Bazaar Shophouse 2F"),
        build_shophouse(3, "handmade_p5w23.bazaar.shophouse_3f", "Jaipur Bazaar Shophouse 3F"),
        build_corner_arcade(),
        build_mohalla_house(1, "handmade_p5w23.mohalla.house_1f", "Khatipura Mohalla House 1F"),
        build_mohalla_house(2, "handmade_p5w23.mohalla.house_2f", "Khatipura Mohalla House 2F"),
        build_mohalla_house(3, "handmade_p5w23.mohalla.house_3f", "Khatipura Mohalla House 3F"),
        build_small_kiosk(),
        build_hotel(3, "handmade_p5w23.hotel.station_lodge_3f", "Station Road Lodge 3F"),
        build_hotel(4, "handmade_p5w23.hotel.station_tower_4f", "Station Road Tower Hotel 4F"),
        build_yard_shed_bay(),
        build_platform_canopy(),
        build_parcel_godown(),
        build_school_block(),
        build_office_complex(),
        build_railway_quarter(),
        build_bhankrota_villa(),
        build_farmhouse_shed(),
        build_compound_wall_gate(),
        # 6 Brand-New Hero Showstoppers
        build_junction_concourse(),
        build_fob_truss(),
        build_heritage_palace_hotel(),
        build_school_gate_arch(),
        build_chauraha_pillar(),
        build_covered_bus_stand(),
    ]
    print(f"Generated {len(results)} GTA-6 architectural recipes in {OUT_DIR}:")
    for oid, bbox, nparts in results:
        print(f"  {oid:46s} bbox={bbox} parts={nparts}")


if __name__ == "__main__":
    main()
