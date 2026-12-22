# Neon 06 · Progress Log (`neon/n06-highways`)

- **Pinned Base**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`, parent PR #132)
- **Production Delivery Path Verified**: `GET /jw/manifest` → `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` (JSON chunks under `public/world/part2/`).
- **Exclusive Files Modified**: `src/game/objects/roadSpans.ts`, `src/game/objects/roadGrid.ts`, `tools/qa/v023/n06-highways/*`, `research/qa/part6-w7/n06-highways/*`.

## Experiment 0 · Baseline Reproduction & 400-Chunk Inventory
- **Build SHA**: `522b72841e5d2fe87a9031f606bce516aa618b35`
- **Hypothesis**: Longitudinal seams on straight/curved carriageways remain open because `joinRoadSpans` only joins along the original axis with a strict `dot > 0.996` (~5.1°), lets distant non-matching spans shadow immediate neighbors, ignores mild longitudinal overlaps, and `roadGrid` leaves LOD2 slabs unsubdivided and `gradeVertex` unnormalized for `batchingMatrix[1].y` (`scale.y`).
- **400-Chunk Audit (`audit_details.mjs`, 101,490 `roads.seg.*` spans, 69,779 reciprocal same-parent seams)**:
  - Compatible (`w <= 8%`, `ang <= 15°`, `gap >= -0.05`, `n = 46,918`): `endDist` p50 = `0.0026 m`, **p95 = `1.6920 m`**, max = `12.1741 m`; `hStep` p50 = `0.0001 m`, **p95 = `0.0558 m`**, max = `3.3289 m`; `slopeDiff` p95 = `0.0191`.
  - Breakdown: `closed_le_005 = 38,122`, `open_straight_compat = 7,308`, `open_curve_5to15 = 1,972`, `overlap_lt_neg005 = 6,386`.
- **Visual Baseline Captures**: 18 `high` + 18 `potato` corridor shots + 6 custom holdout/orbit/control shots + 5× warm perf repeat. Vision verified on native 1280×800 PNGs (`tonk_road__pier`, `tonk_road__median`, `tonk_road__highway`, `west_highway__crossing`, `west_highway__seam`, `ramganj__market`).

## Experiment 1 · Try A (Constrained Reciprocal Longitudinal Only) — **REJECTED**
- **Hypothesis**: Reciprocal nearest-neighbor matching with pure longitudinal extension (no rotation) and `acrossA <= max(1.15, minW*0.35)` closes straight seams safely.
- **Result**:
  - 400-chunk audit: `closed_le_005 = 41,920`, compatible `endDist` p95 = `0.2979 m` (failed `<= 0.05 m` target on curves/offsets).
  - **Visual Inspection Defect**: Inspecting `/tmp/n06_cap/tryA_n06-highways/high/tonk_road__median__high__day.png` revealed a **~3 m newly opened gap** on Tonk Road median `[21]`. Broad `minW * 0.35` (`= 5.25 m` on 15 m highways) let off-axis slab `[27]` (`across = 2.18 m`) steal `nearest[endA]` and block `[21]`.
- **Decision**: **REJECTED**. Preserved `evidence/tryA_rejected__tonk_road__median__high__day.png`.

## Experiment 2 · Try B (Shared Tangent / Midpoint Fit + LOD2 & ScaleY-Normalized `roadGrid`)
- **Hypothesis**: Separating `bestPartner` from on-axis `blockerDist <= min(1.15, 0.35*minW)`, fitting compatible reciprocal endpoints to their shared midpoint `(mx, mz)` with bounded heading adjustment (`<= 8.1°`) and length ratio `[0.85, 2.6]`, plus LOD2 top-face subdivision (`step = 5.5 m, max = 3`) and `batchingMatrix[1].y` normalization in `gradeVertex`, fixes Try A's regression and closes both straight and curved seams.
- **Result**:
  - 400-chunk audit: `closed_le_005 = 45,855` (+7,733), compatible `endDist` p50 = `0.0001 m`, **p95 = `0.0026 m`**, `hStep` **p95 = `0.0001 m`**.
  - Visual inspection (`tonk_road__pier`, `tonk_road__median`, `west_highway__crossing`): Try A regression completely gone; Tonk Road pier gap sealed; West Highway central concrete median vertical steps eliminated; triangle delta `+0.00%..+0.37%`.
- **Remaining Defect**: Mild longitudinal overlaps (`-0.85..-0.02 m`) were not retracted (`facing` rejected negative dot), and shifted centers left `m[k+13]` at pre-shift `a.y` and stale `Span` geometry in the downstream footpath-culling spatial index.

## Experiment 3 · Refine (Cycle 3 — Final Candidate)
- **Changes**:
  1. Added safe mild longitudinal overlap relief (`gap in [-0.85, -0.02]`, `dot > 0.985`, `endAcross <= 0.5 m`, `newLen >= 0.78 * origLen`) to retract overlapping straight slabs to their shared midpoint (eliminating overdraw and doubled paint dashes).
  2. Preserved terrain-relative `y` (`height(cx, cz) + groundOffset`) on shifted centers and refreshed `Span` geometry before building the footpath-culling spatial index.
- **Result**:
  - 400-chunk audit: Compatible seams `n = 49,336` (+2,727 retracted overlaps), `endDist` **p50 = `0.0001 m`, p95 = `0.0011 m`** (1,538× reduction vs baseline `1.6920 m`), `hStep` **p50 = `0.0000 m`, p95 = `0.0001 m`** (558× reduction vs baseline `0.0558 m`), `slopeDiff` **p95 = `0.0156`**.
  - Tests: **72/72 PASS** (15 v021 + 49 v023 + 8 n06), `tsc --noEmit` 0 errors, `next build` clean, `overlap-audit.mjs` `worse: 0`.
  - Captures & Vision: 18 `high` + 18 `potato` corridors, 2 unoptimized holdouts (`z25/c18_13`, `z12/c14_6`), 3 Tonk Road orbits (close/oblique/overhead), Statue Circle control, 5-frame forward + 5-frame reverse driver traverse, and 5× warm perf repeat. All visually inspected with zero regressions.
