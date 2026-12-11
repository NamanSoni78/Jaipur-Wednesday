# Part 2 Zone Report — Z30: Statue Circle, Central Park & Tonk Road South (GTA-6 1:1 Rebuild)

- **Zone:** `z30` — Statue Circle, Central Park & Tonk Road South (`c10_19`–`c16_19`, 7 × 400 m chunks, `X ∈ [0, 2800]`, `Z ∈ [3600, 4000]`)
- **Branch / PR:** `part2/z30` (PR #61)
- **Total Handmade Placements:** **6,646** (up from 3,918 in Pass 1)
- **Custom Full-3D `handmade_z30` Catalog:** **19 validated recipes** (`qa_objects.py --category handmade_z30` PASS, exit 0)
- **Zone QA (`qa_zones.py --zone z30`):** **PASS — 0 errors** across G0–G6 (0 G0/G1/G3/G4/G5/G6 warnings; 15 documented tight-plot G2 demolitions in `c14_19`/`c15_19`, 99.1% overall building coverage, 100.0% road coverage across all 7 chunks)
- **Production Build (`npm run build`):** **PASS** (exit 0)

## What Changed in the GTA-6 1:1 Rebuild

Pass 1 used single wall panels from the base catalog on building footprints, sparse road segments, and only 157 trees. Pass 2 rebuilt the entire zone from scratch to true 3D city density:

1. **19 Full-3D `handmade_z30` Architectural & Landmark Recipes** (`public/assets/objects/catalog/handmade_z30/`):
   - **Civic & Park Landmarks (8):** `statue_circle_plaza.a`, `jai_singh_marble.a`, `national_flag_mast.a`, `musical_fountain.a`, `jogging_pavilion.a`, `stone_sculpture.a`, `surya_hospital.a`, `metro_viaduct_pier.a`.
   - **Full-3D Jaipur Buildings (11):** `cscheme_bungalow_2f.a`, `villa_medium_2f.a`, `corner_plaza_3f.a`, `showroom_glass_3f.a`, `showroom_compact_2f.a`, `apartment_4f.a`, `townhouse_3f.a`, `shophouse_3f.a`, `shophouse_narrow_2f.a`, `house_narrow_2f.a`, `kiosk_pavilion_1f.a` (with 5–6 Jaipur stucco/sandstone/awning variants each).
2. **6,646 Placements Across 7 Chunks:**
   - **1,691** full-3D buildings & civic landmarks (`handmade_z30.*`) replacing the 1,708 procedural footprints (99.1% coverage).
   - **2,793** continuous road segments & footpaths (`roads.*`) achieving **100.0% G4 coverage** on every chunk.
   - **1,216** trees, flowerbeds, hedges & bougainvillea trellises (`vegetation.*`) — nearly 8× Pass 1 density.
   - **334** streetlights (`lights.*`), **244** parked vehicles including 5 `ambulance.108.a` emergency ambulances at Surya Hospitals (`vehicles.*`) — '108' is the ambulance asset's emergency-service name, not a count (orchestrator correction V0.19.0), **189** benches/signals/shelters (`street.*`), **105** signage (`signage.*`), **46** heritage wall/gate accents (`walls_gates.*`), and **31** market stalls (`market.*`).

## Per-Chunk Summary

| Chunk | District & Key Landmarks | Placements | Building Coverage (G2) | Road Coverage (G4) |
|---|---|---:|---:|---:|
| `c10_19` | Statue Circle (`statue_circle_plaza.a` + `jai_singh_marble.a`), Bhagwandas Rd, C-Scheme West | 949 | 100.0% (111/111) | 100% (397/397) |
| `c11_19` | Central Park (`national_flag_mast.a`, `musical_fountain.a`, jogging pavilions, Stone Park sculptures) | 904 | 100.0% (166/166) | 100% (363/363) |
| `c12_19` | Surya Hospitals (`surya_hospital.a` + 5 ambulances), Tonk Rd 4-lane showrooms, Metro Orange Line piers | 670 | 100.0% (144/144) | 100% (431/431) |
| `c13_19` | East Tonk Rd / Bapu Nagar civic-residential transition & avenue canopy | 979 | 100.0% (175/175) | 100% (512/512) |
| `c14_19` | Anandpuri Park (`jogging_pavilion.a`, stone sculpture, grove) & Moti Doongri Rd shophouses | 966 | 99.1% (346/349) | 100% (361/361) |
| `c15_19` | Adarsh Nagar West (`Bhag Singh Rd`, `Adarsh Nagar Marg`) shophouses & townhouses | 1,139 | 96.8% (358/370) | 100% (494/494) |
| `c16_19` | Adarsh Nagar East (`Sewa Sadan Marg`) & `z24`/`z25` border road stitch | 1,039 | 100.0% (393/393) | 100% (426/426) |
| **Total** | **Zone Z30** | **6,646** | **99.1% (1,693/1,708)** | **100.0%** |

## Visual QA (`research/qa/part2-z30/`)

Captured and visually inspected 10 verified Playwright screenshots against the production Next.js build:
- **World Renders (6):** `c10_statue_circle_golden.png`, `c10_statue_circle_night.png`, `c11_central_park_golden.png`, `c11_central_park_night.png`, `c12_tonk_surya_day.png` (405.7K tris), `c14_anandpuri_day.png` (905.1K tris).
- **ObjectLab Showcases (4):** `obj_statue_circle_plaza.png`, `obj_surya_hospital.png`, `obj_cscheme_bungalow.png`, `obj_showroom_glass_3f.png`.
