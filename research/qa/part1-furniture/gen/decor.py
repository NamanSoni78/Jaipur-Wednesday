#!/usr/bin/env python3
"""decor.py — W7 furniture: jhula swings, standing mirrors, clothes stands,
baskets, waste bins, umbrella stands, magazine racks, bed tray.

Real references:
  * jhula: the hanging wooden swing seat of Rajput havelis, ~1200x550 bench +
    brass chains from ceiling hooks
  * cheval mirror: 600x1700 on swivel stand; tripod dressing mirror
  * clothes stand: pole with hooks (school/office standard)
  * woven laundry basket (jute/cane), open waste bin (steel/plastic)
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, extrude,
                    mx, M, V, TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, mat_glass, mat_mirror, pad_variants)
import math

OUT = []


# ================================================================ jhula
def jhula(rid, label, note, fancy=False):
    """The jhula — hanging swing seat, the pride of Rajasthani homes."""
    r = Recipe(rid, label, ["furniture", "interior", "heritage", "swing"], note,
               klass="detail")
    mW = r.m(mat_wood("teak_a", "#8a5a2e" if not fancy else "#a86a2e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    mCh = r.m(M(TEX["brass"] if fancy else TEX["steel_brush"],
                "#d9b96a" if fancy else "#b8a08a", 0.35, 0.9))
    r.variants = [V("teak", None, None, None), V("dark", "#5a3a22", None, None),
                  V("painted_teal", "#3f7f86", None, None),
                  V("painted_maroon", "#8a3a34", None, None)]
    W, D = 1.25, 0.58
    seat_y, back_h = 0.48, 0.62
    # bench: seat + high back + arms + cane panels
    r.add(
        box(W, 0.06, D, (0, seat_y, 0), mW),
        box(W - 0.10, 0.03, D - 0.08, (0, seat_y + 0.045, 0), mC),   # cane seat web
        box(W, 0.50, 0.05, (0, seat_y + back_h / 2, -D / 2 + 0.025), mW),
        plane(W - 0.16, 0.36, (0, seat_y + back_h / 2, -D / 2 + 0.055), mC),
        box(0.06, 0.66, 0.06, (-W / 2 + 0.04, seat_y + 0.33, -D / 2 + 0.04), mW, mirror="x"),
        box(0.06, 0.30, 0.05, (-W / 2 + 0.045, seat_y + 0.36, 0.05), mW, mirror="x"),
        box(0.08, 0.04, D - 0.06, (-W / 2 + 0.06, seat_y + 0.52, 0), mW, mirror="x"),
    )
    # hanging chains (4) + ceiling hooks
    for cx, cz in ((-W / 2 + 0.07, -D / 2 + 0.06), (W / 2 - 0.07, -D / 2 + 0.06),
                   (-W / 2 + 0.07, D / 2 - 0.06), (W / 2 - 0.07, D / 2 - 0.06)):
        top_y = seat_y + 0.55 if cz < 0 else seat_y + 0.50
        r.add(tube([(cx, top_y, cz), (cx * 1.10, 1.55, cz * 0.6), (cx * 0.55, 2.10, cz * 0.3),
                    (cx * 0.30, 2.42, cz * 0.12)], 0.008, mCh, seg=3))
    r.add(cyl(0.02, 0.02, 0.14, (-W * 0.16, 2.44, 0), mCh, seg=5, rot=[0, 0, 90],
              mirror="x"))
    r.lod(
        [box(W, 0.06, D, (0, seat_y, 0), mW),
         box(W, 0.50, 0.06, (0, seat_y + back_h / 2, -D / 2 + 0.03), mW),
         box(0.06, 0.66, 0.06, (-W / 2 + 0.04, seat_y + 0.33, -D / 2 + 0.04), mW, mirror="x"),
         tube([(-W / 2 + 0.07, 1.0, 0), (-W / 4, 2.0, 0), (-W * 0.16, 2.42, 0)], 0.009,
              mCh, seg=3, mirror="x"),
         box(0.08, 0.04, D - 0.06, (-W / 2 + 0.06, seat_y + 0.52, 0), mW, mirror="x")],
        [box(W, 0.55, D, (0, seat_y + 0.15, 0), mW),
         box(W, 0.50, 0.10, (0, seat_y + 0.60, -D / 2 + 0.05), mW),
         cyl(0.01, 0.01, 1.9, (-W * 0.28, 1.4, 0), mCh, seg=3, rot=[0, 0, 8], mirror="x")],
    )
    return r


OUT += [
    jhula("furniture.jhula.swing.a", "Jhula Hanging Swing (steel chains)",
          "Reference: the jhula — the hanging swing bench of Rajasthani havelis and "
          "modern living rooms alike; teak bench with cane back, hung on 4 chains "
          "from a ceiling rod. Winter afternoons happen here. Class detail for the "
          "chain tubes."),
    jhula("furniture.jhula.swing.b", "Jhula Hanging Swing (brass, fancy)",
          "Fancy jhula with brass chains — the wedding-gift version in lighter "
          "honey teak.", fancy=True),
]


# ================================================================ mirrors
def standing_mirror(rid, label, note, kind="cheval"):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "mirror"], note)
    mW = r.m(mat_wood("rosewood", "#6e4226", 0.5))
    mM = r.m(mat_mirror())
    r.variants = [V("walnut", None, None), V("black", "#3a3430", None),
                  V("white", "#e3ded2", None), V("brass", None, None)]
    if kind == "cheval":
        W, H = 0.60, 1.70
        r.add(
            box(W, 1.10, 0.04, (0, 1.00, 0), mW),                # mirror frame
            plane(W - 0.07, 1.03, (0, 1.00, 0.025), mM),
            box(0.05, 0.05, 0.05, (-W / 2 + 0.02, 0.62, 0.02), mW, mirror="x"),  # swivels
            box(0.05, 0.05, 0.05, (-W / 2 + 0.02, 1.38, 0.02), mW, mirror="x"),
            box(0.045, 0.60, 0.045, (-W / 2 + 0.02, 0.30, 0.12), mW, rot=[0, 0, -10],
                mirror="x"),
            box(0.045, 0.60, 0.045, (-W / 2 + 0.02, 0.30, -0.12), mW, rot=[0, 0, 10],
                mirror="x"),
            box(0.045, 0.55, 0.045, (-W / 2 + 0.05, 0.30, 0), mW, rot=[90, 0, 0],
                mirror=None),
            box(0.90, 0.045, 0.045, (0, 0.055, 0), mW),
        )
    elif kind == "tripod":
        W, H = 0.50, 1.55
        r.add(
            box(0.42, 1.10, 0.035, (0, 0.92, 0.02), mW, rot=[-6, 0, 0]),
            plane(0.35, 1.02, (0, 0.92, 0.045), mM, rot=[-6, 0, 0]),
            cyl(0.02, 0.026, 0.85, (0, 0.42, 0), mW, seg=5),
        )
        for k in range(3):
            a = math.radians(k * 120)
            r.add(cyl(0.016, 0.016, 0.62, (0.13 * math.cos(a), 0.31, 0.13 * math.sin(a)),
                      mW, seg=4, rot=[0, 0, 14 if math.cos(a) > 0 else -14]))
    else:  # wall-lean mirror
        W, H = 0.70, 1.80
        r.add(
            box(W, H - 0.05, 0.045, (0, H / 2 - 0.02, 0), mW, rot=[7, 0, 0]),
            plane(W - 0.08, H - 0.14, (0, H / 2 - 0.02, 0.03), mM, rot=[7, 0, 0]),
            box(W - 0.04, 0.05, 0.24, (0, 0.025, 0.09), mW),  # kick base plinth
        )
    r.lod(
        [box(0.50, 1.20, 0.05, (0, 1.0, 0), mW),
         box(0.85, 0.05, 0.05, (0, 0.05, 0), mW)],
        [box(0.55, 1.30, 0.06, (0, 1.0, 0), mW)],
    )
    return r


OUT += [
    standing_mirror("furniture.mirror.stand.cheval.a", "Cheval Standing Mirror",
                    "Reference: cheval swivel mirror 600x1700 — full-length mirror on "
                    "a swivel stand; the bedroom dressing mirror."),
    standing_mirror("furniture.mirror.stand.tripod.a", "Tripod Floor Mirror",
                    "Tripod floor mirror — the lighter modern full-length mirror.",
                    kind="tripod"),
    standing_mirror("furniture.mirror.stand.lean.a", "Leaning Wall Mirror",
                    "Large leaning mirror against the wall — the Instagram-corner "
                    "piece.", kind="lean"),
]


# ================================================================ clothes stand
def clothes_stand(rid, label, note, with_shelf=False):
    r = Recipe(rid, label, ["furniture", "interior", "hall", "stand"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.55))
    r.variants = [V("teak", None), V("walnut", "#5a3a22"), V("white", "#e3ded2"),
                  V("black", "#3a3430")]
    H = 1.75
    r.add(
        cyl(0.022, 0.03, H, (0, H / 2, 0), mW, seg=6),
        cyl(0.16, 0.20, 0.03, (0, 0.015, 0), mW, seg=9),          # base disc
        sphere(0.032, (0, H, 0), mW, seg=6),                      # finial
    )
    # coat hooks (4 curved pegs)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        r.add(tube([(0, H - 0.10, 0),
                    (0.07 * math.cos(a), H - 0.13, 0.07 * math.sin(a)),
                    (0.13 * math.cos(a), H - 0.06, 0.13 * math.sin(a))], 0.012, mW, seg=3))
    if with_shelf:
        r.add(cyl(0.19, 0.19, 0.022, (0, 0.65, 0), mW, seg=9),
              cyl(0.012, 0.012, 0.60, (0.14, 0.34, 0), mW, seg=4, rot=[0, 0, -10],
                  mirror="x"))
    r.lod(
        [cyl(0.022, 0.03, H, (0, H / 2, 0), mW, seg=5),
         cyl(0.17, 0.20, 0.04, (0, 0.02, 0), mW, seg=7),
         sphere(0.034, (0, H - 0.02, 0), mW, seg=5)],
        [cyl(0.03, 0.05, H, (0, H / 2, 0), mW, seg=4)],
    )
    return r


OUT += [
    clothes_stand("furniture.stand.clothes.a", "Clothes Stand (hook pole)",
                  "Reference: coat/hat stand — turned pole, disc base, 4 curved pegs; "
                  "the school staffroom and hallway standard."),
    clothes_stand("furniture.stand.clothes.b", "Clothes Stand (with shelf)",
                  "Coat stand with mid shelf and hanging rail — the heavier utility "
                  "version.", with_shelf=True),
]


# ================================================================ baskets
def basket(rid, label, note, kind="laundry", lidded=False):
    r = Recipe(rid, label, ["furniture", "interior", "basket"], note)
    if kind == "laundry":
        mB = r.m(M(TEX["jute"], "#c9b08a", 0.95))
        r.variants = [V("natural", None), V("grey", "#a89c88"),
                      V("red_trim", None)]
        R0, R1, H = 0.24, 0.20, 0.52
        r.add(lathe([(0.0, 0.0), (R1, 0.01), (R1 - 0.01, 0.10), (R0, 0.46),
                     (R0 - 0.02, 0.50), (R0 - 0.03, 0.52)], mat=mB, seg=10,
                    uv={"scale": [4, 2]}),
              torus_hint(mB))
        if lidded:
            r.add(lathe([(0.0, 0.0), (R0, 0.005), (R0, 0.03), (0.02, 0.05)],
                        pos=(0, 0.52, 0), mat=mB, seg=8))
    elif kind == "waste":
        mB = r.m(mat_plastic("#5a6a6e", 0.5))
        r.variants = [V("grey", None), V("blue", "#2e5a8f"), V("red", "#8a3a34")]
        r.add(lathe([(0.0, 0.0), (0.14, 0.008), (0.135, 0.06), (0.155, 0.30),
                     (0.145, 0.34)], mat=mB, seg=10, uv={"scale": [3, 1]}))
        if lidded:
            r.add(cone(0.15, 0.05, (0, 0.36, 0), mB, seg=8))
    else:  # cane basket
        mB = r.m(M(TEX["cane"], "#d8b97e", 0.8, 0.0))
        mW = r.m(mat_wood("teak_b", "#a8814e", 0.6))
        r.variants = [V("natural", None, None), V("honey", None, "#e0b877")]
        r.add(lathe([(0.0, 0.0), (0.20, 0.01), (0.22, 0.16), (0.24, 0.30),
                     (0.22, 0.33)], mat=mB, seg=10, uv={"scale": [4, 2]}),
              cyl(0.012, 0.012, 0.40, (-0.22, 0.20, 0), mW, seg=4, rot=[0, 0, 90],
                  mirror=None))
    r.lod(
        [lathe([(0.0, 0.0), (0.20, 0.01), (0.24, 0.50), (0.21, 0.52)], mat=mB, seg=7)],
        [cyl(0.23, 0.21, 0.52, (0, 0.26, 0), mB, seg=6)],
    )
    return r


def torus_hint(mB):
    """rim wrap for the laundry basket"""
    return cyl(0.245, 0.245, 0.025, (0, 0.50, 0), mB, seg=10, capped=False)


OUT += [
    basket("furniture.basket.laundry.a", "Laundry Basket (jute)",
           "Reference: woven jute laundry basket 480 dia x 520 — the bathroom hamper "
           "of every Indian home."),
    basket("furniture.basket.laundry.b", "Laundry Basket (lidded)",
           "Lidded jute hamper — the tidy version.", kind="laundry", lidded=True),
    basket("furniture.basket.waste.a", "Waste Bin (open)",
           "Reference: pedal-style waste bin 290 dia x 340 — every desk and bathroom "
           "has one.", kind="waste"),
    basket("furniture.basket.waste.b", "Waste Bin (lidded)",
           "Lidded waste bin — the smell-containment upgrade.", kind="waste", lidded=True),
    basket("furniture.basket.cane.a", "Cane Storage Basket",
           "Round cane basket with wrap handles — toys, magazines, onions.", kind="cane"),
]


# ================================================================ umbrella stand
def umbrella_stand(rid, label, note, metal=True):
    r = Recipe(rid, label, ["furniture", "interior", "hall", "stand"], note)
    if metal:
        mM = r.m(mat_painted_metal("#2c2c2e", 0.5, tex="scuff"))
        r.variants = [V("black", None, None), V("grey", "#8b939a", None),
                      V("maroon", "#7a2e2e", None)]
        r.add(cyl(0.13, 0.15, 0.52, (0, 0.26, 0), mM, seg=10, uv={"scale": [2, 1]}),
              cyl(0.155, 0.155, 0.03, (0, 0.50, 0), mM, seg=10, capped=False))
        mU = r.m(mat_plastic("#8a3a34", 0.4))
        # a furled umbrella leaning inside
        r.add(cyl(0.018, 0.028, 0.78, (0.05, 0.40, -0.02), mU, seg=5, rot=[0, 0, 6]),
              sphere(0.02, (0.09, 0.79, -0.02), mU, seg=5))
    else:
        mW = r.m(mat_wood("teak_b", "#9a7448", 0.6))
        r.variants = [V("teak", None), V("walnut", "#5a3a22"), V("white", "#e3ded2")]
        r.add(cyl(0.12, 0.14, 0.48, (0, 0.24, 0), mW, seg=9),
              cyl(0.15, 0.15, 0.035, (0, 0.05, 0), mW, seg=9),
              cyl(0.015, 0.015, 0.48, (-0.12, 0.24, 0.12), mW, seg=4, rot=[0, 0, 14],
                  mirror="x"),
              cyl(0.015, 0.015, 0.48, (-0.12, 0.24, -0.12), mW, seg=4, rot=[0, 0, -14],
                  mirror="x"))
    r.lod(
        [cyl(0.13, 0.15, 0.52, (0, 0.26, 0), mM if metal else mW, seg=7)],
        [cyl(0.14, 0.14, 0.52, (0, 0.26, 0), mM if metal else mW, seg=5)],
    )
    return r


OUT += [
    umbrella_stand("furniture.stand.umbrella.a", "Umbrella Stand (steel, occupied)",
                   "Reference: steel umbrella stand with one furled umbrella — "
                   "monsoon Jaipur's hallway fixture."),
    umbrella_stand("furniture.stand.umbrella.b", "Umbrella Stand (wooden slat)",
                   "Wooden slat umbrella stand — the furniture-matched version.",
                   metal=False),
]


# ================================================================ magazine rack
def magazine_rack(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "living", "rack"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.55))
    mP = r.m(mat_plastic("#e8e2d0", 0.5))
    r.variants = [V("teak", None, None), V("walnut", "#5a3a22", None),
                  V("white", "#e3ded2", "#d9d2c0")]
    r.add(
        box(0.045, 0.52, 0.05, (-0.17, 0.26, -0.13), mW),
        box(0.045, 0.52, 0.05, (0.17, 0.26, -0.13), mW),
        box(0.045, 0.46, 0.05, (-0.17, 0.23, 0.15), mW),
        box(0.045, 0.46, 0.05, (0.17, 0.23, 0.15), mW),
        box(0.30, 0.028, 0.24, (0, 0.16, 0.01), mW),      # bottom deck
        box(0.30, 0.40, 0.022, (0, 0.34, -0.145), mW),    # solid back panel
        box(0.30, 0.24, 0.02, (0, 0.29, -0.112), mP, rot=[14, 0, 0]),  # mag 1: embedded in deck, top into panel
        box(0.28, 0.22, 0.02, (0.015, 0.285, -0.088), mP, rot=[8, 0, -3]),  # mag 2 leans on mag 1
        box(0.34, 0.022, 0.022, (0, 0.05, 0.0), mW),      # bottom cross bar
    )
    r.lod(
        [box(0.05, 0.52, 0.05, (-0.17, 0.26, -0.13), mW, mirror="x"),
         box(0.05, 0.46, 0.05, (-0.17, 0.23, 0.15), mW, mirror="x"),
         box(0.30, 0.42, 0.16, (0, 0.33, -0.08), mW)],
        [box(0.40, 0.50, 0.36, (0, 0.25, 0), mW)],
    )
    return r


OUT += [
    magazine_rack("furniture.rack.magazine.a", "Magazine Rack (with magazines)",
                 "Reference: wooden magazine rack with a tilted deck — newspapers "
                 "and India Today issues lean here."),
]


# ================================================================ bed tray
def bed_tray(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "tray"], note)
    mW = r.m(mat_wood("ply", "#c9a877", 0.6))
    r.variants = [V("maple", None), V("walnut", "#6e4a2e"), V("black", "#3a3430")]
    r.add(
        box(0.44, 0.02, 0.32, (0, 0.16, 0), mW, rot=[8, 0, 0]),        # tilted top
        box(0.44, 0.05, 0.02, (0, 0.145, -0.145), mW),
        box(0.44, 0.05, 0.02, (0, 0.175, 0.145), mW),
        box(0.02, 0.05, 0.30, (-0.21, 0.145, 0), mW, rot=[8, 0, 0], mirror="x"),
        box(0.02, 0.14, 0.02, (-0.19, 0.07, -0.12), mW, mirror="x"),   # folding legs
        box(0.02, 0.14, 0.02, (-0.19, 0.07, 0.12), mW, mirror="x"),
    )
    r.lod(
        [box(0.44, 0.03, 0.32, (0, 0.16, 0), mW, rot=[8, 0, 0]),
         box(0.02, 0.14, 0.02, (-0.19, 0.07, -0.12), mW, mirror="x")],
        [box(0.44, 0.18, 0.32, (0, 0.09, 0), mW)],
    )
    return r


OUT += [
    bed_tray("furniture.tray.bed.a", "Folding Bed Tray",
             "Reference: breakfast-in-bed tray with folding legs and tilted top — "
             "chai and rusk at 7am."),
]
