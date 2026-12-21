# PART 6 — DISPATCH MATRIX — The Fidelity Wave (V0.22 -> V0.23 -> V0.24)

> Owner: hand the assigned agent exactly ONE order file below (paste the file content into its
> chat). Give the GitHub credential to the agent **in chat only — never in any file.** The previous
> PAT died precisely because it was embedded in `fleet/*.md`; 129 literals were scrubbed at V0.22
> and the leak must not repeat. The only intentionally shared secret in the orders is the
> Pollinations key.

## WAVE STATUS — 2026-12-21: ENGINE ITERATION 2 (W6) MERGED BELOW BAR — V0.23.5, NO TAG; ITERATION 3 (W7) DISPATCHED

PR #131 (plan6/w6, ASTRA 6.3) reviewed under the full law and **merged as V0.23.5 on owner
authority — the visual merge bar was NOT met** (orchestrator VLM mean 3.00/10 vs 5.5 required).
What passed: every engineering gate (tsc/build/v021 15-15/v023 16-16/objects 6598/zones 30-31,
zero regression), scope law (66 files, clean), and — a fleet first — the BUG-0071-hardened
evidence law **100%**: 616 ledger rows with 196 honest FAILs, 32/32 committed calibration+
streetlife PNGs sha256-verified at exactly 1280×800, and reproduction proof (orchestrator
re-captured 3 poses on an independent rig: structural correlation 1.000, zero page errors).
Street-life gate PASSED 8/8 (≥5 believable agents per frame). Agent self-score 4.2 vs
orchestrator 3.0 — honest, no inflation.

**Phase-1 re-shoots stay deferred: the v0.24 tag gate is still closed.** Iteration 2 moved the
close-range experience (shop contact strips, junction kerbs, lane life) but the WIDE shot —
the GTA-6 first impression — is still ~3/10: no grounding beyond ~32 m (BUG-0073), flat
placeholder facades with tiling at mid-distance, empty plazas/ghats (life spawns on roads only),
flat water, directionless night lamp pools (BUG-0074). **Iteration 3 (`plan6-w7.md`,
"MAKE IT READ AT DISTANCE") is dispatched to a fresh ASTRA 6.3 instance** — the ladder rule is
now explicit: merge at ≥5.5 → **V0.24.0 + tag `v0.24`** (Phase-1 opens); merge below bar on owner
authority → V0.23.x, no tag, Phase-1 stays closed, next iteration dispatched.

## The wave (sequential, current fleet: 1 GPT ASTRA 6.3 instance)

The orders are now agent-neutral: any capable long-running instance can take any slot. With one
instance, run them in table order — the engine first (nothing else can produce the `v0.23` gate),
then the sweeps. A sweep order's Phase 0 (full-res content pass, engine-independent) may run while
the engine PR is still open; its Phase 1 always waits for the tag.

| Step | Order file | Branch(es) | Wave | Gate |
| --- | --- | --- | --- | --- |
| 1 | `fleet/part6/plan6-w1.md` | `plan6/w1` | ENGINE — The Fidelity Pass (light/shadows/golden/materials, 400-frame 1280x800 ledger) | none — **critical path, starts now** |
| 2 | `fleet/part6/plan6-w2.md` | `plan6/w2`, `plan6/w2-p1` | SWEEP — North & West Rim (p5w1-w7, 7 territories) | Phase 1 gated on tag `v0.23` |
| 3 | `fleet/part6/plan6-w3.md` | `plan6/w3`, `plan6/w3-p1` | SWEEP — Old North City (p5w8-w13, 6 territories) | Phase 1 gated on tag `v0.23` |
| 4 | `fleet/part6/plan6-w4.md` | `plan6/w4`, `plan6/w4-p1` | SWEEP — Walled City & Core (p5w14-w18, w22; 6 territories) | Phase 1 gated on tag `v0.23` |
| 5 | `fleet/part6/plan6-w5.md` | `plan6/w5`, `plan6/w5-p1` | SWEEP — South & East Ring (p5w19-w21, w23-w25; 6 territories) | Phase 1 gated on tag `v0.23` |
| 6 | `fleet/part6/plan6-w6.md` | `plan6/w6` | ENGINE — Iteration 2 "MAKE IT VISIBLE" | **MERGED V0.23.5 (below bar, no tag)** |
| 7 | `fleet/part6/plan6-w7.md` | `plan6/w7` | ENGINE — Iteration 3 "MAKE IT READ AT DISTANCE" | none — **critical path, starts now; ≥5.5 → tag `v0.24`** |

All orders branch from `7add96c2913dec31f29c221f246e4ed85c6b4190d` (V0.22 + dispatch).

## Why the gate exists (dependency, not style)

Sweep Phase 1 re-shoots territories through the NEW engine to prove the fidelity gain. Captures
made on the old engine would be evidence of nothing — so Phase 1 waits for `v0.23`. Phase 0 (the
full-res content pass) is real, engine-independent work: the Part-5 fleet judged its own output at
512x320-800x450, and at true 1280x800 its content sins are visible and fixable today.

## Merge order (orchestrator-only; agents NEVER merge) — updated for W6

1. ~~Engine PR (`plan6/w1`)~~ **MERGED — V0.23.0, tag `v0.23` live.**
2. ~~Sweep Phase-0 PRs (`plan6/w2..w5`)~~ **MERGED — V0.23.1–.4 (PRs #129/#126/#130/#127), tag `v0.23.4`.**
3. ~~Engine Iteration 2 PR (`plan6/w6`)~~ **MERGED — V0.23.5, BELOW BAR (orchestrator audit
   3.00/10 vs 5.5), owner-authorized, NO tag — v0.24 gate stays closed.** Audit record: PR #131
   comment. BUG-0073/0074 filed and dispatched.
4. **Engine Iteration 3 PR (`plan6/w7`, fresh ASTRA 6.3 — order `plan6-w7.md`):** the critical
   path. Review = w6 gate set + regression law (streetlife 8/8 and v021/v023 tests must not
   regress) + orchestrator VLM re-audit of the NEW 24-frame calibration set AND the 24 kept w6
   frames (score must move on WIDE poses, not just close-ups). Merge at ≥5.5 → **V0.24.0 + tag
   `v0.24`** (Phase-1 opens). Merge below bar on owner authority → **V0.23.6, no tag**, Phase-1
   stays closed, iteration 4 dispatched.
5. **Sweep Phase-1 PRs** (`plan6/wN-p1`) after `v0.24`: re-shoot all 25 territories through the
   passing engine at exactly 1280×800 — pixel-dim check per ledger frame, sha256 audit 1-to-1,
   orchestrator-scored verdicts ONLY (agent scores advisory). After the fourth merges: bump
   **0.25.0**, consolidate worklog/Bugfix/FILESTRUCTURE.

## Review criteria (applies to every PR in this wave)

- **Resolution law:** every ledger frame is EXACTLY 1280x800, never smaller, never upscaled — a
  script verifies pixel dimensions at review.
- **Honesty law:** PR-body claims are re-verified against branch HEAD (BUG-0061/0066 precedent —
  w23's Part-5 PR claimed PASS/0-errors while shipping 2,599). Inflated claims = reject + BUG file.
  A "done" agent with no pushed branch is not done — see the wave status note above.
- **Scope law:** engine files (`src/**`, `rust/**`, `src/wasm/**`, `tools/**`) touched by a sweep
  agent = instant reject; world content (`public/world/**`, catalog namespaces) touched by the
  engine agent = instant reject.
- **Ledger law:** 1-to-1 with committed PNGs, sha256 per frame, FAIL->fix loop visible, honest
  per-slot averages. A wall of 10/10s reads as fake and gets audited harder.
