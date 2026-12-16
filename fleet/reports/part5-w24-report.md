# Part 5 — Work Order 24 Report: The Craft South (`z29` — Sanganer & Airport South)

**Branch:** `part5/w24`  
**Baseline:** `8d4059dd34` (V0.21.0)  
**Territory:** `z29` — 15 chunks (`c5_17`..`c9_19`), world bounds `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`

---

## 1. Work Plan

### Front A — The World (Sanganer Craft Streets, Heritage Spines & Airport Approach)
1. **Fix all 1,971 V0.21 G1 catalog-only errors**: remap outdated V0.20 variant names (mostly `vegetation.*`, `market.cart.paan.*`, etc.) to valid Part-4 rebuilt variant names while preserving visual diversity across adjacent blocks.
2. **Fix all 3,414 V0.21 G3a AABB overlap errors**: caused by Part-4 rebuilt bboxes on `roads.seg.*`, `roads.footpath.*`, `roads.kerb.*`, `vegetation.*`, `walls_gates.*`, and `vehicles.*`. Resolve cleanly via non-overlapping placement adjustment and deduplication without introducing G4 road gaps.
3. **Author bespoke `handmade_p5w24` recipes + textures** for the §7 Sanganer & Airport South duties:
   - `handmade_p5w24.craft.blockprint_table.a` — Sanganeri wooden chhapa block-printing table with printed cloth & dye tray
   - `handmade_p5w24.craft.paper_drying_rack.a` — Sanganer handmade-paper drying rack with wet cotton-rag sheets
   - `handmade_p5w24.craft.indigo_vat_cluster.a` — Brick-lined Sanganer indigo & madder dye vat station
   - `handmade_p5w24.airport.approach_gantry.a` — Emissive Jaipur Airport / Sanganer South directional overhead gantry
   - `handmade_p5w24.airport.perimeter_fence.a` — Airport-approach precast concrete + chain-link perimeter security fence
   - `handmade_p5w24.airport.corridor_mast.a` — Dual-arm LED airport-approach corridor lighting mast (with `lightEmit` anchor)
4. **Wall continuity & lived-in wear (`micro_details` + `walls_gates`)**:
   - Deploy `micro_details` across all 15 chunks (was **0** in V0.21!) for authentic lived-in Jaipur wear and to retire Part-4 `micro_details` in-situ verification debt.
   - Strengthen compound wall continuity and airport-approach fencing/signage/night corridor lighting along southern arterials (`c5_19`, `c6_19`, `c7_19`, `c8_19`, `c9_19`).
   - Boost night readability along bazaar spines (MI Road, Chameliwala Market, Station Road, Hasanpura Road, Ajmer Road, Airport Approach) via catalog emissives (`signage.*`, `lights.*`, `handmade_p5w24.airport.*`).

### Front B — The Ground (Measured Burial/Float Elimination)
1. Snap every `roads.seg.*` slab (`8,565` slabs) so its top surface sits cleanly on `groundMeshHeightAt(x, z)` (+2–4 cm above rendered ground mesh, strictly within `[-0.01m, +0.18m]`), eliminating the V0.21 baseline's **32.54% floating slabs (2,787)** and **0.91% buried centers (78)**, and reducing `buried_worst` (`58.67%`) via slope-aware elevation + shorter segments where needed.
2. Snap every root placement (`vegetation.*`, `vehicles.*`, `lights.post.*`, `handmade_z29.*`, `handmade_p5w24.*`, `walls_gates.*`, `market.*`, `street.*`, `micro_details.*`) to `groundMeshHeightAt(x, z)` so `root_buried` (was 277) and `root_floating` (was 78) drop to **0**.
3. Populate `z29/zone.json` `groundOverrides` with district-accurate surface materials (asphalt, Kota stone, interlocking pavers, sandstone hardpack — banning bare dirt as default).

### Front C — The Proof (>= 150 Native-Vision Approved Frames)
1. Fixed camera grid (`research/qa/part5-w24/cameras.json`): 46 base cameras × 3 ToDs (`10`, `17.5`, `21.5`) = 138 frames + 12 closeup frames + 10 Part-4 debt closeups (`kitchen_bath`, `micro_details`, `market`) + 4 skyline frames = **164 distinct shots** (54+ day, 54+ golden, 56+ night).
2. Capture 10 BEFORE baseline pairs before modifying any chunk.
3. Run iterative capture -> native-vision inspection -> `fleet/part5/w24/vision-ledger.jsonl` -> fix -> re-capture until >= 150 distinct frames PASS (>= 90% pass rate, 100% on hard items 3/4/5/12, >= 300 total frames inspected).

---

## 2. V0.21 Baseline Diagnostics (Before Changes)

### 2.1 `qa_zones.py --zone z29` (Before)
- **Total placements:** `30,719`
- **G0 schema:** 0 errors, 1 warning
- **G1 catalog-only:** **1,971 errors** (outdated V0.20 variant names after Part-4 catalog rebuild)
- **G2 coverage:** 0 errors, 102 warnings (97.2% coverage)
- **G3a overlaps:** **3,414 errors** (AABB collisions after Part-4 bbox updates)
- **G4 roads:** 0 errors, 22 warnings (outer border stubs)
- **G5 dossier / G6 handmade:** 0 errors, 0 warnings
- **Verdict:** **FAIL (5,385 errors, 125 warnings)**

### 2.2 Ground Grade Audit (Before — exact `Heightfield.groundMeshHeightAt` + `slabDimensions`)

| Chunk | Total | Road Slabs | Buried Center | Buried Worst | Wholly Buried | Floating Center | Roots | Root Buried | Root Floating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c5_17 | 2,480 | 607 | 11 | 357 | 1 | 194 | 820 | 15 | 9 |
| c5_18 | 2,319 | 732 | 4 | 517 | 0 | 235 | 724 | 10 | 4 |
| c5_19 | 1,882 | 530 | 0 | 205 | 0 | 201 | 747 | 6 | 1 |
| c6_17 | 2,055 | 615 | 12 | 452 | 2 | 163 | 752 | 31 | 9 |
| c6_18 | 1,967 | 462 | 3 | 274 | 0 | 115 | 868 | 16 | 1 |
| c6_19 | 2,144 | 589 | 1 | 348 | 0 | 141 | 847 | 12 | 3 |
| c7_17 | 1,874 | 572 | 3 | 423 | 0 | 228 | 711 | 29 | 9 |
| c7_18 | 2,274 | 712 | 3 | 454 | 0 | 334 | 918 | 22 | 4 |
| c7_19 | 2,096 | 641 | 10 | 345 | 1 | 237 | 888 | 15 | 4 |
| c8_17 | 1,971 | 637 | 2 | 274 | 0 | 134 | 593 | 8 | 0 |
| c8_18 | 2,040 | 581 | 5 | 308 | 0 | 174 | 869 | 22 | 5 |
| c8_19 | 1,955 | 449 | 9 | 205 | 0 | 110 | 891 | 11 | 4 |
| c9_17 | 2,300 | 569 | 8 | 357 | 4 | 215 | 846 | 33 | 14 |
| c9_18 | 1,898 | 526 | 5 | 336 | 1 | 182 | 793 | 27 | 4 |
| c9_19 | 1,464 | 343 | 2 | 170 | 0 | 124 | 670 | 20 | 7 |
| **TOTAL** | **30,719** | **8,565** | **78 (0.91%)** | **5,025 (58.67%)** | **9** | **2,787 (32.54%)** | **11,937** | **277 (2.32%)** | **78 (0.65%)** |

*(Running log — Sections 3–7 populated as rebuild, verification, and gates complete.)*

## Milestone 4 — Vision Inspection Checkpoint (In Progress)

- **Native-Vision Ledger (`fleet/part5/w24/vision-ledger.jsonl`):** **97 / 150 distinct PASS frames verified** (`day=34`, `golden=32`, `night=31`, `hard_3_4_5_12=97/97`).
- **Captured AFTER PNGs on disk (`research/qa/part5-w24/after/`):** 98 / 164 (worker `capture_w24.py` running in background against `next start -p 3124` with `TMPDIR` on `/working_dir` to avoid `/` `ENOSPC`).
- **Visual Fixes Applied During Inspection:**
  - Repositioned occluded closeups `cu02_kerb_road_seam` (re-captured & verified PASS) and `debt07_md_wear_c6_19` in `cameras.json`.
  - Caught and purged unstreamed terrain-only frames (`st06`, `st08_day`, `cu10_worst_spot_fixed`, `st09_c6_19_ajmer_med`); re-captured `st06`, `st08_day`, and `cu10_worst_spot_fixed` (all verified PASS), with `st09_c6_19_ajmer_med` newly re-captured (`tris=196,924`) awaiting inspection.
- **Remaining to Complete Front C & Open PR:**
  1. Finish remaining ~66 AFTER PNGs and inspect via native vision (`view_file`) to reach >=150 PASS (>=40 day, >=40 golden, >=40 night).
  2. Capture & inspect the 10 BEFORE baseline pair frames (`research/qa/part5-w24/before/`).
  3. Re-run final §8 QA/build gates (`qa_zones.py`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `next build --webpack`, `grade_z29.py`), finalize this report, push `part5/w24`, and open ONE PR (`Part5 W24: Sanganer & Airport South — rebuilt & 150-vision-passed`).
