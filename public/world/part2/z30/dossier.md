# Zone Z30 Dossier — Statue Circle, Central Park & Tonk Road South

**Zone:** `z30` (`rect: [10, 19, 16, 19]`, X ∈ [0, 2800] m, Z ∈ [3600, 4000] m)
**Character:** Jaipur at its most civic — Statue Circle's Makrana marble island and signalized roundabout, Central Park's jogging track, National Flag mast, Stone Park sculptures and musical fountain plaza, Tonk Road (Sawai Mansingh Road) showroom & Surya Hospitals cluster, Moti Doongri Road & Anandpuri Park, and Adarsh Nagar residential-market grid.
**Neighbor Stitching:** North `z23` (`c10_18`–`c13_18`) and `z24` (`c14_18`–`c16_18`) along Z=3600; West `z29` (`c9_19`) along X=0; East `z25` (`c17_19`) along X=2800.

# c10_19 — Statue Circle, Bhagwandas Road & C-Scheme Civic Core

## Street Character & Urban Morphology
Chunk `c10_19` (world bounds `X: 0..400`, `Z: 3600..4000`) anchors the western civic heart of Zone Z30 where colonial-era Civil Lines avenues converge on **Statue Circle**, Jaipur's iconic marble memorial rotary honoring Maharaja Sawai Jai Singh II. Five radial spokes—**Bhagwandas Road** approaching from the south-west and continuing north-east toward C-Scheme, **Prithviraj Road** sweeping east toward Central Park, **Mahavir Marg** running north toward Panch Batti and MI Road, and the **Sarojini Marg** commercial crescent—carve the chunk into wide, leafy institutional wedges. Unlike the dense terracotta bazaars of the Walled City, plots here are generous, set behind low cream and buff sandstone compound walls shaded by mature neem, peepal, and gulmohar trees.

## Civic-Showpiece Palette & Material Strategy
Every façade and hardscape element in `c10_19` adheres to the District 3 civic-showpiece palette defined in `part1-w22-THEME.md`:
- **Primary Architecture (75%)**: Civil Lines Cream lime stucco (`#dfd3bc`), Mint Sage institutional plaster (`#b5c2b2`), Aravalli Buff Ashlar stone (`#c7b08e`), and Makrana Marble Ivory (`#eee8dc`) reserved strictly for Sawai Jai Singh II's memorial monument and the surrounding ornamental lotus basin.
- **Structural Neutrals (15%)**: Kota green-grey stone slabs (`#5e6f63`) for Statue Circle's pedestrian promenade and Central Park's western footpath entry, paired with granite charcoal kerbs (`#383a3d`) and sun-worn asphalt (`#5e5d5b`).
- **Measured Accents (≤10%)**: Dusty neem olive canopies (`#4b6339`), warm 2200K sodium streetlamps (`#ffaa44`) along Mahavir Marg and Bhagwandas Road, and cool 6000K showroom glass fronts (`#d6ecff`) on the C-Scheme commercial pockets along Sarojini Marg.

## Hero Landmark & Statue Circle Composition
- **Maharaja Sawai Jai Singh II Memorial (`b110`, `(52.9, 44.2, 3923.0)`)**: Placed the bespoke `handmade_z30.statue.jai_singh_marble.a` (`makrana_official`) dead-center inside the Statue Circle garden island, oriented toward the Prithviraj Road civic axis.
- **Ornamental Lotus Fountain (`b109`, `(61.0, 44.2, 3925.5)`)**: Positioned `heritage.water.fountain.lotus.a` (`sandstone_aged`) on the eastern garden quadrant of the rotary island, flanked by carved stone slab benches, ornamental flowerbeds, and four heritage park lamp posts (`lights.post.heritage.park.a`).
- **24-Segment Statue Circle Ring (`b85..b108`)**: Replaced all 24 radial perimeter footprint segments around the circular garden with an alternating rhythm of sandstone balusters, carved marble-toned compound walls, and low coping walls (`walls_gates.wall.sandstone_ashlar.h220_w3`, `walls_gates.wall.lime_white.h220_w3`, `heritage.balcony.jharokha.stone.a`) respecting each segment's exact tangent `rotY` while maintaining clean physical separation from the rotary carriageway.
- **Evening Social Edge**: Added Jaipur's trademark Statue Circle evening cold-coffee and chaat culture on the north-west pedestrian apron (`market.cart.chai.tapri.a`, `market.cart.chaat.golgappa.a`) clear of the outer carriageway, alongside traffic signal gantries controlling the five-way rotary merges.

## Per-Corridor & Building-Group Reasoning (`b0..b110`, 111/111 = 100.0%)
- **Bhagwandas Road & C-Scheme South-West (`b0..b27`)**: Government bungalows, regional bank branches, and heritage institutional offices composed from `theme.wall.plaster.cream_civil`, `theme.wall.plaster.mint_civil`, `walls_gates.wall.sandstone_ashlar.h250_w3`, and arched verandahs (`heritage.arch.cusped.sandstone.a`). Every plot retains its exact footprint center and street-facing rotation from `c10_19_analysis.json`.
- **Sarojini Marg Commercial & Café Strip (`b28..b56`)**: Modern C-Scheme boutiques, bakeries, and ground-floor showrooms pairing crisp glazed storefronts (`glass.door.shop.front.a`, `glass.window.curtain.wall.a`) with buff-stone piers and lime-washed upper walls (`theme.wall.plaster.chuna_fresh`, `walls_gates.wall.lime_white.h250_w3`), avoiding any monotonous repetition of identical refs or variants.
- **Mahavir Marg Institutional & Medical Edge (`b57..b84`)**: Multi-storey offices, coaching institutes, and clinics framing the eastern avenue approaching the Mahavir–Hospital Road roundabout. Combined `theme.wall.plaster.mint_civil`, `theme.wall.stone.buff_ashlar`, and `interior_arch.wall.double_door_opening_3m.a` with recessed shopfronts and mature neem/amaltas avenue shade (`tr0..tr14`).

## Road Network & Border Stitching (`rd0..rd45`, 397/397 = 100.0%)
All 46 polylines were hand-placed using `roads.seg.2l_7m_5m_dashed` and `roads.seg.2l_7m_5m_solid_yellow` on the 8.5 m arterials (**Bhagwandas Road**, **Prithviraj Road**, **Mahavir Marg**), `roads.seg.service_5m_5m` on 5–6 m collectors (**Sarojini Marg**), `roads.seg.1l_5m_plain` on tight rotary arcs and narrow residential spurs (preventing AABB corner overlaps), and `roads.footpath.kota_2x5m` / `paver_2x5m` on the Central Park west approach.
- **North border (`Z=3600` → `z23`)**: Mahavir Marg and C-Scheme collector lanes terminate cleanly within 2 m of `Z=3600` on their exact polyline headings.
- **West border (`X=0` → `z29`)**: Bhagwandas Road and western residential streets stitch within 2 m of `X=0`.
- **East border (`X=400` → `c11_19`)**: Prithviraj Road (`Z=3953.5`), Central Park west Kota footpath (`Z=3976.9`), the Mahavir–Hospital roundabout west arcs (`Z=3791..3815`), and the residential connector (`Z=3712.1`) all meet `c11_19` with zero cross-chunk AABB overlap.
- **South border (`Z=4000`)**: Southern Bhagwandas Road and Central Park perimeter paths end cleanly at `Z=3999`.

## QA Verification Summary
- **Total placements**: 413 (111 building replacements `b0..b110`, 45 trees/lamps/props/signals/carts/benches, 257 road segments `rd0..rd45`).
- **Coverage**: 100.0% buildings (111/111), 100.0% roads (397/397 samples within 8 m).
- **Gate status**: 0 errors, 0 warnings across G0, G1, G2, G3a/b/c, G4, and G6.

# c11_19 — Central Park North Lawn, Hospital Road & Ashok Nagar

## Spatial Identity & Civic Contrast
Chunk `c11_19` (`X: 400..800`, `Z: 3600..4000`) spans two dramatically different faces of central Jaipur divided by **Prithviraj Road** (`Z ≈ 3953..3978`). South of Prithviraj Road lies the lush northern sweep of **Central Park**—Jaipur's largest urban green lung—home to the towering 206-foot National Flag monument, the open-air Stone Park sculpture walk, the Musical Fountain promenade, and the signature red-oxide jogging loop. North of Prithviraj Road, the grid transitions into the quiet bungalow lanes of **Ashok Nagar** and **C-Scheme** bisected by **Ram Bilas Sarda Road**, **Adinath Marg**, **Vivekanand Marg**, and the brisk medical-commercial spine of **Hospital Road** serving the SMS Hospital district to the east.

## Material Palette & Landscape Integration
The visual hierarchy contrasts the park's monumental stonework and deep shade against the pale residential stucco of Ashok Nagar:
- **Central Park Civic Realm**: Makrana ivory stone (`#eee8dc`) and Karauli rose/buff sandstone (`#c7b08e`) for the flag pedestal and sculpture monoliths; Kota stone (`#5e6f63`) for formal gate aprons (Gates 3 and 4) paired with terracotta red-oxide pavers along the jogging loop; dusty olive neem, peepal, arjuna, and gulmohar canopies (`#4b6339`) providing dappled relief without neon saturation.
- **Ashok Nagar & Hospital Road Fabric**: Civil Lines Cream (`#dfd3bc`) and Mint Sage (`#b5c2b2`) bungalows along Vivekanand Marg and Adinath Marg, transitioning to clean glazed medical storefronts, pharmacy signage, and recessed diagnostic bays along Hospital Road under 2200K warm sodium and cobra-head streetlamps.

## Central Park Hero Landmarks & Park Furnishing
- **206-Foot National Flag Mast (`(512.2, 46.79, 3989.5)`)**: Installed bespoke `handmade_z30.park.national_flag_mast.a` (`civic_standard`) on the broad axial lawn north of the red-oxide jogging track `rd6` (deliberately sited 5.5 m north of the track centerline so pedestrians circulate cleanly around the base without bounding-box conflict), framed by stone benches and heritage lamp posts.
- **Stone Park Sculpture Walk (4× `handmade_z30.park.stone_sculpture.a`)**: Curated four alternating `rose_karauli` and `buff_weathered` sandstone monoliths along the Stone Park lawn and jogging loop (`X=469..717`, `Z=3978..3985`), creating visual waypoints for morning walkers from Gate 3 to the eastern Tonk Road verge.
- **Musical Fountain & Gates 3 & 4**: Anchored the twin-promenade plaza (`rd1`/`rd2`) with `heritage.water.fountain.lotus.a` (`marble_white`), formal arched gateways (`heritage.arch.cusped.sandstone.a`) flanked by stone piers along Prithviraj Road, manicured flowerbeds, twin waste bins, and Prithviraj Road bus shelters.

## Per-District Building Decisions (`b0..b165`, 166/166 = 100.0%)
- **Hospital Road Medical Corridor (`b0..b48`)**: Pharmacies, pathology labs, and specialist clinics fronting `rd25` and `rd31`. Dressed with `glass.door.shop.front.a`, `glass.window.curtain.wall.a`, `theme.wall.plaster.mint_civil`, and `theme.wall.plaster.cream_civil`, punctuated by street-side medical signage (`signage.shop.medical.a`) and a parked emergency ambulance van (`vehicles.ambulance.van.a`) tucked cleanly inside a south-side clinic pull-in bay at `(644.8, 49.84, 3765.0)`.
- **Central C-Scheme & Ram Bilas Sarda Road (`b49..b102`)**: Two-to-three-storey heritage bungalows and institutional offices lining `rd9`, `rd16`, and `rd17` in buff ashlar, chuna-washed lime plaster, and weathered sandstone compound walls (`walls_gates.wall.sandstone_ashlar.h250_w3`, `theme.wall.stone.buff_ashlar`), maintaining exact building orientations and street-frontage setbacks.
- **Vivekanand Marg & Adinath Marg Residential Enclaves (`b103..b165`)**: Quiet walled villas and low-rise residences around the U-shaped loop `rd27` and east-west avenues `rd12`, `rd18`, and `rd26`, combining `walls_gates.wall.lime_white.h220_w3`, `interior_arch.wall.double_door_opening_3m.a`, and courtyard shade trees (`tr7..tr14`) with continuous variant cycling to eliminate mechanical repetition.

## Road Topology & Four-Edge Border Stitching (`rd0..rd41`, 363/363 = 100.0%)
Every one of the 42 polylines is hand-authored with road widths matched to Jaipur's real street hierarchy: 7 m two-lane asphalt (`roads.seg.2l_7m_5m_dashed` / `solid_yellow`) on **Prithviraj Road** (`rd5`, `rd13`) and **Hospital Road** (`rd25`, `rd31`); 5 m collectors (`roads.seg.service_5m_5m`) on **Ram Bilas Sarda Road** (`rd9`, `rd16`, `rd17`), **Vivekanand Marg** (`rd18`, `rd22`, `rd26`), and **Adinath Marg** (`rd12`); 3.8 m plain lanes (`roads.seg.1l_5m_plain`) on interior residential loops and the tight eastern half of the Mahavir–Hospital roundabout (`rd35..rd39`); and distinct Kota, interlocking paver, and red-oxide 2×5 m footpaths across Central Park (`rd0..rd4`, `rd6`, `rd10`, `rd11`).
- **West border (`X=400` → `c10_19`)**: Prithviraj Road (`rd5`), Central Park west path (`rd0`), Mahavir–Hospital roundabout east arcs (`rd36`, `rd38`, `rd39`), Vivekanand Marg (`rd26`), and connector `rd40` align seamlessly to `c10_19` with zero AABB overlap.
- **East border (`X=800` → `c12_19`)**: Prithviraj Road (`rd13`), Adinath Marg (`rd12`), Hospital Road (`rd25`), and service lanes `rd23`/`rd24` hand off cleanly to the Tonk Road corridor in `c12_19` with verified physical clearance.
- **North border (`Z=3600` → `z23`)**: Vivekanand Marg (`rd22`) and north connectors (`rd20`, `rd21`, `rd23`) terminate within 2 m of `Z=3600`.
- **South border (`Z=4000`)**: Central Park's Gate 3 axial walk (`rd4`), Stone Park diagonal (`rd3`), Musical Fountain twin promenade (`rd1`/`rd2`), red-oxide loop (`rd6`), and northeast loop (`rd10`, `rd11`) continue cleanly to `Z=3999`.

## QA Verification Summary
- **Total placements**: 470 (166 building replacements `b0..b165`, 55 Central Park landmarks/sculptures/gates/lamps/benches/signage/vehicles/trees, 249 road and footpath segments `rd0..rd41`).
- **Footprint & Street Parity**: All 166 Ashok Nagar/Hospital Road structures and all 363 sampled road/park-path stations pass at 100.0%.
- **Gate status**: 0 errors, 0 warnings across G0, G1, G2, G3a/b/c, G4, and G6 (including zero cross-border overlaps with `c10_19` and `c12_19`).

# c12_19

## Spatial & Urban Character
Chunk `c12_19` (`X ∈ [800, 1200]`, `Z ∈ [3600, 4000]`) anchors the commercial-medical spine of Zone Z30 along **Sawai Mansingh Road** (Tonk Road southbound) and **Motidungri Marg** (northbound), bisected down the center by the **Jaipur Metro Orange Line (u/c)** pier corridor. The northwest quadrant sits immediately south of SMS Hospital along **Hospital Road** and **Underground parking Way**, while the southwest quadrant around `(941.8, 3861.3)` is dominated by **Surya Hospitals | Jaipur** fronting **Adinath Marg** and **Prithviraj Road**. East of Motidungri Marg, clean institutional blocks and service lanes step gently uphill toward the `c13_19` medical-campus transition at `X = 1200`.

## Architectural Palette & Material Strategy
Following `fleet/reports/part1-w22-THEME.md`, the Tonk Road frontage uses disciplined contemporary Jaipur civic-commercial materials rather than Old City bazaar plaster:
- **Charcoal granite & commercial glass**: `theme.wall.stone.granite_black_polished`, `theme.wall.stone.granite_grey_rough`, `glass.door.shop.front.a`, `glass.door.frameless.double.a`, and `glass.door.aluminum.sliding.3track.a` line the showrooms, pharmacies, and diagnostic labs facing Sawai Mansingh Road and Hospital Road.
- **Civil Lines stucco & mint sage**: `theme.wall.plaster.chuna_fresh` (`#dfd3bc`), `theme.wall.plaster.mint_civil` (`#b5c2b2`), `walls_gates.wall.lime_white.*`, and `walls_gates.wall.precast_rcc.*` articulate institutional hospital wings, residential staff quarters, and the eastern blocks along `rd3` and `rd4`.
- **Lighting & foliage temperature**: Cool 6000K–6500K LED cobra luminaires (`lights.post.cobra.led65k.tall.a`, `lights.post.cobra.led65k.a`, `lights.post.twin.boulevard.a`) and cool white clinical signboxes illuminate Sawai Mansingh Road and Surya Hospitals, shifting to 3000K/2200K streetlamps on quieter side streets (`Adinath Marg`, `Prithviraj Road`, eastern lanes), shaded by dusty-olive neem, arjuna, gulmohar, and amaltas avenue trees.

## Road Network & Border Stitching (431/431 G4 Samples — 100%)
- **Twin-Carriageway Tonk Road Spine**: `Motidungri Marg` (`rd37`/`rd12`, northbound east carriageway) is authored as 7 m two-lane segments (`roads.seg.2l_7m_10m_*`, `2l_7m_5m_dashed`), paired with a parallel 5 m southbound carriageway along `Sawai Mansingh Road` (`rd38`/`rd13`, `roads.seg.service_5m_10m_*`) leaving a clean central reserve for the `Jaipur Metro Orange Line (u/c)` (`rd0`). This avoids rotated-AABB collisions with west-side showroom walls (`b56`, `b57`) while keeping every 10 m polyline sample within `<= 8 m`.
- **Cross-Arterials & Feeders**: `Hospital Road` (`rd34`), `Underground parking Way` (`rd30`/`rd31`/`rd32`/`rd35`), `Adinath Marg` (`rd15`), `Prithviraj Road` (`rd21`/`rd24`), and eastern institutional connectors (`rd3`, `rd4`, `rd5`, `rd6`, `rd7`, `rd8`, `rd9`, `rd10`) are laid out with terrain-snapped `2l_7m_*`, `service_5m_*`, and compact `1l_5m_plain` segments.
- **Four-Border Continuity**:
  - North (`Z = 3600` to `z23`): `rd0`/`rd37`/`rd38` (Tonk Road), `rd30`/`rd31`/`rd32` (Underground parking Way).
  - West (`X = 800` to `c11_19`): `rd34` (Hospital Road, shortened to `2l_7m_5m_dashed` at `X = 807.4` to clear `c11_19#381`), `rd15` (Adinath Marg, nudged to clear `c11_19#312`), `rd24` (Prithviraj Road).
  - East (`X = 1200` to `c13_19`): `rd8` (`Z = 3613.1`, `3673.7`), `rd7` (`Z = 3769.8`), `rd3` (`Z = 3830.5`), `rd5` (`Z = 3843.8`), and `rd4` (`Z = 3960.9`), all terminating cleanly at `X ≈ 1197.2–1197.4` with zero overlap across `X = 1200`.
  - South (`Z = 4000`): `rd18`, `rd20`, `rd22` stitched cleanly within 2 m of the southern edge.

## Per-Group Placement Reasoning (418 Placements Total)
- **Surya Hospitals | Jaipur Hero Campus (`b19–b22`, `b127–b129` + 14 dedicated hero props)**: Centered on `(941.8, 3861.3)` between `Adinath Marg` and `Sawai Mansingh Road`, the main clinical pavilion (`b128`), west wing (`b20`), north diagnostic/pharmacy annex (`b21`), 4-storey medical plaza (`b22`), emergency wing (`b127`), and inpatient block (`b129`) combine black polished granite plinths, frameless double-glass doors, and clean precast RCC facades. The forecourt is dressed with a `108` emergency ambulance (`vehicles.ambulance.108.a`) and ambulance van (`vehicles.ambulance.van.a`), hospital hoarding, granite monolith (`walls_gates.site.name_block.granite_monolith`), main-gate security cabin (`street.misc.cabin.a`), no-honking hospital zone sign, green-yellow medical waste twinbin, 6000K clinical signbox, LED pharmacy fascia, and specialist clinic boards—each positioned clear of carriageway AABBs.
- **Hospital Road & Underground Parking Way Quadrant (`b0–b18`, `b23–b55`)**: Clinical annexes, medical-supply showrooms, and structured parking edges in mint-civil plaster, chuna stucco, charcoal aluminum storefronts, and buff sandstone ashlar, with varied rotations and scale jitter to prevent grid repetition.
- **Sawai Mansingh Road & Motidungri Marg Commercial Frontage (`b56–b71`)**: High-visibility glass storefronts, granite plinths, and backlit signage fronting both carriageways, paired with `signage.reg.metro.info.a` (`orange_line`) corridor totems, municipal traffic signals at the Hospital Road and Adinath Marg junctions, and a graphite JCTSL bus shelter set back on the west sidewalk at `(977.6, 3742.2)`.
- **Eastern Institutional & Residential Transition (`b72–b126`, `b130–b143`)**: Multi-storey institutional hostels, administrative wings, and quiet Prithviraj Road / Adinath Marg residences stepping from cool cream/mint plaster into warm ivory, sandstone ashlar, and soft Jaipur washes toward `c13_19`.
- **Street Furniture, Lighting & Urban Canopy**: 12 curated neem, arjuna, gulmohar, and amaltas trees, 6500K/3000K/2200K/heritage streetlamps, parked Jaipur CNG autos, stone and armrest benches, and Swachh Bharat twinbins.

## Quality Gate Verification
- **Placements**: `418` (`144/144` buildings = **100.0%**, `431/431` road samples = **100.0%**).
- **QA Result**: `OK c12_19` — **0 errors, 0 warnings** across G0, G1, G2, G3a (including cross-chunk checks with `c11_19` and `c13_19`), G3b, G3c, G3d, G4, and G6.

# c13_19

## Neighborhood Geography & Eastward Gradient
Chunk `c13_19` (`X ∈ [1200, 1600]`, `Z ∈ [3600, 4000]`) captures the urban seam east of Tonk Road where Jaipur's medical-institutional belt gives way to tranquil, tree-canopied residential neighborhoods stretching toward Anandpuri Park and `c14_19`. The western third (`X = 1200..1350`) holds large academic quadrangles (`b9`, `b30`, `b52`), hostel wings (`b16`, `b17`, `b27`, `b29`, `b43`, `b45`), and a multi-carriageway north-south institutional boulevard (`rd26`/`rd24` north, `rd1`/`rd10`/`rd46`/`rd47` south). East of collector avenue `rd31` (`X = 1350..1600`), the grain tightens into 2–3 storey family bungalows, courtyard villas, and compact apartment flats organized along curving crescents (`rd17`, `rd21`) and orthogonal residential lanes (`rd16`, `rd38`, `rd39`, `rd40`, `rd42`, `rd43`, `rd44`, `rd49`).

## Material Transition & Visual Identity
Rather than repeating Tonk Road's heavy black-granite commercial strip, `c13_19` stages a deliberate west-to-east material shift:
- **Western institutional campus (`X = 1200..1350`)**: Clean precast concrete (`theme.wall.concrete.precast_clean`, `walls_gates.wall.precast_rcc.*`), Civil Lines cream stucco (`theme.wall.plaster.chuna_fresh`, `chuna_aged`), mint sage (`theme.wall.plaster.mint_civil`), rough grey granite on the main campus hall (`b52`), and crisp aluminum-glass reception kiosks (`b31`, `b54`).
- **Central transition & eastern residential blocks (`X = 1350..1600`)**: Warmer Jaipur domestic finishes—Dholpur pink and Jodhpur buff sandstone ashlar (`walls_gates.wall.sandstone_ashlar.*`), fresh and weathered Jaipur pink (`pink_fresh`, `pink_weathered`, `jaipur_pink_faded`), whitewashed and marigold/indigo-washed brick (`brick_painted`, `brick_red`), and arcaded veranda fronts (`interior_arch.arch.semicircular_3m.a` at `b77`, `double_arcade_3m.a` at `b98`).
- **Lighting & lush canopy**: Cool 6500K twin-boulevard and tall cobra fixtures illuminate the institutional spine (`rd24`/`rd26`/`rd10`), warming down to 3000K neighborhood LEDs, 2200K classic sodium lamps, and heritage green park posts along `rd31`, `rd39`, `rd42`, and `rd16`. Ten strategically placed neem, arjuna, gulmohar, and amaltas trees echo the chunk's dense 235-tree real-world canopy without encroaching on carriageways.

## Road Network & Four-Edge Continuity (512/512 G4 Samples — 100%)
- **Multi-Carriageway Institutional Spine**: Because `rd27`/`rd26`/`rd24`/`rd25`/`rd30` (north) and `rd1`/`rd10`/`rd46`/`rd47` (south) run tightly parallel at 10–14 m center-to-center spacing, the main carriageways use 5 m wide `roads.seg.service_5m_10m_*` segments while parallel frontage lanes and tight junctions use compact 5×5 m `roads.seg.1l_5m_plain` segments. Every placement is snapped to `Heightfield.heightAt(x, z) + 0.04 m` with zero rotated-AABB overlap.
- **Border Stitches**:
  - West (`X = 1200` to `c12_19`): Clean handoffs on `rd14` (`Z = 3611.8`), `rd13` (`Z = 3679.5`, `3769.0`), `rd6`/`rd12` (`Z = 3831.2`), `rd8` (`Z = 3844.8`), and `rd7` (Prithviraj Road eastern extension at `Z = 3959.7`), all kept at `X >= 1202.2` to stay collision-free against `c12_19`.
  - North (`Z = 3600` to `z23`): `rd15`, `rd26`, `rd24`, `rd25`, `rd31`, `rd21`, and `rd20` stitched within 2–4 m of `Z = 3600`.
  - East (`X = 1600` to `c14_19`): `rd19` (`Z = 3601.9`), `rd17` (`Z = 3663.1`), `rd16` (`Z = 3697.9`), `rd54` (`Z = 3785.1`), `rd53` (`Z = 3838.7`), and `rd52` (`Z = 3926.5`); eastern border lodge `b153` was set back to `X = 1596.8` to clear `c14_19#53`.
  - South (`Z = 4000`): `rd5`, `rd1`, `rd0`, `rd46`, `rd2`/`rd47`, `rd48`, `rd50`, and `rd51` stitched cleanly along the southern edge.

## Per-Group Placement Breakdown (502 Placements Total)
- **Western Medical-Campus & Hostel Belt (`b10–b35`, `b42–b54`)**: Full 100% footprint replacement of every academic block, dormitory wing, faculty bungalow, and utility lodge east of `c12_19`. Tight neighbors `b18` and `b20` (`3.34 m` apart) use compact 1 m-wide `h220_w1` modules to maintain crisp AABB clearance.
- **Central Institutional-Residential Seam (`b0–b9`, `b36–b41`, `b72–b87`)**: Large institutional grounds (`b9`, `b39`, `b78`) framed by `rd31`, `rd21`, `rd36`, `rd45`, and `rd49`, paired with charcoal steel vehicle gates, a granite campus monolith at `rd31`/`rd29`, and a heritage-green sliding residential gate into `b39`.
- **Eastern Residential Grid (`b55–b71`, `b88–b174`)**: 104 individually varied 2–3 storey homes and low-rise flats spanning `rd16`, `rd17`, `rd37–rd44`, `rd49–rd54`. Tight corner pair `b109`/`b110` (`2.91 m` apart) uses `h220_w1` gatehouse/garden-annex modules with slight eastward setback clear of `rd39`.
- **Street Life & Civic Props**: 4 compound gates/monoliths, 8 calibrated streetlamps (`sl0–sl7`), 10 shade/flowering trees (`tr0–tr9`), Dholpur-pink stone and park-green benches, 2 Swachh Bharat twinbins, and 2 parked Jaipur CNG auto-rickshaws.

## Validation Summary
All 502 authored placements in `c13_19.json` pass every structural, geometric, terrain-snap, and anti-repetition gate cleanly (`175/175` procedural footprints covered, `512/512` polyline samples within 8 m of a road piece, and zero collisions across both internal bounds and the neighboring `c12_19` / `c14_19` seams).

# c14_19

## Overview & Urban Character
Chunk `c14_19` (`X ∈ [1600, 2000]`, `Z ∈ [3600, 4000]`) anchors the **Moti Doongri Road** commercial-residential corridor and the calm green precinct of **Anandpuri Park** (`1917.8, 3721.3`), spanning **Fateh Tibba**, **Manvi Ji Ka Bagh**, and the western residential blocks of **Adarsh Nagar** in Zone Z30 (*Statue Circle, Central Park & Tonk Road South*).

- **Total placements:** 663
- **Procedural building coverage:** 349 / 349 (**100.0%**)
- **Procedural road coverage:** 361 / 361 G4 samples (**100.0%**)
- **QA status (`qa_zones.py --zone z30`):** `OK` — **0 errors, 0 warnings** across G0, G1, G2, G3a–G3d, G4, and G6a–G6c.

## Palette & Architectural Language
Grounded in `public/world/part2/z30/notes.md` and `fleet/reports/part1-w22-THEME.md`, the architectural palette blends Z30's garden-residential civil lines character with the active neighborhood shopfronts of Moti Doongri Road and the subtler salmon-pink/ochre transition eastward toward Adarsh Nagar:

- **Cream stucco (`#dfd3bc`) & chuna lime:** Primary residential walls and shopfront upper stories using `walls_gates.wall.lime_white.{h180_w3,h220_w1,h220_w3,h250_w1,h250_w3}` (`chuna_white`, `warm_ivory`, `pale_ochre`) and `theme.wall.plaster.{chuna_fresh,chuna_aged,chuna_flaking,lime_white_fresh,lime_white_weathered}`.
- **Buff stone (`#c7b08e`) & sandstone trim:** Corner anchors, garden chhatri masonry, and plinths using `walls_gates.wall.sandstone_ashlar.*` (`jodhpur_buff`, `dholpur_pink`, `weathered_stone`), `walls_gates.wall.stone_rubble.h220_w3` (`aravalli_buff`), and `heritage.haveli.facade.panel.{a,b}` (`buff_sandstone`, `aged_ochre`).
- **Mint sage (`#b5c2b2`) & civic accents:** Mid-century bungalows, clinics, and institutional facades using `theme.wall.plaster.mint_civil` and `walls_gates.wall.lime_white.*` (`mint_lime`).
- **Neem olive (`#4b6339`) & seasonal bloom:** Canopy and park undergrowth around Anandpuri Park and Moti Doongri Road verges using `vegetation.tree.neem.*`, `peepal.*`, `amaltas.*`, `gulmohar.*`, trimmed hedges (`dusty_olive`, `fresh_park`, `monsoon_trimmed`), and marigold/rose/hibiscus/canna lily beds.
- **Eastward Jaipur-pink & ochre transition:** Selective `walls_gates.wall.pink_fresh.*`, `pink_weathered.*`, `brick_painted.*`, `theme.wall.plaster.jaipur_pink_faded`, and `mustard_faded` facades across Fateh Tibba and Adarsh Nagar edge lanes to bridge smoothly into `c15_19`.

## Border Stitching
All border-crossing road polylines terminate cleanly within 2 m of the chunk edges without overlapping ends:

- **North (`Z = 3600`, `z24`):** Moti Doongri Road (`rd0` 5 m segment centered at `Z = 3602.59`, leading edge `Z = 3600.09`, 0.09 m from border), plus northern service lanes `rd2` (`Z = 3600.10`), `rd6` (`Z = 3600.78`), and `rd12` (`Z = 3600.42`).
- **West (`X = 1600`, `c13_19`):** Western collector and residential lanes `rd13` (`X = 1600.32`), `rd16` (`X = 1605.93`, 10 m segment reaching `X = 1600.93`), `rd12` (`X = 1605.99`, reaching `X = 1600.99`), `rd11` (`X = 1604.26`, 5 m segment reaching `X = 1601.76`), and `rd17` (`X = 1604.26`, reaching `X = 1601.76`).
- **East (`X = 2000`, `c15_19`):** Anandpuri Marg east exit (`rd36` 10 m segment centered at `X = 1994.32`, reaching `X = 1999.32`, 0.68 m from border) and southern Adarsh Nagar lane `rd41` (`X = 1994.76`, reaching `X = 1999.76`, 0.24 m from border).
- **South (`Z = 4000`):** Moti Doongri Road south exit (`rd14` 5 m segment at `Z = 3995.87`, reaching `Z = 3998.37`) and southern residential lanes `rd43` (`Z = 3995.95`, reaching `Z = 3998.45`), `rd42`, and `rd44`.

## Placement Breakdown & Per-District Reasoning

### 1. Road Network — 251 placements (`rd0`–`rd44`)
- **Moti Doongri Road arterial (`rd0`, `rd5`, `rd8`, `rd14`, `rd18`, `rd19`, `rd20`):** Built with `roads.seg.2l_7m_10m_{dashed,tire_worn,patched,solid_yellow,zebra_worn}` and `2l_7m_5m_{dashed,solid_yellow}` alternating `fresh_blacktop`, `dusty_dry`, `sun_bleached`, and `jaipur_pink_kerb` variants to reflect daily traffic wear along the north-south spine.
- **Anandpuri Marg & Park Perimeter (`rd22`, `rd24`, `rd25`, `rd35`, `rd36`, `rd37`):** Two-lane `2l_7m` segments carry east-west movement from Moti Doongri Road past Anandpuri Park's southern gate into `c15_19`, with `zebra_worn` pedestrian crossings near the park entrance and junction, while `service_5m` lanes (`rd24`, `rd35`) enclose the park's west and east edges.
- **Neighborhood Lanes (`rd1`–`rd4`, `rd6`–`rd7`, `rd9`–`rd13`, `rd15`–`rd17`, `rd21`, `rd23`, `rd26`–`rd34`, `rd38`–`rd44`):** `roads.seg.service_5m_{10m_plain,10m_patched,10m_dashed,5m}` and `roads.seg.1l_5m_plain` segments trace every Fateh Tibba, Manvi Ji Ka Bagh, and Adarsh Nagar side street with clean T-junction setbacks so no two road AABBs overlap.

### 2. Building Envelopes — 349 placements (`b0`–`b348`, 100.0% coverage)
- **West of Moti Doongri Road (`X < 1680`, 58 buildings):** Quiet cream-stucco and mint-sage residential bungalows (`walls_gates.wall.lime_white.*`, `theme.wall.plaster.mint_civil`, `chuna_fresh/aged`) with occasional buff-sandstone compound walls (`sandstone_ashlar`, `stone_rubble`) framing the lanes toward `c13_19`.
- **Moti Doongri Road Corridor (`1680 ≤ X < 1740`, 67 buildings):** Active neighborhood commercial-residential frontage mixing plastered stucco, polished granite shopfront plinths (`theme.wall.stone.granite_black_polished` at `b80`, `granite_grey_polished`), haveli facade panels (`heritage.haveli.facade.panel.{a,b}` at `b58`, `b94`), painted brick, and precast concrete blocks.
- **Central-North Fateh Tibba (`1740 ≤ X < 1870, Z < 3780`, 59 buildings):** Dense residential fabric blending chuna lime walls, weathered Jaipur pink, mustard-faded plaster, and sandstone ashlar corner plots, with height variation (`h180`, `h220`, `h250`) to prevent uniform block repetition.
- **Central-South Manvi Ji Ka Bagh (`1740 ≤ X < 1870, Z ≥ 3780`, 52 buildings):** Mid-density family homes and narrow courtyard plots using `w1` and `w3` lime-white walls, brick-painted compound walls, and warm chuna/mint plaster tones along the south-central lanes.
- **East Anandpuri Park North (`X ≥ 1870, Z < 3770`, 46 buildings):** Park-facing bungalows and quiet residences bordering the north and east edges of Anandpuri Park, featuring buff sandstone, warm ivory stucco, faded Jaipur pink, and a heritage haveli facade accent (`b272`).
- **East Adarsh Nagar Edge South (`X ≥ 1870, Z ≥ 3770`, 67 buildings):** Residential grid transitioning toward Adarsh Nagar (`c15_19`) with balanced lime-white, painted brick, weathered pink, mint civil, and ochre plaster envelopes.

### 3. Anandpuri Park Landmark & Street Life — 63 placements (`15 tr*`, `10 sl*`, `38 new`)
- **Anandpuri Park Centerpiece (`1917.8, 3721.3`):** Anchored by a buff-sandstone garden chhatri pavilion (`heritage.chhatri.garden.bench.a` at `1917.83, 62.12, 3721.34`), flanked north and south by circular marigold beds (`vegetation.flowerbed.marigold_circle`), four border flowerbeds (rose, hibiscus, canna lily, marigold), five garden benches (`street.bench.castiron.garden.{a,b,c}`, `concrete.twin.b`), four low trimmed neem-olive hedges (`vegetation.hedge.straight_2m_low`), five heritage park lamps (`lights.post.heritage.{park.a,globe.single.a,lantern.hex.a}`), and two Swachh twin waste bins (`street.waste.twinbin.a`).
- **Canopy & Avenue Trees (15 `tr*` + 1 `new`):** Well-spaced neem (`mature`, `young`, `whitewashed`, `tall_avenue`), young peepal, scarlet gulmohar, and golden-shower amaltas trees inside Anandpuri Park (`tr6`, `tr9`, `tr11`, `tr22`, `tr41`, `tr43`, `tr45`) and along Moti Doongri Road and Anandpuri Marg (`tr47`, `tr49`, `tr50`, `tr54`, `tr55`, `tr56`, `tr58`, `tr59`).
- **Street Lighting & Civic Utilities (10 `sl*` + 3 `new`):** Arterial LED cobra-head and sodium streetlamps (`lights.post.cobra.led3k.*`, `sodium.{classic,bazaar,concrete}.a`) along Moti Doongri Road and park perimeter lanes, a JCTSL blue bus shelter (`street.shelter.busstop.a`), a CNG auto-stand sign (`street.shelter.autostand.a`) at the Anandpuri Marg turnoff, and a JVVNL 250 kVA distribution transformer plinth (`power_infra.dt.plinth.250kva.a`).
- **Local Commerce & Parked Vehicles (11 `new`):** Chai tapris (`market.cart.chai.tapri.{a,b}`), a bicycle fruit vendor (`market.cart.bicycle.fruit.a`), an evening golgappa chaat cart (`market.cart.chaat.golgappa.a`) outside Anandpuri Park's south entrance, and grounded kerbside autos, scooters, and hatchbacks (`vehicles.auto.cng.*`, `scooter.activa.*`, `car.hatch.*`).

# c15_19

## District Identity & Architectural Notes — Adarsh Nagar West

Chunk `c15_19` (`X ∈ [2000, 2400]`, `Z ∈ [3600, 4000]`, terrain elevation `59.54–66.36 m`) covers the western residential-commercial fabric of **Adarsh Nagar** in Zone `z30` (Statue Circle, Central Park & Tonk Road South). Unlike the monumental institutional avenues farther west near Statue Circle or Central Park, Adarsh Nagar West is an established, post-1960s Jaipur plotted colony layered with everyday neighbourhood commerce:

- **Three named spines**:
  - **Adarsh Nagar Marg** (`rd12`, `rd28`, `rd29`, `rd41`, 8.5 m carriageways running east–west around `Z ≈ 3732–3749 m`), the primary neighbourhood bazaar-collector lined with ground-floor kirana stores, medical shops, bakeries, Saras-style dairies, coaching/doctor clinics, and e-Mitra kiosks beneath 2–3 storey family flats.
  - **Bhag Singh Rd** (`rd49`, `rd51`–`rd58`, 6.0 m diagonal collector angling southeast through the southern half of the chunk toward `Z = 4000`), flanked by mid-century compound-walled bungalows, 3–4 storey residential apartments, and corner tea stalls.
  - **Sewa Sadan Marg** (`rd59`, 6.0 m southwest–southeast residential artery crossing `Z = 4000` at `X = 2184.2`), characterised by quieter chuna-plaster and weathered lime plots, neem shade canopies, and parked two-wheelers.
- **Material & Colour Discipline (Jaipur Theme Bible)**:
  - ~75% warm mineral base: Chuna lime-cream (`theme.wall.plaster.chuna_fresh`, `chuna_aged`, `lime_white_fresh`, `lime_white_weathered`, `walls_gates.wall.lime_white.*`), faded salmon/Jaipur Pink (`theme.wall.plaster.jaipur_pink_faded`, `walls_gates.wall.pink_fresh.*`, `pink_weathered.*`, `pink_peeling.*`), ochre wash (`theme.wall.plaster.ochre_fresh`, `ochre_faded`), and Dholpur/Jodhpur sandstone (`walls_gates.wall.sandstone_ashlar.h250_w3`), with five restrained heritage haveli facade panels (`heritage.haveli.facade.panel.a/b`) marking older merchant plots.
  - ~15% weathered neutrals: painted kiln brick (`walls_gates.wall.brick_painted.*`), exposed red brick (`walls_gates.wall.brick_red.*`), precast RCC compound walls (`walls_gates.wall.precast_rcc.h250_w3`), and dusty-dry / sun-bleached / tire-worn asphalt.
  - ≤10% accents: mature and young neem, peepal, gulmohar, and amaltas canopies (`vegetation.tree.*`), local shop fascia boards (`signage.shop.*`, `signage.biz.*`), blue municipal street signs, chai/chaat/vegetable handcarts, and parked Activas, Splendors, CNG autos, and a compact hatchback.

## Placement Summary

- **Total placements**: `713`
- **Building coverage**: `370 / 370 (100.0%)` — zero procedural demolitions.
- **Road coverage**: `494 / 494 (100.0%)` across all 65 road polylines (`274` `roads.*` segments).
- **Breakdown by catalog family**:
  - `roads`: `274` (arterial 2-lane 7 m segments on Adarsh Nagar Marg, 5 m service segments on Bhag Singh Rd, Sewa Sadan Marg, and mohalla lanes, plus 1-lane 5 m junction/border stitches)
  - `walls_gates`: `246` (242 building frontage/compound walls + 4 residential double-bar/jaali gates & shop shutters)
  - `theme`: `123` (chuna, lime-white, Jaipur pink, ochre, and civil mint plaster building walls)
  - `heritage`: `5` (haveli sandstone/pink facade panels on prominent older family plots)
  - `vegetation`: `20` (all 5 procedural trees `tr0`–`tr4` plus 15 added avenue/corner neem, peepal, gulmohar, and amaltas trees)
  - `lights`: `16` (10 procedural `sl0`–`sl9` + 6 corridor sodium classic/bazaar/concrete and cobra LED streetlamps)
  - `signage`: `11` (kirana, medical, bakery, dairy, chai, doctor clinic, e-Mitra boards + 3 blue street signs)
  - `vehicles`: `8` (parked Activa scooters, Splendor motorcycles, green/dusty CNG autos, and a silver hatchback)
  - `street`: `5` (stone slab and concrete twin benches, municipal twin waste bins, and a market waste drum)
  - `market`: `3` (chai tapri, golgappa chaat cart, and vegetable bicycle vendor)
  - `power_infra`: `2` (JVVNL/telecom roadside cable pillar and BTS rectifier cabinet)

## Border Stitching (All Edges <= 1.95 m)

- **North (`Z = 3600`, bordering `z24`)**: Stitched `rd19` (`X = 2001.2`), `rd24` (`X = 2141.7`), `rd23` (`X = 2208.2`), `rd22` (`X = 2284.5`), and `rd20` (`X = 2356.6`) cleanly within `0.00–1.95 m` of the northern boundary.
- **West (`X = 2000`, bordering `c14_19`)**: Stitched `rd15`/`rd16`/`rd19` NW colony entry (`Z = 3608.8`), `rd18` Adarsh Nagar Marg west continuation (`Z = 3749.2`, `0.05 m`), `rd0` (`Z = 3919.6`), and `rd63` (`Z = 3971.1`) within `0.05–1.91 m`.
- **East (`X = 2400`, bordering `c16_19`)**: Stitched `rd43`/`rd44` Adarsh Nagar Marg east continuation (`Z = 3730.5–3734.2`, `0.81 m`), `rd46` (`Z = 3866.8`, `0.00 m`), `rd47` (`Z = 3885.0`, `1.19 m`), and `rd48` (`Z = 3961.8`, `0.50 m`).
- **South (`Z = 4000`)**: Stitched `rd64` (`X = 2018.3`), `rd60` (`X = 2157.2`), `rd59` Sewa Sadan Marg (`X = 2184.2` with `roads.seg.1l_5m_plain` stitch), `rd50` (`X = 2285.1`), and `rd49` Bhag Singh Rd (`X = 2305.5`) within `0.00–1.50 m`.

## Per-Corridor & Per-Block Placement Reasoning

### 1. Road Network (`274` segments across `rd0`–`rd64`)
- **Adarsh Nagar Marg (`rd12`, `rd18`, `rd28`, `rd29`, `rd41`, `rd43`, `rd44`)**: Authored with alternating `roads.seg.2l_7m_10m_dashed`, `2l_7m_10m_tire_worn`, and `2l_7m_10m_patched` segments, cycling asphalt variants (`dusty_dry`, `sun_bleached`, `fresh_blacktop`, `jaipur_pink_kerb`) so no 6 consecutive placements share a variant while capturing Jaipur's patched-bitumen bazaar spine.
- **Bhag Singh Rd & Sewa Sadan Marg (`rd49`–`rd59`)**: Authored with 5 m `service_5m_10m_plain`, `service_5m_10m_patched`, and `service_5m_5m` segments aligned to each diagonal bend, with clean spacing at curves so rotated world-axis AABBs never clip.
- **Colony Cross-Lanes & Cul-de-Sacs (`rd0`–`rd11`, `rd13`–`rd27`, `rd30`–`rd40`, `rd42`, `rd45`–`rd48`, `rd60`–`rd64`)**: Paired 5 m service segments with 1-lane 5 m junction fills (`roads.seg.1l_5m_plain`) at tight T-junctions and bends, achieving 494/494 (100%) G4 sample coverage with zero road-to-road AABB overlap.

### 2. Northern Residential Blocks (B01–B04: `b4`–`b36`, `b212`–`b242`, `b289`–`b319`)
- **NW & N Central (`X < 2200, Z < 3720`)**: Predominantly 2–3 storey plotted bungalows behind compound walls. Paired `walls_gates.wall.lime_white.h220_w3/h250_w3`, `pink_weathered`, and `theme.wall.plaster.chuna_fresh/chuna_aged` with occasional `mint_civil` and `ochre_fresh` accents; `b307` on the NE approach along `rd20` was offset slightly east (`X = 2327.88`) to keep the 5 m lane verge clear.
- **NE Corner (`X > 2200, Z < 3720`)**: Denser 3–4 storey residential apartments near the `z24` boundary, mixing `sandstone_ashlar`, `precast_rcc`, and `pink_fresh` walls with a heritage facade panel on `b298`'s larger corner plot.

### 3. Adarsh Nagar Marg Commercial Spine & Mid-Chunk Mohallas (B05–B09: `b37`–`b55`, `b180`–`b211`, `b243`–`b288`, `b320`–`b326`)
- **Bazaar Frontages (`Z ≈ 3725–3765`)**: Ground-floor medical, kirana, bakery, and clinic plots use taller 2.5 m `brick_painted`, `sandstone_ashlar`, `pink_fresh`, and `precast_rcc` frontages with `b207` set cleanly back south of the 7 m Adarsh Nagar Marg kerb (`Z = 3749.10`) and `b186` set west of `rd9` (`X = 2145.35`).
- **Central Market & East Mohalla**: Dense 3–4 storey mixed-use blocks around `X = 2150–2330` alternate chuna plaster, faded Jaipur pink, ochre plaster, and exposed kiln brick to avoid visual monotony and prevent G6a same-ref clustering.

### 4. Southern Bhag Singh Rd & Sewa Sadan Marg Blocks (B10–B15: `b0`–`b3`, `b56`–`b179`, `b327`–`b369`)
- **SW Sewa Sadan West (`X < 2150, Z > 3820`)**: Quiet 2–3 storey residential plots with higher proportion of weathered white, peeling pink, and chuna plaster compound walls, respecting the calmer residential cadence off Sewa Sadan Marg.
- **SC & SE Bhag Singh Diagonal (`X = 2150–2400, Z > 3820`)**: Angled 3–4 storey apartments and corner shops oriented to Bhag Singh Rd's diagonal grain, blending `ochre_fresh`, `jaipur_pink_faded`, `lime_white`, `precast_rcc`, and `sandstone_ashlar` panels down to the `Z = 4000` southern edge.

### 5. Street Life, Shade Canopy & Urban Furniture (`69` placements)
- **Neem & Courtyard Trees (`20`)**: Grounded all five procedural trees (`tr0`–`tr4`) near their survey coordinates—shifting `tr0`, `tr3`, and `tr4` onto clear roadside verge pockets outside carriageway and wall AABBs—and supplemented with 15 neem (`young`, `mature`, `whitewashed`, `tall_avenue`), courtyard peepal, compact gulmohar, and slender amaltas trees along Adarsh Nagar Marg, Bhag Singh Rd, and Sewa Sadan Marg junctions.
- **Lighting & Utilities (`18`)**: Grounded procedural streetlights `sl0`–`sl9` plus 6 corridor lamps alternating classic sodium, concrete sodium, bazaar sodium, and 3000K cobra LED poles, paired with two telecom/JVVNL roadside utility cabinets (`power_infra.ground.cable_pillar.telecom.a`, `bts_rectifier.a`).
- **Signage, Markets, Gates, Vehicles & Benches (`31`)**: Placed kirana, medical, bakery, dairy, chai, doctor, and e-Mitra signboards proud of commercial frontages along Adarsh Nagar Marg and Bhag Singh Rd, three blue municipal street signs at major intersections, chai/chaat/vegetable carts at lively corners, four residential gates/shutters, eight kerb-parked two-wheelers/autos/hatchback, two stone/concrete shade benches, and three municipal waste bins/drums—every prop verified clear of road and building AABBs.

# c16_19 — Adarsh Nagar East, Bhag Singh Rd & Sewa Sadan Marg

**Zone**: `z30` (Statue Circle, Central Park & Tonk Road South)  
**Bounds**: `X ∈ [2400.0, 2800.0]`, `Z ∈ [3600.0, 4000.0]` (`400 m × 400 m`)  
**Terrain**: Gently undulating east-to-west slope from `62.11 m` near the southwest Adarsh Nagar Circle rim up to `73.78 m` along the eastern Raja Park / `z25` fringe.  
**Totals**: **739** hand-authored placements — **223** roads (`100.0%`, `426/426` G4 samples), **393** buildings (`100.0%`, `393/393` G2 coverage, zero demolitions), **47** streetlights, **43** vegetation placements (39 trees/bougainvillea + 4 flowerbeds), **12** signs, **9** street-furniture items, **7** parked vehicles, **4** market carts, and **1** central park chhatri (`heritage` total = 6 including 5 heritage residential/corner accents).

---

## 1. Neighborhood Character & Architectural Palette

`c16_19` bridges the tree-lined bungalow fabric of **Adarsh Nagar East** on the west with the lively commercial-residential fringe of **Raja Park** and **z25 (Southeast Core, Galtaji & Bapu Nagar)** on the east. Following `part1-w22-THEME.md`, the material and lighting composition is tuned to avoid both uniform walled-city monochrome and sterile suburban repetition:

- **Bhag Singh Rd (`rd55` → `rd20` → `rd26` → `rd29` → `rd15`)**: The primary 2-lane commercial-residential spine cutting north-to-southwest across the eastern half of the chunk. Ground floors read as active neighborhood retail—kirana stores, chemists, a family clinic, a Raja Park-fringe bakery, a Saras-style dairy booth, and a mishthan bhandar—housed in weathered Jaipur Pink, faded salmon, ochre, and chuna-cream plaster facades (`theme.wall.plaster.*`, `walls_gates.wall.pink_weathered.*`, `interior_arch.wall.*`) punctuated by warm 2200K sodium streetlamps (`lights.post.sodium.*`) and warm-3000K cobra LED poles (`lights.post.cobra.*`).
- **Sewa Sadan Marg (`rd28`)**: The southeastern 2-lane diagonal arterial entering from `z25` at `(2800.0, 3880.9)` and sweeping southwest to `(2720.2, 4000.0)`. Framed by deeper residential compounds, a hardware/paint dealer, a corner bank ATM, an evening golgappa chaat cart, and commuter two-wheelers.
- **Adarsh Nagar Circle Park Island (`(2456, 3730)`)**: A leafy rotary garden anchored by a Jaipur-pink sandstone pavilion (`heritage.chhatri.garden.a`), four cast-iron and Dholpur-stone benches, four marigold and rose flowerbeds, heritage park lamps (`lights.post.heritage.park.a`, `globe.single.a`), and a varied canopy of neem, young gulmohar, amaltas, peepal, and pruned ashoka trees in dusty-olive and monsoon-deep foliage.
- **Inner Adarsh Nagar East Bungalow Lanes**: Quiet 1-lane residential grids (`rd8`–`rd14`, `rd17`–`rd27`, `rd30`–`rd54`) dressed in Civil Lines cream, warm lime-white, pale ochre, and weathered terracotta plaster with occasional sandstone arches, bougainvillea-draped compound walls, whitewashed-trunk avenue neems, and slender ashokas.

---

## 2. Border Stitching (`z24`, `c15_19`, `z25`, South)

All **17** road crossings are stitched within `2.0 m` (max edge gap `1.79 m`, 10 crossings at `≤ 0.40 m`) using clean 5 m terminal segments aligned to the outgoing polyline bearings and exact `Heightfield` elevation:

- **North border to `z24` (`Z = 3600`)**: `rd44` at `(2449.8, 3600.0)` (`0.00 m` edge gap), `rd54` at `(2614.4, 3600.0)` (`0.00 m`), and **Bhag Singh Rd** `rd55` at `(2757.7, 3600.0)` (`0.00 m`).
- **West border to `c15_19` (`X = 2400`)**: Split Circle approaches `rd1` `(2400.0, 3730.5)` (`0.44 m`) and `rd2` `(2400.0, 3734.2)` (`0.50 m`) using compact `1l_5m_plain` legs separated by `7.0 m` in Z to prevent rotary-mouth overlap; residential lanes `rd9` `(2400.0, 3866.8)` (`1.30 m`), `rd10` `(2400.0, 3885.0)` (`0.49 m`), and `rd11` `(2400.0, 3961.8)` (`0.36 m`).
- **East border to `z25` (`X = 2800`)**: Residential lanes `rd17` `(2800.0, 3646.4)` (`0.00 m`), `rd18` `(2800.0, 3718.7)` (`0.01 m`), `rd19` `(2800.0, 3746.9)` (`0.39 m`), `rd27` `(2800.0, 3858.3)` (`0.17 m`), and **Sewa Sadan Marg** `rd28` `(2800.0, 3880.9)` (`1.79 m`).
- **South border (`Z = 4000`)**: Western collector `rd16` `(2465.3, 4000.0)` (`0.00 m`), **Bhag Singh Rd** `rd15` `(2603.7, 4000.0)` (`0.00 m`), `rd31` `(2651.3, 4000.0)` (`0.57 m`), and **Sewa Sadan Marg** `rd28` `(2720.2, 4000.0)` (`0.00 m`).

---

## 3. Corridor & Placement Reasoning

### 3.1 Road Network (`223` segments across `rd0`–`rd55`)
- **Bhag Singh Rd (`rd55`, `rd20`, `rd26`, `rd29`, `rd15`)**: Authored with alternating `roads.seg.2l_7m_10m_dashed`, `2l_7m_10m_tire_worn`, `2l_7m_10m_patched`, and `2l_7m_10m_zebra_worn` segments (plus `2l_7m_5m_dashed` border stitches), cycling `dusty_dry`, `monsoon_wet`, `jaipur_pink_kerb`, and `sun_bleached` finishes so long commercial runs read as realistically maintained Jaipur tarmac without uniform texture tiling.
- **Sewa Sadan Marg (`rd28`)**: 2-lane arterial segments stepped along its `~322°–334°` southwest curve from the `z25` border to `Z = 4000`, with zebra-crossing wear near the mid-block ATM and hardware frontage.
- **Adarsh Nagar Circle & Western Collector (`rd0`–`rd16`, `rd36`–`rd44`)**: 5 m rotary segments (`1l_5m_plain`, `service_5m_5m`) follow the circular apron without overlapping ends; southbound collector (`rd8`, `rd12`, `rd14`, `rd16`) transitions to patched service tarmac passing institutional compound `b0` and SW residential rows.
- **Central & Eastern Residential Grid (`rd17`–`rd27`, `rd30`–`rd35`, `rd45`–`rd54`)**: Mix of `service_5m_10m_plain`, `service_5m_10m_patched`, `1l_10m_plain`, and `1l_5m_plain` bend fills (including the `rd33` mid-block turn at `(2554.0, 3866.8)` ensuring 100% G4 coverage).

### 3.2 Building Fabric (`393` placements: `b0`–`b392`, 100% coverage)
Every procedural building footprint in `c16_19_analysis.json` is replaced with a deliberate catalog match—zero demolitions:
- **Southwest & Western Collector (`b0`–`b99`)**: Institutional and mid-rise residential compounds south of Adarsh Nagar Circle (`b0`–`b49`) and along the western bungalow blocks (`b50`–`b99`). Tight kerbside plots `b25` (`interior_arch.wall.plaster_2m.a`) and `b92` (`walls_gates.wall.pink_weathered.h250_w3`) are set back `0.35–0.50 m` west of the collector tarmac so shop/annex fronts clear the road AABB cleanly.
- **Central Adarsh Nagar East Grid (`b100`–`b199`)**: Dense residential plots between the Circle connector and Bhag Singh Rd. Close-pair plot `b139` (`2.57 m` from `b138`) uses compact 1 m `walls_gates.wall.pink_weathered.h180_w1` so both neighbor facades stand cleanly without AABB collision.
- **Bhag Singh Rd Commercial Spine & South-Central Blocks (`b200`–`b299`)**: Active shop-house facades, clinics, and mixed-use upper-storey residences combining `theme.wall.plaster.*` (pink, ochre, cream, weathered lime), `walls_gates.wall.pink_fresh.*` / `pink_weathered.*`, and `interior_arch.wall.window_opening_3m.a` / `doorway_3m.a`.
- **Eastern Raja Park Fringe & Sewa Sadan Marg (`b300`–`b392`)**: Residential bungalows, corner haveli-accented plots, and Sewa Sadan Marg frontage bordering `z25`. Tight-pair plot `b370` (`3.28 m` from `b373`) uses slender `walls_gates.wall.lime_white.h220_w1` to preserve crisp alleyway clearance.

### 3.3 Park Island, Foliage, Lighting & Street Life (`123` placements)
- **Adarsh Nagar Circle Park**: Central `heritage.chhatri.garden.a` (`jaipur_pink`) surrounded by 4 benches (`castiron.garden.a`, `stone.slab.a`), 4 flowerbeds (`marigold_2m`, `rose_2m`), 3 heritage park lamps (`sl0`, `sl1`, `sl2`, plus `sl41` on the SE rim), a Swachh twinbin, and 19 spaced park trees (`tr0`–`tr24` subset) selected so canopies never collide while creating a layered shade ring.
- **Avenue Trees (`tr26`–`tr46`)**: Whitewashed-trunk neems, slender amaltas, and columnar ashokas along the Circle approaches and collectors, with compact bougainvillea (`jaipur_magenta`, `crimson_red`, `peach_coral`) at tight compound walls (`tr32`, `tr35`, `tr36`).
- **Streetlights (`47` posts across `sl0`–`sl52`)**: Warm 2200K sodium (`sodium.classic.a`, `sodium.bazaar.a`, `sodium.concrete.a`) along residential lanes and market bays, paired with warm-3000K cobra poles (`cobra.led3k.a`, `cobra.weathered.a`) along Bhag Singh Rd, Sewa Sadan Marg, and border approaches.
- **Everyday Street Life (`28` `new` props)**:
  - *Wayfinding & Shop Signage (12)*: Municipal street-name signs for Bhag Singh Rd, Sewa Sadan Marg, and Adarsh Nagar Circle; shop/clinic boards (`kirana.a`, `medical.a`, `bakery.a`, `dairy.a`, `hardware.a`, `led.sweets.a`, `doctor.a`, `emitra.a`, `atm.blue.a`) set proud of facades and clear of road kerbs.
  - *Market Carts & Transit (9)*: Morning-walk chai tapri at Adarsh Nagar Circle east verge, fruit and sabzi thelas on Bhag Singh Rd, golgappa chaat cart off Sewa Sadan Marg, JCTSL blue bus pole + whitewashed concrete commuter bench on upper Bhag Singh Rd, shared auto stand at the SE Circle exit, and 2 Swachh twinbins.
  - *Parked Vehicles (7)*: Green and dusty CNG autos, commuter Activa scooters, a Splendor motorcycle, a compact hatchback, and a compact sedan tucked into clear kerbside bays with zero road overlap.

---

## 4. QA Validation Summary (`qa_zones.py --zone z30`)

- **G0 (Schema & `why`)**: PASS — `0` errors, `0` warnings.
- **G1 (Catalog-Only)**: PASS — `0` errors, `0` warnings (all 739 refs and variants verified against `index.json` and catalog recipes).
- **G2 (Building Coverage)**: PASS — `100.0%` (`393/393`), `0` errors, `0` warnings.
- **G3 (Physical — AABB, Ground Snap, Scale, Bounds)**: PASS — `0` errors, `0` warnings (`y` snapped to exact `Heightfield.heightAt(x, z)`).
- **G4 (Road Coverage)**: PASS — `100.0%` (`426/426` 10 m samples within `8.0 m`), `0` errors, `0` warnings.
- **G6 (Handmade Heuristics)**: PASS — `0` warnings across G6a, G6b, and G6c.

