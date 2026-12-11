# Z04 Research Notes — Amber & Northeast Ridge Wilds

> **Zone:** `z04` (`rect: [14, 0, 19, 2]`, X: 1600..4000 m, Z: -4000..-2800 m, 18 chunks × 400 m)
> **Coverage base:** 1,016 procedural buildings across 18 chunks (heaviest in `c19_2`: 329, `c19_0`: 262, `c19_1`: 145, `c14_1`: 81, `c18_2`: 60, `c14_2`: 59)
> **Landmarks:** Kanak Vrindavan Garden (`c14_1`, world `1678.6, -3366.5`), Nahargarh Biological Park (`c15_0`, world `2162.4, -3995.0`)
> **Neighbors:** `z03` Jaigarh Fort Crown (west, X=1600), `z08` Jal Mahal & Man Sagar Lake (south-west, Z=-2800 at i=14..16), `z05` Eastern Hills & Agra Road Wilds (south-east, Z=-2800 at i=17..19), `z07` Khazana Valley & Lake North (SW corner at `c13_3`)

---

## 1. Real-World Road Network (from chunk `rd` ground truth)

Inspecting all 18 procedural chunk files (`public/world/chunks/c14_0..c19_2.json.gz`) reveals four named real-world Jaipur arteries plus foothill tracks and village lanes:

1. **Amer Road (`c14_0`)** — The historic northern approach through Kanak Ghati pass connecting Jaipur's Jorawar Singh Gate & Man Sagar Lake northward toward Amer Fort and Jaigarh. Flanked by Aravalli hill slopes (34.6–120.2 m elevation), sandstone retaining walls, tourist craft shops, heritage lamp posts, and foothill scrub.
2. **Lake Road / Lake Road Jal Mahal, Jaipur (`c14_2`, connecting to `c14_1` & `c15_2`)** — The northern Man Sagar Lake embankment and promenade ("Jal Mahal Ki Paal") running along the water's north shore (26.0–33.3 m elevation). Lined with sandstone balustrades, handicraft stalls, lakeside tea/snack kiosks, small shrines (like the roadside Hanuman shrines along the paal), and parked tourist autos/rickshaws. Stitches directly south into `z08` (`c14_3`, `c15_3`, `c16_3`).
3. **Jamwa Ramgarh Road / State Highway 55 (`c19_0`, `c19_1`, `c19_2`, feeding `c18_2`)** — The busy northeast highway corridor out of Jaipur toward Jamwa Ramgarh Dam and Aandhi (famous for Aravalli marble/stone quarries). Carries 736 of Z04's 1,016 buildings plus 60 in `c18_2`: peri-urban foothill villages, stone/marble cutting yards, highway dhabas, auto/tractor repair workshops, cement-block and red-brick homes, lime-washed compounds, and roadside Hanuman/Shiva shrines. Elevation sits low on the eastern valley floor (0.5–33.9 m) with an eastern hillock rising to 71.1 m in `c19_1`.
4. **Foothill & Quarry Tracks (`c15_1`, `c15_2`, `c16_1`, `c16_2`, `c18_0`)** — Narrow single-lane unpaved/patched roads hugging the Aravalli hill-toe, linking Man Sagar Lake's northeast embankment to abandoned stone quarries, forest guard posts, and small agricultural compounds.

---

## 2. Landmark Research & Architectural Grounding

### A. Kanak Vrindavan Garden (`c14_1`, center `1678.6, -3366.5`)
- **History:** Commissioned ~275 years ago by Maharaja Sawai Jai Singh II in the lush valley at the foothills of Nahargarh, named after Maharani Kanakde and the sacred Vrindavan of Lord Krishna. Houses the **Shri Govind Deoji Parisar** Krishna temple complex.
- **Architectural Layout:** Formal 18th-century **Mughal-Rajput terraced Charbagh garden** divided into **eight geometric sections** (parterres) framed by sandstone water channels, trimmed hedges, and flowering beds.
  - **Central Axis & Parikrama Fountain:** Carved Makrana marble/sandstone central lotus fountain (`heritage.water.fountain.lotus.a`) set in a formal paved terrace with symmetrical water channels (`heritage.water.kund.*`).
  - **Chhatri Pavilions & Baradaris:** Octagonal and square carved chhatris (`heritage.chhatri.baradari.a`, `heritage.chhatri.dome8.a`, `heritage.chhatri.garden.a`, `heritage.chhatri.jali.oct.a`) in `buff_sandstone`, `makrana_white`, and `jaipur_pink` anchoring terrace corners and axial viewpoints.
  - **Govind Deoji Temple Parisar:** Raised jagati plinth (`heritage.temple.jagati.*`), garbhagriha doorway, ribbed/smooth dome, deep stambh, brass bell frame, and carved cusped arches (`heritage.arch.cusped.*`) with mirror/jali bays (`heritage.haveli.facade.mirror.a`).
  - **Garden Vegetation:** Formal geometric avenues of amaltas, neem, arjuna, manicured hedges (`vegetation.hedge.*`), palace sandstone marigold/hibiscus/rose flowerbeds (`vegetation.flowerbed.palace_sandstone_*`), and heritage park lanterns (`lights.post.heritage.park.a`, `lights.post.heritage.chhatri.a`).
  - **Perimeter & Approach:** Sandstone ashlar garden walls, arched pol entry gate, tourist parking bay with autos/e-rickshaws, and small Amer Road refreshment/handicraft kiosks outside the gate.

### B. Nahargarh Biological Park (`c15_0`, center `2162.4, -3995.0`)
- **History & Character:** Spanning 720 hectares of rugged Aravalli foothills (inaugurated 2016, replacing the old Ram Niwas Zoo cages with open naturalistic enclosures). Home to Asiatic lions, Bengal tigers, leopards, sloth bears, spotted deer, hyenas, and 220+ bird species.
- **Craft Rule (from brief):** *Do NOT build zoo cages* — suggest large open-air enclosures through **forest edges, perimeter chainlink/barbed-wire/stone fencing, ranger tracks, eco-signage, viewing decks, and e-rickshaw/safari drop-off points**.
- **Architectural & Landscape Vocabulary:**
  - **Park Entry & Ranger Post:** Aravalli stone-rubble/sandstone gate pillars, ticket/waiting shelter (`street.shelter.waitingshed.*`), parked electric safari e-rickshaws (`vehicles.erickshaw.*`), park direction/info boards (`signage.*`), and wooden/stone park benches.
  - **Enclosure Suggestion:** Natural Aravalli ridge terrain (37–101 m) lined with `walls_gates.fence.chainlink_mesh.*` (pvc_green / galvanized_silver) and `walls_gates.wall.stone_rubble.*` low dry-stone retaining borders, punctuated by `vegetation.rock.boulder_large_aravalli` / `boulder_crag_3m`, fallen logs, and dense dry-deciduous Aravalli canopy (`vegetation.tree.kikar.*`, `neem.*`, `peepal.*`, `sheesham.*`, `arjuna.*`, `vegetation.bush.ber_thorny`, `lantana`, `agave`).

### C. Aravalli Northeast Ridge & Stone Quarries (`c16_0..c17_2`, `c15_1`, `c18_0`, `c18_1`)
- **Geography:** Steep rocky quartzite/sandstone Aravalli spine climbing up to **163.3 m** (`c16_0`, `c17_0`) before plunging to the eastern Jamwa Ramgarh valley floor (`4.5 m` in `c18_0..c18_2`).
- **Character:** Dry, sun-baked Aravalli ochre/buff crags, old quarry benches scarred with angular boulders and rubble piles (`vegetation.rock.boulder_crag_3m`, `boulder_split_pair`, `rubble_pile`), sparse kikar/thorny ber/agave scrub, occasional abandoned stone-rubble boundary walls or hilltop watch-chhatri ruins, and JCB/tipper/tractor quarry-edge props where tracks meet the foothill yards (`c16_1`, `c18_0`).

### D. Jamwa Ramgarh Road Peri-Urban Villages & Foothill Settlements (`c18_2`, `c19_0`, `c19_1`, `c19_2`)
- **Character:** Transition from Aravalli foothill scrub into active northeast Jaipur peri-urban villages and State Highway 55 ribbon development.
- **Building Mix (following Theme Bible Districts 4 & 5 + Village vernacular):**
  - **Highway Frontage (Jamwa Ramgarh Road):** Roadside dhabas with bamboo/tarp awnings & charpai/bench seating, marble/stone stockyards with precast RCC/brick walls and parked Tata Ace / tractors / trucks, auto-repair & puncture shops, tea stalls, signage boards, and 2200K sodium streetlamps.
  - **Village Mohallas (inner lanes of `c19_0`, `c19_1`, `c19_2`, `c18_2`):** 1–3 storey modest Rajasthani village/peri-urban houses composed from varied `walls_gates.wall.*` (lime_white, brick_red, brick_painted, pink_weathered, pink_peeling, stone_rubble, mixed_patch) with wooden/iron doors, AC/cooler windows, rooftop water tanks/parapets, neem/peepal shade trees, and small neighbourhood chabutra shrines.

---

## 3. Theme Bible Palette & Weathering Application for Z04

- **Primary Base (75%):** Aravalli Buff Sandstone (`#c7b08e`), Weathered Jaipur Pink (`#deb1ab` / `#df8b9b`), Lime/Chuna White (`#ece5d5`), Raw RCC & Kiln Brick (`#96928b`, `#a34c3a`), Dusty Sun-Worn Asphalt (`#5e5d5b`).
- **Secondary Neutrals (15%):** Kota Stone, Aged Teak, Stone Rubble, Oxidized Iron, Laterite Red Earth (`#a34e35`).
- **Accents (≤10%):** Marigold flowerbeds & garlands at Kanak Vrindavan, dusty olive neem/kikar canopy (`#4b6339` — never neon), faded blue/maroon shop awnings & signage on Jamwa Ramgarh Road.
- **Dust & Aging:** Heavy Aravalli ochre dust (`dusty_dry`, `sun_bleached`, `weathered`, `aravalli_ochre`) across quarries, ridge, and highway; cleaner `buff_sandstone` and `makrana_white` reserved for Kanak Vrindavan's restored royal terraces.

---

## 4. Zone Subdivision Plan (Chunk Clusters for Subagents)

1. **Cluster A — Kanak Vrindavan & Amer/Lake Road Corridor (`c14_0`, `c14_1`, `c14_2`)** — 165 bldgs, 21 roads. Hero Mughal-Rajput terraced garden + Amer Road & Lake Road heritage corridor.
2. **Cluster B — Nahargarh Biological Park & North-Central Ridge (`c15_0`, `c15_1`, `c15_2`, `c16_0`, `c16_1`, `c16_2`)** — 45 bldgs, 4 roads. Hero Biological Park + Aravalli wild ridge + Man Sagar north embankment.
3. **Cluster C — Eastern Aravalli Quarries & Foothill Valley (`c17_0`, `c17_1`, `c17_2`, `c18_0`, `c18_1`, `c18_2`)** — 70 bldgs, 15 roads. Scarred limestone/sandstone quarry ridge + dense foothill thorn forest + `c18_2` peri-urban village edge.
4. **Cluster D — Jamwa Ramgarh Road North & Mid Corridor (`c19_0`, `c19_1`)** — 407 bldgs, 90 roads. SH-55 highway dhabas, stone yards, foothill hillock, and village mohallas.
5. **Cluster E — Jamwa Ramgarh Road Southeast Hub (`c19_2`)** — 329 bldgs, 84 roads. Densest peri-urban settlement in Z04, active bazaar lanes, shrines, and southern border stitch into `z05` (`c19_3`).
