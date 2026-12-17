# Zone Z16 Dossier — Bani Park & Subhash Chowk (Phase 2: Full-3D Architectural Rebuild)

Zone ID: `z16` | Chunks: 15 (`c12_9` through `c16_11`, world X `[800, 2800]`, Z `[-400, 800]`)
Phase 2 Upgrade: All 15 chunks rebuilt from scratch with 20 bespoke full-3D multi-storey `handmade_z16.*` Jaipur architectural recipes (zero flat-wall building replacements), layered Bani Park bungalow compounds (walls, grill/jaali gates, nameplate pillars, lush vs. parched gardens, servant quarters), hero landmarks (Subhash Chowk Circle central island & Pondrik Park 12-column sandstone baradari), Collectorate & Married Lines civic wings, Vashisht & Royal Oxford school halls, Dariba Pan havelis, Moti Katla & Dayanand Marg bazaar shop-houses, and Jamwa Ramgarh Road foothill workshops.



## Cluster A — Western Bani Park Bungalows & Pondrik Park (`c12_9`, `c12_10`, `c12_11`)

# Cluster A Phase 2 Architectural Dossier — Zone Z16 (Western Bani Park & Pondrik Park)

Phase 2 replaces every Phase 1 flat-wall facade proxy across Cluster A (`c12_9`, `c12_10`, `c12_11`) with genuine full-3D multi-storey `handmade_z16.*` architecture matched to each parcel's real footprint, dominant street orientation, and floor count, while introducing layered bungalow compound craft and the dedicated Pondrik Park sandstone baradari hero landmark. Across all three chunks, zero `walls_gates.wall.*` panels are used as building replacements (`0` flat-wall `src: "b<i>"` entries), every non-road AABB sits inset at least `0.55 m` inside its chunk boundary, and `validate_chunk.py` passes with `0` errors and `0` G6 warnings.

### c12_9

North Bani Park (`X:[800, 1200], Z:[-400, 0]`, `1,505` placements) transitions from the Shastri Nagar collector grid on the north (`z = -400`) and Gaitor on the west (`x = 800`) into a dense 1950s–1980s Jaipur residential fabric of bungalows, PWD government colony blocks, and three-to-four-storey urban townhouses.

- **Full-3D Architecture (`555/565` parcels, `98.2%` G2 coverage):** Every covered `b<i>` plot receives a complete 3D `handmade_z16.*` building oriented to its longest polygon edge. Broad northern estate lots hold `67` `bungalow.civil_lines_2f.a`, `41` curved `bungalow.artdeco_curved.a`, `30` deep-veranda `bungalow.colonial_veranda.a`, and `26` `bungalow.rajput_colonial.a` heritage kothis, alongside `34` `civic.married_lines.a` duplexes clustered along the northwest colony strip (`z < -180`) and `12` rear `bungalow.servant_quarter.a` annexes. Tighter infill streets step cleanly into `201` `residential.townhouse_3f.a`, `61` `residential.townhouse_4f.a`, `28` `residential.compact_house_2f.a`, `29` `residential.gali_house_2f.a`, `20` corner `bazaar.narrow_shop_2f.a`, and `6` `bazaar.kiosk_shop_1f.a` sliver kiosks. Ten sliver edge plots (`b21, b186, b237, b260, b322, b338, b414, b436, b472, b556`) are intentionally left unbuilt because their footprints straddle the `0.55 m` chunk border inset or narrow road curves where even a `0.85`-scale gali house would clip an active carriageway.
- **Bungalow Compound Craft & Street Life:** Spacious villa setbacks are dressed with `126` lime-white and buff sandstone compound boundary walls (`src: "new"`), `84` steel jaali, double-bar, sliding-rail, and collapsible grill gates, and `67` house-number nameplate pillars (`brass_plaque_230`, `granite_plaque_220`, `sandstone_plaque_240`, `mailbox_pillar_220`, `intercom_pillar_230`). Front yards intentionally contrast `55` lush bougainvillea, marigold, rose, and hibiscus plantings against `24` sun-parched dry-grass and dusty-scrub plots, joined by `23` parked Hindustan Ambassadors, vintage Bajaj Chetaks, and Honda Activas, `67` cobra LED, sodium, and heritage globe streetlights, and `32` avenue neem, amaltas, gulmohar, and date palm trees.
- **Road Preservation (`472` placements, `99.4%` G4 coverage across `661/665` samples):** All Phase 1 collector and residential lane segments are preserved verbatim, maintaining flush border stitching within `2.0 m` of `z = -400` (`z12`), `x = 800` (`z15`), `z = 0` (`c12_10`), and `x = 1200` (`c13_9`).

### c12_10

Central Bani Park (`X:[800, 1200], Z:[0, 400]`, `1,114` placements) opens into the classic leafy garden-villa quarter where plot sizes widen, street canopies double, and low-rise colonial and Art Deco residences dominate the quiet cross-lanes descending toward Pondrik Park.

- **Full-3D Architecture (`287/289` parcels, `99.3%` G2 coverage):** Almost half of the entire chunk consists of standalone bungalows and colony villas: `35` `bungalow.civil_lines_2f.a`, `30` `bungalow.colonial_veranda.a`, `30` `bungalow.artdeco_curved.a`, `19` grand `bungalow.rajput_colonial.a` kothis, `16` `civic.married_lines.a` government duplexes near the eastern collector axis (`x > 1080`), and `4` rear `bungalow.servant_quarter.a` outhouses. Medium residential blocks and neighborhood corners are articulated by `91` `residential.townhouse_3f.a`, `25` `residential.townhouse_4f.a`, `17` `bazaar.narrow_shop_2f.a`, `10` `residential.compact_house_2f.a`, `9` `residential.gali_house_2f.a`, and `1` `bazaar.kiosk_shop_1f.a`. Only two edge-clipped parcels (`b106, b207`) are omitted to preserve zero-overlap border clearance.
- **Garden Compounds, Nameplates & Curbside Vehicles:** Deep villa setbacks accommodate `108` compound wall bays (`lime_white` and `sandstone_ashlar`), `70` ornamental jaali and sliding gates, and `61` flanking house-number pillars. Lush bougainvillea, rose, marigold, and chandni gardens (`37` plantings) outnumber parched dry-scrub setbacks (`12` plantings) by three to one, reflecting Bani Park's maintained villa lawns. Eighteen parked Ambassadors (classic, vintage, and white government sedans), Chetaks, and Activas line the shaded drives alongside `63` residential streetlamps and `71` mature neem, gulmohar, amaltas, peepal, and arjuna trees.
- **Road Preservation (`387` placements, `100.0%` G4 coverage across `555/555` samples):** Every west-border lane meeting Gaitor (`x = 800`) and southbound avenue feeding into Pondrik Park (`z = 400`) remains stitched cleanly with zero road-building interference.

### c12_11

Kanwar Nagar, Brahmpuri, and the **Pondrik Park** green belt (`X:[800, 1200], Z:[400, 800]`, `827` placements) anchor Cluster A's southern transition from colonial Bani Park villas into the denser pink-washed mohallas bordering City Palace (`z = 800`) and Chandpole (`x = 800`).

- **Hero Landmark — Pondrik Park (`40` bespoke hero placements centered at `[824.6, 43.82, 416.8]`):** Nestled directly inside the natural northwest lawn clearing framed by `rd8` (west), `rd5` (east), `rd6` (south), and `rd7` (north) adjacent to the `(817.4, 407.3)` landmark sightline, `handmade_z16.landmark.pondrik_baradari.a` (`pondrik_sandstone`) serves as the twelve-column sandstone focal pavilion. Six walkable Kota-stone footpath segments (`kota_2x5m`, `kota_1_5x5m`, `kota_2x2m`) loop around the baradari and connect to the southern `walls_gates.gate.steel_double_jaali.hero_haveli_420` (`heritage_green`) main entrance flanked by carved `sandstone_plaque_240` pillars. Eleven perimeter heritage railings (`steel_railing_circles.heritage_park_3m`, `steel_railing_squares.3m`, and carved `heritage.temple.railing.jali.a` balustrades) define the south, east, and west park edges, enclosing five cast-iron garden benches, seven marigold, rose, canna-lily, and hibiscus flowerbeds/bushes, five heritage park, hex-lantern, sandstone-chhatri, and globe lamp posts, and a mature neem, gulmohar, peepal, and amaltas canopy (reinforced by surrounding procedural park trees).
- **Full-3D Transitional Architecture (`218/220` parcels, `99.1%` G2 coverage):** North of `z = 590`, leafy park-ring estates retain Bani Park's bungalow character (`16` `civil_lines_2f.a`, `13` `artdeco_curved.a`, `12` `colonial_veranda.a`, `6` `rajput_colonial.a`, `7` `civic.married_lines.a`, `1` `servant_quarter.a`). South of `z = 590`, massing deliberately shifts into Walled City urban fabric with `27` `bazaar.corner_4f.a`, `16` `bazaar.mohalla_haveli.a`, `12` `bazaar.shophouse_3f.a`, `65` `residential.townhouse_3f.a`, `22` `residential.townhouse_4f.a`, `10` `residential.gali_house_2f.a`, `4` `residential.compact_house_2f.a`, `4` `bazaar.narrow_shop_2f.a`, and `3` `bazaar.kiosk_shop_1f.a`. Two boundary-straddling footprints (`b105, b131`) are demolished to keep non-road AABBs cleanly inside `c12_11`.
- **Compound Craft, Canopy & Road Stitching (`301` polyline roads + `6` park paths, `100.0%` G4 coverage across `392/392` samples):** Park-ring villas include `42` compound wall bays, `28` gates, `25` house-number pillars, `18` lush garden beds, `5` dry-scrub setbacks, and `6` parked Ambassadors/scooters, complemented by `45` heritage lantern/chhatri/bazaar streetlamps and `99` shade trees. Southbound Walled City lanes at `z = 800` and west-edge lanes at `x = 800` retain `100.0%` G4 road continuity into `z21` and `z20`.


## Cluster B — Amer Road Corridor, Cozy Den, Collectorate & Civil Lines (`c13_9`, `c13_10`, `c13_11`)

# Zone Z16 Cluster B Dossier — Phase 2 Architectural Upgrade (`c13_9`, `c13_10`, `c13_11`)

Cluster B spans the western Amer Road corridor (`X:[1200, 1600]`, `Z:[-400, 800]`) from Man Sagar South / Shastri Nagar (`z12`) through Bani Park's Civil Lines & Collectorate bungalow belt down to the Jaipur pink commercial threshold bordering City Palace (`z21`). In Phase 2, every single procedural building replacement (`src: "b<i>"`, 1,175 buildings across the 3 chunks) has been upgraded from flat wall panels to full-3D multi-storey `handmade_z16.*` architectural buildings matched to real parcel footprints, orientation, height, and district, paired with preserved Phase 1 carriageways (`100.0%` G4) and layered civic/bungalow compound craft (`3,183` total placements, `0` errors, `0` G6 warnings).

### c13_9

Upper **Amer Road** enters from `c14_9` as a divided dual-carriageway arterial across the eastern flank while **Cozy Den** (`rd51`) shelters a quiet south-central bungalow enclave off the main boulevard. Residential plots throughout `c13_9` now carry full-3D Civil Lines bungalows, curved Art Deco homes, and 3F–4F chuna-plaster townhouses, while the Amer Road commercial strip steps up to 2F–4F retail shophouses.

- **North & East Border Stitching (`z12` at `z = -400`):** Preserved Phase 1 road termini stitch all four northern residential streets (`rd38`, `rd108`, `rd96`, `rd93`) within `1.0 m` of `z = -400.0` into `z12`, while dual Amer Road carriageways (`rd83` at `z=-252.6`, `rd92` at `z=-273.6`) connect across `x = 1600.0` into `c14_9` and southward at `(1520..1527.5, 0.0)` into `c13_10` (`460` `roads.*` placements, `100.0%` G4 across `682` samples).
- **Full-3D `handmade_z16` Building Mix (`416/422` = `98.6%` G2, zero flat-wall `b` replacements):** Inner civil-quarter and Cozy Den parcels use `bungalow.civil_lines_2f.a` (85), `residential.townhouse_3f.a` (64), `bungalow.artdeco_curved.a` (59), `bungalow.colonial_veranda.a` (49), `residential.compact_house_2f.a` (43), `bungalow.servant_quarter.a` (30), `residential.townhouse_4f.a` (30), and `residential.gali_house_2f.a` (6). Along Amer Road, commercial frontages deploy `bazaar.narrow_shop_2f.a` (19), `bazaar.shophouse_3f.a` (15), `bazaar.corner_4f.a` (14), and `bazaar.kiosk_shop_1f.a` (2).
- **Bungalow Compound Craft, Canopy & Street Life (`1,103` total placements):** Spacious Cozy Den and upper-corridor bungalows gain `20` chuna/sandstone compound boundary walls (`src: "new"`), `14` sliding/jaali gates, `16` house-number gate pillars, `3` parked government/classic Ambassadors, and `14` lush-vs-parched garden plantings. Thirty procedural trees (`30/31` neems, amaltas, arjuna, gulmohar), `99/99` streetlights, `5` transit shelters/poles, `6` CNG autos, `8` scooters, `7` commercial signboards, and `5` roadside thela carts finish the corridor.

### c13_10

The middle Bani Park stretch (`X:[1200,1600], Z:[0,400]`) anchors the leafy **Collectorate & Civil Lines** core, where a unified ten-segment **Amer Road** winds south-southeast past large institutional wings, PWD Married Lines blocks, and Rajput-Colonial garden kothis shaded by `51` avenue and compound trees. Lower plot density allows generous bungalow forecourts with boundary walls, plaques, flagpoles, and parked official Ambassadors.

- **Seam Continuity (`z = 0` from `c13_9`, `z = 400` into `c13_11`):** All `362` Phase 1 `roads.*` modules remain intact (`100.0%` G4 across `512` samples), carrying Amer Road cleanly from `(1520.0..1527.5, 0.0)` through `(1572.4, 400.0)` alongside five western (`x=1200`) and four eastern (`x=1600`) residential links.
- **Collectorate, Bungalow & Arterial 3D Buildings (`306/314` = `97.5%` G2, zero flat-wall `b` replacements):** Civic and garden-bungalow parcels feature `civic.collectorate_wing.a` (7), `civic.married_lines.a` (43), `bungalow.colonial_veranda.a` (38), `bungalow.rajput_colonial.a` (36), `bungalow.civil_lines_2f.a` (28), `bungalow.artdeco_curved.a` (5), and `bungalow.servant_quarter.a` (3). Amer Road retail frontages pair `bazaar.narrow_shop_2f.a` (23), `bazaar.corner_4f.a` (15), `bazaar.shophouse_3f.a` (14), and `bazaar.kiosk_shop_1f.a` (3), backed by `townhouse_3f.a` (43), `compact_house_2f.a` (29), and `gali_house_2f.a` (19).
- **Civic Forecourts, Lush-vs-Parched Gardens & Avenue Lighting (`907` total placements):** Collectorate and Married Lines forecourts receive `5` civic flagpoles and `6` parked government Ambassadors (`vehicles.car.ambassador.govt.a`), while bungalows add `20` perimeter compound walls (`src: "new"`), `14` gates, `16` brass/sandstone house-number pillars, and `14` mixed irrigated-vs-dry garden plantings. All `51/51` procedural trees, `82/83` cobra/heritage/solar streetlamps, `5` bus shelters/poles, `6` autos, `8` scooters, `7` signboards, and `5` thelas line Amer Road.

### c13_11

Urban grain tightens sharply across `c13_11` (`464` procedural plots) as **Amer Road** drops toward Subhash Chowk Circle (`c14_11`) and sweeps west-southwest across the southern margin directly into **City Palace & Jantar Mantar Core (`z21`)**. North of `z = 580`, Civil Lines bungalows and Married Lines blocks echo `c13_10`, while south of `z = 580` and along all fourteen Amer Road segments the streetscape transforms into dense weathered Jaipur pink shophouses, mohalla havelis, 4F corner bazaar blocks, and sodium-lit retail bustle.

- **South Border Stitching (`z21` at `z = 800`) & Subhash Chowk Approach:** Preserved `468` `roads.*` modules (`100.0%` G4 across `665` samples) stitch Amer Road's southern dual carriageways (`rd7` at `x=1313.0`, `rd39` at `x=1324.7`) and ten neighborhood lanes flush to `z = 800.0`, while eastern Amer Road arms (`rd102` at `z=619.6`, `rd46`/`rd103` at `z=748.5..760.8`) connect seamlessly to Subhash Chowk (`c14_11`).
- **Jaipur Pink Bazaar & North-Edge Civic 3D Massing (`453/464` = `97.6%` G2, zero flat-wall `b` replacements):** Southern and arterial parcels deploy `bazaar.shophouse_3f.a` (76), `bazaar.mohalla_haveli.a` (74), `bazaar.corner_4f.a` (48), `bazaar.narrow_shop_2f.a` (35), and `bazaar.kiosk_shop_1f.a` (1) in Jaipur pink, faded salmon, and geru terracotta. Northern civil parcels retain `civic.married_lines.a` (34), `bungalow.colonial_veranda.a` (21), `bungalow.civil_lines_2f.a` (14), `bungalow.rajput_colonial.a` (12), `bungalow.artdeco_curved.a` (6), `bungalow.servant_quarter.a` (4), and `civic.collectorate_wing.a` (3), filled in by `townhouse_3f.a` (63), `compact_house_2f.a` (33), and `gali_house_2f.a` (29).
- **Walled-City Threshold Props, Civic Accents & Bazaar Lighting (`1,173` total placements):** Northern civic wings carry `5` flagpoles, `4` official Ambassadors, `20` compound walls (`src: "new"`), `14` gates, `16` house-number pillars, and `14` garden plantings. Along the dense southern Amer Road bazaar, `117/117` sodium/heritage/cobra streetlamps, `17/19` courtyard trees, `16` commercial fascia/blade signs, `10` street-food and flower thela carts, `5` transit shelters/poles, `6` CNG autos, and `8` parked scooters animate the City Palace gateway.


## Cluster C — Subhash Chowk Circle, Dariba Pan, Moti Katla & Vashisht School (`c14_9`, `c14_10`, `c14_11`)

# Zone Z16 Cluster C Dossier — Phase 2 GTA-6 Architectural Upgrade

Cluster C anchors the central spine and southern hero core of Zone Z16 (`Bani Park & Subhash Chowk`), spanning `c14_9`, `c14_10`, and `c14_11`. All Phase 1 flat wall-panel building stand-ins (`walls_gates.wall.*`) have been completely eliminated (`0` flat wall panels across all three chunks) and replaced with full-3D, multi-storey `handmade_z16.*` architectural recipes matched to each parcel's real footprint, storey count, and neighborhood typology, with zero AABB collisions, `>= 0.55 m` non-road chunk-border insets, and zero G6 repetition warnings.

### c14_9

Govind Nagar West and the northern Amer Road approach (`X:[1600,2000], Z:[-400,0]`) form a low-to-mid-rise institutional and Civil Lines residential district anchored by **Vashisht Public School** (`1716.2, -125.2`). Terrain slopes gently northward toward Man Sagar South, transitioning from spacious bungalow compounds into two-lane arterial frontage along Amer Road.

- **Vashisht Public School Campus (`6` `handmade_z16.civic.school_hall.a` wings):** The primary campus parcels (`b68`, `b65`, `b74`, `b67`, `b20`, `b72`) carry full-3D secondary-school classroom halls in `vashisht_ivory`, `oxford_ochre`, and `civic_mint`, replacing flat walls with recessed institutional verandas and pitched-parapet silhouettes. Two IRC school-zone warning signs (`signage.reg.traffic.school.a`) and a striped `walls_gates.pillar.painted_stripes.school_zone_210` threshold bollard mark the approach, while a yellow `vehicles.bus.school.mini.a`, an `official_standard` `vehicles.van.school.a`, and a `vehicles.auto.school.a` queue along the pickup lane beside playground neem and amaltas canopies (`vegetation.tree.neem.mature`, `amaltas.slender`, `amaltas.park`), cast-iron garden benches (`street.bench.castiron.garden.a/b`, `furniture.bench.courtyard_castiron`), and a chuna-curbed marigold entrance bed.
- **Full-3D Civil Lines & Amer Road Massing (`455/464` parcels, `98.1%` G2, `0` flat wall panels):** Larger residential plots host `56` curved-balcony `bungalow.artdeco_curved.a`, `53` `bungalow.colonial_veranda.a`, `49` `bungalow.rajput_colonial.a` heritage kothis, and `54` `civic.married_lines.a` duplexes; mid-density blocks step cleanly into `106` `residential.townhouse_3f.a`, `66` `residential.townhouse_4f.a`, `19` `compact_house_2f.a`, and `13` `gali_house_2f.a` dwellings, while northern Amer Road commercial plots carry `27` `bazaar.shophouse_3f.a`, `2` `narrow_shop_2f.a`, `1` `corner_4f.a`, and `2` corner `kiosk_shop_1f.a` footprints. Nine sliver/boundary-clipped footprints that could not clear adjacent carriageways without collision were intentionally left open as setback yards.
- **Arterial Roads, Lighting & North Border Stitch (`556` road modules, `100.0%` G4; `48` lamps; `30` trees/beds; `17` vehicles):** Every Phase 1 carriageway along Amer Road and Govind Nagar West lanes is preserved intact, terminating cleanly within 2 m of `z = -400` to stitch flush into Zone `z12`, illuminated by 48 cobra LED3K, heritage globe, and sodium streetlamps and 14 neighborhood parked scooters and CNG autos beyond the school pickup fleet.

### c14_10

Directly south of Govind Nagar West, `c14_10` (`X:[1600,2000], Z:[0,400]`) transitions into Jaipur's classic **Married Lines** government staff colony and mid-city residential grid. Free of heavy arterial highways, its internal 5 m and 4 m neighborhood streets weave through orderly twin-entry PWD duplexes, Civil Lines two-storey bungalows, and compact three-to-four-storey urban townhouses.

- **Married Lines PWD Quarters & Residential Fabric (`571/580` parcels, `98.4%` G2, `0` flat wall panels):** Spacious government-quarter footprints are anchored by `95` `handmade_z16.civic.married_lines.a` blocks (`pwd_cream`, `pwd_mint`, `pwd_ochre`, `pwd_white`) paired with `92` `handmade_z16.bungalow.civil_lines_2f.a` officer residences. Surrounding mid-city infill parcels rise in `182` `residential.townhouse_3f.a` and `130` `residential.townhouse_4f.a` blocks, tapering into `22` `compact_house_2f.a`, `19` `gali_house_2f.a`, `26` neighborhood-corner `bazaar.narrow_shop_2f.a` kirana shops, and `5` `bazaar.kiosk_shop_1f.a` corner booths. Nine tight residual slivers along narrow lane intersections remain unbuilt to preserve collision-free turning clearances.
- **Courtyard Canopy & Pocket-Garden Life (`44` trees/planters; `6` benches; `44` lamps; `16` parked vehicles):** Because the underlying procedural chunk carried zero tree anchors, 32 handcrafted shade trees (`neem.mature`, `amaltas.slender`, `amaltas.park`, `arjuna.avenue`, `date_palm.single/twin`) and 12 marigold, rose, and hibiscus pocket flowerbeds restore Bani Park's leafy courtyard contrast, complemented by 6 cast-iron garden benches, 44 residential 3000K cobra and globe streetlamps, and 16 curbside vintage/rusty Bajaj Chetaks and commuter autos.
- **Neighborhood Road Grid & Four-Edge Stitching (`424` road modules, `99.6%` G4):** All 73 internal polylines retain their Phase 1 `service_5m` and `walled_4m` carriageways (`516/518` road samples covered), keeping north, south, east, and west crossings aligned cleanly with `c14_9`, `c14_11`, and neighboring clusters `c13_10` and `c15_10`.

### c14_11

At the southern hero heart of Zone Z16 (`X:[1600,2000], Z:[400,800]`), the mid-city quarters give way to the unmistakable Jaipur Pink market crescendo of **Subhash Chowk Circle** (`1617.5, 750.4`), branching east along **Moti Katla Bazaar** and south into the historic **Dariba Pan** craft mohalla.

- **Primary Hero Landmark — Subhash Chowk Circle (`handmade_z16.landmark.subhash_chowk_island.a`):** Placed directly at the true roundabout ring center (`1613.52, 748.34`, `subhash_chowk_canonical` variant, `scale 1.0`, `rotY 3.2`), the full-3D heritage chhatri roundabout island replaces the Phase 1 road-island placeholder without disturbing the surrounding circulation ring (`100.0%` G4 road coverage preserved across `478` road modules). Flanking the roundabout aprons are two `lights.post.triple.chowk.a` masts, sandstone `lights.post.heritage.chhatri.a` and `heritage.globe.triple.a` posts, five marigold and rose circular/corner flowerbeds (`marigold_circle`, `marigold_corner`, `rose_circle`, `marigold_2m`), eight street-food and craft carts (two `chai.tapri` stalls, `chaat.golgappa.a`, two `flower.garland.a` thelas, `bicycle.fruit.a`, `bangle.a`, and `corn.bhutta.a`), six chowk-perimeter CNG autos and vintage/rusty Bajaj Chetaks, and eight striped and weathered bazaar cloth awnings (`striped_shop_300.a`, `striped_shop_200.a`, `weathered_bazaar.a`).
- **Moti Katla Bazaar & Dariba Pan Full-3D Architecture (`831/851` parcels, `97.6%` G2, `0` flat wall panels):** Every bazaar and mohalla block is a true multi-storey 3D structure: `170` `bazaar.shophouse_3f.a` and `145` `bazaar.corner_4f.a` pink commercial blocks frame Subhash Chowk and Moti Katla Bazaar, `140` `bazaar.mohalla_haveli.a` (`geru_haveli`, `jaipur_pink`, `chuna_haveli`, `ochre_heritage`) anchor Dariba Pan's southern heritage lanes, and `310` `bazaar.narrow_shop_2f.a`, `37` `residential.compact_house_2f.a`, `18` `residential.gali_house_2f.a`, `6` `bazaar.kiosk_shop_1f.a`, `4` `townhouse_3f.a`, and `1` `townhouse_4f.a` fill the dense interior galis. Twenty extremely tight micro-slivers abutting arterial curbs remain clear so every building clears carriageways and neighbors with `0` AABB overlaps.
- **Warm Sodium Bazaar Corridor & South Border Stitch (`478` road modules, `100.0%` G4; `57` lamps; `22` vehicles; `14` courtyard trees):** Fifty-two warm sodium and heritage bazaar streetlamps supplement the five chowk hero masts across Amer Road, Moti Katla Bazaar, and Dariba Pan, paired with 16 additional curbside autos and Chetaks and 14 pocket courtyard trees. All south-edge Dariba Pan crossings terminate within 2 m of `z = 800` to stitch cleanly into Zone `z22`, while west Amer Road and east Moti Katla Bazaar roadways meet adjacent Z16 clusters flush.


## Cluster D — Royal Oxford School, Dayanand Marg & Dense Mohalla (`c15_9`, `c15_10`, `c15_11`)

# Zone Z16 Cluster D Architectural Dossier — Phase 2 Full-3D Upgrade

### c15_9

North of Royal Oxford Secondary School, this Bani Park / Amer-east residential colony reads as an authentic Jaipur bungalow-and-townhouse fabric built entirely from full-3D multi-storey `handmade_z16` structures rather than flat facade panels. Cream-plaster townhouses, curved Art-Deco homes, and veranda bungalows line the 6-metre interior streets, while weathered brick servant quarters and narrow `gali_house_2f` infill tuck cleanly into the tighter back alleys.

- **Full-3D residential inventory (`653/678` footprints, `96.3%` G2, zero wall-panel substitutes):** Generous colony plots receive `handmade_z16.bungalow.colonial_veranda.a` (88), `civil_lines_2f.a` (81), `artdeco_curved.a` (80), and `civic.married_lines.a` (94); mid-sized lots step to `residential.townhouse_3f.a` (101), `compact_house_2f.a` (89), and `townhouse_4f.a` (73); and tight inner alleys or brick-edged service lots use `gali_house_2f.a` (19), `foothill.workshop_kirana.a` (13), `bungalow.servant_quarter.a` (11), `kiosk_shop_1f.a` (3), and `narrow_shop_2f.a` (1).
- **Road continuity & z12 north stitch (`z = -400`):** All `728` preserved `roads.*` modules achieve `100.0%` G4 coverage (`683/683` samples) and terminate within 2 m of the northern `z12` boundary along the 8.5 m eastern collector (`x = 2376.7`) and residential crossings, while every non-road structure stays inset `>= 0.55 m` inside `[2000, 2400] x [-400, 0]`.
- **Lighting, shade & street life:** Seventy-four cobra and heritage streetlamps track the `sl` anchors alongside twenty-four neem, kikar, amaltas, and flowering oleander/chandni courtyard plantings and twelve parked commuter scooters, bicycles, and CNG autos.

### c15_10

Centered on **Royal Oxford Secondary School** at `(2094.4, 155.1)`, this dense Shankar Nagar east-central quarter bridges the quieter northern bungalows and the older commercial lanes approaching Moti Katla to the south. Multi-storey cream, mint-sage, and pale-ochre townhouses pack tightly around the school campus, grounded directly on terrain via `Heightfield.heightAt(x, z)`.

- **Royal Oxford Secondary School campus (`2094.4, 155.1`):** Two bespoke `handmade_z16.civic.school_hall.a` wings anchor the main campus parcels (`b233` in `oxford_ochre`, `b237` in `vashisht_ivory`), flanked by a compact two-storey admin gatehouse (`b232`). Along the `rd16` school frontage, sliding iron rail and collapsible pedestrian gates sit between kiln-red brick compound walls (`src: "new"`), accompanied by an IRC school-zone caution sign, painted wall mural, courtyard neem and amaltas trees, sandstone planter, cast-iron waiting bench, parked yellow mini school bus (`vehicles.bus.school.mini.a`), school ferry auto (`vehicles.auto.school.a`), and two Activa scooters.
- **Shankar Nagar dense mohalla infill (`871/894` footprints, `97.4%` G2):** Surrounding streets mix `residential.compact_house_2f.a` (177), `townhouse_3f.a` (167), `bungalow.civil_lines_2f.a` (124), `townhouse_4f.a` (92), `artdeco_curved.a` (87), `colonial_veranda.a` (72), `married_lines.a` (71), and tight `gali_house_2f.a` (33), plus neighborhood `workshop_kirana.a` (17), `servant_quarter.a` (14), and corner `kiosk_shop_1f.a` / `narrow_shop_2f.a` (15).
- **Roads & neighborhood streetscape:** All `734` preserved road placements deliver `100.0%` G4 coverage (`665/665` samples) with zero overlap across `z = 0` or `z = 400`, complemented by seventy-five streetlamps, twenty-seven vegetation placements, and sixteen vehicles.

### c15_11

Across the southern threshold of Cluster D, **Moti Katla Bazaar** (`rd0`, `rd11`, `rd33`) and **Dayanand Marg** (`rd38`, `rd36`, `rd35`, `rd6`) shift the skyline into a lively Jaipur Pink and faded-salmon market corridor. Three- and four-storey arched bazaar shophouses, traditional mohalla havelis, and narrow two-storey shopfronts crowd the 8.5-metre carriageways before softening into residential townhouses across the northeastern mohalla lanes.

- **Dayanand Marg & Moti Katla Bazaar architecture (`586/602` footprints, `97.3%` G2):** Commercial frontages deploy `handmade_z16.bazaar.shophouse_3f.a` (96), `narrow_shop_2f.a` (62), `corner_4f.a` (58), `mohalla_haveli.a` (36), and `kiosk_shop_1f.a` (2) in Jaipur Pink, faded salmon, geru terracotta, and chuna bazaar finishes; inner residential blocks transition cleanly to `townhouse_3f.a` (75), `compact_house_2f.a` (65), `civil_lines_2f.a` (42), `artdeco_curved.a` (38), `married_lines.a` (36), `colonial_veranda.a` (25), `townhouse_4f.a` (24), `gali_house_2f.a` (19), and `servant_quarter.a` (8).
- **Bazaar awnings, signage, thelas & z22 south stitch (`z = 800`):** Forty-two corridor props—striped fixed and retractable awnings, kirana/medical/dairy/bazaar signboards, vegetable/fruit/chai/golgappa/bangle/jalebi/paan thelas, and chhatri/globe heritage sodium lamps—energize both named streets. Preserved `508` road placements reach `99.8%` G4 coverage (`478/479` samples) and stitch **Dayanand Marg** (`rd6` at `x = 2144.7, z = 800.0`) and flanking lanes cleanly into `z22` (MI Road & Ram Niwas East) within 2 m of the southern border.
- **Outer streetscape:** Forty-seven total lamp posts, eighteen courtyard trees and shrubs, and sixteen parked autos and scooters round out the quarter with zero AABB overlaps and zero G6 heuristic warnings.


## Cluster E — Jamwa Ramgarh Road Foothill Workshops & Eastern Edge (`c16_9`, `c16_10`, `c16_11`)

# Zone Z16 — Cluster E Phase 2 Architectural Dossier (Jamwa Ramgarh Road & Eastern Foothill Fringe)

Cluster E covers Zone Z16's eastern column (`c16_9`, `c16_10`, `c16_11`; world X `[2400, 2800]`, Z `[-400, 800]`), upgraded in Phase 2 to replace 100% of built parcels with full-3D multi-storey `handmade_z16.*` Jaipur architectural blocks (zero flat `walls_gates.wall.*` building stand-ins). Across all three chunks, **4,041 placements** deliver **2,057 bespoke full-3D buildings** (96.6% overall G2 coverage), **1,619 preserved road modules** (99.9% overall G4 coverage), zero G3a AABB overlaps, and zero G6 handmade heuristic warnings.

### c16_9

Jamwa Ramgarh Road cuts NNW-to-SSE along the eastern shoulder of `c16_9`, framing the semi-arid Aravalli foothill transition as terrain climbs from 41.8 m to 56.3 m toward `z05`. Full-3D `handmade_z16.foothill.workshop_kirana.a` compounds, two-storey `bazaar.narrow_shop_2f.a` trade bays, and four-storey `bazaar.corner_4f.a` commercial blocks anchor the dusty highway frontage, stepping westward into sun-baked `bungalow.civil_lines_2f.a` residences and three-storey cream townhouses. Tyre-repair stacks, parked water tankers, cargo autos, and dry kikar/neem roadside trees give this northern corridor authentic working-edge character.

- **Border stitching (`z12`, `z05`, `c16_10`, `c15_9`):** All 525 preserved Phase 1 road modules remain strictly inside `[2400, 2800] x [-400, 0]` with 32/32 perimeter crossings terminating within 2.0 m of chunk edges. Jamwa Ramgarh Road's twin carriageways stitch north into `z12` (`z = -400.0`) at `x = 2683.2` and `x = 2695.8` and hand off south to `c16_10` (`z = 0.0`) at `x = 2763.9` and `x = 2774.2`; seven eastern foothill feeder lanes connect across `x = 2800.0` into `z05` (Eastern Hills & Agra Road Wilds).
- **Full-3D `handmade_z16` architecture (443 buildings, 96.7% G2 — 443/458 parcels; 0 flat walls):** Nine distinct multi-storey recipes fit real parcel dimensions and orientations: `compact_house_2f.a` (146), `bungalow.civil_lines_2f.a` (66), `townhouse_3f.a` (62), `bazaar.narrow_shop_2f.a` (53), `bazaar.corner_4f.a` (42), `foothill.workshop_kirana.a` (40), `townhouse_4f.a` (14), `gali_house_2f.a` (13), and `kiosk_shop_1f.a` (7). Fifteen narrow residual sliver footprints wedged against tight arterial junctions remain open as dust aprons to preserve strict zero-overlap clearance.
- **Roadside foliage, lighting & highway trade (33 vegetation, 73 lights, 37 vehicles/props):** Nine procedural `tr` anchors plus 24 eastern-rim plantings place `pre_monsoon_dry` kikar, gnarled neem, wild date palms, and thorny scrub along the rising hills. Seventy-three JMC cobra-LED, concrete-pole sodium, and rural solar streetlights illuminate the arterial and feeder lanes, joined by 3 `vehicles.ace.tanker.a` water tankers, Tata Ace box/cage pickups, cargo autos, 4 roadside tyre-repair stacks, chai tapri stalls, and neighborhood two-wheelers.

### c16_10

South of `z = 0`, `c16_10` tracks Jamwa Ramgarh Road as its dual carriageways bend southeast across the eastern boundary into `z17`, shifting from a 46.2 m–61.2 m foothill workshop apron into dense residential mohallas totaling 699 parcels. Seventy-five `foothill.workshop_kirana.a` units and ninety-five `bazaar.narrow_shop_2f.a` frontages line the highway curve and collector junctions, while interior blocks transition to ochre, civil-cream, and chuna-white `compact_house_2f.a`, `townhouse_3f.a`, and `civil_lines_2f.a` homes. Ten named arterial segments anchor the northeast edge before tight 5–6 m streets carry urban fabric south into `c16_11`.

- **Border stitching (`z17`, `c16_9`, `c16_11`, `c15_10`):** Preserved Phase 1 road geometry (504 modules, 99.7% G4 — 640/642 samples) aligns seamlessly across all four edges. Jamwa Ramgarh Road enters from `c16_9` at `x = 2763.9` / `2774.2` (`z = 0.0`) and exits east across `x = 2800.0` into `z17` (Galtaji South & Agra Road) at `z = 140.4` and `z = 196.9`, accompanied by four eastern neighborhood connectors (`z = 50.9` to `283.1`) and seven southbound lanes feeding `c16_11` along `z = 400.0`.
- **Full-3D `handmade_z16` architecture (678 buildings, 97.0% G2 — 678/699 parcels; 0 flat walls):** Ten full-3D recipes match parcel widths, heights, and commercial tags: `compact_house_2f.a` (241), `bazaar.narrow_shop_2f.a` (95), `townhouse_3f.a` (90), `bungalow.civil_lines_2f.a` (90), `foothill.workshop_kirana.a` (75), `bazaar.corner_4f.a` (38), `gali_house_2f.a` (19), `townhouse_4f.a` (18), `kiosk_shop_1f.a` (11), and `bungalow.servant_quarter.a` (1). Twenty-one tiny corner slivers squeezed between converging lanes are left unbuilt as setback pockets so zero AABB collisions occur.
- **Arid fringe greenery, municipal lamps & mixed corridor props (18 vegetation, 62 lights, 33 vehicles/props):** Two procedural tree anchors and 16 eastern-slope dry kikar, neem sapling, and ber-scrub placements soften the foothill margin without blocking lanes. Sixty-two JMC cobra, concrete-sodium, and solar posts light the curve and inner streets, complemented by 5 water tankers, cargo autos, tyre-stack puncture bays, cement-bag material piles, parked scooters, and local vendor carts.

### c16_11

Occupying Z16's southeast corner (`X:[2400,2800], Z:[400,800]`, elevation 45.8 m to 62.5 m), `c16_11` is the heaviest residential chunk in the entire zone with 972 tightly packed parcels and zero procedural trees. South of Jamwa Ramgarh Road's exit into `z17`, the Aravalli foothill slope transforms into an unbroken urban tapestry of three- and four-storey `townhouse_3f.a` and `townhouse_4f.a` residences, courtyard `bazaar.mohalla_haveli.a` blocks, and narrow `gali_house_2f.a` infill pressed along 119 compact 5–6 m lanes. Ground-floor kirana kiosks and bazaar corner shops enliven the dense eastern edge bordering `z17` and `z22`.

- **Border stitching (`z17`, `z22`, `c16_10`, `c15_11`):** All 590 preserved road placements deliver 100.0% G4 coverage (714/714 samples) with 31/31 perimeter endpoints terminating within 2.0 m of chunk boundaries. Nine southbound lanes cross `z = 800.0` into `z22` (MI Road & Ram Niwas East) between `x = 2409.3` and `x = 2795.3`, eight eastern lanes stitch across `x = 2800.0` into `z17` (`z = 457.8` to `765.7`), and seven lanes each link north to `c16_10` and west to `c15_11`.
- **Full-3D `handmade_z16` architecture (936 buildings, 96.3% G2 — 936/972 parcels; 0 flat walls):** Eight tightly graduated multi-storey recipes pack the dense parcel grid without a single AABB collision: `townhouse_3f.a` (523), `bazaar.mohalla_haveli.a` (128), `townhouse_4f.a` (86), `compact_house_2f.a` (72), `bazaar.corner_4f.a` (53), `gali_house_2f.a` (53), `kiosk_shop_1f.a` (16), and `bazaar.shophouse_3f.a` (5). Thirty-six sub-2.5 m interstitial slivers wedged between angled five-metre lanes remain clear as pedestrian chowklets and turning clearance.
- **Courtyard saplings, bazaar lighting & dense lane life (10 vegetation, 67 lights, 32 vehicles/carts):** Ten compact dry-foliage neem and kikar saplings occupy rare open pocket corners in this treeless procedural core. Sixty-seven JMC short-cobra LED and bazaar-sodium posts cover 95.7% of `sl` anchors, while 32 tucked-in Activa and Chetak scooters, commuter motorcycles, CNG autos, milk delivery bicycles, vegetable/fruit vendor carts, and evening chaat stalls bring lived-in density to the narrow eastern mohallas.



---

## Demolition Audit Addendum (orchestrator, V0.19.0)

The fleet review audited this zone's `213` G2 demolition warnings against the real
road polylines and chunk borders in the source data. Classification:

- **166** × UNCLASSIFIED
- **26** × chunk-border plot straddling the seam
- **18** × real road centerline (class-5 carriageway) passes through the plot
- **2** × real road centerline (class-6 carriageway) passes through the plot
- **1** × real road centerline (class-3 carriageway) passes through the plot

<details><summary>Per-plot audit</summary>

- `b21` (c12_9, 4.3x6.6 m, 3F) @ (851, -11): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b186` (c12_9, 13.6x7.5 m, 4F) @ (1154, -193): UNCLASSIFIED — needs review
- `b237` (c12_9, 4.9x5.1 m, 2F) @ (946, -308): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b260` (c12_9, 4.9x13.3 m, 3F) @ (860, -375): UNCLASSIFIED — needs review
- `b322` (c12_9, 10.8x7.4 m, 3F) @ (909, -256): UNCLASSIFIED — needs review
- `b338` (c12_9, 6.5x10.1 m, 3F) @ (853, -178): UNCLASSIFIED — needs review
- `b414` (c12_9, 6.4x12.9 m, 3F) @ (1044, -176): UNCLASSIFIED — needs review
- `b436` (c12_9, 2.7x7.6 m, 4F) @ (1163, -284): UNCLASSIFIED — needs review
- `b472` (c12_9, 5.0x5.4 m, 3F) @ (1087, -294): UNCLASSIFIED — needs review
- `b556` (c12_9, 11.1x7.2 m, 3F) @ (1185, -326): UNCLASSIFIED — needs review
- `b106` (c12_10, 4.0x5.4 m, 2F) @ (965, 167): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b207` (c12_10, 10.4x10.8 m, 3F) @ (1042, 115): UNCLASSIFIED — needs review
- `b105` (c12_11, 5.6x3.2 m, 5F) @ (1008, 537): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b131` (c12_11, 3.6x5.0 m, 2F) @ (852, 471): UNCLASSIFIED — needs review
- `b4` (c13_9, 6.0x6.0 m, 3F) @ (1282, -21): UNCLASSIFIED — needs review
- `b8` (c13_9, 5.2x13.0 m, 3F) @ (1241, -74): UNCLASSIFIED — needs review
- `b86` (c13_9, 6.0x8.3 m, 3F) @ (1315, -85): UNCLASSIFIED — needs review
- `b122` (c13_9, 3.8x5.7 m, 4F) @ (1357, -130): UNCLASSIFIED — needs review
- `b200` (c13_9, 16.7x8.5 m, 3F) @ (1518, -81): UNCLASSIFIED — needs review
- `b335` (c13_9, 5.6x3.6 m, 5F) @ (1246, -308): UNCLASSIFIED — needs review
- `b45` (c13_10, 6.7x3.9 m, 3F) @ (1265, 306): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b73` (c13_10, 7.5x19.0 m, 3F) @ (1298, 334): UNCLASSIFIED — needs review
- `b77` (c13_10, 6.4x16.5 m, 3F) @ (1285, 310): UNCLASSIFIED — needs review
- `b104` (c13_10, 6.2x17.8 m, 5F) @ (1593, 342): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b173` (c13_10, 5.4x5.1 m, 5F) @ (1422, 274): UNCLASSIFIED — needs review
- `b244` (c13_10, 9.2x14.2 m, 5F) @ (1431, 102): UNCLASSIFIED — needs review
- `b275` (c13_10, 4.6x14.4 m, 4F) @ (1593, 280): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b278` (c13_10, 5.1x5.3 m, 5F) @ (1552, 261): real road centerline (class-3 carriageway) passes through the plot — road precedence
- `b98` (c13_11, 5.6x6.7 m, 4F) @ (1383, 695): UNCLASSIFIED — needs review
- `b109` (c13_11, 4.1x7.8 m, 3F) @ (1356, 703): UNCLASSIFIED — needs review
- `b152` (c13_11, 5.9x6.8 m, 3F) @ (1281, 440): UNCLASSIFIED — needs review
- `b223` (c13_11, 4.3x5.0 m, 3F) @ (1260, 606): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b232` (c13_11, 3.3x4.0 m, 3F) @ (1292, 601): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b236` (c13_11, 4.2x12.5 m, 4F) @ (1317, 610): UNCLASSIFIED — needs review
- `b244` (c13_11, 4.3x5.9 m, 4F) @ (1308, 666): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b372` (c13_11, 4.9x5.2 m, 3F) @ (1546, 481): UNCLASSIFIED — needs review
- `b399` (c13_11, 7.0x4.6 m, 3F) @ (1479, 532): UNCLASSIFIED — needs review
- `b422` (c13_11, 3.8x5.2 m, 3F) @ (1501, 632): UNCLASSIFIED — needs review
- `b451` (c13_11, 6.6x3.8 m, 3F) @ (1476, 468): UNCLASSIFIED — needs review
- `b84` (c14_9, 5.9x3.5 m, 5F) @ (1774, -80): UNCLASSIFIED — needs review
- `b129` (c14_9, 8.3x5.2 m, 3F) @ (1726, -59): UNCLASSIFIED — needs review
- `b131` (c14_9, 6.4x4.5 m, 4F) @ (1718, -62): UNCLASSIFIED — needs review
- `b203` (c14_9, 4.4x5.2 m, 5F) @ (1791, -105): UNCLASSIFIED — needs review
- `b205` (c14_9, 4.5x3.7 m, 4F) @ (1793, -95): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b348` (c14_9, 4.8x8.4 m, 3F) @ (1937, -378): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b378` (c14_9, 3.3x6.3 m, 3F) @ (1980, -150): UNCLASSIFIED — needs review
- `b397` (c14_9, 5.6x7.0 m, 4F) @ (1969, -131): UNCLASSIFIED — needs review
- `b431` (c14_9, 7.6x8.6 m, 5F) @ (1944, -96): UNCLASSIFIED — needs review
- `b132` (c14_10, 4.6x3.1 m, 4F) @ (1800, 152): UNCLASSIFIED — needs review
- `b145` (c14_10, 3.5x3.9 m, 3F) @ (1800, 147): UNCLASSIFIED — needs review
- `b188` (c14_10, 4.8x4.6 m, 3F) @ (1884, 260): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b280` (c14_10, 6.2x4.9 m, 4F) @ (1842, 311): UNCLASSIFIED — needs review
- `b320` (c14_10, 5.5x2.3 m, 3F) @ (1752, 399): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b353` (c14_10, 3.1x5.1 m, 5F) @ (1735, 361): UNCLASSIFIED — needs review
- `b357` (c14_10, 5.2x5.2 m, 3F) @ (1742, 395): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b423` (c14_10, 4.4x6.0 m, 3F) @ (1967, 309): UNCLASSIFIED — needs review
- `b515` (c14_10, 7.9x11.1 m, 3F) @ (1902, 66): UNCLASSIFIED — needs review
- `b10` (c14_11, 3.5x9.4 m, 4F) @ (1674, 777): UNCLASSIFIED — needs review
- `b13` (c14_11, 5.3x5.2 m, 3F) @ (1670, 780): UNCLASSIFIED — needs review
- `b159` (c14_11, 10.2x4.2 m, 3F) @ (1700, 683): UNCLASSIFIED — needs review
- `b199` (c14_11, 4.2x5.9 m, 3F) @ (1648, 531): UNCLASSIFIED — needs review
- `b221` (c14_11, 7.5x4.3 m, 3F) @ (1684, 600): UNCLASSIFIED — needs review
- `b250` (c14_11, 2.5x4.0 m, 3F) @ (1707, 595): UNCLASSIFIED — needs review
- `b293` (c14_11, 3.8x5.7 m, 3F) @ (1675, 504): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b340` (c14_11, 4.5x4.4 m, 4F) @ (1934, 478): UNCLASSIFIED — needs review
- `b415` (c14_11, 6.5x3.8 m, 3F) @ (1718, 434): UNCLASSIFIED — needs review
- `b416` (c14_11, 3.2x5.9 m, 4F) @ (1723, 457): UNCLASSIFIED — needs review
- `b435` (c14_11, 5.4x5.1 m, 3F) @ (1749, 512): UNCLASSIFIED — needs review
- `b455` (c14_11, 4.1x3.8 m, 5F) @ (1783, 540): UNCLASSIFIED — needs review
- `b458` (c14_11, 4.4x7.0 m, 4F) @ (1763, 514): UNCLASSIFIED — needs review
- `b474` (c14_11, 7.6x5.0 m, 3F) @ (1783, 524): UNCLASSIFIED — needs review
- `b492` (c14_11, 4.8x2.8 m, 3F) @ (1819, 505): UNCLASSIFIED — needs review
- `b559` (c14_11, 3.2x6.0 m, 5F) @ (1864, 564): UNCLASSIFIED — needs review
- `b660` (c14_11, 4.4x4.0 m, 3F) @ (1800, 714): UNCLASSIFIED — needs review
- `b721` (c14_11, 7.0x1.6 m, 4F) @ (1976, 799): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b749` (c14_11, 3.6x3.7 m, 3F) @ (1932, 604): UNCLASSIFIED — needs review
- `b833` (c14_11, 4.2x4.0 m, 4F) @ (1962, 560): UNCLASSIFIED — needs review
- `b11` (c14_9, 8.0x7.0 m, 4F) @ (2012, -166): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b23` (c15_9, 4.5x12.2 m, 3F) @ (2060, -116): UNCLASSIFIED — needs review
- `b35` (c15_9, 4.0x6.3 m, 4F) @ (2030, -98): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b56` (c15_9, 7.3x5.3 m, 4F) @ (2141, -19): UNCLASSIFIED — needs review
- `b72` (c15_9, 7.5x8.6 m, 4F) @ (2208, -23): UNCLASSIFIED — needs review
- `b81` (c15_9, 6.6x8.9 m, 3F) @ (2235, -21): UNCLASSIFIED — needs review
- `b86` (c15_9, 4.1x5.8 m, 3F) @ (2233, -6): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b157` (c15_9, 5.1x5.5 m, 5F) @ (2137, -181): UNCLASSIFIED — needs review
- `b181` (c15_9, 3.4x6.7 m, 3F) @ (2080, -210): UNCLASSIFIED — needs review
- `b209` (c15_9, 6.9x7.0 m, 3F) @ (2059, -193): UNCLASSIFIED — needs review
- `b268` (c15_9, 5.5x4.2 m, 3F) @ (2061, -283): UNCLASSIFIED — needs review
- `b312` (c15_9, 7.5x6.3 m, 4F) @ (2089, -258): UNCLASSIFIED — needs review
- `b370` (c15_9, 10.9x11.3 m, 4F) @ (2271, -293): UNCLASSIFIED — needs review
- `b407` (c15_9, 8.2x9.5 m, 4F) @ (2211, -284): UNCLASSIFIED — needs review
- `b478` (c15_9, 5.3x6.8 m, 4F) @ (2255, -16): UNCLASSIFIED — needs review
- `b479` (c15_9, 4.9x5.2 m, 3F) @ (2255, -6): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b484` (c15_9, 5.5x6.7 m, 5F) @ (2289, -21): UNCLASSIFIED — needs review
- `b520` (c15_9, 6.7x3.3 m, 3F) @ (2317, -151): UNCLASSIFIED — needs review
- `b527` (c15_9, 5.5x4.4 m, 4F) @ (2331, -156): UNCLASSIFIED — needs review
- `b562` (c15_9, 5.7x5.2 m, 5F) @ (2379, -99): UNCLASSIFIED — needs review
- `b586` (c15_9, 7.5x6.9 m, 4F) @ (2385, -263): UNCLASSIFIED — needs review
- `b618` (c15_9, 4.4x4.8 m, 4F) @ (2386, -197): UNCLASSIFIED — needs review
- `b631` (c15_9, 4.7x5.3 m, 5F) @ (2347, -200): UNCLASSIFIED — needs review
- `b645` (c15_9, 8.2x5.7 m, 3F) @ (2318, -300): UNCLASSIFIED — needs review
- `b676` (c15_8, 10.2x9.9 m, 5F) @ (2378, -387): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b218` (?, 7.1x4.2 m, 3F) @ (2150, 134): UNCLASSIFIED — needs review
- `b235` (?, 11.2x7.1 m, 3F) @ (2105, 166): UNCLASSIFIED — needs review
- `b295` (c14_10, 3.2x6.9 m, 3F) @ (2002, 262): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b381` (c14_10, 2.8x4.7 m, 4F) @ (2001, 341): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b391` (c14_10, 3.3x4.8 m, 3F) @ (2017, 354): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b404` (c14_10, 6.0x7.0 m, 3F) @ (2028, 76): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b415` (?, 5.3x7.5 m, 4F) @ (2054, 59): UNCLASSIFIED — needs review
- `b486` (c15_9, 3.9x4.8 m, 4F) @ (2194, 16): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b511` (?, 7.5x5.2 m, 4F) @ (2258, 35): UNCLASSIFIED — needs review
- `b542` (c15_9, 6.0x5.8 m, 3F) @ (2357, 13): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b549` (c15_9, 4.2x8.2 m, 4F) @ (2349, 28): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b564` (c16_10, 4.7x4.8 m, 4F) @ (2385, 224): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b587` (c16_10, 4.2x4.5 m, 4F) @ (2376, 246): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b616` (?, 8.2x9.2 m, 3F) @ (2332, 48): UNCLASSIFIED — needs review
- `b622` (c15_9, 3.7x3.7 m, 4F) @ (2333, 16): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b721` (?, 3.1x6.3 m, 4F) @ (2184, 95): UNCLASSIFIED — needs review
- `b762` (?, 7.0x5.1 m, 5F) @ (2220, 174): UNCLASSIFIED — needs review
- `b784` (?, 17.2x8.3 m, 4F) @ (2239, 228): UNCLASSIFIED — needs review
- `b790` (?, 5.4x5.2 m, 4F) @ (2235, 280): UNCLASSIFIED — needs review
- `b816` (?, 6.4x2.9 m, 4F) @ (2254, 364): UNCLASSIFIED — needs review
- `b850` (?, 4.8x6.5 m, 3F) @ (2305, 298): UNCLASSIFIED — needs review
- `b853` (?, 4.8x4.7 m, 4F) @ (2299, 295): UNCLASSIFIED — needs review
- `b875` (c16_10, 5.3x7.5 m, 3F) @ (2397, 389): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b9` (c14_11, 4.5x8.1 m, 4F) @ (2022, 730): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b80` (?, 3.6x7.6 m, 3F) @ (2054, 716): UNCLASSIFIED — needs review
- `b116` (?, 3.5x4.8 m, 3F) @ (2069, 713): UNCLASSIFIED — needs review
- `b129` (?, 2.9x4.5 m, 3F) @ (2109, 762): UNCLASSIFIED — needs review
- `b147` (?, 5.6x4.7 m, 5F) @ (2383, 748): UNCLASSIFIED — needs review
- `b205` (?, 4.3x3.1 m, 3F) @ (2109, 710): UNCLASSIFIED — needs review
- `b218` (?, 4.2x4.4 m, 3F) @ (2173, 737): UNCLASSIFIED — needs review
- `b301` (?, 13.0x4.8 m, 3F) @ (2122, 548): UNCLASSIFIED — needs review
- `b378` (?, 3.7x6.0 m, 5F) @ (2213, 660): UNCLASSIFIED — needs review
- `b437` (?, 4.6x8.0 m, 5F) @ (2253, 404): UNCLASSIFIED — needs review
- `b444` (?, 5.6x4.8 m, 3F) @ (2227, 402): UNCLASSIFIED — needs review
- `b507` (?, 4.5x5.4 m, 3F) @ (2149, 420): UNCLASSIFIED — needs review
- `b509` (?, 5.8x12.9 m, 3F) @ (2157, 416): UNCLASSIFIED — needs review
- `b510` (?, 5.0x8.9 m, 3F) @ (2155, 405): UNCLASSIFIED — needs review
- `b586` (?, 5.0x5.4 m, 3F) @ (2387, 584): UNCLASSIFIED — needs review
- `b588` (?, 6.1x6.0 m, 3F) @ (2380, 578): UNCLASSIFIED — needs review
- `b12` (c16_9, 7.5x5.4 m, 3F) @ (2591, -16): UNCLASSIFIED — needs review
- `b24` (c16_9, 9.6x10.6 m, 3F) @ (2570, -5): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b45` (c16_9, 4.9x5.0 m, 5F) @ (2496, -51): UNCLASSIFIED — needs review
- `b91` (c16_9, 4.5x5.8 m, 4F) @ (2472, -47): UNCLASSIFIED — needs review
- `b95` (c16_9, 3.4x5.3 m, 4F) @ (2457, -77): UNCLASSIFIED — needs review
- `b133` (c16_9, 5.0x5.3 m, 4F) @ (2441, -182): UNCLASSIFIED — needs review
- `b190` (c16_9, 4.5x4.7 m, 3F) @ (2501, -338): UNCLASSIFIED — needs review
- `b309` (c16_9, 8.2x7.2 m, 5F) @ (2656, -194): UNCLASSIFIED — needs review
- `b310` (c16_9, 10.5x10.7 m, 4F) @ (2646, -188): UNCLASSIFIED — needs review
- `b313` (c16_9, 7.3x6.0 m, 5F) @ (2643, -181): UNCLASSIFIED — needs review
- `b414` (c16_9, 3.4x4.4 m, 4F) @ (2796, -270): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b426` (c16_9, 6.3x15.1 m, 3F) @ (2758, -285): UNCLASSIFIED — needs review
- `b434` (c16_9, 6.5x10.2 m, 4F) @ (2796, -328): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b442` (c16_9, 8.6x7.3 m, 3F) @ (2766, -152): UNCLASSIFIED — needs review
- `b448` (c16_9, 4.1x4.3 m, 5F) @ (2732, -113): UNCLASSIFIED — needs review
- `b83` (c16_10, 6.0x7.0 m, 4F) @ (2430, 212): UNCLASSIFIED — needs review
- `b96` (c16_10, 3.1x4.5 m, 4F) @ (2409, 208): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b97` (c16_10, 3.7x5.3 m, 4F) @ (2410, 214): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b120` (c16_10, 7.4x6.2 m, 3F) @ (2416, 395): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b221` (c16_10, 4.2x5.1 m, 3F) @ (2596, 319): UNCLASSIFIED — needs review
- `b235` (c16_10, 5.0x4.1 m, 3F) @ (2623, 324): UNCLASSIFIED — needs review
- `b245` (c16_10, 4.7x4.2 m, 3F) @ (2609, 335): UNCLASSIFIED — needs review
- `b252` (c16_10, 4.7x4.9 m, 5F) @ (2589, 286): UNCLASSIFIED — needs review
- `b266` (c16_10, 7.1x3.7 m, 4F) @ (2642, 292): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b299` (c16_10, 5.8x4.2 m, 3F) @ (2734, 398): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b395` (c16_10, 5.6x4.7 m, 3F) @ (2643, 63): UNCLASSIFIED — needs review
- `b402` (c16_10, 5.6x4.2 m, 4F) @ (2672, 146): UNCLASSIFIED — needs review
- `b427` (c16_10, 4.2x4.1 m, 3F) @ (2703, 95): UNCLASSIFIED — needs review
- `b531` (c16_10, 3.0x6.9 m, 4F) @ (2591, 226): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b563` (c16_10, 4.4x11.5 m, 4F) @ (2542, 127): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b564` (c16_10, 4.4x3.6 m, 3F) @ (2537, 124): UNCLASSIFIED — needs review
- `b593` (c16_10, 3.9x8.3 m, 5F) @ (2514, 217): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b595` (c16_10, 6.2x6.8 m, 3F) @ (2524, 224): UNCLASSIFIED — needs review
- `b606` (c16_10, 5.0x6.6 m, 3F) @ (2494, 221): UNCLASSIFIED — needs review
- `b666` (c15_9, 4.4x7.3 m, 3F) @ (2422, 16): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b686` (c16_10, 4.6x7.0 m, 5F) @ (2735, 58): UNCLASSIFIED — needs review
- `b37` (?, 5.8x6.2 m, 5F) @ (2639, 754): UNCLASSIFIED — needs review
- `b64` (?, 2.6x5.0 m, 4F) @ (2666, 678): UNCLASSIFIED — needs review
- `b133` (?, 6.3x4.4 m, 4F) @ (2564, 731): UNCLASSIFIED — needs review
- `b138` (?, 4.0x6.4 m, 5F) @ (2575, 757): UNCLASSIFIED — needs review
- `b144` (?, 6.1x2.8 m, 5F) @ (2544, 726): UNCLASSIFIED — needs review
- `b162` (?, 4.4x5.0 m, 4F) @ (2545, 667): UNCLASSIFIED — needs review
- `b165` (?, 8.1x13.6 m, 3F) @ (2528, 643): UNCLASSIFIED — needs review
- `b194` (?, 7.6x3.5 m, 4F) @ (2499, 796): UNCLASSIFIED — needs review
- `b207` (?, 6.0x3.0 m, 3F) @ (2533, 741): UNCLASSIFIED — needs review
- `b229` (?, 8.4x7.2 m, 3F) @ (2426, 773): UNCLASSIFIED — needs review
- `b233` (?, 7.1x6.5 m, 4F) @ (2436, 773): UNCLASSIFIED — needs review
- `b245` (?, 10.7x6.7 m, 4F) @ (2464, 773): UNCLASSIFIED — needs review
- `b246` (?, 7.6x3.5 m, 4F) @ (2490, 797): UNCLASSIFIED — needs review
- `b251` (?, 4.9x4.2 m, 3F) @ (2449, 740): UNCLASSIFIED — needs review
- `b257` (?, 4.0x7.9 m, 5F) @ (2434, 737): UNCLASSIFIED — needs review
- `b308` (?, 8.6x10.1 m, 3F) @ (2411, 604): UNCLASSIFIED — needs review
- `b347` (?, 4.4x4.6 m, 4F) @ (2432, 539): UNCLASSIFIED — needs review
- `b363` (?, 8.7x7.8 m, 3F) @ (2459, 531): UNCLASSIFIED — needs review
- `b367` (?, 4.4x5.1 m, 3F) @ (2461, 554): UNCLASSIFIED — needs review
- `b463` (?, 3.4x7.0 m, 3F) @ (2492, 435): UNCLASSIFIED — needs review
- `b504` (?, 5.5x6.1 m, 3F) @ (2548, 520): UNCLASSIFIED — needs review
- `b556` (?, 6.6x7.1 m, 4F) @ (2687, 552): UNCLASSIFIED — needs review
- `b561` (?, 5.4x6.0 m, 4F) @ (2653, 497): UNCLASSIFIED — needs review
- `b594` (?, 3.0x6.9 m, 4F) @ (2605, 483): UNCLASSIFIED — needs review
- `b672` (?, 7.4x4.7 m, 3F) @ (2761, 471): UNCLASSIFIED — needs review
- `b677` (?, 4.1x6.2 m, 3F) @ (2749, 461): UNCLASSIFIED — needs review
- `b740` (?, 5.3x5.7 m, 3F) @ (2783, 538): UNCLASSIFIED — needs review
- `b748` (?, 6.7x4.3 m, 3F) @ (2789, 578): UNCLASSIFIED — needs review
- `b769` (?, 7.3x5.6 m, 4F) @ (2728, 547): UNCLASSIFIED — needs review
- `b781` (?, 5.5x5.0 m, 3F) @ (2763, 606): UNCLASSIFIED — needs review
- `b785` (?, 5.2x6.4 m, 3F) @ (2760, 578): UNCLASSIFIED — needs review
- `b789` (?, 4.8x6.7 m, 5F) @ (2794, 627): UNCLASSIFIED — needs review
- `b825` (?, 5.3x5.7 m, 4F) @ (2706, 551): UNCLASSIFIED — needs review
- `b838` (?, 5.8x5.3 m, 4F) @ (2693, 591): UNCLASSIFIED — needs review
- `b850` (?, 5.3x2.6 m, 5F) @ (2695, 631): UNCLASSIFIED — needs review
- `b952` (?, 5.7x4.2 m, 3F) @ (2714, 792): UNCLASSIFIED — needs review
</details>


---

## Part 5 — Work Order 11 Rebuild Record (`part5/w11`)

### Look Bible & Sub-District Material Palette
To break the uniform bare-dirt look of V0.21 and give each precinct of **Z16 (Bani Park & Subhash Chowk)** its own GTA-6-grade material identity:
- **Bani Park Colonial Quarter & Civil Lines (`c12_9`, `c12_10`, `c13_9`, `c13_10`, `c14_9`, `c15_9`):** Chuna-white & ivory lime plaster (`theme/plaster_chuna_fresh`, `theme/plaster_chuna_aged`), Mangalore terracotta roofs (`theme/roof_mangalore_aged`), dark wrought-iron cresting (`theme/metal_wrought_iron_dark`), Kota-stone plinths & driveway aprons (`theme/stone_kota_green_worn`), manicured bungalow garden lawns (`garden_verge`), and magenta bougainvillea planters.
- **Pondrik Park & Baradari (`c12_11`):** Heritage deep-green wrought-iron perimeter railings with brass spear finials, lush turf lawn override (`park_lawn`), terracotta-edged garden quadrants, cast-iron park benches, and twin-globe heritage streetlamps.
- **Subhash Chowk & Moti Katla Bazaar (`c13_11`, `c14_10`, `c14_11`, `c15_10`, `c15_11`):** Jaipur-pink gerua facades (`theme/plaster_jaipur_pink_fresh`) with white Rajput border trim (`theme/plaster_lime_white_fresh`), Kota-stone pedestrian plaza aprons (`kota_stone` & `sandstone_cobble`), ceremonial Jaipur-pink entrance archways, octagonal sandstone chhatri corner kiosks, colonnaded arcade shophouses, Jaipur chai dhabas with striped awnings, overhead Diwali-amber festive string lights, pushcarts (chaat, bangle, fruit, veg), commercial signage, micro-detail entrance bundles, and parked autos/scooters.
- **Eastern Aravalli Foothills (`c16_9`, `c16_10`, `c16_11`):** Battered rubble-masonry sandstone retaining walls (`theme/stone_sandstone_grey_raw`, `theme/ground_sandstone_cobble`) contour-aligned along steep slopes (`>= 4.5%` roadside and `>= 7.5%` hillside grid), terraced Kota aprons, and laterite stone ground override (`laterite_stone`).

### What Was Rebuilt & Added
- **14 new PBR-textured `handmade_p5w11` recipes** (V0.21 Recipe v2 schema, full LOD0/LOD1/LOD2, `qa_objects.py` **14/14 PASS, 0 errors, 0 warnings**).
- **20 `handmade_z16` recipes upgraded** with warm night window emissives and in-bbox `anchors.lightEmit` (**20/20 PASS, 0 errors, 0 warnings**).
- **22,484 total placements** across all 15 chunks (**+4,454 new high-craft additions**: 3,585 `handmade_p5w11`, 300 `market`, 268 `vehicles`, 123 `micro_details`, 95 `signage`, 80 `vegetation`, 3 `street`), **0 QA errors** (`qa_zones.py` down from 2,080 errors to 0).
- **Front B (Ground War):** Road center burial cut from **115 -> 1 (0.015%)**, wholly buried roads **31 -> 0 (0.000%)**, roots buried **659 -> 2 (0.013%)**, buildings buried **465 -> 1 (0.012%)**, plus 6 `groundOverrides` in `z16/zone.json` and curated `z_vibes` in `c12_11` and `c13_11`.
- **Front C (Native Vision Proof):** **150/150 distinct WebGL 3D frames** (10 per chunk across day/golden/night, street/oblique/aerial) + **10/10 BEFORE/AFTER hero pairs** inspected via native vision and logged 1-to-1 in `fleet/part5/w11/vision-ledger.jsonl` (16 initial edge-void/wall-clip camera frames caught, re-shot from open road centerlines, and verified PASS).

### V2 Quality Overhaul (`e7dc2a8`)
- Upgraded all 18 `handmade_z16` building recipes with Kota plinths, mid-floor cornices, chhajja sunshades, and rooftop water tanks (**20/20 PASS, 0 errors**).
- Expanded territory to **26,561 placements (+8,183 new additions)** including **2,364 Kota/paver footpaths & Jaipur kerbs** and **982 mature Jaipur shade trees** (`neem`, `gulmohar`, `amaltas`, `peepal`, `ashoka`), with **`qa_zones.py --zone z16` = 0 errors** and refreshed **150/150 native-vision proof**.
