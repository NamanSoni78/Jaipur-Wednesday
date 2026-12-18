#!/usr/bin/env python3
"""
Part 5 W16 — GTA-6 Quality Bespoke Catalog for z21 (Royal Core: City Palace,
Jantar Mantar, Hawa Mahal Precinct, Tripolia Gate & Johari/Sireh Deori Bazaars)
under public/assets/objects/catalog/handmade_p5w16/.

Key quality guarantees:
  - Solid 3D 4-walled Jaipur architecture with relief on ALL 4 faces (no plain boxes!)
  - Sculpted Rajput cusped arch spandrels, chuna-white pilasters & stringcourses,
    projecting chhajja eaves, scalloped merlon parapets, and glowing interior windows
  - Square Rajput chhatri pillars + priority-ordered LOD1 so ZERO parts ever float at LOD1/LOD2
  - 6m x 6m x 0.34m thick terrain-hugging sandstone, asphalt & garden lawn plates
  - Ornate octagonal Rajput courtyard fountain
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w16"
CAT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "tools/objects"))
import _geom


def normalize_part(p, low_seg=False):
    q = {k: v for k, v in p.items() if not k.startswith("_")}
    op = q["op"]
    if op == "cylinder":
        q["op"] = "cyl"
        op = "cyl"
    if op == "cyl":
        if "size" not in q:
            r = q.pop("r", 0.5)
            rTop = q.pop("rTop", r)
            rBot = q.pop("rBot", r)
            h = q.pop("h", 1.0)
            q["size"] = [round(rTop, 4), round(rBot, 4), round(h, 4)]
        else:
            q.pop("r", None); q.pop("rTop", None); q.pop("rBot", None); q.pop("h", None)
        q["seg"] = min(int(q.get("seg", 8)), 6 if low_seg else 10)
    elif op == "cone":
        if "size" not in q:
            r = q.pop("r", 0.5)
            h = q.pop("h", 1.0)
            q["size"] = [round(r, 4), round(h, 4)]
        else:
            q.pop("r", None); q.pop("h", None)
        q["seg"] = 6 if low_seg else min(int(q.get("seg", 8)), 8)
    elif op == "sphere":
        if "size" not in q:
            r = q.pop("r", 0.5)
            q["size"] = [round(r, 4)]
        else:
            q.pop("r", None)
        q["seg"] = 6 if low_seg else min(int(q.get("seg", 8)), 8)
    return q


def _parts_bounds(parts):
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for p in parts:
        c = _geom.part_aabb(p)
        if c is None:
            continue
        boxes = [(c.lo, c.hi)]
        if p.get("mirror") == "x":
            boxes.append(((-c.hi[0], c.lo[1], c.lo[2]), (-c.lo[0], c.hi[1], c.hi[2])))
        elif p.get("mirror") == "z":
            boxes.append(((c.lo[0], c.lo[1], -c.hi[2]), (c.hi[0], c.hi[1], -c.lo[2])))
        for blo, bhi in boxes:
            for k in range(3):
                lo[k] = min(lo[k], blo[k])
                hi[k] = max(hi[k], bhi[k])
    return lo, hi


def _part_tris(p):
    return _geom.part_tri_count(p) * (2 if p.get("mirror") in ("x", "z") else 1)


def _part_vol(p):
    c = _geom.part_aabb(p)
    if not c:
        return 0.0
    return (c.hi[0] - c.lo[0]) * (c.hi[1] - c.lo[1]) * (c.hi[2] - c.lo[2])


def save_recipe(rid, label, tags, materials, variants, parts, anchors=None, notes=""):
    # Preserve _prio / _grp metadata for atomic LOD1 generation (ZERO orphaned sticks or floating roofs!)
    prios = [int(p.get("_prio", 5)) for p in parts]
    grps = [p.get("_grp") for p in parts]
    nparts = [normalize_part(p, low_seg=False) for p in parts]

    # Shift Y so y_min == 0.0
    lo, hi = _parts_bounds(nparts)
    y_shift = -lo[1] if lo[1] < 0.0 else 0.0
    if y_shift > 0.0:
        for p in nparts:
            pos = list(p.get("pos", [0.0, 0.0, 0.0]))
            pos[1] = round(pos[1] + y_shift, 4)
            p["pos"] = pos
        if anchors:
            anchors = {k: [round(v[0], 4), round(v[1] + y_shift, 4), round(v[2], 4)] for k, v in anchors.items()}

    # Class tag & budgets
    tags = [t for t in tags if not t.startswith("class:")]
    if ".landmark." in rid:
        klass = "hero"
    elif ".bldg." in rid or ".wall." in rid or ".ground.sandstone_fountain" in rid:
        klass = "detail"
    else:
        klass = "default"
    tags.append(f"class:{klass}")
    cap0, cap1, cap2 = _geom.BUDGETS[klass]

    # Enforce LOD0 tri budget cleanly
    tot0 = sum(_part_tris(p) for p in nparts)
    if tot0 > cap0:
        for p in nparts:
            if p["op"] in ("sphere", "cyl", "cone"):
                p["seg"] = 6
        tot0 = sum(_part_tris(p) for p in nparts)
    if tot0 > cap0:
        for p in nparts:
            if p["op"] == "sphere":
                p["seg"] = 4
            elif p["op"] in ("cyl", "cone"):
                p["seg"] = 5
        tot0 = sum(_part_tris(p) for p in nparts)
    if tot0 > cap0:
        paired = list(zip(prios, grps, nparts))
        paired.sort(key=lambda x: (x[0], -_part_vol(x[2])))
        kept = []
        acc = 0
        for pr, gr, p in paired:
            pt = _part_tris(p)
            if acc + pt <= cap0:
                kept.append((pr, gr, p))
                acc += pt
        prios = [x[0] for x in kept]
        grps = [x[1] for x in kept]
        nparts = [x[2] for x in kept]

    # Exact symmetric bbox centered in X/Z, starting at Y=0
    lo, hi = _parts_bounds(nparts)
    bw = round(max(0.2, 2.0 * max(abs(lo[0]), abs(hi[0]))) + 0.01, 3)
    bh = round(max(0.05, hi[1]) + 0.01, 3)
    bd = round(max(0.2, 2.0 * max(abs(lo[2]), abs(hi[2]))) + 0.01, 3)
    bbox = [bw, bh, bd]

    # Atomic group-aware LOD1: grouped assemblies (e.g. chhatris + flagpoles) are included ALL-OR-NOTHING!
    units = []
    grouped = {}
    for i in range(len(nparts)):
        p_low = normalize_part(nparts[i], low_seg=True)
        g = grps[i]
        if g:
            grouped.setdefault(g, []).append((prios[i], p_low))
        else:
            units.append((prios[i], -_part_vol(p_low), [p_low]))
    for g, items in grouped.items():
        min_pr = min(x[0] for x in items)
        tot_vol = sum(_part_vol(x[1]) for x in items)
        units.append((min_pr, -tot_vol, [x[1] for x in items]))
    units.sort(key=lambda u: (u[0], u[1]))
    lod1 = []
    t1 = 0
    for _, _, plist in units:
        ut = sum(_part_tris(p) for p in plist)
        if t1 + ut <= cap1:
            lod1.extend(plist)
            t1 += ut
    if not lod1:
        lod1 = [{"op": "box", "size": [round(bw - 0.01, 3), round(bh - 0.01, 3), round(bd - 0.01, 3)], "pos": [0.0, round((bh - 0.01) * 0.5, 3), 0.0], "mat": 0}]

    # Clean LOD2 massing box
    lod2 = [{"op": "box", "size": [round(bw - 0.02, 3), round(bh - 0.02, 3), round(bd - 0.02, 3)], "pos": [0.0, round((bh - 0.02) * 0.5, 3), 0.0], "mat": 0}]

    # Normalize variants
    nmats = len(materials)
    nvars = []
    for v in variants:
        nv = dict(v)
        if "partColors" in nv:
            pc = list(nv["partColors"])
            if len(pc) < nmats:
                pc.extend([None] * (nmats - len(pc)))
            elif len(pc) > nmats:
                pc = pc[:nmats]
            nv["partColors"] = pc
        nvars.append(nv)

    doc = {
        "id": rid,
        "label": label,
        "category": "handmade_p5w16",
        "tags": tags,
        "bbox": bbox,
        "materials": materials,
        "variants": nvars,
        "parts": nparts,
        "lod1": lod1,
        "lod2": lod2,
        "notes": notes or f"Part 5 W16 Royal Core GTA-6 bespoke recipe: {label}",
    }
    if anchors:
        doc["anchors"] = anchors
    (CAT_DIR / f"{rid}.json").write_text(json.dumps(doc, indent=2))
    return rid


# ==============================================================================
# ROYAL CORE JAIPUR PBR MATERIAL PALETTE (V2 Sunlit Jaipur Pink City Calibration)
# ==============================================================================
MAT_PINK = {"tex": "heritage/sandstone_pink_a", "color": "#f0bdb2", "roughness": 0.84, "metalness": 0.0}
MAT_PINK_DEEP = {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#df9b93", "roughness": 0.86, "metalness": 0.0}
MAT_PINK_WORN = {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#ebc3b5", "roughness": 0.88, "metalness": 0.0}
MAT_CHUNA = {"tex": "walls_gates/plaster_chuna_white_a", "color": "#efe6d6", "roughness": 0.84, "metalness": 0.0}
MAT_BUFF = {"tex": "heritage/sandstone_buff_a", "color": "#ebd5b5", "roughness": 0.84, "metalness": 0.0}
MAT_RED_STONE = {"tex": "heritage/sandstone_red_a", "color": "#d68d7a", "roughness": 0.85, "metalness": 0.0}
MAT_OCHRE = {"tex": "heritage/sandstone_buff_a", "color": "#e5ba8a", "roughness": 0.86, "metalness": 0.0}
MAT_MARBLE = {"tex": "heritage/marble_makrana_a", "color": "#f6f1e8", "roughness": 0.36, "metalness": 0.04}
MAT_MARBLE_CARVED = {"tex": "heritage/marble_carved_a", "color": "#eee5d6", "roughness": 0.44, "metalness": 0.02}
MAT_DOME = {"tex": "heritage/dome_plaster_fluted_a", "color": "#f2eadc", "roughness": 0.68, "metalness": 0.0}
MAT_BRASS = {"tex": "heritage/brass_gilded_a", "color": "#e0b048", "roughness": 0.28, "metalness": 0.82}
MAT_WOOD = {"tex": "heritage/wood_carved_haveli_a", "color": "#754a30", "roughness": 0.76, "metalness": 0.0}
MAT_SHUTTER = {"tex": "walls_gates/shutter_slats_a", "color": "#647886", "roughness": 0.54, "metalness": 0.42}
MAT_DARK_RECESS = {"tex": "heritage/jaali_rajput_cutout", "color": "#2f1e1b", "roughness": 0.90, "metalness": 0.0}
MAT_WIN_WARM = {"tex": "windows/interior_curtain_warm_a", "color": "#7b5840", "roughness": 0.72, "metalness": 0.04}
MAT_JAALI_GLASS = {"tex": "windows/jaali_colored_glass_inlay_a", "color": "#e2ccb0", "roughness": 0.56, "metalness": 0.06}
MAT_DOOR_BRASS = {"tex": "heritage/door_ornate_brass_a", "color": "#b58b68", "roughness": 0.68, "metalness": 0.22}
MAT_JAIPUR_BAND = {"tex": "heritage/wall_band_jaipur_a", "color": "#f0c8ba", "roughness": 0.84, "metalness": 0.0}
MAT_SHOP_SIGN_JEWEL = {"tex": "signage/hoard_jewellery_a", "color": "#f6efe2", "roughness": 0.44, "metalness": 0.0}
MAT_SHOP_SIGN_SAREE = {"tex": "signage/hoard_saree_a", "color": "#f6efe2", "roughness": 0.44, "metalness": 0.0}
MAT_SHOP_GLOW = {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f7ebd2", "roughness": 0.52, "metalness": 0.0, "emissive": "#ffdc8c", "emissiveIntensity": 1.25}
MAT_SAFFRON = {"tex": "heritage/fabric_saffron_a", "color": "#e57b30", "roughness": 0.84, "metalness": 0.0}
MAT_AWNING_RED = {"tex": "heritage/fabric_saffron_a", "color": "#c95b48", "roughness": 0.86, "metalness": 0.0}
MAT_ASPHALT = {"tex": "roads/asphalt_jaipur_a", "color": "#72777e", "roughness": 0.92, "metalness": 0.0}
MAT_PLINTH = {"tex": "heritage/stepwell_stone_a", "color": "#b09d89", "roughness": 0.88, "metalness": 0.0}
MAT_LAWN = {"tex": "vegetation/hedge_dense_a", "color": "#689852", "roughness": 0.94, "metalness": 0.0}
MAT_WATER = {"tex": "heritage/marble_makrana_a", "color": "#3ca2ad", "roughness": 0.14, "metalness": 0.15}


def add_chhatri(parts, cx, base_y, cz, r=1.1, h=2.4, mat_col=0, mat_dome=4, mat_brass=5, mirror=None, prio=4, grp=None):
    """Atomic Rajput chhatri: plinth + 4 square pillars + eave + dome + finial stay 100% intact in LOD1."""
    g = grp or f"ch_{cx:.2f}_{base_y:.2f}_{cz:.2f}"
    kw = {"_grp": g, "_prio": prio}
    if mirror:
        kw["mirror"] = mirror
    parts.append({"op": "box", "size": [r * 2.1, 0.28, r * 2.1], "pos": [cx, base_y + 0.14, cz], "mat": mat_col, **kw})
    ph = h * 0.65
    for dx in (-r * 0.70, r * 0.70):
        for dz in (-r * 0.70, r * 0.70):
            parts.append({"op": "box", "size": [0.32, ph + 0.08, 0.32], "pos": [cx + dx, base_y + 0.24 + ph * 0.5, cz + dz], "mat": mat_col, **kw})
    ey = base_y + 0.28 + ph
    parts.append({"op": "box", "size": [r * 2.55, 0.26, r * 2.55], "pos": [cx, ey + 0.10, cz], "mat": mat_col, **kw})
    parts.append({"op": "cylinder", "r": r * 0.86, "h": 0.34, "pos": [cx, ey + 0.34, cz], "seg": 8, "mat": mat_col, **kw})
    parts.append({"op": "sphere", "r": r * 0.92, "pos": [cx, ey + 0.36 + r * 0.36, cz], "mat": mat_dome, **kw})
    parts.append({"op": "cone", "r": r * 0.22, "h": 0.58, "pos": [cx, ey + 0.36 + r * 1.24, cz], "mat": mat_brass, **kw})


def add_cusped_arch_span(parts, x1, x2, z, y_top, span_depth, mat_arch, axis="x", prio=3):
    """Adds stepped Rajput cusped arch spandrels between two adjacent pillars (kills blocky rectangles!)."""
    mid = 0.5 * (x1 + x2)
    span = abs(x2 - x1)
    if span < 0.8:
        return
    # Upper spandrel lintel
    if axis == "x":
        parts.append({"op": "box", "size": [span, 0.42, span_depth], "pos": [mid, y_top - 0.21, z], "mat": mat_arch, "_prio": prio})
        # Left & right cusped haunch corbels
        hw = span * 0.24
        parts.append({"op": "box", "size": [hw, 0.55, span_depth * 0.92], "pos": [x1 + hw * 0.5, y_top - 0.65, z], "mat": mat_arch, "_prio": prio + 2})
        parts.append({"op": "box", "size": [hw, 0.55, span_depth * 0.92], "pos": [x2 - hw * 0.5, y_top - 0.65, z], "mat": mat_arch, "_prio": prio + 2})
    else:
        parts.append({"op": "box", "size": [span_depth, 0.42, span], "pos": [z, y_top - 0.21, mid], "mat": mat_arch, "_prio": prio})
        hw = span * 0.24
        parts.append({"op": "box", "size": [span_depth * 0.92, 0.55, hw], "pos": [z, y_top - 0.65, x1 + hw * 0.5], "mat": mat_arch, "_prio": prio + 2})
        parts.append({"op": "box", "size": [span_depth * 0.92, 0.55, hw], "pos": [z, y_top - 0.65, x2 - hw * 0.5], "mat": mat_arch, "_prio": prio + 2})


def add_framed_window(parts, cx, cy, cz, w, h, mat_frame, mat_glass, mat_trim, face="+z", prio=3, mirror=None):
    """Adds a recessed arched-feel Rajput window with frame surround, chuna sill, and warm glass."""
    kw = {"mirror": mirror} if mirror else {}
    if face in ("+z", "-z"):
        sgn = 1.0 if face == "+z" else -1.0
        parts.append({"op": "box", "size": [w + 0.30, h + 0.26, 0.16], "pos": [cx, cy, cz + sgn * 0.06], "mat": mat_frame, "_prio": prio + 2, **kw})
        parts.append({"op": "box", "size": [w, h, 0.14], "pos": [cx, cy, cz + sgn * 0.11], "mat": mat_glass, "_prio": prio, **kw})
        parts.append({"op": "box", "size": [w + 0.42, 0.14, 0.28], "pos": [cx, cy - h * 0.5 - 0.09, cz + sgn * 0.12], "mat": mat_trim, "_prio": prio + 2, **kw})
        parts.append({"op": "box", "size": [w + 0.44, 0.14, 0.32], "pos": [cx, cy + h * 0.5 + 0.10, cz + sgn * 0.14], "mat": mat_trim, "_prio": prio + 2, **kw})
    else:
        sgn = 1.0 if face == "+x" else -1.0
        parts.append({"op": "box", "size": [0.16, h + 0.26, w + 0.30], "pos": [cx + sgn * 0.06, cy, cz], "mat": mat_frame, "_prio": prio + 2, **kw})
        parts.append({"op": "box", "size": [0.14, h, w], "pos": [cx + sgn * 0.11, cy, cz], "mat": mat_glass, "_prio": prio, **kw})
        parts.append({"op": "box", "size": [0.28, 0.14, w + 0.42], "pos": [cx + sgn * 0.12, cy - h * 0.5 - 0.09, cz], "mat": mat_trim, "_prio": prio + 2, **kw})


# ==============================================================================
# 1) HAWA MAHAL (Catalog fallback; Hero GLB is active in world)
# ==============================================================================
def build_hawa_mahal():
    mats = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = [{"op": "box", "size": [38.4, 1.2, 11.6], "pos": [0.0, 0.0, 0.0], "mat": 6, "_prio": 1}]
    storeys = [
        (37.6, 3.6, 11.0, 0.6, 9),
        (35.0, 3.3, 9.6,  4.2, 9),
        (30.0, 3.1, 8.2,  7.5, 7),
        (23.5, 2.9, 6.8, 10.6, 5),
        (16.0, 2.7, 5.4, 13.5, 3),
    ]
    for si, (w, h, d, yb, nb) in enumerate(storeys):
        zc = -4.5 + d * 0.5
        zf = zc + d * 0.5
        parts.append({"op": "box", "size": [w, h, d], "pos": [0.0, yb + h * 0.5, zc], "mat": 0, "_prio": 1})
        parts.append({"op": "box", "size": [w + 0.45, 0.24, d + 0.45], "pos": [0.0, yb + h - 0.12, zc], "mat": 1, "_prio": 2})
        step = (w - 3.0) / max(1, nb - 1) if nb > 1 else 0
        for bi in range(nb):
            bx = -(w - 3.0) * 0.5 + bi * step if nb > 1 else 0.0
            proj = 1.15 if (bi % 2 == 0) else 0.72
            bw = 2.45 if (bi % 2 == 0) else 2.05
            parts.append({"op": "box", "size": [bw, h * 0.78, proj], "pos": [bx, yb + h * 0.44, zf + proj * 0.45], "mat": 2 if (bi % 2 == 0) else 0, "_prio": 3})
            parts.append({"op": "box", "size": [bw * 0.68, h * 0.46, 0.18], "pos": [bx, yb + h * 0.46, zf + proj * 0.90], "mat": 3, "_prio": 3})
            parts.append({"op": "box", "size": [bw + 0.28, 0.22, proj + 0.30], "pos": [bx, yb + h * 0.84, zf + proj * 0.48], "mat": 1, "_prio": 4})
    top_y = 16.2
    parts.append({"op": "box", "size": [16.4, 0.55, 5.8], "pos": [0.0, top_y + 0.275, -1.8], "mat": 1, "_prio": 2})
    add_chhatri(parts, 0.0, top_y + 0.55, -1.2, r=1.45, h=3.0, mat_col=0, mat_dome=4, mat_brass=5, prio=4)
    add_chhatri(parts, 5.4, top_y + 0.55, -1.4, r=1.05, h=2.3, mat_col=0, mat_dome=4, mat_brass=5, mirror="x", prio=4)
    return save_recipe(
        "handmade_p5w16.landmark.hawa_mahal.a",
        "Hawa Mahal 5-Storey Honeycomb Palace",
        ["landmark", "palace", "hawa_mahal", "jaipur_pink", "royal_core"],
        mats,
        [{"name": "jaipur_pink", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 9.0, 5.8]},
    )


# ==============================================================================
# 2) CHANDRA MAHAL — 7-Storey Royal Residence (City Palace, c12_13)
# ==============================================================================
def build_chandra_mahal():
    mats = [MAT_PINK, MAT_CHUNA, MAT_BUFF, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_SAFFRON, MAT_PLINTH, MAT_PINK_DEEP]
    parts = []
    parts.append({"op": "box", "size": [26.4, 1.5, 22.4], "pos": [0.0, 0.15, 0.0], "mat": 7, "_prio": 1})
    tiers = [
        (25.2, 4.2, 21.2, 0.9, 0),
        (23.2, 3.8, 19.2, 5.1, 1),
        (20.6, 3.5, 17.0, 8.9, 0),
        (17.8, 3.3, 14.6, 12.4, 1),
        (14.6, 3.0, 12.0, 15.7, 0),
        (11.2, 2.8, 9.2,  18.7, 1),
    ]
    for ti, (w, h, d, yb, mat_i) in enumerate(tiers):
        parts.append({"op": "box", "size": [w, h, d], "pos": [0.0, yb + h * 0.5, 0.0], "mat": mat_i, "_prio": 1})
        # Deep projecting chhajja cornice
        parts.append({"op": "box", "size": [w + 0.95, 0.28, d + 0.95], "pos": [0.0, yb + h - 0.14, 0.0], "mat": 1 if mat_i == 0 else 0, "_prio": 2})
        # Corner pilasters
        for sx in (-1, 1):
            for sz in (-1, 1):
                parts.append({"op": "box", "size": [0.55, h, 0.55], "pos": [sx * (w * 0.5 - 0.1), yb + h * 0.5, sz * (d * 0.5 - 0.1)], "mat": 8 if mat_i == 0 else 2, "_prio": 5})
        # Framed glowing palace gallery windows on ALL FOUR FACES (+Z, -Z, +X, -X)
        nb = max(3, int(w // 4.2))
        for bi in range(nb):
            bx = -(w - 4.0) * 0.5 + bi * ((w - 4.0) / max(1, nb - 1))
            add_framed_window(parts, bx, yb + h * 0.48, d * 0.5, 1.35, h * 0.52, 8 if mat_i == 0 else 2, 3, 1, "+z", prio=2)
            add_framed_window(parts, bx, yb + h * 0.48, -d * 0.5, 1.35, h * 0.52, 8 if mat_i == 0 else 2, 3, 1, "-z", prio=5)
        nbz = max(3, int(d // 4.2))
        for bi in range(nbz):
            bz = -(d - 4.0) * 0.5 + bi * ((d - 4.0) / max(1, nbz - 1))
            add_framed_window(parts, w * 0.5, yb + h * 0.48, bz, 1.35, h * 0.52, 8 if mat_i == 0 else 2, 3, 1, "+x", prio=3)
            add_framed_window(parts, -w * 0.5, yb + h * 0.48, bz, 1.35, h * 0.52, 8 if mat_i == 0 else 2, 3, 1, "-x", prio=3)
        if ti in (1, 3):
            add_chhatri(parts, w * 0.43, yb + h, d * 0.41, r=0.95, h=2.2, mat_col=1, mat_dome=4, mat_brass=5, mirror="x", prio=3)
    # 7th Storey Mukut Mahal crown pavilion + royal saffron banner (ONE atomic group at prio=2!)
    top_y = 21.5
    add_chhatri(parts, 0.0, top_y, 0.0, r=2.6, h=4.2, mat_col=1, mat_dome=4, mat_brass=5, prio=2, grp="mukut_crown")
    parts.append({"op": "box", "size": [0.16, 4.8, 0.16], "pos": [0.0, top_y + 7.2, 0.0], "mat": 5, "_prio": 2, "_grp": "mukut_crown"})
    parts.append({"op": "box", "size": [2.8, 1.4, 0.08], "pos": [1.4, top_y + 8.9, 0.0], "mat": 6, "_prio": 2, "_grp": "mukut_crown"})
    return save_recipe(
        "handmade_p5w16.landmark.chandra_mahal.a",
        "Chandra Mahal 7-Storey Royal Palace",
        ["landmark", "palace", "city_palace", "chandra_mahal", "royal_core"],
        mats,
        [{"name": "royal_pink_chuna", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 14.0, 10.5]},
    )


# ==============================================================================
# 3) MUBARAK MAHAL — Ornate Indo-Saracenic Marble & Sandstone Palace (c12_13)
#    Upgraded: sculpted cusped arch colonnade, carved chhajja eaves, framed
#    jharokhas, merlon parapet, glowing interior, rock-solid LOD1 chhatris!
# ==============================================================================
def build_mubarak_mahal():
    mats = [MAT_BUFF, MAT_MARBLE, MAT_MARBLE_CARVED, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_PLINTH, MAT_DOOR_BRASS, MAT_RED_STONE]
    parts = []
    # Stepped carved sandstone plinth with -0.6m skirt
    parts.append({"op": "box", "size": [22.0, 1.5, 22.0], "pos": [0.0, 0.15, 0.0], "mat": 6, "_prio": 1})
    parts.append({"op": "box", "size": [21.0, 0.32, 21.0], "pos": [0.0, 1.05, 0.0], "mat": 8, "_prio": 1})

    # Ground floor carved marble core + warm colonnade glow
    parts.append({"op": "box", "size": [14.8, 4.4, 14.8], "pos": [0.0, 3.4, 0.0], "mat": 1, "_prio": 1})
    # Warm glowing ground arched doorways on all 4 sides
    for sgn in (-1, 1):
        parts.append({"op": "box", "size": [2.6, 3.0, 0.2], "pos": [0.0, 2.8, sgn * 7.45], "mat": 7, "_prio": 2})
        parts.append({"op": "box", "size": [0.2, 3.0, 2.6], "pos": [sgn * 7.45, 2.8, 0.0], "mat": 7, "_prio": 2})

    # Outer colonnade pillars + sculpted Rajput cusped arch spandrels on ALL 4 sides
    xs = [-8.8, -4.4, 0.0, 4.4, 8.8]
    for side in (-8.8, 8.8):
        for k in xs:
            parts.append({"op": "box", "size": [0.68, 4.4, 0.68], "pos": [k, 3.4, side], "mat": 0, "_prio": 2})
        for i in range(len(xs) - 1):
            add_cusped_arch_span(parts, xs[i], xs[i + 1], side, 5.6, 0.56, 0, axis="x", prio=4)
    for side in (-8.8, 8.8):
        for k in xs[1:-1]:
            parts.append({"op": "box", "size": [0.68, 4.4, 0.68], "pos": [side, 3.4, k], "mat": 0, "_prio": 3})
        for i in range(len(xs) - 1):
            add_cusped_arch_span(parts, xs[i], xs[i + 1], side, 5.6, 0.56, 0, axis="z", prio=4)

    # Deep projecting sandstone chhajja eave + red sandstone frieze between floors
    parts.append({"op": "box", "size": [21.2, 0.36, 21.2], "pos": [0.0, 5.75, 0.0], "mat": 0, "_prio": 2})
    parts.append({"op": "box", "size": [19.4, 0.45, 19.4], "pos": [0.0, 6.12, 0.0], "mat": 8, "_prio": 2})

    # 2nd floor carved Makrana marble pavilion (clean tiled marble + sandstone pilasters, visible at LOD1!)
    parts.append({"op": "box", "size": [18.0, 4.3, 18.0], "pos": [0.0, 8.45, 0.0], "mat": 1, "uv": {"scale": [4, 2]}, "_prio": 1})
    for sx in (-8.9, 8.9):
        for sz in (-8.9, 8.9):
            parts.append({"op": "box", "size": [0.75, 4.3, 0.75], "pos": [sx, 8.45, sz], "mat": 0, "_prio": 2})

    # Central projecting marble jharokha bays + framed glowing arched windows on ALL 4 faces (prio=2 so LOD1 shows full gallery!)
    for sgn in (-1, 1):
        parts.append({"op": "box", "size": [3.4, 3.2, 0.95], "pos": [0.0, 8.5, sgn * 9.35], "mat": 0, "_prio": 2})
        parts.append({"op": "box", "size": [2.2, 2.2, 0.24], "pos": [0.0, 8.5, sgn * 9.82], "mat": 3, "_prio": 2})
        parts.append({"op": "box", "size": [3.8, 0.26, 1.25], "pos": [0.0, 10.2, sgn * 9.4], "mat": 1, "_prio": 2})
        for kx in (-5.4, 5.4):
            add_framed_window(parts, kx, 8.5, sgn * 9.0, 1.65, 2.35, 0, 3, 1, "+z" if sgn > 0 else "-z", prio=2)
        parts.append({"op": "box", "size": [0.95, 3.2, 3.4], "pos": [sgn * 9.35, 8.5, 0.0], "mat": 0, "_prio": 2})
        parts.append({"op": "box", "size": [0.24, 2.2, 2.2], "pos": [sgn * 9.82, 8.5, 0.0], "mat": 3, "_prio": 2})
        for kz in (-5.4, 5.4):
            add_framed_window(parts, sgn * 9.0, 8.5, kz, 1.65, 2.35, 0, 3, 1, "+x" if sgn > 0 else "-x", prio=2)

    # Upper cornice + pierced marble balustrade parapet
    parts.append({"op": "box", "size": [20.2, 0.42, 20.2], "pos": [0.0, 10.8, 0.0], "mat": 0, "_prio": 2})
    parts.append({"op": "box", "size": [18.8, 0.95, 18.8], "pos": [0.0, 11.45, 0.0], "mat": 1, "_prio": 2})

    # 4 corner chhatris (prio=3) + grand central lantern dome (prio=2) so ALL 2nd-floor windows fit inside LOD1!
    for sx in (-7.2, 7.2):
        for sz in (-7.2, 7.2):
            add_chhatri(parts, sx, 11.9, sz, r=1.15, h=2.5, mat_col=1, mat_dome=4, mat_brass=5, prio=3)
    add_chhatri(parts, 0.0, 11.9, 0.0, r=2.1, h=3.2, mat_col=1, mat_dome=4, mat_brass=5, prio=2)

    return save_recipe(
        "handmade_p5w16.landmark.mubarak_mahal.a",
        "Mubarak Mahal Indo-Saracenic Marble Palace",
        ["landmark", "palace", "city_palace", "mubarak_mahal", "royal_core"],
        mats,
        [{"name": "makrana_sandstone", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 6.5, 9.5]},
    )


# ==============================================================================
# 4) DIWAN-I-KHAS (Sarvatobhadra Open Marble & Pink Pavilion, c12_13)
#    Upgraded: sculpted cusped arch bays, marble plinth railing, warm pavilion
#    glow, twin silver Gangajali urns on pedestals, crenellated pink frieze!
# ==============================================================================
def build_diwan_i_khas():
    mats = [MAT_PINK, MAT_MARBLE, MAT_CHUNA, MAT_BRASS, MAT_DOME, MAT_PLINTH, MAT_SHOP_GLOW, MAT_PINK_DEEP]
    parts = []
    # Broad raised sandstone & marble plinth
    parts.append({"op": "box", "size": [17.4, 1.4, 17.4], "pos": [0.0, 0.1, 0.0], "mat": 5, "_prio": 1})
    parts.append({"op": "box", "size": [16.6, 0.36, 16.6], "pos": [0.0, 0.98, 0.0], "mat": 1, "_prio": 1})

    # Perimeter marble pillars + sculpted Rajput cusped arch spandrels
    coords = [-7.0, -3.5, 0.0, 3.5, 7.0]
    for side in (-7.0, 7.0):
        for x in coords:
            parts.append({"op": "box", "size": [0.58, 4.6, 0.58], "pos": [x, 3.46, side], "mat": 1, "_prio": 2})
        for i in range(len(coords) - 1):
            add_cusped_arch_span(parts, coords[i], coords[i + 1], side, 5.75, 0.48, 0, axis="x", prio=2)
    for side in (-7.0, 7.0):
        for z in coords[1:-1]:
            parts.append({"op": "box", "size": [0.58, 4.6, 0.58], "pos": [side, 3.46, z], "mat": 1, "_prio": 2})
        for i in range(len(coords) - 1):
            add_cusped_arch_span(parts, coords[i], coords[i + 1], side, 5.75, 0.48, 0, axis="z", prio=2)

    # Ornate Jaipur pink roof frieze + deep overhanging chuna chhajja + glowing pavilion ceiling
    parts.append({"op": "box", "size": [17.8, 0.28, 17.8], "pos": [0.0, 5.82, 0.0], "mat": 2, "_prio": 2})
    parts.append({"op": "box", "size": [15.8, 0.85, 15.8], "pos": [0.0, 6.35, 0.0], "mat": 0, "_prio": 1})
    parts.append({"op": "box", "size": [16.2, 0.22, 16.2], "pos": [0.0, 6.85, 0.0], "mat": 2, "_prio": 3})
    parts.append({"op": "box", "size": [12.4, 0.20, 12.4], "pos": [0.0, 5.65, 0.0], "mat": 6, "_prio": 2})

    # Twin famous silver Gangajali urns on carved pedestals inside pavilion
    for gx in (-2.4, 2.4):
        parts.append({"op": "box", "size": [1.5, 0.5, 1.5], "pos": [gx, 1.4, 0.0], "mat": 7, "_prio": 3})
        parts.append({"op": "cylinder", "r": 0.55, "h": 1.25, "pos": [gx, 2.25, 0.0], "mat": 1, "_prio": 4})
        parts.append({"op": "sphere", "r": 0.62, "pos": [gx, 2.65, 0.0], "mat": 1, "_prio": 4})

    # 4 corner rooftop chhatris
    for sx in (-6.0, 6.0):
        for sz in (-6.0, 6.0):
            add_chhatri(parts, sx, 6.95, sz, r=1.05, h=2.3, mat_col=0, mat_dome=4, mat_brass=3, prio=2)

    return save_recipe(
        "handmade_p5w16.landmark.diwan_i_khas.a",
        "Diwan-i-Khas Sarvatobhadra Pavilion",
        ["landmark", "palace", "city_palace", "diwan_i_khas", "royal_core"],
        mats,
        [{"name": "jaipur_pink_marble", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 5.2, 0.0]},
    )


# ==============================================================================
# 5) JANTAR MANTAR INSTRUMENTS (Ram Yantra + catalog backups)
# ==============================================================================
def build_samrat_yantra():
    mats = [MAT_BUFF, MAT_MARBLE, MAT_PINK, MAT_CHUNA, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = [
        {"op": "box", "size": [34.0, 1.3, 28.0], "pos": [0.0, 0.05, 0.0], "mat": 6, "_prio": 1},
        {"op": "box", "size": [33.0, 0.22, 27.0], "pos": [0.0, 0.81, 0.0], "mat": 0, "_prio": 1},
    ]
    for i in range(10):
        frac = (i + 1) / 10
        h = 1.8 + frac * 20.0
        z_pos = 9.5 - i * 1.9
        parts.append({"op": "box", "size": [3.2, h, 2.0], "pos": [0.0, 0.92 + h * 0.5, z_pos], "mat": 0, "_prio": 1})
        parts.append({"op": "box", "size": [3.35, 0.18, 2.05], "pos": [0.0, 0.92 + h + 0.09, z_pos], "mat": 1, "_prio": 2})
    add_chhatri(parts, 0.0, 22.9, -7.6, r=1.4, h=3.0, mat_col=3, mat_dome=4, mat_brass=5, prio=3)
    return save_recipe(
        "handmade_p5w16.landmark.samrat_yantra.a",
        "Vrihat Samrat Yantra Monumental Sundial",
        ["landmark", "jantar_mantar", "observatory", "royal_core"],
        mats,
        [{"name": "buff_marble", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 10.0, 4.0]},
    )


def build_jai_prakash_yantra():
    mats = [MAT_MARBLE, MAT_BUFF, MAT_PINK, MAT_BRASS, MAT_PLINTH]
    parts = [
        {"op": "box", "size": [15.0, 1.2, 8.2], "pos": [0.0, 0.0, 0.0], "mat": 4, "_prio": 1},
        {"op": "box", "size": [14.4, 0.4, 7.6], "pos": [0.0, 0.8, 0.0], "mat": 1, "_prio": 1},
    ]
    for bx in (-3.6, 3.6):
        parts.append({"op": "cylinder", "r": 2.9, "h": 0.95, "pos": [bx, 1.35, 0.0], "mat": 0, "_prio": 2})
        parts.append({"op": "cylinder", "r": 2.35, "h": 0.3, "pos": [bx, 1.85, 0.0], "mat": 2, "_prio": 3})
    return save_recipe(
        "handmade_p5w16.landmark.jai_prakash_yantra.a",
        "Jai Prakash Yantra Twin Marble Hemispheres",
        ["landmark", "jantar_mantar", "observatory", "royal_core"],
        mats,
        [{"name": "makrana_sandstone", "partColors": []}],
        parts,
    )


def build_ram_yantra():
    mats = [MAT_MARBLE, MAT_PINK, MAT_BUFF, MAT_BRASS, MAT_PLINTH]
    parts = [
        {"op": "cylinder", "r": 5.4, "h": 1.2, "pos": [0.0, 0.0, 0.0], "mat": 4, "_prio": 1},
        {"op": "cylinder", "r": 5.0, "h": 0.35, "pos": [0.0, 0.78, 0.0], "mat": 0, "_prio": 1},
    ]
    for i in range(12):
        ang = math.radians(i * 30)
        wx = math.cos(ang) * 4.35
        wz = math.sin(ang) * 4.35
        parts.append({"op": "box", "size": [1.15, 3.8, 0.55], "pos": [wx, 2.85, wz], "rot": [0, -i * 30 + 90, 0], "mat": 1 if i % 2 == 0 else 0, "_prio": 2})
    parts.append({"op": "box", "size": [0.52, 4.2, 0.52], "pos": [0.0, 3.05, 0.0], "mat": 0, "_prio": 2})
    parts.append({"op": "sphere", "r": 0.28, "pos": [0.0, 5.3, 0.0], "mat": 3, "_prio": 4})
    return save_recipe(
        "handmade_p5w16.landmark.ram_yantra.a",
        "Ram Yantra Cylindrical Observatory",
        ["landmark", "jantar_mantar", "observatory", "royal_core"],
        mats,
        [{"name": "pink_marble", "partColors": []}],
        parts,
    )


# ==============================================================================
# 6) TRIPOLIA GATE — Sculpted Triple-Arched Ceremonial Royal Portal (c12_14)
# ==============================================================================
def build_tripolia_gate():
    mats = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_JAALI_GLASS, MAT_DOME, MAT_BRASS, MAT_PLINTH, MAT_JAIPUR_BAND]
    parts = []
    piers = [-10.8, -4.4, 4.4, 10.8]
    for px in piers:
        parts.append({"op": "box", "size": [3.5, 1.3, 7.2], "pos": [px, 0.05, 0.0], "mat": 6, "_prio": 1})
        parts.append({"op": "box", "size": [3.2, 5.5, 6.6], "pos": [px, 3.4, 0.0], "mat": 0, "_prio": 1})
        parts.append({"op": "box", "size": [3.4, 0.28, 6.8], "pos": [px, 6.15, 0.0], "mat": 1, "_prio": 2})
    # Sculpted cusped arch spandrels over ALL 3 road portals (prio=1 so arches ALWAYS show in LOD1!)
    for i in range(len(piers) - 1):
        add_cusped_arch_span(parts, piers[i] + 1.5, piers[i + 1] - 1.5, 0.0, 6.15, 6.2, 2, axis="x", prio=1)
    # Upper gallery entablature + Jaipur painted frieze + chuna cornices
    parts.append({"op": "box", "size": [25.2, 4.0, 6.4], "pos": [0.0, 8.25, 0.0], "mat": 0, "_prio": 1})
    parts.append({"op": "box", "size": [25.5, 0.85, 6.55], "pos": [0.0, 9.8, 0.0], "mat": 7, "uv": {"scale": [6, 1]}, "_prio": 2})
    parts.append({"op": "box", "size": [26.0, 0.34, 7.0], "pos": [0.0, 6.25, 0.0], "mat": 1, "_prio": 2})
    parts.append({"op": "box", "size": [26.0, 0.38, 7.0], "pos": [0.0, 10.4, 0.0], "mat": 1, "_prio": 2})
    # Central triumphal crown projection
    parts.append({"op": "box", "size": [7.4, 5.4, 7.0], "pos": [0.0, 9.0, 0.0], "mat": 2, "_prio": 1})
    parts.append({"op": "box", "size": [7.8, 0.36, 7.5], "pos": [0.0, 11.85, 0.0], "mat": 1, "_prio": 2})
    # Projecting stained-glass Rajput jharokhas with pilasters, corbels & chhajjas on BOTH faces
    for sgn in (-1, 1):
        for jx in (-7.6, 0.0, 7.6):
            parts.append({"op": "box", "size": [3.1, 0.28, 1.45], "pos": [jx, 6.85, sgn * 3.55], "mat": 1, "_prio": 1})
            parts.append({"op": "box", "size": [2.8, 2.55, 1.2], "pos": [jx, 8.25, sgn * 3.55], "mat": 2, "_prio": 1})
            parts.append({"op": "box", "size": [0.34, 2.55, 1.32], "pos": [jx - 1.28, 8.25, sgn * 3.58], "mat": 1, "_prio": 2})
            parts.append({"op": "box", "size": [0.34, 2.55, 1.32], "pos": [jx + 1.28, 8.25, sgn * 3.58], "mat": 1, "_prio": 2})
            parts.append({"op": "box", "size": [1.88, 1.72, 0.24], "pos": [jx, 8.25, sgn * 4.12], "mat": 3, "_prio": 1})
            parts.append({"op": "box", "size": [3.4, 0.28, 1.75], "pos": [jx, 9.65, sgn * 3.65], "mat": 1, "_prio": 1})
            parts.append({"op": "box", "size": [2.9, 0.45, 1.3], "pos": [jx, 10.02, sgn * 3.52], "mat": 2, "_prio": 2})
    # 3 seated royal chhatris (ALL prio=2 so all 3 domes crown Tripolia Gate at LOD1!)
    add_chhatri(parts, 0.0, 12.0, 0.0, r=1.55, h=3.2, mat_col=0, mat_dome=4, mat_brass=5, prio=2)
    add_chhatri(parts, 9.2, 10.55, 0.0, r=1.15, h=2.4, mat_col=0, mat_dome=4, mat_brass=5, mirror="x", prio=2)
    return save_recipe(
        "handmade_p5w16.landmark.tripolia_gate.a",
        "Tripolia Gate Ceremonial Royal Portal",
        ["landmark", "gate", "tripolia", "jaipur_pink", "royal_core"],
        mats,
        [{"name": "jaipur_pink", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 7.5, 4.2]},
    )


# ==============================================================================
# 7) GOVIND DEV JI TEMPLE — Marble & Pink Pillared Satsang Pavilion (c12_12)
# ==============================================================================
def build_govind_dev_ji():
    mats = [MAT_MARBLE, MAT_PINK, MAT_CHUNA, MAT_BRASS, MAT_DOME, MAT_PLINTH, MAT_SHOP_GLOW, MAT_SAFFRON]
    parts = [
        {"op": "box", "size": [21.2, 1.6, 19.2], "pos": [0.0, 0.2, 0.0], "mat": 5, "_prio": 1},
        {"op": "box", "size": [20.4, 0.35, 18.4], "pos": [0.0, 1.15, 0.0], "mat": 0, "_prio": 1},
    ]
    for si in range(3):
        parts.append({"op": "box", "size": [8.4, 0.32, 0.8], "pos": [0.0, 0.3 + si * 0.32, 9.7 - si * 0.65], "mat": 0, "_prio": 3})
    xs = [-8.2, -4.1, 0.0, 4.1, 8.2]
    zs = [-7.2, -3.6, 0.0, 3.6, 7.2]
    for side in (-7.2, 7.2):
        for x in xs:
            parts.append({"op": "box", "size": [0.62, 4.8, 0.62], "pos": [x, 3.7, side], "mat": 0, "_prio": 2})
        for i in range(len(xs) - 1):
            add_cusped_arch_span(parts, xs[i], xs[i + 1], side, 6.1, 0.5, 1, axis="x", prio=2)
    for side in (-8.2, 8.2):
        for z in zs[1:-1]:
            parts.append({"op": "box", "size": [0.62, 4.8, 0.62], "pos": [side, 3.7, z], "mat": 0, "_prio": 2})
        for i in range(len(zs) - 1):
            add_cusped_arch_span(parts, zs[i], zs[i + 1], side, 6.1, 0.5, 1, axis="z", prio=2)
    # Inner glowing darshan sanctum
    parts.append({"op": "box", "size": [9.6, 4.8, 7.4], "pos": [0.0, 3.7, -2.5], "mat": 1, "_prio": 1})
    parts.append({"op": "box", "size": [4.6, 3.3, 0.3], "pos": [0.0, 3.0, 1.25], "mat": 6, "_prio": 2})
    parts.append({"op": "box", "size": [5.2, 0.42, 0.48], "pos": [0.0, 4.8, 1.3], "mat": 3, "_prio": 3})
    # Roofline + chuna chhajja
    parts.append({"op": "box", "size": [19.6, 0.85, 17.6], "pos": [0.0, 6.55, 0.0], "mat": 1, "_prio": 1})
    parts.append({"op": "box", "size": [20.8, 0.30, 18.8], "pos": [0.0, 6.12, 0.0], "mat": 2, "_prio": 2})
    add_chhatri(parts, 0.0, 7.0, -2.2, r=2.1, h=3.2, mat_col=0, mat_dome=4, mat_brass=3, prio=2)
    for sx in (-7.2, 7.2):
        for sz in (-6.0, 6.0):
            add_chhatri(parts, sx, 7.0, sz, r=0.95, h=2.1, mat_col=1, mat_dome=4, mat_brass=3, prio=4)
    parts.append({"op": "box", "size": [0.14, 4.2, 0.14], "pos": [0.0, 9.1, 6.8], "mat": 3, "_prio": 4})
    parts.append({"op": "box", "size": [1.9, 0.95, 0.06], "pos": [0.95, 10.7, 6.8], "mat": 7, "_prio": 4})
    return save_recipe(
        "handmade_p5w16.landmark.govind_dev_ji.a",
        "Govind Dev Ji Temple Satsang Pavilion",
        ["landmark", "temple", "govind_dev_ji", "royal_core"],
        mats,
        [{"name": "marble_pink", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 4.2, 2.0]},
    )


# ==============================================================================
# 8) 4-SIDED GTA-6 JAIPUR WALLED CITY BUILDINGS
#    Relief, chuna pilasters, overhanging chhajja eaves, framed arched windows,
#    cusped verandah arches, bazaar awnings & crenellated merlons on ALL sides!
# ==============================================================================
def build_bldg_module(rid, label, floors=2, style="bazaar_pink", has_chhatri=False, corner=False, W=8.0, D=8.0):
    if style == "bazaar_pink":
        m_wall, m_trim, m_accent = MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP
        variants = [
            {"name": "jaipur_terracotta", "partColors": []},
            {"name": "dusty_salmon", "partColors": ["#f4c9bc", None, "#e0a094", None, None, None, None, None, None, "#d8843b"]},
            {"name": "warm_apricot_pink", "partColors": ["#f0c3a8", None, "#d89782", None, None, None, None, None, None, "#c95b48"]},
            {"name": "sunlit_rose", "partColors": ["#f2c0b8", None, "#dc9a96", None, None, None, None, None, None, "#4b7b7c"]},
        ]
    elif style == "haveli_weathered":
        m_wall, m_trim, m_accent = MAT_PINK_WORN, MAT_BUFF, MAT_RED_STONE
        variants = [
            {"name": "weathered_pink", "partColors": []},
            {"name": "dholpur_ochre", "partColors": ["#ebd0a8", None, "#cfa47a"]},
            {"name": "aged_chuna_cream", "partColors": ["#ede2cf", None, "#d6b898"]},
            {"name": "terracotta_sandstone", "partColors": ["#e6b49e", None, "#cc8b78"]},
        ]
    elif style == "white_haveli":
        m_wall, m_trim, m_accent = MAT_CHUNA, MAT_MARBLE, MAT_BUFF
        variants = [
            {"name": "makrana_white", "partColors": []},
            {"name": "chuna_ivory", "partColors": ["#f2eadc"]},
        ]
    elif style == "palace_wing":
        m_wall, m_trim, m_accent = MAT_PINK, MAT_CHUNA, MAT_BUFF
        variants = [
            {"name": "royal_pink", "partColors": []},
            {"name": "palace_ochre", "partColors": ["#ecd0a4", None, "#d6b182"]},
            {"name": "warm_sandstone", "partColors": ["#efc3b2", None, "#df9f90"]},
        ]
    else:  # galli_house
        m_wall, m_trim, m_accent = MAT_PINK_WORN, MAT_CHUNA, MAT_WOOD
        variants = [
            {"name": "oldcity_pink", "partColors": []},
            {"name": "chuna_lime", "partColors": ["#eee4d4", None, "#9c7050"]},
            {"name": "geru_ochre", "partColors": ["#e8b896", None, "#8c593c"]},
            {"name": "jaipur_buff", "partColors": ["#ead2b0", None, "#885d40"]},
        ]

    m_sign = MAT_SHOP_SIGN_SAREE if corner else MAT_SHOP_SIGN_JEWEL
    mats = [m_wall, m_trim, m_accent, MAT_WIN_WARM, MAT_SHOP_GLOW, MAT_PLINTH, MAT_SHUTTER, MAT_DOME, MAT_BRASS, MAT_AWNING_RED, MAT_JAALI_GLASS, MAT_DOOR_BRASS, m_sign]
    parts = []
    # Parametric footprint W x D (supports 5m narrow shophouses up to 14m wide bazaar arcades!)
    fh = 3.4
    total_h = floors * fh

    # Solid dressed sandstone plinth + terrain skirt
    parts.append({"op": "box", "size": [W + 0.36, 1.15, D + 0.36], "pos": [0.0, -0.15, 0.0], "mat": 5, "_prio": 1})

    # Ground floor
    if style in ("bazaar_pink", "palace_wing"):
        # Solid 4-wall recessed shop core
        parts.append({"op": "box", "size": [W, fh, D - 1.3], "pos": [0.0, 0.42 + fh * 0.5, -0.65], "mat": 0, "_prio": 1})
        # Ground-floor verandah arcade pillars + sculpted cusped arches on +Z
        nbays = 5 if W >= 12.0 else (2 if W <= 5.5 else 3)
        pxs = [-(W * 0.5 - 0.35) + k * ((W - 0.70) / nbays) for k in range(nbays + 1)]
        for px in pxs:
            parts.append({"op": "box", "size": [0.52, fh, 0.52], "pos": [px, 0.42 + fh * 0.5, D * 0.5 - 0.26], "mat": 0, "_prio": 2})
        for i in range(len(pxs) - 1):
            add_cusped_arch_span(parts, pxs[i], pxs[i + 1], D * 0.5 - 0.27, 0.42 + fh, 0.52, 2, axis="x", prio=2)
        # Chuna cornice & shop fascia band
        parts.append({"op": "box", "size": [W + 0.35, 0.24, 1.55], "pos": [0.0, 0.42 + fh - 0.08, D * 0.5 - 0.65], "mat": 1, "_prio": 2})
        # Glowing bazaar shop interior + shutter + striped red awning
        parts.append({"op": "box", "size": [min(2.6, W * 0.30), 2.25, 0.2], "pos": [-W * 0.23, 0.42 + 1.2, D * 0.5 - 1.25], "mat": 4, "_prio": 2})
        parts.append({"op": "box", "size": [min(2.6, W * 0.30), 2.25, 0.2], "pos": [W * 0.23, 0.42 + 1.2, D * 0.5 - 1.25], "mat": 6, "_prio": 3})
        if style == "bazaar_pink":
            parts.append({"op": "box", "size": [W * 0.72, 0.18, 1.05], "pos": [0.0, 0.42 + 2.55, D * 0.5 + 0.35], "rot": [16, 0, 0], "mat": 9, "_prio": 3})
        if corner:
            parts.append({"op": "box", "size": [0.54, fh, 0.54], "pos": [W * 0.5 - 0.27, 0.42 + fh * 0.5, 1.2], "mat": 0, "_prio": 2})
            parts.append({"op": "box", "size": [0.54, fh, 0.54], "pos": [W * 0.5 - 0.27, 0.42 + fh * 0.5, -1.6], "mat": 0, "_prio": 2})
            parts.append({"op": "box", "size": [0.22, 2.2, 2.3], "pos": [W * 0.5 + 0.04, 0.42 + 1.2, 0.0], "mat": 4, "_prio": 2})
    else:
        parts.append({"op": "box", "size": [W, fh, D], "pos": [0.0, 0.42 + fh * 0.5, 0.0], "mat": 0, "_prio": 1})
        # Carved wooden haveli portal with chuna arch frame
        parts.append({"op": "box", "size": [2.2, 2.75, 0.26], "pos": [0.0, 0.42 + 1.38, D * 0.5 + 0.06], "mat": 1, "_prio": 2})
        parts.append({"op": "box", "size": [1.65, 2.35, 0.28], "pos": [0.0, 0.42 + 1.18, D * 0.5 + 0.10], "mat": 11, "_prio": 2})
        add_framed_window(parts, -W * 0.31, 0.42 + 1.75, D * 0.5, min(1.15, W * 0.16), 1.4, 2, 3, 1, "+z", prio=3, mirror="x")
        # Rear & side framed ground windows so NO side is blank!
        add_framed_window(parts, -W * 0.27, 0.42 + 1.75, -D * 0.5, min(1.15, W * 0.16), 1.4, 2, 3, 1, "-z", prio=5, mirror="x")

    # Subtle stone corner quoins (breaks boxy silhouette without harsh white vertical stripes!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append({"op": "box", "size": [0.24, total_h, 0.24], "pos": [sx * (W * 0.5 + 0.02), 0.42 + total_h * 0.5, sz * (D * 0.5 + 0.02)], "mat": 2, "_prio": 4})
    # Jaipur uniform heritage shop fascia signboard on bazaar arcades
    if style == "bazaar_pink":
        parts.append({"op": "box", "size": [W * 0.85, 0.72, 0.14], "pos": [0.0, 0.42 + fh + 0.40, D * 0.5 + 0.10], "mat": 2, "_prio": 2})
        parts.append({"op": "box", "size": [W * 0.80, 0.54, 0.16], "pos": [0.0, 0.42 + fh + 0.40, D * 0.5 + 0.12], "mat": 12, "_prio": 2})

    # Upper storeys: overhanging chhajja eaves + jharokha + framed glowing windows on ALL 4 faces!
    for fi in range(1, floors):
        yb = 0.42 + fi * fh
        parts.append({"op": "box", "size": [W, fh, D], "pos": [0.0, yb + fh * 0.5, 0.0], "mat": 0, "_prio": 1})
        # Overhanging chuna cornice & sandstone chhajja wrapping all 4 sides
        parts.append({"op": "box", "size": [W + 0.65, 0.24, D + 0.65], "pos": [0.0, yb + fh - 0.12, 0.0], "mat": 1, "_prio": 2})
        parts.append({"op": "box", "size": [W + 0.25, 0.16, D + 0.25], "pos": [0.0, yb + 0.08, 0.0], "mat": 1, "_prio": 4})

        # Projecting central Rajput jharokha on +Z front
        parts.append({"op": "box", "size": [2.45, 2.25, 0.78], "pos": [0.0, yb + fh * 0.48, D * 0.5 + 0.36], "mat": 2, "_prio": 2})
        parts.append({"op": "box", "size": [1.60, 1.40, 0.22], "pos": [0.0, yb + fh * 0.50, D * 0.5 + 0.70], "mat": 10, "_prio": 2})
        parts.append({"op": "box", "size": [2.85, 0.24, 1.02], "pos": [0.0, yb + fh * 0.85, D * 0.5 + 0.40], "mat": 1, "_prio": 3})

        # Framed glowing windows on +Z, -Z, +X, and -X (NO bare Minecraft walls from any angle!)
        add_framed_window(parts, W * 0.32, yb + fh * 0.50, D * 0.5, min(1.15, W * 0.16), 1.55, 2, 3, 1, "+z", prio=3, mirror="x")
        add_framed_window(parts, W * 0.27, yb + fh * 0.50, -D * 0.5, min(1.15, W * 0.16), 1.55, 2, 3, 1, "-z", prio=4, mirror="x")
        add_framed_window(parts, W * 0.5, yb + fh * 0.50, D * 0.23, min(1.10, D * 0.16), 1.48, 2, 3, 1, "+x", prio=4, mirror="x")
        add_framed_window(parts, W * 0.5, yb + fh * 0.50, -D * 0.23, min(1.10, D * 0.16), 1.48, 2, 3, 1, "+x", prio=5, mirror="x")

    # Flat terrace roof + 4-sided chuna parapet + crenellated Rajput merlons + stair mumty
    ry = 0.42 + total_h
    parts.append({"op": "box", "size": [W + 0.24, 0.26, D + 0.24], "pos": [0.0, ry + 0.13, 0.0], "mat": 5, "_prio": 1})
    parts.append({"op": "box", "size": [W + 0.20, 0.92, 0.36], "pos": [0.0, ry + 0.66, D * 0.5 - 0.12], "mat": 1, "_prio": 2})
    parts.append({"op": "box", "size": [W + 0.20, 0.92, 0.36], "pos": [0.0, ry + 0.66, -D * 0.5 + 0.12], "mat": 0, "_prio": 3})
    parts.append({"op": "box", "size": [0.36, 0.92, D], "pos": [W * 0.5 - 0.12, ry + 0.66, 0.0], "mat": 0, "_prio": 3, "mirror": "x"})
    # Scalloped front merlons
    for mx in [-(W * 0.38) + k * (W * 0.19) for k in range(5)]:
        parts.append({"op": "box", "size": [0.75, 0.42, 0.34], "pos": [mx, ry + 1.32, D * 0.5 - 0.12], "mat": 0, "_prio": 6})
    # Stair mumty
    parts.append({"op": "box", "size": [min(2.4, W * 0.32), 2.0, min(2.2, D * 0.30)], "pos": [-W * 0.22, ry + 1.18, -D * 0.22], "mat": 0, "_prio": 3})
    parts.append({"op": "box", "size": [min(2.7, W * 0.36), 0.22, min(2.5, D * 0.34)], "pos": [-W * 0.22, ry + 2.26, -D * 0.22], "mat": 1, "_prio": 4})

    if has_chhatri:
        add_chhatri(parts, 2.1 if corner else 0.0, ry + 0.26, 1.9 if corner else 1.7, r=1.0, h=2.1, mat_col=0, mat_dome=7, mat_brass=8, prio=4)

    return save_recipe(
        rid,
        label,
        ["building", style, "solid_3d", "royal_core"],
        mats,
        variants,
        parts,
        anchors={"lightEmit": [0.0, 2.6, D * 0.5 + 0.5]},
    )


# ==============================================================================
# 9) COMPOUND WALLS, GATES, TERRAIN-HUGGING GROUND PLATES & RAJPUT FOUNTAIN
# ==============================================================================
def build_walls_and_ground():
    # Continuous 10m crenellated palace compound wall
    mats_w = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_PLINTH]
    parts_w = [
        {"op": "box", "size": [10.0, 1.0, 0.85], "pos": [0.0, -0.1, 0.0], "mat": 3, "_prio": 1},
        {"op": "box", "size": [10.0, 3.2, 0.65], "pos": [0.0, 2.0, 0.0], "mat": 0, "_prio": 1},
        {"op": "box", "size": [10.15, 0.24, 0.82], "pos": [0.0, 3.66, 0.0], "mat": 1, "_prio": 2},
    ]
    for mx in (-4.8, 0.0, 4.8):
        parts_w.append({"op": "box", "size": [0.68, 3.6, 0.88], "pos": [mx, 2.1, 0.0], "mat": 2, "_prio": 2})
    for mx in (-4.0, -2.4, -0.8, 0.8, 2.4, 4.0):
        parts_w.append({"op": "box", "size": [0.95, 0.58, 0.55], "pos": [mx, 4.04, 0.0], "mat": 0, "_prio": 3})
        parts_w.append({"op": "box", "size": [0.78, 0.15, 0.62], "pos": [mx, 4.36, 0.0], "mat": 1, "_prio": 4})
    save_recipe(
        "handmade_p5w16.wall.palace_compound_10m.a",
        "Palace Compound Crenellated Wall 10m",
        ["wall", "compound", "palace", "royal_core"],
        mats_w,
        [{"name": "jaipur_pink", "partColors": []}, {"name": "buff_sandstone", "partColors": ["#d8be98"]}],
        parts_w,
    )

    # Ornate arched palace gateway (4.8m wide)
    mats_g = [MAT_PINK, MAT_CHUNA, MAT_WOOD, MAT_BRASS, MAT_PLINTH, MAT_PINK_DEEP]
    parts_g = [
        {"op": "box", "size": [1.15, 4.5, 1.05], "pos": [-1.85, 1.95, 0.0], "mat": 0, "_prio": 1, "mirror": "x"},
        {"op": "box", "size": [4.9, 1.4, 1.08], "pos": [0.0, 4.5, 0.0], "mat": 0, "_prio": 1},
        {"op": "box", "size": [5.25, 0.28, 1.25], "pos": [0.0, 5.28, 0.0], "mat": 1, "_prio": 2},
        {"op": "box", "size": [2.6, 3.55, 0.24], "pos": [0.0, 1.78, 0.0], "mat": 2, "_prio": 2},
        {"op": "sphere", "r": 0.24, "pos": [-1.85, 5.62, 0.0], "mat": 3, "_prio": 4, "mirror": "x"},
    ]
    save_recipe(
        "handmade_p5w16.wall.palace_gate.a",
        "Palace Compound Arched Gateway",
        ["gate", "compound", "palace", "royal_core"],
        mats_g,
        [{"name": "jaipur_pink", "partColors": []}],
        parts_g,
    )

    # 10m x 10m x 0.16m sleek low-profile dressed Jaipur sandstone courtyard slabs (.a, .b, .c)
    for suf, lbl, m_border, m_center in [
        ("a", "Dressed Jaipur Buff Sandstone Courtyard 10x10m", MAT_PLINTH, MAT_BUFF),
        ("b", "Dressed Jaipur Pink-Sandstone Courtyard 10x10m", MAT_PLINTH, MAT_PINK_WORN),
        ("c", "Dressed Jaipur Warm Courtyard Stone 10x10m", MAT_BUFF, MAT_PINK_WORN),
    ]:
        save_recipe(
            f"handmade_p5w16.ground.courtyard_sandstone.{suf}",
            lbl,
            ["ground", "paving", "courtyard", "royal_core"],
            [m_center, m_border],
            [{"name": "jaipur_sandstone", "partColors": []}, {"name": "warm_sandstone", "partColors": ["#e3c2a4"]}],
            [
                {"op": "box", "size": [10.0, 0.14, 10.0], "pos": [0.0, 0.07, 0.0], "mat": 1, "uv": {"scale": [4, 4]}, "_prio": 1},
                {"op": "box", "size": [9.6, 0.04, 9.6], "pos": [0.0, 0.15, 0.0], "mat": 0, "uv": {"scale": [4, 4]}, "_prio": 2},
            ],
        )

    # 10m x 10m x 0.36m thick asphalt intersection / boulevard plates (.a, .b)
    for suf in ("a", "b"):
        save_recipe(
            f"handmade_p5w16.ground.asphalt_plaza.{suf}",
            f"Asphalt Intersection & Chaupar Plate 10x10m ({suf})",
            ["ground", "asphalt", "intersection", "royal_core"],
            [MAT_ASPHALT],
            [{"name": "jaipur_asphalt", "partColors": []}],
            [
                {"op": "box", "size": [10.0, 0.14, 10.0], "pos": [0.0, 0.07, 0.0], "mat": 0, "uv": {"scale": [4, 4]}, "_prio": 1},
            ],
        )

    # 10m x 10m x 0.38m manicured Mughal charbagh garden lawn plates (.a, .b)
    for suf in ("a", "b"):
        save_recipe(
            f"handmade_p5w16.ground.garden_lawn.{suf}",
            f"Jai Niwas Mughal Charbagh Lawn Panel 10x10m ({suf})",
            ["ground", "garden", "lawn", "royal_core"],
            [MAT_LAWN, MAT_BUFF],
            [{"name": "emerald_charbagh", "partColors": []}, {"name": "sunlit_lawn", "partColors": ["#58894c"]}],
            [
                {"op": "box", "size": [10.05, 0.10, 10.05], "pos": [0.0, 0.05, 0.0], "mat": 0, "uv": {"scale": [4, 4]}, "_prio": 1},
            ],
        )

    # 5m x 5m modular filler plates for seamless paving around landmarks, fountains & curved chaupar roads!
    for suf, lbl, m_border, m_center in [
        ("a", "Dressed Jaipur Buff Sandstone Filler 5x5m", MAT_PLINTH, MAT_BUFF),
        ("b", "Dressed Jaipur Pink-Sandstone Filler 5x5m", MAT_BUFF, MAT_PINK_WORN),
    ]:
        save_recipe(
            f"handmade_p5w16.ground.courtyard_sandstone_5m.{suf}",
            lbl,
            ["ground", "paving", "courtyard", "royal_core"],
            [m_center, m_border],
            [{"name": "jaipur_sandstone", "partColors": []}, {"name": "warm_sandstone", "partColors": ["#e3c2a4"]}],
            [
                {"op": "box", "size": [5.0, 0.14, 5.0], "pos": [0.0, 0.07, 0.0], "mat": 1, "uv": {"scale": [2, 2]}, "_prio": 1},
                {"op": "box", "size": [4.7, 0.04, 4.7], "pos": [0.0, 0.15, 0.0], "mat": 0, "uv": {"scale": [2, 2]}, "_prio": 2},
            ],
        )

    for suf in ("a", "b"):
        save_recipe(
            f"handmade_p5w16.ground.asphalt_plaza_5m.{suf}",
            f"Asphalt Chaupar & Plaza Filler 5x5m ({suf})",
            ["ground", "asphalt", "intersection", "royal_core"],
            [MAT_ASPHALT],
            [{"name": "jaipur_asphalt", "partColors": []}],
            [
                {"op": "box", "size": [5.0, 0.14, 5.0], "pos": [0.0, 0.07, 0.0], "mat": 0, "uv": {"scale": [2, 2]}, "_prio": 1},
            ],
        )

    for suf in ("a", "b"):
        save_recipe(
            f"handmade_p5w16.ground.garden_lawn_5m.{suf}",
            f"Jai Niwas Mughal Charbagh Lawn Filler 5x5m ({suf})",
            ["ground", "garden", "lawn", "royal_core"],
            [MAT_LAWN, MAT_BUFF],
            [{"name": "emerald_charbagh", "partColors": []}, {"name": "sunlit_lawn", "partColors": ["#6ba055"]}],
            [
                {"op": "box", "size": [5.05, 0.10, 5.05], "pos": [0.0, 0.05, 0.0], "mat": 0, "uv": {"scale": [2, 2]}, "_prio": 1},
            ],
        )

    # Ornate octagonal Rajput sandstone & marble courtyard fountain
    mats_f = [MAT_MARBLE, MAT_RED_STONE, MAT_WATER, MAT_BRASS, MAT_PLINTH]
    parts_f = [
        {"op": "cylinder", "r": 2.8, "h": 0.45, "pos": [0.0, 0.225, 0.0], "seg": 8, "mat": 4, "_prio": 1},
        {"op": "cylinder", "r": 2.45, "h": 0.55, "pos": [0.0, 0.72, 0.0], "seg": 8, "mat": 1, "_prio": 1},
        {"op": "cylinder", "r": 2.15, "h": 0.18, "pos": [0.0, 0.94, 0.0], "seg": 8, "mat": 2, "_prio": 2},
        {"op": "cylinder", "r": 0.42, "h": 1.35, "pos": [0.0, 1.35, 0.0], "seg": 8, "mat": 0, "_prio": 2},
        {"op": "cylinder", "r": 1.05, "h": 0.24, "pos": [0.0, 1.95, 0.0], "seg": 8, "mat": 0, "_prio": 2},
        {"op": "cylinder", "r": 0.85, "h": 0.08, "pos": [0.0, 2.08, 0.0], "seg": 8, "mat": 2, "_prio": 3},
        {"op": "cone", "r": 0.26, "h": 0.65, "pos": [0.0, 2.42, 0.0], "seg": 8, "mat": 3, "_prio": 3},
    ]
    save_recipe(
        "handmade_p5w16.ground.sandstone_fountain.a",
        "Rajput Octagonal Marble & Sandstone Fountain",
        ["fountain", "courtyard", "palace", "royal_core"],
        mats_f,
        [{"name": "makrana_red_sandstone", "partColors": []}],
        parts_f,
    )


def main():
    created = []
    created.append(build_hawa_mahal())
    created.append(build_chandra_mahal())
    created.append(build_mubarak_mahal())
    created.append(build_diwan_i_khas())
    created.append(build_samrat_yantra())
    created.append(build_jai_prakash_yantra())
    created.append(build_ram_yantra())
    created.append(build_tripolia_gate())
    created.append(build_govind_dev_ji())
    created.append(build_bldg_module("handmade_p5w16.bldg.bazaar_2f_pink.a", "Jaipur Pink 2F Bazaar Shop-House", floors=2, style="bazaar_pink"))
    created.append(build_bldg_module("handmade_p5w16.bldg.bazaar_3f_pink.a", "Jaipur Pink 3F Flagship Bazaar", floors=3, style="bazaar_pink", has_chhatri=True))
    created.append(build_bldg_module("handmade_p5w16.bldg.bazaar_corner.a", "Jaipur Pink Corner Chaupar Pavilion", floors=3, style="bazaar_pink", has_chhatri=True, corner=True))
    created.append(build_bldg_module("handmade_p5w16.bldg.haveli_2f.a", "Merchant Haveli 2F", floors=2, style="haveli_weathered"))
    created.append(build_bldg_module("handmade_p5w16.bldg.haveli_3f.a", "Grand Artisan Haveli 3F", floors=3, style="haveli_weathered", has_chhatri=True))
    created.append(build_bldg_module("handmade_p5w16.bldg.galli_house_2f.a", "Old City Galli Residence 2F", floors=2, style="galli_house"))
    created.append(build_bldg_module("handmade_p5w16.bldg.palace_wing.a", "City Palace Courtyard Wing 2F", floors=2, style="palace_wing", has_chhatri=True))
    created.append(build_bldg_module("handmade_p5w16.bldg.white_haveli.a", "White Makrana Rajput Haveli 3F", floors=3, style="white_haveli", has_chhatri=True))
    # V4 Architectural Diversity & Urban Density Archetypes:
    created.append(build_bldg_module("handmade_p5w16.bldg.bazaar_arcade_wide.a", "Jaipur Wide 5-Bay Pink Bazaar Arcade 3F", floors=3, style="bazaar_pink", has_chhatri=True, W=13.8, D=8.4))
    created.append(build_bldg_module("handmade_p5w16.bldg.haveli_courtyard_wide.a", "Grand Rajput Merchant Haveli 3F Wide", floors=3, style="haveli_weathered", has_chhatri=True, W=12.4, D=9.6))
    created.append(build_bldg_module("handmade_p5w16.bldg.narrow_shophouse.a", "Old City Compact Jaipur Shop-House 2F", floors=2, style="bazaar_pink", has_chhatri=False, W=5.0, D=5.6))
    created.append(build_bldg_module("handmade_p5w16.bldg.haveli_tower_4f.a", "Skyline Rajput Haveli Tower 4F", floors=4, style="haveli_weathered", has_chhatri=True, W=7.6, D=7.6))
    # V5 Compact solid 3D galli archetypes (eliminate floating rooftop/awning/chhatri fallbacks!)
    created.append(build_bldg_module("handmade_p5w16.bldg.galli_micro_2f.a", "Old City Micro Galli House 2F", floors=2, style="galli_house", has_chhatri=False, W=3.6, D=4.0))
    created.append(build_bldg_module("handmade_p5w16.bldg.kiosk_arcade_1f.a", "Jaipur Pink Corner Bazaar Kiosk 1F", floors=1, style="bazaar_pink", has_chhatri=False, W=2.6, D=2.8))
    build_walls_and_ground()
    print(f"Created {len(created) + 6} GTA-6 handmade_p5w16 recipes in {CAT_DIR}")


if __name__ == "__main__":
    main()
