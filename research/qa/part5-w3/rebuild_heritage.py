#!/usr/bin/env python3
"""
Phase 3: Rebuild all 30 heritage textures (64x64 -> crisp 128x128 tileable)
and upgrade all 171 heritage recipes to GTA-6 Jaipur physical-palette bar
while strictly preserving all recipe IDs, variant names, and bbox compatibility.
"""
import json, math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
TEX_DIR = ROOT / "public/assets/objects/tex/heritage"
CAT_DIR = ROOT / "public/assets/objects/catalog/heritage"
S = 128


def fbm_tile(seed: int, octaves=(4, 8, 16, 32), weights=(0.45, 0.3, 0.15, 0.1)):
    rng = np.random.default_rng(seed)
    acc = np.zeros((S, S), dtype=np.float32)
    for freq, w in zip(octaves, weights):
        grid = rng.random((freq, freq)).astype(np.float32)
        # bilinear tileable upsample
        ys = np.linspace(0, freq, S, endpoint=False)
        xs = np.linspace(0, freq, S, endpoint=False)
        y0 = np.floor(ys).astype(int) % freq
        x0 = np.floor(xs).astype(int) % freq
        y1 = (y0 + 1) % freq
        x1 = (x0 + 1) % freq
        fy = (ys - np.floor(ys))[:, None]
        fx = (xs - np.floor(xs))[None, :]
        # smoothstep
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        top = grid[y0[:, None], x0[None, :]] * (1 - fx) + grid[y0[:, None], x1[None, :]] * fx
        bot = grid[y1[:, None], x0[None, :]] * (1 - fx) + grid[y1[:, None], x1[None, :]] * fx
        acc += (top * (1 - fy) + bot * fy) * w
    return np.clip(acc, 0.0, 1.0)


def make_rgb(base_rgb, noise, contrast=0.22, streak=0.0, seed=1):
    arr = np.zeros((S, S, 3), dtype=np.float32)
    n = (noise - 0.5) * 2.0 * contrast
    if streak > 0:
        # vertical monsoon weathering streaks
        rng = np.random.default_rng(seed + 99)
        col = rng.normal(0, 1, S).astype(np.float32)
        col = np.convolve(np.pad(col, 2, mode="wrap"), np.ones(5) / 5.0, mode="valid")
        vert = np.linspace(0.7, 1.2, S)[:, None]
        n = n - np.clip(col[None, :] * vert, 0, 1) * streak
    for c in range(3):
        arr[:, :, c] = np.clip(base_rgb[c] * (1.0 + n), 0, 255)
    return arr


def draw_ashlar(base_rgb, mortar_rgb, rows=6, cols=3, seed=10, contrast=0.22, jitter=12):
    noise = fbm_tile(seed)
    grain = fbm_tile(seed + 100, octaves=(16, 32, 64), weights=(0.4, 0.35, 0.25))
    arr = make_rgb(base_rgb, noise * 0.65 + grain * 0.35, contrast=contrast, streak=0.06, seed=seed)
    rng = random.Random(seed)
    rh = S / rows
    cw = S / cols
    for r in range(rows):
        y0 = int(round(r * rh))
        y1 = int(round((r + 1) * rh))
        offset = (cw * 0.5) if (r % 2 == 1) else 0.0
        for c in range(cols + 1):
            x0 = int(round(c * cw - offset))
            x1 = int(round((c + 1) * cw - offset))
            tint = 1.0 + rng.uniform(-0.12, 0.12)
            # apply per-block tint with wrapping
            xs = np.arange(x0, x1) % S
            ys = np.arange(y0, y1) % S
            arr[np.ix_(ys, xs)] = np.clip(arr[np.ix_(ys, xs)] * tint, 0, 255)
            # top highlight + bottom shadow bevel
            arr[y0 % S, xs] = np.clip(arr[y0 % S, xs] * 1.12, 0, 255)
            arr[(y1 - 1) % S, xs] = np.clip(arr[(y1 - 1) % S, xs] * 0.78, 0, 255)
            # vertical mortar seam
            arr[ys, x0 % S] = mortar_rgb
            arr[ys, (x0 + 1) % S] = np.clip(arr[ys, (x0 + 1) % S] * 0.85, 0, 255)
        # horizontal mortar seam
        arr[y0 % S, :] = mortar_rgb
        arr[(y0 + 1) % S, :] = mortar_rgb
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def draw_rubble(base_rgb, mortar_rgb, seed=20):
    noise = fbm_tile(seed)
    grain = fbm_tile(seed + 55, octaves=(16, 32, 64), weights=(0.35, 0.35, 0.3))
    arr = make_rgb(mortar_rgb, grain, contrast=0.18, seed=seed)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(img)
    rng = random.Random(seed)
    # Irregular Aravalli quartzite & sandstone rubble courses
    rows = 8
    rh = S // rows
    for r in range(rows):
        x = rng.randint(-8, 4)
        while x < S + 16:
            w = rng.randint(14, 28)
            h = rng.randint(rh - 3, rh + 2)
            y = r * rh + rng.randint(-1, 1)
            shade = rng.uniform(0.76, 1.18)
            warm = rng.uniform(-10, 14)
            col = (
                int(np.clip(base_rgb[0] * shade + warm, 0, 255)),
                int(np.clip(base_rgb[1] * shade + warm * 0.6, 0, 255)),
                int(np.clip(base_rgb[2] * shade - warm * 0.3, 0, 255)),
            )
            # draw wrapped copies for seamless tiling
            for dx in (-S, 0, S):
                for dy in (-S, 0, S):
                    bx0, by0 = x + dx + 1, y + dy + 1
                    bx1, by1 = x + dx + w - 2, y + dy + h - 2
                    if bx1 >= 0 and bx0 < S and by1 >= 0 and by0 < S:
                        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=3, fill=col)
                        # top rim highlight
                        hl = tuple(min(255, int(v * 1.15)) for v in col)
                        draw.line([bx0 + 2, by0 + 1, bx1 - 2, by0 + 1], fill=hl, width=1)
            x += w
    # blend fine stone grain over rubble
    final = np.array(img, dtype=np.float32) * (0.86 + 0.28 * grain[:, :, None])
    return Image.fromarray(np.clip(final, 0, 255).astype(np.uint8), "RGB")


def draw_jaali(pattern: str, stone_rgb=(216, 198, 168), seed=30):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # solid stone background first, then punch crisp alpha cutouts
    noise = fbm_tile(seed, octaves=(8, 16, 32), weights=(0.4, 0.35, 0.25))
    rgb = make_rgb(stone_rgb, noise, contrast=0.16, seed=seed)
    rgba = np.dstack([rgb, np.full((S, S, 1), 255.0, dtype=np.float32)])
    img = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    draw = ImageDraw.Draw(img)
    # border frame
    if pattern == "rajput":
        # 4x4 octagonal lattice cutouts
        step = 32
        for gy in range(4):
            for gx in range(4):
                cx, cy = gx * step + step // 2, gy * step + step // 2
                pts = [
                    (cx - 5, cy - 11), (cx + 5, cy - 11),
                    (cx + 11, cy - 5), (cx + 11, cy + 5),
                    (cx + 5, cy + 11), (cx - 5, cy + 11),
                    (cx - 11, cy + 5), (cx - 11, cy - 5),
                ]
                draw.polygon(pts, fill=(0, 0, 0, 0))
    elif pattern == "mughal":
        # 4x4 8-pointed star / diamond lattice
        step = 32
        for gy in range(4):
            for gx in range(4):
                cx, cy = gx * step + step // 2, gy * step + step // 2
                draw.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=(0, 0, 0, 0))
                draw.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(0, 0, 0, 0))
    elif pattern == "floral":
        # 4x4 quatrefoil floral cutouts
        step = 32
        for gy in range(4):
            for gx in range(4):
                cx, cy = gx * step + step // 2, gy * step + step // 2
                for ox, oy in [(-6, 0), (6, 0), (0, -6), (0, 6)]:
                    draw.ellipse([cx + ox - 5, cy + oy - 5, cx + ox + 5, cy + oy + 5], fill=(0, 0, 0, 0))
    else:  # islamic_heavy
        # Heavy geometric star-and-cross
        step = 32
        for gy in range(4):
            for gx in range(4):
                cx, cy = gx * step + step // 2, gy * step + step // 2
                draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(0, 0, 0, 0))
                draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(*stone_rgb, 255))
    return img


def draw_carved_band(kind: str, base_rgb=(210, 188, 152), dark_rgb=(128, 106, 78), seed=40):
    noise = fbm_tile(seed, octaves=(8, 16, 32), weights=(0.4, 0.35, 0.25))
    arr = make_rgb(base_rgb, noise, contrast=0.18, seed=seed)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(img)
    # top & bottom carved molding fillets
    draw.rectangle([0, 0, S - 1, 10], fill=dark_rgb)
    draw.rectangle([0, 11, S - 1, 15], fill=tuple(min(255, int(v * 1.12)) for v in base_rgb))
    draw.rectangle([0, S - 11, S - 1, S - 1], fill=dark_rgb)
    draw.rectangle([0, S - 16, S - 1, S - 12], fill=tuple(min(255, int(v * 1.12)) for v in base_rgb))
    if kind == "lotus":
        for i in range(4):
            cx = i * 32 + 16
            draw.pieslice([cx - 13, 24, cx + 13, 104], 180, 360, fill=dark_rgb)
            draw.pieslice([cx - 9, 32, cx + 9, 98], 180, 360, fill=tuple(min(255, int(v * 1.08)) for v in base_rgb))
            draw.ellipse([cx - 5, 58, cx + 5, 78], fill=dark_rgb)
    elif kind == "kirtimukha":
        for i in range(4):
            cx = i * 32 + 16
            draw.polygon([(cx, 22), (cx + 12, 48), (cx + 9, 98), (cx - 9, 98), (cx - 12, 48)], fill=dark_rgb)
            draw.ellipse([cx - 7, 36, cx - 2, 44], fill=tuple(min(255, int(v * 1.15)) for v in base_rgb))
            draw.ellipse([cx + 2, 36, cx + 7, 44], fill=tuple(min(255, int(v * 1.15)) for v in base_rgb))
            draw.arc([cx - 8, 56, cx + 8, 86], 0, 180, fill=tuple(min(255, int(v * 1.15)) for v in base_rgb), width=3)
    elif kind == "wall_band":
        # Classic Jaipur white chuna geometric border on terracotta
        draw.rectangle([0, 0, S - 1, S - 1], fill=(176, 102, 84))
        draw.rectangle([0, 14, S - 1, 20], fill=(242, 236, 224))
        draw.rectangle([0, S - 21, S - 1, S - 15], fill=(242, 236, 224))
        for i in range(8):
            cx = i * 16 + 8
            draw.polygon([(cx, 28), (cx + 6, 64), (cx, 100), (cx - 6, 64)], outline=(242, 236, 224), width=2)
    return img


def generate_all_textures():
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Fort rubble (Aravalli buff/ochre quartzite)
    draw_rubble((194, 166, 126), (146, 130, 106), seed=101).save(TEX_DIR / "fort_rubble_a.png")
    # 2. Sandstones (ashlar)
    draw_ashlar((206, 178, 136), (154, 136, 108), rows=6, cols=3, seed=102).save(TEX_DIR / "sandstone_buff_a.png")
    draw_ashlar((184, 110, 92), (148, 92, 78), rows=6, cols=3, seed=103).save(TEX_DIR / "sandstone_pink_a.png")
    draw_ashlar((154, 78, 58), (118, 62, 48), rows=6, cols=3, seed=104).save(TEX_DIR / "sandstone_red_a.png")
    # 3. Aged lime plaster (chuna) with subtle hairline cracks & dampness
    n_lime = fbm_tile(105, octaves=(4, 8, 16, 32), weights=(0.45, 0.3, 0.15, 0.1))
    Image.fromarray(make_rgb((228, 218, 198), n_lime, contrast=0.16, streak=0.09, seed=105).astype(np.uint8)).save(TEX_DIR / "lime_plaster_aged_a.png")
    # 4. Fluted dome plaster
    arr_dome = make_rgb((232, 224, 208), fbm_tile(106), contrast=0.12, seed=106)
    xs = np.arange(S)
    flute = 0.90 + 0.10 * np.cos(xs * 2 * math.pi * 8 / S)
    arr_dome = np.clip(arr_dome * flute[None, :, None], 0, 255)
    Image.fromarray(arr_dome.astype(np.uint8)).save(TEX_DIR / "dome_plaster_fluted_a.png")
    # 5. Merlon slit (sandstone with crisp dark arrow-slit & stone framing)
    img_m = draw_ashlar((202, 174, 134), (150, 132, 104), rows=4, cols=2, seed=107)
    dm = ImageDraw.Draw(img_m)
    dm.rectangle([58, 22, 70, 104], fill=(24, 20, 18))
    dm.rectangle([52, 54, 76, 68], fill=(24, 20, 18))
    dm.rectangle([56, 20, 72, 106], outline=(112, 94, 70), width=2)
    img_m.save(TEX_DIR / "merlon_slit_a.png")
    # 6. Bronze patina & gilded brass (Jaivana cannon & temple kalash)
    n_br = fbm_tile(108, octaves=(4, 8, 16, 32), weights=(0.35, 0.3, 0.2, 0.15))
    arr_br = make_rgb((118, 96, 66), n_br, contrast=0.28, seed=108)
    # subtle verdigris oxidation in crevices
    mask = np.clip((n_br - 0.58) * 3.0, 0, 1)[:, :, None]
    arr_br = arr_br * (1 - mask * 0.45) + np.array([76, 114, 96]) * (mask * 0.45)
    Image.fromarray(np.clip(arr_br, 0, 255).astype(np.uint8)).save(TEX_DIR / "bronze_patina_a.png")
    Image.fromarray(make_rgb((218, 178, 72), fbm_tile(109), contrast=0.22, seed=109).astype(np.uint8)).save(TEX_DIR / "brass_gilded_a.png")
    # 7. Carved bands
    draw_carved_band("lotus", seed=110).save(TEX_DIR / "carved_lotus_band_a.png")
    draw_carved_band("kirtimukha", seed=111).save(TEX_DIR / "carved_kirtimukha_band_a.png")
    draw_carved_band("wall_band", seed=112).save(TEX_DIR / "wall_band_jaipur_a.png")
    # 8. Ornate brass-studded fort/haveli door
    arr_door = make_rgb((92, 56, 34), fbm_tile(113, octaves=(4, 16, 32), weights=(0.3, 0.4, 0.3)), contrast=0.22, seed=113)
    img_d = Image.fromarray(arr_door.astype(np.uint8))
    dd = ImageDraw.Draw(img_d)
    for x in range(0, S, 16):
        dd.line([x, 0, x, S], fill=(56, 34, 20), width=2)
    for y in (22, 64, 106):
        dd.rectangle([0, y - 4, S, y + 4], fill=(48, 38, 32))
        for x in range(10, S, 20):
            dd.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(208, 170, 74), outline=(72, 50, 22))
    img_d.save(TEX_DIR / "door_ornate_brass_a.png")
    # 9. Wood carved haveli
    arr_w = make_rgb((112, 70, 42), fbm_tile(114, octaves=(4, 16, 32), weights=(0.3, 0.4, 0.3)), contrast=0.24, seed=114)
    img_w = Image.fromarray(arr_w.astype(np.uint8))
    dw = ImageDraw.Draw(img_w)
    for i in range(4):
        dw.rectangle([i * 32 + 4, 8, (i + 1) * 32 - 4, S - 8], outline=(68, 40, 22), width=2)
    img_w.save(TEX_DIR / "wood_carved_haveli_a.png")
    # 10. Marble Makrana & Carved Marble
    n_m = fbm_tile(115, octaves=(4, 8, 16), weights=(0.5, 0.3, 0.2))
    vein = np.abs(np.sin((np.linspace(0, 6, S)[:, None] + np.linspace(0, 4, S)[None, :] + n_m * 4.5)))
    vein = np.power(vein, 0.25)
    arr_m = np.dstack([236 * vein, 232 * vein, 224 * vein])
    Image.fromarray(np.clip(arr_m, 0, 255).astype(np.uint8)).save(TEX_DIR / "marble_makrana_a.png")
    img_mc = Image.fromarray(np.clip(arr_m, 0, 255).astype(np.uint8))
    dmc = ImageDraw.Draw(img_mc)
    for gx in range(2):
        for gy in range(2):
            dmc.rectangle([gx * 64 + 6, gy * 64 + 6, gx * 64 + 58, gy * 64 + 58], outline=(182, 174, 162), width=2)
            dmc.ellipse([gx * 64 + 18, gy * 64 + 18, gx * 64 + 46, gy * 64 + 46], outline=(168, 160, 148), width=2)
    img_mc.save(TEX_DIR / "marble_carved_a.png")
    # 11. Jaalis (RGBA cutouts)
    draw_jaali("rajput", (212, 186, 146), seed=116).save(TEX_DIR / "jaali_rajput_cutout.png")
    draw_jaali("mughal", (226, 214, 194), seed=117).save(TEX_DIR / "jaali_mughal_cutout.png")
    draw_jaali("floral", (214, 178, 144), seed=118).save(TEX_DIR / "jaali_floral_cutout.png")
    draw_jaali("islamic_heavy", (206, 184, 152), seed=119).save(TEX_DIR / "jaali_islamic_heavy_cutout.png")
    # 12. Railing chain cutout (RGBA)
    img_ch = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dch = ImageDraw.Draw(img_ch)
    for x in range(8, S, 16):
        dch.ellipse([x - 7, 56, x + 7, 72], outline=(58, 52, 46, 255), width=3)
    img_ch.save(TEX_DIR / "railing_chain_cutout.png")
    # 13. Remaining heritage surfaces
    draw_ashlar((186, 166, 134), (132, 116, 92), rows=8, cols=4, seed=120).save(TEX_DIR / "shikhara_stone_a.png")
    draw_ashlar((168, 156, 136), (112, 102, 88), rows=6, cols=3, seed=121).save(TEX_DIR / "stepwell_stone_a.png")
    draw_ashlar((134, 128, 120), (88, 84, 78), rows=5, cols=3, seed=122).save(TEX_DIR / "temple_granite_a.png")
    draw_carved_band("lotus", base_rgb=(176, 98, 76), dark_rgb=(116, 62, 46), seed=123).save(TEX_DIR / "terracotta_relief_a.png")
    # Tile court (Kota stone & sandstone checkerboard)
    img_tc = Image.new("RGB", (S, S))
    dtc = ImageDraw.Draw(img_tc)
    n_tc = fbm_tile(124)
    for gy in range(4):
        for gx in range(4):
            col = (198, 182, 154) if (gx + gy) % 2 == 0 else (162, 168, 162)
            dtc.rectangle([gx * 32, gy * 32, gx * 32 + 31, gy * 32 + 31], fill=col, outline=(122, 114, 100))
    arr_tc = np.array(img_tc, dtype=np.float32) * (0.90 + 0.20 * n_tc[:, :, None])
    Image.fromarray(np.clip(arr_tc, 0, 255).astype(np.uint8)).save(TEX_DIR / "tile_court_a.png")
    # Fabric saffron, frescos, mosaic mirror
    Image.fromarray(make_rgb((218, 118, 36), fbm_tile(125), contrast=0.18, seed=125).astype(np.uint8)).save(TEX_DIR / "fabric_saffron_a.png")
    draw_carved_band("wall_band", seed=126).save(TEX_DIR / "fresco_border_a.png")
    img_fs = Image.fromarray(make_rgb((218, 204, 178), fbm_tile(127), contrast=0.18, seed=127).astype(np.uint8))
    dfs = ImageDraw.Draw(img_fs)
    dfs.rectangle([6, 6, S - 7, S - 7], outline=(168, 78, 62), width=3)
    dfs.ellipse([36, 36, 92, 92], outline=(58, 92, 128), width=3)
    img_fs.save(TEX_DIR / "fresco_shekhawati_a.png")
    img_mm = Image.fromarray(make_rgb((212, 206, 198), fbm_tile(128), contrast=0.25, seed=128).astype(np.uint8))
    dmm = ImageDraw.Draw(img_mm)
    for gy in range(8):
        for gx in range(8):
            c = (242, 246, 250) if (gx + gy) % 2 == 0 else (178, 164, 146)
            dmm.polygon([(gx * 16 + 8, gy * 16 + 2), (gx * 16 + 14, gy * 16 + 8), (gx * 16 + 8, gy * 16 + 14), (gx * 16 + 2, gy * 16 + 8)], fill=c)
    img_mm.save(TEX_DIR / "mosaic_mirror_a.png")
    print("Generated all 30 crisp 128x128 heritage textures.")


# Palette replacement map: kill bubblegum pink -> authentic Jaipur terracotta/geru & Aravalli sandstone
COLOR_REMAP = {
    "#d97b8f": "#b86b58",  # authentic Jaipur terracotta-geru
    "#e0909e": "#c27864",
    "#e89aa8": "#c6806b",
    "#d47488": "#b26452",
    "#cc6e82": "#aa5e4c",
    "#e48fa0": "#bf735f",
    "#f0a4b2": "#cc8672",
    "#d0745c": "#b8654e",
    "#e8c352": "#d4ad46",  # warmer antique brass
}


def upgrade_recipes():
    count = 0
    color_fixes = 0
    plinth_adds = 0
    for rp in sorted(CAT_DIR.glob("*.json")):
        r = json.loads(rp.read_text())
        changed = False

        # 1. Fix material colors & realistic PBR roughness
        for m in r.get("materials", []):
            c = (m.get("color") or "").lower()
            if c in COLOR_REMAP:
                m["color"] = COLOR_REMAP[c]
                color_fixes += 1
                changed = True
            tex = m.get("tex", "")
            if any(k in tex for k in ("rubble", "sandstone", "stone", "granite")):
                if m.get("roughness", 0.9) < 0.88:
                    m["roughness"] = 0.91
                    changed = True
            elif "plaster" in tex:
                if m.get("roughness", 0.9) < 0.86:
                    m["roughness"] = 0.89
                    changed = True

        # 2. Fix variant colors (NEVER rename variant["name"]!)
        for v in r.get("variants", []):
            pcs = v.get("partColors")
            if isinstance(pcs, list):
                for i, col in enumerate(pcs):
                    if isinstance(col, str) and col.lower() in COLOR_REMAP:
                        pcs[i] = COLOR_REMAP[col.lower()]
                        color_fixes += 1
                        changed = True

        # 3. Enrich fort wall & bastion recipes with grounded base plinth skirts (no bbox expansion!)
        rid = r["id"]
        parts = r.get("parts", [])
        bbox = r.get("bbox", [1, 1, 1])
        if rid.startswith(("heritage.fort.wall.section", "heritage.fort.gate.frame")) and len(parts) < 28:
            # Check if a grounded plinth skirt (y <= 0.18) already exists
            has_skirt = any(p.get("op") == "box" and p.get("pos", [0, 1, 0])[1] <= 0.2 and p.get("size", [0, 1, 0])[1] <= 0.4 for p in parts)
            if not has_skirt:
                bw, bh, bd = float(bbox[0]), float(bbox[1]), float(bbox[2])
                parts.append({
                    "op": "box",
                    "size": [round(bw * 0.99, 3), 0.32, round(bd * 0.99, 3)],
                    "pos": [0.0, 0.16, 0.0],
                    "mat": 0,
                    "uv": {"scale": [2, 1]},
                })
                # Add stone string-course band at 75% height for silhouette depth
                parts.append({
                    "op": "box",
                    "size": [round(bw * 0.995, 3), 0.18, round(bd * 0.92, 3)],
                    "pos": [0.0, round(bh * 0.72, 3), 0.0],
                    "mat": min(2, len(r["materials"]) - 1),
                    "uv": {"scale": [2, 1]},
                })
                plinth_adds += 1
                changed = True

        if changed:
            rp.write_text(json.dumps(r, indent=2) + "\n")
            count += 1
    print(f"Upgraded {count}/171 heritage recipes ({color_fixes} palette fixes, {plinth_adds} masonry plinth/cornice enrichments).")


if __name__ == "__main__":
    generate_all_textures()
    upgrade_recipes()
