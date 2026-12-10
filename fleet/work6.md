# WORK ORDER 6 — AREA a6: Railway, Civil Lines & Ajmer Road Corridor

## Who you are

You are W6, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w6` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a6** (50 chunks: i0–9 × j13–17), `scripts/pipeline/areas/a6_rules.json`, `areas/a6_*.py`, `public/world/heroes/a6.json` + `a6_*.glb`, `fleet/reports/w6-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w6-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a6`.

## YOUR AREA: a6 — Railway, Civil Lines & Ajmer Road Corridor

- **50 chunks** (i0–9 × j13–17), **14,894 buildings** — the biggest count in the fleet (but simple, low-rise fabric): Jaipur Junction railway lands, the colonial Civil Lines quarter, Bani Park, and the Ajmer Road commercial strip.
- **Landmarks (world coords):** Jaipur Railway Station (-3345.6, 2908.0); Dravyavati Bird Park (-3030.8, 1507.3); St. Andrew's Church (-547.7, 1883.0); SSG Pareek PG College (-1191.3, 1969.2); Kanvar Kanan Park (-2487.9, 1902.1); Shri Mahaveer College (346.1, 3517.5 is a7's — skip).
- **Character:** a colonial-era planned quarter of white-washed bungalows under big trees, cut by the railway and the highway — three very different reads in one area.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w6-analysis.md)
`--stats a6`: identify (a) the railway land band (long footprints, low heights), (b) Civil Lines bungalow quarter (detached, medium footprints, gardens), (c) Ajmer Rd strip (commercial, taller), (d) Bani Park (residential pastel). Map each to worldRect bands for your rules.

### 2. CIVIL LINES — THE COLONIAL QUARTER (your signature work)
- Bungalows: `t:"weathered_white"`, f 1–2, `rf:2` on ≥ 50% (long-ridge gables), white walls `#f0ece2 #e6e0d2 #efe8da` + jitter, `rt:"gravel_flat"`.
- Gardens: `zn` park polys + mature tree canopy via `a6_trees.py` (broadleaf, scale 1.1–1.5, 60–150/chunk in the quarter) — the tree cover IS the look here.
- Boundary walls: low cr:1 plinths (hM 1.1, t plaster_cream) around larger plots via your script.

### 3. RAILWAY LANDS
- Long platform godowns (t industrial_brick, hM 5–7, uniform), station approach plaza.
- **Jaipur Junction hero GLB**: the iconic Indo-Saracenic pink station facade — `a6_station.glb` (<150k tris) placed at the real facade line (-3345.6, 2908.0) facing the forecourt; `suppress` radius 60 m around the facade (protect the rest of the station footprint with surgical worldRect rules instead of a blanket radius).

### 4. AJMER ROAD STRIP
`g:"shopfront_v2"` ground floors on nearRoad ≤ 12 m; `t:"commercial"/"office_glass"` mix; f 3–5; sign-band colors (deep green, maroon range); corner towers f+1.

### 5. BANI PARK + DENSE HOUSING
Pastel walls (pale pink, cream, mint range), f 2–3, `tk` 50%, street trees on lanes (kind 0, 40–80/chunk).

### 6. QA (→ fleet/reports/w6-report.md, with shots)
BEFORE/AFTER: the station facade from the forecourt `pos=-3345,2950&alt=20&t=17.5` (plus night shot `t=2`); a Civil Lines bungalow lane under trees; Ajmer Rd strip; Bani Park lane. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w6` pushed + PR opened (head `fleet/w6`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w6-analysis.md` + `w6-report.md` in branch.
