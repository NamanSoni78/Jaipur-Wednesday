# PART 2 — WORK ORDER 35: WATER, GROUNDS & VIBES

> **Role:** Polish Track Agent — Gemini 4 Neon instance (Task ID: part2-w35).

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

You own every surface that isn't a building:

**Your work:**
1. **Man Sagar lake:** the v0.15 turbid retune (sediment olive) is the base — now
   make it ALIVE: ripple response to wind, the Jal Mahal reflection actually reading,
   shore interaction (soft edge, reeds), night reflections of the promenade lights.
   Dravyavati river: dry-season stone channels + monsoon variant if the data supports.
2. **Ground truth:** with zones suppressing procedural props, verify ground materials
   still flow across chunk borders (borders between part2 zones and un-migrated
   procedural zones will exist for a while — handle gracefully).
3. **Vibes layer:** the ambient-life placeables (kite strings with patangs, pigeon
   flocks' wire perches, laundry lines' shadow patterns, dust devils?) — a thin
   scattered layer that makes the world breathe. AUTHOR these as placements in
   public/world/part2/z_vibes/ (a special global zone you own; loader treats it like
   any zone; write its zone.json with chunks: [] and the loader's global layer — read
   src/game/objects/part2Loader.ts for how; if a global layer isn't supported, add
   placements per-chunk in your zone folders, worst case 400 files).
4. **Birds at the lake, monkeys at the ridge temples, cattle in the gallis:** place
   the catalog's animal/presence objects where they make sense (do not animate; static
   presence + dossier reasoning).
5. **Write `fleet/reports/part2-w35-report.md`** with captures.

PR branch `part2/w35`. Water sells the screenshot; vibes sell the world.

## 3. Rules of engagement

- Engine changes allowed in: `src/engine/**`, `src/game/objects/**`, `tools/**` —
  keep them surgical; never break the part2 loader contract (SPEC §9).
- Do not touch zone agents' folders (`public/world/part2/z??/`) except where your
  track explicitly needs coordinated fixes (then: minimal diffs + document in PR).
- Verify with real captures (`agent-browser` headless works in your sandbox; SwiftShader
  is slow — budget time for shots; poll TRIS before capturing — see BUG-0054).
- Write your report; PR branch `part2/w35`; title `Part2 W35: WATER, GROUNDS & VIBES`. DO NOT MERGE.

**Make the game beautiful. That is the whole job.**
