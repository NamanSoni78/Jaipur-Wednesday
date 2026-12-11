# Zone Z14 — Nahargarh Fort & Jhotwara East: Handmade Authorship Dossier

> **Zone:** `z14` (Nahargarh Fort & Jhotwara East — Aravalli Ridge Summit, Sunset Point, Jaipur Wax Museum, Sanjay Nagar / Bhatta Basti / Nahri Ka Naka Foothills, 90 Feet Road, Firdaus Masjid Road, and Vidyadhar Nagar Road)
> **Palette:** Theme Bible District 5 (Aravalli buff sandstone `#c7b08e`, weathered pink stone `#ce7c76`, chuna lime `#d9cab3`, dusty olive scrub `#4b6339`) on the ridge, cascading into lived-in Jaipur mohalla plaster (`#deb1ab`, `#dfd3bc`, `#a34c3a`) and Shastri Nagar / Vidyadhar Nagar urban corridors (`#dfd3bc`, `#b5c2b2`, `#5e5d5b`).
> **Grounding Research:** See `public/world/part2/z14/notes.md`. Every chunk below records street character, landmark composition, per-group architectural choices, and border stitching decisions.


# Zone Z14 — Cluster 1 Dossier (Hero Aravalli Ridge: `c9_9`, `c9_10`, `c9_11`)

Cluster 1 crowns the rocky Aravalli quartzite and buff-sandstone summit plateau along the eastern rim of Zone Z14 (`X ∈ [-400, 0]`, `Z ∈ [-400, 800]`), descending from the wind-swept northern approach ridge (`c9_9`) through the Vishram Griha / Jaipur Wax Museum & Sheesh Mahal forecourt (`c9_10`) to the monumental summit fortification of **Nahargarh Fort** and the Purani Basti foothill cascade below its southern escarpment (`c9_11`). All three chunks adhere strictly to the District 5 Aravalli Fort palette (`#c7b08e` buff sandstone, `#ce7c76` weathered pink stone, `#d9cab3` chuna lime mortar, `#cbb596` ochre dust, `#4b6339` dusty olive scrub, and warm 2200K heritage lanterns).

---

## c9_9

### Street & Ridge Character
`c9_9` (`X ∈ [-400, 0]`, `Z ∈ [-400, 0]`, elev `189.9–209.8 m`) carries the northern leg of the **Nahargarh Fort Approach Road** (`rd0`, 6 m carriageway, 46 G4 samples) as it snakes south-southeast across the exposed Aravalli plateau from `(-265.5, -400.0)` toward `(-144.8, 0.0)`. Rather than dense urban fabric, this chunk reads as a wild, sun-bleached hill spine flanked by historic outer defensive curtain walls, square and round watch bastions, rocky quartzite crags, crooked kikar, gnarled upland neem, and thorny ber scrub.

### Hero Landmarks & Architectural Reasoning
- **Northern Outer Ramparts & Watch Bastions:** The 31 procedural footprints include long linear wall runs (`b4` at `125.0 × 2.8 m`, `b15` at `2.8 × 117.2 m`, `b6` at `46.9 × 2.8 m`, `b21` at `2.8 × 46.9 m`) and corner watchpoints (`b12` at `25.4 × 25.4 m`). Each is articulated with `heritage.fort.wall.section.a/b`, `heritage.fort.merlon.run.a/b`, `walls_gates.wall.sandstone_ashlar.h220_w3`, `walls_gates.wall.stone_rubble.h220_w3`, and round/square fort bastions in alternating `buff_sandstone`, `aged_ochre`, and `red_sandstone` finishes to prevent monotonous plaster uniformity.
- **Wayside Saffron Shrine:** Positioned at the prominent mid-ridge curve (~45% along `rd0`), a saffron-domed shrine (`street.misc.shrine.a`, `makrana_saffron_dome`) paired with a stone lamp-pillar (`heritage.temple.deep.stambh.b`) and a weathered ochre sandstone rest bench provides an authentic devotional landmark for morning walkers and motorists ascending the ghat road.
- **Valley Viewpoint Pull-Offs & Guard Stones:** Three panoramic turnouts along the North Aravalli gorge, Jal Mahal valley, and upper ridge saddle feature `street.bench.stone.slab.d`, warm 2200K `lights.post.heritage.lantern.hex.a`, carved sandstone guard stones (`walls_gates.site.guard_stone.sandstone_carved`), `roads.side.guard_stone_run_5m` bends, and Swachh twinbins (`street.waste.twinbin.b`).
- **Aravalli Crags & Dry Vegetation:** 58 terrain-snapped vegetation and rock placements mix `vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `vegetation.tree.kikar.crooked`, `neem.gnarled`, and `bush.ber_thorny` in `dusty_olive` and `pre_monsoon_dry` tones.

### Border Stitching (`c9_9`)
- **North border (`z = -400` toward `z15` Gaitor / `z13`):** `rd0` is anchored within 2 m of `(-265.5, -400.0)` with a sun-bleached/dusty carriageway segment aligned to the incoming tangent.
- **South border (`z = 0` into `c9_10`):** `rd0` stitches cleanly at `(-144.8, 0.0)` directly into `c9_10`'s `rd9` without any cross-chunk AABB overlap.
- **West border (`x = -400` toward `c8_9`):** All non-road placements maintain `>= 3.0 m` AABB clearance (`min_x >= -397.0`).

---

## c9_10

### Street & Forecourt Character
`c9_10` (`X ∈ [-400, 0]`, `Z ∈ [0, 400]`, elev `187.4–210.0 m`) marks the transition from the open hill drive into the active visitor threshold of the Nahargarh complex. Ten road polylines (`rd0`–`rd9`, 180 G4 samples) weave across the plateau—carrying the main **Nahargarh Fort Approach Road** (`rd9`), the tourist parking loop (`rd1`–`rd4`), and the eastern ridge service track (`rd5`–`rd8`)—while 80 procedural footprints form the museum forecourt, outer fort walls, and ancillary pavilions.

### Hero Landmarks & Architectural Reasoning
- **Jaipur Wax Museum & Sheesh Mahal (`(-206.4, 277.0)`, `b9`):** Anchored on the historic **Vishram Griha** wing (`26.4 × 43.1 m`), the entrance pairs a carved `heritage.haveli.doorway.pol.a` with twin mirror-inlaid Sheesh Mahal facade panels (`heritage.haveli.facade.mirror.a`), flanking colonnaded courtyard arcades (`heritage.haveli.court.arcade.a`), a central welcome mandap (`heritage.chhatri.mandap.open.a`), a rear baradari (`heritage.chhatri.baradari.a`), grand sandstone jharokha, and painted Rajput fresco arch. Inside the sheltered vestibule sit marble-brass and carved teak display consoles (`furniture.table.console_marble_brass`, `console_carved_teak`), Rajasthani pillar and brass torchiere floor lamps, teak verandah seating, and carved wooden gallery chairs.
- **Ticket, Souvenir & Security Kiosks:** Four distinct kiosk cabins (`street.misc.cabin.a`, `.b`, `.d`, `.e`) frame the entry forecourt for ticketing, RTDC handicrafts, audio-guide security, and refreshments, complemented by a forecourt masala chai tapri (`market.cart.chai.tapri.a`), Dholpur/Kota stone benches, Swachh twinbins (`street.waste.twinbin.a/b`), and chhatri-crowned plus double-lantern heritage light posts.
- **Tourist Parking Forecourt:** Nine varied vehicles—classic Ambassador taxi, compact Jaipur cab, dusty SUV, open-top Thar jeep, CNG and decorated autos, Activa and retro Vespa scooters, and a Royal Enfield—populate the southern arrival bay at staggered angles (`54°–102°`) to read organically rather than grid-parked.
- **Approach Road Viewpoints:** Four cliffside pull-offs along `rd9` add Jaipur pink-sandstone road parapets (`roads.side.bridge_parapet_jaipur_5m`), stone benches, Swachh twinbins, and warm heritage lantern posts framed by 52 Aravalli kikar, dry neem, thorny scrub, and ochre boulder placements.

### Border Stitching (`c9_10`)
- **North border (`z = 0` from `c9_9`):** `rd9` continues the `(-144.8, 0.0)` seam seamlessly from `c9_9`'s south-anchored segment with zero overlap.
- **South border (`z = 400` into `c9_11`):** Six road stitches align `rd0` (`-218.4, 400.0`), `rd7` (`-65.4, 400.0`), `rd8` (`-56.5..-41.3, 400.0`), and `rd9` (`-239.4, 400.0`) directly into `c9_11`'s summit and eastern approach network.
- **West border (`x = -400` toward `c8_10`):** Zero non-road AABB encroachment past `x = -397.0`.

---

## c9_11

### Street & Escarpment Character
`c9_11` (`X ∈ [-400, 0]`, `Z ∈ [400, 800]`) is the centerpiece topographic drop of Zone Z14, plunging over 150 vertical metres from the fortified **Nahargarh Fort** summit plateau (`elev 190–208.9 m`, 45 procedural summit footprints) down the sheer southern Aravalli cliff into the dense **Purani Basti / Brahmpuri foothill mohalla** (`elev 53.0–95.0 m`, 139 procedural foothill footprints, `Z ∈ [596, 798]`). Twenty-seven road polylines (171 G4 samples) span both the cobbled summit approach and the tight 4–6 m residential lanes below.

### Hero Landmarks & Architectural Reasoning
- **Tadigate Main Entrance (`(-245.6, 473.4)`):** Constructed with `heritage.fort.gate.frame.a`, a spiked antique-teak defensive door (`heritage.fort.gate.door.spiked.a`), twin sandstone sentry boxes (`heritage.fort.sentry.box.a`), and flanking round/square full-height buff-sandstone bastions.
- **Madhavendra Bhawan Courtyard & Zenana Suites (`b39`, `(-198, 466)`):** Centered on a twelve-pillared `heritage.chhatri.baradari.a` enclosed by four cusped-arch courtyard arcades, four frescoed corner bays, north/south cusped arches, carved grand and twin jharokhas, and three rooftop dome chhatris (`dome8.a`, `dome4.a/b`). Interior courtyard life includes a shaded garden-bench chhatri, cast-iron and teak verandah benches, Makrana marble-brass side table, carved Rajasthani chairs, and a Rajasthani pillar floor lamp.
- **Rang De Basanti Baori (`(-175, 432)`):** The iconic asymmetrical rainwater stepwell combines `stairs_balconies.stairs.stone.baori_crisscross_hero` and `heritage.water.baoli.steps.criss.a` framed by twin arched retaining walls (`baoli.archwall.a`), twin octagonal corner towers (`baoli.corner.tower.a`), and an upper stone viewing landing (`baoli.landing.a`).
- **Padao Open-Air RTDC Sunset Terrace & Southern Rampart (`(-215, 512)`):** Perched on the southern rim overlooking the Pink City, Padao pairs crenellated merlons and carved jali parapets with outdoor sheesham, marble-teak, and bistro dining tables, cafe and cane verandah chairs, a refreshment counter cabin (`street.misc.cabin.a`), and warm 2200K heritage lanterns. Just west along the bastion sit the historic brass cannon (`heritage.fort.cannon.jaivana.a`), ceremonial flagpole (`heritage.fort.flagpole.a`), and the **Prince Nahar Singh Bhomia** fort shrine (`heritage.temple.shrine.small.a` + `deep.stambh.b`).
- **Top-Gate Street Life & Cobbled Southern Descent:** Outside Tadigate, two roadside chai tapris (`market.cart.chai.tapri.a/b`), roasted corn bhutta (`market.cart.corn.bhutta.a`), golgappa chaat, and chana-peanut carts serve tourists alongside parked CNG autos, Activa scooters, and a Royal Enfield. Descending south from the rampart, `heritage.fort.ramp.slope.a/b` and `stairs.stone.fort_rampart_150` trace the historic cobbled pedestrian descent toward Purani Basti.
- **Southern Foothill Mohalla (`Z ∈ [596, 798]`):** All 139 lower-slope footprints are articulated with lived-in weathered Jaipur pink (`walls_gates.wall.pink_weathered`, `pink_peeling`), chuna lime white, raw kiln brick, haveli doorways, small jharokhas, and rooftop mumties, shaded by mature neem and courtyard peepal trees.

### Border Stitching (`c9_11`)
- **North border (`z = 400` from `c9_10`):** Summit approach roads (`rd20`, `rd26`) and eastern ridge paths (`rd21`, `rd22`) stitch within 2 m of `z = 400`.
- **West border (`x = -400` toward `c8_11` Kali Burj Sunset Point):** `rd26` stitches within 2 m of `(-400.0, 612.7)` while every non-road placement stays strictly `>= 3.0 m` inside (`min_x >= -397.0`).
- **East border (`x = 0` toward `z15` / `z20`) & South border (`z = 800` toward `z20` Chandpole):** Seven eastern lane stitches (`rd5`, `rd22`–`rd25`) and six southern Purani Basti lane stitches (`rd0`, `rd7`, `rd10`, `rd14`–`rd16`) anchor within 2 m of their respective borders with zero overlaps.



# Zone Z14 — Cluster 2 Dossier (Sunset Point, Western Aravalli Escarpment & Sanjay Nagar Foothills)

Cluster 2 owns the three steep western-escarpment chunks of Zone Z14 (`c8_9`, `c8_10`, `c8_11`, spanning `X ∈ [-800, -400]`, `Z ∈ [-400, 800]`). Together they anchor the dramatic 130 m elevation plunge from Jaipur's Nahargarh summit ridge and Sunset Point / Kali Burj down the rocky dhok-kikar Aravalli cliff face into the dense residential-workshop fabric of Sanjay Nagar, Bhatta Basti, and Nahri Ka Naka.

---

## c8_9 — Wild Forested Aravalli Escarpment (`X=[-800, -400], Z=[-400, 0]`, 254 placements, 1/1 building = 100%, 0 roads)

### Terrain & Ecological Character
Chunk `c8_9` is an unlit, roadless wilderness corridor plunging from `209.5 m` along the north-eastern quartzite crest down to `78.7 m` in the south-western monsoon ravines. Zero streetlamps or civic luminaires were placed anywhere in `c8_9` so the northern Aravalli ridge preserves true dark-sky night silhouettes behind Nahargarh Fort.

### Ridge Watch-Chowki & Hill Shrine Composition (`b0`)
- **Watch-Chowki Core (`b0` @ `(-650.2, 207.5, -314.5)`):** Replaced the single procedural `Ridge Watchtower` footprint with `heritage.fort.bastion.square.full.a` (`buff_sandstone`, scale `1.05`), grounding a weathered Rajput outpost tower directly on the 207.5 m rock spur.
- **Hilltop Shrine & Outpost Fragments (`src: "new"`):** Anchored a Bhairav-Shiva stone shrine (`street.misc.shrine.g`, `sandstone_black_lingam`) and sandstone oil-lamp pillar (`heritage.temple.deep.stambh.b`, `aged_ochre`) on the eastern lee of the tower, flanked by a sacred stone cairn (`vegetation.rock.stacked_sacred`), a lichen-patinated trekker rest slab (`street.bench.stone.slab.e`, `lichen_grey`), and a mature peepal (`vegetation.tree.peepal.mature`, `dusty_olive`). On the western drop-off, short ruined parapet fragments (`heritage.fort.merlon.run.short.a`, `heritage.fort.merlon.corner.a`) and a 3 m quartzite crag (`vegetation.rock.boulder_crag_3m`) lock the chowki into the cliff rim.

### Elevation-Zoned Natural Flora & Geology (245 organic placements)
- **Upper Quartzite Crest (> 168 m):** Exposed gneiss and buff-sandstone crags (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`) interleaved with wind-scoured thorny ber (`bush.ber_thorny`), Euphorbia thor clusters (`cactus.thor_cluster`), and skeletal dead snags (`tree.dead.skeletal_a`, `tree.dead.snag_a`).
- **Mid-Escarpment Dhok-Kikar Slopes (115–168 m):** Irregular stands of crooked and dry-scrub kikar (`tree.kikar.crooked`, `tree.kikar.dry_scrub`, `tree.kikar.umbrella`) and gnarled neem (`tree.neem.gnarled`, `tree.neem.dry_sparse`), broken up by monsoon-washed fallen logs (`tree.broken.fallen_log_a`, `tree.broken.snapped_a/b`, `tree.broken.hollow_stump`), dry grass patches, and angular scree boulders.
- **Lower Monsoon Gullies (< 115 m):** Deeper moisture-retaining ravines along the south-western toe hold mature peepal and spreading neem stands (`tree.peepal.mature`, `tree.peepal.winter_sparse`, `tree.neem.old_spreading`), mossy gully boulders (`rock.boulder_mossy`), and dry sarkanda reed clumps (`reed.sarkanda_dry`).

### Border Notes (`c8_9`)
- All 254 placements sit strictly `>= 3.0 m` inside the shared borders with `c7_9` (`x = -800`), `c9_9` (`x = -400`), and northern neighbors `z13`/`z15` (`z = -400`), with zero road crossings in `c8_9`.

---

## c8_10 — Aravalli Western Toe-Slope & Sanjay Nagar / Bhatta Basti Edge (`X=[-800, -400], Z=[0, 400]`, 416 placements, 116/116 buildings = 100%, 78/78 road samples = 100%)

### Street & Topographic Character
Chunk `c8_10` captures the sharp urban-to-hillside suture where the narrow working-class lanes of Sanjay Nagar and Bhatta Basti (`elev 76–95 m`) climb right up against the dry-stone retaining walls of the Aravalli toe-slope (`elev 95–164 m`). The eastern half (`X > -585`) remains rugged rocky hillside dotted with crooked kikar, dry neem, and thorny scrub, while the western apron packs 116 varied residences, small workshops, and GI lean-tos along 13 organic lanes (`rd0`–`rd12`).

### Road Network & Border Stitching (`rd0`–`rd12`, 72 road placements)
- **Foothill Collector & Galis:** Laid weathered 4 m and 5 m residential roadway modules (`roads.seg.service_5m_5m`, `roads.seg.walled_4m_5m`, `roads.seg.1l_5m_plain`) and Kota/paver junction infills (`roads.footpath.kota_2x2m`, `roads.footpath.paver_2x2m`) in `dusty_dry`, `sun_bleached`, and `jaipur_pink_kerb` variants, achieving **100.0% (78/78)** G4 sample coverage with zero road-to-road AABB overlap.
- **Crossings:** Every western crossing into `c7_10` (`rd1`, `rd2`, `rd3`, `rd4`, `rd12` along `x = -800`) and every southern continuation into `c8_11` (`rd0`, `rd5`, `rd7`, `rd11` along `z = 400`) terminates within `1.84 m` of the boundary.

### Architectural Composition (116 Foothill Residences, Workshops & Toe-Slope Retaining Walls)
- **Mohalla Fabric (`b0`–`b115`):** Replaced all 116 procedural footprints with a deliberately varied mix of peeling Jaipur-pink and ochre plastered houses (`rooftop.structure.mumty.peeling_old`, `plain_std`, `plain_large`, `compact_old`, `with_tank`), exposed kiln-brick hillside dwellings (`mumty.raw_brick`, `mumty.sloped_tin`, `walls_gates.wall.brick_red.h250_w3`), corrugated GI and tarpaulin-covered workshop sheds (`shed.tin_leanto_3m/4m`, `shed.asbestos_porch`, `shed.tarp_canopy_3m/4m`, `street.misc.cabin.c/e`), and lime-washed rubble masonry (`walls_gates.wall.stone_rubble.h250_w3`, `pink_peeling.h250_w3`). Adjacent buildings vary in silhouette, height, material aging, and variant so no twin rows occur.
- **Toe-Slope Stabilization & Street Life:** Built 18 dry-stone retaining segments (`walls_gates.wall.stone_rubble.h220_w3`, `stepped_up`, `vegetation.rock.boulder_retaining`) along the 90–122 m contour break above Sanjay Nagar. Populated lane bends with corner Hanuman/Shiva shrines (`street.misc.shrine.b/d`), PHED handpumps (`street.utility.handpump.a/b`), 2200K sodium streetlamps (`lights.post.sodium.concrete.a/bazaar.a`), Swachh twinbins, vegetable and chai carts, and parked scooters, commuter motorcycles, and CNG autos.
- **Eastern Slope Transition:** Dressed the upper eastern rock face (`elev > 102 m`) with 175 naturally dispersed gneiss/quartzite outcrops, crooked kikar, dry neem, and thorny ber thickets.

### Border Notes (`c8_10`)
- All non-road placements maintain `>= 3.0 m` AABB clearance from `x = -800` (`c7_10`) and `x = -400` (`c9_10`), with organic staggered setbacks along the western urban edge to avoid G6c alignment.

---

## c8_11 — Sunset Point / Kali Burj & Western Escarpment Cascade (`X=[-800, -400], Z=[400, 800]`, 760 placements, 409/409 buildings = 100%, 159/159 road samples = 100%)

### Topographic & Urban Narrative
Chunk `c8_11` is the dramatic centerpiece of Cluster 2: the eastern ridge (`188–205 m`) carries Jaipur's famous **Sunset Point / Kali Burj** lookout (`(-485.7, 675.0)`) and the crenellated western ramparts of Nahargarh Fort, dropping precipitously down a boulder-strewn kikar cliff (`105–185 m`) into 333 tightly packed foothill mohalla buildings (`75–105 m`) along the western and southern base toward Nahri Ka Naka and Purani Basti.

### Sunset Point / Kali Burj Composition Breakdown (`(-485.7, 675.0)`)
- **Kali Burj Chhatri & Circular Plinth (`b396`–`b407` + centerpiece):** Crowned `(-485.7, 192.7, 675.0)` with an octagonal Aravalli sandstone chhatri lookout (`heritage.chhatri.dome8.b`, `aged_ochre`) ringed by the 12 procedural plinth footprints rebuilt as radial crenellated parapet runs, corner merlons, killhole galleries, and a fort sentry box (`heritage.fort.merlon.run.short.a`, `merlon.corner.a`, `killhole.gallery.a`, `sentry.box.a`).
- **Nahargarh Western Rampart Perimeter (`b351`–`b395`, `b408`):** Replaced the full ridge fortification loop with alternating Aravalli buff/ochre/red-sandstone fort wall sections (`heritage.fort.wall.section.a/b`, `merlon.run.a/b`) and round/square bastions (`heritage.fort.bastion.round.full.a`, `square.full.a`, `round.base.a`), topped by `heritage.fort.watchtower.top.a` on `Ridge Watchtower` (`b408` at `204.0 m`). Adjacent ridge-top visitor/fort buildings (`b310`–`b329`) were rendered as sandstone baradari/mandap pavilions, heritage pink quarters, and ticket/visitor kiosks.
- **Wall-Side Vendors & Viewing Terrace:** Placed two wall-side chai tapri stalls (`market.cart.chai.tapri.a` at `(-476.5, 667.2)` and `chai.tapri.b` at `(-494.2, 665.8)`), roasted corn bhutta (`market.cart.corn.bhutta.a`), chaat/golgappa (`market.cart.chaat.golgappa.a`), chana/peanut (`market.cart.peanut.chana.a`), and matka kulfi (`market.cart.kulfi.a`) carts right along the crowd promenade.
- **Crowd Infrastructure & Golden-Hour Lighting:** Oriented three telescope/viewpoint tripod stands (`lights.work.tripod.single.a`, `led.a`, `dual.a`) westward over the city panorama; arranged four sandstone/Kota viewing benches (`street.bench.stone.slab.a/b/d/f`) and three Swachh Bharat twinbins (`street.waste.twinbin.a/b/c`); and paired low-glare solar viewpoint lamps (`lights.post.solar.integrated.a`, `solar.park.a`) with a sandstone heritage chhatri lamp (`lights.post.heritage.chhatri.a`) and 2200K sodium bay lamp (`lights.post.sodium.bazaar.a`).
- **Nahargarh Approach Pull-Off Parking Bay (`rd25`):** Alongside the ridge approach arrival (`(-458, 648)` to `(-440, 630)`), dressed the gravel pull-off with stone guard posts (`roads.side.guard_stone_run_5m`), parking bollard (`street.traffic.parking.a`), three parked scooters (`vehicles.scooter.activa.a`, `activa.dusty.a`, `vespa.retro.a`), two Royal Enfields (`moto.enfield.bullet.a`, `classic.a`), and two waiting Jaipur CNG tourist autos (`auto.cng.green.a`, `auto.decorated.a`).

### Escarpment Cascade & Lower Foothill Mohalla (333 Base Buildings + 160 Cliff Features)
- **Western Cliff Cascade (`102–188 m`):** Draped the precipitous drop below Kali Burj in Aravalli crag outcrops (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`), crooked kikar, thorny ber scrub, and dry cliff grass.
- **Dense Foothill Mohalla Base (`75–102 m`):** Rebuilt all lower residential-commercial footprints with peeling pink/ochre plaster houses, exposed kiln brick, GI workshop sheds, HDPE tarpaulin lean-tos, corner Hanuman and vermilion shrines (`street.misc.shrine.a/c`), PHED handpumps and terracotta pyaus (`street.utility.pyau.a`), 2200K sodium streetlamps, resident scooters/autos, and corner chai/veg thelas.

### Road Stitching & Border Notes (`c8_11`)
- **Nahargarh Approach Road (`rd25`):** Enters from `c9_11` at `(-400.0, 612.7)` at 198 m elevation and climbs to the Sunset Point pull-off bay (`(-466.9, 656.5)`), stitched cleanly within `1.1 m` of the eastern `x = -400` border.
- **Lower Foothill Lanes (`rd0`–`rd18`, `rd20`):** Stitched seamlessly across the western border to `c7_11` (`x = -800`: `rd1`, `rd2`, `rd4`, `rd6`, `rd8`, `rd9`), north into `c8_10` (`z = 400`: `rd6`, `rd15`, `rd16`, `rd20`), and south toward `z19`/`z20` (`z = 800`: `rd3`), achieving **100.0% (159/159)** G4 coverage with zero overlaps.
- **Shared Border Clearance:** All non-road placements (including the easternmost rampart bastion `b393`, shifted organically inward from `-398.4` to `-405.8`) maintain `>= 3.0 m` AABB clearance from `c7_11` (`x = -800`), `c9_11` (`x = -400`), and `z19`/`z20` (`z = 800`).



# Zone Z14 — Cluster 3 Dossier: Foothill Cascade Mohallas (`c7_9`, `c7_10`, `c7_11`)

Cluster 3 bridges the dramatic drop from the rocky Aravalli northeast spur down into Jaipur's densely settled northern foothill neighborhoods — moving north-to-south across **Upper Sanjay Nagar**, **Bhatta Basti**, **Nahri Ka Naka**, **Ram Nagar**, and **Shastri Nagar East** (`X ∈ [-1200, -800]`, `Z ∈ [-400, 800]`, 2,016 procedural building footprints, 219 road polylines, and 3,785 placed catalog objects with zero AABB overlaps and zero G6 warnings).

## c7_9 — Aravalli Northeast Spur & Upper Sanjay Nagar Fringe

- **Bounds & Topography:** `X ∈ [-1200, -800]`, `Z ∈ [-400, 0]`, elevation plunging from `203.3 m` along the bare northeastern quartzite crest down to `77.5 m` in the southwestern residential pocket.
- **Placement Totals:** 570 placements — **219/222 procedural buildings covered (98.65% G2)**, **83/83 road samples covered across 57 road segments (100.00% G4)**, 240 terrain-snapped spur trees/boulders (`tr*`), 4 sodium streetlamps (`sl*`), and 50 curated street-life props (`new`).
- **Street Character & Terrain Transition:** The northern and eastern three-quarters of `c7_9` remain unbuilt Aravalli escarpment, populated with wind-bent kikar (`vegetation.tree.kikar.crooked`, `roadside_low`, `umbrella`), thorny ber and dhok scrub thickets (`vegetation.bush.ber_thorny`, `thorny_scrub`, `sprawling_thicket`), and fractured ochre/iron-brown quartzite boulders (`vegetation.rock.boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`). Only where the slope eases below `102 m` in the southwest quadrant do the first winding foothill galis of Upper Sanjay Nagar and the eastern edge of Bhatta Basti appear, surfaced with gravel-shouldered and patched single-lane bitumen (`roads.seg.1l_10m_gravel_shoulder`, `roads.seg.walled_4m_10m_worn`, `roads.seg.1l_5m_plain`).
### Aravalli Spur & Fringe Architecture
  - *High Spur & Gully Rim (`elev > 115 m`, N/NE/E):* Zero structures; 100% semi-arid Aravalli scrub and quartzite outcrops in dusty olive (`dusty_olive`, `pre_monsoon_dry`) and buff-ochre rock tones.
  - *Toe-Slope Settlement Margin (`elev 95–115 m`, SW-central):* Stepped 1–2 storey foothill plots mixing exposed kiln-brick rooms (`rooftop.structure.mumty.raw_brick`, `sloped_tin`), sandstone-trimmed dwellings (`sandstone_chhatri`), and HDPE tarpaulin domestic extensions (`tarp_canopy_4m`) tucked below rocky ledges.
  - *Upper Sanjay Nagar Entry Pocket (`X < -1100`, `Z ∈ [-210, 0]`):* Denser weathered salmon, ochre-sand, and chuna-white plastered dwellings (`mumty.with_tank`, `heritage_pink`, `brick_pavilion`, `plain_large`), anchored by 4 roadside shrines, 5 PHED community handpumps, 12 concrete LT power poles, 16 parked scooters/motorcycles/bicycles, and 4 entry chai/sabzi carts.
- **Demolition Audit (3 of 222 footprints unplaced):** `b5` at `(-1169.0, -178.3)`, `b78` at `(-1198.3, -100.8)` (straddling the 3 m western clearance buffer along `c6_9`), and `b82` at `(-1174.1, -48.0)` were left open to preserve roadway clearance and the `c6_9` shared-border setback without AABB encroachment.
- **Border Stitching:** Seven western foothill lanes stitch within `0.6 m` of `x = -1200` into `c6_9` (`z = -204.5, -186.8, -161.0, -134.0, -79.1, -62.3, -26.0`), and five southbound galis stitch at `z = -0.6` directly into `c7_10` (`x = -1187.8, -1152.2, -1114.8, -1097.5, -1030.5`). All non-road placements hold `>= 3.05 m` clearance inside `x = -1200`, `x = -800`, and `z = -400`.

## c7_10 — Sanjay Nagar & Bhatta Basti Dense Mohalla Cascade

- **Bounds & Topography:** `X ∈ [-1200, -800]`, `Z ∈ [0, 400]`, sloping southwest from the `100.7 m` Aravalli toe-slope in the northeast corner down to `72.7 m` across the flat lower mohalla floor.
- **Placement Totals:** 1,472 placements — **803/814 procedural buildings covered (98.65% G2)**, **482/482 road samples covered across 349 road placements (100.00% G4)**, 140 courtyard/toe-slope trees and scrub (`tr*`), 42 sodium streetlamps (`sl*`), and 138 curated neighborhood props (`new`).
- **Street Character & Urban Fabric:** Once past the northeast scrub shoulder, `c7_10` explodes into a tightly woven, organic Jaipur mohalla cascade of 2–3 storey masonry dwellings separated by narrow 5–6 m galis and an 8.5 m collector spine (`roads.seg.service_5m_10m_patched`, `service_5m_10m_dashed`, `walled_4m_10m_drain_side`, `walled_4m_10m_pink_kerb`). Overhead 11kV/LT wire webs (`power_infra.bundle.alley_pcc_web.a`, `bazaar_11kv_lt.a`, `corner_junction.a`), 14 PHED blue and rust-stained handpumps, 10 corner Hanuman/Shiva shrines shaded by neem and peepal canopies, and 42 parked Activa scooters, Splendor motorbikes, milk-delivery bicycles, and CNG autos establish dense residential street rhythm.
### Sanjay Nagar & Bhatta Basti Sectors
  - *Northeast Toe-Slope Shoulder (`X > -950`, `Z < 200`):* Sparse foothill scrub, kikar, and boulders yielding to early single-lane residential spurs along the eastern `c8_10` escarpment base.
  - *Sanjay Nagar Northern Lanes (`X ∈ [-1200, -1000]`, `Z ∈ [0, 200]`):* Closely packed 2-storey chuna-white, faded terracotta-pink, and ochre-sand stucco houses (`mumty.with_tank`, `modern_slab`, `plain_large`, `peeling_old`) interspersed with exposed red kiln-brick additions (`raw_brick`, `sloped_tin`) and narrow utility rooms (`utility.store_room`, `meter_room`) on tight 2–4 m infills.
  - *Bhatta Basti Kiln-Brick & GI-Shed Belt (`X < -1000`, `Z ∈ [200, 400]`):* Working-class mixed masonry and corrugated GI tin lean-tos (`shed.tin_leanto_4m`, `tin_leanto_3m`, `tarp_canopy_4m`, `street.misc.cabin.e`), small courtyard neem/peepal pockets, and 14 roadside chai tapri / veg / bangle pushcarts along the busier cross-lanes.
  - *Lower Collector Cascade (`X > -1000`, `Z ∈ [200, 400]`):* Higher 3-storey stucco blocks (`mumty.lift_room`, `brick_pavilion`, `sandstone_chhatri`) flanking the wider 8.5 m service carriageway feeding south toward Ram Nagar, accented with 14 striped shop awnings and 12 kirana/dairy/tailor fascia boards.
- **Demolition Audit (11 of 814 footprints unplaced):** `b9`, `b66`, `b129`, `b192`, `b277`, `b487`, `b489`, `b555`, `b789`, `b808`, and `b809` occupy tight junction pinch-points or sit inside the `x = -1197` border setback next to `c6_10`, where any solid catalog footprint would collide with the adjacent road segment or neighboring dwelling AABB.
- **Border Stitching:** Ten western lanes stitch at `x = -1199.4` into `c6_10` (`z = 12.8` through `298.6`), five eastern toe-slope tracks stitch at `x = -800.6` into `c8_10` (`z = 6.3, 253.0, 315.0, 348.8, 376.1`), northern lanes connect seamlessly to `c7_9`'s five `z = -0.6` stitches, and ten southern lanes stitch at `z = 399.4` into `c7_11`.

## c7_11 — Nahri Ka Naka, Ram Nagar & Shastri Nagar East Commercial Mohalla

- **Bounds & Topography:** `X ∈ [-1200, -800]`, `Z ∈ [400, 800]`, gently undulating across `72.5 m` to `99.7 m` as the urban fabric flattens out toward the plains of Civil Lines and Chandpole to the south.
- **Placement Totals:** 1,743 placements — **974/980 procedural buildings covered (99.39% G2)**, **733/733 road samples covered across 492 road segments (100.00% G4)**, 7 urban neem/peepal/scrub plantings (`tr*` + shrine shade), 70 sodium streetlamps (`sl*`), and 203 curated bazaar-mohalla props (`new`).
- **Street Character & Commercial Rhythm:** The densest chunk in Cluster 3, `c7_11` transforms from quiet residential foothill galis into bustling ground-floor neighborhood commerce. Nearly every main east–west and north–south lane carries kirana provision stores, ladies/gents tailors, barber shops, mobile repair stalls, and chai tapris signaled by 30 striped cloth awnings (`soft_cloth.awning.striped_shop_200.a`, `300.a`, `weathered_bazaar.a`), 28 painted and flex fascia/blade signboards (`signage.shop.kirana.a/b`, `chai.a`, `blade.tailor.a`, `blade.medical.a`, `dairy.a`), and 30 mobile street carts (lac bangle stalls, sabzi/fruit thelas, golgappa chaat, and paan kiosks). Seventy 2200K sodium streetlamps (`lights.post.sodium.bazaar.a`, `classic.a`, `concrete.a`) anchor warm night bounce against the 36 overhead PCC LT power webs and 52 parked autos, scooters, motorcycles, and delivery bicycles.
### Nahri Ka Naka & Ram Nagar Zones
  - *Nahri Ka Naka Commercial Shop-House Corridor (`X < -1000`, `Z ∈ [400, 700]`):* Continuous 2–3 storey terraced shop-houses mixing ground-floor commercial bays (`street.misc.cabin.c`, `cabin.a`) with weathered rose-pink, ochre, and chuna upper-storey massing (`mumty.heritage_pink`, `with_tank`, `plain_large`, `modern_slab`), shaded by crimson, marigold, and indigo-striped awnings.
  - *Ram Nagar Terraced Inner Galis (`X >= -1000`, `Z ∈ [400, 700]`):* Tightly packed residential rows (`brick_pavilion`, `lift_room`, `peeling_old`, `compact_old`, `utility.store_room`) punctuated by 12 corner Hanuman/Shiva shrines and 12 roadside handpumps serving the narrow 5–6 m lanes.
  - *Shastri Nagar East Southern Bazaar Edge (`Z ∈ [700, 800]`):* Active neighborhood retail edge approaching the southern Z14 boundary (`z = 800`), stepping cleanly into the adjoining urban grids of `z19` (Civil Lines / Headgevar Circle) and `z20` (Chandpole) with high streetlamp density and auto-rickshaw staging corners.
- **Demolition Audit (6 of 980 footprints unplaced):** `b129` at `(-1195.5, 787.0)` (inside the `c6_11` border buffer), `b396` at `(-967.7, 523.1)`, `b660` at `(-908.5, 773.7)`, `b714` at `(-829.9, 746.4)`, `b847` at `(-904.0, 593.2)`, and `b932` at `(-975.9, 442.0)` sit tightly wedged between converging 6 m roadways and neighboring footprints; leaving them unbuilt prevents roadway blockage and preserves zero-overlap clearance.
- **Border Stitching:** Twelve southbound lanes stitch at `z = 799.4` (within `0.6 m` of `z = 800`) directly into `z19`/`z20` (`x = -1182.1, -1122.3, -1095.3, -1082.4, -1054.3, -951.7, -894.6, -868.8` and four adjoining lane stubs); seven western lanes stitch at `x = -1199.4` into `c6_11`, six eastern lanes stitch at `x = -800.6` into `c8_11`, and three northbound connectors meet `c7_10` across `z = 400`. All non-road objects maintain `>= 3.05 m` setback from `x = -1200`, `x = -800`, and `z = 800`.



# Zone Z14 — Cluster 4 Street Builder Dossier (`c6_9`, `c6_10`, `c6_11`)

Central named-corridor urban spine of Zone Z14 (Nahargarh Fort & Jhotwara East), spanning `X ∈ [-1600, -1200]`, `Z ∈ [-400, 800]` (400 m east–west × 1,200 m north–south, 2,014 procedural footprints). Built strictly from the verified 5,889-object catalog against the Jaipur Wednesday Theme Bible (`part1-w22-THEME.md`) and `Heightfield.load()` terrain snapping, with **5,067 total placements**, **zero G3a AABB overlaps** (intra-chunk and cross-chunk), **zero G3b/G3c/G3d errors**, **zero G6 warnings**, **99.43%–99.67% G2 building coverage**, and **100.00% G4 road coverage**.

## c6_9

### Street Character Summary — 90 Feet Road, Firdaus Masjid Road & Bilal Masjid
Chunk `c6_9` (`X ∈ [-1600, -1200]`, `Z ∈ [-400, 0]`, elev `86.8–133.4 m`, rising toward the Aravalli toe-slope in the northeast) captures the bustling commercial-residential heart of **Shri Lal Bahadur Shastri Bhatta Basti** and northern **Shastri Nagar**. Two named community arteries anchor the district: **90 Feet Road** running diagonally northeast–southwest from `(-1286.0, -325.2)` to `(-1476.2, -134.3)` (9 segments, 6.0 m carriageway), and **Firdaus Masjid Road** entering from the western Sanjay Nagar border at `(-1600.0, -167.3)` and sweeping southeast to `(-1500.5, -74.5)`. Together they form a lively bazaar-and-workshop corridor where ground-floor lac/glass bangle dealers, garment tailors, kirana provision stores, and hardware workshops sit beneath 2–3 storey plastered and kiln-brick family upper floors.

### Hero Landmark & Per-Sector Architectural Decisions
- **Bilal Masjid Heritage Composition (`b93`, `(-1387.6, -197.0)`, `33.0 × 33.9 m` compound on 90 Feet Road):** Replaced the large procedural footprint with a 9-piece `heritage.mosque.*` sanctuary oriented at `44°` to address 90 Feet Road directly. Anchored by a central `makrana_white` onion dome (`heritage.mosque.dome.onion.a`), recessed entrance pishtaq (`heritage.mosque.pishtaq.portal.a`), triple-pointed prayer veranda arcade (`heritage.mosque.arch.triple.a`), flanking full-height minarets (`heritage.mosque.minaret.full.a` in `makrana_white` and `buff_sandstone`), side domes (`heritage.mosque.dome.small.a`), carved courtyard jali screens, and an ablution hauz tank (`heritage.mosque.hauz.tank.a`).
- **90 Feet Road & Firdaus Masjid Road Commercial Shopfronts (136 ground-floor shopfront plots):** Paired diverse stucco, weathered pink, and painted-brick ground bays (`walls_gates.wall.pink_weathered.h250_w3`, `walls_gates.wall.lime_white.h250_w3`, `heritage.haveli.court.arcade.a`, `interior_arch.arch.mughal_cusped_3m.a`) with 65 stacked second-storey facade panels, 6 striped bazaar awnings (`market.struct.awning.fixed.*` in `red_cream`, `teal_stripe`, `marigold`), 22 painted shop signboards (`signage.shop.kirana.*`, `tailor`, `textiles`, `jewellers`, `hardware`, `chai`, `sweets`), 21 street carts (`market.cart.bangle.*`, `market.cart.chai.tapri.*`, `paan`, `chaat`, `flower`), and 3 open-air garment racks (`market.display.garment.rack.a`).
- **Bhatta Basti Residential Mohallas & Institutional Block (`b110`):** Covered **713 / 716 (99.58%)** procedural footprints using varied `ochre_sand`, `chuna_white`, `faded_jaipur`, `dusty_rose`, and `kiln_red` masonry shells (`rooftop.structure.mumty.*`, `rooftop.bundle.*`, `walls_gates.wall.*`) so no two neighboring plots share an identical twin silhouette. Street lighting uses 82 warm 2200K sodium-amber and cobra posts (`lights.post.sodium.*`, `lights.post.cobra.*`), shaded by 49 neem, peepal, and pruned avenue trees (`tr` spots) with 24 parked Jaipur CNG autos, e-rickshaws, scooters, and motorbikes plus 6 terracotta pyau water stands.
- **Demolitions (3 of 716 footprints omitted):** `b688` `(-1202.9, -124.8)` and `b714` `(-1201.9, -48.6)` lie within 3 m of the eastern `c7_9` border and were intentionally left clear to guarantee zero cross-cluster AABB collisions; `b561` `(-1322.4, -328.0)` occupies a narrow triangular road-junction wedge off 90 Feet Road where full carriageway clearance took priority.

### Border Stitching (`c6_9`)
- **North (`z = -400`, Sikar Road Bazaar Belt `z13`):** 8 road modules stitched within 2 m of the northern boundary; all non-road structures held `>= 3 m` south of `z = -400`.
- **West (`x = -1600`, `c5_9`) & East (`x = -1200`, `c7_9`):** Firdaus Masjid Road and 13 additional western cross-streets stitched at `x = -1600` (14 border modules), and 9 eastern foothill connectors stitched at `x = -1200`; all non-road placements keep `>= 3 m` clearance from both shared borders.
- **South (`z = 0`, `c6_10`):** 17 south-running Bhatta Basti streets aligned continuously into `c6_10` with global AABB verification across the seam.

## c6_10

### Street Character Summary — Central Shastri Nagar & Bhatta Basti Mohalla Grid
Chunk `c6_10` (`X ∈ [-1600, -1200]`, `Z ∈ [0, 400]`, elev `76.9–97.6 m`) transitions from the denser Bhatta Basti toe-slope lanes into the lived-in residential-commercial fabric of central **Shastri Nagar**. An 8.5 m diagonal collector arterial threads southwest from `(-1309.7, 118.8)` through `(-1421.8, 234.2)` to `(-1583.6, 400.0)` with a southern fork to `(-1479.7, 400.0)`, organizing 114 neighborhood streets (`6.0 m`) and 12 tight residential galis (`4.0–5.0 m`). Unlike the commercial bazaar density of 90 Feet Road to the north, `c6_10` reads as a classic Jaipur mohalla grid punctuated by corner shrines, terracotta matka pyaus, neem-shaded chowks, and resident two-wheelers parked along sun-worn tarmac curbs.

### Per-Sector Architectural & Streetscape Decisions
- **Varied Cream, Faded-Pink, Ochre & Mint-Sage Facades (696 / 700 footprints, 99.43%):** Mapped the 476 `ochre_residential`, 147 `plaster_pastel`, 42 `painted_brick`, and 35 `plaster_decay` plots across a broad District 2/3 palette blend — `chuna_white`, `warm_ivory`, `stained_cream`, `faded_jaipur`, `dusty_rose`, `sun_ochre`, `pale_ochre`, and 1970s Jaipur `mint_lime` — alternating `rooftop.structure.mumty.*`, `heritage.haveli.*`, `walls_gates.wall.*`, and `interior_arch.*` modules with 65 stacked upper-storey panels on 2–3 storey corner houses.
- **Corner Shrines & Community Water Kiosks:** Placed 7 neighborhood shrines (`heritage.temple.shrine.small.a/b` and `street.misc.shrine.a..e` in `makrana_saffron_dome`, `makrana_red_dome`, and `jaipur_pink` finishes) at mohalla crossroads, paired with 15 municipal water utilities (`street.utility.pyau.a..f` terracotta matka kiosks and cast-iron `street.utility.handpump.a`) plus 3 Swachh Bharat twin dustbins.
- **Canopy Shade, Night Lighting & Parked Mohalla Fleet:** Established 29 dusty-olive neem and peepal shade trees (`vegetation.tree.neem.*`, `vegetation.tree.peepal.*`) combining 13 procedural `tr` spots with 16 mohalla chowk plantings; placed 90 warm sodium/cobra streetlamps (`lights.post.sodium.*`, `lights.post.cobra.*`), 18 parked autos, e-rickshaws, Activa/Chetak scooters, and commuter motorbikes, plus 7 local kirana/Saras dairy signboards and 3 corner shop awnings.
- **Demolitions (4 of 700 footprints omitted):** `b57` `(-1201.6, 334.6)` and `b554` `(-1201.4, 269.7)` straddle the eastern `c7_10` margin (`< 2 m` from `x = -1200`), and `b110` `(-1597.9, 129.4)` sits within `2.1 m` of the western `c5_10` border (`x = -1600`); `b438` `(-1341.8, 252.1)` sits tightly inside an interior lane fork where road alignment took precedence.

### Border Stitching (`c6_10`)
- **North (`z = 0`, `c6_9`) & South (`z = 400`, `c6_11`):** Stitched 16 northern street links and 12 southern collector/mohalla links (including the 8.5 m diagonal arterial exiting at `(-1583.6, 400.0)` and `(-1479.7, 400.0)`) with zero cross-chunk AABB overlaps.
- **West (`x = -1600`, `c5_10`) & East (`x = -1200`, `c7_10`):** Stitched 11 western cross-streets and 10 eastern Nahri Ka Naka foothill connectors within 2 m of the boundary, keeping all buildings, trees, shrines, and vehicles `>= 3 m` inside the chunk edges.

## c6_11

### Street Character Summary — Vidyadhar Nagar Road & Headgevar Circle Approach
Chunk `c6_11` (`X ∈ [-1600, -1200]`, `Z ∈ [400, 800]`, elev `71.3–85.3 m`) opens into the wider arterial streetscape of southern **Shastri Nagar** as the city descends gently toward **Vidyadhar Nagar Road** (`cl = 3`, `11.0 m` carriageway sweeping across `(-1600.0, 779.4)` to `(-1503.4, 800.0)`) and **Headgevar Circle** immediately south in `z19`. Fed by an 8.5 m north–south collector descending from `(-1396.3, 479.7)` to meet Vidyadhar Nagar Road at `(-1511.4, 794.0)`, the southern edge shifts noticeably toward modern commercial showrooms (`a5-headgevar-ring`, `shopfront_v2`), outpatient clinics, pathology labs, pharmacies, and JCTSL commuter bus/auto stops.

### Per-Sector Architectural & Streetscape Decisions
- **Commercial Showrooms, Clinics & Medical Signboards (596 / 598 footprints, 99.67%):** Replaced all 12 `commercial` plots and 102 `shopfront`/`shopfront_v2` buildings with crisp Civil Lines cream (`chuna_white`, `warm_ivory`), mint-sage (`mint_lime`), and weathered Jaipur pink stucco/RCC volumes (`rooftop.structure.mumty.modern_slab`, `lift_room`, `rooftop.bundle.commercial_roof.a`, `walls_gates.wall.precast_rcc.h250_w3`), reinforced by 65 stacked second-storey facade panels. Mounted 32 commercial and healthcare signboards — 21 clinic/doctor/lab boards (`signage.biz.clinic.timings.a`, `signage.biz.doctor.a`, `signage.biz.lab.a`), 8 medical/LED/glow/mobile shop fascias (`signage.shop.medical.a`, `signage.shop.led.hotel.a`, `signage.shop.glow.frame.a`), and 3 healthcare hoardings (`signage.hoarding.hospital.a`).
- **Transit Shelters & Arterial Boulevard Furniture:** Placed 12 commuter transit structures along Vidyadhar Nagar Road and its feeder collector — JCTSL bus shelters (`street.shelter.busstop.a/b`), passenger waiting and queue sheds (`street.shelter.waitingshed.a`, `queueshed.a`), and yellow-black/CNG auto-rickshaw stand posts (`street.shelter.autostand.a/b`) — alongside 3 roadside pyau kiosks and 15 parked autos, hatchbacks, compact sedans, scooters, and motorbikes.
- **Amaltas & Neem Avenue Canopy + Boulevard Lighting:** Lined the wider southern arterial and collector verges with 28 avenue trees heavily featuring golden-blossom amaltas (`vegetation.tree.amaltas.*` in `golden_shower`, `warm_amber`, `fading_bloom`) alternating with dusty-olive neem (`vegetation.tree.neem.*`), illuminated by 89 streetlamps mixing 2200K sodium posts (`lights.post.sodium.*`), cobra LED arms (`lights.post.cobra.*`), and twin boulevard standards (`lights.post.twin.*`).
- **Demolitions (2 of 598 footprints omitted):** `b2` `(-1395.3, 798.1)` falls within `1.9 m` of the southern `z19` zone boundary (`z = 800`) and was cleared to preserve the 3 m border buffer; `b245` `(-1485.0, 515.3)` occupies a tight interior street convergence where road geometry left no overlap-free footprint.

### Border Stitching (`c6_11`)
- **South (`z = 800`, Civil Lines / Headgevar Circle `z19`):** Stitched Vidyadhar Nagar Road (`(-1503.4, 800.0)`) and 12 additional southern street connections within 2 m of `z = 800` (13 border modules total) using full two-lane `roads.seg.2l_7m_*` modules on the 11 m arterial; all non-road placements remain `>= 3 m` north of `z = 800`.
- **North (`z = 400`, `c6_10`), West (`x = -1600`, `c5_11`) & East (`x = -1200`, `c7_11`):** Stitched 12 northern links into `c6_10`, 15 western links (including Vidyadhar Nagar Road's western entry at `(-1600.0, 779.4)` and `(-1600.0, 798.5)`), and 7 eastern foothill lanes into `c7_11`, maintaining strict `>= 3 m` non-road clearance along both shared `c5_11`/`c7_11` borders.



# Zone Z14 — Cluster 5 Street Builder Dossier (`c5_9`, `c5_10`, `c5_11`)

Cluster 5 forms the western urban edge of Zone Z14 (Nahargarh Fort & Jhotwara East), spanning `X ∈ [-2000, -1600]` and `Z ∈ [-400, 800]` from the dense Firdaus Masjid Road bazaar blocks in the north down through the planned Vidyadhar Nagar Road mid-corridor to the Regional Science Centre & Science Park approach above Headgevar Circle.

## c5_9

**Location & Elevation:** `X ∈ [-2000, -1600]`, `Z ∈ [-400, 0]`, terrain gently sloping from 99.6 m on the northeastern foothill toe down to 85.7 m toward the western Jhotwara East plain.

**Street Network & Character:** Anchored by the busy northwest junction where **Firdaus Masjid Road** meets **Vidyadhar Nagar Road**. Procedural roadways (126 polylines, 791 10 m samples) are 100.0% covered by 539 zero-overlap `roads.*` modules ranging from 2-lane dashed and solid-yellow arterial decks on the 8.5 m northwest collector down to 5 m service segments, walled 4 m bazaar lanes, and Kota stone junction aprons at oblique 45-degree intersections.

**Hero Landmark — Firdaus Masjid (`b135`, `-1762.6, -106.0`):** Rather than leaving the 35.6 × 35.4 m central institutional plot as a generic block, `b135` was composed as a 10-piece Indo-Islamic neighborhood mosque complex facing Firdaus Masjid Road. A Makrana-white and buff-sandstone `heritage.mosque.pishtaq.portal.a` and twin carved `jali.wide.a` screens frame the street entrance, opening onto a central `hauz.tank.a` ablution courtyard, a triple-arched `arch.triple.a` sanctuary facade, a central `dome.onion.a` flanked by twin `dome.ribbed.a` aisle domes, and two 10.2 m `minaret.full.a` towers rising above the surrounding 2–3 storey skyline.

**Architectural & Bazaar Decisions:** All 595 procedural building footprints (`100.0%` G2 coverage) were populated using a lived-in Jhotwara East / Bhatta Basti palette—weathered terracotta-pink, faded Jaipur pink, sun-ochre, chuna whitewash, and exposed kiln-red brick (`rooftop.structure.mumty.heritage_pink`, `peeling_old`, `raw_brick`, `sloped_tin`, `oldcity_haveli.a`, `brick_pavilion`) with rooftop water tanks and stair mumties stacked on prominent 3-storey blocks. Twelve active bazaar corners around Firdaus Masjid Road and the Vidyadhar Nagar Road junction carry 17 pushcarts and kiosks (`chai.tapri.a`, `paan.shop.a`, `paan.kiosk.b`, `thela.veg.a/b`, `thela.fruit.a`), 6 striped fabric shop awnings, 8 painted kirana/pharmacy/chai fascia boards, 4 parked commuter scooters and CNG autos, 85 warm 2200K sodium streetlamps, and 32 mature neem, peepal, and slender amaltas shade trees.

**Border Stitching (`c5_9`):** Twelve roadway modules stitch north across `z = -400` into `z13` (Sikar Road Bazaar Belt), ten stitch west across `x = -2000` into `z10` (Jhotwara West), and eleven align east at `x = -1600` toward `c6_9` (90 Feet Road & Bilal Masjid). Every non-road placement in `c5_9` holds a strict `>= 3.0 m` setback west of `x = -1600` (`aabb_hi_x <= -1603.0`) to guarantee zero cross-cluster collision with Cluster 6.

## c5_10

**Location & Elevation:** `X ∈ [-2000, -1600]`, `Z ∈ [0, 400]`, descending steadily from 90.5 m in the northeast Shastri Nagar West blocks to 76.2 m near the southwestern arterial edge.

**Corridor Identity:** Captures the wider, semi-planned **Vidyadhar Nagar Road** mid-corridor separating Jhotwara East from Shastri Nagar West. All 120 procedural roadways (733 10 m samples) achieve 100.0% G4 coverage via 523 non-overlapping asphalt and Kota-apron segments, stepping up to wider 2-lane dashed and solid-yellow carriageways along the 8.5 m and 11.0 m southwest diagonal arterial segments.

**Residential-Commercial Architecture:** All 462 procedural footprints (`100.0%` G2 coverage) transition noticeably away from the raw-brick mohalla grain of `c5_9` toward 1970s–90s Jaipur planned residential blocks. Primary facades favor Civil Lines cream stucco (`chuna_white`, `warm_ivory`), mint-sage courtyard plaster (`mint_teal`, `sage_courtyard`, `mint_lime`), and pale ochre concrete shells (`modern_slab`, `lift_room`, `concrete_shell`, `courtyard_360`), punctuated by faded Jaipur pink and kiln-brick infill plots. Ground-floor clinics, Saras dairy booths, and coaching centres are signaled by 9 painted commercial fascia boards alongside parked resident scooters.

**Auto Stand & Avenue Canopy:** Along the central Vidyadhar Nagar Road shoulder near `(-1855, 260)`, a dedicated neighborhood auto stand (`street.shelter.autostand.b`) anchors three queued passenger auto-rickshaws (`cng.green.a`, `cng.dusty.a`, `decorated.a`) and a roadside `chai.tapri.a` serving waiting drivers. Fifty-seven avenue shade trees—mixing tall-avenue neem, flame-red `gulmohar.boulevard_hero` / `gulmohar.mature`, and golden-shower `amaltas.boulevard`—pair with 90 warm 2200K sodium and cobra streetlamps to define the evening corridor rhythm.

**Border Stitching (`c5_10`):** Twelve road segments stitch west into `z10`/`z18` at `x = -2000`, eleven align east into `c6_10` at `x = -1600`, twelve connect north into `c5_9` at `z = 0`, and twelve continue south into `c5_11` at `z = 400`. All non-road structures remain strictly west of `x = -1603.0` along the shared `c6_10` boundary.

## c5_11

**Location & Elevation:** `X ∈ [-2000, -1600]`, `Z ∈ [400, 800]`, flattest terrain in Cluster 5 (83.8 m northeast tapering to 73.5 m southwest), directly bordering the **Regional Science Centre & Science Park** (`(-2030, 729)` in `z18`) on the west and approaching **Headgevar Circle** (`z19`) to the south.

**Arterial & Park-Edge Transit:** Fourteen 11.0 m dual-carriageway segments and fifteen 8.5 m feeder roads converge along the **Vidyadhar Nagar Road** southwest approach; 532 road placements deliver 100.0% G4 coverage across all 756 polyline samples with zero AABB overlap. Serving visitors to Science Park and commuters heading toward Headgevar Circle, a Jaipur-pink JCTSL bus shelter (`street.shelter.busstop.b`) and a covered auto-rickshaw stand (`street.shelter.autostand.d`) with waiting CNG autos anchor the southwestern transit curb.

**Institutional Massing & Park Promenade:** Procedural building coverage reaches `99.22%` (383 of 386 footprints). Reflecting the larger, single- and two-storey institutional and bungalow plots flanking Science Park, placements emphasize spacious courtyard pergolas (`concrete.courtyard_360`, `creeper.concrete_vine_300`, `wood.haveli_pavilion_320`), open sandstone garden chhatris and mandaps (`heritage.chhatri.garden.a`, `mandap.open.a`), cream/buff-sandstone masonry blocks, and civic utility cabins. Along the western park edge (`x ∈ [-1991, -1972]`, `z ∈ [515, 785]`), a continuous pedestrian promenade pairs 13 shaded Kota and Dholpur stone slab benches (`street.bench.stone.slab.a`–`f`) with 13 vibrant bougainvillea trellises, hedge screens, and standards, 14 broad-canopy neem, gulmohar, amaltas, and peepal trees, and 108 sodium and park-heritage streetlamps.

**Demolition Justifications (3 Cleared Footprints):**
- `b3` at `(-1971.8, 664.4)` (19.2 × 19.0 m, 1F): Cleared along the immediate western Science Park margin to keep the shaded stone-bench and bougainvillea promenade visually open toward Regional Science Centre in `z18`.
- `b36` at `(-1971.2, 590.9)` (15.1 × 14.3 m, 1F): Opened as a landscaped neem-and-bougainvillea verge buffer between the 11 m Vidyadhar Nagar Road carriageway and the park boundary.
- `b111` at `(-1812.2, 589.1)` (5.2 × 5.4 m, 1F): Tight 5 m sliver wedged inside an acute diagonal road junction; cleared to preserve clean sightlines and zero road-to-building AABB overlap.

**Border Stitching (`c5_11`):** Ten roadway modules stitch west across `x = -2000` into `z18` (Science Park), six stitch south across `z = 800` toward Headgevar Circle in `z19`, and thirteen meet `c6_11` along `x = -1600` (with all non-road objects held `>= 3.0 m` inside the eastern shared border).


