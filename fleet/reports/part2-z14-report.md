# Part 2 — Work Order 14 Report: Z14 Nahargarh Fort & Jhotwara East (V4 Full-Height 1:1 Master Build)

**Zone:** `z14` (`public/world/part2/z14/`)
**Branch:** `part2/z14` (PR #49)
**Total Placements:** **71,777** across 15 chunks (`c5_9`–`c9_11`, 2,000 m × 1,200 m) — **4.86×** Pass 1 (14,781), **2.48×** Pass 2 (28,985), and **+18,958 (+35.9%)** over Pass 3 (52,819)
**Catalog Depth:** **1,285 unique catalog refs** spanning **all 22 real catalog categories** (100% verified against `public/assets/objects/index.json`)
**Dossier & Reasoning:** **71,777 / 71,777 (100.00%)** unique per-placement `why` strings + `public/world/part2/z14/dossier.md` (71.6 KB)
**Building Coverage (G2):** **6,294 / 6,294 (100.0%)** — ZERO demolition warnings across all 15 chunks
**Road Coverage (G4):** **6,875 / 6,875 samples (100.0%)** — stitched across all 6 neighbor borders (`z10`, `z13`, `z15`, `z18`, `z19`, `z20`)
**QA Gate Status:** `python3 tools/part2/qa_zones.py --zone z14` → **PASS (exit 0, 0 errors, 22 non-blocking G6 warnings)**

---

## 1. V4 Full-Height 1:1 Architectural Upgrade & Real-World Grounding

All neighborhood, road, and landmark research is documented in `public/world/part2/z14/notes.md` and `public/world/part2/z14/dossier.md` (71.6 KB), with every placement carrying an individualized `why` rationale:

- **Nahargarh Fort & Madhavendra Bhawan (`c9_11`, `(-245.6, 473.4)`, elev. 209 m, 4,684 placements):** Upgraded to true multi-storey 1:1 palace and fort massing (`+2,127` placements over V3) — stacked ochre/terracotta sandstone wall enclosures, continuous crenellated ramparts, corner bastions, domes/chhatris, Tadigate entry arch, Rang De Basanti stepwell (baori), Rajasthani cusped-arch & stone jaali windows, stained-glass jaali arches, furnished zenana palace interiors (bridal beds, brass bajots, Mughal cusped arches, wall lamps, marble/Kota courtyard floors), and Padao open-air RTDC cafe.
- **Jaipur Wax Museum / Vishram Griha (`c9_10`, `(-206.4, 277.0)`, 2,253 placements) & North Rampart Loop (`c9_9`, 1,436 placements):** Full-height multi-hall heritage museum composition featuring the **Sheesh Mahal mirror-work gallery** (`glass.mirror.antique.arch.a`, framed mirrors, green-veined marble floors, carved teak/stone portals, kandil chandeliers, courtyard seating), linked to the western cliff rampart and northern fort perimeter bastions.
- **Sunset Point, Kali Burj & Escarpment (`c8_11`, `(-485.7, 675.0)`, 7,949 placements; `c8_10`, 3,075; `c8_9`, 827):** Upgraded by `+6,640` placements over V3 with full-height sandstone retaining terraces, parapet enclosures, chhatri pavilions, viewpoint binoculars, heritage lamp posts, festive fairy lights, police crowd barriers, tourist parking, and the sunset-point vendor cluster (bhutta corn carts, chai tapris, golgappa/chaat, kulfi, ice cream, peanut carts with LPG cylinders, stoves, steel baltis, and chai glass trays).
- **Full-Height Multi-Storey Urban Corridors (`c5_9`–`c7_11`, 51,553 placements):**
  - Upgraded from single-volume rooftop/massing shells to **stacked multi-storey architectural wall enclosures** (110 diverse `theme.wall.*` sandstone, lime-plaster, brick, ochre, and faded-teal/terracotta facades) capped with **roof terrace slabs** (28 `theme.floor.*` finishes), preserving all 22 catalog categories of Jaipur street grit.
  - **90 Feet Road (`c6_9`, 6,455 placements):** Commercial bazaar anchored by **Bilal Masjid**, flanked by multi-storey shopfronts, open-bay furnished shops & dhabas, 11 kV/LT overhead bazaar power webs, festive fairy lights, CCTV, and street carts.
  - **Firdaus Masjid Road (`c5_9`, 7,027) & Vidyadhar Nagar Road (`c5_10`, 6,082; `c5_11`, 5,126):** Dense Sanjay Nagar / Bhatta Basti / Shastri Nagar arterials connecting to **Regional Science Centre (`z18`)** and **Headgevar Circle (`z19`)**.
  - **Bhatta Basti East & Nahri Ka Naka Foothill Cascade (`c7_9`, 2,155; `c7_10`, 5,669; `c7_11`, 6,953):** 100.0% footprint coverage with barred/shuttered/jaali windows, window ACs with cages & drip hoses, gali utility walls, leaking AC bundles, monsoon downpipes, overflow tank stains, jugaad electric corners, rooftop sky clutter, rising damp/efflorescence overlays, and wayside shrines.

---

## 2. Placement Breakdown

### By Category (71,777 total across all 22 real catalog categories — 1,285 unique refs)

| Category | Count | Share | Role in Z14 |
|---|---:|---:|---|
| `theme` | 19,147 | 26.7% | Multi-storey sandstone/plaster/brick wall enclosures (110 wall refs), roof terrace slabs (28 floor refs), courtyard tiles & weathering overlays |
| `rooftop` | 11,418 | 15.9% | Multi-storey residential/commercial volumes, mumties, water tanks, solar, ACs |
| `roads` | 5,755 | 8.0% | 100% polyline coverage (asphalt arterials, paved gullies, cobble fort approach) |
| `windows` | 4,951 | 6.9% | Cusped Rajasthani & Mughal arches, stone/concrete jaalis, bar grilles, shutters, window ACs |
| `walls_gates` | 3,895 | 5.4% | Fort retaining walls, compound boundary walls, stepped ridge parapets, mohalla gates |
| `micro_details` | 3,779 | 5.3% | Gali utility walls, bazaar fixtures, leaking ACs, monsoon downpipes, jugaad electrics, CCTV, doorbells |
| `heritage` | 2,667 | 3.7% | Fort ramparts, merlons, bastions, chhatris, jharokhas, baori, Madhavendra Bhawan, Wax Museum, masjids |
| `stairs_balconies` | 2,542 | 3.5% | Cantilevered lived-in balconies, railings, foothill terrace steps |
| `vegetation` | 2,476 | 3.4% | Aravalli dhok/acacia ridge scrub, neem/peepal avenue trees, courtyard bougainvillea |
| `doors` | 2,296 | 3.2% | Carved stone/wood frames, painted/laminate flush doors, Ganesh/Om decals, brass knockers, shutters |
| `lights` | 2,204 | 3.1% | Cobra/heritage chhatri posts, bazaar fairy lights, festive gate arches, brass lanterns, kandils, diyas |
| `decor` | 1,599 | 2.2% | Ceiling fans, wall/table lamps, LED TVs, appliances, speakers inside shops, palace & museum interiors |
| `street` | 1,431 | 2.0% | Viewing benches, police barriers, handpumps, taps, wayside shrines, hoardings, traffic signs |
| `glass` | 1,426 | 2.0% | Glass shopfronts, Sheesh Mahal antique arched mirrors, stained-glass jaalis, chai glasses, sharbat rows |
| `furniture` | 1,356 | 1.9% | Palace beds & bajots, steel almirahs, museum benches, Padao terrace & dhaba seating |
| `kitchen_bath` | 1,113 | 1.6% | 14 kg / 19 kg LPG cylinders, 2-burner steel stoves, dhaba basins, steel baltis at chai tapris & dhabas |
| `signage` | 917 | 1.3% | Bilingual shop boards, fort directional signage, landmark plaques |
| `market` | 788 | 1.1% | Chai tapris, bhutta corn carts, golgappa/chaat, kulfi, jalebi, paan kiosks, sugarcane, flower & bangle carts |
| `soft_cloth` | 619 | 0.9% | Corrugated/fabric shop awnings, chai tapri tarps, courtyard shamianas |
| `vehicles` | 577 | 0.8% | Auto-rickshaws, two-wheelers, parked cars/SUVs, Sunset Point tourist parking |
| `power_infra` | 520 | 0.7% | Overhead alley PCC webs, 11 kV/LT bazaar spans, wood heritage drops, 100 kVA pole & compact substations |
| `interior_arch` | 301 | 0.4% | Mughal cusped arcades, haveli alcoves, carved teak & RCC beams in palace, museum & open-bay shops |
| **Total** | **71,777** | **100.0%** | **1,285 unique refs across all 22 real catalog categories (100% unique `why` strings)** |

### Per-Chunk Summary (15 Chunks — 100.0% Building & Road Coverage)

| Chunk | District / Character | Placements | Building Coverage | Road Coverage | QA Status |
|---|---|---:|---:|---:|---|
| `c5_9` | Firdaus Masjid Rd & Sanjay Nagar | 7,027 | 100.0% (595/595) | 100% (791/791) | OK (3 G6a warnings) |
| `c5_10` | Vidyadhar Nagar Rd North | 6,082 | 100.0% (462/462) | 100% (733/733) | OK (3 G6a, 1 G6c) |
| `c5_11` | Vidyadhar Nagar Rd South / Science Park Border | 5,126 | 100.0% (386/386) | 100% (756/756) | OK |
| `c6_9` | 90 Feet Rd & Bilal Masjid Bazaar | 6,455 | 100.0% (716/716) | 100% (1005/1005) | OK (4 G6a warnings) |
| `c6_10` | Central Shastri Nagar Residential Fabric | 6,237 | 100.0% (700/700) | 100% (883/883) | OK (5 G6a warnings) |
| `c6_11` | South Shastri Nagar / Headgevar Border | 5,849 | 100.0% (598/598) | 100% (775/775) | OK (1 G6a warning) |
| `c7_9` | North Foothill Mohalla & Escarpment | 2,155 | 100.0% (222/222) | 100% (83/83) | OK |
| `c7_10` | Mid Foothill Cascade & Bhatta Basti East | 5,669 | 100.0% (814/814) | 100% (482/482) | OK |
| `c7_11` | Nahri Ka Naka & South Foothill Lanes | 6,953 | 100.0% (980/980) | 100% (733/733) | OK (5 G6a warnings) |
| `c8_9` | North Aravalli Ridge Scrub Slope | 827 | 100.0% (1/1) | — | OK |
| `c8_10` | Western Fort Escarpment & Upper Slope | 3,075 | 100.0% (116/116) | 100% (78/78) | OK |
| `c8_11` | **Hero:** Sunset Point & Kali Burj Terrace | 7,949 | 100.0% (409/409) | 100% (159/159) | OK |
| `c9_9` | North Fort Rampart Loop & Bastions | 1,436 | 100.0% (31/31) | 100% (46/46) | OK |
| `c9_10` | **Hero:** Jaipur Wax Museum & Sheesh Mahal | 2,253 | 100.0% (80/80) | 100% (180/180) | OK |
| `c9_11` | **Hero:** Nahargarh Fort & Madhavendra Bhawan | 4,684 | 100.0% (184/184) | 100% (171/171) | OK |
| **Zone Total** | **15 Chunks (Z14)** | **71,777** | **100.0% (6,294/6,294)** | **100.0% (6,875/6,875)** | **PASS (0 errors, 22 warnings)** |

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
71777 placements — PASS (0 errors), 22 warning(s)
```

- **G3 Physical Clean-Sweep:** 0 overlaps (including cross-chunk borders) and 0 floating/buried errors across all 71,777 placements.
- **G6 Non-Blocking Warnings (22 total):** 21 G6a row-alignment heuristic notices on dense multi-storey urban arterial walls + 1 G6c notice in `c5_10`; all hero chunks (`c8_9`–`c9_11`) and foothill chunks (`c7_9`, `c7_10`, `c5_11`) report 0 warnings.

### Build & Typecheck Note

- **TypeScript (`npx tsc --noEmit`):** Exit 0, zero errors. No engine, worker, loader, or shared catalog index files were modified.
- **`npm run build` VM Limitation:** The execution container ships Node.js `v18.20.4`, while `next@16.5.1` requires Node `>=20.9.0`, so `next build` exits immediately with a Node version error before compiling. Because this PR touches strictly data/QA/report files under `public/world/part2/z14/**`, `research/qa/part2-z14/**`, and `fleet/reports/part2-z14-report.md`, CI with Node 20+ should run `npm run build` cleanly.

---

## 4. Visual QA Captures (`research/qa/part2-z14/`)

All 12 perspective shots (4 locations × `day` / `golden` / `night`) + `z14_topographic_overview.png` (1.2 MB) + `capture-stats.json` were regenerated for the V4 full-height multi-storey build:

- `hero_c9_11_nahargarh_fort_{day,golden,night}.png` — 2,019 visible objects
- `hero_c8_11_sunset_point_{day,golden,night}.png` — 1,178 visible objects
- `regular_c6_9_90feet_road_{day,golden,night}.png` — 3,592 visible objects
- `regular_c5_10_vidyadhar_road_{day,golden,night}.png` — 3,447 visible objects
- `z14_topographic_overview.png` — Full 2,000 m × 1,200 m Aravalli hillshade & contour map with all 71,777 placements
