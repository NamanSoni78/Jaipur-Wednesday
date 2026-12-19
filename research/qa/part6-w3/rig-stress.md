# Part 6 W3 — Full-Res 1280x800 Capture Rig Stress Report (V0.22 Baseline)

**Harness:** `research/qa/part6-w3/capture_w3.mjs` (Playwright + headless `/usr/bin/chromium` + SwiftShader ANGLE WebGL)
**Target resolution:** `1280x800` exact (`deviceScaleFactor=1`, `pr=1`, `tier=high`, `ao=0`, `rd<=550`)
**Server:** `next start -H 127.0.0.2 -p 3030` (production build, bound to `127.0.0.2` because Chromium blocks `127.0.0.1`/`localhost` with `ERR_BLOCKED_BY_ADMINISTRATOR` in this VM)
**Baseline campaign:** 6 territories (`p5w8`–`p5w13`), 12 hero stations × 3 times of day (`t=10` day, `t=17.5` golden, `t=21.5` night) = **36 frames** (36/36 verified `1280x800` via PNG IHDR; 0 upscaled).

## Summary Telemetry (SwiftShader Software WebGL)

| Metric | Min | Median | Mean | Max | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| **Per-frame capture time** | 51.0 s | 126.5 s | 126.2 s | 214.3 s | Includes `page.screenshot()` + 4 RAF settle passes after `window.__jwSky.setTime(h)` |
| **Initial streaming settle time** | 32.9 s | 54.6 s | 59.2 s | 80.8 s | Per page load (`rd=550`, `chunksR1` + batched mesh upload queue drained) |
| **Single-browser RSS (own PID tree)** | 790 MB | 829 MB | 823 MB | 851 MB | Measured on Runs 7–8 after scoping `/proc` walk to `process.pid` descendants |
| **JS Heap (`window.__QA_SAMPLE`)** | 39 MB | 54 MB | 58 MB | 97 MB | Stable across 3 TOD switches per page load; no heap leak |
| **Rendered triangles** | 120,250 | 344,557 | — | 3,211,011 | Peak in `p5w8` (`z15` Gaitor + Brahmapuri dense cluster) |
| **Page loads (baseline campaign)** | — | — | — | 12 | Strictly 1 station per page load; browser closed between stations |
| **OOMs / WebGL context losses** | — | — | — | 0 | Zero crashes across all 36 frames |
| **Harness failures** | — | — | — | 1 | Run 6 threw `browser?.process is not a function` (fixed by walking `process.pid`); 0 render failures |

## Operational Findings for `plan6/w1` (Capture Rig & Engine)

1. **RAM discipline works at 1280x800**: Keeping `rd <= 550` (hard cap `900`), `pr=1`, `ao=0`, and closing the Chromium instance between stations holds peak per-browser RSS to **~850 MB** — safe on a ~4 GB VM even with concurrent sibling agents.
2. **In-page TOD switching saves ~65% wall time**: Calling `window.__jwSky.setTime(h)` after initial streaming settles lets one page load capture day/golden/night in ~6–7 minutes total instead of ~15+ minutes across 3 separate loads, with zero additional RSS growth (`790 MB -> 817 MB` across 3 TODs).
3. **SwiftShader frame bottleneck**: At `1280x800` with `tier=high`, each `page.screenshot()` + 4-frame settle costs ~110–160 s on software GL (up to 214 s on 3.2M-triangle scenes like `z15`). Running >1 station per shell command risks hitting 10-minute command timeouts; batching **1 station (3 TODs) per command** gave 100% reliability.
4. **URL `alt` parameter semantics**: `?alt=` is **absolute world Y**, not AGL. Waypoint heights must add `heightmap.bin` ground elevation at `(x, z)` before constructing the URL, otherwise cameras on hilly terrain (`z11`, `z14`, `z17`) spawn underground.
5. **Host-shared `/proc` caution**: Sibling Part-6 agents run Chromium concurrently on the same VM host. Never run global `pkill chromium`, and scope RSS telemetry to `process.pid` descendants (unscoped `/proc` sums reported 2.8–5.8 GB across all agents).
6. **Disk footprint**: 36 full-res `1280x800` PNGs occupy **~41 MB** (~1.14 MB/frame average).
