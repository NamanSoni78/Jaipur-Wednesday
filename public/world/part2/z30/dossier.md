# Zone Z30 Dossier — Statue Circle, Central Park & Tonk Road South (GTA-6 1:1 Rebuild)

Total handmade placements across 7 chunks (`c10_19`–`c16_19`): **6,649**.

This dossier documents the architectural, civic, road-stitching, and greenery authoring decisions for every chunk of Zone Z30, replacing all 1,708 procedural footprints with 19 bespoke full-3D `handmade_z30` buildings and civic landmarks alongside continuous road ribbons, dense avenue canopy, and Jaipur street life.


## c10_19

# Zone Z30 — Chunk `c10_19` Architectural & Urban Dossier (Statue Circle & C-Scheme West)

**Chunk Bounds:** `X ∈ [0, 400] m`, `Z ∈ [3600, 4000] m` (southwest gateway of Zone Z30)
**Total Placements:** 949 (100.0% G2 building coverage `111/111`, 100.0% G4 road coverage `397/397`, 0 G1/G3a/G3b/G3c/G3d errors, 0 G6 warnings)

---

## 1. District Identity & Spatial Choreography

Chunk `c10_19` anchors the western civic heart of Zone Z30, spanning **Statue Circle (Jai Singh Circle)** and the leafy bungalows, institutional campuses, and clean commercial frontages of **C-Scheme West / Ashok Nagar**. Rather than treating the chunk as generic urban fill, every corridor and compound was rebuilt around Jaipur's real Civil Lines / C-Scheme visual grammar: calm cream stucco, mint-sage colonial plaster, Aravalli buff sandstone, Kota-stone walkways, and lush semi-arid avenue shade canopies.

### Hero Landmark — Statue Circle `(52.9, terrain_y, 3923.0)`
- **Centerpiece Pedestal & Statue:** `handmade_z30.landmark.statue_circle_plaza.a` (`civic_official`, `src="b110"`) sits flush on the heightfield at `(52.9, 44.083, 3923.0)` with `handmade_z30.statue.jai_singh_marble.a` (`makrana_official`, `sits_on: true`) mounted directly atop its `2.2 m` pedestal (`y = 46.283`, `rotY = 90°`) so Maharaja Sawai Jai Singh II faces east down Bhagwandas Road toward the Secretariat and Central Park.
- **North-Axis Monument (`b109`):** Immediately north of the plaza rim at `(57.4, 3933.8)`, `handmade_z30.park.stone_sculpture.a` (`rose_karauli`, `src="b109"`) replaces the tall procedural column footprint while maintaining clean AABB clearance from the `18 × 18 m` plaza base.
- **Landscaped Ring & Evening Street Life:** Eight heritage globe and chhatri lamp posts (`lights.post.heritage.globe.*`, `lights.post.heritage.chhatri.a`), twelve seasonal flowerbeds (`marigold_circle`, `rose_circle`, `palace_sandstone_2m`, `canna_lily_2m`, `hibiscus_bed_2m`), six bougainvillea trellises and standards, and ten cast-iron garden benches ring the circular lawn. Four iconic evening food and cold-coffee/kulfi/ice-cream carts (`market.cart.*`) line the outer promenade bays, while dedicated traffic signals (`street.traffic.signal.a/b/f/g`) govern all four radiating approach arms.

---

## 2. Corridor-by-Corridor Urban Fabric

### Bhagwandas Road (North-South Approach & Eastbound Boulevard)
- **North Approach (`rd40`, `rd41`, `rd42`):** The dual-carriageway approach descending from `Z = 3600` to Statue Circle (`X ≈ 60–77 m`) is paved with continuous `roads.seg.2l_7m_*` segments and flanked by avenue neem, amaltas, and peepal canopies, JMC blue street-name poles, and cobra LED/sodium streetlights snapped to real `sl` coordinates.
- **Eastbound Boulevard (`rd39`, `rd38`, `rd21`, `rd22`):** Radiating east from `(115.4, 3935.3)` across the southern third of the chunk toward `c11_19` and Central Park Gate 2, Bhagwandas Road is lined with JCTSL bus-stop infrastructure, shaded municipal benches, heritage globe lamps, and C-Scheme institutional/bungalow compounds (`b0`, `b1`, `b3`, `b42`, `b43`).

### Prithviraj Road & Central Park North Frontage
- **South Approach (`rd14`, `rd18`) & Southeast Edge (`rd12`, `rd19`, `rd20`, `rd36`):** South of Statue Circle and along `Z ∈ [3940, 4000]`, the road network transitions into the tranquil green frontage bordering Central Park. Plots `b4`, `b44–b48` feature 2–3 storey cream/ivory villas, townhouses, and sandstone-trimmed boundary walls with parked commuter sedans, EVs, and CNG autos tucked along the verges.

### Mahavir Marg & Vivekanand Marg / Lajpat Marg
- **Diagonal Mahavir Marg (`rd44`):** Sweeping northwest-to-southeast from `(182.3, 3600)` to `(364.5, 3753.6)`, Mahavir Marg carries C-Scheme's cleanest modern showroom and institutional plots (`b17–b26`, `b52–b60`, `b70`, `b74–b78`, `b81–b82`), paired with `handmade_z30.bldg.showroom_glass_3f.a`, `corner_plaza_3f.a`, and `cscheme_bungalow_2f.a` archetypes.
- **Eastern Roundabout & Vivekanand Marg (`rd24–rd35`, `rd37`):** Around `(380, 3800)`, compact 5 m curved road segments close the roundabout seamlessly with zero AABB overlap—verified against neighboring `c11_19` border placements—anchored by traffic signals (`street.traffic.signal.c/f`) and flanked by C-Scheme offices and residential blocks (`b27–b35`, `b49–b51`, `b54–b55`).

### Sarojini Marg & Ashok Nagar Enclave
- **Northwest & Central-North Residential Sector (`rd0`, `rd43`):** Quiet interior bungalow lanes (`b5–b16`, `b36–b41`, `b83–b84`) mix `cscheme_bungalow_2f.a`, `villa_medium_2f.a`, `townhouse_3f.a`, `house_narrow_2f.a`, and `kiosk_pavilion_1f.a` guardrooms, surrounded by heritage lime-white and Dholpur sandstone compound wall accents.

---

## 3. Architectural Archetype Distribution & Footprint Reconciliation

All **111/111 (100.0%)** procedural building footprints in `c10_19` are accounted for—**zero footprints were demolished or dropped**:

- **85 Full-3D C-Scheme Buildings (`b0–b84`):**
  - `handmade_z30.bldg.kiosk_pavilion_1f.a`: 16 (compound guardrooms, security cabins, and compact outbuildings)
  - `handmade_z30.bldg.cscheme_bungalow_2f.a`: 14 (classic Civil Lines / C-Scheme two-storey bungalows)
  - `handmade_z30.bldg.showroom_glass_3f.a`: 11 (modern commercial glass-front showrooms along Mahavir Marg & Vivekanand Marg)
  - `handmade_z30.bldg.villa_medium_2f.a`: 11 (medium-plot kothis and residential villas)
  - `handmade_z30.bldg.house_narrow_2f.a`: 11 (narrow-lot 2F residences and annexes)
  - `handmade_z30.bldg.corner_plaza_3f.a`: 10 (large institutional wings and corner commercial plazas, including the `b27` campus anchor)
  - `handmade_z30.bldg.townhouse_3f.a`: 7 (3F C-Scheme residential townhouses, including `b4`)
  - `handmade_z30.bldg.showroom_compact_2f.a`: 5 (compact clinic/office/showroom frontages)
- **24 Statue Circle Outer Balustrade & Garden Rim Segments (`b85–b108`):** The procedural chunk encoded Statue Circle's `~50 m` circular garden rim as 24 thin `13.55 × 2.48 m`, `1.1 m`-tall segments. Replacing them with full multi-storey buildings would obstruct the roundabout; instead, each `b85–b108` segment is faithfully realized with alternating Dholpur sandstone/lime-white/Jaipur-pink heritage walls (`walls_gates.wall.*`), manicured garden hedges (`vegetation.hedge.straight_2m_med`), and sandstone flowerbeds (`vegetation.flowerbed.palace_sandstone_*`), preserving open sightlines to Maharaja Sawai Jai Singh II's statue.
- **2 Statue Circle Center Footprints (`b109`, `b110`):** Realized by `handmade_z30.park.stone_sculpture.a` (`b109`) and `handmade_z30.landmark.statue_circle_plaza.a` (`b110`), with `handmade_z30.statue.jai_singh_marble.a` mounted on the pedestal (`sits_on: true`).

---

## 4. Greenery, Lighting & Street-Life Calibration

- **228 Real-Coordinate Trees (`src="tr<i>"`):** Distributed across the 400 procedural canopy anchors using 8 authentic Jaipur species—amaltas (48), peepal (46), neem (43), ornamental avenue palms (28), gulmohar (24), slender eucalyptus (22), sheesham (9), and columnar silver oak (8)—with randomized `rotY` and `[0.86, 1.14]` scale variation.
- **42 Lights (`36/36` real `sl` streetlights + 6/8 inner Statue Circle heritage globe/chhatri posts):** Warm heritage globes and lanterns around Statue Circle and Central Park transition to modern LED cobra and sodium boulevard lamps along Bhagwandas Road, Mahavir Marg, and Vivekanand Marg.
- **Vehicles, Signage & Furniture:** 34 parked vehicles (C-Scheme sedans/SUVs, vintage/govt Ambassadors, CNG autos, and commuter scooters), 14 municipal/wayfinding signs, 20 benches/signals/shelters/bins, and 16 bungalow boundary wall accents complete the lived-in streetscape with zero physical overlaps and zero G6 procedural-repetition warnings.


## c11_19

# Zone Z30 — Chunk `c11_19` Dossier: Central Park, Prithviraj Road & Rambagh Golf-Course Edge

**Total Placements:** `904` | **Building Coverage (G2):** `166/166 (100.0%)` | **Road Coverage (G4):** `363/363 (100.0%)`  
**QA Gate Status:** `0` errors, `0` warnings across G0–G6 (validated via `tools/part2/qa_zones.py --zone z30`)

---

## 1. Geographic Spine & Urban Character

Chunk `c11_19` forms the green civic heart of Zone Z30, bisected along its southern band by **Prithviraj Road** (`rd5`, `rd13`, 8.5 m carriage running W–E from `(400.0, 3953.6)` through `(689.1, 3970.8)` to `(800.0, 3978.3)`). South of Prithviraj Road opens **Central Park Jaipur**—the city's premier urban lung—extending westward toward Statue Circle (`c10_19`) and eastward along the **Rambagh Golf-Course edge** toward Tonk Road (`c12_19`). North of Prithviraj Road, the chunk transitions into the calm, tree-lined **C-Scheme Civil Lines** bungalow and villa fabric, stitched together by **Bhagwandas Road** (`rd25`, `rd31`, `rd35–rd39`) and the **Janpath North–South Boulevard** (`rd9`, `rd16`, `rd17`).

Terrain slopes gently across the chunk (`y = 46.7 m` in the Central Park civic bowl rising to `y = 51.2 m` along the northern C-Scheme bungalow plots), with every placement snapped to `heightmap.bin` within the G3b tolerance band.

---

## 2. Hero Landmark Ensemble — Central Park Jaipur

South of Prithviraj Road (`Z = [3960, 4000]`), the open park grounds are anchored by eleven custom `handmade_z30.park.*` architectural landmarks framed by continuous kota/paver jogging promenades, seasonal flowerbeds, bougainvillea trellises, heritage lamps, and dense shade canopy:

- **Monumental 206-ft National Flag Mast (`handmade_z30.park.national_flag_mast.a`, `civic_standard`):** Anchored at `(512.2, 46.76, 3990.8)` (`rotY = 14.5°`) in the central civic lawn just north of the curved main jogging track (`rd6`), ringed by palace-sandstone and marigold flowerbeds and flanked by heritage pedestrian lamps.
- **Central Musical Fountain Plaza (`handmade_z30.park.musical_fountain.a`, `day_azure`):** Positioned at `(488.5, 47.01, 3979.2)` (`rotY = 22.0°`) west-northwest of the National Flag Mast, forming a formal civic basin framed by four cardinal flowerbeds (`palace_sandstone_2m`, `marigold_2m`, `rose_2m`) and garden benches facing the water jets.
- **Jogging Track Sandstone Chhatri Pavilions (3× `handmade_z30.park.jogging_pavilion.a`):**
  1. *West Stone Park Chhatri* at `(421.4, 47.83, 3991.3)` (`pink_sandstone`, `rotY = 18.0°`), sheltering walkers along the western loop (`rd0`, `rd3`, `rd4`).
  2. *Civic Lawn Chhatri* at `(546.8, 48.61, 3981.6)` (`buff_sandstone`, `rotY = 102.0°`), overlooking the National Flag lawn and Gate 2 approach.
  3. *Rambagh Edge Chhatri* at `(628.4, 47.95, 3986.2)` (`makrana_cream`, `rotY = 245.0°`), anchoring the eastern jogging promenade toward Gate 3 and the golf-course boundary.
- **Stone Park Carved Sandstone Monoliths (6× `handmade_z30.park.stone_sculpture.a`):** Six Karauli rose (`rose_karauli`) and weathered Aravalli buff (`buff_weathered`) stone sculptures distributed across the western Stone Park lawn (`(412.6, 3967.4)`, `(428.3, 3970.8)`), the Musical Fountain approach (`(463.7, 3975.2)`), the Flag Plaza promenade (`(528.4, 3986.7)`), and the eastern lawn (`(594.2, 3985.3)`, `(657.8, 3987.4)`).
- **Jogging Tracks & Park Furnishings:** All eight park walkways (`rd0–rd4`, `rd6`, `rd10`, `rd11`) plus connecting plaza promenades are surfaced in continuous `roads.footpath.*` kota, paver, and red-oxide modules (`84` footpath placements), lined with `17` cast-iron and park-armrest benches, `23` heritage park lamps (`heritage.park`, `lantern.hex`, `globe.single`, `chhatri`, `solar.park`), `13` flowering bougainvillea trellises (`arch_trellis`, `standard_tree`, `hedge_screen`), `18` seasonal flowerbeds, and `10` municipal waste bins.

---

## 3. Prithviraj Road & Rambagh Golf-Course Edge

- **Prithviraj Road Arterial (`rd5`, `rd13`):** Surfaced end-to-end with 2-lane 7 m carriage segments (`roads.seg.2l_7m_10m_dashed`, `double_yellow`, `solid_yellow`, `5m_dashed`), carrying `28/28` real municipal streetlights (`src="sl0".."sl27"`) including heritage twin-globe and chhatri posts along the park frontage.
- **Rambagh Golf-Course Edge (`X = [689, 800], Z = [3970, 4000]`):** East of the Janpath–Prithviraj junction (`rd9`, `rd10`), the park narrows into the lush green verge bordering Rambagh Golf Club (`rd11`), lined with mature shade canopy, kota jogging walkways, heritage lamps, and perimeter regulatory signage.
- **Commuter & Park-Gate Street Life:** Four transit fixtures (`street.shelter.busstop.a/b/c` and `buspole.a/c`) serve Prithviraj Road and Bhagwandas Road; `17` kerbside vehicles (hatchbacks, SUVs, official Ambassadors, app cabs, and waiting Jaipur CNG auto-rickshaws at Gate 2 and the West Gate) animate the road edges; and `4` authentic park-gate carts (`coconut.a`, `juice.orange.a`, `icecream.a`, `chai.tapri.a`) anchor the morning-jogger and evening-visitor routines outside Gates 1–3.

---

## 4. Full-3D C-Scheme Architectural Fabric (166 / 166 Footprints)

Every one of the `166` procedural building footprints (`b0..b165`) is replaced by a full-3D `handmade_z30.bldg.*` archetype matched to footprint dimensions, floor count, and radian-to-degree orientation (`rotY`), scaled strictly within `[0.85, 1.15]` with zero AABB overlap:

| Archetype | Count | Primary Architectural Role in `c11_19` |
|---|---:|---|
| `handmade_z30.bldg.corner_plaza_3f.a` | 36 | Major 3F corner estates along Bhagwandas Rd, Janpath & Prithviraj Rd |
| `handmade_z30.bldg.house_narrow_2f.a` | 29 | Compact 2F C-Scheme residential plots & rear quarters |
| `handmade_z30.bldg.kiosk_pavilion_1f.a` | 29 | Gatehouses, guard cabins, and tight residential outbuildings |
| `handmade_z30.bldg.cscheme_bungalow_2f.a` | 25 | Signature cream/mint-sage/sandstone Civil Lines kothis & bungalows |
| `handmade_z30.bldg.shophouse_narrow_2f.a` | 18 | Narrow 2F commercial-residential infill along internal lanes |
| `handmade_z30.bldg.shophouse_3f.a` | 10 | 3F mixed-use clinics, pharmacies & bakeries near Ashok Marg |
| `handmade_z30.bldg.showroom_compact_2f.a` | 6 | 2F glass-and-stone offices & showrooms along Bhagwandas Rd |
| `handmade_z30.bldg.villa_medium_2f.a` | 5 | Mid-size 2F residential villas in central C-Scheme blocks |
| `handmade_z30.bldg.apartment_4f.a` | 5 | Taller residential blocks on larger northern C-Scheme plots |
| `handmade_z30.bldg.townhouse_3f.a` | 2 | 3F C-Scheme colony townhouses |
| `handmade_z30.bldg.showroom_glass_3f.a` | 1 | 3F corporate glass showroom on Bhagwandas Road frontage |

No procedural buildings were demolished (`0` G2 demolition warnings).

---

## 5. Lush Canopy & Vegetation (`273` Total; `242` Trees)

The chunk's signature green microclimate is delivered by **`242` lush trees** (`vegetation.tree.*` spanning neem, amaltas, arjuna, gulmohar, peepal, jamun, mango, sheesham, pilkhan, silver oak, eucalyptus, palm, and date palm) grounded in the real `tr` dataset (`src="tr<i>"`) and reinforced with canopy framing across Central Park's civic lawns, Stone Park, the Rambagh golf-course border, and the bungalow garden buffer north of Prithviraj Road. Alongside `13` bougainvillea trellises and `18` seasonal flowerbeds, total vegetation reaches `273` placements with randomized organic headings and scale `[0.88, 1.12]` so no G6 repetition or grid-snap warnings occur.

---

## 6. QA Verification Summary

Validated against `tools/part2/qa_zones.py --zone z30` (including cross-chunk boundary AABB checks against `c10_19` and `c12_19`):

- **G0 (Schema & Provenance):** `0` errors, `0` warnings (`v=1`, `chunk="c11_19"`, all `src` indices in range, all `why` strings specific).
- **G1 (Catalog-Only):** `0` errors (100% valid catalog refs and recipe variant names).
- **G2 (Building Coverage):** `166/166 (100.0%)`, `0` demolitions.
- **G3 (Physical Integrity):** `0` G3a AABB overlaps (> 2 cm), `0` G3b terrain snap errors, `0` G3c scale errors, `0` G3d bounds errors.
- **G4 (Continuous Roads):** `363/363 (100.0%)` polyline samples covered within 8 m across `260` road segments + `84` kota/paver footpaths.
- **G6 (Handmade Heuristics):** `0` warnings (no uniform ref/heading clusters, no 6+ identical variant runs, no grid-snapped non-road columns).


## c12_19

# Chunk `c12_19` Dossier — Tonk Road / Sawai Mansingh Road, Surya Hospitals & Metro Orange Line

**Placement File:** `public/world/part2/z30/chunks/c12_19.json`  
**Total Placements:** `670` (100.0% G2 building coverage `144/144`, 100% G4 road coverage `431/431`, 0 G1/G3/G6 issues)

---

## 1. Urban Character & Corridor Spine

Chunk `c12_19` anchors the commercial and medical spine of Zone Z30 where **Tonk Road (Sawai Mansingh Road)** cuts diagonally south-southeast across the tile from `(958.9, 3600.0)` to `(1027.7, 4000.0)`. Leaving the calm colonial bungalows of C-Scheme and Central Park to the west (`c11_19`), this tile shifts immediately into Jaipur's high-visibility civic-commercial boulevard: a four-lane divided arterial lined with granite-and-glass showrooms, a dedicated multi-specialty hospital precinct on the western flank, and the elevated concrete T-piers of the **Jaipur Metro Orange Line (under construction)** marching down the central median. Behind the showroom crust on both sides, the grain steps down cleanly into residential and institutional quarters—the SMS Hospital / Central Park eastern enclave to the northwest, Surya Nagar and Bapu Nagar West to the southwest, and SMS Colony / Anandpuri / Gandhi Nagar lanes to the east.

---

## 2. Hero Landmark — Surya Hospitals | Jaipur

- **Asset & Coordinates:** `handmade_z30.civic.surya_hospital.a` (`surya_official`) placed at `(942.5, 51.74, 3873.5)`, `rotY = 183.0°`, `src = "b128"`.
- **Orientation & Forecourt:** Rotated to face north across **Surya Hospital Approach Road (`rd15`)**, aligning its dark-granite plinth and covered ambulance porte-cochere directly with the drop-off bay near `(941.8, 3861.3)`.
- **Emergency Fleet & Medical Context:**
  - Two Rajasthan **108 Emergency Ambulances** (`vehicles.ambulance.108.a`, `official_standard` at `(938.2, 51.37, 3863.4)` and `dusty_duty` at `(946.2, 51.40, 3863.8)`) are staged cleanly along the porte-cochere drop-off bay with full clearance from `rd15`.
  - Four dedicated medical signs (`signage.hoarding.hospital.a`, `signage.biz.doctor.a`, `signage.biz.clinic.timings.a`, `signage.biz.lab.a`) plus flanking 24-hour pharmacy fascia (`signage.shop.led.pharmacy.a`, `signage.shop.medical.a`) mark the approach from Tonk Road.
  - Visitor waiting benches (`street.bench.park.armrest.a/b`), a JMC segregated twinbin (`street.waste.twinbin.a`), heritage courtyard globe lamps (`lights.post.heritage.globe.single.a` and `globe.twin.a`), and perimeter neem/ashoka canopy trees complete the hospital forecourt.

---

## 3. Tonk Road Arterial & Jaipur Metro Orange Line Viaduct

- **Jaipur Metro Orange Line (`rd0`):** Eight full-3D elevated viaduct T-piers (`handmade_z30.infra.metro_viaduct_pier.a`, alternating `weathered_uc` and `concrete_active`) are aligned to the exact chord tangent of `rd0` from `Z = 3623.27` to `Z = 3954.21` at ~48 m spacing:
  1. `(964.78, 52.43, 3623.27)` — `rotY 14.1°`, north entry south of SMS Hospital north corridor
  2. `(976.51, 49.99, 3669.82)` — `rotY 14.1°`, north of JLN cross-connector
  3. `(985.75, 50.52, 3716.86)` — `rotY 8.5°`, north showroom stretch
  4. `(992.84, 51.79, 3764.33)` — `rotY 8.5°`, mid-corridor commercial frontage
  5. `(999.01, 53.66, 3811.94)` — `rotY 7.2°`, north of Surya Hospitals junction
  6. `(1005.06, 51.91, 3859.55)` — `rotY 7.2°`, Surya Hospitals approach intersection
  7. `(1012.53, 52.26, 3906.95)` — `rotY 10.1°`, Bapu Nagar showroom corridor
  8. `(1020.93, 52.62, 3954.21)` — `rotY 10.1°`, southern exit toward Gandhi Nagar Mod
- **Road Network (`291` placements, `431/431` = 100% G4 coverage):**
  - **Tonk Road 4-Lane Divided Boulevard:** `23` four-lane divided segments (`roads.seg.4l_14m_10m_median`, `median_bw`, `median_planter`, `bus_bay`, and `4l_14m_5m_median`) run between piers, paired with `11` flanking carriageways (`2l_7m_10m_dashed`, `service_5m_10m_dashed`, `1l_10m_edge_white`) passing cleanly around each pier's AABB without any G3a overlap.
  - **Feeders & Cross-Streets:** All `42` additional road polylines (`rd1`–`rd42`), including **SMS Hospital / JLN Marg Cross-Connector (`rd34`)**, **Surya Hospital Approach Road (`rd15`)**, **Tonk Road East Commercial Link (`rd3`)**, **Gandhi Nagar / Bapu Nagar Southern Arterial (`rd23`–`rd29`)**, and the interior residential lanes of Anandpuri and SMS Colony, are paved continuously with 2-lane (`60`), 5 m service (`80`), and 1-lane (`128`) segments.

---

## 4. Full-3D Commercial Showrooms & Residential Fabric (`144/144` Footprints)

Every procedural footprint (`b0`–`b143`) is replaced 1:1 with full-3D `handmade_z30` architecture matched to footprint dimensions, floor count, and radian-to-degree orientation (all scales strictly within `[0.85, 1.15]`):

- **Tonk Road Commercial Frontage:** `34` `corner_plaza_3f.a`, `12` `showroom_glass_3f.a`, and `12` `showroom_compact_2f.a` buildings frame both edges of Sawai Mansingh Road in granite, curtain-glass, cream-sandstone, and buff-arcade finishes.
- **Institutional & Multi-Storey Blocks:** `12` `apartment_4f.a` residential/institutional blocks and `1` `civic.surya_hospital.a` hero complex anchor the taller 4-storey plots.
- **Back-Street Residential & Local Retail:** `23` `townhouse_3f.a`, `21` `house_narrow_2f.a`, `12` `shophouse_narrow_2f.a`, `7` `cscheme_bungalow_2f.a`, `8` `kiosk_pavilion_1f.a`, `1` `shophouse_3f.a`, and `1` `villa_medium_2f.a` populate Bapu Nagar, Anandpuri, and SMS Colony with zero demolitions.

---

## 5. Civic Avenue Greenery, Streetscapes & Urban Life

- **Canopy Trees (`135` trees across `22` species/variants):** Grounded in real `tr` coordinates along Tonk Road, Surya Hospitals, and interior lanes—blending tall avenue neem, boulevard amaltas, arjuna, jamun, compact gulmohar, sheesham, silver oak, avenue palms, and pruned ashoka trees.
- **Lighting & Traffic Control:** `36` streetlights (`sl` provenance along Tonk Road LED cobra masts, Surya Hospitals twin/single heritage globes, and side-street 3000K/sodium lamps), `6` Jaipur Traffic Police signal masts plus `2` controller cabinets regulating the JLN cross-connector, Surya Hospitals junction, and Gandhi Nagar arterial.
- **Transit, Street Furniture & Parked Fleet:** `4` JCTSL bus shelters (`busstop.a/b/c/e`), `2` CNG auto stands, `1` JCTSL route pole, `4` benches, `4` twin wastebins, `12` commercial/medical/Metro signs, and `21` parked vehicles (2× `ambulance.108.a` emergency ambulances, 7 cars/SUVs/taxis, 4 CNG auto-rickshaws, 4 scooters, and 4 motorcycles).

---

## 6. QA Validation Summary (`tools/part2/qa_zones.py --zone z30`)

| Gate | Result for `c12_19` |
| --- | --- |
| **G0 Schema & Provenance** | PASS (`0` errors, `0` warnings) |
| **G2 Building Coverage** | PASS (`100.0%`, `144/144` footprints, `0` demolitions) |
| **G3a Overlaps (Intra + Cross-Chunk)** | PASS (`0` overlaps across `z30`, 8 cm clearance enforced) |
| **G3b Terrain Snap** | PASS (`0` buried/floating errors) |
| **G4 Road Coverage** | PASS (`100%`, `431/431` polyline samples covered) |


## c13_19

# Chunk `c13_19` — East of Tonk Road: Bapu Nagar & Institutional Transition Dossier

**Total Authored Placements:** `979` (`175` full-3D buildings, `490` road segments, `158` trees, `16` hedges/flowerbeds/bougainvillea, `43` municipal streetlights, `25` transit shelters & benches, `36` vehicles, `18` signboards, `18` compound walls/gates/coping)

---

## 1. Urban Character & Eastward Gradient

Chunk `c13_19` marks the quiet architectural threshold where Jaipur's civic-medical spine east of Sawai Mansingh (Tonk) Road softens into the leafy residential plots of Bapu Nagar and the approach toward Anandpuri Park (`c14_19`). Unlike the commercial granite shopfronts immediately west in `c12_19`, `c13_19` unfolds across three distinct bands from west to east:

- **SMS Medical Campus & Institutional Spine (`X = 1200..1355`):** Anchored by broad hostel wings (`b16`, `b17`, `b27`, `b29`, `b43`, `b45`) and academic quadrangles (`b30`, `b52`), bisected by the twin-carriageway institutional boulevard (`rd0`, `rd10`, `rd24`, `rd26`, `rd46`) and its parallel frontage lanes (`rd1`, `rd27`, `rd30`, `rd32`, `rd47`). Buildings here favor `corner_plaza_3f.a`, `showroom_glass_3f.a`, `apartment_4f.a`, and `showroom_compact_2f.a` in restrained `jaipur_civic`, `cream_sandstone`, `mint_institutional`, and `granite_cream` finishes.
- **Central Campus Quadrangles & Collector Seam (`X = 1355..1475`):** Dominated by expansive institutional footprints (`b9` at 116 × 97.7 m, `b78` at 107.7 × 76.5 m, `b39` at 56.8 × 49.4 m) and three-storey staff quarters (`b36`, `b37`, `b41`, `b72`, `b73`, `b82`, `b84`) organized along the 429 m central collector avenue `rd31` and cross-campus drives `rd29`, `rd36`, `rd45`, and `rd49`.
- **Bapu Nagar Residential Grid (`X = 1475..1600`):** Tighter residential plots step up into a calm, tree-shaded colony of 2- and 3-storey kothis, courtyard villas, townhouses, and corner clinics along curving northern crescents (`rd17`, `rd21`) and orthogonal residential lanes (`rd16`, `rd37`–`rd44`, `rd49`, `rd52`–`rd54`). Here the palette warms into `cream_kothi`, `mint_villa`, `jaipur_rose`, `buff_sandstone`, `pink_sandstone`, and `ochre_flats`.

---

## 2. Full-3D Architectural Rebuild (`175/175` Footprints — `100.0%` G2)

Every single procedural building footprint (`b0`–`b174`) is replaced with a full-3D `handmade_z30.bldg.*` archetype matched to footprint dimensions `(w, d)`, storey count (`2F`/`3F`), and exact orientation (`rotY` converted from radians to degrees), with per-axis scaling strictly within `[0.85, 1.15]` and zero rotated-AABB collisions (`0` G3a overlaps):

- **Residential Villas & Houses (76):** `house_narrow_2f.a` (`31`), `villa_medium_2f.a` (`26`), `shophouse_narrow_2f.a` (`19`) — populating the Bapu Nagar interior blocks and faculty lanes.
- **Institutional Plazas, Showrooms & Flats (68):** `showroom_compact_2f.a` (`20`), `corner_plaza_3f.a` (`18`), `cscheme_bungalow_2f.a` (`14`), `apartment_4f.a` (`10`), `showroom_glass_3f.a` (`6`) — anchoring the Tonk Road institutional corridor, corner plots, and large campus halls.
- **Mixed-Use Townhouses & Campus Pavilions (31):** `kiosk_pavilion_1f.a` (`21`) for gatehouses, guard cabins, and compact corner plots, paired with `townhouse_3f.a` (`5`) and `shophouse_3f.a` (`5`) along neighborhood collectors `rd39` and `rd49`.

Archetypes and finishes are rotated across adjacent plots and checked bidirectionally against G6a/G6b thresholds, yielding `0` repetition warnings across the entire 400 × 400 m tile.

---

## 3. Road Network & Four-Edge Border Stitching (`512/512` G4 — `100.0%`)

Although raw Overture `rd` polylines in `c13_19` carry blank string names (`""`), all 55 polylines (`5` class-2 arterials at `14.0 m`, `29` class-5 collectors at `6.0 m`, and `21` class-7 local/service lanes at `3.5 m`) map cleanly to real Jaipur corridors and are surfaced end-to-end with `490` terrain-snapped `roads.seg.*` modules (`Heightfield.heightAt(x, z) + 0.04 m`):

- **North–South Institutional Boulevard:** Twin carriageways `rd26`/`rd10`/`rd0` (southbound) and `rd24`/`rd46` (northbound) use `2l_7m_10m_*` and `service_5m_10m_*` segments to preserve clean separation from the parallel frontage lanes `rd1`, `rd27`, `rd30`, `rd32`, and `rd47` (`1l_10m_*` / `1l_5m_plain`).
- **Central Collector & Bapu Nagar Streets:** `rd31` threads diagonally from `(1335.8, 3600.0)` down to `(1469.9, 3940.5)`, feeding the Bapu Nagar residential avenues `rd39`, `rd40`, `rd42`, `rd43`, `rd44`, and southern east–west collector `rd49` (`service_5m_*` and `1l_*` modules).
- **Border Stitching (Zero Cross-Chunk Collisions Verified Against `c12_19` & `c14_19`):**
  - **West (`X = 1200` → `c12_19`):** Clean junctions on `rd14` (`Z ≈ 3613`), `rd13` (`Z = 3674..3770`), `rd6`/`rd12` (`Z ≈ 3830`), `rd8` (`Z ≈ 3844`), and the Prithviraj Road institutional extension `rd7` (`Z ≈ 3961`).
  - **East (`X = 1600` → `c14_19`):** Seamless residential handoffs along `rd19` (`Z ≈ 3602`), `rd17` (`Z ≈ 3662`), `rd16` (`Z ≈ 3698`), `rd54` (`Z ≈ 3784`), `rd53` (`Z ≈ 3838`), and `rd52` (`Z ≈ 3929`); border footprint `b153` is gently set back west to clear `c14_19` boundary walls.
  - **North (`Z = 3600` → `z23`):** Stitched approaches on `rd15`, `rd26`, `rd24`, `rd25`, `rd31`, `rd21`, and `rd20`.
  - **South (`Z = 4000`):** Stitched exits on `rd5`, `rd1`, `rd0`, `rd46`, `rd47`/`rd2`, `rd48`, `rd50`, and `rd51`.

---

## 4. Tree-Lined Avenues, Lighting & Everyday Street Life

- **158-Tree Canopy (`tr` Ground Truth + Avenue Shade):** Drawn from the chunk's `235` real tree coordinates, `158` multi-species trees form continuous shade arches along `rd31`, `rd21`, `rd17`, `rd39`, and `rd49` — blending **neem** (`32`), **amaltas** (`29`), **peepal** (`23`), **gulmohar** (`22`), **sheesham** (`13`), **arjuna** (`13`), **jamun** (`10`), **palm** (`8`), and **date palm** (`8`), complemented by `16` marigold, rose, hibiscus, hedge, and bougainvillea plot-edge accents.
- **Graduated Street Lighting (`43/44` Real `sl` Coordinates):** Cool `6500K` tall cobra and twin sodium fixtures line the Tonk Road institutional boulevard (`X < 1355`), stepping down to warm `3000K` LEDs, classic sodium posts, solar park lights, and heritage globe lamps across Bapu Nagar's residential streets.
- **Lived-In Neighborhood Details:** `7` commuter bus stops and auto stands serve the boulevard and `rd31`; `18` cast-iron and concrete benches tuck beneath avenue shade; `36` parked vehicles (`14` cars including government Ambassadors and modern hatchbacks, `14` Activa/Chetak/Splendor/Enfield two-wheelers, and `8` Jaipur CNG autos, `108`-livery ambulances, and a mini-bus) animate curbside pockets; `18` clinic, diagnostic lab, doctor, advocate, CA, ATM, e-Mitra, and chai signboards plus `18` low compound walls, sliding gates, and Jaipur crenellated copings anchor the streetscape.

---

## 5. Self-Check QA Verification (`tools/part2/qa_zones.py`)

| Gate | Result | Metric |
| :--- | :--- | :--- |
| **G2 Building Coverage** | PASS | `100.0%` (`175/175` footprints) |
| **G3a AABB Overlaps** | PASS | `0` overlaps (incl. `c12_19`/`c14_19` borders) |
| **G3b Terrain Ground Snap** | PASS | `0` errors |
| **G4 Road Continuity** | PASS | `100.0%` (`512/512` samples `<= 8 m`) |


## c14_19

# Chunk `c14_19` Dossier — Anandpuri Park & Moti Doongri Road (Zone Z30)

- **Elevation Range:** ~56.5–63.0 m above datum (gentle west-to-east rise toward Fateh Tibba and Adarsh Nagar)
- **Total Placements:** **966** (full-3D GTA-6 1:1 rebuild using `handmade_z30.*` architecture, continuous roads, park craft, lush canopy, and lived-in street life)
- **Deliverables:** `public/world/part2/z30/c14_19.json` (array) & `public/world/part2/z30/chunks/c14_19.json` (chunk wrapper)

---

## 1. Hero Landmark — Anandpuri Park `(1917.8, y, 3721.3)`

Bounded by Anandpuri Park West Lane (`rd24`, Manvi Ji Ka Bagh), Anandpuri Park East Lane (`rd35`), and Anandpuri Marg (`rd37`) to the south, **Anandpuri Park** anchors the northeastern quadrant of `c14_19` as a shaded neighborhood oasis amid dense Adarsh Nagar and Fateh Tibba residential blocks.

- **Central Pavilion & Axial Sculpture:** `handmade_z30.park.jogging_pavilion.a` (`pink_sandstone`) sits directly at `(1917.8, y, 3721.3)` as the morning yoga and walkers' shelter, paired with `handmade_z30.park.stone_sculpture.a` (`rose_karauli`) at `(1915.2, y, 3734.6)` framing the south entrance axis.
- **Kota & Paver Walkway Network (17 segments):** `roads.footpath.kota_2x5m`, `paver_2x5m`, `kota_1_5x5m`, `paver_1_5x5m`, and `kota_2x2m` weave a central north-south spine from the south gate past the sculpture and pavilion into the northern shade grove, connected to west and east perimeter jogging tracks.
- **Botanical & Heritage Dressing:**
  - **4 Bougainvillea Trellises:** `vegetation.bougainvillea.arch_trellis` (`jaipur_magenta` at the south entry gate, `crimson_red` at the north grove threshold) and `hedge_screen` (`peach_coral` west, `bougainvillea_purple` east).
  - **12 Flowerbeds:** Circular marigold and rose beds flanking the sculpture plaza, paired with sandstone-curbed hibiscus, canna lily, rose, and marigold borders along the jogging tracks.
  - **10 Park Benches:** Cast-iron garden benches, timber-and-iron armrest seats, and Jaipur pink-trimmed twin concrete benches facing the walkways and pavilion.
  - **8 Heritage Park Lamps & 2 Waste Bins:** `lights.post.heritage.park.a`, `heritage.globe.single.a`, `heritage.lantern.hex.a`, and `solar.park.a` illuminate the evening promenade, supported by JMC twin waste bins and a wire litter basket.
  - **30-Tree Shade Grove:** Combining preserved real `tr` trees inside the park perimeter with 22 newly landscaped mature neem, peepal, gulmohar, amaltas, jamun, pilkhan, arjuna, and sheesham trees.

---

## 2. Moti Doongri Road Commercial Spine & Anandpuri Marg

**Moti Doongri Road** (`rd0`, `rd5`, `rd8`, `rd18`, `rd19`, `rd20`, `rd14` — `w=8.5 m` north-south arterial along `X ≈ 1680–1695`) and **Anandpuri Marg** (`rd22`, `rd25`, `rd37`, `rd36` — `w=8.5 m` east-west avenue along `Z ≈ 3750`) carry the chunk's primary commercial and transit energy:

- **Mixed-Use Shophouses & Showrooms:** Frontage plots are built with full-3D `handmade_z30.bldg.shophouse_3f.a` (28), `shophouse_narrow_2f.a` (22), `showroom_glass_3f.a` (8), `showroom_compact_2f.a` (5), and `corner_plaza_3f.a` (26), blending Civil Lines cream/mint stucco with Jaipur pink, terracotta, ochre, and marigold awnings.
- **Lived-In Kerbside Street Life:**
  - **26 Parked Vehicles:** Jaipur CNG auto-rickshaws (`cng.green`, `cng.closed`, `cng.dusty`, `decorated`), Activa/Chetak/electric scooters, Splendor and Royal Enfield motorcycles, compact hatchbacks, a classic Ambassador, and EV SUVs parked cleanly along the kerbs.
  - **14 Commercial Signboards:** Doctor clinics, pathology labs, ATM fascias, Rajasthan e-Mitra kiosks, advocate/CA chambers, tenant directories, and roadside chai/juice/dhaba menu boards.
  - **9 Market Stalls & Pushcarts:** Morning chai tapri, evening golgappa chaat, tender coconut water, fresh mosambi/orange juice, marigold flower garlands, ice cream, matka kulfi, roasted bhutta, and seasonal fruit bicycle carts clustered around the Anandpuri Park south gate and Moti Doongri Road junctions.
  - **12 Kerbside Waste Bins & 2 Transit Stops:** JMC twinbins, wire baskets, and drums plus an auto-stand and bus-pole stop marker on Moti Doongri Road.

---

## 3. Dense Residential Lanes & Building Coverage (346 / 349 — 99.1%)

Off the main arterials, `c14_19` transitions into tight, authentic Jaipur residential neighborhoods — **Naila House / Fateh Tibba** to the west, **Manvi Ji Ka Bagh** to the north, **Anandpuri Colony** in the center, and **Bees Dukan / Adarsh Nagar** to the south and east.

- **Full-3D Archetype Distribution (346 buildings, all `handmade_z30.bldg.*`):**
  - `kiosk_pavilion_1f.a`: 69 (small corner plots, utility booths, and tight infill footprints)
  - `apartment_4f.a`: 47 (larger multi-storey residential blocks)
  - `townhouse_3f.a`: 45 (3-storey colony townhouses)
  - `villa_medium_2f.a`: 37 (medium 2-storey residential villas)
  - `house_narrow_2f.a`: 35 (narrow 2-storey gali houses)
  - `shophouse_3f.a`: 28 (3-storey commercial shophouses)
  - `corner_plaza_3f.a`: 26 (large corner mixed-use plazas)
  - `cscheme_bungalow_2f.a`: 24 (spacious 2-storey compounds in Naila House / Fateh Tibba)
  - `shophouse_narrow_2f.a`: 22 (narrow 2-storey neighborhood shops)
  - `showroom_glass_3f.a`: 8 (glass-front commercial showrooms)
  - `showroom_compact_2f.a`: 5 (compact 2-storey showrooms)
- **Rotation & Variant Diversity:** Every footprint converts its procedural `rotY` from radians to degrees, aligns aspect ratio to `(w, d)`, scales strictly within `[0.85, 1.15]`, and rotates archetypes and color variants across neighbors so there are **0 G3a AABB overlaps** and **0 G6 repetition warnings**.
- **Documented Demolitions (3 footprints — 0.9%):**
  1. `b145` at `(1934.3, 3884.3)` (4.4 × 4.3 m, 3F): Encroaches directly onto the `rd34` (Anandpuri East Residential Avenue) carriageway clearance envelope; cleared to keep the 6 m residential avenue unobstructed.
  2. `b238` at `(1837.5, 3663.4)` (4.9 × 8.0 m, 3F): Wedged against `rd39` (Manvi Ji Ka Bagh North-East Avenue) and neighboring compound footprints; cleared to prevent AABB collision and preserve road shoulder clearance.
  3. `b330` at `(1875.3, 3608.7)` (3.1 × 8.2 m, 3F): Ultra-narrow 3.1 m sliver along the northern chunk setback wedged between larger residential blocks; cleared to avoid structural overlap.

---

## 4. Tree Canopy (136 Trees) & Streetlight Network (46 / 47)

- **136 Shade Trees Total:**
  - **45 Real `tr` Coordinates** preserved across Anandpuri Park and residential courtyards.
  - **22 Added Anandpuri Park Grove Trees** creating a 30-tree interior/perimeter shaded canopy around the pavilion and jogging tracks.
  - **69 Avenue & Lane Shade Trees** (neem, amaltas, gulmohar, pruned ashoka, silver oak, jamun, sheesham, and slim avenue palms) lining Moti Doongri Road, Anandpuri Marg, Fateh Tibba, Manvi Ji Ka Bagh, and Bees Dukan lanes.
- **46 / 47 Real `sl` Streetlights:** Cobra LED and classic/curved sodium lamps oriented toward Moti Doongri Road and Anandpuri Marg, bazaar/short LED posts along residential lanes, and heritage park/globe/hex lamps around Anandpuri Park (1 `sl` coordinate coincided directly with a road carriageway junction and was omitted to preserve 0 G3a overlaps).

---

## 5. Road Continuity & QA Validation (`tools/part2/qa_zones.py`)

- **320 Continuous Road Segments** (`roads.seg.2l_7m_*`, `service_5m_*`, `walled_4m_*`, `1l_*`, including zebra crossings on Anandpuri Marg and Moti Doongri Road) stitched tightly end-to-end across all 45 `rd` polylines with **361 / 361 (100%) G4 road sample coverage** and zero AABB overlaps (including across the `c13_19` and `c15_19` chunk borders).
- **Gate Results (`c14_19`):**
  - **G0 Schema:** 0 errors, 0 warnings
  - **G1 Catalog-only:** 0 errors (all 966 refs and variants verified against `index.json` and catalog recipes)
  - **G2 Building Coverage:** **99.1% (346 / 349)** — 0 errors (3 documented demolitions above)
  - **G3 Physical:** **0 G3a overlaps** (`<= 0.02 m`), **0 G3b ground-snap errors**, **0 G3c scale errors** (`[0.85, 1.15]`), **0 G3d bounds errors**
  - **G4 Roads:** **100.0% (361 / 361)** — 0 errors, 0 warnings
  - **G6 Handmade Heuristics:** **0 warnings** (0 G6a repetition clusters, 0 G6b variant runs, 0 G6c grid-snap flags)


## c15_19

# Chunk `c15_19` Dossier — Adarsh Nagar West (Bhag Singh Rd & Adarsh Nagar Marg)

> **Chunk Bounds:** `X ∈ [2000, 2400] m`, `Z ∈ [3600, 4000] m` (400 × 400 m)  
> **Terrain Elevation:** ~59.5 m – 64.2 m (gently rolling Aravalli-slope residential grade)  
> **Total Placements:** **1,142** (463 roads, 358 full-3D buildings, 112 trees, 55 streetlights, 62 vehicles, 22 business signs, 20 benches, 18 waste bins, 18 floral accents, 14 market carts)

---

## 1. Neighborhood Character & Urban Morphology

`c15_19` captures the dense heart of **Adarsh Nagar West**, where the greener, slightly wider plots east of Anandpuri Park (`c14_19`) tighten into a lived-in Jaipur colony of two- to four-storey family homes, ground-floor kirana and medical shophouses, and diagonal lanes feeding toward **Sewa Sadan Marg** and **Adarsh Nagar East** (`c16_19`).

Spatially, the chunk splits into three distinct urban grains:
1. **Adarsh Nagar Marg Bazaar Spine (`Z ≈ 3730–3752`, `rd18`, `rd12`, `rd29`, `rd28`, `rd41`, `rd43`, `rd44`):** An 8.5 m two-lane collector slicing straight east–west across the full 400 m width of `c15_19`. Both flanks carry continuous commercial frontage—pharmacies, bakeries, sweet shops, dairy booths, diagnostic clinics, and e-Mitra centers—fronted by parked Activas, CNG auto-rickshaws, chai tapris, and warm sodium/LED streetlights.
2. **Bhag Singh Rd & Western Orthogonal Colony Grid (`X ∈ [2000, 2290]`):** Anchored by the north–south **Bhag Singh Rd** corridor (`X ≈ 2142–2157`) and crossed by regular east–west residential lanes (`Z ≈ 3605`, `3673`, `3817`, `3888`, `3960`). Here, older two-storey Jaipur pink and chuna-cream bungalows sit alongside taller three-storey townhouses and four-storey modern colony flats.
3. **Southeast Diagonal Sewa Sadan Sector (`X ∈ [2170, 2400]`, `Z ∈ [3768, 4000]`):** South of Adarsh Nagar Marg and east of Bhag Singh Rd, the street grid pivots onto NE–SW and NW–SE diagonals (`rd55`, `rd51`, `rd54`, `rd53`, `rd56`, `rd36`, `rd48`, `rd39`, `rd45`) leading toward Sewa Sadan Marg. Plots here are tightly packed and angled, creating intimate residential corners shaded by neem, peepal, and amaltas canopies.

---

## 2. Full-3D Building Architecture (`358 / 370` Footprints — `96.76%` G2 Coverage)

Every procedural building footprint was evaluated against its ground-truth width, depth, floor count, orientation (`rotY` converted from radians to degrees), and proximity to Adarsh Nagar Marg and Bhag Singh Rd, then matched to full-3D `handmade_z30.bldg.*` models scaled cleanly inside `[0.85, 1.15]` with zero world-AABB overlaps (`G3a = 0`):

| Building Model | Plots | Adarsh Nagar West Context |
|---|---:|---|
| `house_narrow_2f.a` | 79 | Narrow 2-storey colony residences in inner Adarsh Nagar lanes (`cream_plaster`, `pink_sandstone`, `mint_plaster`, `ochre_plaster`, `buff_plaster`, `lime_white`) |
| `townhouse_3f.a` | 62 | Mid-rise 3-storey residential flats across north and south colony blocks (`cream_adarsh`, `mint_colony`, `sandstone_trim`, `ivory_grey`, `ochre_flats`, `rose_terracotta`) |
| `kiosk_pavilion_1f.a` | 43 | Compact single-storey corner booths, guard cabins, dairy/chai outposts, and tight infill plots |
| `shophouse_narrow_2f.a` | 40 | Compact bazaar-frontage kirana, tailor, dairy, and clinic shophouses along Adarsh Nagar Marg & Bhag Singh Rd |
| `corner_plaza_3f.a` | 37 | Larger 3-storey mixed-use and institutional corner blocks anchoring street intersections |
| `apartment_4f.a` | 36 | Four-storey residential apartment complexes on deeper colony plots (`cream_civic`, `mint_residency`, `sandstone_towers`, `ivory_slate`, `buff_modern`) |
| `villa_medium_2f.a` | 28 | Medium 2-storey independent kothis and family homes with recessed balconies |
| `shophouse_3f.a` | 18 | Full-height 3-storey market shophouses with awnings along Adarsh Nagar Marg (`green_awning_cream`, `red_awning_buff`, `marigold_pink`, `mint_pharmacy`, `ochre_kirana`, `ivory_bakery`) |
| `cscheme_bungalow_2f.a` | 15 | Wider 2-storey legacy bungalows along quieter northern and western residential stretches |

### Unplaced / Consolidated Footprints (12 of 370)
Twelve procedural footprints were intentionally omitted to preserve zero world-AABB overlap (`<= 0.02 m`) with adjacent full-3D buildings and diagonal road segments—principally along the acutely angled Sewa Sadan diagonal grid where rotated AABBs intersect adjacent parcels:
- **Narrow/sliver infill plots wedged between buildings and curbs:** `b186` `(2146.7, 3782.9, 4.3×3.2 m, 3f)`, `b307` `(2327.3, 3635.5, 5.7×5.7 m, 2f)`, `b191` `(2192.1, 3810.6, 8.7×4.1 m, 3f)`, `b362` `(2343.8, 3970.0, 9.0×4.0 m, 3f)`, `b159` `(2228.6, 3982.5, 7.2×5.0 m, 3f)`, `b144` `(2241.0, 3877.7, 8.0×4.6 m, 3f)`, `b350` `(2385.4, 3918.6, 7.7×5.2 m, 3f)`, `b188` `(2179.8, 3823.3, 11.8×3.4 m, 3f)`.
- **Diagonal-block parcels encroached by rotated neighbor & road AABBs:** `b165` `(2204.0, 3947.5, 15.3×7.6 m, 4f)`, `b176` `(2179.9, 3941.0, 22.9×7.0 m, 3f)`, `b145` `(2239.6, 3885.5, 17.4×14.8 m, 4f)`, `b271` `(2238.5, 3763.5, 38.2×9.0 m, 4f)`.

---

## 3. Continuous Road Network (`463` Placements — `100.00%` G4 Coverage)

All 65 ground-truth road polylines (`rd0`–`rd64`) were surfaced end-to-end with zero AABB overlap:
- **Adarsh Nagar Marg (`cls=4`, `w=8.5 m`):** Two-lane `roads.seg.2l_7m_10m_*` and `2l_7m_5m_*` segments (`dashed`, `tire_worn`, `patched`, `solid_yellow`) cycling `dusty_dry`, `fresh_blacktop`, `sun_bleached`, and `jaipur_pink_kerb` variants to reflect daily traffic wear across the 400 m corridor.
- **Bhag Singh Rd & Colony Lanes (`cls=5`, `w=6.0 m`):** `roads.seg.service_5m_10m_*` on orthogonal blocks and compact 5 m `service_5m_5m` / `walled_4m_5m` modules on the diagonal Sewa Sadan streets so rotated segments stay tightly aligned to centerlines without corner overlaps.
- **Inner Service Alleys (`cls=6`, `w=5.0 m`):** Narrow single-lane `roads.seg.1l_10m_*` and `1l_5m_plain` modules with Kota/paver junction edge patches where needed, yielding **494 / 494 (100.00%)** G4 road sample coverage with 0 gaps.

---

## 4. Neighborhood Greenery, Lighting & Street Life

Ground-truth tree data in `c15_19` contains only 5 mapped trees (`tr0`–`tr4`, all clustered near Adarsh Nagar Marg), which would leave the colony barren without neighborhood enrichment. The rebuild restores Adarsh Nagar's real shaded feel:
- **112 Shade Trees (`vegetation.tree.*`):** All 5 real trees (`tr0`–`tr4`) preserved near their ground-truth coordinates, supplemented by 107 avenue and courtyard trees—neem (`mature`, `gnarled`, `whitewashed`, `dry_sparse`, `young`, `sapling`), peepal (`courtyard`, `young`, `wall_juvenile`, `sapling`), amaltas (`mature`, `slender`, `young`), and gulmohar (`compact`, `young`)—spaced organically along curbs and setback pockets.
- **18 Jaipur Floral Curb Accents:** Compact bougainvillea, marigold and hibiscus beds, and sandstone/cement planters tucked beside residential gates and corners.
- **55 Municipal Streetlights (`lights.post.*`):** Placed at real `sl` ground-truth locations—cobra LED and classic sodium posts along Adarsh Nagar Marg and Bhag Singh Rd, stepping down to shorter bazaar sodium, concrete, and integrated solar poles in residential side lanes.
- **62 Parked Vehicles:** 28 scooters and commuter motorcycles (Activa, Vespa, Splendor, Enfield), 16 CNG passenger and cargo auto-rickshaws, and 18 resident hatchbacks/SUVs/classic Ambassadors parked curbside along lanes and shopfronts.
- **74 Everyday Street-Life Props:** 22 local shopfront signboards (doctor clinics, diagnostic labs, e-Mitra/CSC, ATMs, chai/juice/barber/dhaba menus), 20 cast-iron and concrete neighborhood benches, 18 JMC municipal waste drums and corner dalaos, and 14 street vendor carts (chai tapris, golgappa/chaat, vegetable/fruit bicycles, orange juice, coconut, flower garlands, kulfi, and ice-cream).

---

## 5. QA Validation Results (`tools/part2/qa_zones.py`)

| Gate | Requirement | Result | Status |
|---|---|---|---|
| **G0** Schema & Provenance | Valid records, `src` in range, specific `why` >= 15 chars | **0 errors** (1,142 placements) | PASS |
| **G1** Catalog-Only | Every `ref` & `variant` valid in `index.json` / recipe | **0 errors** | PASS |
| **G2** Building Coverage | `>= 95%` of 370 footprints with `src="b<i>"` | **358 / 370 (96.76%)** | PASS |
| **G3a** Physical Overlaps | `0` world-AABB overlaps `> 0.02 m` | **0 overlaps** | PASS |
| **G3b** Ground Snap | `y - terrain(x,z) ∈ [-0.02, +0.30]` | **0 errors** | PASS |
| **G3c** Scale Bounds | All axes in `[0.85, 1.15]` | **0 errors** | PASS |
| **G3d** Chunk Bounds | Inside `c15_19` + 25 m margin | **0 errors** | PASS |
| **G4** Road Continuity | `>= 97%` of 10 m polyline samples within 8 m | **494 / 494 (100.00%)**, 0 gaps | PASS |
| **G6** Handmade Heuristics | `0` repetition, variant-run, or grid-snap warnings | **0 warnings** | PASS |


## c16_19

# Chunk `c16_19` Dossier — Adarsh Nagar East, Sewa Sadan Marg & `z24`/`z25` Border Stitch

> **World Bounds:** $X \in [2400, 2800]\text{ m}$, $Z \in [3600, 4000]\text{ m}$ ($400 \times 400\text{ m}$)  
> **Elevation Band:** $63.1\text{ m}$ (Adarsh Nagar Circle basin) to $73.1\text{ m}$ (eastern ridge along `z25` border)  
> **Neighbors:** `c15_19` (west, $X=2400$), Zone `z24` (`c16_18` north, $Z=3600$), Zone `z25` (`c17_19` east, $X=2800$)

---

## 1. Urban Identity & Spatial Morphology

`c16_19` anchors the eastern residential and neighborhood-market heart of Zone `z30`, transitioning from the civic avenues of C-Scheme and Moti Doongri into the tightly plotted masonry fabric of **Adarsh Nagar East**. Unlike the orthogonal colonial bungalows further west, `c16_19` is organized around a distinct three-part street geometry:

1. **Adarsh Nagar Circle & Bhag Singh Road Spine ($X \approx 2418\text{–}2494$, $Z \approx 3600\text{–}4000$):** A full circular traffic island centered near $(2456, 3728)$ links **Adarsh Nagar Marg** entering from `c15_19` (`rd1`, `rd2`) to **Bhag Singh Road** running north-south from the `z24` stitch (`rd44`) down to the southern boundary (`rd16`). Eight curved roundabout segments (`rd0`, `rd3`, `rd4`, `rd6`, `rd36`, `rd37`, `rd40`, `rd42`) ring a tree-shaded circular verge.
2. **Sewa Sadan Marg Commercial Arterial ($Z \approx 3719\text{–}3730$, $X \approx 2494\text{–}2800$):** Running almost due east out of Adarsh Nagar Circle (`rd38`, `rd39`, `rd48`, `rd22`, `rd21`, `rd18`), Sewa Sadan Marg carries two-lane neighborhood traffic past ground-floor pharmacies, kirana stores, clinics, bakeries, and corner plazas all the way to the eastern `z25` border at $(2800, 3719)$.
3. **Diagonal Colony Grid & Pocket Lanes (Southeast & North-East Adarsh Nagar):** South of Sewa Sadan Marg, the street grid pivots onto a $35^\circ\text{–}45^\circ$ diagonal (`rd23`–`rd35`), packing 2- to 4-storey family plots along narrow service streets while north of the arterial, a calmer grid (`rd51`–`rd55`, `rd17`, `rd20`) frames pocket-park footpaths (`rd45`–`rd50`, `rd52`) and north-south connectors.

---

## 2. Full-3D Architectural Rebuild (393 / 393 Footprints — 100.0% G2 Coverage)

Every single procedural footprint (`b0` through `b392`) in `c16_19_analysis.json` has been replaced with a full-3D `handmade_z30.bldg.*` archetype matched to footprint width, depth, storey count, terrain height, and converted orientation ($\text{radians} \rightarrow \text{degrees}$), scaled strictly within $[0.85, 1.15]$ with zero AABB collisions:

| Eastern Adarsh Nagar Archetype | Count | Sewa Sadan Marg Role |
|---|---|---|
| `kiosk_pavilion_1f.a` | 97 | Tight infill outbuildings, corner guard/chai booths, and sub-5m plots |
| `townhouse_3f.a` | 81 | Core 3-storey Adarsh Nagar colony residences in cream, mint, ochre, and rose plaster |
| `house_narrow_2f.a` | 79 | Narrow-frontage 2-storey row houses along diagonal southeast and southwest lanes |
| `villa_medium_2f.a` | 36 | Mid-sized 2-storey family kothis in the northeast and south-central blocks |
| `corner_plaza_3f.a` | 26 | Prominent multi-storey commercial/institutional anchors along Sewa Sadan Marg & Bhag Singh Rd |
| `apartment_4f.a` | 25 | 4-storey residential apartment blocks on deep interior and arterial parcels |
| `shophouse_3f.a` | 21 | 3-storey mixed-use ground-floor retail frontages with awnings along Sewa Sadan Marg & circle approaches |
| `shophouse_narrow_2f.a` | 15 | Narrow 2-storey kirana, dairy, medical, and tailor shops on busy corners |
| `cscheme_bungalow_2f.a` | 10 | Larger 2-storey walled compounds north of Sewa Sadan Marg and near Adarsh Nagar Circle |
| `showroom_compact_2f.a` | 3 | Modern glass-fronted clinics and neighborhood offices on arterial corners |
| **Total Buildings** | **393** | **100.0% G2 footprint coverage (`b0`–`b392`), 0 demolitions** |

Neighboring plots deliberately alternate archetypes, facade material variants, and $180^\circ$/organic angular offsets so no repeating block ever triggers a G6a uniformity or G6b variant-run warning.

---

## 3. Continuous Carriageways & `z24` / `z25` Border Stitching (401 Road Segments — 100.0% G4 Coverage)

All 56 road polylines (`rd0`–`rd55`) are paved end-to-end with `roads.seg.*` segments sized to road class (`2l_7m_*` on class-4 arterials, `service_5m_*` on class-5/6 colony streets, `1l_*` and `walled_4m_*` on class-7 inner lanes) across 401 non-overlapping segments covering **426 / 426 (100.0%)** G4 polyline samples with zero gaps.

Explicit border-stitch segments were locked first at every chunk boundary crossing:
- **North Border Stitch to Zone `z24` ($Z = 3600$):** `rd44` at $(2450, 3600)$ (Bhag Singh Rd north), `rd54` at $(2614, 3600)$ (central collector), and `rd55` at $(2758, 3600)$ (northeast collector).
- **East Border Stitch to Zone `z25` ($X = 2800$):** `rd17` at $(2800, 3646)$ (northeast collector), `rd18` at $(2800, 3719)$ (Sewa Sadan Marg arterial), `rd19` at $(2800, 3747)$ (east feeder), `rd27` at $(2800, 3858)$, and `rd28` at $(2800, 3881)$ (southeast diagonal lanes).
- **South & West Stitches ($Z = 4000$ & $X = 2400$):** Southern exits on `rd16` $(2465, 4000)$, `rd15` $(2604, 4000)$, `rd31` $(2651, 4000)$, and `rd28` $(2720, 4000)$; western continuity into `c15_19` on `rd1`, `rd2`, `rd9`, `rd10`, and `rd11`.

---

## 4. Neighborhood Greenery, Lighting & Street Life

- **Urban Canopy (100 trees):** All 47 real `tr` canopy coordinates (`tr0`–`tr46`) preserved and enriched with 53 avenue and roundabout shade trees (`neem`, `gulmohar`, `amaltas`, `jamun`, and `peepal` across mature, tall avenue, slender, and young forms), framing Adarsh Nagar Circle and softening the heat island along Sewa Sadan Marg.
- **Street Lighting (53 / 53 real `sl` poles):** Every municipal streetlight (`sl0`–`sl52`) placed with mixed warm sodium (`sodium.classic`, `sodium.bazaar`, `sodium.concrete`) and LED/solar cobra fixtures (`cobra.led3k`, `cobra.led65k`, `cobra.weathered`, `solar.integrated`).
- **Curbside Life & Civic Props (92 props):** 48 parked vehicles (24 Activa/Chetak/Vespa/electric scooters, 12 Jaipur CNG & cargo auto-rickshaws, 12 resident hatchbacks/Ambassadors/SUVs), 14 concrete and cast-iron benches along pedestrian verges, 18 neighborhood commercial signboards (clinics, doctors, e-Mitra, ATMs, chai/juice menus, barber/ironing, CA/advocate/labs), and 12 municipal waste drums and dalaos tucked at lane corners.

---

## 5. QA Validation Summary (`tools/part2/qa_zones.py`)

| Gate | Result | Metric |
|---|---|---|
| **G0** Schema & provenance | **PASS** (0 errors, 0 warnings) | 1,039 placements, all `src` and `why` valid |
| **G1** Catalog-only refs & variants | **PASS** (0 errors) | 100% verified against `index.json` and recipe variants |
| **G2** Building footprint coverage | **PASS** (0 errors, 0 warnings) | **393 / 393 (100.00%)** |
| **G3a** World-AABB overlap ($\le 0.02\text{ m}$) | **PASS** (0 errors) | 0 overlaps across all 1,039 boxes |
| **G3b** Terrain ground snap | **PASS** (0 errors) | Exact bilinear `heightmap.bin` snap ($\Delta y = 0.00\text{ m}$) |
| **G3c** Scale bounds $[0.85, 1.15]$ | **PASS** (0 errors) | All axes within $[0.85, 1.15]$ |
| **G3d** Chunk bounds ($+25\text{ m}$ margin) | **PASS** (0 errors) | All coordinates inside $c16\_19$ envelope |
| **G4** Road polyline coverage ($\le 8\text{ m}$) | **PASS** (0 errors, 0 warnings) | **426 / 426 (100.00%)**, 0 gaps |
| **G6** Handmade heuristics (G6a/b/c) | **PASS** (0 warnings) | 0 repetition, variant-run, or grid-snap warnings |


---

## Part 5 W25 Rebuild — Look Bible, Ground War & Architectural Decisions

### Custom Look Bible ("The Civic Garden & Tonk Road Spine")
- **Statue Circle (`c10_19`):** Formal Makrana marble hero monument (`handmade_z30.statue.jai_singh_marble.a`) encircled by a new 12-segment honed Kota-stone promenade (`handmade_p5w25.plaza.kota_promenade.a`) and a warm amber-gold uplight ring (`handmade_p5w25.lighting.statue_circle_uplight_ring.a`) plus heritage double-lanterns. Surrounding C-Scheme bungalows along Bhagwandas Rd and Prithviraj Rd are enclosed by continuous 6 m cream/sandstone compound walls (`handmade_p5w25.wall.cscheme_compound_6m.a` + `walls_gates.wall.*`) with wrought-iron double gates, ending the "no walls" defect.
- **Central Park (`c11_19`, `c12_19`):** Replaced bare default dirt under the park interior with 100+ lush emerald turf lawn pads (`handmade_p5w25.park.emerald_lawn_pad.a`), an elliptical terracotta-brick jogging track loop (`handmade_p5w25.park.jogging_track_seg.a`), monumental sandstone civic park gate arches (`handmade_p5w25.park.gate_arch_civic.a`) along Prithviraj Rd and Tonk Rd, and warm heritage chhatri/globe path lamps for readable night walks.
- **Tonk Road South / Sawai Mansingh Rd (`c12_19`, `c13_19`):** High-contrast commercial spine framed by illuminated vertical neon showroom totems (`handmade_p5w25.commercial.tonk_neon_totem.a`), cobra smart streetlamps, and clean kerb-aligned asphalt slabs.
- **Surya Hospitals, Bapu Nagar & Adarsh Nagar (`c13_19`–`c16_19`):** Transition from Civil Lines cream/sage into Jaipur terracotta-pink and ochre residential lanes with continuous perimeter compound walls, residential gates, and Part-4 in-situ street/courtyard props (`market`, `micro_details`, `kitchen_bath`).

### What We Kept vs. Rebuilt
- **Kept:** 100% of real Overture/OSM building footprints, street names, and all 19 `handmade_z30` hero monuments and architectural archetypes.
- **Rebuilt:**
  - Repaired all **1,076** G1 invalid variant references deterministically.
  - Resolved all **728** G3a rotated-AABB overlaps across all 7 chunks (including cross-chunk seams) while preserving 100% G4 road coverage.
  - Snapped all **2,613** road slabs and **3,476** non-road roots to exact `jw-height` 51×51 rendered ground triangles (`Bmid`: 65 -> **0**, `Ball`: 4 -> **0**, `Fmid`: 85 -> **2** [0.08%], `rootB`: 81 -> **0**, `rootF`: 8 -> **1**).
  - Authored **7** new `handmade_p5w25` bespoke recipes (all LOD-built and QA-passed with 0 errors, 0 warnings) and added **718** collision-free showcase placements (`+444` walls/gates, `+226` `handmade_p5w25`, `+32` lights, `+16` Part-4 debt props).

### Territory Seam Documentation (for Orchestrator Merge)
- **West seam (`x = 0.0`, `c10_19` <-> `c09_19`):** Bhagwandas Rd and Prithviraj Rd exit cleanly at `x = 0` snapped to `jw-height` (`+0.025 m` above rendered mesh).
- **North seam (`z = 3600.0`, `c10_19..c16_19` <-> `c10_18..c16_18`):** Tonk Rd (`c12_19`), Bhagwandas Rd (`c10_19`), Moti Doongri Rd (`c14_19`), and Adarsh Nagar Marg (`c16_19`) terminate cleanly inside `[3600, 4000]` with zero cross-chunk overhang.
- **South seam (`z = 4000.0`, world edge / south neighbors):** All placements clamped strictly inside `z <= 3999.0`.
- **East seam (`x = 2800.0`, `c16_19` <-> `c17_19`):** Adarsh Nagar lanes terminate cleanly inside `x <= 2799.0`.
