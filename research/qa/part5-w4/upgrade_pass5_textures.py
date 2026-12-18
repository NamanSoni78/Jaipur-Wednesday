#!/usr/bin/env python3
"""
Pass 5 Texture Mastercraft Upgrade for Jaipur Wednesday (Part 5 W4).
Rebuilds the 6 sparse Pass-4 textures in public/assets/objects/tex/handmade_p5w4/
from flat 8-22 KB images into rich, weathered, tileable 512x512 multi-octave
procedural PBR albedo maps with authentic Jaipur stone grain, lime flaking,
mineral veining, mortar joints, rust streaks, and painted Rajasthani signage.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "public/assets/objects/tex/handmade_p5w4"
SIZE = 512


def tileable_fbm(size=SIZE, octaves=(4, 8, 16, 32, 64, 128), weights=(0.38, 0.24, 0.16, 0.10, 0.07, 0.05), seed=42):
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    y = np.linspace(0, 1, size, endpoint=False)
    x = np.linspace(0, 1, size, endpoint=False)
    for freq, w in zip(octaves, weights):
        grid = rng.random((freq, freq), dtype=np.float32)
        gy = y * freq
        gx = x * freq
        iy0 = np.floor(gy).astype(np.int32) % freq
        ix0 = np.floor(gx).astype(np.int32) % freq
        iy1 = (iy0 + 1) % freq
        ix1 = (ix0 + 1) % freq
        fy = gy - np.floor(gy)
        fx = gx - np.floor(gx)
        # smoothstep
        sy = fy * fy * (3 - 2 * fy)
        sx = fx * fx * (3 - 2 * fx)
        v00 = grid[iy0[:, None], ix0[None, :]]
        v10 = grid[iy0[:, None], ix1[None, :]]
        v01 = grid[iy1[:, None], ix0[None, :]]
        v11 = grid[iy1[:, None], ix1[None, :]]
        row0 = v00 * (1 - sx[None, :]) + v10 * sx[None, :]
        row1 = v01 * (1 - sx[None, :]) + v11 * sx[None, :]
        acc += w * (row0 * (1 - sy[:, None]) + row1 * sy[:, None])
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


def save_rgb(arr, name):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    path = os.path.join(OUT_DIR, name)
    Image.fromarray(arr, mode="RGB").save(path, format="PNG", optimize=True)
    print(f"  wrote {path} ({os.path.getsize(path):,} bytes)")


def make_jaipur_pink_plaster():
    # Terracotta lime-wash plaster with subtle flaking, rain streaks, and delicate white lime-line trim
    n1 = tileable_fbm(seed=101)
    n2 = tileable_fbm(octaves=(8, 16, 32, 64, 128), weights=(0.3, 0.25, 0.2, 0.15, 0.1), seed=102)
    fine = tileable_fbm(octaves=(32, 64, 128, 256), weights=(0.3, 0.3, 0.25, 0.15), seed=103)
    # Subtle vertical rain weathering streaks
    streak = tileable_fbm(octaves=(4, 8, 16, 32), weights=(0.4, 0.3, 0.2, 0.1), seed=104)
    streak = np.repeat(streak[:16, :].mean(axis=0, keepdims=True), SIZE, axis=0)

    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    # Authentic Jaipur pink terracotta (#C86E56 .. #D98A73)
    base[..., 0] = 198 + (n1 - 0.5) * 34 + (fine - 0.5) * 18
    base[..., 1] = 112 + (n1 - 0.5) * 26 + (fine - 0.5) * 14
    base[..., 2] = 88 + (n1 - 0.5) * 20 + (fine - 0.5) * 12

    # Subtle weathered lime plaster undercoat peeking through
    flake = np.clip((n2 - 0.72) * 5.0, 0.0, 1.0)[..., None]
    lime_col = np.array([224, 212, 194], dtype=np.float32)
    base = base * (1 - flake * 0.65) + lime_col * (flake * 0.65)

    # Darkened rain dampening / dust gradient along vertical streaks
    dark = (1.0 - 0.16 * streak)[..., None]
    base *= dark

    # Thin horizontal Jaipur chuna-lime dado line bands near top & bottom
    for y0 in (24, 28, SIZE - 32, SIZE - 28):
        base[y0:y0 + 3, :, :] = base[y0:y0 + 3, :, :] * 0.25 + np.array([238, 232, 218]) * 0.75

    # Faint lower-edge dampness/plinth dust
    yg = np.linspace(0, 1, SIZE)[:, None, None]
    damp = np.clip((yg - 0.78) / 0.22, 0, 1) * (0.35 + 0.3 * n2[..., None])
    dust_col = np.array([138, 104, 82], dtype=np.float32)
    base = base * (1 - damp) + dust_col * damp
    save_rgb(base, "jaipur_pink_plaster.png")


def make_makrana_marble_veined():
    # Honed warm-ivory Makrana marble with diagonal organic grey-gold veining and subtle ashlar tile grid
    n1 = tileable_fbm(seed=201)
    n2 = tileable_fbm(octaves=(8, 16, 32, 64, 128), weights=(0.3, 0.25, 0.2, 0.15, 0.1), seed=202)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) / SIZE
    # Domain-warped marble veins
    w1 = np.sin((xx * 2.0 + yy * 1.0 + n1 * 0.65) * 2 * np.pi * 3.0)
    vein1 = np.exp(-np.abs(w1) * 10.5)
    w2 = np.sin((xx * 1.0 - yy * 3.0 + n2 * 0.55) * 2 * np.pi * 2.0)
    vein2 = np.exp(-np.abs(w2) * 16.0) * 0.55

    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    base[..., 0] = 238 + (n1 - 0.5) * 14 + (n2 - 0.5) * 8
    base[..., 1] = 232 + (n1 - 0.5) * 14 + (n2 - 0.5) * 8
    base[..., 2] = 219 + (n1 - 0.5) * 16 + (n2 - 0.5) * 9

    # Blue-grey & warm sepia mineral veins
    vcol1 = np.array([154, 152, 148], dtype=np.float32)
    vcol2 = np.array([186, 174, 152], dtype=np.float32)
    base = base * (1 - vein1[..., None] * 0.55) + vcol1 * (vein1[..., None] * 0.55)
    base = base * (1 - vein2[..., None] * 0.45) + vcol2 * (vein2[..., None] * 0.45)

    # Subtle 2x2 honed slab joints
    for k in (0, SIZE // 2):
        base[k:k + 2, :, :] *= 0.78
        base[:, k:k + 2, :] *= 0.78
    save_rgb(base, "makrana_marble_veined.png")


def make_corrugated_industrial_tin():
    # Weathered galvanized steel corrugated sheet with rust streaks and rivet rows
    n1 = tileable_fbm(seed=301)
    n2 = tileable_fbm(octaves=(16, 32, 64, 128), weights=(0.35, 0.3, 0.2, 0.15), seed=302)
    xx = np.linspace(0, 1, SIZE, endpoint=False)[None, :]
    rib = 0.5 + 0.5 * np.sin(xx * 2 * np.pi * 24.0)
    rib_shade = 0.70 + 0.38 * rib  # crisp rib lighting

    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    base[..., 0] = (146 + (n1 - 0.5) * 26) * rib_shade
    base[..., 1] = (154 + (n1 - 0.5) * 26) * rib_shade
    base[..., 2] = (162 + (n1 - 0.5) * 24) * rib_shade

    # Rust patches along valleys and top/bottom overlaps
    yy = np.linspace(0, 1, SIZE, endpoint=False)[:, None]
    seam = np.exp(-((yy - 0.5) * 24.0) ** 2) + np.exp(-(yy * 22.0) ** 2) + np.exp(-((yy - 1.0) * 22.0) ** 2)
    rust_mask = np.clip((n2 - 0.58) * 2.8 + seam * 0.55 - 0.22 * rib, 0.0, 1.0)[..., None]
    rust_col = np.array([128, 66, 36], dtype=np.float32)
    base = base * (1 - rust_mask * 0.72) + rust_col * (rust_mask * 0.72)

    # Horizontal lap-seam line & subtle rivets
    base[SIZE // 2 - 2:SIZE // 2 + 2, :, :] *= 0.58
    for ry in (14, SIZE // 2 - 12, SIZE // 2 + 12, SIZE - 14):
        for rx in range(10, SIZE, 21):
            base[ry - 2:ry + 2, rx - 2:rx + 2, :] *= 0.65
    save_rgb(base, "corrugated_industrial_tin.png")


def make_amagarh_quartzite_ruin():
    # Coursed dry/lime-mortared Aravalli quartzite rubble blocks (warm ochre, iron-rust, olive-slate)
    n1 = tileable_fbm(seed=401)
    fine = tileable_fbm(octaves=(32, 64, 128, 256), weights=(0.3, 0.3, 0.25, 0.15), seed=402)
    rng = np.random.default_rng(403)
    img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    # Warm lime-dust mortar bed
    img[..., 0] = 152 + (n1 - 0.5) * 26
    img[..., 1] = 132 + (n1 - 0.5) * 22
    img[..., 2] = 104 + (n1 - 0.5) * 18

    row_heights = [46, 38, 52, 42, 48, 40, 50, 44, 48, 52, 52]
    y = 0
    palette = [
        (168, 122, 82),
        (148, 108, 76),
        (132, 102, 78),
        (178, 138, 96),
        (118, 96, 78),
        (156, 114, 72),
    ]
    row_idx = 0
    while y < SIZE:
        rh = min(row_heights[row_idx % len(row_heights)], SIZE - y)
        x = int(rng.integers(0, 36)) if row_idx % 2 else 0
        while x < SIZE:
            bw = int(rng.integers(48, 96))
            col = np.array(palette[int(rng.integers(0, len(palette)))], dtype=np.float32)
            col += rng.uniform(-14, 14, size=3)
            x0, x1 = x + 3, min(SIZE, x + bw - 3)
            y0, y1 = y + 3, min(SIZE, y + rh - 3)
            if x1 > x0 and y1 > y0:
                img[y0:y1, x0:x1, :] = col
                # Top highlight & bottom shadow bevel
                img[y0:min(y1, y0 + 3), x0:x1, :] += 14
                img[max(y0, y1 - 3):y1, x0:x1, :] -= 18
            x += bw
        y += rh
        row_idx += 1

    # Overlay stone grain and lichen speckling
    img += (fine[..., None] - 0.5) * 34.0
    moss = np.clip((n1 - 0.72) * 3.8, 0.0, 1.0)[..., None]
    moss_col = np.array([98, 102, 72], dtype=np.float32)
    img = img * (1 - moss * 0.45) + moss_col * (moss * 0.45)
    save_rgb(img, "amagarh_quartzite_ruin.png")


def make_carved_ghat_sandstone():
    # Dressed Dholpur buff sandstone ashlar courses with carved Mughal lotus frieze bands
    n1 = tileable_fbm(seed=501)
    fine = tileable_fbm(octaves=(32, 64, 128, 256), weights=(0.3, 0.3, 0.25, 0.15), seed=502)
    rng = np.random.default_rng(503)

    img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    img[..., 0] = 178 + (n1 - 0.5) * 24
    img[..., 1] = 140 + (n1 - 0.5) * 20
    img[..., 2] = 98 + (n1 - 0.5) * 18

    course_h = 64
    for r in range(SIZE // course_h):
        y0 = r * course_h
        offset = 64 if r % 2 else 0
        for c in range(-1, SIZE // 128 + 2):
            x0 = max(0, c * 128 + offset)
            x1 = min(SIZE, (c + 1) * 128 + offset)
            if x1 <= x0:
                continue
            tint = rng.uniform(-12, 12)
            img[y0 + 2:y0 + course_h - 2, x0 + 2:x1 - 2, 0] += tint
            img[y0 + 2:y0 + course_h - 2, x0 + 2:x1 - 2, 1] += tint * 0.85
            img[y0 + 2:y0 + course_h - 2, x0 + 2:x1 - 2, 2] += tint * 0.7
            # Mortar groove
            img[y0:y0 + 3, x0:x1, :] *= 0.68
            if x0 > 0:
                img[y0:y0 + course_h, x0:min(SIZE, x0 + 3), :] *= 0.68

    # Carved sandstone relief bands (top and mid)
    for by in (128, 384):
        img[by - 10:by + 10, :, :] *= 0.88
        for cx in range(16, SIZE, 32):
            yy, xx = np.ogrid[by - 8:by + 8, max(0, cx - 10):min(SIZE, cx + 10)]
            d = ((xx - cx) / 9.0) ** 2 + ((yy - by) / 7.0) ** 2
            ring = (d >= 0.45) & (d <= 0.95)
            img[by - 8:by + 8, max(0, cx - 10):min(SIZE, cx + 10)][ring] += 20

    img += (fine[..., None] - 0.5) * 28.0
    save_rgb(img, "carved_ghat_sandstone.png")


def make_painted_dhaba_signage():
    # Weathered hand-painted Rajasthani SH-55 / Agra Road Dhaba signboard
    n1 = tileable_fbm(seed=601)
    fine = tileable_fbm(octaves=(32, 64, 128, 256), weights=(0.3, 0.3, 0.25, 0.15), seed=602)
    pil = Image.new("RGB", (SIZE, SIZE), (236, 182, 58))
    draw = ImageDraw.Draw(pil)

    # Terracotta outer Rajasthani border + inner navy & cream pinstripe
    draw.rectangle([0, 0, SIZE - 1, SIZE - 1], outline=(168, 44, 30), width=26)
    draw.rectangle([30, 30, SIZE - 31, SIZE - 31], outline=(24, 52, 92), width=10)
    draw.rectangle([44, 44, SIZE - 45, SIZE - 45], outline=(246, 238, 214), width=5)

    # Top terracotta arch header band
    draw.rectangle([52, 56, SIZE - 53, 152], fill=(168, 44, 30))
    # Decorative corner lotus dots
    for cx in (78, SIZE - 79):
        for cy in (104, 412):
            draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(246, 210, 82), outline=(24, 52, 92), width=3)

    # Bottom green chai/bhojanalaya strip
    draw.rectangle([52, 368, SIZE - 53, 456], fill=(28, 108, 62))

    # Load fallback font cleanly
    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
        font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()

    draw.text((SIZE // 2, 104), "SH-55 DHABA", fill=(252, 238, 198), font=font_lg, anchor="mm")
    draw.text((SIZE // 2, 224), "JAIPUR • AGRA RD", fill=(24, 44, 78), font=font_md, anchor="mm")
    draw.text((SIZE // 2, 294), "DAL BAATI • CHAI", fill=(158, 38, 26), font=font_md, anchor="mm")
    draw.text((SIZE // 2, 412), "24 HR HIGHWAY STOP", fill=(248, 240, 212), font=font_sm, anchor="mm")

    arr = np.array(pil, dtype=np.float32)
    # Apply weathered sun-fade & paint chip noise
    arr += (n1[..., None] - 0.5) * 26.0 + (fine[..., None] - 0.5) * 20.0
    chip = np.clip((n1 - 0.78) * 5.0, 0.0, 1.0)[..., None]
    rust = np.array([122, 86, 58], dtype=np.float32)
    arr = arr * (1 - chip * 0.55) + rust * (chip * 0.55)
    save_rgb(arr, "painted_dhaba_signage.png")


if __name__ == "__main__":
    print("Upgrading 6 Pass-4 textures to high-detail 512x512 weathered PBR maps...")
    make_jaipur_pink_plaster()
    make_makrana_marble_veined()
    make_corrugated_industrial_tin()
    make_amagarh_quartzite_ruin()
    make_carved_ghat_sandstone()
    make_painted_dhaba_signage()
    print("Done.")
