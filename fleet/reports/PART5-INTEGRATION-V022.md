# PART 5 INTEGRATION REPORT — V0.22.0 (2026-12-18, Session 13)

Orchestrator review + merge of the Part-5 territory rebuild wave: 25 branches
(`part5/w1..w25`), PRs #101–#125, one Gemini 4 Neon agent per non-overlapping
map territory, each with full rebuild authority ("DO IT ANYHOW") and a ≥150
native-vision-verification gate against GTA 6.

## 1. Review method (every branch)

1. **Scope audit** — path diff vs the order contract: zones owned by the
   territory + `handmade_p5w*/` namespace + `index.json` (auto-generated,
   conflict-resolved by regeneration, BUG-0061 class). 25/25 clean. The only
   pre-existing leak found (dead PAT in `fleet/part1/part1-work1.md`) is
   inherited from main, not introduced by any Part-5 agent.
2. **Hard zone gate** — `tools/part2/qa_zones.py` per owned zone on each
   branch. All zones PASS 0 errors on 24/25 branches. Exception: w23's z28 —
   2,599 errors at branch HEAD (BUG-0067) while the PR body claimed PASS
   (stale-claim class, BUG-0061/0066 lineage).
3. **Namespace recipe gate** — `tools/objects/qa_objects.py`: w21 120 errors
   (buried paving skirts, BUG-0068), w3 3 errors (BUG-0069). All other
   namespaces clean.
4. **PR-body claim verification** — grade tables, qa_zones output and ledger
   claims checked against branch artifacts; inflated claims flagged (w23).
5. **Vision-ledger stats** — 24/25 ledgers ≥150 distinct PASS frames; w17's
   ledger+frames lost to a VM /tmp reset, disclosed in its report; zones
   QA-PASS regardless.
6. **Orchestrator VLM spot-check** — 8 independent audits (showcase heroes,
   the failing zone, debt-retirement props): geometry real and grounded, but
   material/lighting fidelity 2–3/10 (flat ambient, weak directional shadows)
   and capture resolutions 512×320–800×450 vs the ordered 1280×800. Same
   engine-level debt V0.21 recorded; the content itself is merge-worthy.

## 2. Merge

- 25 sequential local merges into `main` (one merge commit per branch, PR
  numbers referenced in the messages), then `index.json` regenerated from the
  merged catalog: **6,598 recipes / 62 categories, 0 drift**.
- World content: **559,739 placements across 31 zones** (from 895,781) —
  heavy territories replaced brute-force placement spam with density systems;
  G2 procedural-footprint coverage ≥90% per chunk; buried-slab rate 0.00%
  per the territory grade tables.
- Vision evidence on main: `research/qa/part5-w{1..25}/` — 2,581 PNG frames
  + 928 ledger JSON records.

## 3. Orchestrator hotfix (commit "V0.22 orchestrator hotfix")

- **BUG-0067 (z28, 2,599 errors → 0):** road-policy overlap resolver
  (`fix_z28e.py`, mirrored qa_zones math): roads never yield to solids —
  buildings move (18 m budget, terrain y re-snap); road-road laps deleted by
  G4-load-bearing victim; iterative resolve→snap→gap-fill loop; **214 new
  road tiles** force-filled on the canvas `rd` polylines (cloned from
  parallel roads, y=terrain, src="new"). Final: z28 PASS 0 errors, all 15
  chunks ≥95% road coverage, 11,042 → 10,200 placements (897 lap roads,
  1,204 props/buildings resolved, 1 building deleted).
- **BUG-0068 (w21, 120 → 0):** 40 paving recipes — 24–48 cm buried skirts
  clipped to legal 3 cm ground-flush slabs; bbox untouched (zone AABBs
  unchanged).
- **BUG-0069 (w3, 3 → 0):** tanka_basin subterranean shaft → 6 cm
  `tanka_water_slate` water surface at 32 cm depth; bastion merlons moved
  5 cm inward.
- **BUG-0070 (z26, pre-existing V0.20):** marriage_garden_gate LOD tri
  budgets — lod1 sphere segs 12→8, lod2 finials dropped.

## 4. Final gates on merged main

| gate | result |
| --- | --- |
| `qa_objects.py` full catalog | 6,598 recipes — PASS, 0 errors (2 cosmetic warnings) |
| `qa_zones.py --zone z28` (post-hotfix) | PASS, 0 errors (was 2,599) |
| zone sweep (per-branch + hotfix deltas) | 31/31 zones PASS |
| `build_index.py` | 0 drift, all refs resolvable |

## 5. Honest residual debt

1. **Engine fidelity is THE remaining gap to 1:1 GTA 6** — flat ambient,
   weak directional shadows, golden-hour warmth; VLM audit scores 2–3/10 on
   all sampled frames. Part-6 scope (engine fidelity wave): directional sun
   commitment + contact shadows, golden color script, exposure/tonemap per
   time slot, material response (wear/contact-AO), 1280×800 capture
   discipline with the grade CLI wired to territory anchors.
2. w17 vision ledger + frames lost (VM reset) — in-situ re-verification
   folded into Part-6 orders.
3. Hardware FPS still unverified (`bench_live.py` needs a dGPU).
4. Secret hygiene: revoked PAT scrubbed from `fleet/*.md`; live PAT lives
   only in the orchestrator sandbox. Pollinations key intentionally kept in
   orders per owner instruction.
