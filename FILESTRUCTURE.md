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
