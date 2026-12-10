# WORK ORDER 14 — DAY/NIGHT LIGHTING, BLOOM, SHADOWS & GRADE (Gemini quality track)

## Who you are

You are W14, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner selected the 4 Gemini-track agents for PRECISION quality work. You own the CAMERA-SIDE LOOK: exposure, tone mapping, bloom, AO, shadows, and the day-night color grade. The owner's words about the current state: "the day has super bad lighting, even bloom makes things worse", "NIGHT IS TOO TOO TOO WORSE", "BLOOM IS SUPER SUPER BAD". This is the most user-visible work order in the fleet — the final image everyone will judge. Reference-driven look-dev, "actual human work, not vibe-coded AI slop."

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER: `README.md` → `PLANV1.md` → `worklog.md` (top — prototype "golden" values from the other-AI chat are in the V0.1.0 decision #4: sun 0xffcb96 @3.0, fog 0xdca078, exposure 1.05, bloom 0.22; night windows 0xffb85c @2.0, bloom 0.65) → `FILESTRUCTURE.md` → `Bugfix.md` (**BUG-0021 day white-out + bloom, BUG-0022 night, BUG-0018 history**) → `docs/SPEC-ENGINE.md` (lighting presets table) → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w14` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): `src/engine/postfx.ts` · `src/engine/engine.ts` (LIGHT VALUES ONLY — W13 owns loop/scheduling) · `src/components/GameShell.tsx` (postfx settings UI) · `fleet/reports/w14-*.md` · `research/qa/`.
3. Do NOT touch `sky.ts`/`materials.ts` (W12 owns sky/fog colors + emissive page), `chunkStreamer.ts` (W13), `water.ts` (W11).
4. No questions — decide, document, continue. 5. QA GATE: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (PASS) + screenshot evidence at EVERY claim (see the SWGL caveat below).
6. Reports to `fleet/reports/w14-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often. 8. No emojis, English only.

## How to run + THE SWGL CAVEAT

The sandbox renders on headless software GL, and **day scenes with GTAOPass/UnrealBloomPass white out there (BUG-0018)** — the SAME signature the owner saw on their real GPU (BUG-0021). So you have BOTH a repro and a trap: reproduce it on SWGL, but validate your reasoning analytically (energy math) and with passes-off A/B shots, because SWGL's half-float target handling is itself suspect. For each fix, produce: (a) the math (why threshold X with exposure Y cannot bloom the sky), (b) SWGL evidence where it renders, (c) a checklist for the owner's real-GPU verification at merge time.

## YOUR MISSION (in order)

### 1. KILL THE DAY WHITE-OUT (BUG-0021 — the owner's #1 complaint)
Hypotheses to test IN ORDER, with evidence:
- **H1 (most likely): bloom threshold below scene brightness.** UnrealBloomPass defaults: threshold ~0, strength, radius. With ACES exposure ~1.05 and a bright sky (~1.5–3.0 HDR), a threshold < 1 makes the ENTIRE SKY bloom over the city = milk wash. Fix: threshold ≥ 1.0 + soft knee 0.4; bloom must only catch emissives (windows @ night, street bulbs, sun disc) and specular hits.
- **H2: GTAOPass intensity/radius excess on bright albedo.** A/B: ao=0 vs ao=1 with bloom OFF — if the white wash persists partially, GTAOPass is also bleeding (SWGL half-float suspicion from BUG-0018 — test with its intensity swept 0→1).
- **H3: tone-mapping + exposure double-apply.** EffectComposer OutputPass applies tone mapping; verify the renderer isn't ALSO applying ACES before the composer (double tone map = crushed whites).
- Fix per findings; add a day-time BLOOM LUT-style curve: bloom strength by sun elevation (high sun: 0.15 subtle; golden hour: 0.35 warm; night: 0.55 around emissives only).
- ACCEPTANCE: `?t=11&pr=1&rd=1000&pos=1359,1477&alt=250&bloom=1&ao=1` and `?t=16.7&...` render WITHOUT white-out on SWGL (or, if SWGL itself is the blocker, with bloom=1&ao=0 + your math proving the real-GPU case); sky stays blue, buildings readable.

### 2. NIGHT PASS (BUG-0022 — "TOO TOO TOO WORSE")
- Exposure curve vs sun elevation: implement a smooth auto-exposure ramp (day EV 0 → night +1.5..+2.0 EV) so night is LIT-BY-CITY, not pitch black. Manual `t` slider must respect it.
- Ground visibility: add a night ambient floor — hemisphere light (sky 0x2a3552 / ground 0x1a1512, intensity ~0.25 at night) so streets read; the city glow (light pollution dome above the horizon) belongs to W12's sky — coordinate in your report.
- Streetlight pools: engine already has emissive bulbs; add real illumination: cap the count to the N nearest ring-1 lights (~24–40) as THREE.PointLights (warm 0xffb85c, distance ~18 m, decay 2, intensity ~8) — pool the lights, update on stream events. This is THE night fix for street reads.
- Window emissive at night: verify the prototype value (windows 0xffb85c @2.0) against the new exposure; tune so bazaars GLOW warm but don't bloom-wash whole blocks.
- ACCEPTANCE: `?t=2&pr=1&pos=1357,1525&alt=15` (Johari at night): street readable, warm pools under lamps, windows glowing, sky still dark with stars; same for MI Road and a village shot (sparser glow).

### 3. SHADOWS
- Audit acne/peter-panning at fort walls (long morning shadows): bias/normalBias sweep, document chosen values; shadow camera near/far fit to ring-1 (700 m → tight frustum, higher effective resolution).
- Shadow map size: default 2048; verify 2048 is crisp at street level on the walled city; keep the 4096 option.
- Sun movement: shadow refresh throttling is W13's loop territory — coordinate; you own the light settings.
- ACCEPTANCE: 08:00 fort wall shot — clean crenele shadow edges, no acne stripes on pink walls; street-level contact shadows present under eaves.

### 4. COLOR GRADE (the GTA-6 feel)
- Per-time grade table in engine.ts: saturation/contrast/lift per hour bucket (dawn pink-lift, noon clean, golden hour warm+contrast, dusk amber, night teal-shadow + warm emissives). Implement as a final grade pass (or renderer-level values if a new pass is too heavy — justify with W13's budgets).
- The reference bar: golden-hour Johari Bazaar from Badi Chaupar must feel like the GTA 6 trailer's warm Vice City streets (saturated warm key, deep shadows, bloom ONLY on speculars/sun).
- ACCEPTANCE: 3 hero shots (08:00 / 17:30 / 21:00) at `pos=1450,1450&alt=25&t=X` compared against a written reference description in your report; a "grade table" documenting every hour bucket's values.

### 5. REPORT (→ fleet/reports/w14-report.md)
- The H1/H2/H3 evidence chain for BUG-0021 with numbers.
- The real-GPU verification checklist (exact URLs, what to look for) — the orchestrator runs this at merge.
- Grade table, exposure curve values, light-pool implementation notes + W13/W12 coordination notes.
- Proposed BUG-XXXX entries.

## Deliverable

Branch `fleet/w14` pushed + PR opened (head `fleet/w14`, base `main`) via the API (SHARED_RULES §7). PR body: summary + per-bug evidence + grade table + files touched + real-GPU checklist. Reports committed in branch.
