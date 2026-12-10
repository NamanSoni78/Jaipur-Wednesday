# WORK ORDER 13 — PERFORMANCE & RENDERING BUDGETS (Gemini quality track)

## Who you are

You are W13, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner selected the 4 Gemini-track agents for PRECISION engineering. You own FRAME RATE: the streaming pipeline, LOD budgets, draw-call reduction, memory and hitching. The owner's real laptop (decent iGPU) got 20–25 FPS at MINIMUM settings — your job is to make it fly. 20 FPS → 45+ at rd=600.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER: `README.md` → `PLANV1.md` → `worklog.md` (top — BUG-0019 fixed ring scaling, you validate it) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w13` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): `src/engine/chunkStreamer.ts` · `src/engine/engine.ts` (loop/scheduling/dispose ONLY — W14 owns light values) · `public/workers/chunkWorker.js` (LOD/budget sections ONLY — W11 owns ground/base/water sections; surgical hunks) · `src/components/GameShell.tsx` (stats + settings UI) · `fleet/reports/w13-*.md`.
3. Do NOT touch `sky.ts`/`materials.ts`/`postfx.ts` (W12/W14), chunk data (W1–W10), `water.ts`/`heightfield.ts` (W11).
4. **Visual budget law:** ring-1 (≤ ~350 m of the camera) visuals MUST NOT degrade. Everything you cut is DISTANCE detail. If a change alters ring-1 at 60 fps-class hardware, it is wrong.
5. No questions — decide, document, continue. 6. QA GATE: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots proving ring-1 visual parity.
7. Reports to `fleet/reports/w13-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
8. Commit early/often. 9. No emojis, English only.

## How to run + THE MEASUREMENT PROBLEM (read carefully)

The sandbox renders on headless software GL (~0.2–1 fps) — you CANNOT measure real FPS there. The owner's iGPU is the target rig. Therefore you work with PROXY METRICS + instrumentation:

- Extend the HUD stats (`GameShell` + engine event bus) to report: total tris, draw calls (by layer), geometry memory (renderer.info.memory), worker build ms (avg/p95 per chunk), upload queue depth, stream hitches (frames where > 1 geometry upload landed), JS heap.
- Add `?bench=1`: auto-camera path (orbit spawn at fixed radius, 60 s), logs a metric snapshot JSON to console + a downloadable blob — so the OWNER can paste you real numbers. Document the exact run procedure in your report so the orchestrator can rerun it after merge.
- Acceptance numbers below are PROXY metrics (tris/calls/memory/build-ms), chosen to predict iGPU performance. State your reasoning for each budget.

## YOUR MISSION (in order)

### 1. BASELINE + VALIDATE BUG-0019
Build the metric table at rd tiers 80 / 400 / 600 / 1000 / 1400 / 2000 (rd slider now goes to 80 m; ring radii scale with it). Verify chunk counts and tris actually FALL as rd drops (the BUG-0019 fix). Record: tris, calls, chunks/ring, worker build ms.

### 2. TRIANGLE BUDGETS (worker LOD)
Current: per-floor wall strips everywhere (BUG-0011 fix) — beautiful at street level, wasteful at distance. Ring rules:
- Ring 2 (350–~1200 m): buildings with `f` ≥ 2 emit ONE strip per floor BUT skip the horizontal subdivision cap? No — better: emit single-quad-per-wall (the pre-BUG-0011 behavior) for ring 2 — the v-range stretches but at >350 m the facade pattern is sub-pixel anyway. Keep 4 m u-subdivision (kills z-fighting shimmer).
- Ring 3: as today (simplified + small buildings dropped) — verify the 60 m² cutoff; consider raising to 80 m² if VLM shows no loss at 1.4 km.
- Ground grid: ring 2/3 chunks 51×51 → 26×26 (~15.8 m spacing, still smooth at distance).
- ACCEPTANCE (proxy): total tris at rd=600 ≤ 450k; at rd=1000 ≤ 800k; at rd=2000 ≤ 1.4M (from ~2.0M). Ring-1 street shot at Johari Bazaar pixel-identical to before (screenshot diff).

### 3. DRAW-CALL BUDGET
- Current ~256 calls at rd=2000 (8 meshes/chunk × ~32 chunks). Options (pick, justify, implement): merge chunk ground+roads+water into one geometry per chunk (same material atlas — the worker already outputs separate arrays; merging in the worker's out() is cheap), leaving buildings/roofs/props separate; that is 8→6 per chunk.
- Frustum: three.js frustum-culls per mesh — chunk-sized meshes are coarse; leave as-is, document.
- Shadow pass: casters already ring-1-only — verify; shadow map redraw on sun movement is the bigger cost (engine loop) — check the update cadence (every frame? throttle to every N frames when the sun angle moved < epsilon).
- ACCEPTANCE (proxy): calls at rd=600 ≤ 70, at rd=1000 ≤ 110, at rd=2000 ≤ 190.

### 4. STREAMING + HITCH ELIMINATION
- Upload path: `UPLOADS_PER_FRAME = 1` and the upload queue — measure queue depth during a 400 m sprint (proxy: log spikes). If depth grows > ~6, raise per-frame uploads adaptively (frame-time aware: upload 2 when last frame < 12 ms, 0 when > 24 ms).
- Worker pool: `WORKER_COUNT = 2` — on the owner's laptop (8+ threads) 3 is likely better for rd changes; make it `min(4, max(2, navigator.hardwareConcurrency - 2))`.
- Dispose cadence + geometry disposal already exists — audit for leaks with renderer.info.memory over a 2 km flight (heap + geometries must return to baseline ±10%).
- ACCEPTANCE: queue depth never > 8 during the bench path; memory stable over the flight.

### 5. SETTINGS PRESETS (GameShell)
Add a QUALITY row: POTATO (rd 600, pr 1, ao 0, bloom 1, shadows 1028/off?), BALANCED (rd 1000, pr 1, ao 1, shadows 2048), CINEMA (rd 2000, pr 1.5, all on). Preset = one click, individual sliders still work. (Names in the settings panel: keep them plain-text, no emoji.)

### 6. REPORT (→ fleet/reports/w13-report.md)
The full metric tables (before/after at each tier), every budget with reasoning, the `?bench=1` run instructions for the owner, ring-1 parity screenshot diffs, proposed BUGs, merge-risk notes for the chunkWorker.js W11 overlap (list your exact hunks).

## Deliverable

Branch `fleet/w13` pushed + PR opened (head `fleet/w13`, base `main`) via the API (SHARED_RULES §7). PR body: summary + metric tables + parity proof + files touched + risks. Reports committed in branch.
