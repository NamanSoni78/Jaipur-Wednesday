# Z08 — Jal Mahal & Man Sagar Lake: Research & Canvas Notes

## 1. Real-World Research (Jaipur 1:1 Grounding)

### Landmarks & Urban History
- **Jal Mahal (Water Palace):** Originally built c. 1699 as a royal duck-hunting lodge and expanded in the mid-18th century (Sawai Jai Singh II / Maharaja Madho Singh I). Built in local pink and red sandstone with lime-surkhi mortar waterproofing, it stands 5 storeys tall in Man Sagar Lake — the lower 4 storeys are submerged when the lake is at full capacity (4.5 m depth), leaving the top terrace, Chameli Bagh (courtyard garden with arched passages), and four octagonal corner *chhatris* + central *baradari* pavilion visible above the water. Closed to public boat entry; viewed from the west/southwest lakeside promenade.
- **Man Sagar Lake:** Artificial 300-acre (121 ha) lake created c. 1610 by Raja Man Singh I damming the Dravyavati (Darbhawati) River between the Nahargarh/Khilagarh and Amagarh hills. Eastward sits the Man Sagar Dam; westward runs the Jaipur–Amer tourist corridor (**Amer Road**).
- **Lakefront Promenade & Restoration:** JDA + KGK Group restoration (2005+) dredged ~500,000 m³ of silt, diverted Brahmpuri & Nagtalai drains into treatment wetlands, and built a **1 km red-sandstone lakefront promenade** along Amer Road with stepped ghats, viewing platforms, heritage chhatri-topped streetlights, and an evening bazaar/vendor row (chai tapris, roasted bhutta carts, kulfi/chaat stalls, binocular-wallahs at sunset points, paid parking bays).
- **East & South Bank (c15_4, c16_4):** Houses the historic **Char-Bagh / Kiari Bagh** axis on the south-east shore, the Man Sagar Dam embankment, outfall drains/culverts, and Aravalli foothill scrub bordering **Kagdiwara / Jaisinghpura Khor**.

### Real Road Names in Chunk Data (`rd`)
- **Amer Road** (`Amer Road` / `Amer Road , JAIPUR`, width 11.0 m, class 3): Main 4-lane/divided arterial running north–south along the western shoreline of Man Sagar Lake in `c14_4` (and continuing north along `c14_3` and south into `z12`).
- **Lakeside Promenade & Service Lanes** (widths 3.5–5.0 m, classes 6, 8, 9):
  - `c14_4` east/south shore footpaths and Amer Road spur lanes (`rd[0..9, 12]`).
  - `c15_4` `rd[1]` (84-vertex winding shoreline promenade/jogging track along the south-east bank), `rd[2], rd[4], rd[5]` (the geometric Char-Bagh / Kiari Bagh garden path axes), `rd[0], rd[3]` (southern access roads).
  - `c16_4` `rd[0], rd[1]` (east-bank dam access & foothills track).
  - `c14_3` `rd[0]` & `c16_3` `rd[0]` (border-crossing tracks).

---

## 2. Canvas Summary (6 Chunks, 68 Procedural Buildings)

- **Lake water level:** `26.44 m` across `c14_3`, `c14_4`, `c15_3`, `c15_4`.
- **`c14_3` (29 buildings, 1 road, 11 trees):** West shore arterial edge (`x=1602..1639`, `z=-2785..-2407`). Contains 12 roadside shop/haveli buildings (`b0..b11`) and 17 stepped red-sandstone promenade/ghat terrace walls (`b12..b28`, 2.0–3.0 m tall) facing the open lake.
- **`c14_4` (28 buildings, 14 roads, 186 trees, 10 street lights):** Hero chunk! Contains **Jal Mahal (`b12`)** at `(1974.9, 32.12, -2305.1)` (`30×46 m` island), **Amer Road** (`rd[6, 10, 11, 13]`), 15 stepped sandstone promenade/ghat walls (`b13..b27`), and 12 west/southwest shore buildings (`b0..b11`) including heritage havelis, viewing kiosks, and parking/restroom facilities.
- **`c15_3` (0 buildings, 0 roads, 0 trees):** Pure open Man Sagar Lake water (`26.44 m` level). No placements needed on open water; shoreline reeds/debris stay on the banks in `c14_3`/`c14_4`/`c15_4`.
- **`c15_4` (6 buildings, 6 roads, 57 trees):** South-east lakefront promenade (`rd[1]`), **Char-Bagh / Kiari Bagh** garden axis (`rd[2, 4, 5]`), outfall drains, and 6 park/pavilion/service buildings (`b0..b5`).
- **`c16_3` (0 buildings, 1 road, 227 trees):** Aravalli east-bank wilds & short border road `rd[0]` at NE corner (`x≈2799, z≈-2799`).
- **`c16_4` (5 buildings, 2 roads, 319 trees):** East-bank dam/foothills road (`rd[0, 1]`) and 5 east-bank structures (`b0..b4`, including `b1` 53.5×29.4 m lakeside compound).

---

## 3. Palette & Craft Plan (Theme Bible — District 5: Aravalli Forts & Lake + Waterfront)

- **Jal Mahal Palace:** `red_sandstone` / `buff_sandstone` / `jaipur_pink` / `makrana_white` variants on `heritage.water.jalmahal.*` bays, corner chhatris, balustrades, and piers; central Chameli Bagh with `heritage.chhatri.baradari.a`, `heritage.water.fountain.lotus.a`, rose gardens, and `lights.post.heritage.jalmahal.a` night illumination.
- **West Promenade (Amer Road):** Red sandstone stepped ghats (`heritage.water.ghat.*`), Kota stone footpath pavers (`roads.footpath.kota_*`), Jaipur bridge parapets, `lights.post.heritage.chhatri.a`, viewing platforms, evening sunset vendor row (chai tapri, bhutta cart, chaat/coconut carts, binocular tripods, stone benches), and parked autos/tour buses/scooters in the parking pocket.
- **Waterfront Edge:** **Zero buildings between shore road and water except ghats + Jal Mahal.** Reeds (`vegetation.reed.river_reeds`, `sarkanda_green`, `sarkanda_dry`) at corners, culvert outfalls (`roads.surf.drain_culvert_outfall`, `roads.side.culvert_box_mouth`) with floating lake debris/hyacinth mats, and moored wooden rowboats at the boat ghats.
- **East & South Bank:** Char-Bagh garden chhatris, lotus fountain, hedges, neem/kikar/peepal/palm tree clusters, and weathered cream/sandstone park pavilions.
