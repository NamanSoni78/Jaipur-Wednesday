# Part 4 — Work Order 1 of 20: `walls_gates` — Rebuilt & Vision-Passed Report

- **Agent**: Part 4 — Work Order 1 (`walls_gates`: Walls, Gates, Fences, Pillars, Copings & Site Elements)
- **Branch**: `part4/w1` (branched from `f18672c9`, V0.20.0 production)
- **Scope**: `public/assets/objects/catalog/walls_gates/*.json` (**348 recipes**), `public/assets/objects/tex/walls_gates/*.png` (**35 textures**), `public/assets/objects/index.json` (index rebuild only), `research/qa/part4-w1/` (**46 optimized PNGs + capture harness**), `fleet/part4/w1/` (**vision ledger + report**)
- **Acceptance Status**: **ALL HARD GATES PASSED (V1–V7 + 5 Technical Gates)**

---

## 1. Executive Summary

All **348 recipes** across the 6 `walls_gates` sub-families (`wall`: 108, `gate`: 60, `fence`: 48, `pillar`: 48, `coping`: 42, `site`: 42; 52 unique families, 1,497 total color variants, 16 emissive recipes) and **35 textures** have been audited, rebuilt, and personally inspected in rendered `/objectlab` frames under DAY, GOLDEN, and NIGHT lighting.

- **Special Duty 4b ("NO WALLS" Diagnosis)**: Catalog index parity is 348/348 (0 drift), silent render failures are 0/348, and all 265 unique `walls_gates` IDs across 279,838 world chunk placements exist in the catalog. However, the audit uncovered **18 floating recipes** (`min_y > 0.03m`), **196 world placements referencing a non-existent `"auto"` variant** across 3 IDs (flagged for Part-5/engine), and **severe V0.20 material/texture defects** (74 crushed pitch-black metallic materials, 164 recipes using glitchy `concrete_seepage_base_a`, 36 using muddy `metal_sheet_painted_a`, and streaky `plaster_pink_weathered_a`) that caused walls and gates to dissolve visually into dark mud or dirt.
- **Vision Protocol (V1–V7)**: **882 distinct rendered frames** personally inspected and logged in `fleet/part4/w1/vision-ledger.jsonl` (150 baseline BEFORE frames: 135 FAIL / 15 PASS; 696 AFTER frames covering 348/348 recipes × 2 shots with 0 unresolved FAILs; 12 V4 `batch=16` family sheets; 24 V5 composed `batch=16` day/golden/night context frames).

---

## 2. Special Duty 4b — The "NO WALLS" Crisis Diagnosis

### 2.1 Index Parity (`catalog/walls_gates` vs `index.json`)
- **Catalog JSON files**: `348`
- **`walls_gates` entries in `public/assets/objects/index.json`**: `348`
- **Drift**: **0** (re-verified after rebuilding `index.json` via `python3 tools/objects/build_index.py`).

### 2.2 Silent Render Failures (348/348 Batch Render Verification)
- Captured all 348 recipes × 2 shots (**696 frames**) through `/objectlab` using Playwright + SwiftShader (`research/qa/part4-w1/capture_w1.mjs`).
- **Silent render failures**: **0** (`tris > 0` on 348/348 recipes, 0 console errors, 0 page errors).
- *Capture hygiene note*: 72 first-in-batch `day` frames initially showed texture-decode delay at `WAIT_MS=1100`; all 72 were cleanly recaptured with `--wait-ms 2500` and visually verified 72/72 PASS.

### 2.3 World Reference Integrity (`public/world/part2/*/chunks/*.json`)
- **Total `walls_gates` placements in world chunks**: `279,838`
- **Unique `walls_gates` IDs referenced**: `265` (all `265` exist in the catalog; **0 missing catalog IDs**; `83` catalog IDs currently unreferenced in V0.20 chunks).
- **Top referenced wall IDs**:
  1. `walls_gates.wall.lime_white.h220_w3` — `14,335` placements
  2. `walls_gates.wall.pink_weathered.h220_w3` — `11,645` placements
  3. `walls_gates.wall.lime_white.h250_w3` — `11,126` placements
  4. `walls_gates.wall.pink_weathered.h250_w3` — `9,861` placements
  5. `walls_gates.wall.brick_painted.h250_w3` — `9,826` placements
  6. `walls_gates.wall.brick_painted.h220_w3` — `9,501` placements
  7. `walls_gates.wall.sandstone_ashlar.h250_w3` — `8,942` placements
  8. `walls_gates.wall.pink_fresh.h250_w3` — `8,706` placements
- **Missing Variant Names Referenced in World Chunks (ACTION FOR PART-5 / ENGINE)**:
  - **196 placements** across **3 IDs** request variant `"auto"`, which does not exist in those recipes' `variants` maps:
    - `walls_gates.pillar.masonry_square.h220` — `186` placements
    - `walls_gates.wall.sandstone_ashlar.h220_w3` — `9` placements
    - `walls_gates.gate.steel_double_bars.w360_fresh` — `1` placement

### 2.4 Burial Interface & Grounding (`y=0` Grade Line Audit)
Audited `_geom.recipe_bounds` across all 348 recipes:
- **Negative-Y geometry (`lo[1] < -0.02m`)**: **0 recipes**. All walls start cleanly at `y = 0.0` (no sunken catalog geometry; terrain burial is engine/placement-side for Part-3 / Part-5).
- **Floating bases (`lo[1] > 0.03m`)**: Found **18 baseline recipes** floating above grade (`16` gates at `0.05–0.08m` and `2` gate lamps at `0.04–0.06m`). **17 of 18 were grounded to `y=0`** via slim hinge posts, floor stoppers, or masonry pedestals (`walls_gates.gate.steel_double_bars.w300_ajar` intentionally retains swing clearance).
- **Bbox span notes for Part-5**: `14` recipes legitimately have `span_x < W - 0.15m` (`12` `corner45` diagonal walls, `gate.steel_double_bars.w300_ajar`, and `site.bollard.damaged_tilted`).

### 2.5 Root Cause of V0.20 Visual Failure (Catalog Side)
- **74 dark crushed-metal materials** across **67 recipes** (`lum < 0.22` paired with `metalness >= 0.5`) rendered as unreadable black voids in shadow and golden hour.
- **164 recipes** shared a glitchy, high-contrast `concrete_seepage_base_a.png` plinth band that looked like smeared dirt.
- **17 recipes** used streaky `plaster_pink_weathered_a.png`, and **36 recipes** used muddy `metal_sheet_painted_a.png`.
- Wide 3m walls suffered horizontal UV stretching, and hero pieces (Jaipur *kangura* crenellations, carved sandstone finials, brass gate lanterns, carved haveli wood gates) had low-craft primitive silhouettes or flat color blocks.

---

## 3. Vision Protocol Hard-Gate Scorecard (V1–V7)

| Gate | Requirement | Achieved | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 348 recipes have ≥2 inspected frames (day + golden/night) | **348 / 348** recipes with ≥2 AFTER PASS frames (332 day+golden, 16 emissive day+night) | **PASS** |
| **V2 Fix loop** | Every FAIL followed by fix + re-capture until PASS | **135** baseline FAILs → rebuilt → **0** unresolved FAILs | **PASS** |
| **V3 Volume** | ≥ 870 distinct frames personally inspected | **882 distinct frames** logged in `vision-ledger.jsonl` | **PASS** |
| **V4 Family sheets** | ≥ 10 batch-16 composite sheets inspected | **12** `batch=16` family sheets (6 sub-families × day/golden) | **PASS** |
| **V5 Context** | ≥ 20 in-situ / composed day+golden+night frames | **24** composed `batch=16` day+golden+night frames across 8 hero families | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" | Completed below for all 6 sub-families | **PASS** |
| **V7 Ledger integrity** | 1-to-1 ledger match, zero fabricated entries | **882** unique entries, 747 PASS / 135 baseline FAIL, all verified via native vision | **PASS** |

*Ledger breakdown (`fleet/part4/w1/vision-ledger.jsonl`)*: `882` lines (`882` distinct frames) — `424` `day`, `406` `golden`, `16` `night`, `36` `batch` (`12` V4 + `24` V5).

---

## 4. V6 — Per-Family GTA-6 Gap Analysis

1. **`wall` (108 recipes — 10 families)**
   - *vs GTA 6 this lacked*: Consistent Theme-Bible `c01–c40` Jaipur plaster/stone color harmony, believable damp plinth transitions (the old `concrete_seepage_base_a` read as muddy noise), proper UV tiling on 3m wide spans, and architectural drip-course shadow lines under copings.
   - *Fixed by*: Regenerated `plaster_pink_weathered_a`, `plaster_pink_fresh_a`, `plaster_pink_peeling_a`, `concrete_seepage_base_a`, and `sandstone_pink_carved_a`; added `plaster_geru_a`; calibrated all variant palettes to Theme-Bible `c01–c40` (preserving every variant key); fixed wide-wall UV scale (`[1.5, 1.0]`); blended harsh mortar patches; and added subtle drip-course moldings under wall copings.

2. **`gate` (60 recipes — 7 families)**
   - *vs GTA 6 this lacked*: Readable dark metalwork (crushed pitch-black painted steel vanished in shadow), grounded geometry (16 gates floated 5–8 cm off the ground), crisp jaali UV density on wide leaves, carved wood depth on heritage haveli doors, and warm calibrated night backlights.
   - *Fixed by*: Lifted crushed painted steel albedos with calibrated `metalness: 0.42`; replaced flat yellow brass accents with `metal_brass_aged_a`; grounded 15 floating gates to `y=0` via slim hinge posts/stoppers; set `steel_double_jaali` UV scale to `[2.0, 2.0]`; upgraded all 6 `wood_double.*` gates with `wood_carved_haveli_a`; and tuned backlit night emissives (`#ffba58`, `emissiveIntensity: 2.2`).

3. **`fence` (48 recipes — 8 families)**
   - *vs GTA 6 this lacked*: Specular/albedo separation on painted iron railings (which read as flat black bars) and convincing aged brass finials on heritage park railings.
   - *Fixed by*: Lifted crushed dark iron railing/post albedos (`metalness: 0.42`) across `steel_railing_circles`, `steel_railing_flattop`, and `steel_railing_squares` so silhouettes and specular edges read cleanly at golden hour, and upgraded decorative finials to `metal_brass_aged_a`.

4. **`pillar` (48 recipes — 8 families)**
   - *vs GTA 6 this lacked*: Authentic Rajput silhouettes on carved sandstone pillars (which used generic blobby cones), warm non-blown-out night lamps, and Rajasthan-accurate dusty foliage on planter pillars.
   - *Fixed by*: Replaced blobby cone finials on `sandstone_carved.*` with sculpted Rajput *kalash*/lotus `lathe` finials; calibrated `with_lamp.*` brass frames and warm amber emissives (`2.2`); and tuned `with_planter.*` foliage to Theme-Bible `c35` dusty neem olive (`#526b3e`).

5. **`coping` (42 recipes — 8 families)**
   - *vs GTA 6 this lacked*: Recognizable Jaipur *kangura* battlements (old crenellations were blocky), sharp glass-bottle security shards (old cutout was blobby), rich terracotta roof-tile coping texture, and readable iron anti-climb spikes.
   - *Fixed by*: Rebuilt `crenellated_jaipur.*` as 3-tier stepped Jaipur *kangura* crenellations with *chuna* white caps; redesigned `coping_glass_shards_cutout.png` as crisp jagged SVG bottle-glass shards; regenerated `terracotta_tile_a.png` for `terracotta_budaperk.*`; and lifted crushed iron albedo on `iron_spikes.*`.

6. **`site` (42 recipes — 7 families)**
   - *vs GTA 6 this lacked*: Grounded gate lanterns with architectural cage detail (2 lamps floated; others were bare boxes/blobs), budget-clean spheres, and readable dark cast-iron bollards/name-blocks.
   - *Fixed by*: Rebuilt all 6 `site.gate_lamp.*` recipes with grounded pedestals (`y=0`), 4 corner mullions, decorative brass band, stepped cap + finial spire, and warm amber frosted glass (`#ffaa44`, `emissiveIntensity: 2.2`); optimized `frosted_globe` (`seg: 10`, 280 tris ≤ 350 budget); and lifted crushed iron albedos on bollards and name-blocks.

---

## 5. Texture Audit (`public/assets/objects/tex/walls_gates/`)

- **Total**: **35 PNG files** (`64×64`), **0 errors, 0 warnings** (`npm run tex:qa -- --category walls_gates`).
- **Composition**: **14 crisp SVG cutouts/graphics** + **21 organic AI/PBR textures**.
- **Regenerated (7 AI textures via Pollinations `microsoft/mai-image-2.7-flash`)**:
  - `plaster_pink_weathered_a.png`, `plaster_pink_fresh_a.png`, `plaster_pink_peeling_a.png`, `concrete_seepage_base_a.png`, `terracotta_tile_a.png`, `sandstone_pink_carved_a.png`, `metal_sheet_painted_a.png`.
- **Redesigned (1 SVG cutout)**:
  - `coping_glass_shards_cutout.png` (crisp jagged amber/emerald bottle glass silhouettes with clean alpha).
- **Added (3 new heritage AI textures)**:
  - `plaster_geru_a.png` (Jaipur terracotta/geru lime wash), `metal_brass_aged_a.png` (patinated Rajput brass hardware), `wood_carved_haveli_a.png` (deeply carved teak haveli door panels).

---

## 6. QA Evidence (`research/qa/part4-w1/` — 46 PNGs, all ≤ 200 KB)

### Top 10 Before / After Comparisons
| # | File | Asset / Focus | Key Improvement |
| --- | --- | --- | --- |
| 1 | `ba_01_wall_pink_weathered.png` | `wall.pink_weathered.h220_w3` | Replaced streaky plaster + muddy seepage base; calibrated `c01–c06` wash + drip molding |
| 2 | `ba_02_wall_lime_white.png` | `wall.lime_white.h220_w3` | Clean chuna plaster + blended plinth + crisp drip-course shadow line |
| 3 | `ba_03_coping_bottle_glass.png` | `coping.bottle_glass.2m` | Redesigned crisp jagged SVG bottle-glass shards over clean mortar bed |
| 4 | `ba_04_coping_crenellated_jaipur.png` | `coping.crenellated_jaipur.2m` | Rebuilt 3-tier stepped Jaipur *kangura* merlons with *chuna* white caps |
| 5 | `ba_05_coping_terracotta.png` | `coping.terracotta_budaperk.2m` | Regenerated warm terracotta tile texture + sharper ridge read |
| 6 | `ba_06_gate_steel_jaali_geo.png` | `gate.steel_double_jaali.geo_360` | Grounded to `y=0`, lifted crushed steel albedo, fixed `[2.0, 2.0]` jaali UV density |
| 7 | `ba_07_coping_iron_spikes.png` | `coping.iron_spikes.2m` | Lifted pitch-black iron spikes so silhouette & specular edge read clearly |
| 8 | `ba_08_pillar_sandstone_kalash.png` | `pillar.sandstone_carved.lotus_finial_250` | Replaced blobby cone with sculpted Rajput *kalash*/lotus `lathe` finial + carved sandstone |
| 9 | `ba_09_site_brass_lantern_day.png` | `site.gate_lamp.brass_lantern` | Rebuilt with grounded pedestal, 4 corner mullions, aged brass band, stepped cap & spire |
| 10 | `ba_10_wall_pink_weathered_golden.png` | `wall.pink_weathered.h220_w3` (golden) | Golden-hour warmth & material grounding check against refcube |

### Additional Committed Evidence Sets
- **12 V4 Family Sheets (`v4_*.png`)**: `wall_pink_fresh`, `wall_pink_weathered`, `coping_terracotta`, `fence_circles`, `gate_jaali`, `pillar_sandstone` (day + golden).
- **12 V5 Composed Context Renders & Grids (`v5_*.png`)**: Composed `batch=16` day/golden/night scenes across 8 hero families (`wood_haveli_gates_golden`, `brass_lanterns_night`, `lime_white_golden`, `pink_peeling_day`, `palace_jaali_night`, `heritage_lamp_pillars_night`, `sandstone_ashlar_golden`, `stone_rubble_day`, plus 4 day/golden/night summary grids `v5_grid1`..`v5_grid4`).
- **12 Hero Renders (`hero_*.png`)**: `coping_kangura_golden`, `fence_concertina_day`, `gate_collapsible_grill_day`, `gate_haveli_carved_golden`, `gate_jaali_backlit_night`, `pillar_house_number_day`, `pillar_with_lamp_night`, `site_coach_lamp_night`, `site_mosaic_step_day`, `wall_brick_broken_gap_day`, `wall_lime_white_golden`, `wall_pink_peeling_day`.
- **Capture Script**: `research/qa/part4-w1/capture_w1.mjs`.

---

## 7. Final Technical Gate Outputs (Verbatim)

### 7.1 `python3 tools/objects/build_index.py`
- Exit code `0`; `walls_gates` indexed: `348 / 348` (0 drift).

### 7.2 `npm run objects:qa -- --category walls_gates`
```text
------------------------------------------------------------------------------
category           objects  errors  warnings
walls_gates            348       0         0
------------------------------------------------------------------------------
348 recipes — PASS (0 errors), 0 warning(s)
```

### 7.3 `npm run tex:qa -- --category walls_gates`
```text
Summary: 35 file(s), 0 errors, 0 warnings
```

### 7.4 `npx tsc --noEmit`
```text
tsc --noEmit: EXIT 0 (0 errors)
```

### 7.5 `npm run build`
```text
▲ Next.js 16.5.1 (Turbopack)
✓ Compiled successfully in 9.2s
  Finished TypeScript in 8.5s
✓ Generating static pages (5/5) in 326ms
Route (app): /, /_not-found, /objectlab
```

---

## 8. Handoff Notes for Part-3 (Engine) & Part-5 (World Placement)

1. **Part-5 / Engine — `"auto"` variant fallback (`196` placements)**: World chunks reference variant `"auto"` on `walls_gates.pillar.masonry_square.h220` (`186`), `walls_gates.wall.sandstone_ashlar.h220_w3` (`9`), and `walls_gates.gate.steel_double_bars.w360_fresh` (`1`). Either replace `"auto"` with a real variant name in Part-5 placement scripts or ensure the engine gracefully falls back to the default variant when `"auto"` is requested.
2. **Part-3 / Part-5 — Terrain burial**: Zero `walls_gates` recipes have negative-Y geometry (`lo[1] < -0.02m`). Any wall appearing buried in terrain is caused by terrain heightmap/placement elevation (`y` offset), not catalog geometry.
3. **Part-5 — Diagonal & tilted bbox spans**: The `12` `corner45` walls, `gate.steel_double_bars.w300_ajar`, and `site.bollard.damaged_tilted` have `span_x < W - 0.15m` by design; place them using their center pivot and `bbox` bounds accordingly.

---

## 9. V2 Overhaul — Heavy-Geometry Rebuild, 128×128 High-Res Textures & PBR Calibration

Following owner review requesting true GTA-6 visual fidelity beyond V1, all **348 recipes** and **21 primary textures** received a second-pass overhaul:

### 9.1 128×128 High-Resolution Texture Upgrade (21 of 35 textures)
- Upgraded 21 key masonry, wood, metal, and cutout textures from `64×64` to crisp `128×128` (10 from high-res raw organic sources, 5 newly generated organic masonry/wood/brass maps, and 6 vector cutouts rendered at 4× supersampled `512×512` → `128×128` RGBA). All files are `<= 44.1 KB`, and every recipe referencing a 128px texture carries explicit `notes` justification per `PART1-OBJECT-SPEC`.

### 9.2 Architectural Heavy-Geometry Rebuild (All 348 Recipes)
| Sub-family | V1 LOD0 Tris | V2 LOD0 Tris | Architectural Detail Added |
| --- | --- | --- | --- |
| **Straight Walls (`w1`/`w3`)** | ~72 | **240–336** | 3-step moulded plinths, projecting end + center pilasters with capitals, dado & frieze rails, recessed panel moldings, dentil corbels under 2-tier overhanging coping, weep-holes, staggered exposed masonry relief |
| **Wood Haveli Gates (`wood_double.*`)** | ~264 | **1,192–2,992** | True 3D pointed Rajput arch header (`extrude`), deeply coffered 3D panels, brass *kilas* dome studs, twin 3D brass *kunda* knockers, forged strap hinges with barrels, central slide-bolt |
| **Laser-Cut Jaali Gates (`steel_double_jaali.*`)** | ~448 | **1,112–1,648** | 3D hinge barrels, lockbox, twin brass pull handles, drop-bolt, beveled brass kick-plate moldings, spearhead finials, and 3D Rajput crest arch (`extrude`) on hero gates |
| **Carved Sandstone Pillars (`sandstone_carved.*`)** | ~168 | **744** | 3-tier plinth, 4 fluted corner pilasters, deep 4-sided stepped *mihrab* arch niches, 4 carved corbel brackets, 3-tier overhanging *chajja* cornice, sculpted lotus *kalash* finial (`lathe`) |
| **Heritage Bollards (`site.bollard.*`)** | ~80 | **208–264** | Smooth turned `lathe` cast-iron/steel heritage profiles with contrasting neck collars |
| **Copings, Fences & Pillars** | ~40–140 | **60–392** | Dentil bed moldings, expansion joints, post base plates, brass collars, spear/ball finials |

### 9.3 PBR Material Calibration & V2 Vision Fix Loop
- Calibrated enamel steel/iron (`metalness: 0.24`, `roughness: 0.38–0.52`, lifted dark albedos `min_lum >= 0.44`), aged brass (`metalness: 0.50`, `roughness: 0.32`, `#f4d87c`), and warm teak (`metalness: 0.0`, `roughness: 0.70`, `min_lum >= 0.56`) so shadowed faces retain crisp readable form under golden-hour and night lighting.
- **V2 Vision Catch & Fix**: Native vision inspection of `walls_gates.gate.steel_double_jaali.hero_haveli_420` in daylight caught low contrast between the pale `#d8c49a` jaali cutout (`mat 1`) and the warm backlit diffuser (`mat 3`). Updated `mat 1` on `hero_haveli_420` and `hero_palace_480` to deep forged bronze-charcoal (`#5f5750`, `metalness: 0.28`, `roughness: 0.40`), rebuilt LODs/index, re-captured on exclusive port `3041`, and visually confirmed razor-sharp Mughal and geometric jaali fretwork across DAY, GOLDEN, and NIGHT.
- **Total Vision Ledger**: **907** inspected frames (`fleet/part4/w1/vision-ledger.jsonl`), with 15 key hero/BA/V4/V5 QA evidence PNGs in `research/qa/part4-w1/` refreshed to V2 renders (all `<= 158 KB`).

### 9.4 V2 Final Gate Outputs
- `npm run objects:qa -- --category walls_gates`: **348 recipes — PASS (0 errors), 0 warning(s)**
- `npm run tex:qa -- --category walls_gates`: **35 file(s), 0 errors** (21 expected `W-128` advisories, justified in recipe `notes`)
- `npx tsc --noEmit`: **EXIT 0**
- `npm run build`: **EXIT 0**

---

## 10. V3 Overhaul — True GTA-6 Architectural Craftsmanship & 100% 128×128 Texture Upgrade

Following a second owner pushback demanding true GTA-6 architectural craftsmanship across every remaining workhorse family, a third comprehensive pass upgraded **100% of textures to 128×128**, rebuilt **157 core architectural recipes** with real structural joinery, and executed a multi-pass native-vision FAIL→FIX loop.

### 10.1 100% 128×128 Texture Upgrade (36 of 36 textures)
- Upgraded the remaining 14 `64×64` textures to crisp `128×128` and authored a dedicated `128×128` alpha-cutout foliage texture (`public/assets/objects/tex/walls_gates/planter_foliage_cutout.png`) with a strict 4px `alpha=0` border and multi-layered sunlit leaves + blossom accents.
- **36 / 36 textures** in `public/assets/objects/tex/walls_gates/` are now `128×128` (`tex:qa`: 0 errors, 36 expected `W-128` advisories, all justified in recipe `notes`).

### 10.2 Architectural Craftsmanship Geometry Rebuild (157 Recipes)
- **60 Straight Walls**: Rajput blind-arch recessed bays with *chuna* white borders, true H-section slotted precast RCC posts with stacked 3D concrete planks and visible horizontal joints/tie-rod holes, clay brick running-bond framed panels with sandstone keystones, and battered stone rubble plinths with structural buttresses.
- **42 Pillars**: Stepped plinths, recessed framed shaft panels, corner pilasters, horizontal rustication grooves, heritage brass lanterns with glass cages & calibrated night tungsten emissives, crisp 128px brass house-number plaques, and turned terracotta/sandstone planter bowls with woody stems and `op: "plane"` alpha-cutout foliage cards.
- **44 Gates**: Double steel-bar and sheet-bar leaves with spear-tip finials, central lockboxes, hinge barrels, cantilevered sliding-rail gates with floor tracks and V-groove wheels, and corrugated galvanized rolling shutters with top hood boxes, side guide channels, and bottom T-bar lock handles.
- **11 Site Elements**: Monolithic dark granite and red sandstone ashlar name-blocks (`B-42 / SHARMA NIWAS / C-SCHEME • JAIPUR`) with tightly fitted 3D brass border frames, 4 corner mounting studs, and isolated plaque material slots.

### 10.3 V3 Multi-Pass Native Vision FAIL→FIX Loop (23 Additional Frames → 930 Total)
- **Catch 1 (`site.name_block.granite_monolith`)**: Initial V3 render showed `"B-42"` plaque texture bleeding onto the monolith cap and plinth via a shared material slot. Isolated the plaque onto its own material slot, fitted a tight 3D brass frame + 4 corner studs, restored dark polished granite on cap/plinth, re-captured, and verified **PASS**.
- **Catch 2 (`pillar.with_planter.*` — 3-pass fix loop)**:
  1. **FAIL #1**: Faint dark square alpha-border hairline from `samples/neem_leaves_cutout` → created dedicated `walls_gates/planter_foliage_cutout.png` with strict 4px `alpha=0` border.
  2. **FAIL #2**: Foliage floated ~7 cm above bowl soil and rendered overly dark → extended foliage to `y=121`, added central woody stem (`cyl`), sank foliage 4 cm into bowl rim, and lifted `partColors[3]` tints (`#d8f0c4`, `#f6a8cc`, `#ffe0a0`, `#c4e8be`).
  3. **FAIL #3**: Foliage cards used `op: "box"` (`0.012m` thick), producing thin vertical green edge-lines on box side faces → converted all `mat == 3` foliage cards across all 6 `pillar.with_planter.*` recipes to `op: "plane"` (`size: [w, h]`, reducing tris 604 → 524), re-captured `terracotta_bowl_210` and `sandstone_240`, and visually verified **PASS** with zero edge artifacts.
- **Total Vision Ledger**: **930** inspected frames (`fleet/part4/w1/vision-ledger.jsonl`), with **13** new V3 showcase PNGs added to `research/qa/part4-w1/` (59 PNGs total, all `<= 195 KB`).

### 10.4 V3 Final Gate Outputs
- `npm run objects:qa -- --category walls_gates`: **348 recipes — PASS (0 errors), 0 warning(s)**
- `npm run tex:qa -- --category walls_gates`: **36 file(s), 0 errors** (36 expected `W-128` advisories, justified in recipe `notes`)
- `npx tsc --noEmit`: **EXIT 0**
- `npm run build`: **EXIT 0**

## 11. V4 — True GTA-6 Architectural Sculpture & Material Scale Overhaul

Following further owner feedback pushing every hero and street-level asset to true GTA-6 architectural density, a fourth comprehensive pass regenerated **7 core masonry & plaster textures** at real-world brick/course scale, sculpted **141 recipes** across all 6 sub-families (`wall: 60`, `pillar: 30`, `gate: 16`, `fence: 15`, `coping: 14`, `site: 6`), and executed a rigorous 2-stage native-vision FAIL→FIX verification loop (34 additional frames → **964 total**).

### 11.1 World-Scale `128×128` Masonry & Plaster Textures (7 Regenerated)
- Re-authored 7 primary wall textures in `public/assets/objects/tex/walls_gates/` to eliminate oversized "toy brick" tiling and flat plaster noise:
  - `brick_red_jaipur_a.png`, `brick_painted_worn_a.png` (real-scale running-bond clay courses with mortar depth & kiln-fired variation)
  - `sandstone_pink_carved_a.png`, `sandstone_buff_a.png` (Karauli/Jaipur ashlar courses with chiselled dressing & weathered joints)
  - `plaster_pink_fresh_a.png`, `plaster_pink_weathered_a.png` (subtle lime-wash trowel grain, sun-bleach streaks, and monsoon plinth patina)
  - `stone_rubble_aravalli_a.png` (7-course Aravalli random-rubble masonry with recessed lime mortar)

### 11.2 Sculptural Geometry Overhaul (141 Recipes)
- **Walls (60 recipes)**: Sculpted Rajput ogee blind-arch spandrels (`rajput_arch_spandrels`) and segmental brick arch headers (`segmental_arch_header`) with sandstone keystones, kangura merlons, recessed diya niches, soldier-course copings, quoin piers, iron tie-plates, and battered 2-tier Aravalli rubble plinths.
- **Pillars (30 recipes)**: Recessed Rajput arch niches, corner pilasters, chajja drip-cornices, turned kalash finials, rustication grooves, and isolated brass house-number plaques (`B-42`) with mitered 3D brass frames, corner studs, and mail-slot hoods.
- **Gates (16 recipes)**: Wrought-iron pedestrian wickets with arched forged crests/rings, collapsible scissor-lattice grills on solid steel roller tracks, corrugated rolling shutters with overhead drum hoods, and aged-brass lockboxes, handles, hinges, and roller wheels.
- **Fences (15 recipes)**: Forged steel circle-scroll and square-frame railings with welded channel rails and spear tips.
- **Copings (14 recipes)**: Crenellated Jaipur kangura lotus merlons, interlocking terracotta ridge tiles, and multi-pronged trident anti-climb iron spikes.
- **Site Elements (6 recipes)**: Heritage brass gate lanterns with turned lower/upper mounting collars seating all 4 forged corner ribs cleanly into the pedestal and pagoda roof, paired with calibrated warm tungsten night emissives.

### 11.3 V4 Native Vision FAIL→FIX Loop (34 Frames: 21 V4.1 + 13 V4.2 → 964 Total)
V4.1 inspection across 21 representative hero frames yielded **8 PASS** and **13 FAIL**, exposing **6 real visual defects** that were all fixed and re-verified **13/13 PASS** in V4.2:
1. **CW Polygon Winding & `mirror: "z"` Normal Flip** (`wall.pink_weathered`, `wall.pink_fresh`, `wall.sandstone_ashlar`, `wall.brick_red`, `wall.pink_peeling`, `pillar.masonry_square`): Reversed `rajput_arch_spandrels` and `segmental_arch_header` winding to strict CCW and replaced `mirror: "z"` with explicit front/back extrusions, eliminating all dark/inverted faces.
2. **Artificial Peeling Patches** (`wall.pink_peeling`, `wall.mixed_patch`): Removed the two boxy flat relief patches so weathering reads naturally through texture and brick arches.
3. **Stretched Rubble Side UVs** (`wall.stone_rubble`): Replaced the rotated trapezoid extrude with a 2-tier battered `box` rubble wall + seepage plinth + sandstone string course so `stone_rubble_aravalli_a.png` maps upright in crisp horizontal courses.
4. **Plaque Texture Bleed** (`pillar.with_house_number.*`): Isolated `plaque_mat = 2` exclusively onto the front `"B-42"` plaque, restoring concrete trim (`trim_mat = 1`) and aged brass (`brass_mat = 3`) on the mitered frame, corner studs, and mail slot.
5. **Alpha-Cutout Speckles on Solid Steel** (`gate.wicket_pedestrian.*`, `gate.collapsible_grill.*`): Removed `alphaTest` material slot `mat = 1` from solid steel tracks, rings, and hardware; assigned solid steel (`mat = 0`) and aged brass (`mat = 2`) for lockboxes, handles, hinges, and roller wheels.
6. **Lantern Rib Hover Gap** (`site.gate_lamp.*`): Added turned brass lower (`h = 0.032`) and upper (`h = 0.024`) collars seating all 4 forged corner ribs cleanly into the pedestal and pagoda roof (verified in both golden hour and night renders).

- **Total Vision Ledger**: **964** inspected frames (`fleet/part4/w1/vision-ledger.jsonl`), with **21** new V4 showcase PNGs committed to `research/qa/part4-w1/` (**76 PNGs total**, every file `<= 200 KB`).

### 11.4 V4 Final Gate Outputs
- `npm run objects:qa -- --category walls_gates`: **348 recipes — PASS (0 errors), 0 warning(s)**
- `npm run tex:qa -- --category walls_gates`: **36 file(s), 0 errors** (36 expected `W-128` advisories, all justified in recipe `notes`)
- `npx tsc --noEmit`: **EXIT 0**
- `npm run build`: **EXIT 0**

## 12. V5 Architectural & Texture Overhaul (True GTA-6 Quality Pass)

Following the V4 baseline, a full V5 architectural, material-scale, and tri-budget overhaul was executed across **141 hero and workhorse recipes** plus **5 regenerated `128×128` PBR textures** in `public/assets/objects/tex/walls_gates/`:

### 12.1 Key V5 Upgrades
1. **Material & Texture Scale Realism**:
   - Regenerated `brick_red_jaipur_a.png`, `brick_painted_worn_a.png`, `stone_rubble_aravalli_a.png`, `metal_brass_aged_a.png`, and `metal_sheet_painted_a.png` at crisp `128×128` resolution and tuned `uv.scale` across brick, stone rubble, and plaster walls so individual courses and joints read at true 1:1 human scale.
2. **True Jaipur Architectural Silhouette & Relief**:
   - Rebuilt `wall.pink_weathered`, `wall.pink_fresh`, `wall.sandstone_ashlar`, `wall.brick_red`, `wall.stone_rubble`, and `wall.precast_rcc` with strictly bay-bounded 7-point Jaipur *mehraab* arches (zero pilaster overlap), dark-backed recessed *aala* diya niches with chuna-white arch surrounds and sills, smooth *kangura* crenellations, carved sandstone keystones, wrought-iron S-anchor tie-plates on rubble walls, and clean H-post shadow joints on precast RCC.
3. **Hero Gates, Pillars, Fences, Copings & Lamps**:
   - Polished `gate.hero_haveli` (Jaipur floral *jaali* panels with backlit glow and brass ring handles), `gate.wood_haveli` (carved aged teak panels with brass studs and drop-ring knockers), `gate.wicket_pedestrian`, `gate.collapsible_grill`, `gate.rolling_shutter`, `fence.steel_circles`, `fence.steel_squares`, `pillar.masonry_square`, `pillar.with_house_number`, `coping.crenellated`, and `site.gate_lamp`.
4. **Strict QA Tri-Budget & Bbox Compliance**:
   - Eliminated unnecessary bevels and reduced lathe/ring tessellation (`hollow_ring` `n_pts=8, seg=3`, `pillar` lathe `seg=14`, `diya` `seg=6`, 2 corbels per bay, `n_kang=5`) to bring all **348** `walls_gates` recipes to **0 QA errors and 0 warnings**.

### 12.2 V5 Native Vision Inspection & Gates
- Inspected **18** new V5 `1280×800` `objectlab` renders (`lod=0`, `refcube=1`, day/golden/night) via `view_file`: **18/18 PASS**, bringing `fleet/part4/w1/vision-ledger.jsonl` to **982** total inspected frames.
- Compressed and committed all 18 V5 evidence PNGs (`v5_*.png`, each `<= 195 KB`) into `research/qa/part4-w1/`.
- `npm run objects:qa -- --category walls_gates`: **348 recipes — PASS (0 errors), 0 warning(s)**
- `npm run tex:qa -- --category walls_gates`: **36 file(s), 0 errors, 36 warning(s)** (`W-128` size note only)
- `npx tsc --noEmit`: **EXIT 0**
- `npm run build`: **EXIT 0**

## 13. V6 True Next-Gen PBR & 3D Relief Overhaul

Following the V5 baseline, a targeted V6 next-gen overhaul upgraded PBR material calibration, `128×128` surface micro-detail, and true 3D relief across `walls_gates`:

### 13.1 Key V6 Upgrades
1. **8 Regenerated `128×128` PBR Textures (`public/assets/objects/tex/walls_gates/`)**:
   - Regenerated `brick_red_jaipur_a.png`, `stone_rubble_aravalli_a.png`, `plaster_pink_weathered_a.png`, `plaster_pink_fresh_a.png`, `metal_brass_aged_a.png`, `metal_sheet_painted_a.png`, `shutter_slats_a.png`, and `wood_carved_haveli_a.png` with higher tonal micro-contrast, mortar depth, damp base weathering, and organic teak grain.
2. **True Pierced 3D Haveli Metalwork & Wood Carving**:
   - Stripped the flat backlit lightbox planes from `gate.steel_double_jaali.hero_haveli_420` and `hero_palace_480` so light passes through genuine pierced 3D Mughal/Rajput *jaali* fretwork and casts crisp patterned shadows, accented with brass dome bosses along the kick-rail (`1788/172/144` tris, well within `class:hero` budget).
   - Upgraded `gate.wood_double.arched_haveli_300` and `carved_320` with richer carved teak grain, coffered panels, and brass stud rows (`2992/96/24` tris).
3. **Translucent Gate Lamps & Emissive Calibration**:
   - Added dedicated glowing tungsten `bulb_mat` (`emissiveIntensity: 3.2`) inside `site.gate_lamp.*` frosted glass enclosures while keeping aged brass frames specular and non-emissive.
4. **Bbox & Tri-Budget Precision**:
   - Fixed `fence.steel_railing_*` X-axis bbox overshoot by insetting post base shoes (`shoe_w = min(post_w * 1.45, D * 0.92)`), capped `n_pickets` at `11` on `3m` circle railings (`1156 <= 1200` tris), and optimized `aala` niche hoods on `wall.pink_fresh`/`pink_weathered` `h220_w3`/`h250_w3` (`1176 <= 1200` tris).

### 13.2 V6 Native Vision Inspection & Gates
- Inspected **18** new V6 `1280×800` `objectlab` renders (`lod=0`, `refcube=1`, day/golden/night) via `view_file`: **18/18 PASS**, bringing `fleet/part4/w1/vision-ledger.jsonl` to **1000** total inspected frames.
- Compressed and committed all 18 V6 evidence PNGs (`v6_*.png`, `65.0–130.5 KB`, all `<= 200 KB`) into `research/qa/part4-w1/`.
- `npm run objects:qa -- --category walls_gates`: **348 recipes — PASS (0 errors), 0 warning(s)**
- `npm run tex:qa -- --category walls_gates`: **36 file(s), 0 errors, 36 warning(s)** (`W-128` size note only)
- `npx tsc --noEmit`: **EXIT 0**
- `npm run build`: **EXIT 0**

## 14) V7 Photorealistic PBR & Texture Overhaul (True GTA-6 Material Calibration)

Following the V6 showcase review, a targeted V7 material and texture pass eliminated the remaining dark-metal crushing and procedural texture artifacts across `walls_gates`:

1. **9 Regenerated 128×128 Photorealistic PBR Textures (`public/assets/objects/tex/walls_gates/`)**:
   - `stone_rubble_aravalli_a.png`: Voronoi irregular polygonal Aravalli quartzite/schist rubble with beveled stone highlights and recessed lime-surkhi mortar (replacing regular brick-like blocks).
   - `wood_carved_haveli_a.png` & `wood_gate_aged_a.png`: Straight-grained aged Burma teak planks with fine vertical fibers, knots, and plank seams (eliminating wavy zebra artifacts).
   - `metal_sheet_painted_a.png` & `metal_brass_aged_a.png`: Mid-tone hammered gunmetal wrought iron with rust flecks and luminous brushed antique Jaipur brass.
   - `shutter_slats_a.png`: Corrugated galvanized bazaar shutter slats with crisp specular crests and vertical roller-track wear.
   - `plaster_pink_weathered_a.png`, `sandstone_pink_carved_a.png`, `concrete_precast_a.png`: Trowel-marked Jaipur *geru* plaster with hairline cracks/efflorescence, chisel-dressed Dholpur rose sandstone, and board-formed precast RCC with rain-drip weathering.
2. **PBR Metalness/Roughness & Variant Swatch Recalibration**:
   - Recalibrated crushed high-metalness (`0.72–0.88`) wrought iron, steel frames, filigree cutouts, rolling shutters, and antique brass to studio- and sun-balanced PBR ranges (`metalness: 0.40–0.50`, `roughness: 0.28–0.40`) across affected recipes, fixing accidental brass tinting on painted steel wicket/collapsible frames and lifting galvanized shutter/gunmetal swatches so specular bevels read crisply without black-void crushing.
3. **Vision Verification & Gates**:
   - Captured and personally inspected **18/18 V7 ObjectLab showcase renders** (`research/qa/part4-w1/v7_*.png`, all `<= 200 KB`), logging **18 new PASS entries** in `fleet/part4/w1/vision-ledger.jsonl` (**1018 total inspected frames**).
   - All 4 verification gates pass: `objects:qa` (`348 recipes — PASS (0 errors), 0 warning(s)`), `tex:qa` (`36 files, 0 errors`), `tsc --noEmit` (0 errors), `npm run build` (clean).

---

## 15. V8 True GTA-6 PBR Luminance & Hero Hardware Overhaul (2026-12-13)

### Root-Cause Audit (Why Metals, Brass, Shutters & Teak Still Looked Dark/Orange in V7)
A full luminance audit of all 36 `walls_gates` textures revealed Three.js sRGB double-multiplication (`finalColor = material.color × texture.color` in linear space):
- Low-luminance base textures (`metal_sheet_painted_a.png` at 43.7%, `shutter_slats_a.png` at 46.6%, `wood_carved_haveli_a.png` at 29.4%, `wood_gate_aged_a.png` at 33.7%) multiplied by dark swatches crushed linear reflectance below 5%, flattening forged steel and teak details into black.
- Gold-on-gold multiplication (`metal_brass_aged_a.png` × `#eec864`) crushed the blue channel, shifting antique Jaipur brass into dark reddish-copper.
- Rolling shutter hood boxes previously referenced `samples/paint_worn_a`, producing dark blotches above bright corrugated slats.

### V8 Fixes Shipped
1. **8 High-Key `128×128` PBR Textures Regenerated** (`public/assets/objects/tex/walls_gates/`):
   - `metal_sheet_painted_a.png`: lifted to ~78–84% hammered/brushed forged iron with subtle rust flecks so variant tinting preserves full metallic form.
   - `metal_brass_aged_a.png`: high-key champagne antique Jaipur brass with lathe-brushed sheen — eliminates copper/orange shift.
   - `shutter_slats_a.png`: bright corrugated galvanized bazaar slats with sunlit crests, crisp shadow troughs, roller-rub streaks, and bottom Jaipur dust/rust.
   - `wood_carved_haveli_a.png` & `wood_gate_aged_a.png`: lifted ~54–62% sun-warmed Rajasthan Burma teak planks with straight vertical fibers and plank seams.
   - `plaster_pink_fresh_a.png`, `concrete_seepage_base_a.png`, `sandstone_buff_a.png`: upgraded hand-troweled *geru* plaster, rising monsoon damp + salt efflorescence tide-line, and hand-dressed Aravalli sandstone strata.
2. **145 / 348 Recipes PBR-Recalibrated & Hero Gates Detailed** (`public/assets/objects/catalog/walls_gates/`):
   - Recalibrated brass (`#f4d878`, `metalness: 0.42`, `roughness: 0.24`), galvanized shutters (`#e2e8ee`, `metalness: 0.38`, `roughness: 0.32`, hood boxes switched to `walls_gates/metal_sheet_painted_a`), forged gunmetal steel (`#8894a2`, `metalness: 0.36`, `roughness: 0.36`), and oiled Burma teak (`roughness: 0.50`).
   - Added sculpted forged barrel hinges, central brass Surya sunburst medallion, brass kick-panel rosettes, and crown lotus finials to `walls_gates.gate.steel_double_jaali.hero_haveli_420` & `hero_palace_480`.
3. **18 / 18 V8 ObjectLab Renders Visually Verified**:
   - All 18 renders (`research/qa/part4-w1/v8_*.png`, all ≤ 200 KB) personally inspected via native vision across Day, Golden Hour, and Night — **18/18 PASS**.
   - Vision ledger total: **1036** entries (`fleet/part4/w1/vision-ledger.jsonl`).
