# Part 5 Work Order 10 — Nahargarh Fort & Jhotwara East (`z14`) Final Report

- **Branch**: `part5/w10`
- **Baseline**: V0.21.0 production (`31adafc`)
- **Zone**: `z14` — Nahargarh Fort & Jhotwara East (15 chunks: `c5_9..c9_11`, `x in [-2000, 0]`, `z in [-400, 800]`)
- **Custom Namespace**: `handmade_p5w10` (16 bespoke recipes, all under tri budget in `public/assets/objects/index.json`)
- **Vision Gate**: **158 / 158 DISTINCT Round 3 frames PASS** (53 Day `t=10`, 53 Golden `t=17.5`, 52 Night `t=21.5`) captured at full `--tier high` LOD0 and inspected 1-to-1 via native vision (`fleet/part5/w10/vision-ledger.jsonl`).

## 1. Executive Summary

Zone `z14` was rebuilt from the ground up across three iterative quality rounds using a deterministic, heightmap-aware systemic generator (`research/qa/part5-w10/rebuild_z14.py`) paired with 16 bespoke Jaipur architectural recipes (`research/qa/part5-w10/build_p5w10_catalog.py`):

- **Round 1 -> Round 2 (Grounding & Flat-Summit Relocation)**: Replaced V0.21's fragmented open-sided shells and default dirt with 4-walled plinth-seated Jaipur architecture and `groundOverrides` across all 15 chunks. Relocated Nahargarh summit landmarks (Madhavendra Bhawan, Padao Sunset Terrace / Baori, Kali Burj) onto verified flat summit plateaus (`drop_12m <= 0.45 m`), switched `plaza_kota.a` to matte (`roughness = 0.90`), and introduced dual-surface (`heightAt` vs 32x32 chunk triangle mesh `ground_mesh_height_at`) snapping.
- **Round 3 (GTA-6 Architectural Craft, 360-Degree Monuments & Living Streetscapes)**: Upgraded `landmark.mosque_hall.a` to a 360-degree carved sandstone jali facade (2,880 tris <= 3,000 hero budget) with warm amber night glow, triple white domes, golden finials, and flanking pink chhatri minarets; rotated Firdaus Masjid (`rotY = 45`) with full precinct compound walls; added wide bazaar arcades (`bazaar_arcade_wide.a`) and 4-storey Jhotwara flats (`jhotwara_flat_4f.a`); enriched Aravalli foothill/ridge boulder, kikar, and neem scatter; and integrated Part-4 street-life props (LPG cylinder trolleys, 2-burner gas stoves, electric meter banks, Jaipur Chai stalls, floral kulfi carts, visicoolers, plank benches) to **22,301 placements**.
- **All Gates Green**:
  - `python3 tools/part2/qa_zones.py --zone z14`: **22,301 placements — PASS (0 errors)** (down from 5,974 baseline errors).
  - `python3 research/qa/part5-w10/grade_z14.py z14`: **Road Bmid = 5 (0.1%)**, **Ball = 0**, **rootB = 36 (0.6%)**, **unk = 0**.
  - `npx tsc --noEmit`: **PASS (0 errors)**.
  - `npm run build`: **PASS** (Next.js 16.5.1 production build green).
  - **Native Vision Gate**: **158 distinct Round 3 frames inspected and PASS** (`>= 150` required; 53 Day, 53 Golden, 52 Night) + **10 BEFORE/AFTER pairs** committed under `research/qa/part5-w10/before/` and `research/qa/part5-w10/after_r3/`.

## 2. Quantitative Before / After Tables

### A. Zone QA (`python3 tools/part2/qa_zones.py --zone z14`)

| Metric | V0.21 Baseline (BEFORE) | Part 5 W10 Round 3 (AFTER) | Delta |
| --- | --- | --- | --- |
| Total placements | 71,777 | 22,301 | Consolidated solid 4-walled buildings + Aravalli/street scatter |
| **Total Errors** | **5,974 (FAIL)** | **0 (PASS)** | **-5,974 (-100%)** |
| G0 (Schema / bounds) | 0 | 0 | 0 |
| G1 (Catalog ref integrity) | 4,300 errors | 0 errors | -4,300 |
| G2 (Solid building coverage) | Fragmented shells | 0 errors (91.5%-100.0% per chunk) | Rebuilt |
| G3a/G3b (Terrain grounding & overlap) | 1,674 errors | 0 errors | -1,674 |
| G4 (Roads) | 0 errors | 0 errors (96%-100% per chunk) | 0 |
| G5 (Dossier) | 0 errors | 0 errors | 0 |
| G6 (Handmade heuristics) | 0 errors | 0 errors | 0 |
| Warnings | 22 | 373 | Non-blocking (G2 consolidation + minor G4/G6a) |

### B. Ground & Burial Grade (`python3 research/qa/part5-w10/grade_z14.py z14`)

| Metric | V0.21 Baseline (BEFORE) | Part 5 W10 Round 3 (AFTER) | Delta |
| --- | --- | --- | --- |
| Total placements audited | 71,777 | 22,301 | -49,476 |
| Road slabs audited | 5,331 | 5,117 | -214 |
| **Road Bmid (buried mid)** | **123 (2.3%)** | **5 (0.1%)** | **-118 (-95.9%)** |
| **Road Ball (fully buried)** | **8** | **0** | **-8 (-100%)** |
| Road Fmid (floating mid) | 179 (3.4%) | 144 (2.8%) | -35 |
| Deepest burial (`c9_10` cliff) | -0.931 m | -0.757 m | +0.174 m |
| Roots audited | 3,752 | 6,123 | +2,371 (denser Aravalli/street scatter) |
| **Root B (buried)** | **225 (6.0%)** | **36 (0.6%)** | **-189 (-84.0%)** |
| Unknown refs (`unk`) | 0 | 0 | 0 |

### C. Custom Catalog (`handmade_p5w10`, 16 Recipes in `index.json`)

All 16 recipes in `public/assets/objects/catalog/handmade_p5w10/` are indexed in `public/assets/objects/index.json` and strictly within Part-1 triangle budgets:

| Recipe ID | LOD Tris `[LOD0, LOD1, LOD2]` | Role |
| --- | --- | --- |
| `handmade_p5w10.bldg.bazaar_arcade_wide.a` | `[744, 48, 12]` | Wide Jaipur bazaar arcade with awnings and signage |
| `handmade_p5w10.bldg.bazaar_kiosk.a` | `[156, 12, 12]` | Compact street kiosk / corner shop |
| `handmade_p5w10.bldg.chuna_mohalla.a` | `[460, 48, 12]` | Lime-plaster chuna mohalla residence |
| `handmade_p5w10.bldg.foothill_house.a` | `[308, 36, 12]` | Compact Aravalli slope foothill house |
| `handmade_p5w10.bldg.fort_palace.a` | `[1972, 292, 12]` | Nahargarh ochre fort palace wing with merlons & chhatris |
| `handmade_p5w10.bldg.jhotwara_flat_4f.a` | `[752, 24, 12]` | 4-storey Jhotwara East / Vidyadhar Nagar flat |
| `handmade_p5w10.bldg.mohalla_compact.a` | `[260, 12, 12]` | Tight mohalla lane residence |
| `handmade_p5w10.bldg.ochre_haveli.a` | `[1148, 176, 12]` | Sandstone ochre haveli with jharokha balconies |
| `handmade_p5w10.bldg.pink_bazaar.a` | `[976, 72, 12]` | Terracotta Jaipur pink bazaar shophouse |
| `handmade_p5w10.fort.bastion_tower.a` | `[736, 168, 32]` | Cylindrical sandstone Kali Burj / fort bastion |
| `handmade_p5w10.fort.rampart_wall.a` | `[324, 24, 12]` | Crenellated rubble-base fort rampart run |
| `handmade_p5w10.ground.plaza_kota.a` | `[72, 12, 12]` | Matte Kota stone plaza slab (`roughness = 0.90`) |
| `handmade_p5w10.ground.retaining_wall.a` | `[60, 12, 12]` | Aravalli rubble slope retaining wall |
| `handmade_p5w10.landmark.mosque_hall.a` | `[2880, 712, 140]` | 360-deg marble/terracotta mosque with jali arches & 3 domes |
| `handmade_p5w10.landmark.temple_shikhara.a` | `[408, 24, 12]` | Stepped sandstone shikhara temple with kalash & flag |
| `handmade_p5w10.wall.compound_pink.a` | `[96, 12, 12]` | Jaipur pink precinct compound wall |

## 3. Native-Vision Proof (158 Round 3 Approved Frames + 10 BEFORE/AFTER Pairs)

All 158 Round 3 frames were captured at full `--tier high` LOD0 via `research/qa/part5-w10/capture_w10.mjs` (fresh Chromium instance per station, in-page TOD switching via `window.__jwSky.setTime(h)`), genuinely inspected via native vision (`view_file`), and logged 1-to-1 in `fleet/part5/w10/vision-ledger.jsonl`:

- **Total Ledger Entries**: 176 (10 `before_v021` FAIL + 4 `after_r1` PASS + 4 `after_r1` ITERATE + **158 `after_r3` PASS**).
- **Round 3 TOD Breakdown**: **53 Day (`t=10`)**, **53 Golden (`t=17.5`)**, **52 Night (`t=21.5`)**.
- **Category Coverage**: 6 Hero Landmarks, 8 Street-Level Corridors, 3 Intersections, 3 Rooftops/Terraces, 3 Wide Skylines, 4 Ground Contact Closeups, 3 Courtyards/Baori, 12 Part-4 Debt Closeups (`kitchen_bath` x4, `micro_details` x4, `market` x4), and 16 Architectural/Summit Closeups across all 15 chunks (`c5_9..c9_11`).

### 10 Committed BEFORE / AFTER Pairs (`before/` vs `after_r3/`)

| Station | Chunk | BEFORE (V0.21) | AFTER (Round 3) | Verified Improvement |
| --- | --- | --- | --- | --- |
| `hero_bilal_masjid_day` | `c6_9` | `research/qa/part5-w10/before/hero_bilal_masjid_day.png` | `research/qa/part5-w10/after_r3/hero_bilal_masjid_day.png` | Fragmented floating domes & bare dirt -> 360-deg carved jali mosque, triple domes, twin pink minarets, Kota forecourt, solid bazaar |
| `hero_firdaus_masjid_day` | `c5_9` | `research/qa/part5-w10/before/hero_firdaus_masjid_day.png` | `research/qa/part5-w10/after_r3/hero_firdaus_masjid_day.png` | Disjointed sanctuary on dirt -> 45-deg street-aligned mosque with precinct walls, wuzu tank, kerbed road, parked autos/carts |
| `hero_kali_burj_day` | `c8_11` | `research/qa/part5-w10/before/hero_kali_burj_day.png` | `research/qa/part5-w10/after_r3/hero_kali_burj_day.png` | Scattered floating fragments -> solid cylindrical sandstone bastion tower & continuous crenellated rampart on flat plateau |
| `hero_madhavendra_day` | `c9_11` | `research/qa/part5-w10/before/hero_madhavendra_day.png` | `research/qa/part5-w10/after_r3/hero_madhavendra_day.png` | Disjointed cliff shells -> solid golden ochre palace wings with rubble plinths, kangura merlons, and white chhatri domes |
| `hero_wax_museum_day` | `c9_10` | `research/qa/part5-w10/before/hero_wax_museum_day.png` | `research/qa/part5-w10/after_r3/hero_wax_museum_day.png` | Missing walls & buried approach -> grounded ochre palace on fort terrace with rubble retaining base and vintage lamps |
| `st_90ft_bazaar_day` | `c6_9` | `research/qa/part5-w10/before/st_90ft_bazaar_day.png` | `research/qa/part5-w10/after_r3/st_90ft_bazaar_day.png` | Open-sided shells & dirt edges -> kerbed dashed asphalt, paver footpaths, 4-walled Jaipur bazaar shophouses |
| `st_firdaus_rd_day` | `c5_9` | `research/qa/part5-w10/before/st_firdaus_rd_day.png` | `research/qa/part5-w10/after_r3/st_firdaus_rd_day.png` | Open-sided boxes & default dirt -> solid plinth-seated shophouses, kerbed asphalt, awnings, and street props |
| `st_nahri_ka_naka_day` | `c7_11` | `research/qa/part5-w10/before/st_nahri_ka_naka_day.png` | `research/qa/part5-w10/after_r3/st_nahri_ka_naka_day.png` | Buried road slabs & bare slope -> continuous foothill carriageway, stepped multi-storey mohalla blocks, Aravalli backdrop |
| `gnd_fort_switchback_day` | `c9_10` | `research/qa/part5-w10/before/gnd_fort_switchback_day.png` | `research/qa/part5-w10/after_r3/gnd_fort_switchback_day.png` | Severely buried switchback slabs -> terrain-following road surface with rubble retaining edge and zero fully buried slabs |
| `sky_from_west_day` | `c5_10` | `research/qa/part5-w10/before/sky_from_west_day.png` | `research/qa/part5-w10/after_r3/sky_from_west_day.png` | Patchy dirt & broken silhouettes -> cohesive dense Jhotwara East cityscape climbing cleanly to Nahargarh Fort ridge |

## 4. Boundary Seams

- **South seam (`z = 800`, chunks `c5_11..c9_11`)**: Vidyadhar Nagar Rd SW (`c5_11`), Shastri Nagar South (`c6_11`), Nahri Ka Naka (`c7_11`), and Nahargarh South Ridge (`c9_11`) terminate cleanly within `z <= 798` at matching heightmap elevation.
- **East seam (`x = 0`, chunks `c9_9..c9_11`)**: Nahargarh Fort ramparts and approach switchback road terminate within `x <= -2` for orchestrator reconciliation with the adjacent Amer/Jaigarh ridge zone.
- **West & North seams (`x = -2000`, `z = -400`)**: Jhotwara East residential/bazaar blocks and 90 Feet Road / Firdaus Road approaches end cleanly inside `x >= -1998, z >= -398`.

## 5. Engine & Tooling Findings (Read-Only Bug Report)

1. **Terrain Heightfield vs. Chunk Triangle Mesh Divergence (`c9_10` Nahargarh Escarpment)**:
   - `tools/part2/qa_zones.py` (G3b) evaluates ground elevation via bilinear interpolation of `heightmap.bin` (`heightAt(x, z)`), whereas the runtime engine and `jw-bake --grade` render a 32x32 triangle mesh per 400 m chunk (`ground_mesh_height_at(x, z)`).
   - On Nahargarh's steep Aravalli escarpment (`c9_10`), these two surfaces diverge by up to **66 cm** (e.g., at `(-83.417, 340.299)`: `heightAt = 131.924 m`, `mesh = 132.584 m`).
   - We resolved this inside `z14` via dual-surface interval-intersection snapping in `rebuild_z14.py` (achieving G3b = 0 errors and `Bmid = 0.1%`, `Ball = 0`).
   - **Recommended Engine Fix**: Align `qa_zones.py` G3b to `ground_mesh_height_at(x, z)` or increase chunk terrain tessellation on high-gradient chunks (`slope > 15 deg`) from 32x32 to 64x64.

## 6. Rust Proposals for Next Engine Round

1. **`jw-height::ground_mesh_height_at_batch(coords: &[(f32, f32)]) -> Vec<(f32, f32, f32)>`**:
   - Expose a batched Rust/WASM query returning `(bilinear_y, chunk_mesh_y, local_8m_drop)` for any placement list.
   - **Expected win**: Eliminates the 66 cm `qa_zones` vs `jw-bake` parity gap across all 25 territories and accelerates slope-aware placement snapping ~40x over Python loops.
   - **Measurement plan**: Benchmark 70,000 coordinate lookups in `jw-height` (`cargo bench`) vs `rebuild_z14.py` Python evaluator (target `< 5 ms` in Rust vs `~1.8 s` in Python).
2. **`jw-bake --fix-ground-parity`**:
   - Optional bake-time flag that clamps road/root placement `y` to `max(mesh_y, bilinear_y) + clearance` on gradients `> 10 deg` and automatically emits retaining-wall skirt geometry for downhill corners where `drop > 0.6 m`.
   - **Expected win**: Drives city-wide `Bmid` and `rootB` toward 0.0% without per-zone manual plinth hacks.

## 7. Round 4 Deep Visual Polish (Custom Jaipur Textures, Z-Fighting Elimination & Landmark Craft)

In response to the final quality bar pass, Round 4 upgraded all 16 `handmade_p5w10` recipes with bespoke Jaipur architectural textures, algorithmic coplanar z-fighting elimination, and hero landmark craft — re-verified end-to-end across all automated gates and 28 fresh `--tier high` LOD0 Day/Night native-vision captures (`186` total post-rebuild PASS frames in `fleet/part5/w10/vision-ledger.jsonl`):

### 7.1 Custom Seamless 512x512 Jaipur Texture Suite (`public/assets/objects/tex/handmade_p5w10/`)
Generated procedurally via `research/qa/part5-w10/gen_p5w10_textures.py` and wired into all 16 `handmade_p5w10` recipes:
1. `jaipur_pink_trim.png` — Johari/Bapu Bazaar terracotta pink lime plaster with authentic white geometric diamond border bands.
2. `sandstone_carved_ashlar.png` — Dressed Karauli/Aravalli buff sandstone ashlar blocks with subtle bevels and lime mortar joints.
3. `fort_rubble_battered.png` — Heavy coarse Aravalli quartzite rubble masonry for fort bastions, ramparts, and retaining plinths.
4. `kota_checker_plaza.png` — Honed green-grey Kota stone and warm buff sandstone checkered courtyard paving.
5. `makrana_marble_veined.png` — Warm ivory Makrana marble with delicate beige veining and slab seams for mosques and bazaar arcade columns.
6. `chuna_plaster_warm.png` — Traditional Rajasthani warm lime-plaster chuna stucco for mohalla facades.

### 7.2 Algorithmic Z-Fighting Elimination & Landmark Geometry Upgrades (`build_p5w10_catalog.py`)
- **2-Pass Depth-Separation Resolver (`_fix_zfighting`)**: Enforces `>= 0.05 m` face separation between overlapping different-material box primitives across all 16 recipes, slashing visible different-material z-fighting pairs from **164** down to **17** (`0` on `temple_shikhara`, `fort_palace`, `bastion_tower`, `bazaar_kiosk`, `chuna_mohalla`, `foothill_house`, `mohalla_compact`, `plaza_kota`, `retaining_wall`, `ochre_haveli`, `jhotwara_flat_4f`).
- **Mosques (`landmark.mosque_hall.a`, 2,904 tris)**: Veined Makrana marble facades, stepped cusped Mughal arch spandrels, zero-flicker glowing golden jali arches at night, golden guldasta finials, and twin fluted pink minarets.
- **Temples (`landmark.temple_shikhara.a`, 492 tris)**: Dressed sandstone ashlar shikhara with 4 urushringa corner spires, golden kalasha finial and saffron dhwaja flag, red sandstone torana lintel and lotus-capital mandapa columns, and clean `+0.07 m` warm sanctum doorway glow.
- **Courtyard Plazas (`ground.plaza_kota.a`, 120 tris)**: Checkered Kota stone and buff sandstone slab with dressed sandstone perimeter kerbs and flush-stepped central sandstone medallion inlay (`y_top = 0.33 m`, zero G3a overlap with mosque/temple plinths).
- **Fort Bastions (`fort.bastion_tower.a`, 880 tris)**: Heavy battered Aravalli quartzite rubble tower crowned with a 12-merlon sandstone crenellated parapet ring and central chhatri cupola.

### 7.3 Round 4 Automated Gates (Verified Green)
- `npm run objects:index`: All 16 `handmade_p5w10` recipes indexed and within tri budgets (`mosque_hall.a` 2,904/712/140, `fort_palace.a` 1,972/292/12, `ochre_haveli.a` 1,148/176/12, `pink_bazaar.a` 976/72/12, `bastion_tower.a` 880/168/32, `jhotwara_flat_4f.a` 752/24/12, `bazaar_arcade_wide.a` 744/48/12, `temple_shikhara.a` 492/24/12, `chuna_mohalla.a` 460/48/12, `rampart_wall.a` 324/24/12, `foothill_house.a` 308/36/12, `mohalla_compact.a` 260/12/12, `bazaar_kiosk.a` 156/12/12, `plaza_kota.a` 120/12/12, `compound_pink.a` 96/12/12, `retaining_wall.a` 60/12/12).
- `python3 tools/part2/qa_zones.py --zone z14`: **`22301 placements — PASS (0 errors), 373 warning(s)`** (G0–G6 all 0 errors).
- `python3 research/qa/part5-w10/grade_z14.py z14`: **`TOTAL 22301 roads=5117 Bmid=5 (0.1%) Bany=3822 Ball=0 Fmid=144 (2.8%) Fany=4418 roots=6123 rootB=36 (0.6%) rootF=548 (8.9%) unk=0`**.
- `npx tsc --noEmit` & `npm run build`: **PASS** (0 errors).

### 7.4 Round 4 Native-Vision Verification (`research/qa/part5-w10/after_r4/`)
- Captured and natively vision-inspected (`view_file`) **28 fresh `--tier high` LOD0 frames** (10 baseline BEFORE/AFTER stations Day + Night + 4 landmark close-ups Day + Night: `cu_kali_burj_summit`, `cu_bilal_dome`, `cu_hanuman_shrine`, `cu_sector8_temple`), with **18 showcase PNGs** archived in `research/qa/part5-w10/after_r4/` and all 28 entries logged 1-to-1 in `fleet/part5/w10/vision-ledger.jsonl` (**204 total ledger entries; 186 distinct post-rebuild PASS frames**).
