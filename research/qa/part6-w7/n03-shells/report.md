# P6W7 N03 · Close broken wall assemblies without blocking courtyards

## Executive Verdict
**PASS (Ready for Draft PR Review)** — Fallback masonry assembly in `src/engine/masonry.ts` (Round 2 / Try B++) eliminates **100% of blocked gates (34 → 0)** and **100% of blocked arches/arcades (296 → 0)** across all 400 Part-2 world chunks, clears all **26 collapsible shopfront gates** (`blockedDoors: 1,201 → 993`, -17.3%), cuts duplicate overlapping fallback volume by **71.7% (3,737.3 m³ → 1,057.4 m³)**, cuts terrace-core overlap by **70.5% (656.9 m³ → 193.6 m³)**, and preserves parapet-crowned residential/heritage walls and depth-clamped back walls behind opposed openings while keeping total fallback count within **+1.46% (17,447 → 17,702)** and draw/triangle counts at **0.00% delta** on worst-case perf scenes. Every automated gate (`tsc`, `next build`, `v021`, `v023`, `n03-shells` 16/16), matched 5× warm performance benchmark, 3-subject 5-angle orbit, forward/reverse traverse, and native 1280×800 visual verification passed with zero page errors.

### Scope & Boundary Compliance
- **Modified tracked code**: `src/engine/masonry.ts` only.
- **Private QA & evidence**: `tools/qa/v023/n03-shells/` and `research/qa/part6-w7/n03-shells/`.
- **Frozen boundaries preserved**: Public `Backing` interface, material tags (`stone`), `src/engine/terrain.ts`, `src/game/objects/terraces.ts` (Agent 02), compiled recipes (Agent 04), shared harness, and world data untouched.
- **Runtime delivery path verified**: `/jw/manifest` serves JSON chunks (`{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}`); `part2Loader.ts` populates `chunk.terraces`, and `terrain.ts` calls `masonry(baked, recipes, heightAt)` for `tile.edge >= 256`.

---

## Approach Comparison (Baseline vs Try A vs Try B vs Round 1 vs Round 2 Final)

| Metric (400-Chunk Full-World Audit) | Baseline (`522b7284`) | Try A (Collinear Only — **Rejected**) | Try B (Return + Same-Source Void) | Round 1 (Try B+) | **Round 2 (Try B++ Final)** | Δ vs Baseline |
|---|---:|---:|---:|---:|---:|---:|
| Total fallback backings | 17,447 | 19,417 (+11.3%) | 18,374 (+5.3%) | 17,294 (-0.9%) | **17,702** | **+1.46%** |
| Blocked gates (`walls_gates.gate.*`) | 34 | 18 | 5 | 0 | **0** | **-100.0%** |
| Blocked arches (`*.arch.*`) | 296 | 25 | 2 | 0 | **0** | **-100.0%** |
| Blocked doors (`doors.*`) | 1,201 | 974 | 966 | 1,025 | **993** | **-17.3%** |
| Overlapping fallback pairs | 648 | 1,488 (+129.6%) | 204 | 202 | **218** | **-66.4%** |
| Duplicate fallback volume (m³) | 3,737.3 | 6,238.6 (+66.9%) | 1,055.9 | 987.1 | **1,057.4** | **-71.7%** |
| Terrace-core overlap volume (m³) | 656.9 | 407.6 | 407.6 | 407.6 | **193.6** | **-70.5%** |
| Unsupported multi-storey wall panels | 17,009 (43,935 m) | 15,549 (43,626 m) | 17,620 (45,961 m) | 17,553 (45,789 m) | **17,375 (45,242 m)** | +2.2% (void protection) |
| N03 acceptance suite (`masonry-n03.test.mjs`) | 3/12 PASS | 8/12 PASS | 12/12 PASS | 12/12 PASS | **16/16 PASS** | +13 tests |

### Why Try A Was Rejected
Conservative collinear interval merging alone (Try A) failed 4/12 N03 regression tests and regressed duplicate volume by **+66.9%** (`6,238.6 m³`) and backing count by **+11.3%** (`19,417`):
1. Perpendicular L-corners overlapped (`10.224 m³` duplicate volume on synthetic L-corner) and opposed parallel walls overlapped (`6.395 m³`).
2. Without 3D opening clearance, back-wall backings still protruded forward and sealed `z08/c15_4 key=6` (`z08_wicket`, confirmed visually in `evidence/tryA/z08_wicket__front__high__day.png`) and `z08/c15_4 key=4` (`z08_narrow`).

### Why Round 2 (Try B++) Won
1. **Directional normal separation & collinear pillar-aware merging**: Separates opposite-facing walls (`dot >= 0.965`, preventing 180° anti-parallel merges), bridges narrow pilaster/pillar gaps (`<= 0.78 m`), and caps vertical backing cleanly to upper-wall height (closing top 15% sky leaks).
2. **Parapet-crowned wall support**: Includes `rooftop.parapet.*` and `heritage.haveli.parapet.*` (`h >= 0.65 m`) above tall ground walls (`h >= 1.6 m`) so single-storey parapet-crowned houses (e.g., `z03/c10_1 key=1`) retain solid grounded backing capped safely below the parapet crest (recovering 178 panels / 547 m vs Round 1).
3. **Return-evidence geometry & depth-clamped opening clearance**: Clamps opposed-wall backing depth inside half the clear gap, butt-trims perpendicular L-corners, and binary-searches backing depth (`0.35 m..cand.d`) in `clearOpening` before lifting `cand.low`—preserving full-height ground-floor back walls (e.g., `z08_wicket` at `d = 0.63 m`) while keeping gates 100% open.
4. **Chunk-level 3D portal protection**: Traces 3D segments through every gate, arch, and collapsible shopfront gate (`doors.special.collapsible.*`) across same-source and cross-source boundaries.
5. **Partial terrace-core overlap trimming & containment culling**: Depth-trims and butt-trims fallback boxes partially intruding into `chunk.terraces` cores before containment culling, cutting terrace-core overlap by **70.5%** (`656.9 m³ → 193.6 m³`) without altering any existing terrace block.

---

## Visual Verification (16 Native 1280×800 Before/After Pairs + Rejected Try A + Orbit + Traverse)
All images were personally inspected at native 1280×800 (`PR=1, RD=800`, Mesa llvmpipe ANGLE WebGL2, fixed seed `0x4a575022`, `pageErrors=0`). Full SHA-256 and telemetry records are in `research/qa/part6-w7/n03-shells/ledger.jsonl`.

| View ID | Role | Target Region | Visible Defect Before (`evidence/base/`) | Verified Change After (`evidence/final/`) | Residual / Verdict |
|---|---|---|---|---|---|
| `z07_arcade__front__high__day` | Affected (`z07/c12_3`) | `x=0.41..0.60, y=0.14..0.72` | Solid terracotta backing with fake arched windows sealed both stacked arcades | Both arcades 100% open to road, pedestrian, trees, and hills with crisp arch shadows | None · **PASS** |
| `z07_arcade__front__high__golden` | Affected (golden) | `x=0.41..0.60, y=0.14..0.72` | Double arcade sealed solid in golden hour | Open arcades with low-angle golden light passing cleanly through | None · **PASS** |
| `z07_arcade__front__potato__day` | Affected (no shadows) | `x=0.41..0.60, y=0.14..0.72` | Double arcade sealed solid on potato tier | Open arcades cleanly rendered without shadows | None · **PASS** |
| `z08_wicket__front__high__day` | Affected (`z08/c15_4`) | `x=0.46..0.54, y=0.53..0.71` | Back-wall backing protruded forward and sealed green iron wicket gate | Depth-clamped (`d=0.63m`): wicket gate 100% open while full-height ground-to-roof back wall stays solid | Detached 1m side strips remain thin (authored 2.5m gap) · **PASS** |
| `z08_wicket__front__high__night` | Affected (night) | `x=0.46..0.54, y=0.53..0.71` | Lantern glow hit blocking pink slab behind gate | Gate open at night; warm lantern illuminates open doorway against solid back wall | None · **PASS** |
| `z08_wicket__front__potato__day` | Affected (no shadows) | `x=0.46..0.54, y=0.53..0.71` | Wicket gate sealed on potato tier | Wicket gate open cleanly on potato tier | None · **PASS** |
| `z08_narrow__front__high__day` | Affected (`z08/c15_4`) | `x=0.44..0.56, y=0.50..0.74` | Isolated 1m strips skipped; shutter open only by omission | Narrow rolling shutter preserved 100% open | Isolated 1m strips have no return evidence · **PASS** |
| `z08_shutter__front__high__day` | Affected (`z08/c14_3`) | `x=0.43..0.55, y=0.56..0.76` | Pink masonry backing plugged half-open rolling shutter under striped awning | Rolling shutter open, revealing interior shop floor and stool | None · **PASS** |
| `z03_parapet__front__high__day` | **Round 2 Parapet** (`z03/c10_1`) | `x=0.33..0.51, y=0.42..0.76` | Round 1 dropped backing on parapet-crowned house; baseline had solid masonry | Solid grounded masonry restored (`>=2` backings) without poking above parapet coping | None · **PASS** |
| `z15_lcorner__front__high__day` | Affected (`z15/c10_10`) | `x=0.49..0.57, y=0.26..0.62` | Overlapping perpendicular corner backings on rotated 4-wall house | Clean non-overlapping butt joints; interior courtyard open (confirmed via overhead orbit) | Foreground right slab is a `fitTerraces` block (Agent 02 scope) · **PASS** |
| `z15_lcorner__front__potato__day` | Affected (no shadows) | `x=0.49..0.57, y=0.26..0.62` | Overlapping corner backings on potato tier | Trimmed butt joints; 0.00% tris delta on matched 5× perf | Foreground terrace core is Agent 02 scope · **PASS** |
| `z15_3bay__front__high__day` | Affected (`z15/c10_10`) | `x=0.13..0.78, y=0.23..0.82` | 3-bay rotated facade fractured with vertical sky/alley slits (`x=0.33, 0.54`) | Continuous solid recessed backing bridges all 3 bays with zero sky leaks | None · **PASS** |
| `z23_palace_gate__front__high__day` | **Holdout 1** (`z23/c11_16`) | `x=0.57..0.73, y=0.32..0.38` | Cross-source palace portal blocked in 3D trace; top-edge sky slit above rubble wall | Palace portal 100% clear; full-height upper backing closes top gap | None · **PASS** |
| `z23_wood_gate__front__high__day` | **Holdout 2** (`z23/c11_16`) | `x=0.42..0.54; x=0.83..0.95` | Misplaced masonry box protruded over right-side compound walls beside wooden gate | Gate clear; misplaced right-side box removed exposing compound walls | None · **PASS** |
| `ctrl_ward15_row__front__high__day` | **Control 1** (Ward 15) | Full frame | Baseline terrace-backed streetscape | Identical terrace cores and streetscape; zero regressions | None · **PASS** |
| `ctrl_ramganj_market__front__potato__day` | **Control 2** (Ramganj) | Full frame | Baseline Ramganj bazaar wide shot | Identical market skyline and terrace blocks; zero regressions | None · **PASS** |
| `tryA/z08_wicket__front__high__day` | **Rejected Try A** | `x=0.46..0.54, y=0.53..0.71` | Collinear-only Try A still sealed the green iron wicket gate solid | Replaced by Try B++ depth-clamped 3D opening clearance | **REJECTED** |

- **3-Subject 5-Angle Orbits (`evidence/orbit/`)**: Inspected front, oblique-L, oblique-R, rear, and overhead views for `z08_wicket`, `z08_shutter`, and `z15_lcorner` (15/15 shots, `err=0`).
- **Forward & Reverse Traverse (`evidence/traverse/`)**: 5 forward + 5 reverse ordered frames across Ward 15 (`trav_w15__fwd_0..4`, `trav_w15__rev_0..4`, `err=0`).

---

## Performance Budget (5× Warm Repeats, Matched Anchor, Potato Tier, `BENCH=1 TICKS=2`)

| Scene | Draws (Base → Round 2) | ΔDraws | Triangles (Base → Round 2) | ΔTris | Budget Verdict |
|---|---:|---:|---:|---:|---|
| `perf_z15_lcorner` (Worst 1) | 38 → 38 | **0.00%** | 155,355 → 155,355 | **0.00%** | **PASS** (≤ +5%) |
| `perf_z08_shutter` (Worst 2) | 58 → 58 | **0.00%** | 134,342 → 134,342 | **0.00%** | **PASS** (≤ +5%) |
| `perf_ctrl_ward15` (Control, runs 1–3) | 43 → 45 | **+4.65%** | 105,217 → 107,717 | **+2.38%** | **PASS** (≤ +5%) |

---

## Verification Gates & Automated Tests
- `npx tsc --noEmit`: **PASS** (0 errors)
- `npm run build`: **PASS** (Next.js 16.5.1 Turbopack)
- `node --test --experimental-strip-types tools/qa/v021/masonry.test.mjs`: **PASS**
- `node --test --experimental-strip-types tools/qa/v023/terraces.test.mjs`: **PASS**
- `node --test --experimental-strip-types tools/qa/v023/n03-shells/masonry-n03.test.mjs`: **16/16 PASS** (6 panel assemblies, 4 intentional voids, negative controls, real Jaipur chunks + reload determinism, parapet-crowned walls, collapsible shopfront gate, depth-clamped opposed back wall, and partial terrace-core overlap trimming).

---

## Remaining Defects & Interface Notes
1. **Isolated 1m wall strips without return walls** (e.g., `z08/c15_4 key=4` & `key=6`): Authored 1m wall panels placed >2 m apart with no perpendicular return evidence remain thin by design to avoid sealing adjacent open yard space.
2. **Door-panel overlap count (`blockedDoors: 993`)**: Reduced by 17.3% vs baseline (`1,201`), with all 26 collapsible shopfront gates cleared; remaining door overlaps are flush wall-mounted decorative doors (`doors.flush.*`, `doors.panel.*`) backed by solid house walls rather than traversable street portals.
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
