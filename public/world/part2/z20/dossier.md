# Zone Z20 Dossier — Chandpole & West Walled City (Pass 3 Full-Enclosure GTA-6 1:1 Rebuild)

- **Zone:** `z20` — Chandpole & West Walled City (`c10_11`..`c10_14`, `c11_11`..`c11_14`)
- **World Bounds:** X `0..800 m`, Z `400..2000 m` (8 × 400 m chunks)
- **Final Total Placements:** **76,605** across **458** unique catalog refs in **18** categories
- **Building Footprint Coverage (G2):** **4,394 / 4,394 (100.0%)** — every real Jaipur building footprint rebuilt as a full-width `W × D` OBB 3D enclosed multi-storey structure with front facade bays, side/rear enclosure walls, upper-floor tiers, rooftop parapets, water tanks/clutter, open-shop interiors, weathering overlays (`theme.overlay.*`), arched windows/jharokhas, sandstone chajjas, striped awnings, and hand-painted signage.
- **Road Coverage (G4):** **4,930 / 4,930 (100.0%)** across all 8 chunks, grounded to real Jaipur street names (`Chandpol Bazaar`, `Chhoti Chaupar`, `Tripolia Bazaar`, `Kishanpole Bazar Road`, `Gangauri Bazaar`, `Brahmpuri Road`, `Nahargarh Fort Road`, `Khajane Walon Ka Rasta`, `Paliwalon Ka Rasta`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`, `Jai Lal Munshi Ka Rasta`, `Baba Harish Chandra Marg`, `Khejron Ka Rasta`, `Bhindo Ka Rasta`, `Mishra Rajaji Ka Rasta`, `Maniharon Ka Rasta`, `Goghon Ka Rasta`, `Lalji Sand Ka Rasta`, `Vishnu Marg`, `Tanaji Marg`, `New Rambah Road`).
- **Four Real Landmarks:**
  1. **Chandpol Gate & Chandpole Hanuman Temple** (`c10_13`, `x=335.2, z=1554.8`) — fortified Pink City western gateway, saffron shikhara, orange *dhwaja* flag at LOD0, marigold garland market spillover, and dense scooter parking.
  2. **Choti Chaupar** (`c11_14`, `x=568.8, z=1689.7`) — quieter western chaupar square with central octagonal island, paan kiosks, coconut-water & chai tapris, balloon/flower carts, and surrounding pink veranda bazaars.
  3. **Iswari Lat (Sargasuli)** (`c11_14`, `x=776.4, z=1620.8`) — 7-storey yellow-ochre octagonal victory minaret rising above Tripolia/Atish Market.
  4. **Ishwar Singh Ji Chatri** (`c11_12`, `x=721.8, z=1171.3`) — raised plinth Makrana marble cenotaph in the Jai Niwas / Gangauri north garden precinct framed by flanking chhatris, *jali* walls, lotus fountain, and dusty olive neem/peepal/gulmohar canopy.

---

## Cluster C — `c10_11` (Kachhi Basti & Nahargarh Foothills) & `c10_12` (North Walled Residential)

## c10_11 — Kachhi Basti & Nahargarh Foothill Edge (x=0..400 m, z=400..800 m)

### District Character & Topography
Chunk `c10_11` captures the northernmost western edge of Jaipur's old city where the disciplined Purani Basti street grid breaks apart against the steep quartzite skirt of Nahargarh hill. Terrain rises sharply from **45.4 m** in the southern flats to **91.7 m** along the upper Aravalli slopes (mean 53.2 m). Rather than uniform pink plaster, the built fabric shifts progressively with elevation: below 54 m, fading rose-plaster houses still echo the Worn Pink Core, while the upper terraces switch to unplastered red kiln brick (`walls_gates.wall.brick_red.*`), dry-laid and mortar-patched Aravalli rubble stone (`walls_gates.wall.stone_rubble.*`), grey cement patches (`walls_gates.wall.mixed_patch.*`), lime-washed brick (`walls_gates.wall.brick_painted.*`), and woven bamboo privacy screens (`walls_gates.fence.bamboo_screen.2m` / `3m` / `tall_privacy_2m`). Following the full-enclosure 1:1 GTA-6 rebuild using `footprint_obb` and `local_to_world`, every building is enclosed across its full `W × D` oriented bounding box with tiled frontages, rear/side enclosure walls, stacked upper floors, and perimeter parapets. The chunk contains **8,371 validated placements** spanning **147 distinct catalog references**, replacing **492 of 492** procedural footprints (**100.00% G2**) and covering **786 of 786** road samples (**100.00% G4**) with zero errors and zero warnings.

### Per-Street & Foothill Building Groups
- **New Rambah Road (70 road samples, 36 fronting dwellings):** Carried on `roads.seg.2l_7m_10m_tire_worn`, `roads.seg.2l_7m_10m_patched`, and `roads.seg.2l_7m_5m_dashed` modules hugging the western rise. Fronting lots pair lower-elevation weathered pink and lime-washed full-width bays with half-open corrugated bazaar shutters (`market.shop.shutter.half.a` / `closed.a`), painted corner signage (`signage.shop.kirana.a`, `tailor.a`, `chai.a`), patched cloth awnings (`soft_cloth.awning.weathered_bazaar.a`, `window_hood.a`), `lights.post.cobra.led3k.a` lamps, and parked Splendors and Activas.
- **Nahargarh Fort Road Northern Approach (8 road samples, 3 fronting lots):** Marks the hill-ascent spine climbing north toward the fort switchbacks. Flanked by stepped brick and rubble-stone retaining walls (`walls_gates.wall.brick_red.sloped_site`, `walls_gates.wall.stone_rubble.sloped_site`) weathered with hairline cracks and warm-dust salt efflorescence (`theme.overlay.cracks.hairline`, `efflorescence.salt`).
- **Unnamed Kachhi Basti & Aravalli Slope Lanes (708 road samples, 453 hillside dwellings):** Narrow 4–6 m gravel-shoulder and patched service lanes (`roads.seg.service_5m_10m_gravel`, `roads.seg.1l_10m_gravel_shoulder`, `roads.seg.1l_5m_plain`) winding between irregular 2–5 storey foothill plots. Every OBB footprint is enclosed with **836 additional 1F front bays** and **2,805 side/rear enclosure walls** rotating across exposed kiln brick, rubble stone, mixed cement repairs, lime whitewash, and bamboo screens, enriched with **189 weathering decals** (`theme.overlay.*` across `standard`, `warm_dust`, and `dark_wet` variants), **121 rusted-steel and peeling-teak casement windows / tin chajjas** (`windows.*`, `stairs_balconies.chajjas.tin.*`), **75 gali utility and jugaad electric corner bundles** (`micro_details.bundle.*`), **1,167 stacked 2F tiers plus 190 3F tiers** (`y_override = prev_hi[1] + 0.025`), and **946 rooftop perimeter parapets plus 464 rooftop tanks/bundles** (`rooftop.parapet.brick.*`, `rooftop.tank.sintex.*`, `rooftop.tank.special.rcc_plastered_pink`, `rooftop.bundle.kabootar_terrace.a`).
- **Semi-Arid Foothill Ecology & Street Life:** **132 procedural trees** (`tr0`–`tr143`) plus **37 added slope scrub clumps** (169 total vegetation placements) populate the rocky upper band (`z=400..700 m`) with crooked and dry-scrub kikar (`vegetation.tree.kikar.*`), sparse neem, juvenile peepal, sprawling bougainvillea, thorny ber scrub, prickly cactus, and flowering agave. **94 municipal lights**, **10 JVVNL alley power-drop webs**, **16 roadside shrines**, **12 tea/vegetable carts**, and **58 parked two-wheelers/cycles** ground daily foothill life.

### Demolition & Exception Notes
- **Zero demolitions:** All **492** procedural building footprints in `c10_11` are represented by validated catalog architecture (**100.00% G2**). Tightly fronted lots along `New Rambah Road` and steep foothill lanes use compact 1 m piers and spiral-nudged OBB anchors with full upper-tier stacking and zero AABB overlap.

### Border Stitching (`c10_11`)
- **North (`z = 400 m` → Zone Z14, Nahargarh Fort & Jhotwara East):** `Nahargarh Fort Road` and `New Rambah Road` carriageway modules terminate cleanly within 1.5 m of the northern boundary while keeping all AABBs strictly inside `z >= 400.08 m`.
- **West (`x = 0 m` → Zone Z16, Bani Park & Subhash Chowk):** Western foothill connector lanes terminate inside `x >= 0.08 m` for seamless handoff to Z16's outer-city grid.
- **East (`x = 400 m` → `c11_11`, Brahmpuri Foothill) & South (`z = 800 m` → `c10_12`, Purani Basti):** Shared lanes and slope vegetation stop at the 8 cm internal buffer so zero placements collide across Cluster C or neighboring Z20 clusters.

---

## c10_12 — North-West Purani Basti Residential Mohallas (x=0..400 m, z=800..1200 m)

### Mohalla Fabric & Worn Pink Core Aging
Chunk `c10_12` forms the dense historic residential heart of north-west Purani Basti, sitting on gentler terrain (**49.8 m to 58.4 m**, mean 54.8 m) south of the Kachhi Basti fringe. Every street reads as an authentic 18th–20th century walled-city mohalla: tightly packed 2–5 storey courtyard *pol* houses exhibiting Jaipur's strongest **Worn Pink Core** patina—peeling rose plaster (`walls_gates.wall.pink_peeling.*`), sun-bleached *geru* walls (`walls_gates.wall.pink_weathered.*`), *chuna* lime-whitewashed upper rooms (`walls_gates.wall.lime_white.*`), carved sandstone doorways (`heritage.haveli.doorway.pol.a`), cusped and multifoil verandah arches (`heritage.arch.*`), and timber or sandstone *jharokhas* (`heritage.haveli.jharokha.*`). Following the full-enclosure 1:1 GTA-6 rebuild using `footprint_obb` and `local_to_world`, every building is enclosed across its full `W × D` oriented bounding box. The chunk contains **9,861 validated placements** across **137 unique catalog references**, achieving **775 of 775** building footprints (**100.00% G2**) and **776 of 776** road samples (**100.00% G4**) with zero errors and zero warnings.

### Per-Street Architectural Composition
- **Nahargarh Fort Road (53 road samples, 61 fronting buildings):** The primary north–south artery through Purani Basti, paved with 7 m worn and patched two-lane modules. Ground floors alternate between open/half-open kirana, tailor, and hardware shop shutters (`market.shop.shutter.*`), wide cusped bazaar arches (`heritage.arch.cusped.wide.a`), **14 painted shop fascia boards** (`signage.shop.kirana.a`, `tailor.a`, `chai.a`), and **11 patched cloth bazaar awnings** (`soft_cloth.awning.weathered_bazaar.a`, `window_hood.a`), crowned by second-tier lime rooms, drying saree lines (`stairs_balconies.balconies.drying.saree_line_240`), AC cages (`windows.ac.cage.grill`), and rooftop Sintex/RCC tanks.
- **Govind Rao Ji Ka Rasta (48 road samples, 57 buildings) & Dina Nath Ji Ki Gali (47 road samples, 50 buildings):** Classic 4–6 m Purani Basti residential *rastas* paved with `roads.seg.walled_4m_10m_pink_kerb`, `drain_side`, and `worn` segments. Full-width OBB frontages (**1,082 additional 1F front bays**) and **3,429 side/rear enclosure walls** rotate across Worn Pink Core masonry, haveli panels, fresco arches, double timber gates, and carved Ganesh-lintel doorways (`doors.frame.wood.haveli_ganesh`), layered with **208 facade weathering decals** (`theme.overlay.*` across `standard`, `warm_dust`, and `dark_wet`), **106 windows** (`windows.arch.cusped_rajasthani.a`, `casement.teak_peeling_paint_open`, `steel_rusted_open`, `ac.cage.grill`), **1,318 2F and 187 3F stacked upper tiers** (`y_override = prev_hi[1] + 0.025`), **1,096 rooftop perimeter parapets** (`rooftop.parapet.plain.*`, `jaali.*`, `heritage.haveli.parapet.jali.a`), and **677 rooftop tank/haveli bundles**.
- **Vishnu Marg (51 road samples, 40 buildings) & New Rambah Road Southern Segment (15 road samples, 14 buildings):** Transitional western corridors bridging Purani Basti toward Bani Park and the foothill edge. Mixes weathered pink pol fronts with cement-patched masonry (`walls_gates.wall.mixed_patch.*`), weathered cloth awnings, corner chai tapris (`market.cart.chai.tapri.a/b`), and paan kiosks.
- **Jai Lal Munshi Ka Rasta (19 road samples, 9 buildings):** Wider 11 m historic *rasta* in the south-east quadrant, anchored by full-width haveli frontages, sandstone *jharokhas*, `signage.shop.*` fascia boards, and bazaar sodium streetlamps (`lights.post.sodium.bazaar.a`).
- **Inner Purani Basti Galis (543 unnamed road samples, 544 inner-block pol houses):** Tight capillary lanes enriched with **112 facade micro-detail bundles** (`micro_details.bundle.gali_utility_wall.a`, `jugaad_electric_corner.a`, `bazaar_entrance_fixtures.a`, `monsoon_downpipe_base.a`), **7 overhead JVVNL power webs**, **8 neighbourhood Hanuman and Shiva shrines**, **9 street carts**, **62 parked Activas, Chetaks, Splendors, and cycles**, **55 streetlamps**, and **38 courtyard neem, peepal, and bougainvillea placements**.

### Demolition & Exception Notes
- **Zero demolitions:** All **775** procedural building footprints in `c10_12` are represented by validated catalog architecture (**100.00% G2**), using narrow 1 m piers, carved wooden doorways, and small *jharokhas* on compact inner-gali plots rather than dropping tight lots.

### Border Stitching (`c10_12`)
- **West (`x = 0 m` → Zone Z16, Bani Park & Subhash Chowk):** `Vishnu Marg` and western mohalla lanes meet the western border cleanly inside `x >= 0.08 m`.
- **North (`z = 800 m` → `c10_11`) & South (`z = 1200 m` → `c10_13`, Chandpole Core):** `Nahargarh Fort Road`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`, and `New Rambah Road` align directly with `c10_11` to the north and `c10_13` to the south with zero cross-border AABB overlap.
- **East (`x = 400 m` → `c11_12`, Gangauri Bazaar & Ishwar Singh Ji Chhatri):** `Jai Lal Munshi Ka Rasta` and east-running mohalla lanes terminate within 1.5 m of `x = 400 m` for clean continuity into Cluster D.

---

## Cluster A — `c10_13` (Chandpol Gate & Hanuman Temple) & `c10_14` (Chandpol Bazaar & Khajane Walon Ka Rasta)

## c10_13

### Street Character Summary
Chunk `c10_13` (`x = 0..400 m`, `z = 1200..1600 m`) anchors the historic western gateway of Sawai Jai Singh II's 1727 walled city, where the monumental **Chandpol Gate** meets the dense courtyard-house mohallas of **Purani Basti**. North of the gate apron, narrow 5–8.5 m lanes wind between 2–4 storey worn-pink and lime-peeling *pol* houses built with full multi-storey architectural grammar: ground-floor carved doorways and arches, projecting sandstone and corrugated-tin *chajjas*, `658` stacked 2F *jharokhas* and saree-draped balconies, `197` 3F *jali* parapets and terrace galleries, and `290` rooftop *mumty* water-tank clusters, *bangladar chhatris*, and *kabootar* coops. Across **3,372 curated placements** spanning **158 distinct catalog objects**, the chunk pairs ceremonial fortification masonry at its southern edge with lived-in residential street rhythm along **Nahargarh Fort Road**, **Jai Lal Munshi Ka Rasta**, **Paliwalon Ka Rasta**, **Govind Rao Ji Ka Rasta**, **Dina Nath Ji Ki Gali**, and **Vishnu Marg**.

### Landmark Ensemble — Chandpol Gate & Chandpole Hanuman Ji Temple
- **Chandpol Gate (`x = 335.2, z = 1554.8`, terrain `y ≈ 60.90 m`, `src="b45"`):** Composed as a multi-piece fortified Moon Gate threshold aligned at `10.8°`. A scaled `heritage.fort.gate.frame.a` central archway in `jaipur_pink` is crowned cleanly at `y_override = ghi[1] + 0.025` by `heritage.fort.merlon.run.a` scalloped battlements, with two `heritage.fort.gate.door.spiked.a` leaves (`antique_teak` and `jaipur_maroon`) swung ajar inside the passage. Flanking cylindrical bastions (`heritage.fort.bastion.round.base.a` + stacked `heritage.fort.bastion.round.top.a` + eastern `heritage.fort.flagpole.a`) bracket the portal, extending west into a `heritage.fort.wall.section.a` curtain wall topped with weathered `buff_sandstone` merlons and weathered with `theme.overlay.damp.rising`, `theme.overlay.peel.edge`, and `theme.overlay.efflorescence.salt` overlays.
- **Chandpole Hanuman Ji Temple (`x ≈ 346..352, z ≈ 1542..1553`, `src="b50"`):** Directly abutting the eastern bastion stands the beloved temple ensemble: a `heritage.temple.shikhara.grand.a` Nagara spire crowned by a gilded `heritage.temple.finial.trishul.a`, a tall `heritage.temple.dhwaja.stambha.a` mast flying its saffron pennant at LOD0, a four-pillared `heritage.temple.mandapa.pillars4.a` darshan hall, a carved `heritage.temple.torana.grand.a` entrance arch, a `heritage.temple.deep.stambh.a` oil-lamp column, a `heritage.temple.bell.frame.a` courtyard bell, and `micro_details.bundle.bazaar_entrance_fixtures.a` threshold fixtures.
- **Gate Apron Spillover:** Immediately south of the Moon Gate and temple steps, marigold and rose garland pushcarts (`market.cart.flower.garland.a`), an agarbatti incense stand (`market.display.incense.rack.a`), a saffron-draped brass puja table (`market.display.brass.table.a`), boondi laddoo prasad trays (`market.display.sweet.tray.stack.a`), offering coconut piles, a kulhad chai tapri, and a tender-coconut cart mingle with 7 parked Activa, Chetak, Vespa, and electric scooters alongside 3 waiting blue, teal, and marigold e-rickshaws.

### Multi-Storey Pol-House Grammar & Facade Richness
- **Nahargarh Fort Road & Jai Lal Munshi Ka Rasta:** Treated as primary north–south residential-commercial spines where 3–4 storey havelis layer `heritage.haveli.doorway.pol.a` and `walls_gates.wall.sandstone_ashlar.h250_w3` ground bays with `stairs_balconies.chajjas.sandstone.bazaar_run_400` drip ledges, `signage.shop.*` fascia boards (`10` commercial bays), `windows.arch.cusped_rajasthani.a` / `windows.casement.teak_peeling_paint_open` openings, and stacked `heritage.chhatri.rooftop.bangla.a` pavilions.
- **Paliwalon Ka Rasta, Govind Rao Ji Ka Rasta, Dina Nath Ji Ki Gali & Inner Chowk Galis:** Classic Purani Basti residential mohallas wearing the **Worn Pink Core** palette (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `chuna_white`, `aged_ochre`) enriched with `362` `theme.overlay.*` weathering decals (`damp.rising`, `peel.edge`, `drip.rain`, `efflorescence.salt`, `cracks.hairline`), `186` street-facing windows and caged AC units (`windows.ac.cage.grill`), `268` chajjas and window hoods, and `56` `micro_details.*` enamel door-number plaques, brass knockers, and tangled electric utility corners.

### Zero-Demolition Coverage & Border Stitching
- **Coverage (`100.0%`, 0 G2 warnings):** All `672 / 672` procedural footprints are replaced (`0` demolitions) alongside `680 / 680` (`100.0%`) road samples (`485` road modules). Previously tight junction footprints `b177` (`3.9x9.5 m`, Nahargarh Fort Road), `b222` (`5.5x3.6 m`), and `b608` (`4.1x10.3 m`) are cleanly resolved inside their polygon bounds using compact `walls_gates.pillar.sandstone_carved.fluted_260`, `walls_gates.wall.pink_weathered.h220_w1`, and `doors.frame.stone.cusped_arch` piers without encroaching on 4 m carriageway continuity.
- **Border Stitching:** `Paliwalon Ka Rasta` (`rd1`) and `Vishnu Marg` (`rd64`) stitch west (`x = 0 m`) toward Bani Park; `Nahargarh Fort Road`, `Jai Lal Munshi Ka Rasta`, `Govind Rao Ji Ka Rasta`, and `Dina Nath Ji Ki Gali` hand off north (`z = 1200 m`) into Cluster B (`c10_12`), east (`x = 400 m`) into `c11_13`, and south (`z = 1600 m`) into `c10_14`.

---

## c10_14

### Street Character Summary
Chunk `c10_14` (`x = 0..400 m`, `z = 1600..2000 m`) captures the bustling mercantile heart of Jaipur's western walled city, anchored by the 14 m wide **Chandpol Bazaar** arcade and its specialized southern craft lanes. Across **3,874 curated placements** spanning **167 distinct catalog objects**, `c10_14` elevates ground-floor commerce to full 1:1 street density: `216` street-specific shopfront signboards, `226` open-shutter shop interiors and footpath spillover displays, `237` striped canvas awnings and sandstone/tin *chajjas*, `286` **Worn Pink Core** weathering overlays, `155` arched and casement windows, `47` entrance micro-details, and `744` 2F + `263` 3F + `325` rooftop architectural stacks rising above the pink verandah colonnades.

### Bazaar Craft Precincts & Shop Interiors
- **Chandpol Bazaar Verandah Spine (`cl=2`, 14 m arterial):** Paved with alternating `roads.seg.4l_14m_10m_tire_worn`, `patched`, `median`, and `zebra` carriageways, flanked by double-bay and wide cusped verandah arches (`heritage.arch.cusped.double.a`, `heritage.arch.cusped.wide.a`, `heritage.haveli.court.arcade.a`). Shopfronts feature `signage.shop.arch.bazaar.a/b`, `signage.shop.sweets.a`, `signage.shop.jewellers.a`, and `signage.shop.kirana.a` stacked cleanly at `y_override = bhi[1] + 0.025`, striped awnings (`soft_cloth.awning.striped_shop_200.a`, `weathered_bazaar.a`), and open-shutter `market.shop.counter.wood.a`, `market.shop.counter.marble.a`, `market.display.carpet.roll.rack.a`, `market.display.spice.tier.a`, and `market.shop.tubelight.batten.a` interiors.
- **Khajane Walon Ka Rasta Marble-Sculpting Corridor (`cl=4`, 8.5 m):** Celebrated across Rajasthan for hereditary *moorti* sculptors working Makrana white and black stone. Open ateliers along its footprints are outfitted with `market.shop.counter.marble.a` display slabs, `stairs_balconies.stairs.marble.checker_plinth_060` statue plinths, `decor.mandir.marble_makrana` carved temple specimens, `market.display.brass.table.a` idol stands, `market.shop.wall.shelf.a` chisel racks, and `signage.shop.wallpaint.a` hand-painted atelier signs.
- **Baba Harish Chandra Marg, Khejron Ka Rasta & Bhindo Ka Rasta:** Traditional *mojari* shoemaking workshops and textile wholesale gallis dressed with `signage.shop.footwear.a`, `signage.shop.textiles.a`, `signage.shop.tailor.a`, `signage.shop.blade.tailor.a`, `market.display.shoe.rack.a`, vertical bandhani cloth bolts (`market.goods.cloth.bolt.vert.set.a`), `market.display.garment.rack.a`, and cushioned `market.shop.cash.galla.b` desks behind half-raised corrugated shutters.

### Multi-Storey Elevations & Street-Life Rhythm
- **Upper-Floor & Rooftop Layering:** Above the disciplined Mirza Ismail-era ground colonnades, `744` 2F bays (`stairs_balconies.jharokhas.bazaar.single_arch_140`, `balconies.drying.saree_line_240`, `balconies.livedin.cooler_clothes_300`, `balconies.planter.masonry_ledge_300`), `263` 3F jali parapets, and `325` rooftop `mumty.with_tank`, `oldcity_haveli.a`, `middleclass_tank_solar.a`, `kabootar_terrace.a`, and DTH dish clusters create an authentic Jaipur skyline.
- **Facade Weathering & Street Clutter:** `286` `theme.overlay.*` decals (`damp.rising`, `peel.edge`, `drip.rain`, `efflorescence.salt`, `cracks.hairline`) weather the lime-plaster piers, paired with `155` `windows.arch.jaipur_pink_trim.a`, `windows.casement.teak_peeling_paint_open`, and `windows.ac.cage.grill` units, `66` heritage/sodium streetlamps, `16` neem/peepal/bougainvillea plantings, `18` roadside shrines, `22` chai/chaat/bangle/fruit carts, and `26` parked scooters and CNG autos.

### Zero-Demolition Coverage & Border Stitching
- **Coverage (`100.0%`, 0 G2 warnings):** All `747 / 747` procedural footprints are replaced (`0` demolitions) alongside `641 / 641` (`100.0%`) road samples (`480` road modules). Tight arterial-corner footprints `b233` (`8.9x7.2 m`, 4f), `b512` (`19.5x5.6 m`, 2f), and `b605` (`5.7x4.2 m`, 3f) are cleanly placed inside their polygon extents without encroaching on Chandpol Bazaar's 14 m carriageway or western border aprons.
- **Border Stitching:** `Chandpol Bazaar` (`rd10`, `rd17`) and `Bhindo Ka Rasta` (`rd6`) stitch west (`x = 0 m`) toward Sindhi Camp; `Baba Harish Chandra Marg` (`rd0`), `Bhindo Ka Rasta` (`rd3`), `Khajane Walon Ka Rasta` (`rd14`), and `Khejron Ka Rasta` (`rd44`) continue south (`z = 2000 m`) into `z23` / `z27`; `Chandpol Bazaar` (`rd89`, `rd91`) and `Dina Nath Ji Ki Gali` (`rd101`) connect east (`x = 400 m`) into `c11_14`, while `Nahargarh Fort Road`, `Jai Lal Munshi Ka Rasta`, and `Govind Rao Ji Ka Rasta` align north (`z = 1600 m`) into `c10_13`.

### Pass 3 Full-Enclosure Final Counts (Cluster A)
- **`c10_13`**: **10,973** placements — `672/672` (100.0%) building coverage, `680/680` (100%) road coverage; full-width `W × D` OBB enclosed multi-storey Chandpol/Nahargarh/Paliwalon buildings, Chandpol Gate & Hanuman Temple precinct (`4,936` wall/enclosure panels, `1,805` rooftop parapets/tanks/clutter, `1,731` heritage bays/jharokhas, `1,323` chajjas/balconies, `485` road segments, `251` weathering overlays).
- **`c10_14`**: **12,521** placements — `747/747` (100.0%) building coverage, `641/641` (100%) road coverage; full-width `W × D` OBB enclosed Chandpol Bazaar & Khajane Walon Ka Rasta marble-carver arcades (`5,199` wall/enclosure panels, `2,162` heritage bays/jharokhas, `2,035` rooftop parapets/tanks/clutter, `1,361` chajjas/balconies, `529` open-shop interiors & marble/bazaar stalls, `480` road segments).


---

## Cluster D — `c11_11` (Brahmpuri Road & Tanaji Marg) & `c11_12` (Ishwar Singh Ji Chatri & Gangauri North)

## c11_11 — Brahmpuri Road & Tanaji Marg Hill-Base Mohalla

**Bounds:** `x = 400.0..800.0 m`, `z = 400.0..800.0 m` | **Elevation:** `35.28 m .. 51.55 m` (rising gently toward the Nahargarh scarp)
**Totals:** `6,958` placements across `167` unique catalog refs — **G2:** `341/341` (`100.00%`, `0` demolitions, `341` full-enclosure 3D OBB buildings: `1,015` ground frontage bays, `1,729` side/rear enclosure walls, `963` 2F upper bays, `508` 3F upper bays, `968` rooftop perimeter parapets, `483` rooftop tanks/bundles/chhatris) | **G4:** `579/579` (`100.00%`, `553` road modules) | **G1/G3/G6:** `0` errors, `0` warnings.

### Street Character & Neighborhood Fabric
Brahmpuri is the oldest priestly and artisan settlement tucked immediately north of Jaipur's walled ramparts at the skirt of Nahargarh hill. Unlike the formal bazaar grids of Chandpol or Tripolia to the south, `c11_11` reads as a dense, weathered hill-base mohalla of full-enclosure 2- and 3-storey courtyard dwellings threaded by two historic arteries: **Brahmpuri Road** (8.5 m carriageways built with `roads.seg.2l_7m_5m_dashed`, `2l_7m_5m_solid_yellow`, `2l_7m_10m_tire_worn`, and `2l_7m_10m_patched`) and **Tanaji Marg** (6.0 m lane surfaced with `roads.seg.service_5m_5m` and `service_5m_10m_plain`). Seventy-four winding unnamed inner gallis (`4.0–6.0 m`) branch off these two corridors using `roads.seg.walled_4m_5m`, `walled_4m_10m_worn`, and `walled_4m_10m_pink_kerb`.

Along the main bends of Brahmpuri Road and Tanaji Marg, six corner devotional nodes anchor the neighborhood's sacred rhythm: `heritage.temple.shrine.small.a` and `heritage.temple.shrine.small.b` in `jaipur_pink` and `buff_sandstone`, paired with fluttering `soft_cloth.flag.temple_pole_short.a` saffron dhwajas and `street.bench.stone.slab.c` chabutra benches where morning walkers gather.

### Full-Enclosure 3D OBB Architecture & Street-Level Density
- **Oriented Bounding Box (`W × D`) Full-Width Frontages (`1,015` bays):** Every OSM footprint `b0..b340` is oriented via `footprint_obb()` so local `+Z` faces its nearest street. Ground-floor frontages (`lz = D/2 - 0.35`, tiled every ~3.15 m across `W`) alternate across warm ochre, cream-chuna, sandstone ashlar, and weathered pink havelis (`walls_gates.wall.lime_white.h250_w3`, `pink_weathered.h250_w3`, `sandstone_ashlar.h250_w3`, `brick_painted.h250_w3`, `heritage.haveli.doorway.pol.a`, `heritage.arch.cusped.single.a`, and carved teak `walls_gates.gate.wood_double.arched_haveli_300` portals).
- **Side & Rear 3D Enclosure (`1,729` walls):** Every structure is enclosed on its rear (`lz = -D/2 + 0.35`) and left/right flanks (`lx = ±(W/2 - 0.35)`) using a 14-ref masonry rotation (`lime_white`, `pink_weathered`, `pink_peeling`, `sandstone_ashlar`, `brick_painted`, `brick_red`, `stone_rubble`, `mixed_patch`), eliminating open-back facades from any camera angle.
- **Full-Width Upper Floors & Rooftops (`963` 2F, `508` 3F, `968` parapets, `483` rooftop utilities):** Stacked at `y_override = prev_hi[1] + 0.025` across the full frontage `W`, upper tiers combine `heritage.haveli.jharokha.*`, `stairs_balconies.jharokhas.*`, `stairs_balconies.balconies.*` (drying saree lines, masonry planter ledges, lotus projections), and upper masonry bays, crowned by `rooftop.parapet.*` (`jaali.sandstone_3m`, `merlon.scalloped_2m/3m`, `coping.sandstone_2m`) and Sintex/RCC water tanks, `rooftop.bundle.*` terraces, and `heritage.chhatri.rooftop.*` kiosks.
- **Facade Weathering, Windows & Street Life:** `local_to_world` front attachments layer `118` weathering decals (`theme.overlay.*`), `310` Rajasthani and teak windows (`windows.arch.*`, `windows.casement.*`), `18` sandstone *chajjas*, `62` of `63` procedural trees (dusty-olive neem, peepal, jamun, amaltas, kikar), `81` streetlamps, `55` parked scooters/bicycles/autos, and `88` street-life props (chai tapris, flower/vegetable carts, corner shrines, stone benches, *matka pyaus*, *tulsi vrindavans*, and JVVNL overhead power drops).

### Demolitions
Zero procedural buildings were demolished in `c11_11`; all `341` OSM footprints (`b0..b340`) have dedicated full-enclosure multi-part catalog replacements.

### Border Stitching
- **North (`z = 400.0 m`, toward `z15` Gaitor Chhatris & North Bank):** Brahmpuri Road and northern hill-base lanes carry continuous carriageway and border-stitching aprons terminating within `1.5 m` of `z = 400.0 m` inside the `0.08 m` internal margin.
- **East (`x = 800.0 m`, toward `z21` Pondrik Park & City Palace north):** Eastern mohalla feeders terminate cleanly at `x = 798.8–799.4 m` with zero AABB bleed across the zone boundary.
- **West (`x = 400.0 m`, toward `c10_11`):** Foothill residential lanes meet `c10_11` strictly inside the `0.08 m` internal margin.
- **South (`z = 800.0 m`, toward `c11_12`):** Brahmpuri Road continues directly south into `c11_12` toward Gangauri Bazaar and the Jai Niwas garden edge.

---

## c11_12 — Ishwar Singh Ji Chhatri, Jai Niwas Garden Edge & Gangauri Bazaar North

**Bounds:** `x = 400.0..800.0 m`, `z = 800.0..1200.0 m` | **Elevation:** `42.65 m .. 55.66 m` (cenotaph ground `48.36 m`)
**Totals:** `6,050` placements across `191` unique catalog refs — **G2:** `254/254` (`100.00%`, `0` demolitions, `254` full-enclosure 3D OBB buildings: `846` ground frontage bays, `1,461` side/rear enclosure walls, `819` 2F upper bays, `496` 3F upper bays, `835` rooftop perimeter parapets, `399` rooftop tanks/bundles/chhatris, `41` interior shop counters) | **G4:** `387/387` (`100.00%`, `408` road modules) | **G1/G3/G6:** `0` errors, `0` warnings.

### Hero Landmark: Ishwar Singh Ji Chhatri Ensemble (`x = 721.8, z = 1171.3`)
Set within the serene Jai Niwas garden pocket just north of Gangauri Bazaar, the royal cenotaph of Maharaja Sawai Ishwari Singh (d. 1750) forms the centerpiece of `c11_12`. The 26-piece hand-composed memorial precinct sits clear of the curving eastern garden road (`rd11`), anchored by a raised carved `heritage.chhatri.cenotaph.plinth.a` (`buff_sandstone`, scale `1.08`, `rotY = 14.0°`) cleanly crowned at `y_override = p_hi[1] + 0.025` by an 8-pillared domed Makrana marble pavilion (`heritage.chhatri.dome8.a`, `makrana_white`).

Sandstone approach steps (`heritage.temple.jagati.steps.b`) greet visitors from the east path, while four secondary pavilions—two `heritage.chhatri.dome4.b` kiosks (`makrana_white`, `buff_sandstone`), a `heritage.chhatri.garden.a` pavilion, and an `aged_ochre` `heritage.chhatri.jali.a`—frame the four corners of the memorial terrace. On the western garden axis, a carved marble `heritage.water.fountain.lotus.a` provides a quiet focal basin enclosed by seven `heritage.haveli.parapet.jali.a` screen walls, four sandstone/Kota stone benches (`street.bench.stone.slab.a/b/d`), three heritage garden lamps (`lights.post.heritage.chhatri.a` and `park.a`), marigold flowerbeds, flower/coconut offering carts at the eastern entrance, and eight mature neem, peepal, gulmohar, jamun, and amaltas shade trees.

### Street Character & Lush Semi-Arid Greenbelt
Where `c11_11` is dense stone-and-plaster mohalla, `c11_12` opens into a greener transition between the old walled city and the Jai Niwas gardens. **Gangauri Bazaar** (11.0 m northern approach, `roads.seg.2l_7m_*`) enters from the south lined by grain, sweet, dairy, and kirana wholesalers, meeting **Brahmpuri Road** (8.5 m) heading north and **Vishnu Marg** (6.0 m, `roads.seg.service_5m_*`) curving westward toward the Aravalli foothills. Honoring the chunk's `210` procedural trees, `202` procedural tree markers (`tr0..tr209`) plus `8` chhatri garden trees (`210` trees total) are realized across twenty-plus semi-arid Jaipur species—spreading neem, sacred peepal, scarlet-to-orange gulmohar, broad jamun, golden amaltas, crooked sheesham, kikar, courtyard mango, and magenta bougainvillea—weighted toward `dusty_olive`, `pre_monsoon_dry`, and `monsoon_deep` foliage.

### Full-Enclosure 3D OBB Architecture & Street-Level Density
- **Gangauri Bazaar Northern Approach:** Commercial-residential shopfronts tiled across full OBB frontage `W` using open, half-open, and shuttered `market.shop.shutter.*` bays alternating with cusped/multifoil/pointed arches (`heritage.arch.cusped.single.a`, `multifoil.a`, `pointed.a`) and weathered Jaipur pink masonry. Open shopfronts house `41` interior counters and display cases (`market.shop.counter.wood.a`, `counter.marble.a`, `counter.steel.a`, `cash.counter.a`, `cash.galla.b`, `display.case.b`), paired with striped canvas awnings (`soft_cloth.awning.*`) and sweets/kirana/dairy signboards (`signage.shop.*`).
- **Brahmpuri Road, Vishnu Marg & Full 3D Enclosure (`846` front bays, `1,461` side/rear walls):** Transitions from Gangauri's commercial shutters into residential havelis in `sun_ochre`, `stained_cream`, `sandstone_ashlar`, and `lime_white`, with every building enclosed on its rear and lateral flanks, stacked across full-width `2F` (`819`) and `3F` (`496`) jharokhas/balconies/walls, and topped by `835` parapet *jalis* and `399` rooftop tanks/bundles/chhatris.
- **Facade Details & Daily Street Life:** `306` windows, `12` weathering decals, `50` streetlamps (`sl0..sl50`), `63` parked scooters, bicycles, and auto/e-rickshaws, and `76` everyday street-life props (marigold flower carts near the chhatri approach, tender coconut and vegetable *thelas*, chai tapris, stone benches, compact marble roadside shrines, and JVVNL overhead power drops).

### Demolitions
All `254` procedural building footprints (`b0..b253`) in `c11_12` were replaced in place with `0` demolitions.

### Border Stitching
- **East (`x = 800.0 m`, toward `z21` City Palace & Pondrik Park):** Garden lanes east of Ishwar Singh Ji Chhatri and north-east Brahmpuri links terminate with border-stitching paving inside `x = 798.8–799.4 m`, keeping all AABBs clear of `z21`.
- **South (`z = 1200.0 m`, toward `c11_13` Gangauri Bazaar core):** Gangauri Bazaar and the eastern Jai Niwas garden lane (`rd11`) align cleanly onto `z = 1198.8–1199.4 m` to join Cluster B/C's Gangauri Bazaar southward toward Choti Chaupar.
- **North (`z = 800.0 m`, toward `c11_11`):** Brahmpuri Road and parallel residential lanes stitch directly across the shared Cluster D seam with `0` cross-chunk overlaps.
- **West (`x = 400.0 m`, toward `c10_12`):** Vishnu Marg and western foothill lanes end cleanly inside `x = 400.6–401.2 m` without encroaching on `c10_12`.

---

## Cluster B — `c11_13` (Gangauri Bazaar South & Paliwalon Ka Rasta) & `c11_14` (Choti Chaupar & Iswari Lat)

# Zone Z20 Cluster B Dossier — Gangauri Bazaar, Choti Chaupar & Iswari Lat

Cluster B covers the eastern half of Jaipur's western walled-city core across chunks `c11_13` (north) and `c11_14` (south), spanning `x = 400..800 m` and `z = 1200..2000 m`. In this **Full-Enclosure GTA-6 1:1 Rebuild**, every building is constructed across its full oriented bounding box (`W × D`) via `footprint_obb(pts, road_cx, road_cz)` and `local_to_world(cx, cz, rotY, lx, lz)` so local `+Z` faces the real street, with continuous ground-floor frontage tiling, left/right/rear 3D enclosure walls, full-width stacked upper floors (`y_override = prev_hi[1] + 0.03 m`), rooftop parapets and clutter, street-facing architectural details, and open-shop interiors. All placements adhere to the Master Theme Bible's Worn Pink Core palette (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `jaipur_pink`, `terracotta_pink`, `chuna_white`, and `aged_ochre` / `buff_sandstone` for Iswari Lat and older sandstone fabric) with **zero G1–G6 errors**, **zero G6 warnings**, **100.0% building coverage**, and **100.0% road polyline coverage**.

## c11_13

### Neighborhood & Street Character (11,820 Placements)
Chunk `c11_13` (`x = 400..800 m`, `z = 1200..1600 m`) is the residential and wholesale heart of Purani Basti's eastern flank, bisected north–south by **Gangauri Bazaar** and laced laterally by **Paliwalon Ka Rasta** and tightly knit courtyard lanes. Every single procedural footprint (**593/593 = 100.0% coverage**) is preserved and rebuilt as a full-enclosure 2-to-4 storey 3D volume across its full OBB `W × D` footprint.

### Road Network & Surface Rhythm
The 71 procedural road polylines in `c11_13` are surfaced with **406** non-overlapping `roads.*` modules achieving **100.00% G4 coverage** (`474/474` 10 m samples within 8 m). Gangauri Bazaar's 11 m carriageway carries worn two-lane asphalt (`roads.seg.2l_7m_10m_tire_worn`, `2l_7m_10m_patched`, `2l_7m_10m_dashed`) in `jaipur_pink_kerb` and `dusty_dry` finishes, transitioning cleanly into `walled_4m_10m_pink_kerb`, `walled_4m_10m_drain_side`, and `service_5m_10m_plain` along Paliwalon Ka Rasta and the inner Purani Basti *galis*.

### Full-Enclosure 3D Architecture, Facade Layering & Craft Commerce
- **Ground-Floor Frontage & 3D Enclosure:** `1,728` street-facing ground-floor bays (`lz = D/2 - 0.35`, stepping every ~3.1 m across `[-W/2+1.5, W/2-1.5]`) alternate cusped/pointed/bangladar bazaar arches and open/half-open shutters along Gangauri Bazaar with carved *pol* doorways (`heritage.haveli.doorway.pol.a`, `walls_gates.gate.wood_double.*`) and Worn Pink Core masonry along Paliwalon Ka Rasta and inner lanes. `2,933` side and rear 1F enclosure walls (`lx = ±(W/2 - 0.25)` at `rotY±90`, `lz = -D/2 + 0.25` at `rotY+180`) seal every building from all camera angles.
- **Full-Width Upper Floors & Rooftops:** `2,786` upper-floor bays (`2F`–`4F`), `768` upper-floor side/rear enclosure walls, `1,582` rooftop perimeter parapets (`rooftop.parapet.*` scalloped, terracotta jaali, and peeling coping), and `262` rooftop clutter assemblies (`rooftop.tank.*`, `rooftop.bundle.*`, `heritage.chhatri.rooftop.*`, DTH dishes) stack cleanly above the 1F envelope.
- **Street-Facing Details & Gangauri Bazaar Interiors:** Facades carry `461` weathering overlays (`theme.overlay.*`), `271` window/jharokha/balcony assemblies, `190` awnings and chajjas (`soft_cloth.awning.*`, `stairs_balconies.chajjas.*`), `43` shop fascia/blade signs, `141` micro-detail utility bundles, and `63` open-shop interior props (`market.display.spice.tier.a`, `market.display.sweet.tray.stack.a`, counters, wall shelves, and `market.shop.tubelight.batten.a`).
- **Street Life & Micro-Climate:** `30` heritage lampposts, `6` shade trees, `24` trade carts, `23` parked vehicles, `6` standalone signage fixtures, `13` roadside *devsthan* shrines, and `11` PCC power poles.

### Border Stitching (`c11_13`)
- **East (`x = 800 m` → `z21`):** Eastbound residential lanes terminate within `1.5 m` of `x = 800 m`, transitioning Purani Basti into the City Palace western boundary.
- **South (`z = 1600 m` → `c11_14`):** Gangauri Bazaar's `2l_7m` spine runs straight to `z = 1599 m` to meet its continuation into Choti Chaupar's north entrance.
- **North (`z = 1200 m` → `c11_12`) & West (`x = 400 m` → `c10_13`):** All segments respect the `0.08 m` internal margin with zero cross-chunk AABB overlap.

## c11_14

### Hero Landmark Ensembles (10,054 Placements)
Chunk `c11_14` (`x = 400..800 m`, `z = 1600..2000 m`) anchors Jaipur's western walled city with two historic landmarks surrounded by full-enclosure specialist craft bazaars, achieving **520/520 (100.0% building coverage)** and **607/607 (100.0% G4 road coverage)** across **499** `roads.*` modules:

1. **Choti Chaupar (`x = 568.8 m, z = 1689.7 m`, ground `y = 54.87 m`):** Jaipur's western ceremonial square where **Chandpol Bazaar** (west), **Tripolia Bazaar** (east), **Gangauri Bazaar** (north), and **Kishanpole Bazar Road** (south) converge. Centered on `roads.junc.rbt_med_island_chowk` in `jaipur_pink`, flanked north and south by carved lotus fountains (`heritage.water.fountain.lotus.a`) and framed by corner chhatri lamp standards. On the north/Gangauri corner stands **Roop Chaturbhuj Temple**, stacked from a raised sandstone *jagati* plinth, pink *shikhara*, ochre *amalaka-kalash* finial, entry steps, and saffron *dhwaja* flagstaff, while corner *devsthan* shrines hold the remaining quadrants. Ringing the square are the **chaupar-wallahs**: paan kiosks (`paan.shop.a`, `paan.kiosk.b`), coconut water carts (`coconut.a`, `coconut.b`), balloon sellers (`balloon.a`, `balloon.b`), a crate-stacked chai tapri, a sugarcane juice press cart, marigold garland and golgappa stalls, plus queuing CNG autos, e-rickshaws, and cycle-rickshaws.
2. **Iswari Lat / Isar Lat / Sargasuli (`x = 776.4 m, z = 1620.8 m`, ground `y = 56.76 m`):** Sawai Ishwari Singh's 1749 AD seven-storey **yellow-ochre** octagonal victory tower rising behind Aatish Market off Tripolia Bazaar. Hand-stacked across 9 vertical tiers alternating `aged_ochre` and `buff_sandstone` finishes—a raised plinth, octagonal minaret base, three tapered shafts (`heritage.mosque.minaret.shaft.a`) interspersed with three wraparound arched balconies (`heritage.mosque.minaret.balcony.a`), and a crowning octagonal dome8 chhatri (`heritage.chhatri.dome8.b`). Flanking it are an ochre cusped Aatish Market archway, monument signage, and a three-tier ochre gateway annex (`b351`).

### Full-Enclosure 3D Architecture & Per-Street Bazaars
- **Full-OBB Enclosure & Multi-Storey Volume:** `1,741` ground-floor frontage bays, `2,926` side/rear 1F enclosure walls, `1,856` upper-floor frontage bays, `632` upper-floor side/rear enclosure walls, `913` rooftop perimeter parapets, and `121` rooftop clutter assemblies enclose all 520 footprints in 3D.
- **Facade Richness & Interiors:** Street elevations feature `471` weathering overlays (`theme.overlay.*`), `96` window/jharokha/balcony assemblies, `168` awnings and chajjas, `60` shop signs, `137` micro-detail utility bundles, and `190` open-shop interior & spillover props.
- **Tripolia Bazaar:** Continuous Mirza Ismail-era pink verandah colonnades backed by `market.display.brass.table.a`, wooden counters, wall shelving, and `signage.shop.jewellers.a` / `arch.bazaar.a` signage.
- **Kishanpole Bazar Road:** Pink arcaded textile storefronts housing *bandhani* garment racks (`market.display.garment.rack.a/b`), kurta mannequins, folded/upright cloth bolts (`market.goods.cloth.bolt.stack.a`, `vert.set.a`), and `signage.shop.textiles.a`.
- **Maniharon Ka Rasta:** Historic lac (*lakh*) bangle makers' lane with open-shutter artisan workshops, glass bangle showcases (`market.shop.display.case.b`), `market.display.cosmetic.table.a`, `market.cart.bangle.a/b`, and `signage.shop.jewellers.a`.
- **Chandpol Bazaar, Mishra Rajaji Ka Rasta, Goghon Ka Rasta & Inner Mohallas:** Mojari footwear & dhurrie carpet displays along Chandpol, transitioning into 2–4 storey worn-pink and peeling-plaster *pol* houses, supported by `38` heritage lamps, `9` trees, `37` carts, `24` parked scooters/autos, `15` standalone signs, `17` roadside shrines, and `15` PCC power poles.

### Border Stitching (`c11_14`)
- **East (`x = 800 m` → `z21`):** Tripolia Bazaar's `4l_14m` arterial modules run straight beneath Iswari Lat to within `1.5 m` of `x = 800 m`, aligning with Tripolia Gate in `z21`.
- **South (`z = 2000 m` → `z23`):** Kishanpole Bazar Road (`2l_7m`), Mishra Rajaji Ka Rasta, and Goghon Ka Rasta terminate cleanly at `z = 1998..1999 m` toward Ajmeri Gate.
- **West (`x = 400 m` → `c10_14`) & North (`z = 1600 m` → `c11_13`):** Chandpol Bazaar (`4l_14m`) and Gangauri Bazaar (`2l_7m`) stitch flush to the `0.08 m` internal margin without any cross-chunk AABB overlap.

---
## Part 5 — Work Order 15 Rebuild & Look Bible (P5W15)

### What Was Kept vs. Rebuilt
- **Kept (Grounded Real-World Skeleton):** All 8 chunks (`c10_11`–`c11_14`), all real OSM road centerlines and street names (Chandpol Bazaar, Choti Chaupar, Tripolia Bazaar, Kishanpole link, Gangauri Bazaar, Khajane Walon Ka Rasta, Topkhana Desh, Nahargarh Road, Purani Basti, Brahmpuri Road), all 4,394 real OSM building footprint coordinates/orientations (`src: "b<i>"`), and all four hero monument ensembles (Chandpol Gate `b45` + Hanuman Temple `b50`, Choti Chaupar, Iswari Lat / Sargasuli, Ishwar Singh Ji Chhatri + Jai Niwas West garden).
- **Rebuilt (Front A — Volumetric Architecture):** Replaced 68,094 fragmented 2D wall-panel cutouts (`walls_gates.wall.*`) and floating rooftop tanks/parapets across 4,335 regular OSM building footprints with solid 4-sided volumetric Jaipur buildings authored in `handmade_p5w15` (`bazaar_shop_2f.a`, `bazaar_haveli_3f.a`, `corner_haveli_3f.a`, `mohalla_house_2f.a`, `pol_kiosk_1f.a`). Each building includes grounded sandstone plinths, colonnaded ground-floor shop arcades or recessed timber doors, white chuna drip cornices, projecting jharokhas, and warm amber emissive windows for night readability. Added the stepped pink-sandstone and marble Choti Chaupar Royal Kund Fountain (`handmade_p5w15.landmark.choti_chaupar_fountain.a`), Chandpol Gate flanking pavilions (`chandpol_pavilion.a`), 53 warm Jaipur heritage streetlamps (`bazaar_lantern_arch.a`), and glowing bazaar fascia signboards (`chandpole_board.a`). Removed 108 orphaned floating landmark/rooftop fragments including the hovering Hanuman Temple trishul and bastion flagpole.
- **Reshaped (Front B — The Ground):** Snapped all 3,833 road segments to exact rendered ground-mesh elevation (`road Bmid: 2.61% -> 0.00%`, `road Fmid: 3.96% -> 0.03%`, `Ball: 7 -> 0`), grounded all 1,192 roots (`rootB: 3.50% -> 0.34%`, `rootF: 0.22% -> 0.17%`), added Kota stone and red sandstone plazas (`kota_plaza.a`), raised sandstone bazaar footpaths (`bazaar_footpath.a`), and Nahargarh rubble retaining walls (`retaining_wall.a`) along the northern foothill slopes (`c10_11`/`c10_12`/`c11_11`), and populated `zone.json` `groundOverrides` across all 8 chunks to eliminate bare dirt defaults.
- **Look Bible (Worn Pink Core — West Gate):**
  - Primary facades: Jaipur Terracotta Pink (`c01`/`c02`), Aged Geru Ochre (`c05`), Warm Chuna Buff (`c08`), and Monsoon-Weathered Sandstone (`c12`), paired with crisp white lime-plaster (`chuna`) drip bands and dark maroon/sandstone plinths.
  - Night palette: Warm 2700K sodium-amber heritage streetlamps (`bazaar_lantern_arch.a`) casting ground pools, paired with warm amber interior window emissives across 2- and 3-storey facades.
  - Street-life debt duties: In-situ `micro_details.bundle.*`, `market.cart.*`, and `kitchen_bath.bath.*` ensembles grounded along Chandpole Bazaar, Purani Basti, Choti Chaupar, and Gangauri Bazaar.

## Round 2 Quality Overhaul (Textures, Architecture, Street Life & 100% Vision PASS)

Following the owner's quality review of Round 1, Round 2 overhauled all `handmade_p5w15` architectural recipes, textures, street density, and remaining visual defects:

1. **8 Custom 512×512 Jaipur PBR Textures (`public/assets/objects/tex/handmade_p5w15/*.png`):**
   - `jaipur_pink_plaster.png` (authentic lime-plaster stucco with subtle masonry courses)
   - `jaipur_ochre_haveli.png` (warm sandstone-ochre haveli facade plaster)
   - `jaipur_jaali_screen.png` (perforated Rajasthani carved sandstone lattice)
   - `jaipur_awning_stripe.png` (Jaipur bazaar striped canvas awning)
   - `jaipur_sign_fascia.png` (iconic pink-and-white Jaipur bazaar fascia signboard)
   - `jaipur_carved_plinth.png` (dressed red sandstone ashlar plinth)
   - `jaipur_kund_water.png` (shimmering turquoise-blue stepped kund water)
   - `jaipur_kota_paver.png` (honed Kota stone courtyard & plaza flagstones)
2. **14 Upgraded Volumetric Jaipur Architectural Recipes (`handmade_p5w15`, 0 errors / 0 warnings in `qa_objects.py`):**
   - Upgraded all 12 Round-1 recipes with PBR textures, arched veranda colonnades, striped canvas awnings, pink-and-white fascia signboards, carved sandstone chhajjas, projecting bangaldar jharokha balconies, perforated jaali screens, crenellated kangura merlon parapets with white chuna coping, and marble-domed rooftop chhatri cupolas.
   - Added 2 new recipes: `handmade_p5w15.bldg.bazaar_row_wide.a` (10.8m 5-bay continuous bazaar colonnade row closing street-wall gaps on wide footprints) and `handmade_p5w15.prop.bazaar_canopy_stall.a` (lively striped-canopy street stalls).
   - Replaced the legacy roundabout island at Choti Chaupar (`c11_14`) with `handmade_p5w15.landmark.choti_chaupar_fountain.a` (stepped Kota plinth, Makrana marble coping, shimmering turquoise kund water, and red-sandstone lotus centerpiece).
3. **Improved Ground & Road Continuity (`9,956` placements, `qa_zones.py` 0 errors):**
   - Grounded road segments increased to **4,045** (`3,603` kept + `442` gently nudged; `roads_dropped_overlap` reduced from `260` -> `163`, G4 coverage 99–100%).
   - `grade_z20.py`: **road `Bmid=0.00%` (0/3,930), `Fmid=0.03%` (1/3,930), root `B=0.26%` (3/1,164), root `F=0.17%` (2/1,164)**.
4. **Native Vision Re-Verification (`162/162` PASS = `100.0%`):**
   - Re-captured all 10 `640×360` `TIER=low` `RD=420` before/after showcase frames plus all 5 Round-1 failed views (`kb_dhaba_basin_balti` ×3, `ix_gangauri_choti_day`, `sk_out_east_night`) and 3 additional street/market/water closeups, inspecting every PNG with native vision (`view_file`).
   - All 5 Round-1 defects are resolved; `fleet/part5/w15/vision-ledger.jsonl` now stands at **162/162 PASS (100.0%)**.

## Round 3 Quality Overhaul (True Sunlit Jaipur PBR Albedo, High-Detail Custom LODs & Rich Street Life)

Following Round 2 vision inspection and owner feedback, Round 3 resolved two fundamental visual bottlenecks and elevated street-level richness:

1. **Fixed PBR Albedo Double-Multiplication (`gen_textures_p5w15.py` + `build_recipes_p5w15.py`):**
   - Converted tintable plaster, sandstone, plinth, and Kota paver textures to high-value (215–248) neutral-warm architectural surface maps with crisp lime-plaster grain, mortar courses, and white chuna filigree borders so Three.js `material.color * map` renders **true sunlit Jaipur Terracotta Pink (`#e69e8c`), Aravalli Sandstone Buff (`#e6c090`), and Chuna Cream (`#f2e4d0`)** instead of oversaturated dark crimson.
2. **Custom High-Detail `lod1` & `lod2` Across All 14 `handmade_p5w15` Recipes (`qa_objects.py` 0 errors / 0 warnings):**
   - Replaced auto-stripped 36–96 tri LOD1s with silhouette-preserving smart LODs (`choti_chaupar_fountain.a` `1440/956/320`, `chandpol_pavilion.a` `1192/960/312`, `bazaar_haveli_3f.a` `1548/956/320`, `bazaar_row_wide.a` `828/828/312`).
   - Result: All 4 marble-domed corner chhatris + sparkling turquoise water jet on Choti Chaupar Royal Kund, triple marble-domed chhatri pavilions flanking Chandpol Gate, and twinkling amber night windows across the entire skyline now render crisply at medium and far distances.
3. **4-Sided Architectural Detail & Enriched Jaipur Street Life (`9,979` placements):**
   - Added arched jaali windows, sandstone sills, chuna string courses, and warm night window glow on left, right, and back walls of every building recipe (zero blank box walls from any angle).
   - Added 25 grounded street-life elements (decorated & CNG auto-rickshaws, scooters, cycle rickshaws, flower/jalebi/bangle/fruit/chai carts, neem & gulmohar trees, and festive fairy-light arches) across Chandpole Bazaar, Choti Chaupar, Iswari Lat, Gangauri Bazaar, and Purani Basti.
4. **Native Vision Re-Verification (`162/162` PASS = `100.0%`):**
   - Re-captured and visually verified all 10 `640×360` `TIER=low` `RD=420` showcase frames plus `wg_choti_fountain_day`, `st_chandpole_bazaar_w_day`, and `sk_out_east_night` (`246k` tris), updating `research/qa/part5-w15/before_after/` and `fleet/part5/w15/vision-ledger.jsonl`.

## Round-4 Quality Overhaul (4-Sided Ground-to-Roof Craft, Tripolia Colonnade & Dense Street Life)

- **15th Custom Recipe (`handmade_p5w15.bldg.tripolia_arcade_3f.a`):** Grand 12.4m 3-storey 5-bay royal Jaipur bazaar colonnade (`2424/952/316` tris; variants `tripolia_pink`, `chandpole_rose`, `sargasuli_buff`) with twin rooftop marble-domed chhatris, 3 projecting jharokhas, 5 striped shop awnings, fascia signboard, and kangura parapet — **170 placements** across Chandpole, Choti Chaupar, Tripolia/Iswari Lat, and Gangauri Bazaar.
- **4-Sided Ground-to-Roof Architectural Craft:** Upgraded all core `handmade_p5w15.bldg.*` recipes with ground-floor carved side/back wooden doors, white sandstone frames, projecting chhajjas, warm terracotta/Kota terrace roofs (`#d8be9e`), and rooftop stairhead mumty cabins (`0` errors, `0` warnings across all 15 recipes in `qa_objects.py`).
- **Curated Bazaar Street-Wall Infill & Street-Life Enrichment (`rebuild_z20.py`):**
  - Expanded road overlap recovery (`roads_dropped_overlap` reduced from `163` -> `113`; **3,980** grounded roads at `Bmid=0.00%`, `Ball=0`, `Fmid=0.05%`).
  - Added royal colonnade infill framing Iswari Lat / Sargasuli, Choti Chaupar, Chandpole Bazaar, and Gangauri Bazaar, plus continuous sandstone footpaths (**28** runs), Kota stone plazas (**13**), striped canopy stalls (**20**), glowing heritage signboards (**6**), warm streetlamps (**50**), and **61** grounded street-life elements (marigold bunting, festive fairy-light arches, auto-rickshaws, cycle rickshaws, scooters, flower/sweet/bangle/chai/chaat/coconut/corn carts, cast-iron garden benches, and neem/gulmohar shade trees).
- **Verified Round-4 Gate Results:**
  - `tools/objects/qa_objects.py --category handmade_p5w15`: **15 recipes — PASS (0 errors, 0 warnings)**
  - `tools/part2/qa_zones.py --zone z20`: **10,055 placements — PASS (0 errors, 0 G6 warnings)**
  - `grade_z20.py`: **3,980 roads (`Bmid=0.00%`, `Ball=0`, `Fmid=0.05%`), 1,178 roots (`rootB=0.25%`, `rootF=0.17%`)**
  - `fleet/part5/w15/vision-ledger.jsonl`: **162 / 162 PASS (`100.0%`)**, with all 10 `research/qa/part5-w15/before_after/after_*.png` showcase frames re-captured full-frame (zero HUD/minimap) and native-vision verified.
