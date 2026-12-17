# Zone Z22 Dossier — MI Road & Ram Niwas East (Part 5 W17 Iteration 3 Rebuild)

Zone Z22 spans 9 chunks across central-east Jaipur (`c14_12` through `c16_14`, world rect `x ∈ [1600, 2800]`, `z ∈ [800, 2000]`), rebuilt in Part 5 Work Order 17 (`part5/w17`) to a GTA-6 visual and geometric bar: **15,647 placements**, **7,782 / 8,352 (93.2%)** enclosed 3D building coverage on real OSM footprints, **100%** road polyline coverage, **104** unique catalog refs (strictly below `GEO_CACHE_MAX = 512`), **0 QA errors** (`G0–G6`), **0.00% road center buried (`Bmid`)**, and **0.22% road center floating (`Fmid`)** (down from 1.57% buried / 3.78% floating and 2,194 QA errors in V0.21).

## Part 5 W17 Look Bible & Architectural Overhaul (Iteration 3)
1. **360-Degree Solid Enclosed Architecture (Zero Blank Cubes, Zero Hollow `theme.wall` Flats):** Replaced all 35,380 hollow 2D `theme.wall.*` flats from V0.21 with solid enclosed 3D Jaipur architecture across **14 bespoke `handmade_p5w17` recipes** and **5 upgraded `handmade_z22.building.*` recipes** (`jaipur_grand_showroom`, `mi_road_arcade_block`, `jaipur_haveli_solid`, `bazaar_shop_row`, `mohalla_house_solid`, `chaupar_corner_shop`, `haldion_jeweller_haveli`, `mi_road_70s_block`, `mi_road_restaurant_block`, `ramganj_bazaar_bay`). Every building sits on a grounded stone plinth with corner pilasters, 4-sided framed windows + sandstone sills + chajjas, recessed colonnades/shopfronts, backlit fascias, crenellated parapets, and rooftop mumties/chhatris.
2. **Palette & Material Fidelity:** Jaipur terracotta-pink (`c01–c08`) and buff/ochre sandstone (`c12–c18`) dominate architecture, contrasted with crisp lime-white cornice bands, warm carved teak shutters, dark Kota stone plazas, and manicured monsoon/winter greens in Ram Niwas East. Raw tan dirt-as-default is eliminated via `zone.json` `groundOverrides` (Ram Niwas lawns, MI Road Kota footpaths, Ramganj Chaupar Kota plaza, Ganesh Mandir buff sandstone courtyard, Gulzar Masjid Kota slate courtyard).
3. **Ground War & Road Clearance:** Every road slab is height-snapped against both the DEM and coarse terrain mesh (`Bmid = 0.00%`, `Ball = 0`, `Fmid = 0.22%`). All streetscape placements (compound walls, retaining terrace walls, lamps, trees, vehicles, market stalls) pass a 2D polyline clearance check against the full OSM road network so no wall or prop crosses an intersecting lane, plus a `0.18 m` corner slope guard on flat plaza/footpath tiles.
4. **Dense Living Jaipur Streetscape & Night Readability:** Populated arterials and lanes with **1,074 warm emissive heritage streetlamps** (MI Road bazaar lamps, triple-globe & chhatri heritage posts, sandstone planter-lamps), **219 glowing shop signs & bazaar arches**, **470 parked Jaipur vehicles** across 16 classes (CNG & decorated autos, Activa/Vespa/Chetak scooters, Royal Enfield/Splendor bikes, Ambassador taxis, modern hatchbacks/SUVs, Jaipur city & tourist buses, cycle/e-rickshaws), **308 avenue trees** (gulmohar, amaltas, neem, arjuna, peepal, ashoka, palms), **123 flowerbeds/planters/bougainvillea**, and **209 roadside market carts & JCTSL bus shelters**.

## Per-Chunk Architectural Record

### Chunk c14_12 — MI Road West, Ram Niwas East North, Dariba Pan & Subhash Chowk South (1,823 placements, 93.5% G2, 100% G4)
- **Hero Precinct:** Ram Niwas East grand pink sandstone garden gate (`1624, 1060`), manicured lawn parterres, red-sandstone perimeter wall, triple-globe promenade lamps, sandstone pedestal planters, marigold/hibiscus flowerbeds, cast-iron benches, and gulmohar/amaltas/palm canopy along the Albert Hall axis.
- **Commercial Fabric:** 3-storey `jaipur_grand_showroom` and `mi_road_arcade_block` colonnades along MI Road and Bramha Marg, transitioning into terracotta-pink havelis along Dariba Pan and Basatiyon Ka Rasta. Houses Part-4 debt vignettes (`cu01` halwai bhatti & LPG cylinder; `cu07` cold-drink crates & chai tapri).

### Chunk c14_13 — Ram Niwas Bandstand / Albert Hall East Pavilion, Ramganj West & Khavas Ji Ka Rasta (1,654 placements, 92.3% G2, 100% G4)
- **Hero Precinct:** Indo-Saracenic Ram Niwas Bandstand (`1625, 1252`), Albert Hall East golden-hour heritage pavilion (`1614, 1294`) flanked by twin sandstone cupolas (`1614, 1276` & `1614, 1312`), bougainvillea arch trellises, marigold/hibiscus beds, and chhatri lamps.
- **Commercial Fabric:** Pink-kerb bazaar arcades and modernist MI Road blocks along Ramganj Bazaar West, dense mohalla residences along Khavas Ji Ka Rasta and Kawatiyo Ka Khurra, continuous pink-terracotta compound wall along the `gd03` ground-audit street, and Part-4 `cu04` overflow-tank wall bundle.

### Chunk c14_14 — Haldion Ka Rasta, MSB Ka Rasta, Ghee Walon Ka Rasta & Dhada Market (1,670 placements, 95.2% G2, 100% G4)
- **Ground Fix:** Remediated the deepest-buried baseline road corridor (`st05`/`gd01` at `1803.9, 1750.2`) to `0` center-buried slabs, flanked by coursed sandstone retaining terrace walls on sloped shoulders.
- **Urban Fabric:** Jeweller havelis (`haldion_jeweller_haveli`) and 360-degree `mohalla_house_solid` courtyard residences across Haldion Ka Rasta and Dhada Market with backlit shop boards and warm twin-globe lane lamps.

### Chunk c15_12 — Basatiyon Ka Rasta East, Niway Mahant Ka Rasta & Dayanand Marg North (1,752 placements, 90.9% G2, 100% G4)
- **Urban Fabric:** MI Road showrooms and restaurant blocks along Dayanand Marg North stepping into dense old-Jaipur mohalla havelis and bazaar bays along Basatiyon Ka Rasta East and Niway Mahant Ka Rasta, with zero buried road slabs (`Bmid = 0`, `Fmid = 0`).

### Chunk c15_13 — Ramganj Chaupar Hub & Ramganj Bazaar Commercial Spine (1,685 placements, 93.0% G2, 100% G4)
- **Hero Precinct:** Grounded Ramganj Chaupar ensemble (`2228.8, 1456.4`) anchored by the octagonal pink-stone fountain, 4 symmetric 360-degree `chaupar_corner_shop` blocks, halwai sweet counter, kulfi/ice-cream kiosk, marigold garland & chaat carts, heritage stone pyau, marigold flowerbeds, cast-iron benches, and a ring of alternating triple-globe lamps and sandstone planter-lamps.
- **Ground Fix:** Eliminated the baseline highest-float road junction (`ix02`/`gd02` at `2153.7, 1584.0`) and populated Part-4 debt vignettes (`cu02` dhaba bhatti/patila; `cu05` chipped steel bollard; `cu08` roasted corn bhutta cart).

### Chunk c15_14 — Ghat Darwaja Bazaar Road, Ghee Walon Ka Rasta East & Dhada Market East (1,782 placements, 92.2% G2, 100% G4)
- **Urban Fabric:** Continuous Ghat Darwaja terracotta-pink bazaar shop rows and jeweller havelis leading east toward Ghat Gate, lined with glowing shop signs, parked autos/scooters/rickshaws, chai/fruit/veg carts, and warm heritage lamps.

### Chunk c16_12 — Shri Siddh Ganesh Mandir Hero Precinct & Surajpol North (1,787 placements, 95.2% G2, 100% G4)
- **Hero Precinct:** Grounded Shri Siddh Ganesh Mandir sanctum pavilion (`2672.9, 949.7`) inside a continuous pink-terracotta compound wall with carved teak double gate, buff-sandstone courtyard paving, chhatri lamps, brass diya stands, sacred peepal tree, marigold flowerbeds, and gate prasad/garland stall (`cu09` fruit display steps).
- **Ground Metrics:** `0` center-buried and `0` center-floating road slabs across all 538 road placements.

### Chunk c16_13 — Surajpol Bazaar Road, Surajpol Anaj Mandi & Galta Road East (1,526 placements, 93.7% G2, 100% G4)
- **Urban Fabric:** Surajpol Bazaar pink-kerb arcades and wholesale grain/spice trading bays with parked autos, e-rickshaws, and market carts along Ghat Gate & Galta Road East (`0` center-buried, `0` center-floating roads; Part-4 `cu03` roadside bhatti & kadhai stall).

### Chunk c16_14 — Gulzar Masjid Hero Precinct & Ghat Darwaja East (1,968 placements, 93.2% G2, 100% G4)
- **Hero Precinct:** Grounded Gulzar Masjid domed prayer hall (`2530.7, 1867.3`, zero floating domes), Makrana marble pishtaq entrance arch (`2530.7, 1875.3`), twin flanking sandstone cupolas, slate courtyard paving, continuous compound walls, sandstone planter-lamps, courtyard date palms, and Part-4 `cu06`/`cu10` vignettes.
- **Ground Metrics:** `0` center-buried and `0` center-floating road slabs across all 308 road placements on the steepest eastern terrain.

## Boundary Seam Notes (for Orchestrator Merge)
- **West seam (`x = 1600`, `c14_12`/`c14_13` -> Ram Niwas West / Albert Hall):** Ram Niwas East manicured lawn `groundOverrides`, garden gate, bandstand, and Albert Hall East pavilion terminate cleanly inside `x >= 1608` facing west toward the main Albert Hall axis.
- **North seam (`z = 800`), South seam (`z = 2000`), East seam (`x = 2800`):** All road slabs terminate cleanly within `0.5 m` of chunk borders at exact heightfield elevation (`Bmid = 0`); no placements spill outside `c14_12..c16_14`.
- **Unplaced OSM footprints (~6.8%):** Exclusively tiny slivers (`< 3 m`) or footprints that would physically overlap adjacent roads or hero landmark courtyards; omitted intentionally to guarantee `0` G3a collision errors and clean street clearances.