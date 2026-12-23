# Neon 01 (`neon/n01-lots`) — Progress & Experiment Log

- **Base pin**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`)
- **Branch**: `neon/n01-lots`
- **Delivery path verified**: `/jw/manifest` returns `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` (JSON delivery).
- **Production call path**: `part2Loader.ts:cacheChunk()` → `alignFrontages()` → `fitTerraces()` → `applyLayout(baked, recipes, ground, lotFit)` → `extractChunkLights()` → `coalesceLayers()`.
- **Renderer backend**: Chromium (Playwright-managed `161.0.8219.4`) over Xvfb `1280x800x24`, ANGLE GL + Mesa llvmpipe (`MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2`), `pr=1`, `rd=800`, fixed seed `0x4a575022`.

---

## Baseline Reproduction (`522b72841e5d2fe87a9031f606bce516aa618b35`)

- **Stock overlap audit (no `--write`)**:
  - `sites: 88212`, `adjusted: 2996`, `scaled: 178`
  - `before`: `{ overlaps: 2206, deep: 1108, seams: 111, fixed: 22, depth: 2139.4933 }`
  - `after`: `{ overlaps: 50, deep: 36, seams: 2, fixed: 22, depth: 46.1813 }`, `worse: 0`
- **Stock tests**: `tsc --noEmit` exit 0; `v021` 15/15 pass; `v023` 49/49 pass.
- **Vision verification proof** (`brass_lane__kits__high__day.png`, native 1280×800):
  1. Upper-left-center (~x=35%, y=25%): two-storey red-brick residential block with pale tiled flat roof, yellow Sintex water tank on dark tile pad, and wooden double barn door at ground level.
  2. Center (~x=45%, y=55%): small pink arched jharokha/pavilion in the lane with a detached orange brass door panel standing off-corner (~x=38%, y=55%) beside a slender ornate pillar (~x=35%, y=58%).
  3. Right-center (~x=65%, y=45%): two-storey block with beige tiled flat terrace roof next to a brown-roofed building with a blue rectangular skylight/tarp patch (~x=78%, y=25%) and an open yard with a blue-grey utility box (~x=83%, y=62%).
- **Baseline visual defects recorded**:
  1. `brass_lane__kits__high__day`: detached orange door panel standing off-corner next to red-brick block (~x=38%, y=55%) beside small pink pavilion.
  2. `hillside__alley__high__day`: narrow terracotta house blocks end of asphalt lane (~x=40–55%, y=38–85%) with floating pink `...L MITHAI` shop sign wedged in the narrow gap (~x=55–58%, y=60–65%).
  3. `north_lots__bend__high__day`: freestanding vertical signboard/wall strip (~x=39–42%, y=33–60%) beside 3-storey terracotta building, plus roof corner touching adjacent tan-roofed block (~x=63%, y=40%) and floating white vertical slab in lower-left street (~x=22–26%, y=80–91%).
  4. `north_lots__pair__high__day`: tight corner pinch between left-center and middle blocks (~x=36–39%, y=41–48%) and narrow crevice pinch between middle and right blocks (~x=63–65%, y=57–64%).
- **Casebook classification of all 50 stock `afterM > 0.001` pairs**:
  - `untagged_attachment_as_anonymous_building`: 20 (3 moved with host by `applyLayout`; 17 unmoved anonymous jharokha/sign/lamp colliding with nearby lots)
  - `stacked_attachment_no_3d_hit`: 2 (vertical separation, 0 3D part hits)
  - `heritage_aabb_false_positive`: 13 (0 2D/3D part-to-part hits; OBB envelope only)
  - `obb_courtyard_false_positive`: 6 (0 2D/3D part-to-part hits; hollow courtyard/L-shape OBB)
  - `seam_true_penetration`: 2 (`z18/c4_11:b218 <-> z14/c5_11:b6` at 1.9588m; `z23/c13_15:b691 <-> z24/c14_15:b248` at 1.2207m)
  - `true_occupied_volume`: 4 (`z15/c11_10:b51/b53` 1.6616m; `z15/c10_10:b448/b450` 1.3899m; `z15/c10_10:b205/b207` 0.4186m; `z07/c13_3:anonymous-11/b123` 0.2956m)
  - `heritage_compound_or_protected`: 2 (`z15/c11_9:b486/b487` 1.5920m; `z15/c10_10:b82/b83` 1.0551m — `b82` is an ordinary residential kit with a brass door, already movable)
  - `wall_sharing_shallow`: 1 (`z15/c10_10:b74/b75` 0.0939m)

---

## Planned Experiments

### Experiment A — Bounded Group Translations + Physical Penalties + Seam Wall Strip
- **Hypothesis**: Extending bounded translation radius from 6m to 9m (for deep overlaps with flat grade), adding fine local refinement (`±0.25m, ±0.10m, ±0.04m`), adding physical penalties (door sill height, blocked entrance, downhill corner drop, road setback, excessive scaling), and permitting translation-only (`scale=1`) on standalone non-protected wall strips crossing tile seams (`c13_15:b691`) will clear both seam conflicts (`seams: 2 → 0`) and reduce raw overlaps below 35 without worsening any pair.
- **Acceptance test**: `overlaps <= 35`, `deep < 36`, `seams == 0`, `worse == 0`, all existing v021/v023 tests pass, visual inspection of both seam sites + corridor matrix shows clean separation with no floating walls or buried doors.

### Experiment B — Connected-Cluster Joint Solver vs Experiment A
- **Hypothesis**: Many residual `z15` conflicts (`b448/b450`, `b82/b83`, `b205/b207`, `b74/b75`, `b51/b53`, plus movable houses boxed in beside `anonymous-*` attachments) are deadlocked because greedy single-body moves cannot shift an unconflicted neighbor `C` to make room for `A`/`B`. Building connected clusters of nearby movable lots (including 1-hop non-conflicting movable neighbors) and jointly optimizing the cluster with coordinate descent + paired push-apart + physical penalties will eliminate significantly more true 3D volume overlaps AND reduce the number of scaled lots compared to Experiment A.
- **Acceptance test**: Beat Experiment A on raw overlaps, deep overlaps, total depth, and scaled count while maintaining `seams == 0`, `worse == 0`, reverse tile load order invariance, and cleaner 3D visual grounding.

---

## Experiment A (Try A) — Bounded Physical Solver + Seam Fixes

- **Build SHA**: `522b72841e5d2fe87a9031f606bce516aa618b35` + Try A in `tools/qa/v023/overlap-audit.mjs` (dirty candidate on `neon/n01-lots`).
- **Hypothesis**: Extending search radius from 6m to 9m (with quadratic distance penalty above 6m), adding physical penalties (door sill height, blocked entrance clearance, downhill corner drop, scaling), fine local coordinate refinement (`0.18/0.06/0.02m`), deterministic `key`-sorted ordering, excluding flat `<= 0.35m` ground plaza paving slabs (`kota_plaza_10x10.a`) from vertical obstacles, and allowing translation-only (`scale=1`) on standalone non-protected cross-seam thin wall strips (`c13_15:b691`) will eliminate both seam conflicts and reduce raw overlaps significantly.
- **Command**:
  ```bash
  node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write
  node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
  node --experimental-strip-types --test tools/qa/v023/lot-layout.test.mjs
  node --experimental-strip-types --test tools/qa/v023/n01-lots/n01-lots.test.mjs
  ```
- **Quantitative Result (original scorer)**:
  - `sites: 88212`, `adjusted: 3038`, `scaled: 143` (down from 178)
  - `before`: `{ overlaps: 2206, deep: 1108, seams: 111, fixed: 22, depth: 2139.4933 }` (identical to stock)
  - `after`: `{ overlaps: 36, deep: 24, seams: 0, fixed: 21, depth: 33.5661 }`, `worse: 0`
  - Reverse tile load order: **byte-identical (`true`)**
  - `lot-layout.test.mjs`: **6/6 PASS**
  - `n01-lots.test.mjs`: **3/4 PASS** (Seam #6 & #14 PASS; raw overlaps `36 <= 35` FAILS by 1 pair!)
- **Baseline Seam Visual Inspection**:
  - `seam_c4_c5__rear__high__day.png`: `z14/c5_11:b6` (2-story red bazaar arcade) physically jams into the rear wall of `z18/c4_11:b218` (`market_plaza_3f.a`) by `1.9588m` (`x=360..900, y=160..600`); open flat dark-slate `kota_plaza_10x10.a` paving sits immediately in front (`x=780..1280, y=490..800`).
  - `seam_c13_c14__front__high__day.png`: `z23/c13_15:b691` (weathered pink stepped wall strip) physically jams into the left wall of `z24/c14_15:b248` (`corner_plaza_3f.a`) by `1.2207m` (`x=500..615, y=250..385`), with open gap immediately to its left.
- **Remaining Defect / Why Try A is Insufficient**:
  - Single-body greedy solver cannot resolve dense `z15` connected clusters where 1-hop movable neighbors block escape (`c10_10:b448/b450` still `1.6558m`, `c11_9:b486/b487` still `1.5793m`, total raw overlaps `36 > 35`).
  - `lotLayout.ts:81` omits `signage.shop.`, `signage.hoarding.`, `signage.reg.`, `windows.ac.`, `windows.bay.` from attached wall-mounted pieces (leaving 191 `signage.shop` and 578 `windows.ac` instances behind in `z15`, e.g. the floating pink `...L MITHAI` sign in `hillside__alley`).
- **Next Action**: Visually inspect Try A renders, then run **Try B** (connected-cluster joint solver + 1-hop movable neighbor coordination) which benchmarked at `overlaps: 28, deep: 20, seams: 0, fixed: 21, depth: 28.8147, scaled: 142, worse: 0`, reverse-order byte-identical.

## Cycle 2 — Try B: Connected-Cluster Joint Solver + 1-Hop Movable Neighbor Coordination (WINNER)
- **Hypothesis**: Adding Phase 2 simultaneous push-apart for movable-movable pairs (`2a`) plus 1-hop movable neighbor coordination (`2b`) up to `9.0m` radius with strict zero-worsening checks will break dense mohalla gridlocks (`cluster_c10` `b448/b450`) and bring raw overlaps well below the `<= 35` target while preserving `seams: 0` and `worse: 0`.
- **Audit Result**: `sites: 88212, adjusted: 3042, scaled: 142, before: { overlaps: 2206, deep: 1108, seams: 111, fixed: 22, depth: 2139.4933 }, after: { overlaps: 28, deep: 20, seams: 0, fixed: 21, depth: 28.8147 }, worse: 0`. Reverse tile load order: byte-identical (`true`).
- **Visual Inspection (`cluster_c10__front__high__day.png`)**: `b448`/`b450` penetration dropped from `5.4444m` raw / `1.3899m` stock / `1.6558m` Try A to `0.1973m` Try B. Clean visual separation with grounded walls and intact roofline.
- **Decision**: **SELECTED** over Try A (`36 > 35` rejected).

## Cycle 3 — Refine: Attached Signage / AC / Bay-Window Carry-Through (`src/game/objects/lotLayout.ts`)
- **Hypothesis**: Carrying attached `signage.(biz|shop|hoarding|reg)` (excluding `signage.shop.arch.bazaar.*` which `overlap-audit.mjs` tracks as separate anonymous bazaar structures), `windows.(arch|ac|bay)`, and `stairs_balconies.jharokhas` with their moved host lot eliminates detached floating shop signs (observed in `hillside__alley` where pink `...L MITHAI` sign floated in the alley after host translation).
- **Audit & Test Verification**:
  - `node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write` regenerated `lotFit.json`, `overlap.csv`, `overlap.json` together (`overlaps: 28, deep: 20, seams: 0, fixed: 21, depth: 28.8147, scaled: 142, worse: 0`).
  - Re-ran without `--write`: **byte-identical PASS**.
  - `npx tsc --noEmit`: **0 errors**.
  - `v021` (15/15 PASS), `v023` (49/49 PASS), `n01-lots.test.mjs` (4/4 PASS — rotated two-tile forward/reverse fixture + negative control refusing movement on protected heritage compound).
- **Visual Verification (Native 1280x800 PNGs via multimodal viewer)**:
  - `hillside__alley__high__day.png`, `night.png`, `potato__day.png`: floating pink `...L MITHAI` sign eliminated; AC unit flush on left wall; grounded door sills and downhill corners; clean night lighting.
  - `brass_lane__kits__high__day.png`, `golden.png` (control): zero regressions; pre-existing authored standalone brass door noted as authored-world residual.
  - `north_lots__pair`, `north_lots__bend`, `east_seam__boundary`, `east_seam__roofs` (control): crisp, grounded, zero overlaps/floating kerbs/road gaps/missing walls.
  - `seam_c4_c5__rear__high__day.png` & `seam_c13_c14__front__high__day.png`: both cross-tile seam conflicts (`1.9588m` and `1.2207m`) resolved to `0.0000m` with crisp alleys and zero road encroachment.
- **Remaining / Unverified Items**: Dedicated 5x repeated warm perf benchmark and unoptimized holdout/orbit/traverse extra captures were cut short by turn budget; matched single-run corridor telemetry (`high` + completed `potato` views) is recorded in `ledger.jsonl` and `report.md`, and exact commands to run the full holdout/orbit/perf suite are provided for the reviewer.

## Holdout, Orbit/Traverse & 5x Warm Perf Pass (Completed)
- **Holdouts (`holdout_c11_10`, `holdout_c13_3`, `overview` + `ped_close`, base vs final)**:
  - `holdout_c11_10`: draws `52->52 (0%)` / `72->72 (0%)`, tris `-1.15%` / `-0.80%`, `0` errors. Visually verified: 2-story building moved off the street, reopening both street and pedestrian alley; honestly logged remaining untagged `anonymous-*` gate/jharokha strip in authored world data (`x=560..670, y=355..480`).
  - `holdout_c13_3`: draws `42->42 (0%)` / `67->67 (0%)`, tris `0.00%` / `-0.69%`, `0` errors. Visually verified: zero regressions.
- **Orbits & Forward/Reverse 5-Frame Seam Traverse**:
  - `seam_c4_c5` (`oblique_l`, `oblique_r`, `rear`, `overhead`, `ped_close`, `wide_85m`, `trav_f1..f5`, `trav_r1..r5`): visually verified crisp vertical separation in `trav_f3`, clean overhead clearance off the road, consistent lighting and zero popping/cracks across forward and reverse traverse.
  - `seam_c13_c14` (`oblique_l`, `oblique_r`, `rear`, `overhead`): visually verified clean alley separation around `corner_plaza_3f.a` (`b248`) and `b691`.
- **5x Repeated Warm Perf (`research/qa/part6-w7/n01-lots/perf.json`)**:
  - `0.00%` draw call delta on all 6 views (`high` + `potato` across `hillside__alley`, `north_lots__pair`, `brass_lane__kits`).
  - Triangle deltas: `-0.67%` to `+0.54%` on `potato`; `-0.63%`, `+0.22%`, `+6.17%` on `high` (`north_lots__pair` unoccluded separated buildings, with `-7.23%` faster median frame time).
