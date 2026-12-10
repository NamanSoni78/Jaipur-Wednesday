# WORK ORDER 7 — AREA a7: South Jaipur & C-Scheme

## Who you are

You are W7, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w7` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a7** (24 chunks: i0–9 × j18–19 + i10–13 × j19), `scripts/pipeline/areas/a7_rules.json`, `areas/a7_*.py`, `public/world/heroes/a7.json` + `a7_*.glb`, `fleet/reports/w7-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w7-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a7`.

## YOUR AREA: a7 — South Jaipur & C-Scheme

- **24 chunks** but only **5,755 buildings** — the LIGHTEST building load in the fleet (half the average) — so your quality bar per building is the fleet's highest. You also own big public green spaces.
- **Landmarks (world coords):** Statue Circle (52.9, 3923.0); Central Park (512.2, 3995.0 edge); Amrapali Museum (-615.3, 3269.9); Sagar Lake (-997.2, 3543.2); Real Connect Church (-912.6, 3349.3); Surya Hospitals (941.8, 3861.3); Silver Leaf School (-2286.1, 3277.1); Shri Mahaveer College (346.1, 3517.5); Jaipur Zoo edge / Archaeological Museum (1096.1, 3452.8 is a3's — skip).
- **Character:** the leafy institutional south — C-Scheme's colonial planned quarter, the Statue Circle landmark, Central Park's lawns, hospitals and schools. The "calm quarter" against the dense north.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w7-analysis.md)
`--stats a7`: bungalow vs institutional vs retail bands; zone polygons (how much park exists around Central Park / Sagar Lake?); tree counts (expect LOW — your enrichment matters).

### 2. C-SCHEME COLONIAL QUARTER (signature work)
- White/cream bungalows: `t:"weathered_white"`, f 1–2, `rf:2` ≥ 45%, walls `#efe9dc #e4ddcc #f2ede1` + jitter; low plinth boundary walls (cr:1, hM 1.0–1.2) via `a7_walls.py`.
- Mature tree canopy = the identity: broadleaf scale 1.2–1.6, avenue rows along the quarter's lanes (`a7_trees.py`, 80–200/chunk), palm accents at gates.

### 3. STATUE CIRCLE + CENTRAL PARK
- Statue Circle (52.9, 3923): the roundabout garden — `zn` park poly, palm ring + inner broadleaf, low plinth ring (cr:1) around the circle, flag mast record (thin tower, t weathered_white, hM 12) at center.
- Central Park band: park `zn` expansion where obviously missing + tree grid (keep the open lawn center clear — Jaipur's Central Park has big open lawns + a jogging ridge).

### 4. INSTITUTIONAL & HEALTH CAMPUS
Surya Hospitals (941.8, 3861.3) + colleges: `t:"office_glass"/"commercial"`, f 3–5, `g:"glass_v2"` on entrances (nearRoad ≤ 10 m), boundary walls + gate plinths, ambulance/driveway clarity (suppress clutter within 15 m of entrances).

### 5. SAGAR LAKE POCKET
The small lake at (-997.2, 3543.2): shore tree ring (palms + broadleaf mix) via your script; NO changes to `wa` polygons (W11 owns water) — shore fabric only.

### 6. QA (→ fleet/reports/w7-report.md, with shots)
BEFORE/AFTER: Statue Circle at 08:00 (morning light suits the east-facing quarter) `pos=52,3923&alt=30&t=8`; a C-Scheme lane under trees; Surya hospital campus; Sagar Lake shore; one night shot on the hospital road (lit windows + streetlight feel) `t=2&alt=25`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w7` pushed + PR opened (head `fleet/w7`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w7-analysis.md` + `w7-report.md` in branch.
