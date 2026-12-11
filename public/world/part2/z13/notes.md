# Zone Z13 — Sikar Road Bazaar Belt: Field Research & Architectural Notes

## 1. Geographic & Urban Identity
Zone **Z13** (`rect: [0, 8, 4, 10]`, world bounds `x ∈ [-4000, -2000]`, `z ∈ [-800, 400]`, 15 chunks of 400 m × 400 m) covers the living transition belt where Jaipur's northwest industrial fringe (Sikar Road / Vishwakarma / Transport Nagar, `z09`) matures into the dense commercial-residential bazaar corridors of **Vidyadhar Nagar**, **Naya Khera**, **Hari Nagar**, **Nahari Ka Naka / Bhatta Basti**, and **Shastri Nagar** around **Kanwatia Circle**.

Terrain rises steadily from the west-central basin (~53.5 m in `c1_9`) up to ~90.4 m on the northeastern Shastri Nagar / Bhatta Basti slopes (`c4_8`, `c4_9`) climbing toward the Nahargarh ridge (`z14`).

## 2. Real Road Network (from OSM/Overture `rd` ground truth)
Three named arteries anchor the zone's street character, supplemented by 1,231 local mohalla lanes, service roads, and sector streets:
1. **RPA Road** (Rajasthan Police Academy Road — 37 named segments across `c0_8`, `c0_9`, `c0_10`, `c1_10`, `c2_10`): The western arterial running through **Naya Khera**, **Rajiv Colony**, and toward **Panipech / Nehru Nagar**. Street character: auto-parts & car-decor rows, battery/tyre garages, tin-shed timber & hardware marts, STD/photocopy booths, and 2–3 storey mixed plaster buildings with rolling shutters on the ground floor and grilled balconies above.
2. **Vidyadhar Nagar Road** (40 named segments across `c1_8`, `c2_8`, `c2_9`, `c3_9`, `c3_10`, `c4_8`, `c4_10`): The diagonal northwest–southeast commercial spine linking **Vidyadhar Nagar Sectors 1–4** and **Hari Nagar** into **Shastri Nagar** and **Kanwatia Circle**. Street character: continuous north-Indian bazaar arcade rhythm — hardware & electrical shops, kirana/departmental stores, sweet shops (Jalaram/Mumbai-style pyramid mithai cases), coaching center flex boards, medical clinics, bus shelters with JCTSL route boards, and parked scooters/autos.
3. **Kanwatia Circle** (6 named roundabout segments in `c4_10`): Major Shastri Nagar chowk surrounded by **Kanwatia Hospital**, **Imperial Hospital and Research Center**, **Ram Nagar Shopping Centre**, medical/pharmacy rows (Apollo Pharmacy & local chemists), Tiwari Bhawan, auto stands, and fruit/juice/chaat rehri carts spilling onto the verges.

## 3. Real Landmarks Inside Z13
1. **Sarua Haveli** (`c0_10`, world `x = -3632.6, z = 203.9`, `lat 26.95096, lon 75.78449`, tag `monument`):
   - A traditional Rajasthani courtyard haveli pocket set amidst the RPA Road / Naya Khera bazaar fringe.
   - Composition: carved pol gateway (`heritage.haveli.doorway.pol.a`), pink/sandstone haveli facade panels, jharokha projections, courtyard arcade with stone paving, upper-floor chhatri/balcony trim, and a full courtyard interior (baithak seating, brass lamps, charpai, neem/peepal shade tree, carved doors) contrasting sharply with the surrounding tin-shed workshops and hardware rows.
2. **Imperial Hospital and Research Center** (Nav Imperial Hospital, 56A/56B near Kanwatia Circle, Shastri Nagar — `c4_10`, world `x = -2200.9, z = 387.9`, `lat 26.94472, lon 75.79726`, tag `civic`):
   - Multi-storey neighborhood multi-specialty & surgical hospital right off Kanwatia Circle.
   - Composition: civil-cream / chuna-white institutional plaster facade with aluminum/glass entry doors (`glass.door.shop.front.a`, `doors.special.fire.hospital_bumper`), illuminated medical signboxes (`lights.shop.signbox.medical.a`, `signage.shop.blade.medical.a`), waiting-area & pharmacy interior (counters, seating benches, ceiling fans, cool 6000K tubelights), parked 108 ambulance (`vehicles.ambulance.108.a`), and adjacent chemist/pathology shops feeding into the circle.

## 4. Sub-District Architectural Breakdown (15 Chunks, 6,119 Procedural Buildings)
- **West RPA Road Belt (`c0_8`: 295, `c0_9`: 353, `c0_10`: 363 — Hero #1 Sarua Haveli):** Transition from industrial west (`z09`) into Naya Khera / Rajiv Colony bazaar. Mix of corrugated GI/tin sheds, exposed/painted red brick workshops, timber & hardware yards, auto-parts rows, and Sarua Haveli's heritage stone-and-pink-plaster enclave in `c0_10`.
- **Vidyadhar Nagar West & Naya Khera (`c1_8`: 146, `c1_9`: 142, `c1_10`: 265):** Planned sector plots along northern Vidyadhar Nagar Road (`c1_8`, shaded by neem & gulmohar avenues), quiet 2–3 storey ochre/pastel residential-over-shop lanes (`c1_9`), and southern RPA Road commercial-workshop fringe (`c1_10`).
- **Central Spine & Green Buffer (`c2_8`: 88, `c2_9`: 449, `c2_10`: 118):** Low-density green corridor & tree belt in `c2_8` (215 trees), dense 2–3 storey Vidyadhar Nagar Road bazaar arcades in `c2_9`, and large-footprint timber/stone/auto commercial yards in `c2_10`.
- **Nahari Ka Naka / Bhatta Basti Edge & Mid-Bazaar (`c3_8`: 1,075, `c3_9`: 526, `c3_10`: 245):** High-density compact mohalla fabric on the northern slope (`c3_8`), prime Vidyadhar Nagar Road shutter-and-residence bazaar rhythm (`c3_9`), and larger commercial/auto-decor plots approaching Shastri Nagar (`c3_10`).
- **Shastri Nagar, Bhatta Basti Foothills & Kanwatia Circle (`c4_8`: 1,191, `c4_9`: 482, `c4_10`: 381 — Hero #2 Imperial Hospital & Kanwatia Circle):** Steepest dense foothill mohalla (`c4_8`, up to 90.4 m), Ram Nagar / Sector 1 Shastri Nagar residential-market blocks (`c4_9`), and the flagship Kanwatia Circle chowk + Imperial Hospital complex (`c4_10`).

## 5. Theme Bible & Craft Rules Applied (`part1-w22-THEME.md`)
- **75 / 15 / 10 Balance:** Grounded in Jaipur's warm mineral base (faded Jaipur pink, geru terracotta, ochre plaster, chuna white, civil cream stucco, sun-worn asphalt) + weathered structural neutrals (galvanized/rusted GI tin, Kota stone, raw RCC, aged teak) + ≤10% jewel accents (marigold, indigo, bazaar teal, emerald, vermilion on shutters, awnings, striped canopies, signage, and rehris).
- **Bazaar Arcade Rhythm:** Ground-floor shutters/collapsibles, awnings (canvas, striped, rusted tin), eye-level signage clutter (hand-painted boards, blade signs, coaching flex, medical/chai signboxes), and distinct upper-floor residential facades (mezzanine grills, jharokha/balcony cantilevers, Sintex rooftop tanks, AC units). No twin adjacent buildings.
- **Night Read:** Warm 2200K sodium/LED3K streetlamps paired with 6000K cool fluorescent tubelights inside open shops, pharmacies, and sweet displays.

## 6. Border Stitching Plan (SPEC §8)
- **North (`z = -800`, `c0_8..c4_8`) → `z09` (Sikar Road Industrial West) & `z10`:** RPA Road (`c0_8`) and Vidyadhar Nagar Road (`c1_8`, `c2_8`) continue on exact OSM centerlines to within 2 m of `z = -800`.
- **East (`x = -2000`, `c4_8..c4_10`) → `z10` & `z14` (Nahargarh Fort & Jhotwara East):** Vidyadhar Nagar Road & Shastri Nagar streets terminate within 2 m of `x = -2000`.
- **South (`z = 400`, `c0_10..c4_10`) → `z18` (Science Park & Railway North Yards):** RPA Road (`c0_10`, `c1_10`, `c2_10`) and Kanwatia Circle southern approach (`c4_10`) terminate within 2 m of `z = 400`.
