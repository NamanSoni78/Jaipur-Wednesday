# W11 Report — Ground, Building Placement & Water (Gemini Quality Track)

- **Branch:** `fleet/w11`
- **Base:** `main` (V0.11.1)
- **Scope:** BUG-0025 (building placement / buried houses), BUG-0024 (overlapping footprints), BUG-0027 (ground material variety + UV collapse), BUG-0026 (Man Sagar water pass 2).
- **Files Modified / Added:**
  - `public/workers/chunkWorker.js` (surgical edits to height sampling `groundMeshY`, `buildGround`, `buildBuildings` base + plinth, `buildWater`, and `buildProps` roof-height alignment ONLY — LOD/budget sections untouched for W13)
  - `src/engine/water.ts` (Water Pass 2 shader + dead `uCamPos` fix)
  - `src/engine/heightfield.ts` (added `groundMeshHeightAt()` matching worker ground triangles)
  - `scripts/pipeline/02_chunks.py` (deterministic, idempotent shapely pairwise overlap dedup + `--dedup-existing` CLI pass; `public/world/chunks/*.json.gz` intentionally NOT mutated on this branch to avoid 400-file conflicts with W1–W10)
  - `scripts/qa/test_placement.js` (BUG-0025 placement & plinth QA harness)
  - `scripts/qa/test_overlaps.py` (BUG-0024 overlap QA harness)
  - `research/qa/w11-overlaps.json` (per-chunk overlap audit across all 400 chunks)
  - `research/qa/w11-before-*.png` and `research/qa/w11-after-*.png` (9 matched BEFORE/AFTER screenshot pairs)

---

## 1. Building Placement Fix (BUG-0025)

### Root Cause
Two stacked mechanisms caused buried ground floors across Jaipur's Aravalli slopes and even flat blocks:
1. `buildBuildings` previously anchored every building at `min(heightAt(corners)) - 0.4 m`. On any hill slope, the uphill corners sit 1–24 m above the downhill corner, burying floor 0 (and sometimes entire multi-story buildings) inside the terrain mesh. Even on flat ground, the fixed `-0.4 m` sink buried 40 cm of floor 0.
2. `buildGround` renders a planar 51x51 triangle grid (8.0 m spacing, `+0.02 m` lift), whereas `buildBuildings` sampled the continuous bilinear `heightAt()` only at polygon vertices.

### Measurements (`scripts/qa/test_placement.js`, 2,591 ground-resting buildings across 6 hill chunks + 1 flat chunk)

| Metric | BEFORE | AFTER |
| --- | --- | --- |
| Buildings tested (6 hill chunks) | 2,224 | 2,224 |
| Median visible wall sink (P50) | 0.698 m | -0.293 m (above mesh) |
| P95 visible wall sink | 3.035 m | -0.020 m |
| Max visible wall sink on hill chunks | **24.779 m** (`c9_11`) | **0.012 m (1.21 cm)** |
| Hill perimeter samples sunk > 5 cm | 69,216 | **0** |
| Max plinth float gap above ground mesh | — | **-0.323 m** (0 samples > 5 cm) |

Per-chunk breakdown (AFTER):
- `c9_11` fort approach (`-245, 473`): 185 bld, maxSink `-0.0200 m`, maxFloat `-0.3500 m`
- `c16_6` east ridge (`2694, -1576`): 449 bld, maxSink `-0.0134 m`, maxFloat `-0.3391 m`
- `c10_10` nahargarh south: 458 bld, maxSink `-0.0056 m`, maxFloat `-0.3411 m`
- `c11_8` jaigarh slope: 37 bld, maxSink `-0.0200 m`, maxFloat `-0.3498 m`
- `c15_7` man sagar east hill: 479 bld, maxSink `0.0121 m`, maxFloat `-0.3226 m`
- `c8_12` west foothills: 616 bld, maxSink `-0.0051 m`, maxFloat `-0.3469 m`
- `c13_13` walled city flat (`1359, 1477`): 367 bld, maxSink `-0.0062 m`, maxFloat `-0.3267 m`

### Changes
- Added `groundMeshY(wx, wz)` in `public/workers/chunkWorker.js` (and `Heightfield.groundMeshHeightAt()` in `src/engine/heightfield.ts`) reproducing the exact barycentric triangle height of the rendered 51x51 ground grid (`+0.02 m`).
- In `buildBuildings`, sampled `groundMeshY` across footprint corners, 2 m edge subdivisions, and centroid. Set floor-0 `base = yMax + 0.02` (plus `mh/100` for elevated `building_part` tiers).
- Emitted a stone foundation plinth skirt from `yMin - 0.35` to `base + 0.02` into the `roofs` mesh (`rg`, using `sandstone_slab` tile + muted stone linear tint `[0.40, 0.37, 0.33]`, zero emissive glow at night). Keeping plinths in `rg` preserves `buildings` as 100% pure per-floor wall quads so `scripts/qa/test_worker_uvs.js` passes 400/400 chunks.
- Aligned `buildProps` (`tanks` and `chhatris`) to `groundMeshY` so rooftop props stay flush on roofs.

### Visual QA
- `research/qa/w11-before-slope_fort.png` vs `research/qa/w11-after-slope_fort.png` (`-245, 473`): hillside buildings previously buried under the slope now sit cleanly on stone retaining plinths.
- `research/qa/w11-before-slope_ridge.png` vs `research/qa/w11-after-slope_ridge.png` (`2694, -1576`): zero buried floors, zero floating slabs.
- `research/qa/w11-before-walled_flat.png` vs `research/qa/w11-after-walled_flat.png` (`1359, 1477`): clean level stone bases on flat ground.

---

## 2. Building Footprint Overlap Dedup (BUG-0024)

### Root Cause
Overture Maps merges OSM, Google, and Microsoft building footprints without pairwise overlap resolution. Across 400 chunks (106,253 buildings), 280 chunks contain 8,167 overlapping ground-level footprint pairs (`intersection area >= 1.0 m^2`, `mh == 0`): 28 with the smaller centroid inside the larger, and 8,139 with partial edge/corner overlap (centroids outside each other).

### Changes
- Added `dedup_chunk_buildings()` in `scripts/pipeline/02_chunks.py` (called automatically during `main()` chunk generation, and exposed via `python3 scripts/pipeline/02_chunks.py --dedup-existing [--dry-run] [--report ...]`).
- Deterministic priority order: protected hero/monument records (`hx` or `up`) first, then descending area, then centroid `(x, z)`. Upper-story `mh > 0` building parts are never modified.
- Pairs with `< 1.0 m^2` overlap are ignored. If the smaller footprint's centroid lies inside the larger with `>= 50%` overlap, it is dropped; otherwise the smaller polygon is clipped via `difference(larger.buffer(0.02))` (2 cm guard against integer-cm quantization re-overlap), keeping the largest polygon part or dropping if `< 4.0 m^2` remains.
- Per SHARED_RULES ownership boundaries, `public/world/chunks/*.json.gz` files are NOT committed by W11; the orchestrator runs `python3 scripts/pipeline/02_chunks.py --dedup-existing` once after W1–W10 merge.

### Measurements (`scripts/qa/test_overlaps.py`, all 400 chunks)
- **Overlapping pairs (`>= 1 m^2`):** **8,167 -> 42** (**99.49% resolved**, acceptance >= 95%). The 42 remaining pairs are protected `hx`/`up` hero junctions (e.g. fort wall segments meeting watch towers).
- **Buildings dropped:** 63 (0.06%); **trimmed flush:** 7,585.
- **Idempotency (pass 2):** `True` (0 drops, 0 trims on re-run).
- **5 Famous Blocks:**
  - `c12_13` (City Palace): **11 -> 0** overlaps (0 dropped, 10 trimmed)
  - `c13_13` (Hawa Mahal / Johari Bazaar North): **25 -> 0** overlaps (0 dropped, 25 trimmed)
  - `c13_14` (Johari Bazaar South): **79 -> 0** overlaps (0 dropped, 72 trimmed)
  - `c12_14` (Bapu Bazaar): **35 -> 0** overlaps (0 dropped, 35 trimmed)
  - `c11_15` (MI Road): **51 -> 0** overlaps (0 dropped, 50 trimmed)

---

## 3. Ground System V2 (BUG-0027)

### Root Cause (Critical Discovery — see BUG-0029 proposed)
In the previous `buildGround`, `CHUNK = 400` and `N = 51`, so grid spacing was `400 / 50 = 8.0 m` exact. Because `X0` and `Z0` are multiples of 400, `wx / 8` and `wz / 8` were **exact integers at every vertex**, causing `tileUV(wx / 8, wz / 8, ...)` (`u - Math.floor(u)`) to collapse every single ground vertex across the entire 8x8 km world to `(0, 0)` (one texel of `sand_dirt`, plus mipmap/precision noise).

### Changes
- Rewrote `buildGround` in `public/workers/chunkWorker.js` to emit 50x50 per-quad non-shared vertices (same 5,000 tris/chunk, exact same triangle diagonal split so `groundMeshY` matches bit-for-bit).
- Each 8 m x 8 m quad maps `[0..1] x [0..1]` cleanly inside its zone's ground atlas tile (2-texel inset, zero UV wrap-back swimming, zero cross-tile atlas bleeding):
  - `water` -> `sand_dirt`
  - `forest` -> `forest_floor`
  - `scrub` / `park` -> `dry_grass`
  - `barren` -> `rock_gravel`
  - `urban` / `farmland` -> `sand_dirt` (urban uses cooler hardpack tint `[0.38, 0.36, 0.34]`)
  - Steep Aravalli slopes (`normal.y < 0.88`, > ~28 deg) override to `rock_gravel` with rocky color blend.
- Added an interior 3x3 vertex-color smoothing pass across the 51x51 grid (leaving chunk border vertices unblurred for seamless chunk welds) to visually blend zone edges without a splat map.
- Slope UV anisotropy: at 1 tile per 8 m quad, slopes up to 35 deg incur <= `1/cos(35 deg) = 1.22x` stretch, accepted and documented rather than introducing mid-quad UV wrap seams.

### Visual QA
- `research/qa/w11-before-slope_fort.png` vs `research/qa/w11-after-slope_fort.png`: broken noisy gray checkerboard replaced by crisp multi-material `rock_gravel` slopes and green `dry_grass`/`forest_floor` flats.
- `research/qa/w11-before-ground_street.png` vs `research/qa/w11-after-ground_street.png`: street-level urban ground reads as textured packed dirt/hardpack rather than bright sand or pixel noise.
- `research/qa/w11-before-water_aerial.png` vs `research/qa/w11-after-water_aerial.png` and `w11-after-ground_aravalli.png`: Aravalli hills clearly show >= 3 distinct ground materials (rock gravel ridges, dry grass/scrub slopes, urban hardpack).

---

## 4. Water Pass 2 (BUG-0026)

### Root Cause (Critical Discovery — see BUG-0028 proposed)
1. `src/engine/water.ts` declared a custom `uniform vec3 uCamPos` that `engine.ts` never updated (stuck at `(0, 0, 0)`). At Man Sagar Lake (`~2900 m` from world origin), `viewDir` pointed horizontally toward `(0,0,0)` (forcing grazing Fresnel ~0.95 everywhere) and `dist` was `~2900 m` (bathing the entire lake in ~75% fog even 5 m from the camera).
2. Both normal map layers scrolled along the same `(1, 1)` diagonal, producing visible corrugated striping.
3. No per-vertex depth attribute existed; Copernicus GLO-30 DEM flattens the lake interior to a uniform `0.47 m` below `lvl`, so depth must combine real shoreline distance (excluding chunk-boundary clip edges) with DEM elevation for submerged shoals.

### Changes
- `public/workers/chunkWorker.js` (`buildWater`): computes per-vertex depth (meters) from minimum distance to non-chunk-boundary water polygon edges (shelf slope `0.065`, capped at `4.5 m`, pure-interior chunks default deep) clamped by `lvl - heightAt(wx, wz)` where terrain rises near water level. Packed into the existing `col` attribute (`color.r = depth`, `color.g = clamp(depth/4, 0, 1)`) so zero changes to `chunkStreamer.ts` or `types.ts` are required.
- `src/engine/water.ts`:
  - Replaced dead `uCamPos` with Three.js built-in `cameraPosition`.
  - Depth-based body color mixing shallow turquoise-teal (`#3f7f86`) to deep slate (`#16333a`) over `0..4 m`, night-adaptive.
  - Wet-sand shore rim (`#9a886c`) for `depth < 0.3 m` + soft shoreline alpha fade (`0.60 -> 0.94`) + procedural shore-normal ripple bands (`depth < 1.8 m`).
  - Three cross-flowing normal layers (no diagonal striping) + shore-damped multi-directional vertex swells.
  - Balanced Fresnel (`0.14..0.52`, dampened at shore & night) + broad & sharp sun-glitter and boosted silver-blue night moon-glitter.

### Visual QA (Man Sagar causeway `pos=1900,-2200&alt=38&heading=85` + aerial `pos=2110,-2300&alt=95`)
- **10:00** (`w11-before-water_1000.png` vs `w11-after-water_1000.png`): flat white corrugated sheet -> clear sand shore rim, turquoise shallows transitioning to deep slate lake, crisp morning ripples.
- **17:30** (`w11-before-water_1730.png` vs `w11-after-water_1730.png`): warm golden-hour sheen + shoreline gradient + ripples.
- **21:00** (`w11-before-water_2100.png` vs `w11-after-water_2100.png`): salmon-pink fog sheet -> dark moonlit slate lake with shallow shore rim and cool silver moon-glitter under the starry sky.
- **Aerial** (`w11-before-water_aerial.png` vs `w11-after-water_aerial.png`): deep blue-teal lake body with lighter turquoise near Jal Mahal shoals and shoreline.

---

## 5. QA Gate Results

- `npx tsc --noEmit`: **PASS** (0 errors)
- `node --check public/workers/chunkWorker.js`: **PASS**
- `node scripts/qa/test_worker_uvs.js`: **PASS**
- 400-chunk worker sweep (`ring 1`, all 400 chunks): **400/400 PASS**
- `node scripts/qa/test_placement.js`: **PASS** (max hill sink `0.0121 m < 0.05 m`, 0 float gaps)
- `python3 scripts/qa/test_overlaps.py`: **PASS** (99.49% overlaps resolved, idempotent)

---

## 6. Proposed Bug Entries (for orchestrator to merge into `Bugfix.md`)

- **BUG-0028 (proposed)** | V0.11.1 | engine (`water.ts`) | high | Water rendered as a flat fog-washed sheet at all times of day (especially peach-white at 21:00) | `water.ts` declared custom `uniform vec3 uCamPos` which `engine.ts` never updated (stuck at `0,0,0`), forcing `dist ~ 2900 m` fog and grazing Fresnel everywhere on Man Sagar | Replaced `uCamPos` with Three.js built-in `cameraPosition` in `src/engine/water.ts` | fleet/w11 | FIXED
- **BUG-0029 (proposed)** | V0.11.1 | worker (`chunkWorker.js`) | high | Ground texture collapsed to a single noisy texel across the entire 8x8 km world | `buildGround` used `N=51` (`400/50 = 8.0 m` spacing) with `tileUV(wx/8, wz/8)` so `wx/8` and `wz/8` were exact integers at every vertex (`u - floor(u) === 0`) | Switched `buildGround` to per-quad non-shared vertices mapping `[0..1]` cleanly inside each zone's ground tile | fleet/w11 | FIXED

---

## 7. Merge Risks & Orchestrator Notes

1. **`public/workers/chunkWorker.js` (shared with W13):** W11's edits are strictly confined to `groundMeshY`, `buildGround`, `buildBuildings` (base + plinth), `buildWater`, and 2 lines in `buildProps`. W13's LOD/budget edits are in separate blocks (`ring >= 3` culling / worker scheduling). Merge cleanly section-by-section; re-run `node scripts/qa/test_worker_uvs.js` and `node scripts/qa/test_placement.js` after resolving.
2. **Overlap dedup on chunks (W1–W10):** Because W1–W10 own `public/world/chunks/c*.json.gz`, W11 did not commit mutated chunk files. After merging W1–W10, run:
   ```bash
   python3 scripts/pipeline/02_chunks.py --dedup-existing --report research/qa/w11-overlaps-postmerge.json
   ```
   This takes ~19 s, is idempotent, preserves all `hx`/`up` hero records and W1–W10 `t`/`g`/`rt`/`c`/`ov` overrides, and resolves 99.5% of building overlaps.
3. **Ground atlas coordination with W12:** `buildGround` consumes the 4 existing `atlas.json` ground tile names (`dry_grass`, `sand_dirt`, `rock_gravel`, `forest_floor`). If W12 adds a dedicated `urban_hardpack` or `shore_sand` tile to `atlas.json`, updating `ZONE_GROUND_TILE` in `chunkWorker.js` is a 2-line change.
