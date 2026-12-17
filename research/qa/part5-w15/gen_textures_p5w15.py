#!/usr/bin/env python3
"""Generate 8 crisp 512x512 procedural Jaipur architectural PBR textures in
public/assets/objects/tex/handmade_p5w15/ for Part 5 Work Order 15."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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

# 1. jaipur_pink_plaster.png — authentic warm Jaipur geru-terracotta lime plaster + subtle chuna filigree top/bottom band
def gen_jaipur_pink_plaster():
    n1 = make_noise(101, scale=24.0, octaves=4)
    n2 = make_noise(102, scale=4.0, octaves=2)
    y = np.linspace(0, 1, S)[:, None]
    # Warm terracotta pink base (#c96a58) with subtle vertical monsoon wash and lime-plaster mottling
    base = np.zeros((S, S, 3), dtype=np.float32)
    base[..., 0] = 198 + (n1 - 0.5) * 30 + (n2 - 0.5) * 14 - (y ** 2.5) * 26
    base[..., 1] = 104 + (n1 - 0.5) * 22 + (n2 - 0.5) * 10 - (y ** 2.5) * 22
    base[..., 2] = 88  + (n1 - 0.5) * 18 + (n2 - 0.5) * 8  - (y ** 2.5) * 18
    # Subtle horizontal plaster lift lines
    for row in range(64, S, 64):
        base[row-1:row+1, :, :] *= 0.94
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # Iconic Jaipur white chuna lime-wash decorative frieze band near top
    dr.rectangle([0, 14, S, 22], fill=(242, 236, 225))
    dr.rectangle([0, 28, S, 32], fill=(235, 226, 212))
    # Subtle painted scalloped/floral dots between chuna lines
    for x in range(16, S, 32):
        dr.polygon([(x, 22), (x+6, 27), (x-6, 27)], fill=(238, 230, 218))
    save_tex("jaipur_pink_plaster", img)

# 2. jaipur_ochre_haveli.png — carved Karauli sandstone & golden-ochre haveli ashlar masonry
def gen_jaipur_ochre_haveli():
    n1 = make_noise(201, scale=18.0, octaves=4)
    n2 = make_noise(202, scale=3.0, octaves=2)
    base = np.zeros((S, S, 3), dtype=np.float32)
    base[..., 0] = 212 + (n1 - 0.5) * 26 + (n2 - 0.5) * 12
    base[..., 1] = 152 + (n1 - 0.5) * 22 + (n2 - 0.5) * 10
    base[..., 2] = 100 + (n1 - 0.5) * 18 + (n2 - 0.5) * 8
    # Ashlar stone course joints
    course_h = 42
    for r_idx, row in enumerate(range(0, S, course_h)):
        base[max(0, row):min(S, row+2), :, :] *= 0.78
        off = (r_idx % 2) * 48
        for col in range(off, S, 96):
            r_end = min(S, row + course_h)
            base[row:r_end, max(0, col):min(S, col+2), :] *= 0.80
            # Slight per-block tone variation
            shift = (((r_idx * 31 + col * 17) % 19) - 9) * 1.4
            base[row+2:r_end, col+2:min(S, col+96), :] += shift
    save_tex("jaipur_ochre_haveli", base)

# 3. jaipur_jaali_screen.png — intricate carved Rajasthani sandstone jaali lattice & cusped arch
def gen_jaipur_jaali_screen():
    img = Image.new("RGB", (S, S), (226, 206, 178))
    dr = ImageDraw.Draw(img)
    # Dark interior recess behind carved jaali
    dr.rectangle([28, 28, S-28, S-28], fill=(38, 28, 24))
    # Carved sandstone diamond/octagonal jaali lattice bars
    step = 44
    for y in range(28, S-20, step):
        for x in range(28, S-20, step):
            cx, cy = x + step // 2, y + step // 2
            r = step // 2 - 4
            # Sandstone octagonal star frame
            dr.polygon([
                (cx, cy - r - 3), (cx + r + 3, cy),
                (cx, cy + r + 3), (cx - r - 3, cy)
            ], outline=(218, 194, 162), width=5)
            dr.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], outline=(204, 178, 144), width=3)
    # Outer carved sandstone window surround & cusped Rajputana arch top
    dr.rectangle([0, 0, S, 36], fill=(214, 176, 148))
    dr.rectangle([0, S-36, S, S], fill=(214, 176, 148))
    dr.rectangle([0, 0, 36, S], fill=(214, 176, 148))
    dr.rectangle([S-36, 0, S, S], fill=(214, 176, 148))
    # Cusped arch spandrels in upper corners
    dr.polygon([(36, 36), (170, 36), (36, 150)], fill=(206, 154, 132))
    dr.polygon([(S-36, 36), (S-170, 36), (S-36, 150)], fill=(206, 154, 132))
    # White chuna inner outline
    dr.rectangle([34, 34, S-34, S-34], outline=(244, 238, 226), width=4)
    save_tex("jaipur_jaali_screen", img)

# 4. jaipur_awning_stripe.png — vibrant striped Jaipur bazaar canvas awning (terracotta, saffron, cream)
def gen_jaipur_awning_stripe():
    arr = np.zeros((S, S, 3), dtype=np.float32)
    n = make_noise(401, scale=3.0, octaves=2)
    palette = [
        (188, 54, 42),   # terracotta red
        (244, 232, 206), # warm cotton cream
        (218, 128, 34),  # saffron marigold
        (244, 232, 206), # cream
    ]
    stripe_w = 32
    for x in range(S):
        c = palette[(x // stripe_w) % len(palette)]
        # Subtle canvas sag shading across stripe
        local = (x % stripe_w) / stripe_w
        fold = 0.90 + 0.14 * math.sin(local * math.pi)
        arr[:, x, 0] = c[0] * fold
        arr[:, x, 1] = c[1] * fold
        arr[:, x, 2] = c[2] * fold
    # Add woven fabric grain
    arr += (n[..., None] - 0.5) * 18.0
    # Scalloped bottom valance hem
    arr[S-28:S-22, :, :] *= 0.72
    save_tex("jaipur_awning_stripe", arr)

# 5. jaipur_sign_fascia.png — iconic Jaipur Old City pink-ground white-lettering heritage bazaar fascia
def gen_jaipur_sign_fascia():
    img = Image.new("RGB", (S, S), (182, 74, 68))
    dr = ImageDraw.Draw(img)
    # Subtle plaster grain
    n = make_noise(501, scale=10.0, octaves=3)
    arr = np.asarray(img, dtype=np.float32) + (n[..., None] - 0.5) * 16.0
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # Double crisp white Jaipur heritage border
    dr.rectangle([16, 22, S-16, S-22], outline=(248, 244, 236), width=8)
    dr.rectangle([32, 38, S-32, S-38], outline=(240, 232, 218), width=3)
    # Decorative corner lotus diamonds
    for cx, cy in [(52, 58), (S-52, 58), (52, S-58), (S-52, S-58)]:
        dr.polygon([(cx, cy-12), (cx+12, cy), (cx, cy+12), (cx-12, cy)], fill=(248, 242, 230))
    # Stylized bold Devanagari + English shop title bars (clean, legible from street without gibberish)
    # Upper Devanagari-style Shirorekha (headline bar) + crisp glyph strokes
    dr.rectangle([90, 140, S-90, 152], fill=(252, 248, 240))
    for x in range(100, S-100, 28):
        dr.rectangle([x, 152, x+8, 214], fill=(252, 248, 240))
        dr.arc([x-6, 158, x+18, 198], 0, 270, fill=(252, 248, 240), width=5)
    # Lower Latin-style bold heritage shop lettering blocks
    for x in range(86, S-86, 30):
        dr.rectangle([x, 268, x+18, 336], outline=(250, 244, 232), width=6)
    # Subtle gold accent divider
    dr.rectangle([120, 236, S-120, 244], fill=(244, 206, 128))
    save_tex("jaipur_sign_fascia", img)

# 6. jaipur_carved_plinth.png — dressed Dholpur red & Karauli buff sandstone foundation plinth
def gen_jaipur_carved_plinth():
    n1 = make_noise(601, scale=14.0, octaves=4)
    n2 = make_noise(602, scale=3.0, octaves=2)
    base = np.zeros((S, S, 3), dtype=np.float32)
    base[..., 0] = 136 + (n1 - 0.5) * 28 + (n2 - 0.5) * 14
    base[..., 1] = 74  + (n1 - 0.5) * 18 + (n2 - 0.5) * 10
    base[..., 2] = 62  + (n1 - 0.5) * 14 + (n2 - 0.5) * 8
    ch = 64
    for ri, row in enumerate(range(0, S, ch)):
        base[row:min(S, row+4), :, :] *= 0.62
        off = (ri % 2) * 64
        for col in range(off, S, 128):
            base[row:min(S, row+ch), col:min(S, col+4), :] *= 0.62
            shift = (((ri * 19 + col * 11) % 15) - 7) * 2.0
            base[row+4:min(S, row+ch), col+4:min(S, col+128), :] += shift
    save_tex("jaipur_carved_plinth", base)

# 7. jaipur_kund_water.png — shimmering turquoise-teal royal stepwell/fountain water
def gen_jaipur_kund_water():
    n1 = make_noise(701, scale=16.0, octaves=4)
    n2 = make_noise(702, scale=5.0, octaves=3)
    x = np.linspace(0, 6 * math.pi, S)[None, :]
    y = np.linspace(0, 6 * math.pi, S)[:, None]
    r = np.hypot(x - 3 * math.pi, y - 3 * math.pi)
    ripples = 0.5 + 0.5 * np.sin(r * 3.5 + n2 * 4.0)
    caustic = np.clip((n1 * 0.6 + ripples * 0.4) ** 2.2, 0.0, 1.0)
    arr = np.zeros((S, S, 3), dtype=np.float32)
    arr[..., 0] = 36  + caustic * 118
    arr[..., 1] = 148 + caustic * 92
    arr[..., 2] = 172 + caustic * 78
    save_tex("jaipur_kund_water", arr)

# 8. jaipur_kota_paver.png — honed grey-green Kota stone & buff sandstone plaza flagstones
def gen_jaipur_kota_paver():
    n1 = make_noise(801, scale=12.0, octaves=3)
    n2 = make_noise(802, scale=3.0, octaves=2)
    base = np.zeros((S, S, 3), dtype=np.float32)
    tile = 64
    for ri, row in enumerate(range(0, S, tile)):
        for ci, col in enumerate(range(0, S, tile)):
            # Checker/running variation between cool Kota grey-green and warm sandstone buff
            if (ri + ci) % 3 == 0:
                c = (182, 174, 158)
            elif (ri + ci) % 3 == 1:
                c = (158, 166, 162)
            else:
                c = (172, 168, 156)
            base[row:row+tile, col:col+tile, 0] = c[0]
            base[row:row+tile, col:col+tile, 1] = c[1]
            base[row:row+tile, col:col+tile, 2] = c[2]
            # Crisp stone bevel & mortar seam
            base[row:row+3, col:col+tile, :] *= 0.72
            base[row:row+tile, col:col+3, :] *= 0.72
    base += (n1[..., None] - 0.5) * 18.0 + (n2[..., None] - 0.5) * 10.0
    save_tex("jaipur_kota_paver", base)

if __name__ == "__main__":
    print("Generating 8 crisp 512x512 Jaipur textures in public/assets/objects/tex/handmade_p5w15/ ...")
    gen_jaipur_pink_plaster()
    gen_jaipur_ochre_haveli()
    gen_jaipur_jaali_screen()
    gen_jaipur_awning_stripe()
    gen_jaipur_sign_fascia()
    gen_jaipur_carved_plinth()
    gen_jaipur_kund_water()
    gen_jaipur_kota_paver()
    print("DONE generating 8 textures.")
