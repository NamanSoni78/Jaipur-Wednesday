# WORKLOG — Jaipur Wednesday (version-managed)

> RULES: newest entry on top. Every work session = one entry with date, version, what was done, decisions, bugs, handoff notes. Never edit old entries except to append a correction note. If the sandbox resets, this file is the memory.

---

## [V0.1.0] 2026-12-09 — Session 1: THE WORLD (data + engine + graphics)

**Goal of session:** Phase 1 only — real Jaipur 8x8 km world at GTA-grade graphics, streaming in Next.js. No characters/vehicles/logics.

### Done this session
- Read user context: SKILLS.zip (7 skills copied into `skills/`), full other-AI chat log (archived at `research/CONTEXT_chat_with_another_ai.txt`), Mech3D tool (archived at `tools/mech3d_v10_studio.html` for V0.11 hero assets).
- Environment: Node 24.23, Python 3.12.16, 2 CPU / 4 GB RAM sandbox. Preview = port 3000 via sandbox gateway (fullstack-dev skill).
- Scaffolded **Next.js 16.5.1 + React 19.3.1 + TypeScript + three@0.187.0 + @types/three** at `download/workspace/jaipur-wednesday` (git initialized by create-next-app).
- Locked world architecture (see PLANV1 §2 + `docs/SPEC-*.md`): UTM 43N → center (26.940778, 75.819335) → rotate +21.36° (exact value computed by pipeline and stored in `manifest.json`) → 20x20 grid of 400 m chunks, gzipped JSON; uint16 heightmap 1024² (7.8125 m/px, cm units, min-terrain=0).
- Wrote version-discipline docs: PLANV1.md, worklog.md (this), Bugfix.md, FILESTRUCTURE.md, README.md.
- Wrote interface specs so parallel agents can't collide: `docs/SPEC-WORLD-DATA.md` (pipeline contract), `docs/SPEC-TEXTURES.md` (atlas contract), `docs/SPEC-ENGINE.md` (engine contract).
- Dispatched 3 parallel subagents (work orders in `work/`): A = real-data pipeline (Overture + Copernicus DEM + zones/trees/props + minimap), B = PBR texture atlas (ambientCG CC0 + procedural Jaipur facades), C = Three.js streaming world engine + Next.js HUD.
- Mock world generator `scripts/mock/mock_world.py` (placeholder chunks/heightmap/atlas so C develops before real data lands; real pipeline overwrites).
- Pollinations AI art (user's key, model `microsoft/mai-image-2.7-flash`): loading/title screen art in `public/art/`.

### Decisions (locked)
1. **Chunk size 400 m / 20x20** (not 250 m/32x32): fewer draw calls, ~same data volume, ring tuning still fine.
2. **Chunks are gzipped JSON, not GLB**: browser worker does fetch→gunzip→geometry build. Gives us LOD control, Rapier colliders later, tiny git footprint. GLB precompilation rejected for V0.1.
3. **Global heightmap.bin (uint16)** shared by chunks and future physics heightfield; every chunk samples the same bilinear function → zero terrain seams.
4. **Post-processing via three/addons** (EffectComposer + GTAOPass + UnrealBloomPass + OutputPass + SMAA) — no extra deps beyond three; matches the proven prototype values from the user's other-AI chat (golden: sun 0xffcb96 @3.0, fog 0xdca078, exposure 1.05, bloom 0.22; night: windows 0xffb85c @2.0, bloom 0.65).
5. **Props recipes from user-approved prototype**: 3-puff trees, chhatri domes on monuments, black Sintex rooftop tanks, emissive streetlight bulbs.
6. **Texture sourcing**: ambientCG (real CC0 PBR) + procedural PIL (Jaipur pink/jharokha/shopfronts) + AI accents — never a single technique (user's rule).
7. **Secrets**: GitHub PAT and API keys never committed. PAT lives outside the repo at `/home/z/my-project/.secrets/` in the sandbox only.

### Handoff (next session start here)
- Read PLANV1.md → this file → FILESTRUCTURE.md → Bugfix.md.
- Run the app: `cd download/workspace/jaipur-wednesday && npm run dev` (port 3000), or `npm run build && npm start`.
- Regenerate world: `cd scripts/pipeline && ./run_all.sh` (downloads Overture + DEM, rebuilds `public/world/`).
- Next phase per plan: V0.11 hero landmarks or V0.2 Rapier capsule walker.
- Known open items: listed in Bugfix.md at session end.

(Entry finalized at session end — see bottom of this entry for final status.)
