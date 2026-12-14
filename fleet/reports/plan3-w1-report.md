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

**Draft.** The release gates remain open. All 379 individually reviewed frames have distinct SHA-256 hashes verified against the committed WebP files. The third sweep loaded all 70 views, but only 10 passed the full visual rubric. That sweep predates the palace lighting, cab detail, reflection filtering and shop glazing corrections. A complete replacement grid and post-change ObjectLab comparison are outstanding. Open defects include changes of asphalt texture at slab ends, unsupported upper walls on the fort approach and missing glazing on simplified buildings. The new optional JWS1 section carries source references for diagnosing related placements without changing the JSON.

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

### Interim paired cameras

The third sweep shared SwiftShader with other tests. The original production views never settled. No valid speedup or regression inference can be drawn from these FPS rows.

| Camera | V0.20 FPS / p99 ms / heap / PSS | Candidate FPS / p99 ms / heap / PSS | Status |
| --- | --- | --- | --- |
| walled-potato-day | 1.12 / 950 / 112 / 490 | 0.89 / 1183.3 / 75 / 454 | baseline incomplete |
| walled-potato-golden | 0.67 / 1816.6 / 106 / 376 | 0.86 / 1566.6 / 79 / 451 | baseline incomplete |
| walled-potato-night | 0.97 / 1116.5 / 139 / 515 | 1 / 1066.5 / 82 / 487 | baseline incomplete |
| walled-high-day | 0.46 / 2316.5 / 129 / 383 | 0.85 / 1666.6 / 145 / 599 | baseline incomplete |
| walled-high-golden | 0.31 / 6849.7 / 126 / 397 | 0.59 / 1883.3 / 131 / 646 | baseline incomplete |
| walled-high-night | 0.41 / 2649.8 / 131 / 382 | 0.63 / 1866.6 / 140 / 644 | baseline incomplete |
| walled-ultra-day | 0.41 / 3099.8 / 174 / 446 | 0.53 / 2366.6 / 114 / 557 | baseline incomplete |
| walled-ultra-golden | 0.48 / 2566.5 / 160 / 430 | 0.51 / 2316.6 / 114 / 436 | baseline incomplete |
| walled-ultra-night | 0.36 / 3616.5 / 168 / 433 | 0.61 / 2166.5 / 133 / 470 | baseline incomplete |
| bazaar-potato-day | 1.08 / 1049.9 / 166 / 509 | 0.85 / 1283.3 / 104 / 566 | baseline incomplete |
| bazaar-potato-golden | 1.15 / 983.3 / 152 / 518 | 0.77 / 1400 / 94 / 493 | baseline incomplete |
| bazaar-potato-night | 0.8 / 1399.9 / 162 / 493 | 0.74 / 1433.2 / 95 / 528 | baseline incomplete |
| bazaar-high-day | 0.6 / 1900 / 140 / 421 | 0.55 / 1916.6 / 190 / 685 | baseline incomplete |
| bazaar-high-golden | 0.58 / 2033.2 / 130 / 417 | 0.39 / 2799.8 / 130 / 440 | baseline incomplete |
| bazaar-high-night | 0.51 / 2150 / 97 / 380 | 0.24 / 5783.2 / 130 / 427 | baseline incomplete |
| bazaar-ultra-day | 0.41 / 2583.3 / 177 / 442 | 0.27 / 4366.5 / 136 / 464 | baseline incomplete |
| bazaar-ultra-golden | 0.44 / 2633.2 / 179 / 445 | 0.26 / 5183.2 / 136 / 493 | baseline incomplete |
| bazaar-ultra-night | 0.41 / 2866.5 / 191 / 510 | 0.26 / 4216.5 / 135 / 431 | baseline incomplete |
| jal-potato-day | 1.5 / 833.3 / 60 / 277 | 0.48 / 2149.9 / 49 / 257 | baseline incomplete |
| jal-potato-golden | 1.63 / 750 / 59 / 286 | 0.49 / 2300 / 49 / 254 | baseline incomplete |
| jal-potato-night | 1.4 / 883.3 / 61 / 283 | 0.56 / 2066.6 / 55 / 344 | baseline incomplete |
| jal-high-day | 0.64 / 1749.9 / 87 / 330 | 0.3 / 5583.2 / 80 / 359 | baseline incomplete |
| jal-high-golden | 0.65 / 1716.6 / 87 / 301 | 0.22 / 5316.5 / 80 / 350 | baseline incomplete |
| jal-high-night | 0.5 / 2133.3 / 92 / 308 | 0.35 / 3133.2 / 80 / 334 | baseline incomplete |
| jal-ultra-day | 0.59 / 1883.3 / 130 / 343 | 0.33 / 3666.5 / 81 / 354 | baseline incomplete |
| jal-ultra-golden | 0.52 / 2383.3 / 133 / 347 | 0.2 / 6433.1 / 80 / 336 | baseline incomplete |
| jal-ultra-night | 0.51 / 2449.9 / 125 / 342 | 0.31 / 3833.2 / 81 / 350 | baseline incomplete |
| nahargarh-potato-day | 0.88 / 1249.9 / 98 / 375 | 0.37 / 3033.2 / 65 / 286 | baseline incomplete |
| nahargarh-potato-golden | 0.9 / 1233.3 / 115 / 460 | 0.43 / 2900 / 79 / 359 | baseline incomplete |
| nahargarh-potato-night | 0.78 / 1400 / 150 / 471 | 0.39 / 3549.8 / 65 / 286 | baseline incomplete |
| nahargarh-high-day | 0.51 / 2583.2 / 129 / 397 | 0.24 / 5133.1 / 125 / 488 | baseline incomplete |
| nahargarh-high-golden | 0.43 / 2916.6 / 139 / 403 | 0.26 / 4399.9 / 110 / 400 | baseline incomplete |
| nahargarh-high-night | 0.39 / 2999.8 / 145 / 411 | 0.27 / 4316.5 / 111 / 412 | baseline incomplete |
| nahargarh-ultra-day | 0.4 / 3449.9 / 180 / 445 | 0.19 / 7199.7 / 127 / 439 | baseline incomplete |
| nahargarh-ultra-golden | 0.35 / 3049.8 / 187 / 456 | 0.13 / 11416.2 / 133 / 448 | baseline incomplete |
| nahargarh-ultra-night | 0.36 / 3316.5 / 178 / 433 | 0.24 / 5316.4 / 131 / 463 | baseline incomplete |
| ajmer-potato-day | 1.49 / 766.5 / 67 / 343 | 0.47 / 2249.9 / 54 / 250 | baseline incomplete |
| ajmer-potato-golden | 1.28 / 933.3 / 69 / 310 | 0.48 / 2516.6 / 55 / 258 | baseline incomplete |
| ajmer-potato-night | 1.03 / 1116.5 / 68 / 306 | 0.42 / 2866.6 / 56 / 271 | baseline incomplete |
| ajmer-high-day | 0.41 / 2816.6 / 143 / 441 | 0.23 / 5783.1 / 131 / 419 | baseline incomplete |
| ajmer-high-golden | 0.39 / 2799.9 / 137 / 376 | 0.32 / 3983.2 / 130 / 407 | baseline incomplete |
| ajmer-high-night | 0.35 / 3199.8 / 130 / 363 | 0.17 / 6899.8 / 117 / 366 | baseline incomplete |
| ajmer-ultra-day | 0.39 / 2899.9 / 176 / 413 | 0.31 / 3799.8 / 116 / 352 | baseline incomplete |
| ajmer-ultra-golden | 0.38 / 3049.9 / 170 / 412 | 0.22 / 6633 / 119 / 361 | baseline incomplete |
| ajmer-ultra-night | 0.3 / 4266.4 / 166 / 417 | 0.33 / 3166.5 / 119 / 393 | baseline incomplete |
| rail-potato-day | 1.59 / 1183.3 / 47 / 259 | 0.53 / 2199.9 / 46 / 362 | baseline incomplete |
| rail-potato-golden | 1.66 / 700 / 46 / 330 | 0.85 / 1349.9 / 47 / 347 | baseline incomplete |
| rail-potato-night | 1.54 / 733.3 / 46 / 263 | 0.75 / 2616.6 / 42 / 360 | baseline incomplete |
| rail-high-day | 0.59 / 1833.3 / 75 / 290 | 0.56 / 1866.5 / 72 / 448 | baseline incomplete |
| rail-high-golden | 0.58 / 1966.6 / 75 / 276 | 0.69 / 1566.7 / 76 / 430 | baseline incomplete |
| rail-high-night | 0.57 / 1933.2 / 74 / 278 | 0.65 / 1583.2 / 73 / 457 | baseline incomplete |
| rail-ultra-day | 0.62 / 1700 / 110 / 319 | 0.65 / 1716.7 / 76 / 446 | baseline incomplete |
| rail-ultra-golden | 0.58 / 1933.2 / 109 / 323 | 0.62 / 1716.5 / 72 / 459 | baseline incomplete |
| rail-ultra-night | 0.56 / 2000 / 110 / 316 | 0.6 / 1783.2 / 72 / 449 | baseline incomplete |
| water-high-dawn | 0.51 / 2249.9 / 104 / 342 | 0.65 / 1733.3 / 98 / 499 | baseline incomplete |
| water-high-golden | 0.52 / 2266.6 / 103 / 336 | 0.71 / 1566.6 / 100 / 480 | baseline incomplete |
| water-high-night | 0.47 / 2466.5 / 106 / 342 | 0.67 / 1650 / 101 / 465 | baseline incomplete |
| glass-high-day | 0.51 / 2083.2 / 91 / 346 | 0.63 / 1683.2 / 93 / 506 | baseline incomplete |
| ground-high-day | 0.39 / 3099.9 / 134 / 367 | 0.57 / 1899.9 / 125 / 497 | baseline incomplete |
| window-high-night | 0.29 / 3766.5 / 112 / 337 | 0.57 / 1983.2 / 127 / 528 | baseline incomplete |
| pool-high-night | 0.34 / 3716.5 / 126 / 385 | 0.6 / 1799.9 / 122 / 507 | baseline incomplete |
| market-high-night | 0.44 / 2749.9 / 140 / 440 | 0.53 / 2033.3 / 192 / 710 | baseline incomplete |
| viaduct-high-golden | 0.76 / 1449.9 / 59 / 283 | 0.7 / 1616.5 / 59 / 443 | baseline incomplete |
| science-high-night | 0.49 / 2316.7 / 135 / 392 | 0.57 / 1883.2 / 113 / 507 | baseline incomplete |
| walled-low-day | 0.78 / 1416.7 / 117 / 392 | 0.8 / 1333.2 / 94 / 480 | baseline incomplete |
| bazaar-low-golden | 0.78 / 1449.9 / 149 / 500 | 0.77 / 1349.9 / 98 / 521 | baseline incomplete |
| jal-low-night | 1.31 / 883.3 / 65 / 294 | 0.89 / 1516.6 / 70 / 388 | baseline incomplete |
| nahargarh-low-day | 0.68 / 1749.9 / 141 / 517 | 0.69 / 1650 / 83 / 461 | baseline incomplete |
| ajmer-low-golden | 0.89 / 1249.9 / 81 / 304 | 0.78 / 1399.9 / 76 / 383 | baseline incomplete |
| rail-low-night | 1.33 / 833.3 / 52 / 277 | 0.81 / 1616.7 / 62 / 364 | baseline incomplete |

Heap and renderer PSS are in MiB and overlap. 0 settled pairs, 0 slower.

## Latest verification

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
