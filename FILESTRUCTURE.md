# FILESTRUCTURE.md — Jaipur Wednesday

> Map of the repo. Updated every session (version-managed). `*` = planned, not yet present.

```text
jaipur-wednesday/
├── PLANV1.md                  # THE plan: locked decisions, phase roadmap, acceptance criteria
├── worklog.md                 # version-managed session log (READ FIRST each session, newest on top)
├── Bugfix.md                  # version-managed bug list (IDs never reuse)
├── FILESTRUCTURE.md           # this file
├── README.md                  # intro, quickstart, controls, attribution
│
├── skills/                    # * LOST in sandbox rollback — re-extract from upload/SKILLS.zip when needed
│   ├── open-world-architecture/   # stack/streaming/layering discipline (V0.1 core)
│   ├── open-world-rendering/       # lighting/postfx/look-dev tiers + capture loop
│   ├── open-world-3d-assets/       # modeling/texture/LOD discipline (V0.11+ heroes, V0.5 vehicles)
│   ├── open-world-characters/      # Kelvin + NPCs (V0.4)
│   ├── gameplay-animation/         # animation systems (V0.4+)
│   ├── engineering-research/       # research discipline (all phases)
│   └── large-task-orchestration/   # subagent orchestration
│
├── docs/
│   ├── SPEC-WORLD-DATA.md     # CONTRACT: chunk JSON schema, manifest.json, heightmap.bin, pipeline rules
│   ├── SPEC-TEXTURES.md       # CONTRACT: atlas layout, tiles, file names, JSON manifest
│   ├── SPEC-ENGINE.md         # CONTRACT: engine modules, worker protocol, lighting presets, HUD
│   └── HERO-LANDMARKS.md      # * V0.11: hero GLB list + Mech3D pipeline notes (see public/world/heroes/README.md)
│
├── work/                      # scratch dir for work orders given to subagents (not app code)
│   ├── WO-A-engine-fixes.md   # V0.1.1: sky/PCF/lab-params work order (executed)
│   └── WO-B-worker-uv-fix.md  # V0.1.1: BUG-0011 per-floor UV work order (executed)
│
├── fleet/                     # V0.11.1: 14-agent fleet (10 GLM areas + 4 Gemini tracks)
│   ├── README.md              # fleet index + MERGE PROTOCOL (orchestrator reads at merge time)
│   ├── SHARED_RULES.md        # deep context every agent must read: contracts, ownership, QA, PR protocol
│   ├── work1.md ... work10.md # GLM area work orders (a1..a10)
│   ├── work11.md ... work14.md# Gemini quality-track work orders (ground/water, sky/materials, perf, lighting)
│   └── reports/               # per-agent reports (wN-*.md + area report JSONs) — NO shared-file appends
│
├── scripts/
│   ├── fleet/
│   │   └── compute_areas.py   # generates public/world/areas.json (10 areas tile the grid; no overlaps)
│   ├── pipeline/              # Python: real Jaipur data pipeline (owner: agent A / future sessions)
│   │   ├── requirements.txt
│   │   ├── 00_download.py     # Overture themes + Copernicus GLO-30 DEM for the 8x8 km box
│   │   ├── 01_process.py     # project, clean, tag, fallback-height/color assignment
│   │   ├── 02_chunks.py       # slice into 20x20 chunk JSON + gzip
│   │   ├── 03_heightmap.py    # 1024x1024 uint16 heightmap.bin
│   │   ├── 04_minimap.py      # minimap.png + landmarks.json
│   │   ├── 05_validate.py     # QA: counts, NaN checks, sample plots → research/qa/pipeline/
│   │   ├── 06_heroes.py       # V0.11: hero landmarks — DEM-traced Nahargarh/Jaigarh walls +
│   │   │                       # ridge connector, procedural 5-tier Hawa Mahal, Jal Mahal base,
│   │   │                       # named-monument upgrades, suppression (idempotent chunk patcher)
│   │   ├── 07_area_overrides.py  # V0.11.1: rule-based per-area building override patcher
│   │   │                       # (fleet W1-W10 write areas/aN_rules.json; stats/dry-run/apply)
│   │   ├── areas/              # per-area rule files (a1..a10_rules.json) — one owner each
│   │   │   └── a3_rules.example.json  # example + smoke test (bazaar shopfronts, pink jitter)
│   │   └── run_all.sh          # full pipeline (run 06_heroes.py after this)
│   ├── atlas/                 # Python: texture atlas generator (CC0 sources + Jaipur facades)
│   │   └── qa.py               # seam QA: per-line P99 relative metric + VLM wrap waiver
│   ├── art/
│   │   └── gen_loading.py      # Pollinations title art + watermark crop (BUG-0008)
│   ├── qa/
│   │   ├── test_worker_uvs.js  # node harness: real worker + real chunks → UV assertions
│   │   └── run_battery_v2.sh   # screenshot battery (9 positions, lab params, HUD poll)
│   └── mock/                  # mock_world.py placeholder generator (dev only, overwritten by pipeline)
│
├── public/
│   ├── world/                 # THE WORLD (generated; committed; regenerable via scripts/pipeline)
│   │   ├── manifest.json      # world metadata: bounds, rotation, heightmap range, enums, sources
│   │   ├── heightmap.bin      # uint16 1024x1024, cm, min terrain = 0
│   │   ├── minimap.png        # top-down map for HUD minimap + big map overlay
│   │   ├── landmarks.json     # teleport targets (curated + Overture places)
│   │   ├── chunks/c{i}_{j}.json.gz   # 400 chunks, i=0..19 west→east, j=0..19 north→south
│   │   ├── atlas/             # texture atlas (albedo/normal/rough/emissive + atlas.json)
│   │   └── heroes/            # V0.11: hand-authored hero GLBs (Mech3D/Blender) + manifest.json
│   ├── workers/
│   │   └── chunkWorker.js     # plain-JS web worker (self-contained; fetch→gunzip→geometry build)
│   └── art/                   # loading/title art (AI-generated, user's Pollinations key)
│
├── src/
│   ├── app/                   # Next.js 16 App Router
│   │   ├── layout.tsx         # fonts (Bebas Neue + Inter), metadata
│   │   ├── page.tsx           # mounts the game (client-only)
│   │   └── globals.css
│   ├── components/
│   │   └── GameShell.tsx      # React HUD: stats, settings, teleport, minimap, big map, loading screen
│   └── engine/                # Three.js world engine (TypeScript, no React inside)
│       ├── engine.ts          # orchestrator: renderer/scene/loop/settings/event bus
│       ├── types.ts           # chunk/manifest types (mirror docs/SPEC-WORLD-DATA.md)
│       ├── manifest.ts        # world.json loader
│       ├── heightfield.ts     # heightmap.bin → bilinear sampler
│       ├── chunkStreamer.ts   # 3-ring streaming state machine + worker pool
│       ├── materials.ts       # atlas-driven shared materials
│       ├── sky.ts              # Sky + sun + day-night cycle + fog
│       ├── postfx.ts          # EffectComposer: GTAO + bloom + SMAA + Output
│       ├── freeCam.ts         # pointer-lock fly camera
│       ├── water.ts           # animated water shader
│       ├── minimap.ts          # HUD minimap + M big map
│       ├── teleport.ts        # landmark flyTo
│       └── heroGLB.ts         # V0.11: Mech3D/Blender GLB hero loader (public/world/heroes/)
│
├── research/                  # evidence, QA artifacts, archived context
│   ├── CONTEXT_chat_with_another_ai.txt   # full prior chat (world design history)
│   ├── decisions/             # * decision records (engineering-research skill)
│   └── qa/                    # pipeline + atlas QA renders/reports (committed, small)
│
├── tools/
│   ├── mech3d_v10_studio.html # user's photo→3D tool (V0.11 hero landmarks)
│   ├── venv-pipeline/         # Python env for pipeline (gitignored)
│   └── venv-atlas/            # Python env for atlas (gitignored)
│
└── next.config.ts / tsconfig.json / eslint.config.mjs / package.json
```

## Ownership (enforced during V0.1 parallel build)
- **Agent A**: `scripts/pipeline/**`, `public/world/**` (except `public/world/atlas/`), `research/qa/pipeline/**`
- **Agent B**: `scripts/atlas/**`, `public/world/atlas/**`, `research/qa/atlas/**`
- **Agent C**: `src/**`, `public/workers/**`, `public/art/**`, `next.config.ts`, `package.json`
- **Orchestrator (me)**: docs, specs, repo-level files, git

## Added in V0.12-V0.15 (fleet merge + orchestrator rounds)
- `fleet/reports/w1..w14-report.md` — all 14 agent reports (root-cause analyses, QA evidence)
- `fleet/reports/w13-*.png` — W13 pixel-parity evidence
- `scripts/qa/test_placement.js` — BUG-0025 harness (groundMeshY parity)
- `scripts/qa/test_overlaps.py` — BUG-0024 harness (global 400-chunk audit)
- `scripts/qa/w9_uv_all.js` — 400-chunk UV sweep wrapper
- `scripts/qa/v015_uv_trace.js` — single-building UV chain tracer (worker -> atlas texel mapping)
- `scripts/pipeline/areas/v015_apply_atlas2.py` + `v015_a*_atlas2.json` — orchestrator atlas-2 injection pass (13k buildings)
- `scripts/pipeline/areas/a1..a10_*` — per-area fleet scripts (analysis, rules, heroes, props)
- `scripts/pipeline/areas/w13_*.js` — W13 bench harnesses
- `public/world/heroes/a{2,3,4,6,9}.json` + `a{2,3,4,6,9}_*.glb` — per-area hero GLBs + manifests (multi-manifest loader auto-discovers)
- `research/qa/v15/*.png` — V0.15 acceptance battery (5 canonical shots + facade glass evidence)
- `src/engine/postfx.ts` — W14 soft-knee high-pass + ColorGradePass
- `src/engine/heightfield.ts` — `groundMeshHeightAt()` (W11 placement parity)

## Added in V0.16 (Part 1 foundation — Placeable Object System)
- `docs/PART1-OBJECT-SPEC.md` — locked spec v1.0 (recipes, geometry ops, PBR, variants, LODs, texture rules, gates)
- `src/game/objects/` — object runtime: `interpreter.ts` (recipes → BufferGeometry), `library.ts` (fetch/cache/batch), `types.ts`
- `src/game/objects/objectlab/` + `src/app/objectlab/` — QA studio (day/golden/night, bbox/refcube/LOD, capture stats)
- `tools/objects/` — `build_index.py` (regenerate index.json), `build_lods.py`, `qa_objects.py` (HARD GATE), `_geom.py` (interpreter-mirror tri counter)
- `tools/textures/` — Pollinations pipeline (`pollinations.py`, 12 RPM pacing + model fallback), `svg2png.py`, `resize.py`, `qa_textures.py`
- `public/assets/objects/index.json` — generated index (V0.17: 5,889 objects / 23 categories, 3.1 MB fetch-once)
- `public/assets/objects/catalog/<domain>/*.json` — recipe JSONs, 23 domains: samples(14), walls_gates(348), doors(300), windows(360), rooftop(390), street(310), vegetation(394), furniture(403), decor(397), kitchen_bath(322), interior_arch(294), roads(254), vehicles(185), power_infra(188), lights(180), signage(210), glass(120), stairs_balconies(176), heritage(171), market(212), micro_details(236), soft_cloth(204), theme(221)
- `public/assets/objects/tex/<domain>/*.png` — object textures (1,116 files, 16–128px)
- `fleet/part1/` — 22 Part-1 work orders + dispatch guide (works 1–10 wide catalogs, 11–22 precision + theme bible)
- `research/qa/part1-<domain>/` — per-domain QA evidence (objectlab captures + stats)

## Added in V0.17 (Part 1 fleet merge + integration)
- `fleet/reports/part1-w1..w22-report.md` — all 22 agent reports
- `fleet/reports/part1-w22-THEME.md` — the GTA-6 look bible (40-color palette, dust law, aging ladder, PBR separation)
- `tools/objects/qa_objects.py` — hardened: dim-emissive warning for glow-labelled objects (BUG-0055 class)
- V0.17 merge commits: `MERGE P1-W1..W22` + regenerated index (see worklog)


## Added in V0.18 (Part 2 scaffold + dispatch)
- `docs/PART2-WORLD-SPEC.md` — the Part-2 placement contract (schemas, handmade law, gates G0-G6)
- `src/game/objects/part2Loader.ts` — handmade placements runtime (instanced batches, ring-LOD, procedural suppression)
- `tools/part2/` — `qa_zones.py` (hard gate), `build_zones_index.py` (npm run zones:index/qa), `_qa_test_gen.py` (test fixtures only)
- `fleet/part2/` — part2-work1..35.md (30 zone orders + 5 polish orders) + part2-zones.json (zone table) + README (dispatch guide)
- `research/qa/part2-loader-sample/` — loader end-to-end verification (sample zone + captures)
- `public/world/part2/z01..z30/` — THE HANDMADE CITY (V0.19.0): per zone `zone.json`, `chunks/cX_Y.json` (870,365 placements fleet-wide), `dossier.md` (authorship audit trail), `notes.md` (research); orchestrator addenda recorded in dossiers
- `public/world/part2/zones.json` — generated (never hand-written) by `build_zones_index.py`
- `public/assets/objects/catalog/handmade_z04/…/handmade_z30/` — 150 zone-authored recipes (10 categories, in index.json)
- `fleet/part2/part2-rework-z{05,18,23,26,29}.md` — V0.19 rework orders for the 5 lowest-quality zones
- `fleet/reports/PART2-INTEGRATION-V019.md` — the V0.19 fleet review + merge report


## Added in V0.20 (Part 2 polish wave — 10 PRs)
- `src/engine/celestial.ts` — (W33) Jaipur solar ephemeris + analemma, 29.53-day lunar ephemeris, USNO GMST/LST J2000 star builder, spatial Bortle light-pollution model
- `src/engine/nightLights.ts` — (W34) stratified night-city light rig (street/shop_interior/bazaar_festive/temple_deepam pools, volumetric atmosphere FX group)
- `src/game/objects/part2Atlas.ts` — (W31) WebGL2 DataArrayTexture uber-material atlas (texSubImage3D incremental uploads, LRU layers)
- `src/game/objects/part2Worker.ts` — (W31) off-thread bake pool (TRS+color packing, 2×2 quadrant splitting, bounding spheres)
- `src/engine/part2Loader.ts` rewritten for BatchedMesh — 5 ms frame-budgeted upload queue, quality tiers (potato/low/high/ultra), overlay zones (z_vibes), night-light emitter extraction
- `tools/part2/audit_district_palette.py` — (W32) Theme-Bible district palette audit + `--fix-zones` remap
- `tools/part2/bench_live.py` — (W31) live in-browser benchmark (fps/upload p50-p95/evictions)
- `tools/part2/scaling_lab.mjs` — (W31) offline batching-strategy lab over the real 30-zone dataset
- `tools/qa/v020_smoke.mjs` + `tools/qa/v020_diag.mjs` — headless WebGL smoke suite (5 scenes, console/page error gates, ENGINE_STATS/PART2_DEBUG telemetry)
- `tools/qa/capture_w34.mjs`, `tools/qa_w33_sky.mjs` — per-work-order capture harnesses
- `public/world/part2/z_vibes/` — (W35) non-owning overlay zone: 1,683 vibes/wildlife placements city-wide
- `public/assets/objects/catalog/handmade_z_vibes/` — 8 vibes recipes (laundry lines, kites, dust devils, …)
- `research/qa/part2-{z05,z18,z23,z26,z29}-rework/` + `part2-w3{1..5}/` — QA evidence per PR
- `fleet/reports/PART2-INTEGRATION-V020.md` — this merge's review + conflict-resolution ledger
- `public/assets/objects/index.json` — 6,104 recipes (V0.20 rebuild, BUG-0061)
- New handmade catalog kits: `handmade_z05/` (10), `handmade_z18/` (28), `handmade_z23/` (6 indexed), `handmade_z26/` (19), `handmade_z29/` (33)


## Added in V0.21 (Part 3 engine + Part 4 catalog rebuild wave — 19 merged branches)
- `rust/` — NEW cargo workspace (plan3/w1): `crates/jw-fmt` (versioned binary formats), `crates/jw-geo` (recipe DSL in Rust), `crates/jw-chunk` (chunk decode → batch build, the WASM worker core), `crates/jw-height` (heightfield queries), `crates/jw-bake` (build-time baker CLI: `npm run bake`, `--check` parity, `--grade` burial diagnostics). Authoring stays JSON; nobody needs rustup to run the game.
- `src/wasm/pkg/` — COMMITTED wasm-bindgen outputs (jw_chunk_bg.wasm + JS glue) so the fleet runs without a Rust toolchain
- `tools/qa/v021/` — plan3 QA battery: parity.mjs (TS vs worker vs WASM), bench.mjs (`npm run bench:wasm`), audit.mjs (vision-grid audit), atlas-webgl.mjs, unit tests (15)
- `tools/qa/v021_capture.mjs` — 6 locations × 3 times × 3 presets capture grid; `tools/qa/ledger-v021/ledger.jsonl` — the vision ledger (593 distinct frames)
- `tools/qa/v021/grade.mjs` + `npm run grade` — burial/float CLI for the Part-5 fleet (112,272 slabs: 9,644 buried, 9,274 floated); F4 debug overlay in-game
- `src/engine/` — plan3 regrade: exposure/tonemap calibration per preset×time, neutral D55-D60 noon sun, night ambient floor + rebuilt window-emission system, street-light pool field (1 MiB RGBA8), water probe system, facade-support LOD restore, road-gap extension logic
- `fleet/part4/w{1..18}/` — per-agent vision ledgers (`vision-ledger.jsonl`, ~13.6k entries fleet-wide) + reports
- `research/qa/part4-w{1..18}/` — QA evidence folders (captures, before/after pairs, capture harnesses)
- `research/qa/plan3/` — engine QA evidence (candidate grids, benches, grade runs, smoke logs)
- `public/assets/objects/catalog/` — 17 of 23 categories rebuilt at the GTA bar (w1-w18 merges; vehicles/heritage/handmade_z* NOT rebuilt — w19/w20 never returned); `tex/` 1,179 files (E-FLAT/blank textures fixed: BUG-0064/0065)
- `public/assets/objects/index.json` — 6,108 recipes / 37 categories (regenerated post-merge; 0 drift)
- `fleet/reports/PART3-4-INTEGRATION-V021.md` — this merge's review + integration report
- `package.json` — ADDITIVE scripts: `bake`, `bake:watch`, `rust:check`, `wasm:build`, `bench:wasm`, `grade`; version 0.21.0

## Added in V0.22 (Part 5 territory rebuild wave — 25 merged branches)
- `fleet/part5/part5-work{1..25}.md` — 25 territory orders (one map territory per Gemini 4 Neon agent, full rebuild authority, ≥150 vision-verification gate)
- `fleet/reports/PART5-INTEGRATION-V022.md` — this merge's review + hotfix report
- `public/world/part2/z01..z30/` — REBUILT by the territory fleet (density systems replace V0.19 placement spam): 559,739 placements fleet-wide, G2 ≥90% everywhere, buried-slab rate 0.00%
- `public/assets/objects/catalog/handmade_p5w{1..25}/` — 490 territory-authored recipes (25 namespaces incl. the rebuilt `heritage` and `vehicles` scopes, all in index.json)
- `public/assets/objects/index.json` — 6,598 recipes / 62 categories (regenerated post-merge + post-hotfix; 0 drift)
- `public/assets/objects/tex/` — 1,320 texture files
- `research/qa/part5-w{1..25}/` — per-territory vision evidence: 2,581 committed PNG frames + 928 ledger JSON records
- Orchestrator hotfix (this session): z28 chunk data (G3a/G3b/G4 cleanup, 214 G4 gap-fill tiles, src="new"), 43 recipe fixes (w21 paving skirts, w3 tanka/deck, z26 gate LODs)

## Added in V0.23 (Part 6: engine fidelity iteration 1 + 4 Phase-0 sweeps)

- `src/engine/` — Fidelity Pass: dual-cascade directional shadows (sun + sunNear contact cascade), Rajasthan hemisphere bounce, luma-weighted warmth grade, ACES black floor 0.00018
- `src/game/objects/part2Atlas.ts` — plinth contact-AO, masonry wear breakup, per-family specular separation (metal/glass/plaster)
- `tools/qa/v022/` — 1280×800 headless capture battery (capture/poses/build_ledger/audit_ledger/make_comparisons)
- `tools/qa/ledger-v022/ledger.jsonl` — 446-row engine ledger (432 PASS + 14 FAIL-loop; frames intentionally regenerable, not committed — BUG-0071)
- `research/qa/part6-w{2..5}/` — Phase-0 sweep evidence: 201 committed 1280×800 frames + sha256 ledgers, 1,503-camera waypoint grids, defects registers, rig-stress telemetry, before/after pairs
- `fleet/part6/w{2..5}/vision-ledger.jsonl` + `fleet/reports/part6-w{1..5}-report.md` — sweep vision ledgers + agent reports
