# PART 6 — DISPATCH MATRIX — The Fidelity Wave (V0.22 -> V0.23 -> V0.24)

> Owner: hand the assigned agent exactly ONE order file below (paste the file content into its
> chat). Give the GitHub credential to the agent **in chat only — never in any file.** The previous
> PAT died precisely because it was embedded in `fleet/*.md`; 129 literals were scrubbed at V0.22
> and the leak must not repeat. The only intentionally shared secret in the orders is the
> Pollinations key.

## WAVE STATUS — reset 2026-12-20 (honesty note)

The first Part-6 dispatch (2026-12-18, five Gemini 4 Neon instances) produced **zero repo
artifacts**: no `plan6/*` branches, no PRs, no pushes after the dispatch commit `7add96c2` (the
last repo event is that dispatch push, 2026-12-18T14:39Z). Whatever the five instances believed
they finished, none of it reached the repository — there is nothing to review, merge, or build on.
This is recorded here so the round stays honest: **a task is done when its branch and PR exist.**

If any of those five Gemini chats are still reachable, paste this recovery line into each one:

> Your work never reached the repo — no `plan6/wN` branch exists on the remote. Run
> `git remote -v; git push origin plan6/wN`; then open your PR exactly per section 1 of your order
> using your chat-provided credential. If the push fails, report the exact error text to the owner.
> Unpushed local work in a dead sandbox is lost work.

Recovered branches slot straight into the review ladder below, unchanged.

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

All orders branch from `7add96c2913dec31f29c221f246e4ed85c6b4190d` (V0.22 + dispatch).

## Why the gate exists (dependency, not style)

Sweep Phase 1 re-shoots territories through the NEW engine to prove the fidelity gain. Captures
made on the old engine would be evidence of nothing — so Phase 1 waits for `v0.23`. Phase 0 (the
full-res content pass) is real, engine-independent work: the Part-5 fleet judged its own output at
512x320-800x450, and at true 1280x800 its content sins are visible and fixable today.

## Merge order (orchestrator-only; agents NEVER merge)

1. **Engine PR** (`plan6/w1`): review with the full gate set — tsc/build, `tools/qa/v021` battery
   parity, `tools/qa/v022` battery, `qa_zones.py --zone z28` still 0 errors, benches, **>= 400
   frames at exactly 1280x800**, honest ledger averages. On merge: bump **0.23.0**, tag **`v0.23`**,
   push the tag. The sweep Phase-1 gate opens the moment the tag is visible.
2. **Sweep Phase-0 PRs** (`plan6/w2..w5`) as they pass review: content hotfixes, merged into
   post-v0.23 main, bumping 0.23.x. They never touch the engine, so they never block it.
3. **Sweep Phase-1 PRs** (`plan6/wN-p1`): review per slice — pixel-dim check on every ledger frame,
   sha256 audit, ledger-vs-frames 1-to-1, ENGINE-tag re-audit on a sample, zone/namespace QA green.
   After the fourth merges: bump **0.24.0**, tag `v0.24`, consolidate worklog/Bugfix/FILESTRUCTURE.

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
