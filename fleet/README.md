# FLEET — 14-agent parallel upgrade (V0.11.1 dispatch)

Orchestrator: the GLM session that wrote this (Session 4, V0.11.1).
This file is the INDEX + MERGE PROTOCOL. Agents: read `SHARED_RULES.md` first.

## Index

| Agent | Type | Work order | Area / track | Branch | PR |
| --- | --- | --- | --- | --- | --- |
| W1 | GLM | work1.md | a1 — Nahargarh Ridge & NW Wilds | fleet/w1 | #8 MERGED V0.15 |
| W2 | GLM | work2.md | a2 — Jaigarh, Kanak Vrindavan & Man Sagar North | fleet/w2 | #14 MERGED V0.15 |
| W3 | GLM | work3.md | a3 — Walled City (the Pink City Crown) | fleet/w3 | #9 MERGED V0.15 |
| W4 | GLM | work4.md | a4 — Brahmapuri, Gaitor & North-Central | fleet/w4 | #12 MERGED V0.15 |
| W5 | GLM | work5.md | a5 — Northwest Industrial Belt | fleet/w5 | #1 MERGED V0.15 |
| W6 | GLM | work6.md | a6 — Railway, Civil Lines & Ajmer Road | fleet/w6 | #13 MERGED V0.15 |
| W7 | GLM | work7.md | a7 — South Jaipur & C-Scheme | fleet/w7 | #4 MERGED V0.15 |
| W8 | GLM | work8.md | a8 — Man Sagar South, Brahmapuri East & Jhotwara East | fleet/w8 | #10 MERGED V0.15 |
| W9 | GLM | work9.md | a9 — Galtaji & the Eastern Edge | fleet/w9 | #7 MERGED V0.15 |
| W10 | GLM | work10.md | a10 — Southeast Dense Core | fleet/w10 | #11 MERGED V0.15 |
| W11 | Gemini | work11.md | Ground, building placement & water | fleet/w11 | #3 MERGED V0.15 |
| W12 | Gemini | work12.md | Sky, atmosphere & world materials (atlas v2) | fleet/w12 | #6 MERGED V0.15 |
| W13 | Gemini | work13.md | Performance & rendering budgets | fleet/w13 | #5 MERGED V0.15 |
| W14 | Gemini | work14.md | Day/night lighting, bloom, shadows & grade | fleet/w14 | #2 MERGED V0.15 |

## Area map (10 areas tile the 20×20 grid exactly — see public/world/areas.json)

```
(a=a1, b=a2, c=a3, d=a4, e=a5, f=a6, g=a7, h=a8, i=a9, j=a10)
    i:  0  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16 17 18 19
  j= 0: a  a  a  a  a  a  a  a  a  a  b  b  b  b  b  b  b  b  b  b
  j= 1: a  a  a  a  a  a  a  a  a  a  b  b  b  b  b  b  b  b  b  b
  j= 2: a  a  a  a  a  a  a  a  a  a  b  b  b  b  b  b  b  b  b  b
  j= 3: a  a  a  a  a  a  a  a  a  a  b  b  b  b  b  b  b  b  b  b
  j= 4: a  a  a  a  a  a  a  a  a  a  b  b  b  b  b  b  b  b  b  b
  j= 5: a  a  a  a  a  a  a  a  a  a  b  b  h  h  h  h  h  i  i  i
  j= 6: a  a  a  a  a  a  a  a  a  a  b  b  h  h  h  h  h  i  i  i
  j= 7: a  a  a  a  a  a  a  a  a  a  b  b  h  h  h  h  h  i  i  i
  j= 8: a  a  a  a  a  a  a  a  a  a  d  d  d  d  d  h  h  i  i  i
  j= 9: e  e  e  e  e  e  e  a  a  a  d  d  d  d  d  h  h  i  i  i
  j=10: e  e  e  e  e  e  e  e  a  a  d  d  d  d  d  h  h  i  i  i
  j=11: e  e  e  e  e  e  e  e  a  a  d  d  d  d  d  h  h  i  i  i
  j=12: e  e  e  e  e  e  e  e  e  e  d  d  d  d  d  h  h  i  i  i
  j=13: f  f  f  f  f  f  f  f  f  f  c  c  c  c  j  j  j  i  i  i
  j=14: f  f  f  f  f  f  f  f  f  f  c  c  c  c  j  j  j  i  i  i
  j=15: f  f  f  f  f  f  f  f  f  f  c  c  c  c  j  j  j  i  i  i
  j=16: f  f  f  f  f  f  f  f  f  f  c  c  c  c  j  j  j  i  i  i
  j=17: f  f  f  f  f  f  f  f  f  f  c  c  c  c  j  j  j  i  i  i
  j=18: g  g  g  g  g  g  g  g  g  g  c  c  c  c  j  j  j  i  i  i
  j=19: g  g  g  g  g  g  g  g  g  g  g  g  g  g  j  j  j  i  i  i
```

## MERGE PROTOCOL (orchestrator — run AFTER all 14 PRs are up)

1. **Order:** W13 (perf budgets first — establishes tri/call budgets) → W12
   (materials/atmosphere) → W11 (placement/ground/water; touches chunkWorker
   ground/base sections) → W14 (post/lighting last — tuned against the final
   world) → W1..W10 (area data PRs; data-only, merge in any order).
   Rationale: engine-track PRs conflict with each other; area PRs conflict
   with nobody. With W13/W12/W11/W14 sequenced, their chunkWorker.js/engine.ts
   overlaps (different sections) resolve in that order.
2. For each PR: run the full gate locally on the merged tree
   (`npx tsc --noEmit`, `node --check`, `node scripts/qa/test_worker_uvs.js`,
   dev-server screenshot spot check) BEFORE accepting the next.
3. Watch these conflict hot-spots:
   - `public/workers/chunkWorker.js`: W11 (ground/base/water) vs W13 (LOD
     budgets). Different sections — resolve hunk-by-hunk, then re-run the UV
     harness.
   - `src/engine/engine.ts`: W13 (loop/scheduling) vs W14 (light values).
   - `src/components/GameShell.tsx`: W13 (stats/settings) vs W14 (postfx UI).
4. Area PRs: verify each `aN_rules.json` only names chunks owned by aN
   (07_area_overrides.py already enforces this at apply time — re-run
   `--dry-run` on the merged tree as a sanity check).
5. Consolidate all `fleet/reports/wN-*.md` into worklog.md as a new V0.12
   entry; number the proposed BUGs into Bugfix.md; update FILESTRUCTURE.md and
   this file's PR column.
6. Final acceptance: golden-hour + night screenshots at the 9 battery
   positions + the user's real-GPU spot list (old city from Hawa Mahal, lake
   from causeway, fort from lake shore, industrial from Hawa Sadak, SE from
   Malviya side). Target on the user's iGPU: 45+ FPS at rd=600, playable at
   rd=1000.

---

## MERGE RECORD (V0.12, 2026-12-10)

All 14 PRs MERGED into main by the orchestrator in protocol order
(W13 -> W12 -> W11 -> W14 -> W1..W10), then improved through V0.13-V0.15
orchestrator rounds (global dedup, atlas-2 injection, night/water/glass
tuning). See worklog [V0.15] and Bugfix.md BUG-0028..0054 for the
consolidated accounting. GitHub PRs closed as merged on the remote.
