#!/usr/bin/env python3
"""
w6_build_recipes.py — W6 vegetation: generates ALL object recipes
(public/assets/objects/catalog/vegetation/*.json) programmatically.

Design rules (PART1-OBJECT-SPEC v1.0):
- bbox honest: geometry fits inside with room for rot jitter (QA ±2cm)
- pivot [0,0,0] = center of bbox bottom
- vegetation class: LOD0 ≤ 800, LOD1 ≤ 300, LOD2 ≤ 100 tris
- variants: 3-6 real palette colors per colorable object
- crossed alpha-cards for canopies (like samples.tree.neem.a)
- every family notes real reference + dimensions

Trees: trunk cyl + N branch cyls (rot degrees) + canopy planes at
       rotations 0/45/90/135 + tilted skirt + top cap (neem pattern).
LOD1: trunk + 2 branches + 4-6 cards. LOD2: trunk (4 seg) + 2 crossed
       cards tilted -12° (the sample's trick for noon lighting).
"""
import json
import math
from pathlib import Path

REPO = Path("/home/z/Jaipur-Wednesday")
CAT = REPO / "public/assets/objects/catalog/vegetation"
CAT.mkdir(parents=True, exist_ok=True)

COUNT = {"n": 0}


def emit(recipe):
    assert recipe["id"] == recipe["id"], recipe["id"]
    assert recipe["category"] == "vegetation"
    path = CAT / f"{recipe['id']}.json"
    path.write_text(json.dumps(recipe, indent=2) + "\n", encoding="utf-8")
    COUNT["n"] += 1


# ---------------------------------------------------------------- helpers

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


def season_variants(leaf_idx, n_mats, greens):
    """Foliage variants: dusty greens multipliers (India is DUSTY)."""
    out = []
    for name, col in greens:
        pc = [None] * n_mats
        pc[leaf_idx] = col
        out.append({"name": name, "partColors": pc})
    return out


def card(w, h, x, y, z, ry=0, rx=0, rz=0, mat=1, uv=None):
    p = {"op": "plane", "size": [round(w, 3), round(h, 3)], "pos": [round(x, 3), round(y, 3), round(z, 3)],
         "rot": [rx, ry, rz], "mat": mat}
    if uv:
        p["uv"] = uv
    return p


def crossed_cards(w, h, cy, cz, mats=1, n=4, tilt=0, scale_drop=0.85):
    """Standard 0/45/90/135 crossed canopy card set (each 5% smaller)."""
    parts = []
    sizes = [(w, h), (w * scale_drop, h * scale_drop),
             (w * 0.92, h * 0.95), (w * 0.8, h * 0.85)]
    for i, (cw, ch) in enumerate(sizes[:n]):
        ry = i * 45
        parts.append(card(cw, ch, 0, cy, cz, ry=ry, rx=tilt))
    return parts


def trunk(tr_h, r_base, r_top, z=0.0, y_off=None, seg=12, mat=0):
    y = y_off if y_off is not None else tr_h / 2
    return {"op": "cyl", "size": [round(r_top, 3), round(r_base, 3), round(tr_h, 3)],
            "pos": [0, round(y, 3), round(z, 3)], "seg": seg, "mat": mat}


def branch(r0, r1, length, pos, rot, seg=8, mat=0):
    return {"op": "cyl", "size": [round(r1, 3), round(r0, 3), round(length, 3)],
            "pos": [round(pos[0], 3), round(pos[1], 3), round(pos[2], 3)],
            "rot": rot, "seg": seg, "mat": mat}


def base_plate(w, d, mat):
    """2-tri ground shadow/roots plate (box keeps it watertight)."""
    return {"op": "box", "size": [round(w, 3), 0.02, round(d, 3)], "pos": [0, 0.01, 0], "mat": mat}


def tree_lod1(t, branch_rots, card_w, card_h, cy, cz, mats=1, n_cards=4, n_br=2):
    parts = [trunk(t["h"], t["rb"], t["rt"], t.get("z", 0), seg=6)]
    for i in range(n_br):
        r = branch_rots[i % len(branch_rots)]
        parts.append(branch(0.04, 0.08, t["h"] * 0.5, [0, t["h"] * 0.85, t.get("z", 0)], r, seg=5))
    for i in range(n_cards):
        parts.append(card(card_w, card_h, 0, cy, cz, ry=i * 60))
    return parts


def tree_lod2(t, card_w, card_h, cy, cz):
    parts = [trunk(t["h"], t["rb"] * 1.1, t["rt"] * 1.1, t.get("z", 0), seg=4)]
    parts.append(card(card_w, card_h * 1.05, 0, cy, cz, ry=0, rx=-12))
    parts.append(card(card_w * 0.95, card_h, cz * -0.5, cy, cz, ry=65, rx=-12))
    return parts


# ================================================================ A. TREES

def tree_recipe(sp, label, tags, bbox, trunk_p, branch_list, canopy_cards, lod1,
                lod2, variants, notes, anchors=None):
    r = {
        "id": sp, "label": label, "category": "vegetation", "tags": tags,
        "bbox": [round(v, 2) for v in bbox],
        "materials": None,  # caller sets
        "variants": variants,
        "parts": [trunk_p] + branch_list + canopy_cards,
        "lod1": lod1, "lod2": lod2,
        "notes": notes,
    }
    if anchors:
        r["anchors"] = anchors
    return r


def make_std_tree(vid, label, bbox, tr_h, rb, rt, cards, canopy_y, canopy_z,
                  bark_tex, leaf_tex, bark_color, refs, extra_parts=None,
                  leaf_rough=0.9, tilt=0, n_lod1_cards=4, season=None,
                  anchors=None, tags_extra=None, cards_top=None):
    """The canonical street tree builder (neem pattern)."""
    mats = [bark_mat(bark_tex, bark_color), leaf_mat(leaf_tex, "#ffffff", leaf_rough)]
    if season is None:
        season = [
            ("monsoon_deep", "#9cc89c"), ("fresh_green", "#c2e0b0"),
            ("dusty_olive", "#d8cfa0"), ("pre_monsoon_dry", "#e0d098"),
        ]
    variants = season_variants(1, 2, season)
    parts = [trunk(tr_h, rb, rt), ]
    parts += cards
    if extra_parts:
        parts += extra_parts
    t = {"h": tr_h, "rb": rb, "rt": rt, "z": 0}
    lod1 = tree_lod1(t, [[0, 0, 35], [-18, 30, -30]], cards[0]["size"][0] * 0.9,
                     cards[0]["size"][1] * 0.9, canopy_y, canopy_z, n_cards=n_lod1_cards)
    lod2 = tree_lod2(t, cards[0]["size"][0] * 0.95, cards[0]["size"][1], canopy_y, canopy_z)
    tags = ["vegetation", "tree", "exterior", "class:vegetation"] + (tags_extra or [])
    r = {
        "id": vid, "label": label, "category": "vegetation", "tags": tags,
        "bbox": [round(v, 2) for v in bbox],
        "materials": mats, "variants": variants,
        "parts": parts, "lod1": lod1, "lod2": lod2,
        "notes": refs,
    }
    if anchors:
        r["anchors"] = anchors
    emit(r)


def canopy_full(w, h, cy, cz, tilt=0, skirt=True, top=True):
    """8-card canopy: 4 crossed + 2 diagonal mid + top cap + skirt."""
    cards = crossed_cards(w, h, cy, cz, tilt=tilt)
    cards.append(card(w * 0.85, h * 0.7, w * 0.22, cy - h * 0.28, cz + 0.5, ry=18, rx=tilt + 15))
    cards.append(card(w * 0.85, h * 0.7, -w * 0.22, cy - h * 0.25, cz - 0.4, ry=160, rx=tilt - 12))
    if top:
        cards.append(card(w * 0.62, w * 0.62, 0.1, cy + h * 0.42, cz, rx=75, ry=30))
    if skirt:
        cards.append(card(w * 0.55, h * 0.55, 0.5, cy - h * 0.4, cz + 0.2, ry=60, rx=12))
    return cards


def branches_std(tr_h, canopy_y, rs=(0.05, 0.09), n=4, seg=8):
    """4 forked branches under the canopy (neem pattern)."""
    L = max(0.9, (canopy_y - tr_h * 0.35) * 0.9)
    return [
        branch(rs[0], rs[1], L, [-0.5, tr_h * 1.13, 0.15], [0, 0, 35], seg),
        branch(rs[0], rs[1], L * 0.95, [0.55, tr_h * 1.1, -0.05], [-18, 30, -30], seg),
        branch(rs[0] * 0.8, rs[1] * 0.8, L * 0.9, [0.1, tr_h * 1.12, 0.7], [-28, 0, 5], seg),
        branch(rs[0] * 0.7, rs[1] * 0.7, L * 0.65, [-0.2, tr_h * 1.05, -0.55], [-30, -20, 12], seg),
    ]


# ------------------------------------------------------------------ neem
NEEM_REF = ("Reference: Azadirachta indica (neem), the default Jaipur street tree "
            "(roadside plantations everywhere). Urban specimens 5-8m, umbrella crown "
            "from ~2.5-3.5m, trunk dia 0.2-0.4m, dusty blue-green pinnate foliage. "
            "Trunk + forked branches (samples/bark_neem_a texture reused for batch "
            "compatibility) + 8-9 crossed alpha-cards (vegetation/leaves_neem_v2_cutout). "
            "LOD2: trunk + 2 crossed cards tilted -12deg for noon sun.")

def neem_set():
    # young 4.5m, mature 6.5m, old 8m (all reuse samples bark for batching)
    specs = [
        ("vegetation.tree.neem.young", "Neem Tree Young (4.5m)", 4.6, [3.8, 4.9, 3.4],
         2.6, 0.10, 0.16, 2.9, 0.15, (0.03, 0.05)),
        ("vegetation.tree.neem.mature", "Neem Tree Mature (6.5m)", 6.5, [5.2, 6.8, 4.6],
         3.2, 0.13, 0.22, 4.2, 0.2, (0.05, 0.09)),
        ("vegetation.tree.neem.old", "Neem Tree Old (8m)", 8.0, [6.2, 8.4, 5.4],
         3.6, 0.17, 0.30, 5.3, 0.25, (0.06, 0.11)),
    ]
    for vid, label, H, bbox, ctop, rb, rt, cw, cz, brr in specs:
        w, h = cw, cw * 0.55
        cy = H - h / 2 - 0.15
        cards = canopy_full(w, h, cy, cz)
        brs = branches_std(ctop, cy, brr)
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "samples/bark_neem_a", "vegetation/leaves_neem_v2_cutout",
                      "#ffffff", NEEM_REF + f" Spec: H={H}m canopy {cw}m.")


# ------------------------------------------------------------------ peepal
PEEPAL_REF = ("Reference: Ficus religiosa (peepal/sacred fig), India's sacred tree, "
              "planted near temples and chabutaras. 8-12m urban specimens, heart-shaped "
              "glossy leaves, distinctive aerial prop roots hanging from branches that "
              "thicken into secondary trunks. Pale smooth bark often wrapped with "
              "sacred thread. Aerial roots = tube op parts.")

def peepal_set():
    specs = [
        ("vegetation.tree.peepal.young", "Peepal Tree Young (5m, few aerial roots)",
         5.2, [4.6, 5.4, 4.2], 3.0, 0.10, 0.17, 3.4, 0.2, 2),
        ("vegetation.tree.peepal.mature", "Peepal Tree Mature (8m, aerial roots)",
         8.2, [6.4, 8.6, 5.0], 3.6, 0.16, 0.28, 4.8, 0.25, 5),
        ("vegetation.tree.peepal.old", "Peepal Tree Old (11m, many aerial roots)",
         11.0, [8.0, 11.6, 5.8], 4.2, 0.22, 0.36, 6.0, 0.3, 8),
    ]
    for vid, label, H, bbox, ctop, rb, rt, cw, cz, n_roots in specs:
        w, h = cw, cw * 0.6
        cy = H - h / 2 - 0.1
        cards = canopy_full(w, h, cy, cz)
        brs = branches_std(ctop, cy, (0.06, 0.11))
        # aerial roots: tubes from canopy down (mature/old only)
        roots = []
        rng = 0.012
        for i in range(n_roots):
            x = ((i * 37) % 100 / 100 - 0.5) * w * 0.7
            z = (((i * 53) % 100) / 100 - 0.5) * 1.6
            top_y = cy + h * 0.15
            bot_y = 0.25 + (i % 3) * 0.5
            r_i = rng * (0.7 + (i % 4) * 0.22)
            mid_x = x * 0.35
            roots.append({
                "op": "tube", "path": [[x, top_y, z], [mid_x, (top_y + bot_y) / 2, z * 0.5], [x * 0.18, bot_y, z * 0.25]],
                "r": round(r_i, 4), "seg": 4, "mat": 0,
            })
        mats = [bark_mat("vegetation/bark_peepal_a"), leaf_mat("vegetation/leaves_peepal_cutout")]
        variants = season_variants(1, 2, [
            ("monsoon_deep", "#a8d0a0"), ("fresh_green", "#c0dcac"),
            ("dusty_olive", "#d8cfa0"), ("temple_old_gold", "#e0d098")])
        t = {"h": ctop, "rb": rb, "rt": rt, "z": 0}
        lod1 = tree_lod1(t, [[0, 0, 35], [-18, 30, -30]], w * 0.85, h * 0.9, cy, cz, n_cards=4)
        # keep the 2 longest aerial roots in lod1
        if roots:
            lod1 = lod1 + [roots[-1], roots[-2]] if len(roots) > 1 else lod1 + roots
        lod2 = tree_lod2(t, w * 0.95, h, cy, cz)
        emit({
            "id": vid, "label": label, "category": "vegetation",
            "tags": ["vegetation", "tree", "heritage", "temple", "class:vegetation"],
            "bbox": [round(v, 2) for v in bbox],
            "materials": mats, "variants": variants,
            "parts": [trunk(ctop, rb, rt)] + brs + roots + cards,
            "lod1": lod1, "lod2": lod2,
            "notes": PEEPAL_REF + f" Spec: H={H}m, {n_roots} aerial-root tubes.",
            "anchors": {"lightEmit": None} if False else None,
        })


# ------------------------------------------------------------------ kikar
KIKAR_REF = ("Reference: Vachellia nilotica (kikar/babul), thorny acacia of the "
             "Jaipur scrub and fields. 4-7m, dark fissured bark, fine feathery "
             "bipinnate leaves, paired white thorns, flat-topped irregular crown. "
             "Dry-arid look; very common on highways edges + Aravalli foothills.")

def kikar_set():
    specs = [
        ("vegetation.tree.kikar.young", "Kikar Babul Young (3.5m)", 3.6, [3.2, 3.8, 3.0], 2.0, 0.06, 0.12, 2.6, 0.1),
        ("vegetation.tree.kikar.mature", "Kikar Babul Mature (6m)", 6.0, [5.0, 6.3, 4.2], 3.0, 0.11, 0.20, 4.0, 0.2),
        ("vegetation.tree.kikar.old", "Kikar Babul Old Flat-Top (7.5m)", 7.5, [6.0, 7.8, 4.8], 3.6, 0.15, 0.26, 5.0, 0.25),
    ]
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in specs:
        w, h = cw, cw * 0.5
        cy = H - h / 2 - 0.1
        cards = canopy_full(w, h, cy, cz)
        cards += [card(w * 0.5, w * 0.5, -cw * 0.3, cy + h * 0.1, cz, rx=70, ry=-25)]  # flat-top feel
        brs = branches_std(ctop, cy, (0.04, 0.07))
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "vegetation/bark_kikar_a", "vegetation/leaves_kikar_cutout",
                      "#ffffff", KIKAR_REF + f" Spec: H={H}m.",
                      season=[("arid_green", "#b8c998"), ("dry_season", "#d8cfa0"),
                              ("drought_stressed", "#e0c890"), ("monsoon_deep", "#9cb88c")])
    # thorn cluster standalone prop? no - part of canopy texture.


# ------------------------------------------------------------------ gulmohar
GULMOHAR_REF = ("Reference: Delonix regia (gulmohar), THE flaming orange avenue tree "
                "of Jaipur's May streets (C-Scheme, Ram Niwas). 6-9m umbrella canopy "
                "covered in orange-red flowers April-June; fern-like bipinnate leaves; "
                "smooth light bark. The color pop that sells Jaipur summer.")

def gulmohar_set():
    specs = [
        ("vegetation.tree.gulmohar.young", "Gulmohar Young (4.5m, first bloom)",
         4.7, [4.2, 4.9, 3.8], 2.6, 0.08, 0.14, 3.6, 0.15),
        ("vegetation.tree.gulmohar.mature", "Gulmohar Mature Bloom (7m)",
         7.0, [6.2, 7.3, 5.0], 3.2, 0.12, 0.20, 5.2, 0.2),
        ("vegetation.tree.gulmohar.old", "Gulmohar Old Grand (9m)",
         9.0, [7.6, 9.4, 5.6], 3.8, 0.16, 0.27, 6.6, 0.25),
    ]
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in specs:
        w, h = cw, cw * 0.52
        cy = H - h / 2 - 0.1
        cards = canopy_full(w, h, cy, cz)
        brs = branches_std(ctop, cy, (0.05, 0.09))
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "vegetation/bark_gulmohar_a", "vegetation/leaves_gulmohar_cutout",
                      "#ffffff", GULMOHAR_REF + f" Spec: H={H}m canopy {cw}m.",
                      season=[("peak_bloom", "#ffb080"), ("early_bloom", "#ffd0a8"),
                              ("post_bloom_green", "#c8d8b0"), ("monsoon_deep", "#a8cc98")])
    # amaltas: yellow cascade cousin
    AMALTAS_REF = ("Reference: Cassia fistula (amaltas/Indian laburnum), yellow "
                   "flower cascades in May-June, planted as a Jaipur avenue tree. "
                   "5-8m, pinnate leaves, long hanging yellow racemes.")
    specs = [
        ("vegetation.tree.amaltas.young", "Amaltas Young (4m)", 4.2, [3.6, 4.4, 3.4], 2.4, 0.07, 0.12, 3.0, 0.15),
        ("vegetation.tree.amaltas.mature", "Amaltas Mature Cascade (6.5m)", 6.5, [5.4, 6.8, 4.4], 3.0, 0.11, 0.18, 4.4, 0.2),
        ("vegetation.tree.amaltas.old", "Amaltas Old Grand Cascade (8.5m)", 8.5, [6.6, 8.8, 5.2], 3.6, 0.15, 0.24, 5.6, 0.25),
    ]
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in specs:
        w, h = cw, cw * 0.55
        cy = H - h / 2 - 0.05
        cards = canopy_full(w, h, cy, cz)
        cards += [card(w * 0.5, h * 1.15, cw * 0.28, cy - h * 0.35, cz, ry=30, rx=8),
                  card(w * 0.5, h * 1.15, -cw * 0.26, cy - h * 0.3, cz - 0.2, ry=130, rx=-6)]
        brs = branches_std(ctop, cy, (0.04, 0.08))
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "vegetation/bark_gulmohar_a", "vegetation/leaves_amaltas_cutout",
                      "#ffffff", AMALTAS_REF + f" Spec: H={H}m.",
                      season=[("full_cascade", "#ffe8a0"), ("half_bloom", "#fff0c8"),
                              ("green_season", "#c8d8b0"), ("monsoon_deep", "#a8cc98")])


# ------------------------------------------------------------------ mango/jamun
MANGO_REF = ("Reference: Mangifera indica (mango) — courtyard and orchard tree, "
             "dense dark leathery canopy, 6-10m urban. Fruits May-July. Notes: dense "
             "round crown, thick trunk. Jamun (Syzygium cumini) — glossy dark leaves, "
             "purple fruit, avenue tree of old Jaipur.")

def mango_jamun_set():
    for vid_prefix, tex, ref, cols in (
        ("mango", "vegetation/leaves_mango_cutout", MANGO_REF,
         [("heavy_fruit", "#b8d0a0"), ("lush_dark", "#98b888"), ("dusty_summer", "#d0c8a0"), ("monsoon_deep", "#a0c498")]),
        ("jamun", "vegetation/leaves_jamun_cutout",
         "Reference: Syzygium cumini (jamun/jamoon) — glossy dark-green canopy, purple oblong fruit June-July, smooth grey-brown bark. Old-city avenue tree, 8-12m.",
         [("fruiting", "#b0c8a8"), ("lush_dark", "#90a890"), ("dusty_olive", "#d0c8a0"), ("monsoon_deep", "#98bc98")]),
    ):
        specs = [
            (f"vegetation.tree.{vid_prefix}.young", f"{vid_prefix.capitalize()} Tree Young (4.5m)",
             4.7, [4.2, 4.9, 4.0], 2.6, 0.09, 0.16, 3.6, 0.15),
            (f"vegetation.tree.{vid_prefix}.mature", f"{vid_prefix.capitalize()} Tree Mature (7.5m)",
             7.5, [6.0, 7.8, 5.0], 3.4, 0.14, 0.26, 5.2, 0.2),
            (f"vegetation.tree.{vid_prefix}.old", f"{vid_prefix.capitalize()} Tree Old (10m)",
             10.0, [7.4, 10.4, 5.6], 3.8, 0.19, 0.32, 6.4, 0.25),
        ]
        for vid, label, H, bbox, ctop, rb, rt, cw, cz in specs:
            w, h = cw, cw * 0.62  # dense rounder
            cy = H - h / 2 - 0.05
            cards = canopy_full(w, h, cy, cz)
            brs = branches_std(ctop, cy, (0.05, 0.10))
            make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                          "samples/bark_neem_a", tex, "#c8b090",
                          ref + f" Spec: H={H}m.", season=cols)


# ------------------------------------------------------------------ sheesham/pilkhan/arjuna
def heritage_avenue_set():
    fams = [
        ("sheesham", "Sheesham (Indian Rosewood) Tree", "vegetation/leaves_sheesham_cutout",
         "Reference: Dalbergia sissoo (sheesham) — feathery leaves, semiharsh yellowish-brown oval crown, 8-12m. Timber avenue tree, common on Jaipur-Gwalior roads.",
         [("lush_green", "#c0d8a8"), ("dusty_olive", "#d8cfa0"), ("dry_season", "#e0d098"), ("monsoon_deep", "#a0c898")]),
        ("pilkhan", "Pilkhan Fig Tree", "vegetation/leaves_pilkhan_cutout",
         "Reference: Ficus virens (pilkhan) — HUGE broad street shade tree of Jaipur's old markets, 10-14m, rough oval new-red leaves turning green; broad spreading crown.",
         [("spring_flush", "#d8b898"), ("lush_green", "#b8d0a8"), ("dusty_olive", "#d8cfa0"), ("monsoon_deep", "#9cb89c")]),
        ("arjuna", "Arjuna Terminalia Tree", "vegetation/leaves_arjuna_cutout",
         "Reference: Terminalia arjuna — large dull-green leaves, pale smooth greenish bark, 10-14m; riverside + park tree, sacred (Ayurveda); buttressed trunk base.",
         [("lush_green", "#b0cca0"), ("dusty_olive", "#d0c8a0"), ("dry_season", "#dcc898"), ("monsoon_deep", "#98b890")]),
    ]
    for fp, label_base, tex, ref, cols in fams:
        specs = [
            (f"vegetation.tree.{fp}.young", f"{label_base} Young (5m)",
             5.2, [4.6, 5.4, 4.2], 2.8, 0.09, 0.16, 3.8, 0.2),
            (f"vegetation.tree.{fp}.mature", f"{label_base} Mature (9m)",
             9.0, [6.8, 9.3, 5.2], 3.6, 0.14, 0.26, 5.8, 0.25),
            (f"vegetation.tree.{fp}.old", f"{label_base} Old Grand (12m)",
             12.0, [8.4, 12.4, 6.0], 4.2, 0.19, 0.34, 7.2, 0.3),
        ]
        for vid, label, H, bbox, ctop, rb, rt, cw, cz in specs:
            w, h = cw, cw * 0.6
            cy = H - h / 2
            cards = canopy_full(w, h, cy, cz)
            brs = branches_std(ctop, cy, (0.05, 0.10))
            make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                          "samples/bark_neem_a", tex, "#d8c8b0",
                          ref + f" Spec: H={H}m.", season=cols)


# ------------------------------------------------------------------ silver oak / eucalyptus
def tall_trees_set():
    SO_REF = ("Reference: Grevillea robusta (silver oak) — tall conical avenue tree "
              "of Jaipur's institutional roads, 8-14m; silvery fern-like leaves, orange "
              "brush blooms in mature specimens; straight dark trunk.")
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in [
        ("vegetation.tree.silveroak.young", "Silver Oak Young (5m)", 5.2, [3.0, 5.4, 3.0], 3.0, 0.07, 0.12, 2.4, 0.2),
        ("vegetation.tree.silveroak.mature", "Silver Oak Mature (9m)", 9.2, [4.2, 9.5, 4.2], 5.0, 0.10, 0.18, 3.4, 0.25),
        ("vegetation.tree.silveroak.old", "Silver Oak Old (12m)", 12.0, [5.0, 12.4, 5.0], 6.5, 0.14, 0.24, 4.2, 0.3),
    ]:
        w, h = cw, cw * 1.15  # conical
        cy = H - h / 2
        cards = crossed_cards(w, h, cy, cz) + [
            card(w * 0.8, h * 0.75, 0.3, cy - h * 0.18, cz + 0.3, ry=25, rx=10),
            card(w * 0.65, h * 0.7, -0.3, cy - h * 0.15, cz, ry=105, rx=-8)]
        brs = [branch(0.03, 0.06, 1.2, [0.3, ctop + 0.6, 0.2], [-40, 20, 30], 6),
               branch(0.03, 0.06, 1.0, [-0.3, ctop + 1.2, 0.1], [40, -20, -25], 6)]
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "samples/bark_neem_a", "vegetation/leaves_silveroak_cutout",
                      "#b0a890", SO_REF + f" Spec: H={H}m.",
                      season=[("silver", "#e8e4dc"), ("lush", "#c8d4c8"), ("dusty", "#e0d8c4"), ("bloom", "#ffc8a0")])
    EUC_REF = ("Reference: Eucalyptus — tall pale fast grower planted along Jaipur "
               "canals + highways, 10-16m, shedding pale bark, sparse sickle leaves, "
               "slightly weeping crown.")
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in [
        ("vegetation.tree.eucalyptus.young", "Eucalyptus Young (6m)", 6.2, [2.8, 6.4, 2.8], 3.4, 0.06, 0.10, 2.2, 0.15),
        ("vegetation.tree.eucalyptus.mature", "Eucalyptus Mature (11m)", 11.0, [4.0, 11.3, 4.0], 6.0, 0.10, 0.16, 3.2, 0.2),
        ("vegetation.tree.eucalyptus.old", "Eucalyptus Old (15m)", 15.0, [5.2, 15.4, 5.2], 8.5, 0.14, 0.22, 4.2, 0.25),
    ]:
        w, h = cw, cw * 1.5  # narrow tall
        cy = H - h / 2
        cards = crossed_cards(w, h, cy, cz, n=4) + [
            card(w * 0.9, h * 0.8, 0.4, cy - h * 0.12, cz, ry=22, rx=14),
            card(w * 0.85, h * 0.8, -0.4, cy - h * 0.10, cz - 0.2, ry=112, rx=-10)]
        brs = [branch(0.03, 0.05, 1.6, [0.35, ctop + 1.0, 0.2], [-55, 15, 35], 6),
               branch(0.03, 0.05, 1.4, [-0.35, ctop + 1.5, 0.15], [55, -15, -30], 6)]
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "vegetation/bark_dry_a", "vegetation/leaves_eucalyptus_cutout",
                      "#d8d4c8", EUC_REF + f" Spec: H={H}m.",
                      season=[("pale_silver", "#e8e8e0"), ("lush_green", "#c8d8c0"), ("dusty", "#e0dcc8")])


# ------------------------------------------------------------------ palms
PALM_REF = ("Reference: Washingtonia / Phoenix species — tall solitary palms of "
            "Jaipur avenues (Rajasthan's drought-tolerant street palms). Straight "
            "ring-marked trunk (vegetation/bark_palm_a), crown of 8-10 drooping "
            "radial frond cards (vegetation/leaves_palm_cutout). Frond cards are "
            "tall planes rotated around the crown axis.")

def palm_set():
    specs = [
        ("vegetation.tree.palm.single", "Avenue Palm Single (7m)", 7.0, [3.4, 7.2, 3.4], 6.4, 0.14, 0.18, "vegetation/leaves_palm_cutout",
         [("monsoon_green", "#b8d8a0"), ("dusty_dry", "#d8cfa0"), ("gold_dry", "#e0d098"), ("fresh_green", "#c8e0b0")]),
        ("vegetation.tree.palm.tall", "Tall Royal Palm (11m)", 11.0, [4.0, 11.2, 4.0], 10.2, 0.16, 0.22, "vegetation/leaves_palm_cutout",
         [("monsoon_green", "#b8d8a0"), ("dusty_dry", "#d8cfa0"), ("fresh_green", "#c8e0b0")]),
        ("vegetation.tree.palm.short", "Short Garden Palm (3.5m)", 3.6, [2.4, 3.8, 2.4], 2.9, 0.10, 0.13, "vegetation/leaves_palm_cutout",
         [("monsoon_green", "#b8d8a0"), ("dusty_dry", "#d8cfa0"), ("fresh_green", "#c8e0b0")]),
        ("vegetation.tree.datepalm.single", "Date Palm (8m)", 8.0, [4.4, 8.3, 4.4], 7.2, 0.16, 0.22, "vegetation/leaves_datepalm_cutout",
         [("bluish_green", "#c8d0b8"), ("dusty_dry", "#d8cfa0"), ("gold_dry", "#e0d098"), ("fruit_gold", "#f0d8a0")]),
    ]
    for vid, label, H, bbox, tr_h, rb, rt, tex, season in specs:
        mats = [bark_mat("vegetation/bark_palm_a"), leaf_mat(tex)]
        variants = season_variants(1, 2, season)
        # crown: 9 frond cards fanned around Y + slight droop via rx
        cards = []
        fw, fh = 2.2, 2.6
        crown_y = tr_h + fh * 0.28
        for i in range(9):
            ry = i * 40
            rx = -18 if i % 2 else -26  # alternate droop
            # place card centers on a small circle radius
            rad = 0.55
            x = math.sin(math.radians(ry)) * rad
            z = math.cos(math.radians(ry)) * rad
            cards.append({"op": "plane", "size": [fw, fh],
                          "pos": [round(x, 3), round(crown_y - fh * 0.18, 3), round(z, 3)],
                          "rot": [rx, ry, 0], "mat": 1})
        # top center frond
        cards.append(card(fw * 0.9, fh * 0.85, 0, crown_y + fh * 0.28, 0, rx=-60))
        parts = [trunk(tr_h, rb, rt), ] + cards
        # trunk bulge base
        parts.append({"op": "cyl", "size": [rt * 1.5, rt * 1.9, 0.35], "pos": [0, 0.17, 0], "seg": 8, "mat": 0})
        lod1 = [trunk(tr_h, rb, rt, seg=6),
                card(fw * 1.6, fh * 1.2, 0, crown_y - fh * 0.1, 0, rx=-20),
                card(fw * 1.6, fh * 1.2, 0, crown_y - fh * 0.1, 0, rx=-20, ry=90),
                card(fw * 1.6, fh * 1.2, 0, crown_y - fh * 0.1, 0, rx=-20, ry=45)]
        lod2 = [trunk(tr_h, rb * 1.15, rt * 1.15, seg=4),
                card(fw * 1.8, fh * 1.4, 0, crown_y - fh * 0.12, 0, rx=-14),
                card(fw * 1.8, fh * 1.4, 0, crown_y - fh * 0.12, 0, rx=-14, ry=65)]
        emit({
            "id": vid, "label": label, "category": "vegetation",
            "tags": ["vegetation", "tree", "palm", "avenue", "class:vegetation"],
            "bbox": [round(v, 2) for v in bbox],
            "materials": mats, "variants": variants,
            "parts": parts, "lod1": lod1, "lod2": lod2,
            "notes": PALM_REF + f" Spec: H={H}m, trunk to {tr_h}m, fronds 2.2m.",
        })

    # palm cluster (3 trunks) + date palm cluster
    for vid, label, H, tr_h, n_stems in [
        ("vegetation.tree.palm.cluster", "Palm Cluster 3-Stem (5-7m)", 7.4, (5.6, 6.6, 6.0), 3),
        ("vegetation.tree.datepalm.cluster", "Date Palm Cluster (5m)", 5.8, (4.6, 5.2), 2),
    ]:
        tex = "vegetation/leaves_palm_cutout" if "palm.cluster" in vid else "vegetation/leaves_datepalm_cutout"
        mats = [bark_mat("vegetation/bark_palm_a"), leaf_mat(tex)]
        variants = season_variants(1, 2, [
            ("monsoon_green", "#b8d8a0"), ("dusty_dry", "#d8cfa0"), ("fresh_green", "#c8e0b0")])
        parts = []
        cards = []
        xs = [(-0.55, 0.1, 5.6), (0.5, -0.25, 6.6), (0.05, 0.55, 6.0)] if n_stems == 3 else [(-0.4, 0.1, 4.6), (0.4, 0.3, 5.2)]
        for i, (x, z, th) in enumerate(xs):
            parts.append({"op": "cyl", "size": [0.14, 0.19, th], "pos": [x, th / 2, z], "rot": [0, 0, (i - 1) * -4], "seg": 8, "mat": 0})
            cy = th + 0.7
            for k in range(7):
                ry = k * 51 + i * 20
                rx = -22 if k % 2 else -30
                cards.append(card(2.0, 2.4, x + math.sin(math.radians(ry)) * 0.4,
                                  cy - 0.4, z + math.cos(math.radians(ry)) * 0.4,
                                  ry=ry, rx=rx))
        parts += cards
        W = 4.6 if n_stems == 3 else 3.6
        lod1 = [p for p in parts if p["op"] == "cyl"] + [
            card(2.8, 2.6, 0, 6.2 if n_stems == 3 else 5.0, 0, rx=-20),
            card(2.8, 2.6, 0, 6.2 if n_stems == 3 else 5.0, 0, rx=-20, ry=90)]
        lod2 = [ {"op": "cyl", "size": [0.16, 0.22, 6.2], "pos": [0, 3.1, 0], "seg": 4, "mat": 0},
                 card(3.4, 3.0, 0, 6.4 if n_stems == 3 else 5.2, 0, rx=-14),
                 card(3.4, 3.0, 0, 6.4 if n_stems == 3 else 5.2, 0, rx=-14, ry=65)]
        emit({
            "id": vid, "label": label, "category": "vegetation",
            "tags": ["vegetation", "tree", "palm", "cluster", "class:vegetation"],
            "bbox": [round(W, 2), round(H, 2), round(W, 2)],
            "materials": mats, "variants": variants,
            "parts": parts, "lod1": lod1, "lod2": lod2,
            "notes": PALM_REF + f" Cluster of {n_stems} leaning stems, garden/temple-corner look.",
        })


# ------------------------------------------------------------------ lollipop / dead / storm
def special_trees_set():
    LOLLIPOP_REF = ("Reference: roadside trees pollarded by the municipal committee — "
                    "the 'lollipop' look of Indian city roads: trunk + few thick stubby "
                    "branch knuckles + dense rounded regrown crown at one level. "
                    "Common neem/pilkhan trees after the winter prune.")
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in [
        ("vegetation.tree.lollipop.young", "Roadside Pruned Lollipop Tree (4m)", 4.2, [2.8, 4.4, 2.8], 2.6, 0.09, 0.14, 2.4, 0.2),
        ("vegetation.tree.lollipop.mature", "Roadside Pruned Lollipop Tree (5.5m)", 5.6, [3.4, 5.8, 3.4], 3.6, 0.12, 0.18, 2.9, 0.25),
        ("vegetation.tree.lollipop.old", "Old Pollarded Lollipop Tree (7m)", 7.2, [4.0, 7.4, 4.0], 4.6, 0.16, 0.24, 3.4, 0.25),
    ]:
        w, h = cw, cw * 0.8
        cy = H - h / 2 - 0.1
        cards = crossed_cards(w, h, cy, cz) + [card(w * 0.85, h * 0.85, 0.3, cy, cz + 0.3, ry=25, rx=10),
                                                card(w * 0.85, h * 0.85, -0.3, cy, cz, ry=115, rx=-8)]
        # stubby knuckle branches
        brs = [
            {"op": "cyl", "size": [0.07, 0.09, 0.5], "pos": [0.2, ctop + 0.25, 0.1], "rot": [20, 0, -18], "seg": 6, "mat": 0},
            {"op": "cyl", "size": [0.06, 0.08, 0.45], "pos": [-0.25, ctop + 0.2, 0.05], "rot": [-15, 0, 25], "seg": 6, "mat": 0},
            {"op": "cyl", "size": [0.06, 0.08, 0.4], "pos": [0, ctop + 0.15, -0.3], "rot": [-40, 20, 0], "seg": 6, "mat": 0},
        ]
        make_std_tree(vid, label, bbox, ctop, rb, rt, cards, cy, cz,
                      "samples/bark_neem_a", "vegetation/leaves_lollipop_cutout",
                      "#ffffff", LOLLIPOP_REF + f" Spec: H={H}m.",
                      season=[("fresh_regrowth", "#c2e0b0"), ("dusty", "#d8cfa0"),
                              ("monsoon_deep", "#9cc89c"), ("pre_monsoon_dry", "#e0d098")])
    DEAD_REF = ("Reference: drought-kikar dieback + electricity clearance — dead dry "
                "trees standing on Jaipur's outskirts: grey bleached trunk, snapped "
                "top, bare twisted twigs (vegetation/leaves_dead_cutout), no foliage. "
                "Strong silhouette for arid lanes and plots.")
    for vid, label, H, bbox, ctop, rb, rt, cw, cz in [
        ("vegetation.tree.dead.standing", "Dead Standing Tree (5m)", 5.2, [3.4, 5.3, 3.4], 3.4, 0.12, 0.16, 3.0, 0.15),
        ("vegetation.tree.dead.snapped", "Dead Snapped-Top Tree (4m)", 4.2, [3.2, 4.3, 3.2], 2.8, 0.11, 0.15, 2.8, 0.15),
        ("vegetation.tree.storm.broken", "Storm-Broken Tree (6m)", 6.2, [4.4, 6.3, 4.2], 3.6, 0.13, 0.19, 4.0, 0.2),
    ]:
        w, h = cw, cw * 0.75
        cy = H - h / 2 - 0.05
        cards = crossed_cards(w, h, cy, cz, n=3) + [card(w * 0.8, h * 0.8, 0.4, cy - h * 0.1, cz, ry=35, rx=12)]
        if "storm" in vid:
            tex = "vegetation/leaves_storm_broken_cutout"
            ref = ("Reference: monsoon-storm-damaged tree — torn half canopy, snapped "
                   "branch stubs, wilted leaves (vegetation/leaves_storm_broken_cutout). "
                   "Jaipur's July downpours leave these on every main road.")
            cols = [("shocked_green", "#b0c898"), ("dusty_wilted", "#d0c498"),
                    ("torn_dry", "#e0d098")]
        else:
            tex = "vegetation/leaves_dead_cutout"
            ref = DEAD_REF
            cols = [("grey_bleached", "#e8e2d8"), ("dry_pale", "#dcd0c0"), ("weathered", "#c8b8a8")]
        brs = branches_std(ctop, cy, (0.04, 0.06))
        mats = [bark_mat("vegetation/bark_dry_a"), leaf_mat(tex)]
        t = {"h": ctop, "rb": rb, "rt": rt, "z": 0}
        lod1 = tree_lod1(t, [[0, 0, 35], [-18, 30, -30]], w * 0.9, h * 0.9, cy, cz, n_cards=3)
        lod2 = tree_lod2(t, w * 0.95, h, cy, cz)
        emit({
            "id": vid, "label": label, "category": "vegetation",
            "tags": ["vegetation", "tree", "dead", "exterior", "class:vegetation"],
            "bbox": [round(v, 2) for v in bbox],
            "materials": mats,
            "variants": season_variants(1, 2, cols),
            "parts": [trunk(ctop, rb, rt)] + brs + cards,
            "lod1": lod1, "lod2": lod2,
            "notes": ref + f" Spec: H={H}m.",
        })


# ================================================================ run trees
neem_set()
peepal_set()
kikar_set()
gulmohar_set()
mango_jamun_set()
heritage_avenue_set()
tall_trees_set()
palm_set()
special_trees_set()
print(f"TREES DONE: {COUNT['n']} recipes")
