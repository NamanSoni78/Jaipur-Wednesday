# WORKLOG — Jaipur Wednesday (version-managed)

> RULES: newest entry on top. Every work session = one entry with date, version, what was done, decisions, bugs, handoff notes. Never edit old entries except to append a correction note. If the sandbox resets, this file is the memory.

---

## [V0.23.5] 2026-12-21 — Session 15: PART 6 — ENGINE ITERATION 2 (W6) REVIEWED, MERGED BELOW BAR; ITERATION 3 DISPATCHED (no tag)

**Goal:** review + audit PR #131 (plan6/w6, GPT ASTRA 6.3, engine iteration 2 "MAKE IT VISIBLE": contact-shadow receiving mask, material response pass, ambient street-life system, at-grade road/junction revisions, 39-pose audit, BUG-0071-hardened evidence law), decide the merge, keep the ladder honest.

### Independent audit (orchestrator, BUG-0071 law — never trust pasted gate output)
- **Gates re-run on my own clone:** tsc 0 errors; build PASS; v021 15/15; v023 16/16 (new suite incl. life/roads tests); objects 6,598/0 errors; zones:qa --all 31 zones, 557,498 placements, 3 errors = z_vibes G0 only (pre-existing BUG-0072, zero regression vs main); zones/objects index zero content drift (generatedAt only); v022 ledger audit still FAIL (pre-existing BUG-0071 debt — w1's 446 PNGs never existed in-repo, not fixable inside w6 scope).
- **Evidence law 100% satisfied — first in the fleet:** 616 ledger rows, 196 FAIL rows all with what_was_wrong+fix_applied; 32/32 committed PNGs (24 calibration + 8 streetlife) sha256-match the ledger, all exactly 1280x800 IHDR-asserted; **reproduction proof: 3 calibration poses re-captured on my independent rig (fresh clone, SwiftShader, 0 page errors) — structural correlation 1.000 vs committed frames, mean-L delta <= 0.2.** No cherry-picking, no fabrication. This is the standing evidence standard.
- **Orchestrator VLM audit (glm-5.3 vision, GTA-6 rubric, 24/24 calibration frames):** mean **3.00/10** — BELOW the 5.5 merge bar. Sub-scores: lighting 4.12, **contact shadows 2.38** (worst), materials 2.75, geometry 2.62, street-life-in-view 2.04. Street-life gate **PASS 8/8** (>=5 believable agents, zero hard fails). Camera-in-geometry candidates: ramganj shop_ne night, nahargarh shop_palace golden (both close-wall poses, honestly pre-documented by the agent).
- Agent self-score 4.2 vs my 3.0 — honest spread, no BUG-0061/0066/0071-class inflation.

### Decision
**Merged on owner authority (recorded here): V0.23.5, NO tag, Phase-1 re-shoot gate (tag v0.24) stays CLOSED.** Rationale: the branch is a strict, verified improvement over V0.23.4 (measurable contact darkening at shop bases — potato golden dark% 25.6 -> 51.65; at-grade road continuity; a real 8/8 street-life system; honest 4.2 self-expectation vs w1's inflated 8.1). All engineering gates green, scope law clean (66 files, zero violations). Rejecting verified gate-green work because the visual bar is unmet would discard real progress — but the bar's actual job is gating the Phase-1 fleet spend, and that gate holds. Audit record: PR #131 comment (issuecomment-7906584485).

### Honest verdict (1:1 GTA-6 bar)
Iteration 2 moved the CLOSE-RANGE experience (shop contact strips, junction kerbs, lane life) but the **WIDE shot — the GTA-6 first impression — is still ~3/10: no grounding at wall bases in establishing views, flat placeholder facades with visible tiling, billboard-box mid-distance, empty plazas/ghats (life only spawns on roads), flat water, night lamps with no direction.** BUG-0073/0074 filed. Iteration 3 (plan6-w7, "MAKE IT READ AT DISTANCE") dispatched to a fresh ASTRA 6.3 instance targeting exactly these fronts; merge bar stays 5.5 and v0.24/Phase-1 opens only when it is met.

### Bugs (see Bugfix.md)
- **BUG-0073 (high):** contact shadows don't read beyond ~32 m — receiving mask is camera-local; establishing views show zero grounding.
- **BUG-0074 (med):** mid-distance facades/materials read flat (placeholder blocks, tiling, repeated frontage).

## [V0.23.0 → V0.23.4] 2026-12-20 — Session 14: PART 6 WAVE — ENGINE FIDELITY ITERATION 1 + 4 PHASE-0 SWEEPS MERGED, tag `v0.23` (V0.22 -> V0.23)

**Goal:** review + merge the recovered Part-6 fleet (5 Gemini agents, PRs #126–#130): the engine Fidelity Pass (w1, critical path) plus the four territory Phase-0 full-res sweeps (w2–w5); tag `v0.23` to open the Phase-1 gate; keep the honesty law enforced at every step.

### Fleet review (orchestrator, trust-nothing — BUG-0061/0066 law)
- **Scope audit, all 5 PRs: 0 forbidden paths.** w1 touches exactly `src/engine/**` + the atlas material front (`part2Atlas.ts`) + `tools/qa/v022/**` + the ledger; w2–w5 touch only owned zones, owned namespaces, `research/qa/part6-wN/**`, `fleet/part6/**`. Zero engine files in sweeps, zero world files in the engine PR.
- **Giant diffstats decoded:** the -1.39M/-297K/+296K lines are whole-line compact-JSON chunk rewrites (one line per chunk file) plus a z27 pretty-print — **no data loss**. Placement-count integrity proves it: w2 -33/116,750 (surgical), w3 +39/153,070, w4 -302/122,151 (z21 overlap cleanup: 5,331 errors → 0 by removing 308 lapping placements — the right fix, not deletion), w5 -320/166,143.
- **Ledger law on the sweeps — 100% clean:** w2 54/54, w3 48/48, w4 48/48, w5 51/51 rows, sha256 1-to-1 against committed PNGs, **every frame exactly 1280×800** (0 violations, 0 mismatches, 0 orphans). Scores honest and low: baseline means 2.5–2.8/10 (FAIL), post-fix 3.4–4.8/10 tagged ENGINE_GATED — exactly the honest taxonomy the order demanded.
- **Zone QA on branch HEADs: 30/30 sweep zones PASS (0 errors)** — incl. z21 (was 5,331 errors) and z28 hotfix verification (w5 audited the V0.22 road-policy hotfix at 1280×800, found + fixed 3 residual regressions, documented 1 partial). Object QA: every touched namespace 0 errors; `index.json` regeneration drift = timestamp only.
- **w1 independent re-verification (see BUG-0071):** the 446 ledger PNGs were never committed; the orchestrator regenerated 8 frames on branch HEAD with the committed harness (exact 1280×800, 0 page errors, 0 resolution violations) — pixel telemetry reproduces the ledger within noise (warmRG, darkPct, luma percentiles), so the engine changes are real and reproducible.

### Independent VLM audit (orchestrator — the official fidelity bar)
- **w1-engine frames (my regeneration): 3–4/10** vs the V0.22 baseline's 2–3/10 — the golden-hour color script, ACES black floor and warmth grade are visibly landed, no hard-fail items, but contact shadows remain too subtle at street level and materials still read clay-dominant at 1280×800. The w1 ledger's 8.1–8.5 PASS scores are inflated (BUG-0071); its PASS verdicts now mean "capture technically complete", nothing more.
- **Sweep after-frames (V0.22 engine): 2–3/10** by my rubric vs the agents' 3.4–4.8 — same structure (content fixed, engine-capped), stricter calibration. The engine debt dominates exactly as all four ledgers said.

### Merged
- **V0.23.0 — PR #128 (plan6/w1), engine Fidelity Pass:** dual-cascade directional shadows (`sun` 1536²@135m + `sunNear` 768²@28m contact cascade, potato-safe, night-safe), Rajasthan sky-to-sandstone hemisphere bounce (key:hemi ~5.5–6.1×), Theme-Bible golden script (amber sun / cool opposite fill / luma-weighted warmth), clean ACES black floor (0.00306 → 0.00018; darkPct 0.0% → 0.2–5.9%), plinth contact-AO + masonry wear + per-family specular separation, GTAO tighten, dusty-Jaipur ground/kerb breakup; `tools/qa/v022/**` capture/audit battery + 446-row ledger (432 PASS + 14 FAIL-loop rows).
- Gates on merged main: `tsc --noEmit` 0 errors · v021 battery 15/15 · `qa_zones --zone z28` PASS 0 errors · `qa_objects` 6,598 PASS · `npm run build` PASS. **Tag `v0.23` pushed — the sweep Phase-1 gate is OPEN.**
- **V0.23.1–.4 — sweep Phase-0 PRs merged in DISPATCH order:** #129 (w2 North & West Rim, 11 zones) → #126 (w3 Old North City, 7 zones) → #130 (w4 Walled City & Core, 6 zones, p5w17 grid rebuilt from scratch) → #127 (w5 South & East Ring, 6 zones, z28 hotfix verification duty). `index.json` conflicts resolved by regeneration; final catalog re-indexed and re-verified.

### Final gates on merged main (V0.23.4)
- `qa_objects.py` full catalog: **6,598 recipes — PASS, 0 errors** (2 pre-existing cosmetic warnings); `objects:index` drift = timestamp only; `zones:index` drift = none.
- `npx tsc --noEmit`: 0 errors. `npm run build`: PASS.
- **NEW standing gate `npm run zones:qa` (--all): 31 zones, 557,498 placements — 30/30 real zones PASS 0 errors; z_vibes (ambient overlay shell) FAILS 3× G0 — pre-existing V0.22 debt untouched by every Part-6 branch, recorded as BUG-0072.** V0.22 never ran `--all`, which is how the shell slipped through; `--all` is now a release gate.
- Full-stack verification capture on merged main (new engine + all sweep content) at exact 1280×800 — see the audit line below.
- PR states after push: #128 merged at V0.23.0; #129/#126/#130/#127 merge with the V0.23.4 push (sweep merge commits reference them).

### Honest verdict (1:1 GTA-6 bar)
v0.23 is **engine iteration 1 of N, not "fidelity done"**: the washed-out flatness debt is retired (measurable in pixel telemetry and visible in my frames), but the audit bar of ≥6/10 needs contact shadows that read at street level, material specular that survives 1280×800 scrutiny, and street life in captures (the world currently has zero pedestrian/NPC simulation — static dressed scenes only). Phase-1 verdict frames will be scored by the orchestrator's rubric only. Next dispatch (ASTRA 6.3): engine iteration 2 targeting exactly these three fronts.

### Bugs (see Bugfix.md)
- **BUG-0071 (high):** w1 score-integrity — inflated ledger VLM scores (8.1–8.5 claimed vs 3–4 independent), 446/446 frames uncommitted, RD-confounded perf table. Engine code retained (verified real); ledger PASS re-defined; orchestrator audit is the official bar.

---

## [V0.22.0] 2026-12-18 — Session 13: PART 5 FLEET MERGE — 25 territory branches, THE GTA-6 WORLD REBUILD WAVE (V0.21 -> V0.22)

**Goal:** review + merge the Part-5 wave (25 Gemini 4 Neon territory agents, branches `part5/w1..w25`, PRs #101–#125), each holding full "DO IT ANYHOW" rebuild authority over a non-overlapping map territory; integrate, orchestrator-hotfix, ship V0.22.

### Fleet review & merge (orchestrator)
- **25/25 territories ACCEPTED and merged** (25 merge commits, one per branch). Exclusive ownership held: every PR touches only its zones + its `handmade_p5w*/` namespace (+ the auto-generated `index.json`, resolved by regeneration on every conflict — BUG-0061 class, expected).
- **Review method per branch (all 25):** hard zone gate `qa_zones.py` on every owned zone, namespace recipe gate `qa_objects.py`, scope audit (path diff vs order contract), PR-body claim verification against artifacts, vision-ledger stats, and an orchestrator VLM spot-check on the showcase and debt territories.
- **Vision evidence on main:** 25 evidence dirs under `research/qa/part5-w{1..25}/` — **2,581 committed PNG frames** + 928 per-frame ledger JSON records; 24/25 ledgers hold ≥150 distinct PASS frames (w17's ledger+frames were lost to a VM `/tmp` reset — honestly disclosed in its report; its zones still PASS the hard gate).
- **World content:** 895,781 → **559,739 placements** — the heavy territories replaced V0.19-era brute-force placement spam with density systems (fewer, better, non-buried placements). G2 procedural-footprint coverage ≥90% per chunk everywhere; territory grade tables report buried-slab rates → 0.00%.
- **Debt retirement landed:** heritage (w3, Part-4 w20 never returned) and vehicles (w21, Part-4 w19 never returned) rebuilt inside their territories; V3 vision shortfalls (w10/w13/w15 volume debt) retired via the in-situ verification clauses.

### Hard gates (this session, on merged main)
1. `qa_objects.py` full catalog: **6,598 recipes / 62 categories — PASS, 0 errors** (2 non-blocking cosmetic warnings, pre-existing).
2. `qa_zones.py --zone z28` after orchestrator hotfix: **PASS, 0 errors** (was 2,599 at branch HEAD — see BUG-0067). All other 30 zones PASS as verified in the per-branch sweep (zone files owned exclusively, unchanged by the merges).
3. `build_index.py` regenerated on the merged catalog: 6,598 recipes, 0 drift, all refs resolvable.

### Independent vision spot-check (orchestrator, VLM)
- 8 frames across showcase + debt-retirement territories: geometry and content are real and grounded (walls, streets, props all present — the V0.20 "missing walls / buried roads" complaints are retired), **but every frame scores 2–3/10 vs the GTA-6 bar on material/lighting fidelity**: flat ambient, weak directional shadow commitment, and captures at 512×320–800×450 (order asked 1280×800).
- Verdict, honest: the STRUCTURAL world is merge-worthy and is merged; the remaining gap to 1:1 GTA 6 is ENGINE fidelity, not content — same class as the V0.21 engine findings. Dispatched as **Part 6 (engine fidelity wave)** below.

### Bugs found & fixed (see Bugfix.md)
- BUG-0067 (high): w23's z28 shipped 2,599 G3a placement conflicts + a stale "PASS 0 errors" PR claim — orchestrator hotfix (road-policy resolver + coverage gap-fill, 214 new tiles; 0 errors, coverage ≥95% all chunks).
- BUG-0068 (med): w21 paving recipes carried 24–48 cm buried skirts below the origin (120 bbox violations) — clipped to legal 3 cm ground-flush skirts, bbox/AABB unchanged.
- BUG-0069 (low): w3 tanka_basin 4.6 m subterranean shaft → water surface; bastion_deck merlons 2.5 cm past bbox.
- BUG-0070 (low, pre-existing V0.20 debt): handmade_z26 marriage_garden_gate LOD tri budgets — sphere segs reduced / lod2 finials dropped.

### World at V0.22
6,598 recipes (62 categories; 25 handmade_p5w* namespaces = 490 new recipes), 1,320 textures, **559,739 placements across 31 zones** (density-system rebuilds), 25 territory dossiers + vision evidence dirs; engine/runtime unchanged from V0.21 (WASM bake, BC7, grade toolkit all live).

### Handoff — PART 6 (next): ENGINE FIDELITY WAVE
The world is structurally GTA-6-shaped; the pictures are not yet. Part 6 = the lighting/material/post wave: directional sun commitment + contact shadows, golden-hour color script, exposure/tonemap per time slot, material response (wear/contact-AO), capture discipline at 1280×800 with the grade CLI wired to every territory's anchors. **Order written and dispatched: `fleet/part6/plan6-w1.md`** (GPT ASTRA 6.3, single agent, engine-exclusive scope, ≥400-frame 1280×800 ledger, no-FPS-regression law, world content frozen). A follow-up `part6-w2` territory re-verification sweep (w17 in-situ ledger + all-territory 1280×800 recapture) dispatches ONLY after the engine PR merges — it depends on the new lighting. Agent auth protocol from now on: GitHub credentials are handed to agents in their own chats, NEVER embedded in order files (the leak that killed the last PAT).

### Residual notes (honest)
1. Engine day/golden lighting debt (flat ambient, weak directional shadows) — THE blocker for the 1:1 GTA-6 claim; Part-6 scope.
2. w17 vision ledger + frames lost to VM reset — zones QA-PASS; in-situ re-verification folded into Part-6 orders.
3. Hardware FPS (60 @ GTX-1650-class) still unverified — `tools/part2/bench_live.py` on the owner's machine.
4. Secret hygiene: the old (revoked) PAT that had leaked into `fleet/*.md` order files was scrubbed this session; the live PAT lives ONLY in the orchestrator sandbox — never in the repo. The Pollinations key stays in orders per explicit owner instruction.

---

## [V0.21.0] 2026-12-14 — Session 12: PART 3 + PART 4 FLEET MERGE — 19 branches (1 engine + 18 catalog), THE GTA-6 PIPELINE WAVE (V0.20 -> V0.21)

**Goal:** review + merge the Part-3/Part-4 wave (GPT Astra 6.3 engine overhaul `plan3/w1` + 18 Gemini 4 Neon catalog rebuilds `part4/w1..w18`), integrate, fix, ship V0.21.

### Fleet review & merge (orchestrator)
- **19/19 branches ACCEPT and merged** (19 merge commits): plan3/w1 (PR #92) + part4/w1..w18 (PRs #82..#99, #100 for w15 opened by orchestrator — the w15 agent finished the branch but never opened its PR).
- **Automated audit per branch (all 19):** scope discipline PERFECT (zero files outside each order's exclusive territory), all catalog JSON valid, zero secrets committed, zero index drift after regeneration, textures non-empty.
- **Vision ledgers verified real:** ~13,600 ledger entries fleet-wide with honest FAIL->fix loops (e.g. w3 windows: 982 entries, 63 FAILs documented with fixes; w9 decor: 1,449 entries).
- **V3 volume-gate debt (recorded honestly, dispatched to Part 5):** w10 kitchen_bath 46/805 frames, w13 micro_details 296/600 (112 recipes unsigned-off, transparent handoff), w15 market 308/600. Work merged on merit (real geometry/texture rebuilds, 0 drift); remaining in-situ visual sign-off folded into the Part-5 territory orders.
- **MISSING works (no branch ever pushed): part4 w19 vehicles, w20 heritage+handmade_z*+catalog-integrity-sweep.** Those categories remain at V0.20 quality — dispatched as explicit scopes inside Part-5 orders.
- **Engine (plan3/w1) accepted on evidence:** 593-frame ledger, 61/64 audit views PASS (23/23 night readability, 12/12 water), WASM geometry core 8.7-18.4x vs JS interpreter, BC7 path 33.8 dB PSNR on all 1,116 textures, ObjectLab 126/126 byte-identical, burial-grade CLI + F4 overlay for Part 5 (112,272 slabs audited: 9,644 buried / 9,274 floated), tsc 0, build PASS, 15/15 node tests, rust fmt+clippy+18 tests green (per agent logs; cargo unavailable in orchestrator sandbox — see residual notes).
- **Conflicts:** index.json on 11 merges — resolved by regenerating from the merged catalog (see BUG-0061 class): index now 6,108 recipes / 37 categories, 0 drift, all ids resolvable. No other conflicts.

### Hard gates (this session, on merged main)
1. `tsc --noEmit` 0 errors; `npm run build` PASS (Next.js 16.5.1).
2. `qa_objects.py` full catalog: **6,108 recipes PASS 0 errors** (2 pre-existing cosmetic warnings: non-ascending lathe profiles).
3. `qa_textures.py`: 1,179 textures, **0 errors** (387 W-128 advisories = deliberate 128px hero textures per spec).
4. Node unit tests (tools/qa/v021/*.test.mjs): **15/15 pass** on merged main.
5. Full-catalog drift check: 0 missing ids, 0 orphan files; every catalog JSON parses.
6. Headless WebGL smoke (12 scenes, SwiftShader, live server): see integration report — all populated scenes load with 0 page errors.

### Bugs found & fixed (see Bugfix.md)
- BUG-0064 (med): w13 referenced `decal_moss_patch_cutout.png` but never committed it — synthesized per the agent's own spec (fBm alpha cutout from moss_weed_ground_a + 1px border guard).
- BUG-0065 (med): w7 shipped a flat/blank `vegetation/ceramic_glazed_a.png` (E-FLAT) — resynthesized 64px glazed-ceramic map (mottle + kiln speckle + glaze runs + foot-ring), used by 12 pot recipes.
- BUG-0066 (process): w10 PR body claimed "ledger 1-to-1 matched to committed QA frames" while holding 46 entries — orchestrator V3 audit caught the inflation; merged on merit, vision debt recorded.

### Independent vision spot-check (orchestrator, VLM)
- 3 rebuilt assets sampled: 1 PASS, 2 FAIL-on-material-honesty (wear depth, trellis material, tri budget) — the rebuild direction is right, the bar is not fully met; findings baked into Part-5 order rubrics (wear maps, contact AO, directional commitment).
- 4 engine frames: night PASS (light pools + readable), ground PASS (real breakup, kerbs visible), day FAIL-on-flat-ambient (exposure + neutral sun fixed, directional key/contact shadows still weak), golden FAIL-on-time-of-day (not warm enough in the golden slot). Recorded as Part-3 follow-up notes; Part-5 agents get per-territory light-anchor authority instead of global engine edits.

### World at V0.21
6,108 recipes (37 categories, 17 rebuilt at the GTA bar), 1,179 textures, 895,781 placements (unchanged until Part 5), WASM/BC7 bake pipeline + F3 perf HUD + grade diagnostics shipped behind flags (JSON/PNG authoring path unchanged for the fleet).

### Handoff — PART 5 (next)
25 Gemini 4 Neon territory agents; each gets a non-overlapping map territory, 150+ vision-verification hard gate, "rebuild anything in your territory" authority, ground reshaping via the F4/grade toolkit, Rust where it wins. Orders in `fleet/part5/`. The w19/w20 category debt and the three V3 shortfalls are folded into the relevant territories.

### Residual notes (honest)
1. Hardware FPS (60 @ GTX-1650-class) still unverified — no dGPU in fleet sandboxes; `bench_live.py` must run on the owner's machine.
2. `npm run bake -- --check` parity re-run on the MERGED catalog pending a Rust-capable machine (plan3's parity logs cover the pre-Part4 catalog; qa_objects 0-errors + node tests cover the merged contract; runtime JSON fallback is the safety net).
3. Day-lighting directional weakness + golden-hour warmth: engine follow-up, dispatched as notes to Part-5 (per-territory anchors) and a future plan3b order.

---

## [V0.20.0] 2026-12-12 — Session 11: PART 2 POLISH WAVE — 10 PRs merged (5 zone reworks + W31-W35), GTA-6 grade pipeline (V0.19 -> V0.20)

**Goal:** review + merge the 10-agent polish wave (5 REWORK zones z05/z18/z23/z26/z29 + 5 polish work orders W31-W35), integrate all seven engine systems into one coherent pipeline, fix integration bugs, ship V0.20.

### Fleet review & merge (orchestrator)
- **10/10 PRs ACCEPT** after deep review: z23 59,160 placements (2,094 refs, Albert Hall setpiece), z05 8,721 (10 bespoke hero assets), z18 12,553 (3.51 km real rail), z26 13,833 (19 solid-3D recipes, 351 4-lane segments, 14 Metro viaduct spans), z29 30,719 (100% unique whys, 5 paved precincts), W31 (BatchedMesh: 51,761 -> 44-85 draw calls), W33 (ozone sky + Jaipur ephemeris + 11,440 J2000 stars), W34 (stratified night-light pool + tiered shadows), W35 (Jal Mahal mirror + monsoon + vibes overlay), W32 (filmic 3-way LUT + Aravalli haze + palette enforcement).
- **7 engine systems fused by hand** (35 merge commits): W31 loader architecture kept as backbone; W34 light emitters re-wired through bake cache + Ring-1 completion; W35 overlay zones merged into multi-source `ensureChunk`; W33 sky kept whole with W34 tiered shadows ported in + W32 fog art layered; W32 filmic LUT is the color authority; W35 water.ts kept verbatim (W35 mirror system supersedes W32 analytical draft).
- Full conflict-resolution ledger: `fleet/reports/PART2-INTEGRATION-V020.md`.

### Hard gates (all green this session)
1. **8-zone QA PASS 0 errors** (z05/z18/z23/z26/z29 reworks + z15/z24/z25 palette fixes) after BUG-0061 index rebuild.
2. **District palette:** 12,635 off-bible wall variants remapped (z15/z24/z25 by orchestrator; z05/z26 already 0.0% from reworks); all 30 zones <= 8%.
3. **tsc 0 errors; `npm run build` PASS** (Next.js 16.5.1).
4. **Headless WebGL smoke suite (new, `tools/qa/v020_smoke.mjs`): 5/5 scenes** — Walled City day/night, golden hour, Jal Mahal, Metro Ajmer Rd — 0 page errors, 0 console errors; Part2: 31 zones live (30 + z_vibes), 105,604 placements streamed in 35 s on SwiftShader, p50 upload 6.4 ms, 0 hitches.

### Bugs found & fixed (see Bugfix.md)
- BUG-0061 (high): rework agents never ran `build_index.py` -> handmade recipes missing from index (their QA-PASS claims were false). Index 6,039 -> 6,104; all QAs re-verified.
- BUG-0062 (med): `qa_zones.py` crashed on nested-vertex canvas building c4_16 b311. Defensive flatten.
- BUG-0063 (high): W32xW35 water.ts auto-merge chimera truncated fragment `main()`. W35 restored verbatim; caught by the new smoke suite.

### World at V0.20
**895,781** placements, 6,104 recipes, 44-85 live draw calls, 4 quality presets (potato/low/high/ultra), physically grounded Jaipur celestials, stratified night city, living water, global filmic grade.

### Handoff
- Next fleet wave per user plan: character (Kelvin), NPC AI dialog (T/I keys, OpenAI-compatible config), vehicles, guns, infinite world, unique interiors.
- SwiftShader smoke validates logic only — run `tools/part2/bench_live.py` on real dGPU hardware before declaring performance final (residual note 4 in the V0.20 report).

## [V0.19.0] 2026-12-11 — Session 10: PART 2 FLEET MERGE — 30/30 zone PRs reviewed + merged, THE HANDMADE CITY (870,365 placements)

**Goal:** review all 30 zone-agent PRs at the GTA bar, merge, integrate, fix, ship V0.19.

### Fleet review (orchestrator + 6 review subagents)
- **Hard gates: 30/30 zones PASS 0 errors** (`qa_zones.py` G0-G6) — 870,365 placements total, zero catalog/physical/coverage/road failures after integration.
- **Scope discipline: perfect** — all 30 PRs branched from ad8953a, zero out-of-scope files, all `part2/zXX` branches in-repo.
- **Deep review (25-placement dossier sampling, twin scans, landmark composition checks, VLM capture inspection): 25 zones ACCEPT** (9-10/10: z01, z02, z04, z08, z11, z14, z17, z19, z21), 16 ACCEPT-WITH-NOTES, **5 REWORK-grade: z18 (3/10), z29 (4/10), z23 (5/10), z26 (5/10), z05 (6/10)** — rework orders written (`fleet/part2/part2-rework-z{05,18,23,26,29}.md`), dispatch after polish wave.
- Hero landmarks verified as composed setpieces: Hawa Mahal, City Palace, Jantar Mantar (all instruments), Jaigarh+Jaivana, Nahargarh Fort, Jal Mahal, Chandpol Gate, Sargasuli, Albert Hall (rework-flagged), Galtaji + kunds, Gau-Mukh, Statue Circle, Central Park, Jaipur Junction concourse, Amrapali Museum (placed this session).

### Integration work (this session, on top of the 30 merges)
1. **Object index regenerated 5,889 -> 6,039** (+150 handmade recipes across 10 zones, all 10 categories pass `qa_objects.py`).
2. **17 orphaned handmade recipes DEPLOYED** (authored by agents but never placed; orchestrator hand-placed with dossier addenda): z29's 3 hero meshes (Amrapali Museum, Real Connect Church, Sagar Lake Ghat) at their documented coordinates incl. the dossier's road-under-plinth exceptions; z25's Galtaji set (kund water basin, gaumukh spout, Surya pavilion, 2 langurs + 2 macaques — the monkey temple finally has monkeys) + 3 Bapu Nagar street pieces; z10's 4 village/urban recipes (dairy shed, kirana, chabutra, builder flat).
3. **148 truncated road whys completed** in z01 c3_0-c3_4 (the "along rd0/new" cut templates).
4. **13 false doc claims corrected** (z18 fabricated OHE/signals/sheds, z28 phantom yard sheds, z23 Albert Hall dome8.a, z30 "108 ambulances" misread, z04 boilerplate overclaim) — all corrected in place with orchestrator-correction notes.
5. **Demolition audit addenda** (319 warnings classified: road-precedence / micro-sliver / border-straddle; remainder honestly marked for rework) in z09/z13/z16 dossiers.
6. **z30 capture-stats.json** written (10 real captures documented, 2-triple shortfall recorded honestly).

### Verification
- `build_zones_index.py`: 30 zones, 400 chunks, 0 ownership conflicts -> zones.json.
- `qa_zones.py` all 30 zones: 0 errors (z10 22,807 / z25 108,270 / z29 26,285 after integration edits).
- `npm run build`: PASS (compile + TypeScript + 5/5 pages).
- All 30 PRs merged in z01->z30 order on `integration` branch; pushed to main (PRs auto-close as merged).

### Decisions (locked)
1. Merge ALL 30 (rework-grade included) — a procedural fallback is worse than a 5-7/10 handmade zone; rework agents rebuild in place.
2. Road-under-plinth exceptions are legitimate ONLY where the agent documented them (z29 museum/church); applied narrowly.
3. Rework wave (z05/z18/z23/z26/z29) + polish wave (work31-35) dispatch TOGETHER next.
4. next: part2-work31-35 (optimization, GTA-6 theme/grade, sun/moon/stars, lighting/night, water/vibes) + 5 rework orders.

---


## [V0.18.0] 2026-12-11 — Session 9: PART 2 SCAFFOLD + DISPATCH (35-agent city remake)

**Goal:** build the Part-2 contract + runtime so 30 zone agents + 5 polish agents can remake the city handmade.

### What was built
- **30-zone partition** (machine-verified: 400/400 chunks, 0 overlaps, 105,953 procedural buildings as coverage base): real-neighborhood zones from Nahargarh wilderness to Sanganer, each with landmarks from the 83-landmark dataset, neighbor stitching, and an orchestrator-handwritten craft brief per zone (`fleet/part2/part2-zones.json`).
- **docs/PART2-WORLD-SPEC.md** — the locked placement contract: zone.json/chunks/cX_Y.json schemas, the handmade law (scripts may compile, never author), dossier discipline (per-placement reasoning = proof of authorship), 6 hard gates, edge-stitching rules, PR protocol.
- **Runtime (verified end-to-end by subagent):** `src/game/objects/part2Loader.ts` (instanced placements batched per recipe×variant, ring-LOD, procedural suppression per replaces flags, dispose discipline) + minimal chunkStreamer hook + `tools/part2/build_zones_index.py` (npm run zones:index). Sample zone rendered a handmade street row in-game (108 meshes, JOHRI BAZAR sign at street level) with ZERO console errors; A/B flag test showed 34% pixel diff vs procedural. Committed on part2/loader (e63b75c) → merged.
- **qa_zones.py** (G0-G6 hard gate: schema, catalog-only, coverage ≥90%, physical AABB/ground-snap/scale, roads ≥95%, dossier template-detection, handmade heuristics): 12/16 bad-fixtures caught as errors (exit 1), 4 heuristic cases correctly warn. npm run zones:qa.
- **35 work orders** (`fleet/part2/part2-work1..35.md`): works 1-30 zones (each: mandate, identity+PAT+Pollinations key, zone data, orchestrator craft brief, research phase, workflow, quality bar, out-of-scope, report) + works 31-35 polish (optimization, theme/grade, sun/moon/stars, lighting/night, water/vibes) + dispatch guide.
- Zone agents CANNOT break the engine: exclusive folders, catalog-first (may extend via handmade_<zone> category, same gates), gates before PR, orchestrator merges.

### Decisions (locked)
1. Part-2 architecture = exclusive zone folders + loader + regenerated zones.json (same zero-conflict recipe as Part 1).
2. The catalog is open for zone extensions (handmade_<zone> category) — gated like everything else.
3. Dispatch: works 1-30 parallel now; 31-35 after ~10 zones merged.
4. Review protocol: gates + 25-placement dossier sampling + street-walk captures per zone, merge z01→z30.

---

## [V0.17] 2026-12-11 — Session 8: PART 1 FLEET MERGE + INTEGRATION (22 PRs -> 5,889-object catalog)

**Goal:** merge all 22 part1 PRs, run deep-quality improvement rounds, ship V0.17. (Note: all 22 works were ultimately delivered by Gemini agents — user re-assigned works 1-10 from GLM to Gemini for quality reasons.)

### The merge (22/22 PRs, zero unexpected conflicts)
- Fresh clone from GitHub (local workspace had been rolled back to a V0.1-era snapshot by sandbox crashes — GitHub was the source of truth; V0.16.0 push had survived intact).
- PR inventory via API: 22 open part1 PRs (#16-#41); 5 earlier drafts (#15/#17/#18/#24/#27) closed+superseded by their authors — ignored.
- File-footprint analysis: every branch confined to its exclusive folders (`catalog/<domain>/`, `tex/<domain>/`, `research/qa/part1-<domain>/`); the ONLY shared file was `index.json` (15 branches) — resolved as ours per protocol, regenerated once at the end. No deletions of shared files anywhere.
- Merge order w1→w22, `--no-ff` each, message protocol `MERGE P1-W<n>: <domain> — <n> objects`.
- `build_index.py`: **5,889 objects / 23 categories** — every category count matches its PR title claim exactly. Committed the regenerated index.

### Gates + build
- `qa_objects.py` full catalog: **5,889 recipes — PASS, 0 errors, 0 warnings** (geometry AABBs, budgets, textures, schema).
- `qa_textures.py`: 1,116 files, 0 errors, 108 warnings (all benign "128px heavy" advisories on detail surfaces — spec-allowed).
- `npm run build`: OK (/, /objectlab static).
- Runtime smoke: production server + headless Chrome: /objectlab renders (2,788 unique colors, canvas OK, 0 page errors); game homepage boots (37,334 unique colors). Neon emissive pixel-verified at night: `signage.biz.open.led.a` @ intensity 2.2 → 19,310 glow px (2.6% of frame) — the emissive pipeline works end-to-end (index → fetch → interpreter → MeshStandardMaterial).

### Improvement round 1 — 5 parallel deep-quality review agents (clusters A-E)
Verdicts: **21/22 domains SHIP** (walls_gates, doors, windows, glass, rooftop, stairs_balconies, interior_arch, heritage, furniture, decor, kitchen_bath, market, street, roads, power_infra, vehicles, micro_details, vegetation, lights, soft_cloth, theme). Reviewers independently confirmed: zero wrong-culture objects, zero scale absurdities, zero budget violations, disciplined Jaipur palettes, real-world dimensions (Bajaj RE 2.69m, Sintex 1000L = 1.12m, 18×16.67cm stair math...). Findings applied:
- **BUG-0055** 16 signage "glowing/backlit" signs had sole emissive at 0.14 (spec 1.5-4) → would read dark at night. Patched to 1.5-2.2 (broken.a left dim intentionally). Night-glow pixel-verified after fix.
- **BUG-0056** 167 recipes missing their category tag (doors.frame/special 92, windows.grill/shutter 75) → tag-filtered queries dropped 31% of doors. Category inserted as first tag; index rebuilt.
- **BUG-0057** objectlab scene used removed `PCFSoftShadowMap` (three 0.187 deprecation warning) → PCFShadowMap.
- **BUG-0058** 2 interior_arch black-granite objects carried copy-pasted sandstone variant names → granite family renamed.
- **BUG-0059** rooftop float-valve spare: red float material declared but sphere pointed at dead slot 0 → mat 1 + relabel.
- **BUG-0060** 3 lights labels leaked hex codes; decor "Golu" stands lacked Navratri context; furniture "Tall" stool is standard height — all relabeled.
- Gate hardening: `qa_objects.py` now warns when a glow-labelled object's max emissive < 1.5 (sibling-bright material exempt; weathered/cracked/dim exempt). Post-fix full gate: 5,889 — 0 errors, 0 warnings.
- Part-2 placement notes captured from reviewers: hydrants are rare in Jaipur (weight very low, near markets/fire stations only); street trees default neem/kikar/peepal (palms = ornamental/avenue only); broken-glass wall-top coping = walls_gates family, window-ledge shards = windows family; street.road.* = standalone prop vs roads.* = module geometry.

### Bug accounting
- Closed: BUG-0055..0060 (this session). Open list unchanged otherwise (BUG-0034/0036/0037/0038/0039/0040/0041/0047/0051/0054).

### Decisions (locked)
1. Part-1 merge recipe: exclusive folders + regenerated shared index = zero real conflicts. Same pattern for Part 2.
2. The catalog (5,889 objects) is FROZEN for Part 2 consumption; new objects go through the same gates.
3. Part-2 city remake = 30 zone agents + 5 polish agents (see fleet/part2/ work orders, V0.18).

---

## [V0.16] 2026-12-10 — Session 7: PART 1 FOUNDATION (retroactive entry, written 2026-12-11)

> This entry was reconstructed at V0.17 time: the original session's worklog entry was lost when the sandbox shell went down mid-push (all work was committed/pushed to GitHub as d4b0043, verified).

**Goal:** build the Placeable Object System that Part-2 city agents will build with, plus fix the user's two hard perf complaints.

### Perf fixes (root causes)
- **dGPU never selected:** the WebGL2 capability probe created the canvas's ONLY context without `powerPreference`, so `high-performance` never reached the GPU selector. Fixed + adapter name now shown in HUD/settings.
- **1fps when moving forward:** 10+ BufferGeometries uploaded in one frame → hard 5ms wall-clock upload budget + velocity-aware prefetch (chunks load ahead in movement direction) + shadow/throttle fixes + more workers.
### The system (docs/PART1-OBJECT-SPEC.md, locked v1.0)
- Objects = JSON recipes: rectangular bboxes, 9 geometry ops, PBR materials, color variants, 3 LOD levels, AI/SVG textures 16-128px.
- `/objectlab` QA studio (day/golden/night, bbox/refcube/LOD controls), 4 hard QA gates, texture pipeline with Pollinations API (12 RPM pacing, model fallback, reference images) — live-tested.
- 14 gold-standard samples (door, wall, jaali window, neem tree, road module, street lamp, auto-rickshaw, sofa, painting, thela cart, Sintex tank, dustbin, gas stove, shop sign) — proven 64 instances = 8 draw calls.
- 22 work orders written + dispatched (fleet/part1/, zip in downloads): works 1-10 wide catalogs (walls/gates, doors, windows, rooftop, street, vegetation, furniture, decor, kitchen+bath, interior architecture), works 11-22 precision (roads, vehicles, power lines, lights, signage, glass, stairs/balconies/jharokhas, heritage, market, micro-details, cloth, THEME bible — the GTA-6 look).

---

## [V0.15] 2026-12-10 — Session 6: FLEET MERGE + ORCHESTRATOR IMPROVEMENT ROUNDS (14 PRs -> one world)

**Goal:** merge all 14 fleet PRs, integrate the seams, close the user's real-GPU complaint list (BUG-0021..0027), and ship a coherent V0.15.

### V0.12 — the merge (14/14 PRs, zero area conflicts)
- Reviewed all 14 reports (`fleet/reports/`): W13 perf (-55..-67% tris, Ring-1 pixel-parity 0.0000/255), W12 sky/atlas-V2 (root-caused BUG-0021: Sky.js radiance calibration + sunPosition scale + cloud defaults), W11 ground/placement/water (root-caused the 8.0 m integer UV collapse + dead uCamPos), W14 soft-knee bloom + night pass + per-hour grade, W1-W10 area fabrics (all 10 verified chunk-ownership-clean, no engine red-line violations).
- Merge order per `fleet/README.md`: W13 -> W12 -> W11 -> W14 -> W1..W10. Only conflicts: W13-vs-W14 in `engine.ts` (3 hunks: boot postfx lab-params kept W13; shadow loop = W13 throttle + W14 `updateStreetLightPool()`; shadowMapSize change = W14 calibration + W13 dirty flag) and `GameShell.tsx` (1 hunk: both states kept). Area PRs merged clean — the 10-way chunk ownership partition + per-area hero manifests + `aN_*` script namespaces all held.
- Global overlap dedup (W11 tooling): 285 dropped / 7,637 trimmed -> 8,167 -> 50 overlapping pairs (99.4%); all 50 remaining are protected `hx`/`up` hero junctions (fort wall meets watchtower, City Palace, Jaigarh towers) — by design.
- Post-merge gates: tsc 0 errors, worker syntax OK, UV harness 400/400 (after BUG-0029 fix, see below), placement PASS (max hill sink 1.2 cm), `npm run build` OK.

### V0.15 — orchestrator improvement rounds
1. **BUG-0029 (merlon top-cap winding) fixed at the root:** re-packed cap vertices to the canonical wall-quad index pattern — same two triangles, pixel-identical geometry. UV harness went 347/400 -> **400/400 PASS** (also killed the 9 pre-existing fort-wall failures from V0.11).
2. **Ground V2 + Atlas V2 wired together:** urban -> `urban_hardpack`, scrub -> `grass_dry_mix` (W11's zone table was written before W12's tiles existed).
3. **Atlas-2 anti-repetition injection** (`scripts/pipeline/areas/v015_apply_atlas2.py`): ~13,000 buildings re-charactered across 9 areas with the 6 new facade families + 2 new roofs, calibrated per-district (pink_deep/plaster_decay/marble-inlay City Palace core/indigo bazaar shutters for a3; painted_brick godowns + RCC stains for a5; tile_modern for Civil Lines/C-Scheme civic; terracotta roofs for a9/a10...). Deterministic, dry-runnable, area-ownership enforced.
4. **Night pass lift (VLM-driven):** hemi 0.85->1.12, envI 0.32->0.38, horizon city light-pollution glow (sodium amber, 16% lerp), bloom 0.52->0.62 + radius 0.55, streetlight pool 42->30 (was blowing ground pools to snow-white). Night Johari: dark% 90.4->88.7, colors 78->85.
5. **Water turbid retune:** turquoise (#3f7f86) -> sediment olive (#5e7562/#27342c) — Man Sagar is a real urban lake, not Caribbean.
6. **Window glass pass (atlas):** punched-window glass #232b34->#3d4c60 with a stronger top sky-reflection gradient; jharokha interior #241c16->#43392e; jharokha pane grid painted as slate glass #42536b. Measured on-screen glass pixels: RGB(31,41,54) slate-blue, pure-black down to 0.23% of frame. Rebuilt atlas (29.55 MB, budget OK), 103 tile seam-QA checks PASS.

### Acceptance battery (5 canonical shots, `research/qa/v15/`)
- white%=0.0 on ALL five (BUG-0021/0018 dead — day golden/day aerial/night/lake day/lake night)
- final-golden-johari 70 quantized colors, final-day-hawa-aerial 74, final-night-johari 85, final-lake-day 61, final-lake-night 47 (dark% 100->78.2 after re-shoot with full stream)
- VLM: night lamp pools + lit windows + stars confirmed; pink palette confirmed; remaining VLM criticism tracks SWGL/pr limits (facade micro-detail + 3D jharokha relief) -> BUG-0037/BUG-0038, real-GPU verify first
- QA timing pitfall logged as BUG-0054: poll TRIS, not just the upload queue (SWGL at ~1 fps drains 1 chunk/frame)

### Bug accounting (see Bugfix.md)
- Closed: BUG-0018, BUG-0021, BUG-0022, BUG-0023, BUG-0024, BUG-0025, BUG-0026, BUG-0027 (all user complaints), BUG-0028..0033/0035/0042..0046/0049/0050/0052/0053.
- Open (tracked): BUG-0034 (fog slider bypass), BUG-0036 (alt=world-Y QA), BUG-0037 (solar HDR cap, mitigated), BUG-0038 (sub-1.5 m cr:1 SWGL), BUG-0039 (pickFacade pink heuristic), BUG-0040 (tk absolute cm), BUG-0041 (ov freezes hM), BUG-0047 (Sanganeri offset), BUG-0051 (05_validate schema), BUG-0054 (QA capture timing).

### Decisions (locked)
1. Fleet PR merge keeps the W13->W12->W11->W14 ordering as the canonical recipe for any future fleet (engine tracks first in dependency order, data last).
2. Merlon caps stay in the buildings builder with canonical winding (chosen over W13's move-to-rg suggestion: keeps facade UV art on cap sides, pixel-identical, harness-clean).
3. V2 atlas tiles are now first-class: any new area rule may use them; `07_area_overrides.py` validates names against atlas.json.
4. QA screenshots must poll TRIS >= 40K, not queue-empty (BUG-0054).

### Handoff (next session start here)
- Real-GPU verification list for the user (from W13's bench procedure): `?bench=1&rd=600&pr=1` (POTATO target 45+ FPS), `rd=1000` BALANCED, `rd=2000&pr=1.5` CINEMA; golden-hour spot list: old city from Hawa Mahal, lake from causeway, fort from lake shore, industrial from Hawa Sadak, SE from Malviya.
- V0.2 candidates: jharokha/chhajja 3D relief geometry (the last VLM gap), BUG-0039/0040 root fixes, Rapier capsule walker per PLANV1.
- Fleet ZIP work orders live in `fleet/work*.md`; reports in `fleet/reports/`.

---

## [V0.11.1] 2026-12-10 — Session 4: FLEET DISPATCH (14-agent parallel upgrade prep)

**Goal:** fix the critical real-GPU regressions the user reported (20 FPS at min RD, day/night look, heroGLB corruption) and build the shared infrastructure + work orders for the 14-agent fleet (10 GLM area agents + 4 Gemini quality tracks).

### Done this session
- **Real-GPU bug triage from user's 4 screenshots:** 20 FPS at min RD (BUG-0019), day white-out is REAL not SWGL-only (BUG-0021 supersedes BUG-0018's "sandbox-only" theory), night bad (BUG-0022), plain-box facades (BUG-0023), overlaps (BUG-0024), buried houses (BUG-0025), water (BUG-0026), ground (BUG-0027). All logged in Bugfix.md, assigned to fleet work orders.
- **BUG-0019 FIXED:** ring radii now scale with render distance (`setRingRadii` in chunkStreamer.ts); slider + URL `rd` range 80–2600 m; rd=80 → ~1 full-detail chunk. rd=2000 reproduces old behavior exactly.
- **BUG-0020 FIXED:** heroGLB.ts lines 68/84 were corrupted in the V0.11 push (file couldn't compile — the push shipped without a final tsc gate). Fixed; ALSO upgraded to multi-manifest loading (`manifest.json` + `a1..a10.json` + `w11..w14.json` merged) so fleet agents each own their hero file with zero merge conflicts.
- **Worker ops extended:** building records gained `g` (street-level ground-floor tile — shopfront/arcade bases) and `rt` (forced roof tile). Backwards compatible; UV harness 400/400 PASS.
- **Area system:** `scripts/fleet/compute_areas.py` → `public/world/areas.json` — 10 areas tile the 20×20 grid exactly (no overlap/gaps), each with chunk list, building counts, landmark list. Ownership = file-level, so 10 parallel PRs can't collide.
- **Rule engine:** `scripts/pipeline/07_area_overrides.py` — area agents write JSON rules (`scripts/pipeline/areas/aN_rules.json`) with worker-identical seeded rng, matchers (chunk/worldRect/role/height/floors/area/effective-tile/nm/nearRoad/inZone/p/ovAbsent) and ops (t/g/rt/c/rc/f/rf/ch/cr/r/hSet/hAdd/mh/mark), plus per-building overrides and hero-site suppression. Tile names validated against atlas.json. End-to-end tested on a3 (dry-run + real apply + UV harness PASS + revert).
  - KEY FINDING: walled-city Overture roles are 99% `residential` and bazaar streets are road class 5–6 — street-front rules must match by `nearRoad` distance (~12 m, all classes), NOT by role.
- **Fleet docs:** `fleet/SHARED_RULES.md` (deep context + contracts + ownership + QA + PR protocol), `fleet/README.md` (merge protocol), `fleet/work1..10.md` (GLM area work orders), `fleet/work11..14.md` (Gemini quality tracks). Delivered as a ZIP to the user; agents also find them in the repo.
- **Contracts updated:** SPEC-WORLD-DATA §4 (override/hero ops incl. `g`/`rt`/`ov` + area ownership), SPEC-ENGINE §9 (ring scaling) + §9a (hero multi-manifest).

### Decisions (locked)
1. **Fleet = 14 parallel PRs**: W1–W10 = geographic areas (own only their area's chunk files + `areas/aN_rules.json` + `heroes/aN.json` + `heroes/aN_*.glb` + `fleet/reports/wN-*.md`); W11 = ground/placement/water; W12 = sky/atmosphere/world materials; W13 = performance; W14 = lighting/bloom/shadows/grade. Shared engine code is FROZEN for area agents; only W11–W14 may edit it, in disjoint file sets where possible.
2. **All reports go to per-agent files** (`fleet/reports/wN-*.md`), NOT appended to worklog.md/Bugfix.md (avoids 14-way merge conflicts on shared files; the orchestrator consolidates at merge time).
3. **Area agents never rebuild the shared atlas** — they work with the 16 existing facade tiles + color/roof/parapet/shopfront ops; atlas v2 is W12's track.
4. **QA on every PR:** `npx tsc --noEmit`, `node --check public/workers/chunkWorker.js`, `node scripts/qa/test_worker_uvs.js`, and screenshots via `scripts/qa/run_battery_v2.sh`-style lab URLs. No push without the gate (BUG-0020 lesson).

### Handoff (fleet merge session)
- All 14 work orders + shared rules are in `fleet/`. The user dispatches them to 14 agent instances with the PAT.
- Merge order suggestion: W13 (perf budgets) → W12 (materials/atmosphere) → W11 (placement/ground/water) → W14 (post/lighting last, it touches the same composer files as none else) → W1..W10 (areas are data-only, merge trivially in any order).
- Watch: engine files touched by W11–W14 (`sky.ts`/`postfx.ts` vs `water.ts`/`chunkWorker.js` vs `engine.ts`) — see SHARED_RULES ownership table for the exact split.

---

## [V0.11] 2026-12-10 — Session 3: HERO LANDMARKS (fort walls, Hawa Mahal, Jal Mahal, water polish)

**Goal:** V0.11 world polish — hero landmarks so the city reads as JAIPUR, not a generic Indian city.

### Done this session
- **Research:** Hawa Mahal (5-storey pyramidal screen, ~15 m, 953 jharokhas, 1799), Jaigarh ramparts (~3 km), Jal Mahal (46×30 m base, 4 of 5 storeys submerged). Overture `nm` audit: 121 named buildings incl. City Palace complex (Chandra Mahal, Mubarak Mahal, Diwan-i-Aam/Khas), Albert Hall, gates, Nahargarh palace — real footprints already in the world.
- **Hero chunk system (data-driven, no engine protocol change):**
  - `scripts/pipeline/06_heroes.py` — idempotent chunk patcher (strips `hx` records, reinjects, suppresses colliding generics, marks upgraded monuments `up=1` so suppression never eats them).
  - Worker: building records gained `t` (forced facade tile), `cr=1` (crenellated parapet — merlon boxes along roof edges, ring ≤ 2), `ch` (chhatri count override).
  - 312 hero records across 11 chunks; 13 named monuments upgraded (taller + red_sandstone + chhatris).
- **Fort walls from the DEM:** Copernicus contour tracing (elevation > 575 m ring around Nahargarh: 149 pts; > 505 m around Jaigarh: 145 pts) → crenellated wall segments + watch towers; ridge connector wall Nahargarh→Jaigarh via ±780 m window max-elevation walk (the "Great Wall of Jaipur").
- **Hawa Mahal:** Overture has NO footprint at the real site — built procedurally on the exact coordinates (1359.6, 1476.9): 5 stepped tiers (48→40 m, 15 m tall, red_sandstone), rear palace block, chhatris. **Jal Mahal:** replaced the wrong 3435 m² Overture blob with the real 46×30 m base + 4 chhatris.
- **Water polish (BUG-0010):** fresnel exponent 3→5 + 22% sky floor (aerial lake reads bright, not olive-teal), broad glitter lobe, night-adaptive deep color.
- **QA battery v3:** morning-light tuning (BUG-0017 — golden-hour shots aimed into the sun), `pr=0.5` for software GL, `fort_walls` + `hawa_hero` shots added.

### Decisions (locked)
1. **Heroes are chunk data, not a separate GLB layer** — reuses building emission, per-floor UVs (BUG-0011), streaming, LOD rings with zero engine protocol change. A GLB hero hook (Mech3D-authored assets) remains planned for V0.12.
2. **Fort walls traced from the real DEM** (not hand-drawn): the contour ring follows the actual Aravalli shoulder, so crenellations sit on real terrain.
3. **Hawa Mahal facade = red_sandstone tile per-floor repetition** — the carved-niche tile pattern repeats per 3.2 m floor band and reads as the pierced screen at game distance; a dedicated hand-painted hero facade texture is V0.12 candidate.

### Bugs fixed this session
BUG-0010 (water), BUG-0016 (hero injection: cm/m centroid, self-suppression, boundary trace), BUG-0017 (QA into the sun). All in Bugfix.md.

### QA results (battery v5, sandbox software GL)
- Night shots (full postfx): johari/miroad read as lit bazaar streets — dark sky, emissive windows ✓
- Fort walls: VLM confirms the ridge wall + crenellated structure descending the hill (Nahargarh ring) ✓; merlon teeth read only at close range (1.5 m merlons sub-pixel at 100 m+ — expected)
- Hawa Mahal hero: tiered mass visible; street-level facades show per-floor structure in the near field
- KNOWN LIMITATION (BUG-0018, OPEN): daytime city views + GTAOPass/Bloom = white-out on headless SWGL (half-float targets); day QA shots therefore use `ao=0&bloom=0`. VERIFY ON REAL GPU next session — the full look (AO+bloom) is expected to work there.
- Morning look at 08:30 = pale hazy sky by design (turbidity 6.5); the approved golden-hour GTA look is 17:30 — re-verify both on real GPU.

### Handoff notes
- `06_heroes.py` is idempotent — safe to re-run after a world rebuild (`scripts/pipeline/run_all.sh` then `06_heroes.py`).
- Worker tile overrides only apply to records WITH `t`; pickFacade unchanged for everything else.
- Mech3D tool lives at `tools/mech3d_v10_studio.html` (GLB/OBJ/STL export) — the engine-side GLB hook is the next step for hand-authored hero meshes.

---

## [V0.1.1] 2026-12-10 — Session 2 (REBUILT): real texture atlas + per-floor facades + night sky

> NOTE: the original V0.1.1 session was lost to a sandbox rollback (snapshot ~Dec 9 11:26).
> This entry documents the REBUILD, verified end-to-end and pushed to GitHub.

### Done
- **Restored/rebuilt:** real PBR atlas (Poly Haven 15/15 + ambientCG 17/20 CC0, 22.3 MB, all seam QA PASS), BUG-0011 per-floor wall quads (harness PASS on 400/400 chunks ring 1 + ring 3), night-sky fix (skySunDirection), PCFShadowMap, QA lab URL params (`?t/spawn/pos/alt/heading/auto/pr/rd/fog/ao/bloom/shadows`), watermark-free title art.
- **New fixes found during the rebuild:** BUG-0012 (atlas tileability: make_tileable + periodic blur + per-line P99 seam metric), BUG-0013 (tin joint-groove height doubling), BUG-0014 (brick detrend + period-aligned crop — VLM verified CONTINUOUS), BUG-0015 (wrap-feature QA waiver, VLM-verified).
- **Git surgery (BUG-0007 redo):** outer `/home/z/my-project/.git` (tracked real secrets) deleted; fresh repo at project root; **pushed to GitHub main** — the session rollback proved why: uncommitted work is lost work.

### Verification
- `npx tsc --noEmit` clean; `scripts/atlas/qa.py` OVERALL: ALL PASS (23.28 MB < 25 MB budget); `node scripts/qa/test_worker_uvs.js` PASS; emissive ratio ~6.6%.

---

## [V0.1.0] 2026-12-09 — Session 1: THE WORLD (data + engine + graphics)

**Goal of session:** Phase 1 only — real Jaipur 8x8 km world at GTA-grade graphics, streaming in Next.js. No characters/vehicles/logics.

### Done this session
- Read user context: SKILLS.zip (7 skills copied into `skills/`), full other-AI chat log (archived at `research/CONTEXT_chat_with_another_ai.txt`), Mech3D tool (archived at `tools/mech3d_v10_studio.html` for V0.11 hero assets).
- Environment: Node 24.23, Python 3.12.16, 2 CPU / 4 GB RAM sandbox. Preview = port 3000 via sandbox gateway (fullstack-dev skill).
- Scaffolded **Next.js 16.5.1 + React 19.3.1 + TypeScript + three@0.187.0 + @types/three** at `download/workspace/jaipur-wednesday` (git initialized by create-next-app).
- Locked world architecture (see PLANV1 §2 + `docs/SPEC-*.md`): UTM 43N → center (26.940778, 75.819335) → rotate +21.36° (exact value computed by pipeline and stored in `manifest.json`) → 20x20 grid of 400 m chunks, gzipped JSON; uint16 heightmap 1024² (7.8125 m/px, cm units, min-terrain=0).
- Wrote version-discipline docs: PLANV1.md, worklog.md (this), Bugfix.md, FILESTRUCTURE.md, README.md.
- Wrote interface specs so parallel agents can't collide: `docs/SPEC-WORLD-DATA.md` (pipeline contract), `docs/SPEC-TEXTURES.md` (atlas contract), `docs/SPEC-ENGINE.md` (engine contract).
- Dispatched 3 parallel subagents (work orders in `work/`): A = real-data pipeline (Overture + Copernicus DEM + zones/trees/props + minimap), B = PBR texture atlas (ambientCG CC0 + procedural Jaipur facades), C = Three.js streaming world engine + Next.js HUD.
- Mock world generator `scripts/mock/mock_world.py` (placeholder chunks/heightmap/atlas so C develops before real data lands; real pipeline overwrites).
- Pollinations AI art (user's key, model `microsoft/mai-image-2.7-flash`): loading/title screen art in `public/art/`.

### Decisions (locked)
1. **Chunk size 400 m / 20x20** (not 250 m/32x32): fewer draw calls, ~same data volume, ring tuning still fine.
2. **Chunks are gzipped JSON, not GLB**: browser worker does fetch→gunzip→geometry build. Gives us LOD control, Rapier colliders later, tiny git footprint. GLB precompilation rejected for V0.1.
3. **Global heightmap.bin (uint16)** shared by chunks and future physics heightfield; every chunk samples the same bilinear function → zero terrain seams.
4. **Post-processing via three/addons** (EffectComposer + GTAOPass + UnrealBloomPass + OutputPass + SMAA) — no extra deps beyond three; matches the proven prototype values from the user's other-AI chat (golden: sun 0xffcb96 @3.0, fog 0xdca078, exposure 1.05, bloom 0.22; night: windows 0xffb85c @2.0, bloom 0.65).
5. **Props recipes from user-approved prototype**: 3-puff trees, chhatri domes on monuments, black Sintex rooftop tanks, emissive streetlight bulbs.
6. **Texture sourcing**: ambientCG (real CC0 PBR) + procedural PIL (Jaipur pink/jharokha/shopfronts) + AI accents — never a single technique (user's rule).
7. **Secrets**: GitHub PAT and API keys never committed. PAT lives outside the repo at `/home/z/my-project/.secrets/` in the sandbox only.

### Handoff (next session start here)
- Read PLANV1.md → this file → FILESTRUCTURE.md → Bugfix.md.
- Run the app: `cd download/workspace/jaipur-wednesday && npm run dev` (port 3000), or `npm run build && npm start`.
- Regenerate world: `cd scripts/pipeline && ./run_all.sh` (downloads Overture + DEM, rebuilds `public/world/`).
- Next phase per plan: V0.11 hero landmarks or V0.2 Rapier capsule walker.
- Known open items: listed in Bugfix.md at session end.

(Entry finalized at session end — see bottom of this entry for final status.)
