# Shader and performance review at b36e2d67

## What changed

Grading now receives ACES and the output transfer in the same fragment stage. Disabling grading re-enables Three's stock output pass. GTAO composites the denoised signal with the input color in one draw. These changes preserve resolution, geometry detail, sampling rate and shadow resolution. At RGBA16F and 1280 × 800 each avoided intermediate write and read represents 15.625 MiB of logical transfers. Cache behavior and actual GPU bandwidth vary.

Shutter grooves approach their average coverage at distance. The thinnest rain streaks fade at the sampling limit. Painted cusps and bands filter over the footprint in facade coordinates. Motion shimmer still needs a moving-camera check.

The legacy HUD samples at 250 ms intervals. Its counters can lag the camera. The capture harness now reads renderer and visibility state together from the latest submission when available. Older builds use the old fields. No single cause of the earlier reverse spikes has been established.

## Matched Tonk measurements

4801e540 versus b36e2d67 on Mesa software rendering. Each image is a native PNG at 1280 × 800 with RD 800, PR 1, two warmup ticks and four measured ticks. Samples include browser and driver synchronization. Software results do not establish an FPS gain.

| View at RD 800 | Draws | Triangles | Software ms/frame |
|---|---|---|---|
| driver day high | 47 → 45 | 160622 → 160620 | 1870 → 1855 |
| driver golden high | 59 → 47 | 309150 → 163330 | 2121 → 1802 |
| driver day potato | 20 → 19 | 136214 → 136213 | 1657 → 1126 |
| overhead day potato | 15 → 14 | 60740 → 60739 | 969 → 861 |
| reverse day high | 80 → 78 | 230748 → 230746 | 2100 → 1794 |
| reverse golden high | 86 → 81 | 237996 → 235358 | 1877 → 1837 |


[Raw warm data](../../../research/qa/part6-w7/output-warm.csv). Geometry exceeded its 5% ceiling in 0 of six pairs. Potato timing exceeded +10% in 0 of two pairs. Minimum luminance correlation across the six pairs was 0.99998 after box filtering to 80 × 50.

### Repeatability limits

An earlier four-tick run measured potato overhead at 643 → 870 ms and driver at 2018 → 1510 ms. High driver day was 1372 → 1642 ms. The temporary capture volume was lost on a workspace restart. Those readings survive only in the session output and are excluded from the verified ledger. The table uses a complete replacement run on the restarted machine with the same settings. A zone scan shared CPU time with the run. The high driver golden baseline included 309,150 triangles compared with 163,332 on the first run. Fusing postprocessing cannot account for that difference. Treat the two saved high-tier fullscreen submissions and one saved potato submission as the predictable change.

## Full pose replay

[All 41 replays](../../../research/qa/part6-w7/output.csv) compare iter13 with iter15. These include intervening road and doorway edits. [The 32 matched baseline pairs](../../../research/qa/part6-w7/baseline15.csv) compare fa902ff7 with iter15. Nine visitor poses have no original match. Single-tick replays include lighting changes, camera cuts and shadow refreshes. They are unsuitable for steady frame-rate estimates. Zone checks ran concurrently with some cold captures.

The 5% draw or triangle ceiling was exceeded in **5/41** against iter13 and **4/32** against main. The performance gate remains open. The 24 calibration frames average 4.17 overall and 4.17 for wide views. Advisory scores across the 47 new engine frames were day 4.4, golden 4.26, night 4.22. Prior visual failures stay flagged. Many frames contain regular walls, stiff pedestrians, bare ground or angular roads.

There were 17 streetlife replays including 9 off-road visitor shots. The minimum recorded in-frustum count for the original eight was 13. The minimum off-road count across visitor shots was 10. Counts cannot establish that everyone is unobscured or standing naturally.

### Main comparisons over budget

| Scene | Draws | Triangles |
|---|---|---|
| Jal Mahal wide golden | 73 → 94 | 481228 → 256471 |
| Nahargarh wide golden | 84 → 90 | 1243163 → 529577 |
| Nahargarh wide night | 85 → 94 | 1241913 → 529577 |
| Nahargarh landing golden | 83 → 90 | 1178351 → 482343 |

All four fail on draw count despite lower triangle counts. The single-tick samples can include auxiliary passes. Keep them flagged until those submissions have been isolated.

## Reproduction

Use the branch harness with production servers. Supply BASE, OUT and MODE (pre15 for 4801e540, iter15 for b36e2d67) and a fresh directory for the replay.

```sh
export BASE OUT MODE
export W7=1 MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420
BENCH=1 TICKS=4 CORRIDORS=1 LOC=divided SHOT='driver|reverse' SLOT='day|golden' node tools/qa/v023/capture.mjs
BENCH=1 TICKS=4 CORRIDORS=1 LOC=divided PRESET=potato SHOT='driver|overhead' SLOT=day node tools/qa/v023/capture.mjs
REPLAY='/(calibration|streetlife)/' node tools/qa/v023/capture.mjs
python3 tools/qa/v023/w7.py
```
