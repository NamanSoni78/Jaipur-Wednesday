# Part 5 W9 — Vision & Evidence Index (`z13` Sikar Road Bazaar)

**Territory:** `z13` — Sikar Road Bazaar Belt (`c0_8` .. `c4_10`, 15 chunks)
**Vision Ledger (1-to-1):** `fleet/part5/w9/vision-ledger.jsonl`
**Baseline Captures (V0.21.0):** `research/qa/part5-w9/before/` (14 frames: 10 day + 4 night)
**Final Pass-4 Captures:** `research/qa/part5-w9/final/` (173 frames: 50 day + 50 golden + 50 night + 10 closeups + 3 skylines + 10 Part-4 debt closeups)
**Before/After Showcase:** `research/qa/part5-w9/before_after/` (10 paired comparisons, 20 PNGs)

## 10 Best Before/After Pairs

| # | Pair ID | Chunk | ToD | What Changed (V0.21.0 → Part 5 W9 Pass-4) |
| --- | --- | --- | --- | --- |
| 01 | `s01_rpa_north_day` | `c0_8` | Day | Bare floating road slabs on empty dirt verge → grounded unbroken RPA Road asphalt (`0%` Fmid/Bmid), continuous parallel pink compound walls, iron gates, Kota footpaths, and street-facing bazaar shophouses. |
| 02 | `s02_rpa_central_day` | `c0_9` | Day | Stacked/z-fighting slabs with protruding mid-road kerbs → deduplicated clean 2-lane carriageway, parallel footpaths, corrugated arcade canopies, bazaar stalls, and overhead power poles. |
| 03 | `s04_sarua_haveli_day` | `c0_10` | Day | Bare dirt verge around heritage haveli → dressed red-sandstone plaza apron (`handmade_p5w9.ground.sandstone_plaza_12m`), parallel courtyard walls, and neem/gulmohar shade trees. |
| 04 | `s07_vdn_sec2_slope_day` | `c1_9` | Day | `+0.754m` floating/buried slope slabs → 5m terrain-following road segments sitting flush with kerbs on stone pavers, stabilized by parallel Aravalli quartzite rubble retaining walls. |
| 05 | `s09_rpa_mid_bazaar_day` | `c1_10` | Day | Sparse empty roadside verges → dense bazaar spine with parallel walls, arcade canopies, fruit/veg thelas, paan/chai kiosks, electric meter banks, and parked autos/scooters. |
| 06 | `s12_sikar_core_w_day` | `c2_9` | Day | Overlapping multi-width road slabs and misaligned buildings → clean Sikar Road corridor, parallel Kota footpaths, street-facing terracotta shophouses, textile racks, and open dhaba stalls. |
| 07 | `s24_kanwatia_circle_day` | `c4_10` | Day | Former `+3.61m` floating roundabout chowk → grounded bespoke 3-tier Jaipur sandstone hero fountain (`handmade_p5w9.hero.kanwatia_fountain`), clean roundabout asphalt, traffic lights, and parallel pink walls. |
| 08 | `s02_rpa_central_night` | `c0_9` | Night | Pitch-dark unreadable street → readable 21:30 sodium-amber bazaar avenue with warm streetlight pools, lit shopfront windows, glowing canopies, and dhaba embers. |
| 09 | `s12_sikar_core_w_night` | `c2_9` | Night | Dark flat corridor → glowing open-air dhaba tandoor & overhead bulbs, illuminated shophouse windows, sodium streetlamps, and clear road kerb legibility. |
| 10 | `s25_imperial_hosp_night` | `c4_10` | Night | Unlit hospital perimeter → warmly lit pharmacy ("DR. S. K. VERMA"), backlit signage, glowing ambulance & hospital facade, red-sandstone plaza apron, and parked scooters. |

## Capture Sets

1. **50-Camera Territory Grid (`s01..s50`) × 3 Times of Day (150 frames):**
   - `grid_day` (`t=10.0`, 50 frames): `s01_*_day.png` .. `s50_*_day.png`
   - `grid_golden` (`t=17.5`, 50 frames): `s01_*_golden.png` .. `s50_*_golden.png`
   - `grid_night` (`t=21.5`, 50 frames): `s01_*_night.png` .. `s50_*_night.png`
2. **10 Ground-Contact & Hero Closeups (`cu01..cu10`):**
   - Kerbs & footpaths (`cu01`), parallel wall & iron gate (`cu02`), Sarua Haveli sandstone plaza (`cu03`), `c1_9` slope retaining wall (`cu04`), `c2_9` micro-details & shophouse (`cu05`), night dhaba (`cu06`), `c4_8` Bhatta Basti hillside lane (`cu07`), Kanwatia Circle hero fountain (`cu08`), Imperial Hospital night pharmacy (`cu09`), rooftop/power infra (`cu10`).
3. **3 External Skylines (`sky01..sky03`):**
   - From East (`sky01_from_east.png`, golden), from South (`sky02_from_south.png`, golden), from North (`sky03_from_north_nt.png`, night).
4. **10 Part-4 Debt In-Situ Closeups (`debt01..debt10`):**
   - `market` (spice pyramids, burlap sacks, paan kiosk, textile rack, produce stalls), `micro_details` (electric meter banks, bollards, drain grates, pavement wear), and `kitchen_bath` (dhaba bhatti stoves, 19 kg LPG cylinders, halwai kadhais, steel wash basins, matka stands, 20 L clinic water dispensers).
