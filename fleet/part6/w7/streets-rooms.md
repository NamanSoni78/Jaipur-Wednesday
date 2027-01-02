# Brahmapuri homes and Tonk Road

[Door and pier scan](thresholds-33.json) · [Earlier hillside work](banks.md) · [Prior room controls](rooms.md)

## What changed

- A close view made the painted boundary post look detached. The base was actually at 57.08 m against grade 57.38 m. The alternating traffic stripes were the visual problem. On fitted house corners, 1,231 striped sections now use a continuous stone shaft, plinth and capital in the masonry batch. Freestanding markers keep their recipes. The scan verifies support through both joints. All 1,564 fitted doorways still pass the 16 cm jamb burial check.
- Upper arched windows have variable shutter heights, handles, timber rails and shading under the sill. Closed slats now block night emission. The close view still shows repeated pale lower gates and a crowded overhang.
- The four generated seven-metre-wide Tonk connectors ease lateral movement across the existing vertex grid. Paint, kerbs and tar use the same displacement, with unchanged end cuts. The 400-chunk span audit matches [the prior four connectors and one median shift](divided.json). This is a visual curve, limited by the available subdivisions. The source road graph, terrain mask and physics remain unchanged. Wheel tracks polish the binder, gravel breaks up highlights and the drainage edge is darker. Open stretches alongside the road remain sparse.
- One continuous floor replaces 72 individual tile boxes and their underlay. The surface shader draws filtered joints, embroidered cushions and framed pavilion landscapes. The salon lost 1,528 triangles (17.4%). The approach is still cramped.
- The static room reuses the presented canvas while input processing continues. Camera, movement, re-entry, lamp, shutter, resize, visibility, context restoration, exposure and daylight changes request a fresh submission. A 500 ms fallback bounds idle time. A future animated prop will also need to invalidate the view.

## Matched high preset, daytime

All PNGs are 1280 × 800, PR 1, RD 800, two warmup ticks, two measured ticks, zero page errors. Compare pre33 at 4015714e, iter33 at 081f7a18 and iter34 at e2cb9f1e. Paths under research/qa/part6-w7 use warm_PHASE/LOCATION__POSE__high__day.png.

|Location and pose|Phases|Draws per submission|Triangles per submission|Software ms/tick|
|---|---|---:|---:|---:|
|brahmapuri shopfront|pre33 → iter33|69 → 69|311251 → 309223|935 → 1187|
|divided driver|pre33 → iter33|45 → 45|160620 → 160620|1564 → 1218|
|home outside|pre33 → iter33 → iter34|74 → 74 → 74|497260 → 501736 → 501736|974 → 1177 → 949|
|home inside|pre33 → iter33 → iter34|7 → 7 → 7|8784 → 7256 → 7256|176 → 185 → 4|

The stationary iter34 timing includes skipped submissions. It measures idle ticks only. The renderer retains the last submitted geometry counters. The initial key-to-submit time was 36.3 ms before, 256.5 ms in the intermediate run and 49.5 ms in the final run. This software sample cannot establish gameplay FPS or faster entry. The storefront took longer. No new potato benchmark or citywide calibration was run.

## Entry sequence

The seven warm_iter34/home frames used c10_10/75. The stationary salon in iter33 and iter34 is byte-identical. Re-entry restored the same lamp-off image. Walking moved the camera 1.21 m laterally. The last two ticks in the walk capture follow key release.

|Pose|Cumulative room frames|Cumulative skipped ticks|
|---|---:|---:|
|outside|0|0|
|inside|1|4|
|shut|2|9|
|dark|3|14|
|return|3|14|
|again|4|19|
|walk|15|24|

## Verification

Production build and tsc --noEmit passed on the source mirror. v021 passed 15/15, v023 passed 78/78. The historical ledger includes 993 images and 458 FAIL, with 24 earlier calibration images. Advisory means are day 3.992 (383), golden 3.931 (318), night 3.932 (292).

Run against each matching production server with BASE and a fresh OUT, using the existing Mesa browser setup. Set MODE to pre33 or iter33 for the first capture.

```sh
export W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 SLOT=day
LOC='^(divided|brahmapuri|home)$' SHOT='^(driver|shopfront|outside|inside)$' node tools/qa/v023/capture.mjs
MODE=iter34 LOC='^home$' SHOT='.*' node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds
node --experimental-strip-types tools/qa/v023/divided-audit.mjs
python3 tools/qa/v023/w7.py
```
