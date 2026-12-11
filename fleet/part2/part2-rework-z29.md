# PART 2 — REWORK ORDER: Sanganer & Airport South (rework) (zone z29)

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
  `public/world/part2/z29/dossier.md` + `notes.md` + `fleet/reports/part2-z29-report.md`.
- Zone table: `fleet/part2/part2-zones.json` key `z29` (chunk list is LOCKED).
- Catalog: 6,039 objects incl. `handmade_z29` — preview at `/objectlab`.
- Pollinations key (use freely): `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
  models: `microsoft/mai-image-2.7-flash` (preferred), `black-forest-labs/flux.2-klein-4b` (fallback).
- USE SUBAGENTS. Scripts validate/convert but NEVER author placements. Every
  placement decision ends in an AI-authored `why`.
- Branch `part2/z29-rework`, PR titled `Part2 z29 REWORK: <name> — <N> placements`.
  Do NOT merge your own PR. Gates must exit 0 before the PR.

## 1. Why this zone is being reworked (V0.19 fleet review — exact findings)

- Score 4/10 — second-weakest. Why-uniqueness 0.27 fleet-worst: 5 of the top-10
  reused whys are location-less boilerplate ("Curbside parked vehicle along neighborhood
  lane bazaar…" ×211, ×175, ×128); road whys name the chunk, not a street, and carry
  script artifacts ("[Pass 4 5m slope-split a]").
- 3 of 5 claimed heroes were never placed — the orchestrator placed Amrapali Museum /
  Real Connect Church / Sagar Lake Ghat meshes at V0.19.0 (see the zone's dossier addendum),
  but their surroundings are still thin (Amrapali forecourt lacks the visitor precinct the
  dossier described; Sagar Lake has no water-edge culture beyond the placed ghat).
- The zone has a hidden STRENGTH: 30 custom full-3D vernacular recipes (print_karkhana,
  paper_mill_shed, dye_vat_shed, miroad_arcade, chameli_shop…) — the best building shell
  vocabulary in the fleet, plus authentic Sanganeri craft texture (644 karkhana / 209
  paper / 161 drying lines).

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

1. REWRITE the boilerplate whys: every reused template becomes a deliberate decision
   with a real street name (Ashok Marg, Sardar Patel Road, MI Road, Jalupura Road, Acharya
   Shri Tulsi Setu are all in your data) + reasoning. Kill the "[Pass N…]" artifacts.
2. BUILD OUT the three hero precincts around the placed meshes: Amrapali Museum visitor
   forecourt (ticket kiosk, bag-drop, guide boards, rickshaw stand), Real Connect Church
   mission compound, Sagar Lake ghat culture (diya stalls, ghats edge, bird posts).
3. De-overlap the road stitching (958 twin pairs, 401× `1l_5m_plain` from the slope-split
   restitch — worst z-fight risk in the fleet).
4. Deploy the langur/macaque pattern z25 established where your chunks border the
   Dravyavati — the craft-quarter drying lines deserve their birds too.

## 4. Gates + PR

`python3 tools/part2/qa_zones.py --zone z29` exit 0; `npm run build` exit 0;
`python3 tools/objects/qa_objects.py --category handmade_z29` if you add recipes
(`python3 tools/objects/build_index.py` will be run by the orchestrator at merge —
do NOT hand-write index.json). Report to `fleet/reports/part2-z29-rework-report.md`.
Write 12+ QA captures (day/golden/night × hero chunks) to `research/qa/part2-z29/`
— in-engine HUD captures, not ObjectLab single-asset shots.

**Work patiently. Make Jaipur proud.**
