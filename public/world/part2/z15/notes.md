# Z15 Research Notes — Gaitor Chhatris & North Bank

## 1. Geographic & Historical Grounding

Zone **Z15** spans six 400 m chunks (`c10_8`, `c10_9`, `c10_10`, `c11_8`, `c11_9`, `c11_10`; world `x ∈ [0, 800] m`, `z ∈ [-800, 400] m`) sitting at the dramatic transition where the rocky eastern escarpment of the **Nahargarh / Aravalli ridge** (`elev 170–208 m` on the west in `c10_8`/`c10_9`) drops abruptly into the historic **Brahmapuri north-bank plain** (`elev 42–65 m` in `c11_8`/`c11_9`/`c11_10`).

### Primary Landmark: Gaitor Ki Chhatriyan (Royal Gaitor)
- **World coordinates:** `(398.7, ~59–61, -431.2)` — straddling the `x = 400 m` seam between `c10_8` (west courtyards) and `c11_8` (east courtyards & entrance).
- **Existing Hero GLBs (in `public/world/heroes/a4.json` — preserved, framed, never overlapped):**
  - `Gaitor Great Chhatri` (Sawai Jai Singh II's 20-pillared white Makrana marble cenotaph): `(403.5, 58.98, -428.0)`
  - `Chhatri A`: `(386.0, 60.87, -436.0)`
  - `Chhatri B`: `(417.0, 58.98, -439.0)`
  - `Chhatri C`: `(410.0, 58.98, -414.0)`
  - `Chhatri D`: `(397.0, 60.72, -452.0)`
  - `Chhatri E`: `(390.0, 60.87, -418.0)`
- **Real-world layout & craft:**
  - Located at **309B, Mangala Road / Bada Akhada, Krishna Nagar, Brahampuri**, tucked into a quiet wooded hollow at the foot of Nahargarh Fort and below Garh Ganesh Temple.
  - Divided into three sequential walled courtyards (oldest furthest north/inward, newer towards the entrance), paved in weathered sandstone/marble with low crenellated Jaipur-pink and buff-sandstone perimeter walls.
  - **Atmosphere:** Hushed, reverent, green — *not* a sterile museum. Framed by a **pipal (peepal) avenue** and old neem trees, **marigold flower-sellers** with garland carts and terracotta flowerbeds near the entry gate, **priests' quarters and dharamshala** (`b11–b30` in `c10_8`, `b00–b04` in `c11_8`), small Shiva/Ganesh shrines, brass hanging lanterns, and stone benches.

### Real Road Network (from chunk `rd` ground truth)
1. **New Rambah Road** (`cl=4`, `w=8.5 m`, named in `c11_8`, `c11_9`, `c11_10`, `c10_10`): Major arterial skirting the north-bank Brahmapuri edge and connecting west/south toward Nahargarh foothills and north-east toward Amer Road / Man Sagar (`z12`). Flanked by 3–5 storey mixed commercial/residential blocks, marble & stone merchants, hardware/supply shops, and corner shrines.
2. **Brahmpuri Road** (`cl=4`, `w=8.5 m`, named in `c11_9`, `c11_10`): The historic spine of Brahmapuri — priestly havelis, dharamshalas, small neighborhood temples, marble murti workshops, chai tapris, and 2–3 storey worn Jaipur-pink and chuna-cream shop-houses.
3. **Tanaji Marg** (`cl=5`, `w=6.0 m`, named in `c11_10`): Residential collector lane through **Shivaji Nagar / Brahmpuri** lined with traditional north-bank residences, advocate/clinic plates, scooters parked against plastered walls, and neem shade.
4. **Ghati & Foothill Lanes** (`cl=5`/`cl=9` unnamed lanes in `c10_8`, `c10_9`, `c10_10`): Steep winding lanes descending from the Nahargarh eastern foothills and Gaitor hollow southward toward **Chandpol Gate (`z20`)**, with stepped retaining walls, rubble masonry, and tight residential clusters.

### Neighborhood Fabric & Craft Rules
- **Theme Bible District:** **Walled-City Pink Heritage (Worn Pink Core + Purani Basti Aging Ladder)**:
  - 75% warm mineral base: weathered Jaipur pink (`faded_jaipur`, `dusty_rose`, `jaipur_pink`), peeling pink plaster exposing lime mortar (`peeling_pink`, `peeling_ochre`), chuna cream (`chuna_white`, `warm_ivory`), and Aravalli buff / Karauli red sandstone (`aravalli_buff`, `dholpur_pink`, `karauli_red`).
  - 15% weathered structural neutrals: aged teak, Kota stone, rusted iron, dusty sun-worn asphalt (`dusty_dry`, `sun_bleached`).
  - ≤10% jewel accents: blue-green / indigo doors (`indigo_wash`, `shekhawati_indigo`, `painted_teal`), marigold garlands (`peak_bloom`), vermilion shrine niches, and striped bazaar awnings.
- **Brahmapuri Stone-Carver Quarter (`c11_9` & `c11_10` lanes):** Traditional Jaipur *murtikars* and sculptors working Makrana marble and sandstone — expressed through marble work counters (`market.shop.counter.marble.a`), white marble chip piles (`vegetation.pebble.white_marble_chips`), stone slab stacks (`street.bench.stone.slab.*`), marble temple mandirs/pillars on display, and dusty studio thresholds.
- **Lived-in Heritage (Anti-Museum Rule):** Pair 300-year-old haveli facades and carved upper-floor jharokhas with everyday Jaipur life — bamboo clotheslines (`rooftop.life.clothesline.*`), parked Activa/Chetak scooters and CNG autos leaning against weathered walls, chai tapris, tulsi planters, power drops, and hand-painted shop signage.

## 2. Chunk Breakdown & Coverage Plan (1,692 Procedural Buildings)

| Chunk | Bounds (m) | Elev (m) | Bldgs | Roads (samples) | Character & Focus |
|---|---|---|---|---|---|
| `c10_8` | `[0..400, -800..-400]` | 59.7–194.9 | 34 | 13 (69) | **Hero West:** Gaitor west courtyards (`b32`, `b33`), priests' quarters, dharamshala, foothill shrine cluster, Nahargarh rocky slopes |
| `c11_8` | `[400..800, -800..-400]` | 42.5–170.6 | 36 | 20 (182) | **Hero East:** Gaitor main courtyard (`b34`, `b35`), pipal avenue, marigold sellers, gatehouse interior, New Rambah Rd entry, Garh Ganesh spur (`b29`) |
| `c10_9` | `[0..400, -400..0]` | 57.6–208.3 | 129 | 4 (14) | **Foothill Terraces:** Steep Nahargarh east slope mohallas (`NE` & `SE` clusters), rubble retaining walls, winding slope lane |
| `c10_10` | `[0..400, 0..400]` | 44.2–169.9 | 458 | 34 (272) | **Ghati Road & West Brahmapuri:** New Rambah Rd descent toward Chandpol (`z20`), hillside residential lanes, corner temples & chai stalls |
| `c11_9` | `[400..800, -400..0]` | 44.1–68.3 | 555 | 120 (639) | **Brahmapuri Core & Stone-Carver Quarter:** Brahmpuri Rd + New Rambah Rd, marble sculptors' lanes, jharokha havelis, blue-green doors |
| `c11_10` | `[400..800, 0..400]` | 42.6–57.8 | 480 | 103 (617) | **South Brahmapuri & Tanaji Marg:** Brahmpuri Rd, New Rambah Rd, Tanaji Marg (Shivaji Nagar), north-bank transition to Chandpol (`z20`) & Subhash Chowk (`z16`) |

## 3. Border Stitching Plan
- **North (`z = -800`, `z11` Kishan Bagh & Brahmapuri West):** 2 road points on `c11_8` north edge — continue road segments to within 2 m of `z = -800`.
- **East (`x = 800`, `z12` Man Sagar South & Shastri Nagar / `z16` Bani Park & Subhash Chowk):** Road crossings on `c11_8` (1), `c11_9` (16), `c11_10` (6) — terminate road segments within 2 m of `x = 800`.
- **South (`z = 400`, `z20` Chandpole & West Walled City):** Road crossings on `c10_10` (8) and `c11_10` (9) — stitch ghati road, Brahmpuri Road, and New Rambah Road cleanly within 2 m of `z = 400`.
- **West (`x = 0`, `z10`/`z14` Nahargarh Fort & Jhotwara):** Steep Aravalli ridge wall with 0 road crossings; natural rocky scrub & foothill vegetation edge.
