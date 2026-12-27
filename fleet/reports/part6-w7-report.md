# W7 engine fidelity at distance

**Review requested. Do not merge.** Branch `plan6/w7` starts at `fa902ff75db4b32450e0c00ea3152e442c2c449e`. Main advanced one dispatch commit before checkout. No version, asset, placement or W6 changes.

**Self-audit** — The orchestrator bar is 5.5 overall + 5.0 establishing. My honest expectation is about 4/10 overall and 4/10 establishing. Repeated block silhouettes, empty stretches of ground and stiff walkers still limit realism. I would keep Phase 1 closed pending the independent audit. No claim of GTA 6 parity.

Main sync a46ac1ec includes #142 and passed 72 tests. The images below predate the depth allocation change.

## Shader and rendering pass at b36e2d67

[Measurements and replay instructions](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/output.md). Combined AO compositing and final output passes, filtered fine facade details and sampled the last completed submission directly.

| View at RD 800 | Draws | Triangles | Software ms/frame |
|---|---|---|---|
| driver day high | 47 → 45 | 160622 → 160620 | 1870 → 1855 |
| driver golden high | 59 → 47 | 309150 → 163330 | 2121 → 1802 |
| driver day potato | 20 → 19 | 136214 → 136213 | 1657 → 1126 |
| overhead day potato | 15 → 14 | 60740 → 60739 | 969 → 861 |
| reverse day high | 80 → 78 | 230748 → 230746 | 2100 → 1794 |
| reverse golden high | 86 → 81 | 237996 → 235358 | 1877 → 1837 |

**Performance remains open.** Both potato views passed this rerun. An earlier run measured overhead at 643 → 870 ms before a workspace restart cleared its temporary evidence. The linked report records the uncertainty. The geometry ceiling failed in 4 of 32 original pairs. All 24 calibration and 17 streetlife paths now show iter15. TypeScript and build passed. v021 passed 15/15 and v023 passed 56/56. Ledger verification returned `887 verified native PNGs, 24 calibration, 413 FAIL`.

## Tonk Road at 0728c50e

[All 10 pairs and reproduction steps](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/divided.md). Independent follow-up against 522b7284. The 400-chunk audit found one qualifying split in z30/c12_19. Four tapered connections carry pavement, kerbs and stripes past a metro pier. The first attempt left a median displaced by 2.152 m. The second aligned it with both neighbors. Asphalt follows the grade and varies polish across wheel paths. A tighter doorway tolerance catches shallow burial. Across 88,212 sites, 50 overlaps remain including 36 deep and two across seams.

**Performance gate remains open.** At RD 800 both potato pairs stayed within budget (driver 1383 → 1027 ms, overhead 924 → 942 ms on software). High reverse day draws rose 80 → 104 and triangles 230196 → 340448. Golden draws rose 94 → 105. The cause is unresolved. Walkers enter traffic and striping bends sharply. Advisory means were 4.5 day and 4.5 golden for the ten final views.

TypeScript and build passed. v021 passed 15/15 and v023 passed 54/54. Ledger verification returned `834 verified native PNGs, 24 calibration, 386 FAIL`. This adds 10 before, four rejected trial and 10 final frames. This earlier round retained iter13 images. This targeted pass did not repeat those suites or the content gates.

## Earlier hillside neighborhoods and rendering at a5f82d00

### Housing

- On steep lots, each wall used to start at its own terrain elevation. Roofs broke apart and some rooms were open to the sky. For eligible residential kits, the solver now infers storeys from local grade, levels them relative to the entrance and closes the downhill side. The 400-chunk audit fitted 1,564 shells, up from 1,401. Unsupported strips, mixed sites and extreme slopes still have conservative limits.
- A regression test caught a door 0.73 m below grade after a setback. I rejected the trial build and kept its four frames as failures. The correction samples the moved door and all four foundation corners. The test covers four real lots in z15. The narrow house in the alley still looks awkward.
- The expanded spacing pass checks ordinary residential kits by their fitted footprint. It moved 2,996 sites, including 178 with bounded horizontal scaling. The overlap audit counts 2,206 conflicts before the lot pass, 77 after the previous version and **50 after this revision**, including 36 deep and two across tile seams. No measured penetration worsened. These are footprint checks. They cannot rule out all mesh intersections. No authored placements changed.

### Rendering

Masonry now uses per-view visibility for batches of at least 64 boxes on multi-draw drivers. Other drivers keep the instanced path. Shadows use their own visibility. After hidden faces and window attributes are finalized, unreferenced vertices are removed without changing the order of drawn triangles. Residential glazing has recessed walls, curtains, mullions and varying light. Plaster uses four parallel lattice samples in place of four sine hashes. The shader changes were measured together with the geometry changes.

### Review and reproduction

[64 matched pairs](research/qa/part6-w7/neighborhoods.csv) compare iter12 and iter13. [40 original comparisons](research/qa/part6-w7/current.csv) use fa902ff7. The prior direct comparison is now baseline12.csv. The 24 calibration and 17 life paths listed below are unchanged. Archived iter12 images are under iter12 and warm_iter12. Every pair matches camera, pose, slot, preset, RD 800, PR 1, 1280×800 resolution, warmup and ticks. All 64 final captures recorded zero page errors.

Use the production setup below with MODE=iter13 and separate output directories. Add this group to the previous north_lots, potato and canonical commands, changing their mode to iter13. The offline viewer includes the alley failure.

```sh
W7=1 BENCH=1 TICKS=2 CORRIDORS=1 LOC=hillside MODE=iter13 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/building-review.py review.html --neighborhoods
```

### Matched performance

Values are group medians. Percentages are medians of the individual paired percentage changes. The last column counts views that exceed +5% in either draws or triangles. The last two rows compare directly to fa902ff7.

| Group | Views | Draws | Triangles | Paired tris | Software ms | Paired time | Over |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hillside, High warm | 9 | 48 → 45 | 357,978 → 282,338 | -21.5% | 1,317 → 1,291 | -3.6% | 2 |
| North lots, High warm | 6 | 64 → 58 | 643,611 → 307,246 | -7.7% | 1,299 → 1,083.5 | -9.7% | 0 |
| Potato warm | 8 | 34.5 → 34 | 192,967 → 192,782 | +0.0% | 773 → 1,103.5 | +43.1% | 0 |
| Calibration, High cold | 24 | 67 → 65 | 304,234 → 323,148 | +0.0% | 2,193.5 → 1,860 | -18.5% | 1 |
| Street life, High cold | 17 | 67 → 66 | 454,451 → 454,487 | +0.0% | 1,983 → 1,579 | -31.7% | 0 |
| Original High cold | 32 | 72.5 → 66.5 | 715,710 → 397,282 | -45.0% | 2,829.5 → 1,749.5 | -37.3% | 3 |
| Original potato warm | 8 | 31.5 → 34 | 244,189 → 192,782 | -18.0% | 982 → 1,103.5 | +20.1% | 2 |

Timing is wall time in software Chromium on two cores, including browser scheduling. The warm runs use two warm-up and two measured ticks, cold runs one tick. Cold timings can include streamed geometry, environment updates, shadow refresh or reflection work. Geometry exceptions count in full.


**Misses against iter12.** Alley day went from 353,286 to 1,195,026 triangles and golden from 356,648 to 1,321,736. Both recorded zero reflection updates. Shadow refreshes and streamed geometry are included in totals and are not individually timed. The cause is unresolved. Hawa Mahal establishing golden also missed. The potato median paired frame time rose 43.1% against iter12 despite almost unchanged triangles. Six of eight potato times fall outside ±10%.

**Misses against fa902ff7.** Hawa Mahal south lane in all three slots and both potato establishing views exceed the geometry allowance. Seven of eight potato frame times fall outside ±10%. Software noise is possible. No hardware speedup is claimed.

### Advisory review

| Phase | Day (n) | Golden (n) | Night (n) | FAIL |
|---|---:|---:|---:|---:|
| iter12 | 4.00 (16) | 4.04 (24) | 4.08 (24) | 27 |
| trial13 | 3.00 (3) | 3.00 (1) | — | 4 |
| iter13 | 4.31 (16) | 4.25 (24) | 4.29 (24) | 26 |


The 24 calibration scores average 4.17, also 4.17 for the 12 wides. All eight original life views have 13–27 agents in the frustum. Ramganj cross at night and east at golden remain advisory failures. Non-road counts at day, golden and night were 22 at Jal Mahal, 10 at Nahargarh and 13 at Statue Circle. Jal Mahal day remains a visual failure. Counts do not measure occlusion or believability.

### Gates

```
npx tsc --noEmit                          exit 0
npm run build                             exit 0
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 49
ℹ pass 49
ℹ fail 0
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
  after: { overlaps: 50, deep: 36, seams: 2, fixed: 22, depth: 46.1813 },
  worse: 0
python3 tools/qa/v023/w7.py
810 verified native PNGs, 24 calibration, 367 FAIL
5 native pairs, slider works []
python3 tools/objects/qa_objects.py
6598 recipes — PASS (0 errors), 2 warning(s)
npm run zones:index && npm run objects:index
public/world/part2/zones.json []
public/assets/objects/index.json ['generatedAt']
python3 tools/part2/qa_zones.py --all  (previous full run, unchanged inputs)
31 zone(s), 557498 placements — FAIL (3 error(s)), 4153 warning(s)
```

30/31 zones pass. BUG-0072 remains confined to z_vibes. Index regeneration used a scratch copy. All sections below describe previous iterations.

## Earlier rendering and residential pass at d166bd23

The earlier lot fixes remain in place. I kept the 800 m render distance, 1280×800 viewport, PR 1, camera coordinates, time slots and quality presets fixed. The calibration and streetlife directories at 55b3398a contained iter12. Earlier images remain under their phase names. The original W6 set is untouched.

- **Shading.** Houses now vary their arch proportions, limewash and joinery. The sill and trim catch a short band of shade. Some windows have timber shutters, with slats fading at distance. The fragment shader skips the detailed glazing calculation outside the openings.
- **Visibility.** Each camera uses its own instance list. An off-camera building can still cast a shadow. When the camera, matrices, detail and membership are unchanged, the main view can reuse its indirect draw list. Road geometry follows the terrain and keeps its separate bounds handling.
- **JSON delivery.** In this checkout `/jw/manifest` returned `packs: null`. The initial c395a401 change missed that path. At 9c289749 the source catalog began using the existing visibility kernel without requiring binary asset packs. Secondary objects share geometry and use their authored levels of detail. The non-WASM fallback remains available. No Rust or generated WASM changes.
- **House detail.** The initial optimization exposed a broken Ramganj LOD. Its 71-part bazaar building became a single unglazed box. I rejected that result. At d166bd23 houses retain the shell chosen for their streaming ring. A CPU pass removes complete opaque quads only where another solid box covers the entire face and extends beyond it. Mixed primitives, rotations and large assemblies skip this optimization. The new tests exercise the real Ramganj window and roof positions, coplanar paint, a small gap, an enclosed cube, matrix and LOD changes, a shadow camera and the existing WASM kernel.



| Subject | Before | Final |
|---|---|---|
| Facade shading | ![Facade shading iter9](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter9/north_lots__facades__high__day.png) | ![Facade shading iter12](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter12/north_lots__facades__high__day.png) |
| Evening shutters | ![Evening shutters iter9](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter9/north_lots__facades__high__night.png) | ![Evening shutters iter12](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter12/north_lots__facades__high__night.png) |
| Hill view | ![Hill view iter9](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter9/north_lots__ridge__high__day.png) | ![Hill view iter12](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter12/north_lots__ridge__high__day.png) |
| Rejected LOD and repair | ![Rejected LOD and repair iter11](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter11/ramganj__establishing__potato__day.png) | ![Rejected LOD and repair iter12](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/857e64aa1a46ef865437517e3ef2c491c93cc9fe/research/qa/part6-w7/warm_iter12/ramganj__establishing__potato__day.png) |

The first three pairs start at ba6a5c71, the last at 9c289749. All right-hand views use d166bd23. Open `tools/qa/v023/w7.html` over local HTTP for the full slider. Choose **Compare earlier LOD** for the failed lower-detail model. The reported performance comparison uses the previous build on the left.


### Matched performance

Values are group medians. Percentages are medians of the individual paired percentage changes. The last column counts views that exceed +5% in either draws or triangles. The last two rows compare directly to fa902ff7.

| Group | Views | Draws | Triangles | Paired tris | Software ms | Paired time | Over |
|---|---:|---:|---:|---:|---:|---:|---:|
| North lots, High warm | 6 | 56.5 → 64 | 477,956 → 643,611 | -36.0% | 1,622 → 1,299 | -26.5% | 1 |
| Potato warm | 8 | 39 → 34.5 | 245,503 → 192,967 | -17.8% | 870 → 773 | -13.5% | 0 |
| Calibration, High cold | 24 | 70 → 67 | 604,021 → 304,234 | -49.9% | 2,713.5 → 2,193.5 | -24.5% | 4 |
| Street life, High cold | 17 | 74 → 67 | 759,150 → 454,451 | -32.6% | 2,404 → 1,983 | -20.4% | 1 |
| Original High cold | 32 | 72.5 → 67 | 715,710 → 384,694 | -42.2% | 2,829.5 → 2,342 | -14.8% | 5 |
| Original potato warm | 8 | 31.5 → 34.5 | 244,189 → 192,967 | -17.5% | 982 → 773 | -28.5% | 2 |

Timing is wall time in software Chromium on two cores, including browser scheduling. The warm runs use two warm-up and two measured ticks, cold runs one tick. Cold timings can include streamed geometry, environment updates, shadow refresh or reflection work. Geometry exceptions count in full.

| Warm view | Calls | Triangles | Software ms | Reflection updates |
|---|---:|---:|---:|---:|
| hawa_mahal establishing day | 40 → 40 | 159458 → 144108 | 1523 → 819 | 0 → 0 |
| hawa_mahal establishing golden | 42 → 42 | 162820 → 147470 | 869 → 855 | 0 → 0 |
| north_lots facades day | 54 → 56 | 465137 → 297287 | 1873 → 1069 | 0 → 0 |
| north_lots facades night | 59 → 60 | 469749 → 300649 | 1331 → 1196 | 0 → 0 |
| north_lots pair day | 45 → 68 | 475650 → 1568882 | 1145 → 1197 | 0 → 0 |
| north_lots pair night | 50 → 50 | 480262 → 396152 | 1371 → 1401 | 0 → 0 |
| north_lots ridge day | 96 → 86 | 5740188 → 891070 | 8396 → 1930 | 1 → 1 |
| north_lots ridge night | 100 → 90 | 5743550 → 894432 | 6060 → 1404 | 0 → 0 |
| ramganj establishing day | 48 → 39 | 556998 → 433300 | 860 → 817 | 0 → 0 |
| ramganj establishing golden | 50 → 41 | 560360 → 436662 | 871 → 679 | 0 → 0 |
| statue_circle establishing day | 26 → 23 | 240098 → 168394 | 978 → 606 | 0 → 0 |
| statue_circle establishing golden | 38 → 26 | 304000 → 175332 | 1028 → 992 | 0 → 0 |
| tonk_road establishing day | 29 → 28 | 243822 → 210602 | 740 → 547 | 0 → 0 |
| tonk_road establishing golden | 31 → 30 | 247184 → 213964 | 633 → 729 | 0 → 0 |

### Advisory review

| Phase | Day (n) | Golden (n) | Night (n) | FAIL |
|---|---:|---:|---:|---:|
| iter9 | 4.18 (17) | 4.12 (8) | 4.00 (7) | 8 |
| iter10 | 4.14 (7) | 4.00 (4) | 4.33 (3) | 14 |
| iter11 | 4.14 (7) | 4.00 (4) | 4.33 (3) | 5 |
| iter12 | 4.23 (13) | 4.19 (21) | 4.24 (21) | 18 |

Earlier phases below describe their original samples. Iter10 was marked failed because the renderer change missed JSON delivery. Iter11 includes the visibly simplified shop failures. These scores are advisory and the samples differ.


**Performance gate still open.** All 24 calibration pairs used fewer triangles than the previous W7 renderer. The median paired reduction was 49.9%. The critical exception in the new warm views is north_lots pair by day, 475650 → 1568882 triangles and 45 → 68 calls. Both recorded zero reflection updates. The cause of the extra pass work is unconfirmed. The four Jal Mahal calibration views and its daytime visitor view exceeded the draw limit. These six failures remain in the ledger. Warm Tonk Road golden exceeded the previous potato time by 15.2%.

Against fa902ff7, five High and two potato comparisons miss the geometry limit. These are Hawa Mahal south lane by day, both Jal Mahal contact and wide slots, and both Hawa Mahal potato views. No potato timing exceeded the original baseline by 10%. Software timing is indicative only. Other checks ran concurrently with parts of the captures. The night ridge comparison includes one reflection update before and zero after, so its timing is not an isolated measure of the optimization.

For a broad visual check I compared luminance at 80×50 using box averaging of the native captures. Pearson correlation to the previous samples had a minimum of 0.994 and a median of 0.9994 on the 24 calibration views. This checks composition only. Roof forms still repeat, flowers and roadside detail are uneven and the close shop view in ward15 remains unresolved. No placement data changed. The full-map audit reproduced the previous 77 remaining intersections. All 17 life views retained 13–36 agents in the frustum, including 22 non-road at Jal Mahal, 10 at Nahargarh and 13 at Statue Circle on the visitor cameras. Counts cannot rule out occlusion.


### Evidence and reproduction

The collection includes every attempted scene with a completed capture. The main comparison is `research/qa/part6-w7/rendering.csv` with 14 new warm pairs and 41 canonical rechecks. `shading.csv`, `streaming.csv` and `shells.csv` isolate the intermediate stages. `current.csv` compares 40 matching views to fa902ff7. The last round's direct comparison is archived in `previous.csv`. Warm benchmarks use the previous production build at ba6a5c71 and the current renderer. The High canonical comparisons use the previous committed iter8/iter9 files.

The live harness uses production Next, Chromium via ANGLE/Mesa, two software threads and separate OUT directories. At each engine revision run the commands below with BASE set to that production server, the earlier capture environment, and the matching MODE. The first two commands use bench9, iter10, iter11 and iter12 respectively. The third uses iter12. The ledger calls bench9 iter9.

```sh
W7=1 BENCH=1 TICKS=2 CORRIDORS=1 LOC=north_lots SLOT='day|night' SHOT='pair|facades|ridge' node tools/qa/v023/capture.mjs
W7=1 BENCH=1 TICKS=2 REPLAY='/warm_baseline_v0235/.*__potato__' node tools/qa/v023/capture.mjs
W7=1 REPLAY='/(calibration|streetlife)/' MODE=iter12 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/building-review.py review.html --rendering
```

The earlier complete zone check still applies to unchanged public data and validator sources. I stopped a redundant full-zone rerun during the software replay. The three manifest errors in z_vibes remain open. The object and index gates ran again, using a separate copy for index generation. The zone index matched exactly. Only the object index timestamp differed.


```text
npx tsc --noEmit   (exit 0, no diagnostics)
npm run build
✓ Compiled successfully in 1575ms
  Finished TypeScript in 6.0s
✓ Generating static pages using 1 worker (5/5) in 192ms
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 47
ℹ pass 47
ℹ fail 0
python3 tools/objects/qa_objects.py
6598 recipes — PASS (0 errors), 2 warning(s)
npm run zones:index && npm run objects:index  (changed fields)
public/world/part2/zones.json []
public/assets/objects/index.json ['generatedAt']
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
  after: { overlaps: 77, deep: 60, seams: 2, fixed: 39, depth: 84.758 },
  worse: 0
python3 tools/qa/v023/w7.py
733 verified native PNGs, 24 calibration, 328 FAIL
```

## Earlier house spacing and lane shading

I measured the buildings after the engine had fitted walls and roofs. A per-tile check missed neighbors across tile boundaries. I now collect oriented footprints from all 400 chunks of the 30 numbered zones, check nearby roads and structures, and compile adjustments by source ID. At load time the same offset applies to each building's floors, backing, roof and aligned attachments. The loader checks the input count, center and grade before applying a change. No neighboring tile needs to be resident. No source placement or recipe changed.

| Full map across 88,212 building groups | Before | First pass | Final |
|---|---:|---:|---:|
| Pairs intersecting by more than 1 mm | 2,206 | 142 | 77 |
| Penetration over 32 cm | 1,107 | 103 | 60 |
| Across a tile boundary | 111 | 2 | 2 |

**96.5% fewer intersecting footprints.** Of 2,951 adjusted groups in 206 chunks, 181 needed a 6–18% horizontal reduction. Storey heights are unchanged. Median change to the group center was 0.435 m. 310 moved over 3 m. The 6 m search radius applies to the outline center. Scaling an asymmetric group can shift its component centroid slightly further. No measured pair including monitored obstacles got worse by over 2 mm.

The first pass still locked houses fitted with a door named `temple_brass_double`. I allowed this door only on ordinary fitted kits within the size limits, keeping landmark tags and actual temple structures protected. The c11_9 pair b253/b254 went from 4.1952 m penetration to zero. A separate regression test decodes both sides of the c16_14/c16_15 seam in both orders and checks that the original 5.8306 m intersection disappears.

**Limits.** These are oriented horizontal bounds. They can include open courtyards, ignore vertical separation and omit isolated props, balconies or signs. A clean footprint alone cannot prove visual clearance. 39 remaining pairs have two fixed structures. Two boundary cases remain at c4_11/c5_11 and c13_15/c14_15. The [full pair list](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/overlap.csv) gives source IDs and depths. The example recipe is one member of each assembly. The sparse adjustments depend on the current map. Regenerate with `node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write` if that input changes.

Newly exposed terrace ends now have arched openings, view-dependent recess shading, grille shadows and varied night emission. On vertical mineral surfaces the shader looks outward into the district contact map. Nearby buildings darken the lower storeys across a narrow lane. The effect fades with height and distance. The ridge still has recognizable repeated silhouettes. The high boundary camera still hides some of the separation.

### Matched views

| View | Before | After |
|---|---|---|
| Separate terraces | ![Separate terraces iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter7/north_lots__pair__high__day.png) | ![Separate terraces iter8](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter8/north_lots__pair__high__day.png) |
| Side wall at night | ![Side wall at night iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter7/north_lots__facades__high__night.png) | ![Side wall at night iter8](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter8/north_lots__facades__high__night.png) |
| Eastern seam | ![Eastern seam iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter7/east_seam__roofs__high__day.png) | ![Eastern seam iter8](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter8/east_seam__roofs__high__day.png) |
| Residential brass door | ![Residential brass door iter8](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter8/brass_lane__kits__high__day.png) | ![Residential brass door iter9](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/b36722104a2d0bbcbc69977b6b16f57331d0158b/research/qa/part6-w7/iter9/brass_lane__kits__high__day.png) |

First three pairs compare f346ebbf with c0cd771d. The last compares c0cd771d with 48961791. The last change affects six tiles. I captured all seven Nahargarh views again, plus eight daytime views of the affected neighborhoods and three brass-door views. The remaining canonical cameras are over 1.3 km from the nearest changed building, beyond RD 800. Calibration and streetlife at this stage contained iter8 with Nahargarh at iter9. Older versions are archived under their phase. The close ward15 row camera loses doorway clearance at iter9 and is marked FAIL. All eight historical street-life cameras have 13–27 agents in the frustum. The nine visitor views report 22, 10 and 13 non-road agents at the ghat, landing and plaza respectively. Counts cannot establish visibility through occlusion or believable animation. Two Ramganj road views retain advisory failures.

### Performance and gates

**Budget not met.** All comparisons use the same pose, slot, preset, ticks, warmup, RD 800, PR 1 and native 1280×800. Table entries show medians before and after. Last column counts pairs over +5% draws or triangles. The [direct baseline table](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/research/qa/part6-w7/previous.csv) covers 32 exact matches to the canonical High views and eight warm potato views at fa902ff7. Nine new visitor views have no baseline match.

| Pair group | Pairs | Draws | Triangles | Software ms | Over |
|---|---:|---:|---:|---:|---:|
| High baseline to current | 32 | 72.5 → 72 | 715710 → 665046 | 2829.5 → 2587.5 | 10 |
| Potato baseline to iter8, warm | 8 | 31.5 → 39 | 244189 → 245503 | 982 → 1504 | 3 |
| High iter7 to iter8 targeted | 30 | 50 → 49.5 | 533397.5 → 538760.5 | 2968.5 → 3052 | 0 |
| High iter7 to iter8 canonical | 41 | 72 → 72 | 720462 → 669270 | 2652 → 2470 | 3 |
| High iter8 to iter9 | 18 | 58 → 64 | 630628 → 799532 | 3052 → 2904 | 1 |

Hawa Mahal south lane exceeded both geometry limits across all three slots in the iter8 replay. Nahargarh golden wide jumped from 628673 to 1250237 triangles in the final replay. The warm potato median paired time change was +27.49%, with six over +10%. Hawa Mahal both slots and Statue Circle golden exceeded geometry limits. Software timing includes contention during verification. I count the geometry failures regardless of timing noise. See `overlaps.csv`, `potato.csv` and `brass.csv` under the W7 evidence directory for per-frame values. The earlier performance tables below describe historical runs.

| Phase including archived captures | Day mean (n) | Golden mean (n) | Night mean (n) | Advisory FAIL |
|---|---:|---:|---:|---:|
| iter7 | 3.69 (16) | 3.89 (27) | 3.79 (28) | 31 |
| iter8 | 4.14 (21) | 4.16 (32) | 4.07 (29) | 29 |
| iter9 | 4.40 (10) | 4.25 (4) | 4.25 (4) | 2 |

The samples differ by phase. Replayed reviews retain the prior assessment where the visible issue was unchanged. The FAIL total includes earlier iterations and performance checks.

```text
npx tsc --noEmit  (exit 0, no diagnostics)
npm run build
✓ Compiled successfully in 20.1s
  Finished TypeScript in 18.7s
✓ Generating static pages using 1 worker (5/5) in 483ms
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 40
ℹ pass 40
ℹ fail 0
python3 tools/qa/v023/w7.py
636 verified native PNGs, 24 calibration, 285 FAIL
```

The earlier zone, object and index checks below apply to unchanged world and catalog data. BUG-0072 remains open. The previous map audit reproduced the same placement, door and summary files byte for byte. Run the following from the root with the earlier capture environment and a fresh OUT per command.

```sh
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
CORRIDORS=1 LOC='north_lots|east_seam|ward15' MODE=iter8 node tools/qa/v023/capture.mjs
W7=1 REPLAY='/(calibration|streetlife)/' MODE=iter8 node tools/qa/v023/capture.mjs
W7=1 BENCH=1 TICKS=2 REPLAY='/warm_baseline_v0235/.*__potato__' MODE=iter8 node tools/qa/v023/capture.mjs
CORRIDORS=1 LOC=brass_lane MODE=iter9 node tools/qa/v023/capture.mjs
W7=1 REPLAY='/(calibration|streetlife)/nahargarh__' MODE=iter9 node tools/qa/v023/capture.mjs
CORRIDORS=1 LOC='north_lots|ward15' SLOT=day MODE=iter9 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/building-review.py review.html --overlaps
```

## Earlier building pass

The comparison below uses `fb02748e` on the left and the building pass on the right. North Bank uses the final fitting code at `db67ece6`. Tonk uses the earlier iter6 capture. The subsequent door and sign corrections apply only to the North Bank kits. All images use the same camera, High, RD 800, PR 1 and 1280×800.

| Camera | Before | After |
|---|---|---|
| North Bank terraces | ![North Bank terraces iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter4/ward15__roofscape__high__day.png) | ![North Bank terraces iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter7/ward15__roofscape__high__day.png) |
| Street portal | ![Street portal iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter4/ward15__row__high__day.png) | ![Street portal iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter7/ward15__row__high__day.png) |
| Roof support | ![Roof support iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter4/ward15__stack__high__golden.png) | ![Roof support iter7](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter7/ward15__stack__high__golden.png) |
| Upper floors on Tonk Road | ![Upper floors on Tonk Road iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter4/tonk_road__pier__high__night.png) | ![Upper floors on Tonk Road iter6](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/191d2b18c9e919b74014b54a5f16cf035e79365b/research/qa/part6-w7/iter6/tonk_road__pier__high__night.png) |

**Where it helped.** Three-metre panels were stacked at different heights on sloping ground. A single tile could occupy one corner of an otherwise open roof. The first repair tied wall and pier stacks to shared floors and added a supporting core. The iter5 images show the resulting pale terraces merging together. Iter6 added staggered paving, darker edges, rear parapets and projecting courses. Iter7 fitted each doorway to either a surviving wall or the recessed backing and moved only nearby, similarly oriented, untagged business signs and arch windows.

- The scan of all 400 numbered chunks found 1,401 fitted shells and 12 shallow wall runs in z15. It fitted 1,291 roof pieces, 597 rooftop fixtures, 1,401 doors and 153 signs or windows. Internal partitions, mixed complexes and steep sites are skipped. The older placement offsets still reproduce byte for byte before the kit adjustments.
- [Door measurements](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/doors.csv) compare the horizontal gap in metres between each pivot and the nearest oriented panel footprint from the same source. Median gap fell from 0.854 to 0.0204 m. Of the 1,401 doors, 188 remain over 0.20 m from a panel. Including the new core brings the largest gap to 0.0308 m. This metric ignores height, carved trim and collision. It cannot certify walkable entrances.
- The [zone audit](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/zones.csv) evaluated 223 single-piece building recipes at three detail levels using the fallback interpreter. In 24 numbered zones the close meshes gained deeper plinths or glazing with projecting sunshades on side or rear walls. 60,157 placements use recipes with deeper plinths and 26,930 use recipes with new windows. These groups overlap. The separate kit repair affects z15. This pass found no compatible new geometry in z04, z05, z08, z11 or z23. The z_vibes overlay is outside these counts.
- Across all audited close meshes the additional triangles total 0.835% before culling. The largest individual recipe increase at any level was 3.49%. The scan checks index ranges, vertex attributes, palette indices and repeat application. These figures exclude the separate instanced terrace boxes. Window clearance is an approximate check against existing vertices. Some long blank walls, isolated hill structures, conspicuous repeated trim and roof intersections remain. No assets or source placements changed.

**Evidence and limits.** Open `tools/qa/v023/w7.html` from a local HTTP server at the repository root. Drag over a frame to reveal the difference. The [74-pair comparison](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/research/qa/part6-w7/buildings.csv) includes 12 North Bank frames, 21 road frames, 24 calibration and 17 street-life rechecks. Four new cameras in c10_10 use absolute heights recorded in the ledger. The official calibration and street-life directories at that point contained iter7. The earlier versions remain in iter4. The original W6 directory is unchanged.

| High, cold, RD 800 | Pairs | Median draws | Median triangles | Median ms | Draws or triangles over +5% |
|---|---|---|---|---|---|
| North Bank | 12 | 46.5 → 46.5 | 530409.5 → 533397.5 | 3892 → 2936.5 | 0 |
| Roads | 21 | 74 → 74 | 788352 → 790594 | 2292 → 2351 | 0 |
| Calibration and street life | 41 | 72 → 72 | 712410 → 720462 | 2268 → 2652 | 6 |

The 33 targeted views stayed within +5%. Maximum triangle growth was 2.62% and maximum draw growth was 1.32%. **The broader geometry gate remains open.** One cold replay at Hawa Mahal and five at Jal Mahal exceeded the limit. The largest increase was 98.0% in triangles on the Jal Mahal daytime visitor view. Counters include reflection and shadow work. These one-tick captures do not isolate the cause. Warmed and potato tests below belong to the earlier W7 run. The software timings are too variable to claim a speedup.

| Current ledger phase | Day mean (n) | Golden mean (n) | Night mean (n) | FAIL |
|---|---|---|---|---|
| iter4 | 3.82 (17) | 3.96 (28) | 3.79 (29) | 31 |
| iter5 | 3.00 (4) | 3.00 (4) | 3.00 (4) | 12 |
| iter6 | 4.45 (11) | 4.45 (11) | 4.09 (11) | 9 |
| iter7 | 4.50 (10) | 4.33 (21) | 4.18 (22) | 13 |

**Reproduction.** Use the earlier capture environment with fresh output directories. The pre-repair ward run used the new camera definitions against the fb02748e production bundle. The only change from iter6 to iter7 that affects appearance is the z15 mounting pass. Source placements and assets remain untouched.

```text
npx tsc --noEmit (exit 0, no diagnostics)
npm run build
✓ Compiled successfully in 4.3s
  Finished TypeScript in 10.5s ...
✓ Generating static pages using 1 worker (5/5) in 472ms
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 35
ℹ pass 35
ℹ fail 0
node --experimental-strip-types tools/qa/v023/map-audit.mjs /tmp/adjustments.csv /tmp/doors.csv
node --experimental-strip-types tools/qa/v023/elevation-audit.mjs /tmp/zones.csv
CORRIDORS=1 MODE=iter6 node tools/qa/v023/capture.mjs
[v023-capture] DONE captured=33 skipped=0 errors=0
CORRIDORS=1 LOC=ward15 MODE=iter7 node tools/qa/v023/capture.mjs
[v023-capture] DONE captured=12 skipped=0 errors=0
W7=1 REPLAY='/(calibration|streetlife)/' MODE=iter7 node tools/qa/v023/capture.mjs
[v023-capture] DONE captured=41 skipped=0 errors=0
python3 tools/qa/v023/building-review.py /tmp/Jaipur-building-review.html
python3 tools/qa/v023/w7.py
518 verified native PNGs, 24 calibration, 236 FAIL
```

## Previous road and building pass at fb02748e

The left image in each pair is W7 at `dedc7bcb`. The right image uses the engine at `80296426`. Both use High, RD 800, PR 1 and the same camera and time. The original comparison with `fa902ff7` follows below.

| View | Before | After |
|---|---|---|
| Tonk metro | ![Tonk metro iter2](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter2/tonk_road__pier__high__day.png) | ![Tonk metro iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter4/tonk_road__pier__high__day.png) |
| Tonk highway | ![Tonk highway iter2](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter2/tonk_road__highway__high__day.png) | ![Tonk highway iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter4/tonk_road__highway__high__day.png) |
| Western highway | ![Western highway iter2](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter2/west_highway__seam__high__golden.png) | ![Western highway iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter4/west_highway__seam__high__golden.png) |
| Ramganj | ![Ramganj iter2](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter2/ramganj__corner__high__day.png) | ![Ramganj iter4](https://raw.githubusercontent.com/NamanSoni78/Jaipur-Wednesday/883bb4bfe7a028a89677e8f422b9e7239c5a4786/research/qa/part6-w7/iter4/ramganj__corner__high__day.png) |

**Roads.** The engine checks the ends of at-grade spans across neighbouring tiles. Facing ends with comparable widths can share pavement. Longer highway links need supporting pavement on both halves. The first pass still left bare ground under Tonk's viaduct because its piers blocked the infill. The second pass allows median supports and retains the building check. The ground and slabs now sample the same world-space aggregate. Polished wheel paths, binder variation and wetness control roughness. Low sunlight can produce strong glare. Lane paint and medians still end at some gaps. Ramganj's plaza approaches remain sparse. These changes affect rendering and leave the traffic graph unchanged.

**Placement.** The offline scan covered 400 chunks in all 30 numbered zones. It found 101,490 at-grade spans and proposed 50,254 links, including 2,072 at least 12 m wide. These counts precede neighbour matching and obstruction checks and include short joints that earlier code may already cover. The scan excludes the separate z_vibes overlay. It checked 98,581 site groups, including fixed obstacles. The runtime adjusts eligible groups within their own chunk before light extraction and rendering. Authored files are unchanged. The solver uses rotated footprints, allows shallow eave overlap and rejects moves that worsen a checked neighbouring conflict. Large complexes, untagged buildings and protected landmarks stay fixed. A chunk boundary limits movement. Building checks do not include neighbours in the next chunk.

- 8,440 distinct groups changed across 269 chunks in 25 zones. 2,973 shifted horizontally (median 0.61 m, maximum 1.99 m) and 5,688 received a grade correction. These sets overlap. All 1,049 adjusted multi-part groups retained their relative positions within 0.3 mm in the audit.
- Of 2,818 road-clearance conflicts found at solve time, 1,808 cleared. Of 1,627 building conflicts, 757 cleared. Deep overlaps and constrained lots remain. Counts use footprint proxies and include clearance margins. They are not a visual inspection of every building.
- See [zone totals](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/map.json) and [individual adjustments](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/fleet/part6/w7/adjustments.csv). The CSV lists one original member position and the shared offset per site.

**Updated evidence.** 408 native PNGs verified, 190 advisory FAILs. At this stage the 24 calibration and 17 streetlife paths held iter4 frames. The prior versions remain in `iter2/`. The calibration mean remains 4.17. The 21 failed or provisional first-pass road views remain in `iter3/`. The road comparisons follow the building comparisons in `tools/qa/v023/w7.html`. The [comparison CSV](https://github.com/NamanSoni78/Jaipur-Wednesday/blob/plan6/w7/research/qa/part6-w7/corridors.csv) gives per-camera measurements.

| Additional or updated phase | Day mean (n) | Golden mean (n) | Night mean (n) |
|---|---|---|---|
| iter2 including pre-fix roads | 4.05 (62) | 4.05 (62) | 4.04 (52) |
| iter3 | 3.29 (7) | 3.29 (7) | 3.14 (7) |
| iter4 | 4.38 (13) | 4.29 (24) | 4.08 (25) |

| High, cold, fixed RD 800 | Pairs | Median draws | Median triangles | Median ms | Geometry over +5% |
|---|---|---|---|---|---|
| Road cameras | 21 | 74 → 74 | 788352 → 788352 | 1790 → 2292 | 0 |
| Calibration and streetlife | 41 | 72 → 72 | 715648 → 712410 | 1891 → 2268 | 11 |

**Performance remains open.** Hawa Mahal, Jal Mahal and Statue Circle account for the 11 exceptions. The replay uses a different shot order from the original full grid. Its cold HUD samples cannot isolate the cause. Software timings increased. No claim of meeting the potato budget. The baseline gates and earlier failures remain recorded below.

```text
npx tsc --noEmit   (exit 0, no diagnostics)
npm run build
✓ Compiled successfully in 3.4s
  Finished TypeScript in 10.4s ...
✓ Generating static pages using 1 worker (5/5) in 593ms
node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ pass 15
ℹ fail 0
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 27
ℹ pass 27
ℹ fail 0
node --experimental-strip-types tools/qa/v023/map-audit.mjs /tmp/adjustments.csv
CORRIDORS=1 MODE=iter4 node tools/qa/v023/capture.mjs
[v023-capture] DONE captured=21 skipped=0 errors=0
W7=1 REPLAY='/(calibration|streetlife)/' MODE=iter4 node tools/qa/v023/capture.mjs
[v023-capture] DONE captured=41 skipped=0 errors=0
python3 tools/qa/v023/w7.py
408 verified native PNGs, 24 calibration, 190 FAIL
```

Use separate fresh OUT directories for the two runs with BASE set to the production server. Both used MESA=1, WAIT=420, LP_NUM_THREADS=2 and LIBGL_ALWAYS_SOFTWARE=1.

## Earlier W7 audit at dedc7bcb

The following figures and gate logs describe the original 304-frame run. Historical comparisons in `pairs.csv` use the archived images.

## Findings by front

- **A · Partial.** Kept the near receiver and added one cached 512² R8 district texture covering 256 m. Far sunlight receives 78% of the dual-cascade key, up from 54%, with narrower filtering. Mineral wall feet darken over 0.62 m. The effect is clearest at the palace and market. Some thin posts and the open hillside still lack convincing contact. The edge measurements below do not establish twelve unambiguous visual wins.
- **B · Partial.** Blended two offset texture scales on mineral walls, widened the derivative normal response, varied mineral value, changed window warmth and varied upper courses with the instance transform. The existing directional BRDF supplies sun and shade. Hawa Mahal uses a separate GLB, so its bays have panel-local occlusion, varied red sandstone, selective screen light and a courtyard foot. The existing roof topology limits silhouette changes. Long blank walls on Tonk Road and repeating Ramganj blocks remain obvious. I would not certify eight clear repetition fixes.
- **C · Working with limits.** Pedestrian-only paths use streamed transforms and explicit tread heights. The fort has a raised Kota landing beside its ramp. This pass does not traverse arbitrary sloping meshes. Some walkers pause and others turn within one tread. No kites added. Cattle retain the road-margin logic. Tier limits remain 12/24/48. Empty routes allocate no figure batch. In my visual count all eight W6 road views and all nine visitor views show five or more people on the relevant surfaces. Frustum counts include occluded people and are shown separately.
- **D · Partial.** The existing reflection and lamp irradiance systems now use a steeper Fresnel curve, footprint-filtered golden glints, a concentrated lamp core and occlusion opposite a projected post arm. The golden lake remains quite smooth away from the solar path. See the Jal Mahal golden wide and the Ramganj lane-cross and lane-east night pairs. The night effect varies with lamp type and angle.
- **E · Repaired.** Inspected the 24 native calibration compositions. The two previously obstructed views now include the surrounding ground and building corner. Tonk Road still has sparse side elevations. The tests passed. Geometry and timing exceptions below remain open.

## Camera log

All tuples are x, z, height above terrain in metres, heading and pitch in degrees. The ledger stores absolute world y. The new cameras are identical on the two builds. The failed Nahargarh trial is excluded from paired statistics.

| Camera | W6 | W7 |
|---|---|---|
| Ramganj shop_ne | 2243,1442.2,1.6,45,−18 | 2239,1447,2,42,−9 |
| Nahargarh shop_palace | −317,547,2.3,322,−6 | Trial −334,541,2.4,67,−6 still cropped the wall. Final palace_landing −342,546,3.2,62,−3 |
| Hawa Mahal wide | 1396,1476,7,269,5 | 1416,1484,8,261,2 |
| Ramganj wide | 2228,1484,7.5,0,−6 | 2228,1512,9,0,−6 |
| Statue Circle wide | 18,3923,7,90,−4 | 4,3923,8,90,−6 |
| Nahargarh wide | −346,554,7,52,−6 | −366,558,10,64,−7 |

Other calibration poses are unchanged. The four wide setbacks put the principal screen, junction, circle and palace at approximately 49, 56, 49 and 49 m. The three new visitor views use the coordinates in `tools/qa/v023/poses.mjs`.

## Evidence and iteration

The initial browser smoke test exposed a GLSL declaration-order error. Fixed in 353fb61a before accepting any W7 frames. The first Nahargarh repair had 51.3% dark pixels in daylight. Its three FAIL rows are retained. Moving onto the landing reduced that figure to 12.1% in the reference build. The plaza route follows the annulus between the coping and bollards. Texture variation and stronger shadows did not resolve all repeated facades. Verdict FAIL includes unsuccessful reference views and gate misses even when the image itself is usable. Scores describe appearance only.

304 native PNGs in `tools/qa/ledger-v023/w7.jsonl`, 132 FAIL, 146 matched pairs. Calibration advisory mean 4.17, establishing 4.17.

| Run | Slot | Rows | FAIL | Mean /10 |
|---|---|---|---|---|
| baseline_v0235 | day | 53 | 28 | 3.38 |
| baseline_v0235 | golden | 53 | 28 | 3.38 |
| baseline_v0235 | night | 43 | 22 | 3.44 |
| iter2 | day | 55 | 14 | 4.18 |
| iter2 | golden | 55 | 21 | 4.18 |
| iter2 | night | 45 | 19 | 4.2 |

## Fixed RD 800 performance

All shots use PR 1, 1280×800, seed 0x4a575022, life time 12 s and Chromium 156 via ANGLE / Mesa llvmpipe on two CPU cores. Cold rows use one tick per camera. Warm rows use two untimed ticks then two timed ticks. The cold reference overlapped other QA and builds. Cold times include camera changes, PMREM and shadow updates. Do not infer a speedup from them. Geometry counts are the latest engine HUD sample. Software timings are sensitive to system load, which included evidence processing during parts of both runs. Warm probeRenders counts planar renders over both timed ticks. Medians below use matched rows, with per-pair percentages computed before aggregation. All raw values and pixel deltas are in `research/qa/part6-w7/pairs.csv`.

| Run | Tier | n | Draws | Triangles | ms | Median Δ ms | Geometry >5% | Time outside ±10% |
|---|---|---|---|---|---|---|---|---|
| Cold | high | 90 | 72.0 → 77.5 | 717847.0 → 792622.0 | 2701.5 → 1490.5 | -42.2% | 26 | 88 |
| Cold | potato | 12 | 39.0 → 42.0 | 245870.0 → 264292.0 | 3165.5 → 1713.0 | -37.5% | 2 | 10 |
| Warm | high | 36 | 75.0 → 75.0 | 789597.0 → 786108.0 | 1817.5 → 1651.0 | -7.1% | 10 | 27 |
| Warm | potato | 8 | 31.5 → 31.5 | 244189.0 → 243683.0 | 982.0 → 902.0 | -6.5% | 0 | 5 |

**Gate 8 remains open.** 28/102 cold pairs exceed 5% in draws or triangles. The follow-up covers 44 pairs. 10 exceed the geometry limit after warmup. Water reflections can add another scene render. Streaming and shadow refresh can also change totals. The measurements below retain outliers even when one pass may explain them.

| Warm pair | Draws | Tris | ms | Probe passes |
|---|---|---|---|---|
| hawa_mahal__establishing__potato__day | 32 → 32 | 131410 → 131410 | 957 → 1168 | 0 → 0 |
| hawa_mahal__establishing__potato__golden | 34 → 34 | 134772 → 134772 | 1248 → 879 | 0 → 0 |
| jal_mahal__contact_wall__high__day | 64 → 64 | 192744 → 199724 | 914 → 1058 | 0 → 0 |
| jal_mahal__contact_wall__high__golden | 66 → 66 | 196106 → 203086 | 1467 → 938 | 0 → 0 |
| jal_mahal__contact_wall__high__night | 122 → 73 | 754912 → 327530 | 1551 → 1487 | 2 → 1 |
| jal_mahal__establishing__high__day | 65 → 66 | 463959 → 464103 | 2335 → 1593 | 1 → 0 |
| jal_mahal__establishing__high__golden | 73 → 74 | 481228 → 481372 | 2013 → 1572 | 0 → 0 |
| jal_mahal__establishing__high__night | 75 → 76 | 791522 → 791666 | 1842 → 1394 | 1 → 0 |
| jal_mahal__ghat_walk__high__day | 111 → 68 | 892582 → 463977 | 1647 → 1788 | 1 → 1 |
| jal_mahal__ghat_walk__high__golden | 73 → 74 | 477378 → 478746 | 1897 → 1519 | 0 → 0 |
| jal_mahal__ghat_walk__high__night | 75 → 78 | 787672 → 851310 | 2154 → 1446 | 0 → 0 |
| jal_mahal__promenade__high__day | 72 → 132 | 696850 → 1563698 | 1500 → 1896 | 1 → 1 |
| jal_mahal__promenade__high__golden | 74 → 74 | 700212 → 1010506 | 2324 → 1675 | 0 → 1 |
| jal_mahal__promenade__high__night | 137 → 85 | 2080464 → 1236396 | 1773 → 2467 | 1 → 1 |
| jal_mahal__water_glint__high__day | 67 → 68 | 369168 → 370536 | 2451 → 1355 | 0 → 1 |
| jal_mahal__water_glint__high__golden | 69 → 70 | 372530 → 684974 | 1601 → 1437 | 0 → 1 |
| jal_mahal__water_glint__high__night | 71 → 161 | 683606 → 1823912 | 1889 → 2025 | 0 → 2 |
| ramganj__diagonal_plaza__high__day | 77 → 77 | 850456 → 850456 | 1793 → 2026 | 0 → 0 |
| ramganj__diagonal_plaza__high__golden | 108 → 84 | 2350342 → 1136644 | 1893 → 2161 | 0 → 0 |
| ramganj__diagonal_plaza__high__night | 86 → 90 | 1136644 → 1825968 | 1788 → 2248 | 0 → 0 |
| ramganj__establishing__high__day | 78 → 78 | 844986 → 844986 | 1524 → 2279 | 0 → 0 |
| ramganj__establishing__high__golden | 86 → 82 | 1620986 → 850848 | 1922 → 1771 | 0 → 0 |
| ramganj__establishing__high__night | 88 → 89 | 1620986 → 2075218 | 2711 → 2263 | 0 → 0 |
| ramganj__establishing__potato__day | 48 → 48 | 556134 → 556134 | 1585 → 1351 | 0 → 0 |
| ramganj__establishing__potato__golden | 50 → 50 | 559496 → 559496 | 912 → 912 | 0 → 0 |
| ramganj__lane_cross__high__day | 75 → 72 | 1487036 → 718148 | 1925 → 1560 | 0 → 0 |
| ramganj__lane_cross__high__golden | 78 → 77 | 1491648 → 1861754 | 2658 → 2143 | 0 → 0 |
| ramganj__lane_cross__high__night | 79 → 87 | 1861754 → 1923008 | 2332 → 2318 | 0 → 0 |
| ramganj__lane_east__high__day | 77 → 74 | 1483798 → 714910 | 1967 → 1519 | 0 → 0 |
| ramganj__lane_east__high__golden | 80 → 79 | 1488410 → 1874534 | 1778 → 2094 | 0 → 0 |
| ramganj__lane_east__high__night | 81 → 81 | 1874534 → 1874534 | 2179 → 2039 | 0 → 0 |
| ramganj__shop_ne__high__day | 79 → 79 | 1029092 → 780550 | 1503 → 1627 | 0 → 0 |
| ramganj__shop_ne__high__golden | 84 → 83 | 1036204 → 1034954 | 1531 → 1718 | 0 → 0 |
| ramganj__shop_ne__high__night | 86 → 89 | 1701674 → 1723776 | 1940 → 2200 | 0 → 0 |
| statue_circle__establishing__potato__day | 27 → 26 | 243014 → 239438 | 961 → 1032 | 0 → 0 |
| statue_circle__establishing__potato__golden | 29 → 29 | 246376 → 246376 | 1003 → 892 | 0 → 0 |
| tonk_road__contact_pier__high__day | 51 → 50 | 560726 → 559476 | 1230 → 1104 | 0 → 0 |
| tonk_road__contact_pier__high__golden | 56 → 52 | 564308 → 562838 | 1713 → 1227 | 0 → 0 |
| tonk_road__contact_pier__high__night | 58 → 54 | 564308 → 562838 | 1886 → 1460 | 0 → 0 |
| tonk_road__establishing__high__day | 59 → 59 | 549100 → 549100 | 1402 → 1265 | 0 → 0 |
| tonk_road__establishing__high__golden | 61 → 61 | 552462 → 552462 | 1594 → 1701 | 0 → 0 |
| tonk_road__establishing__high__night | 63 → 63 | 552462 → 552462 | 1392 → 1536 | 0 → 0 |
| tonk_road__establishing__potato__day | 29 → 29 | 242002 → 242002 | 704 → 691 | 0 → 0 |
| tonk_road__establishing__potato__golden | 31 → 31 | 245364 → 245364 | 1136 → 726 | 0 → 0 |

## Distance checks

Mean absolute vertical luminance difference over x 256–1023 and y 304–639, in 8-bit levels. The central band includes other edges. A positive delta alone cannot establish contact. Each stem below selects the same file in baseline_v0235 and calibration or iter2. The CSV includes both full paths.

| Establishing pair | Before | After | Δ | Dark % before → after |
|---|---|---|---|---|
| hawa_mahal__establishing__high__day | 8.8855 | 9.6929 | 0.8074 | 0.3 → 0.3 |
| hawa_mahal__establishing__high__golden | 6.3873 | 6.5177 | 0.1304 | 6 → 6.3 |
| hawa_mahal__establishing__potato__day | 8.7001 | 8.9493 | 0.2492 | 0.3 → 0.3 |
| hawa_mahal__establishing__potato__golden | 7.9001 | 8.2015 | 0.3014 | 0.2 → 0.3 |
| nahargarh__establishing__high__day | 6.5038 | 6.72 | 0.2162 | 4.3 → 4.4 |
| nahargarh__establishing__high__golden | 5.2715 | 5.4338 | 0.1623 | 0.9 → 1.1 |
| nahargarh__establishing__potato__day | 6.9337 | 7.0982 | 0.1645 | 3 → 3.1 |
| nahargarh__establishing__potato__golden | 6.2318 | 6.3296 | 0.0978 | 2.6 → 2.6 |
| ramganj__establishing__high__day | 10.8839 | 11.1341 | 0.2502 | 1.1 → 1.1 |
| ramganj__establishing__high__golden | 7.267 | 7.0496 | -0.2174 | 9.4 → 11.6 |
| ramganj__establishing__potato__day | 11.4947 | 11.6325 | 0.1378 | 3.3 → 3.4 |
| ramganj__establishing__potato__golden | 9.6759 | 9.7475 | 0.0716 | 1.5 → 1.8 |
| statue_circle__establishing__high__day | 11.9322 | 11.9473 | 0.0151 | 0.4 → 0.8 |
| statue_circle__establishing__high__golden | 8.3333 | 8.217 | -0.1163 | 2.9 → 2.9 |
| statue_circle__establishing__potato__day | 13.291 | 13.1591 | -0.1319 | 0.3 → 0.4 |
| statue_circle__establishing__potato__golden | 11.0365 | 10.8669 | -0.1696 | 0.3 → 0.4 |

I also measured narrower crops at the wall and plinth bases, using the coordinates in `bases.csv`. Contrast increased in 8 of 16 crops. It rose in all four Hawa Mahal crops and fell in all four Statue Circle crops. New walkers occlude parts of the plinth. These are mixed results.

| Local crop | Before | After | Δ |
|---|---|---|---|
| hawa_mahal__establishing__high__day | 10.2876 | 11.2914 | 1.0038 |
| hawa_mahal__establishing__high__golden | 6.668 | 7.1319 | 0.4639 |
| hawa_mahal__establishing__potato__day | 10.6053 | 10.8095 | 0.2042 |
| hawa_mahal__establishing__potato__golden | 9.6137 | 9.7668 | 0.1531 |
| nahargarh__establishing__high__day | 5.3729 | 4.9481 | -0.4248 |
| nahargarh__establishing__high__golden | 5.639 | 6.0123 | 0.3733 |
| nahargarh__establishing__potato__day | 6.5873 | 6.0581 | -0.5292 |
| nahargarh__establishing__potato__golden | 5.7572 | 5.2172 | -0.54 |
| ramganj__establishing__high__day | 6.3564 | 6.5164 | 0.16 |
| ramganj__establishing__high__golden | 4.8158 | 4.6745 | -0.1413 |
| ramganj__establishing__potato__day | 8.8454 | 9.8037 | 0.9583 |
| ramganj__establishing__potato__golden | 6.7397 | 7.1871 | 0.4474 |
| statue_circle__establishing__high__day | 22.3737 | 17.9874 | -4.3863 |
| statue_circle__establishing__high__golden | 17.7833 | 12.7614 | -5.0219 |
| statue_circle__establishing__potato__day | 21.5291 | 18.9344 | -2.5947 |
| statue_circle__establishing__potato__golden | 18.2614 | 15.1988 | -3.0626 |

Facade comparisons include Hawa Mahal establishing and badi_chaupar, Ramganj establishing and Nahargarh establishing, each on high in day and golden light. For all pairs serve the checkout root over HTTP and open `tools/qa/v023/w7.html`.

## Street life and spawn counts

Per-camera totals before frustum culling. The last two columns count figures submitted after distance, overlap and frustum filtering.

| Location / pose / slot | Walk | Cycle | Auto | Cow | In view | On decks |
|---|---|---|---|---|---|---|
| hawa_mahal__lane_north__high__night | 45 | 2 | 0 | 1 | 16 | 0 |
| hawa_mahal__lane_south__high__day | 45 | 3 | 0 | 0 | 27 | 0 |
| hawa_mahal__lane_south__high__golden | 45 | 3 | 0 | 0 | 27 | 0 |
| hawa_mahal__lane_south__high__night | 45 | 3 | 0 | 0 | 27 | 0 |
| jal_mahal__visitors__high__day | 48 | 0 | 0 | 0 | 25 | 22 |
| jal_mahal__visitors__high__golden | 48 | 0 | 0 | 0 | 25 | 22 |
| jal_mahal__visitors__high__night | 48 | 0 | 0 | 0 | 25 | 22 |
| nahargarh__visitors__high__day | 46 | 1 | 0 | 1 | 36 | 10 |
| nahargarh__visitors__high__golden | 46 | 1 | 0 | 1 | 36 | 10 |
| nahargarh__visitors__high__night | 46 | 1 | 0 | 1 | 36 | 10 |
| ramganj__lane_cross__high__day | 46 | 1 | 1 | 0 | 13 | 0 |
| ramganj__lane_cross__high__night | 46 | 1 | 1 | 0 | 13 | 0 |
| ramganj__lane_east__high__day | 46 | 1 | 0 | 1 | 13 | 0 |
| ramganj__lane_east__high__golden | 46 | 1 | 0 | 1 | 13 | 0 |
| statue_circle__visitors__high__day | 45 | 0 | 0 | 3 | 16 | 13 |
| statue_circle__visitors__high__golden | 45 | 0 | 0 | 3 | 16 | 13 |
| statue_circle__visitors__high__night | 45 | 0 | 0 | 3 | 16 | 13 |

## Calibration paths

~~~text
research/qa/part6-w7/calibration/hawa_mahal__establishing__high__golden.png
research/qa/part6-w7/calibration/hawa_mahal__establishing__high__night.png
research/qa/part6-w7/calibration/hawa_mahal__shop_screen__high__golden.png
research/qa/part6-w7/calibration/hawa_mahal__shop_screen__high__night.png
research/qa/part6-w7/calibration/jal_mahal__contact_wall__high__golden.png
research/qa/part6-w7/calibration/jal_mahal__contact_wall__high__night.png
research/qa/part6-w7/calibration/jal_mahal__establishing__high__golden.png
research/qa/part6-w7/calibration/jal_mahal__establishing__high__night.png
research/qa/part6-w7/calibration/nahargarh__establishing__high__golden.png
research/qa/part6-w7/calibration/nahargarh__establishing__high__night.png
research/qa/part6-w7/calibration/nahargarh__palace_landing__high__golden.png
research/qa/part6-w7/calibration/nahargarh__palace_landing__high__night.png
research/qa/part6-w7/calibration/ramganj__establishing__high__golden.png
research/qa/part6-w7/calibration/ramganj__establishing__high__night.png
research/qa/part6-w7/calibration/ramganj__shop_ne__high__golden.png
research/qa/part6-w7/calibration/ramganj__shop_ne__high__night.png
research/qa/part6-w7/calibration/statue_circle__contact_plinth__high__golden.png
research/qa/part6-w7/calibration/statue_circle__contact_plinth__high__night.png
research/qa/part6-w7/calibration/statue_circle__establishing__high__golden.png
research/qa/part6-w7/calibration/statue_circle__establishing__high__night.png
research/qa/part6-w7/calibration/tonk_road__contact_pier__high__golden.png
research/qa/part6-w7/calibration/tonk_road__contact_pier__high__night.png
research/qa/part6-w7/calibration/tonk_road__establishing__high__golden.png
research/qa/part6-w7/calibration/tonk_road__establishing__high__night.png
~~~

## Street-life proof paths

~~~text
research/qa/part6-w7/streetlife/hawa_mahal__lane_north__high__night.png
research/qa/part6-w7/streetlife/hawa_mahal__lane_south__high__day.png
research/qa/part6-w7/streetlife/hawa_mahal__lane_south__high__golden.png
research/qa/part6-w7/streetlife/hawa_mahal__lane_south__high__night.png
research/qa/part6-w7/streetlife/jal_mahal__visitors__high__day.png
research/qa/part6-w7/streetlife/jal_mahal__visitors__high__golden.png
research/qa/part6-w7/streetlife/jal_mahal__visitors__high__night.png
research/qa/part6-w7/streetlife/nahargarh__visitors__high__day.png
research/qa/part6-w7/streetlife/nahargarh__visitors__high__golden.png
research/qa/part6-w7/streetlife/nahargarh__visitors__high__night.png
research/qa/part6-w7/streetlife/ramganj__lane_cross__high__day.png
research/qa/part6-w7/streetlife/ramganj__lane_cross__high__night.png
research/qa/part6-w7/streetlife/ramganj__lane_east__high__day.png
research/qa/part6-w7/streetlife/ramganj__lane_east__high__golden.png
research/qa/part6-w7/streetlife/statue_circle__visitors__high__day.png
research/qa/part6-w7/streetlife/statue_circle__visitors__high__golden.png
research/qa/part6-w7/streetlife/statue_circle__visitors__high__night.png
~~~

## Gate output excerpts

~~~text
$ npx tsc --noEmit
(no diagnostics, exit 0)
$ npm run build
✓ Running next.config.ts took 353ms
✓ Compiled successfully in 12.1s
✓ Generating static pages using 1 worker (5/5) in 719ms
$ node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ suites 0
ℹ pass 15
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 5402.268709
$ node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 20
ℹ suites 0
ℹ pass 20
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 3724.776402
$ python3 tools/part2/qa_zones.py --all
zone z_vibes — Jaipur Ambient Vibes, Shorelines & Wildlife Overlay
       E  G0: rect must be [x0, y0, x1, y1] numbers (from part2-zones.json)
       E  G0: replaces.buildings must be true — this is the remake (spec §3)
       E  G0: chunks must be a non-empty list of "cX_Y" ids
31 zone(s), 557498 placements — FAIL (3 error(s)), 4153 warning(s)
$ python3 tools/objects/qa_objects.py
6598 recipes — PASS (0 errors), 2 warning(s)
$ npm run zones:index
[build_zones_index] wrote public/world/part2/zones.json (31 zone(s), 400 chunk(s))
$ npm run objects:index
object index -> public/assets/objects/index.json
$ diff ../index/public/assets/objects/index.json public/assets/objects/index.json
3c3
<   "generatedAt": "2026-12-21T09:23:04+00:00",
---
>   "generatedAt": "2026-12-20T08:56:23+00:00",
[v023-capture] DONE captured=102 skipped=0 errors=0
[v023-capture] DONE captured=3 skipped=0 errors=0
[v023-capture] DONE captured=111 skipped=0 errors=0
[v023-capture] DONE captured=36 skipped=0 errors=0
[v023-capture] DONE captured=36 skipped=0 errors=0
[v023-capture] DONE captured=8 skipped=0 errors=0
[v023-capture] DONE captured=8 skipped=0 errors=0
$ python3 tools/qa/v023/w7.py
304 verified native PNGs, 24 calibration, 132 FAIL
~~~

BUG-0072 remains documented. Only z_vibes failed, 30/31 zones passed. Its additive overlay still fails the replacement manifest schema. Both index scripts ran on an isolated copy. zones.json was byte-identical and only the object timestamp changed. No Rust or WASM changes.


## Reproduction

Install Playwright Core outside the project and expose it via NODE_PATH. Start production servers for fa902ff7 and the branch. Use the W7 harness from the branch for both. Set BASE to the relevant server, choose a fresh OUT per run and start Xvfb if needed.

~~~sh
export MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420
export SLOT='day|golden|night'
W7=first MODE=baseline_v0235 node tools/qa/v023/capture.mjs
W7=1 MODE=baseline_v0235 LOC=nahargarh PRESET=high SHOT='^shop_palace$' node tools/qa/v023/capture.mjs
W7=withLife MODE=iter2 node tools/qa/v023/capture.mjs
python3 tools/qa/v023/w7.py
~~~

Use the same reference OUT for the first two commands, then switch BASE and OUT. For selective ledger replay set `W7=1`, `REPLAY='/calibration/'` or `REPLAY='/streetlife/'` and a fresh OUT. The final command checks the committed PNGs against the W7 ledger. For the warm follow-up use W7=1 BENCH=1 TICKS=2, both builds separately. High uses `LOC='jal_mahal|ramganj|tonk_road'` and `SHOT='establishing|ghat_walk|promenade|contact_wall|water_glint|lane_cross|lane_east|diagonal_plaza|shop_ne|contact_pier'`. Potato uses `LOC='ramganj|statue_circle|tonk_road|hawa_mahal'`, `SLOT='day|golden'` and `SHOT=establishing`. Structural reproduction is for independent review. Moving sky, reflection timing and driver differences can change individual pixels.
