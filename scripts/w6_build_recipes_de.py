#!/usr/bin/env python3
"""
w6_build_recipes_de.py — W6 vegetation parts D & E:
  D. ground cover: grass tufts (dry/green/mixed, 3 sizes), weeds in cracks,
     moss patches, dry-leaf litter, flower beds (marigold rows, rose bed), lawn modules
  E. nature: rocks (stones/boulders/stacks), pebble patches, tree guards (mesh,
     bamboo), tree base mud rings, exposed roots, riverbed sand mounds, straw piles,
     stone edging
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


def flat(color, rough=0.9, extra=None):
    m = {"color": color, "roughness": rough, "metalness": 0.0}
    if extra:
        m.update(extra)
    return m


def texmat(tex, color="#ffffff", rough=0.9):
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0}


def card(w, h, x, y, z, ry=0, rx=0, mat=1):
    return {"op": "plane", "size": [round(w, 3), round(h, 3)],
            "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": [rx, ry, 0], "mat": mat}


# ================================================================ D. GROUND
GRASS_REF = ("Reference: Indian ground grass — mostly DRY pale-gold tufts (8 months "
             "of the year), green only where watered. Tufts = crossed cutout cards "
             "(vegetation/grass_*_cutout) with a small dark base mound; place "
             "scattered on verges, plots, kerb lines.")

def grass_set():
    for kind, tex, season in (
        ("dry", "vegetation/grass_dry_cutout",
         [("pale_gold", "#f0e0b0"), ("straw", "#e8d8a0"), ("bleached", "#f8f0d0"), ("scorched", "#d8c090")]),
        ("green", "vegetation/grass_green_cutout",
         [("fresh", "#c8e0b0"), ("watered", "#a8cc98"), ("monsoon_deep", "#88b078"), ("dusty", "#d0d8b0")]),
        ("mixed", "vegetation/grass_mixed_cutout",
         [("green_gold", "#d8e0b0"), ("half_dry", "#e0d8a8"), ("roadside", "#d8d0a0"), ("lush_patch", "#b8d8a0")]),
    ):
        for tag, W, H in (("small", 0.5, 0.35), ("medium", 0.8, 0.5), ("large", 1.2, 0.7)):
            mats = [flat("#6a5a42", 0.95), leaf_mat(tex)]
            parts = [
                {"op": "cyl", "size": [W * 0.16, W * 0.22, 0.05], "pos": [0, 0.025, 0], "seg": 7, "mat": 0},
                card(W, H, 0, H * 0.45, 0),
                card(W, H, 0, H * 0.45, 0, ry=60),
                card(W * 0.9, H * 0.9, 0, H * 0.42, 0, ry=120),
            ]
            emit({
                "id": f"vegetation.ground.grass.{kind}.{tag}",
                "label": f"Grass Tuft {kind} ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "grass", "ground", "verge", kind, "class:vegetation"],
                "bbox": [round(W + 0.04, 2), round(H + 0.05, 2), round(W + 0.04, 2)],
                "materials": mats,
                "variants": [{"name": nm, "partColors": [None, col]} for nm, col in season],
                "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
                "notes": GRASS_REF + f" {tag} tuft ~{W}m.",
            })
    # weeds in cracks (ground-hugging sparse)
    WEED_REF = ("Reference: weeds sprouting from pavement cracks and wall bases — "
                "the ubiquitous urban detail. Sparse blades + a crack patch plane.")
    for tag, W in (("strip", 0.6), ("patch", 1.0), ("cluster", 0.45)):
        mats = [flat("#7a6a52", 0.95), leaf_mat("vegetation/weeds_crack_cutout")]
        parts = [
            {"op": "box", "size": [W, 0.015, W * 0.35], "pos": [0, 0.007, 0], "mat": 0},
            card(W, 0.28, 0, 0.14, 0),
            card(W * 0.9, 0.24, 0, 0.12, 0, ry=55),
            card(W * 0.7, 0.2, W * 0.2, 0.1, 0.05, ry=110, rx=6),
        ]
        emit({
            "id": f"vegetation.ground.weeds.{tag}",
            "label": f"Weeds in Crack ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "weeds", "ground", "pavement", "urban", "class:vegetation"],
            "bbox": [round(W + 0.04, 2), 0.32, round(max(W * 0.35, 0.3), 2)],
            "materials": mats,
            "variants": [
                {"name": "dusty_green", "partColors": [None, "#c8c8a0"]},
                {"name": "dry_gold", "partColors": [None, "#e8d8a0"]},
                {"name": "monsoon_lush", "partColors": [None, "#a8c088"]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
            "notes": WEED_REF,
        })
    # moss patches (ground decal plane, slightly raised)
    MOSS_REF = ("Reference: monsoon moss on damp north-side walls and shaded paving — "
                "a flat decal patch (AI moss texture) laid 1cm above ground.")
    for tag, W in (("small", 0.5), ("medium", 0.9), ("large", 1.5)):
        parts = [{"op": "plane", "size": [W, W * 0.7], "pos": [0, 0.012, 0], "rot": [-90, 0, 0], "mat": 0}]
        emit({
            "id": f"vegetation.ground.moss.{tag}", "label": f"Moss Patch ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "moss", "ground", "decal", "monsoon", "class:vegetation"],
            "bbox": [round(W, 2), 0.03, round(W * 0.7, 2)],
            "materials": [texmat("vegetation/moss_patch_a")],
            "variants": [
                {"name": "damp_green", "partColors": ["#a8c8a0"]},
                {"name": "dark_shade", "partColors": ["#78a078"]},
                {"name": "drying_brown", "partColors": ["#b8a878"]},
            ],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": MOSS_REF,
        })
    # dry leaf litter patches
    LITTER_REF = ("Reference: fallen leaf litter under trees and in courtyards — "
                  "AI dry-leaves texture on a 2cm-decals plane.")
    for tag, W in (("small", 0.8), ("medium", 1.4), ("large", 2.2)):
        parts = [
            {"op": "box", "size": [W, 0.02, W * 0.8], "pos": [0, 0.01, 0], "mat": 0},
        ]
        emit({
            "id": f"vegetation.ground.litter.{tag}", "label": f"Dry Leaf Litter Patch ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "litter", "ground", "decal", "autumn", "class:vegetation"],
            "bbox": [round(W, 2), 0.04, round(W * 0.8, 2)],
            "materials": [texmat("vegetation/dry_leaves_a")],
            "variants": [
                {"name": "brown_ochre", "partColors": [None]},
                {"name": "pale_dry", "partColors": ["#e0d0b0"]},
                {"name": "windy_scatter", "partColors": ["#c8a878"]},
            ],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": LITTER_REF,
        })
    # flower beds: marigold rows + rose bed + bark-mulch bed
    BED_REF = ("Reference: municipal flower beds — marigold (genda) rows on road "
               "medians and temple approaches, rose beds in parks, bark-mulch "
               "nursery beds. Low crossed cards of flowers over dark soil.")
    for fp, tex, label, season in (
        ("marigold", "vegetation/marigold_row_cutout", "Marigold Flower Bed",
         [("orange", "#ffb060"), ("deep_orange", "#f09040"), ("yellow_mix", "#ffd070"), ("temple_fresh", "#ffc050")]),
        ("rose", "vegetation/rose_bed_cutout", "Rose Flower Bed",
         [("red", "#e88888"), ("deep_red", "#d86868"), ("pink_mix", "#f0a0b0"), ("dusty", "#d8a0a0")]),
    ):
        for tag, W in (("row", 2.0), ("bed", 1.4)):
            mats = [texmat("vegetation/bark_mulch_a", "#8a7862"), leaf_mat(tex)]
            parts = [
                {"op": "box", "size": [W, 0.06, 0.7], "pos": [0, 0.03, 0], "mat": 0},
                card(W * 0.96, 0.42, 0, 0.24, 0),
                card(W * 0.96, 0.42, 0, 0.24, 0, ry=90),
                card(W * 0.9, 0.36, 0, 0.22, 0, ry=45),
            ]
            emit({
                "id": f"vegetation.ground.flowerbed.{fp}.{tag}",
                "label": f"{label} ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "flowerbed", "garden", "municipal", fp, "class:vegetation"],
                "bbox": [round(W + 0.04, 2), 0.5, 0.8],
                "materials": mats,
                "variants": [{"name": nm, "partColors": [None, col]} for nm, col in season],
                "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
                "notes": BED_REF + (f" Row module {W}m for medians." if tag == "row" else ""),
            })
    # bare mulch bed
    for tag, W, D in (("narrow", 1.0, 0.6), ("wide", 2.0, 1.0)):
        parts = [{"op": "box", "size": [W, 0.05, D], "pos": [0, 0.025, 0], "mat": 0}]
        emit({
            "id": f"vegetation.ground.mulchbed.{tag}", "label": f"Bark Mulch Bed ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "mulch", "garden", "nursery", "ground", "class:vegetation"],
            "bbox": [W, 0.07, D],
            "materials": [texmat("vegetation/bark_mulch_a")],
            "variants": [{"name": "fresh_mulch", "partColors": [None]},
                         {"name": "old_mulch", "partColors": ["#b0a090"]}],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": "Reference: nursery bark-mulch bed; fresh reddish vs faded grey.",
        })
    # lawn patch modules
    for tag, W in (("small", 2.0), ("large", 4.0)):
        parts = [{"op": "plane", "size": [W, W * 0.5], "pos": [0, 0.012, 0], "rot": [-90, 0, 0], "mat": 0}]
        emit({
            "id": f"vegetation.ground.lawn.{tag}", "label": f"Lawn Patch ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "lawn", "grass", "ground", "park", "class:vegetation"],
            "bbox": [W, 0.03, round(W * 0.5, 2)],
            "materials": [texmat("vegetation/grass_green_cutout", "#ffffff")],
            "variants": [
                {"name": "watered_green", "partColors": ["#a8cc98"]},
                {"name": "dusty", "partColors": ["#d0d8b0"]},
                {"name": "dry_gold", "partColors": ["#e0d0a0"]},
            ],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": ("Reference: park lawn patch — flat grass decal, tinted per "
                      "season; the dry_gold variant is most of the year."),
        })


# ================================================================ E. NATURE
ROCK_REF = ("Reference: Aravalli granite — the pink-grey boulders and rubble of "
            "Jaipur's hills and construction sites. Slightly irregular rock = "
            "lathe with uneven profile + scaling; natural stacks everywhere on "
            "the ridge slopes.")

def rock_parts(r, h, mat, seed=0, seg=7):
    """A rock: lathe blob with an irregular profile (deterministic per seed)."""
    pts = []
    for i in range(8):
        t = i / 7
        rr = r * (0.55 + 0.45 * math.sin(seed * 3.1 + i * 1.9) ** 2)
        y = h * t
        pts.append([round(rr, 4), round(y, 4)])
    pts[0][0] = round(r * 0.2, 4)
    return {"op": "lathe", "profile": pts, "seg": seg, "mat": mat}


def nature_set():
    # small stones (3)
    for tag, r, h, seed in (("pea", 0.06, 0.05, 1), ("hand", 0.12, 0.09, 2), ("two_hand", 0.2, 0.15, 3)):
        emit({
            "id": f"vegetation.nature.stone.{tag}", "label": f"Aravalli Stone ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "stone", "rock", "nature", "ground", "class:default"],
            "bbox": [round(r * 2 + 0.02, 2), round(h + 0.02, 2), round(r * 2 + 0.02, 2)],
            "materials": [texmat("vegetation/rock_grit_a")],
            "variants": [
                {"name": "pink_granite", "partColors": ["#d8b8a8"]},
                {"name": "grey", "partColors": ["#b0a8a0"]},
                {"name": "dusty_lichen", "partColors": ["#c0b8a0"]},
                {"name": "dark_basalt", "partColors": ["#8a8880"]},
            ],
            "parts": [rock_parts(r, h, 0, seed)],
            "lod1": [{"op": "sphere", "size": [round(r * 0.8, 3)], "pos": [0, round(h * 0.4, 3), 0], "seg": 4, "mat": 0}],
            "lod2": [{"op": "sphere", "size": [round(r * 0.8, 3)], "pos": [0, round(h * 0.4, 3), 0], "seg": 3, "mat": 0}],
            "notes": ROCK_REF + f" {tag} stone, r={r}m.",
        })
    # medium boulders (3) + large boulders (2)
    for tag, r, h, seed in (("boulder_a", 0.45, 0.4, 11), ("boulder_b", 0.6, 0.55, 12),
                            ("boulder_c", 0.75, 0.6, 13), ("boulder_big_a", 1.1, 0.9, 14),
                            ("boulder_big_b", 1.5, 1.2, 15)):
        parts = [rock_parts(r, h, 0, seed)]
        # second lobe for character
        parts.append({"op": "lathe", "profile": [[round(r * 0.12, 4), 0], [round(r * 0.55, 4), round(h * 0.45, 4)],
                                                [round(r * 0.35, 4), round(h * 0.75, 4)]],
                      "seg": 6, "mat": 0, "pos": [round(r * 0.5, 3), 0, round(-r * 0.3, 3)]})
        emit({
            "id": f"vegetation.nature.rock.{tag}", "label": f"Aravalli Boulder ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "boulder", "rock", "nature", "aravalli", "class:default"],
            "bbox": [round(r * 2.2 + 0.06, 2), round(h + 0.03, 2), round(r * 2.1 + 0.06, 2)],
            "materials": [texmat("vegetation/rock_grit_a")],
            "variants": [
                {"name": "pink_granite", "partColors": ["#d8b8a8"]},
                {"name": "grey_lichen", "partColors": ["#b0a8a0"]},
                {"name": "dark_weathered", "partColors": ["#8a8880"]},
                {"name": "sandstone_red", "partColors": ["#c89a80"]},
            ],
            "parts": parts,
            "lod1": [parts[0]],
            "lod2": [{"op": "sphere", "size": [round(r * 0.85, 3)],
                      "pos": [0, round(h * 0.45, 3), 0], "seg": 5, "mat": 0}],
            "notes": ROCK_REF + f" Two-lobe boulder r={r}m; ridge + plot-corner use.",
        })
    # stacked rock pile (cairn + boundary rubble)
    STACK_REF = ("Reference: field boundary cairns (the teelas of Jaipur's urban "
                 "fringe) — stones stacked to clear fields, or devta shrines on "
                 "hill paths.")
    parts = []
    layers = [(0.35, 0.08), (0.28, 0.14), (0.22, 0.20), (0.16, 0.26), (0.1, 0.30)]
    for i, (r, y) in enumerate(layers):
        parts.append({"op": "lathe", "profile": [[round(r * 0.15, 4), round(y, 4)],
                                                [round(r, 4), round(y + 0.05, 4)],
                                                [round(r * 0.7, 4), round(y + 0.07, 4)]],
                      "seg": 6, "mat": 0, "pos": [round(0.03 * (i % 2), 3), 0, round(-0.02 * (i % 3), 3)]})
    emit({
        "id": "vegetation.nature.rock.stack", "label": "Stacked Stone Cairn",
        "category": "vegetation",
        "tags": ["vegetation", "rock", "stack", "cairn", "field", "nature", "class:default"],
        "bbox": [0.75, 0.42, 0.75],
        "materials": [texmat("vegetation/rock_grit_a")],
        "variants": [
            {"name": "pink_granite", "partColors": ["#d8b8a8"]},
            {"name": "mixed_grey", "partColors": ["#a8a49c"]},
            {"name": "lichen", "partColors": ["#b8b4a0"]},
        ],
        "parts": parts, "lod1": parts[:3], "lod2": parts[:2],
        "notes": STACK_REF,
    })
    # rubble scatter
    parts = []
    positions = [(0, 0), (0.3, 0.1), (-0.25, 0.15), (0.1, -0.28), (-0.18, -0.12), (0.32, -0.18)]
    for i, (x, z) in enumerate(positions):
        r = 0.05 + (i * 13 % 7) / 100
        parts.append({"op": "lathe", "profile": [[round(r * 0.2, 4), 0], [round(r, 4), round(0.03 + r * 0.4, 4)],
                                                [round(r * 0.6, 4), round(0.05 + r * 0.45, 4)]],
                      "seg": 5, "mat": 0, "pos": [x, 0, z]})
    emit({
        "id": "vegetation.nature.rock.rubble", "label": "Stone Rubble Scatter",
        "category": "vegetation",
        "tags": ["vegetation", "rock", "rubble", "construction", "ground", "class:default"],
        "bbox": [0.9, 0.14, 0.9],
        "materials": [texmat("vegetation/rock_grit_a")],
        "variants": [{"name": "granite_mix", "partColors": ["#c0b0a4"]},
                     {"name": "dusty", "partColors": ["#b8b0a8"]}],
        "parts": parts, "lod1": parts[:4], "lod2": parts[:2],
        "notes": "Reference: construction rubble / demolition stones scattered on plots.",
    })
    # pebble patches
    for tag, W in (("small", 0.8), ("medium", 1.4)):
        parts = [{"op": "plane", "size": [W, W * 0.7], "pos": [0, 0.012, 0], "rot": [-90, 0, 0], "mat": 0}]
        # a few 3D pebbles on top
        for i in range(5):
            x = ((i * 37) % 100) / 100 * W - W / 2
            z = (((i * 53) % 100) / 100 - 0.5) * W * 0.6
            r = 0.03 + (i % 3) * 0.012
            parts.append({"op": "sphere", "size": [round(r, 3)], "pos": [round(x, 3), round(r * 0.7, 3), round(z, 3)], "seg": 4, "mat": 0})
        emit({
            "id": f"vegetation.nature.pebbles.{tag}", "label": f"River Pebble Patch ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pebbles", "riverbed", "ground", "nature", "class:default"],
            "bbox": [W, 0.08, round(W * 0.7, 2)],
            "materials": [texmat("vegetation/pebbles_a")],
            "variants": [{"name": "river_mix", "partColors": [None]},
                         {"name": "grey", "partColors": ["#b0aca4"]},
                         {"name": "pink_quartz", "partColors": ["#d8c0b8"]}],
            "parts": parts, "lod1": parts[:3], "lod2": parts[:1],
            "notes": "Reference: dry riverbed pebble patch (Dravyavati river restoration).",
        })
    # tree guards: mesh cylinder + bamboo cage
    GUARD_REF = ("Reference: JFC municipal tree guards protecting saplings — "
                 "green plastic mesh cylinder (new plantations) or bamboo-stick "
                 "cages tied with jute. Sapling inside = tiny leaf cards.")
    for tag, r in (("narrow", 0.18), ("wide", 0.25)):
        mats = [
            flat("#3f7f86", 0.6, {"metalness": 0.3}),  # painted metal frame (teal)
            flat("#5a6b42", 0.9),  # sapling foliage
        ]
        parts = [
            {"op": "cyl", "size": [r, r, 0.02], "pos": [0, 0.01, 0], "seg": 8, "mat": 0},
            {"op": "cyl", "size": [0.012, 0.016, 1.1], "pos": [r - 0.02, 0.57, 0], "seg": 4, "mat": 0, "mirror": "x"},
            {"op": "cyl", "size": [0.012, 0.016, 1.1], "pos": [0, 0.57, r - 0.02], "rot": [90, 0, 0], "seg": 4, "mat": 0, "mirror": "z"},
            {"op": "cyl", "size": [0.012, 0.016, 1.1], "pos": [0, 0.57, 0], "rot": [0, 0, 90], "seg": 4, "mat": 0},
            # mesh: 3 thin horizontal rings (tube around circle)
            {"op": "tube", "path": [[r - 0.04, 0.35, 0], [0, 0.35, r - 0.04], [-(r - 0.04), 0.35, 0], [0, 0.35, -(r - 0.04)], [r - 0.04, 0.35, 0]], "r": 0.004, "seg": 3, "mat": 0},
            {"op": "tube", "path": [[r - 0.04, 0.75, 0], [0, 0.75, r - 0.04], [-(r - 0.04), 0.75, 0], [0, 0.75, -(r - 0.04)], [r - 0.04, 0.75, 0]], "r": 0.004, "seg": 3, "mat": 0},
            {"op": "tube", "path": [[r - 0.04, 1.05, 0], [0, 1.05, r - 0.04], [-(r - 0.04), 1.05, 0], [0, 1.05, -(r - 0.04)], [r - 0.04, 1.05, 0]], "r": 0.004, "seg": 3, "mat": 0},
            # sapling
            card(0.3, 0.4, 0, 0.75, 0, mat=1),
            card(0.3, 0.4, 0, 0.75, 0, ry=90, mat=1),
        ]
        emit({
            "id": f"vegetation.nature.treeguard.mesh.{tag}", "label": f"Tree Guard Mesh ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "treeguard", "sapling", "street", "municipal", "class:default"],
            "bbox": [round(r * 2 + 0.06, 2), 1.12, round(r * 2 + 0.06, 2)],
            "materials": mats,
            "variants": [
                {"name": "municipal_teal", "partColors": ["#3f7f86", None]},
                {"name": "rusty", "partColors": ["#8a5a3a", None]},
                {"name": "graphite", "partColors": ["#3a3e42", None]},
                {"name": "dry_sapling", "partColors": [None, "#d0c8a0"]},
            ],
            "parts": parts, "lod1": parts[:4] + [parts[7]], "lod2": [parts[0], parts[7]],
            "notes": GUARD_REF + " Mesh = horizontal tube rings on 4 posts.",
        })
    # bamboo cage guard
    BAMBOOL_REF = ("Reference: bamboo-stick tripod+cage tree guard tied with jute — "
                   "the low-cost version outside villages and on plantation drives.")
    for tag, r in (("narrow", 0.2), ("wide", 0.3)):
        mats = [flat("#c8b088", 0.85), flat("#5a6b42", 0.9)]
        parts = []
        for i in range(6):
            ang = i * 60
            x = round(math.sin(math.radians(ang)) * r, 3)
            z = round(math.cos(math.radians(ang)) * r, 3)
            parts.append({"op": "cyl", "size": [0.008, 0.012, 1.15],
                          "pos": [x, 0.575, z], "rot": [4 if i % 2 else -4, 0, 0], "seg": 4, "mat": 0})
        # horizontal ties (2 rings)
        for y in (0.4, 0.9):
            parts.append({"op": "tube", "path": [[r, y, 0], [0, y, r], [-r, y, 0], [0, y, -r], [r, y, 0]],
                          "r": 0.006, "seg": 3, "mat": 0})
        # sapling
        parts.append(card(0.32, 0.42, 0, 0.8, 0, mat=1))
        parts.append(card(0.32, 0.42, 0, 0.8, 0, ry=90, mat=1))
        emit({
            "id": f"vegetation.nature.treeguard.bamboo.{tag}", "label": f"Bamboo Cage Tree Guard ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "treeguard", "bamboo", "sapling", "plantation", "class:default"],
            "bbox": [round(r * 2 + 0.08, 2), 1.2, round(r * 2 + 0.08, 2)],
            "materials": mats,
            "variants": [
                {"name": "fresh_bamboo", "partColors": ["#c8b088", None]},
                {"name": "weathered", "partColors": ["#b8a890", None]},
                {"name": "dry_sapling", "partColors": [None, "#d0c8a0"]},
            ],
            "parts": parts, "lod1": parts[:4] + [parts[8]], "lod2": [parts[8], parts[9]],
            "notes": BAMBOOL_REF,
        })
    # tree base with mud ring (the watered-tree moat)
    MUD_REF = ("Reference: the earthen moat ring (chaal) dug around street trees and "
               "watered daily — dark wet mud ring around the trunk base.")
    for tag, r in (("young", 0.45), ("mature", 0.7), ("old", 1.0)):
        mats = [texmat("vegetation/mud_ring_a", "#8a7862"), flat("#7a6a52", 0.98)]
        parts = [
            {"op": "lathe", "profile": [[round(r * 0.16, 4), 0.0], [round(r * 0.2, 4), 0.04],
                                        [round(r * 0.78, 4), 0.06], [round(r * 0.85, 4), 0.1],
                                        [round(r, 4), 0.14], [round(r * 0.92, 4), 0.15]], "seg": 10, "mat": 0},
            {"op": "cyl", "size": [round(r * 0.15, 4), round(r * 0.19, 4), 0.18], "pos": [0, 0.1, 0], "seg": 8, "mat": 1},
        ]
        emit({
            "id": f"vegetation.nature.treering.{tag}", "label": f"Tree Base Mud Ring ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "treering", "mud", "watering", "street", "ground", "class:default"],
            "bbox": [round(r * 2 + 0.04, 2), 0.3, round(r * 2 + 0.04, 2)],
            "materials": mats,
            "variants": [
                {"name": "wet_mud", "partColors": [None, None]},
                {"name": "dry_mud", "partColors": ["#c0a888", "#b09878"]},
                {"name": "dusty", "partColors": ["#d0c0a0", "#c0b090"]},
            ],
            "parts": parts, "lod1": [parts[1]], "lod2": [parts[1]],
            "notes": MUD_REF + f" Ring r={r}m; place under trees.",
        })
    # exposed roots (old tree root flare)
    ROOT_REF = ("Reference: old tree surface roots — the buckle-and-crack pattern "
                "where peepal/pilkhan roots break through paving around the trunk.")
    for tag, r in (("medium", 0.5), ("large", 0.9)):
        mats = [flat("#a89878", 0.9)]
        parts = []
        for i in range(7):
            ang = i * 51
            ln = r * (0.5 + (i % 3) * 0.18)
            x0 = round(math.sin(math.radians(ang)) * r * 0.15, 3)
            z0 = round(math.cos(math.radians(ang)) * r * 0.15, 3)
            x1 = round(math.sin(math.radians(ang)) * ln, 3)
            z1 = round(math.cos(math.radians(ang)) * ln, 3)
            parts.append({"op": "tube", "path": [[x0, 0.02, z0],
                                                [round((x0 + x1) / 2, 3), 0.07 if i % 2 else 0.05, round((z0 + z1) / 2, 3)],
                                                [x1, 0.015, z1]],
                          "r": 0.045 if i % 2 else 0.06, "seg": 4, "mat": 0})
        emit({
            "id": f"vegetation.nature.roots.{tag}", "label": f"Exposed Tree Roots ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "roots", "tree", "pavement", "urban", "ground", "class:default"],
            "bbox": [round(r * 2 + 0.15, 2), 0.16, round(r * 2 + 0.15, 2)],
            "materials": mats,
            "variants": [
                {"name": "pale_bark", "partColors": ["#b8a888"]},
                {"name": "dark_wet", "partColors": ["#8a7860"]},
                {"name": "dusty", "partColors": ["#c0b498"]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
            "notes": ROOT_REF + f" Radial root tubes to r={r}m.",
        })
    # riverbed sand mound
    SAND_REF = ("Reference: Dravyavati (Amanishah) nallah restoration — sand mounds "
                "and bars in the mostly-dry urban riverbed.")
    for tag, W, H in (("small", 1.2, 0.22), ("medium", 2.0, 0.35), ("long_bar", 3.0, 0.3)):
        parts = [{"op": "lathe", "profile": [[W * 0.1, 0], [W * 0.4, H * 0.6], [W * 0.5, H]],
                 "seg": 8, "mat": 0, "rot": [0, 0, 0]}]
        emit({
            "id": f"vegetation.nature.sandmound.{tag}", "label": f"Riverbed Sand Mound ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "sand", "riverbed", "nature", "ground", "class:default"],
            "bbox": [round(W, 2), round(H + 0.02, 2), round(W, 2)],
            "materials": [texmat("vegetation/sand_bed_a")],
            "variants": [{"name": "golden_sand", "partColors": [None]},
                         {"name": "pale_dry", "partColors": ["#e8d8b8"]},
                         {"name": "wet_dark", "partColors": ["#b8a888"]}],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": SAND_REF,
        })
    # straw pile
    STRAW_REF = ("Reference: cattle-feed straw heaps (bhutti) on plot corners and "
                 "dhaba yards; golden wheat straw (AI texture) on a lathe cone.")
    for tag, r, h in (("small", 0.5, 0.35), ("large", 0.9, 0.6)):
        parts = [{"op": "lathe", "profile": [[r * 0.05, 0], [r, 0.004], [r * 0.9, h * 0.5], [r * 0.15, h]],
                  "seg": 9, "mat": 0}]
        emit({
            "id": f"vegetation.nature.straw.{tag}", "label": f"Straw Heap ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "straw", "hay", "cattle", "village", "nature", "class:default"],
            "bbox": [round(r * 2 + 0.04, 2), round(h + 0.02, 2), round(r * 2 + 0.04, 2)],
            "materials": [texmat("vegetation/straw_a")],
            "variants": [{"name": "golden", "partColors": [None]},
                         {"name": "pale_dry", "partColors": ["#e8e0c0"]},
                         {"name": "weathered_grey", "partColors": ["#c0b8a0"]}],
            "parts": parts, "lod1": parts, "lod2": parts,
            "notes": STRAW_REF,
        })
    # stone edging around tree / bed (kankar lintel ring)
    EDGE_REF = ("Reference: kankar-stone edging rings around old-city tree bases and "
                "flower beds — octagonal stone lintels.")
    for tag, r in (("bed", 0.6), ("tree", 0.8)):
        parts = []
        for i in range(8):
            ang = i * 45 + 22.5
            x = round(math.sin(math.radians(ang)) * r, 3)
            z = round(math.cos(math.radians(ang)) * r, 3)
            parts.append({"op": "box", "size": [0.42, 0.12, 0.16],
                          "pos": [x, 0.06, z], "rot": [0, ang + 90, 0], "mat": 0})
        emit({
            "id": f"vegetation.nature.stoneedge.{tag}", "label": f"Stone Edging Ring ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "stone", "edging", "garden", "heritage", "ground", "class:default"],
            "bbox": [round(r * 2 + 0.5, 2), 0.15, round(r * 2 + 0.5, 2)],
            "materials": [texmat("vegetation/rock_grit_a")],
            "variants": [
                {"name": "pink_sandstone", "partColors": ["#d8b0a0"]},
                {"name": "grey_granite", "partColors": ["#b0a8a0"]},
                {"name": "worn_paint_white", "partColors": ["#e0dcc8"]},
            ],
            "parts": parts, "lod1": parts[:4] + [parts[5]], "lod2": [parts[0], parts[2], parts[4], parts[6]],
            "notes": EDGE_REF + f" Octagonal ring r={r}m.",
        })


grass_set()
nature_set()
print(f"PARTS D+E DONE: {COUNT['n']} recipes")
