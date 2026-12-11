# PART 2 — WORK ORDER 34: LIGHTING, SHADOWS & THE NIGHT CITY

> **Role:** Polish Track Agent — Gemini 4 Neon instance (Task ID: part2-w34).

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

You own light. Day already works after v0.15's fixes; night is where GTA-6 vs
San Andreas is decided:

**Your work:**
1. **Night city vibe:** the merged zones place emissive signs, street lights, window
   light — your rig makes them SING: warm sodium pools on pink walls, 4000K-6500K
   tube spill from shop bays, the walled city's bazaar strings, temple deepam glow.
   Audit the light POOL budget as zones merge (v0.15's pool of 30 must scale or
   stratify).
2. **Shadow quality:** shadow map resolution/bias per tier; contact feel at street
   level; building shadows that follow the sun with the golden-hour stretch.
3. **Bloom discipline:** the v0.15 soft-knee bloom is the base — tune for neon signs
   at night WITHOUT the whole frame glowing; emissive intensities are authored in
   [1.5, 4] — respect them.
4. **Interior light logic:** hero landmarks + street-level shops have interiors
   placed — light them (cheap: emissive + one local pool; not per-window lights).
5. **Dusk transition:** the 20-minute magic — shop shutters half-down, signboards
   flickering on one by one, street lights with the sodium warm-up curve.
6. **Write `fleet/reports/part2-w34-report.md`** with night captures in 3 districts.

PR branch `part2/w34`. Night is the game's cover art: make Johari Bazaar at 8 pm the
shot that sells the whole project.

## 3. Rules of engagement

- Engine changes allowed in: `src/engine/**`, `src/game/objects/**`, `tools/**` —
  keep them surgical; never break the part2 loader contract (SPEC §9).
- Do not touch zone agents' folders (`public/world/part2/z??/`) except where your
  track explicitly needs coordinated fixes (then: minimal diffs + document in PR).
- Verify with real captures (`agent-browser` headless works in your sandbox; SwiftShader
  is slow — budget time for shots; poll TRIS before capturing — see BUG-0054).
- Write your report; PR branch `part2/w34`; title `Part2 W34: LIGHTING, SHADOWS & THE NIGHT CITY`. DO NOT MERGE.

**Make the game beautiful. That is the whole job.**
