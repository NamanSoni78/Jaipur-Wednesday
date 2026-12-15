#!/usr/bin/env python3
"""Generate 8 bespoke W8 hero architectural & ground recipes in public/assets/objects/catalog/handmade_p5w8/."""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "public/assets/objects/catalog/handmade_p5w8"
OUT.mkdir(parents=True, exist_ok=True)


def write_recipe(rec):
    path = OUT / f"{rec['id']}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"  wrote {rec['id']} ({len(rec['parts'])} parts)")


# 1. Gaitor Royal Marble & Sandstone Stepped Chabutra Plinth (11m x 1.38m x 11.9m)
def build_chabutra_plinth():
    parts = [
        {"op": "box", "pos": [0, 0.14, 0], "size": [11.0, 0.28, 11.0], "mat": 0},
        {"op": "box", "pos": [0, 0.38, 0], "size": [10.2, 0.22, 10.2], "mat": 2},
        {"op": "box", "pos": [0, 0.60, 0], "size": [9.6, 0.24, 9.6], "mat": 1},
        {"op": "box", "pos": [0, 0.75, 4.72], "size": [9.6, 0.08, 0.18], "mat": 1},
        {"op": "box", "pos": [0, 0.75, -4.72], "size": [9.6, 0.08, 0.18], "mat": 1},
        {"op": "box", "pos": [4.72, 0.75, 0], "size": [0.18, 0.08, 9.2], "mat": 1},
        {"op": "box", "pos": [-4.72, 0.75, 0], "size": [0.18, 0.08, 9.2], "mat": 1},
        {"op": "box", "pos": [0, 0.12, 5.7], "size": [2.8, 0.24, 0.5], "mat": 1},
        {"op": "box", "pos": [0, 0.32, 5.25], "size": [2.6, 0.20, 0.45], "mat": 1},
        {"op": "box", "pos": [0, 0.12, -5.7], "size": [2.8, 0.24, 0.5], "mat": 1},
        {"op": "box", "pos": [0, 0.32, -5.25], "size": [2.6, 0.20, 0.45], "mat": 1},
    ]
    for sx in (-4.6, 4.6):
        for sz in (-4.6, 4.6):
            parts.append({"op": "cyl", "pos": [sx, 0.94, sz], "size": [0.18, 0.22, 0.44], "seg": 8, "mat": 1})
            parts.append({"op": "sphere", "pos": [sx, 1.22, sz], "size": [0.16], "seg": 8, "mat": 3})
    write_recipe({
        "id": "handmade_p5w8.gaitor.chabutra_plinth",
        "label": "Gaitor Royal Makrana Marble Chabutra Plinth",
        "category": "handmade_p5w8",
        "tags": ["heritage", "gaitor", "marble", "plinth", "exterior", "class:hero"],
        "bbox": [11.0, 1.40, 11.9],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#d4858e", "roughness": 0.86, "metalness": 0.0},
            {"tex": "heritage/marble_makrana_a", "color": "#f3eee4", "roughness": 0.38, "metalness": 0.02},
            {"tex": "heritage/carved_lotus_band_a", "color": "#e5d5bc", "roughness": 0.72, "metalness": 0.0},
            {"tex": "heritage/brass_gilded_a", "color": "#d9a94e", "roughness": 0.32, "metalness": 0.82},
        ],
        "variants": [
            {"name": "makrana_pink", "partColors": ["#d4858e", "#f3eee4", "#e5d5bc", "#d9a94e"]},
            {"name": "aged_ivory", "partColors": ["#c47a74", "#ebe3d4", "#d9c8ae", "#c79440"]},
        ],
        "parts": parts,
        "lod1": parts[:7],
        "lod2": parts[:3],
        "anchors": {"top_center": [0, 0.72, 0]},
    })


# 2. Gaitor 8-Pillar Carved Makrana Marble Royal Chhatri Pavilion (5.8m x 7.46m x 5.8m)
def build_marble_chhatri():
    parts = [
        {"op": "cyl", "pos": [0, 0.18, 0], "size": [2.85, 2.9, 0.36], "seg": 8, "mat": 1},
        {"op": "cyl", "pos": [0, 0.50, 0], "size": [2.52, 2.55, 0.30], "seg": 8, "mat": 0},
        {"op": "cyl", "pos": [0, 0.76, 0], "size": [2.35, 2.35, 0.22], "seg": 8, "mat": 0},
    ]
    for k in range(8):
        ang = k * math.pi / 4.0 + math.pi / 8.0
        cx, cz = 1.95 * math.cos(ang), 1.95 * math.sin(ang)
        parts.append({"op": "box", "pos": [round(cx, 3), 0.98, round(cz, 3)], "size": [0.32, 0.22, 0.32], "mat": 0})
        parts.append({"op": "cyl", "pos": [round(cx, 3), 2.32, round(cz, 3)], "size": [0.11, 0.13, 2.48], "seg": 8, "mat": 0})
        parts.append({"op": "box", "pos": [round(cx, 3), 3.64, round(cz, 3)], "size": [0.36, 0.20, 0.36], "mat": 2})
    parts.extend([
        {"op": "cyl", "pos": [0, 3.88, 0], "size": [2.25, 2.25, 0.32], "seg": 8, "mat": 2},
        {"op": "cyl", "pos": [0, 4.10, 0], "size": [2.32, 2.82, 0.22], "seg": 8, "mat": 0},
        {"op": "cyl", "pos": [0, 4.38, 0], "size": [2.12, 2.15, 0.38], "seg": 8, "mat": 2},
        {"op": "cyl", "pos": [0, 4.78, 0], "size": [1.66, 1.72, 0.44], "seg": 12, "mat": 0},
        {"op": "sphere", "pos": [0, 5.55, 0], "size": [1.68], "seg": 12, "mat": 3},
        {"op": "cyl", "pos": [0, 6.42, 0], "size": [0.14, 0.78, 0.65], "seg": 10, "mat": 3},
        {"op": "cyl", "pos": [0, 6.82, 0], "size": [0.12, 0.34, 0.22], "seg": 10, "mat": 4},
        {"op": "sphere", "pos": [0, 7.05, 0], "size": [0.15], "seg": 8, "mat": 4},
        {"op": "cyl", "pos": [0, 7.28, 0], "size": [0.015, 0.05, 0.36], "seg": 6, "mat": 4},
        {"op": "box", "pos": [0, 1.02, 0], "size": [0.95, 0.30, 0.95], "mat": 2},
        {"op": "cyl", "pos": [0, 3.15, 0], "size": [0.10, 0.14, 0.32], "seg": 6, "mat": 5},
    ])
    lod1 = [
        {"op": "cyl", "pos": [0, 0.44, 0], "size": [2.4, 2.85, 0.88], "seg": 8, "mat": 1},
        {"op": "cyl", "pos": [0, 4.05, 0], "size": [2.3, 2.8, 0.45], "seg": 8, "mat": 0},
        {"op": "cyl", "pos": [0, 4.75, 0], "size": [1.65, 1.75, 0.50], "seg": 8, "mat": 2},
        {"op": "sphere", "pos": [0, 5.55, 0], "size": [1.68], "seg": 8, "mat": 3},
        {"op": "cyl", "pos": [0, 6.85, 0], "size": [0.05, 0.45, 0.95], "seg": 6, "mat": 4},
    ]
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        cx, cz = 1.95 * math.cos(ang), 1.95 * math.sin(ang)
        lod1.append({"op": "box", "pos": [round(cx, 3), 2.35, round(cz, 3)], "size": [0.28, 2.95, 0.28], "mat": 0})
    lod2 = [
        {"op": "box", "pos": [0, 0.44, 0], "size": [5.2, 0.88, 5.2], "mat": 1},
        {"op": "cyl", "pos": [0, 2.35, 0], "size": [2.1, 2.1, 2.95], "seg": 6, "mat": 0},
        {"op": "cyl", "pos": [0, 4.10, 0], "size": [2.3, 2.8, 0.45], "seg": 6, "mat": 2},
        {"op": "sphere", "pos": [0, 5.55, 0], "size": [1.65], "seg": 6, "mat": 3},
    ]
    write_recipe({
        "id": "handmade_p5w8.gaitor.marble_chhatri_pavilion",
        "label": "Gaitor Carved Makrana Marble 8-Pillar Royal Chhatri",
        "category": "handmade_p5w8",
        "tags": ["heritage", "gaitor", "chhatri", "marble", "hero", "exterior", "class:hero"],
        "bbox": [5.85, 7.50, 5.85],
        "materials": [
            {"tex": "heritage/marble_makrana_a", "color": "#f6f2ea", "roughness": 0.35, "metalness": 0.02},
            {"tex": "heritage/sandstone_pink_a", "color": "#d4858e", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/marble_carved_a", "color": "#efe8dc", "roughness": 0.44, "metalness": 0.02},
            {"tex": "heritage/dome_plaster_fluted_a", "color": "#f7f3ec", "roughness": 0.36, "metalness": 0.02},
            {"tex": "heritage/brass_gilded_a", "color": "#e2b250", "roughness": 0.28, "metalness": 0.86},
            {"tex": "heritage/brass_gilded_a", "color": "#ffcf78", "roughness": 0.25, "metalness": 0.2, "emissive": "#ffaa44", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "makrana_royal", "partColors": ["#f6f2ea", "#d4858e", "#efe8dc", "#f7f3ec", "#e2b250", "#ffcf78"]},
            {"name": "warm_sandstone", "partColors": ["#e8d8be", "#c97468", "#dfc9a6", "#f2e7d2", "#d8a444", "#ffbe66"]},
        ],
        "parts": parts,
        "lod1": lod1,
        "lod2": lod2,
        "anchors": {"lantern_glow": [0, 3.15, 0]},
    })


# 3. Gaitor Stepped Pink Sandstone & Marble Ghat Flight (12.2m x 2.6m x 6.2m)
def build_ghat_steps():
    parts = []
    for i in range(6):
        h = 1.62 - i * 0.26
        z = -2.5 + i * 1.0
        parts.append({"op": "box", "pos": [0, round(h * 0.5, 3), round(z, 3)], "size": [11.2, round(h, 3), 1.05], "mat": 0 if i % 2 == 0 else 1})
    for sx in (-5.75, 5.75):
        parts.append({"op": "box", "pos": [sx, 0.95, 0.0], "size": [0.5, 1.9, 6.0], "mat": 0})
        parts.append({"op": "box", "pos": [sx, 1.96, -2.65], "size": [0.7, 0.35, 0.7], "mat": 1})
        parts.append({"op": "cyl", "pos": [sx, 2.35, -2.65], "size": [0.11, 0.14, 0.45], "seg": 8, "mat": 2})
        parts.append({"op": "box", "pos": [sx, 1.05, 2.65], "size": [0.68, 0.32, 0.68], "mat": 1})
        parts.append({"op": "cyl", "pos": [sx, 1.40, 2.65], "size": [0.09, 0.12, 0.38], "seg": 8, "mat": 2})
    write_recipe({
        "id": "handmade_p5w8.gaitor.ghat_steps",
        "label": "Gaitor Royal Stepped Sandstone & Marble Ghat",
        "category": "handmade_p5w8",
        "tags": ["heritage", "gaitor", "ghat", "stairs", "exterior", "class:hero"],
        "bbox": [12.2, 2.60, 6.2],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#cf8086", "roughness": 0.85, "metalness": 0.0},
            {"tex": "heritage/marble_makrana_a", "color": "#eee7da", "roughness": 0.45, "metalness": 0.02},
            {"tex": "heritage/brass_gilded_a", "color": "#ffc666", "roughness": 0.3, "metalness": 0.5, "emissive": "#ff9e38", "emissiveIntensity": 1.8},
        ],
        "variants": [
            {"name": "gaitor_sandstone", "partColors": ["#cf8086", "#eee7da", "#ffc666"]},
            {"name": "baori_buff", "partColors": ["#c8a67a", "#e8dec8", "#ffb855"]},
        ],
        "parts": parts,
        "lod1": parts[:8],
        "lod2": parts[:6],
        "anchors": {"lamp_left": [-5.75, 2.45, -2.65], "lamp_right": [5.75, 2.45, -2.65]},
    })


# 4. Gaitor / Kishan Bagh Royal Kund Water Basin (15.2m x 0.78m x 13.2m)
def build_kund_basin():
    parts = [
        {"op": "box", "pos": [0, 0.24, -6.15], "size": [15.0, 0.48, 0.70], "mat": 0},
        {"op": "box", "pos": [0, 0.24, 6.15], "size": [15.0, 0.48, 0.70], "mat": 0},
        {"op": "box", "pos": [-7.15, 0.24, 0], "size": [0.70, 0.48, 11.6], "mat": 0},
        {"op": "box", "pos": [7.15, 0.24, 0], "size": [0.70, 0.48, 11.6], "mat": 0},
        {"op": "box", "pos": [0, 0.14, -5.55], "size": [13.6, 0.28, 0.55], "mat": 1},
        {"op": "box", "pos": [0, 0.14, 5.55], "size": [13.6, 0.28, 0.55], "mat": 1},
        {"op": "box", "pos": [-6.55, 0.14, 0], "size": [0.55, 0.28, 10.5], "mat": 1},
        {"op": "box", "pos": [6.55, 0.14, 0], "size": [0.55, 0.28, 10.5], "mat": 1},
        {"op": "box", "pos": [0, 0.20, 0], "size": [13.4, 0.12, 11.4], "mat": 2},
    ]
    for sx in (-7.15, 7.15):
        for sz in (-6.15, 6.15):
            parts.append({"op": "box", "pos": [sx, 0.62, sz], "size": [0.85, 0.30, 0.85], "mat": 1})
    write_recipe({
        "id": "handmade_p5w8.gaitor.kund_basin",
        "label": "Gaitor Royal Sandstone & Turquoise Water Kund Basin",
        "category": "handmade_p5w8",
        "tags": ["heritage", "gaitor", "baori", "water", "kund", "exterior", "class:hero"],
        "bbox": [15.2, 0.78, 13.2],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#cf8086", "roughness": 0.84, "metalness": 0.0},
            {"tex": "heritage/marble_makrana_a", "color": "#e9e1d2", "roughness": 0.50, "metalness": 0.0},
            {"color": "#216a78", "roughness": 0.12, "metalness": 0.18},
        ],
        "variants": [
            {"name": "gaitor_teal", "partColors": ["#cf8086", "#e9e1d2", "#216a78"]},
            {"name": "baori_emerald", "partColors": ["#c6a377", "#e3d8c2", "#1d5f62"]},
        ],
        "parts": parts,
        "lod1": parts[:9],
        "lod2": [parts[0], parts[1], parts[2], parts[3], parts[8]],
    })


# 5. Flush Dressed Jaipur Sandstone & Marble Courtyard Paving Slab (10m x 0.08m x 10m)
def build_courtyard_flagstone():
    parts = [
        {"op": "box", "pos": [0, 0.035, 0], "size": [10.0, 0.07, 10.0], "mat": 0},
        {"op": "box", "pos": [0, 0.072, 4.75], "size": [9.8, 0.012, 0.32], "mat": 1},
        {"op": "box", "pos": [0, 0.072, -4.75], "size": [9.8, 0.012, 0.32], "mat": 1},
        {"op": "box", "pos": [4.75, 0.072, 0], "size": [0.32, 0.012, 9.2], "mat": 1},
        {"op": "box", "pos": [-4.75, 0.072, 0], "size": [0.32, 0.012, 9.2], "mat": 1},
        {"op": "box", "pos": [0, 0.072, 0], "size": [2.2, 0.012, 2.2], "mat": 2},
    ]
    write_recipe({
        "id": "handmade_p5w8.gaitor.courtyard_flagstone",
        "label": "Flush Jaipur Sandstone & Marble Courtyard Paving (10x10m)",
        "category": "handmade_p5w8",
        "tags": ["ground", "paving", "courtyard", "gaitor", "exterior", "class:ground"],
        "bbox": [10.0, 0.08, 10.0],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#d6a498", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/marble_makrana_a", "color": "#ebe4d6", "roughness": 0.62, "metalness": 0.0},
            {"tex": "heritage/carved_lotus_band_a", "color": "#cfa08b", "roughness": 0.82, "metalness": 0.0},
        ],
        "variants": [
            {"name": "gaitor_sandstone", "partColors": ["#d6a498", "#ebe4d6", "#cfa08b"]},
            {"name": "warm_buff", "partColors": ["#d4b995", "#efe7d6", "#c6a57c"]},
        ],
        "parts": parts,
        "lod1": parts[:1],
        "lod2": parts[:1],
    })


# 6. Continuous Jaipur Terracotta-Pink & Sandstone Compound Wall (8.26m x 2.64m x 0.64m)
def build_compound_wall():
    parts = [
        {"op": "box", "pos": [0, 0.24, 0], "size": [8.0, 0.48, 0.52], "mat": 1},
        {"op": "box", "pos": [0, 1.32, 0], "size": [8.0, 1.68, 0.42], "mat": 0},
        {"op": "box", "pos": [0, 2.24, 0], "size": [8.0, 0.16, 0.50], "mat": 2},
        {"op": "box", "pos": [-3.85, 1.25, 0], "size": [0.46, 2.50, 0.56], "mat": 0},
        {"op": "box", "pos": [0.0, 1.25, 0], "size": [0.44, 2.50, 0.56], "mat": 0},
        {"op": "box", "pos": [3.85, 1.25, 0], "size": [0.46, 2.50, 0.56], "mat": 0},
        {"op": "box", "pos": [-3.85, 2.56, 0], "size": [0.54, 0.14, 0.62], "mat": 2},
        {"op": "box", "pos": [0.0, 2.56, 0], "size": [0.52, 0.14, 0.62], "mat": 2},
        {"op": "box", "pos": [3.85, 2.56, 0], "size": [0.54, 0.14, 0.62], "mat": 2},
    ]
    for mx in (-2.9, -1.9, -0.95, 0.95, 1.9, 2.9):
        parts.append({"op": "box", "pos": [mx, 2.42, 0], "size": [0.58, 0.22, 0.34], "mat": 0})
    write_recipe({
        "id": "handmade_p5w8.wall.jaipur_compound_8m",
        "label": "Continuous Jaipur Heritage Compound Wall (8m)",
        "category": "handmade_p5w8",
        "tags": ["walls_gates", "wall", "jaipur", "heritage", "exterior", "class:architecture"],
        "bbox": [8.26, 2.64, 0.64],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#d67b84", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/fort_rubble_a", "color": "#a88f76", "roughness": 0.94, "metalness": 0.0},
            {"tex": "heritage/lime_plaster_aged_a", "color": "#f0e8d8", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "jaipur_pink", "partColors": ["#d67b84", "#a88f76", "#f0e8d8"]},
            {"name": "ochre_haveli", "partColors": ["#d2a362", "#9e8870", "#f0e6d2"]},
            {"name": "terracotta_geru", "partColors": ["#b85e4c", "#8f7a66", "#eae0ce"]},
        ],
        "parts": parts,
        "lod1": parts[:6],
        "lod2": parts[:3],
    })


# 7. Aravalli Battered Quartzite & Sandstone Retaining Wall (8m x 3.28m x 1.48m)
def build_retaining_wall():
    parts = [
        {"op": "box", "pos": [0, 0.70, 0], "size": [8.0, 1.40, 1.05], "mat": 0},
        {"op": "box", "pos": [0, 1.90, -0.06], "size": [8.0, 1.05, 0.88], "mat": 0},
        {"op": "box", "pos": [0, 2.78, -0.10], "size": [8.0, 0.74, 0.56], "mat": 1},
        {"op": "box", "pos": [0, 3.20, -0.10], "size": [8.0, 0.14, 0.66], "mat": 2},
        {"op": "box", "pos": [-3.6, 1.15, 0.52], "size": [0.65, 2.30, 0.42], "mat": 0},
        {"op": "box", "pos": [0.0, 1.15, 0.52], "size": [0.65, 2.30, 0.42], "mat": 0},
        {"op": "box", "pos": [3.6, 1.15, 0.52], "size": [0.65, 2.30, 0.42], "mat": 0},
    ]
    write_recipe({
        "id": "handmade_p5w8.wall.retaining_terrace_8m",
        "label": "Aravalli Quartzite & Sandstone Retaining Wall (8m)",
        "category": "handmade_p5w8",
        "tags": ["walls_gates", "retaining_wall", "aravalli", "terrace", "exterior", "class:architecture"],
        "bbox": [8.0, 3.28, 1.48],
        "materials": [
            {"tex": "heritage/fort_rubble_a", "color": "#9d8870", "roughness": 0.95, "metalness": 0.0},
            {"tex": "heritage/sandstone_pink_a", "color": "#c98b7c", "roughness": 0.88, "metalness": 0.0},
            {"tex": "heritage/lime_plaster_aged_a", "color": "#e5dac6", "roughness": 0.86, "metalness": 0.0},
        ],
        "variants": [
            {"name": "aravalli_stone", "partColors": ["#9d8870", "#c98b7c", "#e5dac6"]},
            {"name": "fort_buff", "partColors": ["#a69276", "#c9a67a", "#ebe2cf"]},
        ],
        "parts": parts,
        "lod1": parts[:4],
        "lod2": parts[:2],
    })


# 8. Brahmapuri Bazaar Red-Sandstone & Granite Chowk Plaza Paving (10m x 0.076m x 10m)
def build_bazaar_plaza():
    parts = [
        {"op": "box", "pos": [0, 0.032, 0], "size": [10.0, 0.064, 10.0], "mat": 0},
        {"op": "box", "pos": [0, 0.055, 4.88], "size": [10.0, 0.04, 0.24], "mat": 1},
        {"op": "box", "pos": [0, 0.055, -4.88], "size": [10.0, 0.04, 0.24], "mat": 1},
    ]
    write_recipe({
        "id": "handmade_p5w8.bazaar.plaza_paving_10m",
        "label": "Brahmapuri Bazaar Red-Sandstone Chowk Paving (10x10m)",
        "category": "handmade_p5w8",
        "tags": ["ground", "paving", "bazaar", "plaza", "exterior", "class:ground"],
        "bbox": [10.0, 0.076, 10.0],
        "materials": [
            {"tex": "heritage/sandstone_pink_a", "color": "#c49488", "roughness": 0.90, "metalness": 0.0},
            {"tex": "roads/concrete_kerb_a", "color": "#9e988e", "roughness": 0.92, "metalness": 0.0},
        ],
        "variants": [
            {"name": "bazaar_redstone", "partColors": ["#c49488", "#9e988e"]},
            {"name": "kota_slate", "partColors": ["#9c998e", "#88847c"]},
        ],
        "parts": parts,
        "lod1": parts[:1],
        "lod2": parts[:1],
    })


def main():
    print("Building 8 handmade_p5w8 recipes...")
    build_chabutra_plinth()
    build_marble_chhatri()
    build_ghat_steps()
    build_kund_basin()
    build_courtyard_flagstone()
    build_compound_wall()
    build_retaining_wall()
    build_bazaar_plaza()
    print("Done.")


if __name__ == "__main__":
    main()
