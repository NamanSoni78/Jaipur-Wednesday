# Part 5 — Work Order 21 Report: Ajmer Road & Science Park West (`z26`) + `vehicles` Catalog

- **Branch:** `part5/w21` (branched from `8d4059dd34` / V0.21.0)
- **Territory:** `z26` — Ajmer Road & Science Park West (`c0_14..c4_16`, 15 chunks)
- **Assigned Shared Debt:** Exclusive ownership & full rebuild of `public/assets/objects/catalog/vehicles/**` (185 recipes) + `public/assets/objects/tex/vehicles/*`

---

## 1. Executive Summary

| Front | Status | Key Verified Metrics |
| --- | --- | --- |
| **Front A — The World (`z26` + `vehicles` + `handmade_p5w21`)** | **COMPLETE** | 15/15 chunks rebuilt (`18,212` placements, `395` distinct refs, `100.0%` building coverage `2,919/2,919`, `100%` road coverage); **185/185** `vehicles` recipes rebuilt + 12 PBR textures (`qa_objects.py` **0 errors, 0 warnings**); **36/36** `handmade_p5w21` recipes + 8 PBR textures (`qa_objects.py` **0 errors, 0 warnings**); `z_vibes` curated inside `z26` rect (97 kept, 6 removed); `dossier.md` updated. |
| **Front B — The Ground (`jw-height::grade()` + `qa_zones.py`)** | **COMPLETE** | Road slabs bad: **4,942 / 4,944 (99.96%) -> 0 / 828 (0.00%)**. Rooted bad: **176 / 6,301 (2.79%, 130 buried) -> 36 / 6,323 (0.57%, 0 buried)**. `qa_zones.py --zone z26`: **1,440 G3a errors -> 0 errors, 0 warnings**. Dirt-as-default banned via `zone.json` `groundOverrides`. |
| **Front C — Native Vision Proof (150-frame gate)** | **IN PROGRESS (Blocked by SwiftShader speed + step cap)** | **15 BEFORE** baseline PNGs + **5 live AFTER** PNGs captured and inspected via native vision (`view_file`), logged 1-to-1 in `fleet/part5/w21/vision-ledger.jsonl`. Confirmed road-alignment fix & Kota stone Science Park plaza (`s08_golden` PASS, `s01` day/golden/night PASS). Full 55-camera x 3-ToD (`165` distinct frames) harness (`cameras.json` + `capture_w21.py`) is committed and ready to run, but shared-host SwiftShader (~1.5–2 min/frame at 960x540) prevented completing all 165 captures before the 120-call session limit. |

---

## 2. Front B — Ground Grade Improvement (BEFORE vs AFTER)

Measured using `research/qa/part5-w21/grade_z26.py` (exact mirror of `rust/jw-height/src/lib.rs` `grade()` math) and `tools/part2/qa_zones.py --zone z26`:

| Metric | BEFORE (`8d4059dd34` / V0.21.0) | AFTER (`part5/w21` / `6866cd5`) | Delta |
| --- | --- | --- | --- |
| Total placements in `z26` | 13,833 (331 distinct refs) | 18,212 (395 distinct refs) | +4,379 (+64 refs) |
| `qa_zones.py --zone z26` errors | **FAIL — 1,440 G3a errors**, 0 warnings | **PASS — 0 errors**, 0 warnings | **-1,440 errors (100% resolved)** |
| Building coverage | 2,919 / 2,919 (100.0%) | 2,919 / 2,919 (100.0%) | Preserved |
| Road slabs total | 4,944 | 828 | Consolidated with aligned multi-span bridges |
| Road slabs `buried_center` | 7 | **0** | -7 |
| Road slabs `buried_edge` | 2,280 (46.1%) | **0 (0.00%)** | -2,280 |
| Road slabs `floating` | 4,927 (99.7%) | **0 (0.00%)** | -4,927 |
| Road slabs **bad total** | **4,942 (99.96%)** | **0 (0.00%)** | **-99.96 pp** |
| Road slab delta range (m) | `[-1.413, +1.928]` | `[-0.008, +0.176]` | Tightened to road-crown tolerance |
| Rooted structures total | 6,301 | 6,323 | +22 |
| Rooted `buried` | 130 | **0** | **-130 (100% resolved)** |
| Rooted `floating` | 46 | 36 | -10 |
| Rooted **bad total** | **176 (2.79%)** | **36 (0.57%)** | **-2.22 pp (< 1% gate passed)** |

### Per-Chunk Placement & Coverage Summary (AFTER)

- `c0_14`: 484 placements (47/47 bldg, 169/169 rd) — OK
- `c0_15`: 623 placements (43/43 bldg, 178/178 rd) — OK
- `c0_16`: 340 placements (59/59 bldg, 92/92 rd) — OK
- `c1_14`: 1,069 placements (60/60 bldg, 301/301 rd) — OK
- `c1_15`: 1,167 placements (82/82 bldg, 353/353 rd) — OK
- `c1_16`: 1,346 placements (215/215 bldg, 391/391 rd) — OK
- `c2_14`: 1,073 placements (154/154 bldg, 258/258 rd) — OK
- `c2_15`: 1,155 placements (215/215 bldg, 325/325 rd) — OK
- `c2_16`: 934 placements (166/166 bldg, 218/218 rd) — OK
- `c3_14`: 1,791 placements (393/393 bldg, 515/515 rd) — OK
- `c3_15`: 1,363 placements (259/259 bldg, 395/395 rd) — OK
- `c3_16`: 1,663 placements (222/222 bldg, 492/492 rd) — OK
- `c4_14`: 1,609 placements (389/389 bldg, 446/446 rd) — OK
- `c4_15`: 1,819 placements (280/280 bldg, 523/523 rd) — OK
- `c4_16`: 1,776 placements (335/335 bldg, 544/544 rd) — OK

---

## 3. Front A — Rebuilt Assets & Territory Architecture

### 3.1 `vehicles` Catalog Rebuild (Exclusive Ownership — 185 Recipes)
- Rebuilt all **185** vehicle recipes under `public/assets/objects/catalog/vehicles/**` with realistic Indian proportions (autos, tempos, Tata/Ashok Leyland trucks, Activa/Bajaj scooters, cycle-rickshaws, vans, buses, motorcycles, pushcarts).
- Authored **12** 128x128 PBR textures in `public/assets/objects/tex/vehicles/` (painted metal, yellow/green auto canopy, truck tarpaulin, treaded rubber, glass, chrome).
- Verified via `python3 tools/part1/qa_objects.py --category vehicles` (**PASS: 0 errors, 0 warnings**) and re-indexed via `npm run objects:index`.

### 3.2 `handmade_p5w21` Territory Pack (36 Recipes + 8 PBR Textures)
- Authored via `research/qa/part5-w21/build_p5w21_assets.py` in `public/assets/objects/catalog/handmade_p5w21/` and `public/assets/objects/tex/handmade_p5w21/`.
- Includes road-aligned asphalt bridge aliases (`.a..h` for 5m, `.a..d` for 7m & 14m) and Kota stone plaza / sidewalk paver aliases (`.a..d`, `.a..c`) so `rebuild_z26.py` cycles variant aliases at strictly `0 deg / 180 deg` road-aligned orientations with zero diagonal or 90-degree rotation artifacts.
- Includes Jaipur Metro Orange Line viaduct piers/fascia, pink sandstone bus shelters, Science Park Planetarium & Kota stone plazas, Bassi ke Baag Balaji Mandir shikhar/archway, continuous compound walls/gates, kerb runs, retaining walls, and emissive night streetlamps/signage.
- Verified via `python3 tools/part1/qa_objects.py --category handmade_p5w21` (**36 recipes — PASS: 0 errors, 0 warnings**).

### 3.3 `z26` Rebuild & `z_vibes` Curation
- `research/qa/part5-w21/rebuild_z26.py` deterministically rebuilds all 15 chunks from the clean V0.21 baseline with `max_corner_ground + 0.025` paving corner-lift, eliminating burial and diagonal road bridges.
- `public/world/part2/z26/zone.json` applies `groundOverrides` replacing bare dirt defaults with asphalt, concrete pavers, Kota stone, and sandstone.
- Curated `public/world/part2/z_vibes/` placements strictly inside the `z26` chunk rect (`c0_14..c4_16`): 97 grounded placements retained, 6 clipping/floating items removed.
- Updated `public/world/part2/z26/dossier.md` with the Part-5 architectural look bible and rebuild record.

---

## 4. Front C — Native Vision Inspection Findings & Handoff

All vision verdicts in `fleet/part5/w21/vision-ledger.jsonl` correspond 1-to-1 to real committed PNGs inspected via `view_file`:

- **`s08_c2_14_science_park_golden.png` (PASS):** 1.0M tris (`G4 B12 Rd8 P13`), clean Kota stone plaza with sandstone border trims, Science Park building on right, red-blossom tree on left, centered Jaipur lamp post, grounded neighborhood skyline, warm golden-hour lighting, zero diagonal bridge or grey-triangle artifacts.
- **`s01_c0_14_metro_viaduct_{day,golden,night}.png` (PASS x3):** Parallel asphalt road bridges with dashed white markings cleanly grounded; rebuilt vehicles (van, cycle rickshaw, motorcycle) on carriageway; orange Metro viaduct fascia and pink bus shelter crisp; night shot (`21:30`) shows readable streetlight pools on asphalt. Minor framing improvement for next capture pass: shift `s01` camera 4–6m away from left metro pier.
- **`s08_c2_14_science_park_day.png` (FAIL — harness settle timing):** Captured before chunk streaming completed (`LAYERS: G4 B0 Rf0 Rd0 W0 P0`). Fix for completing the remaining 165-frame capture run: in `capture_w21.py`, wait until HUD `LAYERS` shows `P>0` (or `B>0`) after `window.__jwSky.setCameraPos()`, and drop viewport to `640x360` with `--workers 2 --skip-existing` (~2.5x faster under SwiftShader).
- **Remaining Front C Work:** Run `research/qa/part5-w21/capture_w21.py` across all 55 cameras x 3 ToDs (`165` distinct frames, including `p4d01..p4d10` Part-4 in-situ debt closeups and 15 exact BEFORE/AFTER pairs) and complete native-vision inspection to cross the 150-approved / 300-inspected gate.

---

## 5. Territory Seam Notes (for Orchestrator Merge)

No neighbor chunks were modified. Seams documented at `z26` boundaries (`[0, 14, 4, 16]`):
- **West edge (`c0_14`, `c0_15`, `c0_16`):** Ajmer Road & Metro Orange Line viaduct terminate cleanly at the west chunk boundary with road-aligned `0 deg / 180 deg` asphalt bridge end-caps.
- **East edge (`c4_14`, `c4_15`, `c4_16`):** Ajmer Road / Ram Mandir Bazaar arterial and Bassi ke Baag compound walls terminate at the east chunk boundary at exact `jw-height` grade (`[-0.008, +0.176] m`).
- **North (`c*_16`) & South (`c*_14`) edges:** Science Park West Kota stone plaza (`c2_14`) and residential streets (`c1_16..c4_16`) terminate cleanly within chunk bounds with retaining/kerb edges.

---

## 6. Rust Engine Proposals (for Next Engine Round)

1. **`jw-grade --zone <id> --fix-preview` in `rust/jw-height`:** Add a zone-filtered grade report mode and optional corner-lift recommendation table (matching the exact `max_corner_ground + 0.025` formula used in `rebuild_z26.py`). Expected win: 100x faster than Python per-chunk heightmap sampling across 25 parallel agents and guarantees zero drift between author scripts and `jw-height::grade()`.
2. **Deterministic Chunk-Settle Promise (`window.__jwSky.setCameraPosAsync`) in `src/engine/engine.ts`:** Expose an awaitable settle hook that resolves only after the target chunk's `B` (buildings), `Rd` (roads), and `P` (props) layers finish uploading. Expected win: eliminates premature blank-ground captures like `s08_day` (`G4 B0 Rd0 P0`) and cuts headless capture wall-time by avoiding conservative fixed sleeps.
