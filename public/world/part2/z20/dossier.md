# Zone Z20 Dossier — Chandpole & West Walled City

> **Zone:** `z20` | **Chunks:** `c10_11`, `c10_12`, `c10_13`, `c10_14`, `c11_11`, `c11_12`, `c11_13`, `c11_14`
> **Landmarks:** Chandpol Gate (`c10_13`), Choti Chaupar (`c11_14`), Iswari Lat / Sargasuli (`c11_14`), Ishwar Singh Ji Chhatri (`c11_12`)
> **Theme:** Walled City West — Worn Pink Core (`#df8b9b`–`#deb1ab` faded pink, *geru* `#c66b5e`, peeling lime-surkhi `#d9cab3`, Lakhori brick `#a34c3a`, Aravalli dust `#cbb596`)

## Research Summary
Field and archival research (see `notes.md`) grounded all 8 chunks in Jaipur's 1727 Sawai Jai Singh II grid, 19th-c. Sawai Ram Singh II terracotta-pink wash, and early 20th-c. Mirza Ismail continuous bazaar verandahs. Key street spines: **Chandpol Bazaar**, **Chhoti Chaupar**, **Tripolia Bazaar**, **Kishanpole Bazar Road**, **Gangauri Bazaar**, **Khajane Walon Ka Rasta** (marble *moorti* sculptors), **Maniharon Ka Rasta** (lac bangles), **Nahargarh Fort Road**, **Govind Rao Ji Ka Rasta**, **Dina Nath Ji Ki Gali**, **Paliwalon Ka Rasta**, **New Rambah Road**, **Vishnu Marg**, and **Brahmpuri Road**.


## c10_11 — Kachhi Basti & Nahargarh Foothill Edge (x=0..400 m, z=400..800 m)

### District Character & Topography
Chunk `c10_11` captures the northernmost western edge of Jaipur's old city where the disciplined Purani Basti street grid breaks apart against the steep quartzite skirt of Nahargarh hill. Terrain rises sharply from **45.4 m** in the southern flats to **91.7 m** along the upper Aravalli slopes (mean 53.2 m). Rather than uniform pink plaster, the built fabric shifts progressively with elevation: below 54 m, fading rose-plaster houses still echo the Worn Pink Core, while the upper terraces switch to unplastered red kiln brick (`walls_gates.wall.brick_red.*`), dry-laid and mortar-patched Aravalli rubble stone (`walls_gates.wall.stone_rubble.*`), grey cement patches (`walls_gates.wall.mixed_patch.*`), lime-washed brick (`walls_gates.wall.brick_painted.*`), and woven bamboo privacy screens (`walls_gates.fence.bamboo_screen.*`). Across the chunk, **1,829 validated placements** spanning **113 distinct catalog references** replace **491 of 492** procedural footprints (**99.80% G2**) and cover **786 of 786** road samples (**100.00% G4**).

### Per-Street & Foothill Building Groups
- **New Rambah Road (70 road samples, 36 fronting dwellings):** Carried on `roads.seg.2l_7m_10m_tire_worn`, `roads.seg.2l_7m_10m_patched`, and `roads.seg.2l_7m_5m_dashed` modules hugging the western rise. Fronting lots pair lower-elevation weathered pink and lime-washed walls with occasional half-open corrugated bazaar shutters (`market.shop.shutter.half.a` / `closed.a`) for neighbourhood chai, hardware, and repair stalls, punctuated by `lights.post.cobra.led3k.a` lamps and parked Splendors and Activas.
- **Nahargarh Fort Road Northern Approach (8 road samples, 3 fronting lots):** Marks the hill-ascent spine climbing north toward the fort switchbacks. Flanked by stepped brick and rubble-stone retaining walls (`walls_gates.wall.brick_red.sloped_site`, `walls_gates.wall.stone_rubble.sloped_site`) that accommodate the steep grade without floating or burying.
- **Unnamed Kachhi Basti & Aravalli Slope Lanes (708 road samples, 452 hillside dwellings):** Narrow 4–6 m gravel-shoulder and patched service lanes (`roads.seg.service_5m_10m_gravel`, `roads.seg.1l_10m_gravel_shoulder`, `roads.seg.1l_5m_plain`) winding between irregular 2–3 storey foothill plots. Adjacent buildings rotate across exposed kiln brick, rubble stone, mixed cement repairs, lime whitewash, and bamboo courtyard screens, topped cleanly (`y_override = base_hi[1] + 0.005`) with 108 corrugated tin overhangs (`stairs_balconies.chajjas.tin.*`) and 121 raw brick parapets, exposed-rebar edges, and Sintex water tanks.
- **Semi-Arid Foothill Ecology & Street Life:** **138 procedural trees** (`tr0`–`tr143`) plus **28 added slope scrub clumps** (166 total vegetation placements) populate the rocky upper band (`z=400..680 m`) with crooked and dry-scrub kikar (`vegetation.tree.kikar.*`), sparse neem, juvenile peepal, sprawling bougainvillea, thorny ber scrub, prickly cactus, and flowering agave. **101 municipal lights**, **12 JVVNL alley power-drop webs**, **10 roadside shrines**, **10 tea/vegetable carts**, and **30 parked two-wheelers/cycles** ground daily foothill life.

### Demolition & Exception Notes
- **1 unreplaced footprint (`b380` at `x=217.9, z=730.2`, 5.0 × 4.0 m, 4F):** Omitted intentionally because its OSM centroid sits directly astride a tight foothill lane fork occupied by a required G4 carriageway module; leaving the narrow lane unobstructed preserves zero-overlap physical clearance while maintaining **99.80%** building coverage.

### Border Stitching (`c10_11`)
- **North (`z = 400 m` → Zone Z14, Nahargarh Fort & Jhotwara East):** `Nahargarh Fort Road` and `New Rambah Road` carriageway modules terminate cleanly within 1.5 m of the northern boundary while keeping all AABBs strictly inside `z >= 400.08 m`.
- **West (`x = 0 m` → Zone Z16, Bani Park & Subhash Chowk):** Western foothill connector lanes terminate inside `x >= 0.08 m` for seamless handoff to Z16's outer-city grid.
- **East (`x = 400 m` → `c11_11`, Brahmpuri Foothill) & South (`z = 800 m` → `c10_12`, Purani Basti):** Shared lanes and slope vegetation stop at the 8 cm internal buffer so zero placements collide across Cluster C or neighboring Z20 clusters.

---

## c10_12 — North-West Purani Basti Residential Mohallas (x=0..400 m, z=800..1200 m)

### Mohalla Fabric & Worn Pink Core Aging
Chunk `c10_12` forms the dense historic residential heart of north-west Purani Basti, sitting on gentler terrain (**49.8 m to 58.4 m**, mean 54.8 m) south of the Kachhi Basti fringe. Every street reads as an authentic 18th–20th century walled-city mohalla: tightly packed 2–4 storey courtyard *pol* houses exhibiting Jaipur's strongest **Worn Pink Core** patina—peeling rose plaster (`walls_gates.wall.pink_peeling.*`), sun-bleached *geru* walls (`walls_gates.wall.pink_weathered.*`), *chuna* lime-whitewashed upper rooms (`walls_gates.wall.lime_white.*`), carved sandstone doorways (`heritage.haveli.doorway.pol.a`), cusped and multifoil verandah arches (`heritage.arch.*`), and timber or sandstone *jharokhas* (`heritage.haveli.jharokha.*`). The chunk contains **2,191 validated placements** across **105 unique catalog references**, achieving **775 of 775** building footprints (**100.00% G2**) and **776 of 776** road samples (**100.00% G4**).

### Per-Street Architectural Composition
- **Nahargarh Fort Road (53 road samples, 61 fronting buildings):** The primary north–south artery through Purani Basti, paved with 7 m worn and patched two-lane modules. Ground floors alternate between open/half-open kirana, tailor, and hardware shop shutters (`market.shop.shutter.*`), wide cusped bazaar arches (`heritage.arch.cusped.wide.a`), and peeling-pink residential portals, crowned by second-tier lime rooms, drying saree lines (`stairs_balconies.balconies.drying.saree_line_240`), desert-cooler balconies, and rooftop Sintex tanks.
- **Govind Rao Ji Ka Rasta (48 road samples, 57 buildings) & Dina Nath Ji Ki Gali (47 road samples, 50 buildings):** Classic 4–6 m Purani Basti residential *rastas* paved with `roads.seg.walled_4m_10m_pink_kerb`, `drain_side`, and `worn` segments. To honor the non-twinning pol-house grammar, adjacent lots rotate across 22 distinct masonry, haveli panel, fresco arch, double timber gate, and carved Ganesh-lintel doorway refs (`doors.frame.wood.haveli_ganesh`), with ±3.8° organic angular variation and stacked upper *jharokhas* or sandstone *jali* parapets (`rooftop.parapet.jaali.sandstone_2m`).
- **Vishnu Marg (51 road samples, 40 buildings) & New Rambah Road Southern Segment (15 road samples, 14 buildings):** Transitional western corridors bridging Purani Basti toward Bani Park and the foothill edge. Mixes weathered pink pol fronts with cement-patched masonry (`walls_gates.wall.mixed_patch.*`), corner chai tapris (`market.cart.chai.tapri.a/b`), and paan kiosks.
- **Jai Lal Munshi Ka Rasta (19 road samples, 9 buildings):** Wider 11 m historic *rasta* in the south-east quadrant, anchored by arcaded haveli frontages (`heritage.haveli.court.arcade.a`), grand sandstone *jharokhas*, and bazaar sodium streetlamps (`lights.post.sodium.bazaar.a`).
- **Inner Purani Basti Galis (543 unnamed road samples, 544 inner-block pol houses):** Tight capillary lanes threaded with **17 overhead JVVNL power webs** (`power_infra.bundle.alley_pcc_web.a`, `wood_heritage_drop.a`), **14 neighbourhood Hanuman and Shiva shrines** (`street.misc.shrine.*`), **16 street carts** (chai, paan, chaat, vegetable bicycles), **48 parked Activas, Chetaks, Splendors, and cycles**, **66 streetlamps**, and **37 courtyard neem, peepal, and bougainvillea placements**.

### Demolition & Exception Notes
- **Zero demolitions:** All **775** procedural building footprints in `c10_12` are represented by validated catalog architecture (**100.00% G2**), using narrow 1 m piers, carved wooden doorways, and small *jharokhas* on compact inner-gali plots rather than dropping tight lots.

### Border Stitching (`c10_12`)
- **West (`x = 0 m` → Zone Z16, Bani Park & Subhash Chowk):** `Vishnu Marg` and western mohalla lanes meet the western border cleanly inside `x >= 0.08 m`.
- **North (`z = 800 m` → `c10_11`) & South (`z = 1200 m` → `c10_13`, Chandpole Core):** `Nahargarh Fort Road`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`, and `New Rambah Road` align directly with `c10_11` to the north and `c10_13` to the south with zero cross-border AABB overlap.
- **East (`x = 400 m` → `c11_12`, Gangauri Bazaar & Ishwar Singh Ji Chhatri):** `Jai Lal Munshi Ka Rasta` and east-running mohalla lanes terminate within 1.5 m of `x = 400 m` for clean continuity into Cluster D.


## c10_13

### Street Character Summary
Chunk `c10_13` (`x = 0..400 m`, `z = 1200..1600 m`) anchors the historic western gateway of Sawai Jai Singh II's 1727 walled city, where the monumental **Chandpol Gate** meets the dense courtyard-house mohallas of **Purani Basti**. North of the gate apron, narrow 5–8.5 m lanes wind between 2–4 storey worn-pink and lime-peeling *pol* houses whose upper floors step out in carved *jharokhas*, saree-draped balconies, and occasional *bangladar* rooftop *chhatris*. Across 1,414 curated placements spanning 98 distinct catalog objects, the chunk balances ceremonial fortification masonry at its southern edge with lived-in residential street rhythm along **Nahargarh Fort Road**, **Jai Lal Munshi Ka Rasta**, **Paliwalon Ka Rasta**, **Govind Rao Ji Ka Rasta**, **Dina Nath Ji Ki Gali**, and **Vishnu Marg**.

### Landmark Ensemble — Chandpol Gate & Chandpole Hanuman Ji Temple
- **Chandpol Gate (`x = 335.2, z = 1554.8`, terrain `y ≈ 60.90 m`, `src="b45"`):** Composed as an 11-piece fortified Moon Gate threshold aligned at `10.8°`. A scaled `heritage.fort.gate.frame.a` central archway in `jaipur_pink` is crowned cleanly at `y = 67.434 m` by `heritage.fort.merlon.run.a` scalloped battlements, with two `heritage.fort.gate.door.spiked.a` leaves (`antique_teak` and `jaipur_maroon`) swung ajar inside the passage. Flanking cylindrical bastions (`heritage.fort.bastion.round.base.a` + stacked `heritage.fort.bastion.round.top.a` + eastern `heritage.fort.flagpole.a`) bracket the portal, extending west into a `heritage.fort.wall.section.a` curtain wall topped with weathered `buff_sandstone` merlons.
- **Chandpole Hanuman Ji Temple (`x ≈ 346..352, z ≈ 1542..1553`, `src="b50"`):** Directly abutting the eastern bastion stands the beloved temple ensemble: a `heritage.temple.shikhara.grand.a` Nagara spire crowned by a gilded `heritage.temple.finial.trishul.a` (`y = 70.942 m`), a tall `heritage.temple.dhwaja.stambha.a` mast flying its saffron pennant at LOD0, a four-pillared `heritage.temple.mandapa.pillars4.a` darshan hall, a carved `heritage.temple.torana.grand.a` entrance arch, a `heritage.temple.deep.stambh.a` oil-lamp column, and a `heritage.temple.bell.frame.a` courtyard bell.
- **Gate Apron Spillover:** Immediately south of the Moon Gate and temple steps, marigold and rose garland pushcarts (`market.cart.flower.garland.a`), an agarbatti incense stand (`market.display.incense.rack.a`), a saffron-draped brass puja table (`market.display.brass.table.a`), a kulhad chai tapri, and a coconut prasad cart mingle with a chaotic tangle of parked Activa, Chetak, and Vespa scooters alongside waiting blue, teal, and marigold e-rickshaws.

### Per-Street Building-Group Reasoning
- **Nahargarh Fort Road (52 footprints, 8.5 m spine):** Treated as the primary north–south ceremonial ascent from Chandpol Gate toward the Aravalli foothills. Street-facing 3-storey footprints alternate carved `heritage.haveli.doorway.pol.a` portals, `walls_gates.wall.sandstone_ashlar.h250_w3` ashlar piers, and `stairs_balconies.jharokhas.haveli.triple_arch_220` oriels, punctuated by heritage chhatri lamps and lime-whitewashed neem shade trees.
- **Jai Lal Munshi Ka Rasta (74 footprints, 11 m width):** Framed as an aristocratic merchant-haveli artery with taller 3–4 storey elevations; prominent corner lots receive stacked upper-floor `heritage.haveli.parapet.jali.a`, `stairs_balconies.balconies.jharokha_parapet.pink_240`, and `heritage.chhatri.rooftop.bangla.a` rooftop pavilions so the skyline steps organically.
- **Paliwalon Ka Rasta (50 footprints) & Govind Rao Ji Ka Rasta (57 footprints):** Classic Purani Basti residential mohallas wearing the **Worn Pink Core** palette (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `chuna_white`, `aged_ochre`). No two neighboring facades repeat a catalog ref within 15 m, mixing weathered and repaired plaster bays with carved timber jharokhas (`heritage.haveli.jharokha.wood.a`), multifoil arches, and lived-in balconies hung with sarees and desert coolers.
- **Dina Nath Ji Ki Gali (29 footprints) & Vishnu Marg (1 footprint) & Inner Chowk Galis (409 footprints):** Tight 4–6 m winding residential alleys paced by compact 1.0–1.8 m stone doorway frames (`doors.frame.stone.cusped_arch`, `heritage.haveli.jharokha.small.a`, `walls_gates.wall.pink_peeling.h220_w1`), corner vermilion shrines (`street.misc.shrine.b/c/e`), overhead PCC alley wire drops (`power_infra.bundle.alley_pcc_web.a`), and magenta bougainvillea climbers.

### Demolitions & Coverage Notes
- **Coverage:** `669 / 672` procedural footprints replaced (`99.55%`, exceeding the 95% target) with `680 / 680` (`100.00%`) road samples covered.
- **Demolished footprints (3):** `b177` at `(237.2, 1264.6)` (`3.9x9.5 m`, 2f), `b222` at `(190.7, 1313.1)` (`5.5x3.6 m`, 2f), and `b608` at `(135.3, 1556.5)` (`4.1x10.3 m`, 2f) sit directly astride sharp inner-gali road junctions where preserving unobstructed 4 m carriageway continuity took precedence over encroaching walls.

### Border Stitching
- **West (`x = 0 m` → `z16` / `z19`):** `Paliwalon Ka Rasta` (`rd1`) and `Vishnu Marg` (`rd64`) terminate their final `roads.seg.walled_4m_5m` modules cleanly inside `1.4 m` of the western boundary for seamless continuation into Bani Park and the Sindhi Camp approach.
- **North (`z = 1200 m` → `c10_12`):** `Nahargarh Fort Road` (`rd76`), `Jai Lal Munshi Ka Rasta` (`rd63`), `Govind Rao Ji Ka Rasta` (`rd61`), `Dina Nath Ji Ki Gali` (`rd105`), and `Vishnu Marg` (`rd64`) hand off straight into Cluster B without crossing the `0.08 m` internal margin.
- **East (`x = 400 m` → `c11_13`) & South (`z = 1600 m` → `c10_14`):** `Dina Nath Ji Ki Gali` and `Paliwalon Ka Rasta` stitch east toward Gangauri Bazaar, while `Nahargarh Fort Road`, `Jai Lal Munshi Ka Rasta`, and `Govind Rao Ji Ka Rasta` connect directly south into Chandpol Bazaar.

---

## c10_14

### Street Character Summary
Chunk `c10_14` (`x = 0..400 m`, `z = 1600..2000 m`) captures the bustling mercantile heart of Jaipur's western walled city, anchored by the 14 m wide **Chandpol Bazaar** arcade and its legendary southern craft lanes. Whereas `c10_13` reads as residential Purani Basti, `c10_14` shifts decisively into ground-floor commerce: continuous pink verandah colonnades, open corrugated shutters revealing teak counters and merchant *gallas*, marble-sculpting *moorti* ateliers on **Khajane Walon Ka Rasta**, and wholesale *mojari* footwear and textile godowns along **Baba Harish Chandra Marg**, **Khejron Ka Rasta**, and **Bhindo Ka Rasta**. Across 1,611 placements (113 unique catalog objects), every arterial and back-alley reflects active trade under weathered Jaipur pink lime plaster.

### Bazaar Craft Precincts & Shop Interiors
- **Chandpol Bazaar Verandah Spine (`cl=2`, 14 m arterial):** Paved with alternating `roads.seg.4l_14m_10m_tire_worn`, `patched`, `median`, and `zebra` carriageways, flanked by double-bay and wide cusped verandah arches (`heritage.arch.cusped.double.a`, `heritage.arch.cusped.wide.a`, `heritage.haveli.court.arcade.a`). Beneath the colonnades, open shutters expose `market.shop.counter.wood.a` counters, hand-knotted `market.display.carpet.roll.rack.a` stands, tiered spice displays (`market.display.spice.tier.a`), striped cloth awnings (`soft_cloth.awning.striped_shop_200.a`), and heritage pink arch signboards (`signage.shop.arch.bazaar.a`).
- **Khajane Walon Ka Rasta Marble-Sculpting Corridor (`cl=4`, 8.5 m):** Celebrated across Rajasthan for hereditary *moorti* sculptors working Makrana white and black stone. Open shopfronts along its 54 footprints are outfitted with `market.shop.counter.marble.a` display slabs, `stairs_balconies.stairs.marble.checker_plinth_060` statue plinths, `decor.mandir.marble_makrana` carved temple specimens, `market.display.brass.table.a` idol stands, and interior `market.shop.wall.shelf.a` tool racks.
- **Baba Harish Chandra Marg, Khejron Ka Rasta & Bhindo Ka Rasta (119 combined street-facing footprints):** Traditional *mojari* shoemaking workshops and textile wholesale gallis dressed with `signage.shop.footwear.a`, `market.display.shoe.rack.a`, `signage.shop.textiles.a`, vertical and stacked bandhani cloth bolts (`market.goods.cloth.bolt.vert.set.a`, `market.goods.cloth.bolt.stack.a`), garment racks, carpet rolls, and cushioned `market.shop.cash.galla.b` desks behind half-raised shutters.

### Per-Street Building-Group Reasoning
- **Chandpol Bazaar Frontage (41 footprints):** Treated as formal Mirza Ismail-era uniform-height commercial arcades on the ground storey (`market.shop.shutter.open.a/half.a`, `heritage.arch.pointed.tall.a`) topped by varied 3–4 storey residential upper stacks (`stairs_balconies.jharokhas.bazaar.single_arch_140`, `rooftop.structure.mumty.with_tank`, `heritage.haveli.parapet.jali.a`) so the roofline breaks organically above the disciplined colonnade.
- **Khajane Walon Ka Rasta (54 footprints):** Blends `walls_gates.gate.rolling_shutter_small.half_open_220` stone-dusty workshop bays with `doors.frame.stone.makrana_marble` thresholds and `walls_gates.wall.pink_peeling.h250_w3` upper walls reflecting decades of marble-dust weathering.
- **Baba Harish Chandra Marg (45 footprints), Khejron Ka Rasta (42 footprints) & Bhindo Ka Rasta (32 footprints):** Dense commercial-residential shophouses mixing `market.shop.shutter.closed.a` wholesale godowns, `heritage.arch.horseshoe.a` and `heritage.arch.multifoil.a` dharamshala entries, and stacked lived-in balconies, punctuated by 17 small roadside shrines, 21 chai/chaat/bangle/fruit carts, 24 parked scooters and CNG autos, and 68 sodium-bazaar and heritage globe streetlamps.
- **Northern Transition & Inner Craft Galis (533 footprints including Jai Lal Munshi, Govind Rao Ji, Nahargarh extensions & unnamed alleys):** Bridges the mercantile bustle south of Chandpol Bazaar back into quieter courtyard pol-house pockets with varied `faded_jaipur`, `dusty_rose`, `geru_terracotta`, and `warm_ivory` masonry bays and 131 cleanly stacked upper-floor tiers.

### Demolitions & Coverage Notes
- **Coverage:** `744 / 747` procedural footprints replaced (`99.60%`) with `641 / 641` (`100.00%`) road samples covered and 116 dedicated bazaar shop interior / craft display placements.
- **Demolished footprints (3):** `b233` at `(325.5, 1617.1)` (`8.9x7.2 m`, 4f), `b512` at `(83.9, 1773.6)` (`19.5x5.6 m`, 2f), and `b605` at `(8.3, 1785.0)` (`5.7x4.2 m`, 3f) overlapped dense arterial turning radii and western border road aprons where maintaining full 14 m Chandpol Bazaar and side-rasta carriageway clearance prevented overlap.

### Border Stitching
- **West (`x = 0 m` → `z16` / `z19`):** Dual carriageways of `Chandpol Bazaar` (`rd10`, `rd17`, 14 m) and `Bhindo Ka Rasta` (`rd6`, 6 m) terminate cleanly within `1.4 m` of `x = 0 m`, aligning directly with the approach roads leaving Chandpol toward Sindhi Camp and Civil Lines.
- **South (`z = 2000 m` → `z23` / `z27`):** `Baba Harish Chandra Marg` (`rd0`), `Bhindo Ka Rasta` (`rd3`), `Khajane Walon Ka Rasta` (`rd14`), and `Khejron Ka Rasta` (`rd44`) carry full road-module continuity to the southern walled-city seam leading into Walled City South (`z23`) and MI Road / C-Scheme (`z27`).
- **East (`x = 400 m` → `c11_14`) & North (`z = 1600 m` → `c10_13`):** `Chandpol Bazaar` (`rd89`, `rd91`) and `Dina Nath Ji Ki Gali` (`rd101`) feed directly east toward Choti Chaupar in Cluster D, while `Nahargarh Fort Road`, `Jai Lal Munshi Ka Rasta`, and `Govind Rao Ji Ka Rasta` align seamlessly north into `c10_13`.


## c11_11 — Brahmpuri Road & Tanaji Marg Hill-Base Mohalla

**Bounds:** `x = 400.0..800.0 m`, `z = 400.0..800.0 m` | **Elevation:** `35.28 m .. 51.55 m` (rising gently toward the Nahargarh scarp)
**Totals:** `1,125` placements across `100` unique catalog refs — **G2:** `341/341` (`100.00%`, `0` demolitions, `88` stacked upper-storey tiers) | **G4:** `579/579` (`100.00%`) | **G1/G3/G6:** `0` errors, `0` warnings.

### Street Character & Neighborhood Fabric
Brahmpuri is the oldest priestly and artisan settlement tucked immediately north of Jaipur's walled ramparts at the skirt of Nahargarh hill. Unlike the formal bazaar grids of Chandpol or Tripolia to the south, `c11_11` reads as a tight, organic hill-base mohalla of 2- and 3-storey courtyard dwellings threaded by two historic arteries: **Brahmpuri Road** (8.5 m carriageways built with `roads.seg.2l_7m_5m_dashed`, `2l_7m_5m_solid_yellow`, `2l_7m_10m_tire_worn`, and `2l_7m_10m_patched`) and **Tanaji Marg** (6.0 m lane surfaced with `roads.seg.service_5m_5m` and `service_5m_10m_plain`). Seventy-four winding unnamed inner gallis (`4.0–6.0 m`) branch off these two corridors using `roads.seg.walled_4m_5m`, `walled_4m_10m_worn`, and `walled_4m_10m_pink_kerb`.

Along the main bends of Brahmpuri Road and Tanaji Marg, corner devotional nodes anchor the neighborhood's sacred rhythm: `heritage.temple.shrine.small.a` and `heritage.temple.shrine.small.b` in `jaipur_pink` and `buff_sandstone`, paired with fluttering `soft_cloth.flag.temple_pole_short.a` saffron dhwajas and `street.bench.stone.slab.c` chabutra benches where morning walkers gather.

### Per-Street Building-Group Reasoning
- **Brahmpuri Road (36 directly fronting footprints):** Treated as older ochre, lime-chuna, and sun-faded rose havelis rather than commercial bazaar arcades. Ground levels alternate across `walls_gates.wall.pink_weathered.h250_w3`, `walls_gates.wall.lime_white.h250_w3`, `walls_gates.wall.sandstone_ashlar.h250_w3`, `heritage.haveli.doorway.pol.a`, `heritage.arch.cusped.single.a`, and carved teak `walls_gates.gate.wood_double.arched_haveli_300` portals, with zero adjacent twinning. Three- and four-storey structures receive cleanly stacked upper tiers (`y_override = base_hi[1] + 0.005`) including `heritage.haveli.jharokha.grand.a`, `stairs_balconies.jharokhas.haveli.bangladar_dome_240`, `stairs_balconies.balconies.proj.std_240_lotus`, and `rooftop.parapet.merlon.scalloped_2m`.
- **Tanaji Marg (7 fronting footprints):** Stepped residential plots climbing the foothill contour, composed in `warm_ivory`, `pale_ochre`, and `jodhpur_buff` masonry with `doors.frame.stone.haveli_bracket` and `heritage.arch.ogee.bangladar.a` entrances, topped by projecting wooden jharokhas and scalloped parapets.
- **Inner Brahmpuri Gallis & Hill-Base Clusters (298 footprints):** Two-storey modest courtyard homes mix weathered `walls_gates.wall.brick_painted.h220_w3`, `walls_gates.wall.stone_rubble.h220_w3`, `walls_gates.wall.mixed_patch.h220_w3`, and `doors.panel.arched.jaipur_painted_oldcity` in muted teal and ochre accents; tight irregular plots use narrow `h220_w1` wall bays, `heritage.haveli.jharokha.small.a`, and `doors.frame.stone.dholpur_buff` frames with sub-1.5 m organic offsets so every procedural house is honored.
- **Hill-Base Shade & Daily Street Life:** Sixty of 63 procedural trees are planted across dusty-olive neem, gnarled peepal, jamun, amaltas, and scrubby kikar canopies, complemented by 55 heritage/sodium streetlamps (`sl0..sl85`) and 22 roadside touches—morning chai tapris, milk-delivery bicycles, parked Activa and vintage Chetak scooters, earthen matka pyaus, courtyard tulsi vrindavans, and JVVNL concrete distribution poles.

### Demolitions
Zero procedural buildings were demolished in `c11_11`; all `341` OSM footprints (`b0..b340`) have dedicated catalog replacements.

### Border Stitching
- **North (`z = 400.0 m`, toward `z15` Gaitor Chhatris & North Bank):** Brahmpuri Road and northern hill-base lanes carry continuous carriageway and border-stitching aprons terminating within `1.5 m` of `z = 400.0 m` so the royal cenotaph approach into Gaitor links seamlessly.
- **East (`x = 800.0 m`, toward `z21` Pondrik Park & City Palace north):** Eastern mohalla feeders terminate cleanly at `x = 798.8–799.4 m` with zero AABB bleed across the zone boundary.
- **West (`x = 400.0 m`, toward `c10_11`):** Foothill residential lanes meet `c10_11` strictly inside the `0.08 m` internal margin.
- **South (`z = 800.0 m`, toward `c11_12`):** Brahmpuri Road continues directly south into `c11_12` toward Gangauri Bazaar and the Jai Niwas garden edge.

---

## c11_12 — Ishwar Singh Ji Chhatri, Jai Niwas Garden Edge & Gangauri Bazaar North

**Bounds:** `x = 400.0..800.0 m`, `z = 800.0..1200.0 m` | **Elevation:** `42.65 m .. 55.66 m` (cenotaph ground `48.36 m`)
Authored `1,027` validated records drawn from `129` distinct recipes, achieving complete footprint replacement (`254/254` buildings with `76` stacked upper-floor pieces), full polyline road coverage (`387/387` samples), and clean physical/handmade gates.

### Hero Landmark: Ishwar Singh Ji Chhatri Ensemble (`x = 721.8, z = 1171.3`)
Set within the serene Jai Niwas garden pocket just north of Gangauri Bazaar, the royal cenotaph of Maharaja Sawai Ishwari Singh (d. 1750) forms the unmistakable centerpiece of `c11_12`. The 23-piece hand-composed memorial precinct sits clear of the curving eastern garden road (`rd11`), anchored by a raised carved `heritage.chhatri.cenotaph.plinth.a` (`buff_sandstone`, scale `1.08`, `rotY = 14.0°`) at ground `y = 48.358 m`, cleanly crowned at `y = 49.530 m` (`base_hi[1] + 0.005`) by an 8-pillared domed Makrana marble pavilion (`heritage.chhatri.dome8.a`, `makrana_white`).

Sandstone approach steps (`heritage.temple.jagati.steps.b`) greet visitors from the east path, while four secondary pavilions—two `heritage.chhatri.dome4.b` kiosks (`makrana_white`, `buff_sandstone`), a `heritage.chhatri.garden.a` pavilion, and an `aged_ochre` `heritage.chhatri.jali.a`—frame the four corners of the memorial terrace. On the western garden axis, a carved marble `heritage.water.fountain.lotus.a` provides a quiet focal basin enclosed by seven `heritage.haveli.parapet.jali.a` screen walls, three sandstone benches (`street.bench.stone.slab.a` and `slab.d`), three heritage garden lamps (`lights.post.heritage.chhatri.a` and `park.a`), and tall neem and flowering amaltas shade trees.

### Street Character & Lush Semi-Arid Greenbelt
Where `c11_11` is dense stone-and-plaster mohalla, `c11_12` opens into a noticeably greener transition between the old walled city and the Jai Niwas gardens. **Gangauri Bazaar** (11.0 m northern approach, `roads.seg.2l_7m_*`) enters from the south lined by grain, sweet, and kirana wholesalers, meeting **Brahmpuri Road** (8.5 m) heading north and **Vishnu Marg** (6.0 m, `roads.seg.service_5m_*`) curving westward toward the Aravalli foothills. Honoring the chunk's `210` procedural trees, `195` procedural tree markers (`tr0..tr209`) plus `2` hero garden trees are realized across twenty-plus semi-arid Jaipur species—spreading neem, sacred peepal, scarlet-to-orange gulmohar, broad jamun, golden amaltas, crooked sheesham, kikar, courtyard mango, and magenta bougainvillea—weighted toward `dusty_olive`, `pre_monsoon_dry`, and `monsoon_deep` foliage so the chhatri edge reads genuinely lush without turning tropical.

### Per-Street Building-Group Reasoning
- **Gangauri Bazaar Northern Approach (48 footprints):** Commercial-residential shopfronts built from open, half-open, and shuttered `market.shop.shutter.*` bays alternating with cusped double/wide arches (`heritage.arch.cusped.double.a`, `heritage.arch.cusped.wide.a`), `heritage.haveli.court.arcade.a`, and weathered Jaipur pink masonry. Prominent frontages carry striped canvas awnings (`soft_cloth.awning.striped_shop_200.a`), traditional sweets/kirana signboards (`signage.shop.sweets.b`, `signage.shop.kirana.a`), and stacked upper-storey jharokhas and parapet jalis.
- **Brahmpuri Road Corridor (16 footprints):** Transitions from Gangauri's commercial shutters into quieter residential havelis in `sun_ochre`, `stained_cream`, and `dholpur_pink` stone, with carved `doors.frame.stone.double_portal` entries and rooftop `heritage.chhatri.rooftop.small.a` accents.
- **Vishnu Marg Foothill Edge (6 fronting footprints + western pockets):** Modest 2-storey residential fabric combining `walls_gates.wall.lime_white.h220_w3`, `walls_gates.wall.brick_red.h220_w3`, `walls_gates.wall.stone_rubble.h220_w3`, and `doors.frame.stone.rustic_dressed` frames reflecting the western kachhi-basti transition.
- **Jai Niwas Garden-Edge Pockets & Inner Lanes (184 footprints):** Blended residential courtyards and garden caretaker quarters rotated organically (`±4.2°` jitter) across 25+ architectural refs, punctuated by 34 streetlamps (`sl0..sl50`) and 30 everyday street-life elements (marigold flower carts near the chhatri approach, tender coconut and vegetable thelas, e-rickshaws, commuter scooters, and compact marble roadside shrines).

### Demolitions
All `254` procedural building footprints (`b0..b253`) in `c11_12` were replaced in place with `0` demolitions.

### Border Stitching
- **East (`x = 800.0 m`, toward `z21` City Palace & Pondrik Park):** Garden lanes east of Ishwar Singh Ji Chhatri and north-east Brahmpuri links terminate with border-stitching paving inside `x = 798.8–799.4 m`, keeping all AABBs clear of `z21`.
- **South (`z = 1200.0 m`, toward `c11_13` Gangauri Bazaar core):** Gangauri Bazaar and the eastern Jai Niwas garden lane (`rd11`) align cleanly onto `z = 1198.8–1199.4 m` to join Cluster B/C's Gangauri Bazaar southward toward Choti Chaupar.
- **North (`z = 800.0 m`, toward `c11_11`):** Brahmpuri Road and parallel residential lanes stitch directly across the shared Cluster D seam with `0` cross-chunk overlaps.
- **West (`x = 400.0 m`, toward `c10_12`):** Vishnu Marg and western foothill lanes end cleanly inside `x = 400.6–401.2 m` without encroaching on `c10_12`.


# Zone Z20 Cluster B Dossier — Gangauri Bazaar, Choti Chaupar & Iswari Lat

Cluster B covers the eastern half of Jaipur's western walled-city core across chunks `c11_13` (north) and `c11_14` (south), spanning `x = 400..800 m` and `z = 1200..2000 m`. All placements adhere to the Master Theme Bible's Worn Pink Core palette (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `jaipur_pink`, `terracotta_pink`, `chuna_white`, and `aged_ochre` for Sargasuli and older sandstone fabric) with zero AABB overlaps and 100% road polyline coverage.

## c11_13

### Neighborhood & Street Character
Chunk `c11_13` (`x = 400..800 m`, `z = 1200..1600 m`) is the residential and wholesale heart of Purani Basti's eastern flank, bisected north–south by **Gangauri Bazaar** and laced laterally by **Paliwalon Ka Rasta** and tightly knit courtyard lanes. Unlike the grand ceremonial squares further south, this quadrant reads as a lived-in mercantile fabric where 2-to-4 storey worn-pink *pol* houses press directly against 4–6 m paved *rastas*. Along Gangauri Bazaar, wholesale grain, dry-fruit, spice, and *mithai* (sweet) merchants occupy arcaded ground bays below older haveli upper storeys reminiscent of Puran Singh ji ki Haveli, while the interior mohallas shift to carved wooden *pol* gates, weathered lime-and-pink plaster walls, projecting sandstone *jharokhas*, drying saree lines, and rooftop *jali* parapets with Sintex water tanks.

### Road Network & Surface Rhythm
The 71 procedural road polylines in `c11_13` are surfaced with 406 non-overlapping `roads.*` modules achieving **100.00% G4 coverage** (`474/474` 10 m samples within 8 m; worst gap `6.75 m`). Gangauri Bazaar's 11 m carriageway carries worn two-lane asphalt (`roads.seg.2l_7m_10m_tire_worn`, `2l_7m_10m_patched`, `2l_7m_10m_dashed`) in `jaipur_pink_kerb` and `dusty_dry` finishes, transitioning cleanly into `walled_4m_10m_pink_kerb`, `walled_4m_10m_drain_side`, and `service_5m_10m_plain` along Paliwalon Ka Rasta and the inner Purani Basti *galis*.

### Per-Street Building-Group Reasoning
- **Gangauri Bazaar (`29` direct frontage footprints):** Ground floors alternate between open/half-open bazaar shutters (`market.shop.shutter.open.a`, `shutter.half.a`), cusped and multifoil verandah arches (`heritage.arch.cusped.double.a`, `cusped.wide.a`, `multifoil.a`), and weathered pink masonry bays. Where footprint depth exceeds 5 m, visible interior furnishings—tiered spice displays (`market.display.spice.tier.a`), glass *mithai* display cases (`market.shop.display.case.a`), and traditional merchant *galla* desks (`market.shop.cash.galla.b`)—sit behind the arcade line. Kerbside life adds hot *jalebi* stalls, roasted *chana* carts, kulhad chai tapris, and sweets/kirana signboards.
- **Paliwalon Ka Rasta & Inner Purani Basti Mohallas (`563` replaced footprints):** Each building draws from a 25+ ref rotation of carved *pol* doorways (`heritage.haveli.doorway.pol.a`), recessed haveli panels, frescoed arches, double-leaf arched teak gates, and peeling/weathered pink and *chuna* white masonry (`walls_gates.wall.pink_weathered.*`, `pink_peeling.*`, `lime_white.*`). On 3- and 4-storey houses, upper floors stack cleanly at `base_hi + 0.005 m` using projecting sandstone or timber *jharokhas* (`heritage.haveli.jharokha.grand.a`, `twin.a`, `oct.a`, `wood.a`) and lived-in balconies, topped selectively by rooftop *jali* parapets, small *bangla* chhatris, DTH dishes, or solar/tank assemblies. Tight courtyard plots drop down to narrow stone door frames and carved sandstone pilasters so **592/593 procedural footprints (`99.83%`)** are preserved without crowding neighboring walls.
- **Street Life & Micro-Climate:** 33 heritage lampposts, 11 shade trees (mature neem, courtyard peepal, compact gulmohar), 27 trade carts, 23 parked Activas/Chetaks/e-rickshaws, 13 roadside *devsthan* shrines, and 10 weathered PCC power poles punctuate every 3–5 facades.

### Demolition & Clearance Notes
- **`b298` (`x = 574.1 m, z = 1385.5 m`, `2.8 x 5.2 m`):** Omitted intentionally. Its narrow footprint lies only `1.40 m` from an unnamed inner mohalla lane centerline and collides with the required 4 m walled-city carriageway; leaving it clear preserves unobstructed lane flow and zero G3a overlap.

### Border Stitching (`c11_13`)
- **East (`x = 800 m` → `z21` City Palace & Jantar Mantar Core):** Eastbound residential lanes terminate with final `walled_4m` / `1l_5m` road modules inside `1.5 m` of `x = 800 m`, transitioning the worn-pink Purani Basti fabric cleanly toward the western boundary of the City Palace precinct.
- **South (`z = 1600 m` → `c11_14` Choti Chaupar):** Gangauri Bazaar's `2l_7m` spine runs straight to `z = 1599 m` to meet its continuation into Choti Chaupar's north entrance.
- **North (`z = 1200 m` → `c11_12`) & West (`x = 400 m` → `c10_13`):** All north-south Gangauri segments and westbound Purani Basti *rastas* stop inside the `0.08 m` internal margin so zero AABBs cross into Cluster A or Cluster C.

## c11_14

### Hero Landmark Ensembles
Chunk `c11_14` (`x = 400..800 m`, `z = 1600..2000 m`) anchors Jaipur's western walled city with two unmistakable historical monuments surrounded by specialist craft bazaars:

1. **Choti Chaupar (`x = 568.8 m, z = 1689.7 m`, ground `y = 54.87 m`):** Jaipur's western ceremonial square where **Chandpol Bazaar** (west), **Tripolia Bazaar** (east), **Gangauri Bazaar** (north), and **Kishanpole Bazar Road** (south) converge. The center is anchored by `roads.junc.rbt_med_island_chowk` in `jaipur_pink`, flanked north and south by carved lotus fountains (`heritage.water.fountain.lotus.a`) and framed by four corner chhatri lamp standards. On the north/Gangauri corner stands **Roop Chaturbhuj Temple**, composed from a raised sandstone *jagati* plinth, stacked pink *shikhara*, ochre *amalaka-kalash* finial, descending entry steps, and saffron *dhwaja* flagstaff, while three smaller corner *devsthan* shrines hold the remaining quadrants. Ringing the square are the iconic **chaupar-wallahs**: two paan kiosks (`paan.shop.a`, `paan.kiosk.b`), two tender coconut water carts (`coconut.a`, `coconut.b`), two balloon sellers (`balloon.a`, `balloon.b`), a crate-stacked chai tapri, a sugarcane juice press cart, marigold garland and golgappa stalls, plus queuing CNG autos, e-rickshaws, and a cycle-rickshaw.
2. **Iswari Lat / Isar Lat / Sargasuli (`x = 776.4 m, z = 1620.8 m`, ground `y = 56.76 m`):** Sawai Ishwari Singh's 1749 AD seven-storey **yellow-ochre** octagonal victory tower rising behind Aatish Market off Tripolia Bazaar. It is hand-stacked cleanly across 9 vertical tiers (`y = 56.76 m` to `83.0 m`, rising `26.25 m` above ground) alternating `aged_ochre` and `buff_sandstone` finishes—a raised plinth, octagonal minaret base, three tapered shafts interspersed with three wraparound arched balconies, and an open octagonal *jali* chhatri crown (`heritage.chhatri.jali.oct.a`). Flanking it are an ochre cusped Aatish Market archway, monument signage, and a three-tier ochre gateway annex replacing procedural footprint `b351` (`x = 777.6, z = 1629.2`).

### Per-Street Building-Group Reasoning
Across `c11_14`, **519/520 procedural buildings (`99.81%`)** are replaced alongside **499 road placements (`607/607` samples = `100.00%` G4 coverage; worst gap `6.20 m`)**:
- **Tripolia Bazaar (`30` footprints, 14 m arterial):** Continuous Mirza Ismail-era pink verandah colonnades (`heritage.arch.cusped.double.a`, `court.arcade.a`, open shutters) backed by visible brassware/utensil display tables (`market.display.brass.table.a`) and wholesale wall shelving, accented with heritage bazaar arch signage and kerbside fruit and chai carts.
- **Kishanpole Bazar Road (`22` footprints, 8.5 m south spine):** Pink arcaded textile storefronts housing *bandhani* tie-and-dye garment racks (`market.display.garment.rack.a/b`) and kurta mannequins beneath the verandahs, with `signage.shop.textiles.a` fascia boards and matka kulfi carts.
- **Maniharon Ka Rasta (`42` footprints):** Jaipur's historic lac (*lakh*) bangle makers' lane features dense open-shutter artisan workshops with glass bangle showcases (`market.shop.display.case.b`) and cosmetic tables inside, plus colorful lac bangle carts (`market.cart.bangle.a`, `bangle.b`) lining the narrow pink-kerbed lane.
- **Chandpol Bazaar (`13` footprints, western approach):** Arcade shopfronts displaying *mojari* leather footwear racks and rolled dhurrie carpets leading into Choti Chaupar's west portal.
- **Mishra Rajaji Ka Rasta (`59`), Goghon Ka Rasta (`33`), Dina Nath Ji Ki Gali (`6`), Lalji Sand Ka Rasta (`1`), and Inner Mohallas (`313`):** Dense 3–4 storey worn-pink and peeling-plaster residential-commercial blocks with carved *pol* doorways, stacked sandstone and wooden *jharokhas*, rooftop tanks/parapets, 35 heritage lamps, 29 parked scooters/autos, 14 roadside shrines, and 17 overhead power poles.

### Demolition & Clearance Notes
- **`b87` (`x = 518.6 m, z = 1983.8 m`, `15.9 x 5.4 m`):** Omitted intentionally. Its centroid sits `1.28 m` off a southern service lane right beside the `z = 2000 m` zone boundary; clearing it keeps the southern lane open for seamless cross-zone traffic into `z23`.

### Border Stitching (`c11_14`)
- **East (`x = 800 m` → `z21` City Palace & Jantar Mantar Core):** Tripolia Bazaar's `4l_14m` arterial modules run straight beneath Iswari Lat to within `1.5 m` of `x = 800 m`, aligning directly with Tripolia Gate and the City Palace forecourt in `z21`.
- **South (`z = 2000 m` → `z23` Johari, Bapu & Walled City South):** Kishanpole Bazar Road (`2l_7m`), Mishra Rajaji Ka Rasta, and Goghon Ka Rasta terminate cleanly at `z = 1998..1999 m` for direct continuation toward Ajmeri Gate and Walled City South.
- **West (`x = 400 m` → `c10_14`) & North (`z = 1600 m` → `c11_13`):** Chandpol Bazaar (`4l_14m`) and Gangauri Bazaar (`2l_7m`) stitch flush to the `0.08 m` internal margin without any cross-chunk AABB overlap.

