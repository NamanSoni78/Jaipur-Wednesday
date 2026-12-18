#!/usr/bin/env python3
"""Generate custom textures and 18 solid 3D Jaipur recipes for handmade_p5w7."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parents[3]
TEX_DIR = REPO / "public/assets/objects/tex/handmade_p5w7"
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w7"
TEX_DIR.mkdir(parents=True, exist_ok=True)
CAT_DIR.mkdir(parents=True, exist_ok=True)


def clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def make_textures() -> None:
    rng = random.Random(50707)
    S = 128

    def save_tex(name: str, fn) -> None:
        img = Image.new("RGB", (S, S))
        px = img.load()
        for y in range(S):
            for x in range(S):
                r, g, b = fn(x, y, rng)
                px[x, y] = (clamp(r), clamp(g), clamp(b))
        img.save(TEX_DIR / f"{name}.png", optimize=True)

    # 1. TRUE NEUTRAL STUCCO BASE (238, 236, 232) so all 5 partColors render accurately!
    # Includes fine trowel grain, subtle plaster mottling, horizontal lime-wash, and plinth weathering.
    def neutral_stucco(x: int, y: int, r: random.Random):
        mottle = math.sin(x * 0.09 + math.cos(y * 0.07) * 1.5) * 6 + math.cos(y * 0.14) * 4
        damp = -22 * ((y - 104) / 24.0) if y > 104 else 0
        eave = -10 * ((12 - y) / 12.0) if y < 12 else 0
        grain = r.uniform(-8, 8)
        base = 236 + mottle + damp + eave + grain
        return (base + 2, base, base - 3)
    save_tex("jaipur_pink_plaster", neutral_stucco)

    # 2. Warm chuna cream lime plaster with aged mottling & cornice shadow
    def chuna_cream(x: int, y: int, r: random.Random):
        mottle = math.sin((x + y) * 0.08) * 6 + math.cos((x - y) * 0.11) * 4
        damp = -20 * ((y - 108) / 20.0) if y > 108 else 0
        g = r.uniform(-8, 8)
        return (238 + mottle + damp + g, 228 + mottle + damp + g, 204 + mottle + damp + g)
    save_tex("chuna_cream_plaster", chuna_cream)

    # 3. Ochre / Jaisalmer sandstone plaster with subtle coursed wash
    def ochre_plaster(x: int, y: int, r: random.Random):
        mottle = math.cos(y * 0.11) * 7 + math.sin(x * 0.09) * 5
        damp = -18 * ((y - 106) / 22.0) if y > 106 else 0
        g = r.uniform(-8, 8)
        return (230 + mottle + damp + g, 188 + mottle + damp + g, 128 + mottle + damp + g)
    save_tex("ochre_haveli_plaster", ochre_plaster)

    # 4. Karauli red sandstone ashlar courses (128x128 with bevels & lime mortar)
    def karauli_ashlar(x: int, y: int, r: random.Random):
        row = y // 24
        ly = y % 24
        offset = (row % 2) * 24
        lx = (x + offset) % 48
        if ly <= 1 or lx <= 1:
            return (126 + r.uniform(-6, 6), 106 + r.uniform(-6, 6), 96 + r.uniform(-6, 6))
        bevel = 10 if (ly == 2 or lx == 2) else (-10 if (ly == 23 or lx == 47) else 0)
        bvar = ((row * 7 + ((x + offset) // 48) * 13) % 5 - 2) * 7
        return (
            174 + bvar + bevel + r.uniform(-7, 7),
            96 + bvar * 0.6 + bevel * 0.6 + r.uniform(-6, 6),
            80 + bvar * 0.5 + bevel * 0.5 + r.uniform(-6, 6),
        )
    save_tex("karauli_sandstone_ashlar", karauli_ashlar)

    # 5. Dholpur pink-buff carved sandstone blocks with decorative relief frieze
    def dholpur_stone(x: int, y: int, r: random.Random):
        row = y // 24
        ly = y % 24
        offset = (row % 2) * 24
        lx = (x + offset) % 48
        if ly <= 1 or lx <= 1:
            return (152 + r.uniform(-5, 5), 130 + r.uniform(-5, 5), 118 + r.uniform(-5, 5))
        # Subtle carved Jaipur scalloped motif in center band of alternating courses
        carve = 0
        if row % 2 == 1 and 8 <= ly <= 16:
            carve = int(math.sin(lx * math.pi / 8.0) * 12)
        bevel = 8 if (ly == 2 or lx == 2) else (-8 if (ly == 23 or lx == 47) else 0)
        v = ((row * 11 + ((x + offset) // 48) * 5) % 5 - 2) * 5
        return (
            214 + v + bevel + carve + r.uniform(-6, 6),
            176 + v + bevel + carve + r.uniform(-6, 6),
            154 + v + bevel + carve + r.uniform(-6, 6),
        )
    save_tex("dholpur_sandstone_carved", dholpur_stone)

    # 6. Dressed Jaipur interlocking sandstone plaza pavers (128x128)
    def plaza_paver(x: int, y: int, r: random.Random):
        row = y // 24
        ly = y % 24
        offset = (row % 2) * 16
        lx = (x + offset) % 32
        if ly <= 1 or lx <= 1:
            return (112 + r.uniform(-6, 6), 102 + r.uniform(-6, 6), 94 + r.uniform(-6, 6))
        bevel = 8 if (ly == 2 or lx == 2) else (-8 if (ly == 23 or lx == 31) else 0)
        tile = (row + (x + offset) // 32) % 3
        if tile == 0:
            return (192 + bevel + r.uniform(-7, 7), 154 + bevel + r.uniform(-6, 6), 134 + bevel + r.uniform(-6, 6))
        elif tile == 1:
            return (206 + bevel + r.uniform(-7, 7), 184 + bevel + r.uniform(-6, 6), 160 + bevel + r.uniform(-6, 6))
        return (180 + bevel + r.uniform(-7, 7), 166 + bevel + r.uniform(-6, 6), 150 + bevel + r.uniform(-6, 6))
    save_tex("jaipur_plaza_paver", plaza_paver)

    # 7. Corrugated rolling steel shopfront shutter (128x128 with slats & lock bar)
    def shutter(x: int, y: int, r: random.Random):
        if y > 116:  # heavy bottom lock rail
            return (72 + r.uniform(-5, 5), 78 + r.uniform(-5, 5), 86 + r.uniform(-5, 5))
        rib = math.sin(y * math.pi / 4.0) * 22
        seam = -24 if (x < 4 or x > 123 or abs(x - 64) < 2) else 0
        weather = -12 if y > 96 else 0
        return (
            106 + rib + seam + weather + r.uniform(-6, 6),
            116 + rib + seam + weather + r.uniform(-6, 6),
            126 + rib + seam + weather + r.uniform(-6, 6),
        )
    save_tex("shop_shutter_steel", shutter)

    # 8. Mullioned 6-pane architectural window glass (128x128, realistic dark frame + warm interior depth)
    def lit_window(x: int, y: int, r: random.Random):
        outer = (x < 8 or x > 119 or y < 8 or y > 119)
        mullion = (abs(x - 64) < 3 or abs(y - 44) < 2 or abs(y - 84) < 2)
        if outer or mullion:
            return (54 + r.uniform(-5, 5), 36 + r.uniform(-4, 4), 26 + r.uniform(-4, 4))
        # Subtle curtain drape on sides + warm interior gradient
        curtain = -28 if (x < 22 or x > 105) else 0
        grad = 0.85 + 0.15 * (1.0 - abs(y - 64) / 64.0)
        return (
            238 * grad + curtain + r.uniform(-6, 6),
            202 * grad + curtain + r.uniform(-6, 6),
            142 * grad + curtain + r.uniform(-6, 6),
        )
    save_tex("warm_window_glass", lit_window)

    # 9. Makrana white marble with diagonal grey-gold veining & ashlar joints (128x128)
    def marble_stone(x: int, y: int, r: random.Random):
        vein = math.sin(x * 0.08 + y * 0.13 + math.sin(x * 0.05) * 2.5) * 12
        joint = -20 if (y % 42 <= 1 or (x + (y // 42) * 24) % 64 <= 1) else 0
        return (
            240 + vein + joint + r.uniform(-5, 5),
            236 + vein + joint + r.uniform(-5, 5),
            228 + vein + joint + r.uniform(-5, 5),
        )
    save_tex("makrana_marble_ashlar", marble_stone)

    # 10. Woven striped Jaipur bazaar awning with scalloped shadow hem (128x128)
    def awning(x: int, y: int, r: random.Random):
        stripe = (x // 16) % 2
        weave = math.sin(y * 1.1) * 5 + math.cos(x * 1.1) * 3
        hem = -25 if y > 118 else 0
        if stripe == 0:
            return (196 + weave + hem + r.uniform(-6, 6), 62 + weave + hem + r.uniform(-5, 5), 54 + weave + hem + r.uniform(-5, 5))
        return (242 + weave + hem + r.uniform(-6, 6), 232 + weave + hem + r.uniform(-5, 5), 210 + weave + hem + r.uniform(-5, 5))
    save_tex("bazaar_awning_stripe", awning)


def box(sx: float, sy: float, sz: float, px: float, py: float, pz: float, mat: int, rot=None):
    p = {"op": "box", "size": [round(sx, 3), round(sy, 3), round(sz, 3)],
         "pos": [round(px, 3), round(py, 3), round(pz, 3)], "mat": mat}
    if rot:
        p["rot"] = rot
    return p


def cyl(rtop: float, rbot: float, h: float, px: float, py: float, pz: float, mat: int, seg: int = 10):
    return {"op": "cyl", "size": [round(rtop, 3), round(rbot, 3), round(h, 3)],
            "seg": seg, "pos": [round(px, 3), round(py, 3), round(pz, 3)], "mat": mat}


def sphere(rx: float, ry: float, rz: float, px: float, py: float, pz: float, mat: int, seg: int = 10):
    return {"op": "sphere", "size": [round(rx, 3)],
            "seg": seg, "pos": [round(px, 3), round(py, 3), round(pz, 3)], "mat": mat}


def cone(r: float, h: float, px: float, py: float, pz: float, mat: int, seg: int = 8):
    return {"op": "cone", "size": [round(r, 3), round(h, 3)],
            "seg": seg, "pos": [round(px, 3), round(py, 3), round(pz, 3)], "mat": mat}


def compute_bbox(parts):
    mx = my = mz = 0.0
    for p in parts:
        px, py, pz = p["pos"]
        op = p["op"]
        sz = p["size"]
        if op == "box":
            hx, hy, hz = sz[0] / 2, sz[1] / 2, sz[2] / 2
            if p.get("rot"):
                rad = math.radians(max(abs(a) for a in p["rot"]))
                nhy = hy * math.cos(rad) + hz * math.sin(rad)
                nhz = hz * math.cos(rad) + hy * math.sin(rad)
                hy, hz = nhy + 0.05, nhz + 0.05
        elif op == "cyl":
            r = max(sz[0], sz[1])
            hx, hy, hz = r, sz[2] / 2, r
        elif op == "sphere":
            r = sz[0]
            hx, hy, hz = r, r, r
        elif op == "cone":
            hx, hy, hz = sz[0], sz[1] / 2, sz[0]
        else:
            hx = hy = hz = 0.5
        mx = max(mx, abs(px - hx), abs(px + hx))
        my = max(my, py + hy)
        mz = max(mz, abs(pz - hz), abs(pz + hz))
    return [round(mx * 2 + 0.02, 2), round(my + 0.02, 2), round(mz * 2 + 0.02, 2)]


def std_bldg_mats(wall_tex="handmade_p5w7/jaipur_pink_plaster", wall_col="#df9482",
                  trim_tex="handmade_p5w7/dholpur_sandstone_carved", trim_col="#e4c2aa"):
    return [
        {"tex": wall_tex, "color": wall_col, "roughness": 0.84, "metalness": 0.0},                         # 0: main wall
        {"tex": trim_tex, "color": trim_col, "roughness": 0.80, "metalness": 0.0},                         # 1: sandstone trim / chhajja / plinth
        {"tex": "handmade_p5w7/chuna_cream_plaster", "color": "#f3ebd9", "roughness": 0.78, "metalness": 0.0},  # 2: cream cornice / pilasters
        {"tex": "handmade_p5w7/warm_window_glass", "color": "#586674", "roughness": 0.18, "metalness": 0.25,
         "emissive": "#ffba52", "emissiveIntensity": 1.25},                                                # 3: realistic dark glass + warm night glow
        {"tex": "theme/wood_teak_carved", "color": "#553420", "roughness": 0.66, "metalness": 0.0},        # 4: carved teak doors / frames
        {"tex": "handmade_p5w7/shop_shutter_steel", "color": "#74828f", "roughness": 0.42, "metalness": 0.68},  # 5: corrugated shop shutters
        {"tex": "handmade_p5w7/bazaar_awning_stripe", "color": "#d96456", "roughness": 0.84, "metalness": 0.0},  # 6: striped bazaar awning
        {"tex": "theme/metal_wrought_iron_dark", "color": "#282b2e", "roughness": 0.40, "metalness": 0.82},      # 7: wrought iron railing / AC
        {"tex": "theme/concrete_raw_weathered", "color": "#948d83", "roughness": 0.88, "metalness": 0.0},        # 8: roof terrace / steps
        {"tex": "theme/plaster_ochre_fresh", "color": "#ffe4a0", "roughness": 0.28, "metalness": 0.0,
         "emissive": "#ffc25c", "emissiveIntensity": 1.35},                                                # 9: backlit shop fascia
        {"tex": "theme/metal_tin_fading_blue", "color": "#3d6a92", "roughness": 0.38, "metalness": 0.22},         # 10: rooftop water tank
    ]


def bldg_variants():
    # Now that jaipur_pink_plaster is a neutral stucco base, all 5 colorways render genuinely distinct Jaipur hues!
    tail_warm  = ["#e0baa0", "#f4ecd9", "#586674", "#553420", "#707f8d", "#d85c4e", "#282b2e", "#948d83", "#ffe49e", "#366796"]
    tail_terra = ["#c8745e", "#f6efe0", "#586674", "#553420", "#6a7b88", "#c95044", "#282b2e", "#948d83", "#ffe49e", "#366796"]
    return [
        {"name": "jaipur_pink",    "partColors": ["#df917e"] + tail_warm},   # Authentic pastel Jaipur terracotta pink
        {"name": "chuna_cream",    "partColors": ["#f2e9d6"] + tail_terra},  # Sun-washed ivory chuna with terracotta trim
        {"name": "ochre_warm",     "partColors": ["#e5bc74"] + tail_warm},   # Golden Jaisalmer sandstone ochre
        {"name": "lime_white",     "partColors": ["#d6e1d5"] + tail_terra},  # Classic Shastri Nagar heritage sage-cream
        {"name": "sandstone_rose", "partColors": ["#cf8170"] + tail_warm},   # Warm Dholpur rose sandstone
    ]


def save_recipe(rid: str, label: str, tags: list, mats: list, parts: list, lod1: list, lod2: list, notes: str, variants=None):
    rec = {
        "id": rid,
        "label": label,
        "category": "handmade_p5w7",
        "tags": ["handmade_p5w7"] + tags,
        "bbox": compute_bbox(parts + lod1 + lod2),
        "materials": mats,
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "notes": notes,
    }
    if variants:
        rec["variants"] = variants
    out = CAT_DIR / f"{rid}.json"
    out.write_text(json.dumps(rec, indent=2) + "\n")


def make_building(rid: str, label: str, w: float, d: float, floors: int, shopfront: bool = False,
                  stilt: bool = False, kothi: bool = False, shed: bool = False):
    fh = 3.15
    plinth_h = 0.55
    total_h = plinth_h + floors * fh
    parts = []
    # Grounded sandstone plinth (y=0 to plinth_h)
    parts.append(box(w + 0.35, plinth_h, d + 0.35, 0, plinth_h / 2, 0, 1))
    # Main building body
    if stilt:
        # Stilt columns on ground floor + warm recessed lobby core + entry glow
        parts.append(box(w * 0.64, fh, d * 0.62, 0, plinth_h + fh / 2, -d * 0.12, 2))
        parts.append(box(2.2, 2.3, 0.16, 0, plinth_h + 1.15, d * 0.19, 4))
        parts.append(box(2.4, 0.38, 0.16, 0, plinth_h + 2.55, d * 0.20, 9))
        for cx in (-w / 2 + 0.45, 0, w / 2 - 0.45):
            for cz in (-d / 2 + 0.45, d / 2 - 0.45):
                parts.append(box(0.5, fh, 0.5, cx, plinth_h + fh / 2, cz, 2))
        upper_h = (floors - 1) * fh
        parts.append(box(w, upper_h, d, 0, plinth_h + fh + upper_h / 2, 0, 0))
    else:
        parts.append(box(w, floors * fh, d, 0, plinth_h + (floors * fh) / 2, 0, 0))

    # Ground floor facade (+Z front)
    fz = d / 2
    if shopfront:
        n_bays = 2 if w >= 6.5 else 1
        bay_w = (w - 1.2) / n_bays
        for i in range(n_bays):
            bx = -w / 2 + 0.6 + bay_w * (i + 0.5)
            # Shutter
            parts.append(box(bay_w * 0.78, 2.25, 0.18, bx, plinth_h + 1.125, fz + 0.04, 5))
            # Backlit shop fascia sign
            parts.append(box(bay_w * 0.88, 0.62, 0.18, bx, plinth_h + 2.68, fz + 0.14, 9))
        # Striped shop awning
        parts.append(box(w - 0.4, 0.16, 1.35, 0, plinth_h + 2.38, fz + 0.65, 6, rot=[14, 0, 0]))
        # Front entry step
        parts.append(box(w - 0.6, 0.25, 0.65, 0, 0.125, fz + 0.42, 8))
    elif shed:
        # Wide workshop shutter + backlit sign + sloped GI roof
        parts.append(box(w * 0.52, 2.7, 0.16, 0, plinth_h + 1.35, fz + 0.04, 5))
        parts.append(box(w * 0.65, 0.65, 0.16, 0, plinth_h + 3.05, fz + 0.12, 9))
        parts.append(box(w + 0.6, 0.22, d + 0.6, 0, total_h + 0.18, 0, 10, rot=[5, 0, 0]))
    else:
        # Residential doorway + stoop
        parts.append(box(1.35, 2.25, 0.18, 0, plinth_h + 1.125, fz + 0.04, 4))
        parts.append(box(2.1, 0.35, 0.85, 0, 0.175, fz + 0.48, 1))
        if w >= 6.0:
            for wx in (-w * 0.30, w * 0.30):
                parts.append(box(1.1, 1.25, 0.14, wx, plinth_h + 1.55, fz + 0.04, 3))
                parts.append(box(1.35, 0.14, 0.42, wx, plinth_h + 2.24, fz + 0.18, 1))

    # Upper floor windows, chhajjas, balconies (front +Z and back -Z + sides)
    start_f = 1 if (shopfront or stilt or not shed) else 1
    if not shed:
        for fl in range(start_f, floors):
            wy = plinth_h + fl * fh + 1.45
            # Stringcourse / drip-eave cornice band
            parts.append(box(w + 0.32, 0.18, d + 0.32, 0, plinth_h + fl * fh + 0.05, 0, 1))
            n_win = 3 if w >= 9.5 else (2 if w >= 6.0 else 1)
            xs = [0.0] if n_win == 1 else ([-w * 0.26, w * 0.26] if n_win == 2 else [-w * 0.32, 0.0, w * 0.32])
            for wx in xs:
                # Front carved wood frame + glowing window + sandstone sill + chhajja sunshade
                parts.append(box(1.36, 1.50, 0.10, wx, wy, fz + 0.03, 4))
                parts.append(box(1.12, 1.28, 0.14, wx, wy, fz + 0.06, 3))
                parts.append(box(1.48, 0.14, 0.50, wx, wy + 0.80, fz + 0.24, 1))
                parts.append(box(1.40, 0.12, 0.26, wx, wy - 0.78, fz + 0.12, 2))
                # Rear glowing window + chhajja
                parts.append(box(1.12, 1.25, 0.14, wx, wy, -fz - 0.04, 3))
                parts.append(box(1.34, 0.12, 0.36, wx, wy + 0.70, -fz - 0.16, 1))
            # Side windows + hoods (1 per floor on +X and -X)
            if d >= 5.5:
                parts.append(box(0.14, 1.22, 1.12, w / 2 + 0.04, wy, 0, 3))
                parts.append(box(0.36, 0.12, 1.34, w / 2 + 0.16, wy + 0.68, 0, 1))
                parts.append(box(0.14, 1.22, 1.12, -w / 2 - 0.04, wy, 0, 3))
                parts.append(box(0.36, 0.12, 1.34, -w / 2 - 0.16, wy + 0.68, 0, 1))
            # Open Jaipur sandstone + wrought-iron balcony (NO solid black slabs!)
            if fl == 1 or (floors >= 4 and fl == 3):
                bw = min(w * 0.64, 5.4)
                by = plinth_h + fl * fh + 0.08
                # Sandstone balcony deck + brackets
                parts.append(box(bw, 0.20, 1.08, 0, by, fz + 0.54, 1))
                # Low carved sandstone dwarf parapet (0.48m) + slim iron top rail (0.08m) + corner pillars
                parts.append(box(bw, 0.48, 0.14, 0, by + 0.34, fz + 1.00, 2))
                parts.append(box(bw, 0.07, 0.08, 0, by + 0.92, fz + 1.00, 7))
                parts.append(box(0.24, 0.92, 0.24, -bw / 2 + 0.12, by + 0.54, fz + 0.96, 1))
                parts.append(box(0.24, 0.92, 0.24, bw / 2 - 0.12, by + 0.54, fz + 0.96, 1))
                parts.append(box(0.12, 0.50, 0.96, -bw / 2 + 0.06, by + 0.34, fz + 0.54, 2))
                parts.append(box(0.12, 0.50, 0.96, bw / 2 - 0.06, by + 0.34, fz + 0.54, 2))

        # Vertical sandstone corner pilasters for authentic Jaipur facade articulation
        pil_h = (floors - (1 if stilt else 0)) * fh
        pil_y = plinth_h + (fh if stilt else 0.0) + pil_h / 2
        for px in (-w / 2 + 0.12, w / 2 - 0.12):
            for pz in (-d / 2 + 0.12, d / 2 - 0.12):
                parts.append(box(0.32, pil_h, 0.32, px, pil_y, pz, 2))
        # Roof cornice + 4 parapet walls + corner coping finials
        parts.append(box(w + 0.48, 0.26, d + 0.48, 0, total_h + 0.10, 0, 2))
        par_h = 0.92
        par_y = total_h + 0.22 + par_h / 2
        parts.append(box(w, par_h, 0.24, 0, par_y, d / 2 - 0.12, 0))
        parts.append(box(w, par_h, 0.24, 0, par_y, -d / 2 + 0.12, 0))
        parts.append(box(0.24, par_h, d - 0.48, w / 2 - 0.12, par_y, 0, 0))
        parts.append(box(0.24, par_h, d - 0.48, -w / 2 + 0.12, par_y, 0, 0))
        # Jaipur Kangura crenellated parapet merlons along front roofline (stays inside bbox!)
        n_merl = max(3, int(w / 1.45))
        for mi in range(n_merl):
            mx = -w / 2 + 0.55 + (w - 1.1) * (mi / max(1, n_merl - 1))
            parts.append(box(0.56, 0.34, 0.22, mx, par_y + par_h / 2 + 0.17, d / 2 - 0.12, 2))
        # Carved sandstone Jharokha projecting bay crown on floor 2+ (adds Jaipur heritage depth!)
        if floors >= 2 and w >= 6.5:
            jy = plinth_h + fh + 1.45
            # Twin sandstone corbel brackets under central balcony/bay
            parts.append(box(0.24, 0.42, 0.55, -0.95, jy - 1.05, fz + 0.28, 1))
            parts.append(box(0.24, 0.42, 0.55,  0.95, jy - 1.05, fz + 0.28, 1))
            # Outdoor AC compressor unit mounted neatly beside top-floor window
            ac_y = plinth_h + (floors - 1) * fh + 0.72
            parts.append(box(0.76, 0.52, 0.32, w / 2 - 0.85, ac_y, fz + 0.18, 2))
            parts.append(box(0.38, 0.36, 0.06, w / 2 - 0.96, ac_y, fz + 0.35, 7))
        # Rooftop stair mumty + blue sintex tank
        if floors >= 2:
            parts.append(box(2.1, 2.2, 2.2, -w * 0.22, total_h + 1.22, -d * 0.18, 2))
            parts.append(box(2.35, 0.18, 2.45, -w * 0.22, total_h + 2.38, -d * 0.18, 1))
            parts.append(cyl(0.55, 0.55, 1.15, w * 0.24, total_h + 0.80, -d * 0.22, 10, seg=8))
        # Kothi corner rooftop chhatri
        if kothi:
            cx, cz = w * 0.32, d * 0.24
            cy = total_h + 0.22
            for dx in (-0.75, 0.75):
                for dz in (-0.75, 0.75):
                    parts.append(cyl(0.11, 0.12, 2.1, cx + dx, cy + 1.05, cz + dz, 1, seg=6))
            parts.append(box(1.9, 0.22, 1.9, cx, cy + 2.18, cz, 1))
            parts.append(sphere(0.95, 0.72, 0.95, cx, cy + 2.65, cz, 2, seg=8))

    lod1 = [
        box(w + 0.3, plinth_h, d + 0.3, 0, plinth_h / 2, 0, 1),
        box(w, floors * fh + (0.9 if not shed else 0.2), d, 0, plinth_h + (floors * fh + 0.9) / 2, 0, 0),
    ]
    lod2 = [box(w, total_h + 0.6, d, 0, (total_h + 0.6) / 2, 0, 0)]
    save_recipe(
        rid, label,
        ["building", "architecture", "class:hero"],
        std_bldg_mats(), parts, lod1, lod2,
        f"Solid 3D Jaipur {label} with grounded plinth, emissive night windows, chhajjas, and parapet roof.",
        variants=bldg_variants(),
    )


def make_landmarks():
    # 1. Karbala Masjid (18m x 14m x 17.5m)
    m_mats = [
        {"tex": "handmade_p5w7/makrana_marble_ashlar", "color": "#f3efe6", "roughness": 0.45, "metalness": 0.05},  # 0: white marble
        {"tex": "handmade_p5w7/karauli_sandstone_ashlar", "color": "#b86452", "roughness": 0.82, "metalness": 0.0}, # 1: red sandstone
        {"tex": "handmade_p5w7/dholpur_sandstone_carved", "color": "#dfb8a2", "roughness": 0.80, "metalness": 0.0}, # 2: carved trim
        {"tex": "theme/metal_brass_aged", "color": "#d8a840", "roughness": 0.30, "metalness": 0.85},                # 3: gold finial
        {"tex": "handmade_p5w7/warm_window_glass", "color": "#ffda85", "roughness": 0.25, "metalness": 0.1,
         "emissive": "#ffaa33", "emissiveIntensity": 1.45},                                                         # 4: warm sanctuary glow
        {"tex": "theme/stone_marble_green_veined", "color": "#2f6b4e", "roughness": 0.45, "metalness": 0.05},       # 5: green accent band
    ]
    p = [
        # Raised plinth + entry steps
        box(18.6, 1.1, 14.6, 0, 0.55, 0, 1),
        box(6.5, 0.45, 2.2, 0, 0.225, 8.2, 2),
        box(5.6, 0.85, 1.3, 0, 0.425, 7.6, 2),
        # Solid prayer hall body
        box(16.8, 7.4, 12.6, 0, 1.1 + 3.7, 0, 0),
        # Red sandstone dado & horizontal band
        box(17.1, 1.4, 12.9, 0, 1.1 + 0.7, 0, 1),
        box(17.2, 0.42, 13.0, 0, 1.1 + 7.4, 0, 1),
        # Parapet merlons band
        box(16.8, 0.9, 0.45, 0, 9.15, 6.1, 0),
        box(16.8, 0.9, 0.45, 0, 9.15, -6.1, 0),
        # Grand central Pishtaq portal (+Z)
        box(6.6, 9.8, 1.4, 0, 1.1 + 4.9, 6.4, 1),
        box(5.6, 8.8, 1.5, 0, 1.1 + 4.4, 6.45, 0),
        box(3.8, 6.2, 0.35, 0, 1.1 + 3.1, 7.12, 4),  # glowing recessed iwan
        box(6.9, 0.4, 1.7, 0, 11.0, 6.4, 5),         # green tile crown
        # Flanking arched bays (+Z)
        box(2.4, 4.4, 0.25, -5.4, 1.1 + 2.2, 6.32, 4),
        box(2.4, 4.4, 0.25, 5.4, 1.1 + 2.2, 6.32, 4),
        # Central grand onion dome + drum + golden finial
        cyl(3.4, 3.6, 1.5, 0, 9.3, 0, 1, seg=12),
        sphere(3.65, 3.3, 3.65, 0, 12.4, 0, 0, seg=12),
        cone(0.55, 1.4, 0, 16.0, 0, 3, seg=8),
        # Two flanking domes
        cyl(1.9, 2.0, 1.0, -5.2, 9.0, 0, 1, seg=10),
        sphere(2.1, 1.9, 2.1, -5.2, 10.9, 0, 0, seg=10),
        cone(0.32, 0.9, -5.2, 13.0, 0, 3, seg=8),
        cyl(1.9, 2.0, 1.0, 5.2, 9.0, 0, 1, seg=10),
        sphere(2.1, 1.9, 2.1, 5.2, 10.9, 0, 0, seg=10),
        cone(0.32, 0.9, 5.2, 13.0, 0, 3, seg=8),
    ]
    # 4 corner minarets with glowing lantern crowns
    for mx in (-8.2, 8.2):
        for mz in (-6.0, 6.0):
            p.append(cyl(0.85, 1.05, 12.2, mx, 1.1 + 6.1, mz, 0, seg=10))
            p.append(cyl(1.12, 1.12, 0.35, mx, 10.2, mz, 1, seg=10))
            p.append(cyl(1.08, 1.08, 0.35, mx, 13.4, mz, 1, seg=10))
            p.append(cyl(0.68, 0.68, 1.4, mx, 14.2, mz, 4, seg=8))
            p.append(sphere(0.85, 0.85, 0.85, mx, 15.3, mz, 0, seg=8))
            p.append(cone(0.18, 0.7, mx, 16.4, mz, 3, seg=6))
    save_recipe(
        "handmade_p5w7.landmark.karbala_masjid.a", "Karbala Masjid Prayer Hall & Minarets",
        ["landmark", "heritage", "mosque", "class:hero"], m_mats, p,
        [box(17.5, 8.8, 13.5, 0, 4.4, 0, 0), sphere(3.6, 3.2, 3.6, 0, 12.2, 0, 0, seg=8)],
        [box(17.5, 9.5, 13.5, 0, 4.75, 0, 0)],
        "Full 3D Karbala Masjid with raised plinth, pishtaq portal, 3 marble domes, and 4 corner minarets."
    )

    # 2. Bangali Baba Temple (14m x 12m x 15.5m)
    t_mats = [
        {"tex": "handmade_p5w7/karauli_sandstone_ashlar", "color": "#c66c54", "roughness": 0.82, "metalness": 0.0}, # 0: red sandstone
        {"tex": "handmade_p5w7/dholpur_sandstone_carved", "color": "#e5bda4", "roughness": 0.78, "metalness": 0.0}, # 1: pink-buff carved
        {"tex": "handmade_p5w7/makrana_marble_ashlar", "color": "#f4efe4", "roughness": 0.42, "metalness": 0.05},  # 2: marble steps/pillars
        {"tex": "theme/metal_brass_aged", "color": "#e0ae3c", "roughness": 0.28, "metalness": 0.88},                # 3: kalasha gold
        {"tex": "handmade_p5w7/warm_window_glass", "color": "#ffd26a", "roughness": 0.25, "metalness": 0.1,
         "emissive": "#ff9922", "emissiveIntensity": 1.6},                                                          # 4: glowing garbhagriha
        {"tex": "theme/fabric_striped_marigold_pink", "color": "#eb7b28", "roughness": 0.85, "metalness": 0.0},     # 5: saffron dhvaja flag
    ]
    tp = [
        # Stepped Jagati plinth
        box(14.4, 0.9, 12.4, 0, 0.45, 0, 0),
        box(12.8, 0.7, 10.8, 0, 1.25, 0, 1),
        box(4.8, 0.5, 2.2, 0, 0.25, 6.8, 2),
        box(4.0, 1.0, 1.3, 0, 0.5, 6.2, 2),
        # Sanctum (garbhagriha) solid core
        box(7.2, 5.2, 6.8, 0, 1.6 + 2.6, -1.4, 1),
        box(7.6, 0.5, 7.2, 0, 1.6 + 5.2, -1.4, 0),
        # Glowing sanctum doorway
        box(2.4, 3.4, 0.25, 0, 1.6 + 1.7, 2.05, 4),
        # Pillared Sabha-Mandapa (+Z front)
        box(8.8, 0.45, 4.2, 0, 1.6 + 4.4, 3.5, 0),
        sphere(2.2, 1.4, 2.2, 0, 7.2, 3.5, 1, seg=10),
        cone(0.35, 0.9, 0, 8.9, 3.5, 3, seg=8),
        # Stepped Nagara Shikhara spire
        box(6.2, 2.2, 5.8, 0, 8.1, -1.4, 1),
        box(5.0, 2.0, 4.6, 0, 10.2, -1.4, 0),
        box(3.8, 1.8, 3.5, 0, 12.1, -1.4, 1),
        box(2.5, 1.5, 2.4, 0, 13.7, -1.4, 0),
        cyl(1.15, 1.15, 0.65, 0, 14.8, -1.4, 1, seg=10),  # amalaka
        cone(0.5, 1.4, 0, 15.8, -1.4, 3, seg=8),          # golden kalasha
        box(0.08, 2.2, 0.08, 0, 17.2, -1.4, 3),           # flagstaff
        box(1.1, 0.55, 0.08, 0.55, 17.8, -1.4, 5),        # saffron flag
    ]
    for px in (-3.8, -1.4, 1.4, 3.8):
        tp.append(cyl(0.28, 0.32, 4.2, px, 1.6 + 2.1, 5.1, 2, seg=8))
    # Corner Urushringa miniature spires flanking the main Nagara shikhara
    for ux in (-2.5, 2.5):
        for uz in (-3.6, 0.8):
            tp.append(box(1.5, 2.6, 1.5, ux, 8.2, uz, 0))
            tp.append(cone(0.85, 1.8, ux, 10.4, uz, 1, seg=6))
            tp.append(cone(0.22, 0.65, ux, 11.55, uz, 3, seg=6))
    # Carved stone eaves & side arch niches on sanctum
    for sx in (1, -1):
        tp.append(box(0.25, 2.6, 1.8, sx * 3.65, 3.6, -1.4, 4))
        tp.append(box(0.65, 0.22, 2.4, sx * 3.85, 5.1, -1.4, 0))
    save_recipe(
        "handmade_p5w7.landmark.bangali_baba_temple.a", "Bangali Baba Temple & Nagara Shikhara",
        ["landmark", "heritage", "temple", "class:hero"], t_mats, tp,
        [box(12.5, 6.5, 10.5, 0, 3.25, 0, 1), cone(3.2, 8.5, 0, 11.0, -1.4, 0, seg=8)],
        [box(12.5, 7.0, 10.5, 0, 3.5, 0, 1)],
        "Full 3D Bangali Baba Temple with stepped red-sandstone jagati plinth, pillared mandapa, and Nagara shikhara."
    )

    # 3. Pratap Celebrity Wax Museum (20m x 14m x 13.5m — full 4-sided Jaipur Heritage Palace!)
    w_mats = std_bldg_mats("handmade_p5w7/jaipur_pink_plaster", "#de8a78",
                           "handmade_p5w7/dholpur_sandstone_carved", "#eed4c0")
    wp = [
        # Stepped sandstone plinth & grand entrance stairs
        box(20.6, 0.90, 14.6, 0, 0.45, 0, 1),
        box(7.8, 0.45, 2.1, 0, 0.225, 8.1, 1),
        # Main palace volume
        box(19.6, 9.2, 13.4, 0, 0.90 + 4.6, 0, 0),
        # Horizontal sandstone stringcourses & top cornice
        box(20.1, 0.28, 13.9, 0, 5.4, 0, 1),
        box(20.3, 0.42, 14.1, 0, 10.2, 0, 2),
        # Central projecting royal portico (+Z front)
        box(8.2, 9.8, 2.2, 0, 0.90 + 4.9, 7.2, 0),
        box(8.7, 0.45, 2.7, 0, 10.85, 7.2, 2),
        # Backlit marquee sign & glowing grand arched entrance
        box(7.4, 1.15, 0.25, 0, 5.2, 8.38, 9),
        box(4.4, 3.6, 0.25, 0, 0.90 + 1.8, 8.32, 3),
        # Front upper arched jharokha gallery
        box(6.6, 0.25, 0.95, 0, 6.2, 8.65, 1),
        box(6.6, 0.85, 0.16, 0, 6.65, 9.04, 2),
    ]
    # Vertical cream corner pilasters & mid-wall piers on ALL 4 sides
    for px in (-9.65, -4.6, 4.6, 9.65):
        for pz in (-6.55, 6.55):
            wp.append(box(0.42, 9.2, 0.42, px, 5.5, pz, 2))
    # Front & Rear illuminated arched windows with chhajja eaves (2 floors)
    for wy in (3.1, 7.5):
        for wx in (-7.2, -4.8, 4.8, 7.2):
            wp.append(box(1.55, 2.05, 0.16, wx, wy, 6.75, 4))
            wp.append(box(1.28, 1.78, 0.20, wx, wy, 6.79, 3))
            wp.append(box(1.85, 0.18, 0.55, wx, wy + 1.12, 6.96, 1))
            # Rear facade windows
            wp.append(box(1.35, 1.75, 0.18, wx, wy, -6.75, 3))
            wp.append(box(1.75, 0.16, 0.48, wx, wy + 1.05, -6.92, 1))
        # SIDE FACADES (+X and -X) — full Jaipur jharokha bays & arched windows (ZERO blank walls!)
        for wz in (-4.0, 0.0, 4.0):
            for sx in (1, -1):
                wp.append(box(0.16, 2.05, 1.55, sx * 9.85, wy, wz, 4))
                wp.append(box(0.20, 1.78, 1.28, sx * 9.89, wy, wz, 3))
                wp.append(box(0.55, 0.18, 1.85, sx * 10.06, wy + 1.12, wz, 1))
                wp.append(box(0.32, 0.16, 1.65, sx * 9.96, wy - 1.02, wz, 2))
    # Rooftop Kangura parapet merlons on all 4 sides
    for mx in (-8.4, -6.0, -3.6, -1.2, 1.2, 3.6, 6.0, 8.4):
        wp.append(box(0.75, 0.65, 0.28, mx, 10.75, 6.65, 2))
        wp.append(box(0.75, 0.65, 0.28, mx, 10.75, -6.65, 2))
    for mz in (-4.8, -2.4, 0.0, 2.4, 4.8):
        wp.append(box(0.28, 0.65, 0.75, 9.65, 10.75, mz, 2))
        wp.append(box(0.28, 0.65, 0.75, -9.65, 10.75, mz, 2))
    # 4 corner domed Jaipur Chhatri pavilions on roof
    for cx in (-7.6, 7.6):
        for cz in (-4.8, 4.8):
            for dx in (-0.85, 0.85):
                for dz in (-0.85, 0.85):
                    wp.append(cyl(0.12, 0.14, 2.4, cx + dx, 11.6, cz + dz, 2, seg=6))
            wp.append(box(2.2, 0.25, 2.2, cx, 12.9, cz, 1))
            wp.append(sphere(1.08, 0.88, 1.08, cx, 13.7, cz, 2, seg=8))
    save_recipe(
        "handmade_p5w7.landmark.wax_museum.a", "Pratap Celebrity Wax Museum Palace",
        ["landmark", "museum", "commercial", "class:hero"], w_mats, wp,
        [box(20.0, 10.5, 14.0, 0, 5.25, 0, 0)],
        [box(20.0, 10.5, 14.0, 0, 5.25, 0, 0)],
        "Full 4-sided Jaipur-pink heritage palace for Pratap Celebrity Wax Museum with jharokha bays, kangura parapet, marquee, portico, and 4 corner chhatris."
    )

    # 4. Astrological Museum (16m x 13m x 11.5m)
    a_mats = std_bldg_mats("handmade_p5w7/ochre_haveli_plaster", "#d99d66",
                           "handmade_p5w7/karauli_sandstone_ashlar", "#b96452")
    ap = [
        box(16.6, 0.85, 13.6, 0, 0.425, 0, 1),
        box(15.6, 7.6, 12.4, 0, 0.85 + 3.8, 0, 0),
        box(16.0, 0.38, 12.8, 0, 8.6, 0, 1),
        # Central observatory dome
        cyl(3.0, 3.2, 1.1, 0, 9.2, -0.8, 2, seg=10),
        sphere(3.1, 2.5, 3.1, 0, 11.2, -0.8, 2, seg=10),
        # Jantar-Mantar-inspired rooftop Samrat Yantra sundial gnomon
        box(0.55, 2.8, 3.8, 4.6, 10.0, 2.4, 1, rot=[-27, 0, 0]),
        box(3.4, 0.45, 3.6, 4.6, 8.85, 2.4, 2),
        # Illuminated gallery facade bays
        box(5.6, 0.85, 0.22, 0, 4.8, 6.32, 9),
    ]
    for wx in (-5.0, -2.0, 2.0, 5.0):
        ap.append(box(1.5, 2.1, 0.16, wx, 2.6, 6.24, 3))
        ap.append(box(1.5, 1.9, 0.16, wx, 6.5, 6.24, 3))
    # Corner pilasters, Kangura parapet & twin rooftop observatory chhatris
    for px in (-7.65, 7.65):
        for pz in (-6.05, 6.05):
            ap.append(box(0.42, 7.6, 0.42, px, 4.65, pz, 2))
    for wy in (2.8, 6.0):
        for wz in (-3.2, 3.2):
            for sx in (1, -1):
                ap.append(box(0.18, 1.65, 1.35, sx * 7.85, wy, wz, 3))
                ap.append(box(0.48, 0.16, 1.65, sx * 8.0, wy + 0.96, wz, 1))
    for cx in (-5.6, 5.6):
        for dx in (-0.7, 0.7):
            for dz in (-0.7, 0.7):
                ap.append(cyl(0.10, 0.12, 2.0, cx + dx, 9.8, -4.2 + dz, 2, seg=6))
        ap.append(box(1.85, 0.22, 1.85, cx, 10.9, -4.2, 1))
        ap.append(sphere(0.88, 0.72, 0.88, cx, 11.55, -4.2, 2, seg=8))
    # Rooftop circular Ram Yantra stone ring
    ap.append(cyl(1.45, 1.45, 1.15, -4.4, 9.35, 2.6, 1, seg=10))
    save_recipe(
        "handmade_p5w7.landmark.astro_museum.a", "Astrological Museum & Observatory Pavilion",
        ["landmark", "museum", "heritage", "class:hero"], a_mats, ap,
        [box(16.0, 8.6, 13.0, 0, 4.3, 0, 0), sphere(3.0, 2.4, 3.0, 0, 11.0, -0.8, 2, seg=8)],
        [box(16.0, 9.0, 13.0, 0, 4.5, 0, 0)],
        "Astrological Museum off Amer Road with Jaipur ochre facade, observatory dome, and rooftop sundial gnomon."
    )

    # 5. Agog Group of Institutions (22m x 13m x 14.5m)
    g_mats = std_bldg_mats("handmade_p5w7/chuna_cream_plaster", "#ece2ce",
                           "handmade_p5w7/karauli_sandstone_ashlar", "#b86854")
    gp = [
        box(22.6, 0.75, 13.6, 0, 0.375, 0, 1),
        box(21.8, 11.4, 12.6, 0, 0.75 + 5.7, 0, 0),
        # Central projecting sandstone & glass atrium
        box(6.4, 12.2, 2.0, 0, 0.75 + 6.1, 6.8, 1),
        box(4.6, 9.2, 0.25, 0, 0.75 + 5.4, 7.82, 3),
        box(7.0, 0.95, 0.25, 0, 11.8, 7.9, 9),
        # Horizontal terracotta sun-breakers & classroom window bands across 3 floors
        box(22.2, 0.35, 13.0, 0, 12.3, 0, 1),
    ]
    for fl in range(3):
        wy = 0.75 + fl * 3.6 + 1.85
        gp.append(box(22.1, 0.22, 13.0, 0, 0.75 + fl * 3.6 + 0.15, 0, 1))
        for wx in (-8.2, -5.2, 5.2, 8.2):
            gp.append(box(2.1, 1.65, 0.16, wx, wy, 6.34, 3))
            gp.append(box(2.1, 1.65, 0.16, wx, wy, -6.34, 3))
    save_recipe(
        "handmade_p5w7.landmark.agog_campus.a", "Agog Group of Institutions Academic Block",
        ["landmark", "institution", "campus", "class:hero"], g_mats, gp,
        [box(22.0, 12.4, 13.0, 0, 6.2, 0, 0)],
        [box(22.0, 12.4, 13.0, 0, 6.2, 0, 0)],
        "3-storey institutional academic building for Agog Group of Institutions on Amer Road."
    )


def make_promenade_and_ground():
    # 1. Man Sagar South Promenade Balustrade & Stepped Sandstone Retaining Wall (12m span)
    pmats = [
        {"tex": "handmade_p5w7/karauli_sandstone_ashlar", "color": "#ba6654", "roughness": 0.82, "metalness": 0.0},
        {"tex": "handmade_p5w7/dholpur_sandstone_carved", "color": "#dfbaa4", "roughness": 0.78, "metalness": 0.0},
        {"tex": "handmade_p5w7/jaipur_plaza_paver", "color": "#cf9c84", "roughness": 0.85, "metalness": 0.0},
    ]
    pp = [
        # Lower stepped water-edge retaining apron
        box(12.0, 0.75, 2.8, 0, 0.375, 0, 0),
        box(12.0, 0.55, 2.2, 0, 1.025, 0.25, 0),
        # Upper paved walkway deck
        box(12.0, 0.22, 2.4, 0, 1.40, 0.25, 2),
        # Carved sandstone balustrade rail + coping along lake edge (-Z)
        box(12.0, 0.16, 0.32, 0, 2.28, -0.78, 1),
        box(12.0, 0.18, 0.34, 0, 1.60, -0.78, 1),
        # Balustrade piers
        box(0.55, 1.05, 0.55, -5.72, 2.02, -0.78, 0),
        box(0.55, 1.05, 0.55, 0.0, 2.02, -0.78, 0),
        box(0.55, 1.05, 0.55, 5.72, 2.02, -0.78, 0),
        # Vertical balusters
    ]
    for bx in (-4.4, -3.0, -1.5, 1.5, 3.0, 4.4):
        pp.append(box(0.22, 0.58, 0.22, bx, 1.94, -0.78, 1))
    save_recipe(
        "handmade_p5w7.promenade.wall_balustrade.a", "Man Sagar South Sandstone Promenade Retaining Wall",
        ["promenade", "heritage", "waterfront", "class:detail"], pmats, pp,
        [box(12.0, 1.5, 2.6, 0, 0.75, 0, 0), box(12.0, 0.85, 0.35, 0, 1.92, -0.78, 1)],
        [box(12.0, 2.2, 2.6, 0, 1.1, 0, 0)],
        "Continuous dressed Karauli & Dholpur sandstone retaining wall and balustrade continuing z08 lakefront seam."
    )

    # 2. Compound wall span (8m x 0.45m x 2.3m)
    cmats = [
        {"tex": "handmade_p5w7/chuna_cream_plaster", "color": "#e5d8c2", "roughness": 0.85, "metalness": 0.0},
        {"tex": "handmade_p5w7/karauli_sandstone_ashlar", "color": "#b86856", "roughness": 0.84, "metalness": 0.0},
    ]
    cp = [
        box(8.0, 0.45, 0.48, 0, 0.225, 0, 1),
        box(7.8, 1.65, 0.36, 0, 1.275, 0, 0),
        box(8.05, 0.16, 0.46, 0, 2.18, 0, 1),
        box(0.56, 2.35, 0.56, -3.82, 1.175, 0, 1),
        box(0.56, 2.35, 0.56, 3.82, 1.175, 0, 1),
    ]
    save_recipe(
        "handmade_p5w7.wall.compound_span.a", "Jaipur Plastered Compound Wall 8m Span",
        ["wall", "compound", "class:default"], cmats, cp,
        [box(8.0, 2.25, 0.46, 0, 1.125, 0, 0)],
        [box(8.0, 2.25, 0.46, 0, 1.125, 0, 0)],
        "Grounded 8m Jaipur compound wall with sandstone plinth, piers, and coping.",
        variants=[
            {"name": "chuna_cream", "partColors": ["#e5d8c2", "#b86856"]},
            {"name": "jaipur_pink", "partColors": ["#d48d7c", "#b86856"]},
            {"name": "ochre", "partColors": ["#d8aa6e", "#b86856"]},
        ]
    )

    # 3. Dressed Sandstone Plaza Paver Slab (12m x 12m x 0.16m)
    gmats = [
        {"tex": "handmade_p5w7/jaipur_plaza_paver", "color": "#d4a48a", "roughness": 0.84, "metalness": 0.0},
        {"tex": "handmade_p5w7/karauli_sandstone_ashlar", "color": "#b46452", "roughness": 0.85, "metalness": 0.0},
    ]
    gp = [
        box(11.6, 0.16, 11.6, 0, 0.08, 0, 0),
        box(12.0, 0.18, 0.28, 0, 0.09, 5.86, 1),
        box(12.0, 0.18, 0.28, 0, 0.09, -5.86, 1),
        box(0.28, 0.18, 11.44, 5.86, 0.09, 0, 1),
        box(0.28, 0.18, 11.44, -5.86, 0.09, 0, 1),
    ]
    save_recipe(
        "handmade_p5w7.ground.plaza_paver.a", "Dressed Jaipur Sandstone Plaza Paver 12x12m",
        ["ground", "paving", "promenade", "class:default"], gmats, gp,
        [box(12.0, 0.16, 12.0, 0, 0.08, 0, 0)],
        [box(12.0, 0.16, 12.0, 0, 0.08, 0, 0)],
        "Kerbed 12x12m sandstone paving slab for promenade, temple/mosque forecourts, and bazaar squares.",
        variants=[
            {"name": "sandstone", "partColors": ["#d4a48a", "#b46452"]},
            {"name": "interlock", "partColors": ["#b8b0a6", "#8c7b70"]},
            {"name": "kota_stone", "partColors": ["#8b948c", "#74685e"]},
        ]
    )


def main():
    make_textures()
    make_building("handmade_p5w7.bldg.haveli_shop_2f.a", "2F Amer Rd Heritage Haveli Shophouse", 7.4, 6.8, 2, shopfront=True)
    make_building("handmade_p5w7.bldg.haveli_shop_3f.a", "3F Amer Rd Heritage Haveli Shophouse", 8.2, 7.2, 3, shopfront=True)
    make_building("handmade_p5w7.bldg.mohalla_house_2f.a", "2F Shankar Nagar Mohalla House", 6.6, 6.0, 2)
    make_building("handmade_p5w7.bldg.mohalla_house_3f.a", "3F Kagdiwara Mohalla Townhouse", 7.0, 6.4, 3)
    make_building("handmade_p5w7.bldg.narrow_townhouse_2f.a", "2F Narrow Gully Townhouse", 4.6, 5.0, 2)
    make_building("handmade_p5w7.bldg.stilt_apt_4f.a", "4F Parasrampuri Stilt Apartment Block", 10.8, 9.0, 4, stilt=True)
    make_building("handmade_p5w7.bldg.stilt_apt_5f.a", "5F Govind Nagar Apartment Tower", 11.8, 9.4, 5, stilt=True)
    make_building("handmade_p5w7.bldg.lake_kothi_2f.a", "2F Man Sagar Lakefront Kothi Villa", 10.2, 8.2, 2, kothi=True)
    make_building("handmade_p5w7.bldg.foothill_bungalow_1f.a", "1F Nahargarh Foothill Bungalow", 6.8, 5.6, 1)
    make_building("handmade_p5w7.bldg.workshop_shed_1f.a", "1F Stone Carving Workshop & Shed", 7.8, 6.2, 1, shed=True)
    make_landmarks()
    make_promenade_and_ground()
    print(f"Generated {len(list(TEX_DIR.glob('*.png')))} textures and {len(list(CAT_DIR.glob('*.json')))} recipes.")


if __name__ == "__main__":
    main()
