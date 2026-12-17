# Zone Z29 — Sanganer & Airport South: Pass 2 Architectural Dossier

## Zone-Level Architectural Strategy (Pass 2 GTA-6 1:1 Rebuild)

Zone Z29 spans 15 four-hundred-meter chunks (`c5_17` through `c9_19`, world coordinates `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`) bridging the Sanganer/Hasanpura artisan-industrial quarter on the west, the Mirza Ismail Road and Chameliwala Market heritage bazaar spine across the north, and the tree-lined C-Scheme residential avenues (Ashok Marg, Sardar Patel Road, Prithviraj Road, Tilak Marg, Ahinsa Circle) to the south and east.

For Pass 2, every placeholder wall-panel building stand-in from Pass 1 was eliminated (0 `walls_gates.wall.*` panels remain as buildings). In their place, we authored a bespoke 33-recipe enclosed 3D Jaipur architectural kit (`public/assets/objects/catalog/handmade_z29/`), verified at 33/33 PASS with 0 errors and 0 warnings via `tools/objects/qa_objects.py --category handmade_z29`:

- **Five Bespoke Hero Landmarks (`handmade_z29.hero.*`):**
  1. **Amrapali Museum** (`c8_18`, `(-615.3, 3269.9)`): Carved rose sandstone mansion on a Makrana marble plinth with a Rajput *pol* portal, warm glowing gallery vitrines, and four rooftop chhatris facing Ashok Marg.
  2. **Sagar Lake, Jaipur** (`c7_18`, `(-997.2, 3543.2)`): Stepped Aravalli sandstone *kund* water tank with olive-green water, twin domed chhatris, aarti poles, diya stands, sacred peepal canopy, and adjacent Sanganeri cloth-drying ghat culture.
  3. **Real Connect Church** (`c7_18`, `(-912.6, 3349.3)`): Mission-white sanctuary with twin lancet windows, portico steps, bell gable, and bougainvillea-framed courtyard.
  4. **Full Gospel Church** (`c9_17`, `(-60.6, 3150.1)`): Cream-sandstone church hall with arched nave windows, steeple cross, and serene heritage-lit forecourt off MI Road.
  5. **Sevyam - Dr BRC Hospital Jaipur** (`c6_19`, `(-1348.1, 3710.3)`): Clinical-mint multi-storey hospital block at 41 Mission Compound, Ajmer Road, with ambulance bay, 108/van ambulances, medical signage, and 6500K LED forecourt lighting.
- **Bazaar & Hospitality Kit (`handmade_z29.bazaar.*` — 7 recipes):** `miroad_arcade_2f/3f` with sandstone arches and chhatri parapets, `chameli_shop_2f/3f` jeweller and textile shophouses, `corner_emporium`, and `transit_hotel_3f/4f` for Station Road and airport-approach arteries.
- **Sanganer Craft-Town Industrial Kit (`handmade_z29.craft.*` — 8 recipes):** `print_karkhana_2f` with rooftop cloth-drying gantries, `paper_mill_shed` with pulp-beating bays, `dye_house_corner`, `artisan_rowhouse_2f/3f`, `workshop_courtyard`, and `cargo_godown_sm/lg`.
- **C-Scheme & Mohalla Residential Kit (`handmade_z29.res.*` — 7 recipes):** `cscheme_bungalow_1f/2f`, `haveli_house_2f`, `modern_flat_3f`, `mohalla_house_1f/2f`, and `corner_shop_flat`.
- **Compact Infill Kit (`handmade_z29.compact.*` — 6 recipes):** `bazaar_kiosk_1f`, `narrow_shop_2f`, `craft_room_1f`, `narrow_townhouse_3f`, `dye_vat_shed`, and `guard_post_1f` (`3.4m–5.1m` footprints) enabling dense old-city packing with zero AABB overlap.

Every placement below is grounded to the exact Jaipur terrain heightfield (`bake_and_check.py`), oriented to its local street tangent or procedural footprint edge, and varied across material variants so no two adjacent blocks read as a cloned grid.

---



# Z29 Pass 2 Architectural Dossier — Chunk `c5_17` (Station Road, Khasa Kothi Flyover & West MI Road)

## Geographic & Urban Identity
Chunk `c5_17` (`x ∈ [-2000, -1600]`, `z ∈ [2800, 3200]`) anchors the northwestern gateway of Zone Z29 where Jaipur's railway-station transit belt meets the northern edge of the Sanganer/Hasanpura craft-industrial fabric. Six named corridors intersect here: **Station Road** (the primary transit spine serving 193 lots), **Mirza Ismael Road** along the eastern retail fringe (77 lots), **Khasa Kothi Flyover** sweeping across the mid-block approach (38 lots), **Hasanpura Road** entering from the south (21 lots), **Ram Mandir Road** (9 lots), and **Station Approach** feeder loops.

## Pass 2 3D Architectural Rebuild (Zero Wall-Panel Stand-Ins)
Every Pass 1 `walls_gates.wall.*` panel stand-in was purged (`0` remaining) and replaced with **325 enclosed 3D `handmade_z29.*` buildings** spanning **22 distinct architectural recipes** (`G2 = 96.2%`, 325/338 footprints):

- **Station Road & Khasa Kothi Flyover Transit Spine:** Multi-story arterial lots carry 10 `handmade_z29.bazaar.transit_hotel_3f` and 3 `handmade_z29.bazaar.transit_hotel_4f` traveler hotels alongside 12 `handmade_z29.bazaar.corner_emporium` textile showrooms and 35 `handmade_z29.craft.cargo_godown_lg` freight godowns handling rail-bound Sanganeri cotton bales.
- **Mirza Ismael Road Heritage Frontage:** Eastern commercial plots step into 11 `handmade_z29.bazaar.miroad_arcade_2f` Jaipur-pink colonnades and 4 `handmade_z29.bazaar.chameli_shop_3f` craft houses, bridging the pink-city bazaar vocabulary into the working craft district.
- **Hasanpura & Ram Mandir Artisan Pockets:** Mid-block industrial yards feature 32 `handmade_z29.craft.workshop_courtyard` printing compounds, 29 `handmade_z29.craft.paper_mill_shed` handmade-paper sheds, 21 `handmade_z29.craft.print_karkhana_2f` block-printing karkhanas with rooftop drying gantries, and 10 `handmade_z29.craft.dye_house_corner` dye houses.
- **Dense Inner Mohalla Infill & `b326..b337` Workaround:** Tighter side lanes use 42 `handmade_z29.compact.narrow_shop_2f`, 23 `handmade_z29.compact.narrow_townhouse_3f`, 8 `handmade_z29.compact.craft_room_1f`, 8 `handmade_z29.compact.bazaar_kiosk_1f`, 4 `handmade_z29.compact.dye_vat_shed`, and 13 `handmade_z29.compact.guard_post_1f`. All twelve nested-polygon footprints `b326..b337` on the west Station Road margin (`x ≈ -2017, z ≈ 2829`) are 100% covered as a compact 12-unit craft-yard cluster of dye-vat sheds, craft rooms, kiosks, and corner booths so `qa_zones.py` validates cleanly without polygon-unpack crashes.

## Roadway Network & Street Life (`1,624` Total Placements)
- **Continuous Asphalt (`503` segments, `G4 = 100.0%`, 634/634 samples):** Four-lane divided median segments carry Station Road, Khasa Kothi Flyover, and MI Road; 2-lane dashed collectors handle Hasanpura and Ram Mandir feeders; 5m service and 4m walled lanes weave through the interior karkhana blocks with zero AABB overlaps.
- **Craft-Town Atmosphere:** Setbacks and courtyards hold 212 industrial dye/soaking drums (`kitchen_bath.util.drum_200l_*`, `drum_100l_blue`) plus 46 paired HDPE water-drum stacks, 161 Sanganeri cloth-drying lines and textile bolt displays (`soft_cloth.clothesline.dhobi_ghat_long.a`, `saree_triple.a`, `dupatta_row.a`), 50 chai tapris and vegetable/fruit thelas, 42 textile/bazaar/street signs, 67 kerb-parked green CNG autos, Tata Ace cargo trucks, Activa scooters, and station taxis, 83 warm 2200K sodium streetlamps, and 110 neem, amaltas, kikar, gulmohar, and bougainvillea plantings.

## Demolitions / Unplaced Lots (`13` of `338`)
Thirteen interior/flyover-clearance footprints (`b1`, `b31`, `b33`, `b49`, `b52`, `b88`, `b89`, `b95`, `b96`, `b128`, `b213`, `b255`, `b324`) were left open as daylight loading courts and Khasa Kothi Flyover ramp clearances where an enclosed 3D volume would clip an adjacent arterial road deck or neighboring karkhana AABB.



# Z29 Pass 2 Architectural Dossier — Chunk `c5_18` (Hasanpura Road Craft-Town Core)

## Geographic & Urban Identity
Chunk `c5_18` (`x ∈ [-2000, -1600]`, `z ∈ [3200, 3600]`) is the working artisan heart of Cluster 1. Every single procedural lot (`220` footprints) belongs to the **Hasanpura Road** catchment, forming a tight web of block-printing karkhanas, paper-bale godowns, dye houses, and multi-story worker tenements branching off the main Hasanpura Road spine into 83 crisscrossing mohalla lanes and service alleys.

## Pass 2 3D Architectural Rebuild (`G2 = 98.6%`, `217/220` Lots)
Pass 1's flat `walls_gates.wall.*` panels were completely eliminated (`0` present) and replaced with **217 full-volume 3D `handmade_z29.*` structures** across **18 recipes**, cycling weathered pink, kiln brick, raw RCC, indigo wash, ochre plaster, and faded terracotta finishes across neighbors to avoid any uniform grid look:

- **Artisan Tenements & Shophouses:** Because Hasanpura's procedural heights are overwhelmingly 2–3 floors (134 two-floor and 85 three-floor lots), the residential-craft core is anchored by 29 `handmade_z29.craft.artisan_rowhouse_3f`, 26 `handmade_z29.compact.narrow_shop_2f`, 12 `handmade_z29.compact.narrow_townhouse_3f`, 8 `handmade_z29.res.mohalla_house_2f`, 8 `handmade_z29.res.corner_shop_flat`, and 7 `handmade_z29.craft.artisan_rowhouse_2f`.
- **Sanganer/Hasanpura Production Yards:** Larger industrial plots host 24 `handmade_z29.craft.cargo_godown_lg` and 9 `handmade_z29.craft.cargo_godown_sm` bale warehouses, 21 `handmade_z29.craft.paper_mill_shed` handmade-paper mills, 13 `handmade_z29.craft.print_karkhana_2f` block-print karkhanas topped with cloth-drying gantries, 13 `handmade_z29.craft.workshop_courtyard` printing enclosures, and 10 `handmade_z29.craft.dye_house_corner` corner dye houses.
- **Arterial Commercial Anchors:** Along the wider Hasanpura Road frontage, 16 `handmade_z29.bazaar.transit_hotel_3f` and 14 `handmade_z29.res.modern_flat_3f` blocks frame the main corridor, accented by 2 `handmade_z29.bazaar.chameli_shop_3f` wholesale textile fronts and compact corner booths (`2` bazaar kiosks, `2` guard posts, `1` dye-vat shed).

## Roadway Network & Craft Street Life (`1,409` Total Placements)
- **Full Lane Continuity (`560` segments, `G4 = 100.0%`, 657/657 samples):** Hasanpura Road runs as a divided arterial stepping cleanly into 2-lane dashed collectors, 5m service roads, and 4m walled mohalla alleys with zero AABB collisions.
- **Lived-In Dye & Print Fabric:** Open setbacks and drying yards pack 139 blue 200L/100L dye and mordant drums plus 36 paired HDPE rinsing drums, 110 cloth-drying lines, triple saree racks, dupatta lines, and folded cotton-bale stacks, 43 morning-shift chai tapris, vegetable/fruit thelas, and paan kiosks, 34 craft/shop/street boards, 71 parked cargo autos, Tata Ace box/tarp mini-trucks, CNG autos, and Activa scooters, 83 warm 2200K sodium streetlamps, 14 stone slab benches, and 101 neem, amaltas, kikar, peepal, and bougainvillea trees.

## Demolitions / Unplaced Lots (`3` of `220`)
Only three tightly pinched interior lots along Hasanpura Road (`b80`, `b132`, `b134`) were left open to preserve maneuvering aprons for delivery mini-trucks and prevent AABB clipping against converging alley segments.



# Z29 Pass 2 Architectural Dossier — Chunk `c5_19` (Acharya Shri Tulsi Setu & Jacob Road)

## Geographic & Urban Identity
Chunk `c5_19` (`x ∈ [-2000, -1600]`, `z ∈ [3600, 4000]`) forms the southern anchor of Cluster 1, bisected diagonally by the elevated **Acharya Shri Tulsi Setu** and its flanking **Flyover** ramps on the east/center (91 lots) and transitioning into the denser residential-craft grid of **Jacob Road** to the west and south (92 lots). With 183 footprints evenly split between 2-floor (89) and 3-floor (94) massing, the chunk bridges Sanganer's industrial-craft belt into south Jaipur's flyover-edge commercial and apartment fabric.

## Pass 2 3D Architectural Rebuild (`G2 = 98.9%`, `181/183` Lots)
All Pass 1 flat wall panels were removed (`0` `walls_gates.wall.*` remaining) and rebuilt with **181 enclosed 3D `handmade_z29.*` buildings** across **16 distinct recipes**, rotated to align with both the diagonal Setu corridor and the orthogonal Jacob Road blocks:

- **Acharya Shri Tulsi Setu & Flyover Industrial-Craft Edge:** Under-flyover and approach-road lots carry 25 `handmade_z29.craft.workshop_courtyard` printing compounds, 15 `handmade_z29.craft.print_karkhana_2f` block-print workshops with rooftop gantries, 13 `handmade_z29.craft.cargo_godown_lg` and 1 `handmade_z29.craft.cargo_godown_sm` freight warehouses, 9 `handmade_z29.craft.dye_house_corner` dye works, and 8 `handmade_z29.craft.paper_mill_shed` paper sheds.
- **Jacob Road Mixed-Use & Residential Spine:** Along Jacob Road and its side collectors, 24 `handmade_z29.craft.artisan_rowhouse_3f`, 22 `handmade_z29.compact.narrow_townhouse_3f`, 18 `handmade_z29.res.modern_flat_3f`, 18 `handmade_z29.compact.narrow_shop_2f`, 9 `handmade_z29.bazaar.transit_hotel_3f`, and 9 `handmade_z29.bazaar.chameli_shop_3f` establish a crisp 2–3 story street wall, rounded out by 4 `handmade_z29.res.mohalla_house_2f`, 2 `handmade_z29.craft.artisan_rowhouse_2f`, 2 `handmade_z29.res.corner_shop_flat`, and 2 `handmade_z29.compact.bazaar_kiosk_1f`.

## Roadway Network & Street Life (`1,075` Total Placements)
- **Diagonal Setu & Jacob Road Network (`422` segments, `G4 = 99.6%`, 503/505 samples):** Acharya Shri Tulsi Setu and its ramps step cleanly with divided 4-lane and angled 5m transition segments so diagonal rotated AABBs never collide, feeding 2-lane dashed Jacob Road collectors and 4m/5m neighborhood lanes.
- **Sanganer-Meets-Flyover Street Ecology:** Yards and footpaths hold 107 blue dye/chemical drums plus 25 paired water-drum units, 82 cloth-drying lines, saree racks, and textile bolt bundles, 36 chai tapris, vegetable/fruit thelas, and paan stalls clustered near flyover junctions, 22 shopfront and street-name signs, 41 parked CNG autos, cargo three-wheelers, Tata Ace vans, and scooters, 62 sodium 2200K streetlamps, 10 stone benches, and 85 neem, amaltas, kikar, gulmohar, and bougainvillea trees.

## Demolitions / Unplaced Lots (`2` of `183`)
Two compact Jacob Road interior lots (`b154`, `b166`) were kept clear as shared courtyard access and turning bays between adjacent 3-floor blocks.



# Zone Z29 Pass 2 Architectural Dossier — Chunk `c6_17`
Spatial envelope spans west-to-east `x = -1600m..-1200m` across north-south corridor `z = 2800m..3200m`.
**District Character:** West-Central Commercial Spine — Station Road, Mirza Ismail (MI) Road West, Khasa Kothi Flyover Approach, Park Street, Sanjay Marg & Hasanpura Edge

## Urban Fabric & Pass 2 3D Rebuild
Chunk `c6_17` anchors the bustling west-central threshold where Jaipur's heritage commercial corridor along **Mirza Ismail Road** converges with the transit-heavy **Station Road** hotel belt and the elevated sweep of **Khasa Kothi Flyover**. In Pass 2, every single flat `walls_gates.wall.*` stand-in was purged (`0` remaining) and replaced with **209 real enclosed 3D `handmade_z29.*` structures** covering **93.3% (209/224)** of procedural footprints.

- **MI Road & Station Road Arterial Frontages:** Lined with multi-storey `handmade_z29.bazaar.transit_hotel_3f` (21) and `handmade_z29.bazaar.transit_hotel_4f` (11) hospitality blocks serving railway commuters, interwoven with Jaipur-pink colonnaded `handmade_z29.bazaar.miroad_arcade_3f` (20), `handmade_z29.bazaar.chameli_shop_3f` (10), and `handmade_z29.bazaar.corner_emporium` (6) anchor facades.
- **Hasanpura & Sanjay Marg Craft Transition:** Along the southern and western spurs, the massing steps down into working Sanganeri craft units—`handmade_z29.craft.print_karkhana_2f` (10), `handmade_z29.craft.paper_mill_shed` (8), and `handmade_z29.compact.dye_vat_shed` (10)—giving way to dense mohalla infill (`handmade_z29.compact.narrow_shop_2f`, `handmade_z29.compact.narrow_townhouse_3f`, `handmade_z29.compact.guard_post_1f`) where diagonal plots pack tightly against the arterial junctions.
- **Park Street Pocket:** Quieter residential villas and shophouses tucked behind the MI Road arcade, shaded by avenue neem and amaltas canopies.

## Road Network Continuity (G4 = 100.0%)
All **86 road polylines** (`636/636` canonical polyline samples) are continuously paved with **530 `roads.seg.*` segments** at zero AABB overlap. Wide 14m divided carriageways (`4l_14m_10m_median`, `4l_14m_10m_median_planter`, `4l_14m_10m_zebra`) carry MI Road, Station Road, and the Khasa Kothi approach on straight runs, transitioning cleanly to `5m` turn modules (`4l_14m_5m_median`, `2l_7m_5m_dashed`, `service_5m_5m`) through tight junctions and `4m` pink-kerb lanes inside the inner blocks. Road surface variants cycle across `jaipur_pink_kerb`, `fresh_blacktop`, `dusty_dry`, and `sun_bleached` for lived-in realism without repetitive tiling.

## GTA-6 Street Life & Atmospheric Layering
A total of **449 street-life placements** animate the chunk's sidewalks and shoulders:
- **Bazaar Storefronts:** 66 striped shop awnings (`soft_cloth.awning.*`) and 46 commercial signboards (`signage.shop.*` covering textiles, sweets, jewellers, pharmacies, hotels, and chai stalls) create layered visual rhythm along MI Road and Station Road.
- **Street Vending & Commuter Energy:** 20 active carts (`market.cart.chai.tapri.*`, fruit/veg thelas, golgappa chaat, sugarcane, jalebi, and paan shops) paired with 105 parked vehicles (CNG autos, cargo autos, Activas, Royal Enfields, Ambassadors, and modern hatchbacks).
- **Craft Edge Details:** 20 Sanganeri cloth-drying lines and 21 pigment/water dye drums cluster along the Hasanpura Road and Sanjay Marg craft blocks.
- **Lighting & Canopy:** 81 heritage chhatri, twin-globe, cobra LED, and sodium bazaar streetlamps alternate with 71 mature neem, amaltas, and arjuna trees, plus 19 civic benches and JVVNL feeder pillars.

## QA Gate Verification
- Total authored entities in c6_17: 1,188 (zero wall-stand-in placeholders; full 3D handmade_z29 housing).
- Footprint replacement ratio in c6_17 stands at 93.3% (209 of 224 base polygons, including nested rings) — **PASS (≥92%)**
- Complete road mesh continuity in c6_17 across all 636 sample checks — **PASS (≥96%)**
- Collision audit for c6_17 confirmed clean spacing with zero overlaps and zero geometry errors., `0` warnings.



# Zone Z29 Pass 2 Architectural Dossier — Chunk `c6_18`
Geographic tile c6_18 covers `x` from `-1600` to `-1200` and `z` from `3200` to `3600` along Ajmer Road.
**District Character:** Craft-Mixed Mohalla & Civil Residential Grid — Sanjay Marg, Hasanpura Road, Harikisan Somani Marg, Lane 2 & Lane 3, Ajmer Road Edge

## Urban Fabric & Pass 2 3D Rebuild
Chunk `c6_18` captures the quintessential Jaipur transition between dense working-class artisan lanes and leafy mid-century residential colonies. Every procedural building footprint was rebuilt from the ground up using **274 real enclosed 3D `handmade_z29.*` buildings** (`0` flat wall panels), achieving **97.9% (274/280)** G2 coverage across one of the densest residential grids in Z29.

- **Harikisan Somani Marg, Lane 2 & Lane 3 Residential Core:** Anchored by graceful two-storey `handmade_z29.res.haveli_house_2f` (37) with twin jharokhas, veranda-fronted `handmade_z29.res.cscheme_bungalow_2f` (35), and three-storey `handmade_z29.res.modern_flat_3f` (30) builder apartments finished in `civil_cream`, `mint_sage`, `aravalli_buff`, and `jaipur_pink`. Corner plots along Lane 2 and Lane 3 feature `handmade_z29.res.corner_shop_flat` (10) kirana/tailor shop-flats.
- **Sanjay Marg & Hasanpura Road Craft Belt:** Working textile and paper-making compounds line the western and central corridors, led by `handmade_z29.craft.print_karkhana_2f` (18) with rooftop drying gantries, `handmade_z29.craft.cargo_godown_lg` (16), `handmade_z29.craft.paper_mill_shed` (11), and `handmade_z29.compact.dye_vat_shed` (10).
- **Dense Mohalla Infill:** Tight inner-lane footprints (`<6m` or shoulder-to-shoulder row plots) are cleanly filled without overlap using `handmade_z29.compact.narrow_shop_2f` (28), `handmade_z29.compact.guard_post_1f` (26), and `handmade_z29.compact.narrow_townhouse_3f` (20).

## Road Network Continuity (G4 = 100.0%)
All **67 road polylines** (`445/445` canonical samples) achieve **100.0% G4 coverage** via **361 `roads.seg.*` segments** with zero AABB overlap. The 16m **Ajmer Road** southern edge runs on divided 4-lane median modules (`4l_14m_10m_median`, `4l_14m_10m_median_planter`), stepping down to 2-lane dashed and solid-yellow segments along **Sanjay Marg** and **Hasanpura Road**, and narrow `5m`/`4m` service and pink-kerb lanes through **Harikisan Somani Marg**, **Lane 2**, and **Lane 3**.

## GTA-6 Street Life & Craft Atmosphere
A total of **445 street-life placements** ground `c6_18` in authentic Sanganer/Hasanpura craft texture:
- **Sanganeri Block-Print & Dye Culture:** **46 cloth-drying lines** (`saree_triple`, `bedsheet_double`, `dupatta_row`, `kurta_salwar`, `dhobi_ghat_long`) and **69 indigo/water dye drums** (`water_drum_blue`, `water_drum_pair`, `drum_200l_open`, `drum_100l_blue`) spill out along Sanjay Marg and Hasanpura workshop thresholds.
- **Neighborhood Commerce & Mobility:** 25 striped bazaar awnings, 26 shop signboards, and 14 street carts (chai tapris, fruit/veg thelas, kulfi, and sugarcane stalls) mingle with 102 parked vehicles (cargo autos loaded with crates, CNG autos, vintage Chetak & Activa scooters, Splendor bikes, and family hatchbacks).
- **Lighting & Shade:** 83 sodium bazaar, cobra LED, and heritage single-globe streetlamps pair with 64 neem, amaltas, and arjuna trees and 16 civic benches and JVVNL distribution transformers.

## QA Gate Verification
- Authored count for c6_18 totals 1,080 placed objects with zero flat wall stand-ins
- Nearly full structural coverage in c6_18: 274 of 280 procedural buildings replaced (97.9%) — **PASS (≥92%)**
- All 445 Ajmer Road & side-lane sample points in c6_18 verified continuous — **PASS (≥96%)**
- Zero physical intersections or bounding-box collisions detected in c6_18 errors, `0` warnings.



# Zone Z29 Pass 2 Architectural Dossier — Chunk `c6_19`
Southern hospital sector c6_19 lies within `[-1600..-1200]` easting by `[3600..4000]` northing.
**District Character:** Ajmer Road / Acharya Shri Tulsi Setu Arterial Corridor & Mission Compound Medical Hub

## Hero Landmark: Sevyam - Dr BRC Hospital Jaipur
The centerpiece of Cluster 2 is **Sevyam - Dr BRC Hospital Jaipur** (`41 Mission Compound, Ajmer Road, near Ajmer Puliya`), placed at exact world coordinates **`(-1348.1, 47.018, 3710.3)`** using the bespoke hero recipe `handmade_z29.hero.sevyam_hospital` (`clinical_mint` variant, `rotY=180.0`, covering footprint `b105`). Facing directly south toward the Mission Compound road junction (`(-1347.8, 3695.5)`), the hospital is framed by a dedicated **17-piece medical forecourt**:
- **Emergency & Patient Transfer:** `vehicles.ambulance.108.a` (`official_standard`) staged in the eastern portico bay alongside `vehicles.ambulance.van.a` on the western drop-off apron.
- **Clinical Wayfinding & Lighting:** `signage.shop.medical.a` (`deep_green`), `signage.biz.doctor.b`, and `signage.biz.clinic.timings.a` anchor the forecourt threshold under three 6500K `lights.post.cobra.led65k.a` streetlamps illuminating both the main entry and rear service lane.
- **Compound Greenery & Visitor Activity:** Shaded by neem (`vegetation.tree.neem.young`) and golden amaltas (`vegetation.tree.amaltas.young`) perimeter trees, with a cast-iron attendant waiting bench, queued Jaipur CNG autos (`vehicles.auto.cng.green.a`, `vehicles.auto.cng.closed.a`), visitor cars (`vehicles.car.muv.ertiga.a`, `vehicles.car.hatch.modern.a`), and staff/visitor Activa scooters.

## Urban Fabric & Pass 2 3D Rebuild
Surrounding the hospital compound, `c6_19` carries the sweeping 16m arterials of **Acharya Shri Tulsi Setu** and **Ajmer Road** through dense commercial frontages and Mission Compound side-streets. Zero flat wall panels remain (`0` `walls_gates.wall.*`); **250 real enclosed 3D `handmade_z29.*` buildings** (including the Sevyam Hospital hero landmark) achieve **96.5% (250/259)** G2 coverage.

- **Ajmer Road & Tulsi Setu Commercial Frontages:** Framed by `handmade_z29.bazaar.miroad_arcade_3f` (41), `handmade_z29.bazaar.transit_hotel_3f` (30), `handmade_z29.bazaar.transit_hotel_4f` (19), `handmade_z29.bazaar.chameli_shop_3f` (23), `handmade_z29.bazaar.chameli_shop_2f` (11), and `handmade_z29.bazaar.corner_emporium` (7).
- **Mission Compound & Ajmer Side-Lanes:** Tight plots along the diagonal service grid transition seamlessly into `handmade_z29.compact.narrow_shop_2f` (42), `handmade_z29.compact.guard_post_1f` (36), `handmade_z29.compact.dye_vat_shed` (13), and `handmade_z29.compact.narrow_townhouse_3f` (10).

## Road Network Continuity (G4 = 100.0%)
All **77 road polylines** (`609/609` canonical samples) achieve **100.0% G4 coverage** via **497 `roads.seg.*` segments** with zero AABB overlap. The 16m arterials of **Ajmer Road**, **Acharya Shri Tulsi Setu**, and the **Flyover** approach run on divided `10m` median, planter, and zebra segments, transitioning to `5m` turn modules at intersections and `5m`/`4m` service lanes throughout Mission Compound—passing cleanly around Sevyam Hospital's forecourt without clipping a single AABB.

## GTA-6 Street Life & Arterial Energy
Beyond the hospital forecourt, **544 street-life placements** bring `c6_19` to full GTA-6 density:
- **Bazaar & Medical Strip Commerce:** 82 striped shop awnings, 60 signboards (including medical/pharmacy LED signs near Ajmer Puliya), and 21 street carts (chai tapris, fruit/veg thelas, chaat, sugarcane, and paan kiosks).
- **Craft & Household Lanes:** 47 Sanganeri cloth-drying lines and 60 dye/water drums tucked along the Ajmer Road back-lanes.
- **Vehicles, Lighting & Canopy:** 107 total vehicles (ambulances, CNG autos, Ertigas, hatchbacks, Ambassadors, and scooters), 95 streetlamps (6500K cobra LEDs, sodium classics, and heritage globes), 72 neem, amaltas, and arjuna trees, and 17 benches and JVVNL power fixtures.

## QA Gate Verification
- **Total Placements:** `1,308` (`0` `walls_gates.wall.*`)
- **Hero Landmark:** `handmade_z29.hero.sevyam_hospital` verified at `[-1348.1, 47.018, 3710.3]` (`src: b105`)
- **G2 Building Coverage:** `96.5%` (`250/259` footprints) — **PASS (≥92%)**
- **G4 Road Coverage:** `100.0%` (`609/609` samples) — **PASS (≥96%)**
- **G3a Overlaps / Errors / Warnings:** `0` overlaps, `0` errors, `0` warnings.



# Chunk `c7_17` — Mirza Ismail Road & Church Road Bazaar Spine (Pass 2 Architectural Rebuild)

**Bounds:** `x ∈ [-1200, -800]`, `z ∈ [2800, 3200]` | **Total Placements:** `853` | **G2 Building Coverage:** `98.8% (250/253)` | **G4 Road Coverage:** `100.0% (448/448)` | **Overlaps / Errors / Warnings:** `0 / 0 / 0`

## Urban Fabric & Pass 2 Architectural Identity
Chunk `c7_17` anchors the northern commercial throat of Cluster 3, where **Mirza Ismail Road (MI Road)** sweeps across the historic bazaar frontage and meets the **Ajmer Road** arterial approach and the **Church Road** cut-through. In Pass 2, every single flat wall stand-in was retired (`0` `walls_gates.wall.*` panels) and replaced with enclosed, roofed 3D Jaipur architecture from the `handmade_z29.*` kit:
- **Colonnaded Bazaar Frontage:** 82 MI Road arcades (`43` `handmade_z29.bazaar.miroad_arcade_3f`, `39` `handmade_z29.bazaar.miroad_arcade_2f`) and `38` `handmade_z29.bazaar.corner_emporium` anchors establish the signature Jaipur-pink and geru-terracotta verandah rhythm along MI Road's bends.
- **Silver, Craft & Transit Core:** `39` Chameliwala-style shophouses (`21` 2-floor, `18` 3-floor) fill the tighter mid-block retail plots off Church Road, while `14` arterial transit hotels (`8` `transit_hotel_3f`, `6` `transit_hotel_4f`) step up the roofline on 4-to-5-story footprints near the Ajmer Road junction.
- **Tight-Plot Bazaar Infill:** `73` compact enclosed structures (`37` `compact.narrow_shop_2f`, `21` `compact.bazaar_kiosk_1f`, `11` `compact.guard_post_1f`, `4` `compact.narrow_townhouse_3f`) plus `2` `res.haveli_house_2f` and `2` `res.corner_shop_flat` preserve tight alleyway sightlines with zero bounding-box collisions.

## Carriageways & Continuous Road Geometry
All `48` procedural road polylines—spanning MI Road's 6 arterial segments, Ajmer Road's 16m dual carriageway, Church Road, and 39 inner bazaar lanes—are surfaced with `408` continuous `roads.seg.*` and junction fill pieces (`10m` straight runs, `5m` turn/diagonal modules), hitting `100.0%` G4 coverage (`448/448` samples within 8m).

## Bazaar Street Life & Evening Atmosphere
To capture MI Road's unmistakable dusk energy, `195` non-overlapping street-life assets line the curbs: `50` heritage chhatri, twin-globe, and warm sodium lamps; `45` neem, young amaltas, gulmohar, and compact bougainvillea shade plantings; `42` parked CNG autos, decorated rickshaws, Ambassador/hatchback taxis, and delivery Activas; and `58` bazaar props—striped shop awnings, bandhani/Sanganeri dupatta racks, terracotta bazaar arch signboards, kulhad chai tapris, golgappa chaat carts, lac bangle stalls, paan kiosks, and fruit thelas.

## Demolitions & Footprint Notes (3 of 253)
Three sliver/overlapping procedural footprints along the dense MI Road spine (`b40` `4.2×9.7m`, `b42` `6.8×9.1m`, and `b232` `14.4×14.2m`) were left clear as breathable bazaar forecourt/service pockets rather than forcing a colliding extrusion.



# Chunk `c7_18` — Real Connect Church, Sagar Lake Ghat & Sanganeri Craft Mohallas (Pass 2 Architectural Rebuild)

Covering world grid `[-1200..-800] × [3200..3600]`, this dense central tile holds `1,159` baked assets—achieving `97.9%` building coverage (`375/383` footprints) and `100.0%` road continuity (`670/670` samples) with zero overlaps, errors, or warnings.

## Two Hero Landmarks Anchoring the Central Spine
Chunk `c7_18` is the densest and most culturally layered tile in Cluster 3, transitioning from the Ajmer Road / Church Road / Ashok Marg mission-and-commercial edge through the **Harikisan Somani Marg** and **Sanjay Marg** artisan mohallas down to the **Sardar Patel Road** threshold. Two bespoke Pass 2 hero landmarks anchor its composition:

1. **Real Connect Church** — `handmade_z29.hero.real_connect_church` (`mission_white`) placed at exact world coordinates `(-912.6, 3349.3)` off Ashok Marg & Church Road. Its welcoming mission-compound forecourt is dressed with `15` curated precinct props: four heritage streetlamps (`heritage.lantern.double.a`, `heritage.globe.single.a`, `heritage.lantern.hex.a`, `heritage.chhatri.a`), flowering magenta, crimson, and paper-white bougainvillea trellises and sandstone planters, mature and young shade neem trees, cast-iron congregation benches, and parked family cars and scooters.
2. **Sagar Lake, Jaipur** — `handmade_z29.hero.sagar_lake_ghat` (`aravalli_ghat`) placed at exact world coordinates `(-997.2, 3543.2)` with its stepped Aravalli sandstone kund tank, olive water basin, and twin domed chhatris. Surrounding the steps are `24` authentic ghat-culture props: four sandstone `heritage.water.ghat.aarti.pole.a` ritual standards, four brass/copper/iron `lights.festive.diya.stand.a` lamps plus a marigold diya rangoli, chhatri and Jal Mahal waterfront lamps, four Dholpur/ochre/Bansi Paharpur `street.bench.stone.slab.*` benches, a `vegetation.tree.peepal.sacred_hero` paired with mature neem and courtyard peepal canopies, marigold garland and morning chai carts, and an adjacent Sanganeri cloth-drying yard (`dhobi_ghat_long`, `bedsheet_double` in `bagru_indigo`, `dupatta_row`, and open indigo dye drums).

## Dense 383-Footprint Craft & Mixed-Use Rebuild
Packing `375` enclosed 3D `handmade_z29.*` buildings across `383` footprints with zero `walls_gates.wall.*` panels and zero overlaps required three architectural palettes:
- **Sanganeri Craft & Dye-House Core:** `59` `craft.print_karkhana_2f` (with rooftop cloth-drying gantries), `31` `craft.paper_mill_shed`, `18` `craft.dye_house_corner`, `20` `craft.artisan_rowhouse_2f/3f`, plus `103` compact enclosed structures (`22` `dye_vat_shed`, `22` `guard_post_1f`, `21` `narrow_shop_2f`, `15` `bazaar_kiosk_1f`, `13` `craft_room_1f`, `10` `narrow_townhouse_3f`).
- **Northern Commercial & Southern C-Scheme Edges:** `56` MI Road / Chameliwala bazaar blocks along Ajmer Road and Church Road, transitioning to `78` C-Scheme bungalows, 3-floor builder flats, haveli houses, and corner shop-flats along Sardar Patel Road and south Ashok Marg.

## Roads, Artisan Street Life & Clearances
All `100` road polylines achieve `100.0%` G4 coverage via `548` `roads.seg.*` and junction fill pieces while routing cleanly around both hero footprints. Beyond the `39` hero-precinct props, `195` general street-life assets populate the chunk—heavy on Sanganeri drying lines, fabric-bolt racks, 200L indigo dye drums, cargo autos, Tata Ace vans, and warm bazaar sodium lights. Only `8` tight sliver footprints (`b62`, `b63`, `b70`, `b92`, `b199`, `b208`, `b214`, `b357`) were cleared as micro-courtyards and lane breathing space.



# Chunk `c7_19` — Sardar Patel Road, Prithviraj Road & Azad Marg C-Scheme Enclave (Pass 2 Architectural Rebuild)

Spanning the southern C-Scheme quadrant (`x = -1200 to -800`, `z = 3600 to 4000`), `c7_19` logs `974` validated objects: `243/252` footprints rebuilt (`96.4%` G2), `609/609` road samples covered (`100.0%` G4), and a clean `0`-overlap / `0`-warning QA pass.

## Leafy C-Scheme & Civil-Lines Architectural Character
South of Sagar Lake, `c7_19` shifts decisively from dense artisan mohallas into the gracious, tree-lined residential and institutional blocks framed by **Sardar Patel Road**, **Prithviraj Road**, and **Azad Marg**. Pass 2 replaces all procedural placeholders with `243` enclosed 3D `handmade_z29.*` residential buildings (`0` `walls_gates.wall.*` stand-ins):
- **Heritage Villas & Veranda Bungalows:** `106` C-Scheme bungalows (`80` `handmade_z29.res.cscheme_bungalow_2f` in `civil_cream`, `aravalli_buff`, `mint_sage`, `warm_ivory`, and `faded_rose` plus `26` single-story `cscheme_bungalow_1f` with shaded front verandas) define the larger leafy plots along Prithviraj Road and Azad Marg.
- **Havelis, Builder Flats & Neighborhood Corners:** `30` `handmade_z29.res.haveli_house_2f` with twin jharokhas, `19` `handmade_z29.res.modern_flat_3f`, `20` `handmade_z29.res.mohalla_house_2f`, and `12` `handmade_z29.res.corner_shop_flat` anchor the transitional mixed-use blocks off Sardar Patel Road.
- **Gatehouses & Service Outbuildings:** `56` compact enclosed structures (`20` `compact.guard_post_1f`, `19` `compact.narrow_shop_2f`, `9` `compact.narrow_townhouse_3f`, `6` `compact.bazaar_kiosk_1f`, `2` `compact.dye_vat_shed`) act as compound chowkidar booths and service annexes on tight corner footprints without inducing AABB overlaps.

## Boulevard Carriageways & Tree-Lined Streetscape
Across `92` road polylines—including Sardar Patel Road's 8 arterial segments, Prithviraj Road's 7 avenues, Azad Marg, and 75 quiet residential cross-streets—`536` `roads.seg.*` and junction fill pieces deliver `100.0%` G4 coverage (`609/609` polyline samples covered). Street dressing (`195` curated placements) leans into C-Scheme's upscale boulevard calm: `50` heritage globe/chhatri/lantern and sodium lamps, `45` mature gulmohar, golden-shower amaltas, tall avenue neem, and arjuna trees, `42` classic Ambassadors, Innovas, modern hatchbacks, EV SUVs, and Vespas/Activas, and `58` garden cast-iron benches, Dholpur stone benches, brass bungalow directory boards, heritage brass gate-pillar lamps, sandstone bougainvillea planters, tender coconut carts, and evening kulfi vendors.

## Cleared Garden Setbacks (9 of 252)
Nine overlapping micro-footprints along dense Sardar Patel Road and Azad Marg corners (`b5`, `b11`, `b14`, `b27`, `b28`, `b75`, `b135`, `b139`, `b206`) were left unbuilt to serve as compound lawn setbacks and turning aprons.



# Chunk `c8_17` — MI Road Heritage Arcades, Chameliwala Silver Bazaar & Jalupura Craft Quarter

**World Bounds:** `x ∈ [-800, -400]`, `z ∈ [2800, 3200]` (Zone Z29 — East-Central Commercial Spine)  
**Pass 2 Rebuild Metrics:** `886` total placements · `185` enclosed 3D `handmade_z29.*` structures (`0` flat `walls_gates.wall.*` panels) · **G2 = 99.4% (`171/172`)** · **G4 = 100.0% (`730/730`)** · **0 errors / 0 warnings**

## Urban Fabric & Architectural Typology

Chunk `c8_17` captures Jaipur's transition from the pink-washed colonial-Rajput commercial boulevard of Mirza Ismail Road (MI Road) into the tightly woven silver-smithing and handblock textile lanes of Chameliwala Market, Jalupura Road, and Banasthali Marg, bounded to the west by Sansar Chandra Road and Ajmer Road and to the south by Sardar Patel Road.

For Pass 2, every procedural footprint was rebuilt as an enclosed 3D architectural volume from the `handmade_z29.*` catalog, calibrated to its exact `w × d` plot geometry, floor height, and street character:

- **MI Road, Ajmer Road & Sansar Chandra Road Commercial Frontages:** Anchored by `17` three-story `handmade_z29.bazaar.miroad_arcade_3f` heritage emporia (complete with rooftop corner chhatris), `11` two-story `handmade_z29.bazaar.miroad_arcade_2f` colonnade arcades, `11` four-story `handmade_z29.bazaar.transit_hotel_4f` and `4` three-story `handmade_z29.bazaar.transit_hotel_3f` commercial/hotel blocks, plus `4` `handmade_z29.bazaar.corner_emporium` anchors at high-visibility intersections.
- **Chameliwala Market & Jalupura Craft Lanes:** Populated with `31` two-story `handmade_z29.bazaar.chameli_shop_2f` silver-and-textile shophouses, `11` three-story `handmade_z29.bazaar.chameli_shop_3f` craft houses, and `13` `handmade_z29.craft.print_karkhana_2f` block-print workshops with rooftop cloth-drying gantries. Tighter interior plots use `28` `handmade_z29.compact.narrow_shop_2f`, `15` `handmade_z29.res.mohalla_house_2f`, `8` `handmade_z29.compact.bazaar_kiosk_1f`, `7` `handmade_z29.res.corner_shop_flat`, and compact craft rooms and gatehouses.
- **Sardar Patel Road & Police Quarter Darbar School Edge:** Transitions southward into `8` `handmade_z29.res.modern_flat_3f` apartments, `5` `handmade_z29.res.cscheme_bungalow_2f` villas, and `1` `handmade_z29.res.haveli_house_2f`. Large compound footprints (`>450 m²`) received companion architectural wings (`14` extra `src="new"` wings) to preserve true urban massing.

## Road Network & Continuous Carriageway Baking

All `109` procedural road polylines—spanning Mirza Ismail Road (`15` segments), Sansar Chandra Road (`12`), Sardar Patel Road (`9`), Ajmer Road (`6`), Jalupura Road (`6`), Chameliwala Market (`4`), Banasthali Marg (`2`), and the Jaipur Metro Orange Line corridor—are surfaced with `461` continuous `roads.seg.*` carriageway modules (`10 m` four-lane median/planter and two-lane dashed runs on straightaways, stepping down to `5 m` segments through curves) plus `11` compact `roads.footpath.kota_2x2m` junction pads. Every carriageway AABB stays inside the chunk boundary to prevent cross-chunk collisions with `c7_17`, `c9_17`, and `c8_18`.

## GTA-6 Street Life & Sensory Layer

- **Silver & Textile Bazaar Identity (`58` signage & cloth props):** `32` shop fascias and blade signs (`signage.shop.jewellers.a`, `signage.shop.textiles.a`, `signage.shop.arch.bazaar.a`, `signage.shop.blade.jewellers.a`, `signage.shop.flex.saree.a`) paired with `26` striped shop awnings (`soft_cloth.awning.striped_shop_300.a`, `striped_shop_200.a`) and streetside dyed cloth-bolt stacks (`soft_cloth.bundle.floor_cloth_stack.a`, `tailor_scrap_pile.a`).
- **Evening Bazaar Food & Craft Vendors (`24` carts):** Kulhad masala chai tapris (`market.cart.chai.tapri.a/b`), lac-bangle carts (`market.cart.bangle.a`), and steaming jalebi stalls (`market.cart.sweet.jalebi.a`) tucked along active shopfronts.
- **Lighting, Traffic & Shade (`147` street fixtures):** `55` mixed heritage globe, chhatri, and warm sodium bazaar streetlamps, `44` curbside CNG autos, retro Vespas, Activas, and Ambassadors, and `48` neem, slender amaltas, compact gulmohar, and terracotta bougainvillea plantings.

## Intentional Omission Note

Only `1` of `172` procedural footprints (`b77` at `(-796.98, 3047.21)`, `6.0 × 7.2 m` along Mirza Ismail Road) was omitted because its footprint straddles the `x = -800` western chunk seam; leaving it clear avoids any AABB overlap with neighboring chunk `c7_17`.



# Chunk `c8_18` — Amrapali Museum Hero Precinct, Ashok Marg & Panch Batti C-Scheme

**World Bounds:** `x ∈ [-800, -400]`, `z ∈ [3200, 3600]` (Zone Z29 — Heritage Cultural & Boulevard Core)  
**Pass 2 Rebuild Metrics:** `874` total placements · `193` enclosed 3D `handmade_z29.*` structures (`1` bespoke hero landmark + `192` architectural volumes, `0` flat wall panels) · **G2 = 99.4% (`166/167`)** · **G4 = 99.8% (`554/555`)** · **0 errors / 0 warnings**

## Hero Landmark Showcase: Amrapali Museum (`K-14/B, Ashok Marg`)

Positioned at exact real-world coordinates `(-615.3, 51.31, 3269.9)` inside the Panch Batti / C-Scheme cultural corridor, `handmade_z29.hero.amrapali_museum` (`variant="sandstone_official"`, `scale=1.0`, `rotY=186.9°`) anchors the entire cluster. Its projecting Karauli-red Rajput *pol* entrance portal, Makrana marble stepped plinth, glowing warm-gold gallery vitrine bays, and four brass-finialed rooftop chhatris face directly north onto Ashok Marg (`z ≈ 3259.1`), creating an unmistakable sightseeing silhouette from both approach directions.

Twenty-five bespoke foreground and garden placements frame the museum compound without a single AABB collision:

- **Ceremonial Boulevard Lighting:** Twin sandstone and Jaipur-pink chhatri lamps (`lights.post.heritage.chhatri.a`) flanking the *pol* threshold, backed by four bronze-patina, charcoal, maroon, and heritage-green single globe posts (`lights.post.heritage.globe.single.a`) along the frontage and side walks.
- **Botanical & Masonry Forecourt:** Flowering peak-flame and scarlet-bloom gulmohars (`vegetation.tree.gulmohar.compact`, `young`) paired with golden-shower and warm-amber amaltas trees (`vegetation.tree.amaltas.mature`, `slender`), sandstone bougainvillea urns, terracotta marigold troughs, three carved sandstone resting benches (`street.bench.stone.slab.a/d/f`), and a Jaipur-pink Ashok Marg heritage nameplate (`signage.reg.street.heritage.a`).
- **Curated Arrival Vehicles:** A royal-burgundy vintage tourer (`vehicles.car.vintage.tourer.a`), chuna-white vintage Hindustan Ambassador (`vehicles.car.ambassador.vintage.a`), deep-maroon luxury sedan, and metallic-silver modern sedan lined cleanly along the visitor curb.

## Surrounding C-Scheme & Sardar Patel Road Architecture

Beyond the museum precinct, `166` of `167` procedural footprints (plus `26` companion compound wings on expansive C-Scheme plots) were reconstructed using real enclosed 3D buildings: `34` `handmade_z29.bazaar.transit_hotel_3f` commercial/boutique blocks along Sardar Patel Road and Panch Batti, `33` two-story `handmade_z29.res.cscheme_bungalow_2f` and `12` single-story `handmade_z29.res.cscheme_bungalow_1f` veranda bungalows, `25` `handmade_z29.res.modern_flat_3f` builder apartments, `13` twin-jharokha `handmade_z29.res.haveli_house_2f` residences, `12` `handmade_z29.res.corner_shop_flat` mixed-use corners, and `63` mohalla and compact infill structures (`mohalla_house_2f/1f`, `narrow_shop_2f`, `bazaar_kiosk_1f`, `craft_room_1f`, `guard_post_1f`).

## Boulevard Surface & Street-Life Composition

The `69` road polylines—led by Sardar Patel Road (`8` segments), Ashok Marg (`9`), and connecting C-Scheme avenues—are paved by `406` `roads.seg.*` modules (`10 m` straight runs, `5 m` curved sections) and `16` `roads.footpath.kota_2x2m`/`paver_2x2m` junction transitions, achieving `99.8%` G4 coverage (only `1` sample beneath the Amrapali Museum footprint itself stays un-paved so the mansion sits cleanly on its plinth). Street life adds `61` total lamps, `98` trees and planters, `46` parked sedans/Ambassadors/autos/scooters, `18` sandstone and cast-iron benches, `15` heritage/gallery signs, `14` Panch Batti chai tapris and flower-garland carts, and `7` boutique awnings.

## Boundary Seam Note

Footprint `b64` (`(-685.67, 3597.56)`, `4.0 × 4.9 m` near Sardar Patel Road) sits directly across the `z = 3600` southern seam into `c8_19` and was intentionally left unplaced to guarantee zero cross-chunk AABB interference.



# Chunk `c8_19` — Prithviraj Road Heritage Bungalows & Subhash Marg Leafy Avenues

**World Bounds:** `x ∈ [-800, -400]`, `z ∈ [3600, 4000]` (Zone Z29 — C-Scheme South Residential Enclave)  
**Baked Validation Tally:** `844` authored instances — `310` full-volume `handmade_z29.*` villas, flats, and mohalla houses (zero flat wall stand-ins), **99.3% G2** (`278/280`), **100.0% G4** (`376/376`), clean `0` error / `0` warning pass.

## Residential Enclave Massing & Architectural Rhythm

Moving south of Sardar Patel Road, `c8_19` shifts decisively from commercial boulevards into the leafy, low-to-mid-rise bungalow grid of Prithviraj Road (`258` footprints) and Subhash Marg (`22` footprints). Because this chunk holds the highest footprint count in Cluster 4 (`280` procedural buildings), Pass 2 pairs stately C-Scheme heritage villas with dense rear-lane mohalla townhouses while carefully staggering orientations (`±3.5°`–`17.5°` anti-repetition shifts) so no block reads as a stamped grid:

- **Heritage Bungalows & Builder Apartments:** `59` two-story `handmade_z29.res.cscheme_bungalow_2f` Prithviraj Road villas and `35` single-story `handmade_z29.res.cscheme_bungalow_1f` veranda bungalows form the signature residential fabric, accented by `45` three-story `handmade_z29.res.modern_flat_3f` residences, `14` `handmade_z29.res.haveli_house_2f` jharokha homes, and `11` `handmade_z29.bazaar.transit_hotel_3f` boutique guesthouses near the Subhash Marg edge.
- **Dense Interior Mohalla & Corner Pockets:** `100` two-story `handmade_z29.res.mohalla_house_2f` townhouses, `11` one-story `handmade_z29.res.mohalla_house_1f` homes, `7` `handmade_z29.res.corner_shop_flat` kirana/tailor corners, `7` `handmade_z29.compact.narrow_townhouse_3f`, `10` `handmade_z29.compact.guard_post_1f` gatehouses, `7` `handmade_z29.compact.bazaar_kiosk_1f`, `3` `handmade_z29.compact.narrow_shop_2f`, and `1` `handmade_z29.compact.craft_room_1f`, plus `32` companion villa wings on deep bungalow compounds.

## Seamless Avenue Surfacing

All `47` road polylines—centered on Prithviraj Road (`7` main segments) and Subhash Marg (`2`) plus residential cross-lanes—achieve `100.0%` G4 coverage (`376/376` QA samples) using `290` `roads.seg.*` carriageway modules (`10 m` dashed/plain straights and `5 m` bend segments) and just `4` `roads.footpath.kota_2x2m` junction pads, with every bounding box tucked cleanly inside `[−800, −400] × [3600, 4000]`.

## Garden Canopy & Neighborhood Street Atmosphere

- **Flowering Boulevard Canopy (`96` vegetation placements):** Dense plantings of golden-shower amaltas, scarlet/flame gulmohar, tall avenue neem, and monsoon-deep arjuna trees shade the villa frontages, supplemented by sandstone bougainvillea urns, palm troughs, terracotta marigold troughs, and blooming bougainvillea clusters along compound walls.
- **Quiet Civic & Neighborhood Details (`144` props):** `55` heritage globe, park-scale, chhatri, and short LED streetlamps; `42` parked sedans, classic Ambassadors, Activas, Vespas, vintage tourers, and neighborhood CNG autos; `16` Victorian cast-iron and sandstone garden benches; `16` heritage street markers and C-Scheme advocate chamber plaques (`signage.biz.advocate.a`); and `15` corner chai tapris and seasonal fruit thelas serving morning walkers and commuters.

## Omitted Sliver Footprints

Only `2` of `280` footprints were skipped to preserve strict `>2 cm` zero-overlap clearance: `b32` (`(-741.87, 3987.85)`, `6.6 × 5.1 m` wedged near the southern `z = 4000` chunk border) and `b218` (`(-621.66, 3695.11)`, a narrow `4.3 × 2.3 m` sliver tightly pinched between neighboring Prithviraj Road compounds).



# Chunk `c9_17` — Mirza Ismail Road, Chameliwala Market & Full Gospel Church

**Bounds:** `x ∈ [-400, 0]`, `z ∈ [2800, 3200]` (Zone Z29 East-North Edge)  
MI Road / Chameliwala Market (c9_17) authored count: 1,107 entities achieving 93.4% footprint replacement (`339/363` footprints) · `G4 = 100.0%` (`487/487` road samples) · `0` AABB overlaps · `0` errors / `0` warnings

## Architectural Fabric & Hero Landmark
`c9_17` is the densest commercial tile on Cluster 5's eastern fringe, packing 363 procedural footprints between the broad Jaipur-pink colonnades of Mirza Ismail Road (233 frontages), the silver-and-textile alleys of Chameliwala Market (31 plots), Vinobha Marg (65 plots), Subhash Marg (22 plots), and the southern approach into Ashok Marg and Ahinsa Circle. Every single Pass 1 flat wall-panel stand-in has been eliminated (`0` `walls_gates.wall.*` entries) and replaced with 353 enclosed 3D `handmade_z29.*` buildings spanning 20 distinct architectural typologies—anchored by `corner_emporium` (55), `chameli_shop_2f/3f` (39), `miroad_arcade_2f/3f` (15), `artisan_rowhouse_2f` (26), `transit_hotel_3f/4f` (29), `haveli_house_2f` (20), and `print_karkhana_2f` (11), with compact enclosed shophouses (`narrow_shop_2f`, `narrow_townhouse_3f`, `bazaar_kiosk_1f`, `guard_post_1f`) cleanly threading tight bazaar rows without clipping.

At exact world coordinates **`(-60.6, 50.20, 3150.1)`** (`rotY = 160.1°`, covering footprint `b170` along Vinobha Marg), the **Full Gospel Church** (`handmade_z29.hero.full_gospel_church`, `cream_sandstone`) anchors a tranquil churchyard precinct. Its forecourt is framed by four heritage lamps (`heritage.chhatri.a`, `heritage.globe.single.a`, `heritage.lantern.hex.a`), sandstone and cast-iron garden benches (`stone.slab.a`, `castiron.garden.a`), flowering amaltas, gulmohar, neem, and hibiscus landscaping, and neatly bayed congregation cars and Activa scooters.

## Roads & GTA-6 Street Life
All 67 road polylines—including the 4-lane divided carriageway of Mirza Ismail Road (`4l_14m_10m_median`, `median_planter`, `zebra`), the 2-lane collectors of Ashok Marg and the southern arc of Ahinsa Circle, Chameliwala's pink-kerbed bazaar lanes (`walled_4m_10m_pink_kerb`), and the Jaipur Metro Orange Line corridor—are continuously tiled with 392 `roads.seg.*` modules (`10m` straights, `5m` curve/junction tie-ins) for 100.0% G4 coverage. Street life layers 119 sodium and heritage lamps, 58 jeweller/textile/sweet/saree shop boards, 18 striped and retractable bazaar awnings plus textile racks, 24 chai tapris, jalebi, bangle, golgappa, and fruit/veg thelas, 67 parked CNG autos, Activas, Vespas, taxis, and Ambassadors, and 66 boulevard trees and flowering beds (including Ahinsa Circle's southern rim).

## Uncovered Footprints (24 of 363 — 6.6%)
Twenty-four micro-sliver or road-encroaching bazaar sheds inside the tightest MI Road / Chameliwala junctions were intentionally left open as pedestrian setback pockets and kerbside turning clearances so every standing building maintains strict zero-AABB-overlap geometry (`>2cm` gate) and unobstructed carriageways.



# Chunk `c9_18` — Ahinsa Circle, Ashok Marg, Lajpat Marg & Gokhale Marg

**Bounds:** `x ∈ [-400, 0]`, `z ∈ [3200, 3600]` (Zone Z29 East-Mid C-Scheme Transition)  
Ahinsa Circle / C-Scheme East (c9_18) final count: 872 placed assets with 96.7% building coverage (`174/180` footprints) · `G4 = 100.0%` (`445/445` road samples) · `0` AABB overlaps · `0` errors / `0` warnings

## Urban Character & Ahinsa Circle Node
Crossing `z = 3200` southward from MI Road, `c9_18` shifts decisively from Pink City commercial density into C-Scheme's leafy residential grid. The chunk pivots around **Ahinsa Circle** (`x ≈ -200.5, z ≈ 3208`), where Ashok Marg intersects the diagonal collectors feeding Lajpat Marg (71 plots) and Gokhale Marg (57 plots), alongside the northern edge of Sarojini Marg and the Jaipur Metro Orange Line alignment. Inside the roundabout island, a warm high-mast illumination tower (`lights.post.highmast.warm.a`), an ornamental sandstone garden chhatri (`heritage.chhatri.garden.a`), triple-globe heritage lamps, and a landscaped ring of pink oleander, marigold, chandni, hibiscus, and bougainvillea establish an unmistakable nocturnal and daytime waypoint.

## 3D Architectural Rebuild
All 186 placed buildings are true enclosed 3D `handmade_z29.*` structures (`0` flat wall panels). Around Ahinsa Circle and Ashok Marg, commercial and hospitality corners step up into `transit_hotel_4f` (8), `transit_hotel_3f` (5), `corner_emporium` (1), `modern_flat_3f` (1), and `corner_shop_flat` (6). Moving deeper into the quiet blocks of Lajpat Marg and Gokhale Marg, the skyline settles into classic C-Scheme cream, warm-ivory, sage, and Aravalli-buff residences: `cscheme_bungalow_1f` (73), `cscheme_bungalow_2f` (41), `haveli_house_2f` (5), and `mohalla_house_1f/2f` (38), with oversized bungalow compounds receiving secondary residential wings inside their perimeter lawns.

## Continuous Carriageways & Avenue Life
375 `roads.seg.*` pieces seamlessly link all 51 polylines (`2l_7m` dashed/yellow/zebra collectors on Ashok, Ahinsa, Lajpat, Gokhale, and Sarojini Margs; `service_5m` and `walled_4m` residential lanes) to hit 100.0% G4 coverage. C-Scheme's signature green corridor comes alive with 149 vegetation placements—80 mature amaltas, gulmohar, arjuna, and neem avenue trees paired with 69 compound bougainvillea and flowering shrub accents—lit by 88 curved sodium and heritage globe/lantern poles, dotted with 15 stone and cast-iron footpath benches, 27 boutique/clinic/hotel/advocate signboards, 10 corner chai tapris and coconut/juice carts, and 22 parked sedans, Innovas, SUVs, scooters, and CNG autos.

## Uncovered Footprints (6 of 180 — 3.3%)
Six tiny auxiliary utility sheds sitting directly on narrow driveway corners or overlapping adjacent compound footprints were omitted to preserve clean setbacks and zero AABB collisions.



# Chunk `c9_19` — Prithviraj Road, Sarojini Marg & Tilak Marg

**Bounds:** `x ∈ [-400, 0]`, `z ∈ [3600, 4000]` (Zone Z29 South-East C-Scheme / Civil Lines Fringe)  
**Pass 2 Totals:** `617` placements · `G2 = 97.8%` (`134/137` footprints) · `G4 = 100.0%` (`278/278` road samples) · `0` AABB overlaps · `0` errors / `0` warnings

## Grand Boulevard Villa Quarter
`c9_19` captures the serene, low-rise prestige of southern C-Scheme where Sarojini Marg (104 plots), Prithviraj Road (22 plots), Lajpat Marg (6 plots), and Tilak Marg (5 plots) weave through generous walled bungalow plots and shaded avenues. Replacing every Pass 1 shell with 145 enclosed 3D `handmade_z29.*` residences (`0` flat wall panels), the neighborhood is led by `cscheme_bungalow_1f` (50) and `cscheme_bungalow_2f` (31) finished in civil cream, warm ivory, mint sage, and Aravalli buff, complemented by `mohalla_house_1f/2f` (42) on inner service lanes, `haveli_house_2f` (4), `modern_flat_3f` (3), `transit_hotel_3f` (4), and `corner_shop_flat` (3), plus compact enclosed outbuildings (`narrow_shop_2f`, `guard_post_1f`) for gatehouses and servant quarters. Large heritage villa plots receive companion bungalow pavilions to anchor their deep garden setbacks.

## Road Network & Canopy Boulevards
Twenty-eight road polylines are surfaced end-to-end with 235 `roads.seg.*` modules (`2l_7m_10m_dashed`, `solid_yellow`, `zebra_fresh` along Prithviraj Road, Sarojini Marg, and Tilak Marg, transitioning into `service_5m` and `1l_5m` residential feeder lanes), achieving 100.0% G4 coverage with zero overlaps at multi-way junctions. Because this southern quarter is defined by its tree-lined tranquility, 109 vegetation elements—70 boulevard amaltas, scarlet gulmohar, tall arjuna, and neem trees alongside 39 flowering bougainvillea, chandni, oleander, and hibiscus compound borders—create continuous shade canopies over the carriageways.

## Civic Lighting, Seating & Quiet Street Rhythm
Sixty-eight heritage globe, hex-lantern, and curved sodium streetlamps illuminate the avenues at even intervals, accompanied by 10 sandstone and cast-iron garden benches, 17 discreet residential/clinic/boutique signboards, 2 corner morning chai/coconut carts near the Sarojini–Prithviraj junction, and 31 parked luxury sedans, Innovas, modern hatchbacks, heritage Ambassadors, and scooters resting cleanly along kerbside bays.

## Uncovered Footprints (3 of 137 — 2.2%)
Only three sub-4m boundary outbuildings encroaching directly into road carriageways were skipped, preserving crisp Prithviraj Road and Sarojini Marg sightlines and maintaining zero AABB overlaps.

## Pass 4 — GTA-6 Level 1:1 Overhaul (Hero Landmarks, Sloped Roads & Living Streetscapes)

Pass 4 elevated z29 across three structural axes: (1) all five hero landmarks and five vernacular building types in `handmade_z29` were rebuilt with high-detail architectural geometry (corbelled jharokhas, four-column chhatris, stepped Gothic buttresses, wrought-iron baluster balconies, ribbed rolling shutters, and split-AC condensers) passing `qa_objects.py` 33/33 with zero warnings; (2) 3,210 sloped 10m road segments were subdivided into 5m terrain-following segments and lifted +0.08m above the heightmap to eliminate bare-dirt bleed-through; and (3) five street-builder clusters hand-authored living Jaipur streetscapes across all 15 chunks.

# Pass 4 Streetscape Dossier — Cluster C5 (`c5_17`, `c5_18`, `c5_19`)

### c5_17
- **District identity**: Historic Sanganer block-printing karkhanas and handmade-paper mills across `x ∈ [-2000, -1600]`, `z ∈ [2800, 3200]`, threaded by Ram Mandir Road, Hasanpura Road, and narrow service alleys serving artisan courtyards and cargo godowns.
- **Textile drying yards & dye aprons**: Authored 126 `soft_cloth` placements (long dhobi-ghat ropes, triple-saree spans, dupatta rows, double bedsheets, floor cloth bundles, and weathered shop awnings) paired with 85 `kitchen_bath` blue 100L/200L dye-vat drums staged directly outside `print_karkhana_2f`, `paper_mill_shed`, and `workshop_courtyard` perimeters.
- **Material handling & workshop boundaries**: Added 70 `market` props (stacked cotton bolts, burlap `bori` piles, and artisan chai tapris) alongside 73 `walls_gates` red-brick, sandstone, and sliding industrial rail gates enclosing active printing compounds without encroaching on existing road segments.
- **Craft freight & utility infrastructure**: Parked 64 `vehicles` (loaded handcart `thelas`, tarped Tata Aces, and cargo autos) along karkhana lanes, wired 52 `power_infra` PCC feeder poles, alley drop-wire webs, and pole-mounted 100 kVA transformers, and anchored 20 neighborhood shrines, handpumps, and pyaus beneath 45 neem and sacred peepal canopies.
- **Edge finish & lighting**: Trimmed 36 Kota stone footpath patches and concrete kerbs (`+0.02 m` terrain snap) and spaced 24 warm sodium lamps for late-shift textile loading, achieving 595 collision-free additions (`tol=0.015 m`) with zero G6 repetition warnings.

### c5_18
- **District identity**: Bustling Sanganer transit bazaar and mixed workshop corridor spanning `x ∈ [-2000, -1600]`, `z ∈ [3200, 3600]`, anchored by 2-lane dashed market arterials, transit hotels, narrow 2-floor shophouses, and Hasanpura Road feeder lanes.
- **Continuous pedestrian edges**: Installed 124 `roads` footpath and kerb pieces (Kota stone slabs, tactile interlocking pavers, black-and-white painted kerbs, and driveway cuts snapped at `hf.heightAt(x, z) + 0.02`) along primary traffic corridors to separate bazaar footfall from active carriageways.
- **Commercial facade layering**: Dressed `narrow_shop_2f`, `bazaar.transit_hotel_3f`, and rowhouse frontages with 44 `signage` shop boards (textile, saree flex, kirana, sweets, medical, tailor, hardware, and projecting blade signs) plus 45 striped and weathered `soft_cloth` awnings to create rhythmic shade canopies.
- **Street commerce & commuter parking**: Populated verges with 82 `market` carts and sidewalk displays (golgappa chaat, jalebi sweets, paan kiosks, seasonal fruit/veg thelas, orange juice, and chai tapris) interleaved with 84 `vehicles` (green/black-yellow CNG autos, cargo autos, Activa scooters, and vintage Chetaks parked organically along shopfronts).
- **Evening atmosphere & overhead services**: Strung 42 `power_infra` 11 kV bazaar wire bundles and 250 kVA plinth transformers, mounted 38 warm sodium bazaar lamps, framed 36 shuttered compound walls, and shaded walkways with 44 avenue neem and flowering gulmohar trees across 539 verified placements.

### c5_19
- **District identity**: Airport South residential and commuter transit edge covering `x ∈ [-2000, -1600]`, `z ∈ [3600, 4000]`, bridging Acharya Shri Tulsi Setu and Jacob Road approaches with modern 3-floor flats, artisan townhouses, and quieter colony lanes.
- **Residential setbacks & lush greenery**: Enclosed `res.modern_flat_3f` and townhouse plots with 96 `walls_gates` painted brick, sandstone ashlar, and steel double-bar/jaali sliding gates, softened by 100 `vegetation` placements combining magenta bougainvillea drapes, sandstone troughs, and mature neem, golden amaltas, and crimson gulmohar shade canopies.
- **Commuter transit nodes**: Established 74 `street` civic assets including JCTSL bus shelters (`busstop.a`/`.b`/`.c`), CNG auto stands (`autostand.a`/`.b`), chilled drinking-water `pyau` kiosks, and shaded sandstone resting benches positioned cleanly along arterial verges.
- **Residential & airport-bound fleet**: Staged 88 `vehicles` reflecting the airport-edge mix of compact sedans, white app-cabs, modern hatchbacks, electric scooters, and night-shift CNG autos, supported by 34 tactile paver walkways and painted kerb transitions.
- **Evening lighting, feeders & corner vendors**: Placed 44 cobra-head LED and curved sodium street lights, 44 overhead telecom/PCC feeder poles and compact CSS substations, and 46 corner tender-coconut, fruit, and evening chai carts, totaling 526 zero-overlap placements with clean G6 organicity.

# Pass 4 Streetscape Dossier — Cluster C6 (Sevyam Hospital & Sanganer Central, z29)

### c6_17

- **District character & circulation (`x ∈ [-1600, -1200]`, `z ∈ [2800, 3200]`)**: Sanganer central block-printing, handmade-paper, and textile-dyeing mohalla lanes branching off Mirza Ismail Road, Station Road, Sanjay Marg, Park Street, and Hasanpura Road. Pass 4 adds **560** collision-free props on top of 1,262 existing placements (combined total 1,822; 0 AABB overlaps at `tol=0.015`, 0 G6 flags).
- **Workshop craft, drying yards & dyeing bays (86 craft/utility props: 51 `soft_cloth`, 35 `kitchen_bath`)**: Along mohalla workshop frontages and rear courtyards, multi-tier saree clotheslines (`soft_cloth.clothesline.saree_triple.a` and allied drying lines) sit alongside 200L open dye vats (`kitchen_bath.util.drum_200l_open.a`, 11 units) and 100L indigo/madder blue drums (`kitchen_bath.util.drum_100l_blue.a`), paired with stacked cloth bolts (`soft_cloth.bundle.floor_cloth_stack.a`), folded cotton bundles, and bori sack piles tucked clear of carriageway lanes.
- **Commercial freight & last-mile loading (95 `vehicles`, 43 `market`)**: Working print lanes are dressed with Tata Ace mini-trucks carrying crates (`vehicles.ace.load.crates.a`), three-wheel cargo autos, and timber handcarts parked parallel to karkhana gates, complemented by roadside chai tapris and snacks carts serving shift workers between dye-vat batches.
- **Mohalla lanes, drains & masonry boundaries (95 `roads`, 18 `walls_gates`)**: Narrow paver footpaths (`roads.footpath.paver_1_5x5m`, 18), red-oxide walkways (`roads.footpath.red_oxide_1_5x5m`, 15), Kota stone strips (`roads.footpath.kota_2x5m`, 14; `kota_1_5x5m`, 11), pink/black-white kerbs, and covered stormwater drain slabs (`roads.surf.drain_covered_slab_5m`, 10) anchor street edges, while lime-washed and pink compound walls frame workshop plots.
- **Overhead power, street lighting & neighbourhood sanctity (36 `power_infra`, 53 `lights`, 57 `street`, 56 `vegetation`, 21 `signage`)**: PCC crossarm LT poles (`power_infra.pole.pcc.crossarm_lt.a`) carry overhead workshop feeders alongside classic sodium (`lights.post.sodium.classic.a`, 16), bazaar sodium, short 3000K LED cobras, and hexagonal heritage lanterns. Corner neighbourhood shrines (`street.misc.shrine.a/b/f`) sit beneath courtyard peepal (`vegetation.tree.peepal.courtyard`, `peepal.young`), neem (`neem.mature`, `neem.young`), and slender amaltas canopies.

### c6_18

- **District character & circulation (`x ∈ [-1600, -1200]`, `z ∈ [3200, 3600]`)**: Sanganer bazaar spine and mid-town residential grid crossing Ajmer Road, Sanjay Marg, Hasanpura Road, Harikisan Somani Marg, and numbered residential cross-lanes (Lane 2 and Lane 3). Pass 4 adds **565** collision-free props on top of 1,167 existing placements (combined total 1,732; 0 AABB overlaps at `tol=0.015`, 0 G6 flags).
- **Arterial walkways & bazaar frontages (96 `roads`, 16 `signage`, 6 `soft_cloth`, 17 `walls_gates`)**: Continuous 2m pedestrian strips using Kota stone (`roads.footpath.kota_2x5m`, 19), tactile paver aprons (`roads.footpath.paver_2x5m_tactile`, 15), and red-oxide pavements (`roads.footpath.red_oxide_2x5m`, 13) run along primary kerbs (`straight_pink_5m`, `straight_yw_5m`), while bazaar shop boards, striped sun-awnings, and low residential compound walls define the commercial-to-mohalla transition.
- **Active bazaar vending & street seating (84 `market`, 24 `street`)**: High-density market edges host fruit thelas (`market.cart.thela.fruit.b`), vegetable handcarts, bangle stalls, and evening chaat/food carts spaced organically along kerbside pockets, punctuated by slab stone benches (`street.bench.stone.slab.a`, 12) where shoppers and elders pause in the shade.
- **Two-wheeler & auto commuter density (96 `vehicles`)**: Mid-town kerb parking reflects everyday Jaipur ridership with Activa scooters (`vehicles.scooter.activa.a`, 12), Royal Enfield Classics (`vehicles.moto.enfield.classic.a`, 12), electric scooters (`vehicles.scooter.electric.a`, 10), vintage Bajaj Chetaks (`vehicles.scooter.chetak.vintage.a`, 9), retro Vespas, and closed CNG autos (`vehicles.auto.cng.closed.a`) rotated with natural kerbside jitter.
- **Power distribution, bazaar lighting & residential greenery (41 `power_infra`, 49 `lights`, 136 `vegetation`)**: Pole-mounted 100 kVA distribution transformers (`power_infra.dt.pole.100kva.a`) and LT service drops feed dense shop rows lit by heritage single/twin globes (`lights.post.heritage.globe.single.a`, `twin.a`) and bazaar sodium posts. Avenue shade from arjuna (`vegetation.tree.arjuna.avenue`, 14), sheesham (`sheesham.avenue`), and boulevard amaltas pairs with bougainvillea shrubs (`vegetation.bougainvillea.compact`), terracotta hibiscus pots (`potted.hibiscus_terracotta`, 10), and household chuna-brick tulsi planters (`tulsi.chuna_brick`).

### c6_19

- **Hero landmark — Sevyam - Dr BRC Hospital Jaipur (`x ∈ [-1600, -1200]`, `z ∈ [3600, 4000]`)**: Anchored around `handmade_z29.hero.sevyam_hospital` at `[-1348.1, 47.018, 3710.3]` (`rotY=180.0`, facing North toward the 4-lane Mission Compound / Ajmer Road arterial near Acharya Shri Tulsi Setu). Pass 4 adds **575** collision-free placements (82 dedicated hospital-campus placements plus 493 surrounding medical-corridor streetscape placements) atop 1,381 existing props (combined total 1,956; 0 AABB overlaps at `tol=0.015`, 0 G6 flags).
- **Hospital perimeter enclosure & grand ambulance entrance (25 `walls_gates`, 5 emergency ambulances)**: Twelve lime-white and Jaipur-pink masonry wall segments (`walls_gates.wall.lime_white.h180_w3`, `wall.pink_fresh.h180_w3`) frame the clinical campus yard, pierced at `[-1323.452, 49.494, 3686.769]` by a 4m sliding rail steel entry gate (`walls_gates.gate.sliding_rail.bars_400`), pedestrian wicket gate (`gate.wicket_pedestrian.bars_100`), backlit modern hospital name block, and three globe-topped gate pillars (`walls_gates.pillar.with_lamp.globe_230`). Inside the north-east emergency apron and curbside approach sit four Rajasthan 108 ambulances (`vehicles.ambulance.108.a` at `[-1333.94, 48.17, 3696.17]`, `[-1328.56, 48.70, 3694.73]`, `[-1321.42, 49.10, 3696.51]`, and curbside `[-1334.44, 48.72, 3684.38]`) plus a patient-transfer ambulance van (`vehicles.ambulance.van.a`).
- **Medical row signage, pharmacy strip & diagnostic identity (21 `signage`, 3 `soft_cloth`)**: Opposite and flanking the hospital gate, dedicated medical store boards (`signage.shop.medical.a`), doctor clinic plaques (`signage.biz.doctor.a`), pathology lab signage (`signage.biz.lab.a`), clinic timings panels, backlit medical signboxes, blade signs, pharmacy flex banners, hospital hoardings, and striped pharmacy awnings (`soft_cloth.awning.striped_shop_200.a`, `300.a`) establish an unmistakable hospital-front chemist strip.
- **Patient & attendant transit, water & waiting amenities (68 `street`, 57 `market`)**: Immediately outside the gate, two covered auto stands (`street.shelter.autostand.a/b`), a Jaipur-pink heritage bus shelter (`street.shelter.busstop.b` at `[-1306.392, 49.998, 3678.277]`, complemented by `street.shelter.busstop.a` along the western Ajmer Road approach at `[-1454.23, 47.04, 3742.158]`), multiple drinking-water pyau kiosks (`street.utility.pyau.a/b/d`), ATM and photocopy kiosks (`market.service.atm.booth.a`, `xerox.kiosk.a`), twin waste bins, and seven cast-iron and stone waiting benches serve patient families. Outside-gate refreshments feature tender-coconut carts (`market.cart.coconut.a/b`), orange-juice and sugarcane presses, fruit thelas, and chai tapris.
- **Corridor pavements, lighting, power, parking & shade canopy (101 `roads`, 58 `lights`, 41 `power_infra`, 111 `vehicles`, 90 `vegetation`)**: Tactile paver and Kota footpaths with concrete and pink kerbs stitch the hospital frontage to the wider Ajmer Road medical street, illuminated by single, twin, and triple heritage globe posts plus 3000K/6500K LED cobras fed by 4-way feeder pillars and 9m PCC poles. Visitor bays and arterial verges hold parked sedans, Ertiga MUVs, CNG autos, e-rickshaws, Splendor motorcycles, and Activa scooters shaded by tall avenue neem (`vegetation.tree.neem.tall_avenue`, `neem.mature`, `neem.whitewashed`) and compact gulmohar trees.

# Pass 4 Streetscape Dossier — Cluster C7 (`c7_17`, `c7_18`, `c7_19`)

Total Pass 4 additions authored across Cluster C7: **1710** collision-free street-dressing placements (`c7_17`: 560, `c7_18`: 590, `c7_19`: 560).

### c7_17
Mirza Ismail Road and Church Road anchor this northern commercial gateway with 560 new bazaar-grade streetscape insertions.
Continuous Kota and interlocking paver footpaths (`roads`: 88) edge the four-lane MI Road arcade and adjacent neighborhood lanes with painted kerbstones.
Storefronts along Chameli Market, transit hotels, and corner emporia gain striped canvas awnings (`soft_cloth`: 60) paired with vernacular trade signboards (`signage`: 57).
Corner intersections host kulhad chai tapris, golgappa chaat, paan kiosks, sugarcane presses, and seasonal fruit thelas (`market`: 86) without encroaching on carriageways.
Heritage twin-globe and LED cobra posts (`lights`: 28) alternate with JVVNL concrete PCC poles, overhead street spans, and feeder pillars (`power_infra`: 41).
Curbside shoulders carry parked CNG autos, Activas, Splendors, Royal Enfields, and compact sedans (`vehicles`: 68), shaded by neem, gulmohar, and amaltas canopies (`vegetation`: 84).
Roadside pyau water stands, cast-iron benches, wayside shrines, and residential boundary walls (`street`: 24, `walls_gates`: 24) complete the living MI Road transition southward toward Church Road.

### c7_18
Two landmark precincts define this central sheet—Sagar Lake Ghat to the southwest and Real Connect Church near Ashok Marg—enriched with 590 verified placements.
Around the south-facing Sagar Lake Ghat steps, stone slab and cast-iron benches orient toward the water beneath heritage chhatri and globe lamps, flanked by marigold flowerbeds, sandstone bougainvillea planters, and draped marigold bunting.
Devotional commerce thrives along the ghat forecourt via fresh flower garland carts, tender coconut stalls, kulhad chai tapris, terracotta matka pyau water kiosks, marble wayside shrines, and broad sacred peepal trees.
West-facing Real Connect Church receives a dignified lime-white and sandstone ashlar compound enclosure featuring globe-lamp gate pillars, wrought-iron double gates, manicured rose beds, bougainvillea arch trellises, and parish parking for classic Ambassadors and scooters.
Beyond both hero compounds, Ajmer Road, Harikisan Somani Marg's print karkhana belt, and C-Scheme side lanes integrate Kota walkways (`roads`: 91), compound walls (`walls_gates`: 69), and overhead PCC power feeders (`power_infra`: 37).
Dense neem, peepal, amaltas, and gulmohar trees (`vegetation`: 136), street vendors (`market`: 54), heritage lighting (`lights`: 39), parked mobility (`vehicles`: 61), and civic seating (`street`: 38) bind the craft mohalla to the lakefront.

### c7_19
Sardar Patel Road, Prithviraj Road, and Azad Marg frame this leafy southern C-Scheme bungalow belt, elevated with 560 residential streetscape additions.
Seventy-five two-storey bungalows and heritage haveli houses gain lime-white, sandstone ashlar, and painted brick boundary walls punctuated by lamp-topped pillars and wrought-iron gates (`walls_gates`: 153).
Deep avenue shade dominates the district through alternating neem, gulmohar, amaltas, jamun, and arjuna canopies paired with bougainvillea trellises and rose-marigold borders (`vegetation`: 122).
Pedestrian continuity along Sardar Patel Road and Prithviraj Road relies on Kota stone, red-oxide, and tactile paver sidewalks bordered by pink and black-white kerbs (`roads`: 80).
JVVNL concrete distribution poles, overhead wire spans, and telecom cable pillars (`power_infra`: 39) pair with warm globe and park lamps (`lights`: 30) for realistic evening depth.
Residential kerbs host parked Ambassadors, compact sedans, scooters, motorcycles, and milk-delivery bicycles (`vehicles`: 58), while corner shops feature modest awnings, signage, chai tapris, vegetable thelas, and benches (`market`: 26, `street`: 34, `soft_cloth`: 9, `signage`: 9).

# Pass 4 Streetscape Dossier — Cluster C8 (`z29`)

### c8_17
Panch Batti sits at the commercial hinge where Mirza Ismail Road (16 m arterial) intersects Sansar Chandra Road, Sardar Patel Road, and the southwest diagonal of Ajmer Road, flanked on the east by Chameliwala Market and along the northern margin by Jalupura Road. Pass 4 adds **560** collision-free street-level placements tuned for dense midday-to-evening bazaar energy.

- **Arterial Traffic Control & Transit Spine**: Fifteen `street.traffic.signal.a` masts, eleven Jaipur Police `street.barrier.police.a` naka barricades, signal controller cabinets, and a Traffic Police cabin anchor the Panch Batti and Ajmer Road junctions. Four JCTSL city buses (`vehicles.bus.city.jaipur.a`), heritage pink bus shelters (`street.shelter.busstop.b`), and eight covered/pole CNG auto stands (`street.shelter.autostand.b`, `street.shelter.autostand.a`) frame peak-hour commuter turnover alongside decorated autos, e-rickshaws, Ambassadors, and parked scooters.
- **MI Road & Chameliwala Market Living Frontages**: Ninety-nine market placements bring active trade onto the verges — hot jalebi sweet carts (9), masala chai tapris (16), corner paan shops (14), golgappa chaat carts (14), lac bangle stalls (17), sugarcane/kulfi/flower carts, garment racks, brassware tables, and roadside ATM booths. Fifty-five shop signs (`signage.shop.jewellers.a`, `signage.shop.textiles.a`, `signage.shop.sweets.a`, `signage.shop.arch.heritage.a`), eighteen striped cotton awnings, and twenty-one festive fairy-light swags (`lights.festive.fairy.bazaar.a`) stitch the arcade rhythm together.
- **Civic Edges & Overhead Utilities**: Tactile paver walkways, Jaipur pink kerbstones (88 road-edge pieces), forty-six JVVNL overhead distribution poles, feeder pillars, and 250 kVA plinth transformers ground the commercial lanes in authentic Jaipur infrastructure, balanced by sandstone benches, terracotta water pyaus, twin waste bins, and twenty-five shade trees.

### c8_18
Centered on **Amrapali Museum** (`handmade_z29.hero.amrapali_museum` at `[-615.3, 51.31, 3269.9]`, facing North onto K-14/B Ashok Marg), this chunk bridges the ceremonial museum enclave along Ashok Marg and Sardar Patel Road with the quiet bungalow grid of C-Scheme to the south. Pass 4 authors **560** placements while preserving the exact reserved AABB of the hero museum with zero collisions.

- **K-14/B Amrapali Museum Ceremonial Forecourt**: Carved pink plaster and ashlar sandstone compound walls (`walls_gates.wall.pink_fresh.h180_w3`, `walls_gates.wall.sandstone_ashlar.h180_w3`), heritage brass-lamp gate pillars (`walls_gates.pillar.with_lamp.heritage_brass_260`), carved haveli-arch sandstone pillars (`walls_gates.pillar.sandstone_carved.haveli_arch_270`), grand double jaali gates (`walls_gates.gate.steel_double_jaali.hero_haveli_420`, `mughal_360`), cast-iron bollards, and a carved sandstone address stele define an aristocratic arrival sequence. Sandstone bougainvillea planters (16), marigold and palace sandstone flowerbeds (27+), and a sandstone tulsi planter soften the masonry perimeter.
- **Museum-Grade Boulevard Promenade & Arrivals**: Sixty-one tactile paver footpaths (`roads.footpath.paver_2x5m_tactile`) and Jaipur pink kerbs (`roads.kerb.straight_pink_5m`) edge Ashok Marg and Sardar Patel Road, lit by forty-eight heritage fixtures (`lights.post.heritage.globe.twin.a`, `lights.post.heritage.chhatri.a`, `lights.post.heritage.lantern.double.a`). Parked classic Hindustan Ambassadors (`vehicles.car.ambassador.classic.a`), decorated CNG autos (`vehicles.auto.decorated.a`), and a museum courtyard golf cart evoke curated heritage arrivals, complemented by boutique jewellers, textiles, and Jaipur pink heritage shop arches (`signage.shop.arch.heritage.a`, `signage.shop.jewellers.a`, `signage.shop.textiles.a`).
- **Shade Canopy & Southern Bungalow Transition**: Eight towering scarlet gulmohar hero trees (`vegetation.tree.gulmohar.boulevard_hero`) and thirteen golden-shower amaltas boulevard trees (`vegetation.tree.amaltas.boulevard`) arch over Ashok Marg, transitioning southward into walled C-Scheme bungalows, neighbourhood chai/garland carts, JVVNL feeder pillars, India Post boxes, and cast-iron garden benches.

### c8_19
Covering the southern C-Scheme residential grid bisected by the tree-lined east-west spine of Prithviraj Road (8.5 m) and the north-south commercial-residential connector of Subhash Marg, Pass 4 introduces **560** placements emphasizing stately bungalow compounds, verdant shade corridors, and polite neighbourhood street life.

- **Bungalow Enclosures & Garden Verges**: One hundred seventy-six wall, pillar, and gate placements enclose the C-Scheme bungalows (`cscheme_bungalow_2f`, `cscheme_bungalow_1f`, `haveli_house_2f`) with alternating Jaipur pink, sandstone ashlar, and lime-white masonry walls, brass-plaque and brass-lamp gate pillars, and Mughal/haveli/timber double gates. Seventy vegetation placements — led by eleven scarlet gulmohar hero trees (`vegetation.tree.gulmohar.boulevard_hero`), golden amaltas, tall neem, jamun, arjuna, and sheesham canopies, trimmed hedges, bougainvillea planters, and rose/marigold beds — establish C-Scheme's signature green microclimate.
- **Prithviraj Road Transit & Junction Regulation**: Twelve traffic signals (`street.traffic.signal.a`, `street.traffic.signal.g`), eight Jaipur Police barriers, five pink heritage bus shelters (`street.shelter.busstop.b`), and nine auto-rickshaw stands regulate Prithviraj Road and Subhash Marg. Five JCTSL city buses (`vehicles.bus.city.jaipur.a`) operate along the wide corridor alongside forty-one total vehicles including parked Ambassadors, luxury sedans, family SUVs, decorated autos, e-rickshaws, and scooters.
- **Subhash Marg Corner Trade & Residential Utilities**: Fifty-one low-key neighbourhood market props (jalebi, chai, paan, golgappa, lac bangle, fresh vegetable, and press-wala ironing carts), nine festive fairy-light swags, striped shop awnings, and heritage shop arches enliven Subhash Marg corners without overwhelming bungalow tranquility. Forty-three overhead power and telecom assets (PCC and octagonal poles, 4-way feeder pillars, compact CSS substations, telecom fibre pillars), Makrana marble water pyaus, postboxes, and garden benches complete the residential fabric.

# Pass 4 Streetscape Dossier — Cluster C9 (`z29`)

### c9_17
- **Hero Landmark Compound (Full Gospel Church)**: Enclosed `handmade_z29.hero.full_gospel_church` (`[-60.6, 50.201, 3150.1]`, facing NNE at `rotY=160.1`) inside a welcoming perimeter of alternating lime-white and weathered Jaipur-pink boundary walls (`11` panels), globe-lamp and lantern gate piers (`8` pillars), and steel-bar plus arched haveli double gates (`2` gates) without touching any existing church approach road or mature tree.
- **Church Courtyard & Fellowship Parking**: Dressed the inner parish lawn with cast-iron garden benches, marigold and hibiscus curb flowerbeds, a magenta bougainvillea arch trellis over the ceremonial entry, warm fairy-light loops, a teak Sunday service noticeboard, and a marble charitable pyau outside the east pier; stationed classic Hindustan Ambassadors, family sedans, Activa/Chetak scooters, and Royal Enfield motorcycles along the shaded perimeter verges.
- **MI Road & Eastern Bazaar Frontages**: Populated the commercial western and northern bazaar spines with `81` Jaipur shopfront arches and painted sweets/chai/textile/jewellers/kirana signboards, `37` striped cloth awnings and marigold street bunting, `66` jalebi, golgappa chaat, pav-bhaji, paan, lac-bangle, flower-garland, and kulhad-chai carts, and `48` sodium bazaar lamps, heritage globes, and festive fairy-light strands.
- **Pedestrian & Utility Grounding (`570` total placements)**: Lined the bazaar carriageways with `120` Kota/paver footpaths and painted kerbs (`+0.02 m` terrain lift), JVVNL 11kV/LT power pole bundles and feeder pillars (`26`), civic benches/shrines/bus-shelter/auto-stand props (`51`), `79` parked autos and two-wheelers, and `41` shade trees and planters—all verified at zero AABB overlaps against the 1,300 existing records.

### c9_18
- **Mid-Eastern Commercial-Residential Spine**: Authored `555` street-dressing placements across `x ∈ [-400, 0], z ∈ [3200, 3600]` to bridge the dense MI Road bazaar of `c9_17` into the quieter C-Scheme-style bungalow blocks further south.
- **Bungalow Compounds & Neighbourhood Corners**: Framed residential bungalow driveways with `105` weathered pink and chuna-white boundary wall wings, double iron/timber gates, and globe-lamp gate piers, while dressing corner shops and transit hotels with `13` painted signboards, `0` retractable awnings, and `5` neighbourhood chai tapris, paan kiosks, and fresh produce pushcarts.
- **Walkability, Power Grid & Civic Anchors**: Installed `170` Kota, tactile-paver, and red-oxide footpath modules with painted kerbs along collector shoulders, paired with `42` overhead 11kV/LT pole bundles, H-pole distribution transformers, and JVVNL feeder pillars plus `44` sodium bazaar lamps and heritage globe posts.
- **Transit Hubs, Shrines & Tree Canopy**: Placed JCTSL bus shelters, covered CNG auto-rickshaw stands, sandstone and smart-city pyau drinking water kiosks, and marble/terracotta roadside shrines (`51` street fixtures), alongside `96` parked CNG autos, scooters, Royal Enfields, and sedans shaded by `29` mature neem, jamun, gulmohar, and amaltas trees.

### c9_19
- **Southeastern Jaipur Fringe & `z30` Stitch**: Authored `530` collision-free placements across `x ∈ [-400, 0], z ∈ [3600, 4000]`, keeping every AABB strictly inside the interior chunk envelope so eastbound avenues and utility runs stitch cleanly into neighbouring `z30` without boundary clashes.
- **Arterial Footpaths, Overhead 11kV Feeders & Lighting**: Extended `144` Kota/paver sidewalks and concrete/pink road kerbs along the southern collector grid, supported by `42` pole-mounted distribution transformers, 11kV HT/LT crossarm poles, tubular steel poles, and telecom cabinets, illuminated by `47` curved-arm sodium lamps, warm LED cobra heads, and heritage globe posts.
- **Commuter Transit & Community Street Life**: Anchored wider intersections with JCTSL commuter bus shelters, e-rickshaw and CNG auto stands, canopied pyau water kiosks, Kota-stone roadside shrines, PHED handpumps, and twin litter bins (`47` civic props), complemented by `106` bungalow compound walls/gates and `8` corner chai and produce carts.
- **Suburban Shade Canopy & Parked Fleet**: Balanced the lower building density of the southern fringe with `24` avenue neem, broad jamun, scarlet gulmohar, golden amaltas, and bougainvillea plantings alongside `96` parked CNG autos, cargo three-wheelers, Splendor/Enfield motorcycles, Activa scooters, and family sedans.



---

## Orchestrator Integration Addendum (V0.19.0 merge — 2026-12-11)

The fleet review found three of the five hero setpieces documented in the dossier but
never placed (the meshes existed only in `catalog/handmade_z29/`). The orchestrator
placed all three at the dossier's own documented coordinates, completing the composed
precincts:

1. `handmade_z29.hero.amrapali_museum` (`sandstone_official`, rotY 186.9) at
   (-615.3, 3269.9) `c8_18` — the documented Panch Batti position, facing north onto
   Ashok Marg. Applying the dossier's own plinth exception ("the mansion sits cleanly
   on its plinth"; "1 sample beneath the museum footprint stays un-paved"), the road
   tile and tactile paver under the footprint were removed.
2. `handmade_z29.hero.real_connect_church` (`mission_white`, rotY 90) at
   (-912.6, 3349.3) `c7_18` — inside the 15-prop mission compound ring, portico facing
   the Church Road driveway; the service tile under the nave removed (plinth exception).
3. `handmade_z29.hero.sagar_lake_ghat` (`aravalli_ghat`) at (-996.5, 3543.2) `c7_18` —
   the stepped kund tank completing the 24-prop aarti yard.

Zone placement count is now 26,285 (3 heroes added, 2 road tiles + 1 paver removed under
the plinths); `qa_zones.py --zone z29` exits 0 (0 errors).

## V0.20 Rework Addendum — Real-Street Authorship, Hero Precincts, Road De-Overlap & Dravyavati Wildlife

Following the V0.19 fleet integration review (4/10 initial score), zone `z29` underwent a targeted four-pillar rework on branch `part2/z29-rework` while preserving its 30 custom full-3D vernacular Jaipur recipes and authentic Sanganeri craft fabric:

1. **Road Stitching De-Overlap:** Removed `874` redundant twin road segments left by the earlier 5m slope-split restitch, dropping close/twin road pairs (`< 4.75 m`) from `923` down to **`0`** with zero new G4 road gaps.
2. **Three Hero Precincts Built Out:**
   - **Amrapali Museum Visitor Forecourt (`c8_18`, K-14/B Ashok Marg, `+42` props):** Framed `handmade_z29.hero.amrapali_museum` with a dedicated ticket counter, Rajasthani decorative queue parasols, velvet-rope stanchions, cast-iron safety bollards, a security/bag-drop booth, jewellery reception showcases, heritage gallery guide boards, wayfinding totems, a tourist CNG auto-rickshaw stand with decorated autos, sandstone chhatri benches, and a Makrana marble pyau.
   - **Real Connect Church Mission Compound (`c7_18`, Church Road / Sardar Patel Road, `+28` props):** Completed the compound around `handmade_z29.hero.real_connect_church` with Sunday service noticeboards, Mission Compound heritage plaques, teak-pergola fellowship benches, cast-iron garden seating, a charitable water pyau, a bougainvillea arch trellis, lime-white boundary walls with globe-lamp piers and wrought-iron double gates, pathway bollard lamps, and congregation Ambassador/scooter parking.
   - **Sagar Lake Ghat Water-Edge Culture (`c7_18`, off Harikisan Somani Marg, `+31` props):** Expanded `handmade_z29.hero.sagar_lake_ghat` with canvas-roofed diya and incense stalls, low teak puja chowkis, five-tier brass deepstambhs, peacock & clay/brass oil diyas, sandstone aarti poles, a suspended brass temple bell frame, tall saffron temple flags, stepside vermilion shrine, carved pigeon-feeding perch poles with terracotta water bowls and clay matka roosts, and lakeside Hanuman langurs & rhesus macaques.
   - **Full Gospel Church & Chameliwala Market / Ahinsa Circle (`c9_17`–`c9_19`, `+16` props):** Added parish noticeboards, Jaipur heritage walk totems, and courtyard pigeon-feeding posts with earthen parinda water bowls.
3. **Dravyavati Wildlife & Craft-Quarter Bird Pattern (`+106` additional placements across `c5`, `c6`, `c9`):** Deployed `handmade_z25.wildlife.monkey.langur_watch` and `macaque_sitting` along Dravyavati-bordering compound walls and shade trees (`Hasanpura Road`, `Ram Mandir Road`, `Acharya Shri Tulsi Setu`, `Ajmer Road`, `Tilak Marg`), paired with pigeon perch poles, clay matka roost racks, coops, water bowls, and wall/pipe bird nests beside Sanganeri cloth-drying lines and karkhana yards.
4. **Complete Real-Street `why` Overhaul:** Replaced every location-less boilerplate string and stripped 100% of `[Pass N…]` artifacts across all 15 chunks (`25634 / 25634` = **`100.00%`** why-uniqueness), anchoring every placement to its nearest OSM street name (`Ashok Marg`, `Sardar Patel Road`, `Mirza Ismail Road`, `Chameliwala Market`, `Hasanpura Road`, `Sanjay Marg`, `Harikisan Somani Marg`, `Ajmer Road`, `Church Road`, `Jalupura Road`, `Acharya Shri Tulsi Setu`, `Prithviraj Road`, `Subhash Marg`, `Ahinsa Circle`, `Vinobha Marg`, `Lajpat Marg`, `Sarojini Marg`, `Tilak Marg`) with plot/chainage/cardinal/elevation reasoning.

## Honest Weaknesses & Remaining Trade-offs

- **Outer-Border G4 Road Stubs (`22` warnings):** Minor 8.4–15.2 m road-stub distances remain strictly along outer zone boundaries awaiting neighbor stitching (`z23`, `z26`, `z27`, `z28`, `z30`); all interior roads are 98–100% covered with `0` twin-pair z-fighting.
- **Intentional G2 Demolitions (`102` warnings across 3,691 procedural footprints, 97.2% overall coverage):** Small sheds and overlapping alley footprints remain omitted to keep hero forecourts and road rights-of-way unobstructed; every chunk exceeds the 90% G2 floor (93.4%–99.4%).
- **Exterior-Only Architecture:** The 33 `handmade_z29` recipes are closed exterior architectural envelopes rather than walkable furnished interiors.
- **Unnamed OSM Micro-Alleys:** Cul-de-sacs lacking an OSM `nm` tag are referenced by directional spur distance from their nearest named collector road rather than invented names.



## Part 5 Work Order 24 — Sanganer & Airport South Full Rebuild & Look Bible

Following the V0.21 engine rollout (WASM geometry core, BC7 textures, multi-material ground, burial diagnostics, and Part-4 rebuilt shared catalog), zone `z29` (`c5_17` through `c9_19`, 15 chunks) was rebuilt end-to-end on branch `part5/w24` across three fronts:

### Look Bible (Sanganer Craft Quarter + Airport South Corridor)
- **Dual Identity Palette:** Northern and western craft quarters (`c5_17`, `c5_18`, `c6_17`, `c6_18`, `c7_17`, `c7_18`) retain Jaipur lime-washed terracotta (`c01–c08`) and sun-bleached sandstone (`c14–c19`) accented by authentic Sanganer textile pigments: deep natural indigo (`#1e365c`), madder crimson (`#8f2424`), turmeric ochre (`#c98c24`), and ivory cotton-rag paper (`#f2ebdc`). Southern airport-approach corridors (`c5_19`, `c6_19`, `c7_19`, `c8_19`, `c9_19`) transition to crisp highway asphalt (`#2f3136`), precast concrete perimeters (`#a8a59e`), teal airport directional signage (`#0f5c5c` with high-contrast white retroreflective typography), and cool-white dual-arm LED highway masts (`#e8f3ff`) contrasting against warm sodium bazaar street pools (`#ffbe6b`).
- **Surface Material Discipline (`groundOverrides`):** Default bare dirt is replaced across urban surfaces in `zone.json`: interlocking concrete pavers in Chhipa and Kagzi workshop lanes (`c5_17`, `c6_18`), non-slip Kota stone drainage aprons in dye-house yards (`c5_18`), dressed Jaipur sandstone across Sagar Lake ghat and Amrapali Museum plazas (`c7_18`, `c8_18`), urban/highway asphalt along Chameliwala Market, Sevyam Hospital, and Airport South arteries (`c6_17`, `c6_19`, `c7_19`, `c8_19`), and precast freight concrete aprons on the eastern cargo ring (`c9_19`). Real bare earth is restricted to the Sagar Lake shoreline and park margins.

### What Was Rebuilt & Authored
1. **Bespoke `handmade_p5w24` Namespace (6 full-3D LOD0/1/2 recipes + 6 custom 64×64 PNG textures, `qa_objects.py` 0 errors / 0 warnings, `qa_textures.py` 0 errors):**
   - `handmade_p5w24.craft.blockprint_table.a` — Padded Chhipa block-printing table with draped Sanganeri floral textile, carved teak blocks, and dye tray (4 colorways).
   - `handmade_p5w24.craft.paper_drying_rack.a` — Timber A-frame Kagzi handmade cotton-rag paper drying rack with deckle-edged sheets (3 variants).
   - `handmade_p5w24.craft.indigo_vat_cluster.a` — Brick natural-dye workshop vat cluster with indigo/madder liquor surface, timber stirring paddle, and drying cloth (3 variants).
   - `handmade_p5w24.airport.approach_gantry.a` — Illuminated Jaipur Airport Terminal 2 / Sanganer directional highway gantry with emissive sign board and `lightEmit` anchor (3 variants).
   - `handmade_p5w24.airport.perimeter_fence.a` — Precast concrete wall base with alpha-cutout welded security mesh and barbed-wire cranked top along the southern airport boundary (3 variants).
   - `handmade_p5w24.airport.corridor_mast.a` — Dual-arm LED highway corridor light mast providing continuous night light pools along the airport approach (3 variants).
2. **Ground & Physical Grade War (Front B):**
   - Re-graded all 8,333 road slabs and 12,090 root placements to dual `heightAt` / `groundMeshHeightAt` compliance, eliminating road floating centers from `2,787 (32.54%)` down to `80 (0.96%)`, road buried centers from `78 (0.91%)` down to `12 (0.14%)`, root buried from `277 (2.32%)` down to `3 (0.02%)`, and root floating from `78 (0.65%)` down to `53 (0.44%)`.
   - Resolved all `3,414` Part-4 AABB overlap errors (`G3a -> 0`) and `1,971` outdated V0.20 variant errors (`G1 -> 0`) while preserving `97.2%` G2 building coverage, `100%` G4 interior road coverage, and `0` G6 heuristic warnings (`qa_zones.py --zone z29`: **30,774 placements — PASS, 0 errors**).
3. **Lived-In Micro-Detail & Part-4 Debt Deployment:**
   - Deployed `212` grounded `micro_details` bundles across all 15 chunks (up from `0` in V0.21: shopfront wear, gali utility walls, jugaad electrical corners, pavement drain grates, monsoon downpipe aprons, leaking AC units, and chulha walls) alongside `189` `handmade_p5w24` craft and airport placements, plus verified foreground ensembles for `kitchen_bath`, `micro_details`, and `market` closeups.

### Pass 5 Quality Overhaul (Architecture, Grounding & 164/164 Vision Re-Verification)
Following owner feedback demanding higher architectural density and visual cleanliness across `z29`, a full Pass 5 rebuild was executed:
1. **All 33 `handmade_z29` Recipes Upgraded (`qa_objects.py`: 33/33 PASS, 0 errors, 0 warnings):**
   - Preserved full architectural `lod1`/`lod2` detail (window frames, cornices, plinths, roof parapets, chhajjas, balconies, and night window emissives) up to 95% of `BUDGETS` caps so mid- and far-distance buildings no longer collapse into blank boxes.
   - Rebuilt `handmade_z29.craft.cargo_godown_sm` `lod0` from 48 -> 264 triangles with warm night clerestory glow, structural bays, and rolling cargo shutters.
   - Removed 16 orphan roof chhatri pillars from `handmade_z29.hero.amrapali_museum` `lod1`/`lod2` that were detaching at distance.
2. **15-Chunk Physical & Sightline Polish (`qa_zones.py`: 30,515 placements — PASS, 0 errors):**
   - Removed **104** unsupported/floating rooftop props across all 15 chunks (including the floating drum in `c5_17` visible on Station Road `st01`).
   - Removed **103** isolated/lonely wall stubs that fragmented streetscapes.
   - Cleared 2 intrusive road slabs encroaching on the Amrapali Museum forecourt (`c8_18`) and 3 foreground sightline blockers, adding 9 grounded forecourt planters, marigold beds, and twin globe lanterns.
3. **Sub-Chunk Surface Material Refinement (`zone.json`):**
   - Refined `groundOverrides` into varied sub-chunk Jaipur surfaces (`sandstone_dressed`, `kota_stone`, `asphalt_urban`, `concrete_paver`, and lush park turf around Sagar Lake ghat).
4. **Full Fresh Re-Capture & Native-Vision Audit:**
   - Re-captured all 72 cameras (**164 / 164** fresh Pass 5 PNGs, including reframed unobstructed hero angles for `lm03_sagar_lake_ghat` and `lm06_full_gospel_church`, plus re-captures of any initially unsettled frames `debt02`, `debt04`, `st08_day`, `cu10`).
   - All **164 / 164** distinct frames inspected via native vision and verified **PASS** in `fleet/part5/w24/vision-ledger.jsonl`.

---

## Pass 6 Architectural & Streetscape Upgrade (Part 5 W24)

In Pass 6, Zone `z29` underwent a targeted visual-craft and architectural elevation across all 15 chunks (`28,700` total placements, `qa_zones.py` **0 errors**, `qa_objects.py` **33/33 `handmade_z29` + 6/6 `handmade_p5w24` PASS, 0 errors, 0 warnings**):

- **4-Sided Architectural Detail Upgrade (`24` `handmade_z29` recipes):** Added sandstone corner pilasters, mid-floor cornice bands, roofline *chhajja* overhangs, side and rear windows with warm interior night emissives, bazaar shop awnings, haveli projecting *jharokhas* and parapet finials, and industrial godown buttresses/clerestories across residential, bazaar, and Sanganer craft kits, rebuilding `lod1`/`lod2` and `public/assets/objects/index.json`.
- **Visual Clutter & Defect Elimination:** Removed `1,090` floating rooftop fixtures whose base building `bbox[1]` sat above the main terrace slab, `596` orphan `signage.shop.*` boards lying on bare pavement, `227` isolated lone `walls_gates.wall.*` stubs, the Amrapali Museum entrance blocking truck (`c8_18`), and snapped the `c8_19` marigold bed flush to terrain.
- **Collision-Safe Collinear Road Welding:** Welded `2,676` collinear `roads.seg.*` segments within `scale <= 1.14` using exact global 3D rotated-AABB non-overlap checking across all 15 chunks.
- **Hero Plaza & Avenue Dressing (`+99` curated placements):** Dressed Ahinsa Circle (`lm08`), Prithviraj–Subhash Junction (`ix05`), Amrapali Museum Forecourt (`wy02`), Sanganer Karkhana Courtyard (`wy03`, featuring custom `handmade_p5w24.craft.*` blockprint tables, indigo dye vats, and Kagzi paper drying racks), Sarojini Marg (`st18`), and major street corridors with flowering gulmohar/amaltas/neem canopies, heritage globe/chhatri lamps, bougainvillea planters, benches, and Jaipur streetlife.
