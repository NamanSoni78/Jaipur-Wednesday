# Residential facades and placement at 61cf59d6

The paired placement search brings the previous 50 footprint conflicts down to 39, including 30 deep intersections (previously 36). Two cross chunk seams. There are 22 fixed cases. Some counted footprints include decorative pieces. The audit found no worsened overlaps. These figures describe the 88,212 sites covered by the footprint audit. They do not certify every structure in the city.

The new map replay found 15,188 upper panels eligible for arched plaster bays with projecting shades and 94 door corrections in 400 chunks. See [counts per zone](bays.json). The visual substitution uses the masonry batch, preserves the cached panels and leaves distant fallback geometry alone. Door corrections only use walls from the same source. No world data, people or animals changed.

## Visual checks

Six Brahmapuri views per round, high preset, 1280×800, PR 1, RD 800, two warm-up ticks and two measured ticks, software Mesa. All 30 captures had zero page errors. Native images are under research/qa/part6-w7/warm_PHASE. The earlier calibration and streetlife sets have not been reshot.

- pre17 at db539f24 shows wall patterns across entire upper floors.
- iter17 replaced stacked panels. The finish looked flat. The first placement search left 45 overlaps.
- iter18 added grain, window bars and varied glazing. A door stood in the courtyard even after the first seating rule. The paired placement search left 39 overlaps.
- iter19 and iter20 use the same production build at 61cf59d6. A wider search for centered entrances with three stacked wall panels attached the courtyard door. The courtyard and junction still fail visual review because nearby structures have exposed ends and missing sections. Advisory mean 4.5 day and 5 night in each final run.

## Performance

Each cell lists the baseline, first final run and repeat. [First run](../../../research/qa/part6-w7/bays-first.csv) and [repeat](../../../research/qa/part6-w7/bays.csv) include contrast metrics.

| View | Draw calls | Triangles | Software ms/frame |
|---|---|---|---|
| courts day | 40 → 57 → 40 | 309872 → 888684 → 226664 | 696 → 834 → 1000 |
| junction day | 42 → 60 → 42 | 324096 → 1062702 → 265476 | 810 → 846 → 795 |
| shopfront day | 70 → 70 → 70 | 410923 → 330339 → 330339 | 903 → 1502 → 955 |
| shopfront night | 74 → 74 → 74 | 414285 → 333701 → 333701 | 976 → 936 → 854 |
| upper day | 59 → 60 → 58 | 398655 → 313553 → 312265 | 869 → 893 → 852 |
| upper night | 62 → 62 → 62 | 400767 → 315627 → 315627 | 694 → 809 → 946 |

The first courtyard and junction samples break the 5% geometry gate. The cause is unresolved. On repeat, all six triangle counts fell 18–27% relative to baseline. Median software frame time was 839.5 → 869.5 → 900 ms. This does not establish a frame rate improvement. No new potato comparison was made in this round.

## Replay

Run the production server for each revision separately. Use the current capture harness against both, setting BASE, MODE and OUT for each run.

```sh
export W7=1 MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420 BENCH=1 TICKS=2 CORRIDORS=1 LOC=brahmapuri
SLOT=day node tools/qa/v023/capture.mjs
SLOT=night SHOT='shopfront|upper' node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
python3 tools/qa/v023/w7.py
```

TypeScript, production build, v021 (15/15) and v023 (61/61) passed. The earlier catalog and zone gates remain historical. The original z_vibes manifest issue is unchanged.
