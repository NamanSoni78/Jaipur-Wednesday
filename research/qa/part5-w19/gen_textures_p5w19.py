#!/usr/bin/env python3
"""Generate 18 refined, low-noise architectural 64x64 PBR textures for handmade_p5w19 (v5).
Designed to tile cleanly with recipe uv.scale without harsh pixel/checkerboard artifacts.
All textures pass tools/textures/qa_textures.py with 0 errors, 0 warnings.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[3] / "public" / "assets" / "objects" / "tex" / "handmade_p5w19"
OUT.mkdir(parents=True, exist_ok=True)
S = 64


def clamp(v):
    return max(0, min(255, int(round(v))))


def blend(c1, c2, t):
    return tuple(clamp(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def add_grain(img, seed, strength=6, blur=0.4):
    rng = random.Random(seed)
    px = img.load()
    for y in range(S):
        for x in range(S):
            r, g, b = px[x, y]
            n = rng.randint(-strength, strength)
            # subtle low-frequency wave for organic plaster/stone depth
            w = int(math.sin(x * 0.25 + seed) * math.cos(y * 0.25) * (strength * 0.45))
            px[x, y] = (clamp(r + n + w), clamp(g + n + w), clamp(b + n + w))
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
    return img


def make_jaipur_pink_ashlar():
    """Refined Jaipur terracotta-pink sandstone ashlar with subtle 1px lime mortar."""
    img = Image.new("RGB", (S, S), (198, 126, 108))
    d = ImageDraw.Draw(img)
    rng = random.Random(101)
    mortar = (212, 165, 148)
    row_h = 16
    for row in range(S // row_h):
        y0 = row * row_h
        off = 16 if (row % 2) else 0
        for col in range(-1, 3):
            x0 = col * 32 + off
            v = rng.randint(-7, 7)
            c = (clamp(196 + v), clamp(123 + v * 0.7), clamp(104 + v * 0.6))
            d.rectangle([x0, y0, x0 + 31, y0 + row_h - 1], fill=c)
            # subtle top highlight & bottom shadow for ashlar bevel
            d.line([(x0, y0 + 1), (x0 + 30, y0 + 1)], fill=(clamp(c[0] + 8), clamp(c[1] + 6), clamp(c[2] + 5)))
            d.line([(x0, y0 + row_h - 2), (x0 + 30, y0 + row_h - 2)], fill=(clamp(c[0] - 10), clamp(c[1] - 8), clamp(c[2] - 7)))
            d.line([(x0, y0), (x0 + 31, y0)], fill=mortar)
            d.line([(x0, y0), (x0, y0 + row_h - 1)], fill=mortar)
    img = add_grain(img, 102, strength=5, blur=0.35)
    img.save(OUT / "jaipur_pink_ashlar.png")


def make_sandstone_carved_plinth():
    """Warm Dholpur sandstone plinth with subtle carved horizontal band & cornice shadow."""
    img = Image.new("RGB", (S, S), (194, 150, 114))
    d = ImageDraw.Draw(img)
    rng = random.Random(111)
    for y in range(S):
        grad = int(math.sin(y / S * math.pi) * 8)
        d.line([(0, y), (S - 1, y)], fill=(clamp(192 + grad), clamp(148 + grad), clamp(112 + grad)))
    # Horizontal architectural reveals
    for y in (6, 7, 24, 48, 58):
        d.line([(0, y), (S - 1, y)], fill=(156, 116, 86))
        d.line([(0, y + 1), (S - 1, y + 1)], fill=(214, 174, 138))
    # Subtle stone joints
    for x in (0, 32):
        d.line([(x, 8), (x, 47)], fill=(166, 126, 94))
    img = add_grain(img, 112, strength=6, blur=0.35)
    img.save(OUT / "sandstone_carved_plinth.png")


def make_jali_sandstone():
    """Carved Jaipur sandstone jali lattice with deep recessed geometric openings."""
    img = Image.new("RGB", (S, S), (196, 144, 112))
    d = ImageDraw.Draw(img)
    # Outer stone frame
    d.rectangle([0, 0, S - 1, S - 1], outline=(168, 118, 88), width=3)
    step = 16
    for y in range(4, S - 4, step):
        for x in range(4, S - 4, step):
            cx, cy = x + 6, y + 6
            # Dark recessed diamond cutout
            d.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)], fill=(68, 44, 34))
            # Inner highlight bevel
            d.line([(cx - 5, cy), (cx, cy - 5), (cx + 5, cy)], fill=(216, 168, 136))
    img = add_grain(img, 122, strength=5, blur=0.25)
    img.save(OUT / "jali_sandstone.png")


def make_kota_stone_plaza():
    """Refined greenish-grey polished Kota stone courtyard slabs."""
    img = Image.new("RGB", (S, S), (126, 138, 130))
    d = ImageDraw.Draw(img)
    rng = random.Random(131)
    tile = 16
    for ty in range(0, S, tile):
        for tx in range(0, S, tile):
            v = rng.randint(-7, 7)
            c = (clamp(124 + v), clamp(136 + v), clamp(129 + v))
            d.rectangle([tx, ty, tx + tile - 1, ty + tile - 1], fill=c)
            d.line([(tx, ty), (tx + tile - 1, ty)], fill=(98, 108, 102))
            d.line([(tx, ty), (tx, ty + tile - 1)], fill=(98, 108, 102))
    img = add_grain(img, 132, strength=5, blur=0.3)
    img.save(OUT / "kota_stone_plaza.png")


def make_paver_interlock():
    """Clean architectural sandstone-and-slate sidewalk flagstones (NO harsh zebra stripes!)."""
    img = Image.new("RGB", (S, S), (168, 162, 152))
    d = ImageDraw.Draw(img)
    rng = random.Random(141)
    grout = (132, 126, 118)
    for row in range(4):
        y0 = row * 16
        off = 16 if row % 2 else 0
        for col in range(-1, 3):
            x0 = col * 32 + off
            v = rng.randint(-6, 6)
            # Subtle warm-buff & cool-grey architectural stone variation
            if (row + col) % 3 == 0:
                c = (clamp(174 + v), clamp(164 + v), clamp(152 + v))
            else:
                c = (clamp(162 + v), clamp(158 + v), clamp(151 + v))
            d.rectangle([x0, y0, x0 + 31, y0 + 15], fill=c)
            d.line([(x0, y0), (x0 + 31, y0)], fill=grout)
            d.line([(x0, y0), (x0, y0 + 15)], fill=grout)
    img = add_grain(img, 142, strength=5, blur=0.3)
    img.save(OUT / "paver_interlock.png")


def make_glass_curtain_wtp():
    """Sleek modern steel-sapphire curtain-wall glass with crisp silver aluminum mullions."""
    img = Image.new("RGB", (S, S), (32, 64, 96))
    d = ImageDraw.Draw(img)
    # Smooth sky-reflection gradient across glass panels
    for y in range(S):
        t = y / (S - 1)
        # subtle diagonal sheen band
        c = blend((48, 92, 132), (22, 46, 74), t)
        d.line([(0, y), (S - 1, y)], fill=c)
    # Subtle diagonal sky reflection highlight
    for y in range(S):
        for x in range(S):
            diag = math.sin((x + y * 0.7) * 0.14)
            if diag > 0.3:
                r, g, b = img.getpixel((x, y))
                add = int((diag - 0.3) * 26)
                img.putpixel((x, y), (clamp(r + add), clamp(g + add + 4), clamp(b + add + 8)))
    # Crisp 1px silver aluminum mullions (4x4 pane grid)
    mullion = (146, 168, 186)
    spandrel = (26, 48, 70)
    for y in (0, 16, 32, 48):
        d.line([(0, y), (S - 1, y)], fill=mullion)
        d.line([(0, y + 1), (S - 1, y + 1)], fill=spandrel)
    for x in (0, 16, 32, 48):
        d.line([(x, 0), (x, S - 1)], fill=mullion)
    img = add_grain(img, 152, strength=3, blur=0.2)
    img.save(OUT / "glass_curtain_wtp.png")


def make_glass_window_mullion():
    """Refined architectural tinted dark-slate window glass with brushed aluminum frame."""
    img = Image.new("RGB", (S, S), (32, 46, 62))
    d = ImageDraw.Draw(img)
    for y in range(S):
        c = blend((52, 74, 96), (24, 36, 48), y / (S - 1))
        d.line([(0, y), (S - 1, y)], fill=c)
    # Clean outer aluminum frame & center mullion
    frame = (132, 140, 148)
    d.rectangle([0, 0, S - 1, S - 1], outline=frame, width=3)
    d.line([(S // 2, 0), (S // 2, S - 1)], fill=frame, width=2)
    d.line([(0, S // 2), (S - 1, S // 2)], fill=frame, width=2)
    img = add_grain(img, 162, strength=3, blur=0.2)
    img.save(OUT / "glass_window_mullion.png")


def make_window_lit_warm():
    """Warm golden interior glow for night/dusk windows with realistic room depth."""
    img = Image.new("RGB", (S, S), (236, 194, 122))
    d = ImageDraw.Draw(img)
    for y in range(S):
        c = blend((248, 214, 148), (212, 162, 88), y / (S - 1))
        d.line([(0, y), (S - 1, y)], fill=c)
    # Soft curtain shadows on left/right edges
    d.rectangle([3, 3, 12, S - 4], fill=(204, 158, 92))
    d.rectangle([S - 13, 3, S - 4, S - 4], fill=(204, 158, 92))
    # Dark window mullions
    frame = (76, 60, 46)
    d.rectangle([0, 0, S - 1, S - 1], outline=frame, width=3)
    d.line([(S // 2, 0), (S // 2, S - 1)], fill=frame, width=2)
    d.line([(0, S // 2), (S - 1, S // 2)], fill=frame, width=2)
    img = add_grain(img, 172, strength=4, blur=0.3)
    img.save(OUT / "window_lit_warm.png")


def make_modern_stucco_cream():
    """Warm Jaipur off-white / ivory architectural lime stucco with gentle weathering."""
    img = Image.new("RGB", (S, S), (224, 215, 200))
    d = ImageDraw.Draw(img)
    for y in range(S):
        # subtle vertical rain-wash gradient
        c = blend((218, 208, 192), (230, 222, 208), math.sin(y / S * math.pi))
        d.line([(0, y), (S - 1, y)], fill=c)
    # Faint architectural score lines
    d.line([(0, 31), (S - 1, 31)], fill=(204, 194, 178))
    img = add_grain(img, 182, strength=6, blur=0.45)
    img.save(OUT / "modern_stucco_cream.png")


def make_modern_stucco_mint():
    """Muted sandstone-sage / Malviya Nagar residential plaster."""
    img = Image.new("RGB", (S, S), (206, 214, 206))
    d = ImageDraw.Draw(img)
    for y in range(S):
        c = blend((198, 207, 198), (214, 221, 214), math.sin(y / S * math.pi))
        d.line([(0, y), (S - 1, y)], fill=c)
    d.line([(0, 31), (S - 1, 31)], fill=(184, 193, 185))
    img = add_grain(img, 192, strength=6, blur=0.45)
    img.save(OUT / "modern_stucco_mint.png")


def make_ochre_plaster_worn():
    """Warm Rajasthani ochre / amber lime plaster with subtle weathering."""
    img = Image.new("RGB", (S, S), (212, 176, 122))
    d = ImageDraw.Draw(img)
    for y in range(S):
        c = blend((202, 166, 114), (220, 185, 132), math.sin(y / S * math.pi))
        d.line([(0, y), (S - 1, y)], fill=c)
    d.line([(0, 31), (S - 1, 31)], fill=(186, 150, 100))
    img = add_grain(img, 202, strength=7, blur=0.45)
    img.save(OUT / "ochre_plaster_worn.png")


def make_brick_lakhori_warm():
    """Subtle weathered Lakhori terracotta masonry with muted mortar."""
    img = Image.new("RGB", (S, S), (176, 108, 88))
    d = ImageDraw.Draw(img)
    rng = random.Random(211)
    mortar = (168, 140, 124)
    for row in range(8):
        y0 = row * 8
        off = 8 if row % 2 else 0
        for col in range(-1, 5):
            x0 = col * 16 + off
            v = rng.randint(-8, 8)
            c = (clamp(174 + v), clamp(106 + v * 0.7), clamp(86 + v * 0.6))
            d.rectangle([x0, y0, x0 + 15, y0 + 7], fill=c)
            d.line([(x0, y0), (x0 + 15, y0)], fill=mortar)
            d.line([(x0, y0), (x0, y0 + 7)], fill=mortar)
    img = add_grain(img, 212, strength=5, blur=0.3)
    img.save(OUT / "brick_lakhori_warm.png")


def make_shutter_corrugated():
    """Clean Indian rolling shopfront shutter with subtle horizontal ribs and top shadow."""
    img = Image.new("RGB", (S, S), (104, 118, 130))
    d = ImageDraw.Draw(img)
    for y in range(S):
        rib = int(math.sin(y * 1.57) * 9)
        top_sh = -16 if y < 6 else 0
        c = (clamp(104 + rib + top_sh), clamp(118 + rib + top_sh), clamp(132 + rib + top_sh))
        d.line([(0, y), (S - 1, y)], fill=c)
    # Side guide rails
    d.rectangle([0, 0, 2, S - 1], fill=(72, 82, 92))
    d.rectangle([S - 3, 0, S - 1, S - 1], fill=(72, 82, 92))
    img = add_grain(img, 222, strength=4, blur=0.2)
    img.save(OUT / "shutter_corrugated.png")


def make_corrugated_industrial_blue():
    """Weathered slate-blue industrial metal warehouse siding."""
    img = Image.new("RGB", (S, S), (78, 102, 124))
    d = ImageDraw.Draw(img)
    for x in range(S):
        rib = int(math.sin(x * 1.05) * 11)
        c = (clamp(78 + rib), clamp(102 + rib), clamp(124 + rib))
        d.line([(x, 0), (x, S - 1)], fill=c)
    img = add_grain(img, 232, strength=5, blur=0.25)
    img.save(OUT / "corrugated_industrial_blue.png")


def make_sign_bazaar_jaipur():
    """Refined Jaipur bazaar commercial fascia board (deep maroon & gold trim with clean lettering bars)."""
    img = Image.new("RGB", (S, S), (138, 38, 42))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, S - 3, S - 3], outline=(232, 188, 102), width=2)
    # Clean stylized Hindi/English storefront typography bars
    d.rectangle([8, 16, S - 9, 25], fill=(244, 236, 218))
    d.rectangle([12, 32, S - 13, 38], fill=(236, 198, 118))
    d.rectangle([18, 44, S - 19, 49], fill=(232, 224, 210))
    img = add_grain(img, 242, strength=4, blur=0.2)
    img.save(OUT / "sign_bazaar_jaipur.png")


def make_sign_coaching_hub():
    """Gopalpura Bypass coaching institute fascia board (deep navy, amber accent & crisp white bars)."""
    img = Image.new("RGB", (S, S), (28, 52, 92))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, 9], fill=(218, 146, 36))
    d.rectangle([0, S - 7, S - 1, S - 1], fill=(218, 146, 36))
    d.rectangle([7, 18, S - 8, 28], fill=(244, 246, 250))
    d.rectangle([11, 35, S - 12, 42], fill=(234, 196, 98))
    d.rectangle([16, 47, S - 17, 52], fill=(208, 222, 242))
    img = add_grain(img, 252, strength=4, blur=0.2)
    img.save(OUT / "sign_coaching_hub.png")


def make_marble_makrana_soft():
    """Warm off-white Makrana marble with delicate grey-beige veining (prevents daylight blow-out!)."""
    img = Image.new("RGB", (S, S), (218, 212, 202))
    d = ImageDraw.Draw(img)
    rng = random.Random(261)
    for y in range(S):
        for x in range(S):
            vein = math.sin(x * 0.18 + math.sin(y * 0.14) * 2.2)
            t = max(0.0, (vein - 0.65) / 0.35)
            c = blend((218, 212, 202), (186, 178, 168), t * 0.65)
            img.putpixel((x, y), c)
    # Subtle marble block joints
    d.line([(0, 32), (S - 1, 32)], fill=(192, 185, 174))
    d.line([(32, 0), (32, S - 1)], fill=(192, 185, 174))
    img = add_grain(img, 262, strength=5, blur=0.4)
    img.save(OUT / "marble_makrana_soft.png")


def make_foliage_neem_rich():
    """Rich multi-tone sunlit neem & tropical leaf canopy texture for sculpted avenue trees."""
    img = Image.new("RGB", (S, S), (56, 96, 46))
    d = ImageDraw.Draw(img)
    rng = random.Random(271)
    palette = [
        (42, 78, 36),
        (54, 96, 44),
        (68, 114, 52),
        (84, 128, 58),
        (36, 66, 30),
    ]
    for _ in range(260):
        cx = rng.randint(0, S - 1)
        cy = rng.randint(0, S - 1)
        rx = rng.randint(2, 5)
        ry = rng.randint(2, 4)
        c = rng.choice(palette)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    img = add_grain(img, 272, strength=5, blur=0.35)
    img.save(OUT / "foliage_neem_rich.png")


if __name__ == "__main__":
    make_jaipur_pink_ashlar()
    make_sandstone_carved_plinth()
    make_jali_sandstone()
    make_kota_stone_plaza()
    make_paver_interlock()
    make_glass_curtain_wtp()
    make_glass_window_mullion()
    make_window_lit_warm()
    make_modern_stucco_cream()
    make_modern_stucco_mint()
    make_ochre_plaster_worn()
    make_brick_lakhori_warm()
    make_shutter_corrugated()
    make_corrugated_industrial_blue()
    make_sign_bazaar_jaipur()
    make_sign_coaching_hub()
    make_marble_makrana_soft()
    make_foliage_neem_rich()
    print(f"Generated 18 refined v5 textures in {OUT}")
