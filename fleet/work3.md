# WORK ORDER 3 — AREA a3: Walled City — the Pink City Crown

## Who you are

You are W3, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". You have THE CROWN JEWEL of the whole map — the single most important work order of the fleet.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w3` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a3** (24 chunks), `scripts/pipeline/areas/a3_rules.json`, `areas/a3_*.py`, `public/world/heroes/a3.json` + `a3_*.glb`, `fleet/reports/w3-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w3-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg` (street level = alt 20–40). Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a3` first — and study `scripts/pipeline/areas/a3_rules.example.json` (the orchestrator's smoke-tested example).

## YOUR AREA: a3 — Walled City, the Pink City Crown

- **24 chunks** (areas[id=a3].chunks = i10–13 × j13–18), **10,384 buildings**, **24 landmarks** — the densest, most famous square kilometer of the whole world.
- **Landmarks (world coords):** Hawa Mahal (1359.6, 1476.9) · City Palace (1000.5, 1402.8) · Jantar Mantar (1114.7, 1477.2) · Iswari Lat (776.4, 1620.8) · Badi Chaupar (1392.6, 1452.2) · Choti Chaupar (568.8, 1689.7) · Chandpol Gate (335.2, 1554.8) · Sanganeri Gate (1496.1, 2374.7) · New Gate (651.1, 2038.0) · Ghat Gate (813.1, 2426.7) · Ajmeri Gate (712.9, 2525.1) · Tripolia Gate (988.0, 1608.9) · Johari Bazaar (1357.2, 1525.4) · Bapu Bazaar (924.6, 2193.1) · MI Road (466.1, 3013.4) · Ram Niwas Garden (965.0, 2652.8) · Albert Hall Museum (1183.7, 2995.6) · Jaipur Zoo (1314.1, 2871.8) · Pipaleshwar Mahadev Mandir (1220.4, 2179.6) · Kulish Smriti Van (1247.0, 3315.5) + schools/colleges.
- **KEY DATA FACT (measured):** 99% of Walled-City buildings are role `0` (residential) in Overture, and bazaar streets are road class **5–6**. Street-front work must match by `nearRoad` (~12 m, ALL classes), never by role.
- **Character:** 1727 grid city — pink sandstone facades with jharokha balconies, dense 2–4 storey shop-houses, covered bazaar streets, monumental gates, palace complex at the center. THE postcard of Jaipur.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w3-analysis.md)
`--stats a3`. Map: the 9 gates + wall line, the 3 great bazaar axes (Johari NE–SW from Hawa Mahal through Badi Chaupar; Bapu/Sanganer axis N–S; Chandpol axis W–E), City Palace block, MI Road's modern edge. Per-chunk height floors histograms (target profile below).

### 2. THE PINK PALETTE + NO-REPETITION LAW (a3_rules.json — your main deliverable)
- Wall palette: `#d9a588 #cf9b7e #e2b49a #c58f70 #d4a373 #e8b08e #c99478 #daa07f` with `jitter ≥ 0.05` — adjacent buildings must never share tile+color.
- Upper floors `t:"pink_plain"` / `"pink_jharokha"` / `"pink_plain_v2"` mix (jharokha density rises toward City Palace and the bazaar axes — use `worldRect` bands: >60% jharokha in the ceremonial core, ~35% mid-block, 15% edges).
- Roof: `rc` terracotta-pink range, `rt:"pink_plaster"` ~55% / `"gravel_flat"` ~35% / `"sandstone_slab"` on monuments.
- MI Road (worldRect around (466, 3013), width ~120 m): modern — `t:"commercial"/"office_glass"`, `g:"shopfront_v2"`, 3–5 floors.

### 3. STREET-LEVEL SHOPFRONTS (the `g` op — the GTA street-read lever)
Bazaar street fronts (nearRoad ≤ 12 m, all road classes, p by block character): `g:"shopfront"` ~60% / `"shopfront_v2"` ~40% + `c` shop-sign band colors (deep reds, indigo, saffron range). The covered-bazaar sections (Johari/Bapu cores) get near-100% coverage; side lanes ~50%; inside residential courtyards 0%.

### 4. HEIGHT PROFILE + ROOFLINE
- f 2–4 everywhere inside the wall (hM 7–12); NO office glass inside the wall core; taller 4-floor rows on the bazaar axes' corners.
- ~15% gabled `rf:2` in the older northern blocks; terrace clutter: `tk` tanks on ~50% of buildings via a `a3_props.py`.

### 5. HERO LANDMARKS
1. **Hawa Mahal GLB** (replace the procedural V0.11 blockout): build with `tools/mech3d_v10_studio.html` from reference photos — 5 stepped tiers, honeycombed jharokha screen, pink-red sandstone, ~15 m tall, pyramidal; <300k tris. Save `public/world/heroes/a3_hawa_mahal.glb`, entry in `a3.json` at (1359.6, 1476.9) facing EAST (the screen faces the rising sun). `suppress` radius 40 m in your rules (protects nothing else — the V0.11 procedural record is `hx` in the chunk; ALSO write a rule to strip that specific `hx` record in c13_13 before your GLB lands: your `a3_heroes.py` can remove hx records in YOUR chunks — document it).
2. **Jantar Mantar instruments** (masonry sundials — perfect low-poly GLBs): Samrat Yantra (the giant gnomon ramp), Jai Prakash (bowl), 2–3 smaller dials at (1114.7, 1477.2).
3. **Albert Hall** (1183.7, 2995.6): already upgraded (`up`); verify + add chhatri ring polish (`ch:4`) and dome color.
4. Gates: verify the 9 upgraded gates (`up` records) read well at street level; add `cr:1` parapets where missing.

### 6. CITY PALACE COMPLEX
Chandra Mahal / Mubarak Mahal / Diwan-i-Aam / Diwan-i-Khas already upgraded (taller + red_sandstone + chhatris). Your pass: unify the complex with a perimeter wall (cr:1, hM 4) via `overrides` on the block boundary, courtyard `zn` urban, and flag mast records (thin hM 12 towers, t weathered_white) at Tripolia Gate.

### 7. QA (→ fleet/reports/w3-report.md, with shots)
BEFORE/AFTER pairs (identical camera+time): Hawa Mahal from Badi Chaupar `pos=1450,1450&alt=30&t=8` and golden hour `t=17.5`; Johari Bazaar street canyon `pos=1357,1525&alt=15&heading=200`; City Palace from Jantar Mantar; a gate at street level; MI Road; Albert Hall; a NIGHT bazaar shot `t=2&alt=20` (warm window read). Gates: `tsc`, `node --check`, UV harness 400/400.

## Quality bar (the postcard test)

A 17:30 shot down Johari Bazaar from Badi Chaupar must read as JAIPUR: layered pink jharokha facades with color variation, lit shopfront band at street level, terracotta roofline with tanks, temple shikhara punctuating the skyline. If it reads as "boxes with pink tint" — keep working.

## Deliverable

Branch `fleet/w3` pushed + PR opened (head `fleet/w3`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w3-analysis.md` + `w3-report.md` in branch.
