# Zone Z17 Research Notes — Galtaji South & Agra Road

## 1. Geographic Grounding & Real Coordinates
- **Zone ID:** `z17` (`rect: [17, 10, 19, 12]`, 9 chunks × 400 m = 1.2 km × 1.2 km)
- **World bounds:** `x ∈ [2800, 4000]`, `z ∈ [0, 1200]`
- **Real Jaipur coordinates:** ~`26.9178° N – 26.9318° N`, `75.8414° E – 75.8570° E` (centered near `26.9248° N, 75.8492° E`), immediately east of the Walled City's **Surajpole / Galta Gate** fringe and climbing up the western flank of the **Aravalli Galta Hills** toward **Galtaji Temple (Galta Dham / Monkey Temple)** and **Surya Mandir (Sun Temple)**.
- **Elevation relief:** Dramatic west-to-east rise from ~`49 m` relative elevation along the western urban floor (`c17_10`, `c17_11`, `c17_12`) to `158 m` along the eastern Aravalli ridge (`c18_10`, `c19_10`, `c19_11`, `c19_12`).

## 2. Real Roads & Street Character (from Chunk Data + Field Research)
- **Jamwa Ramgarh Road (SH-55 / Trunk corridor):** Explicitly named in chunk `rd` polylines across `c17_10` (8 segs), `c17_11` (8 segs), `c17_12` (5 segs), `c18_12` (10 segs), and `c19_12` (3 segs). Busy arterial spine carrying RSRTC buses, shared tempos/Vikram autos, pilgrims, and goods trucks between **Galta Gate / Surajpole**, **Transport Nagar**, and the **Agra Road / Ghat Ki Guni** corridor.
- **Agra Road & Ghat Ki Guni Connector (`c17_12`, `c18_12`, `c19_12`):** City-end fabric of Agra Road — lined with budget pilgrim lodges (*dharamshalas* and guest houses for Galtaji visitors), bus-ticket & money-transfer kiosks, dhabas, auto-repair workshops, and prasad/garland shops.
- **Galtaji South Valley Approach (`c19_12` + `c18_12` east + `c19_11` south):** Climbing from `75 m` to `140.6 m` along residential and pedestrian (`cl=9`) approach paths toward the Galtaji gorge and Surya Mandir ridge trail:
  - **Stone & concrete pilgrim steps** (`heritage.temple.jagati.steps.*`, `stairs_balconies.stairs.concrete.plinth_090`, `stairs_balconies.stairs.marble.checker_plinth_060`) bridging steep valley grade.
  - **Monkey-guard railings & anti-climb coping** (real feature of the Galtaji approach to deter dense rhesus macaque troops patrolling the parapets): close-spaced bar railings (`stairs_balconies.railings.grill.childproof_bars_200`, `stairs_balconies.railings.grill.belly_peti_200`), roadside steel kerb railings (`roads.side.bridge_kerb_railing_5m`), and curved anti-climb iron spikes (`walls_gates.coping.iron_spikes.curved_anti_climb_2m`).
  - **Pilgrim vendor stalls:** Lac bangle carts (`market.cart.bangle.a/b`), roasted peanut & chana jor garam carts (`market.cart.peanut.chana.a`), marigold/rose phool-mala carts (`market.cart.flower.garland.a`), chai tapris (`market.cart.chai.tapri.a/b`), and jalebi/kachori/bhajiya stalls.

## 3. Real Neighborhoods & Mohallas Inside Z17
1. **Galta Gate & Rishi Galav Nagar (`c17_10`, `c18_10` west):** Dense pilgrim-lodge and residential fabric right outside Galta Gate Thana. 2–3 storey plastered and faded-pink buildings with ground-floor rolling shutters, budget hotel/dharamshala entrances, chai tapris, and bus-booking boards.
2. **Goverdhan Puri & Lal Dungri (`c17_11`, `c18_11`):** High-density east Jaipur residential mohallas (2–3 floors, flat chhats with mumties and laundry lines, weathered pink/chuna/ochre plaster alternating with exposed kiln-red brick and mixed-patch repairs) bordering Automobile Nagar / repair workshops along Jamwa Ramgarh Road frontage.
3. **Surya Nagar & Mandi Khatikan Fringe (`c17_12`, `c18_12`):** Mixed bazaar, workshop, and pilgrim-lodge corridor where Jamwa Ramgarh Road meets the Agra Road / Transport Nagar approach. Features auto-stands, RSRTC bus bays, dhabas, mechanics/tyre workshops, and pilgrim dharamshalas with visible interiors.
4. **Aravalli Galta Foothills & Ridge (`c18_10` east, `c19_10`, `c19_11`, `c19_12` upper):** Steep rocky hillside (`81–158 m`) clothed in semi-arid Aravalli kikar/babool, wild scrub, angular quartzite boulders, and hilltop ashram/shrine compounds overlooking the valley.

## 4. Theme Bible Palette & Material Discipline (`part1-w22-THEME.md`)
- **District rule:** *Bazaar + Pilgrim-Lodge Strip* transitioning to *Industrial/Workshop* along arterial pockets and *Aravalli Foothills* on the eastern ridge.
- **75% Warm Mineral Base:** Faded Jaipur Pink (`pink_weathered`, `pink_peeling`), chuna lime cream (`lime_white`), Dholpur/Aravalli sandstone (`sandstone_ashlar`, `stone_rubble`), dusty worn asphalt (`dusty_dry`, `sun_bleached`).
- **15% Structural Neutrals:** Exposed kiln-red brick (`brick_red`), raw RCC (`precast_rcc`), aged teak doors, rusted iron shutters, Kota stone footpaths.
- **<= 10% Jewel Accents:** Marigold garlands & awnings, bazaar teal/indigo painted doors, striped shamianas, vermilion shrine niches.
- **Night Contrast:** 3000K warm cobra streetlamps (`lights.post.cobra.led3k.*`) on plaster facades paired with 6500K cool fluorescent/LED tubes (`lights.post.cobra.led65k.*`, `signage.biz.open.led.a`) at open lodge counters, bus-ticket kiosks, and workshops.

## 5. Neighbor Zone Border Stitching (SPEC §8)
- **North (`z05`, `z = 0`):** Jamwa Ramgarh Road and residential lanes crossing `z = 0` in `c17_10` and `c18_10` terminate road modules within `2 m` of `z = 0`.
- **West (`z16`, `x = 2800`):** Urban mohalla lanes and Jamwa Ramgarh Road feeders crossing `x = 2800` in `c17_10`, `c17_11`, `c17_12` stitch cleanly to `x = 2800`.
- **South (`z22` / `z25`, `z = 1200`):** Jamwa Ramgarh Road / Agra Road arterial and Galtaji approach paths crossing `z = 1200` in `c17_12`, `c18_12`, `c19_12` terminate within `2 m` of `z = 1200`.
