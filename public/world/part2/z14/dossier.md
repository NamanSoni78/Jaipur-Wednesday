# Zone Z14 — Nahargarh Fort & Jhotwara East: Handmade Authorship Dossier (GTA-6 Overhaul)

> **Zone:** `z14` (Nahargarh Fort & Jhotwara East — Aravalli Ridge Summit, Nahargarh Fort / Madhavendra Bhawan, Jaipur Wax Museum & Sheesh Mahal, Sunset Point / Kali Burj, Sanjay Nagar / Bhatta Basti / Nahri Ka Naka Foothills, 90 Feet Road & Bilal Masjid, Firdaus Masjid Road & Firdaus Masjid, and Vidyadhar Nagar Road)
> **Palette:** Theme Bible District 5 (Aravalli buff sandstone `#c7b08e`, weathered pink stone `#ce7c76`, chuna lime `#d9cab3`, dusty olive scrub `#4b6339`) crowning the ridge, cascading down the rocky escarpment into stacked multi-storey Jaipur mohalla masonry (`#deb1ab`, `#dfd3bc`, `#a34c3a`, `#ece5d5`) and Shastri Nagar / Vidyadhar Nagar urban corridors (`#dfd3bc`, `#b5c2b2`, `#5e5d5b`).
> **Grounding Research:** See `public/world/part2/z14/notes.md`. Every chunk below documents real street character, multi-piece landmark compositions, stacked upper-storey/balcony/rooftop craftsmanship, street-level interiors, and border stitching decisions.


# Zone Z14 — Cluster 1 Overhaul Dossier (Hero Ridge: `c9_9`, `c9_10`, `c9_11`)

## Overview & Pass 2 Upgrade Summary

Cluster 1 covers the crown of Nahargarh Fort along the eastern Aravalli ridge (`x ∈ [-400, 0]`, `z ∈ [-400, 800]`), descending from the 209 m northern fort ramparts through the Jaipur Wax Museum / Vishram Griha and Sheesh Mahal terrace into the 98 × 137 m Madhavendra Bhawan palace complex, Rang De Basanti Baori, Padao RTDC open-air sunset terrace, and down the steep escarpment into 139 multi-storey Purani Basti foothill homes.

Pass 2 replaces Pass 1's sparse centroid markers with **2,616 catalog-verified placements** (including **844 multi-tier stacked elements** using `y = A_top_y + 0.01` registration), achieving **100.0% G2 building coverage**, **100% G4 road coverage**, **0 G3a overlaps**, **0 G3b ground-snap errors**, **0 G6 handmade warnings**, and **2,616 / 2,616 unique bespoke `why` justifications**.

| Chunk | Total Placements | Roads | Non-Road | Stacked Elements | G2 Coverage | G4 Roads | Min Non-Road X (vs `-400`) |
|---|---:|---:|---:|---:|---|---|---|
| `c9_9` | 456 | 46 | 410 | 120 | 100.0% (31/31) | 46/46 (100%) | `-389.81` (+10.19 m) |
| `c9_10` | 872 | 159 | 713 | 233 | 100.0% (80/80) | 180/180 (100%) | `-388.41` (+11.59 m) |
| `c9_11` | 1,288 | 128 | 1,160 | 491 | 100.0% (184/184) | 171/171 (100%) | `-394.15` (+5.85 m) |
| **Total** | **2,616** | **333** | **2,283** | **844** | **100.0% (295/295)** | **397/397 (100%)** | **`>= 5.85 m`** |

---

## `c9_9` — Northern Nahargarh Ramparts & Aravalli Approach Crest

- **Continuous Northern Curtain Walls (`b4`, `b15`, `b6`, `b21`, `b26`, `b24`, `b10`, `b8`, `b17`, `b19`, `b23`, `b13`)**: Every elongated rampart footprint is traced end-to-end with alternating `heritage.fort.wall.section.a` and `heritage.fort.wall.section.b` bays topped by stacked `heritage.fort.merlon.run.a/b/short.a` battlements (`y = wall_top + 0.01`), with organic lateral stone-course variation inside the 2.8 m wall width and occasional `heritage.fort.killhole.gallery.a` machicolations. The 117 m eastern flank (`b15`) is cleanly clamped inside `z <= 19 m` to stay well inside `c9_9`'s margin.
- **Bastion Ring & Northeast Citadel (`b5`, `b7`, `b9`, `b11`, `b14`, `b16`, `b18`, `b20`, `b22`, `b25`, `b27`, `b12`)**: All eleven 9.8 × 9.8 m bastions carry alternating round and square full bastions crowned with stacked `heritage.fort.watchtower.top.a/b` cupolas, selectively armed with `heritage.fort.cannon.jaivana.a`, `heritage.fort.flagpole.a`, and `heritage.fort.sentry.box.a`. The 25.4 × 25.4 m northeast corner (`b12`) forms a full fortified citadel with four corner bastions, connecting crenellated curtains, and a central `heritage.chhatri.baradari.a`.
- **Northern Approach Road Viewpoint & Ridge Ecology (`rd0`, `b0`–`b3`, `b28`–`b30`)**: Preserves all 46 approach road segments (stitching cleanly at `z = -400` and `z = 0`) and adds a carved jali-parapet valley pull-off with Karauli sandstone benches, hexagonal heritage lamps, `walls_gates.site.guard_stone.sandstone_carved` kerb bollards, a wayside Hanuman shrine, morning chai cart, parked auto/scooter/hatchback, and 115 Aravalli quartzite crags, crooked kikar, gnarled neem, thorny ber, oleander, and thor cactus placements.

---

## `c9_10` — Jaipur Wax Museum (Vishram Griha), Sheesh Mahal & Valley Viewpoints

- **Jaipur Wax Museum & Sheesh Mahal Compound (`b9`, 26.4 × 43.1 m)**: Built as a full multi-wing heritage palace rather than a single marker. The west entrance opens through `doors.frame.stone.double_portal` crowned by a stacked `heritage.chhatri.rooftop.bangla.a`, flanked by cusped Rajput arches (`heritage.arch.cusped.double.a`, `wide.a`, `single.a`) supporting stacked second-storey jharokhas (`heritage.haveli.jharokha.grand.a`, `twin.a`, `oct.a`, `small.a`) and rooftop chhatris (`dome8.a/b`, `rooftop.small.a`, `rooftop.bangla.a`). Inside the hall, a lotus marble fountain centers a complete interior gallery of Sheesh Mahal mirror panels (`heritage.haveli.facade.mirror.a`), painted fresco arches, filled 4- and 5-tier sheesham display bookshelves, verandah and cast-iron benches, a royal masnad bolster plinth, and six burnished brass lanterns.
- **78 m Western Rampart & Complete Mid-Ridge Fortification (`b59`, `b57`, `b42`, `b46`, `b52`, `b67`, `b24`, plus 20 curtain links and 24 bastions)**: Traces all 27 wall runs end-to-end with stacked merlons (clamping `b52` cleanly inside `z <= 418 m`) and populates the mid-ridge bastions and large outwork citadels (`b70`, `b33`, `b35`, `b37`, `b39`, `b2`, `b12`, `b13`, `b7`, `b15`) with stacked watchtowers, baradaris, cannons, and ticket/souvenir pavilions (`b8`, `b10`).
- **Tourist Parking Forecourt & Two Jal Mahal Viewpoint Pull-Offs**: Directly outside the Wax Museum sits a 14-vehicle forecourt of Jaipur CNG autos, Ambassador and app-cab taxis, visitor SUVs/hatchbacks, and rental scooters. Along the eastern approach switchbacks, two distinct Jal Mahal / Man Sagar valley viewpoints feature carved jali parapets, stone and cast-iron benches, hexagonal heritage lanterns, sandstone guard stones, twin waste bins, a coconut-water cart at Viewpoint #1, and a roasted bhutta corn cart at Viewpoint #2.

---

## `c9_11` — Nahargarh Fort Palace (Madhavendra Bhawan), Baori, Padao & Purani Basti Foothills

- **Nahargarh Fort Palace / Madhavendra Bhawan (`b39`, 98 × 137.4 m)**:
  - *Fortress Shell*: Surrounded by continuous crenellated perimeter ramparts with stacked merlons, four massive corner bastions with stacked watchtowers, Jaivana-class bronze cannons, flagpoles, sentry kiosks, and machicolation killhole galleries.
  - *Tadigate & Nahar Singh Bhomia Temple*: The north portal pairs `heritage.fort.gate.frame.a` with swung-open iron-spiked teak leaves (`heritage.fort.gate.door.spiked.a`), flanking sentry boxes, and an inner barbican killhole gallery; immediately inside stands the Nahar Singh Bhomia temple (`heritage.temple.shikhara.medium.a`, 4-pillared mandapa, garbhagriha doorway, jagati steps, deep-stambh, dhwaja-stambha, and bell arch).
  - *Twin Multi-Storey Courtyards*: Both the West Zenana (Suraj Prakash) and East Mardana (Chand Prakash) quadrangles combine ground-floor cusped arcades with stacked second-storey jharokhas, triple rooftop chhatri clusters, central baradari/dome8 pavilions, lotus fountains, diwan bolster combos, royal masnad sets, cane roundback verandah chairs, and brass lanterns.
  - *Rang De Basanti Baori*: Constructed in the northeast palace quadrant around `stairs_balconies.stairs.stone.baori_crisscross_hero`, four `heritage.water.baoli.corner.tower.a` pavilions, symmetric crisscross step flights, arched retaining walls, and stone landings.
  - *Padao RTDC Open-Air Sunset Terrace*: Runs along the southern cliff parapet overlooking Jaipur with carved jali balustrades, seven dining clusters under huge garden and Rajasthani decorative umbrellas, cane roundback chairs, teak-backed verandah benches, and warm dusk brass lanterns.
- **Sunset Point Rampart (`b176`), Top-Gate Bazaar, Southern Cobbled Ramp & 139 Multi-Storey Foothill Houses**: Clamps `b176` to `x >= -396.2` (5.85 m clear of `c8_11`), builds all surrounding summit citadels (`b171`, `b175`, `b163`, `b178`, `b35`, `b161`, `b173`, `b36`, `b43`, `b44`), stages a lively Tadigate chai tapri and bhutta vendor plaza with dhaba benches, chai menu signage, and parked autos/scooters, runs a cobbled pedestrian ramp (`heritage.fort.ramp.slope.a/b` + stone fort stairs) down the southern cliff, and populates all 139 lower Purani Basti foothill plots with ground-floor Jaipur-pink/sandstone/lime-white elevations stacked with upper-storey mumtys, jharokhas, balconies, Sintex overhead water tanks, and DTH satellite dishes.



# Zone Z14 — Cluster 2 Overhaul Dossier (v2): Sunset Point & Western Aravalli Escarpment

**Chunks Covered**: `c8_9`, `c8_10`, `c8_11`  
**Total Placements**: **2,345** (`c8_9`: 375, `c8_10`: 564, `c8_11`: 1,406)  
**Stacked Architectural & Rooftop Elements**: **747** (all placed at `y = base_top + 0.01`, passing both G3a zero-overlap and G3b `sits_on`)  
**QA Verification (`tools/part2/qa_zones.py --zone z14`)**: **0 errors, 0 warnings** across all three chunks (`G0–G6`), 100.0% G2 building coverage (526/526), 100% G4 road coverage (237/237 samples), 100% unique `why` strings (2,345/2,345), and 0 cross-chunk border violations (`>= 3.0 m` inside `c7_*` and `c9_*` borders for all non-road placements).

---

## c8_9 — Wild Aravalli Forested Escarpment (`x ∈ [-800, -400]`, `z ∈ [-400, 0]`)

- **Placement Count**: 375 (0 roads, 1/1 building covered = 100.0%, 1 stacked roof pavilion, **0 urban streetlamps**).
- **Elevation Band**: 78.4 m (western dry seasonal nalla) to 209.9 m (upper quartzite ridge crest).
- **Hilltop Forest Beat Watch-Chowki & Saffron Hanuman Shrine (`b0` at `-650.2, -314.5`, 207.5 m)**:
  - Upgraded from a bare footprint into an authentic 12-piece Aravalli ridge compound: a dressed-sandstone jagati plinth (`heritage.temple.jagati.plinth.a`) crowned by a stacked open pillared watch-chowki pavilion (`heritage.chhatri.mandap.open.a` at `y = 208.883 m`), paired with a vermilion-daubed saffron Hanuman shrine (`street.misc.shrine.a`), tall fluttering saffron dhwaja (`soft_cloth.flag.temple_pole_tall.a`), and brass temple bell frame (`heritage.temple.bell.frame.a`).
  - Enclosed along the windward western and southern drop-offs by four dry-rubble stone courtyard walls (`walls_gates.wall.stone_rubble.h180_w3`), with a stone rainwater trough (`street.utility.tap.h`) for wildlife and beat patrolmen, a mature sacred peepal (`vegetation.tree.peepal.sacred_hero`), and a rough-hewn sandstone resting slab (`street.bench.stone.slab.a`).
- **Elevation-Graded Wild Woodland & Dry Seasonal Nalla**:
  - **Upper Ridge (`>= 165 m`)**: Wind-pruned crooked kikar, dry scrub, thorny ber (`vegetation.bush.ber_thorny`), and jagged quartzite/gneiss crags (`vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`, `boulder_sandstone`).
  - **Mid-Escarpment (`115–165 m`)**: Naturalistic dhok-kikar and gnarled neem canopy woven around angular talus outcrops and sun-bleached fallen kikar deadwood (`vegetation.tree.broken.fallen_log_a`, `snapped_a`, `stump_a`, `uprooted`).
  - **Lower Seasonal Nalla (`< 115 m`)**: Water-scoured rounded cobbles, retaining rubble, dense lantana/ber thickets, and moist-pocket neem and peepal stands—strictly preserving wilderness darkness with zero streetlamps.

---

## c8_10 — Aravalli Western Slope & Sanjay Nagar Foothill Fringe (`x ∈ [-800, -400]`, `z ∈ [0, 400]`)

- **Placement Count**: 564 (68 road modules covering 78/78 G4 samples = 100%, 116/116 buildings covered = 100.0%, 178 stacked multi-storey/balcony/rooftop elements).
- **Elevation Band**: 76.1 m (Sanjay Nagar residential fringe) to 163.9 m (rocky eastern escarpment).
- **116 Multi-Layered Foothill Dwellings**:
  - Two- and three-storey footprints (`53` 2-floor, `25` 3-floor) are built vertically with stacked upper barsati rooms and stair-head mumties (`rooftop.structure.mumty.*`, `heritage.chhatri.rooftop.*`), topped with stacked Sintex water tanks (`rooftop.tank.sintex.*`, `rooftop.tank.stand.*`), south-angled DTH satellite dishes (`rooftop.antenna.dth.*`), floor-mounted AC condensers (`rooftop.appliance.ac.*`), and solar water heaters (`rooftop.solar.heater.*`).
  - Thirty-seven lived-in cantilevered balconies (`stairs_balconies.balconies.livedin.cooler_clothes_300`, `drying.saree_line_240`, `livedin.chai_seating_320`, `livedin.ac_bamboo_300`, `planter.masonry_ledge_300`) overlook the narrow lanes alongside stone-rubble and painted-brick compound walls, ground-floor shop awnings, corner Hanuman/Shiva shrines with saffron pennants, 11 overhead LT PCC distribution poles (`power_infra.pole.pcc.*`, `bundle.alley_pcc_web.a`), 3 warm mohalla lamps, and 7 parked scooters/motorcycles.
- **Rocky Escarpment & Dry Monsoon Gullies**:
  - Along the `92–132 m` talhati transition belt, dry-laid stone retaining walls hold back slope scree above Sanjay Nagar back courtyards; above `102 m`, fractured gneiss boulders, split crags, and 153 elevation-graded dhok-kikar and ber scrub specimens cloak the dry monsoon drainage channels.

---

## c8_11 — Sunset Point / Kali Burj, Cliff Cascade & Bhatta Basti Foothills (`x ∈ [-800, -400]`, `z ∈ [400, 800]`)

- **Placement Count**: 1,406 (124 road modules covering 159/159 G4 samples = 100%, 409/409 buildings covered = 100.0% [76/76 ridge + 333/333 foothill], 568 stacked architectural and rooftop elements).
- **Elevation Band**: 75.0 m (lower Bhatta Basti / Jhotwara East foothill grid) to 206.0 m (Nahargarh western ridge).
- **Monumental Sunset Point / Kali Burj Crowd Terrace (`-485.7, 675.0`, 192.8 m)**:
  - **Kali Burj Centerpiece**: Round sandstone bastion (`heritage.fort.bastion.round.full.a`, scale 1.12) crowned by a stacked octagonal Rajputana chhatri (`heritage.chhatri.dome8.a` at `y = bastion_top + 0.01`), flanked by a northwest cliff-edge round bastion with a stacked 4-pillar chhatri (`heritage.chhatri.dome4.a`), a historic Jaivana fort cannon (`heritage.fort.cannon.jaivana.a`), a sandstone fort flagpole (`heritage.fort.flagpole.a`), and a carved sentry booth (`heritage.fort.sentry.box.a`).
  - **Continuous Crenellated Ramparts**: 20 sandstone rampart wall runs (`heritage.fort.wall.section.a/b`) arcing along the western cliff rim from `(-525.5, 632.8)` through Kali Burj to `(-454.5, 699.4)`, each topped with stacked kangura merlon runs (`heritage.fort.merlon.run.a/b`).
  - **3 Composed Viewing / Telescope Stations**: Located at `(-492.4, 673.2)`, `(-484.8, 684.6)`, and `(-472.6, 692.4)`, each pairing a carved sandstone pedestal (`heritage.pillar.rajput.base.a` / `walls_gates.pillar.sandstone_carved.pyramid_220`) with a stacked brass optical/lantern mount (`lights.festive.lantern.brass.a` / `lights.wall.pillar.brass.a`) and flanked by 6 carved stone slab benches (`street.bench.stone.slab.a/c`).
  - **Wall-Side Chai Tapri & Sunset Vendor Row**: Six authentic evening carts (`market.cart.chai.tapri.a`, `chai.tapri.b`, `corn.bhutta.a`, `chaat.golgappa.a`, `kulfi.a`, `juice.orange.a`) shaded by 3 mirrorwork Rajasthani decorative umbrellas (`soft_cloth.umbrella.rajasthani_decorative.a`), accompanied by a hand-lettered chai menu board (`signage.biz.menu.chai.a`), worn timber dhaba plank benches (`furniture.bench.dhaba_plank_worn`), 4 Swachh twinbins (`street.waste.twinbin.a/b/c/f`), and 6 heritage chhatri/lantern & solar viewpoint lamp posts (`lights.post.heritage.*`, `lights.post.solar.*`).
  - **Scooter & Auto Parking Pull-Off**: Dedicated ridge pull-off (`-456.8.. -441.2, 665.0..678.4`) lined with 4 parked scooters (`vehicles.scooter.activa.*`, `chetak.vintage.a`), 1 commuter motorcycle (`vehicles.moto.splendor.a`), and 2 Jaipur CNG autorickshaws (`vehicles.auto.cng.green.a`, `dusty.a`).
- **Stepped Rampart Ruins & Dramatic Cliff Cascade (195 m to 85 m)**:
  - Eroded fort wall fragments and short merlon stubs step down the steep western escarpment amidst jagged gneiss crags (`vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`), crooked kikar, and thorny ber scrub.
- **333 Dense Foothill Mohalla Houses (Lower `c8_11`, `< 140 m`)**:
  - Every foothill footprint is upgraded to multi-layered Jaipur residential fabric: stacked 2nd- and 3rd-storey barsatis/mumties, rooftop Sintex tanks, DTH dishes, AC condensers, solar heaters, 97 lived-in balconies (desert coolers, drying sarees, chai seating, bamboo chicks), ground-floor striped shop awnings and hand-painted shop signs, 5 corner Hanuman/Shiva shrines with saffron flags, 26 overhead LT PCC power poles, mohalla streetlights, and 36 total scooters/motos/autos.



# Zone Z14 — Cluster 3 Overhaul Dossier (v2): Foothill Mohalla Cascade (`c7_9`, `c7_10`, `c7_11`)

## Executive Summary
Cluster 3 (`c7_9`, `c7_10`, `c7_11`, spanning `X ∈ [-1200, -800]`, `Z ∈ [-400, 800]`) has been completely rebuilt from its Pass 1 baseline (3,766 placements) to **6,440 catalog-verified placements** (+71.0% density) with genuine multi-storey Jaipur mohalla massing, lived-in projecting balconies, rooftop life, bazaar street grain, and a rugged Aravalli toe-slope seam.

Every placement strictly satisfies `tools/part2/qa_zones.py --zone z14`:
- **G0 Schema & Provenance**: 0 errors, 0 warnings.
- **G1 Catalog-Only**: 100% of refs and variant names verified against `public/assets/objects/index.json` and individual recipe files (0 errors).
- **G2 Building Coverage**: **99.0% overall** (1,995 / 2,016 procedural footprints) — `c7_9` 97.7% (217/222), `c7_10` 98.4% (801/814), `c7_11` 99.7% (977/980).
- **G3 Physical Integrity**: **0 G3a AABB overlaps** (checked against all `c6_*` and `c8_*` neighbor placements; non-road placements kept `>= 3.05 m` inside outer cluster seams), **0 G3b terrain/stacking errors** via exact `Heightfield.load()` sampling and verified `y = base_top_y + 0.01` `sits_on` stacking, **0 G3c scale errors** (`[0.85, 1.15]`), **0 G3d bounds errors**.
- **G4 Road Network**: **100% coverage** across all three chunks (`83/83` in `c7_9`, `482/482` in `c7_10`, `733/733` in `c7_11`), with border road stitches aligned within 2 m of adjacent chunk seams.
- **G6 Handmade Heuristics**: **0 warnings** across the entire `z14` zone (G6a rotation/radius diversity, G6b variant-run prevention, G6c anti-grid jitter).
- **Non-Formulaic Provenance**: 5,470 distinct street-grounded `why` explanations across 6,440 placements, eliminating all Pass 1 boilerplate strings.

---

## `c7_9` — Upper Sanjay Nagar Fringe & Aravalli Toe-Slope (878 placements)
- **Topography & Seam**: Climbs steeply eastward from 81.4 m along the Upper Sanjay Nagar western lanes to over 115 m on the quartzite Aravalli toe-slope beneath Nahargarh's western cliff face.
- **Multi-Storey Foothill Housing**: Covered **217 / 222** footprints (**97.7% G2**) using sun-ochre stucco, chuna whitewash, kiln-fired brick, peeling salmon plaster, and corrugated GI lean-tos — with local-cell material tracking so neighboring plots never mirror the same wall finish. Stacked **37** second-storey mumties/terrace rooms, **35** projecting balconies (saree drying lines, pink jharokha parapets, cooler-and-clothes bays), and **64** rooftop props (DTH dishes, compact AC condensers, painted pigeon coops, family temple niches) via `y = base_top_y + 0.01`.
- **Aravalli Toe-Slope Craftsmanship**: Anchored the eastern rock-to-masonry transition with **95** weathered gneiss/quartzite boulders and crags (`boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`, `boulder_angular`), **58** dry-laid and stepped stone rubble retaining walls (`stone_rubble.h180_w3`, `h220_w3`, `sloped_site`, `stepped_up`, `repaired_patch`), and **235** crooked kikar, thorny ber/dhok scrub, and dry summer-dusted neem trees.
- **Roadways & Edge Life**: **50** road segments achieving **100% G4** (`83/83` samples), dressed along the western residential fringe with 14 awnings, 12 fascia signs, 18 doorstep props, 10 carts, 2 wayside shrines, 3 handpumps/pyaus, 14 PCC power poles, 5 sodium lamps, and 9 parked scooters/bicycles.
- **Demolition Justifications (5 footprints)**: `b5`, `b16`, `b78`, `b82`, and `b88` straddle the western `x = -1200` border buffer (`>= 3 m` clearance to `c6_9`) or tight road junctions where placing a masonry shell would violate cross-chunk AABB clearance.

---

## `c7_10` — Sanjay Nagar & Bhatta Basti Dense Mohalla Cascade (2,542 placements)
- **Urban Fabric**: Captures the heart of Jaipur's foothill working-class cascade between 73.5 m and 100.6 m, where Bhatta Basti's dense kiln-brick and salmon-plaster tenements climb toward the eastern sandstone foothills.
- **Vertical Mohalla Craftsmanship**: Replaced **801 / 814** footprints (**98.4% G2**) with varied ground-floor masonry shells, then elevated the skyline with **331** stacked upper-storey rooms/chhatris/stairheads, **267** lived-in Jaipur balconies (`cooler_clothes_300`, `saree_line_240/300`, `chai_seating_320`, `ac_bamboo_300`, `jharokha_parapet.pink_240/360`, `iron_trough_240`), and **225** rooftop life details (orange/red/dark-grey DTH dishes, 1–1.5 ton AC condensers, painted kabootar coops, devi temple niches).
- **Bazaar & Gali Street Grain**: Placed **336** patched collector and drained gali road segments (**100% G4**, `482/482` samples) flanked by **58** striped and weathered shop awnings, **55** ground-and-parapet shop signs (chai menus, e-Mitra, local doctors, barbers, ironing boards, tailor/medical blades), **70** open-door shop props (slotted steel racks, oil-darkened dhaba benches, plastic stools, jute/niwar charpais), **40** pushcarts/thelas (chai tapris, lac bangle carts, Atlas veg bicycles, golgappa chaat, bhutta, paan kiosks), **14** neighborhood shrines (`shrine.a`–`g`) paired with peepal/neem shade, **16** PHED handpumps and charitable pyaus, **34** tangled alley PCC power webs/poles, **42** warm sodium streetlamps, and **82** parked Activas, Chetak scooters, motorcycles, CNG/cargo autos, and bicycles.
- **Eastern Foothill Edge**: Threaded **35** gneiss boulders, **26** rubble retaining walls, and **110** foothill/courtyard trees along the rising northeast edge where Bhatta Basti meets `c8_10`.
- **Demolition Justifications (13 footprints)**: `b9`, `b277`, `b452`, `b487`, `b489`, `b555`, `b586`, `b610`, `b622`, `b700`, `b789`, `b808`, and `b809` sit either inside the 3 m western seam buffer to `c6_10` or inside pinched multi-lane junctions where G3a road clearance takes precedence.

---

## `c7_11` — Nahri Ka Naka, Ram Nagar & Shastri Nagar East (3,020 placements)
- **Commercial-Residential Density**: The busiest chunk in Cluster 3, linking Nahri Ka Naka's lively bazaar corridors in the west (`x < -1000`) with Ram Nagar's terraced multi-storey inner galis to the east and the Shastri Nagar East southern approach (`z > 680`).
- **Stacked Skyline & Facades**: Achieved **977 / 980** footprint coverage (**99.7% G2**) paired with **427** stacked upper-storey chambers/mumties/sandstone chhatris, **334** projecting lived-in Jaipur balconies, and **273** rooftop life props (DTH arrays, rusted and off-white AC units, painted pigeon coops, rooftop temple niches, water-booster hoods).
- **Street-Level Bazaar Activation**: **482** road segments delivering **100% G4** (`733/733` samples), lined with **72** striped shop awnings, **68** business fascia and blade signs, **85** doorstep racks, dhaba benches, stools, and woven charpais, **48** active vendor thelas (chai tapri, bangle, veg bicycle, chaat/golgappa, marigold garland, juice, kulfi, coconut), **16** corner Hanuman/Shiva/marble shrines, **18** community handpumps and marble/sandstone pyaus, **38** overhead LT power webs and concrete feeder poles, **48** sodium streetlamps, **95** parked two-wheelers, autos, and delivery bicycles, and **39** courtyard neem and peepal shade trees.
- **Demolition Justifications (3 footprints)**: `b129` (`x = -1195.5`, `z = 787.0`) sits in the SW 3 m border-buffer corner adjacent to `c6_11` and `z19`; `b660` and `b847` are squeezed inside tight interior road intersections where keeping carriageway AABBs overlap-free takes priority.



# Zone Z14 — Cluster 4 GTA-6 Quality Overhaul Dossier (`c6_9`, `c6_10`, `c6_11`)

Central named-corridor urban spine of **Zone Z14 (Nahargarh Fort & Jhotwara East)**, spanning `X ∈ [-1600, -1200]`, `Z ∈ [-400, 800]` (400 m east–west × 1,200 m north–south; 2,014 procedural building footprints and 479 road polylines). Rebuilt from the ground up using 100% verified catalog assets (`public/assets/objects/index.json` + recipe variants), true multi-storey vertical stacking (`B.pos[1] = A_top_y + 0.01`, verified against `qa_zones.py` G3a/G3b), and bespoke street-specific `why` prose with zero template boilerplate.

**Cluster 4 Grand Total:** **8,778 placements** (`c6_9`: 3,077 | `c6_10`: 2,868 | `c6_11`: 2,833) — **0 G0/G1/G3a/G3b/G3c/G3d/G4/G6 errors**, **0 G6 warnings**, **99.58%–100.00% G2 building coverage**, and **100.00% G4 road coverage** (`2,663 / 2,663` polyline samples within 8 m).

---

## c6_9 — 90 Feet Road, Firdaus Masjid Road & Bilal Masjid Bazaar Spine

### Urban Character & Streetscape Composition (3,077 placements)
Chunk `c6_9` (`X ∈ [-1600, -1200]`, `Z ∈ [-400, 0]`, elev `86.8–133.4 m`) captures the dense commercial-residential pulse of **Shri Lal Bahadur Shastri Bhatta Basti** and northern **Shastri Nagar**. Two named community arteries organize the district: **90 Feet Road** cutting diagonally northeast–southwest across the heart of the chunk, and **Firdaus Masjid Road** entering from `c5_9` on the west (`x = -1600`) to meet the inner bazaar grid. Rather than Pass 1's single-object shells, every block now steps up in multi-storey masonry tiers with lived-in upper balconies, rooftop domestic infrastructure, and active street-level retail aprons.

### Hero Landmark — Bilal Masjid Compound (`b93`, `(-1387.6, -197.0)`, 22 pieces)
- **Prayer Hall & Stacked Dome Silhouette:** Oriented at `44°` to address 90 Feet Road directly. Anchored by a central `makrana_white` `heritage.mosque.pishtaq.portal.a` (`y = 101.661`) crowned by a **stacked** `heritage.mosque.dome.onion.a` (`y = 108.370`) and a **stacked** gilded brass `heritage.mosque.finial.crescent.a` (`y = 112.525`). Flanking `heritage.arch.cusped.double.a` prayer hall wings each carry a **stacked** fluted `heritage.mosque.dome.ribbed.a` (`y = 104.707` and `y = 105.131`), backed by twin `interior_arch.arch.mughal_pointed_3m.a` inner veranda arches.
- **Courtyard & Street Threshold:** Centered on a `makrana_white` ablution `heritage.mosque.hauz.tank.a`, enclosed by lime-white boundary walls (`walls_gates.wall.lime_white.h220_w3`) and perforated `heritage.mosque.jali.wide.a` screens. Outside the gate on 90 Feet Road stand a Makrana marble drinking-water pyau (`street.utility.pyau.e`), four heritage lantern standards (`lights.post.heritage.lantern.double.a`, `lantern.hex.a`, `chhatri.a`), and a courtyard shade neem (`vegetation.tree.neem.young`).

### Bazaar Spine, Multi-Storey Fabric & Street Life
- **90 Feet Road & Firdaus Masjid Road Shopfronts:** Layered **115 striped cloth shop awnings** (`soft_cloth.awning.striped_shop_300.a`, `striped_shop_200.a`, `retractable_half.a`, `weathered_bazaar.a`), **53 collapsible shopfront shutters** (`doors.special.collapsible.shopfront_double`, `bazaar_single`, `johari_heavy`, `accordion_partial`), **76 visible apron racks & benches** (`market.display.garment.rack.a/b`, `cosmetic.table.a`, `brass.table.a`, `chips.stand.a`, `furniture.bench.dhaba_plank_worn`), and **118 stacked fascia signboards** (`signage.biz.atm.blue.a`, `emitra.a`, `doctor.b`, `menu.chai.a`, `menu.dhaba.a`, `open.led.a`, plus kirana, tailor, textiles, hardware, jewellers, and sweets boards).
- **Tiered Upper Floors & Rooftops:** Covered **713 / 716 (99.58%)** procedural footprints, stacking **474 upper-storey volumes**, **296 lived-in balconies & jharokha parapets** (`cooler_clothes_300`, `ac_bamboo_300`, `jharokha_parapet.pink_360`, `drying.saree_line_300`, `chai_seating_320`), and **193 rooftop utilities** (Sintex/brick-lid tanks, DTH dishes, ACs, coolers, pigeon coops).
- **Active Street Infrastructure:** **763 road modules** (`1005/1005` = 100.0% G4 coverage), **34 bangle, chai, chaat, paan & produce carts**, **16 overhead JVVNL LT power webs**, **12 pyaus & handpumps**, **63 sodium/cobra streetlamps**, **82 shade trees**, and **48 parked scooters, motorbikes, CNG autos & e-rickshaws**.
- **Demolitions (3 of 716 footprints omitted):** `b688` `(-1202.9, -124.8)` sits inside the 3 m eastern `c7_9` border buffer; `b561` `(-1322.4, -328.0)` and `b48` `(-1243.8, -85.6)` occupy tight triangular road wedges where carriageway clearance takes priority.

---

## c6_10 — Central Shastri Nagar & Bhatta Basti Mixed Mohalla Grid

### Urban Character & Streetscape Composition (2,868 placements)
Chunk `c6_10` (`X ∈ [-1600, -1200]`, `Z ∈ [0, 400]`, elev `76.9–97.6 m`) forms the dense lived-in residential-commercial heart of central **Shastri Nagar** and southern **Bhatta Basti**, bisected by the 8.5 m diagonal collector arterial threading southwest toward `c6_11` and lined by tight 4–6 m neighborhood galis.

### Hero Landmark — Shastri Nagar Hanuman-Shiva Temple (`b267`, `(-1449.7, 297.3)`, 10 pieces)
- **Sanctum & Mandapa:** Built around a raised `buff_sandstone` `heritage.temple.jagati.plinth.a` (`y = 86.341`) carrying a **stacked** `jaipur_pink` `heritage.temple.shikhara.medium.a` (`y = 87.611`) and **stacked** `burnished_gold` `heritage.temple.finial.trishul.a` (`y = 93.951`), paired with an open `makrana_white` four-pillar `heritage.temple.mandapa.pillars4.a`, antique-teak `heritage.temple.bell.frame.a`, `heritage.temple.dhwaja.stambha.a`, `heritage.temple.deep.stambh.a`, weathered pink enclosure walls, and a sacred courtyard peepal (`vegetation.tree.peepal.young`).

### Multi-Storey Mohalla Fabric & Lane Life
- **Stacked 2–3 Storey Masonry Grid:** Covered **697 / 700 (99.57%)** footprints across faded pink, chuna cream, pale ochre, mint-sage, and raw kiln-brick palettes, layering **453 stacked upper floors**, **318 lived-in balconies & drying lines**, **187 rooftop tanks/DTH/AC/cooler assemblies**, **85 neighborhood shop signboards**, **88 cloth awnings**, **44 shutters**, and **62 veranda racks & benches**.
- **Mohalla Utilities & Crossroads:** **707 road modules** (`883/883` = 100.0% G4 coverage), **8 additional neighborhood corner shrines** (`heritage.temple.shrine.small.a/b`), **18 LT power distribution pole webs**, **16 community pyaus & municipal handpumps**, **74 sodium/cobra streetlamps**, **42 neem & peepal shade trees**, **18 street carts**, and **42 parked two-wheelers & autos**.
- **Demolitions (3 of 700 footprints omitted):** `b72` `(-1204.2, 277.8)` straddles the eastern `c7_10` margin clearance zone; `b438` `(-1341.8, 252.1)` and `b238` `(-1475.1, 350.5)` sit inside tight interior gali junctions where full roadbed clearance takes precedence.

---

## c6_11 — Vidyadhar Nagar Road & South Shastri Nagar Arterial Corridor

### Urban Character & Streetscape Composition (2,833 placements)
Chunk `c6_11` (`X ∈ [-1600, -1200]`, `Z ∈ [400, 800]`, elev `71.3–85.3 m`) transitions smoothly from Shastri Nagar residential lanes into the wider 11 m arterial boulevard of **Vidyadhar Nagar Road** heading south toward **Headgevar Circle (`z19`)**. Building elevations brighten into Civil Lines cream (`chuna_white`, `warm_ivory`), mint-sage, and fresh/faded Jaipur pink RCC and stucco residences above ground-floor clinics, pharmacies, pathology labs, and showrooms.

### Arterial Streetscape, Transit Shelters & Solar Rooftops
- **100% Building Coverage & Multi-Storey Layering:** Achieved **598 / 598 (100.00%)** G2 coverage with **0 demolitions**, stacking **441 upper-storey volumes**, **230 modern SS-glass, chevron & lived-in balconies**, **162 rooftop solar arrays, solar water heaters, overhead tanks & ACs** (`rooftop.solar.array.2x2_std`, `3x2_3kw`, `rooftop.solar.heater.etc_200lpd`, `rooftop.bundle.middleclass_tank_solar.a`), **174 medical/clinic/showroom signboards** (`signage.biz.doctor.b`, `doctor.a`, `clinic.timings.a`, `lab.a`, `atm.blue.a`, `emitra.a`, `signage.shop.medical.a`, `led.pharmacy.a`), **179 awnings**, **78 collapsible shutters**, and **132 shopfront display racks & waiting benches**.
- **Bus & Auto Transit Infrastructure:** Placed **14 commuter shelters** along Vidyadhar Nagar Road and its 8.5 m feeder collector — including **4 Jaipur-pink/sandstone JCTSL bus shelters (`street.shelter.busstop.b`)**, **2 `busstop.a`**, **2 `waitingshed.a`**, **2 `queueshed.a`**, and **4 CNG auto-rickshaw stands (`street.shelter.autostand.b` & `autostand.d`)**.
- **Avenue Canopy, Lighting & South Border Stitch (`z = 800`):** **630 road modules** (`775/775` = 100.0% G4 coverage) stitched cleanly across `z = 800` into `z19` Headgevar Circle while holding all non-road structures `>= 3 m` north of `z = 800` and `>= 3 m` inside the `c5_11`/`c7_11` borders. Lined with **42 amaltas, gulmohar & neem avenue trees**, **77 warm sodium/cobra streetlamps**, **10 LT power webs**, **8 pyaus/handpumps**, **14 carts**, and **44 parked scooters, autos, hatchbacks & compact sedans**.



# Zone Z14 — Cluster 5 (Vidyadhar Nagar Road, Firdaus Masjid & Jhotwara East West Edge) — Pass 2 Overhaul Dossier

Cluster 5 forms the western urban spine of Zone Z14 (`X ∈ [-2000, -1600]`, `Z ∈ [-400, 800]`), transitioning from the dense bazaar lanes of Firdaus Masjid Road in the north through the planned residential-commercial blocks of Jhotwara East / Vidyadhar Nagar Sector 5–6 down to the institutional avenue bordering Regional Science Centre (`z18`) and Headgevar Circle (`z19`). Pass 2 replaces Pass 1's single-shed footprints and repetitive `why` strings with **8,806** catalog-only, multi-storey stacked placements (100.0% building coverage, 100.0% road coverage, 0 G3 physical errors, 0 G6 warnings, and 100.0% unique street-specific `why` strings).

## Chunk `c5_9` — Firdaus Masjid Road & Vidyadhar Nagar Road NW Junction

Spanning the northernmost 400 m western tile (`X` `-2000` to `-1600`, `Z` `-400` to `0`, descending from `99.4 m` to `85.2 m`), `c5_9` now holds **3,422** catalog-verified placements covering all **595/595** procedural buildings (`100.0%` G2) and **791/791** road samples (`100%` G4) with zero physical overlaps, zero ground-snap errors, and zero G6 warnings.

- **Firdaus Masjid Landmark Compound (`b135`, `(-1762.6, -106.0)`):** Rebuilt as a 25-piece heritage sanctuary rather than ground-sitting domes. A chuna-white vaulted prayer hall base (`rooftop.structure.mumty.plain_large` + twin flanking `plain_std` wings) carries a **stacked** Makrana-white central onion dome (`heritage.mosque.dome.onion.a`, `y = base_top + 0.01`), topped by a **stacked** gilded crescent finial (`heritage.mosque.finial.crescent.a`), and two **stacked** flanking ribbed domes (`heritage.mosque.dome.ribbed.a`). The street-facing elevation layers a cusped double arcade (`heritage.arch.cusped.double.a`), twin pointed Mughal sanctuary arches (`interior_arch.arch.mughal_pointed_3m.a`), a carved pishtaq gateway (`heritage.mosque.pishtaq.portal.a`), central wuzu ablution hauz tank (`heritage.mosque.hauz.tank.a`), twin full-height corner minarets, sandstone jali screens, chuna-lime courtyard enclosure walls, a Makrana marble drinking-water pyau (`street.utility.pyau.e`), four bronze hexagonal heritage lanterns, and spreading neem shade trees.
- **Bazaar Corners & Multi-Storey Shop-Houses:** Across the 595 footprints, Pass 2 stacks **567 second-storey** and **109 third-storey** masonry volumes in Jaipur pink, ochre sand, chuna white, and raw kiln brick, projecting **133 lived-in balconies** (`cooler_clothes_300`, `chai_seating_320`, `drying.saree_line_240/300`, `jharokha_parapet.pink_240`). Active commercial corners receive **226 shopfront fixtures** (striped awnings, `emitra`/`doctor`/`atm`/`menu.chai`/`lab` fascia signs, display racks, and visicoolers) and **655 rooftop utilities** (Sintex tanks, DTH dishes, split-AC condensers, and summer terrace bundles). Street life adds 38 chai/paan/bangle/veg carts, 55 parked scooters and CNG autos, 45 neem/peepal trees, and 60 sodium/heritage streetlamps.
- **North & West Border Stitching:** Roads stitch cleanly north into `z13` (`z = -400`), west into `z10` (`x = -2000`), and south into `c5_10` (`z = 0`); all non-road placements remain `>= 3.27 m` west of the `c6_9` boundary (`max_x = -1603.27`).

## Chunk `c5_10` — Vidyadhar Nagar Road Mid-Corridor / Jhotwara East

Occupying the central corridor (`Z = 0..400`, terrain easing from `90.4 m` down to `77.2 m`), `c5_10` comprises **2,817** placements with full **462/462** building replacement and **733/733** road-sample coverage (zero G3/G6 issues).

- **Planned Residential–Commercial Fabric:** Transitions south from the dense bazaar into wider Vidyadhar Nagar Sector 5–6 and Jhotwara East plots dressed in Civil Lines cream (`chuna_white`), mint-sage (`mint_teal`), faded Jaipur pink, and ochre sandstone trim. Pass 2 stacks **450 second-storey** and **93 third-storey** concrete-slab and lift-room volumes across all 462 plots, projecting **109 cantilevered modern and planted balconies** (`cantilever.ss_glass_240`, `planter.masonry_ledge_300`, `livedin.ac_bamboo_300`, `cantilever.chevron_300`).
- **Rooftop Solar & Ground-Floor Clinics/Showrooms:** Terraces carry **484 stacked rooftop assemblies**, emphasizing elevated solar pergolas (`rooftop.solar.array.pergola_3x2`, `pergola_2x2`, `3x2_3kw`), 1500L–2000L Sintex water tanks, and twin/stacked AC condenser banks. Street-facing ground bays add **187 commercial shopfront elements**—clinic timings, doctor/lab/ATM/advocate fascia signs, retractable awnings, wooden/steel shop counters, shelves, and wooden waiting benches.
- **Commuter Auto Stand & Avenue Canopy:** Anchored along Vidyadhar Nagar Road (`(-1880.2, 290.4)`) by a covered JCTSL auto-rickshaw stand (`street.shelter.autostand.b`), queued CNG autos, a JMC water pyau, a masala chai tapri cart, and Swachh Bharat twin bins. The avenue is shaded by 61 neem, gulmohar, and amaltas trees paired with 59 warm sodium and LED cobra streetlamps, 24 street vendor carts, and 55 parked hatchbacks, Ambassadors, autos, and scooters. Non-road geometry clears the `c6_10` seam at `max_x = -1603.30`.

## Chunk `c5_11` — Vidyadhar Nagar Road SW Approach to Science Park (`z18`) & Headgevar Circle (`z19`)

Covering the southern institutional gateway (`Z = 400..800`, elevation `73.7 m` to `83.8 m`), `c5_11` delivers **2,567** placements achieving **386/386** footprint coverage and **756/756** road samples with a clean QA pass across all gates.

- **Institutional & Park-Edge Blocks:** Borders the Regional Science Centre (`(-2030, 729)` in `z18`) and guides the 11 m Vidyadhar Nagar arterial south toward Headgevar Circle (`(-1534, 829)` in `z19`). Multi-storey cream, mint-sage, and buff sandstone institutional-residential blocks (**253 second-storey** and **31 third-storey** stacks, **46 balconies**) are crowned by **534 rooftop arrays and heritage accents**—large 3×2 and 4×2 solar pergolas (`rooftop.solar.array.pergola_3x2/4x2`, `4x2_5kw`) paired with ornamental sandstone rooftop chhatris (`heritage.chhatri.rooftop.small.a/b`, `bangla.a`, `cluster.a`).
- **Science Park Transit Hub & Shaded Edge:** Features a Jaipur-pink JCTSL bus shelter (`street.shelter.busstop.b` at `(-1960.4, 705.2)`), covered auto shelter (`street.shelter.autostand.d` at `(-1950.2, 720.4)`), Kota-stone benches, sandstone planter troughs, magenta bougainvillea clusters, solar park lamps (`lights.post.solar.park.a`), and stainless-steel twin bins lining the parkway.
- **Sector 8 Neighborhood Temple Shrine (`b70`, `(-1783.8, 693.4)`):** Assembled as a three-tier stacked sandstone shrine—jagati plinth (`heritage.temple.jagati.plinth.a`) supporting a stacked four-pillar mandapa (`heritage.temple.mandapa.pillars4.a`) crowned by a stacked ribbed dome (`heritage.temple.dome.ribbed.a`), flanked by a medium shikhara spire, deep-stambh lamp pillar, brass bell entrance frame, courtyard peepal tree, and sandstone drinking-water pyau.
- **South & West Gateway Stitching:** Carries the 11 m and 8.5 m carriageways flush to `z18` (`x = -2000`) and `z19` (`z = 800`), keeping every non-road placement west of `-1603.36` along the `c6_11` border.


