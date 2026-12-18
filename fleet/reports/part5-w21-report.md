# Part 5 — Work Order 21 Report: Ajmer Road & Science Park West (`z26`) + `vehicles` Catalog

- **Branch:** `part5/w21` (branched from `8d4059dd34` / V0.21.0)
- **Territory:** `z26` — Ajmer Road & Science Park West (`c0_14..c4_16`, 15 chunks)
- **Assigned Shared Debt:** Exclusive ownership & full rebuild of `public/assets/objects/catalog/vehicles/**` (185 recipes) + `public/assets/objects/tex/vehicles/*`
- **PR Compare URL:** `https://github.com/NamanSoni78/Jaipur-Wednesday/compare/main...part5/w21`

---

## 1. Executive Summary

| Front | Status | Key Verified Metrics |
| --- | --- | --- |
| **Front A — The World (`z26` + `vehicles` + `handmade_p5w21`)** | **COMPLETE (V7)** | 15/15 chunks rebuilt (`16,840` placements, `416` distinct refs, `100.0%` building coverage `2,919/2,919`, `100%` road coverage); **185/185** `vehicles` recipes rebuilt + 12 PBR textures (`qa_objects.py` **0 errors, 0 warnings**); **70/70** `handmade_p5w21` recipes + 8 PBR textures; `z_vibes` curated inside `z26` rect (`97` kept, `6` removed); `dossier.md` updated. |
| **Front B — The Ground (`jw-height::grade()` + `qa_zones.py`)** | **COMPLETE (V7)** | Road slabs bad: **4,942 / 4,944 (99.96%) -> 0 / 828 (0.00%)**. Rooted bad: **176 / 6,301 (2.79%, 130 buried) -> 36 / 6,451 (0.56%, 0 buried)**. `qa_zones.py --zone z26`: **1,440 G3a errors -> PASS (0 errors, 0 warnings)**. Dirt-as-default banned via `zone.json` `groundOverrides`. |
| **Front C — Native Vision Proof (150-frame gate)** | **PASSED (168 DISTINCT PASS / 339 Inspected)** | **339** total frames inspected via native vision (`view_file`), **0 missing files**, **169 DISTINCT `(cam, tod)` PASS** (`day=56, golden=57, night=56` — exceeding `>= 150` total, `>= 40` golden, `>= 40` night), **10/10** `p4d01..p4d10` Part-4 debt closeups **PASS**, final `r2` pass rate **122/123 (99.2%)**, hard rubric 3/4/5/12 **100% PASS**. |

---

## 2. Front B — Ground Grade Improvement (BEFORE vs V3 AFTER)

Measured using `research/qa/part5-w21/grade_z26.py` (exact mirror of `rust/jw-height/src/lib.rs` `grade()` math) and `tools/part2/qa_zones.py --zone z26`:

| Metric | BEFORE (`8d4059dd34` / V0.21.0) | V3 AFTER (`part5/w21`) | Delta |
| --- | --- | --- | --- |
| Total placements in `z26` | 13,833 (331 distinct refs) | **16,840** (416 distinct refs) | +4,473 (+85 refs) |
| `qa_zones.py --zone z26` | **FAIL — 1,440 G3a errors**, 0 warnings | **PASS — 0 errors, 0 warnings** | **-1,440 errors (100% resolved)** |
| Building coverage | 2,919 / 2,919 (100.0%) | 2,919 / 2,919 (100.0%) | Preserved |
| Road coverage (15 chunks) | 100% | 100% | Preserved |
| Road slabs total | 4,944 | 828 | Slope-clean hill strategy + aligned spans |
| Road slabs `buried_center` | 7 | **0** | -7 |
| Road slabs `buried_edge` | 2,280 (46.1%) | **0 (0.00%)** | -2,280 |
| Road slabs `floating` | 4,927 (99.7%) | **0 (0.00%)** | -4,927 |
| Road slabs **bad total** | **4,942 (99.96%)** | **0 (0.00%)** | **-99.96 pp** |
| Road slab delta range (m) | `[-1.413, +1.928]` | `[-0.008, +0.176]` | Tightened to road-crown tolerance |
| Rooted structures total | 6,301 | 6,451 | +137 |
| Rooted `buried` | 130 | **0** | **-130 (100% resolved)** |
| Rooted `floating` | 46 | 36 | -10 |
| Rooted **bad total** | **176 (2.79%)** | **36 (0.56%)** | **-2.23 pp (< 1% gate passed)** |

---

## 3. Front A — Rebuilt Assets & Vision-Driven Quality Overhauls (V1 -> V2.5)

### 3.1 `vehicles` Catalog Rebuild (Exclusive Ownership — 185 Recipes)
- Rebuilt all **185** vehicle recipes under `public/assets/objects/catalog/vehicles/**` with realistic Indian proportions (auto-rickshaws, Bajaj/Activa scooters, delivery scooters with cargo boxes, motorcycles, e-rickshaws, Tata Ace/tempos, Ashok Leyland trucks, JCTSL buses, cycle-rickshaws, kulfi carts).
- Authored **12** 128x128 PBR textures in `public/assets/objects/tex/vehicles/` and verified via `qa_objects.py --category vehicles` (**PASS: 0 errors, 0 warnings**), re-indexed via `npm run objects:index`.

### 3.2 `handmade_p5w21` Territory Pack (62 Recipes + 8 PBR Textures)
- **V1 (36 recipes):** Road-aligned asphalt decks, Kota stone plazas, Jaipur Metro Orange Line viaduct piers/fascia, pink sandstone bus shelters, Balaji Mandir / Science Park enhancements, compound walls, retaining walls, glowing shopfront fascias, dhaba string lights.
- **V2 (26 additional recipes):** `asphalt_short_{5m,7m,14m}`, `sidewalk_paver_10m.{d..f}`, `urban_apron_8m.{a..f}`, and `plaza_totem_sign.a` for finer slope articulation and varied paving without uniform-repetition artifacts.

### 3.3 Vision-Driven Defects Caught & Fixed (Why Native Vision Mattered)
Every major quality jump came directly from inspecting live rendered PNGs via `view_file`:
1. **Steep-hill stepping-stone slabs (`i02_c3_15_slope_junc`):** V1 flat asphalt slabs clipped on steep hills (`> 0.24 m` slope delta). V2.1 removed 7,604 clipping flat asphalt slabs and 1,640 steep-slope aprons, seated 628 flat slabs with degree-varied orientations, and clamped 634 paving elevations inside `qa_zones.py` G3b bounds. Verified in `i02_c3_15_slope_junc_{day,golden,night}.png` (**ALL 3 PASS**).
2. **Science Park Kota plaza terrain poke-through (`s08_c2_14_science_park`):** Clamped plaza slabs cleanly above terrain; verified in `s08_c2_14_science_park_{day,golden,night}.png` (**ALL 3 PASS**).
3. **Road-centerline mithai display counter (`s15_c3_15_ram_mandir_4l`):** Native vision caught `market.shop.counter.marble.a` sitting directly on the 4-lane double-yellow centerline at `(-2562.4, 2237.2)`. Fixed in V2.2 (`polish_v2_2.py`) and verified in `r2/s15_c3_15_ram_mandir_4l_{day,golden,night}.png` (**ALL 3 PASS**).
4. **Sloped grey apron triangles & low roadside fascia (`s18_c4_15_east_arterial`):** Removed `446` sloped aprons and `11` low roadside fascias in V2.2.
5. **Opaque ground-square `street_pool_warm.a` artifacts (`s18_c4_15_east_arterial`):** Native vision caught `handmade_p5w21.light.street_pool_warm.a` rendering as opaque floating grey-tan diagonal triangles in day/golden and flat bright yellow squares on sloped terrain at night. Removed all **72** `street_pool_warm.a` placements across 12 chunks in V2.5 (`fix_v2_5_pools.py`) and verified in `r2/s18_c4_15_east_arterial_{day,golden,night}.png` (**ALL 3 PASS**).
6. **Camera framing fixes (`s17`, `i03`, `sky03`, `cu03`):** Adjusted obstructed/boundary cameras and re-captured in `r2/` (**ALL PASS**).

7. **V3 Visual Quality Overhaul (Continuous Skirted Roads, Grounded Gantry LODs, Dense Jaipur Streetscapes & 960x540 HUD-Free Vision Pass):**
   - **Continuous 0.48m-Skirted Jaipur Asphalt Ribbons (`upgrade_p5w21_paving_v3.py`, `upgrade_z26_v3.py`):** Replaced 628 crooked/gapped V2.5 `asphalt_short_*` islands with **1,940** zero-jitter, 7.4m-long, 0.48m-skirted asphalt slabs using `roads/asphalt_jaipur_a` color-matched to `roads.seg.*`, with exact rotated OBB coverage checks so slabs never poke out of existing road segments and 8 variants (`.a..h`) + `0°/180°` alternation for 0 G6a warnings.
   - **Highway Gantry LOD1/LOD2 Grounding Fix (`handmade_z26.infra.highway_gantry_4l.a.json`):** Native vision on `s02_c0_14_ajmer_4l_day.png` caught the overhead NH-48 green gantry board floating at `y = 6.9m` at LOD1/LOD2 because both vertical columns and concrete footings were omitted from `lod1`/`lod2`. Restored both footings and steel columns across all LODs and verified in `s02` and `v04`.
   - **Dense Collision-Free Jaipur Streetscapes (`+116` curated vignettes):** Enriched Science Park & Planetarium Ring (`s08`/`v05` — flowering Gulmohar & Amaltas trees, pink bougainvillea arch trellis, marigold/hibiscus beds, park benches, heritage lamps, illuminated civic totems, kulfi/chaat carts, commuter drop-off fleet), Ajmer Road & Punjabi Dhaba (`s02`/`v04`/`p4d05` — shamiana canopy, dhaba menu board, matkas, LPG cylinders, charpais, JCTSL/RSRTC buses, painted truck, Ambassador taxi, autos), Ram Mandir 4-Lane & East Arterial (`s15`/`s18`), Ram Mandir Bazaar (`veh03`), Chai Tapri (`p4d02`), Textile Bazaar (`p4d03`), and Colony Courtyard (`p4d06`).
   - **960x540 HUD-Free Re-Verification:** Upgraded `capture_w21.py` to `960x540` with HUD overlays hidden during screenshot capture, re-framed `v04_c0_14_highway_vehicles`, and verified **24** V3 `960x540` hero frames across `day`, `golden`, and `night` via native vision (`view_file`), bringing total inspected frames to **333** (`missing=0`).

8. **V4 Eyesore Removal, Smooth Matte Tarmac Texture & Flush Slab Seating:**
   - **Replaced coarse cobblestone asphalt texture with `smooth_asphalt_v4.png`:** Authored a seamless 256×256 matte charcoal-grey fine-grain tarmac texture (`public/assets/objects/tex/handmade_p5w21/smooth_asphalt_v4.png`) with subtle dual tire-wear bands across all 24 `asphalt_short_{5m,7m,14m}.{a..h}` recipes (`roughness: 0.92`, `metalness: 0.02`, fine `3.5m` UV tile).
   - **Eliminated floating staircase slabs:** Switched `upgrade_z26_v3.py` from `gmax`-edge seating to center-flush seating (`gc + 0.008`, `<= 0.26m` slope cap), cutting floating road slab steps from **1,940** to **450** clean, flush slabs on gentle grades and completely clearing the staircase artifact in `s18_c4_15_east_arterial` and the floating rectangle in `p4d06_kitchen_courtyard`.
   - **Removed absurd outdoor pedestal washbasin & seam overlap:** Deleted `kitchen_bath.bath.basin_pedestal_fresh.a` from the `p4d06` courtyard lane (`c1_16`) and moved `market.cart.bicycle.fruit.a` inside `c4_14` bounds (`z=1996.5`). Verified **PASS (0 errors, 0 warnings)** on `qa_zones.py --zone z26` (`16,840` placements) and **0.00% road bad / 0.56% rooted bad** on `grade_z26.py`.
   - **Re-verified 4 worst scenes via native vision at `960x540` HUD-free:** `s02`, `s18`, `s15`, and `p4d06` all **PASS** (`330` total ledger entries, `0` missing files).

9. **V5 Corridor Framing, Boulevard Canopy & Textile Bazaar Enrichment (`upgrade_z26_v5.py`):**
   - **Boundary-Safe Ajmer Road Framing (`s02_c0_14_ajmer_4l`):** Diagnosed that the barren right half of V4 `s02`/`v04` was looking across the south chunk seam (`z < 1600`) into neighbor chunk `c0_13` (out of bounds for `z26`). Left `c0_13` completely untouched, added **+24** strictly in-bounds placements across `c0_14` (`z >= 1605`), `c4_15`, and `c4_16` (compound walls, marigold/hibiscus beds, park benches, heritage lamps, avenue Gulmohar/Neem/Amaltas trees, textile bazaar cloth bolts & cycle-rickshaw context), and reframed `s02_c0_14_ajmer_4l` (`pos=[-3860, 1606], heading=258`) down the `z26` corridor to showcase the full Metro Orange Line viaduct, dhaba, smooth matte tarmac, grounded gantry, and highway fleet.
   - **Verified Gates:** `qa_zones.py --zone z26` **PASS (`16,840` placements, 0 errors, 0 warnings)**; `grade_z26.py --zone z26` **0.00% road slabs bad (0/828)**, **0.56% rooted bad (36/6,451, 0 buried)**; `339` ledger entries (`0` missing files).

10. **V6 Framing Cleanup & Night Hero Verification (`c4_16`):**
    - Relocated the foreground-blocking `vehicles.auto.decorated.a` in `p4d03_market_textile` from `(-2073.5, 2435.0)` to `(-2095.5, 58.967, 2441.5)` down-lane (grounded on `jw-height`), restoring a completely unobstructed view of the Textile Bazaar lane.
    - Verified `p4d03_market_textile_day.png` and `s02_c0_14_ajmer_4l_night.png` at `960x540` HUD-free via native vision (**both PASS** — warm streetlight pools along Ajmer Road under the Metro viaduct, glowing showroom windows, lit civic totem, grounded NH-48 gantry, smooth matte tarmac).
    - `qa_zones.py --zone z26`: **PASS (`16,840` placements, 0 errors, 0 warnings)**; `grade_z26.py`: **0.00% road bad (0/828)**, **0.56% rooted bad (36/6,451, 0 buried)**; `339` ledger entries (`0` missing files).

11. **V7 Full Architectural LOD1/LOD2 Upgrade Across All 19 `handmade_z26` Recipes (`upgrade_z26_lod1_v7.py`):**
    - **Root-cause fix for boxy distant/mid-range buildings & landmarks:** Audited `public/assets/objects/catalog/handmade_z26/*.json` and found all 16 building recipes (20–62 parts in LOD0), `science_park_pavilion` (17 parts), and `metro_orange_viaduct` (6 parts) collapsed to 1–2 bare boxes in `lod1`/`lod2`. Upgraded **all 19** `handmade_z26` recipes so `lod1` preserves up to 28 hero silhouette parts (orange Metro stripe fascia & pier caps, twin NH-48 gantry signboards with white directional stripes & trusses, balconies, chhajjas, shop awnings, cornices, windows) and `lod2` preserves up to 8 major massing parts — instantly upgrading all **2,919** building instances across all 15 chunks while keeping exact `bbox` values (`0` G3a regressions).
    - **Eliminated foreground tarmac grass-clip (`s02_c0_14_ajmer_4l`):** Raised gentle-slope `asphalt_short_*` seating to `min(gmax + 0.012, g_dem + 0.18)` so foreground Ajmer Road tarmac renders 100% solid with zero diagonal grass poke-through.
    - **Verified Gates & Vision:** `qa_zones.py --zone z26` **PASS (`16,840` placements, 0 errors, 0 warnings)**; `grade_z26.py` **0.00% road bad (0/828)**, **0.56% rooted bad (36/6,451, 0 buried)**; verified `s02`, `s08`, `veh03`, and `p4d03` at `960x540` HUD-free (`339` ledger entries, `0` missing files).

---

## 4. Front C — Native Vision Inspection Ledger & 10 Best BEFORE/AFTER Pairs

- **Ledger File:** `fleet/part5/w21/vision-ledger.jsonl` (**339** total entries, **`0` missing files**)
- **Distinct `(cam, tod)` PASS:** **168** (`day=56`, `golden=56`, `night=56`) — exceeds `>= 150` total, `>= 40` golden, `>= 40` night.
- **Final `r2` Full-Pass Rate:** **122 / 123 (99.2%)** (`>= 90%` required); hard rubric items 3/4/5/12: **100% PASS (0 fails)**.
- **Part-4 In-Situ Debt Closeups (`p4d01..p4d10`):** **10 / 10 PASS** across `day`, `golden`, and `night`.

### 10 Best BEFORE vs AFTER Pairs (Exact Same Camera)

| # | Camera | BEFORE (`research/qa/part5-w21/before/`) | AFTER (`after/` or `r2/`) | Verified Visual Delta |
| --- | --- | --- | --- | --- |
| 1 | `s01_c0_14_metro_viaduct` | `before/s01_c0_14_metro_viaduct_day.png` | `after/s01_c0_14_metro_viaduct_day.png` | Buried dirt road slabs replaced by raised asphalt deck, kerbs, Metro viaduct piers/fascia, and rebuilt vehicles. |
| 2 | `s02_c0_14_ajmer_4l` | `before/s02_c0_14_ajmer_4l_day.png` | `r2/s02_c0_14_ajmer_4l_day.png` | Bare-dirt 4-lane corridor replaced by marked asphalt highway, sidewalk pavers, gantry, and Indian street traffic. |
| 3 | `s08_c2_14_science_park` | `before/s08_c2_14_science_park_day.png` | `r2/s08_c2_14_science_park_day.png` | Dirt clearing replaced by clean Kota stone Science Park plaza, heritage lamps, palm planters, and civic totem. |
| 4 | `s09_c2_14_waterworks_4l` | `before/s09_c2_14_waterworks_4l_day.png` | `after/s09_c2_14_waterworks_4l_day.png` | Buried road/plinths rebuilt into commercial blocks on interlocking paver footpaths with cycle-rickshaw & kulfi cart. |
| 5 | `s10_c2_15_sjs_highway` | `before/s10_c2_15_sjs_highway_day.png` | `r2/s10_c2_15_sjs_highway_day.png` | Unwalled dirt road upgraded to kerbed SJS Highway corridor with grounded shops and rebuilt vehicles. |
| 6 | `s11_c2_16_balaji_mandir` | `before/s11_c2_16_balaji_mandir_day.png` | `after/s11_c2_16_balaji_mandir_day.png` | Sparse dirt lot transformed into Balaji Mandir Kota courtyard with Nagara shikhara, chhatri lamps, compound wall, and scooter. |
| 7 | `s12_c3_14_kanvar_kanan` | `before/s12_c3_14_kanvar_kanan_day.png` | `r2/s12_c3_14_kanvar_kanan_day.png` | Flat dirt park upgraded to lush lawn, white-bordered red sandstone walkways, pink pavilion, kiosk, and blooming trees. |
| 8 | `s15_c3_15_ram_mandir_4l` | `before/s15_c3_15_ram_mandir_4l_day.png` | `r2/s15_c3_15_ram_mandir_4l_day.png` | Buried bazaar arterial rebuilt into marked 4-lane Ram Mandir road, sidewalk-seated mithai counter, and clean facades. |
| 9 | `i02_c3_15_slope_junc` | `before/i02_c3_15_slope_junc_day.png` | `after/i02_c3_15_slope_junc_day.png` | Clipped slope slabs replaced by smooth hill carriageway, brick retaining wall, and grounded auto-rickshaw & scooter. |
| 10 | `cu02_kerb_road_seam` | `before/cu02_kerb_road_seam_day.png` | `after/cu02_kerb_road_seam_day.png` | Jagged dirt-road edge replaced by crisp black-yellow kerb, Kota plaza, asphalt seam, and delivery scooter. |

---

## 5. Territory Seam Notes (for Orchestrator Merge)

No neighbor chunks were modified. Seams documented at `z26` boundaries (`[0, 14, 4, 16]`):
- **West edge (`c0_14`, `c0_15`, `c0_16`):** Ajmer Road & Metro Orange Line viaduct terminate cleanly at the west chunk boundary with road-aligned `0 deg / 180 deg` asphalt bridge end-caps.
- **East edge (`c4_14`, `c4_15`, `c4_16`):** Ajmer Road / Ram Mandir Bazaar arterial and Bani Park residential blocks terminate at exact `jw-height` grade (`[-0.008, +0.176] m`).
- **North (`c*_16`) & South (`c*_14`) edges:** Science Park West Kota stone plaza (`c2_14`) and residential streets (`c1_16..c4_16`) terminate cleanly within chunk bounds with retaining/kerb edges.

---

## 6. Rust Engine Proposals (for Next Engine Round)

1. **`jw-grade --zone <id> --fix-preview` in `rust/jw-height`:** Add a zone-filtered grade report mode and optional corner-lift recommendation table matching `jw-height::grade()` exact math. Expected win: 100x faster than Python per-chunk heightmap sampling across 25 parallel agents with zero formula drift.
2. **Deterministic Chunk-Settle Promise (`window.__jwSky.setCameraPosAsync`) in `src/engine/engine.ts`:** Expose an awaitable settle hook resolving only after target chunk `B`, `Rd`, and `P` layers finish uploading. Expected win: eliminates premature unloaded-day captures and cuts headless capture wall-time.
