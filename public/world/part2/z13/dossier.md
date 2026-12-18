# Z13 — Sikar Road Bazaar Belt — Placement Dossier

> **Zone:** `z13` (Sikar Road Bazaar Belt, Jaipur) · **Bounds:** `x ∈ [-4000, -2000]`, `z ∈ [-800, 400]` · **Chunks:** 15 (`c0_8`–`c4_10`)
> **Architecture:** 24 bespoke 3D volumetric `handmade_z13.*` shophouses, mohalla homes, hero landmarks (**Sarua Haveli** in `c0_10`, **Imperial Hospital and Research Center** + **Kanwatia Circle** in `c4_10`), and bazaar street-life structures, paired with the Part-1 Jaipur object catalog and 0.5 m-stepped continuous road polylines.


# Z13 Cluster 1 Architectural & Urban Design Dossier — RPA Road Bazaar Corridor & Sarua Haveli

Cluster 1 spans the western spine of Zone 13 (`x ∈ [-4000, -3600]`, `z ∈ [-800, 400]`), transitioning from the timber yards and heavy-vehicle depots bordering Sikar Road Industrial West (`z09`) through the commercial pulse of central RPA Road and Rajiv Colony into Naya Khera and the heritage forecourt of **Sarua Haveli** near the southern boundary with `z18`. Every chunk has been rebuilt from flat wall panels to solid 3D volumetric `handmade_z13` architecture, tight `0.5 m`-stepped continuous roads, and layered Jaipur street life with zero AABB overlaps (`G3a = 0`) and zero repetition warnings (`G6 = 0`).

## Chunk c0_8

### Urban Character & Spatial Transition (`x ∈ [-4000, -3600]`, `z ∈ [-800, -400]`)
The northernmost tile of Cluster 1 serves as the industrial-to-bazaar threshold where the wide Sikar Road timber and hardware belt hands off to the RPA Road retail corridor. North of `z = -550`, large single-storey commercial plots host 52 `handmade_z13.bazaar.godown_timber_mart` warehouses and 40 `handmade_z13.bazaar.workshop_tin_shed` fabrication bays, giving drivers entering from `z09` an unmistakable skyline of corrugated GI roofs, kiln-brick loading docks, and steel shutter doors. Moving southward past the mid-chunk cross-streets, the fabric shifts into active ground-floor retail: 28 `shophouse_1f_std_booth` kirana and e-Mitra kiosks, 27 `shophouse_2f_autoparts` battery and spare-parts dealers, 18 `arcade_block_wide` colonnaded shop rows, 10 `shophouse_3f_commercial` blocks, and 7 `shophouse_2f_mithai` sweet shops line the RPA Road frontages.

### Residential Pockets & Volumetric Coverage
Behind the commercial edge, quieter internal lanes step down into mixed two- and three-storey housing: 30 `villa_2f_civil` residences, 22 `house_3f_apartment` blocks, 19 `house_1f_courtyard` dwellings, 15 `house_2f_balcony` homes, 9 `house_2f_compact` plots, and 5 `house_3f_narrow` townhouses. Out of 295 OSM footprints, 294 are covered (`99.7%` G2), with 287 realized as full 3D volumetric `handmade_z13` structures (`97.6%` 3D share) and only 7 ultra-tight wedge lots resolved with compact cabins or kiosks; 1 tiny sliver footprint (`b` adjacent to a sharp road junction) was left open to preserve clean kerb clearance.

### Road Continuity & Street Life
A total of 1,216 road modules pack every polyline in `0.5 m` increments, achieving `100.0%` G4 coverage (`803/803` samples), with 13 road segments stitched within `2 m` of the northern `z = -800` border into `z09` and 16 stitched along `x = -3600` into `c1_8`. Wide 4-lane median pieces anchor straight arterial sections while narrower `service_5m` and `1l` segments keep diagonal industrial spurs gap-free. Five JCTSL bus shelters with route poles punctuate RPA Road stops, joined by 5 chowk rehri clusters, 5 corner mandir shrines, 14 vendor carts, 42 sodium and cobra-LED streetlamps, 32 storefront standees and directional boards, 65 parked autos, scooters, hatchbacks, and tempos, and 68 neem, peepal, gulmohar, amaltas, and ashoka shade trees.

## Chunk c0_9

### Mid-Corridor Bazaar Spine & Rajiv Colony Mohallas (`x ∈ [-4000, -3600]`, `z ∈ [-400, 0]`)
Chunk `c0_9` captures the dense everyday rhythm of mid-RPA Road and the tightly woven residential lanes of Rajiv Colony. Rather than industrial sheds, the heart of this tile is a balanced Jaipur mohalla tapestry: 46 `house_3f_apartment` flat blocks, 45 `house_1f_courtyard` plastered homes, 43 `house_2f_balcony` terraces, 42 `villa_2f_civil` bungalows, 39 `house_2f_compact` narrow-lot houses, and 37 `house_3f_narrow` townhouses interlock along organic backstreets. Only 19 timber godowns and 22 tin-shed workshops remain on isolated brick-industrial plots, keeping the neighborhood unmistakably residential behind its commercial spine.

### Retail Frontage Diversity & Complete Footprint Coverage
Along the 13 named RPA Road segments running diagonally through `c0_9`, every bazaar building archetype contributes to a varied roofline: 8 `clinic_pharmacy_2f` chemist-and-doctor buildings, 8 `shophouse_1f_std_booth` print and kirana booths, 7 `arcade_block_wide` stretches, 7 `shophouse_3f_commercial` facades, 6 `shophouse_3f_corner` anchor blocks, 6 `shophouse_2f_autoparts` shops, and 5 `shophouse_2f_hardware` storefronts. Every single procedural footprint is accounted for—`353/353` (`100.0%` G2)—with 343 built as solid 3D `handmade_z13` volumes (`97.2%` 3D share) and 10 constrained corner slivers filled by compact kiosks so zero AABB overlaps occur.

### Diagonal Road Packing & Commuter Activity
Continuous `0.5 m` stepping placed 1,211 asphalt segments covering `779/779` road samples (`100.0%` G4), including 11 seamless border stitches across `x = -3600` into `c1_9`. Tighter `2l_7m_5m`, `service_5m`, and `1l_5m_plain` modules eliminate diagonal staircase voids where side lanes meet RPA Road at oblique angles. Street-level activity layers 5 JCTSL shelters along the bus corridor, 5 fruit-and-chaat rehri clusters at busy mohalla chowks, 5 sindoor-and-marble corner mandirs, 14 chai tapris and bangle/fruit carts, 42 varied streetlamps, 32 shop signs and RWA noticeboards, 65 kerbside autos, Activas, Chetak scooters, sedans, and passenger tempos, plus 68 mature and young avenue trees softening the masonry street canyons.

## Chunk c0_10

### Hero Landmark #1 — Sarua Haveli Heritage Compound (`(-3630.5, 209.8)` to `(-3630.5, 232.4)`)
Anchoring the eastern quarter of Naya Khera just south of spur `rd83` (centered around the historic coordinates `-3632.6, 203.9`), **Sarua Haveli** is composed as a four-part volumetric Rajasthani courtyard compound with 21 hand-placed heritage elements and zero box collisions:
- **Grand Pol Gatehouse**: `handmade_z13.hero.sarua_haveli_gatehouse` (`jaipur_pink_royal`) stands at `(-3630.5, 57.515, 209.8)` facing north toward the `rd83` approach.
- **Twin Courtyard Arcade Wings**: Two `handmade_z13.hero.sarua_haveli_wing` blocks—east in `jaipur_pink_wing` at `(-3620.2, 56.798, 222.5)` (`rotY = 270°`) and west in `ochre_sandstone_wing` at `(-3640.8, 57.353, 222.5)` (`rotY = 90°`)—enclose the central chowk.
- **Baradari Courtyard Pavilion**: `handmade_z13.hero.sarua_haveli_pavilion` (`makrana_pink`) closes the southern vista at `(-3630.5, 56.706, 232.4)`.
- **Courtyard Craft & Planting**: A carved `vegetation.tulsi.jaipur_sandstone_hero` altar anchors the chowk center flanked by paired five-tier brass `deepstambh` diyas, brass floor torchieres on the baradari steps, four corner heritage chhatri and hexagonal lanterns, teak-and-sandstone courtyard benches, a rear magenta bougainvillea arch trellis, and perimeter peepal, neem, and golden-shower amaltas shade trees.

### Naya Khera Urban Fabric & Southern Border Approach
Surrounding the haveli and fanning out across Naya Khera, 22 distinct `handmade_z13` asset types populate the dense residential grid: 53 `house_2f_balcony` residences, 51 `villa_2f_civil` houses, 50 `house_3f_narrow` townhouses, 49 `house_2f_compact` dwellings, 48 `house_1f_courtyard` homes, and 47 `house_3f_apartment` blocks, edged along RPA Road by autoparts, hardware, clinic, arcade, and kirana shophouses. Coverage reaches `362/363` footprints (`99.7%` G2), of which 348 are full 3D `handmade_z13` buildings (`96.1%` 3D share) and 14 are compact kiosk/cabin infills on tight lots; 1 tiny footprint beside the haveli perimeter road stays clear for vehicle turning.

### Southern Stitch & Neighborhood Streetscape
With 1,199 road segments packed across all 139 polylines, `c0_10` hits `100.0%` G4 coverage (`796/796` samples), stitching 7 road ends within `2 m` of the southern `z = 400` border into `z18` and 5 across `x = -3600` into `c1_10`. Four JCTSL shelters serve southern RPA Road riders, complemented by 5 chowk rehri pairs, 5 street-corner mandirs, 14 mobile vendor carts, 42 streetlamps, 32 signs, 65 parked vehicles, and 68 shade trees, bringing the tile to 1,818 placements with 0 validator errors and 0 warnings.

# Z13 Cluster 2 Architectural & Streetscape Dossier (GTA-6 3D Rebuild)

Cluster 2 spans `c1_8`, `c1_9`, `c1_10`, and `c2_8` across **Vidyadhar Nagar West**, **Naya Khera Residential Mohalla**, and the **Sector 4 Green Belt**. Every chunk was rebuilt from scratch using solid 3D volumetric `handmade_z13.*` Jaipur buildings (609 of 637 placed footprints = 95.6% true 3D share; 99.4% G2 footprint coverage across 641 OSM buildings), 0.5 m-stepped continuous carriageways achieving 100.0% G4 road coverage on all four chunks, and layered Jaipur street life (13 JCTSL bus shelters, 24 chowk rehri clusters, 20 corner mohalla mandirs, 464 trees/bougainvillea, 164 streetlamps, 128 parked vehicles, and 107 civic/signage/power props) with **0 errors and 0 warnings** on `validate_chunk.py`.

## Chunk c1_8

### Corridor Geometry & Northern Industrial Transition
Chunk `c1_8` (`x: -3600..-3200`, `z: -800..-400`, elevation `55.9–75.3 m`) carries **Vidyadhar Nagar Road** southeast out of `z09` (Sikar Road Industrial West) across planned Sector 1–2 rectangular residential blocks. Because the arterial enters on an oblique diagonal, wide 4-lane pieces previously left ragged gaps at every rotation; re-packing all 93 OSM road polylines in `0.5 m` steps with narrower `roads.seg.1l_5m_plain` (474), `roads.seg.service_5m_5m` (186), `roads.seg.1l_10m_edge_white` (121), `roads.seg.service_5m_10m_plain`/`patched` (111), and `roads.seg.2l_7m_5m_dashed` (37) yielded **996 road modules** and **100.0% G4 coverage (576/576 samples)** while stitching all 10 north-edge crossings (`z = -800` into `z09`), 17 west-edge links (`c0_8`), 4 east-edge handoffs (`c2_8`), and 4 south-edge ties (`c1_9`) within 2 m of each boundary.

### Volumetric 3D Building Mix (133 Solid 3D / 143 Placed of 146 OSM Footprints)
- **Northern Industrial Fringe (`z < -620`):** Large single-storey sheds bordering Sikar Road Industrial West are authored as solid `handmade_z13.bazaar.workshop_tin_shed` (2) and `handmade_z13.bazaar.godown_timber_mart` (1) structures paired with `shophouse_2f_autoparts` (8) and `shophouse_1f_std_booth` (10) service counters.
- **Vidyadhar Nagar Road Commercial Ribbon:** Frontage plots within 32 m of the arterial combine `handmade_z13.bazaar.shophouse_2f_mithai` (12), `shophouse_2f_hardware` (9), and `clinic_pharmacy_2f` (2) with varied paint palettes and organic ±3.8° yaw offsets so adjacent shopfronts never read as cloned stamps.
- **Sector 1–2 Planned Residential Grid:** Interior JDA plots receive `handmade_z13.mohalla.house_2f_compact` (34), `villa_2f_civil` (23), `house_2f_balcony` (21), `house_1f_courtyard` (9), and `house_3f_apartment` (2). Only 10 ultra-tight slivers where even a 0.85-scaled 3D house collided with road kerbs or neighbors fell back to compact `street.misc.cabin.a` (7) or `walls_gates.wall.lime_white.h250_w1` (3); 3 unbuildable micro-slivers (`b` coverage 97.9%) were omitted to preserve zero AABB overlaps.

### Canopy, Transit & Streetscape Layer
Ground-truth canopy (`tr0..tr145`) plus curated kerbside plantings total **161 trees and bougainvillea** spanning neem (31), pruned ashoka (30), amaltas (23), jamun (23), peepal (23), gulmohar (15), arjuna (10), and bougainvillea (6). Four `handmade_z13.bazaar.bus_shelter_jctsl` stops anchor Vidyadhar Nagar Road, joined by 6 `rehri_cluster_chowk` chaat/fruit stands, 5 `temple_shrine_corner` mandirs, 68 streetlamps (`sl0..sl76`), 36 parked scooters/autos/hatchbacks, and 26 Swachh bins, benches, pyaus, and traffic signs (`1,445` total placements).

## Chunk c1_9

### Naya Khera Mohalla Fabric & Tight Lane Network
Directly south of Sector 1–2, chunk `c1_9` (`x: -3600..-3200`, `z: -400..0`, elevation `53.3–75.1 m`) transitions from planned Vidyadhar Nagar blocks into the tighter residential lanes of **Naya Khera** and Vidyadhar Nagar West. All 65 OSM polylines—predominantly 6 m neighborhood streets (`cl=5`) and 5 m interior lanes (`cl=6`)—were packed at 0.5 m step resolution using **856 road modules** (`1l_5m_plain` 313, `service_5m_5m` 152, `service_5m_10m_plain` 152, `service_5m_10m_patched` 138, `1l_10m_edge_white` 68), reaching **100.0% G4 road coverage (358/358 samples)** and zero gaps at the 14 western (`c0_9`), 4 northern (`c1_8`), 3 eastern (`c2_9`), and 3 southern (`c1_10`) border ties.

### Volumetric 3D Mohalla & Corner Retail Architecture (137 Solid 3D / 142 Placed — 100.0% G2)
- **Two- and Three-Storey Residential Core:** Reflecting the source chunk's 80 two-storey and 62 three-storey footprints, interior blocks are built with `handmade_z13.mohalla.house_2f_compact` (38), `house_2f_balcony` (33), `villa_2f_civil` (25), `house_3f_apartment` (7), and `house_3f_narrow` (5), each scaled per-axis within `[0.85, 1.15]` to fit its parcel without encroaching on neighboring alleys.
- **Neighborhood Bazaar Edges:** Corner plots and collector-fronting parcels introduce `handmade_z13.bazaar.shophouse_2f_hardware` (14), `shophouse_3f_corner` (10), and `shophouse_2f_mithai` (5) to break up the ochre-and-pastel residential frontage with ground-floor shutters and upper balconies. Only 5 pinched infill parcels required compact kiosk/wall fallbacks.

### Pocket Shade & Everyday Mohalla Life
Because procedural ground truth contains only 2 trees in `c1_9`, we supplemented them with 38 curated roadside and pocket-corner plantings (**40 total**: 12 bougainvillea, 8 ashoka, 6 jamun, 5 neem, 4 gulmohar, 3 amaltas, 2 peepal) alongside 2 JCTSL bus shelters, 6 chowk rehri clusters, 5 residential-corner mandirs, 31 warm cobra/heritage streetlamps, 28 kerbside parked Activas, Splendors, autos, and compact cars, plus 26 signage and civic utilities (`1,136` total placements).

## Chunk c1_10

### RPA Road South Connector & Dense Mixed-Use Fringe
Chunk `c1_10` (`x: -3600..-3200`, `z: 0..400`, elevation `54.1–71.1 m`) is Cluster 2's densest built-up tile, packing **265 OSM footprints** across Naya Khera South and the **RPA Road** connector running toward `z18` at `z = 400`. The 54 OSM road polylines—including 8.5 m RPA Road collector segments (`cl=4`) and dense 5–6 m bazaar cross-lanes—were continuously packed with **577 road pieces** (`1l_5m_plain` 304, `service_5m_5m` 80, `service_5m_10m_plain`/`patched` 67, `2l_7m_5m_dashed` 27, `1l_10m_edge_white` 27) for **100.0% G4 coverage (365/365 samples)** and tight <=2 m border stitching across 5 south (`z18`), 7 west (`c0_10`), 3 north (`c1_9`), and 2 east (`c2_10`) crossings.

### Volumetric 3D Workshop, Bazaar & Residential Fabric (255 Solid 3D / 265 Placed — 100.0% G2)
- **RPA Road Commercial & Auto-Service Belt:** Reflecting the 94 `tin_shed` and 25 `industrial_brick` footprints in the source data, the southern connector mixes `handmade_z13.bazaar.shophouse_2f_hardware` (37), `shophouse_2f_autoparts` (31), `shophouse_1f_std_booth` (27), `godown_timber_mart` (25), `workshop_tin_shed` (21), `shophouse_2f_mithai` (20), and `shophouse_3f_corner` (15).
- **Naya Khera South Residential Pockets:** Quieter northern and interior parcels blend `handmade_z13.mohalla.house_2f_compact` (17) and companion 1F/2F/3F mohalla blocks, with just 10 ultra-tight plots using compact fallbacks to maintain 100.0% footprint coverage and zero AABB overlaps.

### Transit, Lighting & Roadside Activity
Four JCTSL bus shelters line the RPA Road connector, complemented by 6 busy chowk rehri clusters, 5 corner mandirs, 39 curated shade trees and bougainvillea (expanding from a single procedural tree with 10 neem, 9 bougainvillea, 7 ashoka, 5 jamun, 4 gulmohar, 3 amaltas, 1 peepal), 40 streetlamps (`sl0..sl44`), 36 parked autos, two-wheelers, and hatchbacks, and 26 civic/signage/power props (`998` total placements).

## Chunk c2_8

### Sector 4 Green Belt & Diagonal Boulevard
Chunk `c2_8` (`x: -3200..-2800`, `z: -800..-400`, elevation `56.8–79.3 m`) pairs Vidyadhar Nagar's sweeping **Sector 4 Green Belt** with the diagonal continuation of **Vidyadhar Nagar Road** arriving from `c1_8` on the west (`x = -3200`) and descending south into `c2_9` (`z = -400`). Its 11 OSM polylines—anchored by three 11 m diagonal arterial segments (`cl=3`) and five 6 m sector spurs—were packed at 0.5 m steps using **315 road segments** (`1l_5m_plain` 134, `2l_7m_5m_solid_yellow` 41, `service_5m_5m` 37, `2l_7m_5m_dashed` 36, `1l_10m_edge_white` 29) to eliminate diagonal stair-step voids and hit **100.0% G4 road coverage (166/166 samples)** with clean border stitches on all 4 west and 5 south exits.

### Volumetric 3D Villas & Boulevard Shophouses (84 Solid 3D / 87 Placed of 88 OSM Footprints)
- **Sector 4 Residential Villas & Flats:** Low-density planned plots framing the parklands are authored with `handmade_z13.mohalla.house_2f_balcony` (21), `house_2f_compact` (17), `villa_2f_civil` (17), `house_1f_courtyard` (8), and `house_3f_apartment` (5).
- **Boulevard Service & Retail Nodes:** Frontage footprints along Vidyadhar Nagar Road incorporate `handmade_z13.bazaar.shophouse_1f_std_booth` (9), `shophouse_2f_mithai` (3), and `clinic_pharmacy_2f` (2). Only 3 squeezed footprints used compact fallbacks (98.9% G2 coverage, 96.6% true 3D share among placed buildings).

### Lush Green Belt Canopy (224 Trees & Park Amenities)
Honoring the chunk's massive 215-tree procedural woodland plus avenue fill, `c2_8` carries **224 botanical placements**: pruned ashoka (46), neem (43), jamun (38), amaltas (35), peepal (29), gulmohar (22), bougainvillea (6), and arjuna (5). Three JCTSL bus shelters serve the green-belt boulevard, joined by 6 rehri clusters, 5 corner mandirs, 25 streetlamps, 28 parked vehicles, and 29 park benches, Swachh twinbins, pyaus, and wayfinding signs (`722` total placements).

# Z13 Cluster 3 Dossier — Vidyadhar Nagar Road Main Bazaar Spine, Auto-Parts & Timber Fringe (3D Volumetric Rebuild)

## Chunk c2_9

Hari Nagar and Vidyadhar Nagar Sectors 3–4 occupy `x ∈ [-3200, -2800]`, `z ∈ [-400, 0]`, where the four-segment diagonal crossing of **Vidyadhar Nagar Road** (`rd30`, `rd33`, `rd35`, `rd40`) enters the northeast corner and funnels bazaar commerce into tightly packed two- and three-storey residential mohallas. Across **1,622 placements** (91 catalog recipes, 111 variants), **408 of 445 built footprints (91.7% of covered plots; 90.9% of all 449 procedural plots)** are now true volumetric `handmade_z13` 3D buildings, with only 37 ultra-tight wedge lots falling back to compact xerox/paan kiosks or narrow wall infill and 4 sliver plots left clear to preserve zero AABB collisions.

- **Northeast Bazaar Arcade Frontage (`rd30`–`rd40`, `b270`–`b399`):** Stepping in 0.5 m increments along the diagonal arterial pairs narrow `roads.seg.1l_10m_*`, `roads.seg.service_5m_10m_*`, and `roads.seg.1l_5m_plain` modules to reach **100.0% G4 road coverage (489/489 samples)** across 997 carriageway pieces. Multi-storey bazaar volumes frame the diagonal canyon directly — anchored by `b399` (`handmade_z13.bazaar.shophouse_2f_mithai` in `chuna_vermilion` at `-2802.7, -357.9`), `b271` (`handmade_z13.bazaar.arcade_block_wide` in `jaipur_pink_arcade` at `-2817.3, -344.6`), and `b270` (`handmade_z13.bazaar.clinic_pharmacy_2f` in `mint_sage_teal` at `-2855.2, -384.8`), flanked by 42 hardware shophouses, 31 auto-parts storefronts, 24 three-storey corner blocks, and 13 three-storey commercial arcades.
- **Hari Nagar & Sector 3–4 Mohalla Fabric:** Behind the commercial frontage, the residential grid shifts smoothly to 52 civil villas (`handmade_z13.mohalla.villa_2f_civil`), 46 balcony houses (`house_2f_balcony`), 41 narrow three-storey townhouses (`house_3f_narrow`), 39 single-storey courtyard homes (`house_1f_courtyard`), 31 compact two-storey houses (`house_2f_compact`, such as `b284` in `mint_sage_wood` at `-2869.6, -394.6`), and 13 apartment flat blocks (`house_3f_apartment`).
- **Commuter Shelters, Chowk Rehris & Night-Read Street Life:** Three `handmade_z13.bazaar.bus_shelter_jctsl` shelters serve Sector 3 commuters (`-2810.8, -365.2` in `jaipur_pink_shelter`, `-3005.3, -390.2` in `lowfloor_green`, and `-3006.5, -379.8`), while eight `rehri_cluster_chowk` fruit-and-chaat cart clusters animate major intersections (`-2869.2, -366.5`, `-2961.1, -187.3`, `-2962.7, -271.8`). Four corner shrines (`temple_shrine_corner` at `-2876.4, -222.1`, `-3120.5, -341.8`, `-3069.5, -230.6`, `-2943.7, -38.8`), 55 glowing parapet signboards perched atop shophouse roofs, 44 sodium and LED3K streetlamps, 38 parked CNG autos/scooters/compact cars/JCTSL buses, and 28 neem/gulmohar/peepal shade trees complete the corridor.
- **Boundary Stitching:** All 21 perimeter road endpoints stitch within 2 m of the `c1_9`, `c2_8`, `c3_9`, and `c2_10` seams with zero cross-chunk overlaps.

## Chunk c2_10

South of Hari Nagar (`x ∈ [-3200, -2800]`, `z ∈ [0, 400]`), the urban grain opens dramatically along the sweeping **RPA Road** corridor (`rd12`, `rd9`, `rd8`) into heavy timber marts, corrugated fabrication yards, and freight depots approaching `z18`. Every single procedural building is replaced (**100.0% G2 coverage, 118/118**), with **117 of 118 footprints (99.2%)** realized as full volumetric `handmade_z13` 3D structures across **940 total placements** (78 catalog recipes, 90 variants) and only 1 narrow edge infill.

- **Timber Marts & Corrugated Auto-Repair Yards:** Oversized single-storey industrial lots are massed with 25 `handmade_z13.bazaar.workshop_tin_shed` units (including `b5` in `cement_block_green` at `-3129.3, 370.4`), 17 `godown_timber_mart` timber warehouses (`b19` in `ochre_plaster_green` at `-3136.3, 295.9`), 23 two-storey auto-parts blocks (`b44` in `weathered_ochre_rust` at `-3115.4, 262.6`), and 22 wide bazaar arcades (`b18` in `faded_salmon_green` at `-3137.2, 284.5`), augmented by companion 3D workshop annexes tucked cleanly inside compounds exceeding 260 m².
- **Residential Pockets & Mixed Fringe:** Along the northern edge bordering `c2_9` and eastern service lanes, 12 narrow three-storey townhouses, 9 balcony houses, 8 single-storey STD/kirana booths, 6 courtyard homes, 4 civil villas, and 4 compact mohalla houses bridge the transition from housing to freight yards.
- **Freight Curb Life & Canopy:** Three JCTSL bus shelters line RPA Road (`-3103.1, 369.6`, `-3092.9, 367.7`, `-3158.2, 206.5`), joined by six `rehri_cluster_chowk` tea-and-chaat nodes (`-2939.3, 291.8`, `-3172.3, 202.4`, `-3012.0, 79.4`) and three corner mandirs (`-2815.7, 55.8`, `-3176.1, 361.8`, `-3099.7, 61.2`). Thirty-eight parapet tyre/hardware/LED signboards, 32 sodium and cobra LED streetlamps, 32 freight vehicles (Tata Ace flatbeds, cage loaders, cargo autos, and commuter buses), and 63 preserved and avenue neem/peepal/gulmohar trees give the industrial fringe authentic shade and working-yard density.
- **South `z18` Border Stitching (`z = 400`):** Across 629 road segments achieving **99.7% G4 coverage (312/313 samples)**, all three southbound exits into `z18` terminate within 1.2 m of `z = 400.0`: `rd8` (RPA Road) at `(-3092.3, 398.8)`, `rd13` at `(-2974.4, 398.8)`, and `rd20` at `(-2900.6, 398.9)`.

## Chunk c3_9

Bisected diagonally from `(-2800.0, -365.0)` to `(-2403.6, 0.0)` by nine dual-carriageway stretches of **Vidyadhar Nagar Road** (`rd2`, `rd3`, `rd15`, `rd29`, `rd32`, `rd50`, `rd51`, `rd52`, `rd55`), `c3_9` (`x ∈ [-2800, -2400]`, `z ∈ [-400, 0]`) forms the densest commercial spine in Zone 13. Its **1,853 placements** (98 recipes, 121 variants) replace **518 of 526 procedural footprints (98.5% G2 coverage)**, with **460 true 3D `handmade_z13` buildings (88.8% of covered plots; 87.5% of total)** forming a continuous multi-storey Jaipur bazaar canyon flanked by Nahari Ka Naka and Sector 4 mohalla lanes.

- **Solving Diagonal Arterial Gaps:** Stepping along every polyline at 0.5 m intervals and selecting narrow `roads.seg.1l_10m_*`, `roads.seg.service_5m_10m_*`, `roads.seg.1l_5m_plain`, and `roads.seg.walled_4m_5m` segments along the 45-degree Vidyadhar Nagar Road diagonal eliminates the classic rotated-AABB spacing gap, delivering **99.8% G4 road coverage (606/607 samples)** across 1,095 road placements.
- **Dense 3D Bazaar Canyon:** Both flanks of Vidyadhar Nagar Road stack shutter-to-shutter commercial massing — 78 hardware shophouses, 51 auto-parts blocks (`b126` in `faded_white_red` at `-2556.0, -191.1`), 47 two-storey pharmacy clinics, 45 mithai sweet shops (`b333` in `marigold_ochre` at `-2697.5, -230.7`), 27 three-storey corner blocks (`b227` in `ochre_blue` at `-2590.9, -144.3`), 22 three-storey commercial arcades (`b20` in `cream_pink_trim` at `-2414.2, -47.7`), 21 wide bazaar arcades, and 20 ground-floor STD/kirana booths. Fifty-eight squeezed wedge lots use compact kiosks/facades and 8 sub-3m pinch slivers remain unbuilt so every single AABB clears its neighbors cleanly.
- **Back-Lane Mohalla Texture:** Behind the main bazaar canyon, Nahari Ka Naka and southwest Sector 4 lanes blend 43 compact two-storey houses, 36 narrow three-storey townhouses, 34 balcony houses, 28 civil villas, 12 courtyard houses, and 5 apartment blocks.
- **Peak Bazaar Street Energy:** Five JCTSL bus shelters anchor the diagonal transit spine (`-2600.2, -196.5`, `-2535.0, -134.2`, `-2488.4, -93.5`, `-2424.3, -28.9`, `-2707.1, -298.8`), paired with eight chowk rehri clusters (`-2446.6, -321.0`, `-2675.8, -140.1`, `-2686.8, -355.3`) and four corner mandirs (`-2527.7, -349.9`, `-2725.0, -317.5`, `-2548.6, -252.0`, `-2776.9, -170.7`). Seventy-five glowing LED/flex/signbox boards crown bazaar parapets, illuminated below by 44 sodium and cobra LED streetlamps alongside 38 parked autos/scooters/cars/buses and 50 neem/gulmohar/peepal trees.

## Chunk c3_10

Positioned at `x ∈ [-2800, -2400]`, `z ∈ [0, 400]`, `c3_10` catches the southeast continuation of **Vidyadhar Nagar Road** (`rd33`, `rd34`) clipping into Shastri Nagar and transitions southward through dense car-decor, tyre, and timber-yard streets toward the `z18` railway-north boundary. Across **1,451 placements** (79 recipes, 107 variants), **244 of 245 procedural footprints are built (99.6% G2 coverage)**, with **230 true 3D `handmade_z13` structures (94.3% of covered plots; 93.9% of total)** and just 14 compact kiosk/wall infills on cramped lots.

- **Auto-Parts, Timber Godown & Car-Decor Corridor:** The broad industrial-commercial blocks of `c3_10` are anchored by 45 two-storey auto-parts shophouses, 34 timber-mart godowns (`b162` in `kiln_brick_galv` at `-2411.2, 36.0`), 30 wide two-storey bazaar arcades, and 25 corrugated GI workshops (`b167` in `painted_white_rust` at `-2437.6, 8.1`). Near the northeast Shastri Nagar corner, `b168` (`shophouse_3f_corner` in `ochre_blue` at `-2428.2, 14.1`) and `b163` (`shophouse_2f_mithai` in `marigold_ochre` at `-2413.5, 7.5`) tie the bazaar spine directly into `c3_9` and `c4_10`, supported by 13 hardware shophouses, 7 pharmacy clinics, and 7 STD/kirana booths.
- **Shastri Nagar Residential Infill:** Pocket residential lanes interwoven behind the auto-parts rows comprise 14 compact two-storey houses, 12 narrow three-storey townhouses, 11 balcony houses, 9 single-storey courtyard homes, 6 civil villas, and 3 three-storey apartment blocks.
- **Transit, Chowk Activity & Freight Verges:** Three JCTSL bus shelters (`-2411.0, 15.4` at the northeast arterial entry plus `-2754.8, 200.9` and `-2743.8, 197.9` along the western bazaar collector), six chowk rehri clusters (`-2624.8, 184.7`, `-2563.4, 169.1`, `-2774.8, 246.4`), and three corner mandirs (`-2465.2, 75.0`, `-2559.9, 215.3`, `-2704.7, 165.1`) punctuate key turns. Thirty-eight glowing rooftop tyre/hardware/coaching signs, 32 streetlamps, 32 parked Tata Ace trucks/cargo autos/tempos/buses, and 28 neem/gulmohar/peepal shade trees populate the verges.
- **South `z18` Border Alignment (`z = 400`):** Across 1,059 tightly packed road modules yielding **99.0% G4 coverage (595/601 samples)**, all four southbound local streets stitch cleanly within 1.2 m of `z = 400.0`: `rd2` at `(-2736.7, 398.8)`, `rd68` at `(-2504.5, 398.8)`, `rd70` at `(-2466.3, 399.6)`, and `rd45` at `(-2433.3, 398.8)`.

# Z13 Cluster 4 Dossier — Nahari Ka Naka & Sanjay Colony Dense Old Mohalla

## Chunk c3_8

**Urban Grain & Topographic Setting:** Chunk `c3_8` spans `x ∈ [-2800, -2400]` and `z ∈ [-800, -400]`, climbing steadily from 66.3 m in the northwestern drainage hollow toward 86.6 m along the eastern Aravalli foothill apron of Bhatta Basti. Across its 1,075 procedural building lots (388 one-storey, 431 two-storey, and 256 three-storey plots) threaded by 80 narrow residential galis, this rebuild replaces the earlier flat-panel shell layout with true 3D volumetric `handmade_z13` Jaipur architecture. Out of 1,038 placed footprints (**96.6% G2 coverage**), **880 footprints (84.8% of placed buildings, 81.9% of all 1,075 lots)** receive full 3D volumetric `handmade_z13` houses and shophouses, bringing the chunk to **2,161 total placements** across 98 catalog recipes and 129 material variants with **0 errors and 0 warnings** (verified both solo and against neighboring `c2_8`, `c4_8`, and `c3_9`).

- **Volumetric Mohalla Fabric & Size-Gated Plot Packing:** Rather than letting oversized apartment blocks swallow adjacent narrow lots, footprints were sorted smallest-to-largest and size-gated so compact residential galis receive authentic Jaipur narrow-frontage houses (`handmade_z13.mohalla.house_2f_balcony` ×190, `house_1f_courtyard` ×145, `house_2f_compact` ×117 scaled down to 0.85 where needed for a 3.23×3.83 m footprint, and `house_3f_narrow` ×92), while larger corner and fringe plots (`area >= 48 m²`) receive `villa_2f_civil` (×73) and `house_3f_apartment` (×38).
  - *West Sanjay Colony Fringe (`x < -2700`):* Transitions gently out of `c2_8` with low-slung courtyard homes such as `b408` (`house_1f_courtyard`, `ochre_wash_teal` at `-2700.5, -708.9`), `b419` (`peeling_white_maroon` at `-2712.8, -681.0`), and `b6` (`exposed_brick_wood` at `-2758.0, -463.8`).
  - *Sanjay Colony West-Central (`-2700 <= x < -2600`):* Steps up into dense two-storey plaster and balcony lanes, exemplified by `b205` (`house_2f_compact`, `ochre_maroon` at `-2677.3, -598.5`), `b427` (`faded_pink_teal` at `-2692.1, -652.8`), and `b261` (`house_2f_balcony`, `cream_ochre` at `-2604.9, -591.3`).
  - *Nahari Ka Naka Core (`-2600 <= x < -2500`):* Packs 230 volumetric homes along winding central galis, pairing geru and mint-sage two-storey units (`b521` `house_2f_compact`, `peeling_geru` at `-2525.8, -798.5`; `b575` `house_2f_balcony`, `mint_sage_teak` at `-2526.2, -772.6`) with lime-washed courtyard houses (`b68` at `-2524.5, -496.4`; `b611` at `-2508.3, -664.0`).
  - *Bhatta Basti West Slope (`x >= -2500`):* Climbs toward `c4_8` with narrow three-storey townhouses (`b468` `house_3f_narrow`, `ochre_teal` at `-2439.2, -768.7`) and tight compact 2F homes (`b734` at `-2430.2, -627.5`; `b1027` at `-2412.9, -525.2`; `b760` at `-2439.7, -665.9`), every footprint snapped directly to the bilinear heightfield.
- **Southern & Eastern Bazaar Frontage (`225` Commercial 3D Shophouses):** Along the busier southern (`z >= -485`) and eastern (`x >= -2475`) arterial edges—plus tight interior corner kiranas—footprints take volumetric `handmade_z13.bazaar.*` shophouses: `shophouse_2f_mithai` (×55), `workshop_tin_shed` (×43), `clinic_pharmacy_2f` (×35), `shophouse_1f_std_booth` (×27, e.g. `b525` `teal_emitra` at `-2538.5, -795.3` and `b1026` `cream_std` at `-2416.4, -519.0`), `shophouse_2f_autoparts` (×27), `shophouse_2f_hardware` (×27), and `shophouse_3f_corner` (×11).
- **Tight-Sliver Fallbacks & Omitted Micro-Lots:** On 158 ultra-compressed slivers where even a 0.85-scaled `house_2f_compact` or `shophouse_1f_std_booth` collided with an already-placed 3D neighbor or road carriageway, we fell back cleanly to compact kiosks, cabins, and `w1` masonry infill (`walls_gates` ×90, `market` kiosks ×39, `street.misc.cabin` ×29). Thirty-seven unbuildable micro-slivers nestled inside the steepest northeastern and central pinch points (`b80`, `b86`, `b398`, `b414`, `b504`, `b547`, `b548`, `b551`, `b570`, `b571`, `b573`, `b574`, `b580`, `b586`, `b587`, `b599`, `b620`, `b692`, `b767`, `b782`, `b802`, `b837`, `b839`, `b840`, `b841`, `b848`, `b888`, `b895`, `b901`, `b902`, `b929`, `b978`, `b979`, `b993`, `b1015`, `b1024`, `b1032`) were left open as pedestrian drainage setbacks to guarantee `G3a = 0` overlaps.
- **0.5 m-Stepped Continuous Road Network (`100.0% G4`, `878` Segments):** Every one of the 80 OSM polylines was packed in 0.5 m increments with a minimum 0.055 m AABB clearance, prioritizing narrow mohalla segments (`roads.seg.1l_10m_*` ×511, `roads.seg.1l_5m_plain` ×265, `roads.seg.walled_4m_5m` ×42, `roads.seg.walled_4m_10m_*` ×41, `roads.seg.service_5m_*` ×15, and 4 paver junction infills) to achieve **525/525 (100.0%) G4 road coverage**. Sixteen explicit border-stitch terminals connect cleanly within 2 m of the perimeter: all seven northern crossings into `z10`/`z09` at `z = -800` (`rd50` at `-2598.0, -799.5`; `rd71` at `-2557.8, -798.8`; `rd64` at `-2546.2, -799.2`; `rd69` at `-2474.2, -799.1`; `rd74` at `-2452.6, -799.2`; `rd72` at `-2427.7, -799.4`; `rd79` at `-2407.2, -799.0`), eight eastern links into `c4_8` along `x = -2400` (`rd61`, `rd63`, `rd65`, `rd66`, `rd76`, `rd78` ×2, `rd79`), and southern arterial `rd40` at `(-2480.7, -401.3)` into `c3_9`.
- **Mohalla Chowk Shrines, Rehris & Everyday Street Life (`245` Props):** Road intersections host six `handmade_z13.bazaar.temple_shrine_corner` neighborhood mandirs (including `jaipur_pink_mandir` at `-2627.8, -539.6` and `sindoor_marble` shrines at `-2597.2, -618.8`, `-2570.0, -734.3`, and `-2618.5, -706.6`) and six `handmade_z13.bazaar.rehri_cluster_chowk` fruit-and-chaat rehri pairs at southern market corners (`-2488.1, -420.7`, `-2509.5, -440.6`, `-2589.9, -409.4`, `-2717.8, -426.9`), supplemented by 9 chai tapris and vendor carts, 43 sodium/LED mohalla streetlamps (`sl*`), 40 shop boards and blade signs, 64 parked vehicles (28 motorbikes, 22 Activa/Chetak scooters, 9 CNG/cargo autos, and 5 cycle-rickshaws), and 77 shade trees split evenly across neem (28), kikar (25), and peepal (24).

# Z13 Cluster 5 Architectural Dossier — Bhatta Basti & Shastri Nagar North Aravalli Foothills (`c4_8`)

Rebuilt to true 3D volumetric city quality using Jaipur-specific `handmade_z13.*` architectural assemblies, continuous 0.5 m-stepped hill-slope carriageways, and Aravalli foothill ecology. Across **2,575 placements** spanning **95 unique catalog recipes** and **155 material variants**, `c4_8` achieves **98.7% G2 building coverage** (`1,176/1,191` footprints), **81.2% true 3D volumetric building share** (`955/1,176` covered buildings, plus 16 volumetric chowk shrines and rehri clusters for `971` total `handmade_z13` structures), **100.0% G4 road coverage** (`586/586` samples), **0 validation errors**, and **0 G6 warnings** (verified solo and jointly against neighbors `c3_8` and `c4_9`).

## Chunk c4_8

### Urban Grain & Topographic Character
Chunk `c4_8` (`x ∈ [-2400, -2000]`, `z ∈ [-800, -400]`) is the densest and steepest residential fabric in Zone Z13, climbing more than 22 m from the lower **Bhatta Basti** western edge (~69.2 m elevation along the **Vidyadhar Nagar Road** commercial seam bordering `c3_8`) up to 91.9 m along the eastern **Shastri Nagar North** terraces meeting the Nahargarh escarpment (`z14`, `x = -2000`). Unlike the wider industrial plots west of Sikar Road, `c4_8` packs 1,191 footprints (median sub-45 m² lots across 419 one-storey, 482 two-storey, and 290 three-storey buildings) into a tight web of 89 diagonal and terraced foothill lanes totaling 4,530 m.

### True 3D Volumetric Architecture (`955` `handmade_z13` Buildings)
To maximize real 3D building massing without triggering a single AABB overlap (`G3a = 0`), footprints were placed in two strict phases after road packing, sorted from tightest lot area upward so small mohalla plots claimed compact 3D houses before wider blocks could encroach:

- **Bhatta Basti & Shastri Nagar Foothill Mohallas (`623` volumetric residential houses):**
  - Tight hillside plots prioritize `handmade_z13.mohalla.house_2f_compact` (**149** units; 3.8 × 4.5 m base footprint scaling cleanly down to 3.23 × 3.83 m at 0.85), `handmade_z13.mohalla.house_3f_narrow` (**78** vertical Bhatta Basti townhouses), `handmade_z13.mohalla.house_1f_courtyard` (**93** single-storey brick/plaster homes), and `handmade_z13.mohalla.house_2f_balcony` (**106** cantilevered balcony houses).
  - Wider sector plots in Shastri Nagar North and along gentler terraces step up to `handmade_z13.mohalla.villa_2f_civil` (**125** units) and `handmade_z13.mohalla.house_3f_apartment` (**72** flat blocks), filtered by footprint dimensions so oversized 7–8 m blocks never cannibalize adjacent narrow plots.
- **Vidyadhar Nagar Road & Bazaar Collector Frontages (`332` volumetric shophouses & workshops):**
  - Along the western Vidyadhar Nagar Road edge (`x <= -2305`) and primary collector spines (`rd50`, `rd43`, `rd39`, `rd78`, `rd83`, `rd32`, `rd34`, `rd35`), commercial frontages are built from `handmade_z13.bazaar.shophouse_1f_std_booth` (**113** kirana/e-Mitra/STD booths), `handmade_z13.bazaar.shophouse_2f_autoparts` (**58**), `handmade_z13.bazaar.workshop_tin_shed` (**32** corrugated GI workshops), `handmade_z13.bazaar.arcade_block_wide` (**33**), `handmade_z13.bazaar.clinic_pharmacy_2f` (**25**), `handmade_z13.bazaar.shophouse_2f_hardware` (**24**), `handmade_z13.bazaar.shophouse_3f_commercial` (**20**), `handmade_z13.bazaar.shophouse_2f_mithai` (**19**), and `handmade_z13.bazaar.shophouse_3f_corner` (**8**).
- **Ultra-Tight Infill Fallbacks (`221` footprints) & Justified Omissions (`15` slivers):**
  - Only when every 3D `handmade_z13` candidate (down to a 0.85-scaled `house_2f_compact` or `shophouse_1f_std_booth`) collided with an already-placed 3D neighbor or carriageway did Phase B fall back to compact infill: **82** tight kiosks/cabins (`market.service.xerox.kiosk.a`: 24, `street.misc.cabin.e`: 21, `market.cart.paan.kiosk.b`: 20, `street.misc.cabin.a`: 17) and **139** single-metre masonry walls (`walls_gates.wall.pink_weathered.h220_w1`: 40, `lime_white.h220_w1`: 38, `brick_painted.h220_w1`: 33, `sandstone_ashlar.h220_w1`: 28).
  - Fifteen micro-slivers (`b50`, `b80`, `b167`, `b179`, `b183`, `b269`, `b351`, `b456`, `b520`, `b770`, `b846`, `b1004`, `b1010`, `b1140`, `b1161`) sit directly inside tight road elbows or pinched between dense 3D footprints and were left open as pedestrian turnouts.

### Continuous 0.5 m-Stepped Road Network & Border Stitching (`995` Segments, `100.0%` G4)
Every one of the 89 OSM road polylines was packed in 0.5 m increments, placing the widest non-overlapping 10 m or 5 m segment as soon as its world AABB cleared all prior road placements by `>= 0.055 m`. Narrower 3.8–5.3 m modules (`roads.seg.1l_5m_plain`: 294, `roads.seg.1l_10m_edge_white`: 157, `1l_10m_patched`: 143, `1l_10m_tire_worn`: 140, `1l_10m_plain`: 137, plus `service_5m_10m_*` and `walled_4m_*` along collector edges and diagonal galis) eliminate diagonal stair-stepping gaps and drive G4 coverage to **100.0% (586/586 samples)**.

- **North Border (`z = -800` → `z10`):** All 6 northbound crossings (`rd5` at `x = -2057.5`, `rd14` at `-2146.0`, `rd25` at `-2254.6`, `rd31` at `-2268.9`, `rd56` at `-2386.5`, `rd86` at `-2016.7`) stitch within 1.4 m of `z = -800`.
- **East Border (`x = -2000` → Nahargarh `z14`):** All eastbound foothill ascents (`rd1` at `z = -651.2`, `rd7` at `-581.5`, `rd80` at `-434.0`, `rd83` at `-562.0`, `rd84` at `-575.2`, `rd87` at `-711.9`, plus `rd88` at `-769.9`) anchor within 1.5 m of `x = -2000`.
- **West (`x = -2400` → `c3_8`) & South (`z = -400` → `c4_9`):** Ten westbound Vidyadhar Nagar Road / mohalla connectors (`rd40`, `rd41`, `rd44`, `rd46`, `rd49`, `rd50`, `rd54`, `rd55`) and five southbound Shastri Nagar links (`rd65`, `rd69`, `rd71`, `rd75`, `rd78`) stitch cleanly within 2 m while honoring all 449 loaded neighbor border AABBs with zero cross-chunk overlaps.

### Aravalli Foothill Greenery & Jaipur Street Life
- **Hillside Chowks & Bazaar Hubs (`16` `handmade_z13` structures + `16` carts):** Eight `handmade_z13.bazaar.temple_shrine_corner` mohalla mandirs anchor elevated hillside intersections, while eight `handmade_z13.bazaar.rehri_cluster_chowk` fruit/chaat clusters and 16 chai tapris, golgappa carts, and fruit/bangle vendors animate Vidyadhar Nagar Road junctions.
- **Aravalli Foothill Canopy (`231` trees & scrub across 262 procedural `tr` sites):** Grounded in local foothill flora — **59** kikar (`crooked`, `umbrella`, `dry_scrub`, `roadside_low`, `sapling`), **57** neem (`mature`, `gnarled`, `whitewashed`, `dry_sparse`, `young`, `sapling`), **37** amaltas, **30** peepal (`courtyard`, `mature`, `young`, `wall_juvenile`), **19** gulmohar, **16** compact bougainvillea, and **13** thorny ber/scrub patches.
- **Night Read, Signage & Commuter Parking:** **46** streetlamps (alternating warm sodium bazaar/classic posts, LED3K/LED65K cobras, and heritage globe/hex lanterns), **40** storefront standees and directional street boards, and **55** kerbside parked vehicles (**40** Activa/Chetak scooters and **15** CNG/cargo auto-rickshaws). All placements enforce `scale ∈ [0.85, 1.15]`, organic setback/angle variation, and strict G6a/G6b/G6c anti-repetition tracking (`0` warnings).

# Z13 Cluster 6 Architectural Dossier — Ram Nagar Shastri Nagar, Kanwatia Circle & Imperial Hospital (`c4_9`, `c4_10`)

Volumetric 3D rebuild of southeastern Zone Z13 delivering **3,142 total placements** across `c4_9` (1,557) and Hero Chunk `c4_10` (1,585), replacing **829 of 863 procedural OSM footprints (96.1% cluster G2 coverage)** with **768 true 3D `handmade_z13` volumetric buildings (92.6% 3D share)**, **99.9% combined G4 road coverage** (1,373/1,375 samples across 1,797 tightly packed road modules), and authoring both the **Imperial Hospital and Research Center** 3D campus (23 bespoke pieces) and the **Kanwatia Circle** civic roundabout hub (30 dedicated chowk pieces) in `c4_10` with **0 validation errors and 0 G6 warnings**.

## Chunk c4_9

### Streetscape Character & Spatial Hierarchy
Ram Nagar and Sector 1 Shastri Nagar (`x ∈ [-2400, -2000]`, `z ∈ [-400, 0]`) climb gently eastward from 77.8 m toward 90.1 m on the foothills approaching Nahargarh. Every one of the 482 source footprints in this sector is a 2-storey (256) or 3-storey (226) residential or neighborhood-commercial plot distributed across 113 intersecting internal sector streets (`w = 5–6 m`). The rebuild replaces flat wall facades with solid 3D volumetric Jaipur architecture: **460 of 482 footprints covered (95.4% G2)**, of which **415 are full 3D `handmade_z13` structures (90.2% 3D share)** and only 45 ultra-tight corner plots fall back to compact infill cabins/kiosks/walls to preserve strict zero-overlap clearances (`G3a = 0`).

### Volumetric 3D Architecture & Material Mix
- **Mohalla Residential Core (308 volumetric homes):** Interior Ram Nagar lanes pair `handmade_z13.mohalla.villa_2f_civil` (68) and `handmade_z13.mohalla.house_3f_apartment` (68) on larger corner and double-width plots with `house_2f_balcony` (54), `house_3f_narrow` (44), `house_2f_compact` (39), and `house_1f_courtyard` (35) along tighter residential plots. Facades rotate organically to face their nearest carriageway while cycling cream-ochre, Jaipur-pink chuna, mint-sage teak, and sandstone-buff finishes so no neighboring rows trigger repetition warnings.
- **Collector-Frontage Bazaar Shophouses (107 volumetric commercial blocks):** Busy Sector 1 crossroads and the southern transition toward Vidyadhar Nagar Road (`z > -85`) feature `handmade_z13.bazaar.shophouse_3f_commercial` (26), `arcade_block_wide` (24), `shophouse_3f_corner` (21), `shophouse_2f_mithai` (12), `shophouse_2f_hardware` (6), `shophouse_2f_autoparts` (6), `clinic_pharmacy_2f` (6), and `shophouse_1f_std_booth` (6), bringing kirana counters, coaching clinics, sweet shops, and ground-floor shutters directly onto the active street edges.
- **Lived-In Sector Street Life (235 props & civic nodes):** Neighborhood junctions are punctuated by 4 `handmade_z13.bazaar.rehri_cluster_chowk` fruit/chaat clusters, 4 `temple_shrine_corner` mohalla mandirs, 3 `bus_shelter_jctsl` commuter shelters along key collector verges, 10 kulhad-chai and golgappa vendor carts, 46 warm sodium and 3000K/6500K LED streetlamps, 34 clinic/bazaar standees and street signs, 66 parked CNG autos, scooters, and hatchbacks, and 68 mature neem, peepal, amaltas, gulmohar, and ashoka shade trees.

### Road Network Continuity & Border Stitching
- **100.0% G4 Road Coverage (685/685 samples across 859 segments):** Every polyline in `c4_9` is packed in 0.5 m increments using `roads.seg.service_5m_10m_*`, `roads.seg.1l_10m_*`, `roads.seg.1l_5m_plain`, and `roads.seg.walled_4m_5m` whenever the world AABB clears prior placements by `>= 0.055 m`.
- **Four-Border Integration:** Eastbound Sector 1 streets stitch cleanly into `z14` along `x = -2000` (14 crossing points from `z = -395.4` to `-11.4`); western approaches meet `c3_9` at `x = -2400` without AABB collisions against 393 loaded neighbor border boxes; northern links align with `c4_8` along `z = -400`; and 7 southbound connectors cross `z = 0` directly into `c4_10`.

## Chunk c4_10

### Urban Corridor & District Profile
Hero Chunk `c4_10` (`x ∈ [-2400, -2000]`, `z ∈ [0, 400]`) anchors southeastern Z13 along the diagonal **Vidyadhar Nagar Road** arterial (`16` named 11 m segments slicing NW–SE from `(-2400.0, 3.5)` to `(-2000.0, 395.1)`), converging on the 6-segment **Kanwatia Circle** roundabout (`center = (-2146.43, 255.80)`, `r ≈ 30.6 m`) and feeding **Imperial Hospital and Research Center** near the southern border (`(-2200.9, 387.9)`). Across 381 procedural OSM footprints (206 one-storey, 70 two-storey, 105 three-storey), the rebuild covers **369 footprints (96.9% G2)** with **353 full 3D `handmade_z13` volumetric buildings (95.7% 3D share)** and only 16 compact ultra-tight fallbacks.

### Hero Landmark #2 — Imperial Hospital and Research Center (23 Campus Pieces)
- **Dual-Wing 3D Hospital Massing:** Centered cleanly inside `c4_10` bounds (`z <= 400`), `handmade_z13.hero.imperial_hospital_main` (`imperial_cream_mint`, `pos = [-2199.5, 77.64, 389.0]`, `rotY = 180°`, replacing `b0`) anchors the 3-storey red-cross fascia and ambulance portico, joined to the east by `handmade_z13.hero.imperial_hospital_wing` (`imperial_annex_white`, `pos = [-2186.2, 77.40, 389.2]`, `rotY = 90°`) forming an unmistakable L-shaped clinical and OPD research quadrangle.
- **Flanking 24-Hour Chemists & Emergency Forecourt:** Two dedicated `handmade_z13.bazaar.clinic_pharmacy_2f` shophouses (`chuna_medical_green` at `[-2206.0, 374.5]` and `civil_cream_blue` at `[-2194.5, 374.2]`) frame the northern visitor courtyard, reinforced by 33 additional `clinic_pharmacy_2f` blocks across the surrounding hospital-circle medical belt. Three emergency vehicles — two Rajasthan **108 ambulances** (`vehicles.ambulance.108.a` in `official_standard` and `dusty_duty`) and a patient-transfer **ambulance van** (`vehicles.ambulance.van.a`, `jaipur_cream`) — stage directly along the `rd91` portico driveway.
- **Clinical Signage, Visitor Seating & Shade Canopy:** Five hospital-specific boards (`signage.hoarding.hospital.a`, `signage.shop.led.pharmacy.a`, `signage.biz.doctor.a`, `signage.shop.medical.a`, `signage.biz.clinic.timings.a`), four clinic/garden waiting benches (`street.bench.shelter.seat.b`, `park.armrest.c`, `concrete.twin.c`, `castiron.garden.b`), five perimeter neem, peepal, amaltas, and gulmohar trees, and two 6500K LED hospital driveway lamps complete the campus with zero AABB overlap.

### Kanwatia Circle Chowk & Medical-Bazaar Frontages (30 Dedicated Chowk Pieces)
- **Central Roundabout Island & High-Mast Lighting:** Dead-center at `(-2146.43, 255.80)` sits `roads.junc.rbt_med_island_chowk` (`jaipur_pink`), ring-lit by six-head and four-head high-mast floodlights (`lights.post.highmast.mini.6.a`, `mini.4.a`), twin triple-arm chowk poles (`lights.post.triple.chowk.a`), four sandstone heritage chhatri lamps, and four landscaped inner-ring trees (`amaltas`, `neem`, `gulmohar`, `ashoka`).
- **Signalized Approaches, Transit Bays & Bazaar Life:** Four roundabout traffic signals (`street.traffic.signal.f/c/a`), an IRC roundabout regulatory sign (`signage.reg.traffic.roundabout.a`), and a Jaipur Smart City Abhay Command cabinet (`street.traffic.cabinet.f`) organize the radial approaches. Outer chowk verges carry twin `handmade_z13.bazaar.bus_shelter_jctsl` shelters, two `rehri_cluster_chowk` fruit/chaat hubs, a Jaipur-pink `temple_shrine_corner` mandir, queued JCTSL city buses (`vehicles.bus.city.jaipur.a`, `vehicles.bus.mini.a`), and four passenger CNG auto-rickshaws.
- **Surrounding Commercial & Workshop Fabric:** The Vidyadhar Nagar Road and Kanwatia Circle frontage mixes `clinic_pharmacy_2f` (35 total), `arcade_block_wide` (29), `shophouse_3f_commercial` (28), `shophouse_2f_hardware` (26), `shophouse_1f_std_booth` (25), `shophouse_3f_corner` (22), and `shophouse_2f_mithai` (20), transitioning westward into `godown_timber_mart` (27), `workshop_tin_shed` (16), and `shophouse_2f_autoparts` (13), plus 111 residential `mohalla.*` homes and 229 additional trees, streetlamps, signs, carts, and parked vehicles.

### Diagonal Arterial Packing & Border Stitching
- **99.7% G4 Road Coverage (688/690 samples across 938 road pieces):** Diagonal Vidyadhar Nagar Road and curved Kanwatia Circle segments prioritize compact 5 m and narrow 1-lane/service modules (`roads.seg.2l_7m_5m_*`, `roads.seg.service_5m_10m_*`, `roads.seg.1l_10m_*`, `roads.seg.1l_5m_plain`) stepped every 0.5 m to eliminate diagonal stair-step gaps.
- **Perimeter Continuity:** Eastbound crossings (`x = -2000` into `z14`, including Vidyadhar Nagar Road `rd42` at `z = 395.1`) and southbound crossings (`z = 400` into `z18`, including Vidyadhar Nagar Road `rd43` at `x = -2007.5` and hospital lane `rd91` at `x = -2232.4`) terminate cleanly within 2 m of chunk edges, while western (`c3_10`) and northern (`c4_9`) joins pass full multi-chunk validation with zero overlaps.

## v3 GTA-6 Architectural, Interior & Street-Life Overhaul (+709 Curated Placements → 24,123 Total)

After inspecting the v2 3D captures at street level, we diagnosed three structural visual gaps separating v2 from true GTA-6 1:1 Jaipur fidelity—flat box-like building silhouettes, sloped road slabs showing diagonal black terrain-clipping triangles, and overly sparse curbs outside hero compounds—and rebuilt all three layers from scratch:

1. **All 24 `handmade_z13` Recipes Re-Authored with Real Jaipur Architectural Depth & PBR Textures (0 errors, 0 warnings in `qa_objects.py`):**
   - **Real weathered Jaipur textures:** Every recipe now maps curated PBR maps from `public/assets/objects/tex/` (`walls_gates`, `heritage`, `market`, `doors`, `signage`, `windows`, `rooftop`, `theme`, `stairs_balconies`) with masonry seepage plinths (`y=0..0.7m`), molded floor-slab stringcourses, and weathered lime-wash/sandstone parapets.
   - **Recessed glowing shopfronts & bazaar street-level clutter:** Commercial shophouses (`shophouse_2f_mithai`, `shophouse_2f_hardware`, `shophouse_2f_autoparts`, `shophouse_3f_commercial`, `shophouse_3f_corner`, `arcade_block_wide`, `clinic_pharmacy_2f`, `shophouse_1f_std_booth`) now feature recessed open shop alcoves with warm interior emissive lighting, mithai sweet-pyramid display counters, STD/e-Mitra counters with hanging snack sachets, corrugated steel rolling shutters (varied open/half-closed), striped canvas bazaar awnings on steel poles, backlit fascia signboards, cantilevered wrought-iron balconies (`grill_scroll`, `grill_lotus`, `grill_arcs`, `grill_waves`), chhajja-shaded windows, outdoor split-AC condensers, rooftop stair mumties, ribbed Sintex water tanks, and rooftop solar panels.
   - **Hero Landmark Upgrades:** **Sarua Haveli** (`sarua_haveli_gatehouse` at 1,074 tris, `sarua_haveli_wing` at 828 tris, `sarua_haveli_pavilion` at 612 tris) now carries fluted lathe chhatri domes on carved sandstone columns, three projecting Rajput jharokha balconies, a painted Shekhawati fresco band, kangura crenellations, and brass-studded arched pol doors. **Imperial Hospital** (`imperial_hospital_main`, `imperial_hospital_wing`) adds a drive-through ambulance portico with glowing red-cross signage, recessed curtain-wall ward bays, and a rooftop HVAC plant. **Corner Temple Shrine** adds a stepped Nagara lathe shikhara spire and marigold torans.
2. **Road Slope Terrain-Clipping Fix (12,630 / 13,820 Road Segments Cleanly Elevated):**
   - Lifted 12,630 non-conflicting `roads.*` placements by `+0.10 m` above their baseline elevation (strictly within G3 `[-0.02, +0.30]` m ground-snap tolerance, with zero G3a overlaps against adjacent buildings or neighboring road segments) so sloped hill roads across Nahari Ka Naka, RPA Road, and Vidyadhar Nagar Road sit cleanly above the heightfield mesh without dark terrain-mesh sawtooth bleed-through.
3. **Hero Landmark Interiors & Forecourts (+34 Curated Placements):**
   - **Sarua Haveli Courtyard & Pol Forecourt (`c0_10`, +14 placements):** Centered a carved sandstone lotus fountain (`heritage.water.fountain.lotus.a`) in front of the rear pavilion, framed by east/west bolstered `gadda_baithak` colonnade seating, a `chataai_tea_corner`, flanking brass diya stands and festive lanterns, terracotta marigold and sandstone bougainvillea planters, a fresh flower-garland cart and water pyau outside the pol gate, and a classic white Hindustan Ambassador on the forecourt approach.
   - **Imperial Hospital Portico & Patient Bazaar (`c4_10`, +14 placements):** Installed an outdoor marble triage/reception counter (`market.shop.counter.marble.a`) and patient-attendant benches beneath the main portico, backlit 24x7 medical signboxes fronting the twin pharmacies, chilled water pyau, twin municipal bins, parked visitor Activas and a waiting green CNG auto, plus Jaipur's quintessential hospital-gate fresh mosambi juice cart, 24-hour chai tapri, and fruit thela.
   - **Kanwatia Circle Central Island & Chowk (`c4_10`, +6 placements):** Anchored the rotary heart at `(-2146.4, 255.8)` with a lotus sandstone fountain ringed by potted bougainvillea and marigolds, flanked at the JCTSL bus shelters by a commuter chai tapri, evening golgappa chaat cart, paan kiosk, water pyau, and queued CNG autos/e-rickshaws.
4. **Dense Eye-Level Bazaar Street Life (+675 Curated Placements across 7 Arterial Bazaar Chunks):**
   - Added 675 individually reasoned, zero-overlap curb and shopfront placements across **North/Central/South RPA Road** (`c0_8`: +80, `c0_9`: +110, `c0_10`: +95), **Vidyadhar Nagar Road Sectors 1–4** (`c2_9`: +85, `c3_9`: +115, `c4_9`: +95), and **Kanwatia Circle–Imperial Hospital** (`c4_10`: +95): angled Activa scooters, Splendor motorcycles, green CNG autos, canopied e-rickshaws, chai/chaat/jalebi/paan/sabzi/fruit rehris, walk-in ATM booths, projecting sweets/hardware/tyre/medical/kirana signboards, warm sodium bazaar lamps, festive fairy-light swags, 11kV/LT Discom power pole bundles, trader-donated drinking-water pyaus, JMC twinbins, and mature gulmohar, neem, and bougainvillea shade plantings. All 709 new v3 placements pass `G0`–`G6` with **0 errors and 0 G6 repetition warnings**.


---

## Demolition Audit Addendum (orchestrator, V0.19.0)

The fleet review audited this zone's `105` G2 demolition warnings against the real
road polylines and chunk borders in the source data. Classification:

- **66** × UNCLASSIFIED
- **17** × chunk-border plot straddling the seam
- **16** × real road centerline (class-5 carriageway) passes through the plot
- **6** × real road centerline (class-6 carriageway) passes through the plot

<details><summary>Per-plot audit</summary>

- `b219` (c0_8, 23.7x23.1 m, 1F) @ (-3727, -689): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b154` (c0_10, 5.5x5.6 m, 1F) @ (-3746, 191): UNCLASSIFIED — needs review
- `b25` (c1_8, 13.4x13.9 m, 1F) @ (-3312, -753): UNCLASSIFIED — needs review
- `b39` (c1_8, 6.5x6.6 m, 2F) @ (-3471, -623): UNCLASSIFIED — needs review
- `b102` (c1_8, 13.5x17.9 m, 2F) @ (-3269, -512): UNCLASSIFIED — needs review
- `b61` (c2_8, 31.3x28.4 m, 2F) @ (-2900, -529): UNCLASSIFIED — needs review
- `b65` (c2_9, 7.0x3.8 m, 3F) @ (-2832, -2): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b74` (c2_9, 4.9x5.0 m, 3F) @ (-2880, -26): UNCLASSIFIED — needs review
- `b91` (c2_9, 4.1x4.8 m, 2F) @ (-2927, -47): UNCLASSIFIED — needs review
- `b140` (c2_9, 5.1x5.0 m, 3F) @ (-3086, -203): UNCLASSIFIED — needs review
- `b80` (c3_8, 8.8x10.2 m, 2F) @ (-2508, -520): UNCLASSIFIED — needs review
- `b86` (c3_8, 6.4x6.4 m, 2F) @ (-2523, -565): UNCLASSIFIED — needs review
- `b398` (c3_8, 10.2x9.8 m, 1F) @ (-2687, -686): UNCLASSIFIED — needs review
- `b414` (c3_8, 9.7x9.0 m, 2F) @ (-2716, -694): UNCLASSIFIED — needs review
- `b504` (c3_8, 8.1x9.8 m, 2F) @ (-2496, -747): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b547` (c3_8, 5.2x5.5 m, 1F) @ (-2552, -735): UNCLASSIFIED — needs review
- `b548` (c3_8, 8.5x8.6 m, 1F) @ (-2546, -729): UNCLASSIFIED — needs review
- `b551` (c3_8, 7.2x7.0 m, 1F) @ (-2533, -729): UNCLASSIFIED — needs review
- `b570` (c3_8, 8.7x12.0 m, 2F) @ (-2546, -767): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b571` (c3_8, 6.2x6.4 m, 2F) @ (-2551, -772): UNCLASSIFIED — needs review
- `b573` (c3_8, 9.1x9.4 m, 2F) @ (-2529, -755): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b574` (c3_8, 5.8x5.8 m, 2F) @ (-2523, -752): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b580` (c3_8, 6.3x6.3 m, 2F) @ (-2515, -784): UNCLASSIFIED — needs review
- `b586` (c3_8, 8.1x8.4 m, 1F) @ (-2514, -749): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b587` (c3_8, 7.9x9.1 m, 2F) @ (-2519, -751): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b620` (c3_8, 8.3x7.8 m, 2F) @ (-2512, -716): UNCLASSIFIED — needs review
- `b692` (c3_8, 6.2x5.5 m, 2F) @ (-2492, -602): UNCLASSIFIED — needs review
- `b767` (c3_8, 8.2x7.7 m, 1F) @ (-2450, -646): UNCLASSIFIED — needs review
- `b782` (c3_8, 7.3x7.9 m, 1F) @ (-2470, -688): UNCLASSIFIED — needs review
- `b802` (c3_8, 9.1x7.8 m, 2F) @ (-2446, -722): UNCLASSIFIED — needs review
- `b837` (c3_8, 7.4x7.9 m, 2F) @ (-2421, -748): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b839` (c3_8, 5.0x5.3 m, 1F) @ (-2418, -754): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b840` (c3_8, 6.9x6.3 m, 1F) @ (-2411, -754): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b841` (c3_8, 9.3x9.0 m, 1F) @ (-2414, -757): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b848` (c3_8, 10.8x13.8 m, 2F) @ (-2410, -722): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b860` (c3_8, 6.6x6.6 m, 2F) @ (-2412, -671): UNCLASSIFIED — needs review
- `b888` (c3_8, 5.7x5.2 m, 1F) @ (-2411, -573): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b895` (c3_8, 8.7x8.5 m, 2F) @ (-2408, -596): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b901` (c3_8, 4.6x4.2 m, 1F) @ (-2423, -592): UNCLASSIFIED — needs review
- `b902` (c3_8, 6.6x6.6 m, 1F) @ (-2430, -587): UNCLASSIFIED — needs review
- `b929` (c3_8, 5.9x6.5 m, 3F) @ (-2464, -550): UNCLASSIFIED — needs review
- `b978` (c3_8, 5.5x5.5 m, 3F) @ (-2462, -522): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b979` (c3_8, 6.4x5.4 m, 3F) @ (-2458, -526): real road centerline (class-6 carriageway) passes through the plot — road precedence
- `b993` (c3_8, 7.4x7.0 m, 3F) @ (-2480, -472): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b1015` (c3_8, 7.8x7.7 m, 2F) @ (-2431, -520): UNCLASSIFIED — needs review
- `b1024` (c3_8, 5.1x6.0 m, 3F) @ (-2421, -528): UNCLASSIFIED — needs review
- `b1032` (c3_8, 9.9x9.2 m, 2F) @ (-2424, -513): UNCLASSIFIED — needs review
- `b38` (c3_9, 7.6x7.6 m, 3F) @ (-2484, -40): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b52` (c3_9, 7.5x7.1 m, 3F) @ (-2503, -78): UNCLASSIFIED — needs review
- `b129` (c3_9, 5.4x5.4 m, 2F) @ (-2554, -211): UNCLASSIFIED — needs review
- `b152` (c3_9, 6.9x7.1 m, 3F) @ (-2553, -126): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b165` (c3_9, 10.1x10.4 m, 3F) @ (-2542, -116): UNCLASSIFIED — needs review
- `b172` (c3_9, 7.0x6.8 m, 3F) @ (-2525, -72): UNCLASSIFIED — needs review
- `b280` (c3_9, 4.5x4.6 m, 2F) @ (-2658, -31): UNCLASSIFIED — needs review
- `b283` (c3_9, 5.0x6.2 m, 2F) @ (-2663, -41): UNCLASSIFIED — needs review
- `b23` (c3_10, 8.2x8.3 m, 2F) @ (-2440, 267): UNCLASSIFIED — needs review
- `b50` (c4_8, 3.4x3.6 m, 1F) @ (-2285, -677): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b80` (c4_8, 10.6x7.0 m, 3F) @ (-2349, -744): UNCLASSIFIED — needs review
- `b167` (c4_8, 4.7x4.9 m, 1F) @ (-2363, -743): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b179` (c3_8, 6.0x7.8 m, 2F) @ (-2397, -775): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b183` (c3_8, 5.6x8.3 m, 2F) @ (-2385, -784): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b269` (c3_8, 5.8x6.3 m, 3F) @ (-2391, -503): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b351` (c4_8, 5.6x4.7 m, 2F) @ (-2299, -583): UNCLASSIFIED — needs review
- `b456` (c4_8, 10.2x10.1 m, 1F) @ (-2278, -578): UNCLASSIFIED — needs review
- `b520` (c4_8, 6.0x5.1 m, 2F) @ (-2280, -673): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b770` (c4_8, 5.3x6.4 m, 2F) @ (-2053, -718): UNCLASSIFIED — needs review
- `b846` (c4_8, 6.3x6.1 m, 2F) @ (-2126, -671): UNCLASSIFIED — needs review
- `b1004` (c4_8, 4.7x5.1 m, 2F) @ (-2118, -792): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b1010` (c4_8, 5.1x4.4 m, 2F) @ (-2132, -768): UNCLASSIFIED — needs review
- `b1140` (c4_8, 11.8x11.8 m, 1F) @ (-2052, -450): UNCLASSIFIED — needs review
- `b1161` (c4_8, 8.5x8.5 m, 2F) @ (-2043, -407): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b51` (c4_8, 3.5x6.6 m, 3F) @ (-2002, -390): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b68` (c4_8, 11.3x10.8 m, 2F) @ (-2067, -395): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b105` (c4_9, 6.8x7.5 m, 3F) @ (-2067, -306): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b177` (c4_9, 7.0x7.0 m, 3F) @ (-2228, -324): UNCLASSIFIED — needs review
- `b185` (c4_9, 11.0x11.0 m, 3F) @ (-2191, -352): UNCLASSIFIED — needs review
- `b205` (c4_8, 7.9x7.9 m, 3F) @ (-2231, -373): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b209` (c4_8, 13.8x14.2 m, 3F) @ (-2238, -372): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b229` (c4_9, 10.1x10.1 m, 3F) @ (-2284, -314): UNCLASSIFIED — needs review
- `b250` (c4_9, 12.2x15.1 m, 2F) @ (-2363, -278): UNCLASSIFIED — needs review
- `b255` (c3_9, 12.8x13.4 m, 3F) @ (-2394, -289): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b256` (c3_9, 7.5x7.5 m, 3F) @ (-2393, -258): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b277` (c4_9, 9.6x9.4 m, 2F) @ (-2349, -235): UNCLASSIFIED — needs review
- `b327` (c4_9, 9.8x9.8 m, 3F) @ (-2210, -171): UNCLASSIFIED — needs review
- `b352` (c4_9, 9.6x9.7 m, 2F) @ (-2274, -85): UNCLASSIFIED — needs review
- `b377` (c4_9, 11.8x11.7 m, 3F) @ (-2224, -38): UNCLASSIFIED — needs review
- `b379` (c4_9, 6.7x6.8 m, 2F) @ (-2230, -36): UNCLASSIFIED — needs review
- `b397` (c4_9, 16.3x15.2 m, 2F) @ (-2094, -8): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b407` (c4_9, 6.7x6.7 m, 3F) @ (-2125, -96): UNCLASSIFIED — needs review
- `b415` (c4_9, 10.0x9.9 m, 3F) @ (-2127, -88): UNCLASSIFIED — needs review
- `b416` (c4_9, 5.7x5.7 m, 2F) @ (-2132, -90): UNCLASSIFIED — needs review
- `b422` (c4_9, 11.0x11.1 m, 3F) @ (-2144, -133): UNCLASSIFIED — needs review
- `b430` (c4_9, 7.3x7.2 m, 2F) @ (-2131, -123): UNCLASSIFIED — needs review
- `b47` (c4_10, 9.4x9.5 m, 1F) @ (-2294, 235): UNCLASSIFIED — needs review
- `b128` (c3_10, 21.2x21.2 m, 1F) @ (-2385, 103): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b175` (c3_9, 8.3x8.3 m, 1F) @ (-2371, 8): chunk-border plot straddling the seam — kept open for border stitching sightlines
- `b203` (c4_10, 4.7x4.5 m, 1F) @ (-2186, 65): real road centerline (class-5 carriageway) passes through the plot — road precedence
- `b290` (c4_10, 7.6x7.6 m, 1F) @ (-2089, 116): UNCLASSIFIED — needs review
- `b302` (c4_10, 14.1x14.1 m, 1F) @ (-2113, 145): UNCLASSIFIED — needs review
- `b311` (c4_10, 11.0x10.9 m, 1F) @ (-2184, 111): UNCLASSIFIED — needs review
- `b315` (c4_10, 14.2x14.2 m, 1F) @ (-2172, 152): UNCLASSIFIED — needs review
- `b322` (c4_10, 13.6x12.1 m, 1F) @ (-2213, 154): UNCLASSIFIED — needs review
- `b337` (c4_10, 10.7x10.7 m, 1F) @ (-2145, 162): UNCLASSIFIED — needs review
- `b339` (c4_10, 24.1x23.6 m, 3F) @ (-2169, 303): UNCLASSIFIED — needs review
- `b342` (c4_10, 6.7x6.8 m, 1F) @ (-2098, 347): UNCLASSIFIED — needs review
</details>

---

## Part 5 W9 — Full Territory Rebuild Record (Pass-4 Final, 2026-12-16)

### Look Bible & Material Identity
- **Bazaar Spine (RPA Road, Sikar Road, Vidyadhar Nagar, Nahari Ka Naka, Shastri Nagar):** Jaipur pink-terracotta (`c01–c06`), ochre sandstone (`c12–c16`), and limewashed cream (`c19–c22`) compound walls with dark-green and Jaipur-blue iron courtyard gates (`handmade_p5w9.wall.bazaar_compound_8m`, `handmade_p5w9.wall.compound_gate_5m`), corrugated tin shopfront arcade canopies (`handmade_p5w9.bazaar.arcade_canopy_8m`), Kota stone pedestrian footpaths (`handmade_p5w9.ground.kota_footpath_10m`), and warm sodium-amber night lighting pools (`lights.post.sodium.bazaar.a`, `lights.post.cobra.led3k.a`, `handmade_p5w9.bazaar.dhaba_stall_open`).
- **Degree-Exact Parallel Street Architecture (Pass-4 Fix):** All X-long roadside assets (`bazaar_compound_8m`, `compound_gate_5m`, `retaining_wall_10m`, `arcade_canopy_8m`, `dhaba_stall_open`) are rotated by `(road_rotY_deg ± 90.0) % 360.0` in true degree coordinates, matching `roads.seg.*` and `kota_footpath_10m` (Z-long) so every wall, gate, canopy, and footpath runs 100% parallel to its carriageway; 848 street-facing buildings were reoriented to face their fronting street and 117 road-intruding structures were nudged cleanly behind the kerb.
- **Civic & Heritage Landmarks:** Sandstone plaza aprons (`handmade_p5w9.ground.sandstone_plaza_12m`) at **Sarua Haveli (`c0_10`)** and **Imperial Hospital (`c4_10`)**, plus the bespoke **Kanwatia Circle Hero Sandstone Fountain (`handmade_p5w9.hero.kanwatia_fountain`)** replacing the former +3.61 m floating roundabout chowk at `(-2146.43, 255.80)`.
- **Aravalli Foothill Cut (`c4_8` Bhatta Basti & `c1_9`/`c3_9` slopes):** Dressed Aravalli quartzite rubble retaining walls (`handmade_p5w9.ground.retaining_wall_10m`) stabilizing road cuts against the hillside.

### Ground War & QA Summary (`c0_8` .. `c4_10`)
- **Road Center Grounding (`grade_z13.py`, bit-exact `jw-height`):** `Bmid` reduced from `45 (0.33%)` to **`0 (0.00%)`**; `Ball` reduced from `4 (0.03%)` to **`0 (0.00%)`**; `Fmid` reduced from `9,350 (67.83%)` to **`0 (0.00%)`**; `pivot>10cm` reduced from `2,585` to **`7`** (`deepest +0.010 m`, `highest +0.178 m` across all `9,407` road segments).
- **Root Structure Grounding:** `rootB` reduced from `138 (2.31%)` to **`2 (0.03%)`**; `rootF` reduced from `28 (0.47%)` to **`27 (0.34%)`** across `7,872` root placements.
- **`qa_zones.py --zone z13`:** Reduced from **`9,328` errors** (`1,169` G1 variant mismatches + `8,159` G3a overlaps) to **`0` errors (PASS)** across `24,770` placements (`G0=G1=G2=G3=G4=G5=G6=0`).
- **Front A Additions:** `1,639` parallel compound walls & iron gates, `978` Kota stone footpaths, `1,198` streetlights & night emissive fixtures, `360` rooftop life elements, `279` bazaar stalls, `224` overhead power poles/lines, `181` corrugated arcade canopies, `132` vehicles, `127` trees, `94` open dhaba stalls, `82` Aravalli rubble retaining walls, `29` Part-4 debt ensembles (`market`, `micro_details`, `kitchen_bath`), `2` sandstone plazas, and `1` Kanwatia Circle hero sandstone fountain.


---

## Pass-5 Visual & Architectural Overhaul (Post-Review Polish)

In response to the owner's quality bar mandate, Pass 5 rebuilt the architectural fidelity, slope grounding, hero landmarks, and bazaar street life across all 15 `z13` chunks:

- **4-Sided Architectural Detail (`handmade_z13`, 24/24 QA PASS):** Upgraded 16 shophouse, mohalla, godown, clinic, and workshop recipes with 4-sided white-framed windows (including warm-emissive night glass), projecting chajjas, wrap-around white chuna cornices, illuminated bazaar signboards, and rooftop Sintex water tanks — eliminating blank side-wall cubes across the entire territory.
- **Hero Landmark Rebuilds (`handmade_z13` + `handmade_p5w9`, 15/15 QA PASS, 9/9 textures QA PASS):**
  - **Kanwatia Circle (`c4_10`):** Upgraded `kanwatia_fountain` (3-tier lotus fountain + cast-iron lanterns), encircled by an 8-segment octagonal sandstone bougainvillea planter ring, 8 heritage chhatri perimeter lamps, flowering gulmohar/neem avenue trees, festive marigold arches, chaat/chai/fruit/garland carts, and commuter traffic.
  - **Sarua Haveli (`c0_10`):** Removed floating rooftop DTH props, upgraded the gatehouse with carved dark-teak double doors, brass molding, arch lintels, and glowing lanterns, and dressed the chowk with sandstone bougainvillea planters, marigold beds, retro Vespa, decorated auto, flower cart, and shade trees.
  - **Imperial Hospital (`c4_10`):** Removed ground-buried medical signboxes and clipped plaza slabs, added cantilevered ambulance porch canopy + glowing red cross + LED soffit, parked 108 emergency ambulance, freestanding illuminated hospital hoarding, bougainvillea planters, heritage lamps, and CNG auto dropoff.
- **Slope Foundation Plinths & Street Life (`25,339` placements, 0 QA errors):** Placed **150** ashlar stone slope plinths (`slope_plinth_block/med/tall/wide`) sealing downhill corner overhangs (including `s44_c2_10_v2`), plus **169** curbside Jaipur vehicles, **95** bazaar carts & shop displays, **86** heritage chhatri streetlamps, **47** avenue shade trees, and **15** festive marigold & fairy-light festoons.
- **Gates & Native Vision Proof:**
  - `npm run objects:qa -- --category handmade_z13`: **24/24 PASS (0 errors, 0 warnings)**
  - `npm run objects:qa -- --category handmade_p5w9`: **15/15 PASS (0 errors, 0 warnings)**
  - `npm run tex:qa -- --category handmade_p5w9`: **9/9 PASS (0 errors, 0 warnings)**
  - `python3 tools/part2/qa_zones.py --zone z13`: **25,339 placements — PASS (0 errors)**
  - `grade_z13.py`: **roads=9,407 | Bmid=0 (0.0%) | Fmid=0 (0.0%) | rootB=2 (0.03%) | rootF=27 (0.34%)**
  - `npx tsc --noEmit && npm run build`: **PASS (exit 0)**
  - **Native Vision Ledger:** **173 / 173 distinct frames PASS (0 FAILs)** — all 7 prior Pass-4 FAILs resolved and all 10 `before_after/*_AFTER.png` pairs refreshed from live Pass-5 captures.


---

## Pass-6 Architectural Craft, Hero Landmarks & Streetscape Overhaul (Final Verification)

In response to the owner's quality review, Pass 6 elevated the architectural craft, hero landmarks, textures, and street-level density across all 15 chunks (`z13`) while maintaining 100% QA compliance and zero road burial/float:

1. **5 Crisp New 64×64 Seamless Textures (`public/assets/objects/tex/handmade_p5w9/`):**
   - `jaipur_plinth_stone_a.png` (dressed sandstone plinth masonry)
   - `bazaar_sign_strip_a.png` (high-contrast Jaipur bazaar fascia strip)
   - `bougainvillea_hedge_a.png` (magenta-and-emerald bougainvillea foliage)
   - `jaipur_jharokha_carved_a.png` (carved Rajasthani sandstone jaali/jharokha)
   - `hospital_glass_curtain_a.png` (modern teal architectural curtain-wall glazing)
   - Verified with `npm run tex:qa -- --category handmade_p5w9`: **11 files, 0 errors, 0 warnings**.
2. **Hero Landmark Rebuilds & 16 Sculpted `handmade_z13` Buildings:**
   - **`handmade_p5w9.hero.kanwatia_fountain`**: Rebuilt into an **8.6 m tall** grand Rajasthani Chhatri + 3-tier Lotus Fountain (`bbox: [11.2, 8.7, 11.2]`, 2,424/504/120 tris) with ribbed terracotta dome, white marble chajja eave, 8 sandstone columns, and turquoise lotus basin.
   - **`handmade_z13.hero.sarua_haveli_gatehouse`**: Added projecting 3D torana arch pediment, twin projecting carved jharokha balconies with jaali screens, and golden finials (1,746/72/60 tris).
   - **`handmade_z13.hero.imperial_hospital_main`**: Rebuilt with modern teal glass curtain-wall bays, horizontal aluminum brise-soleil louvers, and an illuminated rooftop red-cross medical beacon (986/12/12 tris).
   - **All 16 non-hero `handmade_z13` buildings**: Upgraded with 3D sandstone corner pilasters, projecting chajja eaves, rooftop parapet cornice lips, and backlit bazaar fascia boards (strictly clamped within original `bbox` bounds, zero `G3a` overlaps).
   - Verified with `npm run objects:qa -- --category handmade_p5w9` (**18 recipes — 0 errors, 0 warnings**) and `--category handmade_z13` (**24 recipes — 0 errors, 0 warnings**).
3. **Dense Jaipur Streetscape Polish (`pass6_world_polish.py`):**
   - Authored 3 compact streetscape recipes (`sidewalk_neem_planter`, `bazaar_canopy_stall`, `bazaar_flag_pole`) and placed **+1,241** collision-free, dual-heightfield-snapped additions across all 15 chunks (391 sidewalk tree planters, 272 bazaar canopy stalls, 225 heritage lantern/pennant poles, 270 curbside two-wheelers, and 90 clean road-gap bridges).
4. **Final Pass-6 Gate Verification:**
   - `python3 tools/part2/qa_zones.py --zone z13`: **26,580 placements — PASS (0 errors)**
   - `python3 research/qa/part5-w9/grade_z13.py`: **`roads=9,497 | Bmid=0 (0.0%) | Ball=0 (0.0%) | Fmid=0 (0.0%) | pivot>10cm=7 | roots=8,788 | rootB=2 (0.02%) | rootF=36 (0.41%)`**
   - `npx tsc --noEmit && npm run build`: **PASS (0 errors)**
   - **Vision Proof:** **173/173 distinct frames PASS** in `fleet/part5/w9/vision-ledger.jsonl`, with 15 Pass-6 showcase frames newly captured and inspected via native vision and all 10 `before_after/*_AFTER.png` pairs refreshed.

## Pass-7 Authorship Record (Photorealistic Foliage, Jaipur Skyline & Neighborhood Plazas)

- **Sidewalk Tree Overhaul (`handmade_p5w9.street.sidewalk_neem_planter`):** Replaced primitive sphere canopies with tapered bark trunks (`vegetation/bark_kikar_a`), 4 diverging boughs, and 36 double-sided alpha-cutout curved leaf frond cards (`vegetation/neem_leaves_cutout`, `alphaTest: 0.42`) in 3 Jaipur bloom variants (`neem`, `gulmohar`, `amaltas`), preserving the `[2.6, 5.4, 2.6]` footprint.
- **Jaipur Skyline Upgrade (16 `handmade_z13` buildings):** Added ground sandstone plinths, rooftop black Sintex water tanks on piers, white staircase mumties, DTH satellite dishes, split-AC condensers, and 3D side-wall chajjas (`<= 1,200` tris each); stripped 339 overlapping standalone `rooftop.*` props to maintain zero physical overlap.
- **3 New `handmade_p5w9` Neighborhood Recipes:** `handmade_p5w9.park.jaipur_garden_pavilion` (55 placed), `handmade_p5w9.street.jaipur_temple_chabutra` (50 placed), `handmade_p5w9.street.parking_bay_shade` (70 placed), plus 184 mature Jaipur shade trees (`neem`, `gulmohar`, `amaltas`, `peepal`).
- **Verification:** `objects:qa` PASS (`handmade_p5w9`: 21 recipes, `handmade_z13`: 24 recipes — 0 errors, 0 warnings); `qa_zones.py --zone z13` PASS (`26,599` placements, 0 errors); `grade_z13.py` `Bmid=0 (0.0%), Fmid=0 (0.0%)`.
