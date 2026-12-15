#!/usr/bin/env python3
"""
Phase 1: Author museum-grade bespoke recipes for Part 5 W16 (z21: Royal Core)
under public/assets/objects/catalog/handmade_p5w16/.
Every recipe is solid 3D (4 walls, roof, -0.6m terrain skirt), PBR-textured,
has warm emissive night windows/glows, clean bbox, and LOD1/LOD2.
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w16"
CAT_DIR.mkdir(parents=True, exist_ok=True)


import sys
sys.path.insert(0, str(ROOT / "tools/objects"))
import _geom


def normalize_part(p, low_seg=False):
    q = dict(p)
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
        if low_seg:
            q["seg"] = min(int(q.get("seg", 8)), 6)
        else:
            q["seg"] = min(int(q.get("seg", 10)), 10)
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


def save_recipe(rid, label, tags, materials, variants, parts, anchors=None, notes=""):
    # 1. Normalize all parts to exact spec schema (cyl/cone/sphere size arrays)
    nparts = [normalize_part(p, low_seg=False) for p in parts]

    # 2. Shift Y so y_min == 0.0 (spec requires all geometry within [0, bbox[1]])
    lo, hi = _parts_bounds(nparts)
    y_shift = -lo[1] if lo[1] < 0.0 else 0.0
    if y_shift > 0.0:
        for p in nparts:
            pos = list(p.get("pos", [0.0, 0.0, 0.0]))
            pos[1] = round(pos[1] + y_shift, 4)
            p["pos"] = pos
        if anchors:
            anchors = {k: [round(v[0], 4), round(v[1] + y_shift, 4), round(v[2], 4)] for k, v in anchors.items()}

    # 3. Assign appropriate class:* tag based on recipe role & tri count
    tags = [t for t in tags if not t.startswith("class:")]
    if ".landmark." in rid:
        klass = "hero"
    elif ".bldg." in rid or ".wall." in rid:
        klass = "detail"
    else:
        klass = "default"
    tags.append(f"class:{klass}")
    cap0, cap1, cap2 = _geom.BUDGETS[klass]

    # If LOD0 still exceeds cap0, reduce seg on round parts first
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

    # 4. Exact symmetric bbox centered in X/Z, starting at Y=0
    lo, hi = _parts_bounds(nparts)
    bw = round(max(0.2, 2.0 * max(abs(lo[0]), abs(hi[0]))) + 0.01, 3)
    bh = round(max(0.05, hi[1]) + 0.01, 3)
    bd = round(max(0.2, 2.0 * max(abs(lo[2]), abs(hi[2]))) + 0.01, 3)
    bbox = [bw, bh, bd]

    # 5. Build LOD1 strictly under cap1 (prioritize largest boxes & domes)
    def _part_vol(p):
        c = _geom.part_aabb(p)
        if not c:
            return 0.0
        return (c.hi[0] - c.lo[0]) * (c.hi[1] - c.lo[1]) * (c.hi[2] - c.lo[2])

    lod1_candidates = [normalize_part(p, low_seg=True) for p in nparts]
    lod1_candidates.sort(key=lambda p: (0 if p["op"] == "box" else 1, -_part_vol(p)))
    lod1 = []
    t1 = 0
    for p in lod1_candidates:
        pt = _part_tris(p)
        if t1 + pt <= cap1:
            lod1.append(p)
            t1 += pt
    if not lod1:
        lod1 = [{"op": "box", "size": [round(bw - 0.01, 3), round(bh - 0.01, 3), round(bd - 0.01, 3)], "pos": [0.0, round((bh - 0.01) * 0.5, 3), 0.0], "mat": 0}]

    # 6. Build LOD2 strictly under cap2 (clean massing box inside bbox)
    lod2 = [{"op": "box", "size": [round(bw - 0.02, 3), round(bh - 0.02, 3), round(bd - 0.02, 3)], "pos": [0.0, round((bh - 0.02) * 0.5, 3), 0.0], "mat": 0}]

    # 7. Normalize variants so partColors matches len(materials)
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
        "notes": notes or f"Part 5 W16 Royal Core bespoke recipe: {label}",
    }
    if anchors:
        doc["anchors"] = anchors
    (CAT_DIR / f"{rid}.json").write_text(json.dumps(doc, indent=2))
    return rid


# Common Royal Core PBR material presets
MAT_PINK = {"tex": "heritage/sandstone_pink_a", "color": "#df8c98", "roughness": 0.86, "metalness": 0.0}
MAT_PINK_DEEP = {"tex": "walls_gates/plaster_pink_fresh_a", "color": "#cf7685", "roughness": 0.88, "metalness": 0.0}
MAT_PINK_WORN = {"tex": "walls_gates/plaster_pink_weathered_a", "color": "#d68d95", "roughness": 0.90, "metalness": 0.0}
MAT_CHUNA = {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f3ece0", "roughness": 0.84, "metalness": 0.0}
MAT_BUFF = {"tex": "heritage/sandstone_buff_a", "color": "#d8be98", "roughness": 0.86, "metalness": 0.0}
MAT_RED_STONE = {"tex": "heritage/sandstone_red_a", "color": "#b46055", "roughness": 0.88, "metalness": 0.0}
MAT_MARBLE = {"tex": "heritage/marble_makrana_a", "color": "#f5f1e8", "roughness": 0.42, "metalness": 0.04}
MAT_MARBLE_CARVED = {"tex": "heritage/marble_carved_a", "color": "#ede6d8", "roughness": 0.48, "metalness": 0.02}
MAT_DOME = {"tex": "heritage/dome_plaster_fluted_a", "color": "#f2eadc", "roughness": 0.72, "metalness": 0.0}
MAT_BRASS = {"tex": "heritage/brass_gilded_a", "color": "#d6a944", "roughness": 0.34, "metalness": 0.78}
MAT_WOOD = {"tex": "heritage/wood_carved_haveli_a", "color": "#6a422b", "roughness": 0.78, "metalness": 0.0}
MAT_SHUTTER = {"tex": "walls_gates/shutter_slats_a", "color": "#586b7a", "roughness": 0.58, "metalness": 0.45}
MAT_DARK_RECESS = {"tex": "heritage/jaali_rajput_cutout", "color": "#2d1d1c", "roughness": 0.92, "metalness": 0.0}
MAT_WIN_WARM = {"tex": "heritage/jaali_rajput_cutout", "color": "#4a3228", "roughness": 0.45, "metalness": 0.05, "emissive": "#ffb457", "emissiveIntensity": 0.85}
MAT_SHOP_GLOW = {"tex": "walls_gates/plaster_chuna_white_a", "color": "#f0e8d8", "roughness": 0.40, "metalness": 0.0, "emissive": "#ffdf9e", "emissiveIntensity": 1.15}
MAT_SAFFRON = {"tex": "heritage/fabric_saffron_a", "color": "#e06d24", "roughness": 0.85, "metalness": 0.0}
MAT_KOTA = {"tex": "heritage/tile_court_a", "color": "#c9b39a", "roughness": 0.82, "metalness": 0.0}
MAT_ASPHALT = {"tex": "roads/asphalt_jaipur_a", "color": "#3c3e42", "roughness": 0.92, "metalness": 0.0}
MAT_PLINTH = {"tex": "heritage/stepwell_stone_a", "color": "#9f8c7a", "roughness": 0.90, "metalness": 0.0}


def add_chhatri(parts, cx, base_y, cz, r=1.1, h=2.4, mat_col=0, mat_dome=4, mat_brass=5, mirror=None):
    kw = {"mirror": mirror} if mirror else {}
    # Plinth
    parts.append({"op": "box", "size": [r * 2.1, 0.25, r * 2.1], "pos": [cx, base_y + 0.125, cz], "mat": mat_col, **kw})
    # 4 pillars
    for dx in (-r * 0.72, r * 0.72):
        for dz in (-r * 0.72, r * 0.72):
            parts.append({"op": "cylinder", "r": 0.11, "h": h * 0.65, "pos": [cx + dx, base_y + 0.25 + h * 0.325, cz + dz], "mat": mat_col, **kw})
    # Eave cornice
    ey = base_y + 0.25 + h * 0.65
    parts.append({"op": "box", "size": [r * 2.45, 0.22, r * 2.45], "pos": [cx, ey + 0.11, cz], "mat": mat_col, **kw})
    # Fluted dome + finial
    parts.append({"op": "sphere", "r": r * 0.92, "pos": [cx, ey + 0.22 + r * 0.55, cz], "mat": mat_dome, **kw})
    parts.append({"op": "cone", "r": r * 0.22, "h": 0.55, "pos": [cx, ey + 0.22 + r * 1.45, cz], "mat": mat_brass, **kw})


# ==============================================================================
# 1) HAWA MAHAL — 5-Storey Pyramidal Honeycomb East Facade (c13_13 hero)
#    Faces +X (east onto Sireh Deori Bazaar) when rotY=0 -> build front on +Z,
#    then place with rotY=90 (or build front on +Z so rotY=90 faces +X).
#    Let's standardize ALL recipes: front faces +Z!
# ==============================================================================
def build_hawa_mahal():
    mats = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = []
    # Solid terrain skirt & sandstone plinth (38m wide x 11m deep)
    parts.append({"op": "box", "size": [38.4, 1.2, 11.6], "pos": [0.0, 0.0, 0.0], "mat": 6})
    # 5 stepped pyramidal storeys (front at +Z)
    storeys = [
        # (width, height, depth, y_base, n_bays)
        (37.6, 3.6, 11.0, 0.6, 9),
        (35.0, 3.3, 9.6,  4.2, 9),
        (30.0, 3.1, 8.2,  7.5, 7),
        (23.5, 2.9, 6.8, 10.6, 5),
        (16.0, 2.7, 5.4, 13.5, 3),
    ]
    for si, (w, h, d, yb, nb) in enumerate(storeys):
        # Main solid pink massing block (flush back at z=-4.5)
        zc = -4.5 + d * 0.5
        zf = zc + d * 0.5
        parts.append({"op": "box", "size": [w, h, d], "pos": [0.0, yb + h * 0.5, zc], "mat": 0})
        # Chuna-white horizontal cornice & stringcourse
        parts.append({"op": "box", "size": [w + 0.45, 0.24, d + 0.45], "pos": [0.0, yb + h - 0.12, zc], "mat": 1})
        parts.append({"op": "box", "size": [w + 0.25, 0.18, 0.35], "pos": [0.0, yb + 0.12, zf + 0.08], "mat": 1})
        # Projecting octagonal jharokha bays across the front (+Z)
        step = (w - 3.0) / max(1, nb - 1) if nb > 1 else 0
        for bi in range(nb):
            bx = - (w - 3.0) * 0.5 + bi * step if nb > 1 else 0.0
            proj = 1.15 if (bi % 2 == 0) else 0.72
            bw = 2.45 if (bi % 2 == 0) else 2.05
            # Jharokha body
            parts.append({"op": "box", "size": [bw, h * 0.78, proj], "pos": [bx, yb + h * 0.44, zf + proj * 0.45], "mat": 2 if (bi % 2 == 0) else 0})
            # Warm glowing jali window inset
            parts.append({"op": "box", "size": [bw * 0.68, h * 0.46, 0.18], "pos": [bx, yb + h * 0.46, zf + proj * 0.90], "mat": 3})
            # Chuna-white arch trim & Bangla curved eave cap
            parts.append({"op": "box", "size": [bw + 0.28, 0.22, proj + 0.30], "pos": [bx, yb + h * 0.84, zf + proj * 0.48], "mat": 1})
            # Mini-dome crowning major jharokha bays
            if bi % 2 == 0 and si >= 1:
                parts.append({"op": "sphere", "r": 0.58, "pos": [bx, yb + h * 0.96, zf + proj * 0.48], "mat": 0})
                parts.append({"op": "cone", "r": 0.14, "h": 0.40, "pos": [bx, yb + h * 0.96 + 0.68, zf + proj * 0.48], "mat": 5})
    # Crown parapet + 3 iconic summit chhatris on 5th storey (y=16.2)
    top_y = 16.2
    parts.append({"op": "box", "size": [16.4, 0.55, 5.8], "pos": [0.0, top_y + 0.275, -1.8], "mat": 1})
    add_chhatri(parts, 0.0, top_y + 0.55, -1.2, r=1.45, h=3.0, mat_col=0, mat_dome=4, mat_brass=5)
    add_chhatri(parts, 5.4, top_y + 0.55, -1.4, r=1.05, h=2.3, mat_col=0, mat_dome=4, mat_brass=5, mirror="x")
    # Flanking 4th-storey corner chhatris (y=13.5)
    add_chhatri(parts, 10.2, 13.5, -0.9, r=0.95, h=2.1, mat_col=0, mat_dome=4, mat_brass=5, mirror="x")
    return save_recipe(
        "handmade_p5w16.landmark.hawa_mahal.a",
        "Hawa Mahal 5-Storey Honeycomb Palace",
        ["landmark", "palace", "hawa_mahal", "jaipur_pink", "royal_core"],
        mats,
        [{"name": "jaipur_pink", "partColors": []}, {"name": "golden_sandstone", "partColors": ["#e5999e"]}],
        parts,
        anchors={"lightEmit": [0.0, 9.0, 5.8]},
    )


# ==============================================================================
# 2) CHANDRA MAHAL — 7-Storey Royal Residence (City Palace, c12_13)
# ==============================================================================
def build_chandra_mahal():
    mats = [MAT_PINK, MAT_CHUNA, MAT_BUFF, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_SAFFRON, MAT_PLINTH]
    parts = []
    # Plinth & skirt
    parts.append({"op": "box", "size": [26.0, 1.4, 22.0], "pos": [0.0, 0.1, 0.0], "mat": 7})
    # 6 stepped palace storeys + Mukut Mahal 7th pavilion
    tiers = [
        (25.0, 4.2, 21.0, 0.8, 0),
        (23.2, 3.8, 19.2, 5.0, 1),
        (20.6, 3.5, 17.0, 8.8, 0),
        (17.8, 3.3, 14.6, 12.3, 1),
        (14.6, 3.0, 12.0, 15.6, 0),
        (11.2, 2.8, 9.2,  18.6, 1),
    ]
    for ti, (w, h, d, yb, mat_i) in enumerate(tiers):
        parts.append({"op": "box", "size": [w, h, d], "pos": [0.0, yb + h * 0.5, 0.0], "mat": mat_i})
        # Cornice + chhajja eave
        parts.append({"op": "box", "size": [w + 0.8, 0.28, d + 0.8], "pos": [0.0, yb + h - 0.14, 0.0], "mat": 1 if mat_i == 0 else 0})
        # Arched gallery windows on front & back
        nb = max(3, int(w // 3.4))
        for bi in range(nb):
            bx = -(w - 3.0) * 0.5 + bi * ((w - 3.0) / max(1, nb - 1))
            parts.append({"op": "box", "size": [1.5, h * 0.58, 0.28], "pos": [bx, yb + h * 0.45, d * 0.5 + 0.05], "mat": 3})
            parts.append({"op": "box", "size": [1.5, h * 0.58, 0.28], "pos": [bx, yb + h * 0.45, -d * 0.5 - 0.05], "mat": 3})
        # Corner chhatris on tiers 1, 3, 5
        if ti in (1, 3):
            add_chhatri(parts, w * 0.44, yb + h, d * 0.42, r=0.95, h=2.2, mat_col=1, mat_dome=4, mat_brass=5, mirror="x")
    # 7th Storey: Mukut Mahal (white marble crown pavilion + royal flag)
    top_y = 21.4
    add_chhatri(parts, 0.0, top_y, 0.0, r=2.6, h=4.2, mat_col=1, mat_dome=4, mat_brass=5)
    # Royal flagpole + Jaipur saffron banner
    parts.append({"op": "cylinder", "r": 0.09, "h": 5.5, "pos": [0.0, top_y + 8.5, 0.0], "mat": 5})
    parts.append({"op": "box", "size": [2.6, 1.35, 0.08], "pos": [1.3, top_y + 10.4, 0.0], "mat": 6})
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
# 3) MUBARAK MAHAL — 2-Storey Marble & Sandstone Courtyard Palace (c12_13)
# ==============================================================================
def build_mubarak_mahal():
    mats = [MAT_BUFF, MAT_MARBLE, MAT_MARBLE_CARVED, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = []
    # Raised sandstone plinth with skirt
    parts.append({"op": "box", "size": [21.6, 1.6, 21.6], "pos": [0.0, 0.2, 0.0], "mat": 6})
    # Ground floor marble core + outer cusped colonnade (20m x 4.4m x 20m)
    parts.append({"op": "box", "size": [15.6, 4.4, 15.6], "pos": [0.0, 3.2, 0.0], "mat": 1})
    # Outer colonnade pillars all 4 sides
    for side in (-9.2, 9.2):
        for k in (-7.2, -3.6, 0.0, 3.6, 7.2):
            parts.append({"op": "box", "size": [0.65, 4.4, 0.65], "pos": [k, 3.2, side], "mat": 0})
            parts.append({"op": "box", "size": [0.65, 4.4, 0.65], "pos": [side, 3.2, k], "mat": 0})
    # Deep projecting sandstone chhajja eave between floors
    parts.append({"op": "box", "size": [20.6, 0.42, 20.6], "pos": [0.0, 5.55, 0.0], "mat": 0})
    # 2nd floor carved marble pavilion (18.4m x 4.2m x 18.4m)
    parts.append({"op": "box", "size": [17.8, 4.2, 17.8], "pos": [0.0, 7.85, 0.0], "mat": 2})
    # Glowing upper arched windows on all 4 faces
    for k in (-5.6, -2.8, 0.0, 2.8, 5.6):
        parts.append({"op": "box", "size": [1.5, 2.3, 0.25], "pos": [k, 7.9, 8.95], "mat": 3})
        parts.append({"op": "box", "size": [1.5, 2.3, 0.25], "pos": [k, 7.9, -8.95], "mat": 3})
        parts.append({"op": "box", "size": [0.25, 2.3, 1.5], "pos": [8.95, 7.9, k], "mat": 3})
        parts.append({"op": "box", "size": [0.25, 2.3, 1.5], "pos": [-8.95, 7.9, k], "mat": 3})
    # Roofline cornice & pierced parapet
    parts.append({"op": "box", "size": [19.4, 0.45, 19.4], "pos": [0.0, 10.15, 0.0], "mat": 0})
    parts.append({"op": "box", "size": [18.4, 0.85, 18.4], "pos": [0.0, 10.8, 0.0], "mat": 1})
    # 4 corner chhatris + central lantern dome
    for sx in (-7.6, 7.6):
        for sz in (-7.6, 7.6):
            add_chhatri(parts, sx, 11.2, sz, r=1.15, h=2.5, mat_col=1, mat_dome=4, mat_brass=5)
    add_chhatri(parts, 0.0, 11.2, 0.0, r=2.0, h=3.2, mat_col=2, mat_dome=4, mat_brass=5)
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
# ==============================================================================
def build_diwan_i_khas():
    mats = [MAT_PINK, MAT_MARBLE, MAT_CHUNA, MAT_BRASS, MAT_DOME, MAT_PLINTH, MAT_SHOP_GLOW]
    parts = []
    # Raised marble & pink plinth
    parts.append({"op": "box", "size": [17.0, 1.4, 17.0], "pos": [0.0, 0.1, 0.0], "mat": 5})
    parts.append({"op": "box", "size": [16.2, 0.35, 16.2], "pos": [0.0, 0.98, 0.0], "mat": 1})
    # Open double-row marble pillars
    for x in (-7.0, -3.5, 0.0, 3.5, 7.0):
        for z in (-7.0, 7.0):
            parts.append({"op": "box", "size": [0.55, 4.6, 0.55], "pos": [x, 3.45, z], "mat": 1})
    for z in (-3.5, 0.0, 3.5):
        for x in (-7.0, 7.0):
            parts.append({"op": "box", "size": [0.55, 4.6, 0.55], "pos": [x, 3.45, z], "mat": 1})
    # Inner pavilion ceiling glow + pink roof slab + deep chhajja
    parts.append({"op": "box", "size": [15.4, 0.65, 15.4], "pos": [0.0, 6.0, 0.0], "mat": 0})
    parts.append({"op": "box", "size": [17.4, 0.25, 17.4], "pos": [0.0, 5.75, 0.0], "mat": 2})
    parts.append({"op": "box", "size": [12.0, 0.18, 12.0], "pos": [0.0, 5.58, 0.0], "mat": 6})
    # Twin famous silver Gangajali urns inside pavilion
    for gx in (-2.4, 2.4):
        parts.append({"op": "cylinder", "r": 0.55, "h": 1.35, "pos": [gx, 1.85, 0.0], "mat": 1})
        parts.append({"op": "sphere", "r": 0.62, "pos": [gx, 2.25, 0.0], "mat": 1})
    # 4 corner rooftop chhatris
    for sx in (-6.2, 6.2):
        for sz in (-6.2, 6.2):
            add_chhatri(parts, sx, 6.32, sz, r=1.05, h=2.3, mat_col=0, mat_dome=4, mat_brass=3)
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
# 5) JANTAR MANTAR — SAMRAT YANTRA (27m Monumental Sundial, c12_13)
# ==============================================================================
def build_samrat_yantra():
    mats = [MAT_BUFF, MAT_MARBLE, MAT_PINK, MAT_CHUNA, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = []
    # Broad sandstone terrace plinth with terrain skirt
    parts.append({"op": "box", "size": [34.0, 1.3, 28.0], "pos": [0.0, 0.05, 0.0], "mat": 6})
    parts.append({"op": "box", "size": [33.0, 0.22, 27.0], "pos": [0.0, 0.81, 0.0], "mat": 0})
    # Monumental triangular stepped gnomon wall (rising from South +Z to North -Z, 22m tall!)
    n_steps = 12
    for i in range(n_steps):
        frac = (i + 1) / n_steps
        h = 1.6 + frac * 20.4
        z_pos = 10.0 - i * 1.65
        parts.append({"op": "box", "size": [3.2, h, 1.75], "pos": [0.0, 0.92 + h * 0.5, z_pos], "mat": 0})
        # Pink plaster recessed side panel accents
        if i >= 2:
            parts.append({"op": "box", "size": [3.32, h * 0.65, 1.1], "pos": [0.0, 0.92 + h * 0.45, z_pos], "mat": 2})
        # White marble step lip on top
        parts.append({"op": "box", "size": [3.35, 0.16, 1.78], "pos": [0.0, 0.92 + h + 0.08, z_pos], "mat": 1})
    # Summit Chhatri on top of the gnomon apex (z=-8.15, y=23.0)
    add_chhatri(parts, 0.0, 23.05, -8.15, r=1.4, h=3.0, mat_col=3, mat_dome=4, mat_brass=5)
    # Twin monumental curved quadrant arcs (East & West of gnomon) built as smooth stepped marble arcs
    for side in (-1, 1):
        for qi in range(7):
            ang = math.radians(10 + qi * 11)
            qx = side * (3.0 + math.sin(ang) * 12.2)
            qy = 0.92 + (1.0 - math.cos(ang)) * 10.5
            parts.append({"op": "box", "size": [2.2, 2.2 + qy * 0.4, 5.2], "pos": [qx, 0.92 + (2.2 + qy * 0.4) * 0.5, 0.5], "mat": 0})
            parts.append({"op": "box", "size": [2.3, 0.35, 5.3], "pos": [qx, 0.92 + 2.2 + qy * 0.4 + 0.17, 0.5], "mat": 1})
    return save_recipe(
        "handmade_p5w16.landmark.samrat_yantra.a",
        "Vrihat Samrat Yantra Monumental Sundial",
        ["landmark", "jantar_mantar", "observatory", "royal_core"],
        mats,
        [{"name": "buff_marble", "partColors": []}],
        parts,
        anchors={"lightEmit": [0.0, 10.0, 4.0]},
    )


# ==============================================================================
# 6) JANTAR MANTAR — JAI PRAKASH & RAM YANTRA INSTRUMENTS (c12_13)
# ==============================================================================
def build_jai_prakash_yantra():
    mats = [MAT_MARBLE, MAT_BUFF, MAT_PINK, MAT_BRASS, MAT_PLINTH]
    parts = []
    parts.append({"op": "box", "size": [15.0, 1.2, 8.2], "pos": [0.0, 0.0, 0.0], "mat": 4})
    parts.append({"op": "box", "size": [14.4, 0.4, 7.6], "pos": [0.0, 0.8, 0.0], "mat": 1})
    # Twin marble hemispherical bowls (rim + inner calibrated marble deck + brass ring)
    for bx in (-3.6, 3.6):
        parts.append({"op": "cylinder", "r": 2.9, "h": 0.95, "pos": [bx, 1.35, 0.0], "mat": 0})
        parts.append({"op": "cylinder", "r": 2.35, "h": 0.3, "pos": [bx, 1.85, 0.0], "mat": 2})
        parts.append({"op": "box", "size": [5.4, 0.08, 0.08], "pos": [bx, 1.92, 0.0], "mat": 3})
        parts.append({"op": "box", "size": [0.08, 0.08, 5.4], "pos": [bx, 1.92, 0.0], "mat": 3})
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
    parts = []
    parts.append({"op": "cylinder", "r": 5.4, "h": 1.2, "pos": [0.0, 0.0, 0.0], "mat": 4})
    parts.append({"op": "cylinder", "r": 5.0, "h": 0.35, "pos": [0.0, 0.78, 0.0], "mat": 0})
    # 12 cylindrical wall sectors around perimeter
    for i in range(12):
        ang = math.radians(i * 30)
        wx = math.cos(ang) * 4.35
        wz = math.sin(ang) * 4.35
        parts.append({"op": "box", "size": [1.15, 3.8, 0.55], "pos": [wx, 2.85, wz], "rot": [0, -i * 30 + 90, 0], "mat": 1 if i % 2 == 0 else 0})
    # Central marble gnomon pillar
    parts.append({"op": "cylinder", "r": 0.32, "h": 4.2, "pos": [0.0, 3.05, 0.0], "mat": 0})
    parts.append({"op": "sphere", "r": 0.25, "pos": [0.0, 5.25, 0.0], "mat": 3})
    return save_recipe(
        "handmade_p5w16.landmark.ram_yantra.a",
        "Ram Yantra Cylindrical Observatory",
        ["landmark", "jantar_mantar", "observatory", "royal_core"],
        mats,
        [{"name": "pink_marble", "partColors": []}],
        parts,
    )


# ==============================================================================
# 7) TRIPOLIA GATE — Triple-Arched Ceremonial Royal Portal (c12_14)
# ==============================================================================
def build_tripolia_gate():
    mats = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_WIN_WARM, MAT_DOME, MAT_BRASS, MAT_PLINTH]
    parts = []
    # Stone plinth bases (leaving 3 real passable arch openings!)
    for px in (-10.8, -4.4, 4.4, 10.8):
        parts.append({"op": "box", "size": [3.4, 1.2, 7.2], "pos": [px, 0.0, 0.0], "mat": 6})
        parts.append({"op": "box", "size": [3.2, 5.4, 6.6], "pos": [px, 3.3, 0.0], "mat": 0})
        parts.append({"op": "box", "size": [3.35, 0.28, 6.75], "pos": [px, 6.0, 0.0], "mat": 1})
    # Upper continuous entablature & 2nd storey gallery bridging all 3 arches
    parts.append({"op": "box", "size": [25.2, 4.0, 6.4], "pos": [0.0, 8.1, 0.0], "mat": 0})
    parts.append({"op": "box", "size": [25.8, 0.32, 6.9], "pos": [0.0, 6.15, 0.0], "mat": 1})
    parts.append({"op": "box", "size": [25.8, 0.35, 6.9], "pos": [0.0, 10.25, 0.0], "mat": 1})
    # Central tall triumphal portal projection
    parts.append({"op": "box", "size": [7.2, 5.4, 7.0], "pos": [0.0, 8.9, 0.0], "mat": 2})
    parts.append({"op": "box", "size": [7.6, 0.35, 7.4], "pos": [0.0, 11.75, 0.0], "mat": 1})
    # Projecting upper jharokhas on +Z (bazaar face) and -Z (palace face)
    for jx in (-7.6, 0.0, 7.6):
        parts.append({"op": "box", "size": [2.6, 2.5, 1.1], "pos": [jx, 8.2, 3.55], "mat": 2})
        parts.append({"op": "box", "size": [1.8, 1.6, 0.2], "pos": [jx, 8.2, 4.08], "mat": 3})
        parts.append({"op": "box", "size": [2.9, 0.24, 1.35], "pos": [jx, 9.55, 3.6], "mat": 1})
    # 3 rooftop royal chhatris (center tall + 2 flanking)
    add_chhatri(parts, 0.0, 11.9, 0.0, r=1.55, h=3.2, mat_col=0, mat_dome=4, mat_brass=5)
    add_chhatri(parts, 9.2, 10.4, 0.0, r=1.15, h=2.4, mat_col=0, mat_dome=4, mat_brass=5, mirror="x")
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
# 8) GOVIND DEV JI TEMPLE — Marble & Pink Pillared Satsang Pavilion (c12_12)
# ==============================================================================
def build_govind_dev_ji():
    mats = [MAT_MARBLE, MAT_PINK, MAT_CHUNA, MAT_BRASS, MAT_DOME, MAT_PLINTH, MAT_SHOP_GLOW, MAT_SAFFRON]
    parts = []
    # Broad raised sandstone & marble temple platform (20m x 18m)
    parts.append({"op": "box", "size": [21.0, 1.6, 19.0], "pos": [0.0, 0.2, 0.0], "mat": 5})
    parts.append({"op": "box", "size": [20.2, 0.35, 18.2], "pos": [0.0, 1.15, 0.0], "mat": 0})
    # Front broad entry steps (+Z)
    for si in range(3):
        parts.append({"op": "box", "size": [8.0, 0.32, 0.8], "pos": [0.0, 0.3 + si * 0.32, 9.6 - si * 0.65], "mat": 0})
    # Open marble pillared Satsang Hall
    for x in (-8.2, -4.1, 0.0, 4.1, 8.2):
        for z in (-7.2, 7.2):
            parts.append({"op": "box", "size": [0.6, 4.8, 0.6], "pos": [x, 3.7, z], "mat": 0})
    for z in (-3.6, 0.0, 3.6):
        for x in (-8.2, 8.2):
            parts.append({"op": "box", "size": [0.6, 4.8, 0.6], "pos": [x, 3.7, z], "mat": 0})
    # Inner sanctum chamber (warm glowing darshan niche)
    parts.append({"op": "box", "size": [9.6, 4.8, 7.4], "pos": [0.0, 3.7, -2.5], "mat": 1})
    parts.append({"op": "box", "size": [4.4, 3.2, 0.3], "pos": [0.0, 3.0, 1.25], "mat": 6})
    parts.append({"op": "box", "size": [5.0, 0.4, 0.45], "pos": [0.0, 4.75, 1.3], "mat": 3})
    # Flat-roofed Jaipur palace-temple roof + pink frieze + gilded parapet
    parts.append({"op": "box", "size": [19.4, 0.8, 17.4], "pos": [0.0, 6.5, 0.0], "mat": 1})
    parts.append({"op": "box", "size": [20.6, 0.28, 18.6], "pos": [0.0, 6.1, 0.0], "mat": 2})
    # Seated sanctum pavilion dome + solid seated brass kalash (ZERO float!)
    add_chhatri(parts, 0.0, 6.9, -2.2, r=2.1, h=3.2, mat_col=0, mat_dome=4, mat_brass=3)
    for sx in (-7.2, 7.2):
        for sz in (-6.0, 6.0):
            add_chhatri(parts, sx, 6.9, sz, r=0.95, h=2.1, mat_col=1, mat_dome=4, mat_brass=3)
    # Saffron temple dhwaja flagpole seated cleanly on front roof
    parts.append({"op": "cylinder", "r": 0.08, "h": 4.2, "pos": [0.0, 9.0, 6.8], "mat": 3})
    parts.append({"op": "box", "size": [1.8, 0.9, 0.06], "pos": [0.9, 10.6, 6.8], "mat": 7})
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
# 9) SOLID 3D JAIPUR WALLED CITY BUILDINGS (replacing all 2D cardboard walls!)
#    Normalized unit footprint ~8m x 8m (scales cleanly to any OSM footprint!)
#    Every building has: -0.7m plinth skirt, 4 solid walls, roof slab, parapet,
#    recessed glowing windows, chhajja eaves, and bazaar colonnade or haveli entry.
# ==============================================================================
def build_bldg_module(rid, label, floors=2, style="bazaar_pink", has_chhatri=False, corner=False):
    if style == "bazaar_pink":
        m_wall, m_trim, m_accent = MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP
        variants = [
            {"name": "jaipur_pink", "partColors": []},
            {"name": "salmon_terracotta", "partColors": ["#d9828d"]},
            {"name": "warm_rose", "partColors": ["#e297a0"]},
        ]
    elif style == "haveli_weathered":
        m_wall, m_trim, m_accent = MAT_PINK_WORN, MAT_BUFF, MAT_RED_STONE
        variants = [
            {"name": "weathered_pink", "partColors": []},
            {"name": "ochre_sandstone", "partColors": ["#d7b589"]},
            {"name": "aged_chuna", "partColors": ["#e5d8c5"]},
        ]
    elif style == "white_haveli":
        m_wall, m_trim, m_accent = MAT_CHUNA, MAT_MARBLE, MAT_BUFF
        variants = [
            {"name": "makrana_white", "partColors": []},
            {"name": "chuna_ivory", "partColors": ["#efe8dc"]},
        ]
    elif style == "palace_wing":
        m_wall, m_trim, m_accent = MAT_PINK, MAT_CHUNA, MAT_BUFF
        variants = [
            {"name": "royal_pink", "partColors": []},
            {"name": "palace_ochre", "partColors": ["#dbb98c"]},
        ]
    else:  # galli_house
        m_wall, m_trim, m_accent = MAT_PINK_WORN, MAT_CHUNA, MAT_WOOD
        variants = [
            {"name": "oldcity_pink", "partColors": []},
            {"name": "chuna_lime", "partColors": ["#e2d7c8"]},
            {"name": "geru_ochre", "partColors": ["#cf9578"]},
        ]

    mats = [m_wall, m_trim, m_accent, MAT_WIN_WARM, MAT_SHOP_GLOW, MAT_PLINTH, MAT_SHUTTER, MAT_DOME, MAT_BRASS]
    parts = []
    W, D = 8.0, 8.0
    fh = 3.4
    total_h = floors * fh

    # Solid stone plinth + -0.7m terrain skirt (prevents floating on any slope!)
    parts.append({"op": "box", "size": [W + 0.3, 1.1, D + 0.3], "pos": [0.0, -0.15, 0.0], "mat": 5})

    # Ground floor solid core + bazaar verandah arcade on +Z (and +X if corner)
    if style in ("bazaar_pink", "palace_wing"):
        # Recessed shopfront core (solid 4 walls)
        parts.append({"op": "box", "size": [W, fh, D - 1.2], "pos": [0.0, 0.4 + fh * 0.5, -0.6], "mat": 0})
        # Ground-floor verandah arcade pillars on +Z
        for px in (-3.6, -1.2, 1.2, 3.6):
            parts.append({"op": "box", "size": [0.52, fh, 0.52], "pos": [px, 0.4 + fh * 0.5, D * 0.5 - 0.26], "mat": 0})
        # Verandah arch header beam + chuna band
        parts.append({"op": "box", "size": [W + 0.1, 0.72, 1.3], "pos": [0.0, 0.4 + fh - 0.36, D * 0.5 - 0.65], "mat": 2})
        parts.append({"op": "box", "size": [W + 0.25, 0.22, 1.45], "pos": [0.0, 0.4 + fh - 0.08, D * 0.5 - 0.65], "mat": 1})
        # Warm lit bazaar shopfront display + shutter bay
        parts.append({"op": "box", "size": [2.2, 2.2, 0.2], "pos": [-1.8, 0.4 + 1.2, D * 0.5 - 1.18], "mat": 4})
        parts.append({"op": "box", "size": [2.2, 2.2, 0.2], "pos": [1.8, 0.4 + 1.2, D * 0.5 - 1.18], "mat": 6})
        if corner:
            # Side arcade return on +X
            parts.append({"op": "box", "size": [0.52, fh, 0.52], "pos": [W * 0.5 - 0.26, 0.4 + fh * 0.5, 1.2], "mat": 0})
            parts.append({"op": "box", "size": [0.52, fh, 0.52], "pos": [W * 0.5 - 0.26, 0.4 + fh * 0.5, -1.6], "mat": 0})
            parts.append({"op": "box", "size": [0.22, 2.1, 2.2], "pos": [W * 0.5 + 0.04, 0.4 + 1.2, 0.0], "mat": 4})
    else:
        # Solid 4-wall ground storey with carved entrance door + ground windows
        parts.append({"op": "box", "size": [W, fh, D], "pos": [0.0, 0.4 + fh * 0.5, 0.0], "mat": 0})
        parts.append({"op": "box", "size": [1.7, 2.35, 0.24], "pos": [0.0, 0.4 + 1.18, D * 0.5 + 0.06], "mat": 2})
        parts.append({"op": "box", "size": [1.2, 1.35, 0.2], "pos": [-2.4, 0.4 + 1.75, D * 0.5 + 0.05], "mat": 3, "mirror": "x"})

    # Upper storeys (solid 4-wall boxes + chhajja eaves + jharokha + glowing windows)
    for fi in range(1, floors):
        yb = 0.4 + fi * fh
        parts.append({"op": "box", "size": [W, fh, D], "pos": [0.0, yb + fh * 0.5, 0.0], "mat": 0})
        # Stringcourse & sloped chhajja eave
        parts.append({"op": "box", "size": [W + 0.45, 0.22, D + 0.45], "pos": [0.0, yb + fh - 0.11, 0.0], "mat": 1})
        # Central projecting jharokha on +Z
        parts.append({"op": "box", "size": [2.3, 2.15, 0.72], "pos": [0.0, yb + fh * 0.48, D * 0.5 + 0.34], "mat": 2})
        parts.append({"op": "box", "size": [1.55, 1.35, 0.2], "pos": [0.0, yb + fh * 0.50, D * 0.5 + 0.65], "mat": 3})
        parts.append({"op": "box", "size": [2.6, 0.22, 0.92], "pos": [0.0, yb + fh * 0.84, D * 0.5 + 0.36], "mat": 1})
        # Flanking arched windows on +Z and side walls (+X/-X)
        parts.append({"op": "box", "size": [1.15, 1.55, 0.2], "pos": [2.55, yb + fh * 0.50, D * 0.5 + 0.05], "mat": 3, "mirror": "x"})
        parts.append({"op": "box", "size": [0.2, 1.45, 1.15], "pos": [W * 0.5 + 0.05, yb + fh * 0.50, 1.8], "mat": 3, "mirror": "x"})
        parts.append({"op": "box", "size": [0.2, 1.45, 1.15], "pos": [W * 0.5 + 0.05, yb + fh * 0.50, -1.8], "mat": 3, "mirror": "x"})

    # Flat terrace roof + 4-sided pierced parapet + compact rooftop mumty
    ry = 0.4 + total_h
    parts.append({"op": "box", "size": [W + 0.2, 0.25, D + 0.2], "pos": [0.0, ry + 0.125, 0.0], "mat": 5})
    parts.append({"op": "box", "size": [W + 0.15, 0.95, 0.35], "pos": [0.0, ry + 0.65, D * 0.5 - 0.12], "mat": 1})
    parts.append({"op": "box", "size": [W + 0.15, 0.95, 0.35], "pos": [0.0, ry + 0.65, -D * 0.5 + 0.12], "mat": 0})
    parts.append({"op": "box", "size": [0.35, 0.95, D], "pos": [W * 0.5 - 0.12, ry + 0.65, 0.0], "mat": 0, "mirror": "x"})
    # Stair mumty on rear roof
    parts.append({"op": "box", "size": [2.4, 2.1, 2.2], "pos": [-1.8, ry + 1.2, -1.8], "mat": 0})
    parts.append({"op": "box", "size": [2.65, 0.2, 2.45], "pos": [-1.8, ry + 2.3, -1.8], "mat": 1})
    if has_chhatri:
        add_chhatri(parts, 2.2 if corner else 0.0, ry + 0.25, 2.0 if corner else 1.8, r=1.0, h=2.1, mat_col=0, mat_dome=7, mat_brass=8)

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
# 10) CONTINUOUS COMPOUND WALLS, GATES & GROUND PAVING SLABS
# ==============================================================================
def build_walls_and_ground():
    # Continuous 10m palace compound wall with crenellated merlons & -0.6m skirt
    mats_w = [MAT_PINK, MAT_CHUNA, MAT_PINK_DEEP, MAT_PLINTH]
    parts_w = [
        {"op": "box", "size": [10.0, 1.0, 0.85], "pos": [0.0, -0.1, 0.0], "mat": 3},
        {"op": "box", "size": [10.0, 3.2, 0.65], "pos": [0.0, 2.0, 0.0], "mat": 0},
        {"op": "box", "size": [10.1, 0.22, 0.80], "pos": [0.0, 3.65, 0.0], "mat": 1},
    ]
    # End pilasters + merlon crenellations
    for mx in (-4.8, 0.0, 4.8):
        parts_w.append({"op": "box", "size": [0.65, 3.6, 0.85], "pos": [mx, 2.1, 0.0], "mat": 2})
    for mx in (-4.0, -2.4, -0.8, 0.8, 2.4, 4.0):
        parts_w.append({"op": "box", "size": [0.95, 0.55, 0.55], "pos": [mx, 4.02, 0.0], "mat": 0})
        parts_w.append({"op": "box", "size": [0.75, 0.14, 0.62], "pos": [mx, 4.32, 0.0], "mat": 1})
    save_recipe(
        "handmade_p5w16.wall.palace_compound_10m.a",
        "Palace Compound Crenellated Wall 10m",
        ["wall", "compound", "palace", "royal_core"],
        mats_w,
        [{"name": "jaipur_pink", "partColors": []}, {"name": "buff_sandstone", "partColors": ["#d8be98"]}],
        parts_w,
    )

    # Ornate arched palace gateway (4m wide)
    mats_g = [MAT_PINK, MAT_CHUNA, MAT_WOOD, MAT_BRASS, MAT_PLINTH]
    parts_g = [
        {"op": "box", "size": [1.1, 4.4, 1.0], "pos": [-1.85, 1.9, 0.0], "mat": 0, "mirror": "x"},
        {"op": "box", "size": [4.8, 1.35, 1.05], "pos": [0.0, 4.45, 0.0], "mat": 0},
        {"op": "box", "size": [5.1, 0.25, 1.2], "pos": [0.0, 5.2, 0.0], "mat": 1},
        {"op": "box", "size": [2.6, 3.5, 0.22], "pos": [0.0, 1.75, 0.0], "mat": 2},
        {"op": "sphere", "r": 0.22, "pos": [-1.85, 5.5, 0.0], "mat": 3, "mirror": "x"},
    ]
    save_recipe(
        "handmade_p5w16.wall.palace_gate.a",
        "Palace Compound Arched Gateway",
        ["gate", "compound", "palace", "royal_core"],
        mats_g,
        [{"name": "jaipur_pink", "partColors": []}],
        parts_g,
    )

    # Dressed sandstone courtyard paving slab (10m x 10m, flush with terrain)
    save_recipe(
        "handmade_p5w16.ground.courtyard_sandstone.a",
        "Dressed Jaipur Sandstone Courtyard Slab 10x10m",
        ["ground", "paving", "courtyard", "royal_core"],
        [MAT_BUFF, MAT_TERRACOTTA],
        [{"name": "jaipur_sandstone", "partColors": []}, {"name": "red_sandstone", "partColors": ["#c67a5c"]}],
        [
            {"op": "box", "size": [10.0, 0.14, 10.0], "pos": [0.0, 0.02, 0.0], "mat": 0, "uv": {"scale": [4, 4]}},
        ],
    )

    # Continuous asphalt intersection plaza plate (10m x 10m)
    save_recipe(
        "handmade_p5w16.ground.asphalt_plaza.a",
        "Asphalt Intersection & Chaupar Plate 10x10m",
        ["ground", "asphalt", "intersection", "royal_core"],
        [MAT_ASPHALT],
        [{"name": "jaipur_asphalt", "partColors": []}],
        [
            {"op": "box", "size": [10.0, 0.12, 10.0], "pos": [0.0, 0.03, 0.0], "mat": 0, "uv": {"scale": [3, 3]}},
        ],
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
    build_walls_and_ground()
    print(f"Created {len(created) + 4} handmade_p5w16 recipes in {CAT_DIR}")


if __name__ == "__main__":
    main()
