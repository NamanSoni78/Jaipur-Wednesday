# Zone Z10 Dossier — Jhotwara West & Village Fringe

> **Zone:** `z10` (`rect: [5, 6, 9, 8]`, 15 chunks, 2,560 procedural building footprints)
> **Real-World Grounding:** `26.946°–26.959° N, 75.804°–75.823° E` — Naya Khera, Jagdamba Colony, Vivekanand Colony, Krishna Colony, Shankar Colony, Vijay Vihar, Vidyadhar Nagar Sector 2/6/9 eastern edge, AWHO Sugan Vihar fringe, Papad Ke Hanuman Ji approach, Kishan Bagh Sand Dunes & village fringe, and the western escarpment & ridge road of Nahargarh Fort.

## Research & Border-Stitching Summary

- **Real-world research** is documented in `public/world/part2/z10/notes.md`, grounding the built fabric in Jhotwara West / Naya Khera's newer 2–3 storey RCC builder flats (theme bible modern neutral palette: chuna cream, warm ivory, mint sage, pale ochre, warm peach, weathered stucco), corner kirana & Saras dairy shops, coaching/tuition signage, rooftop Syntex tanks + solar heaters, JVVNL overhead PCC kunda-tap power drops, village-fringe dairy/fodder yards, and Nahargarh's Karauli red-sandstone perimeter watchtowers.
- **Border stitching (SPEC §8):** All exiting `rd` centerlines reach within 2.0 m of the West border (`x = -2000` toward `z09` & `z13`), South border (`z = -400` toward `z14`), North border (`z = -1600` toward `z06`), and East border (`x = 0` toward `z11` & `z15`). Non-road placements hold a `>= 0.5 m` inset along internal chunk seams to prevent cross-chunk AABB collisions.

## c5_8 — Naya Khera South, Jagdamba & Vivekanand Colonies

Chunk `c5_8` (`x ∈ [-2000, -1600]`, `z ∈ [-800, -400]`, elevation 83.2–103.4 m) forms the densest residential core of Zone `z10`, spanning the real Jaipur colony belt between Sikar Road Bazaar (`z13`) on the west and the Papad Ke Hanuman Ji / Kishan Bagh corridor (`c6_8`) on the east. Its northern half packs tight 8–9 m independent plots and 2–3 storey RCC builder flats across Naya Khera South, Jagdamba Colony, and Vivekanand Colony, while its southern blocks open into wider 10–12 m planned plots along Vidyadhar Nagar Sector 2/6's southern edge and Shankar Colony's 3-storey apartments. Following the Theme Bible's New-Residential palette, facades deliberately avoid uniform Old City pink—mixing warm mineral neutrals (`chuna_white`, `warm_ivory`, `pale_ochre`, `mint_lime`, `raw_concrete`, `chuna_painted`, `warm_peach`) with weathered brick-and-plaster infill plots, corner coaching/kirana flex boards, JVVNL overhead kunda poles, parked scooters/autos, and rooftop Syntex tank-and-solar clusters across 3,593 total placements (1,091/1,098 footprints replaced = 99.36%, 956/956 road samples covered = 100.00%).

### Per-Block & Corridor Building-Group Reasoning

- **Naya Khera South Corner Kirana & Coaching Chowk (`x ∈ [-2000, -1860], z ∈ [-800, -680]`; 490 placements, 314 wall panels):** Grounded in the real Maheshwari Girls Public School and Candlewick School catchment along the northwest feeder lanes, multi-storey corner footprints such as `b492` (`pink_weathered` `faded_jaipur` ground floor stacked with `precast_rcc` `ochre_painted` upper floor) and `b498` (`lime_white` `mint_lime` base topped with `pink_fresh` `warm_peach`) alternate crisp lime-washed tuition facades against raw/painted RCC neighbor plots so no adjacent fronts clone each other. Ground-level chowk corners carry `signage.shop.flex.coaching.a`, `signage.shop.flex.kirana.a`, `signage.shop.dairy.a`, striped shop awnings (`soft_cloth.awning.striped_shop_200.a`), half-open rolling shutters, `market.cart.chai.tapri.a` student tea stalls, parked basket Activas (`vehicles.scooter.activa.basket.a`), e-rickshaws, a white-and-red marble-domed Hanuman shrine (`street.misc.shrine.a`), and JVVNL `corner_junction.a` + `jugaad_electric_corner.a` utility drops.
- **Sikar Road Bazaar West Fringe (`x ∈ [-2000, -1880], z ∈ [-680, -490]`; 369 placements, 153 wall panels):** Marking the commercial-residential seam along `x = -2000` into `z13` (Sikar Road Bazaar Belt) and the Manipal/Shekhawati Hospital feeder traffic, plots such as `b640` (`pink_weathered` `faded_jaipur` + `precast_rcc` `ochre_painted`) and `b716` (`lime_white` `pale_ochre` + `precast_rcc` `ochre_painted`) step up to 2–3F commercial-style heights with `signage.shop.flex.pharmacy.a`, Rajasthan `signage.biz.emitra.a` kiosks, kirana flex boards, closed galvanized shutters (`rolling_shutter_small.closed_220`), and crimson/bazaar-green awnings. Roadside verges stage parked Jaipur CNG autos (`vehicles.auto.cng.closed.a`) and modern e-rickshaws (`vehicles.erickshaw.modern.a`) alongside roadside chai tapris to reflect real Sikar Road commuter transfer points.
- **Jagdamba Colony Main Builder-Flat Avenue (`x ∈ [-1860, -1720], z ∈ [-800, -640]`; 755 placements, 555 wall panels):** The heaviest builder-flat corridor in `c5_8`, where footprints like `b469` (`precast_rcc` `ochre_painted`), `b473` (`precast_rcc` `raw_concrete`), `b116` (`lime_white` `chuna_white`), and `b114` (`pink_fresh` `warm_peach`) showcase deliberate plot-by-plot material rhythm—pairing newly plastered builder flats (`h250_w3`) with older single-storey or weathered plaster neighbors (`h220_w3`). Stacked 2–3F roofs carry `rooftop.bundle.middleclass_tank_solar.a`, `rooftop.bundle.apartment_utility.a`, DTH dishes, and floor-mounted AC units, while street corners mix coaching/dairy/pharmacy boards, golgappa chaat carts (`market.cart.chaat.golgappa.a`), a compact white-marble corner shrine (`street.misc.shrine.e`), multi-flat meter walls (`gali_utility_wall.a`), cobra LED streetlamps, and parked Activa scooters.
- **Vivekanand Colony Narrow Galis (`x ∈ [-1720, -1600], z ∈ [-800, -650]`; 555 placements, 405 wall panels):** The tightest urban grain in the chunk (8 m footprints packed along 5–6 m residential lanes), where adjacent homes deliberately contrast Stage 1 and Stage 2 aging—for example `b156` (`mixed_patch` `grey_patch` stacked with `pink_weathered` `faded_jaipur`), `b103` (`brick_painted` `whitewash_worn`), and `b107` (`pink_peeling` `peeling_ochre`). Overhead JVVNL PCC poles (`power_infra.bundle.alley_pcc_web.a`), wall-side meter clusters (`gali_utility_wall.a`), narrow `rolling_shutter_small.narrow_140` home-front shops, gali chai and kirana boards, parked Hero Splendor motorcycles (`vehicles.moto.splendor.a`), and sindoor-red Hanuman/Bhairav corner shrines (`street.misc.shrine.c`) anchor the narrow residential streetscape.
- **Krishna Colony Older Brick-and-Plaster Plots (`x ∈ [-1740, -1600], z ∈ [-650, -520]`; 351 placements, 181 wall panels):** Bridging eastward toward `c6_8` (Papad Ke Hanuman Ji Temple Road), older 1–2F independent plots like `b214` (`sandstone_ashlar` `weathered_stone` base stacked with `brick_painted` `whitewash_worn`) and `b1091` (`pink_weathered` `faded_jaipur`) introduce exposed `brick_red` (`kiln_red`, `dusty_clay`), `mixed_patch` repatched masonry, peeling lime wash, and Aravalli buff/weathered sandstone plinths. Street life shifts quieter with weathered rolling shutters, dusty parked Splendors, plastered neem-shaded colony shrines (`street.misc.shrine.b`), and `alley_pcc_web.a` overhead drops.
- **Vidyadhar Nagar Sector 2/6 Southern Edge (`x ∈ [-1880, -1740], z ∈ [-640, -510]`; 334 placements, 164 wall panels):** Reflecting the wider 11–12 m planned plots bordering Vidyadhar Nagar Sector 2 and Sector 6, footprints such as `b724` (`lime_white` `mint_lime` + `brick_painted` `whitewash_worn`) and `b749` (`pink_fresh` `chuna_cream` + `warm_peach`) use taller `h250_w3` plastered and sandstone-accented facades, cleaner `roads.seg.2l_7m_5m_dashed` avenues, cobra LED streetlamps (`lights.post.cobra.led3k.a`), bougainvillea and neem shade trees, pharmacy/e-Mitra boards, and rooftop solar/tank assemblies.
- **Shankar Colony 3-Storey Apartments (`x ∈ [-1860, -1680], z ∈ [-510, -400]`; 368 placements, 177 wall panels):** Larger 10–12 m apartment plots in the south-central block (`b803` stacking `pink_fresh` `chuna_cream` with `pink_weathered` `stained_cream`/`faded_jaipur`, contrasting `b802` in `lime_white` `pale_ochre`) emphasize full 3F RCC stacking crowned with `rooftop.bundle.apartment_utility.a`, dual-unit AC rows (`rooftop.appliance.ac.row_2unit`), and DTH clusters. Ground edges feature Saras dairy & apartment kirana boards, striped awnings, resident Activa scooters, golgappa carts, and utility meter clusters.
- **South Border Transition — Jhotwara East / Nahargarh Foothill Link (`z ∈ [-510, -400]` east/west flanks; 371 placements, 144 wall panels):** Along the southern seam (`z = -400`) into `z14`, plots like `b979` (`lime_white` `pale_ochre`/`warm_ivory`) and `b987` (`brick_red` `kiln_red`) blend buff sandstone ashlar, kiln-red brick, and weathered plaster with roadside foothill shrines (`street.misc.shrine.d`), chai boards, parked CNG autos, sodium/cobra lamps, and mature neem/peepal shade trees (`60/60` procedural tree sites populated, `82/93` streetlamp spots populated with zero AABB overlap).

### Justified Footprint Demolitions (7 of 1,098 = 0.64%)

Seven tight-junction procedural footprints were intentionally omitted to preserve collision-free roadway carriageways and zero G3a overlap where OSM building polygons clip directly into road intersections:
- `b205` (`-1655.2, -681.3`, 5.9×5.9 m, 3F) and `b207` (`-1647.5, -673.4`, 9.2×9.3 m, 3F) in Vivekanand Colony where narrow gali intersections converge.
- `b321` (`-1769.5, -677.5`, 4.9×4.1 m, 2F) and `b418` (`-1845.5, -757.4`, 6.3×6.5 m, 1F) along Jagdamba Colony tight corner setbacks.
- `b592` (`-1971.7, -734.6`, 6.4×6.5 m, 1F) and `b624` (`-1981.8, -705.2`, 6.8×5.4 m, 3F) at Naya Khera South western road-junction pinch points.
- `b932` (`-1662.6, -460.5`, 8.2×7.7 m, 1F) on a South Border Transition carriageway pinch.

### Research Grounding & Edge-Stitching Decisions

- **Research & Local Grounding:** Cross-referenced `public/world/part2/z10/notes.md` and `fleet/reports/part1-w22-THEME.md` (New Residential Builder-Flat Modern Set) to anchor real Jaipur colony identities (Naya Khera, Jagdamba Colony, Vivekanand Colony, Krishna Colony, Shankar Colony, Vidyadhar Nagar Sector 2/6 southern edge), Maheshwari/Candlewick coaching-corridor signage, Sikar Road hospital/bazaar commuter mix, and JVVNL overhead distribution aesthetics.
- **West Border (`x = -2000` → `z13` Sikar Road Bazaar Belt):** All 7 west-exiting `rd` polyline endpoints terminate with road modules within 2.0 m of `x = -2000`, while non-road building/prop placements maintain a >= 0.5 m interior clearance (`x >= -1999.4`).
- **South Border (`z = -400` → `z14` Nahargarh Fort & Jhotwara East):** All 14 south-exiting `rd` polyline endpoints terminate cleanly within 2.0 m of `z = -400`, with buildings/props inset >= 0.5 m (`z <= -400.6`).
- **Shared Interior Borders (`z = -800` → `c5_7`, `x = -1600` → `c6_8`):** All non-road placements respect the 0.5 m interior margin (`z >= -799.4`, `x <= -1600.6`) so adjacent `z10` Street Builder chunks stitch seamlessly with zero cross-chunk AABB collisions.

## c5_7 — Naya Khera North, Vijay Vihar & Vidyadhar Nagar Fringe

Occupying the northwestern residential apron of Zone `z10` (`x ∈ [-2000, -1600]`, `z ∈ [-1200, -800]`, terrain sloping from 77.8 m in the open northern flats to 95.1 m along the southeastern colonies), chunk `c5_7` captures the sharp urban-to-rural gradient where Vidyadhar Nagar Sector 6/9, AWHO Sugan Vihar, Vijay Vihar, and Naya Khera North taper abruptly into dairy plots and Kishan Bagh scrub. Built density concentrates heavily in the southern and western quadrants while the northernmost 80 m strip (`z < -1120`) opens into four isolated brick-and-sandstone farmstead compounds heading toward `c5_6`. Across 2,465 handcrafted placements (754/759 procedural footprints replaced = 99.34%, 388/388 road polyline samples covered = 100.00%, 211/211 tree sites and 41/42 streetlamp positions populated), each block pairs modern Jaipur builder-flat mineral finishes (`chuna_white`, `warm_ivory`, `pale_ochre`, `mint_lime`, `raw_concrete`, `chuna_painted`, `ochre_painted`, `warm_peach`) with aged plaster, exposed kiln brick, and sandstone plinths so neighboring frontages remain visually distinct.

### Micro-Sector Architectural & Street-Life Decisions

- **West Border Feeder & Sikar Road Industrial Edge (`x ∈ [-2000, -1890], z ∈ [-1120, -800]`; 805 placements, 544 wall panels):** Anchored along the five feeder lanes (`rd0`, `rd2`, `rd3`, `rd14`, `rd16`) exiting west into `z09` (Sikar Road Industrial West), this busy commercial-residential rim hosts large multi-storey compound footprints (`b519`, `b509`, `b483`) alongside tight shop-house rows. Adjacent elevations deliberately alternate materials and heights: `b252` stacks `pink_fresh` `chuna_cream` over a `brick_painted` `whitewash_worn` base, `b253` rises three storeys from `lime_white` `pale_ochre` into weathered `stained_cream` and `faded_jaipur`, while `b256` and `b257` invert the rhythm with `warm_peach` and `chuna_cream` bases under crisp lime upper floors. Street edges carry mobile-repair, kirana, salon, e-Mitra, and clinic flex boards, wide `garage_280` and `closed_220` rolling shutters, striped cloth awnings, parked Jaipur CNG autos and commuter hatchbacks, a roadside Shiva lingam shrine (`street.misc.shrine.g`), a guarded PHED handpump (`street.utility.handpump.l`), and two morning chai tapris (`market.cart.chai.tapri.a`).
- **AWHO Sugan Vihar & Vidyadhar Nagar Sector 6/9 Planned Edge (`x ∈ [-1890, -1760], z ∈ [-1120, -940]`; 336 placements, 181 wall panels):** Mirroring the wider planned setbacks and institutional plots of AWHO Sugan Vihar and Sector 6/9 (including the 49.5×46.5 m `b470` compound and 3F apartment block `b299`), facades favor cleaner mineral plaster and buff sandstone accents—for instance `b3` pairs a `jodhpur_buff` sandstone ashlar ground course with `pink_fresh` `chuna_cream`, `b14` reverses the pairing with `warm_peach` under `weathered_stone`, and `b2` stacks `precast_rcc` `chuna_painted` over `stained_cream`. Carriageways upgrade to `roads.seg.2l_7m_5m_dashed` and `service_5m_10m_plain` lined with tall avenue neem (`vegetation.tree.neem.tall_avenue`), golden-shower amaltas (`vegetation.tree.amaltas.boulevard`), magenta bougainvillea standards, cobra LED lamps, coaching/dairy/clinic boards, parked family hatchbacks and basket Activas, and 19 rooftop solar-tank and DTH clusters.
- **Vijay Vihar Builder-Flat Rows (`x ∈ [-1890, -1740], z ∈ [-940, -800]`; 592 placements, 379 wall panels):** Forming the south-central residential heart immediately north of Jagdamba Colony (`c5_8`), Vijay Vihar's 2–3 storey RCC builder flats break monotony by contrasting newly plastered blocks against weathered independent houses on every lane: `b39` lifts `pink_fresh` `chuna_cream` atop `raw_concrete`, `b148` crowns a `peeling_ochre` lower wall with fresh cream plaster, `b152` layers `lime_white` `pale_ochre` over `stained_cream`, and `b154` pairs `whitewash_worn` brick with `peeling_cream`. Forty-five rooftop tank-solar bundles, AC condensers, and DTH dishes articulate the skyline, while ground corners buzz with coaching, kirana, Saras dairy, salon, and mobile boards, half-open rolling shutters, `gali_utility_wall.a` meter boxes, a Makrana marble-domed Hanuman shrine (`street.misc.shrine.a`), a compact white-marble corner shrine (`street.misc.shrine.e`), a JMC green handpump, a golgappa chaat cart, and 22 parked Activas, Splendors, and hatchbacks.
- **Naya Khera North Gali Network (`x ∈ [-1740, -1600], z ∈ [-940, -800]`; 382 placements, 231 wall panels):** Tighter 6–9 m residential footprints wind eastward toward Papad Ke Hanuman Ji (`c6_7`/`c6_8`), where Stage 1 and Stage 2 aging sit shoulder-to-shoulder: `b35` pairs `chuna_white` and `chuna_cream` next to `b38`'s `jaipur_wash` brick and `grey_patch` masonry, while `b40` (`chuna_painted` RCC under `faded_jaipur`) and `b41` (`sun_ochre` under `peeling_cream`) step down into narrow lanes. Twenty-two JVVNL `alley_pcc_web.a` kunda-wire poles, `corner_junction.a` feeders, and household utility drops thread above narrow `narrow_140` and `weathered_240` home-front shutters, corner kirana and dairy boards, dusty Splendors and Activas, sindoor-red and ochre-plaster gali shrines (`street.misc.shrine.c`, `shrine.b`), two community handpumps (`handpump.a`, `handpump.i`), and a lane-mouth chai tapri.
- **Papad Ke Hanuman Ji Northern Approach & East Foothill Fringe (`x ∈ [-1760, -1600], z ∈ [-1120, -940]`; 223 placements, 74 wall panels):** East of Sugan Vihar, built plots thin rapidly as terrain approaches the Kishan Bagh dune fringe (`c6_7`). Remaining compounds such as `b7` (`whitewash_worn` base rising into `kiln_red` and `dusty_clay` brick), `b9` (`kiln_red` crowned with `warm_ivory` and `pale_ochre`), and `b10` (`whitewash_worn` under `weathered_stone` sandstone) adopt heavier masonry textures beside gravel-shouldered single-lane tracks (`roads.seg.1l_10m_gravel_shoulder`). Forty-six gnarled neem, courtyard peepal, dry kikar, and thorny ber/scrub placements blend the lane edges into foothill vegetation, punctuated by a rural ochre Hanuman shrine (`street.misc.shrine.d`), a community handpump (`handpump.h`), sodium streetlamps, and milk-can Hero Splendor motorcycles.
- **Northern Village-Fringe & Dairy Transition Plots (`x ∈ [-2000, -1600], z ∈ [-1200, -1120]`; 127 placements, 7 wall panels):** Bridging directly into `c5_6`'s semi-rural dairy and fodder compounds, only four large compound footprints (`b0`, `b542`, `b543`, `b544`) stand amid 66 open-scrub trees and thorny bushes (`neem.old_spreading`, `peepal.mature`, `kikar.dry_scrub`, `bush.thorny_scrub`, `bush.ber_thorny`). Here `b0` (`kiln_red` brick topped with `warm_ivory`), `b542` (`whitewash_worn` under `pale_ochre`), and `b544` (`warm_ivory` under `whitewash_worn`) anchor low rural enclosures served by a rusted dairy-yard handpump (`handpump.b`), a lime-washed roadside shrine, milk-can Splendors, and dusty CNG autos.

### Justified Footprint Demolitions (5 of 759 = 0.66%)

Five compact procedural footprints sitting squarely inside narrow road carriageways or acute intersection corners were intentionally omitted so every road segment remains collision-free (zero G3a overlaps):
- `b70` (`-1681.8, -832.2`, 8.4×10.3 m, 2F) in Naya Khera North where a tight lane bend clips across the footprint center.
- `b605` (`-1966.2, -985.0`, 5.2×6.0 m, 1F), `b622` (`-1956.6, -963.9`, 4.7×4.9 m, 2F), `b631` (`-1936.9, -929.4`, 5.9×7.1 m, 2F), and `b722` (`-1937.6, -843.0`, 4.8×4.8 m, 3F) along West Border Feeder pinch points where small OSM corner slivers intersect feeder road carriageways.

### Grounding Notes & Cross-Border Stitching

- **Local Jaipur Grounding:** Synthesized from `public/world/part2/z10/notes.md` and `fleet/reports/part1-w22-THEME.md` to reflect real north-Jaipur urban fabric along Vidyadhar Nagar Sector 6/9, AWHO Sugan Vihar, Vijay Vihar, Naya Khera North, and the northern approach toward Papad Ke Hanuman Ji and Kishan Bagh.
- **West Zone Seam (`x = -2000` → `z09` Sikar Road Industrial West):** All five west-exiting polylines (`rd0`, `rd2`, `rd3`, `rd14`, `rd16`) are stitched with road modules centered within 2.0 m of `x = -2000`, while all building and prop placements remain inset at `x >= -1999.4`.
- **Interior `z10` Seams (`z = -1200` → `c5_6`, `z = -800` → `c5_8`, `x = -1600` → `c6_7`):** Non-road structures and street props obey a strict 0.55 m interior clearance (`z ∈ [-1199.4, -800.6]`, `x <= -1600.6`), and all road and building AABBs along `z = -800` were cross-checked against `c5_8.json` with zero cross-chunk overlap.

## c6_8 — Kishan Bagh West & Papad Ke Hanuman Ji Foothills

Spanning the dramatic topographic step from `93 m` on the Naya Khera residential plain to `194.4 m` on Nahargarh's western cliff face, `c6_8` captures Jaipur's most vivid urban-to-escarpment transition. Its 688 procedural footprints pack tightly into the western two-thirds along the **Papad Ke Hanuman Ji Approach Road** and **Kishan Bagh West** galis before dissolving into dairy/fodder plots and roadless Aravalli scrub climbing east toward `c7_8`.

- **Naya Khera East Builder-Flat Pocket (`x ∈ [-1600, -1467], z ∈ [-800, -667]`, 169 footprints):** Replaced with 2–3 storey modern RCC builder flats (`walls_gates.wall.lime_white.*`, `precast_rcc.*`, `pink_fresh.*`) alternating `chuna_white`, `warm_ivory`, `mint_lime`, `ochre_painted`, and `warm_peach` facades so no two neighboring flats share identical paint. Multi-storey roofs carry Syntex tank-and-solar bundles (`rooftop.bundle.middleclass_tank_solar.a`), utility decks, DTH dishes, and AC outdoor units, while street corners feature coaching flex boards, e-Mitra signage, and parked Activa scooters.
- **Papad Ke Hanuman Ji Approach Bazaar (`x ∈ [-1600, -1467], z ∈ [-667, -533]`, 131 footprints):** Shifted the palette warmer (`ochre_wash`, `sun_ochre`, `jaipur_wash`, `peeling_cream`) to reflect the busier temple-approach market strip. Ground floors incorporate rolling shutters, crimson-striped awnings, kirana/dairy/pharmacy/chai boards, evening chai tapri and golgappa thelas, JVVNL overhead PCC power webs (`power_infra.bundle.alley_pcc_web.a`), and roadside Hanuman shrines.
- **Shankar Colony East & South Border (`x ∈ [-1600, -1467], z ∈ [-533, -400]`, 122 footprints):** Independent 2–3F plots in `raw_concrete`, `stained_cream`, `jodhpur_buff`, and `whitewash_worn` brick lining the southern feeder roads that stitch cleanly within 2 m of `z = -400` into `z14` (Nahargarh Fort & Jhotwara East).
- **Kishan Bagh West Gali Network (`x ∈ [-1467, -1333], z ∈ [-800, -667]`, 151 footprints):** Stepped down into older 1–2F semi-urban lanes built from `brick_painted`, `pink_peeling`, `mixed_patch`, and `stone_rubble` panels with narrower 5 m / gravel-shoulder lanes, timber kunda-tap power drops (`power_infra.bundle.wood_heritage_drop.a`), and Splendor motorcycles parked beside compound walls.
- **Foothill Village-Fringe & Dairy Edge (`x ∈ [-1467, -1325], z ∈ [-667, -400]`, 115 footprints):** Transitioned deliberately to rural Jaipur masonry (`kiln_red`, `burnt_terracotta`, `aravalli_buff` stone rubble, `weathered_stone` ashlar) accented by milk-delivery Splendors, a dry-hay bullock cart (`vehicles.bullock.cart.hay.a`), PHED handpumps, and rural solar streetlamps (`lights.post.solar.rural.a`).
- **Aravalli Western Escarpment (`x ∈ [-1333, -1200]`) & Coverage Notes:** The steep eastern rocky slope carries 85 elevation-banded trees and scrub (`neem.gnarled`, `neem.dry_sparse`, `ber_thorny`, `agave.flowering`, `grass.dry_patch`, `tree.dead.snag_a`). Building coverage stands at **685 / 688 (99.6%)**; only 3 ultra-tight carriageway-edge footprints (`b308`, `b379`, `b501`) were cleared to preserve clean road clearance without AABB collision, and all 68 `rd` polylines are covered continuously.

## c5_6 — Naya Khera North Dairy & Fodder Fringe

At the northernmost edge of Jhotwara West (`x ∈ [-2000, -1600]`, `z ∈ [-1600, -1200]`), the dense colonies of Naya Khera abruptly open onto flat grazing verges and large semi-rural dairy compounds. Two 6 m farm lanes (`rd0`, `rd1`) loop just north of the `c5_7` border to serve cattle sheds and bajra fodder godowns before the land rises toward the Nahargarh forest reserve (`z06`).

- **Dairy Compound `b0` (`-1785.8, -1223.9`) & Yard Ensemble:** Built as a single-storey `kiln_red` exposed-brick perimeter block (`walls_gates.wall.brick_red.h250_w3`) paired with an `aravalli_buff` stone-rubble west wing and a 4 m weathered-brown sliding iron rail gate (`walls_gates.gate.sliding_rail.bars_400`) sized for fodder tractors. Outside the gate sits a dry-hay bullock cart (`vehicles.bullock.cart.hay.a`) and a PHED blue village handpump (`street.utility.handpump.a`) for watering buffalo.
- **Caretaker & Fodder Storehouse `b1` (`-1775.5, -1215.8`):** Deliberately contrasted against `b0`'s raw red brick by plastering `b1` in `pale_ochre` lime stucco (`walls_gates.wall.lime_white.h250_w3`) with a `lime_repatch` mixed-masonry flank, a deep-green local Saras milk dairy board (`signage.shop.dairy.a`), a milk-can Splendor commuter (`vehicles.moto.splendor.milk.a`), and a brick-and-ochre roadside Hanuman chabutra (`street.misc.shrine.d`) at the lane fork.
- **Lanes, Lighting & Grazing Fringe:** Both `rd0` and `rd1` are paved with sun-bleached and dusty-dry road modules, lit at `sl0` and `sl1` by a rural solar lamp and a concrete sodium pole, and framed by 48 varied neem, thorny ber, agave, and dry-straw grass clusters along the real `tr` canopy footprint.

## c6_6 — Kishan Bagh North Sand-Dune Depression

This unbuilt 400 m square (`79–104 m` relative elevation) sits directly north of the Kishan Bagh village-fringe hamlet, where wind-blown Aravalli sand accumulates at the toe of the western slope. Zero procedural buildings or roads cross this chunk; its identity is pure semi-arid Jaipur desert-restoration ecology.

- **Kishan Bagh Dune Flora (54 placements):** Sampled across the real `tr` distribution with low-plain species dominating the western sand flats (`neem.mature`, `neem.young`, `amaltas.young`, `bush.lantana.low`) and drier `ber_thorny`, `thorny_scrub`, `agave.large`, and `dry_straw` grass taking over toward the eastern talus rise. Every placement varies in species, variant (`dusty_olive`, `pre_monsoon_dry`, `desert_olive`), scale, and azimuth so the hillside reads as organic scrub rather than an orchard grid.

## c6_7 — Kishan Bagh Foothill Hamlet & Dairy Edge

Where Naya Khera's eastern lanes terminate against the 194 m western escarpment of Nahargarh, seven distinct village-edge structures (`b0`–`b6`) cluster along eight narrow lanes (`rd0`–`rd7`). This is the sharpest urban-to-rural seam in `z10`: a three-storey modern builder flat (`b6`) stands just steps away from rubble-plinth cattle yards and a timber JVVNL feeder pole with kunda drops.

- **Eastern Cattle & Dairy Cluster (`b0`, `b1`, `b3`, `b4`):** Each homestead was authored with a distinct material register to break any cluster repetition—`b0` in `burnt_terracotta` kiln brick beside a JMC green handpump (`street.utility.handpump.c`); `b1` as a 28 m `warm_ivory` dairy shed with a sun-bleached hay bullock cart; `b3` as a 2F `ochre_painted` precast-and-cream farmhouse topped with a blue overhead utility tank and a maroon milk-delivery Splendor; and `b4` as a 46 m `aravalli_buff` stone-rubble plinth carrying a `whitewash_worn` brick upper storey with a Tata-grey DTH dish.
- **Western Naya Khera Seam (`b2`, `b5`, `b6`):** `b2` steps down to a 2F `stained_cream` / `chuna_white` family house with a black Syntex tank + solar heater; `b5` is a 1F `pink_repatch` corner kirana & tailoring shop fronted by a marigold kirana flex board and a green-striped shop awning; and `b6` rises 3 storeys in `mint_lime` / `chuna_painted` / `warm_peach` builder-flat panels crowned by a green Syntex solar bundle, with a dusty silver Activa parked out front.
- **Hamlet Infrastructure & Escarpment Scrub:** All 8 village lanes (`rd0`–`rd7`) are covered at 100%, lit by 8 varied rural solar, weathered cobra, and concrete sodium lamps (`sl0`–`sl7`), threaded by a creosote-brown timber JVVNL kunda-drop pole (`power_infra.bundle.wood_heritage_drop.a`) and a vermilion Hanuman stone shrine (`street.misc.shrine.c`), and backed by 52 Aravalli foothill trees and thorny bushes climbing east.

## c7_6 — Nahargarh Northwest Ravine & Dhok Woodland

Climbing from `79 m` in the northwest gully to `199.5 m` on the upper rocky shoulder, `c7_6` is steep, roadless Aravalli ravine terrain bordering `z06` (Nahargarh Upper Ridge Forest) to the north.

- **Elevation-Banded Ravine Ecology (52 placements):** Lower drainage pockets hold `neem.mature`, `peepal.young`, and `bush.ber_thorny` in `dusty_olive` foliage, while elevations above `125 m` shift deliberately to gnarled wind-pruned `neem.gnarled`, `peepal.winter_sparse`, sun-bleached `tree.dead.snag_a`, `fallen_log_a`, flowering agave, and parched `dry_straw` grass clumps anchored precisely to the steep heightfield.

## c7_7 — Kishan Bagh Upper Dunes & Aravalli Talus

Spanning `91.6–198.2 m` across the central escarpment face, `c7_7` bridges the sandy Kishan Bagh foothills and the barren quartzite rock shelves below Nahargarh's western bastions.

- **Talus Slope Vegetation (56 placements):** Distributed along natural `tr` contours using 13 dry-deciduous tree, scrub, agave, and dry-grass catalog assets with alternating `pre_monsoon_dry`, `dusty_olive`, `sun_stressed`, and `weathered_ochre` variants, leaving open rocky clearings where the terrain slope steepens.

## c7_8 — Nahargarh Western Escarpment Watchpost

Rising from `122.8 m` to `202.5 m` directly east of Kishan Bagh (`c6_8`), `c7_8` holds a single historical `red_sandstone` perimeter watchtower (`b0` at `-1050.0, -550.0`) guarding the western cliff approach to Nahargarh Fort.

- **Circular Watchtower `b0` & Cliff Breastworks:** Replaced the 5.6 m `red_sandstone` footprint with `heritage.fort.bastion.round.full.a` (`red_sandstone`, scale 1.1) flanked east and west by `aravalli_buff` and `grey_quartzite` rubble parapet wings (`walls_gates.wall.stone_rubble.*`) and a small saffron-sandstone hillside Bhaironji shrine (`street.misc.shrine.f`) beside the footpath, surrounded by 50 wind-swept ridge trees and thorny scrub.

## c8_6 — Nahargarh Western Ridge-Shoulder Woodland

Sitting high on the northwest shoulder of Nahargarh (`118.2–206.0 m`), `c8_6` is uninhabited rocky forest linking the western ravines (`c7_6`) to the upper ridge trail (`c9_6`) and `z06` to the north.

- **High-Ridge Woodland Mix (47 placements):** Emphasizes sparse, drought-hardy species—`neem.dry_sparse`, `neem.gnarled`, `peepal.winter_sparse`, `tree.dead.snag_a`, `bush.sprawling_thicket`, `agave.flowering`, and `grass.dry_med`—with varied rotations and scales so the skyline reads naturally from the Jhotwara plain below.

## c8_7 — Nahargarh Mid-Ridge Outpost Bastion

Across the rugged `91.6–205.3 m` saddle west of the Nahargarh ridge road, a solitary 4.7 m `red_sandstone` guard bastion (`b0` at `-550.0, -1050.0`) commands sightlines down into Kishan Bagh and Vidyadhar Nagar.

- **Square Guard Bastion `b0`:** Deliberately differentiated from `c7_8`'s round tower by authoring `b0` as `heritage.fort.bastion.square.full.a` (`red_sandstone`, scale 1.12), paired with a `karauli_red` sandstone ashlar curtain stub (`walls_gates.wall.sandstone_ashlar.h220_w3`) and a red-sandstone heritage chhatri lantern post (`lights.post.heritage.chhatri.a`), embedded in 50 rocky-saddle scrub and deadwood placements.

## c8_8 — Nahargarh Southwest Foothill Caretaker Hamlet

Tucked into a sheltered `122.8–206.4 m` pocket just west of the Nahargarh approach road (`c9_8`) and north of `z14`, two ochre hillside footprints (`b0`, `b1`) form a quiet caretaker and goat-herder hamlet.

- **Caretaker House `b0` (`-450.8, -669.4`) & Goat-Pen Outbuilding `b1` (`-458.9, -658.1`):** `b0` rises two storeys in `jodhpur_buff` sandstone ashlar below and `sun_ochre` weathered plaster above, topped with a classic white DTH dish; `b1` sits at a 90° courtyard angle in single-storey `warm_ochre_stone` rubble masonry. Between them sit an ochre sandstone sitting slab (`street.bench.stone.slab.a`), a weathered stone water standpost (`street.utility.tap.a`), and a striped-dhurrie charpai (`soft_cloth.bedding.sheet_charpai.a`), framed by 48 Aravalli slope trees and scrub.

## c9_6 — Nahargarh North Ridge Forest Trail

At the northeast corner of `z10` (`173.4–205.0 m`), a single 4 m unpaved forest ridge track (`rd0`, `cl=9`) clips across from `(-75.4, -1600.0)` on the `z06` northern border to `(0.0, -1559.4)` on the `z11` eastern border.

- **Ridge Track & Border Stitching:** Covered `rd0` at 100% with narrow `roads.seg.1l_5m_plain` and `roads.seg.1l_10m_gravel_shoulder` modules terminating within 2 m of both `z = -1600` (`z06`) and `x = 0` (`z11`), surrounded by 50 upper-crest neem, snag, agave, and dry-grass placements.

## c9_7 — Nahargarh Ridge Road North & Square Watchtower

Carrying the paved 6 m **Nahargarh Fort Western Ridge Road** (`rd0`) from `(0.0, -1123.0)` on the `z11` border south to `(-126.9, -800.0)` into `c9_8`, this chunk pairs historic fort-perimeter stone defense with modern hill-road lighting.

- **Ridge Road & Lighting (`rd0`, `sl0`–`sl13`):** Covered the entire 36-sample hill road at 100% with sun-bleached and dusty-dry road modules, flanked by 14 alternating hexagonal heritage lanterns (`lights.post.heritage.lantern.hex.a`), classic sodium poles, and integrated solar lamps (`sl0`–`sl13`) offset cleanly off the carriageway.
- **Ridge Watchtower `b0` (`-250.0, -1050.0`):** Authored as `heritage.fort.bastion.square.full.a` (`red_sandstone`) with a `dholpur_pink` ashlar wing wall, overlooking the western valley amidst 48 upper-ridge scrub and neem placements.

## c9_8 — Nahargarh Ridge Road South & Chhatri Lookout

The southeastern gateway of `z10` (`111.0–205.4 m`), where the **Nahargarh Fort Approach Ridge Road** (`rd0`) runs from `(-126.9, -800.0)` south to `(-265.5, -400.0)` to stitch directly into `z14` (Nahargarh Fort & Jhotwara East).

- **Lookout Chhatri `b0` (`-303.0, -527.1`):** Contrasted against `c9_7`'s solid square watchtower by composing `b0` as an open four-pillar `red_sandstone` ridge chhatri (`heritage.chhatri.dome4.a`, scale 1.1) paired with a `karauli_red` stone viewing bench (`street.bench.stone.slab.d`) facing sunset over Jhotwara and Vidyadhar Nagar.
- **Approach Road & 18 Ridge Lamps (`rd0`, `sl0`–`sl17`):** Covered all 44 road samples at 100% right up to the `z = -400` border (`z14`), lined with 18 bronze-patina heritage lanterns, graphite/Jaipur-pink sodium lamps, and solar posts along the real `sl` coordinates, plus 48 Aravalli ridge-slope trees and scrub.


---

## Pass 2 — GTA-6 Multi-Layered Architectural & Interior Upgrade (17,505 placements across 20 categories)

Following quality review of Pass 1 (8,593 placements / 13 categories), every chunk in `z10` was rebuilt to true multi-storey street-level Jaipur richness while keeping 100% road coverage and improving building coverage to **99.73% (2,553 / 2,560)**:

- **Multi-storey recessed-balcony builder flats (`c5_8`, `c5_7`, `c6_8`):** Ground-floor bays now feature **1,424** corrugated kirana rolling shutters, collapsible apartment stairwell gates, and carved/panel wooden doors (`walls_gates.gate.*`, `doors.*`), crowned by **806** cantilevered SS-glass/chevron balconies, RCC corbel chajjas, and concrete jali railings (`stairs_balconies.*`), **534** upper-floor aluminium casement windows, iron security grills, and batten shutters (`windows.*`), and recessed 2nd–3rd storey painted plaster elevations (`theme.wall.*` — 34 distinct Jaipur modern/weathered plaster & brick finishes).
- **Furnished street-level interiors (`market.*`, `glass.*`, `furniture.*`, `decor.*`):** **735+** ground-floor retail and residential interiors placed inside enclosed ground bays — wooden kirana cash counters, floor-level galla boxes, curved-glass bakery/namkeen showcases, stationery/book racks, stacked grain bori sacks, coaching-room study desks/chairs/stools, and village courtyard jute/bamboo charpais.
- **Rooftop living layer (`rooftop.*` — 2,446 placements):** RCC stairwell mumties, 500L–2000L Sintex tanks, solar water-heater/PV arrays, split-AC outdoor condensers, DTH dishes, T-post clotheslines, and brick parapets.
- **Gali-level infrastructure & corner shrines (`power_infra.*`, `street.*`, `micro_details.*`, `heritage.*`):** JVVNL 250kVA plinth & 100kVA pole transformers, PCC kunda crossing webs, municipal dalao waste points, India Mark-II handpumps, exterior PVC monsoon downpipes, corner Hanuman/Shiv chabutra shrines with brass aarti thalis, and 311 parked Activas, milk-can Splendors, autos, bicycles, and tarpaulin-covered hatchbacks.
- **Lush Kishan Bagh Dunes, Village Dairy Fringe & Nahargarh Western Ridge (`c5_6`, `c6_6`–`c9_8`):** Expanded native Aravalli vegetation & quartzite boulder outcroppings to **2,716** placements (`vegetation.*`), upgraded village dairy/fodder compounds (`c5_6`, `c6_7`) with GI-sheet/brick enclosures, Mangalore tile roofs, hay bullock carts, milk Splendors, fodder sacks, and Papad Ke Hanuman Ji approach shrine, and enriched the Nahargarh ridge bastions (`c7_8`, `c8_7`, `c9_7`) and hero 4-pillar lookout chhatri (`c9_8`) with flanking sandstone curtain walls, deep stambh, heritage hex lanterns, and valley-overlook benches.
- **Remaining 7 G2 road-pinch demolitions (reduced from 15 to 7):** `c5_7` (`b605`, `b631`) and `c5_8` (`b205`, `b207`, `b321`, `b402`, `b418`) — tiny footprints whose polygons intersect active gali right-of-ways; left clear to preserve unobstructed street passage.


---

## Pass 3 — Full 4-Sided Enclosure, 22-Category Depth & Named Hero Chowk Dioramas (21,047 placements | 514 unique refs | 100.0% building coverage)

- **100.0% Building Coverage (2,560 / 2,560 — zero G2 demolitions across all 15 chunks):** Every single procedural building footprint in `z10` is now replaced with a reasoned, multi-part placement (`c5_8`: 1,098/1,098, `c5_7`: 759/759, `c6_8`: 688/688, `c6_7`: 7/7, `c5_6`: 2/2, `c8_8`: 2/2, `c7_8`/`c8_7`/`c9_7`/`c9_8`: 1/1 each).
- **4-Sided Enclosed Multi-Storey Architecture + Flat Terrace Slabs:** Added left/right return enclosure walls, broken-glass compound-wall coping (`walls_gates.coping.bottle_glass.*`), flat lime-terrace roof slabs (`theme.roof.lime_terrace.cracked`), Kota-stone entrance steps & IPS thresholds (`interior_arch.*`), rooftop 4G/5G telecom tri-sector towers (`power_infra.telecom.*`), and potted terracotta/cement veranda plants (`vegetation.potted.*`).
- **Multi-Item Furnished Street-Level Interiors (22/22 catalog categories):** Paired ground-floor kirana counters, galla boxes, curved-glass bakery showcases, coaching study desks/chairs, and village charpais with companion Indian household/retail storage (`kitchen_bath.storage.atta_drum_20kg`, `barni`, `broom`).
- **6 Named Hand-Crafted Hero Micro-Dioramas:**
  1. **Vidyadhar Nagar Sector 6–9 Gated Entry & Auto Stand (`c5_8` SW, `-1910, -455`):** Boom barrier, covered auto-rickshaw stand, JCTSL bus-stop pole, CCTV warning sign, morning commuter chai tapri & Nilkamal stool.
  2. **Shankar Colony Corner Hanuman Chabutra & Peepal Chowk (`c5_8` SE, `-1665, -475`):** Brass bell archway, sandstone deep stambh, brass aarti thali, lit brass diya, cast-iron sitting bench, and India Mark-II handpump.
  3. **Naya Khera Coaching Chowk (`c5_7` central, `-1795, -960`):** JVVNL 250kVA plinth transformer + HV danger plate, JEE/NEET textbook stall, coaching poster wall, student chai tapri & plank bench.
  4. **Jagdamba Colony Active Builder-Flat Construction Site (`c5_7` N, `-1730, -1125`):** Stacked cement-bag street barriers, corner municipal dalao waste bay, and PCC kunda cable drop web.
  5. **Vivekanand Colony Bazaar & Auto Stand (`c6_8` W, `-1515, -530`):** Covered auto-stand shelter, Jaipur colony bus route board, fruit bicycle cart, and bazaar handpump.
  6. **Papad Ke Hanuman Ji Approach Roadside Shrine Complex (`c6_7`, `-1455, -960`):** Brass bell archway, tall sandstone deep stambh, carved amalaka-kalash finial, brass aarti thali, earthenware diya row, and pilgrim handpump.


---

## Pass 4 — Bespoke `handmade_z10` Hero Recipes & Dense Street-Level Micro-Detail Layer (22,803 placements | 653 unique refs)

- **4 Bespoke `handmade_z10` Catalog Recipes (`public/assets/objects/catalog/handmade_z10/`, SPEC §6 — `qa_objects.py --category handmade_z10` PASS 0 errors / 0 warnings):**
  1. `handmade_z10.flat.jhotwara_3fl_balcony` (hero, 208/72/48 tris, 4 modern Jaipur paint variants) — 3-storey boxy Jhotwara RCC builder flat with recessed SS-glass balconies, ground shutter, chajja, RCC mumty & black Sintex tank.
  2. `handmade_z10.shop.naya_khera_kirana` (detail, 108/84/72 tris, 4 shop variants) — Corner Naya Khera kirana/coaching shopfront with half-raised rolling shutter, Kota plinth step, striped awning, flex fascia board & built-in counter.
  3. `handmade_z10.village.kishan_bagh_dairy_shed` (detail, 96/60/60 tris, 3 rural variants) — Kishan Bagh village-fringe mud-and-brick cattle/fodder shed with corrugated GI tin roof and brick manger trough.
  4. `handmade_z10.shrine.jhotwara_hanuman_chabutra` (detail, 156/84/60 tris, 3 shrine variants) — Neighborhood corner Hanuman chabutra shrine with stepped sandstone platform, sindoor-ochre alcove, brass kalash finial & bell.
- **Dense Street-Level Micro-Detail Enrichment (+1,756 placements across `c5_8`, `c5_7`, `c6_8`):**
  - `micro_details` expanded to **681** (Jaipur wall-wear, chalk scribbles, cable trenches, bollards, CCTV, cement jaali vents, monsoon downpipes).
  - `lights` expanded to **425** (glowing evening shopfront strip lights, awning pendants, gate bollards, colony lamps & ridge hex lanterns).
  - `power_infra` expanded to **334** (PCC poles, wall cable tangles, broadband ONT boxes, JVVNL transformers, kunda webs & 5G telecom sectors).
  - `vehicles` expanded to **449**, `decor` to **266** (desert coolers, lamps, devotional accents), `soft_cloth` to **231** (hanging clotheslines, blockprint curtains, car covers), and `street` to **195** (dalao waste bays, handpumps, benches, barriers).


---

## Orchestrator Integration Addendum (V0.19.0 merge — 2026-12-11)

The fleet review found this zone's four bespoke `handmade_z10` recipes authored but
never deployed. The orchestrator hand-placed all four (each position chosen from the
dossier's own documented intent and the surrounding composition; AABB-verified, ground
snapped, gate-clean):

1. `handmade_z10.village.kishan_bagh_dairy_shed` (variant `brick_gi_blue`) at
   (-1781.5, -1222.5) in `c5_6` — the buffalo-milking shed for the Papad Ke Hanuman Ji
   village dairy compound the b0/b1 fodder walls enclose.
2. `handmade_z10.shrine.jhotwara_hanuman_chabutra` (`vermilion_sindoor`) at
   (-1795.5, -1226.0) in `c5_6` — Tuesday-offering street shrine at the dairy-lane bend.
3. `handmade_z10.shop.naya_khera_kirana` (`coaching_yellow`) at (-1927.7, -754.7) in
   `c5_8` — corner kirana & coaching-materials bay at the Coaching Chowk pavement.
4. `handmade_z10.flat.jhotwara_3fl_balcony` (`mint_jhotwara`) at (-1664.4, -702.1) in
   `c5_8` — 2010s RCC builder-flat infill on the clearest empty gali pocket.

Zone placement count is now 22,807; `qa_zones.py --zone z10` exits 0 (0 errors).

## Part 5 Rebuild (Work Order 6 — Jhotwara West & Village Fringe)

### Look Bible & Architectural Identity
- **Zone Signature:** Jaipur's transitional northwest village fringe — where Vidyadhar Nagar / Naya Khera 2–3F RCC builder flats (`chuna` cream, weathered ivory, mint sage, raw RCC) step down into Kishan Bagh sand-dune dairy/fodder yards, a working brick kiln (`bhatta`), roadside chai/puncture shacks, and the Aravalli / Nahargarh western red-sandstone escarpment.
- **Enclosed 4-Walled Rebuild (`handmade_p5w6`):** Replaced 2,252 hollow 2D `theme.wall.*` panel stacks across `z10` with 14 custom multi-part enclosed recipes (`builder_flat_3f`, `builder_flat_2f`, `kirana_shop_2f`, `colony_house_1f`, `village_hut_stone`, `narrow_house_2f`, `compact_shop_1f`, plus 5 village-fringe hero setpieces, dressed sandstone plinth pads, and stepped compound walls) textured with 6 bespoke 64x64 procedural materials.
- **Ground & Burial Remediation:** Every road slab and root structure was re-grounded using exact 10 m ground-mesh interpolation (`groundMeshHeightAt`) with DEM clamp and 10 m-vertex nudging, dropping road center-burial (`Bmid`) from 54 (3.34%) to 0 (0.00%), road center-float (`Fmid`) from 72 (4.46%) to 7 (0.47%), root burial (`rootB`) from 205 (5.68%) to 13 (0.37%), and root float (`rootF`) from 67 (1.85%) to 32 (0.90%).
- **QA & Night Lighting:** Eliminated all 2,923 baseline `qa_zones.py` errors (2,335 G1 variant errors, 588 G3 physical overlap/grounding errors, 2 G6 errors) down to **0 errors** across 10,110 placements, and added warm sodium/LED/solar/heritage night pools across colony intersections, hero yards, shrines, and ridge approaches.
