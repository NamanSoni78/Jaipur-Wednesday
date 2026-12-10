#!/usr/bin/env python3
"""storage.py — W7 furniture: steel almirahs, wardrobes, dressing tables,
TV cabinets, shoe racks, bookshelves, crockery units, trunks, sideboards,
chests of drawers, plastic drawer towers, under-bed boxes.

Real references:
  * Godrej steel almirah: single-door 760x455x1830; double 915x510x1830;
    triple/locker units 1050x530x1950 — India's storage icon since 1923
  * wooden wardrobe 2-door 900x570x2050; 3-door with mirror 1200x600x2100
  * steel trunk (college khatola): 810x460x500, multi-lock front
  * bookshelf 5-tier 800x300x1800; crockery unit with glass shutters
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, extrude, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, mat_glass, mat_mirror, pad_variants,
                    STEEL_ALMIRAH_VARIANTS, PAINTED_WOOD_VARIANTS)

OUT = []


# ============================================================ steel almirahs
def almirah(rid, label, note, doors=2, mirror=False, locker=False, slim=False,
            worn=False, color="#8b939a"):
    """The Godrej-style steel almirah — India's national storage."""
    r = Recipe(rid, label, ["furniture", "interior", "storage", "almirah", "metal"], note)
    tex = "rust" if worn else "scuff"
    mM = r.m(mat_painted_metal(color, 0.6 if worn else 0.5, tex=tex))
    mH = r.m(mat_steel("#c8ccd0", 0.35, 0.9))   # handles/hardware
    r.variants = pad_variants(STEEL_ALMIRAH_VARIANTS, 2)
    if slim:
        W, D, H = 0.66, 0.44, 1.72
    else:
        W, D, H = (0.92, 0.50, 1.83) if doors == 2 else ((1.05, 0.53, 1.83) if doors == 3
                                                         else (0.78, 0.48, 1.83))
    # body shell (hollow front), back plate
    r.add(
        box(W, H - 0.12, 0.02, (0, (H - 0.12) / 2 + 0.06, -D / 2 + 0.01), mM),   # back
        box(0.03, H - 0.12, D, (-W / 2 + 0.015, (H - 0.12) / 2 + 0.06, 0), mM),  # side L
        box(0.03, H - 0.12, D, (W / 2 - 0.015, (H - 0.12) / 2 + 0.06, 0), mM),   # side R
        box(W, 0.03, D, (0, H - 0.09, 0), mM),                                    # top
        box(W - 0.06, 0.025, D - 0.06, (0, 0.30, 0), mM),                         # mid shelf
        box(W - 0.06, 0.025, D - 0.06, (0, 0.90, 0), mM),                         # shelf 2
        box(W - 0.06, 0.025, D - 0.06, (0, 1.50, 0), mM),                         # shelf 3
        box(W - 0.06, 0.05, D, (0, 0.045, 0), mM),                                # bottom
    )
    # doors: panels proud of the frame + vertical pull handles
    dw = (W - 0.04) / doors
    for i in range(doors):
        cx = -W / 2 + 0.02 + dw * (i + 0.5)
        r.add(box(dw - 0.015, H - 0.18, 0.025, (cx, (H - 0.12) / 2 + 0.06, D / 2 - 0.005), mM,
                  uv={"scale": [1, 3]}))
        hx = cx + dw / 2 - 0.045 if i < doors - 1 else cx - dw / 2 + 0.045
        r.add(box(0.022, 0.16, 0.028, (hx, 1.05, D / 2 + 0.015), mH))
        r.add(box(0.022, 0.16, 0.028, (hx, 0.55, D / 2 + 0.015), mH))
    if mirror:
        mI = r.m(mat_mirror())  # mirror panel on first door
        r.variants = pad_variants(STEEL_ALMIRAH_VARIANTS, 3)
        r.add(plane(dw - 0.10, (H - 0.18) * 0.5,
                    (-W / 2 + 0.02 + dw * 0.5, (H - 0.12) / 2 + 0.06, D / 2 + 0.012),
                    mI))
    if locker:
        r.add(box(W - 0.10, 0.24, 0.03, (0, H - 0.30, D / 2 - 0.02), mM),        # locker box
              cyl(0.014, 0.014, 0.035, (0, H - 0.30, D / 2 + 0.005), mH, seg=6,
                  rot=[90, 0, 0]))                                                # lock dial
    # feet
    r.add(box(0.05, 0.06, 0.05, (-W / 2 + 0.05, 0.03, D / 2 - 0.06), mH, mirror="x"),
          box(0.05, 0.06, 0.05, (-W / 2 + 0.05, 0.03, -D / 2 + 0.06), mH, mirror="x"))
    r.lod(
        [box(W, H - 0.12, D, (0, (H - 0.12) / 2 + 0.06, 0), mM),
         box(W, 0.05, D, (0, H - 0.09, 0), mM),
         box(0.03, 0.10, 0.05, (-W / 2 + 0.05, 0.05, D / 2 - 0.06), mH, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    almirah("furniture.almirah.steel.a", "Steel Almirah (double door, grey)",
            "Reference: the Godrej-style double-door steel almirah, 915x510x1830mm — "
            "THE storage icon of Indian homes since the 1930s. Ventilated shelves, "
            "vertical pull handles, battleship-grey enamel with scuffs. Variants "
            "across the real almirah palette."),
    almirah("furniture.almirah.steel.b", "Steel Almirah (single door)",
            "Single-door steel almirah 780x480x1830 — the PG room and small bedroom "
            "unit.", doors=1),
    almirah("furniture.almirah.steel.c", "Steel Almirah (triple door)",
            "Triple-door almirah 1050x530x1830 — the joint-family mega unit.",
            doors=3),
    almirah("furniture.almirah.steel.d", "Steel Almirah (with mirror)",
            "Double-door almirah with mirror panel on the left door — the dressing "
            "combo unit.", mirror=True),
    almirah("furniture.almirah.steel.e", "Steel Almirah (with locker box)",
            "Almirah with the top locker box and dial lock — documents and jewellery "
            "live up top, behind the little door.", locker=True),
    almirah("furniture.almirah.steel.f", "Steel Almirah (slim wardrobe)",
            "Slim 660mm almirah for narrow rooms and corridors.", slim=True),
    almirah("furniture.almirah.steel.g", "Steel Almirah (worn, rusting)",
            "The almirah after 30 monsoons: enamel chipped, rust at the feet and "
            "handle plates — still locking perfectly.", worn=True, color="#9a8272"),
    almirah("furniture.almirah.steel.h", "Steel Almirah (cream, marriage set)",
            "Cream almirah from the marriage furniture set — the colour every Indian "
            "bride's family bought in 1998.", color="#d9d2c0"),
]


# ============================================================ wooden wardrobes
def wardrobe(rid, label, note, doors=2, mirror=False, open_rack=False, carved=False,
             loft=False, color="#6e4226"):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "wardrobe"], note)
    mW = r.m(mat_wood("rosewood" if not carved else "teak_a", color,
                      0.7 if carved else 0.5))
    mH = r.m(mat_steel("#b8a05e", 0.35, 0.85))
    r.variants = [V("sheesham", None, None), V("walnut", "#5a3a22", None),
                  V("white", "#e3ded2", None), V("teal", "#3f7f86", None),
                  V("jaipur_pink", "#d97b8f", None)]
    W = 0.92 if doors == 2 else (1.22 if doors == 3 else 1.55)
    D, H = 0.58, 2.06
    # carcass
    r.add(
        box(W, 0.04, D, (0, H - 0.02, 0), mW),                       # top
        box(W, 0.04, D, (0, 0.02, 0), mW),                           # bottom
        box(0.04, H, D, (-W / 2 + 0.02, H / 2, 0), mW),              # side L
        box(0.04, H, D, (W / 2 - 0.02, H / 2, 0), mW),               # side R
        box(W - 0.06, H - 0.10, 0.02, (0, H / 2, -D / 2 + 0.01), mW),  # back ply
        box(0.04, 0.05, 0.05, (-W / 2 + 0.05, 0.025, D / 2 - 0.07), mW, mirror="x"),
        box(0.04, 0.05, 0.05, (-W / 2 + 0.05, 0.025, -D / 2 + 0.07), mW, mirror="x"),
    )
    if loft:
        r.add(box(W, 0.42, D, (0, H + 0.23, 0), mW),
              box(W - 0.06, 0.38, 0.025, (0, H + 0.23, D / 2 - 0.012), mW))
    if open_rack:
        # open unit with shelves + hanging rod
        r.add(box(W - 0.10, 0.025, D - 0.06, (0, 0.55, 0), mW),
              box(W - 0.10, 0.025, D - 0.06, (0, 1.10, 0), mW),
              box(W - 0.10, 0.025, D - 0.06, (0, 1.65, 0), mW),
              cyl(0.012, 0.012, W - 0.12, (0, 1.86, 0.05), mH, seg=5, rot=[0, 0, 90]))
    else:
        dw = (W - 0.06) / doors
        for i in range(doors):
            cx = -W / 2 + 0.03 + dw * (i + 0.5)
            r.add(box(dw - 0.02, H - 0.10, 0.03, (cx, H / 2, D / 2 - 0.005), mW,
                      uv={"scale": [1, 3]}))
            hx = cx + dw / 2 - 0.05 if i < doors - 1 else cx - dw / 2 + 0.05
            r.add(cyl(0.011, 0.011, 0.14, (hx, 1.10, D / 2 + 0.02), mH, seg=5,
                      rot=[90, 0, 0]))
        if mirror:
            mid = doors // 2
            cx = -W / 2 + 0.03 + dw * (mid - 0.5) if doors == 3 else 0
            mI = r.m(mat_mirror())
            r.variants = [V("sheesham", None, None, None), V("walnut", "#5a3a22", None, None),
                          V("white", "#e3ded2", None, None), V("teal", "#3f7f86", None, None)]
            r.add(plane(dw - 0.16, 1.30, (cx, 1.30, D / 2 + 0.015), mI))
    if carved:  # cornice + plinth moldings
        r.add(box(W + 0.06, 0.07, D + 0.04, (0, H + 0.03, 0), mW),
              box(W + 0.04, 0.09, D + 0.02, (0, 0.075, 0), mW))
    r.lod(
        ([box(W, 0.44, D, (0, H + 0.23, 0), mW)] if loft else []) +
        [box(W, H, D, (0, H / 2, 0), mW),
         box(0.04, H, 0.05, (-W / 2 + 0.04, H / 2, D / 2 - 0.02), mW, mirror="x")],
        [box(W, H + (0.44 if loft else 0), D, (0, (H + (0.44 if loft else 0)) / 2, 0), mW)],
    )
    return r


OUT += [
    wardrobe("furniture.wardrobe.wood.a", "Wooden Wardrobe (2-door)",
             "Reference: sheesham 2-door wardrobe 920x580x2060mm with brass pulls — "
             "the bedroom standard; shelf + hanging space behind full-height doors."),
    wardrobe("furniture.wardrobe.wood.b", "Wooden Wardrobe (3-door, mirror)",
             "3-door wardrobe 1220mm with center mirror — the marriage-furniture "
             "classic.", doors=3, mirror=True),
    wardrobe("furniture.wardrobe.wood.c", "Wooden Wardrobe (open rack)",
             "Open wardrobe with shelves and hanging rod — the modern walk-in "
             "closet unit.", open_rack=True),
    wardrobe("furniture.wardrobe.wood.d", "Carved Heritage Wardrobe (corniced)",
             "Heritage wardrobe with carved cornice and plinth moldings — the haveli "
             "heirloom piece.", carved=True),
    wardrobe("furniture.wardrobe.wood.e", "Wardrobe with Loft (4-door)",
             "4-door wardrobe 1550mm with overhead loft — maximum storage for the "
             "joint family.", doors=4, loft=True),
    wardrobe("furniture.wardrobe.wood.f", "Wardrobe (painted teal)",
             "Painted wardrobe in teal enamel — the repainted hand-me-down that "
             "outlives every trend.", color="#3f7f86"),
]


# ============================================================ dressing tables
def dressing_table(rid, label, note, vintage=False, compact=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "dressing"], note)
    tex = "teak_aged" if vintage else "rosewood"
    base = "#7d5c38" if vintage else "#7a4e30"
    mW = r.m(mat_wood(tex, base, 0.7 if vintage else 0.5))
    mM = r.m(mat_mirror())
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.8))
    r.variants = [V("sheesham", None, None, None),
                  V("walnut", "#5a3a22", None, None),
                  V("white", "#e3ded2", None, None),
                  V("teal", "#3f7f86", None, None)]
    W = 0.80 if compact else 1.00
    D, H = 0.42, 0.76
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mW),                    # table top
        box(0.32, 0.36, D - 0.04, (W / 2 - 0.19, 0.50, 0), mW),    # drawer stack R
        box(0.30, 0.115, 0.015, (W / 2 - 0.19, 0.66, D / 2 - 0.005), mW),
        box(0.30, 0.115, 0.015, (W / 2 - 0.19, 0.54, D / 2 - 0.005), mW),
        cyl(0.007, 0.007, 0.10, (W / 2 - 0.19, 0.66, D / 2 + 0.005), mBr, seg=4,
            rot=[90, 0, 0]),
        cyl(0.007, 0.007, 0.10, (W / 2 - 0.19, 0.54, D / 2 + 0.005), mBr, seg=4,
            rot=[90, 0, 0]),
        box(0.04, H - 0.04, 0.04, (-W / 2 + 0.04, (H - 0.04) / 2, D / 2 - 0.04), mW,
            mirror="x"),
        box(0.04, H - 0.04, 0.04, (-W / 2 + 0.04, (H - 0.04) / 2, -D / 2 + 0.04), mW,
            mirror="x"),
        # mirror on frame
        box(0.56, 0.90, 0.03, (0 - (0.10 if compact else 0), 1.22, -D / 2 + 0.10), mW),
        plane(0.48, 0.80, (0 - (0.10 if compact else 0), 1.22, -D / 2 + 0.12), mM),
    )
    if vintage:
        r.add(box(0.62, 0.03, 0.035, (0, 1.68, -D / 2 + 0.105), mW),   # crest curve hint
              cone(0.018, 0.04, (-0.30, 1.71, -D / 2 + 0.10), mBr, seg=5, mirror="x"))
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mW),
         box(0.32, 0.40, D, (W / 2 - 0.19, 0.50, 0), mW),
         box(0.58, 0.94, 0.04, (0, 1.22, -D / 2 + 0.10), mW)],
        [box(W, 0.78, D, (0, 0.39, 0), mW),
         box(0.60, 0.96, 0.04, (0, 1.22, -D / 2 + 0.10), mW)],
    )
    return r


OUT += [
    dressing_table("furniture.dressing.table.a", "Dressing Table (mirror + drawers)",
                   "Reference: dressing table 1000x420x760 with 2-drawer stack and "
                   "big mirror — the traditional boudoir of Indian bedrooms."),
    dressing_table("furniture.dressing.table.b", "Dressing Table (vintage, crested)",
                   "Vintage dressing table with curved crest and brass finials — the "
                   "grandmother's vanity.", vintage=True),
    dressing_table("furniture.dressing.table.c", "Dressing Table (compact)",
                   "Compact 800mm dressing table for small rooms.", compact=True),
]


def dressing_stool(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "dressing"], note)
    mF = r.m(mat_fabric("#c9973a", 0.95, tex="velvet"))
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    r.variants = [V("mustard", None, None), V("cream", None, "#d9d2c0"),
                  V("indigo", None, "#3f4c74"), V("brick", None, "#8a3a34")]
    r.add(
        box(0.34, 0.05, 0.28, (0, 0.44, 0), mW),
        box(0.32, 0.07, 0.26, (0, 0.49, 0), mF),
        box(0.03, 0.44, 0.03, (-0.14, 0.22, 0.10), mW, mirror="x"),
        box(0.03, 0.44, 0.03, (-0.14, 0.22, -0.10), mW, mirror="x"),
        box(0.24, 0.02, 0.02, (0, 0.20, 0.10), mW),
        box(0.24, 0.02, 0.02, (0, 0.20, -0.10), mW),
    )
    r.lod([box(0.34, 0.10, 0.28, (0, 0.46, 0), mF),
           box(0.03, 0.44, 0.03, (-0.14, 0.22, 0.10), mW, mirror="x"),
           box(0.03, 0.44, 0.03, (-0.14, 0.22, -0.10), mW, mirror="x")],
          [box(0.34, 0.48, 0.28, (0, 0.24, 0), mW)])
    return r


OUT += [
    dressing_stool("furniture.dressing.stool.a", "Dressing Stool (padded)",
                   "The little padded stool that tucks under the dressing table — "
                   "part of every bedroom set."),
]


# ============================================================ TV cabinets
def tv_cabinet(rid, label, note, legs=False, trolley=False, color="#6e4226"):
    r = Recipe(rid, label, ["furniture", "interior", "living", "tv"], note)
    mW = r.m(mat_wood("rosewood", color, 0.5))
    mM = r.m(mat_painted_metal("#5a5e62", 0.5, tex="paint_worn"))
    r.variants = [V("walnut", None, None), V("black", "#2c2c2e", None),
                  V("white", "#e3ded2", None), V("teak", "#8a5a2e", None)]
    W, D, H = 1.50, 0.42, 0.48
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mW),                    # top
        box(W - 0.06, 0.24, 0.02, (0, 0.36, -D / 2 + 0.01), mW),   # back
        box(0.03, 0.30, D, (-W / 2 + 0.015, 0.33, 0), mW),         # side L
        box(0.03, 0.30, D, (W / 2 - 0.015, 0.33, 0), mW),          # side R
        box(W - 0.08, 0.025, 0.02, (0, 0.42, D / 2 - 0.03), mW),   # front rail
        # AV shelf behind the rail
        box(W - 0.10, 0.025, D - 0.08, (0, 0.22, 0), mW),
        # drawer faces + handles
        box((W - 0.12) / 2 - 0.01, 0.115, 0.015, (-W / 4 + 0.005, 0.13, D / 2 - 0.005), mW),
        box((W - 0.12) / 2 - 0.01, 0.115, 0.015, (W / 4 - 0.005, 0.13, D / 2 - 0.005), mW),
    )
    if legs:
        r.add(box(0.04, 0.16, 0.04, (-W / 2 + 0.06, 0.08, D / 2 - 0.06), mW, mirror="x"),
              box(0.04, 0.16, 0.04, (-W / 2 + 0.06, 0.08, -D / 2 + 0.06), mW, mirror="x"))
    if trolley:  # CRT-era trolley on casters
        r.add(cyl(0.025, 0.025, 0.10, (-W / 2 + 0.06, 0.05, D / 2 - 0.06), mM, seg=5,
                  rot=[0, 0, 12], mirror="x"),
              cyl(0.025, 0.025, 0.10, (-W / 2 + 0.06, 0.05, -D / 2 + 0.06), mM, seg=5,
                  rot=[0, 0, -12], mirror="x"))
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mW),
         box(W - 0.04, 0.32, D - 0.04, (0, 0.32, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    tv_cabinet("furniture.tv.cabinet.a", "TV Cabinet (low, wall-matching)",
               "Reference: TV unit 1500x420x480 — low console sized for a 43-55in "
               "panel; open AV shelf + drawer bank."),
    tv_cabinet("furniture.tv.cabinet.b", "TV Cabinet (on legs)",
               "Legged TV console — the lighter modern variant.", legs=True),
    tv_cabinet("furniture.tv.cabinet.c", "TV Trolley (CRT era, casters)",
               "Reference: the CRT television trolley on casters — 1990s drawing "
               "rooms wheeled the TV anywhere; AV shelf + drawer bank, scuffed "
               "frame.", trolley=True, color="#8a5a2e"),
    tv_cabinet("furniture.tv.cabinet.d", "TV Cabinet (black, modern)",
               "Matte-black modern TV console — the 2020s minimal unit.", color="#2c2c2e"),
]


# ============================================================ shoe racks
def shoe_rack(rid, label, note, closed=False, steps=3, bench=False):
    r = Recipe(rid, label, ["furniture", "interior", "hall", "shoe"], note)
    mW = r.m(mat_wood("ply" if not closed else "rosewood", "#b8905c" if not closed else "#6e4226",
                      0.65 if not closed else 0.5))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e"), V("white", "#e3ded2"),
                  V("teal", "#3f7f86")]
    if closed:
        W, D, H = 0.70, 0.32, 0.90
        r.add(
            box(W, H - 0.04, 0.02, (0, H / 2, -D / 2 + 0.01), mW),
            box(0.02, H - 0.04, D, (-W / 2 + 0.01, H / 2, 0), mW, mirror=None),
            box(0.02, H - 0.04, D, (W / 2 - 0.01, H / 2, 0), mW),
            box(W, 0.03, D, (0, H - 0.015, 0), mW),
            box(W, 0.03, D, (0, 0.015, 0), mW),
            box(W - 0.08, 0.24, 0.025, (0, H / 2, D / 2 - 0.01), mW),  # louvre door
            box(0.02, 0.10, 0.02, (W / 2 - 0.06, H / 2, D / 2 + 0.005), mW),
        )
    elif bench:
        W, D, H = 0.90, 0.32, 0.46
        r.add(
            box(W, 0.035, D, (0, H - 0.018, 0), mW),
            box(W - 0.10, 0.025, D - 0.06, (0, 0.24, 0), mW),
            box(0.04, H - 0.04, 0.04, (-W / 2 + 0.05, (H - 0.04) / 2, D / 2 - 0.05),
                mW, mirror="x"),
            box(0.04, H - 0.04, 0.04, (-W / 2 + 0.05, (H - 0.04) / 2, -D / 2 + 0.05),
                mW, mirror="x"),
        )
    else:
        W, D = 0.62, 0.28
        sh = 0.26
        H = sh * steps + 0.06
        for i in range(steps):
            y = 0.06 + sh * i
            r.add(box(W, 0.022, D - i * 0.02, (0, y, i * 0.01), mW))
        # side panels
        r.add(box(0.02, H, 0.28, (-W / 2 + 0.01, H / 2, 0.05), mW, mirror="x"))
    r.lod(
        ([box(W, H, D, (0, H / 2, 0), mW)] if closed or bench else
         [box(W, H - 0.10, D, (0, (H - 0.10) / 2 + 0.06, 0.02), mW)]),
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    shoe_rack("furniture.shoe.rack.closed.a", "Shoe Rack (closed door)",
              "Reference: closed shoe cabinet 700x320x900 with louvre-look door — "
              "chappals out of sight, smell contained."),
    shoe_rack("furniture.shoe.rack.steps.a", "Shoe Rack (3-step open)",
              "Open 3-step shoe rack — the entrance standard; 62cm wide, steps at "
              "260/520/780mm."),
    shoe_rack("furniture.shoe.rack.steps.b", "Shoe Rack (4-step open)",
              "Taller 4-step shoe rack for bigger families.", steps=4),
    shoe_rack("furniture.shoe.rack.bench.a", "Shoe Bench (with rack shelf)",
              "Shoe bench — sit to tie laces, shoes on the shelf below.", bench=True),
]


# ============================================================ bookshelves
def bookshelf(rid, label, note, tiers=5, books="none", corner=False, ladder=False):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "bookshelf"], note)
    mW = r.m(mat_wood("ply" if ladder else "rosewood", "#b8905c" if ladder else "#6e4226",
                      0.65 if ladder else 0.5))
    mB = r.m(M(TEX["books"], "#ffffff", 0.85, 0.0))
    # 2 material slots always (wood + book-row); empty shelves just show no books
    r.variants = [V("walnut", None, None), V("maple", None, "#c9a877"),
                  V("white", None, "#e3ded2"), V("teal", None, "#3f7f86")]
    if corner:
        W, D, H = 0.80, 0.80, 1.80
    else:
        W, D, H = 0.80, 0.30, 0.32 * tiers + 0.10
    # sides + shelves
    r.add(
        box(0.025, H, D, (-W / 2 + 0.012, H / 2, 0), mW),
        box(0.025, H, D, (W / 2 - 0.012, H / 2, 0), mW),
        box(W, 0.025, 0.02, (0, H - 0.012, -D / 2 + 0.01), mW),  # back top strip
    )
    n_shelves = tiers if not corner else 5
    for i in range(n_shelves + 1):
        y = 0.05 + (H - 0.10) * i / n_shelves
        if corner:
            r.add(box(W - 0.04, 0.022, D - 0.04, (0, y, 0), mW, rot=[0, 45, 0]))
        else:
            r.add(box(W - 0.04, 0.022, D - 0.02, (0, y, -0.005), mW))
        if books in ("full", "half") and i < n_shelves:
            # book row plane on each shelf (full) or alternate (half)
            if books == "full" or i % 2 == 0:
                r.add(box(W - 0.10, 0.24, 0.16, (0, y + 0.13, -D / 2 + 0.10), mB,
                          uv={"scale": [1, 1 / (n_shelves + 1)],
                              "offset": [0, i / (n_shelves + 1)]}))
    if ladder:  # leaning ladder shelf: shelves step back
        for i, p in enumerate(r.parts):
            if p["op"] == "box" and p["size"][1] == 0.022:
                p["pos"] = [p["pos"][0], p["pos"][1], p["pos"][2] + i * 0.045]
                p["rot"] = [0, 0, 0]
    r.lod(
        [box(0.025, H, D, (-W / 2 + 0.012, H / 2, 0), mW, mirror="x"),
         box(W - 0.04, 0.022, D - 0.02, (0, H / 2, 0), mW),
         box(W - 0.04, 0.022, D - 0.02, (0, H / 4, 0), mW),
         box(W - 0.04, 0.022, D - 0.02, (0, 3 * H / 4, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    bookshelf("furniture.shelf.book.a", "Bookshelf (3-tier)",
              "Reference: open bookshelf 800x300mm — 3 tiers; the student's first "
              "bookshelf."),
    bookshelf("furniture.shelf.book.b", "Bookshelf (5-tier)",
              "5-tier bookshelf 1.70m — the family library wall unit."),
    bookshelf("furniture.shelf.book.c", "Bookshelf (7-tier tall)",
              "7-tier 2.30m tall bookshelf — ceiling-height storage for the serious "
              "collection.", tiers=7),
    bookshelf("furniture.shelf.book.d", "Corner Shelf Unit (5-tier)",
              "Corner bookshelf with 45-degree rotated square shelves — uses the "
              "dead corner.", corner=True),
    bookshelf("furniture.shelf.book.e", "Ladder Shelf (4-tier)",
              "Leaning ladder shelf in ply — each tier steps back; the cafe-style "
              "display shelf.", tiers=4, ladder=True),
    bookshelf("furniture.shelf.books.full.a", "Bookshelf FILLED with Books (5-tier)",
              "5-tier bookshelf with book rows on every shelf (SVG book_rows_a "
              "texture, one row per shelf via UV offsets) — instant lived-in "
              "library.", tiers=5, books="full"),
    bookshelf("furniture.shelf.books.full.b", "Bookshelf FILLED (7-tier tall)",
              "Tall 7-tier version of the filled bookshelf — the full library wall.",
              tiers=7, books="full"),
    bookshelf("furniture.shelf.books.half.a", "Bookshelf Half-Filled (lived-in)",
              "Bookshelf with books on alternate shelves — the honest lived-in "
              "state: one shelf of books, one of trophies and dust.", tiers=5,
              books="half"),
]


def wall_shelf(rid, label, note, boxes=1, with_books=False):
    r = Recipe(rid, label, ["furniture", "interior", "wall", "shelf"], note)
    mW = r.m(mat_wood("ply", "#c9a877", 0.6))
    mB = r.m(M(TEX["books"], "#ffffff", 0.85, 0.0))
    r.variants = [V("maple", None, None), V("walnut", None, "#6e4a2e"),
                  V("white", None, "#e3ded2"), V("black", None, "#3a3430")]
    if boxes == 1:
        r.add(box(0.80, 0.028, 0.20, (0, 0.014, 0), mW),
              box(0.06, 0.10, 0.20, (-0.36, 0.05, 0), mW, mirror="x"))
        if with_books:
            r.add(box(0.60, 0.22, 0.14, (0.02, 0.14, 0.01), mB))
    elif boxes == 2:
        r.add(box(0.80, 0.028, 0.20, (0, 0.014, 0), mW),
              box(0.80, 0.028, 0.20, (0, 0.44, 0), mW),
              box(0.05, 0.46, 0.05, (-0.37, 0.23, -0.06), mW, mirror="x"))
        if with_books:
            r.add(box(0.58, 0.20, 0.14, (0, 0.13, 0.01), mB))
    else:  # cube grid
        r.add(
            box(0.72, 0.24, 0.24, (-0.25, 0.12, 0), mW),
            box(0.24, 0.24, 0.24, (0.35, 0.12, 0), mW),
            box(0.24, 0.24, 0.24, (0.35, 0.38, 0), mW),
            box(0.72, 0.24, 0.24, (-0.25, 0.64, 0), mW),
            box(0.24, 0.24, 0.24, (-0.60, 0.38, 0), mW),
        )
        if with_books:
            r.add(box(0.18, 0.18, 0.14, (0.35, 0.13, 0.03), mB),
                  box(0.18, 0.18, 0.14, (-0.25, 0.65, 0.03), mB))
    r.lod(
        [box(0.80 if boxes != 3 else 1.10, 0.30 if boxes != 3 else 0.90,
             0.22, (0, 0.15 if boxes != 3 else 0.45, 0), mW)],
        [box(0.80 if boxes != 3 else 1.10, 0.30 if boxes != 3 else 0.90,
             0.22, (0, 0.15 if boxes != 3 else 0.45, 0), mW)],
    )
    return r


OUT += [
    wall_shelf("furniture.shelf.wall.a", "Wall Shelf (floating)",
               "Floating wall shelf 800mm — books, photo frames, the wifi router."),
    wall_shelf("furniture.shelf.wall.b", "Wall Shelf (double)",
               "Two-tier wall shelf — display pair.", boxes=2),
    wall_shelf("furniture.shelf.wall.c", "Wall Cube Shelves",
               "Boxed cube shelf cluster — the geometric display wall.", boxes=3),
    wall_shelf("furniture.shelf.wall.d", "Wall Shelf with Books",
               "Floating shelf dressed with a book row — ready-made lived-in detail.",
               boxes=1, with_books=True),
    wall_shelf("furniture.shelf.wall.e", "Double Shelf with Books",
               "Two-tier shelf with books on the lower run.", boxes=2, with_books=True),
]


# ============================================================ crockery units
def crockery_unit(rid, label, note, glass=True, corner=False):
    r = Recipe(rid, label, ["furniture", "interior", "dining", "crockery"], note,
               klass="detail" if glass else "default")
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mG = r.m(mat_glass("#c8d8dc", 0.28))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("walnut", None, None, None), V("black", "#2c2c2e", None, None),
                  V("teak", "#8a5a2e", None, None), V("white", "#e3ded2", None, None)]
    W, D, H = 1.00, 0.38, 1.85
    # lower buffet + upper display
    r.add(
        box(W, 0.75, D, (0, 0.375, 0), mW),                          # buffet body
        box(W - 0.06, 0.62, 0.025, (-W / 4, 0.44, D / 2 - 0.01), mW),  # door L
        box(W - 0.06, 0.62, 0.025, (W / 4, 0.44, D / 2 - 0.01), mW),   # door R
        cyl(0.009, 0.009, 0.12, (-0.05, 0.60, D / 2 + 0.01), mBr, seg=4, rot=[90, 0, 0]),
        cyl(0.009, 0.009, 0.12, (0.05, 0.60, D / 2 + 0.01), mBr, seg=4, rot=[90, 0, 0]),
        box(0.03, 1.10, D, (-W / 2 + 0.015, 1.30, 0), mW),            # upper side L
        box(0.03, 1.10, D, (W / 2 - 0.015, 1.30, 0), mW),             # upper side R
        box(W, 0.03, D, (0, 1.86, 0), mW),                            # upper top
        box(W, 0.03, D, (0, 0.78, 0), mW),                            # buffet top
        box(W - 0.04, 0.02, 0.02, (0, 1.85, -D / 2 + 0.01), mW),
    )
    for y in (1.16, 1.52):
        r.add(box(W - 0.08, 0.02, D - 0.04, (0, y, 0), mG))          # glass shelves
    if glass:
        r.add(plane(W - 0.10, 1.00, (0, 1.34, D / 2 - 0.015), mG))
    # brass stemware hint on shelves
    r.add(cyl(0.008, 0.012, 0.09, (-0.22, 1.21, 0), mBr, seg=4),
          cyl(0.008, 0.012, 0.09, (0.10, 1.57, 0), mBr, seg=4))
    r.lod(
        [box(W, 0.78, D, (0, 0.39, 0), mW),
         box(0.03, 1.12, D, (-W / 2 + 0.015, 1.32, 0), mW, mirror="x"),
         box(W, 0.03, D, (0, 1.86, 0), mW),
         plane(W - 0.10, 1.00, (0, 1.34, D / 2 - 0.02), mG)],
        [box(W, 1.88, D, (0, 0.94, 0), mW)],
    )
    return r


OUT += [
    crockery_unit("furniture.crockery.unit.a", "Crockery Unit (glass shutters)",
                  "Reference: the dining-room crockery cabinet 1000x380x1850 — buffet "
                  "below, glass-shuttered display above with brass hardware; the "
                  "good-china showcase of every Indian dining room. Class detail for "
                  "glass layers."),
    crockery_unit("furniture.crockery.unit.b", "Crockery Unit (open display)",
                  "Open-shelf crockery unit — modern display without shutters.",
                  glass=False),
]


# ============================================================ trunks
def steel_trunk(rid, label, note, dome=False, college=False, worn=False,
                color="#8b939a"):
    """The steel trunk — college khatola and family strongbox."""
    r = Recipe(rid, label, ["furniture", "interior", "storage", "trunk", "metal"], note)
    tex = "rust" if worn else "scuff"
    mM = r.m(mat_painted_metal(color, 0.55, tex=tex))
    mH = r.m(mat_steel("#c8ccd0", 0.3, 0.9))
    r.variants = [V("grey", None, None), V("maroon", "#7a2e2e", None),
                  V("green", "#4a6b50", None), V("cream", "#d9d2c0", None),
                  V("worn_rust", "#9a7a5a", None)]
    if college:
        W, D, H = 0.60, 0.36, 0.28
    else:
        W, D, H = 0.82, 0.46, 0.44
    r.add(
        box(W, H - 0.06, D, (0, (H - 0.06) / 2 + 0.03, 0), mM, uv={"scale": [2, 1]}),
    )
    if dome:
        # curved lid: extruded arch profile across the width (exact silhouette)
        r.add(extrude([(-W / 2, 0.0), (W / 2, 0.0), (W / 2, 0.02),
                       (W / 2 - 0.16, 0.09), (0.0, 0.135),
                       (-(W / 2 - 0.16), 0.09), (-W / 2, 0.02)],
                      D, pos=(0, H - 0.06, -D / 2), mat=mM))
    else:
        r.add(box(W, 0.06, D, (0, H - 0.03, 0), mM))
    # multi-lock front: 3 latches + hasp
    r.add(
        box(0.05, 0.05, 0.02, (-W / 2 + 0.12, H - 0.10, D / 2 + 0.005), mH, mirror="x"),
        box(0.05, 0.05, 0.02, (0, H - 0.10, D / 2 + 0.005), mH),
        box(0.06, 0.10, 0.02, (0, H - 0.20, D / 2 + 0.005), mH),   # hasp
        box(0.10, 0.02, 0.025, (0, 0.06, D / 2 + 0.005), mH),       # bottom band
        box(0.10, 0.02, 0.025, (0, H - 0.04, D / 2 + 0.005), mH),   # top band
        # side carry handles
        box(0.02, 0.05, 0.12, (-W / 2 - 0.005, H / 2 - 0.04, 0), mH, mirror="x"),
    )
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mM),
         box(0.30, 0.04, 0.03, (0, H - 0.10, D / 2), mH)],
        [box(W, H, D, (0, H / 2, 0), mM)],
    )
    return r


OUT += [
    steel_trunk("furniture.trunk.steel.a", "Steel Trunk (multi-lock)",
                "Reference: the steel trunk / khatola 820x460x440 — triple-latch "
                "front, hasp for a padlock, side grab handles; the Indian family "
                "strongbox/blanket box for two centuries. Also the college hostel "
                "icon (Rajasthan's 'Patang' trunks)."),
    steel_trunk("furniture.trunk.steel.b", "Steel Trunk (dome-top)",
                "Dome-lid steel trunk — the older rounded style still in stores.",
                dome=True),
    steel_trunk("furniture.trunk.steel.c", "College Trunk (small)",
                "Small hostel trunk 600x360x280 — the first-year student's entire "
                "wardrobe.", college=True),
    steel_trunk("furniture.trunk.steel.d", "Steel Trunk (worn, rusted)",
                "Trunk after decades in the store room: rust bloom at the seams, "
                "latches stiff.", worn=True),
]


def wooden_chest(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "trunk", "heritage"], note)
    mW = r.m(mat_wood("teak_aged", "#7d5c38", 0.7))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("teak", None, None), V("dark", "#5a3a22", None),
                  V("painted_red", "#8a3a34", None)]
    W, D, H = 0.90, 0.50, 0.50
    r.add(
        box(W, H - 0.08, D, (0, (H - 0.08) / 2 + 0.04, 0), mW, uv={"scale": [3, 1]}),
        box(W, 0.08, D, (0, H - 0.04, 0), mW),
        # brass corner straps
        box(0.05, H, 0.015, (-W / 2 + 0.03, H / 2, D / 2 - 0.005), mBr, mirror="x"),
        box(0.05, H, 0.015, (-W / 2 + 0.03, H / 2, -D / 2 + 0.005), mBr, mirror="x"),
        box(0.05, 0.015, D, (-W / 2 + 0.03, H - 0.015, 0), mBr, mirror="x"),
        # lid clasp
        box(0.06, 0.05, 0.02, (0, H - 0.12, D / 2 + 0.005), mBr),
    )
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mW),
         box(0.05, H, 0.02, (-W / 2 + 0.03, H / 2, D / 2), mBr, mirror="x")],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    wooden_chest("furniture.trunk.wood.a", "Wooden Storage Chest (brass-strapped)",
                 "Reference: old teak storage chest with brass corner straps — the "
                 "pre-steel trunk; heirloom quilts and wedding shawls live inside."),
]


# ============================================================ sideboards
def sideboard(rid, label, note, drawers_top=False, carved=False):
    r = Recipe(rid, label, ["furniture", "interior", "dining", "sideboard"], note)
    mW = r.m(mat_wood("teak_a" if carved else "rosewood",
                      "#8a5a2e" if carved else "#6e4226", 0.55 if carved else 0.5))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("walnut", None, None), V("teak", "#8a5a2e", None),
                  V("white", "#e3ded2", None), V("teal", "#3f7f86", None)]
    W, D, H = 1.60, 0.45, 0.82
    r.add(
        box(W, 0.035, D, (0, H - 0.018, 0), mW),
        box(W - 0.06, H - 0.10, 0.02, (0, (H - 0.10) / 2 + 0.03, -D / 2 + 0.01), mW),
        box(0.035, H - 0.06, D, (-W / 2 + 0.018, (H - 0.06) / 2 + 0.03, 0), mW),
        box(0.035, H - 0.06, D, (W / 2 - 0.018, (H - 0.06) / 2 + 0.03, 0), mW),
        box(0.05, 0.10, 0.05, (-W / 2 + 0.05, 0.05, D / 2 - 0.07), mW, mirror="x"),
        box(0.05, 0.10, 0.05, (-W / 2 + 0.05, 0.05, -D / 2 + 0.07), mW, mirror="x"),
    )
    if drawers_top:
        # drawer bank over 2-door cabinet
        for i in range(3):
            cx = -W / 2 + 0.10 + (W - 0.20) * (i + 0.5) / 3
            r.add(box((W - 0.26) / 3 - 0.015, 0.14, 0.02, (cx, 0.62, D / 2 - 0.005), mW),
                  cyl(0.008, 0.008, 0.11, (cx, 0.62, D / 2 + 0.008), mBr, seg=4,
                      rot=[90, 0, 0]))
        r.add(box((W - 0.16) / 2 - 0.01, 0.38, 0.025, (-W / 4 + 0.02, 0.28, D / 2 - 0.005), mW),
              box((W - 0.16) / 2 - 0.01, 0.38, 0.025, (W / 4 - 0.02, 0.28, D / 2 - 0.005), mW))
    else:
        r.add(box((W - 0.16) / 2 - 0.01, 0.62, 0.025, (-W / 4 + 0.02, 0.36, D / 2 - 0.005), mW),
              box((W - 0.16) / 2 - 0.01, 0.62, 0.025, (W / 4 - 0.02, 0.36, D / 2 - 0.005), mW))
    if carved:
        r.add(box(W + 0.04, 0.05, D + 0.02, (0, H + 0.015, 0), mW))
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mW),
         box(W - 0.06, H - 0.14, D - 0.04, (0, (H - 0.14) / 2 + 0.05, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    sideboard("furniture.sideboard.a", "Sideboard Credenza (2-door)",
              "Reference: dining sideboard 1600x450x820 — the crockery-and-linen "
              "credenza against the dining wall."),
    sideboard("furniture.sideboard.b", "Sideboard (drawer bank + doors)",
              "Sideboard with 3 drawers over 2 doors — the full storage credenza.",
              drawers_top=True),
    sideboard("furniture.sideboard.c", "Carved Heritage Sideboard",
              "Carved cornice sideboard — the haveli dining room piece.", carved=True),
]


def chest_drawers(rid, label, note, n=4):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "chest"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mBr = r.m(M(TEX["brass"], "#d9b96a", 0.4, 0.85))
    r.variants = [V("walnut", None, None), V("teak", "#8a5a2e", None),
                  V("white", "#e3ded2", None), V("black", "#3a3430", None)]
    W, D, H = 0.85, 0.45, 0.28 * n + 0.12
    r.add(
        box(W, 0.03, D, (0, H - 0.015, 0), mW),
        box(W, 0.06, D, (0, 0.03, 0), mW),
        box(0.03, H, D, (-W / 2 + 0.015, H / 2, 0), mW),
        box(0.03, H, D, (W / 2 - 0.015, H / 2, 0), mW),
        box(W - 0.04, H - 0.10, 0.02, (0, (H - 0.10) / 2 + 0.06, -D / 2 + 0.01), mW),
    )
    for i in range(n):
        y = 0.12 + 0.28 * i + 0.14
        r.add(box(W - 0.10, 0.24, 0.02, (0, y, D / 2 - 0.005), mW),
              cyl(0.008, 0.008, 0.12, (0, y, D / 2 + 0.008), mBr, seg=4, rot=[90, 0, 0]))
    r.lod(
        [box(W, 0.04, D, (0, H - 0.02, 0), mW),
         box(W - 0.05, H - 0.12, D - 0.03, (0, (H - 0.12) / 2 + 0.07, 0), mW)],
        [box(W, H, D, (0, H / 2, 0), mW)],
    )
    return r


OUT += [
    chest_drawers("furniture.chest.drawers.a", "Chest of Drawers (3)",
                  "Reference: 3-drawer chest 850x450x960 — folded clothes storage; "
                  "the bedroom workhorse."),
    chest_drawers("furniture.chest.drawers.b", "Chest of Drawers (4)",
                  "4-drawer chest — the standard tallboy.", n=4),
    chest_drawers("furniture.chest.drawers.c", "Chest of Drawers (5, tall)",
                  "5-drawer tall chest — the skinny tallboy for tight corners.",
                  n=5),
]


# ============================================================ plastic storage
def plastic_drawers(rid, label, note, n=3):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "plastic"], note)
    mP = r.m(mat_plastic("#d9d2c0", 0.5))
    r.variants = [V("cream", None), V("grey", "#b8b0a4"), V("pink", "#d97b8f"),
                  V("blue", "#7d98a8")]
    W, D = 0.42, 0.52
    H = 0.15 * n + 0.06
    r.add(
        box(W, 0.06, D, (0, 0.03, 0), mP),   # base
    )
    for i in range(n):
        y = 0.06 + 0.15 * i + 0.075
        r.add(box(W - 0.02, 0.13, D - 0.02, (0, y, 0), mP, uv={"scale": [1, 2]}),
              box(0.16, 0.025, 0.03, (0, y, D / 2 - 0.005), mP))
    # casters
    r.add(sphere(0.028, (-W / 2 + 0.06, 0.028, D / 2 - 0.08), mP, seg=5, mirror="x"),
          sphere(0.028, (-W / 2 + 0.06, 0.028, -D / 2 + 0.08), mP, seg=5, mirror="x"))
    r.lod(
        [box(W, H, D, (0, H / 2, 0), mP)],
        [box(W, H, D, (0, H / 2, 0), mP)],
    )
    return r


OUT += [
    plastic_drawers("furniture.storage.plastic.a", "Plastic Drawer Tower (3)",
                    "Reference: moulded plastic drawer tower (Sortimo/Neelkamal style) "
                    "420x520mm, 3 drawers on casters — toys, medicines, socks."),
    plastic_drawers("furniture.storage.plastic.b", "Plastic Drawer Tower (5, tall)",
                    "Tall 5-drawer plastic tower — the full-height utility unit.",
                    n=5),
]


def underbed_box(rid, label, note, plastic=False):
    r = Recipe(rid, label, ["furniture", "interior", "storage", "underbed"], note)
    if plastic:
        mB = r.m(mat_plastic("#d9d2c0", 0.5))
        r.variants = [V("cream", None), V("blue", "#7d98a8"), V("pink", "#d97b8f")]
    else:
        mB = r.m(M(TEX["jute"], "#c9b08a", 0.95))
        r.variants = [V("natural", None), V("red_stripe", "#c98868"),
                      V("blue_stripe", "#8a9ab0")]
    W, D, H = 0.68, 0.48, 0.20
    r.add(
        box(W, H - 0.04, D, (0, (H - 0.04) / 2 + 0.02, 0), mB),
        box(W - 0.06, 0.035, 0.05, (0, H - 0.02, D / 2 - 0.04), mB),  # lid handle
        box(0.05, 0.02, D - 0.06, (-W / 2 + 0.05, H - 0.012, 0), mB, mirror="x"),
    )
    r.lod([box(W, H, D, (0, H / 2, 0), mB)], [box(W, H, D, (0, H / 2, 0), mB)])
    return r


OUT += [
    underbed_box("furniture.storage.underbed.a", "Under-Bed Storage Box (jute)",
                 "Reference: under-bed storage box 680x480x200 in jute — the extra "
                 "razai and winter clothes slot under every bed."),
    underbed_box("furniture.storage.underbed.b", "Under-Bed Storage Box (plastic)",
                 "Plastic under-bed box with sliding lid — the washable variant.",
                 plastic=True),
]
