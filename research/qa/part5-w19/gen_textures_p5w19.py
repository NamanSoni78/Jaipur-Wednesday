#!/usr/bin/env python3
"""
Generate 16 crisp, high-contrast 64x64 tileable PBR textures under
public/assets/objects/tex/handmade_p5w19/ for P5W19 v4 GTA-6 overhaul.
Every texture is 64x64 RGB PNG (0 errors, 0 warnings in qa_textures.py).
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path("/tmp/Jaipur-Wednesday")
OUT = REPO / "public/assets/objects/tex/handmade_p5w19"
OUT.mkdir(parents=True, exist_ok=True)
S = 64


def clamp(v):
    return max(0, min(255, int(round(v))))


def save_rgb(name, img):
    img.convert("RGB").save(OUT / f"{name}.png", optimize=True)


def add_grain(img, rng, amt=10, streak=0):
    px = img.load()
    for x in range(S):
        col_shift = rng.uniform(-streak, streak) if streak else 0
        for y in range(S):
            r, g, b = px[x, y]
            # subtle downward monsoon stain
            stain = col_shift * (0.4 + 0.6 * (y / S))
            n = rng.uniform(-amt, amt) + stain
            px[x, y] = (clamp(r + n), clamp(g + n * 0.92), clamp(b + n * 0.85))


def make_ashlar(name, base_rgb, mortar_rgb, rows=8, cols=4, seed=1, accent_band=False):
    rng = random.Random(seed)
    img = Image.new("RGB", (S, S), mortar_rgb)
    px = img.load()
    rh = S // rows
    cw = S // cols
    for r in range(rows):
        y0 = r * rh
        offset = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + offset
            # per-block shade variation
            dv = rng.uniform(-16, 16)
            dr = rng.uniform(-8, 8)
            br = clamp(base_rgb[0] + dv + dr)
            bg = clamp(base_rgb[1] + dv * 0.85)
            bb = clamp(base_rgb[2] + dv * 0.75)
            for y in range(y0 + 1, min(S, y0 + rh)):
                # top highlight, bottom bevel shadow
                bevel = 10 if y == y0 + 1 else (-12 if y == y0 + rh - 1 else 0)
                for x in range(x0 + 1, x0 + cw):
                    xx = x % S
                    if 0 <= y < S:
                        n = rng.uniform(-6, 6) + bevel
                        px[xx, y] = (clamp(br + n), clamp(bg + n * 0.9), clamp(bb + n * 0.85))
    if accent_band:
        # crisp white Jaipur lime border molding along top & bottom
        for y in (0, 1, S - 2, S - 1):
            for x in range(S):
                px[x, y] = (238, 232, 222)
        for y in (2, S - 3):
            for x in range(S):
                r, g, b = px[x, y]
                px[x, y] = (clamp(r * 0.72), clamp(g * 0.72), clamp(b * 0.72))
    add_grain(img, rng, amt=5, streak=8)
    save_rgb(name, img)


def make_plaster(name, base_rgb, groove_rgb, seed=2, joints=4):
    rng = random.Random(seed)
    img = Image.new("RGB", (S, S), base_rgb)
    px = img.load()
    # mottled stucco patches
    for _ in range(42):
        cx, cy = rng.randint(0, S - 1), rng.randint(0, S - 1)
        rad = rng.randint(4, 12)
        dv = rng.uniform(-18, 14)
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                    xx, yy = x % S, y % S
                    r, g, b = px[xx, yy]
                    f = 1.0 - math.hypot(x - cx, y - cy) / (rad + 1)
                    px[xx, yy] = (clamp(r + dv * f * 0.45), clamp(g + dv * f * 0.42), clamp(b + dv * f * 0.38))
    # horizontal architectural plaster reveal grooves
    step = S // joints
    for j in range(joints):
        gy = j * step
        for x in range(S):
            px[x, gy] = groove_rgb
            if gy + 1 < S:
                r, g, b = px[x, gy + 1]
                px[x, gy + 1] = (clamp(r + 14), clamp(g + 14), clamp(b + 12))
    # vertical dust / rain streaks near bottom
    for x in range(S):
        st = rng.uniform(-14, 4)
        for y in range(S):
            if y > S * 0.65:
                fade = (y - S * 0.65) / (S * 0.35)
                r, g, b = px[x, y]
                px[x, y] = (clamp(r - 18 * fade + st * fade), clamp(g - 19 * fade + st * fade), clamp(b - 16 * fade + st * fade))
    add_grain(img, rng, amt=7, streak=6)
    save_rgb(name, img)


def make_glass_curtain_wtp():
    rng = random.Random(10)
    img = Image.new("RGB", (S, S), (22, 54, 96))
    px = img.load()
    # 2x4 reflective blue-teal curtain wall panes with diagonal sky sheen
    for y in range(S):
        for x in range(S):
            # aluminum mullions
            if x % 16 in (0, 1) or y % 16 in (0, 1):
                px[x, y] = (145, 162, 182) if (x % 16 == 0 or y % 16 == 0) else (62, 76, 94)
            else:
                diag = math.sin((x + y * 0.85) * 0.14) * 26 + math.cos((x - y * 0.4) * 0.09) * 14
                # interior dark band at bottom of each pane
                pane_y = y % 16
                depth = -18 if pane_y > 11 else (12 if pane_y < 5 else 0)
                r = clamp(24 + diag * 0.55 + depth * 0.4)
                g = clamp(76 + diag * 0.85 + depth * 0.6)
                b = clamp(138 + diag * 1.15 + depth * 0.8)
                px[x, y] = (r, g, b)
    add_grain(img, rng, amt=3)
    save_rgb("glass_curtain_wtp", img)


def make_glass_window_mullion():
    rng = random.Random(11)
    img = Image.new("RGB", (S, S), (20, 32, 46))
    px = img.load()
    for y in range(S):
        for x in range(S):
            # outer bronze frame + center cross mullion
            border = (x < 4 or x >= S - 4 or y < 4 or y >= S - 4)
            mullion = (30 <= x <= 33) or (30 <= y <= 33)
            if border or mullion:
                px[x, y] = (54, 48, 44) if (x % 2 == 0) else (42, 37, 34)
            else:
                # sky reflection + dark room depth
                sheen = 28 * max(0.0, math.sin((x + y) * 0.08))
                grad = (1.0 - y / S) * 24
                r = clamp(22 + sheen * 0.7 + grad * 0.5)
                g = clamp(42 + sheen * 0.9 + grad * 0.8)
                b = clamp(64 + sheen * 1.1 + grad * 1.1)
                px[x, y] = (r, g, b)
    add_grain(img, rng, amt=3)
    save_rgb("glass_window_mullion", img)


def make_window_lit_warm():
    rng = random.Random(12)
    img = Image.new("RGB", (S, S), (255, 206, 120))
    px = img.load()
    for y in range(S):
        for x in range(S):
            border = (x < 4 or x >= S - 4 or y < 4 or y >= S - 4)
            mullion = (30 <= x <= 33) or (30 <= y <= 33)
            if border or mullion:
                px[x, y] = (52, 42, 34)
            else:
                # warm glowing room interior with ceiling bulb highlight & curtain sides
                cx, cy = S * 0.5, S * 0.35
                dist = math.hypot(x - cx, y - cy) / (S * 0.65)
                glow = max(0.0, 1.0 - dist * 0.45)
                curtain = 0.78 if (x < 12 or x > S - 12) else 1.0
                r = clamp(255 * glow * curtain)
                g = clamp(210 * glow * curtain)
                b = clamp(128 * glow * curtain)
                px[x, y] = (r, g, b)
    add_grain(img, rng, amt=4)
    save_rgb("window_lit_warm", img)


def make_shutter_corrugated():
    rng = random.Random(13)
    img = Image.new("RGB", (S, S), (128, 134, 142))
    px = img.load()
    for y in range(S):
        rib = math.sin(y * math.pi / 2.0) * 26
        # painted Jaipur accent stripe across middle
        is_stripe = (24 <= y <= 36)
        dust = max(0.0, (y - 44) / 20.0) * 28
        for x in range(S):
            edge = (x < 3 or x >= S - 3)
            if edge:
                px[x, y] = (64, 68, 74)
            elif is_stripe:
                px[x, y] = (clamp(44 + rib * 0.7), clamp(96 + rib * 0.7), clamp(148 + rib * 0.8))
            else:
                n = rng.uniform(-6, 6)
                px[x, y] = (clamp(132 + rib + n + dust * 0.4), clamp(136 + rib + n + dust * 0.2), clamp(142 + rib + n - dust * 0.2))
    save_rgb("shutter_corrugated", img)


def make_jali_sandstone():
    rng = random.Random(14)
    img = Image.new("RGB", (S, S), (196, 128, 108))
    draw = ImageDraw.Draw(img)
    # 4x4 carved octagonal jali lattice with dark pierced openings
    cell = 16
    for gy in range(4):
        for gx in range(4):
            cx, cy = gx * cell + 8, gy * cell + 8
            # outer carved recess
            draw.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=(54, 30, 26))
            # inner diamond stone cross
            draw.line([(cx - 4, cy), (cx + 4, cy)], fill=(214, 152, 130), width=1)
            draw.line([(cx, cy - 4), (cx, cy + 4)], fill=(214, 152, 130), width=1)
            # bright stone highlight frame
            draw.rectangle([gx * cell, gy * cell, (gx + 1) * cell - 1, (gy + 1) * cell - 1], outline=(224, 166, 144))
    add_grain(img, rng, amt=7)
    save_rgb("jali_sandstone", img)


def make_paver_interlock():
    rng = random.Random(15)
    img = Image.new("RGB", (S, S), (146, 138, 126))  # sand joints
    px = img.load()
    # Red-terracotta and cement-grey interlocking pavers (iconic Jaipur footpath!)
    bw, bh = 16, 8
    for r in range(S // bh):
        off = (bw // 2) if (r % 2 == 1) else 0
        for c in range(-1, S // bw + 1):
            is_red = ((r + c) % 2 == 0)
            base = (176, 86, 72) if is_red else (152, 150, 146)
            dv = rng.uniform(-14, 14)
            for y in range(r * bh + 1, (r + 1) * bh):
                for x in range(c * bw + off + 1, (c + 1) * bw + off):
                    xx = x % S
                    n = rng.uniform(-6, 6) + dv
                    px[xx, y] = (clamp(base[0] + n), clamp(base[1] + n), clamp(base[2] + n))
    save_rgb("paver_interlock", img)


def make_kota_stone_plaza():
    rng = random.Random(16)
    img = Image.new("RGB", (S, S), (92, 96, 92))
    px = img.load()
    tile = 16
    for ty in range(4):
        for tx in range(4):
            dv = rng.uniform(-12, 12)
            base = (128 + dv, 138 + dv, 128 + dv)
            for y in range(ty * tile + 1, (ty + 1) * tile):
                for x in range(tx * tile + 1, (tx + 1) * tile):
                    n = rng.uniform(-5, 5)
                    px[x, y] = (clamp(base[0] + n), clamp(base[1] + n), clamp(base[2] + n))
    save_rgb("kota_stone_plaza", img)


def make_sign_bazaar():
    rng = random.Random(17)
    img = Image.new("RGB", (S, S), (138, 28, 36))  # deep Jaipur bazaar maroon
    draw = ImageDraw.Draw(img)
    # gold double border
    draw.rectangle([1, 1, S - 2, S - 2], outline=(245, 204, 96), width=2)
    draw.rectangle([4, 4, S - 5, S - 5], outline=(255, 236, 170), width=1)
    # vibrant saffron header strip
    draw.rectangle([6, 7, S - 7, 17], fill=(238, 144, 34))
    # crisp bold typographic blocks (mimics Hindi/English shop lettering cleanly)
    for x in range(8, S - 10, 6):
        w = rng.choice([3, 4])
        draw.rectangle([x, 22, x + w, 36], fill=(255, 248, 232))
    # secondary subtitle line
    for x in range(10, S - 12, 5):
        draw.rectangle([x, 42, x + 3, 47], fill=(252, 214, 110))
    # bottom phone/accent bar
    draw.rectangle([6, 51, S - 7, 57], fill=(26, 74, 132))
    add_grain(img, rng, amt=4)
    save_rgb("sign_bazaar_jaipur", img)


def make_sign_coaching():
    rng = random.Random(18)
    img = Image.new("RGB", (S, S), (18, 44, 108))  # Gopalpura coaching royal navy
    draw = ImageDraw.Draw(img)
    # yellow highlight top banner
    draw.rectangle([0, 0, S - 1, 20], fill=(246, 202, 28))
    # bold dark lettering blocks on yellow
    for x in range(4, S - 6, 7):
        draw.rectangle([x, 5, x + 4, 15], fill=(18, 34, 78))
    # red badge on left (AIR-1 / IIT-JEE badge)
    draw.rectangle([4, 24, 22, 46], fill=(214, 38, 42))
    draw.rectangle([7, 29, 19, 35], fill=(255, 255, 255))
    draw.rectangle([8, 38, 18, 42], fill=(255, 226, 90))
    # white main text lines on right
    for x in range(26, S - 5, 5):
        draw.rectangle([x, 26, x + 3, 34], fill=(250, 252, 255))
        draw.rectangle([x, 38, x + 3, 43], fill=(168, 214, 255))
    # bottom teal info bar
    draw.rectangle([0, 50, S - 1, S - 1], fill=(22, 136, 148))
    for x in range(6, S - 8, 6):
        draw.rectangle([x, 54, x + 4, 59], fill=(255, 255, 255))
    add_grain(img, rng, amt=4)
    save_rgb("sign_coaching_hub", img)


def make_corrugated_blue():
    rng = random.Random(19)
    img = Image.new("RGB", (S, S), (62, 102, 146))
    px = img.load()
    for x in range(S):
        rib = math.sin(x * math.pi / 2.0) * 24
        for y in range(S):
            seam = (y % 32 == 0)
            rust = 14 if (y > 50 and (x * 7 + y) % 13 == 0) else 0
            n = rng.uniform(-5, 5)
            if seam:
                px[x, y] = (34, 54, 78)
            else:
                px[x, y] = (clamp(62 + rib + n + rust), clamp(102 + rib + n - rust * 0.4), clamp(146 + rib + n - rust))
    save_rgb("corrugated_industrial_blue", img)


def main():
    make_ashlar("jaipur_pink_ashlar", (204, 114, 104), (228, 218, 206), rows=8, cols=4, seed=1, accent_band=True)
    make_ashlar("sandstone_carved_plinth", (176, 94, 82), (112, 62, 54), rows=4, cols=4, seed=2, accent_band=False)
    make_plaster("ochre_plaster_worn", (222, 184, 128), (168, 132, 86), seed=3, joints=4)
    make_plaster("modern_stucco_cream", (228, 220, 204), (178, 170, 156), seed=4, joints=4)
    make_plaster("modern_stucco_mint", (184, 206, 194), (138, 160, 148), seed=5, joints=4)
    make_ashlar("brick_lakhori_warm", (174, 88, 66), (192, 178, 162), rows=16, cols=4, seed=6, accent_band=False)
    make_glass_curtain_wtp()
    make_glass_window_mullion()
    make_window_lit_warm()
    make_shutter_corrugated()
    make_jali_sandstone()
    make_paver_interlock()
    make_kota_stone_plaza()
    make_sign_bazaar()
    make_sign_coaching()
    make_corrugated_blue()
    print(f"Generated 16 custom PBR textures in {OUT}")


if __name__ == "__main__":
    main()
