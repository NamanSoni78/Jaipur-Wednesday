#!/usr/bin/env python3
"""
w6_build_recipes_f.py — W6 vegetation top-up pass 1 (~70 objects):
  - mid-age variants for every tree family (the age BETWEEN young/mature — the most
    common street tree, and different canopy tilts for variety)
  - avenue rows: palm row (3 palms in line), neem row module
  - flowering-tree pair: kachnar, moulmein rosewood? keep it Jaipur-real:
    kachnar (purple orchid tree — Jaipur's spring), siris tree
  - creepers: money-plant wall panel, ivy on wall panel
  - hanging garden strips (balcony plant rows)
  - potted combos: pot clusters (nursery stacks), pot on stand
  - hedges: low jasmine (motia) hedge, kikar scrub fence
  - dry shrubs: katara bush, arid scrub tuft
  - nature extras: cow-dung cake pile (village authentic!), neem twig broom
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


def flat(color, rough=0.9, extra=None):
    m = {"color": color, "roughness": rough, "metalness": 0.0}
    if extra:
        m.update(extra)
    return m


def card(w, h, x, y, z, ry=0, rx=0, mat=1):
    return {"op": "plane", "size": [round(w, 3), round(h, 3)],
            "pos": [round(x, 3), round(y, 3), round(z, 3)], "rot": [rx, ry, 0], "mat": mat}


def crossed_cards(w, h, cy, cz, tilt=0, n=4, scale_drop=0.85):
    parts = []
    sizes = [(w, h), (w * scale_drop, h * scale_drop),
             (w * 0.92, h * 0.95), (w * 0.8, h * 0.85)]
    for i, (cw, ch) in enumerate(sizes[:n]):
        parts.append(card(cw, ch, 0, cy, cz, ry=i * 45, rx=tilt))
    return parts


def canopy_full(w, h, cy, cz, tilt=0):
    cards = crossed_cards(w, h, cy, cz, tilt=tilt)
    cards.append(card(w * 0.85, h * 0.7, w * 0.22, cy - h * 0.28, cz + 0.5, ry=18, rx=tilt + 15))
    cards.append(card(w * 0.85, h * 0.7, -w * 0.22, cy - h * 0.25, cz - 0.4, ry=160, rx=tilt - 12))
    cards.append(card(w * 0.62, w * 0.62, 0.1, cy + h * 0.42, cz, rx=75, ry=30))
    cards.append(card(w * 0.55, h * 0.55, 0.5, cy - h * 0.4, cz + 0.2, ry=60, rx=12))
    return cards


def branches_std(tr_h, canopy_y, rs=(0.05, 0.09)):
    L = max(0.9, (canopy_y - tr_h * 0.35) * 0.9)
    return [
        {"op": "cyl", "size": [rs[0], rs[1], L], "pos": [-0.5, tr_h * 1.13, 0.15], "rot": [0, 0, 35], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [rs[0], rs[1], L * 0.95], "pos": [0.55, tr_h * 1.1, -0.05], "rot": [-18, 30, -30], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [rs[0] * 0.8, rs[1] * 0.8, L * 0.9], "pos": [0.1, tr_h * 1.12, 0.7], "rot": [-28, 0, 5], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [rs[0] * 0.7, rs[1] * 0.7, L * 0.65], "pos": [-0.2, tr_h * 1.05, -0.55], "rot": [-30, -20, 12], "seg": 8, "mat": 0},
    ]


def std_tree(vid, label, tags, H, ctop, rb, rt, cw, cz, bark_tex, leaf_tex, bark_color,
             ref, season, tilt=0):
    w, h = cw, cw * 0.55
    cy = H - h / 2 - 0.15
    cards = canopy_full(w, h, cy, cz, tilt=tilt)
    brs = branches_std(ctop, cy, (0.05, 0.09))
    mats = [bark_mat(bark_tex, bark_color), leaf_mat(leaf_tex)]
    variants = [{"name": nm, "partColors": [None, col]} for nm, col in season]
    t = {"h": ctop, "rb": rb, "rt": rt, "z": 0}
    lod1 = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}]
    lod1 += [brs[0], brs[2]]
    lod1 += cards[:4]
    lod2 = [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
            card(w * 0.95, h * 1.02, 0, cy, cz, rx=-12),
            card(w * 0.9, h, cz * -0.5, cy, cz, ry=65, rx=-12)]
    emit({
        "id": vid, "label": label, "category": "vegetation", "tags": tags,
        "bbox": [0, 0, 0],  # placeholder; fit_bbox fixes
        "materials": mats, "variants": variants,
        "parts": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 12, "mat": 0}] + brs + cards,
        "lod1": lod1, "lod2": lod2,
        "notes": ref,
    })


# ------------------------------------------------------------------ mid-age trees
def midage_set():
    # the "half" age between young and mature — most-planted street size, with a
    # distinct asymmetric tilt so streets don't look cloned
    fams = [
        ("neem", "Neem", "samples/bark_neem_a", "vegetation/leaves_neem_v2_cutout", "#ffffff", 5.4, 3.0, 0.12, 0.18, 3.4, 0.18,
         [("monsoon_deep", "#9cc89c"), ("fresh_green", "#c2e0b0"), ("dusty_olive", "#d8cfa0")],
         "Azadirachta indica mid-age street tree."),
        ("peepal", "Peepal", "vegetation/bark_peepal_a", "vegetation/leaves_peepal_cutout", "#ffffff", 6.4, 3.4, 0.14, 0.22, 4.0, 0.22,
         [("monsoon_deep", "#a8d0a0"), ("fresh_green", "#c0dcac"), ("temple_old_gold", "#e0d098")],
         "Ficus religiosa mid-age, temple-street scale."),
        ("kikar", "Kikar", "vegetation/bark_kikar_a", "vegetation/leaves_kikar_cutout", "#ffffff", 4.8, 2.5, 0.10, 0.16, 3.2, 0.15,
         [("arid_green", "#b8c998"), ("dry_season", "#d8cfa0")],
         "Vachellia nilotica mid-age, highway-edge scale."),
        ("gulmohar", "Gulmohar", "vegetation/bark_gulmohar_a", "vegetation/leaves_gulmohar_cutout", "#ffffff", 5.8, 3.0, 0.11, 0.17, 4.4, 0.18,
         [("peak_bloom", "#ffb080"), ("early_bloom", "#ffd0a8"), ("post_bloom_green", "#c8d8b0")],
         "Delonix regia mid-age in full May bloom."),
        ("amaltas", "Amaltas", "vegetation/bark_gulmohar_a", "vegetation/leaves_amaltas_cutout", "#ffffff", 5.2, 2.8, 0.09, 0.15, 3.6, 0.18,
         [("full_cascade", "#ffe8a0"), ("half_bloom", "#fff0c8")],
         "Cassia fistula mid-age cascade."),
        ("mango", "Mango", "samples/bark_neem_a", "vegetation/leaves_mango_cutout", "#c8b090", 6.0, 3.0, 0.12, 0.21, 4.2, 0.18,
         [("heavy_fruit", "#b8d0a0"), ("lush_dark", "#98b888")],
         "Mangifera indica mid-age courtyard tree."),
        ("pilkhan", "Pilkhan", "samples/bark_neem_a", "vegetation/leaves_pilkhan_cutout", "#d8c8b0", 6.8, 3.4, 0.12, 0.20, 4.6, 0.22,
         [("lush_green", "#b8d0a8"), ("dusty_olive", "#d8cfa0")],
         "Ficus virens mid-age bazaar shade tree."),
        ("sheesham", "Sheesham", "samples/bark_neem_a", "vegetation/leaves_sheesham_cutout", "#d8c8b0", 6.8, 3.4, 0.12, 0.20, 4.4, 0.2,
         [("lush_green", "#c0d8a8"), ("dry_season", "#e0d098")],
         "Dalbergia sissoo mid-age avenue tree."),
    ]
    for fp, label, btex, ltex, bcol, H, ctop, rb, rt, cw, cz, season, ref in fams:
        std_tree(f"vegetation.tree.{fp}.midage", f"{label} Tree Mid-Age ({H}m)",
                 ["vegetation", "tree", "street", "class:vegetation"],
                 H, ctop, rb, rt, cw, cz, btex, ltex, bcol,
                 ref + " Mid-age with asymmetric canopy tilt for street variety.",
                 season, tilt=6 if int(H * 10) % 2 else -6)

    # NEW SPECIES: kachnar (purple orchid tree — Jaipur spring), siris (rain tree)
    KACHNAR_REF = ("Reference: Bauhinia variegata (kachnar) — the purple-orchid "
                   "tree of Jaipur's spring (Feb-March, flowers before leaves); "
                   "small 4-6m street + temple tree with twin-lobed leaves.")
    for tag, H, ctop, rb, rt, cw in (("young", 3.5, 2.2, 0.07, 0.11, 2.8), ("mature", 5.0, 3.0, 0.10, 0.16, 3.8)):
        w, h = cw, cw * 0.55
        cy = H - h / 2 - 0.1
        cards = crossed_cards(w, h, cy, 0, tilt=-8) + [
            card(w * 0.8, h * 0.75, 0.4, cy - h * 0.2, 0.3, ry=25, rx=10),
            card(w * 0.7, h * 0.65, -0.4, cy - h * 0.15, 0, ry=115, rx=-8)]
        brs = branches_std(ctop, cy, (0.04, 0.07))
        emit({
            "id": f"vegetation.tree.kachnar.{tag}", "label": f"Kachnar Orchid Tree ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "flowering", "spring", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [bark_mat("samples/bark_neem_a"),
                          leaf_mat("vegetation/bush_lantana_cutout")],  # purple-pink blooms texture
            "variants": [
                {"name": "purple_bloom", "partColors": [None, "#d8b0e0"]},
                {"name": "pink_bloom", "partColors": [None, "#f0c8d8"]},
                {"name": "leafy_summer", "partColors": [None, "#c8d8b0"]},
            ],
            "parts": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 10, "mat": 0}] + brs + cards,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:3],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 0.95, h, 0, cy, 0, rx=-12)],
            "notes": KACHNAR_REF + f" H={H}m. Bloom texture: lantana cutout tinted purple.",
        })
    SIRIS_REF = ("Reference: Albizia lebbeck (siris/rain tree) — wide umbel street "
                 "tree, 7-10m, feathery leaves that fold at night, flat-topped crown.")
    std_tree("vegetation.tree.siris.mature", "Siris Rain Tree Mature (8m)",
             ["vegetation", "tree", "avenue", "class:vegetation"],
             8.0, 3.6, 0.14, 0.24, 5.6, 0.25, "samples/bark_neem_a",
             "vegetation/leaves_silveroak_cutout", "#c8b8a0",
             SIRIS_REF + " Feathery silver-green canopy.", 
             [("lush_green", "#c8d4c8"), ("dusty", "#e0d8c4"), ("monsoon_deep", "#a8bc9c")], tilt=0)


# ------------------------------------------------------------------ rows & clusters
def rows_set():
    # palm avenue row (3 palms inline — median planting)
    mats = [bark_mat("vegetation/bark_palm_a"), leaf_mat("vegetation/leaves_palm_cutout")]
    parts = []
    xs = [-1.6, 0, 1.6]
    for i, x in enumerate(xs):
        th = 5.8 + i * 0.4
        parts.append({"op": "cyl", "size": [0.13, 0.17, th], "pos": [x, th / 2, 0], "seg": 8, "mat": 0})
        for k in range(8):
            ang = k * 45 + i * 15
            parts.append(card(2.0, 2.3, x + math.sin(math.radians(ang)) * 0.4, th + 0.6,
                              math.cos(math.radians(ang)) * 0.4, ry=ang,
                              rx=-22 if k % 2 else -30))
    emit({
        "id": "vegetation.tree.palm.row3", "label": "Palm Avenue Row (3 Palms)",
        "category": "vegetation",
        "tags": ["vegetation", "palm", "row", "avenue", "median", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "monsoon_green", "partColors": [None, "#b8d8a0"]},
            {"name": "dusty_dry", "partColors": [None, "#d8cfa0"]},
            {"name": "gold_dry", "partColors": [None, "#e0d098"]},
        ],
        "parts": parts,
        "lod1": [p for p in parts if p["op"] == "cyl"] + parts[8:11] + parts[17:19],
        "lod2": [{"op": "cyl", "size": [0.15, 0.2, 6.0], "pos": [-0.8, 3.0, 0], "seg": 4, "mat": 0},
                 {"op": "cyl", "size": [0.15, 0.2, 6.0], "pos": [0.8, 3.0, 0], "seg": 4, "mat": 0},
                 card(3.6, 3.0, 0, 6.4, 0, rx=-14),
                 card(3.6, 3.0, 0, 6.4, 0, rx=-14, ry=65)],
        "notes": ("Reference: Washingtonia rows on Jaipur medians (JLN Marg style). "
                  "3 palms inline, 1.6m spacing, staggered heights."),
    })
    # neem row module (2 trees, verge planting)
    mats = [bark_mat("samples/bark_neem_a"), leaf_mat("vegetation/leaves_neem_v2_cutout")]
    parts = []
    for i, x in enumerate((-2.2, 2.2)):
        th = 4.6
        parts.append({"op": "cyl", "size": [0.10, 0.16, th], "pos": [x, th / 2, 0], "seg": 10, "mat": 0})
        cy = th + 0.9
        for k in range(6):
            parts.append(card(3.2, 1.8, x, cy - k * 0.12, 0, ry=k * 30 + i * 15, rx=-10 if k % 2 else 6))
        parts.append(card(2.2, 2.0, x, cy + 1.1, 0, rx=72, ry=20))
    emit({
        "id": "vegetation.tree.neem.row2", "label": "Neem Verge Row (2 Trees)",
        "category": "vegetation",
        "tags": ["vegetation", "tree", "row", "verge", "street", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "monsoon_deep", "partColors": [None, "#9cc89c"]},
            {"name": "dusty_olive", "partColors": [None, "#d8cfa0"]},
            {"name": "fresh_green", "partColors": [None, "#c2e0b0"]},
        ],
        "parts": parts,
        "lod1": parts[:1] + parts[2:8] + parts[9:14],
        "lod2": [parts[0], parts[8], card(3.6, 2.2, -1.2, 5.5, 0, rx=-12),
                 card(3.6, 2.2, 1.2, 5.5, 0, rx=-12, ry=60)],
        "notes": "Reference: JDA verge neem plantations, 4-5m spacing. Two-tree module.",
    })


# ------------------------------------------------------------------ creepers
def creepers_set():
    CREEP_REF = ("Reference: wall-climbing creepers of Jaipur compounds — money "
                 "plant (pothos) on walls and shade-net, ivy-like antigonon on "
                 "boundary walls. Flat card panels placed against wall faces.")
    for fp, tex, season in (
        ("money", "vegetation/money_plant_a",
         [("lush", "#b8e0a0"), ("dusty", "#d0d0a8"), ("variegated", "#e0e8c0")]),
        ("leafy", "vegetation/bush_leafy_cutout",
         [("green", "#c8d8b0"), ("dry_olive", "#e0d8b0"), ("monsoon_deep", "#a8c898")]),
    ):
        for tag, W, H in (("panel", 1.6, 1.8), ("strip", 2.4, 1.0), ("column", 0.9, 2.6)):
            parts = [
                card(W, H, 0, H / 2, 0.02, mat=0),
                card(W, H, 0, H / 2, -0.02, ry=180, mat=0),
                card(W * 0.85, H * 0.85, 0, H * 0.5, 0, ry=12, mat=0),
            ]
            emit({
                "id": f"vegetation.creeper.{fp}.{tag}",
                "label": f"{fp.capitalize()} Creeper Wall Panel ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "creeper", "wall", "compound", fp, "class:vegetation"],
                "bbox": [0, 0, 0],
                "materials": [leaf_mat(tex)],
                "variants": [{"name": nm, "partColors": [col]} for nm, col in season],
                "parts": parts, "lod1": parts[:2], "lod2": [parts[0]],
                "notes": CREEP_REF + (f" z=0 sits at the wall face; {W}x{H}m panel."
                         if tag == "panel" else ""),
            })


# ------------------------------------------------------------------ dry scrub
def scrub_set():
    SCRUB_REF = ("Reference: the arid scrub of Jaipur's empty plots and Aravalli "
                 "fringe — dry twiggy bushes (katara/kair), sparse golden grass, "
                 "dust. The anti-rainforest set: browns dominate.")
    mats = [flat("#8a7a5e", 0.9), leaf_mat("vegetation/leaves_dead_cutout")]
    for tag, R0 in (("small", 0.4), ("medium", 0.65)):
        w = R0 * 2.2
        h = R0 * 1.1
        parts = [
            {"op": "sphere", "size": [R0 * 0.5], "pos": [0, h * 0.3, 0], "seg": 5, "mat": 0},
            card(w, h, 0, h * 0.5, 0),
            card(w, h, 0, h * 0.5, 0, ry=60),
            card(w * 0.8, h * 0.8, 0, h * 0.45, 0, ry=120),
        ]
        emit({
            "id": f"vegetation.bush.scrub.dry.{tag}", "label": f"Dry Scrub Bush ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "bush", "scrub", "arid", "wasteland", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [mats[0], leaf_mat("vegetation/weeds_crack_cutout")],
            "variants": [
                {"name": "dry_gold", "partColors": [None, "#e8d8a8"]},
                {"name": "dead_brown", "partColors": [None, "#d8c0a0"]},
                {"name": "sparse_green", "partColors": [None, "#c0b888"]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
            "notes": SCRUB_REF,
        })
    # kair + kummat thorn bush (the fruiting desert shrubs of Rajasthan)
    KAIR_REF = ("Reference: Capparis decidua (kair/teeta) — the leafless green-"
                "stemmed thorn bush of Rajasthan scrub; tiny red-berries; aafreet "
                "kummat with feathery leaves. Desert-edge hedgerow look.")
    mats = [flat("#7a8a5a", 0.85), leaf_mat("vegetation/leaves_kikar_cutout")]
    for tag, R0 in (("small", 0.45), ("medium", 0.7)):
        w = R0 * 2.0
        h = R0 * 1.3
        parts = [
            {"op": "sphere", "size": [R0 * 0.55], "pos": [0, h * 0.38, 0], "seg": 5, "mat": 0},
            card(w, h, 0, h * 0.5, 0),
            card(w, h, 0, h * 0.5, 0, ry=55),
            card(w * 0.85, h * 0.9, 0, h * 0.48, 0, ry=110),
        ]
        emit({
            "id": f"vegetation.bush.thorn.kair.{tag}", "label": f"Kair Thorn Bush ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "bush", "thorn", "desert", "scrub", "kair", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "green_stems", "partColors": [None, "#d8d0a0"]},
                {"name": "dry_gold", "partColors": [None, "#e8d8a0"]},
                {"name": "post_rain_green", "partColors": [None, "#b8c890"]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
            "notes": KAIR_REF,
        })


# ------------------------------------------------------------------ village extras
def village_set():
    DUNG_REF = ("Reference: gowar (dung cakes) — hand-patted cow-dung fuel disks "
                "dried in stacked spirals against house walls; the authentic "
                "village/rural-Jaipur detail. Flat discs in stacked rows.")
    mats = [flat("#9a8a68", 0.98)]
    for tag, n_rings in (("small", 2), ("large", 3)):
        parts = []
        y = 0.02
        ring = 0
        r_ring = 0.22
        while ring < n_rings:
            n = 6 - ring * 2
            for i in range(n):
                ang = i * (360 / n)
                x = round(math.sin(math.radians(ang)) * r_ring, 3)
                z = round(math.cos(math.radians(ang)) * r_ring, 3)
                parts.append({"op": "cyl", "size": [0.09, 0.09, 0.025], "pos": [x, y + 0.012, z], "seg": 6, "mat": 0})
            y += 0.05
            r_ring -= 0.06
            if r_ring <= 0.06:
                break
            ring += 1
        parts.append({"op": "cyl", "size": [0.09, 0.09, 0.025], "pos": [0, y + 0.012, 0], "seg": 6, "mat": 0})
        emit({
            "id": f"vegetation.village.dungpile.{tag}", "label": f"Dung Cake Stack ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "village", "fuel", "dung", "rural", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "drying", "partColors": ["#9a8a68"]},
                {"name": "dry", "partColors": ["#c0a880"]},
                {"name": "smoke_tinged", "partColors": ["#8a7a5e"]},
            ],
            "parts": parts, "lod1": parts[::3], "lod2": parts[:2],
            "notes": DUNG_REF,
        })
    BROOM_REF = ("Reference: the jaadu/baans jharu (bamboo twig broom) leaning on "
                 "walls and shop fronts everywhere; bamboo handle + neem twig fan.")
    mats = [flat("#c8b088", 0.85), flat("#8a7a5e", 0.95)]
    for fp in ("leaning", "flat", "pair"):
        parts = [
            {"op": "cyl", "size": [0.008, 0.012, 1.0], "pos": [0, 0.5, 0], "rot": [0, 0, 8], "seg": 5, "mat": 0},
            {"op": "cone", "size": [0.09, 0.28], "pos": [-0.13, 0.18, 0], "rot": [0, 0, 38], "seg": 6, "mat": 1},
        ]
        if fp == "flat":
            parts[0]["rot"] = [0, 0, 88]
            parts[0]["pos"] = [0.04, 0.02, 0]
            parts[1]["rot"] = [0, 0, 90]
            parts[1]["pos"] = [-0.42, 0.03, 0]
        if fp == "pair":
            parts.append({"op": "cyl", "size": [0.008, 0.012, 1.0], "pos": [0.08, 0.5, 0.04], "rot": [0, 0, 14], "seg": 5, "mat": 0})
            parts.append({"op": "cone", "size": [0.09, 0.28], "pos": [-0.08, 0.16, 0.04], "rot": [0, 0, 30], "seg": 6, "mat": 1})
        emit({
            "id": f"vegetation.village.broom.{fp}", "label": f"Bamboo Twig Broom ({fp})",
            "category": "vegetation",
            "tags": ["vegetation", "prop", "broom", "street", "shop", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [{"name": "fresh", "partColors": [None, None]},
                         {"name": "worn", "partColors": ["#b8a078", "#9a8a68"]}],
            "parts": parts, "lod1": parts, "lod2": parts[:1],
            "notes": BROOM_REF,
        })


midage_set()
rows_set()
creepers_set()
scrub_set()
village_set()
print(f"TOP-UP PASS 1 DONE: {COUNT['n']} recipes")
