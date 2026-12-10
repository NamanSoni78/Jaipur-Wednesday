#!/usr/bin/env python3
"""a10_gen_rules.py — generates scripts/pipeline/areas/a10_rules.json.

W10's anti-repetition rule set for area a10 (Southeast Dense Core), the
densest area in the world (13,607 buildings, all role 0). Design (see
fleet/reports/w10-analysis.md §5):

  L1 HEIGHT CELLS   120x140 m grid, 200 cells, per-cell constant floors for
                    block coherence + cross-cell skyline variety. West pocket
                    (a3/a7 border) f 2-3; modern core f 4-8. hSet = f*320 +
                    20-60 cm so per-floor wall strips stay legal
                    (f * 3.2 <= hM, chunkWorker strips never rise past the
                    roof). Small footprints (<60 m2) capped at f3.
  L2 PERSONA CASCADE one exclusive ovAbsent p-cascade per building assigning
                    a full appearance package (t/rt/c/rc) - 12 packages,
                    no pink_jharokha anywhere, colors from modern Jaipur
                    middle-class apartment palettes, jitter >= 0.06.
  L3 MARKET LAYER   nearRoad <= 12 m on class <= 6: ~75% get shopfront
                    ground floors (g), tall front slabs lean commercial,
                    bazaar arteries get warm sign-band palettes, the c15_16
                    institutional rect gets cool ones.
  L4 INSTITUTIONAL  footprint >= 900 m2: f3 plain campus buildings.
  L5 CORNER ACCENTS nearRoad <= 5 m, p 0.18: one-floor-up entrance/corner
                    towers, zone-capped, never above f8.
  O  OVERRIDES      three sacred anchors (temple + 2 masjids) upgraded by
                    world coordinates + compound walls + gates, marked
                    up=1 (protected), nm names assigned.
  S  SUPPRESS       11-14 m clutter cleanup at the anchors (up/hx exempt).

Rules are generated DETERMINISTICALLY (fixed seeds) - re-running this
script reproduces the same a10_rules.json byte-for-byte. The rules file is
the deliverable; apply with:
  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a10_rules.json

NOTE (idempotency): re-applying rules on ALREADY-overridden chunks is NOT
byte-identical (forced tiles shift the seeded rng draw sequence) - always
revert chunk files to main first:
  git checkout origin/main -- public/world/chunks/
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "a10_rules.json")

# ----------------------------------------------------------------------------
# area geometry
# ----------------------------------------------------------------------------
X0, X1 = 1600.0, 2800.0          # area west/east (world m)
Z0, Z1 = 1200.0, 4000.0         # area north/south
CELL_W, CELL_H = 120.0, 140.0   # height-cell size -> 10 x 20 = 200 cells
POCKET_X = 1960.0                # west band adjacent to a3/a7 (X < 1960)
SOUTH_Z = 3640.0                # south-edge transition band (Z > 3640)

RULES = []
BUMPS = []      # pass 2: in-cell floor bumps (needs its own pass:
                # exclusivity via p-gate is impossible after pass-1 rules set ov)
OVERRIDES = []
SUPPRESS = []


def zone_of(cx, cz):
    """Height zone base floors for the cell containing (cx, cz)."""
    if cx < POCKET_X:
        return ("pocket", 2.6, 3)          # west pocket f 2-3 (a3/a7 border)
    if cz > SOUTH_Z:
        return ("south", 3.0, 4)           # south edge transition f 2-4
    if cz < 2000:
        return ("S2", 6.5, 8) if cx >= 2400 else ("S1", 5.0, 6)
    if cz < 2800:
        return ("S4", 5.5, 7) if cx >= 2400 else ("S3", 5.0, 6)
    return ("S6", 4.5, 6) if cx >= 2400 else ("S5", 4.0, 5)


def cell_floors(zone, base, cap, ci, cj):
    """Deterministic per-cell floor value: base +- 1, clamped to legal range.

    Uses a cheap integer hash of the cell indices - stable across runs,
    varied across cells.
    """
    h = (ci * 73856093) ^ (cj * 19349663)
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    jit = ((h >> 8) % 3) - 1                 # -1 / 0 / +1
    f = int(base + 0.5) + jit              # floor(base+.5): 6.5->7 not 6
    return max(2, min(cap, f))


def hset_cm(f, ci, cj):
    """hSet = f*320 + 20..60 cm parapet slack (keeps last strip <= 3.8 m).
    Capped at 2600 cm so the f8 skyline stays honest (hM <= 26 m)."""
    h = (ci * 83492791) ^ (cj * 2971215073)
    slack = 20 + ((h >> 4) % 41)             # 20..60
    return min(f * 320 + slack, 2600)


# ----------------------------------------------------------------------------
# L1 - persona cascade (MUST run first: ovAbsent exclusivity is one-shot per
#    building - any earlier rule that applies would set ov and block the
#    whole cascade. Height/market rules run AFTER and may overwrite freely.)
# ----------------------------------------------------------------------------
# weights are TARGET SHARES over all matched buildings; the cascade converts
# them to conditional p values (p_k = w_k / (1 - sum(previous w))).
# NOTE: NO height-gated personas here - personas run before height cells, so
# tall-building tile upgrades (glass/commercial) are a separate post-height
# layer (L3) that reads the NEW heights.
PERSONAS = [
    # id, tile, roof tile, wall palette, jitter, roof color, target share
    ("p-mint",      "plaster_pastel",  "gravel_flat",
     ["#cfd8c0", "#c8d4b8", "#dce5cc", "#b8cfa8", "#d4dcc4"], 0.09,
     "#8a8580", 0.16),
    ("p-sky",       "plaster_pastel",  "pink_plaster",
     ["#c4d4dc", "#b8ccd8", "#d0dde4", "#a8c0cc", "#ccdce2"], 0.09,
     "#cfa090", 0.09),
    ("p-cream",     "plaster_cream",   "gravel_flat",
     ["#e8dcac", "#ded098", "#e6d8b4", "#d8ca90", "#e2d4a0"], 0.09,
     "#8a8580", 0.15),
    ("p-cream-pink","plaster_cream",   "pink_plaster",
     ["#e6d3a8", "#dcc294", "#e8dab2", "#d6c088"], 0.09,
     "#cfa090", 0.09),
    ("p-white",     "weathered_white", "gravel_flat",
     ["#e2ded2", "#d8d4c6", "#eae6da", "#d0ccc0", "#ded8ca"], 0.09,
     "#8a8580", 0.09),
    ("p-white-tin", "weathered_white", "tin_rusted",
     ["#d8d4c4", "#ccc8b8", "#e0dccd", "#d2cebe"], 0.09,
     "#a08870", 0.08),
    ("p-ochre",     "ochre_residential", "gravel_flat",
     ["#d8b888", "#c8a068", "#d4ac7c", "#cc9a60"], 0.09,
     "#8a8580", 0.07),
    ("p-ochre-tin", "ochre_residential", "tin_rusted",
     ["#d4a878", "#c09858", "#cca868"], 0.09,
     "#a08870", 0.07),
    ("p-pink-jaipur","pink_plain_v2",  "pink_plaster",
     ["#d9a588", "#cf9b7e", "#e2b49a", "#c58f70", "#d4a373"], 0.09,
     "#cfa090", 0.10),
    # catch-all remainder: plaster_cream family (kills residual pink jharokha)
    ("p-cream-rest","plaster_cream",   "gravel_flat",
     ["#ddd2b0", "#d4c89e", "#e4dab8"], 0.09,
     "#8a8580", 0.10),
]

for pid, tile, roof, pal, jit, rc, share in PERSONAS:
    RULES.append({
        "id": pid,
        "_c": f"persona {tile}/{roof} share~{share}",
        "match": {"ovAbsent": True},
        "ops": {
            "t": tile,
            "rt": roof,
            "c": {"palette": pal, "jitter": jit},
            "rc": rc,
        },
    })

# NOTE: the p-values of the cascade are computed AFTER this loop (below) -
# personas must run in the order listed, so the file order defines the
# partition. p-cream-rest gets no p (catch-all remainder).

# ----------------------------------------------------------------------------
# L2 - height cells (run AFTER personas; cells are worldRect-disjoint so
#    no p-gates are needed - one rule per cell, small-footprint variant second)
# ----------------------------------------------------------------------------
for ci in range(10):
    for cj in range(20):
        cx0 = X0 + ci * CELL_W
        cz0 = Z0 + cj * CELL_H
        cx1 = cx0 + CELL_W
        cz1 = cz0 + CELL_H
        zone, base, cap = zone_of((cx0 + cx1) / 2, (cz0 + cz1) / 2)
        f = cell_floors(zone, base, cap, ci, cj)
        hs = hset_cm(f, ci, cj)
        rect = [cx0, cz0, cx1, cz1]
        RULES.append({
            "id": f"h-{zone}-{ci:02d}{cj:02d}",
            "_c": f"cell floors={f}",
            "match": {"worldRect": rect},
            "ops": {"f": f, "hSet": hs},
        })
        f_small = min(f, 3)
        RULES.append({
            "id": f"hs-{zone}-{ci:02d}{cj:02d}",
            "_c": "tiny footprints (<60 m2) capped f<=3",
            "match": {"worldRect": rect, "maxAreaM2": 60},
            "ops": {"f": f_small, "hSet": hset_cm(f_small, ci + 100, cj)},
        })
        f_mid = min(f, 4)
        RULES.append({
            "id": f"hm-{zone}-{ci:02d}{cj:02d}",
            "_c": "narrow infill (45-60 m2) capped f<=4 - builder-floor slabs",
            "match": {"worldRect": rect, "minAreaM2": 45, "maxAreaM2": 60},
            "ops": {"f": f_mid, "hSet": hset_cm(f_mid, ci + 200, cj)},
        })
        f_hi = min(f + 1, cap, 8)
        if f_hi > f:
            BUMPS.append({
                "id": f"hb-{zone}-{ci:02d}{cj:02d}",
                "_c": "in-block floor bump +1 (p .45 of >=60 m2 buildings)",
                "match": {"worldRect": rect, "minAreaM2": 60, "p": 0.45},
                "ops": {"f": f_hi, "hSet": hset_cm(f_hi, ci + 300, cj)},
            })

# ----------------------------------------------------------------------------
# PASS-2 RULES - read NEW heights (frozen-matcher limitation: 07_area_overrides
# captures hM ONCE per building BEFORE the rule loop, so minH gates can only
# see heights set by an EARLIER 07 invocation. These rules live in a10_rules_pass2.json
# and run after a10_rules.json.)
# ----------------------------------------------------------------------------
PASS2 = [
    {
        "id": "tall-glass",
        "_c": "h>=17 m slabs: p .30 -> glass curtain wall (interior towers)",
        "match": {"minH": 17.0, "p": 0.30},
        "ops": {"t": "office_glass", "rt": "gravel_flat", "rc": "#9aa4ac",
                "c": {"palette": ["#b8c0c8", "#a8b4bc", "#c0c8cc"], "jitter": 0.07}},
    },
    {
        "id": "tall-commercial",
        "_c": "h 11-17 m mixed-use: p .30 -> commercial upper floors",
        "match": {"minH": 11.0, "p": 0.30},
        "ops": {"t": "commercial", "rt": "gravel_flat", "rc": "#8e8e8a",
                "c": {"palette": ["#c8c8c4", "#bcc4c8", "#c4c8c8", "#d0ccc4"], "jitter": 0.07}},
    },
    {
        "id": "mkt-slab-front",
        "_c": "tall front slabs lean commercial (balconied slabs over shops)",
        "match": {"nearRoad": {"maxM": 13, "classes": [3, 4, 5, 6]},
                  "minH": 15.0, "maxAreaM2": 700},
        "ops": {"t": "commercial", "rt": "gravel_flat", "rc": "#8e8e8a"},
    },
    {
        "id": "mkt-slab-front-artery",
        "_c": "tall artery-front slabs (class 1-2, 16 m front band)",
        "match": {"nearRoad": {"maxM": 16, "classes": [1, 2]},
                  "minH": 15.0, "maxAreaM2": 700},
        "ops": {"t": "commercial", "rt": "gravel_flat", "rc": "#8e8e8a"},
    },
    {
        "id": "mkt-slab-glass",
        "_c": "street-front towers h>=18: p .55 glass curtain wall over the arcade",
        "match": {"nearRoad": {"maxM": 13, "classes": [3, 4, 5, 6]},
                  "minH": 18.0, "maxAreaM2": 700, "p": 0.55},
        "ops": {"t": "office_glass", "rt": "gravel_flat", "rc": "#9aa4ac"},
    },
    {
        "id": "mkt-slab-glass-artery",
        "_c": "artery-front towers h>=18: p .55 glass over the arcade (16 m band)",
        "match": {"nearRoad": {"maxM": 16, "classes": [1, 2]},
                  "minH": 18.0, "maxAreaM2": 700, "p": 0.55},
        "ops": {"t": "office_glass", "rt": "gravel_flat", "rc": "#9aa4ac"},
    },
]

# ----------------------------------------------------------------------------
# L4 - market layer (street-level living layer) - pass 1 (frozen-value safe:
# only nearRoad/area matchers, no height gates)
# ----------------------------------------------------------------------------
MKT_CLASSES = [1, 2, 3, 4, 5, 6]
ARTERY_CLASSES = [1, 2, 4]

RULES.append({
    "id": "mkt-shopfront",
    "_c": "lane ground floors (class 3-6): p .62 plain shutter shops",
    "match": {"nearRoad": {"maxM": 12, "classes": [3, 4, 5, 6]},
              "maxAreaM2": 700, "p": 0.62},
    "ops": {"g": "shopfront"},
})
RULES.append({
    "id": "mkt-shopfront-artery",
    "_c": ("artery ground floors (class 1-2, wider roads push the front row "
           "to 12-16 m centroid): p .62 plain shutter shops"),
    "match": {"nearRoad": {"maxM": 16, "classes": [1, 2]},
              "maxAreaM2": 700, "p": 0.62},
    "ops": {"g": "shopfront"},
})
RULES.append({
    "id": "mkt-shopfront-v2",
    "_c": ("second pass p .34 over ALL lane front -> arcade v2; double-hit "
           "keeps v2. Net ~55% plain / 45% arcade, ~75% total shops"),
    "match": {"nearRoad": {"maxM": 12, "classes": [3, 4, 5, 6]},
              "maxAreaM2": 700, "p": 0.34},
    "ops": {"g": "shopfront_v2"},
})
RULES.append({
    "id": "mkt-shopfront-v2-artery",
    "_c": "second pass p .34 over ALL artery front -> arcade v2",
    "match": {"nearRoad": {"maxM": 16, "classes": [1, 2]},
              "maxAreaM2": 700, "p": 0.34},
    "ops": {"g": "shopfront_v2"},
})
RULES.append({
    "id": "mkt-bazaar-warm",
    "_c": "bazaar artery fronts (16 m band): warm sign-band identity palette",
    "match": {"nearRoad": {"maxM": 16, "classes": ARTERY_CLASSES},
              "maxAreaM2": 700},
    "ops": {"c": {"palette": ["#e8c890", "#dca86a", "#d4956c", "#c8875a",
                              "#e0b080", "#e2c49a"],
                  "jitter": 0.08}},
})
RULES.append({
    "id": "mkt-institutional-cool",
    "_c": "c15_16 campus district frontage: cool identity palette",
    "match": {"nearRoad": {"maxM": 16, "classes": ARTERY_CLASSES},
              "maxAreaM2": 700,
              "worldRect": [2000, 2400, 2400, 2800]},
    "ops": {"c": {"palette": ["#d8d8cc", "#ccd4d4", "#c8d0d4", "#d4d8d8"],
                  "jitter": 0.07}},
})

# ----------------------------------------------------------------------------
# L5 - institutional compounds (schools/colleges/hospitals)
# ----------------------------------------------------------------------------
RULES.append({
    "id": "inst-campus-white",
    "_c": "big compounds: low f3 weathered campuses (p .55)",
    "match": {"minAreaM2": 900, "p": 0.55},
    "ops": {"t": "weathered_white", "f": 3, "hSet": 1040, "rt": "gravel_flat",
            "rc": "#96968e",
            "c": {"palette": ["#ded9cc", "#d8d4c8", "#e4e0d4", "#d0ccc0"],
                  "jitter": 0.07}},
})
RULES.append({
    "id": "inst-campus-commercial",
    "_c": "rest of big compounds: f3 commercial blocks",
    "match": {"minAreaM2": 900},
    "ops": {"t": "commercial", "f": 3, "hSet": 1040, "rt": "gravel_flat",
            "rc": "#9a9a94",
            "c": {"palette": ["#ccd0d0", "#c8ccc8", "#d4d8d0"], "jitter": 0.07}},
})

# ----------------------------------------------------------------------------
# L6 - corner accents (one floor up at street corners/entrances)
# ----------------------------------------------------------------------------
CORNERS = [
    ("corner-pocket", [1600, 1200, 1960, 4000], 3),
    ("corner-S1",     [1960, 1200, 2400, 2000], 6),
    ("corner-S2",     [2400, 1200, 2800, 2000], 8),
    ("corner-S3",     [1960, 2000, 2400, 2800], 6),
    ("corner-S4",     [2400, 2800 - 800, 2800, 2800], 7),
    ("corner-S5",     [1960, 2800, 2400, 3640], 5),
    ("corner-S6",     [2400, 2800, 2800, 3640], 6),
]
for cid_, rect, f in CORNERS:
    RULES.append({
        "id": cid_,
        "_c": f"corner/entrance accent f{f}",
        "match": {"worldRect": rect,
                  "nearRoad": {"maxM": 8, "classes": MKT_CLASSES},
                  "minAreaM2": 50, "maxAreaM2": 700, "p": 0.12},
        "ops": {"f": f, "hSet": hset_cm(f, int(rect[0]), int(rect[1]))},
    })

# ----------------------------------------------------------------------------
# O - sacred anchor overrides (coordinate-targeted, ordered: walls/gates first,
#     main sanctum LAST so the sanctum ops win any overlap)
# ----------------------------------------------------------------------------
# Kali Mata Mandir (1621.1, 2471.6) c14_16 — west pocket temple precinct.
OVERRIDES += [
    {"chunk": "c14_16", "xy": [1611.0, 2491.0], "radius": 6,
     "ops": {"t": "pink_plain_v2", "hSet": 250, "f": 1, "cr": 1, "r": 4,
             "c": "#d9a588", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Kali Mata Mandir Wall"}}},
    {"chunk": "c14_16", "xy": [1611.0, 2452.0], "radius": 6,
     "ops": {"t": "pink_plain_v2", "hSet": 250, "f": 1, "cr": 1, "r": 4,
             "c": "#d9a588", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Kali Mata Mandir Wall"}}},
    {"chunk": "c14_16", "xy": [1606.0, 2463.0], "radius": 8,
     "ops": {"t": "pink_plain_v2", "hSet": 250, "f": 1, "cr": 1, "r": 4,
             "c": "#d4a373", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Kali Mata Mandir Wall"}}},
    {"chunk": "c14_16", "xy": [1625.0, 2494.0], "radius": 5,
     "ops": {"t": "red_sandstone", "hSet": 250, "f": 1, "cr": 1, "r": 4,
             "c": "#c8846a", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Kali Mata Mandir Wall"}}},
    {"chunk": "c14_16", "xy": [1621.1, 2471.6], "radius": 13,
     "ops": {"t": "red_sandstone", "ch": 3, "r": 4, "f": 4, "hSet": 1150,
             "c": "#c8846a", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Shri Kali Mata Mandir"}}},
]
SUPPRESS.append({"xy": [1621.1, 2471.6], "radius": 14,
                 "_c": "clean the temple courtyard radius (keepers up=1)"})

# Behlol Khan Masjid (2286.2, 2023.7) c15_15 — white masjid + minaret.
OVERRIDES += [
    {"chunk": "c15_15", "xy": [2292.0, 2022.0], "radius": 5,
     "ops": {"t": "weathered_white", "hSet": 1150, "f": 3, "cr": 1, "r": 4,
             "c": "#eae2d2", "rc": "#8a8580",
             "mark": {"up": 1, "nm": "Behlol Khan Masjid Minaret"}}}
    ,
    {"chunk": "c15_15", "xy": [2286.2, 2023.7], "radius": 6,
     "ops": {"t": "weathered_white", "ch": 1, "r": 4, "f": 3, "hSet": 950,
             "c": "#ece5d8", "rc": "#8a8580",
             "mark": {"up": 1, "nm": "Behlol Khan Masjid"}}},
]
SUPPRESS.append({"xy": [2286.2, 2023.7], "radius": 9,
                 "_c": "clean masjid courtyard"})

# Gulzar Masjid (2530.7, 1870.8) c16_14 — dense old-quarter lane masjid.
OVERRIDES += [
    {"chunk": "c16_14", "xy": [2529.0, 1884.0], "radius": 5,
     "ops": {"t": "pink_plain_v2", "hSet": 250, "f": 1, "cr": 1, "r": 4,
             "c": "#cf9b7e", "rc": "#b8836a",
             "mark": {"up": 1, "nm": "Gulzar Masjid Wall"}}}
    ,
    {"chunk": "c16_14", "xy": [2530.7, 1870.8], "radius": 6,
     "ops": {"t": "weathered_white", "ch": 1, "r": 4, "f": 2, "hSet": 660,
             "c": "#eae2d2", "rc": "#8a8580",
             "mark": {"up": 1, "nm": "Gulzar Masjid"}}},
]
SUPPRESS.append({"xy": [2530.7, 1870.8], "radius": 11,
                 "_c": "clear the masjid lane clutter (keepers up=1)"})

# ----------------------------------------------------------------------------
# cascade p-value computation (must happen after PERSONAS list is fixed)
# ----------------------------------------------------------------------------
# fill p for the gated personas so realized shares match targets;
# p-cream-rest stays un-gated (catch-all of the remaining ~10%).
cum_prev = 0.0
persona_rules = [r for r in RULES if r["id"].startswith("p-")]
for r, (_pid, _t, _rt, _pal, _j, _rc, share) in zip(persona_rules, PERSONAS):
    if r["id"] == "p-cream-rest":
        break
    reach = 1.0 - cum_prev
    r["match"]["p"] = round(min(1.0, share / reach), 4)
    cum_prev += share

# ----------------------------------------------------------------------------
# emit — FOUR application passes (order matters, see header + report):
#   pass 1  a10_rules.json        personas + height cells + market + inst + corners
#   pass 2  a10_rules_pass2.json  in-cell floor bumps (height variety WITHIN a
#                                 block; p-gate exclusivity needs its own pass)
#   pass 3  a10_rules_pass3.json  new-height tile upgrades (minH gates need the
#                                 FINAL heights; 07 freezes hM per invocation)
#   pass 4  a10_rules_pass4.json  sacred-anchor overrides + suppress LAST so
#                                 pass-3 tall rules cannot overwrite the anchors
# ----------------------------------------------------------------------------
COMMENT = ("W10 Southeast Dense Core anti-repetition rule set. GENERATED by "
           "scripts/pipeline/areas/a10_gen_rules.py - edit the generator, not "
           "this file. Apply in order (revert chunks to main first for "
           "byte-identical re-runs):\n"
           "  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a10_rules.json\n"
           "  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a10_rules_pass2.json\n"
           "  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a10_rules_pass3.json\n"
           "  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a10_rules_pass4.json\n"
           "  python3 scripts/pipeline/areas/a10_props.py")

doc1 = {"v": 1, "area": "a10", "_comment": COMMENT,
        "rules": RULES, "overrides": [], "suppress": []}
doc2 = {"v": 1, "area": "a10", "_comment": COMMENT,
        "rules": BUMPS, "overrides": [], "suppress": []}
doc3 = {"v": 1, "area": "a10", "_comment": COMMENT,
        "rules": PASS2, "overrides": [], "suppress": []}
doc4 = {"v": 1, "area": "a10", "_comment": COMMENT,
        "rules": [], "overrides": OVERRIDES, "suppress": SUPPRESS}

OUT2 = os.path.join(HERE, "a10_rules_pass2.json")
OUT3 = os.path.join(HERE, "a10_rules_pass3.json")
OUT4 = os.path.join(HERE, "a10_rules_pass4.json")
for path, doc in ((OUT, doc1), (OUT2, doc2), (OUT3, doc3), (OUT4, doc4)):
    with open(path, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    print(f"wrote {path}: rules={len(doc['rules'])} "
          f"overrides={len(doc['overrides'])} suppress={len(doc['suppress'])}")
