#!/usr/bin/env python3
"""tables.py — W7 furniture: all tables (dining, study, tea, side, folding,
computer, trestle, bajot, console, nest, bar) + kids tables.

Real references:
  * dining 4-seater: 1100-1200 x 750-800mm top, H 750; 6-seater: 1500-1800 x 900
  * study table: 1100-1200 x 600 x 750; computer table 800-1000 x 550 x 750
  * tea table (center table): 900-1100 x 450-500 H
  * bajot: low Rajasthani seat table 400-600 x 250-350 H
  * folding table: steel X legs + ply top, 600x600x750
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, mat_glass, mat_mirror, pad_variants)
import math

OUT = []


def leg_turned(h, r, mat, seg=5):
    return lathe([(r * 0.6, 0.0), (r, h * 0.06), (r * 0.55, h * 0.2),
                  (r * 0.8, h * 0.32), (r * 0.5, h * 0.85), (r * 0.62, h)],
                 mat=mat, seg=seg)


# ================================================================ dining
def dining_table(rid, label, note, seats=4, top="wood", W=None, D=None):
    r = Recipe(rid, label, ["furniture", "interior", "dining", "table"], note)
    H = 0.75
    if top == "wood":
        mT = r.m(mat_wood("rosewood", "#7a4e30", 0.5))
    elif top == "marble":
        mT = r.m(M(TEX["marble"], "#ffffff", 0.35, 0.0))
    else:  # glass
        mT = r.m(mat_glass("#c8d8dc", 0.30))
    mF = r.m(mat_wood("rosewood", "#6e4226", 0.5))  # frame
    if top == "wood":
        r.variants = [V("sheesham", None, None), V("walnut", "#5a3a22", None),
                      V("teak", "#8a5a2e", None), V("painted_teal", "#3f7f86", None)]
    elif top == "marble":
        r.variants = [V("white_marble", None, "#6e4226"), V("green_frame", None, "#3f5a4a"),
                      V("black_frame", None, "#2c2c2e")]
    else:
        r.variants = [V("walnut_frame", None, "#5a3a22"), V("black_frame", None, "#2c2c2e"),
                      V("steel_frame", None, None)]
    if W is None:
        W = 1.15 if seats == 4 else 1.60
    D = D if D else (0.75 if seats == 4 else 0.90)
    if top == "glass":
        r.add(plane(W, D, (0, H, 0), mT, rot=[-90, 0, 0]))
        th = 0.0
    else:
        r.add(box(W, 0.04, D, (0, H - 0.02, 0), mT))
        r.add(box(W - 0.06, 0.02, D - 0.06, (0, H - 0.045, 0), mT))
        th = 0.0
    # apron + 4 turned legs
    r.add(box(W - 0.16, 0.07, 0.05, (0, H - 0.09, D / 2 - 0.10), mF),
          box(W - 0.16, 0.07, 0.05, (0, H - 0.09, -D / 2 + 0.10), mF))
    lx, lz = W / 2 - 0.09, D / 2 - 0.09
    r.add(leg_turned(0.66, 0.028, mF, seg=5).update if False else
          leg_turned(0.66, 0.028, mF, seg=5))  # placeholder replaced below
    r.parts.pop()  # remove placeholder single leg
    for dx, dz in ((-lx, lz), (lx, lz), (-lx, -lz), (lx, -lz)):
        lg = leg_turned(0.66, 0.028, mF, seg=5)
        lg["pos"] = [dx, 0, dz]
        r.add(lg)
    if seats == 6:
        r.add(box(0.05, 0.07, D - 0.16, (-W / 2 + 0.10, H - 0.09, 0), mF, mirror="x"))
    r.lod(
        [box(W, 0.05, D, (0, H - 0.025, 0), mT if top != "glass" else mF),
         box(0.06, 0.66, 0.06, (-lx, 0.33, lz), mF, mirror="x"),
         box(0.06, 0.66, 0.06, (-lx, 0.33, -lz), mF, mirror="x")],
        [box(W, 0.06, D, (0, H - 0.03, 0), mT if top != "glass" else mF),
         box(0.42 if seats == 4 else 0.60, 0.68, 0.42 if seats == 4 else 0.55,
            (0, 0.34, 0), mF)],
    )
    return r


OUT += [
    dining_table("furniture.table.dining4.wood.a", "Dining Table 4-Seater (sheesham)",
                 "Reference: sheesham 4-seater dining table, 1150x750mm top at 750mm H; "
                 "turned legs + apron. The standard Indian family dining table."),
    dining_table("furniture.table.dining4.wood.b", "Dining Table 4-Seater (square)",
                 "Square 4-seater (900x900) in darker walnut stain — compact flat "
                 "dining.", top="wood", W=0.90, D=0.90),
    dining_table("furniture.table.dining4.marble.a", "Dining Table (Makrana marble top)",
                 "Marble-top dining table — white Makrana top on sheesham frame; the "
                 "Rajasthani prestige piece (Makrana quarried 100km away).",
                 top="marble"),
    dining_table("furniture.table.dining4.glass.a", "Dining Table (glass top)",
                 "Tempered-glass-top dining table on dark wood frame — the 2010s "
                 "apartment upgrade.", top="glass"),
    dining_table("furniture.table.dining6.wood.a", "Dining Table 6-Seater (sheesham)",
                 "6-seater dining table 1600x900mm with side aprons — the joint-family "
                 "table.", seats=6),
    dining_table("furniture.table.dining6.marble.a", "Dining Table 6-Seater (marble)",
                 "6-seater with Makrana marble top on green-toned frame.",
                 seats=6, top="marble"),
    dining_table("furniture.table.dining6.glass.a", "Dining Table 6-Seater (glass)",
                 "6-seater glass-top on black frame.", seats=6, top="glass"),
]


def dining_table_folding(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "dining", "table", "folding"], note)
    mT = r.m(mat_wood("ply", "#c9a877", 0.65))
    mM = r.m(mat_painted_metal("#7a8288", 0.5, tex="paint_worn"))
    r.variants = [V("plywood", None, None), V("painted_teal", None, "#3f7f86"),
                  V("painted_pink", None, "#d97b8f")]
    W, D, H = 1.10, 0.70, 0.75
    r.add(
        box(W, 0.035, D, (0, H - 0.018, 0), mT),
        box(0.04, 0.70, 0.04, (-W / 2 + 0.07, 0.35, D / 2 - 0.06), mM, rot=[0, 0, 7],
            mirror="x"),
        box(0.04, 0.70, 0.04, (-W / 2 + 0.07, 0.35, -D / 2 + 0.06), mM, rot=[0, 0, -7],
            mirror="x"),
        box(0.62, 0.025, 0.04, (0, 0.22, 0), mM),
    )
    r.lod(
        [box(W, 0.045, D, (0, H - 0.022, 0), mT),
         box(0.05, 0.72, 0.05, (-W / 2 + 0.08, 0.36, D / 2 - 0.07), mM, rot=[0, 0, 7],
             mirror="x"),
         box(0.05, 0.72, 0.05, (-W / 2 + 0.08, 0.36, -D / 2 + 0.07), mM, rot=[0, 0, -7],
             mirror="x")],
        [box(W, 0.75, D, (0, 0.375, 0), mT)],
    )
    return r


OUT += [
    dining_table_folding("furniture.table.dining4.fold.a", "Folding Dining Table (ply top)",
                         "Reference: folding dining table — ply top on scuffed steel "
                         "X-legs, 1100x700x750; the shaadi/party extra table that "
                         "lives behind the almirah."),
]


# ================================================================ study
def study_table(rid, label, note, hutch=False, vintage=False, modern=False):
    r = Recipe(rid, label, ["furniture", "interior", "office", "study", "table"], note)
    tex = "teak_aged" if vintage else ("ply" if modern else "rosewood")
    color = "#7d5c38" if vintage else ("#c9a877" if modern else "#7a4e30")
    mT = r.m(mat_wood(tex, color, 0.7 if vintage else 0.5))
    mH = r.m(mat_wood(tex, color, 0.7 if vintage else 0.5))
    r.variants = [V("natural", None, None), V("walnut", "#5a3a22", "#5a3a22"),
                  V("white", "#e3ded2", "#e3ded2"), V("teal", "#3f7f86", "#3f7f86")]
    W, D, H = 1.20, 0.60, 0.75
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mT),                    # top
        box(0.50, 0.42, 0.50, (W / 2 - 0.28, 0.48, 0), mH),    # drawer pedestal body
        box(0.015, 0.36, 0.44, (W / 2 - 0.055, 0.50, 0), mH),      # side skin
        box(0.24, 0.012, 0.02, (W / 2 - 0.28, 0.62, 0.26), mH),    # drawer face 1
        box(0.24, 0.012, 0.02, (W / 2 - 0.28, 0.44, 0.26), mH),    # drawer face 2
        cyl(0.008, 0.008, 0.10, (W / 2 - 0.28, 0.62, 0.27), mH, seg=4, rot=[90, 0, 0]),
        cyl(0.008, 0.008, 0.10, (W / 2 - 0.28, 0.44, 0.27), mH, seg=4, rot=[90, 0, 0]),
        box(0.05, H, 0.05, (-W / 2 + 0.04, H / 2, D / 2 - 0.04), mH, mirror="x"),
        box(0.05, H, 0.05, (-W / 2 + 0.04, H / 2, -D / 2 + 0.04), mH, mirror="x"),
        box(0.05, 0.70, 0.05, (W / 2 - 0.06, 0.35, D / 2 - 0.04), mH, mirror="z"),
    )
    if hutch:
        r.add(
            box(0.80, 0.025, 0.28, (-0.14, 1.08, -0.14), mH),      # hutch shelf
            box(0.80, 0.025, 0.28, (-0.14, 0.88, -0.14), mH),
            box(0.03, 0.24, 0.28, (-0.54, 0.98, -0.14), mH, mirror="x"),
        )
    if vintage:
        r.add(box(0.44, 0.008, 0.02, (W / 2 - 0.28, 0.53, 0.26), mH))  # reeded drawer line
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mT),
         box(0.50, 0.44, 0.50, (W / 2 - 0.28, 0.48, 0), mH),
         box(0.05, H, 0.05, (-W / 2 + 0.04, H / 2, D / 2 - 0.04), mH, mirror="x"),
         box(0.05, H, 0.05, (-W / 2 + 0.04, H / 2, -D / 2 + 0.04), mH, mirror="x")],
        [box(W, 0.75, D, (0, 0.375, 0), mT)],
    )
    return r


OUT += [
    study_table("furniture.table.study.a", "Study Table (with drawers)",
                "Reference: study table 1200x600x750mm with 2-drawer pedestal — the "
                "student's table of every Indian home; homework and exam-prep station."),
    study_table("furniture.table.study.b", "Study Table (with hutch shelf)",
                "Study table with overhead hutch — books above, knees below; the "
                "board-exam command center.", hutch=True),
    study_table("furniture.table.study.c", "Study Table (vintage teak)",
                "Vintage aged-teak study table with reeded drawers — the grandfather's "
                "writing desk.", vintage=True),
    study_table("furniture.table.study.d", "Study Table (modern ply)",
                "Modern bare-plywood study table — the flat-pack generation.", modern=True),
]


def computer_table(rid, label, note, corner=False):
    r = Recipe(rid, label, ["furniture", "interior", "office", "computer", "table"], note)
    mT = r.m(mat_wood("ply", "#b8905c", 0.6))
    mM = r.m(mat_painted_metal("#5a5e62", 0.5, tex="paint_worn"))
    r.variants = [V("maple", None, None), V("walnut", "#6e4a2e", None),
                  V("white", "#e3ded2", None)]
    W, D, H = (1.20, 0.60, 0.75) if corner else (0.90, 0.55, 0.74)
    r.add(
        box(W, 0.028, D, (0, H - 0.014, 0), mT),
        box(W - 0.20, 0.024, 0.30, (0, H - 0.05, -D / 2 + 0.18), mT),  # keyboard tray
        box(W - 0.10, 0.025, 0.24, (0, 0.42, -D / 2 + 0.14), mT),      # CPU shelf
        box(0.04, H - 0.03, 0.04, (-W / 2 + 0.04, (H - 0.03) / 2, -D / 2 + 0.04), mM,
            mirror="x"),
        box(0.04, H - 0.03, 0.04, (-W / 2 + 0.04, (H - 0.03) / 2, D / 2 - 0.05), mM,
            mirror="x"),
    )
    if corner:
        r.add(box(W - 0.10, 0.025, 0.26, (0, 1.06, -D / 2 + 0.16), mT),  # monitor loft
              box(0.04, 0.30, 0.04, (-W / 2 + 0.04, 0.90, -D / 2 + 0.06), mM, mirror="x"))
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mT),
         box(0.04, H, 0.04, (-W / 2 + 0.04, H / 2, -D / 2 + 0.04), mM, mirror="x"),
         box(0.04, H, 0.04, (-W / 2 + 0.04, H / 2, D / 2 - 0.05), mM, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mT)],
    )
    return r


OUT += [
    computer_table("furniture.table.computer.a", "Computer Table (keyboard tray)",
                   "Reference: computer table 900x550x740 with pull-out keyboard tray "
                   "and CPU shelf — the 2000s PC desk of every Indian home."),
    computer_table("furniture.table.computer.b", "Computer Table (corner loft)",
                   "Corner computer table with monitor loft shelf — gaming/work "
                   "station variant.", corner=True),
]


# ================================================================ tea tables
def tea_table(rid, label, note, kind="wood", round_top=False):
    r = Recipe(rid, label, ["furniture", "interior", "living", "table"], note)
    H = 0.46
    if kind == "wood":
        mT = r.m(mat_wood("rosewood", "#7a4e30", 0.5))
        r.variants = [V("sheesham", None, None), V("walnut", "#5a3a22", None),
                      V("teak", "#8a5a2e", None), V("painted_teal", "#3f7f86", None)]
    elif kind == "marble":
        mT = r.m(M(TEX["marble"], "#ffffff", 0.35, 0.0))
        r.variants = [V("marble", None, None), V("green", None, "#3f5a4a")]
    elif kind == "glass":
        mT = r.m(mat_glass("#c8d8dc", 0.30))
        r.variants = [V("glass_walnut", None, None), V("glass_black", None, "#2c2c2e")]
    else:  # nesting
        mT = r.m(mat_wood("ply", "#c9a877", 0.6))
        r.variants = [V("maple", None, None), V("walnut", "#6e4a2e", None)]
    mF = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    if round_top:
        r.add(cyl(0.42, 0.42, 0.035, (0, H - 0.018, 0), mT, seg=14),
              cyl(0.06, 0.075, H - 0.05, (0, (H - 0.05) / 2, 0), mF, seg=8),
              cyl(0.20, 0.22, 0.03, (0, 0.015, 0), mF, seg=10))
        r.lod([cyl(0.42, 0.42, 0.04, (0, H - 0.02, 0), mT, seg=10),
               cyl(0.07, 0.08, H - 0.05, (0, (H - 0.05) / 2, 0), mF, seg=6)],
              [cyl(0.42, 0.40, H, (0, H / 2, 0), mT, seg=6)])
    else:
        W, D = 1.05, 0.55
        if kind == "glass":
            r.add(plane(W, D, (0, H, 0), mT, rot=[-90, 0, 0]))
        else:
            r.add(box(W, 0.035, D, (0, H - 0.018, 0), mT))
        r.add(box(W - 0.14, 0.025, 0.04, (0, 0.24, D / 2 - 0.14), mF),
              box(W - 0.14, 0.025, 0.04, (0, 0.24, -D / 2 + 0.14), mF),
              box(0.04, H - 0.04, 0.04, (-W / 2 + 0.06, (H - 0.04) / 2, D / 2 - 0.07),
                  mF, mirror="x"),
              box(0.04, H - 0.04, 0.04, (-W / 2 + 0.06, (H - 0.04) / 2, -D / 2 + 0.07),
                  mF, mirror="x"))
        r.lod(
            [box(W, 0.04, D, (0, H - 0.02, 0), mT if kind != "glass" else mF),
             box(0.04, H, 0.04, (-W / 2 + 0.06, H / 2, D / 2 - 0.07), mF, mirror="x"),
             box(0.04, H, 0.04, (-W / 2 + 0.06, H / 2, -D / 2 + 0.07), mF, mirror="x")],
            [box(W, 0.50, D, (0, 0.25, 0), mT if kind != "glass" else mF)],
        )
    return r


OUT += [
    tea_table("furniture.table.tea.wood.a", "Tea Table (wood, shelf)",
              "Reference: center table 1050x550x460mm with lower shelf — chai glasses "
              "and remote live here; the living-room anchor."),
    tea_table("furniture.table.tea.glass.a", "Tea Table (glass top)",
              "Glass-top center table on wood frame — the 2010s drawing room.", kind="glass"),
    tea_table("furniture.table.tea.marble.a", "Tea Table (marble inlay top)",
              "Marble-top tea table — the Rajasthani premium variant.", kind="marble"),
    tea_table("furniture.table.tea.round.a", "Tea Table (round pedestal)",
              "Round pedestal tea table 840 dia — compact center table.", round_top=True),
]


def nest_tables(rid, label, note, count=2):
    r = Recipe(rid, label, ["furniture", "interior", "living", "table", "nest"], note)
    mT = r.m(mat_wood("ply", "#c9a877", 0.6))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e"), V("white", "#e3ded2")]
    parts = []
    sizes = [(0.50, 0.48), (0.38, 0.42), (0.28, 0.36)][:count]
    for i, (w, h) in enumerate(sizes):
        x = -0.16 + i * 0.18
        parts += [
            box(w, 0.025, w * 0.62, (x, h - 0.012, i * -0.08), mT),
            box(0.025, h - 0.03, 0.025, (x - w / 2 + 0.02, (h - 0.03) / 2,
                i * -0.08 + w * 0.31 - 0.02), mT, mirror="x"),
            box(0.025, h - 0.03, 0.025, (x - w / 2 + 0.02, (h - 0.03) / 2,
                i * -0.08 - w * 0.31 + 0.02), mT, mirror="x"),
        ]
    r.add(*parts)
    r.lod([box(0.50, 0.025, 0.32, (-0.16, 0.468, 0), mT),
           box(0.38, 0.025, 0.24, (0.02, 0.408, -0.08), mT)] if count == 2 else
          [box(0.50, 0.025, 0.32, (-0.16, 0.468, 0), mT),
           box(0.28, 0.025, 0.18, (0.20, 0.348, -0.16), mT)],
          [box(0.54, 0.025, 0.36, (0, 0.45, -0.05), mT)])
    return r


OUT += [
    nest_tables("furniture.table.nest.a", "Nesting Tables (pair)",
                "Nesting table pair — slide-out extra surfaces for guests."),
    nest_tables("furniture.table.nest.b", "Nesting Tables (set of 3)",
                "Three-deep nesting set — the full drawing-room slide-out fleet.",
                count=3),
]


# ================================================================ side tables
def side_table(rid, label, note, drawers=1, round_top=False, cane=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "side", "table"], note)
    if cane:
        mT = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0))
        mF = r.m(mat_wood("teak_b", "#a8814e", 0.55))
        r.variants = [V("natural", None, None), V("honey", None, "#e0b877"),
                      V("walnut", None, "#7a5a34")]
    else:
        mT = r.m(mat_wood("rosewood", "#7a4e30", 0.5))
        mF = mT
        r.variants = [V("sheesham", None), V("walnut", "#5a3a22"),
                      V("painted_teal", "#3f7f86"), V("painted_pink", "#d97b8f")]
    H = 0.58
    W = 0.46
    if round_top:
        r.add(cyl(0.23, 0.23, 0.03, (0, H - 0.015, 0), mF, seg=12),
              cyl(0.028, 0.028, H - 0.05, (0, (H - 0.05) / 2, 0), mF, seg=6),
              cyl(0.14, 0.16, 0.025, (0, 0.012, 0), mF, seg=8))
    else:
        r.add(box(W, 0.03, W, (0, H - 0.015, 0), mT))
        if drawers:
            for i in range(drawers):
                y = H - 0.075 - i * 0.13
                r.add(box(W - 0.08, 0.115, 0.015, (0, y, W / 2 - 0.02), mF),
                      cyl(0.007, 0.007, 0.08, (0, y, W / 2 - 0.012), mF, seg=4,
                          rot=[90, 0, 0]))
            r.add(box(W - 0.06, H - 0.08 - drawers * 0.13 + 0.13, 0.40,
                      (0, (H - 0.08 - drawers * 0.13 + 0.13) / 2 + 0.06, 0), mF))
        else:
            r.add(box(W - 0.10, 0.02, W - 0.10, (0, 0.24, 0), mT))  # lower shelf
        r.add(box(0.035, H - 0.04, 0.035, (-W / 2 + 0.03, (H - 0.04) / 2, W / 2 - 0.03),
                  mF, mirror="x"),
              box(0.035, H - 0.04, 0.035, (-W / 2 + 0.03, (H - 0.04) / 2, -W / 2 + 0.03),
                  mF, mirror="x"))
        if cane:
            r.add(plane(W - 0.14, 0.16, (0, 0.32, W / 2 - 0.005), mT))
    r.lod(
        [box(W, 0.04, W, (0, H - 0.02, 0), mT),
         box(0.04, H, 0.04, (-W / 2 + 0.03, H / 2, W / 2 - 0.03), mF, mirror="x"),
         box(0.04, H, 0.04, (-W / 2 + 0.03, H / 2, -W / 2 + 0.03), mF, mirror="x")],
        [box(W, H, W, (0, H / 2, 0), mT)],
    )
    return r


OUT += [
    side_table("furniture.table.side.drawer.a", "Side Table (single drawer)",
               "Reference: bedside table 460x460x580mm with one drawer — nightstand "
               "duty: phone charger, glasses, water steel glass."),
    side_table("furniture.table.side.drawer.b", "Side Table (three drawers)",
               "Three-drawer bedside chest on legs — the bigger nightstand.", drawers=3),
    side_table("furniture.table.side.shelf.a", "Side Table (open shelf)",
               "Open-shelf side table — books and the water bottle below.", drawers=0),
    side_table("furniture.table.side.round.a", "Side Table (round pedestal)",
               "Round pedestal side table — slim corner filler.", round_top=True),
    side_table("furniture.table.side.cane.a", "Side Table (cane shelf)",
               "Cane-front side table — matches the cane chair sets.", cane=True),
]


# ================================================================ bajot
def bajot(rid, label, note, carved=False, round_top=False, nested=False, inlay=False):
    r = Recipe(rid, label, ["furniture", "interior", "heritage", "bajot"], note)
    mW = r.m(mat_wood("teak_a" if carved else "teak_b",
                      "#8a5a2e" if carved else "#9a7448", 0.55))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.35, 0.85))
    r.variants = [V("teak", None, None), V("dark_teak", "#5a3a22", None),
                  V("painted_maroon", "#8a3a34", None), V("painted_teal", "#3f7f86", None)]
    H = 0.30
    W = 0.42 if not nested else 0.36
    if round_top:
        r.add(cyl(0.24, 0.24, 0.03, (0, H - 0.015, 0), mW, seg=12),
              cyl(0.03, 0.038, H - 0.05, (0, (H - 0.05) / 2, 0), mW, seg=6),
              cyl(0.14, 0.17, 0.028, (0, 0.014, 0), mW, seg=9))
    else:
        r.add(box(W, 0.032, W, (0, H - 0.016, 0), mW),
              box(0.04, H - 0.05, 0.04, (-W / 2 + 0.03, (H - 0.05) / 2, W / 2 - 0.03),
                  mW, mirror="x"),
              box(0.04, H - 0.05, 0.04, (-W / 2 + 0.03, (H - 0.05) / 2, -W / 2 + 0.03),
                  mW, mirror="x"),
              box(W - 0.10, 0.02, 0.02, (0, 0.12, W / 2 - 0.06), mW),
              box(W - 0.10, 0.02, 0.02, (0, 0.12, -W / 2 + 0.06), mW))
    if carved:
        r.add(box(W + 0.02, 0.018, 0.025, (0, H + 0.008, W / 2), mW),
              box(W + 0.02, 0.018, 0.025, (0, H + 0.008, -W / 2), mW),
              box(0.025, 0.018, W - 0.02, (W / 2, H + 0.008, 0), mW),
              box(0.025, 0.018, W - 0.02, (-W / 2, H + 0.008, 0), mW))
    if inlay:
        r.add(box(W - 0.16, 0.006, 0.02, (0, H + 0.003, 0), mBr),
              box(0.02, 0.006, W - 0.16, (0, H + 0.003, 0), mBr))
    if nested:  # a pair: big + small tucked at the corner
        w2 = 0.26
        r.add(box(w2, 0.028, w2, (W / 2 + 0.02 + w2 / 2 - 0.04, 0.24 - 0.014, -W / 2 - 0.02 - w2 / 2 + 0.05), mW),
              box(0.032, 0.21, 0.032, (W / 2 + 0.02 + w2 / 2 - 0.04 - w2 / 2 + 0.016, 0.115,
                  -W / 2 - 0.02 - w2 / 2 + 0.05 + w2 / 2 - 0.016), mW, mirror="x"),
              box(0.032, 0.21, 0.032, (W / 2 + 0.02 + w2 / 2 - 0.04 - w2 / 2 + 0.016, 0.115,
                  -W / 2 - 0.02 - w2 / 2 + 0.05 - w2 / 2 + 0.016), mW, mirror="x"))
    r.lod(
        [box(W, 0.04, W, (0, H - 0.02, 0), mW),
         box(0.04, H - 0.05, 0.04, (-W / 2 + 0.03, (H - 0.05) / 2, W / 2 - 0.03), mW,
             mirror="x"),
         box(0.04, H - 0.05, 0.04, (-W / 2 + 0.03, (H - 0.05) / 2, -W / 2 + 0.03), mW,
             mirror="x")],
        [box(W, H, W, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bajot("furniture.table.bajot.a", "Bajot (plain low table)",
          "Reference: bajot/patla — the low Rajasthani table 420x420x300mm; puja "
          "thalis, tea trays and offerings live on bajots in every Jaipur home."),
    bajot("furniture.table.bajot.b", "Bajot (carved edge)",
          "Carved-edge bajot with molded trim — the function-honour version.", carved=True),
    bajot("furniture.table.bajot.c", "Bajot (brass inlay)",
          "Bajot with brass cross inlay on the top — the heritage craft piece.",
          carved=True, inlay=True),
    bajot("furniture.table.bajot.round.a", "Bajot (round pedestal)",
          "Round bajot on turned pedestal — the mandir-room variant.", round_top=True),
    bajot("furniture.table.bajot.nest.a", "Bajot Pair (nested)",
          "Big bajot with its small partner tucked at the corner — how they stack "
          "against walls.", nested=True),
]


# ============================================================ console/trestle
def console_table(rid, label, note, behind_sofa=False):
    r = Recipe(rid, label, ["furniture", "interior", "living", "console"], note)
    mT = r.m(mat_wood("rosewood", "#7a4e30", 0.5))
    r.variants = [V("sheesham", None), V("walnut", "#5a3a22"),
                  V("painted_teal", "#3f7f86"), V("painted_pink", "#d97b8f")]
    W, D, H = (1.30, 0.35, 0.80) if behind_sofa else (1.00, 0.32, 0.85)
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mT),
        box(W - 0.12, 0.02, D - 0.10, (0, 0.35, 0), mT),
        box(0.04, H - 0.04, 0.04, (-W / 2 + 0.05, (H - 0.04) / 2, D / 2 - 0.05), mT,
            mirror="x"),
        box(0.04, H - 0.04, 0.04, (-W / 2 + 0.05, (H - 0.04) / 2, -D / 2 + 0.05), mT,
            mirror="x"),
    )
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mT),
         box(0.04, H, 0.04, (-W / 2 + 0.05, H / 2, D / 2 - 0.05), mT, mirror="x"),
         box(0.04, H, 0.04, (-W / 2 + 0.05, H / 2, -D / 2 + 0.05), mT, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mT)],
    )
    return r


OUT += [
    console_table("furniture.table.console.a", "Console Table (hallway)",
                 "Reference: console table 1000x320x850 with lower shelf — against the "
                 "hallway wall with keys and photo frames."),
    console_table("furniture.table.console.b", "Console Table (behind sofa)",
                  "Longer 1300mm console for behind-the-sofa placement.", behind_sofa=True),
]


def trestle_table(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "table", "trestle"], note)
    mT = r.m(mat_wood("ply", "#c9a877", 0.65))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e")]
    W, D, H = 1.60, 0.75, 0.75
    r.add(
        box(W, 0.035, D, (0, H - 0.018, 0), mT),
        box(0.06, 0.70, 0.05, (-W / 2 + 0.18, 0.35, 0), mT, rot=[0, 0, 8], mirror="x"),
        box(0.05, 0.70, 0.06, (-W / 2 + 0.18, 0.35, -0.20), mT, rot=[8, 0, 0]),
        box(0.05, 0.70, 0.06, (-W / 2 + 0.18, 0.35, 0.20), mT, rot=[-8, 0, 0]),
        box(0.05, 0.70, 0.06, (W / 2 - 0.18, 0.35, -0.20), mT, rot=[8, 0, 0]),
        box(0.05, 0.70, 0.06, (W / 2 - 0.18, 0.35, 0.20), mT, rot=[-8, 0, 0]),
        box(0.05, 0.06, 0.44, (-W / 2 + 0.18, 0.16, 0), mT, mirror="x"),  # cross brace
    )
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mT),
         box(0.06, 0.70, 0.06, (-W / 2 + 0.18, 0.35, 0), mT, rot=[0, 0, 8], mirror="x"),
         box(0.06, 0.70, 0.06, (0, 0.35, 0), mT)],
        [box(W, H, D, (0, H / 2, 0), mT)],
    )
    return r


OUT += [
    trestle_table("furniture.table.trestle.a", "Trestle Table (A-frame legs)",
                 "Reference: trestle table 1600x750x750 — ply top on splayed A-frame "
                 "trestle legs; studio/cafe shared table."),
]


# ================================================================ bar cabinet
def bar_cabinet(rid, label, note, glass_front=True):
    r = Recipe(rid, label, ["furniture", "interior", "living", "bar"], note)
    mW = r.m(mat_wood("rosewood", "#5a3a22", 0.5))
    mG = r.m(mat_glass("#c8d8dc", 0.30))
    mB = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.8))
    r.variants = [V("walnut", None, None, None), V("black", "#2c2c2e", None, None),
                  V("teak", "#8a5a2e", None, None)]
    W, H, D = 0.90, 0.95, 0.40
    r.add(
        box(W, H - 0.10, 0.35, (0, (H - 0.10) / 2 + 0.10, 0), mW),     # body
        box(W - 0.06, 0.025, D - 0.06, (0, H - 0.045, 0.02), mW),      # counter top
        box(W - 0.06, 0.02, 0.30, (0, 0.45, -0.01), mW),               # mid shelf
        box(W - 0.06, 0.02, 0.30, (0, 0.24, -0.01), mW),               # lower shelf
        box(0.05, 0.10, 0.05, (-W / 2 + 0.05, 0.05, D / 2 - 0.06), mW, mirror="x"),
        box(0.05, 0.10, 0.05, (-W / 2 + 0.05, 0.05, -D / 2 + 0.06), mW, mirror="x"),
    )
    if glass_front:
        r.add(plane(W - 0.16, 0.36, (0, 0.70, D / 2 - 0.02), mG),
              plane(W - 0.16, 0.28, (0, 0.34, D / 2 - 0.02), mG))
    # bottles hint (brass-capped cylinders on the counter)
    r.add(cyl(0.018, 0.022, 0.16, (-0.20, H + 0.035, 0.02), mB, seg=5),
          cyl(0.016, 0.020, 0.13, (0.14, H + 0.02, 0.02), mB, seg=5))
    r.lod(
        [box(W, H - 0.10, 0.36, (0, (H - 0.10) / 2 + 0.10, 0), mW),
         box(W - 0.06, 0.03, D, (0, H - 0.04, 0.01), mW),
         cyl(0.02, 0.024, 0.16, (-0.20, H + 0.035, 0.02), mB, seg=4),
         box(0.05, 0.10, 0.05, (-W / 2 + 0.05, 0.05, D / 2 - 0.06), mW, mirror="x")],
        [box(W, H, 0.40, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bar_cabinet("furniture.table.bar.a", "Bar Cabinet (glass doors)",
                "Reference: the Indian home bar cabinet 900x400x950mm — walnut body, "
                "glass doors, brass rail; 'only for guests' since 1992."),
    bar_cabinet("furniture.table.bar.b", "Bar Cabinet (open shelves)",
                "Open-shelf bar unit — the modern display-your-bottles variant.",
                glass_front=False),
]


# ================================================================ kids
def kids_table(rid, label, note, with_chair=False):
    r = Recipe(rid, label, ["furniture", "interior", "kids"], note)
    mT = r.m(mat_plastic("#d9a521", 0.45))
    r.variants = [V("yellow", None), V("red", "#c0392b"), V("blue", "#2e5a8f"),
                  V("green", "#3f7a4a"), V("pink", "#d97b8f")]
    H = 0.48
    r.add(
        box(0.60, 0.03, 0.60, (0, H - 0.015, 0), mT),
        box(0.04, H - 0.04, 0.04, (-0.25, (H - 0.04) / 2, 0.25), mT, mirror="x"),
        box(0.04, H - 0.04, 0.04, (-0.25, (H - 0.04) / 2, -0.25), mT, mirror="x"),
    )
    if with_chair:
        r.add(
            box(0.28, 0.025, 0.28, (-0.42, 0.26, 0.18), mT, rot=[0, 14, 0]),
            box(0.26, 0.24, 0.025, (-0.50, 0.39, 0.04), mT, rot=[0, 14, -8]),
            box(0.03, 0.25, 0.03, (-0.50, 0.125, 0.24), mT, rot=[0, 14, 0]),
            box(0.03, 0.25, 0.03, (-0.36, 0.125, 0.10), mT, rot=[0, 14, 0]),
        )
    r.lod(
        [box(0.60, 0.04, 0.60, (0, H - 0.02, 0), mT),
         box(0.04, H, 0.04, (-0.25, H / 2, 0.25), mT, mirror="x"),
         box(0.04, H, 0.04, (-0.25, H / 2, -0.25), mT, mirror="x")] +
        ([box(0.28, 0.30, 0.28, (-0.44, 0.26, 0.14), mT)] if with_chair else []),
        [box(0.60, H, 0.60, (0, H / 2, 0), mT)] +
        ([box(0.30, 0.32, 0.30, (-0.44, 0.27, 0.14), mT)] if with_chair else []),
    )
    return r


OUT += [
    kids_table("furniture.table.kids.a", "Kids Plastic Table",
               "Reference: kids' plastic activity table 600x600x480 — homework, "
               "drawing, and dhal-bhat missions."),
    kids_table("furniture.table.kids.b", "Kids Table + Chair Set",
               "Table with its matching little chair pulled up — the complete kids' "
               "corner.", with_chair=True),
]
