# Part3 W1 · Engine, graphics and Rust

Branch `plan3/w1` began at `f18672c`. Version and merge decisions belong to the orchestrator. The catalog, world chunks and ObjectLab are inputs. I did not change their contracts.

## Initial work plan

1. Establish fixed cameras, independent render and memory telemetry, an exact TypeScript byte reference and a gold-sample ObjectLab baseline.
2. Separate recipe authoring from delivery. Bake versioned mesh, transform, height and texture packs. Validate every recipe, every LOD, every chunk including overlays and both ground grids before enabling the worker path. Keep plain JSON and PNG operational on machines without Rust.
3. Add the F3 dashboard. Bound startup and streaming work. Measure texture residency, geometry reuse, distant landmarks, upload stalls, post-processing and GC using the same cameras.
4. Fit road surfaces to rendered grade and vary the terrain by slope, moisture and road proximity. Share clearance math between the Part 5 CLI and the debug overlay.
5. Calibrate daylight, shade, night, lamp pools, emissive windows, sky reflections and water. Re-run shader smoke tests and inspect repeated fixed-camera grids. Report outstanding visual or hardware limits alongside the evidence.

## V0.20 findings

The development walk on port 3000 covered 32 cameras. All 32 have individual review notes. The ranges below are the 24 survey views at 640×360, CSS pixel ratio 1, 800 m, headless Chromium with ANGLE SwiftShader. The eight additional named-road views used 512×288 and 680 m to reproduce contention. These are observations during streaming. Some development browsers overlapped. Matched production camera evidence is separate.

| Tier | FPS | p50 ms | p99 ms | GL geometry MiB | GL textures MiB | JS heap MiB | Renderer PSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| potato | 1.11–2.11 | 450–883 | 533–1083 | 9.59–32.20 | 50.30–52.42 | 89–196 | 329–570 |
| low | 0.42–1.32 | 700–2400 | 933–2850 | 8.37–31.14 | 59.80–61.79 | 91–122 | 322–397 |
| high | 0.41–0.85 | 1167–2400 | 1333–3033 | 13.26–49.68 | 93.66–94.78 | 74–150 | 321–446 |
| ultra | 0.32–0.81 | 1217–3183 | 1367–4483 | 2.98–27.01 | 188.83–190.62 | 111–217 | 355–516 |

The original five-scene smoke printed `SMOKE TEST: ALL PASS` with `part2:null` five times. Four screenshots had identical bytes and showed the loading screen. The original Python harness also used software rendering. It exited during streaming in all six world cases.

| Original bench_live case | Elapsed s | Last HUD FPS | Draws | Triangles | Active handmade batches | Resource errors | Missing files |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| jal_mahal | 34.9 | 0 | 56 | 93882 | 0 | 0 | 10 |
| old_city | 46.0 | 0 | 38 | 37394 | 0 | 387 | 10 |
| tier_potato | 19.8 | 0 | 11 | 21187 | 0 | 0 | 10 |
| tier_low | 40.5 | 1 | 30 | 37627 | 0 | 227 | 10 |
| tier_high | 75.5 | 0 | 38 | 37394 | 0 | 661 | 10 |
| tier_ultra | 83.4 | 0 | 38 | 37394 | 0 | 755 | 10 |

Ultra also hit the 45 s screenshot timeout. The ObjectLab case loaded in 6.3 s without errors.

### Defects observed before changes

* Hawa Mahal and Johari Bazar showed unlit maroon shade and large bare patches where thousands of parallel recipe fetches failed. A cancelled Strict Mode boot could own the live debug counter.
* Ajmer Road asphalt disappeared between isolated bands of markings. Science Park showed floating markings and lit daytime fixtures. The separate Jhotwara viaduct view showed a repeated brown texture and no readable road edge.
* The Nahargarh hillside ended against empty sky. A shadow camera lost depth along the light axis away from the origin.
* The Jal Mahal lake contained a broad pale reflection larger than the dark palace, even when the palace itself was missing. Long parallel streaks crossed the water.
* At night the city alternated between dark silhouettes, repeated window rows and local orange washes that obliterated nearby walls.
* The Ajmer high trace recorded 1,538 draws before the first handmade batch. An independent frustum test found 757 visible landmark primitives outside 800 m. The trace ended at 1,599 draws, 3,165,820 triangles and five queued uploads. Eight measured frame intervals gave 0.43 FPS and 2,483 ms p99. Chromium reported 31 minor and five major collections. The heap snapshot attributed 113,021,364 bytes to JS ArrayBuffer backing data. Renderer PSS was 458,756 KiB. PSS includes shared process costs and overlaps the heap.

### ObjectLab reference

All 126 reference cases reached the requested LOD, 16 instances and a nonzero triangle count with the reference cube on. The 14 samples were checked under day, golden and night lighting. Existing deep shadow on the waste bins, close-cropped tanks and simplified LOD2 doors and jalis are visible in the reference. The studio keeps its own lighting.

## Core and delivery

`npm run bake` writes an ignored `rust/baked/` generation. `--catalog-only` uses a separate directory. `npm run bake:watch` re-exports when inputs change. `npm run wasm:build` regenerates the committed worker bindings. Ordinary npm authors use the committed module and can still use the source path. No upload or authoring action requires Rust.

The independent comparison in `tools/qa/v021/parity.mjs` runs the existing TypeScript interpreter, the synchronous W31 worker, the native mesh pages and the committed WASM module. Source checks include unknown fields, provenance and whitespace. The render path keeps the original little-endian Float32 attributes and Uint32 indices. A 16-bit style index replaces 11 repeated floats per vertex. Material order, reindexing, tint, transform and quadrant bounds are compared separately. The baker resolves each distinct double-precision angle through one Node invocation to avoid last-bit differences between V8 and native trigonometry.

Full export on this 2-vCPU Linux machine, release binary already compiled, Chromium active in the background, in seconds.

| Export | Mesh | With texture conversion | World and height | Total including source sidecar |
| --- | ---: | ---: | ---: | ---: |
| Catalog only | 3.397 | 7.329 | — | 8.277 |
| Full | 6.959 | 10.879 | 2.772 | 16.944 |

BC3 initially gave 28.75 dB. The native BC7 encoder uses a separate alpha index when needed. On all 1,116 PNGs it achieved 33.80 dB visible RGB PSNR, alpha RMSE 2.018 in 8-bit units and zero changes at the 0.45 cutout threshold over 5,898,240 base-level texels. `node tools/qa/v021/atlas-webgl.mjs` independently read back 16 layers per size. Both returned GL error 0, maximum channel difference 0. The original PNG files round-trip byte for byte.

### Worker benchmark

`npm run bench:wasm` used Node 24.22.3 and LOD0. The [raw iterations](../../research/qa/plan3/core/wasm-bench.json) alternate execution order after three warm-ups. Each of 15 observations averages two combined builds or 16 chunk-only calls. Both start with resident inputs. JS evaluates each distinct recipe once and bakes transforms. WASM assembles precomputed page data into alpha buckets and expands the transforms. This is an in-memory CPU test. HTTP, decompression, worker messaging, material setup, draw time and rendering FPS are measured separately.

| Chunk | Placements | Recipes | JS ms | WASM ms | Wall speedup | Thread CPU speedup | Transforms only JS / WASM ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| c11_15 | 6,641 | 1,455 | 193.966 | 22.366 | 8.67× | 10.49× | 9.055 / 0.406 |
| c11_9 | 17,862 | 262 | 52.204 | 2.834 | 18.42× | 17.83× | 13.987 / 3.407 |
| c12_15 | 8,471 | 1,338 | 189.475 | 22.865 | 8.29× | 11.72× | 10.741 / 0.538 |

The production camera sweep shared the CPU during these timings. The assembled pages replace repeated interpreter work. The ratios do not predict a frame-rate multiplier.

## Grade survey for Part 5

Run `npm run grade -- --top 8` or `npm run grade -- --json`. [Full CLI output](../../research/qa/plan3/runs/grade.txt) and [Ajmer Road F4 capture](../../research/qa/plan3/diagnostic1/ajmer-high-day.webp) show the original placement elevations. F4 selects centre, worst footprint, pivot and off. Red means below tolerance and cyan means above. Ground includes the 2 cm lift and follows the actual mesh diagonal. A 5×5 sample over a rotated slab estimates the range between it and the rendered surface. The samples cannot recover missing DEM measurements.

| Zone | Slabs | Centre below −1 cm | Entire slab below | Centre above 18 cm | Example |
| --- | ---: | ---: | ---: | ---: | --- |
| z27 | 7,432 | 1,345 | 79 | 85 | c6_14[273] −0.382 m |
| z23 | 4,767 | 796 | 41 | 47 | c12_18[132] −0.588 m |
| z14 | 5,331 | 785 | 46 | 42 | c9_10[93] −1.011 m |

Of 112,272 slabs, 9,644 centres were buried and 9,274 floated. Only 604 were wholly buried. Of 101,824 eligible root placements, 4,554 were below −12 cm and 2,202 above 18 cm. Check for decks and intentional offsets before making changes. At Ajmer Road, four of 195 centres in the overlay were red and seven cyan. The selected green centre had a +6.4 cm clearance but the footprint ranged from −4.6 to +17.3 cm.

## Rendering iteration log

* The first assembled grid restored missing content yet retained an orange cast, repeated light panels and road gaps. The [ledger](../../tools/qa/ledger-v021/ledger.jsonl) records the individual defects. The second grid tests the terrain before the lighting change.
* The [sky and ground smoke](../../research/qa/plan3/runs/smoke5) returned `SMOKE TEST: ALL PASS` for 12 populated scenes. It still reflected an artificial bright palace at night. The new probe renders the closest visible water plane and uses a sky fallback at other heights. Solar elevation now controls the water's night factor directly.
* The first pane build omitted the new attribute on alternate LODs. The corrected upload path prepares all three levels. Shared street illumination uses a 1 MiB RGBA8 field, near direct lights, and one glint batch. Overlapping pool energy saturates. Wall spill is approximate and has no per-lamp occlusion.
* Walled City c13_14 source b434 has nine pieces including a parapet and arches without a closed body. Johari Bazar has an overlapping median at the crossing. Nahargarh has disconnected upper details. Keep the Part 2 suppression contract. Part 5 should review those placements.
* Hardware FPS, full-speed crossing stalls and whole-tab memory caps remain unverified on this software adapter. Browser measurements made during concurrent smoke runs cannot establish a comparable performance delta.

## Proposed CI job

Use a Linux runner with Node 24, stable Rust, a committed WASM module, and the checked-out world. This is a proposal for the orchestrator.

```yaml
jobs:
  render:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 24
      - run: rustup component add rustfmt clippy
      - run: npm ci
      - run: npm install --no-save --package-lock=false playwright
      - run: npx playwright install --with-deps chromium
      - run: npm run rust:check
      - run: npm run bake
      - run: npm run bake -- --check
      - run: node --experimental-strip-types --test tools/qa/v021/*.test.mjs
      - run: npx tsc --noEmit
      - run: npm run build
      - run: |
          npm run start -- -p 3155 &
          curl --retry 30 --retry-connrefused --fail http://localhost:3155/jw/manifest
          EXPECT_BACKEND=wasm-bc7 node tools/qa/v020_smoke.mjs
```

## Review checkpoint

**Draft.** The [visual audit](../../research/qa/plan3/runs/audit17) exits 1. All 460 reviewed frames have distinct verified hashes. The 64 scored views include 54 survey cameras and ten details. Three of six supplementary Low views passed. Walled City, the bazaar and Nahargarh still have placement gaps or overlaps. The third sweep passed 10 of 64. The candidate passed 40 of 64 (62.5%). The 90% threshold requires 58. Night readability and water had zero rubric failures. A readable night can still fail on geometry.

| Scored set | Pass | Remaining issue |
| --- | ---: | --- |
| Walled City | 6/9 | Detached ornaments on Potato |
| Johari Bazar | 0/9 | Sidewalk overlaps the painted crossing |
| Jal Mahal | 9/9 | No water failures at these views |
| Nahargarh | 0/9 | Gap beneath a crown above the fort approach |
| Ajmer | 9/9 | See separate road close-up |
| Railway | 9/9 | Detail falls off at distance |
| Details | 7/10 | Median and markings at Ajmer, unsupported market arches and broken Science Park roads |

### Facade support and cost

The optional JWS1 section carries original source references. The renderer groups aligned panels within each building and adds instanced recessed walls, lit arches and fort supports. It leaves the collision data, placement heights and suppressed footprints alone. Compare [day before](../../research/qa/plan3/smoke16/walled_city_day.webp) and [day after](../../research/qa/plan3/smoke17/walled_city_day.webp), then [night before](../../research/qa/plan3/smoke16/walled_city_night.webp) and [night after](../../research/qa/plan3/smoke17/walled_city_night.webp). The Walled City night smoke view increased from 361,424 to 397,352 triangles and from 78 to 82 calls. This extra geometry needs a hardware cost check.

[ObjectLab](../../research/qa/plan3/runs/lab-diff17) returned byte-identical PNGs on 126/126 comparisons across 14 gold samples, three light settings and three LODs with batch 16 and the reference cube. Triangles, geometry counts, draws, instances and effective LOD matched. The texture counter differed on 57 pairs. The reason remains unresolved.

The [earlier](../../research/qa/plan3/runs/native-cpu11) and [later](../../research/qa/plan3/runs/native-cpu13) Node loader fixtures used native preset distances. Geometry includes vertex and index buffers across all assembled batches. Culling time is the median while moving the camera. CPU contention varied. Visible counts and triangle totals agreed in every initial and moved view.

| Camera | Geometry MiB before → after | Cull ms before → after | Initial visible instances |
| --- | ---: | ---: | ---: |
| Walled high | 105.57 → 57.12 | 1.841 → 0.325 | 4570 |
| Bazaar high | 131.79 → 89.58 | 1.925 → 0.519 | 6948 |
| Walled ultra | 147.37 → 68.28 | 8.288 → 0.392 | 4575 |
| Bazaar ultra | 170.86 → 97.61 | 3.316 → 0.526 | 7145 |

| Additional subsystem | Storage or limit |
| --- | ---: |
| BC7 object textures, full mip chains | 7.55 MiB |
| BC7 terrain colors and terrain/water normals | 2.67 MiB |
| Material parameter table | 2 MiB |
| Height lattice | 3.82 MiB |
| Worker decoded mesh pages | 24 MiB potato, 56 MiB otherwise |

[GPU readback](../../research/qa/plan3/runs/readback12) sampled 40 layers. All four tests reported zero mismatching channels. These figures exclude driver overhead and browser memory. A GTX 1650 and integrated GPU were unavailable. Sustained 60/30 FPS, 25 ms p99, tab caps and hitch-free border transitions remain unverified.

### Lighting on the fixed cameras

Each cell gives exposure, directional intensity, hemisphere intensity and probe strength. The day, evening and night samples use local times 10:00, 17:30 and 21:30 on day 80. Low uses the supplementary cameras.

| Preset | Day | Golden | Night |
| --- | --- | --- | --- |
| potato | 1.053 / 3.151 / 1.314 / 0.652 | 1.075 / 2.850 / 1.300 / 0.663 | 1.480 / 0.655 / 1.600 / 0.780 |
| low | 1.053 / 3.151 / 1.314 / 0.652 | 1.075 / 2.850 / 1.300 / 0.663 | 1.480 / 0.655 / 1.600 / 0.780 |
| high | 1.053 / 3.151 / 1.314 / 0.652 | 1.075 / 2.850 / 1.300 / 0.663 | 1.480 / 0.655 / 1.600 / 0.780 |
| ultra | 1.053 / 3.151 / 1.314 / 0.652 | 1.075 / 2.850 / 1.300 / 0.663 | 1.480 / 0.655 / 1.600 / 0.780 |

### Peak observed allocations by preset

MiB maxima across individual camera snapshots. The atlas is included in textures. The process figures include other allocations and can peak in different scenes. These samples cannot certify total tab memory.

| Preset | Geometry | Textures | Atlas | Renderbuffers | Renderer PSS | GPU process PSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| potato | 13.71 | 22.81 | 3.91 | 1.58 | 559.53 | 180.61 |
| low | 14.82 | 31.99 | 9.55 | 1.64 | 505.65 | 224.60 |
| high | 53.67 | 61.58 | 9.55 | 2.06 | 676.70 | 320.72 |
| ultra | 35.53 | 160.16 | 9.55 | 2.77 | 696.84 | 395.39 |

### Ten fixed views across iterations

These pairs use the earlier loaded third sweep. The V0.20 production baseline failed to settle.

| View | Earlier | Candidate |
| --- | --- | --- |
| walled-high-day | [pass3](../../research/qa/plan3/pass3/walled-high-day.webp) | [final](../../research/qa/plan3/final/walled-high-day.webp) |
| walled-high-night | [pass3](../../research/qa/plan3/pass3/walled-high-night.webp) | [final](../../research/qa/plan3/final/walled-high-night.webp) |
| nahargarh-high-day | [pass3](../../research/qa/plan3/pass3/nahargarh-high-day.webp) | [final](../../research/qa/plan3/final/nahargarh-high-day.webp) |
| jal-high-night | [pass3](../../research/qa/plan3/pass3/jal-high-night.webp) | [final](../../research/qa/plan3/final/jal-high-night.webp) |
| water-high-dawn | [pass3](../../research/qa/plan3/pass3/water-high-dawn.webp) | [final](../../research/qa/plan3/final/water-high-dawn.webp) |
| water-high-night | [pass3](../../research/qa/plan3/pass3/water-high-night.webp) | [final](../../research/qa/plan3/final/water-high-night.webp) |
| glass-high-day | [pass3](../../research/qa/plan3/pass3/glass-high-day.webp) | [final](../../research/qa/plan3/final/glass-high-day.webp) |
| window-high-night | [pass3](../../research/qa/plan3/pass3/window-high-night.webp) | [final](../../research/qa/plan3/final/window-high-night.webp) |
| rail-high-night | [pass3](../../research/qa/plan3/pass3/rail-high-night.webp) | [final](../../research/qa/plan3/final/rail-high-night.webp) |
| ajmer-high-golden | [pass3](../../research/qa/plan3/pass3/ajmer-high-golden.webp) | [final](../../research/qa/plan3/final/ajmer-high-golden.webp) |

### Paired production cameras

The isolated candidate uses 640×360 SwiftShader with an 800 m range and six sampled frames per view. The V0.20 production views never settled. The data cannot establish a frame rate improvement or rule out regressions. The short sample p99 is effectively a maximum. The [raw measurements](../../research/qa/plan3/final/stats.jsonl) include median frame time, allocations, loading and errors.

| Camera | V0.20 FPS / p99 ms / heap / PSS | Candidate FPS / p99 ms / heap / PSS | Status |
| --- | --- | --- | --- |
| walled-potato-day | 1.12 / 950 / 112 / 490 | 1.84 / 583.3 / 87 / 453 | baseline incomplete |
| walled-potato-golden | 0.67 / 1816.6 / 106 / 376 | 2.11 / 616.7 / 84 / 373 | baseline incomplete |
| walled-potato-night | 0.97 / 1116.5 / 139 / 515 | 1.71 / 633.2 / 79 / 450 | baseline incomplete |
| walled-high-day | 0.46 / 2316.5 / 129 / 383 | 0.94 / 1133.3 / 131 / 607 | baseline incomplete |
| walled-high-golden | 0.31 / 6849.7 / 126 / 397 | 0.97 / 1100 / 140 / 658 | baseline incomplete |
| walled-high-night | 0.41 / 2649.8 / 131 / 382 | 1.01 / 1033.3 / 127 / 665 | baseline incomplete |
| walled-ultra-day | 0.41 / 3099.8 / 174 / 446 | 0.87 / 1200 / 144 / 665 | baseline incomplete |
| walled-ultra-golden | 0.48 / 2566.5 / 160 / 430 | 0.86 / 1233.2 / 131 / 585 | baseline incomplete |
| walled-ultra-night | 0.36 / 3616.5 / 168 / 433 | 0.86 / 1300 / 132 / 617 | baseline incomplete |
| bazaar-potato-day | 1.08 / 1049.9 / 166 / 509 | 1.36 / 766.7 / 88 / 509 | baseline incomplete |
| bazaar-potato-golden | 1.15 / 983.3 / 152 / 518 | 1.31 / 883.3 / 87 / 466 | baseline incomplete |
| bazaar-potato-night | 0.8 / 1399.9 / 162 / 493 | 1.05 / 1100 / 101 / 560 | baseline incomplete |
| bazaar-high-day | 0.6 / 1900 / 140 / 421 | 0.72 / 1566.7 / 173 / 670 | baseline incomplete |
| bazaar-high-golden | 0.58 / 2033.2 / 130 / 417 | 0.82 / 1299.9 / 176 / 609 | baseline incomplete |
| bazaar-high-night | 0.51 / 2150 / 97 / 380 | 0.76 / 1416.6 / 177 / 603 | baseline incomplete |
| bazaar-ultra-day | 0.41 / 2583.3 / 177 / 442 | 0.72 / 1466.6 / 165 / 625 | baseline incomplete |
| bazaar-ultra-golden | 0.44 / 2633.2 / 179 / 445 | 0.71 / 1483.3 / 180 / 697 | baseline incomplete |
| bazaar-ultra-night | 0.41 / 2866.5 / 191 / 510 | 0.71 / 1533.3 / 177 / 653 | baseline incomplete |
| jal-potato-day | 1.5 / 833.3 / 60 / 277 | 1.97 / 566.6 / 62 / 372 | baseline incomplete |
| jal-potato-golden | 1.63 / 750 / 59 / 286 | 1.88 / 616.7 / 58 / 371 | baseline incomplete |
| jal-potato-night | 1.4 / 883.3 / 61 / 283 | 1.64 / 716.7 / 58 / 379 | baseline incomplete |
| jal-high-day | 0.64 / 1749.9 / 87 / 330 | 1.09 / 1083.3 / 85 / 474 | baseline incomplete |
| jal-high-golden | 0.65 / 1716.6 / 87 / 301 | 1 / 1483.3 / 88 / 455 | baseline incomplete |
| jal-high-night | 0.5 / 2133.3 / 92 / 308 | 1.25 / 833.3 / 88 / 476 | baseline incomplete |
| jal-ultra-day | 0.59 / 1883.3 / 130 / 343 | 1.03 / 1749.9 / 88 / 462 | baseline incomplete |
| jal-ultra-golden | 0.52 / 2383.3 / 133 / 347 | 0.9 / 2033.2 / 85 / 453 | baseline incomplete |
| jal-ultra-night | 0.51 / 2449.9 / 125 / 342 | 1.03 / 1033.3 / 84 / 472 | baseline incomplete |
| nahargarh-potato-day | 0.88 / 1249.9 / 98 / 375 | 1.6 / 750 / 70 / 429 | baseline incomplete |
| nahargarh-potato-golden | 0.9 / 1233.3 / 115 / 460 | 1.71 / 783.4 / 85 / 482 | baseline incomplete |
| nahargarh-potato-night | 0.78 / 1400 / 150 / 471 | 1.67 / 683.3 / 75 / 417 | baseline incomplete |
| nahargarh-high-day | 0.51 / 2583.2 / 129 / 397 | 0.94 / 1100 / 140 / 593 | baseline incomplete |
| nahargarh-high-golden | 0.43 / 2916.6 / 139 / 403 | 0.85 / 1433.2 / 138 / 568 | baseline incomplete |
| nahargarh-high-night | 0.39 / 2999.8 / 145 / 411 | 0.91 / 1183.3 / 133 / 594 | baseline incomplete |
| nahargarh-ultra-day | 0.4 / 3449.9 / 180 / 445 | 0.85 / 1333.3 / 144 / 614 | baseline incomplete |
| nahargarh-ultra-golden | 0.35 / 3049.8 / 187 / 456 | 0.82 / 1416.6 / 143 / 570 | baseline incomplete |
| nahargarh-ultra-night | 0.36 / 3316.5 / 178 / 433 | 0.77 / 1516.6 / 141 / 588 | baseline incomplete |
| ajmer-potato-day | 1.49 / 766.5 / 67 / 343 | 1.58 / 816.7 / 69 / 414 | baseline incomplete |
| ajmer-potato-golden | 1.28 / 933.3 / 69 / 310 | 1.56 / 733.3 / 63 / 399 | baseline incomplete |
| ajmer-potato-night | 1.03 / 1116.5 / 68 / 306 | 1.28 / 966.7 / 79 / 422 | baseline incomplete |
| ajmer-high-day | 0.41 / 2816.6 / 143 / 441 | 0.89 / 1183.3 / 121 / 557 | baseline incomplete |
| ajmer-high-golden | 0.39 / 2799.9 / 137 / 376 | 0.91 / 1199.9 / 120 / 504 | baseline incomplete |
| ajmer-high-night | 0.35 / 3199.8 / 130 / 363 | 0.79 / 1416.6 / 128 / 551 | baseline incomplete |
| ajmer-ultra-day | 0.39 / 2899.9 / 176 / 413 | 0.72 / 1483.3 / 121 / 514 | baseline incomplete |
| ajmer-ultra-golden | 0.38 / 3049.9 / 170 / 412 | 0.71 / 1483.2 / 120 / 519 | baseline incomplete |
| ajmer-ultra-night | 0.3 / 4266.4 / 166 / 417 | 0.66 / 1600 / 127 / 530 | baseline incomplete |
| rail-potato-day | 1.59 / 1183.3 / 47 / 259 | 1.29 / 933.3 / 54 / 383 | baseline incomplete |
| rail-potato-golden | 1.66 / 700 / 46 / 330 | 1.47 / 749.9 / 60 / 376 | baseline incomplete |
| rail-potato-night | 1.54 / 733.3 / 46 / 263 | 1.49 / 733.3 / 51 / 387 | baseline incomplete |
| rail-high-day | 0.59 / 1833.3 / 75 / 290 | 0.92 / 1200 / 71 / 423 | baseline incomplete |
| rail-high-golden | 0.58 / 1966.6 / 75 / 276 | 0.99 / 1133.2 / 73 / 435 | baseline incomplete |
| rail-high-night | 0.57 / 1933.2 / 74 / 278 | 0.93 / 1166.6 / 70 / 438 | baseline incomplete |
| rail-ultra-day | 0.62 / 1700 / 110 / 319 | 0.8 / 1566.5 / 77 / 443 | baseline incomplete |
| rail-ultra-golden | 0.58 / 1933.2 / 109 / 323 | 0.85 / 1316.6 / 79 / 437 | baseline incomplete |
| rail-ultra-night | 0.56 / 2000 / 110 / 316 | 0.82 / 1283.3 / 80 / 443 | baseline incomplete |
| water-high-dawn | 0.51 / 2249.9 / 104 / 342 | 0.98 / 1133.3 / 102 / 506 | baseline incomplete |
| water-high-golden | 0.52 / 2266.6 / 103 / 336 | 1.05 / 1016.5 / 94 / 500 | baseline incomplete |
| water-high-night | 0.47 / 2466.5 / 106 / 342 | 1.13 / 1066.6 / 100 / 511 | baseline incomplete |
| glass-high-day | 0.51 / 2083.2 / 91 / 346 | 0.99 / 1083.3 / 92 / 454 | baseline incomplete |
| ground-high-day | 0.39 / 3099.9 / 134 / 367 | 0.87 / 1416.7 / 115 / 512 | baseline incomplete |
| window-high-night | 0.29 / 3766.5 / 112 / 337 | 0.78 / 1366.7 / 129 / 537 | baseline incomplete |
| pool-high-night | 0.34 / 3716.5 / 126 / 385 | 0.85 / 1399.9 / 121 / 548 | baseline incomplete |
| market-high-night | 0.44 / 2749.9 / 140 / 440 | 0.67 / 1716.5 / 201 / 677 | baseline incomplete |
| viaduct-high-golden | 0.76 / 1449.9 / 59 / 283 | 1.07 / 1316.6 / 65 / 422 | baseline incomplete |
| science-high-night | 0.49 / 2316.7 / 135 / 392 | 1.03 / 1033.3 / 109 / 522 | baseline incomplete |
| walled-low-day | 0.78 / 1416.7 / 117 / 392 | 1.25 / 933.3 / 85 / 506 | baseline incomplete |
| bazaar-low-golden | 0.78 / 1449.9 / 149 / 500 | 0.95 / 1883.2 / 97 / 492 | baseline incomplete |
| jal-low-night | 1.31 / 883.3 / 65 / 294 | 1.36 / 1100 / 71 / 385 | baseline incomplete |
| nahargarh-low-day | 0.68 / 1749.9 / 141 / 517 | 1.28 / 883.3 / 86 / 468 | baseline incomplete |
| ajmer-low-golden | 0.89 / 1249.9 / 81 / 304 | 1.36 / 800 / 90 / 438 | baseline incomplete |
| rail-low-night | 1.33 / 833.3 / 52 / 277 | 1.38 / 849.9 / 63 / 365 | baseline incomplete |

Heap and renderer PSS are in MiB and overlap. 0 settled pairs, 0 slower.


## Candidate verification

TypeScript exited 0. The [production build](../../research/qa/plan3/runs/build17) succeeded. [Node tests](../../research/qa/plan3/runs/unit17) passed 14/14. [SwiftShader smoke](../../research/qa/plan3/runs/smoke17) passed 12/12. The Rust and bake figures below are from the previous core verification. Later changes were on the rendering and QA side.

```text
{
  distinct: 460,
  target: 'final',
  reviewed: 64,
  missing: 0,
  passed: 40,
  passRate: 62.5,
  nightReviewed: 23,
  waterReviewed: 12,
  nightFails: 0,
  waterFails: 0
}
```

## Core verification

TypeScript exited 0 with no diagnostics. The production build generated all five static pages. Rust formatting, Clippy with warnings denied, 18 Rust tests and 12 Node tests passed. The [run logs](../../research/qa/plan3/runs/) include build14, rust14, unit14, parity14, bench14 and smoke14. The 512 px SwiftShader smoke test completed 12 scenes. Benchmark medians below use nine timed iterations with the residency calculation enabled while smoke was running.

```text
Catalog with atlas 3.757s
Source archive 8129 files · 25 pages · total 8.268s
Worker bounds, provenance and canonical bytes PASS 112922 groups
WASM transforms, tints, layers and bounds PASS 400 chunks 895781 placements f460b9c94f029ade5c4f911aec2ac6a3fe7027f834afffb7c027ccc8462a50d6
JWPK parity PASS
c11_15 6641 placements 1455 recipes meshAndChunk median ms wall { js: 185.862, wasm: 17.026, speedup: 10.916 } CPU { js: 115.385, wasm: 9.999, speedup: 11.54 }
c11_9 17862 placements 262 recipes meshAndChunk median ms wall { js: 52.606, wasm: 3.342, speedup: 15.741 } CPU { js: 32.316, wasm: 3.158, speedup: 10.233 }
c12_15 8471 placements 1338 recipes meshAndChunk median ms wall { js: 141.044, wasm: 11.427, speedup: 12.343 } CPU { js: 102.632, wasm: 9.88, speedup: 10.388 }
SMOKE TEST: ALL PASS
```

## Follow-up on low detail and road materials

The 12-scene smoke suite passed with the new asphalt shading and nearby window detail. TypeScript, production build and 12 Node tests passed. Four additional [camera checks](../../research/qa/plan3/probe15) bring the ledger to 383. Rail passed. Ajmer now retains glazing at night on Potato. The bazaar repair patches no longer appear black. The three road views still fail on line endings, a truncated kerb or crossing overlap. Near shells can cost extra vertices on low tiers. Hardware impact remains unmeasured.

## Road continuity follow-up

In the near ring, matching short runs with a shared road source can extend to the midpoint of gaps up to 12 m. The visual transforms are copies. F4 and the CLI retain the original samples. The [three comparisons](../../research/qa/plan3/probe16) bring the review count to 386. The Ajmer night view now carries the white and yellow markings across the gap. The daylight close-up still has a separate interrupted white edge where rd81 and rd85 overlap. The bazaar sidewalk overlaps a crossing. Both remain visual failures. Check the overlapping placements in Part 5. The build, TypeScript, 13 unit tests and all 12 SwiftShader smoke scenes passed. No hardware measurement was available.
