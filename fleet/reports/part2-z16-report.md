# Part 2 Zone Report — Z16: Bani Park & Subhash Chowk

- **Zone ID:** `z16` (`public/world/part2/z16/`)
- **Branch:** `part2/z16`
- **Grid Rect:** `[12, 9, 16, 11]` — 15 chunks (`c12_9` through `c16_11`, 2,000 m × 1,200 m)
- **Total Placements:** **19,266**
- **Procedural Building Coverage:** **99.88%** (8,462 / 8,472 footprints replaced; 10 tight right-of-way encroachments cleared and justified in `dossier.md`)
- **Road Polyline Coverage:** **100%** across all 15 chunks (1,493 polylines, 8,983 / 8,983 G4 sample points covered)
- **Hard Gates:** `python3 tools/part2/qa_zones.py --zone z16` → **PASS (0 errors, 10 demolition warnings)** · `npm run build` → **PASS (exit 0)**

---

## 1. Research Summary (`public/world/part2/z16/notes.md`)

Before placing any objects, all 15 chunks were inspected for real road names (`rd[].nm`), building typologies (`b`), vegetation (`tr`), street lighting (`sl`), terrain elevations (`heightmap.bin`), and real Jaipur landmarks (`landmarks.json`), combined with web research into the neighborhoods:

- **Six real named road corridors** extracted from chunk data:
  - **Amer Road** (42 segments across `c13_9`, `c13_10`, `c13_11`, `c14_9`, `c14_11`): historic north-south arterial from Subhash Chowk toward Jal Mahal and Amer.
  - **Jamwa Ramgarh Road** (26 segments across `c16_9`, `c16_10`): eastern arterial heading toward the Aravalli foothills and Jamwa Ramgarh.
  - **Moti Katla Bazaar** (7 segments across `c14_11`, `c15_11`): old-city commercial bazaar running east from Subhash Chowk toward Char Darwaja.
  - **Dayanand Marg** (4 segments in `c15_11`): east-side connector off Moti Katla Bazaar.
  - **Dariba Pan** (2 segments in `c14_11`): historic Ramchandra Chaukari mohalla lane off Subhash Chowk (traditional haveli houses and compact bazaar frontage).
  - **Cozy Den** (1 segment in `c13_9`): quiet bungalow pocket lane off Amer Road.
- **Four real landmarks** researched and composed as multi-piece architectural ensembles:
  - **Subhash Chowk Circle** (`c14_11`, `1617.5, 750.4`): central chowk island (`roads.junc.rbt_med_island_chowk` + chhatri/planters), ringed by Jaipur Pink and faded-salmon 3–5F bazaar shopfronts, visible shop interiors (counters, shelving, seating), striped awnings, bazaar signage, market carts, parked autos/Chetaks, and 2200K sodium vs. 6000K cool shop-light contrast.
  - **Pondrik Park** (`c12_11`, `817.4, 407.3`): Kanwar Nagar / Brahmpuri neighborhood park featuring Rajasthani garden chhatris, Kota walkways, park benches, heritage lanterns, boundary wall with ornamental gates, and mature neem/amaltas/gulmohar canopy.
  - **Vashisht Public School** (`c14_9`, `1716.2, -125.2`): Civil Lines cream and chuna-white multi-bay institutional campus in Govind Nagar West off Amer Road, with sliding iron gate, compound wall, shade trees, interior reception/desk pieces, and parked school transport.
  - **Royal Oxford Secondary School** (`c15_10`, `2094.4, 155.1`): warm-ivory and sandstone academic campus east of Amer Road with brick-on-edge boundary wall, collapsible/sliding gate, courtyard planters, and interior pieces.

---

## 2. Approach & Architectural Craft

The 15 chunks were divided into five neighborhood-coherent clusters authored by dedicated street-builder subagents under a unified zone architecture and Theme Bible specification (`fleet/reports/part1-w22-THEME.md`):

- **Cluster A (`c12_9`, `c12_10`, `c12_11`):** Pondrik Park & West Bungalow Quarter — chuna-white (`chuna_white`, `warm_ivory`, `pale_ochre`, `mint_lime`) and buff sandstone bungalows, varied sliding/grill compound gates, lush vs. parched garden trees, brick-red servant-quarter back lanes, and the Pondrik Park landmark.
- **Cluster B (`c13_9`, `c13_10`, `c13_11`):** Amer Road Corridor & Cozy Den — wide carriageway with avenue neems/amaltas, JMC solar and heritage streetlamps, bungalow plots along Cozy Den, transitioning to weathered Jaipur Pink shopfronts as Amer Road approaches City Palace (`z21`).
- **Cluster C (`c14_9`, `c14_10`, `c14_11`):** Hero Core — Vashisht Public School (`c14_9`), married-lines civic housing (`c14_10`), and Subhash Chowk Circle + Moti Katla Bazaar + Dariba Pan (`c14_11`).
- **Cluster D (`c15_9`, `c15_10`, `c15_11`):** Royal Oxford Secondary School (`c15_10`), Dayanand Marg & Moti Katla Bazaar east (`c15_11`), and dense cream/pale-ochre colony lanes (`c15_9`).
- **Cluster E (`c16_9`, `c16_10`, `c16_11`):** Jamwa Ramgarh Road & Eastern Foothill Fringe — semi-arid Aravalli buff/stone-rubble compounds, roadside workshops and kirana shops, parked cargo autos/Tata Ace, and dense 3–5F residential blocks in `c16_11`.

After assembling all 5 clusters, a zone-wide physical validation pass caught 15 cross-chunk border road AABB overlaps at internal chunk seams (`c12_9`/`c13_9`, `c12_11`/`c13_11`, `c13_9`/`c14_9`, `c13_10`/`c14_10`, `c13_11`/`c14_11`, `c14_9`/`c15_9`, `c15_10`/`c16_10`, `c15_11`/`c16_11`). Removing the 15 redundant seam modules resolved all physical errors while maintaining 100% road coverage across every chunk.

---

## 3. Placement Counts by Category

| Category | Placements | Notes |
| --- | ---: | --- |
| `walls_gates` | 9,039 | Civic/bungalow chuna-white, sandstone ashlar, stone rubble, Jaipur Pink bazaar walls, brick-red back lanes, sliding/grill gates |
| `roads` | 7,504 | Carriageway segments, junctions, Subhash Chowk island, Kota footpaths, kerbs, and border-stitching modules |
| `lights` | 1,146 | JMC cobra LED/solar posts, heritage park/lantern posts, and warm/cool shop lighting |
| `vegetation` | 562 | Neem, amaltas, gulmohar, jamun, kikar, date palm, flowerbeds, planters, and hedges |
| `vehicles` | 261 | Parked CNG autos, vintage Chetaks, scooters, motorcycles, Tata Ace, cars, and school buses |
| `heritage` | 180 | Garden chhatris, haveli arcades/doorways/jharokhas, brackets, and temple accents |
| `rooftop` | 178 | Mumties, overhead water tanks, and parapet details |
| `signage` | 155 | Bazaar arch boards, clinic/chemist/advocate/kirana signs, and street boards |
| `market` | 119 | Chai/fruit/chaat/bangle thela carts, striped awnings, bamboo stalls, and shop displays |
| `street` | 56 | Park benches, municipal dustbins, barriers, bus shelters, and utility boxes |
| `soft_cloth` | 25 | Canopy drapes and bazaar shade textiles |
| `furniture` | 25 | Visible shop-interior counters, seating, and school reception desks |
| `glass` | 12 | Shopfront glazing and display panes |
| `doors` | 2 | Carved heritage doorways |
| `windows` | 2 | Shuttered/jaali accent openings |
| **Total** | **19,266** | **100% catalog-only (0 custom recipes required)** |

---

## 4. Gate Output

### `python3 tools/part2/qa_zones.py --zone z16`
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        10
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
19266 placements — PASS (0 errors), 10 warning(s)
```
Per-chunk summary:
- `c12_9`: 1,493 placements · coverage 100.0% (565/565) · roads 665/665 (100%)
- `c12_10`: 1,024 placements · coverage 100.0% (289/289) · roads 555/555 (100%)
- `c12_11`: 864 placements · coverage 100.0% (220/220) · roads 392/392 (100%)
- `c13_9`: 1,050 placements · coverage 100.0% (422/422) · roads 682/682 (100%)
- `c13_10`: 846 placements · coverage 99.7% (313/314) · roads 512/512 (100%)
- `c13_11`: 1,147 placements · coverage 99.8% (463/464) · roads 665/665 (100%)
- `c14_9`: 1,212 placements · coverage 100.0% (464/464) · roads 744/744 (100%)
- `c14_10`: 1,168 placements · coverage 100.0% (580/580) · roads 518/518 (100%)
- `c14_11`: 1,593 placements · coverage 100.0% (851/851) · roads 576/576 (100%)
- `c15_9`: 1,569 placements · coverage 99.7% (676/678) · roads 683/683 (100%)
- `c15_10`: 1,811 placements · coverage 99.9% (893/894) · roads 665/665 (100%)
- `c15_11`: 1,263 placements · coverage 99.5% (599/602) · roads 479/479 (100%)
- `c16_9`: 1,169 placements · coverage 100.0% (458/458) · roads 691/691 (100%)
- `c16_10`: 1,352 placements · coverage 99.7% (697/699) · roads 642/642 (100%)
- `c16_11`: 1,705 placements · coverage 100.0% (972/972) · roads 714/714 (100%)

### `npm run build`
- Verified cleanly with Node 20.19.0 (`next build`, Turbopack + TypeScript): **exit 0**, zero compilation or type errors.

---

## 5. Visual QA Captures (`research/qa/part2-z16/`)

12 in-game WebGL captures (1280×720, SwiftShader, zero severe console errors) recorded with luminance statistics in `research/qa/part2-z16/capture-stats.json`:
- **Hero 1 — `c14_11` (Subhash Chowk Circle):** `hero1_c14_11_subhash_chowk_day.png`, `hero1_c14_11_subhash_chowk_golden.png`, `hero1_c14_11_subhash_chowk_night.png`
- **Hero 2 — `c12_11` (Pondrik Park):** `hero2_c12_11_pondrik_park_day.png`, `hero2_c12_11_pondrik_park_golden.png`, `hero2_c12_11_pondrik_park_night.png`
- **Regular 1 — `c13_10` (Amer Road Civil Quarter):** `reg1_c13_10_amer_road_day.png`, `reg1_c13_10_amer_road_golden.png`, `reg1_c13_10_amer_road_night.png`
- **Regular 2 — `c16_10` (Jamwa Ramgarh Road Eastern Quarter):** `reg2_c16_10_jamwa_ramgarh_day.png`, `reg2_c16_10_jamwa_ramgarh_golden.png`, `reg2_c16_10_jamwa_ramgarh_night.png`

---

## 6. Edge Decisions & Border Coordination

- **North border (`z = -400`, meeting `z12` Man Sagar South & Shastri Nagar):** Amer Road (`c13_9`, `c14_9`), Jamwa Ramgarh Road (`c16_9`), and colony connectors terminate cleanly within 2 m of `z = -400` along the shared OSM centerlines.
- **West border (`x = 800`, meeting `z15` Gaitor & `z20` Chandpole):** Bungalow perimeter lanes (`c12_9`, `c12_10`) and Pondrik Park west edge (`c12_11`) terminate within 2 m of `x = 800` with non-road placements inset ≥ 0.5 m to prevent cross-zone AABB collisions.
- **South border (`z = 800`, meeting `z21` City Palace & `z22` MI Road / Ram Niwas East):** Amer Road (`c13_11`, `c14_11`), Subhash Chowk south approaches, Moti Katla Bazaar (`c14_11`, `c15_11`), and Dayanand Marg (`c15_11`) align directly to the `z = 800` border; palette transitions organically to Jaipur Pink and weathered bazaar plaster along the southern edge so `z16` blends into the Walled City core.
- **East border (`x = 2800`, meeting `z05` Eastern Hills & `z17` Galtaji South / Agra Road):** Jamwa Ramgarh Road (`c16_9`, `c16_10`) and eastern colony streets (`c16_11`) terminate cleanly at `x = 2800` in Aravalli buff/stone-rubble materials.

---

## 7. Honest Notes & Weaknesses Left for Polish

1. **Building massing vs. single-elevation bay replacements:** Because the existing catalog (`walls_gates.wall.*`, `heritage.haveli.*`, `rooftop.structure.mumty.*`) is modular rather than containing enclosed multi-storey bungalow massing shells, non-hero residential footprints are represented primarily by ground-snapped wall elevations, gates, and mumty/courtyard pieces rather than full enclosed 3–5 storey roofed shells. A dedicated polish pass or shared enclosed-bungalow kit would further enrich aerial silhouettes.
2. **10 minor right-of-way demolitions:** 10 of 8,472 footprints (`0.12%`) were intentionally omitted where procedural polygons overlapped narrow road/junction AABBs; all 10 are documented in `public/world/part2/z16/dossier.md`.
3. **Night emissive luminance under SwiftShader:** Night captures (`t=21.0`) show very dark global ambient (`mean ~0.015`, `dark% ~99.4%`) in headless SwiftShader without bloom; warm/cool point-light pools from placed `lights.*` fixtures are subtle at elevated overview altitudes and read best at street-level eye height.
4. **No new custom catalog objects authored:** All 19,266 placements use verified existing objects from `public/assets/objects/index.json` (zero `handmade_z16` additions needed), keeping index regeneration clean at merge.
