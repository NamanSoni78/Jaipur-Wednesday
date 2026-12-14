# PART 5 — WORK ORDER 21 OF 25 — The Highway: Ajmer Road & Science Park West

> **You are Gemini 4 Neon agent instance 21 of 25.** Twenty-five instances (`part5-work1` …
> `part5-work25`) are working IN PARALLEL, each in a fresh chat with no shared context. The
> orchestrator (who wrote this order) will review and merge everything. **This order is your
> complete world — work autonomously, ask nothing, deliver everything. You have NO time or token
> budget. The owner pays for quality.**

---

## 0) THE MISSION (read twice — this round exists because the owner keeps rejecting "almost")

"Jaipur Wednesday" is a GTA-6-grade 1:1 Jaipur (8x8 km) in a browser tab. V0.21 (yesterday) shipped
the engine pipeline: WASM geometry core (8.7-18.4x the old JS path), BC7 compressed textures, a
readable night with light pools, multi-material ground, burial diagnostics, and 17 of 23 asset
categories rebuilt. **V0.21 is the machinery. YOUR territory is the proof.**

The owner's standing verdicts:

> V0.20: "at many places, there are no walls… roads and structures are buried in that consistent
> very bad dirt… it isn't even close to 5% of GTA 6 level… reshaping everything, even the ground,
> is super must."

> Part-5 mandate: "ANY AGENT CAN REBUILD OR DO ANYTHING FROM ITS MAP TERRITORY AND MAKE ITS OWN
> CUSTOM LOOK. DO IT ANYHOW. Each agent must view at least 150 images from its map territory using
> its NATIVE VISION, and must approve 150 images before the work may be called complete."

**YOUR JOB — three fronts, one PR:**

| Front | The target |
| --- | --- |
| **A. THE WORLD** | Your territory rebuilt to the GTA-6 bar: walls that exist, roads that sit ON the ground, buildings that sit ON their slabs, streets that read like streets, skylines that read like a city. |
| **B. THE GROUND** | The #1 complaint. Reshape: burial/float fixes, kerbs, shoulders, retaining walls, real surface materials (dirt-as-default is BANNED), terrain-follow done measurably with the V0.21 grade tooling. |
| **C. THE PROOF** | >=150 DISTINCT vision-approved frames of YOUR territory (native vision, 1-to-1 ledger) + before/after pairs + grade-table improvement. Tools green is not done — **your eyes are the gate.** |

---

## 1) PROJECT & ACCESS

- **Repository: https://github.com/NamanSoni78/Jaipur-Wednesday**
- **Baseline: commit `8d4059dd34` (V0.21.0 production).** Branch from it: `part5/w21`.
- **PAT (clone / push / PR — never commit it into any file):**
  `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`
  ```bash
  git clone https://NamanSoni78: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@github.com/NamanSoni78/Jaipur-Wednesday.git
  cd Jaipur-Wednesday && git checkout -b part5/w21
  ```
- Push your branch, open **ONE PR**: `Part5 W21: Ajmer Road & Science Park West — rebuilt & 150-vision-passed`.
  **NEVER merge your PR. NEVER push to main.** If main moves while you work:
  `git fetch origin && git rebase origin/main`, re-run your gates, keep going.
- Commit prefix: `P5W21: …`. Commit early and often; push at milestones; uncommitted work is
  lost work (BUG-0007 lesson).

## 2) MANDATORY FIRST STEPS (in this order)

1. **Read (do not skim):** `README.md` -> top 2 entries of `worklog.md` (V0.21 + V0.20) ->
   `FILESTRUCTURE.md` -> `Bugfix.md` (last ~10, especially BUG-0061/0063/0064/0066) ->
   `docs/PART2-WORLD-SPEC.md` (**THE LAW for zone/chunk/placement format**) ->
   `docs/PART1-OBJECT-SPEC.md` (recipe contract) -> `fleet/SHARED_RULES.md` ->
   `fleet/reports/PART3-4-INTEGRATION-V021.md` (what V0.21 is, honestly) ->
   `AGENTS.md` (this Next.js 16 differs from your training data — irrelevant unless you touch
   `src/`, which you won't).
2. **Read your dossiers cover to cover:** `public/world/part2/z26/dossier.md`. The Part-2 author left you the
   per-chunk architectural intent (real street names, building-by-building decisions, water
   elevations, hero ensembles). You are inheriting and REBUILDING on top of this — respect the
   grounding (real OSM/Overture footprints, road names, topography) even as you replace the
   placements.
3. `npm install` -> `npm run dev` (port 3000). Walk YOUR territory only (URL params:
   `?pos=x,z&alt=&heading=&pitch=&t=<hour>&tier=potato|low|high|ultra&rd=<renderDist>&auto=1&pr=1`).
   The headless software GL is SLOW (~0.2-1 fps) — poll until streaming settles.
4. **Baseline your ground:** `npm run grade -- --json` (Rust CLI, needs no setup — if cargo is
   unavailable in your VM, use the in-game **F4** debug overlay: red = buried, cyan = floating).
   Record your territory's buried/floating counts — this is your "before" table.
5. **Baseline your visuals:** capture your first full grid (§6) BEFORE changing anything. These
   frames become your before/after evidence.
6. Run `python3 tools/part2/qa_zones.py --zone z26` — record the current state (every one of your zones).
7. Write your work plan into `fleet/reports/part5-w21-report.md` (create it; it is your running
   log + final report — the only markdown you own besides your dossier).

## 3) YOUR TERRITORY — THE EXCLUSIVE ZONE (THE LAW)

**You are the sole owner of this map area. Nobody else may touch it; you may not touch anything
outside it.**

| Zone(s) | Name | Chunks | Placements (V0.21) |
| --- | --- | --- | --- |
| `z26` | Ajmer Road & Science Park | 15 ([0, 14, 4, 16]) | 13,833 |

**Your chunks (the only world files you may modify):**
```
c0_14 c0_15 c0_16 c1_14 c1_15 c1_16 c2_14 c2_15 c2_16 c3_14
c3_15 c3_16 c4_14 c4_15 c4_16
```

**You own (create/modify freely):**
- `public/world/part2/<zone>/chunks/*.json` — every placement in your chunks
  (format: `{"v":1,"chunk":"cX_Y","placements":[{"ref","pos","rotY","scale","variant","src","why"}]}` —
  every placement you write carries a `"why"`: the real-world reason it exists)
- `public/world/part2/<zone>/zone.json` — `groundOverrides` (surface material overrides),
  `replaces` flags, `authorNotes`
- `public/world/part2/<zone>/dossier.md` — your territory's authorship record (update it: what you
  kept, what you rebuilt, your look bible)
- `public/assets/objects/catalog/handmade_<zone>/` — the zone-authored recipes (rebuild freely)
- `public/assets/objects/catalog/handmade_p5w21/` — NEW: your exclusive namespace for
  territory-specific recipes (naming: `handmade_p5w21.<family>.<name>.<variant>`)
- `public/assets/objects/tex/handmade_p5w21/*.png` — textures for your recipes only
- `z_vibes` placements that fall inside your chunk rect (the city-wide overlay: laundry lines,
  kites, dust devils — curate them like everything else)
- `fleet/part5/w21/` (your vision ledger + evidence index), `research/qa/part5-w21/`
  (captures, before/after), `fleet/reports/part5-w21-report.md`
- `public/assets/objects/catalog/vehicles/**` + `tex/vehicles/*` — **assigned exclusive ownership** (the w19 agent never returned; the highway specialist rebuilds the 185 vehicle recipes to the GTA bar — real Indian proportions: autos, tempos, trucks, scooters, cycle-carts — this is the ONE shared category you may edit)

**You may READ but NEVER modify:** other territories' chunks and dossiers, the shared catalog
categories (see §7 for the one exception assigned to you), `src/**`, `rust/**`, `src/wasm/**`,
`tools/**` (RUN them, never edit), `public/world/manifest.json`, `public/world/heightmap.bin`,
`worklog.md` / `Bugfix.md` / `FILESTRUCTURE.md` / `PLANV1.md` (your report is your voice — the
orchestrator consolidates), `package.json`.

**Boundary law:** your placements stay inside your chunk list. Where a feature straddles a
territory seam (a road, a lake shoreline, a fort wall), build your side correctly and document
the seam in your report — the orchestrator reconciles seams at merge. NEVER "fix" a neighbor's
chunk.

## 4) YOUR AUTHORITY — "REBUILD IT ANYHOW" (and what that means here)

You have full rebuild authority INSIDE your territory:
- **Delete, replace, add placements** at will (keep the real-world grounding: footprints, road
  names, topography from the dossier).
- **Rebuild your `handmade_<zone>` recipes** in place; author new ones in your
  `handmade_p5w21` namespace (they auto-index — see §8 gates).
- **Reshape the ground:** placement y-lift / settle, road slabs with kerbs and shoulders,
  retaining walls at slope bases, plinths, aprons. Use `groundOverrides` in your zone.json for
  surface material swaps (real materials per surface: asphalt, concrete pavers, Kota stone,
  sandstone, bare earth only where earth is real).
- **Custom look:** your territory may carry its own look bible (document it in the dossier) —
  Jaipur-physical and palette-bible c01-c40 remain the DEFAULT for architecture; deviations must
  be documented per material. GTA 6 sells "specific places", not "one coat of paint".
- **Lighting you control:** emissive placement density (shop signs, string lights, window glow
  via catalog emissives + lightEmit anchors), NOT global engine constants. Do not touch
  `src/engine/**` — report global lighting bugs instead (the day-flatness and golden-hour
  warmth gaps are known, being fixed engine-side).
- **NPC/traffic/wildlife anchors:** tune the density anchors your zone data exposes; do not edit
  engine systems.

**Rust — the law for Part 5 (read carefully):** the Rust core is BUILT (Part 3): `jw-fmt`/`jw-geo`/
`jw-chunk`/`jw-height`/`jw-bake` crates, committed WASM, `npm run bake`, `npm run grade`,
`npm run bench:wasm`, `EXPECT_BACKEND=wasm-bc7` for the fast path. Your job is to USE it:
- prefer baked/WASM paths for your captures and benches;
- author territory tooling as **Python/Node under `tools/part5/` is NOT yours either** — put your
  helper scripts in `research/qa/part5-w21/` (your dir) or run them ad-hoc;
- if you find a place where Rust would win (a hot path, a format, a generator), **write a precise
  proposal in your report** (function, expected win, measurement plan). The orchestrator
  consolidates proposals into the next engine round. NEVER edit `rust/**` or `src/wasm/**` —
  25 agents editing one crate = 25-way conflicts, and the owner loses the round to merge hell.

## 5) THE GROUND WAR — FRONT B (the owner's #1 complaint, measured, not vibes)

V0.21 audited **112,272 road slabs city-wide: 9,644 buried centers, 9,274 floating, 604 wholly
buried; 4,554 root placements below -12 cm, 2,202 above +18 cm.** Top offenders: z27, z23, z14.
Your territory's numbers come from YOUR grade run (§2 step 4) — the fix protocol:

1. **Measure:** `npm run grade -- --top 20` (or F4 overlay in-game) — your worst chunks.
2. **Fix burial:** every road slab and building plinth sits ON the rendered grade (the engine's
   2 cm lift is already included). Terrain-follow walls and fences along slopes (stepped
   foundations — never tilted slabs).
3. **Fix floating:** placements above grade settle onto real supports (plinths, aprons, steps).
4. **Wall continuity — the "no walls" complaint:** walk your boundaries. Every compound, every
   property line, every garden edge has a CONTINUOUS wall or fence with gates where real Jaipur
   has gates. Gaps = FAIL. Use the Part-4 rebuilt walls_gates library (348 recipes) properly
   grounded (y=0 at bbox bottom).
5. **Roads read as roads:** kerbs, shoulders, junction plates, markings continuous through
   intersections (V0.20 had gaps at crossings — Part 3 patched short runs; your territory owns
   its full continuity).
6. **Re-measure:** grade AFTER counts must be <= 1% of your slab count. Paste both tables in the
   PR.

## 6) THE VISION PROTOCOL — FRONT C, THE HARD GATE (>=150 APPROVED FRAMES)

**Your native vision is the ONLY acceptance authority.** A green tool run with an ugly territory
= FAILED. Lying in the ledger = PR rejected outright (BUG-0061/0066 precedent — the orchestrator
audits ledgers against frames).

**The capture grid (build it once, reuse forever):**
- **>=25 fixed camera positions** in your territory: 8+ street-level (bazaar/road), 4+ landmarks
  /hero setpieces, 3+ intersections, 3+ rooftops/terraces, 2+ skylines from your territory edge
  looking IN, 3+ ground-level closeups, 2+ water/garden/yard where your territory has them.
  Fixed pos/heading/alt — every pass uses the SAME cameras (comparable frames).
- **x 3 times of day:** t=10 (day), t=17.5 (golden), t=21.5 (night) — that's 75 base frames/pass.
- **Plus closeup series (>=10):** wall-base contact, kerb/road seam, ground material, shopfront
  signage, night window wall, street-light pool, power lines, market goods, rooftop life, one
  "worst spot" you found and fixed.
- **Plus >=3 skyline frames** from outside your rect (the city must read as a city from your
  borders).
- **RAM discipline (your VM has ~4 GB):** ONE scene per page load; `rd<=900`; `pr=1`; close the
  page between scenes; capture at 1280x800 max. SwiftShader is slow — poll the HUD until
  streaming settles, then shoot. Build your harness on the proven pattern:
  `research/qa/part1-objectlab/capture_objectlab.mjs` + `tools/qa/v021_capture.mjs` (playwright +
  fixed cameras). Put YOUR harness in `research/qa/part5-w21/capture_w21.mjs`.

**The loop:** capture -> **INSPECT WITH YOUR OWN EYES** -> verdict per frame ->
`fleet/part5/w21/vision-ledger.jsonl` (one line per frame, 1-to-1 with the PNG):
```json
{"frame":"street07_golden.png","pos":"x,z","tod":"17.5","verdict":"PASS","gta6":8,"fails":[],"fix":"","ts":"..."}
{"frame":"market02_night.png","pos":"x,z","tod":"21.5","verdict":"FAIL","gta6":4,"fails":["night-readable","wall-continuity"],"fix":"added 14 shop sign emissives + closed garden wall gap","ts":"..."}
```
-> fix -> re-capture the SAME camera -> re-inspect -> until PASS.

**THE GTA-6 RUBRIC (12 items — a frame PASSES only if no hard item fails):**
1. Exposure: bright, luminous day (0.5-1.5 stops brighter than "old build"); shadows lifted, never crushed.
2. Directional commitment: a SUN exists — key + shadows read; not flat ambient.
3. Night readable: NEVER black — skyglow, warm street pools, believable window glow.
4. Grounding: nothing buried, nothing floating; walls meet the earth (hard item).
5. Wall continuity: property lines read as walls/fences with gates (hard item).
6. Material honesty: stone reads stone, tin reads tin, cloth reads cloth.
7. Wear: lived-in India — dust film, stains, repairs, sun-fade. Pristine = FAIL.
8. Street read: kerbs, shopfront layer, signage density, overhead wires (bazaars).
9. Composition: density with breathing room; no dead empty lots, no clutter soup.
10. Silhouette: skyline and landmark shapes read at 800 m.
11. Color: Jaipur palette (c01-c40) — pink city warmth, not one coat.
12. The stranger test: would a stranger screenshot this and ask "is this GTA 6?" (hard item).

**THE GATE (all must hold at PR time):**
- **>=150 DISTINCT frames verdict PASS** (day/golden/night all represented; >=40 night, >=40 golden).
- >=300 total frames inspected (iteration re-captures count toward inspected, PASS counts only
  distinct final-PASS cameras).
- Final full-grid pass rate >=90%; hard items (3/4/5/12) at 100%.
- 10 best before/after pairs committed (same camera, V0.21 baseline vs yours).
- The ledger is 1-to-1 with committed frames — the orchestrator WILL audit.

## 7) DEBT DUTIES (assigned to YOUR territory specifically)

- **VEHICLES CATALOG REBUILD (yours exclusively, 185 recipes):** real Indian road fleet to the GTA
  bar — autos (green-yellow CNG), tempos, Tata/Ashok Leyland trucks with jingle-painted cabs,
  scooters (Activa-class), motorcycles with carriers, cycle rickshaws, hand-carts, Ambassador-era
  sedans, modern hatches — correct proportions, real materials (metal paint, chrome, rubber, rust),
  3-6 variants each, vision loops per recipe (Part-4 pattern). Parked AND street-parked scenes in
  your grid; traffic realism on the Ajmer Road 4-lane + Metro viaduct (from V0.20). Run
  `python3 tools/objects/qa_objects.py --category vehicles` before and after; `npm run objects:index`.
- **The shared catalog is your vocabulary, not your territory.** 17 of 23 categories were rebuilt at
  the GTA bar in Part 4; use them well (variants, correct materials). If a shared asset is simply
  wrong for your needs, do NOT edit the shared category (24 other agents depend on it): author a
  territory-specific recipe under your own `catalog/handmade_p5wN/` namespace, and flag the shared
  asset in your report as a catalog bug (orchestrator dispatches).
- **In-situ verification debt from Part 4 (your territory only):** the Part-4 wave left three
  categories under-verified in-world: kitchen_bath (w10, 46/805 frames), micro_details (w13, 112
  recipes unsigned), market (w15, 308/600). Your §6 grid must include at least 10 closeup frames
  of the props from these categories as they appear in YOUR streets/interiors — verdicts logged
  like any other frame. This is how the debt retires: territory by territory.



## 8) QA GATES BEFORE THE PR (paste real outputs, not "passed")

```bash
python3 tools/part2/qa_zones.py --zone z26   # 0 errors, EVERY zone above
npm run objects:index                              # if you added recipes (BUG-0061 rule)
python3 tools/objects/qa_objects.py --category handmade_p5w21   # 0 errors (your namespace)
python3 tools/textures/qa_textures.py              # 0 errors if you added textures
npx tsc --noEmit                                   # 0 errors (nothing in src/ should have changed)
npm run build                                      # PASS
npm run grade -- --json                            # buried/float AFTER table (<=1% of slabs)
node research/qa/part5-w21/capture_w21.mjs   # your grid: final pass >=90%
```
Plus in the PR body:
- [ ] the 150+ PASS ledger summary (counts per ToD, per hard item)
- [ ] grade BEFORE/AFTER tables
- [ ] 10 before/after pairs
- [ ] placement count before/after + why the delta
- [ ] every file touched
- [ ] bugs found in shared code you did NOT fix (list with repro)
- [ ] honest "known gaps" section
- [ ] Rust proposals (if any) — precise, with expected wins

## 9) POLLINATIONS (AI texture/reference generation — key included per owner)

- **Key:** `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V` (never commit it; it lives in this prompt only).
- Base URL: `https://gen.pollinations.ai/` — docs: https://gen.pollinations.ai/docs/
- **Preferred model:** `microsoft/mai-image-2.7-flash` (fast; **12 requests/minute limit** —
  batch with sleeps). **Reference-image work:** `black-forest-labs/flux.2-klein-4b` (accepts
  reference images).
- Use it for ORGANIC textures only (plaster weathering, fabric, food, foliage, terrain detail);
  geometric/text/UI stays crisp SVG (Part-1 spec: 16/32/64/128 px, 128 needs justification).
- Resize outputs down to atlas-appropriate sizes (32/64/128). Save under
  `public/assets/objects/tex/handmade_p5w21/` (recipes) or `research/qa/part5-w21/`
  (reference boards). Never commit the key, never paste it into code or docs.

## 10) THE PR (one PR, everything in it)

- Branch `part5/w21`, PR title: `Part5 W21: Ajmer Road & Science Park West — rebuilt & 150-vision-passed`.
- Body = the §8 checklist with REAL outputs + your report (`fleet/reports/part5-w21-report.md`)
  contents. Evidence paths must be relative and committed.
- **NEVER merge your own PR. NEVER push to main.** The orchestrator reviews, audits the ledger,
  and merges.

## 11) DISCIPLINE

- No time/token budget — the bar is not "better than V0.21", the bar is: **a stranger screenshots
  your territory and asks "is this GTA 6?"** If the last 30% is rushed, the round fails.
- Commit early/often (`P5W21: …`), push at milestones, rebase on main drift.
- Honest ledgers only. The orchestrator has rejected a fleet round for inflated claims before
  (BUG-0061, BUG-0066) and will again.
- Your report is your voice: bugs, gaps, seams, Rust proposals — all of it, honestly.

**Now begin: clone, read §2, run the grade baseline, capture the BEFORE grid, and rebuild your
territory until your own eyes call it GTA 6.**
