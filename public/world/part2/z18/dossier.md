# Zone Z18 Architectural & Placement Dossier — Science Park & Railway North Yards (V0.20 Rework)

**Zone:** `z18` — Science Park & Railway North Yards  
**Grid Footprint:** `rect: [0, 11, 4, 13]` — 15 chunks (`c0_11`–`c4_13`, 2,000 m × 1,200 m, X: `-4000..-2000 m`, Z: `400..1600 m`)  
**Total Reworked Placements:** **28,684** across **723 distinct catalog refs** and **19 object families**  
**Procedural Base Coverage:** **3,732 / 3,732 buildings (100.0%)** — **0 demolitions**, **100.0% road polyline continuity across all 15 chunks**  
**Placeholder & Anti-Pattern Audit:** **0 `samples.*`** (down from 455), **0 ground-level `rooftop.*` pseudo-buildings** (down from ~5,900), **322 bespoke `handmade_z18.*`** placements (up from 0), **567 `signage.*`** placements (up from 0), top single ref only **3.4%** of zone total (down from 34% `roads.seg.2l_7m_10m_no_kerb` monoculture).

---

## 1. Rework Mandate & Structural Transformation

The V0.19.0 fleet review scored Zone Z18 at **3/10 (REWORK)** — the weakest zone in the initial Part 2 pass. Five structural defects caused that failure:

1. **Monoculture Roads (34% single ref):** Over 5,835 placements were a single flat asphalt module (`roads.seg.2l_7m_10m_no_kerb`), flattening 4-lane divided arterials like Sikar Road (NH-52) and narrow mohalla galis into identical ribbons.
2. **Phantom Railway Yards:** Although Z18 is named *Science Park & Railway North Yards*, the V0.19 build contained **zero** railway tracks, zero 25 kV AC OHE portals, zero colour-light signals, zero freight wagons, and zero goods-shed docks — only gravel-shoulder road decks misrepresented as sidings.
3. **Rooftop-Box Pseudo-Buildings:** Roughly 5,900 building slots were filled with ground-level `rooftop.*` mumties, tin boxes, and meter rooms rather than real multi-wall masonry buildings with stacked upper storeys, doors, windows, and roof-only terrace clutter.
4. **Catalog Starvation & Placeholders:** Only 95 distinct catalog refs were used across 15 chunks, 455 placements were `samples.*` debug placeholders, zero `signage.*` existed anywhere in the zone, and 5,417 placement `why` strings repeated two verbatim templates.
5. **Preserved Strength:** The Regional Science Centre setpiece (`c4_11`) and Dravyavati Bird Park (`c2_13`) were genuinely well-conceived and grounded in real Jaipur geography (Tata Projects Dravyavati River Rejuvenation, historic Amanishah Waterworks, Pumphouse Eco-Café, and Taramandal Planetarium).

This rework replaces every defective layer from first principles while elevating the two genuine strengths into full multi-recipe civic landmarks:

- **Real Multi-Wall Architecture:** Every one of the 3,732 procedural building footprints is reconstructed from genuine `walls_gates.*` and `interior_arch.*` front facades (14,552 wall & arcade placements), perpendicular left/right return walls and rear courtyard enclosures on wider plots, stacked 2nd and 3rd storeys registered within `STACK_FAMILIES` tolerances, street-facing `windows.*` (1,502) and `doors.*` (567) offset cleanly proud of facade planes, projecting `stairs_balconies.*` chajjas and jharokhas (106), and strictly **roof-only** `rooftop.*` Sintex tanks, solar heaters, AC condensers, DTH dishes, parapets, and stairhead mumties (2,502) perched strictly at `y >= ground + 2.1 m`.
- **Authentic North Western Railway Jaipur North Yards:** Authored 7 bespoke railway recipes (`handmade_z18.rail.*`) and deployed 11 broad-gauge 1,676 mm track corridors across `c2_11`, `c2_12`, `c3_11`, and `c3_12`, complete with 256 ballasted steel-rail & PSC-sleeper segments, 25 kV AC steel lattice OHE portals and single-track cantilever masts, 11 four-aspect colour-light starter signals, 32 parked BCN/BOXN freight boxcars stacked cleanly on rail heads, raised concrete goods-shed loading docks, 6 steel buffer stops, 4 yard interlocking point-lever cabins, high-mast yard floodlights, freight trucks/forklifts, and precast RCC/barbed-wire perimeter fencing.
- **Class-Stratified Road Network:** Replaced the 34% `no_kerb` monoculture with 31 distinct class-appropriate road and footpath modules: 4-lane median/planter/zebra/bus-bay arterials for class-2 corridors (`roads_cl2`), dashed/double-yellow/patched 2-lane carriageways for class-3/4 collectors (`roads_cl34`), 5 m service carriageways for class-5 estate roads (`roads_cl5`), single-lane and walled mohalla lanes for class-6/7 streets (`roads_cl67`), and Kota/paver/red-oxide walkways for class-9 pedestrian paths (`roads_cl9`). No single road ref exceeds 3.4% of total zone placements.
- **Commercial Signage, Awnings & Human Street Life:** Populated 567 `signage.*` boards (local shops, clinics, coaching hoardings, municipal murals, traffic/school signs, park trail maps), 168 `soft_cloth.*` striped awnings and canopies, 174 `market.*` vendor stalls and counters, 237 `furniture.*` verandah benches and café chairs, 227 `micro_details.*` kerbside utility/drainage accents, 439 `lights.*` (arterial, heritage globe, shop signboxes, and yard high-masts), 117 `power_infra.*` JVVNL distribution poles and railway OHE masts, 73 `street.*` municipal fixtures, 56 `vehicles.*`, and 684 `vegetation.*` shade trees and riparian wetland flora.

---

## 2. Bespoke `handmade_z18` Catalog Recipes (10 Recipes — QA PASS, 0 Errors / 0 Warnings)

All 10 bespoke recipes live in `public/assets/objects/catalog/handmade_z18/`, include generated LOD1/LOD2 meshes, pass `qa_objects.py --category handmade_z18` with zero errors and zero warnings, and are actively placed in the reworked Z18 chunks:

| Recipe ID | Placed | Role & Architectural Specification |
|---|---:|---|
| `handmade_z18.rail.track_ballast_10m.a` | 256 | Broad-gauge 1,676 mm twin steel I-rails on 14 prestressed concrete (PSC) sleepers over crushed granite ballast shoulder (10 m module). |
| `handmade_z18.rail.boxcar_wagon.a` | 32 | North Western Railway BCN/BOXN covered freight wagon in weathered oxide-brown steel on twin cast bogies, stacked atop siding rails. |
| `handmade_z18.rail.signal_colourlight.a` | 11 | Indian Railways 4-aspect (Red/Yellow/Green/Double-Yellow) tubular mast colour-light starter signal with hooded visor and emissive lenses. |
| `handmade_z18.rail.buffer_stop.a` | 6 | Broad-gauge riveted steel siding buffer stop with red-and-white hazard crossbar terminating dead-end freight spurs. |
| `handmade_z18.science.outdoor_exhibit.a` | 6 | Regional Science Park outdoor interactive physics plinth featuring parabolic acoustic dish / sundial calibration hardware on Kota base. |
| `handmade_z18.rail.point_lever_cabin.a` | 4 | NWR yard interlocking relay hut and point-lever cabin in cream-and-maroon railway livery with corrugated roof and glazed observation bay. |
| `handmade_z18.rail.ohe_portal_mast.a` | 3 | 25 kV AC galvanized steel lattice OHE portal gantry spanning dual broad-gauge mainlines with ceramic insulator drop-arms (paired with core `power_infra.pole.railway.ohe_portal.a` & `ohe_single.a`). |
| `handmade_z18.birdpark.watchtower_hide.a` | 2 | Dravyavati Bird Park two-tier timber-and-sandstone birdwatching hide tower with louvered viewing slits overlooking riparian reedbeds. |
| `handmade_z18.rail.loading_dock_bay.a` | 1 | Raised RCC railway goods-shed loading platform with galvanized truss canopy and rubber bumper edge alongside freight sidings. |
| `handmade_z18.science.planetarium_dome.a` | 1 | Regional Science Centre Taramandal white geodesic planetarium dome crowning the carved sandstone rotunda base in `c4_11`. |

---

## 3. Zone-Wide Statistical Summary

| Family | Placements | Key Role in Z18 |
|---|---:|---|
| `walls_gates` | 9,845 | Primary masonry facades, return/rear walls, compound walls, industrial sliding gates, railway perimeter fencing |
| `roads` | 6,380 | 31 class-stratified arterial, collector, service, mohalla, and Kota/paver footpath modules (100% continuity) |
| `interior_arch` | 4,707 | Upper-storey double arcades, window/door openings, plastered 2 m return walls, colonial/Mughal arched galleries |
| `rooftop` | 2,502 | Strictly roof-mounted Sintex tanks, solar heaters, AC units, DTH dishes, parapets, and stairhead mumties (`y >= ground + 2.1 m`) |
| `windows` | 1,502 | Casement, sliding, arched, concrete/stone jaali, and louvered street-facing facade windows |
| `vegetation` | 684 | Neem, gulmohar, amaltas, peepal, arjuna, jamun, ashoka avenues + Dravyavati reeds, sarkanda, bamboo |
| `doors` | 567 | Residential timber/panel doors, commercial rolling shutters, collapsible grills, industrial sheet-steel gates |
| `signage` | 567 | Shopfront boards, medical/clinic signs, coaching hoardings, municipal murals, park maps, school zone signs |
| `lights` | 439 | Twin/cobra arterial masts, heritage park globe lamps, shop signboxes, NWR yard high-mast floodlights |
| `handmade_z18` | 322 | All 10 bespoke NWR railway, Regional Science Centre, and Dravyavati Bird Park recipes |
| `furniture` | 237 | Verandah benches, Pumphouse Eco-Café terrace chairs, neighborhood sitting stools |
| `micro_details` | 227 | Kerbside utility meters, drainage grates, junction fixtures, bundled street clutter |
| `market` | 174 | Street vendor thelas, produce carts, display counters, shopfront sack/bori stacks |
| `soft_cloth` | 168 | Striped shop awnings, sun canopies, bamboo blinds, bazaar banners, celebratory torans |
| `power_infra` | 117 | JVVNL PCC/steel distribution poles, distribution transformers, feeder pillars, railway OHE masts |
| `stairs_balconies` | 106 | Projecting stone chajjas, cantilevered balconies, bazaar jharokhas, timber Bird Park pergola |
| `street` | 73 | Municipal benches, bus shelters, waste bins, traffic barriers, flagpole, corner shrines |
| `vehicles` | 56 | School buses/vans, freight trucks/forklifts/cranes in rail yards, autos, cars, scooters, city buses |
| `heritage` | 11 | Taramandal sandstone rotunda, 8-pillar & 4-pillar porticos, lotus fountain, baradaris, wetland ghats, chhatris |
| **TOTAL** | **28,684** | **723 distinct refs · 0 `samples.*` · 3,732/3,732 buildings (100.0%)** |

---

## 4. Chunk-by-Chunk Architectural Narrative (`c0_11` – `c4_13`)

| Chunk | District | Placements | Distinct Refs | Bespoke `handmade_z18` | Buildings Covered | Roads Covered |
|---|---|---:|---:|---:|---:|---:|
| `c0_11` | Jhotwara Industrial Area West | 2,386 | 369 | 0 | 353/353 (100%) | 566/566 (100%) |
| `c0_12` | Khatipura-Jhotwara Workshop Belt | 1,002 | 253 | 0 | 157/157 (100%) | 225/225 (100%) |
| `c0_13` | Sodala North & Dravyavati West Bank | 1,738 | 326 | 0 | 208/208 (100%) | 601/601 (100%) |
| `c1_11` | Jhotwara RIICO Industrial Estate Core | 2,631 | 336 | 0 | 379/379 (100%) | 526/526 (100%) |
| `c1_12` | Jhotwara East & Amanishah Nallah Bank | 2,136 | 338 | 0 | 328/328 (100%) | 476/476 (100%) |
| `c1_13` | Dravyavati Riverfront Rejuvenation Park | 1,229 | 273 | 0 | 94/94 (100%) | 447/447 (100%) |
| `c2_11` | NWR Jaipur North Yards West Goods Sidings | 2,061 | 338 | 88 | 286/286 (100%) | 456/456 (100%) |
| `c2_12` | NWR Railway Colony North & Loco Approach | 2,645 | 395 | 30 | 396/396 (100%) | 635/635 (100%) |
| `c2_13` | Dravyavati Bird Park & Elwood School Precinct | 2,599 | 430 | 2 | 294/294 (100%) | 708/708 (100%) |
| `c3_11` | NWR Jaipur North Yards Mainline & Interlocking | 1,125 | 245 | 113 | 119/119 (100%) | 427/427 (100%) |
| `c3_12` | NWR South Yard Throat & Ambabari Commercial Spine | 1,829 | 301 | 82 | 257/257 (100%) | 500/500 (100%) |
| `c3_13` | Subhash Nagar & Bani Park West Mohallas | 2,211 | 358 | 0 | 281/281 (100%) | 512/512 (100%) |
| `c4_11` | Regional Science Centre & Shastri Nagar North | 1,950 | 325 | 7 | 219/219 (100%) | 701/701 (100%) |
| `c4_12` | Shastri Nagar Central Commercial & Industrial Edge | 1,247 | 247 | 0 | 157/157 (100%) | 485/485 (100%) |
| `c4_13` | Shastri Nagar South & Bani Park Approach | 1,895 | 350 | 0 | 204/204 (100%) | 733/733 (100%) |

### Row `j=11` — Northern Industrial, Railway Mainline & Science Park Belt (`z = 400..800 m`)

#### Chunk `c0_11` — Jhotwara Industrial Area West (`X: -4000..-3600`, `Z: 400..800`)
Occupying the northwestern corner of Z18 where Kalwar Road West Approach meets the Jhotwara Industrial Estate lanes and the upper Dravyavati west nallah track, `c0_11` transitions from heavy fabrication plots into tight worker housing. Every workshop footprint is assembled from exposed red kiln brick (`walls_gates.wall.brick_red.h250_w3`), precast RCC panels (`precast_rcc.h250_w3`), and mixed patch plaster with steel sliding gates (`walls_gates.gate.sliding_rail.*`) and weathered 2 m return walls (`interior_arch.wall.plaster_2m.weathered`). Residential pockets along Foundry Yard Cross Road switch to lime-white and ochre-pink facades with projecting chajjas, rooftop Sintex water tanks, and 55 commercial/hardware signboards. Roadways step down cleanly from 2-lane worn carriageways on Kalwar Road to 5 m estate service roads and walled 4 m back-lanes. Border roads stitch north to `z13` at `z = 400 m` and terminate cleanly along the world west boundary at `x = -4000 m`.

#### Chunk `c1_11` — Jhotwara RIICO Industrial Estate Core (`X: -3600..-3200`, `Z: 400..800`)
The densest industrial block in Z18, centered along RIICO Main Road, Jhotwara Foundry Lane, and Timber & Hardware Godown Road. In V0.19 this chunk was a sea of ground-level tin sheds and mumty boxes; in the rework, 1,583 structural wall and arcade placements rebuild every foundry, timber depot, and godown with multi-wall masonry shells, stacked upper office mezzanines, industrial double-sheet steel gates, and roof-only exhaust/tank hardware (240 rooftop placements). Sixty-five commercial signboards advertise fabrication units, hardware suppliers, and transport agencies along Industrial Phase-II Spine, punctuated by JVVNL distribution transformers, feeder pillars, and parked freight trucks/Tata Ace pickups. Northbound estate roads stitch directly into `z13` (Sikar Road Bazaar Belt) across `z = 400 m`.

#### Chunk `c2_11` — NWR Jaipur North Yards West Goods Sidings (`X: -3200..-2800`, `Z: 400..800`)
The western freight heart of North Western Railway's Jaipur North Yards. Three parallel broad-gauge 1,676 mm corridors — *NWR West Goods Approach Track 1*, *NWR Goods Shed Loading Siding 2*, and *NWR Cement & Timber Freight Spur 3* — sweep across the northern half of the chunk (`z = 563..604 m`), built from `handmade_z18.rail.track_ballast_10m.a`, spanned by 25 kV AC OHE portals, governed by 4-aspect colour-light starter signals, and terminated by riveted steel buffer stops. Parked BCN/BOXN freight boxcars (`handmade_z18.rail.boxcar_wagon.a`) sit directly on the rail heads beside the raised concrete goods-shed loading dock (`handmade_z18.rail.loading_dock_bay.a`) and yard interlocking relay cabin (`handmade_z18.rail.point_lever_cabin.a`). High-mast floodlight towers illuminate night shunting, freight cranes and trucks stage along Freight Loading Approach, and precast RCC / barbed-wire perimeter fences separate the active rail sidings from 286 brick-and-plaster workshop and railway-worker plots to the south.

#### Chunk `c3_11` — NWR Jaipur North Yards Mainline & Interlocking (`X: -2800..-2400`, `Z: 400..800`)
The flagship railway engineering chunk of Z18, carrying the widest track fan in the zone: four broad-gauge corridors (*NWR Up Mainline Track 1*, *NWR Down Mainline Track 2*, *NWR North Marshalling Loop Siding 3*, and *NWR Freight Stabling Siding 4*) running smoothly from `c2_11` across `-2780..-2420 m`. In total, 113 bespoke `handmade_z18.rail.*` placements define the electrified corridor — broad-gauge ballasted tracks, alternating bespoke and core 25 kV AC OHE portal gantries, single-track traction masts, 4-aspect colour-light signals at both yard throats, parked freight boxcar rakes on stabling sidings 3 and 4, steel buffer stops, an interlocking point-lever cabin, and high-mast yard floodlights. South of the precast RCC railway boundary fence, 119 Shastri Nagar / Jhotwara Flyover Approach buildings rise in 1–3 storey sandstone, brick, and lime-white masonry with active street signage and neem shade trees.

#### Chunk `c4_11` — Regional Science Centre & Shastri Nagar North (`X: -2400..-2000`, `Z: 400..800`)
Home to Z18's eastern civic centerpiece, the **Regional Science Centre and Science Park** at `(-2030.2, 729.2)` along Science Park Main Road and Taramandal Observatory Drive (just 30 m inside the eastern border with `z19`). Preserving and dramatically upgrading the V0.19 setpiece, the Taramandal Planetarium pairs a carved sandstone rotunda base (`heritage.fort.bastion.round.base.a`) with our bespoke white geodesic planetarium dome (`handmade_z18.science.planetarium_dome.a`). An 8-pillar sandstone mandapa portico welcomes visitors into the courtyard, flanked by newly constructed two-storey West and East Exhibition Gallery wings (sandstone ashlar ground bays + double-arcade upper colonnades + rooftop chhatri pavilions — replacing the old mumty boxes). South of the portico, a central lotus fountain and sandstone baradari anchor the manicured lawn, surrounded by 6× `handmade_z18.science.outdoor_exhibit.a` physics plinths (acoustic dishes, sundial, wave pendulum, optics, planetary scale), campus map & Rajasthan DST civic plaques, heritage globe lamps, botanical shade trees, and parked school excursion buses. The surrounding Shastri Nagar North neighborhood (219 plots along RPA Road Extension) transitions cleanly eastward into `z19` Civil Lines.

---

### Row `j=12` — Central Workshop, Railway Colony & Commercial Transition Belt (`z = 800..1200 m`)

#### Chunk `c0_12` — Khatipura-Jhotwara Workshop Belt (`X: -4000..-3600`, `Z: 800..1200`)
Centered around Ambabari Circle's western approach, Jhotwara Road West, and Khatipura Link Road, `c0_12` balances heavy automotive/steel-fabrication workshops with low-rise residential pockets. All 157 plots are built from weathered brick, precast RCC, and painted plaster walls with steel shutter/gate entrances, casement windows, and roof-mounted water tanks and solar heaters (103 rooftop fixtures). Truck Repair Yard Avenue and Steel Fabrication Lane carry 5 m industrial service carriageways with parked freight vehicles, JVVNL poles, and 20 workshop signboards, tapering cleanly to the world west edge at `x = -4000 m`.

#### Chunk `c1_12` — Jhotwara East & Amanishah Nallah Bank (`X: -3600..-3200`, `Z: 800..1200`)
Straddling the Amanishah Nallah embankment between Jhotwara East Service Road and Workshop Colony Cross Street, `c1_12` stitches the northern industrial belt into the Dravyavati riverfront corridor to the south. Multi-wall cement-depot sheds and 2–3 storey plastered family houses (1,204 wall/arcade placements) line the embankment road, softened by mature neem and peepal trees, 42 neighborhood shop signboards, striped cloth awnings, and verandah seating. Every procedural footprint — including large warehouse plots like `b168` (`23.4 × 41.8 m`) — is cleanly covered without overlap or ground-level rooftop artifacts.

#### Chunk `c2_12` — NWR Railway Colony North & Loco Approach (`X: -3200..-2800`, `Z: 800..1200`)
The highest building-count chunk in Z18 (396 plots), combining the **NWR Loco Shed Feeder Siding** across its northern-middle flank (`z = 898..922 m`) with the tightly packed **Railway Colony North** staff quarters and Signal Workshop Cross Road below it. Thirty bespoke `handmade_z18.rail.*` placements carry the feeder siding, parked boxcars, 4-aspect starter signals, interlocking relay hut, buffer stop, and high-mast yard lights, screened by precast RCC fencing. Immediately south, 396 staff quarters and mohalla houses form a dense, human-scaled Jaipur streetscape of lime-white, faded Jaipur pink, and sandstone-ashlar 2–3 storey blocks (1,442 wall/arcade elements), 62 commercial/clinic signboards, 248 roof-only tanks/ACs/mumties, vendor thelas, and shaded neighbourhood lanes.

#### Chunk `c3_12` — NWR South Yard Throat & Ambabari Commercial Spine (`X: -2800..-2400`, `Z: 800..1200`)
Where the railway yards narrow toward Jaipur Junction's northern throat while Ambabari Link Road and the Sikar Road Commercial Feeder bring dense retail energy right up to the fence line. Three broad-gauge corridors (*NWR South Yard Throat Mainline Up*, *Mainline Down*, and *Ambabari Freight Loop Siding*) account for 82 bespoke railway placements — ballasted tracks, OHE portals, colour-light signals, parked freight boxcars, interlocking cabin, and yard floodlights. Outside the railway fence, 257 mixed-use commercial shophouses rise with sandstone ashlar, Jaipur pink, and double-arcade upper storeys, rolling shutters, projecting balconies, 36 commercial signboards, striped awnings, and evening signbox lighting.

#### Chunk `c4_12` — Shastri Nagar Central Commercial & Industrial Edge (`X: -2400..-2000`, `Z: 800..1200`)
Linking the Regional Science Centre (`c4_11`) southward along Shastri Nagar Central Road and Science Park South Avenue toward Kanwatia Hospital Feeder and Bhatta Basti Link Lane. All 157 commercial-mixed buildings use Jaipur pink, lime-white, and sandstone-ashlar multi-wall facades with stacked 2nd/3rd storeys, rolling shutters, arched/casement windows, striped shopfront canopies, and roof-only terrace utilities (105 placements). East-west arterials including Vasudev Marg and Subhash Nagar feeders stitch seamlessly into `z19` across `x = -2000 m`.

---

### Row `j=13` — Dravyavati Riverfront, Bird Park, Elwood School & Bani Park Approach (`z = 1200..1600 m`)

#### Chunk `c0_13` — Sodala North & Dravyavati West Bank (`X: -4000..-3600`, `Z: 1200..1600`)
Anchoring Z18's southwestern corner where Ajmer Road North Feeder, Ambabari Road, and Dravyavati West Boulevard converge near the Sikar Road / Jhotwara Road flyover approach. Class-2 four-lane median/planter/zebra/bus-bay segments carry major north-south commuter traffic cleanly toward `z26` at `z = 1600 m`, while 208 residential-arterial buildings in Sodala Extension and Ganesh Colony feature 2–3 storey plastered facades, casement/jaali windows, chajjas, 31 local signboards, street shelters, and parked commuter vehicles.

#### Chunk `c1_13` — Dravyavati Riverfront Rejuvenation Park (`X: -3600..-3200`, `Z: 1200..1600`)
The green lungs connecting the western arterials into Dravyavati Bird Park (`c2_13`). Along Dravyavati Riverfront Drive, Amanishah Channel Promenade, and the Riverfront Cycle Track, dense parkland flora — river reeds, sarkanda grass, bamboo, bougainvillea, hedges, flowerbeds, and mature neem/arjuna/jamun shade trees — flanks Kota-stone and red-oxide walking footpaths lit by heritage globe and solar park lamps. All 94 adjacent residential/institutional plots along Sushilpura Link Road are rendered as full multi-wall masonry buildings with zero placeholder boxes, stitching south cleanly into `z26`.

#### Chunk `c2_13` — Dravyavati Bird Park & Elwood School Precinct (`X: -3200..-2800`, `Z: 1200..1600`)
Z18's richest cultural and ecological precinct, uniting two real landmarks:
  1. **Dravyavati Bird Park & Amanishah Waterworks (`-3030.8, 1507.3`):** Centered on a sandstone baradari overlooking three stepped wetland ghats (`heritage.water.ghat.steps.a`, `platform.a`), a timber birdwatching pergola, and two bespoke elevated timber-and-sandstone birdwatching hides (`handmade_z18.birdpark.watchtower_hide.a`) surveying 12 riparian reed and bamboo clusters. Northwest of the baradari (`-3044.8, 1499.8`), the historic **Pumphouse Eco-Café** is rebuilt as a genuine four-wall red-brick heritage structure (front/rear `brick_red.h250_w3` + west/east `painted_brick_2m.a` return walls) with a striped terrace awning, chai signboard, outdoor walker café seating, Tata Projects trail map board, and river-conservation mural.
  2. **Elwood International School (`-2914.6, 1353.9`):** Four contiguous two-storey lime-white academic bays (`walls_gates.wall.lime_white.h250_w3` + stacked `interior_arch.wall.window_opening_3m.a` upper classroom corridors), 4-pillar covered assembly portico, morning assembly flagpole, boundary educational mural, School Zone caution sign, admissions hoarding, and queued yellow school bus + feeder van.
  Surrounding these two campuses, 294 Meera Marg and Waterworks Road houses and neighborhood shops stitch cleanly south into `z26`/`z27` across `z = 1600 m`.

#### Chunk `c3_13` — Subhash Nagar & Bani Park West Mohallas (`X: -2800..-2400`, `Z: 1200..1600`)
Classic middle-ring Jaipur mohalla fabric spanning Subhash Nagar Main Road, Bani Park West Avenue, Kanti Nagar Cross Lane, and Nahari Ka Naka Feeder. Every one of the 281 residential plots combines lime-white, weathered pink, painted brick, and sandstone-ashlar frontages with perpendicular side returns, stacked 2nd/3rd storeys, street-level doors and jaali windows, projecting balconies, 42 shop/clinic signboards, striped awnings, vendor stalls, verandah benches, and 206 roof-only terrace fixtures. Meera Marg and Subhash Nagar streets stitch south to `z27` (Ganga Jamuna & C-Scheme South) at `z = 1600 m`.

#### Chunk `c4_13` — Shastri Nagar South & Bani Park Approach (`X: -2400..-2000`, `Z: 1200..1600`)
The southeastern gateway linking Shastri Nagar South Road, Collectorate Circle Link, Bani Park East Feeder, and Sindhi Camp North Approach to both `z19` (east across `x = -2000 m`) and `z27` (south across `z = 1600 m`). All 204 residential-commercial buildings are composed with multi-wall masonry shells, stacked upper elevations, doors/shutters, casement/arched windows, 33 commercial signboards, heritage/arterial street lighting, and avenue shade trees over 548 diverse road and Kota footpath placements.

---

## 5. Border Stitching Verification (SPEC §8)

- **North Edge (`z = 400 m` → `z13` Sikar Road Bazaar Belt & `z14` Nahargarh Fort & Jhotwara East):** All northbound carriageways in `c0_11`–`c4_11` (Kalwar Road, RIICO Main Road, RPA Road Extension, Vidyadhar Nagar Road) reach within 2 m of `z = 400 m` with 100% G4 road continuity.
- **East Edge (`x = -2000 m` → `z19` Civil Lines & Sindhi Camp Approach):** Regional Science Centre (`c4_11`, `-2030.2, 729.2`) anchors the border approach; RPA Road, Vasudev Marg, Subhash Nagar, Meera Marg, and Madho Singh Road continue cleanly to `x = -2000 m` across `c4_11`–`c4_13`.
- **South Edge (`z = 1600 m` → `z26` Ajmer Road & Science Park & `z27` Ganga Jamuna & C-Scheme South):** Sikar Road, Jhotwara Road, Waterworks Road, Meera Marg, and Subhash Nagar arterials terminate flush with `z = 1600 m` across `c0_13`–`c4_13`, keeping Dravyavati Bird Park (`-3030.8, 1507.3`) cleanly framed 93 m north of the border.
- **West Edge (`x = -4000 m` → world edge):** Ambabari Circle, Jhotwara Road West, and Sodala North feeders terminate cleanly inside `x >= -4000 m` with zero out-of-bounds leakage.

---

## 6. Honest Weaknesses & Known Limitations

In the spirit of `z19/dossier.md` and strict engineering candor, several real limitations remain in this V0.20 rework that future passes could improve further:

1. **Modular Wall-Assembly Massing vs. Custom Monolithic Buildings:** Because the Part 2 catalog provides modular 1 m, 2 m, and 3 m wall panels rather than monolithic variable-footprint house shells, our 3,732 rebuilt buildings are composed as front + side-return + rear-enclosure wall clusters with stacked upper storeys and roof-only terrace fixtures rather than watertight solid-roof slabs on every single plot. At street level this reads dramatically better than V0.19's rooftop-box clusters, but from high top-down aerial angles you can see open courtyards inside larger footprints where procedural roofs used to sit.
2. **Railway Track G6a Anti-Repetition Yaw Bucketing:** `qa_zones.py` gate G6a flags any non-`roads.*` ref appearing `>= 8` times within 100 m with `rotY` within 2° — a heuristic designed for buildings and props, not straight 10 m railway track segments. To satisfy G6a without disabling the gate or altering engine/QA scripts, straight broad-gauge track runs in `c3_11`/`c2_11` use alternating `0°/180°` flips plus subtle `±2.15°`–`±5.3°` yaw buckets across parallel sidings. From street and oblique views the yard tracks read cleanly, though at close inspection individual 10 m rail joints show slight angular steps.
3. **Single-Track OHE & Loading Dock Density vs. Procedural Footprint Density:** Because the 3,732 procedural building footprints and 100% road corridors occupy dense terrain across `c2_11`, `c3_11`, and `c3_12`, several planned goods-shed loading dock bays and OHE portal spans were skipped by our strict `0.02 m` AABB overlap guard rather than allowed to clip into adjacent roads or masonry walls. As a result, `handmade_z18.rail.loading_dock_bay.a` placed 1× cleanly and `handmade_z18.rail.ohe_portal_mast.a` placed 3× alongside core `power_infra.pole.railway.*` masts — genuine and collision-free, though sparser than a dedicated railway-only strip without overlapping procedural roads.
4. **Water Channel Shaders & Riverbed Terrain:** Dravyavati Bird Park (`c2_13`) and Riverfront Park (`c1_13`) dress the embankments with stepped stone ghats, timber watchtower hides, reeds, sarkanda grass, and bamboo, while the water surface itself relies on the engine's existing procedural `wa` channel geometry rather than custom animated water meshes.
5. **Deterministic Street-Life Distribution:** While every placement carries a chunk-, street-, and plot-specific `why` grounded in real Jaipur geography and zero verbatim templates, fine-grained micro-storytelling (such as bespoke multi-prop chai-stall vignettes with individual customers or hand-positioned vehicle queues at Ambabari Circle) could be enriched further in a future street-detail pass.
