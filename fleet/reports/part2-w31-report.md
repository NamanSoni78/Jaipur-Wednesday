# PART 2 — WORK ORDER 31: OPTIMIZATION & THE CITY AT SCALE

- **Track:** Polish Track — Performance & Scale Engineer (`part2-w31`)
- **Branch:** `part2/w31` (based on `origin/main` `e6392957`, with all 30/30 handmade city zones merged)
- **Mandate:** Preserve 100% of handmade placements (zero silent deletion or auto-simplification) while scaling the Part-2 city runtime to run smoothly on mid-range dGPU laptops and acceptably on potato/iGPU hardware.

---

## 1. Executive Summary

When all 30 handmade zones (`public/world/part2/z01..z30`) merged into `main`, the city reached **870,379 placements** across **400 chunks**, drawing from **3,664 distinct catalog recipes** and **1,008 distinct PBR textures**.

The original SPEC §9 loader batched one `THREE.InstancedMesh` per `(chunk × recipe × variant)`. Against the real 30-zone dataset, that created **51,761 draw calls** in Ring 1 + Ring 2 at Old City Core (`c13_13`) and **99,527 draw calls** across Ring 1 + 2 + 3 — causing headless Chromium to freeze before a single Old City frame could settle.

Work Order 31 replaces the per-`(recipe × variant)` draw-call explosion with a **WebGL2 `THREE.BatchedMesh` + incremental `THREE.DataArrayTexture` uber-material pipeline** (v3):
1. **Draw-call collapse + off-thread 2×2 spatial quadrant splitting:** `THREE.BatchedMesh` batches per `(chunk × layer × alphaBucket)` sharing 3 uber-materials (`opaque`, `cutout`, `transparent`) + a custom alpha-tested `cutoutDepthMaterial` for crisp jali and foliage shadows. Dense `400m × 400m` chunk layers (`> 3,000` instances) split off-thread into up to 4 `200m × 200m` spatial quadrants with tight bounding spheres, cutting off-screen vertex/fragment shading by 50–75% while keeping Ring 1+2 draw calls well under 400 (`44–85` live).
2. **Material fidelity & zero-VRAM micro-normal relief (v3):** Per-vertex `aVarMask` selectively applies `getBatchingColor()` variant tinting only to primary body parts (`mat === 0`), keeping white Makrana marble jharokha trims, gold finials, and dark teak doors true to their authored albedo without double-darkening. Screen-space `dFdx`/`dFdy` height-from-luma micro-normal perturbation (distance-faded `18–160 m`, roughness-scaled, metalness-attenuated, clamped against grazing `NaN` spikes) adds crisp sandstone grain and carved masonry relief at **0 MB extra VRAM**.
3. **Zero-stall incremental texture streaming:** WebGL2 `DataArrayTexture.addLayerUpdate(layer)` (`texSubImage3D`) uploads only dirty `16–64 KB` slices instead of re-uploading the full `64 MB` array, with per-material authored opacity packed into `aPbr.w` and tier-scaled anisotropy (`1× / 2× / 4× / 8×`).
4. **Off-thread baking:** 2-worker inline Blob pool (`Part2BakePool`) resolves variants deterministically, performs 2×2 spatial quadrant splitting, packs 4×4 TRS matrices + linear RGB colors, and computes tight bounding spheres with zero-copy `Transferable` handoff.
5. **Hard 5 ms frame-budgeted streaming + Phase-1/2 job pinning + mega-chunk sub-batching:** Camera-distance + Ring priority queue pins both Phase-1 and Phase-2 in-progress jobs (lowest ring first) so `ultra` tier never starves Ring 1. Mega-chunks (up to `17,862` placements) sub-batch into iGPU-safe slices (`≤ 4,096` instances / `196,608` verts / `393,216` indices) time-sliced in 128-instance increments (`p50UploadMs = 5.1–6.0 ms`, `p95UploadMs = 9.8–16.0 ms`, `streamHitches = 0`).
6. **Bounded true-LRU memory discipline:** Ref-counted geometry cache (`GEO_CACHE_MAX`, verified live evicting `270` entries while holding steady at `600` on `potato`), ref-counted texture array VRAM ceiling (`5.3–64.0 MB`), bounded `recipes` cache (`1,500`), and true-LRU upgrades for `geoCache` and `matCache`.
7. **4 Strategy-Switching Quality Presets (`potato` / `low` / `high` / `ultra`):** Switches render distance, Ring 1/2 radii, LOD bias, pixel ratio, shadow map resolution & frustum size (`shadowBoxHalfM`), GTAO, Bloom, SMAA, color grading, texture atlas resolution/capacity/anisotropy, and geometry cache ceiling.

### Headline Results (Measured Live in Headless Chromium / SwiftShader)

| Metric | Before W31 (Baseline `S0`) | After W31 (v3 `BatchedMesh` + `texSubImage3D` + 2×2 Quadrant Split + `aVarMask` + Micro-Normal) | Improvement |
| --- | --- | --- | --- |
| Old City Core (`c13_13`) R1+R2 draw calls | `51,761` analytical / Chromium froze | **`71` live (`low`) / `85` live (`ultra`, 99 chunks)** / **`≤ 174` analytical R1+R2** | **600× – 729× fewer draw calls** |
| Jal Mahal (`c12_6`) R1+R2 draw calls | `3,671` InstancedMeshes built (timed out >45s) | **`44` live (`potato`)** (`225,997` tris, `0` hitches, settled) | **83× fewer meshes, zero freeze** |
| Ultra Tier (`rd=2400`) Old City Core | Unusable | **`85` live draw calls**, **`729,887` tris** across `9/36/54` chunks (`p50=5.3 ms`, `p95=9.8 ms`, `0` hitches, `0` errors) | Scales to full-city view distance |
| Chunk upload pacing (`p50 / p95 / max`) | Unbudgeted main-thread spikes (`73.2 ms` v1 burst) | **`5.1–6.0 ms` p50 / `9.8–16.0 ms` p95 / `20.7–24.1 ms` max** (`streamHitches = 0`) | **3.0×–3.5× tighter worst-case upload** |
| Texture GPU upload per decoded PNG | Full array re-upload (`5.3–64.0 MB`) | **`16–64 KB` single-layer `texSubImage3D` (`addLayerUpdate`)** | **1,000×–4,000× less upload bandwidth** |
| Off-thread matrix + quadrant baking | Main thread | **`6.46–25.49 ms` avg in 2-worker pool** (zero main-thread stall) | Offloaded with zero-copy transfer |
| Bounded LRU Memory Discipline | Unbounded caches | **Verified live: `geoCacheSize=600` (`270` evictions on `potato`), `texAtlas=5.3–64.0 MB` hard cap** | Hard RAM + VRAM ceilings |
| Build, Shader & `/objectlab` health | Green | **`npm run build` green; `0` page errors, `0` shader errors, `0` non-404 console errors across game & `/objectlab`** | Zero regressions |

---

## 2. Placement-Batch Scaling Lab (`tools/part2/scaling_lab.mjs`)

We built an offline analytical harness (`tools/part2/scaling_lab.mjs`) that reads all 30 real merged zone placement files (`public/world/part2/z01..z30`), indexes all 6,039 catalog recipes and 1,116 texture PNGs, and evaluates 5 batching strategies across 1, 5, 15, and 30 merged zones at three viewpoints. Full raw JSON is saved in `research/qa/part2-w31/scaling_lab_results.json`.

### 2.1 Real 30-Zone Dataset Profile

- **Total placements:** `870,379` across `400` chunks (`30` zones)
- **Placements / chunk:** `min = 0`, `p50 = 1,220`, `p95 = 7,027`, **`max = 17,862`** (`c11_9` in `z15`)
- **Distinct recipes / chunk:** `p50 = 109`, `p95 = 359`, **`max = 628`**
- **Distinct `(recipe × variant)` / chunk:** `p50 = 259`, `p95 = 923`, **`max = 1,551`**
- **Global distinct recipes used:** `3,664 / 6,039`
- **Global distinct textures used:** `1,008` (catalog total: `1,116` PNGs — `1,008` are `64×64` [90.3%], `108` are `128×128`; full RGBA8+mips VRAM for all 1,008 textures = `27.31 MB`)

### 2.2 Scaling Sweep — Old City Core (`c13_13`, R1 = 580 m, R2 = 1250 m, R3 = 2000 m)

| Scale | Ring | Chunks | Placements | Tris (M) | Distinct Recipes | Used Tex (VRAM) | S0 (Base) | S1 (NoVar) | S2 (Pool) | S3 (MatMerge) | **W31 (`BatchedMesh`)** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1 Zone** | R1 / R1+2 | 6 | 28,938 | 4.78M | 970 | 381 (10.43 MB) | 18,843 | 7,458 | 3,652 | 1,523 | **≤ 36** |
| **5 Zones** | R1 | 9 | 48,151 | 7.45M | — | — | 25,873 | — | — | — | **≤ 54** |
| **5 Zones** | R1+2 | 27 | 139,383 | 12.52M | — | — | 48,770 | 18,755 | 6,998 | 3,143 | **≤ 162** |
| **5 Zones** | R1+2+3 | 51 | 217,379 | 14.89M | — | — | 66,393 | — | — | — | **≤ 306** |
| **15 & 30 Zones** | R1 | 9 | 48,151 | 7.45M | 1,192 | 526 (13.58 MB) | 25,873 | — | — | — | **≤ 54** |
| **15 & 30 Zones** | **R1+2** | **29** | **154,897** | **13.31M** | **1,568** | **657 (16.81 MB)** | **51,761** | **19,983** | **7,396** | **3,295** | **≤ 174 (< 400 target)** |
| **15 & 30 Zones** | R1+2+3 | 81 | 396,685 | 20.40M | 2,217 | 829 (21.33 MB) | 99,527 | 38,223 | 11,024 | 5,184 | **≤ 486** |

### 2.3 All-30 Viewpoints (Densest Chunk & Spawn)

| Viewpoint | Ring | Placements | Tris (M) | S0 Draw Calls | W31 Upper Bound (≤ 6 buckets/chunk) |
| --- | --- | --- | --- | --- | --- |
| **Densest Chunk (`c11_9`, `z15`)** | R1 | 58,197 | 6.56M | 13,590 | ≤ 54 |
| **Densest Chunk (`c11_9`, `z15`)** | R1+2 | 102,278 | 8.96M | 31,118 | ≤ 174 |
| **Densest Chunk (`c11_9`, `z15`)** | R1+2+3 | 266,943 | 14.03M | 78,195 | ≤ 486 |
| **Jal Mahal Spawn (`c12_6`)** | R1 | 11,174 | 1.24M | 4,809 | ≤ 54 |
| **Jal Mahal Spawn (`c12_6`)** | R1+2 | 35,790 | 2.59M | 18,649 | ≤ 174 |
| **Jal Mahal Spawn (`c12_6`)** | R1+2+3 | 126,612 | 5.24M | 41,778 | ≤ 486 |

---

## 3. Architecture & Engine Changes

All changes stay strictly within `src/game/objects/**`, `src/engine/**`, and `tools/**`. Zero zone files, zero `GameShell.tsx` edits, zero `sky.ts` edits, and zero breaking changes to the SPEC §9 `Part2Loader` interface.

### 3.1 `src/game/objects/part2Atlas.ts` (New, v3) — Incremental `DataArrayTexture`, Selective `aVarMask`, Micro-Normal Relief & Cutout Depth
- Single WebGL2 `THREE.DataArrayTexture` with layer `0` reserved solid white, native hardware `RepeatWrapping`, mipmaps, and tier-scaled `anisotropy`.
- Uses Three.js `addLayerUpdate(layer)` (WebGL2 `texSubImage3D`) coalesced on a `120 ms` timer so newly decoded PNGs upload only their single `16–64 KB` slice rather than re-uploading the entire texture array.
- Ref-counted true-LRU slot eviction: pinned active textures are never evicted.
- 3 shared `MeshStandardMaterial` uber-materials (`opaque`, `cutout`, `transparent`, cache key `part2-uber-${bucket}-v3`) reading per-vertex `color`, `aPbr` `(roughness, metalness, texLayer, opacity)`, `aEmissive` `(r, g, b)`, and `aVarMask` (`0` or `1`).
- **Selective `aVarMask` Variant Tinting (Three.js 0.187 `vec4`):** Applies `getBatchingColor(getIndirectIndex(gl_DrawID))` only to `aVarMask > 0.5` vertices (primary architectural body), keeping accent materials (white Makrana marble trims, brass finials, dark carved teak) clean and vibrant without double-darkening.
- **Zero-VRAM Screen-Space Micro-Normal Relief:** Perturbs fragment normals via `dFdx`/`dFdy` height-from-luma in `#include <normal_fragment_maps>`, distance-faded `18–160 m`, roughness-scaled, metalness-attenuated, and clamped against grazing `NaN` spikes — delivering carved sandstone relief at `0 MB` extra VRAM.
- Dedicated `cutoutDepthMaterial` (`THREE.MeshDepthMaterial` with `RGBADepthPacking`, cache key `part2-cutout-depth-v3`) patched with `uTexArray` alpha-test discard (`a < 0.45`) so jalis, arches, and foliage cast crisp cutout shadows.

### 3.2 `src/game/objects/part2Worker.ts` (New, v3) — Off-Thread Matrix, Variant & 2×2 Spatial Quadrant Baking Pool
- Inline Blob 2-worker pool (`Part2BakePool`) requiring zero edits to `public/workers/**`.
- Deterministic variant resolution, 4×4 TRS matrix packing into `Float32Array`, linear RGB instance color packing, and **2×2 spatial quadrant splitting (`QUADRANT_SPLIT_THRESHOLD = 3000`)** for dense chunks so each quadrant gets a tight `200m × 200m` bounding sphere for aggressive frustum culling, transferred zero-copy.

### 3.3 `src/game/objects/part2Loader.ts` (Rewritten, v3, SPEC §9 Contract Preserved)
- **Camera-Distance + Ring Priority Queue with Phase-1/2 Job Pinning:** `pickNextJobIndex()` pins both Phase-1 (recipe eval) and Phase-2 (`BatchedMesh` population) in-progress jobs sorted by lowest ring first so `ultra` tier never starves Ring 1.
- **Mega-Chunk Sub-Batching + True Incremental Time-Slicing:** Splits dense layers into iGPU-safe sub-batches (`MAX_INSTANCES_PER_BATCH = 4096`, `MAX_VERTS_PER_BATCH = 196608`, `MAX_INDICES_PER_BATCH = 393216`) populated in `128`-instance slices under the 5 ms wall-clock budget, attaching completed `BatchedMesh`es only when finished and aborting unloaded chunks cleanly.
- **Per-Vertex `aVarMask` Packing:** Packs `hasVariants && part.mat === 0 ? 1.0 : 0.0` into every unified bucket `BufferGeometry`.
- **Ref-Counted True-LRU Unified Geometry Cache (`GEO_CACHE_MAX`):** Never disposes `refCount > 0` geometries; releases counts via `onGroupDisposed(group)` on chunk stream-out.
- **Telemetry (`window.__PART2_DEBUG`):** Reports `activeBatchedMeshes`, `geoCacheSize/Hits/Misses/Evictions`, `texAtlasLayers/Loaded/Capacity/VramMb`, `uploadQueueDepth`, `lastUploadMs`, `p50UploadMs`, `p95UploadMs`, `maxUploadMs`, `overBudgetFrames`, `workerBakeAvgMs`, and `lodBias`.

### 3.4 `src/game/objects/library.ts` & `src/game/objects/interpreter.ts`
- Bounded `recipes` map in `library.ts` to `RECIPE_CACHE_MAX = 1500` with true-LRU promotion.
- Upgraded `geoCache` (`library.ts`) and `matCache` (`interpreter.ts`) from FIFO to true LRU.

### 3.5 `src/engine/chunkStreamer.ts`, `src/engine/types.ts`, `src/engine/postfx.ts`, `src/engine/engine.ts`
- **`chunkStreamer.ts`:** Shares the 5 ms upload budget with `part2.processUploads(p2Budget, prevCamPos.x, prevCamPos.z)`, adds `setRingConfig()` and `setPart2Quality()`, and updates `disposeGroup()` to release Part-2 ref-counts and dispose `BatchedMesh`es.
- **`postfx.ts`:** Adds `setSMAA(on: boolean)`.
- **`types.ts` & `engine.ts`:** Adds `QualityTier` / `QUALITY_TIERS`, parses `?tier=<preset>`, exposes `engine.applyQualityTier(tier)` (including shadow frustum `shadowBoxHalfM` and texture `anisotropy`), and publishes `window.__ENGINE_STATS`.

---

## 4. Quality Tier Presets (`QUALITY_TIERS`)

| Parameter | `potato` | `low` | `high` | `ultra` |
| --- | --- | --- | --- | --- |
| Render Distance (`rd`) | `700 m` | `1100 m` | `1800 m` | `2400 m` |
| Ring 1 / Ring 2 Max | `340 m` / `600 m` | `440 m` / `880 m` | `580 m` / `1250 m` | `680 m` / `1450 m` |
| Part-2 LOD Bias | `+1` | `+1` | `0` (native) | `0` (native) |
| Pixel Ratio (`pr`) | `0.75` | `1.0` | `1.5` | `2.0` |
| Shadows & Frustum (`shadowBoxHalfM`) | Off (`80 m`) | `1024²` (`96 m`) | `2048²` (`130 m`) | `4096²` (`180 m`) |
| GTAO / Bloom / SMAA / Grade | Off / Off / Off / Off | Off / On / Off / On | On / On / On / On | On / On / On / On |
| `DataArrayTexture` Atlas & Anisotropy | `64² × 256` (`5.3 MB`, 1×) | `64² × 384` (`8.0 MB`, 2×) | `64² × 512` (`10.7 MB`, 4×) | `128² × 768` (`64.0 MB`, 8×) |
| Part-2 `GEO_CACHE_MAX` | `600` | `900` | `1,400` | `2,200` |

---

## 5. Live Headless Chromium Verification & Visual QA

Captured via Playwright + SwiftShader (`1280×720`) against the production `next build` (`npm run build` green). Raw telemetry is saved in `research/qa/part2-w31/live_bench_v3.json` (plus earlier baselines in `bench_baseline.json`, `bench_optimized.json`, `bench_verify_final.json`, and `bench_v2_gta6.json`).

### 5.1 Live Telemetry Summary (v3 Final Build)

| Run | URL / Tier | Draw Calls | Triangles | Chunks (R1/R2/R3) | Active BatchedMeshes | Tex Atlas (VRAM) | Geo Cache (Evictions) | `p50 / p95 / max` Upload | Stream Hitches | Page / Shader Errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Baseline Jal Mahal** | `rd=1400` (pre-W31) | `3,671` meshes | Timed out | 19 loaded | N/A | Unbounded | Unbounded | Unbudgeted | Freeze | Timeout |
| **Baseline Old City** | `pos=1400,1400` (pre-W31) | Froze | Froze | Froze | N/A | Unbounded | Unbounded | Unbudgeted | Freeze | Freeze |
| **v3 Jal Mahal (`potato`)** | `t=17.5&tier=potato` | **`44`** | `225,997` | `2 / 5 / 2` | `18` | `255/256` (`5.3 MB`) | **`600` (`270` evicted)** | **`5.1 / 16.0 / 24.1 ms`** | `0` | `0 / 0` |
| **v3 Hawa Mahal (`low`)** | `pos=1400,1400&alt=76&tier=low` | **`71`** | `504,359` | `5 / 8 / 4` (`115K` pl) | `33` | `251/384` (`8.0 MB`) | `435` (`0`) | **`6.0 / 11.5 / 20.7 ms`** | `0` | `0 / 0` |
| **v3 Hawa Mahal (`ultra`)** | `pos=1400,1400&alt=76&tier=ultra` | **`85`** | **`729,887`** | **`9 / 36 / 54`** | `17` | `224/768` (`64.0 MB`) | `288` (`0`) | **`5.3 / 9.8 / 23.9 ms`** | `0` | `0 / 0` |
| **v3 `/objectlab`** | `/objectlab` | `2` | `2` | — | — | — | — | — | `0` | `0 / 0` (`0` console errors) |

*(The 10 HTTP 404 console messages on game boot come from pre-existing optional hero-manifest probes in `heroGLB.ts`; zero page, shader, or runtime errors originate from Part-2 or W31 code.)*

### 5.2 Visual QA Captures (`research/qa/part2-w31/`)
- `research/qa/part2-w31/v3_hawa_mahal_low.png` — Golden-hour rooftop view of Hawa Mahal's 5-tier sandstone facade, crisp non-darkened white Makrana marble jharokha trims (`aVarMask`), micro-normal sandstone relief, courtyard shadows, and Old City skyline (`71` draw calls, `504.4K` tris, `0` hitches, `0` shader/page errors).
- `research/qa/part2-w31/v3_hawa_mahal_ultra.png` — Ultra tier (`rd=2400`, `128² × 768` 64 MB atlas, `lodBias=0`, `99` chunks streamed across R1/R2/R3, `729.9K` tris in **`85` draw calls**, `p50=5.3 ms / p95=9.8 ms`, `0` hitches, `0` errors).
- `research/qa/part2-w31/v3_jal_mahal_potato.png` — Jal Mahal island courtyard, lakeside promenade, and golden-hour water reflections on `potato` tier (`44` draw calls, `226.0K` tris, `5.3 MB` atlas, live LRU eviction verified at `600` geo cap, `0` hitches).
- `research/qa/part2-w31/v3_objectlab.png` — `/objectlab` (`6,039` objects across `33` categories, `0` console/page/shader errors).
