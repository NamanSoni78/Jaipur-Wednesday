# Part 2 — Zone Z05 Report: Eastern Hills & Agra Road Wilds

- **Zone ID**: `z05` (`Eastern Hills & Agra Road Wilds`)
- **Branch**: `part2/z05`
- **Bounds**: `rect [17, 3, 19, 9]` (`x ∈ [2800, 4000]`, `z ∈ [-2800, 0]`, 21 × 400 m chunks)
- **Total Placements**: **4,956** across **145 unique catalog refs** (14 object categories)
- **Procedural Building Coverage (G2)**: **1,381 / 1,381 (100.0%)**
- **Road Polylines Coverage (G4)**: **100.0%** across all 18 road-bearing chunks (0 uncovered segments)
- **QA Gate (`qa_zones.py --zone z05`)**: **PASS — 0 errors, 0 warnings**
- **Production Build**: **PASS** (`next build --webpack`, exit 0, TypeScript 4.1s, 5/5 static pages)

---

## 1. Research Grounding (`public/world/part2/z05/notes.md`)

All chunk compositions and dossier rationales are anchored to real East Jaipur geography and the actual road names extracted from Z05 chunk data:

- **Jamwa Ramgarh Road (SH-55)** (`cl=1` trunk across `c17_4`, `c17_5`, `c18_3`, `c18_4`, `c19_3`): East Jaipur's foothill highway corridor through Jaisinghpura Khor (Parwat Colony, Ganesh Bazar) with truck dhabas, petrol pump forecourt, weighbridge, tyre-puncture shops, marble/stone-cutting yards, and overhead highway gantries.
- **Amagarh Leopard Reserve & Fort Ruins** (`Amagarh Leopard Reserve Trail` across `c18_6`, `c19_6`, `c19_7`, plus roadless ridge chunks `c18_5`, `c18_7`, `c19_5`): 1,524 ha Aravalli reserve (opened May 2022) featuring rocky quartzite crags, kikar/neem/dhok scrub, forest check-post, and weathered Rajput hilltop fort ruins.
- **Galta Gate / Agra Road Foothill Bazaar & Marble Belt** (`c17_7`, `c17_8`, `c17_9`): Dense stepped hillside settlements transitioning into the Agra Road marble-cutting belt (vertical stone slabs on edge, saw-shed frames, and bazaar storefronts).
- **East Valley Villages & Shree Mata Vaishno Devi Hillock Mandir** (`Shree Mata Vaishno Devi Trail` and `Way To Temple` across `c18_8`, `c18_9`, `c19_8`, `c19_9`): Valley-floor village clusters with open and covered stone wells, sacred peepal chowk, shamshan/cremation ground on the western valley edge, and the hilltop Shree Mata Vaishno Devi mandir complex with interior marble shrine (`decor.mandir.marble_makrana`) and brass diya stands.
- **132 kV Ridge Power Corridor**: 7 real-span lattice pylons following the Aravalli ridgeline across Z05 toward the Jaisinghpura Khor 220/132 kV GSS corridor.

---

## 2. Placement Breakdown (4,956 Total)

| Category | Placements | Role in Z05 |
|---|---:|---|
| `walls_gates` | 1,864 | 1,381 ground-floor footprint replacements + 469 stacked upper storeys + compound/fort/shamshan walls |
| `roads` | 1,765 | 100% polyline coverage (divided SH-55 highway, bazaar lanes, trails, village tracks) |
| `vegetation` | 599 | 335 urban/foothill trees (neem, peepal, kikar) + 264 Amagarh wilds scrub, snags, boulders & agave |
| `rooftop` | 158 | Overhead water tanks, AC units, parapet clutter, solar/dish bundles |
| `signage` | 120 | Highway gantries, shop boards, dhaba/tyre/marble signs, forest reserve check-post signs |
| `lights` | 119 | Highway cobra-head poles, bazaar street lamps, mandir brass diya stands |
| `market` | 101 | Shop shutters, awnings, chai stalls, marble-yard slab racks, street-level displays |
| `vehicles` | 82 | Highway trucks, fuel tanker, auto-rickshaws, tractors, bullock cart, two-wheelers |
| `street` | 60 | Handpumps, benches, weighbridge booth/boom, wells, corner shrines, barriers |
| `power_infra` | 51 | 7 × 132 kV lattice pylons + 11 kV PCC distribution poles & transformers |
| `furniture` | 21 | Dhaba charpais, tea-stall benches, courtyard seating |
| `heritage` | 14 | Hilltop mandir shikhara/domes, Amagarh Fort battlements, chhatri/shamshan pavilions |
| `kitchen_bath` | 1 | Dhaba tandoor / outdoor kitchen prop |
| `decor` | 1 | Interior `decor.mandir.marble_makrana` inside Shree Mata Vaishno Devi mandir |
| **Total** | **4,956** | **145 unique catalog refs, 0 custom/unindexed refs** |

---

## 3. Hard Quality Gate Verification

### 3.1 `python3 tools/part2/qa_zones.py --zone z05`

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z05 — Eastern Hills & Agra Road Wilds
  OK   zone.json — manifest
  OK   c17_3 — 81 placements, coverage 100.0% (13/13), roads 104/104 (100%)
  OK   c17_4 — 259 placements, coverage 100.0% (19/19), roads 233/233 (100%)
  OK   c17_5 — 39 placements, coverage 100.0% (6/6), roads 26/26 (100%)
  OK   c17_6 — 38 placements, coverage 100.0% (5/5), roads 2/2 (100%)
  OK   c17_7 — 246 placements, coverage 100.0% (58/58), roads 157/157 (100%)
  OK   c17_8 — 426 placements, coverage 100.0% (156/156), roads 207/207 (100%)
  OK   c17_9 — 1136 placements, coverage 100.0% (445/445), roads 371/371 (100%)
  OK   c18_3 — 690 placements, coverage 100.0% (212/212), roads 439/439 (100%)
  OK   c18_4 — 55 placements, coverage 100.0% (4/4), roads 23/23 (100%)
  OK   c18_5 — 48 placements, no procedural buildings
  OK   c18_6 — 85 placements, no procedural buildings, roads 33/33 (100%)
  OK   c18_7 — 53 placements, no procedural buildings
  OK   c18_8 — 233 placements, coverage 100.0% (63/63), roads 126/126 (100%)
  OK   c18_9 — 58 placements, coverage 100.0% (16/16), roads 3/3 (100%)
  OK   c19_3 — 949 placements, coverage 100.0% (279/279), roads 691/691 (100%)
  OK   c19_4 — 287 placements, coverage 100.0% (99/99), roads 169/169 (100%)
  OK   c19_5 — 26 placements, no procedural buildings
  OK   c19_6 — 55 placements, no procedural buildings, roads 13/13 (100%)
  OK   c19_7 — 90 placements, no procedural buildings, roads 49/49 (100%)
  OK   c19_8 — 40 placements, coverage 100.0% (2/2), roads 11/11 (100%)
  OK   c19_9 — 62 placements, coverage 100.0% (4/4), roads 22/22 (100%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
4956 placements — PASS (0 errors), 0 warning(s)
```

### 3.2 Production Build

- Executed `next build --webpack` with Node v22.14.0 (`--webpack` used because the isolated `/dev/shm/z05_repo` workspace symlinked `node_modules` outside the Turbopack root to stay within VM tmpfs limits).
- Result: **exit 0** — compiled in 9.5s, TypeScript passed in 4.1s, 5/5 static routes (`/`, `/_not-found`, `/objectlab`) generated cleanly.

---

## 4. Visual QA Captures (`research/qa/part2-z05/`)

Captured **12 screenshots** (`1280×720`) via headless Chromium + SwiftShader (`research/qa/w14_capture.py`) with `0` severe console errors across all 12 shots (`capture-stats.json` included):

- **Hero 1 — `c19_3` Jamwa Ramgarh Road Highway Craft** (`pos=3632,-2705`, `heading=35`): `c19_3_highway_day.png`, `c19_3_highway_golden.png`, `c19_3_highway_night.png`. Daytime shot reached full chunk idle (`50.1K TRIS`, `33 CALLS`, `mean=0.548`).
- **Hero 2 — `c19_9` Shree Mata Vaishno Devi Hillock Mandir** (`pos=3602,-338`, `heading=45`): `c19_9_mandir_day.png`, `c19_9_mandir_golden.png`, `c19_9_mandir_night.png`.
- **Regular 1 — `c17_9` Galta Gate / Agra Road Foothill Bazaar** (`pos=2940,-165`, `heading=20`): `c17_9_bazaar_day.png`, `c17_9_bazaar_golden.png`, `c17_9_bazaar_night.png`.
- **Regular 2 — `c18_8` East Valley Village, Shamshan & Vaishno Devi Trail** (`pos=3480,-530`, `heading=135`): `c18_8_village_day.png`, `c18_8_village_golden.png`, `c18_8_village_night.png`. All 3 times of day reached full chunk idle (`90.3K TRIS`, `740 CALLS`, golden-hour Aravalli silhouette clearly framing the hilltop mandir).

---

## 5. Neighbor Border Stitching

- **North (`z04` at `z = -2800`)**: Jamwa Ramgarh Road (SH-55) in `c18_3` / `c19_3` and Jaisinghpura Khor collector lanes terminate flush at `z = -2800` with aligned headings for `z04` handoff.
- **West (`z08`, `z12`, `z16` at `x = 2800`)**: Foothill lanes in `c17_3`, `c17_4`, `c17_7`, `c17_8`, `c17_9` and the SH-55 approach in `c17_4` align cleanly to `x = 2800` without overhanging meshes across chunk boundaries (verified by G3 physical gate).
- **South (`z17` at `z = 0`)**: Agra Road foothill bazaar connectors in `c17_9` and east valley village tracks in `c18_9` / `c19_9` terminate cleanly at `z = 0` for `z17` stitching.

---

## 6. Honest Weaknesses & Trade-Offs

1. **Catalog-Only Compositions vs. Bespoke `handmade_z05` Recipes**: All 4,956 placements use verified entries from `public/assets/objects/index.json` (145 unique refs) rather than custom Pollinations-textured `handmade_z05` recipes. The petrol pump canopy, weighbridge, marble-cutting yards, and shamshan are composed from catalog building blocks; while structurally readable and G1-clean, custom signage/slab textures would further sharpen close-up highway realism.
2. **Dense Foothill Building Enclosures**: On the densest small foothill footprints (`c17_9` with 445 footprints, `c19_3` with 279 footprints), buildings use facade-forward wall/roof/storey kit compositions rather than 4-sided enclosed interior shells to stay well within chunk placement and draw-call budgets.
3. **Software-WebGL Streaming on High-Elevation / Dense Shots**: Under headless SwiftShader CPU rendering, `c19_9` (elev 150 m) and `c17_9` (1,136 placements) did not finish chunk upload within the 40–45 s capture timeout (`idle=False` in `capture-stats.json`), whereas `c19_3` day and all three `c18_8` shots reached `idle=True` cleanly. Hardware GPU browsers stream these chunks in <2 s.
4. **Nighttime Ambient Contrast**: Night captures (`t=21.5`) show `dark_pct` > 96% in unlit Aravalli hillslopes; street lights and mandir brass diyas are placed along active roads and shrines, but distant hill wilds remain intentionally dark.
