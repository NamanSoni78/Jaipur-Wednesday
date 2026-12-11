# Zone Z26 Rework Dossier — Ajmer Road & Science Park

> **Zone ID:** `z26` | **Rect:** `[0, 14, 4, 16]` (`x ∈ [-4000, -2000]`, `z ∈ [1600, 2800]`, 15 chunks × 400 m)  
> **Rework Branch:** `part2/z26-rework` (upgrading V0.19.0 merged baseline from 5/10 to exemplar 9/10 standard)  
> **Placements:** **22,620** (up from 8,005) | **Distinct Catalog Refs:** **2,048** (up from 153) | **Building Coverage:** **2,919 / 2,919 (100.0%)** | **New Street-Life:** **7,116** (up from 538) | **4-Lane Divided Arterial Segments:** **255** (up from 0)

---

## 1. Rework Mandate & Delta vs. V0.19 Baseline

The V0.19 fleet review (`fleet/reports/PART2-INTEGRATION-V019.md`) scored the initial `z26` submission **5/10** on three concrete structural defects while praising its two hero landmarks (**बस्सी के बाग वाले बालाजी** in `c2_16` and **Kanvar Kanan Park** in `c3_14`). Every defect has been systematically rebuilt without erasing the approved hero setpieces:

| Metric | V0.19 Baseline (5/10) | V0.20 Rework (`part2/z26-rework`) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 8,005 | **22,620** | +14,615 (+182.6%) |
| Distinct catalog refs | 153 | **2,048** | +1,895 (+1,238.6%) |
| 4-lane divided arterial segments (`roads.seg.4l_*`) | 0 | **255** | +255 (all 65 `cl=2` arterials re-laned) |
| Distinct road refs | 12 (41% `1l_5m_plain`) | **41** (max ref 14.9%) | Mono-culture eliminated |
| Overhead highway gantries & highmasts | 0 / 0 | **13 gantries / 12 highmasts** | New highway skyline |
| Building placements (`src: b*`) | 2,919 (1 part/bldg, 11 archetypes) | **11,056** (2,919/2,919 covered; 3,759 upper stacks; 2,601 rooftop crowns; 1,777 facade accents) | +8,137 architectural parts |
| New street-life placements (`src: new`) | 538 | **7,116** | +6,578 (+1,222.7%) |
| QA Gates (`qa_zones.py --zone z26`) | 0 errors | **0 errors, 2 minor G4 warnings** | PASS |

---

## 2. Arterial Re-Laning Architecture (NH-48 / Sawai Jai Singh Highway & Feeders)

Every `cl=2 (w=14.0 m)` arterial polyline across Z26 was promoted from narrow 1–2 lane strips to genuine **4-lane divided highway modules** (`roads.seg.4l_14m_10m_median`, `4l_14m_10m_median_bw`, `4l_14m_10m_median_planter`, `4l_14m_10m_median_gap`, `4l_14m_10m_bus_bay`, `4l_14m_10m_zebra`, `4l_14m_10m_patched`, `4l_14m_10m_tire_worn`, `4l_14m_5m_median`, `4l_14m_5m_undivided`), backed by parallel service lanes (`roads.seg.service_5m_*`) and framed by **13 overhead directional gantries** (`signage.reg.traffic.gantry.a`), **12 highmast junction towers** (`lights.post.highmast.*`), twin highway LED/warm poles, NH/SH milestones, unipole hoardings, and JCTSL bus shelters.

Where OSM encodes a divided highway as twin parallel carriageways 10–13 m apart (notably along Sawai Jai Singh Highway in `c3_15` and `c4_15` and Ram Mandir Road in `c3_16`), the primary carriageway claims full 15.3 m 4-lane divided modules while the tight inner parallel track steps cleanly to `roads.seg.2l_7m_*` / `service_5m_*` without AABB collision (`0` G3a overlaps). Across all 4,448 road modules, 41 distinct road refs are deployed; `roads.seg.1l_5m_plain` dropped from 41% to under 3%.

---

## 3. Hero Landmarks (Preserved & Enriched)

### बस्सी के बाग वाले बालाजी (`c2_16`, world `-3146.9, 52.06, 2743.2`)
Preserved the approved Nagara temple setpiece (`heritage.temple.shikhara.grand.a`, stepped sandstone `jagati.steps.a`, saffron-pennant `dhwaja.stambha.a`, carved `deep.stambh.a`, Jaipur sandstone `tulsi.jaipur_sandstone_hero`) and enriched the approach forecourt with a marigold garland & prasad stall, flower pushcart, metal devotee footwear rack, community handpump, parked Activa/commuter motorcycles, and a sandstone chhatri heritage lamp for evening aarti glow.

### Kanvar Kanan Park (`c3_14`, world `-2487.9, 62.02, 1902.1`)
Preserved the approved central sandstone baradari pavilion (`heritage.chhatri.baradari.a`), iron and wooden garden pergola arbors, cast-iron benches, and lawn planting along Bhaskar Marg and Sindhi Colony, and added an evening kulfi/ice-cream tricycle at the south gate, a morning-walker kulhad chai stall on the Bhaskar Marg edge, triple-globe heritage park lamps, a magenta bougainvillea arch trellis, and resident scooters outside the walking loop.

### Jaipur Metro Orange Line (u/c) Viaduct (`c0_14 rd12`, `-4000.0, 1665.04 → -3787.19, 1600.0`)
Preserved all RCC viaduct median piers along the 28 m span rhythm and re-laned the adjacent **Jhotwara Road flyover**, **Sikar Road**, and **Nirwan Marg** approaches to 4-lane divided modules (`28` 4-lane segments in `c0_14`) with highmast lighting and overhead gantries so the elevated transit piers read convincingly against a true highway corridor.

---

## 4. Per-Chunk Street Character & Authoring Dossier

| Chunk | Total | Buildings (Parts) | Roads (4-Lane) | New Street-Life | Distinct Refs |
| --- | ---: | --- | --- | ---: | ---: |
| `c0_14` | 511 | 47/47 (182) | 149 (28 4L) | 180 | 342 |
| `c0_15` | 596 | 43/43 (172) | 162 (0) | 262 | 364 |
| `c0_16` | 450 | 59/59 (212) | 81 (0) | 157 | 332 |
| `c1_14` | 1,024 | 60/60 (231) | 318 (0) | 475 | 516 |
| `c1_15` | 1,127 | 82/82 (276) | 296 (0) | 555 | 564 |
| `c1_16` | 1,684 | 215/215 (742) | 332 (0) | 610 | 774 |
| `c2_14` | 1,147 | 154/154 (584) | 227 (43 4L) | 336 | 625 |
| `c2_15` | 1,492 | 215/215 (833) | 259 (41 4L) | 400 | 764 |
| `c2_16` | 1,181 | 166/166 (636) | 185 (0) | 360 | 635 |
| `c3_14` | 2,771 | 393/393 (1,530) | 420 (0) | 821 | 1,039 |
| `c3_15` | 1,736 | 259/259 (1,003) | 322 (48 4L) | 411 | 839 |
| `c3_16` | 1,909 | 222/222 (874) | 429 (45 4L) | 606 | 840 |
| `c4_14` | 2,549 | 389/389 (1,536) | 373 (0) | 640 | 997 |
| `c4_15` | 2,155 | 280/280 (1,069) | 444 (41 4L) | 642 | 918 |
| `c4_16` | 2,288 | 335/335 (1,176) | 451 (9 4L) | 661 | 907 |

### `c0_14` — Jhotwara Flyover, Sikar Road & Metro Orange Line Approach
The northwest gateway of Z26 where **Jhotwara Road flyover**, **Sikar Road**, **Nirwan Marg**, and **Ambabadi Road** converge beneath the under-construction **Jaipur Metro Orange Line** viaduct piers. Commercial auto-repair workshops, marble/granite display yards, and marriage-garden frontages line the outer service margins, paired with overhead directional gantries, twin highway LED poles, parked Tata Ace pickups, trucks, and JCTSL bus bays.

### `c0_15` — Ajmer Road West Workshops & Marriage-Garden Belt
Transitional industrial-commercial belt west of Gayatri Nagar featuring low-slung motor workshops, spare-parts godowns, and festive marriage-garden entry arches along unpaved-shoulder service feeders. Ground facades lean heavily on weathered precast RCC, raw cement block, and painted brick walls topped with rooftop water tanks and sheet-metal parapets; roadsides carry parked commercial vehicles, neem/khejri shade, and chai benches.

### `c0_16` — Gayatri Nagar West Outer Plots
Semi-urban southwest edge of Z26 bordering `z28` (Bhankrota/Jaipur Junction South). Independent 1–2 floor plotted houses with front compound gates, rooftop Sintex tanks, solar heaters, and bamboo/terracotta planters sit along gravel-shoulder colony lanes lit by weathered cobra and solar streetlamps.

### `c1_14` — Shastri Nagar West & Science Park Perimeter
Mid-century Rajasthan Housing Board quarters and institutional boundary walls approaching Science Park (`z18` north). Tree-lined residential lanes feature gulmohar and amaltas canopy, cast-iron corner benches, potted doorways, parked scooters and hatchbacks, and 2-storey stacked plastered residences with steel balconies and rooftop DTH dishes.

### `c1_15` — Gayatri Nagar North & Service Workshop Lanes
Active mixed-use colony linking the west workshop corridor to Waterworks Road. Ground-floor scooter-repair shutters, hardware counters, and kirana awnings sit below 2nd-floor residential stacks, framed by parked motorcycles, e-rickshaws, JVVNL distribution poles, and neighborhood handpumps.

### `c1_16` — Gayatri Nagar Central & Balaji Temple Approach
High-density plotted housing grid feeding eastward toward **Bassi ke Baag wale Balaji**. Narrow walled and service lanes bustle with neighborhood vegetable rehris, dairy kiosks, tailoring awnings, parked Activas, tulsi planters, and 2–3 storey stacked houses with parapet railings and clotheslines.

### `c2_14` — Waterworks Road 4-Lane Corridor & Science Park South
Anchored by the newly re-laned **Waterworks Road** 4-lane divided spine (`43` 4-lane segments) running south from Dravyavati Bird Park & Science Park (`z18`). PHED-style utility compounds, coaching hostels, and residential plots line the corridor alongside overhead gantries, highmast poles, JVVNL plinth transformers, avenue neem/ashoka trees, and commuter bus shelters.

### `c2_15` — Sawai Jai Singh Highway & Ram Mandir Crossing
One of Z26's busiest commercial crossroads where **Sawai Jai Singh Highway**, **Waterworks Road**, **Ram Mandir Road**, and **Bhaskar Marg** interlock. Re-laned with `41` 4-lane divided modules including median planters, bus bays, and zebra crossings; flanked by multi-bay glass/plaster showrooms, tyre shops, unipole hoardings, auto stands, fruit carts, and parked JCTSL buses.

### `c2_16` — Bassi ke Baag Balaji Precinct & Gayatri Nagar East
Home to hero landmark **बस्सी के बाग वाले बालाजी** (`-3146.9, 2743.2`). Traditional sandstone-accented residences and pilgrim-facing shops surround the temple courtyard, enriched with garland stalls, flower pushcarts, footwear racks, devotees' two-wheelers, peepal/neem shade, and warm heritage chhatri lamps.

### `c3_14` — Kanvar Kanan Park, Sindhi Colony & Indra Colony
Z26's densest and greenest residential precinct, centered on hero landmark **Kanvar Kanan Park** (`-2487.9, 1902.1`) and stitched through **Bhaskar Marg** and **Indra Colony**. 393 bungalows and colony houses are built as 1,530 multi-part assemblies with sandstone jalis, balconies, rooftop solar/tanks, heritage park globe lamps, bougainvillea arbors, morning chai stalls, and evening kulfi carts.

### `c3_15` — Sawai Jai Singh Highway Commercial Spine & Bani Park West
Z26's flagship 4-lane arterial showcase (`48` 4-lane divided modules along **Sawai Jai Singh Highway** and **Ram Mandir Road**, backed by **Bhaskar Marg**). Overhead traffic gantries, highmast floodlights, twin highway LED poles, and commercial rooftop hoardings frame 3-storey showrooms and Bani Park west kothis behind.

### `c3_16` — Ram Mandir Bazaar, Durga Marg & Kaushalya-Sumitra Paths
Commercial-to-residential gradient where 4-lane **Ram Mandir Road** (`45` 4-lane segments) feeds into the lively **Durga Marg**, **Kaushalya Path**, and **Sumitra Path** neighborhood grid. Shopfront awnings, bhajiya/bangle/book stalls, ATM booths, parked autos and scooters, and 2–3 storey mixed-use facades give the bazaar corridor authentic Jaipur street rhythm.

### `c4_14` — Bani Park North (Kali Das Marg, Ghiya Marg & Madho Singh Road)
Heritage kothi quarter along **Kali Das Marg**, **Bhaskar Marg**, **Ghiya Marg**, **Madho Singh Road**, and **Kush Path** bordering `z19` (Civil Lines). Generous sandstone and cream-plaster bungalows carry stacked upper balconies, jharokha accents, compound gates, gulmohar avenues, heritage lamps, and quiet curbside cars and Activas.

### `c4_15` — Bani Park Central (Sawai Jai Singh Highway, Meera, Tulsi & Basant Margs)
Seamless transition from the 4-lane **Sawai Jai Singh Highway** (`41` 4-lane segments with bus bays and twin highway lamps) into Bani Park's shaded interior grid (**Kali Das Marg**, **Bihari Marg**, **Meera Marg**, **Tulsi Marg**, **Basant Marg**), stitching directly eastward into `z27` (Ganga Jamuna & C-Scheme South).

### `c4_16` — Bani Park South (Durga, Kabir, Devi & Kailash Margs)
Dense southeast corner connecting **Sawai Jai Singh Highway** with **Durga Marg**, **Kabir Marg**, **Bihari Marg**, **Devi Marg**, and **Kailash Marg** (including full coverage of compound-wall footprints `b311..b334`). Rich bazaar frontage, parked auto-rickshaws and two-wheelers, potted doorways, and multi-storey family residences stitch into `z27`, `z28`, and `z29`.

---

## 5. Neighbor Zone Road Stitching (SPEC §8)

- **North → `z18` (Science Park & Railway North Yards, `j=13`):** 4-lane Sikar Road & Jhotwara flyover (`c0_14`), Waterworks Road (`c2_14`), and Kali Das/Ghiya Marg feeders (`c4_14`) terminate flush at `z = 1600 m`.
- **Northeast → `z19` (Civil Lines & Sindhi Camp Approach):** Bhaskar Marg and Madho Singh Road in `c4_14` align cleanly at `(-2000, 1600)` with `z19` Civil Lines avenues.
- **East → `z27` (Ganga Jamuna & C-Scheme South, `i=5`):** Sawai Jai Singh Highway (`c4_15`/`c4_16`), Durga Marg, Kabir Marg, and Kali Das Marg meet `x = -2000 m` at 100% G4 continuity.
- **South → `z28` (Jaipur Junction South & Bhankrota, `j=17`) & Southeast → `z29` (Sanganer):** Gayatri Nagar West feeders (`c0_16`, `c1_16`), Balaji precinct lanes (`c2_16`), Ram Mandir Road (`c3_16`), and Kailash Marg (`c4_16`) stitch cleanly to `z = 2800 m`.

---

## 6. Honest Weaknesses & Trade-Offs

1. **Dual-carriageway parallel OSM overlaps:** On tight split-carriageway sections of Sawai Jai Singh Highway (`c3_15`, `c4_15`), two OSM centerlines run ~11 m apart while `roads.seg.4l_14m_*` is 15.3 m wide. To guarantee zero G3a AABB overlaps, one carriageway receives the full 4-lane divided module while the tight parallel spline steps down to 2-lane/service modules. Two isolated junction samples (`c2_14` at `-2873.6, 1978.6`, 8.2 m; `c3_15` at `-2781.1, 2327.6`, 9.4 m) remain as minor G4 warnings (99.8%+ overall zone road coverage, 0 errors).
2. **Modular wall facades vs. bespoke volumetric buildings:** Because the catalog's architectural assets are modular wall/facade/balcony/rooftop kits rather than full enclosed 4-wall mesh buildings, every plot is represented as a street-facing multi-storey facade + stacked upper floor(s) + rooftop crown + ground accent rather than a sealed 3D box. From street level this reads with strong vertical rhythm and Jaipur skyline texture, while from high aerial angles some deep plots show open rear yards.
3. **Catalog-wide diversity vs. hand-tuned interiors:** All 22,620 placements prioritize exterior streetscape, arterial infrastructure, and foreground pedestrian/vehicle life; full interior room dressing inside private residences was intentionally omitted outside street-facing shopfronts and temple/park setpieces to keep triangle budgets smooth across 15 chunks.
