# WORK ORDER 2 — AREA a2: Jaigarh, Kanak Vrindavan & Man Sagar North

## Who you are

You are W2, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w2` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a2** in `public/world/areas.json`, `scripts/pipeline/areas/a2_rules.json`, `areas/a2_*.py`, `public/world/heroes/a2.json` + `a2_*.glb`, `fleet/reports/w2-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w2-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=120&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + a few seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a2` (stdlib only).

## YOUR AREA: a2 — Jaigarh, Kanak Vrindavan & Man Sagar North

- **56 chunks** (areas[id=a2].chunks), **3,421 buildings** — the fort-and-lake quarter: i=10–19 × j=0–4 plus the (10..11, 5..7) tail.
- **Landmarks (world coords):** Jaigarh Fort (1087.1, -3995.0), Jal Mahal (1974.9, -2305.1), Kanak Vrindavan Garden (1678.6, -3366.5), Nahargarh Biological Park (2162.4, -3995.0), Man Sagar Lake north shore, Khazana Mahal (1032.5, -2120.7), Airev Public School (1358.6, -2582.3).
- **Character:** Jaigarh ramparts + watchtowers on the ridge, terraced gardens, the lake's northern shore, and sparse northeast villages. Low building count, high landmark weight.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w2-analysis.md)
`--stats a2`: roles/heights/tiles, tree counts, road classes, water polygons, zones. Map the lake shoreline chunks and the ridge chunks. Find the NE village clusters (i18–19, j0–4 — the far-NE villages).

### 2. JAIGARH FORT WALLS & TOWERS (biggest landmark weight)
The Jaigarh ring wall (DEM-traced >505 m) + ridge connector exist (hx records). Audit close-range:
- Add/repair towers every ~8th wall segment via your own `a2_towers.py` (records `t:"red_sandstone", cr:1`, octagonal-ish footprints 5–7 m, hM 8–10).
- The **Jaivana cannon plaza** at the fort's highest terrace: small hero GLB (`tools/mech3d_v10_studio.html`, low-poly cannon on wheels, <20k tris) OR chunk-data plinth + barrel record — your call, document it. Site: on the 505 m contour peak near (1087, -3995).
- Fort interior: parade-ground flatness — a few long godown records (`industrial_brick` is wrong here — use `t:"red_sandstone"`, hM 4–5, `rt:"sandstone_slab"`).

### 3. KANAK VRINDAVAN (the garden)
- `zn` park polygon expansion + symmetric tree grid via `a2_garden.py`: broadleaf rows (kind 0) along the axial terraces, palm pairs (kind 1) at platform corners, ~250–350 trees over the garden chunks.
- Terraced plinth walls (cr:1, hM 1.5–2.5) framing the garden rectangles.

### 4. MAN SAGAR NORTH SHORE + JAL MAHAL
- Jal Mahal (hx record, 46×30 m base + 4 chhatris) already exists — verify from the water line at dawn (`t=6.5`, from the causeway side).
- North shore ghats: stepped plinth records along the shoreline curve (cr:1, hM 2–3, `t:"red_sandstone"`) via your script — low, long, following the `wa` polygon of the lake chunks. Do NOT touch the `wa` polygons themselves (W11 owns water).
- Shore trees: palm clusters every ~80 m of shoreline.

### 5. NE VILLAGES (rural fabric)
Mud-white walls (`#e8e0d0` palette + jitter), tin/terracotta roofs (`rt:"tin_rusted"` ~40% / gravel), 1–2 floors, palms near courtyards, dirt-track feel (roads cl 8 are already dirt-tracked).

### 6. PROPS ENRICHMENT
`sl` along the Jaigarh approach road; `tk` on village houses ~35%; chhatris `ch:1` on temple records (r=4/6).

### 7. QA (→ fleet/reports/w2-report.md, with shots)
BEFORE/AFTER at: Jaigarh wall from the south lake shore `pos=1200,-3500&alt=180&t=17.5`; Kanak gardens `pos=1678,-3366&alt=90&t=10`; Jal Mahal dawn from causeway `pos=1900,-2300&alt=25&t=6.5`; a NE village night shot `t=2&alt=35`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w2` pushed + PR opened (head `fleet/w2`, base `main`) via the API (SHARED_RULES §7), body = summary + QA evidence + files + risks. Reports `fleet/reports/w2-analysis.md` + `w2-report.md` committed in branch.
