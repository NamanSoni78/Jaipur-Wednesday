#!/usr/bin/env python3
"""
Authors the 16 bespoke 3D architectural, landmark, and ground recipes + 2 crisp
textures for Part 5 W14 (z19 — Civil Lines & Sindhi Camp Approach) in the
exclusive `handmade_p5w14` namespace.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
CAT_DIR = REPO / "public" / "assets" / "objects" / "catalog" / "handmade_p5w14"
TEX_DIR = REPO / "public" / "assets" / "objects" / "tex" / "handmade_p5w14"

sys.path.insert(0, str(REPO / "tools" / "objects"))
import _geom  # noqa: E402


def make_textures() -> None:
    TEX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Sindhi Camp RSRTC Bus Stand illuminated fascia board (512x128)
    im = Image.new("RGB", (512, 128), (158, 56, 46))
    dr = ImageDraw.Draw(im)
    # Decorative cream Jaipur border
    dr.rectangle([4, 4, 507, 123], outline=(245, 232, 206), width=4)
    dr.rectangle([12, 12, 499, 115], outline=(232, 188, 122), width=2)
    # Corner ornamental diamonds
    for cx, cy in [(26, 26), (485, 26), (26, 101), (485, 101)]:
        dr.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], fill=(245, 224, 170))
    # Load font if available
    font_lg = font_sm = None
    for fp in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if Path(fp).exists():
            font_lg = ImageFont.truetype(fp, 34)
            font_sm = ImageFont.truetype(fp, 18)
            break
    if font_lg is None:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()
    dr.text((256, 46), "SINDHI CAMP", fill=(255, 246, 224), font=font_lg, anchor="mm")
    dr.text((256, 88), "RSRTC INTERSTATE BUS TERMINAL  •  JAIPUR", fill=(255, 218, 148), font=font_sm, anchor="mm")
    im.save(TEX_DIR / "sindhi_camp_sign.png")

    # 2. Colonial Church Gothic Lancet Stained Glass (256x512)
    sg = Image.new("RGB", (256, 512), (24, 32, 48))
    dg = ImageDraw.Draw(sg)
    # Stone mullion border
    dg.rectangle([0, 0, 255, 511], outline=(218, 204, 182), width=12)
    # Warm leaded diamond glass panels
    palette = [(232, 168, 62), (208, 112, 54), (72, 126, 198), (244, 208, 112), (176, 64, 58)]
    step = 32
    for row, y in enumerate(range(16, 496, step)):
        for col, x in enumerate(range(16, 240, step)):
            c = palette[(row * 3 + col * 2) % len(palette)]
            dg.rectangle([x + 2, y + 2, x + step - 2, y + step - 2], fill=c, outline=(28, 24, 22), width=2)
    # Pointed gothic arch top mask & rose medallion
    dg.ellipse([76, 48, 180, 152], fill=(246, 216, 120), outline=(36, 28, 24), width=5)
    dg.ellipse([96, 68, 160, 132], fill=(196, 74, 56), outline=(36, 28, 24), width=3)
    dg.line([(128, 16), (128, 496)], fill=(30, 26, 24), width=6)
    dg.line([(16, 256), (240, 256)], fill=(30, 26, 24), width=5)
    sg.save(TEX_DIR / "church_stained_glass.png")


def compute_bbox(parts: list[dict]) -> list[float]:
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for p in parts:
        a = _geom.part_aabb(p)
        for i in range(3):
            mn[i] = min(mn[i], a.lo[i])
            mx[i] = max(mx[i], a.hi[i])
        m = p.get("mirror")
        if m == "x":
            mn[0] = min(mn[0], -a.hi[0])
            mx[0] = max(mx[0], -a.lo[0])
        elif m == "z":
            mn[2] = min(mn[2], -a.hi[2])
            mx[2] = max(mx[2], -a.lo[2])
    w = max(0.05, 2.0 * max(abs(mn[0]), abs(mx[0])))
    h = max(0.05, mx[1])
    d = max(0.05, 2.0 * max(abs(mn[2]), abs(mx[2])))
    return [round(w, 4), round(h, 4), round(d, 4)]


def make_lod1_lod2(parts: list[dict], max_l1: int, max_l2: int) -> tuple[list[dict], list[dict]]:
    # Sort parts by volume descending, keep largest parts within LOD tri budgets
    scored = sorted(
        [( _geom.part_volume(p), _geom.part_tri_count(p), i, p) for i, p in enumerate(parts)],
        key=lambda t: (-t[0], t[2]),
    )
    l1, t1 = [], 0
    for _, tris, _, p in scored:
        p_copy = dict(p)
        if p_copy.get("seg") and p_copy["seg"] > 8:
            p_copy["seg"] = max(6, p_copy["seg"] // 2)
            tris = _geom.part_tri_count(p_copy)
        if t1 + tris <= max_l1:
            l1.append(p_copy)
            t1 += tris
    l2, t2 = [], 0
    for _, tris, _, p in scored:
        if p.get("op") not in ("box", "cyl", "cone"):
            continue
        p_copy = dict(p)
        if p_copy.get("seg") and p_copy["seg"] > 6:
            p_copy["seg"] = 6
            tris = _geom.part_tri_count(p_copy)
        if t2 + tris <= max_l2:
            l2.append(p_copy)
            t2 += tris
    if not l2 and l1:
        l2 = [l1[0]]
    return l1, l2


def save_recipe(
    oid: str,
    label: str,
    tags: list[str],
    materials: list[dict],
    parts: list[dict],
    variants: list[dict] | None = None,
    anchors: dict | None = None,
) -> None:
    klass = "default"
    for t in tags:
        if t.startswith("class:"):
            k = t.split(":", 1)[1]
            if k in _geom.BUDGETS:
                klass = k
    _, b1, b2 = _geom.BUDGETS[klass]
    l1, l2 = make_lod1_lod2(parts, b1, b2)
    bbox = compute_bbox(parts)
    rec = {
        "v": 1,
        "id": oid,
        "category": "handmade_p5w14",
        "label": label,
        "tags": tags,
        "bbox": bbox,
        "materials": materials,
        "parts": parts,
        "lod1": l1,
        "lod2": l2,
    }
    if anchors:
        rec["anchors"] = anchors
    if variants:
        rec["variants"] = variants
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    (CAT_DIR / f"{oid}.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")


def box(w: float, h: float, d: float, x: float, y: float, z: float, mat: int, rot=None, mirror=None) -> dict:
    p: dict = {"op": "box", "size": [round(w, 4), round(h, 4), round(d, 4)], "pos": [round(x, 4), round(y, 4), round(z, 4)], "mat": mat}
    if rot:
        p["rot"] = rot
    if mirror:
        p["mirror"] = mirror
    return p


def cyl(rt: float, rb: float, h: float, x: float, y: float, z: float, mat: int, seg: int = 10) -> dict:
    return {"op": "cyl", "size": [round(rt, 4), round(rb, 4), round(h, 4)], "pos": [round(x, 4), round(y, 4), round(z, 4)], "mat": mat, "seg": seg}


def cone(r: float, h: float, x: float, y: float, z: float, mat: int, seg: int = 8) -> dict:
    return {"op": "cone", "size": [round(r, 4), round(h, 4)], "pos": [round(x, 4), round(y, 4), round(z, 4)], "mat": mat, "seg": seg}


# Shared Jaipur PBR material presets
MAT_PLASTER_CREAM = {"color": "#E6D8C0", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.86, "metalness": 0.0}
MAT_JAIPUR_PINK = {"color": "#C9755E", "tex": "heritage/sandstone_pink_a", "roughness": 0.84, "metalness": 0.0}
MAT_SANDSTONE_BUFF = {"color": "#D4B483", "tex": "heritage/sandstone_buff_a", "roughness": 0.85, "metalness": 0.0}
MAT_SANDSTONE_RED = {"color": "#A34838", "tex": "heritage/sandstone_red_a", "roughness": 0.86, "metalness": 0.0}
MAT_PLINTH_STONE = {"color": "#8E8478", "tex": "heritage/stepwell_stone_a", "roughness": 0.90, "metalness": 0.0}
MAT_CHUNA_WHITE = {"color": "#EFE8D8", "tex": "heritage/marble_makrana_a", "roughness": 0.78, "metalness": 0.0}
MAT_WOOD_TEAK = {"color": "#5C3A21", "tex": "heritage/wood_carved_haveli_a", "roughness": 0.76, "metalness": 0.0}
MAT_METAL_DARK = {"color": "#384047", "roughness": 0.55, "metalness": 0.55}
MAT_SLATE_ROOF = {"color": "#4C535B", "roughness": 0.82, "metalness": 0.1}
MAT_BRASS = {"color": "#D8A64A", "tex": "heritage/brass_gilded_a", "roughness": 0.32, "metalness": 0.82}
MAT_WIN_WARM = {"color": "#FFE0A3", "emissive": "#FFAF4A", "emissiveIntensity": 2.4, "roughness": 0.25, "metalness": 0.05}
MAT_SIGN_GLOW = {"color": "#FFF2D6", "emissive": "#FFBE5C", "emissiveIntensity": 2.8, "roughness": 0.35, "metalness": 0.0}
MAT_TUBE_GLOW = {"color": "#FFF9EC", "emissive": "#FFF2CC", "emissiveIntensity": 3.4, "roughness": 0.2, "metalness": 0.0}
MAT_KOTA_STONE = {"color": "#748078", "tex": "heritage/tile_court_a", "roughness": 0.82, "metalness": 0.0}
MAT_QUARTZITE = {"color": "#8A7D6B", "tex": "heritage/fort_rubble_a", "roughness": 0.93, "metalness": 0.0}
MAT_FASCIA_SINDHI = {"color": "#FFFFFF", "tex": "handmade_p5w14/sindhi_camp_sign", "emissive": "#E89852", "emissiveIntensity": 1.6, "roughness": 0.4, "metalness": 0.0}
MAT_STAINED_GLASS = {"color": "#FFFFFF", "tex": "handmade_p5w14/church_stained_glass", "emissive": "#FFAE48", "emissiveIntensity": 2.2, "roughness": 0.22, "metalness": 0.05}
MAT_GARDEN_TURF = {"color": "#4A6E3E", "roughness": 0.94, "metalness": 0.0}


def build_all() -> None:
    make_textures()

    # =========================================================================
    # 1. Civil Lines 2-Storey Colonial Kothi / Bungalow (8.4 x 7.2 x 7.4 m)
    # =========================================================================
    parts = [
        # Raised stone plinth + front steps
        box(8.4, 0.55, 7.2, 0, 0.275, 0, 1),
        box(3.2, 0.28, 0.9, 0, 0.14, 3.95, 1),
        # Main enclosed 2-storey volume
        box(7.8, 6.2, 5.4, 0, 3.65, -0.5, 0),
        # Front veranda roof slab & upper balcony balustrade
        box(7.8, 0.24, 1.8, 0, 3.65, 2.6, 2),
        box(7.8, 0.9, 0.18, 0, 4.22, 3.4, 2),
        # 4 colonial veranda columns
        cyl(0.18, 0.21, 3.0, -3.2, 2.05, 3.2, 2, seg=8),
        cyl(0.18, 0.21, 3.0, -1.1, 2.05, 3.2, 2, seg=8),
        cyl(0.18, 0.21, 3.0, 1.1, 2.05, 3.2, 2, seg=8),
        cyl(0.18, 0.21, 3.0, 3.2, 2.05, 3.2, 2, seg=8),
        # Teak entry door & ground/upper warm glowing windows (front & sides)
        box(1.4, 2.3, 0.14, 0, 1.7, 2.22, 3),
        box(1.2, 1.4, 0.12, -2.3, 2.0, 2.22, 4),
        box(1.2, 1.4, 0.12, 2.3, 2.0, 2.22, 4),
        box(1.2, 1.4, 0.12, -2.3, 5.1, 2.22, 4),
        box(1.2, 1.4, 0.12, 0.0, 5.1, 2.22, 4),
        box(1.2, 1.4, 0.12, 2.3, 5.1, 2.22, 4),
        # Side windows
        box(0.12, 1.3, 1.2, -3.92, 5.1, -0.5, 4),
        box(0.12, 1.3, 1.2, 3.92, 5.1, -0.5, 4),
        # Cornice band + rooftop parapet + water tank
        box(8.1, 0.26, 5.7, 0, 6.82, -0.5, 2),
        box(7.8, 0.65, 0.2, 0, 7.22, 2.1, 2),
        box(7.8, 0.65, 0.2, 0, 7.22, -3.1, 2),
        cyl(0.55, 0.55, 1.0, -2.2, 7.35, -1.8, 5, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.civil_kothi_2f.a",
        "Civil Lines 2F Colonial Kothi",
        ["class:detail", "building", "civil_lines", "colonial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM, MAT_METAL_DARK],
        parts,
        variants=[
            {"name": "cream_chuna", "partColors": ["#E6D8C0", None, "#F2ECE0", None, None, None]},
            {"name": "ochre_bungalow", "partColors": ["#DFC28E", None, "#EFE6D4", None, None, None]},
            {"name": "sandstone_buff", "partColors": ["#D4B483", None, "#EAE0CC", None, None, None]},
            {"name": "blush_heritage", "partColors": ["#D9A896", None, "#F0E8DA", None, None, None]},
        ],
    )

    # =========================================================================
    # 2. Civil Lines 1-Storey Colonial Bungalow (7.2 x 6.2 x 4.6 m)
    # =========================================================================
    parts = [
        box(7.2, 0.48, 6.2, 0, 0.24, 0, 1),
        box(6.6, 3.4, 4.6, 0, 2.18, -0.4, 0),
        box(4.2, 0.22, 1.6, 0, 3.55, 2.3, 2),
        cyl(0.16, 0.19, 3.0, -1.8, 1.98, 2.85, 2, seg=8),
        cyl(0.16, 0.19, 3.0, 1.8, 1.98, 2.85, 2, seg=8),
        box(1.3, 2.2, 0.14, 0, 1.58, 1.92, 3),
        box(1.1, 1.3, 0.12, -2.1, 2.0, 1.92, 4),
        box(1.1, 1.3, 0.12, 2.1, 2.0, 1.92, 4),
        box(6.9, 0.24, 4.9, 0, 3.98, -0.4, 2),
        box(6.6, 0.55, 0.18, 0, 4.35, 1.82, 2),
    ]
    save_recipe(
        "handmade_p5w14.bldg.civil_kothi_1f.a",
        "Civil Lines 1F Colonial Bungalow",
        ["class:default", "building", "civil_lines", "colonial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM],
        parts,
        variants=[
            {"name": "cream_lime", "partColors": ["#E8DCC6", None, "#F3EDE0", None, None]},
            {"name": "warm_ochre", "partColors": ["#DEC08A", None, "#EFE5D4", None, None]},
            {"name": "mint_plaster", "partColors": ["#C9D4C5", None, "#EFEAE0", None, None]},
            {"name": "jaipur_blush", "partColors": ["#D69B86", None, "#F1E8D9", None, None]},
        ],
    )

    # =========================================================================
    # 3. 2-Storey Commercial Shophouse (6.4 x 5.6 x 6.9 m)
    # =========================================================================
    parts = [
        box(6.4, 0.32, 5.6, 0, 0.16, 0, 1),
        box(6.2, 6.0, 5.2, 0, 3.32, -0.1, 0),
        # Ground shopfront glowing bay + illuminated signboard fascia
        box(4.6, 2.4, 0.18, 0, 1.52, 2.52, 4),
        box(5.6, 0.72, 0.24, 0, 3.22, 2.66, 5),
        # Upper projecting balcony + chhajja overhang + warm windows
        box(5.8, 0.2, 0.9, 0, 3.68, 2.85, 2),
        box(5.8, 0.85, 0.14, 0, 4.2, 3.22, 2),
        box(1.3, 1.35, 0.12, -1.6, 4.95, 2.52, 4),
        box(1.3, 1.35, 0.12, 1.6, 4.95, 2.52, 4),
        box(6.4, 0.22, 5.5, 0, 6.42, -0.1, 2),
        box(6.2, 0.55, 0.18, 0, 6.75, 2.4, 2),
    ]
    save_recipe(
        "handmade_p5w14.bldg.shophouse_2f.a",
        "Jaipur 2F Commercial Shophouse",
        ["class:default", "building", "commercial", "night_lit"],
        [MAT_SANDSTONE_BUFF, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM, MAT_SIGN_GLOW],
        parts,
        variants=[
            {"name": "terracotta_bazaar", "partColors": ["#CA7860", None, "#F0E5D3", None, None, "#FFD88A"]},
            {"name": "sandstone_market", "partColors": ["#D4B382", None, "#EFE7D6", None, None, "#FFE4A6"]},
            {"name": "cream_commercial", "partColors": ["#E2D4BC", None, "#F2ECE0", None, None, "#A8E0FF"]},
            {"name": "ochre_arcade", "partColors": ["#D8A96B", None, "#EFE5D0", None, None, "#FFB878"]},
        ],
    )

    # =========================================================================
    # 4. 3-Storey Sindhi Camp / Chandpole Transit Hotel Block (9.2 x 7.6 x 10.4 m)
    # =========================================================================
    parts = [
        box(9.2, 0.45, 7.6, 0, 0.225, 0, 1),
        box(8.8, 9.4, 6.8, 0, 5.15, -0.2, 0),
        # Ground reception portico & bright illuminated hotel fascia
        box(5.4, 0.28, 1.6, 0, 3.35, 3.6, 2),
        box(6.8, 0.9, 0.28, 0, 3.92, 3.5, 5),
        box(3.8, 2.5, 0.16, 0, 1.7, 3.22, 4),
        # 2nd & 3rd floor glowing guest window bands
        box(1.5, 1.35, 0.14, -2.7, 5.4, 3.22, 4),
        box(1.5, 1.35, 0.14, 0.0, 5.4, 3.22, 4),
        box(1.5, 1.35, 0.14, 2.7, 5.4, 3.22, 4),
        box(1.5, 1.35, 0.14, -2.7, 8.1, 3.22, 4),
        box(1.5, 1.35, 0.14, 0.0, 8.1, 3.22, 4),
        box(1.5, 1.35, 0.14, 2.7, 8.1, 3.22, 4),
        # Side windows
        box(0.14, 1.3, 1.4, -4.42, 5.4, 0.0, 4),
        box(0.14, 1.3, 1.4, 4.42, 5.4, 0.0, 4),
        box(0.14, 1.3, 1.4, -4.42, 8.1, 0.0, 4),
        box(0.14, 1.3, 1.4, 4.42, 8.1, 0.0, 4),
        # Roof cornice & parapet
        box(9.2, 0.28, 7.2, 0, 9.95, -0.2, 2),
        box(8.8, 0.6, 0.22, 0, 10.35, 3.1, 2),
    ]
    save_recipe(
        "handmade_p5w14.bldg.hotel_block_3f.a",
        "Sindhi Camp 3F Transit Hotel Block",
        ["class:default", "building", "hotel", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM, MAT_SIGN_GLOW],
        parts,
        variants=[
            {"name": "jaipur_pink_hotel", "partColors": ["#C9755E", None, "#F0E6D5", None, None, "#FFD684"]},
            {"name": "sandstone_lodge", "partColors": ["#D5B380", None, "#EFE7D6", None, None, "#B8E4FF"]},
            {"name": "cream_inn", "partColors": ["#E2D3BA", None, "#F4EDE0", None, None, "#FFC270"]},
            {"name": "terracotta_grand", "partColors": ["#BA624C", None, "#EFE4D0", None, None, "#FFE099"]},
        ],
    )

    # =========================================================================
    # 5. Purani Basti 2-Storey Jaipur-Pink Haveli (6.6 x 5.8 x 7.4 m)
    # =========================================================================
    parts = [
        box(6.6, 0.45, 5.8, 0, 0.225, 0, 1),
        box(6.2, 6.2, 5.2, 0, 3.55, -0.1, 0),
        # White chuna horizontal string courses
        box(6.35, 0.16, 5.35, 0, 3.55, -0.1, 2),
        box(6.45, 0.24, 5.45, 0, 6.72, -0.1, 2),
        # Carved teak haveli door
        box(1.5, 2.35, 0.16, 0, 1.62, 2.52, 3),
        # Projecting upper jharokha bay + chhajja
        box(2.2, 1.85, 0.72, 0, 5.0, 2.84, 0),
        box(2.5, 0.16, 0.92, 0, 6.0, 2.9, 2),
        box(1.5, 1.1, 0.12, 0, 5.05, 3.22, 4),
        # Flanking warm windows
        box(1.0, 1.2, 0.12, -2.0, 5.0, 2.52, 4),
        box(1.0, 1.2, 0.12, 2.0, 5.0, 2.52, 4),
        # Parapet + corner merlon crest
        box(6.2, 0.6, 0.2, 0, 7.1, 2.4, 0),
        box(6.2, 0.14, 0.24, 0, 7.44, 2.4, 2),
    ]
    save_recipe(
        "handmade_p5w14.bldg.purani_haveli_2f.a",
        "Purani Basti 2F Jaipur Pink Haveli",
        ["class:default", "building", "purani_basti", "haveli", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM],
        parts,
        variants=[
            {"name": "jaipur_pink_classic", "partColors": ["#C9755E", None, "#F2EAE0", None, None]},
            {"name": "deep_gerua", "partColors": ["#B8604A", None, "#EFE5D6", None, None]},
            {"name": "weathered_rose", "partColors": ["#D18A76", None, "#EFE6DA", None, None]},
            {"name": "old_ochre_pink", "partColors": ["#CFA07C", None, "#F1E8D8", None, None]},
        ],
    )

    # =========================================================================
    # 6. Compact 2-Storey Mohalla House (5.2 x 4.8 x 6.2 m)
    # =========================================================================
    parts = [
        box(5.2, 0.35, 4.8, 0, 0.175, 0, 1),
        box(4.9, 5.3, 4.4, 0, 3.0, 0, 0),
        box(1.2, 2.1, 0.14, -0.9, 1.4, 2.22, 3),
        box(1.1, 1.15, 0.12, 1.1, 1.8, 2.22, 4),
        box(1.1, 1.15, 0.12, -1.0, 4.3, 2.22, 4),
        box(1.1, 1.15, 0.12, 1.0, 4.3, 2.22, 4),
        box(5.1, 0.2, 4.6, 0, 5.75, 0, 2),
        box(4.9, 0.48, 0.18, 0, 6.08, 2.1, 0),
    ]
    save_recipe(
        "handmade_p5w14.bldg.mohalla_house_2f.a",
        "Jaipur 2F Mohalla House",
        ["class:default", "building", "mohalla", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_WARM],
        parts,
        variants=[
            {"name": "warm_lime", "partColors": ["#E0D1B8", None, "#EFE8DC", None, None]},
            {"name": "pink_wash", "partColors": ["#CE826D", None, "#F1E7DB", None, None]},
            {"name": "jaipur_ochre", "partColors": ["#D7B17A", None, "#EFE5D2", None, None]},
            {"name": "blue_mohalla", "partColors": ["#A4B8C4", None, "#EEF0EE", None, None]},
        ],
    )

    # =========================================================================
    # 7. Subhash Nagar Industrial Godown / Workshop (9.6 x 7.4 x 5.4 m)
    # =========================================================================
    parts = [
        box(9.6, 0.45, 7.4, 0, 0.225, 0, 1),
        box(9.2, 3.9, 6.8, 0, 2.4, 0, 0),
        # Corrugated pitched roof
        box(9.6, 0.22, 4.0, 0, 4.7, 1.75, 3, rot=[18, 0, 0]),
        box(9.6, 0.22, 4.0, 0, 4.7, -1.75, 3, rot=[-18, 0, 0]),
        # Rolling steel shutter bay + yard lamp
        box(3.4, 3.0, 0.16, 0, 1.95, 3.42, 2),
        box(1.2, 0.9, 0.12, -3.0, 2.6, 3.42, 4),
        box(1.2, 0.9, 0.12, 3.0, 2.6, 3.42, 4),
        box(1.8, 0.25, 0.25, 0, 3.85, 3.55, 4),
    ]
    save_recipe(
        "handmade_p5w14.bldg.godown_shed.a",
        "Subhash Nagar Industrial Godown",
        ["class:default", "building", "industrial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_METAL_DARK, MAT_SLATE_ROOF, MAT_WIN_WARM],
        parts,
        variants=[
            {"name": "weathered_cement", "partColors": ["#C9C1B4", None, "#4A545C", "#5B636B", None]},
            {"name": "ochre_depot", "partColors": ["#D4B68A", None, "#3D4952", "#6A4E44", None]},
            {"name": "terracotta_mill", "partColors": ["#C6866E", None, "#424B52", "#525A62", None]},
        ],
    )

    # =========================================================================
    # 8. HERO: Colonial Church on Shyam Marg (c5_13) (12 x 18 x 16.8 m)
    # =========================================================================
    parts = [
        # Raised dressed-stone plinth & broad entrance steps
        box(12.0, 0.8, 17.6, 0, 0.4, 0, 1),
        box(5.6, 0.4, 1.6, 0, 0.2, 9.4, 1),
        # Full enclosed nave + transept walls (solid masonry!)
        box(9.6, 7.2, 14.0, 0, 4.4, -0.6, 0),
        box(11.6, 6.4, 5.2, 0, 4.0, -2.0, 0),
        # Side buttresses (6 total)
        box(0.7, 6.6, 0.8, -5.0, 4.1, 3.6, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, 3.6, 2),
        box(0.7, 6.6, 0.8, -5.0, 4.1, -0.2, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, -0.2, 2),
        box(0.7, 6.6, 0.8, -5.0, 4.1, -5.4, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, -5.4, 2),
        # Pitched slate-grey gothic nave roof
        box(5.8, 0.3, 14.4, -2.4, 9.1, -0.6, 3, rot=[0, 0, 32]),
        box(5.8, 0.3, 14.4, 2.4, 9.1, -0.6, 3, rot=[0, 0, -32]),
        # Square bell tower rising cleanly from front nave
        box(4.2, 10.6, 4.2, 0, 6.1, 5.6, 0),
        box(4.6, 0.35, 4.6, 0, 11.4, 5.6, 2),
        # Tapered octagonal spire + gilded brass cross
        cone(2.1, 4.6, 0, 13.85, 5.6, 3, seg=8),
        box(0.18, 1.4, 0.18, 0, 16.5, 5.6, 4),
        box(0.85, 0.18, 0.18, 0, 16.7, 5.6, 4),
        # Grand teak arched double entry door + glowing gothic stained-glass lancets
        box(2.4, 3.4, 0.2, 0, 2.5, 7.75, 5),
        box(1.8, 2.8, 0.18, 0, 7.6, 7.75, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, 1.7, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, 1.7, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, -2.0, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, -2.0, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, -5.8, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, -5.8, 6),
    ]
    save_recipe(
        "handmade_p5w14.landmark.colonial_church.main",
        "Civil Lines Colonial Church (Shyam Marg)",
        ["class:hero", "landmark", "church", "civil_lines", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_SLATE_ROOF, MAT_BRASS, MAT_WOOD_TEAK, MAT_STAINED_GLASS],
        parts,
    )

    # =========================================================================
    # 9. HERO: Sindhi Camp Interstate Bus Terminal Hall (c8_13) (24 x 12 x 8.6 m)
    # =========================================================================
    parts = [
        # Broad Kota-stone passenger concourse plinth
        box(24.0, 0.55, 12.0, 0, 0.275, 0, 1),
        # Main terracotta-pink & sandstone ticketing hall
        box(22.0, 6.2, 8.2, 0, 3.65, -1.2, 0),
        # White Jaipur cornice & horizontal architectural bands
        box(22.6, 0.3, 8.6, 0, 6.85, -1.2, 2),
        box(22.0, 0.85, 0.26, 0, 7.4, 2.9, 0),
        # Dramatic cantilevered concrete arrival/departure canopy over concourse
        box(23.6, 0.42, 4.6, 0, 5.2, 4.2, 2),
        # 5 steel/sandstone support piers along concourse edge
        box(0.55, 4.6, 0.55, -10.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, -5.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 0.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 5.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 10.0, 2.8, 5.4, 3),
        # Illuminated SINDHI CAMP RSRTC fascia signboard mounted above canopy
        box(11.0, 2.2, 0.35, 0, 6.65, 6.3, 4),
        # Warm glowing ticket counter windows & waiting hall glazing
        box(3.8, 2.4, 0.16, -7.2, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, -2.4, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, 2.4, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, 7.2, 2.1, 2.94, 5),
        # Under-canopy fluorescent strip lights
        box(18.0, 0.12, 0.35, 0, 4.94, 4.4, 6),
    ]
    save_recipe(
        "handmade_p5w14.landmark.sindhi_terminal.main",
        "Sindhi Camp RSRTC Interstate Bus Terminal",
        ["class:hero", "landmark", "transit", "sindhi_camp", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_KOTA_STONE, MAT_CHUNA_WHITE, MAT_SANDSTONE_BUFF, MAT_FASCIA_SINDHI, MAT_WIN_WARM, MAT_TUBE_GLOW],
        parts,
    )

    # =========================================================================
    # 10. HERO: RSRTC Bus Bay Platform Canopy (c8_13) (12 x 4.4 x 4.6 m)
    # =========================================================================
    parts = [
        # Raised concrete boarding platform island
        box(12.0, 0.28, 3.8, 0, 0.14, 0, 1),
        # Cantilevered roof deck
        box(12.0, 0.22, 4.2, 0, 4.35, 0.2, 2),
        # Terracotta fascia trim
        box(12.1, 0.42, 0.16, 0, 4.45, 2.3, 0),
        # 3 steel H-columns
        box(0.28, 4.0, 0.28, -4.6, 2.28, -0.6, 3),
        box(0.28, 4.0, 0.28, 0.0, 2.28, -0.6, 3),
        box(0.28, 4.0, 0.28, 4.6, 2.28, -0.6, 3),
        # Waiting benches along platform
        box(3.4, 0.48, 0.65, -2.3, 0.52, -0.3, 3),
        box(3.4, 0.48, 0.65, 2.3, 0.52, -0.3, 3),
        # Bright under-canopy tube light
        box(9.6, 0.1, 0.25, 0, 4.2, 0.4, 4),
    ]
    save_recipe(
        "handmade_p5w14.landmark.bus_bay_canopy.a",
        "RSRTC Bus Bay Boarding Canopy",
        ["class:default", "transit", "sindhi_camp", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_KOTA_STONE, MAT_SLATE_ROOF, MAT_METAL_DARK, MAT_TUBE_GLOW],
        parts,
    )

    # =========================================================================
    # 11. HERO: SSG Pareek PG College Main Wing (c7_13) (20 x 10 x 9.6 m)
    # =========================================================================
    parts = [
        box(20.0, 0.65, 10.0, 0, 0.325, 0, 1),
        box(19.0, 7.6, 8.2, 0, 4.45, -0.4, 0),
        # Central projecting pediment portico
        box(6.8, 8.6, 1.8, 0, 4.95, 4.1, 2),
        box(7.2, 0.35, 2.2, 0, 9.3, 4.1, 3),
        # 6 institutional sandstone columns across front colonnade
        cyl(0.24, 0.28, 3.6, -7.8, 2.45, 4.2, 2, seg=8),
        cyl(0.24, 0.28, 3.6, -4.6, 2.45, 4.2, 2, seg=8),
        cyl(0.24, 0.28, 3.6, -1.6, 2.45, 4.7, 2, seg=8),
        cyl(0.24, 0.28, 3.6, 1.6, 2.45, 4.7, 2, seg=8),
        cyl(0.24, 0.28, 3.6, 4.6, 2.45, 4.2, 2, seg=8),
        cyl(0.24, 0.28, 3.6, 7.8, 2.45, 4.2, 2, seg=8),
        # Continuous chhajja & parapet
        box(19.6, 0.26, 9.0, 0, 8.35, -0.4, 3),
        box(19.0, 0.75, 0.22, 0, 8.85, 3.7, 0),
        # Warm glowing classroom windows (ground + upper floor)
        box(1.8, 1.6, 0.14, -6.2, 2.5, 3.74, 4),
        box(1.8, 1.6, 0.14, 6.2, 2.5, 3.74, 4),
        box(1.8, 1.6, 0.14, -6.2, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, -2.8, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, 2.8, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, 6.2, 6.2, 3.74, 4),
        box(2.2, 2.0, 0.16, 0, 6.4, 5.04, 4),
    ]
    save_recipe(
        "handmade_p5w14.landmark.pareek_college.main",
        "SSG Pareek PG College Institutional Block",
        ["class:hero", "landmark", "institutional", "night_lit"],
        [MAT_SANDSTONE_BUFF, MAT_PLINTH_STONE, MAT_PLASTER_CREAM, MAT_CHUNA_WHITE, MAT_WIN_WARM],
        parts,
    )

    # =========================================================================
    # 12. HERO: Shri Radha Gopinath Ji Mandir (c9_13) (10 x 12 x 13.6 m)
    # =========================================================================
    parts = [
        # Stepped Karauli-sandstone jagati plinth
        box(10.0, 0.65, 12.0, 0, 0.325, 0, 1),
        box(8.8, 0.55, 10.6, 0, 0.925, 0, 1),
        # Enclosed pink-sandstone garbhagriha sanctum
        box(5.6, 4.8, 5.6, 0, 3.6, -1.6, 0),
        # Pillared mandapa porch
        box(6.4, 0.36, 4.4, 0, 5.3, 3.0, 2),
        cyl(0.22, 0.25, 3.9, -2.6, 3.15, 4.7, 2, seg=8),
        cyl(0.22, 0.25, 3.9, 2.6, 3.15, 4.7, 2, seg=8),
        cyl(0.22, 0.25, 3.9, -2.6, 3.15, 2.0, 2, seg=8),
        cyl(0.22, 0.25, 3.9, 2.6, 3.15, 2.0, 2, seg=8),
        # Mandapa domed roof
        cone(2.6, 2.2, 0, 6.55, 3.0, 0, seg=8),
        # Tiered Nagara shikhara rising cleanly from garbhagriha roof
        box(4.8, 1.4, 4.8, 0, 6.7, -1.6, 0),
        box(3.8, 1.5, 3.8, 0, 8.15, -1.6, 0),
        box(2.7, 1.6, 2.7, 0, 9.7, -1.6, 0),
        box(1.7, 1.4, 1.7, 0, 11.2, -1.6, 0),
        # Amalaka + gilded brass kalash finial
        cyl(1.0, 1.0, 0.42, 0, 12.1, -1.6, 2, seg=10),
        cone(0.45, 1.1, 0, 12.85, -1.6, 3, seg=8),
        # Warm glowing sanctum doorway
        box(1.9, 2.8, 0.18, 0, 2.6, 1.24, 4),
    ]
    save_recipe(
        "handmade_p5w14.landmark.gopinath_mandir.main",
        "Shri Radha Gopinath Ji Mandir (Purani Basti)",
        ["class:hero", "landmark", "temple", "purani_basti", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_SANDSTONE_RED, MAT_SANDSTONE_BUFF, MAT_BRASS, MAT_WIN_WARM],
        parts,
    )

    # =========================================================================
    # 13. HERO: Headgevar Circle Pavilion Monument (c6_12) (9 x 9 x 4.8 m)
    # =========================================================================
    parts = [
        # Circular stepped sandstone plinth & planter ring
        cyl(4.4, 4.6, 0.35, 0, 0.175, 0, 1, seg=16),
        cyl(3.8, 3.9, 0.32, 0, 0.51, 0, 4, seg=16),
        cyl(2.1, 2.3, 0.55, 0, 0.94, 0, 0, seg=12),
        # Central heritage fluted sandstone pillar + warm globe lantern
        cyl(0.45, 0.58, 2.7, 0, 2.56, 0, 2, seg=10),
        cyl(0.7, 0.55, 0.25, 0, 4.02, 0, 0, seg=10),
        {"op": "sphere", "size": [0.42], "pos": [0, 4.5, 0], "mat": 3, "seg": 10},
    ]
    save_recipe(
        "handmade_p5w14.landmark.headgevar_pavilion.main",
        "Headgevar Circle Heritage Monument",
        ["class:detail", "landmark", "civil_lines", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_SANDSTONE_BUFF, MAT_CHUNA_WHITE, MAT_TUBE_GLOW, MAT_GARDEN_TURF],
        parts,
    )

    # =========================================================================
    # 14. GROUND: Dressed Kota-Stone 10x10m Forecourt Plaza Slab
    # =========================================================================
    parts = [
        box(10.0, 0.14, 10.0, 0, 0.07, 0, 0),
        box(10.0, 0.16, 0.32, 0, 0.08, 4.84, 1),
        box(10.0, 0.16, 0.32, 0, 0.08, -4.84, 1),
    ]
    save_recipe(
        "handmade_p5w14.ground.plaza_kota_10x10.a",
        "Dressed Kota-Stone Plaza Slab (10x10m)",
        ["class:default", "ground", "plaza", "paving"],
        [MAT_KOTA_STONE, MAT_SANDSTONE_BUFF],
        parts,
        variants=[
            {"name": "kota_sandstone", "partColors": ["#76827A", "#D4B483"]},
            {"name": "sandstone_court", "partColors": ["#C9A880", "#A65A48"]},
            {"name": "jaipur_pink_plaza", "partColors": ["#C48674", "#E6D5BE"]},
        ],
    )

    # =========================================================================
    # 15. GROUND: Battered Quartzite Retaining Wall (6 x 1.2 x 2.4 m)
    # =========================================================================
    parts = [
        box(6.0, 1.3, 1.2, 0, 0.65, 0, 0),
        box(6.0, 0.9, 0.9, 0, 1.75, -0.1, 0),
        box(6.1, 0.18, 1.05, 0, 2.29, -0.1, 1),
    ]
    save_recipe(
        "handmade_p5w14.ground.retaining_wall_6m.a",
        "Nahargarh Foothill Quartzite Retaining Wall (6m)",
        ["class:default", "ground", "retaining_wall"],
        [MAT_QUARTZITE, MAT_SANDSTONE_BUFF],
        parts,
    )

    # =========================================================================
    # 16. GROUND/WALL: Continuous Civil Lines Compound Wall (6 x 0.45 x 2.1 m)
    # =========================================================================
    parts = [
        box(6.0, 0.35, 0.45, 0, 0.175, 0, 1),
        box(5.6, 1.55, 0.32, 0, 1.125, 0, 0),
        box(0.5, 1.95, 0.5, -2.75, 1.125, 0, 2),
        box(0.5, 1.95, 0.5, 2.75, 1.125, 0, 2),
        box(6.05, 0.14, 0.42, 0, 1.97, 0, 2),
    ]
    save_recipe(
        "handmade_p5w14.ground.compound_wall_6m.a",
        "Civil Lines Continuous Compound Wall (6m)",
        ["class:default", "wall", "civil_lines"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE],
        parts,
        variants=[
            {"name": "cream_lime", "partColors": ["#E6D8C0", None, "#F2ECE0"]},
            {"name": "jaipur_pink", "partColors": ["#C9755E", None, "#F0E6D6"]},
            {"name": "buff_sandstone", "partColors": ["#D4B483", None, "#EFE5D4"]},
        ],
    )


    # 17. Compact 2F Mohalla House (3.0 x 5.4 x 2.8m) — fits tight Purani Basti / Jhotbara plots at scale [0.86..1.14]
    cm_mats = [
        {"color": "#D4848E", "tex": "heritage/sandstone_pink_a", "roughness": 0.88, "metalness": 0.0},
        {"color": "#EFE6D6", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.85, "metalness": 0.0},
        {"color": "#6E5A4B", "tex": "heritage/stepwell_stone_a", "roughness": 0.90, "metalness": 0.0},
        {"color": "#FFE0A0", "roughness": 0.30, "metalness": 0.0, "emissive": "#FFBE55", "emissiveIntensity": 2.2},
    ]
    cm_parts = [
        box(3.0, 0.35, 2.8, 0.0, 0.175, 0.0, 2),       # stone plinth
        box(2.85, 4.75, 2.65, 0.0, 2.725, 0.0, 0),     # 2F main enclosed mass
        box(3.0, 0.18, 2.8, 0.0, 5.19, 0.0, 1),        # roof cornice
        box(2.9, 0.28, 0.14, 0.0, 5.42, 1.33, 1),      # front parapet
        box(2.9, 0.28, 0.14, 0.0, 5.42, -1.33, 1),     # rear parapet
        box(0.14, 0.28, 2.6, 1.38, 5.42, 0.0, 1),      # right parapet
        box(0.14, 0.28, 2.6, -1.38, 5.42, 0.0, 1),     # left parapet
        box(2.6, 0.12, 0.38, 0.0, 2.82, 1.44, 1),      # projecting chajja
        box(1.1, 1.9, 0.10, 0.0, 1.30, 1.35, 2),       # ground shop door
        box(0.65, 0.95, 0.08, -0.68, 3.85, 1.35, 3),   # upper left warm window
        box(0.65, 0.95, 0.08, 0.68, 3.85, 1.35, 3),    # upper right warm window
        box(0.65, 0.95, 0.08, 0.0, 3.85, -1.35, 3),    # rear warm window
    ]
    cm_vars = [
        {"name": "jaipur_pink", "partColors": ["#D4848E", "#EFE6D6", "#6E5A4B", "#FFE0A0"]},
        {"name": "warm_ochre", "partColors": ["#D8B178", "#F2EAD8", "#6E5A4B", "#FFE0A0"]},
        {"name": "chuna_cream", "partColors": ["#E6DEC8", "#D4B896", "#6E5A4B", "#FFE0A0"]},
        {"name": "terracotta", "partColors": ["#C27264", "#EFE6D6", "#6E5A4B", "#FFE0A0"]},
    ]
    save_recipe(
        "handmade_p5w14.bldg.compact_mohalla_2f.a",
        "Compact 2F Mohalla House",
        ["class:default", "building", "purani_basti", "night_lit"],
        cm_mats,
        cm_parts,
        variants=cm_vars,
    )

    # 18. Tiny 1F Roadside Shop / Kiosk (2.1 x 3.2 x 1.9m) — fits ultra-compact footprints at scale [0.86..1.14]
    tk_mats = [
        {"color": "#DEC9A8", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.86, "metalness": 0.0},
        {"color": "#9E4E44", "tex": "heritage/sandstone_pink_a", "roughness": 0.84, "metalness": 0.0},
        {"color": "#4F5A62", "roughness": 0.55, "metalness": 0.45},
        {"color": "#FFE3A8", "roughness": 0.25, "metalness": 0.0, "emissive": "#FFC25C", "emissiveIntensity": 2.4},
    ]
    tk_parts = [
        box(2.1, 0.24, 1.9, 0.0, 0.12, 0.0, 1),        # stone base
        box(2.0, 2.70, 1.8, 0.0, 1.59, 0.0, 0),        # enclosed shop box
        box(2.1, 0.18, 1.9, 0.0, 3.03, 0.0, 1),        # cornice roof
        box(1.9, 0.10, 0.34, 0.0, 2.58, 1.04, 1),      # front overhang
        box(1.35, 1.75, 0.08, 0.0, 1.15, 0.92, 2),     # corrugated shutter
        box(1.65, 0.36, 0.08, 0.0, 2.30, 0.94, 3),     # illuminated shop signboard
    ]
    tk_vars = [
        {"name": "cream_red", "partColors": ["#DEC9A8", "#9E4E44", "#4F5A62", "#FFE3A8"]},
        {"name": "jaipur_pink", "partColors": ["#D68892", "#EFE6D6", "#4F5A62", "#FFE3A8"]},
        {"name": "mint_plaster", "partColors": ["#C2D4C8", "#8B6E5B", "#4F5A62", "#FFE3A8"]},
        {"name": "ochre_shop", "partColors": ["#D8B474", "#8F4A3E", "#4F5A62", "#FFE3A8"]},
    ]
    save_recipe(
        "handmade_p5w14.bldg.tiny_kiosk_1f.a",
        "Compact 1F Roadside Shop",
        ["class:default", "building", "commercial", "night_lit"],
        tk_mats,
        tk_parts,
        variants=tk_vars,
    )

    print("Authored 18 handmade_p5w14 recipes + 2 textures successfully.")


if __name__ == "__main__":
    build_all()
