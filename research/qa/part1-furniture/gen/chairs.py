#!/usr/bin/env python3
"""chairs.py — W7 furniture: chairs + benches family.

Real references (dimensions from standard Indian furniture trade sizes):
  * plastic monoblock chair — Supreme/Nilkamal style, 540x540x810mm, seat 430mm
  * wooden dining chair — sheesham/rosewood, seat 450x450mm, H 950mm, seat 450mm
  * revolving office chair — 600-650mm footprint, 950-1150mm H
  * steel folding chair (wedding-hall standard), cane chairs, rocking chair
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, FABRIC_VARIANTS, MONOBLOCK_COLORS,
                    PAINTED_WOOD_VARIANTS, pad_variants, JAIPUR)

OUT = []


def turned_leg(h, r, mat, seg=6, splay=0):
    """classic Indian turned leg: fat foot, ring, thin shaft, ring, foot."""
    prof = [(r * 0.62, 0.0), (r, h * 0.08), (r * 0.55, h * 0.18),
            (r * 0.78, h * 0.30), (r * 0.5, h * 0.82), (r * 0.62, h)]
    p = lathe(prof, mat=mat, seg=seg)
    if splay:
        p["rot"] = [0, 0, splay]
    return p


# ============================================================================
# 1. THE PLASTIC MONOBLOCK — India's national chair
# ============================================================================
def monoblock(rid, label, note, color="#c0392b", weathered=False, armrests=False,
              slim=False, kids=False, stack=False, tilt=0.0):
    """Parametric monoblock. One-piece feel: shell boxes + splayed column legs."""
    sc = 0.72 if kids else 1.0
    sw = 0.40 if slim else 0.46
    plastic = mat_plastic(color, rough=0.62 if weathered else 0.45)
    r = Recipe(rid, label, ["furniture", "interior", "seating", "plastic"], note)
    mP = r.m(plastic)
    r.variants = pad_variants(MONOBLOCK_COLORS, 1)

    def shell(sy=0.0):  # sy = stack y offset
        t = tilt if not stack else (tilt if sy == 0 else 0)
        parts = [
            box(sw, 0.028, 0.42 * sc, (0, 0.415 * sc + sy, 0), mP),                       # seat
            box(sw * 0.96, 0.02, 0.05 * sc, (0, 0.405 * sc + sy, 0.215 * sc), mP),        # waterfall lip
            box(sw * 0.98, 0.30 * sc, 0.026, (0, 0.60 * sc + sy, -0.185 * sc), mP, rot=[-10 + t, 0, 0]),  # backrest lower
            box(sw * 0.90, 0.10 * sc, 0.03, (0, 0.775 * sc + sy, -0.228 * sc), mP, rot=[-16 + t, 0, 0]),  # backrest crest
        ]
        lx, lz = sw / 2 - 0.035, 0.17 * sc
        for dx, dz in ((-lx, lz), (lx, lz), (-lx, -lz), (lx, -lz)):
            parts.append(box(0.034, 0.41 * sc + sy, 0.05 * sc, (dx, (0.41 * sc + sy) / 2, dz), mP,
                             rot=[0, 0, -2.5 if dx > 0 else 2.5]))
        if armrests:
            parts += [
                box(0.05, 0.20 * sc, 0.05, (sw / 2 - 0.02, 0.52 * sc + sy, 0.02 * sc), mP, rot=[0, 0, -6]),
                box(0.04, 0.03, 0.32 * sc, (sw / 2 - 0.02, 0.60 * sc + sy, -0.10 * sc), mP, rot=[-8, 0, 0]),
            ]
        return parts

    r.add(*shell())
    if stack:  # second chair stacked on top (Indian terraces/shops love these)
        r.add(*shell(0.065 * sc))

    r.lod(
        [box(sw, 0.03, 0.42 * sc, (0, 0.415 * sc, 0), mP),
         box(sw, 0.30 * sc, 0.05, (0, 0.60 * sc, -0.18 * sc), mP, rot=[-12, 0, 0]),
         box(0.04, 0.40 * sc, 0.05, (-sw / 2 + 0.03, 0.21 * sc, 0.16 * sc), mP, mirror="x"),
         box(0.04, 0.40 * sc, 0.05, (-sw / 2 + 0.03, 0.21 * sc, -0.16 * sc), mP, mirror="x")],
        [box(sw, 0.04, 0.42 * sc, (0, 0.41 * sc, 0), mP),
         box(sw, 0.28 * sc, 0.05, (0, 0.62 * sc, -0.17 * sc), mP, rot=[-12, 0, 0]),
         box(sw * 0.6, 0.40 * sc, 0.045, (0, 0.20 * sc, 0.15 * sc), mP),
         box(sw * 0.6, 0.40 * sc, 0.045, (0, 0.20 * sc, -0.15 * sc), mP)],
    )
    return r


OUT += [
    monoblock("furniture.chair.mono.classic.a", "Plastic Monoblock Chair (classic)",
              "India's national chair. Reference: Supreme/Nilkamal-style PP monoblock, "
              "540x540x810mm, seat 430mm; the default chair of Indian homes, shops and "
              "weddings. Single-piece shell: dished seat with waterfall lip, two-panel "
              "reclined backrest, four splayed column legs. Roughness 0.45 gives the "
              "polypropylene sheen; samples/plastic_worn_a adds scuffs. 6 color variants "
              "from the street palette (red/blue/green/white/yellow/pink).", color="#c0392b"),
    monoblock("furniture.chair.mono.classic.b", "Plastic Monoblock Chair (sun-faded)",
              "Same monoblock shell after years on a Jaipur terrace: sun-faded body "
              "(roughness 0.62, paler tint), slight lean in the backrest. The terrace "
              "rooftop staple.", color="#b8654e", weathered=True, tilt=2.0),
    monoblock("furniture.chair.mono.armrest.a", "Plastic Monoblock Chair (with arms)",
              "Armrest monoblock variant seen in clinic waiting rooms and reception "
              "lines; contoured arms sweep from seat to backrest.", color="#2e5a8f",
              armrests=True),
    monoblock("furniture.chair.mono.slim.a", "Plastic Monoblock Chair (slim)",
              "Slimmer modern monoblock (400mm seat) from the newer Chinese-style "
              "moulds now common in Jaipur banquet halls.", color="#3f7a4a", slim=True),
    monoblock("furniture.chair.mono.kids.a", "Plastic Monoblock Chair (kids)",
              "Kids-size monoblock (72% scale) — every Indian rooftop chai stall and "
              "government school has a pile of these.", color="#d9a521", kids=True),
    monoblock("furniture.chair.mono.stack.a", "Stacked Plastic Chairs (pair)",
              "Two monoblock chairs stacked — how they actually live: stacked against "
              "walls in shops and marriage gardens. Doubles the shell, one object.",
              color="#2e5a8f", stack=True),
]


# ============================================================================
# 2. WOODEN DINING CHAIRS
# ============================================================================
def dining_spindle(rid, label, wood_tex, wood_color, rough, note, wobble=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "dining", "wood"], note)
    mW = r.m(mat_wood(wood_tex, wood_color, rough))
    r.variants = pad_variants(FABRIC_VARIANTS[:0] or [], 0) if False else []
    # simple wood-tone variants (paint over sheesham happens in Indian homes)
    r.variants = [
        V("natural", None), V("walnut_stain", "#6e4a2e"),
        V("teak_stain", "#8a5a2e"), V("black_paint", "#3a3430"),
        V("jaipur_paint", "#d97b8f"),
    ]
    leg_fl = turned_leg(0.44, 0.026, mW, splay=0)
    leg_fl["pos"] = [-0.185, 0, 0.17]
    t = 2.0 if wobble else 0.0
    r.add(
        leg_fl,                                                       # FL turned leg
        lathe([(0.02, 0.0), (0.03, 0.07), (0.022, 0.28), (0.026, 0.80),
               (0.02, 0.90)], pos=(-0.185, 0, -0.17), mat=mW, seg=5),   # BL stile
        cyl(0.02, 0.024, 0.44, (0.185, 0.22, 0.17), mW, seg=5),          # FR
        lathe([(0.02, 0.0), (0.03, 0.07), (0.022, 0.28), (0.026, 0.80),
               (0.02, 0.90)], pos=(0.185, 0, -0.17), mat=mW, seg=5),   # BR stile
        box(0.46, 0.035, 0.43, (0, 0.455, 0), mW),                   # seat slab
        box(0.48, 0.022, 0.44, (0, 0.478, 0), mW),                   # seat lip
        cyl(0.011, 0.011, 0.35, (0, 0.56, -0.192), mW, seg=5, rot=[0, 0, 90]),  # spindle rail low
        cyl(0.011, 0.011, 0.35, (0, 0.64, -0.196), mW, seg=5, rot=[0, 0, 90]),  # spindle rail mid
        cyl(0.011, 0.011, 0.35, (0, 0.72, -0.20), mW, seg=5, rot=[0, 0, 90]),   # spindle rail high
        box(0.44, 0.10, 0.034, (0, 0.925, -0.21), mW, rot=[-4 - t, 0, 0]),       # crest rail
    )
    r.lod(
        [box(0.46, 0.04, 0.43, (0, 0.46, 0), mW),
         cyl(0.024, 0.024, 0.44, (-0.185, 0.22, 0.17), mW, seg=4, mirror="x"),
         cyl(0.022, 0.026, 0.90, (-0.185, 0.45, -0.17), mW, seg=4, mirror="x"),
         box(0.42, 0.20, 0.04, (0, 0.72, -0.19), mW, rot=[-4, 0, 0])],
        [box(0.46, 0.05, 0.43, (0, 0.46, 0), mW),
         box(0.42, 0.48, 0.04, (0, 0.70, -0.19), mW),
         box(0.38, 0.44, 0.05, (0, 0.22, 0.15), mW),
         box(0.38, 0.44, 0.05, (0, 0.22, -0.15), mW)],
    )
    return r


OUT += [
    dining_spindle("furniture.chair.dining.spindle.a", "Spindle-Back Dining Chair",
                   "teak_b", "#9a7448", 0.6,
                   "Reference: standard Indian sheesham dining chair, seat 450x450mm, "
                   "overall 460x540x950mm, seat height 455mm. Turned front legs + raked "
                   "back stiles, three spindles, double seat slab with lip."),
    dining_spindle("furniture.chair.dining.spindle.b", "Spindle-Back Dining Chair (aged)",
                   "teak_aged", "#7d5c38", 0.75,
                   "Same chair 20 years older: aged teak texture, wobble baked as a 2 deg "
                   "lean, worn crest rail. The family dining set survivor.", wobble=True),
    dining_spindle("furniture.chair.dining.spindle.c", "Polished Rosewood Dining Chair",
                   "rosewood", "#6e4226", 0.45,
                   "Rosewood (sheesham) dining chair with satin French polish — the "
                   "marriage-occasion set that lives under covers most of the year."),
]


def dining_ladder(rid, label, note, wood_tex="rosewood", wood_color="#6e4226", rough=0.5):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "dining", "wood"], note)
    mW = r.m(mat_wood(wood_tex, wood_color, rough))
    r.variants = [V("natural", None), V("walnut_stain", "#5a3a22"),
                  V("black_paint", "#3a3430"), V("teal_paint", "#3f7f86"),
                  V("jaipur_paint", "#d97b8f")]
    r.add(
        box(0.045, 0.45, 0.045, (-0.19, 0.225, 0.175), mW),               # FR leg
        box(0.05, 0.95, 0.05, (-0.19, 0.475, -0.175), mW, rot=[3, 0, 0]),  # FL stile
        box(0.045, 0.45, 0.045, (0.19, 0.225, 0.175), mW),                 # FR (mirror below too)
        box(0.05, 0.95, 0.05, (0.19, 0.475, -0.175), mW, rot=[3, 0, 0]),
        box(0.45, 0.04, 0.44, (0, 0.455, 0), mW),                          # seat
        box(0.47, 0.025, 0.45, (0, 0.48, 0.005), mW),                      # seat lip
        box(0.40, 0.075, 0.022, (0, 0.66, -0.20), mW, rot=[3, 0, 0]),      # slat 1
        box(0.40, 0.075, 0.022, (0, 0.76, -0.205), mW, rot=[3, 0, 0]),     # slat 2
        box(0.42, 0.09, 0.028, (0, 0.88, -0.21), mW, rot=[3, 0, 0]),       # crest
        box(0.36, 0.04, 0.30, (0, 0.24, 0.06), mW),                        # side stretcher F
    )
    # mirror the left-side legs we authored as explicit right copies? author cleanly:
    r.lod(
        [box(0.45, 0.05, 0.44, (0, 0.46, 0), mW),
         box(0.04, 0.45, 0.04, (-0.19, 0.22, 0.17), mW, mirror="x"),
         box(0.05, 0.95, 0.05, (-0.19, 0.475, -0.175), mW, rot=[3, 0, 0], mirror="x"),
         box(0.40, 0.24, 0.03, (0, 0.75, -0.20), mW)],
        [box(0.45, 0.05, 0.44, (0, 0.46, 0), mW),
         box(0.40, 0.50, 0.05, (0, 0.72, -0.19), mW),
         box(0.38, 0.44, 0.05, (0, 0.22, 0.15), mW),
         box(0.38, 0.44, 0.05, (0, 0.22, -0.15), mW)],
    )
    return r


OUT += [
    dining_ladder("furniture.chair.dining.ladder.a", "Ladder-Back Dining Chair",
                  "Reference: ladder-back sheesham dining chair, the Rajasthan "
                  "furniture-shop standard (Jhotwara furniture market). Square section "
                  "legs, three flat slats, side stretcher for strength."),
    dining_ladder("furniture.chair.dining.ladder.b", "Ladder-Back Dining Chair (painted)",
                  "Painted ladder-back chair — Indian households repaint old dining sets "
                  "in bright enamel (teal, pink, mustard variants). Paint over rosewood.",
                  wood_tex="paint_worn", wood_color="#3f7f86", rough=0.55),
]


def dining_modern(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "dining", "wood"], note)
    mW = r.m(mat_wood("rosewood", "#7d5232", 0.5))
    mU = r.m(mat_fabric("#8a8074", 0.95))
    r.variants = [
        V("natural_cream", None, "#c9bfa8"), V("walnut_indigo", "#5a3a22", "#3f4c74"),
        V("black_mustard", "#3a3430", "#c9973a"), V("teal_fawn", "#6e4226", "#6f7a58"),
    ]
    r.add(
        box(0.05, 0.44, 0.05, (-0.20, 0.22, 0.17), mW),
        box(0.05, 0.44, 0.05, (0.20, 0.22, 0.17), mW),
        box(0.05, 0.92, 0.05, (-0.20, 0.46, -0.17), mW),
        box(0.05, 0.92, 0.05, (0.20, 0.46, -0.17), mW),
        box(0.50, 0.05, 0.44, (0, 0.475, 0), mW),                # seat frame
        box(0.46, 0.055, 0.40, (0, 0.51, 0), mU),                # padded seat
        box(0.46, 0.06, 0.40, (0, 0.545, 0.004), mU),            # seat cap
        box(0.44, 0.34, 0.05, (0, 0.75, -0.175), mW, rot=[8, 0, 0]),  # back panel
        box(0.40, 0.30, 0.02, (0, 0.75, -0.145), mU, rot=[8, 0, 0]),  # back pad
    )
    r.lod(
        [box(0.50, 0.06, 0.44, (0, 0.48, 0), mW),
         box(0.46, 0.06, 0.40, (0, 0.545, 0), mU),
         box(0.44, 0.38, 0.06, (0, 0.75, -0.17), mW, rot=[8, 0, 0]),
         box(0.05, 0.44, 0.05, (-0.20, 0.22, 0.17), mW, mirror="x"),
         box(0.05, 0.90, 0.05, (-0.20, 0.45, -0.17), mW, mirror="x")],
        [box(0.48, 0.55, 0.44, (0, 0.30, 0), mW),
         box(0.44, 0.38, 0.08, (0, 0.75, -0.16), mW)],
    )
    return r


OUT += [
    dining_modern("furniture.chair.dining.modern.a", "Modern Padded Dining Chair",
                  "Reference: contemporary sheesham + upholstered-pad dining chair "
                  "(Urban Ladder/IKEA-Jaipur showroom era), 500x520x900mm. Square legs, "
                  "fabric pad seat and back panel."),
]


# ============================================================================
# 3. OFFICE CHAIRS
# ============================================================================
def office_revolve(rid, label, note, executive=False, mesh=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "office"], note,
               klass="detail")
    mB = r.m(mat_painted_metal("#2c2c2e", 0.5, tex="steel_brush"))   # base metal
    mF = r.m(mat_fabric("#4a4a4c", 0.92))                            # fabric
    mA = r.m(mat_painted_metal("#3a3a3c", 0.5, tex="scuff"))         # arms
    mG = r.m(mat_steel("#c8ccd0", 0.25, 0.9))                        # gas lift
    r.variants = [
        V("charcoal", None, "#4a4a4c", None, None), V("navy", None, "#2c3a52", None, None),
        V("maroon", None, "#5a2626", None, None), V("tan", None, "#8a6a42", None, None),
    ]
    # 5-star base + casters
    parts = [cyl(0.028, 0.034, 0.30, (0, 0.155, 0), mG, seg=8)]      # gas lift
    for k in range(5):
        import math as _m
        a = k * 72 - 90
        ax, az = _m.cos(_m.radians(a)) * 0.13, _m.sin(_m.radians(a)) * 0.13
        parts.append(box(0.05, 0.035, 0.26, (ax, 0.035, az), mB, rot=[0, -a, 0]))
        parts.append(sphere(0.032, (ax * 1.45, 0.032, az * 1.45), mB, seg=6))
    # seat + back + arms
    parts += [
        box(0.50, 0.09, 0.48, (0, 0.44, 0.02), mF),                  # seat cushion
        box(0.47, 0.035, 0.45, (0, 0.49, 0.02), mF),                 # seat cap
        box(0.48, 0.12, 0.06, (0, 0.50, -0.21), mB),                 # back frame bar
        box(0.46, 0.52, 0.09, (0, 0.78, -0.205), mF, rot=[6, 0, 0]),  # back cushion
        box(0.42, 0.46, 0.025, (0, 0.79, -0.155), mF, rot=[6, 0, 0]), # back pad cap
    ]
    if executive:
        parts += [
            box(0.46, 0.22, 0.09, (0, 1.10, -0.245), mF, rot=[6, 0, 0]),   # headrest
            box(0.42, 0.17, 0.025, (0, 1.10, -0.195), mF, rot=[6, 0, 0]),
        ]
    parts += [
        box(0.045, 0.20, 0.045, (-0.27, 0.56, 0.0), mA),             # arm post L
        box(0.06, 0.035, 0.28, (-0.27, 0.665, -0.02), mA),           # arm pad L
        box(0.045, 0.20, 0.045, (0.27, 0.56, 0.0), mA),
        box(0.06, 0.035, 0.28, (0.27, 0.665, -0.02), mA),
    ]
    r.add(*parts)
    r.lod(
        [cyl(0.03, 0.03, 0.30, (0, 0.155, 0), mG, seg=5),
         box(0.60, 0.05, 0.60, (0, 0.03, 0), mB),
         box(0.50, 0.10, 0.48, (0, 0.45, 0.02), mF),
         box(0.46, 0.55, 0.09, (0, 0.78, -0.20), mF, rot=[6, 0, 0])],
        [cyl(0.035, 0.035, 0.34, (0, 0.17, 0), mB, seg=4),
         box(0.50, 0.09, 0.48, (0, 0.45, 0), mF),
         box(0.46, 0.55, 0.10, (0, 0.78, -0.19), mF)],
    )
    return r


OUT += [
    office_revolve("furniture.chair.office.revolve.a", "Revolving Office Chair (standard)",
                   "Reference: standard Indian office swivel chair (Godrej/Victory style), "
                   "5-star nylon base with casters, gas lift 300mm, seat 500x480mm, H 900mm. "
                   "Class detail for the 5-caster base."),
    office_revolve("furniture.chair.office.revolve.b", "Executive High-Back Chair",
                   "Executive high-back with headrest — the boss cabin chair of every "
                   "Jaipur office; padded headrest + tall back, scuffed arm set.",
                   executive=True),
]


def office_visitor(rid, label, note, cantilever=True):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "office"], note)
    mF = r.m(mat_fabric("#4a5568", 0.92))
    mM = r.m(mat_painted_metal("#2c2c2e", 0.5, tex="paint_worn"))
    r.variants = [V("navy", None, None), V("charcoal", "#3a3a3c", None),
                  V("maroon", "#5a2626", None), V("olive", "#6f7a58", None)]
    if cantilever:  # classic cantilever tube frame
        r.add(
            tube([(-0.24, 0.02, 0.20), (-0.26, 0.10, 0.22), (-0.26, 0.42, 0.22),
                  (-0.22, 0.80, -0.16), (-0.20, 0.86, -0.20)], 0.018, mM, seg=4, mirror="x"),
            box(0.50, 0.07, 0.46, (0, 0.44, 0.0), mF),
            box(0.47, 0.03, 0.43, (0, 0.475, 0.0), mF),
            box(0.48, 0.42, 0.06, (0, 0.70, -0.185), mF, rot=[8, 0, 0]),
            box(0.44, 0.36, 0.02, (0, 0.71, -0.15), mF, rot=[8, 0, 0]),
        )
        r.lod(
            [tube([(-0.24, 0.02, 0.20), (-0.26, 0.42, 0.22), (-0.21, 0.84, -0.18)], 0.02, mM, seg=3, mirror="x"),
             box(0.50, 0.08, 0.46, (0, 0.45, 0.0), mF),
             box(0.48, 0.42, 0.07, (0, 0.70, -0.18), mF, rot=[8, 0, 0])],
            [box(0.05, 0.44, 0.05, (-0.25, 0.22, 0.0), mM, mirror="x"),
             box(0.50, 0.08, 0.46, (0, 0.45, 0.0), mF),
             box(0.48, 0.44, 0.08, (0, 0.70, -0.17), mF)],
        )
    else:  # 4-leg visitor chair
        r.add(
            box(0.035, 0.42, 0.035, (-0.22, 0.21, 0.18), mM),
            box(0.035, 0.42, 0.035, (0.22, 0.21, 0.18), mM),
            box(0.035, 0.42, 0.035, (-0.22, 0.21, -0.18), mM, rot=[6, 0, 0]),
            box(0.035, 0.42, 0.035, (0.22, 0.21, -0.18), mM, rot=[6, 0, 0]),
            box(0.50, 0.07, 0.46, (0, 0.44, 0.0), mF),
            box(0.47, 0.03, 0.43, (0, 0.475, 0.0), mF),
            box(0.48, 0.40, 0.05, (0, 0.68, -0.19), mF, rot=[8, 0, 0]),
        )
        r.lod(
            [box(0.04, 0.42, 0.04, (-0.22, 0.21, 0.18), mM, mirror="x"),
             box(0.04, 0.44, 0.04, (-0.22, 0.22, -0.17), mM, mirror="x"),
             box(0.50, 0.09, 0.46, (0, 0.45, 0), mF),
             box(0.48, 0.40, 0.06, (0, 0.68, -0.18), mF, rot=[8, 0, 0])],
            [box(0.52, 0.45, 0.48, (0, 0.30, 0), mF)],
        )
    return r


OUT += [
    office_visitor("furniture.chair.office.visitor.a", "Visitor Chair (cantilever)",
                   "Reference: cantilever-tube visitor chair facing every Indian office "
                   "desk; 19mm powder-coated tube frame, moulded foam pad."),
    office_visitor("furniture.chair.office.visitor.b", "Visitor Chair (4-leg)",
                   "Four-leg visitor chair with pad — the cheaper cousin found in "
                   "school offices and clinics.", cantilever=False),
]


# ============================================================================
# 4. FOLDING CHAIRS (wedding-hall standard)
# ============================================================================
def folding(rid, label, note, seat="fabric", color="#7a2e2e"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "folding"], note)
    mM = r.m(mat_painted_metal("#7a8288", 0.5, tex="paint_worn"))
    if seat == "fabric":
        mS = r.m(mat_fabric(color, 0.9, tex="velvet"))
        r.variants = [V("maroon", None, None), V("blue", None, "#2e5a8f"),
                      V("mustard", None, "#c9973a"), V("black", None, "#2a2a2c")]
    else:
        mS = r.m(mat_wood("ply", "#c9a877", 0.65))
        r.variants = [V("plywood", None, None), V("painted_teal", None, "#3f7f86"),
                      V("painted_pink", None, "#d97b8f")]
    r.add(
        box(0.035, 0.86, 0.03, (-0.21, 0.43, 0.13), mM, rot=[0, 0, 8]),   # front-left rising
        box(0.035, 0.86, 0.03, (0.21, 0.43, 0.13), mM, rot=[0, 0, -8]),
        box(0.035, 0.72, 0.03, (-0.21, 0.36, -0.10), mM, rot=[0, 0, -10]),  # rear-left
        box(0.035, 0.72, 0.03, (0.21, 0.36, -0.10), mM, rot=[0, 0, 10]),
        box(0.42, 0.02, 0.06, (0, 0.20, 0.02), mM),                        # cross brace
        box(0.40, 0.03, 0.38, (0, 0.435, 0.0), mS),                        # seat
        box(0.40, 0.30, 0.025, (0, 0.62, -0.115), mS, rot=[-10, 0, 0]),    # backrest
    )
    r.lod(
        [box(0.04, 0.86, 0.04, (-0.21, 0.43, 0.12), mM, rot=[0, 0, 8], mirror="x"),
         box(0.04, 0.72, 0.04, (-0.21, 0.36, -0.10), mM, rot=[0, 0, -10], mirror="x"),
         box(0.40, 0.04, 0.38, (0, 0.435, 0), mS),
         box(0.40, 0.28, 0.04, (0, 0.62, -0.11), mS, rot=[-10, 0, 0])],
        [box(0.42, 0.03, 0.40, (0, 0.44, 0), mS),
         box(0.42, 0.30, 0.04, (0, 0.62, -0.11), mS, rot=[-10, 0, 0]),
         box(0.05, 0.80, 0.05, (-0.21, 0.40, 0.0), mM, rot=[0, 0, 9], mirror="x")],
    )
    return r


OUT += [
    folding("furniture.chair.folding.banquet.a", "Steel Folding Chair (velvet banquet)",
            "Reference: the Indian wedding-hall stacking chair — 25mm powder-coated steel "
            "X-frame, velvet pad seat and back. Thousands live in Jaipur marriage gardens; "
            "folds to 60mm profile."),
    folding("furniture.chair.folding.ply.a", "Steel Folding Chair (plywood)",
            "Plywood-slat version of the folding chair — school functions, election "
            "offices, terrace parties.", seat="ply"),
    folding("furniture.chair.folding.banquet.b", "Steel Folding Chair (worn banquet)",
            "Same banquet chair after a decade of shaadi seasons: scuffed frame "
            "(samples/paint_worn), seat re-covered in mustard.", color="#c9973a"),
]


# ============================================================================
# 5. CANE CHAIRS
# ============================================================================
def cane_chair(rid, label, note, round_back=True):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "cane"], note)
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("natural", None, None), V("honey", None, "#e0b877"),
                  V("walnut", "#7a5a34", "#c9a869"), V("white_wash", "#d9cdb4", "#e3d6b8")]
    r.add(
        box(0.04, 0.44, 0.04, (-0.20, 0.22, 0.16), mW),
        box(0.04, 0.44, 0.04, (0.20, 0.22, 0.16), mW),
        box(0.04, 0.86, 0.04, (-0.20, 0.43, -0.16), mW, rot=[4, 0, 0]),
        box(0.04, 0.86, 0.04, (0.20, 0.43, -0.16), mW, rot=[4, 0, 0]),
        box(0.44, 0.04, 0.40, (0, 0.44, 0), mW),                    # seat frame
        plane(0.38, 0.34, (0, 0.465, 0), mC, rot=[-90, 0, 0]),      # cane seat web
        box(0.42, 0.07, 0.03, (0, 0.24, 0.05), mW),                 # stretcher
    )
    if round_back:
        # curved back: center panel + 2 swept side wings (a lathe would wrap 360deg)
        r.add(
            plane(0.30, 0.40, (0, 0.66, -0.175), mC, rot=[6, 0, 0]),
            plane(0.16, 0.38, (-0.185, 0.66, -0.125), mC, rot=[6, 38, 0]),
            plane(0.16, 0.38, (0.185, 0.66, -0.125), mC, rot=[6, -38, 0]),
            box(0.48, 0.045, 0.035, (0, 0.878, -0.225), mW, rot=[6, 0, 0]),   # crest rail
            box(0.05, 0.42, 0.04, (-0.215, 0.66, -0.16), mW),                 # side frame L
            box(0.05, 0.42, 0.04, (0.215, 0.66, -0.16), mW),                  # side frame R
        )
    else:
        r.add(
            plane(0.40, 0.36, (0, 0.68, -0.155), mC, rot=[4, 0, 0]),
            box(0.44, 0.05, 0.04, (0, 0.875, -0.185), mW, rot=[4, 0, 0]),
            box(0.04, 0.36, 0.03, (-0.21, 0.68, -0.15), mW, rot=[4, 0, 0]),
        )
    r.lod(
        [box(0.44, 0.05, 0.40, (0, 0.45, 0), mW),
         plane(0.38, 0.34, (0, 0.465, 0), mC, rot=[-90, 0, 0]),
         box(0.04, 0.44, 0.04, (-0.20, 0.22, 0.16), mW, mirror="x"),
         box(0.04, 0.86, 0.04, (-0.20, 0.43, -0.16), mW, mirror="x"),
         box(0.42, 0.40, 0.04, (0, 0.66, -0.15), mC, rot=[4, 0, 0])],
        [box(0.44, 0.05, 0.40, (0, 0.45, 0), mW),
         box(0.42, 0.44, 0.05, (0, 0.66, -0.15), mW),
         box(0.38, 0.42, 0.05, (0, 0.21, 0.14), mW),
         box(0.38, 0.42, 0.05, (0, 0.21, -0.14), mW)],
    )
    return r


OUT += [
    cane_chair("furniture.chair.cane.round.a", "Cane Chair (round back)",
               "Reference: round-back cane armless chair from Rajasthan cane furniture "
               "shops (Bapu Nagar/MI Road); steam-bent frame + handwoven cane web "
               "(furniture/cane_weave_a). Lathe 'bowl' back keeps the round silhouette."),
    cane_chair("furniture.chair.cane.square.a", "Cane Chair (square back)",
               "Square cane-back chair — the other 50% of every Indian cane furniture "
               "set. Flat woven back panel, side stretchers.", round_back=False),
]


# ============================================================================
# 6. ROCKING CHAIR
# ============================================================================
def rocking(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "cane", "heritage"], note,
               klass="detail")
    mW = r.m(mat_wood("teak_a", "#8a6a42", 0.6))
    mC = r.m(M(TEX["cane"], "#d8b97e", 0.75, 0.0, side="double"))
    r.variants = [V("teak", None, None), V("dark_walnut", "#5a3a22", None),
                  V("white_wash", "#d9cdb4", "#e3d6b8")]
    # curved rockers via tube paths
    r.add(
        tube([(-0.30, 0.065, -0.16), (-0.10, 0.028, -0.16), (0.15, 0.026, -0.16),
              (0.34, 0.062, -0.16)], 0.022, mW, seg=4, mirror="x"),
        box(0.045, 0.40, 0.045, (-0.22, 0.26, 0.15), mW),
        box(0.045, 0.40, 0.045, (0.22, 0.26, 0.15), mW),
        box(0.05, 0.72, 0.05, (-0.22, 0.48, -0.13), mW, rot=[10, 0, 0]),
        box(0.05, 0.72, 0.05, (0.22, 0.48, -0.13), mW, rot=[10, 0, 0]),
        box(0.50, 0.045, 0.42, (0, 0.47, 0.02), mW),                 # seat frame
        plane(0.44, 0.38, (0, 0.495, 0.02), mC, rot=[-90, 0, 0]),
        box(0.46, 0.34, 0.035, (0, 0.72, -0.16), mC, rot=[12, 0, 0]),   # cane back
        box(0.50, 0.07, 0.05, (0, 0.92, -0.235), mW, rot=[12, 0, 0]),   # crest
        box(0.05, 0.20, 0.34, (-0.245, 0.60, 0.0), mW, rot=[0, 0, -8]), # arms
        box(0.05, 0.20, 0.34, (0.245, 0.60, 0.0), mW, rot=[0, 0, 8]),
    )
    r.lod(
        [tube([(-0.30, 0.06, -0.16), (0.0, 0.03, -0.16), (0.34, 0.06, -0.16)], 0.024, mW, seg=3, mirror="x"),
         box(0.50, 0.05, 0.42, (0, 0.47, 0.02), mW),
         box(0.05, 0.40, 0.05, (-0.22, 0.26, 0.14), mW, mirror="x"),
         box(0.05, 0.74, 0.05, (-0.22, 0.48, -0.12), mW, rot=[10, 0, 0], mirror="x"),
         box(0.46, 0.38, 0.05, (0, 0.72, -0.15), mC, rot=[12, 0, 0])],
        [box(0.70, 0.06, 0.06, (0.02, 0.03, 0.0), mW),
         box(0.52, 0.48, 0.46, (0, 0.35, 0.0), mW),
         box(0.50, 0.42, 0.08, (0, 0.72, -0.14), mC, rot=[12, 0, 0])],
    )
    return r


OUT += [
    rocking("furniture.chair.rocking.a", "Cane Rocking Chair",
            "Reference: the classic Indian verandah rocking chair — curved teak rockers, "
            "cane seat/back, wide flat arms for chai glasses. Grandfather-approved. "
            "Class detail for tube rockers."),
]


# ============================================================================
# 7. BENCHES
# ============================================================================
def bench(rid, label, note, shoe_shelf=False, padded=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "bench"], note)
    mW = r.m(mat_wood("teak_b", "#9a7448", 0.6))
    mU = r.m(mat_fabric("#8a8074", 0.95, tex="velvet"))
    r.variants = [
        V("natural", None, None), V("walnut", "#6e4a2e", None),
        V("teal_paint", "#3f7f86", None), V("jaipur_paint", "#d97b8f", None),
    ] if padded is False else [
        V("cream", None, "#c9bfa8"), V("indigo", None, "#3f4c74"),
        V("mustard", None, "#c9973a"), V("brick", None, "#8a3a34"),
    ]
    parts = [
        box(0.06, 0.42, 0.06, (-0.52, 0.21, 0.12), mW),
        box(0.06, 0.42, 0.06, (0.52, 0.21, 0.12), mW),
        box(0.06, 0.42, 0.06, (-0.52, 0.21, -0.12), mW),
        box(0.06, 0.42, 0.06, (0.52, 0.21, -0.12), mW),
        box(1.10, 0.05, 0.34, (0, 0.445, 0), mW),                    # slab top
        box(1.14, 0.02, 0.37, (0, 0.478, 0), mW),                    # top lip
    ]
    if padded:
        parts += [box(1.06, 0.09, 0.32, (0, 0.53, 0), mU),
                  box(1.02, 0.035, 0.30, (0, 0.59, 0), mU)]
    if shoe_shelf:
        parts.append(box(1.06, 0.035, 0.30, (0, 0.16, 0), mW))       # lower shoe shelf
    r.add(*parts)
    r.lod(
        [box(1.10, 0.06, 0.34, (0, 0.45, 0), mW),
         box(0.06, 0.42, 0.06, (-0.52, 0.21, 0.12), mW, mirror="x"),
         box(0.06, 0.42, 0.06, (-0.52, 0.21, -0.12), mW, mirror="x")] +
        ([box(1.06, 0.10, 0.32, (0, 0.53, 0), mU)] if padded else []),
        [box(1.12, 0.07, 0.35, (0, 0.45, 0), mW),
         box(0.07, 0.42, 0.07, (-0.52, 0.21, 0.0), mW, mirror="x"),
         box(0.07, 0.42, 0.07, (-0.30, 0.21, 0.0), mW)],
    )
    return r


OUT += [
    bench("furniture.bench.hall.a", "Hallway Bench (wood)",
           "Reference: sheesham entry bench, 1100x340x470mm — the shoe-wearing bench of "
           "Indian hallways. Optional lower shelf variant holds the footwear."),
    bench("furniture.bench.hall.b", "Hallway Bench (with shoe shelf)",
          "Entry bench with lower slat shelf — chappals live underneath. Jaipur homes' "
          "standard hallway piece.", shoe_shelf=True),
    bench("furniture.bench.bedend.a", "Bed-End Bench (upholstered)",
          "Upholstered bed-end bench in velvet — the bedroom-set upgrade piece over "
          "blanket storage.", padded=True),
]
