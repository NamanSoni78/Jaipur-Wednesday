# Zone Z25 Research Notes — Southeast Core, Galtaji & Bapu Nagar

**Zone ID:** `z25` · **Grid Rect:** `[17, 13, 19, 19]` (`x ∈ [2800, 4000]`, `z ∈ [1200, 4000]`, 21 chunks × 400 m = 3.36 km²)
**Procedural Buildings to Replace:** 9,594 across 21 chunks (`c17_13`–`c19_19`)
**Neighbor Zones for Border Stitching:**
- **North:** `z17` (Galtaji South & Agra Road / northern approach) — border `z = 1200` (`c17_13`, `c18_13`, `c19_13`)
- **West:** `z22` (MI Road & Ram Niwas East) & `z24` (Malviya Nagar North & Gopalpura) & `z30` (Statue Circle, Central Park & Tonk Road South) — border `x = 2800` (`c17_13`–`c17_19`)
- **East / South:** World boundary at `x = 4000` (`c19_13`–`c19_19`) and `z = 4000` (`c17_19`–`c19_19`)

---

## 1. Real-World Landmarks Grounded in Z25

1. **Galtaji Temple (`c19_13`, world `3804.9, 1380.4`, elev 75–147.7 m)** — Historic 18th-century Vaishnava Ramanandi pilgrimage complex built by Diwan Rao Kriparam (courtier of Maharaja Sawai Jai Singh II) tucked inside a steep rocky gorge of the Aravalli Hills. Famous for its **seven sacred water tanks (kunds)** fed by a perennial natural spring emerging through a carved stone cow-head spout (**Gau-Mukh** / `heritage.water.kund.spout.gomukh.a`), led by the **Galta Kund** and **Surya Kund** (male & female bathing pools). Architecture resembles a pink-sandstone Rajput-Mughal palace rather than a standalone spire: cusped arches, carved pillars, rounded bangladar pavilions, chhatris, stepped ghats, and frescoed galleries climbing the narrow crevasse toward the hilltop **Surya Mandir**. Colloquially called the *Monkey Temple* (*Galwar Bagh*) for its large resident troops of rhesus macaques and langurs perched along kund parapets, temple walls, and neem/peepal canopies.
2. **Shri Shwet Siddhi Vinayak Mandir (`c17_13`, world `2850.7, 1380.4`, elev ~62 m)** — Revered Ganesh temple along the Surajpol Bazaar Road / Hida Ki Mori / Galta Road eastern walled-city fringe, surrounded by dense Pink City transitional bazaar shops, flower/prasad stalls, and morning devotees heading east toward Galta Gate.
3. **Hera English School (`c18_13`, world `3208.4, 1443.6`)** — Established co-ed neighborhood school in Paharganj / Galta Road (near Taiba House), housed in a walled 2–3 storey plastered institutional block with compound gate, courtyard neem trees, and morning school-bus/auto drop-off activity.
4. **Milieu Field High School (`c18_13`, world `3478.6, 1263.4`)** — Established 2002 ICSE/State-board school at Plot 101, Opposite Mohanbadi Jain Mandir, Galta Gate / Galta Road (`302003`), sitting along the Galta Road approach to the Aravalli foothills.
5. **Rekha Public Sr. Sec. School, Jaipur (`c17_17`, world `3131.3, 2876.7`)** — Multi-wing co-ed secondary school campus off Govind Marg / Ravi Path, with compound walls, courtyard assembly space, and surrounding middle-class residential lanes.
6. **Kohinoor Park (`c17_18`, world `2800.7, 3478.4`)** — Neighborhood green park sitting directly on the western border (`x = 2800`) between Govind Marg, Bhatia Hospital Marg, Mandir Marg, and Tulsi Marg in the Adarsh Nagar / Raja Park / Sethi Colony belt. Features perimeter walkways, neem/gulmohar/amaltas shade canopy, park benches, heritage lamps, and evening walkers.
7. **Pashupati Ashutosh Mahadev Mandir (`c18_19`, world `3483.6, 3703.0`)** — Active neighborhood Shiva temple in the Jawahar Nagar / Ram Gali No. 8 southern residential fabric, featuring a shikhara sanctum, Nandi mandap, brass bell frame, dhwaja stambha, marigold offerings, and shaded peepal courtyard.

---

## 2. Real Road Network & Street Character (from Chunk `rd` Data)

All 24 real named roads in Z25 dictate the street hierarchy and architectural rhythm:
- **Northern Heritage & Pilgrim Spine (`j=13`):** **Galta Road**, **Sujrapol Bazaar Road**, **Keerti Path**, **Jamwa Ramgarh Road** (north end). Connects Surajpol Gate and the walled Pink City straight east into the Galtaji Aravalli gorge. Ground-floor bazaar arcades, faded Jaipur Pink & geru plaster, flower-garland carts, brass/temple supply stalls, and pilgrim autos.
- **Dense Mohalla Core (`j=14..15`):** **Rasta Balaji Ki Kothi**, **Jaipur Metro Pink Line** corridor, and dense unnamed mohalla gallis (`c17_14` holds 1,321 footprints — the tightest urban grain in Z25). Shared-wall 2–3 storey homes, peeling pink/salmon/chuna plaster, tailor boards, cycle-repair puncture compressors, vegetable rehris, ironing carts, tiny corner shrines under neem trees, rooftop mumties, and blue/black water tanks.
- **Highway & Transport Hub (`j=16..17`):** **Agra Road / Agra Jaipur Bikaner Road (NH-21)**, **Transport Nagar Flyover**, **Jamwa Ramgarh Road Flyover**, **Burmese Colony Road**, **Singhal Marg**, **Ravi Path**, **Govind Marg (north)**. Wider 4-lane arterials and flyover approaches flanked by Theme District 4 industrial/commercial fabric: raw RCC blocks, corrugated GI sheds, truck/Ace/auto workshops, transport booking offices, roadside dhabas, and heavy tree buffers (`c17_16` has 221 trees, `c18_16` has 290 trees).
- **Raja Park / Jawahar Nagar / Bapu Nagar-Style Southeast Core (`j=18..19`):** **Govind Marg**, **Bhatia Hospital Marg**, **Jawahar Nagar Marg**, **Ram Gali Number 7**, **Ram Gali Number 8**, **Mandir Marg**, **Tulsi Marg**, **Sewa Sadan Marg**, **Shaheed Bhagat Singh Marg**, **Burmese Colony Road**, **Jamwa Ramgarh Road (south)**. Lively 2–4 storey residential-over-retail blocks in Civil Lines cream (`#dfd3bc`), mint-sage (`#b5c2b2`), and faded salmon-pink (`#deb1ab`); dense evening street life with chaat/golgappa/chai/juice carts, clinic & pharmacy boards on Bhatia Hospital Marg, dairy booths, parked scooters/cars, and neighborhood mandirs.

---

## 3. Theme Bible Palette & Aging Discipline

Per `fleet/reports/part1-w22-THEME.md`:
- **Base (75%):** Warm mineral palette — Jaipur Pink (`jaipur_pink`, `faded_pink`, `jaipur_pink_faded`), Geru terracotta, Karauli red & Aravalli buff sandstone (Galtaji & Surajpol), transitioning to Civil Lines cream (`chuna_white`, `cream_stucco`, `weathered_cream`) and mint-sage in Raja Park / Jawahar Nagar, and raw RCC / weathered brick along Agra Road & Transport Nagar.
- **Structural Neutrals (15%):** Sun-worn asphalt (`dusty_dry`, `sun_bleached`, `weathered`), Kota stone, aged teak timber, oxidized iron, GI zinc.
- **Jewel Accents (≤10%):** Marigold garlands, striped bazaar shamianas, indigo/teal shutters, vermilion shrine niches, painted shop signboards.
- **Night Lighting:** 2200K sodium streetlamps (`lights.post.sodium.*`) on arterial facades paired with 6000K cool shop tubes and warm 3000K brass diyas/heritage lanterns at Galtaji kunds and mandirs.

---

## 4. Phased Build Plan & Border Stitching

1. **Phase 1 (Hero Tier — `c19_13`, `c18_13`, `c17_13`):** Galtaji Temple sacred kunds, Gomukh spout, tiered ghat steps, Surya Mandir ridge climb, Shri Shwet Siddhi Vinayak Mandir, Hera English School, Milieu Field High School, and Galta Road.
2. **Phase 2 (Dense Mohalla Core — `c17_14`, `c17_15`, `c18_14`, `c18_15`):** Compressed 2–3 floor galli fabric with rich street life (rehris, tailor boards, cycle repair, tiny shrines under neem).
3. **Phase 3 (East Valley & Jamwa Ramgarh Corridor — `c19_14`, `c19_15`, `c19_16`):** Foothill residential colonies, Jamwa Ramgarh Road & flyover approach.
4. **Phase 4 (Agra Road, Transport Nagar & Govind Marg North — `c17_16`, `c17_17`, `c18_16`, `c18_17`, `c19_17`):** Highway arterials, flyover approaches, green buffers, Rekha Public Sr. Sec. School.
5. **Phase 5 (Southeast Core — Raja Park / Jawahar Nagar / Kohinoor Park — `c17_18`, `c17_19`, `c18_18`, `c18_19`, `c19_18`, `c19_19`):** Kohinoor Park (stitched cleanly on `x=2800` border), Pashupati Ashutosh Mahadev Mandir, Ram Gali 7 & 8, Govind Marg, Bhatia Hospital Marg.
6. **Border Stitching:** All road polylines crossing `z=1200` (north to `z17`) and `x=2800` (west to `z22`/`z24`/`z30`) have road segments placed within ≤2 m of the border line following exact `rd` centerlines.
