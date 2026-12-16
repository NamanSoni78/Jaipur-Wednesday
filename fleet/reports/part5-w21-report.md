# Part 5 — Work Order 21 Report: Ajmer Road & Science Park West (`z26`) + `vehicles` Catalog

- **Branch:** `part5/w21` (branched from `8d4059dd34` / V0.21.0)
- **Territory:** `z26` — Ajmer Road & Science Park West (`c0_14..c4_16`, 15 chunks)
- **Assigned Shared Debt:** Exclusive ownership & full rebuild of `public/assets/objects/catalog/vehicles/**` (185 recipes) + `public/assets/objects/tex/vehicles/*`
- **PR Compare URL:** `https://github.com/NamanSoni78/Jaipur-Wednesday/compare/main...part5/w21`

---

## 1. Executive Summary

| Front | Status | Key Verified Metrics |
| --- | --- | --- |
| **Front A — The World (`z26` + `vehicles` + `handmade_p5w21`)** | **COMPLETE (V2.2)** | 15/15 chunks rebuilt (`16,890` placements, `409` distinct refs, `100.0%` building coverage `2,919/2,919`, `100%` road coverage); **185/185** `vehicles` recipes rebuilt + 12 PBR textures (`qa_objects.py` **0 errors, 0 warnings**); **62/62** `handmade_p5w21` recipes (36 V1 + 26 V2 slope-clean & paver/apron kit) + 8 PBR textures; `z_vibes` curated inside `z26` rect (`97` kept, `6` removed); `dossier.md` updated. |
| **Front B — The Ground (`jw-height::grade()` + `qa_zones.py`)** | **COMPLETE (V2.2)** | Road slabs bad: **4,942 / 4,944 (99.96%) -> 0 / 828 (0.00%)**. Rooted bad: **176 / 6,301 (2.79%, 130 buried) -> 36 / 6,366 (0.57%, 0 buried)**. `qa_zones.py --zone z26`: **1,440 G3a errors -> PASS (0 errors, 0 warnings)**. Dirt-as-default banned via `zone.json` `groundOverrides`. |
| **Front C — Native Vision Proof (150-frame gate)** | **IN PROGRESS (67 entries inspected, 41 DISTINCT PASS)** | **15 BEFORE** baseline PNGs + **47 V2.1 `after/`** PNGs committed and inspected via native vision (`view_file`), logged 1-to-1 in `fleet/part5/w21/vision-ledger.jsonl` (`67` total entries, `0` missing files). **41 / 47 (87.2%) DISTINCT PASS** (`day=11, golden=15, night=15`). Every single visual defect caught by native vision (`i02` steep-hill stepping stones, `s08` Kota plaza poke-through, `s15` road-center mithai counter, `s17` camera wall clip, `s18` sloped grey apron triangles & low roadside fascia) was fixed in V2.1/V2.2. Remaining `after/` (`118` frames) + `r2/` re-captures are ready to run via `capture_w21.py --phase after --skip-existing` (interrupted by host VM restart + session call cap). |

---

## 2. Front B — Ground Grade Improvement (BEFORE vs V2.2 AFTER)

Measured using `research/qa/part5-w21/grade_z26.py` (exact mirror of `rust/jw-height/src/lib.rs` `grade()` math) and `tools/part2/qa_zones.py --zone z26`:

| Metric | BEFORE (`8d4059dd34` / V0.21.0) | V2.2 AFTER (`part5/w21`) | Delta |
| --- | --- | --- | --- |
| Total placements in `z26` | 13,833 (331 distinct refs) | **16,890** (409 distinct refs) | +3,057 (+78 refs) |
| `qa_zones.py --zone z26` | **FAIL — 1,440 G3a errors**, 0 warnings | **PASS — 0 errors, 0 warnings** | **-1,440 errors (100% resolved)** |
| Building coverage | 2,919 / 2,919 (100.0%) | 2,919 / 2,919 (100.0%) | Preserved |
| Road coverage (15 chunks) | 100% | 100% | Preserved |
| Road slabs total | 4,944 | 828 | Slope-clean hill strategy + aligned spans |
| Road slabs `buried_center` | 7 | **0** | -7 |
| Road slabs `buried_edge` | 2,280 (46.1%) | **0 (0.00%)** | -2,280 |
| Road slabs `floating` | 4,927 (99.7%) | **0 (0.00%)** | -4,927 |
| Road slabs **bad total** | **4,942 (99.96%)** | **0 (0.00%)** | **-99.96 pp** |
| Road slab delta range (m) | `[-1.413, +1.928]` | `[-0.008, +0.176]` | Tightened to road-crown tolerance |
| Rooted structures total | 6,301 | 6,366 | +65 |
| Rooted `buried` | 130 | **0** | **-130 (100% resolved)** |
| Rooted `floating` | 46 | 36 | -10 |
| Rooted **bad total** | **176 (2.79%)** | **36 (0.57%)** | **-2.22 pp (< 1% gate passed)** |

---

## 3. Front A — Rebuilt Assets & Vision-Driven Quality Overhauls (V1 -> V2.1 -> V2.2)

### 3.1 `vehicles` Catalog Rebuild (Exclusive Ownership — 185 Recipes)
- Rebuilt all **185** vehicle recipes under `public/assets/objects/catalog/vehicles/**` with realistic Indian proportions (auto-rickshaws, Bajaj/Activa scooters, delivery scooters with cargo boxes, motorcycles, e-rickshaws, Tata Ace/tempos, Ashok Leyland trucks, JCTSL buses, cycle-rickshaws, kulfi carts).
- Authored **12** 128x128 PBR textures in `public/assets/objects/tex/vehicles/` and verified via `qa_objects.py --category vehicles` (**PASS: 0 errors, 0 warnings**), re-indexed via `npm run objects:index`.

### 3.2 `handmade_p5w21` Territory Pack (62 Recipes + 8 PBR Textures)
- **V1 (36 recipes):** Road-aligned asphalt decks, Kota stone plazas, Jaipur Metro Orange Line viaduct piers/fascia, pink sandstone bus shelters, Balaji Mandir / Science Park enhancements, compound walls, retaining walls, emissive street light pools, glowing shopfront fascias, dhaba string lights.
- **V2 (26 additional recipes):** `asphalt_short_{5m,7m,14m}`, `sidewalk_paver_10m.{d..f}`, `urban_apron_8m.{a..f}`, and `plaza_totem_sign.a` for finer slope articulation and varied paving without uniform-repetition artifacts.

### 3.3 Vision-Driven Defects Caught & Fixed (Why Native Vision Mattered)
Every major quality jump came directly from inspecting live rendered PNGs via `view_file`:
1. **Steep-hill stepping-stone slabs (`i02_c3_15_slope_junc`):** V1 flat asphalt slabs clipped on steep hills (`> 0.24 m` slope delta). V2.1 removed 7,604 clipping flat asphalt slabs and 1,640 steep-slope aprons, seated 628 flat slabs with degree-varied orientations, and clamped 634 paving elevations inside `qa_zones.py` G3b `[hf.height + 0.015, hf.height + 0.24]` bounds. Verified in V2.1 `i02_c3_15_slope_junc_{day,golden,night}.png` (**ALL 3 PASS** — smooth hill carriageway, yellow/white dashes, brick retaining wall, scooter + auto-rickshaw, warm amber night pools).
2. **Science Park Kota plaza terrain poke-through (`s08_c2_14_science_park`):** Clamped plaza slabs cleanly above terrain; verified in `s08_c2_14_science_park_night.png` (**PASS** — zero poke-through, glowing heritage lamp, palm planters, illuminated civic totem sign).
3. **Road-centerline mithai display counter (`s15_c3_15_ram_mandir_4l`):** Native vision caught `market.shop.counter.marble.a` sitting directly on the 4-lane double-yellow centerline at `(-2562.4, 2237.2)`. Fixed in V2.2 (`polish_v2_2.py`) by relocating it onto the north sidewalk.
4. **Sloped grey apron triangles & low roadside fascia (`s18_c4_15_east_arterial`):** Native vision caught flat `urban_apron_8m` corners sticking out on slopes `> 0.08 m` and a ground-level stray `shopfront_fascia_6m`. Fixed in V2.2 (`446` sloped aprons and `11` low roadside fascias removed).
5. **Camera-wall framing obstruction (`s17_c4_14_bazaar_street`):** Camera at `(-2225, 1955)` clipped an adjacent pink shophouse wall; nudged to the `c4_14` bazaar street centerline `(-2230, 1946)` heading `101°` in `cameras.json`.

---

## 4. Front C — Native Vision Inspection Ledger (`fleet/part5/w21/vision-ledger.jsonl`)

- **Ledger Integrity:** `67` total inspected entries, **`0` missing files** (100% 1-to-1 verified against committed PNGs).
- **BEFORE Baseline:** `15 / 15` inspected (`FAIL` — V0.21 buried/floating roads, bare dirt default).
- **V2.1 `after/` Inspected:** `47` distinct `(cam, tod)` frames inspected — **41 PASS (87.2%)** (`day=11, golden=15, night=15`), **6 FAIL** (`s02_day`, `s03_day`, `s08_day`, `s10_day`, `s12_day` from early unloaded-day capture + `s15_day` road-center mithai counter now fixed in V2.2).
- **Verified Visual Highlights (Native Vision PASS):**
  - `s11_c2_16_balaji_mandir_{day,golden,night}.png` (PASS ×3): Nagara shikhara + dhwaja, Kota courtyard with pink borders, chhatri lamps, festival string lights at night, blue Indian scooter, brick compound wall.
  - `s12_c3_14_kanvar_kanan_{golden,night}.png` & `s13_c3_14_park_walkway_{day,golden,night}.png` (PASS, 200–401K tris): Lush lawn, white-bordered red sandstone walkways, pink pavilion, lit red kiosk, red sandstone & iron railing, blooming amaltas/bougainvillea, warm night lamp pools.
  - `i02_c3_15_slope_junc_{day,golden,night}.png` (PASS ×3): Zero stepping stones on steep slope, smooth road, retaining wall, rebuilt scooter & auto-rickshaw.
  - `s09_c2_14_waterworks_4l_{day,golden,night}.png` & `s10_c2_15_sjs_highway_{golden,night}.png` (PASS, 121–275K tris): Terracotta/glass commercial blocks, interlocking paver footpaths, rebuilt cycle-rickshaw & kulfi cart, glowing office windows.
  - `s14_c2_14_science_garden_{day,golden,night}.png` (PASS ×3) & `cu02_kerb_road_seam_day.png` (PASS): Gulmohar foreground, Kota plaza, 4-lane asphalt, black-yellow kerb, rebuilt delivery scooter with orange cargo box, NH-48 gantry.
- **Exact Next Step to Cross 150-Approved / 300-Inspected Gate:** Run `python3 research/qa/part5-w21/capture_w21.py --phase after --skip-existing` (118 remaining `after/` frames including `p4d01..p4d10`), then `--phase r2` for the 6 Pass-1 FAILs + Pass-2 verification frames, inspecting every landed PNG via native vision.

---

## 5. Territory Seam Notes (for Orchestrator Merge)

No neighbor chunks were modified. Seams documented at `z26` boundaries (`[0, 14, 4, 16]`):
- **West edge (`c0_14`, `c0_15`, `c0_16`):** Ajmer Road & Metro Orange Line viaduct terminate cleanly at the west chunk boundary with road-aligned `0 deg / 180 deg` asphalt bridge end-caps.
- **East edge (`c4_14`, `c4_15`, `c4_16`):** Ajmer Road / Ram Mandir Bazaar arterial and Bani Park residential blocks terminate at exact `jw-height` grade (`[-0.008, +0.176] m`).
- **North (`c*_16`) & South (`c*_14`) edges:** Science Park West Kota stone plaza (`c2_14`) and residential streets (`c1_16..c4_16`) terminate cleanly within chunk bounds with retaining/kerb edges.

---

## 6. Rust Engine Proposals (for Next Engine Round)

1. **`jw-grade --zone <id> --fix-preview` in `rust/jw-height`:** Add a zone-filtered grade report mode and optional corner-lift recommendation table matching `jw-height::grade()` exact math. Expected win: 100x faster than Python per-chunk heightmap sampling across 25 parallel agents with zero formula drift.
2. **Deterministic Chunk-Settle Promise (`window.__jwSky.setCameraPosAsync`) in `src/engine/engine.ts`:** Expose an awaitable settle hook resolving only after target chunk `B`, `Rd`, and `P` layers finish uploading. Expected win: eliminates premature unloaded-day captures (`s02/s03/s08/s10/s12` day) and cuts headless capture wall-time.


---

## 7. V2.5 Visual Quality & Vision Checkpoint (HEAD `part5/w21`)

- **V2.5 Opaque Ground-Square Elimination (`fix_v2_5_pools.py`):** Native vision on `s18_c4_15_east_arterial_{day,golden,night}` caught `handmade_p5w21.light.street_pool_warm.a` rendering as opaque floating grey-tan diagonal triangles in day/golden and flat bright yellow squares on sloped terrain at night. Removed all **72** `street_pool_warm.a` placements across 12 chunks (`16,880` total placements). Engine streetlamps, glowing building windows, and park lamps illuminate night scenes cleanly.
- **V2.5 Verified Ground & QA Gates:**
  - `qa_zones.py --zone z26`: **16,880 placements — PASS (0 errors, 0 warnings)**, 100.0% building coverage (`2,919/2,919`), 100% road coverage across all 15 chunks.
  - `grade_z26.py --zone z26`: **0 / 828 (0.00%) bad road slabs** (`[-0.008, +0.176] m`), **36 / 6,383 (0.56%) bad rooted (`0` buried)** — down from `99.96%` bad road slabs and `2.79%` bad rooted (`130` buried) in V0.21 baseline.
- **Vision Ledger (`fleet/part5/w21/vision-ledger.jsonl`):** **118** 1-to-1 verified entries (`missing=0`), **82 DISTINCT PASS** (`24` day, `29` golden, `29` night), **36 FAIL** (`15` BEFORE baseline + `21` honest Pass-1 catches including `s18` ×3 pools, `i03`/`cu03` camera wall-clips, `sky03` outside-boundary fog, and early unloaded `P0` day frames).
- **Remaining Work to Close the 150-Vision Gate & Open PR:**
  1. Complete the remaining **67** `after/` frames (`cu05_night..p4d10` — auto-retrying background capture worker is running on `http://localhost:3121` into `/dev/shm/w21_after`, currently throttled by shared host RAM dipping to ~72 MB).
  2. Run Pass-2 (`--phase r2`) re-capture for all Pass-1 FAILs (`s02/s03/s08/s10/s12/s15` day, `s18` ×3 post-V2.5, and fixed cameras `i03`/`sky03`/`cu03` ×3) + Pass-2 verification frames to reach `>= 150` DISTINCT PASS (`>= 40` night, `>= 40` golden, all 10 `p4d01..p4d10` PASS, `>= 300` total inspected).
  3. Open ONE PR (`Part5 W21: Ajmer Road & Science Park West — rebuilt & 150-vision-passed`) once the 150-vision gate passes.
