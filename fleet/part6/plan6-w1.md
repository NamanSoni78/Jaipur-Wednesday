# PART 6 — WORK ORDER 1 OF 1 (ENGINE WAVE) — The Fidelity Pass: making the pictures match the world

> **You are GPT ASTRA 6.3 agent instance `plan6/w1` (single agent — the engine is one exclusive
> territory, parallelism buys nothing here).** The orchestrator (who wrote this order) will review
> and merge your PR. **This order is your complete world — work autonomously, ask nothing, deliver
> everything. You have NO time or token budget. The owner pays for quality.**

---

## 0) THE MISSION (read twice — you exist because the world is built and the pictures are lying about it)

"Jaipur Wednesday" is a GTA-6-grade 1:1 Jaipur (8x8 km) in a browser tab. **V0.22 just merged the
Part-5 territory wave: 559,739 placements, 6,598 recipes, every hard gate green — the world is
structurally GTA-6-shaped.** The orchestrator's independent VLM audit (8 frames, showcase +
debt territories) scored **2–3/10 against the GTA-6 bar on every single frame**, and the failure
mode was IDENTICAL on all of them:

- **flat ambient** — no directional commitment; everything reads evenly lit
- **weak/no contact shadows** — buildings and props float visually even when geometrically snapped
- **washed golden hour** — the golden slot is not warm, not low, not directional
- **material flatness** — surfaces respond like matte clay; wear/contact response absent

The V0.21 session recorded the same debt and deferred it. **You are the deferred work. Your job
is the gap between "everything checks green" and "it looks like GTA 6".** The owner's standing
verdict: "I WANT 1:1 GTA 6 level!"

**YOUR JOB — one front, one PR:**

| Front | The target |
| --- | --- |
| **THE LIGHT** | Directional sun commitment: real key light per time slot, cascaded shadow maps with contact-grade near cascade, ambient that models sky/ground bounce — not a flat fill. |
| **THE COLOR** | Golden-hour color script (low sun, long shadows, warm key / cool fill split), per-slot exposure + tonemap (ACES-class) calibration, night that keeps the V0.21 readability gains. |
| **THE MATERIAL** | Surfaces that respond: wear/contact-AO response in the bake/atlas path, specular separation per material family, ground breakup that reads under directional light. |
| **THE PROOF** | A 6-location x 3-time x preset capture grid at **1280x800** (the Part-5 fleet ignored this resolution — you may not), VLM-audited, ledger 1-to-1, **>= 400 distinct approved frames**, plus before/after pairs against V0.22 main. |

## 1) PROJECT & ACCESS

- **Repository: https://github.com/NamanSoni78/Jaipur-Wednesday**
- **Baseline: commit `0a52d1af` (V0.22.0 production, tag `v0.22`).** Branch from it: `plan6/w1`.
- **GitHub authentication: use the credential provided to you by the owner in your own chat.
  NEVER write it into ANY file — commit, doc, script, or log.** The previous PAT was revoked
  precisely because an order file embedded it (129 occurrences scrubbed from `fleet/` at V0.22).
  The one credential that IS intentionally shared in orders is the Pollinations key (section 7).
  ```bash
  git clone https://github.com/NamanSoni78/Jaipur-Wednesday.git   # auth via your chat credential / credential helper
  cd Jaipur-Wednesday && git checkout -b plan6/w1
  ```
- Push your branch, open **ONE PR**: `Part6 W1: The Fidelity Pass — directional light, contact shadows, golden script, material response (engine)`.
  **NEVER merge your PR. NEVER push to main.** If main moves while you work:
  `git fetch origin && git rebase origin/main`, re-run your gates, keep going.

## 2) MANDATORY FIRST STEPS (in this order)

1. Read: `worklog.md` (V0.22 + V0.21 entries), `docs/SPEC-ENGINE.md`, `fleet/reports/PART5-INTEGRATION-V022.md`
   (the VLM audit section is your requirement list), `src/engine/` in full, `fleet/reports/part1-w22-THEME.md`
   (the look bible — your color script must implement ITS palette, not invent one).
2. Run the game (`npm run dev`), walk the 6 canonical QA locations (Jal Mahal ghat, Ramganj Chaupar,
   Statue Circle, Hawa Mahal bazaar, Nahargarh ramp, Tonk Road corridor) at day/golden/night. Screen-record
   your honest first impressions — that recording is your BEFORE evidence.
3. Read `tools/qa/v021/` (the battery you must extend, not replace) and `tools/qa/ledger-v021/ledger.jsonl`
   (the ledger schema — yours goes to `tools/qa/ledger-v022/ledger.jsonl`).

## 3) YOUR TERRITORY — THE EXCLUSIVE ZONE (THE LAW)

You own **the engine's light/color/material pipeline** and nothing else:

- `src/engine/**` (lighting, postfx, tonemap, sky/celestial, water — color/response side)
- `src/game/objects/part2Atlas.ts`, `part2Loader.ts`, `objectlab/scene.ts` — material response wiring ONLY
  (texture/bake-side: wear/contact-AO in the BC7 bake parameters)
- `rust/crates/jw-bake/**` + `src/wasm/**` — ONLY if the bake gains wear/contact-AO channels
  (rebuild wasm and commit the pkg outputs, like plan3 did)
- `tools/qa/v022/**` — NEW battery (capture grid, VLM audit, ledger tooling)
- `tools/qa/ledger-v022/` — your ledger + frames
- `research/qa/plan6/` — your evidence dir

**You do NOT touch:** `public/world/**`, `public/assets/objects/catalog|tex/**` (except regenerating
bake outputs via tooling), `fleet/**`, zone chunk data. World content is FROZEN at V0.22 — your job
is to make it LOOK right, not to change it. If a placement looks wrong, report it in the PR (the
orchestrator hotfixes content), do not edit chunks.

## 4) THE TECHNICAL PROGRAM (concrete, measured, per-slot)

Calibrate per **time slot** (dawn / day / golden / night) x **preset** (potato/low/high/ultra):

1. **Sun as a commitment, not a hint.** One real DirectionalLight per slot with physically-plausible
   Jaipur solar angles (extend `celestial.ts`), shadow cascade tuned so the NEAR cascade resolves
   contact shadows (cm-scale at player range). Shadow budget per preset; PCFSoft-class filtering;
   no shadow acne on stucco/plaster normals.
2. **Ambient that models the world.** Hemisphere/IBL-style split (sky color -> ground bounce), NOT a
   flat fill. Night keeps the V0.21 light-pool readability (street/shop/temple pools) — verify with
   the existing night gates, do not regress them.
3. **Golden hour as a script.** Low warm key (the Theme-Bible golden ramp), cool fill from opposite
   sky, long shadows, exposure pulled to protect highlights on pink lime plaster (the #1 surface).
   The V0.21 audit verdict was "not warm enough in the golden slot" — that exact failure mode is
   your acceptance test.
4. **Tonemap/exposure per slot.** ACES-class filmic curve, per-slot exposure, bloom tuned to the
   prototype values already proven (golden bloom 0.22, night windows 0.65). No flat-log washouts.
5. **Material response.** Wear/contact-AO channels in the bake path (BC7); specular separation per
   family (metal rooftops/tanks vs lime plaster vs fabric awnings vs asphalt); ground breakup
   (kerbs/shoulders) must cast/receive so streets read as STREETS under directional light.
6. **Rust where it wins** (your call, plan3 precedent): bake-side AO/wear generation in
   `jw-bake` if the numbers justify; keep the JSON authoring path unchanged for the fleet.
7. **Perf law:** NO frame-time regression vs V0.21 bench (`npm run bench:wasm` + `tools/part2/bench_live.py`
   shape). Budget the shadow cascade so potato preset still ships. Print before/after benches in the PR.

## 5) THE VISION PROTOCOL — THE HARD GATE (>= 400 APPROVED FRAMES, 1280x800)

- Capture grid: the 6 canonical locations x {dawn, day, golden, night} x {potato, high} — **>= 400
  DISTINCT frames at 1280x800** (never smaller; the Part-5 fleet shipped 512x320-800x450 and it
  hid their sins — that loophole is closed).
- Every frame: ledger record (`tools/qa/ledger-v022/ledger.jsonl`, schema: frame file, location, slot,
  preset, verdict PASS/FAIL, score 0-10, what-was-wrong, fix applied). FAIL -> fix -> recapture.
  The ledger must show the FAIL->fix loop, not a wall of PASSes.
- **Audit each frame with your NATIVE VISION against the GTA-6 reference feel** (directional
  commitment, contact grounding, material response, color script). Score honestly; the orchestrator
  WILL re-audit a sample and a 3/10-with-PASS-ledger is a BUG-0066-class process violation.
- Before/after pairs: same 6 locations x 3 slots vs V0.22 main (checkout a worktree, capture, compare).
- Include at least 12 close-contact frames (building base meets street: kerb, shadow line, AO seam) —
  this is where the VLM audit says the float lives.

## 6) QA GATES BEFORE THE PR (paste real outputs, not "passed")

1. `tsc --noEmit` 0 errors; `npm run build` PASS.
2. `tools/qa/v021/` battery green (parity, atlas, 15 unit tests) — no regressions.
3. `tools/qa/v022/` battery green: capture grid completes headless, 0 page errors, ledger complete.
4. `qa_objects.py` + `qa_zones.py --zone z28` still PASS 0 errors (you did not break content).
5. Bench printout: before/after frame-time, upload, draw-call deltas per preset.
6. Rust: `cargo fmt + clippy + tests` green if you touched `rust/**` (commit rebuilt `src/wasm/pkg/`).
7. Ledger stats: >= 400 distinct PASS frames, FAIL->fix loop visible, per-slot score averages —
   **report the honest average; a 10/10-everything ledger reads as fake and will be audited harder.**

## 7) POLLINATIONS (AI reference/texture generation — key included per owner)

- Key: `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V` — models `microsoft/mai-image-2.7-flash` (12 RPM) and
  `black-forest-labs/flux.2-klein-4b` (reference images). Docs: https://gen.pollinations.ai/docs/
- Use for: golden-hour reference boards, ACES curve comparison stills, material reference plates
  (worn lime plaster under low sun), NOT for in-game textures (those live in the BC7 pipeline).
- `tools/textures/pollinations.py` has the pacing/fallback logic — reuse it.

## 8) THE PR (one PR, everything in it)

- Title as section 1. Body: mission summary, per-slot calibration table (exposure/sun angle/shadow
  cascade), the 400-frame ledger stats + honest averages, before/after gallery paths, bench deltas,
  FAIL->fix highlights (3 best saves), residual debt list (honest).
- Mention the orchestrator review criteria explicitly — you know them, meet them.

## 9) DISCIPLINE

- NEVER merge your PR; NEVER push main; NEVER commit credentials (your GitHub auth is chat-provided,
  the Pollinations key above is the only intentional shared secret).
- Version discipline: do NOT bump package.json (the orchestrator versions at merge).
- If the sandbox dies: the branch is your backup — push often; the ledger JSONL is your resumable state.
- The owner's bar is a reference image from GTA 6 next to your frame, and a stranger pointing at
  yours saying "that one's the game". Every decision you make is downstream of that test.
