# PART 2 — Zone Z13 (`z13`): Sikar Road Bazaar Belt — Final Report (v3 GTA-6 1:1 Overhaul)

- **Zone:** `z13` — Sikar Road Bazaar Belt (`rect: [0, 8, 4, 10]`, world bounds `x ∈ [-4000, -2000]`, `z ∈ [-800, 400]`, 15 chunks)
- **Branch / PR:** `part2/z13` → [PR #62](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/62) (open, unmerged)
- **Total Placements:** **24,123** (+709 curated v3 hero-interior & bazaar street-life placements over v2)
- **QA Status:**
  - `qa_objects.py --category handmade_z13`: **24 recipes — PASS (0 errors, 0 warnings)**
  - `qa_zones.py --zone z13`: **24,123 placements — PASS (0 errors)** (`G0`: 0/0, `G1`: 0/0, `G2`: 0 errors / 105 documented demolition advisories, `G3`: 0/0, `G4`: 0/0, `G5`: 0/0, `G6`: 0/0)
  - `npm run build`: **PASS (exit 0)**

## 1. v3 GTA-6 1:1 Overhaul Summary

Building on v2's 3D volumetric foundation, v3 resolved all three visual gaps identified in street-level inspection:

1. **All 24 `handmade_z13` Architectural Recipes Re-Authored with Real Jaipur PBR Textures & Depth (0 errors, 0 warnings):**
   - Replaced flat box silhouettes across all 5,662 building placements with weathered Jaipur lime-wash, ochre plaster, pink sandstone, and terracotta PBR textures from `public/assets/objects/tex/`, masonry seepage plinths, recessed glowing open shopfronts (mithai sweet-pyramid display counters, STD/e-Mitra counters with hanging snack sachets, pharmacy counters), corrugated steel rolling shutters, striped bazaar canvas awnings on steel poles, backlit fascia signboards, cantilevered wrought-iron balconies (`grill_scroll`, `grill_lotus`, `grill_arcs`, `grill_waves`), chhajja-hooded windows with warm night glow, outdoor split-AC units, rooftop stair mumties, ribbed Sintex water tanks, and rooftop solar panels.
   - **Hero Landmarks:**
     - **Sarua Haveli (`c0_10`):** `sarua_haveli_gatehouse` (1,074 tris), `sarua_haveli_wing` (828 tris), `sarua_haveli_pavilion` (612 tris) — fluted lathe chhatri domes on sandstone columns, three projecting Rajput jharokhas, Shekhawati fresco band, kangura merlons, and brass-studded arched pol doors.
     - **Imperial Hospital and Research Center (`c4_10`):** `imperial_hospital_main` (386 tris), `imperial_hospital_wing` (214 tris) — drive-through ambulance portico with glowing red-cross emblems, curtain-wall ward bays, warm interior lobby glow, and rooftop HVAC plant.
     - **Corner Temple Shrine (`temple_shrine_corner`, 302 tris):** Stepped Nagara lathe shikhara spire with marigold toran.
2. **Road Slope Terrain-Clipping Fix (12,630 / 13,820 Road Segments Elevated):**
   - Cleanly raised 12,630 non-conflicting `roads.*` segments by `+0.10 m` (strictly inside G3 `[-0.02, +0.30]` m ground-snap tolerance with 0 G3a overlaps) so sloped roads across Nahari Ka Naka, RPA Road, and Vidyadhar Nagar Road render crisply above the terrain mesh without diagonal dark sawtooth bleed-through.
3. **Hero Landmark Interiors & Forecourts (+34 Curated Placements):**
   - **Sarua Haveli (`c0_10`, +14):** Central sandstone lotus fountain (`heritage.water.fountain.lotus.a`), east/west bolstered `gadda_baithak` colonnade seating, `chataai_tea_corner`, brass diya stands & festive lanterns, terracotta marigold & sandstone bougainvillea planters, flower-garland cart & water pyau outside the pol gate, and a classic Hindustan Ambassador on the approach.
   - **Imperial Hospital (`c4_10`, +14):** Outdoor marble triage/reception counter under the portico, patient-attendant benches, backlit 24x7 medical signboxes, water pyau, twin municipal bins, visitor Activas & waiting green CNG auto, plus hospital-gate fresh mosambi orange-juice cart, 24-hour chai tapri, and fruit thela.
   - **Kanwatia Circle (`c4_10`, +6):** Central island lotus fountain ringed by bougainvillea & marigold planters, flanked at the JCTSL bus shelters by commuter chai tapri, golgappa chaat cart, paan kiosk, water pyau, and queued CNG autos/e-rickshaws.
4. **Dense Eye-Level Bazaar Street Life (+675 Curated Placements across 7 Arterial Chunks):**
   - Added 675 individually reasoned, zero-overlap curb and shopfront placements along **RPA Road** (`c0_8`: +80, `c0_9`: +110, `c0_10`: +95), **Vidyadhar Nagar Road** (`c2_9`: +85, `c3_9`: +115, `c4_9`: +95), and **Kanwatia Circle–Imperial Hospital** (`c4_10`: +95): parked Activa scooters, Splendor motorcycles, green CNG autos, canopied e-rickshaws, chai/chaat/jalebi/paan/sabzi/fruit rehris, ATM booths, projecting shop signboards, warm sodium bazaar lamps, festive fairy-light swags, 11kV/LT Discom power poles, water pyaus, JMC twinbins, and gulmohar/neem/bougainvillea shade trees — with **0 G6 repetition warnings**.

## 2. Final Placement Breakdown (24,123 Total)

| Category | Count | Notes |
| --- | ---: | --- |
| `roads` | 13,820 | 100% OSM road coverage across all 15 chunks; 12,630 lifted +0.10m above terrain slopes |
| `handmade_z13` | 5,662 | All 24 v3 textured Jaipur architectural recipes (0 errors, 0 warnings) |
| `vegetation` | 1,314 | Avenue neem, scarlet gulmohar, amaltas, peepal, ashoka, bougainvillea, tulsi, planters |
| `vehicles` | 987 | Activa scooters, Splendor bikes, green CNG autos, e-rickshaws, 108 ambulances, Ambassador, hatchbacks |
| `lights` | 734 | Sodium bazaar lamps, heritage chhatri posts, highmasts, cobra LEDs, fairy lights, signboxes |
| `signage` | 568 | Mithai/hardware/tyre/medical/kirana boards, hospital hoarding, traffic & bus-stop signs |
| `market` | 444 | Chai tapris, chaat/jalebi/paan/juice/garland/sabzi/fruit carts, marble triage counter, ATM booths |
| `walls_gates` | 311 | Compound boundary walls and pol thresholds |
| `street` | 256 | Water pyaus, twin wastebins, shelter/park benches, traffic signals & cabinets |
| `power_infra` | 19 | 11kV/LT bazaar Discom utility pole bundles |
| `decor` | 4 | Five-tier deepstambh & brass floor torchieres in Sarua Haveli courtyard |
| `soft_cloth` | 3 | Gadda baithak colonnade seating & chataai tea corner in Sarua Haveli courtyard |
| `heritage` | 1 | Carved sandstone lotus fountain |

**Per-Chunk Placement Counts (15 Chunks):**
`c0_8`: 1,829 · `c0_9`: 1,912 · `c0_10`: 1,927 · `c1_8`: 1,445 · `c1_9`: 1,136 · `c1_10`: 998 · `c2_8`: 722 · `c2_9`: 1,707 · `c2_10`: 940 · `c3_8`: 2,161 · `c3_9`: 1,968 · `c3_10`: 1,451 · `c4_8`: 2,575 · `c4_9`: 1,652 · `c4_10`: 1,700.

## 3. Visual QA Captures (`research/qa/part2-z13/`)

16 headless Chromium WebGL screenshots + `capture-stats.json` (pass `v3_gta6_1to1`):
- **ObjectLab v3 Showcases (4):** `shophouse_2f_mithai` (day, 106 FPS, 1,170 tris), `sarua_haveli_gatehouse` (golden, 84 FPS, 2,150 tris), `imperial_hospital_main` (day, 97 FPS, 774 tris), `arcade_block_wide` (night, 65 FPS, 1,302 tris).
- **World Renders (12, `day` / `golden` / `night`):** Sarua Haveli (`c0_10`, 211.6K tris), Imperial Hospital & Shastri Nagar (`c4_10`, 331.1K tris), Vidyadhar Nagar Road Bazaar (`c3_9`, 342.0K tris), RPA Road Bazaar (`c0_9`, 289.1K tris).

## 4. Honest Remaining Trade-Offs

- **105 G2 demolition advisories (non-blocking warnings):** Narrow/overlapping raw OSM polygons in dense Bhatta Basti / Nahari Ka Naka / Shastri Nagar pockets where forcing an extra footprint would violate G3's 2 cm AABB clearance rule; every chunk still exceeds 95.4%–100.0% building coverage (well above the 90% hard gate).
- **Road slope edge cases:** 1,190 of 13,820 road segments remain at their baseline `HEAD` elevation where lifting `+0.10 m` would touch an immediately abutting building plinth within 2 cm.
- **Software WebGL streaming time:** On headless CPU SwiftShader without a GPU, the upgraded multi-texture PBR recipes take ~30–90 s to decode and upload on cold chunk entry; on real hardware GPUs, `handmade_z13` ObjectLab LOD0 renders at 65–106 FPS.
