#!/usr/bin/env python3
"""a6_build_rules.py — generates scripts/pipeline/areas/a6_rules.json for W6.

Emits the district styling rules (priority chain, all ovAbsent so re-runs on
patched data are stable no-ops) + surgical xy overrides for named landmark
buildings. Corner towers are handled separately by a6_corners.py AFTER the
rule pass (they need post-rule floor counts).

Rule semantics used here (07_area_overrides.py):
- rules are evaluated in order per building; EVERY matching rule applies,
  but ovAbsent makes a rule skip buildings that already carry an `ov` mark —
  so with ovAbsent everywhere the chain is first-match-wins and re-runs
  after a successful pass change nothing.
- `p` draws the per-building seeded rng only when all other matchers pass,
  so p-based rule pairs act as deterministic if/else branches.
- role guards [0,1,2,3,5] keep religious (4) and monument (6) records —
  including 06_heroes.py hx/up records — untouched.

Usage: python3 scripts/pipeline/areas/a6_build_rules.py
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "a6_rules.json"))

RES_ROLES = [0, 1, 2, 3, 5]   # guard: never touch religious/monument records

WHITE = {"palette": ["#f0ece2", "#e6e0d2", "#efe8da"], "jitter": 0.05}
PASTEL = {"palette": ["#dca8b0", "#f2e6d2", "#bcd8c0", "#e8cf9e", "#ccbede"],
          "jitter": 0.06}
PINK = {"palette": ["#d9a588", "#cf9b7e", "#e2b49a", "#c58f70"], "jitter": 0.06}
WARM = {"palette": ["#e8dcc4", "#ddd2b8", "#e6cfa8", "#d9c9a8", "#d4b892"],
        "jitter": 0.07}
SIGNBAND = {"palette": ["#1e4d2b", "#5c2020", "#7a3026", "#e8dcc4", "#3a4a5a"],
            "jitter": 0.05}
CREAM = {"palette": ["#e8dcc4", "#dfd0b4", "#e5d2b2"], "jitter": 0.05}

CIVIL_RECT = [-2150, 2250, -1450, 2950]
BP_RECT = [-2900, 1350, -1650, 2250]
WEDGE = [-2050, 2650, 0, 3200]
SPINE = [-2000, 1800, -400, 2650]

RULES = [
    # ---- station quarter: institutional blocks (RTDC hotel, Chaupal, offices)
    {"id": "stn-institutional",
     "match": {"worldRect": [-2400, 2950, -1600, 3180], "minAreaM2": 700,
               "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "plaster_cream", "c": CREAM, "rc": "#7a3a30", "rt": "gravel_flat",
             "f": 3, "hSet": 1080, "r": 3}},

    # ---- Ajmer Rd / Station Rd / MI Rd commercial wedge (frontage rows)
    {"id": "comm-front-3f",
     "_comment": "shopfront ground floors on all arterial frontages <=24 m (14-16 m roads + 2 shop rows deep)",
     "match": {"worldRect": WEDGE, "nearRoad": {"maxM": 24, "classes": [1, 2, 3, 4]},
               "role": RES_ROLES, "p": 0.55, "ovAbsent": True},
     "ops": {"t": "commercial", "g": "shopfront_v2", "c": SIGNBAND, "rc": "#6a5a4a",
             "f": 3, "hSet": 1030, "r": 1}},
    {"id": "comm-front-4f",
     "match": {"worldRect": WEDGE, "nearRoad": {"maxM": 24, "classes": [1, 2, 3, 4]},
               "role": RES_ROLES, "p": 0.73, "ovAbsent": True},
     "ops": {"t": "commercial", "g": "shopfront_v2", "c": SIGNBAND, "rc": "#6a5a4a",
             "f": 4, "hSet": 1380, "r": 1}},
    {"id": "comm-front-tall",
     "match": {"worldRect": WEDGE, "nearRoad": {"maxM": 24, "classes": [1, 2, 3, 4]},
               "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "office_glass", "g": "shopfront_v2",
             "c": {"palette": ["#4a5866", "#3a4a5a", "#5a6874"], "jitter": 0.04},
             "rc": "#5a5a5a", "f": 5, "hSet": 1700, "r": 1}},

    # ---- Ajmer Rd strip core: everything off the frontage rows is still
    #      market fabric (2-3 shop rows deep), not housing
    {"id": "comm-ajmer-core",
     "match": {"worldRect": [-900, 2950, -540, 3200], "role": RES_ROLES,
               "p": 0.6, "ovAbsent": True},
     "ops": {"t": "commercial", "c": SIGNBAND, "rc": "#6a5a4a",
             "f": 3, "hSet": 1030, "r": 1}},
    {"id": "comm-ajmer-core-4f",
     "match": {"worldRect": [-900, 2950, -540, 3200], "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "commercial", "c": SIGNBAND, "rc": "#6a5a4a",
             "f": 4, "hSet": 1380, "r": 1}},

    # ---- Station Rd spine north of the wedge (partial coverage, lower)
    {"id": "comm-spine-north",
     "match": {"worldRect": SPINE, "nearRoad": {"maxM": 18, "classes": [1, 2]},
               "role": RES_ROLES, "p": 0.5, "ovAbsent": True},
     "ops": {"t": "commercial", "g": "shopfront_v2", "c": SIGNBAND, "rc": "#6a5a4a",
             "f": 3, "hSet": 1030, "r": 1}},

    # ---- Civil Lines: the colonial quarter (signature work)
    {"id": "civil-institutional",
     "_comment": "District Court, Collectorate complex — grand cream blocks",
     "match": {"worldRect": CIVIL_RECT, "minAreaM2": 1500, "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "plaster_cream",
             "c": {"palette": ["#ecdfc8", "#e4d3ba"], "jitter": 0.04},
             "rc": "#8a4a3a", "rt": "gravel_flat", "f": 3, "hSet": 1120, "r": 3}},
    {"id": "civil-edge-shop",
     "_comment": "white arcaded shopfronts on the quarter's arterial edges",
     "match": {"worldRect": CIVIL_RECT, "nearRoad": {"maxM": 12, "classes": [1, 2, 4]},
               "role": RES_ROLES, "p": 0.7, "ovAbsent": True},
     "ops": {"t": "weathered_white", "g": "shopfront_v2", "c": WHITE,
             "rc": "#8f8a82", "rt": "gravel_flat", "f": 2, "hSet": 700, "r": 2}},
    {"id": "civil-bungalow",
     "_comment": "detached bungalows, long-ridge gables, white wash",
     "match": {"worldRect": CIVIL_RECT, "minAreaM2": 150, "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "weathered_white", "c": WHITE,
             "rc": {"palette": ["#a87860", "#9c7058"]}, "rt": "pink_plaster",
             "f": 2, "hSet": 700, "rf": 2, "r": 0}},
    {"id": "civil-house-gable",
     "match": {"worldRect": CIVIL_RECT, "role": RES_ROLES, "p": 0.45,
               "ovAbsent": True},
     "ops": {"t": "weathered_white", "c": WHITE, "rc": "#9c7058",
             "rt": "pink_plaster", "f": 2, "hSet": 680, "rf": 2}},
    {"id": "civil-house-flat",
     "match": {"worldRect": CIVIL_RECT, "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "weathered_white", "c": WHITE, "rc": "#8f8a82",
             "rt": "gravel_flat", "f": 2, "hSet": 660}},

    # ---- Bani Park: pastel residential
    {"id": "bani-park-gable",
     "match": {"worldRect": BP_RECT, "role": RES_ROLES, "p": 0.3, "ovAbsent": True},
     "ops": {"t": "plaster_pastel", "c": PASTEL, "rc": "#a87860",
             "rt": "pink_plaster", "f": 2, "hSet": 680, "rf": 2}},
    {"id": "bani-park-flat3",
     "match": {"worldRect": BP_RECT, "role": RES_ROLES, "p": 0.55, "ovAbsent": True},
     "ops": {"t": "plaster_pastel", "c": PASTEL, "rc": "#8f8a82",
             "rt": "gravel_flat", "f": 3, "hSet": 990}},
    {"id": "bani-park-flat2",
     "match": {"worldRect": BP_RECT, "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "plaster_pastel", "c": PASTEL, "rc": "#8f8a82",
             "rt": "gravel_flat", "f": 2, "hSet": 670}},

    # ---- Pareek college / Meera hospital campus (institutional cores only)
    {"id": "pareek-campus",
     "match": {"worldRect": [-1320, 1700, -880, 2100], "minAreaM2": 150,
               "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "plaster_cream",
             "c": {"palette": ["#e6d8be", "#ded0b4"], "jitter": 0.05},
             "rc": "#7a5a40", "rt": "gravel_flat", "f": 3, "hSet": 1050}},

    # ---- St. Andrew's church precinct (colonial relic outside Chandpole)
    {"id": "st-andrews",
     "match": {"worldRect": [-660, 1820, -470, 1970], "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "weathered_white", "c": WHITE, "rc": "#9c7058",
             "rt": "pink_plaster", "f": 2, "hSet": 690, "rf": 2}},

    # ---- Piru Lines railway colony
    {"id": "piru-tin",
     "match": {"worldRect": [-3560, 2060, -3130, 2650], "role": RES_ROLES,
               "p": 0.25, "ovAbsent": True},
     "ops": {"t": "tin_shed", "c": {"palette": ["#b8b0a0", "#a8a49a"], "jitter": 0.05},
             "rc": "#8a6a52", "rt": "tin_rusted", "f": 1, "hSet": 450}},
    {"id": "piru-quarters",
     "match": {"worldRect": [-3560, 2060, -3130, 2650], "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "plaster_cream",
             "c": {"palette": ["#d8cba8", "#cfc29c", "#e0d2ae"], "jitter": 0.05},
             "rc": "#8a6a52", "rt": "tin_rusted", "f": 2, "hSet": 640}},

    # ---- walled-city west edge (fabric continues a3's Pink City)
    {"id": "walled-edge-shop",
     "match": {"worldRect": [-800, 1600, 0, 2900],
               "nearRoad": {"maxM": 12, "classes": [1, 2, 3, 5, 6, 9]},
               "role": RES_ROLES, "p": 0.6, "ovAbsent": True},
     "ops": {"t": "pink_plain", "g": "shopfront_v2", "c": PINK, "rc": "#8a5a44",
             "f": 3, "hSet": 990, "r": 2}},
    {"id": "walled-edge-fabric",
     "match": {"worldRect": [-800, 1600, 0, 2900], "role": RES_ROLES,
               "ovAbsent": True},
     "ops": {"t": "pink_plain", "c": PINK,
             "rc": {"palette": ["#cfa090", "#8a8580"]}, "rt": "pink_plaster",
             "f": 2, "hSet": 680}},

    # ---- big blocks anywhere left (malls, hotels, depots)
    {"id": "big-block",
     "match": {"minAreaM2": 2500, "role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "commercial",
             "c": {"palette": ["#d8d2c4", "#c8c4bc", "#d4c8b4"], "jitter": 0.04},
             "rc": "#6a625a", "rt": "gravel_flat", "f": 4, "hSet": 1380, "r": 1}},

    # ---- base residential fabric (everything else in a6)
    {"id": "base-gable",
     "match": {"role": RES_ROLES, "p": 0.12, "ovAbsent": True},
     "ops": {"t": "plaster_cream", "c": WARM, "rc": "#a87860",
             "rt": "pink_plaster", "f": 2, "hSet": 670, "rf": 2}},
    {"id": "base-flat3",
     "match": {"role": RES_ROLES, "p": 0.45, "ovAbsent": True},
     "ops": {"t": "plaster_cream", "c": WARM, "rc": "#8f8a82",
             "rt": "gravel_flat", "f": 3, "hSet": 990}},
    {"id": "base-flat2",
     "match": {"role": RES_ROLES, "ovAbsent": True},
     "ops": {"t": "plaster_cream", "c": WARM, "rc": "#8f8a82",
             "rt": "gravel_flat", "f": 2, "hSet": 660}},
]

# surgical per-building overrides for named landmarks (xy = world m,
# radius tuned to the footprint so neighbors mostly stay untouched)
OVERRIDES = [
    {"chunk": "c5_16", "xy": [-1878, 2640], "radius": 40,
     "ops": {"t": "plaster_cream", "c": "#ecdfc8", "rc": "#8a4a3a", "f": 3,
             "hSet": 1120, "r": 3, "nm": "District & Sessions Court"}},
    {"chunk": "c7_14", "xy": [-1160, 1779], "radius": 25,
     "ops": {"t": "plaster_cream", "c": "#e6d8be", "rc": "#7a5a40", "f": 3,
             "hSet": 1150, "r": 3, "nm": "SSG Pareek PG College"}},
    {"chunk": "c4_13", "xy": [-2349, 1544], "radius": 28,
     "ops": {"t": "commercial", "c": "#d8d2c4", "rc": "#6a625a", "f": 4,
             "hSet": 1450, "r": 1, "g": "shopfront_v2", "nm": "City Plaza Mall"}},
    {"chunk": "c6_17", "xy": [-1434, 3077], "radius": 18,
     "ops": {"t": "office_glass", "c": "#4a5866", "rc": "#5a5a5a", "f": 7,
             "hSet": 2300, "r": 1, "nm": "Radisson City Center"}},
    {"chunk": "c7_17", "xy": [-984, 2939], "radius": 28,
     "ops": {"t": "commercial", "c": "#e8dcc4", "rc": "#6a5a4a", "f": 5,
             "hSet": 1700, "r": 1, "g": "shopfront_v2", "nm": "Ganpati Tower"}},
    {"chunk": "c5_16", "xy": [-1745, 2764], "radius": 16,
     "ops": {"t": "commercial", "c": "#d8d2c4", "rc": "#6a625a", "f": 4,
             "hSet": 1380, "r": 1, "nm": "Crystal Mall"}},
    {"chunk": "c0_13", "xy": [-3822, 1492], "radius": 20,
     "ops": {"t": "commercial", "c": "#d8d2c4", "rc": "#6a625a", "f": 3,
             "hSet": 1080, "r": 1, "g": "shopfront_v2", "nm": "Ambabari Shopping Complex"}},
    {"chunk": "c0_13", "xy": [-3615, 1468], "radius": 28,
     "ops": {"t": "tin_shed", "c": "#b0a89a", "rc": "#8a6a52", "rt": "tin_rusted",
             "f": 1, "hSet": 520, "r": 5, "nm": "Ambabari Bus Terminal"}},
    {"chunk": "c4_16", "xy": [-2280, 2411], "radius": 10,
     "ops": {"t": "pink_plain", "c": "#d9a588", "rc": "#cfa090", "f": 3,
             "hSet": 1080, "r": 1, "nm": "Umaid Mahal"}},
    {"chunk": "c3_16", "xy": [-2522, 2540], "radius": 12,
     "ops": {"t": "plaster_cream", "c": "#ecdfc8", "rc": "#8a4a3a", "f": 3,
             "hSet": 1050, "r": 1, "nm": "Krishna Palace Hotel"}},
    {"chunk": "c1_13", "xy": [-3220, 1508], "radius": 12,
     "ops": {"t": "red_sandstone", "c": "#c8846a", "rc": "#b8836a", "f": 2,
             "hSet": 720, "r": 4, "ch": 2, "rt": "sandstone_slab",
             "nm": "Pracheen Mahadev Mandir"}},
    {"chunk": "c2_13", "xy": [-2832, 1339], "radius": 12,
     "ops": {"t": "plaster_cream", "c": "#e8dcc4", "rc": "#7a3a30", "f": 2,
             "hSet": 750, "r": 3, "nm": "Panipech Police Station"}},
    {"chunk": "c3_16", "xy": [-2532, 2476], "radius": 12,
     "ops": {"t": "plaster_cream", "c": "#e6d8be", "rc": "#7a5a40", "f": 3,
             "hSet": 1080, "r": 3, "nm": "The Daffodil Public School"}},
    {"chunk": "c8_14", "xy": [-548, 1883], "radius": 15,
     "ops": {"t": "weathered_white", "c": "#f0ece2", "rc": "#9c7058",
             "rt": "pink_plaster", "f": 1, "hSet": 520, "rf": 2, "r": 4,
             "nm": "St. Andrew's Church"}},
]


def main():
    doc = {
        "v": 1,
        "area": "a6",
        "_comment": ("W6 district styling. Generated by a6_build_rules.py — "
                     "edit that script, not this file. Priority chain: every "
                     "rule is ovAbsent (first match wins; re-runs are no-ops). "
                     "Apply AFTER scripts/pipeline/areas/a6_station.py."),
        "rules": RULES,
        "overrides": OVERRIDES,
        "suppress": [],
    }
    with open(OUT, "w") as fh:
        json.dump(doc, fh, indent=1)
    print(f"wrote {OUT} with {len(RULES)} rules, {len(OVERRIDES)} overrides")


if __name__ == "__main__":
    main()
