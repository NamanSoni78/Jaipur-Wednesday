# W6 — VEGETATION & NATURE — PART 1 OBJECT LIBRARY REPORT

**Agent:** W6 (GLM instance 6) · **Branch:** `part1/w6` · **Scope:** `catalog/vegetation/*` + `tex/vegetation/*` (exclusive)
**Result: 324 objects, QA 0 errors / 0 warnings, all gates green.**

---

## Gates checklist (all green)

| gate | result |
|---|---|
| `npm run objects:qa` (whole catalog) | **338 recipes — PASS (0 errors, 0 warnings)** — vegetation 324/324 clean, samples untouched (14 PASS) |
| `npm run objects:qa --category vegetation` | **324 objects — PASS (0 errors, 0 warnings)** |
| `npm run tex:qa` | **74 files, 0 errors** (2 warnings are the PRE-EXISTING samples/shop_sign W-128, untouched by W6) |
| `python3 tools/objects/build_index.py` | OK — 338 objects indexed |
| `npx tsc --noEmit` | **0 errors** |
| `npm run build` | **success** |

Verification environment: headless chromium + SwiftShader WebGL (the established
GPU-less pattern), dev server on :3000, deep links `?object=vegetation.xxx&light=…&lod=…&bbox=1&batch=16`.

## Object count by family (324 total)

| family | count | notes |
|---|---|---|
| tree | 86 | neem×5 (young/midage/mature/old/twin), peepal×5 (incl. lean + winter), kikar×5 (incl. wind-bent), gulmohar×5 (incl. monsoon), amaltas×4, mango/jamun×4 each, sheesham/pilkhan/arjuna×4 each, silver oak + eucalyptus×3 each, palms (single/tall/short/cluster/date/date-cluster/row3), lollipop×3, dead/storm×3, kachnar×2, siris, imli×2, champa×2, bodhi×2, bael×2, saplings×4, coppice stump |
| pot | 69 | terracotta bare×8 + aged×3, potted plants×17 (money/snake/tulsi/aloe/croton/hibiscus/chandni/jaswandi/rose/marigold/karaunda/bonsai), tulsi vrindavan×5 (masonry/whitewash/terracotta/mini/krishna), ceramic×5, plastic×5, cement×3, growbag×3, drum×3, trough×4, hanging×3, windowbox×4, cluster×4, marigold kunda×2, brass urn, saucers, shards, painted×3 |
| ground | 36 | grass tufts×9 (dry/green/mixed × 3 sizes), weeds×3, moss×4, litter×3, flowerbeds×3, mulchbed×2, lawn×2, verge×2, kerbweeds×2, wallgrass×2, leafpile |
| nature | 30 | stones×3, boulders×5, cairn, rubble, pebbles×2, pebblestack×2, tree guards mesh×2 + bamboo×2, mud rings×3, exposed roots×2, sand mounds×3, straw×2, stone edging×2 |
| bush | 26 | untrimmed×6, flowering×10 (bougainvillea/hibiscus/chandni/jaswandi/croton × 2 sizes), lantana, scrub dry×2, kair thorn×2, mehendi×2, raat-rani×2 |
| hedge | 9 | straight×3 heights, corner×2, motia jasmine×3, flower end-cap |
| creeper | 6 | money/leafy wall panels (panel/strip/column) |
| cactus | 6 | opuntia single/cluster/flowering, pillar×2, agave |
| bamboo | 4 | green/dry × small/large |
| village | 9 | dung cakes×2, brooms×3, fodder×2, watering cans×2 |
| ensemble | 3 | temple set, courtyard corner, pot trio (class:detail one-unit placements) |
| rows & modules | 15 | palm row, neem row, mango orchard×2, gulmohar median×2, kikar hedgerow×2, bamboo privacy×2, bougainvillea fence×2, plantation rows×2, sapling cell |
| modern/civic | 10 | vertical garden×2, nursery bench×2, rooftop gardens×2, dry-garden rockery + succulent bowl, toran×2, rose arch, kyari |
| hanging/market/grill/kitchen/etc | 12 | hanging baskets/strips/coir, market flower buckets×2, grill planters×2, kitchen kyari, banana×3, sugarcane |

**Class mix:** vegetation 255 (78.7%) · default 58 (17.9%) · detail 11 (3.4%) —
detail justified in `notes` (tulsi vrindavan sets, temple ensemble, nursery bench,
vertical garden, rockery, rose arch, tree-base mandala sets).

**Triangle stats (exact, interpreter-mirror):**

| LOD | avg | max | budget worst-case |
|---|---|---|---|
| LOD0 | 111 | 756 | 800 (class:vegetation) / 1200 (detail) |
| LOD1 | 67 | 306 | 300 / 450 |
| LOD2 | 32 | 158 | 100 / 180 |

**Variants:** 1,020 total — avg 3.1 per object, from the real Jaipur palette
(dusty greens, monsoon flush, pre-monsoon gold, Jaipur pink, teal, mustard,
chuna white, magenta bougainvillea, gulmohar flame).

## Textures (57 files in tex/vegetation/)

| source | count | notes |
|---|---|---|
| SVG (deterministic, free) | 33 | ALL cutouts (`*_cutout`) — canopy cards per species (neem v2, peepal, gulmohar flame, amaltas cascade, kikar thorn, mango, jamun, sheesham, pilkhan, arjuna, eucalyptus, silver oak, lollipop, dead twigs, storm-torn, palm + date fronds, bamboo, banana, sugarcane), bush cards (bougainvillea magenta, lantana, hibiscus, chandni, croton, jaswandi, leafy), grass (dry/green/mixed), weeds, marigold + rose beds |
| Pollinations AI | 24 | organic surfaces only: 5 barks (peepal/kikar/palm/gulmohar/dry), terracotta + aged + glaze, plastic pot, cement, moss, dry leaves, pebbles, bark mulch, sand, rock grit, mud ring, straw, snake plant, money plant, tulsi, aloe, cactus pad, growbag |

- **61 unique textures referenced** across 324 recipes (reuse is deliberate —
  `samples/bark_neem_a` shared by 44 recipes, `terracotta_a` by 43 — material batching).
- 0 unused textures. One AI texture (`terracotta_a`) came out E-FLAT blank on the
  first generation and was regenerated with a new seed → passed.
- Rate-limit notes: the 24-job batch auto-paced itself (flash 12 RPM → fell back to
  flux on 429s exactly as designed). All textures 64px. SVG sources preserved in
  `research/qa/part1-vegetation/svg/` (33 files) for future editing.

## Visual QA evidence — `research/qa/part1-vegetation/`

68 screenshots total (26 walkthrough + 42 final). Highlights (pixel-verified):
- **w6-gulmohar-day**: flame canopy confirmed — 4,375 deep-orange pixels; the
  color pop reads exactly like May C-Scheme.
- **w6-neem-day/golden/night/lod2**: full lighting battery; LOD2 keeps the
  umbrella silhouette.
- **batch-16 views** (`w6-batch16*.png`): 16 instanced trees/tulsi-chowkis at
  59-65 fps with 6-8 draw calls — batching works with alphaTest cards.
- DAY/GOLDEN/NIGHT × LOD0/LOD2 covered for trees, chowkis, ensembles, shrubs.
- `capture-stats.json` + `pixel-qa.json` carry the per-shot render stats.

## Species fidelity notes (real references, in `notes` fields of every recipe)

All families reference real Jaipur vegetation with real dimensions: neem (the
default street tree), peepal with aerial-root tubes + red kalawa thread,
gulmohar's April-June bloom cycle, amaltas May cascades, kikar thorn scrubs of
the Aravalli fringe, pilkhan — the huge bazaar shade tree, champa and bael at
Shiv shrines, tulsi vrindavan chowkis (3 material traditions), the JDA
plantation-guard saplings, dung-cake stacks and fodder bundles of the rural
belt, marigold torans and kundas at temple approaches, rooftop grow-bag culture,
and the dusty-not-rainforest palette throughout.

## Bugs found in shared tools/spec (reported, not fixed)

1. **`build_lods.py` would generate non-ascending lathe profiles** — the
   auto-LOD `halve_seg` path keeps profiles, but QA then warns W-profile-y-ascending
   on generated LODs for any pot with a rim that dips (our gold-standard pot
   shapes all do). Did not block us (we hand-author LODs), but Part-2 pot authors
   using auto-LODs on rimmed lathe pots will hit the same warnings.
2. **`qa_objects.py` bbox check vs floating geometry**: QA happily passes
   geometry that FLOATS above y=0 (e.g. a lathe whose profile starts at y>0) —
   the pivot convention "bbox bottom = geometry bottom" is checked only for
   overshoot BELOW, not for float-above. We wrote `scripts/w6_fit_bbox.py`
   (bidirectional lift, idempotent, union-over-all-LODs) as our category-local
   tool; the orchestrator may want the same lift check in qa_objects.py.
3. **Minor**: `docs/PART1-OBJECT-SPEC.md` §3 says `cone` tris `seg` (implying
   base cap counted separately) — the interpreter/QA counts `seg + seg` when
   capped (default), which matches, but a one-word "(+seg if capped)" would save
   authors a double-check.

## Files touched (all inside exclusive scope)

- `public/assets/objects/catalog/vegetation/*.json` — 324 recipes (new)
- `public/assets/objects/tex/vegetation/*.png` — 57 textures (new)
- `public/assets/objects/index.json` — regenerated by build_index.py (shared, tool-written)
- `research/qa/part1-vegetation/` — PLAN.md, SVG sources (33), capture_w6.mjs,
  shot lists, 68 screenshots, capture-stats.json, pixel-qa.json, this report copy
- `scripts/w6_*.py` (repo `scripts/`, W6-prefixed, additive only) — 11 generator/QA scripts:
  w6_gen_cutouts.py, w6_tex_jobs.json (+w6_tex_job2.json), w6_build_recipes{,_b,_c,_de,_f,_g,_h,_i,_j,_k,_l}.py,
  w6_fit_bbox.py, w6_pixel_qa.py, w6_stats.py

**No file outside the W6 scope was modified. `src/**`, `tools/**`, docs, samples,
package.json untouched.**
