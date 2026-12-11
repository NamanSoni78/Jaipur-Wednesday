# Zone Z20 Research Notes — Chandpole & West Walled City

**Zone ID:** `z20`
**Official Name:** Chandpole & West Walled City
**Chunk Rect:** `[10, 11, 11, 14]` (world X: `0.0 m .. 800.0 m`, world Z: `400.0 m .. 2000.0 m`)
**Owned Chunks (8):** `c10_11`, `c10_12`, `c10_13`, `c10_14`, `c11_11`, `c11_12`, `c11_13`, `c11_14`
**Procedural Coverage Base:** 4,394 buildings
**Theme Bible District Rule:** Walled City West — **WORN PINK core** (`#df8b9b`–`#deb1ab` faded Jaipur pink & *geru* terracotta `#c66b5e`, strongest aging: Stage 1–2 peeling plaster exposing lime-surkhi `#d9cab3` & Lakhori brick `#a34c3a`, heavy Aravalli dust `#cbb596`, Kota stone verandahs `#5e6f63`, jewel accents ≤10% in marigold, indigo shutters, teal doors, and striped shamianas).

---

## 1. Real Landmarks Inside Z20

1. **Chandpol Gate (`x=335.2, z=1554.8`, chunk `c10_13`, western terminus of Chandpol Bazaar)**
   - The "Moon Gate" (*Chand Pol*), westernmost gateway of Sawai Jai Singh II's 1727 walled city, sitting diagonally opposite Suraj Pol on the east–west bazaar axis.
   - Features a grand fortified central portal flanked by two secondary pedestrian arches, scalloped merlons, octagonal/round bastions, and spiked wooden/iron heritage doors.
   - **Chandpole Hanuman Ji Temple** abuts the gate directly with its iconic ~25 ft *shikhara* and saffron/orange *dhwaja* flag visible at LOD0.
   - Gate-bazaar spillover: marigold garland and flower carts right outside the Hanuman shrine, chaotic clusters of parked Activa/Chetak scooters and e-rickshaws, and dense bazaar signage.

2. **Choti Chaupar (`x=568.8, z=1689.7`, chunk `c11_14`)**
   - Historically *Amber Chowk* ("small square"), the western of Jaipur's two principal ceremonial crossroads where **Chandpol Bazaar** (west), **Tripolia Bazaar** (east), **Gangauri Bazaar** (north), and **Kishanpole Bazar Road** (south) intersect.
   - Quieter and more workaday than Badi Chaupar: anchored by a central chowk fountain/roundabout island, framed by continuous pink arcaded verandahs with white *chuna* linework, and punctuated at its four corners by elevated historic temples (notably Roop Chaturbhuj Temple on the Gangauri Bazaar corner with stone steps).
   - Daily chaupar-wallahs: paan kiosks/carts, tender coconut water carts, balloon sellers, chai tapris, sugarcane juice carts, and loading e-rickshaws/autos queuing around the square.

3. **Iswari Lat / Isar Lat / Sargasuli (`x=776.4, z=1620.8`, chunk `c11_14`, near eastern border with Z21)**
   - "Heaven-piercing" victory tower built in 1749 AD by Maharaja Sawai Ishwari Singh to commemorate his victory at Bagru over the combined armies of Mewar and the Marathas.
   - Seven-storey octagonal minaret (~140 ft / 42 m historic height, scaled harmoniously in-engine), uniquely finished in **warm yellow-ochre plaster** rather than Jaipur pink, with arched doorways opening onto wraparound balconies at each tier and crowned by an open circular/octagonal *chhatri* pavilion.
   - Rises behind the Aatish Market / Tripolia Bazaar shops between Choti Chaupar and Tripolia Gate.

4. **Ishwar Singh Ji Chhatri (`x=721.8, z=1171.3`, chunk `c11_12`, Jai Niwas / Gangauri Bazaar north edge)**
   - Royal cenotaph pavilion honoring Sawai Ishwari Singh (d. 1750), sited in the tranquil garden-and-chhatri precinct north of Gangauri Bazaar toward Brahmpuri and the Nahargarh foothills.
   - Composed on a raised carved plinth (*jagati*) with an 8-pillared domed Makrana marble / buff sandstone *chhatri*, secondary corner pavilions, *jali* parapets, and mature neem/peepal/gulmohar shade trees (matching the 210 procedural trees in `c11_12`).

---

## 2. Real Street Network & Neighborhood Character (from Chunk `rd` Data + Field Research)

### South Hero Bazaars (`c10_14` & `c11_14`)
- **Chandpol Bazaar** (`c10_14`, `c11_14`, 14 m arterial): Continuous 19th–20th c. Mirza Ismail-era pink verandah colonnades on the ground floor with 2–4 storey residential pol-house upper floors. Famous for traditional Rajasthani footwear (*mojari* / shoe makers), carpets, dry fruits, timber/woodcraft, textiles, and spice/snack shops.
- **Khajane Walon Ka Rasta** (`c10_14`): Jaipur's legendary marble-sculpting lane (*moorti* workshops). Street-facing workshops display Makrana white and black stone statues, chiseling benches, marble counters, and carved temple pieces spilling onto Kota stone plinths.
- **Khejron Ka Rasta**, **Bhindo Ka Rasta**, **Baba Harish Chandra Marg** (`c10_14`): Dense craft and wholesale lanes branching south/west off Chandpol Bazaar—marble dealers, shoe workshops, textile godowns, old dharamshalas, and narrow pol-house clusters.
- **Tripolia Bazaar** (`c11_14`, 14 m arterial running east from Choti Chaupar toward Z21): Brassware, utensils, textiles, ironware, and Aatish Market edge leading beneath Sargasuli (Isar Lat).
- **Kishanpole Bazar Road** (`c11_14`, running south toward Ajmeri Gate / Z23): Celebrated for *bandhani* (tie-and-dye) textiles, wooden furniture, and continuous pink shop arcades.
- **Maniharon Ka Rasta** (`c11_14`, branching off Tripolia/Choti Chaupar): Historic lac (*lakh*) bangle makers' lane—narrow, vivid with bangle carts, tiny open-shutter workshops, dry-fruit and crockery shops.
- **Mishra Rajaji Ka Rasta**, **Goghon Ka Rasta**, **Lalji Sand Ka Rasta** (`c11_14`): Traditional inner-city commercial-residential *rastas* with 3–4 storey worn-pink havelis, ground-floor wholesale shops, and tangled overhead power drops.

### Mid-West Walled City & Pol-House Core (`c10_13` & `c11_13`)
- **Nahargarh Fort Road** (`c10_13`, `c10_12`, `c10_11`): Western north–south spine running past Chandpol Gate northwards through Purani Basti toward the Nahargarh hill ascent.
- **Govind Rao Ji Ka Rasta**, **Dina Nath Ji Ki Gali**, **Jai Lal Munshi Ka Rasta**, **Paliwalon Ka Rasta** (`c10_12`, `c10_13`, `c10_14`, `c11_13`): Quintessential **Purani Basti** residential mohallas. Architecture is 3–4 storey **courtyard pol houses**—what reads from the narrow 4–6 m street is a richly varied street wall: carved *pol* doorway + ground-floor shop shutter or raised *chabutara* platform + projecting *jharokha* cluster + weathered/peeling pink & lime plaster + occasional *chhatri* or water tank on the roof. No two adjacent facades are identical.
- **Gangauri Bazaar** (`c11_13`, `c11_12`, 11 m arterial running north from Choti Chaupar): Grain, dry-fruit, and sweet wholesalers, historic havelis (e.g., Puran Singh ji ki Haveli), and older 2–4 storey pink-and-ochre shopfronts leading toward Brahmpuri.

### North Foothills, Kachhi Basti Edge & Brahmpuri (`c10_11`, `c10_12`, `c11_11`, `c11_12`)
- **New Rambah Road** (`c10_11`, `c10_12`) & **Vishnu Marg** (`c10_12`, `c10_13`, `c11_12`): Transitional zone where the formal pink walled-city grid frays into **kachhi basti** and foothill settlements climbing the Aravalli skirt—more exposed kiln brick, rubble stone, lime-whitewash, mixed cement patches, tin awnings, bamboo screens, and scrubby kikar/neem trees.
- **Brahmpuri Road** & **Tanaji Marg** (`c11_11`, `c11_12`): Historic Brahmpuri neighborhood nestled at the base of Nahargarh hill—ochre-and-cream residential clusters, temple shrines, dense neem/peepal/gulmohar tree cover (`c11_11`: 63 trees, `c11_12`: 210 trees), and the peaceful garden setting around Ishwar Singh Ji Chhatri.

---

## 3. Pol-House Facade Grammar (Variation on a Type)

Per the craft brief and Jaipur architectural typology (18th c. Sawai Jai Singh II → 19th c. Sawai Ram Singh II pink wash → early 20th c. Mirza Ismail Art Deco/verandah additions):
- **Ground Floor (0–3.2 m):** Alternates between (a) bazaar open/half-open shutters (`market.shop.shutter.*`) with striped awnings (`soft_cloth.awning.*`) and projecting shop signs (`signage.shop.*`), (b) carved *pol* doorways (`heritage.haveli.doorway.pol.a`, `walls_gates.gate.wood_double.*`), (c) cusped/pointed verandah arches (`heritage.arch.cusped.*`, `heritage.arch.pointed.*`), and (d) worn/peeling pink masonry bays (`walls_gates.wall.pink_weathered.*`, `walls_gates.wall.pink_peeling.*`).
- **Upper Floors (stacked cleanly above base):** Varied per building—some get `heritage.haveli.jharokha.*` or `stairs_balconies.jharokhas.*`, others get `walls_gates.wall.pink_weathered.*` or `walls_gates.wall.lime_white.*` upper tiers, projecting balconies (`stairs_balconies.balconies.*`), or `heritage.haveli.parapet.jali.a`.
- **Street Rhythm:** Never twin adjacent buildings; every 3–5 houses punctuate with a small roadside shrine (`street.misc.shrine.*`), a pole transformer/power web (`power_infra.*`), a chai/paan cart, a parked Activa/Chetak scooter, or a neem/peepal tree.

---

## 4. Border Stitching Strategy (SPEC §8)

- **North (`z = 400 m`):** Stitch `Nahargarh Fort Road` & `New Rambah Road` into `z14` (Nahargarh Fort & Jhotwara East) and `Brahmpuri Road` into `z15` (Gaitor Chhatris & North Bank).
- **West (`x = 0 m`):** Stitch `Chandpol Bazaar` (west of Chandpol Gate), `Vishnu Marg`, and `New Rambah Road` into `z16` (Bani Park & Subhash Chowk) and `z19` (Civil Lines & Sindhi Camp Approach).
- **East (`x = 800 m`):** Stitch `Tripolia Bazaar` (just past Iswari Lat) and `Gangauri Bazaar` / `Brahmpuri` lanes into `z21` (City Palace & Jantar Mantar Core).
- **South (`z = 2000 m`):** Stitch `Kishanpole Bazar Road`, `Baba Harish Chandra Marg`, `Khejron Ka Rasta`, and `Mishra Rajaji Ka Rasta` into `z23` (Johari, Bapu & Walled City South) / `z27` (Ganga Jamuna & C-Scheme South).
- All road polylines are followed directly from `rd` ground truth with final modules terminating within 2 m of chunk borders.
