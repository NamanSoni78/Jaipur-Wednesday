# Building clearances and Waterworks

The 400-chunk footprint audit covers 88,212 sites. Against 812fa4dd the fitted set grew from 2,996 to 3,007. Three commercial buildings moved without resizing. Two moves cleared the last measured cross-chunk building conflicts. The third cleared a neighbouring compound. Remaining overlaps fell from 39 to 36, including 27 deep conflicts. Eight kiosk setbacks reduced measured kiosk road conflicts from 33 to 25. No fit worsened the original overlap metric. The door audit found zero post overlaps across 1,564 eligible entrances. These checks use proxy geometry and cannot certify every wall or roof.

The legacy highway fix reconstructs a terrain material strip from compatible at-grade markings with supporting paint or pavement. The seven tested chunks yielded 349 spans and skipped 185 redundant surface placements. This changes the visible ground only. Vehicle routing and authored files are unchanged.

## Matched views

High day, 1280 × 800, RD 800, pixel ratio 1, two warmup ticks and two measured ticks. Zero page errors. Each location's last capture is its reviewed result. Intermediate failures show the remaining highway gap and kiosk conflict. Waterworks still has uneven footpath edges and missing paint, the market has bare paving and the service road at East Corner ends abruptly. The building translations are small at this distance. The overlap audit is the stronger clearance check.

| Native PNG | Phase | Verdict | Draws | Triangles | Software ms |
|---|---|---|---:|---:|---:|
| [east_corner](../../../research/qa/part6-w7/warm_pre56/east_corner__plaza__high__day.png) | pre56 | FAIL | 48 | 147076 | 528 |
| [market_edge](../../../research/qa/part6-w7/warm_pre56/market_edge__arcade__high__day.png) | pre56 | FAIL | 49 | 78870 | 1235 |
| [waterworks](../../../research/qa/part6-w7/warm_pre56/waterworks__compound__high__day.png) | pre56 | FAIL | 43 | 88353 | 571 |
| [east_corner](../../../research/qa/part6-w7/warm_iter56/east_corner__plaza__high__day.png) | iter56 | FAIL | 48 | 147076 | 697 |
| [market_edge](../../../research/qa/part6-w7/warm_iter56/market_edge__arcade__high__day.png) | iter56 | PASS | 49 | 78870 | 734 |
| [waterworks](../../../research/qa/part6-w7/warm_iter56/waterworks__compound__high__day.png) | iter56 | FAIL | 43 | 87753 | 729 |
| [waterworks](../../../research/qa/part6-w7/warm_iter57/waterworks__compound__high__day.png) | iter57 | PASS | 43 | 87729 | 620 |
| [east_corner](../../../research/qa/part6-w7/warm_iter58/east_corner__plaza__high__day.png) | iter58 | PASS | 48 | 147076 | 1363 |

Render times varied widely under concurrent CPU work, particularly at East Corner. No timing win or potato budget result is established here. Types and production build passed. v021 passed 15/15 and v023 passed 107/107. The cumulative ledger verifies 1,130 PNGs with 531 FAIL entries, including earlier iterations. The original 24 calibration frames predate these changes.

## Replay

Use a running production server at BASE and a fresh output directory. For the reference, run the current capture tools against the 812fa4dd server.

```sh
BASE=http://127.0.0.1:3258 OUT=/tmp/lotcheck MODE=lotcheck MESA=1 W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 LOTSEAMS=1 LOC='^(waterworks|market_edge|east_corner)$' SHOT='^(compound|arcade|plaza)$' SLOT=day node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds --service
python3 tools/qa/v023/w7.py
```
