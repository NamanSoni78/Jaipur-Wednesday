# PART 6 — WORK ORDER 7 — ENGINE FIDELITY ITERATION 3: "MAKE IT READ AT DISTANCE"

> Addressee: **GPT ASTRA 6.3 instance** (fresh instance — you are the critical path and the whole fleet this wave).
> Repo: **https://github.com/NamanSoni78/Jaipur-Wednesday** — clone with the credential the owner gives you **in chat only** (never write it into any file, any commit, any branch name).
> Baseline: **`origin/main` @ `fa902ff7` (V0.23.5)**. Branch: **`plan6/w7`** (from that exact commit). Commit prefix: **`P6W7:`**.

## 0) WHY THIS ORDER EXISTS (read first — this is the audit you are answering)

V0.23.5 merged engine iteration 2 (contact-shadow receiving mask, PMREM material scaling, ambient
street-life system, at-grade roads). It was merged on owner authority **below the visual bar**.
The orchestrator's independent VLM audit of the 24 committed calibration frames scored:

| Sub-score | Mean | The audit's words |
|---|---|---|
| contact shadows / grounding | **2.38** | "objects appear pasted on the ground", "buildings float on hillside without grounding", "flower beds float above grass" |
| materials | **2.75** | "flat unlit facades read as placeholder blocks", "texture tiling", "painted texture bands instead of geometry" |
| geometry density | **2.62** | "background city is scattered billboard-like boxes", "repeated frontage", "flat low-poly water plane" |
| street life in view | **2.04** | "completely empty street", "no agents" in plaza / ghat / terrace shots |
| lighting / atmosphere | **4.12** | "lamp glow pools float with no cast shadow direction" |
| **overall** | **3.00** | (bar was 5.5) |

What iteration 2 DID land (do not regress it): close-range shop contact strips (pixel-metrics
real), street-life gate **8/8 frames with ≥5 believable agents**, at-grade road continuity, an
honest 616-row ledger with 196 FAILs, and a committed calibration set that **reproduced at
structural correlation 1.000 on the orchestrator's independent rig**. That evidence standard is
now the law — you inherit it.

**The gap is distance.** Every system that reads at 2–4 m fails at 40–80 m: the receiving mask is
32 m camera-local, the near cascade is 36 m, facade variation is invisible at LOD1, life spawns
on road spans only. The GTA-6 first impression is the ESTABLISHING shot. This order exists to
make the world read at distance.

## 1) THE FIVE FRONTS (all mandatory)

### FRONT A — GROUNDING THAT SURVIVES DISTANCE (BUG-0073) — src/engine/contact.ts, sky.ts, engine.ts
- Keep the 32 m receiving mask for close work. ADD a **distance-stable grounding term**: either
  (a) a base-band AO baked into facade/prop LOD materials at y=0..0.5 m (mask or vertex-color
  darkening, cheap, LOD1+), or (b) a far-cascade rebalance so building-side and street-long
  shadows READ at 60–100 m, or (c) both. AO is the backup, the cascades are the fix — a world
  that only looks grounded via AO looks painted.
- **Proof:** ≥ 12 establishing-frame before/after pairs (camera 40–100 m from the subject, golden
  AND day, `high` + `potato`) where AFTER shows a visible grounded shadow line / base band at
  wall bases, plinths, and lampposts. Report a pixel metric (darkPct or edge-contrast delta) per pair.

### FRONT B — MID-DISTANCE FACADE RESPONSE (BUG-0074) — src/game/objects/part2Atlas.ts, surfaceTable.ts, materials.ts
- Break the placeholder-block read at 30–80 m: per-instance facade variation (hash-seeded UV
  offsets, hue/value jitter within family), LOD1 normal-map response, sun-side vs shade-side
  differential (baked hemisphere or normal-based), parapet/chajja silhouette variation in LOD1
  geometry, night window-emissive variation. Kill visible tiling on long facades (metric UVs
  already exist — reuse them).
- **Proof:** ≥ 8 facade comparison pairs at 30–80 m where repetition/tiling is visibly broken.
  Include one Hawa Mahal frontage pair (the audit's named repeat offender).

### FRONT C — LIFE BEYOND ROADS — src/game/life/routes.ts, ambient.ts
- Life currently spawns on road spans only, so plazas, ghat steps, fort ramps, and lake shores
  read dead. Extend the route graph to pedestrian surfaces: plaza slabs, ghat steps (Jal Mahal),
  palace ramps (Nahargarh), lake shore paths. Density by location type (bazaar dense, monument
  moderate). Cows on road margins, kites over rooftops if cheap. Same tier caps (potato ≤12,
  low ≤24, high ≤48) — zero cost when no walkable surface is near.
- **Proof:** ≥ 8 streetlife frames (day/golden/night) at statue_circle plaza, jal_mahal ghat,
  nahargarh ramp showing **≥5 agents ON non-road surfaces**, believable placement.

### FRONT D — WATER AND NIGHT POOLS — src/engine/water.ts, contact.ts
- Water: fresnel reflection + sun glitter at golden hour; the lake must not read as a flat plane
  from the Jal Mahal establishing shot. Night: grounded lamp pools (a bright disk through the
  existing contact/receiving mask or a cheap decal) so glow has direction and contact.
- **Proof:** Jal Mahal establishing pair (golden) + 2 night street pairs with grounded pools.

### FRONT E — POSE REPAIRS + REGRESSION LAW (small, do not skip)
- Fix the two camera-in/near-geometry poses from the w6 audit: `ramganj shop_ne night` and
  `nahargarh shop_palace golden` (both read as "camera buried against a wall/counter"). Re-verify
  all 24 calibration poses at the new engine; log every change.
- **Regression law:** streetlife 8/8 must not regress; v021 15/15 and v023 16/16 must stay green;
  `tools/qa/v023/*` harness and tests may be EXTENDED, not rewritten.

## 2) SCOPE LAW (instant-reject boundaries)
- **Yours:** `src/engine/**`, `src/game/**` (incl. `src/game/life/**`), `tools/qa/v023/**`,
  `tools/qa/ledger-v023/`, `research/qa/part6-w7/**`, `fleet/part6/w7/**`,
  `fleet/reports/part6-w7-report.md`, and the BUG-0072 manifest-level permission on
  `public/world/part2/z_vibes/zone.json` (fix the G0 schema or keep it documented — do not delete).
- **Forbidden:** every other path — `public/world/**` (except that manifest), `public/assets/**`,
  `research/qa/part6-w6/**` (the w6 calibration set is the frozen comparison baseline — never
  touch or delete it), `fleet/part6/plan6-*.md`, root docs (`worklog.md`, `Bugfix.md`,
  `FILESTRUCTURE.md` — the orchestrator consolidates those), `package.json` version (orchestrator
  bumps it; scripts may be EXTENDED, not altered).
- Rust/WASM: only if you can run `npm run rust:check` locally; otherwise leave `rust/**` untouched.

## 3) EVIDENCE LAW (inherited from w6 — read twice; it closed the BUG-0071 loophole and it audited clean)
1. **Capture:** the committed harness `tools/qa/v023/capture.mjs` — exact **1280×800**
   (IHDR-asserted, never upscaled), `pr=1`, fixed **RD=800 for ALL rows** (before AND after),
   0 page errors, deterministic seed. The orchestrator will re-capture your calibration poses on
   an independent rig and expect structural reproduction.
2. **Ledger:** append to `tools/qa/ledger-v023/ledger.jsonl` (or a w7 ledger in
   `tools/qa/ledger-v023/`) — one row per frame: path, location, pose, slot, preset, verdict,
   `score_self` (ADVISORY — the orchestrator ignores it for the merge bar), `what_was_wrong`,
   `fix_applied`, sha256, size, telemetry (draws/tris/renderMs at fixed RD), phase
   (`baseline_v0235` / `iterN`). **FAIL→fix loop visible: ≥ 10 FAIL rows minimum.**
3. **Committed calibration set (mandatory):** `research/qa/part6-w7/calibration/` — **24
   stratified PNG frames** (6 canonical locations × {golden, night} × {establishing-wide,
   close-contact}), all 1280×800, sha256 in-ledger. Do not modify or delete the w6 set.
4. **Life proof:** `research/qa/part6-w7/streetlife/` — ≥ 8 frames (≥ 4 on non-road surfaces per
   FRONT C), plus the spawn-table summary in the report.
5. **The merge bar (orchestrator's, not yours):** I re-audit your 24 calibration frames + random
   re-captures. Merge-at-bar = my overall mean ≥ **5.5/10** AND my **establishing-class mean
   ≥ 5.0/10** (the wide shots must move — close-frame inflation cannot carry the merge) AND zero
   hard-fails (floating props, holed walls, camera-in-geometry) AND ≥5 visible believable agents
   in ≥6 of 8 streetlife frames. Merge at bar → **V0.24.0 + tag `v0.24`**, Phase-1 re-shoots
   open. Merge below bar → orchestrator decides (owner-override merges land as V0.23.x, no tag,
   Phase-1 stays closed, iteration 4 dispatches). My audit is final; honest 5s beat inflated 8s.

## 4) GATES (run all, paste real outputs in the PR)
1. `npx tsc --noEmit` — 0 errors.
2. `npm run build` — PASS.
3. `node --experimental-strip-types --test tools/qa/v021/*.test.mjs` — 15/15.
4. `node --experimental-strip-types --test tools/qa/v023/*.test.mjs` — 16/16 + your additions.
5. `python3 tools/part2/qa_zones.py --all` — 30/31 zones PASS + z_vibes state documented
   (3 pre-existing G0 errors are BUG-0072, not yours to silence).
6. `python3 tools/objects/qa_objects.py` — 6,598 recipes, 0 errors (unchanged catalog).
7. `npm run zones:index` + `npm run objects:index` — zero content drift (timestamp-only).
8. Perf telemetry at FIXED RD=800, before (main @ fa902ff7) vs after (branch): no draw/tris
   regression > 5% at same pose+slot; potato frame budget ±10% (software-render noise is
   documented and accepted; geometry regressions are not).
9. Ledger stats: rows ≥ 200 (incl. ≥ 10 FAIL), calibration set complete, honest per-slot averages.

## 5) DELIVERABLE PR (open it yourself)
- Branch `plan6/w7` → PR to `main`, title: `Part6 W7: Engine Iteration 3 — grounding at distance, facade response, life beyond roads (v0.24)`.
- PR body: honest report — per-front status, FAIL→fix loop summary, the 24 calibration frame
  paths, streetlife proof paths, perf table (fixed RD), gate outputs, and a one-line honest
  self-audit ("orchestrator bar is 5.5 overall + 5.0 establishing; my honest expectation is X").
- Commit early, push often — the branch is your backup; the ledger JSONL is your resumable state.

## 6) DO NOT
- Do not self-grade generously (BUG-0071 is the precedent; scores are advisory, mine decide).
- Do not compare before/after at different render distances or presets.
- Do not ship a hash-only ledger — the calibration PNGs are mandatory and must reproduce.
- Do not touch world placements or asset recipes (except the z_vibes manifest).
- Do not delete or regenerate the w6 evidence set — it is the frozen baseline.
- Do not merge your own PR — the orchestrator reviews, audits, and merges. A task is done when
  the branch + PR + calibration set exist on the remote.
