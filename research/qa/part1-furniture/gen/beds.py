#!/usr/bin/env python3
"""beds.py — W7 furniture: beds (wood, steel, hydraulic, bunk, khaat, charpai,
brass, divan, headboards, baby cots, palna cradles).

Real references:
  * Indian double bed (wood): 1800x2000mm frame, headboard 1000-1200mm H
  * single bed: 900-1000x1900mm; bunk: 900x1990x1650mm
  * khaat (rope cot): 1900x900x450mm — 4 turned legs, rope mesh deck
  * charpai: 2000x900x450mm heavier frame
  * brass bed (heritage): 1500x1900, turned brass posts
  * steel tube bed: painted 25mm tube, everywhere in budget hotels
  * palna: traditional baby cradle ~900x500, cloth or wooden, on stand/chain
"""
from common import (Recipe, box, plane, cyl, cone, sphere, lathe, tube, mx, M, V,
                    TEX, mat_wood, mat_fabric, mat_plastic, mat_steel,
                    mat_painted_metal, pad_variants)
import math

OUT = []


# ================================================================ wood beds
def bed_wood(rid, label, note, double=True, carved=False, storage=False,
             with_mattress=True, sheet=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed"], note)
    mW = r.m(mat_wood("teak_a" if carved else "teak_aged", "#8a5a2e" if carved else "#7d5c38",
                      0.6))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    mS = r.m(M(TEX["bedsheet"], "#ffffff", 0.92))
    mats = [mW, mF, mS]
    r.variants = [V("teak", None, None, None), V("walnut", "#5a3a22", None, None),
                  V("painted_teal", "#3f7f86", None, None),
                  V("painted_pink", "#d97b8f", None, None)]
    W, L = (1.5, 2.0) if double else (0.95, 1.95)
    hb_h = 1.05 if carved else 0.85
    fb_h = 0.38
    # frame: 2 side rails + head/foot boards + legs
    r.add(
        box(0.09, 0.22, L - 0.20, (-W / 2 + 0.045, 0.28, 0), mW),
        box(0.09, 0.22, L - 0.20, (W / 2 - 0.045, 0.28, 0), mW),
        box(W - 0.18, 0.22, 0.07, (0, 0.28, L / 2 - 0.115), mW),   # foot board
        box(W - 0.10, hb_h - 0.10, 0.06, (0, hb_h / 2 + 0.05, -L / 2 + 0.06), mW),  # headboard
        box(W - 0.04, 0.10, 0.05, (0, hb_h - 0.02, -L / 2 + 0.055), mW),  # headboard crest
        box(W - 0.18, 0.05, L - 0.24, (0, 0.41, 0), mW),            # slat deck
        box(0.09, 0.28, 0.09, (-W / 2 + 0.045, 0.14, -L / 2 + 0.09), mW, mirror="x"),
        box(0.09, 0.28, 0.09, (-W / 2 + 0.045, 0.14, L / 2 - 0.09), mW, mirror="x"),
    )
    if carved:
        # panel molding on headboard + corner posts
        r.add(box(W - 0.30, hb_h - 0.36, 0.028, (0, hb_h / 2 + 0.05, -L / 2 + 0.085), mW),
              box(0.07, hb_h, 0.07, (-W / 2 + 0.035, hb_h / 2, -L / 2 + 0.045), mW, mirror="x"),
              cone(0.035, 0.07, (-W / 2 + 0.035, hb_h + 0.035, -L / 2 + 0.045), mW, seg=5,
                   mirror="x"))
    if storage:
        r.add(box(W - 0.22, 0.16, L - 0.30, (0, 0.10, 0), mW),     # drawer box body
              box(0.30, 0.10, 0.02, (-W / 4, 0.12, L / 2 - 0.145), mW, mirror="x"),
              cyl(0.012, 0.012, 0.09, (-W / 4, 0.12, L / 2 - 0.13), mW, seg=5,
                  rot=[90, 0, 0], mirror="x"))                       # drawer pulls
    if with_mattress:
        r.add(box(W - 0.14, 0.20, L - 0.28, (0, 0.535, 0), mF, uv={"scale": [2, 4]}),
              box(W - 0.20, 0.05, L - 0.34, (0, 0.66, 0), mF, uv={"scale": [2, 4]}))
        if sheet:
            r.add(box(W - 0.16, 0.04, L - 0.30, (0, 0.665, 0.02), mS, uv={"scale": [2, 4]}))
    r.lod(
        [box(W, 0.26, L - 0.16, (0, 0.28, 0), mW),
         box(W - 0.10, hb_h - 0.10, 0.08, (0, hb_h / 2 + 0.05, -L / 2 + 0.08), mW)] +
        ([box(W - 0.14, 0.24, L - 0.28, (0, 0.53, 0), mF)] if with_mattress else []),
        [box(W, 0.30, L - 0.10, (0, 0.30, 0), mW),
         box(W - 0.06, hb_h, 0.12, (0, hb_h / 2, -L / 2 + 0.10), mW)] +
        ([box(W - 0.14, 0.24, L - 0.26, (0, 0.53, 0), mF)] if with_mattress else []),
    )
    return r


OUT += [
    bed_wood("furniture.bed.double.wood.a", "Double Bed (teak, plain)",
             "Reference: standard Indian double bed, 1500x2000mm external, frame rail "
             "300mm, headboard 850mm; slat deck + mattress on ticking texture. The "
             "default master-bedroom bed."),
    bed_wood("furniture.bed.double.wood.b", "Double Bed (carved headboard)",
             "Carved-headboard double bed — Rajasthani style with molded panel and "
             "post finials; the marriage bed of the house.", carved=True, sheet=True),
    bed_wood("furniture.bed.double.wood.c", "Double Bed (with storage drawers)",
             "Storage double bed: two pull-out drawers under the deck — the Indian "
             "answer to small homes (blankets + winter clothes live here).", storage=True),
    bed_wood("furniture.bed.single.wood.a", "Single Bed (wood)",
             "Single bed 950x1950mm — the kids'/guest-room standard; same rail "
             "construction as the double.", double=False),
    bed_wood("furniture.bed.single.wood.b", "Single Bed (wood, no mattress)",
             "Bare single bed frame — sold without mattress in Jhotwara market; "
             "Part-2 pairs it with separate mattress objects.", double=False,
             with_mattress=False),
]


# ================================================================ steel beds
def bed_steel(rid, label, note, double=True, chipped=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "metal"], note)
    tex = "rust" if chipped else "scuff"
    color = "#8a6a4e" if chipped else "#6e8a52"
    mM = r.m(mat_painted_metal(color, 0.65 if chipped else 0.5, tex=tex))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("green", None, None), V("grey", "#8b939a", None),
                  V("maroon", "#7a2e2e", None), V("cream", "#d9d2c0", None),
                  V("chipped_rust", "#8a6a4e", None)]
    W, L = (1.4, 1.95) if double else (0.95, 1.9)
    hb_h, fb_h = 0.95, 0.55
    r.add(
        # head/foot end tube frames with cross rails
        tube([(-W / 2 + 0.03, 0.03, -L / 2 + 0.03), (-W / 2 + 0.03, hb_h, -L / 2 + 0.03),
              (W / 2 - 0.03, hb_h, -L / 2 + 0.03), (W / 2 - 0.03, 0.03, -L / 2 + 0.03)],
             0.022, mM, seg=4),
        tube([(-W / 2 + 0.03, 0.03, L / 2 - 0.03), (-W / 2 + 0.03, fb_h, L / 2 - 0.03),
              (W / 2 - 0.03, fb_h, L / 2 - 0.03), (W / 2 - 0.03, 0.03, L / 2 - 0.03)],
             0.022, mM, seg=4),
        cyl(0.017, 0.017, W - 0.10, (0, hb_h - 0.12, -L / 2 + 0.03), mM, seg=5, rot=[0, 0, 90]),
        cyl(0.017, 0.017, W - 0.10, (0, 0.55, -L / 2 + 0.03), mM, seg=5, rot=[0, 0, 90]),
        cyl(0.017, 0.017, W - 0.10, (0, fb_h - 0.10, L / 2 - 0.03), mM, seg=5, rot=[0, 0, 90]),
        # side rails
        cyl(0.02, 0.02, L - 0.12, (-W / 2 + 0.03, 0.36, 0), mM, seg=5, rot=[90, 0, 0]),
        cyl(0.02, 0.02, L - 0.12, (W / 2 - 0.03, 0.36, 0), mM, seg=5, rot=[90, 0, 0]),
        box(W - 0.10, 0.035, L - 0.22, (0, 0.36, 0), mM),            # ply deck
        # mattress
        box(W - 0.12, 0.18, L - 0.20, (0, 0.47, 0), mF, uv={"scale": [2, 4]}),
        box(W - 0.18, 0.05, L - 0.26, (0, 0.585, 0), mF, uv={"scale": [2, 4]}),
    )
    r.lod(
        [box(W, hb_h, 0.06, (0, hb_h / 2, -L / 2 + 0.03), mM),
         box(W, fb_h, 0.06, (0, fb_h / 2, L / 2 - 0.03), mM),
         box(W - 0.06, 0.30, L - 0.14, (0, 0.36, 0), mM),
         box(W - 0.12, 0.22, L - 0.20, (0, 0.47, 0), mF)],
        [box(W, 0.32, L - 0.10, (0, 0.36, 0), mM),
         box(W - 0.08, hb_h - 0.32, 0.08, (0, (hb_h + 0.32) / 2, -L / 2 + 0.06), mM),
         box(W - 0.10, 0.22, L - 0.18, (0, 0.50, 0), mF)],
    )
    return r


OUT += [
    bed_steel("furniture.bed.double.steel.a", "Steel Tube Double Bed (painted)",
            "Reference: 25mm painted-steel-tube double bed, 1400x1950mm — the budget "
            "hotel and PG staple across India. Head/foot end tube hoops, ply deck, "
            "ticking mattress."),
    bed_steel("furniture.bed.double.steel.b", "Steel Tube Double Bed (chipped, rusty)",
            "Same tube bed after 15 years: enamel chipped to bare metal, rust bloom "
            "at the welds — the dharamshala room.", chipped=True),
    bed_steel("furniture.bed.single.steel.a", "Steel Tube Single Bed",
            "Single tube bed 950x1900mm — hostel lines of these.", double=False),
    bed_steel("furniture.bed.single.steel.b", "Steel Tube Single Bed (worn)",
            "Worn single tube bed, rust at the feet — the paying-guest classic.",
            double=False, chipped=True),
]


# ============================================================ hydraulic bed
def bed_hydraulic(rid, label, note, color="#6e4226"):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "storage"], note)
    mW = r.m(mat_wood("rosewood", color, 0.45))
    mM = r.m(mat_steel("#b8bec4", 0.35, 0.85))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("walnut", None, None, None), V("sheesham", "#6e4226", None, None),
                  V("grey_oak", "#9a8a72", None, None), V("white", "#d9d2c0", None, None)]
    W, L = 1.55, 2.02
    r.add(
        box(W - 0.04, 0.30, L - 0.04, (0, 0.15, 0), mW, uv={"scale": [3, 5]}),  # box body
        box(W - 0.10, 0.06, L - 0.10, (0, 0.33, 0), mW),               # deck lip
        box(W - 0.08, 0.72, 0.05, (0, 0.66, -L / 2 + 0.05), mW),       # tall headboard
        box(W - 0.02, 0.12, 0.07, (0, 1.06, -L / 2 + 0.055), mW),      # headboard cap
        box(W - 0.26, 0.10, 0.028, (0, 0.70, -L / 2 + 0.082), mW),     # headboard panel
        cyl(0.014, 0.014, 0.16, (W / 2 - 0.10, 0.06, L / 2 - 0.10), mM, seg=5,
            rot=[90, 0, 0], mirror="x"),                               # gas struts (foot)
        cyl(0.012, 0.012, 0.14, (W / 2 - 0.10, 0.06, -L / 2 + 0.10), mM, seg=5,
            rot=[90, 0, 0], mirror="x"),
        box(W - 0.12, 0.20, L - 0.18, (0, 0.46, 0), mF, uv={"scale": [2, 4]}),   # mattress
        box(W - 0.18, 0.05, L - 0.24, (0, 0.585, 0), mF, uv={"scale": [2, 4]}),
    )
    r.lod(
        [box(W - 0.04, 0.36, L - 0.04, (0, 0.18, 0), mW),
         box(W - 0.08, 0.72, 0.06, (0, 0.66, -L / 2 + 0.05), mW),
         box(W - 0.12, 0.22, L - 0.18, (0, 0.47, 0), mF)],
        [box(W - 0.04, 0.36, L - 0.04, (0, 0.18, 0), mW),
         box(W - 0.08, 0.74, 0.10, (0, 0.67, -L / 2 + 0.08), mW),
         box(W - 0.12, 0.22, L - 0.18, (0, 0.50, 0), mF)],
    )
    return r


OUT += [
    bed_hydraulic("furniture.bed.double.hydraulic.a", "Hydraulic Storage Bed (walnut)",
                  "Reference: hydraulic-lift storage bed, 1550x2020mm — entire deck "
                  "lifts on gas struts; engineered-wood body in walnut laminate. The "
                  "2015+ Indian master-bedroom upgrade."),
    bed_hydraulic("furniture.bed.double.hydraulic.b", "Hydraulic Storage Bed (grey oak)",
                  "Grey-oak laminate hydraulic bed — the e-commerce showroom variant.",
                  color="#9a8a72"),
]


# ================================================================ bunk beds
def bed_bunk(rid, label, note, steel=True):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "bunk"], note,
               klass="detail")
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    if steel:
        mM = r.m(mat_painted_metal("#7d98a8", 0.5))
        mS = mM
    else:
        mS = r.m(mat_wood("teak_aged", "#7d5c38", 0.7))
        mM = mS
    r.variants = [V("sky", None, None), V("grey", "#8b939a", None),
                  V("maroon", "#7a2e2e", None), V("sheesham", "#6e4226", None)]
    W, L, H = 0.98, 2.0, 1.62
    posts = [(-W / 2 + 0.03, -L / 2 + 0.03), (W / 2 - 0.03, -L / 2 + 0.03),
             (-W / 2 + 0.03, L / 2 - 0.03), (W / 2 - 0.03, L / 2 - 0.03)]
    for i, (px, pz) in enumerate(posts):
        r.add(cyl(0.024, 0.024, H, (px, H / 2, pz), mS, seg=5,
                  rot=[0, 0, 2 if px > 0 else -2]))
    # guard rails (top) + ladders
    r.add(cyl(0.014, 0.014, L - 0.12, (W / 2 - 0.03, 1.06, 0), mS, seg=4, rot=[90, 0, 0]),
          cyl(0.014, 0.014, W - 0.10, (0, 1.06, L / 2 - 0.03), mS, seg=4, rot=[0, 0, 90]))
    for y in (0.38, 0.66, 0.94):  # ladder rungs climb the foot end
        r.add(cyl(0.013, 0.013, W - 0.16, (0, y, L / 2 - 0.03), mS, seg=4,
                  rot=[0, 0, 90]))
    # decks + mattresses
    for y_deck, y_mat in ((0.34, 0.46), (1.18, 1.30)):
        r.add(box(W - 0.08, 0.035, L - 0.10, (0, y_deck, 0), mS),
              box(W - 0.14, 0.16, L - 0.18, (0, y_mat, 0), mF, uv={"scale": [2, 4]}),
              box(W - 0.20, 0.05, L - 0.24, (0, y_mat + 0.105, 0), mF, uv={"scale": [2, 4]}))
    r.lod(
        [cyl(0.026, 0.026, H, (-W / 2 + 0.03, H / 2, -L / 2 + 0.03), mS, seg=4, mirror="x"),
         cyl(0.026, 0.026, H, (-W / 2 + 0.03, H / 2, L / 2 - 0.03), mS, seg=4, mirror="x"),
         box(W - 0.06, 0.05, L - 0.08, (0, 0.36, 0), mS),
         box(W - 0.06, 0.05, L - 0.08, (0, 1.20, 0), mS),
         box(W - 0.14, 0.18, L - 0.18, (0, 0.47, 0), mF),
         box(W - 0.14, 0.18, L - 0.18, (0, 1.31, 0), mF),
         box(W - 0.04, 0.08, 0.05, (0, 1.08, L / 2 - 0.03), mS)],
        [box(W, H, 0.10, (0, H / 2, -L / 2 + 0.05), mS),
         box(W, H, 0.10, (0, H / 2, L / 2 - 0.05), mS),
         box(W - 0.04, 0.30, L - 0.10, (0, 0.30, 0), mS),
         box(W - 0.04, 0.30, L - 0.10, (0, 1.14, 0), mS)],
    )
    return r


OUT += [
    bed_bunk("furniture.bed.bunk.steel.a", "Steel Bunk Bed",
             "Reference: steel bunk bed 980x2000x1620mm — hostel/PG standard with "
             "ladder at the foot. Class detail (double deck + rails)."),
    bed_bunk("furniture.bed.bunk.wood.a", "Wooden Bunk Bed",
             "Wooden bunk in aged teak — the family home version where two brothers "
             "share a room.", steel=False),
]


# ================================================================ khaat!
def khaat(rid, label, note, rope_color="#c9a87c", weathered=False, with_gadda=False,
          frame_color="#8a5a2e"):
    """The khaat: rope-weave cot of North India."""
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "khaat",
                            "heritage"], note)
    mW = r.m(mat_wood("teak_aged", "#8a6a42" if weathered else frame_color,
                      0.8 if weathered else 0.65))
    mR = r.m(M(TEX["charpai"], rope_color, 0.95, 0.0, side="double"))
    mats = [mW, mR]
    if with_gadda:
        mG = r.m(M(TEX["razai"], "#c9bfa8", 0.95))
    r.variants = ([V("teak_classic", None, "#c9a87c", None),
                   V("blue_rope", None, "#8a9ab0", None),
                   V("red_rope", None, "#c98868", None),
                   V("weathered_rope", "#8a6a42", "#b8a888", None)]
                  if with_gadda else
                  [V("teak_classic", None, "#c9a87c"),
                   V("blue_rope", None, "#8a9ab0"),
                   V("red_rope", None, "#c98868"),
                   V("weathered_rope", "#8a6a42", "#b8a888")])
    W, L, H = 0.92, 1.92, 0.46
    # 4 iconic turned legs (fat at top, ringed)
    leg_prof = [(0.016, 0.0), (0.030, 0.025), (0.020, 0.12), (0.028, 0.30),
                (0.034, 0.37), (0.026, 0.44)]
    for lx, lz in ((-W / 2 + 0.06, L / 2 - 0.06), (W / 2 - 0.06, L / 2 - 0.06),
                   (-W / 2 + 0.06, -L / 2 + 0.06), (W / 2 - 0.06, -L / 2 + 0.06)):
        r.add(lathe(leg_prof, pos=(lx, 0, lz), mat=mW, seg=5))
    # frame rails + end stretchers (rope wraps around these)
    r.add(box(0.065, 0.10, L, (-W / 2 + 0.032, 0.38, 0), mW),
          box(0.065, 0.10, L, (W / 2 - 0.032, 0.38, 0), mW),
          box(W - 0.12, 0.10, 0.065, (0, 0.38, -L / 2 + 0.032), mW),
          box(W - 0.12, 0.10, 0.065, (0, 0.38, L / 2 - 0.032), mW),
          # rope deck: woven plane + sag hint
          plane(W - 0.14, L - 0.14, (0, 0.425, 0), mR, rot=[-90, 0, 0],
                uv={"scale": [5, 10]}),
          plane(W - 0.20, L - 0.20, (0, 0.408, 0), mR, rot=[-90, 0, 0],
                uv={"scale": [4, 8]}))
    if with_gadda:
        r.add(box(W - 0.16, 0.09, L - 0.20, (0, 0.48, 0), mG, uv={"scale": [3, 5]}),
              box(W - 0.22, 0.035, L - 0.26, (0, 0.545, 0), mG, uv={"scale": [3, 5]}))
    leg_l1 = [(0.018, 0.0), (0.030, 0.06), (0.024, 0.28), (0.028, 0.44)]
    r.lod(
        [lathe(leg_l1, pos=(-W / 2 + 0.06, 0, L / 2 - 0.06), mat=mW, seg=3, mirror="x"),
         lathe(leg_l1, pos=(-W / 2 + 0.06, 0, -L / 2 + 0.06), mat=mW, seg=3, mirror="x"),
         box(0.065, 0.10, L, (-W / 2 + 0.032, 0.38, 0), mW, mirror="x"),
         box(W - 0.12, 0.10, 0.065, (0, 0.38, -L / 2 + 0.032), mW, mirror="z"),
         plane(W - 0.14, L - 0.14, (0, 0.425, 0), mR, rot=[-90, 0, 0])],
        [box(0.07, 0.44, L, (-W / 2 + 0.035, 0.22, 0), mW, mirror="x"),
         box(W - 0.10, 0.44, 0.07, (0, 0.22, -L / 2 + 0.035), mW),
         box(W - 0.14, 0.06, L - 0.14, (0, 0.42, 0), mR)],
    )
    return r


OUT += [
    khaat("furniture.bed.khaat.a", "Khaat Rope Cot (classic)",
          "Reference: THE khaat/khatiya — rope-woven cot of North India, 920x1920x460mm; "
          "4 turned legs, wrap-frame the rope mesh tensions around, colorful nylon rope "
          "in the classic diamond weave (SVG charpai_weave_a). Summer nights on the "
          "rooftop = rows of these."),
    khaat("furniture.bed.khaat.b", "Khaat Rope Cot (blue rope)",
          "Khaat restrung in blue nylon rope — the modern rope color.", rope_color="#8a9ab0"),
    khaat("furniture.bed.khaat.c", "Khaat Rope Cot (weathered)",
          "A khaat after years outside: silvered wood, slack dusty rope.", weathered=True),
    khaat("furniture.bed.khaat.d", "Khaat Rope Cot (with gadda)",
          "Khaat dressed with a block-print gadda mattress — winter mode.", with_gadda=True),
    khaat("furniture.bed.charpai.a", "Charpai (heavy frame)",
          "Reference: the charpai — the heavier village cousin of the khaat, thicker "
          "frame members (75mm rails), rope deck. The panchayat-hall seating.", 
          frame_color="#7a4a26"),
    khaat("furniture.bed.charpai.b", "Charpai (weathered, sagging)",
          "Old charpai: frame gone silver, rope sagging low in the middle — still "
          "everyone's favorite afternoon spot.", weathered=True, rope_color="#b8a888"),
]


# ================================================================ brass bed
def bed_brass(rid, label, note, polished=True):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "heritage",
                            "brass"], note, klass="detail")
    mBr = r.m(M(TEX["brass"], "#d9b96a" if polished else "#a89258",
                0.25 if polished else 0.5, 0.9))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("polished", None, None), V("aged", None, "#d9d2c0")]
    W, L = 1.42, 1.92
    hb_h, fb_h = 1.25, 0.85
    # turned posts with ball finials
    post_prof = [(0.02, 0.0), (0.03, 0.03), (0.022, 0.18), (0.03, 0.60),
                 (0.024, 1.02), (0.03, 1.16)]
    for px, pz, h in ((-W / 2 + 0.04, -L / 2 + 0.04, hb_h), (W / 2 - 0.04, -L / 2 + 0.04, hb_h),
                      (-W / 2 + 0.04, L / 2 - 0.04, fb_h), (W / 2 - 0.04, L / 2 - 0.04, fb_h)):
        pp = [(a, b * h / 1.16) for a, b in post_prof]
        r.add(lathe(pp, pos=(px, 0, pz), mat=mBr, seg=6),
              sphere(0.038, (px, h + 0.02, pz), mBr, seg=6))
    # tube rails: head/foot hoops + side rails
    r.add(cyl(0.015, 0.015, W - 0.10, (0, hb_h - 0.16, -L / 2 + 0.04), mBr, seg=5, rot=[0, 0, 90]),
          cyl(0.015, 0.015, W - 0.10, (0, hb_h - 0.45, -L / 2 + 0.04), mBr, seg=5, rot=[0, 0, 90]),
          cyl(0.015, 0.015, W - 0.10, (0, fb_h - 0.16, L / 2 - 0.04), mBr, seg=5, rot=[0, 0, 90]),
          cyl(0.015, 0.015, W - 0.10, (0, fb_h - 0.42, L / 2 - 0.04), mBr, seg=5, rot=[0, 0, 90]),
          cyl(0.016, 0.016, L - 0.12, (-W / 2 + 0.04, 0.36, 0), mBr, seg=5, rot=[90, 0, 0]),
          cyl(0.016, 0.016, L - 0.12, (W / 2 - 0.04, 0.36, 0), mBr, seg=5, rot=[90, 0, 0]),
          box(W - 0.10, 0.035, L - 0.18, (0, 0.36, 0), mBr),
          box(W - 0.14, 0.18, L - 0.22, (0, 0.47, 0), mF, uv={"scale": [2, 4]}),
          box(W - 0.20, 0.05, L - 0.28, (0, 0.585, 0), mF, uv={"scale": [2, 4]}))
    r.lod(
        [lathe([(0.02, 0.0), (0.03, 0.03), (0.024, 0.6), (0.03, 1.16)],
               pos=(-W / 2 + 0.04, 0, -L / 2 + 0.04), mat=mBr, seg=4, mirror="x"),
         lathe([(0.02, 0.0), (0.03, 0.03), (0.024, 0.5), (0.03, 0.86)],
               pos=(-W / 2 + 0.04, 0, L / 2 - 0.04), mat=mBr, seg=4, mirror="x"),
         cyl(0.016, 0.016, L - 0.12, (-W / 2 + 0.04, 0.36, 0), mBr, seg=4, rot=[90, 0, 0],
             mirror="x"),
         box(W - 0.10, 0.05, L - 0.16, (0, 0.37, 0), mBr),
         box(W - 0.14, 0.18, L - 0.20, (0, 0.47, 0), mF)],
        [box(W, hb_h, 0.08, (0, hb_h / 2, -L / 2 + 0.05), mBr),
         box(W, fb_h, 0.08, (0, fb_h / 2, L / 2 - 0.05), mBr),
         box(W - 0.08, 0.30, L - 0.10, (0, 0.34, 0), mBr),
         box(W - 0.12, 0.20, L - 0.18, (0, 0.48, 0), mF)],
    )
    return r


OUT += [
    bed_brass("furniture.bed.brass.a", "Brass Bed (polished, heritage)",
              "Reference: the turn-of-the-century brass bed of Rajput households — "
              "1500x1900 with 1.25m turned posts, ball finials, double tube hoops. "
              "Polished for guests. Class detail (turned posts)."),
    bed_brass("furniture.bed.brass.b", "Brass Bed (aged patina)",
              "The same heirloom bed unpolished for 20 years: dull patina, darker "
              "brass. Still the best bed in the house.", polished=False),
]


# ================================================================ divans
def bed_divan(rid, label, note, low=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "divan"], note)
    mW = r.m(mat_wood("teak_aged", "#7d5c38", 0.7))
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("teak_natural", None, None), V("painted_teal", "#3f7f86", None),
                  V("painted_maroon", "#7a2e2e", None)]
    W, L = 1.2, 1.9
    fh = 0.28 if low else 0.42
    mat_y = 0.24 + 0.105  # mattress bottom rests on the box base top (0.24)
    r.add(
        box(W - 0.04, 0.24, L - 0.04, (0, 0.12, 0), mW, uv={"scale": [3, 5]}),  # box base
        box(W - 0.12, 0.20, L - 0.12, (0, mat_y, 0), mF, uv={"scale": [2, 4]}),  # mattress
        box(W - 0.18, 0.05, L - 0.18, (0, mat_y + 0.125, 0), mF, uv={"scale": [2, 4]}),
    )
    if not low:
        # stub legs below the box base (0.18 tall, hidden mostly by the base)
        r.add(box(0.06, 0.18, 0.06, (-W / 2 + 0.05, 0.09, L / 2 - 0.06), mW, mirror="x"),
              box(0.06, 0.18, 0.06, (-W / 2 + 0.05, 0.09, -L / 2 + 0.06), mW, mirror="x"))
    r.lod(
        [box(W - 0.04, 0.24, L - 0.04, (0, 0.12, 0), mW),
         box(W - 0.12, 0.24, L - 0.12, (0, mat_y + 0.01, 0), mF)],
        [box(W - 0.04, 0.30, L - 0.04, (0, 0.15, 0), mW),
         box(W - 0.12, 0.24, L - 0.12, (0, mat_y + 0.01, 0), mF)],
    )
    return r


OUT += [
    bed_divan("furniture.bed.divan.a", "Box Divan (legged)",
              "Reference: box divan base 1200x1900x420 with mattress — the simple "
              "guest-room bed; box base + four stub legs."),
    bed_divan("furniture.bed.divan.b", "Box Divan (low platform)",
              "Floor-hugging low divan (280mm base) — modern minimal bedrooms and "
              "PGs.", low=True),
]


# ============================================================ headboards
def headboard(rid, label, note, upholstered=False):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "bed", "headboard"], note)
    if upholstered:
        mF = r.m(M(TEX["tufted"], "#8a8074", 0.95))
        mW = r.m(mat_wood("ply", "#9a8a72", 0.7))
        r.variants = [V("grey", None, None), V("indigo", "#3f4c74", None),
                      V("mustard", "#c9973a", None), V("jaipur_pink", "#d97b8f", None)]
    else:
        mW = r.m(mat_wood("teak_a", "#8a5a2e", 0.6))
        mW2 = r.m(mat_wood("teak_b", "#9a7448", 0.55))
        r.variants = [V("teak", None, None), V("walnut", "#5a3a22", None),
                      V("painted_teal", "#3f7f86", None)]
    W, H = 1.55, 1.1
    if upholstered:
        r.add(
            box(W, H - 0.10, 0.09, (0, H / 2 + 0.05, 0), mF),
            box(W - 0.10, 0.06, 0.11, (0, H - 0.02, 0), mF),
            box(W - 0.06, 0.10, 0.10, (0, 0.05, 0), mW),   # ply base plate
        )
    else:
        r.add(
            box(W - 0.10, H - 0.16, 0.05, (0, H / 2 + 0.08, 0), mW),
            box(W - 0.02, 0.10, 0.07, (0, H - 0.03, 0), mW),
            box(0.06, H, 0.06, (-W / 2 + 0.03, H / 2, 0), mW, mirror="x"),
            box(W - 0.16, 0.24, 0.055, (0, H / 2 - 0.10, 0.012), mW2),  # inner panel
        )
    r.lod(
        [box(W, H, 0.10, (0, H / 2, 0), mF if upholstered else mW)],
        [box(W, H, 0.10, (0, H / 2, 0), mF if upholstered else mW)],
    )
    return r


OUT += [
    headboard("furniture.bed.headboard.wood.a", "Wooden Headboard (panel)",
              "Standalone wooden headboard 1550x1100mm — slat panel with posts; Part-2 "
              "mounts against walls or pairs with bare frames."),
    headboard("furniture.bed.headboard.uph.a", "Upholstered Headboard (tufted)",
              "Tufted upholstered headboard — the 2020s bedroom upgrade, diamond-"
              "buttoned in velvet-look fabric.", upholstered=True),
]


# ============================================================ baby cot/palna
def baby_cot(rid, label, note):
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "baby"], note,
               klass="detail")
    mW = r.m(mat_wood("teak_b", "#c9a877", 0.5))  # light baby-safe finish
    mF = r.m(M(TEX["tick"], "#ffffff", 0.92))
    r.variants = [V("honey", None, None), V("white", "#e3ded2", None),
                  V("grey", "#b8b0a4", None)]
    W, L, H = 0.68, 1.25, 0.90
    # 4 tall posts + rails all around + mattress
    for px, pz in ((-W / 2 + 0.03, -L / 2 + 0.03), (W / 2 - 0.03, -L / 2 + 0.03),
                   (-W / 2 + 0.03, L / 2 - 0.03), (W / 2 - 0.03, L / 2 - 0.03)):
        r.add(cyl(0.016, 0.019, H, (px, H / 2, pz), mW, seg=5))
    for y in (0.48, 0.72):
        # long rails (left + right, axis along Z)
        r.add(cyl(0.011, 0.011, L - 0.08, (-W / 2 + 0.03, y, 0), mW, seg=4, rot=[90, 0, 0]))
        r.add(cyl(0.011, 0.011, L - 0.08, (W / 2 - 0.03, y, 0), mW, seg=4, rot=[90, 0, 0]))
        # short rails (head + foot, axis along X)
        r.add(cyl(0.011, 0.011, W - 0.08, (0, y, -L / 2 + 0.03), mW, seg=4, rot=[0, 0, 90]))
        r.add(cyl(0.011, 0.011, W - 0.08, (0, y, L / 2 - 0.03), mW, seg=4, rot=[0, 0, 90]))
    # spindles: 2 long sides x 5, 2 short sides x 3 (upper half)
    for i in range(1, 6):
        z = -L / 2 + 0.06 + (L - 0.12) * i / 6
        r.add(cyl(0.008, 0.008, 0.42, (-W / 2 + 0.03, 0.44, z), mW, seg=4, mirror=None),
              cyl(0.008, 0.008, 0.42, (W / 2 - 0.03, 0.44, z), mW, seg=4))
    for i in range(1, 4):
        x = -W / 2 + 0.06 + (W - 0.12) * i / 4
        r.add(cyl(0.008, 0.008, 0.42, (x, 0.44, -L / 2 + 0.03), mW, seg=4),
              cyl(0.008, 0.008, 0.42, (x, 0.44, L / 2 - 0.03), mW, seg=4))
    r.add(box(W - 0.06, 0.03, L - 0.06, (0, 0.28, 0), mW),                     # deck
          box(W - 0.12, 0.10, L - 0.12, (0, 0.34, 0), mF, uv={"scale": [2, 3]}))  # mattress
    r.lod(
        [cyl(0.017, 0.02, H, (-W / 2 + 0.03, H / 2, -L / 2 + 0.03), mW, seg=4, mirror="x"),
         cyl(0.017, 0.02, H, (-W / 2 + 0.03, H / 2, L / 2 - 0.03), mW, seg=4, mirror="x"),
         box(W, 0.42, 0.03, (0, 0.44, -L / 2 + 0.03), mW, mirror="z"),
         box(W, 0.42, 0.03, (0, 0.44, L / 2 - 0.03), mW),
         box(0.03, 0.42, L, (-W / 2 + 0.03, 0.44, 0), mW, mirror="x"),
         box(W - 0.06, 0.16, L - 0.06, (0, 0.32, 0), mF)],
        [box(W, 0.62, 0.04, (0, 0.60, -L / 2 + 0.02), mW, mirror="z"),
         box(0.04, 0.62, L, (-W / 2 + 0.02, 0.60, 0), mW, mirror="x"),
         box(W - 0.06, 0.20, L - 0.06, (0, 0.32, 0), mF)],
    )
    return r


def palna(rid, label, note, wooden=False):
    """Palna: the traditional baby cradle."""
    r = Recipe(rid, label, ["furniture", "interior", "bedroom", "baby", "heritage"], note,
               klass="detail")
    mW = r.m(mat_wood("teak_b", "#a8814e", 0.55))
    if wooden:
        mB = mW
        r.variants = [V("teak", None), V("painted_pink", "#d97b8f"),
                      V("painted_teal", "#3f7f86")]
    else:
        mB = r.m(M(TEX["razai"], "#d97b8f", 0.95))  # cloth basket in block print
        r.variants = [V("pink_print", None, None), V("indigo_print", None, "#33527a"),
                      V("mustard_print", None, "#c9973a")]
    W, L = 0.55, 0.95
    # stand: two A-frames + crossbar
    for sz in (-L / 2 + 0.15, L / 2 - 0.15):
        r.add(cyl(0.018, 0.022, 1.05, (-0.30, 0.52, sz), mW, seg=5, rot=[0, 0, 16]),
              cyl(0.018, 0.022, 1.05, (0.30, 0.52, sz), mW, seg=5, rot=[0, 0, -16]))
    r.add(cyl(0.014, 0.014, L - 0.20, (0, 1.02, 0), mW, seg=5, rot=[90, 0, 0]))  # crossbar
    # hanging cradle basket + hooks
    if wooden:
        r.add(box(W - 0.06, 0.16, L - 0.30, (0, 0.78, 0), mB),
              box(W - 0.06, 0.05, 0.05, (0, 0.66, L / 2 - 0.20), mB),
              box(W - 0.06, 0.05, 0.05, (0, 0.66, -L / 2 + 0.20), mB))
    else:
        r.add(box(W - 0.02, 0.20, L - 0.24, (0, 0.76, 0), mB, uv={"scale": [2, 3]}),
              box(W - 0.10, 0.05, L - 0.34, (0, 0.875, 0), mB, uv={"scale": [2, 3]}))
    r.add(cyl(0.006, 0.006, 0.16, (0, 0.94, L / 2 - 0.18), mW, seg=4),
          cyl(0.006, 0.006, 0.16, (0, 0.94, -L / 2 + 0.18), mW, seg=4))  # hook ropes
    r.lod(
        [cyl(0.02, 0.024, 1.05, (-0.30, 0.52, L / 2 - 0.15), mW, seg=4, rot=[0, 0, 16]),
         cyl(0.02, 0.024, 1.05, (-0.30, 0.52, -L / 2 + 0.15), mW, seg=4, rot=[0, 0, 16]),
         cyl(0.02, 0.024, 1.05, (0.30, 0.52, L / 2 - 0.15), mW, seg=4, rot=[0, 0, -16]),
         cyl(0.02, 0.024, 1.05, (0.30, 0.52, -L / 2 + 0.15), mW, seg=4, rot=[0, 0, -16]),
         cyl(0.015, 0.015, L - 0.20, (0, 1.02, 0), mW, seg=4, rot=[90, 0, 0]),
         box(W, 0.24, L - 0.26, (0, 0.78, 0), mB)],
        [box(0.62, 1.02, 0.07, (-0.28, 0.51, L / 2 - 0.15), mW),
         box(0.62, 1.02, 0.07, (0.28, 0.51, -L / 2 + 0.15), mW),
         box(W, 0.26, L - 0.30, (0, 0.78, 0), mB)],
    )
    return r


OUT += [
    baby_cot("furniture.bed.cot.baby.a", "Baby Cot (spindle crib)",
             "Reference: wooden baby crib 680x1250x900mm with spindle rails and drop "
             "deck; honey polish. Class detail for the spindle count."),
    palna("furniture.bed.palna.a", "Palna Baby Cradle (cloth)",
          "Reference: the traditional palna — cloth cradle hanging by hooks from a "
          "wooden A-frame stand; block-print fabric basket. Every Indian baby's first "
          "bed and every grandmother's rhythm."),
    palna("furniture.bed.palna.b", "Palna Baby Cradle (wooden tray)",
          "Wooden-tray palna on the same A-stand — the solid variant used for older "
          "babies.", wooden=True),
]
