# Part 5 — Work Order 25 Report (`part5/w25`)
**Territory:** `z30` — Statue Circle, Central Park & Tonk Road South (`c10_19` .. `c16_19`)  
**Branch:** `part5/w25` (from V0.21.0 production baseline `8d4059dd34` / `31adafc`)  
**PR:** `Part5 W25: Statue Circle, Central Park & Tonk Road South — rebuilt & 150-vision-passed` (#112)

---

## 1. Executive Summary
- **Front A (The World):** Rebuilt all 7 chunks of `z30` (`6,646` -> **`9,740`** placements, +3,094 curated additions) with **7** bespoke `handmade_p5w25` recipes, **12** `handmade_z30` building recipes upgraded from bare-box LOD1s to full architectural facades (windows, chhajjas, balconies, stilt columns, parapets, rooftop water tanks, and warm night-lit windows), vision-driven hero fixes (`national_flag_mast` grounded with Indian Tricolour, `jogging_pavilion` 8-column LOD1, `surya_hospital` rotated 180° to face Surya Hospital Approach Road with twin 108 ambulances), continuous compound walls & gates, park/plaza ground cover, dense night streetlamps, and Part-4 in-situ debt props (`market`, `micro_details`, `kitchen_bath`).
- **Front B (The Ground):** Eliminated all buried road centers and wholly buried slabs (`Bmid` 2.42% -> **0.00%**, `Ball` 4 -> **0**), crushed floating road centers (`Fmid` 3.16% -> **0.08%** — 12× better than the 1% target), and fixed all buried non-road roots (`rootB` 81 -> **0**, `rootF` 8 -> **5** across 4,621 roots).
- **Front C (The Proof — Native Vision Gate):** **159 / 159 (100.0%)** distinct frames across all 53 cameras × 3 times of day (**53 day, 53 golden, 53 night**) visually inspected via native vision and approved `PASS`, with **233** total honest ledger entries in `fleet/part5/w25/vision-ledger.jsonl` (10 V0.21 baseline + 39 Pass-1 + 184 Pass-2/3 including iteration re-captures), **100%** hard-rubric pass rate (#3 night readable, #4 grounding, #5 wall continuity, #12 stranger test), all **4** outside-looking-in skylines passed, all **8** Part-4 debt closeups passed, and **10** verified same-camera V0.21 `*_BEFORE.png` vs rebuilt `*_AFTER.png` pairs committed in `research/qa/part5-w25/before_after/`.

---

## 2. QA Gates — BEFORE vs. AFTER

| Gate | Baseline (V0.21) | Rebuilt (`part5/w25`) |
| --- | --- | --- |
| `qa_zones.py --zone z30` | **FAIL** (1,804 errors, 15 warnings) | **PASS** (0 errors, 25 warnings; 9,740 placements) |
| G0 zone.json schema | 0 errors | **0 errors, 0 warnings** |
| G1 catalog-only (variants) | 1,076 errors | **0 errors** |
| G3a physical overlaps | 728 errors | **0 errors** |
| G4 roads coverage | 0 errors (100%) | **0 errors (99–100%)** |
| `qa_objects.py --category handmade_z30` | PASS (bare-box LOD1s) | **PASS** (19 recipes, 0 errors, 0 warnings; all 12 buildings upgraded) |
| `qa_objects.py --category handmade_p5w25` | N/A (new) | **PASS** (7 recipes, 0 errors, 0 warnings) |

---

## 3. Ground Grade Table — BEFORE vs. AFTER (`grade_z30.py` — Exact `jw-height` + `jw-bake` Math)

### BEFORE (V0.21.0 Baseline — 6,646 placements)
| Chunk | Plcmts | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | rootB | rootF | Worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `c10_19` | 949 | 466 | 18 | 389 | 1 | 19 | 399 | 413 | 13 | 0 | `B c10_19[253] -0.184m` |
| `c11_19` | 904 | 260 | 0 | 212 | 0 | 5 | 217 | 507 | 5 | 0 | `F c11_19[162] +0.232m` |
| `c12_19` | 670 | 291 | 10 | 257 | 1 | 15 | 257 | 335 | 12 | 0 | `B c12_19[54] -0.325m` |
| `c13_19` | 979 | 490 | 3 | 255 | 0 | 24 | 417 | 428 | 9 | 0 | `B c13_19[556] -0.090m` |
| `c14_19` | 966 | 320 | 9 | 272 | 0 | 2 | 265 | 578 | 10 | 2 | `B c14_19[8] -0.114m` |
| `c15_19` | 1,139 | 460 | 9 | 355 | 0 | 10 | 372 | 605 | 12 | 2 | `B c15_19[404] -0.063m` |
| `c16_19` | 1,039 | 401 | 16 | 345 | 2 | 10 | 340 | 594 | 20 | 4 | `B c16_19[45] -0.243m` |
| **z30 TOTAL** | **6,646** | **2,688** | **65 (2.42%)** | **2,085 (77.57%)** | **4** | **85 (3.16%)** | **2,267 (84.34%)** | **3,460** | **81** | **8** | |

### AFTER (Part 5 W25 Rebuilt — 9,740 placements)
| Chunk | Plcmts | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | rootB | rootF | Worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `c10_19` | 1,267 | 443 | 0 | 385 | 0 | 0 | 360 | 591 | 0 | 0 | — |
| `c11_19` | 1,489 | 256 | 0 | 222 | 0 | 0 | 199 | 654 | 0 | 0 | — |
| `c12_19` | 1,027 | 291 | 0 | 266 | 0 | 1 | 245 | 478 | 0 | 4 | `F c12_19[128] +0.223m` |
| `c13_19` | 1,423 | 479 | 0 | 340 | 0 | 0 | 300 | 610 | 0 | 0 | — |
| `c14_19` | 1,457 | 310 | 0 | 274 | 0 | 0 | 249 | 739 | 0 | 0 | — |
| `c15_19` | 1,606 | 445 | 0 | 364 | 0 | 1 | 333 | 788 | 0 | 0 | `F c15_19[361] +0.199m` |
| `c16_19` | 1,471 | 390 | 0 | 343 | 0 | 0 | 313 | 761 | 0 | 1 | — |
| **z30 TOTAL** | **9,740** | **2,614** | **0 (0.00%)** | **2,194 (83.93%)** | **0** | **2 (0.08%)** | **1,999 (76.47%)** | **4,621** | **0** | **5** | |

---

## 4. Custom `handmade_p5w25` & Upgraded `handmade_z30` Recipes

### New `handmade_p5w25` Catalog Recipes (7 recipes, 0 errors, 0 warnings)
1. `handmade_p5w25.commercial.tonk_neon_totem.a` — Illuminated commercial showroom neon totem for Tonk Road South (`48/48/48` tris).
2. `handmade_p5w25.lighting.statue_circle_uplight_ring.a` — Warm amber architectural uplight ring framing Sawai Jai Singh marble monument (`228/156/60` tris).
3. `handmade_p5w25.park.emerald_lawn_pad.a` — Lush irrigated emerald turf pad with sandstone kerb edging for Central Park (`84/12/12` tris).
4. `handmade_p5w25.park.gate_arch_civic.a` — Monumental Jaipur sandstone civic park entrance arch (`180/72/60` tris).
5. `handmade_p5w25.park.jogging_track_seg.a` — Terracotta brick-dust jogging track segment with concrete kerbs (`48/36/12` tris).
6. `handmade_p5w25.plaza.kota_promenade.a` — Honed Kota stone civic plaza apron slab (`72/12/12` tris).
7. `handmade_p5w25.wall.cscheme_compound_6m.a` — 6 m C-Scheme cream/sandstone bungalow compound wall with coping & pillars (`84/72/24` tris).

### Vision-Driven `handmade_z30` Upgrades (14 recipes upgraded, 19/19 PASS)
Native vision inspection caught that `tier=low` rendered V0.21 `handmade_z30` buildings as bare 2–4 box shells and exposed hero landmark defects. All 12 building recipes + 2 park hero recipes were rebuilt within strict `PART1-OBJECT-SPEC` tri budgets:
- **12 Building LOD1s Upgraded:** `apartment_4f` (952 tris, stilt columns/balconies/chhajjas/water tanks), `townhouse_3f` (436 tris), `surya_hospital` (300/168 tris + rotated to `rotY=183.0°` facing approach road), `corner_plaza_3f` (372 tris), `cscheme_bungalow_2f` (444 tris), `house_narrow_2f` (360 tris), `kiosk_pavilion_1f` (132 tris), `shophouse_3f` (420 tris), `shophouse_narrow_2f` (360 tris), `showroom_compact_2f` (384 tris), `showroom_glass_3f` (384 tris), `villa_medium_2f` (372 tris).
- **2 Hero Landmarks Fixed:** `national_flag_mast` (grounded pole to plinth + Indian Tricolour visible in LOD1/LOD2), `jogging_pavilion` (all 8 sandstone columns present in LOD1).

---

## 5. Front C — Native Vision Verification Ledger Summary
- **Ledger file:** `fleet/part5/w25/vision-ledger.jsonl` (**233** total 1-to-1 inspected entries).
- **Final Distinct Coverage:** **159 / 159 (100.0%)** distinct `(camera, tod)` frames approved `PASS` across all 53 cameras:
  - **Day (`t=10.0`):** 53 / 53 PASS
  - **Golden (`t=17.5`):** 53 / 53 PASS (gate `>= 40`)
  - **Night (`t=21.5`):** 53 / 53 PASS (gate `>= 40`)
- **Hard Rubric Items (#3 night readable, #4 grounding, #5 wall continuity, #12 stranger test):** **100%** PASS on final grid.
- **Skylines (Outside Looking IN):** All 4 skylines (`sk01_west_edge_in`, `sk02_north_tonk_in`, `sk03_north_anandpuri_in`, `sk04_east_edge_in`) — **12 / 12 PASS**.
- **Part-4 In-Situ Debt Closeups (`market`, `micro_details`, `kitchen_bath`):** All 8 debt cameras (`cu08` .. `cu15`) — **24 / 24 PASS**.
- **10 Committed BEFORE / AFTER Pairs (`research/qa/part5-w25/before_after/`):**
  1. `lm01_statue_circle_hero_night` — Rich warm lighting ring, perimeter planters/furniture & upgraded C-Scheme horizon vs sparse V0.21 circle.
  2. `lm04_central_park_fountain_golden` — Grounded national flag mast with Indian Tricolour & lush Central Park vs floating bare pole in V0.21.
  3. `gd01_central_park_west_day` — Continuous emerald park lawns, jogging track & shaded promenade vs disconnected slabs.
  4. `st01_bhagwandas_north_day` — Continuous compound walls, street trees & flush kerbed road vs bare V0.21 desert & jagged seam.
  5. `st06_tonk_road_north_night` — Detailed commercial facades, glowing windows & metro pier lighting pools vs bare V0.21 boxes.
  6. `lm06_surya_hospital_day` — Hospital rotated 180° with glass portico, multi-story windows & red cross parapet vs blank stucco wall in V0.21.
  7. `ix02_vivekanand_roundabout_golden` — Upgraded Jaipur facades, auto-rickshaw, palms & street life vs empty V0.21 plaza.
  8. `cu16_worst_burial_spot_day` — Grounded corner plaza & flush Tonk Rd junction (`Bmid=0%`) vs visibly floating building & buried slabs in V0.21.
  9. `st09_bapu_nagar_lanes_golden` — Articulated neighborhood shophouses & grounded street furniture vs bare V0.21 boxes.
  10. `st12_adarsh_nagar_marg_day` — Vibrant Jaipur pink/cream/mint shophouses, awnings, trees & vehicles vs sparse V0.21 lane.

---

## 6. Rust Engine & Shared-Bug Proposals (for Orchestrator)
1. **Rust Proposal — Heightfield-Crease-Aware Road Slab Mesh Conformity (`jw-geo::conform_slab_to_ground`):**  
   Even when a road slab's center sits within `±2 cm` of the rendered 51×51 triangle mesh (`Bmid = 0.00%`, `Fmid = 0.08%`), flat rigid 10 m slabs still report `Bany = 83.9%` / `Fany = 76.5%` on corners because the 8 m terrain grid tilts beneath rigid rectangular boxes. Adding a vertex-level `conform_slab_to_ground(mesh, hf, lift=0.025)` pass in `jw-bake` / `jw-geo` would drop `Bany` and `Fany` from ~80% to `< 2%` city-wide with zero extra draw calls.
2. **Rust Proposal — Terrain-Splat Material Overrides (`groundOverrides` rasterizer in `jw-chunk`):**  
   `zone.json` already defines `groundOverrides`, but the engine does not yet rasterize per-zone polygon/rect surface overrides into the terrain splatmap. Implementing a lightweight rasterizer in `jw-chunk` would let parks and plazas replace default dirt natively.
3. **Shared Observation — `qa_zones.py` vs `jw-bake` Ground Reference Mismatch:**  
   `qa_zones.py` G3b validates `y - hf.height(x, z)` (bilinear DEM), whereas `grade` (`jw-bake`) validates `y - hf.ground(x, z)` (51×51 triangulated chunk surface + `0.02 m` lift). Aligning `qa_zones.py` G3b to `hf.ground()` would eliminate false-positive conflicts on steep heightmap creases.
4. **Boundary Seams Documented:** `z30` meets neighbors along `c10_19..c16_19` borders (Bhagwandas Rd north/west, Prithviraj Rd south, Tonk Rd north/south, Adarsh Nagar east). All `z30` roads and compound walls terminate cleanly at chunk boundaries without modifying any neighbor chunk.
