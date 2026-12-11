# PART 2 — REWORK ORDER: Johari, Bapu & Walled City South (rework) (zone z23)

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
  `public/world/part2/z23/dossier.md` + `notes.md` + `fleet/reports/part2-z23-report.md`.
- Zone table: `fleet/part2/part2-zones.json` key `z23` (chunk list is LOCKED).
- Catalog: 6,039 objects incl. `handmade_z23` — preview at `/objectlab`.
- Pollinations key (use freely): `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
  models: `microsoft/mai-image-2.7-flash` (preferred), `black-forest-labs/flux.2-klein-4b` (fallback).
- USE SUBAGENTS. Scripts validate/convert but NEVER author placements. Every
  placement decision ends in an AI-authored `why`.
- Branch `part2/z23-rework`, PR titled `Part2 z23 REWORK: <name> — <N> placements`.
  Do NOT merge your own PR. Gates must exit 0 before the PR.

## 1. Why this zone is being reworked (V0.19 fleet review — exact findings)

- Score 5/10. 141 distinct refs for 44,886 placements — the ref-diversity failure is
  SYSTEMIC, not justified bazaar reuse: `rooftop.*` = 22,107 placements (49.3%), the top 8
  refs are all mumty stair-box variants used as ENTIRE BUILDING BODIES.
- Albert Hall Museum — the zone's hero landmark — is a 6×3 grid of mumty boxes with facade
  stickers, NOT a setpiece. The dossier's dome claim was corrected by the orchestrator.
- Whys carry chunk-ID stamps ("c10_17 C-Scheme West Avenue solid 3-floor building…") — a
  script artifact, not reasoning.
- The gates (Sanganeri, New, Ghat, Ajmeri) ARE good setpieces; the MI Road spine and honest
  report are keepers.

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

1. REBUILD Albert Hall Museum as a true setpiece to the z21 City Palace standard: Indo-
   Saracenic arcade ring, corner chhatris, central dome drum + dome (author a real dome
   recipe if needed), museum forecourt with gardens, entry gates, juried signage. This is
   one of Jaipur's most photographed buildings — treat it that way.
2. DE-MUMTY the hero chunks: replace stair-box building bodies in Johari Bazaar /
   Chaura Rasta / Bapu Bazaar frontages with composed wall-facade buildings (z20/z21
   pattern), keeping bazaar rhythm.
3. Strip chunk-ID stamps from all whys; rewrite the templated massing whys with real
   street + plot reasoning (target ≥70% whys with real-street context).
4. Deepen street-level life: shopfront shutters, signage, awnings, thelas — Johari is a
   jewellery bazaar: display cases, polishes, jeweller signage (LMB-class detail).

## 4. Gates + PR

`python3 tools/part2/qa_zones.py --zone z23` exit 0; `npm run build` exit 0;
`python3 tools/objects/qa_objects.py --category handmade_z23` if you add recipes
(`python3 tools/objects/build_index.py` will be run by the orchestrator at merge —
do NOT hand-write index.json). Report to `fleet/reports/part2-z23-rework-report.md`.
Write 12+ QA captures (day/golden/night × hero chunks) to `research/qa/part2-z23/`
— in-engine HUD captures, not ObjectLab single-asset shots.

**Work patiently. Make Jaipur proud.**
