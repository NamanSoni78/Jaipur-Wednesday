#!/usr/bin/env python3
"""
w6_build_recipes_b.py — W6 vegetation part B:
  B. shrubs & hedges (trimmed hedge modules, untrimmed bushes, flowering bushes,
     cactus, agave, banana, sugarcane, bamboo clumps)

Common patterns:
- hedge: box volume with leafy texture cards on faces + a solid inner box
- bush: 2-3 crossed cutout cards + small sphere/box undergrowth
- cactus: lathe/cyl pads, no alpha needed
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


def bark_mat(tex, color="#ffffff", rough=0.85):
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0}


def leaf_mat(tex, color="#ffffff", rough=0.9):
    return {"tex": tex, "color": color, "roughness": rough, "metalness": 0.0,
            "alphaTest": 0.5, "side": "double"}


def flat(color, rough=0.9):
    return {"color": color, "roughness": rough, "metalness": 0.0}


def season_variants(leaf_idx, n_mats, greens):
    out = []
    for name, col in greens:
        pc = [None] * n_mats
        pc[leaf_idx] = col
        out.append({"name": name, "partColors": pc})
    return out


def card(w, h, x, y, z, ry=0, rx=0, mat=1):
    return {"op": "plane", "size": [round(w, 3), round(h, 3)],
            "pos": [round(x, 3), round(y, 3), round(z, 3)],
            "rot": [rx, ry, 0], "mat": mat}


# ================================================================ HEDGES
HEDGE_REF = ("Reference: the trimmed hedge (kanti/cypress-mix) bounding every Jaipur "
             "garden, park and roundabout. Municipality trims to flat-top boxes "
             "roughly 0.8-1.2m tall. Module = 1m straight; interior box keeps the "
             "volume solid, leaf cards on both long faces + top give depth.")

def hedge_set():
    # heights 0.6 / 0.9 / 1.2; length 1.0m module
    for tag, hgt in (("low", 0.6), ("mid", 0.9), ("tall", 1.2)):
        wid = 0.55 if hgt < 1.0 else 0.65
        mats = [
            leaf_mat("vegetation/bush_leafy_cutout", "#9aa878"),  # 0: cards
            flat("#5a6b42", 0.95),  # 1: solid interior
        ]
        parts = [
            {"op": "box", "size": [1.0, hgt - 0.06, wid - 0.14], "pos": [0, (hgt - 0.06) / 2, 0], "mat": 1},
            card(1.02, hgt * 0.92, 0, hgt / 2, wid / 2 - 0.02),           # front face
            card(1.02, hgt * 0.92, 0, hgt / 2, -wid / 2 + 0.02, ry=180),  # back face
            card(1.02, wid * 0.9, 0, hgt - 0.02, 0, rx=90),               # top
            card(1.0, hgt * 0.5, 0, hgt * 0.32, 0, ry=90),                # end L (x=0 plane? no: end faces along x)
            card(1.0, hgt * 0.5, 0, hgt * 0.32, 0, ry=270),
        ]
        # end faces: planes at x = ±0.5 facing outward
        parts[4] = card(wid * 0.95, hgt * 0.7, 0.5 - 0.02, hgt * 0.4, 0, ry=90)
        parts[5] = card(wid * 0.95, hgt * 0.7, -0.5 + 0.02, hgt * 0.4, 0, ry=270)
        lod1 = [p for p in parts[:4]]
        lod2 = [parts[1], parts[3]]
        emit({
            "id": f"vegetation.hedge.straight.{tag}", "label": f"Trimmed Hedge Module 1m ({tag} {hgt}m)",
            "category": "vegetation",
            "tags": ["vegetation", "hedge", "garden", "modular", "class:vegetation"],
            "bbox": [1.02, round(hgt + 0.02, 2), round(wid, 2)],
            "materials": mats,
            "variants": [
                {"name": "dusty_green", "partColors": ["#d0d8b0", "#5f6b45"]},
                {"name": "dry_olive", "partColors": ["#e0d8b0", "#7a7a4e"]},
                {"name": "monsoon_deep", "partColors": ["#a8c898", "#4a5c38"]},
                {"name": "kanti_dark", "partColors": ["#b8c8a0", "#3e4e30"]},
            ],
            "parts": parts, "lod1": lod1, "lod2": lod2,
            "notes": HEDGE_REF + f" Spec: {hgt}m tall x 1.0m module (place side by side for runs).",
        })
    # corner module (L-corner): two boxes at right angle
    for tag, hgt in (("mid", 0.9), ("tall", 1.2)):
        wid = 0.6
        mats = [leaf_mat("vegetation/bush_leafy_cutout", "#9aa878"), flat("#5a6b42", 0.95)]
        parts = [
            {"op": "box", "size": [1.0, hgt - 0.06, wid - 0.14], "pos": [-0.25, (hgt - 0.06) / 2, 0], "mat": 1},
            {"op": "box", "size": [wid - 0.14, hgt - 0.06, 1.0], "pos": [0.25 - wid / 2 + wid / 2 - 0.25, (hgt - 0.06) / 2, -0.25], "mat": 1},
            card(1.0, hgt * 0.92, -0.25, hgt / 2, wid / 2 - 0.02),
            card(1.0, hgt * 0.92, -0.25, hgt / 2, -wid / 2 + 0.02, ry=180),
            card(wid * 0.95, hgt * 0.7, -0.75 + 0.02, hgt * 0.4, 0, ry=90),
            card(wid * 0.95, hgt * 0.92, wid / 2 - 0.02, hgt / 2, -0.25, ry=90),
            card(1.0, wid * 0.9, -0.25, hgt - 0.02, 0, rx=90),
            card(1.0, wid * 0.9, 0.25, hgt - 0.02, -0.25, rx=90),
        ]
        emit({
            "id": f"vegetation.hedge.corner.{tag}", "label": f"Trimmed Hedge Corner L ({hgt}m)",
            "category": "vegetation",
            "tags": ["vegetation", "hedge", "garden", "modular", "corner", "class:vegetation"],
            "bbox": [1.1, round(hgt + 0.02, 2), 1.1],
            "materials": mats,
            "variants": [
                {"name": "dusty_green", "partColors": ["#d0d8b0", "#5f6b45"]},
                {"name": "dry_olive", "partColors": ["#e0d8b0", "#7a7a4e"]},
                {"name": "monsoon_deep", "partColors": ["#a8c898", "#4a5c38"]},
            ],
            "parts": parts, "lod1": parts[:2] + [parts[2]], "lod2": [parts[2]],
            "notes": HEDGE_REF + " L-corner module for turning hedge runs at plot corners.",
        })
    # untrimmed bush: 3 crossed cards + inner dark sphere volume
    BUSH_REF = ("Reference: untrimmed roadside/plot-corner bush — the wild shrub of "
                "empty Jaipur plots: irregular, sparse at the base, dusty. Built as "
                "crossed cutout cards over a dark under-volume (sphere cluster).")
    for tex, extra_tag, season in (
        ("vegetation/bush_leafy_cutout", "scrub",
         [("dusty_green", "#d0d8b0"), ("dry_olive", "#e0d8b0"), ("monsoon_deep", "#a8c898")]),
        ("vegetation/bush_lantana_cutout", "lantana",
         [("orange_bloom", "#ffd8b0"), ("dry_season", "#e0d8b0"), ("monsoon_deep", "#a8c898")]),
    ):
        for tag, R0 in (("small", 0.45), ("medium", 0.7), ("large", 0.95)):
            w = R0 * 2.4
            h = R0 * 1.5
            mats = [leaf_mat(tex, "#c8c8a0"), flat("#4a5c38", 0.95)]
            parts = [
                {"op": "sphere", "size": [R0 * 0.75], "pos": [0, h * 0.38, 0], "seg": 6, "mat": 1},
                card(w, h, 0, h * 0.52, 0),
                card(w, h, 0, h * 0.52, 0, ry=60),
                card(w * 0.9, h * 0.9, 0, h * 0.5, 0, ry=120),
                card(w * 0.75, h * 0.8, R0 * 0.3, h * 0.35, R0 * 0.2, ry=25, rx=10),
            ]
            emit({
                "id": f"vegetation.bush.untrimmed.{extra_tag}.{tag}",
                "label": f"{'Lantana' if extra_tag == 'lantana' else 'Untrimmed Leafy'} Bush ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "bush", "exterior", "wild", extra_tag, "class:vegetation"],
                "bbox": [round(w + 0.1, 2), round(h + 0.05, 2), round(w + 0.1, 2)],
                "materials": mats,
                "variants": season_variants(0, 2, season),
                "parts": parts,
                "lod1": parts[:4],
                "lod2": [parts[0], parts[1]],
                "notes": BUSH_REF + f" Spec: ~{R0 * 2}m wide, {h:.1f}m tall.",
            })


# ================================================================ FLOWERING BUSHES
FLOWER_REF = ("Reference: the flowering shrubs of Jaipur compounds — bougainvillea "
              "(bougainvillea, the MAGENTA fence-creeper, clipped into bushes on "
              "compound walls), gudhal hibiscus (red, temple offerings), chandni "
              "(white pinwheel flowers), jaswandi. Crossed cards over dark volume.")

def flowering_bushes_set():
    fams = [
        ("bougainvillea", "Bougainvillea Bush (Magenta)", "vegetation/bush_bougainvillea_cutout",
         [("magenta_bloom", "#ffc8e0"), ("deep_magenta", "#e8a8d0"), ("faded_pink", "#ffd8e8"), ("sparse", "#d8d0c8")]),
        ("hibiscus", "Hibiscus Gudhal Bush (Red)", "vegetation/bush_hibiscus_cutout",
         [("red_bloom", "#ffb0a0"), ("deep_red", "#e88888"), ("fresh_green", "#b8d8a0")]),
        ("chandni", "Chandni Bush (White)", "vegetation/bush_chandni_cutout",
         [("white_bloom", "#f8f0e8"), ("ivory", "#e8e0d0"), ("fresh_green", "#b8d8a0")]),
        ("jaswandi", "Jaswandi Bush (Pink)", "vegetation/bush_jaswandi_cutout",
         [("pink_bloom", "#ffd0e8"), ("deep_pink", "#f0a8d8"), ("fresh_green", "#b8d8a0")]),
        ("croton", "Croton Shrub (Spotted Leaves)", "vegetation/bush_croton_cutout",
         [("red_yellow", "#e8b888"), ("golden", "#f0d8a0"), ("deep_red", "#d88868")]),
    ]
    for fp, label, tex, season in fams:
        for tag, R0, H0 in (("small", 0.4, 0.5), ("medium", 0.65, 0.8)):
            w = R0 * 2.2
            h = H0
            mats = [leaf_mat(tex, "#ffffff"), flat("#3e4e30", 0.95)]
            parts = [
                {"op": "sphere", "size": [R0 * 0.7], "pos": [0, h * 0.36, 0], "seg": 6, "mat": 1},
                card(w, h, 0, h * 0.52, 0),
                card(w, h, 0, h * 0.52, 0, ry=55),
                card(w * 0.92, h * 0.92, 0, h * 0.5, 0, ry=110),
                card(w * 0.8, h * 0.85, R0 * 0.25, h * 0.4, R0 * 0.15, ry=30, rx=8),
            ]
            emit({
                "id": f"vegetation.bush.flower.{fp}.{tag}", "label": f"{label} ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "bush", "flowering", "garden", fp, "class:vegetation"],
                "bbox": [round(w + 0.08, 2), round(h + 0.04, 2), round(w + 0.08, 2)],
                "materials": mats,
                "variants": season_variants(0, 2, season),
                "parts": parts,
                "lod1": parts[:4],
                "lod2": [parts[0], parts[1]],
                "notes": FLOWER_REF + f" Spec: ~{w:.1f}m x {h:.1f}m.",
            })
    # bougainvillea climber on wall patch (vertical card version) — the compound-wall look
    mats = [leaf_mat("vegetation/bush_bougainvillea_cutout", "#ffffff"), flat("#8a7a6a", 0.95)]
    for tag, W, H in (("panel", 2.0, 1.8), ("strip", 3.0, 1.2)):
        parts = [
            card(W, H, 0, H / 2, 0.03, ry=0),
            card(W, H, 0, H / 2, -0.03, ry=180),
            card(W * 0.9, H * 0.9, 0, H * 0.48, 0, ry=12),
        ]
        emit({
            "id": f"vegetation.bush.creeper.{tag}", "label": f"Bougainvillea Creeper Panel ({W}x{H}m)",
            "category": "vegetation",
            "tags": ["vegetation", "bush", "creeper", "wall", "garden", "class:vegetation"],
            "bbox": [W, H, 0.14],
            "materials": mats,
            "variants": season_variants(0, 2,
                [("magenta_bloom", "#ffc8e0"), ("deep_magenta", "#e8a8d0"),
                 ("sparse_leafy", "#c8d0b8"), ("paper_white", "#f8f0f0")]),
            "parts": parts, "lod1": parts[:2], "lod2": [parts[0]],
            "notes": ("Reference: bougainvillea spilling over a compound wall — place "
                      "flat against wall faces (z=0 at the wall). MAGENTA color pop."),
        })


# ================================================================ CACTUS / AGAVE
CACTUS_REF = ("Reference: Echinopsis/Opuntia — cactus in pots and dry gardens "
              "(Rajasthan's arid climate suits them; common in police-station and "
              "highway plantations). Opuntia pads are flat ovals; tall columnar "
              "Euphorbia/Cereus in pots outside sarkari offices.")

def cactus_agave_set():
    pad_mat = {"tex": "vegetation/cactus_pad_a", "color": "#a8c8a0", "roughness": 0.7, "metalness": 0.0}
    # single pad + 2-3 pad cluster + pillar cactus + flowering pad
    emit({
        "id": "vegetation.cactus.pad.single", "label": "Prickly Pear Cactus Single Pad",
        "category": "vegetation",
        "tags": ["vegetation", "cactus", "arid", "garden", "class:vegetation"],
        "bbox": [0.55, 0.7, 0.22],
        "materials": [pad_mat],
        "variants": [
            {"name": "dusty_green", "partColors": ["#a8c8a0"]},
            {"name": "pale_dry", "partColors": ["#c8c8a0"]},
            {"name": "deep_green", "partColors": ["#88b088"]},
        ],
        "parts": [
            # pad = flattened cyl rotated to face +Z
            {"op": "cyl", "size": [0.26, 0.26, 0.16], "pos": [0, 0.34, 0], "rot": [0, 0, 90], "seg": 10, "mat": 0},
            {"op": "sphere", "size": [0.26], "pos": [0, 0.12, 0], "seg": 8, "mat": 0},
        ],
        "lod1": [{"op": "sphere", "size": [0.28], "pos": [0, 0.3, 0], "seg": 5, "mat": 0}],
        "lod2": [{"op": "sphere", "size": [0.28], "pos": [0, 0.3, 0], "seg": 3, "mat": 0}],
        "notes": CACTUS_REF + " Opuntia single pad ~0.55m; flattened cylinder + soil mound base.",
    })
    # pad cluster (3 pads angles)
    pads = [{"op": "cyl", "size": [0.22, 0.22, 0.14], "pos": [0, 0.3, 0], "rot": [0, 0, 90], "seg": 9, "mat": 0},
            {"op": "cyl", "size": [0.19, 0.19, 0.12], "pos": [0.18, 0.52, 0], "rot": [0, 0, 75], "seg": 9, "mat": 0},
            {"op": "cyl", "size": [0.17, 0.17, 0.12], "pos": [-0.2, 0.44, 0.02], "rot": [0, 0, 105], "seg": 9, "mat": 0},
            {"op": "sphere", "size": [0.24], "pos": [0, 0.1, 0], "seg": 7, "mat": 0}]
    emit({
        "id": "vegetation.cactus.pad.cluster", "label": "Prickly Pear Cactus Cluster (3 Pads)",
        "category": "vegetation",
        "tags": ["vegetation", "cactus", "arid", "garden", "class:vegetation"],
        "bbox": [0.8, 0.75, 0.3],
        "materials": [pad_mat],
        "variants": [
            {"name": "dusty_green", "partColors": ["#a8c8a0"]},
            {"name": "pale_dry", "partColors": ["#c8c8a0"]},
            {"name": "deep_green", "partColors": ["#88b088"]},
        ],
        "parts": pads,
        "lod1": pads[:3], "lod2": [pads[3]],
        "notes": CACTUS_REF + " Cluster of 3 angled opuntia pads.",
    })
    # flowering pad
    emit({
        "id": "vegetation.cactus.pad.flowering", "label": "Flowering Prickly Pear Cactus",
        "category": "vegetation",
        "tags": ["vegetation", "cactus", "arid", "flowering", "garden", "class:vegetation"],
        "bbox": [0.6, 0.9, 0.25],
        "materials": [pad_mat, flat("#e88858", 0.8)],
        "variants": [
            {"name": "orange_bloom", "partColors": ["#a8c8a0", "#ff9868"]},
            {"name": "yellow_bloom", "partColors": ["#a8c8a0", "#f0d058"]},
            {"name": "pink_bloom", "partColors": ["#a8c8a0", "#f090b0"]},
        ],
        "parts": pads[:1] + [
            {"op": "cyl", "size": [0.16, 0.16, 0.12], "pos": [0.16, 0.52, 0], "rot": [0, 0, 78], "seg": 8, "mat": 0},
            {"op": "sphere", "size": [0.22], "pos": [0, 0.1, 0], "seg": 7, "mat": 0},
            {"op": "sphere", "size": [0.07], "pos": [0.28, 0.68, 0], "seg": 6, "mat": 1},
            {"op": "sphere", "size": [0.06], "pos": [0.14, 0.72, 0.03], "seg": 6, "mat": 1},
        ],
        "lod1": pads[:1] + [{"op": "sphere", "size": [0.07], "pos": [0.28, 0.68, 0], "seg": 4, "mat": 1}],
        "lod2": [{"op": "sphere", "size": [0.26], "pos": [0, 0.34, 0], "seg": 3, "mat": 0}],
        "notes": CACTUS_REF + " Opuntia with spring blooms on pad edges.",
    })
    # pillar cactus (Euphorbia)
    for tag, H in (("short", 0.9), ("tall", 1.6)):
        segs = 3 if H > 1.2 else 2
        parts = [{"op": "cyl", "size": [0.09, 0.13, H * 0.8], "pos": [0, H * 0.4, 0], "seg": 10, "mat": 0}]
        for i in range(segs):
            parts.append({"op": "cyl", "size": [0.05, 0.07, H * 0.3],
                          "pos": [0.12 * (1 if i % 2 == 0 else -1), H * (0.55 + i * 0.18), 0],
                          "rot": [0, 0, 35 * (1 if i % 2 == 0 else -1)], "seg": 8, "mat": 0})
        parts.append({"op": "cone", "size": [0.09, 0.12], "pos": [0, H * 0.86, 0], "seg": 8, "mat": 0})
        emit({
            "id": f"vegetation.cactus.pillar.{tag}", "label": f"Columnar Cactus Euphorbia ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "cactus", "arid", "garden", "class:vegetation"],
            "bbox": [0.45, round(H + 0.05, 2), 0.3],
            "materials": [pad_mat],
            "variants": [
                {"name": "dusty_green", "partColors": ["#a8c8a0"]},
                {"name": "pale_dry", "partColors": ["#c8c8a0"]},
                {"name": "deep_green", "partColors": ["#88b088"]},
            ],
            "parts": parts,
            "lod1": [parts[0], parts[1] if len(parts) > 2 else parts[-1]],
            "lod2": [parts[0]],
            "notes": CACTUS_REF + f" Euphorbia trigona look, H={H}m; classic sarkari-office pot plant.",
        })
    # agave
    AGAVE_REF = ("Reference: Agave americana — the spiky century plant of Rajasthan's "
                 "arid gardens and rocky slopes; thick sword leaves radiating from base. "
                 "Leaves = cones tilted outward in a radial fan.")
    parts = []
    for i in range(9):
        ang = i * 40
        parts.append({"op": "cone", "size": [0.07, 0.6],
                      "pos": [math.sin(math.radians(ang)) * 0.14, 0.28, math.cos(math.radians(ang)) * 0.14],
                      "rot": [0, ang, 42], "seg": 5, "mat": 0})
    for i in range(6):
        ang = i * 60 + 20
        parts.append({"op": "cone", "size": [0.05, 0.42],
                      "pos": [math.sin(math.radians(ang)) * 0.1, 0.22, math.cos(math.radians(ang)) * 0.1],
                      "rot": [0, ang, 58], "seg": 4, "mat": 0})
    emit({
        "id": "vegetation.cactus.agave", "label": "Agave Century Plant",
        "category": "vegetation",
        "tags": ["vegetation", "cactus", "agave", "arid", "garden", "class:vegetation"],
        "bbox": [1.0, 0.75, 1.0],
        "materials": [pad_mat],
        "variants": [
            {"name": "blue_grey", "partColors": ["#a8b8b8"]},
            {"name": "dusty_green", "partColors": ["#98b088"]},
            {"name": "dry_pale", "partColors": ["#c0c0a0"]},
        ],
        "parts": parts, "lod1": parts[:9], "lod2": parts[:5],
        "notes": AGAVE_REF + " Radial cone-fan; ~0.9m spread, spiky silhouette.",
    })


# ================================================================ BANANA / SUGARCANE / BAMBOO
def big_plants_set():
    BANANA_REF = ("Reference: Musa paradisiaca — banana in courtyards and kitchen "
                  "gardens; pseudostem (lathe) + huge paddle leaves (cutout cards) "
                  "radiating with torn wind-split edges. 2-3m.")
    for tag, H, n in (("small", 1.6, 6), ("medium", 2.4, 8), ("clump", 3.0, 10)):
        mats = [bark_mat("vegetation/terracotta_a", "#b8c890"),  # stem (greenish)
                leaf_mat("vegetation/leaves_banana_cutout")]
        parts = [{"op": "cyl", "size": [0.07, 0.12, H * 0.55], "pos": [0, H * 0.275, 0], "seg": 8, "mat": 0}]
        lw = H * 0.55
        for i in range(n):
            ang = i * (360 / n)
            parts.append({"op": "plane", "size": [lw, lw * 0.62],
                          "pos": [round(math.sin(math.radians(ang)) * 0.28, 3),
                                  round(H * 0.55 + lw * 0.22, 3),
                                  round(math.cos(math.radians(ang)) * 0.28, 3)],
                          "rot": [-25 if i % 2 else -38, ang, 0], "mat": 1})
        # stems for clump
        extra = []
        if tag == "clump":
            for sx, sz, sh in ((-0.3, 0.15, 0.75), (0.25, -0.2, 0.85), (0.1, 0.3, 0.6)):
                extra.append({"op": "cyl", "size": [0.05, 0.09, H * 0.5 * sh],
                              "pos": [sx, H * 0.25 * sh, sz], "seg": 6, "mat": 0})
                for i in range(3):
                    ang = i * 120 + sx * 90
                    extra.append({"op": "plane", "size": [lw * 0.7, lw * 0.45],
                                  "pos": [round(sx + math.sin(math.radians(ang)) * 0.2, 3),
                                          round(H * 0.5 * sh + lw * 0.16, 3),
                                          round(sz + math.cos(math.radians(ang)) * 0.2, 3)],
                                  "rot": [-30, ang, 0], "mat": 1})
        W = max(1.6, lw * 1.3)
        emit({
            "id": f"vegetation.plant.banana.{tag}", "label": f"Banana Plant ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "banana", "garden", "courtyard", "class:vegetation"],
            "bbox": [round(W, 2), round(H + 0.1, 2), round(W, 2)],
            "materials": mats,
            "variants": season_variants(1, 2, [
                ("monsoon_lush", "#b8e0a0"), ("dusty_summer", "#d0d0a8"),
                ("wind_torn", "#c0cc98")]),
            "parts": parts + extra,
            "lod1": parts[:1] + parts[1:5],
            "lod2": [parts[0], {"op": "plane", "size": [lw * 1.1, lw * 0.7],
                                "pos": [0, round(H * 0.6, 3), 0], "rot": [-30, 0, 0], "mat": 1},
                     {"op": "plane", "size": [lw * 1.1, lw * 0.7],
                      "pos": [0, round(H * 0.6, 3), 0], "rot": [-30, 70, 0], "mat": 1}],
            "notes": BANANA_REF + f" Spec: H={H}m, {n} leaf cards.",
        })
    SUGAR_REF = ("Reference: sugarcane patch — field-edge crop of the Jaipur rural "
                 "belt; tall cane stalks (cyl) with arching blade cards. 2.5-3m.")
    for tag, W in (("small", 1.2), ("large", 2.2)):
        mats = [flat("#9aad68", 0.85), leaf_mat("vegetation/leaves_sugarcane_cutout")]
        parts = []
        for i in range(6 if tag == "small" else 12):
            x = ((i * 37) % 100) / 100 * W - W / 2
            z = (((i * 61) % 100) / 100 - 0.5) * 1.2
            h = 2.2 + ((i * 29) % 40) / 100
            lean = ((i % 5) - 2) * 4
            parts.append({"op": "cyl", "size": [0.025, 0.035, h], "pos": [x, h / 2, z],
                          "rot": [0, 0, lean], "seg": 5, "mat": 0})
            if i % 2 == 0:
                parts.append({"op": "plane", "size": [0.9, 2.4], "pos": [x, h * 0.62, z],
                              "rot": [0, (i * 53) % 360, 0], "mat": 1})
        emit({
            "id": f"vegetation.crop.sugarcane.{tag}", "label": f"Sugarcane Patch ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "crop", "sugarcane", "rural", "field", "class:vegetation"],
            "bbox": [round(W + 0.2, 2), 3.1, 1.5],
            "materials": mats,
            "variants": season_variants(1, 2, [
                ("green_gold", "#d8e8b0"), ("dry_harvest", "#e8e0c0"), ("fresh", "#c0d8a0")]),
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
            "notes": SUGAR_REF + f" Spec: {W}m patch, stalks to 2.6m.",
        })
    BAMBOO_REF = ("Reference: Dendrocalamus bamboo clump — parks, schools, and the "
                  "yellow-tinged dried clumps of the Aravalli edges. Culms = tall "
                  "cyls with leaf-fan cards at nodes.")
    for fp, stem_col, season, extra in (
        ("green", "#8aa85c", [("monsoon_lush", "#c8e0a8"), ("dusty", "#d8d8b0")], None),
        ("dry", "#c8b878", [("dry_gold", "#e8d8a8"), ("bleached", "#f0e8c8")], None),
    ):
        for tag, H, n in (("small", 3.5, 4), ("large", 5.5, 7)):
            mats = [flat(stem_col, 0.8), leaf_mat("vegetation/leaves_bamboo_cutout")]
            parts = []
            for i in range(n):
                x = ((i * 43) % 100) / 100 * 1.4 - 0.7
                z = (((i * 67) % 100) / 100 - 0.5) * 1.2
                lean = ((i % 4) - 1.5) * 3.5
                parts.append({"op": "cyl", "size": [0.035, 0.05, H * (0.75 + (i % 3) * 0.09)],
                              "pos": [x, H * (0.75 + (i % 3) * 0.09) / 2, z],
                              "rot": [(i % 3 - 1) * 4, 0, lean], "seg": 5, "mat": 0})
                for k in range(3):
                    ny = H * (0.5 + k * 0.18)
                    ang = i * 90 + k * 130
                    parts.append({"op": "plane", "size": [0.8, 1.2],
                                  "pos": [round(x + math.sin(math.radians(ang)) * 0.35, 3), ny,
                                          round(z + math.cos(math.radians(ang)) * 0.35, 3)],
                                  "rot": [(-20 if k % 2 else -35), ang, 0], "mat": 1})
            emit({
                "id": f"vegetation.bamboo.{fp}.{tag}", "label": f"Bamboo Clump ({fp}, {tag})",
                "category": "vegetation",
                "tags": ["vegetation", "bamboo", "park", fp, "class:vegetation"],
                "bbox": [1.7, round(H * 0.92 + 0.3, 2), 1.5],
                "materials": mats,
                "variants": season_variants(1, 2, season),
                "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
                "notes": BAMBOO_REF + f" Spec: H~{H}m clump of {n} culms.",
            })


hedge_set()
flowering_bushes_set()
cactus_agave_set()
big_plants_set()
print(f"PART B DONE: {COUNT['n']} recipes")
