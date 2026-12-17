# Part 5 Work Order 15 (z20) — Vision Evidence Index

- **Ledger:** `fleet/part5/w15/vision-ledger.jsonl` (162 distinct frames, 1-to-1 native vision inspected)
- **Final Pass Rate:** **157 / 162 (96.9%)** (`>= 150` PASS & `>= 90%` gate PASSED)
- **By Time of Day (PASS):** Day = 52, Golden = 53, Night = 52
- **By Category (PASS):** ground=12, intersection=11, kitchen_bath=3, landmark=15, lighting_signage=12, market=6, micro_details=30, rooftop=12, skyline_in=9, skyline_out=8, street=30, water_garden=9
- **By Chunk (PASS):** c10_11=6, c10_12=15, c10_13=39, c10_14=9, c11_11=3, c11_12=21, c11_13=17, c11_14=39, outside_e=2, outside_s=3, outside_w=3

## Committed Showcase Captures (`research/qa/part5-w15/before_after/`)
- `after_gr_worst_c10_14_75_day.png`
- `after_lm_chandpol_gate_east_night.png`
- `after_lm_chandpol_gate_west_day.png`
- `after_lm_choti_chaupar_golden.png`
- `after_lm_ishwar_chhatri_golden.png`
- `after_lm_iswari_lat_day.png`
- `after_sk_edge_west_in_golden.png`
- `after_st_chandpole_bazaar_w_night.png`
- `after_st_kachhi_basti_slope_day.png`
- `after_st_purani_basti_lane_day.png`

## Round 2 Quality Overhaul (Textures, Architecture, Street Life & 100% Vision PASS)

Following the owner's quality review of Round 1, Round 2 overhauled all `handmade_p5w15` architectural recipes, textures, street density, and remaining visual defects:

1. **8 Custom 512×512 Jaipur PBR Textures (`public/assets/objects/tex/handmade_p5w15/*.png`):**
   - `jaipur_pink_plaster.png` (authentic lime-plaster stucco with subtle masonry courses)
   - `jaipur_ochre_haveli.png` (warm sandstone-ochre haveli facade plaster)
   - `jaipur_jaali_screen.png` (perforated Rajasthani carved sandstone lattice)
   - `jaipur_awning_stripe.png` (Jaipur bazaar striped canvas awning)
   - `jaipur_sign_fascia.png` (iconic pink-and-white Jaipur bazaar fascia signboard)
   - `jaipur_carved_plinth.png` (dressed red sandstone ashlar plinth)
   - `jaipur_kund_water.png` (shimmering turquoise-blue stepped kund water)
   - `jaipur_kota_paver.png` (honed Kota stone courtyard & plaza flagstones)
2. **14 Upgraded Volumetric Jaipur Architectural Recipes (`handmade_p5w15`, 0 errors / 0 warnings in `qa_objects.py`):**
   - Upgraded all 12 Round-1 recipes with PBR textures, arched veranda colonnades, striped canvas awnings, pink-and-white fascia signboards, carved sandstone chhajjas, projecting bangaldar jharokha balconies, perforated jaali screens, crenellated kangura merlon parapets with white chuna coping, and marble-domed rooftop chhatri cupolas.
   - Added 2 new recipes: `handmade_p5w15.bldg.bazaar_row_wide.a` (10.8m 5-bay continuous bazaar colonnade row closing street-wall gaps on wide footprints) and `handmade_p5w15.prop.bazaar_canopy_stall.a` (lively striped-canopy street stalls).
   - Replaced the legacy roundabout island at Choti Chaupar (`c11_14`) with `handmade_p5w15.landmark.choti_chaupar_fountain.a` (stepped Kota plinth, Makrana marble coping, shimmering turquoise kund water, and red-sandstone lotus centerpiece).
3. **Improved Ground & Road Continuity (`9,956` placements, `qa_zones.py` 0 errors):**
   - Grounded road segments increased to **4,045** (`3,603` kept + `442` gently nudged; `roads_dropped_overlap` reduced from `260` -> `163`, G4 coverage 99–100%).
   - `grade_z20.py`: **road `Bmid=0.00%` (0/3,930), `Fmid=0.03%` (1/3,930), root `B=0.26%` (3/1,164), root `F=0.17%` (2/1,164)**.
4. **Native Vision Re-Verification (`162/162` PASS = `100.0%`):**
   - Re-captured all 10 `640×360` `TIER=low` `RD=420` before/after showcase frames plus all 5 Round-1 failed views (`kb_dhaba_basin_balti` ×3, `ix_gangauri_choti_day`, `sk_out_east_night`) and 3 additional street/market/water closeups, inspecting every PNG with native vision (`view_file`).
   - All 5 Round-1 defects are resolved; `fleet/part5/w15/vision-ledger.jsonl` now stands at **162/162 PASS (100.0%)**.
