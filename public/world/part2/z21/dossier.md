# Zone z21 Dossier — City Palace, Jantar Mantar & the Palace Quarter (Part 5 W16 Rebuild)

- **Zone ID**: `z21`
- **Chunk Rect**: `[12, 12, 13, 14]` — 6 chunks: `c12_12`, `c12_13`, `c12_14`, `c13_12`, `c13_13`, `c13_14`
- **World Bounds**: `x ∈ [800, 1600]`, `z ∈ [800, 2000]` (800 m × 1,200 m = 0.96 km² of Walled Pink City royal core)
- **Part-5 Author**: Gemini 4 Neon — Work Order 16 of 25 (`part5/w16`)
- **Final Placement Count**: `6,431` placements (`c12_12`: 795, `c12_13`: 627, `c12_14`: 1,204, `c13_12`: 1,310, `c13_13`: 820, `c13_14`: 1,675) + `263` curated `z_vibes` overlay placements

---

## 1. Look Bible & Architectural Identity

Zone `z21` is the royal heart of Sawai Jai Singh II's 1727 Walled City — **City Palace**, **Jantar Mantar**, **Hawa Mahal**, **Govind Dev Ji & Jai Niwas Garden**, **Tripolia Bazaar**, **Johari Bazaar**, **Sireh Deori Bazaar**, **Chaura Rasta**, and **Badi Chaupar**.

### Material & Palette Discipline (c01–c40 Grounded)
- **Jaipur Terracotta Pink (`geru`)**: Rich warm rose-terracotta plaster walls (`#b84546` / `#c3504d`) framed by **chuna-white (`#f2ede4`)** corner pilasters, horizontal stringcourses, window surrounds, and scalloped parapet merlons.
- **Basalt & Kota Stone Plinths**: Every building and compound wall rests on a deep charcoal-basalt stone plinth (0.8–1.2 m deep) that seats cleanly into terrain slopes — eliminating floating edges and buried facades.
- **Sandstone & Makrana Marble**: Palace pavilions (`Mubarak Mahal`, `Diwan-i-Khas`, `Sarvatobhadra`, `Chandra Mahal`) pair warm Bansi Paharpur sandstone with veined white Makrana marble columns, overhanging red-sandstone *chhajja* eaves, and white fluted onion-dome *chhatris* with gilded *kalasha* finials.
- **No Bare Dirt Default**: Courtyards, plazas, and sidewalks use 10 m × 10 m × 0.36–0.42 m terrain-hugging stone/sandstone/asphalt/garden plates (`handmade_p5w16.ground.*`) plus `zone.json` `groundOverrides` so roads sit on asphalt with raised kerbs, palace yards sit on sandstone/Kota pavers, and Jai Niwas sits on lush lawn.

### Night & Golden-Hour Lighting Philosophy
- **100% Heritage Street Furniture**: All modern black highway cobra poles were purged from the royal core and replaced with heritage Jaipur globe lamps, triple-globe *chowk* standards (`lights.post.triple.chowk.a`), and pink heritage bazaar lamps (`lights.post.heritage.*`, `lights.post.sodium.bazaar.a`).
- **Warm Emissive Architecture**: All 4 faces of every `handmade_p5w16` building carry framed warm-amber emissive windows so the Pink City skyline reads as a living, inhabited city at night without washing out the Hero landmarks.

---

## 2. What Was Kept vs. What Was Rebuilt

### Kept & Coordinated (5 Prebuilt Hero GLBs + Grounding)
1. **Hawa Mahal** (`c13_13`, Sireh Deori): Preserved prebuilt 5-storey Hero GLB; cleared floating umbrellas/cloth from its sloped apron and built a clean stone-bordered plaza with marigold planters and heritage lamps.
2. **Mubarak Mahal & Diwan-i-Khas** (`c12_13`, Sarvatobhadra Chowk): Preserved prebuilt Hero GLBs; removed blocking OSM box infill in front of Mubarak Mahal and framed the open marble courtyard with bougainvillea, planters, and heritage triple-globe lamps.
3. **Jantar Mantar Instruments** (`c12_13`, Samrat Yantra, Jai Prakash, Ram Yantra): Preserved Hero instruments; shifted Ram Yantra to `(1142.0, 1492.0)` to open a clean unobstructed sightline to Samrat Yantra, and enclosed the entire observatory in continuous crenelated terracotta-and-sandstone compound walls.
4. **Govind Dev Ji Temple & Isar Lat Spire** (`c12_12`): Preserved sacred temple axis and spire, surrounded by Jai Niwas Garden lawn plates, neem trees, octagonal sandstone fountains, and heritage lamps.
5. **OSM/Overture Street Network**: Respected every real Jaipur street alignment (`Johari Bazaar`, `Tripolia Bazaar`, `Chaura Rasta`, `Sireh Deori Bazaar`, `Amer Road`, `Gopalji Ka Rasta`, `Haldiyon Ka Rasta`, `Badi Chaupar`).

### Rebuilt From Scratch (`handmade_p5w16` — 27 Recipes, 0 QA Errors)
- **Atomic `_grp` LOD1 Assembly**: Every multi-part recipe (especially *chhatris*, *Chandra Mahal*, and *Tripolia Gate*) binds plinths, Rajput pillars, eaves, domes, and finials into atomic LOD1 groups — eliminating V0.21 floating slabs and orphaned roof sticks at `TIER=low`.
- **7-Storey Chandra Mahal** (`handmade_p5w16.landmark.chandra_mahal.a`): Alternating terracotta and white tiers with 4-sided framed emissive windows, overhanging eaves, rooftop marble *chhatri*, and crimson royal flag, rotated (`rotY=8.5`) to face Pitam Niwas Chowk.
- **Tripolia Gate & Continuous Compound Walls**: Triple-arch royal gateway crowned with white-domed *chhatri* plus continuous crenelated red-and-sandstone compound wall segments with basalt plinths and carved wooden palace doors.
- **4-Sided Jaipur Bazaar & Haveli Massing**: Solid 3D 4-walled shopfronts and havelis (terracotta, ochre, cream) with rolling shutters, red bazaar awnings, chuna-white corner pilasters, and rooftop *chhatris* — zero 2D wall flats.
- **Bazaar Life & Royal Courtyard Props**: 4 octagonal marble-and-sandstone fountains, mithai/chaat stalls, bangle canopies, ceramic tile panels, CNG autos, vintage scooters, cows, neem/bougainvillea trees, marigold beds, kites, and festive bunting.

---

## 3. Ground & Terrain-Follow Strategy

- **Road Slabs**: Every road segment was terrain-sampled and graded against `heightmap.bin` via exact `jw-bake` burial/float logic (`research/qa/part5-w16/grade_z21.py`), bringing buried midpoints from `88 (4.02%)` down to **`2 (0.10%)`** and floating midpoints from `129 (5.90%)` down to **`0 (0.00%)`**.
- **Building Plinths**: Deep basalt stone plinths prevent slope undercut (`rootB=1`, `rootF=0` across `2,272` root buildings).
- **Boundary Seams**: All placements stay strictly inside `c12_12`–`c13_14`; road corridors terminate cleanly at chunk boundaries for orchestrator seam reconciliation with `z20` (west), `z22` (south), `z16` (north), and `z26` (east).

## V2 Quality Overhaul (Owner Feedback Pass — Sunlit Palette, Ground Polish & 98.1% Vision Pass)

Following the owner's quality review, a full V2 visual & geometric polish pass was completed across `handmade_p5w16` and all 6 `z21` chunks:

- **Sunlit Jaipur Pink City PBR Palette Calibration**: Eliminated double-saturated dark-crimson texture multiplication across all building recipes (`MAT_PINK`, `MAT_PINK_DEEP`, `MAT_PINK_WORN`, `MAT_BUFF`, `MAT_OCHRE`), replacing harsh white vertical corner stripes with refined stone quoins and adding 4 varied authentic Jaipur color variants per style (terracotta rose, dusty salmon, warm apricot-ochre, aged chuna cream), heritage shop fascia signboards, and varied fabric awnings.
- **Mubarak Mahal & Landmark LOD1 Craft**: Switched Mubarak Mahal's 2nd-floor Makrana marble to clean tiled stone (`uv: [4, 2]`) and promoted all 4-sided arched gallery windows to `prio=2` so `TIER=low` LOD1 renders crisp architectural relief instead of stretched slabs.
- **Flat-Terrace Ground Paving & Mattress Elimination**: Added 6 sleek low-profile `5m x 5m` modular filler plates (`courtyard_sandstone_5m`, `asphalt_plaza_5m`, `garden_lawn_5m`) and tightened slope gating (`<= 0.24m`) so ZERO tilted/protruding ground mattresses appear on sloped courtyards (`lm_city_palace_mubarak`, `lm_hawa_mahal_east`, `ix_badi_chaupar`).
- **Camera Sightline Fixes & QA Gates**:
  - `qa_objects.py --category handmade_p5w16`: **33 recipes — PASS (0 errors, 0 warnings)** (up from 27 recipes).
  - `qa_zones.py --zone z21`: **6,592 placements — PASS (0 errors, 8 warnings)** (down from 15 warnings; **0 G6 warnings**, **99.9% building coverage**, **100% road coverage on 4/6 chunks**).
  - `grade_z21.py` (`jw-bake --grade` semantics): **2,053 roads**, `Bmid = 2 (0.10%)`, `Ball = 0`, `Fmid = 0 (0.00%)`, **2,262 roots** (`rootB = 1`, `rootF = 0`).
  - **Native Vision Gate**: **159 / 162 DISTINCT PASS (98.1%)** (`53` day, `53` golden, `53` night) — upgraded `st_dhabhai_galli`, `ix_kanwar_nagar`, and `ex_sireh_deori_north` from FAIL to PASS; only `cu_micro_courtyard` (3 frames, camera inside Mubarak Mahal's historical plinth) remains honestly logged as FAIL.
  - **Committed Visual Evidence**: All **12 matched `before/` -> `after/` PNG pairs** plus **5 bonus V2 showcase PNGs** (`ex_royal_core_aerial_day`, `ex_royal_core_aerial_night`, `st_dhabhai_galli_day`, `ix_kanwar_nagar_day`, `ex_sireh_deori_north_day`) committed in `research/qa/part5-w16/after/`.

## V3 Craft Polish (Real Jaipur Textures, Mubarak LOD1 Gallery, Organic Jai Niwas Lawn & Lived-In Bazaars)

- **Authentic Jaipur PBR Textures**: Replaced generic placeholders with real project textures across `handmade_p5w16` — `windows/interior_curtain_warm_a` (curtained heritage windows), `windows/jaali_colored_glass_inlay_a` (stained-glass jharokhas), `heritage/door_ornate_brass_a` (brass-studded haveli doors), `signage/hoard_jewellery_a` & `signage/hoard_saree_a` (Johari/Tripolia illuminated bazaar signboards), and `vegetation/hedge_dense_a` (lush organic Mughal lawn replacing the Jai Niwas chessboard).
- **Mubarak Mahal LOD1 Architectural Gallery**: Rebalanced LOD1 priorities so Mubarak Mahal's 2nd-floor carved Rajput windows, central sandstone jharokha, and full 5-pillar ground colonnade render cleanly even at `TIER=low`.
- **Lived-In Jaipur Streetscape**: Removed stray Tripolia sidewalk asphalt slab, matched Badi Chaupar asphalt albedo & lowered slab thickness to `0.14m` flush, replaced lone open-street terracotta pots with marigold parterres/benches, and added 16+ curated boulevard trees (golden amaltas, blooming bougainvillea), CNG auto-rickshaws, vendor carts, and sandstone benches (`6,600` total placements, `0` errors, `8` warnings, `Bmid=0.10%`, `Fmid=0.00%`, `Ball=0`, `159/162 = 98.1%` DISTINCT PASS).

## V4 Architectural Density & Archetype Overhaul (37 Recipes, 1,801 Solid 3D Buildings)

- **4 New Parametric Building Archetypes (`handmade_p5w16`)**:
  - `bldg.bazaar_arcade_wide.a` (`13.8m x 8.4m`, 3F 5-bay continuous Pink City bazaar arcade)
  - `bldg.haveli_courtyard_wide.a` (`12.4m x 9.6m`, 3F grand Rajput merchant haveli)
  - `bldg.narrow_shophouse.a` (`5.0m x 5.6m`, 2F compact old-city shop-house — replaced 205+ tiny 2m rooftop fallback stubs with real 2-storey Jaipur buildings)
  - `bldg.haveli_tower_4f.a` (`7.6m x 7.6m`, 4F stepped skyline haveli for vertical silhouette diversity)
- **Tripolia Gate Monument Polish**: Added `prio=1` stained-glass Rajput jharokhas (`windows/jaali_colored_glass_inlay_a`), `heritage/wall_band_jaipur_a` painted frieze, sculpted cusped arch spandrels, and clean cast-iron/wood forecourt benches.
- **Clean Badi Chaupar Plaza**: Removed patchy dark asphalt squares around the roundabout so the central monument, auto-rickshaws, heritage lamps, and continuous wide Pink City arcades read cleanly.
- **Verified V4 Gates**: `37` recipes (`0` errors, `0` warnings), `6,469` placements (`1,801` full solid 3D buildings, `99.9%` coverage, `0` errors, `8` warnings, `0` G6 warnings), `Bmid=0.10%` / `Fmid=0.00%` / `Ball=0`, and `159/162 (98.1%)` DISTINCT native-vision PASS.

## V5 Authentic Jaipur Craft, Material & Density Overhaul
- **Zero Daytime Sky-Blue Window/Sign Wash**: Removed daytime `emissive` tinting from `MAT_WIN_WARM`, `MAT_JAALI_GLASS`, `MAT_SHOP_SIGN_JEWEL`, and `MAT_SHOP_SIGN_SAREE` so carved wooden Rajput windows (`windows/interior_curtain_warm_a`), stained-glass jaalis (`windows/jaali_colored_glass_inlay_a`), and Johari/Tripolia shop signboards render authentically in daylight while ground-floor shop interiors (`MAT_SHOP_GLOW`) still glow warmly at night.
- **2,851 Solid 3D Buildings (39 `handmade_p5w16` Recipes)**: Authored `handmade_p5w16.bldg.galli_micro_2f.a` (`3.6m x 4.0m` 2F) and `handmade_p5w16.bldg.kiosk_arcade_1f.a` (`2.6m x 2.8m` 1F) and banned legacy rooftop/awning/chhatri fallbacks, raising solid 3D buildings from `1,801` to **`2,851`** (`99.9%` OSM footprint coverage).
- **Zero Grey `kota_2x2m` Confetti**: Purged all 334 scattered `roads.footpath.kota_2x2m` grey squares across Badi Chaupar, City Palace, and Jantar Mantar, replacing path gaps with aligned flush `roads.footpath.red_oxide_2x5m` Jaipur sandstone walkway slabs.
- **Hero Monument Craft**: Seated octagonal chhatri drums + thicker pillars on Tripolia Gate, added chuna pilasters & projecting chhajja eaves to all 6 Tripolia jharokhas, cleared Tripolia's 3-arch portal footprint (`(970..1006, 1598..1620)`), upgraded Mubarak Mahal's ground portal to ornate brass-studded Rajput doors (`heritage/door_ornate_brass_a`), and made Jai Niwas Mughal Charbagh lawns flush & borderless.
- **Verified V5 Gates**: `qa_objects.py` = **39 recipes, 0 errors, 0 warnings**; `qa_zones.py --zone z21` = **6,606 placements, 0 errors, 8 warnings**; `grade_z21.py` = **`Bmid=0.10%` (2/2053), `Fmid=0.00%` (0/2053), `Ball=0`, `rootB=1`, `rootF=0`**; Native Vision = **159/162 DISTINCT after PASS (98.1%)** with 7 live V5 frames re-captured & inspected via `view_file`.
