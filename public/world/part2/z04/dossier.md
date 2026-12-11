# PART 2 DOSSIER — Zone Z04: Amber & Northeast Ridge Wilds (GTA-6 1:1 Architectural Edition)

> **Zone ID:** `z04` | **Bounds:** `rect [14, 0, 19, 2]` (X: 1600..4000 m, Z: -4000..-2800 m) | **Chunks:** 18
> **Landmarks:** Kanak Vrindavan Garden (`c14_1`, 1678.6, -3366.5), Nahargarh Biological Park (`c15_0`, 2162.4, -3995.0)
> **Real Arteries:** Amer Road (`c14_0`), Lake Road / Lake Road Jal Mahal (`c14_2`), Jamwa Ramgarh Road / SH-55 (`c19_0`, `c19_1`, `c19_2`)
> **Architecture Standard:** Full 3D multi-wall enclosed buildings, declared multi-storey stacks, parapets/coping, doors/shop shutters, windows/jharokhas/balconies, walk-in shop & temple interiors, rooftop tanks/chhatris, power infra, micro-details, and layered Aravalli forest/quarries.



## c14_1

**Hero Kanak Vrindavan Valley, Shri Govind Deoji Temple Parisar & Amer Pass Precinct (X: 1600..2000, Z: -3600..-3200, elev 26.8–90.2 m)**

### Architectural Transformation Summary
- **Total Placements:** `2,517` (upgraded from `200` sparse single-wall slabs; `216` unique verified catalog refs across `17` families).
- **Hard QA Gate Result (`tools/part2/qa_zones.py` on `z04`):** **0 errors, 0 warnings, 0 cross-chunk overlaps**.
  - **G1 Catalog:** 100% of refs and variant names verified against `public/assets/objects/index.json` and `catalog/<cat>/<ref>.json`.
  - **G2 Building Coverage:** **100.0% (`81/81`)** procedural footprints replaced with enclosed multi-part 3D architecture (`0` demolitions, `0` lone slabs).
  - **G3 Physical Integrity:** `0` world AABB overlaps `> 2 cm` (internal or cross-chunk against `c14_0`, `c14_2`, `c15_1`); every `pos[1]` ground-snapped to `hf.heightAt(x, z)` or cleanly stacked within `5 cm` via `sits_on` / declared `walls_gates` stacks; all scales in `[0.85, 1.15]`; non-road placements held `>= 4 m` inside `X=2000`, `Z=-3600`, `Z=-3200`.
  - **G4 Road Coverage:** **100% (`86/86` samples within `8 m`)** across all 11 procedural roads (`rd0..rd10`), keeping north seam segments `>= 9 m` inside `Z=-3600` to respect `c14_0`'s south seam ownership while anchoring west seam connections along `X=1600`.
  - **G6 Handmade-ness:** **0 warnings** (`0` G6a repetition clusters, `0` G6b consecutive variant runs, `0` G6c grid-snap columns).

### 1. Hero Landmark: Kanak Vrindavan Garden & Shri Govind Deoji Temple (`407` dedicated placements; `b7` + entry plaza)
- **Central Parikrama Terrace (`1678.6, -3366.5`):** Anchored by `heritage.water.fountain.lotus.a` (`makrana_white`) ringed by `heritage.haveli.court.floor.a` sandstone paving bays, four cardinal axial water canals built from `heritage.water.kund.wall.a`, `heritage.water.kund.spout.gomukh.a`, `heritage.water.baoli.steps.straight.a`, `heritage.water.baoli.landing.a`, and `heritage.water.jalmahal.balustrade.a`, bordered by alternating Kota and red-oxide promenades.
- **8 Carved Chhatris & Baradaris:** Four inner terrace corners (`heritage.chhatri.jali.oct.a`, `heritage.chhatri.baradari.a`, `heritage.chhatri.garden.a`, `heritage.chhatri.mandap.open.a`) and four outer axial vista termini (`heritage.chhatri.dome8.a`, `heritage.chhatri.dome8.b`, `heritage.chhatri.mandap.open.b`, `heritage.chhatri.dome4.a`), reinforced by four `heritage.water.baoli.corner.tower.a` outer bastion turrets and a lower southern stepwell terrace (`heritage.water.baoli.steps.criss.a`, `heritage.water.ghat.platform.a`, `heritage.water.ghat.chhatri.a`, `heritage.water.well.covered.a`).
- **Shri Govind Deoji Temple Parisar (`1704.5, -3347.5`):** Complete multi-piece Nagara-Rajput sanctuary comprising `heritage.temple.jagati.plinth.a` + `jagati.steps.a`, `heritage.temple.shikhara.grand.a`, `heritage.temple.garbhagriha.door.a`, `heritage.temple.mandapa.pillars8.a`, flanking Radha-Krishna and Hanuman subsidiary shrines (`shrine.small.a/b`), `torana.grand.a`, `dhwaja.stambha.a`, paired `deep.stambh.a` lamp pillars, `bell.frame.a`, `nandi.mandap.a`, pradakshina railings (`railing.jali.a`, `railing.chain.a`, `pradakshina.straight.a`), cusped arch colonnades (`heritage.arch.cusped.*`), and `heritage.haveli.facade.mirror.a` courtyard galleries. The walk-in mandapa and sanctum apron are furnished with five-tier brass deepstambhs (`decor.diya.deepstambh_five_tier`), `akhand_jyoti`, `brass_peacock`, `festive_tray_five`, `panch_aarti`, Rajasthani pillar floor lamps, and mango/teak devotee benches.
- **8 Geometric Mughal-Rajput Parterres:** Four inner quadrants, three outer hillside quadrants, and the lower southern valley lawn framed by trimmed `vegetation.hedge.*` borders, topiary spheres/cubes, circular rose/marigold medallions, `vegetation.flowerbed.palace_sandstone_2m` / `marigold_2m` / `rose_2m` / `hibiscus_bed_2m` / `canna_lily_2m`, formal amaltas/arjuna/neem avenues, `vegetation.bougainvillea.arch_trellis` walkways, sandstone/jali garden pergolas, cast-iron benches (`street.bench.castiron.garden.*`), and heritage park/chhatri/bollard lanterns.
- **Perimeter, Pol Gateway & Tourist Forecourt:** Sandstone ashlar walls (`walls_gates.wall.sandstone_ashlar.*`) crowned with stacked crenellated Jaipur coping (`walls_gates.coping.crenellated_jaipur.3m` / `stone_slab.3m`), a carved `heritage.haveli.doorway.pol.a` west gateway with flanking `heritage.chhatri.garden.bench.a` alcoves, tourist parking bay with CNG autos, e-rickshaws, and an Ambassador cab, plus masala chai, marigold garland, lac-bangle, coconut, and kulfi stalls with striped awnings and marble prasad counter.

### 2. Full 3D Multi-Part Replacement of All 80 Other Procedural Buildings (`1,769` placements)
- **69 Multi-Storey Havelis & Amer Pass Bazaar Frontages (`b0..b6`, `b8..b69`):** Each footprint is analyzed to its oriented bounding box and enclosed on all four elevations using 15 distinct `walls_gates.wall.*` masonry recipes (`pink_fresh`, `sandstone_ashlar`, `lime_white`, `brick_painted`, `brick_red`, `mixed_patch`) with clean corner clearance, declared vertical upper-storey stacks (`f=2..3`), and stacked parapet coping (`crenellated_jaipur`, `stone_slab`, `terracotta_budaperk`, `brick_on_edge`). Ground-floor openings feature real `market.shop.shutter.open/half.a` or carved `doors.panel.arched.*` doorways, proud street-facing `windows.jharokha.*` / `windows.arch.*` / `soft_cloth.awning.*` projections, courtyard stair-mumtys (`rooftop.structure.mumty.*`), and **walk-in interiors** (wood/marble counters, glass display cabinets, shop stools, verandah benches, and Rajasthani floor lamps).
- **10 Valley Compound Boundary Walls (`b70..b79`):** Replaced with terrain-following sandstone and painted-brick ashlar runs topped with heritage coping, clipped cleanly inside `c14_1` border buffers.
- **Hillside Shrine (`b80` at `1690.0, -3560.0`):** Composed as a four-pillared sandstone chhatri (`heritage.chhatri.dome4.a`) with a flanking `deep.stambh.b` lamp pillar and marigold offering bed.

### 3. Kanak Ghati Forested Slopes & Amer Pass Street Life (`257` + `84` placements)
- **Aravalli Valley Canopy (`242` `tr*` placements):** Ground-truth `tr` coordinates populated with diverse neem, arjuna, amaltas, peepal, gulmohar, and sprawling bougainvillea canopies across the surrounding Kanak Ghati slopes while keeping the formal Charbagh parterres unobstructed.
- **Roads, Streetlights & Civic Props:** All `11` roads (`rd0..rd10`, `79` road modules), all `5` heritage streetlights (`sl0..sl4`), PCC/steel power poles, parked commuter vehicles, bazaar postboxes/drains (`micro_details.bundle.*`), and dhaba/juice/e-Mitra signage along Amer Pass.




# Zone Z04 — Subagent 2 GTA-6 1:1 Jaipur Master Dossier (`c14_0` & `c14_2`)

## c14_0
- **Geography & Elevation:** Kanak Ghati pass along Historic Amer Road (`X: 1600..2000, Z: -4000..-3600`), climbing steeply from the 34.6 m valley floor to 120.2 m Aravalli quartzite ridges beneath Jaigarh Fort.
- **Scale & Composition:** **1,266 placements** across 18 catalog families (`walls_gates`: 637, `vegetation`: 382, `roads`: 41, `micro_details`: 30, `furniture`: 27, `heritage`: 26, `lights`: 21, `doors`: 19, `windows`: 17, `market`: 16, `rooftop`: 16, `decor`: 9, `signage`: 7, `vehicles`: 7, `soft_cloth`: 4, `power_infra`: 3, `stairs_balconies`: 2, `street`: 2).
- **100% Building Coverage (`25/25`, `b0..b24`):** Every foothill shop, dhaba, artisan workshop, and heritage haveli was rebuilt from lone placeholder panels into a full four-wall enclosed 3D masonry structure with declared second-floor stacks (`is_declared_stack` compliant), crenellated Jaipur and sandstone parapet copings, recessed doorway and shop-shutter gaps, arched Rajasthani windows/jharokhas, projecting balconies, striped bazaar awnings, and rooftop water tanks or chhatris.
- **Walk-In Interiors & Landmarks:** Tourist-facing craft emporiums (`b0`, `b1`, `b3`, `b14`), the 20x15 m historic Amer Road traveller serai (`b11`, anchored by a central baradari and enclosed stone courtyard), the Kanak Ghati roadside masala-chai dhaba (`b13`), the wayside Hanuman shrine compound (`b15`, with temple bell frame and sandstone deep-stambh), the fortified Kanak Ghati pass gatehouse (`b20`), and the 87 m Aravalli sandstone garden boundary wall (`b24`) feature walk-in marble/wooden counters, brassware and carpet display racks, Jaipur-painted cafe tables and chairs, brass diyas, and shop signage.
- **Amer Road Corridor & Border Stitching (`59/59` = 100% G4):** `rd0` stitches within 1.5 m of the `Z=-3600` internal seam into `c14_1`; `rd1` (Historic Amer Road) stitches within 1.5 m of `X=1600` (`z03`) and `Z=-4000` (northern map edge); `rd2` (East Pass service lane) tracks the eastern foothill toe north to `Z=-3995.8`. Five multi-segment dry-stone retaining wall runs stabilize the steep cliff shoulders along `rd1` and `rd2`.
- **Steep Aravalli Dry-Deciduous Forest & Street Life:** Honors **266 of 348** procedural `tr` coordinates with a multi-species canopy (`kikar`, `neem`, `peepal`, `arjuna`, `sheesham`, `amaltas`, `gulmohar`) layered over thorny `ber`, `lantana`, desert `agave`, and weathered quartzite crags (`boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`). All 11 procedural streetlamps (`sl0..sl10`) plus 9 additional heritage lamps, parked CNG autos, Ambassador cabs, e-rickshaws, scooters, highway milestones, utility pole bundles, and roadside shrines complete the mountain pass.

## c14_2
- **Waterfront Setting & Embankment:** Man Sagar Lake northern shoreline and the iconic **Jal Mahal Ki Paal** promenade (`X: 1600..2000, Z: -3200..-2800`), gently terraced between 26.0 m waterline and 33.3 m embankment crest.
- **Density & Asset Mix:** **758 placements** spanning 17 families (`heritage`: 245, `walls_gates`: 210, `vegetation`: 151, `roads`: 42, `market`: 30, `lights`: 19, `street`: 14, `micro_details`: 13, `vehicles`: 11, `furniture`: 5, `signage`: 5, `doors`: 3, `rooftop`: 3, `windows`: 2, `decor`: 2, `power_infra`: 2, `soft_cloth`: 1).
- **Complete Footprint Replacement (`59/59`, `b0..b58`):** Lakeside shop-houses and cafes (`b0..b4`)—headlined by the 29x31 m Grand Jal Mahal Handicraft Emporium & Cafe Court (`b3`, combining an enclosed multi-storey pink-plaster perimeter, grand sandstone pol gateway, central baradari pavilion, marble/brass/carpet sales bays, and cane-chair courtyard seating)—are rebuilt as enclosed 3D structures with walk-in interiors, shutters, awnings, and rooftop chhatris/tanks. Long retaining walls (`b5..b6`) frame the embankment verge.
- **Continuous Jal Mahal Ki Paal Promenade (`b7..b58`):** All 48 stepped west-shore and north-shore embankment tiers (`b7..b54`) are composed as continuous multi-segment sandstone balustrades, stepped ghat stairs, corner landings, arched Jal Mahal bays, lake piers, and aarti poles, punctuated by four landmark lakeside viewing chhatris (`b55..b58`: Jal Mahal corner chhatri, garden chhatri, ghat chhatri, and octagonal jali chhatri). Easternmost tiers (`b52..b54`) stay strictly west of `X=1995.5` for clean internal border clearance.
- **Sankat Mochan Hanuman Shrine & Bazaar Vibrancy:** A dedicated roadside Sankat Mochan Hanuman temple enclave on the north embankment pairs a Jaipur-pink shrine with a saffron-pennant dhwaja stambha, oil-lamp deep-stambh, bell frame, brass diya tray, and devotee bench. Heritage `jalmahal` lamp posts, 14 cast-iron lake-facing garden benches, 30 kulhad-chai/bhel/kulfi/bangle/handicraft carts and displays, parked JCTSL/mini-tourist buses, CNG autos, e-rickshaws, scooters, power feeders, and bus-stop signage animate Lake Road.
- **Lake Road Network & Shoreline Flora (`90/90` = 100% G4):** `rd0` terminates 1.6 m from `Z=-2800` into `z08`; `rd1`, `rd2`, and `rd4` terminate within 1.9 m of `X=1600` into `z03`; `rd6` terminates 1.5 m from `X=2000` into `c15_2`. All `c14_2` roads stay at or south of `Z=-3190.4` (>= 9 m south of `Z=-3200`, respecting Subagent 1's seam). Forty-nine procedural `tr` shade trees (`gulmohar`, `amaltas`, `neem`, `peepal`, `arjuna`, `sheesham`, `kikar`) mingle with 102 bougainvillea, lantana, agave, and shoreline sandstone boulders.




# Zone Z04 GTA-6 1:1 Master Dossier — Subagent 3 (`c15_0`, `c15_1`, `c15_2`)

## c15_0

Nahargarh Biological Park anchors the northern Aravalli basin (`X: 2000..2400`, `Z: -4000..-3600`, elevation `36.7–101.4 m`) with **957 handcrafted placements** and zero procedural buildings or roads. True to the 2016 biological reserve's open-sanctuary philosophy, zero zoo cages appear anywhere in the chunk.

- **Park Entry & Safari Hub (`2162.4, -3995.0` and northern trailhead):** Framed by carved sandstone haveli-arch and lotus-finial gate pillars (`walls_gates.pillar.sandstone_carved.*`, `walls_gates.pillar.masonry_square.rubble_220`), an ajar steel bar vehicle gateway (`walls_gates.gate.steel_double_bars.w300_ajar`), a ranger service sliding gate, and flanking dry-stone wing walls. Inside the arrival court sit a full 4-sided enclosed stone-rubble Ticket & Ranger Check-in Booth, a weathered-pink Eco-Interpretation & Forest Guard Office, four shaded waiting/boarding shelters (`street.shelter.waitingshed.*`, `street.shelter.autostand.d`), a 10-vehicle fleet of parked electric safari e-rickshaws and heritage golfcarts (`vehicles.erickshaw.*`, `vehicles.golfcart.heritage.a`) plus patrol jeeps (`vehicles.car.jeep.*`), eco-tourism species/silence boards (`signage.biz.directory.a`, `signage.reg.street.heritage.a`, `signage.reg.traffic.*`), stone/timber benches, PHED handpumps, solar park bollards (`lights.wall.bollard.solar.a`, `lights.post.heritage.park.a`), and litter drums.
- **Four Open Naturalistic Wildlife Enclosures:** Sweeping curved perimeters of `walls_gates.fence.chainlink_mesh.barbed_top_3m`, `chainlink_mesh.3m`, `tall_240_3m`, and `walls_gates.wall.stone_rubble.*` (in `pvc_green`, `galvanized_silver`, `aravalli_buff`, `grey_quartzite`) contour the ravines to define the Asiatic Lion Ravine (NE basin), Bengal Tiger Gorge (SE valley), Sloth Bear Scree Slope (west hills), and Spotted Deer Meadow (SW clearing). Four shaded safari viewing overlooks and four natural boulder-rimmed watering holes punctuate the winding patrol corridor.
- **Layered Aravalli Dry-Deciduous Forest:** **277** varied canopy trees and deadwood logs (`kikar`, `neem`, `peepal`, `sheesham`, `arjuna`, `amaltas`, `date_palm`, `broken.fallen_log_a`, `hollow_stump`), **145** thorny understory shrubs and succulents (`bush.ber_thorny`, `lantana`, `agave`, `aloe`, `grass`, `weed`), and **131** quartzite crags and den boulders (`boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`) blanket the slopes and ravines.

## c15_1

Kanak Ghati Eastern Flank (`X: 2000..2400`, `Z: -3600..-3200`, elevation `26.0–105.2 m`) transitions from steep western Aravalli woodland down to the southeastern foothill cove with **405 handcrafted placements**, **100% building coverage (`11/11`)**, and **100% road coverage (`15/15`)**.

- **Eleven Full 3D Enclosed Foothill Structures (`b0..b10`):** Clustered along the sheltered cove edge (`X: 2288..2378`, `Z: -3364..-3208`), every procedural footprint is rebuilt as a complete four-walled masonry compound—mixing Aravalli stone-rubble forest-guard checkposts, weathered Jaipur-pink caretaker quarters, lime-washed hill-edge farmhouses, and kiln-brick nursery sheds. Taller footprints (`h >= 300`) carry declared second-storey wall stacks topped with parapet coping, paired with arched timber/flush doors, casement/jharokha windows, ground-snapped Sintex water tanks, flanking dry-stone yard walls, rural solar lamps, parked forest jeeps/tractors/two-wheelers, and `micro_details.ground.*` drainage and curb fixtures.
- **Foothill Road Spine (`rd0`):** Fifteen non-overlapping single-lane patched and gravel-shoulder segments (`roads.seg.1l_*`) follow the real centerline from `(2285.9, -3200.0)` eastward across the `X=2400` seam (cleanly clear of `c16_1` at `2409.9, -3251.1`), flanked by PCC power poles and sodium/solar road lamps.
- **Hillside Canopy & Quartzite Scree:** **130** foothill trees honoring the `tr` woodland core plus western-ridge fill, **76** thorny ber/lantana/agave understory clumps (kept above `27.2 m` dry ground clear of the cove water), and **54** quartzite crags and retaining boulders anchor the 105 m slope.

## c15_2

Man Sagar Lake Northeast Embankment (`X: 2000..2400`, `Z: -3200..-2800`, elevation `26.0–41.8 m`) pairs the curved Jal Mahal Ki Paal lakeside promenade with active roadside dhabas, a devotional shrine, and dry foothill slopes across **476 handcrafted placements**, **100% building coverage (`25/25`)**, and **100% road coverage (`34/34`)**.

- **Twenty-Five Full 3D Enclosed Embankment Buildings (`b0..b24`):** Staggered cleanly along the northern shore strip (`X: 2010..2288`, `Z: -3192..-3118`) to prevent overlap across tight terraced bands, all 25 footprints are realized as four-sided masonry dhabas, handicraft stalls, watch-houses, and lakefront plots with declared second-floor stacks where warranted, parapet coping, timber doorways, jharokha/casement windows, rooftop water tanks, and dhaba frontage sets (wooden/steel service counters, LPG gas stoves, jute-rope charpais, and menu boards).
- **Lakeside Balustrades, Ghats & Roadside Hanuman Shrine:** Carved sandstone `heritage.water.jalmahal.balustrade.a`, `ghat.steps.*`, three waterside `ghat.chhatri.a` pavilions, stone bollards, and `lights.post.heritage.jalmahal.a` lamps trace the entire shoreline curve facing Man Sagar Lake. Near `(2182.0, -3118.5)`, a dedicated roadside Hanuman shrine combines `heritage.temple.shrine.small.a`, `deep.stambh.b`, `bell.frame.a`, `dhwaja.stambha.a`, `street.misc.shrine.c`, and a sacred `peepal.sacred_hero` tree.
- **Embankment Road Seam & Street Life (`rd0`):** Thirty-two carriageway modules cover all `34/34` polyline samples while staying `>= 9 m` east of `X=2000` (yielding the west seam to Cluster A's `c14_2` segment at `1998.5, -3153.0`) and stitching north into `c15_1` at `(2285.9, -3200.0)`. Parked CNG autos, e-rickshaws, goods trucks, chaat/bangle/juice carts, PHED handpumps, PCC poles, **52** avenue/slope trees, **62** flowering oleander/marigold/scrub accents, and **36** sandstone boulders complete the waterfront strip.




# Zone Z04 GTA-6 1:1 Upgrade Dossier — Subagent 4 (High Aravalli Ridge & Quarry Track)

## c16_0

High Aravalli wild ridge crest climbing from 38.0 m at the southwestern valley toe to the 165.1 m quartzite summit shoulder near X=2742, Z=-3778. Zero procedural buildings or roadways exist here, so the entire 400x400 m alpine sector was sculpted as an untamed Kachhwaha frontier skyline with 422 placements.

- **Hilltop Watch-Bastion & Chhatri Ruin:** Crowned the 164 m eastern crest with a cylindrical sandstone watch-bastion (`heritage.fort.bastion.round.full.a`), a four-pillared weathered watch-chhatri (`heritage.chhatri.dome4.b`), a crumbled square flank bastion, a collapsed lookout turret, a bronze signal cannon oriented toward Jal Mahal, a sentry box, crenellated merlon parapets, and twelve broken-gap and crumbled dry-stone defensive breastworks. Old dressed-stone flights (`heritage.temple.jagati.steps.a/b`) and stacked quartzite cairns trace the mule-track ascent down the southwestern spur.
- **Aravalli Mountain Woodland:** Honored the procedural tree scatter (`tr0..tr166`) and expanded the canopy across high gullies with kikar (`crooked`, `dry_scrub`, `mature_wide`, `umbrella`), gnarled neem, buttressed arjuna, crooked sheesham, and sun-bleached dead/snapped snags on exposed crests above 130 m.
- **Scrub & Quartzite Outcrops:** Layered over ninety arid understorey shrubs (`ber_thorny`, `thorny_scrub`, `lantana`, `agave`, `aloe`, `cactus`) and nearly a hundred Aravalli quartzite crags, hillocks, split boulders, and rubble piles across the steep escarpments.

## c16_1

Quarry-access foothill track and scarred quartzite rock-cut descending from 138.3 m in the northeast to 26.0 m along the northern Man Sagar embankment. Rebuilt from 47 sparse markers to 372 placements covering 100% of procedural buildings (`b0..b2`), 100% of `rd0` roadway samples (16/16), and all four procedural trees (`tr0..tr3`).

- **Quarry Main Office Compound (`b0` at 2523.2, -3330.8):** Full four-sided two-storey enclosed stone-rubble, precast-RCC, and kiln-brick headquarters with pressed-steel double doors, grilled casement windows, cracked lime-terrace roof, overhead 2000L Sintex tank, dust-coated solar PV array, interior clerk ledger desks, folding metal chair, slotted dispatch rack, three-phase meter, CCTV bullet camera, perimeter boundary walls, industrial sliding gate, H-pole transformer, stacked Portland cement bags, and a loaded tipper truck plus supervisor pickup.
- **Stone-Cutter Workshop Shed (`b1` at 2519.9, -3346.5):** Enclosed rubble-and-brick work shed capped with rusted corrugated tin sheets, rolling garage shutter, rusted casement windows, 1000L saw-coolant tank, timber dressing bench, tool racks, oil drums, caged floodlight mast, sand and gravel aggregate stockpiles, wheelbarrows, and a staged quarry fleet (JCB backhoe, tracked excavator, dusty tractor, and sand-loaded trolley).
- **Tool-Store & Lake-Edge Embankment (`b2` at 2476.0, -3205.0):** Continuous 40 m red-sandstone ashlar and rubble parapet honoring the historic lakeside embankment, backed by a four-sided galvanized-roof tool-store shed containing steel racks, lubricant drums, and spare cement sacks.
- **Scarred Rock Benches & Track:** Covered 100% of `rd0` while staying >=9 m east of X=2400 (yielding the west seam to Subagent 3), framed by rural solar lamps, yellow-black curve chevrons, guard stones, and nearly 150 layered quartzite quarry-cut boulders and dry scrub.

## c16_2

Eastern Man Sagar lake-edge hill-toe road hugging the shoreline between X=2519, Z=-3200 and the southern seam at X=2798.8, Z=-2800 (stitching cleanly within 2 m of `z08` `c16_3`). Upgraded from 85 placements to 366 dry-land placements strictly clear of the Man Sagar water polygon (`wa0`), achieving 100% building coverage (`b0..b5`) and 100% road coverage (`56/56`).

- **Roadside Chai Dhaba Hamlet (`b0`, `b1`, `b2` near 2753..2766, -2949..-2939):** Rebuilt `b0` as a two-storey weathered-pink roadside chai dhaba with fixed striped awning, patched tin roof, Sintex tank, interior tapri counter, simmering kettle stove, mango-wood plank tables, benches, chulha soot fixtures, outdoor A-frame menu board, LPG cylinder rack, cold-drink crates, and parked CNG auto-rickshaw and motorcycle. Paired with two-storey chuna-white caretaker quarters (`b1`, cot, bedside table, cane chair, tulsi planter, scooter) and a stone-and-brick storeroom annex (`b2`, grain sack pyramids, bakery crates, boundary wall, solar lamp).
- **Quarry Check-Post Outpost (`b3` at 2789.4, -2888.8):** Two-storey precast-RCC and brick royalty check-post positioned >=4 m inside the X=2800 eastern seam, fitted with steel door, grilled casements, rooftop tank, clerk desk, CCTV camera, yellow-black steel road barricades, STOP sign, solar floodlight, and queued goods truck and cargo auto.
- **Lakeside Shiva/Hanuman Shrine & Parapets (`b4`, `b5` at 2515..2548, -3198..-3164):** Honored the diagonal red-sandstone lakefront embankments with ashlar masonry runs, crowned at `b4` by a carved sandstone Shiva/Hanuman shrine, Nandi mandap, timber bell frame, deep-stambh, saffron dhwaja staff, marigold bed, and five-tier brass diya, and at `b5` by a weathered tin lake-patrol shelter and concrete viewing bench.
- **Hill-Toe Retaining Slope & Roadway:** Continuous 1-lane lakeside road deck (`56/56` samples) with dry-stone rockfall retaining walls, solar streetlights, state highway milestone, speed/cattle/speed-bump warning signs, and over 170 dry-land Aravalli boulders, thorny scrub, sarkanda reeds, and hardy kikar/neem trees.




## c17_0

**Wilderness & Quarry Character:** Chunk `c17_0` (X: 2800–3200 m, Z: -4000 to -3600 m; elevation 14.0–163.3 m, 394 placements) captures the dramatic northern cliff face of the Eastern Aravalli Quarry Spine, where an exposed quartzite summit ridge plunges nearly 150 vertical metres down to a scarred limestone extraction floor. Blasted sandstone benches step across the northeast escarpment while dry talus fans spill toward the valley apron along X=3150–3195 m.

### Quarry Scars, Infrastructure & Ridge Ecology

- **Stepped Quartzite Escarpment & Talus Floor (165 rock & spoil placements):** High-altitude crags (`vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`) anchor the 85–163 m southwest crest, stepping down through angular bench fractures (`boulder_angular`, `boulder_retaining`, `boulder_sandstone`) into lower-floor rubble heaps (`rubble_pile`, `stone_cluster`), bajri spoil mounds (`vegetation.mound.gravel_sand_mix`, `sand_med`, `red_earth_mound`), and crushed grit scatters (`vegetation.pebble.dusty_gravel`, `white_marble_chips`). Mineral finishes alternate organically across `aravalli_ochre`, `dusty_grey`, `iron_brown`, and `jaipur_pink_stone`.
- **Abandoned Extraction Infrastructure (93 placements):** Four weathered contour arcs of breached dry-stone retaining walls (`walls_gates.wall.stone_rubble.broken_gap`, `crumbled_top`, `sloped_site`, `stepped_down`, `h180_w3`; 39 segments) stabilize the upper and mid quarry benches, paired with 26 rusted barbed-wire boundary posts (`walls_gates.fence.barbed_wire.rusted_plot_3m`, `3m`, `2m`) delineating the blasting zone. Four derelict haulage and crushing pads—at the northeast track entrance `(3108, -3875)`, mid-bench shelf `(3035, -3725)`, southeast loading apron `(3138, -3665)`, and northern blasting ledge `(2968, -3888)`—feature 28 props including cement-bag barricades (`street.barrier.cementbag.a..f`), rusted PWD hazard barriers (`street.barrier.police.c/g/h`, `tire.b/c/f`, `water.d`), portable tripod/caged work lamps (`lights.work.tripod.*`, `gen.portable.a`, `floor.cage.a`, `post.flood.cage.a`), and corroded oil/cable drums (`street.waste.drum.*`, `kitchen_bath.util.drum_200l_weathered.a`).
- **Arid Crest Flora (136 placements):** All 52 procedural ridge trees (`tr0..tr51`) along the southwest shoulder are rendered as wind-twisted `kikar` (`crooked`, `dry_scrub`, `umbrella`, `roadside_low`) and `neem` (`gnarled`, `dry_sparse`, `young`), joined by 24 sun-bleached snags and broken logs (`dead.skeletal_a/b`, `snag_a/b`, `broken.snapped_a`, `fallen_log_a`) and 60 xerophytic shrubs (`bush.ber_thorny`, `bush.dry_winter`, `agave.large/flowering`, `aloe.clump/large`, `cactus.thor_cluster`, `grass.dry_patch`).

### Border Clearance (c17_0)

- Every AABB stays at least 4.0 m inside the western (`X=2800`), eastern (`X=3200`), and northern (`Z=-4000`) outer tile edges, while rocky ridge formations and sparse kikar scrub flow smoothly across `Z=-3600` into `c17_1` with zero overlaps.

---

## c17_1

**Woodland & Saddle Sanctuary Character:** Chunk `c17_1` (X: 2800–3200 m, Z: -3600 to -3200 m; elevation 21.7–151.8 m, 423 placements) forms the lush mid-elevation heart of the Aravalli spine, where dense dhok, kikar, neem, and sheesham forest cloaks the western and central ridges before opening onto abandoned dry-stone quarry terraces along the eastern drop. Tucked into a level 147 m wooded saddle sits a quiet hilltop folk shrine reachable by stone stepping slabs.

### Woodland Canopy, Hilltop Shrine & Mid-Slope Terraces

- **Secluded 147 m Saddle Folk Shrine (10 placements at X: 2905.2, Z: -3295.4):** Anchored on a flat natural crest (`max_diff_4m = 0.10 m`), a weathered `aged_ochre` stone platform (`heritage.temple.jagati.plinth.a`) supports a stacked `buff_sandstone` folk-deity temple (`heritage.temple.shrine.small.a`, ground-verified via exact plinth height registration). Carved approach steps (`jagati.steps.b`), a sandstone lamp pillar (`heritage.temple.deep.stambh.b`), an antique teak bell frame (`heritage.temple.bell.frame.a`), a vermilion-anointed Bhairav stone (`street.misc.shrine.c`), a devotees' cairn (`vegetation.rock.stacked_sacred`), twin stepping-stone trail slabs (`vegetation.rock.stepping_path`), and an overarching sacred peepal (`vegetation.tree.peepal.sacred_hero`) complete the hidden clearing.
- **Dense Mid-Slope Aravalli Forest (193 woodland trees & fallen timber):** Honoring 181/181 procedural woodland entries (`tr0..tr180`) with zero AABB collisions, the canopy blends `kikar` (`mature_wide`, `umbrella`, `crooked`, `dry_scrub`), `neem` (`mature`, `old_spreading`, `gnarled`), `peepal` (`mature`, `courtyard`, `young`), `sheesham` (`spreading`, `crooked`, `avenue`, `tall`), `arjuna` (`broad`, `buttressed`, `avenue`), golden-flowering `amaltas` (`mature`, `slender`, `park`), and ravine-hugging `date_palm` (`single`, `wild_short`, `tall_leaning`), enriched by 12 fallen trunks, uprooted stems, and hollow stumps (`broken.fallen_log_a`, `hollow_stump`, `uprooted`).
- **Understory Thickets & Eastern Quarry Benches (220 placements):** Eighty-five woodland shrubs (`bush.ber_thorny`, `lantana.sprawling/low/bank`, `bush.sprawling_thicket`, `bush.multi_clump`, `bush.dry_winter`, `agave`, `aloe`, `grass.tall_wild`) fill the forest floor. Along the steeper eastern slopes (`X: 2960–3192 m`), 95 quartzite outcrops (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_mossy`, `boulder_split_pair`, `boulder_retaining`, `rubble_pile`), 25 broken dry-stone terrace wall segments, and 15 weathered fence and drum remnants mark older hand-cut extraction ledges.

### Seam Continuity (c17_1)

- Forested western slopes maintain >=4.0 m AABB setback from `X=2800` and `X=3200`, while mid-elevation woodland and eastern quartzite benches bridge organically from `c17_0` southward into `c17_2`.

---

## c17_2

**Southern Extraction Ridge Character:** Chunk `c17_2` (X: 2800–3200 m, Z: -3200 to -2800 m; elevation 24.8–137.7 m, 386 placements) shifts back from woodland into heavy, sun-baked quarry extraction terraces and seasonal erosion gullies overlooking the eastern valley and the `z05` Eastern Hills & Agra Road wilds to the south.

### Extraction Terraces, Gully Check-Dams & Foothill Scrub

- **Heavy Quarry Extraction Ledges & Rubble Aprons (160 rock & spoil placements):** Steep southeast-facing cuts between 50 m and 138 m elevation are lined with 98 massive fractured blocks (`boulder_angular`, `boulder_split_pair`, `boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_retaining`), transitioning below 65 m into 62 angular rubble heaps (`rubble_pile`, `stone_cluster`, `stacked_border`), dry bajri/sand dumps (`vegetation.mound.sand_large`, `gravel_sand_mix`, `red_earth_mound`), and loose scree washes (`pebble.dusty_gravel`, `cobble_sand`).
- **Dry-Stone Check-Dams & Southern Warning Perimeter (75 placements):** Five stepped arcs of dry-stone gully check-dams (`walls_gates.wall.stone_rubble.h180_w3`, `stepped_down`, `stepped_up`, `sloped_site`, `crumbled_top`, `broken_gap`; 39 segments) arrest monsoon runoff down the eastern and western ravines. Along the southeast haulage ledges (`(3128, -3095)`, `(3142, -2950)`, `(3105, -2845)`) and western stone-dump apron (`(2892, -2945)`), 16 rusted barbed-wire fence segments and 20 weathered barriers, cement-bag stacks, oil drums, and portable work lamps warn trespassers off the active drop.
- **Foothill Kikar-Neem Groves & Arid Scrub (151 placements):** All 57 procedural southern-ridge trees (`tr0..tr56`) plus 26 additional foothill `kikar`, `neem`, `sheesham`, and dry snags frame the central spine and western slopes, underplanted with 68 dry scrub clusters (`ber_thorny`, `bush.dry_winter`, `thorny_scrub`, `sprawling_thicket`, `lantana.low`, `agave`, `aloe`, `cactus.thor_cluster`, `grass.dry_patch`) that feather smoothly toward the Agra Road foothills.

### Southern Z05 Handoff (c17_2)

- All placements observe a strict >=4.0 m AABB clearance north of `Z=-2800` (as well as inside `X=2800` and `X=3200`), preventing any cross-zone collision with `z05` (`c17_3`) while preserving continuous rocky ridge and scrub sightlines.




# Zone Z04 GTA-6 1:1 Upgrade Dossier — Subagent 6 (East Valley Quarry Yards, Thorn Forest & West SH-55 Village)

This dossier documents the full 3D GTA-6 1:1 rebuild of chunks `c18_0`, `c18_1`, and `c18_2` in Zone Z04 (`Amber & Northeast Ridge Wilds`), elevating the previous 303-placement pass to **2,161 verified placements** with zero QA errors and zero warnings across all gates (G0–G6).

## c18_0

- **Bounds & Topography**: X `3200..3600`, Z `-4000..-3600`, descending from Aravalli quartzite spurs at 22.2 m on the west down to a 4.5 m valley floor quarry bench near the eastern road corridor.
- **Quarry Density & Coverage**: Rebuilt from 50 to **384** placements, covering all 7 stone-yard buildings (`7/7`) and every road sample along `rd0` (`10/10`).
- **Full 3D Quarry-Edge Compounds (`b0..b6`)**: Every procedural footprint is reconstructed as an enclosed four-wall stone-yard office, aggregate crushing shed, or caretaker farmhouse using mixed `stone_rubble`, `mixed_patch`, `brick_red`, and `lime_white` masonry panels with corner AABB clearances. Multi-story structures (`b2`, `b6`) carry declared second-floor masonry stacks, parapet coping, casement windows, Sintex rooftop tanks, DTH dishes, and walk-in interior desks, chairs, steel Godrej almirahs, and battery inverters.
- **Perimeter Security & Weighbridge**: The active crushing yard around `b3..b5` is framed by rubble compound walls with glass-bottle and brick-on-edge security coping, masonry gate pillars, a 4 m sliding iron rail gate, and a corrugated weighbridge guard cabin.
- **Heavy Machinery, Aggregates & Utilities**: Staged quarry equipment includes a JCB backhoe loader, tracked JCB excavator, dust-coated stone tipper truck, steel flatbed hauler, two tractors, a caged utility pickup, and steel wheelbarrows alongside 42 gravel/sand aggregate mounds and Aravalli quartzite boulder stacks. Off-grid solar streetlamps, a yard floodlight mast, a 250 kVA JVVNL plinth transformer with 11 kV lattice feeder, high-voltage signage, a roadside stone-supplier hoarding, and a PHED blue handpump anchor the industrial edge.
- **Foothill Grove & Seam Hygiene**: 81 varied neem, kikar, mango, jamun, amaltas, and gulmohar trees honor the 95 procedural canopy points alongside 75 thorny scrub bushes, prickly-pear cacti, and dry grass tufts. All non-road placements stay strictly inside `X in [3216.4, 3592.3]` (>=4 m buffer from `X=3200` and `X=3600`), while `rd0` tiles own the east road seam cleanly into `c19_0`.

## c18_1

- **Bounds & Topography**: X `3200..3600`, Z `-3600..-3200`, spanning 4.5 m to 24.8 m across an unroaded foothill basin transitioning from dry scrub slopes into irrigated eastern mango and jamun orchards.
- **Forest & Orchard Density**: Expanded from 45 to **511** placements across the unroaded valley floor, enclosing all 3 caretaker footprints (`3/3`).
- **Enclosed Tubewell & Orchard Caretaker Houses (`b0..b2`)**: Each rural structure is built as a full four-sided enclosed farmhouse with chuna-white and rubble masonry walls, recessed panel doorways, framed windows, brick-on-edge coping, rooftop Sintex water tanks, exterior utility micro-details, and lived-in interiors featuring jute-rope charpais, home mandirs, and storage almirahs (`b2` carries a declared second-floor stack).
- **Agricultural Compound & Field Boundaries**: Eighteen dry-stone terrace and paddock wall segments, woven bamboo privacy screens, and barbed-wire orchard fencing define the cultivated plots around `b0` and `b1..b2`. Yard life includes two PHED handpumps, a red canopy farm tractor with a detached steel cultivator, a hay-laden wooden bullock cart, rural solar pole lamps, a shaded courtyard charpai, and a terracotta tulsi planter.
- **Dense Valley Thorn-Forest & Mango-Jamun Grove**: Honoring the 379 procedural tree footprints, **338 varied trees** (kikar, neem, mango, jamun, amaltas, peepal, gulmohar, and arjuna across mature, young, and sapling profiles) form a continuous multi-layered canopy without AABB collision. Eighteen irrigated banana clumps cluster around the eastern tubewell orchards, supported by 88 understory ber bushes, thor cacti, dry monsoon grass patches, and mossy Aravalli foothill boulders. Non-road coordinates remain strictly inside `X in [3214.0, 3594.1]`.

## c18_2

- **Bounds & Topography**: X `3200..3600`, Z `-3200..-2800`, stepping down from a 32.9 m northwestern ridge into the dense 8–10 m peri-urban settlement shelf of West Jamwa Ramgarh along the SH-55 feeder lanes.
- **Village Scale & Coverage**: Upgraded from 208 to **1,266** placements with complete 60/60 residential and commercial footprint coverage plus 89/89 road samples across `rd0..rd13`.
- **Complete 3D Peri-Urban Village Fabric (`b0..b59`)**: Every one of the 60 footprints is assembled as a four-sided enclosed Rajasthani village residence, marble/stone depot (`b12`, `b14`, `b45`), or lane-front kirana and chai shop, with declared second-floor wall stacks on all 35 two-story footprints. Facades combine painted brick, lime-white, Jaipur pink, and mixed-patch plaster with real recessed doors or rolling shop shutters, cloth bazaar awnings, commercial fascia signboards, upper-story jharokha/cantilever balconies, casement windows, rooftop Sintex tanks, and DTH antennas. Walk-in interiors stock bhajiya/chai stalls, burlap bori grain stacks, wooden dhaba benches, stools, charpais, coolers, and steel almirahs.
- **Neighborhood Hanuman-Shiva Chabutra Shrine**: An open central clearing hosts a raised sandstone jagati plinth topped by a carved small garbhagriha shrine, flanked by a hanging temple brass bell frame, sandstone deep stambh oil-lamp pillar, sacred tulsi planter, mature peepal shade tree, and elder gathering bench.
- **Village Streetscape, Power & Transit**: All 10 procedural streetlight positions (`sl0..sl9`) plus additional lane poles carry 2200K warm sodium and solar fixtures. Five PHED drinking-water handpumps, three JVVNL distribution transformers (250 kVA plinth, 100 kVA and 25 kVA pole-mounted), PCC and 11 kV lattice poles, a BSNL telecom pillar, and a northern BTS shelter power the settlement. Street life features fruit and bangle carts, a coal-ironing cart, cycle-pump stand, roadside umbrellas, two municipal dalao waste enclosures, a JCTSL bus-stop pole, 23 parked autos, e-rickshaws, tractors, pickups, thelas, scooters, motorcycles, bicycles, and 175+ neem, peepal, kikar, bougainvillea, and banana placements.
- **Seam Stitching & Border Compliance**: All non-road objects remain strictly inside `X in [3218.0, 3593.6]`, keeping >=4 m clearance from both east/west boundaries. East road lanes (`rd9`, `rd10`, `rd13`) cleanly own the `X=3600` seam, and all 7 southern exits (`rd1`, `rd2`, `rd4`, `rd6`, `rd7`, `rd8`, `rd9`) stitch within **1.60 m** of `Z=-2800` to meet Zone Z05 (`c18_3`).




## c19_0

**Sector:** Jamwa Ramgarh Road North (State Highway 55 Corridor & Eastern Valley Mohallas)  
**Bounds:** X `3600..4000 m`, Z `-4000..-3600 m` (elevation `0.4–33.9 m`, valley floor sloping gently from the Aravalli eastern toe toward Jamwa Ramgarh)  
**Final Count:** **4,327 placements** (upgraded from 827 single-slab placeholders; **262/262** buildings covered at **100.0%**, **0** single-slab buildings, **450/450** road samples covered at **100%**)

### 1. Real 3D Multi-Wall Architecture (`b0..b261`)
Every single one of the 262 procedural footprints in `c19_0` is now a multi-part 3D masonry enclosure (`min 4`, `median 13`, `max 28` placements per building; **3,682** building-linked placements total):
- **Wall Masonry Diversity & Anti-Twinning (`2,662` `walls_gates` placements):** Enclosures combine 3–4 sided perimeter panels across 10 Jaipur vernacular masonry types (`lime_white`, `brick_red`, `brick_painted`, `pink_weathered`, `pink_peeling`, `pink_fresh`, `stone_rubble`, `precast_rcc`, `mixed_patch`, and `sandstone_ashlar`) with neighborhood anti-twinning within 22 m so adjacent plots never duplicate finishes. Corner clearances keep rotated world AABBs strictly overlap-free (`<= 2 cm`).
- **Declared Multi-Storey Stacks & Parapet Copings:** All `148` two-storey footprints (`f == 2`) carry declared second-storey `walls_gates.wall.*` stacks registered directly atop their ground-floor wall tops (`y = ground_y + base_h`), crowned with `walls_gates.coping.*` parapets (`brick_on_edge`, `concrete_flat`, `concrete_sloped`, `bottle_glass`).
- **Doors, Shutters, Windows, Chajjas & Rooftops:** `200` residential `doors.*` (painted arched old-city panels, deodar veranda, flush laminate, collapsible bazaar gates) and SH-55 rolling `market.shop.shutter.*` bays; `232` `windows.*` and `6` `stairs_balconies.*` units (1.5-ton window ACs, caged hoods, batten shutters, iron grills, terracotta marigold planters, and `34` upper-floor chajja/lintel overhangs); plus `366` `rooftop.*` Sintex water tanks (`500L–1500L`), DTH satellite dishes, booster pumps, and terrace buckets.
- **28 Walk-In Street-Level Commercial Interiors along SH-55:** Forty-one highway-facing footprints within 26 m of Jamwa Ramgarh Road were zoned into **14 roadside dhabas**, **13 auto/tractor puncture workshops**, and **14 kirana/marble-yard storefronts**. Twenty-eight feature full walk-in street-level interiors (`127` `market.*`, `28` `furniture.*`, `5` `soft_cloth.*` awnings, `25` cool `lights.shop.tube.*` bay fixtures): wooden dhaba plank tables, benches, woven jute charpais, visicooler fridges, glass dry-goods display cases, snack racks, steel mechanic workbenches, and tyre-puncture air compressors.

### 2. Jamwa Ramgarh Road (SH-55) & Mohalla Street Life
- **100% Road Network (`318` `roads.*` placements, `450/450` samples):** Two-lane dusty/patched/tire-worn asphalt along SH-55 (`rd0` and highway feeders) transitioning into single-lane patched and gravel-shoulder mohalla lanes (`rd1..rd63`). Respects the `X >= 3609.05 m` east-seam handoff with `c18_0` and owns the `Z = -3600 m` south seam so `c19_1` stitches cleanly with zero overlap.
- **Lighting & Power (`101` `lights.*`, `33` `power_infra.*`):** `76` warm 2200K sodium cobra/bazaar/concrete and heritage globe streetlamps covering all 71 procedural `sl` points plus SH-55 highway verges, contrasted against `25` cool shop tubelights inside open commercial bays; backed by JVVNL 8m–11m PCC/11kV lattice feeder poles and 63–250 kVA plinth/pole distribution transformers.
- **Signage, Micro-Details & Transport (`37` `signage.*`, `40` `micro_details.*`, `24` `vehicles.*`):** Highway hoardings, dhaba menu boards, kirana/tyre/chai shop fascias, gali electric-meter utility walls, and parked goods trucks, brick-loaded tractor trolleys, Tata Ace mini-trucks, CNG/cargo autos, and Activa/Chetak scooters.
- **Village Social Nodes & Canopy (`24` tapris/thelas, `10` PHED handpumps, `3` shrines, `130` `vegetation.*` trees):** Chai tapris, fruit/veg/chaat/bhutta thelas, cast-iron PHED corner handpumps, three roadside Hanuman/Shiva chabutra shrines (`heritage.temple.shrine.small.*`, `street.misc.shrine.*`, sandstone deep stambhs, saffron bhagwa flagpoles, and overarching sacred peepals), and `130` neem, kikar, peepal, and bougainvillea trees across the valley floor.

### 3. QA Verification & Seam Audit
- Validated via `tools/part2/qa_zones.py --zone z04`: **`c19_0` = `OK` (0 errors, 0 warnings)** across G0–G6.
- Border margins verified: all non-road AABBs sit `>= 4.0 m` inside `X = 3600` (`min X = 3604.35 m`) and `Z = -3600` (`max Z = -3604.02 m`); all road centers sit `>= 9.0 m` east of `X = 3600` (`min X = 3609.05 m`).




## c19_1

**Sector:** Jamwa Ramgarh Road (SH-55) Mid Corridor & Eastern Aravalli Rocky Hillock (Zone Z04)  
**World Bounds:** X `3600..4000`, Z `-3600..-3200` (Elevation `4.5–75.4 m`, cresting at `(3985, -3295)`)  
**Total Placements:** `2,311` (upgraded from `561` flat-slab baseline)  
**QA Verification (`tools/part2/qa_zones.py`):** `0 errors, 0 warnings` — G2 `100.0% (145/145)`, G4 `100% (209/209)`, G3a/G3b `0` overlaps & `0` terrain-snap issues, G6 `0` uniformity/variant-run/grid warnings.

### 1. Multi-Wall 3D Architecture (145/145 Procedural Footprints)
Every procedural building (`b0..b144`, comprising `65` single-storey and `80` two-storey footprints) was rebuilt from oriented footprint polygons into enclosed 3D masonry structures with zero lone flat wall slabs:
- **Wall Masonry & Neighbor Diversity (`839` wall panels, `290` parapet copings):** Varied across all ten catalog wall types (`lime_white`, `brick_red`, `brick_painted`, `pink_weathered`, `pink_peeling`, `pink_fresh`, `stone_rubble`, `precast_rcc`, `mixed_patch`, and `sandstone_ashlar`) using a 26 m spatial exclusion radius so adjacent structures never repeat the same finish. Eastern foothill plots above `24 m` lean into `stone_rubble` and `sandstone_ashlar`, while SH-55 commercial plots favor weathered/fresh Jaipur pink and painted brick.
- **Multi-Storey Stacks & Rooflines:** All `80` `f >= 2` footprints carry declared second-storey `walls_gates` stacks topped with `walls_gates.coping.*` (`brick_on_edge`, `concrete_flat`, `bottle_glass`, `concrete_sloped`). `140` rooftop placements (`rooftop.tank.sintex.500l/750l/1000l/1500l` and `rooftop.antenna.dth.*` dishes) sit cleanly on top of uncapped terrace parapets.
- **Openings, Facade Relief & Walk-In SH-55 Shops:** `98` residential doors (`doors.panel.*`, `doors.flush.*`, `doors.special.*`, `doors.frame.*`) and `38` storefront rolling shutters (`market.shop.shutter.*`, `walls_gates.gate.rolling_shutter_small.*`) occupy front doorway bays, paired with `80` upper windows/ACs/chajjas (`windows.*`), `32` balconies and doorway scooter ramps (`stairs_balconies.*`), and `24` striped cloth shop awnings (`soft_cloth.awning.*`). Highway-fronting SH-55 retail bays feature `125` walk-in interior furnishings (`market.shop.counter.*`, `display.case.*`, `fridge.visicooler.a`, `stool.wood.a`, `bench.plank.a`, `furniture.*`, `decor.*`, and `lights.shop.*`).

### 2. Eastern 71–75 m Aravalli Rocky Hillock, Hilltop Shrine & Scrub
- **Summit Folk Devi / Shiva Shrine (`(3964..3979, -3298..-3286)`):** Anchored near the `74 m` eastern crest with `heritage.temple.shrine.small.a`, companion `heritage.temple.shrine.small.b`, sandstone diya niche `heritage.temple.shrine.wallniche.a`, a sacred `vegetation.tree.peepal.sacred_hero`, marigold/hibiscus shrubs, and a flat quartzite seating boulder.
- **Layered Quartzite Crags & Scrub (`118` rocks/rubble, `175` trees/bushes):** `92` Aravalli boulders (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`, `boulder_retaining`, `boulder_angular`) sculpt the `26–75 m` slopes, paired with `26` quarried rubble piles in eastern foothill stone yards. All `141` procedural `tr` trees are honored alongside `48` extra ridge-slope kikar, neem, peepal, thorny ber (`vegetation.bush.ber_thorny`), and dry lantana scrub placements.

### 3. Jamwa Ramgarh Road (SH-55) Carriageway & Peri-Urban Street Life
- **Carriageway & Seam Discipline (`165` road segments, `209/209` samples covered):** Divided SH-55 dual-lane highway (`rd0, rd1, rd5, rd15`) and colony feeder lanes (`rd2..rd25`) maintain `100%` G4 coverage. All `c19_1` road segments stay `>= 9 m` south of `Z = -3600` (yielding the north seam to `c19_0`), while `c19_1` owns the `Z = -3200` south seam (`rd0, rd1, rd8, rd22`). All non-road placements stay `>= 4.2 m` inside `X = 3600`, `Z = -3600`, and `Z = -3200`.
- **Utilities, Commercial Life & Parked Highway Fleet:** `50` sodium and solar streetlamps (`lights.post.sodium.*`, `lights.post.solar.*`, honoring all `37` procedural `sl` poles plus SH-55 shoulder infill), `28` JVVNL PCC/lattice power poles and distribution transformers (`power_infra.*`), `44` commercial signboards (`signage.*`), `21` lived-in utility/drain micro-details (`micro_details.*`), `12` PHED handpumps (`street.utility.handpump.*`), `8` roadside chai tapris (`market.cart.chai.tapri.*`) with plank benches, and `40` parked highway vehicles (`vehicles.truck.*`, `vehicles.tractor.*` with brick/sand trolleys, `vehicles.auto.*`, `vehicles.ace.*`, `vehicles.scooter.*`, and `vehicles.moto.*`).




## c19_2

**Zone:** `z04` — Jamwa Ramgarh Road SE Bazaar Hub (Subagent 9)
**Bounds:** `X: 3600..4000`, `Z: -3200..-2800` (elevations `4.5 m` in the southern bazaar basin rising to `56.5 m` on the northeastern Aravalli foothill slope)
**Total Placements:** `4,136` (rebuilt from the 888-placement flat-slab baseline; **4.66×** density increase)
**QA Gate Verdict:** **0 errors, 0 warnings** (`G0–G6` verified via `tools/part2/qa_zones.py` in full `z04` context)

### 1. Road Network & SH-55 Corridor (`405` placements, `557/557` = `100%` G4)
- **Jamwa Ramgarh Road / SH-55 (`cl=1`, 16 m dual carriageway):** Continuous 4-lane divided asphalt segments (`roads.seg.4l_14m_10m_median`, `median_bw`, `median_planter`, `patched`, `tire_worn`, and `5m` transition pieces) running N–S through the western commercial spine (`X ≈ 3629..3697`) from `Z = -3191` to the `z05` `c19_3` southern boundary at `Z = -2800`.
- **Collectors & Mohalla Lanes (`cl=4/5/7`, 84 polylines):** Two-lane dashed/patched collectors (`roads.seg.2l_7m_*`), 5 m service lanes (`roads.seg.service_5m_*`), 4 m Jaipur pink-kerb bazaar gullies (`roads.seg.walled_4m_*`), and 1-lane residential approaches (`roads.seg.1l_*`).
- **Seam & Border Discipline:** All `c19_2` road placements stay strictly `>= 9.0 m` east of `X = 3600` (`min X = 3609.10 m`, deferring the east seam to `c18_2`) and `>= 9.0 m` south of `Z = -3200` (`min Z = -3186.91 m`, deferring the south seam to `c19_1`). Southern exits along `Z = -2800` stitch cleanly flush to the `z05` `c19_3` boundary (`max Z = -2800.90 m`).

### 2. Real 3D Multi-Wall Architecture (`329/329` = `100.0%` G2, `3,269` building & facade placements)
- **Zero Lone Flat Slabs (`avg 9.94 placements/building`):** Every procedural footprint (`b0..b328`; 146 single-storey and 183 two-storey structures) is built as a real 3D enclosed 3–4 wall masonry composition with corner AABB clearances (`>= 0.55 m` rotated inset) guaranteeing zero world-AABB overlaps `> 2 cm`.
- **Neighbor-Graph Masonry Diversity (`2,434` `walls_gates.*` placements):** Adjacent buildings within `24 m` are graph-colored across nine authentic peri-urban Jaipur finishes (`lime_white`, `brick_red`, `brick_painted`, `pink_weathered`, `pink_peeling`, `stone_rubble`, `precast_rcc`, `mixed_patch`, `sandstone_ashlar`) so no two neighboring structures read as twins.
- **Multi-Storey Declared Stacks & Parapets:** All `f >= 2` footprints receive height-stepped second-storey `walls_gates.wall.*` stacks (`h250` ground / `h220` upper or vice-versa) capped with `walls_gates.coping.*` parapets (`concrete_flat`, `brick_on_edge`, `stone_slab`, `crenellated_jaipur`, `concrete_sloped`, `bottle_glass`).
- **44 Walk-In SH-55 & Collector Shop Interiors:** Forty-four commercial bays along Jamwa Ramgarh Road and primary cross-streets feature open walk-in storefronts furnished with kirana, hardware, chai/sweets, marble-showroom, and general-store interiors (`market.shop.counter.wood/marble/steel/cash/corner`, `display.case.a/b`, `wall.shelf.a/b/c`, `fridge.visicooler.a`, `stool.wood.a`, `decor.mandir.marble_makrana`, `furniture.*`) illuminated by **43 cool 6000K interior shop lights** (`lights.shop.awning.strip.cool.a`, `display.bar.a`, `awning.spots.a`, `focus.linear.a`).
- **Lived-In Facade & Rooftop Storytelling:** `164` residential doors (`doors.flush.*`) and rolling shutters (`market.shop.shutter.*`), `108` window ACs and arched Rajasthani windows (`windows.ac.*`, `windows.arch.*`), `58` projecting upper balconies (`stairs_balconies.balconies.*` with jharokha parapets, saree drying lines, desert coolers, and planters), `188` rooftop Sintex water tanks and DTH dishes (`rooftop.tank.*`, `rooftop.antenna.dth.*`), `18` bazaar awnings/cloth canopies (`soft_cloth.*`), `65` shop/bazaar fascia boards and highway signage (`signage.*`), and `35` JVVNL electric meter banks and downpipes (`micro_details.*`).

### 3. Neighborhood Hanuman-Shiva Mandir Complex (`(3770.0, -2916.0)`)
- Sited on a flat open chowk near the central-south bazaar hub, comprising **12 coordinated placements**: central `heritage.temple.jagati.plinth.a` topped with a stacked `heritage.temple.shikhara.medium.a`, south-facing `heritage.temple.jagati.steps.a`, forecourt `heritage.temple.nandi.mandap.a`, carved sandstone `heritage.temple.deep.stambh.a`, suspended brass `heritage.temple.bell.frame.a`, ceremonial `heritage.temple.dhwaja.stambha.a`, fluttering saffron `soft_cloth.flag.temple_pole_short.a`, subsidiary Hanuman `heritage.temple.shrine.small.a`, glowing diya installations (`lights.festive.diya.rangoli.a`, `diya.stand.a`, `diya.row.a`), and a shading courtyard `vegetation.tree.peepal.courtyard`.

### 4. Living Bazaar Fabric, Lighting, Utilities, Vehicles & Foothill Greenery
- **Warm/Cool Dual-Temperature Lighting (`127` lights total):** `81` warm 2200K exterior sodium streetlamps (`lights.post.sodium.curved/twin/classic/concrete/bazaar`, `heritage.lantern.hex`) covering all `77` procedural `sl` slots plus SH-55 infill, contrasting against the `43` cool 6000K interior shop lights and `3` warm temple diya clusters.
- **Power & Civic Utilities:** `21` JVVNL `power_infra.*` PCC poles, HT/LT crossarms, pole-mounted transformers, and heritage wood drops; `55` `street.*` PHED handpumps (`street.utility.handpump.*`), JMC twinbins/drums/dalaos (`street.waste.*`), concrete/cast-iron benches, and SH-55 state-highway milestones.
- **Micro-Commerce & Parked Fleet:** `167` `market.*` placements including roadside chai tapris, fruit/veg thelas, paan kiosks, golgappa/jalebi/sugarcane carts, and bamboo stalls; `47` `vehicles.*` placements (Jaipur CNG autos, cargo autos, Activa/Chetak/Vespa scooters, commuter & Enfield motorcycles, bicycles, brick/sand tractors, Eeco vans, and SH-55 highway trucks).
- **Peri-Urban Aravalli Vegetation (`200` placements):** Full coverage of the `193` procedural tree slots plus courtyard infill across neem, peepal, gulmohar, kikar, date palm, and magenta/coral bougainvillea (`vegetation.*`).
- **Non-Road Border Clearance:** All 3,731 non-road placements stay strictly `>= 4.0 m` inside the west (`min X = 3605.28 m`) and north (`min Z = -3195.21 m`) chunk borders.


