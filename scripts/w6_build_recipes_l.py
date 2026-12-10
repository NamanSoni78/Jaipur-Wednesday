#!/usr/bin/env python3
"""w6_build_recipes_l.py — final 6 bonus objects (cross 320 comfortably)."""
import json
import math
from pathlib import Path

REPO = Path("/home/z/Jaipur-Wednesday")
CAT = REPO / "public/assets/objects/catalog/vegetation"

COUNT = {"n": 0}


def emit(recipe):
    assert recipe["category"] == "vegetation"
    (CAT / f"{recipe['id']}.json").write_text(json.dumps(recipe, indent=2) + "\n", encoding="utf-8")
    COUNT["n"] += 1


def leaf_mat(tex, color="#ffffff", rough=0.9):
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0,
            "alphaTest": 0.5, "side": "double"}


def texmat(tex, color="#ffffff", rough=0.9):
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0}


def flat(color, rough=0.9, extra=None):
    m = {"color": color, "roughness": rough, "metalness": 0.0}
    if extra:
        m.update(extra)
    return m


def card(w, h, x, y, z, ry=0, rx=0, mat=1):
    return {"op": "plane", "size": [round(w, 3), round(h, 3)],
            "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": [rx, ry, 0], "mat": mat}


# 1. gulmohar sapling street cell (guard + sapling + mud ring)
mats = [flat("#3f7f86", 0.6, {"metalness": 0.3}), texmat("vegetation/mud_ring_a", "#8a7862"),
        leaf_mat("vegetation/leaves_gulmohar_cutout")]
parts = [
    {"op": "lathe", "profile": [[0.03, 0.0], [0.2, 0.004], [0.32, 0.04], [0.42, 0.09], [0.4, 0.1]], "seg": 9, "mat": 1},
    {"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [0.16, 0.55, 0], "seg": 4, "mat": 0},
    {"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [-0.16, 0.55, 0], "seg": 4, "mat": 0},
    {"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [0, 0.55, 0.16], "rot": [90, 0, 0], "seg": 4, "mat": 0},
    {"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [0, 0.55, -0.16], "rot": [90, 0, 0], "seg": 4, "mat": 0},
    {"op": "tube", "path": [[0.14, 0.6, 0], [0, 0.6, 0.14], [-0.14, 0.6, 0], [0, 0.6, -0.14], [0.14, 0.6, 0]], "r": 0.004, "seg": 3, "mat": 0},
    {"op": "cyl", "size": [0.008, 0.012, 0.55], "pos": [0, 0.37, 0], "seg": 4, "mat": 1},
    card(0.5, 0.45, 0, 0.72, 0, mat=2),
    card(0.46, 0.4, 0, 0.7, 0, ry=90, mat=2),
]
emit({
    "id": "vegetation.street.sapling.cell", "label": "Street Sapling Cell (Guard + Mud Ring)",
    "category": "vegetation",
    "tags": ["vegetation", "street", "sapling", "guard", "mud_ring", "municipal", "class:default"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "new_planting", "partColors": ["#3f7f86", None, "#c8d8b0"]},
        {"name": "rusty_guard", "partColors": ["#8a5a3a", None, "#d0c8a0"]},
        {"name": "dry_ring", "partColors": [None, "#c0a888", "#e0d0a0"]},
    ],
    "parts": parts, "lod1": parts[:5], "lod2": [parts[6], parts[7]],
    "notes": ("Reference: the complete new street-tree cell the JDA digs on new "
              "roads — square mud watering ring + 4-post guard + sapling."),
})

# 2. winter jacaranda look-alike? NO — keep it real: siris sapling row with guards
mats = [flat("#c8b088", 0.7, {"metalness": 0.2}), leaf_mat("vegetation/leaves_silveroak_cutout", "#c8d4c8")]
parts = []
for i in range(3):
    x = (i - 1) * 2.2
    parts.append({"op": "cyl", "size": [0.01, 0.014, 0.9], "pos": [x, 0.45, 0], "seg": 4, "mat": 0})
    parts.append(card(0.4, 0.35, x, 0.85, 0, ry=i * 50, mat=1))
    parts.append(card(0.36, 0.3, x, 0.82, 0, ry=i * 50 + 80, mat=1))
emit({
    "id": "vegetation.street.sapling.row3", "label": "Sapling Row x3 (Staked)",
    "category": "vegetation",
    "tags": ["vegetation", "street", "sapling", "row", "staked", "new_road", "class:default"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "fresh", "partColors": [None, "#c8d4c8"]},
        {"name": "dusty", "partColors": [None, "#d8d4c0"]},
        {"name": "parched", "partColors": ["#b8a078", "#e0d0a0"]},
    ],
    "parts": parts, "lod1": parts[::2], "lod2": parts[:2],
    "notes": ("Reference: rope-tied saplings on new JDA sectors — green tape stakes "
              "and small crowns."),
})

# 3. bonzai-look potted ficus (the nursery display piece)
mats = [texmat("vegetation/terracotta_glaze_a", "#e8e4dc"), texmat("samples/bark_neem_a", "#a89880"),
        leaf_mat("vegetation/leaves_peepal_cutout", "#b0c8a0")]
parts = [
    {"op": "lathe", "profile": [[0.01, 0.0], [0.12, 0.004], [0.14, 0.04], [0.18, 0.08], [0.19, 0.1]], "seg": 8, "mat": 0},
    {"op": "cyl", "size": [0.015, 0.025, 0.22], "pos": [0, 0.2, 0], "rot": [0, 0, 10], "seg": 5, "mat": 1},
    {"op": "cyl", "size": [0.01, 0.015, 0.16], "pos": [-0.03, 0.28, 0.02], "rot": [0, 0, -38], "seg": 5, "mat": 1},
    {"op": "cyl", "size": [0.01, 0.015, 0.14], "pos": [0.05, 0.26, -0.01], "rot": [-15, 0, 34], "seg": 5, "mat": 1},
    card(0.3, 0.24, 0, 0.42, 0, mat=2),
    card(0.26, 0.2, 0, 0.4, 0, ry=65, mat=2),
]
emit({
    "id": "vegetation.pot.bonsai.ficus", "label": "Potted Bonsai Ficus (Nursery Display)",
    "category": "vegetation",
    "tags": ["vegetation", "bonsai", "ficus", "pot", "nursery", "display", "class:vegetation"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "trained", "partColors": [None, None, "#b0c8a0"]},
        {"name": "dusty_shop", "partColors": [None, None, "#d0c8a0"]},
    ],
    "parts": parts, "lod1": parts[:5], "lod2": parts[:2],
    "notes": ("Reference: the bonsai ficus row at fancy nurseries — twisted little "
              "trunk in a shallow glazed tray."),
})

# 4. rose arch (garden entry arch with climbing roses)
mats = [flat("#8a7a6a", 0.6, {"metalness": 0.5}), leaf_mat("vegetation/rose_bed_cutout")]
parts = [
    {"op": "cyl", "size": [0.018, 0.022, 2.2], "pos": [-0.75, 1.1, 0], "seg": 6, "mat": 0},
    {"op": "cyl", "size": [0.018, 0.022, 2.2], "pos": [0.75, 1.1, 0], "seg": 6, "mat": 0},
    {"op": "tube", "path": [[-0.75, 2.2, 0], [0, 2.5, 0], [0.75, 2.2, 0]], "r": 0.02, "seg": 5, "mat": 0},
    card(0.5, 0.9, -0.7, 1.7, 0, ry=90, mat=1),
    card(0.5, 0.9, 0.7, 1.7, 0, ry=90, mat=1),
    card(1.2, 0.4, 0, 2.35, 0, rx=12, mat=1),
]
emit({
    "id": "vegetation.garden.rose.arch", "label": "Rose Garden Arch",
    "category": "vegetation",
    "tags": ["vegetation", "rose", "arch", "garden", "entrance", "class:detail"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "red_rambler", "partColors": [None, "#e88888"]},
        {"name": "pink", "partColors": [None, "#f0a0b0"]},
        {"name": "white_climb", "partColors": [None, "#f0eee0"]},
    ],
    "parts": parts, "lod1": parts[:4], "lod2": parts[:3],
    "notes": ("Reference: the rose arch at garden entries — Ram Niwas and private "
              "lawns; climbers trained over a pipe arch. class:detail."),
})

# 5. kyari (herb bed) — tulsi + mint + coriander kitchen bed
mats = [texmat("vegetation/cement_pot_a", "#c8bfae"), leaf_mat("vegetation/tulsi_plant_a"),
        leaf_mat("vegetation/weeds_crack_cutout", "#b8d898")]
parts = [
    {"op": "box", "size": [1.2, 0.18, 0.6], "pos": [0, 0.09, 0], "mat": 0},
]
xs = [-0.42, -0.14, 0.14, 0.42]
for i, x in enumerate(xs):
    m = 1 if i % 2 == 0 else 2
    parts.append(card(0.24, 0.24, x, 0.28, 0, ry=i * 45, mat=m))
    parts.append(card(0.2, 0.2, x, 0.26, 0, ry=i * 45 + 70, mat=m))
emit({
    "id": "vegetation.kitchen.kyari", "label": "Kitchen Herb Kyari (Tulsi-Mint Bed)",
    "category": "vegetation",
    "tags": ["vegetation", "kitchen", "herb", "kyari", "garden", "class:default"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "fresh_herbs", "partColors": [None, "#b8d8a0", "#b8d8a0"]},
        {"name": "dusty", "partColors": [None, "#d0c8a0", "#d0c8a0"]},
    ],
    "parts": parts, "lod1": parts[:6], "lod2": parts[:3],
    "notes": ("Reference: the raised brick-cement kyari of kitchen gardens — "
              "tulsi at one end, mint, coriander, chilli in a row."),
})

# 6. banana with fruit bunch
mats = [texmat("vegetation/terracotta_a", "#b8c890"), leaf_mat("vegetation/leaves_banana_cutout"),
        flat("#d8c868", 0.8)]
parts = [
    {"op": "cyl", "size": [0.07, 0.12, 1.4], "pos": [0, 0.7, 0], "seg": 8, "mat": 0},
    card(1.3, 0.8, 0, 1.95, 0, rx=-32),
    card(1.2, 0.75, 0, 1.85, 0, ry=60, rx=-26),
    card(1.1, 0.7, 0, 1.75, 0, ry=120, rx=-38),
    # fruit bunch hanging
    {"op": "cyl", "size": [0.05, 0.06, 0.3], "pos": [0, 1.45, 0.12], "rot": [22, 0, 0], "seg": 6, "mat": 0},
    {"op": "cyl", "size": [0.014, 0.02, 0.16], "pos": [0.06, 1.3, 0.22], "rot": [0, 0, 18], "seg": 4, "mat": 2, "mirror": "x"},
    {"op": "cyl", "size": [0.014, 0.02, 0.14], "pos": [0.05, 1.24, 0.26], "rot": [0, 0, 30], "seg": 4, "mat": 2, "mirror": "x"},
]
emit({
    "id": "vegetation.plant.banana.fruiting", "label": "Fruiting Banana Plant",
    "category": "vegetation",
    "tags": ["vegetation", "banana", "fruiting", "kitchen_garden", "class:vegetation"],
    "bbox": [0, 0, 0],
    "materials": mats,
    "variants": [
        {"name": "green_gold", "partColors": [None, "#b8e0a0", "#d8c868"]},
        {"name": "ripe_gold", "partColors": [None, "#d0d0a8", "#e8d058"]},
    ],
    "parts": parts, "lod1": parts[:5], "lod2": [parts[0], parts[1]],
    "notes": ("Reference: the courtyard banana with a hanging bunch — flowers in "
              "monsoon, fruits by winter."),
})

print(f"BONUS-6 DONE: {COUNT['n']} recipes")
