# Part 2 — Zone Z10 Report: Jhotwara West & Village Fringe

- **Zone:** `z10` — Jhotwara West & Village Fringe
- **Branch:** `part2/z10` (PR #52)
- **Owned Chunks (15):** `c5_6`, `c5_7`, `c5_8`, `c6_6`, `c6_7`, `c6_8`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`, `c9_6`, `c9_7`, `c9_8` (`x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`)
- **Total Placements:** **21,047** across **514** unique catalog references covering **ALL 22 placeable catalog categories** (100% catalog-first)
- **Building Coverage:** **2,560 / 2,560 (100.0% — zero demolitions across all 15 chunks)**
- **Road Coverage:** **100.0%** (`1,936 / 1,936` procedural road segments matched across all 8 road-bearing chunks)
- **Gate Status:** `python3 tools/part2/qa_zones.py --zone z10` → **PASS (0 errors, 2 non-blocking G6c warnings)** | `npm run build` → **PASS (exit 0)**

---

## 1. Real-World Grounding & Hero Micro-Dioramas

Projected through Jaipur's world transform (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`) to `26.946°–26.959° N, 75.804°–75.823° E` (`public/world/part2/z10/notes.md`), `z10` transitions across 127 m of elevation from Vidyadhar Nagar's eastern builder-flat colonies through Kishan Bagh's sand dunes and village dairy fringe up to Nahargarh's western fort ridge.

Six hand-crafted multi-piece hero micro-dioramas anchor the zone's real street identity (documented individually in `dossier.md`):
1. **Vidyadhar Nagar Sector 6–9 Gated Entry & Auto Stand (`c5_8` SW):** Boom barrier, auto-rickshaw shelter, JCTSL bus-stop pole, CCTV sign, morning chai tapri & Nilkamal stool.
2. **Shankar Colony Corner Hanuman Chabutra & Peepal Chowk (`c5_8` SE):** Brass bell archway, sandstone deep stambh, brass aarti thali, lit diya, cast-iron sitting bench, and India Mark-II handpump.
3. **Naya Khera Coaching Chowk (`c5_7` central):** JVVNL 250kVA plinth transformer + HV danger plate, JEE/NEET textbook stall, coaching poster wall, student chai tapri & wooden bench.
4. **Jagdamba Colony Builder-Flat Construction Plot (`c5_7` N):** Cement-bag barricades, corner municipal dalao waste bay, and PCC kunda power-drop web.
5. **Vivekanand Colony Bazaar & Auto Stand (`c6_8` W):** Covered auto-stand shelter, colony bus route board, fruit bicycle cart, and bazaar handpump.
6. **Papad Ke Hanuman Ji Approach Roadside Shrine (`c6_7`):** Brass bell archway, tall sandstone deep stambh, amalaka-kalash finial, brass aarti thali, clay diya row, and pilgrim handpump — paired with the **Nahargarh Western Ridge Bastions (`c7_8`, `c8_7`, `c9_7`)**, **Hillside Caretaker Hamlet (`c8_8`)**, and **Hero 4-Pillar Lookout Chhatri (`c9_8`)**.

---

## 2. Placement Breakdown (21,047 total | 514 unique refs | 22/22 categories)

### By Chunk (100.0% building & road coverage on every chunk)

| Chunk | Placements | Buildings Covered | Road Coverage |
| :--- | ---: | :--- | :--- |
| `c5_6` | 220 | 2 / 2 (100.0%) | 18 / 18 (100%) |
| `c5_7` | 5,714 | 759 / 759 (100.0%) | 388 / 388 (100%) |
| `c5_8` | 8,078 | 1,098 / 1,098 (100.0%) | 956 / 956 (100%) |
| `c6_6` | 190 | — | — |
| `c6_7` | 288 | 7 / 7 (100.0%) | 64 / 64 (100%) |
| `c6_8` | 4,699 | 688 / 688 (100.0%) | 419 / 419 (100%) |
| `c7_6` | 193 | — | — |
| `c7_7` | 190 | — | — |
| `c7_8` | 192 | 1 / 1 (100.0%) | — |
| `c8_6` | 192 | — | — |
| `c8_7` | 194 | 1 / 1 (100.0%) | — |
| `c8_8` | 203 | 2 / 2 (100.0%) | — |
| `c9_6` | 200 | — | 11 / 11 (100%) |
| `c9_7` | 247 | 1 / 1 (100.0%) | 36 / 36 (100%) |
| `c9_8` | 247 | 1 / 1 (100.0%) | 44 / 44 (100%) |
| **Total** | **21,047** | **2,560 / 2,560 (100.0%)** | **1,936 / 1,936 (100%)** |

### By Catalog Category (All 22 placeable categories)

| Category | Count | Category | Count |
| :--- | ---: | :--- | ---: |
| `theme` (walls, terrace roofs, awnings) | 7,537 | `kitchen_bath` (atta drums, barnis, brooms) | 208 |
| `vegetation` (trees, bushes, rocks, potted) | 3,031 | `interior_arch` (Kota steps, IPS floors, columns) | 197 |
| `walls_gates` (shutters, gates, coping, walls) | 2,462 | `doors` (deodar, Jaipur panel, flush, barn) | 183 |
| `rooftop` (mumties, Sintex, solar, AC, DTH) | 2,325 | `lights` (colony LED, ridge hex lanterns, diyas) | 135 |
| `roads` (gali lanes, ridge road, markings) | 1,948 | `furniture` (coaching desks/chairs, charpais) | 132 |
| `stairs_balconies` (balconies, chajjas, jali) | 869 | `glass` (bakery & retail display showcases) | 99 |
| `windows` (casement, security grills, shutters) | 465 | `power_infra` (250kVA DTs, kunda webs, 5G sectors) | 97 |
| `market` (counters, galla, bori piles, tapris) | 427 | `soft_cloth` (car covers, laundry clotheslines) | 30 |
| `signage` (kirana/coaching boards, posters, reg) | 329 | `street` (dalao waste, handpumps, shelters, booms) | 29 |
| `vehicles` (Activas, Splendors, autos, carts) | 296 | `heritage` (chhatri, fort bastions, bell frames) | 10 |
| `micro_details` (downpipes, CCTV, bollards) | 235 | `decor` (brass devotional aarti thalis) | 3 |

---

## 3. Gate, Build & Visual QA Verification

- **`python3 tools/part2/qa_zones.py --zone z10`:** **PASS (0 errors, 2 warnings)** — `G0=0/0`, `G1=0/0`, `G2=0/0 (100.0% coverage)`, `G3=0/0`, `G4=0/0 (100% roads)`, `G5=0/0`, `G6=0/0` (only 2 minor colony-edge G6c warnings across 21,047 placements).
- **`npm run build`:** **PASS (exit 0)** on Node `v20.19.0`.
- **Visual QA (`research/qa/part2-z10/` — 18 captures):** 16 WebGL `/objectlab` renders (`day`/`golden`/`night`, 1280×720, LOD 0 + bbox) + 2 high-resolution spatial QA plates (`17-z10-zone-master-map.png`, `18-c5_8-c5_7-street-fabric-zoom.png`), indexed in `capture-stats.json`.
- **Border Road Stitching:** Flush endpoints on all 4 borders — West (`x = -2000` → `z09`/`z13`, 47 segs), South (`z = -400` → `z14`, 66 segs), East (`x = 0` → `z11`/`z15`, 6 segs), North (`z = -1600` → `z06`, 2 segs).
