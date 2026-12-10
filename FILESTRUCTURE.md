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
├── skills/                    # project skill library (from user's SKILLS.zip, updated over time)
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
│   └── HERO-LANDMARKS.md      # * V0.11: hero GLB list + Mech3D pipeline notes
│
├── work/                      # scratch dir for work orders given to subagents (not app code)
│   ├── A_PIPELINE.md          # * work order: data pipeline agent
│   ├── B_ATLAS.md             # * work order: texture atlas agent
│   └── C_ENGINE.md            # * work order: engine agent
│
├── scripts/
│   ├── pipeline/              # Python: real Jaipur data pipeline (owner: agent A / future sessions)
│   │   ├── requirements.txt
│   │   ├── 00_download.py     # Overture themes + Copernicus GLO-30 DEM for the 8x8 km box
│   │   ├── 01_process.py     # project, clean, tag, fallback-height/color assignment
│   │   ├── 02_chunks.py       # slice into 20x20 chunk JSON + gzip
│   │   ├── 03_heightmap.py    # 1024x1024 uint16 heightmap.bin
│   │   ├── 04_minimap.py      # minimap.png + landmarks.json
│   │   ├── 05_validate.py     # QA: counts, NaN checks, sample plots → research/qa/pipeline/
│   │   └── run_all.sh
│   ├── atlas/                 # Python: texture atlas generator (owner: agent B / future sessions)
│   └── mock/                  # mock_world.py placeholder generator (dev only, overwritten by pipeline)
│
├── public/
│   ├── world/                 # THE WORLD (generated; committed; regenerable via scripts/pipeline)
│   │   ├── manifest.json      # world metadata: bounds, rotation, heightmap range, enums, sources
│   │   ├── heightmap.bin      # uint16 1024x1024, cm, min terrain = 0
│   │   ├── minimap.png        # top-down map for HUD minimap + big map overlay
│   │   ├── landmarks.json     # teleport targets (curated + Overture places)
│   │   ├── chunks/c{i}_{j}.json.gz   # 400 chunks, i=0..19 west→east, j=0..19 north→south
│   │   └── atlas/             # texture atlas (albedo/normal/rough/emissive + atlas.json)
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
│       └── teleport.ts        # landmark flyTo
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
