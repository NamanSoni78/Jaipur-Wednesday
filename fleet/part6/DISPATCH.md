# PART 6 — DISPATCH MATRIX — The Fidelity Wave (V0.22 -> V0.23 -> V0.24)

> Owner: hand the assigned agent exactly ONE order file below (paste the file content into its
> chat). Give the GitHub credential to the agent **in chat only — never in any file.** The previous
> PAT died precisely because it was embedded in `fleet/*.md`; 129 literals were scrubbed at V0.22
> and the leak must not repeat. The only intentionally shared secret in the orders is the
> Pollinations key.

## WAVE STATUS — 2026-12-20 evening: PART-6 PHASE 0 + ENGINE ITERATION 1 MERGED (V0.23.4)

The recovered Gemini fleet delivered: all 5 PRs (#126–#130) reviewed under the honesty law and
merged — engine Fidelity Pass (#128) at **V0.23.0 + tag `v0.23`** (Phase-1 gate open), then the 4
Phase-0 sweeps (#129/#126/#130/#127) as **V0.23.1–.4**. Review record: 30/30 sweep zones PASS,
ledger law 100% sha256-clean at exactly 1280×800, placement integrity surgical, BUG-0071 (w1
score inflation, uncommitted frames, RD-confounded perf table) and BUG-0072 (z_vibes shell) filed.

**Orchestrator VLM audit, honest: engine iteration 1 = 3–4/10.** The wash-out debt is retired, but
contact shadows don't read at street level, materials still read clay, and the world has zero
street life. Phase-1 re-shoots through a 3–4/10 engine would burn fleet hours proving a 3–4/10
engine — so **Phase-1 is DEFERRED until W6 (engine iteration 2) merges**: the operative engine
gate for Phase-1 verdicts is now **tag `v0.24`** (was `v0.23`).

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

## Merge order (orchestrator-only; agents NEVER merge) — updated for W6

1. ~~Engine PR (`plan6/w1`)~~ **MERGED — V0.23.0, tag `v0.23` live.**
2. ~~Sweep Phase-0 PRs (`plan6/w2..w5`)~~ **MERGED — V0.23.1–.4 (PRs #129/#126/#130/#127), tag `v0.23.4`.**
3. **Engine Iteration 2 PR (`plan6/w6`, ASTRA 6.3 — order `plan6-w6.md`):** the critical path.
   Review = the w6 gate set + orchestrator VLM re-audit of the 24 committed calibration frames
   (merge bar: my mean >= 5.5/10, zero hard fails, street life visible). On merge: bump **0.24.0**,
   tag **`v0.24`** — this tag supersedes `v0.23` as the Phase-1 engine gate.
4. **Sweep Phase-1 PRs** (`plan6/wN-p1`) after `v0.24`: re-shoot all 25 territories through
   iteration 2 at exactly 1280×800 — pixel-dim check per ledger frame, sha256 audit 1-to-1,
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
