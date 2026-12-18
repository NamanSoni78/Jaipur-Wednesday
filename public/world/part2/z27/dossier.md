# Dossier — Zone Z27: Ganga Jamuna & C-Scheme South

**Zone ID:** `z27` (`rect: [5, 14, 9, 16]`, 15 chunks: `c5_14`–`c9_16`)
**Coverage Base:** 6,207 procedural footprints, 1,254 real OSM/Overture road polylines, 5 named Jaipur landmarks.

## RESEARCH & GROUNDING

Before authoring a single placement, we audited every chunk's real `rd` street names and researched the five named landmarks and three urban registers spanning Zone Z27 (detailed in `public/world/part2/z27/notes.md`):

1. **Bani Park / Civil Lines / Khasa Kothi West Avenues (`c5_14`–`c6_16`):** Meera Marg, Shiv Marg, Kanti Chandra Road, Todarmal Marg, Hathi Babu Marg, Madho Singh Road, Officers' Lane, Sawai Jai Singh Circle, Mirza Ismael Road, and Khasa Kothi Flyover — shaded colonial-to-postcolonial bungalow compounds in Civil Lines cream (`#dfd3bc`), mint sage (`#b5c2b2`), chuna lime white, and buff sandstone under mature neem, arjuna, amaltas, and gulmohar avenues. Anchored by **Meera Hospital ("Kartavya")** (`c6_14`, est. 1978 / 1990).
2. **Institutional & 1970s–90s Commercial Spine (`c7_14`–`c8_16`):** Pareek College Road, Powerhouse Road, Jhotbara Road, Station Road, Banasthali Marg, Sansar Chandra Road, and Gopinath Marg — post-independence RCC and lime-plastered office towers, student bookshops, railway-commuter hotels, CA/advocate chambers, and optical showrooms. Anchored by **SSG Pareek PG College** (`c7_14`, est. 1965) and **St. Andrew's Church** (`c8_14`, est. 1872 by Scottish Presbyterian missionaries under Col. Sir Swinton Jacob, with Maharaja Sawai Madho Singh's 1922 Scottish clock tower).
3. **Chandpole / Ganga Jamuna / Topkhana Desh Old-Quarter Galis (`c9_14`–`c9_16`):** Chandpol Bazaar, Hanuman Ji Ka Rasta, Uniyaron Ka Rasta, Bagruwalon Ka Rasta, Kalyanji Ka rasta, Ninder Rao Ji Ka Rasta, and Topkhane Ka rasta — compressed two-storey residential-cum-workshop houses (cycle-repair, dupatta/saree shops, bag dealers, tailors, kirana, chai stalls) expressing the full Jaipur Aging Ladder (`pink_fresh` beside `pink_peeling`, exposed `brick_red`, `mixed_patch`). Anchored by **Chandpole Hanumanji** (`c9_14`, ancient 25-foot shikhara temple adjoining Chandpole Gate) and **Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy** (`c9_16`).

## EDGE DECISIONS & BORDER STITCHING (SPEC §8)

- **North border (`z = 1600`, meeting `z18`, `z19`, `z20`):** Meera Marg, Powerhouse Road, Jhotbara Road, Station Road, Chandpol Bazaar, and Hanuman Ji Ka Rasta road modules follow exact OSM centerlines to within 2 m of `z = 1600`.
- **West border (`x = -2000`, meeting `z26`):** Meera Marg, Hathi Babu Marg, Shiv Marg, and Sawai Jai Singh Circle / MI Road polylines stitch cleanly to within 2 m of `x = -2000`.
- **East border (`x = 0`, meeting `z20`, `z23`):** Chandpol Bazaar, Kalyanji Ka rasta, Ninder Rao Ji Ka Rasta, Topkhane Ka rasta, and Gopinath Marg extend to within 2 m of `x = 0`.
- **South border (`z = 2800`, meeting `z28`, `z29`):** Mirza Ismael Road, Kanti Chandra Road, Station Road, Banasthali Marg, Sansar Chandra Road, and Gopinath Marg extend to within 2 m of `z = 2800`.
- **Internal column seams (`x = -1600, -1200, -800, -400`):** Non-road structures and street props maintain clearance across column boundaries so cross-chunk AABBs never collide while streetscapes read continuously.

---


## c5_14 — Bani Park North-West Bungalow Avenues (Meera Marg, Hathi Babu Marg & Todarmal Marg)

Spanning `x = -2000..-1600 m` and `z = 1600..2000 m`, this northern Bani Park tile contains `1,747` hand-placed catalog objects, covering all `283` procedural footprints (`100.0%`) and all `474` road centerline samples (`100.0%`).

### Urban Fabric & Street Character
The northernmost tile of column 5 anchors Bani Park's classic postcolonial bungalow grid. Wide, leaf-dappled residential avenues—led by **Meera Marg**, **Hathi Babu Marg**, **Todarmal Marg**, **Saraswati Marg**, and the northern bend of **Madho Singh Road**—divide generous deep-set plots where 1950s–1980s kothis sit behind masonry compound walls and wrought-iron gates. Along the northern edge (`z ≈ 1600–1612`), the **Jaipur Metro Orange Line (u/c)** alignment and the short approach to **Shastri Nagar Road** introduce a subtle infrastructural seam where newer plastered RCC wings replace older lime-washed brick residences.

### Architectural Composition & Material Hierarchy
All `283` procedural footprints (`166` two-storey and `117` three-storey structures) were reconstructed as `683` stacked multi-storey wall elevations topped by `283` roofline details. Following the Theme Bible's Civil Lines & C-Scheme palette, residential plots alternate between cream and mint-lime stucco (`walls_gates.wall.lime_white.*` in `warm_ivory`, `chuna_white`, `mint_lime`, and `pale_ochre`), Aravalli/Jodhpur buff and Dholpur pink sandstone ashlar (`walls_gates.wall.sandstone_ashlar.*`), and weathered lime-washed brick (`walls_gates.wall.brick_painted.*`), shifting toward painted RCC (`walls_gates.wall.precast_rcc.*`) near the Metro Orange Line verge. Upper storeys step in module height (`h250` → `h220` → `h180`) and finish with sandstone slab copings, brick-on-edge parapets, terracotta budaperk ridges, black/white/blue Sintex water tanks, split-AC condensers, and heritage scroll railings.

### Roadway Geometry & Neighbor Stitching
`457` road placements trace all `62` real OSM polylines at `100.0%` coverage. **Meera Marg** (`cl=2/4`), **Hathi Babu Marg**, **Todarmal Marg**, and **Madho Singh Road** carry sun-bleached and dusty 2-lane carriageways (`roads.seg.2l_7m_*`), **Saraswati Marg** uses shaded 5 m service paving (`roads.seg.service_5m_*`), and interior residential spurs step down to 1-lane modules (`roads.seg.1l_*`). Roadways extend to within `2 m` of the northern boundary (`z=1600` into `z18` Science Park), western boundary (`x=-2000` into `z26`), and southern boundary (`z=2000` into `c5_15`), while non-road objects maintain a `1.6 m` buffer west of `x=-1600` to keep the seam with column 6 collision-free.

### Canopy, Lighting & Everyday Street Life
`205` trees planted from real `tr` coordinates establish a continuous neem, arjuna, amaltas, and compact gulmohar canopy (`dusty_olive`, `golden_shower`, `peak_flame`), paired with `46` municipal streetlamps (`lights.post.heritage.globe.single/twin.a` and warm 3000K `cobra.led3k.short.a`) at real `sl` spots. Verge life includes `18` parked Ambassadors, modern hatchbacks, Innovas, Activas, and retro Vespas; `9` bungalow compound gates; `13` heritage street-name poles, RWA noticeboards, and doctor/advocate plates; `9` cast-iron and Dholpur-stone garden benches plus India Post boxes; `9` JVVNL feeder pillars and PCC poles; `3` neighbourhood chai/fruit carts; and `12` ground-floor portico and corner-office interiors (veranda cane chairs, walnut desks, clinic waiting benches) visible along Meera Marg, Hathi Babu Marg, and Todarmal Marg.

---

## c5_15 — Collectorate Fringe, Officers' Lane & Shiv Marg Institutional Corridor

Located between `z = 2000` and `z = 2400` along the western edge (`x = -2000..-1600`), the middle tile holds `1,526` placements achieving full `201/201` building replacement and `589/589` road sample coverage.

### Civic Rhythm & Neighbourhood Identity
Moving south from Bani Park's residential core, `c5_15` transitions into the quieter administrative and professional enclave framing the Collectorate approach. **Shiv Marg** (10 segments), **Meera Marg** (5 segments), **Madho Singh Road** (5 segments), **Officers' Lane** (5 segments), and **Bihari Marg** organize a calmer institutional cadence of wide-veranda bungalows, government quarters, chartered-accountant offices, and medical chambers. At the south-west corner (`z ≈ 2389–2400`), the northern arc of **Sawai Jai Singh Circle** announces the oncoming arterial hub.

### Building Massing & Palette Decisions
Every one of the `201` footprints (`151` two-storey and `50` three-storey buildings) is rebuilt via `452` stacked wall elevations and `201` rooftop crowns. Along **Shiv Marg**, **Officers' Lane**, and **Madho Singh Road**, chuna-white and mint-sage institutional plaster (`lime_white`) pairs with Karauli-red and Jodhpur-buff sandstone plinths (`sandstone_ashlar`) and understated 1970s–80s RCC office wings (`precast_rcc` in `chuna_painted` and `raw_concrete`). Back-plot kothis soften into warm ivory stucco and weathered brick-painted facades. Rooflines carry sandstone copings, concrete jaali parapets, 1000–2000 L Sintex drums, DTH dishes, and floor-mounted 2-ton AC condensers calibrated to Jaipur's high-UV upper-facade dust ladder.

### Street Network & Cross-Chunk Continuity
A denser network of `89` polylines is paved by `572` road segments (`100.0%` of `589` G4 samples). The northern approach to **Sawai Jai Singh Circle** (`cl=2`) introduces 4-lane divided median modules (`roads.seg.4l_14m_*`) that stitch directly south into `c5_16` at `z=2400`. **Shiv Marg**, **Meera Marg**, and **Madho Singh Road** carry 2-lane worn asphalt (`roads.seg.2l_7m_*`), while **Officers' Lane** and **Bihari Marg** use 5 m residential service paving and narrower internal feeder lanes step down to `1l` and Kota-stone junction infills. Western crossings along Meera Marg and Bihari Marg reach `x=-2000` for `z26` alignment, and all non-road structures hold clear of `x=-1600`.

### Professional Signage, Shade & Street Vignettes
`148` mature neem, spreading old neem, golden amaltas, and arjuna trees from `tr` spots filter the afternoon glare across `55` cobra-head 3000K LED and heritage globe lamps (`sl`). Street-level storytelling emphasizes the district's legal, medical, and administrative life: `18` advocate, CA, doctor, and clinic-timing signboards (`signage.biz.advocate/ca/doctor/clinic.timings.a`) plus municipal noticeboards; `22` parked government-white Ambassadors (`vehicles.car.ambassador.govt.a`), Ertigas, scooters, bicycles, and CNG autos; `14` Kota-stone benches, JMC park seating, GPO postboxes, and traffic cabinets; `10` JVVNL transformers and telecom cable pillars; `12` sliding and double-bar bungalow gates; `8` chai tapris and coconut carts serving visitors; and `14` ground-floor advocate/clerk desks, waiting beams, and steel almirahs arranged inside corner chambers along Shiv Marg, Meera Marg, and Madho Singh Road.

---

## c5_16 — Sawai Jai Singh Circle (Khasa Kothi) & Mirza Ismael Road Arterial Gateway

Covering the southern quadrant (`x ∈ [-2000, -1600]`, `z ∈ [2400, 2800]`), this high-traffic gateway assembles `1,714` assets across `268/268` footprints (`100.0%`) and `647/647` roadway samples (`100.0%`).

### Arterial Roundabout & Heritage-Hotel Transition
The southern anchor of column 5 marks a dramatic shift in urban scale: the quiet lanes of Bani Park open into **Sawai Jai Singh Circle (Khasa Kothi Circle)**, radiating out onto **Mirza Ismael Road (MI Road)**, **Sawai Jai Singh Highway**, **Kanti Chandra Road**, **Kabir Marg**, **Devi Marg**, and the southern stub of **Shiv Marg**. Here Jaipur's broad divided boulevards carry city buses, tourist coaches, and steady auto-rickshaw traffic between the Khasa Kothi heritage hotel precinct and the commercial heart of MI Road.

### Multi-Storey Commercial & Hotel Massing
All `268` procedural footprints—spanning `50` single-storey annexes, `195` two-storey blocks, `18` three-storey commercial fronts, `4` four-storey buildings, and a `6`-storey mid-rise—are realized through `516` stacked wall elevations and `239` rooftop assemblies. Along **Mirza Ismael Road**, **Sawai Jai Singh Circle**, and **Kanti Chandra Road**, taller showroom, office, and hotel wings mix buff and pink sandstone ashlar (`sandstone_ashlar`), painted and raw RCC frames (`precast_rcc`), cream-plastered bays (`lime_white`), and Jaipur terracotta-pink commercial accents (`pink_fresh`). Roofs reflect heavier commercial loads with VRF dual-fan chiller banks, twin AC condenser rows, 2000–3000 L Sintex tanks, concrete jaali parapets, and steel-and-glass terrace railings.

### Boulevard Paving & Four-Way Border Alignment
`621` road modules achieve `100.0%` coverage across `83` polylines (`647/647` samples). **Sawai Jai Singh Circle**, **Mirza Ismael Road**, and **Sawai Jai Singh Highway** run full 14 m 4-lane divided segments with medians and planted dividers (`roads.seg.4l_14m_10m_median/median_planter/tire_worn`), stepping down to 2-lane carriageways on **Kanti Chandra Road** and **Kabir Marg**, 5 m paving on **Devi Marg**, and compact 1-lane/Kota infills across tight slip lanes and compound drives. Southbound MI Road and Kanti Chandra Road align to `z=2800` for `z28` stitching; westbound Sawai Jai Singh Highway, Kabir Marg, and Devi Marg meet `x=-2000` for `z26`; northbound Circle approaches tie into `c5_15`; and all non-road props stay clear of the `x=-1600` col6 seam.

### Transit Hubs, Commercial Signage & Ground-Floor Interiors
`213` flame-red gulmohar, golden amaltas, and whitewashed avenue neem trees (`tr`) frame the roundabout and boulevard verges under `39` tall 6500K cobra LED and twin highway light masts (`sl`). Bustling transit and commercial activity is anchored by `20` parked JCTSL city buses, tourist minibuses, CNG auto-rickshaws, white app-cab Innovas, black-yellow taxis, and delivery scooters; `11` ATM/security cabins (`street.misc.cabin.a/b`), JCTSL bus shelters, auto-stand poles, and smart-city traffic cabinets; `17` blue/red ATM fascias, pharmacy/electronics/mobile flex boards, opticals/medical blade signs, and heritage shop arches; `9` JVVNL feeder pillars and transformers; `6` roadside chai, golgappa chaat, and orange-juice carts; `4` compound gates; and `19` visible ground-floor commercial interiors—marble-and-brass showroom counters, executive leather chairs, walnut office desks, steel sofas, and clinic/hotel reception seating—lining key corners of MI Road and Kanti Chandra Road.



## c6_14 — Bani Park, Meera Marg & Meera Hospital ("Kartavya")

Spanning the northern Bani Park quadrant (`x = -1600..-1200`, `z = 1600..2000`), `c6_14` contains `1,329` verified placements with complete `236/236` (`100.0%`) building replacement and `579/579` (`100.0%`) road centerline coverage.

### Hero Landmark — Meera Hospital (`b57` around `-1253.1, 1778.7`)
Founded in 1978 as Meera Nursing Home and relocated in 1990 into its three-storey "Kartavya" block in Bani Park, Meera Hospital anchors the eastern institutional edge of `c6_14` on footprint `b57` (oriented along the `-43.8°` Bani Park parcel grid, facing northwest toward the Meera Marg / Shiv Marg connector lanes). The composition totals `59` dedicated hero placements (`48` architectural, signage, vehicle, rooftop, and compound elements plus `11` interior furnishings):

- **Multi-Bay Civic Envelope:** Three-storey stacked wing bays alternate `walls_gates.wall.lime_white.h250_w3` (`warm_ivory`, `mint_lime`) and `walls_gates.wall.precast_rcc.h250_w3` / `h220_w3` (`chuna_painted`), topped by `walls_gates.coping.stone_slab.3m` (`buff_sandstone`) along the parapet line. A `6.5 m` central reception portal is deliberately left open between the west OPD and east diagnostic wings so street-level viewers see directly into the illuminated ground-floor lobby.
- **Sandstone Portal, Gate & Emergency Drop-Off:** Carved sandstone entrance piers (`walls_gates.pillar.sandstone_carved.fluted_260` in `jodhpur_buff` and `stepped_cornice_240` in `dholpur_pink`) frame the reception portico, backed by a front compound wall with `lotus_finial_250` piers and a half-open `walls_gates.gate.sliding_rail.half_open_400` (`heritage_green`) welcoming a parked `vehicles.ambulance.108.a` (`official_standard`) at `(-1254.4, 1770.3)`.
- **Medical Signage & Rooftop Utilities:** Five distinct healthcare boards—`signage.biz.doctor.a`, `signage.biz.clinic.timings.a`, `signage.biz.lab.a`, `signage.shop.blade.medical.a`, and an approach `signage.hoarding.hospital.a`—identify the OPD, pathology lab, and pharmacy bays without overlapping facade walls. Overhead, `rooftop.tank.cluster.twin_1000l_frame`, `rooftop.tank.sintex.2000l`, `rooftop.appliance.ac.vrf_twin_bank`, and `rooftop.appliance.ac.row_2unit` sit cleanly atop the third-floor parapet line.
- **Visible Ground-Floor Reception & Clinic Interior:** Inside the open lobby sit a teak reception desk (`market.shop.counter.wood.a`), a teal billing/OPD slip counter (`market.shop.cash.counter.a`), an executive OPD doctor desk (`furniture.table.study_executive_walnut`) flanked by `furniture.chair.office_clinic_shell` seating, two rows of `furniture.chair.office_waiting_beam3` (`hospital_blue` and `grey_steel`), a nursing/records station (`furniture.table.study_govt_clerk`), twin steel medical cabinets (`furniture.almirah.steel.glass_front`, `godrej`), and a pedestal fan (`market.shop.fan.pedestal.a`), all verified collision-free. Mature neem and amaltas trees shade the forecourt.

### Residential Fabric, Roads & Street Life
Beyond the hospital compound, `c6_14` reads as classic postcolonial Bani Park (`District 3` of the Master Theme Bible). All `235` remaining residential and institutional footprints (`134` two-storey, `102` three-storey) are built from Civil Lines cream and mint-sage lime plaster (`lime_white`), painted RCC (`precast_rcc`), Aravalli buff sandstone (`sandstone_ashlar`), and weathered whitewashed brick (`brick_painted`), with `44` rooftop Sintex tanks, split-AC condensers, and GI coolers breaking the skyline.

All `70` road polylines—led by **Meera Marg** (15 segments), **Powerhouse Road**, **Todarmal Marg**, and the **Jaipur Metro Orange Line (u/c)** northern alignment—are laid on exact OSM/Overture centerlines (`445` road modules). North border crossings at `z = 1600` stitch within `2 m` into Zone `z18` (Science Park / Railway North Yards), while west (`x = -1600`) and east (`x = -1200`) non-road placements maintain a strict `>= 1.5 m` clearance from adjacent columns `c5_14` and `c7_14`. Canopy shade (`57` mature neem, amaltas, arjuna, and compact gulmohar trees), `40` cobra LED and heritage globe lamps, and `41` kerbside sedans, Activa scooters, waiting autos, pharmacy boards, and morning chai tapris complete the calm Bani Park atmosphere.

---

## c6_15 — Kanti Chandra Road & Civil Lines Mid-Rise Transition

Occupying the central shaded bungalow belt from `z = 2000` to `2400` (`x = -1600` to `-1200`), `c6_15` brings together `1,367` objects covering every procedural footprint (`294/294`) and road polyline sample (`448/448`) without a single demolition.

### Architectural Character & Building Grouping
Serving as the leafy residential-to-civic hinge between Bani Park (`c6_14`) and the commercial surge of Station Road (`c6_16`), `c6_15` pairs `196` two-storey postcolonial bungalows with `98` three-storey 1980s family flat blocks (`743` building wall/coping placements plus `51` rooftop tanks and coolers). North of **Todarmal Marg** and along **Shiv Marg** and **Brighu Marg**, wider bungalow plots (`b282`, `b290`, `b80`, `b211`) receive Civil Lines cream and mint-sage stucco (`walls_gates.wall.lime_white.h250_w3` / `h220_w3`) paired with Jodhpur buff sandstone ashlar (`sandstone_ashlar`) and Kota-grey slab copings. Moving south along **Kanti Chandra Road**, **Vinay Path**, and **Shankar Marg**, multi-family 1980s apartments introduce painted brick (`brick_painted`), ochre-washed stucco (`pink_fresh: ochre_wash`, `chuna_cream`), and painted precast RCC (`precast_rcc: chuna_painted`, `ochre_painted`) with staggered upper-floor recipes so no corridor falls into mechanical repetition.

### Road Network & Neighbor Border Alignment
All `63` road polylines (`351` road placements) follow the real diagonal and orthogonal street grid: **Kanti Chandra Road** (8 collector segments), **Todarmal Marg** (5), **Shiv Marg** (3), **Vinay Path** (3), **Brighu Marg** (3), and **Shankar Marg** (2), plus residential cross-lanes. Two-lane dashed and tire-worn asphalt (`roads.seg.2l_7m_10m_dashed`, `tire_worn`, `patched`) carries the main collectors, stepping down to `service_5m` and `1l` lanes in interior cul-de-sacs. Border segments stop cleanly within `2 m` of `z = 2000` (meeting `c6_14`), `z = 2400` (meeting `c6_16` on Kanti Chandra Road and Vinay Path), `x = -1600` (`c5_15`), and `x = -1200` (`c7_15`), with every non-road prop kept at least `1.5 m` inside the column X edges.

### Canopy, Lighting & Neighborhood Corners
With `141` procedural tree spots in the source chunk, `c6_15` is the greenest block in Column 6: `123` mature neem (`neem.mature`, `tall_avenue`, `gnarled`), golden-shower amaltas (`amaltas.boulevard`, `mature`, `park`), arjuna, jamun, and gulmohar trees form a continuous semi-arid olive canopy (`dusty_olive` / `monsoon_deep` per Theme Bible Group E). Street illumination blends `43` warm 3000K cobra LED posts (`lights.post.cobra.led3k.a`, `short.a`) on collector roads with cast-iron heritage globe and hexagonal lanterns (`lights.post.heritage.globe.single.a`, `twin.a`, `lantern.hex.a`) on quiet residential lanes. Ground-level life (`56` kerbside props) centers on parked Activa and vintage Chetak scooters, Royal Enfield motorcycles, family hatchbacks, sandstone verge benches, Saras dairy booths, corner kirana and pharmacy signboards (`signage.shop.kirana.a`, `medical.a`, `dairy.a`), vegetable bicycle carts, and tea stalls at the Kanti Chandra Road junctions.

---

## c6_16 — Station Road & Khasa Kothi Flyover Transit Corridor

Across the southern railway-approach rectangle (`x` from `-1600` to `-1200`, `z` from `2400` to `2800`), `c6_16` packs `1,818` placements achieving full `421/421` footprint replacement and `653/653` road sample continuity.

### High-Energy Commercial & Transit Architecture
At the southern edge of Column 6, the calm bungalow avenues give way abruptly to Jaipur's railway-approach commercial spine along **Station Road** and the **Khasa Kothi Flyover** ramp. Density jumps to `421` footprints (`1,025` wall/coping placements, `76` rooftop utilities, and `30` ground-floor shop interior placements), including `18` perimeter compound-wall footprints (`b403`–`b420`, parsed from world-metre polygon rings and rendered as low `1.8 m` masonry walls). Mid-rise 1970s–90s hotels, lodges, travel agencies, pharmacies, and office blocks along Station Road and **Kanti Chandra Road** mix raw and painted RCC (`precast_rcc`), weathered Jaipur-pink and peeling cream plaster (`pink_fresh`, `pink_peeling`, `mixed_patch`), warm ivory stucco (`lime_white`), and Dholpur sandstone accents (`sandstone_ashlar`) to capture the lived-in aging ladder of a busy transit hub.

### Ground-Floor Shop Interiors Along Station Road
Ten commercial frontages directly facing **Station Road** open onto visible ground-floor shop interiors (`30` placements total), each combining teak sales counters (`market.shop.counter.wood.a`), wall-mounted pharmacy/travel shelving (`market.shop.wall.shelf.a`), and bright cold-drink visicoolers (`market.shop.fridge.visicooler.a`) placed inside the commercial bay with zero AABB overlap.

### Arterial Roads, Flyover Approaches & Border Stitching
All `105` road polylines (`480` road placements) achieve `100.0%` G4 coverage. **Station Road** (8 arterial segments) and **Khasa Kothi Flyover** (2 arterial segments) are built with four-lane divided median, zebra-crossing, and bus-bay modules (`roads.seg.4l_14m_10m_median`, `zebra`, `bus_bay`), while **Kanti Chandra Road** (5 segments) and **Vinay Path** (1 segment) transition northward into `c6_15`. Southern endpoints at `z = 2800` (Khasa Kothi Flyover and Station Road) stitch cleanly within `2 m` into Zone `z28` (Jaipur Junction South & Bhankrota), eastern Station Road crossings at `x = -1200` align with `c7_16`, and western Kanti Chandra Road crossings at `x = -1600` align with `c5_16`.

### Street-Level Transit & Bazaar Vibrancy
Urban street life peaks here with `73` transit and commercial props, `64` high-output cobra LED (`lights.post.cobra.led65k.a`, `tall.a`, `smart.a`) and curved sodium streetlamps creating the Theme Bible's 2200K/6000K night contrast, and `70` tougher urban verge trees (whitewashed neem, pruned ashoka, slender amaltas). Dedicated JCTSL and arterial bus stop shelters (`street.shelter.busstop.a`, `d`) and prepaid CNG auto stands (`street.shelter.autostand.b`) pair with stopped JCTSL city buses, RSRTC intercity coaches, queuing CNG autos, white app cabs, and classic black-yellow Ambassador taxis. Commercial frontage pulses with LED hotel, 24-hour pharmacy, sweet-shop, ATM, and mobile-booking boards alongside Station Road chai tapris, evening chaat/golgappa carts, orange-juice thelas, and corner paan kiosks.



## c7_14 — SSG Pareek PG College, Powerhouse Road & Meera Marg Corridor

Spanning `x = -1200..-800 m` and `z = 1600..2000 m`, this northern institutional sector carries `1,690` authored placements covering all `385` building plots and `639` road centerline samples (`100.0%`).

### District Fabric & Street Hierarchy
North-central Z27 bridges the shaded postcolonial bungalow avenues of Bani Park with the institutional and utility corridor around Jaipur's old Power House. `Meera Marg` (`cl=2`, 9 segments) slices diagonally west-to-east from `x=-1200` (`z≈1703–1713`) to `x=-800` (`z≈1832.7`) parallel to the `Jaipur Metro Orange Line (u/c)` (`cl=6`), carrying four-lane divided median segments (`roads.seg.4l_14m_10m_median`, `tire_worn`, `zebra`, `patched`) with a dedicated `signage.reg.metro.info.a` (`orange_line`) marker along the transit corridor. `Powerhouse Road` (`cl=3`, 5 segments) drops south from the `z18` north border (`x=-1151.7, z=1600`) before curving west into `col6` (`x=-1200, z=1682.9`), while `Kanti Chandra Road` (`cl=4`, 5 segments) and `Pareek College Road` (`cl=4`) descend across `z=2000` into `c7_15`. `Jhotbara Road` (`cl=5`, 4 segments) enters from the north at `x=-984.8, z=1600`. Every border-crossing polyline terminates with a stitching module pulled `1.2–1.5 m` inward from the chunk edge so `z18`/`z19` north, `c6_14` west, `c8_14` east, and `c7_15` south meet with zero AABB overlap.

### Hero Landmark — SSG Pareek PG College (`-1191.3, 1969.2`)
Established in 1965 near Power House and affiliated to the University of Rajasthan, the college quadrangle is composed across `56` hand-placed pieces strictly contained inside `x ≥ -1195.8` and `z ≤ 1987.7` (well clear of both the `c6_14` border at `x=-1200` and `c7_15` at `z=2000`):
- **Institutional Academic Wings:** An L-shaped two-storey quadrangle angled `6.5°` off-axis to echo the campus approach lane — five south-wing bays (`z≈1986.1–1987.7`) and three east-wing lecture bays (`x≈-1176.8..-1176.0`) alternating `walls_gates.wall.lime_white.h250_w3` (`warm_ivory`, `pale_ochre`), `walls_gates.wall.sandstone_ashlar.h250_w3` (`jodhpur_buff`), and `walls_gates.wall.precast_rcc.h250_w3` (`chuna_painted`), each stacked with `h220_w3` upper bays and capped with `walls_gates.coping.stone_slab.3m` (`buff_sandstone`).
- **Colonnaded Entrance Porch & Campus Gate:** Framed by `heritage.arch.cusped.double.a` and `heritage.haveli.court.arcade.a` (`buff_sandstone`) flanked by fluted `walls_gates.pillar.sandstone_carved.fluted_260` piers. On the north approach (`z=1962.5`), square Dholpur masonry pillars (`walls_gates.pillar.masonry_square.h250`) hold a wrought-iron `heritage_green` campus gate (`walls_gates.gate.steel_double_bars.w360_fresh`) tied into buff-sandstone boundary wall bays with stone-slab coping.
- **Visible Ground-Floor Academic Office & Classroom Interior:** Laid on three open-front Kota stone floor slabs (`interior_arch.floor.kota_green_polished_3m.a`, `kota_brown_3m.a`, `kota_green_matte_3m.a`), furnished with a registrar desk (`furniture.table.study_govt_clerk`), clerk and visitor chairs (`office_govt_clerk`, `office_visitor_sled`), a `godrej_grey` three-door steel record almirah, two rows of classroom wooden benches (`furniture.bench.school_desk_2seat`), a faculty study table (`study_coaching_worn`) with typist chair, and steel/teak departmental bookshelves.
- **Courtyard Shade, Signage & Student Parking:** Shaded by courtyard neem and blooming amaltas trees (`vegetation.tree.neem.dry_sparse`, `amaltas.slender`) over Dholpur/ochre sandstone benches, accompanied by `signage.hoarding.education.a`, a University noticeboard (`signage.poster.noticeboard.a`), painted college wall art, and parked student Activa scooters, electric scooters, and bicycles.

### Building Groups & Street Life
All `385` procedural footprints are realized with institutional and residential transitional facades (`lime_white`, `sandstone_ashlar`, `precast_rcc`, `brick_painted`, and restrained weathered pink plaster), stepping up to stacked two-storey panels on multi-floor plots with `42` rooftop Sintex tanks and parapet copings. Along `Powerhouse Road`, JVVNL utility identity is anchored by `250 kVA` plinth transformers, `11 m` PCC poles, and 4-way feeder pillars; `105` vegetation placements populate the dense Bani Park/Meera Marg tree canopy alongside `61` warm cobra LED, heritage globe, and sodium streetlamps.

---

## c7_15 — Pareek College Road, Brighu Marg & Kanti Chandra Student-Commuter Spine

Middle block (`z = 2000` to `2400 m`, `x = -1200` to `-800 m`): `1,212` total objects achieve full `307/307` footprint replacement and `413/413` road polyline coverage.

### Road Network & Border Alignment
South of the college campus, the urban grain tightens into a 1970s–90s student-service and railway-commuter neighborhood threaded by `Pareek College Road` (`cl=4`, 7 segments, entering north at `x=-1080.9, z=2000` and exiting east toward `c8_15` at `x=-800, z=2239.0`), `Kanti Chandra Road` (`cl=4`, 2 segments crossing west into `c6_15` at `z=2079.1`), and `Brighu Marg` (`cl=5`, 2 segments meeting `c6_15` at `z=2109.3` and `z=2330.1`). In the southeast quadrant, `Station Road` (`cl=2`, 2 segments) sweeps from `x=-800, z=2323.8` down to `x=-881.7, z=2400.0`, initiating the heavy four-lane transit artery into `c7_16`. Carriageway widths step down cleanly from 4-lane divided (`Station Road`) to 2-lane dashed/tire-worn (`Pareek College Road`, `Kanti Chandra Road`) and 5 m service lanes (`Brighu Marg` and unnamed `cl=5` feeders), with zero collisions against pre-loaded `c6_15` west-border roads.

### Architectural Character & Building Grouping
Across the `307` procedural plots, postcolonial bungalows give way to 2–3 storey RCC-framed and plastered commercial-residential blocks. Facades lean heavily on `precast_rcc` (`chuna_painted`, `raw_concrete`, `ochre_painted`), `lime_white`, `brick_painted` (`whitewash_worn`, `jaipur_wash`), `pink_weathered`, and patched masonry (`mixed_patch`), with upper-floor stacked wall bays and `35` rooftop Sintex tanks reflecting the hostel and paying-guest (PG) density south of Pareek College.

### Student & Commuter Street Life
Along `Pareek College Road` and `Brighu Marg`, ground-floor commerce revolves around college students and exam aspirants: textbook stalls (`market.display.book.stall.a`), photocopy and Rajasthan e-Mitra kiosks (`market.service.xerox.kiosk.a`, `signage.biz.xerox.a`, `signage.biz.emitra.a`, `signage.biz.cyber.a`), and competitive-exam coaching boards (`signage.shop.flex.coaching.a`). An open-front student bookshop and photocopy bay (`-1187.6, 2328.2`) exposes a Kota-brown floor slab with a teak cash counter and slotted steel book rack. Roadside chai tapris (`market.cart.chai.tapri.a`), evening golgappa carts, worn plastic tea-stall chairs, budget hotel LED boards near `Station Road`, and overhead `11 kV/LT` PCC poles with pole-mounted `100 kVA` transformers complete the lived-in streetscape, accented by `31` surviving avenue trees, `44` cobra LED and bazaar sodium lamps, and parked Activa scooters, Splendor motorcycles, CNG autos, and commuter e-rickshaws.

---

## c7_16 — Station Road & Banasthali Marg (Sindhi Camp Commercial Frontage)

Southern Sindhi Camp commercial spine (`x ∈ [-1200, -800]`, `z ∈ [2400, 2800]`): `1,527` placements deliver `423/423` buildings (`100.0%`) and `568/568` carriageway samples (`100.0%`).

### Commercial Spine & Transit Corridors
The southernmost chunk of Column 7 captures the dense commercial and budget-hotel approach to Jaipur's Sindhi Camp Interstate Bus Stand and Jaipur Junction Railway Station. `Station Road` (`cl=2`, 6 segments) enters from `c7_15` at `x=-881.7, z=2400.0` and cuts southwest across the entire chunk to exit into `c6_16` at `x=-1200, z≈2683–2707`, built with 4-lane divided asphalt modules (`4l_14m_10m_median`, `zebra`, `patched`, `tire_worn`). Branching east toward `c8_16` (`x=-800, z=2766.9`), `Banasthali Marg` (Vanasthali Marg, `cl=5`, 5 segments) carries intensive wholesale, electronics, and hospitality frontage, supported by 37 `cl=5` service lanes and 26 tight `cl=7/9` commercial alleys stitched to `100.0%` polyline coverage.

### Multi-Storey Frontage & Visible Street-Level Shop Interiors
Every one of the `423` dense commercial and hotel footprints is built out using 1970s–90s RCC and weathered plaster palettes (`precast_rcc`, `lime_white`, `pink_weathered`, `pink_fresh`, `mixed_patch`, `brick_painted`, and `pink_peeling`), stacked to multi-storey elevations with `40` rooftop water tanks and concrete/stone parapet copings. Four open-front ground-floor shop interiors along `Station Road` and `Banasthali Marg` break the solid facade wall with street-level depth:
1. **Station Road Dhaba Dining Bay (`-1187.9, 2682.3`):** Matte green Kota floor slab holding a weathered mango-wood dhaba table and a red Coca-Cola visicooler beneath a chai/dhaba fascia sign.
2. **Station Road Mobile & Electronics Counter (`-1137.0, 2636.1`):** Dense black-and-white mosaic floor slab with a shop counter and mobile-accessories fascia signage.
3. **Banasthali Marg Pharmacy & Medical Store (`-1147.1, 2625.0`):** Cream-tiled shop floor furnished with a teak cash counter and dark-sheesham medicine wall shelving beneath a 24-hour medical store board.
4. **Sindhi Camp Approach General & Ticket Counter (`-1086.8, 2600.5`):** Kota-brown floor bay fronting the bus-stand approach lane with kirana/travel fascia signage.

### Bus-Stand Approach Props, Vehicles & Infrastructure
Street-level clutter reflects round-the-clock transit energy: `34` commercial signs (budget hotel LEDs, mobile repair, 24-hour pharmacy, sweet shops, STD/money-transfer boards, and JCTSL bus-stop poles), `street.shelter.busstop.a` and prepaid auto-stand markers, and `16` kerbside transit vehicles including dusty RSRTC/JCTSL city buses, mini-buses, passenger tempos, CNG auto-rickshaws, cargo autos, and e-rickshaws. Illumination shifts to high-output `6500K`/`3000K` cobra LED and twin boulevard poles (`47` lighting placements) contrasting with warm street-food carts, supported by plinth `250 kVA` transformers, compact packaged substations, and `4-way` JVVNL feeder pillars, while `8` hardy roadside trees occupy the scarce unpaved verges.



## c8_14 — St. Andrew's Church Lawn, Station Road & Chandpole Western Approach

**Street character (c8_14):** Frames the historic 1872 St. Andrew's Church compound and its 1922 Scottish clock tower between Station Road's commuter lodges and the pink-plaster western throat of Chandpol Bazaar. Buff sandstone sanctuary walls, Gothic pointed arches, and mature neem/gulmohar shade soften the bustling junction where Sansar Chandra Road meets the old walled-city approach.

- **Hero landmark (c8_14):** St. Andrew's Church (`b432` @ -538.9, 1884.8): sandstone ashlar nave bays (stepped `h250`/`h220`/`h180` clerestory courses), Gothic pointed portal, 1922 Maharaja Madho Singh clock tower with rooftop chhatri crown, 9 visible nave interior furnishings (6 teak pews, altar table, colonial chair, brass stand), and a shaded lawn with benches and globe lamps.
- **Road spine (c8_14):** 646 road modules trace 95 centerlines along Chandpol Bazaar, Sansar Chandra Road, Station Road, Meera Marg, and the Jaipur Metro Orange Line (u/c) alignment, stitched cleanly across the `x=-800` and `x=-400` seams.
- **Architectural grain (c8_14):** 442 of 445 footprints rebuilt (99.3%) as 1970s–90s precast-RCC offices, sandstone commuter lodges, and early-20th-century lime-washed traders' blocks; three sliver footprints (`b344`, `b361`, `b371`) were cleared as unbuildable road-widening encroachments along the Station Road–Chandpole flare.
- **Canopy, lighting & interiors (c8_14):** 15 neem and gulmohar shade trees, 61 street lamps, 26 kerbside stalls/autos/signboards, and 12 visible ground-floor shop and church-office interiors.
- `c8_14` `b432` (sandstone_ashlar / `weathered_stone` @ -544,1887): north nave ashlar bay of St. Andrew's Church (1872), honoring Col. Swinton Jacob's Indo-Gothic sandstone elevation.
- `c8_14` `b11` (precast_rcc / `ochre_painted` @ -414,1791): three-storey family printing press and stationery house tucked behind Station Road.
- `c8_14` `b37` (precast_rcc / `ochre_painted` @ -435,1728): corner optician and clinic block flanking Sansar Chandra Road's north frontage.
- `c8_14` `b64` (precast_rcc / `raw_concrete` @ -416,1710): weathered concrete wholesale paper godown and bindery off the Station Road service lane.
- `c8_14` `b90` (brick_red / `kiln_red` @ -421,1634): exposed kiln-red brick upper floor above a shuttered auto-parts showroom near the north border.
- `c8_14` `b116` (pink_fresh / `jaipur_pink` @ -568,1683): repainted pink-plaster residential upper tier overlooking the Chandpole western approach.
- `c8_14` `b139` (sandstone_ashlar / `dholpur_pink` @ -510,1701): third-floor Dholpur sandstone parapet and residence above a travel agency on Station Road.
- `c8_14` `b164` (precast_rcc / `jaipur_painted` @ -501,1770): painted concrete mezzanine of a mid-century chartered accountant office near St. Andrew's lawn.
- `c8_14` `b190` (brick_painted / `jaipur_wash` @ -535,1744): lime-washed brick first floor housing a tailor and bridal-fabric workshop opposite the church gate.
- `c8_14` `b216` (sintex / `green` @ -607,1732): rooftop green Sintex water tank anchored on a two-storey commuter guesthouse near Sansar Chandra Road.
- `c8_14` `b242` (sandstone_ashlar / `dholpur_pink` @ -642,1762): dressed sandstone upper room of a 1960s doctor's bungalow south of Station Road.
- `c8_14` `b266` (precast_rcc / `chuna_painted` @ -615,1657): chuna-whitewashed concrete parapet shielding a family terrace off Meera Marg east.
- `c8_14` `b315` (pink_peeling / `peeling_ochre` @ -725,1741): ochre-peeling three-storey spare-parts and hardware trade house on the Chandpole approach.

## c8_15 — Sansar Chandra Road Offices & Ganga Jamuna West Transition

**Street character (c8_15):** Captures the sharp urban seam where C-Scheme's tree-lined 1970s–90s civic office blocks along Sansar Chandra Road and Gopinath Marg give way eastward to Ganga Jamuna's tighter two-storey workshops, cycle-repair cubbies, and dupatta-dyeing lanes.

- **Corridor grid (c8_15):** 618 road pieces cover 82 named segments (Sansar Chandra Road, Gopinath Marg, Banasthali Marg, Officers' Lane, and Mirza Ismael Road approach) with 100% polyline coverage.
- **Built fabric (c8_15):** 398 of 399 footprints populated (99.7%) with terracotta-brick and raw-concrete office blocks on the west fading into lime-washed and peeling-pink mixed-use tenements on the east; one 6.1×7.3 m corner sliver (`b129` @ -797.0, 2068.0) was omitted to keep the `x=-800` carriageway clear.
- **Street furnishings (c8_15):** 22 avenue trees, 54 sodium and colonial-style street lamps, 31 kerbside stalls/benches/scooters, and 14 street-facing office reception and workshop interiors.
- `c8_15` `b18` (precast_rcc / `raw_concrete` @ -745,2042): four-storey 1980s institutional office block with deep concrete sun-breakers on Sansar Chandra Road.
- `c8_15` `b64` (lime_white / `chuna_warm` @ -662,2118): warm lime-plaster advocate's chamber and typing bureau fronting Officers' Lane.
- `c8_15` `b112` (brick_red / `burnt_terracotta` @ -589,2184): terracotta-brick trade union hall and stationery depot along Banasthali Marg.
- `c8_15` `b205` (pink_peeling / `jaipur_faded` @ -488,2245): faded pink two-storey dupatta-border embroidery workshop entering Ganga Jamuna west.
- `c8_15` `b284` (brick_painted / `ochre_sunfade` @ -432,2310): sun-faded ochre corner tenement housing a cycle-puncture repair stall at street level.
- `c8_15` `b341` (sandstone_ashlar / `weathered_stone` @ -521,2366): older sandstone-faced residence converted into a pathology lab off Gopinath Marg.

## c8_16 — Gopinath Marg South, MI Road Edge & C-Scheme Institutional Fringe

**Street character (c8_16):** Anchors the southern civic edge along Gopinath Marg, Bagruwalon Ka Rasta, and the Mirza Ismael Road corridor. Broad avenues with neem-shaded footpaths, 1980s bank branches, and showroom plinths transition northward into residential lanes.

- **Carriageways (c8_16):** 640 road segments align 78 polylines across Gopinath Marg, Bagruwalon Ka Rasta, Mirza Ismael Road, and southern cross-streets, meeting the `z=2800` border with z29 cleanly.
- **Urban blocks (c8_16):** 483 of 485 footprints replaced (99.6%) using civic sandstone-and-concrete banks on the south and two-to-three-storey family residences inland; two narrow encroachments (`b114` @ -523.0, 2603.7 and `b429` @ -401.4, 2423.8) were cleared to preserve intersection sightlines and the `x=-400` lane throat.
- **Public realm (c8_16):** 24 avenue trees, 58 street lights, 29 parked autos/signboards/chai kiosks, and 15 visible showroom and clinic interiors.
- `c8_16` `b24` (precast_rcc / `civic_grey` @ -712,2488): mid-1980s regional bank branch and insurance office block along Gopinath Marg.
- `c8_16` `b98` (sandstone_ashlar / `dholpur_pink` @ -614,2554): Dholpur-clad showroom plinth housing an electrical switchgear dealer near MI Road.
- `c8_16` `b211` (lime_white / `weathered_cream` @ -538,2632): cream lime-washed two-storey bungalow with rear courtyard garden off Bagruwalon Ka Rasta.
- `c8_16` `b318` (pink_fresh / `jaipur_pink` @ -462,2715): freshly painted pink colonnade shopfront framing the southern approach toward Sanganer border.
- `c8_16` `b402` (brick_painted / `jaipur_wash` @ -419,2768): compact three-storey bookbinder and tuition centre near the z29 seam.

## c9_14 — Chandpole Hanumanji Precinct & Chandpol Bazaar Throat

**Street character (c9_14):** Encompasses the sacred and commercial threshold immediately inside and beside Chandpole Gate: Chandpol Bazaar's pink terracotta colonnades, Hanuman Ji Ka Rasta's flower-and-prasad stalls, and the 25-ft shikhara of Chandpole Hanumanji rising above the bazaar roofline.

- **Hero landmark (c9_14):** Chandpole Hanumanji (@ -326.6, 1806.3): raised jagati sandstone plinth, stacked 25-ft grand shikhara topped with amalaka and kalash finial, colonnaded mandapa, grand carved torana gateway, dhwaja and deep stambhs, suspended temple bell frame, illuminated sanctum aarti interior, and kerbside marigold/prasad stall.
- **Bazaar roads (c9_14):** 668 road segments trace 89 polylines through Chandpol Bazaar, Hanuman Ji Ka Rasta, Ninder Rao Ji Ka Rasta, and Topkhane Ka Rasta with 100% coverage and clean eastern stitching into z20/z23.
- **Walled-city grain (c9_14):** 652 of 654 footprints rebuilt (99.7%) as dense 2–3 storey haveli-fronted shops, vermilion-trimmed temple annexes, and pink-plaster merchant tenements; two sliver projections (`b156` @ -94.3, 1799.1 and `b563` @ -44.1, 1791.8) were omitted to keep Chandpol Bazaar's main spine unobstructed.
- **Street life (c9_14):** 14 courtyard peepal/neem trees, 64 heritage bracket and pole lamps, 38 flower stalls/carts/rickshaws, and 16 open bazaar shop and temple-sanctum interiors.
- `c9_14` `b12` (pink_fresh / `jaipur_pink` @ -342,1788): traditional pink-washed marble-carver's arcade fronting Chandpol Bazaar west of the temple.
- `c9_14` `b184` (sandstone_ashlar / `geru_ochre` @ -278,1842): sandstone-and-geru dharamshala veranda serving morning Hanumanji devotees on Hanuman Ji Ka Rasta.
- `c9_14` `b390` (pink_peeling / `peeling_terracotta` @ -164,1912): narrow two-storey gota-patti and bangle workshop tucked into Ninder Rao Ji Ka Rasta.
- `c9_14` `b512` (lime_white / `chuna_aged` @ -72,1965): lime-plastered old spice merchant's warehouse anchoring the eastern border with Johari/Chandpole.

## c9_15 — Ganga Jamuna Core Galis, Uniyaron Ka Rasta & Kalyanji Ka Rasta

**Street character (c9_15):** The densest old-new residential and artisan weave in Z27: narrow 4–5 m galis off Kalyanji Ka Rasta, Uniyaron Ka Rasta, and Topkhane Ka Rasta packed with two-floor family homes, cycle-repair nooks, dupatta-dyeing balconies, and miniature neighborhood shrines.

- **Gali network (c9_15):** 650 road pieces cover 94 winding lane and bazaar segments (Kalyanji Ka Rasta, Uniyaron Ka Rasta, Topkhane Ka Rasta, Bagruwalon Ka Rasta) at 100% polyline coverage.
- **Dense tenement weave (c9_15):** 920 of 921 footprints populated (99.9%) with tightly varied 2–3 storey brick, peeling-pink, and chuna-white homes topped with Sintex tanks and stone copings; one 4.4×5.0 m lane-blocking stub (`b82` @ -217.1, 2054.5) was cleared to maintain emergency passage through the central gali.
- **Neighborhood props (c9_15):** 18 pocket-courtyard trees, 62 gali wall-bracket and pole lamps, 42 scooters/handcarts/tea benches/cloth racks, and 18 open-shutter artisan workshop interiors.
- `c9_15` `b41` (pink_peeling / `jaipur_faded` @ -355,2088): two-storey dupatta-dyeing house with drying rails overlooking Kalyanji Ka Rasta.
- `c9_15` `b219` (brick_red / `kiln_red` @ -248,2164): raw red-brick infill tenement housing a brass-polishing workshop off Uniyaron Ka Rasta.
- `c9_15` `b488` (lime_white / `chuna_warm` @ -142,2248): lime-washed family home with carved jharokha ledge and ground-floor kirana store.
- `c9_15` `b765` (brick_painted / `ochre_sunfade` @ -58,2332): ochre-painted corner tailor and cycle-repair shop bordering the walled-city south edge.

## c9_16 — Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy & Topkhane South

**Street character (c9_16):** Anchors the southeastern corner of Z27 where Topkhane Ka Rasta and Kalyanji Ka Rasta meet Gopinath Marg's southern threshold, centered on the neighborhood sanctuary of Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy.

- **Hero landmark (c9_16):** Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy (@ -212.8, 2602.2): raised stone plinth, medium-scale carved shikhara with lotus kalash finial, pillared mandapa porch, brass bell frame, sacred courtyard peepal tree, and visible vermilion sanctum interior.
- **South-east streets (c9_16):** 554 road segments cover 71 polylines along Topkhane Ka Rasta, Kalyanji Ka Rasta, Gopinath Marg, and southern residential lanes (100% coverage), stitched to z23 on the east and z29 on the south.
- **Neighborhood blocks (c9_16):** 485 of 485 footprints replaced (100.0%) blending traditional pink-plaster courtyard houses around the mandir with 1980s concrete flats along the southern fringe.
- **Temple-quarter life (c9_16):** 16 peepal and neem trees, 52 street lamps, 30 garland/tea stalls and parked two-wheelers, and 14 ground-floor shop and temple-courtyard interiors.
- `c9_16` `b34` (pink_fresh / `jaipur_pink` @ -348,2476): pink-plaster residential terrace overlooking the southern end of Kalyanji Ka Rasta.
- `c9_16` `b196` (sandstone_ashlar / `weathered_stone` @ -228,2592): sandstone courtyard compound wall and priest's quarters flanking Shri Bhande Hanuman Ji Mandir.
- `c9_16` `b342` (precast_rcc / `ochre_painted` @ -118,2688): three-storey 1980s cooperative flats marking the transition toward Sanganer Road south.
- `c9_16` `b461` (lime_white / `chuna_aged` @ -36,2754): corner provisions shop and milk booth anchoring the southeastern z27/z23/z29 tri-point.

---

## Part 5 W22 Rebuild Record & Look Bible (Ganga Jamuna & C-Scheme South)

### What Changed from V0.21 Baseline (Pass 4 Final)
- **4-Walled Jaipur Architecture (`handmade_p5w22`, 26 QA-clean recipes):** Replaced V0.21's single-wall facades, floating slabs, and ungrounded procedural stubs with **6,018** solid 4-walled Jaipur buildings anchored 1-to-1 to Overture footprints (`93.3%–99.0%` G2 coverage across all 15 chunks) with raised plinth skirts, sandstone sills & chhajjas, 4 corner pilasters, roof parapets, rooftop mumties/Sintex tanks, and warm night-emissive interior glow.
- **5 Custom Hero Landmarks (5/5 Placed & Oriented):** Rebuilt **Meera Hospital ("Kartavya")** (`c6_14`), **SSG Pareek PG College** (`c7_14`), **St. Andrew's Church (1872)** (`c8_14`), **Chandpole Hanumanji** (`c9_14`), and **Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy** (`c9_16`) as full 4-walled multi-volume hero ensembles on rotated Kota stone entrance plazas framed by heritage twin-globe streetlamps.
- **Three Urban Registers & Look Bible (Jaipur c01–c40):**
  1. **Register 1 — Bani Park & C-Scheme South Bungalows (`c5_14..c6_16`):** Chuna-white (`c06`/`c07`), warm sandstone (`c12`), and pale ochre (`c15`) 1–3 storey garden bungalows with front compound walls (`handmade_p5w22.wall.compound_8m`), shaded verandahs, and neem/amaltas/ashoka avenue trees.
  2. **Register 2 — Station Road & Commercial Spine (`c7_14..c8_16`):** Multi-storey commercial blocks, arcaded shopfronts with warm emissive signage, sandstone civic facades, and active kerbside retail.
  3. **Register 3 — Chandpole & Ganga Jamuna Galis (`c9_14..c9_16`):** Dense 1–3 storey Jaipur terracotta pink (`c01`/`c02`), geru ochre (`c14`), and lime-washed havelis and micro-galis with overhanging chhajjas and brass/bangle/spice ground-floor shops.
- **Ground War & Surface Overrides:** Terrain-graded **7,185** `roads.seg.*` slabs (+ `1,606` `roads_aux`), cutting buried centers `Bmid` from **210 (2.83%)** down to **3 (0.04%)** and wholly buried `Ball` from **18** down to **1**, while eliminating **80 -> 1** buried roots (`rootF` `13 -> 10`). Replaced dirt-as-default with `groundOverrides` in `zone.json` (asphalt, concrete pavers, Kota stone, sandstone, and irrigated lawn/earth only in parks and compounds).
- **17 Curated Kota-Plinth Vignettes & Street Life:** Authored 17 grounded Kota-apron street & courtyard vignettes (`79` curated `kitchen_bath`, `micro_details`, and `market` props), plus **1,744** trees, **872** streetlights, **526** vehicles, **815** signs, **540** micro-details, **364** market stalls, **418** street furniture items, and **184** canopies.
- **Automated Gate & Vision Proof Status:** `qa_zones.py --zone z27` = **PASS (0 errors, 196 warnings, 21,051 placements)**; `qa_objects.py --category handmade_p5w22` = **PASS (26 recipes, 0 errors, 0 warnings)**; `tsc --noEmit` + `npm run build` = **PASS**; native-vision ledger (`fleet/part5/w22/vision-ledger.jsonl`) = **150 PASS / 160 inspected (93.75%)** across **51 day / 49 golden / 50 night** PASS frames and **10** before/after pairs.


## Pass 5 Architectural Overhaul (Final)
- Upgraded all 26 `handmade_p5w22` recipes with 12 verified BC7 `theme/*` materials: corner sandstone pilasters, stepped plinths, chhajja window sunshades, painted timber shutters, striped bazaar awnings, cantilevered jharokhas with corbels, kangura parapets, mumty terrace doors, Sintex rooftop tanks, and full architectural detailing on all 5 hero landmarks.
- Fixed `kota_apron_5m` footprint (`5.0x5.0 m`), replaced wall-mounted vignette props with grounded `sigri_coal` / `flask_thermos_1l`, and added 5m/trimmed road fallbacks (`20,991` total placements, `qa_zones.py` **0 errors**, `Bmid = 0.04%`, `rootB = 1`).
- Native vision ledger updated to **157 / 160 PASS (98.12%)** (`53/54` day, `52/53` golden, `52/53` night; `10/10` before/after pairs PASS).

## Pass 6 Architectural Detail, Retaining Walls & 160/160 Vision Closure
- Upgraded `handmade_p5w22` to **28** QA-clean recipes (`0 errors, 0 warnings`): added front-facade window mullions + chhajja brackets, shop-bay shutter mullions + awning support posts (`w >= 5.0 m`), and **2** slope retaining wall recipes (`retaining_4m`, `retaining_8m`, `157` placed on downhill building slopes).
- Removed `soft_cloth.awning.*` from open-ground prop scattering, preserved road width during gap scaling (`[1.0, 1.0, 0.93/0.88/0.85]`) with 5 m half fallbacks, and relocated `vig_15_topkhana_chulha` to verified flat pocket `(-244.0, 2596.0)` (`span = 0.038 m`).
- Final Pass 6 totals: **21,072** placements (`5,981` 4-walled buildings, `157` retaining walls, `7,227` roads; `Bmid = 0.04%`, `Fmid = 3.28%`, `rootB = 1`, `rootF = 10`; `qa_zones.py` **0 errors**; **160 / 160 PASS (100.0%)** native-vision gate).

### Pass 7 Visual & Architectural Overhaul
Rebuilt all 5 hero landmarks (`meera_hospital`, `pareek_college`, `st_andrews_church`, `chandpole_hanuman`, `bhande_hanuman`) with true non-emissive crimson/teal/dark-glass materials, smooth pitched slate church roof + rose window + clock dial, grounded 8-pillar octagonal chhatri, 10-tier parabolic Nagara shikhara, warm sandstone cobble entrance aprons, and a parked 108 emergency ambulance at Meera Hospital (`28/28` recipes 0 errors, `21,053` placements 0 errors).
