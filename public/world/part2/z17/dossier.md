# Zone Z17 Dossier — Galtaji South & Agra Road

**Zone ID:** `z17` | **Chunks:** 9 (`c17_10`–`c19_12`, 1.2 km × 1.2 km, world `x ∈ [2800, 4000]`, `z ∈ [0, 1200]`) | **Total Placements:** 10,989

## Research & Urban Morphology Grounding

Field research (`notes.md`) anchors Zone Z17 along Jaipur's historic eastern gateway where the flat walled-city fringe transitions into the rugged Aravalli ridge housing Galtaji (the ancient Monkey Temple) and the Surya Mandir crest. Primary real-world street anchors verified directly from the chunk road polylines (`rd`) and geographic mapping (`26.9178–26.9318° N, 75.8414–75.8570° E`):
- **Jamwa Ramgarh Road (SH-55) & Agra Road / Ghat Ki Guni Connector:** The multi-lane arterial backbone carrying pilgrim coaches, RSRTC city buses, Vikram tempos, and freight traffic from Galta Gate (`c17_10`) south-east past Goverdhan Puri (`c17_11`) and Surya Nagar (`c17_12`) into the bustling pilgrim-lodge, bus-ticket, and prasad corridor (`c18_12`) and up the valley neck (`c19_12`).
- **Galta Gate, Rishi Galav Nagar & Automobile Nagar:** Dense 1–3 storey mohallas, dharamshalas, repair workshops, timber/metal yards, and chai tapris lining the western arterial spine (`c17_10`, `c17_11`, `c17_12`).
- **Lal Dungri & Aravalli Foothills:** Rocky ridge flanks rising from `50 m` to `158 m` across `c18_10`, `c18_11`, `c19_10`, and `c19_11`, clothed in crooked kikar, thorny ber scrub, quartzite boulders, hillside ashrams, and hilltop sandstone chhatri lookouts.
- **Galtaji South Valley Approach (`c19_12`):** The climbing sacred approach rising from `75 m` to `141 m`, distinguished by stone pilgrim flights, real Jaipur **monkey-guard railings and curved anti-climb iron coping** protecting dharamshala parapets from macaques, roasted peanut/chana monkey-feed carts, lac bangle and marigold phool-mala stalls, and the sandstone Galtaji South Gate / Hanuman Shrine courtyard.

## Per-Chunk Placement Summary

| Chunk | District / Character | Placements |
| :--- | :--- | ---: |
| `c17_10` | Galta Gate & Rishi Galav Nagar | 1,746 |
| `c17_11` | Goverdhan Puri, Lal Dungri West & Automobile Nagar | 1,546 |
| `c17_12` | Surya Nagar, Mandi Khatikan Fringe & Agra Rd Connector | 1,256 |
| `c18_10` | Rishi Galav Foothills & Northern Aravalli Slope | 230 |
| `c18_11` | Goverdhan Puri East & Lal Dungri Slope | 1,009 |
| `c18_12` | HERO — Agra Road Pilgrim-Lodge & Prasad Corridor | 1,922 |
| `c19_10` | Aravalli Galta Ridge Forest & Summit Chhatri | 453 |
| `c19_11` | Galtaji Hill-Foot Ashram & Shrine Lanes | 364 |
| `c19_12` | HERO — Galtaji South Valley Approach & Hanuman Shrine | 2,463 |
| **Total** | **Zone Z17 (9 chunks)** | **10,989** |

## c17_10 — Galta Gate & Rishi Galav Nagar (North-West Pilgrim Gateway)

Chunk `c17_10` (`x ∈ [2800, 3200]`, `z ∈ [0, 400]`, elevation `50.1–123.5 m`) anchors the north-west entrance of Zone Z17 immediately outside **Galta Gate Thana** where **Jamwa Ramgarh Road (SH-55)** sweeps south-southeast from `z16` (Surajpole / Bani Park fringe) into east Jaipur. Along the divided 16 m arterial (`rd3`–`rd10`, `rd43`), budget pilgrim lodges, bus-ticket kiosks, auto-stands, and marigold/bangle carts serve visitors bound for Galtaji Dham, while behind the corridor dense 2–3 storey residential lanes of **Rishi Galav Nagar** climb east toward the rocky Aravalli foothill base.

- **Jamwa Ramgarh Road & Pilgrim Transit Hub (`rd3`–`rd10`, `rd43`, `61` trunk + `32` arterial + `568` lane modules):** Re-laid with `roads.seg.4l_14m_5m_median` and `roads.seg.2l_7m_5m_dashed` in `dusty_dry` and `jaipur_pink_kerb` finishes, flanked by the Galta Gate shared auto-stand (`street.shelter.autostand.b`), JCTSL/RSRTC bus-stop pole, a paused RSRTC state bus, Vikram tempo, and chai/peanut-chana tapris.
- **Galta Gate Roadside Hanuman Shrine Chowk (`x ~ 2845–2852, z ~ 262–272`):** Hand-composed pilgrim punctuation featuring a Karauli red-sandstone 4-pillar chhatri (`heritage.chhatri.dome4.b`), three-bell temple gantry, stone deep-stambh lamp tower, sandstone tulsi planter, and adjacent marigold phool-mala & Bandhani lac-bangle carts.
- **Multi-Storey Pilgrim-Lodge Strip & Rishi Galav Nagar Mohallas (`644/644` footprints covered, `287` stacked upper storeys, `58` rooftop mumties/copings):** Ground-floor commercial frontages alternate heritage haveli panels, rolling steel shutters, cusped arches, and weathered pink/sandstone plaster; upper floors shift paler (`stained_cream`, `sun_ochre`, `chuna_white`) per the Theme Bible height-of-dust rule and are crowned with Jaipur kangura coping, anti-climb spikes, and concrete/pink terrace mumties. Eastern foothill houses (`y >= 68 m`) transition to Aravalli stone-rubble and exposed kiln-brick masonry.
- **Street Life, Interiors & Night Contrast (`38` streetlamps, `18` native trees, `34` shop/street props):** Visible kirana/prasad counters, rail/bus ticket boards (`signage.biz.money.a`), striped bazaar awnings, JVVNL 250kVA plinth transformer, municipal handpump, parked Activa/auto/e-rickshaw/thela, and 3000K warm cobra lamps paired with 6500K cool arterial/shop LEDs.
- **Border Stitching (SPEC §8):** Nine north-edge lanes stitch cleanly to `z = 0` (`z05`), six west-edge roads including Jamwa Ramgarh Road (`rd4`, `rd43`) stitch to `x = 2800` (`z16`), and nine south-edge roads continue seamlessly into `c17_11` at `z = 400`.

## c17_11 — Goverdhan Puri, Lal Dungri West & Automobile Nagar

Chunk `c17_11` (`x ∈ [2800, 3200]`, `z ∈ [400, 800]`, elevation `48.9–67.1 m`) carries **Jamwa Ramgarh Road (SH-55)** diagonally from `(2890, 400)` to `(3105, 800)` right through the heart of east Jaipur's workshop and residential fabric. The arterial frontage hosts **Automobile Nagar** motor-repair bays, welding shops, and pilgrim lodges, while the west and east flanks open into the dense 2–3 storey mohallas of **Goverdhan Puri** and **Lal Dungri West**.

- **Jamwa Ramgarh Road & Workshop Corridor (`102` trunk + `195` feeder + `375` lane modules):** Re-laid along all 100 real road polylines with `roads.seg.4l_14m_5m_median` and `roads.seg.2l_7m_5m_dashed` on the SH-55 spine and `roads.seg.walled_4m_5m`/`service_5m_5m` in the workshop yards and mohalla lanes.
- **Automobile Nagar Repair Row (`x ~ 2948–3064, z ~ 492–738`):** Anchored by heavy garage rolling shutters (`rolling_shutter_small.garage_280`), raw RCC and soot-brick bays, a parked 7 m goods truck, Tata Ace mini-truck, parts-laden cargo auto, roadside puncture/pump stand, JVVNL 250kVA plinth transformer, mechanics' chai tapri, and a truckers' dhaba menu easel.
- **Goverdhan Puri Shiv Mandir Chowk (`x ~ 2866–2882, z ~ 638–650`):** Neighborhood religious focal point composed of a sandstone jaali pavilion (`heritage.chhatri.jali.a`), saffron dhwaja flagstaff, mature neem shade canopy, municipal handpump, and a morning marigold garland cart.
- **Multi-Storey Residential & Lodge Fabric (`499/503` footprints covered, `252` stacked upper floors, `60` rooftop mumties/copings):** Varied across 13+ distinct ground wall recipes (`pink_weathered`, `pink_peeling`, `lime_white`, `brick_painted`, `brick_red`, `mixed_patch`, `sandstone_ashlar`, `stone_rubble`, `precast_rcc`, `heritage.haveli.*`) with paler sun-faded upper storeys, terrace mumties, bottle-glass and anti-climb roof coping, and `33` warm/cool streetlamps + `11` native trees.
- **Border Stitching (SPEC §8):** Connects seamlessly north to `c17_10` (`z = 400`), south to `c17_12` (`z = 800`), east to `c18_11` (`x = 3200`), and west across `x = 2800` into `z16` within 2 m of the border.

## c17_12 — Surya Nagar, Mandi Khatikan Fringe & Agra Road Connector

Chunk `c17_12` (`x ∈ [2800, 3200]`, `z ∈ [800, 1200]`, elevation `58.7–67.2 m`) forms the south-west corner of Zone Z17 where **Jamwa Ramgarh Road (SH-55)** sweeps east into the Agra Road pilgrim-lodge corridor (`c18_12`) and a busy east-west tertiary artery links **Ghat Gate / Mandi Khatikan** through **Surya Nagar** toward **Transport Nagar & Agra Road** (`z25`).

- **Dual Arterial Network (`30` trunk + `114` tertiary/feeder + `472` lane modules):** Covers all 100 real road polylines with `roads.seg.4l_14m_5m_median` on the NE SH-55 bend, `roads.seg.2l_7m_5m_dashed` along the southern Surya Nagar / Agra Road feeder (`rd3`–`rd49`), and `roads.seg.walled_4m_5m` through the inner mohallas.
- **Surya Nagar Pilgrim Dharamshala & Ticket Plaza (`x ~ 2932–3015, z ~ 1118–1138`):** Anchored by a Jaipur-pink haveli pol entrance (`heritage.haveli.doorway.pol.a`), festive marigold bunting, Agra-Road rail/bus ticket and E-Mitra boards, a Jaipur city bus and waiting e-rickshaw, and evening jalebi/kachori, Jaipur lac bangle, and golgappa chaat carts.
- **Jamwa Ramgarh Road Entry Auto-Stand (`x ~ 3148–3164, z ~ 868–882`):** Shared auto-stand shelter (`street.shelter.autostand.d`), compact roadside chai tapri, and roasted peanut/chana cart staging pilgrims entering `c18_12`.
- **Multi-Storey Residential & Lodge Blocks (`376/378` footprints covered, `154` stacked 2nd storeys, `49` rooftop mumties/copings):** Alternating heritage haveli facades, rolling steel shutters, faded pink, chuna white, and kiln-brick houses with visible kirana/reception counters, striped bazaar awnings, `36` warm/cool streetlamps, and `4` native neem/kikar trees.
- **Border Stitching (SPEC §8):** Connects north to `c17_11` (`z = 800`), east into hero chunk `c18_12` (`x = 3200`), west across `x = 2800` into `z16`, and south across `z = 1200` into `z22`/`z25` within 2 m of the border.

## c18_10 — Rishi Galav Foothills & Northern Aravalli Slope

Chunk `c18_10` (`x ∈ [3200, 3600]`, `z ∈ [0, 400]`, elevation `52.3–156.3 m`) marks the dramatic geological edge where east Jaipur's **Rishi Galav Nagar** mohalla meets the steep quartzite flank of the **Aravalli Galta Hills** (over `100 m` of vertical relief inside a single 400 m block).

- **Foothill Dwellings & Aravalli Masonry (`46/46` footprints covered, `8` stacked upper storeys, `4` rooftop copings/mumties):** Low-rise 1–2 storey houses along the western foothill toe use `walls_gates.wall.stone_rubble.*`, `sandstone_ashlar.*`, `lime_white.*`, and `pink_peeling.*` with anti-climb monkey coping on terraces bordering the scrubland.
- **Hilltop Lookout Chhatri & Ridge Outcrops (`x ~ 3337–3520, z ~ 145–285`):** Hand-placed Karauli red-sandstone 4-pillar chhatri (`heritage.chhatri.dome4.b`) approached via a 4-step jagati flight and hanging bell gantry, flanked uphill by weathered Aravalli quartzite crags (`vegetation.rock.boulder_crag_3m`, `boulder_hillock`).
- **Semi-Arid Aravalli Ecology (`130` native kikar, scrub, ber bushes, neems & angular boulders; `37` foothill lane modules; `4` warm 3000K lamps):** Reflects the real dusty-olive semi-arid slope rising east into `c19_10`.
- **Border Stitching (SPEC §8):** Foothill lanes connect west into `c17_10` (`x = 3200`), south into `c18_11` (`z = 400`), and north to `z = 0` (`z05`).

## c18_11 — Goverdhan Puri East & Lal Dungri Foothill Lanes

Chunk `c18_11` (`x ∈ [3200, 3600]`, `z ∈ [400, 800]`, elevation `52.3–128.9 m`) bridges the dense urban residential blocks of **Goverdhan Puri East** and **Lal Dungri** on the west with the wooded Aravalli slope climbing toward the Galtaji hills on the east.

- **Lal Dungri Hillside Hanuman Shrine & Monkey-Guard Terrace (`x ~ 3357–3369, z ~ 611–624`):** Composed from a sandstone temple jagati plinth, 4-step entrance flight, stone deep-stambh lamp tower, and close-spaced iron monkey-guard safety railings (`stairs_balconies.railings.grill.childproof_bars_200`, `belly_peti_200`) where macaques descend from the Galta ridge into the residential lanes.
- **Stepped Mohalla Fabric (`301/301` footprints covered, `125` stacked upper floors, `80` rooftop mumties/copings):** Alternates weathered pink plaster, chuna whitewash, exposed kiln-red brick, and Aravalli stone rubble across 12 distinct ground wall families, punctuated by corner rolling-shutter kirana shops, a chai handcart (`x ~ 3245, z ~ 680`), and a shaded municipal handpump.
- **Road Network & Aravalli Canopy (`318` lane modules, `171` native kikar/neem/scrub/boulder placements, `17` warm 3000K streetlamps):** Full coverage of all 66 foothill lanes with smooth transition into the eastern hillside forest.
- **Border Stitching (SPEC §8):** Connects west into `c17_11` (`x = 3200`), north into `c18_10` (`z = 400`), south into hero chunk `c18_12` (`z = 800`), and east toward `c19_11` (`x = 3600`).

## c18_12 — Agra Road Pilgrim-Lodge & Prasad Corridor

### Street Character Summary
Chunk `c18_12` (`x ∈ [3200, 3600]`, `z ∈ [800, 1200]`, elevation `57.3–80.8 m`) anchors the bustling city-end fabric of **Jamwa Ramgarh Road (SH-55)** and the **Agra Road** pilgrim-lodge corridor between Surya Nagar, Mandi Khatikan Fringe, and the eastern Lal Dungri foothills climbing toward Galtaji Dham. The dual-carriageway trunk diagonal (`rd24`, `rd25`, `rd27`, `rd51`, `rd55`, `rd56`, `rd12`, `rd78`, `rd80`, `rd81`) bisects the chunk from `(3200, 898–913)` to `(3600, 1167–1187)`, bridged mid-corridor by the Kota-stone pilgrim pedestrian crossing `rd28` at `(3351.8, 997.2) → (3344.8, 1008.6)`. Flanking the trunk are multi-storey pilgrim lodges (*dharamshalas* and budget *yatri niwas* guest houses), bus-booking and Rajasthan e-Mitra kiosks, steaming kulhad chai tapris, lac bangle and roasted peanut/chana carts for Galtaji visitors, and dense east-side and south-west residential mohallas woven with neem/kikar shade trees, PHED handpumps, and JVVNL overhead distribution lines.

### Final Build & Gate Summary
- **Total placements:** `1,934` across 13 catalog families (`walls_gates`: 779, `roads`: 576, `rooftop`: 111, `market`: 94, `soft_cloth`: 90, `lights`: 84, `signage`: 63, `vegetation`: 33, `stairs_balconies`: 29, `street`: 26, `vehicles`: 22, `heritage`: 14, `power_infra`: 13).
- **Validator gates (`validate_chunk.py c18_12`):** `0 errors`, `0 warnings`, `0 G6 warnings` — G1 `100%` catalog-valid, G2 `98.7%` (`386/391` footprints), G3a `0` AABB overlaps, G3b `0` ground-snap/float errors, G4 `100.0%` road coverage.

### Grouped Architectural & Streetlife Reasoning
1. **Jamwa Ramgarh Road / Agra Road Dual-Carriageway & Footpaths (576 road placements):** Each parallel trunk carriageway is dressed in worn, patched, and dashed 2-lane asphalt modules (`roads.seg.2l_7m_10m_dashed`, `tire_worn`, `patched`, `solid_yellow`), with zebra-worn crossings flanking the `rd28` pilgrim pedestrian link (`roads.footpath.kota_2x5m`) and 90 dusty Kota-stone and paver footpath runs lining lodge frontages. Residential mohalla lanes (`71` segments), unclassified feeders (`3`), and service alleys (`1`) use single-lane patched/worn blacktop (`roads.seg.1l_10m_*`, `1l_5m_plain`) plus junction surface aprons for `100.0%` G4 coverage.
2. **Multi-Storey Stacked Pilgrim Lodges & Dharamshalas (674 wall panels, 14 heritage portals/arches, 29 balconies, 111 rooftop assemblies, 105 copings):** Across the 386 built footprints, `130` footprints stack two full wall storeys and `86` three-floor footprints stack three full storeys (`walls_gates.wall.*` registered cleanly to each lower wall top), mixing weathered Jaipur pink (`pink_weathered`, `pink_peeling`), chuna lime (`lime_white`), Dholpur sandstone (`sandstone_ashlar`), kiln brick (`brick_red`), and `mixed_patch` repairs. Hero Jamwa Ramgarh Road lodges open through `heritage.haveli.*` doorways/panels (`8`) and `heritage.arch.cusped.*` arches (`6`), topped by `29` projecting jharokha parapets and drying-saree balconies (`stairs_balconies.balconies.*`), `26` staircase mumties (`rooftop.structure.mumty.*`), `46` Sintex water tanks, `39` lived-in terrace bundles, and `105` brick-on-edge and bottle-glass parapet copings to deter Galtaji macaque troops.
3. **Bus-Ticket Offices & Pilgrim Transit Hub (42 transit & signage placements, 22 parked vehicles):** Six covered auto-stand and bus waiting shelters (`street.shelter.autostand.b`) paired with `12` JCTSL/RSRTC bus-stop poles and route boards (`signage.reg.busstop.pole.a`, `route.a`) anchor the west, `rd28` central, and east Galtaji-turnoff bays. Adjacent lodge booking desks carry `14` Rail/Bus Tickets boards (`signage.biz.money.a`) and `16` e-Mitra signboards (`signage.biz.emitra.a`). Roadside laybys hold `3` parked RSRTC/JCTSL city buses (`vehicles.bus.city.rsrtc.a`, `jaipur.a`), `4` shared Vikram passenger tempos (`vehicles.vikram.passenger.a`), `5` canopy e-rickshaws (`vehicles.erickshaw.canopy.a`), `5` beater CNG autos (`vehicles.auto.beater.a`), and `5` parked Activa/Chetak scooters.
4. **Visible Street-Level Shop & Lodge Interiors (105 interior & awning placements):** Ground-floor Agra Road lodges and mohalla shops expose `66` wooden reception and brushed-steel snack counters (`market.shop.counter.wood.b`, `steel.a`), `8` weathered plank waiting benches (`market.shop.bench.plank.a`), `84` striped bazaar awnings (`soft_cloth.awning.*`), `18` cool LED OPEN signs (`signage.biz.open.led.a`), and `13` warm enamel awning pendant lamps (`lights.shop.awning.pendant.a`).
5. **Prasad, Garland, Bangle, Peanut/Chana & Dhaba Street Life (29 placements):** Clustered along the Jamwa Ramgarh Road shoulders and `rd28` crossing are `3` marigold/rose phool-mala garland carts (`market.cart.flower.garland.a`), `4` roasted peanut and chana jor garam carts (`market.cart.peanut.chana.a`), `6` lac bangle carts (`market.cart.bangle.a/b`), `4` kulhad chai tapri stalls (`market.cart.chai.tapri.a/b`), `3` hot jalebi carts (`market.cart.sweet.jalebi.a`), `3` hand-lettered dhaba/chai menu boards (`signage.biz.menu.dhaba.a`, `chai.a`), and `6` overhead festive marigold buntings (`soft_cloth.bunting.marigold_combo.a`).
6. **East-Side & South-West Mohallas + 3000K/6500K Night Contrast (137 civic & lighting placements):** The 82 streetlamp slots resolve into `47` warm 3000K cobra LEDs (`lights.post.cobra.led3k.*`) washing pink-plaster residential lanes and dharamshala walls, contrasted against `24` crisp 6500K cool daylight cobra LEDs (`lights.post.cobra.led65k.*`) illuminating Jamwa Ramgarh Road bus bays, ticket offices, and open dhabas. Urban and foothill pockets feature `33` shade trees (`17` neem, `12` Aravalli kikar on the upper eastern slope `x > 3460`, `4` courtyard peepal), `11` PHED community handpumps (`street.utility.handpump.*`), `13` JVVNL distribution poles and overhead LT wire webs (`power_infra.*`), and `9` concrete/cast-iron resting benches.

### Demolitions / Unplaced Footprints (5 of 391)
Five tight footprints (`b58` at `3269.1, 1115.2`; `b126` at `3367.9, 1011.2`; `b152` at `3517.5, 1131.9`; `b158` at `3510.3, 1126.8`; `b237` at `3376.7, 945.7`) were left open as narrow road-widening setbacks and carriageway clearance margins along Jamwa Ramgarh Road and Surya Nagar lane junctions to keep G3a strictly overlap-free (`386/391 = 98.7%` coverage).

### Border Stitching Notes (`z = 1200` → Zone `z25`)
All seven southern roads crossing the `z = 1200` boundary into `z25` terminate with road placements strictly within `1.0 m` of `z = 1200`:
- `rd4` (`x = 3226.8, z = 1200.0`) → stitched at `(3226.8, 1199.0)` (`1.00 m` from border)
- `rd6` (`x = 3269.1, z = 1200.0`) → `roads.seg.1l_5m_plain` at `(3269.1, 1199.0)` (`1.00 m` from border)
- `rd7` (`x = 3317.3, z = 1200.0`) → stitched at `(3317.3, 1199.0)` (`1.00 m` from border)
- `rd16` (`x = 3360.8, z = 1200.0`) → stitched at `(3360.8, 1199.0)` (`1.00 m` from border)
- `rd15` (`x = 3452.4, z = 1200.0`) → `roads.seg.1l_5m_plain` at `(3452.4, 1199.0)` (`1.00 m` from border)
- `rd8` (`x = 3501.1, z = 1200.0`) → `roads.seg.1l_5m_plain` at `(3501.1, 1199.0)` (`1.00 m` from border)
- `rd9` (`x = 3513.8, z = 1200.0`) → `roads.seg.1l_5m_plain` at `(3513.8, 1199.0)` (`1.00 m` from border)

# Chunk `c19_10` — Aravalli Galta Ridge Forest & Summit Chhatri Lookout

## Terrain & Ecological Profile
Spanning `x ∈ [3600, 4000]` and `z ∈ [0, 400]` across the rugged eastern flank of the Aravalli hills (`82.7 m` in lower ravines up to `159.0 m` on the western summit crest), `c19_10` contains zero procedural buildings and zero paved roads (`0 b`, `0 rd`, `365 tr`). Rather than leaving the slope as a uniform procedural forest, all `453` hand-authored placements stratify the hillside into three distinct semi-arid Jaipur ecological bands:

- **Upper Quartzite Crags (`> 132 m`):** Dominated by wind-sculpted Aravalli kikar (`vegetation.tree.kikar.crooked`, `dry_scrub`, `roadside_low`, `sapling` — `198` kikar trees chunk-wide) paired with angular and split quartzite outcrops (`vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`, `boulder_split_pair`, `boulder_angular` — `63` rock formations) and dry thorny scrub (`vegetation.bush.thorny_scrub`, `ber_thorny`, `wild_low` — `48` understory thickets).
- **Mid-Slope Talus (`106–132 m`):** Transitions from umbrella kikar into gnarled and dry-sparse neem canopies alongside sprawling lantana banks and sandstone boulders.
- **Sheltered Ravines (`< 106 m`):** Holds deeper moisture pockets populated by mature neem and peepal canopies (`137` neem/peepal trees chunk-wide) framing the natural watershed descending toward Galtaji.

## Hero Summit Landmarks
- **Galta Summit Chhatri Lookout (`3638, 218`, `~158 m`):** Crowning the highest western crest overlooking Jaipur and the Galtaji gorge is a weathered 4-pillar sandstone chhatri (`heritage.chhatri.dome4.b`, `aged_ochre`) reached via stone steps (`heritage.temple.jagati.steps.b`), flanked by a carved oil-lamp column (`heritage.temple.deep.stambh.a`), a hanging teak bell frame (`heritage.temple.bell.frame.a`), stacked quartzite trail cairns (`vegetation.rock.stacked_cairn`, `stacked_sacred`), a resting boulder (`boulder_flat_sit`), and an offering clay diya (`lights.festive.diya.clay.a`).
- **Southern Spur Pilgrim Cairn Shrine (`3682, 262`, `~153 m`):** Positioned on the promontory overlooking the ashram roofs of `c19_11`, a vermilion wayside shrine (`street.misc.shrine.c`), secondary bell frame, trail cairn, and 3 m quartzite crag mark the informal ridge footpath descending toward the hill-foot compounds.

## Border Continuity & QA Notes
- **South (`z = 400`, into `c19_11`) & West (`x = 3600`, into `c18_10`):** Wild kikar, thorny scrub, and ridge boulders feather seamlessly across the `z = 400` contour into the upper Aravalli slopes of `c19_11` with zero cross-chunk AABB collisions.
- **Validation:** `453` placements, `0` errors, `0` G6 warnings, `min_why_len = 91` chars.

# Chunk `c19_11` — Galtaji Hill-Foot Ashram & Shrine Lanes

## Urban-to-Foothill Transition
Occupying `x ∈ [3600, 4000]` and `z ∈ [400, 800]` (`63.6–128.9 m` elevation), `c19_11` bridges the uninhabited Aravalli escarpment to the north with the dense pilgrim mohallas of `c19_12` to the south. All `37` footprints (`b0`–`b36`, `30` single-storey and `7` two-storey) cluster in the southwestern pocket (`x ∈ [3601, 3787]`, `z ∈ [710, 797]`, `64.7–81.9 m`), while the rising eastern and northern slopes remain wild rocky woodland (`117 tr`).

## Multi-Storey Ashram Architecture & Courtyard Craft
- **100% Footprint Replacement (`37/37`):** Every compound is assembled from multi-wall perimeter masonry rather than single-box stubs, mixing `50` Aravalli stone-rubble panels (`walls_gates.wall.stone_rubble.*`), `33` Dholpur/Karauli sandstone ashlar panels (`sandstone_ashlar.*`), `52` chuna-whitewashed walls (`lime_white.*`), and `28` faded Jaipur pink walls (`pink_weathered.*`) for authentic hill-foot ashram materiality.
- **Vertical Stacking & Chhat Details (`64` stacked pieces):** All two-storey compounds stack upper-floor masonry cleanly at `y = base_top + 0.01 m`, crowned with rooftop mumties (`stairs_balconies.stairs.mumty.*`), terrace water-tank/haveli bundles (`rooftop.bundle.*`), small rooftop chhatris, and brick-on-edge or concrete coping. Compounds bordering `z > 765` adopt curved anti-climb iron spikes and close-barred monkey-guard parapets against macaque troops descending from the ridge.
- **Devotional Streetscape:** Nineteen courtyard Tulsi planters (`vegetation.tulsi.chuna_brick`, `jaipur_sandstone_hero`, `octagonal_painted`, `terracotta_classic`) anchor ashram doorways, punctuated by `6` wayside stone and marble shrines (`street.misc.shrine.a–g`, `heritage.temple.shrine.small.b`) at lane bends and `4` warm 3000K cobra streetlamps (`sl0`–`sl3`).
- **Aravalli Slope Canopy:** `92` hillside vegetation & rock placements clothe the northern and eastern bluffs above the ashrams with crooked kikar, mature neem, courtyard peepal, thorny scrub, and slope boulders.

## Climbing Lanes & Border Stitching
- **100% Road Coverage (`62` road placements across `rd0`–`rd15`):** Narrow residential and unclassified hill-foot lanes are paved with dusty `5 m` service asphalt, `4 m` walled-city strips, and Kota stone footpaths.
- **South (`z = 800`, into `c19_12`) & West (`x = 3600`, into `c18_11`):** Connectors `rd0`, `rd1`, `rd2`, `rd3`, and `rd8` terminate cleanly within `2 m` of `z = 800` to meet `rd16`–`rd21` in `c19_12`.
- **Validation:** `370` placements, `100.0%` building coverage, `100.0%` road coverage, `0` errors, `0` G6 warnings.

# Chunk `c19_12` — HERO LANDMARK: Galtaji South Valley Approach & Agra Road Fringe

## Spatial Structure & Elevation Drama
Covering `x ∈ [3600, 4000]` and `z ∈ [800, 1200]` (`75.1–138.8 m` elevation), `c19_12` is the flagship hero landmark chunk of Zone Z17 (`2,474` placements, `177 b`, `118 rd`, `341 tr`, `48 sl`). The urban fabric climbs steadily eastward from the busy Jamwa Ramgarh Road / Agra Road arterial corner (`75–78 m`) through dense 2–3 storey pilgrim dharamshalas and shops (`78–104 m`) up to the steep Galtaji South Valley pedestrian climb (`104–125 m`) flanked by rugged Aravalli slopes (`96–138 m`).

## Hero Galtaji South Gate, Hanuman Shrine & Valley Climb
- **Hanuman Shrine & South Gate Courtyard (`3840–3865, 1173–1179`, `104.6–109.1 m`):** Anchoring the elevated valley terrace beside pedestrian climbs `rd87` and `rd88` is a complete multi-piece sandstone and Jaipur-pink temple ensemble: carved jagati plinth (`heritage.temple.jagati.plinth.a`) crowned by a stacked ribbed temple dome (`heritage.temple.dome.ribbed.a`), grand ascending steps (`heritage.temple.jagati.steps.a`), carved sanctum doorway (`heritage.temple.garbhagriha.door.b`), monumental cusped gateway arch (`heritage.arch.cusped.wide.a`), flanking 8-pillar and 4-pillar chhatris (`heritage.chhatri.dome8.b`, `dome4.b`), hanging brass bell frame (`heritage.temple.bell.frame.a`), tall deep stambh oil-lamp column (`heritage.temple.deep.stambh.a`), saffron dhwaja stambha flagstaff (`heritage.temple.dhwaja.stambha.a`), brass diya stand, and a visible wooden prasad offering counter (`market.shop.counter.wood.b`).
- **Pilgrim Steps & Monkey-Guard Craft:** Ten stepped stone, concrete, and checkerboard-marble flights (`heritage.temple.jagati.steps.a/b`, `stairs_balconies.stairs.concrete.plinth_090`, `marble.checker_plinth_060`) bridge the steep grade along `rd87`, `rd88`, and the lower approach. Real Galtaji macaque deterrents line both the climbing edges and upper dharamshala parapets: `5` childproof bar grills, `6` belly-peti iron grills, `4` roadside 5 m kerb railings (`roads.side.bridge_kerb_railing_5m`), and `15` curved anti-climb iron spike copings (`walls_gates.coping.iron_spikes.curved_anti_climb_2m`).
- **Pilgrim Vendor Bazaar:** Fifteen hand-placed carts and stalls animate the climb and bus-stop approach—`3` roasted peanut/chana monkey-feed carts (`market.cart.peanut.chana.a`), `2` lac bangle stalls (`bangle.a/b`), `2` marigold phool-mala garland carts (`flower.garland.a`), `3` chai tapris (`chai.tapri.a/b`), `2` jalebi carts (`sweet.jalebi.a`), and `2` bhajiya stalls (`display.bhajiya.stall.a`) beneath striped shop awnings (`32` `soft_cloth` awnings and marigold/fairy-light bunting).

## Multi-Storey Dharamshalas, Warm/Cool Night Contrast & Arterial Edge
- **Stacked 1–3F Architecture (`177/177` = `100.0%` coverage, `810` stacked upper-floor & rooftop pieces):** Ground-floor facades combine rolling shutters on the `51` shop footprints with weathered Jaipur pink, peeling plaster, chuna whitewash, Dholpur sandstone, and kiln-red brick masonry; 2nd and 3rd storeys stack cleanly with rooftop mumties, water-tank clusters, and terrace bundles (`169` `rooftop` pieces).
- **Warm/Cool Night Lighting:** All `48` streetlights pair warm 3000K sodium-tone cobra lamps (`led3k.a`, `led3k.short.a`) along residential dharamshala plaster with cool 6500K LED cobra lamps (`led65k.a`, `led65k.tall.a`) and `20` glowing `signage.biz.open.led.a` shop signs along commercial corridors.
- **Jamwa Ramgarh Road Fringe (`3600–3635, 1166–1200`):** Trunk segments `rd80`–`rd83` are paved with 4-lane worn asphalt, animated by parked CNG auto-rickshaws, a tarpaulin Tata Ace tempo, dhaba menu boards, and money-transfer signage.

## Border Stitching (`z = 1200` into `z25`, `z = 800` into `c19_11`, `x = 3600` into `c18_12`)
- **Southern Border (`z = 1200` → Zone `z25`):** Every road crossing `z = 1200` terminates well within the `2.0 m` stitching tolerance: Jamwa Ramgarh Road trunk segments `rd81` (`0.26 m`), `rd82` (`0.45 m`), and `rd83` (`0.60 m`), plus Galtaji pedestrian climb paths `rd87` (`0.60 m` / `1.10 m`) and `rd88` (`0.11 m` / `1.72 m`).
- **Northern (`z = 800`) & Western (`x = 3600`) Borders:** Residential lanes `rd16`–`rd21` stitch directly to `c19_11` at `z = 800`, while `rd0`, `rd6`, `rd77`, and `rd80`–`rd82` meet `c18_12` along `x = 3600`.
- **Validation:** `2,474` placements, `100.0%` building coverage, `100.0%` road coverage (`545` road placements), `0` errors, `0` G6 warnings.

## Border Stitching Summary (SPEC §8)

- **North border (`z = 0`, neighbor `z05` Eastern Hills & Agra Road Wilds):** Jamwa Ramgarh Road and Rishi Galav residential spurs in `c17_10` and `c18_10` carry carriageway modules to within `2.0 m` of `z = 0` aligned to the exact `rd` polyline exit angles.
- **West border (`x = 2800`, neighbor `z16` Bani Park & Subhash Chowk):** Arterial feeders and residential gali lanes in `c17_10`, `c17_11`, and `c17_12` stitch cleanly within `2.0 m` of `x = 2800` without overhanging into `z16`.
- **South border (`z = 1200`, neighbors `z22` MI Road & Ram Niwas East / `z25` Southeast Core, Galtaji & Bapu Nagar):** All trunk carriageway arms of Jamwa Ramgarh Road / Agra Road connector (`c17_12`, `c18_12`, `c19_12`) and both Galtaji South pedestrian climb paths (`rd87`, `rd88` in `c19_12`) terminate cleanly within `0.11–1.72 m` of `z = 1200` for seamless continuation into `z25`.
- **East border (`x = 4000`, eastern Aravalli ridge edge):** Natural hillside forest, boulders, and ashram walls stay strictly inside `x <= 3999`.


---

## Part 5 — W12 Rebuild & Look Bible (Galtaji South & Agra Road)

### Architectural Palette & Material Strategy (`handmade_p5w12`)
- **6-Variant Jaipur Facade System**: All `handmade_p5w12` building recipes (`mohalla_house_1f`, `mohalla_house_2f`, `mohalla_shop_1f`, `pilgrim_lodge_2f`, `dharamshala_3f`, `auto_workshop_bay`, `galta_gate_arch`, `hanuman_mandap`) place neutral warm lime plaster (`walls_gates/plaster_chuna_white_a`, `#ffffff`) at `materials[0]` so the engine's per-instance tinting (`surfaceTable.ts`) renders 6 distinct Jaipur palettes: `jaipur_pink` (`#d4836d`), `sandstone_ochre` (`#d9b179`), `chuna_cream` (`#ece2cf`), `terracotta_rose` (`#c86d59`), `jaipur_blue_wash` (`#9ab6c9`), and `mint_lime` (`#b8cdb9`), anchored on dark basalt plinths with projecting sandstone chhajjas and saffron/crimson bazaar awnings.
- **LOD1 Structural Integrity**: `prasad_kiosk.a` uses solid enclosed teak back/side walls and `hanuman_mandap.a` uses sturdy `0.48×2.76×0.48 m` sandstone square corner piers preserved explicitly in `lod1` and `lod2` so roofs never float at low-tier LODs. Both Aravalli ridge chhatris (`c18_10` lookout, `c19_10` summit) use `hanuman_mandap.a` (`sandstone_ochre`) on retaining terraces.
- **Ground & Road Alignment**: Parallel Agra Road / SH-55 carriageways use `2l_7m_10m_no_kerb` / `2l_7m_5m_dashed` (5 m on diagonals `|sin(2θ)| > 0.35`) with along-road dual-ground nudging (`Bmid = 0.00%`, `Fmid = 0.30%`, `G4 = 0` errors / `0` warnings). Temple courtyards use slope-hugging `handmade_p5w12.ground.kota_plaza_6x6.a` (`0.14 m` thickness).
