# Zone Z18 Research Notes — Science Park & Railway North Yards

**Zone ID:** `z18`
**Grid Rect:** `[0, 11, 4, 13]` (15 chunks × 400 m: `c0_11`–`c4_13`, X: `-4000..-2000 m`, Z: `400..1600 m`)
**Procedural Building Base:** 3,732 footprints across 15 chunks
**Theme Bible District Mix:** Civic & Institutional (District 3 — Civil Lines / Shastri Nagar cream stucco, mint-sage, Kota limestone, Aravalli buff stone) + Industrial & Railway Perimeter (District 4 — raw RCC concrete, weathered red/cement brick, corrugated GI sheds, oxidized rust iron stages 1–4, chainlink/barbed perimeter fencing) + Dravyavati Wetland Parkland (dusty neem olive, river reeds, sarkanda grass, laterite earth paths).

---

## 1. Real Landmarks Inside Z18

1. **Regional Science Centre and Science Park (`c4_11`, world `(-2030.2, 729.2)`, `26.9413°N, 75.7976°E`)**
   - Located on Balaji Marg / RPA Road behind T.B. Hospital in Shastri Nagar (bordering Vidyadhar Nagar Road on the east).
   - **Architectural Character:** Formal modern civic campus set in manicured lawns and shade trees (amaltas, ashoka, neem). The centerpiece is the Vigyan Bhawan / Taramandal planetarium dome rising above clean cream/chuna-white institutional wings with glazed curtain-wall galleries, portico colonnades, outdoor science exhibits, a ticket/security kiosk at the main gate, and an iconic courtyard plaza with a fountain and paved walkways.
   - **Craft Plan:** Compose the hero complex around large footprint `b38` (`73.3×70.1 m` at `-2079.8, 700.1`) and the landmark anchor `(-2030.2, 729.2)` with a smooth white/ivory planetarium dome stacked cleanly atop an institutional plinth, flanked by glazed gallery wings, formal chuna/sandstone compound walls, sliding civic gates, flagpole plaza, garden benches, ashoka/amaltas lawn trees, and interior exhibition counters/seating visible through glass storefronts.

2. **Dravyavati Bird Park (`c2_13`, world `(-3030.8, 1507.3)`, `26.9380°N, 75.7854°E`)**
   - Built on the historic **Amanishah Waterworks** (Amanishah Head Works / Amanishah Nallah) site along Waterworks Road, between Bani Park / Pani Pech and Jhotwara Road as part of the 47.5 km Dravyavati River Rejuvenation Project (executed by Tata Projects).
   - **Landscape & Architectural Character:** Combines landscaped urban wetland gardens, mature shade trees (arjuna, peepal, neem, jamun, date palm), dense river reeds and *sarkanda* clumps along the Dravyavati channel (`wa` polygons in `c0_11`, `c0_13`, `c1_12`, `c1_13`), Kota-stone & paver walking trails, cast-iron Victorian/JMC garden benches, heritage stone waterworks ruins, and the popular **Pumphouse Cafe & Heritage Waterworks Museum** (repurposed brick-and-stone steam pumphouse with café seating and open-air amphitheater edge).
   - **Craft Plan:** Anchor `c2_13` SW and `c1_13` SE around the river channel with dense wetland planting (`vegetation.reed.river_reeds`, `sarkanda_green`, `sarkanda_dry`, `bamboo`), Kota/red-oxide walking paths, heritage brick/sandstone pumphouse museum composition with interior cafe furniture, lotus water fountain, cast-iron park benches, and shaded birdwatching clearings.

3. **Elwood International School, Jaipur (`c2_13`, world `(-2914.6, 1353.9)`, `26.9389°N, 75.7870°E`)**
   - Civic educational campus tucked between Waterworks Road, Meera Marg, and the Dravyavati Bird Park edge in `c2_13`.
   - **Architectural Character:** 2–3 storey cream-and-terracotta stucco school block with compound wall, main iron sliding gate, school flagpole, assembly courtyard, parked school van (`vehicles.van.school.a`), neem/ashoka perimeter trees, and coaching/education signage nearby.

---

## 2. Real Roads & Neighborhood Corridors (from Chunk `rd` Data & Jaipur Geography)

### Western Industrial, Flyover & Ambabari Belt (`c0_11`, `c0_12`, `c0_13`, `c1_11`, `c1_12`, `c1_13`)
- **Ambabari Circle (`c0_12`) & Ambabadi Road (`c0_13`, 13 segs):** Busy northern Jaipur commercial roundabout and arterial linking Sikar Road to Jhotwara and Vidyadhar Nagar; flanked by 2–3 storey plaster-cream commercial/residential blocks, coaching hoardings, auto stands, and JCTSL bus stops.
- **Sikar Road (NH-52) (`c0_13`, `c1_13`) & Jaipur Metro Orange Line (u/c) (`c0_13`–`c4_13`):** Major 4-lane divided arterial carrying the elevated Jaipur Metro Phase 2 Orange Line (Pani Pech O26 -> Ambabari O27 corridor). Marked with `signage.reg.metro.info.a` (`orange_line`), metro work barricades, and divided median segments.
- **Jhotwara Road & Jhotwara Road Flyover (`c0_13`, `c1_13`, `c2_13`):** Heavy commuter artery crossing the Dravyavati channel and railway alignment; bridge kerb railings and expansion joints mark the flyover approach, with Nirwan Marg and Mandir Marg feeding residential colonies south of the flyover.
- **RIICO Curve (`c1_11`, `c1_12`, `c2_11`) & YOHI Road (`c1_12`, `c2_12`, `c2_13`):** Industrial-service corridor along the southern Vishwakarma / Jhotwara industrial fringe and railway north yards — dominated by 1-storey corrugated GI tin sheds (`tin_shed`), exposed kiln-brick warehouses (`industrial_brick`), weighbridge cabins, parked Tata Ace / container trucks, and rusted chainlink fencing.

### Central Railway North Yards & Shastri Nagar / RPA Spine (`c2_11`, `c2_12`, `c3_11`, `c3_12`, `c3_13`)
- **North Western Railway — Jaipur North Yards (`c2_11`, `c3_11`, `c3_12`, northern `c4_12`):** Huge industrial rail-yard belt of ballast siding decks, yard floodlight masts (`lights.post.flood.*`), galvanized/rusted crew & signal cabins (`street.misc.cabin.c`, `cabin.e`), industrial sliding gates (`walls_gates.gate.sliding_rail.industrial_480`), and barbed-top chainlink / precast RCC boundary walls separating the rail yards from adjacent residential mohallas. (Orchestrator correction V0.19.0: warehouse/loco sheds and OHE portals listed in the research draft were never placed — see rework order for the rail-side composition this zone still needs.)
- **RPA Road (`c2_11`, `c2_12`, `c3_12`, `c4_11`, `c4_12` — 17 segs):** Rajasthan Police Academy Road — the primary east-west civic spine through Shastri Nagar connecting RIICO Curve and the railway yards past the Regional Science Centre toward Vidyadhar Nagar. Mix of institutional compounds, police/civic barriers, local dairy/medical/chai shops, and dusty neem avenues.
- **Colony B, Gali X/Y/Z, LI Gali, gali xyz (`c1_12`, `c2_12`, `c3_12`, `c3_13`):** Tight organic residential mohalla lanes (4–6 m wide) tucked south of the railway yard fence — 1–3 storey lime-white, faded Jaipur pink, and ochre plastered houses with rooftop water tanks, mumties, parked scooters, and street pyaus.
- **Indra Colony (`c3_13`, 6 segs) & Meera Marg (`c2_13`, `c3_13`, `c4_13` — 35 segs):** Established Bani Park / Shastri Nagar residential-commercial spine (2–4 storey cream and pastel plaster apartments and bungalows, mature neem/amaltas/gulmohar shade, neighborhood shops, clinics, and schools).

### Eastern Civic & Subhash Nagar / Bani Park Edge (`c4_11`, `c4_12`, `c4_13`)
- **Vidyadhar Nagar Road (`c4_11`):** Broad arterial bordering the Regional Science Centre campus on the east, connecting north toward Imperial Hospital (`c4_10`).
- **Subhash Nagar (`c4_12`, `c4_13` — 12 segs), Vasudev Marg (`c4_12`, `c4_13`), Kali Das Marg, Ghiya Marg, Madho Singh Road (`c4_13`):** Shaded Civil Lines / Bani Park–Subhash Nagar bungalow and institutional blocks with cream stucco, mint-sage walls, Kota footpaths, heritage globe lamps, and two 4-storey institutional/commercial complexes (`b98`, `b0` in `c4_13`).

---

## 3. Border Stitching Plan (SPEC §8)

- **North (`j=11` top edge, `z = 400 m`):** Border with `z13` (Sikar Road Bazaar Belt) & `z14` (Nahargarh Fort & Jhotwara East) — continue Ambabari, RIICO Curve, RPA Road, and Vidyadhar Nagar Road centerlines to within 2 m of `z = 400 m`; preserve Dravyavati water channel continuity in `c0_11`.
- **East (`i=4` right edge, `x = -2000 m`):** Border with `z19` (Civil Lines & Sindhi Camp Approach) — Regional Science Centre (`-2030.2, 729.2`) sits 30 m inside our eastern edge; stitch RPA Road, Vasudev Marg, Subhash Nagar, Meera Marg, and Madho Singh Road to `x = -2000 m`.
- **South (`j=13` bottom edge, `z = 1600 m`):** Border with `z26` (Ajmer Road & Science Park) & `z27` (Ganga Jamuna & C-Scheme South) — Dravyavati Bird Park (`-3030.8, 1507.3`) sits 93 m north of `z = 1600 m`; stitch Sikar Road, Jhotwara Road, Waterworks Road, Meera Marg, and Jaipur Metro Orange Line (u/c) cleanly to `z = 1600 m`.
- **West (`i=0` left edge, `x = -4000 m`):** World western edge — cleanly terminate Ambabari Circle, Ambabadi Road, and Jhotwara Road flyover approaches at `x = -4000 m`.
