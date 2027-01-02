# Study lighting, limewash and Tonk Road

[Previous review](streets-rooms.md) · [Door scan](thresholds-36.json)

The 400-chunk scan now finds 4,091 fitted panels (+1,945), 1,231 pier sections and 1,564 doors. No measured door edge is buried by more than 16 cm. Stairs support all 72 raised cases. This checks fitted entrances only. Replacing eligible terrace garden-wall recipes preserves loose garden walls and real doorways. The roof shader restricts inlaid borders to wide caps. A thin building crowds the Brahmapuri junction, the shop corner has a visible vertical break, and the hill still has mottled bare patches. Those need further work.

The dashed two-lane recipe uses 8/4 longitudinal subdivisions near/mid, including straight instances. This smooths the four Tonk connectors at a measured 1.8% triangle cost overhead. The divided-road audit matches divided.json. Dry wheel paths have weaker glare. Wet rendering still needs a separate check.

## Matched measurements

Native PNGs live under research/qa/part6-w7/warm_PHASE/LOCATION__POSE__high__day.png. Compare pre35 (db14aa4e) to iter36 (95eec235), except shopfront which compares iter33 to check36. Each row shows earlier → current. High, day, RD 800, PR 1, 1280×800, two warmup frames and two ticks. Zero page errors. Software Mesa times are single observations.

| Location and pose | Draws | Triangles | ms/frame |
|---|---:|---:|---:|
| study outside | 56 → 56 | 228467 → 217595 | 719 → 1444 |
| study inside | 6 → 6 | 7200 → 6660 | 11 → 30 |
| brahmapuri upper | 57 → 57 | 299145 → 287269 | 813 → 972 |
| brahmapuri junction | 57 → 41 | 1034190 → 255480 | 1000 → 1083 |
| brahmapuri shopfront | 69 → 69 | 311251 → 296827 | 1187 → 935 |
| divided overhead | 33 → 33 | 75412 → 76764 | 662 → 1039 |

The junction submission count is unstable across runs. Do not attribute that drop to the panel change. Five timings worsened. No overall speedup established.

## Entry trial and replay

Approach the study at c10_10/73. The targeted room prepares furniture outside with zero room frames submitted. G enters. The iter35 inside trial forced synchronous drawing and took 358.4 ms from input to submission. Removing that call brought the sample to 77.6 ms, still worse than 31.6 ms before. This excludes display latency. The trial and final inside images match. Forty-five raised book labels became shader detail, saving 540 triangles. T switches on a desk light (reading), T again restores the original pixels (unlit). The three states submit one frame each at six draws and 6,660 triangles. This proves invalidation and visual recovery in this study. It does not guarantee smooth rapid entry across town.

```sh
W7=1 MODE=iter36 BASE=http://127.0.0.1:3228 OUT=/dev/shm/grade/iter36 MESA=1 WAIT=420 BENCH=1 TICKS=2 PLANS=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 SLOT=day READING=1 LOC='^(brahmapuri|divided|study)$' SHOT='^(upper|junction|overhead|outside|inside|reading|unlit)$' node tools/qa/v023/capture.mjs
```

For check36 change MODE and OUT and filter to brahmapuri and shopfront. For pre35 serve db14aa4e and omit READING. The selected grade script uses Xvfb, LIBGL_ALWAYS_SOFTWARE=1 and LP_NUM_THREADS=2.

Build and type check passed. v021 passed 15/15 and v023 passed 80/80. All 1,007 ledger rows include 467 failures. Advisory means across revisions are day 3.98 (397), golden 3.93 (318), night 3.93 (292). The 14 new captures are daytime only. The 24 calibration images, potato measurements and catalog gates are historical. Independent visual review remains open.
