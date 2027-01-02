# Tonk Road split under the metro

The split lies in z30/c12_19. The [400-chunk scan](divided.json) lists all added sections and median shifts. Run `node --experimental-strip-types tools/qa/v023/divided-audit.mjs` from the repository root. Road changes affect visual batches only. Physics and walker paths still use the source layout. The [first trial](../../../research/qa/part6-w7/warm_trial14) closed the break but left the median out of line.

## Fixed cameras

Compare 522b7284 with 0728c50e. The [CSV](../../../research/qa/part6-w7/divided.csv) includes edge and dark pixel changes for every pair. Use the viewer at tools/qa/v023/w7.html served from the repository root for a draggable comparison. All native frames are 1280 × 800 with pixel ratio 1, RD 800, two warmup ticks, two measured ticks and zero page errors.

| View | Preset | Sun | Draws | Triangles | Software ms/frame | Verdict |
|---|---|---|---|---|---|---|
| approach [before](../../../research/qa/part6-w7/warm_splitbase/divided__approach__high__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__approach__high__day.png) | high | day | 48 → 48 | 167270 → 167822 | 1629 → 1465 | PASS |
| approach [before](../../../research/qa/part6-w7/warm_splitbase/divided__approach__high__golden.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__approach__high__golden.png) | high | golden | 50 → 50 | 170632 → 171184 | 1261 → 1287 | PASS |
| driver [before](../../../research/qa/part6-w7/warm_splitbase/divided__driver__high__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__driver__high__day.png) | high | day | 47 → 47 | 160070 → 160622 | 1498 → 2857 | PASS |
| driver [before](../../../research/qa/part6-w7/warm_splitbase/divided__driver__high__golden.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__driver__high__golden.png) | high | golden | 49 → 49 | 162780 → 163332 | 1331 → 1598 | PASS |
| driver [before](../../../research/qa/part6-w7/warm_splitbase/divided__driver__potato__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__driver__potato__day.png) | potato | day | 20 → 15 | 135902 → 135404 | 1383 → 1027 | PASS |
| overhead [before](../../../research/qa/part6-w7/warm_splitbase/divided__overhead__high__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__overhead__high__day.png) | high | day | 35 → 35 | 74862 → 75414 | 1181 → 3902 | FAIL |
| overhead [before](../../../research/qa/part6-w7/warm_splitbase/divided__overhead__high__golden.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__overhead__high__golden.png) | high | golden | 45 → 38 | 125214 → 80026 | 695 → 1305 | FAIL |
| overhead [before](../../../research/qa/part6-w7/warm_splitbase/divided__overhead__potato__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__overhead__potato__day.png) | potato | day | 15 → 15 | 60428 → 60740 | 924 → 942 | FAIL |
| reverse [before](../../../research/qa/part6-w7/warm_splitbase/divided__reverse__high__day.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__reverse__high__day.png) | high | day | 80 → 104 | 230196 → 340448 | 1508 → 1642 | FAIL |
| reverse [before](../../../research/qa/part6-w7/warm_splitbase/divided__reverse__high__golden.png) [after](../../../research/qa/part6-w7/warm_iter14/divided__reverse__high__golden.png) | high | golden | 94 → 105 | 272008 → 281872 | 1342 → 1633 | FAIL |

Both reverse views exceed the draw budget. Day also exceeds the triangle budget. Day retained counts differed (1225 vs 152 of 13398 candidates). The cause needs isolation. Eight pairs stay within the draw and triangle ceilings. Software timings vary substantially with host load and two ticks cannot establish a speedup. Overhead views fail on abrupt changes of direction in the painted lines. The reverse view shows pedestrians in traffic. These views do not measure doorway burial or establish a citywide visual improvement.

## Reproduction

Build each revision and start its production server separately. Use the capture harness and divided poses from 0728c50e for both. Supply BASE as the running server URL, OUT as an empty output directory per revision and MODE as splitbase or iter14. Run on an X display with Mesa software rendering.

```sh
export BASE OUT MODE
export MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420 W7=1 BENCH=1 TICKS=2
CORRIDORS=1 LOC=divided SLOT='day|golden' node tools/qa/v023/capture.mjs
CORRIDORS=1 LOC=divided SLOT=day PRESET=potato SHOT='driver|overhead' node tools/qa/v023/capture.mjs
```

Verify archived frames with `python3 tools/qa/v023/w7.py`. The verifier checks PNG hashes, pixel metrics, matched camera settings and telemetry deltas.
