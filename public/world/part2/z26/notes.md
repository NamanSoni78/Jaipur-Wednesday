# Zone Z26 Research Notes — Ajmer Road & Science Park (Bani Park West, Sindhi Colony & Jhotwara/Sawai Jai Singh Corridor)

> Grounding research for `public/world/part2/z26/dossier.md` and per-chunk architectural decisions.
> Zone bounds: `rect = [0, 14, 4, 16]` -> world `x ∈ [-4000, -2000]`, `z ∈ [1600, 2800]` (15 chunks, 2,919 procedural buildings).

## 1. Real-World Geography & Street Character (from OSM/Overture chunk data + Jaipur field research)

Zone Z26 spans the northwestern commercial-to-residential transition of Jaipur (PIN 302016), bridging the industrial/flyover fringe along the Dravyavati Nalla (`c0_14..c1_16`) into the leafy bungalow-and-boutique-hotel grid of **Bani Park** and **Sindhi Colony** (`c2_14..c4_16`), anchored by the **Sawai Jai Singh Highway** arterial corridor and **Ram Mandir Road**.

### Real Named Roads in Z26 Chunk Data
1. **Sawai Jai Singh Highway** (`c2_15`, `c3_15`, `c4_15`, `c4_16` — 13 segments): Wide commercial arterial connecting Collectorate Circle / Khasa Kothi toward Bani Park and the Ajmer Road / Station Road approaches. Mix of 2010s glass-facade commercial towers and malls (Crystal Mall, Soni Paris Point, Upasana Residency, Athena, KP Automotives), mid-century heritage-converted boutique hotels (Hotel Meghniwas, Devraj Niwas, Umaid Bhawan behind Collectorate), and older roadside dhabas, auto workshops, and marble showrooms.
2. **Jhotwara Road Flyover, Sikar Road, Ambabadi Road, Nirwan Marg & Jaipur Metro Orange Line (u/c)** (`c0_14`): Northwest infrastructure knot crossing the Dravyavati Nalla. Features elevated RCC viaduct piers / flyover retaining walls, under-construction Jaipur Metro Orange Line pier rhythm along the median, heavy-vehicle workshops, car-repair bays with rolling shutters, timber/marble yards, and highway dhabas.
3. **Waterworks Road** (`c2_14`, `c2_15`): Runs south from **Dravyavati Bird Park** (`c2_13` in z18) past utility compounds, PHED waterworks structures, and semi-industrial yards into the Bani Park edge.
4. **Bhaskar Marg & Indra Colony** (`c2_15`, `c3_14`, `c3_15`, `c4_14` — 18 segments): Heart of **Sindhi Colony, Bani Park**. Anchors **Kanvar Kanan Park** (`c3_14`) and heritage haveli hotels (Khandela Haveli on D-219A Bhaskar Marg, Haveli Cafe, Lal's Departmental Store). Cream/mint-sage Civil Lines stucco bungalows mixed with pink-sandstone heritage gates and bougainvillea-draped compound walls.
5. **Ram Mandir Road / Ram Mandir Rd** (`c2_15`, `c3_15`, `c3_16` — 17 segments): Busy local bazaar & neighborhood spine linking Sawai Jai Singh Highway south toward the Bani Park / Gayatri Nagar west residential lanes. Street-level kirana shops, departmental stores, tea stalls, auto stands, coaching boards, and 2–3 storey shop-houses.
6. **Kali Das Marg, Ghiya Marg, Tulsi Marg, Kush Path, Madho Singh Road** (`c4_14`, `c4_15`, `c3_15`, `c2_15`): Eastern Bani Park residential grid — 1960s–90s bungalows, 2–3 floor plotted houses with front setbacks, compound pillars, neem & ashoka avenue trees, and boutique guesthouses.
7. **Kabir Marg, Durga Marg, Devi Marg, Basant Marg, Bihari Marg, Meera Marg, Kailash Marg, Kaushalya Path, Sumitra Path** (`c3_16`, `c4_15`, `c4_16`): Southern Bani Park & Gayatri Nagar west lanes — quiet tree-lined residential plots transitioning to commercial corners along Kabir Marg (New Home Store, banks, clinics, boutique hotels) and Sawai Jai Singh Highway.

## 2. Hero Landmarks Inside Z26

1. **बस्सी के बाग वाले बालाजी (Bassi ke Baag wale Balaji)** — `c2_16` at `(-3146.9, 2743.2)` (`lat 26.9280, lon 75.7798`)
   - Revered Hanuman (Balaji) shrine on the western garden/rural-urban edge of Bani Park/Ajmer Road approach.
   - Composition: Raised `jagati` sandstone plinth with steps, Nagara shikhara (`heritage.temple.shikhara.grand.a` / `medium.a`), 8-pillar mandapa, brass bell frame, `dhwaja stambha`, `deep stambh`, vermilion-accented shrine niches, sacred ancient Peepal tree on chabutra (`vegetation.tree.peepal.sacred_hero`), tulsi planters, diya/aarti interior props, and shaded garden compound wall with rural bagh neem/amaltas trees.
2. **Kanvar Kanan Park** — `c3_14` at `(-2487.9, 1902.1)` (`lat 26.9329, lon 75.7890`)
   - Beloved neighborhood park in Sindhi Colony, Bani Park (near Bhaskar Marg & Indra Colony, 4.4★ local landmark, open 5:00 AM–10:30 PM).
   - Composition: Formal Kota-stone walking paths and perimeter compound walls with steel railing & arched entry gate, central heritage baradari/chhatri pavilion (`heritage.chhatri.baradari.a`), cast-iron garden benches & carved sandstone slab benches, iron park pergolas, wide Gulmohar, Amaltas, and Neem shade trees, canna-lily/hibiscus flowerbeds, and warm globe heritage park lamps.

## 3. Architectural & Material Palette (Theme Bible Compliance)

Following `fleet/reports/part1-w22-THEME.md`:
- **West Fringe (`c0_14..c1_16`, Dravyavati Nalla & Jhotwara/Ajmer industrial corridor):** District 4 Industrial & Perimeter — raw/weathered RCC (`#96928b`), exposed kiln brick (`#a34c3a`), corrugated GI rolling shutters, rust-iron car workshop bays, highway dhaba charpais & tin awnings, marriage-garden grand shamiana gates (`soft_cloth.wedding.gate_arch_grand.a`) along open plots, and Metro Orange Line RCC pier rhythm in `c0_14`.
- **Arterial Commercial (`Sawai Jai Singh Highway` & `Ram Mandir Road` in `c2_15`, `c3_15`, `c4_15`):** 2010s glass-facade commercial bays (`glass.special.curtainwall.bay.a`, `windows.fixed.shopfront_large`, `windows.sliding.office_tinted_wide`) alternating with older lime-plaster/terracotta dhabas, kirana shops, rolling-shutter workshops, ATM booths, coaching/shop hoardings, and warm-vs-cool night lighting (2200K sodium streetlamps vs 6000K cool shop tubelights).
- **Bani Park / Sindhi Colony Residential (`c2_14`, `c3_14`, `c3_16`, `c4_14`, `c4_16`):** District 3 Civil Lines & C-Scheme — cream stucco (`#dfd3bc`), mint-sage (`#b5c2b2`), buff sandstone (`#c7b08e`), faded Jaipur pink heritage havelis (`#deb1ab`), carved wooden/jaali compound gates, neem/gulmohar/ashoka shade canopy, and lived-in street life (parked scooters, autos, handpumps, potted bougainvillea, rooftop Sintex tanks/mumties).

## 4. Border Coordination (Neighbor Zones)

- **North (`z18` Science Park & Railway North Yards, `j=13`):** Waterworks Road (`c2_14` -> `c2_13` Dravyavati Bird Park), Jhotwara/Sikar Road & Metro Orange Line (`c0_14` -> `c0_13`), Indra Colony & Bhaskar Marg (`c3_14`, `c4_14` -> `c3_13`, `c4_13`).
- **East (`z27` Ganga Jamuna & C-Scheme South, `i=5`):** Sawai Jai Singh Highway (`c4_15` -> `c5_15`), Kali Das Marg & Madho Singh Road (`c4_14` -> `c5_14`), Kabir Marg & Durga Marg (`c4_16` -> `c5_16`).
- **South (`z28` Jaipur Junction South & Bhankrota, `j=17`):** Ram Mandir Road, Durga Marg, Kabir Marg, and western Dravyavati tracks (`c0_16..c4_16` -> `c0_17..c4_17`).
- All road centerlines follow the exact OSM/Overture `rd` polylines to within 2 m of every border edge so neighbor zones stitch seamlessly.
