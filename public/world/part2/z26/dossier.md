# Zone Z26 Dossier — Ajmer Road & Science Park (Bani Park West, Sindhi Colony & Jhotwara/Sawai Jai Singh Corridor)

> Grounded in `public/world/part2/z26/notes.md`, OSM/Overture chunk geometry (`c0_14..c4_16`), and the GTA-6 Theme Bible (`fleet/reports/part1-w22-THEME.md`).

## Research & Border Stitching Summary
- **Real Road Network Grounding**: Verified all 25 named OSM roads across the 15 chunks — Sawai Jai Singh Highway (13 segs), Bhaskar Marg (10), Ram Mandir Road/Rd (17), Kali Das Marg (9), Indra Colony (8), Durga Marg (8), Kabir Marg (8), Tulsi Marg (6), Basant Marg (6), Devi Marg (5), Waterworks Road (4), Ghiya Marg (4), Bihari Marg (3), plus Jhotwara Road flyover, Sikar Road, Ambabadi Road, Nirwan Marg, and Jaipur Metro Orange Line (u/c) in `c0_14`.
- **Hero Landmarks**: Full multi-part architectural + interior compositions for **बस्सी के बाग वाले बालाजी** (`c2_16`, `-3146.9, 2743.2`) and **Kanvar Kanan Park** (`c3_14`, `-2487.9, 1902.1`), plus the **Jaipur Metro Orange Line** 28 m pier rhythm in `c0_14`.
- **Border Coordination**: All road polylines continue cleanly to within 2 m of zone boundaries to stitch with `z18` (north: Waterworks Rd, Jhotwara/Sikar Rd, Metro Orange Line, Bhaskar Marg), `z27` (east: Sawai Jai Singh Hwy, Kali Das Marg, Kabir Marg), and `z28` (south: Ram Mandir Rd, Durga Marg, Kabir Marg). Non-road objects stay >= 1.5 m inside chunk boundaries to prevent cross-border AABB overlaps.

## c0_14 — Jhotwara Flyover & Jaipur Metro Orange Line Corridor

Northwest gateway of Z26 where Jhotwara Road flyover, Sikar Road, Ambabadi Road, and Nirwan Marg converge beside the under-construction Jaipur Metro Orange Line (`rd12`) and Dravyavati Nalla. Characterized by elevated RCC viaduct piers on a 28 m median rhythm, heavy-vehicle repair bays with rusted rolling shutters, timber yards, and highway dhabas serving transit traffic.

- **c0_14 Breakdown**: 47 of 47 footprints authored (233 total objects); 124 roadway modules trace Ambabadi Road, Jaipur Metro Orange Line (u/c), Jhotwara Road flyover, Nirwan Marg, Sikar Road, accented by 3 upper-storey stacks, 3 open interiors, and 46 street-life fixtures.
- **Dominant Vocabulary**: `rooftop.structure.mumty.compact_old` (3), `doors.special.half.dhaba_batwing` (3), `street.misc.cabin.c` (3), `walls_gates.wall.pink_peeling.h220_w3` (3), `soft_cloth.awning.weathered_bazaar.a` (3) — alternated by plot orientation and dust-calibrated variants to break repetition.
- **Jaipur Metro Orange Line (u/c) & Jhotwara Road Flyover**: Respected the real OSM `rd12` alignment with 9 viaduct median piers spaced on Jaipur Metro's ~28 m structural rhythm plus an illuminated Metro pylon sign at the Jhotwara/Sikar Road junction.
- `c0_14/b34` -> `walls_gates.wall.mixed_patch.h220_w3` (pink_repatch) @ `(-3996.6, 56.0, 1762.7)`, `112.2°`: Replaced b34 (7x8m, 2F) with auto workshop & godown bay along Jaipur Metro Orange Line (u/c); varied facade against adjacent plots.
- `c0_14/b5` -> `soft_cloth.awning.striped_shop_300.a` (crimson_stripe) @ `(-3994.4, 55.7, 1908.6)`, `105.4°`: Replaced b5 (11x14m, 3F) with auto workshop & godown bay along Jhotwara Flyover & Jaipur Metro Orange Line Corridor; varied facade against adjacent plots.
- `c0_14/b4` -> `rooftop.structure.mumty.compact_old` (faded_blue) @ `(-3996.2, 55.8, 1920.0)`, `111.7°`: Replaced b4 (8x7m, 3F) with roadside dhaba and eatery bay on Jhotwara Flyover & Jaipur Metro Orange Line Corridor; varied facade against adjacent plots.

## c0_15 — Dravyavati West Workshops & Marriage-Garden Belt

Western Dravyavati drainage corridor transitioning from raw RCC workshops into open marriage-garden plots and brick-walled yards. Low-rise 1–2 storey service sheds alternate with festive shamiana entry arches and semi-arid neem/babool margins.

- **Built Fabric (c0_15)**: Full 43/43 footprint remake inside 228 placements — 149 road pieces along unnamed local lanes & perimeter tracks, 7 second-level walls, 3 shop bays, plus 26 trees, lamps, and parked vehicles.
- **Key Facade Pieces**: Led by `walls_gates.gate.steel_double_sheet_bars.w360_rusted` (4), `walls_gates.gate.rolling_shutter_small.closed_220` (4), `market.struct.awning.fixed.b` (3), `theme.wall.concrete.plastered_cracked` (3), `rooftop.structure.mumty.compact_old` (3), paired with varied setbacks and material weathering across neighboring lots.
- `c0_15/b38` -> `walls_gates.wall.brick_painted.h220_w3` (whitewash_worn) @ `(-3987.8, 55.7, 2008.7)`, `19.2°`: Replaced b38 (11x18m, 2F) with auto workshop & godown bay along Dravyavati West Workshops & Marriage-Garden Belt; varied facade against adjacent plots.
- `c0_15/b39` -> `market.struct.awning.fixed.b` (teal_stripe) @ `(-3976.2, 55.9, 2010.8)`, `18.3°`: Replaced b39 (10x14m, 2F) with auto workshop & godown bay along Dravyavati West Workshops & Marriage-Garden Belt; varied facade against adjacent plots.
- `c0_15/b8` -> `walls_gates.wall.lime_white.h220_w3` (warm_ivory) @ `(-3976.2, 55.9, 2141.1)`, `108.9°`: Replaced b8 (12x10m, 2F) with roadside dhaba and eatery bay on Dravyavati West Workshops & Marriage-Garden Belt; varied facade against adjacent plots.

## c0_16 — Ajmer Approach Southwest Industrial & Rural Edge

Southwestern perimeter of Z26 along the Ajmer Road rural-urban fringe. Sparse 1–2 floor godowns, tractor/truck repair bays, exposed kiln-brick enclosures, and dusty approach tracks stitching south toward Bhankrota and Jaipur Junction yards (`z28`).

- **Coverage & Streetscape in c0_16**: Replaced all 59 procedural masses (out of 59) within 157 total records; 73 asphalt/paver segments cover unnamed local lanes & perimeter tracks, complemented by 3 upper tiers, 2 interior setups, and 20 urban props.
- **Material Mix**: Anchored by `theme.wall.plaster.geru_faded` (6), `doors.special.half.dhaba_batwing` (5), `walls_gates.wall.brick_red.repaired_patch` (4), `walls_gates.wall.pink_peeling.h220_w3` (4), `soft_cloth.awning.striped_shop_300.a` (4), balancing warm Jaipur plaster/sandstone against modern glass and weathered iron.
- `c0_16/b53` -> `doors.special.half.dhaba_batwing` (warm_deodar) @ `(-3991.6, 52.9, 2462.0)`, `102.8°`: Replaced b53 (8x5m, 2F) with auto workshop & godown bay along Ajmer Approach Southwest Industrial & Rural Edge; varied facade against adjacent plots.
- `c0_16/b8` -> `walls_gates.wall.brick_red.h220_w3` (soot_brick) @ `(-3992.0, 52.8, 2476.6)`, `15.2°`: Replaced b8 (16x18m, 2F) with auto workshop & godown bay along Ajmer Approach Southwest Industrial & Rural Edge; varied facade against adjacent plots.
- `c0_16/b52` -> `soft_cloth.wedding.gate_arch_grand.a` (maroon_gold) @ `(-3986.6, 54.8, 2418.8)`, `105.8°`: Replaced b52 (19x9m, 2F) with marriage-garden entrance & plot enclosure along Ajmer Approach Southwest Industrial & Rural Edge; varied facade against adjacent plots.

## c1_14 — Dravyavati North Nalla & Timber-Yard Fringe

Northern Dravyavati nalla banks south of Science Park (`z18`), featuring scattered utility compounds, precast concrete sheds, dusty earth verges, and dense natural neem/ashoka tree cover along the watercourse.

- **Spatial Composition (c1_14)**: 390 ground-snapped placements spanning 60/60 buildings, 259 road modules (unnamed local lanes & perimeter tracks), 10 multi-floor stacks, 2 interior vignettes, and 59 roadside details.
- **Architectural Rhythm**: Built around `walls_gates.gate.rolling_shutter_small.closed_220` (6), `theme.wall.plaster.geru_faded` (5), `walls_gates.wall.brick_red.repaired_patch` (5), `doors.special.barn.godown_double` (4), `walls_gates.gate.steel_double_sheet_bars.w360_rusted` (3), ensuring no two adjacent parcels share identical silhouettes or tones.
- `c1_14/b33` -> `walls_gates.gate.steel_double_sheet_bars.w360_rusted` (heritage_green) @ `(-3571.0, 61.8, 1607.8)`, `116.8°`: Replaced b33 (21x16m, 3F) with auto workshop & godown bay along Dravyavati North Nalla & Timber-Yard Fringe; varied facade against adjacent plots.
- `c1_14/b2` -> `walls_gates.gate.rolling_shutter_small.closed_220` (terracotta_brown) @ `(-3578.6, 44.6, 1833.2)`, `91.8°`: Replaced b2 (8x4m, 3F) with auto workshop & godown bay along Dravyavati North Nalla & Timber-Yard Fringe; varied facade against adjacent plots.
- `c1_14/b1` -> `walls_gates.wall.pink_peeling.h220_w3` (peeling_teal) @ `(-3589.1, 44.5, 1875.7)`, `119.6°`: Replaced b1 (5x5m, 3F) with roadside dhaba and eatery bay on Dravyavati North Nalla & Timber-Yard Fringe; varied facade against adjacent plots.

## c1_15 — Dravyavati Central Workshops & Highway Dhabas

Mid-western industrial-to-residential transition belt between the Dravyavati Nalla and Waterworks Road. Auto mechanics, marble-cutting yards, and highway dhabas with rope charpais gradually yield to small plastered family plots.

- **Neighborhood Tally for c1_15**: 82 replaced structures (100% of 82), 265 road pieces stitching unnamed local lanes & perimeter tracks, 9 upper-floor panels, 3 shop/dhaba interiors, and 59 trees, lights, signs, and vehicles (418 total).
- **Selected Catalog Modules**: Headlined by `walls_gates.wall.mixed_patch.h220_w3` (8), `walls_gates.wall.brick_red.repaired_patch` (6), `doors.special.barn.godown_double` (5), `walls_gates.gate.steel_double_sheet_bars.w420_industrial` (5), `windows.shutter.rolling.bazaar_rust` (5), rotated to real OSM footprint angles with organic street-level contrast.
- `c1_15/b4` -> `walls_gates.wall.mixed_patch.h220_w3` (pink_repatch) @ `(-3592.4, 45.9, 2183.9)`, `130.3°`: Replaced b4 (12x11m, 3F) with auto workshop & godown bay along Dravyavati Central Workshops & Highway Dhabas; varied facade against adjacent plots.
- `c1_15/b3` -> `walls_gates.gate.rolling_shutter_small.garage_280` (jaipur_blue) @ `(-3532.5, 54.9, 2114.1)`, `24.5°`: Replaced b3 (9x9m, 2F) with roadside dhaba and eatery bay on Dravyavati Central Workshops & Highway Dhabas; varied facade against adjacent plots.
- `c1_15/b7` -> `rooftop.structure.mumty.compact_old` (terracotta_pink) @ `(-3520.4, 57.1, 2087.3)`, `95.1°`: Replaced b7 (6x5m, 1F) with auto workshop & godown bay along Dravyavati Central Workshops & Highway Dhabas; varied facade against adjacent plots.

## c1_16 — Bassi West Workshops & Semi-Urban Plots

Dense low-rise residential and workshop pocket west of Bassi ke Baag Balaji (`215` footprints, mostly 1–2 floors). Narrow dusty lanes lined with weathered brick-and-plaster houses, two-wheeler repair shutters, corner kirana counters, and occasional marriage-garden gates.

- **c1_16 Breakdown**: 215 of 215 footprints authored (562 total objects); 304 roadway modules trace unnamed local lanes & perimeter tracks, accented by 7 upper-storey stacks, 0 open interiors, and 36 street-life fixtures.
- **Dominant Vocabulary**: `theme.wall.plaster.geru_faded` (11), `theme.wall.plaster.chuna_fresh` (10), `walls_gates.gate.steel_double_bars.w360_fresh` (10), `walls_gates.gate.wood_double.arched_haveli_300` (10), `heritage.haveli.jharokha.grand.a` (9) — alternated by plot orientation and dust-calibrated variants to break repetition.
- `c1_16/b213` -> `theme.wall.plaster.chuna_fresh` (warm_evening) @ `(-3590.7, 49.0, 2784.6)`, `83.1°`: Replaced b213 (94x16m, 1F) with 1-floor Civil Lines cream/mint-sage bungalow on Bassi West Workshops & Semi-Urban Plots; varied facade against adjacent plots.
- `c1_16/b212` -> `heritage.haveli.jharokha.grand.a` (buff_sandstone) @ `(-3591.5, 48.9, 2791.0)`, `81.6°`: Replaced b212 (94x16m, 1F) with 1-floor Civil Lines cream/mint-sage bungalow on Bassi West Workshops & Semi-Urban Plots; varied facade against adjacent plots.
- `c1_16/b211` -> `interior_arch.wall.plaster_3m.a` (sage_mint) @ `(-3592.3, 48.8, 2797.4)`, `85.3°`: Replaced b211 (94x16m, 1F) with 1-floor Civil Lines cream/mint-sage bungalow on Bassi West Workshops & Semi-Urban Plots; varied facade against adjacent plots.

## c2_14 — Waterworks Road & Dravyavati Bird Park South

Waterworks Road spine descending directly from Dravyavati Bird Park (`c2_13` in `z18`). PHED utility walls and mature avenue trees frame a quiet mix of 2–3 storey stucco residences and small neighborhood service shops.

- **Built Fabric (c2_14)**: Full 154/154 footprint remake inside 432 placements — 200 road pieces along Waterworks Road, 14 second-level walls, 0 shop bays, plus 64 trees, lamps, and parked vehicles.
- **Key Facade Pieces**: Led by `windows.jharokha.single_sandstone.a` (10), `theme.wall.plaster.chuna_fresh` (9), `interior_arch.arch.mughal_cusped_3m.a` (9), `walls_gates.gate.steel_double_jaali.mughal_360` (9), `walls_gates.wall.pink_fresh.h220_w3` (9), paired with varied setbacks and material weathering across neighboring lots.
- `c2_14/b10` -> `theme.wall.plaster.chuna_fresh` (sun_bleached) @ `(-3187.7, 42.7, 1619.8)`, `34.4°`: Replaced b10 (16x19m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Waterworks Road & Dravyavati Bird Park South; varied facade against adjacent plots.
- `c2_14/b68` -> `interior_arch.arch.mughal_cusped_3m.a` (warm_cream) @ `(-3171.6, 59.5, 1979.6)`, `119.1°`: Replaced b68 (11x10m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Waterworks Road & Dravyavati Bird Park South; varied facade against adjacent plots.
- `c2_14/b61` -> `theme.wall.plaster.chuna_fresh` (jaipur_dust_15) @ `(-3177.9, 58.9, 1988.0)`, `15.0°`: Replaced b61 (7x8m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Waterworks Road & Dravyavati Bird Park South; varied facade against adjacent plots.

## c2_15 — Sawai Jai Singh Highway West & Waterworks Junction

Crucial arterial hinge where Waterworks Road meets Sawai Jai Singh Highway, Ram Mandir Road, Tulsi Marg, and Bhaskar Marg. Marks the sharp visual shift from western workshops into Bani Park's 2010s glass-facade showrooms, marble offices, and older roadside dhabas.

- **Coverage & Streetscape in c2_15**: Replaced all 215 procedural masses (out of 215) within 548 total records; 251 asphalt/paver segments cover Bhaskar Marg, Ram Mandir Rd, Ram Mandir Road, Sawai Jai Singh Highway, Tulsi Marg, Waterworks Road, complemented by 12 upper tiers, 16 interior setups, and 54 urban props.
- **Material Mix**: Anchored by `walls_gates.wall.brick_painted.h220_w3` (15), `walls_gates.wall.pink_fresh.h220_w3` (15), `windows.shutter.rolling.kiosk_closed` (12), `theme.wall.plaster.chuna_fresh` (11), `theme.wall.plaster.chuna_aged` (11), balancing warm Jaipur plaster/sandstone against modern glass and weathered iron.
- `c2_15/b44` -> `windows.shutter.rolling.kiosk_closed` (jaipur_pink) @ `(-3197.0, 57.7, 2011.5)`, `97.6°`: Replaced b44 (6x5m, 3F) with mixed commercial shopfront & showroom on Sawai Jai Singh Highway West & Waterworks Junction; varied facade against adjacent plots.
- `c2_15/b33` -> `soft_cloth.awning.striped_shop_200.a` (jaipur_pink) @ `(-3197.2, 59.1, 2051.9)`, `0.6°`: Replaced b33 (6x7m, 2F) with 2010s glass-facade commercial bay on Sawai Jai Singh Highway West & Waterworks Junction; varied facade against adjacent plots.
- `c2_15/b43` -> `interior_arch.arch.double_arcade_3m.a` (chuna_white) @ `(-3181.2, 58.0, 2003.8)`, `8.5°`: Replaced b43 (4x8m, 3F) with older roadside dhaba & tea-stall frontage on Sawai Jai Singh Highway West & Waterworks Junction; varied facade against adjacent plots.

## c2_16 — Bassi ke Baag wale Balaji & Rural-Urban Transition

Home to **बस्सी के बाग वाले बालाजी (Bassi ke Baag wale Balaji)** at `(-3146.9, 2743.2)` — a revered Hanuman temple sanctuary set against a shaded rural-edge bagh, surrounded by 166 residential plots and small local shrines transitioning toward Gayatri Nagar west.

- **Spatial Composition (c2_16)**: 400 ground-snapped placements spanning 166/166 buildings, 167 road modules (unnamed local lanes & perimeter tracks), 14 multi-floor stacks, 0 interior vignettes, and 40 roadside details.
- **Architectural Rhythm**: Built around `windows.bay.angled_sandstone.a` (9), `windows.jharokha.pink_plaster.a` (8), `theme.wall.plaster.geru_faded` (8), `walls_gates.wall.pink_fresh.h220_w3` (8), `windows.bay.five_sided_colonial.a` (8), ensuring no two adjacent parcels share identical silhouettes or tones.
- **Hero Landmark — बस्सी के बाग वाले बालाजी (`-3146.9, 2743.2`)**: Composed a 13-piece Hanuman mandir sanctuary with grand Nagara shikhara, 8-pillar rangamandapa, carved garbhagriha doorway, jagati entrance stairs, bell frame, dhwaja & deep stambhs, interior brass arch/aarti thali/five-tier diya/puja asan, ancient Peepal on chabutra, sandstone tulsi planter, and a prasad vendor cart anchoring the rural bagh edge.
- `c2_16/b149` -> `rooftop.structure.mumty.heritage_pink` (chuna_white) @ `(-3197.7, 56.0, 2459.9)`, `1.9°`: Replaced b149 (5x7m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Bassi ke Baag wale Balaji & Rural-Urban Transition; varied facade against adjacent plots.
- `c2_16/b140` -> `windows.jharokha.pink_plaster.a` (rose_indigo) @ `(-3191.0, 54.7, 2562.3)`, `99.2°`: Replaced b140 (18x16m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Bassi ke Baag wale Balaji & Rural-Urban Transition; varied facade against adjacent plots.
- `c2_16/b115` -> `walls_gates.wall.lime_white.h220_w3` (pale_ochre) @ `(-3191.0, 53.7, 2743.4)`, `20.8°`: Replaced b115 (7x8m, 2F) with corner kirana & neighborhood shop-house on Bassi ke Baag wale Balaji & Rural-Urban Transition; varied facade against adjacent plots.

## c3_14 — Kanvar Kanan Park, Indra Colony & Sindhi Colony

Heart of Sindhi Colony in Bani Park, anchored by **Kanvar Kanan Park** at `(-2487.9, 1902.1)` along Bhaskar Marg and Indra Colony. Surrounded by 393 dense 2–3 storey cream and mint-sage bungalows, heritage haveli guesthouses (Khandela Haveli district), and busy local departmental stores.

- **Neighborhood Tally for c3_14**: 393 replaced structures (100% of 393), 378 road pieces stitching Bhaskar Marg, Indra Colony, 47 upper-floor panels, 0 shop/dhaba interiors, and 56 trees, lights, signs, and vehicles (890 total).
- **Selected Catalog Modules**: Headlined by `walls_gates.gate.steel_double_bars.w360_fresh` (21), `walls_gates.wall.lime_white.h220_w3` (18), `theme.wall.plaster.chuna_fresh` (16), `windows.bay.five_sided_colonial.a` (16), `heritage.haveli.doorway.pol.a` (16), rotated to real OSM footprint angles with organic street-level contrast.
- **Hero Landmark — Kanvar Kanan Park (`-2487.9, 1902.1`, Sindhi Colony / Bhaskar Marg)**: Built a 16-piece neighborhood park with central sandstone baradari pavilion and interior bench, two garden pergolas, four cast-iron benches, wide Gulmohar/Amaltas/Neem/Arjuna shade canopy, hibiscus and canna-lily beds, heritage globe lamps, and formal south entry gate.
- `c3_14/b236` -> `heritage.haveli.jharokha.grand.a` (jaipur_pink) @ `(-2795.8, 64.0, 1660.1)`, `359.9°`: Replaced b236 (8x12m, 2F) with heritage haveli-style guesthouse & carved facade on Kanvar Kanan Park, Indra Colony & Sindhi Colony; varied facade against adjacent plots.
- `c3_14/b239` -> `theme.wall.plaster.chuna_fresh` (default_master) @ `(-2796.3, 65.1, 1707.3)`, `2.6°`: Replaced b239 (7x15m, 3F) with 3-floor Civil Lines cream/mint-sage bungalow on Kanvar Kanan Park, Indra Colony & Sindhi Colony; varied facade against adjacent plots.
- `c3_14/b388` -> `theme.wall.plaster.jaipur_pink_faded` (jaipur_dust_15) @ `(-2794.2, 63.9, 1748.9)`, `2.9°`: Replaced b388 (12x23m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Kanvar Kanan Park, Indra Colony & Sindhi Colony; varied facade against adjacent plots.

## c3_15 — Sawai Jai Singh Highway & Ram Mandir Commercial Core

Primary commercial core of Z26 at the Sawai Jai Singh Highway, Bhaskar Marg, Ram Mandir Road, Tulsi Marg, and Devi Marg crossroads. Showcases the signature Jaipur arterial mix: 2010s blue/silver glass-curtain commercial plazas (Crystal Mall / Soni Paris Point character) alternating with older lime-washed dhabas, ATM booths, coaching hoardings, and auto stands.

- **c3_15 Breakdown**: 259 of 259 footprints authored (654 total objects); 318 roadway modules trace Bhaskar Marg, Devi Marg, Ram Mandir Rd, Ram Mandir Road, Sawai Jai Singh Highway, Tulsi Marg, accented by 12 upper-storey stacks, 11 open interiors, and 54 street-life fixtures.
- **Dominant Vocabulary**: `walls_gates.wall.brick_painted.h220_w3` (22), `walls_gates.wall.pink_fresh.h220_w3` (19), `interior_arch.arch.double_arcade_3m.a` (17), `glass.special.curtainwall.bay.a` (14), `soft_cloth.awning.striped_shop_200.a` (13) — alternated by plot orientation and dust-calibrated variants to break repetition.
- `c3_15/b55` -> `theme.wall.plaster.chuna_fresh` (jaipur_dust_15) @ `(-2796.1, 60.1, 2010.7)`, `102.3°`: Replaced b55 (8x4m, 3F) with 2010s glass-facade commercial bay on Bhaskar Marg; varied facade against adjacent plots.
- `c3_15/b54` -> `interior_arch.arch.double_arcade_3m.a` (chuna_white) @ `(-2795.5, 61.7, 2064.7)`, `15.0°`: Replaced b54 (9x11m, 2F) with mixed commercial shopfront & showroom on Bhaskar Marg; varied facade against adjacent plots.
- `c3_15/b1` -> `theme.wall.concrete.precast_clean` (jaipur_dust_15) @ `(-2790.8, 54.9, 2369.9)`, `99.6°`: Replaced b1 (17x8m, 3F) with 2010s glass-facade commercial bay on Ram Mandir Rd; varied facade against adjacent plots.

## c3_16 — Ram Mandir Road, Durga Marg & Gayatri Nagar West

Ram Mandir Road bazaar spine branching into Durga Marg, Basant Marg, Kaushalya Path, Sumitra Path, and Devi Marg. Bustling street-level retail and tea stalls along Ram Mandir Road step back into tranquil tree-shaded Bani Park residential lanes.

- **Built Fabric (c3_16)**: Full 222/222 footprint remake inside 686 placements — 398 road pieces along Basant Marg, Devi Marg, Durga Marg, Kaushalya Path, Ram Mandir Rd, Ram Mandir Road, Sumitra Path, 18 second-level walls, 6 shop bays, plus 42 trees, lamps, and parked vehicles.
- **Key Facade Pieces**: Led by `walls_gates.wall.pink_fresh.h220_w3` (22), `theme.wall.plaster.jaipur_pink_faded` (11), `theme.wall.plaster.chuna_fresh` (11), `walls_gates.wall.brick_painted.h220_w3` (10), `walls_gates.gate.steel_double_jaali.mughal_360` (10), paired with varied setbacks and material weathering across neighboring lots.
- `c3_16/b80` -> `glass.special.canopy.entry.a` (clear_ss) @ `(-2792.9, 55.5, 2430.1)`, `7.8°`: Replaced b80 (14x19m, 2F) with 2010s glass-facade commercial bay on Ram Mandir Rd; varied facade against adjacent plots.
- `c3_16/b81` -> `walls_gates.wall.brick_painted.h220_w3` (jaipur_wash) @ `(-2791.5, 55.1, 2447.4)`, `7.8°`: Replaced b81 (17x20m, 2F) with mixed commercial shopfront & showroom on Ram Mandir Rd; varied facade against adjacent plots.
- `c3_16/b67` -> `walls_gates.wall.lime_white.h250_w3` (chuna_white) @ `(-2792.8, 54.7, 2465.2)`, `12.1°`: Replaced b67 (14x14m, 2F) with mixed commercial shopfront & showroom on Ram Mandir Rd; varied facade against adjacent plots.

## c4_14 — Kali Das Marg, Ghiya Marg & Bhaskar Marg Bungalows

Leafy eastern Bani Park bungalow grid spanning Kali Das Marg, Ghiya Marg, Bhaskar Marg, Kush Path, Tulsi Marg, and Madho Singh Road (`389` buildings). Dominated by Civil Lines cream stucco, mint-sage walls, carved sandstone compound pillars, and heritage boutique hotels.

- **Coverage & Streetscape in c4_14**: Replaced all 389 procedural masses (out of 389) within 815 total records; 343 asphalt/paver segments cover Bhaskar Marg, Ghiya Marg, Kali Das Marg, Kush Path, Madho Singh Road, Tulsi Marg, complemented by 22 upper tiers, 0 interior setups, and 61 urban props.
- **Material Mix**: Anchored by `walls_gates.wall.lime_white.h220_w3` (20), `heritage.haveli.jharokha.grand.a` (19), `interior_arch.wall.plaster_2m.a` (19), `walls_gates.gate.wood_double.arched_haveli_300` (18), `windows.bay.five_sided_colonial.a` (18), balancing warm Jaipur plaster/sandstone against modern glass and weathered iron.
- `c4_14/b159` -> `windows.bay.angled_sandstone.a` (buff_dholpur) @ `(-2396.8, 65.8, 1634.7)`, `102.8°`: Replaced b159 (6x8m, 3F) with 3-floor Civil Lines cream/mint-sage bungalow on Kali Das Marg, Ghiya Marg & Bhaskar Marg Bungalows; varied facade against adjacent plots.
- `c4_14/b160` -> `theme.wall.plaster.jaipur_pink_faded` (jaipur_dust_15) @ `(-2396.4, 65.6, 1642.0)`, `2.5°`: Replaced b160 (7x9m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Kali Das Marg, Ghiya Marg & Bhaskar Marg Bungalows; varied facade against adjacent plots.
- `c4_14/b157` -> `walls_gates.gate.wood_double.arched_haveli_300` (aged_teak) @ `(-2393.1, 64.4, 1716.9)`, `102.4°`: Replaced b157 (14x16m, 3F) with 3-floor Civil Lines cream/mint-sage bungalow on Kali Das Marg, Ghiya Marg & Bhaskar Marg Bungalows; varied facade against adjacent plots.

## c4_15 — Sawai Jai Singh Highway East & Bihari Marg

Eastern stretch of Sawai Jai Singh Highway meeting Tulsi Marg, Bihari Marg, Meera Marg, and Kali Das Marg as it approaches Collectorate Circle (`z27`). Pairs modern glass office towers with Rajput-inspired heritage hotels (Hotel Meghniwas / Umaid Bhawan language) and shaded side lanes.

- **Spatial Composition (c4_15)**: 761 ground-snapped placements spanning 280/280 buildings, 397 road modules (Bihari Marg, Kali Das Marg, Meera Marg, Sawai Jai Singh Highway, Tulsi Marg), 17 multi-floor stacks, 13 interior vignettes, and 54 roadside details.
- **Architectural Rhythm**: Built around `walls_gates.wall.pink_fresh.h220_w3` (26), `walls_gates.wall.brick_painted.h220_w3` (24), `windows.shutter.rolling.bazaar_rust` (19), `theme.wall.plaster.jaipur_pink_faded` (17), `windows.shutter.rolling.kiosk_closed` (15), ensuring no two adjacent parcels share identical silhouettes or tones.
- `c4_15/b84` -> `soft_cloth.awning.striped_shop_300.a` (jaipur_pink) @ `(-2392.4, 62.8, 2022.4)`, `13.9°`: Replaced b84 (4x5m, 2F) with mixed commercial shopfront & showroom on Tulsi Marg; varied facade against adjacent plots.
- `c4_15/b11` -> `theme.wall.plaster.chuna_fresh` (sun_bleached) @ `(-2393.4, 62.2, 2085.8)`, `24.2°`: Replaced b11 (13x20m, 2F) with 2010s glass-facade commercial bay on Tulsi Marg; varied facade against adjacent plots.
- `c4_15/b13` -> `theme.wall.plaster.jaipur_pink_faded` (warm_evening) @ `(-2394.8, 61.2, 2104.7)`, `90.7°`: Replaced b13 (4x4m, 3F) with older roadside dhaba & tea-stall frontage on Tulsi Marg; varied facade against adjacent plots.

## c4_16 — Kabir Marg, Durga Marg & Collectorate South Edge

Southern Bani Park residential-commercial edge along Kabir Marg, Durga Marg, Devi Marg, Basant Marg, Kailash Marg, and Bihari Marg (`335` buildings, including `b311..b334` perimeter compound walls). Links neighborhood banks, clinics, and stores east into `z27` and south into `z28`.

- **Neighborhood Tally for c4_16**: 335 replaced structures (100% of 335), 408 road pieces stitching Basant Marg, Bihari Marg, Devi Marg, Durga Marg, Kabir Marg, Kailash Marg, Sawai Jai Singh Highway, 21 upper-floor panels, 2 shop/dhaba interiors, and 65 trees, lights, signs, and vehicles (831 total).
- **Selected Catalog Modules**: Headlined by `walls_gates.wall.lime_white.h220_w3` (19), `walls_gates.wall.pink_fresh.h220_w3` (15), `walls_gates.wall.sandstone_ashlar.h220_w3` (15), `walls_gates.wall.pink_weathered.h220_w3` (14), `walls_gates.wall.lime_white.h250_w3` (14), rotated to real OSM footprint angles with organic street-level contrast.
- `c4_16/b52` -> `rooftop.structure.mumty.heritage_pink` (jaipur_pink) @ `(-2394.9, 57.2, 2403.9)`, `75.0°`: Replaced b52 (10x8m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Devi Marg; varied facade against adjacent plots.
- `c4_16/b53` -> `heritage.haveli.facade.panel.a` (buff_sandstone) @ `(-2393.2, 57.0, 2416.8)`, `74.3°`: Replaced b53 (14x13m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Devi Marg; varied facade against adjacent plots.
- `c4_16/b54` -> `walls_gates.wall.brick_painted.h220_w3` (whitewash_worn) @ `(-2394.3, 56.9, 2432.7)`, `162.0°`: Replaced b54 (11x23m, 2F) with 2-floor Civil Lines cream/mint-sage bungalow on Devi Marg; varied facade against adjacent plots.
