# Z05 Architectural Dossier — Eastern Hills & Agra Road Wilds

> **Zone:** `z05` (`rect: [17, 3, 19, 9]`, 21 chunks, 400 m × 400 m each)
> **Coverage Base:** 1,381 procedural footprints → **1,381 replaced (100.0%)**
> **Total Placements:** 5,025 (100.0% road coverage across all 18 road-bearing chunks)
> **Theme Bible Alignment:** District 5 (Aravalli Forts & Scrub) + District 4 (Highway/Industrial Perimeter) + District 2 (Foothill Bazaar Spines)

## Research & Grounding Summary

Field research grounded Z05 in four named real-world road corridors from the Overture/OSM ground truth (`rd` polylines) plus local Jaipur geography east of Man Sagar Lake and Surajpol:
1. **Jamwa Ramgarh Road (SH-55)** (`c17_4`, `c17_5`, `c18_3`, `c18_4`, `c19_3`): divided trunk highway climbing out of Ramgarh Mod through the northern Aravalli pass into **Jaisinghpura Khor**, **Parwat Colony**, and **Ganesh Bazar**. Characterized by highway dhabas, truck lay-bys, tyre vulcanizing bays, a petrol pump forecourt, weighbridge (dharamkanta), and Agra/Jamwa-belt marble & stone-cutting yards.
2. **Amagarh Leopard Reserve Trail** (`c18_6`, `c19_6`, `c19_7`): India's second designated leopard conservation reserve (1,524 ha, opened May 2022), climbing to 198 m relative elevation across quartzite ridges with dry kikar/neem scrub, forest check-posts, and Rajput-era hill rampart ruins (Amagarh Fort context).
3. **Shree Mata Vaishno Devi Trail** & **Way To Temple** (`c18_8`, `c18_9`, `c19_8`, `c19_9`): pilgrimage ascent rising from east-Jaipur valley-floor villages (stone wells, handpumps, sacred peepal, quiet shamshan cremation pavilion) to the hilltop Devi mandir complex overlooking Galtaji and the Agra Road (NH-21) belt.
4. **132 kV High-Voltage Corridor**: real Jaisinghpura Khor 220/132 kV GSS feeder marching south across the Aravalli ridge (`c17_5 → c18_5 → c18_6 → c18_7 → c18_8 → c18_9`) on 7 lattice pylons at 240–270 m spans.

## Edge & Border Stitching Decisions (SPEC §8)

- **North (`z = -2800`, border with `z04` Amber & Northeast Ridge Wilds)**: `c17_3`, `c18_3`, and `c19_3` carry Jamwa Ramgarh Road (SH-55) and Jaisinghpura Khor northern lanes to within 2 m of `z = -2800` on exact OSM centerlines.
- **West (`x = 2800`, borders with `z08`, `z12`, `z16`)**: `c17_4` aligns dual-carriageway SH-55 cleanly at `x = 2853–2867, z = -2000`; `c17_7`, `c17_8`, and `c17_9` stitch dense eastern foothill residential lanes into Surajpol/Galta Gate streets at `x = 2800`.
- **South (`z = 0`, border with `z17` Galtaji South & Agra Road)**: `c17_9` terminates Galta/Agra Road approach streets and marble-yard frontage within 2 m of `z = 0`; `c18_9` and `c19_9` continue `Way To Temple` and the 132 kV pylon line cleanly into `z17`.
- **East (`x = 4000`, world edge)**: `c19_3` carries the eastern Jaisinghpura Khor arterial to the boundary; ridge trails in `c19_6`–`c19_9` taper naturally along the eastern escarpment.

---

## c17_3 — Northwest Aravalli Spur & Ramgarh Mod Margin (13 buildings, 15 roads)

This steep northwest foothill spur bridges the Ramgarh Mod valley floor (9 m) and the rocky spur rising toward Amber (118 m), bordering `z04` to the north and `z08` to the west. All 13 hillside homesteads were composed from Aravalli stone-rubble, chuna-white, and sun-ochre plaster walls (`b0`–`b12`) rotated to their real contour footprints, with 2-storey vertical stacks on taller plots and dusty neem/kikar shade trees replacing procedural canopy dots. Every spur lane (`rd0`–`rd14`) reaches 100% road coverage with sun-bleached single-lane and Kota-stone modules stitched to the northern `z04` seam.

## c17_4 — Jamwa Ramgarh Road (SH-55) Pass (19 buildings, 17 roads)

Divided four-lane Jamwa Ramgarh Road slices diagonally northeast across `c17_4` from Man Sagar Lake's eastern shore (`z08`) up through the Aravalli rock cut toward Jaisinghpura Khor. We framed the highway ascent with an overhead green highway gantry (`signage.reg.traffic.gantry.a`), yellow-black chevron curve warning boards, twin boulevard streetlamps, and green directional signage, while keeping 100% carriageway coverage across both divided directions (`rd1`, `rd2`). The 19 roadside foothill dwellings (`b0`–`b18`) alternate weathered pink, quartzite rubble, and lime-washed brick so no two neighboring facades repeat along the pass shoulder.

## c17_5 — Southern Highway Shoulder & 132 kV Pylon #1 (6 buildings, 2 roads)

South of the Jamwa Ramgarh pass, terrain climbs swiftly from 29 m to 117 m into rocky Aravalli scrub where only six small hillside plots (`b0`–`b5`) cling to the road margin. Each plot received an individualized stone-rubble, sandstone-ashlar, or kiln-brick shell with organic rotation variance, paired with semi-arid neem and kikar trees. On the high eastern spur at `(3095, -1820)`, **132 kV lattice pylon #1** (`power_infra.pole.lattice.132kv.a`) with its concrete guy anchor launches the high-voltage transmission corridor southward across the ridge.

## c17_6 — Western Amagarh Slope above Bangali Baba (5 buildings, 1 road)

Rising between 45 m and 141 m immediately east of Bangali Baba Temple (`z12`), `c17_6` is dominated by exposed quartzite hillside and a single winding foothill track (`rd0`, 100% covered). The five hillside structures (`b0`–`b4`) were authored as low-slung Aravalli rubble and ochre-washed cottages tucked into natural benches, buffered by gnarled neem, crooked kikar, and desert scrub replacing procedural tree markers.

## c17_7 — Western Foothill Colony & Surajpol Valley Edge (58 buildings, 14 roads)

Where the western Amagarh slopes level into a sheltered valley pocket bordering `z12` and `z16`, 58 residential footprints form a tight peri-urban Jaipur colony (`b0`–`b57`, 100% replaced). We broke up every street row by alternating peeling pink plaster, chuna lime-white, unplastered red brick, and stone-rubble masonry, stacking second floors on multi-storey plots and topping wider roofs with water-tank and terrace bundles. Street-level life includes neighborhood shop signboards, parked CNG autos and Activa scooters, municipal handpumps, 11 kV PCC poles, and warm sodium streetlamps along all 14 stitched lanes.

## c17_8 — Galta Gate Foothill Mohallas (156 buildings, 24 roads)

Descending south along the western flank of Amagarh toward Galta Gate and Surajpol, `c17_8` transitions from rocky slope into 156 closely packed foothill mohalla houses (`b0`–`b155`, 100% replaced). Multi-storey vertical stacks give the narrow residential lanes authentic Jaipur skyline stepping, while peeling pink, warm ivory chuna, cement-patched plaster, and kiln-brick facades create lived-in aging contrast per the Theme Bible. Chai tapris, vegetable carts, rolling shop shutters, striped bazaar awnings, marble corner shrines, and sodium/LED streetlamps animate the 24 fully covered lanes (`rd0`–`rd23`).

## c17_9 — Galta Gate & Agra Road Foothill Bazaar Spine (445 buildings, 62 roads)

The densest urban chunk in Z05 (`b0`–`b444`, 100% replaced across 1,136 total placements) forms Jaipur's eastern urban-edge mohallas and bazaar spine approaching Galta Gate, Transport Nagar, and Agra Road (NH-21) at `z = 0`. Narrow organic lanes (`rd0`–`rd61`, 100% covered and stitched to `z16` west and `z17` south) are flanked by varied 1–3 storey weathered pink, lime-white, painted-brick, and RCC shop-houses topped with rooftop solar/tank/haveli-terrace bundles. At the southern Agra Road approach, we anchored a marble/stone-cutting yard with upright Dholpur and Karauli stone slabs on edge alongside a marigold-signed tyre puncture shop with stacked rubber tyres, complemented throughout the bazaar by kirana/dairy/pharmacy/mobile/e-mitra signage, open street-level tea benches, parked autos, handpumps, and 11 kV distribution poles.

## c18_3 — Jamwa Ramgarh Road Corridor & West Jaisinghpura Khor (212 buildings, 67 roads)

Emerging from the Aravalli pass onto the flat Jaisinghpura Khor plain (8–34 m), `c18_3` carries divided Jamwa Ramgarh Road (`rd0`, `rd1`, `rd31`–`rd64`) past highway dhabas and into the bustling western bazaar of Jaisinghpura Khor (`b0`–`b211`, 100% replaced). Along the southern highway shoulder we crafted **Ramgarh Highway Dhaba** (corrugated tin dining shed, weathered mango-wood plank tables and benches, soot-darkened tandoor chimney hood, kulhad chai tapri, and two parked long-haul Rajasthan trucks), an adjacent tyre vulcanizing workshop with stacked tyres and yellow air-compressor generator, and a JVVNL ground substation bay with an oil-stained 250 kVA plinth transformer. Behind the highway, 67 residential and bazaar lanes achieve 100% road coverage with multi-storey shopfronts, rooftop utilities, and warm sodium night lighting.

## c18_4 — Jamwa Ramgarh Road Ridge Cut (4 buildings, 2 roads)

Dramatic vertical relief defines `c18_4`: the terrain plunges from 166 m on the northern Amagarh cliff down to 12 m along the Jamwa Ramgarh Road cut (`rd0`, `rd1`, 100% covered). Only four foothill outposts (`b0`–`b3`) sit along the northern base, authored in contrasting Aravalli buff rubble, sandstone ashlar, and lime-washed brick, backed by dry-deciduous scrub and rocky slope vegetation.

## c18_5 — Northern Amagarh Leopard Reserve Ridge (0 buildings, 0 roads)

Pure protected Aravalli wilderness rising from 31 m to 182 m with zero procedural buildings or roads. **132 kV lattice pylon #2** (`power_infra.pole.lattice.132kv.a`) with its high-voltage danger plate crowns the ridge crest at `(3295, -1670)`, continuing the 250 m span from `c17_5`. Across the slopes, 46 hand-distributed placements of exposed quartzite boulders, crooked kikar, gnarled neem, dead skeletal snags, and desert agave establish authentic leopard-reserve habitat without any artificial grid alignment.

## c18_6 — Amagarh Leopard Reserve Trail & Forest Check-Post (0 buildings, 1 road)

Winding north-south through central Amagarh (`64–193 m`), **`Amagarh Leopard Reserve Trail`** (`rd0`, 100% covered with dusty gravel track modules) carries open-top safari jeeps past the Rajasthan Forest Department check-post we composed at `(3528, -1462)` (silver-green guard chauki cabin, orange-housed boom barrier, brown heritage sanctuary signboard, and carved buff sandstone gate pillar). Two **132 kV lattice pylons (#3 and #4)** stride along the western ridge margin, surrounded by 50+ rocky crags, kikar scrub, fallen logs, and dry neem canopy.

## c18_7 — Amagarh Fort Rajput-Era High Ridge Ruins (0 buildings, 0 roads)

Reaching 198 m elevation — the highest roof of Z05 — `c18_7` captures the dramatic Rajput-era **Amagarh Fort** ridge overlook. At `(3340, -1020)` we composed a weathered buff-sandstone hill-fort ruin combining a round bastion base, crenellated merlon parapet run, ruined sentry watch turret, and crumbled Aravalli stone-rubble ramparts tapering into rocky leopard-sunning ledges. **132 kV pylon #5** silhouettes on the eastern saddle at `(3435, -935)`, framed by 47 organic boulder outcrops and dry ridge vegetation.

## c18_8 — East Jaipur Valley Village, Shamshan & Vaishno Devi Trail Base (63 buildings, 8 roads)

Descending into the sheltered southern valley floor (`59–161 m`), `c18_8` hosts a traditional east-Jaipur village at the foot of **`Shree Mata Vaishno Devi Trail`** (`rd6`, `rd7`, 100% covered across all 8 lanes). All 63 village compounds (`b0`–`b62`) were rebuilt in weathered quartzite rubble, chuna lime-white, sun-ochre plaster, and kiln brick. On the quiet western valley margin at `(3310, -560)` we crafted the village **shamshan (cremation ground)** — an open pillared buff-sandstone mandap enclosed by low rubble walls with a ritual open stone well and gnarled neem shade — while the village chowk near the trailhead features a covered pink-stone well, sacred peepal tree, cast-iron handpump, parked timber bullock cart, and **132 kV pylon #6** on the northern ridge slope.

## c18_9 — Way To Temple Southern Foothill Approach (16 buildings, 1 road)

Bordering `z17` (Galtaji South & Agra Road) along `z = 0`, `c18_9` links the southern valley houses (`b0`–`b15`, 100% replaced) onto **`Way To Temple`** (`rd0`, 100% covered with warm sandstone Kota pavers). Each terraced foothill homestead uses distinct stone-rubble, ochre plaster, or whitewashed brick detailing with neem and bougainvillea accents, while **132 kV pylon #7** at `(3385, -340)` carries the transmission corridor cleanly south toward Agra Road.

## c19_3 — Jaisinghpura Khor East, Petrol Pump, Weighbridge & Marble Belt (279 buildings, 133 roads)

The eastern highway commercial hub of Z05 (`b0`–`b278`, 100% replaced across 949 placements; all 133 roads 100% covered and stitched to `z04` north and the eastern world edge). Along **Jamwa Ramgarh Road** we anchored: (a) a northern SH-55 directional gantry; (b) a **highway petrol pump forecourt** with blue-post canopy shelter, cashier cabin, yellow fuel tanker, red-white bollards, and caged night floodlight; (c) a mustard **weighbridge / dharamkanta** house with boom barrier and queued 7 m goods truck; (d) an **Agra/Jamwa-belt marble & stone-cutting yard** with upright Dholpur pink, Jodhpur buff, and Karauli red stone slabs racked on edge beside a raw RCC cutting shed and steel flatbed/Tata Ace loaders; and (e) a second trucker dhaba with plank dining furniture, marigold chai tapri, and indigo-signed tyre puncture bay. Dense surrounding Jaisinghpura Khor residential lanes feature multi-storey stacked walls, rooftop tanks, shopfronts, and sodium lighting.

## c19_4 — Parwat Colony & Ganesh Bazar Foothills (99 buildings, 32 roads)

South of Jamwa Ramgarh Road, `c19_4` rises from the 9 m valley floor up to the 88 m Aravalli foothill skirt, encompassing **Parwat Colony** and **Ganesh Bazar** (`b0`–`b98`, 100% replaced; all 32 lanes 100% covered). At `(3665, -2140)` a second foothill marble/stone depot stacks dressed sandstone slabs on edge beside a dusty mustard Tata Ace loader. Residential lanes step organically up the slope with alternating peeling-pink, warm-ivory, red-brick, and quartzite-rubble houses, rooftop water tanks, neighborhood chai/kirana fronts, handpumps, and neem canopy.

## c19_5 — Eastern Aravalli Barren Escarpment (0 buildings, 0 roads)

Steep eastern quartzite escarpment (`21–113 m`) with zero buildings, roads, or procedural tree clusters. We populated the rugged scree slopes with 26 hand-placed Aravalli boulder crags, angular rock ledges, and hillock outcrops with varied scales and organic golden-angle distribution so the eastern cliff skyline reads naturally from Jaisinghpura Khor and the Amagarh trails.

## c19_6 — Amagarh Leopard Reserve Mid-Ridge Safari Loop (0 buildings, 1 road)

Traversing the eastern mid-ridge (`45–193 m`), **`Amagarh Leopard Reserve Trail`** (`rd0`, 100% covered) loops through dry Aravalli woodland. Along the switchback we composed 45 placements of kikar scrub, gnarled neem, flowering agave, dead skeletal snags, and weathered quartzite boulders framing leopard-sighting clearings.

## c19_7 — Amagarh Leopard Reserve High-Ridge Panorama (0 buildings, 1 road)

Averaging 163 m elevation (peaking at 198 m), `c19_7` forms the dramatic upper safari corridor along **`Amagarh Leopard Reserve Trail`** (`rd0`, 100% covered). Forty-eight non-grid placements of angular crag boulders, windswept dry neem, crooked kikar, fallen logs, and desert agave reinforce the semi-arid Aravalli silhouette above the eastern plains.

## c19_8 — Shree Mata Vaishno Devi Trail Steep Ascent (2 buildings, 2 roads)

Climbing from 89 m to 185 m, **`Shree Mata Vaishno Devi Trail`** (`rd0`, `rd1`, 100% covered in sandstone Kota paving) winds past two hillside caretaker dwellings (`b0`, `b1`) rebuilt in Aravalli stone rubble and chuna white. Mid-ascent at `(3668, -458)` we placed a four-pillared buff-sandstone pilgrim rest chhatri and a wayside saffron-domed Devi shrine (`street.misc.shrine.a`) shaded by hillside neem and kikar trees.

## c19_9 — Hero Shree Mata Vaishno Devi Hillock Mandir Complex (4 buildings, 2 roads)

Crowning the southeastern summit (`103–182 m`) where **`Shree Mata Vaishno Devi Trail`** meets **`Way To Temple`** (`rd0`, `rd1`, 100% covered and stitched to `z17` south), `c19_9` delivers Z05's signature hilltop temple landmark. Around the four hillside temple-precinct footprints (`b0`–`b3`, 100% replaced) we hand-composed a multi-part Rajasthani mandir: carved Jaipur-pink Nagara shikhara, four-pillared buff-sandstone sabha mandapa, Karauli red-sandstone garbhagriha doorway, **interior Makrana ivory marble sanctum altar (`decor.mandir.marble_makrana`) with lit brass diya**, carved red-sandstone entrance steps, deep stambh oil-lamp pillar, tall saffron-bannered dhwaja stambha, antique teak temple bell frame, trailhead marigold garland cart, and warm heritage sandstone chhatri lanterns glowing over the summit terrace at night.
