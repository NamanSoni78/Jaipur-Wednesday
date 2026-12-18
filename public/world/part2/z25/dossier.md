# Zone Z25 Dossier — Southeast Core, Galtaji & Bapu Nagar (GTA-6 3D Architectural Edition)

**Zone ID:** `z25` (`public/world/part2/z25/`) · **Chunks:** 21 (`c17_13`–`c19_19`, 3.36 km²)
**Ground Truth:** 9,594 real OSM/Overture building footprints, 24 named roads, 7 real Jaipur landmarks.
**Research Reference:** See `public/world/part2/z25/notes.md` for neighborhood history, Galtaji sacred kund architecture, Galwar Bagh monkey habitat, and Theme Bible District 1–4 palette transitions.
**Custom Recipes:** `public/assets/objects/catalog/handmade_z25/` (Galtaji rhesus macaque, gray langur, sacred emerald-olive Galta Kund water basin, hilltop Surya Mandir pavilion).

---

## c17_13 — Surajpol Bazaar Road, Galta Road & Shri Shwet Siddhi Vinayak Mandir

**Urban Grain & 3D Architectural Upgrade (2,825 placements; +1,297 over v1):** Dense eastern Old City transitional bazaar fabric (`x ∈ [2800, 3200]`, `z ∈ [1200, 1600]`, elev 58.7–73.2 m) linking Surajpol Gate and the **Jaipur Metro Pink Line** approach toward Galta Gate. Single-slab v1 frontages along **Sujrapol Bazaar Road** and **Galta Road** have been rebuilt into solid 3D multi-wall shop-houses with 439 perpendicular side return walls, 152 stacked 2nd/3rd-storey upper facade panels (`walls_gates.wall.pink_fresh/pink_weathered/pink_peeling/lime_white`, `interior_arch.wall.window_opening_3m.a`), 89 scalloped merlon and sandstone jaali rooftop parapets (`rooftop.parapet.merlon.scalloped_2m`, `jaali.sandstone_2m`), 83 bazaar and bangladar jharokhas (`stairs_balconies.jharokhas.*`), 82 dentil/cusped chajjas (`stairs_balconies.chajjas.*`), and 39 cantilevered/lived-in balconies (`stairs_balconies.balconies.*`). Rooftops carry 138 terrace-life props—Sintex 500–1000L water tanks, desert air coolers, pickle jars, and saree drying lines—while 47 monsoon weathering decals (`theme.overlay.damp.rising`, `drip.rain`, `peel.edge`, `moss.corner`) sit 0.25 m proud of plaster faces.

**Landmark — Shri Shwet Siddhi Vinayak Mandir (`2850.7, 1380.4`):** Anchored on the Surajpol Bazaar Road / Galta Road edge by its pink-sandstone shikhara (`heritage.temple.shikhara.medium.a`), four-pillar darshan mandapa, and grand entrance torana, now enriched with carved brass sanctum doors (`doors.panel.carved.temple_brass_double`), flanking sandstone cusped colonnade arches, interior devotional altar pieces (brass aarti thali, coconut kalash, agarbatti stand, crimson temple parda, marigold toran, standing brass diyas), heritage lantern posts, and outside garland and coconut vendor carts beneath the courtyard peepal.

**Street-Level Shop Interiors, Bazaar Life & Power Infrastructure:** Ground-floor bazaar frontages now open into 88 visible shop interiors (teak counters, galla cash boxes, glass display cases, brassware tables, carpet roll racks, grain bori piles, cloth bolts, and colddrink crates) lit by 38 cool 6000K overhead tube fixtures (`lights.shop.tube.single.a`, `awning.strip.cool.a`). Outside, 42 striped shop awnings, shamianas, and Hindi/English trade signboards shelter vegetable rehris, chai tapris, flower carts, tailor machines, cycle pumps, and parked scooters/autos, strung beneath 11 PCC distribution poles and 9 twisted ABC overhead wire spans (`power_infra.pole.pcc.*`, `power_infra.wire.abc_twisted.*`).

**Road Network & Border Stitching:** Preserves `99.9%` G2 building coverage (845/846 footprints) and `100.0%` G4 road coverage (556/556 samples across 74 polylines) with western border stitching along `x = 2800` (`z22`), northern lane stitching at `z = 1200` (`z17`), and clean interior AABB margins along `x = 3200` and `z = 1600`.

## c18_13 — Galta Road Corridor, Hera English School & Milieu Field High School

**Corridor Transformation & 3D Volume Composition (2,165 placements; +1,211 over v1):** Transitional institutional and Paharganj foothill belt (`x ∈ [3200, 3600]`, `z ∈ [1200, 1600]`, elev 64.1–79.5 m) carrying **Galta Road** eastward from Surajpol's tight bazaar blocks toward Galta Gate and Mohanbadi. Arterial residences and commercial plots along Galta Road now read as enclosed 3D blocks through 364 perpendicular lime-white, painted-brick, and sandstone return walls, 137 stacked 2nd/3rd-storey classroom and residential storeys, 70 sloped-coping and concrete/terracotta jaali parapets, 81 upper-storey jharokhas, 67 RCC/heritage chajjas, 41 cantilevered balconies, 124 rooftop water tanks/coolers/drying rigs, 10 carved doorways and rolling shutters, and 62 weathering overlays (`theme.overlay.*`) mounted 0.25 m clear of exterior plaster.

**Institutional Landmarks — Hera English School (`3208.4, 1443.6`) & Milieu Field High School (`3478.6, 1263.4`):** Both walled school campuses have been expanded with 41 new multi-piece architectural and courtyard placements: enclosed 2-storey plastered classroom perimeter wings (`walls_gates.wall.lime_white.h250_w3`, `pink_fresh.h250_w3`, stacked `interior_arch.wall.window_opening_3m.a`), rooftop terrace parapets, monsoon damp/drip patina on boundary facades, cast-iron courtyard seating benches, twin entrance gate globe lamps, mature playground neem shade, and outside-the-gate stationery/book stalls, bicycle pump stands, and parent-wait chai tapris complementing the parked school vans and drop-off autos.

**Galta Road Commercial Bays & Overhead Utilities:** Seventy-seven ground-floor shop interiors illuminated by 39 cool-white 6000K tube lights line the Galta Road approach, paired with 39 striped retractable awnings and trade boards (kirana, medical, tailor, sweets, dairy) and 32 roadside carts, service stands, and parked two-wheelers/CNG autos. Fourteen PCC utility poles and 13 pole-anchored twisted wire spans carry overhead power along the corridor.

**Road Network & Border Stitching:** Maintains `97.2%` G2 coverage (282/290 footprints) and `100.0%` G4 road coverage (557/557 samples across 70 polylines), keeping all new 3D architectural additions strictly inside the `[3201, 3599] × [1201, 1599]` interior buffer while preserving northern feeder stitches into `z17`.

## c19_13 — Galtaji Temple 7-Kund Sanctuary, Aravalli Gorge & Hilltop Surya Mandir

**Sanctuary Gorge & Foothill Composition (2,266 placements; +1,169 over v1):** Eastern Aravalli quartzite escarpment (`x ∈ [3600, 4000]`, `z ∈ [1200, 1600]`, elev 74.6–147.9 m) where **Galta Road**, **Jamwa Ramgarh Road**, and **Keerti Path** terminate at the sacred ravine of **Galtaji Temple** (*Galwar Bagh*). Foothill sandstone and plaster dwellings west of `x = 3790` gain full 3D massing with 322 perpendicular ashlar and weathered-pink return walls, 113 stacked upper storeys, 69 sandstone jaali and scalloped parapets, 85 rooftop tanks/coolers/terrace props, 63 jharokhas, 53 chajjas, 20 balconies, 33 weathering overlays, 68 bazaar shop interiors with 36 cool tube lights, 41 roadside carts/vehicles, and 19 PCC power poles with 19 overhead twisted wire spans along Jamwa Ramgarh Road and the Galta approach.

**Hero Landmark — Multi-Tier 7-Kund Galtaji Sanctuary (`3804.9, 1380.4` climbing east to `3905, 1380`):** Expanded into a full terraced pilgrimage ravine encompassing **Lower Galta Kund**, **Janana Kund**, **Ram Kund**, **Gopal Kund**, **Sita Kund**, **Surya Kund**, and **Upper Rishi Kund**. At the western pilgrim forecourt (`x = 3785–3806`), marigold garland carts, coconut and roasted-chana prasad stalls, saffron shade shamianas, rest benches, marigold torans, and warm 3000K chhatri/twin-lantern posts welcome devotees approaching the grand torana and Gau-Mukh spring spout. Climbing east, 24 stepped sandstone ghat and crisscrossing baoli galleries (`heritage.water.ghat.steps.*`, `baoli.steps.criss.a`, `kund.wall.a`, `jalmahal.balustrade.a`) are flanked by 13 pink/red sandstone cusped colonnades (`heritage.arch.cusped.*`, `heritage.haveli.court.arcade.a`) crowned by 13 carved jharokhas, bangladar chajjas, and rooftop chhatris (`heritage.chhatri.rooftop.*`), 6 ghat shrines, 6 carved brass temple doors (`doors.panel.carved.temple_brass_double`), and 25 interior devotional setups (`decor.mandir.*`, `decor.devotional.*`, `lights.festive.diya.*`, `decor.hanging.temple_parda`), framed by 48 Aravalli quartzite crag boulders and sacred peepal/neem groves.

**Hilltop Surya Mandir (`3910–3950, 1340–1410`):** Crowning the upper eastern gorge slope above the 7-kund terraces sits a complete 31-piece west-facing **Surya Mandir** shrine pavilion: pink-sandstone shikhara (`heritage.temple.shikhara.medium.a`), four-pillar darshan mandapa, brass sanctum double door, sandstone torana, dhwaja and deep stambhas, teak bell frame, stepped ceremonial approach stairs, flanking baradari and octagonal jali lookout chhatris (`heritage.chhatri.baradari.a`, `dome4.b`, `jali.oct.a`), cusped terrace arcades with bangladar rooflines, interior Surya altar with brass aarti thali, kalash, loban burner, temple parda, and standing diyas, plus warm 3000K hilltop lanterns.

**Road Network & Border Stitching:** Preserves `99.7%` G2 coverage (324/325 footprints) and `100.0%` G4 road coverage (609/609 samples across 86 polylines), stitching **Jamwa Ramgarh Road** cleanly into `z17` at `z = 1200` while maintaining strict interior clearance along `x = 3600`, `x = 4000`, and `z = 1600`.

## c17_14 — Surajpol South, Paharganj & Jaipur Metro Pink Line Fringe

Carrying the densest historic urban grain anywhere in Zone Z25, `c17_14` packs 1,321 procedural plots (1,316 covered, 99.62%) into tight party-wall mohalla clusters anchored along the western `x = 2800` Surajpol South threshold and bisected by the Jaipur Metro Pink Line corridor. Every crossing into `z22` stitches flush at the boundary, while internal carriageways step through worn 4 m walled-city lanes (`roads.seg.walled_4m_10m_worn`, `roads.seg.walled_4m_10m_pink_kerb`, `roads.seg.1l_10m_patched`) for 100.0% road sample coverage (475/475 points, worst gap <= 7.1 m).

In the v2 architectural pass (expanding the tile from 1,845 to **3,260 placements**, **+1,415 added**), flat facade planes were converted into genuine multi-piece 3D mohalla massing:
- **Volumetric Envelope & Multi-Storey Massing:** Two hundred and two perpendicular side return walls now close off exposed gable flanks, while 185 upper-storey `walls_gates` bays rise via declared vertical stacks to articulate the uneven 2–3 floor skyline around Surajpol South. Forty-one carved wooden pol doorways, 39 recessed and projecting jharokhas, 49 overhanging stone chajjas, and 31 narrow cantilevered balconies (`stairs_balconies.*`) break up street elevations so lanes read in real relief rather than flat planes.
- **Lived-In Terraces & Roofline Clutter:** Above the cornices, 162 rooftop parapet runs (`rooftop.parapet.*`) edge the flat chhats, crowned by 14 stairhead mumties, 94 elevated Sintex water tanks and evaporative coolers, and 95 domestic terrace props (`rooftop.life.*` clotheslines, drying racks, and seating) seated directly on roof slabs via `sits_on`.
- **25-Year Masonry Patina:** Eighty-two standalone aging decals (`theme.overlay.damp.rising`, `theme.overlay.peel.edge`, `theme.overlay.drip.rain`, `theme.overlay.efflorescence.salt`) sit 0.25 m proud of faded Jaipur Pink, chuna lime, and sandstone walls to record decades of monsoon runoff and rising capillary salts.
- **Metro-Fringe Shops & Galli Micro-Life:** Ground-floor frontage along the Metro fringe and inner Paharganj alleys opens into 55 recessed kirana and workshop interiors (`market.shop.*`), 91 stacked goods displays (`market.display.*`, `market.goods.*`), 29 warm interior shop lights (`lights.shop.*`), 16 striped awnings (`market.struct.*`), and 12 projecting tailor/trade blade signs. Street vignettes layer 63 mobile trade carts (vegetable and fruit bicycle rehris, sewing-machine tailor stations, puncture compressors, charcoal ironing carts, and mochi kits), 16 chai tapris with 8 benches, 25 informal stone/wood street benches, 37 parked scooters, bicycles, and autos, 14 corner Hanuman/Shiva shrines accented by 10 brass diyas under gnarled neem shade, and 22 PCC utility poles strung with 22 twisted overhead wire spans.
- **Preserved Clearances (5 v1 demolitions):** Five tiny sub-5 m slivers (`b90`, `b402`, `b481`, `b1014`, `b1114`) at constricted junction corners remain intentionally open as turning pockets and pedestrian pinch reliefs.

## c17_15 — Rasta Balaji Ki Kothi & Old-Quarter Residential-Retail Lanes

Stretching east from `x = 2800`, Rasta Balaji Ki Kothi operates as the spine of a busy neighbourhood bazaar serving 786 densely terraced plots (785 covered, 99.87%). All twelve western border crossings—anchored by `rd12`—link cleanly at the `z22` seam, achieving 532/532 (100.0%) road coverage across main retail lanes and blind residential dead-ends.

The v2 upgrade elevates `c17_15` from 1,351 to **2,600 placements** (**+1,249 added**), turning Rasta Balaji Ki Kothi from a painted frontage strip into a layered, three-dimensional old-city high street:
- **Bazaar-Over-Housing Depth:** One hundred and sixty-five perpendicular side returns box in corner shops and recessed gali entries, paired with 101 declared second- and third-floor wall bays that step up behind the commercial awnings. Street facades gain 38 carved timber doors, 39 carved jharokha bays, 27 sandstone chajjas, and 33 cantilevered balconies looking directly over the market carriageway.
- **Active Roofscapes:** One hundred and twenty-five parapet segments frame the upper terraces, populated with 12 stair mumties, 71 rooftop water tanks and desert coolers, and 100 domestic clothesline and rooftop-living assemblies resting cleanly on their parent slabs.
- **Open-Front Kirana Interiors & Street Commerce:** Rather than blank shutters, Rasta Balaji Ki Kothi now exposes 56 walkable ground-floor shop interiors stocked with 112 market display racks and bulk-goods piles, illuminated by 44 interior bazaar fixtures and shaded by 28 striped canvas awnings plus 14 projecting tailor and shop blade signs. Seventy-five roadside service vignettes—spanning bicycle vegetable rehris, tailor sewing stations, cycle-pump puncture stands, charcoal ironing tables, and cobblers—weave between 16 steaming chai tapris (with 14 seating benches), 26 additional lane-side benches, and 35 parked two-wheelers and autos.
- **Shrines, Wiring & Weathering:** Fourteen pocket Hanuman and Shiva shrines tucked near 4 newly added neem trees glow with 12 brass diyas; 17 utility poles carry 17 overhead wire runs plus a corner power bundle; and 53 proud-mounted aging overlays (`damp.rising`, `peel.edge`, `drip.rain`, `efflorescence.salt`) weather the salmon plaster and ochre limewash across the corridor.
- **Junction Relief (1 v1 demolition):** Plot `b204` at a cramped western feeder throat remains cleared so delivery autos can pivot off Rasta Balaji Ki Kothi without clipping masonry.

## c18_14 — Paharganj East & Aravalli Foothill Corridor

Beyond `x = 3200`, the tight walled-city geometry of Paharganj loosens toward the stony Aravalli foothill skirt alongside the eastern reach of the Jaipur Metro Pink Line. Seventy-nine road polylines (647/647 samples, 100.0% covered) thread between 480 mixed residential-and-workshop footprints (478 covered, 99.58%) where paved lanes transition into dusty gravel verges.

Upgrading `c18_14` from 1,075 to **2,065 placements** (**+990 added**) brings full 3D architectural articulation to this transitional brick-and-quartzite quarter:
- **Stepped Foothill Architecture:** Eighty-eight side return walls turn flat kiln-brick and rubble-stone elevations into enclosed volumes, reinforced by 114 upper-storey stacked bays that echo the organic vertical additions typical of foothill housing. Nineteen carved wooden entries, 25 jharokhas, 38 deep rain-shedding chajjas, and 27 narrow cantilevered balconies punctuate the uneven terrace heights.
- **Terrace Utility & Parapet Lines:** Eighty-nine rooftop parapet lengths border slabs topped by 25 raw-brick and tin-roofed mumties, 63 elevated water tanks and coolers, and 57 clothesline and terrace-life groupings grounded via `sits_on`.
- **Commuter-Fringe Commerce & Utility Spines:** Along the Metro Pink Line approach and auto-stand corners, 51 open-front shop interiors and 112 retail goods displays operate beneath 18 striped awnings, 26 glowing shop lamps, and 8 projecting trade signs. Fifty-nine mobile service setups (fruit/veg rehris, puncture compressors, ironing carts, tailors, and mochi benches), 12 chai stalls with 7 benches, 14 roadside benches, and 41 parked green/dusty CNG autos, commuter motorcycles, and bicycles animate the dusty verges. Ten neighbourhood shrines with 6 brass diyas mark lane forks beneath 16 utility poles, 16 overhead wire spans, and 6 tangled alley power bundles, while 43 proud-offset weathering decals etch damp and efflorescence onto exposed brick and patched lime walls.
- **Slope-Lane Clearances (2 v1 demolitions):** Footprints `b141` (`3491.1, 1906.5`) and `b181` (`3314.5, 1888.3`) remain omitted where narrow foothill bends leave no room for safe auto-rickshaw clearance.

## c18_15 — Inner-East Residential Lanes (Paharganj–Transport Nagar North)

Tucked between eastern Paharganj and the northern Transport Nagar highway apron, `c18_15` gathers 491 working- and middle-class family plots (491/491 covered, 100.00%, zero demolitions) along 50 unnamed residential lanes (430/430 road samples, 100.0%). Concrete slab extensions, chuna-washed brick, and practical courtyard compounds replace the formal pink sandstone trim of the old walled edge.

The v2 refinement raises `c18_15` from 962 to **1,947 placements** (**+985 added**), completing the transformation into a dense, navigable 3D mohalla:
- **Complete 3D Housing Blocks:** Ninety-three perpendicular return walls anchor building corners, while 147 declared upper-storey wall bays build out genuine two- and three-floor residential massing across the inner lanes. Facades acquire 21 wooden doors, 23 jharokha openings, 29 weather chajjas, and 26 cantilevered balconies overlooking narrow courtyard alleys.
- **Domestic Rooftop Skyline:** One hundred and one rooftop parapets enclose flat concrete terraces fitted with 23 stair mumties, 55 overhead water tanks and coolers, and 67 clothesline and family-terrace groupings cleanly seated atop their supporting roofs.
- **Neighbourhood Lanes, Kiranas & Everyday Trades:** Fifty-one recessed neighbourhood kirana and dairy interiors showcase 85 display racks and goods stacks lit by 12 shop fixtures, shaded by 10 striped awnings and marked with 10 projecting tailor and shop signs. Sixty-one everyday service vignettes—vegetable and fruit rehris, bicycle repair pumps, ironing tables, sewing stations, and cobbler stools—sit alongside 12 corner chai tapris (10 benches), 21 lane-side benches, and 31 parked scooters, bicycles, and autos. Ten pocket shrines with 6 brass diyas nestle beside 4 added neem canopies, framed by 16 utility poles, 16 overhead wire runs, 2 alley wire bundles, and 43 masonry aging overlays positioned 0.25 m clear of lime-washed and precast walls.

# Jaipur Zone Z25 — Cluster C Dossier (`c19_14`, `c19_15`, `c19_16`) — GTA-6 Architectural Upgrade (v2)

## Cluster Overview & Spatial Context
Cluster C anchors the **southeastern Aravalli foothill spine and Transport Nagar highway corridor** of Zone Z25 (`x ∈ [3600, 4000]`, `z ∈ [1600, 2800]`), stepping southward across three distinct urban-to-escarpment transects:
- **`c19_14` (North — Foothill Heritage & Jamwa Ramgarh Approach, `z ∈ [1600, 2000]`)**: Limestone-washed and pink-plaster residential lanes along Jamwa Ramgarh Road and the Jaipur Metro Pink Line corridor, stepping up into dry quartzite Aravalli slopes (`75–95 m`) dotted with wayside shrines and kikar scrub.
- **`c19_15` (Mid — Dense Foothill Colony & Arterial Seam, `z ∈ [2000, 2400]`)**: High-density working-class residential terraces (653 footprints) knitted along Jamwa Ramgarh Road, transitioning from lime/brick-plaster lanes into precast RCC infill and rocky eastern foothill outcrops.
- **`c19_16` (South — Theme District 4 Highway Commercial/Industrial & Flyover Approach, `z ∈ [2400, 2800]`)**: Heavy highway logistics, corrugated mechanic workshops, roadside truck dhabas, overhead 11kV/LT JVVNL distribution feeders, and the eastern approaches of **Jamwa Ramgarh Road Flyover** and **Transport Nagar Flyover**, backed by rugged Aravalli ridge slopes.

Across Cluster C, the v2 upgrade added **+3,234** hand-tuned architectural, utility, weathering, street-life, and landscape placements (`4,446 → 7,680` total placements) with **zero G1/G3a/G3b/G3c/G3d/G6 errors or warnings** (including zero cross-chunk overlaps against neighbors `c18_14`, `c18_15`, `c18_16`, `c19_13`, and `c19_17`) and **100.0% G4 road coverage** across all three chunks.

---

## Chunk-by-Chunk Architectural & Environmental Upgrade

### 1. `c19_14` — Northern Foothill Colony & Jamwa Ramgarh Road (`1,297 → 2,221`, **+924**)
- **Galtaji South Foothill 3D Massing (`+328` sandstone-and-lime wings)**:
  - **232** perpendicular side return walls (`lime_white`, `pink_weathered`, `pink_peeling`, `brick_painted` along the western colony; `stone_rubble` and `brick_red` on eastern foothill terraces) turn flat v1 street-front strips into enclosed 3D building volumes.
  - **51** stacked upper-storey `walls_gates` bays on single-storey bases and **45** second-floor side-return stacks create staggered roof heights along Jamwa Ramgarh Road and side gullies.
- **Jamwa Ramgarh North Terrace Parapets & Chajjas (`+276` roof fixtures)**:
  - **77** rooftop parapets and brick/sandstone copings, **50** overhead Sintex water tanks and blue drums, **37** solar panel/ETC heater arrays, **43** GI/fiberglass desert coolers, AC units, and DTH dishes, and **33** terrace clothesline rigs (`parapet_bracket`, `bamboo_span`, `tpost_3m`).
  - **22** projecting RCC/corbel/dentil chajjas and **14** upper-floor balconies (`proj.std_240_lotus`, `drying.saree_line_240`, `jharokha_parapet.pink_240`).
- **Ground-Floor Openings & Foothill Patina (`+137`)**:
  - **68** weathered wood/steel residential door frames and **4** commercial rolling shutters along Jamwa Ramgarh Road frontage.
  - **65** heritage monsoon/chuna weathering overlays (`demo.pink_monsoon`, `demo.chuna_moss`, `damp.rising`, `peel.edge`, `drip.rain`, `cracks.hairline`).
- **Pilgrim Approach Utilities & Roadside Auto Stops (`+67` street props)**:
  - **24** JVVNL overhead PCC power poles, alley web wire bundles, and feeder/distribution transformers (`power_infra.*`).
  - **23** roadside dhaba seating, striped shop awnings, and chai tapri vignettes, plus **20** parked CNG autos, cargo autos, Tata Ace vans, and Activa scooters.
- **Galtaji Escarpment Quartzite Boulders & Scrub (`75–95 m`, `+116`)**:
  - **45** weathered quartzite/gneiss boulder outcrops (`boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`), **62** native kikar, dry neem, thorny ber, and prickly-pear scrub clusters, and **9** wayside foothill shrine assemblies (small shrines paired with bell frames, deep stambhs, diya niches, and young peepal trees).

---

### 2. `c19_15` — Dense Mid-Foothill Settlement & Arterial Seam (`1,849 → 3,123`, **+1,274**)
- **Volumetric 3D Massing (`+449` masonry wings & upper bays)**:
  - **307** side return walls blending precast RCC, exposed red brick, mixed-patch masonry, and lime/pink plaster across the 653-building hillside fabric.
  - **106** upper-storey stacked `walls_gates` bays and **36** stacked return wings break up roofline monotony along Jamwa Ramgarh Road and steep cross-lanes.
- **Foothill Mohalla Rooftop Tanks, Coolers & Clotheslines (`+468`)**:
  - **124** parapet copings (`sloped_2m`, `bullnose_2m`, `jaali.concrete_2m`, `broken.rebar_2m`), **88** overhead Sintex tanks and drums, **83** desert coolers/AC units/DTH dishes, **80** terrace clotheslines, and **61** solar water heaters and arrays.
  - **18** overhanging chajjas and **14** projecting balconies overlooking the arterial and foothill lanes.
- **Ground-Floor Openings & Urban Wear (`+208`)**:
  - **100** ground-floor steel/wood doorway frames and **20** commercial rolling shutters (`closed_220`, `half_open_220`, `garage_280`) anchoring the Jamwa Ramgarh Road shopfront strip.
  - **88** weathering overlays (`damp.rising`, `drip.grime`, `peel.edge`, `efflorescence.salt`, `demo.pink_monsoon`, `cracks.hairline`).
- **Corridor Infrastructure & Street Life (`+73`)**:
  - **26** overhead LT/11kV power pole bundles, corner junctions, and distribution transformers (`power_infra.*`).
  - **30** roadside chai tapri, dhaba bench/chair, and weathered bazaar awning props, alongside **17** parked autos, Tata Ace flatbeds, and vintage/modern scooters.
- **Mid-Slope Kikar Groves, Wayside Shrine & Crags (`+76` eastern verge)**:
  - **30** Aravalli crag/angular boulders, **40** kikar/neem/thorny scrub plantings, and **6** wayside foothill shrine and companion placements.

---

### 3. `c19_16` — Theme District 4 Highway Industrial & Transport Nagar Approach (`1,300 → 2,336`, **+1,036**)
- **G4 Road-Shoulder Warning Resolution (`+2`, G4 now 644/644 = 100.0%, 0 warnings)**:
  - Placed `roads.footpath.paver_2x2m` at `(3609.1, 2763.8)` (`d = 0.00 m` from the western Transport Nagar Flyover approach gap; `9.1 m` clear of the `c18_16` border at `x = 3600`).
  - Placed `roads.footpath.kota_2x2m` at `(3667.5, 2791.2)` (`d = 0.00 m` from the southern service-road gap; `8.8 m` clear of the `c19_17` border at `z = 2800`).
  - Both connectors use valid G0 `src: "new"` and zero G3a overlap.
- **Theme District 4 Industrial Weathering & Patina (`+160` overlays)**:
  - Heavy highway grime and industrial decay layered onto precast RCC, brick, and mixed-patch facades along Jamwa Ramgarh Road Flyover and Transport Nagar Flyover east approach: **37** `theme.overlay.soot.plume`, **30** `theme.overlay.drip.grime`, **26** `theme.overlay.demo.rcc_industrial`, **26** `theme.overlay.rust.heavy`, **16** `theme.overlay.rust.bolt`, **15** `theme.overlay.damp.rising`, and **10** `theme.overlay.cracks.hairline`.
- **Volumetric 3D Commercial/Industrial Massing (`+315` masonry wings & upper bays)**:
  - **221** precast RCC (`h250_w3`, `h220_w3`), brick, and mixed-patch side return walls framing godown bays and highway service fronts.
  - **58** upper-storey stacked `walls_gates` bays and **36** stacked return walls creating two-storey transport offices and workshop mezzanines.
- **Rooftop Silhouettes & Projections (`+290`, all `sits_on` verified)**:
  - **83** rooftop parapets/copings, **56** overhead water tanks/drums, **46** rusted/GI coolers, AC units, and DTH dishes, **39** terrace clotheslines, **32** solar arrays/heaters, **22** projecting balconies, and **12** overhanging chajjas.
- **Ground-Floor Frontage (`+93`)**:
  - **88** heavy steel angle-iron, rusted-channel, and double-godown door frames plus **5** commercial rolling shutters.
- **Highway Power Grid, Workshops, Dhabas & Freight Fleet (`+87`)**:
  - **27** heavy `power_infra.*` installations: 11kV lattice poles, 11m PCC HT crossarm poles, tubular 9m steel poles, dual-pole feeders, H-pole substations, 250/500 kVA plinth distribution transformers, and 30 kVA DG sets.
  - **21** corrugated tin lean-to workshop bays (`tin_leanto_3m`, `tin_leanto_4m`, `asbestos_porch`), air-compressor tanks, puncture/rickshaw repair rigs, tire stacks, cement-bag barriers, and tool boxes.
  - **23** highway trucker dhaba vignettes (striped/weathered awnings, charpai bedding, worn plank benches, Nilkamal plastic chairs, chai tapri and food carts).
  - **16** parked freight & highway vehicles: Tata Ace (box, tarp, flatbed, cage, crate-loaded, dusty), 7m goods trucks, container trucks, steel flatbeds, tippers, fuel tankers, and cargo autos.
- **Upper Eastern Aravalli Slopes (`75–95 m`, `+89`)**:
  - **36** weathered Aravalli boulders, **46** kikar/neem/ber/cactus scrub placements, and **7** foothill shrine & companion placements overlooking the flyover corridor.

---

## Strict QA Verification Summary (Cluster C + 5 Neighbor Chunks)

| Chunk | v1 Count | v2 Count | Added | G0 (New) | G1 Catalog | G3a Overlaps | G3b Snap/`sits_on` | G3c Scale | G3d Bounds (`1m` Margin) | G4 Roads | G6 Repetition |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c19_14` | 1,297 | 2,221 | **+924** | 0 | 0 | 0 | 0 | 0 | 0 | **699/699 (100.0%)** | 0 |
| `c19_15` | 1,849 | 3,123 | **+1,274** | 0 | 0 | 0 | 0 | 0 | 0 | **511/511 (100.0%)** | 0 |
| `c19_16` | 1,300 | 2,336 | **+1,036** | 0 | 0 | 0 | 0 | 0 | 0 | **644/644 (100.0%)** | 0 |
| **Total** | **4,446** | **7,680** | **+3,234** | **0** | **0** | **0** | **0** | **0** | **0** | **1,854/1,854 (100.0%)** | **0** |

*Verified with Python against `tools/part2/qa_zones.py` gate constants and `z25_helper.py` heightfield/AABB logic, preloading all 5 adjacent chunks (`c18_14`, `c18_15`, `c18_16`, `c19_13`, `c19_17`) to guarantee zero cross-border G3a collisions.*

## c17_16 — Agra Road (NH-21) West Approach & Ravi Path Green Buffer

**Street Character & Spatial Structure:** Anchored by the wide four-lane divided corridor of Agra Road / Agra Jaipur Bikaner Road (NH-21) sweeping east-west across the northern tier (`x ∈ [2800, 3200], z ∈ [2400, 2800]`), this chunk transitions southward onto Ravi Path and inner colony feeder lanes. Six carriageway polylines crossing the western zone boundary at `x = 2800` remain stitched within 2 m of the border line for seamless asphalt continuity, buffered by 166 mature neem, flame-blossom gulmohar, and golden amaltas stands. The v2 architectural pass expands the chunk from 1,039 to **1,782 placements (+743)**, turning single-plane facades into full 3D enclosed volumes.

- **Highway Storefronts, Workshops & Dhabas (North Tier along NH-21):** Footprints within 65 m of Agra Road (`b0`–`b257` northern strip) now feature 151 perpendicular side return walls, 83 upper-storey masonry stacks, and 46 galvanized rolling shutters in Theme District 4 precast RCC, kiln-fired red brick, and patched plaster. Roadside dhabas gain 23 open-air seating and counter setups (jute-rope charpais, niwar folding cots, timber plank benches, and menu boards) paired with 92 proud weathering overlays (`rust.heavy`, `drip.grime`, `damp.rising`, `cracks.hairline`, `soot.plume`).
- **Ravi Path Retail-Residential Blocks & Skyline (South Tier):** South of the highway buffer, 2- and 3-storey plots in chuna white, warm ivory, and faded Jaipur pink carry 20 projecting iron/glass balconies, 16 sandstone/RCC chajjas, 6 striped awnings, 16 visible shop interiors with 17 stacked merchandise crates and 21 warm/cool shopfront light fixtures, plus 40 coaching, pharmacy, hardware, and dhaba signboards. Rooflines are articulated with 78 parapets, 50 overhead water tanks, 24 solar arrays, and 20 evaporative coolers/AC units.
- **Utilities, Street Life & Lighting:** 15 JVVNL PCC/steel power pole and transformer assemblies with 6 twisted ABC overhead wire spans trace the NH-21 and Ravi Path verges, joined by 10 roadside chai, sugarcane, and chaat carts and 9 additional parked Tata Ace carriers, goods trucks, and commuter scooters under 6500K cobra LED masts and 2200K sodium poles.

---

## c17_17 — Rekha Public Sr. Sec. School, Sethi Colony & Govind Marg West

**Street Character & Spatial Structure:** Spanning `x ∈ [2800, 3200], z ∈ [2800, 3200]`, this block centers on the landmark institutional campus of **Rekha Public Sr. Sec. School, Jaipur** (`x = 3131.3, z = 2876.7`), framed by the mixed-use commercial stretches of Govind Marg and Ravi Path. All 274 procedural building footprints maintain 100.0% coverage alongside 492 road samples (100%). The v2 upgrade lifts the chunk from 1,035 to **1,918 placements (+883)**, combining an unmistakable multi-wing school compound with deeply modeled residential-over-retail blocks.

- **Rekha Public Sr. Sec. School 3D Enclosed Campus (`b236`, `b244`, `b245`, `b268`–`b273`):** Upgraded with **118 dedicated campus placements**, the primary 81.9 × 37.8 m academic block (`b245`) and rear wing (`b236`) now form a complete enclosed 2-storey U-shaped courtyard campus following the true 86.9° site orientation—50 ground- and upper-floor classroom arcade walls in chuna white, warm cream, and sage mint, crowned by 22 rooftop parapets, multi-tank water banks, solar arrays, and evaporative coolers, with subtle monsoon weathering along the plinth. Perimeter masonry boundary walls (`b268`–`b271`) gain 28 extended wall segments, brick-on-edge/bottle-glass coping, and corner pillars flanking the double steel bar entrance gate (`b272`). Inside the assembly yard, the ceremonial flagpole is joined by tricolor civic bunting, shaded neem and trimmed ashoka trees, cast-iron courtyard benches, outdoor student study desks, and a stainless drinking water cooler. Outside the north gate, parked Eeco/Omni school vans, student bicycles, parent scooters, and an ice-cream tricycle stage pickup-hour life.
- **Sethi Colony & Govind Marg Retail-Residential Fabric:** Surrounding plots receive 196 perpendicular side return walls, 123 upper-storey facade panels, 80 projecting balconies, 72 chajjas, 105 District 4 weathering overlays, and a dense terrace silhouette of 42 parapets, 32 water tanks, 18 solar arrays, and 13 rooftop coolers/ACs. Commercial bays along Govind Marg and Ravi Path add 16 visible shop interiors, 12 striped awnings, 10 shopfront lights, 10 flex signboards, 8 street carts, and 7 JVVNL power poles with twisted overhead wire spans.
- **Lighting & Palette Rationale:** Warm 2200K sodium streetlamps (58 poles) anchor the evening neighborhood character, allowing bright institutional chuna-white and mint-sage school wings to stand apart from the sun-aged rose, dusty ochre, and limewash residential lanes.

---

## c18_16 — Transport Nagar Flyover, Agra Road & Govind Marg Junction

**Street Character & Spatial Structure:** Positioned at Jaipur's eastern freight gateway (`x ∈ [3200, 3600], z ∈ [2400, 2800]`), this chunk captures the grade-separated sweep of the **Transport Nagar Flyover** converging with Agra Road, Agra Jaipur Bikaner Road, and the northern mouth of Govind Marg, softened by a 237-tree median and park belt of neem, arjuna, jamun, gulmohar, and kikar. The v2 pass raises total density from 952 to **1,375 placements (+423)** across all 186 industrial and transport plots (100% building and 100% road coverage).

- **Transport Nagar Freight Yards & Highway Workshops (`b0`–`b185`):** Industrial sheds and repair bays are fleshed out into 3D brick-and-concrete enclosures via 92 perpendicular precast RCC, kiln-brick, and patched-plaster return walls, 55 stacked upper-storey workshop walls, and 39 galvanized/weathered rolling garage shutters. Fifty-three heavy Theme District 4 weathering overlays (`rust.heavy`, `soot.plume`, `drip.grime`, `cracks.hairline`, `damp.rising`) sit proud of highway-facing elevations to convey diesel exhaust and monsoon staining.
- **Industrial Roofscapes, Roadside Dhabas & Signage:** Workshop roofs now carry 54 raw-brick and rebar-patched parapets, 28 Sintex and horizontal cradle water tanks, 24 galvanized desert coolers and AC units, and 18 commercial solar arrays. Highway dhabas and tyre-service fronts add 11 charpai/plank seating and counter setups, 13 hardware/dhaba signboards, 5 shopfront lights, and 10 roadside chai and fruit carts.
- **Interchange Utilities & Freight Staging:** Ten JVVNL distribution poles, H-pole transformers, and 4 overhead wire spans run along the service roads, complementing tall 4-lamp and 6-lamp highmast floodlight towers, bridge guardrails, and additional parked Tata Ace pickups and 7 m highway lorries.

---

## c18_17 — Govind Marg Commercial-Residential Corridor

**Street Character & Spatial Structure:** Occupying `x ∈ [3200, 3600], z ∈ [2800, 3200]`, this dense urban quarter straddles the bustling retail spine of **Govind Marg** connecting Transport Nagar to Raja Park and Jawahar Nagar. All 292 procedural plots maintain 100.0% coverage alongside 478 road polyline samples (100%) and 16 boulevard neem, ashoka, and amaltas trees. The v2 upgrade expands the chunk from 1,102 to **1,898 placements (+796)**, giving every commercial block realistic architectural depth and active street frontage.

- **Govind Marg 3D Mixed-Use Architecture (`b0`–`b291`):** Single-wall facades are transformed into multi-storey corner volumes with 232 perpendicular side return walls and 154 stacked upper-storey panels in chuna white, warm cream, faded Jaipur pink, and mint limewash. Upper elevations come alive with 93 lived-in and lotus/chevron projecting balconies, 68 sandstone and RCC chajjas, 33 rooftop parapets, 32 overhead water tanks, 27 terrace coolers and split-AC condensers, and 19 rooftop solar arrays, accented by 11 subtle weathering overlays.
- **Visible Shop Interiors, Awnings & Retail Signage:** Along the Govind Marg bazaar strip, 12 flanking rolling shutters open onto 23 visible shop counters, cash gallas, display cases, and chip/book stands, paired with 8 stacked merchandise/bori piles, 13 warm/cool awning and display lights, 10 striped fixed and retractable awnings, and 11 coaching, pharmacy, electronics, and mobile-repair signboards.
- **Overhead Wiring, Street Carts & Commuter Parking:** Seventeen JVVNL PCC/steel power poles and distribution transformers with 9 twisted ABC overhead spans weave above the bazaar verge, while 8 chai tapris, fresh juice carts, and golgappa rehris sit beside 16 newly parked CNG autos, Activa/electric scooters, and delivery Tata Ace vans under 47 warm 2200K sodium lamps.

---

## c19_17 — Eastern Highway Interchange, Flyovers & Burmese Colony

**Street Character & Spatial Structure:** Forming the easternmost hinge of Cluster D (`x ∈ [3600, 4000], z ∈ [2800, 3200]`), this high-density chunk bridges 330 procedural buildings and 761 road polyline samples (100% coverage) across the sharp transition from the **Agra Jaipur Bikaner Road**, **Transport Nagar Flyover**, and **Jamwa Ramgarh Road Flyover** interchange (`z < 2985`) into the close-knit residential lanes of **Burmese Colony Road** and **Singhal Marg** (`z ≥ 2985`). The v2 upgrade grows the chunk from 1,229 to **2,137 placements (+908)**.

- **Northern Interchange Industrial & Dhaba Belt (`z < 2985`):** Highway workshops, freight godowns, and truck dhabas gain 220 perpendicular side return walls across the chunk, 92 upper-storey panels, 51 heavy rolling garage shutters, and 92 Theme District 4 rust, grime, soot, and hairline-crack weathering overlays. Thirty-four dhaba charpai and plank-bench clusters, 57 dhaba/hardware/commercial signboards, and 27 stacked crate and bori piles animate the freight verges beneath 73 rooftop parapets, 45 evaporative coolers/ACs, 44 water tanks, and 30 solar arrays.
- **Southern Burmese Colony & Singhal Marg Residential-Bazaar Lanes (`z ≥ 2985`):** South of the flyover embankment, intimate 2- and 3-storey neighborhood houses add 13 projecting balconies, 10 chajjas, 11 striped shopfront awnings, 23 visible local kirana and chai shop interiors, and 30 shopfront light fixtures in weathered rose, peeling ochre, and limewash chuna.
- **Power Infrastructure, Carts & Mixed Traffic:** Twenty-one JVVNL power poles, plinth/pole-mounted distribution transformers, and 7 twisted overhead wire spans thread through both the interchange service roads and Burmese Colony lanes, joined by 19 roadside chai, sugarcane, fruit, and chaat carts plus 9 additional parked highway tippers, Tata Ace vans, CNG autos, and commuter scooters.

## c17_18 — Kohinoor Park, Bhatia Hospital Marg & Govind Marg Medical-Park Core

**Street Character & GTA-6 Multi-Piece Volume (2,055 placements, +996 upgraded):** Anchored on the western zone seam at `x = 2800`, `c17_18` bridges the leafy Adarsh Nagar / Raja Park residential grid with the busy healthcare strip along **Bhatia Hospital Marg** and the commercial spine of **Govind Marg**, **Mandir Marg**, and **Tulsi Marg**. Five west-border polylines (`rd12` Mandir Marg plus four residential connectors `rd14`–`rd17`) remain stitched within 2.0 m of `x = 2800`, while every upgraded landmark, building return, and street prop sits strictly east of `x = 2801.5`.

- **Kohinoor Park (`2800.7, 3478.4`, strictly east of `x = 2801.5`):** Expanded into a lush multi-layered neighborhood garden anchored by the original sandstone `heritage.chhatri.garden.a` pavilion, now joined by a carved jali southern pavilion (`heritage.chhatri.jali.a`) and a four-pillar north entrance chhatri (`heritage.chhatri.dome4.b`). Walkways are arched by three magenta bougainvillea trellises (`vegetation.bougainvillea.arch_trellis`), climbing railing drapes, eleven curbed flowerbeds (marigold, rose, canna lily, hibiscus, petunia, sadabahar), ten cast-iron, teak-slat, and Karauli sandstone benches, ten heritage park lamps, a shaded `street.utility.pyau.b` drinking-water kiosk with terracotta matka stand (`pyau.a`), and a layered canopy of neem, scarlet gulmohar, and golden amaltas. Outside the east gate along `rd21`, an evening kulhad chai tapri, charcoal-roasted bhutta corn cart, golgappa cart, plank tea bench, and kulhad stack serve dusk walkers.
- **Bhatia Hospital Marg & Govind Marg 3D Retail-over-Residential Frontage:** All 335/335 footprints gain true 3D depth via 379 perpendicular side return walls, 83 stacked upper-storey bays (`is_declared_stack`), 162 cantilevered chajjas, balconies, and jharokhas (`stairs_balconies.*`), 69 rooftop parapets, water tank clusters, desert coolers, clotheslines, and mumties, 24 doors and collapsible shutters, and 60 wall weathering decals (`theme.overlay.damp.rising`, `drip.rain`, `peel.edge`, `cracks.hairline`) set 0.25 m proud of plaster faces.
- **Visible Shop Interiors, 6000K Night Contrast & Power Webs:** Ground-floor bays along Govind Marg, Mandir Marg, Tulsi Marg, and Bhatia Hospital Marg now open into 59 visible retail interiors (counters, visicoolers, display cases, cloth bolts, oil tins, milk cans) lit by 25 cool 6000K shop tubes and medical signboxes (`lights.shop.*`) contrasting against 2200K warm sodium lamps, shaded by 11 striped awnings and threaded by 26 overhead JVVNL power poles and twisted LT wire webs (`power_infra.bundle.*`).

## c17_19 — Ram Gali 7 & 8, Govind Marg South & Bustling Raja Park Galli Life

**Street Character & GTA-6 Dusk Bazaar Energy (2,350 placements, +1,183 upgraded):** Covering the heart of southern Raja Park, `c17_19` interlaces **Ram Gali Number 7**, **Ram Gali Number 8**, **Govind Marg**, **Bhatia Hospital Marg**, **Jawahar Nagar Marg**, **Sewa Sadan Marg**, and **Shaheed Bhagat Singh Marg** at 100.0% road coverage across 428 polyline samples and 100.0% footprint replacement (431/431 buildings).

- **Multi-Wall Galli Architecture & Rooftop Silhouettes:** Single-face v1 facades are rebuilt into full 3D cornered volumes with 457 perpendicular side return walls, 133 stacked 2nd- and 3rd-floor plaster bays, 203 projecting iron-railing balconies, lived-in AC/bamboo ledges, drying saree lines, and arched/RCC chajjas, plus 98 rooftop assemblies (brick parapets, twin 1000L tank frames, desert coolers, DTH dishes, bamboo clotheslines, and mumty landings) accented by weathering decals and rolling shop shutters.
- **Illuminated Ground-Floor Shops & Striped Bazaar Awnings:** Ram Gali 7 & 8 and Govind Marg South burst open with 97 visible shop interior fittings—wood and marble counters, chilled beverage visicoolers, kurta mannequins, garment racks, chips stands, colddrink crate stacks, and cloth bolts—paired with 47 cool 6000K fluorescent tubes and glowing signboxes (`lights.shop.tube.*`, `signbox.cool.a`, `awning.strip.cool.a`), 12 striped bazaar awnings, and 18 bakery, tailor, sweets, kirana, and LED pharmacy fascia boards.
- **Peak Evening Street Food, Kerbside Scooters & Overhead Wires:** Thirty-four added street-food carts (golgappa, sizzling pav bhaji, matka kulfi, fresh mosambi and sugarcane juice, hot jalebi, bhutta corn, kulhad chai, and paan kiosks), 14 roadside cycle-repair pumps, puncture compressors, ironing carts, and tailor machines, 28 parked Activas, Splendors, Bullets, and hatchbacks, and 26 overhead power-pole wire bundles bring Raja Park's signature evening density to life.

## c18_18 — Inner Jawahar Nagar, Adarsh Nagar & Bhatia Hospital Marg East

**Street Character & Domestic 3D Calm (1,915 placements, +796 upgraded):** East of Raja Park's loudest food lanes, `c18_18` settles into middle-class duplexes and bungalow plots linked to **Bhatia Hospital Marg** along its northern and western edges (416/420 footprints replaced at 99.0%, with four ultra-tight road-clearance slivers retained as domestic yards; 424/424 road samples covered at 100.0%).

- **Volumetric Civil Lines & Jawahar Nagar Housing:** Quiet `chuna_white`, `warm_ivory`, `mint_lime`, and `sage_mint` elevations now read as complete 3D residences thanks to 353 perpendicular side return walls, 68 stacked upper storeys, 193 cantilevered sunshade chajjas, planter balconies, and lived-in laundry ledges, and 95 rooftop parapets, twin water tanks, terrace coolers, and clotheslines.
- **Lived-In Colony Edges & Utility Infrastructure:** Fourteen roadside service stations (charcoal ironing carts, cycle-pump stands, and veranda tailor machines), 16 neighborhood tea, fruit, and snack carts, 22 kerbside family scooters, motorcycles, and compact cars, and 26 alley PCC pole webs and telecom cable pillars (`power_infra.*`) weave domestic realism through the inner lanes without disturbing the neighborhood's residential calm.

## c18_19 — Pashupati Ashutosh Mahadev Mandir, Jawahar Nagar Marg & Ram Gali No. 8

**Street Character & Hero Sanctuary Upgrade (2,446 placements, +1,102 upgraded):** Pairing the bustling mixed fabric of **Jawahar Nagar Marg** and **Ram Gali Number 8** (493/496 footprints replaced at 99.4%, three narrow road-edge slivers left as pedestrian setbacks; 503/503 road samples covered) with Cluster E's spiritual anchor at `(3483.6, 3703.0)`.

- **Pashupati Ashutosh Mahadev Mandir (`3483.6, 3703.0`):** Enriched into a complete devotional courtyard around the existing brass Shivling on its teak chowki, courtyard peepal tree, and tall sandstone dhwaja stambha. Carved sandstone pradakshina enclosure walls and corner bastions (`heritage.temple.pradakshina.straight.a`, `corner.a`) define the circumambulation perimeter, fronted by carved brass double temple doors (`doors.panel.carved.temple_brass_double`), a timber temple bell frame (`heritage.temple.bell.frame.a`), and a tiered sandstone deepstambh (`deep.stambh.b`). Inside the sanctum, a companion teak puja chowki holds an antique brass Ganesh murti flanked by twin standing brass aarti diya stands, a clay diya row, a maroon velvet temple parda (`soft_cloth.curtain.velvet_haveli.a`), and warm festive gate arches and brass lanterns (`lights.festive.arch.gate.a`, `lantern.brass.a`), while a brass puja-thali stall and coconut pile join the marigold garland cart along approach lane `rd6`.
- **Jawahar Nagar Marg & Ram Gali 8 3D Streetscape:** Upgraded with 478 perpendicular side return walls, 98 stacked 2nd/3rd-floor bays, 223 cantilevered balconies, jharokhas, and chajjas, 110 rooftop utility assemblies, 47 ground-floor shop interiors with 14 cool 6000K shop lights and striped awnings, 34 evening chaat, kulfi, chai, and juice carts, 14 roadside ironing/cycle/tailor stations, 28 parked two-wheelers and cars, and 26 overhead LT power-pole webs.

## c19_18 — Burmese Colony Road & Jamwa Ramgarh Road East-Jaipur Transition

**Street Character & Gritty East-Jaipur 3D Fabric (1,758 placements, +739 upgraded):** Transitioning toward the Aravalli foothill plain, `c19_18` preserves its lived-in east-Jaipur brick and patched-plaster character along **Burmese Colony Road** and **Jamwa Ramgarh Road** (327/328 footprints replaced at 99.7%, one tight road-edge sliver kept clear; 519/519 road samples covered).

- **Multi-Wall Brick & Peeling-Plaster Colony Homes:** Kiln-red brick, worn whitewash, and peeling plaster plots gain 299 perpendicular return walls, 66 stacked upper storeys, 148 tin-sheet and RCC chajjas and utility balconies, 81 rooftop brick parapets, water drums, galvanized coolers, and clotheslines, 13 rising-damp and rain-drip weathering decals, and 5 steel/shopfront doors.
- **Kirana-Auto Corridor & Overhead Feeders:** Thirty ground-floor kirana, dairy, and provision interiors lit by 17 cool 6000K shop tubes and shaded by 6 striped/tin awnings pair with 16 wayside chai and snack carts, 10 puncture/cycle/ironing setups, 22 parked Jaipur CNG passenger autos, crate-laden cargo autos, dusty Splendors, and bicycles, and 26 overhead power-pole wire webs (strictly clear of northern neighbor `c19_17`'s four-lane road seam).

## c19_19 — Jamwa Ramgarh Road Southern Exit & Green Eastern Margin

**Street Character & Semi-Rural Aravalli Fringe (1,754 placements, +645 upgraded):** Forming the southeastern corner of Zone Z25 (`x <= 4000, z <= 4000`), `c19_19` balances 2-storey fringe homes along the **Jamwa Ramgarh Road** southern exit (314/318 footprints replaced at 98.7%, four tight corner slivers kept open; 608/608 road samples covered) with the lush eastern belt of 141 surveyed neem, kikar, and jamun trees.

- **Low-Rise 3D Fringe Architecture:** Upgraded with 263 perpendicular side return walls in whitewashed brick and lime plaster, 72 stacked upper-storey bays, 154 cantilevered chajjas and simple iron-rail balconies, 70 rooftop parapets, horizontal water tanks, and clotheslines, plus ground-floor shutters and monsoon weathering decals.
- **Southern Exit Wayside Life & Rural-Edge Power Lines:** Sixteen wayside tea, fruit, and snack carts, 10 cycle-repair and ironing stands, 22 parked CNG auto-rickshaws, commuter bicycles, and dusty motorcycles, and 26 roadside 11kV/LT power poles and twisted wire feeders carry Jaipur's urban fringe cleanly into the green eastern buffer.

---

## Edge Decisions & Zone Border Stitching

- **Northern Border (`z = 1200` ↔ `z17` Galtaji South & Agra Road):** Galta Road (`c17_13`, `c18_13`, `c19_13`), Surajpol Bazaar Road (`c17_13`), and Jamwa Ramgarh Road (`c19_13`) carry road modules all the way within <= 2 m of `z = 1200` along their exact Overture/OSM centerlines.
- **Western Border (`x = 2800` ↔ `z22`, `z24`, `z30`):** Surajpol Bazaar Road (`c17_13`), Agra Road / NH-21 (`c17_16`), Ravi Path (`c17_16`, `c17_17`), Govind Marg (`c17_17`, `c17_18`, `c17_19`), Bhatia Hospital Marg (`c17_18`, `c17_19`), Mandir Marg (`c17_18`), and Jawahar Nagar / Ram Gali connectors (`c17_19`) terminate within <= 2 m of `x = 2800`. **Kohinoor Park** (`x = 2800.7, z = 3478.4` in `c17_18`) keeps all non-road park elements strictly east of `x = 2801.5`.
- **Eastern & Southern World Boundaries (`x = 4000`, `z = 4000`):** Galtaji upper Aravalli gorge & Surya Mandir ridge shrines (`c19_13`), Jamwa Ramgarh Road (`c19_13`–`c19_19`), and southern Ram Gali / Jawahar Nagar exits stay cleanly inside chunk bounds.


---

# V3 GTA-6 1:1 Architectural & Road-Continuity Rebuild Dossier



## Chunk `c19_13` — Galtaji Sanctuary, Sacred Kunds & Aravalli Gorge Approach

### Architectural Overview & Terrain Grounding
Chunk `c19_13` (`x ∈ [3600, 4000]`, `z ∈ [1200, 1600]`) anchors the eastern Aravalli foothills of Zone Z25, rising from the Galta Road approach corridor (`~75 m` elevation) up through the Galtaji gorge sanctuary (`~89–93 m`) toward the Surya Mandir ridge (`~147 m`). This v3 architectural pass upgrades `c19_13.json` to **4793** catalog-verified placements, replacing sparse single-wall silhouettes with enclosed 3D Jaipur masonry blocks, continuous terrain-cleared roadways, and a monumental dual-basin sacred kund courtyard directly west of Galtaji Temple (`3804.9, 1380.4`).

### 1. Galta Road & Temple Approach Roadway Continuity
- **Terrain Clipping Elimination:** All **467** existing `roads.*` placements across the 86 procedural `rd` polylines were raised to `y = terrain(x, z) + 0.16 m` (strictly inside `[+0.14, +0.24 m]` and well within G3b `[-0.02, +0.30 m]`), preventing sloped Aravalli terrain triangles from poking through asphalt.
- **Gap Infill & Pilgrim Footpaths:** **57** additional rotated `roads.seg.*` segments (`rotY = degrees(atan2(dx, dz))`) were stitched along polyline gaps exceeding `10.2 m`, achieving 100% G4 road coverage, while **19** `roads.footpath.kota_2x5m` Kota stone walkway slabs flank the Galtaji temple approach (`rd72`, `rd28`, `rd29`, `rd31`).

### 2. Hero Focal Point — Galta Kund & Surya Kund Sacred Water Courtyard
- Directly west of the Galtaji Temple grand torana (`3804.9, 1380.4`), the clear terrace across `x ∈ [3756, 3795], z ∈ [1361, 1401]` is composed as a multi-tiered Rajasthani pilgrimage tank complex (**43** architectural/hero elements + **56** sandstone cobble & Kota stone courtyard paving tiles):
  - **Upper Galta Kund Terrace (`x ≈ 3782, z ≈ 1380`):** Twin `heritage.mosque.hauz.tank.a` bathing pools paired with a carved `heritage.water.fountain.lotus.a` spring basin, framed by north/south `heritage.water.ghat.steps.a`, corner ghat steps (`heritage.water.ghat.steps.corner.a`), and ritual aarti platforms (`heritage.water.ghat.platform.a`), entered from `rd72` through a western `heritage.temple.torana.grand.a` flanked by `heritage.arch.cusped.double.a` colonnades.
  - **Central Baoli Transition (`x ≈ 3776.6`):** Crisscross `heritage.water.baoli.steps.criss.a` and arched `heritage.water.baoli.archwall.a` retaining galleries step down from Galta Kund into the lower western terrace, punctuated by north/south `heritage.water.kund.entry.a` portals and `heritage.water.ghat.chhatri.a` pavilions.
  - **Lower Surya Kund Terrace (`x ≈ 3769, z ≈ 1380`):** Secondary twin `heritage.mosque.hauz.tank.a` bathing basins, western `heritage.water.fountain.lotus.a`, full perimeter ghat steps, and four monumental corner pavilions (`heritage.chhatri.dome8.a` and `heritage.chhatri.baradari.a`).
  - **Pilgrim Life & Aravalli Framing:** Warm heritage lamps (`lights.post.heritage.chhatri.a`, `lantern.double.a`, `lantern.hex.a`), marigold garland, coconut/prasad, chana, and kulhad chai stalls (`market.*`), and mature neem and peepal canopies (`vegetation.tree.neem.mature`, `vegetation.tree.peepal.mature`) ring the paved parikrama plaza.

### 3. Enclosed 3D Dharamshalas, Foothill Homes & Rooftop Terraces
- **313/325** (`96.3%`) procedural building footprints (`b0`–`b324`) were upgraded to complete 4-wall enclosed 3D masonry volumes (front, back, left, and right walls with `>= 0.03 m` world-AABB corner clearance for zero G3a overlap) capped by solid roof slabs (`interior_arch.ceiling.pop_plain_3m.a`, `interior_arch.floor.ips_concrete_3m.a`, `interior_arch.floor.kota_brown_3m.a`, and heritage timber/weathered variants) registered cleanly on `wall_top` per G3b `SITS_ON`.
- **248** multi-story dharamshalas and mohalla residences received full 2nd-floor 4-wall enclosures, upper terrace slabs, sandstone parapets (`rooftop.parapet.coping.sandstone_2m`, `rooftop.parapet.merlon.scalloped_2m`), and lived-in Jaipur rooftop details (Sintex tanks, GI coolers, charpais, pickle jars, and small rooftop chhatris).
- Wall finishes vary organically across `sandstone_ashlar`, `stone_rubble`, `pink_weathered`, `pink_fresh`, `lime_white`, `brick_red`, `brick_painted`, and `pink_peeling` — transitioning from quarried Aravalli stone around Galtaji foothills to Jaipur pink and chuna plaster along Galta Road — keeping G6 repetition warnings at zero.



# Zone Z25 v3 Architectural Upgrade Dossier — Cluster A (Northwest Dense Core & Landmarks)

Scope: `c17_13`, `c17_14`, `c17_15`, `c18_13` (31,082 total placements; zero G1/G2/G3a/G3b/G3c/G3d/G4 errors verified against all 21 Z25 chunks and 119,184 zone-wide placements).

## c17_13 — Surajpol Bazaar Fringe & Shri Shwet Siddhi Vinayak Mandir (`x ∈ [2800, 3200], z ∈ [1200, 1600]`)

- **Surajpol Eastern Gate Metrics:** Expanded to 8,409 placements, replacing 837 of 846 bazaar-fringe footprints (`G2 = 98.9%`) with full 100.0% road sample coverage (556/556) along Sujrapol Bazaar Road and Galta Road.
- **Road Elevation & Footpath Continuity:** All 989 `roads.*` placements (408 carriageway segments, 562 continuous `roads.footpath.kota_2x5m` / `red_oxide_2x5m` / `paver_2x5m` sidewalks, and 19 junction fills) are raised strictly to `y = terrain(x,z) + 0.16 m` (`dy ∈ [0.159, 0.161]`), eliminating sloped-terrain clipping along **Sujrapol Bazaar Road**, **Galta Road**, and the **Jaipur Metro Pink Line** eastern fringe.
- **Shri Shwet Siddhi Vinayak Mandir (`2850.7, 1380.4`):** Preserved the 11-piece devotional ensemble (carved red-sandstone shikhara, four-pillar darshan mandapa, entrance torana, brass bell frame, deep stambha, dhwaja stambha, and consecrated brass Ganesh murti) facing Surajpol Bazaar Road, framed by newly enclosed sandstone-ashlar and fresh Jaipur-pink bazaar blocks.
- **4-Wall Street Canyon & Roof Slabs:** Upgraded 754 buildings to complete 4-wall enclosures (front, back, left, right with `≥ 0.03 m` corner clearance) and capped 784 buildings with solid roof/ceiling slabs (`pop_plain_3m.a`, `ips_concrete_3m.a`, `kota_brown_3m.a`, and sibling 3m/2m slabs resting cleanly on `wall_top` via G3b `SITS_ON`). Added 360 second-storey enclosed blocks along Galta Road and Surajpol Bazaar Road, 500 rooftop assemblies (Sintex tanks, desert coolers, stairhead mumties, terrace parapets), 104 street-front shop shutters/awnings/signboards, and 24 overhead JVVNL power-line bundles.
- **Demolitions (9/846):** Nine tiny sliver or road-encroaching footprints immediately beside the Surajpol Bazaar / Galta Road carriageway and temple forecourt were left open to preserve clean pedestrian aprons and zero AABB overlap.

## c18_13 — Galta Road Foothill Approach, Hera English School & Milieu Field High School (`x ∈ [3200, 3600], z ∈ [1200, 1600]`)

- **Foothill School Corridor Density:** Built out to 3,678 placements across 280 of 290 institutional and foothill plots (`G2 = 96.6%`) while achieving 557/557 (`100.0%`) G4 road coverage eastward toward Galtaji.
- **Galta Road Institutional Spine:** Raised all 752 `roads.*` placements (428 carriageway segments, 313 continuous Kota-stone and paver sidewalks, and 11 junction aprons) to `terrain + 0.16 m` across the rising Aravalli foothill grade leading east toward Galtaji (`c19_13`), keeping 10.05 m / 5.05 m segment continuity with zero cross-chunk overlap at `x = 3600`.
- **Hera English School (`3208.4, 1443.6`) & Milieu Field High School (`3478.6, 1263.4`):** Preserved 72 curated school-campus placements (compound boundary walls, double steel entrance gates, assembly flagpoles, education signboards, columnar Ashoka and courtyard neem trees, parked school vans, and drop-off CNG autos) alongside 8 procedural campus trees.
- **Enclosed Neighborhood Fabric:** Converted 246 footprints into full 4-wall enclosed masonry blocks using varied `lime_white`, `pink_fresh`, `pink_weathered`, `sandstone_ashlar`, `brick_painted`, and `mixed_patch` wall finishes; capped 265 buildings with solid roof slabs, stacked 163 second-floor enclosed volumes along the Galta Road approach, and dressed 204 roofs with parapets, Sintex tanks, coolers, and mumties plus 70 street-front shop doors/awnings/signage and 24 overhead power spans.
- **Demolitions (10/290):** Ten narrow compound-wall slivers (`0.6 m` wide) and overlapping school-yard sheds inside the Milieu Field High School and Hera English School precincts were absorbed into the curated institutional campus layouts.

## c17_14 — Paharganj Dense Mohalla Core (`x ∈ [2800, 3200], z ∈ [1600, 2000]`)

- **Paharganj Mohalla Build Volume:** Houses 11,382 placements covering 1,310 out of 1,321 dense residential plots (`G2 = 99.2%`) and 475/475 (`100.0%`) galli and Metro Pink Line corridor samples.
- **Tightest Urban Grain in Z25:** Transformed Paharganj's 1,321 tightly packed mohalla footprints from single-wall shells into a dense, enclosed Jaipur street canyon: 1,168 full 4-wall enclosed buildings and 1,216 solid roof slabs (`pop_plain_3m.a`, `ips_concrete_3m.a`, `kota_brown_3m.a`, weathered POP, and kadi-patia decks), with 406 two-storey street-canyon frontages lining the **Jaipur Metro Pink Line** corridor and interior Paharganj gallis.
- **Weathered Mohalla Materiality & Street Life:** Emphasized `pink_peeling`, `pink_weathered`, `lime_white`, `brick_painted`, `brick_red`, and `mixed_patch` finishes with organic micro-jitter to eliminate twin-building repetition and keep G6b/G6c at zero warnings. Populated 656 terraces with Sintex water tanks, galvanized desert coolers, stairhead mumties, and coping parapets; added 65 street-level shop doors, canopies, and fascia signboards, 24 overhead power-cable webs, and 73 preserved mohalla carts/shrines/lamps.
- **Elevated Galli Network:** All 913 `roads.*` placements (368 carriageway segments, 535 continuous paver and red-oxide sidewalks, 10 junction fills) sit at `terrain + 0.16 m` with zero overlap against adjacent `c18_14` placements.
- **Demolitions (11/1,321):** Eleven ultra-tight interstitial courtyard plots pinched between converging gallis were left as breathing pockets for pedestrian clearance and overhead JVVNL pole placement.

## c17_15 — Rasta Balaji Ki Kothi & Agra Road Northern Corridor (`x ∈ [2800, 3200], z ∈ [2000, 2400]`)

- **Balaji Ki Kothi Corridor Footprint:** Delivered 7,613 placements across 780 of 786 mixed commercial-residential plots (`G2 = 99.2%`), keeping all 532 road samples (`100.0%`) covered down to the Agra Road transition at `z = 2400`.
- **Corridor Infrastructure & Sidewalks:** Rebuilt 1,050 `roads.*` placements (427 roadway segments, 620 continuous paver and Kota-stone footpaths, 3 junction fills) at `terrain + 0.16 m` along **Rasta Balaji Ki Kothi** and the northern residential-commercial approach feeding toward **Agra Road** (`c17_16`), verified with zero cross-chunk overlap across both `z = 2400` (`c17_16`) and `x = 3200` (`c18_15`).
- **3D Enclosed Residential-Commercial Blocks:** Upgraded 707 buildings to complete 4-wall enclosures and 731 buildings with solid roof slabs, adding 259 upper-storey enclosed frontages along Rasta Balaji Ki Kothi and arterial feeder lanes, 441 rooftop tank/cooler/mumty/parapet crowns, 67 ground-floor shop shutters/awnings/signboards, 24 overhead power-line spans, 19 preserved procedural trees, and 74 street-life props.
- **Palette Transition:** Shifted wall distribution toward `lime_white`, `brick_painted`, `mixed_patch`, and `pink_weathered` plaster to bridge old-city Paharganj (`c17_14`) into the Agra Road / Transport Nagar arterial belt (`c17_16`).
- **Demolitions (6/786):** Six small corner slivers intersecting Rasta Balaji Ki Kothi kerb aprons and mature tree canopies were omitted to keep footpaths unobstructed.



# Zone Z25 v3 Architectural Dossier — Cluster B (West Arterials, Kohinoor Park & Govind Marg)

**Scope:** `c17_16`, `c17_17`, `c17_18`, `c17_19` (`x ∈ [2800, 3200]`, `z ∈ [2400, 4000]`)
**Total Upgraded Placements:** 13,761 across 4 chunks (every `roads.*` placement elevated to `y = terrain(x, z) + 0.16..0.24 m`, 1,218 full 4-wall enclosed 3D buildings with 1,385 solid structural roof slabs, zero G0/G1/G2/G3/G4 errors).

---

## Chunk `c17_16` — Agra Road (NH-21), Ravi Path North & Green Highway Buffer (2,711 placements)

- **Spatial Character (`x ∈ [2800, 3200], z ∈ [2400, 2800]`, elev `65.37–75.73 m`):** Transitional highway-commercial belt bisected diagonally by **Agra Road / Agra Jaipur Bikaner Road (NH-21)** (`rd16`–`rd51`, 16 m 4-lane divided carriageway) and anchored to the south by **Ravi Path** (`rd4`, `rd10`, 6 m collector linking south into `c17_17`).
- **Road Elevation & Footpath Continuity:** Placed 344 elevated asphalt segments (`roads.seg.4l_14m_10m_median`, `median_planter`, `tire_worn`, `patched` along NH-21; `roads.seg.service_5m_10m_*` on Ravi Path; `roads.seg.walled_4m_*` in inner lanes) plus 148 continuous `roads.footpath.kota_2x5m` and `roads.footpath.paver_2x5m` sidewalk runs along both Agra Road shoulders and Ravi Path — every road and footpath tile raised to `y = terrain + 0.16..0.24 m` so sloped highway triangles never poke through asphalt (`410/412` G4 samples covered, `99.5%`).
- **4-Wall Enclosed 3D Architecture:** Replaced `255/258` (`98.8%`) procedural footprints (`238` full 4-wall enclosures + `299` solid roof/ceiling slabs in `interior_arch.floor.ips_concrete_3m.a`, `interior_arch.ceiling.pop_plain_3m.a`, `interior_arch.floor.kota_brown_3m.a`, and `sheet_cement_3m.a`). Material palette leans into Transport Nagar / NH-21 commercial realism (`brick_painted`, `mixed_patch`, `lime_white`, `pink_weathered`, `sandstone_ashlar`) topped by 105 rooftop Sintex tanks, mumties, and DTH dishes plus 26 projecting balconies/chajjas.
- **Green Buffer & Street Activity:** Preserved the dense highway tree screen with 129 surveyed trees (`tr*` neem, peepal, gulmohar, amaltas, ashoka), 31 surveyed sodium/LED streetlamps (`sl*`), 20 curbside parked scooters/autos/taxis, and 4 roadside chai/produce carts. Three tiny sliver footprints overlapping the NH-21 carriageway safety envelope were omitted to keep the 4-lane highway geometry unobstructed.

---

## Chunk `c17_17` — Rekha Public Sr. Sec. School Campus, Ravi Path & Govind Marg North (3,071 placements)

- **Spatial Character (`x ∈ [2800, 3200], z ∈ [2800, 3200]`, elev `65.22–75.66 m`):** Middle-class residential and institutional quarter centered around **Rekha Public Sr. Sec. School** (`3131.3, 2876.7`), served on the west by the full north-south spine of **Ravi Path** (`rd48`–`rd74`) and opening in the southeast corner onto **Govind Marg** (`rd3`, `rd4`, 8.5 m arterial entering `c17_18`).
- **Hero Landmark — Rekha Public Sr. Sec. School:** Upgraded the multi-wing academic block (`b245`, `81.9 × 37.8 m`, 3 floors), entrance/admin pavilion (`b244`, `10.3 × 9.0 m`), and south hall (`b236`, `24.3 × 13.3 m`) into multi-bay 4-wall enclosed 3-story institutional blocks (`lime_white`, `brick_painted`, `sandstone_ashlar` with classroom `window_opening_3m.a` bays and stacked solid roof slabs). Framed the north compound frontage (`z = 2859.7`) with a `walls_gates.gate.sliding_rail.bars_400` main iron gate, four `walls_gates.pillar.painted_stripes.school_zone_210` school-zone pillars, a Kota-paved assembly courtyard, neem/ashoka courtyard trees, a campus directory board, and parked yellow school transport (`vehicles.bus.school.mini.a` + `vehicles.auto.school.a`).
- **Road Elevation & Footpath Continuity:** Placed 426 elevated road segments and 95 continuous Kota/paver footpaths along **Ravi Path** and the **Govind Marg** northeast entry at `y = terrain + 0.16..0.24 m`, achieving `492/492` (`100.0%`) G4 road coverage with zero terrain clipping.
- **4-Wall Enclosed Residential Fabric:** Replaced `273/274` (`99.6%`) procedural footprints (`260` full 4-wall enclosures + `380` solid roof slabs + `123` rooftop tanks/mumties/dishes + `18` balconies/chajjas) across surrounding residential blocks, plus 48 surveyed trees, 50 streetlights, 16 parked vehicles, and 4 neighborhood carts. One micro-footprint wedged inside a junction road envelope was omitted to preserve clean turning geometry.

---

## Chunk `c17_18` — Hero Kohinoor Park, Govind Marg Shop-Houses, Mandir Marg & Bhatia Hospital Marg North (3,773 placements)

- **Spatial Character (`x ∈ [2800, 3200], z ∈ [3200, 3600]`, elev `59.57–74.70 m`):** Signature Raja Park / Adarsh Nagar / Sethi Colony anchor chunk combining the western green sanctuary of **Kohinoor Park** (`2800.7, 3478.4`) with the bustling commercial spine of **Govind Marg** (`rd6`–`rd71`), east-west **Mandir Marg** (`rd11`–`rd66`) and **Tulsi Marg** (`rd49`), and the northern approach of **Bhatia Hospital Marg** (`rd3`, `rd5`, `rd68`).
- **Hero Landmark — Kohinoor Park (`x ∈ [2800..2825], z ∈ [3447..3509]`):** Centered a carved Jaipur-pink **lotus fountain** (`heritage.water.fountain.lotus.a`) at `(2813.5, 3478.4)` framed by sandstone cobble edging (`vegetation.pebble.cobble_sand`) and 28 elevated sandstone cobble walkway tiles (`roads.footpath.kota_2x5m` / `paver_2x5m` in `warm_sandstone`, `y = terrain + 0.16 m`) forming N–S, E–W, and perimeter walking loops. Added **3 sandstone chhatri gazebos** (`heritage.chhatri.garden.a` north & east, `heritage.chhatri.garden.bench.a` south), 9 bougainvillea trellises/neem/peepal/gulmohar/amaltas shade plantings, 9 cast-iron slatted garden benches (`street.bench.castiron.garden.a/b/c`), and 8 warm 3000K heritage park lamps (`lights.post.heritage.chhatri.a`, `park.a`, `globe.single.a`, `lantern.hex.a`).
- **Govind Marg Jaipur Shop-House Streetscape:** Upgraded every building fronting **Govind Marg** east of Kohinoor Park into 2–3 story 4-wall enclosed Jaipur shop-houses (`pink_fresh`, `pink_weathered`, `lime_white`, `sandstone_ashlar`) with solid floor/roof slabs, ground-floor double-door shop bays, glowing shop counters & interior lighting, 8 striped bazaar awnings (`soft_cloth.awning.striped_shop_*`), 18 projecting balconies/chajjas, 8 commercial fascia signboards, and curbside scooters, CNG autos, and evening chaat/chai/juice carts.
- **Road Elevation, Footpaths & Coverage:** Placed 433 elevated asphalt segments and 256 continuous Kota/paver footpaths along **Govind Marg**, **Bhatia Hospital Marg**, **Mandir Marg**, and **Tulsi Marg** (`527/527`, `100.0%` G4 coverage), achieving `335/335` (`100.0%`) G2 building coverage (`326` full 4-wall enclosures, `376` solid roof slabs, `129` rooftop details, `44` streetlights, `34` parked vehicles, `24` street vendor carts).

---

## Chunk `c17_19` — Jawahar Nagar Marg, Bhatia Hospital Marg Clinics, Govind Marg South & Ram Gali 7–8 (4,206 placements)

- **Spatial Character (`x ∈ [2800, 3200], z ∈ [3600, 4000]`, elev `67.61–75.24 m`):** High-density southwest Bapu Nagar / Jawahar Nagar residential-over-retail grid traversed by **Govind Marg** (`rd24`–`rd39`), **Bhatia Hospital Marg** (`rd5`, `rd21`–`rd36`), **Jawahar Nagar Marg** (`rd13`, `rd20`, `rd34`), **Ram Gali Number 8** (`rd14`, `rd19`), **Ram Gali Number 7** (`rd16`), **Shaheed Bhagat Singh Marg** (`rd15`, `rd27`), and **Sewa Sadan Marg** (`rd26`, `rd51`).
- **Medical & Commercial Corridors:** Dressed **Bhatia Hospital Marg** frontages with pharmacy, doctor, diagnostic lab, and clinic-timing boards (`signage.shop.flex.pharmacy.a`, `signage.biz.doctor.a/b`, `signage.biz.lab.a`) alongside 2–3 story enclosed clinic-residences. Continued **Govind Marg** south with 10 glowing ground-floor shop counters, 11 striped bazaar awnings, 25 commercial/clinic signboards, 15 balconies/chajjas, 46 parked scooters/autos/taxis, and 23 evening golgappa/chai/juice/produce carts.
- **Road Elevation & Footpath Continuity:** Placed 344 elevated road segments and 268 continuous Kota/paver footpaths at `y = terrain + 0.16..0.24 m` across **Govind Marg**, **Bhatia Hospital Marg**, **Jawahar Nagar Marg**, **Ram Gali 7 & 8**, **Sewa Sadan Marg**, and **Shaheed Bhagat Singh Marg**, delivering `428/428` (`100.0%`) G4 road coverage and clean southern border continuity at `z = 4000`.
- **4-Wall Enclosed Urban Grain:** Replaced `427/431` (`99.1%`) procedural footprints (`394` full 4-wall enclosures + `330` solid roof slabs + `129` rooftop tanks/mumties/dishes + `13` trees + `36` streetlights) with organic finish rotation (`lime_white`, `pink_fresh`, `pink_weathered`, `brick_painted`, `sandstone_ashlar`, `mixed_patch`). Four sub-3 m encroachment slivers overlapping busy road intersections were omitted to preserve clean junction clearances.



# Zone Z25 v3 Upgrade Dossier — Cluster C (`c18_14`–`c18_19`)
**Central Arterials, Transport Nagar, Bapu Nagar & Pashupati Ashutosh Mahadev Mandir**

---

## `c18_14` — Paharganj East, Jaipur Metro Pink Line & Bapu Nagar North Mohalla
- **Placement Count:** 5,051 placements (538 carriageway segments, 155 continuous sidewalks, 4,203 building enclosure & rooftop elements covering 478/480 footprints = 99.6%, 15 trees, 140 mohalla street-life props).
- **Road Elevation & Metro Corridor:** Every asphalt segment along the 435 m **Jaipur Metro Pink Line** corridor (`rd0`) and the 78 interlocking mohalla gallis sits at `y = terrain(x,z) + 0.16 m` with 10.05 m / 5.05 m longitudinal pitch and tangent `rotY`, eliminating all sloped-triangle clipping across the 67.9–80.0 m elevation drop (G4: 647/647 samples, 100%). Continuous Kota and paver footpaths flank the Metro Pink Line service corridor.
- **4-Wall Mohalla Architecture & Street Grain:** 313 footprints achieve full 4-wall ground-floor enclosures (weathered Jaipur pink, peeling lime plaster, and painted brick walls with >= 0.05 m corner clearance) capped by solid IPS concrete, brown Kota, and POP roof slabs (`SITS_ON` verified), second-floor elevations, and terrace water tanks, desert coolers, and staircase mumties. Only 2 ultra-compressed interior slivers (`b141`, `b181`) remain unplaced where neighboring walls leave zero collision-free clearance.
- **Bapu Nagar North Galli Life:** Street edges along the mohalla lanes host vegetable rehris, darzi tailor boards and sidewalk sewing machines, cycle-repair puncture compressors and air pumps, roadside chai tapris, tiny vermilion corner shrines sheltered by young neem trees, parked Activa scooters, CNG autos, and 2200K sodium bazaar lamps.

## `c18_15` — Bapu Nagar Dense Interior Mohalla Lanes
- **Placement Count:** 4,930 placements (372 carriageway segments, 4,414 building enclosure & rooftop elements covering 489/491 footprints = 99.6%, 24 trees including preserved `tr` canopy, 120 galli props).
- **Tight Galli Carriageway Continuity:** Across the 50 unnamed residential lanes (3,533 m total centerline, elevation 72.1–86.1 m), narrow 4 m walled-city and 1-lane patched asphalt modules are raised to `+0.16 m` above the heightfield with compact 5 m junction infills achieving 430/430 G4 sample coverage (100%) and zero terrain bleed-through.
- **Enclosed 2–3 Storey Residential Fabric:** 370 of the 489 covered lots are built as complete 4-wall structural boxes using faded rose, chuna white, and weathered plaster walls, topped by flush roof decks, stacked upper-storey facades, concrete jaali/sloped parapets, twin 1000L syntax water tanks, and compact rooftop mumties. Two pinched courtyard gaps remain open for pedestrian air circulation.
- **Neighborhood Micro-Economy:** Morning and evening galli activity is anchored by canopy vegetable thelas, tailor blade signage, puncture-repair compressor stations, chai tapris with plastic crates, tiny lime-washed corner shrines under neem shade, and parked two-wheelers.

## `c18_16` — Agra Road (NH-21), Transport Nagar Flyover & Govind Marg North
- **Placement Count:** 2,872 placements (370 carriageway segments, 599 continuous Kota sidewalks, 1,689 industrial/commercial building elements covering 185/186 footprints = 99.5%, 168 preserved green-buffer trees, 46 highway & dhaba props).
- **4-Lane Highway Arterials & Flyover Deck:** **Agra Road** (305.6 m), **Agra Jaipur Bikaner Road** (272.3 m), **Transport Nagar Flyover** (147.7 m), and **Govind Marg** (191.6 m) are paved with divided 4-lane median and 2-lane collector modules at `y = terrain + 0.16 m` (440/440 G4 samples = 100%) flanked on both sides by 599 continuous `roads.footpath.kota_2x5m` / `kota_2x2m` pedestrian walkways.
- **Transport Nagar Warehouses, Dhabas & Green Buffer:** 135 commercial/industrial blocks form complete 4-wall enclosures in raw precast RCC, kiln-red brick, and mixed concrete patch walls topped with solid roof slabs, corrugated GI tin lean-to sheds, triple 1000L tank banks, and raw-brick parapets. 168 mature neem, gulmohar, amaltas, and peepal trees from the real `tr` dataset preserve the highway green belt alongside parked 7 m freight trucks, Chhota Hathi cargo vans, trucker dhaba menu boards, plank dining tables, woven rope charpais, and 2200K highway sodium lamps.

## `c18_17` — Transport Nagar South, Govind Marg Spine & Burmese Colony Approach
- **Placement Count:** 4,015 placements (405 carriageway segments, 839 continuous Kota/paver sidewalks, 2,739 building elements covering 291/292 footprints = 99.7%, 2 trees, 30 commercial corridor props).
- **Govind Marg & Burmese Colony Arterial Fabric:** The 818.3 m **Govind Marg** corridor and intersecting **Burmese Colony Road** feeder lanes are elevated to `+0.16 m` above the 69.4–86.8 m sloping grade with 478/478 G4 road coverage (100%) and 839 continuous sidewalk slabs guiding foot traffic between transport booking yards and residential blocks.
- **Commercial-to-Colony Architectural Transition:** 242 footprints are upgraded to full 4-wall enclosures blending Transport Nagar precast RCC and double-door godown bays on the northern half with painted-brick and lime-white 2–3 storey mixed-use blocks toward the south, complete with solid concrete/Kota roof decks, upper storeys, rooftop tin sheds, and heavy desert coolers.
- **Corridor Activity:** Highway goods trucks, tarpaulin parcel vans, tyre puncture compressors, 24-hour chai tapris, roadside dhaba seating, and 3000K cobra arterial streetlamps animate the commercial verge.

## `c18_18` — Bhatia Hospital Marg, Burmese Colony Road & Bapu Nagar Core
- **Placement Count:** 4,798 placements (349 carriageway segments, 656 continuous paver/Kota sidewalks, 3,743 residential-retail building elements covering 417/420 footprints = 99.3%, 3 trees, 47 colony street-life props).
- **Bhatia Hospital Marg & Colony Grid:** **Bhatia Hospital Marg** (102.5 m) and the 50 intersecting **Burmese Colony Road** and **Bapu Nagar** colony streets run cleanly at `+0.16 m` above terrain (424/424 G4 samples = 100%) with 656 continuous `roads.footpath.paver_2x5m` and `kota_2x5m` walkways along all collectors.
- **Civil Lines Cream & Rose Residential-over-Retail:** 298 lots form enclosed 4-wall 2–3 storey homes and ground-floor shops in warm cream stucco, Dholpur sandstone ashlar, and weathered Jaipur pink, capped with solid POP/IPS/Kota ceiling slabs, upper-storey facades, and terrace mumties, coolers, and water tanks. Three tiny interior voids (`b22`, `b35`, `b246` edge overlaps) stay open as colony setback courts.
- **Clinic & Evening Colony Life:** Pharmacy flex boards along Bhatia Hospital Marg pair with evening golgappa chaat carts, vegetable rehris, tailor signboards, cycle-repair stands, tiny corner shrines, parked hatchbacks and scooters, and warm sodium/LED streetlamps.

## `c18_19` — Jawahar Nagar Marg, Ram Gali No. 7 & 8, Bapu Nagar South & Pashupati Ashutosh Mahadev Mandir
- **Placement Count:** 5,795 placements (399 carriageway segments, 899 continuous sidewalks, 4,419 residential-retail building elements covering 487/496 footprints = 98.2%, 35 hero landmark placements, 1 courtyard tree, 42 street props).
- **Hero Landmark — Pashupati Ashutosh Mahadev Mandir (`3483.6, 3703.0`):** Anchored directly on sanctum footprint `b222`, the upgraded Shiva temple complex rises from a carved buff-sandstone jagati plinth (`heritage.temple.jagati.plinth.a`) supporting a tiered Jaipur-pink Nagara shikhara (`heritage.temple.shikhara.medium.a`) crowned by a gilded brass trishul finial. A four-pillar carved mandapa (`heritage.temple.mandapa.pillars4.a`) and Nandi mandap (`heritage.temple.nandi.mandap.a`) extend southward across warm sandstone cobble courtyard paving (`roads.footpath.kota_2x2m` & `red_oxide_2x2m` in `warm_sandstone`), framed by a NW four-pillar corner chhatri (`heritage.chhatri.dome4.b`), an east torana entrance archway, suspended brass bell frame, dhwaja stambha, deep stambh, sacred SW courtyard peepal tree (`vegetation.tree.peepal.courtyard`), marigold garland cart, heritage chhatri lantern posts, and evening brass diya stands, terracotta diya rows, and festive rangoli.
- **Jawahar Nagar Marg & Ram Gali No. 7 & 8:** All 67 road polylines including **Jawahar Nagar Marg** (266.6 m), **Ram Gali Number 8** (35.6 m), and the adjoining **Ram Gali Number 7** / **Bapu Nagar** grid sit at `+0.16 m` above terrain (503/503 G4 samples = 100%) with 899 continuous paver and Kota sidewalks.
- **Enclosed Bapu Nagar & Ram Gali Blocks:** 350 footprints around the temple and along Ram Gali 7 & 8 are complete 4-wall residential-over-retail enclosures with solid roof slabs, stacked 2nd-floor facades, rooftop parapets, water tanks, and coolers, complemented by evening chaat/chai stalls, tailor boards, cycle repair stands, and sodium streetlamps. Nine tight perimeter/courtyard lots near the temple forecourt and road bends remain open to preserve clean sightlines and zero AABB overlap.



## c19_14 — Aravalli Foothills South of Galtaji & Jamwa Ramgarh Road North

**Terrain & Road Network (`x ∈ [3600, 4000], z ∈ [1600, 2000]`, elev 70.6–91.0 m):** Descending immediately south of the Galtaji gorge (`c19_13`), this steep foothill terrace carries **Jamwa Ramgarh Road** alongside the eastern **Jaipur Metro Pink Line** corridor and 99 branching hill-slope lanes. To eliminate terrain-triangle clipping across the 20.4 m vertical relief, every one of the **688 `roads.*` placements** (399 ten-metre carriageways, 134 five-metre curve/spur links, 1 continuity infill, and **154 continuous Kota/paver arterial sidewalks**) is elevated to `y = terrain(x,z) + 0.16 m` with tightened 10.05 m / 5.05 m spacing aligned strictly to `atan2(dx, dz)`, hitting **100.0% road coverage (699/699 samples)** with zero AABB overlap.

- **Foothill 4-Wall Enclosures & Solid Roof Slabs (`3,107` building placements; `314/317` plots = `99.1%`):** Upgraded from 2,221 to **3,947 total placements (+1,726)**, **298 footprints** now stand as enclosed 4-wall masonry volumes (1,192 ground-floor walls with `≥ 0.07 m` corner clearance) capped by **377 solid RCC, POP, and Kota roof slabs** resting on level or stepped foothill plinths and 205 interior load-bearing pilasters. Upper levels add 668 second-storey walls, 205 jaali/coping parapets, and 276 lived-in terrace props (Sintex overhead tanks, galvanized desert coolers, bamboo/parapet clotheslines, and drying racks) finished organically across Dholpur sandstone ashlar, Aravalli buff rubble, weathered Jaipur pink, and limewash chuna so no two neighboring plots read as twins.
- **Foothill Street Life & Utilities (`152` placements):** Fifty-three warm 2200K sodium and arterial cobra lamps illuminate the slope beside 19 mature neem, peepal, and amaltas trees, 18 roadside fruit/vegetable/chaat rehris, 16 dhaba plank and courtyard benches, 18 parked commuter scooters/autos/Tata Aces, and 14 JVVNL PCC power poles carrying 14 overhead twisted ABC wire spans. Three tiny sliver footprints (`b12`, `b150`, `b172`) wedged inside steep road-embankment clearances remain demolished to preserve clean carriageway sightlines.

---

## c19_15 — Dense Aravalli Foothill Mohallas & Jamwa Ramgarh East

**High-Density Urban Grain (`x ∈ [3600, 4000], z ∈ [2000, 2400]`, elev 73.1–94.5 m):** Packing **653 procedural building footprints** (average 8.5 × 9.2 m) across an undulating 21.4 m Aravalli rise along **Jamwa Ramgarh Road** and the **Jaipur Metro Pink Line** eastern fringe, `c19_15` holds the tightest residential density in Cluster D. All **625 `roads.*` placements** (288 ten-metre segments, 124 five-metre galli links, 2 infills, and **211 continuous arterial footpaths** in `kota_2x5m` and `paver_2x5m`) sit at `y = terrain(x,z) + 0.16 m`, achieving **100.0% road sample coverage (511/511)** without a single protruding hillside triangle.

- **635 Full 4-Wall Mohalla Homes & Multi-Storey Terraces (`6,430` building placements; `652/653` plots = `99.8%`):** Expanding from 3,123 to **7,166 placements (+4,043)**, the v3 overhaul converts 635 tightly packed mohalla houses into genuine 4-wall enclosed 3D structures (2,540 ground-floor walls + 1,370 second-floor walls) sealed overhead by **820 solid roof/ceiling slabs** (`pop_plain_3m`, `ips_concrete_3m`, `kota_brown_3m`, `red_oxide_worn_3m`, `kadi_patia_3m`, `sheet_cement_3m`). Rooflines come alive with **452 brick/sandstone/jaali parapets** and **590 rooftop tanks, desert coolers, charpais, pickle jars, and clotheslines**. Active per-100 m asset balancing across 30 wall types (faded rose, peeling ochre, kiln brick, chuna white, stone rubble, painted plaster) eliminates twin-building repetition and keeps G6a completely clean.
- **Intimate Galli Activity (`111` placements):** Thirty-seven neighborhood streetlamps, 15 vegetable/bangle/golgappa rehris, 14 resident seating benches, 11 parked scooters and CNG autos, 6 neem/peepal shade trees, and 14 JVVNL concrete poles with 14 mounted overhead wire spans animate the labyrinthine lanes. Only one micro-plot (`b53`) clipped by the widened arterial carriageway is omitted.

---

## c19_16 — Jamwa Ramgarh Road Flyover Approach & East Valley Colonies

**Flyover Embankment & Residential Split (`x ∈ [3600, 4000], z ∈ [2400, 2800]`, elev 81.4–92.8 m):** Straddling the convergence of **Jamwa Ramgarh Road**, the **Jamwa Ramgarh Road Flyover**, the northern ramp of the **Transport Nagar Flyover**, and the **Jaipur Metro Pink Line**, this 417-building quarter transitions from heavy freight-corridor concrete ramps to foothill residential colonies. All **691 `roads.*` placements** (327 ten-metre carriageways, 154 five-metre curve/ramp pieces, 26 intersection infills, and **184 continuous arterial Kota/paver footpaths**) are lifted to `y = terrain(x,z) + 0.16 m`, covering **644/644 road samples (100.0%)** smoothly across the 11.4 m slope.

- **Industrial-to-Foothill 3D Massing (`4,953` building placements; `414/417` plots = `99.3%`):** Growing from 2,336 to **5,747 placements (+3,411)**, **392 buildings** receive full 4-wall ground enclosures (1,568 ground walls) plus **1,186 upper-floor masonry walls** and **675 solid roof/ceiling slabs** supported by 361 interior pilasters. Plots flanking the flyover approaches favor precast RCC, raw kiln-red brick, and grey/pink patched plaster, while eastern foothill lanes shift into buff sandstone ashlar, terracotta brick, and weathered Jaipur pink—topped by 372 parapets and 483 rooftop tanks, evaporative coolers, and terrace drying setups.
- **Corridor Infrastructure & Verge Props (`103` placements):** Forty-four highway LED and residential sodium lamps, 14 JVVNL power poles with 14 overhead wire runs, 12 roadside chai/fruit carts, 10 resting benches, 5 shade trees, and 4 parked light-commercial vehicles anchor the service-road edges. Three constrained slivers (`b45`, `b208`, `b307`) inside the flyover ramp footprint are cleared.

---

## c19_17 — Agra Road (NH-21) Eastern Approach, Flyover Interchange & Burmese Colony

**Major Highway Gateway (`x ∈ [3600, 4000], z ∈ [2800, 3200]`, elev 77.4–89.5 m):** Anchoring Jaipur's eastern national-highway throat, `c19_17` weaves **Agra Jaipur Bikaner Road (NH-21)**, the **Transport Nagar Flyover**, and the **Jamwa Ramgarh Road Flyover** (`z < 2985`) into the southern residential-bazaar grid of **Burmese Colony Road** and **Singhal Marg** (`z ≥ 2985`). Because 100 road polylines crisscross this interchange, **944 `roads.*` placements**—including 354 ten-metre highway/arterial segments, 248 five-metre ramp links, 15 junction infills, and **327 continuous arterial footpaths**—are raised to `y = terrain(x,z) + 0.16 m`, delivering **100.0% G4 coverage (761/761 samples)** with zero asphalt clipping.

- **Interchange Workshops & Burmese Colony Blocks (`3,741` building placements; `318/330` plots = `96.4%`):** Expanding from 2,137 to **4,788 placements (+2,651)**, **295 structures** are rebuilt as enclosed 4-wall volumes (1,180 ground walls, 898 second-storey walls, 273 interior support piers) sealed by **510 solid roof slabs** and detailed with 276 parapets and 356 rooftop water tanks, desert coolers, and clotheslines. Northern NH-21 plots showcase weathered precast RCC, soot-stained brick, and patched industrial plaster, whereas southern Burmese Colony and Singhal Marg homes transition into warm ivory chuna, faded rose, and marigold-washed masonry. Twelve small highway-right-of-way footprints squeezed beneath the multi-ramp interchange remain unbuilt to keep all 100 road polylines unobstructed.
- **Arterial Lighting & Roadside Life (`103` placements):** Twenty-eight tall 6500K cobra LED masts and sodium poles, 20 neem/arjuna/amaltas trees along highway verges, 15 dhaba plank and courtyard benches, 14 JVVNL utility poles with 14 twisted overhead spans, 7 roadside carts, and 5 parked vehicles complete the interchange streetscape.

---

## c19_18 — Burmese Colony South & Jamwa Ramgarh Road Southeast Mohallas

**Southeast Residential-Over-Retail Fabric (`x ∈ [3600, 4000], z ∈ [3200, 3600]`, elev 78.2–87.7 m):** Moving south of the highway belt, this broader-plot quarter (`13.1 × 13.1 m` average footprint across 328 plots) is structured by **Burmese Colony Road** and the southern continuation of **Jamwa Ramgarh Road**, branching into 73 residential avenues and mohalla lanes. All **576 `roads.*` placements** (279 ten-metre segments, 133 five-metre links, 6 infills, and **158 continuous arterial footpaths**) are raised to `y = terrain(x,z) + 0.16 m`, locking in **100.0% road coverage (519/519 samples)** across the 9.5 m gentle grade.

- **319 Complete 4-Wall Homes & Two-Storey Courtyards (`4,226` building placements; `327/328` plots = `99.7%`):** Nearly tripling from 1,758 to **4,908 placements (+3,150)**, **319 footprints** feature full 4-wall ground enclosures (1,276 ground walls) stacked with **1,092 upper-storey walls**, **581 solid roof/ceiling slabs** (`pop_plain_3m`, `kota_brown_3m`, `ips_concrete_3m`, `mosaic_pink_3m`, `tile_terracotta_3m`), 301 rooftop parapets, and 402 overhead water tanks, desert coolers, and terrace drying racks. Facades blend Civil Lines chuna cream, warm peach/Jaipur pink, painted brick, and sandstone trim with zero twin-plot repetition. Only one tiny corner plot (`b297`) overlapped by the arterial footpath flare is omitted.
- **Neighborhood Street Rhythm (`106` placements):** Forty-four warm 2200K sodium streetlamps, 14 JVVNL power poles with 14 overhead wire spans, 11 parked commuter scooters/autos/Tata Aces, 11 resident benches, 7 vegetable/chaat/bangle rehris, and 5 neem/peepal shade trees bring evening life to Burmese Colony's lanes.

---

## c19_19 — Southeast Jaipur Lanes & Jamwa Ramgarh Road Southern Edge

**Green-Canopied Southeast Terminus (`x ∈ [3600, 4000], z ∈ [3600, 4000]`, elev 79.4–92.7 m):** Forming the southeastern corner of Zone Z25 along the southern stretch of **Jamwa Ramgarh Road** and 95 inner colony lanes, `c19_19` pairs 318 medium-to-large residential plots (`12.7 × 12.9 m` average) with the densest mature tree canopy in Cluster D (**141 procedural trees**). Every one of the **498 `roads.*` placements** (352 ten-metre carriageways, 126 five-metre lane connectors, 4 infills, and 16 arterial Kota/paver sidewalks) is elevated to `y = terrain(x,z) + 0.16 m`, maintaining **100.0% road sample coverage (608/608)** across the 13.3 m slope.

- **298 Full 4-Wall Colony Residences (`3,902` building placements; `313/318` plots = `98.4%`):** Expanding from 1,754 to **4,607 placements (+2,853)**, **298 homes** are upgraded to complete 4-wall ground enclosures (1,192 ground walls) with **990 second-floor walls**, **543 solid roof/ceiling slabs**, 275 interior support piers, 283 sandstone/jaali/brick parapets, and 360 rooftop tanks, coolers, and clotheslines. Varied warm-ivory limewash, sun-faded rose, terracotta brick, and buff sandstone finishes keep every street vista organically distinct. Five edge plots (`b73`, `b229`, `b238`, `b243`, `b285`) pinched along the eastern world boundary and curving colony lanes are left open for clean road/canopy clearance.
- **Canopy-Shaded Lanes & Street Life (`207` placements):** Ninety-four mature neem, peepal, arjuna, and amaltas trees shade 52 warm 2200K sodium lamps, 16 verandah and courtyard benches, 14 JVVNL PCC poles with 14 overhead wire spans, 10 neighborhood vendor rehris, and 7 parked scooters and autos.


---

## Orchestrator Integration Addendum (V0.19.0 merge — 2026-12-11)

The fleet review found this zone's eight bespoke `handmade_z25` recipes authored but
never deployed — including the Galtaji monkeys. The orchestrator hand-placed all ten
records (positions from the dossier's documented Galtaji composition; AABB-verified,
ground-snapped, gate-clean):

1. `water.galtaji.kund_basin` (`jaipur_pink_emerald`) at (3820.8, 1363.8) `c19_13` —
   the olive-green water of Lower Galta Kund beneath the cusped colonnade gallery.
2. `temple.galtaji.gaumukh_spout` (`makrana_marble_pink`) at (3836.4, 1376.7) `c19_13` —
   spring inlet feeding Upper Surya Kund above the crisscross baoli.
3. `temple.galtaji.surya_mandap` (`jaipur_pink`) at (3947.8, 1247.2) `c19_13` — dawn
   aditya pavilion on the Surya Mandir north terrace.
4. `wildlife.monkey.macaque_sitting` (`tawny_adult`) at (3824.3, 1380.8) and
   (`golden_juvenile`) at (3829.8, 1376.9) — Galwar Bagh troop at the Galta Kund
   platform and baoli steps.
5. `wildlife.monkey.langur_watch` (`silver_grey`) at (3959.6, 1251.2) on the Surya
   Mandir ridge crag, (`sun_bleached`) at (3842.9, 1373.5) at the Surya Kund chhatri.
6. `temple.galli.neem_shrine` (`marble_vermilion_hanuman`) at (3275.0, 1978.0) `c18_14` —
   Bapu Nagar lane-bend Hanuman shrine under a young neem.
7. `street.bapu_nagar.cycle_repair_wall` (`blue_pump_yellow_board`) at (3285.1, 1998.2)
   and `street.bapu_nagar.tailor_board` (`blue_board_saffron_kurta`) at (3289.1, 2004.2)
   `c18_14` — galli-mouth trades the dossier describes.

Zone placement count is now 108,270; `qa_zones.py --zone z25` exits 0 (0 errors).


---

## Part 5 — Work Order 20 Rebuild & Look Bible (2026-12-16)

### Look Bible — The Southeast Giant (`z25`)
To eliminate the V0.20/V0.21 "consistent dirt and sparse walls" look while preserving authentic Jaipur urban morphology across all 21 chunks (`c17_13..c19_19`), `z25` is authored as four distinct visual districts:

1. **Old City & Bazaar Edge (`c17_13`, `c17_14`, `c18_13`, `c18_14` — Surajpol Bazaar, Galta Rd West, Rasta Balaji):** Continuous 2-story Jaipur Pink terracotta sandstone arcades (`c01–c06` palette) with striped bazaar awnings, projecting chhajjas, kangura parapets, glowing 2700K–3000K shop bays, parked autos/mopeds, and Kota-stone/asphalt street canyons.
2. **Galtaji Aravalli Gorge & Ridge (`c19_13`, `c19_14`, `c19_15` — Galta Kund, Surya Mandir, Ghat Ki Guni):** Stepped Aravalli rubble-stone retaining terraces, carved sandstone temple pavilions (`handmade_p5w20.heritage.galtaji_temple_pavilion.a`) with white Makrana marble domes and gold kalash finials, grounded 4-pillar garden chhatris (with structural pillars preserved across LOD0/LOD1/LOD2), and warm shrine lanterns against the rocky gorge.
3. **Raja Park & Jawahar Nagar Commercial Spine (`c17_15..c18_17`, `c19_16..c19_17` — Agra Rd, Transport Nagar, Govind Marg, Ram Gali 7, Jawahar Nagar Marg):** 3-story warm cream/sandstone stucco commercial plaza blocks (`handmade_p5w20.heritage.raja_park_plaza_block.a`) with backlit showrooms, deep balconies, rooftop water tanks, boulevard amaltas/arjuna canopy trees, bougainvillea planters, and warm 3000K streetlighting.
4. **Bapu Nagar & Southeast Residential Colonies (`c17_18..c19_19` — Singhal Marg, Bapu Nagar, Jamwa Ramgarh Rd South):** Tree-shaded residential-commercial avenues with continuous 4-wall compound enclosures, Kota-stone plazas, neighborhood vendor stalls, parked cars/scooters, and mature neem/amaltas foliage.

### Systemic Rebuild & Wave 2 Upgrade Summary
- **Ground & Grade Overhaul:** Seated 16,240 road items and 45,994 structural roots directly to the DEM; snapped 15,854 ceiling/floor slabs flush; added 214 G4 road infills; resolved all 5,935+ G3a overlaps and 2,684 stale variants; authored 4 district `groundOverrides` in `zone.json` (`asphalt_worn`, `kota_stone_pavers`, `sandstone_terrace`, `concrete_pavers`).
- **Measured Ground Improvement (`grade_z25.py` / `jw-bake --grade` port):** Floating road slab midpoints (`Fmid`) dropped from **96.85% (8,807/9,093)** to **1.53% (116/7,583)** (-98.7%); pivot >10 cm error dropped from **100.00%** to **0.51%** (-99.6%); root burial dropped from **2.95%** to **0.50%**.
- **Bespoke `handmade_p5w20` Catalog (10 recipes, 5 bespoke 128×128 textures, 0 QA errors):** Replaced all 15 broken floating `heritage.chhatri.*` domes with grounded 4-pillar `handmade_p5w20.heritage.garden_chhatri.a` (and fixed LOD1/LOD2 pillar retention so chhatris never float at medium distance), plus 9 Jaipur architectural/street modules.
- **Wave 2 Living-Street Dressing (+819 net placements):** Added 271 `handmade_p5w20` hero modules, 238 warm 3000K streetlights, 108 market stalls/carts, 105 amaltas/arjuna trees & bougainvillea planters, 86 parked Jaipur vehicles, and 14 in-situ debt-verification props (`kitchen_bath` + `micro_details`) across all 52 camera corridors.
- **Final Placement Count & QA:** `78,561` placements across 21 chunks (`qa_zones.py --zone z25` = **0 errors**, `qa_objects.py --category handmade_p5w20` = **0 errors**). Curated `z_vibes` inside `z25` (`c18_13`, `c19_13`: 26 variant fixes).

### Territory Seam Notes (for Orchestrator Merge)
- **West seam (`x = 3000`, `c17_13..c17_19` bordering `z24`/`z23`):** Surajpol Bazaar, Galta Rd West, Agra Rd, Govind Marg, and Bapu Nagar arterials terminate cleanly at `x = 3000` with DEM-seated asphalt slabs (`y = terrain + 0.16 m`).
- **North seam (`z = 1200`, `c17_13..c19_13` bordering `z19`/`z20`):** Surajpol Gate approach and Galtaji ridge paths align with the `z = 1200` terrain contour; no placements cross `z < 1200`.
- **East & South boundaries (`x = 4000`, `z = 4000`):** World edges along the Aravalli eastern ridge (`c19_13..c19_19`) and Jamwa Ramgarh Rd south (`c17_19..c19_19`) are cleanly bounded inside `z25`.

---

### Part 5 Work Order 20 — Wave 3 Visual Quality Overhaul
- **Catalog Expansion (12 bespoke `handmade_p5w20` recipes, 7 custom textures, `qa_objects.py` = 0 errors / 0 warnings):**
  - Added `handmade_p5w20.heritage.surajpol_torana_arch.a` (14m Pink City ceremonial bazaar gate with 8.8m×5.6m carriageway, 3 rooftop chhatris, and twin glowing lanterns) and `handmade_p5w20.street.bazaar_festoon_arch.a` (10m overhead saffron/pink bunting & warm 3000K fairy-light span).
  - Upgraded 4 architectural hero recipes (`bazaar_arcade_block.a`, `jaipur_haveli_facade.a`, `raja_park_shophouse.a`, `raja_park_plaza_block.a`) to full multi-story Jaipur craft with white chuna border trim (`jaipur_pink_bordered_a.png`), shop signboards (`jaipur_shop_signboard_a.png`), jharokha bays, and warm glowing night windows/shopfronts.
- **Root-Cause Defect Cleanup & Street-Canyon Densification (`78,293` placements, `qa_zones.py` = 0 errors):**
  - Removed 272 clumped streetlight poles (<14m spacing), 20 misplaced `kitchen_bath.*` props on Galtaji Temple & Govind Marg (`st07`), and 13 detached/floating `market.struct.awning.*` stubs.
  - Replaced floating-beam `heritage.temple.torana.grand.a` at Galtaji Kunds (`lm01`) with solid 4-pillar `handmade_p5w20.heritage.galtaji_temple_pavilion.a` cleanly seated on the plaza.
  - Added +60 slab-seated street-canyon facades, ceremonial torana arch, overhead festoon arches, bougainvillea planters, canopy stalls, shade trees, and kerb-parked vehicles across `st01`–`st12` and `ix01`–`ix05`.
  - Ground grade improved further: `roads=7583, Bmid=16 (0.21%), Fmid=116 (1.53%), piv>10cm=39 (0.51%), rootB=5 (0.26%), rootF=5 (0.26%)`.
