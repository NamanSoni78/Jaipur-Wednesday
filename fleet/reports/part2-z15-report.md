# Part 2 Completion Report — Zone Z15: Gaitor Chhatris & North Bank (Pass 4 — GTA-6 1:1)

- **Zone:** `z15` — Gaitor Chhatris & North Bank
- **Branch / PR:** `part2/z15` (PR #44 — open for review, not merged)
- **Owned Chunks (6):** `c10_8`, `c10_9`, `c10_10`, `c11_8`, `c11_9`, `c11_10` (`rect: [10, 8, 11, 10]`)
- **Total Placements:** **53,663** (up from 47,946 in Pass 3; **18 catalog categories**, **306 unique catalog refs**)
- **Procedural Replacement Coverage:** **1,692 / 1,692 buildings (100.0%)**, **1,793 / 1,793 road samples (100.0%)**

## Pass 4 Quality Upgrade Highlights (Pass 3 → Pass 4)
Pass 3 established solid enclosed 2F–3F multi-storey building shells, zero-gap roads, and the fortified Gaitor sanctuary, but 84.3% of placements were bare masonry walls. Pass 4 transforms Z15 into a lived-in, GTA-6 1:1 Jaipur city while cutting QA warnings from **26 → 2** (`0 errors`):

| Category | Pass 3 | Pass 4 | Multiplier / Upgrade |
| --- | ---: | ---: | --- |
| `windows` (Rajasthani arch/shuttered/jali + AC units) | 8 | **1,877** | **234.6×** |
| `stairs_balconies` (carved bazaar & haveli jharokhas) | 2 | **489** | **244.5×** |
| `signage` (Jaipur shopfront & marble plates) | 9 | **766** | **85.1×** |
| `furniture` (visible ground-floor interiors) | 3 | **471** | **157.0×** |
| `decor` (interior appliances & brass decor) | 2 | **81** | **40.5×** |
| `street` (corner Hanuman-Shiva shrines, benches, handpumps) | 11 | **249** | **22.6×** |
| `vegetation` (Pipal/Neem/Bougainvillea/Marigold/Kikar) | 78 | **1,160** | **14.9×** |
| `vehicles` (Activas, Splendors, Enfields, autos, rickshaws) | 41 | **432** | **10.5×** |
| `market` (Murtikar marble counters, marigold & bazaar carts) | 44 | **362** | **8.2×** |
| `power_infra` (overhead Jaipur utility pole webs) | 7 | **35** | **5.0×** |
| `walls_gates`, `roads`, `doors`, `theme`, `rooftop`, `soft_cloth`, `lights`, `heritage` | 47,741 | **47,741** | Preserved + G6a wall/pillar diversified |
| **Total** | **47,946** | **53,663** | **+5,717 curated lived-in placements** |

## Per-Chunk Summary
| Chunk | Placements | Buildings Replaced | Road Samples Covered | Key Pass 4 Craft |
| --- | ---: | ---: | ---: | --- |
| `c10_8` | 1,314 | 34 / 34 (100%) | 69 / 69 (100%) | Gaitor West Sanctuary, 63 windows, 16 jharokhas, 22 interiors, 21 vehicles, 206 flora |
| `c10_9` | 3,368 | 129 / 129 (100%) | 14 / 14 (100%) | Nahargarh Escarpment, 74 windows, 21 jharokhas, 42 interiors, 23 murtikar/market, 186 flora |
| `c10_10` | 12,626 | 458 / 458 (100%) | 272 / 272 (100%) | New Rambah Rd West, 479 windows, 111 jharokhas, 216 signs, 108 interiors, 72 vehicles, 71 stalls |
| `c11_8` | 1,781 | 36 / 36 (100%) | 182 / 182 (100%) | Gaitor Great Chhatri Forecourt & Pipal Ave, 64 windows, 21 jharokhas, 56 vehicles, 24 marigold/chai stalls |
| `c11_9` | 17,862 | 555 / 555 (100%) | 639 / 639 (100%) | Brahmapuri Murtikar Quarter, 613 windows, 162 jharokhas, 262 signs, 132 interiors, 139 vehicles, 135 murtikar/market, 87 shrines/street |
| `c11_10` | 16,712 | 480 / 480 (100%) | 617 / 617 (100%) | South Brahmapuri Bazaar & Tanaji Marg, 584 windows, 158 jharokhas, 229 signs, 137 interiors, 138 vehicles, 96 stalls, 85 shrines/street |

## Automated QA Gate Results (`python3 tools/part2/qa_zones.py --zone z15`)
- **Result:** `53663 placements — PASS (0 errors), 2 warning(s)`
- **G0 (`zone.json` schema & placement fields):** `0 errors, 0 warnings`
- **G1 (catalog-only refs & variants):** `0 errors, 0 warnings`
- **G2 (procedural building coverage):** `0 errors, 0 warnings` (`100.0%` on all 6 chunks)
- **G3 (physical overlaps, ground snap, `sits_on`, bounds, scale):** `0 errors, 0 warnings`
- **G4 (road coverage <= 20 m):** `0 errors, 0 warnings` (`100%` on all 6 chunks)
- **G5 (`dossier.md` coverage & non-templating):** `0 errors, 0 warnings`
- **G6 (handmade heuristics):** `0 errors`, `0 G6a`, `0 G6b`, `2 G6c` (existing straight long building wall runs along `x~94.56` in `c10_10` and `z~-353.07` in `c11_9`)

## Visual QA Artifacts (`research/qa/part2-z15/`)
All 12 Pass 4 day & night QA renders plus `capture-stats.json` were regenerated and visually inspected (`07-c11_8-day.png`, `09-c11_9-day.png`, `12-c11_10-night.png`):
- `01-c10_8-day.png`, `02-c10_8-night.png`
- `03-c10_9-day.png`, `04-c10_9-night.png`
- `05-c10_10-day.png`, `06-c10_10-night.png`
- `07-c11_8-day.png`, `08-c11_8-night.png`
- `09-c11_9-day.png`, `10-c11_9-night.png`
- `11-c11_10-day.png`, `12-c11_10-night.png`
- `capture-stats.json`

## Build / Environment Note
- **No TypeScript, engine, or shared catalog files were modified** — all changes are strictly isolated to `public/world/part2/z15/**`, `research/qa/part2-z15/**`, and `fleet/reports/part2-z15-report.md`.
- `npm run build` could not be executed in this sandbox VM because the container provides Node `v18.20.4` (whereas `next@16.5.1` requires Node `>= 20.9.0`) and `/dev/vdb` is at 97% capacity (`ENOSPC` on `npm install`). All world data and QA gates (`tools/part2/qa_zones.py --zone z15`) pass with 0 errors.