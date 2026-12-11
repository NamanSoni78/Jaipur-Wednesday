# Z28 Research & Architectural Notes — Jaipur Junction South & Bhankrota

## 1. Zone Overview & Real-World Geography

Zone **Z28 (`z28`)** covers a 2,000 m × 1,200 m (15 chunks: `c0_17`–`c4_19`, world `x ∈ [-4000, -2000]`, `z ∈ [2800, 4000]`) swath of southwest-central Jaipur, spanning from the south face of **Jaipur Junction Railway Station** and **Station Approach / Ram Mandir Road / Kabir Marg** across **Hasanpura** and **Khatipura** residential colonies out to the **Sirsi Road** corridor, **Jacob Road** civic fringe, and the **Bhankrota** peri-urban plot-and-field margin.

- **Procedural coverage base:** 3,709 buildings across 15 chunks (plus 709 road polylines, 3,443 tree spots, 496 street-light spots).
- **Named landmarks in `landmarks.json`:**
  1. **Jaipur Railway Station** (`-3345.6, 2908.0`, chunk `c1_17`) — North Western Railway (NWR) headquarters hub, busiest station in Rajasthan; south/west yard, platform-edge fabric, and approach corridors extending east through `c3_17` and `c4_17`.
  2. **Silver Leaf School, Jaipur** (`-2286.1, 3277.1`, chunk `c4_18`) — established CBSE-affiliated neighborhood school campus near Hasanpura Road / Sharma Colony, characterized by institutional cream-and-mint plaster wings, boundary walls with iron grilles, shaded neem courtyard, and morning auto/van drop-off.
- **Neighboring zones for border stitching:**
  - **North (`j=17` edge, `z = 2800`):** `z26` Ajmer Road & Science Park (`c1_17`, `c2_17`, `c3_17`, `c4_17` road crossings).
  - **East (`i=4` edge, `x = -2000`):** `z27` Ganga Jamuna & C-Scheme South and `z29` Sanganer & Airport South (`c4_17`, `c4_18`, `c4_19` crossings along Station Approach, Hasanpura Road, Jacob Road, Sirsi Road).
  - **West (`i=0`, `x = -4000`) & South (`j=19`, `z = 4000`):** World perimeter edge (Bhankrota fields & Sirsi Road south exit).

## 2. Real Road Network (Extracted from Chunk `rd` Data)

Every named road in Z28 shapes the street character and placement hierarchy:

| Real Road Name | Chunks | Road Class | Real-World Street Character |
|---|---|---|---|
| **Station Approach** | `c4_17` (9 segs) | Primary / Secondary | Jaipur Junction south approach plaza: chaotic auto-rickshaw stands with painted route boards, blue/red SBI & bank ATM cluster, 24-hour tea-and-poha stalls, budget lodge frontages, luggage-porter resting benches, high-mast sodium/LED floodlights, dusty patched asphalt. |
| **Ram Mandir Road / Ram Mandir Rd** | `c3_17` (6), `c4_17` (5) | Primary / Tertiary | Wide railway-adjacent arterial connecting Station Approach to Kabir Marg and Hasanpura; flanked by NWR railway colony compound walls, overbridge abutments, small hardware/electrical/medical shops, and neem-shaded footpaths. |
| **Kabir Marg** | `c3_17` (2), `c4_17` (4) | Primary / Residential | Historic Bani Park / Station-side arterial with mixed 2–3 storey cream stucco, faded Jaipur pink, and brick-painted residential-commercial buildings, coaching boards, and parked scooters. |
| **Kailash Marg** | `c4_17` (1) | Residential | Quiet station-adjacent residential connector with lime-washed boundary walls, neem trees, and older 1970s–80s plaster houses. |
| **Hasanpura Road** | `c4_18` (2), `c4_19` (1) | Primary / Tertiary | Busy mixed-use corridor linking railway workshops, ESI/civic compounds, Silver Leaf School (`c4_18`), and south-side eateries/dhabas; heavy auto and tempo traffic, corrugated tin overhangs, overhead power drops. |
| **Sirsi Road** | `c3_19` (17), `c4_19` (6), `c2_19` (1) | Tertiary arterial | Major western suburban artery through Khatipura south toward Vaishali Nagar / Bhankrota; continuous commercial ground floors (dairy, bakery, coaching, opticals, medical, mobile repair) under 2–3 storey residential flats, flex hoardings, cobra-head LED streetlights. |
| **Jacob Road** | `c4_19` (6) | Tertiary / Civic | Civil Lines / Jacob Lines edge: quieter bungalow-style institutional and residential compounds in Civil Lines cream (`#dfd3bc`) and mint-sage (`#b5c2b2`), red terracotta/brick accents, mature neem & amaltas canopies, Kota stone footpaths. |

## 3. District Sub-Zones & Theme Bible Application (`part1-w22-THEME.md`)

Applying the **75% warm mineral base / 15% weathered structural neutrals / ≤10% jewel accents** GTA-6 look rule across Z28's four distinct urban fabrics:

1. **Railway Civic & Station South (`c1_17`, `c2_17`, `c3_17`, `c4_17`):**
   - **Base walls:** Civil Lines cream (`chuna_white`, `warm_ivory`, `stained_cream`), faded Jaipur pink (`faded_jaipur`, `dusty_rose`, `jaipur_wash`), Dholpur/Karauli sandstone plinths (`dholpur_pink`, `jodhpur_buff`), and raw/painted RCC (`raw_concrete`, `jaipur_painted`) for railway sheds, overbridge abutments, and platform walls.
   - **Street life:** Auto stands (`street.shelter.autostand.*`), parked CNG/diesel/decorated autos, chai & poha/chaat tapris (`market.cart.chai.tapri.*`, `market.cart.chaat.*`), SBI/bank ATM blades (`signage.biz.atm.*`), porter benches (`street.bench.stone.*`, `street.bench.concrete.*`), charpais/bedding sheets near shaded waiting edges, police/water barriers, high-mast & cobra-head lights (`lights.post.highmast.*`, `lights.post.cobra.*`), cool 6000K shop tubes contrasting 2200K sodium streetlamps.
2. **Khatipura & Hasanpura Dense Mixed Residential (`c2_18`, `c3_18`, `c3_19`):**
   - **Base walls:** Tightly rhythm-varied 2–3 floor residential/shop-house frontages alternating `brick_painted` (`whitewash_worn`, `jaipur_wash`, `marigold_wash`), `lime_white` (`chuna_white`, `pale_ochre`, `mint_lime`), `pink_weathered` (`faded_jaipur`, `sun_ochre`), `pink_peeling`, and punctuating bare `brick_red` (`kiln_red`, `dusty_clay`). Never twin neighbors.
   - **Street life:** Rolling shutters, teak/flush doors, jaali windows, rooftop water tanks & DTH dishes, tangled overhead power drops (`power_infra.bundle.*`), parked scooters/motorcycles, corner shrines (`street.misc.shrine.*`), milk/kirana/coaching boards along Sirsi Road.
3. **Institutional & Jacob Road Civic Edge (`c4_18`, `c4_19`):**
   - **Silver Leaf School (`c4_18`):** Multi-bay institutional compound in `lime_white` (`warm_ivory`, `mint_lime`) and `sandstone_ashlar` (`jodhpur_buff`), steel-bar compound gates, school auto-rickshaws (`vehicles.auto.school.a`), education/coaching signage, shaded neem & ashoka trees, Kota footpaths, and classroom/reception interior counters visible through ground-floor doors.
   - **Jacob Road (`c4_19`):** Larger set-back plots with compound walls, bougainvillea wall climbers, mature neem/amaltas/gulmohar trees, heritage globe/cobra posts.
4. **Bhankrota Fringe & South Fields (`c0_17`, `c0_18`, `c0_19`, `c1_18`, `c1_19`, `c2_19`):**
   - **Base walls:** Newly plotted JDA/colony perimeter walls (`precast_rcc`, `brick_red`, `stone_rubble`, `mixed_patch`), half-finished or fresh brick-and-plaster 2-storey independent houses, empty plots marked with boundary walls, precast fences, cement-bag stacks, and real-estate/plot hoardings (`street.misc.hoarding.*`).
   - **Vegetation & roads:** Arid fringe mix of kikar, dusty neem, date palms, dry bamboo/agave, sun-bleached/gravel-shoulder single-lane roads (`roads.seg.1l_10m_gravel_shoulder`, `roads.seg.1l_10m_patched`), occasional Tata Ace cargo tempos and parked tractors/bikes.

## 4. Chunk-Cluster Delegation Plan

To maintain deep per-chunk authorship across all 15 chunks (3,709 buildings + 709 roads), we split Z28 into 5 focused cluster streams:
- **Cluster A (Hero Station Core):** `c3_17`, `c4_17` (Jaipur Junction South Face, Station Approach plaza, Ram Mandir Road, Kabir Marg, Kailash Marg — 600 buildings)
- **Cluster B (Hero Station West & Yard):** `c1_17`, `c2_17` (Jaipur Railway Station landmark, rail yard & north Khatipura — 252 buildings)
- **Cluster C (Hero School & Jacob/Hasanpura East):** `c4_18`, `c4_19` (Silver Leaf School landmark, Hasanpura Road, Jacob Road, Sirsi Road east — 245 buildings)
- **Cluster D (Dense Khatipura & Sirsi Core):** `c2_18`, `c3_18`, `c2_19`, `c3_19` (dense residential galis + Sirsi Road commercial artery — 1,855 buildings)
- **Cluster E (Bhankrota Fringe & Fields):** `c0_17`, `c0_18`, `c0_19`, `c1_18`, `c1_19` (western fringe plots, boundary walls, fields' last stand — 757 buildings)
