# Zone Z09 — Sikar Road Industrial West: Architectural Dossier

> **Zone:** `z09` (Sikar Road Industrial West) · **Chunks:** `c0_5` through `c4_7` (15 × 400 m)  
> **Real Jaipur Grounding:** Northern Vidyadhar Nagar Sectors 6–9, Vidhya Vihar Road, RPA Road & Vidyadhar Nagar Road industrial feeders, VKI (Vishwakarma Industrial Area) south fringe, Amanishah Nallah basin, Papad Hanuman Ji Road approach, and eastern worker basti bordering Jhotwara West (`z10`) and Nahargarh foothills (`z01`/`z06`).  
> **Theme Bible District:** District 4 — Industrial & Perimeter (`fleet/reports/part1-w22-THEME.md`): 70–75% raw RCC, kiln/painted brick, Aravalli rubble, sun-worn patched asphalt; 15–20% corrugated GI tin sheds, rolling steel shutters, industrial sliding gates; ≤10% hand-painted boundary-wall ads, yellow earthmovers, saffron/blue trucks, chai tapris, vermilion shrines, and 210L chemical/oil drums.

---

## Research Summary & Field Grounding

Before placing a single object, we projected `z09`'s world rectangle (`x ∈ [-4000, -2000]`, `z ∈ [-2000, -800]`, rotated `20.9001°` around Jaipur center `26.9408°N, 75.8193°E`) onto real Jaipur (`26.9562°N–26.9681°N, 75.7871°E–75.8051°E`). Key verified ground truth:
- **Named arterial roads:** `Vidhya Vihar Road` crosses `c0_6` directly (5 named tertiary segments) and connects south through `c0_7` into **RPA Road** (`c0_8` in `z13`) and **Vidyadhar Nagar Road** (`c1_8`, `c2_8`, `c4_8` in `z13`), while feeding north-west toward **Sikar Road** and **Vishwakarma Industrial Area (VKI) Road No. 1–6 & 14** (Jaipur's 2,000-acre RIICO industrial estate founded in 1968).
- **Industrial typologies:** Transport Nagar truck booking yards and dharam-kanta weigh-bridges; steel-shutter godown rows for cement, pipes, and marble/granite slabs; lathe, welding, and tyre-retreading workshops spilling onto gravel verges; 210L lubricant and chemical drum yards; boundary walls carrying hand-painted cement, tractor, and exterior-paint ads; and daily-wage labour chowks anchored by chai tapris, plank benches, paan cabins, bamboo pyaus, and vermilion Hanuman shrines.
- **Topographic & ecological transition:** Terrain dips to `59.8 m` along the Amanishah drainage trough (`c2_6`–`c3_6`, pure semi-arid Aravalli kikar and dry neem scrub) and rises to `84–86 m` along the northern `z01` border (`c1_5`, `c2_5`) and Nahargarh western scarp (`c4_5`–`c4_7`).

---

## Chunk `c0_5` — VKI South-West Industrial Fringe

**Street character:** Positioned at the north-west corner of `z09` directly south of `z01` (Nahargarh West Wilds), `c0_5` marks the abrupt edge where Jaipur's Sikar Road godown belt yields to Aravalli scrub. Its 72 procedural buildings cluster strictly in the southern half (`SW: 35, SE: 37`), leaving the northern ridge open.

- **Sikar Road West 80m Steel Godown Row (`b27` @ `-3719, -1663`):** Replaced the 80.1×16.1 m linear footprint with corrugated GI lean-to canopies (`rooftop.structure.shed.tin_leanto_4m`), precast RCC bays, and a Tata Ace tarpaulin mini-truck backing into the loading shutter beside wooden pallets and a dented 210L oil drum. Chosen over plastered walls to read immediately as heavy-freight warehousing.
- **VKI Fringe Engineering & Pipe Works (`b23` @ `-3921, -1729`):** Dressed this 30.1×31.7 m 2-storey factory plot with a half-open workshop shutter (`market.shop.shutter.half.a`), interior slotted-angle steel hardware shelf (`market.shop.wall.shelf.b`), 19kg weathered welding cylinder, tyre-retreading barrier row, and open-frame yellow diesel genset for power-cut lathe operation.
- **Collector Lanes (`rd0`–`rd12`) & Scrub Verge:** Re-laid all 13 residential/unclassified/track lines in `service_5m_10m_patched` and `1l_10m_gravel_shoulder` (`dusty_dry` / `sun_bleached`), shaded by dry-sparse neems and crooked kikar trees along the northern slope.
- **Edge decisions:** West border tracks (`rd0`, `rd2`, `rd3`, `rd4`, `rd8`) terminate cleanly at `x = -4000`; south lanes (`rd1`, `rd10`, `rd11`, `rd12`) stitch directly into `c0_6` at `z = -1600`.

---

## Chunk `c0_6` — Vidhya Vihar Road Godown & Transport Corridor

**Street character:** Anchored by the real named **Vidhya Vihar Road** (`rd10`, `rd11` tertiary spine), `c0_6` is a classic Jaipur wholesale and logistics corridor. Massive 40–50 m industrial plots dominate the central band, separated by narrow service alleys where auto-body mechanics and marble cutters work under corrugated overhangs.

- **Vidhya Vihar Road Main Logistics Depot (`b56` @ `-3802, -1454`, 48.5×44.4 m):** Composed as a full freight compound with a corrugated-steel dispatch cabin (`street.misc.cabin.c`), 4.8 m industrial sliding steel gate (`walls_gates.gate.sliding_rail.industrial_480`), parked 7 m saffron highway goods truck, closed container truck, steel-pipe flatbed truck, warehouse forklift, 250kVA JVVNL plinth transformer, 5000L Sintex tank, and a `Maha Shakti Cement` painted boundary-wall ad.
- **Vidhya Vihar Truck Booking & Weigh Cabin (`b54` @ `-3840, -1450`):** Paired a dharam-kanta weigh-bridge attendant booth (`street.misc.cabin.d`) with a queued 7 m goods truck, Tata 407 tarpaulin pickup, silent DG genset, `Kisan Power Tractor` painted wall ad, and a roadside chai handcart (`market.cart.chai.tapri.b`) serving drivers awaiting weigh-slips.
- **Sikar Belt Marble & Cement Godown (`b118` @ `-3749, -1448`, 51.2×40.5 m) & SW Tyre Yard (`b1`):** Varied across raw RCC, repaired red brick, faded rolling shutters, and corrugated tin sheds—strictly alternating materials and variants so no two adjacent bays along Vidhya Vihar Road share identical facades.
- **Road network (`rd0`–`rd103`):** Covered all 104 polylines with `2l_7m_10m_patched`/`tire_worn` along Vidhya Vihar Road and `service_5m_10m_patched`/`1l_5m_plain` across tight cross-lanes, illuminated at night by 26 cobra LED poles (`6500K` on the tertiary spine, `3000K` inside alleys).

---

## Chunk `c0_7` — Sikar Road / RPA Road Transport Nagar Hub (Hero Chunk)

**Street character:** The southern gateway of `z09`, where the 11 m secondary arterial from **RPA Road** (`c0_8` in `z13`) enters Jaipur's western freight hub. `c0_7` holds 286 footprints including the giant 3,890 m² `b0` logistics yard, making it the flagship Transport Nagar showcase of the zone.

- **Transport Nagar Central Freight Yard (`b0` @ `-3623, -975`, 45.2×86.0 m):** Built out as a bustling multi-vehicle freight terminal with corrugated booking office, industrial sliding gate, 7 m highway goods truck, closed container lorry, steel-pipe flatbed, forklift, Portland cement-bag pallet, 250kVA plinth transformer, 5000L Sintex water tank, and painted cement boundary ad.
- **RPA Road Weigh-Bridge Terminal (`b42` @ `-3933, -938`) & Heavy Machinery JCB Yard (`b53` @ `-3870, -916`):** Combined a dharam-kanta weigh booth with Jaipur's unmistakable Sikar Road earthmoving rental look—yellow JCB 3DX backhoe (`vehicles.jcb.backhoe.a`), Escorts Hydra mobile crane (`vehicles.crane.hydra.a`), tracked mini excavator, fire-burnt hydraulic oil drum, stacked impact tyres, and a rusted watchman tin cabin.
- **Sikar Road Entry Labour Chowk (`b29` @ `-3934, -835`):** Placed a lively morning-shift daily-wage chowk right off the south arterial: complete chai tapri stall (`market.cart.chai.tapri.a`) with wooden plank bench, corner paan cabin, night-lit egg-bhurji cart, 3-matka bamboo pyau, vermilion Hanuman shrine, brick dalao waste enclosure, Sharma Chai signboard, and parked CNG/beater auto-rickshaws.
- **South border stitching (`z = -800` → `z13`):** Secondary arterial segments (`rd1`, `rd3`, `rd4`, `rd16`) and collector lanes continue cleanly to the `z = -800` border to meet `z13`'s RPA Road centerline.

---

## Chunk `c1_5` — North-Central VKI Fringe & Brick-Depot Edge

**Street character:** A quiet 59-building transition zone along the north-central border with `z01` (Nahargarh West Wilds). Unlike the dense godown spines to the west, `c1_5` is dominated by open aggregate plots, brick-kiln tractor depots, and stone-rubble compounds framed by dry Aravalli scrub.

- **North Fringe Brick & Sand Tractor Depot (`b7` @ `-3320, -1889`, 31.7×20.6 m):** Dressed with steel tractor trolleys loaded with red clay bricks and Banas river sand (`vehicles.tractor.trolley.bricks.a/sand.a`), a dusty private water-supply tanker, six-bag cement pyramid, and a weathered watchman tin shack.
- **Northern Perimeter Storage Shed (`b30` @ `-3393, -1900`):** Framed in Aravalli stone-rubble walls (`stone_rubble.h220_w3`), corrugated GI lean-to canopies, and Tata Ace cargo staging, avoiding polished urban finishes so the northern horizon blends naturally into `z01`'s wilderness.
- **Pedestrian ridge link (`rd5`):** Stitched east across `x = -3200` into `c2_5`'s unpaved trailhead, shaded by 60 kikar, dry neem, and thorny ber bushes.

---

## Chunk `c1_6` — Central Industrial Workshops & Marble Stockyards

**Street character:** With 288 footprints and 57 road segments, `c1_6` is the dense working core between Vidhya Vihar Road and the Amanishah drainage basin. Ground-floor bays here are active lathe, welding, and marble-cutting workshops that spill drums, water tanks, and repair vehicles onto every gravel verge.

- **Central Marble & Granite Cutting Yard (`b67` @ `-3372, -1271`, 26.4×33.1 m):** Composed with a 4 m GI tin saw-shelter, 2000L Sintex slurry-water tank, brick/stone tractor trolley, rusted India Mark II handpump for washing marble dust, sandstone chip rubble pile, and `Rajasthan Hardware & Paints` signage.
- **West Welding & Lathe Cluster (`b3` @ `-3566, -1360`):** Half-open rolling shutter exposing interior slotted-angle steel shelving, weathered 19kg oxy-acetylene cylinder, tyre stacks, `Bharat Tyre` board, dusty Tata Ace under body-repair, yellow open-frame diesel genset, and iron billet hand-trolley.
- **Chemical Drum & Industrial Oil Depot (`b169` @ `-3506, -1454`):** Clustered soot-burnt, rusted-oxide, overflowing, and hazard-banded 210L drums (`street.waste.drum.a/b/c/e`) alongside stacked 15L oil tins, a Tata 407 steel-cage drum truck, oil-stained 100kVA transformer, and a `Weather Shield Paints` painted wall ad.
- **Architectural rhythm:** Alternated precast RCC, kiln red brick, mixed-patch masonry, and rolling shutters across SW (127 bldgs) and SE (104 bldgs) blocks, stacking faded 2nd-storey plaster walls on 2-floor footprints to break roofline monotony.

---

## Chunk `c1_7` — Vidyadhar Nagar Road Industrial Workshop & Drum Belt

**Street character:** Holding 383 footprints and 106 road segments directly north of **Vidyadhar Nagar Road** (`c1_8` in `z13`), `c1_7` is Jaipur's gritty small-manufacturing engine: tyre-retreading bays, engineering warehouses (`b43` at 2,178 m²), chemical drum compounds, and worker tea corners.

- **2178m² Industrial Engineering & Warehouse Complex (`b43` @ `-3301, -933`):** Anchored with a corrugated logistics cabin, 4.8 m sliding gate, 7 m goods truck, container lorry, flatbed pipe truck, forklift, 250kVA plinth transformer, 5000L Sintex tank, and painted cement wall ad.
- **Chemical Drum Yard (`b45` @ `-3332, -1008`) & Tyre Retreading Row (`b77` @ `-3393, -1019`):** Paired four distinct 210L oil-drum conditions, 15L oil-tin pyramids, Tata 407 cage trucks, and vulcanizing tyre barriers with half-open workshop shutters showing interior hardware shelves and welding gas cylinders.
- **Vidyadhar Nagar Rd Entry Labour Chowk (`b147` @ `-3456, -827`):** Positioned a worker-shift gathering hub just inside the `z13` border—chai tapri, wooden plank bench, paan kiosk, egg cart, bamboo pyau, Hanuman shrine, and waiting CNG autos.
- **Road coverage & border continuity:** All 106 polylines (tertiary feeders, residential lanes, and pedestrian cut-throughs) are re-laid cleanly without junction overlaps, meeting `z13` seamlessly along `z = -800`.

---

## Chunk `c2_5` — Aravalli Piedmont Scrub & Nahargarh West Trail

**Street character:** Zero procedural buildings (`b = 0`) and a single 4 m unpaved pedestrian ridge trail (`rd0`) crossing the north-west corner into `z01` (Nahargarh West Wilds) at `z = -2000`. Terrain climbs to `86.4 m`—the highest point in `z09`.

- **Trailhead Shrine & Semi-Arid Ecology:** Covered `rd0` in dusty `1l_10m_gravel_shoulder` / `1l_5m_plain` modules stitched directly to the `z = -2000` border, punctuated by a saffron-cloth draped stone trailhead altar (`street.misc.shrine.f`), sandstone rubble drift, and 75 crooked kikar, dry-scrub kikar, umbrella babul, sparse dry neem, thorny ber, and wild dusty bushes. Zero streetlights preserve dark-sky wilderness readability at night.

---

## Chunk `c2_6` — Amanishah Nallah Upper Basin & Rubble Depots

**Street character:** Dropping into the Amanishah drainage basin (`62.5–80.4 m`), `c2_6` holds 83 buildings tucked into the southern half (`SW: 50, SE: 33`) while the north remains farmland and scrub. Construction here shifts noticeably from urban concrete to Aravalli stone-rubble masonry and rural brick/aggregate yards.

- **Amanishah Brick & River-Sand Depot (`b66` @ `-2992, -1261`, 28.0×23.4 m):** Populated with red-brick and Banas river-sand tractor trolleys, a private water tanker refilling from basin borewells, six-bag cement stacks, and a rusted watchman tin cabin.
- **Basin Edge Stone-Rubble Yard (`b31` @ `-3098, -1294`):** Framed in `stone_rubble.h220_w3` / `h250_w3` walls, corrugated tin lean-to saw shelter, 2000L Sintex tank, rusted handpump, and sandstone chip rubble piles.
- **Basin canopy & roads:** Re-laid all 16 collector and service roads (`rd0`–`rd15`), bordered by 65 kikar, dry neem, and thorny scrub clusters following real `tr` coordinates.

---

## Chunk `c2_7` — Amanishah Nallah Crossing & Vidyadhar Nagar North Edge

**Street character:** Sitting at the lowest elevation in `z09` (`59.8 m`) where **Vidyadhar Nagar Road**'s north feeder crosses the Amanishah drainage channel, `c2_7` concentrates 85 buildings in the NW/NE quadrants (`NW: 70, NE: 10, SE: 5`) alongside stone offloading plots and culvert-side repair sheds.

- **Amanishah Tanker & Stone Offload Yard (`b38` @ `-3103, -1150`):** Deployed private water tanker, brick and river-sand tractor trolleys, sandbag pyramid, and watchman tin cabin matching the real tanker-filling yards found along Jaipur's northern nallah crossings.
- **Vidyadhar Nagar North Culvert Workshop (`b43` @ `-3135, -1134`):** Half-open shutter repair bay with interior steel shelving, welding gas cylinder, tyre-retreading row, dusty Tata Ace, yellow diesel genset, and `Bharat Tyre` board serving heavy trucks climbing out of the basin.
- **Cross-chunk stitching:** Tertiary road segments (`rd4`, `rd5`, `rd6`, `rd13`) stitch continuously westward into `c1_7` and northward into `c2_6`, while `rd15` connects east into `c3_7`.

---

## Chunk `c3_5` — North-East Piedmont Scrub & Outlying Foothill Sheds

**Street character:** Almost pure Aravalli foothill farmland and forest (`b = 7`, all in SE corner) bordering `z01` to the north. Elevations roll from `62.9 m` to `81.6 m`.

- **Outlying Stone-Rubble Caretaker Compounds (`b0`–`b6`):** Replaced all 7 small rural/industrial footprints with Aravalli rubble walls, weathered red brick, and corrugated tin shelters, grounded beside a saffron trailhead shrine and 70 kikar/neem/scrub placements.
- **Border stitching:** Pedestrian foothill path (`rd1`) runs cleanly from `z = -2000` (`z01` border) east into `c4_5` at `x = -2400`; `rd0` links seamlessly into `c4_5`'s residential collector.

---

## Chunk `c3_6` — Central-East Scrub Buffer & Culvert Link Road

**Street character:** The open green-dust buffer (`b = 2`, `rd = 1`) separating the Amanishah basin from Jaipur's eastern worker colonies. A single 5 m unclassified gravel connector (`rd0`) cuts diagonally from `(-2800, -1298)` to `(-2400, -1503)`.

- **Culvert Connector & Caretaker Huts (`b0`, `b1`):** Rebuilt both SW footprints in Aravalli stone rubble and weathered brick, punctuated along the connector verge by a weathered `Ultra Cement` highway painted wall ad, sandstone rubble heap, saffron stone altar, and 70 semi-arid kikar and dry neem trees.

---

## Chunk `c3_7` — Papad Hanuman Approach & South-East Workshop Quarter

**Street character:** Urban density rebounds sharply in `c3_7`'s SE quadrant (`199` of `207` buildings), marking the western edge of the worker colony and **Papad Hanuman Ji Road** feeder rising toward `c4_7` and bordering `z13` to the south.

- **Papad Hanuman Approach Marble & Hardware Yard (`b101` @ `-2410, -912`):** Corrugated GI saw shed, 2000L Sintex water tank, brick tractor trolley, rusted India Mark II handpump, sandstone rubble pile, and `Rajasthan Hardware & Paints` board.
- **SE Worker Lane Shrine & Chai Corner (`-2500, -840`):** Grounded the colony's main collector with a chai tapri, wooden plank bench, paan kiosk, egg-bhurji cart, 3-matka pyau, vermilion Hanuman shrine, and parked auto-rickshaws.
- **Workshop lanes (`rd0`–`rd31`):** All 32 polylines covered with patched residential and open-drain narrow road modules, stitching cleanly south to `z13` (`z = -800`) and east into `c4_7` (`x = -2400`).

---

## Chunk `c4_5` — Nahargarh Western Foothill Plots (`z01` / `z06` Border)

**Street character:** Perched below the Nahargarh western ridge (`62.3–79.4 m`) at the north-east corner of `z09`, `c4_5` contains 129 tight-clustered foothill buildings (`SW: 95, SE: 31`) mixing stone-cutting yards with 2-storey masonry worker blocks.

- **Nahargarh Foothill Stone & Marble Yard (`b101` @ `-2198, -1650`, 22.3×31.4 m):** Composed with a GI tin cutting canopy, 2000L Sintex water tank, brick trolley, rusted handpump, stone offcut pile, and `Rajasthan Hardware` signage.
- **Foothill masonry rhythm:** Weighted heavily toward Aravalli `stone_rubble`, `brick_red`, and `mixed_patch` walls with 2nd-storey plaster stacks on 2f footprints, framed by 55 kikar/neem foothill trees.
- **Border continuity:** Pedestrian trail (`rd19`) exits cleanly north to `z01` at `z = -2000`; southern collectors (`rd2`, `rd3`, `rd5`, `rd6`, `rd8`, `rd14`) stitch directly into `c4_6` at `z = -1600`.

---

## Chunk `c4_6` — East Workshop Fringe & Jhotwara West Border (`z10`)

**Street character:** Bordering `z10` (Jhotwara West & Village Fringe) along `x = -2000`, `c4_6`'s 115 footprints occupy the northern half (`NW: 81, NE: 33`), stepping down into marble fabrication yards, drum workshops, and foothill collector roads.

- **Jhotwara Border Marble & Fabrication Depot (`b23` @ `-2279, -1536`, 22.8×37.3 m):** Tin lean-to saw shelter, 2000L Sintex tank, brick tractor trolley, rusted handpump, rubble pile, and hardware signboard.
- **East Fringe Drum & Auto Workshop (`b19` @ `-2273, -1507`):** Grouped fire-burnt, rusted, and hazard-banded 210L oil drums with 15L lubricant tins, Tata 407 cage truck, oil-stained 100kVA transformer, and painted exterior-paint boundary ad.
- **Road network (`rd0`–`rd31`):** Continuous residential/service modules connecting `c4_5`, `c3_6`, and `c4_7`, with `rd8` climbing toward the eastern `z10` border.

---

## Chunk `c4_7` — Dense Industrial Labour Colony & Eastern Freight Hub (Hero Chunk)

**Street character:** The most complex and densely populated chunk in `z09`—**1,102 procedural buildings** packed into 400×400 m (`SW: 429, SE: 451, NE: 193, NW: 29`), where Jaipur's industrial workforce lives right behind the workshops, anchored by a colossal 4,036 m² eastern freight depot (`b120`) and bordering both **Jhotwara West (`z10`)** and **Vidyadhar Nagar Road (`z13`)**.

- **Eastern 4036m² Freight & Truck Depot (`b120` @ `-2164, -1100`, 58.8×68.6 m):** Full heavy-logistics compound with corrugated site office, 4.8 m sliding steel gate, 7 m highway goods truck, container truck, steel-pipe flatbed, forklift, cement-bag pallet, 210L oil drums, 250kVA plinth transformer, 5000L Sintex tank, and `Maha Shakti Cement` wall ad.
- **Vidyadhar Nagar Rd South-East Godown & JCB Yard (`b395` @ `-2332, -817`, 39.9×32.2 m):** Earthmoving and heavy-equipment compound featuring yellow JCB 3DX backhoe, Escorts Hydra mobile crane, tracked mini excavator, burnt hydraulic drum, stacked impact tyres, and watchman tin shack just inside the `z13` border.
- **Labour Chowk Chai Tapri & Workshop Hub (`b113` @ `-2148, -1034`):** The social heart of the worker basti—chai tapri with crate stacks, brick-supported wooden plank bench, paan cabin, night-lit egg-bhurji cart, 3-matka bamboo pyau, vermilion Hanuman shrine, brick dalao waste enclosure, Sharma Chai signboard, and waiting CNG/beater autos.
- **High-Density Basti Anti-Repetition Craft (1,102 footprints):** Rather than stamping uniform blocks across SW/SE lanes, we drew from 35+ compact wall, corner, collapsible-grill, narrow-shutter, tin-cabin, and double-godown-door recipes with organic ±5° orientation jitter and selective 2nd-storey plaster stacks on 2f–3f tenements—keeping every tight gali visually varied with zero AABB collisions and zero handmade-ness flags.
- **Dual-border stitching:** South border lanes (`rd6` et al.) terminate cleanly within 2 m of `z = -800` (`z13`), and eastern lanes approach `x = -2000` (`z10`).


---

## Demolition Audit Addendum (orchestrator, V0.19.0)

The fleet review audited this zone's `1` G2 demolition warnings against the real
road polylines and chunk borders in the source data. Classification:

- **1** × real road centerline (class-5 carriageway) passes through the plot

<details><summary>Per-plot audit</summary>

- `b98` (c1_6, 5.7x5.3 m, 1F) @ (-3454, -1249): real road centerline (class-5 carriageway) passes through the plot — road precedence
</details>
## Part 5 W1 Rebuild & Look Bible
- **Rebuilt by**: Part 5 Work Order 1 (`part5/w1`)
- **Look Bible (Sikar Road Industrial West)**: Full-walled corrugated-tin and lime-plaster godowns (`godown_shed.a`), 2-bay sawtooth-roof factories (`factory_bay.a`), 2-story transport dispatch offices (`transport_office.a`), fabrication workshops (`workshop_bay.a`), and G+1 pucca worker colony houses & corner rowshops (`worker_house_g2.a`, `worker_rowshop.a` in `c4_7`).
- **Ground & Lighting**: Bare dirt replaced with poured `concrete_apron.a` yards, `compound_wall.a` perimeters, `depot_gate_pier.a` entries, `weighbridge_canopy.a` (`c2_6`), `road_kerb_shoulder.a`, and 11.5m twin-head `sodium_floodmast.a` towers producing warm golden-amber night pools.
- **Ground & QA**: Dual-constraint settling (`jw-height` 400m/51-grid + bilinear `heightAt`), 100% G1 variant repair, 100% G2 building coverage (upgrading `b*` footprints in place), zero G3a overlaps, and Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) placed in-situ across `c0_6`, `c0_7`, `c1_6`, `c1_7`, `c2_6`, `c3_7`, `c4_7`.
