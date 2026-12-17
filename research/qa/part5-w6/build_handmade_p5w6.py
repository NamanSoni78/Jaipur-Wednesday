#!/usr/bin/env python3
"""
Generate 6 custom 128x128 PNG textures in public/assets/objects/tex/handmade_p5w6/
and 12 rich 4-walled Jaipur Village-Fringe & Builder-Flat recipes in
public/assets/objects/catalog/handmade_p5w6/.
"""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
TEX_DIR = ROOT / "public" / "assets" / "objects" / "tex" / "handmade_p5w6"
CAT_DIR = ROOT / "public" / "assets" / "objects" / "catalog" / "handmade_p5w6"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def clamp(v):
    return max(0, min(255, int(v)))


def gen_textures():
    rng = random.Random(506)

    # 1. kiln_brick_soot_a.png (128x128) — Fired red Jaipur kiln bricks with mortar & soot
    im = Image.new("RGB", (128, 128), (118, 56, 38))
    px = im.load()
    for y in range(128):
        row = y // 8
        mortar_y = (y % 8 == 0)
        off = 8 if (row % 2 == 1) else 0
        for x in range(128):
            mortar_x = ((x + off) % 16 == 0)
            if mortar_y or mortar_x:
                n = rng.randint(-10, 10)
                px[x, y] = (clamp(142 + n), clamp(128 + n), clamp(112 + n))
            else:
                bx = (x + off) // 16
                seed_v = ((bx * 37 + row * 71) % 23) - 11
                soot = -24 if (y < 28 or (row + bx) % 7 == 0) else 0
                n = rng.randint(-9, 9) + seed_v + soot
                px[x, y] = (clamp(142 + n), clamp(66 + n * 0.6), clamp(44 + n * 0.4))
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "kiln_brick_soot_a.png")

    # 2. corrugated_tin_rust_a.png (128x128) — Galvanized corrugated iron with rust streaks
    im = Image.new("RGB", (128, 128), (120, 124, 126))
    px = im.load()
    for x in range(128):
        rib = int(22 * math.sin(x * math.pi / 4.0))
        rust_col = 1.0 if ((x * 13) % 29 < 6) else 0.0
        for y in range(128):
            n = rng.randint(-7, 7)
            rust = rust_col * (0.45 + 0.55 * (y / 128.0))
            r = 126 + rib + n + rust * 34
            g = 128 + rib + n - rust * 24
            b = 132 + rib + n - rust * 46
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "corrugated_tin_rust_a.png")

    # 3. fodder_bhusa_straw_a.png (128x128) — Golden-ochre packed straw / bhusa
    im = Image.new("RGB", (128, 128), (176, 146, 86))
    draw = ImageDraw.Draw(im)
    for _ in range(900):
        x0 = rng.randint(0, 127)
        y0 = rng.randint(0, 127)
        dx = rng.randint(-12, 12)
        dy = rng.randint(-3, 3)
        c = rng.randint(-26, 24)
        draw.line((x0, y0, x0 + dx, y0 + dy), fill=(clamp(178 + c), clamp(146 + c * 0.85), clamp(82 + c * 0.5)), width=1)
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "fodder_bhusa_straw_a.png")

    # 4. sandstone_plinth_a.png (128x128) — Dressed Jaipur Kota/sandstone ashlar blocks
    im = Image.new("RGB", (128, 128), (166, 148, 124))
    px = im.load()
    for y in range(128):
        row = y // 16
        my = (y % 16 == 0)
        off = 16 if (row % 2 == 1) else 0
        for x in range(128):
            mx = ((x + off) % 32 == 0)
            if my or mx:
                n = rng.randint(-8, 8)
                px[x, y] = (clamp(112 + n), clamp(102 + n), clamp(88 + n))
            else:
                bx = (x + off) // 32
                tint = ((bx * 29 + row * 53) % 19) - 9
                n = rng.randint(-7, 7) + tint
                px[x, y] = (clamp(168 + n), clamp(149 + n * 0.9), clamp(124 + n * 0.8))
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "sandstone_plinth_a.png")

    # 5. tarpaulin_weave_a.png (128x128) — Woven HDPE roadside tarp
    im = Image.new("RGB", (128, 128), (48, 92, 148))
    px = im.load()
    for y in range(128):
        fold = int(10 * math.sin(y * math.pi / 16.0))
        for x in range(128):
            weave = 8 if ((x + y) % 4 < 2) else -6
            n = rng.randint(-6, 6) + weave + fold
            px[x, y] = (clamp(46 + n), clamp(94 + n), clamp(152 + n))
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "tarpaulin_weave_a.png")

    # 6. shop_fascia_board_a.png (128x128) — Painted Jaipur roadside shop fascia with border bands
    im = Image.new("RGB", (128, 128), (34, 86, 64))
    draw = ImageDraw.Draw(im)
    draw.rectangle((4, 4, 123, 123), outline=(238, 212, 132), width=3)
    draw.rectangle((10, 10, 117, 117), outline=(245, 240, 224), width=1)
    # Stylized geometric Hindi/English signboard bar motifs (clean non-garbled blocks)
    draw.rectangle((18, 28, 110, 34), fill=(246, 232, 176))
    for i in range(6):
        bx = 20 + i * 15
        draw.rectangle((bx, 38, bx + 11, 66), fill=(248, 244, 230))
    draw.rectangle((24, 82, 104, 96), fill=(238, 186, 72))
    im.resize((64, 64), Image.Resampling.LANCZOS).save(TEX_DIR / "shop_fascia_board_a.png")


def box(size, pos, mat, rot=None):
    p = {"op": "box", "size": [round(v, 3) for v in size], "pos": [round(v, 3) for v in pos], "mat": mat}
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(rTop, rBot, h, pos, mat, seg=10, rot=None):
    p = {
        "op": "cyl",
        "size": [round(rTop, 3), round(rBot, 3), round(h, 3)],
        "pos": [round(v, 3) for v in pos],
        "mat": mat,
        "seg": seg,
    }
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def enrich_bldg_architecture(rec):
    """Pass-3 GTA-6 architectural enrichment: 4-sided windows & chhajjas, corner pilasters,
    cornice bands, shopfront awnings, and rooftop Sintex tanks + mumty silhouettes."""
    rid = rec.get("id", "")
    if not rid.startswith("handmade_p5w6.bldg."):
        return
    parts = rec["parts"]
    mats = rec["materials"]
    bw, bh, bd = rec["bbox"]

    # Ensure we have an emissive warm window material and a dark matte Sintex/iron material
    emissive_idx = None
    for idx, m in enumerate(mats):
        if m.get("emissive"):
            emissive_idx = idx
            break
    if emissive_idx is None:
        emissive_idx = len(mats)
        mats.append({"color": "#ffe2a2", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 0.95})
        for v in rec.get("variants", []):
            v["partColors"].append("#ffe2a2")

    iron_idx = len(mats)
    mats.append({"tex": "handmade_p5w6/corrugated_tin_rust_a", "color": "#2b3640", "roughness": 0.58, "metalness": 0.45})
    for v in rec.get("variants", []):
        v["partColors"].append("#2b3640")

    plinth_idx = 1 if len(mats) > 1 else 0
    trim_idx = 3 if len(mats) > 3 else plinth_idx

    # Estimate main wall body half-extents (slightly inside bbox so pilasters & chhajjas fit cleanly)
    # Find largest box part (main body) to align side windows & pilasters flush to walls
    body = max(
        (pt for pt in parts if pt.get("op") == "box" and pt["size"][1] > 1.8),
        key=lambda pt: pt["size"][0] * pt["size"][1] * pt["size"][2],
        default=None,
    )
    if not body:
        return
    wx, wy, wz = body["size"]
    bx, by, bz = body["pos"]
    hx, hz = wx * 0.5, wz * 0.5
    base_y = by - wy * 0.5
    top_y = by + wy * 0.5

    # 1. Corner vertical pilasters (4 corners, proud by 0.06m) for crisp 3D shadow relief
    pw = 0.18
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(box([pw, wy + 0.08, pw], [bx + sx * (hx - 0.02), by, bz + sz * (hz - 0.02)], trim_idx))

    # 2. Horizontal mid-floor / cornice stringcourse band wrapping all 4 walls
    band_y = base_y + min(wy * 0.52, 3.1) if wy > 4.2 else top_y - 0.14
    parts.append(box([wx + 0.14, 0.14, wz + 0.14], [bx, band_y, bz], plinth_idx))

    # 3. 4-sided windows with recessed dark frames, warm glowing glass, and projecting chhajja sunshades
    floors = [base_y + 1.55]
    if wy >= 4.8:
        floors.append(base_y + 4.35)
    if wy >= 7.8:
        floors.append(base_y + 7.25)

    win_w = min(1.05, max(0.70, wz * 0.24))
    win_h = 0.92
    for fy in floors:
        if fy + win_h * 0.5 > top_y - 0.25:
            continue
        # +X and -X side walls (eliminates blank side cubes!)
        for sx in (-1, 1):
            parts.append(box([0.08, win_h + 0.12, win_w + 0.14], [bx + sx * (hx + 0.01), fy, bz], iron_idx))
            parts.append(box([0.09, win_h - 0.06, win_w - 0.06], [bx + sx * (hx + 0.025), fy, bz], emissive_idx))
            # Projecting stone chhajja sunshade + sill
            parts.append(box([0.16, 0.09, win_w + 0.22], [bx + sx * (hx + 0.05), fy + win_h * 0.5 + 0.08, bz], plinth_idx))
            parts.append(box([0.12, 0.07, win_w + 0.16], [bx + sx * (hx + 0.03), fy - win_h * 0.5 - 0.06, bz], plinth_idx))
        # -Z rear wall window + chhajja
        parts.append(box([win_w + 0.14, win_h + 0.12, 0.08], [bx, fy, bz - (hz + 0.01)], iron_idx))
        parts.append(box([win_w - 0.06, win_h - 0.06, 0.09], [bx, fy, bz - (hz + 0.025)], emissive_idx))
        parts.append(box([win_w + 0.22, 0.09, 0.16], [bx, fy + win_h * 0.5 + 0.08, bz - (hz + 0.05)], plinth_idx))

    # 4. Shopfront projecting sloped corrugated awning on commercial shops
    if "shop" in rid or "kirana" in rid:
        aw_w = min(wx * 0.88, wx - 0.2)
        aw_y = base_y + 2.38
        parts.append(box([aw_w, 0.08, 0.42], [bx, aw_y, bz + hz + 0.16], iron_idx, rot=[0.24, 0, 0]))
        for sx in (-1, 1):
            parts.append(box([0.06, 0.06, 0.36], [bx + sx * (aw_w * 0.44), aw_y - 0.12, bz + hz + 0.14], iron_idx))
        # Stepped concrete entry threshold in front of shutter
        parts.append(box([min(wx * 0.72, 2.2), 0.16, 0.24], [bx, 0.08, bz + hz + 0.10], plinth_idx))

    # 5. Rooftop skyline silhouette: parapet coping + Sintex black water tank on brick stand + stair mumty (on >=2F)
    roof_y = max(pt["pos"][1] + (pt["size"][1] * 0.5 if pt.get("op") == "box" else pt["size"][2] * 0.5) for pt in parts)
    # Only add parapet if building is flat-roofed (skip pitched village hut)
    if "hut" not in rid:
        if "compact_shop" in rid:
            # Add low parapet coping around compact shop roof
            parts.append(box([wx + 0.08, 0.30, 0.16], [bx, roof_y + 0.15, bz + hz - 0.04], trim_idx))
            parts.append(box([wx + 0.08, 0.30, 0.16], [bx, roof_y + 0.15, bz - hz + 0.04], trim_idx))
            parts.append(box([0.16, 0.30, wz - 0.16], [bx + hx - 0.04, roof_y + 0.15, bz], trim_idx))
            parts.append(box([0.16, 0.30, wz - 0.16], [bx - hx + 0.04, roof_y + 0.15, bz], trim_idx))
        # Sintex water tank on brick stand (offset to back-left corner)
        tx = bx - hx * 0.42
        tz = bz - hz * 0.42
        parts.append(box([0.85, 0.32, 0.85], [tx, roof_y + 0.16, tz], plinth_idx))
        parts.append(cyl(0.38, 0.40, 0.82, [tx, roof_y + 0.32 + 0.41, tz], iron_idx, seg=10))
        # Thin steel TV / dish mast on opposite corner
        parts.append(cyl(0.03, 0.03, 1.35, [bx + hx * 0.45, roof_y + 0.675, bz - hz * 0.35], iron_idx, seg=6))
        # Rooftop stair mumty on 2F/3F buildings
        if wy >= 5.0 and wx >= 3.2:
            mw = min(1.5, wx * 0.34)
            md = min(1.5, wz * 0.34)
            parts.append(box([mw, 1.15, md], [bx + hx * 0.28, roof_y + 0.575, bz - hz * 0.25], 0))
            parts.append(box([mw + 0.18, 0.12, md + 0.18], [bx + hx * 0.28, roof_y + 1.21, bz - hz * 0.25], trim_idx))
    else:
        # Village stone hut: add front veranda stone pillars, wooden beam, and terracotta chulha/potter ledge
        parts.append(box([wx * 0.85, 0.10, 0.72], [bx, base_y + 2.15, bz + hz + 0.30], iron_idx, rot=[0.20, 0, 0]))
        for sx in (-1, 1):
            parts.append(cyl(0.08, 0.09, 2.15, [bx + sx * (hx * 0.72), base_y + 1.075, bz + hz + 0.52], plinth_idx, seg=8))
        parts.append(box([wx * 0.92, 0.24, 0.58], [bx, 0.12, bz + hz + 0.28], plinth_idx))

    # Update bbox Y to fit rooftop tank/mast while keeping X/Z tight
    new_max_y = max(pt["pos"][1] + (pt["size"][1] * 0.5 if pt.get("op") == "box" else pt["size"][2] * 0.5) for pt in parts)
    rec["bbox"] = [round(bw, 2), round(max(bh, new_max_y + 0.05), 2), round(bd, 2)]

def save_recipe(rec):
    enrich_bldg_architecture(rec)
    # Ensure bbox encloses all parts cleanly
    mx, my, mz = rec["bbox"][0]/2.0, rec["bbox"][1], rec["bbox"][2]/2.0
    for pt in rec["parts"]:
        px, py, pz = pt["pos"]
        if pt["op"] == "box":
            sx, sy, sz = pt["size"]
            mx = max(mx, abs(px) + sx/2.0)
            my = max(my, py + sy/2.0)
            mz = max(mz, abs(pz) + sz/2.0)
        elif pt["op"] == "cyl":
            r = max(pt["size"][0], pt["size"][1])
            h = pt["size"][2]
            mx = max(mx, abs(px) + r)
            my = max(my, py + h/2.0)
            mz = max(mz, abs(pz) + r)
    rec["bbox"] = [round(mx * 2.0 + 0.02, 2), round(my + 0.02, 2), round(mz * 2.0 + 0.02, 2)]
    path = CAT_DIR / f"{rec['id']}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")


def build_recipes():
    # ------------------------------------------------------------------
    # 1. handmade_p5w6.bldg.builder_flat_2f (7.2 x 7.0 x 6.4 m)
    # ------------------------------------------------------------------
    parts = [
        # Grounded stone plinth (y=0..0.46)
        box([7.2, 0.46, 6.4], [0, 0.23, 0], 1),
        # Ground floor 4-wall enclosed mass (y=0.46..3.36)
        box([6.8, 2.9, 5.8], [0, 1.91, -0.1], 0),
        # First floor 4-wall enclosed mass (y=3.36..6.26)
        box([6.8, 2.9, 5.6], [0, 4.81, -0.2], 0),
        # Roof slab + parapet walls (4 sides)
        box([7.0, 0.24, 6.0], [0, 6.38, -0.1], 1),
        box([7.0, 0.72, 0.22], [0, 6.74, 2.79], 0),
        box([7.0, 0.72, 0.22], [0, 6.74, -2.99], 0),
        box([0.22, 0.72, 5.56], [-3.39, 6.74, -0.1], 0),
        box([0.22, 0.72, 5.56], [3.39, 6.74, -0.1], 0),
        # Front projecting balcony slab + iron railing + chajja sunshades
        box([4.2, 0.16, 1.05], [0, 3.44, 2.85], 1),
        box([4.2, 0.85, 0.08], [0, 3.94, 3.33], 2),
        box([4.4, 0.14, 0.65], [0, 6.18, 2.85], 1),
        # Ground floor entry shutter / door + steps
        box([1.8, 2.3, 0.16], [-1.5, 1.61, 2.82], 2),
        box([2.2, 0.22, 0.7], [-1.5, 0.11, 3.15], 1),
        # Warm glowing windows (front + sides, emissive for night readability!)
        box([1.3, 1.25, 0.12], [1.65, 2.0, 2.82], 4),
        box([1.3, 1.25, 0.12], [-1.6, 4.85, 2.62], 4),
        box([1.3, 1.25, 0.12], [1.6, 4.85, 2.62], 4),
        box([0.12, 1.15, 1.2], [3.42, 4.85, 0.4], 4),
        box([0.12, 1.15, 1.2], [-3.42, 4.85, 0.4], 4),
        # Rooftop Sintex tank
        cyl(0.58, 0.6, 1.15, [2.1, 7.05, -1.5], 3, seg=10),
    ]
    save_recipe({
        "id": "handmade_p5w6.bldg.builder_flat_2f",
        "label": "Jhotwara 2-Storey Enclosed RCC Builder Flat",
        "category": "handmade_p5w6",
        "tags": ["building", "residential", "builder_flat", "jhotwara", "exterior", "class:hero"],
        "bbox": [7.2, 7.65, 6.8],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e8dec8", "roughness": 0.86, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#a89882", "roughness": 0.9, "metalness": 0.0},
            {"tex": "walls_gates/shutter_slats_a", "color": "#45525e", "roughness": 0.55, "metalness": 0.65},
            {"tex": "rooftop/sintex_ribbed_a", "color": "#1d2024", "roughness": 0.48, "metalness": 0.05},
            {"color": "#3d4e5a", "roughness": 0.22, "metalness": 0.2, "emissive": "#ffbe6b", "emissiveIntensity": 0.85},
        ],
        "variants": [
            {"name": "chuna_cream", "partColors": ["#e8dec8", "#a89882", "#45525e", "#1d2024", "#3d4e5a"]},
            {"name": "mint_sage", "partColors": ["#cfe0d4", "#98968e", "#3d4d58", "#1d2024", "#3d4e5a"]},
            {"name": "warm_peach", "partColors": ["#e2b99b", "#a4927e", "#4e443c", "#1d2024", "#3d4e5a"]},
            {"name": "pale_ochre", "partColors": ["#dfca98", "#9c8d76", "#54473a", "#1d2024", "#3d4e5a"]},
            {"name": "weathered_pink", "partColors": ["#d49a8e", "#9b8c82", "#4a4448", "#1d2024", "#3d4e5a"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 2. handmade_p5w6.bldg.builder_flat_3f (8.0 x 10.6 x 7.0 m)
    # ------------------------------------------------------------------
    parts = [
        box([8.0, 0.48, 7.0], [0, 0.24, 0], 1),
        box([7.6, 3.0, 6.4], [0, 1.98, -0.1], 0),
        box([7.6, 3.0, 6.2], [0, 4.98, -0.2], 0),
        box([7.6, 3.0, 6.2], [0, 7.98, -0.2], 0),
        # Parapet + staircase mumty
        box([7.8, 0.78, 0.24], [0, 9.87, 2.88], 0),
        box([7.8, 0.78, 0.24], [0, 9.87, -3.28], 0),
        box([0.24, 0.78, 5.92], [-3.78, 9.87, -0.2], 0),
        box([0.24, 0.78, 5.92], [3.78, 9.87, -0.2], 0),
        box([2.4, 2.1, 2.4], [-2.2, 10.5, -1.6], 0),
        # Ground shutters
        box([2.2, 2.4, 0.16], [-1.8, 1.68, 3.12], 2),
        box([2.2, 2.4, 0.16], [1.8, 1.68, 3.12], 2),
        # 2 projecting balconies + railings
        box([5.4, 0.16, 1.0], [0, 3.56, 3.3], 1),
        box([5.4, 0.85, 0.08], [0, 4.06, 3.76], 2),
        box([5.4, 0.16, 1.0], [0, 6.56, 3.3], 1),
        box([5.4, 0.85, 0.08], [0, 7.06, 3.76], 2),
        # Emissive windows across 2F and 3F
        box([1.4, 1.3, 0.12], [-1.9, 5.05, 2.92], 4),
        box([1.4, 1.3, 0.12], [1.9, 5.05, 2.92], 4),
        box([1.4, 1.3, 0.12], [-1.9, 8.05, 2.92], 4),
        box([1.4, 1.3, 0.12], [1.9, 8.05, 2.92], 4),
        box([0.12, 1.2, 1.3], [3.82, 5.05, 0.2], 4),
        box([0.12, 1.2, 1.3], [-3.82, 8.05, 0.2], 4),
        # Sintex tank
        cyl(0.62, 0.64, 1.2, [2.2, 10.1, -1.7], 3, seg=10),
    ]
    save_recipe({
        "id": "handmade_p5w6.bldg.builder_flat_3f",
        "label": "Jhotwara 3-Storey Enclosed Builder Apartment",
        "category": "handmade_p5w6",
        "tags": ["building", "residential", "apartment", "jhotwara", "exterior", "class:hero"],
        "bbox": [8.0, 11.6, 7.6],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ece4d2", "roughness": 0.84, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9a8f80", "roughness": 0.9, "metalness": 0.0},
            {"tex": "walls_gates/shutter_slats_a", "color": "#3f4e5a", "roughness": 0.52, "metalness": 0.65},
            {"tex": "rooftop/sintex_ribbed_a", "color": "#1a1d20", "roughness": 0.48, "metalness": 0.05},
            {"color": "#384a58", "roughness": 0.2, "metalness": 0.22, "emissive": "#ffc270", "emissiveIntensity": 0.95},
        ],
        "variants": [
            {"name": "warm_ivory", "partColors": ["#ece4d2", "#9a8f80", "#3f4e5a", "#1a1d20", "#384a58"]},
            {"name": "chuna_cream", "partColors": ["#dfd5be", "#948978", "#485258", "#1a1d20", "#384a58"]},
            {"name": "terracotta_peach", "partColors": ["#d9a88c", "#988476", "#4e443e", "#1a1d20", "#384a58"]},
            {"name": "pale_ochre", "partColors": ["#d8bf8a", "#94846c", "#50463a", "#1a1d20", "#384a58"]},
            {"name": "weathered_pink", "partColors": ["#cc9186", "#908178", "#484246", "#1a1d20", "#384a58"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 3. handmade_p5w6.bldg.kirana_shop_2f (6.6 x 6.8 x 5.8 m)
    # ------------------------------------------------------------------
    parts = [
        box([6.6, 0.4, 5.8], [0, 0.2, 0], 1),
        box([6.2, 3.0, 5.2], [0, 1.9, -0.1], 0),
        box([6.2, 2.8, 5.0], [0, 4.8, -0.2], 0),
        box([6.4, 0.65, 0.2], [0, 6.52, 2.3], 0),
        box([6.4, 0.65, 0.2], [0, 6.52, -2.7], 0),
        # Glowing shopfront fascia board + sloped awning
        box([5.8, 0.9, 0.18], [0, 3.25, 2.62], 3),
        box([6.0, 0.12, 1.35], [0, 2.65, 3.1], 2, rot=[0.24, 0, 0]),
        # Ground shop glowing interior opening + counter
        box([4.2, 2.1, 0.14], [0, 1.45, 2.54], 4),
        box([3.8, 0.85, 0.55], [0, 0.82, 2.85], 1),
        # Upper windows
        box([1.3, 1.2, 0.12], [-1.5, 4.85, 2.34], 4),
        box([1.3, 1.2, 0.12], [1.5, 4.85, 2.34], 4),
    ]
    save_recipe({
        "id": "handmade_p5w6.bldg.kirana_shop_2f",
        "label": "Jhotwara Corner Kirana & Coaching 2-Storey Shophouse",
        "category": "handmade_p5w6",
        "tags": ["building", "commercial", "shop", "kirana", "jhotwara", "exterior", "class:hero"],
        "bbox": [6.6, 6.85, 6.6],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e4dac4", "roughness": 0.86, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9c907e", "roughness": 0.9, "metalness": 0.0},
            {"tex": "handmade_p5w6/tarpaulin_weave_a", "color": "#2f649c", "roughness": 0.78, "metalness": 0.0},
            {"tex": "handmade_p5w6/shop_fascia_board_a", "color": "#266246", "roughness": 0.5, "metalness": 0.1, "emissive": "#d9f0d8", "emissiveIntensity": 0.75},
            {"color": "#fff2d0", "roughness": 0.3, "metalness": 0.0, "emissive": "#ffcf7d", "emissiveIntensity": 1.35},
        ],
        "variants": [
            {"name": "kirana_green", "partColors": ["#e4dac4", "#9c907e", "#2f649c", "#266246", "#fff2d0"]},
            {"name": "coaching_indigo", "partColors": ["#dde4e2", "#94928a", "#b85a2e", "#2b3e7c", "#fff2d0"]},
            {"name": "saras_blue", "partColors": ["#ebe3d0", "#9e907e", "#2c6ea4", "#1f5a96", "#fff2d0"]},
            {"name": "hardware_ochre", "partColors": ["#dec798", "#92826c", "#8c3b2b", "#a66424", "#fff2d0"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 4. handmade_p5w6.bldg.colony_house_1f (6.0 x 4.0 x 5.6 m)
    # ------------------------------------------------------------------
    parts = [
        box([6.0, 0.42, 5.6], [0, 0.21, 0], 1),
        box([5.6, 2.95, 4.6], [0, 1.89, -0.35], 0),
        # Front veranda roof + 2 pillars
        box([5.8, 0.18, 1.25], [0, 3.28, 2.3], 1),
        box([0.28, 2.8, 0.28], [-2.55, 1.82, 2.65], 0),
        box([0.28, 2.8, 0.28], [2.55, 1.82, 2.65], 0),
        # Parapet
        box([5.8, 0.62, 0.2], [0, 3.68, 2.75], 0),
        box([5.8, 0.62, 0.2], [0, 3.68, -2.65], 0),
        box([0.2, 0.62, 5.2], [-2.8, 3.68, 0.05], 0),
        box([0.2, 0.62, 5.2], [2.8, 3.68, 0.05], 0),
        # Door + glowing windows
        box([1.15, 2.15, 0.14], [-1.2, 1.5, 1.98], 2),
        box([1.3, 1.15, 0.12], [1.25, 1.9, 1.98], 3),
        box([0.12, 1.1, 1.1], [2.82, 1.9, -0.4], 3),
    ]
    save_recipe({
        "id": "handmade_p5w6.bldg.colony_house_1f",
        "label": "Jhotwara Single-Storey Plot House with Veranda",
        "category": "handmade_p5w6",
        "tags": ["building", "residential", "house", "jhotwara", "exterior", "class:hero"],
        "bbox": [6.0, 4.05, 5.8],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e6deca", "roughness": 0.88, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#a29480", "roughness": 0.9, "metalness": 0.0},
            {"tex": "walls_gates/shutter_slats_a", "color": "#5c4636", "roughness": 0.65, "metalness": 0.2},
            {"color": "#3c4b56", "roughness": 0.22, "metalness": 0.18, "emissive": "#ffba64", "emissiveIntensity": 0.9},
        ],
        "variants": [
            {"name": "chuna_white", "partColors": ["#e6deca", "#a29480", "#5c4636", "#3c4b56"]},
            {"name": "pale_ochre", "partColors": ["#dfc48e", "#9c8c74", "#544032", "#3c4b56"]},
            {"name": "mint_lime", "partColors": ["#cde0d2", "#98948a", "#485458", "#3c4b56"]},
            {"name": "warm_peach", "partColors": ["#dfa98c", "#9c8878", "#5a4236", "#3c4b56"]},
            {"name": "brick_plaster", "partColors": ["#c88e7a", "#928074", "#4c3c32", "#3c4b56"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 5. handmade_p5w6.bldg.village_hut_stone (5.5 x 3.6 x 4.8 m)
    # ------------------------------------------------------------------
    parts = [
        box([5.5, 0.52, 4.8], [0, 0.26, 0], 1),
        box([5.0, 2.45, 4.2], [0, 1.74, 0], 0),
        # Sloped corrugated roof overhang
        box([5.6, 0.12, 4.9], [0, 3.12, 0.1], 2, rot=[0.12, 0, 0]),
        # Wooden door + warm lantern window
        box([1.05, 1.95, 0.14], [-0.9, 1.49, 2.12], 3),
        box([0.9, 0.85, 0.12], [1.1, 1.85, 2.12], 4),
    ]
    save_recipe({
        "id": "handmade_p5w6.bldg.village_hut_stone",
        "label": "Aravalli Foothill Stone & Plaster Caretaker Dwelling",
        "category": "handmade_p5w6",
        "tags": ["building", "village", "stone", "aravalli", "exterior", "class:hero"],
        "bbox": [5.6, 3.55, 5.0],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#d6be96", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#948472", "roughness": 0.94, "metalness": 0.0},
            {"tex": "handmade_p5w6/corrugated_tin_rust_a", "color": "#8c7a6a", "roughness": 0.72, "metalness": 0.45},
            {"color": "#5e3e28", "roughness": 0.85, "metalness": 0.0},
            {"color": "#423a32", "roughness": 0.3, "metalness": 0.0, "emissive": "#ffa848", "emissiveIntensity": 1.1},
        ],
        "variants": [
            {"name": "ochre_mud", "partColors": ["#d6be96", "#948472", "#8c7a6a", "#5e3e28", "#423a32"]},
            {"name": "whitewash_stone", "partColors": ["#e2dcd0", "#8e8476", "#7a7e80", "#543a28", "#423a32"]},
            {"name": "quartzite_buff", "partColors": ["#c8b498", "#887e70", "#86705e", "#4e3626", "#423a32"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 6. handmade_p5w6.fringe.brick_kiln_bhatta (10.0 x 13.5 x 8.0 m)
    # ------------------------------------------------------------------
    parts = [
        # Heavy brick kiln base mound (y=0..2.2)
        box([9.6, 0.5, 7.6], [0, 0.25, 0], 1),
        box([8.4, 2.0, 6.2], [0, 1.5, 0], 0),
        # Tapered brick chimney stack (13.5 m tall!)
        cyl(0.68, 1.35, 11.2, [0, 7.9, 0], 0, seg=12),
        # Soot-darkened chimney crown collar
        cyl(0.76, 0.72, 0.55, [0, 13.3, 0], 2, seg=12),
        # Glowing furnace hearth arch opening on front
        box([1.9, 1.55, 0.35], [0, 1.25, 3.05], 3),
        # Stacked fired brick bays flanking the kiln
        box([2.2, 1.35, 1.8], [-3.4, 1.18, 2.4], 0),
        box([2.2, 1.15, 1.8], [3.4, 1.08, 2.4], 0),
        box([2.0, 1.25, 1.6], [3.5, 1.12, -2.2], 0),
    ]
    save_recipe({
        "id": "handmade_p5w6.fringe.brick_kiln_bhatta",
        "label": "Jhotwara Village-Fringe Brick Kiln (Bhatta) with Chimney & Stacks",
        "category": "handmade_p5w6",
        "tags": ["industrial", "village_fringe", "brick_kiln", "landmark", "jhotwara", "class:hero"],
        "bbox": [9.6, 13.6, 7.6],
        "materials": [
            {"tex": "handmade_p5w6/kiln_brick_soot_a", "color": "#a84c34", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#8c7a66", "roughness": 0.94, "metalness": 0.0},
            {"color": "#2c2624", "roughness": 0.95, "metalness": 0.0},
            {"color": "#ff6a1a", "roughness": 0.4, "metalness": 0.0, "emissive": "#ff6e1e", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "firing_red", "partColors": ["#a84c34", "#8c7a66", "#2c2624", "#ff6a1a"]},
            {"name": "soot_aged", "partColors": ["#924432", "#7e6e5c", "#221e1c", "#ff5c14"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 7. handmade_p5w6.fringe.unfinished_rcc_build (8.4 x 7.8 x 7.2 m)
    # ------------------------------------------------------------------
    parts = [
        # Cast concrete foundation plinth + ground slab
        box([8.4, 0.45, 7.2], [0, 0.225, 0], 0),
        # 6 raw RCC columns (ground + 1st floor)
        box([0.42, 6.6, 0.42], [-3.7, 3.75, -3.1], 0),
        box([0.42, 6.6, 0.42], [0.0, 3.75, -3.1], 0),
        box([0.42, 6.6, 0.42], [3.7, 3.75, -3.1], 0),
        box([0.42, 6.6, 0.42], [-3.7, 3.75, 3.1], 0),
        box([0.42, 6.6, 0.42], [0.0, 3.75, 3.1], 0),
        box([0.42, 6.6, 0.42], [3.7, 3.75, 3.1], 0),
        # 1st floor & roof cast RCC slabs
        box([8.0, 0.24, 6.8], [0, 3.55, 0], 0),
        box([8.0, 0.24, 6.8], [0, 6.75, 0], 0),
        # Partial unplastered red-brick infill walls
        box([3.4, 2.8, 0.24], [-1.85, 1.85, -3.1], 1),
        box([3.4, 2.8, 0.24], [1.85, 1.85, -3.1], 1),
        box([0.24, 2.8, 6.0], [-3.7, 1.85, 0], 1),
        box([3.4, 1.9, 0.24], [-1.85, 4.62, -3.1], 1),
        box([0.24, 1.6, 3.2], [3.7, 4.47, -1.4], 1),
        # Exposed steel rebar rods protruding from all 6 roof columns
        cyl(0.03, 0.03, 1.15, [-3.7, 7.35, -3.1], 2, seg=6),
        cyl(0.03, 0.03, 1.15, [0.0, 7.35, -3.1], 2, seg=6),
        cyl(0.03, 0.03, 1.15, [3.7, 7.35, -3.1], 2, seg=6),
        cyl(0.03, 0.03, 1.15, [-3.7, 7.35, 3.1], 2, seg=6),
        cyl(0.03, 0.03, 1.15, [0.0, 7.35, 3.1], 2, seg=6),
        cyl(0.03, 0.03, 1.15, [3.7, 7.35, 3.1], 2, seg=6),
        # Hanging site work-bulb under 1st floor slab (warm night anchor)
        box([0.32, 0.32, 0.32], [0.0, 3.15, 2.5], 3),
    ]
    save_recipe({
        "id": "handmade_p5w6.fringe.unfinished_rcc_build",
        "label": "Jagdamba Colony Unfinished RCC Builder-Flat with Rebar & Brick Infill",
        "category": "handmade_p5w6",
        "tags": ["building", "construction", "unfinished", "jhotwara", "class:hero"],
        "bbox": [8.4, 7.95, 7.2],
        "materials": [
            {"tex": "walls_gates/concrete_precast_a", "color": "#94928c", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/kiln_brick_soot_a", "color": "#b4583c", "roughness": 0.9, "metalness": 0.0},
            {"color": "#58483c", "roughness": 0.6, "metalness": 0.75},
            {"color": "#ffe296", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbe54", "emissiveIntensity": 2.6},
        ],
        "variants": [
            {"name": "active_rcc", "partColors": ["#94928c", "#b4583c", "#58483c", "#ffe296"]},
            {"name": "weathered_stalled", "partColors": ["#84827a", "#9e5038", "#4e3e34", "#ffd278"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 8. handmade_p5w6.fringe.dairy_fodder_compound (9.0 x 4.2 x 6.5 m)
    # ------------------------------------------------------------------
    parts = [
        # Paved sandstone courtyard apron
        box([9.0, 0.32, 6.5], [0, 0.16, 0], 1),
        # Back & left masonry compound shelter walls
        box([8.6, 2.6, 0.32], [0, 1.62, -2.95], 0),
        box([0.32, 2.6, 5.9], [-4.15, 1.62, 0], 0),
        # Steel roof support posts + sloped corrugated tin cattle shade
        cyl(0.08, 0.08, 3.1, [-4.0, 1.85, 2.7], 2, seg=8),
        cyl(0.08, 0.08, 3.1, [0.0, 1.85, 2.7], 2, seg=8),
        cyl(0.08, 0.08, 3.1, [4.0, 1.85, 2.7], 2, seg=8),
        box([8.8, 0.12, 6.2], [0, 3.52, -0.05], 2, rot=[0.1, 0, 0]),
        # Masonry cattle feed trough
        box([4.2, 0.72, 0.9], [-1.4, 0.68, -2.1], 1),
        # Stacked golden bhusa/fodder bales
        box([2.2, 1.35, 1.9], [2.7, 0.99, -1.5], 3),
        box([1.8, 1.05, 1.6], [2.8, 2.15, -1.6], 3),
        # Warm dairy yard bulb under roof
        box([0.28, 0.28, 0.28], [0.0, 3.15, 1.8], 4),
    ]
    save_recipe({
        "id": "handmade_p5w6.fringe.dairy_fodder_compound",
        "label": "Kishan Bagh Dairy Shed, Cattle Trough & Fodder Yard",
        "category": "handmade_p5w6",
        "tags": ["village_fringe", "dairy", "fodder", "kishan_bagh", "class:hero"],
        "bbox": [9.0, 3.9, 6.5],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#ddd2bc", "roughness": 0.9, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9c8e7a", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/corrugated_tin_rust_a", "color": "#8e9296", "roughness": 0.66, "metalness": 0.55},
            {"tex": "handmade_p5w6/fodder_bhusa_straw_a", "color": "#c8a85c", "roughness": 0.96, "metalness": 0.0},
            {"color": "#ffe8a6", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffc868", "emissiveIntensity": 2.2},
        ],
        "variants": [
            {"name": "kishan_bagh_dairy", "partColors": ["#ddd2bc", "#9c8e7a", "#8e9296", "#c8a85c", "#ffe8a6"]},
            {"name": "naya_khera_goshala", "partColors": ["#e2d6be", "#948470", "#7c848a", "#bea054", "#ffe8a6"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 9. handmade_p5w6.fringe.scrapyard_enclosure (9.0 x 3.2 x 7.5 m)
    # ------------------------------------------------------------------
    parts = [
        # Compacted gravel/stone yard pad
        box([9.0, 0.25, 7.5], [0, 0.125, 0], 1),
        # Corrugated tin perimeter walls (back, left, right, partial front with open gate)
        box([8.8, 2.35, 0.16], [0, 1.42, -3.55], 0),
        box([0.16, 2.35, 7.1], [-4.35, 1.42, 0], 0),
        box([0.16, 2.35, 7.1], [4.35, 1.42, 0], 0),
        box([3.0, 2.35, 0.16], [-2.85, 1.42, 3.55], 0),
        box([3.0, 2.35, 0.16], [2.85, 1.42, 3.55], 0),
        # Scrap metal drums & salvaged sheet stacks
        cyl(0.32, 0.32, 0.92, [-2.8, 0.71, -1.8], 2, seg=10),
        cyl(0.32, 0.32, 0.92, [-2.0, 0.71, -1.7], 2, seg=10),
        cyl(0.32, 0.32, 0.92, [-2.4, 0.71, -1.1], 0, seg=10),
        box([2.6, 1.2, 1.6], [2.2, 0.85, -1.8], 0),
        box([1.8, 0.85, 1.4], [2.4, 0.67, 1.2], 2),
        # Gate post lamp
        cyl(0.06, 0.08, 3.0, [-1.35, 1.75, 3.55], 2, seg=8),
        box([0.28, 0.22, 0.28], [-1.35, 3.25, 3.55], 3),
    ]
    save_recipe({
        "id": "handmade_p5w6.fringe.scrapyard_enclosure",
        "label": "Jhotwara Fringe Scrap Metal & Junkyard Enclosure",
        "category": "handmade_p5w6",
        "tags": ["industrial", "village_fringe", "scrapyard", "jhotwara", "class:hero"],
        "bbox": [9.0, 3.4, 7.5],
        "materials": [
            {"tex": "handmade_p5w6/corrugated_tin_rust_a", "color": "#8a786c", "roughness": 0.76, "metalness": 0.55},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#8c8276", "roughness": 0.94, "metalness": 0.0},
            {"color": "#5e4638", "roughness": 0.72, "metalness": 0.65},
            {"color": "#ffe6a0", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbe58", "emissiveIntensity": 2.2},
        ],
        "variants": [
            {"name": "rusted_yard", "partColors": ["#8a786c", "#8c8276", "#5e4638", "#ffe6a0"]},
            {"name": "galvanized_yard", "partColors": ["#92989c", "#888076", "#465666", "#ffe6a0"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 10. handmade_p5w6.fringe.chai_puncture_shack (5.0 x 3.2 x 3.8 m)
    # ------------------------------------------------------------------
    parts = [
        box([5.0, 0.28, 3.8], [0, 0.14, 0], 1),
        box([4.2, 2.35, 2.4], [0, 1.45, -0.45], 0),
        # Blue tarpaulin awning overhang + poles
        box([4.8, 0.1, 1.8], [0, 2.65, 1.25], 2, rot=[0.18, 0, 0]),
        cyl(0.05, 0.05, 2.4, [-2.2, 1.45, 1.75], 3, seg=8),
        cyl(0.05, 0.05, 2.4, [2.2, 1.45, 1.75], 3, seg=8),
        # Chai counter + air compressor tank + stacked puncture tires
        box([2.2, 0.92, 0.65], [-0.8, 0.74, 0.95], 1),
        cyl(0.24, 0.24, 0.95, [1.55, 0.75, 0.95], 3, seg=10),
        cyl(0.36, 0.36, 0.26, [1.85, 0.41, 1.45], 3, seg=10),
        cyl(0.36, 0.36, 0.26, [1.85, 0.67, 1.45], 3, seg=10),
        # Glowing signboard + warm hanging bulb
        box([3.6, 0.62, 0.14], [0, 2.92, 0.78], 4),
    ]
    save_recipe({
        "id": "handmade_p5w6.fringe.chai_puncture_shack",
        "label": "Roadside Chai Tapri & Tyre Puncture Repair Shack",
        "category": "handmade_p5w6",
        "tags": ["commercial", "village_fringe", "chai", "puncture", "jhotwara", "class:hero"],
        "bbox": [5.0, 3.3, 4.2],
        "materials": [
            {"tex": "handmade_p5w6/corrugated_tin_rust_a", "color": "#8c8c88", "roughness": 0.74, "metalness": 0.5},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9a8c7a", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/tarpaulin_weave_a", "color": "#2d609a", "roughness": 0.82, "metalness": 0.0},
            {"color": "#282a2e", "roughness": 0.85, "metalness": 0.2},
            {"tex": "handmade_p5w6/shop_fascia_board_a", "color": "#c87824", "roughness": 0.4, "metalness": 0.0, "emissive": "#ffca6c", "emissiveIntensity": 1.6},
        ],
        "variants": [
            {"name": "blue_tarp", "partColors": ["#8c8c88", "#9a8c7a", "#2d609a", "#282a2e", "#c87824"]},
            {"name": "ochre_tarp", "partColors": ["#867a6e", "#988a78", "#b4782e", "#282a2e", "#2c6c4e"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 11. handmade_p5w6.ground.sandstone_plinth_pad (8.0 x 0.45 x 8.0 m)
    # ------------------------------------------------------------------
    parts = [
        box([8.0, 0.24, 8.0], [0, 0.12, 0], 0),
        box([7.4, 0.21, 7.4], [0, 0.345, 0], 1),
    ]
    save_recipe({
        "id": "handmade_p5w6.ground.sandstone_plinth_pad",
        "label": "Stepped Jaipur Sandstone Plinth & Courtyard Apron",
        "category": "handmade_p5w6",
        "tags": ["ground", "plinth", "sandstone", "courtyard", "jhotwara", "class:structural"],
        "bbox": [8.0, 0.45, 8.0],
        "materials": [
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9e8e7a", "roughness": 0.92, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#b4a28c", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "jaipur_sandstone", "partColors": ["#9e8e7a", "#b4a28c"]},
            {"name": "kota_grey", "partColors": ["#7e8280", "#929694"]},
            {"name": "red_sandstone", "partColors": ["#9e6858", "#b47a66"]},
        ],
        "parts": parts,
    })

    # ------------------------------------------------------------------
    # 12. handmade_p5w6.wall.compound_stepped_6m (6.0 x 2.2 x 0.44 m)
    # ------------------------------------------------------------------
    parts = [
        # Grounded stone footing
        box([6.0, 0.45, 0.44], [0, 0.225, 0], 1),
        # Plastered compound wall body
        box([5.7, 1.55, 0.3], [0, 1.225, 0], 0),
        # Coping cap
        box([6.0, 0.14, 0.4], [0, 2.07, 0], 1),
        # End masonry piers
        box([0.44, 2.2, 0.44], [-2.78, 1.1, 0], 0),
        box([0.44, 2.2, 0.44], [2.78, 1.1, 0], 0),
    ]
    save_recipe({
        "id": "handmade_p5w6.wall.compound_stepped_6m",
        "label": "Continuous 6m Jaipur Colony Compound Wall with Footing & Piers",
        "category": "handmade_p5w6",
        "tags": ["wall", "compound", "boundary", "jhotwara", "class:structural"],
        "bbox": [6.0, 2.2, 0.44],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e2d8c4", "roughness": 0.88, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9a8c7a", "roughness": 0.92, "metalness": 0.0},
        ],
        "variants": [
            {"name": "chuna_cream", "partColors": ["#e2d8c4", "#9a8c7a"]},
            {"name": "pale_ochre", "partColors": ["#d8c294", "#92826c"]},
            {"name": "weathered_pink", "partColors": ["#cc988c", "#928076"]},
            {"name": "raw_concrete", "partColors": ["#9c9a94", "#7e7c76"]},
        ],
        "parts": parts,
    })


def build_compact_buildings():
    # 13. Narrow 2-Storey Colony Rowhouse (3.8m x 3.8m)
    save_recipe({
        "id": "handmade_p5w6.bldg.narrow_house_2f",
        "label": "Jhotwara Narrow 2-Storey Enclosed Rowhouse",
        "category": "handmade_p5w6",
        "tags": ["building", "residential", "rowhouse", "jhotwara", "exterior", "class:hero"],
        "bbox": [3.8, 6.5, 3.8],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#e5d7be", "roughness": 0.87, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9e8e78", "roughness": 0.90, "metalness": 0.0},
            {"tex": "walls_gates/shutter_slats_a", "color": "#3c4b58", "roughness": 0.55, "metalness": 0.6},
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#c97a66", "roughness": 0.85, "metalness": 0.0},
            {"color": "#ffe2a2", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 0.95},
        ],
        "parts": [
            box([3.6, 0.42, 3.6], [0, 0.21, 0], 1),
            box([3.4, 5.5, 3.4], [0, 3.17, 0], 0),
            box([3.6, 0.2, 3.6], [0, 6.02, 0], 3),
            box([3.5, 0.35, 0.2], [0, 6.3, 1.65], 3),
            box([3.5, 0.35, 0.2], [0, 6.3, -1.65], 3),
            box([0.2, 0.35, 3.1], [1.65, 6.3, 0], 3),
            box([0.2, 0.35, 3.1], [-1.65, 6.3, 0], 3),
            box([1.4, 2.0, 0.1], [0, 1.42, 1.72], 2),
            box([1.1, 1.0, 0.1], [0, 4.4, 1.72], 4),
            box([1.4, 0.14, 0.4], [0, 5.05, 1.82], 1),
            box([0.9, 0.9, 0.1], [0, 4.4, -1.72], 4),
        ],
        "variants": [
            {"name": "chuna_cream", "partColors": ["#e5d7be", "#9e8e78", "#3c4b58", "#c97a66", "#ffe2a2"]},
            {"name": "geru_ochre", "partColors": ["#d4a872", "#96856f", "#34404c", "#a8563c", "#ffe2a2"]},
            {"name": "jaipur_pink", "partColors": ["#d88a76", "#a2927d", "#42505d", "#f0e4d2", "#ffe2a2"]},
            {"name": "weathered_cement", "partColors": ["#b8b0a4", "#8a7e6d", "#4a525a", "#7e786e", "#ffe2a2"]},
        ],
    })

    # 14. Compact 1-Storey Corner Shop / Gumti (3.1m x 3.1m)
    save_recipe({
        "id": "handmade_p5w6.bldg.compact_shop_1f",
        "label": "Jhotwara Compact 1-Storey Roadside Shop",
        "category": "handmade_p5w6",
        "tags": ["building", "commercial", "shop", "jhotwara", "exterior", "class:hero"],
        "bbox": [3.1, 3.6, 3.1],
        "materials": [
            {"tex": "walls_gates/plaster_chuna_white_a", "color": "#dfd1b4", "roughness": 0.88, "metalness": 0.0},
            {"tex": "handmade_p5w6/sandstone_plinth_a", "color": "#9c8d77", "roughness": 0.90, "metalness": 0.0},
            {"tex": "walls_gates/shutter_slats_a", "color": "#2f5d62", "roughness": 0.55, "metalness": 0.65},
            {"tex": "handmade_p5w6/shop_fascia_board_a", "color": "#266146", "roughness": 0.65, "metalness": 0.1},
            {"color": "#ffe8ad", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffbe5a", "emissiveIntensity": 1.0},
        ],
        "parts": [
            box([3.0, 0.35, 3.0], [0, 0.175, 0], 1),
            box([2.85, 2.85, 2.85], [0, 1.775, 0], 0),
            box([3.0, 0.22, 3.0], [0, 3.31, 0], 1),
            box([1.8, 2.1, 0.1], [0, 1.4, 1.45], 2),
            box([2.6, 0.55, 0.14], [0, 2.85, 1.48], 3),
            box([1.6, 0.22, 0.1], [0, 2.45, 1.48], 4),
        ],
        "variants": [
            {"name": "kirana_green", "partColors": ["#dfd1b4", "#9c8d77", "#2f5d62", "#266146", "#ffe8ad"]},
            {"name": "medical_blue", "partColors": ["#e6e2d8", "#9c8d77", "#354b66", "#1e4b8a", "#ffe8ad"]},
            {"name": "chai_marigold", "partColors": ["#e2be84", "#9c8d77", "#5a4232", "#c95b1e", "#ffe8ad"]},
            {"name": "hardware_red", "partColors": ["#ccbca6", "#9c8d77", "#4c3f3d", "#942b24", "#ffe8ad"]},
        ],
    })


if __name__ == "__main__":
    gen_textures()
    build_recipes()
    build_compact_buildings()
    print("Generated 6 textures and 12 handmade_p5w6 recipes.")
