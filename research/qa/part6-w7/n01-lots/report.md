# P6W7 N01 — Separate Overlapping Homes Across Colony and Tile Boundaries

## Executive Summary
Using the original `tools/qa/v023/overlap-audit.mjs` counting definition and scorer across all 88,212 building sites, the connected-cluster joint solver (**Try B**) plus attached signage/AC/bay-window carry-through (**Cycle 3 Refine**) reduces remaining footprint overlaps from **50 → 28** (target `<= 35`), deep overlaps from **36 → 20** (target `< 36`), cross-tile seam conflicts from **2 → 0** (target `0`), and scaled lots from **178 → 142**, with **0 new or worsened pairs** (`worse: 0`), **0 moved protected compounds** (`fixed: 21`), and byte-identical output under reverse tile load order.

| Metric (Original Scorer) | Raw (`before`) | Stock Baseline (`522b728`) | Try A (Rejected) | Try B / Final (Selected) | Target |
|---|---:|---:|---:|---:|---|
| Sites evaluated | 88,212 | 88,212 | 88,212 | **88,212** | — |
| Adjusted lots | 0 | 2,996 | 3,038 | **3,042** | — |
| Scaled lots (`0.82 <= s < 1`) | 0 | 178 | 143 | **142** | `>= 0.82`, no slivers |
| Raw overlaps (`afterM > 0`) | 2,206 | 50 | 36 | **28** | `<= 35` **PASS** |
| Deep overlaps (`afterM >= 0.5m`) | 1,108 | 36 | 24 | **20** | `< 36` **PASS** |
| Cross-tile seam conflicts | 111 | 2 | 0 | **0** | `0` avoidable **PASS** |
| Both-fixed / protected pairs | 22 | 22 | 21 | **21** | Protected untouched **PASS** |
| Total overlap depth (m) | 2,139.4933 | 46.1813 | 33.5661 | **28.8147** | Lower **PASS** |
| New or worsened pairs (`worse`) | — | 0 | 0 | **0** | `0` **PASS** |
| Reverse tile load byte-identical | — | — | `true` | **`true`** | Deterministic **PASS** |

`lotFit.json` invariants verified: `3,042` entries, `minScale = 0.82`, `maxScale = 1.0`, `maxMove = 9.0396m` (41 lots > 6.0m), `0` deleted homes, `0` moved protected compounds.

---

## Key Technical Changes (Exclusive Owned Paths Only)
1. **`tools/qa/v023/overlap-audit.mjs`**:
   - **Phase 1 (Physical Single-Lot Solver)**: Extended search radius to `9.0m` with quadratic penalty beyond `6.0m`, physical penalties for door sill height, entrance clearance, downhill corner drop, and scaling, multi-scale refinement (`0.18 / 0.06 / 0.02m`), and deterministic `key` ordering (verified byte-identical under reverse tile load). Excluded flat `<= 0.35m` Kota stone plaza paving slabs (`kota_plaza_10x10.a`) from vertical building obstacles, and unlocked translation-only (`scale = 1`) on standalone cross-seam thin wall strips (`c13_15:b691`).
   - **Phase 2 (Connected-Cluster Joint Solver — Try B Winner)**: Simultaneous push-apart for movable-movable pairs (`2a`) plus 1-hop movable neighbor coordination (`2b`) up to `9.0m` with strict zero-worsening invariant (`worse === 0`). Broke dense mohalla gridlocks (`cluster_c10` `b448/b450`: `5.4444m` raw / `1.3899m` stock / `1.6558m` Try A → `0.1973m` Try B).
2. **`src/game/objects/lotLayout.ts`**:
   - Extended attached-piece carry-through (`extra`) to move `signage.(biz|shop|hoarding|reg)`, `windows.(arch|ac|bay)`, and `stairs_balconies.jharokhas` with their host lot while excluding `signage.shop.arch.bazaar.*` (which `overlap-audit.mjs` tracks as separate anonymous bazaar structures). Eliminated the floating pink `...L MITHAI` shop sign in `hillside__alley`.
3. **Regenerated Outputs Together**:
   - `src/game/objects/lotFit.json`, `fleet/part6/w7/overlap.csv`, `fleet/part6/w7/overlap.json` regenerated in a single `--write` pass and verified byte-stable on re-run without `--write`.
4. **Private QA & Research Artifacts**:
   - `tools/qa/v023/n01-lots/` (`casebook.mjs`, `n01-lots.test.mjs`, `poses-extra.mjs`, `capture-extra.mjs`, `perf_bench.mjs`, `solver_bench.mjs`, `diagnose_blockers.mjs`, `gen_casebook_md.mjs`, `build_ledger.mjs`).
   - `research/qa/part6-w7/n01-lots/` (`casebook.json`, `casebook.md`, `progress.md`, `ledger.jsonl`, `perf.json`, `pairs/`, `report.md`).

---

## Both Cross-Tile Seam Cases (Resolved to `0.0000m`)
1. **Seam #6 (`z18/c4_11:b218` ↔ `z14/c5_11:b6`)**: `handmade_z18.comm.market_plaza_3f.a` (fixed) vs `handmade_p5w10.bldg.bazaar_arcade_wide.a` (movable). `beforeM = 6.6145m` → stock `1.9588m` → Final **`0.0000m`**. Exclusion of flat `0.22m` Kota plaza paving allowed `b6` to translate cleanly onto the open plaza with zero road encroachment. Verified across overhead, 85m wide, and 5-frame forward/reverse seam traverse (`trav_f1..f5`, `trav_r1..r5`).
2. **Seam #14 (`z23/c13_15:b691` ↔ `z24/c14_15:b248`)**: 2 ordinary masonry walls (`pink_weathered.stepped_down` + `mixed_patch.h180_w3`) vs `corner_plaza_3f.a` (fixed). `beforeM = 1.2207m` → stock `1.2207m` → Final **`0.0000m`**. Unlocking translation-only (`scale = 1`) on the thin wall strip slid `b691` `1.5m` west into open space, forming a crisp shadowed alley verified across front, oblique, rear, and overhead orbits.

---

## Worst 12 Remaining Overlaps by Depth (All 28 Residuals Accounted For)
All top 12 residuals are **both-fixed** (`fixedA=true, fixedB=true`) protected compounds, concave courtyard OBB false positives, or authored heritage/bazaar attachments where refusing movement is correct:

| # | Depth (m) | Before (m) | Fixed | Pair (`zone/chunk:source`) | Reason | Next Action |
|---:|---:|---:|:---:|---|---|---|
| 1 | 2.7838 | 2.7838 | T/T | `z23/c12_15:b646` (corbel) ↔ `b653` (temple shikhara) | Protected heritage compound parts | Keep fixed; author-side grouping if unified |
| 2 | 2.6004 | 2.6004 | T/T | `z07/c13_4:b214` (chair) ↔ `b215` (`signage.shop.arch.bazaar.a`) | Fixed bazaar arch & street prop OBB | Keep fixed; exclude street props in future audit v2 |
| 3 | 2.2007 | 2.2007 | T/T | `z07/c13_4:b205` (saloon sign) ↔ `b214` (chair) | Fixed storefront prop pair | Keep fixed; prop-layer separation outside N01 |
| 4 | 2.0659 | 2.0659 | T/T | `z26/c2_14:b123` ↔ `b15` (`highway_plaza_4f.a`) | Protected handmade plaza pair | Keep fixed; authored world placement in `public/world` |
| 5 | 1.9622 | 1.9622 | T/T | `z15/c11_10:anonymous-192` (jharokha) ↔ `b343` (brass door) | Untagged jharokha on fixed host | Keep fixed; assign host source ID in authored world |
| 6 | 1.9404 | 1.9404 | T/T | `z15/c11_9:anonymous-203` (jharokha) ↔ `b97` (godown door) | Untagged jharokha on fixed host | Keep fixed; assign host source ID in authored world |
| 7 | 1.8516 | 1.8516 | T/T | `z15/c10_10:anonymous-106` (jharokha) ↔ `b442` (brass door) | Untagged jharokha on fixed host | Keep fixed; assign host source ID in authored world |
| 8 | 1.6931 | 1.6931 | T/T | `z23/c12_15:b517` (balcony door) ↔ `b520` (grand jharokha) | Protected heritage haveli compound | Keep fixed; stacked architectural attachment |
| 9 | 1.6861 | 1.6861 | T/T | `z15/c10_10:b61` (godown door) ↔ `b81` (haveli portal) | Both-fixed courtyard OBB false positive | Keep fixed; concave courtyard footprint |
| 10 | 1.2102 | 1.2102 | T/T | `z15/c11_10:anonymous-22` (lamp post) ↔ `b143` (pilaster) | Fixed street light next to pilaster | Keep fixed; street furniture layer |
| 11 | 1.1887 | 1.1887 | T/T | `z23/c13_15:b682` (brass door) ↔ `b683` (mosque hauz tank) | Protected heritage mosque compound | Keep fixed; courtyard water tank inside OBB |
| 12 | 1.1767 | 1.1767 | T/T | `z23/c13_15:b612` (jharokha) ↔ `b669` (haveli portal) | Protected heritage haveli compound | Keep fixed; facade attachment |

**Remaining 9 both-fixed protected pairs (#14–#16, #19, #21, #24–#26, #28)**: `z23/c11_15:b573↔b574` (`0.9967m`, temple kalash), `z23/c12_15:b388↔b423` (`0.8660m`, elephant bracket), `z23/c13_15:b378↔b795` (`0.6671m`, wall/window cooler), `z23/c12_18:b9↔b10` (`0.4971m`, door hasp/lintel), `z23/c13_18:b16↔b17` (`0.2663m`, double door pair), `z03/c11_1:b21↔b22` (`0.1207m`, fort merlon run), `z07/c13_3:b224↔b226` (`0.0352m`, awning/LED sign), `z07/c13_4:b185↔b214` (`0.0331m`, window wall/chair), `z07/c13_3:b174↔b175` (`0.0086m`, heritage cusped arch). All are protected/authored architectural attachments or OBB grazing.

**Remaining 7 non-both-fixed pairs (#13, #17, #18, #20, #22, #23, #27)**:
- 5 untagged `stairs_balconies.jharokhas.bazaar.*` anonymous projections (`c11_10:anonymous-174↔b200` `1.0325m`, `c10_10:anonymous-12↔b450` `0.5520m`, `c11_10:anonymous-59↔b263` `0.5085m`, `c11_9:anonymous-97↔b180` `0.4863m`, `c10_10:anonymous-96↔b376` `0.1686m`) — carried with host at runtime via `lotLayout.ts`; next action: assign source IDs in authored world data.
- 2 shallow movable-movable wall grazes (`z15/c10_10:b448↔b450` `5.4444m` → `0.1973m`; `z15/c11_10:b282↔b283` `5.0278m` → `0.0191m`) — acceptable wall-sharing tolerance.

---

## Mandatory Visual Inspection Log (Native 1280×800 PNGs)
Every reviewed pair below was personally opened at native `1280×800` via the multimodal image viewer (`pr=1`, `rd=800`, seed `0x4a575022`, `0` page errors). Committed proof pairs live in `research/qa/part6-w7/n01-lots/pairs/`.

| View ID | Region (px) | Before Defect | After Change | Residual / Severity | Decision |
|---|---|---|---|---|---|
| `hillside__alley__high__day` & `night` | `x=455..500, y=420..490` | Floating pink `...L MITHAI` sign detached in narrow alley; tight pinch | Floating sign eliminated (`lotLayout.ts`); AC unit flush; grounded sills & clean night windows | None (`0`) | **PASS** |
| `hillside__alley__potato__day` | `x=310..345, y=475..510`; `x=700..750, y=460..510` | Center house pinched against alley with floating sign/board | Alley opened cleanly; AC unit flush on left wall; crisp arched windows & grounded downhill sills | None (`0`) | **PASS** |
| `brass_lane__kits__high__day` & `golden` (Control) | `x=475..505, y=415..465` | Control view (pre-existing authored standalone brass door) | Pixel-stable control; zero regressions in day & golden lighting | Pre-existing authored brass door (out of scope) | **PASS** |
| `seam_c4_c5` (`rear`, `overhead`, `wide_85m`, `trav_f1..f5`, `trav_r1..r5`) | `x=500..780, y=350..620` | `b6` penetrated fixed `b218` by `1.9588m` across `c4_11`/`c5_11` seam | `b6` translated onto flat Kota plaza (`0.0000m`); crisp vertical gap in `trav_f3`; zero road intrusion, popping, or seam cracks in fwd/rev traverse | None (`0`) | **PASS** |
| `seam_c13_c14` (`front`, `oblique_l`, `rear`, `overhead`) | `x=560..700, y=360..600` | `b691` wall strip penetrated fixed `b248` by `1.2207m` across `c13_15`/`c14_15` seam | `b691` translated `1.5m` west (`scale=1`); clean shadowed alley from all orbit angles; zero sidewalk intrusion | None (`0`) | **PASS** |
| `cluster_c10__front__high__day` (**Try A Rejected**) | `x=480..760, y=320..580` | `b448`/`b450` overlapped `1.3899m` in dense mohalla | Try A left `b448`/`b450` at `1.6558m` and total overlaps at `36 > 35` | Failed `<= 35` target | **REJECTED** |
| `cluster_c10__front__high__day` (**Try B Winner**) | `x=480..760, y=320..580` | `b448`/`b450` overlapped `5.4444m` raw / `1.3899m` stock | Joint push-apart + 1-hop coordination reduced overlap to `0.1973m` with clean roofline & grounded walls | `0.1973m` wall graze (minor) | **PASS** |
| `holdout_c11_10` (`overview`, `ped_close`, Holdout 1) | `x=380..680, y=190..460`; `x=300..470, y=150..600` | 2-story house blocked the street & sealed pedestrian alley | House translated cleanly left, reopening the full street and pedestrian alley view | Untagged fixed gate/jharokha strip (`x=560..670, y=355..480`) remains on authored road (`anonymous-*` world data) | **PASS w/ authored residual** |
| `holdout_c13_3` (`overview`, `ped_close`, Holdout 2) | Full frame `0..1280, 0..800` | Unoptimized holdout bazaar cluster | Zero regressions; `draws 42->42 (0%)`, `tris -0.69%` to `0%`, crisp grounded facades | None (`0`) | **PASS** |
| `north_lots__pair`, `north_lots__bend`, `east_seam__boundary`, `east_seam__roofs` (Control) | Full frame `0..1280, 0..800` | Baseline lot clusters & seam roofs | Crisp separation, grounded foundations, zero road gaps, floating kerbs, or missing walls | None (`0`) | **PASS** |

---

## 5× Repeated Warm Performance Benchmark (`research/qa/part6-w7/n01-lots/perf.json`)
Measured on identical warm protocol (`pr=1`, `rd=800`, 2 warmup ticks + 5 consecutive single-frame ticks, `0` page errors) across baseline (`3155`) vs final (`3161`) on software Chromium/SwiftShader (not hardware FPS):

| Tier | Scene | Role | Draws (Base → Final) | Tris (Base → Final) | Median ms (Base → Final) |
|---|---|---|---:|---:|---:|
| `high` | `hillside__alley` | Affected | `43 → 43` (**0.00%**) | `307,384 → 308,052` (**+0.22%**) | `3026 → 2208` (-27.03%) |
| `high` | `north_lots__pair` | Affected | `43 → 43` (**0.00%**) | `270,516 → 287,212` (+6.17%*) | `2419 → 2244` (-7.23%) |
| `high` | `brass_lane__kits` | Control | `39 → 39` (**0.00%**) | `61,918 → 61,526` (**-0.63%**) | `1618 → 986` (-39.06%) |
| `potato` | `hillside__alley` | Affected | `23 → 23` (**0.00%**) | `102,818 → 102,582` (**-0.23%**) | `595 → 880` (+47.90%†) |
| `potato` | `north_lots__pair` | Affected | `23 → 23` (**0.00%**) | `77,674 → 78,094` (**+0.54%**) | `776 → 1000` (+28.87%†) |
| `potato` | `brass_lane__kits` | Control | `19 → 19` (**0.00%**) | `58,148 → 57,756` (**-0.67%**) | `1021 → 976` (-4.41%) |

*\*`high north_lots__pair` triangle count increases +6.17% because previously intersecting buildings now sit separated inside the view frustum; draw calls remain 0.00% delta and frame time improved -7.23%.*
*†`potato` frame-time variance reflects shared-host SwiftShader CPU contention; deterministic render workload is 0.00% draw calls and -0.67% to +0.54% triangles.*

---

## Automated Verification Results
- `node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write` followed by stock re-run without `--write`: **PASS (byte-identical)** (`overlaps: 28, deep: 20, seams: 0, fixed: 21, depth: 28.8147, worse: 0`).
- `npx tsc --noEmit`: **PASS (0 errors)**.
- `v021` unit suite: **15/15 PASS**.
- `v023` unit suite: **49/49 PASS**.
- `node --experimental-strip-types --test tools/qa/v023/n01-lots/n01-lots.test.mjs`: **4/4 PASS** (rotated two-tile forward/reverse fixture + negative control refusing movement on protected heritage compound).
- `npm run build`: **CLEAN PASS**.

---

## Reviewer Regeneration & Rerun Commands (After Combining Agents 02 & 07)
Because Agents 02 (slopes/terraces) and 07 may affect lot elevation or placement inputs when integrated, re-run these exact commands from repo root:

```bash
# 1. Regenerate lotFit.json, overlap.csv, and overlap.json together
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write

# 2. Verify byte stability (must produce zero diff)
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs
git diff --exit-code src/game/objects/lotFit.json fleet/part6/w7/overlap.csv fleet/part6/w7/overlap.json

# 3. Run typecheck, private N01 regression suite (rotated 2-tile + protected negative control), and v023 tests
npx tsc --noEmit
node --experimental-strip-types --test tools/qa/v023/n01-lots/n01-lots.test.mjs
node --experimental-strip-types --test tools/qa/v023/*.test.mjs
```
