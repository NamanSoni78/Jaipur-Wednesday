# Part 2 — Work Order 14 Report: Z14 Nahargarh Fort & Jhotwara East (V2 Overhaul)

**Zone:** `z14` (`public/world/part2/z14/`)
**Branch:** `part2/z14` (PR #49)
**Total Placements:** **28,985** across 15 chunks (`c5_9`–`c9_11`, 2,000 m × 1,200 m) — nearly **2×** Pass 1 (14,781)
**Building Coverage:** **6,267 / 6,294 (99.57%)** — every chunk ≥ 97.7%
**Road Coverage:** **6,875 / 6,875 samples (100.0%)**
**QA Gate Status:** `python3 tools/part2/qa_zones.py --zone z14` → **PASS (exit 0, 0 errors, 27 warnings; 0 G6 handmade heuristic warnings)**

---

## 1. Research & Real-World Grounding

All neighborhood, road, and landmark research is documented in `public/world/part2/z14/notes.md` and carried into `public/world/part2/z14/dossier.md` (40.7 KB) and per-placement `why` fields:

- **Real Ridge Landmarks (elev. 170–215 m):**
  - **Nahargarh Fort & Madhavendra Bhawan (`c9_11`, `(-245.6, 473.4)`):** Multi-courtyard zenana palace (`b39`, 98 × 137.4 m), Tadigate entry arch, Rang De Basanti stepwell (baori), continuous crenellated sandstone ramparts (`b176`), bastions, chhatris, and Padao RTDC open-air terrace.
  - **Jaipur Wax Museum / Vishram Griha (`c9_10`, `(-206.4, 277.0)`):** Multi-hall heritage museum composition (`b9`, 26.4 × 43.1 m) with Sheesh Mahal mirror-gallery interior arches, ticket kiosk, courtyard benches, and the continuous western cliff rampart (`b59`, 78.1 m) linking north to the `c9_9` fort perimeter bastions (`b4`, `b15`, `b6`, `b21`, `b26`).
  - **Sunset Point & Kali Burj (`c8_11`, `(-485.7, 675.0)`):** Stone parapet terrace, coin-operated binoculars/telescope viewpoints, chai tapris with plastic stools and umbrellas, two-wheeler/auto parking pull-offs, and steep western cliff cascade descending into Nahri Ka Naka.
- **Real Arterial Roads & Mohallas (from chunk `rd` data & Jaipur geography):**
  - **90 Feet Road (`c6_9`):** Commercial spine anchored by **Bilal Masjid**, flanked by 2–3 storey shop-houses with corrugated awnings, bilingual shop signage, open-bay interiors, upper-floor lived-in balconies, and rooftop water tanks/DTH/AC units.
  - **Firdaus Masjid Road (`c5_9`, `c6_9`):** Dense Sanjay Nagar / Bhatta Basti residential-commercial artery anchored by **Firdaus Masjid**, kirana stores, textile tailors, auto-rickshaw stands, and sodium streetlamps.
  - **Vidyadhar Nagar Road (`c5_9`–`c5_11`, `c6_11`):** Western Jhotwara East arterial linking south toward **Regional Science Centre (`z18`)** and **Headgevar Circle (`z19`)**, lined with multi-storey mixed-use blocks, neem/peepal shade trees, bus/auto stops, and bazaar frontages.
  - **Aravalli Foothill Mohallas (`c7_9`–`c7_11`, `c8_10`–`c8_11`):** Stepped terrace housing climbing the eastern escarpment toward the Nahargarh forest boundary, transitioning from dense masonry lanes to dhok/acacia dry deciduous scrub.

---

## 2. V2 Architectural Overhaul (What Changed from Pass 1)

Pass 1 (14,781 placements) placed single small structures at building centroids with templated `why` text. V2 rebuilt all 15 chunks across 5 parallel cluster architects:

1. **Continuous Fort Ramparts & Multi-Courtyard Landmarks (`c9_9`, `c9_10`, `c9_11`, `c8_11`):** Replaced isolated markers with continuous sandstone wall runs, crenellated merlon courses, corner bastions, domed chhatris, stepped terraces, museum/palace interior arches and benches, and Sunset Point crowd infrastructure.
2. **Stacked Multi-Storey Urban Architecture (`c5_9`–`c7_11`):** Upgraded ground-only boxes into multi-layered Jaipur building stacks (ground-floor masonry/shopfronts + stacked upper storeys + cantilevered balconies/chajjas + rooftop Sintex water tanks, AC condensers, solar panels, and mumties), all resting cleanly on lower AABBs (`G3a = 0`, `G3b = 0`).
3. **Street-Level Life & Bazaar Texture:** Added 918 signage boards, 619 shop awnings/tarps/cloth canopies, 573 streetlamps/lanterns, 539 parked vehicles/autos/two-wheelers, 522 market stalls/carts, 325 furniture pieces, 192 interior arches, and 1,807 Aravalli scrub & urban neem/bougainvillea trees.
4. **Authored Dossier & Specific `why` Reasoning:** Every placement carries a specific, non-templated `why` referencing its street, mohalla, architectural role, or topographic position — zero G5 or G6 warnings.
5. **Upgraded True-3D Shaded QA Renders:** Replaced Pass 1 flat rectangles with 6-face oriented-box Lambertian shaded perspective renders (`day`, `golden`, `night`) with terrain raymarching, atmospheric haze, layered tree canopies, and emissive night glow halos, plus a high-res hillshaded topographic overview.

---

## 3. Placement Breakdown

### By Category (28,985 total across 16 catalog families)

| Category | Count | Share | Primary Role in Z14 |
|---|---:|---:|---|
| `rooftop` | 10,899 | 37.6% | Multi-storey residential/commercial volumes, mumties, water tanks, solar, ACs |
| `roads` | 5,755 | 19.9% | 100% polyline coverage (asphalt arterials, paved gullies, cobble fort approach) |
| `stairs_balconies` | 2,555 | 8.8% | Cantilevered lived-in balconies, railings, foothill terrace steps |
| `heritage` | 2,116 | 7.3% | Fort ramparts, merlons, bastions, chhatris, Madhavendra Bhawan, Wax Museum, masjids |
| `vegetation` | 1,807 | 6.2% | Aravalli dhok/acacia ridge scrub, neem/peepal avenue trees, courtyard bougainvillea |
| `walls_gates` | 1,416 | 4.9% | Compound boundary walls, sandstone retaining walls, mohalla gates |
| `signage` | 918 | 3.2% | Bazaar shop boards, traffic/fort directional signs, landmark plaques |
| `soft_cloth` | 619 | 2.1% | Corrugated/fabric shop awnings, chai tapri tarps, courtyard shamianas |
| `lights` | 573 | 2.0% | Arterial sodium streetlamps, fort parapet lanterns, shopfront fixtures |
| `vehicles` | 539 | 1.9% | Auto-rickshaws, two-wheelers, parked cars, Sunset Point tourist parking |
| `market` | 522 | 1.8% | Chai tapris, vegetable/fruit handcarts, kirana stalls, fort vendor kiosks |
| `street` | 404 | 1.4% | Benches, bollards, dustbins, telescope stands, roadside shrines |
| `furniture` | 325 | 1.1% | Padao terrace tables, chai seating, museum/courtyard benches |
| `interior_arch` | 192 | 0.7% | Madhavendra Bhawan & Wax Museum hall arches, open-bay shop interiors |
| `doors` | 177 | 0.6% | Haveli carved doors, rolling shop shutters, fort sally gates |
| `power_infra` | 168 | 0.6% | Electric poles, transformers, rooftop BTS masts |
| **Total** | **28,985** | **100.0%** | **100% verified against `public/assets/objects/index.json`** |

### Per-Chunk Summary (15 Chunks)

| Chunk | District / Character | Placements | Building Coverage | Road Coverage | QA Status |
|---|---|---:|---:|---:|---|
| `c5_9` | Firdaus Masjid Rd & Sanjay Nagar | 3,422 | 100.0% (595/595) | 100% (791/791) | OK |
| `c5_10` | Vidyadhar Nagar Rd North | 2,817 | 100.0% (462/462) | 100% (733/733) | OK |
| `c5_11` | Vidyadhar Nagar Rd South / Science Park Border | 2,567 | 100.0% (386/386) | 100% (756/756) | OK |
| `c6_9` | 90 Feet Rd & Bilal Masjid Bazaar | 3,077 | 99.6% (713/716) | 100% (1005/1005) | WARN (3 G2) |
| `c6_10` | Central Shastri Nagar Residential Fabric | 2,868 | 99.6% (697/700) | 100% (883/883) | WARN (3 G2) |
| `c6_11` | South Shastri Nagar / Headgevar Border | 2,833 | 100.0% (598/598) | 100% (775/775) | OK |
| `c7_9` | North Foothill Mohalla & Escarpment | 878 | 97.7% (217/222) | 100% (83/83) | WARN (5 G2) |
| `c7_10` | Mid Foothill Cascade & Bhatta Basti East | 2,542 | 98.4% (801/814) | 100% (482/482) | WARN (13 G2) |
| `c7_11` | Nahri Ka Naka & South Foothill Lanes | 3,020 | 99.7% (977/980) | 100% (733/733) | WARN (3 G2) |
| `c8_9` | North Aravalli Ridge Scrub Slope | 375 | 100.0% (1/1) | — | OK |
| `c8_10` | Western Fort Escarpment & Upper Slope | 564 | 100.0% (116/116) | 100% (78/78) | OK |
| `c8_11` | **Hero:** Sunset Point & Kali Burj Terrace | 1,406 | 100.0% (409/409) | 100% (159/159) | OK |
| `c9_9` | North Fort Rampart Loop & Bastions | 456 | 100.0% (31/31) | 100% (46/46) | OK |
| `c9_10` | **Hero:** Jaipur Wax Museum & West Rampart | 872 | 100.0% (80/80) | 100% (180/180) | OK |
| `c9_11` | **Hero:** Nahargarh Fort & Madhavendra Bhawan | 1,288 | 100.0% (184/184) | 100% (171/171) | OK |
| **Zone Total** | **15 Chunks (Z14)** | **28,985** | **99.57% (6,267/6,294)** | **100.0% (6,875/6,875)** | **PASS (0 errors)** |

---

## 4. QA Gates & Build Verification

### `python3 tools/part2/qa_zones.py --zone z14`

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        27
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
28985 placements — PASS (0 errors), 27 warning(s)
```

- The 27 non-blocking `G2` warnings are deliberate, dossier-documented micro-courtyard / narrow-lane clearances (0.43% of the 6,294 procedural base) where dense foothill footprints overlapped roads or steep escarpment ledges.
- All `G6` handmade heuristic checks (variant runs, coordinate columns, arithmetic-pitch grids, templated `why` strings) pass with **0 errors and 0 warnings**.

### Build & Typecheck Note

- **TypeScript (`npx tsc --noEmit`):** Exit 0, zero errors. No engine, worker, loader, or catalog index files were modified.
- **`npm run build` VM Limitation:** The execution container ships Node.js `v18.20.4`, while `next@16.5.1` requires Node `>=20.9.0`, so `next build` exits immediately with a Node version check error before compiling. Because this PR touches strictly data/QA/report files under `public/world/part2/z14/**`, `research/qa/part2-z14/**`, and `fleet/reports/part2-z14-report.md`, CI with Node 20+ should run `npm run build` cleanly.

---

## 5. Visual QA Captures (`research/qa/part2-z14/`)

All 12 perspective shots (4 locations × `day` / `golden` / `night`) + `z14_topographic_overview.png` + `capture-stats.json` were regenerated with the V2 true-3D Lambertian shaded renderer:

- `hero_c9_11_nahargarh_fort_{day,golden,night}.png` — 637 visible objects (Madhavendra Bhawan, crenellated ramparts, bastions, warm golden/night lanterns)
- `hero_c8_11_sunset_point_{day,golden,night}.png` — 191 visible objects (Kali Burj parapet terrace, viewpoints, chai stalls, ridge drop)
- `regular_c6_9_90feet_road_{day,golden,night}.png` — 1,632 visible objects (90 Feet Road bazaar corridor, Bilal Masjid, stacked shops, night streetlamp halos)
- `regular_c5_10_vidyadhar_road_{day,golden,night}.png` — 1,585 visible objects (Vidyadhar Nagar Road mixed-use fabric, shade trees, vehicles, signage)
- `z14_topographic_overview.png` — Full 2,000 m × 1,200 m Aravalli hillshade & contour map with all 28,985 placements and landmark markers
