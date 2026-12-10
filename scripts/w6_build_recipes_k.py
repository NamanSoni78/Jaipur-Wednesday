#!/usr/bin/env python3
"""
w6_build_recipes_k.py — W6 vegetation FINAL 20 (cross the 320 line):
  - painted pot color variants (chuna/indigo/mustard pots with plants)
  - more tree variety: peepal lean, neem forked twin-trunk
  - corner shrub with pot trio
  - chrysanthemum bed (the winter Jaipur flower show)
  - climbing rose on tripod trellis (garden)
  - money-plant moss pole (indoor/outdoor pot)
  - grass + stone mixed patch
  - kaunch/flat pebble stack edging
  - hanging coir basket (non-bloom)
  - tulsi vrindavan painted blue (Krishna)
"""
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


def final_set():
    # painted pots with snake/money plants (chuna, indigo, mustard)
    for col_name, col in (("chuna", "#e8e2d0"), ("indigo", "#33527a"), ("mustard", "#c9a52a")):
        mats = [texmat("vegetation/terracotta_a", col), flat("#4a3a2e", 0.98)]
        # pot + snake plant blades
        parts = [
            {"op": "lathe", "profile": [[0.008, 0.0], [0.08, 0.004], [0.1, 0.03], [0.13, 0.2], [0.145, 0.24]], "seg": 8, "mat": 0},
            {"op": "cyl", "size": [0.11, 0.11, 0.02], "pos": [0, 0.235, 0], "seg": 7, "mat": 1},
        ]
        for i in range(6):
            ang = i * 60
            parts.append({"op": "cyl", "size": [0.006, 0.02, 0.34 + (i % 3) * 0.06],
                          "pos": [round(math.sin(math.radians(ang)) * 0.05, 3), 0.4,
                                  round(math.cos(math.radians(ang)) * 0.05, 3)],
                          "rot": [(i % 2) * 8 - 4, ang, (i % 3 - 1) * 6], "seg": 4, "mat": 0})
        # blades painted same as pot? no — use dark leaf material
        emit({
            "id": f"vegetation.pot.painted.{col_name}", "label": f"Painted Pot Snake Plant ({col_name})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "painted", "snake_plant", "garden", col_name, "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [mats[0], texmat("vegetation/snake_plant_a", "#ffffff", 0.8)],
            "variants": [
                {"name": "fresh", "partColors": [None, None]},
                {"name": "sun_faded", "partColors": ["#d8cfc0", None]},
                {"name": "chipped", "partColors": ["#c0b8a0", None]},
            ],
            "parts": parts[:2] + parts[2:],
            "lod1": parts[:4], "lod2": [parts[0], parts[1]],
            "notes": ("Reference: the hand-painted pot of courtyard gardens — chuna "
                      "lime, indigo and mustard washes over terracotta; snake plant "
                      "blades from vegetation/snake_plant_a."),
        })
    # twin-trunk neem (forked at base)
    mats = [texmat("samples/bark_neem_a"), leaf_mat("vegetation/leaves_neem_v2_cutout")]
    parts = [
        {"op": "cyl", "size": [0.09, 0.14, 2.2], "pos": [-0.16, 1.1, 0.05], "rot": [0, 0, 7], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.09, 0.14, 2.0], "pos": [0.16, 1.0, -0.05], "rot": [0, 0, -8], "seg": 8, "mat": 0},
    ]
    cy = 3.6
    for k in range(5):
        parts.append(card(4.2, 2.2, 0, cy - k * 0.12, 0, ry=k * 36, rx=-8 if k % 2 else 7))
    parts.append(card(2.6, 2.4, 0, cy + 1.0, 0, rx=74, ry=20))
    emit({
        "id": "vegetation.tree.neem.twintrunk", "label": "Neem Twin-Trunk Forked",
        "category": "vegetation",
        "tags": ["vegetation", "tree", "neem", "forked", "park", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "monsoon_deep", "partColors": [None, "#9cc89c"]},
            {"name": "dusty_olive", "partColors": [None, "#d8cfa0"]},
            {"name": "fresh_green", "partColors": [None, "#c2e0b0"]},
        ],
        "parts": parts,
        "lod1": parts[:2] + parts[2:5],
        "lod2": [{"op": "cyl", "size": [0.12, 0.17, 2.6], "pos": [0, 1.3, 0], "seg": 4, "mat": 0},
                 card(4.4, 2.4, 0, cy, 0, rx=-12)],
        "notes": ("Reference: the forked neem from a coppiced stump — two codominant "
                  "stems, common in park neems."),
    })
    # leaning peepal (compound-wall grown)
    mats = [texmat("vegetation/bark_peepal_a"), leaf_mat("vegetation/leaves_peepal_cutout")]
    parts = [
        {"op": "cyl", "size": [0.11, 0.17, 2.4], "pos": [0, 1.2, 0], "rot": [0, 0, 14], "seg": 9, "mat": 0},
        {"op": "cyl", "size": [0.07, 0.11, 1.6], "pos": [0.55, 2.6, 0.1], "rot": [0, 0, 26], "seg": 7, "mat": 0},
        {"op": "tube", "path": [[-0.3, 3.4, 0.2], [-0.1, 1.8, 0.1], [-0.08, 0.4, 0.05]], "r": 0.012, "seg": 4, "mat": 0},
    ]
    cy = 4.3
    for k in range(5):
        parts.append(card(3.6, 2.0, 0.3, cy - k * 0.1, 0.1, ry=k * 36, rx=-8 if k % 2 else 6))
    emit({
        "id": "vegetation.tree.peepal.lean", "label": "Leaning Peepal (Wall-Side)",
        "category": "vegetation",
        "tags": ["vegetation", "tree", "peepal", "leaning", "compound", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "temple_green", "partColors": [None, "#b8d0a0"]},
            {"name": "dusty_summer", "partColors": [None, "#d8cfa0"]},
        ],
        "parts": parts,
        "lod1": parts[:2] + parts[3:6],
        "lod2": [{"op": "cyl", "size": [0.13, 0.19, 2.4], "pos": [0.1, 1.2, 0], "rot": [0, 0, 14], "seg": 4, "mat": 0},
                 card(3.8, 2.2, 0.3, cy, 0.1, rx=-12)],
        "notes": ("Reference: the peepal that grew through the compound wall and "
                  "leans over the lane — aerial root, tilted crown."),
    })
    # chrysanthemum bed (winter flower show — Ram Niwas Bagh!)
    mats = [texmat("vegetation/bark_mulch_a", "#8a7862"), leaf_mat("vegetation/marigold_row_cutout")]
    emit({
        "id": "vegetation.ground.flowerbed.chrysanthemum", "label": "Chrysanthemum Bed (Winter Show)",
        "category": "vegetation",
        "tags": ["vegetation", "flowerbed", "chrysanthemum", "winter", "show", "park", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "lavender", "partColors": [None, "#c8b0e0"]},
            {"name": "bronze", "partColors": [None, "#d88848"]},
            {"name": "white", "partColors": [None, "#f0eee0"]},
            {"name": "yellow_quill", "partColors": [None, "#ffd870"]},
        ],
        "parts": [
            {"op": "box", "size": [1.4, 0.06, 0.7], "pos": [0, 0.03, 0], "mat": 0},
            card(1.36, 0.42, 0, 0.26, 0),
            card(1.36, 0.42, 0, 0.26, 0, ry=90),
            card(1.3, 0.36, 0, 0.24, 0, ry=45),
        ],
        "lod1": [{"op": "box", "size": [1.4, 0.06, 0.7], "pos": [0, 0.03, 0], "mat": 0}] + [card(1.36, 0.42, 0, 0.26, 0)],
        "lod2": [{"op": "box", "size": [1.4, 0.06, 0.7], "pos": [0, 0.03, 0], "mat": 0}, card(1.36, 0.42, 0, 0.26, 0)],
        "notes": ("Reference: Ram Niwas Bagh's winter chrysanthemum show — rows of "
                  "spider/quill mum pots in formal beds."),
    })
    # climbing rose on bamboo tripod trellis
    mats = [flat("#c8b088", 0.85), leaf_mat("vegetation/rose_bed_cutout")]
    parts = [
        {"op": "cyl", "size": [0.012, 0.016, 1.5], "pos": [-0.18, 0.75, 0], "rot": [0, 0, 10], "seg": 4, "mat": 0},
        {"op": "cyl", "size": [0.012, 0.016, 1.5], "pos": [0.18, 0.75, 0], "rot": [0, 0, -10], "seg": 4, "mat": 0},
        {"op": "cyl", "size": [0.012, 0.016, 1.5], "pos": [0, 0.75, 0.18], "rot": [10, 0, 0], "seg": 4, "mat": 0},
        card(0.5, 0.7, 0, 0.5, 0, ry=0, mat=1),
        card(0.5, 0.7, 0, 0.5, 0, ry=60, mat=1),
        card(0.45, 0.65, 0, 0.5, 0, ry=120, mat=1),
        card(0.4, 0.5, 0, 1.1, 0, ry=30, mat=1),
    ]
    emit({
        "id": "vegetation.garden.rose.tripod", "label": "Climbing Rose on Tripod Trellis",
        "category": "vegetation",
        "tags": ["vegetation", "rose", "trellis", "climbing", "garden", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "red", "partColors": [None, "#e88888"]},
            {"name": "pink", "partColors": [None, "#f0a0b0"]},
            {"name": "buds_only", "partColors": [None, "#c8b8a8"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": [parts[3]],
        "notes": ("Reference: bamboo-tripod rose climbers — the mali's way of "
                  "growing gulab in small beds."),
    })
    # money plant moss pole
    mats = [flat("#6a5a44", 0.95), texmat("vegetation/money_plant_a", "#b8e0a0", 0.9)]
    parts = [
        {"op": "cyl", "size": [0.03, 0.045, 0.18], "pos": [0, 0.09, 0], "seg": 7, "mat": 0},
        {"op": "cyl", "size": [0.025, 0.025, 0.9], "pos": [0, 0.6, 0], "seg": 6, "mat": 0},
        card(0.34, 0.9, 0, 0.6, 0.03),
        card(0.34, 0.86, 0, 0.58, -0.03, ry=180),
    ]
    emit({
        "id": "vegetation.pot.moneypole", "label": "Money Plant on Moss Pole",
        "category": "vegetation",
        "tags": ["vegetation", "money_plant", "moss_pole", "indoor", "verandah", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": [mats[0], texmat("vegetation/money_plant_a", "#b8e0a0", 0.9)],
        "variants": [
            {"name": "lush", "partColors": [None, "#b8e0a0"]},
            {"name": "variegated", "partColors": [None, "#d8e0b8"]},
            {"name": "dusty", "partColors": [None, "#c0c8a8"]},
        ],
        "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[2]],
        "notes": ("Reference: money plant climbing a jute moss pole in the verandah "
                  "corner — every Jaipur home's green corner."),
    })
    # grass + stone mixed patch
    mats = [flat("#7a6a52", 0.95), texmat("vegetation/rock_grit_a", "#b0a8a0"),
            leaf_mat("vegetation/grass_mixed_cutout")]
    parts = [
        {"op": "box", "size": [1.0, 0.02, 0.8], "pos": [0, 0.01, 0], "mat": 0},
        {"op": "lathe", "profile": [[0.02, 0.0], [0.09, 0.004], [0.11, 0.05], [0.07, 0.07]], "seg": 5, "mat": 1, "pos": [-0.25, 0, 0.2]},
        {"op": "lathe", "profile": [[0.02, 0.0], [0.07, 0.004], [0.09, 0.04], [0.05, 0.06]], "seg": 5, "mat": 1, "pos": [0.3, 0, -0.15]},
        card(0.5, 0.4, -0.1, 0.2, -0.05, ry=20, mat=2),
        card(0.45, 0.35, 0.2, 0.18, 0.15, ry=70, mat=2),
        card(0.4, 0.32, -0.15, 0.16, -0.2, ry=130, mat=2),
    ]
    emit({
        "id": "vegetation.ground.rockgarden.patch", "label": "Rock Garden Grass Patch",
        "category": "vegetation",
        "tags": ["vegetation", "rockery", "grass", "stones", "ground", "xeriscape", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "natural", "partColors": [None, None, "#d8e0b0"]},
            {"name": "dry_season", "partColors": [None, "#b0a898", "#e0d0a0"]},
        ],
        "parts": parts, "lod1": parts[:5], "lod2": parts[:2],
        "notes": ("Reference: xeriscape patch — Aravalli stones set in mixed grass; "
                  "the dry-garden civic beds."),
    })
    # hanging coir basket (simple, no bloom)
    mats = [flat("#8a7a5e", 0.95), leaf_mat("vegetation/bush_leafy_cutout", "#c8c8a0")]
    parts = [
        {"op": "lathe", "profile": [[0.004, 0.0], [0.13, 0.004], [0.16, 0.1], [0.1, 0.14]], "seg": 9, "mat": 0},
        {"op": "tube", "path": [[-0.15, 0.12, 0], [-0.04, 0.45, 0], [0, 0.5, 0]], "r": 0.005, "seg": 3, "mat": 0},
        {"op": "tube", "path": [[0.15, 0.12, 0], [0.04, 0.45, 0], [0, 0.5, 0]], "r": 0.005, "seg": 3, "mat": 0},
        card(0.26, 0.34, 0, 0.05, 0),
        card(0.24, 0.3, 0, 0.04, 0, ry=90),
    ]
    emit({
        "id": "vegetation.hanging.coir", "label": "Hanging Coir Basket (Green)",
        "category": "vegetation",
        "tags": ["vegetation", "hanging", "coir", "basket", "balcony", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "green_trail", "partColors": [None, "#c8c8a0"]},
            {"name": "dusty", "partColors": [None, "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": [parts[0]],
        "notes": "Reference: coir hanging basket trailing plain green foliage.",
    })
    # tulsi vrindavan painted blue (Krishna's color)
    mats = [texmat("samples/plaster_pink_a", "#5a7ab0"), texmat("samples/plaster_pink_a", "#e8e4dc"),
            leaf_mat("vegetation/tulsi_plant_a")]
    parts = [
        {"op": "box", "size": [0.4, 0.1, 0.4], "pos": [0, 0.05, 0], "mat": 0},
        {"op": "cyl", "size": [0.13, 0.16, 0.22], "pos": [0, 0.21, 0], "seg": 7, "mat": 0},
        {"op": "cyl", "size": [0.17, 0.15, 0.08], "pos": [0, 0.36, 0], "seg": 7, "mat": 1},
        card(0.2, 0.18, 0, 0.5, 0, mat=2),
        card(0.18, 0.16, 0, 0.48, 0, ry=60, mat=2),
    ]
    emit({
        "id": "vegetation.pot.tulsi.vrindavan.krishna", "label": "Tulsi Vrindavan (Krishna Blue)",
        "category": "vegetation",
        "tags": ["vegetation", "tulsi", "sacred", "krishna", "courtyard", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "fresh_paint", "partColors": [None, "#e8e4dc", "#c8e0b0"]},
            {"name": "weathered", "partColors": ["#4a6a9a", "#d8d0c0", "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": parts[:2],
        "notes": ("Reference: the Krishna-blue painted vrindavan of Braj-tradition "
                  "households in Jaipur."),
    })
    # flat pebble stack edging (river garden edging)
    mats = [texmat("vegetation/pebbles_a")]
    for tag, n in (("stack3", 3), ("stack5", 5)):
        parts = []
        y = 0.0
        for i in range(n):
            r = 0.09 - i * 0.012
            parts.append({"op": "cyl", "size": [r, r * 1.1, 0.035], "pos": [0, y + 0.017, 0], "seg": 7, "mat": 0})
            y += 0.035
        emit({
            "id": f"vegetation.nature.pebblestack.{tag}", "label": f"Flat Pebble Stack ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pebbles", "stack", "garden_art", "riverbed", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "grey_mix", "partColors": [None]},
                {"name": "pink_quartz", "partColors": ["#d8c0b8"]},
                {"name": "washed_dark", "partColors": ["#8a8880"]},
            ],
            "parts": parts, "lod1": parts[:2], "lod2": [parts[0]],
            "notes": ("Reference: the balanced pebble stacks of riverbed walkers — "
                      "garden-art on the Dravyavati path."),
        })
    # corner shrub trio (potted corner composition)
    mats = [texmat("vegetation/terracotta_a"), leaf_mat("vegetation/bush_croton_cutout", "#d8b888"),
            leaf_mat("vegetation/bush_hibiscus_cutout", "#c0b8a0")]
    parts = []
    xs = [(-0.3, 0.1), (0.25, 0.18), (0.05, -0.28)]
    for i, (x, z) in enumerate(xs):
        parts.append({"op": "lathe", "profile": [[0.007, 0.0], [0.075, 0.004], [0.09, 0.03], [0.12, 0.19], [0.13, 0.22]], "seg": 7, "mat": 0,
                      "pos": [x, 0, z]})
        parts.append(card(0.28, 0.26, x, 0.34, z, ry=i * 50, mat=1 + (i % 2)))
        parts.append(card(0.24, 0.22, x, 0.31, z, ry=i * 50 + 65, mat=1 + (i % 2)))
    emit({
        "id": "vegetation.ensemble.potcorner", "label": "Corner Potted Shrub Trio",
        "category": "vegetation",
        "tags": ["vegetation", "ensemble", "pots", "corner", "garden", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "mixed_foliage", "partColors": [None, None, None]},
            {"name": "dusty", "partColors": [None, "#d0c8a0", "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[::2], "lod2": parts[:3],
        "notes": ("Reference: the classic three-pot corner — croton + hibiscus "
                  "flanking a gate or step."),
    })


final_set()
print(f"FINAL-20 DONE: {COUNT['n']} recipes")
