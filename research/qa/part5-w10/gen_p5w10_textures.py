#!/usr/bin/env python3
"""Generate 6 seamless 512x512 Jaipur architectural textures in public/assets/objects/tex/handmade_p5w10/."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
TEX_DIR = os.path.join(ROOT, "public/assets/objects/tex/handmade_p5w10")
os.makedirs(TEX_DIR, exist_ok=True)
SIZE = 512


def clamp(v):
    return max(0, min(255, int(round(v))))


def add_grain(img, amp=8, seed=1):
    rng = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = rng.randint(-amp, amp)
            # subtle multi-frequency plaster/stone undulation (tileable)
            wave = 4.0 * math.sin(2 * math.pi * x / w * 3.0) * math.cos(2 * math.pi * y / h * 2.0)
            px[x, y] = (clamp(r + d + wave), clamp(g + d + wave * 0.9), clamp(b + d + wave * 0.8))
    return img


def make_jaipur_pink_trim():
    img = Image.new("RGB", (SIZE, SIZE), (198, 114, 96))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)
    # Subtle weathered plaster patches (tileable wrap)
    for _ in range(180):
        x, y = rng.randint(0, SIZE - 1), rng.randint(0, SIZE - 1)
        rad = rng.randint(14, 48)
        d = rng.randint(-12, 10)
        col = (clamp(198 + d), clamp(114 + d * 0.8), clamp(96 + d * 0.7))
        for ox in (-SIZE, 0, SIZE):
            for oy in (-SIZE, 0, SIZE):
                draw.ellipse((x + ox - rad, y + oy - rad, x + ox + rad, y + oy + rad), fill=col)
    img = img.filter(ImageFilter.GaussianBlur(radius=6))
    draw = ImageDraw.Draw(img)
    # Subtle coursed lime-plaster lines
    for y in range(0, SIZE, 64):
        draw.line([(0, y), (SIZE, y)], fill=(176, 98, 82), width=2)
    # Iconic Jaipur painted white geometric border bands near top & bottom
    white = (242, 235, 224)
    for band_y in (24, 474):
        draw.rectangle([0, band_y, SIZE, band_y + 5], fill=white)
        draw.rectangle([0, band_y + 16, SIZE, band_y + 20], fill=white)
        for x in range(0, SIZE, 32):
            draw.polygon([(x + 16, band_y + 6), (x + 22, band_y + 11), (x + 16, band_y + 15), (x + 10, band_y + 11)], fill=white)
    img = add_grain(img, amp=7, seed=11)
    img.save(os.path.join(TEX_DIR, "jaipur_pink_trim.png"))


def make_sandstone_carved_ashlar():
    img = Image.new("RGB", (SIZE, SIZE), (154, 128, 96))
    draw = ImageDraw.Draw(img)
    rng = random.Random(202)
    rows = 8
    row_h = SIZE // rows
    for r in range(rows):
        y0 = r * row_h
        cols = 4
        col_w = SIZE // cols
        offset = (col_w // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * col_w + offset
            tone = rng.randint(-14, 16)
            warm = rng.randint(-6, 8)
            base = (clamp(206 + tone + warm), clamp(172 + tone), clamp(128 + tone - warm // 2))
            draw.rectangle([x0 + 2, y0 + 2, x0 + col_w - 2, y0 + row_h - 2], fill=base)
            # Top-left chisel highlight & bottom-right bevel shadow
            hi = (clamp(base[0] + 14), clamp(base[1] + 12), clamp(base[2] + 10))
            sh = (clamp(base[0] - 18), clamp(base[1] - 16), clamp(base[2] - 14))
            draw.line([(x0 + 2, y0 + 2), (x0 + col_w - 3, y0 + 2)], fill=hi, width=2)
            draw.line([(x0 + 2, y0 + row_h - 3), (x0 + col_w - 2, y0 + row_h - 3)], fill=sh, width=2)
    img = add_grain(img, amp=8, seed=22)
    img.save(os.path.join(TEX_DIR, "sandstone_carved_ashlar.png"))


def make_fort_rubble_battered():
    img = Image.new("RGB", (SIZE, SIZE), (104, 93, 78))
    draw = ImageDraw.Draw(img)
    rng = random.Random(303)
    # Irregular Aravalli quartzite/sandstone rubble courses
    y = 0
    row_idx = 0
    while y < SIZE:
        rh = rng.randint(28, 46)
        if y + rh > SIZE:
            rh = SIZE - y
        x = -(row_idx % 2) * 24
        while x < SIZE:
            rw = rng.randint(44, 88)
            tone = rng.randint(-26, 22)
            rust = rng.randint(-8, 12)
            col = (clamp(146 + tone + rust), clamp(128 + tone + rust // 2), clamp(104 + tone))
            pts = [
                (x + 3, y + 3),
                (x + rw - 3, y + 2 + rng.randint(0, 3)),
                (x + rw - 2, y + rh - 3),
                (x + 2, y + rh - 2 - rng.randint(0, 3)),
            ]
            for ox in (-SIZE, 0, SIZE):
                draw.polygon([(px + ox, py) for px, py in pts], fill=col, outline=(74, 66, 56))
            x += rw
        y += rh
        row_idx += 1
    img = add_grain(img, amp=10, seed=33)
    img.save(os.path.join(TEX_DIR, "fort_rubble_battered.png"))


def make_kota_checker_plaza():
    # Crisp honed Kota stone & warm sandstone geometric courtyard pavers (no blurry blobs!)
    img = Image.new("RGB", (SIZE, SIZE), (124, 118, 108))
    draw = ImageDraw.Draw(img)
    rng = random.Random(404)
    grid = 8
    cell = SIZE // grid
    for r in range(grid):
        for c in range(grid):
            x0, y0 = c * cell, r * cell
            is_alt = (r + c) % 2 == 0
            t = rng.randint(-7, 7)
            if is_alt:
                col = (clamp(168 + t), clamp(174 + t), clamp(164 + t))  # honed green-grey Kota
            else:
                col = (clamp(192 + t), clamp(178 + t), clamp(154 + t))  # warm buff sandstone paver
            draw.rectangle([x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2], fill=col)
            # Subtle inner honed sheen frame
            hi = (clamp(col[0] + 8), clamp(col[1] + 8), clamp(col[2] + 7))
            draw.rectangle([x0 + 4, y0 + 4, x0 + cell - 5, y0 + cell - 5], outline=hi, width=1)
    img = add_grain(img, amp=5, seed=44)
    img.save(os.path.join(TEX_DIR, "kota_checker_plaza.png"))


def make_makrana_marble_veined():
    img = Image.new("RGB", (SIZE, SIZE), (240, 234, 224))
    draw = ImageDraw.Draw(img)
    rng = random.Random(505)
    # Delicate diagonal Makrana marble veins (wrapped)
    for _ in range(28):
        x0 = rng.randint(0, SIZE)
        y0 = rng.randint(0, SIZE)
        pts = []
        cx, cy = x0, y0
        for step in range(18):
            pts.append((cx, cy))
            cx += rng.randint(14, 30)
            cy += rng.randint(-10, 18)
        vcol = (218, 206, 188)
        for ox in (-SIZE, 0, SIZE):
            for oy in (-SIZE, 0, SIZE):
                draw.line([(px + ox, py + oy) for px, py in pts], fill=vcol, width=rng.randint(1, 3))
    img = img.filter(ImageFilter.GaussianBlur(radius=2))
    draw = ImageDraw.Draw(img)
    # Subtle marble slab ashlar seams
    for y in range(0, SIZE, 128):
        draw.line([(0, y), (SIZE, y)], fill=(212, 204, 192), width=1)
    for x in range(0, SIZE, 128):
        draw.line([(x, 0), (x, SIZE)], fill=(212, 204, 192), width=1)
    img = add_grain(img, amp=4, seed=55)
    img.save(os.path.join(TEX_DIR, "makrana_marble_veined.png"))


def make_chuna_plaster_warm():
    img = Image.new("RGB", (SIZE, SIZE), (224, 212, 192))
    draw = ImageDraw.Draw(img)
    rng = random.Random(606)
    for _ in range(160):
        x, y = rng.randint(0, SIZE - 1), rng.randint(0, SIZE - 1)
        rad = rng.randint(16, 52)
        d = rng.randint(-10, 10)
        col = (clamp(224 + d), clamp(212 + d), clamp(192 + d))
        for ox in (-SIZE, 0, SIZE):
            for oy in (-SIZE, 0, SIZE):
                draw.ellipse((x + ox - rad, y + oy - rad, x + ox + rad, y + oy + rad), fill=col)
    img = img.filter(ImageFilter.GaussianBlur(radius=7))
    img = add_grain(img, amp=6, seed=66)
    img.save(os.path.join(TEX_DIR, "chuna_plaster_warm.png"))


if __name__ == "__main__":
    make_jaipur_pink_trim()
    make_sandstone_carved_ashlar()
    make_fort_rubble_battered()
    make_kota_checker_plaza()
    make_makrana_marble_veined()
    make_chuna_plaster_warm()
    print("Generated 6 seamless 512x512 textures in", TEX_DIR)
