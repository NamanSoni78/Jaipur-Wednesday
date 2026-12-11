# Z24 Research & Architectural Grounding Notes — Malviya Nagar North & Gopalpura

## 1. Geographic Reality & Real-Data Canvas

Zone `z24` spans a 3 × 4 grid of 400 m chunks (`c14_15` through `c16_18`, world bounds `X ∈ [1600, 2800]`, `Z ∈ [2000, 3600]`, 1.2 km × 1.6 km) replacing **6,722** procedural building footprints, **766** road polylines, **222** trees, and **698** street-light spots.

Because Jaipur-Wednesday's 8 km × 8 km world map is centered at `(26.9408°N, 75.8193°E)` rotated `20.9°`, the real Overture/OSM geometry inside `z24` forms a dramatic urban gradient running north-to-south from the southern walled-city perimeter into post-independence and post-1990s middle-class residential-commercial Jaipur:

- **North Row (`c14_15`, `c15_15`, `c16_15` — 2,425 buildings):** The dense southern edge of the Walled City and its immediate outer bazaars: **Mirza Ismail (MI) Road**, **Sanjay Bazaar** (Jaipur's famous budget apparel and Sunday market outside Sanganeri/Ghat Gate), **Dhada Market**, **MSB Ka Rasta**, **KGB Ka Rasta**, **Basatiyon Ka Rasta**, **Thakur Pachewar Ka Rasta**, **Ghat Darwaja Bazaar Road**, **Rasta Balaji Ki Kothi**, and the western mouth of **Agra Road**.
- **Mid-North Row (`c14_16`, `c15_16`, `c16_16` — 1,504 buildings):** The threshold outside Sanganeri Gate and Ghat Gate. **Moti Doongri Road** drops south along the west flank past **Shri Kali Mata Mandir**; **Agra Road** cuts east across `c16_16` lined with auto workshops, car showrooms, coaching strips, and commercial ground-floor builder flats; `c15_16` opens up into institutional/commercial forecourts and drain-side linear park attempts.
- **Mid-South & South Rows (`c14_17`–`c16_18` — 2,793 buildings):** Post-1990s middle-class Jaipur fabric across **Moti Doongri Road** (west spine), Adarsh Nagar / Janata Colony / Raja Park lanes (center and east), **Bhag Singh Rd**, and **Mandir Marg** (south-east, meeting **Kohinoor Park** at `X=2800.7, Z=3478.4` and **Anandpuri Park** just south of `c14_18` at `X=1917.8, Z=3721.3`).

## 2. Researched Real Landmarks

1. **Shri Kali Mata Mandir (Outside Sanganeri Gate) — `c14_16` at `(1621.1, 2471.6)`**
   - Real-world reference: Historic Kali shrine just outside Sanganeri Gate along the MI Road / Moti Doongri Road approach (4.6★ local temple, open daily, vibrant Navratri and evening aarti presence).
   - Architectural composition: Raised Makrana-white and Jaipur-pink sanctum podium with ribbed temple dome (`heritage.temple.dome.ribbed.a`) crowned by amalaka/kalash finial (`heritage.temple.amalaka.kalash.a`), towering `heritage.temple.dhwaja.stambha.a` flagstaff, bronze bell frame (`heritage.temple.bell.frame.a`) at the entry, deep stambh oil-lamp pillar (`heritage.temple.deep.stambh.a`), carved sandstone arches, devotional posters, marigold/garland flower stalls (`market.display.*`), and an interior visible through the doorway (altar, brass lamps, offering counter).

2. **Behlol Khan Masjid (Ghat Darwaja Bazaar Road) — `c15_15` at `(2286.2, 2023.7)`**
   - Real-world reference: Prominent community mosque on Ghat Darwaja Bazaar Road (Pin 302003), known for its spacious high-roofed prayer hall, classical pointed arches, prominent onion dome, minarets, and well-maintained wuzu/ablution court in the middle of the bustling Ghat Gate bazaar.
   - Architectural composition: `heritage.mosque.arch.triple.a` main iwan facade, `heritage.mosque.dome.onion.a` + flanking `heritage.mosque.dome.small.a` with `heritage.mosque.finial.crescent.a`, twin corner minarets (`heritage.mosque.minaret.base.a` + balcony/crown), arched jali screens (`heritage.mosque.jali.arched.a`), courtyard `heritage.mosque.hauz.tank.a` ablution pool, and visible interior `heritage.mosque.mihrab.niche.a` and prayer-mat floor.

## 3. Real Road Character Guide (All 13 Named Roads in Z24)

| Road Name | Chunks | Real Street Character |
|---|---|---|
| **Mirza Ismail Road (MI Road)** | `c14_15`, `c14_16`, `c15_15` | Iconic wide commercial boulevard; pink-and-cream colonnaded shopfronts, showrooms, opticians, bakeries, heritage cobra/globe streetlamps, bustling two-wheeler parking. |
| **Moti Doongri Road** | `c14_16`, `c14_17`, `c14_18` | Major north-south artery linking Sanganeri Gate to Adarsh Nagar/Tilak Nagar/Tonk Rd corridor; readymade garment shops, boutiques, diagnostic labs, post-1990 builder flats with commercial ground floors, coaching centers. |
| **Agra Road** | `c15_15`, `c16_15`, `c16_16` | Heavy eastbound arterial out of Ghat Gate; auto dealers, car showrooms, spare-parts workshops, gyms, coaching flex hoardings, raw RCC & weathered brick frontages. |
| **Ghat Darwaja Bazaar Road** | `c15_15` | Dense bazaar street anchored by Behlol Khan Masjid; tight shop shutters, striped awnings, fruit/chai thelas, hanging bazaar lights, scooter clusters. |
| **Sanjay Bazaar** | `c14_15`, `c15_15` | Famous budget clothing & Sunday market ("Jaipur ka Sarojini"); packed ground-floor stalls, fabric canopies, corrugated overhangs, colorful signage, narrow pedestrian spill. |
| **Dhada Market** | `c14_15` | Historic inner-edge market lane; weathered Jaipur pink & lime-white 2–3 storey shop-houses, iron shutters, loading handcarts. |
| **MSB Ka Rasta & KGB Ka Rasta** | `c14_15`, `c15_15` | Traditional walled-city-edge *rastas*; alternating Jaipur pink, geru terracotta, and peeling lime plaster, indigo/teak doors, overhead ABC power bundles. |
| **Basatiyon Ka Rasta & Thakur Pachewar Ka Rasta** | `c14_15` | Narrow residential-cum-craft mohalla lanes; bare brick accents, carved thresholds, parked vintage Chetaks, morning milk/chai stalls. |
| **Rasta Balaji Ki Kothi** | `c15_15`, `c16_15` | Dense eastern mohalla lane off Agra Road; tight plots, mixed brick/plaster repairs, rooftop kite charkhis, tangled kite snags on power lines. |
| **Bhag Singh Rd** | `c16_18` | Lively Adarsh Nagar / Raja Park commercial-residential spine (Ajit Singh Bhag Singh departmental stores, Divine Boutique Hotel, general stores, bakeries); G+2/G+3 builder flats with ground-floor retail, parked hatchbacks & scooters. |
| **Mandir Marg** | `c16_18` | Leafy residential-temple avenue approaching Kohinoor Park; plotted homes with car porches, boundary walls with bottle-glass/masonry coping, neem and amaltas shade, neighborhood shrines. |

## 4. Craft Brief Integration (Malviya Nagar North & Gopalpura Post-1990s Middle-Class Fabric)

Across the southern and mid-zone fabric (`c14_16`–`c16_18`), we execute the orchestrator's **"BORING-BEAUTIFUL"** post-1990s middle-class Jaipur craft brief:
- **20-Paint-Scheme Builder Flats:** Same 2–4 storey RCC/brick structural rhythm varied across the Theme Bible's modern/civil palette — `chuna_white`, `warm_ivory`, `pale_ochre`, `mint_lime`, `soft_jaipur`, `faded_jaipur`, `dusty_rose`, `sun_ochre`, `stained_cream`, `raw_concrete`, `ochre_painted`, `jaipur_painted`, `whitewash_worn`, `marigold_wash`, `indigo_wash`, `dholpur_pink`, `jodhpur_buff`, `peeling_teal`, `peeling_cream`, `grey_patch`. Never two identical adjacent facades.
- **Commercial Ground Floors on Arteries:** Collapsible shopfront grilles, half-open rolling shutters, xerox & ATM kiosks, boutique/bakery/medical blade signs, warm 3000K + cool 6000K interior tubelights for GTA-6 night contrast.
- **Coaching-Hub Streets:** Physics/chemistry/IIT-JEE coaching strips along Moti Doongri Rd, Agra Rd, and `c15_18` cross-lanes — `signage.hoarding.education.a/b`, `signage.shop.flex.coaching.a`, `signage.poster.coaching.a/b`, visible `furniture.table.study_coaching_worn` inside ground-floor classrooms, and dense **scooter piles** (`vehicles.scooter.activa.*`, `vehicles.scooter.electric.a`, `vehicles.scooter.chetak.*`).
- **Gopalpura Bypass / Agra Rd Car Showrooms & Gyms:** Glass-fronted ground-floor showroom bays with lined-up `vehicles.car.hatch.modern.a`, `vehicles.car.ev.suv.a`, `vehicles.car.hatch.tall.a`, and adjacent fitness gyms (`glass.mirror.gym.run.a`).
- **Plotted Homes with Car Porches:** Independent G+1/G+2 plots in `c14_18`, `c15_17`, `c16_17`, `c16_18` featuring compound gates, parked hatchbacks/scooters, `rooftop.structure.shed.asbestos_porch`, tulsi planters, and bougainvillea arches.
- **Lived-In Jaipur Micro-Life:** Street water-cooler stands (`decor.cooling.desert_cooler_*`, `street.utility.handpump.a`, `street.utility.water_*`), overhead **kite snags** (`micro_details.sky.kite_snag.*`) and rooftop `rooftop.life.kite.charkhi_stand`, drain-side linear park attempts (cast-iron garden benches, neem/amaltas saplings in bamboo tree-guards, cement hex planters, drain-edge moss), and JVVNL transformers/poles.

## 5. Theme Bible Compliance & Border Stitching Plan

- **75 / 15 / 10 Rule:** 75% warm mineral base (dusty cream, lime, faded pink, sandstone, sun-worn asphalt), 15% weathered structural neutrals (RCC, Kota stone, aged teak, oxidized iron), ≤ 10% jewel accents (marigold coaching boards, indigo shutters, teal doors, vermilion shrine accents).
- **Dust & Aging Ladder:** North walled-city edge (`c14_15`–`c16_15`) leans Stage 1–2 weathered/peeling pink & lakhori/red brick; mid/south post-1990s fabric (`c14_17`–`c16_18`) leans Stage 0–1 civil cream, mint sage, ochre, and raw RCC with dusty plinths.
- **Border Stitching (SPEC §8):**
  - **North (`Z=2000`):** Connects `c14_15`–`c16_15` roads (MSB Ka Rasta, KGB Ka Rasta, Ghat Darwaja Bazaar Rd, Agra Rd) to `z21`/`z22`/`z23` within 2 m of `Z=2000`.
  - **West (`X=1600`):** Connects MI Road (`c14_15`/`c14_16`) and Moti Doongri Road side-lanes (`c14_17`/`c14_18`) to `z22`/`z23`/`z30` within 2 m of `X=1600`.
  - **East (`X=2800`):** Connects Agra Road (`c16_15`/`c16_16`) and Mandir Marg / Kohinoor Park perimeter (`c16_18`) to `z25` within 2 m of `X=2800`.
  - **South (`Z=3600`):** Connects Moti Doongri Road (`c14_18`), Adarsh Nagar spines (`c15_18`), and Bhag Singh Rd (`c16_18`) to `z30` within 2 m of `Z=3600`.
