#!/usr/bin/env python3
"""
Authors the 19 bespoke GTA-6-grade 3D architectural, landmark, and ground recipes
+ 8 crisp procedural textures for Part 5 W14 (z19 — Civil Lines & Sindhi Camp Approach)
in the exclusive `handmade_p5w14` namespace.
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


def _load_fonts(lg_sz: int, sm_sz: int):
    for fp in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if Path(fp).exists():
            return ImageFont.truetype(fp, lg_sz), ImageFont.truetype(fp, sm_sz)
    d = ImageFont.load_default()
    return d, d


def make_textures() -> None:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    font_lg, font_sm = _load_fonts(34, 18)
    font_md, font_xs = _load_fonts(28, 16)

    # 1. Sindhi Camp RSRTC Bus Stand illuminated fascia board (512x128)
    im = Image.new("RGB", (512, 128), (158, 56, 46))
    dr = ImageDraw.Draw(im)
    dr.rectangle([4, 4, 507, 123], outline=(245, 232, 206), width=4)
    dr.rectangle([12, 12, 499, 115], outline=(232, 188, 122), width=2)
    for cx, cy in [(26, 26), (485, 26), (26, 101), (485, 101)]:
        dr.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], fill=(245, 224, 170))
    dr.text((256, 46), "SINDHI CAMP", fill=(255, 246, 224), font=font_lg, anchor="mm")
    dr.text((256, 88), "RSRTC INTERSTATE BUS TERMINAL  •  JAIPUR", fill=(255, 218, 148), font=font_sm, anchor="mm")
    im.save(TEX_DIR / "sindhi_camp_sign.png")

    # 2. Colonial Church Gothic Lancet Stained Glass (256x512)
    sg = Image.new("RGB", (256, 512), (24, 32, 48))
    dg = ImageDraw.Draw(sg)
    dg.rectangle([0, 0, 255, 511], outline=(218, 204, 182), width=12)
    palette = [(232, 168, 62), (208, 112, 54), (72, 126, 198), (244, 208, 112), (176, 64, 58)]
    step = 32
    for row, y in enumerate(range(16, 496, step)):
        for col, x in enumerate(range(16, 240, step)):
            c = palette[(row * 3 + col * 2) % len(palette)]
            dg.rectangle([x + 2, y + 2, x + step - 2, y + step - 2], fill=c, outline=(28, 24, 22), width=2)
    dg.ellipse([76, 48, 180, 152], fill=(246, 216, 120), outline=(36, 28, 24), width=5)
    dg.ellipse([96, 68, 160, 132], fill=(196, 74, 56), outline=(36, 28, 24), width=3)
    dg.line([(128, 16), (128, 496)], fill=(30, 26, 24), width=6)
    dg.line([(16, 256), (240, 256)], fill=(30, 26, 24), width=5)
    sg.save(TEX_DIR / "church_stained_glass.png")

    # 3. Realistic 6-Pane Mullioned Teak Window with Warm Interior Glow & Drapes (256x256)
    wn = Image.new("RGB", (256, 256), (56, 36, 24))
    dw = ImageDraw.Draw(wn)
    # Outer stone/plaster reveal trim
    dw.rectangle([0, 0, 255, 255], outline=(218, 204, 184), width=10)
    dw.rectangle([10, 10, 245, 245], outline=(74, 46, 28), width=12)
    # 2x3 panes with depth gradient (darker at top, warm amber lamp glow in center/bottom)
    pane_x = [(24, 122), (134, 232)]
    pane_y = [(24, 92), (102, 168), (178, 232)]
    for r_i, (y0, y1) in enumerate(pane_y):
        for c_i, (x0, x1) in enumerate(pane_x):
            base_col = (196, 154, 94) if r_i == 0 else ((238, 196, 122) if r_i == 1 else (218, 174, 106))
            dw.rectangle([x0, y0, x1, y1], fill=base_col, outline=(48, 30, 20), width=3)
            # Subtle warm highlight + window pane specular diagonal
            dw.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], fill=(min(255, base_col[0] + 18), min(255, base_col[1] + 14), min(255, base_col[2] + 8)))
            # Side curtain fold on outer edges
            if c_i == 0:
                dw.rectangle([x0, y0, x0 + 18, y1], fill=(122, 62, 52))
            else:
                dw.rectangle([x1 - 18, y0, x1, y1], fill=(122, 62, 52))
    # Iron security grille bars (classic Jaipur window detail)
    for gx in range(44, 224, 24):
        dw.line([(gx, 22), (gx, 234)], fill=(38, 34, 32), width=2)
    for gy in (58, 134, 206):
        dw.line([(22, gy), (234, gy)], fill=(38, 34, 32), width=2)
    # Central wooden stile & transom
    dw.rectangle([122, 18, 134, 238], fill=(66, 40, 24))
    dw.rectangle([18, 92, 238, 102], fill=(66, 40, 24))
    dw.rectangle([18, 168, 238, 178], fill=(66, 40, 24))
    wn.save(TEX_DIR / "window_mullion_warm.png")

    # 4. Jaipur Pink Sandstone Arched Jaali Window (256x256)
    jl = Image.new("RGB", (256, 256), (186, 108, 88))
    dj = ImageDraw.Draw(jl)
    dj.rectangle([0, 0, 255, 255], outline=(238, 224, 204), width=10)
    dj.rectangle([12, 12, 243, 243], outline=(156, 82, 66), width=8)
    # Warm glowing recessed arch interior
    dj.pieslice([28, 24, 228, 180], 180, 360, fill=(242, 194, 112))
    dj.rectangle([28, 100, 228, 232], fill=(232, 182, 102))
    # Sandstone jaali diamond lattice overlay
    for d in range(-220, 260, 22):
        dj.line([(28, 100 + d), (228, 100 + d + 200)], fill=(176, 98, 78), width=5)
        dj.line([(228, 100 + d), (28, 100 + d + 200)], fill=(176, 98, 78), width=5)
    # Crisp white chuna arch outline
    dj.arc([28, 24, 228, 180], 180, 360, fill=(244, 232, 214), width=6)
    dj.rectangle([20, 228, 236, 244], fill=(164, 90, 74))
    jl.save(TEX_DIR / "jaali_arch_warm.png")

    # 5. Corrugated Steel Shop Rolling Shutter (256x256)
    sh = Image.new("RGB", (256, 256), (92, 106, 114))
    ds = ImageDraw.Draw(sh)
    for y in range(0, 256, 12):
        ds.rectangle([0, y, 255, y + 5], fill=(116, 130, 138))
        ds.rectangle([0, y + 6, 255, y + 11], fill=(74, 86, 94))
        ds.line([(0, y + 11), (255, y + 11)], fill=(52, 60, 66), width=1)
    # Painted Jaipur shopfront shutter stripe & lock plate
    ds.rectangle([0, 96, 255, 148], fill=(168, 68, 54))
    ds.rectangle([8, 102, 247, 142], outline=(242, 226, 194), width=2)
    ds.rectangle([108, 212, 148, 236], fill=(46, 50, 54), outline=(28, 30, 34), width=2)
    ds.rectangle([16, 0, 24, 255], fill=(64, 72, 78))
    ds.rectangle([232, 0, 240, 255], fill=(64, 72, 78))
    sh.save(TEX_DIR / "shop_shutter_rolled.png")

    # 6. Jaipur Bazaar Illuminated Shop Signboard (512x128)
    sb = Image.new("RGB", (512, 128), (186, 62, 46))
    dsb = ImageDraw.Draw(sb)
    dsb.rectangle([4, 4, 507, 123], outline=(248, 232, 196), width=4)
    dsb.rectangle([12, 12, 499, 115], fill=(154, 44, 34), outline=(240, 192, 108), width=2)
    dsb.text((256, 46), "JAIPUR EMPORIUM", fill=(255, 244, 212), font=font_lg, anchor="mm")
    dsb.text((256, 88), "SANGANERI TEXTILES  •  JEWELLERY  •  SWEETS", fill=(255, 216, 136), font=font_xs, anchor="mm")
    sb.save(TEX_DIR / "shop_sign_jaipur.png")

    # 7. Station Road / Sindhi Camp Hotel Fascia Sign (512x128)
    hb = Image.new("RGB", (512, 128), (34, 56, 88))
    dhb = ImageDraw.Draw(hb)
    dhb.rectangle([4, 4, 507, 123], outline=(246, 206, 112), width=5)
    dhb.rectangle([14, 14, 497, 113], outline=(238, 124, 86), width=2)
    dhb.text((256, 46), "HOTEL PINK PALACE", fill=(255, 242, 194), font=font_lg, anchor="mm")
    dhb.text((256, 88), "DELUXE A/C ROOMS  •  RESTAURANT  •  24x7", fill=(182, 230, 255), font=font_xs, anchor="mm")
    hb.save(TEX_DIR / "hotel_sign_jaipur.png")

    # 8. SSG Pareek College Carved Sandstone Lintel Sign (512x128)
    pc = Image.new("RGB", (512, 128), (208, 174, 126))
    dpc = ImageDraw.Draw(pc)
    dpc.rectangle([4, 4, 507, 123], outline=(132, 72, 54), width=5)
    dpc.rectangle([12, 12, 499, 115], outline=(244, 234, 212), width=2)
    dpc.text((256, 46), "S.S.G. PAREEK P.G. COLLEGE", fill=(116, 42, 30), font=font_md, anchor="mm")
    dpc.text((256, 88), "BANI PARK  •  JAIPUR  •  ESTD. 1906", fill=(142, 66, 46), font=font_sm, anchor="mm")
    pc.save(TEX_DIR / "pareek_college_sign.png")

    # 9. RSRTC Bus Illuminated Destination Board (256x64)
    bd = Image.new("RGB", (256, 64), (24, 28, 36))
    dbd = ImageDraw.Draw(bd)
    dbd.rectangle([2, 2, 253, 61], outline=(232, 168, 56), width=3)
    dbd.text((128, 22), "JAIPUR - DELHI", fill=(255, 212, 92), font=font_sm, anchor="mm")
    dbd.text((128, 46), "RSRTC EXPRESS", fill=(255, 138, 92), font=font_xs, anchor="mm")
    bd.save(TEX_DIR / "rsrtc_bus_dest.png")

    # 10. Heritage Warm Illuminated Clock Face (256x256)
    cf = Image.new("RGB", (256, 256), (48, 38, 32))
    dcf = ImageDraw.Draw(cf)
    dcf.ellipse([10, 10, 246, 246], fill=(248, 236, 198), outline=(182, 132, 54), width=12)
    dcf.ellipse([24, 24, 232, 232], outline=(92, 68, 44), width=3)
    for h in range(12):
        ang = math.radians(h * 30 - 90)
        x1, y1 = 128 + int(84 * math.cos(ang)), 128 + int(84 * math.sin(ang))
        x2, y2 = 128 + int(98 * math.cos(ang)), 128 + int(98 * math.sin(ang))
        dcf.line([(x1, y1), (x2, y2)], fill=(38, 32, 28), width=5 if h % 3 == 0 else 3)
    dcf.line([(128, 128), (128, 66)], fill=(28, 24, 22), width=7)
    dcf.line([(128, 128), (180, 114)], fill=(28, 24, 22), width=5)
    dcf.ellipse([120, 120, 136, 136], fill=(168, 54, 42))
    cf.save(TEX_DIR / "clock_face_warm.png")

    # 11. Carved Jaipur Burma-Teak Double Door with Brass Studs & Sandstone Frame (256x384)
    dr_im = Image.new("RGB", (256, 384), (78, 46, 28))
    ddr = ImageDraw.Draw(dr_im)
    ddr.rectangle([0, 0, 255, 383], outline=(218, 198, 168), width=14)
    ddr.rectangle([14, 14, 241, 376], outline=(46, 26, 16), width=8)
    for lx0, lx1 in [(24, 122), (134, 232)]:
        ddr.rectangle([lx0, 26, lx1, 370], fill=(92, 54, 32), outline=(52, 30, 18), width=4)
        ddr.pieslice([lx0 + 10, 38, lx1 - 10, 118], 180, 360, fill=(116, 70, 42), outline=(58, 34, 20), width=3)
        ddr.rectangle([lx0 + 10, 78, lx1 - 10, 188], fill=(112, 66, 38), outline=(58, 34, 20), width=3)
        ddr.rectangle([lx0 + 10, 210, lx1 - 10, 348], fill=(108, 64, 36), outline=(58, 34, 20), width=3)
        ddr.rectangle([lx0 + 20, 224, lx1 - 20, 334], outline=(146, 94, 56), width=2)
        for sy in (198, 356):
            for sx in range(lx0 + 18, lx1 - 12, 22):
                ddr.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(224, 178, 78), outline=(92, 64, 24), width=1)
    ddr.rectangle([122, 22, 134, 372], fill=(64, 36, 20))
    for kx in (106, 150):
        ddr.ellipse([kx - 9, 186, kx + 9, 204], outline=(232, 188, 86), width=4)
        ddr.ellipse([kx - 5, 176, kx + 5, 186], fill=(214, 166, 68))
    dr_im.save(TEX_DIR / "door_teak_carved.png")

    # 12. Jaipur Bazaar Sweets & Chai Illuminated Signboard (512x128)
    sw = Image.new("RGB", (512, 128), (196, 86, 26))
    dsw = ImageDraw.Draw(sw)
    dsw.rectangle([4, 4, 507, 123], outline=(255, 236, 184), width=4)
    dsw.rectangle([12, 12, 499, 115], fill=(166, 52, 24), outline=(248, 204, 96), width=2)
    dsw.text((256, 46), "SHARMA SWEETS & CHAI", fill=(255, 244, 204), font=font_md, anchor="mm")
    dsw.text((256, 88), "KACHORI  •  LASSI  •  GHEWAR  •  NAMKEEN", fill=(255, 220, 128), font=font_xs, anchor="mm")
    sw.save(TEX_DIR / "shop_sign_sweets.png")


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
    scored = sorted(
        [(_geom.part_volume(p), _geom.part_tri_count(p), i, p) for i, p in enumerate(parts)],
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


def cyl(rt: float, rb: float, h: float, x: float, y: float, z: float, mat: int, seg: int = 10, rot=None) -> dict:
    d: dict = {"op": "cyl", "size": [round(rt, 4), round(rb, 4), round(h, 4)], "pos": [round(x, 4), round(y, 4), round(z, 4)], "mat": mat, "seg": seg}
    if rot:
        d["rot"] = rot
    return d


def cone(r: float, h: float, x: float, y: float, z: float, mat: int, seg: int = 8) -> dict:
    return {"op": "cone", "size": [round(r, 4), round(h, 4)], "pos": [round(x, 4), round(y, 4), round(z, 4)], "mat": mat, "seg": seg}


# Shared Jaipur PBR material presets (ALL windows & shopfronts now carry crisp architectural textures!)
MAT_PLASTER_CREAM = {"color": "#E6D8C0", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.86, "metalness": 0.0}
MAT_JAIPUR_PINK = {"color": "#C9755E", "tex": "heritage/sandstone_pink_a", "roughness": 0.84, "metalness": 0.0}
MAT_SANDSTONE_BUFF = {"color": "#D4B483", "tex": "heritage/sandstone_buff_a", "roughness": 0.85, "metalness": 0.0}
MAT_SANDSTONE_RED = {"color": "#A34838", "tex": "heritage/sandstone_red_a", "roughness": 0.86, "metalness": 0.0}
MAT_PLINTH_STONE = {"color": "#8A8074", "tex": "heritage/stepwell_stone_a", "roughness": 0.90, "metalness": 0.0}
MAT_CHUNA_WHITE = {"color": "#EFE8D8", "tex": "heritage/marble_makrana_a", "roughness": 0.78, "metalness": 0.0}
MAT_WOOD_TEAK = {"color": "#FFFFFF", "tex": "handmade_p5w14/door_teak_carved", "roughness": 0.68, "metalness": 0.06}
MAT_SWEETS_SIGN = {"color": "#FFFFFF", "tex": "handmade_p5w14/shop_sign_sweets", "emissive": "#FFB84D", "emissiveIntensity": 1.55, "roughness": 0.35, "metalness": 0.0}
MAT_METAL_DARK = {"color": "#384047", "roughness": 0.55, "metalness": 0.55}
MAT_SLATE_ROOF = {"color": "#4C535B", "roughness": 0.82, "metalness": 0.1}
MAT_BRASS = {"color": "#D8A64A", "tex": "heritage/brass_gilded_a", "roughness": 0.32, "metalness": 0.82}
MAT_WIN_MULLION = {"color": "#FFFFFF", "tex": "handmade_p5w14/window_mullion_warm", "emissive": "#FFAA42", "emissiveIntensity": 1.65, "roughness": 0.28, "metalness": 0.05}
MAT_JAALI_ARCH = {"color": "#FFFFFF", "tex": "handmade_p5w14/jaali_arch_warm", "emissive": "#FF9E38", "emissiveIntensity": 1.45, "roughness": 0.52, "metalness": 0.0}
MAT_SHOP_SHUTTER = {"color": "#FFFFFF", "tex": "handmade_p5w14/shop_shutter_rolled", "roughness": 0.58, "metalness": 0.38}
MAT_SHOP_SIGN = {"color": "#FFFFFF", "tex": "handmade_p5w14/shop_sign_jaipur", "emissive": "#FFAE4E", "emissiveIntensity": 1.55, "roughness": 0.35, "metalness": 0.0}
MAT_HOTEL_SIGN = {"color": "#FFFFFF", "tex": "handmade_p5w14/hotel_sign_jaipur", "emissive": "#FFCA6A", "emissiveIntensity": 1.85, "roughness": 0.32, "metalness": 0.0}
MAT_PAREEK_SIGN = {"color": "#FFFFFF", "tex": "handmade_p5w14/pareek_college_sign", "emissive": "#E8B064", "emissiveIntensity": 0.65, "roughness": 0.72, "metalness": 0.0}
MAT_AWNING_STRIPED = {"color": "#E47850", "tex": "theme/fabric_striped_marigold_pink", "roughness": 0.88, "metalness": 0.0}
MAT_TUBE_GLOW = {"color": "#FFF9EC", "emissive": "#FFF2CC", "emissiveIntensity": 3.4, "roughness": 0.2, "metalness": 0.0}
MAT_KOTA_STONE = {"color": "#748078", "tex": "heritage/tile_court_a", "roughness": 0.82, "metalness": 0.0}
MAT_QUARTZITE = {"color": "#827664", "tex": "heritage/fort_rubble_a", "roughness": 0.93, "metalness": 0.0}
MAT_FASCIA_SINDHI = {"color": "#FFFFFF", "tex": "handmade_p5w14/sindhi_camp_sign", "emissive": "#E89852", "emissiveIntensity": 1.65, "roughness": 0.4, "metalness": 0.0}
MAT_STAINED_GLASS = {"color": "#FFFFFF", "tex": "handmade_p5w14/church_stained_glass", "emissive": "#FFAE48", "emissiveIntensity": 2.2, "roughness": 0.22, "metalness": 0.05}
MAT_GARDEN_TURF = {"color": "#4A6E3E", "roughness": 0.94, "metalness": 0.0}
MAT_SINTEX_TANK = {"color": "#262B30", "roughness": 0.55, "metalness": 0.12}


def build_all() -> None:
    make_textures()

    # =========================================================================
    # 1. Civil Lines 2-Storey Colonial Kothi / Bungalow (8.4 x 7.85 x 8.8 m)
    # =========================================================================
    parts = [
        # Raised dressed-stone plinth + front colonnade steps
        box(8.4, 0.58, 7.2, 0, 0.29, 0, 1),
        box(3.4, 0.30, 0.9, 0, 0.15, 3.95, 1),
        # Main enclosed 2-storey volume + central string course
        box(7.8, 6.2, 5.4, 0, 3.68, -0.5, 0),
        box(7.98, 0.18, 5.56, 0, 3.62, -0.5, 2),
        # Front veranda roof slab & upper balcony balustrade + corner piers
        box(7.8, 0.24, 1.8, 0, 3.68, 2.6, 2),
        box(7.8, 0.88, 0.18, 0, 4.24, 3.4, 2),
        box(0.32, 1.02, 0.32, -3.72, 4.30, 3.4, 2),
        box(0.32, 1.02, 0.32, 3.72, 4.30, 3.4, 2),
        # 4 colonial veranda columns
        cyl(0.18, 0.22, 3.0, -3.2, 2.08, 3.2, 2, seg=8),
        cyl(0.18, 0.22, 3.0, -1.1, 2.08, 3.2, 2, seg=8),
        cyl(0.18, 0.22, 3.0, 1.1, 2.08, 3.2, 2, seg=8),
        cyl(0.18, 0.22, 3.0, 3.2, 2.08, 3.2, 2, seg=8),
        # Teak entry door & mullioned warm windows + stone chhajja sunshades
        box(1.45, 2.35, 0.14, 0, 1.75, 2.22, 3),
        box(1.25, 1.45, 0.12, -2.3, 2.05, 2.22, 4),
        box(1.25, 1.45, 0.12, 2.3, 2.05, 2.22, 4),
        box(1.25, 1.45, 0.12, -2.3, 5.15, 2.22, 4),
        box(1.25, 1.45, 0.12, 0.0, 5.15, 2.22, 4),
        box(1.25, 1.45, 0.12, 2.3, 5.15, 2.22, 4),
        box(6.6, 0.12, 0.44, 0.0, 5.96, 2.36, 2),  # upper window chhajja
        # Side mullioned windows
        box(0.12, 1.35, 1.25, -3.92, 5.15, -0.5, 4),
        box(0.12, 1.35, 1.25, 3.92, 5.15, -0.5, 4),
        # Cornice band + 4-sided parapet + rooftop mumty + Syntex water tank
        box(8.15, 0.26, 5.75, 0, 6.86, -0.5, 2),
        box(7.8, 0.65, 0.2, 0, 7.26, 2.1, 2),
        box(7.8, 0.65, 0.2, 0, 7.26, -3.1, 2),
        box(0.2, 0.65, 5.2, -3.8, 7.26, -0.5, 2),
        box(0.2, 0.65, 5.2, 3.8, 7.26, -0.5, 2),
        box(2.2, 1.8, 2.0, 2.0, 7.76, -1.6, 0),    # rooftop stair mumty
        cyl(0.55, 0.55, 1.0, -2.2, 7.40, -1.8, 5, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.civil_kothi_2f.a",
        "Civil Lines 2F Colonial Kothi",
        ["class:detail", "architecture", "civil_lines", "colonial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_MULLION, MAT_SINTEX_TANK],
        parts,
        variants=[
            {"name": "cream_chuna", "partColors": ["#E6D8C0", None, "#F2ECE0", None, None, None]},
            {"name": "ochre_bungalow", "partColors": ["#DFC28E", None, "#EFE6D4", None, None, None]},
            {"name": "sandstone_buff", "partColors": ["#D4B483", None, "#EAE0CC", None, None, None]},
            {"name": "blush_heritage", "partColors": ["#D9A896", None, "#F0E8DA", None, None, None]},
        ],
    )

    # =========================================================================
    # 2. Civil Lines 1-Storey Colonial Bungalow (7.2 x 5.2 x 6.2 m)
    # =========================================================================
    parts = [
        box(7.2, 0.52, 6.2, 0, 0.26, 0, 1),
        box(2.8, 0.26, 0.7, 0, 0.13, 3.35, 1),
        box(6.6, 3.45, 4.6, 0, 2.24, -0.4, 0),
        # Portico porch roof + fascia + 2 classical columns
        box(4.4, 0.24, 1.7, 0, 3.58, 2.35, 2),
        cyl(0.17, 0.20, 3.0, -1.85, 2.02, 2.9, 2, seg=8),
        cyl(0.17, 0.20, 3.0, 1.85, 2.02, 2.9, 2, seg=8),
        # Teak entry door + mullioned windows + chhajja hoods
        box(1.35, 2.25, 0.14, 0, 1.64, 1.92, 3),
        box(1.15, 1.35, 0.12, -2.1, 2.05, 1.92, 4),
        box(1.15, 1.35, 0.12, 2.1, 2.05, 1.92, 4),
        box(1.4, 0.11, 0.40, -2.1, 2.80, 2.06, 2),
        box(1.4, 0.11, 0.40, 2.1, 2.80, 2.06, 2),
        box(0.12, 1.25, 1.15, -3.32, 2.05, -0.4, 4),
        box(0.12, 1.25, 1.15, 3.32, 2.05, -0.4, 4),
        # Cornice + 4-sided parapet + rooftop water tank
        box(6.95, 0.24, 4.95, 0, 4.04, -0.4, 2),
        box(6.6, 0.56, 0.18, 0, 4.42, 1.82, 2),
        box(6.6, 0.56, 0.18, 0, 4.42, -2.62, 2),
        box(0.18, 0.56, 4.4, -3.22, 4.42, -0.4, 2),
        box(0.18, 0.56, 4.4, 3.22, 4.42, -0.4, 2),
        cyl(0.45, 0.45, 0.85, -1.9, 4.55, -1.6, 5, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.civil_kothi_1f.a",
        "Civil Lines 1F Colonial Bungalow",
        ["class:default", "architecture", "civil_lines", "colonial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_MULLION, MAT_SINTEX_TANK],
        parts,
        variants=[
            {"name": "cream_lime", "partColors": ["#E8DCC6", None, "#F3EDE0", None, None, None]},
            {"name": "warm_ochre", "partColors": ["#DEC08A", None, "#EFE5D4", None, None, None]},
            {"name": "mint_plaster", "partColors": ["#C9D4C5", None, "#EFEAE0", None, None, None]},
            {"name": "jaipur_blush", "partColors": ["#D69B86", None, "#F1E8D9", None, None, None]},
        ],
    )

    # =========================================================================
    # 3. 2-Storey Commercial Shophouse (6.4 x 7.5 x 6.8 m)
    # =========================================================================
    parts = [
        box(6.4, 0.36, 5.6, 0, 0.18, 0, 1),
        box(6.2, 6.0, 5.2, 0, 3.36, -0.1, 0),
        # Ground shopfront: corrugated steel shutter + warm glazed display bay + striped awning + textured signboard
        box(2.3, 2.35, 0.16, -1.45, 1.54, 2.52, 3),
        box(2.2, 2.35, 0.16, 1.45, 1.54, 2.52, 4),
        box(5.6, 0.12, 1.15, 0, 2.86, 3.0, 6, rot=[18, 0, 0]),  # striped bazaar cloth awning
        box(5.6, 0.78, 0.24, 0, 3.32, 2.68, 5),                # textured illuminated Jaipur shop sign
        # Upper projecting balcony + chhajja overhang + mullioned windows + iron railing posts
        box(5.8, 0.2, 0.92, 0, 3.78, 2.86, 2),
        box(5.8, 0.82, 0.14, 0, 4.26, 3.24, 2),
        box(1.3, 1.4, 0.12, -1.6, 5.02, 2.52, 4),
        box(1.3, 1.4, 0.12, 1.6, 5.02, 2.52, 4),
        box(5.4, 0.12, 0.42, 0, 5.82, 2.66, 2),                # upper stone chhajja
        # Cornice + 4-sided parapet + rooftop water tank
        box(6.45, 0.22, 5.55, 0, 6.46, -0.1, 2),
        box(6.2, 0.58, 0.18, 0, 6.82, 2.4, 2),
        box(6.2, 0.58, 0.18, 0, 6.82, -2.6, 2),
        box(0.18, 0.58, 5.0, -3.02, 6.82, -0.1, 2),
        box(0.18, 0.58, 5.0, 3.02, 6.82, -0.1, 2),
        cyl(0.45, 0.45, 0.85, 1.8, 6.95, -1.5, 7, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.bazaar_shop_2f.a",
        "Jaipur 2F Commercial Shophouse",
        ["class:default", "architecture", "commercial", "night_lit"],
        [MAT_SANDSTONE_BUFF, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_SHOP_SHUTTER, MAT_WIN_MULLION, MAT_SHOP_SIGN, MAT_AWNING_STRIPED, MAT_SINTEX_TANK],
        parts,
        variants=[
            {"name": "terracotta_bazaar", "partColors": ["#CA7860", None, "#F0E5D3", None, None, None, "#E06A4E", None]},
            {"name": "sandstone_market", "partColors": ["#D4B382", None, "#EFE7D6", None, None, None, "#D48844", None]},
            {"name": "cream_commercial", "partColors": ["#E2D4BC", None, "#F2ECE0", None, None, None, "#4E78A4", None]},
            {"name": "ochre_arcade", "partColors": ["#D8A96B", None, "#EFE5D0", None, None, None, "#C85848", None]},
        ],
    )

    # =========================================================================
    # 4. 3-Storey Sindhi Camp / Chandpole Transit Hotel Block (9.2 x 11.4 x 8.8 m)
    # =========================================================================
    parts = [
        box(9.2, 0.48, 7.6, 0, 0.24, 0, 1),
        box(8.8, 9.4, 6.8, 0, 5.18, -0.2, 0),
        # Ground reception portico + twin columns + textured neon hotel fascia
        box(5.6, 0.28, 1.7, 0, 3.38, 3.65, 2),
        cyl(0.18, 0.20, 2.9, -2.4, 1.92, 4.25, 2, seg=8),
        cyl(0.18, 0.20, 2.9, 2.4, 1.92, 4.25, 2, seg=8),
        box(7.0, 1.05, 0.28, 0, 4.02, 3.55, 5),  # textured HOTEL PINK PALACE fascia
        box(3.8, 2.5, 0.16, 0, 1.72, 3.22, 4),
        # 2nd & 3rd floor mullioned guest windows + continuous horizontal chhajja bands
        box(1.5, 1.4, 0.14, -2.7, 5.5, 3.22, 4),
        box(1.5, 1.4, 0.14, 0.0, 5.5, 3.22, 4),
        box(1.5, 1.4, 0.14, 2.7, 5.5, 3.22, 4),
        box(8.95, 0.16, 0.50, 0.0, 6.32, 3.38, 2),
        box(8.95, 0.20, 0.85, 0.0, 4.68, 3.56, 2),
        box(8.95, 0.68, 0.14, 0.0, 5.10, 3.92, 2),
        box(8.95, 0.18, 0.55, 0.0, 8.98, 3.42, 2),
        box(0.38, 9.4, 0.38, -4.32, 5.18, 3.12, 2),
        box(0.38, 9.4, 0.38, 4.32, 5.18, 3.12, 2),
        box(1.5, 1.4, 0.14, -2.7, 8.15, 3.22, 4),
        box(1.5, 1.4, 0.14, 0.0, 8.15, 3.22, 4),
        box(1.5, 1.4, 0.14, 2.7, 8.15, 3.22, 4),
        # Side mullioned windows
        box(0.14, 1.35, 1.4, -4.42, 5.5, 0.0, 4),
        box(0.14, 1.35, 1.4, 4.42, 5.5, 0.0, 4),
        box(0.14, 1.35, 1.4, -4.42, 8.15, 0.0, 4),
        box(0.14, 1.35, 1.4, 4.42, 8.15, 0.0, 4),
        # Roof cornice + 4-sided parapet + rooftop mumty + dual water tanks
        box(9.2, 0.28, 7.2, 0, 9.98, -0.2, 2),
        box(8.8, 0.65, 0.22, 0, 10.42, 3.1, 2),
        box(8.8, 0.65, 0.22, 0, 10.42, -3.5, 2),
        box(2.4, 1.7, 2.2, -2.2, 10.95, -1.6, 0),
        cyl(0.5, 0.5, 0.95, 2.2, 10.55, -1.6, 6, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.hotel_block_3f.a",
        "Sindhi Camp 3F Transit Hotel Block",
        ["class:detail", "architecture", "hotel", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_MULLION, MAT_HOTEL_SIGN, MAT_SINTEX_TANK],
        parts,
        variants=[
            {"name": "jaipur_pink_hotel", "partColors": ["#C9755E", None, "#F0E6D5", None, None, None, None]},
            {"name": "sandstone_lodge", "partColors": ["#D5B380", None, "#EFE7D6", None, None, None, None]},
            {"name": "cream_inn", "partColors": ["#E2D3BA", None, "#F4EDE0", None, None, None, None]},
            {"name": "terracotta_grand", "partColors": ["#BA624C", None, "#EFE4D0", None, None, None, None]},
        ],
    )

    # =========================================================================
    # 5. Purani Basti 2-Storey Jaipur-Pink Haveli (6.6 x 8.2 x 6.8 m)
    # =========================================================================
    parts = [
        box(6.6, 0.48, 5.8, 0, 0.24, 0, 1),
        box(6.2, 6.2, 5.2, 0, 3.58, -0.1, 0),
        # White chuna horizontal string courses
        box(6.38, 0.16, 5.38, 0, 3.58, -0.1, 2),
        box(6.48, 0.24, 5.48, 0, 6.76, -0.1, 2),
        # Carved teak haveli door + ground jaali windows
        box(1.5, 2.38, 0.16, 0, 1.65, 2.52, 3),
        box(0.95, 1.15, 0.12, -2.0, 1.95, 2.52, 4),
        box(0.95, 1.15, 0.12, 2.0, 1.95, 2.52, 4),
        box(0.30, 6.2, 0.30, -3.02, 3.58, 2.42, 2),
        box(0.30, 6.2, 0.30, 3.02, 3.58, 2.42, 2),
        # Projecting upper jharokha bay + corbel brackets + carved sandstone chhajja + arched jaali
        box(0.24, 0.45, 0.65, -0.92, 3.92, 2.82, 2),
        box(0.24, 0.45, 0.65, 0.92, 3.92, 2.82, 2),
        box(2.25, 1.9, 0.74, 0, 5.04, 2.85, 0),
        box(2.58, 0.18, 0.96, 0, 6.06, 2.92, 2),
        box(1.55, 1.2, 0.12, 0, 5.08, 3.24, 4),
        # Flanking arched jaali windows + side windows
        box(1.05, 1.25, 0.12, -2.0, 5.04, 2.52, 4),
        box(1.05, 1.25, 0.12, 2.0, 5.04, 2.52, 4),
        box(0.12, 1.2, 1.05, -3.12, 5.04, -0.1, 4),
        box(0.12, 1.2, 1.05, 3.12, 5.04, -0.1, 4),
        # 4-sided parapet + corner merlon finials + rooftop chhatri turret
        box(6.2, 0.62, 0.2, 0, 7.14, 2.4, 0),
        box(6.2, 0.14, 0.24, 0, 7.48, 2.4, 2),
        box(6.2, 0.62, 0.2, 0, 7.14, -2.6, 0),
        box(0.2, 0.62, 5.0, -3.0, 7.14, -0.1, 0),
        box(0.2, 0.62, 5.0, 3.0, 7.14, -0.1, 0),
        cone(0.55, 0.72, -2.6, 7.90, 2.1, 2, seg=8),
        cone(0.55, 0.72, 2.6, 7.90, 2.1, 2, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.purani_haveli_2f.a",
        "Purani Basti 2F Jaipur Pink Haveli",
        ["class:detail", "architecture", "purani_basti", "haveli", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_JAALI_ARCH],
        parts,
        variants=[
            {"name": "jaipur_pink_classic", "partColors": ["#C9755E", None, "#F2EAE0", None, None]},
            {"name": "deep_gerua", "partColors": ["#B8604A", None, "#EFE5D6", None, None]},
            {"name": "weathered_rose", "partColors": ["#D18A76", None, "#EFE6DA", None, None]},
            {"name": "old_ochre_pink", "partColors": ["#CFA07C", None, "#F1E8D8", None, None]},
        ],
    )

    # =========================================================================
    # 6. Compact 2-Storey Mohalla House (5.2 x 6.8 x 5.2 m)
    # =========================================================================
    parts = [
        box(5.2, 0.40, 4.8, 0, 0.20, 0, 1),
        box(4.9, 5.3, 4.4, 0, 3.05, 0, 0),
        # Ground door + mullioned windows + projecting balcony & chhajja
        box(1.25, 2.15, 0.14, -0.95, 1.48, 2.22, 3),
        box(1.15, 1.2, 0.12, 1.15, 1.85, 2.22, 4),
        box(4.6, 0.16, 0.72, 0, 3.12, 2.46, 2),       # front balcony slab
        box(4.6, 0.72, 0.12, 0, 3.56, 2.76, 2),       # balcony parapet
        box(1.15, 1.2, 0.12, -1.05, 4.42, 2.22, 4),
        box(1.15, 1.2, 0.12, 1.05, 4.42, 2.22, 4),
        box(4.7, 0.11, 0.40, 0, 5.12, 2.34, 2),       # upper chhajja
        box(0.12, 1.15, 1.05, -2.47, 4.42, 0, 4),
        box(0.12, 1.15, 1.05, 2.47, 4.42, 0, 4),
        # Cornice + 4-sided parapet + rooftop Syntex water tank
        box(5.15, 0.2, 4.65, 0, 5.80, 0, 2),
        box(4.9, 0.50, 0.18, 0, 6.14, 2.1, 0),
        box(4.9, 0.50, 0.18, 0, 6.14, -2.1, 0),
        box(0.18, 0.50, 4.2, -2.36, 6.14, 0, 0),
        box(0.18, 0.50, 4.2, 2.36, 6.14, 0, 0),
        cyl(0.42, 0.42, 0.80, 1.3, 6.30, -1.2, 5, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.bldg.mohalla_block_2f.a",
        "Jaipur 2F Mohalla House",
        ["class:default", "architecture", "mohalla", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_WOOD_TEAK, MAT_WIN_MULLION, MAT_SINTEX_TANK],
        parts,
        variants=[
            {"name": "warm_lime", "partColors": ["#E0D1B8", None, "#EFE8DC", None, None, None]},
            {"name": "pink_wash", "partColors": ["#CE826D", None, "#F1E7DB", None, None, None]},
            {"name": "jaipur_ochre", "partColors": ["#D7B17A", None, "#EFE5D2", None, None, None]},
            {"name": "blue_mohalla", "partColors": ["#A4B8C4", None, "#EEF0EE", None, None, None]},
        ],
    )

    # =========================================================================
    # 7. Subhash Nagar Industrial Godown / Workshop (9.6 x 5.6 x 7.4 m)
    # =========================================================================
    parts = [
        box(9.6, 0.48, 7.4, 0, 0.24, 0, 1),
        box(9.2, 3.9, 6.8, 0, 2.43, 0, 0),
        # Gable end triangles (stepped masonry) + pitched corrugated steel roof + ridge cap
        box(9.6, 0.22, 4.05, 0, 4.74, 1.75, 3, rot=[18, 0, 0]),
        box(9.6, 0.22, 4.05, 0, 4.74, -1.75, 3, rot=[-18, 0, 0]),
        box(9.65, 0.22, 0.45, 0, 5.42, 0, 3),
        # Textured corrugated steel rolling shutter + side clerestory windows + yard canopy & lamp
        box(3.5, 3.05, 0.16, 0, 2.0, 3.42, 2),
        box(4.2, 0.14, 0.95, 0, 3.68, 3.85, 3, rot=[12, 0, 0]),
        box(1.3, 0.95, 0.12, -3.0, 2.65, 3.42, 4),
        box(1.3, 0.95, 0.12, 3.0, 2.65, 3.42, 4),
        box(0.12, 0.95, 1.6, -4.62, 2.75, 1.2, 4),
        box(0.12, 0.95, 1.6, -4.62, 2.75, -1.4, 4),
        box(0.12, 0.95, 1.6, 4.62, 2.75, 1.2, 4),
        box(0.12, 0.95, 1.6, 4.62, 2.75, -1.4, 4),
        box(1.8, 0.22, 0.24, 0, 3.95, 3.58, 5),  # warm yard tube lamp
    ]
    save_recipe(
        "handmade_p5w14.bldg.godown_shed.a",
        "Subhash Nagar Industrial Godown",
        ["class:default", "architecture", "industrial", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_SHOP_SHUTTER, MAT_SLATE_ROOF, MAT_WIN_MULLION, MAT_TUBE_GLOW],
        parts,
        variants=[
            {"name": "weathered_cement", "partColors": ["#C9C1B4", None, None, "#5B636B", None, None]},
            {"name": "ochre_depot", "partColors": ["#D4B68A", None, None, "#6A4E44", None, None]},
            {"name": "terracotta_mill", "partColors": ["#C6866E", None, None, "#525A62", None, None]},
        ],
    )

    # =========================================================================
    # 8. HERO: Colonial Church on Shyam Marg (c5_13) (12 x 17.4 x 20.4 m)
    # =========================================================================
    parts = [
        box(12.0, 0.8, 17.6, 0, 0.4, 0, 1),
        box(5.6, 0.4, 1.6, 0, 0.2, 9.4, 1),
        box(9.6, 7.2, 14.0, 0, 4.4, -0.6, 0),
        box(11.6, 6.4, 5.2, 0, 4.0, -2.0, 0),
        # 6 stone buttresses
        box(0.7, 6.6, 0.8, -5.0, 4.1, 3.6, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, 3.6, 2),
        box(0.7, 6.6, 0.8, -5.0, 4.1, -0.2, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, -0.2, 2),
        box(0.7, 6.6, 0.8, -5.0, 4.1, -5.4, 2),
        box(0.7, 6.6, 0.8, 5.0, 4.1, -5.4, 2),
        # Pitched slate gothic nave roof
        box(5.8, 0.3, 14.4, -2.4, 9.1, -0.6, 3, rot=[0, 0, 32]),
        box(5.8, 0.3, 14.4, 2.4, 9.1, -0.6, 3, rot=[0, 0, -32]),
        # Square bell tower + cornice + belfry louvers + octagonal spire + gilded cross
        box(4.2, 10.6, 4.2, 0, 6.1, 5.6, 0),
        box(4.6, 0.35, 4.6, 0, 11.4, 5.6, 2),
        cone(2.1, 4.6, 0, 13.85, 5.6, 3, seg=8),
        box(0.18, 1.4, 0.18, 0, 16.5, 5.6, 4),
        box(0.85, 0.18, 0.18, 0, 16.7, 5.6, 4),
        # Grand teak entry door + stained-glass lancets
        box(2.4, 3.4, 0.2, 0, 2.5, 7.75, 5),
        box(1.8, 2.8, 0.18, 0, 7.6, 7.75, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, 1.7, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, 1.7, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, -2.0, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, -2.0, 6),
        box(0.18, 2.8, 1.4, -4.85, 4.6, -5.8, 6),
        box(0.18, 2.8, 1.4, 4.85, 4.6, -5.8, 6),
        # Projecting arched entrance portico with Tuscan columns & slate gable roof
        cyl(0.20, 0.24, 3.6, -2.0, 2.6, 9.2, 2, seg=8),
        cyl(0.20, 0.24, 3.6, 2.0, 2.6, 9.2, 2, seg=8),
        box(4.8, 0.32, 2.2, 0, 4.55, 8.6, 2),
        box(2.7, 0.22, 2.4, -1.15, 5.15, 8.6, 3, rot=[0, 0, 26]),
        box(2.7, 0.22, 2.4, 1.15, 5.15, 8.6, 3, rot=[0, 0, -26]),
        # Louvered belfry openings & illuminated heritage clock face on tower
        box(1.5, 1.5, 0.16, 0, 9.9, 7.76, 7),
        box(0.16, 1.4, 1.4, -2.14, 9.9, 5.6, 5),
        box(0.16, 1.4, 1.4, 2.14, 9.9, 5.6, 5),
    ]
    save_recipe(
        "handmade_p5w14.landmark.colonial_church.main",
        "Civil Lines Colonial Church (Shyam Marg)",
        ["class:hero", "landmark", "church", "civil_lines", "night_lit"],
        [MAT_PLASTER_CREAM, MAT_PLINTH_STONE, MAT_CHUNA_WHITE, MAT_SLATE_ROOF, MAT_BRASS, MAT_WOOD_TEAK, MAT_STAINED_GLASS, {"color": "#FFFFFF", "tex": "handmade_p5w14/clock_face_warm", "roughness": 0.45, "metalness": 0.0, "emissive": "#FFD688", "emissiveIntensity": 0.55}],
        parts,
    )

    # =========================================================================
    # 9. HERO: Sindhi Camp Interstate Bus Terminal Hall (c8_13) (24 x 9.6 x 13 m)
    # =========================================================================
    parts = [
        box(24.0, 0.55, 12.0, 0, 0.275, 0, 1),
        box(22.0, 6.2, 8.2, 0, 3.65, -1.2, 0),
        box(22.6, 0.3, 8.6, 0, 6.85, -1.2, 2),
        box(22.0, 0.85, 0.26, 0, 7.4, 2.9, 0),
        # Twin rooftop Rajasthani corner chhatri cupolas for iconic Jaipur transit skyline
        cyl(1.1, 1.1, 1.4, -9.2, 7.65, 1.2, 2, seg=8),
        cone(1.35, 1.2, -9.2, 8.95, 1.2, 0, seg=8),
        cyl(1.1, 1.1, 1.4, 9.2, 7.65, 1.2, 2, seg=8),
        cone(1.35, 1.2, 9.2, 8.95, 1.2, 0, seg=8),
        # Dramatic cantilevered arrival/departure canopy + 5 piers
        box(23.6, 0.42, 4.6, 0, 5.2, 4.2, 2),
        box(0.55, 4.6, 0.55, -10.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, -5.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 0.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 5.0, 2.8, 5.4, 3),
        box(0.55, 4.6, 0.55, 10.0, 2.8, 5.4, 3),
        # Illuminated SINDHI CAMP RSRTC fascia signboard mounted above canopy
        box(11.4, 2.3, 0.35, 0, 6.65, 6.3, 4),
        # Mullioned warm ticket counter & waiting hall glazing
        box(3.8, 2.4, 0.16, -7.2, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, -2.4, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, 2.4, 2.1, 2.94, 5),
        box(3.8, 2.4, 0.16, 7.2, 2.1, 2.94, 5),
        # Under-canopy bright fluorescent strip lights
        box(18.0, 0.12, 0.35, 0, 4.94, 4.4, 6),
        # Central RSRTC Clock Tower rising above the illuminated marquee
        box(4.2, 3.6, 3.6, 0, 8.6, 0.6, 0),
        box(4.6, 0.28, 4.0, 0, 10.5, 0.6, 2),
        cone(2.2, 1.6, 0, 11.45, 0.6, 0, seg=8),
        box(1.75, 1.75, 0.16, 0, 9.1, 2.46, 7),
    ]
    save_recipe(
        "handmade_p5w14.landmark.sindhi_terminal.main",
        "Sindhi Camp RSRTC Interstate Bus Terminal",
        ["class:hero", "landmark", "transit", "sindhi_camp", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_KOTA_STONE, MAT_CHUNA_WHITE, MAT_SANDSTONE_BUFF, MAT_FASCIA_SINDHI, MAT_WIN_MULLION, MAT_TUBE_GLOW, {"color": "#FFFFFF", "tex": "handmade_p5w14/clock_face_warm", "roughness": 0.45, "metalness": 0.0, "emissive": "#FFD688", "emissiveIntensity": 0.60}],
        parts,
    )

    # =========================================================================
    # 10. HERO: RSRTC Bus Bay Platform Canopy (c8_13) (12 x 4.7 x 4.8 m)
    # =========================================================================
    parts = [
        box(12.0, 0.28, 3.8, 0, 0.14, 0, 1),
        box(12.0, 0.22, 4.2, 0, 4.35, 0.2, 2),
        box(12.1, 0.42, 0.16, 0, 4.45, 2.3, 0),
        box(0.28, 4.0, 0.28, -4.6, 2.28, -0.6, 3),
        box(0.28, 4.0, 0.28, 0.0, 2.28, -0.6, 3),
        box(0.28, 4.0, 0.28, 4.6, 2.28, -0.6, 3),
        box(3.4, 0.48, 0.65, -2.3, 0.52, -0.3, 3),
        box(3.4, 0.48, 0.65, 2.3, 0.52, -0.3, 3),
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
    # 11. HERO: SSG Pareek PG College Main Wing (c7_13) (20 x 11.4 x 10.4 m)
    # =========================================================================
    parts = [
        box(20.0, 0.65, 10.0, 0, 0.325, 0, 1),
        box(19.0, 7.6, 8.2, 0, 4.45, -0.4, 0),
        # Central projecting pediment portico + carved college fascia board
        box(6.8, 8.6, 1.8, 0, 4.95, 4.1, 2),
        box(7.2, 0.35, 2.2, 0, 9.3, 4.1, 3),
        box(6.2, 1.15, 0.22, 0, 8.45, 5.06, 5),  # S.S.G. PAREEK P.G. COLLEGE carved lintel
        # Twin Indo-Saracenic rooftop chhatri cupolas
        cyl(1.05, 1.05, 1.35, -7.8, 9.15, 1.6, 3, seg=8),
        cone(1.25, 1.15, -7.8, 10.4, 1.6, 0, seg=8),
        cyl(1.05, 1.05, 1.35, 7.8, 9.15, 1.6, 3, seg=8),
        cone(1.25, 1.15, 7.8, 10.4, 1.6, 0, seg=8),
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
        # Mullioned warm glowing classroom windows
        box(1.8, 1.6, 0.14, -6.2, 2.5, 3.74, 4),
        box(1.8, 1.6, 0.14, 6.2, 2.5, 3.74, 4),
        box(1.8, 1.6, 0.14, -6.2, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, -2.8, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, 2.8, 6.2, 3.74, 4),
        box(1.8, 1.6, 0.14, 6.2, 6.2, 3.74, 4),
        box(2.2, 2.0, 0.16, 0, 6.1, 5.04, 4),
        # Grand recessed teak college portal + warm transom + entrance staircase
        box(2.8, 3.4, 0.22, 0, 2.35, 5.04, 6),
        box(3.3, 0.28, 0.32, 0, 4.18, 5.06, 3),
        box(4.4, 0.35, 0.65, 0, 0.175, 4.82, 1),
        box(3.6, 0.28, 0.45, 0, 0.48, 4.78, 1),
        # Continuous colonnade verandah slab & upper balustrade
        box(19.2, 0.28, 1.5, 0, 4.35, 4.15, 3),
        box(19.2, 0.72, 0.18, 0, 4.82, 4.82, 2),
        # Illuminated clock medallion above central portico
        box(1.15, 1.15, 0.16, 0, 9.95, 5.02, 7),
        box(2.4, 1.35, 1.4, 0, 9.95, 4.2, 2),
    ]
    save_recipe(
        "handmade_p5w14.landmark.pareek_college.main",
        "SSG Pareek PG College Institutional Block",
        ["class:hero", "landmark", "institutional", "night_lit"],
        [MAT_SANDSTONE_BUFF, MAT_PLINTH_STONE, MAT_PLASTER_CREAM, MAT_CHUNA_WHITE, MAT_WIN_MULLION, MAT_PAREEK_SIGN, MAT_WOOD_TEAK, {"color": "#FFFFFF", "tex": "handmade_p5w14/clock_face_warm", "roughness": 0.45, "metalness": 0.0, "emissive": "#FFD688", "emissiveIntensity": 0.55}],
        parts,
    )

    # =========================================================================
    # 12. HERO: Shri Radha Gopinath Ji Mandir (c9_13) (10 x 14.2 x 12 m)
    # =========================================================================
    parts = [
        # Stepped Karauli-sandstone jagati plinth + front entry steps
        box(10.0, 0.65, 12.0, 0, 0.325, 0, 1),
        box(8.8, 0.55, 10.6, 0, 0.925, 0, 1),
        box(3.6, 0.45, 1.2, 0, 0.225, 5.8, 2),
        # Enclosed pink-sandstone garbhagriha sanctum
        box(5.6, 4.8, 5.6, 0, 3.6, -1.6, 0),
        # Pillared mandapa porch + projecting chhajja
        box(6.8, 0.36, 4.8, 0, 5.3, 3.0, 2),
        cyl(0.22, 0.26, 3.9, -2.6, 3.15, 4.7, 2, seg=8),
        cyl(0.22, 0.26, 3.9, 2.6, 3.15, 4.7, 2, seg=8),
        cyl(0.22, 0.26, 3.9, -2.6, 3.15, 2.0, 2, seg=8),
        cyl(0.22, 0.26, 3.9, 2.6, 3.15, 2.0, 2, seg=8),
        cone(2.65, 2.2, 0, 6.55, 3.0, 0, seg=8),
        # Tiered Nagara shikhara + 4 corner urushringa miniature spires
        box(4.8, 1.4, 4.8, 0, 6.7, -1.6, 0),
        box(3.8, 1.5, 3.8, 0, 8.15, -1.6, 0),
        box(2.7, 1.6, 2.7, 0, 9.7, -1.6, 0),
        box(1.7, 1.4, 1.7, 0, 11.2, -1.6, 0),
        cone(0.72, 1.8, -2.0, 7.0, 0.4, 0, seg=6),
        cone(0.72, 1.8, 2.0, 7.0, 0.4, 0, seg=6),
        cone(0.72, 1.8, -2.0, 7.0, -3.6, 0, seg=6),
        cone(0.72, 1.8, 2.0, 7.0, -3.6, 0, seg=6),
        # Amalaka + gilded brass kalash finial + saffron dhwaja flagpole
        cyl(1.05, 1.05, 0.42, 0, 12.1, -1.6, 2, seg=10),
        cone(0.46, 1.15, 0, 12.88, -1.6, 3, seg=8),
        cyl(0.05, 0.05, 2.2, 0.55, 13.0, -1.6, 3, seg=6),
        # Warm glowing arched sanctum doorway
        box(1.9, 2.8, 0.18, 0, 2.6, 1.24, 4),
        # Fluttering saffron dhwaja (temple banner) on spire flagpole
        box(0.95, 0.52, 0.06, 1.05, 13.75, -1.6, 5),
        # Sculpted red-sandstone Torana entrance gateway framing front steps
        cyl(0.22, 0.26, 3.8, -2.1, 2.1, 6.2, 1, seg=8),
        cyl(0.22, 0.26, 3.8, 2.1, 2.1, 6.2, 1, seg=8),
        box(5.0, 0.42, 0.55, 0, 4.15, 6.2, 0),
        box(3.8, 0.34, 0.45, 0, 4.55, 6.2, 2),
        cone(0.42, 0.72, 0, 5.08, 6.2, 3, seg=8),
    ]
    save_recipe(
        "handmade_p5w14.landmark.gopinath_mandir.main",
        "Shri Radha Gopinath Ji Mandir (Purani Basti)",
        ["class:hero", "landmark", "temple", "purani_basti", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_SANDSTONE_RED, MAT_SANDSTONE_BUFF, MAT_BRASS, MAT_JAALI_ARCH, {"color": "#F28B28", "roughness": 0.65, "metalness": 0.0, "emissive": "#E86A14", "emissiveIntensity": 0.22}],
        parts,
    )

    # =========================================================================
    # 13. HERO: Headgevar Circle Octagonal Sandstone Chhatri Pavilion (c6_12)
    # =========================================================================
    parts = [
        # Circular sandstone coping & lush green garden ring + 4 radial walkways (fits r=4.6m)
        cyl(4.4, 4.6, 0.32, 0, 0.16, 0, 1, seg=20),
        cyl(4.0, 4.1, 0.26, 0, 0.42, 0, 4, seg=20),
        box(8.8, 0.12, 1.2, 0, 0.50, 0, 1),
        box(1.2, 0.12, 8.8, 0, 0.50, 0, 1),
        cyl(2.45, 2.65, 0.52, 0, 0.94, 0, 0, seg=12),
        # 8 octagonal sandstone Chhatri columns
        *[
            cyl(
                0.15, 0.18, 2.85,
                round(1.95 * math.cos(i * math.pi / 4), 4),
                2.62,
                round(1.95 * math.sin(i * math.pi / 4), 4),
                2, seg=8,
            )
            for i in range(8)
        ],
        # Octagonal overhanging sandstone chhajja eave + drum + fluted Jaipur dome + brass finial
        cyl(2.85, 2.55, 0.24, 0, 4.12, 0, 1, seg=8),
        cyl(2.15, 2.25, 0.45, 0, 4.46, 0, 2, seg=8),
        {"op": "sphere", "size": [1.85], "pos": [0, 5.25, 0], "mat": 0, "seg": 10},
        cone(0.32, 0.85, 0, 7.35, 0, 5, seg=8),
        # Warm glowing central hanging lantern inside the chhatri
        {"op": "sphere", "size": [0.38], "pos": [0, 3.35, 0], "mat": 3, "seg": 8},
    ]
    save_recipe(
        "handmade_p5w14.landmark.headgevar_pavilion.main",
        "Headgevar Circle Heritage Chhatri Pavilion",
        ["class:hero", "landmark", "civil_lines", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_SANDSTONE_BUFF, MAT_CHUNA_WHITE, MAT_TUBE_GLOW, MAT_GARDEN_TURF, MAT_BRASS],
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
    # 16. GROUND/WALL: Continuous Civil Lines Compound Wall (6 x 0.5 x 2.1 m)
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

    # =========================================================================
    # 17. Compact 2F Mohalla House (3.0 x 5.6 x 3.26 m) — Mullioned Windows
    # =========================================================================
    cm_mats = [
        {"color": "#D4848E", "tex": "heritage/sandstone_pink_a", "roughness": 0.88, "metalness": 0.0},
        {"color": "#EFE6D6", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.85, "metalness": 0.0},
        {"color": "#6E5A4B", "tex": "heritage/stepwell_stone_a", "roughness": 0.90, "metalness": 0.0},
        MAT_WIN_MULLION,
        MAT_SHOP_SHUTTER,
        MAT_AWNING_STRIPED,
        MAT_SWEETS_SIGN,
    ]
    cm_parts = [
        box(3.0, 0.35, 2.8, 0.0, 0.175, 0.0, 2),
        box(2.85, 4.75, 2.65, 0.0, 2.725, 0.0, 0),
        box(0.24, 4.75, 0.24, -1.34, 2.725, 1.24, 1),
        box(0.24, 4.75, 0.24, 1.34, 2.725, 1.24, 1),
        box(3.00, 0.20, 2.80, 0.0, 5.19, 0.0, 1),
        box(2.9, 0.36, 0.14, 0.0, 5.46, 1.33, 0),
        box(2.9, 0.36, 0.14, 0.0, 5.46, -1.33, 0),
        box(0.14, 0.36, 2.6, 1.38, 5.46, 0.0, 0),
        box(0.14, 0.36, 2.6, -1.38, 5.46, 0.0, 0),
        box(1.55, 1.98, 0.10, 0.0, 1.34, 1.34, 4),
        box(2.55, 0.10, 0.44, 0.0, 2.48, 1.42, 5, rot=[18, 0, 0]),
        box(2.40, 0.44, 0.12, 0.0, 2.84, 1.38, 6),
        box(2.70, 0.14, 0.34, 0.0, 3.16, 1.45, 1),
        box(2.70, 0.50, 0.08, 0.0, 3.46, 1.58, 1),
        box(0.76, 1.05, 0.08, -0.66, 4.18, 1.34, 3),
        box(0.76, 1.05, 0.08, 0.66, 4.18, 1.34, 3),
        box(2.65, 0.10, 0.30, 0.0, 4.78, 1.46, 1),
        box(0.08, 1.00, 0.85, -1.44, 4.15, 0.0, 3),
        box(0.08, 1.00, 0.85, 1.44, 4.15, 0.0, 3),
        box(0.76, 1.00, 0.08, 0.0, 4.15, -1.35, 3),
    ]
    cm_vars = [
        {"name": "jaipur_pink", "partColors": ["#D4848E", "#EFE6D6", "#6E5A4B", None, None, None, None]},
        {"name": "warm_ochre", "partColors": ["#D8B178", "#F2EAD8", "#6E5A4B", None, None, None, None]},
        {"name": "chuna_cream", "partColors": ["#E6DEC8", "#D4B896", "#6E5A4B", None, None, None, None]},
        {"name": "terracotta", "partColors": ["#C27264", "#EFE6D6", "#6E5A4B", None, None, None, None]},
    ]
    save_recipe(
        "handmade_p5w14.bldg.compact_mohalla_2f.a",
        "Compact 2F Mohalla Townhome",
        ["class:detail", "architecture", "purani_basti", "night_lit"],
        cm_mats,
        cm_parts,
        variants=cm_vars,
    )

    # =========================================================================
    # 18. Tiny 1F Roadside Shop / Kiosk (2.1 x 3.2 x 2.42 m)
    # =========================================================================
    tk_mats = [
        {"color": "#DEC9A8", "tex": "heritage/lime_plaster_aged_a", "roughness": 0.86, "metalness": 0.0},
        {"color": "#9E4E44", "tex": "heritage/sandstone_pink_a", "roughness": 0.84, "metalness": 0.0},
        MAT_SHOP_SHUTTER,
        MAT_SWEETS_SIGN,
        MAT_AWNING_STRIPED,
    ]
    tk_parts = [
        box(2.1, 0.24, 1.9, 0.0, 0.12, 0.0, 1),
        box(2.0, 2.70, 1.8, 0.0, 1.59, 0.0, 0),
        box(2.1, 0.18, 1.9, 0.0, 3.03, 0.0, 1),
        box(1.90, 0.10, 0.36, 0.0, 2.56, 0.96, 4, rot=[18, 0, 0]),
        box(1.40, 1.78, 0.08, 0.0, 1.15, 0.92, 2),   # textured corrugated shutter
        box(1.72, 0.40, 0.08, 0.0, 2.30, 0.94, 3),   # textured illuminated shop sign
    ]
    tk_vars = [
        {"name": "cream_red", "partColors": ["#DEC9A8", "#9E4E44", None, None, None]},
        {"name": "jaipur_pink", "partColors": ["#D68892", "#EFE6D6", None, None, None]},
        {"name": "mint_plaster", "partColors": ["#C2D4C8", "#8B6E5B", None, None, None]},
        {"name": "ochre_shop", "partColors": ["#D8B474", "#8F4A3E", None, None, None]},
    ]
    save_recipe(
        "handmade_p5w14.bldg.tiny_kiosk_1f.a",
        "Compact 1F Roadside Shop",
        ["class:default", "architecture", "commercial", "night_lit"],
        tk_mats,
        tk_parts,
        variants=tk_vars,
    )

    # =========================================================================
    # 19. GROUND: Steep-Slope Aravalli Quartzite Foundation Plinth (5.8 x 2.0 x 5.4 m)
    # Placed beneath hillside buildings in c8_12 / c9_12 so downhill edges NEVER overhang!
    # =========================================================================
    sp_parts = [
        box(5.8, 1.25, 5.4, 0.0, 0.625, 0.0, 0),
        box(5.55, 0.65, 5.15, 0.0, 1.575, 0.0, 0),
        box(5.65, 0.14, 5.25, 0.0, 1.93, 0.0, 1),
    ]
    save_recipe(
        "handmade_p5w14.ground.slope_plinth_base.a",
        "Nahargarh Steep-Slope Foundation Plinth",
        ["class:default", "ground", "retaining_wall", "plinth"],
        [MAT_QUARTZITE, MAT_PLINTH_STONE],
        sp_parts,
    )

    # =========================================================================
    # 20. VEHICLE: Authentic RSRTC Rajasthan State Interstate Bus (2.55 x 3.25 x 11.2 m)
    # =========================================================================
    MAT_BUS_RED = {"color": "#B82924", "roughness": 0.42, "metalness": 0.15}
    MAT_BUS_CREAM = {"color": "#F2E9D6", "roughness": 0.48, "metalness": 0.08}
    MAT_BUS_GLASS = {"color": "#1E3042", "roughness": 0.18, "metalness": 0.35}
    MAT_BUS_TIRE = {"color": "#1F2124", "roughness": 0.90, "metalness": 0.02}
    MAT_BUS_HEAD = {"color": "#FFF6D6", "roughness": 0.25, "metalness": 0.0, "emissive": "#FFE69C", "emissiveIntensity": 0.95}
    MAT_BUS_TAIL = {"color": "#D92620", "roughness": 0.35, "metalness": 0.0, "emissive": "#FF2E24", "emissiveIntensity": 0.85}
    MAT_BUS_DEST = {"color": "#FFFFFF", "tex": "handmade_p5w14/rsrtc_bus_dest", "roughness": 0.35, "metalness": 0.0, "emissive": "#FFC866", "emissiveIntensity": 0.72}
    bus_parts = [
        # Lower crimson RSRTC chassis + upper cream window band + roof deck
        box(2.50, 1.15, 10.8, 0, 1.18, 0, 0),
        box(2.48, 1.15, 10.6, 0, 2.32, 0, 1),
        box(2.42, 0.22, 10.5, 0, 3.00, 0, 1),
        # Roof luggage carrier rails
        box(2.10, 0.16, 6.2, 0, 3.18, -1.2, 2),
        # Panoramic front windshield + rear glass + side passenger window strips
        box(2.26, 0.98, 0.10, 0, 2.25, 5.33, 2),
        box(2.20, 0.85, 0.10, 0, 2.30, -5.33, 2),
        box(0.08, 0.86, 8.8, -1.26, 2.32, -0.2, 2),
        box(0.08, 0.86, 8.8, 1.26, 2.32, -0.2, 2),
        # Illuminated JAIPUR-DELHI destination board + headlights + taillights + bumpers
        box(1.65, 0.34, 0.10, 0, 2.86, 5.34, 6),
        box(0.42, 0.24, 0.10, -0.82, 0.95, 5.42, 4),
        box(0.42, 0.24, 0.10, 0.82, 0.95, 5.42, 4),
        box(0.38, 0.22, 0.10, -0.86, 1.02, -5.42, 5),
        box(0.38, 0.22, 0.10, 0.86, 1.02, -5.42, 5),
        box(2.55, 0.26, 0.22, 0, 0.58, 5.46, 3),
        box(2.55, 0.26, 0.22, 0, 0.58, -5.46, 3),
        # 4 heavy bus wheels
        cyl(0.52, 0.52, 0.34, -1.14, 0.52, 3.2, 3, rot=[0, 0, 90], seg=10),
        cyl(0.52, 0.52, 0.34, 1.14, 0.52, 3.2, 3, rot=[0, 0, 90], seg=10),
        cyl(0.52, 0.52, 0.34, -1.14, 0.52, -3.1, 3, rot=[0, 0, 90], seg=10),
        cyl(0.52, 0.52, 0.34, 1.14, 0.52, -3.1, 3, rot=[0, 0, 90], seg=10),
    ]
    save_recipe(
        "handmade_p5w14.vehicle.rsrtc_bus.a",
        "RSRTC Rajasthan State Interstate Bus",
        ["class:default", "vehicle", "transit", "sindhi_camp", "night_lit"],
        [MAT_BUS_RED, MAT_BUS_CREAM, MAT_BUS_GLASS, MAT_BUS_TIRE, MAT_BUS_HEAD, MAT_BUS_TAIL, MAT_BUS_DEST],
        bus_parts,
        variants=[
            {"name": "rsrtc_express", "partColors": ["#B82924", "#F2E9D6", None, None, None, None, None]},
            {"name": "rsrtc_deluxe_blue", "partColors": ["#2C5684", "#EFECE4", None, None, None, None, None]},
            {"name": "rsrtc_volvo_gold", "partColors": ["#C68E36", "#F4EFE6", None, None, None, None, None]},
        ],
    )

    # =========================================================================
    # 21. PROP: Raised Green Garden Lawn & Marigold Planter Bed (6.0 x 0.72 x 3.0 m)
    # =========================================================================
    MAT_MARIGOLD = {"color": "#E89824", "roughness": 0.78, "metalness": 0.0}
    MAT_BOUGAIN = {"color": "#C4346C", "roughness": 0.76, "metalness": 0.0}
    lawn_parts = [
        box(6.0, 0.28, 3.0, 0, 0.14, 0, 0),
        box(5.55, 0.22, 2.55, 0, 0.32, 0, 1),
        # Flowering shrub clusters along bed
        {"op": "sphere", "size": [0.42], "pos": [-1.8, 0.54, 0.0], "mat": 2, "seg": 6},
        {"op": "sphere", "size": [0.46], "pos": [0.0, 0.56, 0.2], "mat": 3, "seg": 6},
        {"op": "sphere", "size": [0.42], "pos": [1.8, 0.54, -0.1], "mat": 2, "seg": 6},
    ]
    save_recipe(
        "handmade_p5w14.prop.garden_lawn_bed.a",
        "Civil Lines Landscaped Garden Bed",
        ["class:default", "prop", "vegetation", "civil_lines"],
        [MAT_SANDSTONE_BUFF, MAT_GARDEN_TURF, MAT_MARIGOLD, MAT_BOUGAIN],
        lawn_parts,
    )

    # =========================================================================
    # 22. PROP: Jaipur Roadside Chai & Namkeen Stall with Striped Canopy (3.2 x 2.7 x 2.0 m)
    # =========================================================================
    MAT_CANOPY_RED = {"color": "#C43A2E", "roughness": 0.80, "metalness": 0.0}
    stall_parts = [
        # Wooden counter base + tabletop + side display shelves
        box(2.8, 0.95, 1.25, 0, 0.475, 0, 0),
        box(3.0, 0.10, 1.45, 0, 0.98, 0.05, 1),
        # 4 bamboo/steel canopy posts + sloped striped cloth canopy
        cyl(0.05, 0.05, 2.45, -1.35, 1.225, -0.55, 2, seg=6),
        cyl(0.05, 0.05, 2.45, 1.35, 1.225, -0.55, 2, seg=6),
        cyl(0.05, 0.05, 2.25, -1.35, 1.125, 0.62, 2, seg=6),
        cyl(0.05, 0.05, 2.25, 1.35, 1.125, 0.62, 2, seg=6),
        box(3.2, 0.12, 1.85, 0, 2.42, 0.08, 3, rot=[10, 0, 0]),
        box(3.22, 0.24, 0.08, 0, 2.22, 0.96, 1),
        # Brass chai boiler pot + warm hanging bulb
        cyl(0.24, 0.26, 0.42, -0.65, 1.24, 0.0, 4, seg=8),
        {"op": "sphere", "size": [0.14], "pos": [0.0, 2.15, 0.25], "mat": 5, "seg": 6},
    ]
    save_recipe(
        "handmade_p5w14.prop.bazaar_chai_stall.a",
        "Jaipur Roadside Chai & Namkeen Stall",
        ["class:default", "prop", "market", "night_lit"],
        [MAT_WOOD_TEAK, MAT_CHUNA_WHITE, MAT_METAL_DARK, MAT_CANOPY_RED, MAT_BRASS, MAT_TUBE_GLOW],
        stall_parts,
    )

    # =========================================================================
    # 23. PROP: Jaipur Festive Golden String-Light Arch (7.2 x 4.6 x 0.6 m)
    # =========================================================================
    arch_parts = [
        box(0.42, 0.55, 0.42, -3.15, 0.275, 0, 2),
        box(0.42, 0.55, 0.42, 3.15, 0.275, 0, 2),
        box(0.38, 3.85, 0.38, -3.15, 2.45, 0, 0),
        box(0.38, 3.85, 0.38, 3.15, 2.45, 0, 0),
        box(0.46, 0.28, 0.46, -3.15, 4.48, 0, 2),
        box(0.46, 0.28, 0.46, 3.15, 4.48, 0, 2),
        box(6.7, 0.34, 0.30, 0, 4.48, 0, 0),
        box(6.8, 0.12, 0.36, 0, 4.68, 0, 2),
        *[box(0.24, 0.28, 0.24, round(-2.6 + i * 0.65, 2), round(4.14 - 0.30 * math.sin(i * math.pi / 8.0), 2), 0, 1) for i in range(9)],
    ]
    save_recipe(
        "handmade_p5w14.prop.festive_string_arch.a",
        "Jaipur Heritage Festive Welcome Arch",
        ["class:default", "prop", "lighting", "night_lit"],
        [MAT_JAIPUR_PINK, MAT_TUBE_GLOW, MAT_CHUNA_WHITE],
        arch_parts,
    )

    print("Authored 23 upgraded Pass-3 handmade_p5w14 recipes + 10 procedural textures successfully.")


if __name__ == "__main__":
    build_all()
