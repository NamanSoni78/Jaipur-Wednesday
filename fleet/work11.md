# WORK ORDER 11 — GROUND, BUILDING PLACEMENT & WATER (Gemini quality track)

## Who you are

You are W11, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner selected the 4 Gemini-track agents for PRECISION engineering over breadth. You own the PHYSICAL WORLD surface: terrain rendering, building placement, ground materials, and water. This is engine + pipeline code work with measurable acceptance criteria — "actual human work, not vibe-coded AI slop."

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` (BUG-0024/25/26/27 are YOURS) → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w11` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): `public/workers/chunkWorker.js` **(ground / building-base / water build sections ONLY — W13 owns the LOD/budget sections; keep edits surgical)** · `src/engine/water.ts` · `src/engine/heightfield.ts` · `scripts/pipeline/01_process.py` + `02_chunks.py` (placement/overlap data fixes) · `fleet/reports/w11-*.md` · `research/qa/`.
3. Do NOT touch `src/engine/sky.ts|materials.ts|postfx.ts|chunkStreamer.ts` (W12/W14/W13), other areas' chunk content edits (W1–W10 rules may run later; you only fix SCHEMA-level placement, not per-building looks).
4. No questions — decide, document, continue. 5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots at the listed camera spots.
6. Reports to `fleet/reports/w11-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=&heading=`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. Python deps for pipeline: `tools/venv-pipeline`.

## YOUR BUGS (from the owner's real-GPU session)

- **BUG-0025 — "houses are buried in ground"**: worker sets building base = MIN footprint-corner terrain − 0.4 m; the ground mesh renders a 51×51 grid (8.125 m spacing) with BILINEAR heightmap sampling. Between grid samples the rendered mesh can dip below the sampled corner height (the mesh is planar per quad, the sampler is bilinear on the 1024² grid — two different functions), so on slopes walls sink into the rendered ground.
- **BUG-0024 — "things are mixing with each other"**: Overture footprints overlap (merged-source artifact); no dedup at ingest.
- **BUG-0026 — "super bad water"** at ground level: Man Sagar lacks depth gradient, shore transition, specular response (aerial view was fixed in V0.11 — ground-level was not).
- **BUG-0027 — "ground is too bad"**: single `sand_dirt` tile at world/8 UV + flat zone tints; no material variety.

## MISSION (in order, each with acceptance)

### 1. PLACEMENT FIX (BUG-0025) — highest priority
- Root-cause precisely: instrument a harness (extend `scripts/qa/test_worker_uvs.js` pattern) that, for N buildings across hill/flat chunks, computes (a) worker base (min-corner − 0.4), (b) the rendered ground-mesh height at each wall vertex (the actual 51×51 quad), (c) the sink depth where mesh > base.
- Fix A (preferred): compute `base` from the SAME function the ground mesh uses — sample the bilinear heightfield at each footprint corner, take min, then subtract a sink that guarantees coverage of quad-sag (analytic worst-case sag of a bilinear patch over its 4 corners is small; 0.15–0.25 m should suffice on ≤15% slopes — compute, don't guess).
- Fix B (belt+suspenders, also covers steep slopes + data noise): emit a **foundation plinth** — a short vertical skirt from base to base+0.35 m around the footprint (reuse wall emission with a plain band UV into the facade tile's base band; ~2 extra tris per edge). Stone-ish color tint.
- ACCEPTANCE: harness reports max visible sink < 5 cm at 500 sampled buildings across 6 hill chunks; slope-test screenshots at (-245,473 fort approach), (2694,-1576 east ridge), (1359,1477 walled city flat) show no buried floors and no floating slabs.

### 2. OVERLAP DEDUP (BUG-0024)
- In `01_process.py` (or a post-pass in `02_chunks.py`): shapely-based pairwise overlap resolution per chunk (ignore self-intersections < 1 m²): keep the larger footprint; if the smaller's centroid is outside the larger → keep both (adjacent, not overlapping); if inside → drop or shrink toward its centroid until disjoint (drop if < 4 m² remains).
- Keep it deterministic and idempotent (rerunnable); record per-chunk removed counts.
- ACCEPTANCE: harness counts overlapping pairs before/after; 95%+ resolved; spot-check 5 famous blocks (City Palace block, Hawa Mahal block, Johari Bazaar) — no visibly interpenetrating boxes at street level.

### 3. GROUND SYSTEM V2 (BUG-0027 — geometry/material side; W12 owns atlas tiles)
- Zone-driven multi-tile ground in the worker's `buildGround`: per-vertex, pick the ground TILE by zone type (water→sand, forest→forest_floor, scrub/park→dry_grass, barren→rock_gravel, urban/farmland→sand_dirt) instead of the single `sand_dirt` + tint. Blend by mixing vertex COLOR across zone edges (existing zone tint system) — visual blend without a splat map.
- Fix the visible UV swimming: world/8 m tiling is fine; check for anisotropy on hills (slope UV stretching) — adjust UV scale by slope or accept and document.
- ACCEPTANCE: from altitude 300 m, the Aravalli foothills show ≥3 distinct ground materials; near-spawn street-level ground reads as dirt/hardpack, not sand.

### 4. WATER PASS 2 (BUG-0026)
- Depth-based color: at build time, per water vertex compute terrain height below (heightfield sample) → per-vertex depth attribute → shader mixes shallow (turquoise-teal, e.g. #3f7f86) to deep (dark slate #16333a) over 0–4 m; shore gets a light sand rim via depth < 0.3 m.
- Sun-glitter: keep the V0.11 broad lobe; add gentle shore-normal ripple bands (procedural in-shader, no new textures unless you source a CC0 normal — then coordinate the atlas slot with W12 in your report).
- Man Sagar causeway read: from `pos=1900,-2200&alt=12` the water must show gradient + sparkle at 10:00 and 17:30, and moon-glitter at 21:00.
- ACCEPTANCE: causeway-level + aerial shots at 3 times of day; VLM-style self-review: "does it read as a real lake? gradient + horizon sparkle + shore rim".

### 5. REPORT (→ fleet/reports/w11-report.md)
Root causes with numbers (sink depths, overlap counts), what you changed, screenshots before/after for each bug, proposed BUG-XXXX entries, risks for the merge (especially chunkWorker.js section overlap with W13).

## Deliverable

Branch `fleet/w11` pushed + PR opened (head `fleet/w11`, base `main`) via the API (SHARED_RULES §7). PR body: summary + per-bug QA evidence + files touched + merge risks. Reports committed in branch.
