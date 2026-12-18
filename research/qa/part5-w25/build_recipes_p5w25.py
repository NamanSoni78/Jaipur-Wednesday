#!/usr/bin/env python3
"""Author 7 bespoke Part-5 W25 recipes for z30 (Statue Circle, Central Park, Tonk Road South)."""
import json
from pathlib import Path

REPO = Path("/dev/shm/jw/Jaipur-Wednesday")
OUT = REPO / "public/assets/objects/catalog/handmade_p5w25"
OUT.mkdir(parents=True, exist_ok=True)


def make_recipe(rid, label, tags, bbox, materials, variants, parts, light_emit=None):
    w, h, d = bbox
    doc = {
        "id": rid,
        "label": label,
        "category": "handmade_p5w25",
        "tags": list(tags),
        "bbox": [round(w, 3), round(h, 3), round(d, 3)],
        "materials": materials,
        "variants": variants,
        "parts": parts,
    }
    if light_emit:
        doc["lightEmit"] = light_emit
    p = OUT / f"{rid}.json"
    p.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"Wrote {p.name} ({len(parts)} parts, bbox={doc['bbox']})")


# 1. Kota & Pink Sandstone Civic Promenade Slab (6x0.08x6m)
make_recipe(
    "handmade_p5w25.plaza.kota_promenade.a",
    "Civic Garden Kota-Stone & Pink Sandstone Promenade Slab (6x6m)",
    ["handmade_p5w25", "plaza", "paving", "civic", "class:medium"],
    [6.0, 0.08, 6.0],
    [
        {"tex": "theme/stone_kota_green_polished", "color": "#64766a", "roughness": 0.58, "metalness": 0.0},
        {"tex": "theme/stone_sandstone_pink_carved", "color": "#d48d76", "roughness": 0.78, "metalness": 0.0},
        {"tex": "theme/ground_paver_interlock", "color": "#b8a898", "roughness": 0.82, "metalness": 0.0},
    ],
    [
        {"name": "kota_pink_border", "partColors": ["#64766a", "#d48d76", "#b8a898"]},
        {"name": "sandstone_warm", "partColors": ["#c89b7e", "#b05c48", "#d2b8a0"]},
        {"name": "civic_terrazzo", "partColors": ["#7e8a84", "#c88672", "#a89f94"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.03, 0.0], "size": [5.6, 0.06, 5.6], "mat": 0},
        {"op": "box", "pos": [0.0, 0.04, 2.86], "size": [6.0, 0.08, 0.28], "mat": 1},
        {"op": "box", "pos": [0.0, 0.04, -2.86], "size": [6.0, 0.08, 0.28], "mat": 1},
        {"op": "box", "pos": [2.86, 0.04, 0.0], "size": [0.28, 0.08, 5.44], "mat": 1},
        {"op": "box", "pos": [-2.86, 0.04, 0.0], "size": [0.28, 0.08, 5.44], "mat": 1},
        {"op": "box", "pos": [0.0, 0.065, 0.0], "size": [1.8, 0.015, 1.8], "mat": 2},
    ],
)

# 2. Statue Circle Heritage Uplight Bollard (0.46x1.35x0.46m)
# Note: cyl size = [rTop, rBot, height]; cone size = [radius, height]
make_recipe(
    "handmade_p5w25.lighting.statue_circle_uplight_ring.a",
    "Statue Circle Heritage Sandstone & Cast-Iron Uplight Bollard",
    ["handmade_p5w25", "lighting", "civic", "heritage", "class:detail"],
    [0.46, 1.35, 0.46],
    [
        {"tex": "theme/stone_sandstone_pink_carved", "color": "#d48d76", "roughness": 0.78, "metalness": 0.0},
        {"tex": "theme/metal_wrought_iron_dark", "color": "#222629", "roughness": 0.48, "metalness": 0.78},
        {
            "tex": "lights/glass_ribbed_a",
            "color": "#fff3d6",
            "roughness": 0.18,
            "metalness": 0.0,
            "emissive": "#ffca78",
            "emissiveIntensity": 3.2,
        },
        {"tex": "theme/metal_brass_aged", "color": "#c89d54", "roughness": 0.35, "metalness": 0.85},
    ],
    [
        {"name": "warm_amber_heritage", "partColors": ["#d48d76", "#222629", "#fff3d6", "#c89d54"]},
        {"name": "bronze_plaza", "partColors": ["#b87a66", "#3a2e24", "#ffe8b8", "#d4a85c"]},
        {"name": "park_green_iron", "partColors": ["#c88c78", "#233c2e", "#fff4d8", "#c89d54"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.12, 0.0], "size": [0.46, 0.24, 0.46], "mat": 0},
        {"op": "cyl", "pos": [0.0, 0.56, 0.0], "size": [0.10, 0.12, 0.64], "mat": 1},
        {"op": "cyl", "pos": [0.0, 0.90, 0.0], "size": [0.15, 0.14, 0.06], "mat": 3},
        {"op": "cyl", "pos": [0.0, 1.07, 0.0], "size": [0.13, 0.12, 0.28], "mat": 2},
        {"op": "cyl", "pos": [0.0, 1.24, 0.0], "size": [0.18, 0.18, 0.06], "mat": 1},
        {"op": "cone", "pos": [0.0, 1.31, 0.0], "size": [0.10, 0.08], "mat": 3},
    ],
    light_emit={"color": "#ffca78", "intensity": 2.4, "distance": 12.0, "pos": [0.0, 1.08, 0.0]},
)

# 3. Central Park Emerald Lawn Pad (10x0.06x10m)
make_recipe(
    "handmade_p5w25.park.emerald_lawn_pad.a",
    "Central Park Manicured Emerald Lawn Pad with Sandstone Edging (10x10m)",
    ["handmade_p5w25", "park", "lawn", "vegetation", "class:medium"],
    [10.0, 0.06, 10.0],
    [
        {"tex": "theme/ground_sandy_verge", "color": "#3d7a3c", "roughness": 0.92, "metalness": 0.0},
        {"tex": "theme/stone_sandstone_red_carved", "color": "#a85644", "roughness": 0.84, "metalness": 0.0},
        {"tex": "theme/ground_sandy_verge", "color": "#488944", "roughness": 0.92, "metalness": 0.0},
    ],
    [
        {"name": "monsoon_emerald", "partColors": ["#3d7a3c", "#a85644", "#488944"]},
        {"name": "winter_lush", "partColors": ["#4c8642", "#b46450", "#5a944c"]},
        {"name": "sunlit_botanical", "partColors": ["#568a44", "#c2745e", "#64984e"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.025, 0.0], "size": [9.6, 0.05, 9.6], "mat": 0},
        {"op": "box", "pos": [-2.4, 0.052, 0.0], "size": [2.2, 0.008, 9.4], "mat": 2},
        {"op": "box", "pos": [2.4, 0.052, 0.0], "size": [2.2, 0.008, 9.4], "mat": 2},
        {"op": "box", "pos": [0.0, 0.03, 4.9], "size": [10.0, 0.06, 0.2], "mat": 1},
        {"op": "box", "pos": [0.0, 0.03, -4.9], "size": [10.0, 0.06, 0.2], "mat": 1},
        {"op": "box", "pos": [4.9, 0.03, 0.0], "size": [0.2, 0.06, 9.6], "mat": 1},
        {"op": "box", "pos": [-4.9, 0.03, 0.0], "size": [0.2, 0.06, 9.6], "mat": 1},
    ],
)

# 4. Central Park Red-Terracotta Jogging Track Segment (3.2x0.08x8.0m)
make_recipe(
    "handmade_p5w25.park.jogging_track_seg.a",
    "Central Park Red-Terracotta Jogging Track Segment with Chuna Kerbs (3.2x8m)",
    ["handmade_p5w25", "park", "path", "civic", "class:medium"],
    [3.2, 0.08, 8.0],
    [
        {"tex": "theme/brick_herringbone_paving", "color": "#b45e48", "roughness": 0.85, "metalness": 0.0},
        {"tex": "theme/plaster_lime_white_fresh", "color": "#e8e2d4", "roughness": 0.82, "metalness": 0.0},
        {"tex": "theme/stone_sandstone_pink_carved", "color": "#c88672", "roughness": 0.80, "metalness": 0.0},
    ],
    [
        {"name": "terracotta_chuna", "partColors": ["#b45e48", "#e8e2d4", "#c88672"]},
        {"name": "sandstone_track", "partColors": ["#c2785e", "#ded6c6", "#b26a58"]},
        {"name": "weathered_brick", "partColors": ["#9e5240", "#d4ccb8", "#a86654"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.03, 0.0], "size": [2.76, 0.06, 8.0], "mat": 0},
        {"op": "box", "pos": [-1.49, 0.04, 0.0], "size": [0.22, 0.08, 8.0], "mat": 1},
        {"op": "box", "pos": [1.49, 0.04, 0.0], "size": [0.22, 0.08, 8.0], "mat": 1},
        {"op": "box", "pos": [0.0, 0.062, 0.0], "size": [0.12, 0.008, 7.6], "mat": 2},
    ],
)

# 5. Central Park / Civic Garden Sandstone Gate Arch (5.4x4.4x1.1m)
make_recipe(
    "handmade_p5w25.park.gate_arch_civic.a",
    "Central Park Jaipur-Pink Sandstone Civic Entrance Gate Arch",
    ["handmade_p5w25", "park", "gate", "heritage", "civic", "class:hero"],
    [5.4, 4.4, 1.1],
    [
        {"tex": "theme/stone_sandstone_pink_carved", "color": "#d48c76", "roughness": 0.78, "metalness": 0.0},
        {"tex": "theme/plaster_lime_white_fresh", "color": "#f0e8da", "roughness": 0.80, "metalness": 0.0},
        {"tex": "theme/stone_sandstone_red_carved", "color": "#a85242", "roughness": 0.82, "metalness": 0.0},
        {"tex": "theme/metal_wrought_iron_dark", "color": "#24282b", "roughness": 0.48, "metalness": 0.78},
        {
            "tex": "lights/glass_ribbed_a",
            "color": "#fff2d4",
            "roughness": 0.2,
            "metalness": 0.0,
            "emissive": "#ffca78",
            "emissiveIntensity": 3.0,
        },
    ],
    [
        {"name": "jaipur_civic_pink", "partColors": ["#d48c76", "#f0e8da", "#a85242", "#24282b", "#fff2d4"]},
        {"name": "dholpur_heritage", "partColors": ["#c87e68", "#e8dfd0", "#964638", "#1e2428", "#ffe6b8"]},
        {"name": "park_royal", "partColors": ["#dc9680", "#f4ece0", "#b25c4c", "#20342a", "#fff4d6"]},
    ],
    [
        {"op": "box", "pos": [-2.2, 0.25, 0.0], "size": [0.95, 0.5, 0.95], "mat": 2},
        {"op": "box", "pos": [2.2, 0.25, 0.0], "size": [0.95, 0.5, 0.95], "mat": 2},
        {"op": "box", "pos": [-2.2, 1.85, 0.0], "size": [0.78, 2.7, 0.78], "mat": 0},
        {"op": "box", "pos": [2.2, 1.85, 0.0], "size": [0.78, 2.7, 0.78], "mat": 0},
        {"op": "box", "pos": [-2.2, 3.25, 0.0], "size": [0.88, 0.12, 0.88], "mat": 1},
        {"op": "box", "pos": [2.2, 3.25, 0.0], "size": [0.88, 0.12, 0.88], "mat": 1},
        {"op": "box", "pos": [0.0, 3.55, 0.0], "size": [5.4, 0.48, 0.72], "mat": 0},
        {"op": "box", "pos": [0.0, 3.86, 0.0], "size": [5.4, 0.14, 0.86], "mat": 1},
        {"op": "cone", "pos": [-2.2, 4.15, 0.0], "size": [0.34, 0.48], "mat": 2},
        {"op": "cone", "pos": [2.2, 4.15, 0.0], "size": [0.34, 0.48], "mat": 2},
        {"op": "box", "pos": [-1.72, 2.75, 0.42], "size": [0.24, 0.34, 0.24], "mat": 4},
        {"op": "box", "pos": [1.72, 2.75, 0.42], "size": [0.24, 0.34, 0.24], "mat": 4},
        {"op": "box", "pos": [0.0, 3.16, 0.0], "size": [3.6, 0.3, 0.1], "mat": 3},
    ],
    light_emit={"color": "#ffca78", "intensity": 3.0, "distance": 16.0, "pos": [0.0, 2.8, 0.5]},
)

# 6. C-Scheme / Civic Garden 6m Compound Wall (6.0x2.15x0.34m)
make_recipe(
    "handmade_p5w25.wall.cscheme_compound_6m.a",
    "C-Scheme Dressed Pink Sandstone & Chuna Compound Wall (6m Run)",
    ["handmade_p5w25", "wall", "compound", "civic", "class:medium"],
    [6.0, 2.15, 0.34],
    [
        {"tex": "theme/plaster_jaipur_pink_fresh", "color": "#d48d78", "roughness": 0.82, "metalness": 0.0},
        {"tex": "theme/stone_sandstone_red_carved", "color": "#a85644", "roughness": 0.84, "metalness": 0.0},
        {"tex": "theme/plaster_lime_white_fresh", "color": "#efe7d8", "roughness": 0.80, "metalness": 0.0},
    ],
    [
        {"name": "jaipur_pink_chuna", "partColors": ["#d48d78", "#a85644", "#efe7d8"]},
        {"name": "cream_bungalow", "partColors": ["#e2d4be", "#b87a62", "#f4efe4"]},
        {"name": "terracotta_heritage", "partColors": ["#c47662", "#8e4436", "#e8dfd0"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.18, 0.0], "size": [6.0, 0.36, 0.34], "mat": 1},
        {"op": "box", "pos": [0.0, 1.12, 0.0], "size": [5.92, 1.52, 0.26], "mat": 0},
        {"op": "box", "pos": [-2.82, 1.07, 0.0], "size": [0.36, 2.14, 0.34], "mat": 0},
        {"op": "box", "pos": [0.0, 1.07, 0.0], "size": [0.34, 2.14, 0.34], "mat": 0},
        {"op": "box", "pos": [2.82, 1.07, 0.0], "size": [0.36, 2.14, 0.34], "mat": 0},
        {"op": "box", "pos": [0.0, 1.92, 0.0], "size": [5.96, 0.08, 0.30], "mat": 2},
        {"op": "box", "pos": [0.0, 2.04, 0.0], "size": [6.0, 0.14, 0.34], "mat": 1},
    ],
)

# 7. Tonk Road Showroom Illuminated Pylon Totem (1.4x4.2x0.45m)
make_recipe(
    "handmade_p5w25.commercial.tonk_neon_totem.a",
    "Tonk Road Commercial Showroom Illuminated LED Pylon Totem (4.2m)",
    ["handmade_p5w25", "commercial", "signage", "lighting", "class:detail"],
    [1.4, 4.2, 0.45],
    [
        {"tex": "theme/metal_wrought_iron_dark", "color": "#262b30", "roughness": 0.42, "metalness": 0.75},
        {"tex": "theme/concrete_precast_clean", "color": "#8c8a84", "roughness": 0.80, "metalness": 0.0},
        {
            "tex": "lights/glass_ribbed_a",
            "color": "#fff4df",
            "roughness": 0.15,
            "metalness": 0.0,
            "emissive": "#ffb85c",
            "emissiveIntensity": 2.8,
        },
        {
            "tex": "lights/glass_ribbed_a",
            "color": "#d8f4ff",
            "roughness": 0.15,
            "metalness": 0.0,
            "emissive": "#6cd4ff",
            "emissiveIntensity": 2.4,
        },
    ],
    [
        {"name": "amber_cyan_showroom", "partColors": ["#262b30", "#8c8a84", "#fff4df", "#d8f4ff"]},
        {"name": "jaipur_maroon_gold", "partColors": ["#4c2228", "#968e84", "#ffe4a8", "#ffd080"]},
        {"name": "surya_medical_blue", "partColors": ["#1e3248", "#a0a4a8", "#e0f6ff", "#70d8ff"]},
    ],
    [
        {"op": "box", "pos": [0.0, 0.20, 0.0], "size": [1.4, 0.40, 0.45], "mat": 1},
        {"op": "box", "pos": [0.0, 2.30, 0.0], "size": [1.24, 3.80, 0.34], "mat": 0},
        {"op": "box", "pos": [0.0, 3.35, 0.0], "size": [1.04, 1.20, 0.38], "mat": 2},
        {"op": "box", "pos": [0.0, 1.85, 0.0], "size": [1.04, 1.10, 0.38], "mat": 3},
    ],
    light_emit={"color": "#ffd28a", "intensity": 2.5, "distance": 14.0, "pos": [0.0, 2.8, 0.3]},
)

print("All 7 handmade_p5w25 recipes regenerated.")
