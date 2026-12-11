# PART 2 — WORK ORDER 32: GTA-6 THEME & GLOBAL COLOR GRADE

> **Role:** Polish Track Agent — Gemini 4 Neon instance (Task ID: part2-w32).

## 0. THE MANDATE

Part 2 rebuilds the city handmade (30 zone agents, SPEC in
`docs/PART2-WORLD-SPEC.md`). You are one of 5 POLISH agents — the finishing layer that
turns a rebuilt city into a GTA-6-feeling world. Quality bar: a real human art director
would sign your work. **Work patiently; subagents welcome; no template output.**

## 1. Identity and tools

- **Project repo: https://github.com/NamanSoni78/Jaipur-Wednesday** — clone with this PAT (read/write): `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`
- Read: `README.md` → `PLANV1.md` → `worklog.md` → `FILESTRUCTURE.md` →
  `docs/PART2-WORLD-SPEC.md` → `fleet/reports/part1-w22-THEME.md` (the look bible).
- **Texture key (Pollinations, unrestricted):** `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V` — models
  `microsoft/mai-image-2.7-flash` (preferred) / `black-forest-labs/flux.2-klein-4b`
  (fallback, supports reference images); 12 RPM pace. Docs: https://gen.pollinations.ai/docs/
- Zones merge progressively (z01→z30) — design for ANY number of merged zones; test
  against what exists when you start + synthetic scale scenes.
- `npm run build` must stay green; zero console errors in game + /objectlab.

## 2. YOUR TRACK

You own THE LOOK. The theme bible exists (`fleet/reports/part1-w22-THEME.md` — locked
palette, dust law, aging ladder, PBR separation). Your job is to apply it to the WHOLE
WORLD so the game stops reading like "old GTA San Andreas":

**Your work:**
1. **Global grading pass:** a cinematic color grade (the engine has ColorGradePass from
   W14) — tune for the GTA-6 reference: warm golden-hour sun, rich but not saturated
   pinks, deep-but-detailed shadows, filmic rolloff. Day / golden / night grades as
   distinct LUT-like settings.
2. **Per-district palette enforcement:** the bible's 5 district palettes (walled-city
   pink core, heritage stone, bazaar accents, civic neutrals, Aravalli dust) — verify
   against the merged zones' variant choices (read placements, tally variants) and fix
   off-bible zones by editing their placements' variant fields (coordinate via PR notes).
3. **Fog + atmosphere:** haze model that gives 8 km Aravalli depth without murk.
4. **Anti-"San Andreas" sweep:** with zones merged, walk 20 random chunks at street
   level (headless capture) and hunt: flat-color walls, missing ambient occlusion feel,
   oversaturated greens, plastic water. Fix each via grade/material/palette — never
   by deleting placements.
5. **Write `fleet/reports/part2-w32-report.md`** with before/after captures.

PR branch `part2/w32`. The bible is LAW; the grade is your craft.

## 3. Rules of engagement

- Engine changes allowed in: `src/engine/**`, `src/game/objects/**`, `tools/**` —
  keep them surgical; never break the part2 loader contract (SPEC §9).
- Do not touch zone agents' folders (`public/world/part2/z??/`) except where your
  track explicitly needs coordinated fixes (then: minimal diffs + document in PR).
- Verify with real captures (`agent-browser` headless works in your sandbox; SwiftShader
  is slow — budget time for shots; poll TRIS before capturing — see BUG-0054).
- Write your report; PR branch `part2/w32`; title `Part2 W32: GTA-6 THEME & GLOBAL COLOR GRADE`. DO NOT MERGE.

**Make the game beautiful. That is the whole job.**
