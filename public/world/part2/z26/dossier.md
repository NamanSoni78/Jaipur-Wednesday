# Zone Z26 Rework Dossier — Ajmer Road & Science Park

> **Zone ID:** `z26` | **Rect:** `[0, 14, 4, 16]` (`x ∈ [-4000, -2000]`, `z ∈ [1600, 2800]`, 15 chunks × 400 m)  
> **Rework Branch:** `part2/z26-rework` (upgrading V0.19.0 merged baseline from 5/10 to exemplar 9/10 GTA-6 standard)  
> **Placements:** **41,621** (up from 8,005; exceeds `z19`'s 39,612 & `z27`'s 34,977) | **Curated Catalog Refs:** **577** (max **441/chunk**, safely below WebGL `GEO_CACHE_MAX = 512`) | **Building Coverage:** **2,919 / 2,919 (100.0%)** as true 3D 4-wall volumes (**25,843 parts**, 8.85/bldg) | **New Street-Life:** **8,946** (up from 538) | **4-Lane Divided Arterial Segments:** **199** (up from 0)

## 1. Rework Mandate & Delta vs. V0.19 Baseline

The V0.19 fleet review (`fleet/reports/PART2-INTEGRATION-V019.md`) scored the initial `z26` submission **5/10** on three concrete structural defects while praising its two hero landmarks (**बस्सी के बाग वाले बालाजी** in `c2_16` and **Kanvar Kanan Park** in `c3_14`). After our initial rework pass was also rejected as visually thin (flat single-wall facades + 2,048 uncurated refs that thrashed `GEO_CACHE_MAX = 512`), we rebuilt Z26 from the ground up to match exemplar `z19` (`9/10`) with **true 3D 4-wall volumetric buildings**, **curated district palettes (< 512 refs/chunk)**, **tightened 4-lane highway continuity**, and **live 3D WebGL visual verification** (`B0 Rf0`, 108.8K–819.9K tris):

| Metric | V0.19 Baseline (5/10) | V0.20 GTA-6 Rework (`part2/z26-rework`) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 8,005 | **41,621** | +33,616 (+419.9%) |
| Curated catalog refs (zone / max chunk) | 153 / 82 | **577 / 441** (`< GEO_CACHE_MAX 512`) | Cohesive district palettes, zero WebGL cache thrash |
| 4-lane divided arterial segments (`roads.seg.4l_*`) | 0 | **199** (tightened diagonal continuity) | +199 across all `cl=2` arterials |
| Distinct road refs | 12 (41% `1l_5m_plain`) | **40** (mono-culture eliminated) | Full Jaipur road hierarchy |
| Overhead gantries / highmasts / transit shelters | 0 / 0 / 0 | **14 / 6 / 23** | Full highway skyline & transit bays |
| Building placements (`src: b*`) | 2,919 (1 part/bldg, 11 archetypes) | **25,843** (2,919/2,919 covered: 5,678 side return walls, 2,489 rear walls, 7,757 upper stacks & side windows, 2,803 rooftop crowns, 4,197 gates/pillars/awnings) | +22,924 true 3D volumetric parts (8.85/bldg) |
| New street-life placements (`src: new`) | 538 | **8,946** (1,950 vehicles, 1,080 lamps, 797 bazaar stalls, 753 trees, 203 power, 69 signage, 3,924 kerbside life, 127 hero setpiece parts) | +8,408 (+1,562.8%) |
| QA Gates (`qa_zones.py --zone z26`) | 0 errors | **0 errors** (G0–G6 PASS) | PASS |

## 2. True 3D 4-Wall Volumetric Architecture & Cohesive District Palettes

Inspecting exemplar `z19` (`c6_12.json`) and our own live WebGL captures proved that 1-wall facades look paper-thin from any oblique angle and that spraying 2,000+ random catalog refs thrashes the engine's `GEO_CACHE_MAX = 512` geometry cache in `part2Loader.ts`. In this rebuild:

- **Full 3D 4-wall enclosure on every building (`25,843` parts across `2,919` footprints):** Each plot receives a district-matched front facade wall, **two perpendicular 3D side return walls** (`5,678` total), a **rear enclosure wall** (`2,489` total on deep plots), **stacked upper-floor facades + side-elevation windows/jaalis** (`7,757` total), a **rooftop crown** (`2,803` water tanks, solar heaters, parapet railings, pergolas, hoardings), and **street-facing thresholds** (`4,197` compound driveway gates, twin stone gate pillars, and commercial shopfront awnings).
- **Curated district palettes (`577` refs zone-wide, max `441/chunk`):** Every sub-district draws from a disciplined Jaipur material vocabulary—sandstone & cream-plaster kothis in Bani Park (`c4_14`–`c4_16`), residential balconies & bougainvillea courtyards in Sindhi/Indra Colony (`c3_14`), commercial showrooms & bazaar awnings on Sawai Jai Singh Highway & Ram Mandir Road (`c2_15`, `c3_15`, `c3_16`), traditional sandstone/ochre pilgrim frontage around Balaji Mandir (`c2_16`), and weathered RCC workshops/marriage-garden walls along Sikar/Ajmer Road West (`c0_14`–`c1_16`).

## 3. Arterial Re-Laning Architecture (NH-48 / Sawai Jai Singh Highway & Feeders)

Every `cl=2 (w=14.0 m)` arterial polyline across Z26 was promoted from narrow 1–2 lane strips to **4-lane divided highway modules** (`roads.seg.4l_14m_10m_median`, `4l_14m_10m_median_bw`, `4l_14m_10m_median_planter`, `4l_14m_10m_median_gap`, `4l_14m_10m_bus_bay`, `4l_14m_10m_zebra`, `4l_14m_10m_patched`, `4l_14m_10m_tire_worn`, `4l_14m_5m_median`, `4l_14m_5m_undivided`), tightened for diagonal continuity along Sawai Jai Singh Highway and Waterworks Road, backed by parallel service lanes (`roads.seg.service_5m_*`), and framed by **14 overhead directional gantries**, **6 highmast junction towers**, **1,080 streetlamps**, **23 JCTSL bus shelters**, and **69 signage/milestone props**. Across **6,832** road modules, **40 distinct road refs** are deployed with zero G3a overlap errors.

## 4. Hero Landmarks (Preserved & Enriched — 127 Dedicated Setpiece Parts)

### बस्सी के बाग वाले बालाजी (`c2_16`, world `-3146.9, 52.06, 2743.2`)
Preserved the approved Nagara temple setpiece (`heritage.temple.shikhara.grand.a`, stepped sandstone `jagati.steps.a`, saffron-pennant `dhwaja.stambha.a`, carved `deep.stambh.a`, Jaipur sandstone `tulsi.jaipur_sandstone_hero`) and enriched the approach forecourt with a pink sandstone torana entry arch, marigold garland & prasad stalls, flower pushcart, courtyard perimeter walls, devotee footwear rack, community handpump, amaltas/peepal shade, parked two-wheelers, and twin sandstone chhatri heritage lamps for evening aarti glow (visually verified at 108.8K tris in `04_balaji_mandir_day.png`).

### Kanvar Kanan Park (`c3_14`, world `-2487.9, 62.02, 1902.1`)
Preserved the approved central pink sandstone baradari pavilion with checkered marble floor (`heritage.chhatri.baradari.a`), garden pergolas, cast-iron benches, and lawn planting along Bhaskar Marg and Sindhi Colony, and enriched it with Kota walkway slabs, triple-globe heritage park lamps, magenta bougainvillea arbors, flowerbeds, a morning-walker kulhad chai stall, an evening kulfi tricycle, and curbside vehicles (visually verified unobstructed at 819.9K tris in `07_kanvar_kanan_park_day.png`).

### Jaipur Metro Orange Line (u/c) Viaduct & Sikar/Marriage-Garden Gateway (`c0_14 rd12`, `-4000.0, 1665.04 → -3787.19, 1600.0`)
Preserved all RCC viaduct median piers along the 28 m span rhythm and re-laned the adjacent **Jhotwara Road flyover**, **Sikar Road**, and **Nirwan Marg** approaches to 4-lane divided modules (`26` 4-lane segments in `c0_14`) with highmast towers, overhead gantries, and marriage-garden gateway arches.

## 5. Per-Chunk Street Character & Authoring Dossier

| Chunk | Total | Buildings (3D Parts) | Roads (4-Lane) | New Street-Life | Curated Refs |
| --- | ---: | --- | --- | ---: | ---: |
| `c0_14` | 894 | 47/47 (407) | 254 (26 4L) | 233 | 296 |
| `c0_15` | 1,029 | 43/43 (402) | 270 (0) | 357 | 294 |
| `c0_16` | 888 | 59/59 (513) | 149 (0) | 226 | 284 |
| `c1_14` | 1,403 | 60/60 (500) | 406 (0) | 497 | 306 |
| `c1_15` | 1,842 | 82/82 (713) | 442 (0) | 687 | 339 |
| `c1_16` | 3,234 | 215/215 (1,877) | 538 (0) | 819 | 357 |
| `c2_14` | 2,240 | 154/154 (1,369) | 376 (33 4L) | 495 | 394 |
| `c2_15` | 2,746 | 215/215 (1,839) | 397 (38 4L) | 510 | 377 |
| `c2_16` | 2,196 | 166/166 (1,533) | 252 (0) | 411 | 364 |
| `c3_14` | 5,363 | 393/393 (3,732) | 632 (0) | 999 | 390 |
| `c3_15` | 3,514 | 259/259 (2,365) | 549 (34 4L) | 600 | 441 |
| `c3_16` | 3,282 | 222/222 (1,807) | 705 (32 4L) | 770 | 406 |
| `c4_14` | 5,021 | 389/389 (3,692) | 556 (0) | 773 | 382 |
| `c4_15` | 4,112 | 280/280 (2,537) | 702 (32 4L) | 873 | 420 |
| `c4_16` | 3,857 | 335/335 (2,557) | 604 (4 4L) | 696 | 394 |

### `c0_14` — Jhotwara Flyover, Sikar Road & Metro Orange Line Approach
Northwest gateway where **Jhotwara Road flyover**, **Sikar Road**, **Nirwan Marg**, and **Ambabadi Road** converge beneath the under-construction **Jaipur Metro Orange Line** viaduct piers. Commercial auto-repair workshops, marble/granite display yards, and marriage-garden arches line the service margins (`47/47` buildings as `407` 3D parts), paired with `26` 4-lane highway segments, overhead gantries, twin highway LED poles, parked trucks/pickups, and JCTSL bus bays.

### `c0_15` — Ajmer Road West Workshops & Marriage-Garden Belt
Transitional industrial-commercial belt west of Gayatri Nagar (`43/43` buildings as `402` 3D parts) featuring low-slung motor workshops, spare-parts godowns, and festive marriage-garden frontages along gravel-shoulder service feeders. Enclosed 4-wall cement-block and weathered plaster volumes carry rooftop water tanks, sheet-metal parapets, parked commercial vehicles, neem/khejri shade, and chai benches.

### `c0_16` — Gayatri Nagar West Outer Plots
Semi-urban southwest edge bordering `z28` (`59/59` buildings as `513` 3D parts). Independent 1–2 floor plotted houses with 4-wall enclosures, twin gate pillars, front compound gates, rooftop Sintex tanks, solar heaters, and terracotta planters line colony lanes lit by cobra and solar streetlamps.

### `c1_14` — Shastri Nagar West & Science Park Perimeter
Mid-century Rajasthan Housing Board quarters and institutional compounds approaching Science Park (`z18` north; `60/60` buildings as `500` 3D parts). Tree-lined residential lanes feature gulmohar and amaltas canopy, cast-iron benches, potted doorways, parked scooters and hatchbacks, and 2-storey 4-wall residences with steel balconies and rooftop DTH dishes.

### `c1_15` — Gayatri Nagar North & Service Workshop Lanes
Active mixed-use colony (`82/82` buildings as `713` 3D parts) linking the west workshop corridor to Waterworks Road. Ground-floor scooter-repair shutters, hardware counters, and kirana awnings sit below 2nd-floor residential stacks, framed by parked motorcycles, e-rickshaws, JVVNL distribution poles, and neighborhood handpumps.

### `c1_16` — Gayatri Nagar Central & Balaji Temple Approach
High-density plotted housing grid (`215/215` buildings as `1,877` 3D parts) feeding eastward toward **Bassi ke Baag wale Balaji**. Narrow walled and service lanes bustle with neighborhood vegetable rehris, dairy kiosks, tailoring awnings, parked Activas, tulsi planters, and 2–3 storey 4-wall houses with parapet railings.

### `c2_14` — Waterworks Road 4-Lane Corridor & Science Park South
Anchored by the re-laned **Waterworks Road** 4-lane divided spine (`33` 4-lane segments) running south from Dravyavati Bird Park & Science Park (`z18`). PHED-style utility compounds, coaching hostels, and residential plots (`154/154` buildings as `1,369` 3D parts) line the corridor alongside overhead gantries, highmast poles, JVVNL plinth transformers, avenue neem/ashoka trees, and commuter bus shelters.

### `c2_15` — Sawai Jai Singh Highway & Ram Mandir Crossing
One of Z26's busiest commercial crossroads (`215/215` buildings as `1,839` 3D parts) where **Sawai Jai Singh Highway**, **Waterworks Road**, **Ram Mandir Road**, and **Bhaskar Marg** interlock. Re-laned with `38` 4-lane divided modules including median planters, bus bays, and zebra crossings; flanked by multi-bay glass/plaster showrooms, tyre shops, unipole hoardings, auto stands, fruit carts, and parked buses.

### `c2_16` — Bassi ke Baag Balaji Precinct & Gayatri Nagar East
Home to hero landmark **बस्सी के बाग वाले बालाजी** (`-3146.9, 2743.2`). Traditional sandstone-accented 4-wall residences and pilgrim-facing shops (`166/166` buildings as `1,533` 3D parts) surround the temple courtyard, enriched with torana gateway, garland stalls, flower pushcarts, footwear racks, devotees' two-wheelers, peepal/neem shade, and warm heritage chhatri lamps.

### `c3_14` — Kanvar Kanan Park, Sindhi Colony & Indra Colony
Z26's densest and greenest residential precinct (`5,363` placements; `393/393` buildings as `3,732` 3D parts), centered on hero landmark **Kanvar Kanan Park** (`-2487.9, 1902.1`) and stitched through **Bhaskar Marg** and **Indra Colony**. Four-wall bungalows and colony houses carry sandstone jaalis, balconies, compound gates, rooftop solar/tanks, heritage park globe lamps, bougainvillea arbors, morning chai stalls, and evening kulfi carts.

### `c3_15` — Sawai Jai Singh Highway Commercial Spine & Bani Park West
Z26's flagship 4-lane arterial showcase (`34` 4-lane divided modules along **Sawai Jai Singh Highway** and **Ram Mandir Road**, backed by **Bhaskar Marg**; `259/259` buildings as `2,365` 3D parts). Overhead traffic gantries, highmast floodlights, twin highway LED poles, water tankers, SUVs, and commercial rooftop hoardings frame 3-storey 4-wall showrooms and Bani Park west kothis behind.

### `c3_16` — Ram Mandir Bazaar, Durga Marg & Kaushalya-Sumitra Paths
Commercial-to-residential gradient (`222/222` buildings as `1,807` 3D parts) where 4-lane **Ram Mandir Road** (`32` 4-lane segments) feeds into the lively **Durga Marg**, **Kaushalya Path**, and **Sumitra Path** neighborhood grid. Shopfront awnings, red kiosks, bhajiya/bangle/book stalls, ATM booths, parked autos/trucks/scooters, and 2–3 storey mixed-use 4-wall facades give the bazaar corridor authentic Jaipur street rhythm.

### `c4_14` — Bani Park North (Kali Das Marg, Ghiya Marg & Madho Singh Road)
Heritage kothi quarter (`5,021` placements; `389/389` buildings as `3,692` 3D parts) along **Kali Das Marg**, **Bhaskar Marg**, **Ghiya Marg**, **Madho Singh Road**, and **Kush Path** bordering `z19` (Civil Lines). Generous sandstone and cream-plaster 4-wall bungalows carry twin gate pillars, compound gates, stacked upper balconies, jharokha accents, gulmohar avenues, heritage lamps, and quiet curbside cars and Activas.

### `c4_15` — Bani Park Central (Sawai Jai Singh Highway, Meera, Tulsi & Basant Margs)
Seamless transition (`4,112` placements; `280/280` buildings as `2,537` 3D parts) from the 4-lane **Sawai Jai Singh Highway** (`32` 4-lane segments with bus bays and twin highway lamps) into Bani Park's shaded interior grid (**Kali Das Marg**, **Bihari Marg**, **Meera Marg**, **Tulsi Marg**, **Basant Marg**), stitching directly eastward into `z27` (Ganga Jamuna & C-Scheme South).

### `c4_16` — Bani Park South (Durga, Kabir, Devi & Kailash Margs)
Dense southeast corner (`3,857` placements; `335/335` buildings as `2,557` 3D parts) connecting **Sawai Jai Singh Highway** (`4` 4-lane segments) with **Durga Marg**, **Kabir Marg**, **Bihari Marg**, **Devi Marg**, and **Kailash Marg** (including full coverage of compound-wall footprints `b311..b334`). Rich bazaar frontage, parked auto-rickshaws and two-wheelers, potted doorways, and multi-storey 4-wall residences stitch into `z27`, `z28`, and `z29`.

## 6. Neighbor Zone Road Stitching (SPEC §8)

- **North → `z18` (Science Park & Railway North Yards, `j=13`):** 4-lane Sikar Road & Jhotwara flyover (`c0_14`), Waterworks Road (`c2_14`), and Kali Das/Ghiya Marg feeders (`c4_14`) terminate flush at `z = 1600 m`.
- **Northeast → `z19` (Civil Lines & Sindhi Camp Approach):** Bhaskar Marg and Madho Singh Road in `c4_14` align cleanly at `(-2000, 1600)` with `z19` Civil Lines avenues.
- **East → `z27` (Ganga Jamuna & C-Scheme South, `i=5`):** Sawai Jai Singh Highway (`c4_15`/`c4_16`), Durga Marg, Kabir Marg, and Kali Das Marg meet `x = -2000 m` cleanly.
- **South → `z28` (Jaipur Junction South & Bhankrota, `j=17`) & Southeast → `z29` (Sanganer):** Gayatri Nagar West feeders (`c0_16`, `c1_16`), Balaji precinct lanes (`c2_16`), Ram Mandir Road (`c3_16`), and Kailash Marg (`c4_16`) stitch cleanly to `z = 2800 m`.

## 7. Honest Weaknesses & Remaining Trade-Offs

- **Twin parallel OSM highway carriageways on diagonal junctions:** Where OSM models Sawai Jai Singh Highway as two parallel carriageways only 10–13 m apart, tightening the diagonal 4-lane spacing improved continuity while still requiring clean step-downs to `2l_7m` / `service_5m` where the twin centerlines pinch, avoiding G3a AABB overlap.
- **Terrain slope under wide 4-lane modules:** In `c0_14` (Jhotwara flyover approaches) and parts of `c3_15`, undulating DEM slopes create minor edge reveal under flat 15.3 m road modules when viewed from low angles — an inherent limitation of flat road segments on sloped terrain.
- **G6a/G6c chunk warnings (11 non-blocking warnings, 0 errors):** High-density 4-wall architectural placement across `c3_14` (5,363), `c4_14` (5,021), and `c4_15` (4,112) produces routine density advisories in `qa_zones.py`, matching exemplar `z19` while keeping every chunk under `GEO_CACHE_MAX = 512` (max 441 distinct refs/chunk).
