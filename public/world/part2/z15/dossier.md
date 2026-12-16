# Zone Z15 Dossier — Gaitor Chhatris & North Bank (Pass 4 — 1:1 GTA-6 Lived-In City)

Zone `z15` replaces all **1,692 / 1,692** procedural buildings and **1,793 / 1,793** road samples with **53,663** deliberate, collision-free, ground-snapped placements spanning **18 catalog categories** and **306 unique catalog objects**, grounded in real Jaipur geography (`public/world/part2/z15/notes.md`), `docs/PART2-WORLD-SPEC.md`, and `fleet/reports/part1-w22-THEME.md`.

## Architectural & Street-Craft Standards Implemented (Pass 4)
- **Enclosed Plumb Multi-Storey Buildings (2F–3F):** Every footprint is enclosed with contiguous 3 m wall bays, 4 corner masonry piers, plumb stacked upper floors (`G3a is_declared_stack`), solid `3×3 m` flat terrace roof slabs (`theme.roof.*`), carved haveli doors/shop shutters (`1,679`), and rooftop life (`695`).
- **True Multi-Storey Jaipur Facade Craft:** Over **3,100** upper-storey facade attachments seated cleanly on wall-top rims (`G3b sits_on`): **1,877** Rajasthani cusped-arch/shuttered/jali windows & bracketed window AC units, **489** carved bazaar & haveli *jharokhas* (`bangladar_dome_240`, `triple_arch_220`, `lit_lamps_220`, `pink_plaster_160`), **766** Jaipur heritage shopfront & marble business signboards, and spilling upper-balcony bougainvillea.
- **Visible Street-Level Interiors (SPEC §4):** **471** ground-floor interior furniture pieces (`charpais`, `chowkis`, Godrej steel almirahs, carved teak chairs, shop counters, visi-coolers, cash gallas) and **81** appliances/decor pieces placed inside building interiors visible through open doors and shutters.
- **Lived-In Jaipur Street Craft:** **432** parked Activas, Splendors, Royal Enfields, milk/tiffin bicycles, CNG/cargo autos, and cycle rickshaws tucked against heritage walls; **362** Murtikar marble workbenches, white marble chip mounds, marigold garland carts, chai tapris, and bazaar vendors; **249** vermilion Hanuman-Shiva corner shrines, stone benches, handpumps, and heritage street signs; **35** overhead Jaipur utility pole & wire bundles; and **1,160** sacred Pipal, Neem, Amaltas, Banyan, terracotta marigold planters, bougainvillea, and Aravalli kikar flora.
- **Gaitor Ki Chhatriyan Hero Sanctuary:** Continuous fortified sandstone & merlon enclosure, corner bastions, Kota stone courtyard paving, grand Pol gateway, cloister arcades, royal baradari pavilion, Pipal Avenue, marigold flower-sellers, and strict `>= 9.5 m` clearance around all 6 existing Gaitor Hero GLBs.
- **Continuous Zero-Gap Roads:** All real corridors (`New Rambah Road`, `Brahmpuri Road`, `Tanaji Marg`, `Mangala Road`) laid at 5.0 m module pitch with 100.0% road sample coverage (`1,793 / 1,793`) and stitched across all zone borders.

## Zone Summary Table
| Chunk | Placements | Buildings | Road Samples | Focus |
| --- | ---: | ---: | ---: | --- |
| `c10_8` | 1,314 | 34 | 69 | Gaitor West Courtyards, Priests' Quarter & Nahargarh Eastern Foothill |
| `c10_9` | 3,368 | 129 | 14 | Nahargarh Eastern Escarpment & Upper Brahmapuri Foothill Terraces |
| `c10_10` | 12,626 | 458 | 272 | New Rambah Road Western Foothill Strip & Brahmapuri West North Bank |
| `c11_8` | 1,781 | 36 | 182 | Gaitor Great Chhatri Forecourt, Pipal Avenue, Marigold Gate & Garh Ganesh Spur |
| `c11_9` | 17,862 | 555 | 639 | Brahmapuri Core, New Rambah Road & Brahmpuri Road Murtikar Stone-Carver Quarter |
| `c11_10` | 16,712 | 480 | 617 | South Brahmapuri Heritage Bazaar, Tanaji Marg & Chandpole Ghati Approach |

## Chunk `c10_8` — Gaitor West Courtyards, Priests' Quarter & Nahargarh Eastern Foothill
Anchors the western half of Gaitor Ki Chhatriyan beneath Nahargarh's steep quartzite scarp (elev 59.7–194.9 m). We enclosed Chhatri A, Chhatri D, and Chhatri E inside a continuous fortified Dholpur/Jodhpur sandstone perimeter wall with round corner bastions and hand-laid Kota courtyard flagstones, keeping every hero GLB clearance radius untouched. North of the royal enclosure, the priests' mohalla (`b11–b15`) pairs weathered Jaipur-pink haveli shells, carved indigo doors, upper-floor bangladar jharokhas (`16`), Rajasthani arch windows (`63`), and visible Makrana marble home mandirs/charpais (`22` furniture, `5` decor) with parked two-wheelers (`21`), marigold/chai stalls (`13`), and dense Pipal/Neem/Aravalli hillside flora (`206`).

- **Total placements:** 1,314 across `walls_gates` (643), `roads` (226), `vegetation` (206), `windows` (63), `doors` (31), `furniture` (22), `vehicles` (21), `theme` (19), `stairs_balconies` (16), `market` (13), `signage` (12), `street` (11), `rooftop` (11), `heritage` (9), `decor` (5), `lights` (4), `power_infra` (2)
- **Border stitching:** Connects east across `x = 400` directly into Gaitor Main Courtyard (`c11_8`) and south across `z = -400` into Nahargarh foothill terraces (`c10_9`).
- `heritage.fort.bastion.round.base.a` at `(370.0, -468.0)`: Northwest fortified sandstone corner bastion guarding the western Gaitor royal enclosure below Nahargarh cliffs.
- `heritage.arch.cusped.double.a` at `(379.91, -443.59)`: Twin cusped Mughal-Rajput arch framing the shaded western cloister walk between Chhatri A and Chhatri E.
- `vegetation.tree.peepal.sacred_hero` at `(361.5, -434.0)`: Ancient sacred pipal canopy anchoring the outer western shrine terrace where temple priests gather at dawn.
- `vegetation.tulsi.jaipur_sandstone_hero` at `(387.5, -460.8)`: Carved red sandstone tulsi vrindavan planter centered beside the northern priestly courtyard step.
- `street.bench.stone.slab.a` at `(381.6, -426.5)`: Hand-dressed stone pilgrim bench overlooking the Kota-paved cenotaph promenade.

## Chunk `c10_9` — Nahargarh Eastern Escarpment & Upper Brahmapuri Foothill Terraces
Spans the dramatic slope rising from upper Brahmapuri toward Nahargarh Fort (elev 57.6–208.3 m), replacing all 129 procedural footprints. Upper hillside dwellings (`x < 320`) step down the Aravalli contours in stone-rubble, lime-white, and peeling-plaster masonry capped with weathered Mangalore/terracotta/lime terrace slabs and corner masonry piers, while lower eastern terraces (`x > 320`) transition into Jaipur-pink Brahmapuri residences layered with upper shuttered/arch windows (`74`), carved jharokhas (`21`), ground-floor charpais/almirahs (`42`), and outdoor marble workbenches (`23`). Dry kikar scrub, agave, and aloe (`186` vegetation) stabilize the steep western ridge above the 14 stone foothill road samples.

- **Total placements:** 3,368 across `walls_gates` (2,694), `vegetation` (186), `doors` (128), `theme` (97), `windows` (74), `rooftop` (46), `furniture` (42), `market` (23), `stairs_balconies` (21), `roads` (20), `signage` (19), `street` (6), `vehicles` (6), `decor` (3), `lights` (2), `power_infra` (1)
- **Border stitching:** Stitches east into dense Brahmapuri Core (`c11_9`) and south into New Rambah Road West (`c10_10`).
- `market.shop.counter.marble.a` at `(387.46, 4.52)`: Outdoor Makrana marble idol and carved lintel workshop table on the upper Brahmapuri foothill edge.
- `vegetation.pebble.white_marble_chips` at `(366.07, -336.98)`: Freshly chiseled white marble rubble mound outside a hilltop murtikar yard along the eastern slope.
- `rooftop.structure.mumty.heritage_pink` at `(338.79, -241.71)`: Pink lime-plastered staircase mumty crowning a stepped mid-escarpment residence.
- `vegetation.tree.kikar.dry_scrub` at `(35.0, -365.0)`: Hardy Aravalli thorny kikar scrub stabilizing the exposed western quartzite scarp below Nahargarh.
- `rooftop.life.pot.tulsi_pink` at `(356.24, -253.17)`: Terracotta-pink domestic tulsi pot set on a sunlit hillside terrace parapet.

## Chunk `c10_10` — New Rambah Road Western Foothill Strip & Brahmapuri West North Bank
Bridges the lower Nahargarh foothill apron down to the flat north-bank urban floor (elev 44.2–169.9 m), replacing all 458 footprints and 272 road samples including the western sweep of `New Rambah Road`. Arterial plots along `New Rambah Road` carry multi-storey commercial shop-houses with striped bazaar awnings (`131`), hand-painted terracotta & marble signboards (`216`), Rajasthani windows & AC units (`479`), carved jharokhas (`111`), visible ground-floor shop interiors (`108` furniture, `25` decor), parked scooters/autos (`72`), bazaar vendor carts (`71`), and corner shrines & street fixtures (`38`).

- **Total placements:** 12,626 across `walls_gates` (9,687), `windows` (479), `doors` (453), `roads` (430), `theme` (384), `signage` (216), `vegetation` (188), `rooftop` (180), `soft_cloth` (131), `stairs_balconies` (111), `furniture` (108), `vehicles` (72), `market` (71), `lights` (48), `street` (38), `decor` (25), `power_infra` (5)
- **Border stitching:** Stitches `New Rambah Road` smoothly east into `c11_10` and south toward `z20` (Chandpole & West Walled City) and west toward `z11`.
- `rooftop.bundle.oldcity_haveli.a` at `(77.34, 391.07)`: Traditional walled-city haveli terrace cluster with stone parapet, water pots, and charpai on the western apron.
- `soft_cloth.awning.striped_shop_300.a` at `(140.64, 394.19)`: Sun-bleached striped bazaar canopy overhanging a busy New Rambah Road hardware and cloth shopfront.
- `rooftop.tank.stand.1000l_rcc_slab` at `(82.81, 390.0)`: Elevated 1000 L concrete overhead water-tank stand serving a three-storey north-bank family flat.
- `rooftop.life.clothesline.bamboo_span` at `(96.67, 396.78)`: Bamboo-poled rooftop drying line strung across a west Brahmapuri residential terrace.
- `rooftop.structure.mumty.compact_old` at `(396.26, 400.29)`: Compact lime-washed stair headhouse marking the southeastern residential threshold into Chandpole approach.

## Chunk `c11_8` — Gaitor Great Chhatri Forecourt, Pipal Avenue, Marigold Gate & Garh Ganesh Spur
Frames Sawai Jai Singh II's 20-pillar Makrana marble Great Chhatri alongside Chhatri B and Chhatri C with a grand Jaipur-pink Pol gateway (`heritage.fort.gate.frame.a`), flanking cusped cloister arcades, a royal sandstone baradari pavilion, continuous Kota flagstone paving, and a bustling marigold garland & chai forecourt (`24` market, `56` pilgrim/local vehicles, `22` shrines & stone benches) along `Mangala Road` (Pipal Avenue). Eastward, `New Rambah Road` opens into northern marble showrooms (`28` signboards, `64` windows, `21` jharokhas, `30` interior pieces) and Krishna Nagar lanes, while the northern 171 m ridge spur is crowned by Garh Ganesh and Aravalli greenery (`184` vegetation).

- **Total placements:** 1,781 across `walls_gates` (851), `roads` (397), `vegetation` (184), `windows` (64), `vehicles` (56), `doors` (32), `furniture` (30), `signage` (28), `theme` (26), `market` (24), `street` (22), `stairs_balconies` (21), `soft_cloth` (13), `rooftop` (11), `heritage` (10), `lights` (6), `decor` (3), `power_infra` (3)
- **Border stitching:** Connects west to `c10_8` across the Gaitor courtyard seam, north to `z12` (Man Sagar South), east to `z16`, and south to `c11_9`.
- `heritage.fort.gate.frame.a` at `(423.08, -403.38)`: Monumental Jaipur-pink Pol entrance portal opening from Pipal Avenue directly onto Sawai Jai Singh II's Great Chhatri.
- `heritage.chhatri.baradari.a` at `(442.0, -420.0)`: Twelve-columned royal sandstone baradari pavilion overlooking the eastern Gaitor garden lawn.
- `heritage.haveli.court.arcade.a` at `(418.0, -404.3)`: Continuous scalloped Rajput cloister arcade flanking the main ceremonial ticket and shoe-stand courtyard.
- `market.cart.flower.garland.a` at `(431.8, -401.2)`: Pushcart heaped with bright orange marigold and rose garlands serving morning pilgrims outside the main Pol.
- `heritage.chhatri.lantern.hang.a` at `(423.5, -408.5)`: Wrought-iron heritage hanging lantern illuminating the entry vestibule for twilight and night lighting passes.

## Chunk `c11_9` — Brahmapuri Core, New Rambah Road & Brahmpuri Road Murtikar Stone-Carver Quarter
The dense heart of Zone Z15 (elev 44.1–68.3 m), replacing all 555 procedural buildings and 639 road samples across `New Rambah Road`, `Brahmpuri Road`, and 105 interlocking mohalla *gallis*. Every building combines enclosed 2F–3F masonry shells with **613** Rajasthani arch/shuttered windows & AC units, **162** carved jharokhas, **262** shopfront & marble-plate signboards, **132** visible ground-floor interior pieces, and **23** appliances. Along `Brahmpuri Road`, **135** Murtikar marble workbenches, chip piles, and bazaar carts, **139** parked two-wheelers & cargo autos, **87** vermilion Hanuman-Shiva shrines, stone benches & handpumps, **12** overhead Jaipur power webs, and **232** Pipal/Neem/marigold/bougainvillea placements bring the historic stone-carver quarter to life.

- **Total placements:** 17,862 across `walls_gates` (13,708), `roads` (859), `windows` (613), `doors` (555), `theme` (471), `signage` (262), `vegetation` (232), `rooftop` (221), `stairs_balconies` (162), `soft_cloth` (160), `vehicles` (139), `market` (135), `furniture` (132), `lights` (91), `street` (87), `decor` (23), `power_infra` (12)
- **Border stitching:** Stitches `New Rambah Road` and `Brahmpuri Road` continuously north into `c11_8`, south into `c11_10`, and east toward `z16` (Subhash Chowk).
- `rooftop.structure.mumty.sandstone_chhatri` at `(408.19, -101.37)`: Domed sandstone rooftop chhatri-mumty crowning a merchant haveli near the New Rambah Road curve.
- `rooftop.structure.mumty.modern_slab` at `(410.46, -90.59)`: Concrete-slab rooftop stair tower reflecting late-20th-century additions woven into historic Brahmapuri.
- `rooftop.life.clothesline.parapet_bracket` at `(403.37, -19.37)`: Iron parapet-bracketed laundry line overlooking the dense central Brahmapuri mohalla lanes.
- `soft_cloth.awning.striped_shop_200.a` at `(399.03, -114.11)`: Compact striped cloth shade shielding a marble-carving tool and incense stall along the arterial frontage.
- `rooftop.structure.mumty.heritage_pink` at `(406.77, -119.23)`: Geru-pink stair cabin anchoring the skyline silhouette along northern Brahmpuri Core.

## Chunk `c11_10` — South Brahmapuri Heritage Bazaar, Tanaji Marg & Chandpole Ghati Approach
Carries the north-bank fabric down to the walled-city threshold (elev 42.6–57.8 m), replacing all 480 footprints and 617 road samples spanning `Brahmpuri Road`, `New Rambah Road`, and `Tanaji Marg` descending toward Chandpole. Arterial frontages layer weathered Jaipur-pink haveli shells with **584** Rajasthani windows & AC units, **158** carved jharokhas, **229** bazaar & heritage signboards, **137** visible ground-floor interiors (`22` decor), **138** parked scooters/motorcycles/autos, **96** sabzi carts, chai tapris & bangle stalls, **85** corner shrines, benches & handpumps, **12** overhead heritage power drops, **164** shade trees & bougainvillea, and **84** 2200K sodium streetlamps.

- **Total placements:** 16,712 across `walls_gates` (12,820), `roads` (887), `windows` (584), `theme` (489), `doors` (480), `signage` (229), `rooftop` (226), `vegetation` (164), `stairs_balconies` (158), `vehicles` (138), `furniture` (137), `soft_cloth` (101), `market` (96), `street` (85), `lights` (84), `decor` (22), `power_infra` (12)
- **Border stitching:** Stitches `Brahmpuri Road` and `Tanaji Marg` within 2 m of the southern `z = 400` border into `z20` (Chandpole & West Walled City).
- `rooftop.parapet.coping.sandstone_2m` at `(452.85, 326.46)`: Dressed red sandstone parapet coping edging a prominent Tanaji Marg heritage bazaar terrace.
- `rooftop.parapet.brick.3m` at `(444.77, 349.61)`: Exposed kiln-brick parapet wall distinguishing a modest residential walkup off South Brahmapuri Road.
- `rooftop.antenna.dth.parapet_pole` at `(402.38, 284.62)`: Rooftop DTH satellite dish pole adding authentic everyday Jaipur silhouette detail above the southern gallis.
- `rooftop.structure.mumty.sandstone_chhatri` at `(408.79, 375.85)`: Ornate domed terrace pavilion marking a prominent merchant residence near the Chandpole Ghati approach.
- `rooftop.tank.stand.1000l_rcc_slab` at `(459.2, 347.2)`: Concrete overhead water tank platform supporting a multi-family tenement block along Brahmpuri Road.

---

## Part 5 — Work Order 8 Rebuild & Quality Pass 2 Summary (`z15`)
- **Ground & Burial Remediation:** Zeroed all midpoint road burials (`Bmid: 33 -> 0`, `Ball: 1 -> 0`) and building/root burials (`rootB: 83 -> 0`), reduced floating roots from `376 (20.58%)` to `30 (1.66%)`, added sandstone/asphalt `groundOverrides` in `z15/zone.json`, and cut `qa_zones.py` errors from `1,045` down to **`0` errors** (`52,807` placements).
- **Gaitor Chhatris & Brahmapuri Quality Pass 2:** Installed custom `handmade_p5w8` Makrana marble chhatri pavilions, red-sandstone chabutra plinths, kund basin, ghat steps, and continuous Jaipur compound walls across `c10_8`/`c11_8`. Removed diagonal terrain-clipping slabs on sloped `z15` streets (`c10_9`, `c11_8`, `c11_9`, `c11_10`) and enriched Brahmapuri bazaars and chowks with peepal/neem/gulmohar trees, bangle/chaat/coconut/fruit carts, auto-rickshaws, cast-iron benches, and night diyas. Verified 100% PASS across all `z15` and debt-closeup frames in `fleet/part5/w8/vision-ledger.jsonl`.
