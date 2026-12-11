# PART 2 — WORK ORDER 33: SKY, SUN, MOON & STARS

> **Role:** Polish Track Agent — Gemini 4 Neon instance (Task ID: part2-w33).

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

You own the celestial system — currently the #1 immersion gap:

**Your work:**
1. **Sun:** correct Jaipur-latitude solar path (26.94°N — compute the real analemma;
   the engine has day-night + sky dome from BUG-0004 fixes). Golden hour must be
   gorgeous: low warm sun, long shadows, rim-lit dust.
2. **Moon:** real lunar-phase cycle (29.5-day), moonlight that is blue-grey and dim
   (never a second sun), moon shadows subtle if at all.
3. **Stars:** a real starfield — actual constellations at Jaipur's latitude (Ursa
   Major, Orion, Cassiopeia at correct times of night), milky way band visible on
   clear nights, zero star dome at city light-pollution levels (light pollution
   gradient from walled city → Aravalli wilderness).
4. **Sky model:** sky dome gradient + sun disc + horizon haze consistency across
   dawn/day/golden/dusk/night; clouds (keep the existing cloud system, make it obey
   the same light).
5. **Atmosphere events:** optional but magical if done right — a monsoon-grey
   variant, kite-festival clear-blue January skies.
6. **Write `fleet/reports/part2-w33-report.md`** with per-hour sky captures.

PR branch `part2/w33`. Stars must be instanced points (not textures), cheap. The night
sky over the Aravalli wilderness should make a player stop and look up.

## 3. Rules of engagement

- Engine changes allowed in: `src/engine/**`, `src/game/objects/**`, `tools/**` —
  keep them surgical; never break the part2 loader contract (SPEC §9).
- Do not touch zone agents' folders (`public/world/part2/z??/`) except where your
  track explicitly needs coordinated fixes (then: minimal diffs + document in PR).
- Verify with real captures (`agent-browser` headless works in your sandbox; SwiftShader
  is slow — budget time for shots; poll TRIS before capturing — see BUG-0054).
- Write your report; PR branch `part2/w33`; title `Part2 W33: SKY, SUN, MOON & STARS`. DO NOT MERGE.

**Make the game beautiful. That is the whole job.**
