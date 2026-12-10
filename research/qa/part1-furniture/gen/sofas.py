#!/usr/bin/env python3
"""sofas.py — W7 furniture: sofas, diwans, ottomans, sofa-cum-beds, bean bags.

Real references:
  * Indian fabric sofa 3-seater: 1900-2100 x 900 x 950mm, seat 420-450mm
  * 2-seater: 1400-1600mm W; L-shape: 2400-2800 x 1600-1800mm
  * diwan: 1900 x 800-900 x 400-500mm (low frame + gadda + bolsters)
  * sofa-cum-bed (folded): 1900 x 950 x 800mm
  * ottoman 380-600mm; bean bag 700-900mm dia
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, FABRIC_VARIANTS, LEATHER_VARIANTS,
                    PAINTED_WOOD_VARIANTS, pad_variants)

OUT = []


# ============================================================== parametric sofa
def sofa(rid, label, note, W=2.0, D=0.9, H=0.95, seats=3, fabric=True,
         rolled_arms=True, tufted_back=False, worn=False, legs="turned",
         skirt=False, klass="default"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "sofa"], note, klass=klass)
    if fabric:
        mF = r.m(mat_fabric("#b8a88f", 0.95, tex="tufted" if tufted_back else "fabric"))
        r.variants = pad_variants(FABRIC_VARIANTS, 2)
    else:
        mF = r.m(M(TEX["leather"], "#9a8a72", 0.55))
        r.variants = pad_variants(LEATHER_VARIANTS, 2)
    mW = r.m(mat_wood("teak_aged" if worn else "teak_b",
                      "#7d5c38" if worn else "#7a5230", 0.7 if worn else 0.5))
    seat_h, arm_w, back_t = 0.42, 0.20, 0.20
    inner_w = W - 2 * arm_w
    cu = inner_w / seats
    fade = " (sun-faded, worn seams)" if worn else ""

    # legs
    if legs == "turned":
        r.add(lathe([(0.016, 0.0), (0.026, 0.02), (0.018, 0.09), (0.024, 0.115),
                     (0.016, 0.135)], pos=(-W / 2 + 0.09, 0, D / 2 - 0.12), mat=mW, seg=4,
                    mirror="x"),
              lathe([(0.016, 0.0), (0.026, 0.02), (0.018, 0.09), (0.024, 0.115),
                     (0.016, 0.135)], pos=(-W / 2 + 0.09, 0, -D / 2 + 0.12), mat=mW, seg=4,
                    mirror="x"))
    else:  # box legs
        r.add(box(0.05, 0.14, 0.05, (-W / 2 + 0.09, 0.07, D / 2 - 0.12), mW, mirror="x"),
              box(0.05, 0.14, 0.05, (-W / 2 + 0.09, 0.07, -D / 2 + 0.12), mW, mirror="x"))

    # base frame + seat cushions (with cap seam like the gold sample)
    r.add(box(W - 0.06, 0.24, D - 0.05, (0, 0.27, 0), mF, uv={"scale": [3, 2]}))
    for i in range(seats):
        cx = -inner_w / 2 + cu * (i + 0.5)
        r.add(box(cu - 0.045, 0.17, D - 0.26, (cx, 0.475, 0.07), mF),
              box(cu - 0.075, 0.045, D - 0.30, (cx, 0.563, 0.06), mF))
    # backrest + roll top + back cushions (slight slump)
    r.add(box(W - 0.06, H - seat_h - 0.24, back_t, (0, seat_h + 0.24 + (H - seat_h - 0.24) / 2,
               -D / 2 + back_t / 2 + 0.03), mF, uv={"scale": [3, 1]}),
          box(W - 0.06, 0.09, 0.24, (0, H - 0.045, -D / 2 + 0.15), mF))
    for i in range(seats):
        cx = -inner_w / 2 + cu * (i + 0.5)
        r.add(box(cu - 0.06, 0.40, 0.13, (cx, 0.62, -D / 2 + 0.31), mF, rot=[-9, 0, 0]))
    # arms
    if rolled_arms:
        r.add(box(arm_w - 0.02, 0.36, D - 0.06, (-W / 2 + arm_w / 2 - 0.01, seat_h + 0.18, 0), mF),
              cyl(0.105, 0.105, D - 0.06, (-W / 2 + arm_w / 2 - 0.01, seat_h + 0.36, 0), mW,
                  seg=5, rot=[90, 0, 0], mirror="x"),
              box(arm_w + 0.02, 0.07, D - 0.02, (-W / 2 + arm_w / 2, seat_h + 0.475, 0), mF,
                  mirror="x"))
    else:  # square track arms
        r.add(box(arm_w - 0.02, 0.44, D - 0.06, (-W / 2 + arm_w / 2 - 0.01, seat_h + 0.22, 0),
                  mF, mirror="x"),
              box(arm_w + 0.02, 0.06, D - 0.02, (-W / 2 + arm_w / 2, seat_h + 0.475, 0), mF,
                  mirror="x"))
    if skirt:
        r.add(box(W - 0.02, 0.16, D - 0.01, (0, 0.08, 0), mF))

    # ---- LODs (silhouette-preserving, sample pattern)
    # LOD1 uses box legs for both styles (gold-sample pattern: LOD1 drops turned legs)
    leg_l1 = box(0.05, 0.14, 0.05, (-W / 2 + 0.09, 0.07, D / 2 - 0.12), mW, mirror="x")
    r.lod(
        [box(W - 0.06, 0.24, D - 0.05, (0, 0.27, 0), mF)] +
        [box(cu - 0.045, 0.17, D - 0.26, (-inner_w / 2 + cu * (i + 0.5), 0.475, 0.07), mF)
         for i in range(seats)] +
        [box(W - 0.06, H - seat_h - 0.24, back_t,
             (0, seat_h + 0.24 + (H - seat_h - 0.24) / 2, -D / 2 + back_t / 2 + 0.03), mF),
         box(arm_w - 0.02, 0.44, D - 0.06, (-W / 2 + arm_w / 2 - 0.01, seat_h + 0.22, 0), mF,
             mirror="x"),
         leg_l1],
        [box(W - 0.06, 0.24, D - 0.05, (0, 0.27, 0), mF),
         box(W - 0.06, H - seat_h - 0.24, back_t,
             (0, seat_h + 0.24 + (H - seat_h - 0.24) / 2, -D / 2 + back_t / 2 + 0.03), mF),
         box(W - 0.10, 0.18, D - 0.30, (0, 0.50, 0.06), mF),
         box(arm_w, 0.46, D - 0.06, (-W / 2 + arm_w / 2, seat_h + 0.22, 0), mF, mirror="x")],
    )
    return r


OUT += [
    sofa("furniture.sofa.fabric.2seat.a", "2-Seater Fabric Sofa",
         "Reference: standard Indian 2-seater fabric sofa, 1500x900x950mm, seat 420mm "
         "on turned teak legs; rolled arms with wooden caps; 2 seat + 2 back cushions "
         "with cap-seam piping (gold-sample pattern). Variants on real upholstery palette.",
         W=1.5, D=0.88, seats=2),
    sofa("furniture.sofa.fabric.2seat.b", "2-Seater Fabric Sofa (track arms)",
         "Modern square-track-arm 2-seater (1450mm) — the Urban-Ladder-era silhouette "
         "in Jaipur apartments.", W=1.45, D=0.85, H=0.85, seats=2, rolled_arms=False),
    sofa("furniture.sofa.fabric.2seat.c", "2-Seater Fabric Sofa (worn, skirted)",
         "Old skirted 2-seater: faded fabric, aged legs, dust ruffle hiding the frame — "
         "the guest-room sofa that never gets replaced.", W=1.5, D=0.9, seats=2,
         worn=True, legs="box", skirt=True),
    sofa("furniture.sofa.fabric.3seat.a", "3-Seater Fabric Sofa",
         "Reference: standard Indian 3-seater, 2000x900x950mm, seat 420mm, turned legs, "
         "rolled arms; the drawing-room anchor piece (same proportions family as the "
         "gold-standard sample).", W=2.0, D=0.9, seats=3),
    sofa("furniture.sofa.fabric.3seat.b", "3-Seater Fabric Sofa (compact)",
         "Compact 1830mm 3-seater for smaller Jaipur drawing rooms; track arms save "
         "seat width.", W=1.83, D=0.86, H=0.9, seats=3, rolled_arms=False),
    sofa("furniture.sofa.fabric.3seat.c", "3-Seater Fabric Sofa (lived-in)",
         "The family sofa after ten years of daily use: sun-faded fabric, aged teak "
         "legs, one back cushion slumping an extra degree.", W=2.05, D=0.92, seats=3,
         worn=True),
    sofa("furniture.sofa.fabric.tufted.a", "Tufted 3-Seater Sofa (chesterfield line)",
         "Tufted-back sofa using the SVG diamond-tufting map (buttons + creases bake "
         "into the fabric); deep-buttoned crest, rolled arms. The fancy drawing-room "
         "piece.", W=2.0, D=0.92, H=1.0, seats=3, tufted_back=True),
    sofa("furniture.sofa.leather.2seat.a", "2-Seater Leatherette Sofa",
         "Leatherette 2-seater (1520mm): cracked-pleather map, low square arms — the "
         "clinic/office lobby sofa of India.", W=1.52, D=0.85, H=0.88, seats=2,
         fabric=False, rolled_arms=False),
    sofa("furniture.sofa.leather.3seat.a", "3-Seater Leatherette Sofa",
         "Full 3-seater in worn black leatherette; chrome-look box legs. Bachelor-pad "
         "and office standard.", W=2.0, D=0.9, H=0.9, seats=3, fabric=False,
         rolled_arms=False, legs="box"),
    sofa("furniture.sofa.leather.3seat.b", "3-Seater Leatherette Sofa (oxblood, aged)",
         "Oxblood leatherette 3-seater with aged legs; the sofa in the inner-room "
         "where nobody sits.", W=1.95, D=0.9, seats=3, fabric=False, worn=True),
]


# ================================================================ L-shape
def sofa_lshape(rid, label, note, chaise="left", velvet=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "sofa", "lshape"], note,
               klass="detail")
    if velvet:
        mF = r.m(M(TEX["velvet"], "#3f7f86", 0.85))
        r.variants = [V("teal", None, None), V("indigo", "#33527a", None),
                      V("maroon", "#7a2e2e", None), V("mustard", "#c9973a", None),
                      V("jaipur_pink", "#d97b8f", None)]
    else:
        mF = r.m(mat_fabric("#b8a88f", 0.95))
        r.variants = pad_variants(FABRIC_VARIANTS, 2)
    mW = r.m(mat_wood("teak_b", "#7a5230", 0.5))
    sgn = -1 if chaise == "left" else 1
    W, D, H = 2.55, 1.65, 0.95  # main run (x) x chaise depth (z)
    seat_h, back_t = 0.42, 0.20
    # legs
    for lx, lz in ((-W / 2 + 0.1, D / 2 - 0.12), (W / 2 - 0.1, D / 2 - 0.12),
                   (-W / 2 + 0.1, -D / 2 + 0.12), (W / 2 - 0.1, -D / 2 + 0.12),
                   (sgn * W / 2 - 0.1, -D / 2 + 0.12)):
        r.add(lathe([(0.015, 0.0), (0.024, 0.02), (0.017, 0.09), (0.023, 0.115),
                     (0.015, 0.135)], pos=(lx, 0, lz), mat=mW, seg=5))
    # main run base + cushions (3 seats), back along -z
    r.add(box(W - 0.06, 0.24, 0.86, (0, 0.27, D / 2 - 0.44), mF))
    for i, cx in enumerate((-0.64, 0, 0.64)):
        r.add(box(0.60, 0.17, 0.60, (cx, 0.475, D / 2 - 0.45), mF),
              box(0.56, 0.045, 0.56, (cx, 0.563, D / 2 - 0.46), mF))
    r.add(box(W - 0.06, H - seat_h - 0.24, back_t, (0, 0.65, D / 2 - 0.10), mF),
          box(W - 0.06, 0.09, 0.24, (0, H - 0.045, D / 2 - 0.20), mF))
    for cx in (-0.64, 0, 0.64):
        r.add(box(0.58, 0.40, 0.13, (cx, 0.62, D / 2 - 0.26), mF, rot=[-9, 0, 0]))
    # chaise extension (z negative side, at the sgn end)
    r.add(box(0.98, 0.24, D - 0.92, (sgn * (W / 2 - 0.51), 0.27, -(D - 0.92) / 2 + 0.02), mF),
          box(0.92, 0.17, D - 1.02, (sgn * (W / 2 - 0.51), 0.475, -(D - 0.98) / 2 + 0.02), mF),
          box(0.86, 0.045, D - 1.10, (sgn * (W / 2 - 0.51), 0.563, -(D - 1.0) / 2 + 0.02), mF))
    # corner arm on the free end + side bolsters on chaise
    r.add(box(0.20, 0.36, 0.86, (-sgn * (W / 2 - 0.11), 0.60, D / 2 - 0.44), mF),
          box(0.24, 0.07, 0.88, (-sgn * (W / 2 - 0.11), 0.795, D / 2 - 0.44), mF))
    r.lod(
        [box(W - 0.06, 0.24, 0.86, (0, 0.27, D / 2 - 0.44), mF),
         box(W - 0.06, H - seat_h - 0.24, back_t, (0, 0.65, D / 2 - 0.10), mF),
         box(0.98, 0.24, D - 0.92, (sgn * (W / 2 - 0.51), 0.27, -(D - 0.92) / 2 + 0.02), mF),
         box(0.92, 0.17, D - 1.02, (sgn * (W / 2 - 0.51), 0.475, -(D - 0.98) / 2 + 0.02), mF),
         box(0.60, 0.17, 0.60, (0, 0.475, D / 2 - 0.45), mF),
         box(0.20, 0.36, 0.86, (-sgn * (W / 2 - 0.11), 0.60, D / 2 - 0.44), mF)],
        [box(W - 0.06, 0.24, 0.86, (0, 0.27, D / 2 - 0.44), mF),
         box(W - 0.06, 0.45, back_t, (0, 0.62, D / 2 - 0.11), mF),
         box(1.0, 0.24, D - 0.90, (sgn * (W / 2 - 0.5), 0.27, -(D - 0.92) / 2 + 0.02), mF),
         box(0.20, 0.42, 0.86, (-sgn * (W / 2 - 0.11), 0.58, D / 2 - 0.44), mF)],
    )
    return r


OUT += [
    sofa_lshape("furniture.sofa.lshape.a", "L-Shape Sofa (left chaise)",
                "Reference: modular L-shape 5-seater, 2550x1650x950mm main run with left "
                "chaise; the millennial Jaipur living-room centerpiece. Class detail "
                "(7-seat footprint needs the extra cushion parts).", chaise="left"),
    sofa_lshape("furniture.sofa.lshape.b", "L-Shape Sofa (right chaise)",
                "Right-chaise mirror of the modular L-shape — Part-2 pairs the two for "
                "apartment variety.", chaise="right"),
    sofa_lshape("furniture.sofa.lshape.c", "L-Shape Velvet Sofa (premium)",
                "Velvet-covered L-shape in deep teal with crushed-pile sheen — the "
                "interior-designer spec version.", chaise="left", velvet=True),
]


# ================================================================ sofa-cum-bed
def sofa_cum_bed(rid, label, note, color="#8a8074"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "sofa", "cumbed"], note)
    mF = r.m(mat_fabric(color, 0.95))
    mF2 = r.m(mat_fabric(color, 0.95))  # second fabric slot for futon body (variant target)
    mM = r.m(mat_painted_metal("#5a5e62", 0.5, tex="paint_worn"))
    r.variants = [V("grey", None, None, None), V("indigo", None, "#3f4c74", None),
                  V("mustard", None, "#c9973a", None), V("brick", None, "#8a3a34", None)]
    W, D, H = 1.9, 0.95, 0.82
    r.add(
        # steel fold-out frame (visible under seat)
        box(0.04, 0.30, 0.04, (-W / 2 + 0.12, 0.16, D / 2 - 0.10), mM, rot=[0, 0, 6], mirror="x"),
        box(0.04, 0.30, 0.04, (-W / 2 + 0.12, 0.16, -D / 2 + 0.10), mM, rot=[0, 0, 6], mirror="x"),
        box(W - 0.30, 0.035, 0.04, (0, 0.07, 0), mM),
        # folded futon: thick seat + tilted back
        box(W - 0.08, 0.26, D - 0.10, (0, 0.38, 0.02), mF2, uv={"scale": [3, 2]}),
        box(W - 0.14, 0.09, D - 0.30, (0, 0.55, 0.06), mF2),
        box(W - 0.10, 0.30, 0.16, (0, 0.60, -D / 2 + 0.20), mF, rot=[-14, 0, 0]),
        box(W - 0.14, 0.26, 0.05, (0, 0.62, -D / 2 + 0.11), mF, rot=[-14, 0, 0]),
        # roll-out foot section hint (the folded third)
        box(W - 0.14, 0.05, 0.16, (0, 0.545, -D / 2 + 0.40), mF),
        # arms
        box(0.14, 0.34, D - 0.06, (-W / 2 + 0.08, 0.46, 0.0), mF, mirror="x"),
    )
    r.lod(
        [box(W - 0.08, 0.26, D - 0.10, (0, 0.38, 0.02), mF2),
         box(W - 0.10, 0.32, 0.18, (0, 0.60, -D / 2 + 0.21), mF, rot=[-14, 0, 0]),
         box(0.14, 0.34, D - 0.06, (-W / 2 + 0.08, 0.46, 0.0), mF, mirror="x"),
         box(0.04, 0.32, 0.04, (-W / 2 + 0.12, 0.16, D / 2 - 0.10), mM, mirror="x")],
        [box(W - 0.08, 0.30, D - 0.10, (0, 0.40, 0.0), mF2),
         box(W - 0.10, 0.32, 0.18, (0, 0.60, -D / 2 + 0.20), mF),
         box(0.15, 0.36, D - 0.04, (-W / 2 + 0.08, 0.46, 0.0), mF, mirror="x")],
    )
    return r


OUT += [
    sofa_cum_bed("furniture.sofa.cumbed.a", "Sofa-Cum-Bed (folded)",
                 "Reference: the Indian sofa-cum-bed folded for daytime, 1900x950x820mm; "
                 "steel fold-out frame visible below, thick futon seat + reclined back "
                 "cushion. Every guest room's double duty piece."),
    sofa_cum_bed("furniture.sofa.cumbed.b", "Sofa-Cum-Bed (folded, indigo)",
                 "Same fold-out mechanism in indigo twill — the newer cover after the "
                 "old one wore through.", color="#5a6a8a"),
]


# ================================================================ ottomans
def ottoman(rid, label, note, round_top=True, storage=False, color="#b8a88f"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "ottoman"], note)
    mF = r.m(mat_fabric(color, 0.95, tex="velvet"))
    mW = r.m(mat_wood("teak_b", "#7a5230", 0.5))
    r.variants = [V("cream", None, None), V("indigo", "#3f4c74", None),
                  V("mustard", "#c9973a", None), V("brick", "#8a3a34", None),
                  V("teal", "#3f7f86", None)]
    h = 0.42
    if round_top:
        r.add(lathe([(0.0, 0.0), (0.24, 0.01), (0.245, 0.30), (0.235, 0.36),
                     (0.245, 0.40), (0.0, 0.412)], mat=mF, seg=12, uv={"scale": [4, 1]}),
              cyl(0.018, 0.024, 0.13, (-0.16, 0.065, 0.10), mW, seg=5, mirror="x"),
              cyl(0.018, 0.024, 0.13, (-0.16, 0.065, -0.10), mW, seg=5, mirror="x"))
    else:
        r.add(box(0.55, 0.34, 0.55, (0, 0.22, 0), mF),
              box(0.57, 0.06, 0.57, (0, 0.42, 0), mF),
              box(0.05, 0.13, 0.05, (-0.22, 0.065, 0.22), mW, mirror="x"),
              box(0.05, 0.13, 0.05, (-0.22, 0.065, -0.22), mW, mirror="x"))
    if storage:
        r.add(box(0.46, 0.015, 0.05, (0, 0.36, 0.20), mW))  # lid seam handle strip
    r.lod(
        ([lathe([(0.0, 0.0), (0.24, 0.01), (0.245, 0.38), (0.0, 0.40)], mat=mF, seg=7),
          cyl(0.018, 0.024, 0.13, (-0.16, 0.065, 0.10), mW, seg=4, mirror="x")]
         if round_top else
         [box(0.55, 0.40, 0.55, (0, 0.21, 0), mF),
          box(0.05, 0.13, 0.05, (-0.22, 0.065, 0.22), mW, mirror="x")]),
        [cyl(0.25, 0.24, 0.42, (0, 0.21, 0), mF, seg=6)] if round_top
        else [box(0.57, 0.42, 0.57, (0, 0.21, 0), mF)],
    )
    return r


OUT += [
    ottoman("furniture.sofa.ottoman.round.a", "Round Ottoman (velvet)",
            "Reference: round upholstered ottoman, 490 dia x 420mm on turned legs; "
            "footrest to the L-shape set."),
    ottoman("furniture.sofa.ottoman.box.a", "Box Ottoman (cushion top)",
            "Square ottoman 570x570x450mm with tufted-look cushion top; doubles as "
            "extra seating at parties."),
    ottoman("furniture.sofa.ottoman.storage.a", "Storage Ottoman (with lid seam)",
            "Storage ottoman — lift-top hides the blankets; leather-look seam strip "
            "marks the lid line.", round_top=False, storage=True, color="#8a6a42"),
]


# ================================================================ diwans
def diwan(rid, label, note, cushion=False, bolsters=False, pallet=False,
          gadda_color="#c9bfa8", frame_color="#8a5a2e"):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "diwan"], note)
    mW = r.m(mat_wood("ply" if pallet else "teak_aged", "#b08a5a" if pallet else frame_color,
                      0.8 if pallet else 0.7))
    mF = r.m(mat_fabric(gadda_color, 0.95, tex="razai"))
    mats = [mW, mF]
    if bolsters:
        mB = r.m(mat_fabric("#a84a42", 0.95, tex="razai"))
    r.variants = ([V("natural", None, "#c9bfa8", None),
                   V("indigo_gadda", None, "#3f4c74", "#33527a"),
                   V("mustard_gadda", None, "#c9973a", "#a8862e"),
                   V("brick_gadda", None, "#8a3a34", "#7a2e2e")]
                  if bolsters else
                  [V("natural", None, "#c9bfa8"), V("indigo_gadda", None, "#3f4c74"),
                   V("mustard_gadda", None, "#c9973a"), V("brick_gadda", None, "#8a3a34")])
    L, Wd, H = 1.9, 0.85, 0.45
    if pallet:  # low pallet platform diwan (modern minimal)
        r.add(
            box(L - 0.02, 0.12, Wd - 0.02, (0, 0.06, 0), mW, uv={"scale": [5, 2]}),
            box(0.09, 0.09, 0.09, (-L / 2 + 0.07, 0.045, Wd / 2 - 0.07), mW, mirror="x"),
            box(0.09, 0.09, 0.09, (-L / 2 + 0.07, 0.045, -Wd / 2 + 0.07), mW, mirror="x"),
            box(0.09, 0.09, 0.09, (0, 0.045, Wd / 2 - 0.07), mW),
            box(0.09, 0.09, 0.09, (0, 0.045, -Wd / 2 + 0.07), mW),
            box(L - 0.10, 0.14, Wd - 0.12, (0, 0.26, 0), mF, uv={"scale": [4, 2]}),   # mattress
            box(L - 0.16, 0.05, Wd - 0.18, (0, 0.355, 0), mF, uv={"scale": [4, 2]}),
        )
    else:
        # traditional frame diwan: side rails, turned legs, flat gadda
        r.add(
            box(L - 0.02, 0.10, 0.07, (0, 0.30, Wd / 2 - 0.035), mW),           # rail front
            box(L - 0.02, 0.10, 0.07, (0, 0.30, -Wd / 2 + 0.035), mW),          # rail back
            box(0.07, 0.10, Wd - 0.02, (-L / 2 + 0.035, 0.30, 0), mW),          # rail L
            box(0.07, 0.10, Wd - 0.02, (L / 2 - 0.035, 0.30, 0), mW),           # rail R
            box(L - 0.10, 0.05, Wd - 0.10, (0, 0.36, 0), mW),                   # slat deck
        )
        for lx, lz in ((-L / 2 + 0.08, Wd / 2 - 0.08), (L / 2 - 0.08, Wd / 2 - 0.08),
                       (-L / 2 + 0.08, -Wd / 2 + 0.08), (L / 2 - 0.08, -Wd / 2 + 0.08),
                       (0, Wd / 2 - 0.08), (0, -Wd / 2 + 0.08)):
            r.add(lathe([(0.014, 0.0), (0.024, 0.02), (0.016, 0.13), (0.022, 0.26),
                         (0.014, 0.30)], pos=(lx, 0, lz), mat=mW, seg=4))
        if cushion:
            # upholstered top
            r.add(box(L - 0.06, 0.14, Wd - 0.06, (0, 0.45, 0), mF, uv={"scale": [4, 2]}),
                  box(L - 0.12, 0.05, Wd - 0.12, (0, 0.545, 0), mF, uv={"scale": [4, 2]}))
        else:
            # flat cotton gadda (block-print razai texture)
            r.add(box(L - 0.08, 0.12, Wd - 0.08, (0, 0.44, 0), mF, uv={"scale": [4, 2]}),
                  box(L - 0.14, 0.04, Wd - 0.14, (0, 0.52, 0), mF, uv={"scale": [4, 2]}))
        if bolsters:  # long round cushions along the sides (gadda-taki)
            r.add(cyl(0.10, 0.10, L - 0.10, (0, 0.52, -Wd / 2 + 0.16), mB, seg=7,
                      rot=[0, 0, 90], uv={"scale": [6, 1]}),
                  cyl(0.10, 0.10, L - 0.10, (0, 0.52, Wd / 2 - 0.16), mB, seg=7,
                      rot=[0, 0, 90], uv={"scale": [6, 1]}))
    # lod
    if pallet:
        r.lod([box(L - 0.02, 0.12, Wd - 0.02, (0, 0.06, 0), mW),
               box(L - 0.10, 0.14, Wd - 0.12, (0, 0.26, 0), mF)],
              [box(L - 0.02, 0.38, Wd - 0.02, (0, 0.19, 0), mF)])
    else:
        leg_l = lathe([(0.014, 0.0), (0.024, 0.02), (0.016, 0.13), (0.022, 0.26),
                       (0.014, 0.30)], pos=(-L / 2 + 0.08, 0, Wd / 2 - 0.08), mat=mW, seg=3,
                      mirror="x")
        top_l = (box(L - 0.06, 0.14, Wd - 0.06, (0, 0.45, 0), mF) if cushion
                 else box(L - 0.08, 0.12, Wd - 0.08, (0, 0.44, 0), mF))
        r.lod([box(L - 0.02, 0.10, 0.07, (0, 0.30, Wd / 2 - 0.035), mW),
               box(L - 0.02, 0.10, 0.07, (0, 0.30, -Wd / 2 + 0.035), mW),
               box(0.07, 0.10, Wd - 0.02, (-L / 2 + 0.035, 0.30, 0), mW, mirror="x"),
               top_l, leg_l],
              [box(L - 0.04, 0.14, Wd - 0.04, (0, 0.36, 0), mW),
               box(L - 0.08, 0.14, Wd - 0.08, (0, 0.47, 0), mF)])
    return r


OUT += [
    diwan("furniture.diwan.plain.a", "Diwan (plain frame, flat gadda)",
          "Reference: the Indian diwan — 1900x850x450mm teak frame with turned legs and "
          "a flat cotton gadda; the courtyard/verandah bed-sofa that defines Indian "
          "homes. Block-print razai fabric on the gadda."),
    diwan("furniture.diwan.plain.b", "Diwan (dark frame, worn)",
          "Same diwan with dark aged frame — the haveli original that outlived three "
          "generations.", frame_color="#6e4a2e"),
    diwan("furniture.diwan.cushion.a", "Diwan (cushioned, bolstered)",
          "Cushioned diwan with classic side bolsters (gadda-taki) — the proper "
          "daybed setup for an afternoon nap.", cushion=True, bolsters=True),
    diwan("furniture.diwan.cushion.b", "Diwan (cushioned, mustard)",
          "Cushioned diwan in mustard block-print — the Jhotwara furniture-market "
          "look.", cushion=True, bolsters=True, gadda_color="#c9973a"),
    diwan("furniture.diwan.cushion.c", "Diwan (cushioned, no bolsters)",
          "Cushioned diwan without bolsters — used as hall seating with scattered "
          "cushions.", cushion=True, bolsters=False),
    diwan("furniture.diwan.pallet.a", "Pallet Diwan (low platform)",
          "Modern low pallet diwan in raw plywood — the PG/hostel and rooftop-cafe "
          "aesthetic.", pallet=True),
    diwan("furniture.diwan.pallet.b", "Pallet Diwan (indigo mattress)",
          "Pallet diwan with indigo mattress cover — the Airbnb-room look.",
          pallet=True, gadda_color="#5a6a8a"),
    diwan("furniture.diwan.bolster.a", "Diwan (single bolster, heritage)",
          "Heritage diwan with a single long bolster on the wall side and flat "
          "gadda — how it's actually arranged against a wall.", cushion=False,
          bolsters=True),
]


# ================================================================ bean bags
def beanbag(rid, label, note, color="#c0392b", tall=False):
    r = Recipe(rid, label, ["furniture", "interior", "seating", "beanbag"], note)
    mF = r.m(M(TEX["velvet"], color, 0.9))
    r.variants = [V("red", None), V("navy", "#2c3a52"), V("teal", "#3f7f86"),
                  V("mustard", "#c9973a"), V("black", "#2a2a2c")]
    if tall:
        prof = [(0.0, 0.0), (0.26, 0.008), (0.35, 0.05), (0.39, 0.18), (0.40, 0.34),
                (0.36, 0.50), (0.28, 0.60), (0.16, 0.66), (0.0, 0.68)]
        h = 0.68
    else:
        prof = [(0.0, 0.0), (0.28, 0.008), (0.38, 0.05), (0.42, 0.16), (0.41, 0.28),
                (0.35, 0.38), (0.22, 0.44), (0.0, 0.46)]
        h = 0.46
    r.add(lathe(prof, mat=mF, seg=11, uv={"scale": [4, 1]}),
          cyl(0.30, 0.34, 0.02, (0, h * 0.45, 0), mF, seg=10, capped=False))  # waist crease
    r.lod([lathe([(0.0, 0.0), (0.30, 0.01), (0.40, 0.18), (0.36, 0.34), (0.0, h)],
                 mat=mF, seg=8)],
          [cyl(0.40, 0.30, h, (0, h / 2, 0), mF, seg=6)])
    return r


OUT += [
    beanbag("furniture.beanbag.low.a", "Bean Bag (low lounger)",
            "Reference: the Indian bean bag (Sattva/Urban Living imports), ~840mm dia "
            "x 460mm; crushed-faux-suede shell filled with EPS beans. The gaming-room "
            "throne."),
    beanbag("furniture.beanbag.tall.a", "Bean Bag (tall pear)",
            "Tall pear-shaped bean bag, 780 dia x 680mm — supports the back; dorm-room "
            "classic.", tall=True),
]
