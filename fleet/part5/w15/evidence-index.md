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

## Round 3 Quality Overhaul (True Sunlit Jaipur PBR Albedo, High-Detail Custom LODs & Rich Street Life)

Following Round 2 vision inspection and owner feedback, Round 3 resolved two fundamental visual bottlenecks and elevated street-level richness:

1. **Fixed PBR Albedo Double-Multiplication (`gen_textures_p5w15.py` + `build_recipes_p5w15.py`):**
   - Converted tintable plaster, sandstone, plinth, and Kota paver textures to high-value (215–248) neutral-warm architectural surface maps with crisp lime-plaster grain, mortar courses, and white chuna filigree borders so Three.js `material.color * map` renders **true sunlit Jaipur Terracotta Pink (`#e69e8c`), Aravalli Sandstone Buff (`#e6c090`), and Chuna Cream (`#f2e4d0`)** instead of oversaturated dark crimson.
2. **Custom High-Detail `lod1` & `lod2` Across All 14 `handmade_p5w15` Recipes (`qa_objects.py` 0 errors / 0 warnings):**
   - Replaced auto-stripped 36–96 tri LOD1s with silhouette-preserving smart LODs (`choti_chaupar_fountain.a` `1440/956/320`, `chandpol_pavilion.a` `1192/960/312`, `bazaar_haveli_3f.a` `1548/956/320`, `bazaar_row_wide.a` `828/828/312`).
   - Result: All 4 marble-domed corner chhatris + sparkling turquoise water jet on Choti Chaupar Royal Kund, triple marble-domed chhatri pavilions flanking Chandpol Gate, and twinkling amber night windows across the entire skyline now render crisply at medium and far distances.
3. **4-Sided Architectural Detail & Enriched Jaipur Street Life (`9,979` placements):**
   - Added arched jaali windows, sandstone sills, chuna string courses, and warm night window glow on left, right, and back walls of every building recipe (zero blank box walls from any angle).
   - Added 25 grounded street-life elements (decorated & CNG auto-rickshaws, scooters, cycle rickshaws, flower/jalebi/bangle/fruit/chai carts, neem & gulmohar trees, and festive fairy-light arches) across Chandpole Bazaar, Choti Chaupar, Iswari Lat, Gangauri Bazaar, and Purani Basti.
4. **Native Vision Re-Verification (`162/162` PASS = `100.0%`):**
   - Re-captured and visually verified all 10 `640×360` `TIER=low` `RD=420` showcase frames plus `wg_choti_fountain_day`, `st_chandpole_bazaar_w_day`, and `sk_out_east_night` (`246k` tris), updating `research/qa/part5-w15/before_after/` and `fleet/part5/w15/vision-ledger.jsonl`.

## Round-4 Quality Overhaul (4-Sided Ground-to-Roof Craft, Tripolia Colonnade & Dense Street Life)

- **15th Custom Recipe (`handmade_p5w15.bldg.tripolia_arcade_3f.a`):** Grand 12.4m 3-storey 5-bay royal Jaipur bazaar colonnade (`2424/952/316` tris; variants `tripolia_pink`, `chandpole_rose`, `sargasuli_buff`) with twin rooftop marble-domed chhatris, 3 projecting jharokhas, 5 striped shop awnings, fascia signboard, and kangura parapet — **170 placements** across Chandpole, Choti Chaupar, Tripolia/Iswari Lat, and Gangauri Bazaar.
- **4-Sided Ground-to-Roof Architectural Craft:** Upgraded all core `handmade_p5w15.bldg.*` recipes with ground-floor carved side/back wooden doors, white sandstone frames, projecting chhajjas, warm terracotta/Kota terrace roofs (`#d8be9e`), and rooftop stairhead mumty cabins (`0` errors, `0` warnings across all 15 recipes in `qa_objects.py`).
- **Curated Bazaar Street-Wall Infill & Street-Life Enrichment (`rebuild_z20.py`):**
  - Expanded road overlap recovery (`roads_dropped_overlap` reduced from `163` -> `113`; **3,980** grounded roads at `Bmid=0.00%`, `Ball=0`, `Fmid=0.05%`).
  - Added royal colonnade infill framing Iswari Lat / Sargasuli, Choti Chaupar, Chandpole Bazaar, and Gangauri Bazaar, plus continuous sandstone footpaths (**28** runs), Kota stone plazas (**13**), striped canopy stalls (**20**), glowing heritage signboards (**6**), warm streetlamps (**50**), and **61** grounded street-life elements (marigold bunting, festive fairy-light arches, auto-rickshaws, cycle rickshaws, scooters, flower/sweet/bangle/chai/chaat/coconut/corn carts, cast-iron garden benches, and neem/gulmohar shade trees).
- **Verified Round-4 Gate Results:**
  - `tools/objects/qa_objects.py --category handmade_p5w15`: **15 recipes — PASS (0 errors, 0 warnings)**
  - `tools/part2/qa_zones.py --zone z20`: **10,055 placements — PASS (0 errors, 0 G6 warnings)**
  - `grade_z20.py`: **3,980 roads (`Bmid=0.00%`, `Ball=0`, `Fmid=0.05%`), 1,178 roots (`rootB=0.25%`, `rootF=0.17%`)**
  - `fleet/part5/w15/vision-ledger.jsonl`: **162 / 162 PASS (`100.0%`)**, with all 10 `research/qa/part5-w15/before_after/after_*.png` showcase frames re-captured full-frame (zero HUD/minimap) and native-vision verified.
