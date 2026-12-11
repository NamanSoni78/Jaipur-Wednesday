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

