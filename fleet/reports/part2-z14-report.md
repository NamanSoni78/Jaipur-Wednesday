# Part 2 — Zone Z14 Report: Nahargarh Fort & Jhotwara East

## 1. Research & Real-World Grounding
Field research (recorded in `public/world/part2/z14/notes.md`) anchored every chunk to real Jaipur topography, landmarks, and named streets from the Overture/OSM chunk data:
- **Hero Ridge & Fort Summit (`c9_9`, `c9_10`, `c9_11`, `c8_11` east — 190 m to 209.7 m):**
  - **Nahargarh Fort (`c9_11`, `(-245.6, 473.4)`):** 1734 Aravalli ridge fort (Sawai Jai Singh II / Madhavendra Bhawan by Sawai Madho Singh II) featuring Aravalli buff sandstone (`#c7b08e`) ramparts, round/square bastions, crenellated merlon runs, Tadigate main entrance with spiked teak doors & sentry box, Rang De Basanti stepwell (baori), Padao open-air RTDC sunset terrace, top-gate chai tapri & bhutta carts, and the cobbled pedestrian ramp descending south.
  - **Jaipur Wax Museum & Sheesh Mahal (`c9_10`, `(-206.4, 277.0)`):** Vishram Griha heritage pavilion & mirror-inlaid entrance wing, ticket/souvenir kiosks, tourist parking forecourt, and winding Nahargarh Fort Approach Road with Jal Mahal viewpoint pull-offs.
  - **Sunset Point / Kali Burj (`c8_11`, `(-485.7, 675.0)`):** Western rampart lookout terrace overlooking Jaipur with Kali Burj bastion/chhatri, wall-side chai tapri & corn/chaat carts, stone benches, twin dustbins, solar/sodium viewpoint lamps, and pull-off parking bay.
- **Western Escarpment & Foothill Cascade (`c8_9`, `c8_10`, `c8_11` west, `c7_9`–`c7_11`):** Steep dhok-kikar Aravalli slope dropping from 208 m to 74 m into the high-density residential mohallas of **Sanjay Nagar**, **Bhatta Basti**, **Nahri Ka Naka**, and **Ram Nagar**.
- **Named Urban Arterials (`c6_9`–`c6_11`, `c5_9`–`c5_11`):**
  - **90 Feet Road (`c6_9`):** Commercial-residential spine anchored by **Bilal Masjid** and ground-floor bangle/garment/kirana shopfronts with striped awnings and painted signs.
  - **Firdaus Masjid Road (`c5_9`, `c6_9`):** Community corridor anchored by **Firdaus Masjid**, corner shrines, handpumps/pyaus, and 2–3 storey stucco & brick shop-houses.
  - **Vidyadhar Nagar Road (`c5_9`–`c5_11`, `c6_11`):** Wider 2-lane arterial transitioning into planned cream/mint-sage residences, neem/amaltas shade, bus/auto shelters, and the approach toward Regional Science Centre (`z18`) and Headgevar Circle (`z19`).

## 2. Approach & Architecture
- **5-Cluster Parallel Architecture:** Divided the 15 chunks into 5 coherent geographic clusters (Cluster 1: Hero Ridge `c9_9`–`c9_11`; Cluster 2: Sunset Point & Escarpment `c8_9`–`c8_11`; Cluster 3: Foothill Cascade `c7_9`–`c7_11`; Cluster 4: 90 Feet Road & Central Shastri Nagar `c6_9`–`c6_11`; Cluster 5: Vidyadhar Nagar Road & Jhotwara East `c5_9`–`c5_11`).
- **Catalog-First Composition:** All **14,781 placements** use verified catalog objects from `public/assets/objects/index.json` across 16 categories; no custom `handmade_z14` recipes were required because `heritage.fort.*`, `heritage.chhatri.*`, `heritage.water.baoli.*`, `heritage.mosque.dome.*`, `market.cart.chai.tapri.*`, and `rooftop.structure.*` covered every architectural need.
- **Theme Bible Compliance (`part1-w22-THEME.md`):** District 5 Aravalli buff sandstone, weathered pink stone, chuna lime, and dusty olive scrub on the ridge, graduating smoothly into faded salmon, sun-ochre, kiln brick, cream stucco, and mint-sage in the foothill mohallas and Vidyadhar Nagar corridors, with ≤10% bazaar jewel accents.
- **Cross-Cluster Integration:** Resolved 59 duplicate internal-border road stitch modules between adjacent clusters so every internal and external border achieves 100% G4 road coverage with zero G3a AABB overlaps.

## 3. Placement Counts

### By Catalog Category (Total: 14,781)
| Category | Count | Role in Z14 |
|---|---:|---|
| `roads` | 5,270 | Real OSM/Overture road centerlines (100% G4 coverage across all 15 chunks) |
| `rooftop` | 4,182 | Plastered, raw-brick, chhatri, and tin-shed building shells & rooftop structures |
| `vegetation` | 1,365 | Aravalli dhok/kikar/boulders on ridge; neem, peepal, gulmohar, amaltas below |
| `walls_gates` | 1,008 | Compound walls, retaining masonry, rolling shutters, haveli/courtyard gates |
| `lights` | 689 | Heritage fort lanterns, solar viewpoint lamps, 2200K sodium streetlamps |
| `heritage` | 630 | Fort bastions, rampart walls, merlons, Tadigate, baori, chhatris, mosque domes, arches |
| `street` | 344 | Shop/ticket cabins, shrines, stone benches, pyaus, handpumps, auto shelters, twinbins |
| `interior_arch` | 332 | Cusped/pointed arcades, jaali partitions, haveli alcoves, interior wall bays |
| `stairs_balconies` | 316 | Baori crisscross steps, mumty stairs, heritage balconies, courtyard pergolas |
| `vehicles` | 215 | Parked tourist autos, CNG rickshaws, scooters, bicycles, delivery carts |
| `market` | 156 | Chai tapris, bhutta/chaat carts, bangle/veg/fruit thelas, shamiana canopies |
| `signage` | 122 | Bazaar shopboards, clinic/ATM signs, directional boards, rooftop hoardings |
| `power_infra` | 80 | 11kV/LT feeder poles, alley PCC webs, corner junction transformers |
| `soft_cloth` | 54 | Striped shop awnings, weathered bazaar canopies, shamiana tents |
| `furniture` | 15 | Padao terrace tables/seating, Wax Museum interior benches & display fixtures |
| `decor` | 3 | Interior landmark accents |
| **Total** | **14,781** | |

### Per-Chunk Coverage & Gate Summary
| Chunk | Placements | Building Coverage (G2) | Road Coverage (G4) |
|---|---:|---:|---:|
| `c5_9` | 1,336 | 100.0% (595/595) | 100% (791/791) |
| `c5_10` | 1,182 | 100.0% (462/462) | 100% (733/733) |
| `c5_11` | 1,076 | 99.2% (383/386) | 100% (756/756) |
| `c6_9` | 1,808 | 99.6% (713/716) | 100% (1,005/1,005) |
| `c6_10` | 1,720 | 99.4% (696/700) | 100% (883/883) |
| `c6_11` | 1,506 | 99.7% (596/598) | 100% (775/775) |
| `c7_9` | 565 | 98.6% (219/222) | 100% (83/83) |
| `c7_10` | 1,464 | 98.6% (803/814) | 100% (482/482) |
| `c7_11` | 1,737 | 99.4% (974/980) | 100% (733/733) |
| `c8_9` | 254 | 100.0% (1/1) | — (0 roads) |
| `c8_10` | 414 | 100.0% (116/116) | 100% (78/78) |
| `c8_11` | 757 | 100.0% (409/409) | 100% (159/159) |
| `c9_9` | 161 | 100.0% (31/31) | 100% (46/46) |
| `c9_10` | 353 | 100.0% (80/80) | 100% (180/180) |
| `c9_11` | 448 | 100.0% (184/184) | 100% (171/171) |
| **Total** | **14,781** | **99.5% (6,262/6,294)** | **100% (6,875/6,875)** |

## 4. Hard Gate Output
- **`python3 tools/part2/qa_zones.py --zone z14` → EXIT 0 (`PASS — 0 errors, 32 warnings`)**:
  - `G0 zone.json schema`: **0 errors, 0 warnings**
  - `G1 catalog-only`: **0 errors, 0 warnings**
  - `G2 coverage`: **0 errors, 32 warnings** (32 ultra-tight infill footprints out of 6,294 left as open courtyard/setback gaps to keep zero AABB overlaps; all 15 chunks ≥ 98.6%)
  - `G3 physical` (AABB overlaps, terrain heightmap snap, scale 0.85–1.15, bounds): **0 errors, 0 warnings**
  - `G4 roads`: **0 errors, 0 warnings** (100% coverage in every chunk)
  - `G5 dossier`: **0 errors, 0 warnings** (zero cross-chunk template similarity flags)
  - `G6 handmade heuristics`: **0 errors, 0 warnings**
- **TypeScript / Build verification:** `npx tsc --noEmit` → **EXIT 0**. Note: `npm run build` (`next@16.5.1`) could not execute in this sandbox container because the VM ships Node.js `v18.20.4` while Next.js 16 requires Node `>=20.9.0`. Zero engine, worker, or TypeScript files were modified.

## 5. Visual QA Captures (`research/qa/part2-z14/`)
Generated 12 perspective lighting captures (1280×720, Day / Golden Hour / Night) across 2 hero chunks + 2 regular urban chunks, plus a 1600×960 topographic overview and `capture-stats.json`:
- `hero_c9_11_nahargarh_fort_{day,golden,night}.png` — Nahargarh Fort summit, ramparts, Padao terrace & baori
- `hero_c8_11_sunset_point_{day,golden,night}.png` — Sunset Point / Kali Burj terrace & western escarpment drop
- `regular_c6_9_90feet_road_{day,golden,night}.png` — 90 Feet Road & Firdaus Masjid Road bazaar corridor
- `regular_c5_10_vidyadhar_road_{day,golden,night}.png` — Vidyadhar Nagar Road & Jhotwara East residential arterial
- `z14_topographic_overview.png` — Full 2.0 × 1.2 km elevation + placement + landmark map
- `capture-stats.json` — Per-shot luminance and sky/ground balance statistics

## 6. Border Stitching & Coordination Notes
- **North (`z13` Sikar Road Bazaar Belt & `z15` Gaitor Chhatris, `z = -400`):** Firdaus Masjid Road (`c5_9`, `c6_9`), 90 Feet Road feeders (`c6_9`), and the Nahargarh ridge approach (`c9_9`) terminate cleanly within 2 m of `z = -400`.
- **East (`z15` & `z20` Chandpole, `x = 0`):** Nahargarh Fort approach road and eastern rampart spurs (`c9_10`, `c9_11`) stitch within 2 m of `x = 0`.
- **South (`z19` Civil Lines & `z20` Chandpole, `z = 800`):** Vidyadhar Nagar Road (`c5_11`, `c6_11`), Nahri Ka Naka lanes (`c7_11`), and the Nahargarh cobbled pedestrian ramp (`c9_11`) align cleanly to `z = 800` (heading toward Headgevar Circle and Purani Basti).
- **West (`z10` Jhotwara West & `z18` Science Park, `x = -2000`):** Vidyadhar Nagar Road and Jhotwara East cross-streets (`c5_9`–`c5_11`) stitch within 2 m of `x = -2000` (bordering Regional Science Centre).

## 7. Honest Weaknesses & Orchestrator Notes
1. **32 G2 demolition warnings (0.5% of 6,294 footprints):** Concentrated in the tightest mohalla blocks (`c7_10`: 11, `c7_11`: 6, `c6_10`: 4, `c5_11`/`c6_9`/`c7_9`: 3 each, `c6_11`: 2) where rotated OBB→AABB footprints overlapped adjacent road or house AABBs within 2 m. Leaving them as small courtyard/setback pockets preserved zero G3a overlaps while maintaining 98.6%–100.0% per-chunk coverage.
2. **Next.js build environment:** As noted above, `next build` requires Node `>=20.9.0` while this VM has Node `18.20.4`; CI with Node 20+ should confirm `npm run build` passes cleanly (no code files were altered, and `npx tsc --noEmit` passed with 0 errors).
3. **Hero GLB coordination:** Nahargarh Fort's central Madhavendra Bhawan footprint (`c9_11`) is surrounded by modular ramparts, bastions, Tadigate, baori, and Padao terrace so it frames cleanly whether rendered standalone or paired with the hero palace GLB.
