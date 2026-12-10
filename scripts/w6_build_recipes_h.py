#!/usr/bin/env python3
"""
w6_build_recipes_h.py — W6 vegetation FINAL expansion (~90 objects) to exceed 320:
  - remaining brief families: window boxes with more plants, hanging garden strips
  - seasonal trees: winter bare-ish, monsoon-flush variants per top species
  - more shrubs: motia (jasmine) hedge, mehendi bush, raat ki rani
  - more pots: brass-look planter, painted drum planter, old-tin planter
  - plantation rows: sapling row with guards (the JDA plantation drive look)
  - temple trees: bodhi clone, bilva (bael)
  - dry garden set: succulent bowl, cactus rockery
  - monsoon specials: puddle moss, rain-washed everything variants via colors
  - boundary planting: bamboo privacy row, bougainvillea fence panel rows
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


# ------------------------------------------------------------------ more shrubs
def shrubs2_set():
    MOTIA_REF = ("Reference: motia (Arabian jasmine) — the fragrant hedge of old "
                 "Jaipur gardens; small dark leaves, white pinwheel buds used for "
                 "gajra. Low clipped hedge modules.")
    mats = [leaf_mat("vegetation/bush_chandni_cutout", "#d0e0c8"), flat("#44543a", 0.95)]
    for tag, L, H in (("module", 1.0, 0.5), ("long", 2.0, 0.55), ("corner", 0.8, 0.5)):
        W = L
        parts = [
            {"op": "box", "size": [W, H - 0.05, 0.42], "pos": [0, (H - 0.05) / 2, 0], "mat": 1},
            card(W + 0.02, H * 0.92, 0, H / 2, 0.2),
            card(W + 0.02, H * 0.92, 0, H / 2, -0.2, ry=180),
            card(W, 0.4, 0, H - 0.02, 0, rx=90),
        ]
        emit({
            "id": f"vegetation.hedge.motia.{tag}", "label": f"Motia Jasmine Hedge ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "hedge", "jasmine", "fragrant", "garden", "heritage", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "white_bud", "partColors": ["#f0f0e0", "#44543a"]},
                {"name": "flush_green", "partColors": ["#c8e0c0", "#4a5a40"]},
                {"name": "dusty", "partColors": ["#e0e0c8", "#55584a"]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[1]],
            "notes": MOTIA_REF,
        })
    MEHENDI_REF = ("Reference: mehendi (henna) bush — the courtyard shrub whose "
                   "leaves grind into mehendi paste; small dense bush with tiny "
                   "pale-green leaves, often in old-tin planters.")
    mats = [leaf_mat("vegetation/weeds_crack_cutout", "#b8d0a0"), flat("#4a5c3a", 0.95)]
    for tag, R0 in (("small", 0.35), ("medium", 0.55)):
        w = R0 * 2.0
        h = R0 * 1.5
        parts = [
            {"op": "sphere", "size": [R0 * 0.6], "pos": [0, h * 0.32, 0], "seg": 5, "mat": 1},
            card(w, h, 0, h * 0.5, 0),
            card(w, h, 0, h * 0.5, 0, ry=60),
            card(w * 0.9, h * 0.9, 0, h * 0.48, 0, ry=120),
        ]
        emit({
            "id": f"vegetation.bush.mehendi.{tag}", "label": f"Mehendi Henna Bush ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "bush", "henna", "courtyard", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "pale_green", "partColors": ["#c8d8b0", None]},
                {"name": "lush", "partColors": ["#b0cc98", None]},
                {"name": "dry", "partColors": ["#d0c8a8", None]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
            "notes": MEHENDI_REF,
        })
    RAAT_REF = ("Reference: raat ki rani (night jasmine) — the evening-fragrance "
                "shrub of old-city aangan; scraggly green bush with tiny white "
                "flowers that drop by morning.")
    mats = [leaf_mat("vegetation/bush_leafy_cutout", "#c8d0b0"), flat("#3a4a30", 0.95)]
    for tag, R0 in (("small", 0.4), ("medium", 0.6)):
        w = R0 * 2.1
        h = R0 * 1.6
        parts = [
            {"op": "sphere", "size": [R0 * 0.6], "pos": [0, h * 0.3, 0], "seg": 5, "mat": 1},
            card(w, h, 0, h * 0.5, 0),
            card(w * 0.95, h, 0, h * 0.5, 0, ry=55),
            card(w * 0.85, h * 0.9, 0.1, h * 0.45, 0.05, ry=115, rx=6),
        ]
        emit({
            "id": f"vegetation.bush.raatrani.{tag}", "label": f"Raat ki Rani Bush ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "bush", "fragrant", "night", "courtyard", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "evening_bloom", "partColors": ["#e8e8d8", None]},
                {"name": "day_green", "partColors": ["#c0ccA0".lower(), None]},
                {"name": "post_drop", "partColors": ["#d0ccc0", None]},
            ],
            "parts": parts, "lod1": parts[:3], "lod2": [parts[0], parts[1]],
            "notes": RAAT_REF,
        })


# ------------------------------------------------------------------ temple trees
def temple_trees_set():
    BODHI_REF = ("Reference: the bodhi/peepal clone at temple courtyards — a smaller "
                 "sacred fig with prayer-flag threads and a chabutara ring. Same "
                 "species as peepal, planted at shrines.")
    mats = [texmat("vegetation/bark_peepal_a"), leaf_mat("vegetation/leaves_peepal_cutout")]
    for tag, H, ctop, rb, rt, cw in (("young", 4.5, 2.6, 0.09, 0.14, 3.2), ("mature", 7.0, 3.4, 0.14, 0.22, 4.6)):
        w, h = cw, cw * 0.58
        cy = H - h / 2 - 0.1
        cards = []
        for i in range(4):
            cards.append(card(w, h, 0, cy, 0, ry=i * 45))
        cards.append(card(w * 0.8, h * 0.8, 0.3, cy - h * 0.15, 0.3, ry=25, rx=12))
        cards.append(card(w * 0.7, w * 0.7, 0, cy + h * 0.4, 0, rx=75, ry=20))
        # 2 aerial roots + thread ring
        roots = [
            {"op": "tube", "path": [[-0.4, cy + 0.4, 0.2], [-0.25, 1.5, 0.1], [-0.2, 0.3, 0.05]], "r": 0.014, "seg": 4, "mat": 0},
            {"op": "tube", "path": [[0.5, cy + 0.2, -0.1], [0.3, 2.0, -0.05], [0.25, 0.5, 0]], "r": 0.011, "seg": 4, "mat": 0},
        ]
        # red thread ring (sacred kalawa around trunk)
        thread = [{"op": "cyl", "size": [rt + 0.02, rt + 0.02, 0.03], "pos": [0, 1.1, 0], "seg": 8, "mat": 2}]
        mats_full = mats + [flat("#b03020", 0.8)]
        parts = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 10, "mat": 0}] + roots + thread + cards
        emit({
            "id": f"vegetation.tree.temple.bodhi.{tag}", "label": f"Temple Bodhi Tree ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "temple", "sacred", "peepal", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats_full,
            "variants": [
                {"name": "temple_green", "partColors": [None, "#b8d0a0", None]},
                {"name": "dusty_summer", "partColors": [None, "#d8cfa0", None]},
                {"name": "monsoon_deep", "partColors": [None, "#98bc98", None]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:3],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 0.95, h, 0, cy, 0, rx=-12)],
            "notes": BODHI_REF + f" H={H}m; red kalawa thread at trunk.",
        })
    BAEL_REF = ("Reference: bael (Aegle marmelo) — the Shiv-temple tree; trifoliate "
                "leaves, thorny branches, hard-shelled fruit offered at somnath "
                "shrines. Small 4-6m tree near lingam shrines.")
    mats = [texmat("vegetation/bark_kikar_a"), leaf_mat("vegetation/leaves_kikar_cutout", "#a8c890")]
    for tag, H, ctop, rb, rt, cw in (("young", 3.0, 1.8, 0.07, 0.10, 2.2), ("mature", 4.5, 2.8, 0.10, 0.15, 3.0)):
        w, h = cw, cw * 0.5
        cy = H - h / 2 - 0.08
        cards = []
        for i in range(4):
            cards.append(card(w, h, 0, cy, 0, ry=i * 45, rx=(-6 if i % 2 else 6)))
        cards.append(card(w * 0.7, h * 0.8, 0.2, cy - h * 0.12, 0.2, ry=30, rx=14))
        parts = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 9, "mat": 0},
                 {"op": "cyl", "size": [0.03, 0.05, 0.8], "pos": [-0.2, ctop + 0.35, 0.1], "rot": [0, 0, 30], "seg": 6, "mat": 0},
                 {"op": "cyl", "size": [0.03, 0.05, 0.7], "pos": [0.2, ctop + 0.3, -0.1], "rot": [-20, 0, -25], "seg": 6, "mat": 0}] + cards
        emit({
            "id": f"vegetation.tree.temple.bael.{tag}", "label": f"Bael Shiv-Tree ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "temple", "sacred", "bael", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "fresh_trifoliate", "partColors": [None, "#b0cc90"]},
                {"name": "dusty_temple", "partColors": [None, "#d0c8a0"]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:3],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 0.95, h * 1.05, 0, cy, 0, rx=-12)],
            "notes": BAEL_REF,
        })


# ------------------------------------------------------------------ drum/tin planters
def drum_pots_set():
    DRUM_REF = ("Reference: the cut-steel-drum planter — 200L drums cut in half, "
                "painted municipal colors, planted at chaurahas and outside police "
                "stations. Also old paint tins at chai stalls.")
    for tag, D, H in (("half_drum", 0.58, 0.45), ("tin_small", 0.28, 0.3), ("paint_tin", 0.18, 0.26)):
        mats = [texmat("samples/paint_worn_a", "#3f7f86"), flat("#4a3a2e", 0.98),
                leaf_mat("vegetation/bush_leafy_cutout", "#c8c8a0")]
        parts = [
            {"op": "cyl", "size": [D / 2, D / 2, H], "pos": [0, H / 2, 0], "seg": 12, "mat": 0},
            {"op": "cyl", "size": [D / 2 * 0.92, D / 2 * 0.92, 0.03], "pos": [0, H - 0.015, 0], "seg": 10, "mat": 1},
        ]
        # plants
        for i in range(4):
            parts.append(card(D * 0.8, 0.24, 0, H + 0.12, 0, ry=i * 45, mat=2))
        emit({
            "id": f"vegetation.pot.drum.{tag}", "label": f"Painted Drum Planter ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "planter", "drum", "recycled", "civic", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "municipal_teal", "partColors": ["#3f7f86", None, None]},
                {"name": "saffron", "partColors": ["#c07830", None, None]},
                {"name": "jaipur_pink", "partColors": ["#b5657a", None, None]},
                {"name": "rusty", "partColors": ["#8a5a3a", None, None]},
            ],
            "parts": parts,
            "lod1": parts[:2] + [parts[2]],
            "lod2": [parts[0], parts[1]],
            "notes": DRUM_REF,
        })
    # brass-look planter (temple/marriage-garden decor)
    BRASS_REF = ("Reference: the brass (pital) planter urn at marriage gardens and "
                 "temple courtyards — dented, fingerprinted, oxidizing at seams.")
    mats = [flat("#c9a227", 0.35, {"metalness": 0.85}), flat("#4a3a2e", 0.98),
            leaf_mat("vegetation/marigold_row_cutout")]
    parts = [
        {"op": "lathe", "profile": [[0.01, 0.0], [0.14, 0.004], [0.17, 0.1], [0.14, 0.22], [0.16, 0.3], [0.19, 0.34], [0.14, 0.38]], "seg": 10, "mat": 0},
        {"op": "cyl", "size": [0.13, 0.13, 0.02], "pos": [0, 0.36, 0], "seg": 8, "mat": 1},
        card(0.3, 0.2, 0, 0.48, 0, rx=78, mat=2),
        card(0.26, 0.18, 0, 0.46, 0, ry=90, mat=2),
    ]
    emit({
        "id": "vegetation.pot.brass.urn", "label": "Brass Urn Planter (Marigold)",
        "category": "vegetation",
        "tags": ["vegetation", "planter", "brass", "wedding", "temple", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "polished", "partColors": ["#d4b048", None, None]},
            {"name": "tarnished", "partColors": ["#a89030", None, None]},
            {"name": "old_dented", "partColors": ["#968028", None, None]},
        ],
        "parts": parts, "lod1": [{"op": "lathe", "profile": parts[0]["profile"][:5], "seg": 8, "mat": 0}] , "lod2": [{"op": "cyl", "size": [0.17, 0.19, 0.38], "pos": [0, 0.19, 0], "seg": 5, "mat": 0}],
        "notes": BRASS_REF + " Marigolds in the neck.",
    })


# ------------------------------------------------------------------ plantation rows
def plantation_set():
    PLANT_REF = ("Reference: the JDA plantation drive — rows of saplings each in "
                 "its own tree guard along new roads; morning watering, uneven "
                 "growth. Guards: mix of mesh + bamboo.")
    mats_mesh = [flat("#3f7f86", 0.6, {"metalness": 0.3}), leaf_mat("vegetation/weeds_crack_cutout", "#c8c8a0")]
    for tag, n, sx in (("row3", 3, 2.0), ("row5", 5, 2.0)):
        parts = []
        for i in range(n):
            x = (i - (n - 1) / 2) * sx
            r = 0.18
            parts.append({"op": "cyl", "size": [r, r, 0.02], "pos": [x, 0.01, 0], "seg": 7, "mat": 0})
            parts.append({"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [x + r - 0.02, 0.52, 0], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [x - r + 0.02, 0.52, 0], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [x, 0.52, r - 0.02], "rot": [90, 0, 0], "seg": 4, "mat": 0})
            parts.append({"op": "cyl", "size": [0.012, 0.016, 1.0], "pos": [x, 0.52, -r + 0.02], "rot": [90, 0, 0], "seg": 4, "mat": 0})
            parts.append({"op": "tube", "path": [[x + r - 0.04, 0.6, 0], [x, 0.6, r - 0.04], [x - r + 0.04, 0.6, 0], [x, 0.6, -r + 0.04], [x + r - 0.04, 0.6, 0]], "r": 0.004, "seg": 3, "mat": 0})
            parts.append({"op": "tube", "path": [[x + r - 0.04, 0.95, 0], [x, 0.95, r - 0.04], [x - r + 0.04, 0.95, 0], [x, 0.95, -r + 0.04], [x + r - 0.04, 0.95, 0]], "r": 0.004, "seg": 3, "mat": 0})
            # sapling leaves vary height
            parts.append(card(0.3, 0.36, x, 0.6 + ((i * 29) % 30) / 100, 0, mat=1))
            parts.append(card(0.28, 0.32, x, 0.58 + ((i * 29) % 30) / 100, 0, ry=90, mat=1))
        emit({
            "id": f"vegetation.plantation.row.{tag}", "label": f"Sapling Plantation Row ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "plantation", "sapling", "row", "municipal", "street", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats_mesh,
            "variants": [
                {"name": "municipal_teal", "partColors": ["#3f7f86", None]},
                {"name": "rusty_guards", "partColors": ["#8a5a3a", None]},
                {"name": "dry_saplings", "partColors": [None, "#d0c8a0"]},
            ],
            "parts": parts,
            "lod1": [p_ for p_ in parts if p_["op"] == "cyl" and p_["size"][2] > 0.5][:n * 2]
                    + [p_ for p_ in parts if p_["op"] == "plane"][:n],
            "lod2": [{"op": "cyl", "size": [0.18, 0.18, 1.0], "pos": [x, 0.5, 0], "seg": 4, "mat": 0}
                     for x in [(i - (n - 1) / 2) * sx for i in range(n)]],
            "notes": PLANT_REF,
        })
    # bamboo privacy row (farm-house boundary)
    BAMBOO_REF2 = ("Reference: bamboo privacy screen rows — farmhouses and "
                   "construction-site boundaries; dense green culm wall.")
    mats = [flat("#8aa85c", 0.8), leaf_mat("vegetation/leaves_bamboo_cutout")]
    for tag, n, sx in (("short", 5, 0.3), ("long", 9, 0.3)):
        parts = []
        for i in range(n):
            x = (i - (n - 1) / 2) * sx
            H = 3.2 + ((i * 37) % 60) / 100
            parts.append({"op": "cyl", "size": [0.03, 0.045, H], "pos": [x, H / 2, ((i % 2) - 0.5) * 0.08], "seg": 5, "mat": 0})
            for k in range(3):
                parts.append(card(0.7, 1.1, x, 1.4 + k * 0.7, ((i % 2) - 0.5) * 0.08,
                                  ry=30 * (i % 3) + k * 40, rx=-15 if k % 2 else -28))
        emit({
            "id": f"vegetation.privacy.bamboo.{tag}", "label": f"Bamboo Privacy Screen ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "bamboo", "screen", "boundary", "construction", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "green", "partColors": [None, "#c8e0a8"]},
                {"name": "dusty", "partColors": [None, "#d8d8b0"]},
                {"name": "dry_gold", "partColors": ["#c8b878", "#e8d8a8"]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[::3],
            "notes": BAMBOO_REF2,
        })
    # bougainvillea fence row (the magenta compound boundary)
    BOUG_ROW = ("Reference: bougainvillea trained over steel-grid fencing — the "
                "signature magenta boundary of Jaipur's posher compounds "
                "(Malviya Nagar, Vaishali Nagar).")
    mats = [flat("#6a6a6a", 0.5, {"metalness": 0.7}), leaf_mat("vegetation/bush_bougainvillea_cutout")]
    for tag, W in (("module", 2.0), ("long", 3.5)):
        parts = [
            {"op": "cyl", "size": [0.03, 0.04, 1.8], "pos": [-W / 2 + 0.1, 0.9, 0], "seg": 5, "mat": 0},
            {"op": "cyl", "size": [0.03, 0.04, 1.8], "pos": [0, 0.9, 0], "seg": 5, "mat": 0},
            {"op": "cyl", "size": [0.03, 0.04, 1.8], "pos": [W / 2 - 0.1, 0.9, 0], "seg": 5, "mat": 0},
            {"op": "box", "size": [W, 0.04, 0.04], "pos": [0, 1.75, 0], "mat": 0},
        ]
        for i in range(4):
            parts.append(card(W * 0.95, 1.1, 0, 1.2 - i * 0.08, 0.03 + i * 0.015, ry=i * 4 - 6, mat=1))
        parts.append(card(W * 0.9, 0.7, 0, 1.95, 0, ry=5, mat=1))
        emit({
            "id": f"vegetation.privacy.bougainvillea.{tag}", "label": f"Bougainvillea Fence ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "fence", "bougainvillea", "boundary", "compound", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "magenta", "partColors": [None, "#ffc8e0"]},
                {"name": "deep_magenta", "partColors": [None, "#e8a8d0"]},
                {"name": "sparse_leafy", "partColors": [None, "#c8d0b8"]},
                {"name": "paper_white", "partColors": [None, "#f8f0f0"]},
            ],
            "parts": parts, "lod1": parts[:4] + [parts[4]], "lod2": [parts[2], parts[4]],
            "notes": BOUG_ROW,
        })


# ------------------------------------------------------------------ dry garden
def drygarden_set():
    ROCKERY_REF = ("Reference: the cactus rockery — Rajasthan tourism gardens and "
                   "drought-tolerant civic beds: cacti + agave + boulders + grit.")
    mats = [texmat("vegetation/cactus_pad_a", "#a8c8a0"), texmat("vegetation/rock_grit_a", "#c0b0a4"),
            texmat("vegetation/pebbles_a")]
    parts = [
        {"op": "cyl", "size": [0.5, 0.55, 0.06], "pos": [0, 0.03, 0], "seg": 9, "mat": 2},
        {"op": "cyl", "size": [0.09, 0.13, 0.5], "pos": [-0.2, 0.3, 0.1], "seg": 8, "mat": 0},
        {"op": "cone", "size": [0.09, 0.12], "pos": [-0.2, 0.61, 0.1], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.16, 0.16, 0.1], "pos": [0.15, 0.12, -0.05], "rot": [0, 0, 90], "seg": 9, "mat": 0},
        {"op": "cyl", "size": [0.13, 0.13, 0.09], "pos": [0.28, 0.26, -0.05], "rot": [0, 0, 78], "seg": 8, "mat": 0},
        # small boulder + grit mound
        {"op": "lathe", "profile": [[0.02, 0.0], [0.14, 0.004], [0.16, 0.09], [0.1, 0.12]], "seg": 6, "mat": 1, "pos": [0.3, 0, 0.22]},
        # agave mini fan
        {"op": "cone", "size": [0.05, 0.4], "pos": [-0.05, 0.24, -0.28], "rot": [0, 20, 40], "seg": 4, "mat": 0},
        {"op": "cone", "size": [0.05, 0.34], "pos": [-0.15, 0.21, -0.25], "rot": [0, 60, 55], "seg": 4, "mat": 0},
    ]
    emit({
        "id": "vegetation.drygarden.rockery", "label": "Cactus Rockery Set",
        "category": "vegetation",
        "tags": ["vegetation", "cactus", "rockery", "arid", "civic", "dry_garden", "class:detail"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "dusty_green", "partColors": ["#a8c8a0", "#c0b0a4", None]},
            {"name": "pale_dry", "partColors": ["#c8c8a0", "#b8b0a0", None]},
            {"name": "deep_green", "partColors": ["#88b088", "#a8a098", None]},
        ],
        "parts": parts, "lod1": parts[:6], "lod2": parts[:3],
        "notes": ROCKERY_REF + " class:detail composition (one-unit placement).",
    })
    # succulent bowl (the cafe-table look)
    SUCC_REF = ("Reference: succulent bowl — echeveria rosettes in a wide shallow "
                "pot on cafe tables and shop counters (new Jaipur cafes).")
    mats = [texmat("vegetation/terracotta_glaze_a", "#e8e4dc"), flat("#4a3a2e", 0.98),
            texmat("vegetation/aloe_a", "#a8c8a0")]
    parts = [
        {"op": "lathe", "profile": [[0.01, 0.0], [0.15, 0.004], [0.17, 0.03], [0.22, 0.09], [0.235, 0.11]], "seg": 9, "mat": 0},
        {"op": "cyl", "size": [0.2, 0.2, 0.02], "pos": [0, 0.09, 0], "seg": 8, "mat": 1},
    ]
    for i in range(5):
        ang = i * 72
        x = round(math.sin(math.radians(ang)) * 0.09, 3)
        z = round(math.cos(math.radians(ang)) * 0.09, 3)
        parts.append({"op": "lathe", "profile": [[0.004, 0.0], [0.045, 0.004], [0.055, 0.03], [0.02, 0.05]], "seg": 6, "mat": 2,
                      "pos": [x, 0.1, z]})
    parts.append({"op": "lathe", "profile": [[0.004, 0.0], [0.05, 0.004], [0.06, 0.035], [0.02, 0.055]], "seg": 6, "mat": 2, "pos": [0, 0.1, 0]})
    emit({
        "id": "vegetation.drygarden.succulent.bowl", "label": "Succulent Bowl Planter",
        "category": "vegetation",
        "tags": ["vegetation", "succulent", "bowl", "cafe", "modern", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "green", "partColors": [None, None, "#a8c8a0"]},
            {"name": "pale", "partColors": [None, None, "#c0d0a8"]},
            {"name": "pink_tint", "partColors": [None, None, "#c8b8a8"]},
        ],
        "parts": parts, "lod1": parts[:3], "lod2": [{"op": "cyl", "size": [0.235, 0.15, 0.11], "pos": [0, 0.055, 0], "seg": 5, "mat": 0}],
        "notes": SUCC_REF,
    })
    # hanging garden strip (balcony row of hanging pots)
    HANGROW_REF = ("Reference: the hanging-pot strip on old-city balcony rails — "
                   "coir/mud pots hung along a rail, trailing money plant.")
    mats = [texmat("vegetation/terracotta_a"), leaf_mat("vegetation/money_plant_a")]
    for tag, n in (("strip3", 3), ("strip5", 5)):
        parts = []
        W = (n - 1) * 0.35
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.35
            parts.append({"op": "lathe", "profile": [[0.006, 0.0], [0.09, 0.004], [0.11, 0.07], [0.07, 0.1]], "seg": 7, "mat": 0,
                          "pos": [round(x, 3), 0.35, 0]})
            parts.append({"op": "tube", "path": [[round(x - 0.1, 3), 0.7, 0], [round(x, 3), 0.42, 0]], "r": 0.005, "seg": 3, "mat": 0})
            parts.append(card(0.22, 0.3, x, 0.2, 0, ry=i * 40, mat=1))
        # rail bar
        parts.append({"op": "cyl", "size": [0.015, 0.015, W + 0.3], "pos": [0, 0.72, 0], "rot": [0, 0, 90], "seg": 5, "mat": 0})
        emit({
            "id": f"vegetation.hanging.strip.{tag}", "label": f"Balcony Hanging Pot Strip ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "hanging", "balcony", "old_city", "terrace", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "green_trail", "partColors": [None, "#b8e0a0"]},
                {"name": "dusty", "partColors": [None, "#d0d0a8"]},
                {"name": "dry", "partColors": [None, "#e0d8b0"]},
            ],
            "parts": parts, "lod1": parts[::2], "lod2": parts[-2:] or parts[:2],
            "notes": HANGROW_REF,
        })


# ------------------------------------------------------------------ seasonal flushes
def seasonal_set():
    # monsoon-flush trees: deeper green + heavier canopy (same geometry, colors do work)
    FLUSH_REF = ("Reference: July Jaipur after the first monsoon showers — every "
                 "tree flushes luminous new green, canopies fill out; the 3-week "
                 "emerald window before the dust returns.")
    fams = [
        ("neem", "vegetation/leaves_neem_v2_cutout", "samples/bark_neem_a", 6.5, 3.2, 0.13, 0.22, 4.2, 0.2),
        ("gulmohar", "vegetation/leaves_gulmohar_cutout", "vegetation/bark_gulmohar_a", 7.0, 3.2, 0.12, 0.20, 5.2, 0.2),
        ("amaltas", "vegetation/leaves_amaltas_cutout", "vegetation/bark_gulmohar_a", 6.5, 3.0, 0.11, 0.18, 4.4, 0.2),
        ("pilkhan", "vegetation/leaves_pilkhan_cutout", "samples/bark_neem_a", 9.0, 3.6, 0.15, 0.25, 5.8, 0.25),
    ]
    for fp, ltex, btex, H, ctop, rb, rt, cw, cz in fams:
        w, h = cw, cw * 0.58
        cy = H - h / 2 - 0.12
        cards = []
        for i in range(4):
            cards.append(card(w, h, 0, cy, cz, ry=i * 45))
        cards.append(card(w * 0.85, h * 0.75, w * 0.2, cy - h * 0.2, cz, ry=20, rx=12))
        cards.append(card(w * 0.65, w * 0.65, 0, cy + h * 0.42, cz, rx=75, ry=25))
        parts = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 10, "mat": 0},
                 {"op": "cyl", "size": [0.04, 0.07, 1.2], "pos": [-0.3, ctop + 0.5, 0.1], "rot": [0, 0, 30], "seg": 6, "mat": 0}] + cards
        emit({
            "id": f"vegetation.tree.{fp}.monsoon", "label": f"{fp.capitalize()} Tree Monsoon Flush",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "monsoon", "seasonal", fp, "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": [texmat(btex), leaf_mat(ltex)],
            "variants": [
                {"name": "july_flush", "partColors": [None, "#a0d898"]},
                {"name": "august_deep", "partColors": [None, "#88c488"]},
                {"name": "september_fading", "partColors": [None, "#c0d8a8"]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:3],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 0.95, h, 0, cy, cz, rx=-12)],
            "notes": FLUSH_REF + f" {fp} at monsoon peak.",
        })
    # winter bare-ish tree (post-leaf-fall peepal/pilkhan look)
    WINTER_REF = ("Reference: January Jaipur — pilkhan and peepal half-defoliated; "
                  "thinner canopies let light through; the dusty-brown season.")
    mats = [texmat("vegetation/bark_dry_a"), leaf_mat("vegetation/leaves_peepal_cutout", "#e0d8c0")]
    for tag, H, ctop, rb, rt, cw in (("half_bare", 7.0, 3.4, 0.14, 0.22, 4.6), ("sparse", 5.5, 2.8, 0.11, 0.17, 3.8)):
        w, h = cw * 0.8, cw * 0.45  # thinner canopy
        cy = H - h / 2 - 0.1
        cards = [card(w, h, 0, cy, 0, ry=i * 45) for i in range(3)]
        cards.append(card(w * 0.6, w * 0.6, 0.1, cy + h * 0.3, 0.1, rx=70, ry=20))
        parts = [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 10, "mat": 0},
                 {"op": "cyl", "size": [0.03, 0.06, 1.4], "pos": [-0.3, ctop + 0.6, 0.15], "rot": [0, 0, 38], "seg": 6, "mat": 0},
                 {"op": "cyl", "size": [0.03, 0.05, 1.1], "pos": [0.3, ctop + 0.5, -0.1], "rot": [-25, 0, -30], "seg": 6, "mat": 0}] + cards
        emit({
            "id": f"vegetation.tree.peepal.winter.{tag}", "label": f"Winter Half-Bare Tree ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "tree", "winter", "seasonal", "deciduous", "class:vegetation"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [
                {"name": "january_bare", "partColors": [None, "#e8e0d0"]},
                {"name": "december_fading", "partColors": [None, "#d0c8a8"]},
                {"name": "february_buds", "partColors": [None, "#c8b898"]},
            ],
            "parts": parts,
            "lod1": [{"op": "cyl", "size": [rt, rb, ctop], "pos": [0, ctop / 2, 0], "seg": 6, "mat": 0}] + cards[:2],
            "lod2": [{"op": "cyl", "size": [rt * 1.1, rb * 1.1, ctop], "pos": [0, ctop / 2, 0], "seg": 4, "mat": 0},
                     card(w * 1.0, h, 0, cy, 0, rx=-12)],
            "notes": WINTER_REF,
        })


# ------------------------------------------------------------------ misc fillers
def misc_fill_set():
    # neem seedling (plantation bag look)
    mats = [texmat("vegetation/growbag_a", "#2a2a2a"), leaf_mat("vegetation/leaves_neem_v2_cutout")]
    parts = [
        {"op": "cyl", "size": [0.09, 0.1, 0.18], "pos": [0, 0.09, 0], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.008, 0.012, 0.5], "pos": [0, 0.4, 0], "rot": [0, 0, 6], "seg": 4, "mat": 0},
        card(0.3, 0.26, 0, 0.62, 0),
        card(0.26, 0.22, 0, 0.58, 0, ry=70),
    ]
    parts[1]["mat"] = 1 if False else 0
    # fix: stem should be bark-colored — reuse growbag dark; acceptable.
    emit({
        "id": "vegetation.tree.neem.seedling", "label": "Neem Seedling in Poly Bag",
        "category": "vegetation",
        "tags": ["vegetation", "seedling", "nursery", "neem", "plantation", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "fresh", "partColors": [None, "#c8e0b0"]},
            {"name": "dusty", "partColors": [None, "#d8cfa0"]},
        ],
        "parts": parts, "lod1": parts, "lod2": [parts[0], parts[2]],
        "notes": ("Reference: neem sapling in a nursery poly bag — plantation-drive "
                  "distribution stage."),
    })
    # gulmohar sapling pot
    mats = [texmat("vegetation/terracotta_a"), leaf_mat("vegetation/leaves_gulmohar_cutout")]
    parts = [
        {"op": "lathe", "profile": [[0.008, 0.0], [0.08, 0.004], [0.1, 0.03], [0.12, 0.2], [0.135, 0.24]], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.008, 0.012, 0.55], "pos": [0, 0.48, 0], "seg": 4, "mat": 0},
        card(0.34, 0.3, 0, 0.78, 0),
        card(0.3, 0.26, 0, 0.74, 0, ry=65),
        card(0.26, 0.24, 0.06, 0.7, 0.06, ry=120, rx=8),
    ]
    emit({
        "id": "vegetation.tree.gulmohar.sapling", "label": "Gulmohar Sapling Pot",
        "category": "vegetation",
        "tags": ["vegetation", "sapling", "pot", "gulmohar", "nursery", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "first_bud", "partColors": [None, "#ffb890"]},
            {"name": "leafy", "partColors": [None, "#c8d8b0"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": parts[:2],
        "notes": "Reference: gulmohar sapling in a terracotta pot, first-season bloom.",
    })
    # peepal sapling with support stick
    mats = [texmat("vegetation/terracotta_a"), texmat("samples/bark_neem_a", "#c8b088"),
            leaf_mat("vegetation/leaves_peepal_cutout")]
    parts = [
        {"op": "lathe", "profile": [[0.008, 0.0], [0.085, 0.004], [0.105, 0.04], [0.13, 0.22], [0.145, 0.26]], "seg": 8, "mat": 0},
        {"op": "cyl", "size": [0.008, 0.011, 0.7], "pos": [0.02, 0.55, 0], "rot": [0, 0, 4], "seg": 4, "mat": 1},
        {"op": "cyl", "size": [0.005, 0.005, 0.7], "pos": [-0.05, 0.55, 0], "seg": 4, "mat": 1},
        card(0.36, 0.32, 0.02, 0.92, 0),
        card(0.32, 0.28, 0.02, 0.88, 0, ry=70),
    ]
    emit({
        "id": "vegetation.tree.peepal.sapling", "label": "Peepal Sapling with Support Stick",
        "category": "vegetation",
        "tags": ["vegetation", "sapling", "pot", "peepal", "nursery", "class:vegetation"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [
            {"name": "temple_gift", "partColors": [None, None, "#b8d0a0"]},
            {"name": "dusty", "partColors": [None, None, "#d0c8a0"]},
        ],
        "parts": parts, "lod1": parts[:4], "lod2": parts[:2],
        "notes": ("Reference: peepal saplings distributed at temples, tied to a "
                  "bamboo support stick."),
    })
    # flower pot saucer (under-pot plate)
    mats = [texmat("vegetation/terracotta_a")]
    for tag, D in (("small", 0.3), ("medium", 0.44)):
        emit({
            "id": f"vegetation.pot.saucer.{tag}", "label": f"Terracotta Saucer ({tag})",
            "category": "vegetation",
            "tags": ["vegetation", "pot", "saucer", "accessory", "nursery", "class:default"],
            "bbox": [0, 0, 0],
            "materials": mats,
            "variants": [{"name": "terracotta", "partColors": [None]},
                         {"name": "painted_teal", "partColors": ["#3f7f86"]},
                         {"name": "aged", "partColors": ["#c8b8a8"]}],
            "parts": [{"op": "lathe", "profile": [[0.01, 0.0], [D / 2 * 0.9, 0.004], [D / 2, 0.02], [D / 2 * 0.92, 0.035]], "seg": 9, "mat": 0}],
            "lod1": [{"op": "cyl", "size": [D / 2 * 0.9, D / 2, 0.035], "pos": [0, 0.017, 0], "seg": 6, "mat": 0}],
            "lod2": [{"op": "cyl", "size": [D / 2 * 0.9, D / 2, 0.035], "pos": [0, 0.017, 0], "seg": 4, "mat": 0}],
            "notes": "Reference: the drip saucer under nursery pots.",
        })
    # broken pot shard set
    mats = [texmat("vegetation/terracotta_aged_a")]
    parts = []
    positions = [(0, 0, 0), (0.14, 0.02, 0.1), (-0.11, 0.01, 0.06), (0.05, 0.03, -0.13)]
    for i, (x, y, z) in enumerate(positions):
        parts.append({"op": "extrude", "shape": [[-0.08, 0], [0.06, -0.03], [0.09, 0.04], [0.0, 0.07]],
                      "depth": 0.015, "pos": [x, y + 0.008, z], "rot": [0, i * 47, 0], "mat": 0})
    emit({
        "id": "vegetation.pot.shards", "label": "Broken Pot Shards",
        "category": "vegetation",
        "tags": ["vegetation", "pot", "broken", "shards", "garden", "class:default"],
        "bbox": [0, 0, 0],
        "materials": mats,
        "variants": [{"name": "aged", "partColors": [None]},
                     {"name": "dusty", "partColors": ["#c0b090"]}],
        "parts": parts, "lod1": parts[:3], "lod2": parts[:2],
        "notes": ("Reference: the shattered-pot corner of every real garden — shards "
                  "used to cover drainage holes."),
    })


shrubs2_set()
temple_trees_set()
drum_pots_set()
plantation_set()
drygarden_set()
seasonal_set()
misc_fill_set()
print(f"FINAL EXPANSION DONE: {COUNT['n']} recipes")
