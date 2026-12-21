# Part 6 W6 • Engine iteration 2

**Draft for independent review.** The orchestrator bar is 5.5 and my honest expectation is 4.2/10. Jaipur has moving street scenes and the shop plinths read more clearly. Simplified buildings, repeated people, broken road continuity, repeated shop displays and flat surfaces still stand out. No claim of GTA 6 parity.

Based on `03d3eda2` (V0.23.4). The branch targets main. No asset recipes, placements, Rust, package versions or historical audit files changed.

The engineering checks still have three failures. The old audit lacks source images, G0 rejects a live overlay, and performance exceeded budget on several poses. Independent evaluation of the material triads and street scene quality is pending.


## Junction review

The latest engine commit is `ea24a5c7`. Compare with `90990ac7` using `python3 tools/qa/v023/compare.py ../Jaipur-junctions.html`. The viewer starts at Ramganj looking east. On the right of the centre stripe, the raised stone lip used to run across the turn. It now descends into the asphalt. The eastbound approach still has a dark transverse seam. In the crossing view some of the foreground kerb remains where the pedestrian route passes beyond the end of a slab.

The first attempt at `07f9ee57` sampled only authored lanes and missed joins inferred by the terrain. The second shares the terrain's joined spans and aprons, including the neighbouring tile fringe. A 256² single-channel mask stores distance inside nearby carriageways over a 64 m square. It refreshes when near tiles change or the camera changes 4 m cells. The shader lowers kerbs and reduces sand and gutter darkening inside crossings. Elevated road decks bypass the grade correction. This is a visual change. The underlying road graph, collision data, camera poses and world files are unchanged. Thin overlaps can be missed at the mesh vertex spacing. The correction fades at distance.

The road shader now reuses the wear texture in place of four trigonometric noise samples. The new mask adds a vertex texture lookup at road edges. Neither change adds a draw call or alters mesh topology. Streamed scene totals can still vary. The latest warmed timings are in the **Junction revision** table below. Timing comparisons use the original main baseline. All eight street frames were captured first, then the warmed benchmark, then the 24 landmark frames.

Both test suites passed (15 historical and 16 current). Two new tests check the real Ramganj angles, cross-tile coverage, mask reuse and invalidation. The 32 current proof PNGs and the earlier 32 PNGs at `90990ac7` have matched capture settings. A visible improvement in this junction leaves substantial work on the surrounding streets and architecture.

**Measured result.** Run `python3 tools/qa/v023/kerb.py` on the two native Ramganj east views. For each column the script finds the largest absolute change between adjacent rows in Pillow L, then takes the median across columns. In the kerb rectangle x [765,820), y [495,518) the result falls from 28 to 13 in daylight and 13 to 9 at golden hour. The neighbouring seam at x [630,740), y [515,542) stays at 14 in daylight and 9 at golden hour. This measures visible contrast only. The shader has not removed the slab seam.

**Performance.** No warmed pair in this revision exceeded +5% in draws or triangles. Two potato samples missed ±10% timing. The wide view rose from 588 to 715 ms, the shop rose from 416 to 687 ms and the crossing fell from 554 to 550 ms. Different streaming totals and variation in software rendering prevent isolating shader cost. The performance gate remains failed.

## City lighting and surface review

The prior renderer is at `63f5f0b3`. Its reference was the road pass at `7599f0b4`. The offline slider pairs all 32 native PNGs by pose, tier, time of day and capture settings, and checks both hashes. This visual comparison covers the lighting and clothing iterations. The performance baseline remains `03d3eda2`.

- **Streets.** Moving silhouettes use the local receiving mask, the direction of the sun and the walker’s stride. The mask fades at its edge. These are approximations on receiving ground surfaces. They do not follow complex steps or cast onto adjacent walls.
- **People and vehicles.** In the first replay several neighbours wore the same red garment. The route seed now goes through an additional mixing step before outfit selection. A regression test checks 48 consecutive spawns. Near clothing has hems and stitching. Cycle and electric rickshaws use more of their existing artwork. At close range people still have simplified faces and angular joints.
- **Ground and buildings.** Hills transition between dry vegetation and rock. Vacant parcels have more colour breakup. Haze separates distant buildings. Mineral colour, runoff and worn paint vary across façades. The Hawa Mahal frontage still repeats, and the near wall at Nahargarh loses detail in shade. No terrain shader can supply the missing street frontage or resolve the kerb crossing the Ramganj approach.

The new suite passed 14 tests alongside the 15 historical v021 tests. The performance table headed “Lighting, terrain and clothing revision” covers that renderer. Earlier measurements remain for context.

**Prior budget check.** The potato shop view rose from 48 to 52 calls (+8.3%) and 369 to 478 ms (+29.5%). The wide potato view ran 21.5% faster at equal geometry. The crossing was 0.7% slower on potato and 21.3% slower on high. One of six matched pairs exceeded the geometry budget. These are software-rendered timings with variable streaming.

## Road revision

In the first pass at `841e08dc` the street still ended in a dark rectangle at Ramganj. Hawa Mahal walkers stood on the painted lane line. The second pass at `72d9765a` extended the terrain mask between compatible facing ends and moved walkers to the paved shoulder along eligible two-lane roads. The main changes are visible in [Ramganj before](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/8da2dd55/research/qa/part6-w6/streetlife/ramganj__lane_east__high__day.png) and [after](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/7599f0b4/research/qa/part6-w6/streetlife/ramganj__lane_east__high__day.png), and [Hawa Mahal before](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/8da2dd55/research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__day.png) and [after](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/7599f0b4/research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__day.png).

At grade, the roadway now sits about 5 cm above the terrain instead of 12 cm. Kerbs and markings follow the same displacement. Raised decks keep their original profile. One deterministic 512² texture packs aggregate, binder variation, crack lines and patches. Mipmaps suppress fine marks at distance. Lane position controls tyre wear and roughness. The pavement has a sandstone border and a darker gutter.

The underlay changes appearance only. It creates no vehicle routes or new placements. It can miss isolated ends or bridge unrelated nearby ends. A kerb still extends into the Ramganj crossing, the road surface has a seam by the diagonal approach and bare slopes remain visible. The shoulder selection uses road width and recipe type. It cannot account for every vendor, parked vehicle or pedestrian obstacle.

These single-frame comparisons use high, RD 800, PR 1 at matching cameras. They compare the **pre-road branch** to the road revision. The separate warmed runs below compare against the original main build. The east-facing day sample exceeds the geometry threshold. Streaming variability is substantial, so the differences cannot be attributed to shader cost alone.

| View | Draws | Triangles | ms/frame |
|---|---|---|---|
| hawa_mahal lane_north night | 73 → 72 | 950500 → 658826 | 1412 → 2451 |
| hawa_mahal lane_south day | 81 → 62 | 1122452 → 890336 | 1932 → 2906 |
| hawa_mahal lane_south golden | 86 → 64 | 1139426 → 893698 | 2086 → 1737 |
| hawa_mahal lane_south night | 88 → 66 | 1139426 → 893698 | 2308 → 1561 |
| ramganj lane_cross day | 74 → 74 | 1485498 → 1485498 | 1123 → 3134 |
| ramganj lane_cross night | 87 → 78 | 1922720 → 1488860 | 1626 → 2367 |
| ramganj lane_east day | 72 → 76 | 712122 → 1482260 | 1031 → 1832 |
| ramganj lane_east golden | 86 → 78 | 1546626 → 1485622 | 2030 → 1988 |


## Contact shadows

High uses 1536² + 768² = 2,949,120 texels. The 36 m near span gives 4.6875 cm per texel at the snapped anchor. A maximum 5.76 m forward offset plus 2 m low-sun shift leaves more than 10 m to the nearest frustum edge before motion throttling. Near radiance gets 46%, radius 1, bias −0.000055 and normal bias 0.008. Potato retains the shipped single-map configuration with shadows off by default.

The original shadow maps left bright ground next to the shop. A 32 m local receiving mask (512²) uses 6.25 cm samples and the bottom course of nearby recipes. It also receives moving feet. The shadowless atlas floor falls from 0.72 to 0.605 only at the foot. The packed fallback estimates a smaller footprint from building bounds. This can miss irregular bases and does not cover every landmark.

Four Ramganj corner shops × two presets × day and golden give 16 exact before/after pairs. The square 5.2 m base is scaled by 1.05. Camera centres are about 3.4 m from the nearest face. The strip is x [350,930), y [410,540) on the original PNG, spanning the base and ground. Dark means Pillow L below 96. The second threshold is the same before-frame median applied to both images, because broad shade saturates the absolute metric. Deltas are after minus before. Negative mean brightness means darker. The strip also includes some of the plinth itself. The high golden threshold saturates on every before frame. All 16 strips are darker on average, with varying seam clarity. These changes include both shading and material effects.


| Preset | Slot | Pairs | Dark % before | Dark % after | Δ pp | Δ below median pp | Δ mean L |
|---|---|---|---|---|---|---|---|
| high | day | 4 | 66.6 | 70.15 | 3.55 | 8.35 | -8.89 |
| high | golden | 4 | 100.0 | 100.0 | 0.0 | 14.3 | -5.97 |
| potato | day | 4 | 25.0 | 28.79 | 3.79 | 23.46 | -22.67 |
| potato | golden | 4 | 25.6 | 51.65 | 26.05 | 23.1 | -21.01 |

Individual strip readings and draw, triangle and timing measurements are in `research/qa/part6-w6/pairs.csv`. Use `LOC=ramganj SHOT='^shop_' SLOT='day|golden'` on each build with different OUT directories.

## Materials

The atlas scales the existing PMREM specular term by family and grazing angle. Pane, metal and glazed finishes have separate roughness bands. Sandstone has stronger micro-normals than lime plaster. Asphalt keeps the wheel strips and varies with aggregate and wetness. A sky probe cannot reflect local shopfront detail. Several façades still read as uniform panels at distance.


The first 14 day probes showed texture stretching over long paving sections. Walkway materials now sample metric UVs with filtered joints. The same 14 poses are in the `tiles` run. The pink chhatri lamps have sandstone shafts, so I also tried 16 angles at two sites with cast-iron lanterns. Use `MODE=iron SLOT=day node tools/qa/v023/capture.mjs` to reproduce the second group.

Eight candidates for the naming test are hillside_garden iron_1, iron_2, iron_3, iron_4, iron_7 and iron_8 plus lakeside_garden iron_3 and iron_4. The clearest are hillside 7–8. The lakeside wall is distant, several poles are small, and two hillside shots expose an apparent wall-to-ground gap. **Eight unambiguous identifications remain unproven.** These probes use existing placements. No material labels or staging objects were added.

In Ramganj, the first iteration left opaque-looking panes and a nearly uniform night glow. The next exposed repetitive boxes. The latest close façades trace the view through the pane to a recessed display with shaded stacks of cloth and shelf dividers. This is a shader approximation using a sky probe. The pattern and depth still repeat.


## Street life

A single Three.js batch draws walkers, existing decorated cycle rickshaws, canopy e-rickshaws and standing zebu cows. Road spans come from resident terrain tiles. Candidate selection uses a 150 m radius, a denser bazaar distribution, varied pace and size, jointed knees and elbows inside 18 m, a low-detail walker beyond 43 m, the full cattle mesh within 14 m and recipe LOD2 beyond 40 m. Vehicles travel at 11.2 or 16.6 km/h with rolling axles and authored lamp emissives. Crossings use short spans without simulated vehicle routes. Life is skipped for an empty local road set. The camera and tile revision check remains.

I counted at least five visible agents in each of the eight selected street frames. Independent confirmation is pending. The crossing kerb at Ramganj has improved. Abrupt road ends and seams remain visible. The simulation has local turnarounds, no routing through the full city and no right-of-way model. Overlap suppression may cause pop-in. Walkers take the shoulder on two-lane 6–8 m road sections. They sometimes walk in traffic on narrow roads. Buildings, parked vehicles and discontinuous road geometry are not a navigation mesh.

Schedule at the six wide cameras from the authored slab audit, shown as walkers / cycle / electric / cow. See `research/qa/part6-w6/spawns.json`. Loaded tiles, frustum clipping, overlap suppression and the camera position change visible counts. Ledger life data is diagnostic only.

| Location | Potato ≤12 | Low ≤24 | High ≤48 |
|---|---|---|---|
| jal_mahal | 10 / 0 / 0 / 0 | 10 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |
| ramganj | 12 / 0 / 0 / 0 | 23 / 0 / 1 / 0 | 45 / 1 / 1 / 1 |
| statue_circle | 9 / 0 / 1 / 2 | 20 / 0 / 1 / 3 | 44 / 0 / 1 / 3 |
| hawa_mahal | 11 / 1 / 0 / 0 | 23 / 1 / 0 / 0 | 46 / 2 / 0 / 0 |
| nahargarh | 11 / 0 / 0 / 1 | 22 / 1 / 0 / 1 | 46 / 1 / 0 / 1 |
| tonk_road | 11 / 1 / 0 / 0 | 21 / 1 / 0 / 2 | 42 / 1 / 1 / 4 |

## Pose audit and BUG-0072

The committed v022 grid has six locations × nine poses. All 54 were visually screened on day potato at native resolution. This is a screenshot review, not a geometric intersection proof. The historical path is outside the allowlist, so the fixes live in v023. Coordinates below are x, z and metres above terrain.

| View | Finding and correction |
|---|---|
| Statue Circle contact_plinth | Inside the stepped platform. Moved to 40.6, 3923, 2. |
| Ramganj diagonal_plaza | Foreground sign and roof. 7.5 m still clipped, so lifted to 15 m. |
| Ramganj contact_corner | Moved to 2215, 1444.5, 1.6. Added four measured shop views. |
| Tonk Road corridor_wide | Overhang clipped. Raised eye from 8.5 to 17 m. |
| Nahargarh establishing | Inside the palace. Moved to −346, 554, 7. |
| Nahargarh stone_rampart | Side obstruction. Moved to −294, 504, 7. |
| Nahargarh contact_wall | Moved to −332, 538, 1.8. The shaded wall still fills the view, so a second angle uses the southern corner. |
| Jal Mahal contact_ghat | Open water. Moved to 2163, −2154, 1.8. |
| Jal Mahal contact_wall | Open water. Moved to the shore lamp at 2164, −2184, 1.8. |
| Hawa Mahal contact_base | Distant base. Moved to 1374, 1476, 2 and added a closer screen view. The 1364 trial went inside. The corrected screen camera is at x 1370.6. |

**G0 remains unresolved.** `node tools/qa/v023/overlay.mjs` found 53 overlay chunks, 1,625 placements and 53 ownership conflicts if promoted. The runtime reads this overlay. The indexer rejects duplicate ownership, and the gate also requires a fleet entry. Setting the requested ownership fields would break the index. I left the live manifest intact. I recommend a separate overlay-aware G0 check with orchestrator approval. A conditional retirement diff is included in the PR only.

## Evidence and performance

The ledger keeps the original failures through fourteen iterations. All 32 proofs were recaptured on the junction revision. The preceding capture sets and the measurements from the original branch review remain in the ledger. Repeated identical images count once toward the minimum. The tiles and iron garden tests were captured before the shop and gait changes. Early captures exposed water-only contact poses, camera clipping and sparse life. Later runs exposed the additional Hawa screen collision, a possible shop gap and incorrect lane handedness. Some placement defects remain. PASS means usable for the particular check, not a merge recommendation.

**616 rows**, 586 distinct images, 196 FAIL. Scores include failures and are advisory.

| Phase | Day mean (n) | Golden mean (n) | Night mean (n) |
|---|---|---|---|
| baseline_v0234 | 3.30 (117) | 3.27 (30) | — |
| iter1 | 3.50 (9) | — | — |
| iter2 | 3.92 (30) | 3.94 (24) | 3.94 (24) |
| iter3 | 3.23 (39) | 3.80 (37) | 3.68 (25) |
| iter4 | — | 4.00 (2) | 4.00 (2) |
| iter5 | 3.28 (36) | — | — |
| iter6 | 3.82 (11) | 3.82 (11) | 3.82 (11) |
| iter7 | 4.03 (20) | 3.92 (24) | 3.97 (19) |
| iter8 | — | 4.00 (2) | 4.00 (2) |
| iter9 | 3.50 (3) | 3.25 (2) | 3.67 (3) |
| iter10 | 4.12 (12) | 4.04 (14) | 4.07 (15) |
| iter11 | 3.83 (3) | 3.75 (2) | 3.83 (3) |
| iter12 | 4.17 (9) | 4.04 (14) | 4.07 (15) |
| iter13 | 4.17 (3) | 4.25 (2) | 4.33 (3) |
| iter14 | 4.17 (9) | 4.04 (14) | 4.07 (15) |

All captures use RD 800, PR 1, a 1280×800 viewport and a seeded browser. Life is sampled at 12 s. The first nine Jal Mahal pose screens used SwiftShader with asynchronous timing and are excluded from all comparisons. Matched comparisons used Chromium with Mesa llvmpipe on two CPU cores. I verified the original 66 source and configuration files against the Git objects at 03d3eda2. The baseline server used a production Webpack build and the final server used the production Turbopack build.

The raw single-tick measurements include streaming, shadow updates and shader compilation. Some early runs also shared CPU time with the zone audit. Per-pose deltas can exceed budget even if the median is within it. The rows below include all single-tick pairs. The CSV identifies the after run for each pose. These historical pairs predate the road pass. Warmed timings for subsequent revisions follow. Draws, triangles and milliseconds are medians. The last column counts pairs exceeding +5% in draws or triangles.

| Preset | n | Draws | Triangles | ms | Over 5% |
|---|---|---|---|---|---|
| potato | 24 | 36.5 → 33.5 | 296740 → 272031 | 648.5 → 616 | 8 |
| high | 18 | 76 → 78 | 842984 → 921214 | 1810 → 1292.5 | 4 |

**Gate 8 remains open.** Several raw matched poses breach the 5% draw or triangle limit. Statue Circle plaza_north on potato for example rises from 13 to 14 draws at day. One extra batch alone exceeds the threshold in a scene with so few calls. Streaming differences also affect geometry counts. The low CPU frame rate here cannot predict hardware GPU performance.

### Before the final glass and gait pass

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|high|establishing|71 → 72|741126 → 742458|1218 → 1026|-15.8%|
|potato|establishing|41 → 41|493802 → 493802|422 → 720|+70.6%|
|high|lane_cross|70 → 71|708966 → 713886|1249 → 1152|-7.8%|
|potato|lane_cross|45 → 45|1199198 → 497252|729 → 667|-8.5%|
|high|shop_ne|80 → 81|757238 → 761064|1148 → 1021|-11.1%|
|potato|shop_ne|51 → 49|344372 → 340922|393 → 428|+8.9%|

0/6 warmed views exceeded the geometry limit. Median potato time change across the three matched views was +8.9%. 1/3 were outside ±10%.

### Glazing and walker revision

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|high|establishing|71 → 72|741126 → 742602|970 → 855|-11.9%|
|potato|establishing|41 → 41|493802 → 493802|394 → 553|+40.4%|
|high|lane_cross|70 → 72|708966 → 717860|1171 → 1119|-4.4%|
|potato|lane_cross|51 → 45|545412 → 491238|560 → 769|+37.3%|
|high|shop_ne|81 → 80|758488 → 760210|937 → 764|-18.5%|
|potato|shop_ne|50 → 51|343122 → 343458|486 → 688|+41.6%|

0/6 warmed views exceeded the geometry limit. Median potato time change across the three matched views was +40.4%. 3/3 were outside ±10%.

The first potato baseline overlapped local evidence packaging. Its 865 ms sample may be inflated. Use the isolated repeat below to assess the potato budget.

### Road and shoulder revision

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|high|establishing|71 → 72|741126 → 742602|967 → 1009|+4.3%|
|potato|establishing|41 → 41|493802 → 493802|865 → 406|-53.1%|
|high|lane_cross|74 → 75|1479104 → 1486748|1569 → 1156|-26.3%|
|potato|lane_cross|49 → 45|542808 → 491238|593 → 610|+2.9%|
|high|shop_ne|81 → 79|758488 → 758960|1044 → 854|-18.2%|
|potato|shop_ne|51 → 50|344372 → 342208|546 → 533|-2.4%|

0/6 warmed views exceeded the geometry limit. Median potato time change across the three matched views was -2.4%. 1/3 were outside ±10%.

### Road revision on potato, isolated repeat

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|potato|establishing|41 → 41|493802 → 493802|552 → 520|-5.8%|
|potato|lane_cross|53 → 45|556372 → 491238|468 → 585|+25.0%|
|potato|shop_ne|50 → 50|343122 → 342208|454 → 434|-4.4%|

0/3 warmed views exceeded the geometry limit. Median potato time change across the three matched views was -4.4%. 1/3 were outside ±10%.

### Lighting, terrain and clothing revision

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|high|establishing|71 → 72|741126 → 742698|1064 → 1115|+4.8%|
|potato|establishing|41 → 41|493802 → 493802|767 → 602|-21.5%|
|high|lane_cross|71 → 71|710216 → 716898|950 → 1152|+21.3%|
|potato|lane_cross|44 → 45|485658 → 499624|723 → 728|+0.7%|
|high|shop_ne|80 → 81|757238 → 761684|1025 → 1042|+1.7%|
|potato|shop_ne|48 → 52|340622 → 344740|369 → 478|+29.5%|

1/6 warmed views exceeded the geometry limit. Median potato time change across the three matched views was +0.7%. 2/3 were outside ±10%.

### Junction revision

Ramganj day, PR 1 and RD 800. Two warmup ticks followed by the mean of four timed ticks, including GPU synchronization. No zone QA running.

|Preset|Pose|Draws|Triangles|ms/frame|Δ ms %|
|---|---|---|---|---|---|
|high|establishing|71 → 72|741126 → 742698|1337 → 1532|+14.6%|
|potato|establishing|41 → 41|493802 → 493802|588 → 715|+21.6%|
|high|lane_cross|70 → 71|708966 → 716898|1384 → 1523|+10.0%|
|potato|lane_cross|43 → 45|484408 → 491414|554 → 550|-0.7%|
|high|shop_ne|81 → 82|758488 → 762934|1185 → 1307|+10.3%|
|potato|shop_ne|48 → 50|340622 → 342240|416 → 687|+65.1%|

0/6 warmed views exceeded the geometry limit. Median potato time change across the three matched views was +21.6%. 2/3 were outside ±10%.


## Gate excerpts

```text
npx tsc --noEmit
exit=0 (no diagnostics)

npm run build
✓ Compiled successfully in 865ms
  Finished TypeScript in 5.4s ...
✓ Generating static pages using 1 worker (5/5) in 266ms
exit=0

node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ suites 0
ℹ pass 15
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 1538.816726
exit=0

node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 16
ℹ suites 0
ℹ pass 16
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 1014.501355
exit=0

node tools/qa/v022/audit_ledger.mjs tools/qa/ledger-v022/ledger.jsonl
=== P6W1 V0.22 LEDGER AUDIT (tools/qa/ledger-v022/ledger.jsonl) ===
Total rows:             446
FAIL: 450 audit error(s):
  - Line 1: file missing on disk: research/qa/plan6/before_v022/hawa_mahal__establishing__high__day.png
  - Line 2: file missing on disk: research/qa/plan6/before_v022/hawa_mahal__establishing__high__golden.png
exit=1

python3 tools/part2/qa_zones.py --all
zone z_vibes — Jaipur Ambient Vibes, Shorelines & Wildlife Overlay
  FAIL zone.json — manifest
       E  G0: rect must be [x0, y0, x1, y1] numbers (from part2-zones.json)
       E  G0: replaces.buildings must be true — this is the remake (spec §3)
       E  G0: chunks must be a non-empty list of "cX_Y" ids
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              3        30
G1 catalog-only                  0         0
G2 coverage                      0      3309
G3 physical                      0         0
G4 roads                         0       345
G5 dossier                       0         1
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
31 zone(s), 557498 placements — FAIL (3 error(s)), 4153 warning(s)
exit=1

python3 tools/objects/qa_objects.py
6598 recipes — PASS (0 errors), 2 warning(s)
warnings do not block, but fix them before requesting review.
exit=0

npm run zones:index

[build_zones_index] wrote public/world/part2/zones.json (31 zone(s), 400 chunk(s))
exit=0

npm run objects:index
object index -> public/assets/objects/index.json
exit=0

node tools/qa/v023/perf.mjs
before matched 42 geometry over 12 potato outside ±10% 21 of 24
warm_before matched 6 geometry over 0 potato outside ±10% 1 of 3
latest/warm_before matched 6 geometry over 0 potato outside ±10% 3 of 3
roadbench/warm_before matched 6 geometry over 0 potato outside ±10% 1 of 3
repeat/warm_before matched 3 geometry over 0 potato outside ±10% 1 of 3
bench12/warm_before matched 6 geometry over 1 potato outside ±10% 2 of 3
bench14/warm_before matched 6 geometry over 0 potato outside ±10% 2 of 3
exit=1

CAPTURE_ROOT=../scratch node tools/qa/v023/verify.mjs
baseline_v0234 day 117 rows 73 FAIL 3.30 mean
baseline_v0234 golden 30 rows 30 FAIL 3.27 mean
iter1 day 9 rows 6 FAIL 3.50 mean
iter2 day 30 rows 4 FAIL 3.92 mean
iter2 golden 24 rows 3 FAIL 3.94 mean
iter2 night 24 rows 3 FAIL 3.94 mean
iter3 day 39 rows 18 FAIL 3.23 mean
iter3 golden 37 rows 3 FAIL 3.80 mean
iter3 night 25 rows 3 FAIL 3.68 mean
iter4 golden 2 rows 0 FAIL 4.00 mean
iter4 night 2 rows 0 FAIL 4.00 mean
iter5 day 36 rows 17 FAIL 3.28 mean
iter6 day 11 rows 4 FAIL 3.82 mean
iter6 golden 11 rows 4 FAIL 3.82 mean
iter6 night 11 rows 4 FAIL 3.82 mean
iter7 golden 24 rows 2 FAIL 3.92 mean
iter7 night 19 rows 1 FAIL 3.97 mean
iter7 day 20 rows 2 FAIL 4.03 mean
iter8 golden 2 rows 0 FAIL 4.00 mean
iter8 night 2 rows 0 FAIL 4.00 mean
iter9 night 3 rows 2 FAIL 3.67 mean
iter9 day 3 rows 2 FAIL 3.50 mean
iter9 golden 2 rows 2 FAIL 3.25 mean
iter10 golden 14 rows 0 FAIL 4.04 mean
iter10 night 15 rows 0 FAIL 4.07 mean
iter10 day 12 rows 2 FAIL 4.13 mean
iter11 night 3 rows 1 FAIL 3.83 mean
iter11 day 3 rows 1 FAIL 3.83 mean
iter11 golden 2 rows 1 FAIL 3.75 mean
iter12 golden 14 rows 0 FAIL 4.04 mean
iter12 night 15 rows 0 FAIL 4.07 mean
iter12 day 9 rows 2 FAIL 4.17 mean
iter13 night 3 rows 1 FAIL 4.33 mean
iter13 day 3 rows 2 FAIL 4.17 mean
iter13 golden 2 rows 1 FAIL 4.25 mean
iter14 golden 14 rows 0 FAIL 4.04 mean
iter14 night 15 rows 0 FAIL 4.07 mean
iter14 day 9 rows 2 FAIL 4.17 mean
616 rows, 586 distinct hashes, 616 PNG hashes checked
```

For the latest update I reran TypeScript, production build, v021, v023, captures, timing and ledger verification. Legacy audit, zone, object and indexing outputs above come from the preceding run on the same unchanged datasets. The v021 suite and the new suite passed. The object catalog passed with two warnings. The zone gate passed 30 of 31 zones and failed only on the live overlay. The legacy validator failed because all 446 referenced PNGs are absent. The base tree contains only `ledger.jsonl` in the v022 ledger folder. No historical hashes were changed. Zone indexing produced no diff. The only object index change was generatedAt and was restored.

## Committed PNGs

The textile and walker revision is at `4d6327cb`, the cattle update at `838e74d8`, and the road revision at `72d9765a`. Use `node tools/qa/v023/verify.mjs` to validate the ledger and the native PNG hashes. Replay instructions are in `tools/qa/v023/README.md`.

### Calibration

- [`research/qa/part6-w6/calibration/hawa_mahal__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/hawa_mahal__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/hawa_mahal__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/hawa_mahal__establishing__high__night.png)
- [`research/qa/part6-w6/calibration/hawa_mahal__shop_screen__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/hawa_mahal__shop_screen__high__golden.png)
- [`research/qa/part6-w6/calibration/hawa_mahal__shop_screen__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/hawa_mahal__shop_screen__high__night.png)
- [`research/qa/part6-w6/calibration/jal_mahal__contact_wall__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/jal_mahal__contact_wall__high__golden.png)
- [`research/qa/part6-w6/calibration/jal_mahal__contact_wall__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/jal_mahal__contact_wall__high__night.png)
- [`research/qa/part6-w6/calibration/jal_mahal__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/jal_mahal__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/jal_mahal__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/jal_mahal__establishing__high__night.png)
- [`research/qa/part6-w6/calibration/nahargarh__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/nahargarh__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/nahargarh__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/nahargarh__establishing__high__night.png)
- [`research/qa/part6-w6/calibration/nahargarh__shop_palace__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/nahargarh__shop_palace__high__golden.png)
- [`research/qa/part6-w6/calibration/nahargarh__shop_palace__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/nahargarh__shop_palace__high__night.png)
- [`research/qa/part6-w6/calibration/ramganj__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/ramganj__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/ramganj__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/ramganj__establishing__high__night.png)
- [`research/qa/part6-w6/calibration/ramganj__shop_ne__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/ramganj__shop_ne__high__golden.png)
- [`research/qa/part6-w6/calibration/ramganj__shop_ne__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/ramganj__shop_ne__high__night.png)
- [`research/qa/part6-w6/calibration/statue_circle__contact_plinth__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/statue_circle__contact_plinth__high__golden.png)
- [`research/qa/part6-w6/calibration/statue_circle__contact_plinth__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/statue_circle__contact_plinth__high__night.png)
- [`research/qa/part6-w6/calibration/statue_circle__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/statue_circle__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/statue_circle__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/statue_circle__establishing__high__night.png)
- [`research/qa/part6-w6/calibration/tonk_road__contact_pier__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/tonk_road__contact_pier__high__golden.png)
- [`research/qa/part6-w6/calibration/tonk_road__contact_pier__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/tonk_road__contact_pier__high__night.png)
- [`research/qa/part6-w6/calibration/tonk_road__establishing__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/tonk_road__establishing__high__golden.png)
- [`research/qa/part6-w6/calibration/tonk_road__establishing__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/calibration/tonk_road__establishing__high__night.png)

### Streetlife

- [`research/qa/part6-w6/streetlife/hawa_mahal__lane_north__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/hawa_mahal__lane_north__high__night.png)
- [`research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__day.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__day.png)
- [`research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__golden.png)
- [`research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/hawa_mahal__lane_south__high__night.png)
- [`research/qa/part6-w6/streetlife/ramganj__lane_cross__high__day.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/ramganj__lane_cross__high__day.png)
- [`research/qa/part6-w6/streetlife/ramganj__lane_cross__high__night.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/ramganj__lane_cross__high__night.png)
- [`research/qa/part6-w6/streetlife/ramganj__lane_east__high__day.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/ramganj__lane_east__high__day.png)
- [`research/qa/part6-w6/streetlife/ramganj__lane_east__high__golden.png`](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w6/research/qa/part6-w6/streetlife/ramganj__lane_east__high__golden.png)
