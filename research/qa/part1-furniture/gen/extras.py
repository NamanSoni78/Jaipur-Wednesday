#!/usr/bin/env python3
"""extras.py — W7 furniture: the second wave of honest variants, reusing the
family builders from the other modules. Every entry is a real object found in
Indian homes: armchairs, four-poster bed, exam-hall writing-pad chair, canvas
cots, jali room dividers, steel office cabinets, dressed beds, step ladder,
drying stand, gadda stack, and more.
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, extrude,
                    mx, M, V, TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, mat_glass, mat_mirror, pad_variants,
                    FABRIC_VARIANTS, LEATHER_VARIANTS, MONOBLOCK_COLORS,
                    STEEL_ALMIRAH_VARIANTS)
import math

import chairs
import stools
import sofas
import beds
import bedding
import tables
import storage
import decor

OUT = []


# ============================================================ armchairs (gap!)
def armchair(rid, label, note, fabric=True, wingback=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "armchair"], note)
    if fabric:
        mF = r.m(mat_fabric("#b8a88f", 0.95))
        r.variants = pad_variants(FABRIC_VARIANTS, 2)
    else:
        mF = r.m(M(TEX["leather"], "#c9a67e", 0.55))
        r.variants = pad_variants(LEATHER_VARIANTS, 2)
    mW = r.m(mat_wood("teak_b", "#7a5230", 0.5))
    W, D, H = 0.85, 0.85, 1.0 if wingback else 0.85
    seat_h, back_t = 0.42, 0.18
    r.add(
        lathe([(0.015, 0.0), (0.024, 0.02), (0.017, 0.09), (0.023, 0.115),
               (0.015, 0.135)], pos=(-W / 2 + 0.08, 0, D / 2 - 0.10), mat=mW, seg=4,
              mirror="x"),
        lathe([(0.015, 0.0), (0.024, 0.02), (0.017, 0.09), (0.023, 0.115),
               (0.015, 0.135)], pos=(-W / 2 + 0.08, 0, -D / 2 + 0.10), mat=mW, seg=4,
              mirror="x"),
        box(W - 0.06, 0.22, D - 0.06, (0, 0.27, 0), mF),
        box(0.52, 0.16, 0.56, (0, 0.475, 0.05), mF),
        box(0.48, 0.045, 0.52, (0, 0.563, 0.04), mF),
        box(W - 0.06, H - seat_h - 0.22, back_t, (0, seat_h + 0.22 + (H - seat_h - 0.22) / 2,
               -D / 2 + back_t / 2 + 0.04), mF),
        box(0.50, 0.38, 0.12, (0, 0.62, -D / 2 + 0.30), mF, rot=[-8, 0, 0]),
        box(0.16, 0.34, D - 0.08, (-W / 2 + 0.09, seat_h + 0.17, 0), mF, mirror="x"),
        box(0.19, 0.06, D - 0.04, (-W / 2 + 0.10, seat_h + 0.40, 0), mF, mirror="x"),
    )
    if wingback:
        # wings sweep from arm tops up along the backrest sides
        r.add(box(0.06, 0.42, 0.24, (-W / 2 + 0.10, H - 0.21, -D / 2 + 0.22), mF,
                  rot=[0, 32, 6], mirror="x"))
    r.lod(
        [box(W - 0.06, 0.24, D - 0.06, (0, 0.28, 0), mF),
         box(W - 0.06, H - seat_h - 0.22, back_t, (0, 0.60, -D / 2 + 0.13), mF),
         box(0.16, 0.36, D - 0.08, (-W / 2 + 0.09, 0.60, 0), mF, mirror="x")],
        [box(W - 0.06, 0.24, D - 0.06, (0, 0.28, 0), mF),
         box(W - 0.06, 0.50, back_t, (0, 0.62, -D / 2 + 0.13), mF),
         box(0.18, 0.46, D - 0.06, (-W / 2 + 0.10, 0.56, 0), mF, mirror="x")],
    )
    return r


OUT += [
    armchair("furniture.chair.armchair.fabric.a", "Fabric Armchair",
             "Reference: classic Indian armchair 850x850x850mm — the drawing-room "
             "corner chair that goes with the 3-seater set."),
    armchair("furniture.chair.armchair.leather.a", "Leatherette Armchair",
             "Leatherette armchair — the office-cabin companion seat.", fabric=False),
    armchair("furniture.chair.armchair.wing.a", "Wingback Armchair (heritage)",
             "Wingback armchair with swept side wings — the reading chair by the "
             "window.", fabric=True, wingback=True),
]


# exam-hall writing-pad chair (very Indian)
def exam_chair(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "folding", "institution"], note)
    mF = r.m(mat_wood("ply", "#c9a877", 0.65))
    mM = r.m(mat_painted_metal("#5a5e62", 0.5, tex="paint_worn"))
    r.variants = [V("ply_grey", None, None), V("ply_blue", None, "#2e5a8f"),
                  V("ply_maroon", None, "#7a2e2e")]
    r.add(
        box(0.04, 0.44, 0.04, (-0.19, 0.22, 0.16), mM),
        box(0.04, 0.44, 0.04, (0.19, 0.22, 0.16), mM),
        box(0.04, 0.40, 0.04, (-0.19, 0.20, -0.16), mM, rot=[4, 0, 0]),
        box(0.04, 0.40, 0.04, (0.19, 0.20, -0.16), mM, rot=[4, 0, 0]),
        box(0.40, 0.03, 0.36, (0, 0.435, 0), mF),                 # seat
        box(0.34, 0.26, 0.022, (0, 0.60, -0.135), mF, rot=[-10, 0, 0]),  # backrest
        box(0.32, 0.025, 0.24, (0.02, 0.585, -0.005), mF, rot=[0, -30, 12]),  # writing pad!
        box(0.04, 0.26, 0.04, (0.16, 0.50, 0.02), mM, rot=[0, 0, -10]),  # pad arm
    )
    r.lod(
        [box(0.40, 0.04, 0.36, (0, 0.44, 0), mF),
         box(0.34, 0.26, 0.04, (0, 0.60, -0.13), mF, rot=[-10, 0, 0]),
         box(0.34, 0.025, 0.24, (0.02, 0.585, 0.0), mF, rot=[0, -25, 10]),
         box(0.04, 0.44, 0.04, (-0.19, 0.22, 0.16), mM, mirror="x")],
        [box(0.42, 0.04, 0.38, (0, 0.44, 0), mF),
         box(0.36, 0.34, 0.05, (0, 0.62, -0.12), mF, rot=[-10, 0, 0])],
    )
    return r


OUT += [
    exam_chair("furniture.chair.exam.pad.a", "Exam-Hall Chair (writing pad)",
               "Reference: the writing-pad armchair of Indian exam halls, colleges "
               "and coaching centres (Kota factory special) — ply seat + swing-out "
               "writing tablet on a steel frame."),
]


# ============================================================ four-poster bed
def four_poster(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "heritage",
                            "four-poster"], note, klass="detail")
    mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.55))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("teak", None, None), V("dark", "#5a3a22", None),
                  V("white_wash", "#d9cdb4", None)]
    W, L = 1.55, 2.05
    post_h = 2.0
    # 4 tall posts with finials
    for px, pz in ((-W / 2 + 0.05, -L / 2 + 0.05), (W / 2 - 0.05, -L / 2 + 0.05),
                   (-W / 2 + 0.05, L / 2 - 0.05), (W / 2 - 0.05, L / 2 - 0.05)):
        r.add(cyl(0.032, 0.040, post_h, (px, post_h / 2, pz), mW, seg=6),
              sphere(0.045, (px, post_h + 0.02, pz), mW, seg=6))
    # canopy rails
    r.add(box(W - 0.06, 0.07, 0.05, (0, post_h - 0.10, -L / 2 + 0.05), mW),
          box(W - 0.06, 0.07, 0.05, (0, post_h - 0.10, L / 2 - 0.05), mW),
          box(0.05, 0.07, L - 0.06, (-W / 2 + 0.05, post_h - 0.10, 0), mW, mirror="x"))
    # frame + mattress
    r.add(
        box(W - 0.10, 0.22, L - 0.16, (0, 0.28, 0), mW, uv={"scale": [3, 5]}),
        box(W - 0.16, 0.06, L - 0.24, (0, 0.42, 0), mW),
        box(W - 0.22, 0.20, L - 0.30, (0, 0.55, 0), mF, uv={"scale": [2, 4]}),
        box(W - 0.28, 0.05, L - 0.36, (0, 0.675, 0), mF, uv={"scale": [2, 4]}),
    )
    r.lod(
        [cyl(0.034, 0.042, post_h, (-W / 2 + 0.05, post_h / 2, -L / 2 + 0.05), mW,
             seg=4, mirror="x"),
         cyl(0.034, 0.042, post_h, (-W / 2 + 0.05, post_h / 2, L / 2 - 0.05), mW,
             seg=4, mirror="x"),
         box(W - 0.06, 0.09, 0.06, (0, post_h - 0.10, -L / 2 + 0.05), mW, mirror="z"),
         box(0.06, 0.09, L - 0.06, (-W / 2 + 0.05, post_h - 0.10, 0), mW, mirror="x"),
         box(W - 0.10, 0.50, L - 0.14, (0, 0.35, 0), mW),
         box(W - 0.22, 0.24, L - 0.30, (0, 0.56, 0), mF)],
        [box(W, 2.0, 0.09, (0, 1.0, -L / 2 + 0.05), mW, mirror="z"),
         box(0.09, 2.0, L, (-W / 2 + 0.05, 1.0, 0), mW, mirror="x"),
         box(W - 0.10, 0.55, L - 0.14, (0, 0.33, 0), mW)],
    )
    return r


OUT += [
    four_poster("furniture.bed.fourposter.a", "Four-Poster Bed (canopy rails)",
                "Reference: the Rajput four-poster (char-palang) — 1550x2050 with "
                "2m turned posts, ball finials and canopy rails for monsoon curtains. "
                "Class detail for the post geometry."),
]


# ============================================================ canvas cots
def canvas_cot(rid, label, note, folding=True):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "cot", "canvas"], note)
    mM = r.m(mat_painted_metal("#6e8a52", 0.5, tex="paint_worn"))
    mC = r.m(mat_fabric("#c9bfa8", 0.98))
    r.variants = [V("green_canvas", None, None), V("grey_canvas", "#8b939a", None),
                  V("maroon_canvas", "#7a2e2e", None), V("chipped_rust", "#8a6a4e", None)]
    W, L, H = 0.85, 1.90, 0.42
    r.add(
        box(0.04, 0.34, 0.04, (-W / 2 + 0.04, 0.17, L / 2 - 0.04), mM, rot=[0, 0, 6],
            mirror="x"),
        box(0.04, 0.34, 0.04, (-W / 2 + 0.04, 0.17, -L / 2 + 0.04), mM, rot=[0, 0, -6],
            mirror="x"),
        box(W - 0.04, 0.035, 0.04, (0, 0.34, L / 2 - 0.04), mM),
        box(W - 0.04, 0.035, 0.04, (0, 0.34, -L / 2 + 0.04), mM),
        box(W - 0.10, 0.045, L - 0.12, (0, 0.34, 0), mC, uv={"scale": [2, 4]}),  # canvas deck
        box(W - 0.04, 0.02, 0.05, (0, 0.10, 0), mM),  # X brace
    )
    r.lod(
        [box(0.04, 0.36, 0.04, (-W / 2 + 0.04, 0.18, L / 2 - 0.05), mM, rot=[0, 0, 6],
             mirror="x"),
         box(0.04, 0.36, 0.04, (-W / 2 + 0.04, 0.18, -L / 2 + 0.05), mM, rot=[0, 0, -6],
             mirror="x"),
         box(W - 0.08, 0.05, L - 0.10, (0, 0.345, 0), mC)],
        [box(W - 0.04, 0.06, L - 0.06, (0, 0.35, 0), mC),
         box(0.05, 0.36, 0.05, (-W / 2 + 0.05, 0.18, 0), mM, rot=[0, 0, 6], mirror="x")],
    )
    return r


OUT += [
    canvas_cot("furniture.bed.cot.canvas.a", "Canvas Cot (army style)",
               "Reference: the canvas army cot — 850x1900x420 steel X-frame with "
               "stretched canvas deck; the guest overflow bed that lives folded "
               "behind the almirah."),
    canvas_cot("furniture.bed.cot.canvas.b", "Canvas Cot (chipped, rusted)",
               "The same cot after a decade: chipped green paint, rust at the "
               "folding joints.", folding=False),
]


# ============================================================ jali room divider
def room_divider(rid, label, note, jali=True):
    r = Recipe(rid, label, ["furniture", "interior", "divider", "heritage"], note,
               klass="detail")
    mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.6))
    if jali:
        mJ = r.m(M("samples/jaali_lattice_cutout", "#e3d6b8", 0.85, 0.0,
                   alphaTest=0.5, side="double"))
        r.variants = [V("teak_cream", None, None), V("dark", "#5a3a22", None),
                      V("teal", "#3f7f86", None), V("maroon", "#8a3a34", None)]
    else:
        mJ = r.m(mat_fabric("#8a3a34", 0.95, tex="razai"))
        r.variants = [V("madder", None, None), V("indigo", None, "#33527a"),
                      V("mustard", None, "#c9973a")]
    H = 1.72
    panel_w = 0.42
    for k in range(4):
        a = (k - 1.5) * 16  # zigzag fold
        x = (k - 1.5) * (panel_w + 0.01)
        r.add(
            box(0.035, H, 0.035, (x - panel_w / 2 + 0.017, H / 2, 0), mW, rot=[0, a, 0]),
            box(0.035, H, 0.035, (x + panel_w / 2 - 0.017, H / 2, 0), mW, rot=[0, a, 0]),
            plane(panel_w - 0.06, H - 0.18, (x, H / 2, 0), mJ, rot=[0, a, 0]),
        )
    # top + bottom rails per panel
    for k in range(4):
        a = (k - 1.5) * 16
        x = (k - 1.5) * (panel_w + 0.01)
        r.add(box(panel_w, 0.06, 0.03, (x, H - 0.04, 0), mW, rot=[0, a, 0]),
              box(panel_w, 0.06, 0.03, (x, 0.05, 0), mW, rot=[0, a, 0]))
    r.lod(
        [box(0.44, H, 0.03, (-0.43, H / 2, 0.10), mW, rot=[0, -24, 0], mirror="x"),
         plane(0.36, H - 0.18, (-0.43, H / 2, 0.10), mJ, rot=[0, -24, 0], mirror="x"),
         box(0.44, H, 0.03, (0, H / 2, -0.05), mW)],
        [box(1.70, H, 0.08, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    room_divider("furniture.divider.jali.a", "Jali Room Divider (4-fold)",
                 "Reference: the 4-fold jaali room divider — pierced lattice panels "
                 "in teak frames, zigzag-folded to stand; separates drawing room "
                 "from dining in old Jaipur homes. Reuses samples/jaali_lattice_cutout "
                 "as real alpha cutouts. Class detail for the fold panels."),
    room_divider("furniture.divider.fabric.a", "Fabric Room Divider (4-fold)",
                 "Fabric-panel room divider in block print — the budget cousin."),
]


# ============================================================ office cabinets
def office_cabinet(rid, label, note, steel=True, n=3):
    r = Recipe(rid, label, ["furniture", "interior", "office", "cabinet"], note)
    if steel:
        mM = r.m(mat_painted_metal("#8b939a", 0.5, tex="scuff"))
        mH = r.m(mat_steel("#c8ccd0", 0.3, 0.9))
        r.variants = [V("grey", None, None), V("cream", "#d9d2c0", None),
                      V("green", "#4a6b50", None)]
    else:
        mM = r.m(mat_wood("ply", "#b8905c", 0.6))
        mH = r.m(mat_steel("#b8a05e", 0.35, 0.85))
        r.variants = [V("maple", None, None), V("walnut", "#6e4a2e", None)]
    W, D, H = 0.45, 0.55, 0.40 * n + 0.10
    r.add(
        box(W, 0.025, D, (0, H - 0.012, 0), mM),
        box(W, 0.025, D, (0, 0.012, 0), mM),
        box(0.02, H, D, (-W / 2 + 0.01, H / 2, 0), mM),
        box(0.02, H, D, (W / 2 - 0.01, H / 2, 0), mM),
        box(W - 0.02, H - 0.04, 0.015, (0, H / 2, -D / 2 + 0.008), mM),
    )
    for i in range(n):
        y = 0.05 + 0.40 * i + 0.20
        r.add(box(W - 0.06, 0.34, 0.02, (0, y, D / 2 - 0.005), mM),
              box(0.14, 0.025, 0.025, (0, y, D / 2 + 0.01), mH),
              box(W - 0.10, 0.20, 0.012, (0, y, D / 2 + 0.003), mM))  # label plate
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mM),
         box(W - 0.06, 0.02, 0.03, (0, H / 2, D / 2), mH)],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    office_cabinet("furniture.office.cabinet.steel.a", "Steel File Cabinet (3-drawer)",
                   "Reference: steel office filing cabinet 450x550x1300, 3 full-width "
                   "drawers with label plates — the government-office backbone."),
    office_cabinet("furniture.office.cabinet.steel.b", "Steel File Cabinet (2-drawer)",
                   "Desk-side 2-drawer file cabinet.", n=2),
    office_cabinet("furniture.office.cabinet.wood.a", "Office Pedestal (wood, 3-drawer)",
                   "Wooden under-desk pedestal — 3 drawers on casters, tucks under "
                   "the study table.", steel=False),
]


# ============================================================ dressed beds
def dressed_bed(rid, label, note, double=True):
    """Ready-dressed bed: mattress + printed sheet + pillows + folded razai."""
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "dressed"], note)
    mW = r.m(mat_wood("teak_aged", "#7d5c38", 0.7))
    mF = r.m(M(TEX["quilt"], "#f2eee2", 0.92))
    mS = r.m(M(TEX["bedsheet"], "#ffffff", 0.92))
    mP = r.m(mat_fabric("#f2eee2", 0.95, tex="razai"))
    mR = r.m(M(TEX["razai"], "#8a3a34", 0.98))
    r.variants = [V("floral_madder", None, None, "#ffffff", None, "#8a3a34"),
                  V("floral_indigo", None, None, "#ffffff", "#5a6a8a", "#33527a"),
                  V("plain_mustard", None, None, "#e8dcb8", "#c9973a", "#a8862e")]
    W, L = (1.5, 2.0) if double else (0.95, 1.95)
    hb_h = 0.85
    r.add(
        # frame
        box(0.09, 0.22, L - 0.20, (-W / 2 + 0.045, 0.28, 0), mW),
        box(0.09, 0.22, L - 0.20, (W / 2 - 0.045, 0.28, 0), mW),
        box(W - 0.10, hb_h - 0.10, 0.06, (0, hb_h / 2 + 0.05, -L / 2 + 0.06), mW),
        box(W - 0.04, 0.10, 0.05, (0, hb_h - 0.02, -L / 2 + 0.055), mW),
        box(0.09, 0.28, 0.09, (-W / 2 + 0.045, 0.14, -L / 2 + 0.09), mW, mirror="x"),
        box(0.09, 0.28, 0.09, (-W / 2 + 0.045, 0.14, L / 2 - 0.09), mW, mirror="x"),
        # mattress + sheet
        box(W - 0.14, 0.18, L - 0.28, (0, 0.51, 0), mF, uv={"scale": [2, 4]}),
        box(W - 0.12, 0.045, L - 0.26, (0, 0.622, 0.01), mS, uv={"scale": [2, 4]}),
        # pillows
        box(0.44, 0.12, 0.62, (-W / 4 - 0.06, 0.71, -L / 2 + 0.46), mP, rot=[0, 2, -3]),
        box(0.44, 0.12, 0.62, (W / 4 + 0.06, 0.71, -L / 2 + 0.46), mP, rot=[0, -3, 2]),
        # folded razai at the foot
        box(W - 0.22, 0.09, 0.42, (0, 0.685, L / 2 - 0.32), mR, rot=[0, 2, 0],
            uv={"scale": [2, 1]}),
    )
    r.lod(
        [box(W, 0.30, L - 0.18, (0, 0.30, 0), mW),
         box(W - 0.10, hb_h - 0.10, 0.08, (0, hb_h / 2 + 0.05, -L / 2 + 0.08), mW),
         box(W - 0.14, 0.22, L - 0.28, (0, 0.52, 0), mS)],
        [box(W, 0.32, L - 0.12, (0, 0.32, 0), mW),
         box(W - 0.06, hb_h, 0.12, (0, hb_h / 2, -L / 2 + 0.10), mW),
         box(W - 0.14, 0.22, L - 0.26, (0, 0.55, 0), mS)],
    )
    return r


OUT += [
    dressed_bed("furniture.bed.dressed.double.a", "Dressed Double Bed (floral sheet)",
                "Ready-dressed double bed: frame + quilted mattress + printed "
                "bedsheet + pillow pair + folded razai at the foot. The complete "
                "bedroom hero piece for Part-2 — one placement, full room read."),
    dressed_bed("furniture.bed.dressed.single.a", "Dressed Single Bed",
                "Single-bed version of the dressed bed — the kids' room / PG room "
                "ready piece.", double=False),
]


# ============================================================ household steps
def step_ladder(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "utility", "ladder"], note)
    mA = r.m(mat_painted_metal("#b8b0a4", 0.45, tex="steel_brush"))
    r.variants = [V("silver", None), V("grey", "#8b939a"), V("green", "#4a6b50")]
    H = 1.45
    r.add(
        box(0.045, H, 0.045, (-0.24, H / 2, 0.10), mA, rot=[0, 0, 4]),
        box(0.045, H, 0.045, (0.24, H / 2, 0.10), mA, rot=[0, 0, -4]),
        box(0.045, H - 0.15, 0.045, (-0.20, (H - 0.15) / 2, -0.12), mA, rot=[0, 0, -3]),
        box(0.045, H - 0.15, 0.045, (0.20, (H - 0.15) / 2, -0.12), mA, rot=[0, 0, 3]),
    )
    for i in range(4):
        y = 0.28 + i * 0.30
        r.add(box(0.42, 0.028, 0.10, (0, y, 0.08 - i * 0.015), mA))
    # top platform + tool tray hint
    r.add(box(0.34, 0.03, 0.22, (0, H - 0.02, 0.02), mA))
    r.lod(
        [box(0.045, H, 0.045, (-0.22, H / 2, 0.0), mA, rot=[0, 0, 4], mirror="x"),
         box(0.44, 0.035, 0.24, (0, H - 0.05, 0.0), mA),
         box(0.42, 0.03, 0.12, (0, 0.60, 0.0), mA)],
        [box(0.50, H, 0.30, (0, H / 2, 0), mA)],
    )
    return r


OUT += [
    step_ladder("furniture.utility.ladder.a", "Household Step Ladder (aluminium)",
                "Reference: 4-step aluminium household ladder 1.45m — reaching the "
                "almirah top and loft; every Indian store room leans one."),
]


def drying_stand(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "utility", "laundry"], note)
    mM = r.m(mat_painted_metal("#d5d8da", 0.4, tex="steel_brush"))
    mC = r.m(mat_fabric("#c9bfa8", 0.95))
    r.variants = [V("steel_clothes", None, None), V("steel_empty", None, None),
                  V("grey_clothes", "#8b939a", "#c9bfa8")]
    W, D, H = 1.50, 0.50, 1.00
    # winged frame: 2 A-frames + horizontal rails
    for sx in (-1, 1):
        r.add(box(0.03, 1.02, 0.03, (sx * 0.72, 0.51, 0.20), mM, rot=[0, 0, 10 * sx]),
              box(0.03, 1.02, 0.03, (sx * 0.72, 0.51, -0.20), mM, rot=[0, 0, 10 * sx]))
    r.add(cyl(0.012, 0.012, 1.44, (0, 0.98, 0.20), mM, seg=4, rot=[0, 0, 90]),
          cyl(0.012, 0.012, 1.44, (0, 0.98, -0.20), mM, seg=4, rot=[0, 0, 90]),
          cyl(0.012, 0.012, 1.44, (0, 0.55, 0), mM, seg=4, rot=[0, 0, 90]))
    # clothes hanging (folded tees as boxes)
    for cx, cy, cw in ((-0.48, 0.98, 0.22), (-0.12, 0.98, 0.26), (0.30, 0.98, 0.20),
                       (0.58, 0.55, 0.24)):
        r.add(box(cw, 0.42, 0.03, (cx, cy - 0.24, 0.20 if cy > 0.9 else 0), mC,
                  rot=[0, 0, 1.5 if cx < 0 else -1.5]))
    r.lod(
        [box(0.03, 1.02, 0.03, (-0.72, 0.51, 0.20), mM, rot=[0, 0, 10], mirror="x"),
         box(0.03, 1.02, 0.03, (-0.72, 0.51, -0.20), mM, rot=[0, 0, 10], mirror="x"),
         cyl(0.013, 0.013, 1.44, (0, 0.98, 0), mM, seg=4, rot=[0, 0, 90]),
         box(0.70, 0.44, 0.04, (-0.2, 0.74, 0), mC)],
        [box(1.50, 1.00, 0.10, (0, 0.50, 0), mM)],
    )
    return r


OUT += [
    drying_stand("furniture.utility.drying.a", "Clothes Drying Stand (with clothes)",
                 "Reference: the foldable steel drying stand — 1.5m winged frame, "
                 "the permanent fixture of Indian balconies; a few clothes hanging "
                 "for the lived-in read."),
]


# ============================================================ gadda stack
def gadda_stack(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    mF = r.m(M(TEX["razai"], "#c9bfa8", 0.98))
    mF2 = r.m(M(TEX["razai"], "#33527a", 0.98))
    r.variants = [V("indigo_stack", None, "#33527a"), V("madder_stack", None, "#8a3a34"),
                  V("mustard_stack", None, "#c9973a")]
    r.add(
        box(0.85, 0.13, 1.80, (0, 0.065, 0), mF, rot=[0, 2, 0], uv={"scale": [3, 5]}),
        box(0.80, 0.12, 1.74, (0.03, 0.19, 0.02), mF2, rot=[0, -4, 0],
            uv={"scale": [3, 5]}),
        box(0.76, 0.11, 1.68, (-0.02, 0.30, -0.01), mF, rot=[0, 6, 0],
            uv={"scale": [3, 5]}),
        box(0.70, 0.10, 1.62, (0.01, 0.40, 0.01), mF2, rot=[0, -2, 0],
            uv={"scale": [3, 5]}),
    )
    r.lod(
        [box(0.85, 0.13, 1.80, (0, 0.065, 0), mF),
         box(0.80, 0.12, 1.74, (0.03, 0.19, 0.02), mF2),
         box(0.76, 0.11, 1.68, (-0.02, 0.30, -0.01), mF)],
        [box(0.85, 0.45, 1.80, (0, 0.225, 0), mF)],
    )
    return r


OUT += [
    gadda_stack("furniture.bedding.gadda.stack.a", "Gadda Mattress Stack",
                "Reference: the gadda stack — 4 cotton mattresses piled in the "
                "corner room; extra guests mean unstacking. Block-print covers in "
                "alternating prints, each layer slightly askew."),
]


# ============================================================ wall mirror
def wall_mirror(rid, label, note, round_shape=False):
    r = Recipe(rid, label, ["furniture", "interior", "mirror", "wall"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mM = r.m(mat_mirror())
    r.variants = [V("walnut", None, None), V("black", "#3a3430", None),
                  V("brass_frame", None, None), V("white", "#e3ded2", None)]
    if round_shape:
        r.add(cyl(0.30, 0.30, 0.035, (0, 0.90, 0), mW, seg=16, rot=[90, 0, 0]),
              cyl(0.26, 0.26, 0.045, (0, 0.90, 0), mM, seg=14, rot=[90, 0, 0]))
        r.lod([cyl(0.30, 0.30, 0.04, (0, 0.90, 0), mW, seg=10, rot=[90, 0, 0])],
              [cyl(0.30, 0.30, 0.04, (0, 0.90, 0), mW, seg=6, rot=[90, 0, 0])])
    else:
        r.add(box(0.50, 1.10, 0.035, (0, 0.95, 0), mW),
              plane(0.43, 1.02, (0, 0.95, 0.022), mM),
              box(0.56, 0.045, 0.045, (0, 1.52, 0), mW),
              box(0.56, 0.045, 0.045, (0, 0.38, 0), mW))
        r.lod([box(0.50, 1.10, 0.04, (0, 0.95, 0), mW)],
              [box(0.50, 1.10, 0.04, (0, 0.95, 0), mW)])
    return r


OUT += [
    wall_mirror("furniture.mirror.wall.a", "Wall Mirror (framed)",
                "Reference: framed wall mirror 500x1100 — above the dressing table "
                "or console; Part-2 mounts at wall height."),
    wall_mirror("furniture.mirror.wall.round.a", "Round Wall Mirror",
                "Round wall mirror 600 dia — the modern entry piece.", round_shape=True),
]


# ============================================================ more variants
# monoblock with tied cushion (dhaba style)
def mono_cushion(rid, label, note):
    base = chairs.monoblock(rid, label, note, color="#2e5a8f")
    mC = base.materials[0]  # reuse plastic mat as base
    mF = M(TEX["razai"], "#c9973a", 0.95)
    base.m(mF)
    # add cushion on seat + note the extra material in variants
    base.variants = [V("blue_mustard", "#2e5a8f", "#c9973a"),
                     V("red_indigo", "#c0392b", "#33527a"),
                     V("green_brick", "#3f7a4a", "#8a3a34"),
                     V("white_print", "#e8e2d0", "#c9bfa8")]
    base.add(box(0.38, 0.05, 0.36, (0, 0.455, 0.0), 1),
             box(0.36, 0.025, 0.34, (0, 0.492, 0.005), 1))
    return base


OUT += [
    mono_cushion("furniture.chair.mono.cushion.a", "Monoblock Chair (with tied cushion)",
                 "The dhaba upgrade: monoblock chair with a block-print tied cushion "
                 "— instant comfort, instant color. Cushion in razai print."),
]


# khaat with chataai mat overlay
def khaat_mat(rid, label, note):
    base = beds.khaat(rid, label, note, rope_color="#c9a87c")
    mM = base.m(M(TEX["formica"], "#d9a521", 0.6))
    base.variants = [V("classic_mat", None, "#c9a87c", "#d9a521"),
                     V("blue_rope_red_mat", None, "#8a9ab0", "#c0392b"),
                     V("red_rope_green_mat", None, "#c98868", "#3f7a4a")]
    base.add(box(0.76, 0.015, 1.70, (0, 0.44, 0), 2, uv={"scale": [2, 5]}))
    return base


OUT += [
    khaat_mat("furniture.bed.khaat.chataai.a", "Khaat with Chataai Mat",
              "Khaat dressed with a woven plastic chataai mat over the rope — the "
              "full summer rooftop sleeping rig."),
]


# velvet 3-seater
OUT += [
    sofas.sofa("furniture.sofa.fabric.velvet.a", "Velvet 3-Seater Sofa",
               "Velvet-covered 3-seater with sheen pile (light ivory velvet base, "
               "tinted by variants) — the showroom statement sofa.",
               W=2.0, D=0.92, H=0.95, seats=3, fabric=True),
]


# round 6-seater dining
OUT += [
    tables.dining_table("furniture.table.dining6.round.a", "Dining Table (round 6-seater)",
                        "Round 6-seater dining table 1200 dia — the everyone-fits "
                        "table.", top="wood", W=1.20, D=1.20),
]


# open almirah with hanging clothes
def almirah_open(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "almirah", "open"], note)
    mM = r.m(mat_painted_metal("#8b939a", 0.5, tex="scuff"))
    mH = r.m(mat_steel("#c8ccd0", 0.35, 0.9))
    mC = r.m(mat_fabric("#c9bfa8", 0.95))
    r.variants = [V("grey_clothes", None, None, "#c9bfa8"),
                  V("grey_indigo", None, None, "#33527a"),
                  V("cream_brick", "#d9d2c0", None, "#8a3a34")]
    W, D, H = 0.92, 0.50, 1.83
    r.add(
        box(W, 0.03, 0.02, (0, (H - 0.12) / 2 + 0.06, -D / 2 + 0.01), mM),
        box(0.03, H - 0.12, D, (-W / 2 + 0.015, (H - 0.12) / 2 + 0.06, 0), mM),
        box(0.03, H - 0.12, D, (W / 2 - 0.015, (H - 0.12) / 2 + 0.06, 0), mM),
        box(W, 0.03, D, (0, H - 0.09, 0), mM),
        box(W - 0.06, 0.025, D - 0.06, (0, 0.30, 0), mM),
        box(W - 0.06, 0.025, D - 0.06, (0, 1.10, 0), mM),
        cyl(0.012, 0.012, W - 0.10, (0, 1.55, 0.02), mH, seg=5, rot=[0, 0, 90]),
        # one door ajar
        box(0.02, H - 0.18, 0.24, (-W / 2 - 0.10, (H - 0.12) / 2 + 0.06, D / 2 - 0.14),
            mM, rot=[0, 55, 0]),
        # hanging clothes
        box(0.16, 0.72, 0.05, (-0.20, 1.16, 0.02), mC, rot=[0, 0, 1]),
        box(0.20, 0.80, 0.05, (0.02, 1.12, 0.03), mC, rot=[0, 0, -1.5]),
        box(0.14, 0.60, 0.05, (0.24, 1.22, 0.01), mC, rot=[0, 0, 2]),
    )
    r.lod(
        [box(W, H - 0.12, D, (0, (H - 0.12) / 2 + 0.06, 0), mM),
         box(0.20, 0.76, 0.06, (0, 1.14, 0.02), mC)],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    almirah_open("furniture.almirah.open.a", "Steel Almirah (open, clothes hanging)",
                 "Almirah caught open: hanging rail with clothes on it, one door "
                 "ajar at 55 degrees — the lived-in bedroom moment Part-2 needs."),
]


# shoe rack wall-mounted + glass-door bookshelf + painted trunk + narrow chest
def shoe_wall(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "hall", "shoe", "wall"], note)
    mW = r.m(mat_wood("ply", "#c9a877", 0.6))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e"), V("white", "#e3ded2")]
    r.add(
        box(0.70, 0.028, 0.24, (0, 0.42, 0), mW),
        box(0.70, 0.028, 0.24, (0, 0.16, 0), mW),
        box(0.03, 0.32, 0.24, (-0.34, 0.28, 0), mW, mirror="x"),
        box(0.05, 0.10, 0.05, (-0.30, 0.05, 0.08), mW, mirror="x"),
    )
    r.lod([box(0.70, 0.30, 0.24, (0, 0.30, 0), mW)], [box(0.70, 0.32, 0.24, (0, 0.30, 0), mW)])
    return r


OUT += [
    shoe_wall("furniture.shoe.rack.wall.a", "Wall-Mounted Shoe Shelf",
              "Floating 2-tier wall shoe shelf — chappal parking at entry height."),
]


def bookshelf_glass(rid, label, note):
    base = storage.bookshelf(rid, label, note, tiers=5, books="full")
    # add glass doors to the filled bookshelf
    mG = base.m(mat_glass("#c8d8dc", 0.30))
    # variants need 3 slots now
    base.variants = [V("walnut_glass", None, None, None), V("black_glass", "#2c2c2e", None, None),
                     V("white_glass", "#e3ded2", None, None)]
    W = 0.80
    base.add(plane(0.36, 1.55, (-0.20, 1.05, 0.155), mG),
             plane(0.36, 1.55, (0.20, 1.05, 0.155), mG))
    return base


OUT += [
    bookshelf_glass("furniture.shelf.book.glass.a", "Glass-Door Bookcase (filled)",
                    "Filled 5-tier bookcase behind glass doors — dust-free display "
                    "for the good books."),
]


OUT += [
    storage.wooden_chest("furniture.trunk.wood.painted.a", "Painted Storage Chest",
                         "Storage chest repainted in teal enamel with brass straps — "
                         "the refreshed heirloom."),
    storage.steel_trunk("furniture.trunk.steel.e", "Steel Trunk (burgundy, dome)",
                        "Burgundy dome-top trunk — the hostel classic in wedding red.",
                        dome=True, color="#6b2a2a"),
    storage.steel_trunk("furniture.trunk.steel.f", "College Trunk (green)",
                        "Green hostel trunk — the army-surplus shade.", college=True,
                        color="#4a6b50"),
    storage.chest_drawers("furniture.chest.drawers.narrow.a", "Narrow Bedside Chest (3)",
                          "Narrow 450mm 3-drawer chest — squeezes beside any bed.", n=3),
]

def wardrobe_drawers(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "wardrobe"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("walnut", None, None), V("teak", "#8a5a2e", None),
                  V("white", "#e3ded2", None)]
    W, D, H = 0.98, 0.58, 2.06
    r.add(
        box(W, 0.04, D, (0, H - 0.02, 0), mW),
        box(W, 0.04, D, (0, 0.02, 0), mW),
        box(0.04, H, D, (-W / 2 + 0.02, H / 2, 0), mW),
        box(0.04, H, D, (W / 2 - 0.02, H / 2, 0), mW),
        box(W - 0.06, H - 0.10, 0.02, (0, H / 2, -D / 2 + 0.01), mW),
        box(0.04, 0.05, 0.05, (-W / 2 + 0.05, 0.025, D / 2 - 0.07), mW, mirror="x"),
        box(0.04, 0.05, 0.05, (-W / 2 + 0.05, 0.025, -D / 2 + 0.07), mW, mirror="x"),
        # 2 doors over 3 drawers
        box(0.43, 1.16, 0.03, (-0.245, 1.32, D / 2 - 0.005), mW),
        box(0.43, 1.16, 0.03, (0.245, 1.32, D / 2 - 0.005), mW),
        cyl(0.011, 0.011, 0.14, (-0.05, 1.32, D / 2 + 0.02), mBr, seg=5, rot=[90, 0, 0]),
        cyl(0.011, 0.011, 0.14, (0.05, 1.32, D / 2 + 0.02), mBr, seg=5, rot=[90, 0, 0]),
        box(0.86, 0.21, 0.025, (0, 0.72, D / 2 - 0.005), mW),
        box(0.86, 0.21, 0.025, (0, 0.50, D / 2 - 0.005), mW),
        box(0.86, 0.21, 0.025, (0, 0.28, D / 2 - 0.005), mW),
        cyl(0.008, 0.008, 0.11, (0, 0.72, D / 2 + 0.01), mBr, seg=4, rot=[90, 0, 0]),
        cyl(0.008, 0.008, 0.11, (0, 0.50, D / 2 + 0.01), mBr, seg=4, rot=[90, 0, 0]),
        cyl(0.008, 0.008, 0.11, (0, 0.28, D / 2 + 0.01), mBr, seg=4, rot=[90, 0, 0]),
    )
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mW),
         box(0.04, H, 0.05, (-W / 2 + 0.04, H / 2, D / 2 - 0.02), mW, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    wardrobe_drawers("furniture.wardrobe.drawers.a", "Wardrobe (2-door + 3 drawers)",
                     "Wardrobe with doors over a 3-drawer bank — shirts hang up, "
                     "foldeds go below."),
]


# sheer + short curtains
OUT += [
    bedding.curtain("furniture.curtain.sheer.a", "Sheer Curtain (single panel)",
                    "Sheer voile curtain — the inner layer under the heavy cotton; "
                    "lets the Jaipur sun through.", color="#f2eee2"),
]


# cushion bolster set
OUT += [
    bedding.cushion_set("furniture.cushion.floor.mixed.a", "Mixed Floor Cushion Set",
                        "Mixed cushion scatter: square velvet + gaddi block print + "
                        "small bolster — the full floor-seating corner.", kind="gaddi"),
]


# small doormat + striped wool rug
OUT += [
    bedding.carpet("furniture.carpet.mat.door.a", "Doormat (small)",
                   "Coir doormat 600x400 — 'Welcome' at every Indian flat door.",
                   kind="chataai", runner=True),
    bedding.carpet("furniture.carpet.wool.stripe.a", "Wool Rug (striped)",
                   "Striped handloom wool rug — the Kashmir-emporia staple.",
                   kind="wool"),
]


# cane bench + parson chair
def parson_chair(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "dining"], note)
    mU = r.m(mat_fabric("#8a8074", 0.95))
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    r.variants = [V("linen_cream", None, None), V("linen_indigo", None, "#3f4c74"),
                  V("velvet_brick", None, "#8a3a34"), V("velvet_teal", None, "#3f7f86")]
    r.add(
        box(0.05, 0.44, 0.05, (-0.21, 0.22, 0.17), mW),
        box(0.05, 0.44, 0.05, (0.21, 0.22, 0.17), mW),
        box(0.05, 0.94, 0.05, (-0.21, 0.47, -0.17), mW, rot=[4, 0, 0]),
        box(0.05, 0.94, 0.05, (0.21, 0.47, -0.17), mW, rot=[4, 0, 0]),
        box(0.52, 0.05, 0.44, (0, 0.475, 0), mW),
        box(0.48, 0.075, 0.40, (0, 0.535, 0), mU),
        box(0.44, 0.035, 0.37, (0, 0.587, 0.004), mU),
        box(0.48, 0.44, 0.06, (0, 0.80, -0.165), mU, rot=[6, 0, 0]),
        box(0.44, 0.38, 0.025, (0, 0.81, -0.128), mU, rot=[6, 0, 0]),
    )
    r.lod(
        [box(0.52, 0.06, 0.44, (0, 0.48, 0), mW),
         box(0.48, 0.09, 0.40, (0, 0.55, 0), mU),
         box(0.48, 0.46, 0.08, (0, 0.80, -0.16), mU, rot=[6, 0, 0]),
         box(0.05, 0.44, 0.05, (-0.21, 0.22, 0.17), mW, mirror="x"),
         box(0.05, 0.92, 0.05, (-0.21, 0.46, -0.17), mW, rot=[4, 0, 0], mirror="x")],
        [box(0.50, 0.56, 0.44, (0, 0.32, 0), mU),
         box(0.48, 0.46, 0.09, (0, 0.80, -0.15), mU, rot=[6, 0, 0])],
    )
    return r


OUT += [
    parson_chair("furniture.chair.dining.parson.a", "Parson Chair (padded dining)",
                 "Parson-style fully upholstered dining chair — the cushioned "
                 "upgrade to the wooden dining set."),
]


def cane_bench(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "bench", "cane"], note)
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("natural", None, None), V("honey", None, "#e0b877"),
                  V("walnut", "#7a5a34", "#c9a869")]
    r.add(
        box(0.05, 0.42, 0.05, (-0.55, 0.21, 0.13), mW),
        box(0.05, 0.42, 0.05, (0.55, 0.21, 0.13), mW),
        box(0.05, 0.42, 0.05, (-0.55, 0.21, -0.13), mW),
        box(0.05, 0.42, 0.05, (0.55, 0.21, -0.13), mW),
        box(1.16, 0.045, 0.32, (0, 0.44, 0), mW),
        plane(1.04, 0.28, (0, 0.465, 0), mC, rot=[-90, 0, 0]),
        box(1.10, 0.035, 0.03, (0, 0.22, 0.0), mW),
    )
    r.lod(
        [box(1.16, 0.05, 0.32, (0, 0.45, 0), mW),
         plane(1.04, 0.28, (0, 0.465, 0), mC, rot=[-90, 0, 0]),
         box(0.05, 0.42, 0.05, (-0.55, 0.21, 0.13), mW, mirror="x"),
         box(0.05, 0.42, 0.05, (-0.55, 0.21, -0.13), mW, mirror="x")],
        [box(1.16, 0.47, 0.32, (0, 0.235, 0), mW)],
    )
    return r


OUT += [
    cane_bench("furniture.bench.cane.a", "Cane Bench",
               "Cane-top bench 1160x320x460 — light, breathable, verandah-friendly."),
]


# office visitor with arms + mesh high-back
OUT += [
    chairs.office_revolve("furniture.chair.office.mesh.a", "Mesh-Back Office Chair",
                          "Mesh-back task chair — the IT-park standard; breathable "
                          "back in charcoal."),
]

# kids plastic bed
def kids_bed(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "kids", "bed"], note)
    mP = r.m(mat_plastic("#d9a521", 0.45))
    r.variants = [V("yellow", None), V("pink", "#d97b8f"), V("blue", "#2e5a8f"),
                  V("green", "#3f7a4a")]
    W, L = 0.75, 1.45
    r.add(
        box(W, 0.14, L, (0, 0.16, 0), mP, uv={"scale": [2, 4]}),
        box(W - 0.06, 0.10, 0.08, (0, 0.44, -L / 2 + 0.06), mP),   # headboard bump
        box(0.10, 0.20, 0.08, (-W / 2 + 0.06, 0.32, -L / 2 + 0.08), mP, mirror="x"),
        box(0.10, 0.20, 0.08, (-W / 2 + 0.06, 0.16, L / 2 - 0.06), mP, mirror="x"),
        box(0.10, 0.20, 0.08, (-W / 2 + 0.06, 0.16, 0), mP, mirror="x"),
        box(0.36, 0.09, 0.52, (0.06, 0.285, -L / 2 + 0.38), mP, rot=[0, 3, 0]),
    )
    r.lod(
        [box(W, 0.26, L, (0, 0.24, 0), mP),
         box(W - 0.06, 0.14, 0.10, (0, 0.48, -L / 2 + 0.07), mP)],
        [box(W, 0.55, L, (0, 0.275, 0), mP)],
    )
    return r


OUT += [
    kids_bed("furniture.bed.kids.plastic.a", "Kids Plastic Bed",
             "Reference: moulded plastic kids bed 750x1450 with headboard bumps — "
             "the toddler's first big-kid bed."),
]


# ============================================================ final wave (~30)
# cane dining chair (matches the cane family)
def cane_dining(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "dining", "cane"], note)
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("natural", None, None), V("honey", None, "#e0b877"),
                  V("walnut", "#7a5a34", "#c9a869"), V("white_wash", "#d9cdb4", "#e3d6b8")]
    r.add(
        box(0.04, 0.44, 0.04, (-0.19, 0.22, 0.16), mW),
        box(0.04, 0.44, 0.04, (0.19, 0.22, 0.16), mW),
        box(0.04, 0.86, 0.04, (-0.19, 0.43, -0.16), mW, rot=[4, 0, 0]),
        box(0.04, 0.86, 0.04, (0.19, 0.43, -0.16), mW, rot=[4, 0, 0]),
        box(0.42, 0.04, 0.40, (0, 0.44, 0), mW),
        plane(0.36, 0.32, (0, 0.465, 0), mC, rot=[-90, 0, 0]),
        plane(0.36, 0.30, (0, 0.66, -0.15), mC, rot=[4, 0, 0]),
        box(0.42, 0.05, 0.04, (0, 0.845, -0.175), mW, rot=[4, 0, 0]),
    )
    r.lod(
        [box(0.42, 0.05, 0.40, (0, 0.45, 0), mW),
         plane(0.36, 0.32, (0, 0.465, 0), mC, rot=[-90, 0, 0]),
         box(0.04, 0.44, 0.04, (-0.19, 0.22, 0.16), mW, mirror="x"),
         box(0.04, 0.86, 0.04, (-0.19, 0.43, -0.16), mW, rot=[4, 0, 0], mirror="x"),
         box(0.36, 0.34, 0.04, (0, 0.66, -0.15), mC, rot=[4, 0, 0])],
        [box(0.42, 0.05, 0.40, (0, 0.45, 0), mW),
         box(0.38, 0.46, 0.05, (0, 0.66, -0.15), mW),
         box(0.34, 0.42, 0.05, (0, 0.21, 0.14), mW),
         box(0.34, 0.42, 0.05, (0, 0.21, -0.14), mW)],
    )
    return r


OUT += [
    cane_dining("furniture.chair.dining.cane.a", "Cane Dining Chair",
                "Cane dining chair — woven seat and back on teak frame; the airy "
                "cousin of the wooden dining chair."),
]


# heritage settee
def settee(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "heritage", "settee"], note)
    mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("teak", None, None), V("dark", "#5a3a22", None),
                  V("teal_paint", "#3f7f86", None)]
    r.add(
        box(0.05, 0.40, 0.05, (-0.62, 0.20, 0.14), mW, rot=[0, 0, 5], mirror="x"),
        box(0.05, 0.40, 0.05, (-0.62, 0.20, -0.14), mW, rot=[0, 0, 5], mirror="x"),
        box(0.05, 0.80, 0.05, (-0.66, 0.42, -0.16), mW, rot=[4, 0, 6], mirror="x"),
        box(1.32, 0.05, 0.34, (0, 0.445, 0), mW),
        plane(1.20, 0.30, (0, 0.472, 0), mC, rot=[-90, 0, 0]),
        plane(1.16, 0.28, (0, 0.68, -0.155), mC, rot=[4, 0, 0]),
        box(1.28, 0.06, 0.04, (0, 0.85, -0.18), mW, rot=[4, 0, 0]),
        box(1.24, 0.035, 0.03, (0, 0.24, 0.0), mW),
    )
    r.lod(
        [box(1.32, 0.06, 0.34, (0, 0.45, 0), mW),
         plane(1.20, 0.30, (0, 0.472, 0), mC, rot=[-90, 0, 0]),
         box(0.05, 0.40, 0.05, (-0.62, 0.20, 0.14), mW, rot=[0, 0, 5], mirror="x"),
         box(1.20, 0.32, 0.05, (0, 0.68, -0.15), mC, rot=[4, 0, 0])],
        [box(1.32, 0.50, 0.34, (0, 0.30, 0), mW),
         box(1.24, 0.40, 0.06, (0, 0.70, -0.14), mW)],
    )
    return r


OUT += [
    settee("furniture.bench.settee.a", "Cane Settee (heritage)",
           "Reference: the Rajput cane settee — 1320mm loveseat with woven cane seat "
           "and back, splayed legs; verandah seating since the 1900s."),
]


# library step-stool chair
def step_stool_chair(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "utility", "stool"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.6))
    r.variants = [V("teak", None), V("walnut", "#5a3a22"), V("white", "#e3ded2")]
    r.add(
        # chair side profile: two side panels with steps cut
        box(0.04, 0.62, 0.36, (-0.20, 0.31, 0), mW),
        box(0.04, 0.62, 0.36, (0.20, 0.31, 0), mW),
        box(0.44, 0.035, 0.32, (0, 0.60, 0), mW),   # seat top
        box(0.40, 0.035, 0.30, (0, 0.32, 0), mW),   # step 2
        box(0.40, 0.035, 0.30, (0, 0.04, 0), mW),   # step 1
        box(0.04, 0.24, 0.30, (-0.18, 0.46, 0), mW, mirror="x"),  # back supports
    )
    r.lod(
        [box(0.04, 0.62, 0.36, (-0.20, 0.31, 0), mW, mirror="x"),
         box(0.44, 0.035, 0.32, (0, 0.60, 0), mW),
         box(0.40, 0.035, 0.30, (0, 0.32, 0), mW),
         box(0.40, 0.035, 0.30, (0, 0.04, 0), mW)],
        [box(0.44, 0.62, 0.36, (0, 0.31, 0), mW)],
    )
    return r


OUT += [
    step_stool_chair("furniture.utility.stepstool.a", "Library Step-Stool Chair",
                     "Reference: the step-stool chair — flips concept: solid side "
                     "panels, 2 steps, seat on top; reaching the top shelf of the "
                     "almirah since forever."),
]


# bar trolley
def bar_trolley(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "living", "trolley"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mG = r.m(mat_glass("#c8d8dc", 0.28))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("walnut_brass", None, None, None), V("black", "#2c2c2e", None, None)]
    W, D, H = 0.62, 0.40, 0.78
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mW),
        plane(W - 0.04, D - 0.04, (0, 0.42, 0), mG, rot=[-90, 0, 0]),  # glass mid shelf
        cyl(0.011, 0.011, H - 0.03, (-W / 2 + 0.03, (H - 0.03) / 2, D / 2 - 0.03), mBr,
            seg=4, mirror="x"),
        cyl(0.011, 0.011, H - 0.03, (-W / 2 + 0.03, (H - 0.03) / 2, -D / 2 + 0.03), mBr,
            seg=4, mirror="x"),
        box(0.16, 0.20, 0.10, (-0.16, H + 0.10, 0.04), mBr),  # bottles
        box(0.12, 0.14, 0.10, (0.14, H + 0.07, 0.06), mBr),
        box(0.05, 0.14, 0.05, (W / 2 - 0.05, H + 0.10, -D / 2 + 0.10), mW, rot=[0, 0, -8]),
    )
    # casters
    r.add(sphere(0.03, (-W / 2 + 0.06, 0.03, D / 2 - 0.08), mBr, seg=5, mirror="x"),
          sphere(0.03, (-W / 2 + 0.06, 0.03, -D / 2 + 0.08), mBr, seg=5, mirror="x"))
    r.lod(
        [box(W, 0.03, D, (0, H - 0.015, 0), mW),
         box(W - 0.02, 0.02, D - 0.02, (0, 0.43, 0), mG),
         cyl(0.013, 0.013, H, (-W / 2 + 0.04, H / 2, 0), mBr, seg=3, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bar_trolley("furniture.table.trolley.a", "Bar Trolley (glass shelf, casters)",
                "Reference: serving trolley / bar cart 620x400x780 — brass frame, "
                "glass mid shelf, casters; rolls the good stuff to the guests."),
]


# loft bed with desk
def loft_bed(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "loft", "kids"],
               note, klass="detail")
    mW = r.m(mat_wood("ply", "#c9a877", 0.6))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("maple", None, None), V("walnut", "#6e4a2e", None),
                  V("white", "#e3ded2", None)]
    W, L, H = 1.00, 2.0, 1.70
    # posts + deck + mattress
    for px, pz in ((-W / 2 + 0.04, -L / 2 + 0.04), (W / 2 - 0.04, -L / 2 + 0.04),
                   (-W / 2 + 0.04, L / 2 - 0.04), (W / 2 - 0.04, L / 2 - 0.04)):
        r.add(box(0.07, H, 0.07, (px, H / 2, pz), mW))
    r.add(box(W - 0.06, 0.035, L - 0.10, (0, 1.32, 0), mW),
          box(W - 0.12, 0.16, L - 0.18, (0, 1.42, 0), mF, uv={"scale": [2, 4]}),
          box(W - 0.18, 0.05, L - 0.24, (0, 1.525, 0), mF, uv={"scale": [2, 4]}))
    # guard rails
    r.add(box(0.05, 0.24, L - 0.12, (-W / 2 + 0.045, 1.46, 0), mW, mirror="x"),
          box(W - 0.10, 0.24, 0.05, (0, 1.46, L / 2 - 0.045), mW))
    # desk under the bed
    r.add(box(W - 0.16, 0.03, 0.55, (0, 0.74, 0.10), mW),
          box(0.05, 0.72, 0.05, (-W / 2 + 0.06, 0.37, 0.36), mW, mirror="x"),
          box(0.05, 0.72, 0.05, (-W / 2 + 0.06, 0.37, -0.14), mW, mirror="x"))
    # ladder
    for y in (0.30, 0.60, 0.90, 1.20):
        r.add(box(0.34, 0.028, 0.05, (W / 2 - 0.02, y, L / 2 - 0.28), mW, rot=[0, 0, 6]))
    r.add(box(0.05, 1.35, 0.05, (W / 2 - 0.10, 0.67, L / 2 - 0.14), mW, rot=[0, 0, 6]),
          box(0.05, 1.35, 0.05, (W / 2 + 0.08, 0.67, L / 2 - 0.42), mW, rot=[0, 0, 6]))
    r.lod(
        [box(0.07, H, 0.07, (-W / 2 + 0.04, H / 2, -L / 2 + 0.04), mW, mirror="x"),
         box(0.07, H, 0.07, (-W / 2 + 0.04, H / 2, L / 2 - 0.04), mW, mirror="x"),
         box(W - 0.04, 0.06, L - 0.08, (0, 1.34, 0), mW),
         box(W - 0.12, 0.20, L - 0.18, (0, 1.44, 0), mF),
         box(W - 0.14, 0.05, 0.55, (0, 0.74, 0.10), mW)],
        [box(W, H, 0.10, (0, H / 2, -L / 2 + 0.05), mW, mirror="z"),
         box(0.10, H, L, (-W / 2 + 0.05, H / 2, 0), mW, mirror="x"),
         box(W - 0.04, 0.30, L - 0.08, (0, 1.35, 0), mW)],
    )
    return r


OUT += [
    loft_bed("furniture.bed.loft.desk.a", "Loft Bed (with desk underneath)",
             "Reference: kids' loft bed 1000x2000x1700 with a study desk "
             "underneath and a front ladder — sleeps up, studies down; the "
             "small-room maximizer. Class detail for the combined structure."),
]


# wide puja bajot
def bajot_wide(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "heritage", "bajot", "puja"], note)
    mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.55))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.35, 0.85))
    r.variants = [V("teak", None, None), V("dark_teak", "#5a3a22", None),
                  V("painted_maroon", "#8a3a34", None)]
    W, D, H = 0.90, 0.60, 0.32
    r.add(
        box(W, 0.035, D, (0, H - 0.018, 0), mW),
        box(W + 0.02, 0.02, 0.03, (0, H + 0.008, D / 2), mW),
        box(W + 0.02, 0.02, 0.03, (0, H + 0.008, -D / 2), mW),
        box(0.05, H - 0.05, 0.05, (-W / 2 + 0.04, (H - 0.05) / 2, D / 2 - 0.05), mW,
            mirror="x"),
        box(0.05, H - 0.05, 0.05, (-W / 2 + 0.04, (H - 0.05) / 2, -D / 2 + 0.05), mW,
            mirror="x"),
        box(W - 0.10, 0.02, 0.02, (0, 0.10, D / 2 - 0.06), mW),
        box(W - 0.10, 0.02, 0.02, (0, 0.10, -D / 2 + 0.06), mW),
        # brass inlay strips
        box(W - 0.20, 0.006, 0.025, (0, H + 0.003, 0.10), mBr),
        box(W - 0.20, 0.006, 0.025, (0, H + 0.003, -0.10), mBr),
        box(0.025, 0.006, D - 0.20, (-0.28, H + 0.003, 0), mBr),
        box(0.025, 0.006, D - 0.20, (0.28, H + 0.003, 0), mBr),
    )
    r.lod(
        [box(W, 0.05, D, (0, H - 0.025, 0), mW),
         box(0.05, H - 0.05, 0.05, (-W / 2 + 0.04, (H - 0.05) / 2, D / 2 - 0.05), mW,
             mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bajot_wide("furniture.table.bajot.wide.a", "Wide Puja Bajot (brass-inlaid)",
               "Reference: wide bajot 900x600x320 — the mandir platform for thali, "
               "kalash and diyas; brass inlay border marks the sacred rectangle."),
]


# folding chowki + folding pata
def folding_chowki(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "chowki", "folding"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.6))
    r.variants = [V("teak", None), V("painted_teal", "#3f7f86"),
                  V("painted_maroon", "#8a3a34")]
    H = 0.32
    r.add(
        box(0.36, 0.03, 0.36, (0, H - 0.015, 0), mW),
        box(0.035, H, 0.035, (-0.15, H / 2, 0.15), mW, rot=[0, 0, 10], mirror="x"),
        box(0.035, H, 0.035, (-0.15, H / 2, -0.15), mW, rot=[0, 0, -10], mirror="x"),
        box(0.30, 0.02, 0.02, (0, 0.10, 0.15), mW),
    )
    r.lod(
        [box(0.36, 0.045, 0.36, (0, H - 0.022, 0), mW),
         box(0.04, H, 0.04, (-0.15, H / 2, 0.15), mW, rot=[0, 0, 10], mirror="x")],
        [box(0.36, H, 0.36, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    folding_chowki("furniture.stool.chowki.fold.a", "Folding Chowki (X-legs)",
                   "Folding X-leg chowki — flat-packs to 40mm; the function-hall and "
                   "yagna seating that stores by the hundred."),
]


# steel shoe stand
def shoe_stand_steel(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "hall", "shoe", "metal"], note)
    mM = r.m(mat_painted_metal("#5a5e62", 0.5, tex="paint_worn"))
    r.variants = [V("graphite", None), V("grey", "#8b939a"), V("maroon", "#7a2e2e")]
    W, D, H = 0.60, 0.28, 0.62
    for i in range(3):
        y = 0.08 + i * 0.24
        r.add(cyl(0.008, 0.008, W, (0, y, D / 2 - 0.02), mM, seg=4, rot=[0, 0, 90]),
              cyl(0.008, 0.008, W, (0, y, -D / 2 + 0.02), mM, seg=4, rot=[0, 0, 90]))
    for sx in (-1, 1):
        r.add(box(0.022, H, 0.022, (sx * (W / 2 - 0.02), H / 2, D / 2 - 0.02), mM,
                  rot=[0, 0, 3 * sx]),
              box(0.022, H, 0.022, (sx * (W / 2 - 0.02), H / 2, -D / 2 + 0.02), mM,
                  rot=[0, 0, 3 * sx]))
    r.lod(
        [cyl(0.009, 0.009, W, (0, 0.32, 0), mM, seg=3, rot=[0, 0, 90]),
         box(0.025, H, 0.025, (-W / 2 + 0.03, H / 2, 0), mM, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    shoe_stand_steel("furniture.shoe.stand.steel.a", "Steel Shoe Stand (3 rails)",
                     "Tube-frame shoe stand with 3 rail levels — the skeleton "
                     "shoe rack of hostels and PG rooms."),
]


# rectangular laundry basket
def basket_rect(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "basket"], note)
    mB = r.m(M(TEX["cane"], "#d8b97e", 0.85, 0.0))
    r.variants = [V("natural", None), V("honey", "#e0b877"), V("grey", "#a89c88")]
    W, D, H = 0.50, 0.34, 0.40
    r.add(
        box(W, 0.02, D, (0, 0.01, 0), mB),
        box(W, H - 0.03, 0.015, (0, (H + 0.03) / 2, D / 2 - 0.008), mB,
            uv={"scale": [4, 2]}),
        box(W, H - 0.03, 0.015, (0, (H + 0.03) / 2, -D / 2 + 0.008), mB,
            uv={"scale": [4, 2]}),
        box(0.015, H - 0.03, D, (-W / 2 + 0.008, (H + 0.03) / 2, 0), mB,
            uv={"scale": [3, 2]}),
        box(0.015, H - 0.03, D, (W / 2 - 0.008, (H + 0.03) / 2, 0), mB,
            uv={"scale": [3, 2]}),
        box(0.28, 0.012, 0.02, (-W / 2 + 0.02, H - 0.04, 0), mB, rot=[0, 0, 90],
            mirror="x"),
    )
    r.lod([box(W, H, D, (0, H / 2, 0), mB)], [box(W, H, D, (0, H / 2, 0), mB)])
    return r


OUT += [
    basket_rect("furniture.basket.cane.rect.a", "Rectangular Cane Basket",
                "Rectangular woven cane basket with cut-out handles — toy and "
                "laundry duty."),
]


# cafe curtain (half height)
def cafe_curtain(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "curtain"], note)
    mF = r.m(M(TEX["curtain"], "#ffffff", 0.92))
    mR = r.m(mat_steel("#b8a05e", 0.3, 0.9))
    r.variants = [V("white", None, None), V("mustard", "#c9973a", None),
                  V("check_blue", "#7d98a8", None)]
    r.add(
        cyl(0.012, 0.012, 1.10, (0, 1.10, 0), mR, seg=5, rot=[0, 0, 90]),
        sphere(0.022, (0.55, 1.10, 0), mR, seg=5, mirror="x"),
        box(0.80, 0.62, 0.05, (-0.08, 0.79, 0.02), mF, rot=[0, 6, 1],
            uv={"scale": [1, 1]}),
        box(0.62, 0.60, 0.06, (0.20, 0.78, -0.01), mF, rot=[0, -8, -1.5],
            uv={"scale": [1, 1]}),
    )
    r.lod(
        [cyl(0.012, 0.012, 1.10, (0, 1.10, 0), mR, seg=4, rot=[0, 0, 90]),
         box(1.00, 0.64, 0.08, (0, 0.79, 0), mF)],
        [box(1.05, 0.66, 0.10, (0, 0.79, 0), mF)],
    )
    return r


OUT += [
    cafe_curtain("furniture.curtain.cafe.a", "Cafe Curtain (half window)",
                 "Half-height cafe curtain on a brass rod — kitchen and bathroom "
                 "privacy tier; sits at sill height (pivot at floor)."),
]


# carved jharokha headboard
def headboard_carved(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "headboard",
                            "heritage"], note)
    mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.55))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.35, 0.85))
    r.variants = [V("teak_brass", None, None), V("dark", "#5a3a22", None),
                  V("teal_paint", "#3f7f86", None)]
    W, H = 1.55, 1.25
    r.add(
        box(W - 0.10, H - 0.30, 0.05, (0, H / 2 + 0.05, 0), mW),
        box(W - 0.02, 0.12, 0.08, (0, H - 0.03, 0), mW),
        # ogee arch crest suggestion: two angled caps
        box(0.50, 0.10, 0.07, (-0.34, H - 0.14, 0.01), mW, rot=[0, 0, 14]),
        box(0.50, 0.10, 0.07, (0.34, H - 0.14, 0.01), mW, rot=[0, 0, -14]),
        box(0.22, 0.12, 0.08, (0, H - 0.06, 0.015), mW),
        # center brass boss + corner bosses
        sphere(0.05, (0, H - 0.30, 0.045), mBr, seg=7),
        sphere(0.028, (-W / 2 + 0.10, H - 0.34, 0.045), mBr, seg=5, mirror="x"),
        # inner panel lines
        box(W - 0.34, 0.015, 0.06, (0, H / 2 + 0.05, 0.02), mW),
    )
    r.lod([box(W, H, 0.08, (0, H / 2, 0), mW)], [box(W, H, 0.08, (0, H / 2, 0), mW)])
    return r


OUT += [
    headboard_carved("furniture.bed.headboard.carved.a", "Carved Jharokha Headboard",
                     "Heritage headboard with ogee-arch crest and brass bosses — "
                     "the jharokha window silhouette translated to furniture; pairs "
                     "with the heritage wardrobe."),
]


# tall tufted headboard
OUT += [
    beds.headboard("furniture.bed.headboard.tall.a", "Tall Tufted Headboard",
                    "Extra-tall (1.25m) fully tufted headboard — hotel-luxe bedroom "
                    "statement. Reuses the tufted headboard builder with the diamond "
                    "map.", upholstered=True),
]


# diwan with side rail (against-wall)
def diwan_rail(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "diwan"], note)
    mW = r.m(mat_wood("teak_aged", "#7d5c38", 0.7))
    mF = r.m(M(TEX["razai"], "#c9bfa8", 0.95))
    r.variants = [V("natural", None, None), V("indigo", None, "#3f4c74"),
                  V("brick", None, "#8a3a34")]
    L, Wd = 1.9, 0.85
    r.add(
        box(L - 0.02, 0.10, 0.07, (0, 0.30, Wd / 2 - 0.035), mW),
        box(L - 0.02, 0.10, 0.07, (0, 0.30, -Wd / 2 + 0.035), mW),
        box(0.07, 0.10, Wd - 0.02, (-L / 2 + 0.035, 0.30, 0), mW),
        box(0.07, 0.10, Wd - 0.02, (L / 2 - 0.035, 0.30, 0), mW),
        box(L - 0.10, 0.05, Wd - 0.10, (0, 0.36, 0), mW),
        box(L - 0.08, 0.12, Wd - 0.08, (0, 0.44, 0), mF, uv={"scale": [4, 2]}),
        box(L - 0.14, 0.04, Wd - 0.14, (0, 0.52, 0), mF, uv={"scale": [4, 2]}),
        # low back rail on one long side
        box(L - 0.06, 0.24, 0.05, (0, 0.56, Wd / 2 - 0.025), mW),
    )
    for lx, lz in ((-L / 2 + 0.08, Wd / 2 - 0.08), (L / 2 - 0.08, Wd / 2 - 0.08),
                   (-L / 2 + 0.08, -Wd / 2 + 0.08), (L / 2 - 0.08, -Wd / 2 + 0.08)):
        r.add(cyl(0.016, 0.024, 0.30, (lx, 0.15, lz), mW, seg=5))
    r.lod(
        [box(L - 0.02, 0.10, 0.07, (0, 0.30, Wd / 2 - 0.035), mW),
         box(L - 0.02, 0.10, 0.07, (0, 0.30, -Wd / 2 + 0.035), mW),
         box(0.07, 0.10, Wd - 0.02, (-L / 2 + 0.035, 0.30, 0), mW, mirror="x"),
         box(L - 0.08, 0.14, Wd - 0.08, (0, 0.46, 0), mF),
         box(L - 0.06, 0.26, 0.06, (0, 0.56, Wd / 2 - 0.03), mW)],
        [box(L - 0.04, 0.14, Wd - 0.04, (0, 0.37, 0), mW),
         box(L - 0.08, 0.14, Wd - 0.08, (0, 0.50, 0), mF),
         box(L - 0.06, 0.28, 0.08, (0, 0.56, Wd / 2 - 0.04), mW)],
    )
    return r


OUT += [
    diwan_rail("furniture.diwan.rail.a", "Diwan (with back rail)",
               "Diwan with a low wooden back rail along one side — the made-up "
               "hallway diwan against the wall; scatter the cushions."),
]


# jute rug + mora square
OUT += [
    bedding.carpet("furniture.carpet.jute.a", "Jute Area Rug",
                   "Handwoven jute area rug 5x7ft — natural fiber, rough underfoot, "
                   "forever. Reuses the jute weave map.", kind="chataai"),
]


def mora_square(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "mora", "heritage"], note)
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    mR = r.m(M(TEX["jute"], "#d9c9a5", 0.95, 0.0))
    r.variants = [V("natural", None, None), V("dark_weave", None, "#b8a06a"),
                  V("red_weave", None, "#c98868")]
    h = 0.30
    r.add(
        box(0.30, 0.022, 0.30, (0, h - 0.011, 0), mR),
        box(0.035, 0.02, 0.30, (-0.13, h - 0.008, 0), mR, mirror="x"),
        box(0.30, 0.02, 0.035, (0, h - 0.006, -0.13), mR, mirror="z"),
        box(0.03, h, 0.03, (-0.115, h / 2, 0.115), mW, rot=[0, 0, 8], mirror="x"),
        box(0.03, h, 0.03, (-0.115, h / 2, -0.115), mW, rot=[0, 0, 8], mirror="x"),
        cyl(0.115, 0.115, 0.012, (0, 0.13, 0), mR, seg=8, capped=False),
    )
    r.lod(
        [box(0.30, 0.035, 0.30, (0, h - 0.017, 0), mR),
         box(0.03, h, 0.03, (-0.115, h / 2, 0.115), mW, rot=[0, 0, 8], mirror="x")],
        [cone(0.19, h, (0, h / 2, 0), mR, seg=5)],
    )
    return r


OUT += [
    mora_square("furniture.stool.mora.square.a", "Mora Woven Stool (square)",
                "Square-top mora with cross-weave and rope ring — the same weave "
                "language in a compact 300mm seat."),
]


# dressing corner unit
OUT += [
    storage.dressing_table("furniture.dressing.corner.a", "Corner Dressing Table",
                           "Compact 800mm dressing table angled into the bedroom "
                           "corner; mirror + single drawer stack.", compact=True),
]


# tall TV boy
def tv_tallboy(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "living", "tv"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    r.variants = [V("walnut", None), V("black", "#2c2c2e"), V("white", "#e3ded2")]
    W, D, H = 0.60, 0.42, 1.30
    r.add(
        box(W, H - 0.04, 0.02, (0, H / 2, -D / 2 + 0.01), mW),
        box(0.02, H - 0.04, D, (-W / 2 + 0.01, H / 2, 0), mW),
        box(0.02, H - 0.04, D, (W / 2 - 0.01, H / 2, 0), mW),
        box(W, 0.03, D, (0, H - 0.015, 0), mW),
        box(W, 0.03, D, (0, 0.015, 0), mW),
        box(W - 0.06, 0.42, 0.025, (0, H - 0.28, D / 2 - 0.01), mW),
        box(W - 0.06, 0.42, 0.025, (0, 0.75, D / 2 - 0.01), mW),
        box(0.03, 0.03, 0.03, (-W / 2 + 0.05, H / 2, D / 2), mW, mirror="x"),
    )
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    tv_tallboy("furniture.tv.tallboy.a", "TV Tallboy (CRT height)",
               "Tall TV cabinet 600x420x1300 — the CRT-era height that now holds "
               "the set-top box and router."),
]


# office steel cupboard
def steel_cupboard(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "office", "storage", "metal"], note)
    mM = r.m(mat_painted_metal("#8b939a", 0.5, tex="scuff"))
    mH = r.m(mat_steel("#c8ccd0", 0.35, 0.9))
    r.variants = [V("grey", None, None), V("cream", "#d9d2c0", None),
                  V("green", "#4a6b50", None)]
    W, D, H = 0.90, 0.45, 1.95
    r.add(
        box(W, H - 0.06, 0.02, (0, (H - 0.06) / 2 + 0.03, -D / 2 + 0.01), mM),
        box(0.025, H - 0.06, D, (-W / 2 + 0.012, (H - 0.06) / 2 + 0.03, 0), mM),
        box(0.025, H - 0.06, D, (W / 2 - 0.012, (H - 0.06) / 2 + 0.03, 0), mM),
        box(W, 0.025, D, (0, H - 0.025, 0), mM),
        box(W - 0.06, 0.02, D - 0.06, (0, 1.10, 0), mM),
        box(W - 0.06, 0.02, D - 0.06, (0, 0.45, 0), mM),
        # twin doors + flush handles
        box(0.42, H - 0.16, 0.022, (-0.235, (H - 0.06) / 2 + 0.03, D / 2 - 0.005), mM,
            uv={"scale": [1, 3]}),
        box(0.42, H - 0.16, 0.022, (0.235, (H - 0.06) / 2 + 0.03, D / 2 - 0.005), mM,
            uv={"scale": [1, 3]}),
        box(0.03, 0.14, 0.02, (-0.05, 1.05, D / 2 + 0.008), mH),
        box(0.03, 0.14, 0.02, (0.05, 1.05, D / 2 + 0.008), mH),
        box(0.05, 0.06, 0.05, (-W / 2 + 0.05, 0.03, D / 2 - 0.06), mH, mirror="x"),
        box(0.05, 0.06, 0.05, (-W / 2 + 0.05, 0.03, -D / 2 + 0.06), mH, mirror="x"),
    )
    r.lod(
        [box(W, H - 0.06, D, (0, (H - 0.06) / 2 + 0.03, 0), mM),
         box(0.03, 0.10, 0.05, (-W / 2 + 0.05, 0.05, D / 2 - 0.06), mH, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    steel_cupboard("furniture.office.cupboard.a", "Office Steel Cupboard",
                   "Reference: full-height steel office cupboard 900x450x1950 — "
                   "records, registers and the office cricket kit; the sarkari "
                   "office staple."),
]


# rocking loveseat (jhula-style bench rocker)
def rocking_bench(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "cane", "heritage",
                            "rocking"], note, klass="detail")
    mW = r.m(mat_wood("teak_a", "#8a6a42", 0.6))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("teak", None, None), V("dark", "#5a3a22", None),
                  V("white_wash", "#d9cdb4", "#e3d6b8")]
    W = 1.05
    r.add(
        tube([(-0.34, 0.06, -0.30), (-0.12, 0.025, -0.30), (0.18, 0.02, -0.30),
              (0.40, 0.05, -0.30)], 0.024, mW, seg=4, mirror="x"),
        box(0.05, 0.42, 0.05, (-0.44, 0.26, 0.16), mW),
        box(0.05, 0.42, 0.05, (0.44, 0.26, 0.16), mW),
        box(0.05, 0.70, 0.05, (-0.44, 0.48, -0.24), mW, rot=[12, 0, 0]),
        box(0.05, 0.70, 0.05, (0.44, 0.48, -0.24), mW, rot=[12, 0, 0]),
        box(W + 0.06, 0.05, 0.44, (0, 0.47, 0.02), mW),
        plane(0.92, 0.38, (0, 0.495, 0.02), mC, rot=[-90, 0, 0]),
        box(W - 0.02, 0.36, 0.04, (0, 0.72, -0.28), mC, rot=[14, 0, 0]),
        box(W + 0.04, 0.07, 0.05, (0, 0.925, -0.365), mW, rot=[14, 0, 0]),
        box(0.07, 0.20, 0.40, (-0.50, 0.60, 0.0), mW, rot=[0, 0, -8], mirror="x"),
    )
    r.lod(
        [tube([(-0.34, 0.06, -0.30), (0.05, 0.02, -0.30), (0.40, 0.05, -0.30)], 0.026,
              mW, seg=3, mirror="x"),
         box(W + 0.06, 0.06, 0.44, (0, 0.47, 0.02), mW),
         box(0.05, 0.42, 0.05, (-0.44, 0.26, 0.14), mW, mirror="x"),
         box(0.05, 0.72, 0.05, (-0.44, 0.48, -0.23), mW, rot=[12, 0, 0], mirror="x"),
         box(W - 0.02, 0.40, 0.06, (0, 0.72, -0.26), mC, rot=[14, 0, 0])],
        [box(0.80, 0.06, 0.06, (0.03, 0.035, 0.0), mW),
         box(1.10, 0.50, 0.46, (0, 0.35, 0.0), mW),
         box(W, 0.44, 0.08, (0, 0.72, -0.24), mC, rot=[14, 0, 0])],
    )
    return r


OUT += [
    rocking_bench("furniture.chair.rocking.loveseat.a", "Cane Rocking Loveseat",
                  "Two-seater cane rocking bench on curved rockers — the verandah "
                  "jhula's grounded cousin; grandparent-approved for two. Class "
                  "detail for the rocker tubes."),
]


# ============================================================ the last 10
# rocking monoblock (real product)
def mono_rock(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "plastic", "rocking"], note)
    mP = r.m(mat_plastic("#c0392b", 0.45))
    r.variants = [V("red", None), V("blue", "#2e5a8f"), V("white", "#e8e2d0"),
                  V("yellow", "#d9a521")]
    sc = 1.0
    sw = 0.46
    r.add(
        box(sw, 0.028, 0.42, (0, 0.46, 0), mP),
        box(sw * 0.96, 0.02, 0.05, (0, 0.45, 0.215), mP),
        box(sw * 0.98, 0.30, 0.026, (0, 0.645, -0.19), mP, rot=[-10, 0, 0]),
        box(sw * 0.90, 0.10, 0.03, (0, 0.82, -0.233), mP, rot=[-16, 0, 0]),
        box(0.034, 0.42, 0.05, (-0.19, 0.25, 0.17), mP, rot=[0, 0, -2.5], mirror="x"),
        box(0.034, 0.42, 0.05, (-0.19, 0.25, -0.17), mP, rot=[0, 0, -2.5], mirror="x"),
        # skid runners instead of feet
        box(0.05, 0.05, 0.52, (-0.20, 0.045, 0.0), mP, mirror="x"),
        box(0.034, 0.06, 0.46, (-0.20, 0.29, 0.0), mP, rot=[3, 0, 0], mirror="x"),
    )
    r.lod(
        [box(sw, 0.04, 0.42, (0, 0.46, 0), mP),
         box(sw, 0.30, 0.05, (0, 0.65, -0.18), mP, rot=[-12, 0, 0]),
         box(0.05, 0.05, 0.52, (-0.20, 0.045, 0.0), mP, mirror="x")],
        [box(sw, 0.04, 0.42, (0, 0.46, 0), mP),
         box(sw, 0.28, 0.05, (0, 0.65, -0.17), mP, rot=[-12, 0, 0]),
         box(0.44, 0.06, 0.52, (0, 0.05, 0), mP)],
    )
    return r


OUT += [
    mono_rock("furniture.chair.mono.rock.a", "Rocking Monoblock Chair",
              "The rocking monoblock — Supreme's moulded rocker on skid runners; "
              "the terrace evening chair. Same shell language, rocking base."),
]


# king pillow pair
def pillows_king(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bedding"], note)
    mF = r.m(mat_fabric("#f2eee2", 0.95, tex="razai"))
    r.variants = [V("ivory", None), V("indigo", "#5a6a8a"), V("mustard", "#c9973a"),
                  V("jaipur_pink", "#d97b8f")]
    r.add(
        box(0.56, 0.15, 0.86, (-0.30, 0.085, 0), mF, rot=[0, 0, -2], uv={"scale": [2, 2]}),
        box(0.50, 0.05, 0.80, (-0.30, 0.185, 0.01), mF, rot=[0, 0, -2], uv={"scale": [2, 2]}),
        box(0.56, 0.15, 0.86, (0.30, 0.085, 0.04), mF, rot=[0, 0, 2], uv={"scale": [2, 2]}),
        box(0.50, 0.05, 0.80, (0.30, 0.185, 0.05), mF, rot=[0, 0, 2], uv={"scale": [2, 2]}),
    )
    r.lod([box(0.56, 0.19, 0.86, (-0.30, 0.10, 0), mF),
           box(0.56, 0.19, 0.86, (0.30, 0.10, 0.04), mF)],
          [box(1.16, 0.20, 0.86, (0, 0.10, 0), mF)])
    return r


OUT += [
    pillows_king("furniture.bedding.pillows.king.a", "King Pillow Pair",
                 "King-size pillow pair (560x860mm) leaning on the headboard — "
                 "the master-bedroom dress set."),
]


# cane nightstand with drawer
def nightstand_cane(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "side", "cane"], note)
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("natural", None, None), V("honey", None, "#e0b877"),
                  V("walnut", "#7a5a34", "#c9a869")]
    W, H = 0.44, 0.56
    r.add(
        box(W, 0.03, 0.40, (0, H - 0.015, 0), mW),
        box(0.033, H - 0.06, 0.40, (-W / 2 + 0.016, (H - 0.06) / 2 + 0.03, 0), mW,
            mirror="x"),
        box(W - 0.04, 0.05, 0.015, (0, H - 0.08, 0.19), mW),  # drawer face w/ cane front
        plane(0.30, 0.04, (0, H - 0.08, 0.20), mC),
        cyl(0.007, 0.007, 0.08, (0, H - 0.08, 0.21), mW, seg=4, rot=[90, 0, 0]),
        plane(W - 0.10, 0.16, (0, 0.30, 0.195), mC),           # cane lower panel
        box(W - 0.08, 0.02, 0.34, (0, 0.22, 0), mW),
    )
    r.lod(
        [box(W, 0.04, 0.40, (0, H - 0.02, 0), mW),
         box(0.033, H - 0.06, 0.40, (-W / 2 + 0.016, (H - 0.06) / 2 + 0.03, 0), mW,
             mirror="x")],
        [box(W, H, 0.40, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    nightstand_cane("furniture.table.side.cane.b", "Cane Nightstand (drawer)",
                    "Cane-front nightstand with drawer — pairs with the cane bed "
                    "sets of the cane furniture family."),
]


# kids plastic stool
OUT += [
    stools.stool_plastic("furniture.stool.plastic.kids.a", "Kids Plastic Stool",
                         "Kids-size plastic stool (60% height, 270mm) — the little "
                         "helper for brushing teeth.", tall=False, color="#3f7a4a"),
]


# long ottoman bench
def ottoman_bench(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "ottoman"], note)
    mF = r.m(mat_fabric("#b8a88f", 0.95, tex="velvet"))
    mW = r.m(mat_wood("teak_b", "#7a5230", 0.5))
    r.variants = [V("cream", None, None), V("indigo", "#3f4c74", None),
                  V("mustard", "#c9973a", None), V("brick", "#8a3a34", None)]
    r.add(
        box(1.10, 0.32, 0.42, (0, 0.22, 0), mF, uv={"scale": [3, 1]}),
        box(1.14, 0.06, 0.45, (0, 0.41, 0), mF),
        box(0.05, 0.12, 0.05, (-0.50, 0.06, 0.15), mW, mirror="x"),
        box(0.05, 0.12, 0.05, (-0.50, 0.06, -0.15), mW, mirror="x"),
    )
    r.lod([box(1.10, 0.44, 0.42, (0, 0.22, 0), mF),
           box(0.05, 0.12, 0.05, (-0.50, 0.06, 0.15), mW, mirror="x")],
          [box(1.14, 0.46, 0.45, (0, 0.23, 0), mF)])
    return r


OUT += [
    ottoman_bench("furniture.sofa.ottoman.bench.a", "Long Ottoman Bench",
                  "Long ottoman bench 1100x450x440 — footrest for the whole sofa, "
                  "extra seating when guests overflow."),
]


# single razai (folded)
OUT += [
    bedding.razai_stack("furniture.bedding.razai.single.a", "Razai (single, folded)",
                        "One folded razai — light winter quilt in block print, "
                        "folded at the bed head for the nap."),
]


# bookshelf with hutch
def bookshelf_hutch(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "bookshelf"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mB = r.m(M(TEX["books"], "#ffffff", 0.85, 0.0))
    r.variants = [V("walnut", None, None), V("maple", None, "#c9a877"),
                  V("white", None, "#e3ded2")]
    W, D, H = 0.90, 0.32, 2.10
    # base cupboard + open shelves above
    r.add(
        box(0.025, H, D, (-W / 2 + 0.012, H / 2, 0), mW),
        box(0.025, H, D, (W / 2 - 0.012, H / 2, 0), mW),
        box(W, 0.03, D, (0, H - 0.015, 0), mW),
        box(W - 0.04, 0.55, 0.02, (0, 0.60, -D / 2 + 0.01), mW),   # cupboard back
        box(W - 0.06, 0.52, 0.022, (0, 0.58, D / 2 - 0.008), mW),  # cupboard doors
        cyl(0.008, 0.008, 0.10, (-0.05, 0.58, D / 2), mW, seg=4, rot=[90, 0, 0]),
        cyl(0.008, 0.008, 0.10, (0.05, 0.58, D / 2), mW, seg=4, rot=[90, 0, 0]),
    )
    for i, y in enumerate((0.95, 1.28, 1.61, 1.94)):
        r.add(box(W - 0.05, 0.022, D - 0.02, (0, y, 0), mW))
        if i < 3:
            r.add(box(W - 0.12, 0.24, 0.16, (0, y + 0.13, -D / 2 + 0.10), mB,
                      uv={"scale": [1, 0.25], "offset": [0, i * 0.25]}))
    r.lod(
        [box(0.025, H, D, (-W / 2 + 0.012, H / 2, 0), mW, mirror="x"),
         box(W - 0.05, 0.022, D - 0.02, (0, 1.3, 0), mW),
         box(W - 0.05, 0.022, D - 0.02, (0, 1.9, 0), mW),
         box(W - 0.06, 0.55, D, (0, 0.58, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bookshelf_hutch("furniture.shelf.book.hutch.a", "Bookshelf with Cupboard Base",
                    "Bookshelf over a closed cupboard base — books up, board games "
                    "behind doors; the library wall unit."),
]


# study corner unit (L-shaped desk)
def study_corner(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "office", "study", "corner"], note)
    mT = r.m(mat_wood("ply", "#b8905c", 0.6))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e"), V("white", "#e3ded2")]
    W, D, H = 1.40, 1.20, 0.75
    r.add(
        box(W, 0.028, 0.60, (-0.20, H - 0.014, 0.10), mT),           # main desk
        box(0.60, 0.028, D - 0.62, (W / 2 - 0.32, H - 0.014, -0.28), mT),  # return wing
        box(0.50, 0.42, 0.55, (-0.52, 0.48, 0.10), mT),               # drawer pedestal
        box(0.46, 0.115, 0.015, (-0.52, 0.62, 0.38), mT),
        box(0.46, 0.115, 0.015, (-0.52, 0.50, 0.38), mT),
        cyl(0.007, 0.007, 0.10, (-0.52, 0.62, 0.39), mT, seg=4, rot=[90, 0, 0]),
        cyl(0.007, 0.007, 0.10, (-0.52, 0.50, 0.39), mT, seg=4, rot=[90, 0, 0]),
        box(0.04, H - 0.04, 0.04, (0.44, (H - 0.04) / 2, 0.37), mT, mirror="x"),
        box(0.04, H - 0.04, 0.04, (0.44, (H - 0.04) / 2, -0.55), mT, mirror="x"),
        box(0.04, 0.50, 0.04, (W / 2 - 0.04, 0.25, -0.85), mT, mirror="z"),
    )
    r.lod(
        [box(W, 0.035, 0.62, (-0.20, H - 0.018, 0.08), mT),
         box(0.62, 0.035, 0.58, (W / 2 - 0.31, H - 0.018, -0.28), mT),
         box(0.50, 0.44, 0.55, (-0.52, 0.48, 0.10), mT)],
        [box(1.70, 0.04, 1.10, (0.10, H - 0.02, -0.10), mT),
         box(0.50, 0.50, 0.55, (-0.52, 0.48, 0.10), mT)],
    )
    return r


OUT += [
    study_corner("furniture.table.study.corner.a", "Corner Study Desk (L-shaped)",
                 "L-shaped corner study desk — main run + return wing with drawer "
                 "pedestal; the work-from-home upgrade."),
]
