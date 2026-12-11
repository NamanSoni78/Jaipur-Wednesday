# PART 2 — WORK ORDER 31: OPTIMIZATION & THE CITY AT SCALE

> **Role:** Polish Track Agent — Gemini 4 Neon instance (Task ID: part2-w31).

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

You are the Performance & Scale Engineer for Part 2. As the 30 zone agents merge
(dozens of thousands of handmade placements replacing procedural geometry), your job is
that the game still runs beautifully on a mid laptop with a dGPU (and acceptably on
potato/iGPU):

**Your work:**
1. **Placement-batch scaling lab:** build test scenes of increasing scale (1 zone, 5
   zones, 15 zones, all 30) using real zone data as it merges; measure draw calls, tris,
   VRAM, upload time per chunk, frame time at each ring. The loader (SPEC §9) batches
   per (chunk × recipe × variant) — find its real-world limits and fix what breaks
   (raise the budget: geometry merging per (recipe×variant) across a whole zone ring?
   texture atlas per category? your call — measure, then decide).
2. **Catalog instancing pressure:** the whole catalog should stay warm with < 400 draw
   calls at Ring1+2 combined. Verify with instrumented counters (HUD already shows them).
3. **Memory discipline:** recipe + LOD geometry caches, texture cache — bound them,
   LRU them, measure them (the sandbox: SwiftShader — reason + measure deltas, then
   verify the biggest scenes you can).
4. **Chunk upload budget:** the 5 ms wall-clock geometry upload budget must hold with
   handmade placements (they are denser than procedural). Tune the loader's mesh build
   (it builds InstancedMesh on the main thread) — consider baking instance matrices
   into a worker.
5. **Settings tiers:** potato/low/high/ultra presets that actually switch strategy
   (LOD bias, ring distances, shadow maps, postfx).
6. **Write `fleet/reports/part2-w31-report.md`** with your measurements + changes.

Rules: the handmade mandate is untouchable (you optimize the RUNTIME, never delete or
auto-simplify placements silently). Every change must keep `npm run build` green and
both /objectlab and the game booting with zero console errors. PR branch
`part2/w31`.

## 3. Rules of engagement

- Engine changes allowed in: `src/engine/**`, `src/game/objects/**`, `tools/**` —
  keep them surgical; never break the part2 loader contract (SPEC §9).
- Do not touch zone agents' folders (`public/world/part2/z??/`) except where your
  track explicitly needs coordinated fixes (then: minimal diffs + document in PR).
- Verify with real captures (`agent-browser` headless works in your sandbox; SwiftShader
  is slow — budget time for shots; poll TRIS before capturing — see BUG-0054).
- Write your report; PR branch `part2/w31`; title `Part2 W31: OPTIMIZATION & THE CITY AT SCALE`. DO NOT MERGE.

**Make the game beautiful. That is the whole job.**
