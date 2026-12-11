# PART 2 — REWORK ORDER: Eastern Hills & Agra Road Wilds (rework) (zone z05)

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
  `public/world/part2/z05/dossier.md` + `notes.md` + `fleet/reports/part2-z05-report.md`.
- Zone table: `fleet/part2/part2-zones.json` key `z05` (chunk list is LOCKED).
- Catalog: 6,039 objects incl. `handmade_z05` — preview at `/objectlab`.
- Pollinations key (use freely): `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
  models: `microsoft/mai-image-2.7-flash` (preferred), `black-forest-labs/flux.2-klein-4b` (fallback).
- USE SUBAGENTS. Scripts validate/convert but NEVER author placements. Every
  placement decision ends in an AI-authored `why`.
- Branch `part2/z05-rework`, PR titled `Part2 z05 REWORK: <name> — <N> placements`.
  Do NOT merge your own PR. Gates must exit 0 before the PR.

## 1. Why this zone is being reworked (V0.19 fleet review — exact findings)

- Score 6/10. The urban corridor (c17_7–c17_9, c18_3, c19_3, c19_4 — weighbridge
  dharamkanta, tyre shops, marble yards, gantries, basti fabric) is GENUINELY GOOD — keep it.
- The wilderness chunks are SCRIPT SCATTER: c19_5 has 26 placements, all rocks with one
  copy-pasted why; c18_5/c18_6/c18_7/c19_6/c19_7 reuse "exposed Aravalli quartzite boulder
  outcrop on [area]" 16×; the dossier admits "organic golden-angle distribution" — the exact
  anti-pattern the mandate bans. Amagarh reserve hills read as empty (26–90 objects per chunk
  vs 501–570 in z02's comparable sanctuary).
- Dossier thinnest of the batch (2,442 words / 21 chunks ≈ 116 per chunk vs 37K for z04).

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

1. REBUILD the 7 wilderness chunks (c18_4, c18_5, c18_6, c18_7, c19_5, c19_6, c19_7,
   partially c18_9, c19_8) to the z01/z02 standard: hand-authored dhok/kikar/neem stands with
   reasoned spacing (slope, water, shade), snag/deadwood groups, rock outcrop clusters with
   individual whys, shrine/trail vignettes, Amagarh Fort ruin edge craft. Target 300–550
   placements per wilderness chunk with 100% unique whys.
2. Rewrite ALL templated whys (86% share a repeated 5-word tail today).
3. Deepen the dossier to ~5,000+ words: per-chunk street/terrain character, real toponyms
   (Galta Gate, Jaisinghpura Khor, Parwat Colony, Surajpol, Ramgarh Mod, Amagarh), edge decisions.
4. Fix the semantic sloppiness (bougainvillea/date-palm described as "semi-arid shade tree").

## 4. Gates + PR

`python3 tools/part2/qa_zones.py --zone z05` exit 0; `npm run build` exit 0;
`python3 tools/objects/qa_objects.py --category handmade_z05` if you add recipes
(`python3 tools/objects/build_index.py` will be run by the orchestrator at merge —
do NOT hand-write index.json). Report to `fleet/reports/part2-z05-rework-report.md`.
Write 12+ QA captures (day/golden/night × hero chunks) to `research/qa/part2-z05/`
— in-engine HUD captures, not ObjectLab single-asset shots.

**Work patiently. Make Jaipur proud.**
