#!/usr/bin/env python3
"""
w6_build_recipes_j.py — W6 vegetation CLOSING pass (30 objects) to cross 320:
  - window box plants (2 more plant types)
  - hedge heights for motia + flowering hedge end-caps
  - banana clump + sugarcane small patch
  - potted frangipani cutting, potted karaunda
  - date palm sapling, palm stump
  - grass verge strip module (the road-edge grass band)
  - leaf pile rake-up (garden)
  - flower cart bouquet buckets (mali street sale)
  - chandan pole planters (street-light pole planters? no — hanging pot on pole)
  - monsoon puddle moss ring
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


def closing_set():
    # window box with chandni + with rose
    for fp, tex, col in (("chandni", "vegetation/bush_chandni_cutout", "#f8f4ec"),
                         ("rose", "vegetation/rose_bed_cutout", "#e88888")):
        mats = [texmat("vegetation/cement_pot_a", "#c8b8a8"), leaf_mat(tex)]
        parts = [
            {"op": "box", "size": [0.8, 0.16, 0.18], "pos": [0, 0.08, 0], "mat": 0},
            {"op": "box", "size": [0.76, 0.02, 0.15], "pos": [0, 0.165, 0], "mat": 0},
            card(0.72, 0.3, 0, 0.3, 0.02, rx=82, mat=1),
            card(0.68, 0.26, 0, 0.28, -0.02, rx=-82, mat=1),
        ]
        emit({
            "id": f"vegetation.pot.windowbox.{fp}", "label": f"Window Box ({fp})",
            "category": "vegetation",
            "tags": ["vegetation", "windowbox", "balcony", fp, "garden", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "full_bloom", "partColors": [None, col]},
                {"name": "terracotta_box", "partColors": ["#b87858", col]},
                {"name": "teal_box", "partColors": ["#3f7f86", col]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[2]],
            "notes": "Reference: window box planted at sills and grille ledges.",
        })
    # flowering hedge end-cap (rounded stop)
    mats = [leaf_mat("vegetation/bush_hibiscus_cutout", "#d0c8b8"), flat("#44543a", 0.95)]
    parts = [
        {"op": "sphere", "size": [0.28], "pos": [0, 0.42, 0], "seg": 7, "mat": 1},
        card(0.62, 0.78, 0, 0.42, 0),
        card(0.58, 0.74, 0, 0.4, 0, ry=60),
    ]
    emit({
        "id": "vegetation.hedge.flower.endcap", "label": "Flowering Hedge End-Cap",
        "category": "vegetation",
        "tags": ["vegetation", "hedge", "endcap", "garden", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "red_bloom", "partColors": ["#ffb0a0", None]},
            {"name": "dusty_bloom", "partColors": ["#e0d0c0", None]},
        ],
        "parts": parts, "lod1": parts[:2], "lod2": [parts[0]],
        "notes": "Reference: the rounded hedge end where trimmed runs stop at gates.",
    })
    # banana small clump + sugarcane micro
    mats = [texmat("vegetation/terracotta_a", "#b8c890"), leaf_mat("vegetation/leaves_banana_cutout")]
    parts = [
        {"op": "cyl", "size": [0.05, 0.08, 0.7], "pos": [-0.12, 0.35, 0], "seg": 6, "mat": 0},
        {"op": "cyl", "size": [0.04, 0.06, 0.55], "pos": [0.12, 0.28, 0.08], "rot": [0, 0, -6], "seg": 6, "mat": 0},
        card(1.0, 0.62, -0.12, 0.95, 0, rx=-32),
        card(0.9, 0.55, 0.1, 0.75, 0.08, ry=40, rx=-26),
        card(0.85, 0.5, -0.05, 0.7, -0.05, ry=110, rx=-38),
    ]
    emit({
        "id": "vegetation.plant.banana.clump.small", "label": "Banana Clump Small",
        "category": "vegetation",
        "tags": ["vegetation", "banana", "clump", "courtyard", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "monsoon_lush", "partColors": [None, "#b8e0a0"]},
            {"name": "dusty_summer", "partColors": [None, "#d0d0a8"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": [parts[0], parts[2]],
        "notes": "Reference: small banana clump in a kitchen-garden corner.",
    })
    # date palm sapling + palm stump
    mats = [texmat("vegetation/bark_palm_a"), leaf_mat("vegetation/leaves_datepalm_cutout")]
    emit({
        "id": "vegetation.tree.datepalm.sapling", "label": "Date Palm Sapling",
        "category": "vegetation",
        "tags": ["vegetation", "palm", "sapling", "date", "nursery", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "bluish_green", "partColors": [None, "#c8d0b8"]},
            {"name": "dusty", "partColors": [None, "#d8cfa0"]},
        ],
        "parts": [
            {"op": "cyl", "size": [0.045, 0.07, 0.55], "pos": [0, 0.275, 0], "seg": 7, "mat": 0},
            card(0.9, 0.55, 0, 0.75, 0, rx=-35),
            card(0.85, 0.5, 0, 0.72, 0, ry=72, rx=-28),
            card(0.8, 0.45, 0, 0.68, 0, ry=144, rx=-42),
        ],
        "lod1": [{"op": "cyl", "size": [0.045, 0.07, 0.55], "pos": [0, 0.275, 0], "seg": 5, "mat": 0}, parts[1]],
        "lod2": [{"op": "cyl", "size": [0.05, 0.08, 0.55], "pos": [0, 0.275, 0], "seg": 4, "mat": 0}],
        "notes": "Reference: date palm nursery sapling; few fronds on a short spear.",
    })
    emit({
        "id": "vegetation.tree.palm.stump", "label": "Palm Stump",
        "category": "vegetation",
        "tags": ["vegetation", "palm", "stump", "cleared", "class:default"],
        "bbox": [0, 0, 0],
        "materials": [texmat("vegetation/bark_palm_a")],
        "variants": [
            {"name": "fresh_cut", "partColors": ["#c8b898"]},
            {"name": "weathered", "partColors": ["#b0a890"]},
        ],
        "parts": [
            {"op": "cyl", "size": [0.16, 0.2, 0.4], "pos": [0, 0.2, 0], "seg": 9, "mat": 0},
            {"op": "cyl", "size": [0.14, 0.14, 0.03], "pos": [0, 0.41, 0], "seg": 8, "mat": 0},
        ],
        "lod1": [{"op": "cyl", "size": [0.16, 0.2, 0.4], "pos": [0, 0.2, 0], "seg": 6, "mat": 0}],
        "lod2": [{"op": "cyl", "size": [0.16, 0.2, 0.4], "pos": [0, 0.2, 0], "seg": 4, "mat": 0}],
        "notes": "Reference: cut palm stump; fibrous ringed sides.",
    })
    # grass verge strip module (road-edge band)
    mats = [flat("#7a6a52", 0.95), leaf_mat("vegetation/grass_mixed_cutout")]
    for tag, W in (("module", 3.0), ("long", 6.0)):
        parts = [
            {"op": "box", "size": [W, 0.02, 0.5], "pos": [0, 0.01, 0], "mat": 0},
        ]
        n = 6 if tag == "module" else 11
        for i in range(n):
            x = ((i * 37) % 100) / 100 * W - W / 2
            parts.append(card(0.7, 0.45, x, 0.22, ((i * 13) % 20) / 100 - 0.1, ry=i * 47, mat=1))
        emit({
            "id": f"vegetation.ground.verge.{tag}", "label": f"Roadside Grass Verge ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "grass", "verge", "road", "strip", "urban", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "green_gold_mix", "partColors": [None, "#d8e0b0"]},
                {"name": "monsoon", "partColors": [None, "#a8cc98"]},
                {"name": "dry_gold", "partColors": [None, "#e8d8a8"]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
            "notes": ("Reference: the grass strip between kerb and plot wall — "
                      "scattered mixed tufts along a soil band."),
        })
    # raked leaf pile (garden)
    mats = [texmat("vegetation/dry_leaves_a")]
    emit({
        "id": "vegetation.ground.leafpile.raked", "label": "Raked Leaf Pile",
        "category": "vegetation",
        "tags": ["vegetation", "leaves", "pile", "garden", "autumn", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "brown_ochre", "partColors": [None]},
            {"name": "pale_dry", "partColors": ["#e0d0b0"]},
        ],
        "parts": [
            {"op": "lathe", "profile": [[0.02, 0.0], [0.3, 0.004], [0.42, 0.1], [0.48, 0.16], [0.42, 0.19]], "seg": 8, "mat": 0},
        ],
        "lod1": [{"op": "cyl", "size": [0.42, 0.48, 0.18], "pos": [0, 0.09, 0], "seg": 6, "mat": 0}],
        "lod2": [{"op": "cyl", "size": [0.42, 0.48, 0.18], "pos": [0, 0.09, 0], "seg": 4, "mat": 0}],
        "notes": "Reference: the mali's raked leaf heap under the pilkhan.",
    })
    # mali flower buckets (street flower sale)
    mats = [texmat("samples/plastic_worn_a", "#c86a6a"), leaf_mat("vegetation/marigold_row_cutout")]
    for tag, col in (("marigold", "#ffb060"), ("rose_bucket", "#e04868")):
        mats_local = [texmat("samples/plastic_worn_a", "#c86a6a"),
                      leaf_mat("vegetation/marigold_row_cutout" if tag == "marigold" else "vegetation/rose_bed_cutout")]
        parts = [
            {"op": "cyl", "size": [0.14, 0.11, 0.22], "pos": [0, 0.11, 0], "seg": 8, "mat": 0},
            card(0.26, 0.2, 0, 0.26, 0, rx=80, mat=1),
            card(0.24, 0.18, 0, 0.24, 0, ry=90, rx=80, mat=1),
        ]
        emit({
            "id": f"vegetation.market.flowerbucket.{tag}", "label": f"Flower Sale Bucket ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "flower", "market", "bucket", "vendor", "temple", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats_local,
            "variants": [
                {"name": "full", "partColors": [None, col]},
                {"name": "half_sold", "partColors": [None, "#e0c8a0"]},
            ],
            "parts": parts, "lod1": parts[:2], "lod2": [parts[0]],
            "notes": ("Reference: the mali's cut-flower buckets outside temples — "
                      "loose marigold heaps in recycled plastic buckets."),
        })
    # monsoon puddle moss ring
    mats = [texmat("vegetation/moss_patch_a", "#88a878")]
    emit({
        "id": "vegetation.ground.moss.puddlering", "label": "Monsoon Puddle Moss Ring",
        "category": "vegetation",
        "tags": ["vegetation", "moss", "puddle", "monsoon", "ground", "decal", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "wet_green", "partColors": ["#98b888"]},
            {"name": "dark_shade", "partColors": ["#689068"]},
            {"name": "drying", "partColors": ["#b0a880"]},
        ],
        "parts": [
            {"op": "lathe", "profile": [[0.04, 0.0], [0.2, 0.004], [0.24, 0.012], [0.42, 0.014], [0.5, 0.02]], "seg": 10, "mat": 0},
        ],
        "lod1": [{"op": "cyl", "size": [0.42, 0.5, 0.015], "pos": [0, 0.007, 0], "seg": 6, "mat": 0}],
        "lod2": [{"op": "cyl", "size": [0.42, 0.5, 0.015], "pos": [0, 0.007, 0], "seg": 4, "mat": 0}],
        "notes": ("Reference: the moss ring left around drying July puddles — "
                  "green fringe on damp ground."),
    })
    # tulsi vrindavan mini (pot-sized pedestal for small courtyards)
    mats = [texmat("samples/plaster_pink_a", "#ece8dc"), texmat("samples/plaster_pink_a", "#c85a3a"),
            leaf_mat("vegetation/tulsi_plant_a")]
    parts = [
        {"op": "box", "size": [0.32, 0.08, 0.32], "pos": [0, 0.04, 0], "mat": 0},
        {"op": "cyl", "size": [0.11, 0.14, 0.2], "pos": [0, 0.18, 0], "seg": 7, "mat": 0},
        {"op": "cyl", "size": [0.14, 0.12, 0.06], "pos": [0, 0.31, 0], "seg": 7, "mat": 1},
        card(0.2, 0.18, 0, 0.44, 0, mat=2),
        card(0.18, 0.16, 0, 0.42, 0, ry=60, mat=2),
    ]
    emit({
        "id": "vegetation.pot.tulsi.vrindavan.mini", "label": "Tulsi Vrindavan Mini",
        "category": "vegetation",
        "tags": ["vegetation", "tulsi", "sacred", "courtyard", "mini", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "whitewash", "partColors": [None, None, "#c8e0b0"]},
            {"name": "aged", "partColors": ["#d8d0c0", "#b0503a", "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": parts[:2],
        "notes": "Reference: the small chowki vrindavan for tight courtyards and shop corners.",
    })
    # karaunda potted (the sour berry hedge plant)
    mats = [texmat("vegetation/terracotta_a"), leaf_mat("vegetation/bush_leafy_cutout", "#b8c8a0")]
    parts = [
        {"op": "lathe", "profile": [[0.008, 0.0], [0.085, 0.004], [0.1, 0.03], [0.13, 0.2], [0.14, 0.23]], "seg": 8, "mat": 0},
        card(0.34, 0.3, 0, 0.38, 0),
        card(0.3, 0.26, 0, 0.35, 0, ry=60),
        card(0.26, 0.24, 0.04, 0.32, 0.03, ry=120, rx=6),
    ]
    emit({
        "id": "vegetation.pot.karaunda", "label": "Potted Karaunda",
        "category": "vegetation",
        "tags": ["vegetation", "pot", "karaunda", "hedge", "medicinal", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "berry_green", "partColors": [None, "#b0c890"]},
            {"name": "dusty", "partColors": [None, "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
        "notes": "Reference: karaunda (Carissa) — the berry hedge bush kept in pots at kitchens.",
    })


closing_set()
print(f"CLOSING PASS DONE: {COUNT['n']} recipes")
