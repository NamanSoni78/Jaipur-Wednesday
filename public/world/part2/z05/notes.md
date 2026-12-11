# Z05 Research & Grounding Notes — Eastern Hills & Agra Road Wilds

## 1. Real-World Geography & Location

Zone **Z05** (`rect: [17, 3, 19, 9]`, world `x ∈ [2800, 4000] m`, `z ∈ [-2800, 0] m`, 21 chunks of 400 m × 400 m) spans Jaipur's eastern Aravalli escarpment and flanking valleys directly east of Man Sagar Lake, Jal Mahal, and the Old City's Surajpol / Galta Gate edge (approx. `26.952°–26.975° N`, `75.838°–75.855° E`).

Elevation swings nearly 200 m across the zone:
- **Northern Valley Floor (`c18_3`, `c19_3`, `c19_4`)**: `5.6 m – 34.5 m` relative elevation — the **Jaisinghpura Khor** valley plain along **Jamwa Ramgarh Road (SH-55)** northeast of Ramgarh Mod.
- **Central Aravalli Ridge — Amagarh Leopard Reserve (`c17_5–c17_6`, `c18_4–c18_7`, `c19_5–c19_7`)**: rugged quartzite ridges climbing from `31 m` up to **`198.1 m`** relative elevation.
- **Southern Foothills & Galtaji / Agra Road Approach (`c17_7–c17_9`, `c18_8–c18_9`, `c19_8–c19_9`)**: steep western foothills (`40–137 m`) cradling dense eastern basti lanes, rising eastward to `185 m` along the **Shree Mata Vaishno Devi** hill shrine ridge above Galtaji and the Agra Road (NH-21) corridor.

## 2. Named Real Roads in Chunk Data (`rd` Ground Truth)

1. **Jamwa Ramgarh Road (SH-55)** (`c17_4`, `c17_5`, `c18_3`, `c18_4`, `c19_3`; `cl=1` trunk highway, 16 m nominal width):
   - Cuts northeast out of Jaipur past Ramgarh Mod / Man Sagar Lake through the northern foothill pass into **Jaisinghpura Khor** (Parwat Colony, Ganesh Bazar, Ragaro Ka Mohalla).
   - **Highway & Agra-belt craft**: divided 4-lane carriageway with concrete median where wide, overhead highway gantry (`signage.reg.traffic.gantry.a`), highway dhabas & chai tapris (inspired by local Jamwa Ramgarh / Agra Road stops like Pandit Ji Tea Stall, Shree Ram Tea Shop, Pali Ji Ka Dhaba), truck lay-bys, tyre puncture shops (`signage.shop.tyre.a`, `market.service.tire.stack.a`), weighbridge/dharamkanta (`market.service.weighbridge.house.a`), petrol pump forecourt with fuel tanker, and marble/stone-cutting yards with stacked slabs on edge.
2. **Amagarh Leopard Reserve Trail** (`c18_6`, `c19_6`, `c19_7`; `cl=7/8/9` service/track/trail):
   - India's 2nd designated leopard conservation reserve (1,524 ha, opened May 2022), home to 16–20 resident leopards, sambar, nilgai, and 250+ bird species.
   - Dusty laterite/gravel safari jeep tracks winding across rocky Aravalli outcrops, framed by dry deciduous neem, kikar/babool scrub, dead snags, Rajasthan Forest Department check-posts, and weathered Rajput-era hill rampart/bastion remnants (Amagarh Fort & Raghunath Fort ridge context).
3. **Shree Mata Vaishno Devi Trail** (`c18_8`, `c19_8`, `c19_9`) & **Way To Temple** (`c18_9`, `c19_9`):
   - Pilgrimage paths climbing from the eastern foothill villages (`c18_8`, 63 buildings) up to the hilltop Mata Vaishno Devi / Ambamata temple complex (`c19_9`) overlooking the Galtaji & Agra Road valley.
   - Characterized by stepped stone approaches, garland/prasad carts at the trailhead, saffron dhwaja flags, red-sandstone & chuna-white chhatri/shrine pavilions, and valley-floor village compounds with open/covered stone wells, handpumps, sacred peepal trees, and a quiet shamshan (cremation ground) pavilion on the valley margin.

## 3. Neighborhood & Architectural Character (Theme Bible Alignment)

Per `fleet/reports/part1-w22-THEME.md`, Z05 blends **District 5 (Aravalli Forts & Scrub)**, **District 4 (Industrial & Highway Perimeter)**, and **District 2 (Bazaar Spines)** along the road corridors:
- **75% Warm Mineral Base**: Aravalli buff/quartzite stone rubble (`#c7b08e`), weathered chuna cream (`#ece5d5`), faded Jaipur salmon/pink plaster (`#deb1ab` / `#df8b9b`), raw RCC (`#96928b`), and sun-worn dusty asphalt (`#5e5d5b`).
- **15% Structural Neutrals**: kiln-red exposed brick (`#a34c3a`), corrugated GI tin overhangs (`#aeb4b9`), oxidized rust iron (`#8f4421`), aged teak shutters (`#6b482e`).
- **<= 10% Jewel Accents**: vermilion/saffron temple flags & shrine domes, indigo/teal painted doors, marigold garlands, faded blue/yellow commercial flex boards.
- **132 kV Power Corridor**: Jaipur's real 220/132 kV Jaisinghpura Khor GSS feeds a high-voltage lattice pylon corridor (`power_infra.pole.lattice.132kv.a`) sweeping along the eastern foothill ridge margin (`c17_5 → c18_5 → c18_6 → c18_7 → c18_8`), stepping down via 11 kV PCC poles and distribution transformers into the valley settlements.

## 4. Border Stitching Plan (SPEC §8)

- **North (`z = -2800`, `z04` Amber & Northeast Ridge Wilds)**: `c17_3`, `c18_3`, `c19_3` — Jamwa Ramgarh Road and Jaisinghpura Khor northern lanes continue cleanly within 2 m of `z = -2800`.
- **West (`x = 2800`, `z08` Jal Mahal, `z12` Man Sagar South, `z16` Bani Park/Subhash Chowk)**: `c17_3`–`c17_9` — Jamwa Ramgarh Road (`c17_4`) and dense eastern foothill streets (`c17_7`, `c17_8`, `c17_9`) terminate within 2 m of `x = 2800` aligned to exact `rd` centerlines.
- **South (`z = 0`, `z17` Galtaji South & Agra Road)**: `c17_9`, `c18_9`, `c19_9` — southern basti streets (`c17_9`) and `Way To Temple` (`c18_9`, `c19_9`) terminate within 2 m of `z = 0`.
- **East (`x = 4000`, world edge)**: `c19_3`–`c19_9` — Jamwa Ramgarh Road continues to `x = 4000` toward Jamwa Ramgarh; ridge trails fade naturally at the eastern escarpment.
