#!/usr/bin/env python3
"""
w6_build_recipes_c.py — W6 vegetation part C: POTS & PLANTERS.
  - terracotta shapes via lathe profiles (the perfect pot op)
  - pots WITH plants (money, snake, tulsi pedestal!, hibiscus, chandni, croton,
    rose, marigold, jaswandi, aloe)
  - ceramic glazed, plastic, cement, grow bags, hanging baskets, window boxes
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


def variants_for(pot_idx, n_mats, colors):
    out = []
    for name, col in colors:
        pc = [None] * n_mats
        pc[pot_idx] = col
        out.append({"name": name, "partColors": pc})
    return out


def card(w, h, x, y, z, ry=0, rx=0, mat=1):
    return {"op": "plane", "size": [round(w, 3), round(h, 3)],
            "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": [rx, ry, 0], "mat": mat}


# pot lathe profiles: [r, y] pairs, y STRICTLY ascending (QA rule). The first two
# points (bottom center + bottom edge) sit 4mm apart in y so the rule holds; the
# 4mm dish is invisible at street scale and reads as a pot foot.
POT_PROFILES = {
    # classic tapered with rim
    # NOTE: profiles strictly y-ascending (spec rule); the pot "rim" reads from
    # the radial bulge, not an inner-edge dip.
    "standard": [[0.010, 0.00], [0.10, 0.004], [0.115, 0.02], [0.15, 0.16], [0.16, 0.22], [0.175, 0.26], [0.185, 0.30]],
    # tall narrow (kerala style)
    "tall": [[0.010, 0.00], [0.085, 0.004], [0.10, 0.05], [0.105, 0.24], [0.115, 0.42], [0.135, 0.46], [0.145, 0.50]],
    # wide bowl
    "bowl": [[0.010, 0.00], [0.14, 0.004], [0.16, 0.04], [0.21, 0.13], [0.245, 0.17]],
    # rimmed planter
    "rimmed": [[0.010, 0.00], [0.11, 0.004], [0.13, 0.05], [0.15, 0.18], [0.165, 0.20], [0.20, 0.225], [0.21, 0.25]],
    # bulbous surahi shape
    "surahi": [[0.010, 0.00], [0.09, 0.004], [0.10, 0.06], [0.155, 0.15], [0.17, 0.22], [0.125, 0.30], [0.135, 0.36], [0.15, 0.40]],
}

TERRA_REF = ("Reference: the unglazed terracotta matka-flower pot of every Jaipur "
             "nursery and courtyard — hand-thrown, warm red clay (vegetation/"
             "terracotta_a), aged pots get white water-stains (terracotta_aged_a). "
             "Classic shapes: tapered standard, tall, wide bowl, rimmed, surahi. "
             "Lathe profiles from real pot silhouettes; rim ring + base foot.")


def pot_parts(shape, scale, mat, seg=10):
    prof = [[round(r * scale, 4), round(y * scale, 4)] for r, y in POT_PROFILES[shape]]
    return {"op": "lathe", "profile": prof, "seg": seg, "mat": mat}


def soil_disc(scale, r, y, mat, seg=8):
    return {"op": "cyl", "size": [r, r, 0.03], "pos": [0, round(y, 4), 0], "seg": seg, "mat": mat}


def simple_plant(kind, pot_top_y, pot_r, mats, leaf_idx=1):
    """Returns parts list for a plant poking out of a pot of radius pot_r, top at y."""
    parts = []
    if kind == "money":  # trailing vine: 4 drooping cards around rim
        for i, ang in enumerate((0, 90, 180, 270)):
            x = round(math.sin(math.radians(ang)) * (pot_r + 0.04), 3)
            z = round(math.cos(math.radians(ang)) * (pot_r + 0.04), 3)
            parts.append({"op": "plane", "size": [0.34, 0.5],
                          "pos": [x, pot_top_y + 0.08, z], "rot": [0, ang, 0], "mat": leaf_idx})
        parts.append(card(0.3, 0.4, 0, pot_top_y + 0.22, 0))
    elif kind == "snake":  # upright blades
        for i in range(6):
            ang = i * 60
            r = 0.03 if i % 2 else 0.06
            parts.append({"op": "cyl", "size": [0.008, 0.03, 0.4 + (i % 3) * 0.08],
                          "pos": [round(math.sin(math.radians(ang)) * r, 3),
                                  pot_top_y + 0.2, round(math.cos(math.radians(ang)) * r, 3)],
                          "rot": [(i % 2) * 8 - 4, ang, (i % 3 - 1) * 6], "seg": 4, "mat": leaf_idx})
    elif kind == "tulsi":  # small bushy herb
        for i in range(4):
            parts.append(card(0.3 + (i % 2) * 0.06, 0.3, 0, pot_top_y + 0.14, 0, ry=i * 45))
    elif kind == "aloe":  # thick blades via cones
        for i in range(7):
            ang = i * 51
            parts.append({"op": "cone", "size": [0.035, 0.28],
                          "pos": [round(math.sin(math.radians(ang)) * 0.05, 3), pot_top_y + 0.12,
                                  round(math.cos(math.radians(ang)) * 0.05, 3)],
                          "rot": [0, ang, 38], "seg": 4, "mat": leaf_idx})
    elif kind == "croton" or kind == "hibiscus" or kind == "chandni" or kind == "jaswandi" or kind == "rose" or kind == "marigold":
        tex_card = {"croton": "vegetation/bush_croton_cutout",
                    "hibiscus": "vegetation/bush_hibiscus_cutout",
                    "chandni": "vegetation/bush_chandni_cutout",
                    "jaswandi": "vegetation/bush_jaswandi_cutout",
                    "rose": "vegetation/rose_bed_cutout",
                    "marigold": "vegetation/marigold_row_cutout"}[kind]
        # use the bush card as a mini bush above the pot (materials set by caller)
        for i in range(3):
            parts.append({"op": "plane", "size": [pot_r * 2.6, pot_r * 2.4],
                          "pos": [0, round(pot_top_y + pot_r * 1.1, 3), 0],
                          "rot": [0, i * 60, 0], "mat": leaf_idx})
    return parts


def potted(kind, pot_shape, scale, label, tex, plant_tex, tag_extra, plant_season=None,
           plant_scale=1.0):
    pot = pot_parts(pot_shape, scale, 0)
    top_y = POT_PROFILES[pot_shape][-1][1] * scale
    pot_r = max(p["profile"][0] for p in [pot]) if False else max(r for r, _ in pot["profile"])
    mats = [
        {"tex": tex, "color": "#ffffff", "roughness": 0.9, "metalness": 0.0},
        leaf_mat(plant_tex) if plant_tex else flat("#6a7a4a", 0.95),
    ]
    pot_rim = max(r for r, y in POT_PROFILES[pot_shape]) * scale
    parts = [pot, soil_disc(scale, pot_rim * 0.82, top_y * 0.92, 1, 8)]
    parts += simple_plant(kind, top_y * 0.92, pot_rim * 0.8, mats, 1)
    lod1 = [pot, parts[1]] + parts[2:4]
    pot_r_cyl = max(r for r, _ in pot["profile"])
    lod2 = [{"op": "cyl", "size": [round(pot_r_cyl * 0.82, 3), round(pot_r_cyl, 3),
             round(top_y, 3)], "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}]
    vid = f"vegetation.pot.{kind}.{pot_shape}"
    season = plant_season or [
        ("fresh", "#c8e0b0"), ("dusty", "#d8d0a8"), ("deep", "#a8c898")]
    emit({
        "id": vid, "label": label, "category": "vegetation",
        "tags": ["vegetation", "pot", "garden", "container", kind, tag_extra, "class:vegetation"],
        "bbox": [round(max(pot_rim, (pot_rim * 2.6) / 2 * plant_scale) * 2 + 0.06, 2),
                 round(top_y + pot_rim * 1.9 + 0.06, 2),
                 round(max(pot_rim, (pot_rim * 2.6) / 2) * 2 + 0.06, 2)],
        "materials": mats,
        "variants": [{"name": "terracotta", "partColors": [None, None]},
                     {"name": "aged", "partColors": ["#c8b8a8", None]},
                     {"name": "painted_white", "partColors": ["#e8e0d0", None]},
                     {"name": "painted_pink", "partColors": ["#d98a9a", None]}],
        "parts": parts, "lod1": lod1, "lod2": lod2,
        "notes": (f"Reference: potted {kind} in a {pot_shape} terracotta pot — the "
                  "standard Jaipur courtyard/nursery look. Lathe pot + soil + plant "
                  "cards. Pot color variants tint material 0 only."),
    })
    return vid


def pots_set():
    # bare pots (no plant) — for nurseries and stacking
    for shape, label, scale in (
        ("standard", "Terracotta Pot Standard", 0.55),
        ("standard", "Terracotta Pot Standard", 0.75),
        ("tall", "Terracotta Pot Tall", 0.5),
        ("bowl", "Terracotta Bowl Planter", 0.6),
        ("rimmed", "Terracotta Rimmed Planter", 0.6),
        ("surahi", "Terracotta Surahi Pot", 0.55),
    ):
        pot = pot_parts(shape, scale, 0)
        top_y = POT_PROFILES[shape][-1][1] * scale
        rim = max(r for r, _ in POT_PROFILES[shape]) * scale
        tag = "large" if scale >= 0.6 else "small"
        vid = f"vegetation.pot.bare.{shape}.{tag}"
        import os
        if (CAT / f"{vid}.json").exists():
            vid = f"vegetation.pot.bare.{shape}.{tag}2"
        emit({
            "id": vid, "label": f"{label} ({tag})", "category": "vegetation",
            "tags": ["vegetation", "pot", "terracotta", "garden", "container", "nursery", "class:vegetation"],
            "bbox": [round(rim * 2 + 0.04, 2), round(top_y + 0.03, 2), round(rim * 2 + 0.04, 2)],
            "materials": [
                {"tex": "vegetation/terracotta_a", "color": "#ffffff", "roughness": 0.9, "metalness": 0.0},
                {"tex": "vegetation/terracotta_aged_a", "color": "#ffffff", "roughness": 0.92, "metalness": 0.0},
            ],
            "variants": [
                {"name": "fresh_terracotta", "partColors": [None, None]},
                {"name": "aged", "partColors": [None, None]},
                {"name": "painted_white", "partColors": ["#e8e0d0", "#d5cfc0"]},
                {"name": "painted_pink", "partColors": ["#d98a9a", "#c27a88"]},
                {"name": "painted_teal", "partColors": ["#3f7f86", "#35707a"]},
                {"name": "painted_mustard", "partColors": ["#c9a52a", "#b8931f"]},
            ],
            "parts": [pot],
            "lod1": [{"op": "lathe", "profile": pot["profile"][:5], "seg": 7, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(top_y, 3)],
                      "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}],
            "notes": TERRA_REF + " Bare nursery pot (no plant) for stacks and rows.",
        })

    # aged/weathered version with wet stains
    for shape, tag in (("standard", "small"), ("tall", "small"), ("bowl", "small")):
        pot = pot_parts(shape, 0.55, 0)
        top_y = POT_PROFILES[shape][-1][1] * 0.55
        rim = max(r for r, _ in POT_PROFILES[shape]) * 0.55
        emit({
            "id": f"vegetation.pot.aged.{shape}.{tag}",
            "label": f"Aged Water-Stained Terracotta Pot ({shape})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "terracotta", "aged", "weathered", "class:vegetation"],
            "bbox": [round(rim * 2 + 0.04, 2), round(top_y + 0.03, 2), round(rim * 2 + 0.04, 2)],
            "materials": [{"tex": "vegetation/terracotta_aged_a", "color": "#ffffff",
                           "roughness": 0.92, "metalness": 0.0}],
            "variants": [
                {"name": "stained", "partColors": [None]},
                {"name": "heavily_aged", "partColors": ["#b8a890"]},
                {"name": "painted_chipped", "partColors": ["#8fa8b8"]},
            ],
            "parts": [pot],
            "lod1": [{"op": "lathe", "profile": pot["profile"][:5], "seg": 7, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(top_y, 3)],
                      "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}],
            "notes": TERRA_REF + " The abandoned-pot look: white mineral streaks, damp base.",
        })

    # potted plants
    potted("money", "standard", 0.5, "Potted Money Plant", "vegetation/terracotta_a",
           "vegetation/money_plant_a", "courtyard")
    potted("snake", "standard", 0.5, "Potted Snake Plant", "vegetation/terracotta_a",
           None, "courtyard")
    potted("snake", "tall", 0.55, "Potted Snake Plant (Tall Pot)", "vegetation/terracotta_a",
           None, "courtyard")
    potted("aloe", "bowl", 0.5, "Potted Aloe Vera", "vegetation/terracotta_a",
           "vegetation/aloe_a", "medicinal")
    potted("tulsi", "standard", 0.5, "Potted Tulsi Plant", "vegetation/terracotta_a",
           "vegetation/tulsi_plant_a", "sacred")
    for k in ("croton", "hibiscus", "chandni", "jaswandi", "rose", "marigold"):
        potted(k, "rimmed", 0.55, f"Potted {k.capitalize()}", "vegetation/terracotta_a",
               None, "flowering")

    # THE tulsi vrindavan pedestal (chowki) — class:detail
    TULSI_REF = ("Reference: the Tulsi vrindavan — a raised pedestal planter (chowki) "
                 "for holy basil at the center of traditional Rajasthani courtyards; "
                 "fired-clay or painted masonry, often whitewashed with red oche "
                 "bands; worshipped daily. Structure: square plinth, pedestal shaft, "
                 "octagonal rim bowl, tulsi bush, tiny kalash finial.")
    for mat_name, tex, base_col, band_col, season in (
        ("masonry", "vegetation/cement_pot_a", "#d8d0c0", "#b0402a",
         [("fresh", "#c8e0b0"), ("dusty", "#d0c8a0"), ("deep", "#a0c488")]),
        ("whitewash", "samples/plaster_pink_a", "#ece8dc", "#c85a3a",
         [("fresh", "#c8e0b0"), ("dusty", "#d0c8a0"), ("deep", "#a0c488")]),
        ("terracotta", "vegetation/terracotta_a", "#c88858", "#8a4a2a",
         [("fresh", "#c8e0b0"), ("dusty", "#d0c8a0"), ("deep", "#a0c488")]),
    ):
        mats = [
            {"tex": tex, "color": base_col, "roughness": 0.92, "metalness": 0.0},
            {"tex": tex, "color": band_col, "roughness": 0.85, "metalness": 0.0},
            leaf_mat("vegetation/tulsi_plant_a"),
        ]
        parts = [
            {"op": "box", "size": [0.55, 0.12, 0.55], "pos": [0, 0.06, 0], "mat": 0},
            {"op": "box", "size": [0.40, 0.10, 0.40], "pos": [0, 0.17, 0], "mat": 0},
            {"op": "cyl", "size": [0.17, 0.22, 0.30], "pos": [0, 0.37, 0], "seg": 8, "mat": 0},
            {"op": "cyl", "size": [0.22, 0.20, 0.10], "pos": [0, 0.57, 0], "seg": 8, "mat": 1},
            {"op": "cyl", "size": [0.235, 0.235, 0.025], "pos": [0, 0.633, 0], "seg": 8, "mat": 1},
            {"op": "cyl", "size": [0.19, 0.19, 0.03], "pos": [0, 0.66, 0], "seg": 8, "mat": 2},  # soil
        ]
        # tulsi bush: 4 crossed small cards + tiny kalash
        for i in range(4):
            parts.append(card(0.26, 0.24, 0, 0.80, 0, ry=i * 45, mat=2))
        parts.append(card(0.2, 0.18, 0.12, 0.72, 0.05, ry=30, rx=8, mat=2))
        parts.append({"op": "cone", "size": [0.045, 0.10], "pos": [0, 0.96, 0], "seg": 6, "mat": 1})
        parts.append({"op": "sphere", "size": [0.022], "pos": [0, 1.02, 0], "seg": 5, "mat": 1})
        emit({
            "id": f"vegetation.pot.tulsi.vrindavan.{mat_name}",
            "label": f"Tulsi Vrindavan Pedestal ({mat_name})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "tulsi", "sacred", "heritage", "courtyard",
                     "class:detail", "temple"],
            "bbox": [0.58, 1.06, 0.58],
            "materials": mats,
            "variants": [
                {"name": "aged", "partColors": [None, None, "#c8e0b0"]},
                {"name": "fresh_paint", "partColors": ["#e8e0d0", "#c85a3a", "#c8e0b0"]},
                {"name": "dusty_dry", "partColors": [None, None, "#d0c8a0"]},
            ],
            "parts": parts,
            "lod1": parts[:6] + [parts[6], parts[10]],
            "lod2": [parts[0], parts[2], parts[4], {"op": "plane", "size": [0.4, 0.3], "pos": [0, 0.8, 0], "mat": 2}],
            "notes": TULSI_REF + " class:detail — the courtyard's sacred heart.",
        })

    # ceramic glazed pots
    for col_name, col in (("teal", "#3f7f86"), ("indigo", "#33527a"),
                          ("mustard", "#c9a52a"), ("white", "#e8e4dc"),
                          ("maroon", "#7a2e2e")):
        pot = pot_parts("rimmed", 0.6, 0)
        top_y = POT_PROFILES["rimmed"][-1][1] * 0.6
        rim = max(r for r, _ in POT_PROFILES["rimmed"]) * 0.6
        emit({
            "id": f"vegetation.pot.ceramic.{col_name}",
            "label": f"Glazed Ceramic Pot ({col_name})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "ceramic", "glazed", "garden", "class:vegetation"],
            "bbox": [round(rim * 2 + 0.04, 2), round(top_y + 0.03, 2), round(rim * 2 + 0.04, 2)],
            "materials": [
                {"tex": "vegetation/terracotta_glaze_a", "color": col, "roughness": 0.35, "metalness": 0.05},
                flat("#5a4a38", 0.95),
            ],
            "variants": [
                {"name": "glossy", "partColors": [None, None]},
                {"name": "worn", "partColors": ["#e0d8cc", None]},
            ],
            "parts": [pot, {"op": "cyl", "size": [rim * 0.8, rim * 0.8, 0.02], "pos": [0, 0.01, 0], "seg": 8, "mat": 1}],
            "lod1": [{"op": "lathe", "profile": pot["profile"][:5], "seg": 7, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(top_y, 3)],
                      "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}],
            "notes": ("Reference: glazed ceramic pot from Jaipur's fancy nurseries "
                      "(Bapu Nagar / C-Scheme garden shops) — glossy crackle glaze."),
        })

    # plastic pots (nursery black + colored)
    for col_name, col in (("black", "#2e2e2e"), ("terracotta_plastic", "#b86a4a"),
                          ("green_plastic", "#4a7a4a"), ("pink_plastic", "#d98a9a"),
                          ("blue_plastic", "#4a6a9a")):
        pot = pot_parts("standard", 0.55, 0)
        top_y = POT_PROFILES["standard"][-1][1] * 0.55
        rim = max(r for r, _ in POT_PROFILES["standard"]) * 0.55
        emit({
            "id": f"vegetation.pot.plastic.{col_name}",
            "label": f"Plastic Nursery Pot ({col_name})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "plastic", "nursery", "garden", "class:vegetation"],
            "bbox": [round(rim * 2 + 0.04, 2), round(top_y + 0.03, 2), round(rim * 2 + 0.04, 2)],
            "materials": [{"tex": "vegetation/plastic_pot_a", "color": col,
                           "roughness": 0.55, "metalness": 0.0}],
            "variants": [
                {"name": "sun_faded", "partColors": ["#c8c0b4"]},
                {"name": "dusty", "partColors": [None]},
            ],
            "parts": [pot],
            "lod1": [{"op": "lathe", "profile": pot["profile"][:5], "seg": 7, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(top_y, 3)],
                      "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}],
            "notes": ("Reference: the ubiquitous cheap plastic nursery pot, stacked "
                      "outside every Jaipur sabzi-adjacent nursery; sun-bleached fast."),
        })

    # cement planters
    for tag, shape, scale in (("cube", None, None), ("round", "rimmed", 0.8), ("low_bowl", "bowl", 0.9)):
        if shape is None:  # cube planter
            parts = [
                {"op": "box", "size": [0.42, 0.34, 0.42], "pos": [0, 0.17, 0], "mat": 0},
                {"op": "box", "size": [0.50, 0.05, 0.50], "pos": [0, 0.365, 0], "mat": 0},
                {"op": "box", "size": [0.36, 0.03, 0.36], "pos": [0, 0.37, 0], "mat": 1},
            ]
            bb = [0.52, 0.4, 0.52]
            lod1 = parts[:2]
            lod2 = [parts[0]]
            rim = 0.21
            top_y = 0.34
        else:
            pot = pot_parts(shape, scale, 0)
            top_y = POT_PROFILES[shape][-1][1] * scale
            rim = max(r for r, _ in POT_PROFILES[shape]) * scale
            parts = [pot, {"op": "cyl", "size": [rim * 0.78, rim * 0.78, 0.025],
                           "pos": [0, round(top_y * 0.94, 3), 0], "seg": 8, "mat": 1}]
            bb = [round(rim * 2 + 0.04, 2), round(top_y + 0.03, 2), round(rim * 2 + 0.04, 2)]
            lod1 = [pot]
            lod2 = [{"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(top_y, 3)],
                     "pos": [0, round(top_y / 2, 3), 0], "seg": 5, "mat": 0}]
        emit({
            "id": f"vegetation.pot.cement.{tag}", "label": f"Cement Planter ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "cement", "garden", "modern", "class:vegetation"],
            "bbox": bb,
            "materials": [{"tex": "vegetation/cement_pot_a", "color": "#ffffff",
                           "roughness": 0.95, "metalness": 0.0},
                          flat("#4a3a2e", 0.98)],
            "variants": [
                {"name": "raw", "partColors": [None, None]},
                {"name": "painted_white", "partColors": ["#e8e4dc", None]},
                {"name": "painted_pink", "partColors": ["#d98a9a", None]},
                {"name": "stained", "partColors": ["#b0a890", None]},
            ],
            "parts": parts, "lod1": lod1, "lod2": lod2,
            "notes": ("Reference: cast-cement planters of traffic islands and new "
                      "colonies; raw grey, water-stained. Soil disc on top."),
        })

    # grow bags
    for tag, D, H in (("small", 0.24, 0.24), ("medium", 0.30, 0.30), ("large", 0.36, 0.35)):
        emit({
            "id": f"vegetation.pot.growbag.{tag}", "label": f"Poly Grow Bag ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "growbag", "garden", "rooftop", "class:vegetation"],
            "bbox": [D, H + 0.03, D],
            "materials": [{"tex": "vegetation/growbag_a", "color": "#2a2a2a",
                           "roughness": 0.9, "metalness": 0.0},
                          flat("#4a3a2e", 0.98)],
            "variants": [{"name": "black", "partColors": [None, None]},
                         {"name": "grey", "partColors": ["#5a5a5a", None]},
                         {"name": "green", "partColors": ["#3a5a3a", None]}],
            "parts": [
                {"op": "cyl", "size": [D / 2, D / 2 * 0.96, H], "pos": [0, H / 2, 0], "seg": 10, "mat": 0},
                {"op": "cyl", "size": [D / 2 * 0.92, D / 2 * 0.92, 0.02], "pos": [0, H + 0.005, 0], "seg": 8, "mat": 1},
            ],
            "lod1": [{"op": "cyl", "size": [D / 2, D / 2 * 0.96, H], "pos": [0, H / 2, 0], "seg": 6, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [D / 2, D / 2 * 0.96, H], "pos": [0, H / 2, 0], "seg": 4, "mat": 0}],
            "notes": ("Reference: rooftop-kitchen-garden poly grow bags (terrace "
                      "vegetable culture of Jaipur); woven black geo-textile."),
        })

    # hanging basket (with chains + hooks) — the balcony look
    HANG_REF = ("Reference: hanging basket on a Jaipur balcony/verandah — coir or "
                "plastic liner in a wire frame, three chains meeting a hook; planted "
                "with money plant or rose.")
    for plant_kind, ptex in (("money", "vegetation/money_plant_a"),
                             ("flowering", "vegetation/bush_chandni_cutout")):
        mats = [flat("#6a5a4a", 0.6, {"metalness": 0.6}),  # wire
                leaf_mat(ptex)]  # plant
        parts = [
            {"op": "lathe", "profile": [[0.005, 0.0], [0.16, 0.004], [0.19, 0.12], [0.16, 0.155], [0.13, 0.17]], "seg": 10, "mat": 1},
            {"op": "cyl", "size": [0.17, 0.17, 0.02], "pos": [0, 0.01, 0], "seg": 8, "mat": 1},  # soil
        ]
        # chains: 3 thin tubes from rim to apex
        for i in range(3):
            ang = i * 120
            x0 = round(math.sin(math.radians(ang)) * 0.18, 3)
            z0 = round(math.cos(math.radians(ang)) * 0.18, 3)
            x1 = round(math.sin(math.radians(ang)) * 0.045, 3)
            z1 = round(math.cos(math.radians(ang)) * 0.045, 3)
            parts.append({"op": "tube", "path": [[x0, 0.14, z0], [x1, 0.5, z1], [0, 0.55, 0]],
                          "r": 0.006, "seg": 3, "mat": 0})
        parts.append({"op": "torus" if False else "cyl", "size": [0.02, 0.02, 0.08], "pos": [0, 0.56, 0], "rot": [0, 0, 90], "seg": 6, "mat": 0})
        # trailing plant foliage
        for i in range(4):
            ang = i * 90
            parts.append(card(0.26, 0.36, round(math.sin(math.radians(ang)) * 0.14, 3),
                              0.05, round(math.cos(math.radians(ang)) * 0.14, 3), ry=ang, rx=12))
        parts.append(card(0.24, 0.2, 0, 0.16, 0))
        emit({
            "id": f"vegetation.pot.hanging.{plant_kind}",
            "label": f"Hanging Basket ({plant_kind})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "hanging", "balcony", "garden", "class:vegetation"],
            "bbox": [0.44, 0.62, 0.44],
            "materials": mats,
            "variants": [
                {"name": "green_trail", "partColors": [None, "#c8e0b0"]},
                {"name": "dusty", "partColors": [None, "#d0c8a0"]},
                {"name": "dry", "partColors": [None, "#e0d8b0"]},
            ],
            "parts": parts,
            "lod1": parts[:2] + parts[2:5],
            "lod2": [{"op": "cyl", "size": [0.17, 0.12, 0.18], "pos": [0, 0.09, 0], "seg": 5, "mat": 1},
                     {"op": "cyl", "size": [0.006, 0.006, 0.42], "pos": [0, 0.33, 0], "seg": 3, "mat": 0}],
            "notes": HANG_REF + " Chains are tube ops; hook included.",
        })

    # window box planter (rectangular, with flowers)
    for tag, W in (("short", 0.6), ("long", 1.0)):
        mats = [{"tex": "vegetation/cement_pot_a", "color": "#c8b8a8", "roughness": 0.92, "metalness": 0.0},
                leaf_mat("vegetation/marigold_row_cutout")]
        parts = [
            {"op": "box", "size": [W, 0.16, 0.18], "pos": [0, 0.08, 0], "mat": 0},
            {"op": "box", "size": [W - 0.04, 0.02, 0.15], "pos": [0, 0.165, 0], "mat": 1},
        ]
        # marigold rows on top
        parts.append({"op": "plane", "size": [W - 0.08, 0.14], "pos": [0, 0.24, 0.02], "rot": [80, 0, 0], "mat": 1})
        parts.append({"op": "plane", "size": [W - 0.08, 0.12], "pos": [0, 0.24, -0.02], "rot": [-80, 0, 0], "mat": 1})
        emit({
            "id": f"vegetation.pot.windowbox.{tag}", "label": f"Window Box Planter ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "windowbox", "balcony", "garden", "class:vegetation"],
            "bbox": [W, 0.3, 0.2],
            "materials": mats,
            "variants": [
                {"name": "marigold", "partColors": [None, "#ffd8a0"]},
                {"name": "terracotta_box", "partColors": ["#b87858", None]},
                {"name": "painted_teal", "partColors": ["#3f7f86", None]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[2]],
            "notes": ("Reference: window box with marigolds on old-city balconies; "
                      "flat against the sill."),
        })


pots_set()
print(f"PART C DONE: {COUNT['n']} recipes")
