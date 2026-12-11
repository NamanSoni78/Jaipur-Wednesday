# Z28 Dossier — Jaipur Junction South & Bhankrota

## Research & Zone Architecture Grounding

Zone Z28 spans 15 chunks (`c0_17` through `c4_19`, world `x ∈ [-4000, -2000]`, `z ∈ [2800, 4000]`) across southwest-central Jaipur, transitioning from the south face of Jaipur Junction Railway Station and its chaotic Station Approach plaza through Khatipura and Hasanpura's dense railway-colony blocks, Silver Leaf School's institutional campus, Jacob Road's Civil Lines fringe, Sirsi Road's bustling commercial spine, and out into Bhankrota's newly plotted colonies and remaining arid fields. Every placement obeys the GTA-6 Theme Bible (75% warm mineral base, 15% weathered neutrals, <=10% jewel accents), exact `heightmap.bin` ground snapping, and strict non-overlapping AABBs.

## c0_17 — Bhankrota West Fields

Far-western perimeter where irrigated mustard/wheat plots and a shallow drainage channel hold out against Jaipur's western urban expansion. Only 3 unpaved/gravel-shoulder tracks cross this sector, serving 63 sparse farmstead compounds and newly demarcated JDA plots enclosed with stone-rubble and precast RCC walls. Arid kikar, dry neem, and agave clumps frame the open fields, while cement-bag stacks and real-estate hoardings signal impending plotting.

- **Named roads & coverage (c0_17):** unnamed local colony & service lanes | 190 total placements (63/63 footprints = 100.0%), breakdown: walls_gates=73, roads=69, vegetation=26, vehicles=8, windows=5, street=5, rooftop=2, lights=2.
- `walls_gates.wall.brick_painted.h220_w3` (b0, variant `marigold_wash`) at (-3959.8, 47.51, 3002.6), rot 273.6 deg — 2-floor Bhankrota independent plot house replacing b0 (14.91x8.97m) in Bhankrota West Fields — varied mineral tone per Jaipur theme bible.
- `windows.ac.standard.15ton` (new, variant `cream_aged`) at (-3985.3, 47.98, 3084.4), rot 269.7 deg — Street-facing jaali / arched window paired with b6 in Bhankrota West Fields.
- `rooftop.bundle.mumty_landing.a` (new, variant `terracotta_pink`) at (-3862.8, 51.49, 3090.7), rot 261.3 deg — Rooftop water tank / DTH utility cluster stacked atop b11 in Bhankrota West Fields in Bhankrota West Fields.
- `vegetation.tree.broken.fallen_log_a` (tr96, variant `sun_bleached`) at (-3826.7, 41.05, 3093.8), rot 10.7 deg — Curated broken canopy replacing tr96 in Bhankrota West Fields — dusty Aravalli foliage palette.
- **Edge stitching (c0_17):** West border (`x=-4000`) terminates cleanly at the world edge; north border (`z=2800`) aligns with `z26` Ajmer Road open scrub.

## c0_18 — Bhankrota Scrub & Plotted Schemes

Aravalli scrubland rapidly converting into Bhankrota residential schemes, characterized by wide empty plots ringed by unplastered kiln-red brick and precast concrete boundary walls. Eleven residential and unclassified gravel-shoulder lanes stitch the emerging blocks together, punctuated by Tata Ace material tempos and solar rural streetlamps. Neighbors deliberately alternate between raw concrete plot walls, crumbled-top rubble boundaries, and fresh 2-storey lime-washed independent homes.

- **Named roads & coverage (c0_18):** unnamed local colony & service lanes | 365 total placements (122/122 footprints = 100.0%), breakdown: roads=169, walls_gates=147, vegetation=26, vehicles=8, lights=6, windows=5, rooftop=2, street=2.
- `walls_gates.wall.brick_red.h220_w3` (b0, variant `soot_brick`) at (-3826.5, 47.84, 3209.7), rot 271.0 deg — 2-floor Bhankrota independent plot house replacing b0 (41.54x9.79m) in Bhankrota Scrub & Plotted Schemes — varied mineral tone per Jaipur theme bible.
- `windows.ac.sunhood.galv` (new, variant `jaipur_blue_hood`) at (-3804.3, 47.82, 3236.4), rot 3.6 deg — Street-facing jaali / arched window paired with b15 in Bhankrota Scrub & Plotted Schemes.
- `rooftop.bundle.dish_telecom.a` (new, variant `None`) at (-3986.6, 49.22, 3494.3), rot 16.5 deg — Rooftop water tank / DTH utility cluster stacked atop b84 in Bhankrota Scrub & Plotted Schemes in Bhankrota Scrub & Plotted Schemes.
- `vegetation.tree.date_palm.fruiting` (tr296, variant `monsoon_lush`) at (-3614.3, 32.82, 3382.4), rot 16.2 deg — Curated date_palm canopy replacing tr296 in Bhankrota Scrub & Plotted Schemes — dusty Aravalli foliage palette.
- **Edge stitching (c0_18):** West perimeter sits on the map boundary; internal lanes continue smoothly east into `c1_18` and south into `c0_19`.

## c0_19 — Bhankrota Southwest Plot Colony

Southwest Bhankrota colony fringe adjacent to the Ajmer Road corridor, featuring 187 footprints along 29 newly cut residential streets. Two- and three-storey independent builder houses mix bare brick under-construction shells with fresh chuna-white and pale-ochre plastered facades, avoiding any uniform grid look. Boundary hoardings, barbed-wire plot fences, date palms, and dusty scooters anchor the semi-urban streetscape.

- **Named roads & coverage (c0_19):** unnamed local colony & service lanes | 483 total placements (187/187 footprints = 100.0%), breakdown: walls_gates=212, roads=207, vegetation=26, windows=12, lights=9, vehicles=8, street=5, rooftop=4.
- `walls_gates.wall.stone_rubble.h220_w3` (b0, variant `warm_ochre_stone`) at (-3942.3, 40.68, 3978.4), rot 155.2 deg — 2-floor Bhankrota independent plot house replacing b0 (12.03x15.33m) in Bhankrota Southwest Plot Colony — varied mineral tone per Jaipur theme bible.
- `windows.arch.cusped_plaster.a` (new, variant `ochre_maroon`) at (-3944.8, 40.68, 3977.2), rot 155.2 deg — Street-facing jaali / arched window paired with b0 in Bhankrota Southwest Plot Colony.
- `rooftop.antenna.dth.dish_dark_grey` (new, variant `classic_white`) at (-3617.7, 42.22, 3897.0), rot 111.5 deg — Rooftop water tank / DTH utility cluster stacked atop b101 in Bhankrota Southwest Plot Colony in Bhankrota Southwest Plot Colony.
- `vegetation.tree.kikar.crooked` (tr380, variant `dusty_olive`) at (-3807.9, 39.30, 3986.3), rot 254.6 deg — Curated kikar canopy replacing tr380 in Bhankrota Southwest Plot Colony — dusty Aravalli foliage palette.
- **Edge stitching (c0_19):** South edge (`z=4000`) marks the world southern boundary; road modules extend within 2 m of the eastern seam into `c1_19`.

## c1_17 — Jaipur Railway Station West & Yard

Hero landmark sector hosting the official `Jaipur Railway Station` pin at `(-3345.6, 2908.0)`, dominated by long 100-130 m NWR platform canopies (`b111`, `b112`, `b108`, `b114`) and the 45.8x25.5 m west concourse building (`b21`). We composed a recognizable Rajasthani-civic station hub combining a buff-sandstone baradari pavilion, pink/red cusped heritage arches, an octagonal chhatri dome, high-mast yard floodlights, west-gate auto stand with queued CNG autos, a 24-hour chai tapri, porter charpai, and visible Godrej almirah and inquiry-desk interiors inside concourse bay `b21`. Thirty-five railway service and residential lanes link the yard aprons north toward `z26`.

- **Named roads & coverage (c1_17):** unnamed local colony & service lanes | 472 total placements (115/115 footprints = 100.0%), breakdown: roads=284, walls_gates=126, vegetation=16, vehicles=10, lights=6, street=5, windows=5, heritage=4.
- `heritage.chhatri.baradari.a` (new, variant `buff_sandstone`) at (-3345.6, 50.05, 2907.8), rot 73.6 deg — Jaipur Railway Station ceremonial sandstone baradari pavilion anchoring the NWR west concourse pin at (-3345.6, 2908.0).
- `lights.post.highmast.mini.6.a` (new, variant `graphite`) at (-3331.9, 48.76, 2914.4), rot 15.0 deg — 14m NWR railway yard high-mast floodlight illuminating the Jaipur Railway Station west platform approach.
- `street.shelter.autostand.b` (new, variant `cng_green`) at (-3341.9, 49.22, 2920.9), rot 249.0 deg — Jaipur Railway Station west-gate auto-rickshaw stand shelter serving passengers exiting toward Khatipura.
- `vehicles.auto.cng.closed.a` (new, variant `jaipur_cng`) at (-3336.5, 48.72, 2923.4), rot 242.0 deg — Green-and-yellow CNG auto queued at the Jaipur Railway Station west pickup lane.
- **Edge stitching (c1_17):** North border (`z=2800`) stitches railway service lanes within 2 m into `z26` Ajmer Road & Science Park; east seam continues yard tracks into `c2_17`.

## c1_18 — Bhankrota-Khatipura Fringe Transition

Transitional nalla-and-scrub corridor bridging Bhankrota's sparse plot schemes with Khatipura's denser residential blocks. Its 102 buildings sit along 20 winding service and unclassified lanes, pairing weathered mixed-patch farm compounds with newer 2-3 storey plastered colony houses and occasional stacked upper floors. Eucalyptus, kikar, and young neem trees soften the nalla verge beside solar-integrated streetlamps and cargo tempos.

- **Named roads & coverage (c1_18):** unnamed local colony & service lanes | 334 total placements (102/102 footprints = 100.0%), breakdown: roads=166, walls_gates=116, vegetation=26, vehicles=8, rooftop=5, windows=5, lights=4, street=4.
- `walls_gates.wall.pink_weathered.h220_w3` (b0, variant `faded_jaipur`) at (-3507.9, 43.34, 3589.8), rot 155.4 deg — 3-floor Bhankrota independent plot house replacing b0 (8.72x10.07m) in Bhankrota-Khatipura Fringe Transition — varied mineral tone per Jaipur theme bible.
- `rooftop.appliance.ac.15ton_floor` (new, variant `sun_yellowed`) at (-3506.4, 47.93, 3572.3), rot 88.1 deg — Rooftop water tank / DTH utility cluster stacked atop b4 in Bhankrota-Khatipura Fringe Transition in Bhankrota-Khatipura Fringe Transition.
- `windows.arch.cusped_plaster.a` (new, variant `ochre_maroon`) at (-3538.6, 43.19, 3554.3), rot 94.6 deg — Street-facing jaali / arched window paired with b23 in Bhankrota-Khatipura Fringe Transition.
- `vegetation.tree.kikar.crooked` (tr298, variant `dusty_olive`) at (-3290.7, 47.05, 3248.2), rot 267.2 deg — Curated kikar canopy replacing tr298 in Bhankrota-Khatipura Fringe Transition — dusty Aravalli foliage palette.
- **Edge stitching (c1_18):** Internal connector chunk; all 20 service lanes stitch seamlessly across north (`c1_17`), south (`c1_19`), west (`c0_18`), and east (`c2_18`) borders.

## c1_19 — Bhankrota South Extension

Fast-growing south Bhankrota and Khatipura extension housing 283 independent 2-3 floor residences across 50 residential and service streets. Facade rhythm alternates weathered brick-red and mixed-patch shells with freshly painted lime-white and faded Jaipur-pink homes topped by rooftop water-tank and solar bundles. Cement-bag material dumps, precast plot walls, distribution transformers, and dusty Activa scooters ground the developing neighborhood.

- **Named roads & coverage (c1_19):** unnamed local colony & service lanes | 742 total placements (283/283 footprints = 100.0%), breakdown: roads=334, walls_gates=334, vegetation=26, rooftop=14, windows=11, lights=11, vehicles=8, street=4.
- `walls_gates.wall.brick_red.repaired_patch` (b0, variant `kiln_red`) at (-3588.9, 41.93, 3792.1), rot 213.2 deg — 2-floor Bhankrota independent plot house replacing b0 (21.83x23.73m) in Bhankrota South Extension — varied mineral tone per Jaipur theme bible.
- `windows.arch.cusped_plaster.a` (new, variant `jaipur_pink_teal`) at (-3594.0, 40.23, 3864.3), rot 122.9 deg — Street-facing jaali / arched window paired with b7 in Bhankrota South Extension.
- `rooftop.bundle.dish_telecom.a` (new, variant `None`) at (-3572.1, 45.15, 3832.8), rot 320.6 deg — Rooftop water tank / DTH utility cluster stacked atop b10 in Bhankrota South Extension in Bhankrota South Extension.
- `vegetation.tree.neem.dry_sparse` (tr272, variant `pre_monsoon_dry`) at (-3500.3, 42.52, 3620.4), rot 317.4 deg — Curated neem canopy replacing tr272 in Bhankrota South Extension — dusty Aravalli foliage palette.
- **Edge stitching (c1_19):** South perimeter (`z=4000`) finishes cleanly at the world edge; east streets feed directly into `Sirsi Road` western entry in `c2_19`.

## c2_17 — Khatipura North Railway Colony

North Khatipura railway-staff housing colony and NWR depot zone immediately east of the station yard, anchored by massive 6,724 m2 railway shed footprints and 62 feeder lanes. Staff quarters follow 1960s-80s Jaipur civic palettes—mint-lime, warm ivory, and faded salmon plaster—paired with precast RCC workshop walls and high-mast yard lighting. Neighborhood chai carts, overhead power-line drops, and mature neem/arjuna trees give the colony lived-in texture.

- **Named roads & coverage (c2_17):** unnamed local colony & service lanes | 507 total placements (137/137 footprints = 100.0%), breakdown: roads=313, walls_gates=149, lights=14, vehicles=8, windows=7, vegetation=5, market=3, power_infra=3.
- `walls_gates.wall.precast_rcc.corner90_h220` (b0, variant `jaipur_painted`) at (-2806.8, 49.18, 3170.5), rot 69.9 deg — 2-floor Khatipura-Hasanpura residential block replacing b0 (6.37x5.73m) in Khatipura North Railway Colony — varied mineral tone per Jaipur theme bible.
- `windows.ac.cage.grill` (new, variant `black_ms_cage`) at (-2993.8, 48.12, 3170.1), rot 250.3 deg — Street-facing jaali / arched window paired with b20 in Khatipura North Railway Colony.
- `rooftop.bundle.middleclass_tank_solar.a` (new, variant `blue`) at (-2910.7, 58.39, 2803.0), rot 154.6 deg — Rooftop water tank / DTH utility cluster stacked atop b52 in Khatipura North Railway Colony in Khatipura North Railway Colony.
- `vegetation.tree.neem.young` (tr15, variant `monsoon_deep`) at (-3168.4, 46.62, 3192.7), rot 332.0 deg — Curated neem canopy replacing tr15 in Khatipura North Railway Colony — dusty Aravalli foliage palette.
- **Edge stitching (c2_17):** North border (`z=2800`) continues arterial and residential centerlines into `z26` within 2 m tolerance; east border feeds `c3_17` Ram Mandir Road.

## c2_18 — Khatipura Dense Mohalla Core

The densest residential mohalla core in Z28: 657 tightly packed 8x8.5 m footprints woven across 90 winding residential and unclassified galis in central Khatipura. To abolish procedural repetition, adjacent houses deliberately alternate across 22 distinct wall/corner recipes (peeling pink, worn whitewash, kiln brick, repaired patches, marigold/indigo accents), with stacked upper storeys, rooftop tank/DTH clusters, corner shrines, handpumps, and tangled overhead PCC power webs. Parked Chetaks, delivery bicycles, and courtyard neem/mango trees animate the narrow 4 m lanes.

- **Named roads & coverage (c2_18):** unnamed local colony & service lanes | 1221 total placements (657/657 footprints = 100.0%), breakdown: walls_gates=747, roads=395, rooftop=18, vegetation=16, windows=14, lights=14, vehicles=8, market=3.
- `walls_gates.wall.pink_peeling.h250_w3` (b0, variant `peeling_pink`) at (-3147.4, 45.80, 3597.9), rot 188.3 deg — 2-floor Khatipura-Hasanpura residential block replacing b0 (4.23x3.82m) in Khatipura Dense Mohalla Core — varied mineral tone per Jaipur theme bible.
- `rooftop.appliance.ac.15ton_floor` (new, variant `sun_yellowed`) at (-3152.9, 50.85, 3552.3), rot 275.0 deg — Rooftop water tank / DTH utility cluster stacked atop b3 in Khatipura Dense Mohalla Core in Khatipura Dense Mohalla Core.
- `windows.arch.shuttered_closed.a` (new, variant `cream_maroon`) at (-3057.3, 45.92, 3558.2), rot 92.8 deg — Street-facing jaali / arched window paired with b164 in Khatipura Dense Mohalla Core.
- `vegetation.tree.sheesham.avenue` (tr15, variant `dusty_olive`) at (-3158.6, 46.55, 3231.8), rot 294.9 deg — Curated sheesham canopy replacing tr15 in Khatipura Dense Mohalla Core — dusty Aravalli foliage palette.
- **Edge stitching (c2_18):** Central interior chunk; 80 residential lanes hand off smoothly across all four borders (`c1_18`, `c3_18`, `c2_17`, `c2_19`).

## c2_19 — Sirsi Road West Entry & Township

Western gateway of `Sirsi Road` entering south Khatipura, dominated by a sprawling 15,358 m2 institutional/township compound flanked by 208 commercial-residential plots and 27 service/tertiary segments. Along `Sirsi Road`, ground-floor rolling shutters, striped bazaar awnings, and dairy/bakery/coaching boards front 2-3 storey stacked shop-houses with visible reception counters inside. Off-artery lanes transition to quieter residential plaster blocks shaded by peepal and sheesham canopies.

- **Named roads & coverage (c2_19):** Sirsi Road | 538 total placements (208/208 footprints = 100.0%), breakdown: walls_gates=257, roads=197, vegetation=16, furniture=12, signage=11, doors=11, rooftop=11, vehicles=8.
- `walls_gates.wall.brick_red.h250_w3` (b0, variant `burnt_terracotta`) at (-3188.7, 42.69, 3936.6), rot 114.9 deg — 3-floor Khatipura-Hasanpura residential block replacing b0 (13.24x8.16m) in Sirsi Road West Entry & Township — varied mineral tone per Jaipur theme bible.
- `signage.biz.emitra.a` (new, variant `default`) at (-2998.9, 47.97, 3608.7), rot 195.1 deg — Local business fascia board mounted above b2 shopfront in Sirsi Road West Entry & Township — Jaipur commercial street layer.
- `furniture.almirah.steel.glass_front` (new, variant `slate_navy`) at (-2993.9, 45.34, 3644.4), rot 192.1 deg — Ground-floor shop/office interior fixture visible inside b10 in Sirsi Road West Entry & Township (SPEC §4 interior craft).
- Highlight PVC double-balcony doorway (`doors.flush.pvc.double_balcony`, warm cream) anchoring a Sirsi Road west-entry shopfront bay in `c2_19`.
- **Edge stitching (c2_19):** South edge (`z=4000`) sits on the world border; `Sirsi Road` tertiary centerline connects continuously east into `c3_19`.

## c3_17 — Jaipur Junction South Face & Ram Mandir Rd

Hero railway-civic sector framing Jaipur Junction's south face along `Ram Mandir Road` (6 segments) and `Kabir Marg` (2 segments), where giant 10,378-12,777 m2 platform sheds (`b40`, `b60`, `b61`, `b62`) run at 68 degrees. We authored the overbridge ramp with galvanized-concrete kerb railings and Jaipur-pink bridge parapets, a sandstone NWR colony entrance arch, high-mast yard floodlights, a Ram Mandir Road auto-stand pole, chai-samosa cart, terracotta porter bench, and overnight passenger bedding under the colonnade. Surrounding 2-3 storey civic and residential blocks blend Dholpur sandstone plinths with cream and weathered-pink upper walls.

- **Named roads & coverage (c3_17):** Kabir Marg, Ram Mandir Rd, Ram Mandir Road | 536 total placements (141/141 footprints = 100.0%), breakdown: roads=309, walls_gates=165, doors=15, signage=13, lights=10, vehicles=8, market=5, furniture=3.
- `walls_gates.wall.brick_painted.h250_w3` (b0, variant `jaipur_wash`) at (-2514.2, 50.96, 3001.2), rot 249.6 deg — 2-floor commercial shop-house frontage replacing b0 (31.52x19.85m) off Ram Mandir Road — varied mineral tone per Jaipur theme bible.
- `doors.flush.pvc.double_balcony` (new, variant `light_woodgrain`) at (-2763.3, 48.28, 3184.9), rot 71.8 deg — Jacob Road & Sirsi junction residential entry door paired with b1 in Jaipur Junction South Face & Ram Mandir Rd.
- `signage.shop.flex.electronics.a` (new, variant `jaipur_pink`) at (-2763.3, 50.28, 3184.9), rot 71.8 deg — Local business fascia board mounted above b1 shopfront in Jaipur Junction South Face & Ram Mandir Rd — Jaipur commercial street layer.
- `rooftop.bundle.mumty_landing.a` (new, variant `jaipur_pink`) at (-2694.9, 61.48, 2820.9), rot 109.2 deg — Rooftop water tank / DTH utility cluster stacked atop b10 off Ram Mandir Rd in Jaipur Junction South Face & Ram Mandir Rd.
- **Edge stitching (c3_17):** North border (`z=2800`) stitches `Ram Mandir Road` primary carriageway within 2 m into `z26`; east seam hands directly off to `c4_17` Station Approach plaza.

## c3_18 — Hasanpura South Residential Blocks

Dense Hasanpura south residential neighborhood immediately beneath the railway yard, comprising 433 two- and three-storey footprints across 60 residential and pedestrian lanes. Streetscapes pair sun-faded Jaipur pink, peeling ochre, and chuna-white facades with arched jaali windows, rooftop cooler/DTH stacks, overhead 11kV/LT power drops, and corner neighbourhood shrines. Mature neem and jamun trees punctuate tight street corners alongside parked CNG autos and vintage scooters.

- **Named roads & coverage (c3_18):** unnamed local colony & service lanes | 835 total placements (433/433 footprints = 100.0%), breakdown: walls_gates=502, roads=258, rooftop=18, vegetation=16, lights=14, windows=10, vehicles=8, market=3.
- `walls_gates.wall.brick_painted.h180_w3` (b0, variant `marigold_wash`) at (-2795.8, 47.64, 3549.0), rot 202.1 deg — 2-floor Khatipura-Hasanpura residential block replacing b0 (8.67x9.3m) in Hasanpura South Residential Blocks — varied mineral tone per Jaipur theme bible.
- `windows.ac.standard.15ton` (new, variant `factory_white`) at (-2703.7, 47.61, 3588.4), rot 203.1 deg — Street-facing jaali / arched window paired with b11 in Hasanpura South Residential Blocks.
- `rooftop.bundle.dish_telecom.a` (new, variant `None`) at (-2763.3, 51.56, 3499.3), rot 210.9 deg — Rooftop water tank / DTH utility cluster stacked atop b58 in Hasanpura South Residential Blocks in Hasanpura South Residential Blocks.
- `vegetation.tree.neem.young` (tr87, variant `dusty_olive`) at (-2727.5, 47.17, 3527.9), rot 259.0 deg — Curated neem canopy replacing tr87 in Hasanpura South Residential Blocks — dusty Aravalli foliage palette.
- **Edge stitching (c3_18):** Interior connector chunk linking `Ram Mandir Road` (`c3_17`), `Sirsi Road` (`c3_19`), `Khatipura` (`c2_18`), and `Silver Leaf School` (`c4_18`).

## c3_19 — Sirsi Road Commercial-Residential Spine

Bustling commercial-residential spine of `Sirsi Road` (17 tertiary arterial segments) backed by 67 dense residential streets and 557 buildings. Every `Sirsi Road` block layers rolling shutters, retractable/striped shop awnings, e-Mitra/medical/coaching/opticals/bakery fascia boards, visible shop interior furniture, street-side chaat/juice/chai carts, and cobra-head 3000K/6500K LED posts. Behind the commercial strip, quiet mohalla lanes vary plaster aging stages from fresh Jaipur wash to peeling brick patches.

- **Named roads & coverage (c3_19):** Sirsi Road | 1288 total placements (557/557 footprints = 100.0%), breakdown: walls_gates=703, roads=379, signage=63, doors=47, furniture=25, rooftop=21, vegetation=16, lights=14.
- `walls_gates.wall.brick_painted.h180_w3` (b0, variant `jaipur_wash`) at (-2759.7, 42.34, 3828.3), rot 287.0 deg — 3-floor Khatipura-Hasanpura residential block replacing b0 (21.79x17.88m) in Sirsi Road Commercial-Residential Spine — varied mineral tone per Jaipur theme bible.
- `doors.flush.painted.brass_kickplate` (new, variant `slate_blue`) at (-2730.1, 46.22, 3749.4), rot 276.9 deg — Street-facing rolling shutter / shop entry paired with b4 in Sirsi Road Commercial-Residential Spine.
- `signage.shop.blade.medical.a` (new, variant `jaipur_pink`) at (-2717.3, 48.15, 3743.9), rot 93.4 deg — Local business fascia board mounted above b5 shopfront in Sirsi Road Commercial-Residential Spine — Jaipur commercial street layer.
- `furniture.almirah.steel.glass_front` (new, variant `olive_green`) at (-2771.2, 45.31, 3659.3), rot 285.6 deg — Ground-floor shop/office interior fixture visible inside b21 in Sirsi Road Commercial-Residential Spine (SPEC §4 interior craft).
- **Edge stitching (c3_19):** South edge (`z=4000`) terminates at the world boundary; `Sirsi Road` continues east without gap into `c4_19`.

## c4_17 — Station Approach Plaza & Kabir Marg

Flagship Hero Plaza: Jaipur Junction's chaotic south approach along `Station Approach` (9 segments), `Ram Mandir Road` (5), `Kabir Marg` (4), and `Kailash Marg` (1) across 459 dense buildings. Hand-crafted setpieces along `Station Approach` deliver dual auto-rickshaw stands with route-board poles and queued CNG/black-yellow/cargo autos, a 5-cart tea-and-poha row (chai tapri, chaat/poha, pav-bhaji, jalebi, paan kiosk), a dual-bay SBI & Bank ATM cluster with blue/red fascia and blade signs, stone/concrete porter benches with charpai and sleeping-crowd bedding mats, Jaipur Police barricades, high-mast floodlights, and budget lodge interiors. Adjacent `Kabir Marg` and `Kailash Marg` blocks shift into quieter 2-3 storey lime-washed and pink-plaster residential-commercial rows.

- **Named roads & coverage (c4_17):** Kabir Marg, Kailash Marg, Ram Mandir Road, Station Approach | 1110 total placements (459/459 footprints = 100.0%), breakdown: walls_gates=564, roads=366, signage=38, doors=32, furniture=25, rooftop=16, vegetation=16, lights=15.
- `street.shelter.autostand.a` (new, variant `auto_yellow_black`) at (-2054.6, 52.14, 3185.0), rot 185.0 deg — Station Approach painted auto-fare and route-board pole at the prepaid auto exit.
- `vehicles.auto.beater.a` (new, variant `black_yellow`) at (-2070.6, 51.20, 3191.1), rot 95.0 deg — Older black-yellow auto parked half-angled along the Station Approach plaza kerb.
- `market.cart.pavbhaji.a` (new, variant `crimson`) at (-2105.1, 50.28, 3184.8), rot 184.0 deg — Hot tawa poha and pav-bhaji cart anchoring the mid-section of the Station Approach food row.
- `signage.biz.atm.blade.a` (new, variant `bank_blue`) at (-2121.6, 50.15, 3183.3), rot 90.0 deg — Projecting blue SBI ATM blade sign visible down Station Approach.
- **Edge stitching (c4_17):** North border (`z=2800`) stitches `Kailash Marg` into `z26`; east border (`x=-2000`) stitches `Station Approach` within 2 m into `z27` Ganga Jamuna & C-Scheme South.

## c4_18 — Silver Leaf School & Hasanpura Road

Hero Civic & Institutional chunk anchored by `Silver Leaf School, Jaipur` at `(-2286.1, 3277.1)` along the `Hasanpura Road` corridor, alongside a 31,950 m2 railway workshop/campus footprint (`b47`), park edge, and 20 pedestrian walkways. Silver Leaf School is composed as a two-storey warm-ivory and mint-lime academic block with Jodhpur buff sandstone flanks, ajar steel double-bar compound gate, steel courtyard railings, assembly flagpole, CBSE education hoarding, two waiting school auto-rickshaws, pruned Ashoka and mature neem trees, bottle-green cast-iron parent benches, and visible principal-office Godrej almirah and reception desk interiors. Kota-stone footpaths and heritage globe posts frame the surrounding park and `Hasanpura Road` frontage.

- **Named roads & coverage (c4_18):** Hasanpura Road | 515 total placements (101/101 footprints = 100.0%), breakdown: roads=309, walls_gates=126, vegetation=23, signage=11, vehicles=10, lights=8, doors=7, furniture=5.
- `walls_gates.wall.lime_white.h250_w3` (new, variant `warm_ivory`) at (-2286.1, 49.21, 3277.2), rot 249.4 deg — Silver Leaf School main academic wing facade at (-2286.1, 3277.1) in Civil Lines warm ivory plaster.
- `street.misc.flagpole.a` (new, variant `jaipur_pink_bracket`) at (-2286.4, 49.04, 3281.2), rot 15.0 deg — Morning assembly flagpole standing in the Silver Leaf School front courtyard.
- `signage.hoarding.education.a` (new, variant `municipal_green`) at (-2292.9, 48.75, 3287.4), rot 249.4 deg — CBSE admissions and academic hoarding outside Silver Leaf School gate.
- `vehicles.auto.school.a` (new, variant `faded_green`) at (-2281.6, 49.01, 3289.4), rot 160.0 deg — Yellow-grid school auto-rickshaw waiting outside Silver Leaf School gate for dispersal.
- **Edge stitching (c4_18):** East border (`x=-2000`) stitches `Hasanpura Road` and institutional lanes into `z27` Ganga Jamuna & C-Scheme South.

## c4_19 — Jacob Road Civic & Sirsi-Hasanpura Junction

Southeast Civil Lines / Jacob Lines civic gateway where `Jacob Road` (6 segments), `Sirsi Road` (6), and `Hasanpura Road` (1) converge across 144 larger bungalow and institutional plots (avg 15.8x16.5 m). Architecture honors the Theme Bible's Civil Lines rules: cream stucco, mint-sage plaster, Dholpur sandstone plinths, bougainvillea wall climbers, mature amaltas/gulmohar/neem avenues, Kota-stone footpaths, and heritage globe/lantern streetlamps. Corner junctions along `Hasanpura Road` and `Sirsi Road` add lively dhaba/chai carts and parked scooters for authentic Jaipur contrast.

- **Named roads & coverage (c4_19):** Hasanpura Road, Jacob Road, Sirsi Road | 615 total placements (144/144 footprints = 100.0%), breakdown: roads=344, walls_gates=182, vegetation=22, doors=14, lights=12, rooftop=10, vehicles=8, furniture=6.
- `walls_gates.wall.brick_painted.h220_w3` (b0, variant `indigo_wash`) at (-2379.9, 49.10, 3642.7), rot 25.2 deg — 2-floor commercial shop-house frontage replacing b0 (20.51x26.79m) off Sirsi Road — varied mineral tone per Jaipur theme bible.
- `doors.flush.pvc.double_balcony` (new, variant `warm_cream`) at (-2364.4, 49.53, 3625.2), rot 206.1 deg — Jacob Road & Sirsi junction residential entry door paired with b2 off Sirsi Road.
- `soft_cloth.awning.striped_shop_200.a` (new, variant `marigold_stripe`) at (-2057.8, 44.70, 3988.2), rot 101.4 deg — Striped canvas sun-awning projecting over Jacob Road shopfront b9 against Rajasthan afternoon UV.
- `rooftop.bundle.commercial_roof.a` (new, variant `kirloskar_green`) at (-2016.9, 50.21, 3882.8), rot 39.0 deg — Rooftop water tank / DTH utility cluster stacked atop b25 off Jacob Road in Jacob Road Civic & Sirsi-Hasanpura Junction.
- **Edge stitching (c4_19):** East border (`x=-2000`) stitches `Jacob Road` and `Sirsi Road` within 2 m into `z27`/`z29` Sanganer & Airport South; south edge (`z=4000`) sits on the world boundary.

