#!/usr/bin/env python3
"""fam_life.py — life on roofs: clotheslines, drying racks, pots & planters,
matka clusters, plumbing, terrace tiles, waterproofing decals, turbo vents,
skylights, junk, kite anchors."""
from __future__ import annotations

import math
import sys
from typing import List

sys.path.insert(0, "/home/z/my-project/scripts/rooftop_gen")
from rc import (R, m_bamboo, m_steel_galv, m_paint_worn, m_rust, m_concrete,
                m_brick, m_plaster, m_dark, m_cutout, pot_profile, m_wood,
                m_plastic)
from shapes import add_bucket, add_mug, add_pipe_run


# ---------------------------------------------------------------- clotheslines

def clothesline(rid: str, label: str, notes: str, posts: int, length: float,
                steel: bool) -> R:
    r = R(rid, label, ["rooftop", "clothesline", "laundry", "exterior"],
          notes + " (poles + wires only — the cloth itself is W21's category).")
    if steel:
        mp = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    else:
        mp = r.mat(m_bamboo())
    mw = r.mat(m_rust())  # wire steel
    h = 1.6
    for i in range(posts):
        x = -length / 2 + i * (length / (posts - 1))
        r.cyl(0.025, 0.035, h, [x, h / 2, 0], mp, seg=6, uv={"scale": [1, 2]})
        # cross arm at top
        r.cyl(0.012, 0.012, 0.5, [x, h - 0.03, 0], mp, seg=5, rot=[90, 0, 0])
    # 3 wires
    for zo in (-0.2, 0.0, 0.2):
        r.tube([[-length / 2, h - 0.05, zo], [length / 2, h - 0.05, zo]], 0.003, mw, seg=3)
    l1 = [
        {"op": "cyl", "size": [0.03, 0.035, h], "pos": [-length / 2, h / 2, 0], "seg": 4, "mat": mp, "mirror": "x"},
    ] if posts == 2 else [
        {"op": "cyl", "size": [0.03, 0.035, h], "pos": [x, h / 2, 0], "seg": 4, "mat": mp}
        for x in (-length / 2, 0, length / 2)
    ]
    l1.append({"op": "box", "size": [length, 0.02, 0.02], "pos": [0, h - 0.05, 0], "mat": mw})
    l2 = [
        {"op": "box", "size": [length, 0.9, 0.04], "pos": [0, h - 0.45, 0], "mat": mp},
    ]
    r.lod1(l1)
    r.lod2(l2)
    if not steel:
        r.variant("bamboo", ["#c8a06a"])
        r.variant("dark_bamboo", ["#8a6a44"])
    else:
        r.variant("steel_grey", ["#3f4348"])
        r.variant("steel_green", ["#2e4a34"])
    return r.finish()


def clothesline_a() -> R:
    return clothesline("rooftop.clothesline.a", "Bamboo Clothesline 3m",
                      "Two bamboo poles (Ø30-40mm, 1.6m) + 3 galvanised wires 3m — "
                      "the standard terrace laundry line.", 2, 3.0, False)


def clothesline_b() -> R:
    return clothesline("rooftop.clothesline.b", "Long Clothesline 5m (3 Posts)",
                      "5m run with a middle post — joint-family laundry.", 3, 5.0, False)


def clothesline_c() -> R:
    return clothesline("rooftop.clothesline.steel", "Steel T-Post Clothesline 3m",
                      "Permanent T-post clothesline: 2 steel posts with welded "
                      "cross-arms, painted.", 2, 3.0, True)


def clothesline_wall() -> R:
    r = R("rooftop.clothesline.wallhooks", "Wall-to-Wall Wire Spans",
          ["rooftop", "clothesline", "laundry", "exterior", "micro"],
          "Wire spans between eyebolts on two parapet stubs — where posts aren't "
          "allowed.")
    mw = r.mat(m_rust())
    mi = r.mat(m_plaster("#e9e4d6"))
    r.box(0.25, 0.6, 0.15, [-1.15, 0.3, 0], mi, uv={"scale": [1, 2]})
    r.box(0.25, 0.6, 0.15, [1.15, 0.3, 0], mi, uv={"scale": [1, 2]})
    for y in (0.45, 0.55):
        r.tube([[-1.1, y, 0.09], [1.1, y, 0.09]], 0.003, mw, seg=3)
    r.cyl(0.01, 0.01, 0.06, [-1.15, 0.5, 0.08], mw, seg=4, rot=[0, 90, 0], mirror="x")
    r.lod1([
        {"op": "box", "size": [0.25, 0.6, 0.15], "pos": [-1.15, 0.3, 0], "mat": mi, "uv": {"scale": [1, 2]}, "mirror": "x"},
        {"op": "box", "size": [2.3, 0.02, 0.02], "pos": [0, 0.5, 0.09], "mat": mw},
    ])
    r.lod2([
        {"op": "box", "size": [2.3, 0.6, 0.16], "pos": [0, 0.3, 0], "mat": mi},
    ])
    r.variant("chuna", [None, None])
    r.variant("pink", ["#e8a0ac", None])
    return r.finish()


# ---------------------------------------------------------------- drying

def drying_rack_bamboo() -> R:
    r = R("rooftop.drying.rack.bamboo", "Bamboo A-Frame Drying Rack",
          ["rooftop", "drying", "laundry", "exterior"],
          "Bamboo A-frame drying rack (1.6m) — sweaters and quilts get spread, "
          "not hung.")
    mb = r.mat(m_bamboo())
    r.cyl(0.02, 0.025, 1.7, [-0.5, 0.55, 0], mb, seg=6, rot=[0, 0, 26], mirror="x")
    r.cyl(0.02, 0.025, 1.0, [0, 0.48, 0], mb, seg=6, rot=[0, 0, 90])
    for i in range(5):
        x = -0.4 + i * 0.2
        r.cyl(0.01, 0.01, 0.9, [x, 0.52, 0], mb, seg=4, rot=[0, 0, 90])
    r.lod1([
        {"op": "cyl", "size": [0.02, 0.025, 1.7], "pos": [-0.5, 0.55, 0], "rot": [0, 0, 26], "seg": 4, "mat": mb, "mirror": "x"},
        {"op": "box", "size": [1.0, 0.04, 0.04], "pos": [0, 0.48, 0], "mat": mb},
    ])
    r.lod2([
        {"op": "box", "size": [1.0, 0.85, 0.06], "pos": [0, 0.42, 0], "mat": mb},
    ])
    r.variant("bamboo", ["#c8a06a"])
    r.variant("dark", ["#8a6a44"])
    return r.finish()


def drying_rack_steel() -> R:
    r = R("rooftop.drying.rack.steel", "Steel 2-Tier Drying Stand",
          ["rooftop", "drying", "laundry", "exterior"],
          "Foldable steel drying stand, 2 tiers of rods (folded half-open).")
    ms = r.mat(m_paint_worn("#d8d4cc", 0.5, 0.6))
    for tier, y in ((0, 0.5), (1, 0.85)):
        for zo in (-0.25, 0.25):
            r.box(1.6, 0.03, 0.03, [0, y, zo], ms)
    for x in (-0.75, 0, 0.75):
        r.box(0.03, 0.85, 0.03, [x, 0.42, 0], ms)
    for x in (-0.75, 0.75):
        r.box(0.03, 0.03, 0.5, [x, 0.05, 0], ms, rot=[0, 0, 0])
    r.lod1([
        {"op": "box", "size": [0.03, 0.85, 0.03], "pos": [-0.75, 0.42, 0], "mat": ms, "mirror": "x"},
        {"op": "box", "size": [1.6, 0.04, 0.5], "pos": [0, 0.55, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [1.6, 0.85, 0.5], "pos": [0, 0.42, 0], "mat": ms},
    ])
    r.variant("white", ["#d8d4cc"])
    r.variant("graphite", ["#3f4348"])
    return r.finish()


def chataai_mat() -> R:
    r = R("rooftop.drying.chataai", "Chataai Mat with Rolled Quilts",
          ["rooftop", "drying", "textile", "household", "exterior"],
          "Woven chataai mat spread on the terrace (1.8 x 0.9m) + two quilts "
          "sun-drying — the winter-morning ritual.")
    mc = r.mat({"tex": "rooftop/chataai_a", "color": "#ffffff", "roughness": 0.9, "metalness": 0.0})
    mq = r.mat({"tex": "samples/fabric_weave_a", "color": "#b05a4a", "roughness": 0.95, "metalness": 0.0})
    r.box(1.8, 0.02, 0.9, [0, 0.02, 0], mc, rot=[0, 8, 0])
    r.cyl(0.09, 0.09, 0.75, [-0.55, 0.12, 0.1], mq, seg=8, rot=[0, 0, 90])
    r.cyl(0.11, 0.11, 0.7, [-0.5, 0.3, 0.12], mq, seg=8, rot=[0, 0, 92])
    r.lod1([
        {"op": "box", "size": [1.8, 0.02, 0.9], "pos": [0, 0.02, 0], "rot": [0, 8, 0], "mat": mc},
        {"op": "cyl", "size": [0.1, 0.1, 0.75], "pos": [-0.53, 0.12, 0.11], "rot": [0, 0, 90], "seg": 5, "mat": mq},
    ])
    r.lod2([
        {"op": "box", "size": [1.8, 0.06, 0.9], "pos": [0, 0.03, 0], "mat": mc},
    ])
    r.variant("green_stripes", ["#ffffff", "#b05a4a"])
    r.variant("faded", ["#c9c2a8", "#8a5a4a"])
    return r.finish()


def mattress_drying() -> R:
    r = R("rooftop.drying.mattress", "Mattresses Drying on Parapet",
          ["rooftop", "drying", "textile", "household", "exterior"],
          "Two cotton mattresses propped on the parapet edge after a spill — "
          "with wall + mattresses leaning.")
    mi = r.mat(m_plaster("#e9e4d6"))
    mq = r.mat({"tex": "samples/fabric_weave_a", "color": "#7a8a9a", "roughness": 0.95, "metalness": 0.0})
    r.box(2.0, 1.0, 0.12, [0, 0.5, 0], mi, uv={"scale": [3, 2]})  # parapet stub
    r.box(1.2, 0.12, 0.55, [-0.4, 0.55, -0.32], mq, rot=[-72, 0, 0])  # m1 leaning
    r.box(1.2, 0.12, 0.55, [0.42, 0.55, -0.28], mq, rot=[-68, 0, 6])
    r.lod1([
        {"op": "box", "size": [2.0, 1.0, 0.12], "pos": [0, 0.5, 0], "mat": mi, "uv": {"scale": [3, 2]}},
        {"op": "box", "size": [1.2, 0.12, 0.55], "pos": [-0.4, 0.55, -0.32], "rot": [-72, 0, 0], "mat": mq, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [2.0, 1.0, 0.12], "pos": [0, 0.5, 0], "mat": mi},
        {"op": "box", "size": [1.2, 0.5, 0.5], "pos": [0, 0.4, -0.3], "mat": mq},
    ])
    r.variant("blue", [None, "#7a8a9a"])
    r.variant("pink", [None, "#c98a8a"])
    return r.finish()


# ---------------------------------------------------------------- pots & planters

def pot_cluster(rid: str, label: str, notes: str, n: int, tex: str,
                tags: List[str] | None = None) -> R:
    r = R(rid, label, (tags or ["rooftop", "pot", "planter", "vegetation", "terrace"]) + ["class:detail"],
          notes)
    mp = r.mat({"tex": tex, "color": "#b5683c", "roughness": 0.9, "metalness": 0.0})
    msoil = r.mat(m_dark("#3a2e24"))
    import random
    rnd = random.Random(hash(rid) & 0xFFFF)
    sizes = [(0.13, 0.28), (0.16, 0.33), (0.11, 0.22), (0.19, 0.38), (0.14, 0.3)]
    for i in range(n):
        rr, h = sizes[i % len(sizes)]
        x = -0.3 * (n - 1) / 2 + i * 0.3 + rnd.uniform(-0.05, 0.05)
        z = rnd.uniform(-0.12, 0.12)
        r.lathe(pot_profile(rr, h), [x, 0, z], mp, seg=8)
        # soil disc
        r.cyl(rr * 0.85, rr * 0.85, 0.02, [x, h * 0.92, z], msoil, seg=6)
    # saucer under one + broken shard
    r.lathe([[0, 0], [0.16, 0.01], [0.17, 0.04], [0, 0.05]], [0.34, 0.02, 0.2], mp, seg=8)
    r.box(0.1, 0.03, 0.14, [-0.45, 0.015, 0.24], mp, rot=[0, 40, 0])
    l1 = [
        {"op": "cyl", "size": [0.14, 0.17, h], "pos": [-0.3 * (n - 1) / 2 + i * 0.3, h / 2, 0], "seg": 5, "mat": mp}
        for i, (rr, h) in enumerate(sizes[:min(n, 5)])
    ]
    l2 = [
        {"op": "box", "size": [n * 0.3, 0.3, 0.5], "pos": [0, 0.15, 0], "mat": mp},
    ]
    r.lod1(l1)
    r.lod2(l2)
    r.variant("terracotta", ["#b5683c"])
    r.variant("weathered", ["#9a6a50"])
    r.variant("painted_white", ["#e0d8c8"])
    return r.finish()


def pots_a() -> R:
    return pot_cluster("rooftop.pot.cluster.a", "Terracotta Pot Cluster (3)",
                       "Three pots (Ø0.22-0.38 range) + saucer + a broken shard — "
                       "the terrace container garden of a sober household.", 3,
                       "rooftop/clay_pot_a")


def pots_b() -> R:
    return pot_cluster("rooftop.pot.cluster.row", "Parapet Pot Row (4)",
                       "Four pots lined along the parapet edge — marigold row "
                       "(marigolds come from the vegetation catalog).", 4,
                       "rooftop/clay_pot_a")


def pots_c() -> R:
    return pot_cluster("rooftop.pot.cluster.5", "Big Pot Cluster (5)",
                       "Five pots of mixed sizes — the enthusiast's terrace corner.",
                       5, "rooftop/clay_pot_a")


def pots_nursery() -> R:
    r = R("rooftop.pot.nursery.stack", "Nursery Pots Stack",
          ["rooftop", "pot", "planter", "spare", "micro"],
          "Stack of black nursery pots (5) — bought plants, kept pots.")
    mp = r.mat({"tex": "samples/plastic_worn_a", "color": "#26282a", "roughness": 0.6, "metalness": 0.0})
    for i, (rr, h) in enumerate(((0.14, 0.14), (0.16, 0.16), (0.12, 0.12))):
        r.cyl(rr, rr, h, [i * 0.12, h / 2, i * 0.05], mp, seg=8)
    r.cyl(0.14, 0.14, 0.13, [0.35, 0.065, 0.1], mp, seg=8, rot=[0, 0, 80])
    r.cyl(0.12, 0.12, 0.11, [0.45, 0.15, 0.16], mp, seg=8, rot=[0, 0, 75])
    r.lod1([
        {"op": "cyl", "size": [0.15, 0.15, 0.3], "pos": [0.12, 0.15, 0.05], "seg": 5, "mat": mp},
        {"op": "cyl", "size": [0.14, 0.14, 0.13], "pos": [0.35, 0.065, 0.1], "rot": [0, 0, 80], "seg": 5, "mat": mp},
    ])
    l2 = [{"op": "box", "size": [0.6, 0.3, 0.35], "pos": [0.2, 0.15, 0.08], "mat": mp}]
    r.lod1(l1 := [
        {"op": "cyl", "size": [0.14, 0.14, 0.14], "pos": [0, 0.07, 0], "seg": 5, "mat": mp},
        {"op": "cyl", "size": [0.16, 0.16, 0.16], "pos": [0.12, 0.08, 0.05], "seg": 5, "mat": mp},
    ])
    r.lod2(l2)
    r.variant("black", ["#26282a"])
    r.variant("grey", ["#8a8f94"])
    return r.finish()


def tulsi_vrindavan() -> R:
    r = R("rooftop.pot.tulsi", "Tulsi Vrindavan (Sacred Planter)",
          ["rooftop", "pot", "planter", "heritage", "religion", "terrace"],
          "Raised tulsi vrindavan: brick pedestal + planter bowl + the tulsi "
          "(holy basil) — a near-universal terrace fixture. The tulsi plant "
          "itself comes from the vegetation catalog; this is the masonry.")
    mb = r.mat(m_brick())
    mp = r.mat(m_plaster("#e8a0ac"))
    md = r.mat(m_dark("#3a2e24"))
    mdn = r.mat({"color": "#1c1410", "roughness": 1.0, "metalness": 0.0})
    r.box(0.55, 0.65, 0.55, [0, 0.325, 0], mb, uv={"scale": [2, 2]})
    r.box(0.6, 0.08, 0.6, [0, 0.69, 0], mp)
    # planter bowl (lathe)
    r.lathe([[0, 0], [0.26, 0.004], [0.28, 0.1], [0.24, 0.18], [0.26, 0.2], [0, 0.201]],
            [0, 0.73, 0], mp, seg=10)
    r.cyl(0.22, 0.22, 0.04, [0, 0.88, 0], md, seg=8)  # soil
    # small deity niche on the pedestal front
    r.box(0.12, 0.16, 0.03, [0, 0.4, 0.265], mdn)
    r.lod1([
        {"op": "box", "size": [0.55, 0.65, 0.55], "pos": [0, 0.325, 0], "mat": mb, "uv": {"scale": [2, 2]}},
        {"op": "cyl", "size": [0.26, 0.26, 0.2], "pos": [0, 0.83, 0], "seg": 6, "mat": mp},
        {"op": "cyl", "size": [0.22, 0.22, 0.04], "pos": [0, 0.88, 0], "seg": 5, "mat": md},
    ])
    r.lod2([
        {"op": "box", "size": [0.55, 0.95, 0.55], "pos": [0, 0.475, 0], "mat": mb},
    ])
    r.variant("plastered_pink", ["#b98868", "#e8a0ac", None, None])
    r.variant("brick", ["#b98868", "#c99a78", None, None])
    r.variant("white", ["#b98868", "#e9e4d6", None, None])
    return r.finish()


def planter_tin() -> R:
    r = R("rooftop.planter.tin", "Tin Can Planter Row",
          ["rooftop", "planter", "vegetation", "terrace", "micro"],
          "Cut tin cans as planters (5) in a row — moneyplant wall garden.")
    mt = r.mat(m_rust())
    md = r.mat(m_dark("#3a2e24"))
    for i in range(5):
        x = -0.4 + i * 0.2
        r.cyl(0.055, 0.055, 0.14, [x, 0.07, 0], mt, seg=7)
        r.cyl(0.05, 0.05, 0.01, [x, 0.14, 0], md, seg=5)
    r.box(1.0, 0.03, 0.16, [0, 0.015, 0], mt)
    r.lod1([
        {"op": "cyl", "size": [0.055, 0.055, 0.14], "pos": [x, 0.07, 0], "seg": 5, "mat": mt}
        for x in (-0.4, -0.2, 0, 0.2, 0.4)
    ])
    r.lod2([
        {"op": "box", "size": [1.0, 0.15, 0.16], "pos": [0, 0.075, 0], "mat": mt},
    ])
    r.variant("rust_cans", [None, None])
    r.variant("painted_cans", ["#4e8a8b", None])
    return r.finish()


def planter_tyre() -> R:
    r = R("rooftop.planter.tyre", "Tyre Planters (2 Stacked)",
          ["rooftop", "planter", "vegetation", "terrace", "micro"],
          "Old car tyre as planter (2 stacked, painted) + soil heap — kids' "
          "school-project gardening.")
    mt = r.mat(m_paint_worn("#3f4348", 0.9, 0.1))
    md = r.mat(m_dark("#3a2e24"))
    for y in (0.06, 0.22):
        r.cyl(0.35, 0.35, 0.12, [0, y, 0], mt, seg=12, capped=False)
    r.cyl(0.3, 0.3, 0.04, [0, 0.3, 0], md, seg=8)  # soil
    r.lod1([
        {"op": "cyl", "size": [0.35, 0.35, 0.26], "pos": [0, 0.13, 0], "seg": 8, "mat": mt, "capped": False},
        {"op": "cyl", "size": [0.3, 0.3, 0.04], "pos": [0, 0.3, 0], "seg": 5, "mat": md},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.35, 0.35, 0.3], "pos": [0, 0.15, 0], "seg": 5, "mat": mt},
    ])
    r.variant("black", ["#26282a"])
    r.variant("painted_pink", ["#d98a9a"])
    r.variant("painted_yellow", ["#d8c22e"])
    return r.finish()


def matka_cluster() -> R:
    r = R("rooftop.pot.matka.cluster", "Matka Water Pot Cluster",
          ["rooftop", "pot", "water", "household", "terrace", "class:detail"],
          "Clay matkas for drinking water (surahi + 2 matkas) on a wooden stand "
          "— old-city households still cool water this way.")
    mc = r.mat({"tex": "rooftop/clay_pot_a", "color": "#a85a34", "roughness": 0.85, "metalness": 0.0})
    mw = r.mat(m_wood())
    r.box(0.9, 0.05, 0.45, [0, 0.025, 0], mw)
    for sx in (-1, 1):
        r.box(0.05, 0.35, 0.05, [sx * 0.42, 0.175, 0], mw)
    # matka: round-belly pot
    r.lathe([[0, 0], [0.14, 0.004], [0.2, 0.1], [0.23, 0.24], [0.19, 0.32], [0.17, 0.34], [0, 0.341]],
            [-0.25, 0.05, 0], mc, seg=10)
    # matka 2 + surahi (tall narrow neck)
    r.lathe([[0, 0], [0.12, 0.004], [0.18, 0.09], [0.2, 0.2], [0.16, 0.27], [0.14, 0.29], [0, 0.291]],
            [0.25, 0.05, 0.08], mc, seg=10)
    r.lathe([[0, 0], [0.09, 0.004], [0.15, 0.08], [0.17, 0.2], [0.1, 0.3], [0.07, 0.4], [0.09, 0.44], [0, 0.441]],
            [0.05, 0.05, -0.1], mc, seg=10)
    # glasses beside
    r.cyl(0.04, 0.03, 0.09, [0.35, 0.095, -0.12], m_glass := None if False else r.mat({"color": "#c8ccd0", "roughness": 0.2, "metalness": 0.9}), seg=6)
    r.lod1([
        {"op": "lathe", "profile": [[0, 0], [0.14, 0.004], [0.23, 0.24], [0.17, 0.34], [0, 0.341]], "pos": [-0.25, 0.05, 0], "seg": 6, "mat": mc},
        {"op": "lathe", "profile": [[0, 0], [0.12, 0.004], [0.2, 0.2], [0.14, 0.29], [0, 0.291]], "pos": [0.25, 0.05, 0.08], "seg": 6, "mat": mc},
        {"op": "lathe", "profile": [[0, 0], [0.09, 0.004], [0.17, 0.2], [0.07, 0.4], [0, 0.441]], "pos": [0.05, 0.05, -0.1], "seg": 6, "mat": mc},
        {"op": "box", "size": [0.9, 0.05, 0.45], "pos": [0, 0.025, 0], "mat": mw},
    ])
    r.lod2([
        {"op": "box", "size": [0.9, 0.4, 0.45], "pos": [0, 0.2, 0], "mat": mc},
        {"op": "box", "size": [0.9, 0.05, 0.45], "pos": [0, 0.025, 0], "mat": mw},
    ])
    r.variant("terracotta", ["#a85a34", "#a8845a", "#c8ccd0"])
    r.variant("dark_clay", ["#7a4a30", "#a8845a", "#c8ccd0"])
    return r.finish()


# ---------------------------------------------------------------- pipes & plumbing

def pipes_down() -> R:
    r = R("rooftop.pipes.down.a", "Roof Down-Run Pipes (2)",
          ["rooftop", "pipes", "plumbing", "drain", "exterior"],
          "Two 50mm PVC down-runs from the terrace to the drain: elbow at the "
          "top, brackets at 0.6m, leaf-guard funnel on one.")
    mp = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
    mb = r.mat(m_paint_worn("#3f4348", 0.5, 0.6))
    for x in (-0.5, 0.5):
        r.cyl(0.025, 0.025, 2.4, [x, 1.2, 0], mp, seg=7)
        r.cyl(0.025, 0.025, 0.2, [x, 2.45, 0.1], mp, seg=7, rot=[90, 0, 0])
        for y in (0.6, 1.3, 2.0):
            r.box(0.06, 0.04, 0.06, [x, y, 0.045], mb)
    # funnel leaf guard on the right one
    r.cone(0.09, 0.12, [0.5, 2.6, 0.1], mp, seg=8, rot=[180, 0, 0])
    r.lod1([
        {"op": "cyl", "size": [0.025, 0.025, 2.4], "pos": [-0.5, 1.2, 0], "seg": 4, "mat": mp, "mirror": "x"},
        {"op": "box", "size": [0.06, 0.04, 0.06], "pos": [-0.5, 0.6, 0.045], "mat": mb, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [1.0, 2.6, 0.08], "pos": [0, 1.3, 0], "mat": mp},
    ])
    r.variant("pvc_white", ["#d8dcd8", "#3f4348"])
    r.variant("grey", ["#8a9094", "#3f4348"])
    return r.finish()


def pipes_manifold() -> R:
    r = R("rooftop.pipes.manifold", "Pipe Manifold Cluster on Wall",
          ["rooftop", "pipes", "plumbing", "exterior"],
          "3-pipe cluster (25/32/50mm) with valve + clamps running down the "
          "mom-room wall — the terrace's arterial bundle.")
    mp = r.mat(m_paint_worn("#d8dcd8", 0.4, 0.0))
    ms = r.mat(m_steel_galv())
    mpl = r.mat(m_plaster("#e9e4d6"))
    r.box(0.02, 2.6, 1.2, [0, 1.3, -0.06], mpl)  # wall strip
    for x, rr in ((-0.12, 0.012), (0.0, 0.016), (0.14, 0.025)):
        r.cyl(rr, rr, 2.4, [x, 1.2, 0.02], mp, seg=6)
    r.cyl(0.05, 0.05, 0.16, [0.14, 1.8, 0.02], ms, seg=6, rot=[0, 90, 0])  # valve body
    for y in (0.4, 1.1, 1.8):
        r.box(0.4, 0.04, 0.04, [0, y, 0.05], ms)
    r.lod1([
        {"op": "cyl", "size": [0.025, 0.025, 2.4], "pos": [0.14, 1.2, 0.02], "seg": 4, "mat": mp},
        {"op": "cyl", "size": [0.016, 0.016, 2.4], "pos": [0.0, 1.2, 0.02], "seg": 4, "mat": mp},
        {"op": "cyl", "size": [0.012, 0.012, 2.4], "pos": [-0.12, 1.2, 0.02], "seg": 4, "mat": mp},
        {"op": "box", "size": [0.02, 2.6, 1.2], "pos": [0, 1.3, -0.06], "mat": mpl},
    ])
    r.lod2([
        {"op": "box", "size": [0.36, 2.4, 0.08], "pos": [0, 1.2, 0.02], "mat": mp},
        {"op": "box", "size": [0.02, 2.6, 1.2], "pos": [0, 1.3, -0.06], "mat": mpl},
    ])
    r.variant("pvc_white", ["#d8dcd8", "#c8ccd0", "#e9e4d6"])
    r.variant("grey_pvc", ["#8a9094", "#c8ccd0", "#e9e4d6"])
    return r.finish()


def pipes_drain_points() -> R:
    r = R("rooftop.pipes.drainpoints", "Roof Drain Points with Leaf Guards",
          ["rooftop", "pipes", "plumbing", "drain", "exterior", "micro"],
          "Two floor drain points: gravel collar + leaf-guard domes (the dome "
          "grates that always clog with peepal leaves).")
    mp = r.mat(m_paint_worn("#d8dcd8", 0.5, 0.0))
    mg = r.mat(m_concrete("#8a8478"))
    for x in (-0.35, 0.35):
        r.cyl(0.12, 0.12, 0.04, [x, 0.02, 0], mg, seg=8)  # gravel collar
        r.sphere(0.07, [x, 0.05, 0], mp, seg=7)  # dome grate
    r.lod1([
        {"op": "cyl", "size": [0.12, 0.12, 0.04], "pos": [-0.35, 0.02, 0], "seg": 5, "mat": mg, "mirror": "x"},
        {"op": "cyl", "size": [0.07, 0.07, 0.06], "pos": [-0.35, 0.03, 0], "seg": 5, "mat": mp, "mirror": "x"},
    ])
    r.lod2([
        {"op": "box", "size": [0.95, 0.08, 0.3], "pos": [0, 0.04, 0], "mat": mg},
    ])
    r.variant("grey", [None, None])
    r.variant("green_stained", ["#9aa892", "#8a8478"])
    return r.finish()


def pipe_gas_line() -> R:
    r = R("rooftop.pipes.gas.line", "LPG Gas Line Run",
          ["rooftop", "pipes", "gas", "plumbing", "exterior"],
          "Copper gas line from the cylinder cage to the kitchen + pressure-test "
          "gauge — piped LPG installs.")
    mc = r.mat({"color": "#b5683c", "roughness": 0.35, "metalness": 0.85})
    mb = r.mat(m_paint_worn("#3f4348", 0.5, 0.6))
    r.tube([[-0.8, 0.15, 0], [-0.8, 0.6, 0], [0.5, 0.6, 0], [0.5, 1.2, 0],
            [0.8, 1.2, 0.3]], 0.009, mc, seg=4)
    for x, y in ((-0.8, 0.4), (-0.2, 0.6), (0.5, 0.9), (0.68, 1.2)):
        r.box(0.03, 0.03, 0.04, [x, y, -0.045], mb)
    r.cyl(0.03, 0.03, 0.08, [0.5, 0.6, 0], mc, seg=6, rot=[0, 0, 90])  # valve
    r.lod1([
        {"op": "tube", "path": [[-0.8, 0.15, 0], [-0.8, 0.6, 0], [0.5, 0.6, 0], [0.5, 1.2, 0], [0.8, 1.2, 0.3]], "r": 0.012, "seg": 3, "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.6, 1.2, 0.04], "pos": [0, 0.65, 0], "mat": mc},
    ])
    r.variant("copper", ["#b5683c"])
    r.variant("painted_yellow", ["#d8c22e"])
    return r.finish()


# ---------------------------------------------------------------- terrace floors

def terrace_patch(rid: str, label: str, notes: str, tex: str, w: float, d: float,
                  base: str, tags: List[str] | None = None) -> R:
    r = R(rid, label, tags or ["rooftop", "terrace", "floor", "decal", "exterior"],
          notes)
    mt = r.mat({"tex": tex, "color": "#ffffff", "roughness": 0.85, "metalness": 0.0})
    r.box(w, 0.018, d, [0, 0.01, 0], mt, uv={"scale": [w / 0.9, d / 0.9]})
    r.lod1([
        {"op": "box", "size": [w, 0.02, d], "pos": [0, 0.01, 0], "mat": mt, "uv": {"scale": [w / 0.9, d / 0.9]}},
    ])
    r.lod2([
        {"op": "box", "size": [w, 0.02, d], "pos": [0, 0.01, 0], "mat": mt},
    ])
    r.variant(base, ["#ffffff"])
    r.variant("aged_tint", ["#c9c2b0"])
    return r.finish()


def tile_kota() -> R:
    return terrace_patch(
        "rooftop.terrace.tile.kota", "Kota Stone Terrace Patch",
        "Kota stone slab patch 1.5 x 1.0m — the polished sitting/sleeping area "
        "on an otherwise bare slab.", "rooftop/terrace_kota_a", 1.5, 1.0, "kota_grey")


def tile_mosaic() -> R:
    return terrace_patch(
        "rooftop.terrace.tile.mosaic", "China Mosaic Terrace Patch",
        "China-mosaic chips patch 2.0 x 1.5m — the decorative border around "
        "the tulsi/mandir corner.", "rooftop/terrace_mosaic_a", 2.0, 1.5, "mosaic_mix")


def tile_oxide() -> R:
    return terrace_patch(
        "rooftop.terrace.tile.oxide", "Red Oxide Floor Patch",
        "Red-oxide cement floor patch 1.8 x 1.2m — the traditional kitchen "
        "corner finish.", "rooftop/terrace_oxide_a", 1.8, 1.2, "oxide_red")


def tile_broken() -> R:
    r = R("rooftop.terrace.tile.broken", "Broken Tile Patch with Chips",
          ["rooftop", "terrace", "floor", "decal", "worn", "exterior"],
          "Patch with 2 tiles broken + chips missing — 15 years of terrace life.")
    mt = r.mat({"tex": "rooftop/terrace_kota_a", "color": "#c9c2b0", "roughness": 0.9, "metalness": 0.0})
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(1.4, 0.018, 1.0, [0, 0.01, 0], mt, uv={"scale": [2, 1]})
    r.box(0.35, 0.02, 0.42, [0.35, 0.008, 0.15], mc, rot=[0, 12, 0])  # missing tile 1
    r.box(0.28, 0.02, 0.3, [-0.45, 0.008, -0.2], mc, rot=[0, -8, 0])  # missing tile 2
    # chips + shard
    r.box(0.12, 0.015, 0.12, [0.1, 0.022, 0.3], mt, rot=[0, 30, 0])
    r.box(0.1, 0.015, 0.1, [-0.1, 0.022, 0.32], mt, rot=[0, -20, 0])
    r.lod1([
        {"op": "box", "size": [1.4, 0.02, 1.0], "pos": [0, 0.01, 0], "mat": mt, "uv": {"scale": [2, 1]}},
        {"op": "box", "size": [0.4, 0.02, 0.4], "pos": [0.3, 0.008, 0.1], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.4, 0.02, 1.0], "pos": [0, 0.01, 0], "mat": mt},
    ])
    r.variant("kota_grey", ["#c9c2b0", "#a8a49a"])
    return r.finish()


def coba_patch() -> R:
    return terrace_patch(
        "rooftop.terrace.coba", "Brickbat Coba Patch",
        "Brickbat-coba waterproofing patch 1.6 x 1.1m with upturn at the edge — "
        "the monsoon repair that gets done every 4 years.", "rooftop/gravel_coba_a",
        1.6, 1.1, "coba_grey")


def wp_patch_a() -> R:
    return terrace_patch(
        "rooftop.terrace.wp.patch.a", "Bitumen Waterproofing Patch",
        "Brush-applied bitumen patch 1.2 x 0.9m — where the leak was.", "rooftop/wp_patch_a",
        1.2, 0.9, "bitumen_black",
        ["rooftop", "terrace", "floor", "decal", "repair", "exterior"])


def wp_patch_b() -> R:
    r = R("rooftop.terrace.wp.patch.b", "Overlapping Bitumen Patches",
          ["rooftop", "terrace", "floor", "decal", "repair", "exterior"],
          "Two overlapping patch layers (the leak came back) + torch-on roll "
          "edge.")
    mb = r.mat({"tex": "rooftop/wp_patch_a", "color": "#ffffff", "roughness": 0.9, "metalness": 0.0})
    r.box(1.5, 0.015, 1.0, [0, 0.007, 0], mb)
    r.box(0.9, 0.016, 0.6, [0.25, 0.016, -0.1], mb, rot=[0, 15, 0])
    r.box(0.5, 0.017, 0.3, [-0.3, 0.018, 0.2], mb, rot=[0, -10, 0])
    r.lod1([
        {"op": "box", "size": [1.5, 0.02, 1.0], "pos": [0, 0.01, 0], "mat": mb},
        {"op": "box", "size": [0.9, 0.02, 0.6], "pos": [0.25, 0.016, -0.1], "rot": [0, 15, 0], "mat": mb},
    ])
    r.lod2([
        {"op": "box", "size": [1.5, 0.02, 1.0], "pos": [0, 0.01, 0], "mat": mb},
    ])
    r.variant("bitumen", ["#ffffff"])
    return r.finish()


# ---------------------------------------------------------------- vents/skylight

def turbo_vent() -> R:
    r = R("rooftop.vent.turbo", "Turbo Roof Ventilator",
          ["rooftop", "vent", "ventilator", "hvac", "exterior"],
          "Wind-driven turbo ventilator Ø0.3m on a 0.45m base — spins on the "
          "breeze, extracts the stairwell heat. Everywhere on commercial roofs.")
    ms = r.mat(m_steel_galv())
    # base + turbine: lathe turbine body + spinning vanes
    r.cyl(0.16, 0.16, 0.45, [0, 0.225, 0], ms, seg=8)
    r.lathe([[0, 0], [0.15, 0.02], [0.17, 0.1], [0.14, 0.16], [0.0, 0.18]],
            [0, 0.45, 0], ms, seg=10)
    # vanes: tilted fins around
    for i in range(8):
        a = 45.0 * i
        x = 0.13 * math.cos(math.radians(a))
        z = 0.13 * math.sin(math.radians(a))
        r.box(0.05, 0.14, 0.02, [x, 0.55, z], ms, rot=[0, -a + 90, 20])
    r.cyl(0.008, 0.008, 0.1, [0, 0.68, 0], ms, seg=4)  # top cap pin
    r.lod1([
        {"op": "cyl", "size": [0.16, 0.16, 0.45], "pos": [0, 0.225, 0], "seg": 5, "mat": ms},
        {"op": "cyl", "size": [0.16, 0.15, 0.2], "pos": [0, 0.55, 0], "seg": 5, "mat": ms},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.16, 0.16, 0.65], "pos": [0, 0.325, 0], "seg": 4, "mat": ms},
    ])
    r.variant("galv", ["#c8ccd0"])
    r.variant("brown_painted", ["#7a5a3a"])
    r.variant("coloured", ["#4e8a8b"])
    return r.finish()


def skylight_dome() -> R:
    r = R("rooftop.skylight.dome", "FRP Dome Skylight",
          ["rooftop", "skylight", "vent", "exterior"],
          "FRP dome skylight Ø0.6m on a 0.2m curb — lights the stairwell below "
          "(the smoke-tinted wobbly kind).")
    mg = r.mat({"color": "#a8c0b0", "roughness": 0.3, "metalness": 0.0,
                "transparent": True, "opacity": 0.55})
    mc = r.mat(m_concrete("#a8a49a"))
    r.cyl(0.3, 0.3, 0.2, [0, 0.1, 0], mc, seg=10)
    r.sphere(0.3, [0, 0.2, 0], mg, seg=9)
    r.lod1([
        {"op": "cyl", "size": [0.3, 0.3, 0.2], "pos": [0, 0.1, 0], "seg": 6, "mat": mc},
        {"op": "sphere", "size": [0.3], "pos": [0, 0.2, 0], "seg": 5, "mat": mg},
    ])
    r.lod2([
        {"op": "cyl", "size": [0.3, 0.3, 0.5], "pos": [0, 0.25, 0], "seg": 4, "mat": mc},
    ])
    r.variant("smoke_tint", ["#a8c0b0"])
    r.variant("clear", ["#c8d8d0"])
    return r.finish()


# ---------------------------------------------------------------- misc life

def kite_anchor() -> R:
    r = R("rooftop.kite.anchor", "Kite String Anchor (Brick + Reel)",
          ["rooftop", "kite", "play", "household", "micro"],
          "Roof-edge kite anchor: brick + embedded nail + manjha reel (charkhi) "
          "hung on it — the rooftop of every August evening. Kites themselves "
          "are W21's.")
    mb = r.mat(m_brick())
    mw = r.mat({"color": "#b5986a", "roughness": 0.8, "metalness": 0.0})  # reel wood
    ms = r.mat(m_rust())
    r.box(0.24, 0.12, 0.12, [0, 0.06, 0], mb, rot=[0, 15, 0])
    r.cyl(0.006, 0.006, 0.16, [0.05, 0.14, 0], ms, seg=4)  # nail
    r.cyl(0.07, 0.07, 0.09, [0.16, 0.12, 0.1], mw, seg=8, rot=[90, 30, 0])  # reel
    r.tube([[0.05, 0.16, 0], [0.16, 0.13, 0.1]], 0.002, ms, seg=3)
    r.lod1([
        {"op": "box", "size": [0.24, 0.12, 0.12], "pos": [0, 0.06, 0], "rot": [0, 15, 0], "mat": mb},
        {"op": "cyl", "size": [0.07, 0.07, 0.09], "pos": [0.16, 0.12, 0.1], "rot": [90, 30, 0], "seg": 5, "mat": mw},
    ])
    r.lod2([
        {"op": "box", "size": [0.3, 0.14, 0.16], "pos": [0.05, 0.07, 0.03], "mat": mb},
    ])
    r.variant("brick", ["#b98868", "#b5986a"])
    return r.finish()


def washing_corner() -> R:
    r = R("rooftop.wash.corner", "Washing Corner (Platform + Bucket + Mug)",
          ["rooftop", "washing", "household", "water", "exterior", "class:detail"],
          "Terrace washing corner: 0.6m platform + drain slope + bucket + mug + "
          "soap dish — the daily clothes-washing station.")
    mc = r.mat(m_concrete("#a8a49a"))
    mso = r.mat({"tex": "rooftop/terrace_oxide_a", "color": "#9a4a42", "roughness": 0.8, "metalness": 0.0})
    mb = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.55))
    mm = r.mat({"color": "#c8ccd0", "roughness": 0.3, "metalness": 0.9})
    r.box(1.1, 0.6, 0.7, [0, 0.3, -0.35], mc, uv={"scale": [2, 1]})
    r.plane(1.1, 0.7, [0, 0.6, 0], mso, rot=[-90, 0, 0])
    add_bucket(r, -0.25, 0.2, mb)
    add_mug(r, 0.25, 0.32, 0.65, mm)
    mso = r.mat({"color": "#e8e0c0", "roughness": 0.4, "metalness": 0.0})
    r.box(0.2, 0.04, 0.14, [0.2, 0.64, 0.45], mso)  # soap dish
    r.lod1([
        {"op": "box", "size": [1.1, 0.6, 0.7], "pos": [0, 0.3, -0.35], "mat": mc, "uv": {"scale": [2, 1]}},
        {"op": "cyl", "size": [0.155, 0.16, 0.31], "pos": [-0.25, 0.78, 0.2], "seg": 6, "mat": mb},
        {"op": "plane", "size": [1.1, 0.7], "pos": [0, 0.6, 0], "rot": [-90, 0, 0], "mat": mso},
    ])
    r.lod2([
        {"op": "box", "size": [1.1, 0.6, 0.7], "pos": [0, 0.3, -0.35], "mat": mc},
    ])
    r.variant("red_bucket", [None, "#c8412c", None, None, None])
    r.variant("blue_bucket", [None, "#2b57a5", None, None, None])
    return r.finish()


def junk_almirah() -> R:
    r = R("rooftop.junk.almirah", "Old Steel Almirah on Roof",
          ["rooftop", "junk", "storage", "furniture", "exterior", "worn", "class:detail"],
          "Retired steel almirah (1.0 x 0.5 x 1.8m) put out to store junk — "
          "the universal Indian rooftop junk cupboard.")
    mm = r.mat(m_paint_worn("#4e8a8b", 0.6, 0.6))
    ms = r.mat(m_rust())
    r.box(1.0, 1.85, 0.5, [0, 0.93, 0], mm, uv={"scale": [2, 3]})  # body
    r.box(0.06, 0.06, 0.06, [0.45, 0.9, 0.27], mm, mirror="x")  # handle
    r.plane(0.9, 0.7, [0, 1.35, 0.252], m_lock := r.mat({"color": "#26282a", "roughness": 0.7, "metalness": 0.5}))  # lock plate
    # feet
    for sx in (-1, 1):
        r.box(0.05, 0.08, 0.05, [sx * 0.45, 0.04, 0.2], ms)
    # rust bleeding at the bottom edge
    r.box(1.02, 0.18, 0.52, [0, 0.15, 0], ms)
    r.lod1([
        {"op": "box", "size": [1.0, 1.85, 0.5], "pos": [0, 0.93, 0], "mat": mm, "uv": {"scale": [2, 3]}},
        {"op": "box", "size": [1.02, 0.18, 0.52], "pos": [0, 0.15, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [1.0, 1.9, 0.52], "pos": [0, 0.95, 0], "mat": mm},
    ])
    r.variant("teal", ["#4e8a8b"])
    r.variant("grey", ["#8a8f94"])
    r.variant("maroon", ["#7a2e2e"])
    return r.finish()


def crate_stack() -> R:
    r = R("rooftop.junk.crates", "Plastic Crate Stack",
          ["rooftop", "junk", "storage", "crates", "exterior"],
          "Vegetable crates stacked 3-2-1 — the rooftop junk pyramid.")
    mc = r.mat(m_plastic("samples/plastic_worn_a", "#c8412c", 0.6))
    mc2 = r.mat(m_plastic("samples/plastic_worn_a", "#2b57a5", 0.6))
    rows = [(-0.3, 0, "a"), (0.3, 0, "b"), (-0.15, 0.32, "a"), (0.45, 0.32, "b"), (0.1, 0.64, "a")]
    for x, y, kind in rows:
        m = mc if kind == "a" else mc2
        r.box(0.55, 0.3, 0.4, [x, y + 0.15, 0], m, rot=[0, 6 if kind == "a" else -4, 0])
        # open lattice top hint
        r.box(0.5, 0.03, 0.35, [x, y + 0.31, 0], m, rot=[0, 6 if kind == "a" else -4, 0])
    r.lod1([
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [-0.3, 0.15, 0], "rot": [0, 6, 0], "mat": mc},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.3, 0.15, 0], "rot": [0, -4, 0], "mat": mc2},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [-0.15, 0.47, 0], "rot": [0, 6, 0], "mat": mc},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.45, 0.47, 0], "rot": [0, -4, 0], "mat": mc2},
        {"op": "box", "size": [0.55, 0.3, 0.4], "pos": [0.1, 0.79, 0], "rot": [0, 6, 0], "mat": mc},
    ])
    r.lod2([
        {"op": "box", "size": [1.2, 0.95, 0.45], "pos": [0, 0.48, 0], "mat": mc},
    ])
    r.variant("red_blue", ["#c8412c", "#2b57a5"])
    r.variant("all_green", ["#2e5e3a", "#2e5e3a"])
    return r.finish()


def jhula_hooks() -> R:
    r = R("rooftop.jhula.hooks", "Swing Hooks Beam",
          ["rooftop", "jhula", "play", "household", "micro"],
          "Steel beam with 2 swing hooks bolted to the slab — the monsoon-swing "
          "spot (the jhula seat itself is the furniture catalog's).")
    ms = r.mat(m_paint_worn("#3f4348", 0.5, 0.7))
    mc = r.mat(m_concrete("#a8a49a"))
    r.box(1.6, 0.18, 0.2, [0, 2.2, 0], mc)  # slab edge stub
    r.box(1.6, 0.08, 0.08, [0, 2.08, 0], ms)  # beam
    for x in (-0.5, 0.5):
        r.tube([[x, 2.04, 0], [x, 1.94, 0], [x + 0.04, 1.94, 0], [x + 0.04, 1.98, 0]], 0.008, ms, seg=3)
    r.lod1([
        {"op": "box", "size": [1.6, 0.18, 0.2], "pos": [0, 2.2, 0], "mat": mc},
        {"op": "box", "size": [1.6, 0.08, 0.08], "pos": [0, 2.08, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [1.6, 0.2, 0.22], "pos": [0, 2.15, 0], "mat": mc},
        {"op": "box", "size": [1.6, 0.1, 0.1], "pos": [0, 2.05, 0], "mat": ms},
    ])
    r.variant("graphite", [None, None])
    r.variant("green", [None, "#2e4a34"])
    return r.finish()


def bulb_pole() -> R:
    r = R("rooftop.light.bulb.pole", "Night Bulb on Wire Pole",
          ["rooftop", "light", "bulb", "household", "exterior"],
          "60W filament bulb on a bamboo pole over the terrace — the night "
          "light for summer-sleeping families (very common!). Emissive lens "
          "pops at NIGHT.")
    mb = r.mat(m_bamboo())
    ml = r.mat({"color": "#ffdf9a", "roughness": 0.2, "metalness": 0.0,
                "emissive": "#ffc46a", "emissiveIntensity": 3.4})
    ms = r.mat(m_rust())
    r.cyl(0.02, 0.03, 2.4, [0, 1.2, 0], mb, seg=6, uv={"scale": [1, 2]})
    r.cyl(0.008, 0.008, 0.5, [0.15, 2.25, 0], mb, seg=4, rot=[0, 0, -20])
    r.cyl(0.035, 0.035, 0.09, [0.32, 2.44, 0], ml, seg=8)
    # wire down the pole
    r.tube([[0.06, 2.24, 0], [0.06, 0.6, 0.05], [0.06, 0.15, 0.3]], 0.003, ms, seg=3)
    r.box(0.1, 0.12, 0.06, [0.06, 0.1, 0.32], ms)  # junction
    r.anchor("lightEmit", [0.32, 2.44, 0])
    r.lod1([
        {"op": "cyl", "size": [0.02, 0.03, 2.4], "pos": [0, 1.2, 0], "seg": 4, "mat": mb},
        {"op": "cyl", "size": [0.035, 0.035, 0.09], "pos": [0.32, 2.44, 0], "seg": 5, "mat": ml},
    ])
    r.lod2([
        {"op": "box", "size": [0.05, 2.4, 0.05], "pos": [0, 1.2, 0], "mat": mb},
        {"op": "box", "size": [0.08, 0.1, 0.08], "pos": [0.32, 2.44, 0], "mat": ml},
    ])
    r.variant("warm_bulb", [None, None])
    r.variant("cooler_led", [None, "#e8f0ff"])
    return r.finish()


def broom_corner() -> R:
    r = R("rooftop.broom.corner", "Cleaning Corner (Broom + Tray)",
          ["rooftop", "broom", "household", "cleaning", "exterior", "micro"],
          "Phool jhadu leaning + metal dust tray — the terrace cleaning kit.")
    mb = r.mat({"color": "#c9a26a", "roughness": 0.85, "metalness": 0.0})
    ms = r.mat(m_rust())
    r.cyl(0.012, 0.012, 1.4, [0, 0.7, 0], mb, seg=4, rot=[0, 0, 7])
    r.cone(0.08, 0.22, [0.16, 0.11, 0], mb, seg=6, rot=[0, 0, 83])
    r.box(0.3, 0.04, 0.2, [0.35, 0.02, 0.1], ms, rot=[0, 20, 0])
    r.lod1([
        {"op": "cyl", "size": [0.012, 0.012, 1.4], "pos": [0, 0.7, 0], "rot": [0, 0, 7], "seg": 3, "mat": mb},
        {"op": "box", "size": [0.3, 0.05, 0.2], "pos": [0.35, 0.025, 0.1], "rot": [0, 20, 0], "mat": ms},
    ])
    r.lod2([
        {"op": "box", "size": [0.05, 1.4, 0.05], "pos": [0, 0.7, 0], "mat": mb},
        {"op": "box", "size": [0.3, 0.05, 0.2], "pos": [0.35, 0.025, 0.1], "mat": ms},
    ])
    r.variant("grass_broom", ["#c9a26a", None])
    r.variant("plastic_broom", ["#4e8a8b", None])
    return r.finish()


def bird_decoy() -> R:
    r = R("rooftop.bird.decoy", "Plastic Owl Pigeon Decoy",
          ["rooftop", "bird", "deterrent", "micro", "exterior"],
          "Plastic owl decoy on a bracket — pigeon deterrence next to the khooti "
          "(the irony: it attracts more pigeons).")
    mp = r.mat(m_paint_worn("#b59a6a", 0.6, 0.2))
    md = r.mat(m_dark("#26282a"))
    # body: egg-shape lathe
    r.lathe([[0, 0], [0.07, 0.02], [0.1, 0.12], [0.08, 0.22], [0.04, 0.28], [0, 0.281]],
            [0, 0.5, 0], mp, seg=9)
    r.sphere(0.06, [0, 0.78, 0], mp, seg=7)  # head
    r.cone(0.015, 0.04, [0, 0.84, 0.05], md, seg=4)  # beak
    # eyes
    r.sphere(0.014, [-0.035, 0.8, 0.03], md, seg=4, mirror="x")
    r.box(0.04, 0.5, 0.04, [0, 0.25, 0], mp)  # bracket post
    r.lod1([
        {"op": "cyl", "size": [0.09, 0.08, 0.3], "pos": [0, 0.62, 0], "seg": 5, "mat": mp},
        {"op": "box", "size": [0.04, 0.5, 0.04], "pos": [0, 0.25, 0], "mat": mp},
    ])
    r.lod2([
        {"op": "box", "size": [0.12, 0.3, 0.12], "pos": [0, 0.65, 0], "mat": mp},
        {"op": "box", "size": [0.04, 0.5, 0.04], "pos": [0, 0.25, 0], "mat": mp},
    ])
    r.variant("owl_brown", ["#b59a6a"])
    r.variant("faded", ["#c9bfa8"])
    return r.finish()


ALL = [clothesline_a, clothesline_b, clothesline_c, clothesline_wall,
       drying_rack_bamboo, drying_rack_steel, chataai_mat, mattress_drying,
       pots_a, pots_b, pots_c, pots_nursery, tulsi_vrindavan, planter_tin,
       planter_tyre, matka_cluster,
       pipes_down, pipes_manifold, pipes_drain_points, pipe_gas_line,
       tile_kota, tile_mosaic, tile_oxide, tile_broken, coba_patch,
       wp_patch_a, wp_patch_b,
       turbo_vent, skylight_dome,
       kite_anchor, washing_corner, junk_almirah, crate_stack,
       jhula_hooks, bulb_pole, broom_corner, bird_decoy]


def main() -> int:
    n = 0
    for fn in ALL:
        try:
            if fn():
                n += 1
        except Exception as e:
            print(f"  EXCEPTION in {fn.__name__}: {e}")
    print(f"life family: {n}/{len(ALL)} objects")
    return n


if __name__ == "__main__":
    main()
