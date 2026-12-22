# P6W7 N03 · Close broken wall assemblies without blocking courtyards

## Executive Verdict
**PASS (Ready for Draft PR Review)** — Fallback masonry assembly in `src/engine/masonry.ts` now eliminates **100% of blocked gates (34 → 0)** and **100% of blocked arches/arcades (296 → 0)** across all 400 Part-2 world chunks while reducing duplicate overlapping fallback volume by **73.6% (3,737.3 m³ → 987.1 m³)**, reducing terrace-core overlap by **38.0% (656.9 m³ → 407.6 m³)**, and reducing total fallback backing count by **-0.9% (17,447 → 17,294)**. Every automated gate (`tsc`, `next build`, `v021` 15/15, `v023` 49/49, `n03-shells` 12/12), matched 5× warm performance benchmark, 3-subject 5-angle orbit, forward/reverse traverse, and native 1280×800 visual verification passed with zero page errors.

### Scope & Boundary Compliance
- **Modified tracked code**: `src/engine/masonry.ts` only.
- **Private QA & evidence**: `tools/qa/v023/n03-shells/` and `research/qa/part6-w7/n03-shells/`.
- **Frozen boundaries preserved**: Public `Backing` interface, material tags (`stone`), `src/engine/terrain.ts`, `src/game/objects/terraces.ts` (Agent 02), compiled recipes (Agent 04), shared harness, and world data untouched.
- **Runtime delivery path verified**: `/jw/manifest` serves JSON chunks (`{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}`); `part2Loader.ts` populates `chunk.terraces`, and `terrain.ts` calls `masonry(baked, recipes, heightAt)` for `tile.edge >= 256`.

---

## Approach Comparison (Baseline vs Try A vs Try B vs Refine / Try B+)

| Metric (400-Chunk Full-World Audit) | Baseline (`522b7284`) | Try A (Collinear Only — **Rejected**) | Try B (Return Evidence + Same-Source 3D Void) | **Refine / Try B+ (Final)** | Δ vs Baseline |
|---|---:|---:|---:|---:|---:|
| Total fallback backings | 17,447 | 19,417 (+11.3%) | 18,374 (+5.3%) | **17,294** | **-0.9%** |
| Blocked gates (`walls_gates.gate.*`) | 34 | 18 | 5 | **0** | **-100.0%** |
| Blocked arches (`*.arch.*`) | 296 | 25 | 2 | **0** | **-100.0%** |
| Blocked doors (`doors.*`) | 1,201 | 974 | 966 | **1,025** | **-14.7%** |
| Overlapping fallback pairs | 648 | 1,488 (+129.6%) | 204 | **202** | **-68.8%** |
| Duplicate fallback volume (m³) | 3,737.3 | 6,238.6 (+66.9%) | 1,055.9 | **987.1** | **-73.6%** |
| Terrace-core overlap volume (m³) | 656.9 | 407.6 | 407.6 | **407.6** | **-38.0%** |
| Unsupported multi-storey wall panels | 17,009 (43,935 m) | 15,549 (43,626 m) | 17,620 (45,961 m) | **17,553 (45,789 m)** | +3.2% (intentional void protection) |
| N03 acceptance suite (`masonry-n03.test.mjs`) | 3/12 PASS | 8/12 PASS | 12/12 PASS | **12/12 PASS** | +9 tests |

### Why Try A Was Rejected
Conservative collinear interval merging alone (Try A) failed 4/12 N03 regression tests and regressed duplicate volume by **+66.9%** (`6,238.6 m³`) and backing count by **+11.3%** (`19,417`):
1. Perpendicular L-corners overlapped (`10.224 m³` duplicate volume on synthetic L-corner) and opposed parallel walls overlapped (`6.395 m³`).
2. Without 3D opening clearance, back-wall backings still protruded forward and sealed `z08/c15_4 key=6` (`z08_wicket`, confirmed visually in `evidence/tryA/z08_wicket__front__high__day.png`) and `z08/c15_4 key=4` (`z08_narrow`).

### Why Refine (Try B+) Won
1. **Directional normal separation & collinear pillar-aware merging**: Separates opposite-facing walls (`dot >= 0.965`, preventing 180° anti-parallel merges), bridges narrow pilaster/pillar gaps (`<= 0.78 m`), and caps vertical backing cleanly to upper-wall height (closing top 15% sky leaks).
2. **Return-evidence geometry**: Clamps opposed-wall backing depth inside half the clear gap between opposed facades and butt-trims perpendicular L-corner backings so corners meet without overlapping volumes or sealing interior courtyards.
3. **Chunk-level 3D portal protection**: Traces 3D segments through every gate and arch (both same-source and cross-source, fixing the last 7 cross-source `z23` palace portals left by Try B) and trims or culls any backing box that obstructs a traversable opening.
4. **Redundant hidden-volume culling**: Culls fallback boxes mostly contained within `chunk.terraces` cores or larger sibling backings, bringing total backing count **below baseline (-0.9%)**.

---

## Visual Verification (15 Native 1280×800 Before/After Pairs + Rejected Try A + Orbit + Traverse)
All images were personally inspected at native 1280×800 (`PR=1, RD=800`, Mesa llvmpipe ANGLE WebGL2, fixed seed `0x4a575022`, `pageErrors=0`). Full SHA-256 and telemetry records are in `research/qa/part6-w7/n03-shells/ledger.jsonl`.

| View ID | Role | Target Region | Visible Defect Before (`evidence/base/`) | Verified Change After (`evidence/final/`) | Residual / Verdict |
|---|---|---|---|---|---|
| `z07_arcade__front__high__day` | Affected (`z07/c12_3`) | `x=0.41..0.60, y=0.14..0.72` | Solid terracotta backing with fake arched windows sealed both stacked arcades | Both arcades 100% open to road, pedestrian, trees, and hills with crisp arch shadows | None · **PASS** |
| `z07_arcade__front__high__golden` | Affected (golden) | `x=0.41..0.60, y=0.14..0.72` | Double arcade sealed solid in golden hour | Open arcades with low-angle golden light passing cleanly through | None · **PASS** |
| `z07_arcade__front__potato__day` | Affected (no shadows) | `x=0.41..0.60, y=0.14..0.72` | Double arcade sealed solid on potato tier | Open arcades cleanly rendered without shadows | None · **PASS** |
| `z08_wicket__front__high__day` | Affected (`z08/c15_4`) | `x=0.46..0.54, y=0.53..0.71` | Back-wall backing protruded forward and sealed green iron wicket gate | Backing recessed/clamped; wicket gate open revealing folding stool and brick wall | Detached 1m side strips remain thin (authored 2.5m gap) · **PASS** |
| `z08_wicket__front__high__night` | Affected (night) | `x=0.46..0.54, y=0.53..0.71` | Lantern glow hit blocking pink slab behind gate | Gate open at night; lantern illuminates open court while upper window glows | None · **PASS** |
| `z08_wicket__front__potato__day` | Affected (no shadows) | `x=0.46..0.54, y=0.53..0.71` | Wicket gate sealed on potato tier | Wicket gate open cleanly on potato tier | None · **PASS** |
| `z08_narrow__front__high__day` | Affected (`z08/c15_4`) | `x=0.44..0.56, y=0.50..0.74` | Isolated 1m strips skipped; shutter open only by omission | Narrow rolling shutter preserved 100% open | Isolated 1m strips have no return evidence · **PASS** |
| `z08_shutter__front__high__day` | Affected (`z08/c14_3`) | `x=0.43..0.55, y=0.56..0.76` | Pink masonry backing plugged half-open rolling shutter under striped awning | Rolling shutter open, revealing interior shop floor and stool | None · **PASS** |
| `z15_lcorner__front__high__day` | Affected (`z15/c10_10`) | `x=0.49..0.57, y=0.26..0.62` | Overlapping perpendicular corner backings on rotated 4-wall house | Clean non-overlapping butt joints; interior courtyard open (confirmed via overhead orbit) | Foreground right slab is a `fitTerraces` block (Agent 02 scope) · **PASS** |
| `z15_lcorner__front__potato__day` | Affected (no shadows) | `x=0.49..0.57, y=0.26..0.62` | Overlapping corner backings on potato tier | Trimmed butt joints; -0.03% tris on matched 5× perf | Foreground terrace core is Agent 02 scope · **PASS** |
| `z15_3bay__front__high__day` | Affected (`z15/c10_10`) | `x=0.13..0.78, y=0.23..0.82` | 3-bay rotated facade fractured with vertical sky/alley slits (`x=0.33, 0.54`) | Continuous solid recessed backing bridges all 3 bays with zero sky leaks | None · **PASS** |
| `z23_palace_gate__front__high__day` | **Holdout 1** (`z23/c11_16`) | `x=0.57..0.73, y=0.32..0.38` | Cross-source palace portal blocked in 3D trace; top-edge sky slit above rubble wall | Palace portal 100% clear; full-height upper backing closes top gap | None · **PASS** |
| `z23_wood_gate__front__high__day` | **Holdout 2** (`z23/c11_16`) | `x=0.42..0.54; x=0.83..0.95` | Misplaced masonry box protruded over right-side compound walls beside wooden gate | Gate clear; misplaced right-side box removed exposing compound walls | None · **PASS** |
| `ctrl_ward15_row__front__high__day` | **Control 1** (Ward 15) | Full frame | Baseline terrace-backed streetscape | Identical terrace cores and streetscape; zero regressions | None · **PASS** |
| `ctrl_ramganj_market__front__potato__day` | **Control 2** (Ramganj) | Full frame | Baseline Ramganj bazaar wide shot | Identical market skyline and terrace blocks; zero regressions | None · **PASS** |
| `tryA/z08_wicket__front__high__day` | **Rejected Try A** | `x=0.46..0.54, y=0.53..0.71` | Collinear-only Try A still sealed the green iron wicket gate solid | Replaced by Try B+ 3D opening clearance | **REJECTED** |

- **3-Subject 5-Angle Orbits (`evidence/orbit/`)**: Inspected front, oblique-L, oblique-R, rear, and overhead views for `z08_wicket`, `z08_shutter`, and `z15_lcorner` (15/15 shots, `err=0`). Confirmed open interior courtyard in `z15_lcorner__orb_over__high__day.png`, open traversable entry court in `z08_wicket__orb_over__high__day.png`, solid rear wall in `z08_wicket__orb_rear__high__day.png`, and open shop interior under awning in `z08_shutter__orb_obliqR__high__day.png`.
- **Forward & Reverse Traverse (`evidence/traverse/`)**: 5 forward + 5 reverse ordered frames across Ward 15 (`trav_w15__fwd_0..4`, `trav_w15__rev_0..4`, `err=0`), confirming consistent geometry, zero popping, and zero cracks across direction reversal.

---

## Performance Budget (5× Warm Repeats, Matched Anchor, Potato Tier, `BENCH=1 TICKS=2`)

| Scene | Draws (Base → Cand) | ΔDraws | Triangles (Base → Cand) | ΔTris | Median ms/f (Base → Cand) | Δms/f | Budget Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| `perf_z15_lcorner` (Worst 1) | 38 → 38 | **0.00%** | 155,355 → 155,307 | **-0.03%** | 4,128 → 2,174 | **-47.3%** | **PASS** (≤ +5% / ±10%) |
| `perf_z08_shutter` (Worst 2) | 58 → 58 | **0.00%** | 134,342 → 134,066 | **-0.21%** | 3,463 → 1,520 | **-56.1%** | **PASS** (≤ +5% / ±10%) |
| `perf_ctrl_ward15` (Control) | 43 → 41 | **-4.65%** | 105,217 → 102,693 | **-2.40%** | 1,723 → 1,352 | **-21.5%** | **PASS** (≤ +5% / ±10%) |

*(Note: Single-session teleported visual captures in `ledger.jsonl` show transient draw/triangle differences due to chunk-streaming LRU residency across distant teleports; the matched-anchor 5× warm `perf` suite above is the authoritative apples-to-apples performance measurement.)*

---

## Verification Gates & Automated Tests
- `npx tsc --noEmit`: **PASS** (0 errors)
- `npm run build`: **PASS** (Next.js 16.5.1 Turbopack)
- `node --test --experimental-strip-types tools/qa/v021/masonry.test.mjs`: **15/15 PASS**
- `node --test --experimental-strip-types tools/qa/v023/terraces.test.mjs`: **49/49 PASS**
- `node --test --experimental-strip-types tools/qa/v023/n03-shells/masonry-n03.test.mjs`: **12/12 PASS** (covers 6 panel assemblies — L-corner, opposed walls, rotated multi-bay, 1m stacked panels, fort merlons, empty IDs — 4 intentional voids — wicket gate, rolling shutter, double arcade, cross-source palace portal — terrace non-duplication, and reload/order determinism).

---

## Remaining Defects & Interface Notes
1. **Isolated 1m wall strips without return walls** (e.g., `z08/c15_4 key=4` & `key=6`): Authored 1m wall panels placed >2 m apart with no perpendicular return evidence remain thin by design to avoid sealing adjacent open yard space.
2. **Door-panel overlap count (`blockedDoors: 1,025`)**: Reduced by 14.7% vs baseline (`1,201`); remaining door overlaps are mostly flush wall-mounted decorative doors backed by solid house walls rather than traversable street portals.
3. **Agent 02 (`fitTerraces`) boundary**: Foreground protruding terrace blocks in `z15/c10_10` (visible in `z15_lcorner` foreground right) originate in `chunk.terraces`, outside N03's fallback masonry scope. No interface change is required for N03.

## Exact Reproduction & Rollback
```bash
# Tests & 400-chunk audit
npx tsc --noEmit && npm run build
node --test --experimental-strip-types tools/qa/v021/masonry.test.mjs
node --test --experimental-strip-types tools/qa/v023/terraces.test.mjs
node --test --experimental-strip-types tools/qa/v023/n03-shells/masonry-n03.test.mjs
node --experimental-strip-types tools/qa/v023/n03-shells/diagnose-defects.mjs

# Rollback
git checkout 522b72841e5d2fe87a9031f606bce516aa618b35 -- src/engine/masonry.ts
```
