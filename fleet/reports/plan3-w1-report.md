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
