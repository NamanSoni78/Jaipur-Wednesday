# Tonk Road and the Orange Line

The authored construction kit supplies eight 12 m starter decks spaced about 48 m apart. This pass interprets the gaps as a continuous track bed between the existing supports for visual continuity. It does not model construction progress or extend the track beyond those supports. World data and recipes remain unchanged.

A complete, gently turning run gets one 82-box instance batch with concrete piers, caps, bearings, box girders, parapets and two rails. All pieces share a level deck. The real-chunk test measures all seven spans at 101 centreline points each and checks for more than 7.2 m ground clearance. The runtime also samples both deck edges. These measurements describe terrain clearance only. The alignment still crosses breaks in the road divider. No vehicle routing changes.

The first connected version lost the visual detail on the original piers. The follow-up uses the existing aggregate map and filtered formwork grooves and tie holes. Both versions remain in the ledger. The salon uses square timber backs behind the upholstery and adds piping and tuft shading. The entrance lamp has a recessed brass frame.

## Measurements

Control f0d6d4cc. Iter49 has the new geometry and room and shop shaders. Iter50 adds concrete shading only, in ffab48f6. Again50 repeats the median on that same build. Each link opens a native 1280×800 high day frame with PR 1, RD 800, two warmups and two measured ticks. Timings are software-rendered. All runs logged zero page errors.

| Frame | Pose | Draws | Triangles | ms/frame | Verdict |
|---|---|---:|---:|---:|---|
| [pre48](../../../research/qa/part6-w7/warm_pre48/brahmapuri__shopfront__high__day.png) | shopfront | 69 | 286095 | 1023 | PASS |
| [pre48](../../../research/qa/part6-w7/warm_pre48/brahmapuri__upper__high__day.png) | upper | 57 | 273301 | 819 | PASS |
| [pre48](../../../research/qa/part6-w7/warm_pre48/home__inside__high__day.png) | inside | 7 | 6080 | 12 | PASS |
| [pre48](../../../research/qa/part6-w7/warm_pre48/home__outside__high__day.png) | outside | 74 | 496044 | 682 | PASS |
| [pre48](../../../research/qa/part6-w7/warm_pre48/tonk_road__highway__high__day.png) | highway | 78 | 300016 | 1042 | FAIL |
| [pre48](../../../research/qa/part6-w7/warm_pre48/tonk_road__median__high__day.png) | median | 45 | 164510 | 832 | FAIL |
| [pre48](../../../research/qa/part6-w7/warm_pre48/tonk_road__pier__high__day.png) | pier | 48 | 259558 | 1054 | FAIL |
| [iter49](../../../research/qa/part6-w7/warm_iter49/brahmapuri__shopfront__high__day.png) | shopfront | 69 | 286095 | 807 | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/brahmapuri__upper__high__day.png) | upper | 58 | 274551 | 1893 | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/home__inside__high__day.png) | inside | 7 | 5888 | 11 | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/home__outside__high__day.png) | outside | 74 | 496044 | 970 | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/tonk_road__highway__high__day.png) | highway | 79 | 297998 | 1266 | FAIL |
| [iter49](../../../research/qa/part6-w7/warm_iter49/tonk_road__median__high__day.png) | median | 46 | 164398 | 1546 | FAIL |
| [iter49](../../../research/qa/part6-w7/warm_iter49/tonk_road__pier__high__day.png) | pier | 49 | 259294 | 992 | FAIL |
| [iter50](../../../research/qa/part6-w7/warm_iter50/tonk_road__highway__high__day.png) | highway | 79 | 297674 | 948 | PASS |
| [iter50](../../../research/qa/part6-w7/warm_iter50/tonk_road__median__high__day.png) | median | 59 | 314728 | 1146 | FAIL |
| [iter50](../../../research/qa/part6-w7/warm_iter50/tonk_road__pier__high__day.png) | pier | 49 | 259294 | 1017 | PASS |
| [again50](../../../research/qa/part6-w7/warm_again50/tonk_road__median__high__day.png) | median | 46 | 164398 | 1030 | PASS |

The median failed the geometry gate at 314,728 triangles against 164,510. The repeat returned 164,398. Both runs saw 13,390 visibility candidates but retained 578 and 3,557 respectively. The reason for the variance remains unresolved. The repeated timing also exceeded control. Do not infer a citywide speedup. The salon measured 6,080 → 5,888 triangles with seven draws and zero room frames from outside.

## Replay

Set BASE, OUT and MODE for the corresponding build, directory and phase. Run the same harness with MESA=1 under Xvfb and software GL. For iter50 select only tonk_road. For again50 further restrict SHOT to median.

```sh
W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 \
LOC='^(home|tonk_road|brahmapuri)$' SHOT='^(inside|outside|highway|pier|median|shopfront|upper)$' SLOT=day node tools/qa/v023/capture.mjs
```

TypeScript and the Next production build passed in a temporary mirror. v021 passed 15/15 and v023 passed 97/97. The 24 historical calibration frames predate this pass.
