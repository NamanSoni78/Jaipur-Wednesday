# Brahmapuri service lane and study

[Earlier review](reading.md) · [400-chunk survey](thresholds-37.json)

## What the images show

At the central house in Brahmapuri the asphalt almost touched the wall. The service slab now ends 1.5 m earlier, exposing the stone pavement. Its opposite seam stays fixed. The solver only touched one end in the survey. It excludes crossings, nearby continuations, elevated decks, nonstandard sizes and the outer 32 m of each tile. Buildings stay in place. This narrow street still needs work on repetitive frontage and the shopfront seam from the previous review.

The left image below is the control at 8bea048b. The right is 3fbc81ee. The mean grayscale value in the landing rectangle (540,668) to (660,691), exclusive upper bounds, increased from 62.9 to 146.2. The fraction at or below 64 fell from 54.2% to 0%. This measures the material change at the road end.

| Earlier | Current |
|---|---|
| ![Asphalt against house](../../../research/qa/part6-w7/warm_pre37/brahmapuri__junction__high__day.png) | ![Paved landing](../../../research/qa/part6-w7/warm_iter38/brahmapuri__junction__high__day.png) |
| ![Study before](../../../research/qa/part6-w7/warm_pre37/study__seat__high__day.png) | ![Study after](../../../research/qa/part6-w7/warm_iter38/study__seat__high__day.png) |

The lower arch now clears the pavement. Fitted cores carry their true floor count and rise to the plaster shader. Expanding a buried skirt no longer stretches the window grid. Across 400 chunks all 1,564 measured door edges still pass the 16 cm check.

The study uses a projected timber grille on glass, replacing 48 boxes per room. This trades individual bar silhouettes for filtered shading. The ledger has printed strokes and margins in place of eight thin boxes. The seated view checks the grille from an angle. The first implementation mixed scalar and vector GLSL arguments and failed WebGL validation. That build is excluded from comparisons. The corrected version passed capture with no page errors.

## Matched views

Both builds used Mesa software rendering, high, day, RD 800, PR 1, 1280×800. Two warmup ticks and two timed ticks. Render times include the harness readback and skipped still frames. The small junction triangle change is within observed streaming variation.

| Location and pose | Draws | Triangles | ms per tick |
|---|---:|---:|---:|
| Brahmapuri junction | 41 → 41 | 256320 → 256900 | 912 → 838 |
| Study outside | 56 → 56 | 217595 → 217595 | 800 → 640 |
| Study inside | 6 → 6 | 6660 → 5988 | 17 → 11 |
| Study reading | 6 → 6 | 6660 → 5988 | 14 → 10 |
| Study seated | 5 → 5 | 6436 → 5764 | 16 → 13 |

## Entry trials

Each trial loaded the door at c10_10/73 in a fresh browser. The timer runs from G to the return of the first room render. It includes the wait for the animation frame. It excludes GPU completion and display latency. The renderer warms at the first nearby door and submits zero room frames outdoors. A faster entry can still mean more work on approach.

| Revision | Three runs in ms | Median ms |
|---|---|---:|
| 8bea048b control (pre37, control38, control39) | 23.9 / 30.2 / 116.5 | 30.2 |
| 3fbc81ee grille (iter38, check38, check39) | 138.3 / 133.1 / 61.3 | 133.1 |
| 582c11ff async compilation (iter40, again40, third40) | 93.7 / 45.7 / 25.2 | 45.7 |
| 8f22a967 eager uniform lookup (iter41, again41, third41) | 13.6 / 48.0 / 5.8 | 13.6 |

The final three first draws cost 4.2 / 2.8 / 2.7 ms on the CPU. The approach paid 10.2 / 8.8 / 10.5 ms for uniform lookup, in addition to program linking. The 48 ms case included a 45.1 ms wait for the frame. This is a small sample with variable software-render load. The outer frame in check39 was 1,169 ms and third40 was 1,391 ms during builds. No hardware FPS or universal load-time claim. The ledger marks trials over 60 ms as local failures. That is a diagnostic threshold only.

The optimization uses Three's currentProgram cache when available. Retest on Three upgrades. All repeat views match their corresponding control or revised PNG hashes. This checks study approach and entry across builds. The lamp and seated comparison used the grille build. The 24 calibration shots, potato timings and catalog gates are historical.

## Replay

Serve the chosen production build. For the five-shot comparison use pre37 or iter38 as MODE, and the matching output directory. The extra timings use the phase names above with LOC='^study$' and SHOT='^(outside|inside)$'. Images are under research/qa/part6-w7/warm_PHASE/LOCATION__POSE__high__day.png.

```sh
W7=1 MODE=iter38 BASE=http://127.0.0.1:3238 OUT=/dev/shm/grade/iter38 \
MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420 BENCH=1 TICKS=2 \
PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 SLOT=day \
LOC='^(brahmapuri|study)$' SHOT='^(junction|outside|inside|reading|seat)$' \
node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds --service
python3 tools/qa/v023/w7.py
```

TypeScript and the production build passed in a temporary build directory. v021 passed 15/15 and v023 passed 82/82. The ledger has 1,037 images including 489 FAIL. Advisory means across revisions round to 3.93 for day (427), golden (318) and night (292).
