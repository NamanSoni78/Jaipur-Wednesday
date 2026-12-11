# Zone Z22 — Research & Grounding Notes (`public/world/part2/z22/notes.md`)

## 1. Zone Overview & Geographic Ground Truth

- **Zone ID:** `z22` (Official label: *MI Road & Ram Niwas East*)
- **Grid Rect:** `[14, 12, 16, 14]` — 9 chunks (`c14_12` through `c16_14`), world bounds `X ∈ [1600, 2800] m`, `Z ∈ [800, 2000] m` (1.2 km × 1.2 km).
- **Procedural Building Coverage Base:** **8,352** footprints across 9 chunks (`c14_12`: 1,065; `c14_13`: 942; `c14_14`: 974; `c15_12`: 882; `c15_13`: 828; `c15_14`: 1,070; `c16_12`: 644; `c16_13`: 632; `c16_14`: 1,315).
- **Named Landmarks Inside Z22 (`public/world/landmarks.json`):**
  1. **Shri Siddh Ganesh Mandir** (`c16_12`, world `x=2672.9, z=949.7`, lat `26.92403`, lon `75.84095`)
  2. **Gulzar Masjid** (`c16_14`, world `x=2530.7, z=1870.8`, lat `26.91675`, lon `75.83625`)
- **Important Geographic Finding for Orchestrator:** Inspecting the real Overture/OSM ground-truth polylines (`rd`) and coordinates in `c14_12..c16_14` reveals that this exact 3×3 chunk block lies immediately east of Badi Chaupar / Hawa Mahal (`x=1359.6, z=1476.9`) and south of Subhash Chowk Circle (`x=1617.5, z=750.4`). Its actual streets are the **Eastern Walled City commercial spine (Ramganj Bazaar → Ramganj Chaupar → Surajpol Bazaar Road → Galta Road), the Ghat Darwaja Bazaar corridor, the historic eastern jewellery/sweets/haveli rasta grid (Haldion Ka Rasta, Ghee Walon Ka Rasta, MSB Ka Rasta, Basatiyon Ka Rasta, Dhada Market), Chokdi Ramchandra Ji (Khavas Ji Ka Rasta, Dariba Pan, Dayanand Marg), and the dense Topkhana Hazuri / Surajpol east colonies**. All placements and dossier entries are grounded 1:1 in these real OSM streets and footprints while honoring the craft brief's commercial-spine richness (1960s–80s Art-Deco/concrete-plaster commercial facades blended with Jaipur Pink/Geru arcades, busy shopfronts, signage, civic-scale bazaar crossings, and dense east mixed-use residential colonies).

---

## 2. Real Street Character & Architectural Research

### A. The East-West Commercial Spine (`c14_13` → `c15_13` → `c16_13`)
- **Ramganj Bazaar** (`w=14m, cl=2`, `c14_13` & `c15_13`, running east from Badi Chaupar to Ramganj Chaupar): One of Jaipur's busiest historic commercial arteries, renowned for traditional leather shoemakers and mojari/jutti workshops, Handipura kite makers, footwear showrooms, and dense 1960s–80s concrete-plaster commercial blocks interspersed with Jaipur Pink (`#df8b9b`) and Geru (`#c66b5e`) bazaar arcades. Ground floors feature rolling shutters, carved teak doors, illuminated flex/glow shopfront boards, striped awnings, parked autos/scooters, and chai/chaat thelas.
- **Ramganj Chaupar Hub** (`c15_13`, intersection of Ramganj Bazaar, Sujrapol Bazaar Road, Dayanand Marg, and Ghat Darwaja Bazaar Road): Major 4-way civic bazaar crossing where 14 m east-west arteries meet 8.5 m north-south arteries; flanked by taller 4–6 storey commercial corners, heritage globe/double-lantern streetlights, bus-stop poles, and dense pedestrian/auto activity.
- **Sujrapol Bazaar Road & Galta Road** (`w=14m, cl=2`, `c15_13` → `c16_13`): Continues the east-west commercial spine past Surajpol Gate toward Galta Ji. Transitions from pink-walled wholesale grain, spice, and hardware arcades into wider 1970s–80s concrete/cream-stucco commercial-residential blocks (3–8 floors) with bold signage, power-line bundles, and parked tempos/autos.
- **Jaipur Metro Pink Line Corridor** (`c14_13`, `c15_13`, `c16_13`): Underground/alignment trace running beneath the Ramganj–Surajpol east-west axis; surfaced with clean tarmac, bollards, and civic signage markers.

### B. The Historic Rasta Grid & Ghat Darwaja (`c14_14`, `c15_14`)
- **Haldion Ka Rasta** (`w=6m, cl=5`, `c14_14` & `c15_14`): Historically the seat of Jaipur's noted jewellers and gemstone cutters, branching east from Johari Bazaar. Mix of 2–4 storey Rajput havelis with cusped arches, jharokha balconies, and Art-Deco infill facades (`#dfd3bc` cream stucco, `#deb1ab` faded salmon plaster, `#ece5d5` chuna trim).
- **Ghee Walon Ka Rasta** (`w=6m, cl=5`, `c14_14` & `c15_14`): Famous for traditional sweet & savoury shops (ghevar, fini, malpua), painted haveli doorways, carved teak pol gates, and Jain temples tucked behind residential facades.
- **MSB Ka Rasta (Moti Singh Bhomiyan Ka Rasta)**, **Basatiyon Ka Rasta**, **Thakur Pachewar Ka Rasta**, **Mahero Ka Rasta**, and **Dhada Market** (`w=6m, cl=5`): Tightly woven heritage bazaar and mohalla lanes lined with fabric/saree shops (Dara Bazar feel), gemstone workshops, and multi-storey courtyard residences with drying sarees, window coolers, and wooden shutters.
- **Ghat Darwaja Bazaar Road** (`w=8.5m, cl=4`, `c15_13` → `c15_14`): Major north-south bazaar corridor linking Ramganj Chaupar south to Ghat Gate; lined with 3–6 storey mixed-use shop-houses, brassware/hardware/garment bays, striped awnings, and 2200K sodium/3000K warm shop lighting.

### C. Northern Mohallas — Chokdi Ramchandra Ji (`c14_12`, `c15_12`)
- **Khavas Ji Ka Rasta** (`w=6m, cl=5`, `c14_12` & `c15_12`) & **Dariba Pan (Pano Ka Dariba)** (`w=6m, cl=5`, `c14_12`): Dense old-city residential-commercial mohallas south of Subhash Chowk Circle; famous for tailoring workshops, paan/spice traders, and 3–5 storey faded pink and chuna-white havelis with brick-exposed rear lanes and narrow khurras (`Kawatiyo Ka Khurra` in `c14_13`).
- **Dayanand Marg** (`w=8.5m, cl=4`, `c15_12` → `c15_13`) & **Niway Mahant Ka Rasta** (`w=6m, cl=5`, `c15_12` → `c15_14`): North-south collectors threading through Chokdi Ramchandra Ji toward Ramganj Chaupar; lined with 3–5 storey plastered residences over ground-floor kirana, dairy, and tailoring shops.

### D. East Colonies & Hero Landmarks (`c16_12`, `c16_14`)
- **Shri Siddh Ganesh Mandir (`c16_12`, `x=2672.9, z=949.7`)**: Neighborhood Ganesh temple complex in the northeast Surajpol mohalla. Composed with sandstone jagati plinth & steps (`heritage.temple.jagati.*`), pillared mandapa (`heritage.temple.mandapa.pillars4.a`), tiered shikhara (`heritage.temple.shikhara.medium.a` / `grand.a`), brass bell frame (`heritage.temple.bell.frame.a`), dhwaja stambha, deep stambh, sacred peepal/neem shade trees, marigold pots, and flanking sandstone/pink enclosure walls.
- **Gulzar Masjid (`c16_14`, `x=2530.7, z=1870.8`)**: Historic neighborhood mosque in the Topkhana Hazuri / Ghat Gate east quarter (`1092 Topkhana Hazuri`). Composed with a grand pishtaq portal (`heritage.mosque.pishtaq.portal.a`), triple pointed arcade (`heritage.mosque.arch.triple.a`), ribbed/onion domes (`heritage.mosque.dome.onion.a`), flanking minaret (`heritage.mosque.minaret.full.a`), wudu hauz courtyard tank (`heritage.mosque.hauz.tank.a`), arched jaali screens, and chuna-white / makrana-white & buff-sandstone perimeter walls.
- **East Colonies (`c16_12`, `c16_13`, `c16_14`)**: Dense eastern urban fabric (644, 632, and 1,315 footprints respectively, rising to 6–8 storeys along Surajpol/Topkhana Hazuri corridors) with ground-floor commercial shops (medical, bakery, kirana, footwear, tea stalls), exposed brick/RCC infill, rooftop water tanks/antennas, and shaded neem/amaltas street edges.

---

## 3. Theme Bible Palette & Aging Rules Applied (`part1-w22-THEME.md`)

- **75% Warm Mineral Base:** Jaipur Pink (`jaipur_wash`, `jaipur_pink`, `dholpur_pink`), Geru terracotta (`burnt_terracotta`, `kiln_red`), Chuna white/cream (`chuna_white`, `warm_ivory`, `whitewash_worn`), Aravalli buff/Karauli red sandstone (`aravalli_buff`, `karauli_red`, `buff_sandstone`), and dusty worn asphalt (`dusty_dry`, `sun_bleached`, `jaipur_pink_kerb`).
- **15% Weathered Structural Neutrals:** Aged teak (`burma_teak`, `antique_teak`, `weathered_teak`), raw/weathered RCC (`raw_grey`, `weathered_grey`), Kota limestone, oxidized iron/rust.
- **<= 10% Jewel Accents:** Marigold (`marigold_wash`, `marigold`), indigo (`indigo_wash`, `indigo`), bazaar teal (`jaipur_teal`, `teal`), emerald/deep green (`deep_green`, `bazaar_green`), and crimson/maroon (`crimson_stripe`, `jaipur_maroon`).
- **Night Emissive Contrast:** 2200K–3000K warm heritage/cobra sodium streetlamps paired with 6000K cool shopfront/LED glow signage and interior lighting.
- **Anti-Uniformity Law:** Neighboring buildings alternate material family (pink plaster → chuna cream → exposed/painted brick → sandstone/haveli arcade → precast RCC 1970s commercial) and variant, with distinct ground-floor openings, signage, awnings, and street props so no twin runs occur.

---

## 4. Border Stitching Strategy (SPEC §8)

- **West border (`x=1600`, z21 City Palace & Jantar Mantar Core):** Continuous centerlines on `Khavas Ji Ka Rasta` (`c14_12`), `Ramganj Bazaar` & `Bramha Marg` (`c14_13`), `Haldion Ka Rasta`, `Ghee Walon Ka Rasta`, and `MSB Ka Rasta` (`c14_14`).
- **North border (`z=800`, z16 Bani Park & Subhash Chowk / z17):** Continuous centerlines on `Dariba Pan` (`c14_12`), `Dayanand Marg` (`c15_12`), and northeast mohalla lanes (`c16_12`).
- **East border (`x=2800`, z17 Galtaji South & Agra Road / z25):** Continuous centerlines on `Sujrapol Bazaar Road` / `Galta Road` (`c16_13`) and east colony roads (`c16_12`, `c16_14`).
- **South border (`z=2000`, z23 Johari, Bapu & Walled City South / z24 / z25):** Continuous centerlines on `Dhada Market`, `Thakur Pachewar Ka Rasta`, `Basatiyon Ka Rasta`, `MSB Ka Rasta` (`c14_14`), `Ghat Darwaja Bazaar Road` (`c15_14`), and Topkhana Hazuri lanes (`c16_14`).
- All border road modules terminate within 2 m of the zone perimeter along the exact Overture/OSM `rd` polylines.
