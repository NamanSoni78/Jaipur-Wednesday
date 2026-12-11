# Part 2 — Work Order 29 Report: Z29 (Sanganer & Airport South)

**Zone ID:** `z29` (`rect: [5, 17, 9, 19]`, `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`)  
**Chunks (15 × 400 m):** `c5_17`, `c5_18`, `c5_19`, `c6_17`, `c6_18`, `c6_19`, `c7_17`, `c7_18`, `c7_19`, `c8_17`, `c8_18`, `c8_19`, `c9_17`, `c9_18`, `c9_19`  
**Branch / PR:** `part2/z29` — PR #48 (`https://github.com/NamanSoni78/Jaipur-Wednesday/pull/48`)  
**Quality Pass:** Pass 3 (GTA-6 1:1 Architectural & Visual Polish)

---

## 1. Executive Summary

Zone `z29` was rebuilt from scratch across 3 passes to replace every procedural building, road polyline, and empty street void with **15,732 deliberately authored placements** backed by per-chunk and per-district reasoning in `public/world/part2/z29/dossier.md` (`55.9 KB`).

- **Zero flat wall stand-ins (`walls_gates.wall.*`):** All 3,691 procedural footprints in `z29` were replaced using **33 bespoke enclosed 3D architectural and hero landmark recipes** in `public/assets/objects/catalog/handmade_z29/` (28 vernacular Jaipur architectural archetypes + 5 bespoke 1:1 hero landmarks), each authored with full 4-wall + plinth + parapet + roof terrace + window frames + reflective glass + horizontal transom mullions + chhajja sunshades + rooftop mumty/Sintex water tank geometry and 3 LOD tiers (`lod0/lod1/lod2`).
- **All 5 Real Landmarks Authored 1:1 as Hero Recipes:**
  1. **Amrapali Museum** (`c8_18`, `[-615.3, 51.31, 3269.9]`) — `handmade_z29.hero.amrapali_museum`: Jaipur pink-sandstone colonnade, carved doorway, stepped parapet, 4 corner chhatri cupolas, vintage car forecourt, and gulmohar/amaltas garden.
  2. **Sagar Lake, Jaipur** (`c7_18`, `[-997.2, 48.149, 3543.2]`) — `handmade_z29.hero.sagar_lake_ghat`: Rajasthani stepped kund tank with turbid-olive water basin, Karauli red-sandstone ghat walls, twin domed white-marble chhatri pavilions with octagonal drums and brass finials, plus adjacent dhobi/block-print drying lines.
  3. **Real Connect Church** (`c7_18`, `[-912.6, 52.259, 3349.3]`, `rotY=275°`) — `handmade_z29.hero.real_connect_church`: Mission-white stucco sanctuary facing its west forecourt with bell tower, brass cross, carved teak entry door, lancet windows, solid stepped gable infill, and Mangalore-tiled pitched roof.
  4. **Full Gospel Church** (`c9_17`, `[-60.6, 50.201, 3150.1]`) — `handmade_z29.hero.full_gospel_church`: Cream-stucco sanctuary off MI Road / Ashok Marg with sandstone plinth, colonial portico, solid gable infill, Mangalore roof, and belfry cross.
  5. **Sevyam - Dr BRC Hospital Jaipur** (`c6_19`, `[-1348.1, 47.018, 3710.3]`) — `handmade_z29.hero.sevyam_hospital`: 3-floor cream & mint-sage hospital campus with ambulance drop-off portico, granite-framed sliding glass lobby with mullions, cool slate-blue ward windows, parapet red cross emblem, and parked 108 ambulances.
- **District Craft & Urban Fabric:**
  - **Hasanpura / Sanganer Craft Quarter (`c5_17..c5_19`, `c6_17..c6_18`):** Block-printing karkhanas (`print_karkhana_2f`), handmade paper-mill sheds (`paper_mill_shed`), dye houses (`dye_house_corner`, `dye_vat_shed`), cargo godowns (`cargo_godown_lg/sm`), overhead Sanganeri printed cloth drying lines (`soft_cloth.clothesline.*`), dye drums, and handcarts.
  - **MI Road / Chameliwala Market / Panch Batti (`c8_17..c8_18`, `c9_17`):** Continuous Jaipur-pink colonnade arcades (`miroad_arcade_2f/3f`, `chameli_shop_2f/3f`, `corner_emporium`), transit hotels (`transit_hotel_3f/4f`), heritage globes, bazaar stalls, and dense auto-rickshaw/scooter street life.
  - **C-Scheme / Ahinsa Circle / Civil Lines (`c7_17..c7_19`, `c8_19`, `c9_18..c9_19`):** Set-back lime-white/mint bungalows (`cscheme_bungalow_1f/2f`), 3-floor builder apartments (`modern_flat_3f`), Rajput havelis (`haveli_house_2f`), neem/amaltas/gulmohar avenues, and roundabout furnishings.

---

## 2. Hard Gate Verification Results

| Gate | Command | Result | Details |
| :--- | :--- | :--- | :--- |
| **Object QA** | `python3 tools/objects/qa_objects.py --category handmade_z29` | **PASS (0 errors, 0 warnings)** | All 33 recipes (`lod0/lod1/lod2`) within strict `PART1-OBJECT-SPEC` tri budgets |
| **Zone QA (G0–G6)** | `python3 tools/part2/qa_zones.py --zone z29` | **PASS (0 errors)** | `15,732` placements; `G0=0`, `G1=0`, `G2=0`, `G3=0`, `G4=0`, `G5=0 (0 warn)`, `G6=0` |
| **Production Build** | `npm run build` (Node 22, Next.js 16.5.1 Turbopack) | **PASS (exit 0)** | Compiled & static-prerendered cleanly with zero TypeScript errors |
| **Visual QA Captures** | Playwright Chromium + SwiftShader (`1280×720`) | **PASS (12/12, 0 pageErrors)** | Eye-level & elevated day, golden-hour, and night shots across all 5 heroes & districts |

---

## 3. Pass 3 Live Visual Inspection & Fixes Applied

Every screenshot in `research/qa/part2-z29/` was rendered live in the production Next.js engine (with Part 2 replacement active) and inspected visually. Four concrete visual issues caught during Pass 2 inspection were fixed in Pass 3:

1. **Daylight Window Emissive & Mullions:** Lowered overly bright daylight window emissive (`0.70–1.35` → `0.16`), upgraded glazing to deep reflective slate-blue (`#1a2733`, `rough=0.12`, `metal=0.45`), added horizontal transom mullions on street-facing facades, and raised roof terrace slabs (`H_body + 0.06`) to eliminate z-fighting.
2. **Church Gable Infill & Orientation:** Added stepped solid gable walls beneath the pitched Mangalore roofs on `real_connect_church` and `full_gospel_church` (eliminating hollow triangular roof gaps), and rotated `real_connect_church` (`rotY: 95° → 275°`) so its bell tower and carved teak entrance face the west forecourt.
3. **Sevyam Hospital Entrance & Sagar Lake Chhatris:** Added a granite outer door frame, vertical sliding-door mullions, and transom bar to Sevyam Hospital's ground-floor lobby; refined Sagar Lake's twin chhatri domes with Karauli sandstone eaves cornices, octagonal drums, and brass finials.
4. **Dossier Template Check (`G5`):** Rewrote repeated metadata lines in `c6_17..c6_19` and `c9_17..c9_19` sections of `public/world/part2/z29/dossier.md`, reducing `G5` warnings from `8` to `0`.

---

## 4. Visual QA Gallery (`research/qa/part2-z29/`)

- `01-c8_18-amrapali-eye-day.png` — Amrapali Museum front colonnade & stepped pink facade (day)
- `02-c8_18-amrapali-golden-aerial.png` — Amrapali Museum & Panch Batti corridor (golden hour)
- `03-c7_18-sagar-lake-eye-day.png` — Sagar Lake stepped ghat, twin marble chhatri domes & dhobi lines (day)
- `04-c7_18-sagar-lake-night.png` — Sagar Lake & C-Scheme night illumination
- `05-c7_18-real-connect-church-day.png` — Real Connect Church front bell tower, carved teak door & solid gable (day)
- `06-c6_19-sevyam-hospital-day.png` — Sevyam - Dr BRC Hospital ambulance portico, sliding glass lobby & 108 fleet (day)
- `07-c9_17-full-gospel-church-golden.png` — Full Gospel Church sanctuary, portico & belfry cross (golden hour)
- `08-c9_17-mi-road-chameli-night.png` — MI Road & Chameliwala Market warm window glow (night)
- `09-c9_17-mi-road-chameli-day.png` — MI Road & Chameliwala Market dense bazaar block (day)
- `10-c5_18-hasanpura-craft-eye-day.png` — Hasanpura Sanganer block-printing karkhana & dye drums (eye-level day)
- `11-c5_18-hasanpura-craft-aerial.png` — Hasanpura artisan quarter & Sanganeri cloth drying lines (golden hour)
- `12-c9_18-ahinsa-circle-golden.png` — Ahinsa Circle & C-Scheme East bungalows (golden hour)

---

## 5. Honest Notes on Remaining Non-Blocking Warnings

- **`G2` Demolition Warnings (102 across 15 chunks):** Intentional small-shed clearances to open road rights-of-way, hero landmark forecourts (Amrapali, Sagar Lake, Sevyam Hospital), and tight alley setbacks, documented in `dossier.md`.
- **`G4` Border Gap Warnings (19):** Minor road-stub distances along outer zone boundaries awaiting neighbor zone stitching (`z23`, `z26`, `z27`, `z28`, `z30`); all internal road networks are 99.6–100% continuous.
- **Uncommitted Index Files:** Per `PART2-WORLD-SPEC.md §5`, `public/world/part2/zones.json`, `public/assets/objects/index.json`, and `package-lock.json` were reverted/removed prior to commit so only exclusive `z29` paths are touched.
