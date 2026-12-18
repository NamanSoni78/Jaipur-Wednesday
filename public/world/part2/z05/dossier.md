# Zone Z05 Dossier — Eastern Hills & Agra Road Wilds (V0.20 Rework)

- **Zone ID:** `z05` — *Eastern Hills & Agra Road Wilds*
- **Bounds:** `rect [17, 3, 19, 9]` (`x ∈ [2800, 4000]`, `z ∈ [-2800, 0]`, 21 chunks × 400 m)
- **Total Hand-Authored Placements:** **7,791** across **227 unique catalog refs** (14 object categories)
- **Procedural Building Replacement (G2):** **1,381 / 1,381 (100.0%)**
- **Road Polylines Coverage (G4):** **100.0%** across all 18 road-bearing chunks
- **Authorship Integrity:** **100.0% unique per-placement `why`s (7,791 / 7,791)**, **0.0% repeated 5-word tails**, **0 botanical/semantic mismatches**
- **Neighbor Borders:** `z04` (Amber & NE Ridge, `z = -2800`), `z08` / `z12` / `z16` (Man Sagar East, Shastri Nagar & Subhash Chowk / Surajpol, `x = 2800`), `z17` (Galtaji South & Agra Road, `z = 0`)

---

## 1. Zone Architecture & Ecological Philosophy

Zone Z05 is Jaipur's dramatic eastern hinge: the place where the pink-ochre mohallas of Surajpol, Galta Gate, and Jaisinghpura Khor slam directly into the fractured quartzite wall of the Amagarh Aravalli range. Unlike the planned grid of the Walled City, Z05 is governed by relief. Elevation swings more than 185 metres across the zone — from `9–12 m` along the northern Jamwa Ramgarh Road (SH-55) pass in `c18_3`/`c19_3` up to `198.7 m` on the Amagarh high plateau rim in `c19_7` and `197.6 m` at the ruined bastions of Amagarh Fort in `c18_7`.

To make walking or driving through Z05 feel like real East Jaipur rather than synthetic clutter, the zone is organized into four distinct, topographically grounded bands:

1. **The Jamwa Ramgarh Road (SH-55) Highway & Marble-Yard Spine (`c17_3`, `c17_4`, `c18_3`, `c18_4`, `c19_3`, `c19_4`):**
   This northern corridor carries State Highway 55 east from Ramgarh Mod past Man Sagar's eastern shoulder into Jaisinghpura Khor, Parwat Colony, and Ganesh Bazar. Here the visual vocabulary shifts to working Rajasthani highway infrastructure: divided and undivided 4-lane asphalt carriageways, overhead directional gantries, a full petrol pump forecourt with fuel tanker and safety bollards, a Dharamkanta weighbridge operator house checking stone-hauling trucks, highway dhabas with plank tables and charpais, marigold-and-indigo tyre-puncture shops, and marble/sandstone-cutting yards displaying Dholpur slabs racked on edge.

2. **The Western Foothill Basti & Galta Gate / Agra Road Transition (`c17_5`, `c17_6`, `c17_7`, `c17_8`, `c17_9`):**
   Running down the `x = 2800` western border adjacent to `z08`, `z12`, and `z16`, dense foothill mohallas step up the lower Aravalli aprons from Surajpol toward Galta Gate and Agra Road (NH-21). Every one of the 670 procedural building footprints in this western strip is replaced 1:1 with stepped ground-floor masonry, stacked upper residential storeys, terrace Sintex water-tank and solar bundles, 11 kV JVVNL PCC distribution poles, sodium streetlamps, corner municipal handpumps, parked CNG autos and two-wheelers, and active bazaar shopfronts. In `c17_9`, the Galta Gate / Agra Road marble belt anchors the southern edge with upright stone-slab yards and tyre bays serving Transport Nagar traffic.

3. **The Amagarh Leopard Reserve & Fort-Ruin Highlands (`c18_4`, `c18_5`, `c18_6`, `c18_7`, `c19_5`, `c19_6`, `c19_7`):**
   In the V0.20 rework, all seven wilderness chunks were rebuilt from scratch to the `z01`/`z02` ecological benchmark (354–435 placements per chunk, up from 26–90). Every tree, shrub, deadwood snag, boulder, and ruin is placed according to actual Digital Elevation Model (DEM) elevation, slope angle, and compass aspect:
   - **Seasonal Nullahs & Runoff Hollows (low elevation, slope < 16°):** Arjuna (`broad`, `tall`, `buttressed`, `young`), dense jamun, sacred peepal, green sarkanda reeds, Aravalli bamboo clumps, emerald rock-moss caps, and mossy quartzite boulders.
   - **Colluvial Benches & Upland Glades (mid elevation, slope < 13°):** Mature and spreading neem, sheesham, golden-shower amaltas, flat-topped umbrella kikar, compact gulmohar, wild short khajur date palms in seepage pockets, fallen leaf-litter circles, dry savanna grass patches, thorny wild ber, and sprawling lantana thickets.
   - **Mid-Steep Rocky Inclines (slope 13°–24°):** Wind-bent crooked kikar, drought-stressed sparse neem, thorny scrub, dry winter bushes, angular and sandstone boulders, frost-split twin rocks, and tumbled talus rubble piles.
   - **Fractured Quartzite Scarps & Ridge Crests (slope ≥ 24° or summit bands):** 3 m quartzite crags, massive Aravalli boulders, domed hillock outcrops, Euphorbia thor cactus, prickly-pear pads, skeletal lightning-scarred deadwood snags, stacked trekker cairns, and weathered Rajput fort ruins (`Amagarh Fort` in `c18_7`, `Raghunath Watch-Post` in `c19_6`, and the `196 m Summit Overlook Chhatri` in `c19_7`).

4. **The East Valley Villages, Shamshan & Shree Mata Vaishno Devi Pilgrim Ridge (`c18_8`, `c18_9`, `c19_8`, `c19_9`):**
   South of the Amagarh massif, the terrain opens into a quiet east-Jaipur valley floor carrying `Shree Mata Vaishno Devi Trail` and `Way To Temple`. Here rural Rajasthan takes over: a stone-walled valley shamshan (cremation ground) with an open pillared mandap shaded by gnarled neem, open and covered stone wells, bullock carts, India Mark II handpumps, terraced agricultural retaining walls, a pilgrim ascent punctuated by a stone drinking-water pyau and three shaded resting alcoves, and finally the hilltop Shree Mata Vaishno Devi Mandir in `c19_9` complete with interior Makrana marble shrine (`decor.mandir.marble_makrana`) and brass diya stands.

5. **The 132 kV Ridge Power Corridor:**
   Seven full-scale 132 kV steel lattice transmission pylons trace the real high-tension ridge line across Z05 toward the Jaisinghpura Khor 220/132 kV grid substation, visually tying the wild Aravalli crests back to the working metropolis below.

### Botanical & Semantic Rigor (V0.20 Audit)
During the V0.20 rework, all 103 legacy botanical mismatches were corrected: `vegetation.tree.date_palm.*` is now described strictly as an arid courtyard/oasis khajur date palm (never a broad shade tree), and `vegetation.bougainvillea.*` is described strictly as a thorny magenta flowering climber spilling over masonry edges (never a shade tree). Every single one of the 7,791 placements carries an individually composed, spatially specific `why` with zero repeated 5-word tails.

---

## 2. Per-Chunk Architectural, Street & Topographic Dossier

### `c17_3` — NW Amber-Ridge Foothill Hamlet (`81 placements | 13/13 b | 104/104 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-2800, -2400]`. Foothill fringe stepping down from the Amber/Nahargarh northern ridge toward Jaisinghpura Khor and Man Sagar's northeast shore.
- **Urban Fabric:** All 13 procedural footprints are replaced with low-rise lime-plastered and local quartzite-rubble hamlet structures oriented to the winding foothill lanes. Street edges mix drought-hardy neem canopies with arid khajur date palms in sun-baked courtyards and magenta bougainvillea climbers spilling over compound walls.
- **Road & Border Craft:** 100% polyline coverage (104/104 road samples) with northern lanes terminating cleanly at `z = -2800` to stitch into `z04` (Amber & Northeast Ridge Wilds) and western connectors meeting `x = 2800` for `z08` (Jal Mahal & Man Sagar Lake).

### `c17_4` — Jamwa Ramgarh Road Pass & Man Sagar East Slope (`259 placements | 19/19 b | 233/233 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-2400, -2000]`. The narrow pass where `Jamwa Ramgarh Road` (SH-55) curves east from Ramgarh Mod above the eastern shore of Man Sagar Lake.
- **Street Character:** Divided and collector SH-55 road modules anchor the pass, flanked by 19 hand-replaced roadside residences and small highway workshops with stacked upper floors, terrace water-tank bundles, sodium streetlamps, and roadside neem/kikar verges.
- **Border Stitching:** Western SH-55 carriageways align flush at `x = 2800` for `z08`, while the eastern highway exit feeds smoothly into `c18_4` and `c18_3` without elevation steps or overhanging meshes.

### `c17_5` — SH-55 Foothill Shoulder & West Amagarh Skirt (`39 placements | 6/6 b | 26/26 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-2000, -1600]`. Steep rocky skirt rising eastward from the Man Sagar basin toward the central Amagarh ridge.
- **Fabric & Roads:** Six hillside foothill dwellings are anchored into the lower western contour with rough-coursed stone plinths and lime plaster, tied together by 100%-covered `Jamwa Ramgarh Road` service spurs (`26/26` road samples). Above the road shoulder, hardy kikar and dry scrub hold the stony slope transitioning into `c18_5`.

### `c17_6` — Surajpol Upper Spur & West Amagarh Talus (`38 placements | 5/5 b | 2/2 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-1600, -1200]`. Quiet rocky buffer between the Man Sagar South / Shastri Nagar urban edge (`z12` at `x = 2800`) and the Amagarh Leopard Reserve trailhead (`c18_6` to the east).
- **Fabric:** Five small ridge-edge structures sit along the western foothill bench, backed by fractured quartzite talus and arid thorn scrub that visually separate the urban valley from the leopard sanctuary behind it.

### `c17_7` — Surajpol Foothill Mohalla & Upper Galta Approach (`246 placements | 58/58 b | 157/157 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-1200, -800]`. Dense stepped residential mohallas climbing the western Aravalli apron opposite Surajpol and Subhash Chowk (`z12`/`z16` border at `x = 2800`).
- **Urban Fabric:** All 58 building footprints are rebuilt with Jaipur pink-ochre stucco and kiln-brick residential facades, stepped upper storeys, flat-roof Sintex water tanks, 11 kV PCC distribution poles, sodium streetlamps, and parked neighborhood scooters/autos.
- **Circulation:** 157/157 road samples covered across tight foothill lanes descending west toward `z12`/`z16`, with clean border terminations at `x = 2800`.

### `c17_8` — Galta Gate Northern Lanes & Stepped Basti (`426 placements | 156/156 b | 207/207 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-800, -400]`. High-density foothill basti cascading south toward Galta Gate and Agra Road (NH-21).
- **Urban Fabric:** 156 ground-floor footprints replaced 1:1 with stepped residential masonry, upper-storey skyline variation, rooftop utility clusters, bazaar lamp posts, corner municipal handpumps, tea-shop benches, and street-vending carts. Neem and peepal shade pockets punctuate the wider lane junctions while bougainvillea climbers soften compound walls.
- **Border Alignment:** Western lanes stitch cleanly across `x = 2800` into `z16` (Bani Park & Subhash Chowk), and southern collectors feed directly into the Galta Gate bazaar spine in `c17_9`.

### `c17_9` — Galta Gate Bazaar Spine & Agra Road (NH-21) Marble Belt (`1,136 placements | 445/445 b | 371/371 rd`)
- **Bounds & Relief:** `x ∈ [2800, 3200]`, `z ∈ [-400, 0]`, elev `50–75 m`. The single densest urban chunk in Z05, anchoring the historic Galta Gate approach and the northern edge of Jaipur's Agra Road (NH-21) marble-cutting and Transport Nagar belt.
- **Urban & Commercial Craft:** All 445 procedural footprints are replaced 1:1 with tightly packed bazaar shopfronts, pink-ochre lime-plastered mohalla residences, stacked 2nd/3rd storeys, terrace water tanks, 11 kV feeder poles, and warm sodium streetlamps.
- **Hero Highway/Marble Craft:** Along the southern Agra Road frontage (`~2862, -32`), a working marble-and-sandstone cutting yard displays dressed Dholpur stone slabs racked upright on edge, paired with a marigold-trimmed tyre-puncture repair bay, stacked worn truck tyres, dhaba plank benches, parked CNG autos, and active bazaar carts.
- **Border Stitching:** Southern bazaar arteries and service lanes terminate flush at `z = 0` for `z17` (Galtaji South & Agra Road), while western streets align cleanly to `x = 2800` for `z16`.

### `c18_3` — Parwat Colony, Ganesh Bazar & West Jaisinghpura Khor (`690 placements | 212/212 b | 439/439 rd`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-2800, -2400]`. Active commercial-residential hub along `Jamwa Ramgarh Road` (SH-55) encompassing Parwat Colony and Ganesh Bazar in western Jaisinghpura Khor.
- **Urban Fabric:** 212 ground-floor plots replaced 1:1 with commercial bazaar frontages along SH-55 and residential mohalla blocks fanning north and south, accented by stacked upper floors, rooftop utility bundles, shop awnings, tea-stall benches, 11 kV JVVNL poles, and parked local vehicles.
- **Road Network:** 439/439 road samples (100%) including 10 named `Jamwa Ramgarh Road` trunk segments. Northern lanes stitch cleanly to `z04` at `z = -2800`; the southern SH-55 junction at `(3272, -2400)` bridges directly into `c18_4`.

### `c18_4` — Jamwa Ramgarh Road Cut & North Amagarh Scarp (`354 placements | 4/4 b | 23/23 rd`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-2400, -2000]`. Dramatic 158 m relief jump — from `12.5 m` along the `Jamwa Ramgarh Road` cut (`z = -2390`) up a `45.5°` quartzite cliff face to the `171.0 m` northern Amagarh lookout crest at `(3310, -2040)`.
- **Highway-to-Wilderness Craft:** Preserves all 4 foothill building replacements and 100% of SH-55 road segments (`23/23`), adding a yellow-topped State Highway 55 kilometre milestone (`signage.reg.milestone.sh.a`) and whitewashed stone highway guard row (`roads.side.guard_stone_run_5m`) protecting the steep southern drop off the carriageway.
- **Rebuilt Ecology & Summit Vignette:** The northern drainage apron carries mature neem, sheesham, and umbrella kikar over dry grass and leaf-litter rings; as slopes steepen past `24°`, vegetation transitions to wind-bent crooked kikar, thorny ber, Euphorbia thor cactus, 3 m quartzite crags, and lightning-scarred deadwood snags. At the `171 m` summit crest `(3312, -2042)`, a stacked ochre-quartzite trekker cairn, rough-hewn sandstone lookout slab, and wind-sculpted young peepal reward climbers overlooking Jaisinghpura Khor.

### `c18_5` — Upper Amagarh Leopard Reserve Ridge & NE Nullah (`405 placements | wilderness | 132 kV corridor`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-2000, -1600]`. Pure Aravalli wilderness rising from a `33.8 m` monsoon-fed NE drainage nullah `(3585, -1915)` to a `179.5 m` SW quartzite cliff spine `(3460, -1615)` with `48.3°` cliff bands.
- **Ecological Stratification (Rebuilt from 48 → 405 placements):**
  - *NE Monsoon Nullah (`34–65 m`):* Buttressed and tall arjuna trees, dense jamun canopies, green sarkanda reeds, arching Aravalli bamboo clumps, emerald rock-moss caps, and mossy quartzite boulders marked by a forest-boundary cairn at `(3578, -1910)`.
  - *Mid-Slope Woodland (`65–140 m`):* Multi-tier dry-deciduous forest of mature neem, spreading sheesham, golden-shower amaltas, flat-topped kikar, thorny wild ber, sprawling lantana, fallen timber logs, and leaf-litter circles providing authentic leopard cover.
  - *SW Quartzite Spine (`140–179 m`):* 3 m crag outcrops, frost-split twin boulders, thor and prickly-pear cactus, skeletal deadwood snags, and a solitary vermilion-daubed Aravalli ridge shrine (`heritage.temple.shrine.small.b`) shaded by a mature summit peepal with a stacked-slate marker and forest-guard stone bench at `(3458, -1622)`.
- **Infrastructure:** Carries two 132 kV ridge transmission pylons cleanly across the northern crest.

### `c18_6` — Amagarh Leopard Reserve Trail & Forest Chowki (`419 placements | wilderness | 33/33 rd`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-1600, -1200]`, elev `67.0 m` (western reserve saddle) to `191.6 m` (SE peak). Traversed by `Amagarh Leopard Reserve Trail` (`cl=8`, 33/33 road samples covered).
- **Hero Reserve Setpieces (Rebuilt from 85 → 419 placements):**
  - *Central Forest Check-Post `(3380–3396, -1422..-1406)`:* Open-top forest-patrol 4×4 gypsy (`vehicles.car.jeep.thar.open.a`) parked on the gravel turnout, Amagarh Leopard Reserve trail-zone map board (`signage.wallart.map.park.a`), Rajasthan Forest Department wildlife-etiquette noticeboard, and a shaded sandstone tracker bench.
  - *Western Wildlife Water-Guzzler & Bhairon Saddle Shrine `(3236–3255, -1482..-1462)`:* Stone-lined seasonal water-guzzler basin (`heritage.water.well.open.a`) collecting monsoon runoff in the `70 m` hollow, paired with a wayside Bhairon rock shrine (`heritage.temple.shrine.small.a`) under a broad sacred peepal.
  - *Trail Wayfinding:* Four pairs of painted trailside guard stones and stacked quartzite cairns guide foot-patrols along `Amagarh Leopard Reserve Trail`, framed by 370 topographically stratified woodland, nullah, and quartzite-scarp placements.

### `c18_7` — Amagarh Fort Ruin Spur & Southern Ridge (`412 placements | wilderness | hero fort ruins`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-1200, -800]`. Steep southern Amagarh ridge climbing from `89.8 m` on the Galta-facing SW talus to `197.6 m` on the eastern crest `(3585, -1090)`.
- **Hero Setpiece — Amagarh Fort Ruins `(3510–3552, -1116..-1078, ~195 m)`:** Rebuilt as a multi-part historical Rajput hill-fort composition rather than a lone prop: a weathered round stone prow bastion (`heritage.fort.bastion.round.full.a`), a ruined square western watch-bastion (`heritage.fort.bastion.square.full.a`), two crenellated merlon curtain-wall runs and a surviving NW corner turret (`heritage.fort.merlon.run.a/b`, `corner.a`), a sandstone cenotaph plinth crowned by a four-pillared Rajput watch-chhatri (`heritage.chhatri.cenotaph.plinth.a` + `dome4.a`), a rock-cut garrison rainwater tanka well (`heritage.water.well.open.a`), collapsed lime-mortar masonry rubble piles spilling down both flanks, a gnarled peepal gripping the southern bastion, and a saffron-flagged fort-gate Devi shrine at the ruined western threshold.
- **Surrounding Ecology (Rebuilt from 53 → 412 placements):** 395+ slope-stratified kikar, dhok/neem, sheesham, amaltas, deadwood snags, thorny ber thickets, thor cactus, and quartzite crags anchor the ridge and drop naturally toward the Galta foothill mohallas in `c17_7`/`c17_8`.

### `c18_8` — East Valley Village, Shamshan & Vaishno Devi Trail (`233 placements | 63/63 b | 126/126 rd`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-800, -400]`, elev `71–95 m`. Sheltered valley floor south of the Amagarh massif where rural east-Jaipur villages meet `Shree Mata Vaishno Devi Trail`.
- **Village & Cultural Craft:** All 63 valley-floor footprints replaced 1:1 with vernacular stone-and-lime village houses, rooftop terrace bundles, a weathered timber bullock cart beside a fodder compound, India Mark II municipal handpumps, chai-tapri vending carts, and a central village chowk well shaded by sacred peepal.
- **Shamshan Precinct `(3310, -560)`:** On the quiet western valley margin, an open pillared stone cremation mandap (`heritage.chhatri.mandap.open.a`) sits inside a low broken stone-rubble boundary wall shaded by gnarled dusty-olive neem trees. Overhead, 132 kV lattice pylon #6 descends cleanly from the Amagarh ridge into the southern valley.

### `c18_9` — South Foothill Terrace & Way To Temple Village Edge (`243 placements | 16/16 b | 3/3 rd`)
- **Bounds & Relief:** `x ∈ [3200, 3600]`, `z ∈ [-400, 0]`. Sweeps from `66.6 m` on the NW valley floor up a steep `47.3°` hillock to `154.7 m` on the NE ridge approaching Shree Mata Vaishno Devi Mandir.
- **Transition Craft (Expanded from 58 → 243 placements):** Preserves all 16 village buildings and 100% of `Way To Temple` road segments (`3/3`), adding a masonry village-edge open well at `(3268, -352)`, a wayside vermilion Devi shrine at the `Way To Temple` foothill bend `(3468, -245)`, dry-stone agricultural terrace retaining walls (`vegetation.rock.stacked_border`), a worn quartzite goat-herder stepping path (`vegetation.rock.stepping_path`), and 180+ stratified foothill trees, scrub, and quartzite outcrops stepping down to the `z = 0` border with `z17`.

### `c19_3` — Jaisinghpura Khor Highway Belt, Petrol Pump, Weighbridge & Marble Yards (`949 placements | 279/279 b | 691/691 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-2800, -2400]`, elev `9–12 m`. The premier highway-craft hero chunk of Z05, carrying `Jamwa Ramgarh Road` (SH-55) east through Jaisinghpura Khor's industrial-commercial belt.
- **Highway Setpieces:**
  - *Petrol Pump Forecourt `(3654, -2722)`:* Canopy waiting-shed shelter over the diesel dispensing lane, parked fuel tanker refilling underground storage, red-white striped bollard pillars, and caged halogen floodlight masts for night visibility.
  - *Dharamkanta Weighbridge `(3682, -2752)`:* Weighbridge operator house (`market.service.weighbridge.house.a`), boom barrier, and queued stone-hauling truck checking marble loads.
  - *Highway Dhabas & Tyre Shops:* Plank dining tables (`furniture.table.dining_dhaba_plank`), outdoor tandoor kitchen prop, charpai seating, indigo tyre-repair signage, and truck parking yards.
  - *Marble & Stone-Cutting Yards `(3855, -2714)`:* Upright Dholpur and Makrana slab racks, cutting sheds, and stacked stone blocks.
- **Urban Fabric & Borders:** All 279 footprints replaced 1:1 with stacked bazaar/residential blocks, 100% road coverage (`691/691` samples), and clean northern border handoffs at `z = -2800` into `z04`.

### `c19_4` — East Jaisinghpura Khor Foothill Mohallas (`287 placements | 99/99 b | 169/169 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-2400, -2000]`. Residential mohallas and stone-worker lanes south of SH-55 climbing gently into the northern foothills of the Eastern Amagarh sanctuary (`c19_5`).
- **Urban Fabric:** All 99 procedural footprints replaced 1:1 with lime-plastered and brick homes, stacked upper storeys, terrace water tanks, 11 kV JVVNL distribution poles, sodium streetlamps, and local neem/kikar/date-palm/bougainvillea street edges. 169/169 road samples covered.

### `c19_5` — Eastern Amagarh Sanctuary Bowl & Seasonal Nullah (`394 placements | wilderness`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-2000, -1600]`. Sweeping sanctuary bowl rising from `23.3 m` at the NE monsoon nullah mouth `(3985, -1990)` to `115.5 m` on the SW quartzite tor `(3710, -1740)`.
- **Complete Rework (26 copy-pasted rocks → 394 ecological placements across 70 unique refs):**
  - *NE Seasonal Nullah & Crossing `(3920–3985, -1990..-1920)`:* Flood-polished quartzite stepping stones (`vegetation.rock.stepping_path`) bridging the seasonal channel, framed by buttressed arjuna, jamun, arching bamboo, green sarkanda reeds, and mossy boulders.
  - *Central Foothill Woodland Bowl:* Multi-tier dry-deciduous stands of mature neem, spreading sheesham, slender amaltas, umbrella kikar, compact gulmohar, leaf-litter rings, fallen timber logs, and thorny wild ber understories.
  - *SE Wildlife Salt-Lick Glade `(3858–3865, -1688..-1680)`:* Dry-stone forest reserve boundary wall remnant and rough fieldstone patrol bench tucked beneath mature neem shade.
  - *SW Quartzite Tor `(3712–3718, -1746..-1742)`:* High quartzite survey cairn and broad sun-warmed perch boulder overlooking the entire eastern sanctuary bowl, surrounded by 3 m crags, thor cactus, and skeletal dead snags.

### `c19_6` — Raghunath Watch-Post Spur & East Amagarh Trail (`415 placements | wilderness | 13/13 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-1600, -1200]`. Dramatic `149 m` descent from the `194.1 m` western ridge `(3610, -1215)` down `43.4°` quartzite cliffs to the `45.4 m` eastern valley floor `(3985, -1315)`.
- **Hero Setpiece — Raghunath Watch-Post Ruin Spur `(3620–3636, -1228..-1214, ~192 m)`:** Ruined square sandstone watch-post base (`heritage.fort.bastion.square.base.a`), surviving pointed Rajput doorway arch (`heritage.arch.pointed.a`), fragmentary crenellated merlon parapet (`heritage.fort.merlon.run.short.a`), and tumbled masonry rubble spilling down the eastern cliff.
- **Trail & Ecology (Rebuilt from 55 → 415 placements):** Preserves 100% of `Amagarh Leopard Reserve Trail` (`13/13` samples), enhanced with four ochre-and-white trail guard markers, a trail-corridor orientation map board, and a shaded sandstone saddle resting slab at `(3745, -1385)`. Nearly 400 topographically stratified trees, bushes, cactus, deadwood snags, and quartzite crags clothe the cliffs and eastern valley apron.

### `c19_7` — Amagarh High Plateau, Overlook Chhatri & Trail Descent (`435 placements | wilderness | 49/49 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-1200, -800]`. Houses the highest ground in Z05 (`198.7 m` at `3610, -1065`) across a broad upland plateau (`77` gentle `<10°` cells) dropping northeast to a `93.2 m` dry nullah crossing.
- **Hero Setpiece — Summit Overlook Chhatri & Hanuman Shrine `(3626–3648, -1076..-1064, ~196 m)`:** Eight-pillared sandstone overlook chhatri (`heritage.chhatri.dome8.a`), saffron-painted hilltop Hanuman shrine (`heritage.temple.shrine.small.b`), venerable summit peepal with leaf drift, and a west-facing panorama stone bench overlooking Jaipur.
- **Trail & Plateau Woodland (Rebuilt from 90 → 435 placements):** Preserves 100% of `Amagarh Leopard Reserve Trail` (`49/49` samples), adding a dry-nullah quartzite stepping-stone crossing at `(3945, -1165)`, three upland trekker cairns across the kikar-amaltas glade, and 385 ecologically tiered trees, understory thickets, deadwood snags, and cliff-rim crags.

### `c19_8` — Shree Mata Vaishno Devi Trail Pilgrim Ascent (`268 placements | 2/2 b | 11/11 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-800, -400]`. Sweeps upward from `86.1 m` on the western valley trailhead `(3610, -640)` to `185.0 m` on the SE temple ridge `(3910, -465)`.
- **Pilgrim Ascent Craft (Expanded from 40 → 268 placements):** Preserves both foothill structures and 100% of `Shree Mata Vaishno Devi Trail` (`11/11` samples), transforming the bare slope into an authentic Rajasthani hill-temple climb: a stone-walled pilgrim drinking-water pyau (`street.utility.pyau.a`) and wayside Mata shrine (`heritage.temple.shrine.small.a`) at mid-ascent `(3718–3726, -565..-558)`, three shaded pilgrim resting alcoves (sandstone benches paired with mature neem/peepal canopies and whitewashed guard stones at the lower trailhead, mid-slope bend, and `178 m` upper breath-catcher), and 219 slope-stratified Aravalli woodland and crag placements.

### `c19_9` — Shree Mata Vaishno Devi Hillock Mandir (`62 placements | 4/4 b | 22/22 rd`)
- **Bounds & Relief:** `x ∈ [3600, 4000]`, `z ∈ [-400, 0]`, summit elev `135–160 m`. The southeastern hilltop pilgrimage crown of Z05, reached via `Shree Mata Vaishno Devi Trail` and `Way To Temple` (`22/22` road samples covered).
- **Hero Temple Complex `(3622, -356)`:** Replaces all 4 summit footprints with a complete Rajasthani hilltop mandir compound — stepped sandstone plinths, shikhara superstructure, arched courtyard gateways, devotional brass diya stands for warm golden/night illumination, sacred peepal shade, and an interior Makrana marble sanctum (`decor.mandir.marble_makrana`). Southern approach tracks stitch cleanly at `z = 0` into `z17`.

---

## 3. Neighbor Border Stitching Decisions

- **North (`z04` Amber & NE Ridge Wilds, `z = -2800`):** `Jamwa Ramgarh Road` (SH-55) in `c18_3`/`c19_3` and Jaisinghpura Khor collector lanes terminate flush at `z = -2800` with aligned headings and zero overhanging AABBs.
- **West (`z08`, `z12`, `z16`, `x = 2800`):** SH-55 approach in `c17_4`, foothill hamlet lanes in `c17_3`, and dense Surajpol/Galta Gate mohalla streets in `c17_7`, `c17_8`, `c17_9` meet `x = 2800` cleanly without gaps or cross-border collisions.
- **South (`z17` Galtaji South & Agra Road, `z = 0`):** Galta Gate / Agra Road marble-belt connectors (`c17_9`), east-valley village tracks (`c18_9`), and `Way To Temple` approach (`c19_9`) terminate flush at `z = 0`.
- **East World Edge (`x = 4000`):** All wilderness placements in `c19_5`, `c19_6`, `c19_7`, `c19_8` respect a strict `≥ 3 m` inward buffer from `x = 4000` (G3d verified).

---

## 4. Honest Weaknesses & Trade-Offs

1. **Catalog-Only Compositions (0 Custom `handmade_z05` Recipes):** All 7,791 placements use verified entries from `public/assets/objects/index.json` (227 unique refs). While the petrol pump canopy, Dharamkanta weighbridge, marble-cutting yards, shamshan, and Amagarh/Raghunath fort ruins are richly composed from multi-part catalog kits, bespoke Pollinations-textured `handmade_z05` signboards (e.g., Hindi/English *Amagarh Leopard Reserve Gate* or *Jaisinghpura Khor Dharamkanta*) would further elevate close-up readability.
2. **Facade-Forward Enclosures on Dense Small Footprints:** In `c17_9` (445 buildings) and `c19_3` (279 buildings), smaller mohalla plots use facade-forward wall + upper-storey + rooftop-bundle compositions rather than 4-sided enclosed walkable interiors so chunk draw calls remain healthy for real-time streaming.
3. **Transition Chunks vs. Core Sanctuary Density:** `c18_9` (243) and `c19_8` (268) were deliberately kept leaner than the 400+ placement core Amagarh sanctuary chunks (`c18_5`–`c18_7`, `c19_5`–`c19_7`) to preserve sightlines along `Way To Temple` and `Shree Mata Vaishno Devi Trail` and keep valley-edge farms visually open.
4. **Headless SwiftShader Capture Streaming:** Under CPU-only software WebGL, high-density chunks (`c17_9`, `1,136` placements) take longer to finish streaming than moderate chunks; all captures in `research/qa/part2-z05/` are genuine in-engine HUD captures with zero console errors.


---

## 5. Hero Setpiece & Micro-Site Composition Ledger

Every major landmark and roadside vignette in Z05 is built as a deliberate multi-object composition grounded to real East Jaipur geography rather than a single isolated prop. Below is the part-by-part architectural and spatial ledger for Z05's ten signature setpieces:

### 5.1 Jamwa Ramgarh Road (SH-55) Petrol Pump Forecourt (`c19_3`, `3654, -2722`, elev `10 m`)
- **Context:** Eastbound heavy-vehicle fuel stop serving marble haulers and stone-quarry tippers exiting Jaisinghpura Khor along State Highway 55 toward Jamwa Ramgarh.
- **Composition:** Anchored by a wide forecourt canopy shelter (`street.shelter.waitingshed.a`) spanning the diesel dispensing lane, paired with a parked bulk fuel tanker (`vehicles.truck.tanker.fuel.a`) angled toward the underground tank fill-ports, red-and-white striped concrete safety bollard pillars (`walls_gates.pillar.painted_stripes.bollard_pillar_150`) protecting the island edges, and caged halogen floodlight masts (`lights.post.flood.cage.a`) that throw crisp white-amber pools across the tarmac at night.
- **Sightline & Edge Decision:** Set back `8 m` from the SH-55 carriageway centerline so approaching players from Ramgarh Mod (`c17_4` → `c18_3` → `c19_3`) read the lit canopy silhouette 180 m down the straightaway before pulling onto the apron.

### 5.2 Jaisinghpura Khor Dharamkanta Weighbridge (`c19_3`, `3682, -2752`, elev `10 m`)
- **Context:** Mandatory axle-load verification station along the Agra Road / Jamwa Ramgarh stone-and-marble belt, where overloaded Dholpur sandstone and Makrana marble trucks weigh in before hitting the highway.
- **Composition:** Centered on the weighbridge operator cabin (`market.service.weighbridge.house.a`), flanked by a painted access boom, a queued heavy haulage truck, perimeter stone-rubble verge markers, and overhead 11 kV service drops tying into the Jaisinghpura Khor feeder line.

### 5.3 Highway Dhabas, Truck Yards & Tyre-Puncture Bays (`c19_3` & `c17_9`)
- **Context:** The authentic social spine of Jaipur's eastern highway exits — open-air truck-driver eateries and 24-hour puncture repair sheds clustered along SH-55 in Jaisinghpura Khor (`c19_3`) and the Galta Gate / Agra Road (NH-21) fringe (`c17_9`).
- **Composition:** Plank dining tables (`furniture.table.dining_dhaba_plank`), worn wooden benches (`furniture.bench.dhaba_plank_worn`), an outdoor tandoor kitchen unit (`kitchen_bath.*`), marigold-and-indigo tyre shop signboards (`signage.shop.tyre.a`), stacked worn truck tyres (`market.service.tire.stack.a`), and parked trucks/autos tucked off the asphalt onto ochre-dust pullouts.

### 5.4 Agra Road & Jaisinghpura Khor Marble-Cutting Yards (`c17_9` `2862, -32` & `c19_3` `3855, -2714`)
- **Context:** East Jaipur's renowned stone-working belt where raw quarry blocks are gang-sawn into slabs and leaned upright in dusty open yards.
- **Composition:** Dressed Dholpur sandstone ashlar slabs (`walls_gates.wall.sandstone_ashlar.h220_w3`) racked on edge in parallel rows, framed by corrugated yard sheds, perimeter rubble walls, stone-dust verge piles, and heavy goods vehicles backed into the loading aprons.

### 5.5 Amagarh Fort Ruin Crown (`c18_7`, `3510–3552, -1116..-1078`, elev `194–197 m`)
- **Context:** Historic 18th-century Rajput hill-fort ruins perched on the high southern crest of the Amagarh massif, guarding the eastern passes above Galta Gate and Surajpol.
- **Composition:** Multi-part defensive silhouette composed from a weathered round stone prow bastion (`heritage.fort.bastion.round.full.a`) overlooking the eastern drop, a square western watch-bastion (`heritage.fort.bastion.square.full.a`), two crenellated merlon curtain-wall runs (`heritage.fort.merlon.run.a/b`) and a surviving NW corner turret (`heritage.fort.merlon.corner.a`), a central sandstone cenotaph plinth topped with a four-pillared Rajput watch-chhatri (`heritage.chhatri.cenotaph.plinth.a` + `heritage.chhatri.dome4.a`), a rock-cut garrison rainwater tanka well (`heritage.water.well.open.a`), collapsed masonry rubble piles spilling down both scarps, a centuries-old peepal gripping the southern bastion stonework, and a saffron-flagged fort-gate Devi shrine at the ruined western threshold.

### 5.6 Raghunath Watch-Post Spur (`c19_6`, `3620–3636, -1228..-1214`, elev `192 m`)
- **Context:** Forward Rajput outpost on the eastern ridge spur above the Amagarh Leopard Reserve eastern trail, controlling sightlines down into the `45 m` eastern valley.
- **Composition:** Ruined square sandstone bastion base (`heritage.fort.bastion.square.base.a`), a surviving weathered pointed Rajput doorway arch (`heritage.arch.pointed.a`), fragmentary crenellated merlon parapet (`heritage.fort.merlon.run.short.a`) clinging to the northern cliff lip, and tumbled rubble talus feeding into the `43°` eastern scree below.

### 5.7 Amagarh Leopard Reserve Check-Post, Water-Guzzler & Bhairon Saddle (`c18_6`, `3236–3396, -1482..-1406`)
- **Context:** Working wildlife-reserve checkpoint on `Amagarh Leopard Reserve Trail` (opened May 2022 across 1,524 ha of Aravalli dry-deciduous forest).
- **Composition:** At the central check-post (`3380–3396, -1422..-1406`), an open-top forest-patrol 4×4 gypsy (`vehicles.car.jeep.thar.open.a`), trail-zone map board (`signage.wallart.map.park.a`), Rajasthan Forest Department noticeboard (`signage.poster.noticeboard.a`), and sandstone tracker bench. Down on the `70 m` western saddle (`3236–3255, -1482..-1462`), a stone-lined seasonal wildlife water-guzzler basin (`heritage.water.well.open.a`) sits beside a wayside Bhairon rock shrine (`heritage.temple.shrine.small.a`) shaded by a broad sacred peepal.

### 5.8 Amagarh Summit Overlook Chhatri & Hanuman Shrine (`c19_7`, `3626–3648, -1076..-1064`, elev `195–198 m`)
- **Context:** Highest vantage point in Z05, looking west across the entire Walled City skyline and east over the quiet rural valleys.
- **Composition:** An eight-pillared sandstone overlook chhatri (`heritage.chhatri.dome8.a`), saffron-painted hilltop Hanuman shrine (`heritage.temple.shrine.small.b`), venerable summit peepal with fallen leaf drift, and a west-facing panorama stone bench framed by upland kikar-amaltas woodland.

### 5.9 East Valley Shamshan & Village Chowk (`c18_8`, `3310–3495, -560..-545`, elev `71–82 m`)
- **Context:** Traditional Rajasthani valley-floor settlement along `Shree Mata Vaishno Devi Trail`, preserving the spatial separation between the inhabited village chowk and the quiet western cremation ground.
- **Composition:** The shamshan features an open pillared stone cremation mandap (`heritage.chhatri.mandap.open.a`) enclosed by a low broken stone-rubble wall (`walls_gates.wall.stone_rubble.broken_gap`) under gnarled dusty-olive neem trees. East of the trail, the village chowk anchors around a masonry well, sacred peepal, India Mark II cast-iron handpump, weathered timber bullock cart, and vernacular stone-and-lime dwellings.

### 5.10 Shree Mata Vaishno Devi Pilgrim Ascent & Hilltop Mandir (`c19_8` → `c19_9`, `3622, -356`, elev `135–160 m`)
- **Context:** Devotional hillside pilgrimage spine ascending from the east valley floor up `Shree Mata Vaishno Devi Trail` and `Way To Temple`.
- **Composition:** In `c19_8`, three shaded pilgrim resting alcoves (sandstone benches under neem/peepal canopies with whitewashed trail guard stones) punctuate the climb alongside a stone drinking-water pyau (`street.utility.pyau.a`) and mid-slope Mata shrine. At the `c19_9` summit, the mandir compound integrates stepped sandstone plinths, shikhara superstructure, courtyard gateways, brass diya stands, and an interior Makrana marble sanctum (`decor.mandir.marble_makrana`).

---

## 6. Palette, Dust Law & Time-of-Day Lighting Notes

Following `fleet/reports/part1-w22-THEME.md`, Z05 transitions smoothly between two palette regimes:
- **Bazaar & Highway Spines (`c17_7`–`c17_9`, `c18_3`, `c19_3`, `c19_4`):** Sun-faded Jaipur terracotta/pink lime plaster, ochre Dholpur sandstone dust along lower wall plinths, weathered asphalt carriageways, bright signage accents (marigold tyre boards, indigo dhaba signs, yellow-topped SH-55 milestones), and warm sodium streetlamp pools (`t = 21.5`) contrasting against cool twilight shadows.
- **Aravalli Highlands & Reserve Wilds (`c18_4`–`c18_7`, `c19_5`–`c19_8`):** Dusty-olive kikar and neem foliage, silver-ochre dry winter grass, iron-stained quartzite crags, sun-bleached deadwood snags, and intentionally unlit ridge slopes at night so the hilltop mandir diyas and distant city glow read with authentic Rajasthani desert-hill contrast.

---

## 7. Bespoke `handmade_z05` Multi-Part PBR Hero Assets & GTA-6 Density Pass (8,721 Placements)

To elevate Z05 from generic kitbash reuse to signature East Jaipur landmark silhouettes, ten bespoke multi-part PBR recipes were authored in `public/assets/objects/catalog/handmade_z05/` (all passing `tools/objects/qa_objects.py --category handmade_z05` with **0 errors, 0 warnings**, **27 live placements**, and **0 orphans**):

| Recipe ID | Class | Tris (LOD0/1/2) | Deployed Count & Chunks | Architectural Role |
|---|---|---|---|---|
| `handmade_z05.fort.amagarh_watchtower.ruin.a` | `hero` | `328 / 80 / 40` | ×3 (`c18_7` ×2, `c19_6` ×1) | Octagonal battered Dholpur-sandstone Rajput watchtower ruin with crenellated parapet, jharokha slits, and weathered masonry crown on Amagarh Fort & Raghunath Spur |
| `handmade_z05.gate.amagarh_reserve.arch.a` | `hero` | `452 / 108 / 60` | ×2 (`c18_6`, `c19_6`) | Rajasthan Forest Department Amagarh Leopard Reserve timber-and-stone entrance archway with inward-leaning diagonal knee braces, slate signboard fascia, and masonry plinth piers |
| `handmade_z05.highway.dhaba_charpai_canopy.a` | `hero` | `600 / 44 / 24` | ×3 (`c19_3`, `c18_3`, `c18_8`) | SH-55 roadside dhaba bamboo-and-tarpaulin dining pergola over woven charpais, tandoor counter, and warm hanging bulb string |
| `handmade_z05.highway.dharamkanta_gantry.a` | `hero` | `132 / 72 / 36` | ×2 (`c19_3`, `c19_4`) | Steel highway weighbridge (dharamkanta) overhead gantry frame, digital readout fascia, and recessed concrete weigh-deck pit |
| `handmade_z05.highway.petrol_canopy.sh55.a` | `hero` | `300 / 36 / 24` | ×2 (`c19_3`, `c17_9`) | Indian highway fuel-station double-bay steel canopy with red/saffron fascia trim, illuminated soffit downlights, and twin fuel-dispenser islands |
| `handmade_z05.industrial.marble_slab_rack.a` | `default` | `96 / 60 / 60` | ×5 (`c19_3` ×2, `c17_9` ×2, `c19_4` ×1) | Heavy A-frame steel stockyard rack holding angled Makrana marble and Kota stone slabs for SH-55 marble yards |
| `handmade_z05.industrial.stone_gangsaw_shed.a` | `hero` | `132 / 60 / 36` | ×2 (`c19_3`, `c17_9`) | Corrugated-tin open-bay Aravalli stone-cutting gangsaw shed with overhead steel I-beam hoist and slurry trough |
| `handmade_z05.reserve.leopard_machan_tower.a` | `hero` | `400 / 24 / 24` | ×4 (`c18_5`, `c18_6`, `c18_7`, `c19_5`) | Elevated Forest Department timber wildlife-observation machan tower on braced sal-wood stilts with thatched sunshade roof and access ladder |
| `handmade_z05.temple.vaishno_torana.gate.a` | `hero` | `936 / 104 / 52` | ×2 (`c19_9`, `c19_8`) | Carved Makrana marble & pink sandstone Vaishno Devi pilgrimage torana archway with fluted pillars, stepped chhatri finials, and hanging temple bell |
| `handmade_z05.village.shamshan_pyre_platform.a` | `hero` | `108 / 36 / 24` | ×2 (`c18_8` ×2) | Raised lime-plastered stone cremation platform with cast-iron pyre grate rails inside the East Valley shamshan compound |

### Sanctuary Density & Pilgrim Precinct Upgrade
- **Amagarh Leopard Reserve Wilderness (`c18_4`–`c18_7`, `c19_5`–`c19_7`):** Raised all 7 reserve chunks to **510–525 placements/chunk** (`c18_4`: 510, `c18_5`: 515, `c18_6`: 525, `c18_7`: 525, `c19_5`: 510, `c19_6`: 520, `c19_7`: 515), matching Z02 Nahargarh Sanctuary ecological density. Every placement is stratified by actual DEM heightfield elevation and slope: seasonal nullah arjuna/peepal/bamboo/sarkanda reeds in low washes, kikar/neem/amaltas/ber glades on mid colluvial benches, and iron-stained Aravalli quartzite crags, Euphorbia thor, deadwood snags, and dry-stone check-dams along steep scarps.
- **Vaishno Devi Mandir Summit Precinct (`c19_9`):** Expanded to **200 placements** with dual Makrana torana gateways, prasad/chappal-stand forecourt stalls, brass diya lamps, stone pilgrim stair balustrades, shaded parikrama benches, and summit peepal/banyan groves.
- **Authorship Integrity:** **8,721 / 8,721 (100.00%)** unique `why` explanations across **244** verified catalog refs, **0** duplicate `why` strings, **0** repeated 5-word tails, **100.0% building coverage (`1,381/1,381`)**, and **100% road coverage** across every chunk with roads.

---

## 8. Visual Verification & ObjectLab Inspection Log

All newly authored hero assets and key Z05 vistas were visually rendered and inspected in headless Chromium (`/objectlab` and in-engine HUD captures grounded to exact `Heightfield.heightAt(x, z)` elevations):
1. **ObjectLab Hero Asset Audit:** Inspected `amagarh_watchtower.ruin.a`, `vaishno_torana.gate.a`, `petrol_canopy.sh55.a`, and `amagarh_reserve.arch.a`. Visual inspection caught outward-tilting knee braces on `amagarh_reserve.arch.a`; corrected their rotation (`rz = -34°` left / `+34°` right) so both braces seat cleanly inward from the piers into the overhead lintel beam, then rebuilt LODs and re-verified zero QA errors.
2. **In-Engine Multi-Time-of-Day Vista Audit:** Inspected `c18_7` Amagarh Fort watchtowers (day), `c18_6` Amagarh Reserve entrance arch + hillside leopard machan (day), `c19_3` SH-55 petrol canopy, dharamkanta gantry, and dhaba corridor (day & night — confirming warm emissive soffit downlights at night), and `c19_9` Vaishno Devi Mandir torana precinct (day & golden hour — confirming warm sandstone/Makrana lighting, clean terrain grounding, and zero floating geometry).


---

## Part 5 (Work Order 4) — GTA-6 Ground & World Rebuild Record

### Look Bible & Material Identity (`z05` — Eastern Hills & Agra Road Wilds)
- **Corridor & Ridge Contrast:** Contrasts the working-class stone/marble freight and dhaba corridor along SH-55 / Agra Road (`c17_7`–`c17_9`, `c19_3`–`c19_4`) against the rugged Aravalli quartzite ridges of Amagarh Fort (`c18_7`) and the Vaishno Devi pilgrim trail (`c19_8`–`c19_9`).
- **Bespoke `handmade_p5w4` Deployments:** Added `handmade_p5w4.fort.aravalli_bastion_wall.a` (`#a37b58`) flanking Amagarh watchtowers, `handmade_p5w4.dhaba.highway_pavilion.a` and `handmade_p5w4.highway.sh55_milestone_pylon.a` along Agra Road / SH-55, `handmade_p5w4.temple.aravalli_shrine_chhatri.a` on pilgrim overlooks, and `handmade_p5w4.ground.road_kerb_apron.a` / `kota_plaza_slab.a` on flat urban aprons.
- **Ground & Slope Repair:** Eliminated chopped/floating/buried road segments across `c17_7`, `c17_8`, `c17_9`, and `c19_3`, driving `z05` road `Bmid+Fmid` from **73.76% (1,209/1,639)** down to **0.13% (2/1,563)**. Removed horizontal plaza/apron slabs on steep hillsides (`> 6.5%` grade) after native-vision inspection caught corner overhangs on `st11`, `lm06`, and `wg05`.
- **Night Readability:** Warm sodium streetlight pools, illuminated petrol/dhaba canopies, and shrine lamps make both the highway corridor and hillside settlements clearly readable at `t=21.5`.
- **Final Verification:** `qa_zones.py --zone z05` = **0 errors** (8,623 placements, down from 385 errors); `grade_w4.py` = **0.13% Bmid+Fmid**; native-vision verified across Day (`t=10`), Night (`t=21.5`), and Golden Hour (`t=17.5`).

- **Pass 2 Quality Overhaul:** Upgraded all 8 `handmade_p5w4` hero recipes to 120–336 tris (with `anchors.lightEmit` night pools on 6 recipes), resolved the final 2 steep-slope road outliers (`c17_8[106]` and `c18_6[14]`) to achieve **0.00% road `Bmid+Fmid`** (`0/1,574`), restored all 3 missing `G2` plots (`c17_9` b112, `c18_3` b192, `c19_3` b171), bridged all 11 `G4` road gaps (`c17_4`/`c17_9`/`c18_3`/`c19_3`), cleared all `G6a/b/c` warnings, and enriched sparse corridors (`c17_3`, `c17_5`, `c17_6`, `c17_7`, `c18_8`, `c19_6`, `c19_7`) with warm streetlights, upgraded `handmade_p5w4` heroes, and Aravalli flora. Final Pass-2 gates: `qa_zones.py --zone z05` = **0 errors, 0 warnings** (8,832 placements, 100% buildings, 100% roads); `grade_w4.py` = **0.00% road `Bmid+Fmid`** (`0/1,574`).

### Pass 3 Quality Overhaul Update
- Deployed 3 new `handmade_p5w4` hero recipes across `z05`: `agra_road_dhaba_sign.a` illuminated highway gantry signs along SH-55 / NH-21 Agra Road (`c17_4`, `c17_5`, `c17_7`, `c17_8`, `c17_9`, `c18_8`, `c19_3`, `c19_4`), `chai_tapri_kiosk.a` roadside stalls, and `amber_stepped_bastion.a` watch-bastions crowning Amagarh & Galta ridges (`c17_6`, `c18_9`, `c19_8`, `c19_9`).
- Eliminated all barren chunks in `z05`: `c17_6` (`67 -> 270`), `c17_5` (`71 -> 270`), `c17_3` (`113 -> 285`), `c19_9` (`202 -> 310`), `c18_9` (`239 -> 320`), `c18_8` (`246 -> 345`), `c17_4` (`254 -> 355`), `c19_8` (`275 -> 325`) (`9,859` total placements, `qa_zones` 0 errors / 0 warnings).
- Crushed `z05` root burial/float from `3.75%` -> **`0.23%`** (18/7,862 roots) while holding road `Bmid+Fmid` at **`0.00%`** (`1,574` roads).

### Pass 4 Mastercraft Upgrade
- Upgraded all **10 `handmade_z05` hero recipes** (`amagarh_watchtower`, `amagarh_reserve.arch`, `dhaba_charpai_canopy`, `dharamkanta_gantry`, `petrol_canopy.sh55`, `marble_slab_rack`, `stone_gangsaw_shed`, `leopard_machan_tower`, `vaishno_torana.gate`, `shamshan_pyre_platform`) with bespoke 256×256 PBR textures (`tex/handmade_p5w4/*.png`), 3 named color variants each, and warm 2200K `anchors.lightEmit` night pools (`qa_objects.py --category handmade_z05`: 10/10 PASS, 0 errors, 0 warnings).
- Deployed 30 new Pass-4 hero landmarks across `z05` (`aravalli_retaining_parapet.a` along steep Agra Road / Amagarh cuts, `jaipur_auto_stand_shelter.a`, `amber_baori_pavilion.a`, `kanak_mughal_chabutra.a`) with dual-gate terrain grounding (`9,889` total placements; `qa_zones.py --zone z05`: **0 errors, 0 warnings**; `grade_w4.py`: **0.00% road `Bmid+Fmid`**, **`0.23%` roots**).

### Pass 5 Mastercraft Upgrade
- Reinforced all under-placed `handmade_z05` highway, fort, industrial, and temple landmarks (`petrol_canopy.sh55.a` in `c17_8`/`c19_4`, `dharamkanta_gantry.a` in `c17_9`/`c18_8`, `stone_gangsaw_shed.a` in `c17_7`/`c19_3`, `vaishno_torana.gate.a` in `c19_8`/`c17_4`, `amagarh_reserve.arch.a` in `c17_5`/`c17_6`).
- Added variant-cycled night-readability sandstone lanterns, warm sodium streetlamps, and resting benches across sparse ridge/corridor chunks (`c17_3`, `c17_5`, `c17_6`, `c17_7`, `c18_9`, `c19_8`, `c19_9`) (`9,969` total placements; `qa_zones.py --zone z05`: **0 errors, 0 warnings**; `grade_w4.py`: **0.00% road `Bmid+Fmid`**, **`0.23%` roots**).
