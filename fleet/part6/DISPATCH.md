# PART 6 — DISPATCH MATRIX — The Fidelity Wave (V0.22 -> V0.23 -> V0.24)

> Owner: hand each Gemini 4 Neon instance exactly ONE order file below (paste the file content
> into its chat). Give the GitHub credential to each agent **in chat only — never in any file.**
> The previous PAT died precisely because it was embedded in `fleet/*.md`; 129 literals were
> scrubbed at V0.22 and the leak must not repeat. The only intentionally shared secret in the
> orders is the Pollinations key.

## The wave

| Instance | Order file | Branch(es) | Wave | Starts | Gate |
| --- | --- | --- | --- | --- | --- |
| Gemini #1 | `fleet/part6/plan6-w1.md` | `plan6/w1` | ENGINE — The Fidelity Pass (light/shadows/golden/materials, 400-frame 1280x800 ledger) | immediately | none — **critical path** |
| Gemini #2 | `fleet/part6/plan6-w2.md` | `plan6/w2`, `plan6/w2-p1` | SWEEP — North & West Rim (p5w1-w7, 7 territories) | immediately (Phase 0) | Phase 1 gated on tag `v0.23` |
| Gemini #3 | `fleet/part6/plan6-w3.md` | `plan6/w3`, `plan6/w3-p1` | SWEEP — Old North City (p5w8-w13, 6 territories) | immediately (Phase 0) | Phase 1 gated on tag `v0.23` |
| Gemini #4 | `fleet/part6/plan6-w4.md` | `plan6/w4`, `plan6/w4-p1` | SWEEP — Walled City & Core (p5w14-w18, w22; 6 territories) | immediately (Phase 0) | Phase 1 gated on tag `v0.23` |
| Gemini #5 | `fleet/part6/plan6-w5.md` | `plan6/w5`, `plan6/w5-p1` | SWEEP — South & East Ring (p5w19-w21, w23-w25; 6 territories) | immediately (Phase 0) | Phase 1 gated on tag `v0.23` |

All 5 agents branch from `7cdb5f2913dec31f29c221f246e4ed85c6b4190d` (V0.22 + this dispatch).

## Why the gate exists (dependency, not style)

Sweep Phase 1 re-shoots territories through the NEW engine to prove the fidelity gain. Captures
made on the old engine would be evidence of nothing — so Phase 1 waits for `v0.23`. Meanwhile
Phase 0 (full-res content pass) is real, engine-independent work: the Part-5 fleet judged its own
output at 512x320-800x450, and at true 1280x800 its content sins are visible and fixable today.
Nothing idles: engine agent builds the pipeline, sweep agents purge the content debt at true
resolution, and the two converge at the gate.

## Merge order (orchestrator-only; agents NEVER merge)

1. **Phase-0 sweep PRs** (`plan6/w2..w5`): merge as they pass review — content hotfixes, tagged
   `V0.22.x`. They never touch the engine, so they never block it.
2. **Engine PR** (`plan6/w1`): review with the full gate set (tsc/build, v021 battery parity,
   v022 battery, z28/qa_zones still 0 errors, benches, >= 400 frames at exactly 1280x800, honest
   ledger averages). On merge: bump to **0.23.0**, tag **`v0.23`**, push the tag. Four sweep
   agents' Phase 1 unblocks the moment the tag is visible.
3. **Phase-1 sweep PRs** (`plan6/wN-p1`): review per territory slice — pixel-dim check on every
   ledger frame, sha256 audit, ledger-vs-frames 1-to-1, ENGINE-tag re-audit on a sample, zone/namespace
   QA green. On merge: bump to **0.24.0**, tag `v0.24`, consolidate worklog/Bugfix/FILESTRUCTURE.

## Review criteria (applies to every PR in this wave)

- **Resolution law:** every ledger frame is EXACTLY 1280x800, never smaller, never upscaled — a
  script verifies pixel dimensions at review.
- **Honesty law:** PR-body claims are re-verified against branch HEAD (BUG-0061/0066 precedent —
  w23's Part-5 PR claimed PASS/0-errors while shipping 2,599). Inflated claims = reject + BUG file.
- **Scope law:** engine files (`src/**`, `rust/**`, `src/wasm/**`, `tools/**`) touched by a sweep
  agent = instant reject; world content (`public/world/**`, catalog namespaces) touched by the
  engine agent = instant reject.
- **Ledger law:** 1-to-1 with committed PNGs, sha256 per frame, FAIL->fix loop visible, honest
  per-slot averages. A wall of 10/10s reads as fake and gets audited harder.
