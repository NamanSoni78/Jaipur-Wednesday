# Part 2 Zone Report — Z23: Johari, Bapu & Walled City South

> **Zone:** `z23` (`rect: [10, 15, 13, 18]`, world bounds `x ∈ [0, 1600]`, `z ∈ [2000, 3600]`)
> **Branch:** `part2/z23` | **Total Placements:** `23,526` | **Unique Catalog Objects Used:** `354`
> **Coverage:** `5,803 / 5,812` procedural building footprints (`99.85%`) | **Road Coverage:** `100%` across all 16 chunks

---

## 1. Real-World Research & Grounding

Before placing any objects, all 16 chunks' real OSM/Overture road names (`rd[].nm`), building footprints (`b[]`), trees (`tr[]`), street lights (`sl[]`), and all 15 named landmarks in `public/world/landmarks.json` were mapped and researched into `public/world/part2/z23/notes.md`:

- **Row 15 — Walled City Bazaar & Haveli Core (`c10_15`–`c13_15`, 3,525 footprints):**
  - *Johari Bazaar* (`c13_15`) & gem-cutting side gullies (*Ganga Mata Ki Gali*, *KGB Ka Rasta*, *MSB Ka Rasta*, *Dhula House Road*, *Sanjay Bazaar*): 1727 jewellers' rows with security grills, velvet display cases, brass/emerald signage, and worn-pink haveli upper floors.
  - *Bapu Bazaar* (`c12_15`) & *Chaura Rasta*: Jaipur's iconic bandhej/leheriya textile, razai quilt, and jutti/mojari market with striped shamiana awnings, kurta mannequins, shoe racks, and Chaura Rasta's book/photo/stationery boulevard.
  - *Maniharon Ka Rasta* & *Kishanpole Bazar Road* (`c11_15`): lac bangle-makers' lane with bangle carts and open workshops, plus handicraft/Ayurvedic/textile shopfronts.
  - *Khajane Walon Ka Rasta*, *Baba Harish Chandra Marg*, *Bhindo Ka Rasta*, *Khejron Ka Rasta* (`c10_15`): historic marble/stone carving & dense Purani Basti haveli lanes.
  - **Landmarks:** *Sanganeri Gate (Shiv Pol)* (`1496.1, 2374.7`), *New Gate (Naya Pol)* (`651.1, 2038.0`), *Pipaleshwar Mahadev Mandir* (`1220.4, 2179.6`), *Bapu Bazaar* (`924.6, 2193.1`).
- **Row 16 — Southern Ramparts, Gates, MI Road & Ram Niwas North (`c10_16`–`c13_16`, 1,126 footprints):**
  - *Mirza Ismail Road (MI Road)*, *Indira Bazaar*, *Nehru Bazaar*, *Gopinath Marg*, *Sawai Mansingh Road*, *Motidungri Marg*, *Moti Doongri Road*.
  - **Landmarks:** *Ajmeri Gate (Kishan Pol)* (`712.9, 2525.1`) with adjacent transit hotel signage & auto stands, *Ghat Gate* (`813.1, 2426.7`), *Ram Niwas Garden North* (`965.0, 2652.8`).
- **Row 17 — Monumental Parklands & MGD (`c10_17`–`c13_17`, 537 footprints):**
  - **Landmarks:** *Albert Hall Museum* (`1183.7, 2995.6`, 1887 Indo-Saracenic sandstone masterpiece by Sir Samuel Swinton Jacob with onion/ribbed domes, baradari chhatris, triple cusped arcades, interior display cases, and forecourt lotus fountains), *Jaipur Zoo* (`1314.1, 2871.8`), *Maharani Gayatri Devi (MGD) Girls School* (`760.8, 2813.3`, founded 1943), *MI Road* (`466.1, 3013.4`).
- **Row 18 — Civil Lines / C-Scheme Institutional & Biodiversity South (`c10_18`–`c13_18`, 624 footprints):**
  - *Bhagwandas Road*, *Lajpat Marg*, *Mahavir Marg*, *Sarojini Marg*, *Vardhman Marg*, *Shivaji Marg*, *Vivekanand Marg*.
  - **Landmarks:** *Archaeological and Museum Department* (`1096.1, 3452.8`), *Kulish Smriti Van* (`1247.0, 3315.5`), *Shri Mahaveer College* (`346.1, 3517.5`), *St. Soldier Public School* (`130.5, 3467.3`).

---

## 2. Architecture & Build Approach

1. **District-Specialized Subagent Fleet:** Divided Z23 into 4 cohesive urban districts built in parallel by dedicated street-builder subagents (Walled City West `c10_15..c11_15`; Hero Bazaar Core `c12_15..c13_15`; Southern Gates & MI Road `c10_16..c13_16`; Parklands & Civil Lines South `c10_17..c13_18`), coordinated through a shared read-only geometry/heightfield/collision validator (`/tmp/z23_geo.py`) and verified catalog vocabulary (`/tmp/z23_catalog_vocab.json`).
2. **Theme Bible Adherence (`fleet/reports/part1-w22-THEME.md`):**
   - Old City Core & Bazaars: 75% warm mineral base (`pink_fresh`, `pink_weathered`, `pink_peeling`, `brick_red`, `lime_white`, `sandstone_ashlar`), 15% weathered structural neutrals (teak, Kota stone, rusted iron shutters), ≤10% jewel accents (marigold awnings, indigo/teal shutters, emerald/brass signage).
   - Albert Hall & Ram Niwas: Karauli red & buff sandstone, onion/ribbed domes, carved baradari chhatris, dusty semi-arid olive canopies (`amaltas`, `gulmohar`, `arjuna`, `date_palm`, `eucalyptus`, `bamboo`).
   - Civil Lines South: cream stucco, mint-sage & buff stone institutional wings, pillared compound walls with house plaques, shaded bungalow lanes.
3. **Catalog-First Discipline:** All `23,526` placements use existing verified objects from `public/assets/objects/index.json` (`354` distinct catalog IDs across 12 categories). No custom `handmade_z23` recipes were needed, keeping `index.json` untouched as required.

---

## 3. Placement Counts

### By Category (`23,526` total)
| Category | Placements | Role in Z23 |
|---|---:|---|
| `roads` | 11,216 | Full 100% polyline coverage across 901 real roads + Kota/paver footpaths & pink kerbs |
| `walls_gates` | 7,760 | Ground & stacked upper-storey haveli/bazaar/institutional facades, pillars, compound walls, shutters |
| `vegetation` | 1,414 | Ram Niwas Garden, Jaipur Zoo, Kulish Smriti Van, MGD & C-Scheme neem/amaltas/gulmohar/arjuna/palm/bamboo canopies |
| `heritage` | 696 | Sanganeri/New/Ghat/Ajmeri gates, Albert Hall domes/chhatris/arches, Pipaleshwar shikhara/mandap, haveli jharokhas & lotus fountains |
| `market` | 670 | Shop shutters, counters, velvet jewellery cases, kurta mannequins, jutti racks, bangle carts, book stalls, chai tapris |
| `lights` | 643 | 2200K sodium bazaar posts, heritage chhatri lamps, twin MI Road boulevard lamps, festive gate arches |
| `signage` | 315 | Jewellers, textiles, footwear, sarees, hotels, sweets, blade signs, heritage bazaar arches, wallpaint & clinic/advocate plates |
| `rooftop` | 257 | Old-city haveli terrace bundles, water tanks, AC units, coolers, DTH dishes |
| `stairs_balconies` | 202 | Haveli jharokhas, sandstone chajjas, projecting balconies, brick jaali parapets |
| `vehicles` | 154 | Parked CNG autos, delivery bicycles, cargo autos, city/mini buses along MI Road & bazaar edges |
| `soft_cloth` | 142 | Striped bazaar awnings, weathered canopies, marigold/festival bunting |
| `street` | 57 | Cast-iron garden benches, stone park benches, shrines, road direction boards, police barriers |

### By Chunk (16 chunks)
| Chunk | Placements | Building Coverage (`b`) | Road Coverage (`rd`) | Key District / Landmarks |
|---|---:|---:|---:|---|
| `c10_15` | 2,411 | 99.6% (887/891) | 100% (603/603) | Khajane Walon Ka Rasta, Baba Harish Chandra Marg |
| `c10_16` | 1,337 | 100.0% (431/431) | 100% (467/467) | MI Road West, Indira Bazaar, Gopinath Marg |
| `c10_17` | 1,000 | 100.0% (155/155) | 100% (443/443) | Ashok Marg, Bhagwandas Rd, Metro corridor |
| `c10_18` | 1,052 | 100.0% (101/101) | 100% (469/469) | Shri Mahaveer College, St. Soldier Public School |
| `c11_15` | 2,447 | 99.7% (882/885) | 100% (589/589) | New Gate, Kishanpole Bazar, Maniharon Ka Rasta |
| `c11_16` | 1,338 | 99.7% (397/398) | 100% (524/524) | Ajmeri Gate, MI Road, Nehru & Indira Bazaar |
| `c11_17` | 778 | 100.0% (119/119) | 100% (328/328) | MI Road Landmark, MGD Girls School |
| `c11_18` | 1,090 | 100.0% (249/249) | 100% (303/303) | C-Scheme / Ashok Nagar bungalows |
| `c12_15` | 2,568 | 100.0% (933/933) | 100% (518/518) | Bapu Bazaar, Chaura Rasta, Maniharon Ka Rasta |
| `c12_16` | 1,455 | 100.0% (135/135) | 100% (446/446) | Ghat Gate, Ram Niwas Garden North |
| `c12_17` | 1,055 | 100.0% (77/77) | 100% (391/391) | Albert Hall Museum, Ram Niwas Garden South |
| `c12_18` | 1,056 | 100.0% (116/116) | 100% (434/434) | Archaeological & Museum Dept, Sawai Mansingh Rd |
| `c13_15` | 2,384 | 99.9% (815/816) | 100% (523/523) | Johari Bazaar, Sanganeri Gate, Pipaleshwar Mahadev |
| `c13_16` | 1,439 | 100.0% (162/162) | 100% (397/397) | Johari South Approach, MI Road East, Moti Doongri Rd |
| `c13_17` | 1,109 | 100.0% (186/186) | 100% (310/310) | Jaipur Zoo, Ram Niwas East |
| `c13_18` | 1,007 | 100.0% (158/158) | 100% (366/366) | Kulish Smriti Van biodiversity forest |

---

## 4. Hard Gate Results

### `python3 tools/part2/qa_zones.py --zone z23` (Exit `0`)
```
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         9
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
23526 placements — PASS (0 errors), 9 warning(s)
```
The 9 remaining warnings are minor G2 demolition notices (0.15% of 5,812 footprints: 4 tiny road-encroaching slivers in `c10_15`, 3 in `c11_15`, 1 in `c11_16`, 1 in `c13_15` where road clearance and dense junction geometry prevented collision-free placement — all documented in `dossier.md`). A G6c north-border z-alignment warning (`14 placements share z~2001.99`) was caught during QA and resolved by naturally staggering the north-border setbacks.

### `npm run build` (Exit `0`)
Compiled cleanly with Next.js 16.5.1 + TypeScript (Node v22.14.0), 0 errors.

---

## 5. Visual QA Captures (`research/qa/part2-z23/`)

Captured **14 headless WebGL screenshots** (`day`, `golden`, `night` across 2 hero chunks + 2 regular chunks + 2 bonus landmark views, 0 page errors) with telemetry saved in `research/qa/part2-z23/capture-stats.json`:
1. `01_hero_c13_15_sanganeri_gate_day.png` — Sanganeri Gate monumental frame (day)
2. `02_hero_c13_15_sanganeri_gate_golden.png` — Sanganeri Gate monumental frame (golden hour)
3. `03_hero_c13_15_johari_jewellers_night.png` — Johari Bazaar jewellers' signage (night emissives)
4. `04_hero_c12_17_albert_hall_dome_day.png` — Albert Hall central onion dome (day)
5. `05_hero_c12_17_albert_hall_chhatri_golden.png` — Albert Hall baradari chhatri (golden hour)
6. `06_hero_c12_17_albert_hall_arcade_night.png` — Albert Hall triple cusped arcade (night)
7. `07_reg_c12_15_bapu_awning_day.png` — Bapu Bazaar striped textile shop awning (day)
8. `08_reg_c12_15_bapu_jharokha_golden.png` — Bapu Bazaar grand haveli jharokha (golden hour)
9. `09_reg_c12_15_bapu_bazaar_lamp_night.png` — 2200K sodium bazaar streetlamp (night)
10. `10_reg_c11_16_miroad_wall_pink_day.png` — Weathered Jaipur Pink bazaar facade (day)
11. `11_reg_c11_16_ajmeri_pillar_golden.png` — Carved sandstone haveli arch pillar (golden hour)
12. `12_reg_c11_16_ajmeri_hotel_sign_night.png` — Ajmeri Gate transit hotel LED signage (night)
13. `13_hero_c13_15_pipaleshwar_shikhara_golden.png` — Pipaleshwar Mahadev Mandir Nagara shikhara (golden hour)
14. `14_reg_c12_16_ramniwas_fountain_day.png` — Ram Niwas Garden lotus fountain (day)

---

## 6. Border Stitching & Honest Weaknesses for Orchestrator

- **Border Stitching (SPEC §8):** All 16 chunks enforce an internal `0.06 m` AABB margin at shared borders to prevent cross-zone AABB collisions while road modules terminate within `2 m` of all outer borders (`z = 2000` to `z20`/`z21`, `x = 1600` to `z22`, `x = 0` to `z27`/`z30`, `z = 3600` to `z24`/`z29`).
- **Honest Weaknesses / Polish Notes:**
  1. **Catalog Modular Facades vs. Full Enclosed Volumes:** Because the shared catalog consists primarily of modular wall panels, arches, jharokhas, shutters, and chhatris rather than enclosed multi-room building shells, dense Walled City footprints (`c10_15`–`c13_15`) are represented as street-facing facade compositions + stacked upper tiers + rooftop/balcony/shopfront accents rather than 4-walled closed boxes. A later polish pass (`part2-work31..35`) or custom `handmade_z23` enclosed shop-house shells could deepen interior volume on Johari/Bapu hero rows.
  2. **Dense Tree Canopy Thinning:** In Ram Niwas Garden (`c12_16`, `c12_17`) and Jaipur Zoo (`c13_17`), mature tree AABBs (`6–9 m` wide) meant some closely spaced procedural `tr` points had to be skipped or substituted with narrower palm/bamboo/young amaltas canopies to maintain strict `0` G3a AABB overlaps.
  3. **Custom Shop-Name Boards:** To keep `index.json` untouched and pass G1 cleanly without modifying shared index files, all 315 shop signs use existing `signage.shop.*` / `signage.biz.*` / `signage.hoarding.*` catalog boards rather than custom-textured named Jaipur shop boards (`handmade_z23`).
