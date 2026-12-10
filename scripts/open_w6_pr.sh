#!/usr/bin/env bash
# open_w6_pr.sh — opens the W6 PR via the GitHub REST API (no gh CLI in sandbox).
set -e
cd /home/z/Jaipur-Wednesday
PAT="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"

BODY=$(cat <<'EOF'
## Part 1 Work Order 6 — Vegetation & Nature (exclusive `vegetation/`)

**324 objects · objects:qa 0 errors / 0 warnings · all gates green.**

Full report: `fleet/reports/part1-w6-report.md` (also copied to `research/qa/part1-vegetation/REPORT.md`).

### Gates checklist
- [x] `npm run objects:qa` — 338 recipes PASS, **0 errors, 0 warnings** (vegetation 324 + samples 14 untouched)
- [x] `npm run tex:qa` — **0 errors** (the 2 W-128 warnings are pre-existing sample files, untouched)
- [x] `python3 tools/objects/build_index.py` — OK
- [x] `npx tsc --noEmit` — 0 errors
- [x] `npm run build` — success
- [x] ≥10 QA screenshots — **68** captured in `research/qa/part1-vegetation/` (DAY/GOLDEN/NIGHT × LOD0/LOD2 + batch-16 views at 59-65fps / 6-8 draw calls on SwiftShader)

### Coverage (324 objects, 29 families)
- **86 trees**: neem (5 ages/variants incl. twin-trunk), peepal (aerial-root tubes, lean, winter), kikar (wind-bent), gulmohar (flame bloom cycle), amaltas (yellow cascades), mango, jamun, sheesham, pilkhan, arjuna, silver oak, eucalyptus (incl. coppice stump), palms (single/tall/short/cluster/date/row3), lollipop pruned, dead, storm-broken, kachnar, siris, imli, champa, bodhi, bael, saplings
- **69 pots/planters**: lathe-profile terracotta (5 shapes × aged/painted), tulsi vrindavan chowkis x5 (the sacred basil pedestals), ceramic, plastic, cement, drum halves, grow bags, troughs, hanging baskets/strips, window boxes, brass urn, clusters, marigold kundas, bonsai, nursery saucers/shards
- **36 ground**: grass tufts (dry/green/mixed — India is DUSTY), weeds-in-cracks, moss, litter, flower beds (marigold/rose/chrysanthemum), mulch, lawn, verge strips, kerb weeds, wall-top grass
- **30 nature**: Aravalli boulders/stones/pebble patches, cairns, rubble, tree guards (mesh + bamboo), mud watering rings, exposed roots, riverbed sand, straw heaps, stone edging
- **26 bushes**, hedges (9), creepers, cactus/agave, bamboo, banana/sugarcane, vertical gardens, nursery benches, rooftop gardens, temple/courtyard ensembles, kikar hedgerows, bougainvillea fences, plantation rows, toran garlands, dung-cake stacks, fodder, watering cans

### Stats
- Tri: LOD0 avg 111 / max 756 · LOD1 67/306 · LOD2 32/158 (all inside budgets)
- Class mix: 255 vegetation · 58 default · 11 detail (justified in notes)
- 1,020 variants (avg 3.1/object) — dusty greens, monsoon flush, Jaipur pink, teal, mustard, magenta
- Textures: 57 new (33 SVG cutouts + 24 AI organic) — 61 referenced incl. reuse of samples for batching; 0 unused; one E-FLAT blank AI regen'd with new seed
- Every recipe's `notes` carries the real-world Jaipur reference + dimensions

### Bugs found in shared tools/spec (reported, NOT fixed)
1. `build_lods.py` auto-LODs will emit non-ascending lathe profiles for rimmed pots (QA W-warn)
2. `qa_objects.py` doesn't check floating-above-y=0 geometry (pivot convention half-enforced) — our `scripts/w6_fit_bbox.py` is a category-local fix
3. Spec §3 cone tri count wording could clarify "(+seg if capped)"

### Scope discipline
Only `catalog/vegetation/**`, `tex/vegetation/**`, `research/qa/part1-vegetation/**`, W6-prefixed `scripts/w6_*`, `fleet/reports/part1-w6-report.md`, and tool-regenerated `index.json`. No engine/src/tools/docs/samples/package.json touched. No file >200KB committed (QA screenshots palette-quantized).

**DO NOT MERGE — orchestrator review requested.**
EOF
)

python3 - "$PAT" "$BODY" <<'PYEOF'
import json
import sys
import urllib.request

pat, body = sys.argv[1], sys.argv[2]
data = json.dumps({
    "title": "Part1 W6: vegetation — 324 objects",
    "head": "part1/w6",
    "base": "main",
    "body": body,
}).encode()
req = urllib.request.Request(
    "https://api.github.com/repos/NamanSoni78/Jaipur-Wednesday/pulls",
    data=data,
    headers={
        "Authorization": f"token {pat}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    },
    method="POST",
)
try:
    with urllib.request.urlopen(req) as r:
        out = json.loads(r.read().decode())
        print("PR CREATED:", out["html_url"])
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:400])
PYEOF
