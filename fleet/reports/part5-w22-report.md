# Part 5 — Work Order 22: Ganga Jamuna & C-Scheme South (`z27`)

- **Branch**: `part5/w22`
- **Territory**: `z27` — Ganga Jamuna & C-Scheme South (`[5, 14, 9, 16]`, 15 chunks: `c5_14..c9_16`)
- **Baseline Commit**: `31adafc` (V0.21.0 production)
- **Author**: Gemini 4 Neon (Instance 22 of 25)

## 1. Work Plan

### Front A — The World (`z27` Architectural & Lived-In Rebuild)
1. **Catalog & Schema Hygiene**: Fix all 788 G1 stale variant errors and 2,699 G3a overlap errors (`qa_zones.py --zone z27` -> 0 errors).
2. **Three Distinct Urban Registers**:
   - **West Avenues (`c5_14..c6_16`)**: Bani Park / Civil Lines / Khasa Kothi bungalows, continuous compound walls with gates, avenue shade trees, Meera Hospital ("Kartavya") hero ensemble.
   - **Central Institutional & Commercial Spine (`c7_14..c8_16`)**: SSG Pareek PG College, St. Andrew's Church (1872), Station Rd / Sansar Chandra Rd / MI Road commercial frontages, shop signs, street-level lighting, transit stops.
   - **East Old-Quarter Galis (`c9_14..c9_16`)**: Chandpole Bazaar / Ganga Jamuna / Topkhana Desh dense pink-terracotta galis, Chandpole Hanumanji & Shri Bhande Hanuman Ji temples, bustling street markets, in-situ courtyard/chai-stall vignettes.
3. **Custom `handmade_p5w22` Assets**: Author territory-specific hero/street recipes & textures (using Jaipur c01-c40 palette) where shared catalog has gaps (e.g., compound plinths, retaining walls, local signage/shrines/market canopies).
4. **Night Readability**: Densify emissive shop signs, warm window glow, and streetlight anchors across main corridors, intersections, and temple chowks.
5. **Part-4 Vision Debt Retirement**: Stage authentic in-situ `kitchen_bath`, `micro_details`, and `market` vignettes (chai stalls, courtyard kitchens, dhaba bays, gali utility clusters, street carts) and capture `12+` `kitchen_bath` + `10+` combined in-situ closeups.
6. **`z_vibes` Curation**: Audit and curate `z_vibes` placements falling inside `c5_14..c9_16`.

### Front B — The Ground War (Measured Grade Fix)
1. **Road Slab Elevation & Slope Following**: Drive center-buried (`Bmid`), wholly-buried (`Ball`), and center-floating (`Fmid`) road slabs from `210 / 18 / 306` down to `0` (`<= 1%` target), and split/re-grade slope-spanning slabs to slash `Bany` (`6,140`) and `Fany` (`6,431`).
2. **Root Placement Grounding**: Settle all 80 buried roots (`< -12 cm`) and 13 floating roots (`> +18 cm`) to `0` violations across vegetation, vehicles, light posts, and buildings.
3. **Ground Material Overrides**: Populate `groundOverrides` in `public/world/part2/z27/zone.json` with real surface materials (asphalt, Kota stone, sandstone, concrete pavers) — zero dirt-as-default.
4. **Kerbs, Shoulders, Plinths & Retaining Walls**: Add kerbs/footpath continuity along major arteries and plinths/retaining edges on sloped plots.

### Front C — The Proof (150+ Native-Vision-Approved Frames)
1. **Baseline Capture**: Capture fixed grid before edits for honest before/after comparison.
2. **Fixed Camera Grid**: 28+ fixed cameras covering all 3 registers, all 5 hero landmarks, intersections, rooftops, edge skylines, ground closeups, courtyards/gardens, and outside-rect skylines across 3 times of day (`t=10`, `t=17.5`, `t=21.5`), plus 15+ in-situ `kitchen_bath`/`micro_details`/`market` closeups.
3. **Native Vision Loop**: Inspect every frame via native vision, record honest PASS/FAIL verdicts in `fleet/part5/w22/vision-ledger.jsonl`, iterate fixes until `>= 150` distinct PASS (`>= 40` night, `>= 40` golden), `>= 300` total inspected, `>= 90%` final pass rate, `100%` on hard rubric items (3, 4, 5, 12), and commit 10 best before/after pairs.

---

## 2. Baseline Measurements (V0.21.0 BEFORE)

### `qa_zones.py --zone z27` (BEFORE)
- **Status**: FAIL — **3,487 errors, 10 warnings** (34,977 placements)
  - `G0 zone.json`: 0 errors, 0 warnings
  - `G1 catalog-only`: **788 errors** (stale variant names after Part-4 catalog rebuild)
  - `G2 coverage`: 0 errors, 9 warnings
  - `G3a overlaps`: **2,699 errors** (road-to-road and road-to-footpath/prop Y overlaps)
  - `G4 roads`: 0 errors (100% coverage)
  - `G5 dossier`: 0 errors
  - `G6 handmade`: 0 errors, 1 warning

### Grade Audit (`grade_z27.py`, exact `jw-bake --grade` math, BEFORE)

| Chunk | Total | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | RootB | RootF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c5_14` | 2,263 | 406 | 4 | 345 | 0 | 15 | 352 | 359 | 9 | 0 |
| `c5_15` | 1,904 | 488 | 14 | 446 | 0 | 21 | 433 | 309 | 10 | 2 |
| `c5_16` | 1,924 | 540 | 23 | 455 | 2 | 10 | 449 | 319 | 6 | 2 |
| `c6_14` | 1,784 | 402 | 16 | 361 | 2 | 17 | 365 | 216 | 4 | 1 |
| `c6_15` | 1,591 | 292 | 4 | 256 | 0 | 9 | 255 | 246 | 4 | 0 |
| `c6_16` | 2,238 | 450 | 3 | 385 | 0 | 21 | 408 | 234 | 3 | 4 |
| `c7_14` | 2,113 | 465 | 15 | 405 | 1 | 17 | 411 | 278 | 6 | 1 |
| `c7_15` | 1,582 | 315 | 8 | 255 | 0 | 9 | 277 | 170 | 2 | 0 |
| `c7_16` | 1,924 | 410 | 13 | 370 | 2 | 21 | 377 | 152 | 5 | 0 |
| `c8_14` | 2,517 | 646 | 12 | 501 | 1 | 14 | 522 | 193 | 2 | 0 |
| `c8_15` | 2,172 | 601 | 12 | 510 | 0 | 31 | 545 | 132 | 2 | 2 |
| `c8_16` | 2,829 | 614 | 26 | 511 | 1 | 27 | 524 | 143 | 2 | 0 |
| `c9_14` | 3,416 | 650 | 18 | 505 | 2 | 35 | 562 | 224 | 14 | 0 |
| `c9_15` | 4,113 | 619 | 19 | 431 | 2 | 26 | 503 | 194 | 4 | 0 |
| `c9_16` | 2,607 | 534 | 23 | 404 | 5 | 33 | 448 | 178 | 7 | 1 |
| **TOTAL** | **34,977** | **7,432** | **210 (2.83%)** | **6,140 (82.62%)** | **18** | **306 (4.12%)** | **6,431 (86.53%)** | **3,347** | **80** | **13** |

- Deepest road slab: `c6_14[273]` `roads.seg.service_5m_10m_plain` (`-0.302 m` at `-1380.6, 1638.7`)
- Highest road slab: `c6_16[463]` `roads.seg.2l_7m_5m_dashed` (`+0.631 m` at `-1201.1, 2725.8`)
