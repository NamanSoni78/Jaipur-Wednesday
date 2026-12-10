# WORK ORDER 9 — AREA a9: Galtaji & the Eastern Edge

## Who you are

You are W9, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w9` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a9** (45 chunks: i17–19 × j5–19), `scripts/pipeline/areas/a9_rules.json`, `areas/a9_*.py`, `public/world/heroes/a9.json` + `a9_*.glb`, `fleet/reports/w9-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w9-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a9`.

## YOUR AREA: a9 — Galtaji & the Eastern Edge

- **45 chunks** (i17–19 × j5–19 — the entire eastern border strip), **13,189 buildings**.
- **Landmarks (world coords):** Galtaji Temple (3804.9, 1380.4) — the "Monkey Temple" complex of pink pavilions in a gorge; Shri Shwet Siddhi Vinayak Mandir (2850.7, 1380.4); Pashupati Ashutosh Mahadev Mandir (3483.6, 3703.0); Hera English School (3208.4, 1443.6); Milieu Field High School (3478.6, 1263.4); Rekha Public School (3131.3, 2876.7); Kohinoor Park (2800.7, 3478.4 is a10's — skip).
- **Character:** the far east of the world — Galtaji's sacred gorge is your crown piece, then villages thinning into farmland as you approach the eastern map border. The "edge of the world" zone: quieter, more rural, dramatic light on the gorge walls at golden hour.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w9-analysis.md)
`--stats a9`: village clusters vs sprawl vs open land (chunks with <20 buildings = rural); height profile; road classes (the Agra road runs N–S here); tree coverage. Identify the rural chunks that should NOT get urban rules.

### 2. GALTAJI TEMPLE COMPLEX (your hero work)
The real Galta-ji: a sequence of pink sandstone pavilions, kunds (water tanks) and chhatris stepping down a rocky gorge, 18th century.
- Build the pavilion cluster as 2–3 GLB heroes (`tools/mech3d_v10_studio.html`, pink-red sandstone, chhatri-detailed, each <100k tris) around (3804.9, 1380.4), OR chunk-data heroes (t red_sandstone, ch, cr) if GLB authoring is too slow — your call, document it; GLB preferred for the two main pavilions.
- `suppress` radius ~45 m around the complex core first.
- Approach path: the temple road from the west — clean clutter (your `a9_props.py`), pilgrim-market stalls along the last 200 m (`g:"shopfront"` on nearRoad rows, p 0.5), monkey-trope palm + neem trees around the kunds.

### 3. VILLAGES (rural fabric — the honest Jaipur outskirts)
- Mud-white walls `#e8e0d0 #ddd3bc #e5dccb` + heavy jitter, f 1–2, `rf:2` ~35%, `rt:"tin_rusted"` 30% / gravel 60% / `"sandstone_slab"` 10%.
- Courtyard palms (kind 1 groups), neem rows on lanes; keep density LOW (don't urbanize the villages).

### 4. EASTERN SPRAWL REGULARIZATION
Between villages and the border: height sanity (f 1–3 max, hM 4–10), palette coherent with the rural side; schools get `t:"commercial"` f 2–3 + compound walls + gate plinths (cr:1).

### 5. BORDER FADE (the edge of the world)
Last chunks (i19 band): thin the fabric (suppress 20% of smallest buildings via rule p), let scrub/farmland zones take over — the world should fade, not cliff. Do NOT touch `zn` semantics beyond your chunks; scrub = tree kind 2 scatter.

### 6. QA (→ fleet/reports/w9-report.md, with shots)
BEFORE/AFTER: Galtaji gorge at golden hour (the signature shot — light on pink pavilions) `pos=3700,1380&alt=60&t=17.5&heading=270`; the kund courtyard `t=10&alt=25`; a village lane midday `t=12&alt=15`; the border fade from altitude `pos=3700,1500&alt=300&t=10`; a night village shot (sparse warm windows) `t=2&alt=30`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w9` pushed + PR opened (head `fleet/w9`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w9-analysis.md` + `w9-report.md` in branch.
