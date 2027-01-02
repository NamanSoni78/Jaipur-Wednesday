# Jaipur streets, buildings and interiors

This extends the [earlier clearance survey](map-seams.md) at `488cb5dc`. All 400 source tiles were inspected programmatically. The latest engine commit is `fa7b0b8d`. The world files and asset recipes are unchanged. This pass does not change characters or ambient behaviour.

## Where the missing pavement went

The [tile inventory](city-check.json) covers 19,670 source ways. Of those, 19,072 met the width, class and name filters, totalling 1,024,942.35 m. It tests the intersection of the centreline with the union of the road footprints, including joints. Parallel source records can overlap. Some source ways are pedestrian paths. The survey does not establish edge coverage, collision safety or visual quality.

| Measure | Result |
|---|---:|
| Gap length before the final infill step | 136,591.6 m |
| Gap length after that step | 8,852.7 m |
| Coverage after infill | 99.14% |
| Open intervals | 1,091 across 221 tiles |
| First diagnostic flag | 577 lot, 191 feature, 145 grade, 4 water, 174 review |

The before figure includes width and divider processing and isolates the infill step. The [paving audit](pavement.json) checked 99,450 slabs, changed 481 widths and fitted 18,764 sections across 295 receiving tiles. The fitter splits a rejected run around obstacles, checks dry ground inside concave shore bounds and tries a narrow offset while retaining the source centre. It rejects disconnected fragments and checks the rounded result again. It also replaces 8,504 interfering paving pieces, 809 tar patches, 31 kerbs and 192 asphalt overlays. These counts can overlap the pedestrian pass below.

The [divider survey](dividers.json) replaces 2,030 panels with 14.48 km of shared pavement and 12.90 km of raised medians. It covers paired roads and 5.64 km recorded as single axes. The earlier Waterworks work follows five continuous alignments, seats overhead signs and replaces disconnected paint. Sign text is illustrative. The [verge pass](verges.json) clears 1,250 of 1,407 eligible obstructions. The remaining 157 include 69 carts and 46 lamps. Previously authored traffic and walkers can still follow obsolete widths.

The terrain shader carries aggregate, wheel polish and lane markings across panel seams. Smoother normals reduce triangular highlights. The pavement survey alone missed rows of floating or separated five-metre footpath slabs. The first sidewalk pass stopped at street ID changes. The next still missed pads trimmed to 85% near junctions. The final walk survey joins 3,334 supported stations with 2,513 links totalling 22,567 m between stations. It includes 220 park and lake pads and 162 flush palace walkway stations. Eighteen long joins require named streets, agreement within 38 cm and grade samples at most four metres apart. Signed path distance uses the green channel outside road and lane records. No additional street draws are needed for this shader. Walk lengths are separate from asphalt coverage. Of 4,366 candidates, 1,032 remain unmatched.

### What the longest intervals showed

Each residual gap now has a reproducible camera. Use the tile key and zero-based row index in the tile inventory. The index can change between surveys. RECHECK retains the two historical viewpoints even after the gap inventory changes.

```sh
W7=1 CORRIDORS=1 INTERVALS=1 LOC='^check_c14_5_5$' SHOT='^interval$' SLOT='^day$' PRESET=high BENCH=1 TICKS=2 node tools/qa/v023/capture.mjs
W7=1 CORRIDORS=1 RECHECK=1 LOC='^(check_c12_13_10|check_c2_14_3|hill_access)$' SHOT='^(interval|climb|descent)$' SLOT='^day$' PRESET=high BENCH=1 TICKS=2 node tools/qa/v023/capture.mjs
```

Four inspection cameras from the earlier survey found a railway yard at c3_11, pedestrian paving at c14_5, interrupted palace walks at c12_13 and a street marked directly on grass at c2_14. I retained the tracks and the lakeside pedestrian classification. The connected red-oxide walk at the palace remains in the asphalt gap count. The access graph now follows an already anchored narrow source through interior vertices. It still rejects a break with no paved connection.

The c2_14 street ran along a bank with a 39.76% cross slope. Painting asphalt directly onto it would have left an impractical camber. [Eleven surveyed sections in six tiles](../../../src/engine/roadBenches.json) now have a cut and filled roadbed in the near ring. The first attempt left the van overhanging the bank. The second seats freestanding props on the fitted verge and preserves nearby foundations. The final survey admits a shorter end ramp and checks the house edge. The road mask continues in distant rings. The terrain refinement and corresponding prop elevations use the near ring only, so transitions still warrant inspection.

The [access test](../../../tools/qa/v023/access-grade.test.mjs) checks 1,603 points on the actual fitted mesh. The largest measured slope across a 3 m span dropped from 39.76% to 1.28%. The camera sampler agrees within 1 mm. There were no flipped or zero-area triangles, footprint losses or tile edge displacements beyond tolerance. This is a terrain and camera check. No vehicle controller or dynamic character simulation was changed.

## Houses and shops

- The [site survey](overlap.json) covers 88,212 sites. Compared with the previous clearance pass, source-road conflicts dropped from 1,214 to 642 and kiosk conflicts from 25 to 11. There are still 36 building overlaps, including 27 deep cases. None cross a tile boundary in this test. These checks use the original road footprints and precede the new infill.
- The [shell survey](house-shells.json) fitted 13,115 of 18,388 selected wall assemblies across 66 tiles. It rebuilt 73,441 panels, seated 4,095 roof fixtures and identified 10,828 potential doors. It kept 5,273 source assemblies as they were, including 1,967 with inadequate space, 548 on slopes, 373 with unsuitable polygons, 90 roof failures and 2,295 unsupported cases.
- The separate [entry survey](street-entries.json) turned 1,261 fronts toward streets. Of 13,837 eligible panels, 13,086 had a clear straight approach in that test. These samples and the shell candidates overlap. They cannot be added to count houses. The available room families are salon, bedroom and study. They reuse furnishings with twelve finish palettes.
- The arch mesh now follows the concave opening. The first threshold pass left drops up to 588 mm. The revised bank cut and retaining faces brought the largest sampled drop under 170 mm and reduced ground penetrations from 207 to zero in 12,540 stair samples. Six Waterworks shop kits have steps, framed displays, layered glazing and upper rooms. The displays are visual.
- At Johari an initial column crossed the door, then its replacement missed the canopy. After the posts were reseated there was still a second painted shutter behind the real door. The finish now checks for an existing door leaf.

### Interior checks

G enters or leaves a supported doorway. E slides the connecting door, K crosses directly, WASD walks, R sits or stands, L switches lighting and T switches task lighting where available. In the kitchen B operates the cupboard, C controls the tap and U moves to the sink. In the main room B controls shutters and C controls curtains.

Twenty captures checked outside, inside, seated, standing and returned views at c13_15/176, c19_15/52, c19_2/1 and c18_3/173. The nearby room was prepared with zero room frames drawn outside. The kitchen was still unbuilt on entry. The 17-shot night visit at c10_10/75 drew one static room batch in the kitchen, two in the open passage and one after latching the door. A shutter, sink, breakfast seat and return were exercised. No page errors occurred. Door eligibility does not guarantee that every house is reachable or has a unique floor plan.

## Fixed comparisons

All runs used the committed capture harness at 1280 × 800, PR 1, RD 800, two warm-up ticks and zero page errors. High day used two measured ticks. The first twelve comparisons use `488cb5dc` as the earlier engine, with the updated series indicated. The Man Sagar comparison isolates the stone shader after `50260a58`. The optional camera groups use CORRIDORS, PATCHES, FRONTAGES, CARRIAGEWAYS and PROMENADES. Only the native frames linked below are added to the ledger in this comparison batch. Other timings are diagnostic. Software rendering ran alongside audits and sometimes compilation.
<!-- results -->
| Location and view | Series | Draws | Triangles | Software ms per frame |
|---|---|---:|---:|---:|
| gap_civil / approach | pre90 → iter94 | 62 → 62 | 390,074 → 345,698 | 723 → 2,679 |
| gap_fort / bridge | pre90 → iter94 | 61 → 61 | 78,324 → 77,990 | 1,314 → 1,806 |
| gap_north / ribbon | pre90 → iter94 | 72 → 71 | 630,030 → 590,385 | 704 → 2,763 |
| gap_ridge / curve | pre90 → iter94 | 55 → 54 | 147,192 → 140,246 | 1,021 → 987 |
| gap_ridge / highway | pre90 → iter94 | 56 → 54 | 146,408 → 140,618 | 1,006 → 1,049 |
| jamwa_east / curve | pre90 → iter98 | 50 → 50 | 159,044 → 128,978 | 594 → 1,110 |
| jamwa_east / cutting | pre90 → iter98 | 43 → 44 | 101,296 → 86,270 | 531 → 1,012 |
| jamwa_lots / shops | pre90 → iter98 | 47 → 46 | 191,902 → 119,524 | 800 → 787 |
| jamwa_pass / driver | pre90 → iter98 | 79 → 76 | 131,418 → 134,688 | 538 → 999 |
| johari_shop / north | pre90 → iter94 | 85 → 68 | 869,566 → 393,408 | 944 → 1,790 |
| old_city_market / along | pre90 → iter94 | 66 → 61 | 592,848 → 361,418 | 1,890 → 1,137 |
| old_city_market / ribbon | pre90 → iter94 | 60 → 60 | 582,758 → 539,096 | 1,677 → 1,272 |
| man_sagar_east / loop | pre95 → iter95 | 47 → 47 | 155,761 → 154,513 | 2,780 → 1,955 |
| man_sagar_east / walk | pre95 → iter95 | 62 → 62 | 190,679 → 188,399 | 1,862 → 1,189 |
| man_sagar_south / line | pre95 → iter95 | 37 → 37 | 96,151 → 95,023 | 1,739 → 1,225 |
| man_sagar_south / walk | pre95 → iter95 | 69 → 69 | 222,469 → 221,101 | 2,714 → 2,591 |
| check_c12_13_10 / interval | review98 → review100 | 39 → 39 | 132,546 → 131,922 | 1,456 → 564 |
| check_c2_14_3 / interval | before101 → iter104 | 37 → 37 | 66,514 → 69,007 | 668 → 990 |
| hill_access / climb | before101 → iter104 | 64 → 64 | 316,600 → 319,093 | 686 → 1,717 |
| hill_access / descent | before101 → iter104 | 89 → 89 | 310,522 → 313,015 | 954 → 1,253 |

The largest draw increase in the high comparisons was one call at Jamwa. The largest triangle increase was 3.75% on the hillside. In the isolated Johari visibility toggle the same camera went from 82 draws and 810,836 triangles to 68 draws and 393,264 triangles. The depth test uses opaque walls and excludes the separate caster and reflection passes. This is not a frame rate claim.

### Potato and hill repeats

Potato golden used six ticks for the first three rows and nine in reverse build order for the next three. The repeats used the earlier Waterworks baseline and the two sidewalk iterations before the hillside cut. The hill series uses eight ticks per measurement on high day and potato golden. Samples A and B then repeat potato golden for sixteen ticks in both build orders without concurrent builds or audits.

| Location and view | Series | Draws | Triangles | Software ms per frame |
|---|---|---:|---:|---:|
| gap_north / ribbon | potatoBefore → potatoAfter | 45 → 45 | 341,659 → 326,866 | 357 → 384 |
| jamwa_east / cutting | potatoBefore → potatoAfter | 22 → 23 | 83,003 → 74,871 | 317 → 551 |
| johari_shop / north | potatoBefore → potatoAfter | 53 → 39 | 596,217 → 224,929 | 629 → 779 |
| gap_north / ribbon | rerun90 → rerun97 | 45 → 45 | 341,659 → 326,866 | 394 → 384 |
| jamwa_east / cutting | rerun90 → rerun97 | 22 → 23 | 83,003 → 74,667 | 326 → 313 |
| johari_shop / north | rerun90 → rerun97 | 53 → 39 | 596,217 → 224,929 | 498 → 341 |
| hill_access / climb | repeat100 → repeat104 | 64 → 64 | 316,600 → 319,093 | 626 → 588 |
| hill_access / descent | repeat100 → repeat104 | 89 → 89 | 310,522 → 313,015 | 526 → 529 |
| hill_access / climb | low100 → low104 | 43 → 43 | 200,885 → 203,378 | 226 → 276 |
| hill_access / descent | low100 → low104 | 59 → 59 | 186,505 → 188,998 | 271 → 286 |
| hill_access / climb | sampleA100 → sampleA104 | 43 → 43 | 200,885 → 203,378 | 256 → 250 |
| hill_access / descent | sampleA100 → sampleA104 | 59 → 59 | 186,505 → 188,998 | 275 → 271 |
| hill_access / climb | sampleB100 → sampleB104 | 43 → 43 | 200,885 → 203,378 | 320 → 262 |
| hill_access / descent | sampleB100 → sampleB104 | 59 → 59 | 186,505 → 188,998 | 259 → 275 |

The eight-tick hill climb exceeded the potato time limit by recording a 22.1% slowdown. At sixteen ticks the two climb deltas were −2.34% and −18.13%. The descent deltas were −1.45% and +6.18%. None of those four repeats slowed by more than 10%.

The first potato run exceeded the 10% time limit in two views. Both recovered on repeat. Timing varies on this two-core software renderer. A device frame budget needs hardware measurement. No matched geometry comparison here exceeded 5%.

### Native captures

These images are the incremental evidence. The full [ledger](../../../tools/qa/ledger-v023/w7.jsonl) includes all prior iterations. The historical 24-frame calibration predates these updates. The independent visual bar is still outstanding.

- [pre90 · gap_north · ribbon · day](../../../research/qa/part6-w7/city/pre90/gap_north__ribbon__high__day.png) — FAIL
- [iter94 · gap_north · ribbon · day](../../../research/qa/part6-w7/city/iter94/gap_north__ribbon__high__day.png) — PASS
- [pre90 · gap_fort · bridge · day](../../../research/qa/part6-w7/city/pre90/gap_fort__bridge__high__day.png) — FAIL
- [iter94 · gap_fort · bridge · day](../../../research/qa/part6-w7/city/iter94/gap_fort__bridge__high__day.png) — PASS
- [pre90 · johari_shop · north · day](../../../research/qa/part6-w7/city/pre90/johari_shop__north__high__day.png) — FAIL
- [iter94 · johari_shop · north · day](../../../research/qa/part6-w7/city/iter94/johari_shop__north__high__day.png) — PASS
- [pre95 · man_sagar_south · walk · day](../../../research/qa/part6-w7/city/pre95/man_sagar_south__walk__high__day.png) — FAIL
- [iter95 · man_sagar_south · walk · day](../../../research/qa/part6-w7/city/iter95/man_sagar_south__walk__high__day.png) — PASS
- [pre90 · jamwa_east · cutting · day](../../../research/qa/part6-w7/city/pre90/jamwa_east__cutting__high__day.png) — FAIL
- [iter98 · jamwa_east · cutting · day](../../../research/qa/part6-w7/city/iter98/jamwa_east__cutting__high__day.png) — PASS
- [entry94 · storefront · outside · day](../../../research/qa/part6-w7/city/entry94/storefront__outside__high__day.png) — PASS
- [entry94 · storefront · inside · day](../../../research/qa/part6-w7/city/entry94/storefront__inside__high__day.png) — PASS
- [before101 · check_c2_14_3 · interval · day](../../../research/qa/part6-w7/city/before101/check_c2_14_3__interval__high__day.png) — FAIL
- [iter104 · check_c2_14_3 · interval · day](../../../research/qa/part6-w7/city/iter104/check_c2_14_3__interval__high__day.png) — PASS
- [before101 · hill_access · climb · day](../../../research/qa/part6-w7/city/before101/hill_access__climb__high__day.png) — FAIL
- [iter104 · hill_access · climb · day](../../../research/qa/part6-w7/city/iter104/hill_access__climb__high__day.png) — PASS
- [review98 · check_c12_13_10 · interval · day](../../../research/qa/part6-w7/city/review98/check_c12_13_10__interval__high__day.png) — FAIL
- [review100 · check_c12_13_10 · interval · day](../../../research/qa/part6-w7/city/review100/check_c12_13_10__interval__high__day.png) — PASS
- [kitchen95 · salon · latched · night](../../../research/qa/part6-w7/city/kitchen95/salon__latched__high__night.png) — PASS
- [kitchen95 · salon · reveal · night](../../../research/qa/part6-w7/city/kitchen95/salon__reveal__high__night.png) — PASS


| Slot across history | Frames | FAIL | Mean self-score |
|---|---:|---:|---:|
| day | 552 | 261 | 3.856 |
| golden | 318 | 150 | 3.931 |
| night | 298 | 135 | 3.941 |

### Checks

TypeScript and production build used the final source in a RAM-backed copy because of limited filesystem space. Index generation ran on a separate copy of public content. Zone validation used the actual repository and its ownership table. The three known z_vibes manifest errors remain open under BUG-0072. No zone or object data was edited.

```text
npx tsc --noEmit
exit 0

npm run build
✓ Compiled successfully in 5.3s
  Finished TypeScript in 8.4s ...
✓ Generating static pages using 1 worker (5/5) in 319ms

node --experimental-strip-types --test tools/qa/v021/*.test.mjs
ℹ tests 15
ℹ suites 0
ℹ pass 15
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 1020.527343

node --experimental-strip-types --test tools/qa/v023/*.test.mjs
ℹ tests 187
ℹ suites 0
ℹ pass 187
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 18492.753772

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

python3 tools/objects/qa_objects.py
6598 recipes — PASS (0 errors), 2 warning(s)
warnings do not block, but fix them before requesting review.

npm run zones:index
[build_zones_index] wrote public/world/part2/zones.json (31 zone(s), 400 chunk(s))
npm run objects:index
exit 0
Public tree comparison — zones unchanged, only generatedAt differed in the objects index

python3 tools/qa/v023/w7.py
1168 verified native PNGs, 24 calibration, 546 FAIL
```

Run the deterministic geometry checks with Node 24 from the repository root. Omit the write flag for verification.

```sh
for audit in divider-audit pavement-audit verge-audit house-audit walkways city-check
do
  node --experimental-strip-types tools/qa/v023/$audit.mjs || exit 1
done
```

The remaining road intervals and house conflicts include protected or conflicting source geometry. The visual samples still show sparse plots, repeated forms, abrupt banks and occasional detached roadside pieces. The visual checks sample the city. They leave most houses and roads without individual visual sign-off.
