# Zone Z22 (MI Road & Ram Niwas East / East Walled City Core) — Architectural Dossier (v2 GTA-6 Rebuild)

Zone `z22` spans 9 chunks (`c14_12` through `c16_14`, 1,200 m × 1,200 m, `X ∈ [1600, 2800] m`, `Z ∈ [800, 2000] m`) immediately east of Badi Chaupar / Hawa Mahal and south of Subhash Chowk. Every procedural footprint (`8,352 / 8,352 = 100.00%`) and road centerline (`5,721 / 5,721 = 100.00%`) has been rebuilt with multi-story stacked architecture (`theme.wall.*`, `heritage.*`, `stairs_balconies.*`, `theme.roof.*`, `rooftop.*`), street-facing facade attachments (`doors.*`, `windows.*`, `signage.*`, `micro_details.*`, `power_infra.*`), two hero landmark complexes (**Shri Siddh Ganesh Mandir** in `c16_12`, **Gulzar Masjid** in `c16_14`), and 70+ walkable open-fronted street-level shop interiors across 22 of 23 catalog categories, with zero lazy `walls_gates.wall.*` building substitutes.


## Chunk c14_12

# Chunk `c14_12` Architectural Dossier (v2 — GTA-6 1:1 Rebuild)
## Subhash Chowk South, Dariba Pan North & Chokdi Ramchandra Ji West (Zone Z22)

**World Bounds:** `X ∈ [1600.0, 2000.0] m`, `Z ∈ [800.0, 1200.0] m` (elevation rising gently eastward from `47.43 m` to `59.85 m`)  
**Total Verified Placements:** `3,998` across `864` unique catalog refs and `21 / 23` catalog categories  
**QA Gate Status (`tools/part2/qa_zones.py --zone z22`):** `OK c14_12` — **0 errors, 0 warnings**  
- **G2 Building Coverage:** `1,065 / 1,065` footprints (`100.00%`, zero demolitions, `0` `walls_gates.wall.*` replacements)
- **G4 Road Coverage:** `584 / 584` ten-metre polyline samples across all `93` procedural streets (`100.00%`, worst gap `5.17 m` vs `8.00 m` limit)
- **G6 Handmade Heuristics:** `0` G6a repetition flags, `0` G6b variant-run flags, `0` G6c grid-snapping flags

---

### 1. Multi-Story Walled-City Architecture & Vertical Stratification

Replacing legacy single-wall placeholders entirely (`0` `walls_gates.wall.*` entries), `c14_12` composes all 1,065 plots (619 three-storey, 266 four-storey, and 180 five-storey footprints) into stacked, street-oriented masonry bays:

- **Ground-Floor Envelopes (`1,123` `theme` + `302` `heritage` placements):** Distributed across Jaipur pink chuna plaster (`theme.wall.plaster.jaipur_pink_*`), aged chuna limewash, ochre and geru terracotta plaster, exposed Lakhori and kiln brick, dressed pink/red sandstone, weathered 1970s commercial concrete along the bazaar spines, and carved Rajput haveli arcades (`heritage.haveli.court.arcade.a`, `heritage.haveli.doorway.pol.a`, `heritage.arch.cusped.*`, `heritage.arch.multifoil.a`) concentrated along Dariba Pan, Khavas Ji Ka Rasta, and Basatiyon Ka Rasta.
- **Second-Story Projections (`620` stacked upper bays):** Resting cleanly at `support_top_y + 0.005 m` with subtle human rotational and positional variance (`±1.8°–2.5°`), upper floors combine bazaar and haveli sandstone jharokhas (`stairs_balconies.jharokhas.*`, `windows.jharokha.*`), projected iron-railing and lived-in balconies (`stairs_balconies.balconies.*` — `429` total `stairs_balconies` placements), courtyard haveli balconies, and contrasting upper plaster/brick stories.
- **Third-Story Roofline & Terrace Crowns (`460` stacked roof/parapet/mumty/chhatri caps):** Crowned with lime-terrace, tar-gravel, Mangalore-tile, and tin roof slabs (`theme.roof.*`), jaali and merlon sandstone/brick parapets (`rooftop.parapet.*`), staircase mumty headhouses (`rooftop.structure.mumty.*`), and rooftop Rajput chhatris (`heritage.chhatri.rooftop.*`).
- **Fourth-Layer Rooftop Life (`360` terrace props; `631` total `rooftop` placements):** Populated with Sintex 500 L–5,000 L and pink-plastered RCC overhead water tanks (`rooftop.tank.*`), rooftop solar PV arrays (`rooftop.solar.array.*`), DTH dishes and bamboo/Yagi TV antennas (`rooftop.antenna.*`), galvanized desert coolers and split AC condensers (`rooftop.appliance.*`), and domestic terrace culture—clotheslines, charpais, spice-drying chatais, pickle jars, kite charkhis, and jhulas (`rooftop.life.*`).
- **Street-Facing Facade Attachments (`540` facade fixtures):** Offset cleanly along each building's street-facing normal with >10 cm AABB clearance: carved wooden haveli doors, collapsible bazaar shutters, nimbu-mirchi and Ganesh medallions (`57` `doors`), shuttered/arched/jaali windows and window AC cages (`123` `windows`), bracketed sandstone chajjas, bazaar shop signs, blade signs, wall-art notices (`103` `signage`), awning pendants, wall brackets, and festive torans/kandils (`167` `lights` total), striped bazaar awnings (`72` `soft_cloth` total), leaking AC/downpipe/gali utility bundles (`55` `micro_details`), and wall-mounted JVVNL conduits and fiber boxes (`105` `power_infra` total).

---

### 2. Eight Walkable Open-Fronted Street-Level Shop Interiors

Wide bazaar footprints facing the primary commercial arteries were converted into open-fronted, walkable Jaipur ground-floor shops built atop `interior_arch.floor.*` stone/marble/IPS slabs with rear partitions and interior merchandise (`interior_arch: 8`, `glass: 8`, `furniture: 8`, `kitchen_bath: 5`, `decor: 3`):

1. **Dariba Pan Royal Paan & Zarda Emporium (`b900`, Dariba Pan):** Green polished Kota floor backed by a haveli courtyard arcade, fitted with a paan glass showcase (`glass.showcase.paan.box.a`), shopkeeper rexine stool, brass Ganesh shrine (`decor.devotional.murti_ganesh`), signboard, and warm awning pendant light (`7` placements).
2. **Subhash Chowk Halwai & Kachori Corner (`b9`, Dariba Pan South):** Chequered black-and-white marble slab with fresh Jaipur pink rear wall, curved mithai/kachori display case (`glass.showcase.bakery.curved.a`), low gas bhatti (`kitchen_bath.gas.bhatti_low.a`), stacked brass/steel dekchis, marble tasting table, and customer stool (`7` placements).
3. **Basatiyon Ka Rasta Brassware & Bartan Bhandar (`b615`, Basatiyon Ka Rasta):** IPS concrete shop floor furnished with a brassware display table (`market.display.brass.table.a`), pressure-cooker displays (`kitchen_bath.cookware.cooker_5l.a`), Godrej steel almirah, folding steel stool, and brass aarti thali (`6` placements).
4. **Chokdi Ramchandra Ji Kundan & Polki Jewellers (`b629`, Basatiyon Ka Rasta):** Diagonal chequered marble slab backed by a double cusped heritage arch, outfitted with a velvet Kundan jewelry counter (`glass.showcase.jewelry.counter.a`), standing Polki pedestal, and projecting jewellers blade sign (`5` placements).
5. **Bramha Marg Agrawal Kirana & Dry-Fruit Store (`b498`, Bramha Marg):** Brown Kota stone floor with a shop billing counter (`glass.showcase.shop.counter.a`), agarbatti carton stacks, 3-door steel storage almirah, carved Rajasthani galla stool, and cotton floor dhurrie (`6` placements).
6. **Subhash Chowk South Sharma Chai & Namkeen Parlour (`b239`, Subhash Chowk South):** Worn IPS concrete slab with namkeen glass showcase (`glass.showcase.bakery.countertop.a`), tall kulhad-chai gas bhatti, brass dabara tumblers, painted Jaipur coffee table, floor pouf, and chai rate board (`7` placements).
7. **Ramchandra Ji Pustak & Chashma Ghar (`b648`, Ramchandra Ji South Mohalla):** Matte green Kota floor with faded pink plaster backing, optician glass showcase (`glass.showcase.optician.case.a`), book display stall (`market.display.book.stall.a`), tiered optical frame shelf, wooden billing desk, garlanded portrait frame, and opticals blade sign (`8` placements).
8. **Khavas Ji Ka Rasta Saree & Bandhani Gaddi (`b827`, Khavas Ji Ka Rasta):** Inlaid Kota stone floor dressed with a classic woven cotton gaddi dhurrie (`soft_cloth.dhurrie.border_classic.a`) opening straight onto the Khavas Ji Ka Rasta bazaar edge (`2` placements).

---

### 3. Road Network Stitching & Living Streetscape

- **100% Road Coverage (`488` `roads.*` placements across `93` polylines):** Khavas Ji Ka Rasta, Dariba Pan, Basatiyon Ka Rasta, and Bramha Marg are surfaced with 5 m service blacktop (`roads.seg.service_5m_*`), while inner Chokdi Ramchandra Ji galis transition to 4 m walled-city pink-kerb and drain-side segments (`roads.seg.walled_4m_*`), single-lane inlays, Kota/paver/red-oxide footpath aprons, and roadside stone kerbs. Every border crossing along `X = 1600`, `X = 2000` (meeting `c15_12`), `Z = 800`, and `Z = 1200` (meeting `c14_13`) is stitched within 2 m of the boundary with zero cross-chunk AABB collisions.
- **Street Life & Civic Infrastructure:**
  - **Lighting (`55 / 61` procedural `sl` fixtures replaced + facade/festive lights):** Heritage chhatri, hexagonal lantern, and globe posts along Dariba Pan and Subhash Chowk South; cobra LED and bazaar sodium poles along Khavas Ji Ka Rasta and Bramha Marg.
  - **Power Infrastructure (`105` total):** Overhead JVVNL PCC poles, alley wire-web bundles, pole/plinth distribution transformers (`42` street-level), plus wall-mounted risers and fiber boxes.
  - **Urban Greenery (`103` `vegetation`):** `48` street-edge neem, peepal, amaltas, ashoka, gulmohar, and arjuna trees paired with `55` terracotta planters, marigold flowerbeds, and brick/iron tree guards.
  - **Vehicles & Mobility (`85` `vehicles`):** Curb-parked Jaipur CNG autos, cargo autos, Activa and vintage Chetak scooters, commuter motorcycles, delivery bicycles, and compact hatchbacks/Ambassadors with natural ±4.5° parking angles.
  - **Street Furniture & Vendors (`78` `street`, `45` `market`, `22` umbrellas):** Cast-iron and concrete benches (`32`), JMC waste drums/dalaos (`24`), auto-stand/bus-pole shelters (`10`), traffic cabinets/booms (`12`), and `42` street-vendor carts (chai tapris, golgappa/chaat, fruit, bangle, flower, and coconut carts) shaded by colorful bazaar umbrellas.


## Chunk c14_13

**District:** Badi Chaupar East & Khavas Ji Ka Rasta West (Zone Z22 — Walled City Jaipur)  
**World Coordinates:** `x ∈ [1600.0, 2000.0] m`, `z ∈ [1200.0, 1600.0] m` (400 × 400 m)  
**Terrain Relief:** `51.02 m` to `66.23 m` (gentle southern slope toward Ramganj Bazaar and eastern drainage toward Ramganj Chaupar)  
**Chunk Output:** `public/world/part2/z22/chunks/c14_13.json`

---

## 1. Urban Geography & Street Spine

Chunk `c14_13` captures the dense historic threshold immediately east of Badi Chaupar, where the grand pink-verandah commercial axis of **Ramganj Bazaar** (`cl=2`, 14 m dual carriageway) carries the **Jaipur Metro Pink Line** (`rd37`, `cl=6`, 5 m median corridor from `(1600.0, 1548.3)` to `(2000.0, 1494.8)`) straight across the southern third of the tile toward Ramganj Chaupar (`c15_13`).

Branching south from Ramganj Bazaar into the southern bazaar grid (`c14_14`) are four named heritage rastas (`cl=5`, 6 m):
- **Dhada Market** (`rd02`, `x ≈ 1612.5–1618.6`, `z ≈ 1549.9–1600.0`): wholesale textile and bangle spillover lane just inside Badi Chaupar East.
- **Thakur Pachewar Ka Rasta** (`rd06`, `rd08`, `x ≈ 1701.4–1710.8`, `z ≈ 1526.3–1600.0`): narrow mixed-use rasta flanked by halwai counters and 2–3 story lime-plaster merchants' houses.
- **Basatiyon Ka Rasta** (`rd09`, `rd10`, `x ≈ 1814.5–1833.2`, `z ≈ 1520.8–1600.0`): bustling razai, dhurrie, and brassware bazaar corridor anchored by an indigo-washed corner shopfront (`b568`) at the Metro edge.
- **Mahero Ka rasta** (`rd23`, `rd25`, `rd26`, `x ≈ 1969.8–1984.7`, `z ≈ 1500.1–1600.0`): easternmost south-running lane bordering `c15_13`.

North of Ramganj Bazaar, **Kawatiyo Ka Khurra** (`rd07`, `rd47`) climbs north-northwest from `(1701.4, 1526.3)` to `(1633.8, 1381.4)`, meeting **Bramha Marg** (`rd38`, `rd43`) on the western edge (`x = 1600.0, z ≈ 1388.3`). The entire north-central and northeastern quadrant (`z ≈ 1200–1490`) forms the tight, organic courtyard-haveli fabric of **Khavas Ji Ka Rasta West**, threaded by 67 unnamed residential mohalla lanes (`cl=5` and `cl=6`).

---

## 2. Architectural Composition & Multi-Story Verticality

Every single one of the **942 procedural building footprints** (`b0`–`b941`) is replaced at **100.0% coverage (942/942)** with **zero** `walls_gates.wall.*` placeholders. Ground-floor facades use authentic Jaipur architectural stock: `theme.wall.plaster.*` (fresh, faded, damp, and peeling Jaipur pink, aged chuna lime, ochre, geru terracotta, indigo, mustard, teal), `theme.wall.brick.*` (lakhori intact/eroded/patched, painted pink/peeling), `theme.wall.stone.*` (carved and weathered pink/red/grey sandstone), `theme.wall.concrete.*` (weathered 1970s plastered commercial bays), `heritage.haveli.*`, `heritage.arch.*`, and `interior_arch.wall.*`.

Vertical stratification follows real Walled City massing:
- **Ground Floor (`GF`):** 942 footprints grounded on the exact bilinear heightfield (`+0.01 m`), with deliberate material contrast between neighboring plots (Jaipur pink colonnades along Ramganj Bazaar contrasting against ochre, lakhori brick, and aged chuna along the inner rastas).
- **Second Story (`2F`, 478 stacked compositions):** Placed at `y = gf_top_y + 0.005 m` with subtle organic plan offsets (`±0.05–0.14 m`) inside the supporting footprint. Bazaar fronts receive carved jharokhas (`stairs_balconies.jharokhas.bazaar.*`, `haveli.*`, `royal.*`, `windows.jharokha.*`) and `heritage.haveli.court.balcony.a`, while residential mohalla fronts feature lived-in balconies (`ac_bamboo_300`, `chai_seating_320`, `cooler_clothes_300`, `drying.saree_line_240`, `planter.iron_trough_240`) and contrasting upper-floor plaster.
- **Third Story & Roofline (`3F/Roof`, 463 stacked compositions):** Crowning parapets (`rooftop.parapet.jaali.*`, `coping.*`, `brick.*`, `broken.*`, `heritage.haveli.parapet.jali.a`), lime/tar/terracotta/tin/striped-awning roofs (`theme.roof.*`), staircase mumties (`rooftop.structure.mumty.*`), and rooftop chhatris (`heritage.chhatri.rooftop.*`).
- **Rooftop Life (`366` stacked terrace vignettes):** Overhead Sintex and brick-stand water tanks (`rooftop.tank.*`), solar arrays (`rooftop.solar.array.*`), DTH dishes and bamboo TV antennas (`rooftop.antenna.*`), pigeon coops (`rooftop.structure.pigeon.*`), clotheslines, drying charpais, spice chatais, pickle jar clusters (`rooftop.life.*`), and outdoor AC condensers (`rooftop.appliance.ac.*`).
- **Facade Attachments (`394` street-facing trims):** Ground-level doors (`doors.panel.arched.*`, `doors.special.barn.*`, `doors.flush.*`) and micro-details (`micro_details.bundle.*`, `plumbing.*`, `utility.*`, `wear.*`, `power_infra.wall.*`, `vegetation.tulsi.*`) offset cleanly along each building's outward street-facing normal, paired with GF-cornice chajjas (`stairs_balconies.chajjas.*`), bazaar shop boards (`signage.shop.*`, `signage.biz.*`), awning pendants (`lights.shop.*`), and framed windows (`windows.*`).

---

## 3. Six Walkable Street-Level Shop Interiors

Six spacious `shopfront`/`shopfront_v2`/`indigo_shop` footprints were authored as open-fronted, walkable interiors (56 dedicated interior/facade placements across `interior_arch.floor.*`, `glass.showcase.*`, `furniture.*`, `decor.*`, `kitchen_bath.*`, `soft_cloth.*`, and `market.display.*`):

1. **Badi Chaupar Heritage Textile Gaddi & Block-Print Emporium (`b46`, `1622.8, 1559.4`, 11 placements)** — Corner of Ramganj Bazaar west entry & Dhada Market. Makrana inlay marble floor, white cotton gaddi (`furniture.mattress.cotton_gadda_flat`) with `decor.cushion.baithak_set`, Bandhani dupatta display rack, rolled dhurrie rack, glass swatch counter with crimson `decor.books.bahi_khata`, corner brass mandir, striped bazaar awning, topped by a 2F royal domed peacock jharokha and 3F bangla rooftop chhatri.
2. **Ramganj Halwai Sweet & Namkeen Emporium (`b83`, `1725.8, 1545.4`, 9 placements)** — Ramganj Bazaar & Thakur Pachewar Ka Rasta junction facing the Metro corridor. Polished green Kota floor, curved glass mithai showcase (`glass.showcase.bakery.curved.a`), countertop kachori case, high-flame halwai bhatti, 20 kg besan drum, front bhajiya/namkeen display, steel tasting stool, deity calendar, and warm pendant awning lamps beneath a lit-lamp haveli jharokha and pink heritage mumty.
3. **Metro-Edge Brassware & Jaipur Blue Pottery Emporium (`b568`, `1825.7, 1534.7`, 13 placements)** — Indigo-washed corner shopfront at the Jaipur Metro Pink Line & Basatiyon Ka Rasta north edge. Black-and-white brass mosaic floor, hammered brass display table crowned by a cast-brass peacock, glass jewelry/bangle counter, tall blue-pottery vitrine, cobalt pottery jar, tiled mirror, antique brass chowki, and Sanganeri runner beneath a twin-arch bazaar jharokha.
4. **Kawatiyo Ka Khurra Chai & Kachori Tapri (`b266`, `1666.7, 1448.0`, 9 placements)** — Lakhori brick and geru plaster lane corner on Kawatiyo Ka Khurra. Worn red-oxide floor, simmering low-flame chai bhatti, electric kettle, glass paan/bun-maska box, teak plank bench, woven reed mora stools, namkeen rack, chataai tea corner, and Ajanta wall clock below a lived-in 2F chai balcony.
5. **Basatiyon Ka Rasta Sanganeri Razai & Dhurrie Gaddi (`b102`, `1829.4, 1548.4`, 7 placements)** — Jaipur floral tile floor inside a pink-and-chuna merchant bay, furnished with a carved Rajasthani diwan, stacked cotton razais, kurta garment rack, bordered dhurrie, khes throws, bandhani wall tapestry, and wholesale steel trunk beneath a painted haveli jharokha and rooftop chhatri.
6. **Khavas Ji Ka Rasta Brass, Utensil & Chai Courtyard Shop (`b421`, `1859.4, 1382.8`, 7 placements)** — Central mohalla courtyard haveli (`19.4 × 19.6 m`) anchored by a `heritage.haveli.court.arcade.a` rear bay and Kota border-inlay floor, displaying brass puja utensils, copper tumbler counter, bamboo tokri baskets, marble chakla-belan sets, courtyard charpai, and bolster takia seating below a courtyard balcony and sandstone chhatri mumty.

---

## 4. Living Streetscape & Infrastructure

- **Road Network (`452` `roads.*` placements, 100% G4 coverage: `631/631` samples):** Every arterial carriageway, Metro Pink Line median segment, named rasta, and unnamed mohalla lane is paved and stitched cleanly to all four chunk borders while respecting neighboring `c14_12`, `c14_14`, and `c15_13` geometry with zero cross-chunk AABB overlaps.
- **Power & Telecom (`106` `power_infra.*`):** Bazaar 11 kV/LT overhead bundles, alley PCC webs, compact CSS & 250 kVA plinth distribution transformers, lattice poles, BTS rectifiers, broadband CPE/ONT wall boxes, and voltage danger plaques.
- **Lighting (`211` `lights.*`):** Cobra-head LED street posts matching the 75 procedural `sl` positions, heritage bollards, festive bazaar arch gates, and shop awning pendants.
- **Urban Greenery (`127` `vegetation.*`):** Amaltas mature and boulevard trees matching the 14 procedural `tr` anchors, bamboo tree guards, bougainvillea trellises, canna lily beds, ceramic/terracotta potted aloes, and Jaipur sandstone tulsi plinths.
- **Traffic & Bazaar Life (`92` `vehicles.*`, `93` `market.*`, `90` `street.*`, `23` `soft_cloth.*`):** JCTSL city buses (restricted to Ramganj Bazaar), CNG auto-rickshaws, e-rickshaws, decorated cycle-rickshaws, Activa scooters, commuter bikes, Tata Ace cargo vans, Ambassador cars, delivery bicycles, handpumps, cast-iron benches, dalao bins, ATM booths, fruit/book/cosmetic/balloon carts, open umbrellas, and festive street bunting.

---

## 5. Verification Summary (`tools/part2/qa_zones.py --zone z22`)

| Metric | Result | Target |
|---|---|---|
| Total Placements | **3,820** | 3,400–4,000 |
| Building Coverage (G2) | **942 / 942 (100.0%)** | ≥ 99.5% |
| Road Coverage (G4) | **631 / 631 (100.0%)** | 100% |
| Unique Catalog Refs | **326** | ≥ 180 |
| Catalog Categories Used | **21 / 23** | ≥ 18 |
| `walls_gates.wall.*` Count | **0** | 0 |
| G1 / G2 / G3a / G3b / G3c / G3d / G4 Errors (`c14_13` & cross-chunk) | **0** | 0 |
| G6a / G6b / G6c Uniformity Warnings (`c14_13`) | **0** | 0 |


## Chunk c14_14

## Haldion Ka Rasta & Johari East Jewellery Quarter — Zone Z22

**World Bounds:** `x ∈ [1600.0, 2000.0] m`, `z ∈ [1600.0, 2000.0] m` (400 × 400 m Walled City sector immediately east of Johari Bazaar)  
**Target File:** `public/world/part2/z22/chunks/c14_14.json`  
**Total Placements:** **4,035** (`306` unique catalog refs across `21 / 23` catalog categories)  
**Hard-Gate QA Verdict (`tools/part2/qa_zones.py`):** **0 errors, 0 warnings** (`G0/G1/G2/G3a/G3b/G3c/G3d/G4/G6` all clean)

---

## 1. Urban Morphology & OSM Street Skeleton

`c14_14` captures the dense historic gem-cutting, Kundan-Meena jewellery, textile gaddi, and mishthan-bhandar heart of Johari East. Rather than an abstract grid, the chunk's 69 road polylines (`rd0`–`rd68`, totaling `4,089.8 m` of carriageway) form a tightly woven Jaipur Walled City rasta lattice:

- **Three East–West Bazaar Spines:**
  - **Haldion Ka Rasta** (`rd04, rd05, rd51–rd53, rd40, rd39, rd38`) runs from `(1600.0, 1773.7)` across the entire chunk to `(2000.0, 1719.2)` — the premier Kundan, emerald, and Polki trade axis.
  - **Ghee Walon Ka Rasta** (`rd13, rd12, rd08, rd47, rd33, rd34, rd27`) runs parallel 120 m south from `(1600.0, 1897.3)` to `(2000.0, 1855.8)` — transitioning from heritage residential havelis into sweets, lassi, and kulhad chai shops.
  - **MSB Ka Rasta** (`rd15, rd19, rd21, rd26`) anchors the southern flank from `(1717.8, 2000.0)` to `(2000.0, 1970.9)` — wholesale textile gaddis and diamond/Jadau brokers.
- **Four North–South Cross-Rastas & 32 Inner Galis:**
  - **Dhada Market** (`rd00, rd02, rd06, rd11`) along the western edge (`x ≈ 1618–1663 m`), **Thakur Pachewar Ka Rasta** (`rd57, rd55, rd50, rd09, rd16`) in the west-central spine (`x ≈ 1711–1765 m`), **Basatiyon Ka Rasta** (`rd59, rd62, rd42, rd44, rd45, rd20, rd22`) in the east-central spine (`x ≈ 1833–1884 m`), and **Mahero Ka rasta** (`rd67, rd64`) on the northeast corner (`x ≈ 1985–2000 m`).

### Road Coverage & Border Stitching (G4 = 100.0%)
All `509 / 509` G4 road polyline samples (`10 m` step) lie within `8 m` of a `roads.*` placement (**418** road placements total), using Walled City 4 m carriage modules (`roads.seg.walled_4m_10m_pink_kerb`, `plain`, `worn`, `patched`, `drain_side`, `roads.seg.walled_4m_5m`) paired with Kota stone footpaths and kerbs at tight junctions. Every single one of the **28** border-touching road endpoints across all four edges is stitched within **`<= 1.54 m`** of the chunk perimeter (27 of 28 at `0.00 m`), while respecting read-only neighbor AABBs from `c14_13`, `c15_14`, and `c15_13` so zero cross-chunk G3a collisions occur.

---

## 2. Multi-Story Architectural Composition (100% Building Coverage, Zero `walls_gates.wall.*`)

Every procedural footprint (`b0`–`b973`, **974 / 974 = 100.0%**) is rebuilt from scratch without a single `walls_gates.wall.*` replacement (`0` occurrences). Each plot's ground elevation is oriented toward its nearest rasta normal (or dominant polygon edge inside deep courtyards) and assigned a corridor-authentic mineral palette with neighbor-to-neighbor contrast:

- **Ground Floor (GF — 974 footprints):**
  - *Haldion Ka Rasta & Dhada Market:* Jaipur pink lime plaster (`theme.wall.plaster.jaipur_pink_fresh/faded/peeling/damp`), carved/weathered pink sandstone (`theme.wall.stone.sandstone_pink_carved/weathered/raw`), haveli facade panels and fresco arches (`heritage.haveli.facade.panel.a/b`, `fresco.arch.a`), and cusped/multifoil/bangladar arches (`heritage.arch.*`).
  - *Ghee Walon Ka Rasta, MSB Ka Rasta & Basatiyon Ka Rasta:* Aged and flaking chuna lime (`theme.wall.plaster.chuna_aged/flaking/fresh`), ochre/mustard/geru washes, red sandstone, and haveli mirror facades.
  - *Inner Galis & 1970s Commercial Infill:* Intact/eroded/patched lakhori brick (`theme.wall.brick.lakhori_*`), weathered concrete commercial panels (`theme.wall.concrete.plastered_cracked/patchy`, `precast_weathered`), and compact 1–2 m `interior_arch.wall.*` masonry for historic narrow-lot infills.
- **Second Story (1F — 772 stacked elevations at `y = gf_top_y + 0.005`):**
  - Stacked directly above ground facades with slight organic axial offsets (`0.08–0.24 m`) to prevent artificial grid alignment: bazaar and haveli jharokhas (`stairs_balconies.jharokhas.bazaar.pink_plaster_160`, `twin_arch_180`, `haveli.painted_200`, `bangladar_dome_240`, `windows.jharokha.hero_double_bangaldar.a`, `hero_triple_stained_glass.a`, `double_shuttered.a`), projecting lotus/sunburst/lived-in balconies (`stairs_balconies.balconies.*`, `heritage.haveli.court.balcony.a`), and contrasting upper-story plaster/brick bays.
- **Third Story / Roofline & Parapets (2F/Terrace — 565 stacked crowns at `y = f2_top_y + 0.005`):**
  - Cracked lime terraces, weathered tar-gravel, Mangalore/terracotta tiles (`theme.roof.*`), brick and broken/rebar parapets (`rooftop.parapet.*`), jali parapets (`heritage.haveli.parapet.jali.a`), staircase mumties (`rooftop.structure.mumty.heritage_pink`, `compact_old`, `peeling_old`, `sandstone_chhatri`, `with_tank`), and bangla/small rooftop chhatris (`heritage.chhatri.rooftop.*`).
- **Rooftop Domestic & Utility Life (483 terrace placements at `y = roof_top_y + 0.005`):**
  - Black/green/blue Sintex water tanks (`500L`–`2000L`), booster pumps, solar arrays (`2x1`, `2x2`, `3x1`), DTH/C-band satellite dishes, telecom whips, bamboo and T-post clotheslines, drying charpais, spice chatais, pickle jar clusters, parapet troughs, and 1–2 ton AC outdoor units.
- **Street-Front Facade Attachments (421 cleanly offset placements):**
  - Ground-level doors (`doors.panel.carved.johari_haveli_single`, `haveli_double_portal`, `doors.special.collapsible.shopfront_double`, `glass.door.shop.front.a`), striped and weathered bazaar awnings (`soft_cloth.awning.*`), utility meter banks, downpipes, wall cable risers/tangles (`power_infra.wall.*`, `micro_details.*`), and 1F cantilevered chajjas (`stairs_balconies.chajjas.*`), merchant blade/arch signboards (`signage.shop.*`, `signage.biz.*`, `signage.wallart.*`), awning shop lights (`lights.shop.*`), and window ACs (`windows.ac.*`).

---


Nine road-fronting plots were engineered as open-fronted, pedestrian-walkable ground-floor trade rooms with inlaid Kota/IPS floors (`interior_arch.floor.*`), recessed back walls crowned by 1F jharokhas and 2F chhatris/mumties, and floor-seated interior furnishings (`y = floor_top_y + 0.005`):

| # | Plot | Corridor | Coordinates `(x, y, z)` | Shop Identity & Walkable Interior Highlights |
|---|---|---|---|---|
| 1 | `b718` | Haldion Ka Rasta (West) | `(1665.1, 65.64, 1774.2)` | **Kundan-Meena Jewellery Showroom** — Kota border inlay floor, velvet jewellery counter, Polki pedestal showcase, antique arched mirror, shopkeeper stool, LED display bar, cusped wide arch, hero double bangladar jharokha & bangla chhatri above. |
| 2 | `b506` | Haldion Ka Rasta (Central) | `(1795.8, 64.37, 1739.1)` | **Emerald & Gem-Cutters' Gaddi** — Polished green Kota floor, carved Rajasthani diwan, Jaipur pink dhurrie, bolster pair, brass sorting bajot, wall-mounted specimen vitrine, painted haveli jharokha & heritage pink mumty. |
| 3 | `b898` | Haldion Ka Rasta (East) | `(1913.0, 64.68, 1734.3)` | **Johari Polki & Silver Emporium** — Brown Kota floor, collapsible double shopfront shutter, jewellery vitrine counter, oval antique mirror, glass-front bullion almirah, carved merchant stool. |
| 4 | `b84` | MSB Ka Rasta (West) | `(1789.3, 66.96, 1983.7)` | **Sanganeri Textile & Block-Print Gaddi** — IPS concrete floor, striped 3 m bazaar awning, low Jaipur floor diwan, Bagru indigo ikat dhurrie, diwan bolster set, painted steel fabric-bolt almirah, saree-drying balcony above. |
| 5 | `b110` | MSB Ka Rasta (East) | `(1939.3, 67.49, 1985.0)` | **Jadau & Diamond Wholesale Broker's Gaddi** — Matte green Kota floor, multifoil entrance arch, cushioned bolster diwan, classic bordered dhurrie, side Jadau glass counter, mirrored storage almirah. |
| 6 | `b613` | Ghee Walon Ka Rasta (Central) | `(1778.3, 68.10, 1866.0)` | **Traditional Mishthan Bhandar & Lassi Shop** — Kota border inlay floor, curved glass mithai bakery showcase, halwai 5L vessel, chakla-belan prep station, Nilkamal & folding steel customer stools, bakery signboard. |
| 7 | `b306` | Ghee Walon Ka Rasta (East) | `(1912.7, 69.54, 1870.7)` | **Heritage Kulhad Chai & Kachori Tapri** — Worn IPS concrete floor, lakhori brick back wall, weathered bazaar awning, 7.5L masala chai boiler, electric kettle, low patla and carved wooden stools, wash bucket, chai blade sign. |
| 8 | `b14` | Dhada Market | `(1642.8, 66.19, 1831.1)` | **Lac Bangle & Bridal Jewellery Atelier** — Brown Kota floor, geru-plaster back wall, ogee bangladar arch, lac bangle glass counter, heritage cane diwan, diamond dhurrie, antique arched try-on mirror. |
| 9 | `b640` | Thakur Pachewar Ka Rasta | `(1735.4, 67.95, 1823.5)` | **Silver Bullion & Lapidary Workshop** — IPS concrete floor, collapsible shopfront shutter, plain teak lapidary workbench-diwan, checker dhurrie, Godrej steel safe almirah, gemstone pedestal vitrine. |

---


- **Streetlights (`sl0`–`sl53`):** All **54 / 54** procedural streetlight positions replaced with cobra LED, weathered, smart, and flood posts (`lights.post.*`), complemented by **24** festive Jaipur diya stands, rangoli diyas, and bazaar fairy lights (`lights.festive.*`) along evening shopping stretches.
- **Power Infrastructure (`72` placements):** **42** curbside PCC alley webs, 11kV/LT bazaar pole assemblies, corner junctions, dual pole feeders, and compact CSS transformers (`power_infra.bundle.*`, `power_infra.dt.compact.css.a`), plus **30** wall-mounted cable risers, tangles, and broadband ONT boxes.
- **Vehicles (`85` placements):** Activa, vintage/rusty Chetak, and electric scooters; CNG and cargo autos; decorated and hooded cycle-rickshaws; e-rickshaws; and Tata Ace delivery boxes/flatbeds tucked organically along bazaar curbs.
- **Market Life & Street Greenery (`159` placements):** **44** mobile handcarts (bangle, chai tapri, chaat golgappa, coconut, bhutta, bicycle fruit/veg/bread, balloon), **24** colorful/striped/Rajasthani shade umbrellas, **55** slender/young amaltas and bougainvillea trees, brick-jali/iron/bamboo treeguards, and terracotta/ceramic potted palms, plus **36** cast-iron benches, Jaipur police barriers, cement-bag nakas, and traffic cabinets.

---

## 5. Catalog Distribution & Verification Summary

| Metric | Target | Verified `c14_14` Result |
|---|---|---|
| Total Placements | 3,600–4,200 | **4,035** |
| Building Coverage (G2) | 100% (974/974) | **100.0% (974/974)** |
| Road Coverage (G4) | 100% + `<= 2 m` border stitch | **100.0% (509/509)**, max border stitch **1.54 m** |
| Unique Catalog Refs | `>= 180` | **306** |
| Catalog Categories | `>= 18 / 23` | **21 / 23** |
| Walkable Shop Interiors | `>= 7` | **9** |
| QA Errors / Warnings (`G0`–`G6`) | `0` / `0` | **0 errors, 0 warnings** |

**Category Breakdown (21/23):** `theme` (1,063), `rooftop` (781), `roads` (418), `stairs_balconies` (415), `heritage` (382), `windows` (166), `lights` (147), `doors` (136), `micro_details` (87), `vehicles` (85), `power_infra` (72), `vegetation` (55), `glass` (50), `market` (44), `signage` (40), `street` (36), `soft_cloth` (27), `interior_arch` (15), `furniture` (11), `kitchen_bath` (4), `decor` (1).


## Chunk c15_12

**Quarter:** Basatiyon Ka Rasta, Ramganj North & Historic Mohallas (Zone Z22 — Chokri Ramchandraji / Topkhana Hazuri North)  
**Elevation Band:** `52.50 m` to `60.74 m` (rolling north-to-south gradient descending toward Ramganj Bazaar in `c15_13`)  

---

## 1. Street Geometry & Historic Mohalla Layout

Unlike the wide dual-carriageway boulevard south of it, `c15_12` is a high-density, vertically stacked walled-city residential and craft quarter bisected north-to-south by **Dayanand Marg** (`rd41`, `rd43`, `rd52`, `rd61`, `rd62`, `rd65`; `cl=4`, `8.5 m` wide), which enters at `(2144.7, 800.0)` and exits south at `(2193.5, 1200.0)` into `c15_13` toward Ramganj Chaupar.

Two historic named rastas anchor the western and southwestern flanks:
- **Niway Mahant Ka Rasta** (`rd08`, `cl=5`, `6.0 m`, `(2075.6, 1150.4)` → `(2081.5, 1200.0)`), feeding directly south into the Basatiyon Ka Rasta / Ramganj North commercial seam.
- **Khavas Ji Ka Rasta** (`rd13`, `cl=5`, `6.0 m`, `(2000.0, 983.2)` → `(2045.3, 939.8)`), entering from `c14_12` across the west border into the textile and snack-stall chowk.

Radiating off these three spines are **113 unnamed historic mohalla lanes** (`94` class-5 rastas and `21` class-6 pedestrian galiyas) that form the tight courtyard blocks of **Ramganj North**, the northern extension of **Mahero Ka rasta** (`x ≈ 2240–2390, z ≈ 1020–1200`), and the eastern craft mohallas bordering `c16_12`. All **725 G4 road samples** across all 121 polylines are paved (`514` `roads.*` modules, **100% coverage**) and stitched flush to all four chunk borders with zero cross-chunk AABB interference against `c14_12`, `c14_13`, `c15_13`, or `c16_12`.

---

## 2. Tall Old-City Massing & Vertical Architecture

Every building in `c15_12` rises 3 to 5 stories (`455` 3F, `291` 4F, `136` 5F), with `341` commercial `shopfront_v2` ground floors lining Dayanand Marg, Niway Mahant Ka Rasta, Khavas Ji Ka Rasta, and mohalla cross-lanes. All **882 footprints** (`b0`–`b881`) are replaced at **100.0% coverage (882/882)** with **0** `walls_gates.wall.*` shortcuts:

- **Ground Floor (`GF`, 882 footprints):** Materially stratified by street hierarchy — Jaipur pink plaster and carved pink sandstone along Dayanand Marg (`theme.wall.plaster.jaipur_pink_*`, `theme.wall.stone.sandstone_pink_*`, `heritage.haveli.*`, `heritage.arch.*`), contrasting against warm ochre, geru terracotta, lakhori brick, aged chuna lime, weathered 1970s plastered concrete, and faded indigo/mustard bays inside the mohalla lanes.
- **Second Story (`2F`, 452 stacked galleries):** Seated cleanly at `y = gf_top_y + 0.005 m` with subtle organic offsets. Commercial frontages carry carved jharokhas (`stairs_balconies.jharokhas.bazaar.*`, `haveli.*`, `royal.*`, `windows.jharokha.*`) and `heritage.haveli.court.balcony.a`, while residential galis wear lived-in balconies (`ac_bamboo_300`, `chai_seating_320`, `cooler_clothes_300`, `drying.saree_line_240`, `planter.iron_trough_240`).
- **Facade Detailing (`419` street-facing trims):** Ground-level carved wicket doors, godown sliding doors, and flush brass-inlay doors (`doors.*` — 129 total), micro-details (`plumbing.*`, `utility.*`, `wear.*`, `bundle.*`, `power_infra.wall.*`), plus GF-cornice chajjas, bazaar boards, awning lights, and framed windows (`windows.*` — 118 total).

---


Seven spacious `shopfront_v2` footprints across the entire chunk were crafted as open-fronted, walkable interiors (**67 placements** combining `interior_arch.floor.*`, `glass.showcase.*`, `furniture.*`, `decor.*`, `kitchen_bath.*`, `soft_cloth.*`, and `market.display.*`/`goods.*`):

1. **Niway Mahant Ka Rasta Kirana & Whole-Spice Emporium (`b384`, `2089.2, 1168.8`, 8 placements)** — Polished green Kota floor, ochre/pink walls, glass dry-fruit counter with crimson `decor.books.bahi_khata`, 20 kg atta drum, bamboo tokri of whole spices, namkeen stand, agarbatti wholesale cartons, deity calendar, steel storage trunk, and striped awning below a painted haveli jharokha and pink heritage mumty.
2. **Niway Mahant Master Darzi & Block-Print Tailor Studio (`b394`, `2070.7, 1177.3`, 11 placements)** — Makrana inlay marble floor, tailor cutting gaddi, colorful `soft_cloth.bundle.tailor_scrap_pile.a`, dupatta display rack, stitched kurta garment rack, glass gota/button counter, Sanganeri wall fabric organizer, Ajanta wall clock, and customer folding stool below a twin-arch jharokha.
3. **Khavas Ji Ka Rasta Chai, Samosa & Morning Kachori Corner (`b495`, `2009.5, 959.4`, 10 placements)** — Lakhori brick and geru bay with worn red-oxide floor, twin tall/low gas bhattis, curved glass samosa/jalebi showcase, bhajiya street tray, teak plank bench, woven reed mora stools, side paan box, and chataai tea corner beneath a 2F lived-in chai balcony.
4. **Dayanand Marg Lac Bangle, Gotapatti & Jewellery Emporium (`b283`, `2182.7, 1008.2`, 12 placements)** — Black-and-white brass mosaic floor, glass jewelry showcase crowned by a cast-brass peacock, tall bridal chooda vitrine, bangle/cosmetic table, carved Rajasthani merchant diwan, brass sunburst mirror, block-print runner, and warm awning pendants beneath a royal domed peacock jharokha and bangla rooftop chhatri.
5. **Basatiyon North Brass & Copper Utensil Craft Workshop (`b350`, `2168.0, 1123.9`, 9 placements)** — Brown Kota floor and `heritage.haveli.court.arcade.a` rear bay displaying hammered brass thalis, copper tumbler showcase, brass jug-and-tray sample, aarti thali, marble chakla-belan sets, antique brass chowki, corner brass mandir, and chataai-takia buyer seating below a courtyard balcony and sandstone chhatri mumty.
6. **Ramganj North Wholesale Grain, Spice & Agarbatti Godown (`b696`, `2294.7, 1090.8`, 12 placements)** — Worn IPS concrete floor framed by patchy commercial plaster and lakhori brick, stocked with 20 kg and 10 kg stainless flour/spice drums, stacked agarbatti cartons, stepped produce crates, plastic market baskets, countertop jaggery showcase with bahi-khata ledger, and steel accounts trunk.
7. **Eastern Mohalla Dhurrie, Carpet & Razai Craft Workshop (`b605`, `2359.3, 1080.9`, 5 placements)** — Jaipur floral tile floor and faded indigo rear wall housing rolled carpet/dhurrie racks, unrolled bordered dhurrie, stacked block-printed razai shells, courtyard weavers' charpai, bandhani wall tapestry, and woven khes throws beneath a lit-lamp haveli jharokha and rooftop chhatri.

---


- **Overhead Power & Telecom (`113` `power_infra.*`):** 11 kV/LT bazaar bundles along Dayanand Marg, alley PCC wire webs threading the mohallas, compact CSS & 250 kVA distribution transformers, lattice poles, BTS rectifiers, broadband CPE/ONT wall boxes, and voltage warning plaques.
- **Street Lighting (`199` `lights.*`):** Cobra-head LED street posts anchored to all `78` procedural `sl` locations plus festive bazaar arch gates, heritage bollards, and shop awning pendants.
- **Urban Greenery (`117` `vegetation.*`):** Because `c15_12` has `0` procedural `tr` entries, mature amaltas trees, bamboo tree guards, bougainvillea trellises, canna lily beds, ceramic/terracotta potted aloes, and Jaipur sandstone tulsi plinths were hand-placed along Dayanand Marg verges and mohalla chowks.
- **Bazaar Traffic & Street Life (`93` `vehicles.*`, `94` `market.*`, `78` `street.*`, `18` `soft_cloth.*`):** CNG autos, e-rickshaws, decorated cycle-rickshaws, Activa scooters, commuter bikes, Tata Ace cargo vans, Ambassador cars, delivery bicycles, thelas, cast-iron benches, municipal handpumps, dalao waste enclosures, ATM booths, fruit/book/cosmetic/balloon carts, open umbrellas, and festive street bunting.

---


| Metric | Result | Target |
|---|---|---|


## Chunk c15_13

## Ramganj Chaupar Four-Way Civic Spine, Ramganj Bazaar & Sujrapol Bazaar Road (Zone Z22)

**World Envelope:** `X ∈ [2000.0, 2400.0] m`, `Z ∈ [1200.0, 1600.0] m` (terrain elevation rising from `54.45 m` to `67.03 m`)  
**Verified Placement Count:** `4,079` placements spanning `1,092` distinct catalog recipes across `22 / 23` catalog categories  
- **G2 Building Footprint Coverage:** `828 / 828` procedural footprints (`100.00%`, zero demolitions, `0` `walls_gates.wall.*` wall placeholders)
- **G4 Road Polyline Coverage:** `652 / 652` ten-metre polyline samples across all `96` street segments (`100.00%`, worst gap `7.10 m` against the `8.00 m` threshold)
- **G3 Physical & Cross-Chunk Validation:** Zero intra-chunk and zero cross-chunk AABB collisions (pre-validated against `647` border-zone placements across all eight neighboring Z22 chunks `c14_12..c16_14`); zero floating or buried objects; zero scale or boundary violations
- **G6 Handmade Integrity:** `0` G6a repetition warnings, `0` G6b variant-run warnings, `0` G6c grid-alignment warnings

---

### 1. Ramganj Chaupar Four-Way Civic Crossroads (`2228.8, 1456.4`)

Positioned at the exact geometric center of Zone Z22, `c15_13` revolves around **Ramganj Chaupar**, the historic four-way civic node where four major Walled City arteries meet above the underground **Jaipur Metro Pink Line** corridor: **Ramganj Bazaar** entering from the west (`14.0 m` wide), **Sujrapol Bazaar Road** continuing east toward Surajpol Gate (`14.0 m`), **Dayanand Marg** descending from the north (`8.5 m`), and **Ghat Darwaja Bazaar Road** running south (`8.5 m`), parallel to the western collector spine of **Niway Mahant Ka Rasta** (`6.0 m`).

A dedicated hero civic ensemble anchors the Chaupar intersection (`7` hero placements cleanly threaded around the turning lanes without impeding carriageway continuity):
- **Central Sandstone Chhatri:** An octagonal Rajput sandstone chhatri (`heritage.chhatri.dome8.a` at `(2228.8, 1456.4)`) crowns the crossroads as the visual landmark orienting all four bazaar approaches.
- **Four-Quadrant Illumination & Corner Activity:** Jaipur heritage chhatri streetlamps (`lights.post.heritage.chhatri.a`) frame the approaches alongside JCTSL commuter bus-stop poles (`street.shelter.buspole.*`), evening golgappa chaat and kulhad chai pushcarts, corner shade trees, and traffic-calming street furniture.

---

### 2. Multi-Story Commercial Spine & Vertical Stratification

Unlike the lower mohalla fabric of outer chunks, `c15_13` steps decisively upward around the Chaupar: its `828` procedural footprints comprise `424` three-storey, `165` four-storey, `104` five-storey, and `135` six-storey urban plots. Every single footprint was rebuilt without a single `walls_gates.wall.*` replacement (`958` `theme` + `286` `heritage` placements):

- **Ground-Floor Arterial Contrast (`818` primary envelopes + `10` walkable shop interiors):** Along Ramganj Bazaar and Sujrapol Bazaar Road, 1960s–80s precast and smooth-plastered commercial concrete bays (`theme.wall.concrete.*`, `lime_white`, `mint_civil`, `mustard`) alternate deliberately with Jaipur pink terracotta arcades (`theme.wall.plaster.jaipur_pink_*`, `geru_*`, `ochre_*`, `chuna_*`, pink/red sandstone) and carved Rajput haveli frontages (`heritage.haveli.*`, `heritage.arch.cusped.*`, `heritage.arch.multifoil.a`). Inner Chowkri quadrants behind Dayanand Marg and Niway Mahant Ka Rasta shift toward Lakhori brick, aged chuna plaster, and mohalla haveli doorways.
- **Second-Story Projections (`590` stacked upper bays at `ground_top_y + 0.005 m`):** Upper elevations project outward with bazaar, haveli, and royal sandstone jharokhas (`stairs_balconies.jharokhas.*`, `windows.jharokha.*`, `heritage.haveli.jharokha.*`), cantilevered iron/glass/lived-in balconies (`stairs_balconies.balconies.*`, `314` total `stairs_balconies` placements), and contrasting upper masonry stories.
- **Third-Story Roofline & Terrace Crowns (`470` stacked caps at `floor2_top_y + 0.005 m`):** Lime-terrace, tar-gravel, Mangalore-tile, terracotta, and galvanized tin roofs (`theme.roof.*`) combine with brick/sandstone jaali parapets (`rooftop.parapet.*`), staircase mumty headhouses (`rooftop.structure.mumty.*`), and ornamental rooftop chhatris (`heritage.chhatri.rooftop.*`).
- **Fourth-Layer Rooftop Life (`390` terrace props; `633` total `rooftop` placements):** Crowded Walled City terraces carry Sintex 500 L–5,000 L overhead tanks (`rooftop.tank.sintex.*`), solar PV arrays (`rooftop.solar.array.*`), DTH dishes and C-band/Yagi antennas (`rooftop.antenna.*`), split-AC condensers and desert coolers (`rooftop.appliance.*`), and everyday Rajasthani terrace culture—bamboo clotheslines, charpais, spice-drying chatais, and pickle-jar clusters (`rooftop.life.*`).
- **Street-Facing Facade Attachments (`680` cleanly offset ground-level fixtures):** Offset outward along each building's street-facing normal with >10 cm AABB clearance: `95` shop/business signboards and `35` hoardings/civic wall-art (`135` total `signage`), `95` awning pendants/wall lanterns/festive torans (`160` total `lights`), `90` arched/jaali/AC windows (`220` total `windows`), `75` collapsible bazaar shutters and carved haveli doors (`82` total `doors`), `65` striped cloth shop awnings (`95` total `soft_cloth`), `75` monsoon downpipes/meter banks/wall wear bundles (`micro_details`), `70` wall-mounted JVVNL power risers and fiber NAP boxes (`128` total `power_infra`), `55` sandstone/RCC sun-shade chajjas, and `25` carved haveli entrance gates and pillars (`walls_gates.gate.*`/`pillar.*`, zero `walls_gates.wall.*`).

---


Ten wide commercial plots fronting all five named arteries of `c15_13` were authored as open-fronted, walkable Jaipur shops built atop `interior_arch.floor.*` Kota and IPS slabs (`67` total interior placements spanning `interior_arch: 10`, `glass: 9`, `furniture: 8`, `kitchen_bath: 4`, `decor: 3`, plus dedicated `market`, `soft_cloth`, `signage`, and `lights` fixtures):

1. **Ramganj Saree & Bandhani Textile Emporium (`b611`, Ramganj Bazaar @ `2161.2, 1481.8` — `6` items):** Inlaid Kota floor backed by a haveli courtyard arcade, outfitted with twin Bandhani/silk saree racks (`market.display.garment.rack.a/.b`), vertical cloth bolt stacks, teakwood measuring counter, Jaipur pink gaddi dhurrie, and heritage arch fascia.
2. **Chaupar Royal Kundan & Polki Jewellers (`b643`, Ramganj Bazaar @ `2187.8, 1474.5` — `7` items):** Polished green Kota floor framed by a double cusped heritage arch, featuring a velvet Kundan jewelry counter (`glass.showcase.jewelry.counter.a`), bridal necklace pedestal, tall silver display tower, velvet viewing stool, brass aarti thali, and projecting jewellers blade sign.
3. **Ramganj Lassi, Kulfi & Ice-Cream Corner (`b506`, Ramganj Bazaar @ `2101.6, 1489.7` — `6` items):** IPS concrete floor with Jaipur pink plaster backdrop, curved refrigerated kulfi/mithai showcase (`glass.showcase.bakery.curved.a`), low milk-simmering gas bhatti, marble tasting table, painted Jaipur cafe chair, cold-drink crates, and striped shop awning.
4. **Rajasthani Jutti & Leather Footwear Bazaar (`b567`, Ramganj Bazaar West @ `2016.6, 1501.8` — `6` items):** Brown Kota stone floor with precast concrete commercial bay, Mojari/jutti display rack (`market.display.shoe.rack.a`), glass billing counter, Godrej steel stock almirah, carved customer try-on stool, and warm LED awning lighting.
5. **Surajpol Masala, Dry-Fruit & Spice Emporium (`b680`, Sujrapol Bazaar Road @ `2274.7, 1422.7` — `5` items):** Matte green Kota floor backed by a carved haveli facade panel, displaying tiered spice racks (`market.display.spice.tier.a`), traditional wooden galla cash counter, open gunny bori spice sacks, dry-fruit trays, and 3-door steel cabinet.
6. **Surajpol Halwai, Kachori & Kulhad Chai Parlour (`b712`, Sujrapol Bazaar Road @ `2350.9, 1427.6` — `7` items):** Worn IPS concrete slab with aged chuna rear wall, countertop pyaz-kachori display case (`glass.showcase.bakery.countertop.a`), tall chai gas bhatti, copper-bottom handi, teakwood plank bench, painted chai table, and weathered cloth awning.
7. **Dayanand Marg Brassware & Bartan Bhandar (`b115`, Dayanand Marg @ `2201.3, 1321.5` — `7` items):** Polished green Kota floor with carved pink sandstone backing, brass lota/kalash table (`market.display.brass.table.a`), stainless-steel counter, stacked 5L pressure cookers, folding utility stool, copper kalash, and linear display light bar.
8. **Chaupar Heritage Opticians & Pustak Ghar (`b108`, Dayanand Marg @ `2206.5, 1369.8` — `7` items):** Border-inlay Kota slab inside a mid-century concrete bay, fitted with an optician glass frame showcase (`glass.showcase.optician.case.a`), Rajasthani book stall, tiered optical shelf, cane roundback chair, Ajanta wall clock, and opticals blade sign.
9. **Ghat Darwaja Carpet, Dhurrie & Handloom House (`b655`, Ghat Darwaja Bazaar Road @ `2258.2, 1544.7` — `9` items):** Brown Kota floor backed by a multifoil heritage arch, stocked with a vertical woven carpet roll rack (`market.display.carpet.roll.rack.a`), long handloom wood counter, spread indigo ikat dhurrie, rolled dhurrie bundles, Sanganeri cloth bolt stack, and heritage focus lamp.
10. **Niway Mahant Royal Paan, Attar & Kirana Corner (`b303`, Niway Mahant Ka Rasta @ `2092.4, 1346.6` — `7` items):** Matte green Kota slab with intact Lakhori brick backing, sloped paan glass box (`glass.showcase.paan.box.a`), attar/cosmetics display table, stacked agarbatti cartons, wooden cash counter, garlanded shrine frame, and warm lantern bracket.

---

### 4. Arterial Road Stitching & Living Streetscape

- **100% G4 Road Coverage (`493` `roads.*` placements across `96` polylines):** Four-lane divided `roads.seg.4l_14m_*` modules (medians, bus bays, zebra crossings, planter medians) carry Ramganj Bazaar and Sujrapol Bazaar Road cleanly across `X = 2000` (meeting `c14_13`) and `X = 2400` (meeting `c16_13`); two-lane `roads.seg.2l_7m_*` modules surface Dayanand Marg (`Z = 1200`, meeting `c15_12`) and Ghat Darwaja Bazaar Road (`Z = 1600`, meeting `c15_14`); `service_5m` and `walled_4m` pink-kerb/drain-side modules thread Niway Mahant Ka Rasta and inner galis, bordered by `42` Kota, paver, and red-oxide pedestrian footpath aprons.
- **Civic & Utility Infrastructure:** `58` replaced procedural streetlights (`lights.post.heritage.*` along the Chaupar and pink arcades, `lights.post.cobra.*` on collectors), `58` street-level JVVNL power poles, overhead wire webs, and pole/plinth distribution transformers (`128` total `power_infra`), `120` street-furniture units (`14` bus shelters/auto-stands, `36` benches, `28` waste drums/dalaos, `22` police/safety barriers, `18` traffic cabinets/bollards).
- **Urban Greenery, Mobility & Bazaar Vendors:** `139` vegetation placements (`55` neem, gulmohar, amaltas, peepal, and arjuna shade trees, `34` brick/iron/bamboo tree guards, `50` terracotta planters and flowerbeds), `115` curb-parked Jaipur vehicles (`2` JCTSL Jaipur city/mini buses at arterial bays, `33` CNG and cargo autos, `51` Activa/Chetak scooters, motorcycles, and delivery bicycles, `29` Ambassadors and hatchbacks), and `48` street-vendor carts shaded by `28` colorful Rajasthani market umbrellas.


## Chunk c15_14

## Ghee Walon Ka Rasta, Ghat Darwaja Bazaar Road & Dhada Market (Zone Z22)

**World Bounds:** `X ∈ [2000.0, 2400.0] m`, `Z ∈ [1600.0, 2000.0] m` (elevation `58.34–70.44 m`)  
- **G2 Building Coverage:** `1,070 / 1,070` footprints (`100.00%`, zero demolitions — all 4 previously vacant slivers `b189`, `b198`, `b311`, and `b389` rebuilt cleanly, `0` `walls_gates.wall.*` replacements)

---

### 1. Taller Mixed-Use Skyline & Multi-Story Rasta Architecture

Spanning the south-central commercial core where `Ghat Darwaja Bazaar Road` (`8.5 m` carriageway) intersects `Ghee Walon Ka Rasta`, `Dhada Market`, `Haldion Ka Rasta`, `Dayanand Marg South`, `Niway Mahant Ka Rasta`, `MSB Ka Rasta`, and `Mahero Ka Rasta`, `c15_14` composes all `1,070` plots (625 three-floor, 205 four-floor, 90 five-floor, and 150 six-floor blocks) without a single `walls_gates.wall.*` placeholder:

- **Ground-Floor Envelopes (`1,212` `theme` + `281` `heritage` placements):** Ground bays alternate Jaipur pink chuna plaster (`theme.wall.plaster.jaipur_pink_*`), aged chuna limewash, ochre and geru terracotta plaster, exposed Lakhori and kiln brick, dressed sandstone, weathered 1970s commercial concrete along Ghat Darwaja Bazaar Road, and carved Rajput haveli arcades (`heritage.haveli.*`, `heritage.arch.*`) lining Ghee Walon Ka Rasta and Dhada Market.
- **Second-Story Projections (`700` stacked upper bays):** Resting cleanly at `support_top_y + 0.005 m` (`473` total `stairs_balconies` placements), upper floors layer carved bazaar and haveli sandstone jharokhas, projected iron-railing and lived-in laundry/cooler/planter balconies, courtyard haveli balconies, and contrasting upper-story plaster and brick walls.
- **Street-Facing Facade Attachments (`580` fixtures):** Offset cleanly along each plot's street-facing normal with >10 cm AABB clearance: carved wooden portals, collapsible bazaar shutters, nimbu-mirchi/Ganesh medallions (`61` `doors`), arched/jaali/shuttered windows and AC cages (`124` `windows`), bracketed sandstone chajjas, bazaar shop/business/blade signs and heritage wall art (`112` `signage`), awning pendants, wall lanterns, and festive torans/kandils (`178` `lights` total), striped bazaar awnings (`71` `soft_cloth` total), downpipes/gali utility bundles (`60` `micro_details`), and wall-mounted JVVNL conduits and fiber boxes (`103` `power_infra` total).

---


Eight wide bazaar footprints along the primary commercial arteries open directly onto the street as walkable ground-floor shops built atop `interior_arch.floor.*` stone/marble/IPS slabs (`interior_arch: 8`, `glass: 9`, `furniture: 8`, `decor: 5`, `kitchen_bath: 4`):

1. **Ghee Walon Ka Rasta Desi Ghee, Dry-Fruit & Spice Mandi (`b390`, Ghee Walon Ka Rasta — `6` placements):** Brown Kota floor backed by a haveli courtyard arcade, with wholesale billing/tasting counter (`glass.showcase.shop.counter.a`), jute spice boris, Godrej steel almirah, carved merchant stool, and brass Ganesh altar.
2. **Ghat Darwaja Bazaar Royal Saree & Leheriya Emporium (`b868`, Ghat Darwaja Bazaar Road — `2` placements):** Polished green Kota floor dressed with a classic handwoven cotton gaddi dhurrie (`soft_cloth.dhurrie.border_classic.a`) opening onto Ghat Darwaja Bazaar Road.
3. **Dhada Market Halwai, Ghewar & Pyaaz Kachori Corner (`b73`, Dhada Market & Haldion Ka Rasta — `4` placements):** Chequered black-and-white marble slab with fresh Jaipur pink rear wall, curved mithai glass showcase (`glass.showcase.bakery.curved.a`), and halwai gas bhatti (`kitchen_bath.gas.bhatti_low.a`).
4. **Ghat Darwaja Brassware & Bartan Bhandar (`b788`, Ghat Darwaja Bazaar Road — `5` placements):** IPS concrete floor with ochre plaster wall, brassware display table (`market.display.brass.table.a`), pressure-cooker rows, 3-door steel almirah, and folding steel stool.
5. **Dayanand Marg & Haldion Kundan-Meenakari Jewellers (`b931`, Dayanand Marg South — `7` placements):** Diagonal chequered marble slab backed by a double cusped heritage arch, velvet Kundan counter (`glass.showcase.jewelry.counter.a`), standing Polki pedestal, royal masnad diwan, brass torchiere lamp, Lakshmi-Ganesh altar, and projecting jewellers blade sign.
6. **Niway Mahant Kirana & Masala Wholesale House (`b976`, Niway Mahant Ka Rasta — `7` placements):** Kota inlay floor with chuna-aged wall, billing counter, agarbatti cartons, dal/rice jute boris, Godrej almirah, rexine shopkeeper stool, and cotton floor dhurrie.
7. **Ghee Walon Ka Rasta Kulhad Chai & Paan Parlour (`b507`, Ghee Walon Ka Rasta — `9` placements):** Worn IPS concrete slab with Lakhori brick wall, paan glass box, namkeen counter, tall kulhad-chai gas bhatti, brass dabara tumblers, painted Jaipur tea table, and chai rate board.
8. **MSB Ka Rasta Pustak, Stationery & Chashma Ghar (`b279`, MSB Ka Rasta — `10` placements):** Matte green Kota floor with faded pink plaster wall, optician glass showcase, Hindi/Rajasthani book stall, tiered glass frame shelf, wooden billing desk, garlanded founder portrait, and hanging opticals blade sign.

---


- **100% G4 Road Coverage (`492` `roads.*` across `88` polylines):** `Ghat Darwaja Bazaar Road` (`8.5 m`) is surfaced with two-lane dashed, tire-worn, and patched blacktop (`roads.seg.2l_7m_*`), while `Ghee Walon Ka Rasta`, `Dhada Market`, `Haldion Ka Rasta`, `Niway Mahant Ka Rasta`, and `MSB Ka Rasta` transition to 5 m service asphalt (`roads.seg.service_5m_*`), 4 m walled-city pink-kerb lanes (`roads.seg.walled_4m_*`), Kota footpaths, and stone kerbs. All border crossings at `X = 2000` (`c14_14`), `X = 2400` (`c16_14`), `Z = 1600` (`c15_13`), and `Z = 2000` (Ghat Gate South) stitch smoothly within 2 m of chunk edges with zero cross-chunk overlaps.
- **Street Life & Civic Infrastructure:** `56 / 64` procedural streetlamps replaced (`178` total `lights`: heritage globes/chhatris inside the rastas, cobra LED and sodium posts along Ghat Darwaja Bazaar Road), `103` `power_infra` poles/webs/transformers/wall conduits, `100` `vegetation` (`46` street trees + `54` planters/tulsi/flowerbeds/tree guards), `84` `vehicles` (CNG autos, Activa/Chetak scooters, motorcycles, bicycles, hatchbacks/Ambassadors), `80` `street` benches/waste drums/auto-stands/traffic cabinets, and `47` `market` vendor carts/displays shaded by `20` bazaar umbrellas.


## Chunk c16_12

## Shri Siddh Ganesh Mandir Hero Precinct & Surajpol North East Colony (Zone Z22)

**World Bounds:** `X ∈ [2400.0, 2800.0] m`, `Z ∈ [800.0, 1200.0] m` (terrain elevation `58.09–62.24 m`, temple courtyard at `59.67 m`)  
- **G2 Building Coverage:** `644 / 644` footprints (`100.00%`, zero demolitions — including previously vacant sliver `b216`, `0` `walls_gates.wall.*` replacements)

---

### 1. Hero Landmark: Shri Siddh Ganesh Mandir (`x = 2672.9, z = 949.7`)

Centered on the northeastern sacred precinct and integrating adjacent footprints `b229`, `b230`, `b231`, `b233`, and `b234`, the temple complex comprises **70 dedicated zero-overlap architectural, interior, water, sacred-tree, and approach-bazaar pieces** oriented west toward devotees approaching from the lane (`rotY = 270°`):

- **Multi-Tiered Stacked Shikhara & Subsidiary Spire (`sits_on` at `y = support_top_y + 0.005 m`):**
  - *Main Garbhagriha Sanctum (`2679.2, 943.0`, `b230`):* Grand Jaipur-pink Nagara spire (`heritage.temple.shikhara.grand.a`) crowned by a buff-sandstone carved amalaka & kalash (`heritage.temple.amalaka.kalash.a`) and gilded brass finial (`heritage.temple.finial.trishul.a`), entered through a red-sandstone carved doorway (`heritage.temple.garbhagriha.door.a`).
  - *Six-Tier Stacked Southern Shrine (`2679.6, 956.4`, `b231`):* Buff-sandstone jagati plinth (`heritage.temple.jagati.plinth.a`) stacked vertically with base, mid, and upper carved shikhara tiers (`heritage.temple.shikhara.tier.base/mid/top.a`), amalaka/kalash (`heritage.temple.amalaka.kalash.b`), and gilded lotus crown (`heritage.temple.finial.lotus.a`).
  - *Eight-Pillared Assembly Mandapa (`2672.9, 949.7`):* Buff-sandstone pillared pavilion (`heritage.temple.mandapa.pillars8.a`) crowned by a Jaipur-pink ribbed temple dome (`heritage.temple.dome.ribbed.a`), red-sandstone amalaka/kalash, and lotus finial, flanked by four fluted Rajput pillars (`heritage.pillar.rajput.fluted.a`) and carved jaali/brass-chain stone railings.
- **Ceremonial Gateways, Corner Chhatris & Dharamshala Arcades:** Ascending jagati steps (`heritage.temple.jagati.steps.a`) lead through a grand pink-stone entrance torana (`heritage.temple.torana.grand.a`), paired with a northern parikrama torana, four corner chhatris (`heritage.chhatri.dome4.b`, `heritage.chhatri.jali.a`, `heritage.chhatri.rooftop.small.a`, anchored to `b229`), and eastern cusped-arch dharamshala and priest arcades (`heritage.arch.cusped.wide.a` on `b233`, `heritage.haveli.court.arcade.a` on `b234`).
- **Walkable Courtyard & Sanctum Interior:** Five patterned marble and Kota-inlay floor slabs (`interior_arch.floor.marble_chequered_diag_3m.a`, `marble_chequered_bw_3m.a`, `kota_border_inlay_3m.a`, `marble_green_veined_1m.a`) support a teak hanging temple bell frame (`heritage.temple.bell.frame.a`), twin suspended brass/bronze bell chains (`heritage.temple.bell.chain.a`), ceremonial Ganesh and Lakshmi-Ganesh brass murtis, stepped saffron offering altar (`decor.devotional.golu_steps_3`), brass aarti thali, coconut kalash, agarbatti stand, loban dhoop burner, kumkum dabbi, brass torchiere and Rajasthani pillar floor lamps, bhajan seating dhurrie with Bagru bolsters, and marigold rangoli with standing brass diya lamps.
- **Forecourt Ritual Landmarks & Sacred Water Kund:** Towering carved Deep Stambh oil-lamp pillars (`heritage.temple.deep.stambh.a/b`), a saffron Dhwaja Stambha flagstaff (`heritage.temple.dhwaja.stambha.a`), marigold torans, and glowing kandil clusters frame the entrance. Along the northeastern courtyard, a sacred water kund combines an arched kund entry (`heritage.water.kund.entry.a`), carved Gomukh spout (`heritage.water.kund.spout.gomukh.a`), stepped red-sandstone wall, lotus water fountain (`heritage.water.fountain.lotus.a`), and ghat aarti lamp pole.
- **Sacred Trees, Tulsi Planters & Prasad Approach:** Mature Peepal and Neem trees shade the parikrama alongside four carved sandstone, octagonal, chuna-brick, and terracotta Tulsi Vrindavan planters (`vegetation.tulsi.*`) and marigold flowerbeds. Outside the west gate, flower-garland and coconut carts, a brass prasad/puja samagri display table, stacked agarbatti cartons, embroidered Rajasthani vendor umbrellas, sandstone chhatri lamps, and cast-iron devotee benches animate the approach.

---

### 2. Six Walkable Neighborhood Shop Interiors (Surajpol North)

Six wide bazaar footprints across Surajpol North East Colony and Galta Gate Link Road open directly onto the street as walkable ground-floor interiors (`5–8` placements each):

1. **Surajpol Anaj & Dal Mandi Showroom (`b528`, Surajpol Bazaar North Approach — `8` placements):** Brown Kota floor, pink plaster backing, billing counter, wheat/dal jute bori stacks, Godrej ledger almirah, carved merchant stool, and Ganesh altar.
2. **Chokdi Ramchandra Ji East Mishthan Bhandar (`b598`, Chokdi Ramchandra Ji East Lane — `5` placements):** Chequered marble floor, haveli arcade wall, curved mithai glass counter, jalebi gas bhatti, stacked brass dekchis, and bakery signboard.
3. **Surajpol North Sanganeri Textile & Bedsheet Emporium (`b375`, Surajpol North Colony Marg — `6` placements):** Green polished Kota floor, haveli facade wall, woven gaddi dhurrie, carved Rajasthani diwan, block-print bolsters, and cloth-bolt stacks.
4. **Surajpol Bazaar Brass & Puja Bartan House (`b143`, Surajpol Bazaar North Approach — `5` placements):** IPS concrete floor, ochre plaster wall, brassware display table, pressure-cooker stacks, 3-door steel almirah, and folding steel stool.
5. **Galta Gate Link Chai, Paan & Namkeen Corner (`b217`, Galta Gate Link Road — `6` placements):** Worn IPS concrete floor, Lakhori brick rear wall, paan glass box, namkeen counter, tall kulhad-chai gas bhatti, brass dabara tumblers, painted tea table, and chai rate board.
6. **Ganesh Colony Pustak, Chashma & e-Mitra Kendra (`b438`, Surajpol North Colony Marg — `6` placements):** Matte green Kota floor, chuna-aged wall, optician glass case, book stall rack, tiered shelf, billing desk, garlanded frame, and e-Mitra board.

---

### 3. Multi-Story Urban Fabric, Road Stitching & Street Life

- **Vertical Composition (`644 / 644` plots):** Ground-floor envelopes (`763` `theme` + `256` `heritage` placements) span Jaipur pink plaster, chuna limewash, ochre/geru plaster, Lakhori/red brick, dressed sandstone, and 1970s commercial concrete, stacked with `540` 2nd-floor jharokhas/balconies/upper walls (`358` `stairs_balconies`), `450` 3rd-floor roofs, parapets, mumtys, and rooftop chhatris, and `390` 4th-layer rooftop life props (`663` `rooftop` total: Sintex/RCC tanks, solar arrays, DTH/Yagi antennas, desert coolers/ACs, clotheslines, charpais, and kite charkhis).
- **Facade Details (`440` attachments):** Street-normal-offset carved doors and collapsible shutters (`46` `doors`), arched/jaali/AC windows (`101` `windows`), chajjas, shop/biz signs and wall art (`79` `signage`), awnings (`64` `soft_cloth` total), downpipes/gali utility bundles (`46` `micro_details`), and wall-mounted power conduits.
- **Road Surfacing & Border Continuity (`626` `roads.*` across `152` polylines):** Two-lane dashed blacktop along wider collectors transitioning to 5 m service asphalt, 4 m walled-city pink-kerb lanes, Kota footpaths, and stone kerbs. North (`z = 800`), east (`x = 2800` toward Galtaji/Agra Road), west (`x = 2400` meeting `c15_12`), and south (`z = 1200` meeting `c16_13`) seams stitch cleanly with zero cross-chunk overlaps.
- **Living Streetscape:** `77 / 86` procedural streetlamps replaced (`173` total `lights`), `88` `power_infra` poles/transformers/conduits, `104` `vegetation` trees/planters/tulsi/flowerbeds, `78` `vehicles`, `73` `street` benches/waste drums/shelters/traffic cabinets, and `42` `market` vendor carts and stalls.


## Chunk c16_13

## Surajpol Bazaar Road, Galta Road Eastern Gate Corridor & Surajpol Anaj Mandi (Zone Z22)

**Spatial Bounds:** `X ∈ [2400.0, 2800.0] m`, `Z ∈ [1200.0, 1600.0] m` (elevation stepping eastward from `56.62 m` to `69.24 m`)  
- **G4 Road Network Coverage:** `633 / 633` ten-metre polyline samples across all `95` streets (`100.00%`, zero G4 gaps)
- **G6 Handmade Integrity:** `0` G6a, `0` G6b, and `0` G6c warnings

---

### 1. Surajpol Gate Threshold, Metro Pink Line & Wholesale Mandi Hub

Spanning the eastern gateway of Zone Z22 where the Walled City opens onto **Galta Road** toward Galtaji and Agra Road, `c16_13` blends historic pink bazaar arcades with Jaipur's bustling wholesale **Surajpol Anaj Mandi** and post-1970s high-rise East Surajpol colonies. Ten divided `14.0 m` arterial segments carry **Sujrapol Bazaar Road** and **Galta Road** WNW-to-ESE from `(2400.0, 1433.7)` to `(2800.0, 1374.4)`, joined at `(2487.8, 1420.2)` by the `8.5 m` north-south collector linking northward to `c16_12` and paralleled by the **Jaipur Metro Pink Line** corridor (`rd77`).

A `12`-piece eastern gateway and transit hub marks the Surajpol threshold:
- **Jaipur Metro & JCTSL Interchange:** Three `pink_line` Metro wayfinding totems (`signage.reg.metro.info.a`) line Sujrapol Bazaar Road and Galta Road alongside dual JCTSL bus shelters (`street.shelter.busstop.a/.b`), heritage chhatri threshold lamps (`lights.post.heritage.chhatri.a`), a flowering gulmohar shade tree, and a Jaipur Traffic Police collector-merge barricade.
- **Surajpol Mandi Freight Activity:** A crate-loaded Tata Ace mini-tempo (`vehicles.ace.load.crates.a`), a `7 m` wholesale grain goods truck (`vehicles.truck.goods.7m.a`), and an early-morning loader's kulhad chai tapri anchor the freight edge outside Surajpol Anaj Mandi.

---

### 2. High-Rise East Surajpol Colonies & Four-Layer Vertical Architecture

Reflecting the dense vertical expansion outside Surajpol Gate, `c16_13`'s `632` procedural plots skew dramatically taller than inner walled-city chunks: `263` three-storey, `71` four-storey, `22` five-storey, `46` six-storey, `81` seven-storey, and `149` eight-storey structures (`276` blocks of 6–8 storeys). Zero `walls_gates.wall.*` shortcuts were used (`819` `theme` + `199` `heritage` placements):

- **Ground-Floor Envelopes (`623` primary bays + `9` walkable shop interiors):** Precast and smooth-plastered 1970s–80s commercial concrete blocks (`theme.wall.concrete.*`, `lime_white`, `mint_civil`, `mustard`) dominate the East Surajpol colony blocks and Galta Road wholesale bays, alternating against Jaipur pink terracotta arcades (`theme.wall.plaster.jaipur_pink_*`, `geru_*`, `ochre_*`), Lakhori/cement-block colony masonry, and carved Rajput sandstone arches and haveli panels (`heritage.haveli.*`, `heritage.arch.*`).
- **Second-Story Projections (`530` stacked bays at `ground_top_y + 0.005 m`):** Prioritizing the `276` six- to eight-storey plots, upper floors project outward with cantilevered iron/glass/lived-in balconies (`stairs_balconies.balconies.*`, `301` total `stairs_balconies` placements), sandstone bazaar and haveli jharokhas (`stairs_balconies.jharokhas.*`, `windows.jharokha.*`), and contrasting upper concrete/plaster stories.
- **Fourth-Layer Rooftop Life (`370` terrace props; `593` total `rooftop` placements):** Dense colony terraces host Sintex 500 L–5,000 L overhead water tanks (`rooftop.tank.sintex.*`), rooftop solar PV arrays (`rooftop.solar.array.*`), DTH/C-band/Yagi antennas (`rooftop.antenna.*`), split-AC condensers and desert coolers (`rooftop.appliance.*`), and domestic terrace life—clotheslines, charpais, spice chatais, and pickle jars (`rooftop.life.*`).
- **Street-Facing Facade Attachments (`615` cleanly offset fixtures):** Placed along each building's street normal with >10 cm clearance: `88` shop/biz signs and `32` hoardings/wall-art (`127` total `signage`), `85` shop pendants/wall lanterns/festive torans (`152` total `lights`), `80` arched/jaali/AC windows (`182` total `windows`), `70` collapsible shutters, godown doors, and carved doors (`73` total `doors`), `60` striped shop awnings (`90` total `soft_cloth`), `68` monsoon downpipes/meters/wear bundles (`micro_details`), `62` wall-mounted JVVNL power risers and fiber boxes (`118` total `power_infra`), `48` sandstone/RCC chajjas, and `22` carved entrance gates/pillars (`walls_gates.gate.*`/`pillar.*`, zero `walls_gates.wall.*`).

---


Nine wide plots along **Sujrapol Bazaar Road** and **Galta Road** open directly onto the street atop `interior_arch.floor.*` Kota and IPS slabs (`58` total interior placements across `interior_arch: 9`, `furniture: 8`, `glass: 4`, `decor: 4`, `kitchen_bath: 2`, plus dedicated `market`, `soft_cloth`, `signage`, and `lights` fixtures):

1. **Surajpol Anaj Mandi Grain & Pulses Arhat (`b96`, Sujrapol Bazaar Road @ `2504.4, 1399.6` — `3` items):** Worn IPS concrete mandi slab backed by weathered precast concrete, fitted with stacked burlap grain/dal bori piles and merchant ledger fixtures.
2. **Galta Road Auto-Parts, Tyres & Hardware Emporium (`b197`, Galta Road @ `2538.0, 1425.7` — `8` items):** IPS concrete workshop floor with heavy stainless-steel parts counter (`market.shop.counter.steel.a`), tiered fasteners display shelf, 3-door steel spare-parts almirah, folding mechanic stool, Ajanta wall clock, hardware flex signboard, and cool LED strip.
3. **Surajpol Gate Halwai, Sweets & Peda Corner (`b59`, Sujrapol Bazaar Road West @ `2431.2, 1411.2` — `7` items):** Polished green Kota floor with Jaipur pink backdrop, curved mawa-kachori and ghewar glass showcase (`glass.showcase.bakery.curved.a`), low gas bhatti, marble tasting table, painted Jaipur cafe chair, cold-drink crates, and striped bazaar awning.
4. **Galta Road Highway Dhaba & Kulhad Chai Stall (`b200`, Galta Road @ `2529.5, 1427.7` — `5` items):** Worn IPS concrete slab with aged chuna rear wall, countertop samosa case, tall kulhad-chai gas bhatti, copper-bottom handi, dhaba teakwood plank bench, and weathered cloth awning.
5. **East Surajpol Textile, Suiting & Saree House (`b61`, Sujrapol Bazaar Road West @ `2426.7, 1443.7` — `8` items):** Border-inlay Kota slab backed by a haveli courtyard arcade, outfitted with twin Bandhani/suiting garment racks, vertical cotton bolt stacks, wooden cutting counter, Jaipur pink gaddi dhurrie, and heritage arch fascia.
6. **Surajpol Masala, Mirchi & Dry-Fruit Bhandar (`b223`, Galta Road @ `2613.7, 1417.6` — `6` items):** Matte green Kota slab with carved pink sandstone backing, tiered Mathania red-chilli spice rack (`market.display.spice.tier.a`), gunny spice sacks, dry-fruit tasting tray, billing desk, and brass aarti thali.
7. **Galta Gate Brassware, Kalash & Bartan Store (`b520`, Galta Road East @ `2688.2, 1407.3` — `7` items):** Polished green Kota floor backed by a multifoil heritage arch, showcasing a brass lota/kalash table (`market.display.brass.table.a`), long wooden bartan counter, 5L pressure cookers, cane verandah chair, copper pilgrimage kalash, and linear display light bar.
8. **Surajpol Wholesale Footwear & Mojari Depot (`b199`, Sujrapol Bazaar Road @ `2532.9, 1396.5` — `5` items):** Brown Kota stone floor with precast commercial backing, Mojari shoe display rack (`market.display.shoe.rack.a`), glass billing counter, Godrej steel stock cabinet, shopkeeper stool, and heritage focus lamp.
9. **Galta Road Carpet, Dhurrie & Kirana Godown (`b512`, Galta Road East @ `2668.8, 1410.2` — `9` items):** Brown Kota slab backed by intact Lakhori brick, fitted with a vertical woven rug roll rack (`market.display.carpet.roll.rack.a`), wooden godown counter, indigo ikat dhurrie, agarbatti carton stacks for Galtaji pilgrims, garlanded shrine frame, and lantern wall bracket.

---

### 4. Eastern Border Stitching & Surajpol Mandi Living Streetscape

- **Four-Way Road Stitching (`494` `roads.*` placements across `95` polylines):** Divided `roads.seg.4l_14m_*` carriageways extend flush across `X = 2400` (meeting `c15_13`) and `X = 2800` (heading toward Galtaji South and Agra Road), while `2l_7m` collector segments link seamlessly across `Z = 1200` into `c16_12` and `service_5m`/`walled_4m` lanes stitch south into `c16_14`, bordered by `38` Kota/paver/red-oxide pedestrian footpath aprons. All non-road placements stay inset at least `0.55 m` from chunk borders.
- **Surajpol Mandi Freight Mobility & Street Life:** `124` total vehicles led by `38` Surajpol Mandi Tata Ace goods tempos, cargo pickups, e-rickshaws, and grain carts (`vehicles.ace.*`, `vehicles.pickup.large.*`, `vehicles.auto.cargo.*`, `vehicles.bullock.cart.sacks.a`), `3` wholesale `7 m` goods/flatbed trucks, `1` JCTSL/RSRTC city bus, `23` CNG autos, `37` scooters/motorcycles/delivery bicycles, and `22` Ambassadors/hatchbacks/vans; complemented by `62` replaced streetlights, `56` street-level JVVNL poles/bundles/transformers, `115` street-furniture units, `138` trees/tree-guards/planters, and `46` street-vendor carts shaded by `28` colorful bazaar umbrellas.


## Chunk c16_14

# `c16_14` — Gulzar Masjid Hero Precinct & Ghat Darwaja East (Zone Z22)

**Extent:** `x ∈ [2400.0, 2800.0] m`, `z ∈ [1600.0, 2000.0] m` (southeastern corner of Zone Z22, east of Ghat Darwaja)  
**Placement Count:** **4,786** (**345** distinct catalog recipes spanning **21 / 23** catalog categories)  
**QA Gate Audit (`tools/part2/qa_zones.py`):** **0 errors, 0 warnings** (`G0`–`G6` completely clear, including cross-chunk border checks against `c15_14`, `c16_13`, and `c15_13`)

---

## 1. Hero Landmark: Gulzar Masjid Complex (`73` Pieces at `x=2530.7, z=1870.8`)

Set immediately northwest of Gulzar Masjid Chowk — where Gulzar Masjid Main Bazaar Lane (`rd70`) meets Gulzar Masjid East Spine (`rd71`), `rd68`, and `rd69` at `(2544.0, 1880.1)` — the **Gulzar Masjid Hero Precinct** replaces the cramped procedural mass around `b368` with a full, pedestrian-walkable 73-piece sacred architectural ensemble oriented along the true West Qibla axis:

- **Monumental East Entrance & Forecourt (`x ≈ 2537.8`):** A 6.38 m Jaipur-pink pointed pishtaq portal (`heritage.mosque.pishtaq.portal.a`) welcomes worshippers off `rd71`, crowned at `y = 77.18 m` by twin corner guldasta pinnacles (`heritage.mosque.guldasta.a`) and flanked by a buff-sandstone four-pillared corner chhatri (`heritage.chhatri.dome4.b` at `2537.9, 1862.0`).
- **Walkable Chequered Marble Sahn & Makrana Prayer Hall (`12` Slabs):** Twelve `3×3 m` stone slabs (`interior_arch.floor.marble_chequered_bw_3m.a`, `marble_chequered_diag_3m.a`, and `marble_makrana_inlay_3m.a`) form a seamless walkable court and prayer hall floor, with a clean `0.90 m` architectural threshold separating the Liwan arcade from the open courtyard so zero AABB floor-clipping occurs.
- **Triple-Arched Liwan & Stacked Three-Dome Skyline (`x = 2527.6`):**
  - Central triple-arched Makrana arcade (`heritage.mosque.arch.triple.a`) topped via `sits_on` (`y = 76.29 m`) by a bulbous onion dome (`heritage.mosque.dome.onion.a`) and gilded crescent finial (`heritage.mosque.finial.crescent.a` at `y = 80.36 m`), flanked by parapet guldastas.
  - Symmetrical north and south pointed sanctuary arches (`heritage.mosque.arch.pointed.a` at `z = 1863.7` and `1873.3`) crowned with a ribbed dome (`heritage.mosque.dome.ribbed.a`) and minor dome (`heritage.mosque.dome.small.a`), each topped with its own crescent finial.
  - Deep inside the Makrana prayer hall, a carved west Qibla Mihrab niche (`heritage.mosque.mihrab.niche.a` at `2523.7, 1868.5`) is framed by arched jaali walls, four octagonal Makrana marble arcade columns (`interior_arch.column.octagonal_marble_3m.a`), and six woven prayer dhurries (`soft_cloth.dhurrie.medallion_living.a`, `jaipur_pink.a`, `border_classic.a`, `indigo_ikat.a`, `diamond_medium.a`).
- **Twin 10.2 m Minarets, Ablution Waterworks & Jaali Perimeter:** Two full-height Jaipur-pink corner minarets (`heritage.mosque.minaret.full.a` at `2523.1, 1862.5` and `2523.1, 1874.5`) rise above the Ghat Darwaja mohallas. Six carved sandstone and Karauli-glass jaali screens (`heritage.mosque.jali.*`, `windows.jaali.*`, `windows.arch.mughal_pointed_jaali.a`) enclose the north and south Sahn edges around a central Makrana lotus ablution fountain (`heritage.water.fountain.lotus.a` at `2532.6, 1868.5`) and a dedicated north forecourt wudu hauz basin (`heritage.mosque.hauz.tank.a` at `2532.5, 1860.9`).
- **Evening Illumination, Shade Canopy & Mosque-Gate Bazaar:** Ten brass torchieres, Rajasthani pillar lamps, lotus lamps, diya stands/rows, and spiral courtyard fairy lights (`decor.lamp.*`, `lights.festive.*`) illuminate the marble court; young Neem and Gulmohar trees (`vegetation.tree.neem.young`, `neem.sapling`, `gulmohar.young`) and potted palms soften the perimeter; and twelve surrounding stalls (`market.display.cosmetic.table.a`, `brass.table.a`, `book.stall.a`, `carpet.roll.rack.a`, `market.goods.agarbatti.*`, `dryfruit.*`, `cloth.bolt.*`, `market.cart.chai.tapri.a`, `bangle.a`, and decorative bazaar umbrellas) animate the attar, cap, book, bangle, and chai trade outside the pishtaq.

---

## 2. Densest Mohalla Fabric in Z22 (`1,315 / 1,315` Footprints Rebuilt)

`c16_14` carries the highest building count in Zone Z22 (**1,315** procedural footprints). Every single footprint is authored with zero `walls_gates.wall.*` fallbacks (`0` occurrences):

- **Ground-Floor Facade Materiality (`1,315` plots):** Within `60 m` of Gulzar Masjid, facades lean into Jaipur pink lime plaster, carved pink sandstone, and cusped/multifoil heritage arches; moving outward across Ghat Darwaja East and the Surajpol-Ghat residential pockets, buildings alternate aged chuna lime, ochre/mustard/geru plaster, lakhori brick (`intact`/`eroded`/`patched`), and weathered commercial concrete (`theme.wall.*`, `heritage.haveli.*`, `heritage.arch.*`, `interior_arch.wall.*`).
- **Three-Tier Vertical Stacking & Terraces:** Above the ground elevations rise **978** stacked first-floor jharokhas, carved balconies, and upper walls (`stairs_balconies.jharokhas.*`, `balconies.*`, `windows.jharokha.*`, `heritage.haveli.court.balcony.a`), **783** second-floor roofs, brick/jali parapets, staircase mumties, and rooftop chhatris (`theme.roof.*`, `rooftop.parapet.*`, `rooftop.structure.mumty.*`, `heritage.chhatri.rooftop.*`), and **523** rooftop domestic/utility placements (Sintex water tanks, solar panels, DTH/C-band dishes, clotheslines, drying charpais, spice mats, pickle jars, and outdoor AC units).
- **Cleanly Offset Street-Front Attachments (`287` pieces):** Haveli carved doors, collapsible shopfronts, bazaar awnings, electrical meter banks, downpipes, wall cable risers, cantilevered chajjas, merchant signboards, shop awning lights, and window ACs sit offset along street normals without AABB collisions.

---


Beyond the walkable Gulzar Masjid precinct itself, eight mohalla shopfronts open directly onto Ghat Darwaja East's lanes with inlaid Kota/IPS floors, interior trade furnishings, open portals/awnings, and stacked upper residential stories:

- **Gulzar Masjid Bazaar Attar & Ittar Perfumery (`b325` @ `2482.1, 70.04, 1884.1`):** Kota border inlay floor, glass attar showcase, arched antique mirror, brass lotus lamp, perfumer's stool, and cusped arch entry.
- **Gulzar Masjid East Zardozi & Embroidered Cap Atelier (`b445` @ `2569.2, 70.46, 1885.4`):** Polished green Kota floor, carved Rajasthani embroidery gaddi with bolsters, pink dhurrie, and glass-front thread almirah.
- **Ghat Darwaja Central Brassware & Copper Utensil Showroom (`b679` @ `2574.3, 69.27, 1690.2`):** Brown Kota floor, collapsible shopfront shutter, hammered brassware table, stacked vessels, and lamp pedestal.
- **Ghat Darwaja West Sanganeri Razai & Textile Gaddi (`b64` @ `2447.9, 68.25, 1702.4`):** IPS concrete floor, striped 3 m awning, low Jaipur quilt-folding diwan, Bagru indigo ikat dhurrie, and stacked cloth bolts.
- **Ghat Darwaja South Halwai & Mawa Kachori Shop (`b295` @ `2491.2, 68.83, 1963.2`):** Kota inlay floor, curved glass mithai showcase, marble chakla-belan counter, and customer lassi stools.
- **Ghat Darwaja East Lac Bangle & Meenakari Counter (`b1034` @ `2696.1, 68.45, 1810.3`):** Matte green Kota floor, ogee bangladar arch, bangle glass counter, cane seating diwan, oval mirror, and LED strip.
- **Ghat Darwaja Southeast Kulhad Chai & Bun-Maska Tapri (`b1260` @ `2730.3, 72.27, 1963.3`):** Worn IPS concrete floor, lakhori brick wall, weathered bazaar awning, 7.5 L chai boiler, kettle, and low patla stool.
- **Surajpol-Ghat Northeast Carpet & Handloom Dhurrie Gaddi (`b956` @ `2668.5, 67.25, 1696.6`):** Brown Kota floor, cushioned carpet-broker gaddi, bordered dhurrie, vertical carpet-roll rack, and Godrej ledger almirah.

---

## 4. Road Stitching (G4 = 100%) & Living Streetscape

- **Carriageway & Perimeter Continuity:** All **86** `rd` polylines (`557 / 557` G4 sample points = **100.0%**) are surfaced with **389** walled-city 4 m asphalt modules, Kota footpaths, and kerbs. Every one of the **28** border-touching road endpoints along the east, south, north, and west edges is stitched within **`<= 1.98 m`** of the chunk perimeter with zero cross-chunk overlap.
- **Street Life & Utilities:** **69** cobra/smart/flood streetlights (`sl`), **48** curbside PCC/11kV power poles and compact CSS transformers (+20 wall risers = `68`), **95** parked scooters/CNG autos/cycle-rickshaws/Tata Ace vans, **48** mobile handcarts, **24** colorful umbrellas, **62** neem/gulmohar/amaltas trees, treeguards, and potted plants, **38** municipal benches/police barriers/cabinets, and **24** festive lights.

---

## 5. Verification Ledger (`c16_14`)

| Gate / Metric | Requirement | Verified Result |
|---|---|---|
| Gulzar Masjid Hero Complex | `65+` pieces at `(2530.7, 1870.8)` | **73 pieces** (walkable court + 3-dome skyline + minarets + bazaar) |
| Building Coverage (`G2`) | `>= 99.8%` | **100.0% (`1,315 / 1,315`)** |
| Unique Catalog Refs | `>= 300` | **345** across **21 / 23** categories |
| Walkable Shop Interiors | `>= 7` | **8** (+ walkable Gulzar Masjid precinct) |
| `walls_gates.wall.*` | `0` | **0** |
| `qa_zones.py` Errors / Warnings | `0` / `0` | **0 errors, 0 warnings** |
