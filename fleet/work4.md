# WORK ORDER 4 — AREA a4: Brahmapuri, Gaitor & North-Central

## Who you are

You are W4, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w4` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a4** (25 chunks: i10–14 × j8–12), `scripts/pipeline/areas/a4_rules.json`, `areas/a4_*.py`, `public/world/heroes/a4.json` + `a4_*.glb`, `fleet/reports/w4-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w4-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a4`.

## YOUR AREA: a4 — Brahmapuri, Gaitor & North-Central

- **25 chunks** (areas[id=a4].chunks), **10,706 buildings** — the transitional quarter between the ridge (a1) and the old city (a3): old mohallas, temple town, and post-1950s infill.
- **Landmarks (world coords):** Gaitor Ki Chhatriyan (398.7, -431.2) — the royal cremation chhatri garden; Govind Dev Ji Temple (917.9, 1061.9); Pondrik Park (817.4, 407.3); Subhash Chowk Circle (1617.5, 750.4); Gemstone Ganesh Museum (1344.4, 899.6); Pratap Celebrity Wax Museum (1683.4, -699.8); Ishwar Singh Ji Chatri (721.8, 1171.3); schools (Royal Oxford 2094.4/155.1, Vashisht 1716.2/-125.2).
- **Character:** north of the wall the pink fades to cream/ochre; temple spires, marble chhatris, 1960s–80s concrete apartment blocks, rooftop temple corners.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w4-analysis.md)
`--stats a4`: roles/heights/tiles per chunk; locate the temple dense zones and the concrete-block zones; road classes (the Agra Rd / Jaipur–Delhi highway corridor passes N–S here).

### 2. FABRIC VARIETY (a4_rules.json — main deliverable)
- **Brahmapuri / old mohallas** (west half, near Gaitor): cream walls `#e8dcc4 #ddd2b8 #e6cfa8` + jitter, `t:"plaster_cream"/"ochre_residential"`, f 2–3, `rf:2` on 25%, terracotta `rc`.
- **Concrete infill** (east half + Subhash Chowk ring): `t:"plaster_pastel"/"commercial"`, f 3–5, pastel walls (pale blue, mint, cream range), `rt:"gravel_flat"`, `tk` tanks on 60%.
- **Highway corridor** (primary roads, nearRoad ≤ 15 m, cl 1–2): `g:"shopfront_v2"` ground floors, taller corner buildings (f 4–5), `office_glass` occasional.
- Temples (nm match "mandir|temple|mahadev|ganesh|dev ji" OR r=4): `t:"red_sandstone"`, `ch:1–2`.

### 3. HERO LANDMARKS
1. **Gaitor Ki Chhatriyan** GLB hero: marble chhatris on a terraced platform in the gorge — build the platform (chunk-data: plinth records, cr:1, hM 1–2, t weathered_white) + 4–6 marble chhatri GLBs (`a4_gaitor_*.glb`, white marble, dome + columns, ~5–8k tris each) placed in `a4.json` around (398.7, -431.2). `suppress` radius ~35 m first.
2. **Govind Dev Ji temple** (917.9, 1061.9): red sandstone + white shikhara hero — data upgrade (t red_sandstone, ch 4, hSet ~1400) + a shikhara tower record (t weathered_white, hM 10, hSet per tower) OR a small GLB. Verify from the temple forecourt at `t=8`.
3. Subhash Chowk: circular garden treatment (zn park + palm ring via `a4_circle.py`).

### 4. PROPS ENRICHMENT (`a4_props.py`)
Streetlights along the highway corridor + Subhash Chowk ring; trees: neem-ish broadleaf rows on mohalla lanes, palm pairs at temple gates; tanks per §2. 

### 5. QA (→ fleet/reports/w4-report.md, with shots)
BEFORE/AFTER: Gaitor from the ridge road `pos=350,-350&alt=60&t=17.5`; Govind Dev Ji forecourt `pos=917,1062&alt=20&t=8`; a mohalla lane (cream quarter) street shot; the highway corridor at golden hour `t=17.5&alt=25`; one night temple shot `t=2`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w4` pushed + PR opened (head `fleet/w4`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w4-analysis.md` + `w4-report.md` in branch.
