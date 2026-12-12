# Zone Z26 Rework Notes — Ajmer Road & Science Park

## Key Architectural & Visual Engineering Decisions (V3 GTA-6 Rebuild)

1. **Why We Replaced Multi-Card Facades with 19 Custom Solid 3D `handmade_z26` Recipes:**
   - Visual inspection of earlier rework passes proved that assembling buildings out of loose catalog wall cards leaves corner gaps, inconsistent lighting, and excessive draw calls while pushing distinct refs near `GEO_CACHE_MAX = 512`.
   - Following the 9/10 exemplars (`z29`, `z30`), we authored **19 dedicated `handmade_z26` solid 3D recipes** (`public/assets/objects/catalog/handmade_z26/*.json`, `qa_objects.py` **0 errors, 0 warnings**), covering every Jaipur typology in Z26: `bani_haveli_3f`, `bani_kothi_2f`, `sindhi_villa_2f`, `townhouse_3f`, `colony_house_narrow_2f`, `colony_bungalow_1f`, `bazaar_shophouse_3f`, `bazaar_shophouse_2f`, `kiosk_shop_1f`, `highway_showroom_3f`, `highway_plaza_4f`, `showroom_compact_2f`, `workshop_godown_1f`, `apartment_4f`, `compound_wall_kothi`, `science_park_pavilion`, `metro_orange_viaduct`, `highway_gantry_4l`, and `marriage_garden_gate`.
   - Result: **13,833** total placements, **331** curated refs zone-wide (max **198/chunk**, well under `GEO_CACHE_MAX = 512`), **3,225** solid `handmade_z26` placements, and **2,919 / 2,919 (100.0%)** building coverage with **0 QA errors and 0 QA warnings**.

2. **Visual Polish Driven Directly by Live WebGL Inspection:**
   - **Commercial Stucco & 360° Glazing Upgrade:** First live WebGL captures showed grey precast concrete on highway showrooms. We upgraded `std_commercial_mats()` in `author_z26_recipes.py` to warm Jaipur cream stucco (`theme/plaster_cream_fresh`) with terracotta cornice bands and added 360° side/rear glowing ribbon glazing to `highway_showroom_3f`, `highway_plaza_4f`, `showroom_compact_2f`, and `science_park_pavilion`.
   - **Raised Black Asphalt Continuity:** Every one of the **5,058** road modules (**351** 4-lane divided arterial segments across **36** distinct road refs) sits cleanly above terrain (`y = terrain + 0.16 m`) with zero green footpath fallbacks and 100.0% G4 road coverage across all 15 chunks.
   - **Camera Framing Refinements:** Adjusted Shot 10 (`10_metro_sikar_flyover_day`) outside the viaduct pier to `(-3960, 66.5, 1664, hdg=98)` for an unobstructed 3/4 view down the elevated **Jaipur Metro Orange Line** viaduct, and positioned Shot 13 (`13_science_park_pavilion_day`) at `(-2940, 71.5, 1920, hdg=342)` facing the `+Z` columned portico and blue geodesic dome of the **Science Park Planetarium Pavilion**.

3. **Preserved & Enriched Hero Landmarks (`125` dedicated setpiece parts + custom civic/transit landmarks):**
   - **बस्सी के बाग वाले बालाजी (`c2_16`):** Preserved Nagara shikhara, jagati steps, dhwaja stambha, deep stambh, tulsi hero; enriched with pink sandstone torana arch, courtyard walls, garland/flower carts, amaltas/peepal canopy, and twin chhatri lamps (`122.1K` tris verified day/golden/night).
   - **Kanvar Kanan Park (`c3_14`):** Preserved pink sandstone baradari pavilion & pergolas; enriched with Kota walkways, triple-globe heritage park lamps, flowerbeds, bougainvillea arbors, chai stall, and kulfi cart (`367.5K` tris verified day/golden/night).
   - **Science Park Planetarium Pavilion (`c2_14`):** Custom `science_park_pavilion` with blue geodesic dome, glazed atrium, and twin-column portico (`242.6K` tris verified).
   - **Jaipur Metro Orange Line (`c0_14`):** Upgraded from bare piers to **14** elevated `metro_orange_viaduct` spans beside 4-lane Sikar Road / Jhotwara flyover (`93.6K` tris verified).

4. **Exclusive Path Hygiene & Local Index Rule:**
   - `public/assets/objects/index.json` was regenerated locally only for QA validation and live WebGL rendering, then reverted (`git checkout -- public/assets/objects/index.json`) prior to commit per work-order hygiene rules.
