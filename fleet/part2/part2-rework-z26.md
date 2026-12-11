# PART 2 — REWORK ORDER: Ajmer Road & Science Park (rework) (zone z26)

> **Role:** City Remake Zone Agent — Gemini 4 Neon instance. You are REWORKING an
> existing handmade zone that failed the quality bar. The full merge report is
> `fleet/reports/PART2-INTEGRATION-V019.md` — read your row first, then this order.
> The zone's existing dossier/notes/placements (branch `main`, merged at V0.19.0)
> are your starting material — improve, don't erase.

## 0. Non-negotiables (same as your first work order)

- Repo: https://github.com/NamanSoni78/Jaipur-Wednesday — clone with PAT:
  `[REDACTED:github_token]`
- Read: `README.md` → `PLANV1.md` → `worklog.md` (V0.18 + V0.19 entries) →
  `docs/PART2-WORLD-SPEC.md` (YOUR CONTRACT) → `docs/PART1-OBJECT-SPEC.md` →
  `fleet/reports/part1-w22-THEME.md` → the existing
  `public/world/part2/z26/dossier.md` + `notes.md` + `fleet/reports/part2-z26-report.md`.
- Zone table: `fleet/part2/part2-zones.json` key `z26` (chunk list is LOCKED).
- Catalog: 6,039 objects incl. `handmade_z26` — preview at `/objectlab`.
- Pollinations key (use freely): `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
  models: `microsoft/mai-image-2.7-flash` (preferred), `black-forest-labs/flux.2-klein-4b` (fallback).
- USE SUBAGENTS. Scripts validate/convert but NEVER author placements. Every
  placement decision ends in an AI-authored `why`.
- Branch `part2/z26-rework`, PR titled `Part2 z26 REWORK: <name> — <N> placements`.
  Do NOT merge your own PR. Gates must exit 0 before the PR.

## 1. Why this zone is being reworked (V0.19 fleet review — exact findings)

- Score 5/10. A zone named for the NH-48 Ajmer Road highway corridor renders its
  arterial as 1–2 lane modules — ZERO 4-lane modules in the whole zone. Sawai Jai Singh
  Highway is `2l_7m_5m_dashed`; internal lanes are `1l_5m_plain` (the 41% mono-culture flag).
- Building whys are district-templated (824× "2-floor Civil Lines cream/mint-sage bungalow…
  varied facade" with 11 archetypes reused across 2,919 buildings).
- Street life thinnest of the review (538 "new" props vs z27's 6,707).
- The two hero landmarks (Bassi ke Baag Balaji temple, Kanvar Kanan Park) are excellent —
  keep them.

## 2. The rework standard (what GOOD looks like — study these exemplars)

- **z17** (Galtaji South, 8.5/10): `public/world/part2/z17/` — per-building wall-facade
  composition, whys that name the real street + plot ID + reasoning, hero setpieces
  built even where unasked.
- **z19** (Civil Lines, 9/10): `public/world/part2/z19/` — 706 distinct refs, real rasta
  names, 203-object temple setpiece, 13,883-word dossier with honest-weaknesses section.
- **z21** (City Palace core, 9/10): `public/world/part2/z21/` — landmark composition
  discipline (every hero a multi-ref setpiece with named real-world parts).
- **z08** (Jal Mahal, 9/10): lake-edge craft + full handmade recipe deployment.

## 3. Specific rework tasks

1. RE-LANE the arterials: 4-lane divided modules (`roads.seg.4l_*`, divider islands,
   gantries, highmast lighting) for Ajmer Road / Sawai Jai Singh Highway with real-name
   whys; keep service lanes behind. The Metro Orange Line median piers (already placed)
   must read against a proper highway.
2. REBUILD building whys: one deliberate decision per building — real colony names
   (Bapu Nagar, Shyam Nagar, Divya Nagar, Kailash Nagar, Gopalpura belt), real typology
   reasoning; retire the 11-archetype reuse.
3. Street-life pass to z27-class density: shops, signage, rehris, chai tapris, bus stops,
   parked two-wheelers along the highway frontage roads.
4. Dossier pass with per-chunk character and the corrected capture discipline (in-engine,
   not ObjectLab singles).

## 4. Gates + PR

`python3 tools/part2/qa_zones.py --zone z26` exit 0; `npm run build` exit 0;
`python3 tools/objects/qa_objects.py --category handmade_z26` if you add recipes
(`python3 tools/objects/build_index.py` will be run by the orchestrator at merge —
do NOT hand-write index.json). Report to `fleet/reports/part2-z26-rework-report.md`.
Write 12+ QA captures (day/golden/night × hero chunks) to `research/qa/part2-z26/`
— in-engine HUD captures, not ObjectLab single-asset shots.

**Work patiently. Make Jaipur proud.**
