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
