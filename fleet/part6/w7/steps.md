# Hillside approaches and salon materials

## Map audit

Compare [previous fit](thresholds-23.json) with [current fit](thresholds-29.json). Across 400 chunks and 1,564 eligible entrances, raw geometry had 295 doors with an edge buried over 16 cm. The previous runtime fit left 77 and this pass leaves 3. No centre is buried that deep. This checks fitted kit doors against the height sampler. Other walls, paths, individual property boundaries and continuous collision clearance remain unverified.

The runtime now moves the shell and attachments with the sill, keeping the bottom of the core fixed. 72 centres now sit more than 15 cm above grade, previously zero. All 72 have stone support. There are 148 flights with 224 treads in the existing batch. A first attempt with a fixed run had 230 treads and left five drops over 20 cm, up to 29.17 cm. Searching up to five risers and sampling at the front overhang brought the maximum centre drop to 16.94 cm. The test checks step corners against ground, cap contact, risers, first landing and final centre drop. Uphill corners may intersect the bank. The east door now clears it, but adjacent plaster has conspicuous triangular patches. The west view still crops the sill, so keep the downward view as a separate control.

## Matched frames

Paths below are relative to research/qa/part6-w7. Append __high__day.png to each stem. Each pair uses the same camera, high preset, day, RD 800, PR 1, 1280×800, two warmup ticks and two measurement ticks. Zero page errors. Exterior results use the revised stair fit. The four room sequence frames preceded the final stair adjustment. The two closed shutter comparisons span earlier room changes too.

|Earlier|Current|Draws|Triangles|Current software ms/frame|
|---|---|---:|---:|---:|
|warm_iter26/slope__east|warm_iter29/slope__east|53 → 53|160417 → 161173|557|
|warm_iter26/slope__west|warm_iter29/slope__west|71 → 71|834454 → 834898|1005|
|warm_iter27/doorstep__west|warm_iter29/doorstep__west|42 → 42|179348 → 179396|584|
|warm_iter25/salon__outside|warm_iter28/home__outside|74 → 75|486676 → 506752|720|
|warm_iter25/salon__inside|warm_iter28/home__inside|7 → 7|11052 → 8784|117|
|warm_iter22/home__shut|warm_iter28/home__shut|7 → 7|17624 → 8820|112|
|warm_iter22/home__dark|warm_iter28/home__dark|7 → 7|17624 → 8820|117|

The prepared room recorded zero interior frames outside and 130.7 ms to first submission on entry. The alley remains cramped. With the lamp off, panel edges and shutter wood remain readable. The rug replaces 189 boxes with a procedural weave, saving 20.5% of open room triangles. Shader cost and frame pacing need hardware measurement. No new potato timings or full calibration recapture this pass.

## Replay

Run against a local production server with BASE pointing to its URL and OUT set to a fresh directory per run. Use the standard capture.mjs browser setup.

```sh
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds
export W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 SLOT=day
MODE=iter28 LOC='^home$' SHOT='^(outside|inside|shut|dark)$' OUT=/tmp/room28 node tools/qa/v023/capture.mjs
MODE=iter29 LOC='^(slope|doorstep)$' SHOT='^(east|west)$' OUT=/tmp/steps29 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/w7.py
```

Production build and tsc --noEmit passed in a temporary source mirror. v021 passed 15/15 and v023 passed 71/71. Ledger verification returned 970 verified native PNGs, 24 calibration, 446 FAIL. Historical advisory averages including failed probes are day 4.014 (360), golden 3.931 (318), night 3.932 (292). The existing calibration predates this change.
