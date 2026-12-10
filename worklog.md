# WORKLOG — Jaipur Wednesday (version-managed)

> RULES: newest entry on top. Every work session = one entry with date, version, what was done, decisions, bugs, handoff notes. Never edit old entries except to append a correction note. If the sandbox resets, this file is the memory.

---

## [V0.11] 2026-12-10 — Session 3: HERO LANDMARKS (fort walls, Hawa Mahal, Jal Mahal, water polish)

**Goal:** V0.11 world polish — hero landmarks so the city reads as JAIPUR, not a generic Indian city.

### Done this session
- **Research:** Hawa Mahal (5-storey pyramidal screen, ~15 m, 953 jharokhas, 1799), Jaigarh ramparts (~3 km), Jal Mahal (46×30 m base, 4 of 5 storeys submerged). Overture `nm` audit: 121 named buildings incl. City Palace complex (Chandra Mahal, Mubarak Mahal, Diwan-i-Aam/Khas), Albert Hall, gates, Nahargarh palace — real footprints already in the world.
- **Hero chunk system (data-driven, no engine protocol change):**
  - `scripts/pipeline/06_heroes.py` — idempotent chunk patcher (strips `hx` records, reinjects, suppresses colliding generics, marks upgraded monuments `up=1` so suppression never eats them).
  - Worker: building records gained `t` (forced facade tile), `cr=1` (crenellated parapet — merlon boxes along roof edges, ring ≤ 2), `ch` (chhatri count override).
  - 312 hero records across 11 chunks; 13 named monuments upgraded (taller + red_sandstone + chhatris).
- **Fort walls from the DEM:** Copernicus contour tracing (elevation > 575 m ring around Nahargarh: 149 pts; > 505 m around Jaigarh: 145 pts) → crenellated wall segments + watch towers; ridge connector wall Nahargarh→Jaigarh via ±780 m window max-elevation walk (the "Great Wall of Jaipur").
- **Hawa Mahal:** Overture has NO footprint at the real site — built procedurally on the exact coordinates (1359.6, 1476.9): 5 stepped tiers (48→40 m, 15 m tall, red_sandstone), rear palace block, chhatris. **Jal Mahal:** replaced the wrong 3435 m² Overture blob with the real 46×30 m base + 4 chhatris.
- **Water polish (BUG-0010):** fresnel exponent 3→5 + 22% sky floor (aerial lake reads bright, not olive-teal), broad glitter lobe, night-adaptive deep color.
- **QA battery v3:** morning-light tuning (BUG-0017 — golden-hour shots aimed into the sun), `pr=0.5` for software GL, `fort_walls` + `hawa_hero` shots added.

### Decisions (locked)
1. **Heroes are chunk data, not a separate GLB layer** — reuses building emission, per-floor UVs (BUG-0011), streaming, LOD rings with zero engine protocol change. A GLB hero hook (Mech3D-authored assets) remains planned for V0.12.
2. **Fort walls traced from the real DEM** (not hand-drawn): the contour ring follows the actual Aravalli shoulder, so crenellations sit on real terrain.
3. **Hawa Mahal facade = red_sandstone tile per-floor repetition** — the carved-niche tile pattern repeats per 3.2 m floor band and reads as the pierced screen at game distance; a dedicated hand-painted hero facade texture is V0.12 candidate.

### Bugs fixed this session
BUG-0010 (water), BUG-0016 (hero injection: cm/m centroid, self-suppression, boundary trace), BUG-0017 (QA into the sun). All in Bugfix.md.

### QA results (battery v5, sandbox software GL)
- Night shots (full postfx): johari/miroad read as lit bazaar streets — dark sky, emissive windows ✓
- Fort walls: VLM confirms the ridge wall + crenellated structure descending the hill (Nahargarh ring) ✓; merlon teeth read only at close range (1.5 m merlons sub-pixel at 100 m+ — expected)
- Hawa Mahal hero: tiered mass visible; street-level facades show per-floor structure in the near field
- KNOWN LIMITATION (BUG-0018, OPEN): daytime city views + GTAOPass/Bloom = white-out on headless SWGL (half-float targets); day QA shots therefore use `ao=0&bloom=0`. VERIFY ON REAL GPU next session — the full look (AO+bloom) is expected to work there.
- Morning look at 08:30 = pale hazy sky by design (turbidity 6.5); the approved golden-hour GTA look is 17:30 — re-verify both on real GPU.

### Handoff notes
- `06_heroes.py` is idempotent — safe to re-run after a world rebuild (`scripts/pipeline/run_all.sh` then `06_heroes.py`).
- Worker tile overrides only apply to records WITH `t`; pickFacade unchanged for everything else.
- Mech3D tool lives at `tools/mech3d_v10_studio.html` (GLB/OBJ/STL export) — the engine-side GLB hook is the next step for hand-authored hero meshes.

---

## [V0.1.1] 2026-12-10 — Session 2 (REBUILT): real texture atlas + per-floor facades + night sky

> NOTE: the original V0.1.1 session was lost to a sandbox rollback (snapshot ~Dec 9 11:26).
> This entry documents the REBUILD, verified end-to-end and pushed to GitHub.

### Done
- **Restored/rebuilt:** real PBR atlas (Poly Haven 15/15 + ambientCG 17/20 CC0, 22.3 MB, all seam QA PASS), BUG-0011 per-floor wall quads (harness PASS on 400/400 chunks ring 1 + ring 3), night-sky fix (skySunDirection), PCFShadowMap, QA lab URL params (`?t/spawn/pos/alt/heading/auto/pr/rd/fog/ao/bloom/shadows`), watermark-free title art.
- **New fixes found during the rebuild:** BUG-0012 (atlas tileability: make_tileable + periodic blur + per-line P99 seam metric), BUG-0013 (tin joint-groove height doubling), BUG-0014 (brick detrend + period-aligned crop — VLM verified CONTINUOUS), BUG-0015 (wrap-feature QA waiver, VLM-verified).
- **Git surgery (BUG-0007 redo):** outer `/home/z/my-project/.git` (tracked real secrets) deleted; fresh repo at project root; **pushed to GitHub main** — the session rollback proved why: uncommitted work is lost work.

### Verification
- `npx tsc --noEmit` clean; `scripts/atlas/qa.py` OVERALL: ALL PASS (23.28 MB < 25 MB budget); `node scripts/qa/test_worker_uvs.js` PASS; emissive ratio ~6.6%.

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
