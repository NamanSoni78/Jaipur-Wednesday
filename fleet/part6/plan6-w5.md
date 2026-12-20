# PART 6 — WORK ORDER 5 OF 5 (TERRITORY SWEEP WAVE) — The South & East Ring: re-verification at true resolution

> **You are the fleet agent assigned `plan6/w5`** (GPT ASTRA 6.3, Gemini 4 Neon — any capable
> long-running instance; this wave runs sequentially: engine first, then sweeps in order). You are
> a **TERRITORY SWEEP
> agent**: you own the South & East Ring — **6 Part-5 territories, including the heaviest in the
> game and the civic-garden showcase.** The engine wave `plan6/w1` (directional sun, contact
> shadows, golden-hour script, materials) lands BEFORE your Phase 1. Your work has TWO phases:
> **PHASE 0 starts TODAY on V0.22** (full-res content pass — no engine needed);
> **PHASE 1 is HARD-GATED on the engine merge (tag `v0.23`)** — final re-capture and audit through
> the new engine. The orchestrator (who wrote this order) reviews and merges everything. **This
> order is your complete world — work autonomously, ask nothing, deliver everything. You have NO
> time or token budget. The owner pays for quality.**

---

## 0) THE MISSION (read twice — this round exists to make the pictures stop lying)

"Jaipur Wednesday" is a GTA-6-grade 1:1 Jaipur (8x8 km) in a browser tab. **V0.22 merged all 25
Part-5 territories: 559,739 placements, 6,598 recipes, every structural gate green.** But two
uncomfortable truths sit side by side:

1. **The Part-5 fleet judged its own work at 512x320-800x450** — below the ordered 1280x800. At
   true resolution, sins invisible at half-size pop out: z-fighting, floating clutter, stretched
   textures, buried slabs, LOD pop-in, dead materials.
2. The orchestrator's independent VLM audit (`fleet/reports/PART5-INTEGRATION-V022.md`) scored
   every sampled frame **2–3/10 against the GTA-6 bar**: flat ambient, weak contact shadows,
   washed golden hour, clay materials. That half is ENGINE debt — the `plan6/w1` engine wave fixes
   it (it precedes your Phase 1). It is NOT yours to fix.

**YOUR JOB — two phases, two PRs:**

| Phase | The target |
| --- | --- |
| **A. PHASE 0 — the full-res content pass** (starts today, V0.22) | At TRUE 1280x800: find every CONTENT defect in your 6 territories, FIX them in your territory files, prove the kills with before/after pairs. Plus: build your waypoint grid, stress the capture rig at full res (feeds w1), baseline-ledger scored honestly. |
| **B. PHASE 1 — the verdict pass** (gated on tag `v0.23`) | Re-shoot your whole slice through the new engine, audit with your native vision against the GTA-6 rubric, honest 1-to-1 ledger, **>= 60 approved frames per territory**. |

The owner's standing verdict: **"I WANT 1:1 GTA 6 level!"** Your slice carries the modern vertical
south, the highway with its vehicles bonus, and Statue Circle — the civic gold-hour postcard.

**One special duty:** z28 (p5w23) was orchestrator-hotfixed at V0.22 — a road-policy resolver
deduplicated lapping road tiles and 214 gap-fill tiles were laid on the official centerlines after
the Part-5 agent shipped 2,599 placement conflicts behind a "PASS" claim. **Your Phase 0 verifies
that hotfix visually at full resolution** (road continuity, kerb alignment, nothing clipped) and
reports any regression. Trust, but verify — that is the job.

## 1) PROJECT & ACCESS

- **Repository: https://github.com/NamanSoni78/Jaipur-Wednesday**
- **Baseline: commit `7cdb5f2913dec31f29c221f246e4ed85c6b4190d` (V0.22 production + Part-6 dispatch).**
- Phase-0 branch: `plan6/w5`. Phase-1 branch (later, from the engine merge): `plan6/w5-p1`.
- **GitHub authentication: use the credential provided to you by the owner in your own chat.
  NEVER write it into ANY file — commit, doc, script, or log.** The previous PAT was revoked because
  an order file embedded it. The one credential intentionally shared in orders is the Pollinations
  key (section 8).
- Commit prefix: `P6W5:`. Commit early and often; push at milestones; the ledger JSONL is your
  resumable state.
- **TWO PRs, in sequence** (see section 9): Phase 0 opens `Part6 W5 (Phase 0): South & East Ring — full-res content pass`;
  Phase 1 opens `Part6 W5 (Phase 1): South & East Ring — engine verdict pass`.
  **NEVER merge your PRs. NEVER push to main.** If main moves: `git fetch origin && git rebase
  origin/main`, re-run your gates, keep going.

## 2) MANDATORY FIRST STEPS (in this order)

1. **Read (do not skim):** `fleet/SHARED_RULES.md` -> `fleet/reports/PART5-INTEGRATION-V022.md`
   (the VLM audit section is your defect vocabulary) -> **your 6 Part-5 law files cover-to-cover**
   (section 3 table) -> your territories' dossiers (`public/world/part2/<zone>/dossier.md`) and
   Part-5 reports (`fleet/reports/part5-wN-report.md`).
2. `npm install` -> `npm run dev` (port 3000). Walk your 6 territories (URL params:
   `?pos=x,z&alt=&heading=&pitch=&t=<hour>&tier=potato|low|high|ultra&rd=<renderDist>&auto=1&pr=1`).
   Headless software GL is SLOW (~0.2-1 fps) — poll until streaming settles.
3. **Check the engine gate NOW:** `git fetch origin --tags && git rev-parse -q --verify v0.23^{commit}`.
   Almost certainly absent at your start (expected). If it is ALREADY present, still do Phase 0
   properly — your content fixes are prerequisites for a meaningful Phase 1.
4. Begin Phase 0 (section 4): baseline grid, waypoints, rig stress, defect register.

## 3) YOUR TERRITORY — THE EXCLUSIVE ZONE (THE LAW)

**You are the sole owner of this slice. Nobody else may touch it; you may not touch anything
outside it.** Your slice = 6 Part-5 territories, 6 zones, 85 chunks:

| Part-5 work | Territory | Zones | Chunks | Your law file (read it cover-to-cover) |
| --- | --- | --- | --- | --- |
| p5w19 | The Modern South: Malviya Nagar North & Gopalpura (HEAVY) | z24 | 12 | `fleet/part5/part5-work19.md` |
| p5w20 | The Southeast Giant: Southeast Core, Galtaji & Bapu Nagar (HEAVIEST) | z25 | 21 | `fleet/part5/part5-work20.md` |
| p5w21 | The Highway: Ajmer Road & Science Park West (vehicles bonus) | z26 | 15 | `fleet/part5/part5-work21.md` |
| p5w23 | The Junction: Jaipur Junction South & Bhankrota (z28 hotfix verify) | z28 | 15 | `fleet/part5/part5-work23.md` |
| p5w24 | The Craft South: Sanganer & Airport South | z29 | 15 | `fleet/part5/part5-work24.md` |
| p5w25 | The Civic Garden: Statue Circle, Central Park & Tonk Road South (SHOWCASE) | z30 | 7 | `fleet/part5/part5-work25.md` |

**Each Part-5 order's §3/§7 territory law is YOUR law, unchanged:** the same chunk lists, the same
`handmade_<zone>` + `handmade_p5wN` namespaces, the same dossiers, the same duties (p5w19/p5w20 are
heavy — density systems, not hand-placement; p5w21 carries `catalog/vehicles/**` bonus ownership;
p5w25 is the lightest, deepest-polish showcase). Boundary law too: your placements stay inside
your chunk list; document seams, never fix a neighbor's chunk.

**NEW Part-6 additions you own:**
- `fleet/part6/w5/` — your vision ledger + frame index (one dir, all 6 territories)
- `research/qa/part6-w5/` — capture harness, waypoints, rig stress, before/after pairs, frames
- `fleet/reports/part6-w5-report.md` — your running log + final report (the only markdown you own
  besides your dossiers)

**FORBIDDEN (instant reject):** `src/**`, `rust/**`, `src/wasm/**`, `tools/**` (RUN them, never
edit — `tools/qa/v022/**` is w1's), `public/assets/objects/index.json` (regenerate via
`npm run objects:index` only), other territories' files, `worklog.md` / `Bugfix.md` /
`FILESTRUCTURE.md` / `PLANV1.md` / `package.json`.

**THE ENGINE IS NOT YOURS.** If a frame fails because the light is flat, the shadows are weak, or
materials read like clay — that is `plan6/w1`'s domain, already in flight. Log it in your
engine-defect register; NEVER patch `src/engine` to "help". Engine files touched by a sweep agent
= PR rejected outright.

## 4) PHASE 0 — THE FULL-RES CONTENT PASS (start today, no gate)

1. **Capture harness.** Build `research/qa/part6-w5/capture_w5.mjs` on the proven pattern
   (`research/qa/part1-objectlab/capture_objectlab.mjs` + `tools/qa/v021_capture.mjs` — playwright +
   fixed cameras). **HARD RULE: every frame EXACTLY 1280x800.** The Part-5 fleet shipped
   512x320-800x450 and hid their sins — that loophole is closed. A pixel-dimension check runs at
   review; upscaled frames are rejected on sight. RAM discipline (~4 GB VM): ONE scene per page
   load; `rd<=900`; `pr=1`; close the page between scenes; poll the HUD until streaming settles.
   p5w20's 21 chunks are the largest single load in the game — split your grids per-zone, never
   per-slice.
2. **Waypoint grid per territory.** Inherit the Part-5 cameras where they exist
   (`research/qa/part5-wN/*.mjs` + `fleet/part5/wN/vision-ledger.jsonl`); verify each camera still
   resolves the intended spot; extend to **>= 25 cameras per territory** (8+ street-level, 4+ hero
   setpieces, 3+ intersections, 3+ rooftops/terraces, 2+ skylines from your rect edge looking IN,
   3+ ground-level closeups, 2+ water/garden/yard where present). Commit the grid as JSON
   (`research/qa/part6-w5/waypoints-<territory>.json`) — Phase 1 re-shoots the SAME cameras,
   frame-comparable.
3. **Baseline ledger.** >= 6 frames per territory (2 hero spots x day t=10 / golden t=17.5 / night
   t=21.5) at 1280x800, scored HONESTLY with the 12-item rubric (section 6). Expect 2-4/10 — the
   engine is known-flat; **record the truth: a 10/10 baseline ledger is a BUG-0066-class violation.**
4. **Rig stress test.** At 1280x800 on SwiftShader: time per frame, peak memory, failures/OOMs,
   page-load counts -> `research/qa/part6-w5/rig-stress.md`. This feeds w1's capture-rig work —
   be precise, with numbers.
5. **Defect register.** `research/qa/part6-w5/defects.md` — every defect visible at full res, each
   tagged **CONTENT** (you fix it now) or **ENGINE** (w1's — log with frame + symptom). Content
   examples: buried/floating placements, z-fighting facades, stretched textures, wall gaps, dead
   empty lots, clutter soup, LOD pop-in inside your render distance, wrong materials for the
   district. **z28 (p5w23): verify the V0.22 road-policy hotfix — no lapping tiles, no clipped
   buildings/carts/lights, kerbs continuous through junctions; regressions go in this register as
   CONTENT with `hotfix-regression` flag.**
6. **FIX every CONTENT defect** (your territory files only — full Part-5 §4 rebuild authority
   applies inside your slice; if the hotfix itself regressed, fix it and flag it loudly in your
   report). After fixes, re-run per zone:
   `python3 tools/part2/qa_zones.py --zone zNN` (**0 errors — non-negotiable; z28 especially**),
   plus `python3 tools/objects/qa_objects.py --category handmade_p5wN` for each namespace you
   touched (including `catalog/vehicles/**` if you exercised your bonus),
   `npm run objects:index` if recipes changed, `python3 tools/textures/qa_textures.py` if textures
   changed, `npm run grade -- --json` (buried/float <= 1% of your slabs).
7. **Before/after pairs** at 1280x800: baseline vs fixed, same camera/slot — **>= 10 pairs across
   the slice, at least one per territory.** This is the Phase-0 proof: the register's CONTENT column
   must be visibly dying.
8. **Push branch `plan6/w5`, open the Phase-0 PR** (title in section 1). Phase 0 ends when the
   register's CONTENT column is empty and all content gates are green. The orchestrator merges
   Phase-0 PRs as V0.22.x content hotfixes — they do NOT wait for the engine.

## 5) PHASE 1 — THE VERDICT PASS (HARD GATE: tag `v0.23`)

**The check (run every session):**
```bash
git fetch origin --tags && git rev-parse -q --verify v0.23^{commit} && git merge-base --is-ancestor v0.23 origin/main && echo PHASE1-READY
```
- **Not ready (expected at your start):** finish Phase 0, push everything, write `AWAITING v0.23`
  at the top of your report, and STOP. **Do NOT run Phase-1 captures on the old engine — the engine
  IS the point; old-engine frames are wasted evidence and will be rejected.**
- **Ready:** `git checkout -b plan6/w5-p1 origin/main` (your Phase-0 content is already merged into
  it), re-run your zone/namespace gates (content must still be green), then:
  1. **Re-shoot the full grid:** every territory, every waypoint, day (t=10) / golden (t=17.5) /
     night (t=21.5); dawn (t=6) welcome as bonus. **>= 60 DISTINCT APPROVED frames per territory**
     (>= 20 golden, >= 20 night among them), >= 120 inspected per territory, final pass rate >= 90%,
     hard rubric items (4 grounding / 5 wall-continuity / 12 stranger-test) at 100%.
  2. **>= 8 close-contact frames per territory** (wall base meets street: kerb, shadow line, AO
     seam) — the VLM audit says that is where the float lives. These count inside the 60.
  3. **>= 3 skyline frames per territory** from your rect edges looking IN (the SE core skyline and
     airport corridor must read at distance).
  4. **Before/after vs Phase-0 baselines:** same camera/slot, V0.22-flat-engine vs v0.23 — >= 10
     pairs across the slice, at least one per territory. The engine delta must be VISIBLE.
  5. **Audit loop:** capture -> INSPECT WITH YOUR OWN EYES -> ledger verdict -> fix (CONTENT) or
     register (ENGINE) -> re-capture the SAME camera -> until PASS. A frame PASSES at `gta6 >= 6`
     with no hard item failed. Score honestly.
  6. **FAIL classification (arbitrated):** every FAIL gets a cause: CONTENT (you fix and recapture)
     or ENGINE (register entry: frame, symptom, suspected system). The orchestrator re-audits a
     sample of your ENGINE tags; tagging content failures as engine to dodge work is a BUG-0066-class
     violation. Night readability is split: light POOLS in your streets are content (emissives,
     lightEmit anchors — tune them); global exposure/tonemap is engine.
  7. Push `plan6/w5-p1`, open the Phase-1 PR (title in section 1), paste real gate outputs.

## 6) THE VISION LEDGER (1-to-1, sha256, audited)

`fleet/part6/w5/vision-ledger.jsonl` — one line per frame, 1-to-1 with the committed PNGs
(frames live under `research/qa/part6-w5/frames/`):
```json
{"frame":"p5w25_circle02_golden.png","sha256":"<64-hex>","territory":"p5w25","zone":"z30","camera":"circle02","tod":"17.5","size":[1280,800],"phase":"1","verdict":"PASS","gta6":8,"fails":[],"cause":"","fix":"","engine":"<v0.23 commit>","ts":"..."}
{"frame":"p5w23_station01_night.png","sha256":"<64-hex>","territory":"p5w23","zone":"z28","camera":"station01","tod":"21.5","size":[1280,800],"phase":"1","verdict":"FAIL","gta6":4,"fails":["night-readable"],"cause":"ENGINE","fix":"","engine":"<v0.23 commit>","ts":"..."}
```

**THE GTA-6 RUBRIC (12 items — a frame PASSES only if no hard item fails):**
1. Exposure: bright, luminous day; shadows lifted, never crushed.
2. Directional commitment: a SUN exists — key + shadows read; not flat ambient.
3. Night readable: NEVER black — skyglow, warm street pools, believable window glow.
4. Grounding: nothing buried, nothing floating; walls meet the earth (HARD).
5. Wall continuity: property lines read as walls/fences with gates (HARD).
6. Material honesty: stone reads stone, tin reads tin, cloth reads cloth.
7. Wear: lived-in India — dust film, stains, repairs, sun-fade. Pristine = FAIL.
8. Street read: kerbs, shopfront layer, signage density, overhead wires (bazaars).
9. Composition: density with breathing room; no dead empty lots, no clutter soup.
10. Silhouette: skyline and landmark shapes read at 800 m.
11. Color: Jaipur palette (c01-c40) — pink city warmth, not one coat.
12. The stranger test: would a stranger screenshot this and ask "is this GTA 6?" (HARD).

## 7) QA GATES BEFORE EACH PR (paste real outputs, not "passed")

```bash
python3 tools/part2/qa_zones.py --zone z24  # ... every one of your 6 zones, 0 errors
python3 tools/objects/qa_objects.py --category handmade_p5w19  # every namespace you touched, 0 errors
npm run objects:index                                          # if recipes changed
python3 tools/textures/qa_textures.py                          # if textures changed
npx tsc --noEmit                                               # 0 errors — nothing in src/ should have changed
npm run build                                                  # PASS
npm run grade -- --json                                        # buried/float AFTER <= 1% of slabs
node research/qa/part6-w5/capture_w5.mjs                       # final pass >= 90%
```
Plus in the PR body: ledger stats per territory/slot with honest averages, defect register final
state (CONTENT column empty; ENGINE column itemized), rig-stress summary, z28 hotfix verification
verdict, before/after gallery paths, every file touched, honest "known gaps", bugs found in shared
code you did NOT fix.

## 8) POLLINATIONS (AI reference/texture generation — key included per owner)

- **Key:** `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V` (never commit it; it lives in this order only).
  Base URL `https://gen.pollinations.ai/`; models: `microsoft/mai-image-2.7-flash` (12 RPM, batch
  with sleeps), `black-forest-labs/flux.2-klein-4b` (reference images).
- Use for ORGANIC texture fills (plaster weathering, fabric, foliage, terrain detail) and reference
  boards for your territories' real-world spots (Statue Circle at golden hour, Ajmer Road traffic
  dusk, Sanganer workshop streets); geometric/text/UI stays crisp SVG per the Part-1 spec. Save
  under `public/assets/objects/tex/handmade_p5wN/` (recipes) or `research/qa/part6-w5/` (reference
  boards). `tools/textures/pollinations.py` has the pacing logic — reuse it.

## 9) THE TWO PRs

- **Phase 0** — branch `plan6/w5`, title: `Part6 W5 (Phase 0): South & East Ring — full-res content pass`.
  Body = section 7 checklist with REAL outputs + your report contents + the defect register with
  CONTENT column empty. This PR merges as a V0.22.x content hotfix — it does NOT wait for the engine.
- **Phase 1** — branch `plan6/w5-p1` (only after the v0.23 gate passes), title:
  `Part6 W5 (Phase 1): South & East Ring — engine verdict pass`. Body = the same discipline plus
  per-territory verdict tables and before/after engine pairs.
- **NEVER merge your own PRs. NEVER push to main.** The orchestrator reviews, audits the ledger
  against the frames, and merges.

## 10) DISCIPLINE

- No time/token budget — the bar is not "better than V0.22", the bar is: **a stranger screenshots
  your territory and asks "is this GTA 6?"**
- Honest ledgers only. The orchestrator has rejected fleet work for inflated claims (BUG-0061,
  BUG-0066 — a PR body claiming PASS while the branch ships 2,599 errors) and will again. Your
  PR claims WILL be re-verified against your branch HEAD.
- Commit early/often (`P6W5: …`), push at milestones, rebase on main drift.
- Do NOT bump package.json; do NOT touch `worklog.md`/`Bugfix.md`/`FILESTRUCTURE.md` — your report
  is your voice, the orchestrator consolidates.
- If the sandbox dies: the branch is your backup; the ledger JSONL is your resumable state.

**Now begin: clone, read section 2, check the v0.23 gate, build the harness, and take your 6
territories to true resolution until your own eyes call them GTA 6.**
