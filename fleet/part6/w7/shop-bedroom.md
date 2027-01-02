# Shopfront, Tonk Road and bedroom

[Previous pass](lane-study.md) · [Building scan](thresholds-42.json) · [Road scan](divided-43.json)

## What changed

At Brahmapuri, a pair of three-metre infill panels left a gap of about 24 cm. Fitting the upper posts alone left that slot visible. The second pass extends both edges to the midpoint on the same floor of the same house. The limit is 31 cm. At x 273–287 and y 110–384 in the matched shop view, mean grayscale rose from 45.3 to 174.9. The projecting lantern still crowds the lintel. The 400-chunk audit counted 4,959 fitted pier sections, up from 1,231. The 1,564 fitted doors still pass the 16 cm burial check.

The Tonk Road split had a short single-lane plate over terrain asphalt. Its kerbs and tyre highlights cut diagonally into the island. The new renderer omits that visual plate only after matching all four connectors. The survey found one such plate at (990.6, 3755.36). The authored placement and underlying mask remain intact. Kerb joints use projected world metres. A worn lip and darker drainage channel follow the edges.

| Earlier | Revised |
|---|---|
| ![Earlier shop](../../../research/qa/part6-w7/warm_pre42/brahmapuri__shopfront__high__day.png) | ![Closed panel gap](../../../research/qa/part6-w7/warm_iter43/brahmapuri__shopfront__high__day.png) |
| ![Redundant plate at lower left](../../../research/qa/part6-w7/warm_pre42/divided__driver__high__day.png) | ![Continuous surface](../../../research/qa/part6-w7/warm_iter43/divided__driver__high__day.png) |
| ![Earlier bedroom](../../../research/qa/part6-w7/warm_pre42/bedroom__inside__high__day.png) | ![Bedroom with printed quilt](../../../research/qa/part6-w7/warm_iter43/bedroom__inside__high__day.png) |

In bedroom c10_10/77 use G to enter, R to sit and T to switch the bedside lamp. The shader lights the shade, wall and cabinet without an extra draw. Turning it off restores the original seated pixels. Inlaid brass arches replace nine bars, and the cabinet uses shallow brass pulls. The quilt now has stitched channels and a floral print. Pillow piping follows the pillow rotation.

## Fixed-distance measurements

Mesa software rendering, high, day, RD 800, PR 1, 1280×800, two warmup and two timed ticks. Control 88c3d736 (pre42), first trial 488b5883 (iter42), revised images 0d2f184d (iter43). Same camera and settings per pair. Zero page errors. The exterior shader timings worsened in this sample. The room can skip idle frames, so timed ticks include skipped draws.

| View | Draws | Triangles | ms/tick |
|---|---:|---:|---:|
| Shopfront | 69 → 69 | 296827 → 287395 | 812 → 1411 |
| Driver | 45 → 45 | 164572 → 164510 | 802 → 928 |
| Bedroom outside | 70 → 70 | 267121 → 262709 | 947 → 533 |
| Bedroom inside | 7 → 7 | 5948 → 5452 | 13 → 15 |
| Bedroom seated | 6 → 6 | 5724 → 5228 | 11 → 13 |

## Approach and entry

The revised bedroom initially took 450 ms looking up shader uniforms before entry. A single fence still allowed another city frame to queue behind it. That trial (iter44, again44, third44) took 593.4, 542.7 and 2,171 ms for lookup. The last run overlapped a build. The final version 69090b12 replaces stale fences, bounds polling and cancels on entry or disposal. All three final runs deferred lookup to entry. No room draw occurred outdoors.

| Run | Outside ms/tick | G to submission ms | First draw CPU ms |
|---|---:|---:|---:|
| pre42 | 947 | 6.7 | 2.6 |
| iter45 | 1546 | 28.9 | 22.8 |
| again45 | 744 | 25.2 | 19.1 |
| third45 | 879 | 30.5 | 15.2 |

This trades a potential outdoor stall for more first-draw work. The control had a 12.5 ms lookup on approach. No overall speedup or hardware FPS claim. The six repeat pairs have identical hashes to iter43 for the bedroom approach and entry.

## Replay

Use a fresh production server and change MODE and OUT together. For pre42 omit BEDSIDE. For entry repeats filter to bedroom and outside or inside only. Files are under research/qa/part6-w7/warm_PHASE/LOCATION__POSE__high__day.png.

```sh
W7=1 MODE=iter43 BASE=http://127.0.0.1:3243 OUT=/dev/shm/grade/iter43 \
MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420 BENCH=1 TICKS=2 \
PLANS=1 BEDSIDE=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 SLOT=day \
LOC='^(brahmapuri|bedroom|divided)$' SHOT='^(outside|inside|seat|bedside|bedsideOff|shopfront|driver)$' \
node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds --service
node --experimental-strip-types tools/qa/v023/divided-audit.mjs
python3 tools/qa/v023/w7.py
```

The 31 additions are daytime only. Across all 1,068 images, 508 FAIL. Advisory means are 3.89 day (458), 3.93 golden (318), 3.93 night (292). Calibration, potato and catalog results are historical. The TypeScript check and production build used a temporary build directory.
