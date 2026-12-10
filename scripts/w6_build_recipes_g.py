#!/usr/bin/env python3
"""
w6_build_recipes_g.py — W6 vegetation top-up pass 2 (final, ~115 objects):
  - pot clusters (nursery stacks, pot rows, potted garden ensembles)
  - planter troughs (cement/plastic) with plants
  - tulsi chabutara variants (platform with plant)
  - more trees: babool hedgerow, orchard mango row, gulmohar median row
  - seasonal specials: amaltas in full bloom cascade heavy, neem in new-leaf flush
  - flower pot rows (marigold kunda rows for temples)
  - garden ensembles: corner garden set, temple-approach set (small compositions
    Part-2 agents place as one unit)
  - rooftop garden set (grow bags + pots cluster)
  - more nature: crack grass tuft set, kerb weed strip, wall-top grass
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


POT_STD = [[0.010, 0.00], [0.10, 0.004], [0.115, 0.02], [0.15, 0.16], [0.16, 0.22], [0.175, 0.26], [0.185, 0.30]]
POT_BOWL = [[0.010, 0.00], [0.14, 0.004], [0.16, 0.04], [0.21, 0.13], [0.245, 0.17]]


def pot_lathe(profile, scale, mat, seg=9):
    prof = [[round(r * scale, 4), round(y * scale, 4)] for r, y in profile]
    return {"op": "lathe", "profile": prof, "seg": seg, "mat": mat}


def pot_simple_cyl(rim, h, mat, seg=5):
    return {"op": "cyl", "size": [round(rim * 0.85, 3), round(rim, 3), round(h, 3)],
            "pos": [0, round(h / 2, 3), 0], "seg": seg, "mat": mat}


# ------------------------------------------------------------------ pot clusters
def clusters_set():
    NURSERY_REF = ("Reference: the nursery corner — clusters of pots in rows and "
                   "pyramids outside Jaipur plant nurseries (Chandi-ki-takri, "
                   "Sikar Road style). Rows of same-shape pots, some empty, some "
                   "with saplings.")
    mats_pot = texmat("vegetation/terracotta_a")
    mats_soil = flat("#4a3a2e", 0.98)
    mats_leaf = leaf_mat("vegetation/bush_leafy_cutout", "#c8c8a0")
    for tag, n, sx, sz in (("row3", 3, 0.42, 0.0), ("row5", 5, 0.42, 0.0),
                           ("cluster", 6, 0.44, 0.40)):
        parts = []
        for i in range(n):
            if tag == "cluster":
                x = ((i * 37) % 100) / 100 * sx * 2 - sx
                z = (((i * 53) % 100) / 100 - 0.5) * sz * 2
            else:
                x = (i - (n - 1) / 2) * sx
                z = 0
            s = 0.5 + ((i * 29) % 20) / 100
            parts.append(pot_lathe(POT_STD, s, 0, seg=8))
            parts[-1]["pos"] = [round(x, 3), 0, round(z, 3)]
            if i % 2 == 0:
                parts.append({"op": "cyl", "size": [0.07, 0.07, 0.02],
                              "pos": [round(x, 3), round(0.29 * s, 3), round(z, 3)], "seg": 6, "mat": 1})
                parts.append(card(0.24, 0.2, x, 0.29 * s + 0.12, z, ry=i * 40, mat=2))
                parts.append(card(0.2, 0.18, x, 0.29 * s + 0.1, z, ry=i * 40 + 70, mat=2))
        W = max(1.0, n * sx + 0.3)
        lod1 = []
        lod2 = []
        for i in range(n):
            if tag == "cluster":
                x = ((i * 37) % 100) / 100 * sx * 2 - sx
                z = (((i * 53) % 100) / 100 - 0.5) * sz * 2
            else:
                x = (i - (n - 1) / 2) * sx
                z = 0
            s_i = 0.5 + ((i * 29) % 20) / 100
            if i % 2 == 0:
                lod1.append(pot_simple_cyl(0.185 * s_i, 0.3 * s_i, 0, seg=5))
                lod1[-1]["pos"] = [round(x, 3), round(0.15 * s_i, 3), round(z, 3)]
            if i % 3 == 0:
                lod2.append(pot_simple_cyl(0.185 * s_i, 0.3 * s_i, 0, seg=4))
                lod2[-1]["pos"] = [round(x, 3), round(0.15 * s_i, 3), round(z, 3)]
        emit({
            "id": f"vegetation.pot.cluster.{tag}", "label": f"Nursery Pot Cluster ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "cluster", "nursery", "garden", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [mats_pot, mats_soil, mats_leaf],
            "variants": [
                {"name": "terracotta_row", "partColors": [None, None, None]},
                {"name": "painted_row", "partColors": ["#c98a5a", None, None]},
                {"name": "mixed_plants", "partColors": [None, None, "#b8d8a0"]},
            ],
            "parts": parts,
            "lod1": lod1 or parts[:1], "lod2": lod2 or parts[:1],
            "notes": NURSERY_REF,
        })
    # pyramid stack (3 pots stacked rim-to-rim)
    parts = []
    for i, y in enumerate((0, 0.30, 0.58)):
        s = 0.75 - i * 0.12
        p = pot_lathe(POT_STD, s, 0, seg=8)
        p["pos"] = [0, round(y, 3), 0]
        # stacked pots show only the upper half — emulate by raising; acceptable
        parts.append(p)
    emit({
        "id": "vegetation.pot.cluster.stack3", "label": "Pot Pyramid Stack (3)",
        "category": "vegetation",
        "tags": ["vegetation", "pot", "stack", "nursery", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": [mats_pot],
        "variants": [{"name": "terracotta", "partColors": [None]},
                     {"name": "painted_teal", "partColors": ["#3f7f86"]}],
        "parts": parts, "lod1": parts[:2], "lod2": parts[:1],
        "notes": NURSERY_REF + " Vertical display stack.",
    })
    # planter troughs (cement/wood-look) with marigolds — hotel/civic look
    TROUGH_REF = ("Reference: cement planter troughs with marigold/periwinkle "
                  "displays outside hotels and sarkari gates.")
    for fp, mat0 in (("cement", texmat("vegetation/cement_pot_a", "#d0c8b8")),
                     ("plastic", texmat("vegetation/plastic_pot_a", "#7a6a5a"))):
        for tag, W in (("short", 0.9), ("long", 1.6)):
            mats = [mat0, leaf_mat("vegetation/marigold_row_cutout")]
            parts = [
                {"op": "box", "size": [W, 0.3, 0.36], "pos": [0, 0.15, 0], "mat": 0},
                card(W * 0.9, 0.26, 0, 0.38, 0.02, rx=78, mat=1),
                card(W * 0.9, 0.22, 0, 0.36, -0.02, rx=-78, mat=1),
                card(W * 0.8, 0.2, 0, 0.42, 0, ry=90, mat=1),
            ]
            emit({
                "id": f"vegetation.pot.trough.{fp}.{tag}", "label": f"Planter Trough {fp} ({tag})",
                "category": "vegetation",
                "tags": ["vegetation", "planter", "trough", "civic", "hotel", fp, "class:vegetation"],
                "bbox": [0, 0, 0],
                "materials": mats,
                "variants": [
                    {"name": "marigold", "partColors": [None, "#ffd8a0"]},
                    {"name": "pink_periwinkle", "partColors": [None, "#f8c8d8"]},
                    {"name": "white", "partColors": [None, "#f0eee0"]},
                ],
                "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
                "notes": TROUGH_REF,
            })
    # marigold kunda row (temple flower planters)
    KUNDA_REF = ("Reference: marigold kundas — the ringed flower planters at "
                 "temple approaches, heavy with genda for garlands.")
    for tag, W in (("row3", 1.2), ("row5", 2.0)):
        mats = [texmat("vegetation/terracotta_aged_a", "#c88858"),
                leaf_mat("vegetation/marigold_row_cutout")]
        parts = []
        for i in range(3 if tag == "row3" else 5):
            x = (i - ((3 if tag == "row3" else 5) - 1) / 2) * 0.4
            parts.append(pot_lathe(POT_BOWL, 0.45, 0, seg=7))
            parts[-1]["pos"] = [round(x, 3), 0, 0]
            parts.append(card(0.3, 0.26, x, 0.26, 0, ry=i * 40, mat=1))
            parts.append(card(0.28, 0.22, x, 0.24, 0, ry=i * 40 + 60, mat=1))
        lod1 = []
        lod2 = []
        for i in range(3 if tag == "row3" else 5):
            x = (i - ((3 if tag == "row3" else 5) - 1) / 2) * 0.4
            if i % 2 == 0:
                lod1.append(pot_simple_cyl(0.09, 0.14, 0, seg=5))
                lod1[-1]["pos"] = [round(x, 3), 0.07, 0]
                lod1.append(card(0.24, 0.2, x, 0.24, 0, ry=i * 40, mat=1))
            if i % 3 == 0:
                lod2.append(pot_simple_cyl(0.09, 0.14, 0, seg=4))
                lod2[-1]["pos"] = [round(x, 3), 0.07, 0]
        emit({
            "id": f"vegetation.pot.marigold.{tag}", "label": f"Marigold Kunda Row ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "marigold", "temple", "flowers", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "orange", "partColors": [None, "#ffb060"]},
                {"name": "deep_orange", "partColors": [None, "#f09040"]},
                {"name": "yellow", "partColors": [None, "#ffd070"]},
            ],
            "parts": parts, "lod1": lod1, "lod2": lod2,
            "notes": KUNDA_REF,
        })


# ------------------------------------------------------------------ rooftop garden
def rooftop_set():
    ROOF_REF = ("Reference: Jaipur rooftop kitchen gardens — poly grow bags with "
                "tomato/chilli, watered pots, a trellis of money plant. Terrace "
                "culture everywhere in the new city.")
    for tag, n in (("corner", 4), ("full", 7)):
        mats = [texmat("vegetation/growbag_a", "#2a2a2a"),
                flat("#4a3a2e", 0.98),
                leaf_mat("vegetation/leaves_bamboo_cutout", "#b8d8a0")]
        parts = []
        xs = [(0, 0), (0.35, 0.15), (-0.3, 0.1), (0.1, -0.35), (-0.25, -0.3), (0.4, -0.25), (-0.05, 0.4)]
        for i in range(n):
            x, z = xs[i]
            D = 0.26
            H = 0.24 + (i % 3) * 0.05
            parts.append({"op": "cyl", "size": [D / 2, D / 2 * 0.96, H],
                          "pos": [x, H / 2, z], "seg": 8, "mat": 0})
            parts.append({"op": "cyl", "size": [D / 2 * 0.9, D / 2 * 0.9, 0.02],
                          "pos": [x, H + 0.005, z], "seg": 6, "mat": 1})
            # plant: 2 blade cards
            parts.append(card(0.3, 0.3, x, H + 0.16, z, ry=i * 50, mat=2))
            parts.append(card(0.26, 0.26, x, H + 0.14, z, ry=i * 50 + 70, mat=2))
        emit({
            "id": f"vegetation.rooftop.garden.{tag}", "label": f"Rooftop Grow-Bag Garden ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "rooftop", "terrace", "growbag", "kitchen_garden", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "fresh_crops", "partColors": [None, None, "#b8e0a0"]},
                {"name": "late_season", "partColors": [None, None, "#c8c890"]},
                {"name": "dry_stalks", "partColors": [None, None, "#d8c890"]},
            ],
            "parts": parts, "lod1": parts[::3], "lod2": parts[::6] or parts[:2],
            "notes": ROOF_REF,
        })


# ------------------------------------------------------------------ orchard / hedgerow
def orchard_set():
    MANGO_ORCH = ("Reference: mango orchard rows — Dho Kothan and Sanganer "
                  "orchard-belt trees in regular grid spacing, 5m apart.")
    mats = [texmat("samples/bark_neem_a", "#c8b090"), leaf_mat("vegetation/leaves_mango_cutout")]
    for tag, n, sx in (("row2", 2, 5.0), ("row3", 3, 4.6)):
        parts = []
        for i in range(n):
            x = (i - (n - 1) / 2) * sx
            th = 2.8 + (i % 2) * 0.3
            parts.append({"op": "cyl", "size": [0.13, 0.2, th], "pos": [x, th / 2, 0], "seg": 9, "mat": 0})
            cy = th + 1.0
            for k in range(5):
                parts.append(card(3.4, 2.0, x, cy - k * 0.15, 0, ry=k * 36 + i * 18, rx=-8 if k % 2 else 6))
            parts.append(card(2.4, 2.2, x, cy + 1.0, 0, rx=72, ry=15))
        emit({
            "id": f"vegetation.orchard.mango.{tag}", "label": f"Mango Orchard Row ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "orchard", "mango", "row", "rural", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "lush_dark", "partColors": [None, "#98b888"]},
                {"name": "fruiting", "partColors": [None, "#b8d0a0"]},
                {"name": "dusty_summer", "partColors": [None, "#d0c8a0"]},
            ],
            "parts": parts,
            "lod1": [p for p in parts if p["op"] == "cyl"] + parts[6:10] + parts[13:16],
            "lod2": [{"op": "cyl", "size": [0.15, 0.22, 2.9], "pos": [0, 1.45, 0], "seg": 4, "mat": 0},
                     card(3.6, 2.4, 0, 4.0, 0, rx=-12),
                     card(3.6, 2.4, 0, 4.0, 0, rx=-12, ry=65)],
            "notes": MANGO_ORCH,
        })
    # babool/kikar scrub hedgerow (field boundary)
    HEDGEW_REF = ("Reference: kikar hedgerows — the thorny live fences of field "
                  "boundaries along Jaipur's rural roads; ragged, irregular.")
    mats = [texmat("vegetation/bark_kikar_a"), leaf_mat("vegetation/leaves_kikar_cutout")]
    for tag, W in (("short", 2.0), ("long", 3.5)):
        parts = []
        n = 4 if tag == "short" else 6
        for i in range(n):
            x = (i - (n - 1) / 2) * (W / n)
            th = 1.2 + ((i * 31) % 60) / 100
            parts.append({"op": "cyl", "size": [0.05, 0.09, th], "pos": [x, th / 2, ((i % 2) - 0.5) * 0.3], "seg": 6, "mat": 0})
            for k in range(3):
                parts.append(card(1.0, 0.8, x, th + 0.2 - k * 0.1, ((i % 2) - 0.5) * 0.3,
                                  ry=k * 60 + i * 25, rx=-10 if k % 2 else 8))
        emit({
            "id": f"vegetation.hedgerow.kikar.{tag}", "label": f"Kikar Thorn Hedgerow ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "hedgerow", "kikar", "field", "rural", "boundary", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "scrub_green", "partColors": [None, "#b8c998"]},
                {"name": "dry_gold", "partColors": [None, "#e0d0a0"]},
                {"name": "post_rain", "partColors": [None, "#98b888"]},
            ],
            "parts": parts,
            "lod1": [p for p in parts if p["op"] == "cyl"] + parts[4:8],
            "lod2": [parts[0], parts[4], parts[8]],
            "notes": HEDGEW_REF,
        })
    # gulmohar median row (the C-Scheme summer median)
    MEDIAN_REF = ("Reference: JLN Marg / C-Scheme medians planted with matching "
                  "gulmohars — a flaming corridor in May.")
    mats = [texmat("vegetation/bark_gulmohar_a"), leaf_mat("vegetation/leaves_gulmohar_cutout")]
    for tag, n, sx in (("row2", 2, 6.0), ("row3", 3, 6.0)):
        parts = []
        for i in range(n):
            x = (i - (n - 1) / 2) * sx
            th = 3.0
            parts.append({"op": "cyl", "size": [0.11, 0.16, th], "pos": [x, th / 2, 0], "seg": 8, "mat": 0})
            cy = th + 0.8
            for k in range(5):
                parts.append(card(4.2, 2.2, x, cy - k * 0.12, 0, ry=k * 36 + i * 22, rx=-8 if k % 2 else 7))
        emit({
            "id": f"vegetation.median.gulmohar.{tag}", "label": f"Gulmohar Median Row ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "row", "median", "avenue", "gulmohar", "summer", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "peak_bloom", "partColors": [None, "#ffb080"]},
                {"name": "early_bloom", "partColors": [None, "#ffd0a8"]},
                {"name": "green_season", "partColors": [None, "#c8d8b0"]},
            ],
            "parts": parts,
            "lod1": [p for p in parts if p["op"] == "cyl"] + parts[5:9],
            "lod2": [{"op": "cyl", "size": [0.13, 0.19, 3.0], "pos": [0, 1.5, 0], "seg": 4, "mat": 0},
                     card(4.4, 2.6, 0, 4.0, 0, rx=-12),
                     card(4.4, 2.6, 0, 4.0, 0, rx=-12, ry=65)],
            "notes": MEDIAN_REF,
        })


# ------------------------------------------------------------------ ensembles
def ensemble_set():
    # temple approach set: tulsi + marigold kundas + neem shade
    mats = [texmat("samples/bark_neem_a"), leaf_mat("vegetation/leaves_neem_v2_cutout"),
            texmat("vegetation/terracotta_a"), leaf_mat("vegetation/marigold_row_cutout")]
    parts = [
        # small neem
        {"op": "cyl", "size": [0.09, 0.14, 2.6], "pos": [-1.4, 1.3, -0.5], "seg": 9, "mat": 0},
    ]
    for k in range(5):
        parts.append(card(2.6, 1.6, -1.4, 3.2 - k * 0.1, -0.5, ry=k * 36, rx=-8 if k % 2 else 6, mat=1))
    # marigold kundas along the front
    for i in range(3):
        x = 0.6 + i * 0.5
        parts.append(pot_lathe(POT_BOWL, 0.45, 2, seg=7))
        parts[-1]["pos"] = [round(x, 3), 0, 0.8]
        parts.append(card(0.3, 0.26, x, 0.26, 0.8, ry=i * 40, mat=3))
    # tulsi pot at center-left
    parts.append(pot_lathe(POT_STD, 0.5, 2, seg=8))
    parts[-1]["pos"] = [0.0, 0, 0]
    for k in range(3):
        parts.append(card(0.26, 0.22, 0, 0.4, 0, ry=k * 60, mat=1))
    emit({
        "id": "vegetation.ensemble.temple", "label": "Temple Approach Garden Set",
        "category": "vegetation",
        "tags": ["vegetation", "ensemble", "temple", "garden", "class:detail"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "fresh", "partColors": [None, "#c2e0b0", None, "#ffb060"]},
            {"name": "dusty", "partColors": [None, "#d8cfa0", None, "#f0a040"]},
        ],
        "parts": parts, "lod1": parts[::2], "lod2": [p_ for p_ in parts[::5]][:8],
        "notes": ("Reference: the standard temple-front composition — shade neem, "
                  "tulsi pot, marigold kunda row. class:detail: one-unit placement "
                  "for Part-2 (anchor: temple doorways)."),
        "anchors": {"entranceSide": [1.6, 0, 0]},
    })
    # courtyard corner set: tulsi vrindavan + money plant pot + grass
    mats = [texmat("samples/plaster_pink_a", "#ece8dc"),
            texmat("samples/plaster_pink_a", "#c85a3a"),
            leaf_mat("vegetation/money_plant_a"),
            leaf_mat("vegetation/grass_mixed_cutout")]
    parts = [
        {"op": "box", "size": [0.5, 0.1, 0.5], "pos": [-0.6, 0.05, -0.4], "mat": 0},
        {"op": "cyl", "size": [0.16, 0.2, 0.28], "pos": [-0.6, 0.24, -0.4], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.21, 0.19, 0.09], "pos": [-0.6, 0.43, -0.4], "seg": 8, "mat": 1},
        card(0.26, 0.24, -0.6, 0.62, -0.4, mat=2),
        card(0.22, 0.2, -0.6, 0.6, -0.4, ry=70, mat=2),
        # money pot right
        pot_lathe(POT_STD, 0.5, 0, seg=8),
    ]
    parts[-1]["pos"] = [0.5, 0, 0.2]
    parts.append(card(0.3, 0.4, 0.5, 0.5, 0.2, mat=2))
    parts.append(card(0.3, 0.36, 0.5, 0.44, 0.2, ry=90, mat=2))
    # grass tufts
    parts.append(card(0.5, 0.35, 0.9, 0.18, -0.5, mat=3))
    parts.append(card(0.4, 0.3, 0.9, 0.15, -0.5, ry=60, mat=3))
    emit({
        "id": "vegetation.ensemble.courtyard", "label": "Courtyard Corner Garden Set",
        "category": "vegetation",
        "tags": ["vegetation", "ensemble", "courtyard", "garden", "class:detail"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "morning_watered", "partColors": [None, None, "#b8e0a0", "#b8d8a0"]},
            {"name": "dusty_evening", "partColors": [None, None, "#d0d0a8", "#d8d0a0"]},
        ],
        "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
        "notes": ("Reference: the haveli courtyard corner — whitewashed tulsi "
                  "vrindavan, money-plant pot, mixed grass. class:detail ensemble."),
    })


# ------------------------------------------------------------------ kerb/wall grass
def urban_set():
    # kerb weed strip: long sparse strip for road edges
    mats = [flat("#7a6a52", 0.95), leaf_mat("vegetation/weeds_crack_cutout")]
    for tag, W in (("short", 2.0), ("long", 4.0)):
        parts = [
            {"op": "box", "size": [W, 0.015, 0.3], "pos": [0, 0.007, 0], "mat": 0},
        ]
        for i in range(6 if tag == "short" else 10):
            x = ((i * 43) % 100) / 100 * W - W / 2
            parts.append(card(0.5, 0.26, x, 0.13, ((i * 17) % 100) / 200 - 0.1,
                              ry=i * 60, mat=1))
        emit({
            "id": f"vegetation.ground.kerbweeds.{tag}", "label": f"Kerb Weed Strip ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "weeds", "kerb", "road", "urban", "strip", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "dusty_green", "partColors": [None, "#c8c8a0"]},
                {"name": "monsoon_lush", "partColors": [None, "#a8c088"]},
                {"name": "dry_gold", "partColors": [None, "#e8d8a0"]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
            "notes": ("Reference: weeds along kerb lines and road shoulders — the "
                      "unkempt strip between asphalt and plot walls."),
        })
    # wall-top grass (papdi grass on parapets)
    for tag, W in (("short", 1.5), ("long", 3.0)):
        mats = [flat("#8a8074", 0.95), leaf_mat("vegetation/grass_dry_cutout")]
        parts = [
            {"op": "box", "size": [W, 0.06, 0.15], "pos": [0, 0.03, 0], "mat": 0},
            card(W * 0.9, 0.3, 0, 0.18, 0, mat=1),
            card(W * 0.9, 0.26, 0, 0.16, 0, ry=90, mat=1),
        ]
        emit({
            "id": f"vegetation.ground.wallgrass.{tag}", "label": f"Wall-Top Dry Grass ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "grass", "wall", "parapet", "rooftop", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "dry_gold", "partColors": [None, "#e8d8a0"]},
                {"name": "bleached", "partColors": [None, "#f0e8c8"]},
                {"name": "monsoon_green", "partColors": [None, "#b8d0a0"]},
            ],
            "parts": parts, "lod1": parts[:2], "lod2": [parts[0], parts[1]],
            "notes": ("Reference: papdi grass seeding in wall joints and parapet "
                      "tops — the beautiful neglect of old city walls."),
        })


clusters_set()
rooftop_set()
orchard_set()
ensemble_set()
urban_set()
print(f"TOP-UP PASS 2 DONE: {COUNT['n']} recipes")
