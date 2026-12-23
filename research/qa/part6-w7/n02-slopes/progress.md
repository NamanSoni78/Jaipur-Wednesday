# P6W7 N02 · Progress Log — Rebuild hillside houses, entrances and roof support

**Branch:** `neon/n02-slopes`
**Base pin:** `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`)
**Renderer backend:** Chromium `/usr/bin/chromium` headless, ANGLE SwiftShader, 1280×800, PR=1, RD=800, fixed seed `0x4a575022`, `BASE=http://127.0.0.2:3155` (loopback alias used due to managed Chrome policy blocking `127.0.0.1`/`localhost`).

## Vision Verification Proof
- **Baseline frame inspected:** `hillside__terraces__high__day.png` (`89e094b7caa641f4a7746a3e6eccee5ec1d2b866b98634df84d7f748c4437aad`, 1280×800, 42 draws, 289,390 tris, 0 page errors).
- **Three visible landmarks & screen positions:**
  1. **Top-right (`x=0.68..0.95, y=0.00..0.40`):** Tall 3-storey salmon-pink arched building on grass hillside — visibly open to the sky at top and diagonally intersected by terrain at bottom.
  2. **Bottom-center (`x=0.50..0.68, y=0.78..1.00`):** Red/sandstone terrace house with a rooftop bamboo clothesline holding four colored cloths (orange, beige, dark blue, red).
  3. **Mid-left (`x=0.00..0.28, y=0.18..0.75`):** Diagonal paved street with kerb, two pedestrians (orange and teal shirts), and a cyclist/rickshaw.
- **Additional visible baseline defects:** Floating/protruding white-and-orange sign at center-right (`x=0.67, y=0.33`) and on bottom-left roof edge (`x=0.25, y=0.90`).

## Baseline Audit (`522b72841e5d2fe87a9031f606bce516aa618b35`)
- **400-chunk `map-audit.mjs`:** `shells=1564` (1401 flat + 163 slope), `strips=12`, `doors=1564`, `roofs=1416`, `fixtures=656`, `mounted=166`, `boxes=7031`.
- **Unchanged `overlap-audit.mjs`:** `sites=88212`, `adjusted=2996`, `scaled=178`, `after: { overlaps: 50, deep: 36, seams: 2, fixed: 22, depth: 46.1813 }`, `worse: 0`.
- **Independent post-`applyLayout` door threshold audit (`n=1564`):**
  - Median `|err| = 0.0400 m`, p95 `= 0.1697 m`, p99 `= 0.3787 m`, worst `= 0.6436 m` (`z15/c10_10 id=103`, `-0.644 m` buried).
  - **108 doors (6.9%) exceed `0.15 m`** (104 buried `<-0.15 m`, 2 floating `>+0.15 m`; 98 already `>0.15 m` before `applyLayout`, 10 pushed to `0.152..0.169 m` by `applyLayout` deadband).
  - Affected chunks: `z15/c11_9` (37), `z15/c11_10` (27), `z15/c10_10` (26), `z15/c10_9` (14), `z15/c10_8` (3), `z15/c11_8` (1).
- **Rejected real hillside kits:**
  - `z15/c10_10 id=185` (39 parts, 3-storey hillside house right in `hillside__saddle`, `relief=6.72 m`, `inPlan=false`): rejected by `base - min(heights) > 5.2` (`drop = 5.63 m` because uphill door sits at 84.06 m and downhill corner at 78.34 m).
  - 4 `stack_check` kits (`z15/c10_10 155, 114`, `z15/c11_9 98, 146`): pillar stacks taller than surviving panel count (`levels` only counted panels, ignoring posts).
  - 41 `part_bounds_outlier` kits: 100% caused by doors placed 2.06–4.24 m outside wall plane (some are `inPlan=true` and must preserve `lotFit.json` center guards).
- **Existing tests:** `v021` 15/15 pass, `v023` 49/49 pass, `tsc --noEmit` exit 0.

## Planned Experiments
- **Baseline capture:** Capture affected corridor cameras (`hillside`, `ward15`, `brass_lane`) on `high` and `potato`, plus canonical controls and custom close-up orbit/holdout poses.
- **Try A (Door-referenced vertical leveling & seating + downhill foundation drop alignment):**
  - Hypothesis: Computing the seated door plane `(u, v)` and exact seated `threshold = grade(q.x, q.z)` BEFORE solving `base` and `rise`—and anchoring `base` to `threshold` on both moderate-slope ("flat") and steep-slope kits while aligning the downhill foundation drop cap with the `7.5 m` relief envelope—will cut `>0.15 m` threshold errors from 108 to near-zero (aiming for `≤0.15 m` on all repaired accessible entrances), recover `z15/c10_10 id=185`, and preserve 100% of `lotFit.json` XY center guards (`0` stale plan rows).
- **Try B (Robust panel-stack consensus + alternate uphill/downhill foundation depths + pillar-aware storey inference):**
  - Hypothesis: Replacing single-column floor/offset inference with a robust consensus of valid panel stacks (checking both door-referenced courses and median/consensus course heights, plus pillar-aware level bounds and 9-point perimeter foundation sampling for mid-edge dips) will improve storey alignment on missing-column/steep kits and recover additional valid `inPlan=false` shells without widening slope tolerances or breaking `lotFit.json` / `overlap-audit.mjs`.
- **Refine & Holdout:** Visual inspection of A vs B, fix worst remaining defect, test two unoptimized holdout sites (`z15/c10_9` and `z15/c11_9`/`z15/c11_10`), orbit 3+ houses from downhill/uphill/overhead, forward/reverse traverse, and 5× warm perf repeats.

## Try A — Door-referenced leveling, 9-point perimeter sampling, 6.8 m slope drop cap
- **Build SHA / Diff:** `522b72841e5d2fe87a9031f606bce516aa618b35` + Try A in `src/game/objects/terraces.ts`
- **Offline 400-chunk results:**
  - `shells=1565` (+1 newly recovered: `z15/c10_10 id=185`), `doors=1565`, `boxes=7036` (+5 for `id=185`).
  - Post-`applyLayout` door threshold errors (`n=1565`): `median=0.0400 m`, `p95=0.0718 m`, `p99=0.1299 m`, `worst=0.1690 m`, **`>0.15 m: 7 (0.4%)`** (down from 108 / 6.9%), **`>0.30 m: 0`** (down from 30).
  - Unsupported downhill corners: `0`, low/buried roofs: `0`.
  - `lotFit.json` plan guards: `2996/2996` preserved (`0` missed).
  - `overlap-audit.mjs`: improved `50 → 49` overlaps (`depth 46.1813 → 46.0127`, `worse: 0`).
  - Tests: `tsc --noEmit` exit 0; `terraces.test.mjs` + `lot-layout.test.mjs` + `n02-slopes.test.mjs` 14/14 pass.
- **Visual inspection (Try A vs Baseline, `potato` `day`):**
  - `hillside__terraces__potato__day.png` (`89363551...`, 21 draws, 77,788 tris, 0 err): Top-right `z15/c10_10 id=185` (`x=0.68..0.98, y=0.00..0.38`) transformed from open-to-the-sky stepped columns into a solid, level 3-storey Jaipur house with continuous foundation and roof enclosure.
  - `hillside__saddle__potato__day.png` (`baf61837...`, 21 draws, 73,100 tris, 0 err): No regressions on neighboring houses; hillside roofs and walls remain crisp and grounded.
- **Remaining defect in Try A:** 7 `moved=true` doors still land at `-0.152..-0.169 m` (just over the `≤ 0.15 m` target) because `-0.04 m` sill embedment stacks with `lotLayout.ts`'s `0.14 m` vertical deadband. Also uses fixed `2.2 m` pitch and fixed `0.42 m` slope foundation embedment instead of panel-stack consensus pitch and slope-proportional foundation depth.
- **Next action:** Implement and test **Try B** (robust panel-stack consensus pitch + consensus floor fallback for roof-only shells + slope-proportional downhill foundation embedment + `-0.015 m` flush sill embedment), plus capture a **Rejected Attempt** (consensus-only without door-plane pre-seating) to prove why door-plane pre-seating is necessary.

## Try B (Final) — Robust panel-stack consensus pitch & floor fallback, relief-scaled downhill foundation, flush -0.015 m sill
- **Changes over Try A (`src/game/objects/terraces.ts`):**
  1. Compute robust median inter-panel `pitch` clamped `[1.85, 2.55]` (fallback `2.2 m`) from observed multi-panel stacks for slope course inference and stack spacing checks.
  2. Compare door-referenced `threshold` against course-0 panel-stack consensus `stackGround` (`datum + clamp(median(p.y - grade), -0.35, 0.35)`): accessible door governs when present; roof-only shells anchor to `stackGround`.
  3. Relief-scaled downhill foundation embedment: `slope ? clamp(0.36 + relief * 0.08, 0.42, 0.78) : clamp(0.32 + relief * 0.04, 0.32, 0.44)`.
  4. Flush sill embedment `-0.015 m` (was `-0.04 m`).
- **Offline 400-chunk results:**
  - `shells=1565` (+1: `z15/c10_10 id=185`), `strips=12`, `doors=1565`, `roofs=1417`, `fixtures=657`, `mounted=167`, `boxes=7036`.
  - Pre-`applyLayout` door threshold errors (`n=1565`): `1565/1565 (100.0%)` within `≤ 0.15 m` (`median = 0.0150 m`).
  - Post-`applyLayout` door threshold errors (`n=1565`): `median = 0.0150 m`, `p95 = 0.0543 m`, `p99 = 0.1078 m`, `worst = 0.1655 m` (`z15/c10_10 id=420`, moved 3.3 m by `lotLayout.ts`), **`>0.15 m: 1 (0.06%)`** (down from 108 in baseline and 7 in Try A), **`>0.30 m: 0`** (down from 30).
  - Unsupported downhill corners: `0`, low/buried roofs: `0`, `lotFit.json` plan guards preserved: `2996/2996 (100%)`.
  - `overlap-audit.mjs`: improved `overlaps: 50 → 49`, `depth: 46.1813 → 46.0127`, `worse: 0`.
  - Tests: `tsc --noEmit` exit 0; `npm run build` exit 0; `v021` (15) + `v023` (49) + `n02-slopes` (4) = **68/68 pass**.
- **Visual & Perf Verification (Complete):**
  - Personally inspected all **15 native 1280×800 before/after pairs** (`high` + `potato`, `day`/`golden`/`night`) across 5 real houses (`z15/c10_10 id=185, 194, 196`, Holdout 1 `z15/c11_9 id=474`, Holdout 2 `z15/c10_9 id=124`), 2 canonical controls (`ramganj__shop_ne` night, `nahargarh__palace_landing` golden), 5+5 forward/reverse boundary traverse frames across `z15/c10_10 ↔ z15/c10_9`, and 2 intermediate Try A comparisons.
  - 5× warm perf repeats (`potato`, `BENCH=1 REPEATS=5`):
    - `hillside__terraces`: draws `21 → 21 (+0.0%)`, tris `77,752 → 77,788 (+0.05%)`, median `3,041 → 3,311 ms/f (+8.9%)`.
    - `brass_lane__kits`: draws `21 → 21 (+0.0%)`, tris `79,534 → 79,414 (-0.15%)`, median `3,703 → 3,640 ms/f (-1.7%)`.
    - `ramganj__shop_ne` (control): draws `40 → 40 (+0.0%)`, tris `241,968 → 241,968 (+0.0%)`, median `5,081 → 5,171 ms/f (+1.8%)`.
- **Decision:** Keep **Try B** as final candidate; archive evidence, write `report.md`, push `neon/n02-slopes`, open draft PR targeting `plan6/w7`.

---

## Experiment 3 — Try C (Facade Attachment Polish + Expanded `high`-Preset Visual Proof)
- **Date:** 2026-12-23
- **Base SHA:** `7ac062edd55c2f7fe4f1206c0acd5dcb3167c795` (Try B)
- **Hypothesis:** Visual inspection of Try B's `hillside__h185_overhead__high__day.png` exposed an untagged (`source === 0`) white AC unit (`windows.ac.drip.pipe`) floating detached in the grass (`x=0.39, y=0.71`, `4.01 m` below its lifted host wall panel). Scanning all 400 chunks showed `88` untagged `windows.ac.*`, `8` `windows.bay.*`, and `41` `stairs_balconies.jharokhas.*` (36 of which `lotLayout.ts` already tracks when within `0.35 m` of the wall face) were missed by `terraces.ts` line 360. Expanding the untagged mount filter to `/^(windows\.(arch|ac|bay)|stairs_balconies\.jharokhas)\./` (with existing `0.23 * box[2]` wall seating and `target.lift` elevation propagation) should seat all 137 facade attachments cleanly with zero guard or overlap regressions.
- **Regression test added first:** `n02-slopes.test.mjs` test #5 (`windows.ac.drip.pipe` on `z15/c10_10 id=185`) — confirmed RED (`y=82.26`) before Try C, GREEN (`y>85.5, x>269.1`) after Try C.
- **Results:**
  - `map-audit.mjs` (400 chunks): `mounted: 166 (base) → 167 (Try B) → 304 (Try C, +137)`. All other counts preserved (`shells=1565`, `strips=12`, `doors=1565`, `roofs=1417`, `fixtures=657`, `boxes=7036`).
  - Door errors unchanged (`pre-applyLayout >0.15 m: 0/1565`, `post-applyLayout >0.15 m: 1/1565`, `median=0.0150 m`, `p95=0.0543 m`, `worst=0.1655 m`), `0` unsupported corners, `0` buried roofs, `2996/2996` `lotFit.json` guards preserved, `overlap-audit.mjs` `worse=0`.
  - Tests: `tsc --noEmit` exit 0; `npm run build` exit 0; **69/69 unit & regression tests pass**.
  - **Expanded `high`-preset visual verification (personally inspected via multimodal viewer):**
    - `hillside__h185_overhead__high__day` (Try B archived to `frames/intermediate/tryb__hillside__h185_overhead__high__day.png` vs Try C final): white AC unit lifted from grass shadow `(0.39, 0.71)` and seated flush on the 2nd-storey west wall `(0.38, 0.62)`.
    - `hillside__terraces__high__day`, `golden`, `night`: complete 3-storey `id=185` across all 3 lighting slots, detached AC unit gone from grass, zero light leaks.
    - `brass_lane__h474_door__high__day` (Holdout 1): blue double doors lifted from `-0.536 m` buried to `-0.015 m` flush with brass kickplates uncovered.
    - `holdout_c10_9__h124_door__high__day` (Holdout 2): sliding veranda doors lifted from `-0.511 m` buried to `-0.015 m` flush with continuous downhill masonry core.
    - `ramganj__shop_ne__high__night` (Control 1) & `nahargarh__palace_landing__high__golden` (Control 2): exact pixel and draw/tri parity (`77 / 652,714` and `66 / 318,809`).
- **Decision:** Keep **Try C** as final candidate; commit & push to `neon/n02-slopes` and update Draft PR #135.
