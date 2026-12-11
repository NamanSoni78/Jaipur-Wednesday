# Zone Z15 Dossier — Gaitor Chhatris & North Bank (1:1 GTA-6 Craft Upgrade)

Every placement in Zone `z15` (`c10_8`, `c10_9`, `c10_10`, `c11_8`, `c11_9`, `c11_10`) is an intentional architectural, road-engineering, or street-life decision grounded in `public/world/part2/z15/notes.md`, `docs/PART2-WORLD-SPEC.md`, and `fleet/reports/part1-w22-THEME.md`.

## Architectural & Urban Design Principles (Upgrade Pass)
- **True 3D Multi-Bay, Multi-Storey Buildings (2F–3F):** Every building footprint (`1,692 / 1,692`) is composed from ground-floor 4-wall perimeter shells, stacked 2nd/3rd-floor walls (`G3a is_declared_stack`, `G3b sits_on`), carved Shekhawati-indigo/antique-teak doors, upper-floor carved sandstone *jharokhas* and cusped Rajasthani arches, and lived-in rooftop terraces (clotheslines, sandstone *chhatri* mumties, 1000L RCC water tanks, tulsi pots, and DTH dishes).
- **Continuous Zero-Gap Road Network (`1,793 / 1,793` road samples):** Real corridors (`New Rambah Road`, `Brahmpuri Road`, `Tanaji Marg`, `Mangala Road` / Pipal Avenue, and Brahmapuri stone-carver *gallis*) are laid at `5.0 m` module spacing with Kota sandstone infill on tight bends, eliminating all 5m gaps and stitching cleanly to neighbor zones `z11`, `z12`, `z16`, and `z20`.
- **Heritage Without Museum-Staleness:** Around the 6 existing Gaitor Ki Chhatriyan hero GLBs (`Great Chhatri`, `Chhatri A–E`), ashlar sandstone compound walls, a cusped entry gate, Makrana marble benches, Pipal Avenue, marigold flower-seller carts, priests' quarters with visible marble mandirs, and Garh Ganesh ridge-spur temple shikhara frame the monument while Activa/Chetak scooters, CNG autos, chai tapris, and overhead power drops anchor daily Jaipur life.
- **Brahmapuri *Murtikar* Stone-Carver Quarter:** Along `Brahmpuri Road` and `New Rambah Road` in `c11_9` and `c11_10`, outdoor marble display counters, white Makrana marble chip piles, cargo autos, striped bazaar awnings, and corner Hanuman-Shiva shrines establish the living sculptor quarter.

## Chunk Placement Summary
| Chunk | Placements | Buildings Covered | Road Samples Covered | Primary Character |
| --- | ---: | ---: | ---: | --- |
| `c10_8` | 504 | 34 | 11 | Gaitor West Courtyards, Priests' Quarter & Nahargarh Foothill |
| `c10_9` | 1,560 | 129 | 4 | Nahargarh Eastern Foothill Escarpment & Upper Terrace Cottages |
| `c10_10` | 4,328 | 458 | 34 | New Rambah Road West Foothill Strip & North Bank Transition |
| `c11_8` | 838 | 36 | 17 | Gaitor Main Courtyard, Pipal Avenue, Marigold Gate & Garh Ganesh Spur |
| `c11_9` | 6,555 | 555 | 111 | Brahmapuri Core, New Rambah Road & Brahmapuri Road Murtikar Quarter |
| `c11_10` | 6,136 | 480 | 101 | Brahmapuri South Fabric, Tanaji Marg & Chandpole Ghati Approach |

## Per-Chunk Architectural & Placement Reasoning
### Chunk `c10_8` (504 placements)
- **Category Mix:** `walls_gates` (323), `roads` (97), `rooftop` (27), `doors` (26), `vegetation` (13), `heritage` (4), `lights` (4), `street` (3), `vehicles` (2), `decor` (1)
  - `roads.footpath.kota_1_5x5m` at `[393.16, 62.76, -489.65]` (`rd0`): Gaitor priests' quarter stone lane continuous module 1 along rd0
  - `roads.footpath.kota_1_5x5m` at `[386.26, 63.85, -512.5]` (`rd1`): Gaitor priests' quarter stone lane continuous module 1 along rd1
  - `roads.footpath.kota_1_5x5m` at `[377.42, 63.6, -524.97]` (`rd2`): Gaitor priests' quarter stone lane continuous module 1 along rd2
  - `roads.footpath.kota_1_5x5m` at `[379.21, 63.7, -492.84]` (`rd3`): Gaitor priests' quarter stone lane continuous module 1 along rd3
  - `roads.footpath.kota_2x5m` at `[387.01, 61.12, -446.8]` (`rd4`): Gaitor west courtyard sandstone walkway continuous module 1 along rd4
  - `roads.footpath.kota_2x5m` at `[400.0, 61.9, -481.79]` (`rd5`): Gaitor west courtyard sandstone walkway continuous module 1 along rd5
  - `roads.footpath.kota_2x5m` at `[400.0, 60.09, -425.2]` (`rd7`): Gaitor west courtyard sandstone walkway continuous module 1 along rd7
  - `roads.footpath.kota_1_5x5m` at `[370.2, 64.14, -497.23]` (`rd8`): Gaitor priests' quarter stone lane continuous module 2 along rd8
  - `roads.footpath.kota_2x2m` at `[357.12, 63.96, -494.86]` (`rd9`): Kota stone infill closing bend along Gaitor priests' quarter stone lane rd9
  - `roads.footpath.kota_2x5m` at `[400.0, 60.13, -418.71]` (`rd11`): Gaitor west courtyard sandstone walkway continuous module 1 along rd11
  - `roads.seg.1l_5m_plain` at `[400.0, 67.77, -530.16]` (`rd12`): Nahargarh eastern foothill winding road continuous module 1 along rd12
  - `walls_gates.wall.stone_rubble.h220_w3` at `[135.96, 86.71, -792.86]` (`b0`): Aravalli rubble-stone foothill dwelling (front facade, 2F) for footprint b0
  - `walls_gates.wall.lime_white.h220_w3` at `[227.82, 76.93, -696.45]` (`b1`): Chuna-lime whitewashed caretaker house (front facade, 2F) for footprint b1
  - `walls_gates.wall.pink_peeling.h250_w3` at `[231.25, 77.76, -701.13]` (`b2`): 25-year peeling-plaster Brahmapuri foothill residence (rear courtyard wall, 3F) for footprint b2
  - `walls_gates.wall.stone_rubble.h220_w3` at `[222.51, 80.09, -709.3]` (`b3`): Aravalli rubble-stone foothill dwelling (front facade, 2F) for footprint b3
  - `walls_gates.wall.lime_white.h220_w3` at `[226.11, 82.09, -715.35]` (`b4`): Chuna-lime whitewashed caretaker house (front facade, 3F) for footprint b4
  - `walls_gates.wall.pink_peeling.h250_w3` at `[340.17, 84.77, -720.87]` (`b5`): 25-year peeling-plaster Brahmapuri foothill residence (front facade, 2F) for footprint b5
  - `walls_gates.wall.stone_rubble.h220_w3` at `[341.84, 82.0, -705.91]` (`b6`): Aravalli rubble-stone foothill dwelling (front facade, 2F) for footprint b6
  - `walls_gates.wall.lime_white.h220_w3` at `[348.1, 87.81, -726.34]` (`b7`): Chuna-lime whitewashed caretaker house (front facade, 3F) for footprint b7
  - `walls_gates.wall.pink_peeling.h250_w3` at `[370.26, 84.01, -692.02]` (`b8`): 25-year peeling-plaster Brahmapuri foothill residence (front facade, 3F) for footprint b8
  - `walls_gates.wall.stone_rubble.h220_w3` at `[366.43, 83.0, -690.89]` (`b9`): Aravalli rubble-stone foothill dwelling (rear courtyard wall, 2F) for footprint b9
  - `walls_gates.wall.lime_white.h220_w3` at `[349.62, 81.53, -698.76]` (`b10`): Chuna-lime whitewashed caretaker house (front facade, 3F) for footprint b10
  - `walls_gates.wall.pink_weathered.h250_w3` at `[398.73, 66.59, -525.16]` (`b11`): Gaitor priests' quarter weathered Jaipur-pink haveli (rear courtyard wall, 2F) for footprint b11
  - `walls_gates.wall.sandstone_ashlar.h250_w3` at `[384.66, 65.55, -537.5]` (`b12`): Gaitor dharamshala sandstone arcade (rear courtyard wall, 2F) for footprint b12
  - `heritage.temple.shrine.small.a` at `[380.95, 65.08, -540.65]` (`b13`): Foothill Shiva-Ganesh neighborhood temple shrine on the priests' lane (b13)
  - `walls_gates.wall.pink_weathered.h250_w3` at `[369.56, 63.5, -512.96]` (`b14`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 2F) for footprint b14
  - `walls_gates.wall.pink_weathered.h250_w3` at `[374.96, 63.83, -507.72]` (`b15`): Gaitor priests' quarter weathered Jaipur-pink haveli (west side wall, 3F) for footprint b15
  - `walls_gates.wall.pink_weathered.h250_w3` at `[377.28, 63.3, -479.13]` (`b16`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 3F) for footprint b16
  - `heritage.arch.cusped.single.a` at `[379.5, 61.7, -445.0]` (`new`): Cusped sandstone archway linking Gaitor west courtyard to Chhatri D terrace
  - `heritage.chhatri.garden.bench.a` at `[377.5, 62.02, -412.0]` (`new`): Makrana-marble memorial garden bench pavilion in Gaitor west court
  - `street.bench.stone.slab.a` at `[381.0, 61.52, -426.5]` (`new`): Dholpur sandstone reflection bench facing Sawai Jai Singh II's cenotaph
  - `street.bench.stone.slab.d` at `[385.5, 61.84, -457.5]` (`new`): Buff-sandstone bench in the shaded north-west Chhatri D courtyard
  - `vegetation.flowerbed.marigold_2m` at `[383.0, 61.54, -411.0]` (`new`): Marigold offering bed beside the west Gaitor walkway
  - `vegetation.tulsi.jaipur_sandstone_hero` at `[387.5, 61.88, -461.0]` (`new`): Sacred sandstone tulsi planter maintained by Gaitor priests
  - `lights.post.heritage.chhatri.a` at `[378.5, 61.7, -430.0]` (`new`): Heritage chhatri lamp post illuminating the west Gaitor path

### Chunk `c11_8` (838 placements)
- **Category Mix:** `walls_gates` (467), `roads` (292), `doors` (20), `rooftop` (16), `vegetation` (15), `heritage` (6), `lights` (6), `market` (4), `soft_cloth` (3), `street` (3)
  - `roads.footpath.kota_2x5m` at `[400.0, 62.94, -494.03]` (`rd0`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 1 along rd0
  - `roads.footpath.kota_1_5x5m` at `[510.75, 75.52, -444.01]` (`rd1`): Garh Ganesh ridge sandstone trail continuous module 1 along rd1
  - `roads.footpath.kota_1_5x5m` at `[461.47, 56.66, -400.0]` (`rd2`): Garh Ganesh ridge sandstone trail continuous module 1 along rd2
  - `roads.footpath.kota_2x5m` at `[404.13, 60.53, -457.62]` (`rd4`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 2 along rd4
  - `roads.footpath.kota_2x5m` at `[419.02, 58.75, -408.9]` (`rd6`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 1 along rd6
  - `roads.footpath.kota_2x5m` at `[402.5, 59.62, -405.21]` (`rd7`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 2 along rd7
  - `roads.footpath.kota_2x5m` at `[427.88, 57.94, -403.97]` (`rd8`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 1 along rd8
  - `roads.footpath.kota_2x5m` at `[415.74, 58.39, -400.0]` (`rd9`): Gaitor Ki Chhatriyan main courtyard walkway continuous module 1 along rd9
  - `roads.seg.service_5m_5m` at `[461.69, 57.4, -409.41]` (`rd11`): Mangala Road / Gaitor Pipal Avenue continuous module 3 along rd11
  - `roads.seg.2l_7m_5m_dashed` at `[800.0, 43.36, -464.15]` (`rd12`): New Rambah Road 2-lane arterial continuous module 1 along rd12
  - `roads.seg.walled_4m_5m` at `[780.55, 44.93, -400.0]` (`rd13`): Krishna Nagar / Bada Akhada connector lane continuous module 1 along rd13
  - `roads.footpath.kota_1_5x5m` at `[488.01, 144.22, -726.94]` (`rd14`): Garh Ganesh ridge sandstone trail continuous module 2 along rd14
  - `roads.footpath.kota_1_5x5m` at `[521.15, 155.06, -710.76]` (`rd15`): Garh Ganesh ridge sandstone trail continuous module 2 along rd15
  - `roads.seg.2l_7m_5m_dashed` at `[740.37, 45.69, -453.6]` (`rd16`): New Rambah Road 2-lane arterial continuous module 1 along rd16
  - `roads.seg.2l_7m_5m_dashed` at `[764.05, 44.66, -457.79]` (`rd17`): New Rambah Road 2-lane arterial continuous module 2 along rd17
  - `roads.seg.walled_4m_5m` at `[756.12, 44.79, -400.0]` (`rd18`): Krishna Nagar / Bada Akhada connector lane continuous module 1 along rd18
  - `roads.footpath.kota_1_5x5m` at `[551.2, 159.57, -716.64]` (`rd19`): Garh Ganesh ridge sandstone trail continuous module 2 along rd19
  - `walls_gates.wall.sandstone_ashlar.h250_w3` at `[404.66, 63.15, -495.42]` (`b0`): Gaitor dharamshala sandstone arcade (rear courtyard wall, 2F) for footprint b0
  - `walls_gates.wall.pink_weathered.h250_w3` at `[429.28, 58.36, -412.89]` (`b1`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 4F) for footprint b1
  - `walls_gates.wall.pink_weathered.h250_w3` at `[434.01, 58.8, -431.14]` (`b2`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 3F) for footprint b2
  - `walls_gates.wall.lime_white.h220_w3` at `[435.2, 58.6, -424.45]` (`b3`): Chuna-lime whitewashed caretaker house (front facade, 2F) for footprint b3
  - `walls_gates.wall.pink_weathered.h250_w3` at `[451.15, 57.46, -413.74]` (`b4`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 3F) for footprint b4
  - `walls_gates.wall.pink_fresh.h250_w3` at `[727.99, 45.94, -446.06]` (`b5`): Brahmapuri Jaipur-pink commercial shop-house (front facade, 4F) for footprint b5
  - `walls_gates.wall.precast_rcc.h250_w3` at `[721.88, 45.89, -432.58]` (`b6`): Multi-storey New Rambah Road stone & marble showroom (front facade, 5F) for footprint b6
  - `walls_gates.wall.sandstone_ashlar.h250_w3` at `[724.11, 45.74, -429.33]` (`b7`): Gaitor dharamshala sandstone arcade (front facade, 3F) for footprint b7
  - `walls_gates.wall.pink_peeling.h250_w3` at `[732.92, 45.09, -418.13]` (`b8`): 25-year peeling-plaster Brahmapuri foothill residence (rear courtyard wall, 2F) for footprint b8
  - `walls_gates.wall.lime_white.h220_w3` at `[724.36, 45.61, -419.67]` (`b9`): Chuna-lime whitewashed caretaker house (front facade, 3F) for footprint b9
  - `walls_gates.wall.pink_weathered.h250_w3` at `[706.86, 47.53, -422.44]` (`b10`): Gaitor priests' quarter weathered Jaipur-pink haveli (front facade, 2F) for footprint b10
  - `heritage.fort.gate.frame.b` at `[425.0, 58.19, -405.5]` (`new`): Royal Gaitor arched Jaipur-pink entry gate onto the main cenotaph court
  - `walls_gates.wall.pink_weathered.h220_w3` at `[411.57, 59.03, -405.75]` (`new`): South Gaitor compound wall framing the approach to Chhatri C
  - `heritage.temple.deep.stambh.b` at `[404.0, 59.89, -412.5]` (`new`): Makrana marble lamp pillar beside Sawai Jai Singh II's Great Chhatri
  - `heritage.chhatri.lantern.hang.a` at `[423.5, 58.45, -408.5]` (`new`): Brass heritage lantern inside the Gaitor entry gate
  - `street.bench.stone.slab.b` at `[422.5, 59.09, -424.0]` (`new`): Kota-stone reflection bench facing Sawai Jai Singh II's dome
  - `street.bench.stone.slab.c` at `[404.0, 59.99, -444.0]` (`new`): Chuna-stone courtyard bench between Great Chhatri and north terrace
  - `market.shop.counter.marble.a` at `[435.5, 57.59, -404.5]` (`new`): Gaitor ticket & donation marble counter inside gatehouse b1

### Chunk `c11_9` (6,555 placements)
- **Category Mix:** `walls_gates` (4762), `roads` (855), `rooftop` (469), `doors` (349), `lights` (88), `market` (12), `vehicles` (12), `vegetation` (3), `soft_cloth` (3), `street` (2)
  - `roads.footpath.kota_2x5m` at `[590.52, 50.13, -56.93]` (`rd0`): Brahmapuri stone-carver galli continuous module 1 along rd0
  - `roads.footpath.kota_1_5x5m` at `[569.29, 51.88, -135.69]` (`rd1`): Brahmapuri stone-carver galli continuous module 1 along rd1
  - `roads.footpath.kota_2x5m` at `[585.33, 50.06, -90.4]` (`rd2`): Brahmapuri stone-carver galli continuous module 1 along rd2
  - `roads.footpath.kota_1_5x5m` at `[586.1, 50.0, -85.46]` (`rd3`): Brahmapuri stone-carver galli continuous module 2 along rd3
  - `roads.footpath.kota_2x5m` at `[570.16, 51.68, -130.77]` (`rd4`): Brahmapuri stone-carver galli continuous module 2 along rd4
  - `roads.footpath.kota_1_5x5m` at `[561.3, 50.34, -50.68]` (`rd5`): Brahmapuri stone-carver galli continuous module 1 along rd5
  - `roads.footpath.kota_2x5m` at `[572.98, 50.45, -86.54]` (`rd6`): Brahmapuri stone-carver galli continuous module 2 along rd6
  - `roads.seg.2l_7m_5m_dashed` at `[519.07, 54.75, -240.3]` (`rd7`): New Rambah Road arterial continuous module 1 along rd7
  - `roads.footpath.kota_2x2m` at `[509.07, 54.89, -240.08]` (`rd8`): Kota stone infill closing bend along Brahmapuri stone-carver galli rd8
  - `roads.footpath.kota_1_5x5m` at `[504.94, 54.72, -295.66]` (`rd9`): Brahmapuri stone-carver galli continuous module 1 along rd9
  - `roads.footpath.kota_2x5m` at `[437.9, 56.73, -377.61]` (`rd10`): Brahmapuri stone-carver galli continuous module 1 along rd10
  - `roads.footpath.kota_1_5x5m` at `[453.65, 57.01, -331.43]` (`rd11`): Brahmapuri stone-carver galli continuous module 1 along rd11
  - `roads.footpath.kota_2x5m` at `[440.82, 56.69, -363.2]` (`rd12`): Brahmapuri stone-carver galli continuous module 1 along rd12
  - `roads.footpath.kota_2x2m` at `[451.87, 56.57, -395.08]` (`rd13`): Kota stone infill closing bend along Brahmapuri stone-carver galli rd13
  - `roads.seg.service_5m_5m` at `[470.42, 57.26, -336.05]` (`rd14`): Brahmapuri mohalla connector lane continuous module 2 along rd14
  - `roads.footpath.kota_1_5x5m` at `[577.46, 52.85, -205.87]` (`rd15`): Brahmapuri stone-carver galli continuous module 1 along rd15
  - `roads.seg.2l_7m_5m_dashed` at `[619.89, 50.5, -96.13]` (`rd16`): Brahmpuri Road arterial continuous module 1 along rd16
  - `roads.footpath.kota_1_5x5m` at `[608.43, 51.35, -140.7]` (`rd17`): Brahmapuri stone-carver galli continuous module 2 along rd17
  - `roads.seg.2l_7m_5m_dashed` at `[623.97, 50.01, -59.3]` (`rd18`): Brahmpuri Road arterial continuous module 1 along rd18
  - `roads.footpath.kota_1_5x5m` at `[587.46, 52.12, -143.05]` (`rd19`): Brahmapuri stone-carver galli continuous module 2 along rd19
  - `roads.footpath.kota_2x5m` at `[572.51, 53.19, -205.18]` (`rd20`): Brahmapuri stone-carver galli continuous module 2 along rd20
  - `roads.footpath.kota_1_5x5m` at `[559.82, 53.93, -208.46]` (`rd21`): Brahmapuri stone-carver galli continuous module 2 along rd21
  - `roads.seg.2l_7m_5m_dashed` at `[563.05, 54.15, -258.97]` (`rd22`): New Rambah Road arterial continuous module 2 along rd22
  - `roads.footpath.kota_1_5x5m` at `[555.89, 53.85, -202.87]` (`rd23`): Brahmapuri stone-carver galli continuous module 2 along rd23
  - `roads.seg.service_5m_5m` at `[562.44, 52.31, -173.66]` (`rd24`): Brahmapuri mohalla connector lane continuous module 1 along rd24
  - `roads.footpath.kota_1_5x5m` at `[583.29, 52.04, -137.48]` (`rd25`): Brahmapuri stone-carver galli continuous module 2 along rd25
  - `roads.footpath.kota_2x2m` at `[563.33, 52.27, -168.74]` (`rd26`): Kota stone infill closing bend along Brahmapuri stone-carver galli rd26
  - `roads.footpath.kota_2x2m` at `[614.53, 50.58, -94.89]` (`rd27`): Kota stone infill closing bend along Brahmapuri stone-carver galli rd27
  - `market.shop.counter.marble.a` at `[594.32, 50.14, -54.43]` (`new`): Murtikar marble idol & slab display counter near rd0 (Brahmapuri lane)
  - `vegetation.pebble.white_marble_chips` at `[589.13, 50.04, -87.9]` (`new`): White Makrana marble carving chips outside stone-carver workshop near rd3 (Brahmapuri lane)
  - `vehicles.scooter.activa.dusty.a` at `[581.55, 50.06, -85.53]` (`new`): Dusty Activa scooter parked against weathered haveli wall near rd6 (Brahmapuri lane)
  - `vehicles.scooter.chetak.rusty.a` at `[509.16, 54.48, -292.74]` (`new`): Vintage Chetak scooter leaning beside Brahmapuri stone lane near rd9 (Brahmapuri lane)
  - `vehicles.auto.cng.dusty.a` at `[445.22, 56.6, -360.7]` (`new`): Jaipur green-yellow CNG auto-rickshaw along arterial corridor near rd12 (Brahmapuri lane)
  - `vehicles.auto.cargo.open.a` at `[581.26, 52.56, -203.37]` (`new`): Open cargo auto loading carved marble slabs near rd15 (Brahmapuri lane)
  - `market.cart.chai.tapri.a` at `[629.77, 49.83, -56.8]` (`new`): Morning chai tapri serving stone carvers and commuters near rd18 (Brahmpuri Road)

### Chunk `c11_10` (6,136 placements)
- **Category Mix:** `walls_gates` (4378), `roads` (882), `rooftop` (438), `doors` (326), `lights` (82), `vehicles` (10), `market` (8), `vegetation` (5), `signage` (2), `street` (2)
  - `roads.footpath.kota_2x5m` at `[400.0, 49.8, 262.28]` (`rd0`): Brahmapuri stone-carver galli continuous module 1 along rd0
  - `roads.seg.2l_7m_5m_dashed` at `[414.7, 56.62, 86.06]` (`rd1`): New Rambah Road arterial continuous module 1 along rd1
  - `roads.footpath.kota_2x5m` at `[415.09, 52.62, 179.18]` (`rd2`): Brahmapuri stone-carver galli continuous module 1 along rd2
  - `roads.seg.walled_4m_5m` at `[447.0, 49.49, 242.99]` (`rd3`): Brahmapuri mohalla connector lane continuous module 1 along rd3
  - `roads.seg.service_5m_5m` at `[416.46, 55.39, 139.84]` (`rd4`): Brahmapuri mohalla connector lane continuous module 1 along rd4
  - `roads.footpath.kota_2x2m` at `[451.88, 49.49, 240.52]` (`rd5`): Kota stone infill closing bend along Brahmapuri mohalla connector lane rd5
  - `roads.footpath.kota_2x5m` at `[420.57, 56.26, 5.44]` (`rd6`): Brahmapuri stone-carver galli continuous module 1 along rd6
  - `roads.seg.2l_7m_5m_dashed` at `[420.3, 56.31, 10.43]` (`rd7`): New Rambah Road arterial continuous module 2 along rd7
  - `roads.seg.service_5m_5m` at `[419.24, 56.15, 88.16]` (`rd8`): Brahmapuri mohalla connector lane continuous module 2 along rd8
  - `roads.footpath.kota_1_5x5m` at `[441.66, 50.91, 169.5]` (`rd9`): Brahmapuri stone-carver galli continuous module 2 along rd9
  - `roads.seg.service_5m_5m` at `[472.81, 45.22, 334.09]` (`rd10`): Brahmapuri mohalla connector lane continuous module 1 along rd10
  - `roads.footpath.kota_1_5x5m` at `[518.63, 45.49, 376.32]` (`rd11`): Brahmapuri stone-carver galli continuous module 1 along rd11
  - `roads.footpath.kota_2x5m` at `[581.4, 45.07, 331.66]` (`rd12`): Brahmapuri stone-carver galli continuous module 1 along rd12
  - `roads.seg.walled_4m_5m` at `[570.24, 44.77, 284.91]` (`rd13`): Brahmapuri mohalla connector lane continuous module 1 along rd13
  - `roads.footpath.kota_2x5m` at `[476.78, 47.92, 239.71]` (`rd14`): Brahmapuri stone-carver galli continuous module 1 along rd14
  - `roads.footpath.kota_1_5x5m` at `[521.3, 45.24, 400.0]` (`rd15`): Brahmapuri stone-carver galli continuous module 1 along rd15
  - `roads.footpath.kota_2x5m` at `[477.15, 45.42, 378.61]` (`rd16`): Brahmapuri stone-carver galli continuous module 1 along rd16
  - `roads.footpath.kota_1_5x5m` at `[431.79, 48.73, 257.62]` (`rd17`): Brahmapuri stone-carver galli continuous module 2 along rd17
  - `roads.footpath.kota_2x5m` at `[476.66, 45.32, 373.63]` (`rd18`): Brahmapuri stone-carver galli continuous module 2 along rd18
  - `roads.footpath.kota_1_5x5m` at `[478.05, 46.01, 400.0]` (`rd19`): Brahmapuri stone-carver galli continuous module 1 along rd19
  - `roads.footpath.kota_2x2m` at `[427.89, 47.95, 286.36]` (`rd20`): Kota stone infill closing bend along Brahmapuri stone-carver galli rd20
  - `roads.footpath.kota_2x2m` at `[431.36, 48.02, 279.19]` (`rd21`): Kota stone infill closing bend along Brahmapuri mohalla connector lane rd21
  - `roads.footpath.kota_2x5m` at `[421.37, 47.81, 295.4]` (`rd22`): Brahmapuri stone-carver galli continuous module 1 along rd22
  - `roads.seg.walled_4m_5m` at `[411.98, 48.03, 400.0]` (`rd23`): Brahmapuri mohalla connector lane continuous module 1 along rd23
  - `roads.seg.service_5m_5m` at `[400.0, 47.86, 297.31]` (`rd24`): Brahmapuri mohalla connector lane continuous module 1 along rd24
  - `roads.footpath.kota_1_5x5m` at `[563.73, 46.02, 400.0]` (`rd25`): Brahmapuri stone-carver galli continuous module 1 along rd25
  - `roads.seg.service_5m_5m` at `[517.72, 47.06, 272.44]` (`rd26`): Brahmapuri mohalla connector lane continuous module 2 along rd26
  - `roads.footpath.kota_1_5x5m` at `[565.78, 45.08, 369.75]` (`rd27`): Brahmapuri stone-carver galli continuous module 2 along rd27
  - `market.shop.counter.marble.a` at `[404.65, 49.31, 265.63]` (`new`): Murtikar marble idol & slab display counter near rd0 (Brahmapuri lane)
  - `vegetation.pebble.white_marble_chips` at `[450.8, 49.18, 245.49]` (`new`): White Makrana marble carving chips outside stone-carver workshop near rd3 (Brahmapuri lane)
  - `vehicles.scooter.activa.dusty.a` at `[425.57, 55.98, 7.94]` (`new`): Dusty Activa scooter parked against weathered haveli wall near rd6 (Brahmapuri lane)
  - `vehicles.scooter.chetak.rusty.a` at `[442.13, 50.92, 171.83]` (`new`): Vintage Chetak scooter leaning beside Brahmapuri stone lane near rd9 (Brahmapuri lane)
  - `vehicles.auto.cng.dusty.a` at `[585.2, 45.27, 334.16]` (`new`): Jaipur green-yellow CNG auto-rickshaw along arterial corridor near rd12 (Brahmapuri lane)
  - `vehicles.auto.cargo.open.a` at `[525.1, 45.41, 402.5]` (`new`): Open cargo auto loading carved marble slabs near rd15 (Brahmapuri lane)
  - `market.cart.chai.tapri.a` at `[480.95, 45.5, 381.11]` (`new`): Morning chai tapri serving stone carvers and commuters near rd18 (Brahmapuri lane)

## Subagent Dossier — `c10_9`
# Chunk Dossier — `c10_9` (Nahargarh Foothill Terraces, Zone Z15)

- **Bounds:** `x ∈ [0, 400] m`, `z ∈ [-400, 0] m` · **Elevation:** `57.6–208.3 m` (steep Aravalli / Nahargarh eastern escarpment dropping into west Brahmapuri)
- **Ground Truth:** `129` procedural building footprints (`69` two-storey, `60` three-storey; `b0..b128`), `4` foothill lanes (`rd0..rd3`, `14` G4 samples)
- **Upgrade Pass Totals:** **`1,569` placements** · **Building Coverage:** `100.0% (129/129)` (min `3`, median `11`, max `15` composed parts per building) · **Road Coverage:** `100% (14/14)` · **QA Gate (`tools/part2/qa_zones.py`):** `0` errors (`G0/G1/G2/G3a/G3b/G3c/G3d/G4`), `0` warnings (`G6a/G6b/G6c`)

---

## 1. Architectural & Topographic Character

Chunk `c10_9` forms the dramatic vertical wall between the rocky western Nahargarh ridge (`x < 260 m`, rising above `140–208 m`) and the tight residential terraces of west Brahmapuri along the eastern seam (`x ∈ [300, 400] m`, `58–85 m`). Rather than treating foothill houses as flat single-panel facades, this upgrade pass composes all `129` footprints as multi-part 3D stepped terrace structures anchored to the real heightfield:

- **Elevation-driven material stratification:** Upper-slope houses (`elev ≥ 85 m`, climbing the Aravalli quartzite ledges) prioritize `stone_rubble` (`139` bays: `aravalli_buff`, `grey_quartzite`, `warm_ochre_stone`) and `sandstone_ashlar` (`88` bays: `jodhpur_buff`, `dholpur_pink`, `karauli_red`) on their ground-floor retaining plinths, stepping up into `lime_white` (`103` bays) and `pink_weathered` (`109` bays) upper storeys. Lower-slope mohallas (`elev < 85 m`, NE cluster `z ∈ [-350, -200]` and SE ghati cluster `z ∈ [-100, 0]`) blend `pink_weathered`, `pink_peeling` (`85`), `brick_painted` (`115`), `brick_red` (`121`), `pink_fresh` (`131`), and `mixed_patch` (`86`) following the Walled-City Pink Heritage aging ladder.
- **True 2F and 3F volumetric stacking (`977` total wall bays):** Ground-floor perimeter enclosures (`525` bays in L-shape, U-shape, and 3–4 sided plans aligned to each footprint's real `W × D` and `rotY`) support `342` stacked 2nd-floor bays (`is_declared_stack` and `sits_on` registered cleanly to 1F wall tops) and `110` stepped-back 3rd-floor terrace walls on the `60` three-storey footprints, giving the foothill mohallas an authentic stepped Jaipur roofline from both Brahmapuri below and Nahargarh Fort above.
- **Thresholds, 2F projections, and lived-in rooftops:**
  - **`109` ground-floor doors** (`87` carved teak/sheesham/indigo haveli panels via `doors.panel.carved.*` + `22` weathered painted flush doors via `doors.flush.painted.*`) offset cleanly along each main facade's outward normal (`0.30–0.70 m`) with zero AABB overlap.
  - **`103` upper-floor 2F openings** (`95` arched Rajasthani/Mughal/cusped windows via `windows.arch.*` + `8` projecting bazaar and haveli jharokhas via `stairs_balconies.jharokhas.*`) seated on the 1F wall top (`sits_on` valid) without clipping 2F masonry.
  - **`172` rooftop terrace fixtures** seated atop the upper walls: `103` bamboo/t-post clotheslines and sacred tulsi planters (`rooftop.life.*`), `26` elevated 500 L / 1000 L water tank stands (`rooftop.tank.stand.*`), `22` stair-head mumties (`rooftop.structure.mumty.*`), and `21` lived-in terrace bundles (`rooftop.bundle.*`).

---

## 2. Continuous Foothill Road Network (`45` placements, `rd0..rd3`)

All four procedural slope lanes are laid continuously at `~5.4 m` carriageway steps using `roads.seg.1l_5m_plain` (`10`), `roads.seg.service_5m_5m` (`6`), and `roads.seg.walled_4m_5m` (`4`), bridged on tight switchback curves by `roads.footpath.kota_2x2m` infill (`18`) and flanked along longer climbs (`rd0`, `rd2`) by `roads.footpath.kota_1_5x5m` shoulders (`7`):

- **`rd0` (SE foothill ghati switchback, `36.1 m`, `z ∈ [-18.6, 0.0]`):** Enters cleanly from `c10_10` at `(386.0, 0.0)` without colliding with `c10_10`'s border segment, curves northwest past the SE mohalla (`b1..b5`, `b48`) with `kota_2x2m` bend infill and uphill/downhill Kota shoulders, and terminates at the upper terrace steps (`elev 64.6 m`).
- **`rd1` (NE upper terrace spur, `7.2 m`, `z ≈ -320`):** Connects west from `c11_9`'s `(400.0, -319.1)` approach into the tight NE residential pocket.
- **`rd2` (NE foothill slope approach, `38.7 m`, `z ∈ [-348.7, -339.4]`):** Climbs steadily from `(400.0, -348.7)` (`elev 60.6 m`, meeting `c11_9`) up to `(362.5, -339.4)` (`elev 70.3 m`) with continuous carriageway modules and flanking Kota footpath strips.
- **`rd3` (East mohalla entry spur, `8.0 m`, `z ≈ -63.5`):** Links `c11_9` at `(400.0, -63.1)` into the southern foothill residential cluster.

---

## 3. Dense Foothill Life & Micro-Storytelling (`163` `src="new"` placements)

- **Aravalli Slope Ecology (`116` vegetation placements):** `62` native trees (`vegetation.tree.kikar.*`, `neem.*`, `peepal.*`, `amaltas.young`, `jamun.young`) and `34` dry thorny scrub bushes (`ber_thorny`, `thorny_scrub`, `lantana.*`, `dry_winter`) anchor the steep uninhabited western escarpment (`x ∈ [15, 295]`) and tuck into mohalla clearings, complemented by `20` magenta/crimson/coral `vegetation.bougainvillea.*` wall drapes spilling beside weathered compound masonry.
- **Lived-In Mohalla Mobility & Street Social Nodes (`32` placements):** `22` parked resident Activa/Chetak/Vespa scooters and gents/ladies/milk-delivery bicycles tucked beside lower-terrace facades (`elev < 82 m`); `5` roadside and hillside devta/Hanuman shrines (`heritage.temple.shrine.small.a/b`, `wallniche.a`) marking the `rd0` switchback, `rd1`/`rd2`/`rd3` entries, and an upper ridge overlook trail (`295, -270`); `4` sandstone, Kota, and teak resting benches; and `1` morning chai tapri (`market.cart.chai.tapri.a`) at the lower `rd0` entry.
- **Foothill Utilities & Night Lighting (`15` placements):** `11` sodium and heritage streetlights (`lights.post.sodium.*`, `heritage.lantern.hex.a`, `solar.rural.a`) illuminating the four lanes and stepped mohalla walkways, paired with `4` overhead wood-heritage/PCC power drops and feeder pillars (`power_infra.*`).

---

## 4. Border Stitching & QA Verification

- **East seam (`x = 400 m` → `c11_9`) & South seam (`z = 0 m` → `c10_10`):** Every road and building placement near the chunk borders was collision-checked against all sibling chunks in `z15`, yielding `0` cross-chunk `G3a` overlaps while keeping `rd0..rd3` continuous across borders.
- **West (`x = 0 m`) & North (`z = -400 m` → `c10_8`):** Uninhabited Aravalli ridge escarpment transitions organically with native kikar/neem trees and thorny scrub.
- **Validation (`tools/part2/qa_zones.py`):** `0` `G0/G1/G2/G3a/G3b/G3c/G3d/G4` errors and `0` `G6a/G6b/G6c` warnings across all `1,569` placements in `c10_9`.

## Subagent Dossier — `c10_10`
# Z15 Chunk Dossier — `c10_10` (Chandpol Ghati Road & West Brahmapuri)

**Zone:** `z15` — Gaitor Chhatris & North Bank  
**Chunk Bounds:** `x ∈ [0..400] m`, `z ∈ [0..400] m` · **Terrain Elevation:** `44.2–169.9 m`  
**Upgrade Pass:** GTA-6 1:1 Multi-Part Composed 3D Streetscape  
**Total Placements:** `4,328` · **Building Coverage:** `100.0%` (`458 / 458`, `455` multi-part) · **Road Coverage (G4):** `100.0%` (`272 / 272` samples) · **QA Gate:** `0 errors`, `0 warnings`

---

## 1. Geographic & Architectural Character

Chunk `c10_10` captures the dramatic escarpment-to-mohalla hinge where the rocky eastern flank of the **Nahargarh / Aravalli ridge** drops down into the historic **West Brahmapuri / Purani Basti** residential fabric and channels traffic south toward **Chandpol Gate (`z20`)**:

- **New Rambah Road Commercial Corridor (`rd31 → rd19 → rd14 → rd13 → rd3`, `cl=4`, `w=8.5 m`):** Flanked by 67 commercial-residential plots built up to 3 storeys (`1F + 2F + 3F`) in weathered Jaipur pink, peeling lime plaster, chuna cream, and Dholpur/Karauli sandstone ashlar. Ground floors alternate carved/painted wooden portals and rolling shutters with **31 open street-level shopfronts** exposing marble/teak/steel counters, Godrej steel almirahs, painted chairs, and shop mandirs beneath **27 striped bazaar awnings and commercial signboards**.
- **West Brahmapuri Mohalla Core (`elev < 64 m`):** Dense 2–3 storey residential lanes (`rd5, rd6, rd8–rd12, rd15, rd16, rd18, rd21–rd25, rd27, rd29, rd30, rd33`) composed from multi-bay perimeter masonry, carved haveli facade panels (`heritage.haveli.facade.panel.a/b`), indigo/teal/teak entry doors, upper-floor jharokhas, cusped arched windows, and dentil/sandstone chajjas, topped with lived-in rooftop mumties, Syntex water tank stands, bamboo/T-post clotheslines, and tulsi pots.
- **Chandpol Ghati & Foothill Slopes (`elev ≥ 64 m`, `rd0, rd1, rd2, rd17, rd26, rd28, rd32`):** Steep winding hillside lanes descending past Aravalli `stone_rubble` and `sandstone_ashlar` terraced homes, peeling plaster walls draped in Jaipur-magenta bougainvillea, thorny kikar scrub, and roadside Hanuman/Shiva corner shrines.

---

## 2. Placement Breakdown (4,328 Total)

| Layer | Count | Composition & Key Assets |
|---|---:|---|
| **Continuous Roads (`rd0..rd33`)** | **406** | `roads.seg.2l_7m_5m_dashed` (New Rambah Road), `roads.seg.service_5m_5m` (West Brahmapuri collectors), `roads.seg.walled_4m_5m` (Chandpol ghati & inner alleys), plus `roads.footpath.kota_2x2m` infill on tight bends and junctions. |
| **Multi-Part Buildings (`b0..b457`)** | **3,620** | `458 / 458` footprints covered (`455` multi-part, `99.3%`): perimeter 1F wall bays + `693` stacked 2F walls + `225` stacked 3F walls (`is_declared_stack` / `sits_on`), `303` street-level doors & shutters, `404` 2F jharokhas/arched windows/chajjas, `27` striped bazaar awnings & shop signs, `61` visible shop interior counters/props, and `272` rooftop mumties/water tanks/clotheslines/tulsi pots. |
| **Ghati Street Life (`new`, `tr*`, `sl*`)** | **302** | `70` neem/peepal/kikar trees, `34` bougainvillea drapes/climbers, `46` parked Activa/Chetak/Vespa scooters, `20` CNG auto-rickshaws, `24` chai tapris/paan/garland/chaat carts, `14` corner shrines with marigold beds, `24` JVVNL overhead power drops & feeder pillars, `46` 2200K sodium & 3000K cobra streetlights, and `20` gali utility/nali micro-details. |

---

## 3. Border Stitching & Neighbor Clearance

- **South Border (`z = 400`, meeting `z20` Chandpol & West Walled City):** All 8 south-crossing roads (`rd0` at `x=101.5`, `rd1` at `116.7`, `rd2` at `154.5`, `rd3` New Rambah Road at `188.6`, `rd12` at `226.6`, `rd10` at `263.3`, `rd8` at `326.9`, `rd4` at `348.7`) stitch cleanly within `1.0–1.5 m` of `z = 400` along their exit tangents with zero AABB overlaps.
- **East Border (`x = 400`, meeting `c11_10`):** `rd31` (New Rambah Road at `z=123.0`), `rd30` (`z=262.3`), `rd33` (`z=297.3`), and `rd32` (`z=4.4`) align seamlessly with `c11_10` with zero cross-chunk AABB collisions.
- **North Border (`z = 0`, meeting `c10_9`):** Foothill lane `rd32` (`x=386.0`) connects cleanly into `c10_9`'s `rd0` without overlap.

---

## 4. QA Validation Summary (`tools/part2/qa_zones.py`)

- **G0 Schema:** `0 errors`, `0 warnings`
- **G1 Catalog-only:** `0 errors` (100% verified refs & variant names)
- **G2 Coverage:** `100.0%` (`458 / 458` footprints covered, `0` demolitions)
- **G3 Physical (a/b/c/d):** `0` AABB overlaps (`is_declared_stack` + `sits_on` verified across all 2F/3F walls, upper-floor jharokhas/windows, signs, and rooftops), `0` floating/buried items, `0` scale/bounds violations
- **G4 Roads:** `100.0%` (`272 / 272` canonical 10 m polyline samples within 8 m)
- **G6 Handmade Heuristics:** `0 warnings` (0 G6a uniform repetition clusters, 0 G6b variant runs, 0 G6c grid-snap flags)
