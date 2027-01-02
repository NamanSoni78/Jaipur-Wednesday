# House entrances and the salon

The [400-chunk audit](thresholds-55.json) found 27 fitted doors intersecting a pillar from their own house before threshold fitting and zero afterward. It checks the rotated recipe bounds on both pairs of axes, ignoring contacts below 1 mm, with vertical overlap at the doorway. This covers 1,564 fitted entrances. It cannot certify non-fitted buildings, unrelated objects, interactions with neighbouring lots or the actual shape of every carved mesh.

The first trial moved nine doors and left 18 blocked. Most remaining collisions were on wider doors. The final pass bounds lateral travel to 26% of the original width and at most 38 cm. All 27 moved, with a maximum shift of 37 cm. One 1.30 m door only had about 1.15 m between the column and wall edge. That frame now measures 1.125 m. A width change requires at least 1.10 m remaining and at most a 15% reduction. All fitted entries still qualify for interaction. The solver updates the interaction point, threshold, culling bounds and frame together. Stone trim shares the masonry batch. No terrain, authored placements or catalog files changed.

The salon uses the cylinder caps to shade tea and adds enamel bands. Geometry dropped from 5,504 to 5,392 triangles with seven draws. The exterior submitted no room frames. The first trial successfully returned outdoors. An initial salon sample took 74 ms per tick and the repeat took 9 ms. Two software-rendered ticks cannot establish a speedup. Added trim increases the exterior geometry slightly.

## Visual review

The carved door clears the right corner. The blue entrance still has a steep sill and the corner detail differs between loads. Its old frame clipped through the left pillar. The salon is still very narrow. Controls for the carved and blue doors use the first trial with its restrictive 26 cm travel limit. The other controls are earlier captures at the same cameras. All frames use high day, 1280×800, PR 1, RD 800, two warmups and two measured ticks with no page errors.

| Phase | View | Draws | Tris | ms/frame | Verdict |
|---|---|---:|---:|---:|---|
| iter41 | [study outside](../../../research/qa/part6-w7/warm_iter41/study__outside__high__day.png) | 56 | 217595 | 751 | FAIL |
| iter45 | [bedroom outside](../../../research/qa/part6-w7/warm_iter45/bedroom__outside__high__day.png) | 70 | 262709 | 1546 | FAIL |
| iter51 | [home inside](../../../research/qa/part6-w7/warm_iter51/home__inside__high__day.png) | 7 | 5504 | 10 | PASS |
| iter51 | [home outside](../../../research/qa/part6-w7/warm_iter51/home__outside__high__day.png) | 74 | 496044 | 1070 | PASS |
| iter54 | [bedroom outside](../../../research/qa/part6-w7/warm_iter54/bedroom__outside__high__day.png) | 70 | 262317 | 830 | PASS |
| iter54 | [home inside](../../../research/qa/part6-w7/warm_iter54/home__inside__high__day.png) | 7 | 5392 | 74 | PASS |
| iter54 | [home outside](../../../research/qa/part6-w7/warm_iter54/home__outside__high__day.png) | 74 | 498876 | 969 | PASS |
| iter54 | [home return](../../../research/qa/part6-w7/warm_iter54/home__return__high__day.png) | 74 | 498876 | 1073 | PASS |
| iter54 | [study outside](../../../research/qa/part6-w7/warm_iter54/study__outside__high__day.png) | 56 | 208271 | 971 | PASS |
| pre55 | [portals carved](../../../research/qa/part6-w7/warm_pre55/portals__carved__high__day.png) | 86 | 990898 | 1626 | FAIL |
| pre55 | [portals narrow](../../../research/qa/part6-w7/warm_pre55/portals__narrow__high__day.png) | 82 | 739346 | 2481 | FAIL |
| iter55 | [home inside](../../../research/qa/part6-w7/warm_iter55/home__inside__high__day.png) | 7 | 5392 | 9 | PASS |
| iter55 | [home outside](../../../research/qa/part6-w7/warm_iter55/home__outside__high__day.png) | 74 | 498936 | 962 | PASS |
| iter55 | [portals carved](../../../research/qa/part6-w7/warm_iter55/portals__carved__high__day.png) | 86 | 990934 | 1868 | PASS |
| iter55 | [portals narrow](../../../research/qa/part6-w7/warm_iter55/portals__narrow__high__day.png) | 82 | 738038 | 904 | PASS |

## Verification

TypeScript and the production build passed in a temporary source mirror. v021 passed 15/15 and v023 passed 103/103. To repeat against a production server, set BASE, OUT and MODE. Use MESA=1 under Xvfb with software GL. For the salon switch to LOC='^home$' and SHOT='^(outside|inside)$'.

```sh
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds --service
W7=1 BENCH=1 TICKS=2 WAIT=420 VISIT=1 CORRIDORS=1 JAMBS=1 \
LOC='^portals$' SHOT='^(narrow|carved)$' SLOT=day node tools/qa/v023/capture.mjs
```

No new independent calibration run. The 24 historical calibration images predate these changes.
