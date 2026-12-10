#!/usr/bin/env python3
"""stools.py — W7 furniture: stools, moras, patas, chowkis.

Real references:
  * wooden turn-leg stool — 300-380mm top, 450mm H (the kitchen/dhaba staple)
  * plastic stool — Supreme/Nilkamal 330-460mm, molded ridged top
  * steel counter stool — 650-750mm with footring
  * mora — traditional woven cotton-rope stool, 260-350mm H, the Rajasthani classic
  * pata — low floor seating board with legs (15-20cm H)
  * chowki — low wooden seat for prayers/elders, 25-35cm H
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, FABRIC_VARIANTS, PAINTED_WOOD_VARIANTS,
                    pad_variants)
import math

OUT = []


# ---------------------------------------------------------------- wood stools
def stool_wood_round(rid, label, note, n_legs=4, aged=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "stool", "wood"], note)
    mW = r.m(mat_wood("teak_aged" if aged else "teak_b", "#7d5c38" if aged else "#9a7448",
                      0.75 if aged else 0.55))
    r.variants = [V("natural", None), V("walnut", "#6e4a2e"), V("painted_teal", "#3f7f86"),
                  V("painted_pink", "#d97b8f"), V("black", "#3a3430")]
    top = lathe([(0.0, 0.0), (0.16, 0.005), (0.165, 0.02), (0.155, 0.03)],
                pos=(0, 0.42, 0), mat=mW, seg=10)
    r.add(top)
    if n_legs == 3:
        for k in range(3):
            a = math.radians(k * 120 - 90)
            r.add(cyl(0.017, 0.024, 0.43, (0.11 * math.cos(a), 0.215, 0.11 * math.sin(a)),
                      mW, seg=6, rot=[0, 0, 8 if math.cos(a) > 0 else -8]))
    else:
        for dx, dz in ((-0.115, 0.115), (0.115, 0.115), (-0.115, -0.115), (0.115, -0.115)):
            r.add(cyl(0.016, 0.023, 0.43, (dx, 0.215, dz), mW, seg=6,
                      rot=[0, 0, -3 if dx > 0 else 3]))
    # side stretchers (the classic H)
    r.add(cyl(0.009, 0.009, 0.23, (0, 0.20, 0.115), mW, seg=4, rot=[0, 0, 90]))
    r.add(cyl(0.009, 0.009, 0.23, (0, 0.20, -0.115), mW, seg=4, rot=[0, 0, 90]))
    r.add(cyl(0.009, 0.009, 0.23, (0.115, 0.20, 0), mW, seg=4, rot=[90, 0, 0]))
    r.add(cyl(0.009, 0.009, 0.23, (-0.115, 0.20, 0), mW, seg=4, rot=[90, 0, 0]))
    r.lod(
        [lathe([(0.0, 0.0), (0.16, 0.005), (0.165, 0.02), (0.155, 0.03)], pos=(0, 0.42, 0), mat=mW, seg=7),
         cyl(0.018, 0.024, 0.43, (-0.115, 0.215, 0.115), mW, seg=4, mirror="x"),
         cyl(0.018, 0.024, 0.43, (-0.115, 0.215, -0.115), mW, seg=4, mirror="x")],
        [cyl(0.16, 0.155, 0.45, (0, 0.225, 0), mW, seg=5)],
    )
    return r


OUT += [
    stool_wood_round("furniture.stool.wood.round.a", "Wooden Round Stool (4-leg)",
                     "Reference: turn-leg teak stool, 330mm top x 450mm H — the Indian "
                     "kitchen/dhaba staple; H-stretchers make it survive decades."),
    stool_wood_round("furniture.stool.wood.round.b", "Wooden Round Stool (3-leg, aged)",
                     "Three-legged milking stool in aged teak — the village classic; "
                     "tripod never wobbles on uneven floors.", n_legs=3, aged=True),
]


def stool_wood_square(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "stool", "wood"], note)
    mW = r.m(mat_wood("rosewood", "#8a5a36", 0.5))
    r.variants = [V("natural", None), V("walnut", "#5a3a22"), V("painted_teal", "#3f7f86"),
                  V("painted_mustard", "#c9973a")]
    r.add(
        box(0.34, 0.035, 0.34, (0, 0.435, 0), mW),
        box(0.36, 0.02, 0.36, (0, 0.462, 0), mW),
        box(0.045, 0.43, 0.045, (-0.135, 0.215, 0.135), mW),
        box(0.045, 0.43, 0.045, (0.135, 0.215, 0.135), mW),
        box(0.045, 0.43, 0.045, (-0.135, 0.215, -0.135), mW),
        box(0.045, 0.43, 0.045, (0.135, 0.215, -0.135), mW),
        box(0.27, 0.03, 0.03, (0, 0.22, 0.135), mW),
        box(0.27, 0.03, 0.03, (0, 0.22, -0.135), mW),
    )
    r.lod(
        [box(0.34, 0.05, 0.34, (0, 0.44, 0), mW),
         box(0.05, 0.43, 0.05, (-0.135, 0.215, 0.135), mW, mirror="x"),
         box(0.05, 0.43, 0.05, (-0.135, 0.215, -0.135), mW, mirror="x")],
        [box(0.34, 0.46, 0.34, (0, 0.23, 0), mW)],
    )
    return r


OUT += [
    stool_wood_square("furniture.stool.wood.square.a", "Wooden Square Stool",
                      "Reference: square sheesham stool 340x340x460mm, nailed corner "
                      "joints — furniture-market budget seating."),
]


# -------------------------------------------------------------- plastic stools
def stool_plastic(rid, label, note, square=False, tall=False, color="#2e5a8f"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "stool", "plastic"], note)
    mP = r.m(mat_plastic(color, 0.45))
    r.variants = [V("blue", None), V("red", "#c0392b"), V("green", "#3f7a4a"),
                  V("pink", "#d97b8f"), V("white", "#e8e2d0"), V("yellow", "#d9a521")]
    h = 0.66 if tall else 0.45
    tw = 0.32 if square else 0.31
    if square:
        top = box(tw, 0.035, tw, (0, h - 0.018, 0), mP)
    else:
        top = lathe([(0.0, 0.0), (0.15, 0.008), (0.145, 0.03)], pos=(0, h - 0.03, 0),
                    mat=mP, seg=9)
    r.add(top)
    # molded legs: 4 splayed columns + ring foot (legs run into the seat pan)
    for dx, dz in ((-0.11, 0.11), (0.11, 0.11), (-0.11, -0.11), (0.11, -0.11)):
        r.add(box(0.035, h - 0.005, 0.05, (dx, (h - 0.005) / 2, dz), mP,
                  rot=[0, 0, -3.5 if dx > 0 else 3.5]))
    r.add(cyl(0.10, 0.115, 0.03, (0, 0.045, 0), mP, seg=9))          # molded base ring
    r.add(cyl(0.062, 0.062, 0.02, (0, h - 0.055, 0), mP, seg=8))      # top under-mold
    r.lod(
        [box(0.31, 0.05, 0.31, (0, h - 0.025, 0), mP),
         box(0.04, h - 0.06, 0.05, (-0.11, (h - 0.06) / 2, 0.1), mP, mirror="x"),
         box(0.04, h - 0.06, 0.05, (-0.11, (h - 0.06) / 2, -0.1), mP, mirror="x")],
        [cyl(0.15, 0.13, h, (0, h / 2, 0), mP, seg=5)],
    )
    return r


OUT += [
    stool_plastic("furniture.stool.plastic.round.a", "Plastic Stool (round)",
                  "Reference: Supreme/Nilkamal molded PP stool, 310mm top x 450mm H, "
                  "75kg-rated; the single most common seat in Indian homes — kitchen, "
                  "terrace, shop. Ring foot + splayed columns mirror the real mold."),
    stool_plastic("furniture.stool.plastic.square.a", "Plastic Stool (square)",
                  "Square-top molded stool, 320x320x450mm; nests with the round one in "
                  "every Jaipur kirana shop.", square=True),
    stool_plastic("furniture.stool.plastic.tall.a", "Plastic Counter Stool (tall)",
                  "Tall molded counter stool 660mm — chai stall / kitchen counter "
                  "perch.", tall=True),
]


# --------------------------------------------------------------- steel stools
def stool_steel(rid, label, note, footring=True, color="#8b939a"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "stool", "metal"], note)
    mM = r.m(mat_painted_metal(color, 0.5))
    mS = r.m(mat_steel("#c8ccd0", 0.3, 0.9))
    r.variants = [V("grey", None, None), V("black", "#2c2c2e", None),
                  V("maroon", "#7a2e2e", None), V("cream_top", None, "#d9d2c0")]
    h = 0.68
    r.add(
        cyl(0.155, 0.155, 0.045, (0, h - 0.022, 0), mM, seg=10),     # seat pan
        cyl(0.165, 0.165, 0.015, (0, h - 0.008, 0), mM, seg=10),     # seat rim
        cyl(0.022, 0.022, h - 0.06, (0, (h - 0.06) / 2 + 0.05, 0), mS, seg=8),  # center post (into pan)
        lathe([(0.028, 0.0), (0.085, 0.006), (0.13, 0.028), (0.125, 0.052),
               (0.055, 0.082), (0.03, 0.095)], mat=mM, seg=8),        # flared base
    )
    if footring:
        r.add(cyl(0.135, 0.135, 0.018, (0, 0.24, 0), mM, seg=10, capped=False))
    r.lod(
        [cyl(0.16, 0.16, 0.05, (0, h - 0.025, 0), mM, seg=7),
         cyl(0.024, 0.024, h - 0.05, (0, (h - 0.05) / 2, 0), mS, seg=6),
         lathe([(0.03, 0.0), (0.10, 0.01), (0.13, 0.05), (0.05, 0.09)], mat=mM, seg=6)],
        [cyl(0.15, 0.16, h, (0, h / 2, 0), mM, seg=5)],
    )
    return r


OUT += [
    stool_steel("furniture.stool.steel.counter.a", "Steel Counter Stool (with footring)",
                "Reference: lab/clinic steel stool, 310mm pan x 680mm H on 4-star base "
                "with footring; powder-coated, survives everything."),
    stool_steel("furniture.stool.steel.counter.b", "Steel Stool (basic, no ring)",
                "The bare version — school lab and hospital corridor issue.", footring=False),
]


# ------------------------------------------------------------------ mora
def mora(rid, label, note, tall=False, weathered=False):
    """The mora: woven cotton-rope stool, Rajasthan's native seat."""
    r = Recipe(rid, label, ["furniture", "interior", "seating", "mora", "heritage"], note)
    mW = r.m(mat_wood("teak_aged" if weathered else "teak_b",
                      "#8a6a42" if weathered else "#a8814e", 0.7 if weathered else 0.55))
    mR = r.m(M(TEX["jute"], "#d9c9a5", 0.95, 0.0))
    r.variants = [V("natural", None, None), V("dark_weave", None, "#b8a06a"),
                  V("red_weave", None, "#c98868"), V("blue_weave", None, "#8a9ab0")]
    h = 0.34 if tall else 0.27
    # woven top: interlaced straps in 2 directions (rope weave look)
    parts = []
    for i in range(-3, 4):
        t = i * 0.045
        if abs(t) < 0.17:
            parts.append(box(0.035, 0.02, 0.34, (t, h - 0.01, 0), mR))   # strap along Z
    for i in range(-3, 4):
        t = i * 0.045
        if abs(t) < 0.17:
            parts.append(box(0.34, 0.022, 0.035, (0, h - 0.008, t), mR)) # strap along X
    r.add(*parts)
    # splayed wooden legs, joined by a cross rope ring
    for dx, dz in ((-0.12, 0.12), (0.12, 0.12), (-0.12, -0.12), (0.12, -0.12)):
        r.add(cyl(0.02, 0.028, h, (dx, h / 2, dz), mW, seg=5,
                  rot=[0, 0, -9 if dx > 0 else 9]))
    r.add(cyl(0.145, 0.145, 0.014, (0, 0.12, 0), mR, seg=8, capped=False))  # rope ring
    r.lod(
        [box(0.33, 0.035, 0.33, (0, h - 0.017, 0), mR),
         cyl(0.02, 0.028, h, (-0.12, h / 2, 0.12), mW, seg=4, mirror="x"),
         cyl(0.02, 0.028, h, (-0.12, h / 2, -0.12), mW, seg=4, mirror="x")],
        [cone(0.19, h, (0, h / 2, 0), mR, seg=5)],
    )
    return r


OUT += [
    mora("furniture.stool.mora.a", "Mora Woven Stool (classic)",
         "Reference: the Rajasthani mora — 4 splayed teak legs, cotton/jute rope "
         "interlace top, 270mm H; the original portable seat of courtyards and shops. "
         "Weave = 14 crossing straps over the frame; rope ring ties the legs."),
    mora("furniture.stool.mora.b", "Mora Woven Stool (tall)",
         "Taller mora (340mm) used at tea stalls and verandahs.", tall=True),
    mora("furniture.stool.mora.c", "Mora Woven Stool (weathered)",
         "A mora after monsoons on a rooftop: greyed teak, jute gone loose and dusty.",
         weathered=True),
]


# ------------------------------------------------------------------ pata
def pata(rid, label, note, cushion=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "pata", "floor"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.6))
    mats = [mW]
    r.variants = [V("natural", None), V("painted_teal", "#3f7f86"),
                  V("painted_pink", "#d97b8f"), V("painted_mustard", "#c9973a")]
    r.add(
        box(0.44, 0.025, 0.30, (0, 0.165, 0), mW),          # seat board
        box(0.44, 0.02, 0.26, (0, 0.185, 0.02), mW),        # bevel top hint
        box(0.04, 0.15, 0.04, (-0.18, 0.075, 0.10), mW),
        box(0.04, 0.15, 0.04, (0.18, 0.075, 0.10), mW),
        box(0.04, 0.15, 0.04, (-0.18, 0.075, -0.10), mW),
        box(0.04, 0.15, 0.04, (0.18, 0.075, -0.10), mW),
        box(0.32, 0.015, 0.02, (0, 0.10, 0.11), mW),        # cross braces
        box(0.32, 0.015, 0.02, (0, 0.10, -0.11), mW),
    )
    if cushion:
        mC = r.m(mat_fabric("#c9973a", 0.95, tex="velvet"))
        r.variants = [V("natural", None, "#c9973a"), V("indigo_pad", None, "#3f4c74"),
                      V("brick_pad", None, "#8a3a34"), V("cream_pad", None, "#d9d2c0")]
        r.add(box(0.42, 0.05, 0.28, (0, 0.21, 0), mC),
              box(0.40, 0.02, 0.26, (0, 0.243, 0), mC))
    r.lod(
        [box(0.44, 0.045, 0.30, (0, 0.175, 0), mW),
         box(0.04, 0.15, 0.04, (-0.18, 0.075, 0.10), mW, mirror="x"),
         box(0.04, 0.15, 0.04, (-0.18, 0.075, -0.10), mW, mirror="x")],
        [box(0.44, 0.20, 0.30, (0, 0.10, 0), mW)],
    )
    return r


OUT += [
    pata("furniture.stool.pata.a", "Pata Floor Seat Board",
         "Reference: the pata — low wooden seating board (440x300mm, 180mm H) used "
         "for elders, kitchen work and prayers across Rajasthan; stacks against the "
         "wall when not needed."),
    pata("furniture.stool.pata.b", "Pata Floor Seat (with cushion)",
         "Pata with a tied gaddi cushion — the comfortable version for long sitting.",
         cushion=True),
]


# ------------------------------------------------------------------ chowki
def chowki(rid, label, note, carved=False, puja=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "chowki", "heritage"], note)
    mW = r.m(mat_wood("teak_a" if carved else "teak_b",
                      "#8a5a2e" if carved else "#9a7448", 0.55))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.35, 0.85))
    r.variants = [V("natural", None, None), V("dark_teak", "#5a3a22", None),
                  V("painted_red", "#8a3a34", None), V("painted_teal", "#3f7f86", None)]
    h = 0.30
    r.add(
        box(0.40, 0.035, 0.40, (0, h - 0.018, 0), mW),
        box(0.42, 0.018, 0.42, (0, h + 0.008, 0), mW),
        box(0.05, h - 0.05, 0.05, (-0.155, (h - 0.05) / 2, 0.155), mW),
        box(0.05, h - 0.05, 0.05, (0.155, (h - 0.05) / 2, 0.155), mW),
        box(0.05, h - 0.05, 0.05, (-0.155, (h - 0.05) / 2, -0.155), mW),
        box(0.05, h - 0.05, 0.05, (0.155, (h - 0.05) / 2, -0.155), mW),
        box(0.31, 0.025, 0.025, (0, 0.09, 0.155), mW),
        box(0.31, 0.025, 0.025, (0, 0.09, -0.155), mW),
    )
    if carved:  # edge molding + corner bosses
        r.add(
            box(0.44, 0.02, 0.03, (0, h + 0.028, 0.20), mW),
            box(0.44, 0.02, 0.03, (0, h + 0.028, -0.20), mW),
            box(0.03, 0.02, 0.37, (0.205, h + 0.028, 0), mW),
            box(0.03, 0.02, 0.37, (-0.205, h + 0.028, 0), mW),
        )
    if puja:  # small kalash finial for prayer use
        r.add(cone(0.022, 0.05, (0, h + 0.05, 0), mBr, seg=6),
              sphere(0.014, (0, h + 0.088, 0), mBr, seg=6))
    r.lod(
        [box(0.40, 0.05, 0.40, (0, h - 0.025, 0), mW),
         box(0.05, h - 0.05, 0.05, (-0.155, (h - 0.05) / 2, 0.155), mW, mirror="x"),
         box(0.05, h - 0.05, 0.05, (-0.155, (h - 0.05) / 2, -0.155), mW, mirror="x")],
        [box(0.42, h, 0.42, (0, h / 2, 0), mW)],
    )
    return r


OUT += [
    chowki("furniture.stool.chowki.a", "Wooden Chowki (low seat)",
           "Reference: chowki — the low square seat (400x400x300mm) of elders, "
           "students and shopkeepers; the classic teak construction with cross braces."),
    chowki("furniture.stool.chowki.b", "Carved Chowki (molded edge)",
           "Chowki with molded edge trim — the seating of honour at functions; teak "
           "carving suggested by edge moldings.", carved=True),
    chowki("furniture.stool.chowki.puja.a", "Puja Chowki (with kalash finial)",
           "Chowki used at the home mandir — brass kalash finial on carved top; "
           "Part-2 agents pair it with the mandir objects.", carved=True, puja=True),
]
