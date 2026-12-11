# Part 2 — Work Order 14 Report: Z14 Nahargarh Fort & Jhotwara East (V3 Master Build)

**Zone:** `z14` (`public/world/part2/z14/`)
**Branch:** `part2/z14` (PR #49)
**Total Placements:** **52,819** across 15 chunks (`c5_9`–`c9_11`, 2,000 m × 1,200 m) — **3.57×** Pass 1 (14,781) and **1.82×** Pass 2 (28,985)
**Catalog Depth:** **1,151 unique catalog refs** spanning **all 22 real catalog categories** (100% verified against `public/assets/objects/index.json`)
**Building Coverage (G2):** **6,294 / 6,294 (100.0%)** — ZERO demolition warnings across all 15 chunks
**Road Coverage (G4):** **6,875 / 6,875 samples (100.0%)** — stitched across all 6 neighbor borders (`z10`, `z13`, `z15`, `z18`, `z19`, `z20`)
**QA Gate Status:** `python3 tools/part2/qa_zones.py --zone z14` → **PASS (exit 0, 0 errors, 0 warnings across G0–G6)**

---

## 1. Research & Real-World Grounding

All neighborhood, road, and landmark research is documented in `public/world/part2/z14/notes.md` and carried into `public/world/part2/z14/dossier.md` (64.9 KB) and per-placement `why` fields:

- **Nahargarh Fort & Madhavendra Bhawan (`c9_11`, `(-245.6, 473.4)`, elev. 209 m):** Continuous crenellated sandstone ramparts, corner bastions, domes/chhatris, Tadigate entry arch, Rang De Basanti stepwell (baori), Rajasthani cusped-arch & stone jaali windows, stained-glass jaali arches, furnished zenana palace interiors (bridal beds, brass bajots, Mughal cusped arches, wall lamps, marble/Kota courtyard floors), and Padao open-air RTDC cafe (tables, chai glasses, 19 kg LPG cylinder, stove, fairy lights).
- **Jaipur Wax Museum / Vishram Griha (`c9_10`, `(-206.4, 277.0)`):** Multi-hall heritage museum composition featuring a full **Sheesh Mahal mirror-work gallery** (`glass.mirror.antique.arch.a`, framed mirrors, green-veined marble floors, carved teak/stone portals, kandil chandeliers, courtyard seating), linked to the western cliff rampart and northern fort perimeter bastions (`c9_9`).
- **Sunset Point & Kali Burj (`c8_11`, `(-485.7, 675.0)`):** Stone parapet terrace, viewpoint binoculars, heritage chhatri lamp posts, festive fairy lights, police crowd barriers, tourist two-wheeler/SUV/auto parking, and the authentic sunset-point vendor scene (roasted bhutta corn carts, chai tapris, golgappa/chaat, kulfi, ice cream, and peanut carts equipped with 14 kg LPG cylinders, 2-burner steel stoves, steel baltis, and chai glass trays).
- **Real Arterial Corridors & Foothill Mohallas (`c5_9`–`c7_11`):**
  - **90 Feet Road (`c6_9`):** Commercial bazaar anchored by **Bilal Masjid** (minarets, pointed Mughal jaali arches, stained glass, marble courtyard, festive entry arch), flanked by glass shopfronts, open-bay furnished shops & dhabas, 11 kV/LT overhead bazaar power webs, festive fairy lights, CCTV cameras, and jalebi/paan/sugarcane/bangle carts.
  - **Firdaus Masjid Road (`c5_9`, `c6_9`):** Dense Sanjay Nagar / Bhatta Basti corridor anchored by **Firdaus Masjid**, kirana/textile shops, paan kiosks, bicycle bread carts, handpumps, and alley PCC power webs.
  - **Vidyadhar Nagar Road (`c5_9`–`c5_11`, `c6_11`):** Western Jhotwara East arterial leading to **Regional Science Centre (`z18`)** and **Headgevar Circle (`z19`)**, lined with glass-front showrooms, dhabas, compact substations, street hoardings, and stacked residential blocks.
  - **Bhatta Basti East & Nahri Ka Naka Foothill Cascade (`c7_9`–`c7_11`):** 100.0% footprint coverage (all 21 remaining V2 clearances resolved) with lived-in Jaipur facade grit: barred/shuttered/jaali windows, window ACs with cages & drip hoses, gali utility walls, leaking AC bundles, monsoon downpipes, overflow tank stains, jugaad electric corners, rooftop sky clutter, rising damp/efflorescence overlays, and wayside shrines.

---

## 2. Placement Breakdown

### By Category (52,819 total across all 22 real catalog categories — 1,151 unique refs)

| Category | Count | Share | Role in Z14 |
|---|---:|---:|---|
| `rooftop` | 10,924 | 20.7% | Multi-storey residential/commercial volumes, mumties, water tanks, solar, ACs |
| `roads` | 5,755 | 10.9% | 100% polyline coverage (asphalt arterials, paved gullies, cobble fort approach) |
| `windows` | 4,952 | 9.4% | Cusped Rajasthani & Mughal arches, stone/concrete jaalis, bar grilles, shutters, window ACs |
| `micro_details` | 3,780 | 7.2% | Gali utility walls, bazaar fixtures, leaking ACs, monsoon downpipes, jugaad electrics, CCTV, doorbells |
| `theme` | 3,464 | 6.6% | Marble/Kota/terrazzo/cobble/paver floors + rising damp, moss, salt efflorescence, hairline crack overlays |
| `stairs_balconies` | 2,555 | 4.8% | Cantilevered lived-in balconies, railings, foothill terrace steps |
| `vegetation` | 2,476 | 4.7% | Aravalli dhok/acacia ridge scrub, neem/peepal avenue trees, courtyard bougainvillea |
| `heritage` | 2,423 | 4.6% | Fort ramparts, merlons, bastions, chhatris, jharokhas, baori, Madhavendra Bhawan, Wax Museum, masjids |
| `doors` | 2,297 | 4.3% | Carved stone/wood frames, painted/laminate flush doors, Ganesh/Om decals, brass knockers, shutters |
| `lights` | 2,106 | 4.0% | Cobra/heritage chhatri posts, bazaar fairy lights, festive gate arches, brass lanterns, kandils, diyas |
| `decor` | 1,600 | 3.0% | Ceiling fans, wall/table lamps, LED TVs, appliances, speakers inside shops, palace & museum interiors |
| `street` | 1,447 | 2.7% | Viewing benches, police barriers, handpumps, taps, wayside shrines, hoardings, traffic signs |
| `glass` | 1,426 | 2.7% | Glass shopfronts, Sheesh Mahal antique arched mirrors, stained-glass jaalis, chai glasses, sharbat rows |
| `walls_gates` | 1,417 | 2.7% | Compound boundary walls, sandstone retaining walls, mohalla gates |
| `furniture` | 1,356 | 2.6% | Palace beds & bajots, steel almirahs, museum benches, Padao terrace & dhaba seating |
| `kitchen_bath` | 1,113 | 2.1% | 14 kg / 19 kg LPG cylinders, 2-burner steel stoves, dhaba basins, steel baltis at chai tapris & dhabas |
| `signage` | 918 | 1.7% | Bilingual shop boards, fort directional signage, landmark plaques |
| `market` | 793 | 1.5% | Chai tapris, bhutta corn carts, golgappa/chaat, kulfi, jalebi, paan kiosks, sugarcane, flower & bangle carts |
| `soft_cloth` | 619 | 1.2% | Corrugated/fabric shop awnings, chai tapri tarps, courtyard shamianas |
| `vehicles` | 577 | 1.1% | Auto-rickshaws, two-wheelers, parked cars/SUVs, Sunset Point tourist parking |
| `power_infra` | 520 | 1.0% | Overhead alley PCC webs, 11 kV/LT bazaar spans, wood heritage drops, 100 kVA pole & compact substations |
| `interior_arch` | 301 | 0.6% | Mughal cusped arcades, haveli alcoves, carved teak & RCC beams in palace, museum & open-bay shops |
| **Total** | **52,819** | **100.0%** | **1,151 unique refs across all 22 real catalog categories** |

### Per-Chunk Summary (15 Chunks — 100.0% Building & Road Coverage)

| Chunk | District / Character | Placements | Building Coverage | Road Coverage | QA Status |
|---|---|---:|---:|---:|---|
| `c5_9` | Firdaus Masjid Rd & Sanjay Nagar | 5,836 | 100.0% (595/595) | 100% (791/791) | OK |
| `c5_10` | Vidyadhar Nagar Rd North | 5,044 | 100.0% (462/462) | 100% (733/733) | OK |
| `c5_11` | Vidyadhar Nagar Rd South / Science Park Border | 4,529 | 100.0% (386/386) | 100% (756/756) | OK |
| `c6_9` | 90 Feet Rd & Bilal Masjid Bazaar | 4,921 | 100.0% (716/716) | 100% (1005/1005) | OK |
| `c6_10` | Central Shastri Nagar Residential Fabric | 4,589 | 100.0% (700/700) | 100% (883/883) | OK |
| `c6_11` | South Shastri Nagar / Headgevar Border | 4,524 | 100.0% (598/598) | 100% (775/775) | OK |
| `c7_9` | North Foothill Mohalla & Escarpment | 2,043 | 100.0% (222/222) | 100% (83/83) | OK |
| `c7_10` | Mid Foothill Cascade & Bhatta Basti East | 4,785 | 100.0% (814/814) | 100% (482/482) | OK |
| `c7_11` | Nahri Ka Naka & South Foothill Lanes | 5,498 | 100.0% (980/980) | 100% (733/733) | OK |
| `c8_9` | North Aravalli Ridge Scrub Slope | 819 | 100.0% (1/1) | — | OK |
| `c8_10` | Western Fort Escarpment & Upper Slope | 1,393 | 100.0% (116/116) | 100% (78/78) | OK |
| `c8_11` | **Hero:** Sunset Point & Kali Burj Terrace | 2,999 | 100.0% (409/409) | 100% (159/159) | OK |
| `c9_9` | North Fort Rampart Loop & Bastions | 1,325 | 100.0% (31/31) | 100% (46/46) | OK |
| `c9_10` | **Hero:** Jaipur Wax Museum & Sheesh Mahal | 1,957 | 100.0% (80/80) | 100% (180/180) | OK |
| `c9_11` | **Hero:** Nahargarh Fort & Madhavendra Bhawan | 2,557 | 100.0% (184/184) | 100% (171/171) | OK |
| **Zone Total** | **15 Chunks (Z14)** | **52,819** | **100.0% (6,294/6,294)** | **100.0% (6,875/6,875)** | **PASS (0 errors, 0 warnings)** |

---

## 3. QA Gates & Build Verification

### `python3 tools/part2/qa_zones.py --zone z14`

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
52819 placements — PASS (0 errors), 0 warning(s)
```

### Build & Typecheck Note

- **TypeScript (`npx tsc --noEmit`):** Exit 0, zero errors. No engine, worker, loader, or shared catalog index files were modified.
- **`npm run build` VM Limitation:** The execution container ships Node.js `v18.20.4`, while `next@16.5.1` requires Node `>=20.9.0`, so `next build` exits immediately with a Node version error before compiling. Because this PR touches strictly data/QA/report files under `public/world/part2/z14/**`, `research/qa/part2-z14/**`, and `fleet/reports/part2-z14-report.md`, CI with Node 20+ should run `npm run build` cleanly.

---

## 4. Visual QA Captures (`research/qa/part2-z14/`)

All 12 perspective shots (4 locations × `day` / `golden` / `night`) + `z14_topographic_overview.png` (1.18 MB) + `capture-stats.json` were regenerated for the 52,819-placement V3 build:

- `hero_c9_11_nahargarh_fort_{day,golden,night}.png` — 1,745 visible objects
- `hero_c8_11_sunset_point_{day,golden,night}.png` — 835 visible objects
- `regular_c6_9_90feet_road_{day,golden,night}.png` — 2,833 visible objects
- `regular_c5_10_vidyadhar_road_{day,golden,night}.png` — 2,763 visible objects
- `z14_topographic_overview.png` — Full 2,000 m × 1,200 m Aravalli hillshade & contour map with all 52,819 placements
