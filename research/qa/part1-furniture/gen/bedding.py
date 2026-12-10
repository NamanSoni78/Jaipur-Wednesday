#!/usr/bin/env python3
"""bedding.py — W7 furniture: mattresses, bedding sets, carpets/rugs, cushions,
curtains.

Real references:
  * foam mattress single 900x1900x150 / double 1520x1980x150; coir firmer
  * kapaas pillow 450x700; bolster (gadda) 400 dia x 1400
  * razai: folded quilt stacks on beds; gadda: floor mattress 900x1800x80
  * dhurrie: flatwoven cotton rug 4x6ft; wool carpet 5x7ft; chataai plastic mat
  * curtain panel 1200 wide x 2100 drop
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, pad_variants)
import math

OUT = []


# ================================================================ mattresses
def mattress(rid, label, note, double=True, rolled=False, coir=False, king=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    if coir:
        mF = r.m(M(TEX["tick"], "#d9d2c0", 0.98))
        r.variants = [V("ivory", None), V("yellow_tick", "#e3d6a8")]
    elif rolled:
        mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
        r.variants = [V("white", None), V("blue_tick", "#c9d4e8")]
    else:
        mF = r.m(M(TEX["quilt"], "#f2eee2", 0.92))
        r.variants = [V("white", None), V("cream", "#e8e0cc"),
                      V("pink_print", None), V("blue_print", None)]
    W, L = (1.52, 1.98) if king else ((0.92, 1.90) if not double else (1.38, 1.90))
    H = 0.16 if coir else 0.20
    if rolled:
        # rolled mattress lying on the floor, strapped
        r.add(cyl(0.115, 0.115, L, (0, 0.118, 0), mF, seg=10, rot=[0, 0, 90],
                  uv={"scale": [6, 4]}),
              cyl(0.118, 0.118, L - 0.01, (0, 0.118, 0), mF, seg=8, rot=[0, 0, 90],
                  capped=False),
              box(0.06, 0.225, 0.045, (L * 0.28, 0.118, 0.11), mF),
              box(0.06, 0.225, 0.045, (-L * 0.30, 0.118, 0.11), mF))
        r.lod([cyl(0.115, 0.115, L, (0, 0.118, 0), mF, seg=7, rot=[0, 0, 90])],
              [cyl(0.115, 0.115, L, (0, 0.118, 0), mF, seg=5, rot=[0, 0, 90])])
    else:
        r.add(box(W, H, L, (0, H / 2, 0), mF, uv={"scale": [2, 4]}),
              box(W - 0.04, 0.02, L - 0.04, (0, H + 0.008, 0), mF, uv={"scale": [2, 4]}),
              # side handles
              box(0.02, 0.05, 0.10, (W / 2 - 0.005, H / 2, L * 0.25), mF, mirror="x"),
              box(0.02, 0.05, 0.10, (W / 2 - 0.005, H / 2, -L * 0.25), mF, mirror="x"))
        r.lod([box(W, H + 0.02, L, (0, (H + 0.02) / 2, 0), mF)],
              [box(W, H + 0.02, L, (0, (H + 0.02) / 2, 0), mF)])
    return r


OUT += [
    mattress("furniture.bedding.mattress.single.a", "Single Foam Mattress (quilted)",
             "Reference: single foam mattress 900x1900x200mm, quilted top + side "
             "handles; Kurlon/Sleepwell spec.", double=False),
    mattress("furniture.bedding.mattress.double.a", "Double Foam Mattress (quilted)",
             "Double mattress 1380x1900x200mm; quilted damask cover (SVG mattress_quilt).",
             double=True),
    mattress("furniture.bedding.mattress.king.a", "King Mattress (quilted)",
             "King-size 1520x1980x200mm — the master-bedroom upgrade.", king=True),
    mattress("furniture.bedding.mattress.coir.single.a", "Coir Mattress (single)",
             "Coir (cotton-fiber) mattress 900x1900x160mm, firmer, ivory ticking — "
             "the traditional Indian mattress; sleeps cool.", coir=True, double=False),
    mattress("furniture.bedding.mattress.coir.double.a", "Coir Mattress (double)",
             "Double coir mattress 1380x1900x160mm.", coir=True, double=True),
    mattress("furniture.bedding.mattress.rolled.single.a", "Rolled Mattress (single)",
             "Compression-rolled mattress standing on end, strapped — how they arrive "
             "from the e-commerce box.", rolled=True, double=False),
    mattress("furniture.bedding.mattress.rolled.double.a", "Rolled Mattress (double)",
             "Double rolled mattress, fresh from delivery.", rolled=True, double=True),
]


# ================================================================ pillows
def pillow_set(rid, label, note, count=2, bolster=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    mF = r.m(mat_fabric("#f2eee2", 0.95, tex="razai"))
    r.variants = [V("ivory", None), V("indigo", "#5a6a8a"), V("mustard", "#c9973a"),
                  V("brick", "#8a3a34"), V("jaipur_pink", "#d97b8f")]
    W = 0.72 if count >= 2 else 0.92
    parts = []
    xs = {2: [-0.24, 0.24], 3: [-0.34, 0.0, 0.34], 4: [-0.42, -0.14, 0.14, 0.42]}[count]
    for i, px in enumerate(xs):
        tilt = 3 if i % 2 else -2
        parts += [
            box(0.46, 0.13, 0.70, (px, 0.075, 0), mF, rot=[0, 0, tilt],
                uv={"scale": [1.5, 2]}),
            box(0.40, 0.05, 0.64, (px, 0.155, 0.01), mF, rot=[0, 0, tilt],
                uv={"scale": [1.5, 2]}),
        ]
    r.add(*parts)
    if bolster:
        mB = r.m(mat_fabric("#8a3a34", 0.95, tex="razai"))
        r.variants = [V("ivory_madder", None, "#8a3a34"),
                      V("indigo_madder", "#5a6a8a", "#8a3a34"),
                      V("mustard_brick", "#c9973a", "#5a3a34")]
        r.add(cyl(0.085, 0.085, W - 0.05, (0, 0.105, 0.48), mB, seg=8, rot=[0, 0, 90],
                  uv={"scale": [4, 1]}))
    r.lod(
        [box(0.46, 0.19, 0.70, (x, 0.10, 0), mF) for x in xs[:2]],
        [box(W, 0.19, 0.70, (0, 0.10, 0), mF)],
    )
    return r


OUT += [
    pillow_set("furniture.bedding.pillows.pair.a", "Pillow Pair (stacked lean)",
               "Reference: kapaas pillows 460x700mm — the Indian pair propped against "
               "the headboard; block-print covers, slight lean for the lived-in look."),
    pillow_set("furniture.bedding.pillows.four.a", "Pillow Set (four)",
               "Four-pillow designer arrangement — two sleep + two decorator.", count=4),
    pillow_set("furniture.bedding.pillows.bolster.a", "Pillow Pair + Bolster (gadda)",
               "Pillow pair with the long gadda bolster in front — the full "
               "traditional bed dressing.", count=2, bolster=True),
]


def bolster(rid, label, note, long=True):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    mF = r.m(mat_fabric("#a84a42", 0.95, tex="razai"))
    r.variants = [V("madder", None), V("indigo", "#33527a"), V("mustard", "#c9973a"),
                  V("ivory", "#e3d8c2")]
    if long:
        r.add(cyl(0.095, 0.095, 1.30, (0, 0.10, 0), mF, seg=9, rot=[0, 0, 90],
                  uv={"scale": [5, 1]}),
              sphere(0.095, (0.65, 0.10, 0), mF, seg=6),
              sphere(0.095, (-0.65, 0.10, 0), mF, seg=6))
        r.lod([cyl(0.095, 0.095, 1.30, (0, 0.10, 0), mF, seg=6, rot=[0, 0, 90])],
              [cyl(0.095, 0.095, 1.30, (0, 0.10, 0), mF, seg=4, rot=[0, 0, 90])])
    else:
        r.add(cyl(0.085, 0.085, 0.62, (0, 0.09, 0), mF, seg=9, rot=[0, 0, 90],
                  uv={"scale": [3, 1]}),
              sphere(0.085, (0.31, 0.09, 0), mF, seg=6),
              sphere(0.085, (-0.31, 0.09, 0), mF, seg=6))
        r.lod([cyl(0.085, 0.085, 0.62, (0, 0.09, 0), mF, seg=6, rot=[0, 0, 90])],
              [cyl(0.085, 0.085, 0.62, (0, 0.09, 0), mF, seg=4, rot=[0, 0, 90])])
    return r


OUT += [
    bolster("furniture.bedding.bolster.long.a", "Bolster Gadda (long)",
            "Reference: the gadda — long round bolster 190 dia x 1300mm in block-print "
            "cotton; backrest on diwans and charpais across Rajasthan."),
    bolster("furniture.bedding.bolster.short.a", "Bolster (short)",
            "Short bolster 170x620mm — the reading pillow."),
]


# ================================================================ razai/gadda
def razai_stack(rid, label, note, rolled=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    mF = r.m(M(TEX["razai"], "#c9bfa8", 0.98))
    mF2 = r.m(M(TEX["razai"], "#8a3a34", 0.98))
    r.variants = [V("indigo_set", None, "#33527a"), V("madder_set", None, "#8a3a34"),
                  V("mustard_set", None, "#c9973a")]
    if rolled:
        parts = []
        positions = [(-0.20, 0.085, 0.02, 8), (0.02, 0.085, -0.05, -5),
                     (0.22, 0.085, 0.04, 14), (-0.06, 0.245, -0.02, 3)]
        for i, (px, py, pz, rot) in enumerate(positions):
            m = mF if i % 2 == 0 else mF2
            parts.append(cyl(0.075, 0.075, 0.52, (px, py, pz), m, seg=8, rot=[0, rot, 90],
                             uv={"scale": [3, 1]}))
        r.add(*parts)
        r.lod([cyl(0.075, 0.075, 0.52, (-0.10, 0.085, 0), mF, seg=6, rot=[0, 0, 90]),
               cyl(0.075, 0.075, 0.52, (0.12, 0.085, 0.02), mF2, seg=6, rot=[0, 6, 90])],
              [cyl(0.075, 0.075, 0.52, (0, 0.085, 0), mF, seg=4, rot=[0, 0, 90])])
    else:
        r.add(
            box(0.62, 0.09, 0.46, (0, 0.045, 0), mF, rot=[0, 3, 0], uv={"scale": [2, 2]}),
            box(0.58, 0.08, 0.42, (0.01, 0.13, 0.01), mF2, rot=[0, -5, 0],
                uv={"scale": [2, 2]}),
            box(0.54, 0.07, 0.38, (-0.01, 0.205, -0.01), mF, rot=[0, 8, 0],
                uv={"scale": [2, 2]}),
        )
        r.lod([box(0.62, 0.09, 0.46, (0, 0.045, 0), mF),
               box(0.58, 0.08, 0.42, (0.01, 0.13, 0.01), mF2)],
              [box(0.60, 0.22, 0.44, (0, 0.11, 0), mF)])
    return r


OUT += [
    razai_stack("furniture.bedding.razai.stack.a", "Razai Stack (folded quilts)",
                "Reference: the folded razai stack at the bed foot — hand-block-print "
                "cotton quilts folded into a rumpled pile; winters in Jaipur revolve "
                "around these."),
    razai_stack("furniture.bedding.razai.rolled.a", "Razai Rolls (stacked)",
                "Rolled razais stacked like logs in the almirah-corner — the summer "
                "storage mode.", rolled=True),
]


def gadda_floor(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding", "floor"], note)
    mF = r.m(M(TEX["razai"], "#c9bfa8", 0.98))
    r.variants = [V("indigo", None), V("madder", None), V("mustard", None)]
    r.add(
        box(0.90, 0.10, 1.85, (0, 0.05, 0), mF, uv={"scale": [3, 6]}),
        box(0.84, 0.045, 1.78, (0, 0.122, 0.01), mF, uv={"scale": [3, 6]}),
        box(0.86, 0.03, 0.06, (0, 0.14, 0.88), mF),   # rolled edge hint
    )
    r.lod([box(0.90, 0.14, 1.85, (0, 0.07, 0), mF)],
          [box(0.90, 0.14, 1.85, (0, 0.07, 0), mF)])
    return r


OUT += [
    gadda_floor("furniture.bedding.gadda.floor.a", "Floor Gadda Mattress",
                "Reference: the floor gadda — 900x1850x120mm cotton mattress laid "
                "directly on the floor for guests and winter sleeping; block-print "
                "cover with rolled edge."),
]


# ================================================================ carpets
def carpet(rid, label, note, kind="dhurrie_stripe", runner=False, round_rug=False):
    r = Recipe(rid, label, ["furniture", "interior", "rug"], note)
    if kind.startswith("dhurrie"):
        mF = r.m(M(TEX[kind], "#ffffff", 0.98))
        r.variants = [V("classic", None), V("faded", "#d9c9a8"), V("dusty", "#c9bfa8")]
    elif kind == "wool":
        mF = r.m(M(TEX["carpet_wool"], "#ffffff", 0.98))
        r.variants = [V("madder", None), V("faded_red", "#c99890"), V("navy", "#5a6a8a")]
    elif kind == "jaipur":
        mF = r.m(M(TEX["carpet_jaipur"], "#ffffff", 0.98))
        r.variants = [V("classic", None), V("aged", "#d9c0a8")]
    else:  # chataai plastic mat
        mF = r.m(M(TEX["formica"], "#d9a521", 0.6))
        r.variants = [V("marigold", None), V("red", "#c0392b"), V("green", "#3f7a4a"),
                      V("blue", "#2e5a8f")]
    if round_rug:
        r.add(cyl(0.75, 0.75, 0.012, (0, 0.006, 0), mF, seg=16, uv={"scale": [1, 1]}))
        r.lod([cyl(0.75, 0.75, 0.012, (0, 0.006, 0), mF, seg=10)],
              [cyl(0.75, 0.75, 0.012, (0, 0.006, 0), mF, seg=6)])
    elif runner:
        r.add(box(0.70, 0.015, 2.20, (0, 0.008, 0), mF))
        r.lod([box(0.70, 0.015, 2.20, (0, 0.008, 0), mF)],
              [box(0.70, 0.015, 2.20, (0, 0.008, 0), mF)])
    else:
        r.add(box(1.55, 0.015, 2.30, (0, 0.008, 0), mF))
        r.lod([box(1.55, 0.015, 2.30, (0, 0.008, 0), mF)],
              [box(1.55, 0.015, 2.30, (0, 0.008, 0), mF)])
    return r


OUT += [
    carpet("furniture.carpet.dhurrie.stripe.a", "Cotton Dhurrie (stripe)",
           "Reference: handwoven cotton dhurrie 5x7ft — the pan-Indian flatweave rug; "
           "SVG stripe bands in indigo/madder/marigold with weave texture. Used in "
           "every budget hotel and home."),
    carpet("furniture.carpet.dhurrie.diamond.a", "Cotton Dhurrie (diamond lattice)",
           "Dhurrie in the geometric diamond lattice print — Jaipur's signature "
           "flatweave pattern (SVG dhurrie_diamond_a).", kind="dhurrie_diamond"),
    carpet("furniture.carpet.dhurrie.round.a", "Round Dhurrie",
           "Round dhurrie 1.5m dia — under the tea table set.", kind="dhurrie_stripe",
           round_rug=True),
    carpet("furniture.carpet.wool.a", "Hand-Knotted Wool Carpet",
           "Reference: hand-knotted wool carpet 5x7ft, madder red with ivory motifs "
           "(Jaipur/Agra carpet belt); AI pile texture with worn patches."),
    carpet("furniture.carpet.wool.runner.a", "Wool Carpet Runner",
           "Carpet runner 700x2200 — the hallway strip.", kind="wool", runner=True),
    carpet("furniture.carpet.jaipur.gul.a", "Jaipur Gul Carpet (SVG medallion)",
           "Jaipur-style carpet with gul medallion and guard borders — crisp SVG "
           "design (carpet_jaipur_a) for graphic rug variety.", kind="jaipur"),
    carpet("furniture.carpet.mat.chataai.a", "Plastic Chataai Mat",
           "Reference: the plastic woven chataai mat — 700x2200mm, marigold/red/blue "
           "stripes; every Indian terrace and doorstep in monsoon.", kind="chataai",
           runner=True),
]


# ================================================================ cushions
def cushion_set(rid, label, note, kind="square"):
    r = Recipe(rid, label, ["furniture", "interior", "cushion"], note)
    if kind == "square":
        mF = r.m(mat_fabric("#c9973a", 0.95, tex="velvet"))
        r.variants = [V("mustard_set", None), V("indigo_set", "#3f4c74"),
                      V("brick_set", "#8a3a34"), V("mixed_set", "#d97b8f")]
        r.add(
            box(0.42, 0.15, 0.42, (-0.28, 0.092, 0), mF, rot=[0, -12, 4],
                uv={"scale": [1.5, 1.5]}),
            box(0.42, 0.15, 0.42, (0.24, 0.092, 0.05), mF, rot=[0, 14, -3],
                uv={"scale": [1.5, 1.5]}),
            box(0.40, 0.14, 0.40, (-0.05, 0.235, 0.10), mF, rot=[0, 4, 2],
                uv={"scale": [1.5, 1.5]}),
        )
        r.lod([box(0.42, 0.15, 0.42, (-0.26, 0.075, 0), mF),
               box(0.42, 0.15, 0.42, (0.24, 0.075, 0.04), mF)],
              [box(0.42, 0.15, 0.42, (0, 0.075, 0), mF)])
    elif kind == "round":
        mF = r.m(mat_fabric("#d97b8f", 0.95, tex="velvet"))
        r.variants = [V("jaipur_pink", None), V("teal", "#3f7f86"), V("cream", "#d9d2c0")]
        r.add(lathe([(0.0, 0.0), (0.22, 0.01), (0.235, 0.09), (0.20, 0.15),
                     (0.0, 0.165)], mat=mF, seg=10),
              lathe([(0.0, 0.0), (0.19, 0.01), (0.205, 0.08), (0.17, 0.13),
                     (0.0, 0.145)], pos=(0.16, 0.0, -0.10), mat=mF, seg=8))
        r.lod([lathe([(0.0, 0.0), (0.22, 0.01), (0.235, 0.09), (0.20, 0.15),
                      (0.0, 0.165)], mat=mF, seg=7)],
              [cyl(0.23, 0.21, 0.16, (0, 0.08, 0), mF, seg=6)])
    else:  # embroidered floor gaddi cushion
        mF = r.m(mat_fabric("#8a3a34", 0.95, tex="razai"))
        mB = r.m(mat_fabric("#c9973a", 0.95, tex="razai"))
        r.variants = [V("madder_mustard", None, None), V("indigo_pink", "#33527a", "#d97b8f"),
                      V("teal_cream", "#3f7f86", "#d9d2c0")]
        r.add(
            box(0.38, 0.14, 0.38, (-0.25, 0.07, 0.16), mF, rot=[0, -8, 0]),
            box(0.38, 0.14, 0.38, (0.27, 0.07, 0.20), mB, rot=[0, 10, 0]),
            box(0.60, 0.13, 0.34, (0.02, 0.065, -0.24), mF, rot=[0, 88, 0]),  # long gaddi
        )
        r.lod([box(0.38, 0.14, 0.38, (-0.24, 0.07, 0), mF),
               box(0.38, 0.14, 0.38, (0.26, 0.07, 0.06), mB)],
              [box(0.60, 0.14, 0.40, (0, 0.07, 0), mF)])
    return r


OUT += [
    cushion_set("furniture.cushion.floor.square.a", "Floor Cushion Set (square, velvet)",
                "Reference: mori-style floor cushions 420x420 — scattered on diwans and "
                "floors; velvet with a casual lean stack."),
    cushion_set("furniture.cushion.floor.round.a", "Floor Cushions (round, pair)",
                "Round tufted floor cushions — the meditation-corner pair.", kind="round"),
    cushion_set("furniture.cushion.floor.gaddi.a", "Gaddi Floor Cushions (block print)",
                "Long and square gaddi cushions in block print — the Rajasthani floor "
                "seating set that goes with the diwan.", kind="gaddi"),
]


# ================================================================ curtains
def curtain(rid, label, note, pair=False, color="#c9973a"):
    r = Recipe(rid, label, ["furniture", "interior", "curtain"], note)
    mF = r.m(M(TEX["curtain"], color, 0.92))
    mR = r.m(mat_steel("#b8a05e", 0.3, 0.9))  # brass rod
    r.variants = [V("mustard", None, None), V("indigo", "#33527a", None),
                  V("cream", "#d9d2c0", None), V("brick", "#8a3a34", None)]
    W, H = 1.10, 2.10
    r.add(
        cyl(0.014, 0.014, W + 0.30 if pair else W + 0.15, (0, H, 0.0), mR, seg=6,
            rot=[0, 0, 90]),
        sphere(0.025, ((W + 0.30 if pair else W + 0.15) / 2, H, 0), mR, seg=6, mirror="x"),
    )
    # gathered curtain: overlapping vertical panels with slight rot for fold feel
    if pair:
        for sx in (-0.28, 0.28):
            r.add(box(0.42, H - 0.06, 0.06, (sx - 0.06, (H - 0.06) / 2 + 0.02, 0.03), mF,
                      rot=[0, 6, 1], uv={"scale": [1, 4]}),
                  box(0.34, H - 0.10, 0.07, (sx + 0.05, (H - 0.10) / 2 + 0.02, -0.01), mF,
                      rot=[0, -8, -1.5], uv={"scale": [1, 4]}))
    else:
        r.add(box(0.85, H - 0.06, 0.06, (-0.10, (H - 0.06) / 2 + 0.02, 0.02), mF,
                  rot=[0, 7, 1], uv={"scale": [1, 4]}),
              box(0.55, H - 0.08, 0.07, (0.16, (H - 0.08) / 2 + 0.02, -0.02), mF,
                  rot=[0, -9, -2], uv={"scale": [1, 4]}))
    r.lod(
        [cyl(0.014, 0.014, W + 0.2, (0, H, 0), mR, seg=4, rot=[0, 0, 90]),
         box(1.0 if not pair else 1.40, H - 0.08, 0.08, (0, (H - 0.08) / 2, 0), mF)],
        [box(1.0 if not pair else 1.40, H, 0.10, (0, H / 2, 0), mF)],
    )
    return r


OUT += [
    curtain("furniture.curtain.panel.a", "Curtain Panel (single, gathered)",
            "Reference: cotton curtain panel 1100mm wide x 2100 drop on a brass rod; "
            "gathered folds via overlapping tilted panels. The drawing-room window "
            "dressing."),
    curtain("furniture.curtain.pair.a", "Curtain Pair (two panels)",
            "Two-panel curtains tied at the sides — the classic Indian window pair.",
            pair=True),
    curtain("furniture.curtain.door.a", "Door Curtain (long drop)",
            "Full door-height single curtain — the between-rooms privacy curtain "
            "(parde) of Indian homes.", color="#33527a"),
]
