# Part 1 — Work Order 6: `vegetation` (Vegetation & Nature) — 394 Objects

## 1. Gates Checklist

- [x] **`npm run objects:qa`** — **PASS**: `vegetation: 394 objects, 0 errors, 0 warnings` (`408 recipes — PASS (0 errors), 0 warning(s)`)
- [x] **`npm run tex:qa`** — **PASS**: `vegetation: 46 files, 0 errors, 0 warnings` (catalog summary: `63 file(s), 0 errors, 2 warning(s)` — the 2 warnings are baseline `samples/shop_sign*.png` 128px maps)
- [x] **`python3 tools/objects/build_index.py`** — **PASS**: `samples: 14 objects`, `vegetation: 394 objects` (408 total; `public/assets/objects/index.json` left uncommitted to avoid 22-way merge conflicts and stay strictly under the 200 KB file cap — see §6)
- [x] **`npx tsc --noEmit`** — **PASS**: 0 errors
- [x] **`npm run build`** — **PASS**: `Compiled successfully in 179ms`, `Finished TypeScript in 2.2s`, `Generating static pages (5/5)`
- [x] **`/objectlab` visual QA** — **PASS**: 14 screenshots captured under `DAY` / `GOLDEN` / `NIGHT` × `LOD0` / `LOD1` / `LOD2` + `batch=16` instanced stress test in `research/qa/part1-vegetation/` (all compressed to 51–88 KB, strictly < 200 KB)

---

## 2. Object Count by Family (Total: 394 Objects)

| Group | Family (`id` prefix) | Count | Highlights & Coverage |
|---|---|---:|---|
| **Trees** | `vegetation.tree.*` | **102** | Neem (8, incl. whitewashed & dry), Peepal (7, incl. `hero` sacred chabutra + 10 aerial roots), Kikar/Babul (6), Gulmohar (6, incl. `hero` flaming boulevard), Amaltas (5, yellow cascades), Sheesham (5), Mango (5), Jamun (5), Palm (8, single/twin/triple/bottle/curved), Date Palm (6, fruiting/oasis), Silver Oak (5), Eucalyptus (5), Pilkhan (5, incl. `hero` heritage), Arjuna (5), Dead & Storm-Broken (10), Roadside Pruned / Lollipop / Wire-Notched / Ashoka (11) |
| **Pots & Planters** | `vegetation.potted.*` | **58** | Money plant (hanging/moss pole/ceramic/plastic), snake plant, aloe, areca palm, hibiscus, chandni, crotons, roses, marigold, bougainvillea, mogra, curry leaf, mint, chilli, lemongrass, ficus bonsai, jade, geraniums, petunias, ferns, window boxes & civic troughs |
| | `vegetation.pot.*` | **21** | Empty terracotta (8 shapes incl. aged/wet-stained/ribbed/stacked), glazed ceramic (5), plastic (4), fabric grow bags (4 incl. trio) |
| | `vegetation.planter.*` | **11** | Cement (round/square/hex/trough), Jaipur sandstone (pedestal/trough), hanging baskets (coir/bamboo), window boxes (cement/iron/terracotta) |
| | `vegetation.tulsi.*` | **6** | Holy basil Vrindavan pedestals — carved Jaipur sandstone `hero` with diya niche & finials, chuna brick, terracotta classic, octagonal painted, tiled modern, simple gamla |
| **Shrubs & Hedges** | `vegetation.bush.*` | **18** | Untrimmed/dusty/thorny/ber scrub, flowering shrubs (hibiscus, chandni, oleander, rose, ixora, marigold), lantana clusters (3) |
| | `vegetation.hedge.*` | **16** | Modular 1m & 2m straight (low/med/tall), corners (3), endcaps (2), T-junction, stepped, flowering top, topiary cube & sphere |
| | `vegetation.bamboo.*` | **9** | Green (young/tall/screen), dry, golden, dwarf, arching, mixed clump, cut culms |
| | `vegetation.bougainvillea.*` | **8** | Arch trellis, wall climber, balcony spill, dry-wall drape, hedge screen, sprawling, compact, standard tree |
| | `vegetation.cactus.*` | **8** | Prickly pear (single/cluster/flowering), Rajasthani thor/Euphorbia (single/cluster/hedge), barrel cactus (small/cluster) |
| | `vegetation.banana.*` | **6** | Young, roadside, fruiting, dwarf, twin, multi-stem grove |
| | `vegetation.sugarcane.*` | **5** | Small 1m, dense 2m, tall mature, harvested stubble, tied bundle |
| | `vegetation.agave.*` | **4** | Small, large, variegated, flowering stalk |
| | `vegetation.aloe.*` | **2** | Clump, large rosette |
| **Ground Cover** | `vegetation.flowerbed.*` | **17** | Marigold rows (1m/2m/corner/circle/stepped), rose beds (1m/2m/corner/circle), Jaipur palace sandstone beds (1m/2m), hibiscus, canna lily, lantana, petunia, sadabahar, herb white-stone |
| | `vegetation.grass.*` | **12** | Dry, green, mixed tufts & patches, monsoon lush, tall wild, trampled sparse, roadside strip |
| | `vegetation.weed.*` | **8** | Asphalt fissure, crack line 1m, crack corner, brick creeping, cobble cluster, wall-base strip, tall wildflower, dry dead weeds |
| | `vegetation.litter.*` | **8** | Gulmohar & amaltas petal carpets, neem circle, peepal drift, courtyard mat, kerb pile, swept heap, twigs & leaves |
| | `vegetation.moss.*` | **6** | Drain edge, tap puddle, wall drip, stone step, rock cap, shaded carpet |
| | `vegetation.creeper.*` | **4** | Ivy wall runner, morning glory, wedelia ground mat, dry vine tangle |
| | `vegetation.reed.*` | **4** | Sarkanda (green & dry), river reeds, fountain grass |
| **Nature & Street Props** | `vegetation.rock.*` | **20** | Aravalli quartzite boulders (0.5–3m crag/hillock/angular/rounded/mossy/split/twin), sandstone & retaining blocks, stacked cairn/border/rockery/sacred, stepping stones, rubble & stone clusters |
| | `vegetation.treeguard.*` | **13** | Wire mesh cylinders (galvanized/rusted/bent/tall), bamboo cages (cylinder/square/tripod/weathered), municipal iron, brick jali, rebar netting, cut oil drum, carved Jaipur sandstone jaali (`class:detail`) |
| | `vegetation.treebase.*` | **10** | Mud rings (small/med/large), whitewashed brick ring, concrete & iron-grate street pits, exposed roots (flare, buttress, pavement heave, bank tangle) |
| | `vegetation.mound.*` | **8** | Riverbed sand mounds (small/med/large), wet silt, red earth, gravel-sand mix, garden soil pile, compost heap |
| | `vegetation.pebble.*` | **5** | River patch, dusty gravel, kerb grit, cobble sand, white marble chips |
| | `vegetation.straw.*` | **5** | Bales (single/stack), traditional Rajasthani bonga stack, fodder heap, loose scatter |
| **TOTAL** | **27 families** | **394** | Every object has 4–5 Jaipur-calibrated color/wear variants & 3 LODs |

---

## 3. Triangle Stats & Class Mix

### Triangle Budgets (394 `vegetation` recipes)

| LOD | Average Tris | Max Tris | Notes |
|---|---:|---:|---|
| **LOD0** | **115.3** | **564** | Max is `vegetation.tree.peepal.sacred_hero` & `vegetation.tulsi.jaipur_sandstone_hero` (`class:hero`, budget 3000) |
| **LOD1** | **43.9** | **146** | Max is `vegetation.tree.pruned.twin_sphere` (`class:vegetation`, budget 300) |
| **LOD2** | **18.0** | **60** | Preserves species canopy silhouette (umbrella, dome, cascade, palm crown) for distant instancing |

### Class Mix

| Class | Count | Share | Justification |
|---|---:|---:|---|
| `default` | 247 | 62.7% | Pots, planters, hedges, flowerbeds, ground cover, rocks, tree guards, tree bases, mounds, straw |
| `vegetation` | 142 | 36.0% | Alpha-card trees, bushes, bougainvillea, bamboo, banana, sugarcane |
| `hero` | 4 | 1.0% | Justified in `notes`: `tree.peepal.sacred_hero` (chabutra + 10 aerial roots), `tree.gulmohar.boulevard_hero` (landmark flaming canopy), `tree.pilkhan.heritage_hero` (heritage avenue fig), `tulsi.jaipur_sandstone_hero` (carved Vrindavan with diya niche & finials) |
| `detail` | 1 | 0.3% | `treeguard.sandstone_jaali` (carved Jaipur sandstone 8-pointed star jaali panels) |

---

## 4. Textures (46 Total — All 64×64 PNG, 0.7–11.8 KB)

- **Method split:**
  - **22 SVG cutouts (`tools/textures/svg2png.py`)** — 100% crisp alpha (`RGBA+A`) for all foliage cards, blooms, fronds, grasses, weeds, wire mesh, and bamboo lattice (`*_cutout.png`). Zero AI transparency used.
  - **24 AI organic PBR materials (`tools/textures/pollinations.py`)** — seamless RGB tileable bark (neem/peepal/kikar/gulmohar/mango/eucalyptus/palm/bamboo/dry), terracotta (fresh/aged), glazed ceramic, Jaipur sandstone, cement, growbag fabric, Aravalli & river rock, soils, moss, leaf litter, dense hedge, dry straw, cactus skin, bamboo weave.
- **Visual QA & regeneration:** All 46 textures were inspected on a contact sheet; 6 initial AI textures (`bark_bamboo_a`, `bark_palm_a`, `growbag_fabric_a`, `rock_river_a`, `terracotta_aged_a`, `bark_gulmohar_a`) showed subtle framing borders/silhouettes and were regenerated full-bleed on `microsoft/mai-image-2.7-flash` and visually re-verified.
- **Rate-limit notes:** During the initial 24-job batch, `microsoft/mai-image-2.7-flash` returned HTTP 429 on 17/24 jobs and `pollinations.py` seamlessly fell back to `black-forest-labs/flux.2-klein-4b` (0 failed jobs). On the 6-job regeneration pass, all 6/6 succeeded directly on `flash`.

---

## 5. Visual QA Screenshots (14 Captured in `research/qa/part1-vegetation/`)

All 14 captures were rendered live in `/objectlab` via headless Chromium + SwiftShader WebGL and verified visually (tight bboxes, grounded connected geometry, alpha-cutout shadows, LOD2 silhouettes, and instanced batching):

| # | Screenshot | Object / Scenario | Lighting & LOD | Stats (HUD) |
|---:|---|---|---|---|
| 1 | `research/qa/part1-vegetation/01-gulmohar-day-lod0.png` | `vegetation.tree.gulmohar.boulevard_hero` (bbox on) | DAY · LOD0 | 67 FPS · 578 tris · 7 DC |
| 2 | `research/qa/part1-vegetation/02-gulmohar-golden-lod0.png` | `vegetation.tree.gulmohar.boulevard_hero` | GOLDEN · LOD0 | 98 FPS · 578 tris · 6 DC |
| 3 | `research/qa/part1-vegetation/03-gulmohar-lod2.png` | `vegetation.tree.gulmohar.boulevard_hero` (silhouette check) | DAY · LOD2 | 64 FPS · 42 tris · 6 DC |
| 4 | `research/qa/part1-vegetation/04-peepal-sacred-day.png` | `vegetation.tree.peepal.sacred_hero` (chabutra + aerial roots) | DAY · LOD0 | 56 FPS · 1,130 tris · 10 DC |
| 5 | `research/qa/part1-vegetation/05-amaltas-golden.png` | `vegetation.tree.amaltas.boulevard` (yellow cascades) | GOLDEN · LOD0 | 64 FPS · 402 tris · 6 DC |
| 6 | `research/qa/part1-vegetation/06-date-palm-golden.png` | `vegetation.tree.date_palm.fruiting` | GOLDEN · LOD0 | 63 FPS · 670 tris · 8 DC |
| 7 | `research/qa/part1-vegetation/07-neem-whitewash-night.png` | `vegetation.tree.neem.whitewashed` | NIGHT · LOD0 | 63 FPS · 506 tris · 10 DC |
| 8 | `research/qa/part1-vegetation/08-bougainvillea-arch-day.png` | `vegetation.bougainvillea.arch_trellis` | DAY · LOD0 | 61 FPS · 174 tris · 6 DC |
| 9 | `research/qa/part1-vegetation/09-tulsi-vrindavan-golden.png` | `vegetation.tulsi.jaipur_sandstone_hero` | GOLDEN · LOD0 | 62 FPS · 1,130 tris · 10 DC |
| 10 | `research/qa/part1-vegetation/10-banana-grove-day.png` | `vegetation.banana.grove` | DAY · LOD0 | 63 FPS · 262 tris · 8 DC |
| 11 | `research/qa/part1-vegetation/11-treeguard-sandstone-day.png` | `vegetation.treeguard.sandstone_jaali` | DAY · LOD0 | 62 FPS · 714 tris · 6 DC |
| 12 | `research/qa/part1-vegetation/12-marigold-bed-golden.png` | `vegetation.flowerbed.marigold_2m` | GOLDEN · LOD0 | 62 FPS · 90 tris · 8 DC |
| 13 | `research/qa/part1-vegetation/13-boulder-aravalli-day.png` | `vegetation.rock.boulder_hillock` | DAY · LOD0 | 55 FPS · 226 tris · 4 DC |
| 14 | `research/qa/part1-vegetation/14-batch16-neem-lod1.png` | `vegetation.tree.neem.mature` (`batch=16` instanced) | DAY · LOD1 | 52 FPS · 2,946 tris · 6 DC (16 inst) |

---

## 6. Notes & Findings on Shared Tools / Spec (Reported, Not Modified)

1. **`tools/objects/build_index.py` & `public/assets/objects/index.json` size (>200 KB):** Pretty-printing `index.json` (`indent=2`) grows the file to **208.5 KB** at 408 objects (exceeding the §9 200 KB per-file commit rule), and committing it from parallel work-order branches would create 22-way merge conflicts. We ran `build_index.py` as a gate (PASS) and left `index.json` clean in git for the orchestrator to regenerate after merging all 22 PRs. Switching `build_index.py` to compact JSON (`separators=(",", ":")`) or splitting per-category indexes may be worth considering once all 22 categories (~7,000+ objects) merge.
2. **Lathe profile `y` strictness in `qa_objects.py`:** `qa_objects.py` flags non-strictly-ascending `y` coordinates in `lathe` profiles (e.g., flat rims with identical `y` at two radii) as warnings. All our lathe profiles use `±0.002 m` monotonic steps and pass with 0 warnings.
3. **Baseline texture warnings:** `samples/shop_sign_a.png` and `samples/shop_sign_ai_a.png` emit `W-128` warnings in `npm run tex:qa` (untouched per §9). All 46 `vegetation/` textures are 64×64 with 0 errors and 0 warnings.
