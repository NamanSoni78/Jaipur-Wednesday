# Neon 07 · Repair junctions, kerb crossings and cross-tile road joins — Progress Log

- **Branch:** `neon/n07-junctions`
- **Base / Pin:** `plan6/w7` @ `522b72841e5d2fe87a9031f606bce516aa618b35`
- **Candidate Commit:** `6ca6aa5e77209abe239cde61aeacaac23bff700d` (+ evidence commit)
- **Environment:** Linux x86_64, 2 vCPU, 7.8 GiB RAM, Node v22.14.0, Chromium 156.0.8078.114, Mesa 22.3.6 (llvmpipe via Xvfb, `MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2`), JSON delivery (`/jw/manifest` returns `{"packs":null,...}`).
- **Vision Verification:** Verified via multimodal image viewer on `ramganj__corner__high__day.png` (1280×800 native PNG, 1,585,198 bytes). Visible landmarks:
  1. Octagonal red-sandstone pedestal with gold/beige finial in Ramganj Chaupar plaza center (`x=0.53–0.61, y=0.56–0.67`).
  2. Two-storey terracotta corner shophouse with white trim bands and domed cupola at mid-left (`x=0.00–0.16, y=0.37–0.68`).
  3. Isolated two-storey shophouse at upper-center road junction vertex (`x=0.52–0.59, y=0.25–0.42`) against terracotta skyline and Aravalli hills.

## Cycle 0 · Baseline Reproduction (`522b7284`)
- **Command:** `node --experimental-strip-types --test tools/qa/v021/*.test.mjs tools/qa/v023/*.test.mjs`, `overlap-audit.mjs`, `analyze_junctions.mjs`, corridor `high`/`potato` + holdout + 5× warm perf captures.
- **Root causes identified:**
  1. `junctionAprons` rejected skewed crossings (`dot < 0.37`), skipped touching crossings (`stop <= 0.18`), and only penetrated `0.32 m` (leaving bilinear `uInterior ≈ 0.18–0.23 < 0.32` threshold in `roadGrid.ts`).
  2. L-corners and skewed multi-approach hubs (e.g., Ramganj Chaupar center-left) met end-to-end so centerline rays missed, leaving exposed sandstone wedges.
  3. `carriagewayLinks` skipped the `blocked` obstacle predicate when `d <= 2 m`.
  4. `RoadInterior` had no deadband hysteresis around the 2 m snap midpoint (causing rebuild thrash), no 24 m tile-edge overhang margin for missing neighbors, and only covered a 64 m window (fading out crossing kerb relief beyond 24–30 m in medium establishing shots).
- **Baseline metrics:** `ramganj_corner` near obstructing kerb `2.75 m` (`3.06 m²` uncovered), `ramganj_east` `2.75 m` (`3.06 m²`), `ramganj_nw` `1.50 m` (`0.12 m²`), `statue_circle` `4.75 m` (`9.93 m²`).

## Cycle 1 · Try A (Constrained Local Overlap + Ray-OBB Crossing Aprons)
- **Hypothesis:** Exact 2D ray-OBB intersection for skewed crossings (`dot < 0.78`) + touching-kerb bridge (`stop >= -0.65`) + bounded kerb-clearing penetration + `RoadInterior` hysteresis & tile margin.
- **Result:** Passed 15/15 `v021`, 49/49 `v023`, 8/8 synthetic archetypes. Rendered `ramganj__corner__high__day.png`, `west_highway__seam__high__day.png`, `tonk_road__median__high__day.png`.
- **Visual inspection:** Cleared perpendicular/skewed crossing kerbs, but missed end-to-end converging corner hubs in Ramganj Chaupar (`x=0.33–0.44, y=0.41–0.47` sandy wedge still open).
- **Decision:** Superseded by Try B.

## Cycle 2 · Try B (Bounded Connected Corner-Hub + Ray-OBB Crossing)
- **Hypothesis:** Add a converging corner-hub solver (`det >= 0.55`, bounded reach `<= 5.2 m`, strictly clamped inside partner's outer kerb `toOuter - 0.08`) with deterministic coordinate tie-breaking (`boxPrecedes`) for chunk-order invariance.
- **Result:** Passed 15/15 `v021`, 49/49 `v023`, 8/8 synthetic, and `overlap-audit.mjs` bit-for-bit identical (`overlaps: 50, worse: 0`). Rendered and visually inspected `ramganj__corner__high__day.png` and `west_highway__seam__high__day.png`.
- **Visual inspection:** Center-left Ramganj skewed hub (`x=0.33–0.44, y=0.41–0.47`) cleanly closed with smooth asphalt; all 3 plaza islands preserved; 0% draw/tri delta (`73 draws, 776,250 tris`). Residual flaw: crossing kerbs beyond ~30 m from camera faded back up because `RoadInterior` span was 64 m.
- **Decision:** Advance to Cycle 3 (Refine).

## Cycle 3 · Refine (128 m `RoadInterior` at 0.25 m/texel + Full Audit)
- **Change:** Expanded `RoadInterior` from `256×256` (`64 m`) to `512×512` (`128 m`) at identical `0.25 m/texel` precision (256 KB static buffer, zero per-frame allocations, `snapDeadband = 2.35 m`, `tileMargin = 24 m`).
- **Result:** 74/74 unit tests pass (`v021` 15, `v023` 49, `n07-junctions` 10), `npx tsc --noEmit` 0 errors, `npm run build` exit 0, `overlap-audit.mjs` identical (`overlaps: 50, worse: 0`), `map-audit.mjs` 400/400 chunks clean (`links: 50254, sites: 98581, moved: 2973`, zero frontage churn). Across all 8 real Jaipur intersections: `0.00 m` near obstructing kerb, `0.00 m²` uncovered approach area, `0` false building links, `0` stationary rebuilds.
- **Visual inspection:** Verified across `high` + `potato`, `day`/`golden`/`night`, driver/overhead orbit, and forward/reverse cross-tile traverse (`x = -1200`).

## Rejected Attempt · `rej_overwide` (Unbounded Hub Expansion)
- **Hypothesis tested:** Relaxing hub bounds (`maxTa = 9.5`, `ext = toOuter + 1.8`, `pen = 2.2`) to close wider 6–9 m plaza gaps in Ramganj.
- **Visual inspection (`frames/rej_overwide/ramganj__corner__high__day.png`):** Severe regression — spilled dark asphalt across the outer sandstone sidewalk kerb around the corner shophouse (`x=0.14–0.32, y=0.45–0.56`) and bled a grey trapezoid into the plaza (`x=0.61–0.65, y=0.39–0.44`).
- **Decision:** **REJECTED** and reverted. Confirmed strict outer-kerb clamping is mandatory.

## Holdout, Traverse & 5× Warm Performance Verification
- **Holdout sites (unoptimized chunks):** `statue_circle` (`c10_19`: obstructing kerb `4.75 m -> 0.00 m`, uncovered `9.93 m² -> 0.00 m²`, visually clean on `high` & `potato`) and `hawa_mahal` (`c13_13`: divided 4-lane boulevard, 0 false links across central median on `high` & `potato`).
- **Cross-tile traverse:** Forward (`x = -1220 -> -1180`) and reverse (`x = -1180 -> -1220`) across `x = -1200` tile seam — zero cracks, popping, or shimmer.
- **5× warm perf repeats:** `0.00%` draw/tri delta on all 6 scenes (`high` and `potato`); `high` median frame times improved `18%–33%` (within Mesa llvmpipe variance).
