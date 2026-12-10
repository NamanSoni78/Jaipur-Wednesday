# WORK ORDER 5 — AREA a5: Northwest Industrial Belt

## Who you are

You are W5, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w5` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a5** (33 chunks), `scripts/pipeline/areas/a5_rules.json`, `areas/a5_*.py`, `public/world/heroes/a5.json` + `a5_*.glb`, `fleet/reports/w5-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w5-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a5`.

## YOUR AREA: a5 — Northwest Industrial Belt

- **33 chunks** (areas[id=a5].chunks: i0–6 × j9, i0–7 × j10–11, i0–9 × j12), **14,037 buildings** — Shastri Nagar, Sudama Nagar, Hawa Sadak: workshops, godowns, worker housing.
- **Landmarks (world coords):** Regional Science Centre and Science Park (-2030.2, 729.2); Headgevar Circle (-1534.4, 828.7); SSG Pareek PG College (-1191.3, 1969.2); Imperial Hospital (-2200.9, 387.9); Kanvar Kanan Park (-2487.9, 1902.1).
- **Character:** corrugated tin roofs with rust, long low godown rows, brick workshops with steel shutters, tangled power lines (implied via clutter density), and mixed worker housing pockets. This is the grungy, working contrast to the pink city — GTA's industrial-district feel.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w5-analysis.md)
`--stats a5`: separate workshop clusters from housing pockets (height histograms: sheds 4–7 m vs housing 6–11 m; tile mixes; road classes — the railway line passes through the south).

### 2. INDUSTRIAL FABRIC (a5_rules.json — main deliverable)
- **Sheds/godowns** (workshop clusters): `t:"tin_shed"` / `"industrial_brick"`, f 1–2, hM 4–7, `rt:"tin_rusted"` on ≥ 60% (rest gravel), `rc` rust/gray range `#9aa4ac #8a6a5c #7d6a6e`, long footprints kept.
- **Ground-floor character**: `g:"industrial_brick"`? NO — `g` must be a FACADE tile; use `g:"commercial"` for workshop fronts facing roads (nearRoad ≤ 12 m) — steel-shutter read.
- **Worker housing pockets**: `t:"ochre_residential"/"plaster_pastel"`, f 2–3, warm walls `#d9c9a8 #cbb894`, `rf:2` ~20%, `tk` tanks 45%.
- **NO pink, NO office glass** (keep the contrast zones honest).

### 3. THE RAILWAY + YARD EDGE
Long railway godowns parallel to the tracks (S band of j12 chunks): t industrial_brick, hM 5–6, uniform spacing via your script; flat gray roofs.

### 4. SCIENCE CENTRE CIVIC ISLAND
Regional Science Centre (-2030, 729): `t:"office_glass"`/`"commercial"`, f 2–3, `g:"glass_v2"`, a small plaza (suppress within 25 m + zn urban + palm grid `a5_civic.py`).

### 5. PROPS ENRICHMENT (`a5_props.py`)
Streetlights on main roads (cl 1–3); sparse trees on housing lanes only (industrial yards stay bare — 0–20 trees/chunk there); tanks per §2; scrub (kind 2) on vacant lots.

### 6. QA (→ fleet/reports/w5-report.md, with shots)
BEFORE/AFTER: a godown row at golden hour (rust roofs catch low sun — your money shot) `pos=-2000,900&alt=25&t=17.5`; Hawa Sadak roundabout area; a housing lane; Science Centre; one night shot with lit workshop windows `t=2&alt=25`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w5` pushed + PR opened (head `fleet/w5`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w5-analysis.md` + `w5-report.md` in branch.
