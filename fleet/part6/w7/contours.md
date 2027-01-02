# Jaipur street and house inspection

This pass starts at `8c37e7f1`. It changes the runtime city, rendering and QA. Source placements, asset recipes, characters, version and historical W6 frames stay unchanged. The [previous city pass](city-pass.md) records the earlier work and the original controls.

## Road gaps

The [tile survey](city-check.json) tested all 400 tiles. Of 19,670 ways, 19,072 passed the source filters. Their combined centreline length is 1,024,942.35 m. Duplicate ways can overlap. The residual is measured against the union of carriageway footprints. It does not measure the edges, pavement texture, collision or every rendered pixel.

| Measurement | Previous | This pass |
|---|---:|---:|
| Missing asphalt along tested centrelines | 8,852.7 m | 8,512.9 m |
| Intervals | 1,091 | 1,056 |
| Tiles with intervals | 221 | 218 |
| Fitted sections | 18,764 | 18,798 |
| Tiles receiving infill | 295 | 297 |

The [pavement survey](pavement.json) found 34 more connections after the first pass. These close 339.8 m. An isolated strip with no evidence of a street is insufficient. A connector needs a paved approach or matching paint and clearance at the rounded output dimensions. Five steep, marked approaches follow existing grades with a 27.5% maximum longitudinal check. Eighteen sections in 13 tiles use separate parabolic profiles limited to 15% tangent. The camera samples the same triangles. The near terrain gains 426 to 2,064 triangles per affected tile.

For the profiled lanes, the worst sampled crossfall across the central two metres went from 45.1% to 7.5%. Sampled foundation height changes stayed below 1 mm. These tests do not guarantee a smooth shoulder. Adjacent cells now share the slope used for lighting while retaining their own texture coordinates. Steep shoulders expose rock. Light still catches the far bank sharply at the temple gate.

In the first hillside view, disconnected raised panels sat on grass. The first sidewalk filter also removed support at a highway alignment in c0_14. The revised check preserves those supports at both levels of detail. The final survey retires 860 redundant sidewalk panels, seven more pavers and two more asphalt overlays where a continuous surface replaces them. The first western turn stopped short of the descent. The painted approach now connects the two ends. Some parked vehicles are still offset.

Outstanding first flags are 577 lots, 191 features, 136 grades, 148 requiring review and four water conflicts. Lots and features account for 7,326.27 m. Examples include pedestrian paving, palace walks and rail facilities. Paving straight over those would be unsafe. The earlier 36 unresolved building overlaps and 157 verge issues remain open. The city is incomplete.

## Exteriors and interiors

The second house pass reserves previously fitted shells and approaches before looking for a smaller rectangle around a wall. It rechecks the polygon, obstructions, roof, slope and entry. All 13,115 earlier plans were preserved. The [house audit](house-shells.json) now has 13,927 fitted shells, including 812 new fits. There are 11,357 entrance candidates, up 529. The 18,388 surveyed sites are a subset of wall kits. They exclude much of the city. Fitted homes occur on 66 tiles. The 4,461 deferred sites comprise 1,949 unsupported, 1,669 lacking clearance, 375 polygon, 358 slope and 110 roof cases.

Outside, a window shader simulates a recessed wall and fabric behind glass. The salon shader projects a reflected ray toward the three arches, accounts for curtains and adds contact under the tea set. This avoids a reflection camera. The salon standing view still draws 3 calls and 4,758 triangles. The seated view draws 2 calls and 4,614 triangles. These effects and the reused room families have limits. Entry still switches scenes.

| QA location | Entry | Room | First submission, ms | Inside draws | Inside triangles |
|---|---|---|---:|---:|---:|
| indrapuri_north | c13_4/5 | salon | 7.1 | 3 | 4,758 |
| valley_row | c13_3/187 | bedroom | 9.7 | 3 | 4,701 |
| corner_study | c13_15/609 | study | 8.7 | 3 | 4,966 |
| east_study | c17_9/297 | study | 5.4 | 3 | 4,966 |

All four visits checked the frontage, outside, inside, seat, stand and return. The prepared room drew zero interior frames before entry. The kitchen stayed unbuilt on entry. After return the counter showed three room frames and 15 skipped. Submission time excludes preparation and display wait. Entry availability across the whole map has not been verified.

## Rendering

Road batches now use the existing per-camera draw-list cache and opaque wall tests. At assembly, the renderer checks the active height lattice over each road slab and allows for shear, the eased connector and the painted surface offsets. The widest required radius is shared per recipe and LOD in the batch. This is deliberately conservative. The wall filter does not remove a caster or a reflection instance from a different view.

All comparisons below used the committed harness, 1280 × 800 native pixels, pixel ratio 1, render distance 800, day, high and two measured ticks unless specified. The baseline is the preceding city pass, not a fresh comparison to the original dispatch. The instrumented browser ran on software rendering. Background tests and compilation overlapped some captures. No page errors occurred. Timing is diagnostic.

| View | Runs | Draws | Triangles | Software ms/frame |
|---|---|---:|---:|---:|
| check_c10_8_0 / interval | pre106 → land109 | 36 → 36 | 78,676 → 80,577 | 457 → 968 |
| check_c1_14_0 / interval | pre106 → land109 | 33 → 33 | 58,516 → 59,101 | 430 → 706 |
| check_c3_15_2 / interval | pre106 → iter107 | 32 → 32 | 63,626 → 63,626 | 277 → 448 |
| check_c4_15_4 / interval | pre106 → iter107 | 37 → 37 | 68,748 → 68,748 | 796 → 483 |
| check_c4_16_0 / interval | pre106 → iter107 | 34 → 34 | 57,470 → 57,388 | 686 → 425 |
| contour_lane / reverse | pre106 → land109 | 97 → 97 | 561,879 → 563,146 | 803 → 794 |
| contour_lane / uphill | pre106 → land109 | 58 → 58 | 124,301 → 126,178 | 632 → 610 |
| west_bend / approach | pre106 → land109 | 48 → 48 | 101,488 → 100,797 | 1,091 → 593 |
| tonk_road / highway | highway3304 → land109 | 70 → 63 | 277,887 → 255,895 | 1,720 → 808 |
| indrapuri_north / frontage | prelots → lots107 | 67 → 58 | 172,699 → 95,805 | 769 → 560 |
| valley_row / frontage | prelots → lots107 | 75 → 61 | 158,278 → 88,058 | 529 → 652 |
| corner_study / frontage | prelots → lots107 | 55 → 58 | 316,580 → 111,356 | 401 → 397 |
| east_study / frontage | prelots → lots107 | 56 → 52 | 72,463 → 64,210 | 327 → 295 |
| corner_study / frontage · 6 ticks | round3304 → round3308 | 69 → 58 | 368,480 → 111,356 | 716 → 728 |
| salon / inside | prehome → iterhome | 3 → 3 | 4,758 → 4,758 | 64 → 14 |
| salon / seat | prehome → iterhome | 2 → 2 | 4,614 → 4,614 | 11 → 10 |
| salon / outside | prehome → iterhome | 62 → 62 | 196,975 → 198,069 | 817 → 553 |
| check_c1_14_0 / interval · potato | lowpre → low107 | 14 → 14 | 56,933 → 57,582 | 342 → 387 |
| check_c1_14_0 / interval · potato · 8 ticks | potato3304 → potato3308 | 14 → 14 | 56,933 → 57,582 | 275 → 312 |
| check_c1_14_0 / interval · potato · 12 ticks | paceA3304 → paceA3308 | 14 → 14 | 56,933 → 57,582 | 175 → 189 |
| check_c1_14_0 / interval · potato · 12 ticks | paceB3304 → paceB3308 | 14 → 14 | 56,933 → 57,582 | 168 → 174 |
| check_c1_14_0 / interval · potato · 12 ticks | finalA3304 → finalA3309 | 14 → 14 | 56,933 → 57,582 | 194 → 189 |
| check_c1_14_0 / interval · potato · 12 ticks | finalB3304 → finalB3309 | 14 → 14 | 56,933 → 57,582 | 176 → 287 |
| check_c1_14_0 / interval · potato · 36 ticks | longer3304 → longer3309 | 14 → 14 | 56,933 → 57,582 | 185 → 177 |

**Exceptions and repeats.** On the initial corner study comparison the baseline retained 7,740 candidates and submitted 55 draws. Before road culling, the new house needed 59 calls and 160,084 triangles. Culling reduced that to 58 and 111,356. The initial 55 → 58 still exceeds the 5% draw limit. A profiled baseline retained 2,874 candidates, with 69 calls. A longer six-tick comparison gave 69 → 58. All eight road views held draw counts steady with at most 2.42% additional triangles. The Tonk control varied between 70 and 63 calls. Timing and streamed membership vary. There is no blanket FPS or performance gate claim.

The short potato comparisons during other work ran over budget. Two twelve-tick runs with other work idle came in at +8.0% and +3.6% before the final slope shader. A standalone final shader capture overlapping checksum work took 301 ms/frame. The last two twelve-tick pairs repeat in opposite orders after verification. They measured −2.6% and +63.1%. The 36-tick repeat measured −4.3%. This variance prevents a reliable speed claim. All potato samples drew 14 calls at this bend.

## Capture provenance

The series pre106, prelots, prehome and port 3304 used `8c37e7f1`. The new visits and salon used `c4d933a3`. The 107 series used that engine with the first road bounds and occlusion change, before the extra outer-batch margin and edge clamp in `430969f3` on port 3308. Four repeats on 3308 had the same draw and triangle counts as 107. The final slope lighting series land109 and port 3309 use `d5ce1e7a`. Series names identify runs, not release versions. The harness checks native canvas and PNG dimensions. The fourteen files below are the new retained evidence. Other comparisons are diagnostic samples.

- [pre106 · check_c1_14_0 · interval](../../../research/qa/part6-w7/city/pre106/check_c1_14_0__interval__high__day.png) — FAIL
- [iter107 · check_c1_14_0 · interval](../../../research/qa/part6-w7/city/iter107/check_c1_14_0__interval__high__day.png) — PASS
- [pre106 · contour_lane · uphill](../../../research/qa/part6-w7/city/pre106/contour_lane__uphill__high__day.png) — FAIL
- [iter107 · contour_lane · uphill](../../../research/qa/part6-w7/city/iter107/contour_lane__uphill__high__day.png) — PASS
- [pre106 · check_c4_16_0 · interval](../../../research/qa/part6-w7/city/pre106/check_c4_16_0__interval__high__day.png) — FAIL
- [iter107 · check_c4_16_0 · interval](../../../research/qa/part6-w7/city/iter107/check_c4_16_0__interval__high__day.png) — PASS
- [prelots · valley_row · frontage](../../../research/qa/part6-w7/city/prelots/valley_row__frontage__high__day.png) — FAIL
- [lots107 · valley_row · frontage](../../../research/qa/part6-w7/city/lots107/valley_row__frontage__high__day.png) — PASS
- [prelots · indrapuri_north · frontage](../../../research/qa/part6-w7/city/prelots/indrapuri_north__frontage__high__day.png) — FAIL
- [lots107 · indrapuri_north · frontage](../../../research/qa/part6-w7/city/lots107/indrapuri_north__frontage__high__day.png) — PASS
- [iterlots · valley_row · outside](../../../research/qa/part6-w7/city/iterlots/valley_row__outside__high__day.png) — PASS
- [iterlots · valley_row · inside](../../../research/qa/part6-w7/city/iterlots/valley_row__inside__high__day.png) — PASS
- [iterhome · salon · inside](../../../research/qa/part6-w7/city/iterhome/salon__inside__high__day.png) — PASS
- [land109 · contour_lane · uphill](../../../research/qa/part6-w7/city/land109/contour_lane__uphill__high__day.png) — PASS

## Reproduction and gates

Use the current QA harness for both builds with BASE pointing at the respective production instance. Explicit contour poses are frozen even as interval indices in the live survey change. The four new visits require the new engine. Compare frontages only on the prior engine.

```sh
export W7=1 BENCH=1 TICKS=2 WAIT=420 SLOT='^day$' PRESET=high
export PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 LOTSEAMS=1 JAMBS=1 BANKS=1 BEDSIDE=1
export AVENUES=1 SETBACKS=1 COLONIES=1 KITS=1 DRAPES=1 INSETS=1 CONTOURS=1
LOC='^(check_c10_8_0|check_c4_16_0|check_c1_14_0|check_c4_15_4|check_c3_15_2|contour_lane|west_bend)$' SHOT='^(interval|uphill|reverse|approach)$' node tools/qa/v023/capture.mjs
LOC='^(indrapuri_north|valley_row|corner_study|east_study)$' SHOT='^(frontage|outside|inside|seat|stand|return)$' node tools/qa/v023/capture.mjs
CARRIAGEWAYS=1 LOC='^tonk_road$' SHOT='^highway$' node tools/qa/v023/capture.mjs
TICKS=12 PRESET=potato LOC='^check_c1_14_0$' SHOT='^interval$' node tools/qa/v023/capture.mjs
```

The final production build ran in a RAM-backed copy with the same source and dependencies due to disk space. Type checks also ran in the checkout with the incremental file in RAM.

```text
npx tsc --noEmit
exit 0
npm run build
✓ Generating static pages using 1 worker (5/5)
exit 0
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 196
ℹ pass 196
ℹ fail 0
python3 tools/qa/v023/w7.py
1182 verified native PNGs, 24 calibration, 551 FAIL
```

The ledger includes earlier failures, diagnostics and fixes. The 24 calibration images remain historical. This pass does not establish a new calibration score. All-time advisory scores by slot follow.

| Slot | Rows | FAIL | Mean |
|---|---:|---:|---:|
| day | 566 | 266 | 3.85 |
| golden | 318 | 150 | 3.93 |
| night | 298 | 135 | 3.94 |

The public tree is unchanged. The [previous full content checks](city-pass.md) still apply. The zone run passed 30/31 with the existing BUG-0072 G0 errors for rect, replaces.buildings and chunks in z_vibes. The object run checked 6,598 recipes with zero errors. The zone index was unchanged. Only generatedAt changed in the isolated object index. Those content gates were not rerun here.
