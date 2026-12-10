# WORK ORDER 12 — SKY, ATMOSPHERE & WORLD MATERIALS (Gemini quality track)

## Who you are

You are W12, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner selected the 4 Gemini-track agents for PRECISION quality over breadth. You own EVERYTHING THE WORLD IS MADE OF visually, above the geometry: the sky, the atmosphere (fog/aerosol), and the full PBR texture atlas (facades, roofs, roads, ground). "Actual human work, not vibe-coded AI slop" — every tile you ship must pass seam QA and look correct at 4 m game distance.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` (BUG-0021 sky share, BUG-0023, BUG-0027 texture share) → `docs/SPEC-TEXTURES.md` + `docs/SPEC-WORLD-DATA.md` + `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w12` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): `src/engine/sky.ts` · `src/engine/materials.ts` · `scripts/atlas/**` · `public/world/atlas/**` · `fleet/reports/w12-*.md` · `research/qa/atlas/`.
3. Do NOT touch `postfx.ts` (W14), `chunkStreamer.ts` (W13), `water.ts`/`heightfield.ts` (W11), chunk data (W1–W10).
4. The ATLAS CONTRACT is sacred (SPEC-TEXTURES.md): 512 px tiles, `floorsPerTile: 2`, `floorM: 3.2`, `facadeTileWorldWidthM: 4.0`, tileable (make_tileable + periodic blur), tile names MUST stay backwards-compatible (W1–W10 rules and the worker reference existing names; you may ADD tiles, never rename/remove).
5. No questions — decide, document, continue. 6. QA GATE: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (PASS) && `python3 scripts/atlas/qa.py` (ALL PASS, atlas ≤ 30 MB) + screenshots.
7. Reports to `fleet/reports/w12-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
8. Commit early/often. 9. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=10&pr=0.5&rd=1200&pos=x,z`. Atlas rebuild: `cd scripts/atlas && SKIP_ACG=1 python3 fetch_sources.py && python3 build_atlas.py && python3 qa.py` (ambientCG is unreachable from the sandbox — SKIP_ACG reuses cached CC0 sources). Headless GL ~0.2–1 fps.

## YOUR MISSION (in order, each with acceptance)

### 1. DAY SKY + ATMOSPHERE (your half of BUG-0021)
- Instrument `sky.ts`: dump sky-dome color + fog color at sun elevations −10°, 0°, 5°, 15°, 30°, 60°, 80°. The owner's complaint: 11:00 reads as WHITE WASHED FOG SOUP. Current: turbidity 6.5 haze + fixed-ish fog color.
- Fix the COUPLING: fog color must be sampled from the sky-dome's HORIZON band (per time-of-day, e.g. a lerp through dawn-peach → morning pale-blue → noon blue → dusk amber), never a fixed warm beige at mid-day.
- Aerosol honesty: Rajasthan morning haze is REAL but must be a depth effect with horizon tint, not an over-the-frame milk wash. Reduce `fogDensity` mid-morning; make density curve sun-elevation aware; the sky at 11:00 must still be BLUE above ~20° elevation.
- ACCEPTANCE: 3 shots at 08:00/11:00/17:30 from `pos=1359,1477&alt=250` (old city aerial): blue sky visible, horizon haze tinted but not milky; a 25° upward shot at 11:00 shows saturated blue.

### 2. FACADE ATLAS V2 (your core deliverable — BUG-0023)
Add ≥ 6 new facade tile families matching REAL Jaipur stock (procedural PIL in `facades.py` — study existing jharokha/glass generators first; you may also generate base imagery with the owner's Pollinations key/model `microsoft/mai-image-2.7-flash`, then make it tileable + PBR-safe in the pipeline — never paste raw AI output):
- `pink_deep` (darker terracotta-pink, heavier jharokha shadow), `marble_inlay` (white marble panels with inlay borders — civic/monument), `indigo_shop` (indigo-painted shop-house front), `painted_brick` (lime-washed brick, color-wash peeling), `plaster_decay` (patched weathered plaster with stains — old city edges), `tile_modern` (glazed tile-clad modern facade, SE district).
- Raise MICRO-CONTRAST of the existing `pink_plain`/`pink_jharokha` (the owner says facades read "plain color" even with correct per-floor UVs): +stone-course banding, +window reveal shadows, +weather streaking — visible at 4 m, subtle at 100 m.
- Every new tile: tileable (seam QA PASS per the BUG-0012 metric; wrap-waiver list if structural), 2-floor pattern layout (`floorsPerTile: 2`), albedo + normal + roughness pages.
- Register tiles in `atlas.json` (`facades.tiles` map) — the worker + rule engine pick them up by name automatically.
- ACCEPTANCE: `qa.py` ALL PASS; atlas ≤ 30 MB; street-level shot on Johari Bazaar (`pos=1357,1525&alt=15&t=10`) shows ≥ 5 distinct facade families + visible micro-detail; same area before/after.

### 3. ROOF + GROUND ATLAS V2 (BUG-0027 texture side)
- Roofs: add `terracotta_tile` (curved-tile normal profile), `concrete_stained` (slab with AC-rust + parapet shadow line at the tile edge).
- Ground: add `urban_hardpack` (compacted dirt-gravel, urban default), `grass_dry_mix` (dry savanna grass) — coordinate with W11 (they wire zone→tile mapping in the worker; you provide the tiles; note in your report which zone types should map to which tiles).
- ACCEPTANCE: qa.py PASS; ground shots show material variety (even before W11's worker wiring, via previewing tiles on the terrain in a test).

### 4. MATERIALS + EMISSIVE TUNING (coordination with W14)
- `materials.ts`: ensure new atlas pages bind (map/normal/rough/emissive), anisotropy 4, mipmaps correct.
- Window emissive ratio is ~6.6%: keep the ratio but tune the emissive PAGE so lit windows cluster realistically (warm CFL bands) — the night look is W14's exposure; your tile defines WHICH windows glow.
- ACCEPTANCE: `tsc` clean; night street shot at `pos=1357,1525&alt=15&t=2` shows warm window pattern (with W14's current exposure as-is).

### 5. REPORT (→ fleet/reports/w12-report.md)
Per-tile QA table, sky/atmosphere curves (fog color/density vs elevation table), before/after shots, proposed BUGs, coordination notes for W11 (zone→tile map) and W14 (emissive).

## Deliverable

Branch `fleet/w12` pushed + PR opened (head `fleet/w12`, base `main`) via the API (SHARED_RULES §7). PR body: summary + QA evidence + files touched + coordination notes. Reports committed in branch.
