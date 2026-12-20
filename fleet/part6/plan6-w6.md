# PART 6 — WORK ORDER 6 — ENGINE FIDELITY ITERATION 2: "MAKE IT VISIBLE"

> Addressee: **GPT ASTRA 6.3 instance** (the only fleet unit this wave — you are the critical path).
> Branch: **`plan6/w6`** (from `origin/main` @ `03d3eda2`, V0.23.4). Commit prefix: **`P6W6:`**.
> Agent auth: the owner gives you the GitHub credential **in chat only** — never write it into any file.

## 0) WHY THIS ORDER EXISTS (read first — this is the audit you are answering)

V0.23.4 shipped engine iteration 1 (dual-cascade shadows, golden script, ACES black floor, plinth AO).
The orchestrator's independent VLM audit of regenerated 1280×800 frames scored it **3–4/10** against
the GTA-6 bar — the wash-out debt is retired, but three debt fronts remain, in priority order:

1. **Contact shadows do not READ.** The `sunNear` cascade exists (768²@28m, 7.3 cm/texel) but the
   orchestrator's frames show "contact shadows at wall bases nearly absent". A cascade that renders
   but cannot be SEEN at street level is not a contact-shadow system.
2. **Materials still read clay-dominant.** Per-family roughness separation exists but at 1280×800 the
   auditor sees "flat clay-like surfaces, almost no specular separation". Metal, glass, lime plaster,
   and asphalt must be distinguishable in a single frame without labels.
3. **Zero street life.** The world has zero pedestrian/NPC simulation — static dressed scenes only.
   The auditor's rubric (stranger test) fails every empty street automatically. This is now the
   single biggest gap to a GTA-6-like world.

BUG-0071 context (do not repeat it): the w1 agent self-graded 8.1–8.5/10 and its perf table compared
different render distances. Your scores are ADVISORY ONLY — the orchestrator re-audits your committed
calibration frames with the official rubric and that audit alone decides the merge. Honest 5s beat
inflated 8s; a FAIL→fix loop in the ledger is required, not a wall of PASSes.

## 1) THE FOUR FRONTS (all mandatory)

### FRONT A — CONTACT SHADOWS THAT READ (src/engine/sky.ts, engine.ts)
- Strengthen the near cascade until a kerb/plinth/lamppost base shadow is visible in a 1280×800 frame
  taken 2–4 m from the wall (golden AND day): raise `sunNear` radiance share (32% → 40–50% if needed),
  tighten `shadow.radius` (1.6 → 0.8–1.2), retune `bias/normalBias` (current −0.00014 / 0.012), and
  verify texel density at the camera anchor. The far cascade may rebalance (total texel budget on
  `high` must not exceed V0.23's 2.95M; `potato` stays single-cascade).
- The plinth contact-AO (`p2BaseAO`) floor is 0.72 — deepen toward 0.58–0.64 ONLY if the shadow maps
  alone can't ground the bases (AO is the backup, not the fix; over-darkened plinths look painted).
- **Proof:** ≥ 12 close-contact before/after pairs (camera 1.5–4 m from a building base, golden + day,
  `high` + `potato`) where the AFTER frame shows a visible grounded shadow line. Pixel-metric
  darkPct delta at the base strip should be measurable; report it.

### FRONT B — MATERIAL RESPONSE THAT SURVIVES 1280×800 (part2Atlas.ts, terrainMaterial.ts, materials.ts)
- Make metal / glass / lime plaster / asphalt distinguishable in ONE frame: sharper fresnel, real
  env-map reflections on metal+glass (PMREM already exists — wire `envMapIntensity` per family),
  stronger micro-roughness contrast on sandstone vs plaster, asphalt tire-track breakup kept.
- Target: in a 3-material close-up (metal pole + plaster wall + glazed tile in one shot) the
  orchestrator's VLM names all three materials correctly. Provide ≥ 8 such triads across locations.
- Clay risk: if a family reads flat at 1280×800, its roughness band or normal intensity is wrong —
  iterate, don't apologize.

### FRONT C — STREET LIFE PRESENCE (NEW: src/game/life/** — your biggest budget)
- Build an **ambient life system**: pedestrians and slow vehicles that populate a ~150 m radius
  around the active camera, LOD'd and cheap (impostors beyond 60 m are fine), capped by quality tier
  (`potato` ≤ 12 agents, `low` ≤ 24, `high` ≤ 48; zero cost when far from roads/paths).
- Pedestrians: simple articulated walkers (capsule + limb swing is acceptable IF clothed in region
  palette kurta/sari colors, varied scale/pace, sidewalk-biased paths, road crossing at gaps).
  Vehicles: the existing static vehicle recipes on logical road lanes at 10–25 km/h with wheel
  rotation; headlight/taillight emissives already exist — use them at night.
- The capture harness must render them (they are in-scene, not UI). Prove with ≥ 8 street frames
  (day/golden/night) where the auditor sees ≥ 5 visible agents believably placed.
- This is Jaipur: cows on the road margin, cycle rickshaws, bazaar crowds in the walled-city slices
  beat generic sedans. Content variety lives in the agent spawn tables, not new recipes (you may NOT
  touch `public/assets/objects/` — spawn logic references existing recipes only).

### FRONT D — QA REPAIRS (small, do not skip)
- `tools/qa/v022/poses.mjs`: the `statue_circle` `contact_plinth` pose clips the camera under a
  platform (orchestrator frame, merged-main audit). Audit ALL 39 poses for camera-vs-geometry
  collisions at 1280×800; fix the bad ones (log each fix).
- `public/world/part2/z_vibes/zone.json` (BUG-0072): fix the G0 manifest (numeric rect,
  `replaces.buildings: true`, non-empty chunk list) OR, if the overlay concept is dead, prepare the
  deletion diff for orchestrator approval in the PR body (do not delete unilaterally).
- This is the ONLY permission to touch world data in this order — manifest-level, no placements.

## 2) SCOPE LAW (instant-reject boundaries)
- **Yours:** `src/engine/**`, `src/game/**` (incl. NEW `src/game/life/**`), `tools/qa/v023/**`,
  `tools/qa/ledger-v023/`, `research/qa/part6-w6/**`, `fleet/part6/w6/**`, `fleet/reports/part6-w6-report.md`,
  and the FRONT-D manifest fix in `public/world/part2/z_vibes/`.
- **Forbidden:** every other path — `public/world/**` (except the z_vibes manifest), `public/assets/**`,
  `fleet/part6/plan6-*.md`, root docs (`worklog.md`, `Bugfix.md`, `FILESTRUCTURE.md` — orchestrator
  consolidates those), `package.json` scripts may be EXTENDED (new `qa:*` entries) but not altered.
- Rust/WASM: only if you can run `npm run rust:check` locally; otherwise leave `rust/**` untouched.

## 3) EVIDENCE LAW (changed after BUG-0071 — read twice)
1. **Capture:** extend the committed harness pattern (`tools/qa/v022/capture.mjs`) into
   `tools/qa/v023/capture.mjs` — exact **1280×800** (IHDR-asserted, never upscaled), `pr=1`, fixed
   **RD=800 for ALL rows** (before AND after — RD confounds are a BUG-0071 class violation), 0 page
   errors, deterministic seed.
2. **Ledger:** `tools/qa/ledger-v023/ledger.jsonl` — one row per frame: path, location, pose, slot,
   preset, verdict (`PASS`/`FAIL`), `score_self` (ADVISORY — orchestrator ignores it for the merge
   bar), `what_was_wrong`, `fix_applied`, sha256, size, telemetry (draws/tris/renderMs at fixed RD),
   phase (`baseline_v0234` / `iterN`). **The FAIL→fix loop must be visible: ≥ 10 FAIL rows minimum.**
3. **Committed calibration set (mandatory):** `research/qa/part6-w6/calibration/` — **24 stratified
   PNG frames** (6 canonical locations × {golden, night} × {wide, close-contact}) + their ledger
   rows, all 1280×800, sha256 in-ledger. This is the in-repo audit trail (the w1 agent shipped a
   hash-only ledger — that loophole is closed). Everything else stays regenerable.
4. **Life proof:** `research/qa/part6-w6/streetlife/` — ≥ 8 frames with visible agents, plus a
   spawn-table summary (agents per location per tier) in the report.
5. **The merge bar (orchestrator's, not yours):** I re-audit your 24 calibration frames + 20 random
   re-captures. Merge = my mean ≥ **5.5/10** AND zero hard-fails (floating props, holed walls,
   camera-in-geometry) AND ≥ 5 visible agents in ≥ 6 of 8 streetlife frames. My audit is final.

## 4) GATES (run all, paste real outputs in the PR)
1. `npx tsc --noEmit` — 0 errors.
2. `npm run build` — PASS.
3. `node --experimental-strip-types --test tools/qa/v021/*.test.mjs` — 15/15.
4. `node tools/qa/v022/audit_ledger.mjs tools/qa/ledger-v022/ledger.jsonl` — still green (V0.22
   battery must not regress; if a v022 pose was fixed in FRONT D, note it).
5. `python3 tools/part2/qa_zones.py --all` — 30/31 zones PASS + z_vibes state documented.
6. `python3 tools/objects/qa_objects.py` — 6,598 recipes, 0 errors (unchanged catalog).
7. `npm run zones:index` + `npm run objects:index` — zero drift (timestamp-only).
8. Perf telemetry at FIXED RD=800, before (main) vs after (branch): no draw/tris regression > 5% at
   same pose+slot; `potato` frame budget unchanged (±10%).
9. Ledger stats: rows ≥ 200 (incl. ≥ 10 FAIL), calibration set complete, honest per-slot averages.

## 5) DELIVERABLE PR (open it yourself)
- Branch `plan6/w6` → PR to `main`, title: `Part6 W6: Engine Iteration 2 — visible contact shadows,
  readable materials, street life (v0.24)`.
- PR body: honest report — per-front status, FAIL→fix loop summary, the 24 calibration frame paths,
  streetlife proof paths, perf table (fixed RD), gate outputs, and a one-line honest self-audit
  ("orchestrator bar is 5.5; my honest expectation is X").
- Commit early, push often — the branch is your backup; the ledger JSONL is your resumable state.

## 6) DO NOT
- Do not self-grade generously (BUG-0071 is the precedent; scores are advisory, mine decide).
- Do not compare before/after at different render distances or presets.
- Do not ship a hash-only ledger — the calibration PNGs are mandatory.
- Do not touch world placements or asset recipes (except the z_vibes manifest).
- Do not merge your own PR — the orchestrator reviews, audits, and merges. A task is done when the
  branch + PR + calibration set exist on the remote.
