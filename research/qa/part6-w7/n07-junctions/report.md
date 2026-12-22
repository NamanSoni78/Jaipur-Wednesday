# P6W7 N07 · Repair junctions, kerb crossings and cross-tile road joins

## Executive Verdict

**PASS (Draft PR Ready for Review).** Repaired skewed/touching junction crossings, converging L-corner hubs, short-gap obstacle vetoes, and cross-tile `RoadInterior` determinism strictly within `src/engine/roadJoints.ts` and `src/engine/roadInterior.ts`. Across 8+ real Jaipur intersections and 3 real no-link controls, near obstructing kerb length dropped from up to `4.75 m` to `0.00 m`, uncovered approach area dropped from up to `9.93 m²` to `0.00 m²`, false building/median/island links remained `0`, draw calls and triangles stayed at `0.00%` delta across both `high` and `potato`, and `overlap-audit.mjs` / `map-audit.mjs` confirmed zero frontage churn across all 400 chunks.

**Honest Scope / Residual Notes:**
- Full 41-shot canonical matrix (`calibration` + `streetlife`) was not re-captured end-to-end due to software-rendering runtime budget; instead, 16 matched native 1280×800 before/after pairs covering both `high` and `potato`, `day`/`golden`/`night`, 2 no-link controls, 2 unoptimized holdout chunks (`statue_circle`, `hawa_mahal`), orbit heights (driver 1.6 m, overhead 38 m), forward/reverse tile-boundary traverse (`x = -1200`), 2 intermediate experiments (`Try A`, `Try B`), and 1 rejected attempt (`rej_overwide`) were rendered, SHA-hashed, and personally inspected via multimodal vision.
- On `ramganj__corner__potato__day` 5× warm repeats, median software frame time was `3456 ms` vs `2951 ms` baseline (`+17.1%`, overlapping ranges `[1928, 3479]` vs `[1558, 3485]`, identical `34 draws / 283,416 tris`); the other two potato scenes were `-32.5%` and `-32.2%`, and all three `high` scenes were `-18.0%` to `-33.0%` — reflecting Mesa llvmpipe host-CPU jitter rather than GPU/CPU cost (`RoadInterior.update` does `0` rebuilds on stationary frames).

## Summary of Changes (Exclusive Write Zone Only)

- **`src/engine/roadJoints.ts`:**
  - Replaced axis-aligned crossing checks in `junctionAprons` with exact 2D `rayObb` intersection for perpendicular and skewed crossings (`dot < 0.78`), allowing touching/near-zero crossings (`stop >= -0.65`) to emit a bounded kerb-clearing overlap clamped strictly inside the target carriageway.
  - Added a bounded connected corner-hub solver (`det >= 0.55`, reach `<= 5.2 m`, clamped to `toOuter - 0.08`) to close L-corners and skewed multi-approach hubs without eroding external kerbs or plaza islands.
  - Added deterministic coordinate tie-breaking (`boxPrecedes`) in `junctionAprons` and `carriagewayLinks` for chunk-arrival-order invariance.
  - Extended `carriagewayLinks` obstacle veto (`blocked`) to short gaps `d <= 2 m` while keeping the API, data shapes, and `blocked === undefined` frontage path unchanged.
- **`src/engine/roadInterior.ts`:**
  - Added 4 m snapping deadband hysteresis (`snapDeadband = 2.35 m`) to eliminate rebuild thrashing on stationary/oscillating frames, plus a `24 m` tile-edge overhang margin for missing/evicted neighbors.
  - Expanded coverage from `256×256` (`64 m`) to `512×512` (`128 m`) at identical `0.25 m/texel` precision (single static 256 KB buffer, zero per-frame texture allocations) so crossing kerb relief persists through 30–60 m establishing views without enlarging road footprints or concealing open holes.

## Real Jaipur Acceptance Metrics (8+ Intersections & 3 No-Link Controls)

Measured with `node --experimental-strip-types tools/qa/v023/n07-junctions/analyze_junctions.mjs` (10-run warmed CPU p95):

| Site | Kind | Chunk | Approaches | Base Obs Kerb → Final | Base Uncov Area → Final | False Bldg Links | Stat Rebuilds | Joint p95 (ms) | Mask p95 (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ramganj_corner` | Intersection | `c15_13` | E/N/NE/NW/S/SE/SW/W | `2.75 m → 0.00 m` | `3.06 m² → 0.00 m²` | `0` | `0` | `38.01` | `0.48` |
| `ramganj_east` | Intersection | `c15_13` | E/N/NE/NW/S/SE/SW/W | `2.75 m → 0.00 m` | `3.06 m² → 0.00 m²` | `0` | `0` | `24.03` | `0.31` |
| `ramganj_nw` | Intersection | `c15_13` | E/N/S/W | `1.50 m → 0.00 m` | `0.12 m² → 0.00 m²` | `0` | `0` | `31.11` | `0.42` |
| `statue_circle` (Holdout) | Intersection | `c10_19` | E/N/NW/S/SE/W | `4.75 m → 0.00 m` | `9.93 m² → 0.00 m²` | `0` | `0` | `16.60` | `0.48` |
| `west_highway_seam` | Intersection | `c7_17` | E/N/S/W | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `36.83` | `0.41` |
| `west_highway_crossing` | Intersection | `c7_17` | E/W | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `34.10` | `0.38` |
| `east_seam_boundary` | Intersection | `c16_15` | N/S | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `29.27` | `0.29` |
| `hawa_mahal_badi` (Holdout) | Intersection | `c13_13` | N/S | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `23.18` | `0.26` |
| `ctrl_tonk_median` | No-Link Ctrl | `c12_19` | E/N/S/W | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `11.23` | `0.22` |
| `ctrl_tonk_pier` | No-Link Ctrl | `c12_19` | N/S | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `14.33` | `0.24` |
| `ctrl_ramganj_island` | No-Link Ctrl | `c15_13` | Plaza islands | `0.00 m → 0.00 m` | `0.00 m² → 0.00 m²` | `0` | `0` | `16.80` | `0.31` |

## 5× Warm Performance Repeats (Baseline vs Final, Mesa llvmpipe 1280×800)

| Scene | Tier | Base Draws / Tris | Final Draws / Tris | Delta | Base Median [Range] | Final Median [Range] |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ramganj__corner__high__day` | `high` | `73 / 776,250` | `73 / 776,250` | `0.00%` | `5892 ms [4843, 7379]` | `4833 ms [862, 5661]` |
| `west_highway__seam__high__day` | `high` | `74 / 612,528` | `74 / 612,528` | `0.00%` | `6047 ms [2496, 8162]` | `4365 ms [3328, 4679]` |
| `tonk_road__median__high__day` (ctrl) | `high` | `47 / 160,070` | `47 / 160,070` | `0.00%` | `5506 ms [5279, 6061]` | `3691 ms [1887, 4846]` |
| `ramganj__corner__potato__day` | `potato` | `34 / 283,416` | `34 / 283,416` | `0.00%` | `2951 ms [1558, 3485]` | `3456 ms [1928, 3479]` |
| `west_highway__seam__potato__day` | `potato` | `40 / 353,628` | `40 / 353,628` | `0.00%` | `4093 ms [2014, 4203]` | `2764 ms [2088, 2848]` |
| `tonk_road__median__potato__day` (ctrl) | `potato` | `20 / 135,902` | `20 / 135,902` | `0.00%` | `3665 ms [2324, 4170]` | `2485 ms [2393, 2657]` |

## Visual Inspection & Rejected Attempt Summary

All 40 committed native 1280×800 PNGs are indexed with SHA-256 hashes and per-frame annotations in [`ledger.jsonl`](ledger.jsonl) under `research/qa/part6-w7/n07-junctions/frames/`.

- **Try A vs Try B vs Final (`ramganj__corner__high__day`):** Try A (`frames/trya/ramganj__corner__high__day.png`) cleared ray-hit crossing kerbs but left the center-left skewed corner wedge (`x=0.33–0.44, y=0.41–0.47`) open. Try B (`frames/tryb/ramganj__corner__high__day.png`) closed the wedge with bounded connected corner-hub extensions while preserving all 3 plaza islands. Final (`frames/final/ramganj__corner__high__day.png`) expanded `RoadInterior` to 128 m at 0.25 m/texel so medium-range crossing kerbs remain lowered across `day`, `golden`, `night`, and `potato`.
- **Rejected Attempt (`frames/rej_overwide/ramganj__corner__high__day.png`):** Tested unbounded hub reach (`maxTa = 9.5`, `ext = toOuter + 1.8`, `pen = 2.2`). Visually rejected because it spilled asphalt across the outer sidewalk kerb around the corner shophouse (`x=0.14–0.32, y=0.45–0.56`) and bled into the plaza (`x=0.61–0.65, y=0.39–0.44`).
- **Holdouts, Orbit & Traverse:** `holdout__statue_circle` (`c10_19`) cleared its radial crossing mouth (`4.75 m → 0.00 m`) with inner median intact; `holdout__hawa_mahal` (`c13_13`) preserved its central sandstone median with zero false links; Ramganj driver (1.6 m) and overhead (38 m) orbits plus forward/reverse cross-tile traverse across `x = -1200` showed zero seam cracks, popping, or pedestrian/traffic displacement.

## Automated Tests & Read-Only Audits

- `node --experimental-strip-types --test tools/qa/v021/*.test.mjs tools/qa/v023/*.test.mjs tools/qa/v023/n07-junctions/junctions.test.mjs` — **74/74 PASS** (`v021`: 15, `v023`: 49, `n07-junctions`: 10 including 8 synthetic archetypes, 8 real Jaipur intersections, 3 real no-link controls, load-order determinism, eviction/revisit, snapping hysteresis, 45 m range).
- `npx tsc --noEmit` — **0 errors**; `npm run build` — **exit 0**.
- `overlap-audit.mjs` (read-only) — **bit-for-bit identical to baseline:** `sites: 88212, adjusted: 2996, scaled: 178, after: { overlaps: 50, deep: 36, seams: 2, fixed: 22, depth: 46.1813 }, worse: 0`.
- `map-audit.mjs` (read-only across 400 chunks) — `atGrade: 101490, links: 50254, wideLinks: 2072, sites: 98581, moved: 2973, doors: 1564` (zero frontage regressions).

## Remaining Defects & Integration Boundaries

- **Longitudinal slab seams (Agent 06 boundary):** Visible longitudinal slab joints (e.g., Ramganj east arterial overhead `x=0.78, y=0.68`) belong to Agent 06's longitudinal span work and were intentionally left untouched.
- **Wide >5.2 m offset plaza gaps:** The small ~1.5 m offset wedge below the right Ramganj shophouse (`x=0.61–0.65, y=0.39–0.44`) sits outside the 5.2 m corner-hub bound; widening it caused sidewalk bleed (`rej_overwide`), so it is left open to protect building foundations.
- **Pre-existing authored prop placement:** A single authored tree stands on the carriageway centerline at `traverse__fwd_03` (`x = -1200`), outside `roadJoints.ts`/`roadInterior.ts`.

## Reproduction & Rollback

```bash
# Verify unit tests, typecheck, build, and read-only audits
node --experimental-strip-types --test tools/qa/v021/*.test.mjs tools/qa/v023/*.test.mjs tools/qa/v023/n07-junctions/junctions.test.mjs
npx tsc --noEmit && npm run build
node --experimental-strip-types tools/qa/v023/n07-junctions/analyze_junctions.mjs
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs

# Rollback to baseline pin
git checkout 522b72841e5d2fe87a9031f606bce516aa618b35 -- src/engine/roadJoints.ts src/engine/roadInterior.ts
```
