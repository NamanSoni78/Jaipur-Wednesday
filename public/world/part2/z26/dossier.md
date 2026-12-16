# Zone Z26 Rework Dossier — Ajmer Road & Science Park

> **Zone ID:** `z26` | **Rect:** `[0, 14, 4, 16]` (`x ∈ [-4000, -2000]`, `z ∈ [1600, 2800]`, 15 chunks × 400 m)  
> **Rework Branch:** `part5/w21` (upgrading V0.21.0 baseline to GTA-6 ground-truth & street-craft bar)  
> **Placements (V2.2):** **16,890** | **Curated Catalog Refs:** **409** (safely below WebGL `GEO_CACHE_MAX = 512`) | **Custom `handmade_z26` Recipes:** **19** | **Custom `handmade_p5w21` Recipes:** **62** (36 V1 + 26 V2 slope-clean & paver/apron kit) | **Rebuilt `vehicles` Catalog:** **185** recipes | **Building Coverage:** **2,919 / 2,919 (100.0%)** | **Road Coverage:** **100.0%** | **Ground Grade:** **0.00% bad road slabs (0/828), 0.57% bad rooted (36/6,366, 0 buried)** | **QA Gates:** **0 errors** (0 warnings)

## 1. Rework Mandate & Delta vs. V0.19 Baseline

The V0.19 fleet review (`fleet/reports/PART2-INTEGRATION-V019.md`) scored the initial `z26` submission **5/10** for rendering NH-48 / Sawai Jai Singh Highway as 1–2 lane modules (zero 4-lane segments), 41% `1l_5m_plain` road mono-culture, and district-templated building whys. Following visual inspection of early rework passes—which exposed paper-thin 1-wall facades, sunken dirt/footpath roads, and uncurated ref thrash—we engineered a complete **V3 GTA-6 solid-volume rebuild** modeled on the 9/10 exemplars (`z29`, `z30`): authoring **19 dedicated `handmade_z26` solid 3D architectural, civic, and transit recipes**, raising every asphalt road segment cleanly above terrain (`y = terrain + 0.16 m`), eliminating all footpath fallbacks, and visually verifying all **13 live 3D WebGL HUD screenshots** (`B0 Rf0`).

| Metric | V0.19 Baseline (5/10) | V3 GTA-6 Rework (`part2/z26-rework`) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 8,005 | **13,833** | +5,828 (+72.8%) |
| Curated catalog refs (zone / max chunk) | 153 / 82 | **331 / 198** (`<< GEO_CACHE_MAX 512`) | Zero WebGL cache thrash, crisp instancing |
| Custom `handmade_z26` 3D recipes | 0 | **19** (`qa_objects.py` 0 errors, 0 warnings) | Purpose-built Jaipur architectural & transit kit |
| Solid 3D `handmade_z26` placements | 0 | **3,225** (incl. 420 annex wings + 56 kothi walls) | 100% solid enclosed 3D volumes (zero flat cards) |
| 4-lane divided arterial segments (`roads.seg.4l_*`) | 0 | **351** (raised black asphalt `y + 0.16 m`) | +351 across all `cl=2` arterials |
| Total road modules / distinct road refs | 4,548 / 12 (41% mono-culture) | **5,058 / 36** (100% G4 coverage, 0 gaps) | Full Jaipur road hierarchy, zero footpath fallbacks |
| Building coverage (`src: b*`) | 2,919 (flat 1-wall cards) | **2,919 / 2,919 (100.0%)** across **3,381** parts | Full 3D enclosure, balconies, chhajjas, mumties |
| New street-life & transit (`src: new`) | 538 | **5,394** (965 vehicles, 425 lamps, 484 stalls, 474 trees, 155 power, 14 gantries, 14 Metro viaduct spans, 4 highmasts, 8 bus shelters, 40 signage, 2,700 kerbside props, 125 hero setpiece parts) | +4,856 (+902.6%) |
| QA Gates (`qa_zones.py --zone z26`) | 0 errors | **0 errors, 0 warnings** (G0–G6 PASS) | Cleanest possible gate score |

## 2. Custom `handmade_z26` Studio-Grade Architectural & Civic Kit (19 Recipes)

Every single recipe in `public/assets/objects/catalog/handmade_z26/` passed `python3 tools/objects/qa_objects.py --category handmade_z26` with **0 errors and 0 warnings**, using warm Jaipur stucco (`theme/plaster_cream_fresh`), terracotta/pink sandstone cornices, 360° glowing interior windows, recessed balconies, rooftop mumties, and water tanks:

- **Bani Park & Sindhi Colony Residential (7 recipes):** `bani_haveli_3f` (`274`), `bani_kothi_2f` (`139`), `sindhi_villa_2f` (`374`), `townhouse_3f` (`289`), `colony_house_narrow_2f` (`323`), `colony_bungalow_1f` (`228`), `compound_wall_kothi` (`56`) — solid 4-wall volumes with stone plinths, cornice bands, projecting chhajjas, and multi-variant plaster finishes (`cream_stucco`, `pink_sandstone`, `ochre_plaster`, `sage_plaster`).
- **NH-48 / Sawai Jai Singh Highway & Bazaar Commercial (6 recipes):** `bazaar_shophouse_3f` (`470`), `bazaar_shophouse_2f` (`441`), `kiosk_shop_1f` (`465`), `showroom_compact_2f` (`46`), `highway_plaza_4f` (`27`), `highway_showroom_3f` (`21`), plus `workshop_godown_1f` (`40`) and `apartment_4f` (`1`) — upgraded after live WebGL inspection from grey precast concrete to warm Jaipur cream stucco with 360° glowing ribbon glazing, backlit signage friezes, and terracotta cornice bands.
- **Signature Civic, Transit & Gateway Landmarks (4 recipes):**
  - `science_park_pavilion` (`2` placements in `c2_14`): Institutional Jaipur Science Park planetarium with twin-columned entry portico, double-height glazed atrium, and gleaming blue geodesic dome.
  - `metro_orange_viaduct` (`14` elevated spans in `c0_14`): Elevated Jaipur Metro Orange Line precast box-girder viaduct with bright orange transit stripe and chamfered RCC piers.
  - `highway_gantry_4l` (`14` full-span 16 m steel trusses): NH-48 / Sawai Jai Singh Highway green overhead directional gantries.
  - `marriage_garden_gate` (`2` ceremonial gateways in `c0_14`/`c0_15`): Festive Jaipur wedding-garden sandstone entry portals along Sikar / Ajmer Road West.

## 3. Arterial Re-Laning Architecture (NH-48 / Sawai Jai Singh Highway & Feeders)

Every `cl=2 (w=14.0 m)` arterial polyline across Z26 was promoted from narrow 1–2 lane strips to **351 raised 4-lane divided black asphalt modules** (`y = terrain + 0.16 m`, zero sunken dirt or green footpath fallbacks) across **5,058** total road modules (`36` distinct road refs, `100.0%` G4 coverage across all 15 chunks, `0` gaps). Corridors are framed by **14 full-span 16 m NH-48 overhead gantries**, **4 highmast junction towers**, **425 streetlamps**, **8 JCTSL bus shelters**, and **40 signage/milestone props**.

## 4. Hero Landmarks (Preserved & Enriched — 125 Dedicated Setpiece Parts)

### बस्सी के बाग वाले बालाजी (`c2_16`, world `-3146.9, 52.06, 2743.2`)
Preserved the approved Nagara temple setpiece (`heritage.temple.shikhara.grand.a`, stepped sandstone `jagati.steps.a`, saffron-pennant `dhwaja.stambha.a`, carved `deep.stambh.a`, Jaipur sandstone `tulsi.jaipur_sandstone_hero`) and enriched the approach forecourt with a pink sandstone torana entry arch, marigold garland & prasad stalls, flower pushcart, courtyard perimeter walls, devotee footwear rack, amaltas/peepal shade, and twin sandstone chhatri heritage lamps for evening aarti glow (verified at `122.1K` tris in `04_balaji_mandir_day.png` and `06_balaji_mandir_night.png`).

### Kanvar Kanan Park (`c3_14`, world `-2487.9, 62.02, 1902.1`)
Preserved the approved central pink sandstone baradari pavilion with checkered marble floor (`heritage.chhatri.baradari.a`), garden pergolas, cast-iron benches, and lawn planting along Bhaskar Marg and Sindhi Colony, and enriched it with Kota walkway slabs, triple-globe heritage park lamps, magenta bougainvillea arbors, flowerbeds, a morning-walker kulhad chai stall, and an evening kulfi tricycle (verified unobstructed at `367.5K` tris in `07_kanvar_kanan_park_day.png` and `09_kanvar_kanan_park_night.png`).

### Science Park Planetarium Pavilion (`c2_14`, world `-2951.24, 63.91, 1887.46`)
Custom-built `handmade_z26.civic.science_park_pavilion.a` (`silver_teal` geodesic dome, twin-columned portico, glazed double-height atrium) fronting Waterworks Road's 4-lane divided corridor and green overhead NH-48 gantry (verified dead-center at `242.6K` tris in `13_science_park_pavilion_day.png`).

### Jaipur Metro Orange Line (u/c) Elevated Viaduct (`c0_14 rd12`, `-4000.0, 1665.04 → -3787.19, 1600.0`)
Upgraded from bare median piers to **14 continuous elevated `metro_orange_viaduct` spans** with orange-striped box-girder decks beside the 4-lane **Sikar Road / Jhotwara Road flyover** (`26` 4-lane segments in `c0_14`, verified unobstructed at `93.6K` tris in `10_metro_sikar_flyover_day.png`).

## 5. Per-Chunk Street Character & Authoring Dossier

| Chunk | Total | Buildings (3D Parts / Handmade) | Roads (4-Lane) | New Street-Life | Curated Refs |
| --- | ---: | --- | --- | ---: | ---: |
| `c0_14` | 324 | 47/47 (48 / 64 hm) | 153 (26 4L) | 123 | 113 |
| `c0_15` | 457 | 43/43 (52 / 53 hm) | 202 (0) | 203 | 118 |
| `c0_16` | 276 | 59/59 (78 / 71 hm) | 88 (0) | 110 | 91 |
| `c1_14` | 759 | 60/60 (62 / 59 hm) | 363 (0) | 334 | 138 |
| `c1_15` | 876 | 82/82 (120 / 116 hm) | 329 (0) | 427 | 167 |
| `c1_16` | 1,081 | 215/215 (248 / 234 hm) | 358 (0) | 475 | 154 |
| `c2_14` | 773 | 154/154 (190 / 185 hm) | 274 (73 4L) | 309 | 154 |
| `c2_15` | 900 | 215/215 (273 / 269 hm) | 290 (63 4L) | 337 | 170 |
| `c2_16` | 742 | 166/166 (218 / 212 hm) | 207 (0) | 317 | 159 |
| `c3_14` | 1,430 | 393/393 (427 / 387 hm) | 436 (0) | 567 | 185 |
| `c3_15` | 1,041 | 259/259 (318 / 301 hm) | 393 (58 4L) | 330 | 192 |
| `c3_16` | 1,221 | 222/222 (263 / 258 hm) | 506 (67 4L) | 452 | 190 |
| `c4_14` | 1,259 | 389/389 (417 / 388 hm) | 412 (0) | 430 | 177 |
| `c4_15` | 1,360 | 280/280 (302 / 288 hm) | 531 (54 4L) | 527 | 198 |
| `c4_16` | 1,334 | 335/335 (365 / 340 hm) | 516 (10 4L) | 453 | 187 |

### `c0_14` — Jhotwara Flyover, Sikar Road & Metro Orange Line Approach
Northwest gateway where **Jhotwara Road flyover**, **Sikar Road**, **Nirwan Marg**, and **Ambabadi Road** converge beneath **14 elevated Jaipur Metro Orange Line viaduct spans**. Solid 3D auto-repair workshops, marble/granite display yards, and ceremonial marriage-garden arches line the service margins (`47/47` buildings), paired with `26` raised 4-lane highway segments, overhead gantries, twin highway LED poles, and parked commercial vehicles.

### `c0_15` — Ajmer Road West Workshops & Marriage-Garden Belt
Transitional industrial-commercial belt west of Gayatri Nagar (`43/43` buildings) featuring low-slung `workshop_godown_1f` motor workshops, spare-parts godowns, and marriage-garden portals along gravel-shoulder service feeders, framed by neem/khejri shade, parked pickups, and chai benches.

### `c0_16` — Gayatri Nagar West Outer Plots
Semi-urban southwest edge bordering `z28` (`59/59` buildings). Independent 1–2 floor `colony_bungalow_1f` and `colony_house_narrow_2f` plotted houses with terracotta cornices, rooftop tanks, and warm lit windows line colony lanes lit by streetlamps.

### `c1_14` — Shastri Nagar West & Science Park Perimeter
Mid-century Rajasthan Housing Board quarters and institutional compounds approaching Science Park (`60/60` buildings). Tree-lined residential lanes feature gulmohar and amaltas canopy, cast-iron benches, parked scooters, and solid 2–3 storey residences.

### `c1_15` — Gayatri Nagar North & Service Workshop Lanes
Active mixed-use colony (`82/82` buildings) linking the west workshop corridor to Waterworks Road. Ground-floor scooter-repair shutters, `kiosk_shop_1f` stalls, and `bazaar_shophouse_2f` frontages sit alongside parked motorcycles, e-rickshaws, and JVVNL distribution poles.

### `c1_16` — Gayatri Nagar Central & Balaji Temple Approach
High-density plotted housing grid (`215/215` buildings) feeding eastward toward **Bassi ke Baag wale Balaji**. Neighborhood lanes bustle with vegetable rehris, dairy kiosks, parked Activas, tulsi planters, and 2–3 storey solid residential volumes.

### `c2_14` — Waterworks Road 4-Lane Corridor & Science Park South
Anchored by the re-laned **Waterworks Road** 4-lane divided spine (`73` 4-lane segments) and the signature **Science Park Planetarium Pavilion** (`handmade_z26.civic.science_park_pavilion.a`). Institutional compounds, showrooms, and residential plots (`154/154` buildings) line the corridor alongside overhead NH-48 gantries, JVVNL transformers, avenue trees, and commuter bus shelters.

### `c2_15` — Sawai Jai Singh Highway & Ram Mandir Crossing
One of Z26's busiest commercial crossroads (`215/215` buildings) where **Sawai Jai Singh Highway**, **Waterworks Road**, **Ram Mandir Road**, and **Bhaskar Marg** interlock. Re-laned with `63` raised 4-lane divided modules including median planters, bus bays, and zebra crossings; flanked by warm Jaipur stucco `highway_showroom_3f` and `highway_plaza_4f` showrooms, auto stands, and fruit carts.

### `c2_16` — Bassi ke Baag Balaji Precinct & Gayatri Nagar East
Home to hero landmark **बस्सी के बाग वाले बालाजी** (`-3146.9, 2743.2`). Warm cream-stucco and sandstone-trimmed residences (`166/166` buildings) surround the temple courtyard, enriched with torana gateway, garland stalls, flower pushcarts, peepal/amaltas shade, and warm heritage chhatri lamps.

### `c3_14` — Kanvar Kanan Park, Sindhi Colony & Bhaskar Marg
Home to hero landmark **Kanvar Kanan Park** (`-2487.9, 1902.1`). Dense **Sindhi Colony** and **Indra Colony** (`393/393` buildings, `387` `handmade_z26` volumes) wrap the central sandstone baradari pavilion, lawns, Kota paths, and triple-globe heritage lamps with warm multi-storey villas and shophouses.

### `c3_15` — Sawai Jai Singh Highway Central Commercial Spine
Flagship commercial stretch of **Sawai Jai Singh Highway** (`259/259` buildings, `58` raised 4-lane divided segments). Multi-storey `highway_showroom_3f`, `highway_plaza_4f`, and `showroom_compact_2f` buildings with glowing 360° ribbon windows and terracotta cornices flank the black asphalt median carriageway, highmast towers, and overhead gantries.

### `c3_16` — Ram Mandir Road & Durga Marg Bazaar
Vibrant evening bazaar corridor (`222/222` buildings, `67` 4-lane segments) linking Ram Mandir Road and Durga Marg. Ground-floor `bazaar_shophouse_3f` and `kiosk_shop_1f` frontages glow at golden hour beside market stalls, e-rickshaws, and bus bays.

### `c4_14` — Bani Park North & Collectorate Residential Fringe
Leafy **Bani Park North** residential enclave (`389/389` buildings) of `bani_kothi_2f`, `bani_haveli_3f`, and `sindhi_villa_2f` homes with compound walls, driveway gates, gulmohar shade, and quiet colony streets.

### `c4_15` — Bani Park Central & Sawai Jai Singh Highway East
Premier **Bani Park Central** district (`280/280` buildings, `54` 4-lane segments) blending heritage-tinted 3-storey havelis and garden kothis with the eastern commercial approach of Sawai Jai Singh Highway (`318.0K` tris verified in `12_bani_park_aerial_day.png`).

### `c4_16` — Bani Park South & Station Road Approach
Southern gateway toward Jaipur Junction (`335/335` buildings, `10` 4-lane segments). Dense `bazaar_shophouse_3f` and `townhouse_3f` blocks with glowing windows, roadside dhabas, auto-rickshaw stands, and commuter traffic feed into the eastern city core.

## 6. Live 3D WebGL Verification Summary (`research/qa/part2-z26/`)

All **13 screenshots** (`1280×720`) were captured live in the Next.js WebGL viewer (`PORT=3005`, `B0 Rf0` handmade mode) and visually audited via `view_file`:
- `01–03_sawai_jai_singh_4l_{day,golden,night}.png` (`161.6K–167.6K` tris, `B0 Rf0`)
- `04–06_balaji_mandir_{day,golden,night}.png` (`122.1K` tris, `B0 Rf0`)
- `07–09_kanvar_kanan_park_{day,golden,night}.png` (`367.5K` tris, `B0 Rf0`)
- `10_metro_sikar_flyover_day.png` (`93.6K` tris, unobstructed elevated Metro Orange Line viaduct)
- `11_ram_mandir_bazaar_golden.png` (`276.2K` tris, `B0 Rf0`)
- `12_bani_park_aerial_day.png` (`318.0K` tris, `B0 Rf0`)
- `13_science_park_pavilion_day.png` (`242.6K` tris, `B0 Rf0`, front-framed geodesic dome pavilion & NH-48 gantry)

---

## Part 5 Rebuild — Work Order 21 (V2.2 Ground War, Custom Look Bible & Street Craft)

### Look Bible (z26 — Ajmer Road & Science Park West)
- **Corridor Asphalt & Concrete**: Weathered dark-grey Jaipur bitumen (`#34373c`–`#484a4e`, high roughness) with thermoplastic white/yellow lane dashes and red-grey interlocking footpath pavers (`handmade_p5w21.paving.*`, 62 custom recipes total across V1 + V2 including `asphalt_short_{5m,7m,14m}`, `sidewalk_paver_10m.{a..f}`, `urban_apron_8m.{a..f}`, and `plaza_totem_sign.a`), eliminating bare-dirt defaults across all 15 chunks.
- **Slope-Clean Hill Strategy (V2.2)**: On steep hills (such as the `c3_15`/`c4_15` ridge where elevation delta exceeds `0.24 m` per slab), rigid flat asphalt plates caused stepping-stone clipping artifacts in V1. V2.2 removed 7,604 clipping flat asphalt plates and 1,640 steep-slope aprons on slopes `> 0.24 m`, seated 628 flat slabs with varied degree orientations, and clamped 634 paving elevations inside `qa_zones.py` G3b `[hf.height + 0.015, hf.height + 0.24]` bounds so hills render smoothly with baked terrain asphalt, yellow/white lane markings, and brick retaining walls.
- **Civic & Temple Stone**: Cool Kota limestone slabs (`#7c8486`) with pink sandstone borders around Science Park West Planetarium (`c2_14`) and warm Jaipur pink sandstone (`#c98a78`) retaining walls, kerbs, and compound walls around Bassi ke Baag Balaji Mandir (`c2_16`), Kanvar Kanan Park (`c3_14`), and the eastern `c4_15` ridge.
- **Night Emissives**: Warm sodium-amber street light pools (`handmade_p5w21.light.street_pool_warm.a`), bazaar shopfront glowing fascias (`handmade_p5w21.light.shopfront_fascia_6m.a`), dhaba string-light runs (`handmade_p5w21.light.dhaba_string_lights_8m.a`), illuminated civic totem signs (`handmade_p5w21.civic.plaza_totem_sign.a`), and residential window glow panels along Ajmer Road (`c0_14`), SJS Highway (`c1_14`/`c2_15`/`c3_15`), Science Park (`c2_14`), Kanvar Kanan Park (`c3_14`), Balaji Mandir (`c2_16`), and Ram Mandir Bazaar (`c4_14`/`c3_16`).
- **Vehicles & In-Situ Props**: Rebuilt all **185** `vehicles` catalog recipes with 12 bespoke 128×128 PBR textures (`qa_objects.py --category vehicles` PASS 0 errors, 0 warnings — authentic Indian auto-rickshaws, scooters, motorcycles, e-rickshaws, tempos, trucks, JCTSL buses, cycle-rickshaws, kulfi carts), plus 10 in-situ street ensembles (`p4d01..p4d10`) featuring `kitchen_bath`, `micro_details`, and `market` props.

### Ground War & QA Summary (V2.2)
- **Road slabs**: `4,942 / 4,944 (99.96%)` bad -> **`0 / 828 (0.00%)` bad** (exact `jw-height::grade()` math; range `[-0.008, +0.176]`).
- **Rooted placements**: `176 / 6,301 (2.79%)` bad -> **`36 / 6,366 (0.57%)` bad** (`0` buried, range `[-0.116, +0.411]`).
- **`qa_zones.py --zone z26`**: `1,440` G3a errors -> **0 errors**, 0 warnings (`16,890` placements, `409` distinct refs, `100.0%` building coverage, `100%` road coverage across all 15 chunks).
- **`zone.json`**: Added `groundOverrides` across all 15 chunks banning dirt-as-default (asphalt/concrete/pavers/grass/sandstone per chunk character).
- **`z_vibes` inside z26**: Curated (`97` kept snapped to exact terrain, `6` out-of-place dust devils/lake egrets removed from paved civic chunks `c1_14`/`c2_14`).

### V2.5 Opaque Ground-Square Elimination & Final Ground Verification
- **Removed 72 `handmade_p5w21.light.street_pool_warm.a` placements (`fix_v2_5_pools.py`):** Native vision on `s18_c4_15_east_arterial` revealed opaque ground squares rendering as grey-tan diagonal triangles in day/golden and flat bright yellow squares on slopes at night. Removing all 72 across 12 chunks left night scenes lit cleanly by engine streetlamps, glowing shopfront fascias, dhaba string lights, and lit residential windows.
- **V2.5 Final Counts:** **16,880** placements across 15 chunks (`0` errors, `0` warnings in `qa_zones.py --zone z26`; `100.0%` building coverage `2,919/2,919`; `100%` road coverage); **`0 / 828 (0.00%)` bad road slabs** (`[-0.008, +0.176] m`); **`36 / 6,383 (0.56%)` bad rooted (`0` buried)**; all 10 `p4d01..p4d10` in-situ debt closeups verified PASS.
