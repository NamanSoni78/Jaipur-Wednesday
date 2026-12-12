# Zone Z18 Research Notes — Science Park & Railway North Yards (Rework)

**Zone ID:** `z18`
**Grid Rect:** `[0, 11, 4, 13]` (15 chunks × 400 m: `c0_11`–`c4_13`, X: `-4000..-2000 m`, Z: `400..1600 m`)
**Procedural Building Base:** 3,732 footprints across 15 chunks (100.0% replaced in rework: 3,732/3,732)
**Theme Bible District Mix:** Civic & Institutional (District 3 — Civil Lines / Shastri Nagar cream stucco, mint-sage, Kota limestone, Aravalli buff stone) + Industrial & Railway Perimeter (District 4 — raw RCC concrete, weathered red/cement brick, corrugated GI sheds, oxidized rust iron stages 1–4, chainlink/barbed perimeter fencing) + Dravyavati Wetland Parkland (dusty neem olive, river reeds, sarkanda grass, laterite earth paths).

---

## 1. Real Landmarks Inside Z18

1. **Regional Science Centre and Science Park (`c4_11`, world `(-2030.2, 729.2)`, `26.9413°N, 75.7976°E`)**
   - Located on Balaji Marg / RPA Road behind T.B. Hospital in Shastri Nagar (bordering Vidyadhar Nagar Road on the east).
   - **Architectural Character:** Formal modern civic campus set in manicured lawns and shade trees (amaltas, ashoka, neem). The centerpiece is the Vigyan Bhawan / Taramandal planetarium dome rising above clean sandstone-and-lime institutional wings with double-arcade colonnade galleries, an 8-pillar entrance portico, outdoor interactive physics exhibits (parabolic acoustic dish pairs, equatorial sundial, wave pendulum, optics plinth, planetary orbit scale), a lotus courtyard fountain, a sandstone baradari pavilion for visiting school excursions, visitor map & Rajasthan DST civic plaques, and parked school excursion buses.
   - **Rework Execution:** Upgraded with bespoke `handmade_z18.science.planetarium_dome.a` crowning the sandstone rotunda (`heritage.fort.bastion.round.base.a`), real two-storey sandstone ashlar & double-arcade east/west exhibition gallery wings topped by rooftop chhatris (replacing V0.19 rooftop-box placeholders), and 6× `handmade_z18.science.outdoor_exhibit.a` lawn plinths.

2. **Dravyavati Bird Park (`c2_13`, world `(-3030.8, 1507.3)`, `26.9380°N, 75.7854°E`)**
   - Built on the historic **Amanishah Waterworks** (Amanishah Head Works / Amanishah Nallah) site along Waterworks Road, between Bani Park / Pani Pech and Jhotwara Road as part of the 47.5 km Dravyavati River Rejuvenation Project (executed by Tata Projects).
   - **Landscape & Architectural Character:** Combines landscaped urban wetland gardens, mature shade trees (arjuna, peepal, neem, jamun, date palm), dense river reeds and *sarkanda* clumps along the Dravyavati channel (`wa` polygons in `c0_11`, `c0_13`, `c1_12`, `c1_13`), Kota-stone & paver walking trails, stepped stone wetland ghats, elevated timber-and-sandstone birdwatching hides, and the **Pumphouse Eco-Café & Heritage Waterworks Museum** (repurposed red-brick steam pumphouse with striped terrace awning, café seating, and river-conservation murals).
   - **Rework Execution:** Composed with 2× bespoke `handmade_z18.birdpark.watchtower_hide.a` towers overlooking the reedbeds, a full 4-wall red-brick Pumphouse Eco-Café (front/rear `brick_red.h250_w3` + west/east `painted_brick_2m.a` return walls, striped awning, chai signboard, and café chairs), stepped wetland ghats, sandstone baradari, timber birdwatching pergola, and 12 riparian reed/bamboo clusters.

3. **Elwood International School, Jaipur (`c2_13`, world `(-2914.6, 1353.9)`, `26.9389°N, 75.7870°E`)**
   - Civic educational campus tucked between Waterworks Road, Meera Marg, and the Dravyavati Bird Park edge in `c2_13`.
   - **Architectural Character:** Two-storey lime-white and plaster institutional block with four structural bays (`walls_gates.wall.lime_white.h250_w3` + stacked `interior_arch.wall.window_opening_3m.a` upper classroom corridors), 4-pillar assembly portico, morning assembly flagpole, boundary school mural, School Zone regulatory traffic sign, admissions hoarding, and queued yellow school bus (`vehicles.bus.school.large.a`) + school van (`vehicles.van.school.a`).

---

## 2. Real Roads & Neighborhood Corridors (from Chunk `rd` Data & Jaipur Geography)

### Western Industrial, Flyover & Ambabari Belt (`c0_11`, `c0_12`, `c0_13`, `c1_11`, `c1_12`, `c1_13`)
- **Ambabari Circle (`c0_12`) & Ambabari Road (`c0_13`):** Busy northern Jaipur commercial roundabout and arterial linking Sikar Road to Jhotwara and Vidyadhar Nagar; flanked by 2–3 storey plaster-cream commercial/residential blocks, coaching hoardings, auto stands, and JCTSL bus stops.
- **Sikar Road (NH-52) (`c0_13`, `c1_13`) & Jaipur Metro Orange Line Corridor (`c0_13`–`c4_13`):** Major 4-lane divided arterial carrying the Jaipur Metro Phase 2 Orange Line (Pani Pech to Ambabari corridor), surfaced with diverse 4-lane median, planter, tire-worn, zebra, and bus-bay modules rather than a single flat deck.
- **Jhotwara Road & Jhotwara Road Flyover (`c0_13`, `c1_13`, `c2_13`):** Heavy commuter artery crossing the Dravyavati channel and railway alignment; Nirwan Marg and Mandir Marg feed residential colonies south of the flyover.
- **Jhotwara RIICO Industrial Estate (`c0_11`, `c1_11`, `c1_12`, `c2_11`):** Industrial-service corridor along the southern Vishwakarma / Jhotwara industrial fringe and railway north yards — built with exposed kiln-brick (`brick_red`), precast RCC (`precast_rcc`), and stone-rubble multi-wall workshops, steel sliding gates, freight vehicles, and barbed/chainlink perimeter fencing.

### Central Railway North Yards & Shastri Nagar / RPA Spine (`c2_11`, `c2_12`, `c3_11`, `c3_12`, `c3_13`)
- **North Western Railway — Jaipur North Yards (`c2_11`, `c2_12`, `c3_11`, `c3_12`):** Rebuilt from scratch in the rework using bespoke `handmade_z18.rail.*` geometry plus core `power_infra.pole.railway.*` masts: 11 broad-gauge 1,676 mm ballasted track corridors (256× `track_ballast_10m.a`), 25 kV AC steel lattice OHE portal gantries and single-track cantilever masts, 11× 4-aspect colour-light signals, 32× parked NWR BCN/BOXN freight boxcars stacked cleanly on rail heads, raised RCC goods-shed loading dock bays, 6× steel siding buffer stops, 4× interlocking point-lever relay cabins, high-mast yard floodlights, staged freight trucks/forklifts, and precast RCC/barbed-wire yard perimeter fencing.
- **RPA Road (`c2_11`, `c2_12`, `c3_12`, `c4_11`, `c4_12`):** Rajasthan Police Academy Road — the primary east-west civic spine through Shastri Nagar connecting the Jhotwara RIICO curve and the railway yards past the Regional Science Centre toward Vidyadhar Nagar.
- **Railway Colony North, Subhash Nagar & Kanti Nagar Lanes (`c2_12`, `c3_12`, `c3_13`):** Tight organic residential mohalla lanes (4–6 m wide) tucked south of the railway yard fence — 1–3 storey lime-white, faded Jaipur pink, and sandstone-ashlar multi-wall houses with street-level doors/windows, projecting chajjas, rooftop-only Sintex tanks/ACs/solar heaters/stairhead mumties, and active street signage.
- **Indra Colony (`c3_13`) & Meera Marg (`c2_13`, `c3_13`, `c4_13`):** Established Bani Park / Shastri Nagar residential-commercial spine (2–3 storey cream and pastel plaster apartments and bungalows, mature neem/amaltas/gulmohar shade, neighborhood shops, clinics, and schools).

### Eastern Civic & Shastri Nagar / Bani Park Edge (`c4_11`, `c4_12`, `c4_13`)
- **Vidyadhar Nagar Road & Science Park Main Road (`c4_11`):** Broad arterial bordering the Regional Science Centre campus on the east, connecting north toward Imperial Hospital (`c4_10`).
- **Shastri Nagar Central & South (`c4_12`, `c4_13`), Vasudev Marg, Kali Das Marg, Madho Singh Road (`c4_13`):** Shaded Civil Lines / Bani Park–Shastri Nagar residential and institutional blocks with cream stucco, sandstone ashlar, Kota footpaths, heritage globe lamps, and active commercial frontages.

---

## 3. Border Stitching Plan (SPEC §8)

- **North (`j=11` top edge, `z = 400 m`):** Border with `z13` (Sikar Road Bazaar Belt) & `z14` (Nahargarh Fort & Jhotwara East) — Ambabari, RIICO Main Road, RPA Road, and Vidyadhar Nagar Road centerlines continue cleanly to `z = 400 m`; Dravyavati channel continuity preserved in `c0_11`.
- **East (`i=4` right edge, `x = -2000 m`):** Border with `z19` (Civil Lines & Sindhi Camp Approach) — Regional Science Centre (`-2030.2, 729.2`) sits 30 m inside our eastern edge; RPA Road, Vasudev Marg, Subhash Nagar, Meera Marg, and Madho Singh Road stitch directly to `x = -2000 m`.
- **South (`j=13` bottom edge, `z = 1600 m`):** Border with `z26` (Ajmer Road & Science Park) & `z27` (Ganga Jamuna & C-Scheme South) — Dravyavati Bird Park (`-3030.8, 1507.3`) sits 93 m north of `z = 1600 m`; Sikar Road, Jhotwara Road, Waterworks Road, and Meera Marg stitch cleanly to `z = 1600 m`.
- **West (`i=0` left edge, `x = -4000 m`):** World western edge — Ambabari Circle, Ambabari Road, and Jhotwara Road flyover approaches terminate cleanly at `x = -4000 m`.
