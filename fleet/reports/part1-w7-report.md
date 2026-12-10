# PART 1 — W7 REPORT: Furniture — Living & Bedroom (300 objects)

**Agent:** W7 (GLM) · **Branch:** `part1/w7` · **Category:** `furniture` (exclusive) · **Baseline:** v0.16.0

---

## 1. Gates checklist (all green)

| Gate | Command | Result |
| --- | --- | --- |
| Recipe QA | `npm run objects:qa -- --category furniture` | **PASS — 300 objects, 0 errors, 0 warnings** |
| Texture QA | `npm run tex:qa -- --category furniture` | **PASS — 24 files, 0 errors, 0 warnings** |
| Auto-LOD | `python3 tools/objects/build_lods.py --category furniture` | 0 updated — all 300 ship hand-authored lod1/lod2 |
| Index | `python3 tools/objects/build_index.py` | OK — index.json regenerated (300 furniture ids) |
| TypeScript | `npx tsc --noEmit` | **0 errors** |
| Production build | `npm run build` | **success** (routes: /, /objectlab) |

Note: repo-wide `tex:qa` shows 2 pre-existing W-128 warnings on `samples/shop_sign*.png` (gold-standard
samples, locked for W7 — not touched, not mine).

## 2. Object count by family (300 total)

| family | n | family | n | family | n |
| --- | --- | --- | --- | --- | --- |
| tables (dining/study/tea/side/bajot/console/nest/bar/kids/trolley) | 42 | beds (wood/steel/hydraulic/bunk/khaat/charpai/brass/divan/headboards/cots/palna/loft/four-poster) | 38 | chairs (monoblock ×8/dining/office/folding/cane/rocking/armchairs/exam) | 32 |
| sofas (fabric/leather/L-shape/cum-bed) | 20 | stools (wood/plastic/steel/mora/pata/chowki) | 19 | bedding (mattresses/pillows/bolsters/razai/gadda) | 18 |
| shelves (book/books-filled/wall/hutch) | 15 | carpets & rugs (dhurrie/wool/jaipur-gul/chataai/jute) | 10 | steel almirahs (Godrej-style) | 9 |
| diwans (plain/cushion/pallet/bolster/rail) | 9 | trunks (steel multi-lock/dome/college/wood) | 8 | wardrobes (2/3/4-door/mirror/open/carved/loft) | 7 |
| baskets (laundry/waste/cane) | 6 | shoe racks (closed/steps/bench/wall/steel) | 6 | benches (hall/bedend/cane/settee) | 5 |
| curtains (panel/pair/door/sheer/cafe) | 5 | dressing (tables/stool) | 5 | mirrors (cheval/tripod/lean/wall) | 5 |
| TV cabinets | 5 | chests of drawers | 4 | cushions | 4 |
| office (cabinets/cupboard) | 4 | stands (clothes/umbrella) | 4 | plastic storage + underbed | 4 |
| sideboards | 3 | utility (ladder/drying/step-stool) | 3 | bean bags | 2 |
| crockery units | 2 | jali/fabric room dividers | 2 | jhula hanging swings | 2 |
| magazine rack | 1 | bed tray | 1 | | |

## 3. Triangle stats (exact interpreter-mirror counts)

| LOD | average | max | budget (default 350/140/60 · detail 1200/450/180) |
| --- | --- | --- | --- |
| LOD0 | **162** | 684 (`furniture.bed.brass.a`, class:detail) | all within class budgets |
| LOD1 | **53** | 152 (detail class) | all within |
| LOD2 | **23** | 60 | all within |

**Class mix:** 278 `class:default` (93%) · 22 `class:detail` (7%: L-sofas, office chairs, bunks,
khaat LOD-dense pieces, brass/four-poster beds, baby cot, palna, jhula, crockery units, rocking
loveseat, divider) · 0 hero · 0 vegetation. Detail justification is in each recipe's `notes`.

## 4. Textures — 24 new in `tex/furniture/` (+8 reused `samples/*`)

**Method split:**
- **SVG (8, free/deterministic):** mattress ticking stripes, book-rows (one SVG row per shelf via
  UV offsets), dhurrie stripe bands, dhurrie diamond lattice, charpai rope weave (red/blue diagonal
  interlace), tufted diamond with buttons, formica speckle, Jaipur gul carpet medallion. Generator
  script kept at `research/qa/part1-furniture/svg/make_svgs.py` (seeded, seamless-tile by design).
- **Pollinations AI (16):** teak_aged, rosewood_polish, leatherette (regenerated to a light tan base
  so color variants tint correctly), cane webbing, Makrana marble, metal scuff (almirah paint),
  mattress quilting, bedsheet floral (Sanganeri print), razai block-print, wool carpet pile, curtain
  folds, jute weave, velvet (regenerated ivory for tinting), brass patina, wicker, plywood.
  Manifest with prompts+seeds: `tools/textures/.cache/manifest.jsonl` (seeds 4701–4716, logged).
  2 textures regenerated once each after visual QA (velvet/leatherette came out too dark for the
  tint-multiply variant system — documented lesson).
- **Reused from gold samples (8):** teak_panel_a/b, fabric_weave_a, paint_worn_a, rust_metal_a,
  plastic_worn_a, steel_brush_a, jaali_lattice_cutout (room divider), miniature_painting_a.

**Rate limits:** flash bucket hit 429 twice mid-batch; the tool auto-fell back to flux.2-klein-4b
(6 of 16 finals generated on flux) — zero manual intervention, zero failed jobs. All finals 64px
pow-2, all < 12KB.

## 5. Visual QA evidence (in `research/qa/part1-furniture/`)

17 named hero screenshots + full contact sheet:
`hero-khaat-day`, `hero-almirah-golden`, `hero-lshape-night`, `hero-monoblock-day`,
`hero-dressed-bed-golden`, `hero-wardrobe-day`, `hero-jhula-golden`, `hero-dining-night`,
`hero-mora-day`, `hero-diwan-golden`, `hero-carpet-day`, `hero-brass-bed-golden`,
`lod2-khaat`, `lod2-almirah`, `batch16-khaat`, `batch16-almirah`, `batch16-monoblock`
+ `screenshots-contact-sheet.jpg` (45 hero shots incl. DAY/GOLDEN/NIGHT × LOD0 and LOD2 silhouettes
and three 16-instance batch views). Working shots (contact sheets b/c/v/z/q/r + per-fix verifications)
remain in `shots/`.

**Process:** every family batch was screenshotted in `/objectlab` (SwiftShader WebGL, same flags as
the repo's capture pattern) and reviewed via vision model + geometry assertions; 3 fix rounds
caught and fixed: cane round-back wrap-around (lathe→3-panel arc), divan mattress floating 17cm,
stool legs/posts not reaching seats, rolled-mattress orientation, cushion interpenetration,
crossing umbrella-stand slats, dressing-mirror struts, magazine-rack rebuild, cheval foot-bar
rotation bug, plus bbox-union hardening in the generator (LODs must fit the declared bbox — the
QA gate caught this first, the generator now enforces it).

## 6. Authoring approach (reviewable)

All 300 recipes are generated by a parametric python framework committed to
`research/qa/part1-furniture/gen/` (9 family modules + `common.py` + `generate_all.py`):
- bbox is COMPUTED from the exact union AABB of parts+lod1+lod2 (same math as `qa_objects.py`),
  rounded UP to whole cm — bboxes are honest by construction (0 bbox errors across 300 objects).
- triangle budgets asserted at generation time (fail-loud);
- every object ships hand-authored silhouette-preserving LOD1/LOD2 (auto-LOD used for nothing);
- every object has 3–6 color variants from the real Jaipur palette, real-world reference +
  dimensions in `notes`, fresh + weathered variants across families (sun-faded monoblock, rusted
  almirah, weathered khaat/charpai, aged brass bed, chipped steel beds/trunks).

## 7. Bugs found in shared tools/spec (reported, not fixed)

1. `tools/objects/build_lods.py` LOD2 budget-drop keeps the LARGEST part even when a smaller part
   carries the silhouette (e.g. sofa legs) — not hit by W7 since all LODs are hand-authored, but
   agents relying on auto-LOD may get floating sofas at LOD2. Suggest: keep the lowest-y part
   always.
2. `docs/PART1-OBJECT-SPEC.md` §2 does not explicitly state that lod1/lod2 geometry must also fit
   the declared bbox — `qa_objects.py` enforces it (correctly), but the spec text only says
   "geometry MUST fit inside this box" under `parts`. One clarifying sentence would prevent
   agent churn.
3. (Minor) `tools/textures/pollinations.py` logged model names in the manifest with a truncated
   first char for some flash entries ("icrosoft/mai-image-2.7-flash") — cosmetic manifest bug.

## 8. PR contents

- `public/assets/objects/catalog/furniture/*.json` — 300 recipes (id prefix `furniture.`)
- `public/assets/objects/tex/furniture/*.png` — 24 textures (64px pow-2)
- `research/qa/part1-furniture/` — generator, SVG sources, capture/QA scripts, screenshots, this report's evidence
- `fleet/reports/part1-w7-report.md` — this file

**No files outside W7's exclusive scope were modified** (`src/**`, `tools/**`, `docs/**`,
`public/world/**`, other categories, shared markdowns: untouched).
