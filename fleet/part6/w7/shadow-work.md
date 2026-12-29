# Tonk Road shadow work and shoulder drainage

A forced refresh reproduced the [previous median spike](metro.md) twice. The steady submission of 46 draws and 164,398 triangles plus 13 draws and 150,330 triangles for shadows equals 59 draws and 314,728 triangles. The highway also had 23 draws and 135,012 triangles for shadows above its 79 draws and 297,674 triangles. These are actual submissions. The earlier sample did not record the shadow pass separately, so its trigger cannot be determined retroactively.

Previously any handmade upload completion requested a refresh. Only visible near chunk arrivals and retirements now invalidate the caster set, including a replacement that retires a near predecessor. Camera, lighting, hero and layer changes can still request fresh shadows. Counters wrap the renderer's shadow pass without subtracting work from frame totals. The paired sample is taken in the same animation frame as the refresh. The first diagnostic missed that window and is marked FAIL. These runs characterize cost, not refresh frequency or a citywide FPS improvement.

The first grate straddled the edge stripe. The final 14 cm slot drain fits in the 16 cm shoulder with one centimetre on either side. Look near (990, 666) in the median view. The fragment shader uses existing road coordinates and fades the pattern at distance. The wide highway view remains a continuity control. Broken divider ends and empty plots remain. The Brahmapuri terrace adds a glazed star in the existing tile shader. The salon saves 384 triangles by replacing rounded timber ends with rectangular wood and shader inlay. Outdoor room submissions stayed at zero. A first home attempt missed the door state and was rejected by the harness before the successful retry.

## Frame evidence

High day, RD 800, PR 1 and native 1280×800 throughout. Columns show complete submissions. Software timings were affected by concurrent runs. Controls are previously committed images. The first series uses the first drain fit, the second samples the same build with corrected diagnostics and the final series uses the revised fit. No changes to humans, animals, placements or recipes.

| Frame | View | Draws | Triangles | ms/frame | Forced total tris | Shadow tris in forced sample | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| [iter49](../../../research/qa/part6-w7/warm_iter49/brahmapuri__upper__high__day.png) | upper | 58 | 274551 | 1893 | – | – | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/home__inside__high__day.png) | inside | 7 | 5888 | 11 | – | – | PASS |
| [iter49](../../../research/qa/part6-w7/warm_iter49/home__outside__high__day.png) | outside | 74 | 496044 | 970 | – | – | PASS |
| [iter50](../../../research/qa/part6-w7/warm_iter50/tonk_road__highway__high__day.png) | highway | 79 | 297674 | 948 | – | – | PASS |
| [again50](../../../research/qa/part6-w7/warm_again50/tonk_road__median__high__day.png) | median | 46 | 164398 | 1030 | – | – | PASS |
| [iter51](../../../research/qa/part6-w7/warm_iter51/brahmapuri__upper__high__day.png) | upper | 57 | 275305 | 969 | – | – | PASS |
| [iter51](../../../research/qa/part6-w7/warm_iter51/home__inside__high__day.png) | inside | 7 | 5504 | 10 | – | – | PASS |
| [iter51](../../../research/qa/part6-w7/warm_iter51/home__outside__high__day.png) | outside | 74 | 496044 | 1070 | – | – | PASS |
| [iter51](../../../research/qa/part6-w7/warm_iter51/tonk_road__highway__high__day.png) | highway | 79 | 297674 | 1059 | 297674 | 0 | FAIL |
| [iter51](../../../research/qa/part6-w7/warm_iter51/tonk_road__median__high__day.png) | median | 46 | 164398 | 1142 | 164398 | 0 | FAIL |
| [again51](../../../research/qa/part6-w7/warm_again51/tonk_road__highway__high__day.png) | highway | 79 | 297674 | 2034 | 432686 | 135012 | FAIL |
| [again51](../../../research/qa/part6-w7/warm_again51/tonk_road__median__high__day.png) | median | 46 | 164398 | 1560 | 314728 | 150330 | FAIL |
| [iter52](../../../research/qa/part6-w7/warm_iter52/tonk_road__highway__high__day.png) | highway | 79 | 297674 | 968 | 432686 | 135012 | PASS |
| [iter52](../../../research/qa/part6-w7/warm_iter52/tonk_road__median__high__day.png) | median | 46 | 164398 | 663 | 314728 | 150330 | PASS |

## Replay

Run against a production server with BASE, OUT and MODE set. Use software GL under Xvfb with MESA=1. For the home and terrace pass omit SHADOW_PAIR and use LOC='^(home|brahmapuri)$' and SHOT='^(outside|inside|upper)$'.

```sh
W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 \
SHADOW_PAIR=1 LOC='^tonk_road$' SHOT='^(median|highway)$' SLOT=day node tools/qa/v023/capture.mjs
```

TypeScript and production build passed in a temporary mirror. v021 15/15 and v023 99/99. The 24 historical calibration frames predate this work.
