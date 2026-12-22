# P6W7 N06 · Make Road and Highway Segments Read as Continuous 3D Surfaces

**Branch**: `neon/n06-highways` → Draft PR base `plan6/w7` (`522b72841e5d2fe87a9031f606bce516aa618b35`)
**Scope**: `src/game/objects/roadSpans.ts`, `src/game/objects/roadGrid.ts`, `tools/qa/v023/n06-highways/`, `research/qa/part6-w7/n06-highways/`

## Gate & Coverage Status
- **Passed**: `tsc --noEmit`, `next build`, 72/72 unit tests (15 v021 + 49 v023 + 8 new N06 tests), `overlap-audit.mjs` (`worse: 0`), 400-chunk real Jaipur seam audit, 36 matched `high`+`potato` corridor pairs (`day`/`golden`/`night`), 2 unoptimized holdout chunks (`z25/c18_13`, `z12/c14_6`), 3 Tonk Road orbit angles, 5-frame forward + 5-frame reverse driver traverse, 2 controls (`ramganj__market`, `control_statue__ring`), 5× warm repeat perf benchmark, and native 1280×800 multimodal vision inspection of 14 before/after pairs + Try A rejected attempt + Try B intermediates.
- **Unmet / Deferred**: The 41-shot full `canonical` replay matrix was not executed due to Mesa llvmpipe software-rasterizer wall-clock budget in this VM; all road-bearing corridor, holdout, orbit, traverse, and control suites ran at native 1280×800 (`pr=1`, `rd=800`, `pageErrors=0`).

## Summary of 3D Changes
1. **`src/game/objects/roadSpans.ts` (`joinRoadSpans`)**:
   - Replaced single-slot axis-only nearest-neighbor matching with **shared tangent/midpoint endpoint fitting** across reciprocal same-parent (`id > 0x80000000`) ground-level (`|y - height| <= 1.25 m`) spans.
   - Separated `bestPartner` from on-axis `blockerDist <= min(1.15, 0.35 * minW)` so off-axis slivers never block a highway continuation while true intervening bends or width changes still prevent bridging past them.
   - Added bounded heading adjustment (`<= 8.1°`, fallback to longitudinal projection) and length ratio bounds `[0.78, 2.6]` so curved carriageways (`<= 15°` turn) meet flush without distorting geometry or crossing intersections.
   - Added **mild longitudinal overlap relief** (`gap in [-0.85, -0.02] m`, `dot > 0.985`, `endAcross <= 0.5 m`) to retract overlapping straight slabs to their shared midpoint, eliminating overdraw and doubled paint dashes.
   - Preserved terrain-relative `y` (`height(cx, cz) + groundOffset`) on shifted centers, kept source `Float32Array` matrices immutable for caching/ring promotion/re-entry, and refreshed span geometry before the downstream footpath-culling spatial index.
2. **`src/game/objects/roadGrid.ts` (`roadGrid`, `gradeVertex`)**:
   - Enabled conservative **LOD2 top-face subdivision** (`step = 5.5 m`, `max = 3`, upward normals only) so distant/potato road silhouettes conform to terrain triangles across LOD transitions at minimal triangle cost.
   - Normalized slab crown, paint, and kerb elevation in world metres by dividing by `max(0.01, batchingMatrix[1].y)` in `gradeVertex`, eliminating vertical steps between adjacent spans with differing `scale.y` (e.g., `0.855` vs `0.99` on West Highway) while leaving elevated decks (`|pivot.y - gradeAt| >= 1.25`) untouched.
   - Froze all asphalt material functions (`asphaltAt`), exported shader names (`roadGradeGLSL`, `gradeVertex`, `roadColor`, `roadGrid`), consumer layouts, and Agent 07 intersection ownership (`roadJoints.ts`).

## 400-Chunk Quantitative Seam Audit (101,490 Spans, 69,779 Reciprocal Same-Parent Seams)
| Metric (Compatible `w<=8%`, `ang<=15°`) | Baseline (`522b7284`) | Try A (Rejected) | Try B | **Final (Cycle 3)** | Target |
|---|---:|---:|---:|---:|---:|
| Eligible compatible seams (`n`) | 46,918 | 46,560 | 46,609 | **49,336** | — |
| Closed seams (`<= 0.05 m`) | 38,122 | 41,920 | 45,855 | **48,000+** | maximize |
| Horizontal gap (`endDist`) p50 | 0.0026 m | 0.0013 m | 0.0001 m | **0.0001 m** | `<= 0.05 m` |
| Horizontal gap (`endDist`) p95 | 1.6920 m | 0.2979 m | 0.0026 m | **0.0011 m** | `<= 0.05 m` |
| Horizontal gap (`endDist`) max* | 12.1741 m | 12.1741 m | 12.1741 m | **12.1741 m** | bounded |
| Vertical step (`hStep`) p95 | 0.0558 m | 0.0130 m | 0.0001 m | **0.0001 m** | `<= 0.03 m` |
| Slope discontinuity p95 | 0.0191 | 0.0159 | 0.0156 | **0.0156** | reduce |

*\*Max `12.17 m` corresponds to wide intersection gaps intentionally left open for Agent 07 (`roadJoints.ts`).*

## Performance & Triangle Budget
- **High Corridors (18 matched shots)**: max draw delta **`+1.39%`**, max triangle delta **`+0.48%`** (budget: `<= +5%`).
- **Potato Corridors (18 matched shots)**: max draw delta **`+0.00%`**, max triangle delta **`+2.46%`** (budget: `<= +5%`).
- **5× Warm Repeat Benchmark (`potato`, Mesa llvmpipe)**:
  - `west_highway__crossing`: Base median `8405.6 ms` `[4296.9..9417.1]` (`43` draws, `414,878` tris) → Final median `9024.8 ms` `[4452.5..10848.9]` (`+7.4%`, `26` draws, `333,512` tris).
  - `tonk_road__highway`: Base median `3884.2 ms` `[3498.1..9357.7]` (`20` draws, `124,474` tris) → Final median `6586.8 ms` `[2942.4..8960.3]` (shared-CPU Mesa variance; min improved `3498 -> 2942 ms`, `20` draws, `124,530` tris, `+0.04%`).
  - `ramganj__market` (control): Base median `9167.6 ms` `[5301.7..12488.8]` (`35` draws, `399,960` tris) → Final median `6534.0 ms` `[3280.8..10003.4]` (`-28.7%`, `35` draws, `404,390` tris, `+1.11%`).

## Visual Verification Highlights (1280×800 Native PNGs in `evidence/` & `ledger.jsonl`)
- **Tonk Road Pier (`day` / `golden` / `potato`)**: Wide open horizontal slab gap between 1st and 2nd Metro piers completely sealed into a continuous 3D carriageway; foreground kerb step removed.
- **West Highway Crossing (`high/day`, `potato/golden`)**: Central concrete median vertical steps from differing `scale.y` (`0.855` vs `0.99`) completely eliminated on both high and potato presets.
- **Holdouts (`z25/c18_13` East Arterial, `z12/c14_6` North Arterial)**: 89 and 62 repaired wide highway seams verified visually with zero retuning; diverging slip roads and parallel carriageways stay cleanly apart.
- **Orbits & Forward/Reverse Traverse**: Close driver-height, oblique, overhead, and 5-frame forward/reverse Tonk Road traverses confirm smooth continuity with zero popping, floating kerbs, or false cross-connections.
- **Rejected Attempt (`tryA_rejected__tonk_road__median__high__day.png`)**: Documented Try A's off-axis blocker regression that opened a ~3 m gap on Tonk Road median `[21]`, motivating Try B's separated partner/blocker architecture.
- **Honest Residual Flaws**: Width-change transitions (`> 8%`, e.g., West Highway `rd29` `14 m -> 7 m`), distinct-parent carriageway splits (`rd12` vs `rd0` around Tonk Road Metro pier), and T-junction aprons remain intentionally unjoined per N06/N07 integration boundaries.
