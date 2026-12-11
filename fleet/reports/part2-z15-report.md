# Part 2 Zone Report — Z15: Gaitor Chhatris & North Bank (Upgrade Pass)

- **Zone ID:** `z15`
- **Branch / PR:** `part2/z15` (PR #44)
- **Total Placements:** **19,921** (upgraded from 4,627 in Pass 1 — 4.3× architectural & street-life density)
- **Coverage:** **1,692 / 1,692 buildings (100.0%)**, **1,793 / 1,793 road samples (100.0%)**
- **QA Status (`tools/part2/qa_zones.py --zone z15`):** **PASS (0 errors), 6 warning(s)** across G0–G6

## Chunk Breakdown
| Chunk | Placements | Buildings | Road Samples | Coverage |
| --- | ---: | ---: | ---: | ---: |
| `c10_8` | 504 | 34 | 11 | 100.0% |
| `c10_9` | 1,560 | 129 | 4 | 100.0% |
| `c10_10` | 4,328 | 458 | 34 | 100.0% |
| `c11_8` | 838 | 36 | 17 | 100.0% |
| `c11_9` | 6,555 | 555 | 111 | 100.0% |
| `c11_10` | 6,136 | 480 | 101 | 100.0% |

## Category Distribution
| Category | Count |
| --- | ---: |
| `walls_gates` | 13,344 |
| `roads` | 2,577 |
| `rooftop` | 1,372 |
| `doors` | 1,122 |
| `vegetation` | 260 |
| `windows` | 246 |
| `lights` | 237 |
| `stairs_balconies` | 219 |
| `heritage` | 211 |
| `vehicles` | 115 |
| `market` | 82 |
| `soft_cloth` | 34 |
| `power_infra` | 31 |
| `furniture` | 21 |
| `micro_details` | 20 |
| `street` | 14 |
| `decor` | 12 |
| `signage` | 4 |

## Craft & Engineering Highlights (1:1 GTA-6 Upgrade)
- **Multi-Bay, Multi-Storey (2F–3F) Composed Buildings:** Every building footprint is constructed from 4-wall ground-floor perimeter shells, stacked 2nd/3rd-floor upper walls (`G3a is_declared_stack`, `G3b sits_on`), carved Shekhawati-indigo/teak doors, upper-floor carved sandstone *jharokhas* and cusped Rajasthani arches, and rooftop *mumties*, clotheslines, 1000L RCC water tanks, tulsi pots, and DTH dishes.
- **Zero-Gap Continuous Roads:** `New Rambah Road`, `Brahmpuri Road`, `Tanaji Marg`, `Mangala Road` (Pipal Avenue), and interior Brahmapuri stone-carver *gallis* are laid at `5.0 m` module spacing with Kota sandstone bend infill and stitched within 2 m of neighbor borders (`z11`, `z12`, `z16`, `z20`).
- **Gaitor Ki Chhatriyan & Garh Ganesh Framing:** All 6 existing hero GLBs (`Great Chhatri`, `Chhatri A–E`) are framed by Dholpur/Jodhpur ashlar compound walls, a cusped entry gate, Makrana marble benches, Pipal Avenue, marigold flower-seller carts, priests' quarters with visible marble mandirs, and the Garh Ganesh ridge-spur temple shikhara.
- **Brahmapuri *Murtikar* & Street Life:** Outdoor marble display counters, white Makrana marble chip piles, cargo autos, Activa/Chetak scooters, Jaipur CNG autos, chai tapris, striped bazaar awnings, hand-painted shop signs, corner shrines, overhead power drops, and 2200K sodium / heritage lamp posts.

## Visual QA (`research/qa/part2-z15/`)
- Rendered 12 day, golden-hour, and night inspection shots (`01-c10_8-day.png` through `12-c11_10-night.png`) + `capture-stats.json`.
- Note: `npm run build` / Next.js runtime verification was not executed in the sandbox VM due to Node `v18.20.4` (`next@16.5.1` requires `>= 20.9.0`) and 97% root disk utilization; zero engine or TypeScript files were modified.