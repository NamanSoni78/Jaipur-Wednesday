# Part 2 — Zone Z06 Report: Nahargarh Upper Ridge Forest

- **Zone:** `z06` — Nahargarh Upper Ridge Forest (`c5_3`–`c9_5`, 15 × 400 m chunks)
- **Branch / PR:** `part2/z06` (PR #47)
- **Total Placements:** **5,776** (upgraded **5.5×** from v1's 1,044 placements to true GTA-6 1:1 Aravalli forest density)
- **Procedural Building Coverage (G2):** **5 / 5 (100.0%)** — `c5_4 b0`, `c6_3 b0`, `c8_3 b0`, `c8_5 b0`, `c9_5 b0`
- **Road Polyline Coverage (G4):** **336 / 336 samples (100.0%)** across all 6 road-bearing chunks (`c5_4`, `c6_4`, `c7_4`, `c8_4`, `c8_5`, `c9_5`)
- **QA Gate Status (`qa_zones.py --zone z06`):** **PASS — 0 errors, 0 warnings** across G0–G6
- **Production Build (`npm run build`):** **PASS — exit 0**

## 1. Research & Real Geography (`public/world/part2/z06/notes.md`)
Z06 covers the 2.0 km × 1.2 km Aravalli ridge, valley gorge, and monsoon catchment forest directly west of Nahargarh Fort's ramparts:
- **Hathni Kund Trail & Dry Waterfall (`c5_4`→`c6_4`→`c7_4`→`c8_4`→`c8_5`→`c9_5`):** Real trekking corridor rising from `68 m` in the Beed Papad basin up to `205 m` at the West Ridge Watchtower and `172–190 m` on the Charan-Approach road.
- **5 Named Architectural Compounds (`b0` 100%):** Beed Papad West Forest Chowki (`c5_4`), Hathni Kund Valley Ashram & Hathuneshwar Mahadev (`c6_3`), Sikaar Oudi Rajput Hunting Pavilion (`c8_3`), Fortified Nahargarh West Ridge Watchtower (`c8_5`), and Charan-Approach Forest Rest Hut (`c9_5`).
- **3 Wayside Clearings:** Hathni Kund Dry Waterfall Cascade (`c6_3`), Wayside Sadhu Shrine Clearing (`c7_4`), and the 172 m Trail-Fork Shrine Plaza (`c9_5`).

## 2. Placement Breakdown by Category & Source

| Category | Count | Share |
|---|---:|---:|
| Trees (`vegetation.tree.*`, real `tr<i>` + snags) | 3,449 | 59.7% |
| Understory, Cacti, Agave, Grass & Flowerbeds | 1,121 | 19.4% |
| Aravalli Quartzite Crags & Dry Nalla Geology | 773 | 13.4% |
| Hathni Kund Trail Modules (`roads.*`) | 259 | 4.5% |
| Architecture, Interiors, Shrines, Fortifications, Vehicles & Props | 174 | 3.0% |
| **Total** | **5,776** | **100.0%** |

| Source Tag | Count |
|---|---:|
| `tr<i>` (real procedural canopy slots) | 3,069 |
| `new` (understory, geology, courtyards, interiors, shrines) | 2,402 |
| `rd<i>` (real road polylines) | 238 |
| `b<i>` (real building footprints) | 67 |

## 3. Per-Chunk Summary

| Chunk | Total | Trees | Understory | Rocks | Roads | Arch/Props |
|---|---:|---:|---:|---:|---:|---:|
| `c5_3` | **373** | 241 | 76 | 56 | 0 | 0 |
| `c5_4` | **432** | 222 | 67 | 45 | 43 | 55 |
| `c5_5` | **369** | 237 | 78 | 54 | 0 | 0 |
| `c6_3` | **411** | 233 | 73 | 63 | 0 | 42 |
| `c6_4` | **395** | 230 | 66 | 50 | 47 | 2 |
| `c6_5` | **369** | 228 | 80 | 61 | 0 | 0 |
| `c7_3` | **363** | 237 | 75 | 51 | 0 | 0 |
| `c7_4` | **391** | 232 | 68 | 49 | 32 | 10 |
| `c7_5` | **365** | 235 | 79 | 51 | 0 | 0 |
| `c8_3` | **370** | 227 | 75 | 51 | 0 | 17 |
| `c8_4` | **371** | 227 | 71 | 47 | 24 | 2 |
| `c8_5` | **408** | 225 | 78 | 49 | 40 | 16 |
| `c9_3` | **361** | 229 | 81 | 51 | 0 | 0 |
| `c9_4` | **360** | 228 | 78 | 50 | 0 | 4 |
| `c9_5` | **438** | 218 | 76 | 45 | 73 | 26 |

## 4. Gate Results (`python3 tools/part2/qa_zones.py --zone z06`)

| Gate | Errors | Warnings | Status |
|---|---:|---:|---|
| G0 zone.json schema | 0 | 0 | PASS |
| G1 catalog-only | 0 | 0 | PASS |
| G2 coverage (5/5 buildings) | 0 | 0 | PASS |
| G3 physical (AABB, ground, scale) | 0 | 0 | PASS |
| G4 roads (336/336 samples) | 0 | 0 | PASS |
| G5 dossier & unique `why` | 0 | 0 | PASS |
| G6 handmade heuristics | 0 | 0 | PASS |
| **Total (5,776 placements)** | **0** | **0** | **PASS** |

## 5. Border Coordination & Edge Decisions
- **West (`z01` Nahargarh West Wilds):** `c5_4 rd0` exits cleanly at `x = -1999.95, z = -2216.2` for seamless trail stitching.
- **South (`z10`, `z11`):** `c5_5`, `c6_5`, `c7_5` transition into Kishan Bagh sandy catchment scrub; `c9_5 rd1` connects south toward Brahmapuri West (`z11`).
- **East (`z07` Khazana Valley & Lake North):** `c9_5 rd0` connects directly toward Nahargarh Fort approach road (`z07`).
- **North (`z02`, `z03`):** `c5_3`–`c9_3` maintain continuous Aravalli ridge woodland and quartzite crag bands across the northern ridge boundary.

## 6. Visual QA Captures (`research/qa/part2-z06/`)
12 verified `/objectlab` renders across `day`, `golden`, and `night` lighting (`01-c8_5-watchtower-bastion-day.png` through `12-c9_5-kikar-crooked-night.png`) plus `capture-stats.json`.

## 7. Honest Notes & Known Limitations
- All 5,776 placements use 100% existing catalog objects (`public/assets/objects/index.json`); no custom recipes were needed in `handmade_z06/`.
- Beed Papad Forest Chowki's off-grid solar/water utility rig was placed as a grounded service pad in the NE yard corner rather than floating over the open roof wall void to stay strictly G3b-compliant.
- Headless Playwright re-captures for the newly added v2 hero props (Jaivana cannon, Nandi mandap, torana, deep stambh, Arjuna, Amaltas) were skipped in the final pass after SwiftShader Chromium triggered a sandbox VM OOM stop; the existing 12 verified `/objectlab` captures remain intact in `research/qa/part2-z06/`.
