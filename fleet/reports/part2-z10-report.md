# Part 2 — Zone Z10 Report: Jhotwara West & Village Fringe

- **Zone:** `z10` — Jhotwara West & Village Fringe
- **Branch:** `part2/z10` (PR #52)
- **Owned Chunks (15):** `c5_6`, `c5_7`, `c5_8`, `c6_6`, `c6_7`, `c6_8`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`, `c9_6`, `c9_7`, `c9_8` (`x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`)
- **Total Placements:** **22,803** across **653** unique catalog references spanning **ALL 22 placeable catalog categories**
- **Bespoke Catalog Extension (`public/assets/objects/catalog/handmade_z10/`):** **4** hero recipes with LOD0/LOD1/LOD2 + multi-variant Jaipur PBR palettes (`qa_objects.py --category handmade_z10` → **PASS, 0 errors, 0 warnings**)
- **Building Coverage:** **2,560 / 2,560 (100.0% — zero demolitions across all 15 chunks)**
- **Road Coverage:** **100.0%** (`1,936 / 1,936` procedural road segments matched across all 8 road-bearing chunks)
- **Gate Status:** `qa_zones.py --zone z10` → **PASS (0 errors, 2 non-blocking G6c warnings)** | `qa_objects.py --category handmade_z10` → **PASS (0 errors, 0 warnings)** | `npm run build` → **PASS (exit 0)**

---

## 1. Bespoke `handmade_z10` Hero Recipes (SPEC §6)

Authored 4 Z10-native architectural recipes in `public/assets/objects/catalog/handmade_z10/` (without touching `index.json`, ready for merge regeneration):
1. `handmade_z10.flat.jhotwara_3fl_balcony` — 3-storey boxy Jhotwara RCC builder flat with recessed SS-glass balconies, ground shutter, chajja, mumty & black Sintex tank (`class:hero`, 208/72/48 tris, 4 variants).
2. `handmade_z10.shop.naya_khera_kirana` — Corner Naya Khera kirana & coaching shopfront with half-raised shutter, Kota plinth step, awning, flex fascia & interior counter (`class:detail`, 108/84/72 tris, 4 variants).
3. `handmade_z10.village.kishan_bagh_dairy_shed` — Kishan Bagh mud-and-brick cattle/fodder shed with corrugated GI tin roof & brick manger trough (`class:detail`, 96/60/60 tris, 3 variants).
4. `handmade_z10.shrine.jhotwara_hanuman_chabutra` — Corner Hanuman chabutra shrine with stepped sandstone plinth, sindoor-ochre alcove, brass kalash & bell (`class:detail`, 156/84/60 tris, 3 variants).

---

## 2. Placement Breakdown (22,803 total | 653 unique refs | 22/22 categories)

### By Chunk (100.0% building & road coverage on every chunk)

| Chunk | Placements | Buildings Covered | Road Coverage |
| :--- | ---: | :--- | :--- |
| `c5_6` | 220 | 2 / 2 (100.0%) | 18 / 18 (100%) |
| `c5_7` | 6,276 | 759 / 759 (100.0%) | 388 / 388 (100%) |
| `c5_8` | 8,753 | 1,098 / 1,098 (100.0%) | 956 / 956 (100%) |
| `c6_6` | 190 | — | — |
| `c6_7` | 288 | 7 / 7 (100.0%) | 64 / 64 (100%) |
| `c6_8` | 5,218 | 688 / 688 (100.0%) | 419 / 419 (100%) |
| `c7_6` | 193 | — | — |
| `c7_7` | 190 | — | — |
| `c7_8` | 192 | 1 / 1 (100.0%) | — |
| `c8_6` | 192 | — | — |
| `c8_7` | 194 | 1 / 1 (100.0%) | — |
| `c8_8` | 203 | 2 / 2 (100.0%) | — |
| `c9_6` | 200 | — | 11 / 11 (100%) |
| `c9_7` | 247 | 1 / 1 (100.0%) | 36 / 36 (100%) |
| `c9_8` | 247 | 1 / 1 (100.0%) | 44 / 44 (100%) |
| **Total** | **22,803** | **2,560 / 2,560 (100.0%)** | **1,936 / 1,936 (100%)** |

### By Catalog Category (All 22 placeable categories)

| Category | Count | Category | Count |
| :--- | ---: | :--- | ---: |
| `theme` (walls, terrace roofs, awnings) | 7,537 | `power_infra` (250kVA/100kVA DTs, kunda, ONT, 5G) | 334 |
| `vegetation` (trees, bushes, rocks, potted) | 3,031 | `signage` (kirana/coaching boards, posters, reg) | 329 |
| `walls_gates` (shutters, gates, coping, walls) | 2,462 | `decor` (coolers, lamps, devotional thalis) | 266 |
| `rooftop` (mumties, Sintex, solar, AC, DTH) | 2,325 | `soft_cloth` (clotheslines, curtains, car covers) | 231 |
| `roads` (gali lanes, ridge road, markings) | 1,948 | `kitchen_bath` (atta drums, barnis, brooms) | 208 |
| `stairs_balconies` (balconies, chajjas, jali) | 869 | `interior_arch` (Kota steps, IPS floors, columns) | 197 |
| `micro_details` (wear, downpipes, CCTV, vents) | 681 | `street` (dalao waste, handpumps, shelters, booms) | 195 |
| `windows` (casement, security grills, shutters) | 465 | `doors` (deodar, Jaipur panel, flush, barn) | 183 |
| `vehicles` (Activas, Splendors, autos, cars, carts) | 449 | `furniture` (coaching desks/chairs, charpais) | 132 |
| `market` (counters, galla, bori piles, tapris) | 427 | `glass` (bakery & retail display showcases) | 99 |
| `lights` (shop strips, bollards, LED, ridge hex) | 425 | `heritage` (chhatri, fort bastions, bell frames) | 10 |

---

## 3. Verification, Visual QA & Border Stitching

- **`python3 tools/objects/qa_objects.py --category handmade_z10`:** **PASS (0 errors, 0 warnings)**.
- **`python3 tools/part2/qa_zones.py --zone z10`:** **PASS (0 errors, 2 non-blocking G6c warnings)** — `G0=0/0`, `G1=0/0`, `G2=0/0`, `G3=0/0`, `G4=0/0`, `G5=0/0`, `G6a=0`, `G6b=0`.
- **`npm run build`:** **PASS (exit 0)**.
- **Visual QA (`research/qa/part2-z10/`):** 18 captures (16 WebGL `/objectlab` renders across `day`/`golden`/`night` + 2 spatial QA plates) indexed in `capture-stats.json`.
- **Border Road Stitching:** Flush endpoints on all 4 borders — West (`x = -2000` → `z09`/`z13`, 47 segs), South (`z = -400` → `z14`, 66 segs), East (`x = 0` → `z11`/`z15`, 6 segs), North (`z = -1600` → `z06`, 2 segs).
