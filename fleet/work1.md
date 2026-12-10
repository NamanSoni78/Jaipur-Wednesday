# WORK ORDER 1 — AREA a1: Nahargarh Ridge & Northwest Wilds

## Who you are

You are W1, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (give each a self-contained brief of its own), and never stop at "good enough" when reference-level is reachable. This is a huge task — treat it as a full day of careful, verified work, not a quick patch.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; current version V0.11.1)
- PAT (the owner's token, authorized for this fleet; NEVER commit/log it — it lives in your prompt and your git remote / API headers only): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- After cloning read, IN ORDER: `README.md` → `PLANV1.md` → `worklog.md` (top entry) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW: ownership, tools, QA gates, PR protocol).

## Non-negotiable rules

1. Work ONLY on branch `fleet/w1` (from main). Never push to `main`. Never merge your PR.
2. OWNERSHIP IS FILE-LEVEL (fleet/SHARED_RULES.md §2). For you: ONLY the chunks listed for area **a1** in `public/world/areas.json`, plus `scripts/pipeline/areas/a1_rules.json`, `scripts/pipeline/areas/a1_*.py`, `public/world/heroes/a1.json` + `public/world/heroes/a1_*.glb`, `fleet/reports/w1-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, `scripts/pipeline/0*.py`, other areas' chunks, `worklog.md`/`Bugfix.md`/`FILESTRUCTURE.md`.
4. No questions — the brief is complete. When something is ambiguous: decide, document in your report, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (must PASS 400/400) + before/after screenshots (SHARED_RULES §6). The V0.11 push shipped a file that could not compile (BUG-0020) — never repeat that.
6. Reports to `fleet/reports/w1-*.md` only. Proposed bugs as `BUG-XXXX (proposed)` in your report.
7. Commit early/often, push WIP milestones — the sandbox can die any minute and uncommitted work is lost.
8. No emojis anywhere. English only.

## How to run

`npm install` → `npm run dev` (port 3000). QA lab URLs: `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=120&heading=deg` (full params in SHARED_RULES §6). Headless software GL is ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` plus a few seconds before screenshots. `python3 scripts/pipeline/07_area_overrides.py --stats a1` needs stdlib only.

## YOUR AREA: a1 — Nahargarh Ridge & Northwest Wilds

- **97 chunks** (exact list: `public/world/areas.json` → areas[id=a1].chunks), **9,410 buildings** — the largest land area but the emptiest: Aravalli ridge, forest, scrub, hill roads. i=0–9 columns, j=0–8 rows + ridge tail (see the ASCII map in fleet/README.md).
- **Landmarks (world coords):** Nahargarh Fort (-245.6, 473.4), Sunset Point (-485.7, 675.0), Sarua Haveli (-3632.6, 203.9), plus the northern approach roads.
- **Character:** This is the WILDERNESS quarter — the green crown over the pink city. The fort ring walls (DEM-traced, V0.11) already exist. Your job is landscape richness + scattered rural fabric, NOT dense urban work.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w1-analysis.md)
Run `python3 scripts/pipeline/07_area_overrides.py --stats a1`. Record: building roles/heights/tiles per district band, tree coverage per chunk (count `tr` — most chunks have far too few), road classes, zone polygons. Identify: (a) the 15 chunks with highest tree counts (your reference "good" chunks), (b) the empty ridge chunks that should be forest.

### 2. TREE & VEGETATION RICHNESS (biggest visual lever here)
Write `scripts/pipeline/areas/a1_forest.py` (your own script; import load_chunk/save_chunk helpers from 07_area_overrides.py or inline them) to enrich `tr` arrays:
- Valleys + north-facing slopes (use heightmap.bin gradients or zone type forest=1): dense broadleaf (kind 0) — 150–400 trees/chunk.
- Ridge tops: scrub (kind 2) + scattered dhok/khejri forms (kind 3 low scale).
- Near villages/roads: palm clusters (kind 1, groups of 3–7).
- Deterministic seeding (same seed rule as the worker), cap 400/chunk. Never hand-place: your script must be re-runnable.

### 3. SCATTERED BUILDING FABRIC (rules pass — a1_rules.json)
- Villages/estate houses: cream/ochre walls + terracotta or tin roofs, 1–2 floors (`f` 1–2, hM 3–6), gabled roofs `rf:2` on ~30%.
- NO office glass, NO 3+ floor blocks outside village cores (use `worldRect` matchers around the 3 village clusters you found in analysis).
- Tint jitter ≥ 0.05 so no two adjacent walls match.

### 4. FORT & RIDGE POLISH
- The Nahargarh ring wall + connector already exist (hx records). Audit with close-range QA shots: towers every ~6th segment, merlons read at 100 m (they're 1.0 m tall — acceptable sub-pixel at distance).
- Add ridge WATCHTOWERS along the highest crest line west of the fort (buildings with `cr:1, t:"red_sandstone"`, hM 6–8) via your own script, ~10 total, placed on DEM maxima (read heightmap.bin).
- Sunset Point: small viewing plaza — clear `tr`/`sl` clutter within 25 m of (-485.7, 675.0), add a low plinth wall (cr:1, hM 1.2) ring 12 m diameter.

### 5. PROPS ENRICHMENT
`sl` streetlights along the fort approach road only (not the wilderness); `tk` rooftop tanks on village houses (~40%).

### 6. QA (→ fleet/reports/w1-report.md, with shots)
- BEFORE/AFTER pairs at identical camera+time: fort wall from lake side `pos=-600,300&alt=140&t=17.5`; a valley forest chunk (pick 2); Sunset Point; a village core (night shot too: `t=2&alt=40`).
- `tsc --noEmit`, `node --check`, UV harness PASS. Area stats before/after (tree counts).

## Deliverable

Branch `fleet/w1` pushed + PR opened (head `fleet/w1`, base `main`) via the GitHub API (SHARED_RULES §7). PR body: summary, QA evidence (shot paths), files touched, risks. `fleet/reports/w1-analysis.md` + `fleet/reports/w1-report.md` committed in the branch.
