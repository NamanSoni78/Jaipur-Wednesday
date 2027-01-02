# Western feeder, median paint and salon

The 400-chunk [geometry scan](thresholds-46.json) found one straight, mixed-width feeder parallel to an opposing carriageway in c7_17. Runtime fitting reuses the 7 m dashed road and aligns 21 modules to one axis, leaving 48 cm between asphalt edges for both kerbs. The real-chunk test checks all 20 internal joins within 1 mm in plan. This does not certify vertical continuity or neighbouring chunks. Curves, bridges and ambiguous matches stay untouched.

A filtered ochre and black divider pattern replaces the stretched grey texture. The first trial referenced a shader variable before declaration. The corrected build rendered all eight views without page errors. Abrupt divider ends, the disconnected Tonk elevated segment and sparse development still need work. The seam view has materially different submitted geometry, so its draw reduction cannot establish a performance gain. Traffic positions also vary.

The fitted corner now incorporates a recessed grille in place of a lantern intersecting the doorway. The scan counted 5,316 piers and 1,564 fitted doors, with zero fitted threshold edges buried over 16 cm. It does not cover all city houses. The salon uses brass inlay, wood grain and ceramic banding with simpler legs and pulls. Each interior view saves 600 triangles. Outside, zero room frames were submitted in both builds. First entry still took 305 ms on software rendering.

## Matched views

Control 2435d184 and revision e1ac194c, high day at 1280×800, PR 1, RD 800. Values run from control to revision. Two measured ticks on software rendering are insufficient for FPS claims.

| View | Native frames | Draws | Triangles | ms/frame |
|---|---|---:|---:|---:|
| brahmapuri / shopfront | [Before](../../../research/qa/part6-w7/warm_pre46/brahmapuri__shopfront__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/brahmapuri__shopfront__high__day.png) | 69 → 69 | 287395 → 286095 | 728 → 697 |
| home / dark | [Before](../../../research/qa/part6-w7/warm_pre46/home__dark__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/home__dark__high__day.png) | 7 → 7 | 6716 → 6116 | 16 → 13 |
| home / inside | [Before](../../../research/qa/part6-w7/warm_pre46/home__inside__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/home__inside__high__day.png) | 7 → 7 | 6680 → 6080 | 15 → 13 |
| home / outside | [Before](../../../research/qa/part6-w7/warm_pre46/home__outside__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/home__outside__high__day.png) | 74 → 74 | 495568 → 496044 | 945 → 962 |
| home / shut | [Before](../../../research/qa/part6-w7/warm_pre46/home__shut__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/home__shut__high__day.png) | 7 → 7 | 6716 → 6116 | 11 → 15 |
| tonk_road / highway | [Before](../../../research/qa/part6-w7/warm_pre46/tonk_road__highway__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/tonk_road__highway__high__day.png) | 70 → 70 | 291072 → 291072 | 872 → 886 |
| west_highway / crossing | [Before](../../../research/qa/part6-w7/warm_pre46/west_highway__crossing__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/west_highway__crossing__high__day.png) | 70 → 70 | 498746 → 498846 | 1030 → 617 |
| west_highway / seam | [Before](../../../research/qa/part6-w7/warm_pre46/west_highway__seam__high__day.png) · [After](../../../research/qa/part6-w7/warm_iter47/west_highway__seam__high__day.png) | 84 → 60 | 523310 → 375038 | 930 → 1027 |

## Replay

Use the current harness against each production server. Set BASE to the server URL, MODE to pre46 or iter47 and OUT to a fresh directory.

```sh
W7=1 BENCH=1 TICKS=2 WAIT=420 PLANS=1 READING=1 VISIT=1 SILLS=1 STEP=1 CORRIDORS=1 \
LOC='^(west_highway|tonk_road|brahmapuri|home)$' SLOT=day \
SHOT='^(seam|crossing|highway|shopfront|outside|inside|shut|dark)$' node tools/qa/v023/capture.mjs
```

TypeScript and Next production build passed in a temporary source mirror. Test suites passed 15/15 and 95/95. The ledger verifier checked 1,084 native images including 513 FAIL and 24 historical calibration frames. The calibration set has not been reshot for this change.
