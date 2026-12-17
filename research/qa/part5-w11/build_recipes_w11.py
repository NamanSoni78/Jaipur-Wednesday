#!/usr/bin/env python3
"""Part 5 Work Order 11 — 14 PBR-textured handmade_p5w11 recipes + 20 handmade_z16 night upgrades."""

import json
import subprocess
from pathlib import Path

ROOT = Path("/dev/shm/jw-w11")
OUT_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w11"
Z16_CAT = ROOT / "public/assets/objects/catalog/handmade_z16"
INDEX_PATH = ROOT / "public/assets/objects/index.json"


def mat(color, roughness=0.82, metalness=0.05, tex=None, emissive=None, emissiveIntensity=None):
    m = {"color": color, "roughness": roughness, "metalness": metalness}
    if tex:
        m["tex"] = tex
    if emissive:
        m["emissive"] = emissive
        m["emissiveIntensity"] = emissiveIntensity if emissiveIntensity is not None else 1.4
    return m


def box(pos, size, m_idx, rot=None):
    p = {"op": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": m_idx}
    if rot: p["rot"] = [round(v, 4) for v in rot]
    return p


def cyl(pos, size, m_idx, seg=12, rot=None):
    p = {"op": "cyl", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "mat": m_idx, "seg": seg}
    if rot: p["rot"] = [round(v, 4) for v in rot]
    return p


def sph(pos, r, m_idx, seg=10):
    return {"op": "sphere", "pos": [round(v, 3) for v in pos], "size": [round(r, 3)], "mat": m_idx, "seg": seg}


def make_var(name, n_mats, overrides):
    cols = [None] * n_mats
    for k, v in overrides.items(): cols[k] = v
    return {"name": name, "partColors": cols}


def recipe(rid, label, bbox, mats, parts, variants, anchors=None, tags=None):
    t = ["handmade", "p5w11", "z16", "class:detail"] + (tags or [])
    d = {"id": rid, "label": label, "category": "handmade_p5w11", "tags": t,
         "bbox": [round(v, 3) for v in bbox], "materials": mats, "variants": variants, "parts": parts}
    if anchors: d["anchors"] = anchors
    return d


def build_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    recipes = []

    # 1) Bani Park Colonial Chuna Compound Wall
    mats = [
        mat("#5d6a5e", 0.88, 0.04, "theme/stone_kota_green_worn"),
        mat("#efe5d1", 0.84, 0.02, "theme/plaster_chuna_aged"),
        mat("#d8ccb4", 0.86, 0.02, "theme/plaster_chuna_flaking"),
        mat("#24282b", 0.45, 0.78, "theme/metal_wrought_iron_dark"),
    ]
    parts = [
        box([0, 0.16, 0], [4.8, 0.32, 0.42], 0), box([0, 1.02, 0], [4.6, 1.40, 0.30], 1),
        box([0, 1.78, 0], [4.76, 0.14, 0.38], 2), box([-2.22, 1.08, 0], [0.40, 1.84, 0.44], 1),
        box([2.22, 1.08, 0], [0.40, 1.84, 0.44], 1), box([-2.22, 2.06, 0], [0.46, 0.12, 0.48], 2),
        box([2.22, 2.06, 0], [0.46, 0.12, 0.48], 2), box([0, 2.02, 0], [3.95, 0.06, 0.06], 3),
        box([0, 1.88, 0], [3.95, 0.05, 0.05], 3),
    ] + [box([x, 1.98, 0], [0.04, 0.28, 0.04], 3) for x in (-1.5, -0.75, 0.0, 0.75, 1.5)]
    recipes.append(recipe("handmade_p5w11.wall.compound_colonial.a", "Bani Park Colonial Chuna Compound Wall", [4.94, 2.16, 0.50], mats, parts, [
        make_var("chuna_ivory", len(mats), {1: "#efe5d1", 2: "#d8ccb4"}),
        make_var("colonial_ochre", len(mats), {1: "#e6cfa4", 2: "#c9ae80"}),
        make_var("jaipur_blush", len(mats), {1: "#dca08e", 2: "#f0e4d6"}),
    ]))

    # 2) Twin-Lantern Compound Gate
    mats = [
        mat("#5d6a5e", 0.88, 0.04, "theme/stone_kota_green_worn"),
        mat("#efe5d1", 0.82, 0.02, "theme/plaster_chuna_fresh"),
        mat("#d8ccb4", 0.84, 0.02, "theme/plaster_chuna_aged"),
        mat("#1e2326", 0.42, 0.82, "theme/metal_wrought_iron_dark"),
        mat("#ffda96", 0.22, 0.05, None, "#ffb854", 1.85),
        mat("#b5893d", 0.36, 0.72, "theme/metal_brass_aged"),
    ]
    parts = [
        box([-2.2, 0.18, 0], [0.68, 0.36, 0.68], 0), box([2.2, 0.18, 0], [0.68, 0.36, 0.68], 0),
        box([-2.2, 1.36, 0], [0.56, 2.00, 0.56], 1), box([2.2, 1.36, 0], [0.56, 2.00, 0.56], 1),
        box([-2.2, 2.44, 0], [0.68, 0.16, 0.68], 2), box([2.2, 2.44, 0], [0.68, 0.16, 0.68], 2),
        sph([-2.2, 2.74, 0], 0.19, 4, seg=10), sph([2.2, 2.74, 0], 0.19, 4, seg=10),
        cyl([-2.2, 2.98, 0], [0.02, 0.10, 0.12], 5, seg=8), cyl([2.2, 2.98, 0], [0.02, 0.10, 0.12], 5, seg=8),
        box([-1.05, 0.38, 0], [1.72, 0.08, 0.07], 3), box([-1.05, 1.72, 0], [1.72, 0.08, 0.07], 3),
        box([1.05, 0.38, 0], [1.72, 0.08, 0.07], 3), box([1.05, 1.72, 0], [1.72, 0.08, 0.07], 3),
    ] + [box([x, 1.08, 0], [0.04, 1.48, 0.04], 3) for x in (-1.75, -1.35, -0.95, -0.55, -0.22, 0.22, 0.55, 0.95, 1.35, 1.75)]
    recipes.append(recipe("handmade_p5w11.wall.compound_gate.a", "Bani Park Twin-Lantern Compound Gate", [5.12, 3.08, 0.72], mats, parts, [
        make_var("chuna_classic", len(mats), {1: "#efe5d1", 3: "#1e2326"}),
        make_var("heritage_cream", len(mats), {1: "#e8d6b3", 3: "#20332b"}),
    ], anchors={"lightEmit": [0.0, 2.75, 0.0]}))

    # 3) Aravalli Retaining Wall
    mats = [
        mat("#7c7264", 0.92, 0.04, "theme/stone_sandstone_grey_raw"),
        mat("#968875", 0.90, 0.04, "theme/ground_sandstone_cobble"),
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
    ]
    parts = [
        box([0, 0.45, 0], [5.4, 0.90, 0.92], 0), box([0, 1.32, -0.08], [5.4, 0.84, 0.72], 1),
        box([0, 2.08, -0.14], [5.4, 0.68, 0.56], 1), box([0, 2.50, -0.14], [5.52, 0.16, 0.66], 2),
        box([-2.0, 1.10, 0.26], [0.46, 2.20, 0.42], 0), box([0.0, 1.10, 0.26], [0.46, 2.20, 0.42], 0),
        box([2.0, 1.10, 0.26], [0.46, 2.20, 0.42], 0),
    ]
    recipes.append(recipe("handmade_p5w11.wall.retaining_stone.a", "Aravalli Sandstone Retaining Wall", [5.56, 2.62, 1.00], mats, parts, [
        make_var("aravalli_grey", len(mats), {0: "#7c7264", 1: "#968875"}),
        make_var("warm_quartzite", len(mats), {0: "#9c7c63", 1: "#b5967a"}),
    ]))

    # 4) Pondrik Park Iron Railing
    mats = [
        mat("#a66350", 0.85, 0.04, "theme/brick_red_weathered"),
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#1d3128", 0.42, 0.78, "theme/metal_wrought_iron_dark"),
        mat("#b5893d", 0.36, 0.72, "theme/metal_brass_aged"),
    ]
    parts = [
        box([0, 0.26, 0], [4.2, 0.52, 0.34], 0), box([0, 0.56, 0], [4.3, 0.08, 0.40], 1),
        box([-2.02, 0.88, 0], [0.34, 1.76, 0.36], 0), box([2.02, 0.88, 0], [0.34, 1.76, 0.36], 0),
        box([0, 1.56, 0], [3.84, 0.06, 0.05], 2), box([0, 0.74, 0], [3.84, 0.05, 0.05], 2),
    ]
    for i in range(11):
        x = -1.65 + i * 0.33
        parts.append(box([x, 1.15, 0], [0.035, 1.12, 0.035], 2))
        parts.append(cyl([x, 1.75, 0], [0.01, 0.04, 0.12], 3, seg=6))
    recipes.append(recipe("handmade_p5w11.park.pondrik_railing.a", "Pondrik Park Heritage Iron Railing", [4.42, 1.84, 0.44], mats, parts, [
        make_var("pondrik_green", len(mats), {2: "#1d3128"}),
        make_var("colonial_black", len(mats), {2: "#222528"}),
    ]))

    # 5) Kota-Stone Pedestrian Plaza Apron
    mats = [
        mat("#5d6a5e", 0.82, 0.04, "theme/stone_kota_green_worn"),
        mat("#c9b99b", 0.86, 0.02, "theme/ground_paver_interlock"),
        mat("#9c5f4e", 0.88, 0.03, "theme/brick_herringbone_paving"),
    ]
    parts = [
        box([0, 0.045, 0], [4.8, 0.09, 3.6], 0), box([0, 0.07, 1.72], [4.84, 0.14, 0.18], 1),
        box([0, 0.07, -1.72], [4.84, 0.14, 0.18], 1), box([-2.32, 0.07, 0], [0.18, 0.14, 3.28], 1),
        box([2.32, 0.07, 0], [0.18, 0.14, 3.28], 1), box([0, 0.055, 0], [1.8, 0.10, 1.4], 2),
    ]
    recipes.append(recipe("handmade_p5w11.ground.kota_apron.a", "Kota-Stone Pedestrian Plaza Apron", [4.88, 0.16, 3.68], mats, parts, [
        make_var("kota_green", len(mats), {0: "#5d6a5e"}),
        make_var("kota_slate", len(mats), {0: "#636b70"}),
        make_var("dholpur_pink", len(mats), {0: "#b87a6a"}),
    ]))

    # 6) Manicured Garden Lawn
    mats = [
        mat("#467534", 0.94, 0.01, "theme/ground_laterite_packed"),
        mat("#a66350", 0.86, 0.03, "theme/brick_red_weathered"),
        mat("#2f5824", 0.90, 0.01),
        mat("#d42f78", 0.78, 0.02),
    ]
    parts = [
        box([0, 0.04, 0], [7.8, 0.08, 7.8], 0), box([0, 0.08, 3.92], [8.0, 0.16, 0.16], 1),
        box([0, 0.08, -3.92], [8.0, 0.16, 0.16], 1), box([-3.92, 0.08, 0], [0.16, 0.16, 7.68], 1),
        box([3.92, 0.08, 0], [0.16, 0.16, 7.68], 1), box([-3.55, 0.34, 0], [0.42, 0.56, 6.4], 2),
        box([3.55, 0.34, 0], [0.42, 0.56, 6.4], 2),
        sph([-3.1, 0.48, 3.1], 0.44, 3, seg=8), sph([3.1, 0.48, -3.1], 0.44, 3, seg=8), sph([3.1, 0.48, 3.1], 0.44, 3, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.ground.garden_lawn.a", "Bani Park Bungalow Garden Lawn", [8.04, 0.96, 8.04], mats, parts, [
        make_var("monsoon_lush", len(mats), {0: "#467534"}),
        make_var("summer_olive", len(mats), {0: "#647c44"}),
    ]))

    # 7) Heritage Colonial Gable Bungalow
    mats = [
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#efe5d1", 0.82, 0.02, "theme/plaster_chuna_fresh"),
        mat("#a6462e", 0.80, 0.05, "theme/roof_mangalore_aged"),
        mat("#5b3a24", 0.76, 0.08, "theme/wood_teak_weathered"),
        mat("#ffe09c", 0.24, 0.05, None, "#ffbe58", 1.55),
        mat("#f7f1e6", 0.78, 0.02, "theme/plaster_lime_white_fresh"),
    ]
    parts = [
        box([0, 0.35, 0], [11.2, 0.70, 9.2], 0), box([0, 2.55, -0.7], [10.4, 3.70, 7.2], 1),
        box([0, 4.46, 3.2], [10.6, 0.22, 2.4], 5), box([0, 4.55, -0.7], [10.8, 0.26, 7.6], 5),
        box([0, 5.45, -2.3], [11.0, 0.24, 4.4], 2, rot=[0.36, 0, 0]),
        box([0, 5.45, 0.9], [11.0, 0.24, 4.4], 2, rot=[-0.36, 0, 0]),
        box([0, 6.22, -0.7], [11.0, 0.20, 0.34], 2),
        cyl([-4.4, 2.52, 4.0], [0.22, 0.26, 3.64], 5, seg=10), cyl([-2.2, 2.52, 4.0], [0.22, 0.26, 3.64], 5, seg=10),
        cyl([0.0, 2.52, 4.0], [0.22, 0.26, 3.64], 5, seg=10), cyl([2.2, 2.52, 4.0], [0.22, 0.26, 3.64], 5, seg=10),
        cyl([4.4, 2.52, 4.0], [0.22, 0.26, 3.64], 5, seg=10), box([0, 0.18, 4.75], [2.8, 0.36, 0.70], 0),
        box([-3.1, 2.55, 2.94], [1.3, 1.65, 0.14], 4), box([3.1, 2.55, 2.94], [1.3, 1.65, 0.14], 4),
        box([0.0, 2.10, 2.94], [1.4, 2.50, 0.16], 3),
        box([-5.24, 2.55, -0.7], [0.14, 1.55, 1.3], 4), box([5.24, 2.55, -0.7], [0.14, 1.55, 1.3], 4),
    ]
    recipes.append(recipe("handmade_p5w11.bungalow.heritage_gable.a", "Bani Park Colonial Gable Bungalow", [11.30, 6.38, 10.25], mats, parts, [
        make_var("chuna_ivory", len(mats), {1: "#efe5d1", 2: "#a6462e"}),
        make_var("civil_ochre", len(mats), {1: "#e5cb9f", 2: "#993d28"}),
        make_var("pink_colonial", len(mats), {1: "#dca08e", 2: "#8f3c2c"}),
    ], anchors={"lightEmit": [0.0, 3.85, 3.65]}))

    # 8) Subhash Chowk Colonnaded Arcade Shop
    mats = [
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#cf715b", 0.82, 0.02, "theme/plaster_jaipur_pink_fresh"),
        mat("#f7f1e6", 0.78, 0.02, "theme/plaster_lime_white_fresh"),
        mat("#d64527", 0.86, 0.02, "theme/fabric_striped_red_white"),
        mat("#ffe3a3", 0.22, 0.04, None, "#ffc25e", 1.75),
        mat("#8d7f6e", 0.88, 0.03, "theme/roof_lime_terrace_cracked"),
    ]
    parts = [
        box([0, 0.22, 0], [8.2, 0.44, 7.8], 0), box([0, 4.10, -0.4], [8.0, 7.32, 6.8], 1),
        box([-3.65, 1.95, 3.45], [0.68, 3.05, 0.68], 1), box([-1.22, 1.95, 3.45], [0.62, 3.05, 0.68], 1),
        box([1.22, 1.95, 3.45], [0.62, 3.05, 0.68], 1), box([3.65, 1.95, 3.45], [0.68, 3.05, 0.68], 1),
        box([0, 3.68, 3.45], [8.16, 0.44, 0.80], 1), box([0, 3.92, 3.50], [8.24, 0.14, 0.86], 2),
        box([0, 7.86, -0.4], [8.20, 0.36, 7.0], 2), box([0, 7.94, -0.4], [7.80, 0.22, 6.6], 5),
        box([0, 3.12, 3.95], [7.4, 0.12, 1.12], 3, rot=[0.28, 0, 0]),
        box([-2.4, 1.75, 3.02], [1.75, 2.25, 0.14], 4), box([0.0, 1.75, 3.02], [1.75, 2.25, 0.14], 4),
        box([2.4, 1.75, 3.02], [1.75, 2.25, 0.14], 4), box([-2.2, 5.65, 3.04], [1.45, 1.75, 0.16], 4),
        box([2.2, 5.65, 3.04], [1.45, 1.75, 0.16], 4),
    ]
    recipes.append(recipe("handmade_p5w11.bazaar.arcade_shop.a", "Subhash Chowk Colonnaded Arcade Shop", [8.4, 8.22, 9.04], mats, parts, [
        make_var("jaipur_gerua", len(mats), {1: "#cf715b", 3: "#d64527"}),
        make_var("bazaar_terracotta", len(mats), {1: "#c4624c", 3: "#246a52"}),
        make_var("saffron_ochre", len(mats), {1: "#d9924e", 3: "#a83328"}),
    ], anchors={"lightEmit": [0.0, 2.8, 3.1]}))

    # 9) Chai Dhaba
    mats = [
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#d9826c", 0.84, 0.02, "theme/plaster_jaipur_pink_faded"),
        mat("#5b3a24", 0.78, 0.06, "theme/wood_teak_weathered"),
        mat("#d85e2a", 0.86, 0.02, "theme/fabric_striped_marigold_pink"),
        mat("#3e7294", 0.52, 0.58, "theme/metal_gi_corrugated_blue"),
        mat("#b5893d", 0.34, 0.76, "theme/metal_brass_aged"),
        mat("#ffe39c", 0.20, 0.04, None, "#ffc154", 1.90),
    ]
    parts = [
        box([0, 0.12, 0], [4.8, 0.24, 3.8], 0), box([0, 1.48, -1.65], [4.6, 2.52, 0.28], 1),
        box([-2.2, 1.45, 1.55], [0.16, 2.46, 0.16], 2), box([2.2, 1.45, 1.55], [0.16, 2.46, 0.16], 2),
        box([0, 0.62, 0.95], [3.6, 0.96, 0.72], 2), cyl([-0.8, 1.32, 0.95], [0.22, 0.26, 0.44], 5, seg=10),
        box([0, 2.88, 0.15], [4.92, 0.14, 3.90], 4, rot=[0.10, 0, 0]),
        box([0, 2.60, 1.85], [4.80, 0.36, 0.14], 3), sph([0, 2.42, 0.95], 0.15, 6, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.bazaar.tea_dhaba.a", "Subhash Chowk Jaipur Chai Dhaba", [5.0, 3.22, 4.24], mats, parts, [
        make_var("subhash_pink", len(mats), {1: "#d9826c"}),
        make_var("marigold_dhaba", len(mats), {1: "#df9f44"}),
    ], anchors={"lightEmit": [0.0, 2.40, 0.95]}))

    # 10) Heritage Streetlamp
    mats = [
        mat("#1e2326", 0.38, 0.84, "theme/metal_wrought_iron_dark"),
        mat("#b5893d", 0.34, 0.78, "theme/metal_brass_aged"),
        mat("#ffe6a8", 0.18, 0.04, None, "#ffc55c", 2.40),
    ]
    parts = [
        cyl([0, 0.38, 0], [0.20, 0.30, 0.76], 0, seg=10), cyl([0, 2.65, 0], [0.08, 0.14, 3.90], 0, seg=10),
        cyl([0, 4.62, 0], [0.16, 0.10, 0.18], 1, seg=10), box([0, 4.74, 0], [1.42, 0.08, 0.08], 0),
        cyl([-0.68, 4.86, 0], [0.05, 0.05, 0.24], 1, seg=8), cyl([0.68, 4.86, 0], [0.05, 0.05, 0.24], 1, seg=8),
        sph([-0.68, 5.12, 0], 0.20, 2, seg=10), sph([0.68, 5.12, 0], 0.20, 2, seg=10),
        cyl([-0.68, 5.36, 0], [0.02, 0.12, 0.12], 0, seg=8), cyl([0.68, 5.36, 0], [0.02, 0.12, 0.12], 0, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.street.heritage_lamp.a", "Jaipur Cast-Iron Twin Heritage Streetlamp", [1.80, 5.50, 0.68], mats, parts, [
        make_var("victorian_black", len(mats), {0: "#1e2326"}),
        make_var("heritage_green", len(mats), {0: "#1d352a"}),
    ], anchors={"lightEmit": [0.0, 5.05, 0.0]}))

    # 11) Sandstone Chhatri Kiosk
    mats = [
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#cf715b", 0.80, 0.02, "theme/plaster_jaipur_pink_fresh"),
        mat("#f7f1e6", 0.76, 0.02, "theme/plaster_lime_white_fresh"),
        mat("#b5893d", 0.32, 0.78, "theme/metal_brass_aged"),
        mat("#ffe2a0", 0.20, 0.04, None, "#ffbf54", 1.85),
    ]
    parts = [
        cyl([0, 0.26, 0], [1.95, 2.05, 0.52], 0, seg=8),
        cyl([-1.25, 1.72, -1.25], [0.16, 0.20, 2.40], 1, seg=8), cyl([1.25, 1.72, -1.25], [0.16, 0.20, 2.40], 1, seg=8),
        cyl([-1.25, 1.72, 1.25], [0.16, 0.20, 2.40], 1, seg=8), cyl([1.25, 1.72, 1.25], [0.16, 0.20, 2.40], 1, seg=8),
        cyl([0, 3.04, 0], [2.15, 2.30, 0.26], 1, seg=8), cyl([0, 3.38, 0], [1.65, 1.75, 0.44], 1, seg=8),
        sph([0, 3.82, 0], 1.48, 2, seg=12), cyl([0, 5.42, 0], [0.05, 0.24, 0.36], 3, seg=8),
        sph([0, 5.64, 0], 0.14, 3, seg=8), sph([0, 2.75, 0], 0.22, 4, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.bazaar.chhatri_kiosk.a", "Subhash Chowk Sandstone Chhatri Kiosk", [4.68, 5.84, 4.68], mats, parts, [
        make_var("jaipur_pink_dome", len(mats), {1: "#cf715b", 2: "#f7f1e6"}),
        make_var("sandstone_gold", len(mats), {1: "#c99a6b", 2: "#e8d2b0"}),
    ], anchors={"lightEmit": [0.0, 2.75, 0.0]}))

    # 12) Bazaar Archway
    mats = [
        mat("#5d6a5e", 0.86, 0.04, "theme/stone_kota_green_worn"),
        mat("#cf715b", 0.80, 0.02, "theme/plaster_jaipur_pink_fresh"),
        mat("#f7f1e6", 0.76, 0.02, "theme/plaster_lime_white_fresh"),
        mat("#ffe39c", 0.20, 0.04, None, "#ffbe52", 1.90),
        mat("#b5893d", 0.34, 0.78, "theme/metal_brass_aged"),
    ]
    parts = [
        box([-3.1, 0.24, 0], [1.15, 0.48, 1.15], 0), box([3.1, 0.24, 0], [1.15, 0.48, 1.15], 0),
        box([-3.1, 2.38, 0], [0.96, 3.80, 0.96], 1), box([3.1, 2.38, 0], [0.96, 3.80, 0.96], 1),
        box([0, 4.58, 0], [7.30, 0.82, 0.94], 1), box([0, 5.06, 0], [7.48, 0.16, 1.04], 2),
        box([0, 5.38, 0], [4.20, 0.50, 0.78], 1), box([0, 5.68, 0], [4.34, 0.14, 0.86], 2),
        sph([-3.1, 5.26, 0], 0.44, 2, seg=10), sph([3.1, 5.26, 0], 0.44, 2, seg=10),
        cyl([-3.1, 5.76, 0], [0.03, 0.10, 0.24], 4, seg=8), cyl([3.1, 5.76, 0], [0.03, 0.10, 0.24], 4, seg=8),
        sph([-1.6, 4.02, 0], 0.18, 3, seg=8), sph([0.0, 4.02, 0], 0.20, 3, seg=8), sph([1.6, 4.02, 0], 0.18, 3, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.street.bazaar_archway.a", "Ceremonial Jaipur-Pink Bazaar Archway", [7.54, 5.94, 1.20], mats, parts, [
        make_var("subhash_pink", len(mats), {1: "#cf715b"}),
        make_var("gerua_heritage", len(mats), {1: "#c25f4a"}),
    ], anchors={"lightEmit": [0.0, 4.02, 0.0]}))

    # 13) Bougainvillea Planter
    mats = [
        mat("#a66350", 0.86, 0.04, "theme/brick_red_weathered"),
        mat("#5a4434", 0.94, 0.01, "theme/ground_dry_earth_dusty"),
        mat("#2f5a25", 0.88, 0.01),
        mat("#d82975", 0.74, 0.02),
    ]
    parts = [
        box([0, 0.34, 0], [1.45, 0.68, 0.86], 0), box([0, 0.66, 0], [1.32, 0.08, 0.72], 1),
        sph([-0.34, 1.02, 0.0], 0.42, 2, seg=8), sph([0.34, 1.06, 0.0], 0.44, 2, seg=8), sph([0.0, 1.24, 0.0], 0.46, 2, seg=8),
        sph([-0.42, 1.18, 0.24], 0.24, 3, seg=8), sph([0.38, 1.28, -0.18], 0.26, 3, seg=8),
        sph([0.04, 1.48, 0.16], 0.25, 3, seg=8), sph([-0.14, 1.32, -0.24], 0.22, 3, seg=8),
    ]
    recipes.append(recipe("handmade_p5w11.street.bougainvillea_planter.a", "Magenta Bougainvillea Sandstone Planter", [1.56, 1.76, 1.04], mats, parts, [
        make_var("rani_magenta", len(mats), {3: "#d82975"}),
        make_var("marigold_coral", len(mats), {3: "#e56a38"}),
        make_var("ivory_bougainvillea", len(mats), {3: "#f2e7dc"}),
    ]))

    # 14) Festive String Lights
    mats = [
        mat("#1e2326", 0.42, 0.82, "theme/metal_wrought_iron_dark"),
        mat("#ffdf8c", 0.18, 0.04, None, "#ffba42", 2.50),
        mat("#ff8a3d", 0.22, 0.04, None, "#ff7722", 2.20),
    ]
    parts = [cyl([-3.8, 2.35, 0], [0.06, 0.09, 4.70], 0, seg=8), cyl([3.8, 2.35, 0], [0.06, 0.09, 4.70], 0, seg=8), box([0, 4.52, 0], [7.60, 0.04, 0.04], 0)]
    for i in range(9):
        x = -3.2 + i * 0.8
        parts.append(sph([x, 4.46 - 0.44 * (1.0 - (x / 3.8) ** 2), 0], 0.12, 1 if i % 2 == 0 else 2, seg=6))
    recipes.append(recipe("handmade_p5w11.street.string_lights.a", "Subhash Chowk Festive Bazaar String Lights", [7.84, 4.74, 0.36], mats, parts, [
        make_var("diwali_amber", len(mats), {1: "#ffdf8c", 2: "#ff8a3d"}),
        make_var("warm_champagne", len(mats), {1: "#fff0c4", 2: "#ffd27a"}),
    ], anchors={"lightEmit": [0.0, 4.10, 0.0]}))

    for rec in recipes:
        (OUT_DIR / f"{rec['id']}.json").write_text(json.dumps(rec, indent=2) + "\n")

    subprocess.run(["python3", "tools/objects/build_lods.py", "--category", "handmade_p5w11"], check=True)
    print(f"Wrote {len(recipes)} PBR-textured high-craft handmade_p5w11 recipes.")

    upgraded = 0
    for zp in sorted(Z16_CAT.glob("*.json")):
        d = json.loads(zp.read_text())
        bb = d.get("bbox", [4, 4, 4])
        for m in d.get("materials", []):
            col = (m.get("color") or "").lower()
            if col in ("#2a3a4a", "#1f2d3a", "#334455", "#24303c", "#2d3b46", "#3a4a58", "#1e2a38") and not m.get("emissive"):
                m["emissive"] = "#ffbd59"
                m["emissiveIntensity"] = 0.85
        anchors = d.setdefault("anchors", {})
        if not anchors.get("lightEmit"):
            anchors["lightEmit"] = [0.0, round(min(max(1.2, bb[1] * 0.55), bb[1] - 0.15), 2), round(min(bb[2] * 0.32, bb[2] * 0.45), 2)]
        zp.write_text(json.dumps(d, indent=2) + "\n")
        upgraded += 1
    print(f"Upgraded {upgraded} handmade_z16 recipes with warm night emissives & in-bbox lightEmit.")

    idx = json.loads(INDEX_PATH.read_text())
    objs = idx["objects"]
    for rec in recipes:
        entry = {"id": rec["id"], "label": rec["label"], "category": "handmade_p5w11", "tags": rec["tags"],
                 "bbox": rec["bbox"], "variants": len(rec["variants"]), "path": f"catalog/handmade_p5w11/{rec['id']}.json"}
        if isinstance(objs, dict):
            objs[rec["id"]] = entry
        else:
            objs = [o for o in objs if o.get("id") != rec["id"]]
            objs.append(entry)
    if isinstance(idx["objects"], list):
        idx["objects"] = sorted(objs, key=lambda o: o["id"])
    if "count" in idx:
        idx["count"] = len(idx["objects"])
    INDEX_PATH.write_text(json.dumps(idx, indent=2) + "\n")
    print("Updated public/assets/objects/index.json cleanly.")


if __name__ == "__main__":
    build_all()
