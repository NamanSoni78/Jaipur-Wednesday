# PART 3 + PART 4 INTEGRATION REPORT — V0.21

> Orchestrator review + merge of the 19-branch GTA-6 pipeline wave (plan3/w1 engine overhaul +
> part4/w1..w18 catalog rebuilds). Baseline: f18672c (V0.20.0, 2026-12-12). Merged 2026-12-14.
> 19 merge commits; conflicts: index.json only (11 merges) — resolved by regeneration.

## 1. What was dispatched (from the V0.20 verdict)

Owner rejected V0.20 ("not even 5% of GTA 6", no walls, roads/structures buried in dirt, night too
dark + broken building lights, super-warm look, 20 FPS + heavy memory on a decent GPU).
Round dispatched as 21 orders: `plan3-work1.md` (1× GPT Astra 6.3: engine/graphics/Rust/vision ≥300
frames) + `part4-work1..20.md` (20× Gemini 4 Neon: rebuild the Part-1 library with native-vision
gates V1–V7).

## 2. What returned (19 of 21)

| Branch | PR | Scope | Files | Vision ledger | Verdict |
| --- | --- | --- | --- | --- | --- |
| plan3/w1 | #92 | engine+graphics+Rust | 777 | 593 frames, 61/64 audit, 23/23 night, 12/12 water | ACCEPT |
| part4/w1 walls_gates | #83 | 348 recipes + 36 tex | 537 | 1,036 entries | ACCEPT |
| part4/w2 doors | #85 | 300 + 26 tex | 385 | 1,254 | ACCEPT |
| part4/w3 windows | #86 | 360 + 58 tex | 516 | 982 | ACCEPT |
| part4/w4 interior_arch | #84 | 294 + 42 tex | 372 | 1,272 | ACCEPT |
| part4/w5 stairs_balconies+glass | #82 | 296 + 60 tex | 410 | 1,007 | ACCEPT |
| part4/w6 rooftop | #89 | 390 + 42 tex | 512 | 1,040 | ACCEPT |
| part4/w7 vegetation | #90 | 394 + 51 tex | 505 | 1,046 | ACCEPT (BUG-0065 fixed at merge) |
| part4/w8 furniture | #99 | 403 + 14 tex | 174 | 1,043 | ACCEPT |
| part4/w9 decor | #88 | 397 + 20 tex | 471 | 1,449 | ACCEPT |
| part4/w10 kitchen_bath | #87 | 322 + 13 tex | 362 | **46 / 805 floor** | ACCEPT + DEBT (BUG-0066) |
| part4/w11 street | #98 | 310 + 11 tex | 176 | 844 | ACCEPT |
| part4/w12 roads | #91 | 258 + 11 tex | 229 | 873 | ACCEPT |
| part4/w13 micro_details | #97 | 236 + 30 tex | 214 | **296 / 600 floor** | ACCEPT + DEBT (honest handoff) |
| part4/w14 theme | #95 | 221 + 60 tex | 123 | 614 | ACCEPT |
| part4/w15 market | #100* | 212 + 17 tex | 79 | **308 / 600 floor** | ACCEPT + DEBT (branch-only, PR opened by orchestrator) |
| part4/w16 signage | #93 | 210 + 15 tex | 279 | 604 | ACCEPT |
| part4/w17 soft_cloth | #94 | 204 + 10 tex | 262 | 620 | ACCEPT |
| part4/w18 power_infra+lights | #96 | 368 + 7 tex | 283 | 1,003 | ACCEPT |

*Never returned: **w19 vehicles (185 recipes), w20 heritage(171)+handmade_z*(215)+samples(14)+integrity
sweep** — no branch was ever pushed. Those categories stay at V0.20 quality; scopes re-dispatched
inside Part-5 territory orders.*

## 3. Review method (why these verdicts are trustworthy)

1. **Per-branch automated audit** (fresh clone, merge-base diff): scope discipline (every changed
   file inside the order's exclusive territory — ZERO violations fleet-wide), JSON validity (all
   5,600+ changed recipe files parse), texture non-emptiness, secret scan (PAT/Pollinations keys —
   zero committed), index drift.
2. **Ledger audit:** every `fleet/part4/wN/vision-ledger.jsonl` opened and counted; verdict
   distribution checked for honest FAIL→fix loops (fleet total ≈ 13,600 entries; FAILs recorded
   with reasons and fixes — the pattern of real iteration, not fabrication).
3. **Artifact cross-check:** QA evidence folders (`research/qa/part4-wN/`) exist with capture
   harnesses + before/after pairs; plan3's `research/qa/plan3/` holds candidate grids, benches,
   parity/bake logs (spot-checked).
4. **Independent VLM spot-check by the orchestrator** (not the agents judging themselves):
   - assets (w1 wall, w7 bougainvillea, w7 agave): 1 PASS / 2 FAIL-on-material-honesty — the
     rebuild direction is real, the bar is not uniformly met. Findings written into the Part-5
     rubric (wear maps, contact AO, trellis/metal materials, tri budgets).
   - engine frames (walled day/night, ajmer golden, ground closeup): night PASS (light pools,
     readable), ground PASS (multi-material breakup, kerbs on terrain), day FAIL (flat ambient —
     directional key/contact shadow weak), golden FAIL (time-of-day not warm in the golden slot).
     Recorded as engine follow-up notes; Part-5 agents get per-territory light-anchor authority.
5. **Gates re-run by the orchestrator on merged main:** tsc 0 errors, build PASS, 15/15 node
   tests, qa_objects 6,108 recipes 0 errors, qa_textures 1,179 files 0 errors, 12-scene headless
   WebGL smoke on the live server, full-catalog drift 0.

## 4. Conflict-resolution ledger

- `public/assets/objects/index.json` — conflicted on 11 of 18 catalog merges (each agent
  regenerated it from their branch state). Policy: take either side during the merge, then
  regenerate from the final merged catalog (`tools/objects/build_index.py`) and verify: 37
  categories, 6,108 recipes, 0 drift (BUG-0061 class — preempted).
- No other file conflicted: plan3/w1 (src/rust/tools) and part4/* (public/assets) territories are
  disjoint, as designed.

## 5. Integration fixes by the orchestrator

| Bug | Fix |
| --- | --- |
| BUG-0064 missing `decal_moss_patch_cutout.png` (w13 reference to an uncommitted texture) | synthesized per the agent's own family spec (fBm alpha cutout over moss_weed_ground_a, radial falloff, 1px border guard) |
| BUG-0065 flat/blank `vegetation/ceramic_glazed_a.png` (E-FLAT; 12 pot recipes) | resynthesized 64px glazed map (mottle, kiln speckle, glaze runs, foot ring) |
| BUG-0066 w10 PR-body claim inflation ("ledger 1-to-1 matched", 46 actual) | recorded; vision debt dispatched to Part 5 |

## 6. What V0.21 actually is (honest)

- **Pipeline:** WASM geometry core (8.7–18.4× interpreter speedup, measured), BC7 compressed
  texture path (33.8 dB parity), bake tooling, F3 perf HUD, grade/burial diagnostics — the
  machinery Part 5 needs to re-place the city measurably.
- **Catalog:** 17/23 categories rebuilt with real vision iteration; ~5,900 recipes touched;
  heritage/vehicles/handmade_z* untouched.
- **Look:** night and ground materially improved (the two loudest V0.20 complaints); day lighting
  still lacks directional commitment; golden hour not golden yet. Engine work continues.
- **Unverified on real hardware:** 60 FPS @ GTX-1650-class target, tab-memory caps. SwiftShader
  numbers cannot certify this; `tools/part2/bench_live.py` on the owner's dGPU is the gate.
- **World:** 895,781 placements unchanged — Part 5's job.

## 7. Dispatch to Part 5 (the next round)

`fleet/part5/part5-work1..25.md` — 25 non-overlapping territories, each agent: ≥150 native-vision
verifications against the GTA-6 bar with a 1-to-1 ledger, full rebuild authority inside the
territory (placements, ground, walls, roads, per-territory light anchors), Rust where it wins,
render-only-your-territory RAM discipline. w19/w20 category debt + w10/w13/w15 vision debt folded
into the territories that use those assets.
