# PART 2 — DISPATCH GUIDE (35 Gemini 4 Neon agents)

**What's here:** part2-work1..30.md (city zone agents) + part2-work31..35.md (polish
agents) + part2-zones.json (the zone table: chunk ownership, building counts,
landmarks — machine-verified: 400/400 chunks, 0 overlaps, 105,953 buildings).

## Dispatch order

1. **Works 1-30 (zones)** — all in parallel; each owns an exclusive zone folder.
   Merge order at review time: z01→z30 (pure convenience; folders are exclusive so
   merge order doesn't actually matter technically).
2. **Works 31-35 (polish)** — dispatch AFTER ~10 zones have merged (they need real
   merged content to measure against), but they can start their research/standby work
   immediately if instances are idle.

## What's already in the repo for them (v0.18.0-a)

- `docs/PART2-WORLD-SPEC.md` — the placement contract (schemas, gates, the handmade law)
- `src/game/objects/part2Loader.ts` + chunkStreamer hook — placements render in-game
  automatically (verified end-to-end: handmade street row renders, 0 console errors)
- `tools/part2/qa_zones.py` — the zone hard gate (G0-G6)
- `tools/part2/build_zones_index.py` — zones.json generator (npm run zones:index)
- `fleet/part2/part2-zones.json` — the zone table
- The 5,889-object catalog (23 categories) + /objectlab + theme bible

## Merge protocol (orchestrator)

For each zone PR, in order: run `python3 tools/part2/qa_zones.py --zone <zid>` →
sample 25 dossier entries → verify visual captures → merge --no-ff → run
`npm run zones:index` + commit regenerated zones.json → verify game boots → next.
Reject criteria: gates fail, template dossiers, uniform grids, broken borders,
landmark ignored. The reviewer is strict: the user demanded handmade quality.

## The law (from the user, verbatim intent)

WE DO NOT WANT BAD ARRANGED CLUSTERS OF HOUSES. EACH HOUSE HANDMADE. 1:1 PRIORITY.
QUALITY OVER QUANTITY. AGENTS MUST UTILIZE AI AND SUBAGENTS, NOT STATIC PYTHON
SCRIPTS. Infinite time/agents available. GTA-6 look is the bar.
