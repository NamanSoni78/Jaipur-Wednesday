# Zone Z16 Research & Architectural Notes — Bani Park & Subhash Chowk

## 1. Zone Identity & Spatial Footprint
- **Zone ID:** `z16` (`public/world/part2/z16/`)
- **Grid Rect:** `[12, 9, 16, 11]` — 15 chunks (5 × 3 = 2,000 m × 1,200 m), world X `[800, 2800]`, world Z `[-400, 800]`
- **Procedural Building Base:** 8,472 buildings across 15 chunks (heaviest in `c16_11` with 972, `c15_10` with 894, `c14_11` with 851; greenest/lowest density around Pondrik Park in `c12_11` with 220 and `c12_10` with 289).
- **Road Network:** 1,493 road polylines (`rd`), 359 procedural trees (`tr`), 1,159 street-light anchors (`sl`).
- **Neighbors to Stitch Across Borders:**
  - North: `z12` (Man Sagar South & Shastri Nagar) along `z = -400` (`c12_9..c16_9`)
  - West: `z15` (Gaitor Chhatris & North Bank) along `x = 800` (`c12_9..c12_10`) and `z20` (Chandpole & West Walled City) at `c12_11`
  - South: `z21` (City Palace & Jantar Mantar Core) along `z = 800` (`c12_11..c13_11`) and `z22` (MI Road & Ram Niwas East) along `z = 800` (`c14_11..c16_11`)
  - East: `z05` (Eastern Hills & Agra Road Wilds) at `c16_9` and `z17` (Galtaji South & Agra Road) at `c16_10..c16_11`

## 2. Real Landmarks Researched
1. **Subhash Chowk Circle** (`c14_11`, `x=1617.5, z=750.4`)
   - Historic circular chowk and market square at the northeast threshold of the Walled City, where **Amer Road** enters from the north and fans into **Moti Katla Bazaar**, **Dariba Pan**, and Hawa Mahal Road.
   - Real character: central landscaped/heritage roundabout island (`rbt_med_island_chowk` / chhatri pavilion & planters), ringed by 3–5 storey mixed shop-houses (chemists like Sharma Medical, kirana stores, kachori/sweet stalls, footwear and textile shops) in weathered Jaipur Pink, faded salmon, and chuna-white linework, with lively evening bazaar lighting.
2. **Pondrik Park** (`c12_11`, `x=817.4, z=407.3`)
   - Established public neighborhood park in Kanwar Nagar / Joshi Colony / Brahmpuri near Tal Katora.
   - Real character: mature neem, amaltas, and gulmohar canopy, Rajasthani-styled garden chhatris, walking paths for morning walkers and yoga, park benches, decorative boundary walls with iron gates, and surrounding 2–3 storey residential houses.
3. **Vashisht Public School** (`c14_9`, `x=1716.2, z=-125.2`)
   - Senior Secondary School (est. 1993) in Govind Nagar West near Amer Road.
   - Real character: multi-bay institutional classroom blocks in Civil Lines cream (`#dfd3bc`) and chuna lime white (`#ece5d5`), secure perimeter compound wall with sliding iron gate, central assembly court, neem shade trees, and parked school vans/autos at the gate.
4. **Royal Oxford Secondary School** (`c15_10`, `x=2094.4, z=155.1`)
   - Neighborhood secondary school east of Amer Road toward Shankar Nagar.
   - Real character: plastered institutional wings in warm ivory and pale ochre, brick-on-edge boundary wall coping, recessed entry gate, and dense 3-storey neighborhood residential blocks surrounding the campus.

## 3. Real Road Names in Chunk Data (`rd[].nm`)
- **Amer Road** (42 segments across `c13_9`, `c13_10`, `c13_11`, `c14_9`, `c14_11`): Major north-south arterial connecting Subhash Chowk to Jal Mahal and Amer. Wide 2–4 lane roadway (`w = 11 m`), lined with avenue trees, heritage/solar streetlights, and commercial-civic frontages.
- **Jamwa Ramgarh Road** (26 segments across `c16_9`, `c16_10`): Eastern arterial leading toward the Aravalli foothills and Jamwa Ramgarh; dusty worn asphalt, workshops, kirana shops, and stone-rubble/cream-plaster compounds.
- **Moti Katla Bazaar** (7 segments across `c14_11`, `c15_11`): Bustling historic bazaar running east from Subhash Chowk toward Char Darwaja; continuous shop-houses, dairy/kirana/spice stores, striped awnings, and Jaipur Pink/terracotta plaster.
- **Dayanand Marg** (4 segments in `c15_11`): East-side urban connector off Moti Katla Bazaar; mixed chuna-white residential and local commercial frontage.
- **Dariba Pan** (2 segments in `c14_11`): Historic Ramchandra Chaukari mohalla lane off Subhash Chowk known for traditional houses (Mookim House, Bansal House), carved teak doors, jaali windows, and compact courtyards.
- **Cozy Den** (1 segment in `c13_9`): Quiet residential pocket lane off Amer Road.

## 4. Architectural Vocabulary & Theme Bible Alignment
Following `fleet/reports/part1-w22-THEME.md` (**District 3: Civic/Bungalow — chuna whites + garden greens**, transitioning to **District 1/2: Jaipur Pink & Bazaar** at Subhash Chowk / Moti Katla):
- **Primary Walls (70–75%):** `walls_gates.wall.lime_white.*` (`chuna_white`, `warm_ivory`, `pale_ochre`, `mint_lime`), `walls_gates.wall.sandstone_ashlar.*` (`jodhpur_buff`, `dholpur_pink`, `weathered_stone`), `walls_gates.wall.stone_rubble.*` (`aravalli_buff`, `warm_ochre_stone`), and around Subhash Chowk / Moti Katla `walls_gates.wall.pink_weathered.*` (`faded_jaipur`, `dusty_rose`, `stained_cream`) and `walls_gates.wall.pink_fresh.*` (`jaipur_pink`, `chuna_cream`).
- **Bungalow & Civil Quarter Craft (`c12_9..c13_11`, `c14_9..c15_10`):**
  - Individualized bungalows with varied wall materials, gate types (`sliding_rail`, `collapsible_grill`, `rolling_shutter_small`), roof mumties (`plain_std`, `sandstone_chhatri`, `sloped_tin`, `modern_slab`), and garden states (lush `monsoon_deep` neem/gulmohar vs. parched `pre_monsoon_dry` kikar/date palm).
  - Back-lane and servant-quarter edges punctuated with `walls_gates.wall.brick_red.*` (`kiln_red`, `dusty_clay`), `walls_gates.wall.mixed_patch.*`, and `walls_gates.wall.precast_rcc.*`.
- **Subhash Chowk & Bazaar Craft (`c14_11`, `c15_11`, `c16_11`):**
  - Street-level shop interiors (counters, racks, seating) visible in hero market bays; awnings, bazaar signage (`signage.shop.*`, `signage.biz.*`), parked scooters/autos, thela carts, and warm/cool night lighting contrast (2200K sodium streetlamps + 6000K cool shop tubelights).
- **Physical & QA Discipline:**
  - All `pos.y` snapped to exact `heightmap.bin` terrain elevation (`+0.02 m` lift matching `groundMeshHeightAt` and within `[-0.02, +0.30]` of `heightAt`).
  - Strict zero-overlap AABB verification across all placements (including roads vs. roads and roads vs. buildings).
  - ≥ 90% procedural building coverage per chunk and ≥ 95% road polyline coverage per chunk, with border road modules terminating within 2 m of zone boundaries.
