# PART 2 — REWORK ORDER: Science Park & Railway North Yards (rework) (zone z18)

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
  `public/world/part2/z18/dossier.md` + `notes.md` + `fleet/reports/part2-z18-report.md`.
- Zone table: `fleet/part2/part2-zones.json` key `z18` (chunk list is LOCKED).
- Catalog: 6,039 objects incl. `handmade_z18` — preview at `/objectlab`.
- Pollinations key (use freely): `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
  models: `microsoft/mai-image-2.7-flash` (preferred), `black-forest-labs/flux.2-klein-4b` (fallback).
- USE SUBAGENTS. Scripts validate/convert but NEVER author placements. Every
  placement decision ends in an AI-authored `why`.
- Branch `part2/z18-rework`, PR titled `Part2 z18 REWORK: <name> — <N> placements`.
  Do NOT merge your own PR. Gates must exit 0 before the PR.

## 1. Why this zone is being reworked (V0.19 fleet review — exact findings)

- Score 3/10 — the weakest zone in the fleet. 34% of all placements are ONE generic
  road deck (`roads.seg.2l_7m_10m_no_kerb`, 5,835×). The "rail sidings" are gravel-shoulder
  decks with ZERO rail-specific objects (no rails, OHE portals, signals — the report CLAIMED
  them; the orchestrator has corrected the docs, but the geometry is still missing).
- Buildings are not buildings: ~5,900 "buildings" are rooftop objects placed at ground level
  (mumty boxes, tin sheds, meter rooms). Only 95 distinct refs; 455 `samples.*` placeholder
  objects; 5,417 whys are two verbatim templates; zero signage family.
- The ONE genuine strength: Regional Science Centre setpiece (Taramandal rotunda + portico +
  fountain + baradari) and Dravyavati Bird Park are properly composed — keep and extend these.
- notes.md research is excellent (Tata Projects Dravyavati rejuvenation, Amanishah
  Waterworks, Pumphouse Café are all real) — the agent knew what the zone should be.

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

1. REBUILD the built fabric to the z17/z19 wall-facade standard: real 3-4 wall buildings
   with doors/windows/roofs composed from the catalog (walls_gates + chajjas + jharokhas +
   parapets), replacing the mumty-box pseudo-buildings plot by plot. The existing
   `handmade_z18` has NO recipes — author what you need (budgeted via qa_objects).
2. BUILD the rail yard the research describes: OHE portal masts along the sidings (author a
   `power_infra.pole.railway.ohe_portal` recipe if the catalog lacks one), track beds with
   rail/ sleeper modules, colour-light signals, yard floodlight masts, crew cabins, freight
   warehouse sheds with loading docks. This is a RAILWAY zone — it must read as one.
3. Add the signage/awning/thela street-life pass (the zone currently has zero signage).
4. Rewrite the dossier (currently 769 words / 15 chunks — impossible depth); fix "gali xyz"
   placeholders and the RIcco/Jothwara/Ambabadi typos; 12 in-engine captures.

## 4. Gates + PR

`python3 tools/part2/qa_zones.py --zone z18` exit 0; `npm run build` exit 0;
`python3 tools/objects/qa_objects.py --category handmade_z18` if you add recipes
(`python3 tools/objects/build_index.py` will be run by the orchestrator at merge —
do NOT hand-write index.json). Report to `fleet/reports/part2-z18-rework-report.md`.
Write 12+ QA captures (day/golden/night × hero chunks) to `research/qa/part2-z18/`
— in-engine HUD captures, not ObjectLab single-asset shots.

**Work patiently. Make Jaipur proud.**
