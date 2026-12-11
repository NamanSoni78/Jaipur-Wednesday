# Zone Z12 Research Notes — Man Sagar South & Shastri Nagar

## 1. Geographic Reality & Sub-Neighborhood Map

Zone **Z12** spans a 2,000 m × 1,600 m rectangle (`x: 800..2800 m`, `z: -2000..-400 m`, chunks `c12_5` through `c16_8`, **6,090 procedural building footprints**, **1,600 road polylines**). Topographically it forms a shallow bowl opening north onto **Man Sagar Lake (Jal Mahal)** and framed by two Aravalli ridges:

- **West (`c12_5`–`c12_8`, elev. 35.6–127.1 m):** Steep eastern foothills of Nahargarh / Garh Ganesh, covered in dry Aravalli scrub, neem, kikar, and scattered hillside homes stepping down into **Shankar Nagar** and **New Rambah Road**.
- **North Lakefront Belt (`c12_5`, `c13_5`, `c14_5`, `c15_5`, `c16_5`, elev. 28.1–50.7 m):** The south shore of **Man Sagar Lake** (water edge immediately north in `z08`). Features the landscaped morning-walker promenade along **Amer Road**, heritage **Jal Mahal lampposts** (`lights.post.heritage.jalmahal.a`), sandstone benches, reed beds (`vegetation.reed.river_reeds`, `sarkanda_dry`), storm outfall drains, informal fishing spots, chai/bhutta thelas, and views across the lake toward Jal Mahal.
- **Central Spine (`c14_5`–`c14_8`, elev. 28.1–45.3 m):** **Amer Road** (the historic north-south artery from Zorawar Singh Gate / Ramgarh Mod toward Jal Mahal and Amer) cuts straight through `c14_8` → `c14_7` → `c14_6` → `c14_5`. Flanked by **Govind Nagar East**, **Nagar Nigam Colony**, **Shankar Nagar**, **Santosh Sagar Colony**, and **Bibi Fatima Colony / Karbala** off **Karbala Rasta** and **Hazrat Ali Colony Road**. Holds 4 of Z12's 5 landmarks.
- **Inner Residential Belt (`c13_5`–`c13_8` & `c15_5`–`c15_8`, elev. 29.5–51.6 m):** Dense 2–4 floor Jaipur residential/mixed fabric (Shastri Nagar / Shankar Nagar / Kagdiwara / Hussain Colony / Ramgarh Mod character): plastered 2–4 storey homes with front stoops, chajjas, rooftop charpais, black Sintex tanks, clotheslines, stilt-parking apartments along **New Ramgarh Road** and **New Rambah Road**, corner shrines with mini shikhara domes, coaching institutes, neighborhood kirana/hardware shops with striped awnings, and occasional small workshops tucked inside narrow lanes.
- **East Foothills (`c16_5`–`c16_8`, elev. 29.3–86.2 m):** **Jamwa Ramgarh Road** / **Delhi Bypass** corridor climbing toward **Laxman Dungri**, **Baldeogarh**, and **Punjabi Colony**. Predominantly 1–2 storey plastered and brick homes in `c16_5`–`c16_7`, transitioning to 3–5 storey residential blocks in `c16_8`, anchored by **Bangali Baba Temple** (`c16_6`).

## 2. Real Road Network (from Chunk `rd.nm` Ground Truth)

| Real Road Name | Chunks | Character & Module Strategy |
|---|---|---|
| **Amer Road** (`Amer Road`, `Amer Road , JAIPUR`) | `c14_5`, `c14_6`, `c14_7`, `c14_8` | Primary heritage/tourist & commuter arterial (4-lane divided / 2-lane wide, `jaipur_pink_kerb` and `dusty_dry` variants, bus bays, zebra crossings near Ramgarh Mod & lakefront). |
| **New Ramgarh Road** / **Ramgarh Marg** | `c14_6`, `c14_7`, `c15_6`, `c16_5`, `c16_6` | Busy eastern arterial linking Amer Road / Ramgarh Mod to Delhi Bypass; stilt-parking commercial/coaching buildings, auto stands, LED cobra streetlamps. |
| **New Rambah Road** | `c12_7`, `c12_8`, `c13_6`, `c13_7`, `c14_6`, `c16_5` | Cross-neighborhood connector linking western foothills/Shankar Nagar to Amer Road and eastward; 2-lane worn/patched asphalt with neighborhood shops and neem shade. |
| **Jamwa Ramgarh Road** | `c16_5`, `c16_6`, `c16_7`, `c16_8` | Eastern perimeter highway / Delhi Bypass link along Punjabi Colony & Laxman Dungri; 2-lane to 4-lane dusty/sun-bleached blacktop with gravel shoulders and truck/tempo parking. |
| **Karbala Rasta** / **Karbala Road , Jaipur** | `c14_5`, `c14_6` | Narrower mohalla spine off Amer Road serving Bibi Fatima Colony & Karbala Masjid; walled/service 4–5 m asphalt, drain edges, pedestrian activity, tea stalls. |
| **Hazrat Ali Colony Road** | `c14_5` | Residential lane near Karbala and lake south edge; 1-lane / 4 m patched tarmac, compound walls, parked scooters and e-rickshaws. |

## 3. Real Landmarks in Z12 (5 Hero Compositions)

1. **Pratap Celebrity Wax Museum** — `c14_8` `(1683.4, -699.8)`
   - *Real-world context:* S-1/S-2, Amer Road, Govind Nagar East (near Brahmpuri Police Station). Tourist entertainment & wax sculpture museum in a multi-storey commercial-heritage frontage just off Amer Road.
   - *Composition:* Grand Jaipur-pink & Dholpur sandstone facade with haveli cusped entrance arch, cinema/museum display hoarding, festive archway lights, lobby interior with reception counter, velvet acoustic panels, display pedestals, and parked tourist auto/car outside.
2. **Agog Group of Institutions** — `c14_7` `(1622.4, -937.1)`
   - *Real-world context:* Plot 2/31, Nagar Nigam Colony, Amer Road (Shankar Nagar, near PNB Bank & Ramgarh Mod). Coaching & higher-education institute (B.Sc, BE, MBA, CBSE XII).
   - *Composition:* 3-storey Civil Lines cream & soft-jaipur institutional frontage with aluminum glass sliding doors, coaching hoardings & wall posters (`signage.hoarding.education.a`, `signage.poster.coaching.a`), ground-floor classroom/reception desks visible inside, parked Activa scooters & student bicycles outside.
3. **Astrological Museum, Jaipur** — `c14_7` `(1717.3, -1156.9)`
   - *Real-world context:* Museum along the Amer Road / Govind Nagar East cultural strip (also adjacent to the small water tank/body `wa` in `c14_7`).
   - *Composition:* Rajput-inspired ochre & chuna-white pavilion facade with jharokha bays, brass celestial/lantern accents, sandstone steps, interior exhibition hall with glass display cases, carved teak framing, and courtyard seating.
4. **Karbala Masjid** — `c14_6` `(1939.7, -1578.1)`
   - *Real-world context:* Bibi Fatima Colony, Karbala, off Amer Road & Karbala Rasta (near Masjid-e-Kufa). Active neighborhood mosque with arched prayer hall, courtyard ablution tank, and minarets.
   - *Composition:* Makrana-white & chuna heritage mosque ensemble — `heritage.mosque.pishtaq.portal.a`, `heritage.mosque.triple.a` / `pointed.a` arches, `heritage.mosque.dome.onion.a` + `small.a`, `heritage.mosque.minaret.full.a` flanking pair, `heritage.mosque.hauz.tank.a` ablution courtyard, `heritage.mosque.mihrab.niche.a` interior, arched jali screens, and shoe-rack/tea-stall street context along Karbala Rasta.
5. **Bangali Baba Temple** — `c16_6` `(2694.3, -1576.1)`
   - *Real-world context:* Bangali Baba Ashram / Temple in Punjabi Colony near Purani Chungi / Delhi Bypass (close to Ganesh Mandir & Shree Panchmukhi Hanuman Mandir on Laxman Dungri foothills).
   - *Composition:* Raised sandstone jagati plinth (`heritage.temple.jagati.plinth.a` + `steps.a`), 4-pillar mandapa (`heritage.temple.mandapa.pillars4.a`), ribbed shikhara dome (`heritage.temple.dome.ribbed.a`) crowned with `amalaka.kalash.a` & brass trishul finial, `dhwaja.stambha.a`, hanging brass bell frame, deep stambh, peepal tree with chuna brick ring, marigold garlands, and interior garbhagriha doorway.

## 4. Theme Bible Application (New-Residential Mix + Lakeside Promenade)

Following `fleet/reports/part1-w22-THEME.md`:
- **75% Warm Mineral Base:** Mix of Civil Lines cream (`chuna_white`, `warm_ivory`, `stained_cream`), faded Jaipur pink (`faded_jaipur`, `dusty_rose`, `jaipur_pink` along Amer Road), pale ochre (`pale_ochre`, `sun_ochre`), and raw/painted RCC (`raw_concrete`, `ochre_painted`) on newer stilt-parking flats.
- **15% Weathered Structural Neutrals:** Aged teak doors/shutters, Kota stone plinths/footpaths, galvanized tin overhangs, sun-worn/patched asphalt (`dusty_dry`, `sun_bleached`, `jaipur_pink_kerb`).
- **≤ 10% Jewel Accents:** Indigo/teal painted shutters, marigold garlands & temple flags, striped bazaar awnings, coaching posters, blue/green shop signage.
- **Height-of-Dust & Aging:** Ground-floor plinths lean weathered/peeling (`pink_peeling`, `mixed_patch`, `brick_red`), upper stories cleaner/sun-faded (`lime_white`, `pink_weathered`, `precast_rcc`), rooftops crowned with mumties, Sintex tanks, solar arrays, clotheslines, and charpais.
- **Night Read:** Warm 2200K/3000K heritage Jal Mahal & cobra LED-3K lamps along promenades and lanes, paired with 6000K cool shop tubelights along Amer Road, New Ramgarh Road, and Ramgarh Mod commercial fronts.

## 5. Border Stitching Plan (6 Neighbor Zones)

- **North (`z08` Jal Mahal & Man Sagar Lake; `z07` Khazana Valley):** `c12_5`..`c16_5` north edge (`z = -2000`). Amer Road (`c14_5`) and Jamwa Ramgarh Road (`c16_5`) terminate road modules within 2 m of `z = -2000`.
- **West (`z11` Kishan Bagh & Brahmapuri West):** `c12_5`..`c12_8` west edge (`x = 800`). New Rambah Road (`c12_7`, `c12_8`) stitched to `x = 800`.
- **South (`z15` Gaitor Chhatris & North Bank; `z16` Bani Park & Subhash Chowk):** `c12_8`..`c16_8` south edge (`z = -400`). Amer Road (`c14_8`), New Rambah Road (`c12_8`), and Jamwa Ramgarh Road (`c16_8`) stitched within 2 m of `z = -400`.
- **East (`z05` Eastern Hills & Agra Road Wilds):** `c16_5`..`c16_8` east edge (`x = 2800`). Jamwa Ramgarh Road & Punjabi Colony lanes stitched within 2 m of `x = 2800`.
