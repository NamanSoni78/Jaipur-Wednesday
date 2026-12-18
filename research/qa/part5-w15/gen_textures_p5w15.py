#!/usr/bin/env python3
"""Generate 8 crisp 512x512 procedural Jaipur architectural PBR textures in
public/assets/objects/tex/handmade_p5w15/ for Part 5 Work Order 15 (Round 3).

CRITICAL PBR RULE: Three.js multiplies material.color * map.
Therefore tintable wall/plinth/paver textures are authored as bright, high-value
(215-248) neutral-warm architectural surface maps with crisp stucco grain,
mortar joints, carved ashlar bevels, and subtle chuna filigree so partColors
renders true sunlit Jaipur Pink (#e49b88), Aravalli Buff (#e4be92), and
dressed sandstone without double-darkening.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path("/tmp/jw15/public/assets/objects/tex/handmade_p5w15")
OUT.mkdir(parents=True, exist_ok=True)
S = 512


def make_noise(seed, scale=8.0, octaves=3):
    rng = np.random.default_rng(seed)
    acc = np.zeros((S, S), dtype=np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        g = max(4, int(S / (scale * (2 ** o))))
        grid = rng.random((g, g), dtype=np.float32)
        img = Image.fromarray((grid * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
        acc += (np.asarray(img, dtype=np.float32) / 255.0) * amp
        tot += amp
        amp *= 0.5
    return acc / tot


def save_tex(name, arr_or_img):
    if isinstance(arr_or_img, np.ndarray):
        arr = np.clip(arr_or_img, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr, mode="RGB")
    else:
        img = arr_or_img.convert("RGB")
    p = OUT / f"{name}.png"
    img.save(p, optimize=True)
    print(f"  wrote {p.name} ({p.stat().st_size // 1024} KB)")


# 1. jaipur_pink_plaster.png — bright tintable lime-plaster stucco + chuna heritage border linework
def gen_jaipur_pink_plaster():
    n1 = make_noise(101, scale=22.0, octaves=4)
    n2 = make_noise(102, scale=4.0, octaves=2)
    y = np.linspace(0, 1, S)[:, None]
    # High-value neutral-warm plaster (225-248) so partColors tinting stays bright & sunlit!
    lum = 236.0 + (n1 - 0.5) * 20.0 + (n2 - 0.5) * 10.0 - (y ** 2.6) * 16.0
    base = np.stack([lum, lum - 3.0, lum - 6.0], axis=-1)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Crisp white chuna heritage decorative top & bottom filigree border
    d.rectangle([0, 8, S, 16], fill=(255, 252, 248))
    d.rectangle([0, 24, S, 28], fill=(252, 246, 240))
    for x in range(8, S, 32):
        d.polygon([(x + 12, 28), (x + 20, 38), (x + 12, 48), (x + 4, 38)], outline=(255, 250, 244), width=2)
    d.rectangle([0, S - 20, S, S - 12], fill=(255, 252, 248))
    # Subtle horizontal plaster lift joints
    for row in range(128, S - 40, 128):
        d.line([(0, row), (S, row)], fill=(208, 202, 196), width=1)
    save_tex("jaipur_pink_plaster", img)


# 2. jaipur_ochre_haveli.png — bright tintable dressed Aravalli sandstone ashlar blocks
def gen_jaipur_ochre_haveli():
    n1 = make_noise(201, scale=18.0, octaves=4)
    n2 = make_noise(202, scale=3.5, octaves=2)
    lum = 232.0 + (n1 - 0.5) * 22.0 + (n2 - 0.5) * 12.0
    base = np.stack([lum + 3.0, lum - 1.0, lum - 8.0], axis=-1)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    row_h = 64
    for ri, y0 in enumerate(range(0, S, row_h)):
        d.line([(0, y0), (S, y0)], fill=(178, 166, 152), width=2)
        d.line([(0, y0 + 2), (S, y0 + 2)], fill=(250, 244, 236), width=1)
        off = 48 if (ri % 2) else 0
        for x0 in range(off, S, 96):
            d.line([(x0, y0), (x0, y0 + row_h)], fill=(182, 170, 156), width=2)
    save_tex("jaipur_ochre_haveli", img)


# 3. jaipur_jaali_screen.png — crisp carved Rajasthani sandstone lattice over warm shaded interior
def gen_jaipur_jaali_screen():
    img = Image.new("RGB", (S, S), (58, 38, 30))
    d = ImageDraw.Draw(img)
    stone = (232, 206, 176)
    stone_hi = (246, 228, 202)
    stone_sh = (182, 152, 122)
    d.rectangle([0, 0, S - 1, S - 1], outline=stone, width=22)
    d.rectangle([22, 22, S - 23, S - 23], outline=stone_hi, width=5)
    step = 48
    for y in range(28, S - 28, step):
        for x in range(28, S - 28, step):
            cx, cy = x + step // 2, y + step // 2
            r = step // 2 - 3
            d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=stone, width=5)
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=stone_hi, width=2)
            d.line([(cx - r, cy), (cx + r, cy)], fill=stone_sh, width=2)
            d.line([(cx, cy - r), (cx, cy + r)], fill=stone_sh, width=2)
    # Cusped Mughal arch header inside frame
    d.arc([34, 34, S - 34, S // 2], start=180, end=360, fill=stone_hi, width=10)
    save_tex("jaipur_jaali_screen", img)


# 4. jaipur_awning_stripe.png — vibrant Jaipur saffron-crimson-cream striped bazaar awning
def gen_jaipur_awning_stripe():
    n = make_noise(401, scale=6.0, octaves=2)
    img = Image.new("RGB", (S, S), (245, 236, 220))
    d = ImageDraw.Draw(img)
    palette = [(214, 78, 52), (248, 240, 226), (228, 146, 44), (248, 240, 226)]
    stripe_w = 32
    for i, x in enumerate(range(0, S, stripe_w)):
        d.rectangle([x, 0, x + stripe_w, S], fill=palette[i % len(palette)])
    # Subtle woven canvas texture
    arr = np.asarray(img, dtype=np.float32)
    arr += (n[..., None] - 0.5) * 16.0
    # Scalloped bottom valance shadow
    arr[S - 28:, :, :] *= 0.85
    save_tex("jaipur_awning_stripe", arr)


# 5. jaipur_sign_fascia.png — authentic Jaipur Municipal Pink-and-White Bazaar Fascia Signboard
def gen_jaipur_sign_fascia():
    img = Image.new("RGB", (S, S), (210, 114, 96))
    d = ImageDraw.Draw(img)
    # Crisp double white Rajasthani border frame
    d.rectangle([10, 16, S - 10, S - 16], outline=(252, 248, 242), width=8)
    d.rectangle([26, 32, S - 26, S - 32], outline=(252, 248, 242), width=3)
    # Corner lotus medallions
    for cx, cy in [(40, 46), (S - 40, 46), (40, S - 46), (S - 40, S - 46)]:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(252, 248, 242))
    # Stylized Devanagari / Hindi + English Jaipur bazaar lettering bar
    d.line([(68, 154), (S - 68, 154)], fill=(255, 250, 244), width=10)
    rng = np.random.default_rng(505)
    x = 76
    while x < S - 88:
        w = int(rng.integers(18, 36))
        d.rectangle([x, 154, x + 8, 218], fill=(255, 250, 244))
        d.arc([x + 4, 162, x + w + 8, 206], start=0, end=270, fill=(255, 250, 244), width=7)
        x += w + 14
    # Lower crisp white English block lettering blocks
    x = 84
    while x < S - 92:
        w = int(rng.integers(14, 28))
        d.rectangle([x, 280, x + w, 336], outline=(255, 250, 244), width=6)
        x += w + 10
    # Warm gold heritage motif divider
    d.rectangle([140, 386, S - 140, 396], fill=(248, 214, 132))
    save_tex("jaipur_sign_fascia", img)


# 6. jaipur_carved_plinth.png — bright tintable dressed red-sandstone ashlar plinth
def gen_jaipur_carved_plinth():
    n1 = make_noise(601, scale=14.0, octaves=3)
    lum = 216.0 + (n1 - 0.5) * 26.0
    base = np.stack([lum + 4.0, lum - 2.0, lum - 8.0], axis=-1)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for ri, y0 in enumerate(range(0, S, 64)):
        d.rectangle([0, y0, S, y0 + 4], fill=(138, 126, 118))
        d.line([(0, y0 + 5), (S, y0 + 5)], fill=(244, 236, 228), width=2)
        off = 64 if (ri % 2) else 0
        for x0 in range(off, S, 128):
            d.rectangle([x0, y0, x0 + 4, y0 + 64], fill=(142, 130, 122))
    save_tex("jaipur_carved_plinth", img)


# 7. jaipur_kund_water.png — luminous turquoise-blue royal stepwell/fountain water
def gen_jaipur_kund_water():
    n1 = make_noise(701, scale=18.0, octaves=4)
    n2 = make_noise(702, scale=6.0, octaves=3)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rip = 0.5 + 0.5 * np.sin((xx * 0.08 + n1 * 4.5) + np.cos(yy * 0.07 + n2 * 3.8))
    caustic = np.power(rip, 3.0)
    arr = np.zeros((S, S, 3), dtype=np.float32)
    arr[..., 0] = 44 + caustic * 135 + n2 * 26
    arr[..., 1] = 178 + caustic * 68 + n1 * 22
    arr[..., 2] = 208 + caustic * 44 + n1 * 18
    save_tex("jaipur_kund_water", arr)


# 8. jaipur_kota_paver.png — bright honed Kota stone courtyard flagstones
def gen_jaipur_kota_paver():
    n1 = make_noise(801, scale=14.0, octaves=3)
    lum = 224.0 + (n1 - 0.5) * 20.0
    base = np.stack([lum - 2.0, lum, lum - 3.0], axis=-1)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(808)
    tile = 64
    for y0 in range(0, S, tile):
        for x0 in range(0, S, tile):
            dv = int(rng.integers(-14, 14))
            col = (
                max(0, min(255, 222 + dv)),
                max(0, min(255, 220 + dv)),
                max(0, min(255, 212 + dv)),
            )
            d.rectangle([x0 + 2, y0 + 2, x0 + tile - 2, y0 + tile - 2], fill=col)
            d.rectangle([x0, y0, x0 + tile, y0 + tile], outline=(164, 160, 152), width=2)
    save_tex("jaipur_kota_paver", img)


if __name__ == "__main__":
    print("Generating Round-3 bright non-darkening Jaipur PBR textures...")
    gen_jaipur_pink_plaster()
    gen_jaipur_ochre_haveli()
    gen_jaipur_jaali_screen()
    gen_jaipur_awning_stripe()
    gen_jaipur_sign_fascia()
    gen_jaipur_carved_plinth()
    gen_jaipur_kund_water()
    gen_jaipur_kota_paver()
    print("DONE!")
