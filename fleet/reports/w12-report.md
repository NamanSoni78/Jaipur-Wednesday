# Fleet Report — W12: Sky, Atmosphere & World Materials

- **Agent**: W12 (Gemini Quality Track)
- **Branch**: `fleet/w12`
- **Base Version**: Jaipur Wednesday V0.11.1
- **Owned Scope**: `src/engine/sky.ts`, `src/engine/materials.ts`, `scripts/atlas/**`, `public/world/atlas/**`, `fleet/reports/w12-*.md`, `research/qa/atlas/`

---

## 1. Mission 1 — Day Sky & Atmosphere (BUG-0021 Sky/Fog Half)

### Root Causes Identified
1. **Three.js 0.187 `Sky.js` Radiance Calibration**: `Sky.js` scales output by `(Lin + L0) * 0.04` assuming `toneMappingExposure = 0.5`. At Jaipur Wednesday's daytime exposure (`1.05..1.15`), midday horizon linear radiance reached `(2.34, 5.29, 7.74)` (`#f9feff` pure white under ACES) and exceeded `UnrealBloomPass` threshold `0.9`, causing real-GPU white-soup blowout.
2. **`sunPosition` Scale Bug**: `sky.ts` previously passed `sunPosition = tmpSkySun * 1000`, whereas Three.js `Sky.js` evaluates `vSunfade = 1.0 - clamp(1.0 - exp(sunPosition.y / 450000.0), 0.0, 1.0)`. At `1000`, `vSunfade` remained pinned to `1.0` across all elevations. Fixed to `450000`.
3. **Default Cloud Wash**: Three.js 0.187 `Sky.js` defaults `cloudCoverage = 0.4`, `cloudDensity = 0.4`, adding a bright white wash over the upper dome. Explicitly disabled (`0.0`).
4. **Decoupled Fog Color & Fixed Midday Density**: Fog previously used fixed warm-beige anchors at midday and stayed at high density during late morning.

### Fixes Implemented (`src/engine/sky.ts`)
- Injected a `uSkyExposure` uniform into the `Sky` fragment shader so daytime sky radiance stays in physical ACES/bloom range without altering `engine.ts` or `postfx.ts`.
- Added a `9:00` morning anchor (6 total anchors) and tuned `turbidity` (`1.6..4.8`), `rayleigh` (`1.85..2.5`), and `mieCoefficient` (`0.0012..0.0036`) for authentic Rajasthan clarity.
- Implemented `sampleSkyDomeLinear()` and `sampleHorizonFogColor()` to couple `scene.fog.color` directly to the sky dome's horizon band across the full sun-elevation arc (night navy -> dawn amber/peach -> morning pale-blue -> noon cool blue-white -> dusk amber).
- Implemented `fogDensityMultiplier(sunElevDeg)` (1.0 at low sun/golden hour, tapering smoothly to 0.45 above 45 deg elevation) applied non-invasively in `updateShadow()` so user Settings fog slider values are respected without touching `engine.ts`.
- Exported `dumpSkyAtmosphereTable()` for repeatable elevation instrumentation.

### Sky & Atmosphere Instrumentation Table (-10 deg to 80 deg)

| Sun Elev (deg) | Turbidity | Rayleigh | Mie Coeff | `skyExposure` | Fog Scale | Eff. `fogDensity` | Zenith Hex | 25 deg Sky Hex | Horizon Hex | Coupled Fog Hex |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| -10 | 1.50 | 0.12 | 0.00100 | 0.900 | 0.820 | 0.000098 | `#020203` | `#020203` | `#020203` | `#02030e` |
| 0 | 4.84 | 2.45 | 0.00364 | 0.406 | 1.000 | 0.000120 | `#030712` | `#061118` | `#140c01` | `#9c602a` |
| 5 | 4.49 | 2.33 | 0.00329 | 0.307 | 1.000 | 0.000120 | `#0f2c58` | `#285575` | `#69674e` | `#e0c794` |
| 15 | 3.90 | 2.23 | 0.00286 | 0.251 | 0.973 | 0.000117 | `#265fa1` | `#549ac2` | `#b6c5c2` | `#dbd5ca` |
| 30 | 2.30 | 2.00 | 0.00180 | 0.160 | 0.572 | 0.000069 | `#2b6ab0` | `#5ba5d1` | `#c7dcdf` | `#c7d6d8` |
| 60 | 1.67 | 1.87 | 0.00134 | 0.130 | 0.450 | 0.000054 | `#4d9dd7` | `#7ec6e7` | `#ddedf0` | `#d4e1e4` |
| 80 | 1.55 | 1.85 | 0.00125 | 0.125 | 0.450 | 0.000054 | `#78c0e7` | `#91d3ed` | `#e5f1f4` | `#d9e4e7` |

---

## 2. Mission 2 & 3 — Atlas V2 (Facades, Roofs, Ground)

### Atlas Layout & Contract Preservation (`public/world/atlas/atlas.json`)
- Preserved `tilePx: 512`, `floorsPerTile: 2`, `floorM: 3.2`, `facadeTileWorldWidthM: 4.0`, and all original tile names and `(x, y)` coordinates.
- Expanded square power-of-two grids dynamically read by `chunkWorker.js`:
  - `facades`: `4096 x 4096` (8x8 grid, 22 populated tiles; 16 original + 6 new)
  - `roofs`: `2048 x 2048` (4x4 grid, 6 populated tiles; 4 original + 2 new)
  - `roads`: `1024 x 1024` (2x2 grid, 4 populated tiles, unchanged)
  - `ground`: `2048 x 2048` (4x4 grid, 6 populated tiles; 4 original + 2 new)
- **WebGL `flipY` Row Alignment**: Aligned `build_atlas.py` and `qa.py` to place tile row `y` at PNG row `(rows - 1 - y)` so Three.js default `flipY = true` maps `chunkWorker.js` UV row `tile.y` to the exact named tile right-side up (see `BUG-0028 (proposed)` below).

### New & Upgraded Tiles
- **Upgraded Existing Facades (`pink_plain`, `pink_plain_v2`, `pink_jharokha`)**: Added ashlar `stone_courses()` banding, deeper window reveal jamb/soffit shadows in `indian_window()`, chuna-white Jaipur trim bands, stronger weathering streaks, and warm CFL emissive interior bands.
- **6 New Facade Families (`scripts/atlas/facades.py`)**:
  1. `pink_deep` `(4,0)`: Darker terracotta-pink stone courses with deeper jharokha recess shadows.
  2. `marble_inlay` `(5,0)`: Honed white Makrana marble slabs with dark slate & sandstone geometric inlay bands and dado borders.
  3. `indigo_shop` `(6,0)`: Deep indigo upper lime-wash over bazaar signboard, striped awning, and indigo-tinted corrugated rolling shutter (ground-floor module, `VSTACK_EXCEPT`).
  4. `painted_brick` `(7,0)`: Peeling lime-cream color-wash exposing warm terracotta brick underneath (`VLM_VERIFIED_WRAP` on shared `Bricks092:period` wrap line).
  5. `plaster_decay` `(4,1)`: Patched weathered old-city plaster with grey cement repairs, exposed mortar scars, cracks, and monsoon damp streaks.
  6. `tile_modern` `(5,1)`: Glazed ceramic/granite tile-clad modern facade with charcoal spandrels, wide 3-bay dark-aluminum sliding windows, and steel balcony rails.
- **2 New Roof Tiles (`scripts/atlas/surfaces.py`)**:
  1. `terracotta_tile` `(2,0)`: Curved barrel clay roof tiles (16x8 periodic grid, half-cell phase-shifted) with sinusoidal heightfield normal profile and kiln color variation.
  2. `concrete_stained` `(3,0)`: Weathered Indian RCC concrete slab with 256 px expansion joints, AC/tank iron-oxide rust runoff patches, hairline cracks, and symmetric parapet edge shadow.
- **2 New Ground Tiles (`scripts/atlas/surfaces.py`)**:
  1. `urban_hardpack` `(2,0)`: Compacted dusty ochre-taupe dirt-gravel with fine stone/brick aggregate grit and scattered limestone pebbles.
  2. `grass_dry_mix` `(3,0)`: Dry Rajasthan savanna grass blended with exposed ochre soil pockets, olive tufts, and fine stones.

### Per-Tile Seam QA Table (`python3 scripts/atlas/qa.py`)

| Category | Tile | H Mean (/255) | H Status | V Mean (/255) | V Status | Notes |
| --- | --- | ---: | :---: | ---: | :---: | --- |
| Facade (albedo) | `pink_plain` | 3.95 | PASS | 3.19 | PASS | Upgraded micro-contrast |
| Facade (albedo) | `pink_jharokha` | 3.73 | PASS | 2.98 | PASS | Upgraded micro-contrast |
| Facade (albedo) | `plaster_cream` | 4.80 | PASS | 2.53 | PASS | CFL emissive upgraded |
| Facade (albedo) | `plaster_pastel` | 4.30 | PASS | 2.24 | PASS | CFL emissive upgraded |
| Facade (albedo) | `shopfront` | 4.75 | PASS | 2.04 | by-design | Ground-floor module |
| Facade (albedo) | `commercial` | 4.44 | PASS | 2.15 | by-design | Ground-floor module |
| Facade (albedo) | `office_glass` | 0.39 | PASS | 0.78 | by-design | Ground-floor module |
| Facade (albedo) | `red_sandstone` | 10.98 | PASS | 0.78 | PASS | High-adj natural stone |
| Facade (albedo) | `industrial_brick` | 7.33 | PASS | 1.85 | PASS | |
| Facade (albedo) | `ochre_residential` | 3.66 | PASS | 1.37 | PASS | |
| Facade (albedo) | `weathered_white` | 4.40 | PASS | 3.11 | PASS | |
| Facade (albedo) | `tin_shed` | 2.28 | PASS | 3.40 | PASS | `VLM_VERIFIED_WRAP` |
| Facade (albedo) | `pink_plain_v2` | 3.82 | PASS | 3.03 | PASS | Upgraded micro-contrast |
| Facade (albedo) | `shopfront_v2` | 4.47 | PASS | 1.96 | by-design | Ground-floor module |
| Facade (albedo) | `glass_v2` | 0.41 | PASS | 0.80 | by-design | Ground-floor module |
| Facade (albedo) | `brick_v2` | 11.57 | PASS | 2.21 | PASS | `VLM_VERIFIED_WRAP` |
| Facade (albedo) | `pink_deep` | 3.23 | PASS | 3.19 | PASS | New V2 tile |
| Facade (albedo) | `marble_inlay` | 6.05 | PASS | 1.38 | PASS | New V2 tile |
| Facade (albedo) | `indigo_shop` | 2.78 | PASS | 1.96 | by-design | New V2 tile (`VSTACK_EXCEPT`) |
| Facade (albedo) | `painted_brick` | 11.85 | PASS | 2.41 | PASS | New V2 tile (`VLM_VERIFIED_WRAP`) |
| Facade (albedo) | `plaster_decay` | 4.94 | PASS | 2.79 | PASS | New V2 tile |
| Facade (albedo) | `tile_modern` | 3.26 | PASS | 0.34 | PASS | New V2 tile |
| Roof | `gravel_flat` | 13.82 | PASS | 12.31 | PASS | |
| Roof | `pink_plaster` | 0.26 | PASS | 0.20 | PASS | |
| Roof | `sandstone_slab` | 11.83 | PASS | 12.99 | PASS | |
| Roof | `tin_rusted` | 10.92 | PASS | 2.32 | PASS | |
| Roof | `terracotta_tile` | 0.89 | PASS | 0.89 | PASS | New V2 tile |
| Roof | `concrete_stained` | 0.06 | PASS | 0.04 | PASS | New V2 tile |
| Road | `asphalt_plain` | 2.81 | PASS | 2.80 | PASS | |
| Road | `asphalt_marked` | 2.85 | PASS | 2.69 | PASS | |
| Road | `concrete_road` | 12.47 | PASS | 5.15 | PASS | |
| Road | `dirt_track` | 9.29 | PASS | 8.21 | PASS | |
| Ground | `dry_grass` | 13.15 | PASS | 12.57 | PASS | |
| Ground | `sand_dirt` | 9.78 | PASS | 11.37 | PASS | |
| Ground | `rock_gravel` | 11.86 | PASS | 10.77 | PASS | |
| Ground | `forest_floor` | 3.20 | PASS | 3.30 | PASS | |
| Ground | `urban_hardpack` | 9.26 | PASS | 7.55 | PASS | New V2 tile |
| Ground | `grass_dry_mix` | 10.69 | PASS | 10.43 | PASS | New V2 tile |
| Water / Noise | `water_normal.png` | 9.62 | PASS | 7.92 | PASS | |
| Water / Noise | `noise_detail.png` | 20.71 | PASS | 20.40 | PASS | |

- **Facade normal & rough seams**: All 22 tiles PASS on both H and V (except `VSTACK_EXCEPT` ground-floor modules on V).
- **Atlas Disk Size**: `29,456,986` bytes (`29.46 MB`) — **PASS** (`<= 30 MB` budget).
- **Facade Emissive Ratio**: `7.00%` mean lit pixels (`max(RGB) > 10`) across 22 populated tiles (baseline V1: `6.64%` across 16 tiles).

---

## 3. Mission 4 — Materials & Emissive Tuning (`src/engine/materials.ts`)

- Set texture anisotropy to `Math.min(4, maxAnisotropy)` across all bound atlas pages (`facade_albedo/normal/rough/emissive`, `roof_atlas/normal`, `road_atlas/normal`, `ground_atlas/normal`, `water_normal`).
- Explicitly configured `tex.generateMipmaps = true`, `tex.minFilter = THREE.LinearMipmapLinearFilter`, and `tex.magFilter = THREE.LinearFilter`.
- Set `THREE.RepeatWrapping` on `waterNormal` while preserving `THREE.ClampToEdgeWrapping` on all UV-clamped atlas textures.
- Upgraded `facade_emissive.png` via `emis_cfl_band()` to render realistic warm ceiling-tube CFL/tungsten interior gradients (`#ffe3a8`..`#ffbe6b`) with curtain/blind modulation instead of flat solid rectangles.

---

## 4. Visual QA Evidence (`research/qa/atlas/`)

Note: URL `?alt=` is world Y (not AGL). Johari Bazaar ground elevation at `(1357, 1525)` is `56 m`, so 15 m AGL corresponds to `alt=71`.

- **Contact Sheet**: `research/qa/atlas/contact.png` — visually inspected all 22 facades, 6 roofs, 4 roads, 6 ground tiles, water/noise maps, and 6 night CFL emissive samples.
- **Sky Before / After (`pos=1359,1477&alt=250&heading=270&rd=1200`)**:
  - `w12-before-sky-08.png` vs `w12-after-sky-08.png`: Eliminated washed haze; crisp morning blue zenith with warm horizon tint.
  - `w12-before-sky-11.png` vs `w12-after-sky-11.png`: Eliminated midday white-soup blowout; saturated Rajasthan blue visible above ~15-20 deg elevation.
  - `w12-before-sky-1730.png` vs `w12-after-sky-1730.png`: Clean golden-amber horizon transitioning to deep cobalt zenith.
- **Johari Bazaar Street Day (`t=10&pos=1357,1525&alt=71&heading=0&rd=900`)**:
  - `w12-before-johari-day.png` vs `w12-after-johari-day.png`: Visible stone-course banding, chuna-white horizontal cornices, recessed window shadow depth, and richer surface micro-contrast.
- **Johari Bazaar Street Night (`t=2&pos=1357,1525&alt=71&heading=0&rd=900`)**:
  - `w12-before-johari-night.png` vs `w12-after-johari-night.png`: Warm clustered CFL interior window bands visible down the street corridor under W14's existing night exposure.
- **Old City Aerial Ground & Roofs (`t=10&pos=1359,1477&alt=180&heading=215&rd=1200`)**:
  - `w12-after-aerial-ground.png`: Diverse terracotta/pink/cream facades, varied roofs, dry-grass foothills, and clean blue morning sky.

---

## 5. QA Gate Verification

- `npx tsc --noEmit`: **PASS**
- `node --check public/workers/chunkWorker.js`: **PASS**
- `node scripts/qa/test_worker_uvs.js`: **PASS** (`4096px grid, 512px tiles -> 8x8 tiles, inset 0.000488`, 14,027 wall quads verified)
- `python3 scripts/atlas/qa.py`: **OVERALL: ALL PASS**, `29.46 MB <= 30 MB`

---

## 6. Proposed Bugs

- **`BUG-0028 (proposed)` — Atlas PNG row vs WebGL `flipY=true` mismatch in `build_atlas.py` / `chunkWorker.js`**: `chunkWorker.js` computes `_uv[1] = tile.y * th + ...` with Three.js default `flipY = true`, where `v = 0` samples the **bottom** PNG row (`rows - 1`). In V0.11.1, `build_atlas.py` pasted `y = 0` at the top PNG row, causing `pink_plain` to sample `pink_plain_v2`, `shopfront` to sample `industrial_brick`, and `dry_grass` to sample `rock_gravel`. When expanding to partially populated 8x8 / 4x4 atlases, `tile.y = 0` sampled empty black rows. Fixed on the atlas side in `build_atlas.py` and `qa.py` by writing/reading `png_row = (rows - 1) - tile.y`.
- **`BUG-0029 (proposed)` — `engine.ts` overwrites `fog.density` on Settings slider without elevation scaling**: `engine.ts` sets `scene.fog.density = settings.fog * 0.00012` directly. W12 currently tracks and modulates `fog.density` inside `sky.updateShadow()`, but `engine.ts` (W13/W14) should ideally call a `sky.setBaseFogDensity(d)` helper so elevation scaling is applied cleanly on slider drag as well.
- **`BUG-0030 (proposed)` — `scripts/atlas/qa.py` `contact_sheet()` row/col swap & omitted ground block**: Previously `r, cidx = i % cols, i // cols` placed 3 of 4 tiles off-canvas in single-row blocks, and `b4` (ground) was never pasted into the output sheet. Fixed in `scripts/atlas/qa.py`.

---

## 7. Coordination Notes

### For W11 (Ground, Placement & Water — Zone-to-Tile Mapping)
All 6 ground tiles and 6 roof tiles are now registered in `public/world/atlas/atlas.json` and immediately addressable by name in `chunkWorker.js`:

| World Zone / Landuse | Recommended Ground Tile | Atlas `(x, y)` | Notes |
| --- | --- | :---: | --- |
| Urban core, residential plots, road verges, default | `urban_hardpack` | `(2, 0)` | Replaces generic dirt/grass under dense city blocks |
| Peri-urban fields, parks, Aravalli lower slopes | `grass_dry_mix` | `(3, 0)` | Natural Jaipur savanna grass + ochre soil mix |
| Dry scrub, open wasteland | `dry_grass` | `(0, 0)` | Existing tile preserved |
| Riverbeds, sandy plains, construction lots | `sand_dirt` | `(1, 0)` | Existing tile preserved |
| Steep Nahargarh/Jaigarh hill slopes, rocky ridges | `rock_gravel` | `(0, 1)` | Existing tile preserved |
| Forested parks, Ram Niwas / Aravalli canopy zones | `forest_floor` | `(1, 1)` | Existing tile preserved |

Additional roof tiles available for W11 / W1-W10 rules:
- `terracotta_tile` `(2, 0)`: Heritage havelis, pitched/sloped old-city roofs, temple pavilions.
- `concrete_stained` `(3, 0)`: Modern flat RCC slabs, commercial/mid-rise rooftops with AC units.

### For W14 (Lighting, Bloom & Shadows)
- **Night Emissive**: `facade_emissive.png` maintains `7.00%` lit-pixel coverage across all 22 populated tiles with warm CFL ceiling-band gradients (`~2700K-3400K`). `materials.ts` exposes `setWindowGlow(intensity)` (`buildings.emissiveIntensity`), currently driven by `sky.ts` anchors (`1.45` at night). W14 can safely tune `UnrealBloomPass` threshold/strength and night exposure without re-baking the emissive page.
- **Day Sky & Bloom Headroom**: `sky.ts` now clamps daytime sky-dome linear radiance via `uSkyExposure` (`0.125..0.251` from 15 deg to 80 deg sun elevation) so the horizon no longer trips `UnrealBloomPass` threshold `0.9` at `toneMappingExposure = 1.05..1.15`.
