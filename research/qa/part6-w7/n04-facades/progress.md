# Neon 04 · Progress Log (`neon/n04-facades`)

- **Pinned Base**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`, parent PR #132)
- **Production Delivery Path Verified**: `/jw/manifest` returns `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` → JSON source delivery (`sourceGeometry` → `stripBuriedFaces` → `finishElevations` → `preparePanes` → `compactShell`).

## Cycle 0 · Baseline Reproduction & Audit
- **Build SHA**: `522b72841e5d2fe87a9031f606bce516aa618b35`
- **Audit**: `elevation-audit.mjs` across 223 placed building recipes (`z01`–`z30`):
  - LOD 0: 119 recipes / 26,930 windowSites, `352,632 / 42,238,530` (`0.83%`), maxPct `3.49%`
  - LOD 1: 62 recipes / 15,164 windowSites, `151,256 / 9,906,322` (`1.53%`), maxPct `3.48%`
  - LOD 2: 30 recipes / 8,083 windowSites, `40,584 / 3,754,764` (`1.08%`), maxPct `3.45%`
- **Defects Reproduced Visually**:
  1. Single-quad hood in `finishElevations` had no downward-facing soffit, disappearing from pedestrian-height oblique views (`z20_mohalla2f`, `z16_townhouse`).
  2. Bare authored side/rear windows (`z19_haveli2f`, `z30_townhouse3f`) had flat pasted panes with zero chajja projection.
  3. Glass showrooms (`showroom_glass`, `mall`) and street/prop prefixes were not explicitly filtered in `finishElevations`.
- **Regression Tests Written**: `tools/qa/v023/n04-facades/elevations-n04.test.mjs` (4 tests; 2 regression tests confirmed failing on baseline).

## Cycle 1 · Try A (Rejected)
- **Hypothesis**: Add two deterministic Jaipur families (`hashId(id) & 1`: Family 0 4-quad pane+chajja+soffit+sill, Family 1 2-quad upper cornice return + 3-quad pane+chajja+soffit) on bare walls only, plus explicit glass/lamppost/landmark exclusions.
- **Audit**: LOD 0 `1.05%` (`28,194` sites), LOD 1 `1.69%`, LOD 2 `1.10%`.
- **Visual Inspection Result (Rejected)**: `z20_mohalla2f` showed a strong 3D terracotta chajja + soffit + sill (`+0` draws, `+0.04%` tris), **but** `z19_haveli2f` and `z16_townhouse` authored windows remained completely flat because bare-wall clearance skipped authored panes. Saved rejected frame: `frames/z19_haveli2f__oblique__high__golden__trya_rejected.png`.

## Cycle 2 · Try B (Intermediate)
- **Hypothesis**: Add Pass 1 to detect bare authored vertical window panes (`hasOverhangAbove === false`, excluding `ramganj_bazaar_bay`) and add 2-quad 3D chajjas (top slope + downward soffit), followed by Pass 2 (Family 1 cornice return) and Pass 3 (bare-wall 3D bays).
- **Audit**: LOD 0 `1.47%` (`37,829` sites), LOD 1 `2.16%` (`18,531` sites), LOD 2 `1.22%` (`8,435` sites).
- **Visual Inspection Result (Superseded)**: Pass 1 enriched authored windows across 147 recipes, **but** two defects remained: (a) sorting `bareAuthored` by `y1` before side/rear priority spent tight budgets on front jharokhas before naked side windows; (b) `remQuads >= 8` dropped the Family 0 projecting sill on `z20_mohalla2f` (`remQuads = 5`). Saved intermediate frame: `frames/z20_mohalla2f__oblique__high__day__tryb_intermediate.png`.

## Cycle 3 · Final Refinement (`78edf360`)
- **Hypothesis**: Prioritize bare side/rear authored windows before fronts in Pass 1 (`(a.nz > 0.5 ? 1 : 0) - (b.nz > 0.5 ? 1 : 0)`), and allow Family 0 4-quad bays (including sill) whenever `remQuads >= 4 && (orderedBays.length === 1 || remQuads >= 8)`.
- **Audit**: LOD 0 `1.48%` (`623,484 / 42,238,530`, `37,829` sites), LOD 1 `2.17%` (`214,854 / 9,906,322`, `18,531` sites), LOD 2 `1.22%` (`45,796 / 3,754,764`, `8,435` sites); max per-recipe `3.49%` (`<= 3.5%`).
- **Verification**: `tsc --noEmit` PASS, `npm run build` PASS, `68/68` unit tests PASS (15 v021 + 49 v023 + 4 n04-facades), `git diff --check` PASS.
- **Visual & Holdout Verification**: Native 1280×800 before/after pairs verified across 6 affected recipes, 2 unseen holdouts (`z30_townhouse3f`, `z24_sector2f`), 2 negative controls (`ctrl_glass`, `ramganj__market`), 10-frame forward/reverse LOD sweep (`14m`–`150m`–`14m`), and 24-frame matched corridors (`high` + `potato`, `day`/`golden`/`night`).
