#!/usr/bin/env python3
"""
Part 5 Work Order 1 (W1) — Bespoke GTA-6 Catalog & Procedural Texture Generator.
Generates 10 seamless 128x128 PNG textures in public/assets/objects/tex/handmade_p5w1/
and 22 rich multi-part 3D object recipes in public/assets/objects/catalog/handmade_p5w1/.
"""
import json
import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/tmp/jw-w1")
TEX_DIR = ROOT / "public/assets/objects/tex/handmade_p5w1"
CAT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w1"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def make_textures():
    W = H = 128

    def save_img(name, fn):
        img = Image.new("RGB", (W, H))
        px = img.load()
        rng = random.Random(hash(name) & 0xFFFFFFFF)
        fn(px, W, H, rng)
        img.save(TEX_DIR / f"{name}.png", "PNG", optimize=True)

    # 1. corrugated_gi_rust.png
    def t_corrugated(px, w, h, rng):
        rust_cols = [rng.random() for _ in range(w)]
        for y in range(h):
            for x in range(w):
                rib = math.sin(x * 2 * math.pi / 8.0)
                base = 148 + 26 * rib + rng.randint(-6, 6)
                # rust streaks near bottom/seams
                rust_mask = max(0.0, (math.sin(x * 0.19 + y * 0.05) * 0.5 + 0.5) * rust_cols[x] - 0.55) * 2.2
                r = base * (1 - rust_mask) + 138 * rust_mask
                g = (base + 4) * (1 - rust_mask) + 74 * rust_mask
                b = (base + 8) * (1 - rust_mask) + 48 * rust_mask
                if y % 64 < 2:
                    r *= 0.72; g *= 0.72; b *= 0.72
                px[x, y] = (clamp(r), clamp(g), clamp(b))

    # 2. brick_raw_jaipur.png
    def t_brick(px, w, h, rng):
        bh, bw = 12, 26
        brick_tints = {}
        for y in range(h):
            row = y // bh
            ry = y % bh
            off = (bw // 2) if (row % 2 == 1) else 0
            for x in range(w):
                col = ((x + off) % w) // bw
                rx = (x + off) % bw
                if ry < 2 or rx < 2:
                    n = rng.randint(-8, 8)
                    px[x, y] = (clamp(178 + n), clamp(166 + n), clamp(150 + n))
                else:
                    k = (row, col)
                    if k not in brick_tints:
                        brick_tints[k] = (rng.randint(-18, 18), rng.randint(-10, 10), rng.randint(-8, 8))
                    dr, dg, db = brick_tints[k]
                    n = rng.randint(-7, 7)
                    px[x, y] = (clamp(166 + dr + n), clamp(86 + dg + n), clamp(62 + db + n))

    # 3. rcc_plaster_worn.png — weathered Jaipur lime plaster with rain streaks & lower dust gradient
    def t_rcc(px, w, h, rng):
        streak = [rng.uniform(-14, 12) for _ in range(w)]
        broad = [rng.uniform(-8, 8) for _ in range(w // 4 + 1)]
        for y in range(h):
            t_bot = max(0.0, (y - h * 0.62) / (h * 0.38))
            t_top = max(0.0, (h * 0.14 - y) / (h * 0.14))
            dust = t_bot * 26 + t_top * 18
            for x in range(w):
                mottle = broad[x // 4] * 0.65 + streak[x] * 0.35
                fine = rng.randint(-8, 8) + 3 * math.sin(x * 0.17 + y * 0.11)
                v = 192 + mottle * 0.6 + fine - dust
                px[x, y] = (clamp(v + 4 - t_bot * 4), clamp(v - 2 - t_bot * 8), clamp(v - 14 - t_bot * 12))

    # 4. shutter_steel_ribs.png
    def t_shutter(px, w, h, rng):
        for y in range(h):
            rib = math.sin(y * 2 * math.pi / 6.0)
            grime = max(0.0, (y - h * 0.68) / (h * 0.32)) * 28
            for x in range(w):
                n = rng.randint(-5, 5)
                r = 92 + 18 * rib - grime + n
                g = 108 + 20 * rib - grime + n
                b = 122 + 22 * rib - grime * 0.8 + n
                if x < 3 or x >= w - 3:
                    r *= 0.7; g *= 0.7; b *= 0.7
                px[x, y] = (clamp(r), clamp(g), clamp(b))

    # 5. concrete_apron_slab.png
    def t_apron(px, w, h, rng):
        for y in range(h):
            for x in range(w):
                n = rng.randint(-9, 9)
                joint = (x % 64 < 2) or (y % 64 < 2)
                oil = math.exp(-((x - 42) ** 2 + (y - 76) ** 2) / 260.0) * 28
                v = (122 if joint else 164) - oil + n
                px[x, y] = (clamp(v + 3), clamp(v + 1), clamp(v - 4))

    # 6. aravalli_quartzite.png — natural mottled fractured Aravalli rock (no horizontal zebra stripes)
    def t_quartzite(px, w, h, rng):
        grid = [[rng.uniform(-1.0, 1.0) for _ in range(17)] for _ in range(17)]
        def vnoise(x, y, scale):
            fx = (x / scale) % 16.0
            fy = (y / scale) % 16.0
            ix, iy = int(fx), int(fy)
            tx, ty = fx - ix, fy - iy
            sx, sy = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            a = grid[iy][ix] * (1 - sx) + grid[iy][(ix + 1) % 16] * sx
            b = grid[(iy + 1) % 16][ix] * (1 - sx) + grid[(iy + 1) % 16][(ix + 1) % 16] * sx
            return a * (1 - sy) + b * sy
        for y in range(h):
            for x in range(w):
                fbm = vnoise(x, y, 22.0) * 0.55 + vnoise(x, y, 9.0) * 0.30 + vnoise(x, y, 4.0) * 0.15
                fissure = -32 if abs(vnoise(x + 17, y + 31, 14.0)) < 0.055 else 0
                speck = rng.randint(-11, 11)
                lichen = 1 if (fbm > 0.36 and rng.random() < 0.22) else 0
                base_r = 164 + fbm * 28 + fissure + speck - lichen * 16
                base_g = 152 + fbm * 24 + fissure + speck - lichen * 4
                base_b = 136 + fbm * 20 + fissure + speck - lichen * 18
                px[x, y] = (clamp(base_r), clamp(base_g), clamp(base_b))

    # 7. sandstone_courtyard.png
    def t_sandstone(px, w, h, rng):
        sw, sh = 32, 32
        tints = {}
        for y in range(h):
            r_i, ry = y // sh, y % sh
            off = 16 if r_i % 2 else 0
            for x in range(w):
                c_i = ((x + off) % w) // sw
                rx = (x + off) % sw
                if rx < 2 or ry < 2:
                    n = rng.randint(-6, 6)
                    px[x, y] = (clamp(145 + n), clamp(128 + n), clamp(108 + n))
                else:
                    k = (r_i, c_i)
                    if k not in tints:
                        tints[k] = rng.randint(-14, 14)
                    dt = tints[k]
                    n = rng.randint(-6, 6)
                    px[x, y] = (clamp(206 + dt + n), clamp(168 + dt + n), clamp(134 + dt + n))

    # 8. colony_stucco_ochre.png — muted aged Jaipur sandstone stucco with vertical rainwater weathering
    def t_colony(px, w, h, rng):
        drip_col = [rng.uniform(0.0, 1.0) for _ in range(w)]
        for y in range(h):
            top_stain = max(0.0, (22 - y) / 22.0) * 22
            bot_dust = max(0.0, (y - (h - 24)) / 24.0) * 28
            for x in range(w):
                d = top_stain * (0.4 + 0.8 * drip_col[x])
                n = rng.randint(-8, 8) + 5 * math.sin(x * 0.09 + y * 0.06)
                px[x, y] = (clamp(198 + n - d - bot_dust * 0.7), clamp(174 + n - d - bot_dust * 0.85), clamp(146 + n - d - bot_dust))

    # 9. asphalt_worn_jaipur.png
    def t_asphalt(px, w, h, rng):
        for y in range(h):
            for x in range(w):
                # subtle wheel track lightening
                track = 10 * (math.exp(-((x - 36) / 14.0) ** 2) + math.exp(-((x - 92) / 14.0) ** 2))
                speck = rng.randint(-14, 16)
                v = 74 + track + speck
                px[x, y] = (clamp(v + 2), clamp(v + 2), clamp(v + 5))

    # 10. signboard_industrial.png
    def t_signboard(px, w, h, rng):
        for y in range(h):
            for x in range(w):
                n = rng.randint(-5, 5)
                if y < 14 or y >= h - 14:
                    px[x, y] = (clamp(216 + n), clamp(168 + n), clamp(42 + n))
                elif 44 <= y <= 84 and (x % 16) < 10:
                    # stylized Devanagari/Latin lettering blocks
                    px[x, y] = (clamp(236 + n), clamp(234 + n), clamp(226 + n))
                else:
                    px[x, y] = (clamp(38 + n), clamp(76 + n), clamp(128 + n))

    save_img("corrugated_gi_rust", t_corrugated)
    save_img("brick_raw_jaipur", t_brick)
    save_img("rcc_plaster_worn", t_rcc)
    save_img("shutter_steel_ribs", t_shutter)
    save_img("concrete_apron_slab", t_apron)
    save_img("aravalli_quartzite", t_quartzite)
    save_img("sandstone_courtyard", t_sandstone)
    save_img("colony_stucco_ochre", t_colony)
    save_img("asphalt_worn_jaipur", t_asphalt)
    save_img("signboard_industrial", t_signboard)
    print("Generated 10 procedural textures in", TEX_DIR)


def box(size, pos, mat, rot=None):
    p = {"op": "box", "size": [round(v, 3) for v in size], "pos": [round(v, 3) for v in pos], "mat": mat}
    if rot:
        p["rot"] = [round(v, 4) for v in rot]
    return p


def cyl(rTop, rBot, h, pos, mat, seg=10, rot=None):
    p = {
        "op": "cyl",
        "size": [round(rTop, 3), round(rBot, 3), round(h, 3)],
        "seg": seg,
        "pos": [round(v, 3) for v in pos],
        "mat": mat,
    }
    if rot:
        p["rot"] = [round(v, 4) for v in rot]
    return p


def _part_aabb(p):
    px, py, pz = p["pos"]
    if p["op"] == "box":
        hx, hy, hz = p["size"][0] / 2.0, p["size"][1] / 2.0, p["size"][2] / 2.0
    elif p["op"] == "cyl":
        r = max(p["size"][0], p["size"][1])
        hx, hy, hz = r, p["size"][2] / 2.0, r
    else:
        return px, px, py, py, pz, pz
    rot = p.get("rot")
    if rot:
        rx, ry, rz = rot
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)
        # XYZ Euler rotation matrix (matches Three.js default)
        m00 = cy * cz
        m01 = -cy * sz
        m02 = sy
        m10 = cx * sz + sx * sy * cz
        m11 = cx * cz - sx * sy * sz
        m12 = -sx * cy
        m20 = sx * sz - cx * sy * cz
        m21 = sx * cz + cx * sy * sz
        m22 = cx * cy
        ehx = abs(m00) * hx + abs(m01) * hy + abs(m02) * hz
        ehy = abs(m10) * hx + abs(m11) * hy + abs(m12) * hz
        ehz = abs(m20) * hx + abs(m21) * hy + abs(m22) * hz
        hx, hy, hz = ehx, ehy, ehz
    return px - hx, px + hx, py - hy, py + hy, pz - hz, pz + hz


def write_recipe(rec):
    # Lift any rotated part whose bottom dips below y=0
    for part in rec["parts"]:
        _, _, y0, _, _, _ = _part_aabb(part)
        if y0 < 0.0:
            part["pos"][1] = round(part["pos"][1] - y0 + 0.002, 3)

    # Compute tight symmetric bbox enclosing all parts
    max_ax = 0.2
    max_ay = 0.2
    max_az = 0.2
    for part in rec["parts"]:
        x0, x1, y0, y1, z0, z1 = _part_aabb(part)
        max_ax = max(max_ax, abs(x0), abs(x1))
        max_ay = max(max_ay, y1)
        max_az = max(max_az, abs(z0), abs(z1))
    bx = round(max(rec["bbox"][0], max_ax * 2.0 + 0.02), 2)
    by = round(max(rec["bbox"][1], max_ay + 0.02), 2)
    bz = round(max(rec["bbox"][2], max_az * 2.0 + 0.02), 2)
    rec["bbox"] = [bx, by, bz]

    # Clamp anchors cleanly inside bbox
    if "anchors" in rec:
        for k, v in rec["anchors"].items():
            v[0] = round(max(-bx / 2.0 + 0.01, min(bx / 2.0 - 0.01, v[0])), 3)
            v[1] = round(max(0.0, min(by - 0.01, v[1])), 3)
            v[2] = round(max(-bz / 2.0 + 0.01, min(bz / 2.0 - 0.01, v[2])), 3)

    # Auto-generate compact lod1 and lod2 for 0 warnings
    parts = rec["parts"]
    # lod1: keep up to 6 largest/most visually defining parts
    def part_vol(pt):
        if pt["op"] == "box":
            return pt["size"][0] * pt["size"][1] * pt["size"][2]
        return 3.14 * max(pt["size"][0], pt["size"][1]) ** 2 * pt["size"][2]
    import copy
    def _simplify(pt, seg_cap):
        q = copy.deepcopy(pt)
        if q["op"] == "cyl":
            q["seg"] = min(q.get("seg", 8), seg_cap)
        return q
    def _tris(pt):
        if pt["op"] == "box":
            return 12
        if pt["op"] == "cyl":
            return pt.get("seg", 8) * 4
        return 12
    ranked = sorted(parts, key=part_vol, reverse=True)
    lod1, t1 = [], 0
    for pt in ranked:
        q = _simplify(pt, 6)
        dt = _tris(q)
        if t1 + dt <= 120 and len(lod1) < 6:
            lod1.append(q); t1 += dt
    lod2, t2 = [], 0
    for pt in ranked:
        q = _simplify(pt, 6)
        dt = _tris(q)
        if t2 + dt <= 48 and len(lod2) < 2:
            lod2.append(q); t2 += dt
    if not lod1:
        lod1 = [_simplify(ranked[0], 6)]
    if not lod2:
        lod2 = [_simplify(ranked[0], 6)]
    rec["lod1"] = lod1
    rec["lod2"] = lod2

    path = CAT_DIR / f"{rec['id']}.json"
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)


def make_recipes():
    T = "handmade_p5w1/"

    # 1. Industrial Godown Shed (16 x 7.6 x 12)
    write_recipe({
        "id": "handmade_p5w1.industrial.godown_shed.a",
        "label": "Sikar Road Industrial Godown Shed with Twin Rolling Shutters",
        "category": "handmade_p5w1",
        "tags": ["industrial", "godown", "warehouse", "sikar_road", "exterior", "class:hero"],
        "bbox": [16.0, 7.6, 12.0],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#c8bfb2", "roughness": 0.88, "metalness": 0.0},
            {"tex": T + "brick_raw_jaipur", "color": "#a95c46", "roughness": 0.9, "metalness": 0.0},
            {"tex": T + "corrugated_gi_rust", "color": "#8e969c", "roughness": 0.62, "metalness": 0.55},
            {"tex": T + "shutter_steel_ribs", "color": "#4f687c", "roughness": 0.52, "metalness": 0.65},
            {"tex": T + "signboard_industrial", "color": "#2d588a", "roughness": 0.48, "metalness": 0.15},
            {"color": "#ffcf7c", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "sikar_blue_shutter", "partColors": ["#c8bfb2", "#a95c46", "#8e969c", "#4f687c", "#2d588a", None]},
            {"name": "vki_ochre_plaster", "partColors": ["#d6c3a5", "#9d5642", "#9a8a7c", "#3e5f58", "#8f392c", None]},
            {"name": "transport_grey_gi", "partColors": ["#bab4aa", "#8d5240", "#7f8991", "#5a646e", "#b57a28", None]},
        ],
        "parts": [
            # Concrete loading plinth
            box([15.8, 0.72, 11.8], [0, 0.36, 0], 0),
            # Front loading ramp apron
            box([10.4, 0.36, 1.4], [0, 0.18, 5.6], 0),
            # Main full-walled masonry body (all 4 walls solid!)
            box([15.2, 4.9, 10.6], [0, 3.17, -0.3], 1),
            # Upper stucco band
            box([15.35, 1.2, 10.75], [0, 5.2, -0.3], 0),
            # Structural RCC corner & mid pilasters
            box([0.55, 5.3, 0.55], [-7.55, 3.35, 4.95], 0),
            box([0.55, 5.3, 0.55], [7.55, 3.35, 4.95], 0),
            box([0.55, 5.3, 0.55], [0.0, 3.35, 4.95], 0),
            box([0.55, 5.3, 0.55], [-7.55, 3.35, -5.55], 0),
            box([0.55, 5.3, 0.55], [7.55, 3.35, -5.55], 0),
            # Twin recessed rolling steel shutters + lintel boxes
            box([4.4, 3.6, 0.25], [-3.6, 2.52, 5.02], 3),
            box([4.4, 3.6, 0.25], [3.6, 2.52, 5.02], 3),
            box([4.8, 0.45, 0.45], [-3.6, 4.5, 5.08], 0),
            box([4.8, 0.45, 0.45], [3.6, 4.5, 5.08], 0),
            # Pitched corrugated GI roof (two sloped planes + ridge cap + front awning)
            box([16.0, 0.24, 6.2], [0, 6.45, 2.4], 2, [0.22, 0, 0]),
            box([16.0, 0.24, 6.2], [0, 6.45, -3.0], 2, [-0.22, 0, 0]),
            box([16.0, 0.42, 0.7], [0, 7.22, -0.3], 2),
            # Industrial signboard fascia above front bays
            box([9.2, 1.05, 0.22], [0, 5.65, 5.22], 4),
            # Warm security bulkhead lamps over both shutters
            box([0.65, 0.22, 0.28], [-3.6, 4.88, 5.26], 5),
            box([0.65, 0.22, 0.28], [3.6, 4.88, 5.26], 5),
        ],
        "anchors": {"frontEntry": [0, 0, 6.0], "lightEmit": [0, 4.9, 5.3]},
        "notes": "Full-walled Sikar Road industrial godown with masonry plinth, twin steel rolling shutters, pitched corrugated GI roof, and warm night bulkhead lamps.",
    })

    # 2. Two-Bay Factory Hall (20 x 9.2 x 14)
    write_recipe({
        "id": "handmade_p5w1.industrial.factory_bay.a",
        "label": "VKI Two-Bay Sawtooth Factory Hall with Clerestory Glow",
        "category": "handmade_p5w1",
        "tags": ["industrial", "factory", "vki", "sikar_road", "exterior", "class:hero"],
        "bbox": [20.0, 9.2, 14.0],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#beb8ae", "roughness": 0.88, "metalness": 0.0},
            {"tex": T + "brick_raw_jaipur", "color": "#9f5844", "roughness": 0.9, "metalness": 0.0},
            {"tex": T + "corrugated_gi_rust", "color": "#828c94", "roughness": 0.58, "metalness": 0.6},
            {"tex": T + "shutter_steel_ribs", "color": "#455a6e", "roughness": 0.5, "metalness": 0.68},
            {"tex": T + "signboard_industrial", "color": "#8c3b2e", "roughness": 0.48, "metalness": 0.15},
            {"color": "#ffd68a", "roughness": 0.22, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "vki_brick_gi", "partColors": ["#beb8ae", "#9f5844", "#828c94", "#455a6e", "#8c3b2e", None]},
            {"name": "steelworks_slate", "partColors": ["#b4b2ac", "#8a5c4e", "#6c7882", "#3a4b5c", "#2d588a", None]},
        ],
        "parts": [
            box([19.8, 0.85, 13.8], [0, 0.425, 0], 0),
            # Lower brick walls + upper RCC plaster walls
            box([19.2, 3.6, 13.0], [0, 2.65, 0], 1),
            box([19.0, 2.8, 12.8], [0, 5.85, 0], 0),
            # Exterior structural pilasters
            box([0.65, 6.6, 0.65], [-9.5, 4.15, 6.45], 0),
            box([0.65, 6.6, 0.65], [0.0, 4.15, 6.45], 0),
            box([0.65, 6.6, 0.65], [9.5, 4.15, 6.45], 0),
            box([0.65, 6.6, 0.65], [-9.5, 4.15, -6.45], 0),
            box([0.65, 6.6, 0.65], [9.5, 4.15, -6.45], 0),
            # Twin wide truck shutters
            box([5.4, 4.2, 0.26], [-4.8, 2.95, 6.55], 3),
            box([5.4, 4.2, 0.26], [4.8, 2.95, 6.55], 3),
            # Clerestory glowing factory windows along front & sides
            box([6.8, 0.9, 0.18], [-4.8, 6.1, 6.48], 5),
            box([6.8, 0.9, 0.18], [4.8, 6.1, 6.48], 5),
            box([0.18, 0.9, 9.4], [9.58, 6.1, 0], 5),
            box([0.18, 0.9, 9.4], [-9.58, 6.1, 0], 5),
            # Two-bay pitched roofs
            box([10.0, 0.28, 13.8], [-4.9, 7.9, 0], 2, [0, 0, 0.18]),
            box([10.0, 0.28, 13.8], [4.9, 7.9, 0], 2, [0, 0, -0.18]),
            # Roof ridge turbine vents
            cyl(0.55, 0.62, 0.9, [-4.8, 8.7, -2.5], 2, 10),
            cyl(0.55, 0.62, 0.9, [4.8, 8.7, 2.5], 2, 10),
            # Overhead factory fascia signboard
            box([11.4, 1.1, 0.24], [0, 7.05, 6.65], 4),
        ],
        "anchors": {"frontEntry": [0, 0, 7.0], "lightEmit": [0, 6.1, 6.6]},
        "notes": "Two-bay VKI industrial factory hall with brick lower walls, clerestory emissive factory windows, roof turbine vents, and twin truck shutters.",
    })

    # 3. Two-Story Transport Nagar Office Block (10 x 7.2 x 8)
    write_recipe({
        "id": "handmade_p5w1.industrial.transport_office.a",
        "label": "Sikar Road Two-Story Transport Nagar Office & Dispatch Block",
        "category": "handmade_p5w1",
        "tags": ["industrial", "transport", "office", "building", "exterior", "class:hero"],
        "bbox": [10.0, 7.2, 8.0],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#d6cab8", "roughness": 0.86, "metalness": 0.0},
            {"tex": T + "colony_stucco_ochre", "color": "#c9966e", "roughness": 0.84, "metalness": 0.0},
            {"tex": T + "shutter_steel_ribs", "color": "#3d5870", "roughness": 0.52, "metalness": 0.62},
            {"tex": T + "signboard_industrial", "color": "#265382", "roughness": 0.45, "metalness": 0.12},
            {"color": "#2c343c", "roughness": 0.35, "metalness": 0.5},
            {"color": "#ffdf99", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbb55", "emissiveIntensity": 2.6},
        ],
        "variants": [
            {"name": "transport_ochre_blue", "partColors": ["#cfc6b8", "#c2aa8e", "#3a4d5c", "#24476b", "#2c333a", None]},
            {"name": "logistics_cream_red", "partColors": ["#d5cdc0", "#b88d76", "#455058", "#7d382f", "#2c333a", None]},
        ],
        "parts": [
            box([9.8, 0.52, 7.8], [0, 0.26, 0], 0),
            # Ground floor dispatch hall
            box([9.4, 3.1, 7.2], [0, 2.07, -0.15], 0),
            # Upper floor office block
            box([9.4, 2.8, 7.2], [0, 5.02, -0.15], 1),
            # Roof parapet wall
            box([9.6, 0.65, 7.4], [0, 6.72, -0.15], 0),
            # Twin ground-floor dispatch shutters
            box([3.2, 2.5, 0.2], [-2.2, 1.77, 3.5], 2),
            box([3.2, 2.5, 0.2], [2.2, 1.77, 3.5], 2),
            # Ground floor fascia signboard
            box([8.8, 0.92, 0.22], [0, 3.45, 3.62], 3),
            # Upper floor glowing office windows + concrete chajja sunshade
            box([2.2, 1.25, 0.18], [-2.5, 5.0, 3.5], 5),
            box([2.2, 1.25, 0.18], [0.0, 5.0, 3.5], 5),
            box([2.2, 1.25, 0.18], [2.5, 5.0, 3.5], 5),
            box([9.6, 0.22, 0.72], [0, 5.82, 3.72], 0),
            # Side & rear windows + chajjas + pilasters so ALL 4 facades look richly detailed
            box([2.2, 1.25, 0.18], [-2.5, 5.0, -3.82], 5),
            box([2.2, 1.25, 0.18], [2.5, 5.0, -3.82], 5),
            box([3.2, 2.4, 0.2], [0.0, 1.72, -3.82], 2),
            box([9.6, 0.22, 0.55], [0, 5.82, -4.0], 0),
            box([0.18, 1.25, 2.2], [4.76, 5.0, -1.5], 5),
            box([0.18, 1.25, 2.2], [4.76, 5.0, 1.5], 5),
            box([0.18, 1.25, 2.2], [-4.76, 5.0, -1.5], 5),
            box([0.18, 1.25, 2.2], [-4.76, 5.0, 1.5], 5),
            box([0.18, 1.25, 2.2], [4.76, 2.15, 0.0], 2),
            box([0.18, 1.25, 2.2], [-4.76, 2.15, 0.0], 2),
            box([0.45, 6.2, 0.45], [-4.65, 3.6, 3.4], 0),
            box([0.45, 6.2, 0.45], [4.65, 3.6, 3.4], 0),
            box([0.45, 6.2, 0.45], [-4.65, 3.6, -3.7], 0),
            box([0.45, 6.2, 0.45], [4.65, 3.6, -3.7], 0),
            # Dark window frames, sills, mullions, shutter hoods, AC unit & downpipe
            box([2.38, 1.42, 0.14], [-2.5, 5.0, 3.46], 4),
            box([2.38, 1.42, 0.14], [0.0, 5.0, 3.46], 4),
            box([2.38, 1.42, 0.14], [2.5, 5.0, 3.46], 4),
            box([0.1, 1.32, 0.24], [-2.5, 5.0, 3.54], 4),
            box([0.1, 1.32, 0.24], [0.0, 5.0, 3.54], 4),
            box([0.1, 1.32, 0.24], [2.5, 5.0, 3.54], 4),
            box([2.5, 0.14, 0.36], [-2.5, 4.26, 3.56], 0),
            box([2.5, 0.14, 0.36], [0.0, 4.26, 3.56], 0),
            box([2.5, 0.14, 0.36], [2.5, 4.26, 3.56], 0),
            box([3.45, 0.36, 0.38], [-2.2, 3.04, 3.54], 4),
            box([3.45, 0.36, 0.38], [2.2, 3.04, 3.54], 4),
            # Exterior AC condenser unit & rainwater downpipe
            box([0.85, 0.56, 0.36], [3.95, 4.2, 3.62], 0),
            box([0.62, 0.42, 0.38], [3.95, 4.2, 3.64], 4),
            cyl(0.06, 0.06, 6.2, [-4.45, 3.3, 3.58], 4, 8),
            # Rooftop parapet coping trim & water tank
            box([9.78, 0.16, 7.58], [0, 7.06, -0.15], 0),
            cyl(0.62, 0.65, 1.15, [2.8, 6.62, -1.6], 4, 12),
        ],
        "anchors": {"frontEntry": [0, 0, 4.0], "lightEmit": [0, 5.0, 3.6]},
        "notes": "Two-story Sikar Road Transport Nagar office block with twin dispatch shutters, signboard fascia, chajja sunshade, glowing upper office windows, and roof water tank.",
    })

    # 4. Industrial Workshop Bay (11 x 5.4 x 8.5)
    write_recipe({
        "id": "handmade_p5w1.industrial.workshop_bay.a",
        "label": "Sikar Road Auto & Fabrication Workshop Bay with Tin Awning",
        "category": "handmade_p5w1",
        "tags": ["industrial", "workshop", "repair", "sikar_road", "exterior"],
        "bbox": [11.0, 5.4, 8.5],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#c8bfb0", "roughness": 0.88, "metalness": 0.0},
            {"tex": T + "brick_raw_jaipur", "color": "#a85c48", "roughness": 0.9, "metalness": 0.0},
            {"tex": T + "corrugated_gi_rust", "color": "#7f8c94", "roughness": 0.6, "metalness": 0.58},
            {"tex": T + "shutter_steel_ribs", "color": "#446074", "roughness": 0.52, "metalness": 0.64},
            {"tex": T + "signboard_industrial", "color": "#b07426", "roughness": 0.48, "metalness": 0.12},
            {"color": "#ffe2a4", "roughness": 0.22, "metalness": 0.0, "emissive": "#ffbb55", "emissiveIntensity": 2.9},
        ],
        "variants": [
            {"name": "fabricator_amber", "partColors": ["#c8bfb0", "#a85c48", "#7f8c94", "#446074", "#b07426", None]},
            {"name": "marble_cutting_blue", "partColors": ["#d2cbc0", "#9c5944", "#8a9298", "#3b566c", "#2d588a", None]},
        ],
        "parts": [
            box([10.8, 0.45, 8.3], [0, 0.225, 0], 0),
            # Solid rear workshop room
            box([10.4, 4.2, 5.4], [0, 2.55, -1.2], 1),
            box([10.6, 0.48, 5.6], [0, 4.85, -1.2], 0),
            # Rolling shutter
            box([4.2, 3.1, 0.22], [-2.2, 2.0, 1.54], 3),
            box([3.2, 3.1, 0.22], [2.6, 2.0, 1.54], 3),
            # Sloped front tin awning + steel support posts
            box([10.8, 0.16, 3.2], [0, 3.95, 2.65], 2, [0.16, 0, 0]),
            cyl(0.09, 0.09, 3.6, [-4.8, 2.0, 3.8], 3, 8),
            cyl(0.09, 0.09, 3.6, [0.0, 2.0, 3.8], 3, 8),
            cyl(0.09, 0.09, 3.6, [4.8, 2.0, 3.8], 3, 8),
            # Fascia sign & warm tube light under awning
            box([8.4, 0.78, 0.18], [0, 4.45, 1.62], 4),
            box([2.2, 0.14, 0.16], [0, 3.62, 2.4], 5),
        ],
        "anchors": {"frontEntry": [0, 0, 4.2], "lightEmit": [0, 3.6, 2.4]},
        "notes": "Sikar Road workshop bay with solid brick enclosure, twin shutters, cantilevered corrugated tin work-canopy on steel posts, and glowing tubelight.",
    })

    # 5. Worker Colony G+1 Townhouse (8.5 x 7.8 x 9.0) — for c4_7!
    write_recipe({
        "id": "handmade_p5w1.industrial.worker_house_g2.a",
        "label": "Jaipur Worker Colony G+1 Stucco House with Chajja & Roof Tank",
        "category": "handmade_p5w1",
        "tags": ["residential", "colony", "jaipur", "building", "exterior", "class:hero"],
        "bbox": [8.5, 7.8, 9.0],
        "materials": [
            {"tex": T + "colony_stucco_ochre", "color": "#d9a278", "roughness": 0.86, "metalness": 0.0},
            {"tex": T + "rcc_plaster_worn", "color": "#dfd4c4", "roughness": 0.88, "metalness": 0.0},
            {"color": "#5d4332", "roughness": 0.72, "metalness": 0.08},
            {"color": "#3d5260", "roughness": 0.55, "metalness": 0.45},
            {"color": "#262c32", "roughness": 0.42, "metalness": 0.2},
            {"color": "#ffe09e", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffba58", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "jaipur_terracotta", "partColors": ["#ba8870", "#d8cfc0", "#523d2e", "#364550", "#262c32", None]},
            {"name": "colony_ochre_lime", "partColors": ["#c6af8b", "#ddd5c7", "#523d2e", "#3b4f48", "#262c32", None]},
            {"name": "pale_mint_plaster", "partColors": ["#9cb0a3", "#d8d2c6", "#4d3a2c", "#344450", "#262c32", None]},
            {"name": "dusty_cream_sand", "partColors": ["#cfc4b2", "#b59b82", "#523d2e", "#3e4b56", "#262c32", None]},
        ],
        "parts": [
            # Stepped stone plinth & front steps
            box([8.4, 0.58, 8.8], [0, 0.29, 0], 1),
            box([2.4, 0.34, 0.85], [-1.6, 0.17, 4.4], 1),
            # Ground floor + first floor full walled volumes
            box([8.0, 3.1, 8.0], [0, 2.13, -0.15], 0),
            box([8.0, 2.9, 7.8], [0, 5.13, -0.25], 0),
            # White/cream cornice trim bands & roof parapet
            box([8.35, 0.26, 8.35], [0, 3.68, -0.15], 1),
            box([8.35, 0.78, 8.2], [0, 6.95, -0.25], 1),
            # Ground floor front door & grilled window
            box([1.35, 2.3, 0.18], [-1.6, 1.73, 3.88], 2),
            box([1.75, 1.25, 0.18], [1.7, 2.15, 3.88], 5),
            box([2.1, 0.16, 0.55], [1.7, 2.9, 4.05], 1),
            # First floor cantilevered balcony slab + iron railing + glowing windows
            box([7.8, 0.22, 1.15], [0, 3.74, 4.15], 1),
            box([7.6, 0.92, 0.12], [0, 4.3, 4.65], 3),
            box([1.7, 1.35, 0.18], [-1.9, 5.1, 3.68], 5),
            box([1.7, 1.35, 0.18], [1.9, 5.1, 3.68], 5),
            box([7.9, 0.18, 0.62], [0, 5.95, 3.92], 1),
            # Window frames, mullions, side windows & downpipe
            box([1.92, 1.42, 0.14], [1.7, 2.15, 3.84], 3),
            box([1.88, 1.5, 0.14], [-1.9, 5.1, 3.64], 3),
            box([1.88, 1.5, 0.14], [1.9, 5.1, 3.64], 3),
            box([0.08, 1.38, 0.24], [-1.9, 5.1, 3.72], 3),
            box([0.08, 1.38, 0.24], [1.9, 5.1, 3.72], 3),
            box([0.16, 1.2, 1.6], [4.04, 5.1, -0.25], 3),
            box([0.16, 1.2, 1.6], [-4.04, 5.1, -0.25], 3),
            cyl(0.055, 0.055, 6.6, [3.86, 3.4, 3.68], 3, 8),
            # Rooftop black Sintex-style water tank
            cyl(0.55, 0.58, 1.05, [-2.2, 7.12, -1.8], 4, 12),
        ],
        "anchors": {"frontEntry": [-1.6, 0, 4.5], "lightEmit": [0, 5.1, 3.8]},
        "notes": "Authentic Jaipur c4_7 worker colony G+1 stucco townhouse with stepped plinth, cantilevered balcony with railing, chajja sunshades, glowing windows, and roof water tank.",
    })

    # 6. Worker Colony Rowshop (9.0 x 5.2 x 7.0)
    write_recipe({
        "id": "handmade_p5w1.industrial.worker_rowshop.a",
        "label": "Jaipur Colony Kirana & Chai Rowshop with Striped Tin Chajja",
        "category": "handmade_p5w1",
        "tags": ["commercial", "shop", "colony", "jaipur", "exterior"],
        "bbox": [9.0, 5.2, 7.0],
        "materials": [
            {"tex": T + "colony_stucco_ochre", "color": "#d8aa80", "roughness": 0.85, "metalness": 0.0},
            {"tex": T + "rcc_plaster_worn", "color": "#dfd6c7", "roughness": 0.88, "metalness": 0.0},
            {"tex": T + "shutter_steel_ribs", "color": "#3d6278", "roughness": 0.5, "metalness": 0.6},
            {"tex": T + "corrugated_gi_rust", "color": "#8c969c", "roughness": 0.6, "metalness": 0.52},
            {"tex": T + "signboard_industrial", "color": "#9e382c", "roughness": 0.46, "metalness": 0.12},
            {"color": "#ffe6aa", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffc266", "emissiveIntensity": 3.0},
        ],
        "variants": [
            {"name": "kirana_red_board", "partColors": ["#c6ae92", "#d6cfc2", "#3a5060", "#7d858a", "#823830", None]},
            {"name": "hardware_blue_board", "partColors": ["#c8baa4", "#dbd4c8", "#3e524a", "#788086", "#274c72", None]},
        ],
        "parts": [
            box([8.8, 0.45, 6.8], [0, 0.225, 0], 1),
            box([8.5, 3.6, 5.8], [0, 2.25, -0.35], 0),
            box([8.8, 0.72, 6.1], [0, 4.4, -0.35], 1),
            # Twin shop shutters
            box([3.1, 2.6, 0.2], [-2.1, 1.75, 2.58], 2),
            box([3.1, 2.6, 0.2], [2.1, 1.75, 2.58], 2),
            # Cantilevered tin chajja + signboard + warm tube light
            box([8.8, 0.14, 1.5], [0, 3.35, 3.1], 3, [0.18, 0, 0]),
            box([8.2, 0.86, 0.2], [0, 3.92, 2.7], 4),
            box([3.6, 0.14, 0.14], [0, 3.12, 2.95], 5),
        ],
        "anchors": {"frontEntry": [0, 0, 3.5], "lightEmit": [0, 3.12, 3.0]},
        "notes": "Worker colony ground-floor rowshop with twin rolling shutters, painted signboard, sloped tin chajja, and glowing storefront tubelight.",
    })

    # 7. Poured Concrete Yard Apron (18 x 0.36 x 14)
    write_recipe({
        "id": "handmade_p5w1.ground.concrete_apron.a",
        "label": "Poured Industrial Concrete Yard Apron with Raised Kerb Lip",
        "category": "handmade_p5w1",
        "tags": ["ground", "apron", "concrete", "industrial", "exterior"],
        "bbox": [18.0, 0.36, 14.0],
        "materials": [
            {"tex": T + "concrete_apron_slab", "color": "#b4afa6", "roughness": 0.9, "metalness": 0.0},
            {"tex": T + "rcc_plaster_worn", "color": "#9a958d", "roughness": 0.92, "metalness": 0.0},
        ],
        "variants": [
            {"name": "concrete_yard_grey", "partColors": ["#b4afa6", "#9a958d"]},
            {"name": "paver_warm_grey", "partColors": ["#beb6a8", "#9e968a"]},
        ],
        "parts": [
            box([17.8, 0.26, 13.8], [0, 0.13, 0], 0),
            box([18.0, 0.36, 0.35], [0, 0.18, -6.82], 1),
            box([0.35, 0.36, 14.0], [-8.82, 0.18, 0], 1),
            box([0.35, 0.36, 14.0], [8.82, 0.18, 0], 1),
        ],
        "anchors": {"center": [0, 0.26, 0]},
        "notes": "Heavy poured concrete yard slab with 3-sided perimeter kerb lip to eliminate bare dirt under industrial depots and workshops.",
    })

    # 8. Masonry Compound Wall (12 x 2.8 x 0.55)
    write_recipe({
        "id": "handmade_p5w1.ground.compound_wall.a",
        "label": "Industrial Masonry Compound Boundary Wall with RCC Piers",
        "category": "handmade_p5w1",
        "tags": ["wall", "compound", "boundary", "industrial", "exterior"],
        "bbox": [12.0, 2.8, 0.55],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#c9c0b2", "roughness": 0.89, "metalness": 0.0},
            {"tex": T + "brick_raw_jaipur", "color": "#a45c47", "roughness": 0.91, "metalness": 0.0},
            {"color": "#586068", "roughness": 0.55, "metalness": 0.6},
        ],
        "variants": [
            {"name": "plastered_compound", "partColors": ["#c9c0b2", "#a45c47", "#586068"]},
            {"name": "ochre_washed_wall", "partColors": ["#d4be9e", "#9e5844", "#586068"]},
        ],
        "parts": [
            box([12.0, 0.45, 0.52], [0, 0.225, 0], 0),
            box([11.8, 1.95, 0.36], [0, 1.425, 0], 1),
            box([12.0, 0.18, 0.48], [0, 2.48, 0], 0),
            # 3 RCC piers with caps
            box([0.54, 2.7, 0.54], [-5.73, 1.35, 0], 0),
            box([0.54, 2.7, 0.54], [0.0, 1.35, 0], 0),
            box([0.54, 2.7, 0.54], [5.73, 1.35, 0], 0),
            # Security rail top bar
            box([11.6, 0.08, 0.08], [0, 2.74, 0], 2),
        ],
        "anchors": {"left": [-6.0, 0, 0], "right": [6.0, 0, 0]},
        "notes": "Solid 12m industrial compound perimeter wall with stone base, brick panels, RCC piers, and top security wire rail.",
    })

    # 9. Depot Gate Pier & Arch (8.0 x 3.8 x 1.2)
    write_recipe({
        "id": "handmade_p5w1.ground.depot_gate_pier.a",
        "label": "Sikar Road Depot Entry Gate Piers with Overhead Sign & Globes",
        "category": "handmade_p5w1",
        "tags": ["gate", "industrial", "depot", "sikar_road", "exterior"],
        "bbox": [8.0, 3.8, 1.2],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#d2c8b8", "roughness": 0.86, "metalness": 0.0},
            {"tex": T + "signboard_industrial", "color": "#265585", "roughness": 0.45, "metalness": 0.15},
            {"color": "#3f4a54", "roughness": 0.52, "metalness": 0.68},
            {"color": "#ffdc8c", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 3.2},
        ],
        "variants": [
            {"name": "depot_blue_arch", "partColors": ["#d2c8b8", "#265585", "#3f4a54", None]},
            {"name": "depot_red_arch", "partColors": ["#d6c4aa", "#8e342b", "#3f4a54", None]},
        ],
        "parts": [
            # Twin masonry entry piers
            box([1.1, 3.2, 1.1], [-3.4, 1.6, 0], 0),
            box([1.1, 3.2, 1.1], [3.4, 1.6, 0], 0),
            box([1.28, 0.24, 1.28], [-3.4, 3.3, 0], 0),
            box([1.28, 0.24, 1.28], [3.4, 3.3, 0], 0),
            # Overhead depot signboard gantry
            box([7.8, 0.72, 0.26], [0, 3.42, 0], 1),
            # Open iron gate leaves tucked back
            box([0.12, 2.2, 1.6], [-2.75, 1.2, -0.7], 2),
            box([0.12, 2.2, 1.6], [2.75, 1.2, -0.7], 2),
            # Glowing amber pier-top globes
            cyl(0.2, 0.2, 0.36, [-3.4, 3.6, 0], 3, 10),
            cyl(0.2, 0.2, 0.36, [3.4, 3.6, 0], 3, 10),
        ],
        "anchors": {"roadCenter": [0, 0, 0], "lightEmit": [0, 3.6, 0]},
        "notes": "Industrial depot gate piers with overhead signboard gantry, iron gate leaves, and glowing amber night globes.",
    })

    # 10. Truck Weighbridge Canopy (12 x 5.6 x 5.2)
    write_recipe({
        "id": "handmade_p5w1.industrial.weighbridge_canopy.a",
        "label": "Sikar Road Dharam-Kanta Truck Weighbridge Canopy & Clerk Cabin",
        "category": "handmade_p5w1",
        "tags": ["industrial", "weighbridge", "transport", "sikar_road", "exterior"],
        "bbox": [12.0, 5.6, 5.2],
        "materials": [
            {"tex": T + "concrete_apron_slab", "color": "#aaa59c", "roughness": 0.9, "metalness": 0.0},
            {"tex": T + "corrugated_gi_rust", "color": "#849098", "roughness": 0.58, "metalness": 0.58},
            {"tex": T + "signboard_industrial", "color": "#c28426", "roughness": 0.45, "metalness": 0.15},
            {"tex": T + "rcc_plaster_worn", "color": "#d4cab9", "roughness": 0.86, "metalness": 0.0},
            {"color": "#3d4a56", "roughness": 0.5, "metalness": 0.65},
            {"color": "#ffe29e", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffbb55", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "dharam_kanta_amber", "partColors": ["#aaa59c", "#849098", "#c28426", "#d4cab9", "#3d4a56", None]},
        ],
        "parts": [
            # Weighbridge concrete deck + safety kerbs
            box([9.2, 0.32, 3.8], [-1.2, 0.16, 0], 0),
            box([9.2, 0.42, 0.24], [-1.2, 0.21, 1.85], 2),
            box([9.2, 0.42, 0.24], [-1.2, 0.21, -1.85], 2),
            # 4 steel canopy columns + roof + fascia
            cyl(0.14, 0.16, 4.8, [-5.4, 2.55, 1.85], 4, 8),
            cyl(0.14, 0.16, 4.8, [2.8, 2.55, 1.85], 4, 8),
            cyl(0.14, 0.16, 4.8, [-5.4, 2.55, -1.85], 4, 8),
            cyl(0.14, 0.16, 4.8, [2.8, 2.55, -1.85], 4, 8),
            box([9.6, 0.24, 4.8], [-1.2, 5.1, 0], 1),
            box([9.6, 0.62, 0.2], [-1.2, 5.25, 2.38], 2),
            # Attached weigh-clerk cabin with glowing window
            box([2.6, 3.0, 3.2], [4.5, 1.5, 0], 3),
            box([2.8, 0.28, 3.4], [4.5, 3.12, 0], 1),
            box([1.4, 1.0, 0.18], [4.5, 1.8, 1.64], 5),
            box([0.18, 1.0, 1.4], [3.16, 1.8, 0], 5),
        ],
        "anchors": {"roadCenter": [-1.2, 0.32, 0], "lightEmit": [4.5, 1.8, 1.7]},
        "notes": "Truck weighbridge canopy with raised concrete platform, yellow safety kerbs, steel roof, and glowing clerk cabin.",
    })

    # 11. Industrial Sodium Floodlight Mast (1.6 x 11.5 x 1.6)
    write_recipe({
        "id": "handmade_p5w1.lights.sodium_floodmast.a",
        "label": "Sikar Road Industrial High-Mast Sodium Floodlight Tower (11.5m)",
        "category": "handmade_p5w1",
        "tags": ["lights", "industrial", "night", "sikar_road", "exterior"],
        "bbox": [1.6, 11.5, 1.6],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#a8a298", "roughness": 0.9, "metalness": 0.0},
            {"color": "#55606a", "roughness": 0.48, "metalness": 0.72},
            {"color": "#ffcf76", "roughness": 0.18, "metalness": 0.0, "emissive": "#ffaa38", "emissiveIntensity": 3.8},
        ],
        "variants": [
            {"name": "sodium_amber_2200k", "partColors": ["#a8a298", "#55606a", None]},
        ],
        "parts": [
            box([1.1, 0.85, 1.1], [0, 0.425, 0], 0),
            cyl(0.11, 0.24, 10.2, [0, 5.9, 0], 1, 10),
            box([1.5, 0.18, 0.45], [0, 11.05, 0], 1),
            # Twin angled sodium floodlight lamps
            box([0.52, 0.28, 0.38], [-0.46, 11.2, 0.12], 1, [0.35, 0, 0]),
            box([0.52, 0.28, 0.38], [0.46, 11.2, 0.12], 1, [0.35, 0, 0]),
            box([0.44, 0.2, 0.12], [-0.46, 11.12, 0.28], 2, [0.35, 0, 0]),
            box([0.44, 0.2, 0.12], [0.46, 11.12, 0.28], 2, [0.35, 0, 0]),
        ],
        "anchors": {"lightEmit": [0, 11.0, 0.3]},
        "notes": "11.5m industrial sodium floodlight mast providing warm golden night light pools across Sikar Road depots and arterial yards.",
    })

    # 12. Industrial Cargo Pallet & Drum Stack (4.2 x 2.4 x 3.0)
    write_recipe({
        "id": "handmade_p5w1.industrial.cargo_pallet_stack.a",
        "label": "Industrial Yard Pallet Stack, Oil Drums & Marble Slabs",
        "category": "handmade_p5w1",
        "tags": ["industrial", "props", "cargo", "yard", "exterior"],
        "bbox": [4.2, 2.4, 3.0],
        "materials": [
            {"color": "#8f6d48", "roughness": 0.85, "metalness": 0.0},
            {"color": "#2f5f8a", "roughness": 0.48, "metalness": 0.62},
            {"color": "#9e4832", "roughness": 0.56, "metalness": 0.58},
            {"tex": T + "rcc_plaster_worn", "color": "#d6cfc4", "roughness": 0.72, "metalness": 0.0},
        ],
        "variants": [
            {"name": "depot_drums_slabs", "partColors": ["#8f6d48", "#2f5f8a", "#9e4832", "#d6cfc4"]},
        ],
        "parts": [
            box([1.8, 0.18, 1.4], [-1.0, 0.09, -0.5], 0),
            box([1.6, 1.1, 1.2], [-1.0, 0.73, -0.5], 3),
            cyl(0.32, 0.32, 0.94, [0.7, 0.47, 0.6], 1, 12),
            cyl(0.32, 0.32, 0.94, [1.4, 0.47, 0.45], 2, 12),
            cyl(0.32, 0.32, 0.94, [1.05, 0.47, -0.25], 1, 12),
            cyl(0.32, 0.32, 0.94, [1.05, 1.41, 0.2], 2, 12),
            # Stacked marble slabs on A-frame
            box([0.28, 1.8, 2.2], [-1.6, 0.92, 0.4], 3, [0, 0, 0.14]),
            box([0.24, 1.7, 2.1], [-1.25, 0.88, 0.4], 3, [0, 0, -0.14]),
        ],
        "anchors": {"center": [0, 0, 0]},
        "notes": "Lived-in industrial yard cluster of oil drums, wooden pallets, and Rajasthan marble slabs.",
    })

    # 13. Aravalli Quartzite Outcrop (9.5 x 3.6 x 6.8) — organic tapered faceted mounds w/ stripe-free mottled texture
    write_recipe({
        "id": "handmade_p5w1.wilds.quartzite_outcrop.a",
        "label": "Aravalli Fractured Quartzite Cliff Outcrop & Stepped Rock Ledge",
        "category": "handmade_p5w1",
        "tags": ["wilds", "rock", "aravalli", "nahargarh", "exterior"],
        "bbox": [9.5, 3.6, 6.8],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#b2a596", "roughness": 0.95, "metalness": 0.0},
            {"tex": T + "aravalli_quartzite", "color": "#94897c", "roughness": 0.97, "metalness": 0.0},
        ],
        "variants": [
            {"name": "aravalli_pink_gneiss", "partColors": ["#b8aa99", "#988d80"]},
            {"name": "nahargarh_ochre_crag", "partColors": ["#c2b39c", "#a09382"]},
        ],
        "parts": [
            cyl(1.6, 3.3, 2.3, [-0.5, 1.15, 0.0], 0, 7),
            cyl(1.0, 2.4, 3.0, [1.2, 1.5, -0.5], 1, 6),
            cyl(1.1, 2.2, 1.65, [-2.2, 0.825, 0.9], 1, 7),
            cyl(0.75, 1.75, 1.9, [2.3, 0.95, 0.8], 0, 6),
            cyl(0.65, 1.55, 3.25, [0.1, 1.625, -0.6], 0, 6),
        ],
        "anchors": {"center": [0, 0, 0]},
        "notes": "Organic tapered Aravalli quartzite outcrops textured with stripe-free mottled granite/quartzite.",
    })

    # 14. Aravalli Scree Talus Cluster (6.8 x 1.4 x 5.2) — organic faceted boulder mounds
    write_recipe({
        "id": "handmade_p5w1.wilds.scree_talus.a",
        "label": "Aravalli Angular Boulder & Scree Talus Cluster",
        "category": "handmade_p5w1",
        "tags": ["wilds", "boulder", "scree", "aravalli", "exterior"],
        "bbox": [6.8, 1.4, 5.2],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#afa292", "roughness": 0.96, "metalness": 0.0},
            {"tex": T + "aravalli_quartzite", "color": "#8f8578", "roughness": 0.97, "metalness": 0.0},
        ],
        "variants": [
            {"name": "scree_warm_quartzite", "partColors": ["#b4a796", "#94897c"]},
        ],
        "parts": [
            cyl(0.62, 1.38, 1.0, [-1.3, 0.5, 0.4], 0, 7),
            cyl(0.52, 1.18, 0.86, [1.1, 0.43, -0.5], 1, 6),
            cyl(0.45, 0.98, 0.72, [0.1, 0.36, 1.1], 0, 6),
            cyl(0.36, 0.84, 0.58, [2.0, 0.29, 0.8], 1, 6),
            cyl(0.34, 0.78, 0.55, [-2.0, 0.275, -0.9], 1, 6),
        ],
        "anchors": {"center": [0, 0, 0]},
        "notes": "Faceted Aravalli scree talus boulder mounds textured with stripe-free mottled granite/quartzite.",
    })

    # 15. Battered Dry-Stone Retaining Wall (10.0 x 2.8 x 1.4)
    write_recipe({
        "id": "handmade_p5w1.wilds.retaining_wall.a",
        "label": "Aravalli Battered Dry-Stone Escarpment Road Retaining Wall",
        "category": "handmade_p5w1",
        "tags": ["wilds", "retaining_wall", "road", "aravalli", "exterior"],
        "bbox": [10.0, 2.8, 1.4],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#c2ac92", "roughness": 0.94, "metalness": 0.0},
            {"tex": T + "sandstone_courtyard", "color": "#b49b7e", "roughness": 0.9, "metalness": 0.0},
        ],
        "variants": [
            {"name": "dry_stone_aravalli", "partColors": ["#c2ac92", "#b49b7e"]},
        ],
        "parts": [
            box([10.0, 0.95, 1.35], [0, 0.475, 0], 0),
            box([10.0, 0.95, 1.12], [0, 1.425, -0.08], 0),
            box([10.0, 0.72, 0.9], [0, 2.26, -0.15], 0),
            box([10.0, 0.18, 0.98], [0, 2.71, -0.15], 1),
            # Stone buttresses
            box([0.65, 2.5, 1.38], [-3.5, 1.25, 0.04], 0),
            box([0.65, 2.5, 1.38], [3.5, 1.25, 0.04], 0),
        ],
        "anchors": {"left": [-5.0, 0, 0], "right": [5.0, 0, 0]},
        "notes": "Stepped battered dry-stone retaining wall anchoring steep Nahargarh escarpment roads.",
    })

    # 16. Papad Hanuman Sandstone Courtyard Plinth (16 x 0.65 x 14)
    write_recipe({
        "id": "handmade_p5w1.wilds.papad_plinth.a",
        "label": "Papad ke Hanumanji Dressed Sandstone Temple Courtyard & Diya Pedestals",
        "category": "handmade_p5w1",
        "tags": ["heritage", "temple", "plinth", "sandstone", "papad_hanuman", "exterior", "class:hero"],
        "bbox": [16.0, 1.85, 14.0],
        "materials": [
            {"tex": T + "sandstone_courtyard", "color": "#caa47e", "roughness": 0.86, "metalness": 0.0},
            {"tex": T + "brick_raw_jaipur", "color": "#b85438", "roughness": 0.84, "metalness": 0.0},
            {"color": "#ffcf76", "roughness": 0.2, "metalness": 0.0, "emissive": "#ff9933", "emissiveIntensity": 3.0},
        ],
        "variants": [
            {"name": "karauli_sandstone_saffron", "partColors": ["#caa47e", "#b85438", None]},
        ],
        "parts": [
            # Dressed sandstone terrace slab
            box([15.6, 0.48, 13.6], [0, 0.24, 0], 0),
            # Wide front stone approach steps
            box([5.4, 0.24, 1.0], [0, 0.12, 7.0], 0),
            # Low perimeter courtyard parapet with front opening
            box([5.0, 0.55, 0.42], [-5.2, 0.75, 6.55], 1),
            box([5.0, 0.55, 0.42], [5.2, 0.75, 6.55], 1),
            box([15.6, 0.55, 0.42], [0, 0.75, -6.55], 1),
            box([0.42, 0.55, 13.4], [-7.55, 0.75, 0], 1),
            box([0.42, 0.55, 13.4], [7.55, 0.75, 0], 1),
            # 4 corner saffron pillars with glowing brass diyas
            box([0.62, 1.35, 0.62], [-7.4, 0.95, 6.4], 1),
            box([0.62, 1.35, 0.62], [7.4, 0.95, 6.4], 1),
            box([0.62, 1.35, 0.62], [-2.8, 0.95, 6.4], 1),
            box([0.62, 1.35, 0.62], [2.8, 0.95, 6.4], 1),
            cyl(0.18, 0.12, 0.22, [-2.8, 1.74, 6.4], 2, 10),
            cyl(0.18, 0.12, 0.22, [2.8, 1.74, 6.4], 2, 10),
            cyl(0.18, 0.12, 0.22, [-7.4, 1.74, 6.4], 2, 10),
            cyl(0.18, 0.12, 0.22, [7.4, 1.74, 6.4], 2, 10),
            # Sculpted Papad ke Hanumanji sandstone chhatri shrine pavilion on rear terrace
            box([4.8, 0.36, 4.8], [0, 0.66, -2.8], 0),
            box([0.42, 2.8, 0.42], [-1.8, 2.24, -4.6], 0),
            box([0.42, 2.8, 0.42], [1.8, 2.24, -4.6], 0),
            box([0.42, 2.8, 0.42], [-1.8, 2.24, -1.0], 0),
            box([0.42, 2.8, 0.42], [1.8, 2.24, -1.0], 0),
            box([4.6, 0.42, 4.6], [0, 3.85, -2.8], 1),
            cyl(1.45, 2.15, 1.35, [0, 4.72, -2.8], 0, 8),
            cyl(0.35, 1.45, 1.05, [0, 5.9, -2.8], 1, 8),
            cyl(0.12, 0.28, 0.55, [0, 6.7, -2.8], 2, 8),
            # Warm glowing sanctum alcove inside chhatri
            box([1.3, 1.65, 1.1], [0, 1.66, -3.5], 2),
        ],
        "anchors": {"frontSteps": [0, 0, 7.2], "lightEmit": [0, 1.75, 6.4]},
        "notes": "Dressed sandstone courtyard terrace for Papad ke Hanumanji (c4_4) with saffron parapet, approach steps, and glowing evening shrine diyas.",
    })

    # 17. Beed Papad Leopard Safari West Gate (11.5 x 6.2 x 3.2)
    write_recipe({
        "id": "handmade_p5w1.wilds.safari_gate_arch.a",
        "label": "Beed Papad Leopard Safari West Gate (Aravalli Stone & Timber)",
        "category": "handmade_p5w1",
        "tags": ["wilds", "safari", "gate", "nahargarh", "hero", "exterior", "class:hero"],
        "bbox": [11.5, 6.2, 3.2],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#c2ac92", "roughness": 0.92, "metalness": 0.0},
            {"tex": T + "sandstone_courtyard", "color": "#c6ab88", "roughness": 0.86, "metalness": 0.0},
            {"color": "#2b6648", "roughness": 0.55, "metalness": 0.1},
            {"color": "#5d4029", "roughness": 0.78, "metalness": 0.0},
            {"color": "#ffcf76", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "beed_papad_forest_emerald", "partColors": ["#c2ac92", "#c6ab88", "#2b6648", "#5d4029", None]},
        ],
        "parts": [
            # Battered stone pylons + wing walls
            box([1.8, 4.4, 2.0], [-4.2, 2.2, 0], 0),
            box([1.8, 4.4, 2.0], [4.2, 2.2, 0], 0),
            box([1.6, 1.9, 1.1], [-5.4, 0.95, 0], 0),
            box([1.6, 1.9, 1.1], [5.4, 0.95, 0], 0),
            # Sandstone plinth caps
            box([2.05, 0.28, 2.2], [-4.2, 4.5, 0], 1),
            box([2.05, 0.28, 2.2], [4.2, 4.5, 0], 1),
            # Heavy timber gantry beam + Rajasthan Forest Dept emerald crest board
            box([10.4, 0.72, 1.4], [0, 4.95, 0], 3),
            box([6.2, 0.95, 1.56], [0, 5.02, 0], 2),
            # Pitched timber shelter roof
            box([11.0, 0.35, 2.6], [0, 5.82, 0], 3),
            # Warm off-grid solar gate lanterns
            box([0.42, 0.48, 0.42], [-3.35, 3.4, 0.98], 4),
            box([0.42, 0.48, 0.42], [3.35, 3.4, 0.98], 4),
        ],
        "anchors": {"roadCenter": [0, 0, 0], "lightEmit": [0, 3.4, 1.0]},
        "notes": "Hero West Gate for Beed Papad Leopard Safari (c0_4) with battered Aravalli stone pylons, emerald forest crest, timber roof, and warm solar lanterns.",
    })

    # 18. Naka Mayla Bagh Forest Beat Chowki (8.4 x 4.4 x 6.2)
    write_recipe({
        "id": "handmade_p5w1.wilds.forest_chowki.a",
        "label": "Naka Mayla Bagh Forest Department Beat Chowki with Solar Roof",
        "category": "handmade_p5w1",
        "tags": ["wilds", "chowki", "forest", "building", "nahargarh", "exterior", "class:hero"],
        "bbox": [8.4, 4.4, 6.2],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#948470", "roughness": 0.92, "metalness": 0.0},
            {"tex": T + "rcc_plaster_worn", "color": "#e0d8ca", "roughness": 0.86, "metalness": 0.0},
            {"color": "#2f6b4a", "roughness": 0.65, "metalness": 0.06},
            {"color": "#22384e", "roughness": 0.28, "metalness": 0.55},
            {"color": "#ffcf76", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.6},
        ],
        "variants": [
            {"name": "forest_dept_white_green", "partColors": ["#948470", "#e0d8ca", "#2f6b4a", "#22384e", None]},
        ],
        "parts": [
            # Stone plinth + veranda steps
            box([8.2, 0.56, 6.0], [0, 0.28, 0], 0),
            box([2.8, 0.28, 0.75], [0, 0.14, 3.1], 0),
            # Whitewashed guardroom with forest-green dado band
            box([7.4, 2.7, 4.0], [0, 1.9, -0.7], 1),
            box([7.5, 0.85, 4.1], [0, 0.98, -0.7], 2),
            # Shaded front veranda posts + roof slab
            cyl(0.14, 0.16, 2.7, [-3.4, 1.9, 2.4], 1, 8),
            cyl(0.14, 0.16, 2.7, [0.0, 1.9, 2.4], 1, 8),
            cyl(0.14, 0.16, 2.7, [3.4, 1.9, 2.4], 1, 8),
            box([8.3, 0.34, 6.1], [0, 3.42, 0.0], 1),
            box([8.3, 0.32, 0.26], [0, 3.74, 2.9], 2),
            # Rooftop solar PV array + glowing porch lantern & window
            box([2.4, 0.08, 1.4], [1.8, 4.0, -0.5], 3, [0.35, 0, 0]),
            box([1.3, 1.0, 0.18], [-1.8, 2.0, 1.34], 4),
            box([0.45, 0.24, 0.24], [0, 3.12, 2.5], 4),
        ],
        "anchors": {"frontEntry": [0, 0, 3.2], "lightEmit": [0, 3.12, 2.5]},
        "notes": "Naka Mayla Bagh Forest Beat Chowki (c4_0) with stone plinth, forest-green dado, veranda, rooftop off-grid solar PV panel, and warm porch lantern.",
    })

    # 19. Nahargarh West Ruined Watch-Bastion (9.0 x 5.8 x 9.0)
    write_recipe({
        "id": "handmade_p5w1.wilds.ridge_bastion.a",
        "label": "Nahargarh West Outer Aravalli Ruined Watch-Bastion",
        "category": "handmade_p5w1",
        "tags": ["heritage", "fort", "bastion", "nahargarh", "wilds", "exterior", "class:hero"],
        "bbox": [9.0, 5.8, 9.0],
        "materials": [
            {"tex": T + "aravalli_quartzite", "color": "#9b8772", "roughness": 0.93, "metalness": 0.0},
            {"tex": T + "sandstone_courtyard", "color": "#c5a986", "roughness": 0.88, "metalness": 0.0},
        ],
        "variants": [
            {"name": "nahargarh_outer_bastion", "partColors": ["#9b8772", "#c5a986"]},
        ],
        "parts": [
            cyl(3.8, 4.3, 3.8, [0, 1.9, 0], 0, 12),
            cyl(4.0, 4.0, 0.42, [0, 4.0, 0], 1, 12),
            # Crenellated merlons around parapet
            box([1.2, 1.15, 0.52], [0, 4.78, 3.55], 0),
            box([1.2, 1.15, 0.52], [0, 4.78, -3.55], 0),
            box([0.52, 1.15, 1.2], [3.55, 4.78, 0], 0),
            box([0.52, 1.15, 1.2], [-3.55, 4.78, 0], 0),
            box([1.1, 0.95, 0.52], [2.5, 4.68, 2.5], 0, [0, 0.785, 0]),
            box([1.1, 0.95, 0.52], [-2.5, 4.68, -2.5], 0, [0, 0.785, 0]),
            # Flanking wall stubs
            box([2.2, 3.1, 1.3], [-4.2, 1.55, 0], 0),
            box([2.2, 2.4, 1.3], [4.2, 1.2, 0], 0),
        ],
        "anchors": {"center": [0, 0, 0]},
        "notes": "Battered Aravalli stone circular watch-bastion with crenellated merlons for Nahargarh West outer perimeter ridge (c2_0).",
    })

    # 20. Off-Grid Solar Forest Post (0.9 x 4.8 x 0.9) — ONLY for c4_0 & c0_4!
    write_recipe({
        "id": "handmade_p5w1.wilds.solar_post.a",
        "label": "Off-Grid Forest Department Solar Trail Post (Warm Low-Glare LED)",
        "category": "handmade_p5w1",
        "tags": ["wilds", "lights", "solar", "dark_sky", "exterior"],
        "bbox": [0.9, 4.8, 0.9],
        "materials": [
            {"color": "#3d5947", "roughness": 0.62, "metalness": 0.45},
            {"color": "#203448", "roughness": 0.25, "metalness": 0.6},
            {"color": "#ffcf76", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.9},
        ],
        "variants": [
            {"name": "forest_solar_post", "partColors": ["#3d5947", "#203448", None]},
        ],
        "parts": [
            cyl(0.22, 0.26, 0.45, [0, 0.225, 0], 0, 8),
            cyl(0.06, 0.09, 4.1, [0, 2.45, 0], 0, 8),
            box([0.28, 0.42, 0.22], [0, 2.6, 0.14], 0),
            box([0.65, 0.06, 0.52], [0, 4.68, 0], 1, [0.35, 0, 0]),
            box([0.38, 0.14, 0.24], [0, 4.3, 0.28], 0),
            box([0.3, 0.08, 0.18], [0, 4.21, 0.3], 2),
        ],
        "anchors": {"lightEmit": [0, 4.2, 0.3]},
        "notes": "Dark-sky compliant off-grid solar lamp post restricted to Naka Mayla Bagh Chowki (c4_0) and Beed Papad Safari Gate (c0_4).",
    })

    # 21. Roadside Stone Kerb & Compacted Shoulder Strip (12 x 0.42 x 1.8)
    write_recipe({
        "id": "handmade_p5w1.ground.road_kerb_shoulder.a",
        "label": "Jaipur Arterial Raised Concrete Kerb & Compacted Gravel Shoulder",
        "category": "handmade_p5w1",
        "tags": ["ground", "road", "kerb", "shoulder", "exterior"],
        "bbox": [12.0, 0.42, 1.8],
        "materials": [
            {"tex": T + "rcc_plaster_worn", "color": "#beb7aa", "roughness": 0.88, "metalness": 0.0},
            {"tex": T + "asphalt_worn_jaipur", "color": "#8c8478", "roughness": 0.94, "metalness": 0.0},
            {"color": "#c99632", "roughness": 0.65, "metalness": 0.0},
        ],
        "variants": [
            {"name": "arterial_kerb_yellow", "partColors": ["#beb7aa", "#8c8478", "#c99632"]},
        ],
        "parts": [
            box([12.0, 0.22, 1.5], [0, 0.11, 0.15], 1),
            box([12.0, 0.42, 0.34], [0, 0.21, -0.72], 0),
            # Alternating painted kerb blocks
            box([1.8, 0.44, 0.36], [-4.2, 0.22, -0.72], 2),
            box([1.8, 0.44, 0.36], [0.0, 0.22, -0.72], 2),
            box([1.8, 0.44, 0.36], [4.2, 0.22, -0.72], 2),
        ],
        "anchors": {"left": [-6.0, 0, 0], "right": [6.0, 0, 0]},
        "notes": "Raised painted concrete kerb and compacted shoulder strip anchoring Sikar Road industrial arterials.",
    })

    # 22. Rural Aravalli Dhani Mud-Plaster Hut Compound (7.6 x 3.8 x 6.4)
    write_recipe({
        "id": "handmade_p5w1.wilds.dhani_hut_compound.a",
        "label": "Aravalli Pastoral Dhani Mud-Plaster Homestead with Courtyard Wall",
        "category": "handmade_p5w1",
        "tags": ["wilds", "dhani", "rural", "jaipur", "exterior"],
        "bbox": [7.6, 3.8, 6.4],
        "materials": [
            {"tex": T + "colony_stucco_ochre", "color": "#c8a47e", "roughness": 0.92, "metalness": 0.0},
            {"tex": T + "sandstone_courtyard", "color": "#b89672", "roughness": 0.9, "metalness": 0.0},
            {"color": "#7b5e3c", "roughness": 0.94, "metalness": 0.0},
            {"color": "#583c28", "roughness": 0.8, "metalness": 0.0},
            {"color": "#ffcf76", "roughness": 0.2, "metalness": 0.0, "emissive": "#ff9e3d", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "aravalli_mud_thatch", "partColors": ["#c8a47e", "#b89672", "#7b5e3c", "#583c28", None]},
        ],
        "parts": [
            box([7.4, 0.38, 6.2], [0, 0.19, 0], 1),
            box([5.2, 2.3, 3.6], [0, 1.53, -1.0], 0),
            # Pitched thatch/stone roof
            box([5.8, 0.28, 2.4], [0, 3.1, 0.0], 2, [0.28, 0, 0]),
            box([5.8, 0.28, 2.4], [0, 3.1, -2.0], 2, [-0.28, 0, 0]),
            # Front wooden door + warm evening diya niche
            box([1.05, 1.75, 0.16], [0, 1.25, 0.84], 3),
            box([0.36, 0.36, 0.16], [1.3, 1.65, 0.84], 4),
            # Low mud courtyard perimeter walls
            box([2.4, 1.05, 0.32], [-2.4, 0.85, 2.9], 0),
            box([2.4, 1.05, 0.32], [2.4, 0.85, 2.9], 0),
            box([0.32, 1.05, 3.8], [-3.5, 0.85, 1.0], 0),
            box([0.32, 1.05, 3.8], [3.5, 0.85, 1.0], 0),
        ],
        "anchors": {"frontEntry": [0, 0, 3.0], "lightEmit": [1.3, 1.65, 0.9]},
        "notes": "Traditional Aravalli dhani mud-plaster homestead with courtyard wall and warm evening lantern niche.",
    })

    print("Generated 22 bespoke recipes in", CAT_DIR)


if __name__ == "__main__":
    make_textures()
    make_recipes()
