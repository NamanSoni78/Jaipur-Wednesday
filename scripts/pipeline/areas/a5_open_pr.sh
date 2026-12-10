#!/usr/bin/env bash
# w5: open the PR via the GitHub API (SHARED_RULES §7). PAT passed via env var only.
set -eu
: "${W5_PAT:?W5_PAT must be set in the environment}"
body=$(cat <<'EOF'
## [FLEET W5] Area a5 — Northwest Industrial Belt: industrial fabric, railway yard, Science Centre civic island, props

### What changed and why

The NW industrial belt rendered ~100% PINK (worker `pickFacade` r>g heuristic fired on all warm fallback wall colors: 9,820 pink_jharokha + 4,215 pink_plain). This PR replaces that with the honest grungy district: tin/brick sheds, rust/gravel roofs, worker housing pockets, a railway-yard godown edge, a civic glass island at the Science Centre, and consistent props. 14,037/14,037 buildings covered (100%).

**Deliverables (all via rules + owned helper scripts, zero manual chunk edits; every stage idempotent):**

1. `scripts/pipeline/areas/a5_rules.json` — 17 rules: workshop clusters (tin_shed / industrial_brick 60/40 mixes, f=1, h 4.5–6 m, `rt` tin_rusted/gravel, rust/gray `rc` palettes #9aa4ac #8a6a5c #7d6a6e); workshop street fronts `g: commercial` (steel-shutter read); worker housing (ochre_residential / plaster_pastel, warm walls #d9c9a8 #cbb894, ~20% gabled, shopfronts on street fronts, 2-floor small houses); civic belt at Imperial Hospital + Headgevar ring; catch-all tile mixers so every record carries a forced `t` — the pink heuristic physically cannot fire in a5 anymore. Final tiles: ochre 7611 / tin 2467 / pastel 1912 / brick 738 / cream 593 / white 536 / commercial 191 / glass 1 / **pink 0**.
2. `scripts/pipeline/areas/a5_rail.py` — railway yard edge along the corridor marked by the dead-straight service-road chain (-2328,815)->(-2000,883): retunes 55 corridor-adjacent buildings into railway godowns (industrial_brick, h 5–6 m, flat gray roofs) + injects 9 new 42x14 m godowns in measured free stretches (0 bbox collisions).
3. `scripts/pipeline/areas/a5_civic.py` — Science Centre civic island at (-2030,729): main glass_v2 block (named), annexe, planetarium drum, campus park zone + urban ring, 20-palm plaza grid, rooftop tank. (Suppress-within-25m executed; measured no-op — site was open ground.)
4. `scripts/pipeline/areas/a5_props.py` — +17–27 streetlights on cl 3–4 mains; sparse trees on housing lanes only (yards stay bare, ≤12/chunk); +121 scrub on vacant lots; tank consistency pass (baseline tanks floated over shrunk buildings — dropped on sheds, re-anchored elsewhere; housing keeps 45–55% density).
5. `scripts/pipeline/areas/a5_analysis.py` + `a5_uv_all.sh` — analysis tooling + 400-chunk UV gate runner.

### QA evidence

- `npx tsc --noEmit` — exit 0 clean
- `node --check public/workers/chunkWorker.js` — OK
- `node scripts/qa/test_worker_uvs.js` — PASS (default), and `a5_uv_all.sh` looped all 400 chunks: **391/400 PASS, all 33 a5 chunks PASS**; the 9 failures (c8_11, c9_9, c9_10, c9_11, c11_0, c11_1, c11_2, c12_0, c12_1) fail IDENTICALLY at baseline commit 2b32ac3 — pre-existing (BUG-0030 proposed), not from this PR
- `07_area_overrides.py --stats a5` post-apply: 14,049 records, all with `t` + `ov`, 0 pink tiles
- Screenshots under `research/qa/areas/` (software GL, pr=0.5, day shots ao=0&bloom=0 per BUG-0018 workaround; BEFORE = true baseline 2b32ac3, AFTER = applied): godown row golden hour (25.3% pixels changed), yard-row money shot (rust roofs at 17:30, 10.6%), railyard close (10.9%), Hawa Sadak roundabout (14.8%), housing lane (24.8%), Science Centre (21.7%), night workshops with lit windows (49.0%; lit-window pixel fraction 0.80%->1.53%)
- Full evidence + reproduction commands in `fleet/reports/w5-report.md`

### Files touched

- `scripts/pipeline/areas/a5_rules.json`, `a5_rail.py`, `a5_civic.py`, `a5_props.py`, `a5_analysis.py`, `a5_uv_all.sh` (new)
- `public/world/chunks/c*.json.gz` — the 33 a5 chunk files only
- `research/qa/areas/a5-report.json`, `a5-props-manifest.json`, `w5-*.png` (13 shots)
- `fleet/reports/w5-analysis.md`, `fleet/reports/w5-report.md`

No `src/**`, no `public/workers/**`, no other areas' chunks, no shared MDs touched.

### Open risks / follow-ups

- BUG-0028 (proposed): pink heuristic over-triggers outside the Walled City — systemic fix belongs to pipeline/worker owners (gate on walled-city ring); this PR defends a5 by forcing `t` everywhere.
- BUG-0029 (proposed): height-changing rules orphan rooftop tanks (`tk` topCm references pre-edit heights) — rules engine should re-emit tanks for touched buildings; meanwhile `a5_props.py` compensates.
- BUG-0030 (proposed): 9 non-a5 chunks fail the UV harness at baseline (degenerate quads) — the 400/400 gate is not satisfied by main itself.
- Day look is bounded by open BUG-0021/0022 (day white-out, night darkness) — verification on real GPU still pending globally.
EOF
)
jq -n --arg b "$body" '{title:"[FLEET W5] a5 Northwest Industrial Belt: industrial fabric, railway yard godowns, Science Centre civic island, props (pink wash eliminated)", head:"fleet/w5", base:"main", body:$b}' > /tmp/w5-pr.json
curl -s -X POST \
  -H "Authorization: Bearer $W5_PAT" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/NamanSoni78/Jaipur-Wednesday/pulls \
  -d @/tmp/w5-pr.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('PR:', d.get('number'), d.get('state'), d.get('title')); print('url:', d.get('html_url'))"
