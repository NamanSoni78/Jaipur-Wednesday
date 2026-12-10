#!/usr/bin/env python3
"""
w6_build_recipes_i.py — W6 vegetation LAST pass (~60 objects) to cross 320:
  - more tree species coverage: imli (tamarind), jamun monsoon, kachnar mature,
    neem roadside lean variants, kikar wind-bent
  - vertical garden wall panel set
  - nursery bench set (sapling racks)
  - tulsi vrindavan painted/mini variants
  - champa (frangipani/plumeria) — temple garden tree
  - nilgiri stumps + coppice shoots
  - garden path edging with grass
  - window grill planters (the old-city grille pots)
  - cow-shed fodder set (green fodder bundles)
  - toran gate marigold garland (temples)
  - bucket + watering can (garden tools, vegetation-adjacent)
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


# ------------------------------------------------------------------ more trees
def trees_last_set():
    IMI_REF = ("Reference: tamarind (imli) — the huge shady imli of temple "
               "compounds; fine feathery leaves, dense dark canopy, 8-12m.")
    for tag, H, ctop, rb, rt, cw in (("young", 4.0, 2.4, 0.08, 0.13, 3.2), ("mature", 8.0, 3.6, 0.15, 0.25, 5.0)):
        w, h = cw, cw * 0.6
        cy = H - h / 2 - 0.1
        cards = [card(w, h, 0, cy, 0, ry=i * 45) for i in range(4)]
        cards.append(card(w * 0.8, h * 0.7, w * 0.2, cy - h * 0.2, 0.2, ry=22, rx=12))
        cards.append(card(w * 0.65, w * 0.65, 0, cy + h * 0.4, 0, rx=72, ry=25))
        parts = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 10, "mat": 0},
                 {"op": "cyl", "size": [0.04, 0.07, 1.3], "pos": [-0.3, ctop + 0.55, 0.1], "rot": [0, 0, 32], "seg": 6, "mat": 0},
                 {"op": "cyl", "size": [0.03, 0.06, 1.1], "pos": [0.3, ctop + 0.5, -0.1], "rot": [-22, 0, -28], "seg": 6, "mat": 0}] + cards
        emit({
            "id": f"vegetation.tree.imli.{tag}", "label": f"Tamarind Imli Tree ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "tamarind", "temple", "shade", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [texmat("samples/bark_neem_a", "#c8b090"), leaf_mat("vegetation/leaves_sheesham_cutout")],
            "variants": [
                {"name": "dense_dark", "partColors": [None, "#98b888"]},
                {"name": "dusty_summer", "partColors": [None, "#d0c8a0"]},
                {"name": "monsoon_deep", "partColors": [None, "#88a878"]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:3],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 0.95, h, 0, cy, 0, rx=-12)],
            "notes": IMI_REF,
        })
    CHAMPA_REF = ("Reference: champa (plumeria/frangipani) — the temple-garden "
                  "tree with thick succulent branches and white-pink scented "
                  "flowers; leafless for months, then glossy leaves.")
    for tag, H, ctop, rb, rt, cw, leafy in (("leafy", 4.5, 2.4, 0.09, 0.14, 3.0, True), ("bare_bloom", 3.8, 2.2, 0.08, 0.13, 2.6, False)):
        w, h = cw, cw * 0.5
        cy = H - h / 2 - 0.08
        cards = []
        if leafy:
            cards = [card(w, h, 0, cy, 0, ry=i * 45) for i in range(3)]
            cards.append(card(w * 0.7, w * 0.7, 0, cy + h * 0.32, 0, rx=72, ry=25))
        # thick succulent fork branches (signature silhouette)
        parts = [
            {"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 9, "mat": 0},
            {"op": "cyl", "size": [0.05, 0.08, 1.2], "pos": [-0.28, ctop + 0.5, 0.12], "rot": [0, 0, 40], "seg": 6, "mat": 0},
            {"op": "cyl", "size": [0.05, 0.08, 1.0], "pos": [0.28, ctop + 0.42, -0.1], "rot": [0, 0, -42], "seg": 6, "mat": 0},
            {"op": "cyl", "size": [0.04, 0.06, 0.7], "pos": [-0.5, ctop + 1.0, 0.18], "rot": [0, 0, 55], "seg": 5, "mat": 0},
            {"op": "cyl", "size": [0.04, 0.06, 0.6], "pos": [0.52, ctop + 0.85, -0.18], "rot": [0, 0, -58], "seg": 5, "mat": 0},
        ] + cards
        mats = [texmat("samples/bark_neem_a", "#a89880"),
                leaf_mat("vegetation/bush_chandni_cutout", "#e8e0d0")]
        emit({
            "id": f"vegetation.tree.champa.{tag}", "label": f"Champa Frangipani ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "frangipani", "temple", "garden", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "white_bloom", "partColors": [None, "#f8f0e8"]},
                {"name": "pink_center", "partColors": [None, "#f0e0d8"]},
                {"name": "leafy_green", "partColors": [None, "#c0d0a8"]},
                {"name": "bare_winter", "partColors": [None, "#d8d0c0"]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + parts[1:3] + cards[:2],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     {"op": "cyl", "size": [0.06, 0.09, 1.1], "pos": [-0.25, ctop + 0.45, 0.1], "rot": [0, 0, 40], "seg": 4, "mat": 0},
                     {"op": "cyl", "size": [0.06, 0.09, 1.0], "pos": [0.25, ctop + 0.4, -0.1], "rot": [0, 0, -40], "seg": 4, "mat": 0}]
                     + ([card(w * 0.95, h, 0, cy, 0, rx=-12)] if leafy else []),
            "notes": CHAMPA_REF,
        })
    # wind-bent kikar (the roadside survivor)
    WIND_REF = ("Reference: highway kikar bent by years of truck wash and monsoon "
                "winds — trunk curves, crown grows downwind. The survivor silhouette.")
    mats = [texmat("vegetation/bark_kikar_a"), leaf_mat("vegetation/leaves_kikar_cutout")]
    for tag, bend, H in (("slight", 12, 4.5), ("hard", 25, 3.8)):
        cw = 3.0
        w, h = cw, cw * 0.5
        ctop = H - h - 0.5
        cy = H - h / 2 - 0.1
        parts = [
            # bent trunk: 2 stacked segments with rz bend
            {"op": "cyl", "size": [0.08, 0.13, ctop * 0.6], "pos": [0, ctop * 0.3, 0], "seg": 8, "mat": 0},
            {"op": "cyl", "size": [0.05, 0.08, ctop * 0.5], "pos": [round(math.sin(math.radians(bend)) * ctop * 0.25, 3), round(ctop * 0.8, 3), 0],
             "rot": [0, 0, bend], "seg": 7, "mat": 0},
        ]
        cards = [card(w, h, round(math.sin(math.radians(bend)) * ctop * 0.4, 3) + 0.5, cy, 0.2, ry=i * 45, rx=-8) for i in range(3)]
        cards.append(card(w * 0.8, h * 0.8, round(math.sin(math.radians(bend)) * ctop * 0.4, 3) + 0.7, cy - h * 0.2, 0.3, ry=30, rx=15))
        parts += cards
        emit({
            "id": f"vegetation.tree.kikar.windbent.{tag}", "label": f"Wind-Bent Kikar ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "kikar", "highway", "survivor", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "arid_green", "partColors": [None, "#b8c998"]},
                {"name": "dry_gold", "partColors": [None, "#e0d0a0"]},
            ],
            "parts": parts,
            "lod1": parts[:3],
            "lod2": [{"op": "cyl", "size": [0.09, 0.14, ctop], "pos": [0, ctop / 2, 0], "rot": [0, 0, bend // 2], "seg": 4, "mat": 0},
                     card(w * 0.95, h, 0.5, cy, 0.2, rx=-12)],
            "notes": WIND_REF,
        })
    # nilgiri stump + coppice (eucalyptus cut-back)
    STUMP_REF = ("Reference: cut-back eucalyptus/nilgiri — stumps coppicing with a "
                 "shock of new shoots after the saw; common after storm clearing.")
    mats = [texmat("vegetation/bark_dry_a"), leaf_mat("vegetation/leaves_eucalyptus_cutout", "#c8d8c0")]
    for tag, sh, n_shoots in (("fresh", 0.5, 5), ("old", 0.8, 7)):
        parts = [
            {"op": "cyl", "size": [0.13, 0.18, 0.5], "pos": [0, 0.25, 0], "seg": 9, "mat": 0},
        ]
        for i in range(n_shoots):
            ang = i * (360 / n_shoots)
            x = round(math.sin(math.radians(ang)) * 0.12, 3)
            z = round(math.cos(math.radians(ang)) * 0.12, 3)
            parts.append({"op": "cyl", "size": [0.012, 0.02, sh], "pos": [x, 0.5 + sh / 2, z],
                          "rot": [(i % 3 - 1) * 6, 0, (i % 4 - 1.5) * 5], "seg": 4, "mat": 0})
            parts.append(card(0.4, 0.8, x, 0.5 + sh * 0.8, z, ry=ang, rx=-20 if i % 2 else -32))
        emit({
            "id": f"vegetation.tree.stump.coppice.{tag}", "label": f"Eucalyptus Coppice Stump ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "stump", "coppice", "eucalyptus", "cleared", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "fresh_shoots", "partColors": [None, "#c8e0b0"]},
                {"name": "dusty_shoots", "partColors": [None, "#d0d0a8"]},
            ],
            "parts": parts,
            "lod1": parts[:1] + [p for p in parts if p["op"] == "plane"][:3],
            "lod2": [parts[0], parts[-1]],
            "notes": STUMP_REF,
        })


# ------------------------------------------------------------------ vertical garden
def vertical_set():
    VERT_REF = ("Reference: the vertical garden wall — living walls on the new "
                "smart-city pillars and cafe fronts; potted grids of foliage.")
    mats = [texmat("vegetation/plastic_pot_a", "#5a5a5a"), leaf_mat("vegetation/money_plant_a"),
            flat("#4a4a4a", 0.6, {"metalness": 0.4})]
    for tag, W, H, n_r, n_c in (("panel", 1.2, 1.8, 3, 4), ("pillar_wrap", 0.9, 2.4, 4, 3)):
        parts = [
            {"op": "box", "size": [W, H, 0.06], "pos": [0, H / 2, 0], "mat": 2},
        ]
        for r in range(n_r):
            for c in range(n_c):
                x = (c - (n_c - 1) / 2) * (W / n_c)
                y = 0.2 + r * ((H - 0.3) / max(1, n_r - 1))
                parts.append({"op": "cyl", "size": [0.07, 0.09, 0.12], "pos": [round(x, 3), round(y, 3), 0.07], "seg": 7, "mat": 0})
                parts.append(card(0.24, 0.3, round(x, 3), round(y + 0.12, 3), 0.1, ry=int(x * 40) % 90, mat=1))
        emit({
            "id": f"vegetation.verticalgarden.{tag}", "label": f"Vertical Garden ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "vertical_garden", "wall", "modern", "civic", "class:detail"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "money_green", "partColors": [None, "#b8e0a0", None]},
                {"name": "variegated", "partColors": [None, "#d8e0b8", None]},
                {"name": "dusty", "partColors": [None, "#c0c8a8", None]},
            ],
            "parts": parts,
            "lod1": parts[:1] + [p for p in parts if p["op"] == "plane"][:5],
            "lod2": [parts[0], parts[2]],
            "notes": VERT_REF + " class:detail — smart-city green walls.",
        })


# ------------------------------------------------------------------ nursery bench
def nursery_bench_set():
    BENCH_REF = ("Reference: nursery display benches — steel-tube racks holding "
                 "rows of sapling bags and pots, shaded by shade-net.")
    mats = [flat("#6a6a6a", 0.5, {"metalness": 0.6}), texmat("vegetation/growbag_a", "#2a2a2a"),
            texmat("vegetation/terracotta_a"), leaf_mat("vegetation/weeds_crack_cutout", "#c0d0a0")]
    for tag, W, n_shelves in (("bench2", 1.2, 2), ("bench3", 2.0, 3)):
        parts = []
        for s_i in range(n_shelves):
            y = 0.35 + s_i * 0.35
            parts.append({"op": "box", "size": [W, 0.025, 0.4], "pos": [0, y, 0], "mat": 0})
            # legs
            parts.append({"op": "cyl", "size": [0.014, 0.014, y], "pos": [-W / 2 + 0.06, y / 2, 0.16], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.014, 0.014, y], "pos": [-W / 2 + 0.06, y / 2, -0.16], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.014, 0.014, y], "pos": [W / 2 - 0.06, y / 2, 0.16], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.014, 0.014, y], "pos": [W / 2 - 0.06, y / 2, -0.16], "seg": 4, "mat": 0})
            # pots/bags on shelf
            n = 4 if W > 1.5 else 3
            for i in range(n):
                x = (i - (n - 1) / 2) * (W - 0.2) / n
                if i % 2:
                    parts.append({"op": "cyl", "size": [0.08, 0.09, 0.16], "pos": [round(x, 3), y + 0.095, 0.05], "seg": 7, "mat": 1})
                    parts.append(card(0.2, 0.2, round(x, 3), y + 0.24, 0.05, ry=i * 40, mat=3))
                else:
                    parts.append({"op": "lathe", "profile": [[0.006, 0.0], [0.07, 0.004], [0.08, 0.03], [0.1, 0.15], [0.11, 0.19]], "seg": 7, "mat": 2,
                                  "pos": [round(x, 3), y + 0.01, 0.03]})
                    parts.append(card(0.18, 0.18, round(x, 3), y + 0.24, 0.03, ry=i * 40, mat=3))
        emit({
            "id": f"vegetation.nursery.bench.{tag}", "label": f"Nursery Display Bench ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "nursery", "bench", "rack", "sapling", "shop", "class:detail"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "stocked", "partColors": [None, None, None, "#c0d0a0"]},
                {"name": "dusty_stock", "partColors": [None, None, "#c8b8a8", "#d0c8a0"]},
            ],
            "parts": parts,
            "lod1": parts[::2], "lod2": parts[::4] or parts[:2],
            "notes": BENCH_REF + " class:detail — nursery shop scene unit.",
        })


# ------------------------------------------------------------------ toran + tools
def misc_last_set():
    TORAN_REF = ("Reference: the marigold toran — strung garlands on temple gates "
                 "and shop openings at festivals; rows of genda on jute thread.")
    mats = [leaf_mat("vegetation/marigold_row_cutout"), flat("#b8a068", 0.95)]
    for tag, W, sag in (("gate", 2.0, 0.25), ("doorway", 1.0, 0.18)):
        parts = [
            # jute string arcs
            {"op": "tube", "path": [[-W / 2, 2.2, 0], [-W / 6, 2.2 - sag, 0], [W / 6, 2.2 - sag, 0], [W / 2, 2.2, 0]], "r": 0.006, "seg": 4, "mat": 1},
            {"op": "tube", "path": [[-W / 2, 2.05, 0.02], [-W / 6, 2.05 - sag * 1.15, 0.02], [W / 6, 2.05 - sag * 1.15, 0.02], [W / 2, 2.05, 0.02]], "r": 0.006, "seg": 4, "mat": 1},
            # marigold strings as cards along the sag
            card(W * 0.92, 0.3, 0, 2.2 - sag / 2, 0, mat=0),
            card(W * 0.88, 0.28, 0, 2.05 - sag * 0.6, 0.03, ry=4, mat=0),
        ]
        emit({
            "id": f"vegetation.toran.marigold.{tag}", "label": f"Marigold Toran ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "toran", "garland", "marigold", "festival", "temple", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "orange", "partColors": ["#ffb060", None]},
                {"name": "deep_orange", "partColors": ["#f09040", None]},
                {"name": "yellow_white_mix", "partColors": ["#ffd070", None]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[2]],
            "notes": TORAN_REF + " Hangs across gates (top at ~2.2m).",
        })
    FODDER_REF = ("Reference: fodder bundles — green berseem/alfalfa and dry "
                  "bhusa heaps tied for the cattle shed and doodhwalas.")
    mats = [texmat("vegetation/straw_a"), leaf_mat("vegetation/leaves_sugarcane_cutout", "#b8d898")]
    for tag, tex_idx, r in (("green", 1, 0.35), ("dry_bhusa", 0, 0.45)):
        mats_local = [mats[0], mats[1]] if tag == "green" else [mats[0]]
        parts = [
            {"op": "lathe", "profile": [[0.02, 0.0], [r * 0.5, 0.004], [r, 0.18], [r * 0.75, 0.3]], "seg": 8, "mat": 0},
        ]
        if tag == "green":
            parts.append(card(r * 1.6, 0.4, 0, 0.25, 0, mat=1))
            parts.append(card(r * 1.6, 0.36, 0, 0.22, 0, ry=60, mat=1))
        # jute ties
        parts.append({"op": "cyl", "size": [r * 0.9, r * 0.95, 0.03], "pos": [0, 0.12, 0], "seg": 6, "mat": 0})
        emit({
            "id": f"vegetation.village.fodder.{tag}", "label": f"{'Green Fodder' if tag == 'green' else 'Dry Bhusa'} Bundle",
            "category": "vegetation",
            "tags": ["vegetation", "fodder", "cattle", "village", tag, "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats_local,
            "variants": [{"name": "fresh", "partColors": [None] * len(mats_local)},
                         {"name": "dusty", "partColors": ["#d0c0a0"] * len(mats_local)}],
            "parts": parts, "lod1": parts[:1] + parts[1:2], "lod2": [parts[0]],
            "notes": FODDER_REF,
        })
    # watering can (tin, garden)
    CAN_REF = ("Reference: the tinned watering can (damicha) of every mali — "
               "cylinder body, spout, handle; planted-garden adjacency.")
    mats = [texmat("samples/paint_worn_a", "#7a8a8a")]
    for tag, D, H in (("small", 0.18, 0.22), ("large", 0.26, 0.3)):
        parts = [
            {"op": "cyl", "size": [D / 2, D / 2 * 0.95, H], "pos": [0, H / 2, 0], "seg": 10, "mat": 0},
            {"op": "cyl", "size": [0.012, 0.02, 0.22], "pos": [D / 2 + 0.09, H * 0.55, 0], "rot": [0, 0, -68], "seg": 4, "mat": 0},
            {"op": "cyl", "size": [0.035, 0.035, 0.01], "pos": [D / 2 + 0.19, H * 0.75, 0], "rot": [0, 0, -68], "seg": 6, "mat": 0},
            {"op": "tube", "path": [[-D / 2, H * 0.95, 0], [-D / 2 - 0.05, H + 0.08, 0], [D / 2, H * 0.98, 0.05]], "r": 0.008, "seg": 3, "mat": 0},
            {"op": "cyl", "size": [D / 5, D / 5, 0.01], "pos": [0, H + 0.005, 0], "seg": 6, "mat": 0},
        ]
        emit({
            "id": f"vegetation.village.wateringcan.{tag}", "label": f"Watering Can ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tool", "garden", "watering", "mali", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "tin_grey", "partColors": ["#8a9494"]},
                {"name": "painted_green", "partColors": ["#4a7a4a"]},
                {"name": "rusty", "partColors": ["#8a6a4a"]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0]],
            "notes": CAN_REF,
        })
    # window grill planter (the old-city grille pot row)
    GRILL_REF = ("Reference: pots standing on the old-city window grille (jaali "
                 "ke lohe) — chandni and money plants at first-floor sills.")
    mats = [flat("#5a5a5a", 0.5, {"metalness": 0.7}), texmat("vegetation/terracotta_a"),
            leaf_mat("vegetation/bush_chandni_cutout", "#f0ece0")]
    for tag, n in (("single", 1), ("row3", 3)):
        parts = []
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.36
            # grille ledge
            parts.append({"op": "box", "size": [0.34 if n == 1 else 1.15, 0.02, 0.24], "pos": [0, 0.9, 0], "mat": 0})
            # pot
            parts.append({"op": "lathe", "profile": [[0.006, 0.0], [0.06, 0.004], [0.075, 0.02], [0.095, 0.13], [0.105, 0.16]], "seg": 7, "mat": 1,
                          "pos": [round(x, 3), 0.91, 0]})
            parts.append(card(0.2, 0.2, round(x, 3), 1.15, 0, ry=i * 40, mat=2))
        emit({
            "id": f"vegetation.grillplanter.{tag}", "label": f"Window Grill Planter ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "planter", "grill", "window", "old_city", "balcony", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "white_chandni", "partColors": [None, None, "#f8f4ec"]},
                {"name": "dusty", "partColors": [None, "#c8b8a8", "#e0dcd0"]},
                {"name": "painted_pots", "partColors": [None, "#3f7f86", None]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3] or parts[:2],
            "notes": GRILL_REF + " Ledge at 0.9m (window-sill height).",
        })


trees_last_set()
vertical_set()
nursery_bench_set()
misc_last_set()
print(f"LAST PASS DONE: {COUNT['n']} recipes")
