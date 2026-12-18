# Zone Z18 Dossier — Science Park & Railway North Yards (V3 Rework)

**Zone ID:** `z18` · **Bounds:** `X: -4000..-2000 m`, `Z: 400..1600 m` (`15 × 400 m` locked chunks `c0_11`–`c4_13`, `2.0 km × 1.2 km`)  
**Total Placements:** `12,553` · **Distinct Catalog Refs:** `406` · **Procedural Building Coverage:** `3,732 / 3,732 (100.0%)` · **Road Coverage:** `100%` across all 15 chunks  
**Bespoke `handmade_z18` Recipes:** `28 / 28` deployed (`1,265` instances) · **`samples.*`:** `0` · **Ground-level `rooftop.*`:** `0` (`1,372` rooftop props elevated via `sits_on`)

---

## 1. Architectural Direction & V3 Palette Discipline

This V3 rework completely replaces the V0.19 baseline (which failed QA review at 3/10 due to 5,835× single-road repetition, ground-level rooftop shacks, 455 `samples.*` placeholders, and missing railway geometry). Every chunk now obeys the Jaipur-Wednesday GTA-6 theme bible (`fleet/reports/part1-w22-THEME.md`) across three calibrated visual palettes:

1. **Sunlit Shastri Nagar & Ambabari Residential/Civic Plaster:** Warm cream-white limewash (`#EFE3CF`), Jaipur ochre-terracotta (`#C86D4B`), dusty Jaipur sandstone rose (`#CC8B72`), and mint-sage colonial accents (`#8FAF9B`), accented with wrought-iron balcony railings, concrete chajjas, dark recessed window glazing with warm night emissives, and Kota stone plinths.
2. **North Western Railway (NWR) Industrial Freight & Traction Yard:** Crushed basalt ballast, pre-stressed concrete sleepers, weathered steel I-section broad-gauge rails (`1,676 mm`), Indian Railways maroon-cream-and-yellow WDM-3A Alco diesel locomotives, oxide-brown BOXN freight boxcars, corrugated GI goods sheds, sawtooth-roof diesel loco maintenance bays, 25 kV AC lattice OHE portal masts, and 4-aspect colour-light signals with glowing green/amber/red optics.
3. **Dravyavati Riparian Wetland & Civic Science Campus:** Heritage 1925 red-brick Amanishah Pumphouse masonry, whitewashed geodesic Taramandal planetarium dome on a red-sandstone drum, timber wetland boardwalks, and dense arjuna, peepal, neem, amaltas, gulmohar, bamboo, and river-reed canopies.

---

## 2. Bespoke `handmade_z18` Asset Family (28/28 Deployed)

| Category | Recipe Ref | Instances | Architectural Role |
|---|---|---:|---|
| Landmark — Science Park | `handmade_z18.science.planetarium_dome.a` | 1 | Taramandal geodesic dome on sandstone rotunda drum (`c4_11`, `-2030.2, 729.2`) |
| Landmark — Science Park | `handmade_z18.science.gallery_wing.a` | 2 | West Exhibition & NE Optics sandstone colonnade gallery wings (`c4_11`) |
| Landmark — Science Park | `handmade_z18.science.outdoor_exhibit.a` | 5 | Interactive acoustic, sundial, pendulum & optics science lawn exhibits (`c4_11`) |
| Landmark — Bird Park | `handmade_z18.birdpark.pumphouse_cafe.a` | 1 | 1925 red-brick Amanishah Pumphouse Eco-Café & Waterworks Museum (`c2_13`, `-3030.8, 1507.3`) |
| Landmark — Bird Park | `handmade_z18.birdpark.watchtower_hide.a` | 2 | West & East elevated sandstone-and-timber birdwatching hides (`c2_13`) |
| Landmark — Bird Park | `handmade_z18.birdpark.wetland_boardwalk.a` | 8 | 80 m continuous timber wetland boardwalk across riparian reedbed (`c2_13`) |
| Landmark — School | `handmade_z18.civic.elwood_school_block.a` | 2 | Elwood International School L-shaped two-storey colonnaded academic blocks (`c2_13`, `-2914.6, 1353.9`) |
| Rail — Trackwork | `handmade_z18.rail.track_ballast_10m.a` | 181 | Broad-gauge ballasted track module variant A (clean sleepers) |
| Rail — Trackwork | `handmade_z18.rail.track_ballast_10m.b` | 170 | Broad-gauge ballasted track module variant B (oil-stained freight sleepers) |
| Rail — Rolling Stock | `handmade_z18.rail.diesel_loco_wdm.a` | 6 | WDM-3A Alco mainline & shunting diesel locomotives sitting on rails (`sits_on`) |
| Rail — Rolling Stock | `handmade_z18.rail.boxcar_wagon.a` | 28 | BOXN / BCN freight boxcar wagons staged in rakes along goods & shunting loops |
| Rail — Architecture | `handmade_z18.rail.goods_shed_nwr.a` | 3 | Corrugated-steel NWR Goods Sheds No. 1–3 with cantilevered canopies |
| Rail — Architecture | `handmade_z18.rail.loco_shed_bay.a` | 2 | Sawtooth-clerestory Jaipur Diesel Loco Maintenance Sheds (Bays 1–2) |
| Rail — Architecture | `handmade_z18.rail.loading_dock_bay.a` | 6 | Raised RCC freight transshipment docks with timber bumpers |
| Rail — Architecture | `handmade_z18.rail.point_lever_cabin.a` | 4 | Two-storey brick-and-cream interlocking point-lever signal cabins A–D |
| Rail — Electrification | `handmade_z18.rail.ohe_portal_mast.a` | 12 | 25 kV AC steel lattice overhead traction portal masts |
| Rail — Signalling | `handmade_z18.rail.signal_colourlight.a` | 12 | 4-aspect LED colour-light railway starter & shunting signals |
| Rail — Sidings | `handmade_z18.rail.buffer_stop.a` | 8 | Riveted red-and-white steel siding buffer stops |
| Residential | `handmade_z18.res.jaipur_house_1f.a` | 93 | Single-storey Jaipur courtyard plaster home with compound parapet |
| Residential | `handmade_z18.res.shastri_house_2f.a` | 53 | Two-storey Shastri Nagar duplex with recessed balcony & roof mumty |
| Residential | `handmade_z18.res.ambabari_villa_2f.a` | 40 | Ambabari corner villa with sandstone-trimmed porch & projecting chajjas |
| Residential | `handmade_z18.res.colony_apt_3f.a` | 56 | Three-storey colony walk-up apartment block with warm night windows |
| Residential | `handmade_z18.res.colony_apt_4f.a` | 57 | Four-storey mid-rise apartment block for dense RPA Road / Shastri Nagar plots |
| Commercial | `handmade_z18.comm.corner_dhaba_1f.a` | 212 | Single-storey corner shop & dhaba bay with rolled shutter and awning |
| Commercial | `handmade_z18.comm.shop_house_2f.a` | 126 | Ground-floor bazaar retail shophouse with upper family residence |
| Commercial | `handmade_z18.comm.market_plaza_3f.a` | 79 | Three-storey Sikar Road / Ambabari commercial plaza with glazed frontage |
| Industrial | `handmade_z18.ind.riico_workshop_1f.a` | 74 | Jhotwara RIICO fabrication workshop with clerestory GI roof |
| Industrial | `handmade_z18.ind.warehouse_shed_2f.a` | 22 | Double-height industrial godown & logistics warehouse shed |

Compact residential and bazaar plots (`2.2–7.8 m`) are matched 1:1 with footprint-calibrated full-volume Jaipur buildings from `handmade_z16`, `handmade_z29`, `handmade_z13`, `handmade_z10`, and `handmade_z30` so every single placement stays strictly inside `[0.85, 1.15]` scale with zero distortion.

---

## 3. Per-Chunk Architectural Breakdown

### `c0_11` — Jhotwara RIICO West (959 placements · 353/353 buildings · 566/566 roads)
Western industrial perimeter bordering Vishwakarma-Jhotwara Estate. Dominated by single-storey RIICO fabrication workshops, double-height warehouse sheds, godown yards, and compact artisan karkhanas lining wide service roads. Heavy commercial trucks, steel flatbeds, water tankers, and JVVNL pole-mounted transformers anchor the freight edges.

### `c0_12` — Ambabari Circle (421 placements · 157/157 buildings · 225/225 roads)
Commercial node at the Ambabari Circle and Sikar Link junction. Framed by three-storey market plazas, ground-floor shuttered shophouses, medical/hardware flex signboards, and arterial twin-arm cobra LED streetlights. Auto-rickshaws, city buses, chai tapris, and bus shelters animate the circle approaches.

### `c0_13` — Sikar Road & Jhotwara Flyover West (810 placements · 208/208 buildings · 601/601 roads)
High-volume NH-52 Sikar Road retail frontage transitioning toward the Jhotwara Flyover west ramp. Four-lane median asphalt decks carry Jaipur city buses, tempos, and e-rickshaws flanked by two- and three-storey commercial blocks, illuminated LED shop fascias, and educational hoardings.

### `c1_11` — Jhotwara RIICO Estate (971 placements · 379/379 buildings · 526/526 roads)
Dense industrial estate core combining RIICO steel workshops, timber godowns, and worker service lanes. Corrugated GI rooflines alternate with concrete-parapet small plots topped with Sintex water tanks, while parked goods carriers, hydraulic cranes, and feeder pillars define the working streetscape.

### `c1_12` — Ambabari East & RIICO South (872 placements · 328/328 buildings · 476/476 roads)
Transitional belt where Jhotwara's southern industrial edge meets Ambabari's family villas and corner kirana shops. Mixes warm ochre residential duplexes with small hardware workshops, roadside fruit thelas, parked scooters, and neem-shaded neighborhood lanes.

### `c1_13` — Jhotwara Flyover & Dravyavati West (524 placements · 94/94 buildings · 447/447 roads)
Western embankment of the Amanishah / Dravyavati nallah and Jhotwara Road flyover approach. Features mixed residential-commercial plots, bridge-edge collector roads, roadside dhabas, and transitional greenery leading eastward into the Bird Park sanctuary.

### `c2_11` — NWR Jaipur North Yards West (975 placements · 286/286 buildings · 456/456 roads)
Western throat of the North Western Railway Jaipur North Yards. Four parallel broad-gauge ballasted tracks (`z = 560..576.5`) enter from the west past Signal Cabin A, carrying WDM-3A diesel locomotives, BOXN freight rakes, Goods Shed No. 1, Diesel Loco Shed Bay 1, raised RCC loading docks, 25 kV OHE portal masts, 4-aspect colour-light signals, and high-mast yard floodlights.

### `c2_12` — Railway Colony North & Shunting Yard (1,176 placements · 396/396 buildings · 635/635 roads)
Highest-density mixed rail-and-colony chunk in Z18. Three parallel South Shunting & Coaching Siding tracks (`z = 896..907`) run past Signal Cabin D and transshipment docks, bordered by sunlit Railway Colony quarters, 2–3 storey residential flats, RPA Road collector traffic, and evening sodium street lighting.

### `c2_13` — Dravyavati Bird Park & Elwood Campus (1,042 placements · 294/294 buildings · 708/708 roads)
Twin civic centerpiece of southern Z18. At `(-3030.8, 1507.3)`, the 1925 red-brick Amanishah Pumphouse Eco-Café overlooks an 80 m timber wetland boardwalk, two elevated birdwatching hides, stepped sandstone ghat, garden chhatri, and 32 arjuna/peepal/palm/bamboo/reed clusters. At `(-2914.6, 1353.9)`, Elwood International School's L-shaped two-storey academic blocks enclose a flagpole quadrangle fronted by yellow school buses and school-zone signage.

### `c3_11` — NWR Jaipur North Yards East (688 placements · 119/119 buildings · 427/427 roads)
Eastern continuation of the four-track NWR North Mainline and freight yard. Houses Goods Sheds No. 2 & 3, Diesel Loco Maintenance Shed Bay 2, Signal Cabins B & C, four raised freight loading docks, staged BOXN rakes, steel buffer stops, and a freight truck apron along the yard's southern service road.

### `c3_12` — Subhash Nagar & Kanti Nagar (838 placements · 257/257 buildings · 500/500 roads)
Eastern tail of the South Shunting Yard seamlessly giving way to Subhash Nagar and Kanti Nagar residential sectors. Two- and three-storey plaster homes, narrow mohalla townhouses, terrace Sintex tanks, solar water heaters, parked Activa scooters, and neighborhood vegetable carts populate the RPA Road cross-lanes.

### `c3_13` — Indra Colony & Meera Marg Central (791 placements · 281/281 buildings · 512/512 roads)
Established residential mohalla grid along Meera Marg. Tightly fitted Jaipur courtyard houses, balcony duplexes, and three-storey apartments stand at 1:1 plot footprints with rooftop DTH dishes, overhead coolers, peepal and jamun shade trees, and corner shrines.

### `c4_11` — Regional Science Centre & Science Park (940 placements · 219/219 buildings · 701/701 roads)
Eastern flagship landmark chunk along Balaji Marg and Vidyadhar Nagar Road. Centered at `(-2030.2, 729.2)`, the geodesic Taramandal planetarium dome rises beside two colonnaded sandstone exhibition gallery wings, a lotus courtyard fountain, 8-pillar entrance portico, baradari pavilion, five outdoor physics exhibits, visiting school excursion buses, heritage globe lamps, and a flowering amaltas/gulmohar perimeter ring.

### `c4_12` — Shastri Nagar Central (667 placements · 157/157 buildings · 485/485 roads)
Core planned residential sector of Shastri Nagar along RPA Road. Sunlit cream and rose-ochre villas, four-storey colony apartments, and corner market shophouses line tree-shaded collector streets with twin-bin civic furniture, bus shelters, and warm evening window glow.

### `c4_13` — Shastri Nagar South & Bani Park Edge (879 placements · 204/204 buildings · 733/733 roads)
Southern residential gateway toward Bani Park along Vasudev Marg and Madho Singh Road. Combines spacious two-storey Ambabari/Shastri villas and colony walk-ups with neighborhood dairy/medical signage, parked sedans and Royal Enfield motorcycles, and dense avenue foliage.


---

## Part 5 W13 Rebuild & Look Bible (V0.21 -> Part 5)

### Territory Look Bible
Zone `z18` (Science Park & Railway North Yards) blends four distinct Jaipur urban fabrics that previously collapsed into uniform bare dirt and disconnected props. The Part 5 rebuild establishes a cohesive material and lighting identity anchored in the Jaipur palette bible (`c01`–`c40`):

1. **NWR Jaipur North Yards (`c0_11`, `c1_11`, `c2_11`, `c3_11`, `c1_12`, `c2_12`)**: Crushed grey-granite broad-gauge ballast (`handmade_p5w13.rail.ballast_pad_10m` and upgraded `handmade_z18.rail.track_ballast_10m`), weathered whitewashed/precast 12 m railway boundary walls (`handmade_p5w13.rail.yard_wall_12m`), galvanized 18 m lattice floodlight towers (`handmade_p5w13.rail.floodlight_tower`) casting high-mast warm-white pools across active freight tracks and locomotive bays, and seated corrugated-steel truss roofs on Goods Sheds and Diesel Loco Sheds.
2. **Regional Science Centre & Science Park (`c4_11`)**: Dressed Dholpur/Jodhpur sandstone perimeter framing (`handmade_p5w13.science.gate_arch`, `handmade_p5w13.wall.compound_stone_8m`), polished blue-grey Kota stone courtyard plazas (`handmade_p5w13.civic.kota_plaza_10x10`) under the Taramandal planetarium dome and outdoor physics exhibits, and warm globe-lamp pools along Balaji Marg and RPA Road.
3. **Dravyavati Bird Park & Elwood International School (`c2_13`, `c1_13`, `c0_13`)**: Vegetated wetland embankments with sandstone retaining edges, cleared residential intruders around the 1925 red-brick Amanishah Pumphouse Eco-Café (roof seated, paver terrace added), and an enclosed Kota-stone academic quadrangle at Elwood International School with dressed stone compound walls and seated L-block roofs.
4. **Sikar Road, Shastri Nagar & Indra Colony (`c3_12`, `c3_13`, `c4_12`, `c4_13`, `c0_12`)**: Settled asphalt arterials and collector roads (`Bmid` cut from 1.57% to 0.24%, `Fmid` cut from 3.13% to 0.33%), interlocking concrete paver aprons (`handmade_p5w13.street.paver_apron_10x4`), overhead green highway gantries (`handmade_p5w13.street.sikar_sign_gantry`), and sandstone retaining walls along the `c4_13` southern slope.

### Custom `handmade_p5w13` Catalog & `handmade_z18` Fixes
- **8 new `handmade_p5w13` recipes (8/8 QA PASS, 0 errors, 0 warnings):**
  - `handmade_p5w13.rail.floodlight_tower.a` — 18 m lattice high-mast tower on concrete plinth with top luminaire cluster and night light-emit anchor.
  - `handmade_p5w13.rail.yard_wall_12m.a` — 12 m NWR precast/masonry perimeter wall with pilasters and coping cap.
  - `handmade_p5w13.rail.ballast_pad_10m.a` — 10 m wide crushed-granite yard ballast pad replacing bare dirt under sidings and loading aprons.
  - `handmade_p5w13.science.gate_arch.a` — Sandstone entrance arch framing the Regional Science Centre approach.
  - `handmade_p5w13.civic.kota_plaza_10x10.a` — 10x10 m dressed Kota stone courtyard slab for Science Park and Elwood quadrangle.
  - `handmade_p5w13.street.paver_apron_10x4.a` — 10x4 m interlocking concrete paver shoulder/apron for Sikar Rd shophouses and Eco-Café terrace.
  - `handmade_p5w13.street.sikar_sign_gantry.a` — Overhead green NH-52 / Sikar Road directional gantry spanning the arterial deck.
  - `handmade_p5w13.wall.compound_stone_8m.a` — 8 m dressed Jaipur sandstone compound and slope retaining wall.
- **Repaired `handmade_z18` hero recipes (28/28 QA PASS, 0 errors, 0 warnings):**
  - Seated detached/floating roofs in `handmade_z18.rail.goods_shed_nwr.a`, `handmade_z18.birdpark.pumphouse_cafe.a`, and `handmade_z18.civic.elwood_school_block.a`.
  - Upgraded `handmade_z18.rail.track_ballast_10m.{a,b}` from bare brown dirt to crushed granite gravel.

### Ground War & Placement Integrity Summary
- **Surface Material Overrides (`zone.json`):** Populated `groundOverrides` across all 15 chunks (`asphalt`, `ballast`, `kota`, `paver`, `wetland_grass`, `sandstone`) so dirt-as-default is eliminated across active rail yards, plazas, roads, and residential blocks.
- **Road & Building Grounding:** Settled buried and floating road slabs and root structures across all 15 chunks (`roads`: `5,089`, `Bmid`: `81 -> 12` [0.24%], `Fmid`: `162 -> 17` [0.33%], `Ball`: `8 -> 2`, `rootB`: `13 -> 0` [0.00%], `rootF`: `3 -> 2` [0.31%]). Live F4 overlay on `c4_13` slope/float corridors confirmed `Buried 0 | Float 0`.
- **QA & De-intrusion:** Removed 16 intruding houses colliding with Goods Shed, Loco Shed, Eco-Café, Science Park, and Elwood School; bridged 58 rail track gaps across 81 track lines; fixed 507 G1 variants and 1,028 G3a AABB overlaps; added 10 atomic Part-4 verification debt ensembles (`market`, `micro_details`, `kitchen_bath`). Final `qa_zones.py --zone z18`: **11,219 placements — PASS (0 errors)**.

### Part-5 Per-Chunk Rebuild Deltas (11,219 total placements)
- **`c0_11` (818 placements):** Bridged west rail throat gaps, added 2 high-mast yard floodlight towers, and settled western RIICO service lanes.
- **`c0_12` (338 placements):** Re-grounded southwest rail siding service roads and resolved G3a residential/industrial footprint overlaps.
- **`c0_13` (711 placements):** Applied wetland embankment `groundOverrides`, settled western Dravyavati collector roads, and cleared overlap defects.
- **`c1_11` (824 placements):** Sealed mid-west broad-gauge track gaps, placed 2 floodlight towers along RIICO loading sheds, and aligned perimeter boundaries.
- **`c1_12` (735 placements):** Curated `z_vibes/c1_12.json`, re-leveled west shunting yard service lanes, and resolved colony-edge AABB collisions.
- **`c1_13` (476 placements):** Curated `z_vibes/c1_13.json`, placed roadside dhaba `kitchen_bath` verification ensemble, and settled Jhotwara flyover approach slabs.
- **`c2_11` (970 placements):** Major rail yard overhaul — cleared Goods/Loco Shed intruders, seated shed roofs, laid crushed-granite ballast pads, continuous 12 m yard walls, 126 `handmade_p5w13` additions, and yard canteen `kitchen_bath` + Goods Shed `micro_details` ensembles.
- **`c2_12` (994 placements):** Closed South Shunting track gaps, added 3 `handmade_p5w13` yard perimeter/light anchors, and settled Railway Colony streets.
- **`c2_13` (943 placements):** Cleared Bird Park Eco-Café intruders, seated Eco-Café & Elwood School roofs, laid 35 `handmade_p5w13` Kota courtyard slabs, paver terraces, and compound/retaining walls, plus Elwood `market`/`micro_details` and Eco-Café `kitchen_bath` ensembles.
- **`c3_11` (741 placements):** Completed eastern NWR yard rebuild with 105 `handmade_p5w13` ballast pads, 12 m perimeter walls, and floodlight towers illuminating Goods Sheds 2 & 3 and Loco Shed Bay 2.
- **`c3_12` (748 placements):** Upgraded Sikar Road arterial with 14 `handmade_p5w13` paver aprons and 2 overhead directional sign gantries, plus Sikar Rd `market` ensemble.
- **`c3_13` (669 placements):** Resolved Indra Colony and Meera Marg AABB overlaps, fixed variant codes, and settled collector street slabs.
- **`c4_11` (868 placements):** Rebuilt Science Park campus with 31 `handmade_p5w13` assets (sandstone gate arch, Kota plazas, perimeter compound walls), cleared stray poles/intruders, and added Science Park `market`, `micro_details`, and Ambabari `market` ensembles.
- **`c4_12` (592 placements):** Re-grounded Meera Marg and Shastri Nagar collector intersections and eliminated G1/G3a placement errors.
- **`c4_13` (792 placements):** Eliminated all buried/floating slope road slabs (`F4: Buried 0 | Float 0`) with 5 `handmade_p5w13` sandstone retaining walls and settled stepped road decks toward Bani Park.
