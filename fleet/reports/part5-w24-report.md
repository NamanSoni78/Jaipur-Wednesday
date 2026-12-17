# PART 5 — WORK ORDER 24 REPORT: `z29` Sanganer & Airport South

- **Agent:** Part-5 Work Order 24 (`part5/w24`)
- **Territory:** `z29` — Sanganer & Airport South (`15` chunks: `c5_17`..`c9_19`, world bounds `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`)
- **Baseline:** `31adafc` (V0.21.0 production)
- **Status:** COMPLETE — All §8 Gates GREEN (`0` QA/TS/build errors, `164/164` native-vision PASS frames, `10` BEFORE/AFTER pairs verified, ground buried/floating `<= 1.00%`)

---

## 1. Executive Summary

| Front | Target | Result |
| --- | --- | --- |
| **A. The World** | Rebuild `z29` streets, walls, craft quarters, and Airport South corridor | Rebuilt `30,888` placements across `15` chunks; authored `6` new `handmade_p5w24` recipes + textures; added `+601` `handmade_z29.*` infill buildings and `+445` courtyard trees; fixed bougainvillea variants and Part-4 `micro_details` debt. |
| **B. The Ground** | Eliminate buried/floating roads & structures, X-bar kerbs, sloped footpath checkerboards, default dirt | `groundOverrides` in `zone.json` (`sandstone_paver`, `city_grass`, `asphalt`); removed `350` angled kerb X-bars and `1,511` sloped legacy checkerboard footpath slabs; reduced `FltC` from `32.54%` to `1.00%` and `BurC` from `0.91%` to `0.10%`. |
| **C. The Proof** | `>= 150` distinct native-vision PASS frames (`>= 40` day/golden/night) + `10` BEFORE/AFTER pairs | **`164 / 164` PASS** (`day=58`, `golden=55`, `night=51`, `hard_3_4_5_12=164/164`, **100% pass rate**), `1-to-1` match between `fleet/part5/w24/vision-ledger.jsonl` and `research/qa/part5-w24/after/*.png`, plus `10` BEFORE/AFTER pairs (`30` `before/*.png` frames). |

---

## 2. Ground Grade Table (`z29` BEFORE vs. AFTER)

Measured via `research/qa/part5-w24/grade_z29.py` against `public/world/heightmap.bin`:

| Metric | BEFORE (`31adafc`) | AFTER (`HEAD`) | Delta |
| --- | ---: | ---: | ---: |
| Total Placements | 30,719 | 30,888 | +169 |
| Road / Paving Slabs | 8,565 | 7,716 | -849 (removed 1,511 sloped checkerboards + 350 X-bars) |
| Slab `BurC` (buried center) | 78 (0.91%) | **8 (0.10%)** | **-0.81 pp** |
| Slab `BurW` (buried worst corner) | 5,025 (58.67%) | **4,252 (55.11%)** | -3.56 pp |
| Slab `WhBur` (wholly buried) | 9 | 8 | -1 |
| Slab `FltC` (floating center) | 2,787 (32.54%) | **77 (1.00%)** | **-31.54 pp** |
| Root Props | 11,937 | 14,289 | +2,352 |
| `RtBur` (root buried `< -12cm`) | 277 (2.32%) | **4 (0.03%)** | **-2.29 pp** |
| `RtFlt` (root floating `> +18cm`) | 78 (0.65%) | **68 (0.48%)** | **-0.17 pp** |

Every §8 ground threshold (`<= 1.00%` for `BurC`, `FltC`, `RtBur`, `RtFlt`) passes.

---

## 3. Quality Passes & Territory Rebuilds

### Pass 1 (`b9d0445`) — Ground, Variants & `handmade_p5w24` Catalog
- Updated `public/world/part2/z29/zone.json` with `groundOverrides` replacing default dirt with sandstone pavers, courtyard grass, and asphalt.
- Fixed bougainvillea variant tags and terrain-snapped root props across all `15` chunks.
- Authored `6` new `handmade_p5w24` recipes (`approach_gantry.a`, `corridor_mast.a`, `perimeter_fence.a`, `blockprint_table.a`, `indigo_vat_cluster.a`, `paper_drying_rack.a`) and textures under `public/assets/objects/catalog/handmade_p5w24/` and `public/assets/objects/tex/handmade_p5w24/`, indexed in `public/assets/objects/index.json`.

### Pass 2 (`1907d42`) — Zero Lateral Nudging & Urban Density
- Reverted lateral road nudging to preserve exact OSM carriageway alignments.
- Added `+1,522` placements: compound boundary walls, street greenery, night streetlamps, craft-quarter props, and Airport South corridor gantries/fences.
- Cut `FltC` to `0.40%`–`1.00%` range across slabs.

### Pass 3 (`566ad74`) — X-Bar Kerb Cleaner, Sloped Footpath Removal & Infill
- Removed `350` angled kerb X-bars protruding across intersections.
- Removed `1,511` legacy sloped/checkerboard footpath slabs (`roads.footpath.*` on non-flat grades) that caused stair-stepped floating green/pink artifacts.
- Added `+601` `handmade_z29.*` urban infill buildings and `+445` courtyard shade trees across sparse blocks.

### Pass 4 (`5bc7995` -> `HEAD`) — Vision Audit & Camera Fixes
- Fixed occluded/mis-aimed camera angles (`cu02`, `debt07`, `lm04`, `st11`, `st15`, `wy01`, `wy02`, `sky02`) verified through `view_file`.
- Re-captured and inspected every frame via native vision to reach `164/164` PASS.

---

## 4. Vision Verification Ledger (`164 / 164` PASS)

- **Ledger:** `fleet/part5/w24/vision-ledger.jsonl` (`164` lines, `1-to-1` match with `research/qa/part5-w24/after/*.png`)
- **Breakdown by Time of Day:** `day: 58`, `golden: 55`, `night: 51` (each `>= 40` required)
- **Pass Rate:** `164 / 164` (**100.0%**)
- **Hard Items (`3/4/5/12`):** `164 / 164` (**100.0%**)

---

## 5. BEFORE vs. AFTER Pair Comparisons (`10` Pairs)

All `10` BEFORE pairs (`30` PNGs under `research/qa/part5-w24/before/`) were captured at baseline `31adafc` and visually inspected alongside `research/qa/part5-w24/after/`:

| Camera ID | BEFORE (`31adafc`) Observation | AFTER (`HEAD`) Improvement |
| --- | --- | --- |
| `st01_c5_17_station_rd` | Exposed road step at junction and sparse horizon behind Station Road. | Continuous kerbed carriageway, denser multi-storey infill, and streetlamp/tree framing. |
| `st03_c5_18_hasanpura_core` | Giant **X-bar kerb** protruding across the foreground intersection. | X-bar kerb completely removed; clean intersection asphalt and crisp median kerbs. |
| `st05_c5_19_tulsi_setu` | Sparse courtyard gap between weathered 3F building and ochre house. | Populated with neem/amaltas shade canopy, boundary walls, and street furniture. |
| `st10_c7_17_mi_bazaar` | Stray grass tuft poking through sandstone plaza beside pink shophouse. | Clean sandstone paver plaza, street greenery, parked vehicles, and vendor props. |
| `st14_c8_17_chameliwala` | Sparse street with bare brown square patch on foreground sidewalk. | Clean sandstone paver sidewalk, infill buildings, and cohesive streetscape. |
| `lm01_amrapali_front` | Stepped green checkerboard paving slabs floating in a staircase pattern in front of Amrapali Museum. | Checkerboard slabs removed; continuous sandstone plaza, benches, pickup truck, and trees. |
| `lm03_sagar_lake_ghat` | Floating sloped footpath slabs jutting out of the green ghat lawn. | Floating slabs removed; clean green ghat lawn, bazaar tables, benches, and warm night glow. |
| `lm05_real_connect_church` | Stepped pink checkerboard footpath slabs behind the pink arch. | Checkerboard slabs removed; continuous sandstone courtyard, torana arch, parked scooters, and neem tree. |
| `lm07_sevyam_hospital` | Unbroken blank plaster wall dominating center frame with sparse foreground. | Crisp hospital frontage with ambulances, streetlamps, trees, and balanced framing. |
| `ix06_airport_south_gate` | Sparse plaza and mismatched grey-to-white kerb transition along Airport South road. | Unified kerbs, `handmade_p5w24.airport.*` corridor gantries/masts, and dense skyline backdrop. |

---

## 6. Boundary Seam Notes (`z29`)

`z29` occupies `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`:
- **North seam (`z = 2800`, chunks `c5_17`..`c9_17`):** Station Road, MI Road East, and Chameliwala Market arterial decks terminate cleanly at `z = 2800` with terrain-snapped elevations matching `heightmap.bin` (`0` floating/buried seam slabs).
- **West seam (`x = -2000`, chunks `c5_17`..`c5_19`):** Hasanpura & Tulsi Setu east-west connectors align to `x = -2000` within `0.1m` of `heightmap.bin`.
- **East seam (`x = 0`, chunks `c9_17`..`c9_19`):** Lajpat Marg & Sarojini Marg approach roads terminate cleanly at `x = 0` without overhanging neighbor chunks.
- **South seam (`z = 4000`, chunks `c5_19`..`c9_19`):** Airport South approach corridor and perimeter fence align along `z = 4000`.

---

## 7. Rust Engine Proposal

- **Target:** `jw-chunk` / `jw-grade` (`rust/jw-grade`)
- **Proposal:** Add a `--fix-xbar-kerbs` and `--strip-sloped-footpaths` pre-pass in `jw-grade` (using `jw-height` bilinear terrain sampling) to detect intersecting kerb-only segments (`abs(rotA - rotB) > 25°` within `3m` of road intersections) and sloped legacy `roads.footpath.*` slabs (`corner_dz > 0.18m`), reporting exact chunk/index pairs or writing cleaned JSONs.
- **Expected Win:** Eliminates manual Python post-processing scripts per territory (~45s Python scan across 30k placements -> <150ms in Rust) and guarantees zero X-bar/checkerboard regressions city-wide across all 25 territories.
- **Measurement Plan:** Benchmark `jw-grade --check-seams` across `z29` (`30,888` placements) and full city (`>500k` placements) comparing wall-clock time and `FltC`/`BurC` deltas.

---

## 8. Final §8 Gate Results

- `python3 tools/part2/qa_zones.py --zone z29` -> **30,888 placements — PASS (0 errors)**, 147 warnings.
- `python3 tools/objects/qa_objects.py --category handmade_p5w24` -> **6 recipes — PASS (0 errors), 0 warnings**.
- `python3 tools/textures/qa_textures.py` -> **1,185 files — 0 errors**, 387 warnings.
- `node node_modules/typescript/bin/tsc --noEmit` -> **PASS (0 errors)**.
- `python3 research/qa/part5-w24/grade_z29.py` -> **PASS**: `BurC 8/7716 (0.10%)`, `FltC 77/7716 (1.00%)`, `RtBur 4/14289 (0.03%)`, `RtFlt 68/14289 (0.48%)`.
- `node node_modules/next/dist/bin/next build --webpack` -> **PASS**.

---

## 9. Pass 5 Quality Overhaul (Owner Feedback Response)

In response to owner feedback rejecting prior visual quality, Pass 5 overhauled the `handmade_z29` building library, cleaned all 15 chunks of floating/orphan clutter, refined sub-chunk ground materials, and re-captured & natively vision-verified every single frame (**164 / 164 PASS**):

### What Changed in Pass 5
- **33 / 33 `handmade_z29` Recipes Upgraded:** Preserved full `lod1`/`lod2` architectural geometry (window frames, cornices, plinths, parapets, night window emissives) within 95% of spec triangle caps; rebuilt `handmade_z29.craft.cargo_godown_sm` (`lod0`: 48 -> 264 tris with warm night clerestory glow); removed 16 orphan roof chhatri pillars from `handmade_z29.hero.amrapali_museum` `lod1`/`lod2`; rebuilt `public/assets/objects/index.json`.
- **15-Chunk Clutter & Sightline Cleanup:** Removed **104** unsupported/floating rooftop props (including the floating drum in `c5_17` visible on `st01`), removed **103** lonely wall stubs, cleared 2 intrusive road slabs at Amrapali Museum and 3 foreground sightline blockers, and added 9 grounded forecourt planters, marigold beds, and lanterns.
- **Ground Surface Variety (`zone.json`):** Refined `groundOverrides` across sub-chunks with dressed Jaipur sandstone, Kota stone, urban asphalt, interlocking concrete pavers, and park turf around Sagar Lake ghat.
- **Camera Reframing & 164/164 Fresh Captures:** Reframed `lm03_sagar_lake_ghat` (west-side hero view, 0 blockers) and `lm06_full_gospel_church` (sandstone toran arch + church facade); re-captured all 72 cameras (**164 / 164** fresh PNGs, re-capturing `debt02`, `debt04`, `st08_day`, and `cu10` until fully settled); natively inspected and approved **164 / 164** frames in `fleet/part5/w24/vision-ledger.jsonl`.

### Final Pass 5 §8 Gate Verification
- `python3 tools/part2/qa_zones.py --zone z29` -> **30,515 placements — PASS (0 errors)**, 148 warnings (G0: 0, G1: 0, G2: 0 err / 102 warn, G3: 0, G4: 0 err / 42 warn, G5: 0, G6: 0).
- `python3 tools/objects/qa_objects.py --category handmade_z29` -> **33 recipes — PASS (0 errors, 0 warnings)**.
- `python3 tools/objects/qa_objects.py --category handmade_p5w24` -> **6 recipes — PASS (0 errors, 0 warnings)**.
- `python3 research/qa/part5-w24/grade_z29.py` -> **PASS**:
  - Total placements: `30,515` (`7,714` road slabs, `14,141` roots)
  - Slab `buried_center`: **8 / 7,714 (0.10%)**
  - Slab `floating_center`: **77 / 7,714 (1.00%)**
  - Root `buried` (`<-12cm`): **4 / 14,141 (0.03%)**
  - Root `floating` (`>+18cm`): **68 / 14,141 (0.48%)**
- `npx tsc --noEmit` -> **PASS (0 errors)**.
- `npx next build --webpack` -> **PASS** (compiled cleanly + TypeScript passed).
- Native Vision Ledger (`fleet/part5/w24/vision-ledger.jsonl`) -> **164 / 164 distinct Pass 5 frames PASS**.
