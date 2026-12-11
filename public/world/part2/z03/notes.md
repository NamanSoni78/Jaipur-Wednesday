# Z03 — Jaigarh Fort Crown: Field Research & GTA-6 Architectural Grounding Notes

## 1. Real-World Geography & Topography
Zone `z03` (`c10_0` through `c13_2`, world bounds `x ∈ [0, 1600]`, `z ∈ [-4000, -2800]`) covers the **Cheel ka Teela** ("Hill of Eagles") Aravalli promontory and its eastern foothills descending into the **Amer Road** and **Lake Road (Jal Mahal)** corridor in northern Jaipur, Rajasthan. Elevation drops sharply from **242 m** along the western ridge road (`c10_1`/`c10_2`) and **217 m** at the Jaigarh crown (`c11_0`) down to **28–40 m** along the eastern valley floor (`c13_1`/`c13_2`).

## 2. Named Landmarks & Hero Coordination
- **Jaigarh Fort ("Victory Fort")**: Commissioned in its present monumental form in 1726 by Maharaja Sawai Jai Singh II over 11th-century Kachhwaha fortifications to protect Amer Fort and the royal treasury. Stretches linearly along the Aravalli ridge with massive crenellated ramparts of **Aravalli buff rubble masonry in lime-surkhi mortar** (`#c7b08e`, `#d9cab3`) and **Karauli/Dholpur red-pink sandstone** (`#9e4a3d`, `#ce7c76`) quoins, gateways, bastions, and pavilions. Landmark pin at `(1087.1, -3995.0)` in `c12_0`.
- **Jaivana Cannon (Hero GLB — `a2_jaivana.glb`)**: Cast in 1720 at Jaigarh's own Topkhana (cannon foundry), weighing 50 tonnes with a 6.15 m barrel. Existing hero GLB sits at **`(535.7, 217.51, -3937.4)`** in `c11_0`. All handmade placements maintain a **≥ 15 m clear viewing plaza** around the cannon while framing it with weathered sandstone ramparts, jali parapets, domed sentry boxes, flagpole, sandstone benches, and heritage chhatri lamps.
- **Key Fort Precincts & Interiors (`c11_0`–`c12_1`)**:
  - **Dungar Darwaza, Diya Burj & Topkhana Cannon Foundry (`c11_0`)**: Western summit bastion, Diya Burj (tallest watchtower), spiked fortress gate, and the Topkhana foundry courtyard with secondary cast-bronze cannons (`heritage.fort.cannon.jaivana.a`), stone furnace walls, interior benches/tables, and lantern-lit galleries.
  - **Central Palace & Tanka Complex (`c11_1`)**: **Subhat Niwas** (hall of warriors — full interior with carved arches, columns, diwans, rugs, hanging lanterns), **Laxmi Vilas**, **Lalit Mandir**, **Aram Mandir** (charbagh garden pavilion with water channels, planters, stone benches), and vaulted **Tanka** rainwater cisterns.
  - **Eastern 'Killo ka Jaipur' Curtain Walls & Awani Darwaza (`c12_0`, `c12_1`)**: Continuous multi-bay rampart walls with deliberate aging-ladder variation (intact merlons alternating with weathered/crumbled rubble sections and repaired patches), cylindrical & square watchtowers at ridge inflections, spiked Awani Darwaza overlooking Amer Fort, and the steep foothill approach road.
  - **Southern Rampart Spur (`c11_2`)**: Fortified wall spur stepping down toward the foothill mohalla and Kota-stone pedestrian fort footpath.

## 3. Real Road Network (from Chunk `rd` Data)
- **Amer Road** (`c13_0`, `c13_1`, `c13_2`): Historic arterial linking Jaipur's walled city and Jal Mahal to Amer Fort and the northern ghati. Sun-worn 2-lane asphalt (`#5e5d5b`), Kota/paver footpaths, stone retaining walls, historic **Amer Road Ghati Toll Naka / Checkpost** in `c13_0`, tourist craft emporiums, marble/textile shops, chai dhabas, and parked autos/tour vehicles.
- **Lake Road / Lake Road Jal Mahal, Jaipur** (`c13_2`): Branches east/southeast toward Man Sagar Lake (`z08`) and Kanak Vrindavan (`z04`), lined with multi-storey Jaipur pink & chuna-cream shop-houses with jharokhas, open shop interiors (counters, shelves, cool 6000K shop lights contrasting with 2200K sodium streetlamps), striped awnings, hand-painted signage, neem/amaltas/gulmohar trees, and street markets.
- **Jaigarh–Nahargarh Ridge Road** (`c10_0`, `c10_1`, `c10_2`): Winding high-elevation ridge road (180–242 m) connecting Jaigarh south toward Nahargarh/Khazana Valley (`z07`), flanked by guard stones, chevron warning boards, stone embankment pitching, low rubble parapets, hilltop Charan Mandir complex (`c10_2`), forest-guard outpost & viewpoint chhatri (`c10_1`), and dense Aravalli scrub.
- **Devisinghpura / Ghati Foot Lanes** (`c12_1`, `c12_2`, `c13_0`, `c13_1`, `c13_2`): Terraced foothill mohalla lanes with rubble/lime houses, rooftop water tanks & parapets, charpais, water pyaus, mohalla shrines, and parked scooters/bicycles.

## 4. Material & Palette Strategy (Theme Bible District 5 + Foothill Transition)
- **75% Warm Mineral Base**: Aravalli buff sandstone (`#c7b08e`), Karauli red sandstone (`#9e4a3d`), weathered Dholpur pink (`#ce7c76`), lime-surkhi mortar (`#d9cab3`), fading into Jaipur Pink / chuna cream plaster (`#deb1ab`, `#dfd3bc`) in the eastern foothills.
- **15% Weathered Structural Neutrals**: Kota green/brown limestone, aged teak doors, sun-worn asphalt, oxidized iron gates, raw stone rubble.
- **≤ 10% Jewel Accents**: Marigold/terracotta awnings, indigo wood shutters, saffron temple flags, bazaar teal kiosks, and warm 2200K sodium streetlamps vs. 6000K cool shop tubelights at night.

## 5. Border Stitching Plan (SPEC §8)
- **East → `z04` (`x = 1600`)**: `Amer Road` (`c13_0 rd13` at `z=-3880.6`), `c13_1` lanes (`z=-3578.8, -3542.5, -3342.0`), `Lake Road` / `Lake Road Jal Mahal` (`c13_2 rd38/42/50/51` at `z=-3131.9..-3106.9`).
- **South → `z07`/`z08` (`z = -2800`)**: Ridge Road (`c10_2 rd0` at `x=281.4`), `c12_2` lanes (`x=1091.7, 1143.4`), `c13_2` lanes (`x=1200.6, 1242.8, 1318.6, 1399.4, 1439.7`), and `Amer Road` (`c13_2 rd25/47` at `x=1582.3, 1595.7`).
- **West → `z02` (`x = 0`)**: Pure Aravalli ridge forest; no roads cross `x = 0`.
