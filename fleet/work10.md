# WORK ORDER 10 — AREA a10: Southeast Dense Core

## Who you are

You are W10, one of 14 parallel agents upgrading **Jaipur Wednesday** — a GTA-6-class, real-data 1:1 Jaipur open world (Next.js 16 + TypeScript + Three.js 0.187, 400 streamed chunks, 106,253 real Overture buildings). Your owner has UNLIMITED time and AI power budgeted for QUALITY: work patiently for many hours, deploy up to 5 parallel subagents (self-contained briefs each), never stop at "good enough". Treat this as a full day of careful, verified work.

## The project

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday (private; V0.11.1)
- PAT (owner's token, authorized for this fleet; NEVER commit/log it): `<GITHUB_PAT>`
- Clone: `git clone https://x-access-token:<GITHUB_PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git`
- Read IN ORDER after cloning: `README.md` → `PLANV1.md` → `worklog.md` (top) → `FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` → `docs/SPEC-ENGINE.md` → `fleet/SHARED_RULES.md` (THE LAW).

## Non-negotiable rules

1. Branch `fleet/w10` only. Never push main. Never merge your PR.
2. Ownership (SHARED_RULES §2): ONLY chunks of area **a10** (21 chunks: i14–16 × j13–19), `scripts/pipeline/areas/a10_rules.json`, `areas/a10_*.py`, `public/world/heroes/a10.json` + `a10_*.glb`, `fleet/reports/w10-*.md`, `research/qa/areas/`.
3. Never edit `src/**`, `public/workers/**`, other areas' chunks, shared MDs.
4. No questions — decide, document, continue.
5. QA GATE before any push: `npx tsc --noEmit` && `node --check public/workers/chunkWorker.js` && `node scripts/qa/test_worker_uvs.js` (400/400 PASS) + before/after screenshots.
6. Reports to `fleet/reports/w10-*.md`. Proposed bugs: `BUG-XXXX (proposed)`.
7. Commit early/often, push WIP. 8. No emojis, English only.

## How to run

`npm install` → `npm run dev` (:3000). Lab URLs `?t=17.5&pr=0.5&rd=1200&pos=x,z&alt=35&heading=deg`. Headless GL ~0.2–1 fps: wait for `STREAM: n UP / 0 Q` + seconds. `python3 scripts/pipeline/07_area_overrides.py --stats a10`.

## YOUR AREA: a10 — Southeast Dense Core

- **21 chunks**, **13,607 buildings** — the DENSEST area per chunk in the world (650+/chunk): modern Malviya-side apartment blocks, markets, schools.
- **Landmarks (world coords):** Shri Kali Mata Mandir (1621.1, 2471.6); Behlol Khan Masjid (2286.2, 2023.7); Gulzar Masjid (2530.7, 1870.8); Anandpuri Park (1917.8, 3721.3); Rekha Public School (3131.3, 2876.7 is a9's — skip).
- **Character:** 1980s–2020s middle-class Jaipur — 4–8 storey apartment slabs with shops below, water tanks and solar heaters on roofs, market streets, small temples between blocks. This area is THE repetition-risk test bed: with 13.6k similar buildings, only ruthless variety rules save it.

## MISSION (in order)

### 1. ANALYZE (→ fleet/reports/w10-analysis.md)
`--stats a10`: height/floors distribution (map the f 4–8 slab clusters vs f 2–3 older pockets); effective tile histogram (expect plaster monoculture — your job to break it); road classes + market streets inventory.

### 2. THE ANTI-REPETITION RULE SET (a10_rules.json — your main deliverable, the hardest in the fleet)
- **Tile rotation with position-noise**: rules cycling `t` over `office_glass / commercial / plaster_pastel / plaster_cream / weathered_white / ochre_residential / pink_plain_v2`, gated by `p` values tuned per block so the same tile never dominates a street. Two adjacent buildings must differ in tile OR wall color OR height profile — verify by sampling 10 streets in your report.
- **Palette**: modern Jaipur pastels (pale yellow, mint, sky, cream, terracotta bands at balcony lines) + jitter ≥ 0.06; balconied slabs get `t:"commercial"` upper + `g:"shopfront_v2"` ground.
- **Heights**: f 4–8 for slabs (hM 14–26), pockets of f 2–3 near a3/a7 borders (worldRect bands); NO >8 floors (skyline stays honest).
- **Roofs**: `rt:"gravel_flat"` 65% / `"pink_plaster"` 20% / `"tin_rusted"` 15%; `tk` tanks on ≥ 60% of slab roofs (the signature Indian rooftop read).

### 3. MARKET STREETS (the living layer)
nearRoad ≤ 12 m on class ≤ 6 streets: `g:"shopfront"/"shopfront_v2"` p 0.75; sign-band `c` colors per block identity (bazaar blocks warm, institutional blocks cool); corner buildings f+1.

### 4. SACRED ANCHORS
Kali Mata Mandir + both masjids: `t:"red_sandstone"` / white bands, `ch:1–3`, courtyard walls (cr:1, hM 2.5), clean 15 m radius of clutter — these break the apartment monotony and orient the district.

### 5. QA (→ fleet/reports/w10-report.md, with shots)
BEFORE/AFTER: a market street at golden hour (variety proof shot) `pos=2200,2200&alt=15&t=17.5`; an apartment slab cluster from rooftop altitude `alt=60&t=10`; Kali Mata courtyard; a night market shot (shopfront glow) `t=2&alt=15`; the "ten-street variety audit" — 10 street-level shots in a 3×3 grid across the area, count tile/color repeats. Gates: `tsc`, `node --check`, UV harness PASS.

## Quality bar

From a rooftop at 10:00 the district must read as a real middle-class Indian neighborhood: pastel slab variety, tank-strewn roofs, glass corner towers, market glow at street level, temple spires as landmarks. If any single screenshot shows 5+ identical facades in a row — keep working.

## Deliverable

Branch `fleet/w10` pushed + PR opened (head `fleet/w10`, base `main`) via the API (SHARED_RULES §7). Body: summary + QA evidence + files + risks. Reports `fleet/reports/w10-analysis.md` + `w10-report.md` in branch.
