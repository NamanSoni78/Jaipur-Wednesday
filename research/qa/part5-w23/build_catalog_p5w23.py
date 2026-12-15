#!/usr/bin/env python3
"""Generate 18 bespoke architectural recipes in public/assets/objects/catalog/handmade_p5w23/."""
import json
from pathlib import Path

ROOT = Path("/tmp/Jaipur-Wednesday")
OUT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w23"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def box(pos, size, mat, rot=None):
    p = {"op": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": mat}
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(pos, r, h, mat, seg=12):
    return {"op": "cyl", "pos": [round(v, 3) for v in pos], "size": [round(r, 3), round(r, 3), round(h, 3)], "mat": mat, "segs": seg}


def compute_bbox(parts):
    min_x = min_y = min_z = 1e9
    max_x = max_y = max_z = -1e9
    for p in parts:
        px, py, pz = p["pos"]
        if p["op"] == "box":
            sx, sy, sz = p["size"]
            hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        else:
            r = p.get("r", 0.5)
            hx, hy, hz = r, p.get("h", 1.0) * 0.5, r
        min_x = min(min_x, px - hx)
        max_x = max(max_x, px + hx)
        min_y = min(min_y, py - hy)
        max_y = max(max_y, py + hy)
        min_z = min(min_z, pz - hz)
        max_z = max(max_z, pz + hz)
    return [round(max_x - min_x, 2), round(max_y - min_y, 2), round(max_z - min_z, 2)]


def make_materials():
    """Shared 14-material palette for z28 Jaipur Junction South & Bhankrota buildings."""
    return [
        # 0: main plaster wall
        {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e4d4be", "roughness": 0.88, "metalness": 0.0},
        # 1: plinth / seepage base concrete
        {"tex": "walls_gates/concrete_seepage_base_a", "color": "#bfb5a6", "roughness": 0.92, "metalness": 0.0},
        # 2: shop shutter / metal door
        {"tex": "walls_gates/shutter_slats_a", "color": "#3d5e7a", "roughness": 0.55, "metalness": 0.55},
        # 3: striped shop awning
        {"tex": "market/awning_stripe_a", "color": "#ffffff", "roughness": 0.85, "metalness": 0.0, "side": "double"},
        # 4: glowing backlit commercial / station signboard
        {"tex": "signage/biz_acrylic_a", "color": "#ffffff", "roughness": 0.42, "metalness": 0.05, "emissive": "#ffe0a0", "emissiveIntensity": 1.35},
        # 5: warm glowing residential / hotel glass window
        {"tex": "windows/glass_tinted_dusty_a", "color": "#a8c4d4", "roughness": 0.22, "metalness": 0.15, "emissive": "#ffcf82", "emissiveIntensity": 0.55},
        # 6: balcony iron grille cutout
        {"tex": "stairs_balconies/grill_diamond_a_cutout", "color": "#282e36", "roughness": 0.55, "metalness": 0.65, "alphaTest": 0.45, "side": "double"},
        # 7: RCC roof slab / chajja / cornice
        {"tex": "rooftop/concrete_rcc_a", "color": "#c8bfb0", "roughness": 0.90, "metalness": 0.0},
        # 8: Sintex water tank (black/blue)
        {"tex": "rooftop/sintex_ribbed_a", "color": "#1a2026", "roughness": 0.50, "metalness": 0.05},
        # 9: forged iron / steel columns & trusses
        {"tex": "stairs_balconies/iron_forged_a", "color": "#38414a", "roughness": 0.52, "metalness": 0.72},
        # 10: sandstone / trim / Jaipur accent band
        {"tex": "walls_gates/sandstone_buff_a", "color": "#d6a47c", "roughness": 0.84, "metalness": 0.0},
        # 11: AC casing / utility metal
        {"tex": "windows/ac_casing_aged_a", "color": "#e4dfd2", "roughness": 0.65, "metalness": 0.25},
        # 12: corrugated GI roof sheet
        {"tex": "rooftop/corrugated_sheet_a", "color": "#8e99a4", "roughness": 0.58, "metalness": 0.45},
        # 13: Kota stone forecourt / platform paving
        {"tex": "stairs_balconies/kota_stone_a", "color": "#9ea49b", "roughness": 0.80, "metalness": 0.0},
    ]


def make_variants(palettes):
    """Build 4 variants overriding mat 0 (wall), mat 2 (shutter), mat 10 (trim)."""
    out = []
    for name, wall, shutter, trim in palettes:
        cols = ["#ffffff"] * 14
        cols[0] = wall
        cols[2] = shutter
        cols[10] = trim
        out.append({"name": name, "partColors": cols})
    return out


PAL_URBAN = [
    ("jaipur_terracotta", "#d88d7c", "#3b5c7a", "#e8d8c0"),
    ("sandstone_cream", "#e5d7bf", "#4e6d68", "#c97a63"),
    ("warm_ochre", "#d8b074", "#6e3b36", "#ede2cf"),
    ("soft_sage_plaster", "#cfd9ce", "#3c546e", "#d49b76"),
]

PAL_RAIL = [
    ("nwr_heritage_pink", "#d28372", "#344c64", "#f0e4d2"),
    ("nwr_sandstone_buff", "#dbc7a8", "#485660", "#b86b58"),
    ("yard_industrial_grey", "#c8c4bc", "#3e5262", "#9e5c4e"),
    ("station_ochre_wash", "#d8b47c", "#2f4a5c", "#e6d8c3"),
]

PAL_CIVIC = [
    ("civic_cream_red", "#e8dcc8", "#35556e", "#b96654"),
    ("institutional_ochre", "#dec290", "#3e5e58", "#d68d72"),
    ("colony_pink_trim", "#d99888", "#3f5368", "#efe3d0"),
    ("limestone_white", "#e2ded5", "#4c5c6a", "#c8956e"),
]


def add_windows_row(parts, w, d, y_mid, n_x, n_z, win_w=1.15, win_h=1.25):
    """Place recessed glowing windows + concrete chajjas on all 4 facades."""
    # Front (+z) and Back (-z)
    for i in range(n_x):
        wx = -w * 0.5 + (i + 0.5) * (w / n_x)
        for sign in (1, -1):
            # Window frame + glass
            parts.append(box([wx, y_mid, sign * (d * 0.5 + 0.04)], [win_w, win_h, 0.10], 5))
            # Chajja sunshade above window
            parts.append(box([wx, y_mid + win_h * 0.5 + 0.10, sign * (d * 0.5 + 0.22)], [win_w + 0.28, 0.10, 0.42], 7))
            # Sill
            parts.append(box([wx, y_mid - win_h * 0.5 - 0.06, sign * (d * 0.5 + 0.10)], [win_w + 0.16, 0.08, 0.18], 10))
    # Left (-x) and Right (+x)
    for j in range(n_z):
        wz = -d * 0.5 + (j + 0.5) * (d / n_z)
        for sign in (1, -1):
            parts.append(box([sign * (w * 0.5 + 0.04), y_mid, wz], [0.10, win_h, win_w], 5))
            parts.append(box([sign * (w * 0.5 + 0.22), y_mid + win_h * 0.5 + 0.10, wz], [0.42, 0.10, win_w + 0.28], 7))


def add_roof_parapet_and_tanks(parts, w, d, roof_y, has_mumty=True, has_ac=True):
    """Add solid parapet wall around roof, mumty stairhead, and Sintex water tank."""
    ph = 0.85
    pt = 0.22
    parts.append(box([0, roof_y + ph * 0.5, d * 0.5 - pt * 0.5], [w, ph, pt], 0))
    parts.append(box([0, roof_y + ph * 0.5, -d * 0.5 + pt * 0.5], [w, ph, pt], 0))
    parts.append(box([w * 0.5 - pt * 0.5, roof_y + ph * 0.5, 0], [pt, ph, d - 2 * pt], 0))
    parts.append(box([-w * 0.5 + pt * 0.5, roof_y + ph * 0.5, 0], [pt, ph, d - 2 * pt], 0))
    # Coping band
    parts.append(box([0, roof_y + ph + 0.06, d * 0.5 - pt * 0.5], [w + 0.12, 0.12, pt + 0.10], 10))
    parts.append(box([0, roof_y + ph + 0.06, -d * 0.5 + pt * 0.5], [w + 0.12, 0.12, pt + 0.10], 10))
    # Sintex tank
    tx, tz = -w * 0.28, -d * 0.25
    parts.append(box([tx, roof_y + 0.15, tz], [1.3, 0.30, 1.3], 7))
    parts.append(cyl([tx, roof_y + 0.90, tz], 0.55, 1.20, 8, seg=12))
    if has_mumty and w >= 7.0 and d >= 6.0:
        mx, mz = w * 0.24, -d * 0.22
        parts.append(box([mx, roof_y + 1.15, mz], [2.4, 2.3, 2.2], 0))
        parts.append(box([mx, roof_y + 2.36, mz], [2.6, 0.16, 2.4], 7))
        parts.append(box([mx, roof_y + 0.95, mz + 1.12], [0.95, 1.9, 0.08], 2))
    if has_ac:
        parts.append(box([w * 0.30, roof_y - 1.2, d * 0.5 + 0.24], [0.85, 0.58, 0.36], 11))


def build_multistory(oid, label, w, d, floors, commercial=False, hotel=False, balcony=True, tags=None, palettes=PAL_URBAN):
    parts = []
    plinth_h = 0.45
    floor_h = 3.15
    total_wall_h = floors * floor_h
    roof_y = plinth_h + total_wall_h

    # Solid concrete/Kota stone plinth extending cleanly from y=0
    parts.append(box([0, plinth_h * 0.5, 0], [w + 0.40, plinth_h, d + 0.40], 1))
    if hotel:
        # Extra Kota stone forecourt apron + entry steps on +z front
        parts.append(box([0, 0.18, d * 0.5 + 0.65], [w + 0.40, 0.36, 1.0], 13))
    # Main enclosed building volume
    parts.append(box([0, plinth_h + total_wall_h * 0.5, 0], [w, total_wall_h, d], 0))
    # Roof slab overhang
    parts.append(box([0, roof_y + 0.09, 0], [w + 0.32, 0.18, d + 0.32], 7))
    # Horizontal stringcourse bands between floors
    for f in range(1, floors):
        by = plinth_h + f * floor_h
        parts.append(box([0, by, 0], [w + 0.18, 0.22, d + 0.18], 10))

    # Ground floor front (+z)
    if commercial or hotel:
        n_shops = max(1, int(w // 3.4))
        sw = (w - 0.8) / n_shops
        for i in range(n_shops):
            sx = -(w - 0.8) * 0.5 + (i + 0.5) * sw
            # Shutter or recessed glass lobby
            parts.append(box([sx, plinth_h + 1.25, d * 0.5 + 0.04], [sw - 0.45, 2.4, 0.10], 5 if (hotel and i == n_shops // 2) else 2))
            # Striped awning
            parts.append(box([sx, plinth_h + 2.55, d * 0.5 + 0.48], [sw - 0.30, 0.10, 0.90], 3, rot=[0.22, 0, 0]))
        # Glowing backlit fascia signboard across full front
        parts.append(box([0, plinth_h + floor_h - 0.25, d * 0.5 + 0.16], [w - 0.6, 0.72, 0.18], 4))
    else:
        # Residential doorway + ground windows
        parts.append(box([0, plinth_h + 1.10, d * 0.5 + 0.04], [1.25, 2.20, 0.10], 2))
        parts.append(box([0, plinth_h + 2.30, d * 0.5 + 0.32], [1.65, 0.12, 0.58], 7))
        if w >= 6.5:
            for sign in (-1, 1):
                parts.append(box([sign * (w * 0.30), plinth_h + 1.55, d * 0.5 + 0.04], [1.15, 1.25, 0.10], 5))
                parts.append(box([sign * (w * 0.30), plinth_h + 2.25, d * 0.5 + 0.22], [1.35, 0.10, 0.40], 7))

    # Upper floors windows & balconies
    nx = max(2, int(w // 2.8))
    nz = max(1, int(d // 3.2))
    for f in range(1, floors):
        ym = plinth_h + f * floor_h + 1.55
        add_windows_row(parts, w, d, ym, nx, nz)
        if balcony and w >= 7.0:
            by = plinth_h + f * floor_h + 0.08
            bw = w * 0.72
            parts.append(box([0, by, d * 0.5 + 0.48], [bw, 0.16, 0.92], 7))
            parts.append(box([0, by + 0.52, d * 0.5 + 0.90], [bw, 0.92, 0.08], 6))
            parts.append(box([bw * 0.5, by + 0.52, d * 0.5 + 0.46], [0.08, 0.92, 0.90], 6))
            parts.append(box([-bw * 0.5, by + 0.52, d * 0.5 + 0.46], [0.08, 0.92, 0.90], 6))

    if hotel:
        # Rooftop illuminated hotel sign
        parts.append(box([0, roof_y + 1.35, d * 0.5 - 0.18], [w * 0.65, 0.95, 0.20], 4))

    add_roof_parapet_and_tanks(parts, w, d, roof_y, has_mumty=(floors >= 2), has_ac=(commercial or hotel or floors >= 2))

    return {
        "id": oid,
        "label": label,
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23"] + (tags or []),
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(palettes),
        "parts": parts,
    }


def build_rail_yard_shed():
    """22x7.8x12m Jaipur Railway Station West multi-bay loco/carriage yard shed."""
    w, d, h = 21.0, 11.4, 6.2
    parts = []
    # Concrete yard foundation plinth
    parts.append(box([0, 0.25, 0], [w + 0.6, 0.50, d + 0.6], 1))
    # Rear & side enclosed industrial brick/plaster lower walls + corrugated upper bays
    parts.append(box([0, 0.5 + 2.6, -d * 0.5 + 0.18], [w, 5.2, 0.36], 0))
    parts.append(box([-w * 0.5 + 0.18, 0.5 + 2.6, 0], [0.36, 5.2, d], 0))
    parts.append(box([w * 0.5 - 0.18, 0.5 + 2.6, 0], [0.36, 5.2, d], 0))
    # Front steel columns framing 3 wide locomotive bays
    for i in range(4):
        cx = -w * 0.5 + 0.35 + i * ((w - 0.7) / 3.0)
        parts.append(box([cx, 0.5 + 2.7, d * 0.5 - 0.25], [0.42, 5.4, 0.42], 9))
    # Front header fascia & glowing yard bay lamps
    parts.append(box([0, 5.65, d * 0.5 - 0.22], [w, 0.75, 0.36], 12))
    for i in range(3):
        bx = -w * 0.5 + (i + 0.5) * (w / 3.0)
        parts.append(box([bx, 5.05, d * 0.5 - 0.10], [2.4, 0.24, 0.22], 4))
    # Pitched twin-slope corrugated roof + clerestory ridge
    parts.append(box([0, 6.45, -d * 0.24], [w + 0.8, 0.18, d * 0.56], 12, rot=[-0.16, 0, 0]))
    parts.append(box([0, 6.45, d * 0.24], [w + 0.8, 0.18, d * 0.56], 12, rot=[0.16, 0, 0]))
    parts.append(box([0, 7.25, 0], [w + 0.4, 0.65, 1.8], 12))
    parts.append(box([0, 7.10, 0.92], [w - 1.0, 0.32, 0.08], 5))
    parts.append(box([0, 7.10, -0.92], [w - 1.0, 0.32, 0.08], 5))
    return {
        "id": "handmade_p5w23.rail.yard_shed_bay",
        "label": "Jaipur Railway Station West Multi-Bay Yard Shed",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "railway", "hero"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_RAIL),
        "parts": parts,
    }


def build_platform_canopy():
    """20x6.2x8.8m Jaipur Junction South platform canopy shed."""
    w, d = 19.6, 8.4
    parts = []
    # Raised Kota stone concrete platform deck
    parts.append(box([0, 0.45, 0], [w, 0.90, d], 13))
    # Sandstone platform edge coping
    parts.append(box([0, 0.92, d * 0.5 - 0.18], [w, 0.08, 0.36], 10))
    parts.append(box([0, 0.92, -d * 0.5 + 0.18], [w, 0.08, 0.36], 10))
    # Twin rows of steel columns + cross-beams
    for i in range(4):
        cx = -w * 0.42 + i * (w * 0.84 / 3.0)
        parts.append(box([cx, 0.90 + 2.25, 0], [0.36, 4.5, 0.36], 9))
        parts.append(box([cx, 5.20, 0], [0.24, 0.28, d * 0.85], 9))
    # Sloped butterfly/gabled corrugated canopy roof
    parts.append(box([0, 5.65, -d * 0.24], [w + 0.6, 0.16, d * 0.54], 12, rot=[-0.12, 0, 0]))
    parts.append(box([0, 5.65, d * 0.24], [w + 0.6, 0.16, d * 0.54], 12, rot=[0.12, 0, 0]))
    # Overhead glowing platform tube light strips & station fascia sign
    for i in range(3):
        lx = -w * 0.32 + i * (w * 0.32)
        parts.append(box([lx, 5.02, 0], [3.0, 0.14, 0.32], 4))
    parts.append(box([0, 4.55, d * 0.5 - 0.55], [6.4, 0.82, 0.16], 4))
    # Platform passenger benches
    for bx in (-5.5, 0.0, 5.5):
        parts.append(box([bx, 1.15, 0.95], [2.4, 0.48, 0.65], 10))
    return {
        "id": "handmade_p5w23.rail.platform_canopy",
        "label": "Jaipur Junction South Platform Canopy Shed",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "railway", "hero"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_RAIL),
        "parts": parts,
    }


def build_parcel_godown():
    """16x6.8x10m Railway parcel office & luggage godown with loading dock."""
    w, d, h = 15.6, 9.2, 5.2
    parts = []
    # Raised concrete loading dock plinth
    parts.append(box([0, 0.45, 0.6], [w + 0.4, 0.90, d + 1.6], 1))
    # Enclosed godown hall
    parts.append(box([0, 0.90 + h * 0.5, -0.2], [w, h, d - 0.4], 0))
    # 3 wide steel rolling shutters facing loading dock (+z)
    for i in range(3):
        sx = -w * 0.33 + i * (w * 0.33)
        parts.append(box([sx, 0.90 + 1.55, d * 0.5 - 0.36], [3.4, 3.1, 0.12], 2))
    # Cantilevered corrugated loading dock canopy
    parts.append(box([0, 4.75, d * 0.5 + 0.55], [w + 0.4, 0.14, 2.2], 12, rot=[0.12, 0, 0]))
    # Illuminated Parcel Office fascia sign
    parts.append(box([0, 5.45, d * 0.5 - 0.25], [w * 0.72, 0.85, 0.18], 4))
    # Clerestory roof & parapet
    parts.append(box([0, 0.90 + h + 0.12, -0.2], [w + 0.4, 0.24, d], 12))
    add_windows_row(parts, w, d - 0.4, 4.9, 4, 2, win_w=1.4, win_h=0.75)
    return {
        "id": "handmade_p5w23.rail.parcel_godown",
        "label": "Jaipur Junction South Parcel & Luggage Godown",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "railway", "godown"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_RAIL),
        "parts": parts,
    }


def build_school_block():
    """15.6x9.2x9.0m Silver Leaf School 2-story academic wing with veranda colonnade."""
    w, d = 15.2, 8.6
    parts = []
    plinth_h = 0.55
    floor_h = 3.55
    tot_h = 2 * floor_h
    roof_y = plinth_h + tot_h

    parts.append(box([0, plinth_h * 0.5, 0], [w + 0.6, plinth_h, d + 0.6], 1))
    # Main classroom block
    parts.append(box([0, plinth_h + tot_h * 0.5, -0.6], [w, tot_h, d - 1.4], 0))
    # Front veranda floor slabs + colonnade columns
    for f in range(2):
        fy = plinth_h + f * floor_h
        parts.append(box([0, fy + 0.10, d * 0.5 - 0.65], [w, 0.20, 1.5], 7))
        for i in range(6):
            cx = -w * 0.46 + i * (w * 0.92 / 5.0)
            parts.append(box([cx, fy + floor_h * 0.5, d * 0.5 - 0.18], [0.34, floor_h, 0.34], 10))
        if f == 1:
            parts.append(box([0, fy + 0.55, d * 0.5 - 0.12], [w - 0.4, 0.95, 0.12], 6))
    # Classroom glowing windows on front & back
    for f in range(2):
        ym = plinth_h + f * floor_h + 1.75
        add_windows_row(parts, w, d - 1.4, ym, 5, 2, win_w=1.45, win_h=1.35)
    # Roof slab, parapet, school crest fascia
    parts.append(box([0, roof_y + 0.10, 0], [w + 0.4, 0.20, d + 0.4], 7))
    parts.append(box([0, roof_y + 1.10, d * 0.5 - 0.18], [7.2, 0.95, 0.22], 4))
    add_roof_parapet_and_tanks(parts, w, d, roof_y, has_mumty=True, has_ac=False)
    return {
        "id": "handmade_p5w23.civic.school_block",
        "label": "Silver Leaf School 2F Academic Wing",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "civic", "school", "hero"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_CIVIC),
        "parts": parts,
    }


def build_compound_wall_gate():
    """10.0x2.8x1.0m Continuous compound wall with masonry gate pillars, iron gate & pillar lamps."""
    w = 9.8
    parts = []
    # Continuous plinth footing
    parts.append(box([0, 0.20, 0], [w, 0.40, 0.48], 1))
    # Left & right solid wall wings (leaving 3.2m central gate opening)
    parts.append(box([-3.25, 1.15, 0], [3.3, 1.90, 0.34], 0))
    parts.append(box([3.25, 1.15, 0], [3.3, 1.90, 0.34], 0))
    # Sandstone coping on wall wings
    parts.append(box([-3.25, 2.16, 0], [3.36, 0.12, 0.42], 10))
    parts.append(box([3.25, 2.16, 0], [3.36, 0.12, 0.42], 10))
    # Twin gate pillars + glowing pillar cap lamps
    for sx in (-1.55, 1.55):
        parts.append(box([sx, 1.35, 0], [0.58, 2.50, 0.58], 10))
        parts.append(box([sx, 2.66, 0], [0.68, 0.14, 0.68], 7))
        parts.append(box([sx, 2.86, 0], [0.28, 0.28, 0.28], 4))
    # Central iron gate leaves
    parts.append(box([-0.68, 1.15, 0], [1.28, 1.85, 0.08], 6))
    parts.append(box([0.68, 1.15, 0], [1.28, 1.85, 0.08], 6))
    return {
        "id": "handmade_p5w23.infra.compound_wall_gate",
        "label": "Continuous Jaipur Compound Wall with Lit Gate Pillars",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "wall", "gate"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_CIVIC),
        "parts": parts,
    }


def build_farmhouse_shed():
    """10.8x4.6x7.2m Bhankrota agricultural warehouse / workshop shed."""
    w, d, h = 10.4, 7.0, 3.6
    parts = []
    parts.append(box([0, 0.22, 0], [w + 0.4, 0.44, d + 0.4], 1))
    parts.append(box([0, 0.44 + h * 0.5, 0], [w, h, d], 0))
    parts.append(box([0, 0.44 + 1.45, d * 0.5 + 0.04], [3.2, 2.8, 0.10], 2))
    parts.append(box([0, 0.44 + h + 0.35, -d * 0.24], [w + 0.6, 0.16, d * 0.55], 12, rot=[-0.16, 0, 0]))
    parts.append(box([0, 0.44 + h + 0.35, d * 0.24], [w + 0.6, 0.16, d * 0.55], 12, rot=[0.16, 0, 0]))
    add_windows_row(parts, w, d, 2.45, 2, 2, win_w=1.1, win_h=0.95)
    return {
        "id": "handmade_p5w23.fringe.farmhouse_shed",
        "label": "Bhankrota Agricultural Warehouse & Workshop Shed",
        "category": "handmade_p5w23",
        "tags": ["class:detail", "z28", "p5w23", "fringe", "bhankrota"],
        "bbox": compute_bbox(parts),
        "materials": make_materials(),
        "variants": make_variants(PAL_URBAN),
        "parts": parts,
    }


recipes = [
    build_rail_yard_shed(),
    build_platform_canopy(),
    build_parcel_godown(),
    build_multistory("handmade_p5w23.hotel.station_lodge_3f", "Station-South 3F Budget Hotel & Lodge", 11.4, 8.8, 3, commercial=True, hotel=True, tags=["hotel", "station"]),
    build_multistory("handmade_p5w23.hotel.station_tower_4f", "Station-South 4F Commercial Hotel Complex", 13.4, 9.8, 4, commercial=True, hotel=True, tags=["hotel", "station", "4f"]),
    build_multistory("handmade_p5w23.bazaar.shophouse_2f", "Sirsi Rd 2F Bazaar Shophouse", 7.0, 6.4, 2, commercial=True, hotel=False, tags=["bazaar", "2f"]),
    build_multistory("handmade_p5w23.bazaar.shophouse_3f", "Sirsi Rd 3F Commercial Shophouse", 9.0, 7.6, 3, commercial=True, hotel=False, tags=["bazaar", "3f"]),
    build_multistory("handmade_p5w23.bazaar.corner_arcade", "Kabir Marg Corner Arcade Block", 10.2, 8.8, 3, commercial=True, hotel=True, tags=["bazaar", "arcade"]),
    build_multistory("handmade_p5w23.mohalla.house_1f", "Khatipura 1F Mohalla House", 6.0, 5.6, 1, commercial=False, hotel=False, balcony=False, tags=["mohalla", "1f"]),
    build_multistory("handmade_p5w23.mohalla.house_2f", "Khatipura 2F Mohalla Residence", 7.4, 6.6, 2, commercial=False, hotel=False, balcony=True, tags=["mohalla", "2f"]),
    build_multistory("handmade_p5w23.mohalla.house_3f", "Hasanpura 3F Residential Block", 8.6, 7.4, 3, commercial=False, hotel=False, balcony=True, tags=["mohalla", "3f"]),
    build_multistory("handmade_p5w23.mohalla.small_kiosk", "Neighborhood Kirana & Guard Kiosk", 4.2, 3.8, 1, commercial=True, hotel=False, balcony=False, tags=["mohalla", "kiosk"]),
    build_multistory("handmade_p5w23.civic.railway_quarter", "North Western Railway Colony 2F Quarter", 10.8, 7.4, 2, commercial=False, hotel=False, balcony=True, tags=["civic", "railway"], palettes=PAL_RAIL),
    build_school_block(),
    build_multistory("handmade_p5w23.civic.office_complex", "Jacob Road 3F Civic Office Complex", 13.4, 9.2, 3, commercial=False, hotel=False, balcony=True, tags=["civic", "office"], palettes=PAL_CIVIC),
    build_multistory("handmade_p5w23.fringe.bhankrota_villa", "Bhankrota 2F Plotted Colony Villa", 9.0, 7.8, 2, commercial=False, hotel=False, balcony=True, tags=["fringe", "bhankrota"], palettes=PAL_CIVIC),
    build_farmhouse_shed(),
    build_compound_wall_gate(),
]

for r in recipes:
    out_path = OUT_DIR / f"{r['id']}.json"
    out_path.write_text(json.dumps(r, indent=2))
    print(f"Wrote {r['id']:<42} bbox={r['bbox']} parts={len(r['parts'])}")

print(f"\nTotal bespoke handmade_p5w23 recipes written: {len(recipes)}")
