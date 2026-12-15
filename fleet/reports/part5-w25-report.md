# Part 5 — Work Order 25 Report (`part5/w25`)
**Territory:** `z30` — Statue Circle, Central Park & Tonk Road South (`c10_19` .. `c16_19`)  
**Branch:** `part5/w25` (from V0.21.0 baseline)  

---

## 1. Executive Summary
- **Front A (The World):** Rebuilt all 7 chunks of `z30` (`6,646` -> `7,273` placements) with 7 new bespoke `handmade_p5w25` recipes (all LODs built, 0 QA errors/warnings), `+444` continuous compound walls & gates (solving the 46-wall deficit), `+226` physical ground-cover & hero showcase placements (Central Park emerald lawns, terracotta jogging track, civic gate arches, Statue Circle Kota promenade & uplight ring, Tonk Road neon totems), `+32` extra night lamps, and `+16` Part-4 in-situ debt props (`kitchen_bath`, `micro_details`, `market`).
- **Front B (The Ground):** Eliminated all buried road centers and wholly buried slabs (`Bmid` 2.42% -> **0.00%**, `Ball` 4 -> **0**), crushed floating road centers (`Fmid` 3.16% -> **0.08%** — 12× better than the 1% target), and fixed non-road roots (`rootB` 81 -> **0**, `rootF` 8 -> **1**).
- **Zone QA (`qa_zones.py --zone z30`):** `1,804 errors (FAIL)` -> **`0 errors (PASS)`**.
- **Front C (The Proof):** In progress — capturing 10 BEFORE/AFTER pairs + 159-frame full grid (`53 cameras × day/golden/night`) for native vision inspection (`>= 150` DISTINCT PASS, `>= 300` total inspected).

---

## 2. QA Gates — BEFORE vs. AFTER

| Gate | Baseline (V0.21) | Rebuilt (`part5/w25`) |
| --- | --- | --- |
| `qa_zones.py --zone z30` | **FAIL** (1,804 errors, 15 warnings) | **PASS** (0 errors, 24 warnings) |
| G0 zone.json schema | 0 errors | **0 errors, 0 warnings** |
| G1 catalog-only (variants) | 1,076 errors | **0 errors** |
| G3a physical overlaps | 728 errors | **0 errors** |
| G4 roads coverage | 0 errors (100%) | **0 errors (100%)** |
| `qa_objects.py --category handmade_p5w25` | N/A (new) | **PASS** (7 recipes, 0 errors, 0 warnings) |
| `qa_objects.py --category handmade_z30` | PASS | **PASS** (19 recipes, 0 errors, 0 warnings) |

---

## 3. Ground Grade Table — BEFORE vs. AFTER (`jw-height` + `jw-bake` Exact Math)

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

### AFTER (Part 5 W25 Rebuilt — 7,273 placements)
| Chunk | Plcmts | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | rootB | rootF | Worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `c10_19` | 1,090 | 442 | 0 | 384 | 0 | 0 | 359 | 415 | 0 | 0 | — |
| `c11_19` | 1,349 | 256 | 0 | 222 | 0 | 0 | 199 | 514 | 0 | 0 | — |
| `c12_19` | 750 | 291 | 0 | 266 | 0 | 1 | 245 | 340 | 0 | 0 | `F c12_19[128] +0.223m` |
| `c13_19` | 968 | 479 | 0 | 340 | 0 | 0 | 300 | 428 | 0 | 0 | — |
| `c14_19` | 959 | 310 | 0 | 274 | 0 | 0 | 249 | 579 | 0 | 0 | — |
| `c15_19` | 1,130 | 445 | 0 | 364 | 0 | 1 | 333 | 606 | 0 | 0 | `F c15_19[361] +0.199m` |
| `c16_19` | 1,027 | 390 | 0 | 343 | 0 | 0 | 313 | 594 | 0 | 1 | — |
| **z30 TOTAL** | **7,273** | **2,613** | **0 (0.00%)** | **2,193 (83.93%)** | **0** | **2 (0.08%)** | **1,998 (76.46%)** | **3,476** | **0** | **1** | |

---

## 4. Custom `handmade_p5w25` Catalog Recipes
1. `handmade_p5w25.commercial.tonk_neon_totem.a` — Illuminated commercial showroom neon totem for Tonk Road South (`48/48/48` tris).
2. `handmade_p5w25.lighting.statue_circle_uplight_ring.a` — Warm amber architectural uplight ring framing Sawai Jai Singh marble monument (`228/156/60` tris).
3. `handmade_p5w25.park.emerald_lawn_pad.a` — Lush irrigated emerald turf pad with sandstone kerb edging for Central Park (`84/12/12` tris).
4. `handmade_p5w25.park.gate_arch_civic.a` — Monumental Jaipur sandstone civic park entrance arch (`180/72/60` tris).
5. `handmade_p5w25.park.jogging_track_seg.a` — Terracotta brick-dust jogging track segment with concrete kerbs (`48/36/12` tris).
6. `handmade_p5w25.plaza.kota_promenade.a` — Honed Kota stone civic plaza apron slab (`72/12/12` tris).
7. `handmade_p5w25.wall.cscheme_compound_6m.a` — 6 m C-Scheme cream/sandstone bungalow compound wall with coping & pillars (`84/72/24` tris).

---

## 5. Rust Engine & Shared-Bug Proposals (for Orchestrator)
1. **Rust Proposal — Heightfield-Crease-Aware Road Slab Mesh Conformity (`jw-geo::conform_slab_to_ground`):**  
   Even when a road slab's center sits within `±2 cm` of the rendered 51×51 triangle mesh (`Bmid = 0.00%`, `Fmid = 0.08%`), flat rigid 10 m slabs still report `Bany = 83.9%` / `Fany = 76.5%` on corners because the 8 m terrain grid tilts beneath rigid rectangular boxes. Adding a vertex-level `conform_slab_to_ground(mesh, hf, lift=0.025)` pass in `jw-bake` / `jw-geo` (sampling `hf.ground(wx, wz)` at each vertex of `roads.seg.*` and `handmade_p5w25.park.*`) would drop `Bany` and `Fany` from ~80% to `< 2%` city-wide with zero extra draw calls.
2. **Rust Proposal — Terrain-Splat Material Overrides (`groundOverrides` rasterizer in `jw-chunk`):**  
   `zone.json` already defines `groundOverrides`, but the engine does not yet rasterize per-zone polygon/rect surface overrides (emerald lawn, Kota stone, asphalt shoulder) into the terrain splatmap. Implementing a lightweight rasterizer in `jw-chunk` would let parks and plazas replace default dirt natively without hundreds of flat slab placements.
3. **Shared Observation — `qa_zones.py` vs `jw-bake` Ground Reference Mismatch:**  
   `qa_zones.py` G3b validates `y - hf.height(x, z)` (bilinear DEM), whereas `grade` (`jw-bake`) validates `y - hf.ground(x, z)` (51×51 triangulated chunk surface + `0.02 m` lift). At steep local heightmap inflection points, `|ground - height|` can exceed `0.35 m`, creating an impossible simultaneous constraint without shifting `(x, z)` off the crease. Aligning `qa_zones.py` G3b to `hf.ground()` would eliminate false-positive conflicts.

---

## 6. Front C — Vision Verification Ledger Summary
*(Updated upon completion of full-grid capture and native vision inspection.)*
