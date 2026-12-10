# WORK ORDER 8 — AREA a8: Man Sagar South, Brahmapuri East & Jhotwara East

## Who you are

You are W8, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w8` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a8** (25 chunks: i12–16 × j5–7 + i15–16 × j8–12), `scripts/pipeline/areas/a8_rules.json`, `areas/a8_*.py`, `public/world/heroes/a8.json` + `a8_*.glb`, `fleet/reports/w8-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w8-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a8`.

## YOUR AREA: a8 — Man Sagar South, Brahmapuri East & Jhotwara East

- **25 chunks**, **10,850 buildings** — the lake's southern shore + the dense east-side residential blocks.
- **Landmarks (world coords):** Astrological Museum (1717.3, -1156.9); Bangali Baba Temple (2694.3, -1576.1); Karbala Masjid (1939.7, -1578.1); Airev Public School (1358.6, -2582.3 is a2's — skip); lake south shore chunks (i14–15, j5–6).
- **Character:** Man Sagar's southern waterfront with the causeway approach (the lake road), lake-facing residential mid-rise, then working-class dense blocks east. The Jal Mahal view FROM THE SOUTH SHORE is one of the world's best shots — your lake-front rules serve it.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w8-analysis.md)
`--stats a8`: lakeshore chunk inventory (which chunks touch `wa` Man Sagar), height floors in the dense east (expect tall blocks at i15–16), road classes (the lake road = the causeway experience).

### 2. LAKEFRONT FABRIC (the money rules)
- Lake-facing rows (worldRect bands along the south shore, ~150 m deep): `t:"plaster_cream"/"pink_plain"` mix, f 3–4, `rc` terracotta, `g:"shopfront"` on the road side (nearRoad ≤ 12 m), NO tin sheds on the lake face.
- Shore palms + broadleaf via `a8_shore.py` (palms every ~60 m of shoreline, clusters at viewpoint gaps).

### 3. DENSE EAST BLOCKS (Jhotwara-east side)
- Anti-repetition rules for ~40 chunks of similar mid-rise: `t` rotation over 5 tiles (plaster_pastel / ochre_residential / plaster_cream / weathered_white / pink_plain), jitter ≥ 0.06, f 3–5, `rt:"gravel_flat"` 70% / `"tin_rusted"` 15% / `"pink_plaster"` 15%, `tk` 55%.
- Market streets (nearRoad ≤ 12 m, cl ≤ 5): `g:"shopfront_v2"` p 0.6.
- Temples/mosques (nm or r=4): `t:"red_sandstone"`, ch 1–2; Karbala Masjid courtyard wall (cr:1).

### 4. TRANSPORT/UTILITY EDGE
The NE tail (i16, j5–7): workshop band (t tin_shed / industrial_brick, f 1–2, tin_rusted) — honest grunge belt, NOT in lake view (verify from the lake view camera!).

### 5. QA (→ fleet/reports/w8-report.md, with shots)
BEFORE/AFTER: Jal Mahal from your south shore (THE shot) `pos=2000,-2100&alt=25&t=6.5` + golden `t=17.5`; the causeway road drive-through feel `pos=1900,-2200&alt=12&heading=180`; a dense-east market street; a workshop edge shot; night shot of the lake shore with lit windows `t=2&alt=30`. Gates: `tsc`, `node --check`, UV harness PASS.

## Deliverable

Branch `fleet/w8` pushed + PR opened (head `fleet/w8`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w8-analysis.md` + `w8-report.md` in branch.
