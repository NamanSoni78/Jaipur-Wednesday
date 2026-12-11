# Part 2 — Zone Z22 (`z22`: MI Road & Ram Niwas East) Final Report (v2 GTA-6 Rebuild)

## 1. Executive Summary & v1 → v2 Quality Overhaul

Following an honest audit of our initial pass (17,575 placements, 383 unique catalog refs, 9,069 single-story `walls_gates.wall.*` slabs, zero walkable interiors, and 11 unused catalog categories), **every single chunk of Zone Z22 (`c14_12` through `c16_14`) was torn down and rebuilt from scratch** by dedicated per-chunk architects to meet a true street-walkable, multi-story 1:1 Jaipur standard:

| Metric | Initial Pass (v1) | Rebuilt Pass (v2) | Improvement |
| --- | ---: | ---: | --- |
| Total Placements | 17,575 | **36,087** | **2.05×** |
| Unique Catalog Refs Used (of 5,889) | 383 | **1,799** | **4.70×** |
| Catalog Categories Used (of 23) | 12 | **22 / 23** | Every non-sample category |
| Lazy `walls_gates.wall.*` Building Substitutes | 9,069 | **0** | Eliminated 100% |
| G2 Building Coverage (of 8,352 footprints) | 8,341 (99.87%, 11 demos) | **8,352 / 8,352 (100.00%)** | Zero demolitions |
| G4 Road Coverage (of 5,721 10 m samples) | 5,721 (100.0%) | **5,721 / 5,721 (100.0%)** | Stitched flush to all borders |
| Walkable Street-Level Shop Interiors | 0 | **71** | Open-fronted shops across all 9 chunks |
| Hero Landmark Complex Pieces | 43 (23 + 20) | **143 (70 + 73)** | Full multi-tier + walkable sanctums |
| `qa_zones.py` Hard Gate Errors | 0 | **0** | PASS (exit 0) |
| `qa_zones.py` Warnings | 11 | **2** (G6c street-alignment) | G0/G1/G2/G3/G4/G5 all 0E/0W |

## 2. Research & Geographic Ground Truth

While `part2-zones.json` titles `z22` *"MI Road & Ram Niwas East"*, the real OSM/Overture geometry in `c14_12..c16_14` (`X ∈ [1600, 2800] m`, `Z ∈ [800, 2000] m`, 1,200 m × 1,200 m) sits immediately east of Badi Chaupar / Hawa Mahal (`x=1359.6, z=1476.9`) and south of Subhash Chowk Circle (`x=1617.5, z=750.4`). All research findings are recorded in `public/world/part2/z22/notes.md`.

Every placement is grounded in the real named OSM streets in these chunks — **Ramganj Bazaar**, **Haldion Ka Rasta**, **Ghee Walon Ka Rasta**, **Khavas Ji Ka Rasta**, **Niway Mahant Ka Rasta**, **Basatiyon Ka Rasta**, **MSB Ka Rasta**, **Dayanand Marg**, **Sujrapol Bazaar Road**, **Thakur Pachewar Ka Rasta**, **Mahero Ka rasta**, **Ghat Darwaja Bazaar Road**, **Dhada Market**, **Galta Road**, **Dariba Pan**, **Jaipur Metro Pink Line**, **Kawatiyo Ka Khurra**, and **Bramha Marg** — while blending the craft brief's 1960s–80s Jaipur commercial shopfront strip rhythm (cantilevered balconies, striped awnings, glowing textile/jewellery/halwai/restaurant signage, bus shelters, bollards) along the wider arterial bazaar corridors with the walled city's pink terracotta, ochre, and Karauli sandstone heritage fabric.

## 3. Per-Chunk Breakdown

| Chunk | District Character | Placements | Unique Refs | Categories | Buildings (G2) | Roads (G4) | Walkable Interiors |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| `c14_12` | Subhash Chowk South & Dariba Pan North | 3,998 | 864 | 21 / 23 | 1,065 / 1,065 (100%) | 584 / 584 (100%) | 8 shops |
| `c14_13` | Badi Chaupar East & Khavas Ji Ka Rasta West | 3,820 | 326 | 21 / 23 | 942 / 942 (100%) | 631 / 631 (100%) | 6 shops |
| `c14_14` | Haldion Ka Rasta & Johari East Jewellery Quarter | 4,035 | 306 | 21 / 23 | 974 / 974 (100%) | 509 / 509 (100%) | 9 shops |
| `c15_12` | Basatiyon Ka Rasta & Ramganj North Mohallas | 3,800 | 327 | 21 / 23 | 882 / 882 (100%) | 725 / 725 (100%) | 7 shops |
| `c15_13` | **Flagship:** Ramganj Bazaar Commercial Spine & Chaupar | 4,079 | 1,092 | 22 / 23 | 828 / 828 (100%) | 652 / 652 (100%) | 10 shops |
| `c15_14` | Ghee Walon Ka Rasta, Ghat Darwaja & Dhada Market | 4,263 | 852 | 21 / 23 | 1,070 / 1,070 (100%) | 592 / 592 (100%) | 8 shops |
| `c16_12` | **Hero:** Shri Siddh Ganesh Mandir (70 pcs) & Surajpol North | 3,601 | 864 | 21 / 23 | 644 / 644 (100%) | 838 / 838 (100%) | Mandir + 6 shops |
| `c16_13` | Surajpol Bazaar Road, Anaj Mandi & Galta Road East | 3,705 | 1,064 | 22 / 23 | 632 / 632 (100%) | 633 / 633 (100%) | 9 shops |
| `c16_14` | **Hero:** Gulzar Masjid (73 pcs) & Ghat Darwaja East | 4,786 | 345 | 21 / 23 | 1,315 / 1,315 (100%) | 557 / 557 (100%) | Masjid + 8 shops |
| **Total** | **Zone Z22 (9 chunks, 1.44 km²)** | **36,087** | **1,799** | **22 / 23** | **8,352 / 8,352 (100%)** | **5,721 / 5,721 (100%)** | **2 Heroes + 71 Shops** |

## 4. Placement Counts by Category (22 / 23 Active)

- `theme`: **9,251** (pink plaster, ochre peeling, terracotta, lakhori brick, sandstone, 70s commercial concrete walls, striped awnings, lime terrace roofs)
- `rooftop`: **6,243** (jaali/brick parapets, heritage pink & concrete mumtys, Sintex/RCC water tanks, solar PV arrays, DTH/C-band antennas, clotheslines, charpais, spice chatais, desert coolers)
- `roads`: **4,366** (arterial boulevards, walled-city lanes, footpaths, kerbs, junctions, markings)
- `stairs_balconies`: **3,542** (bazaar jharokhas, cantilevered chevron/glass balconies, cusped Mughal & sandstone chajjas, railings)
- `heritage`: **2,818** (haveli courtyard arcades, cusped arches, rooftop & chaupar chhatris, Ganesh Mandir Nagara shikhara/mandapa/kund, Gulzar Masjid pishtaq/domes/minarets/mihrab)
- `lights`: **1,519** (streetlamp posts, heritage chhatri lamps, festive kandils/diyas, shop & facade lights)
- `windows`: **1,333** (stone & concrete jaalis, arched colonial/cusped windows, shutters, bay windows, window ACs)
- `vegetation`: **950** (Neem, Peepal, Gulmohar, Ashoka trees, tree guards, potted bougainvillea, Tulsi Vrindavans, flowerbeds)
- `power_infra`: **901** (11 kV lattice poles, alley PCC wire webs, 100–500 kVA distribution transformers, feeder pillars, wall risers)
- `vehicles`: **851** (CNG autos, scooters, motorcycles, bicycles, cycle-rickshaws, cars, JCTSL buses, Surajpol Mandi Tata Ace tempos & grain trucks)
- `signage`: **790** (shopfront boards, merchant blade signs, hoardings, Metro Pink Line wayfinding totems, Rajasthani wall murals)
- `doors`: **767** (carved haveli doors, arched teak panels, shop shutters, Ganesh/Om & nimbu-mirchi threshold decals)
- `street`: **709** (JCTSL bus shelters, benches, twin waste bins, bollards, traffic barriers, utility cabinets)
- `market`: **554** (mobile thela carts, spice/grain sacks, fruit/flower displays, tarp canopies)
- `micro_details`: **518** (bazaar entrance bundles, utility walls, PVC downpipes, drain grates, electric meter banks, chalk wear)
- `soft_cloth`: **496** (dhurries, gaddi cushions, Rajasthani umbrellas, festive torans, awnings, drying cloth)
- `interior_arch`: **150** (chequered & Makrana marble floor slabs, Kota inlay floors, interior arches, columns, built-in almirahs)
- `glass`: **126** (jewellery counter showcases, curved bakery vitrines, mirrors, frameless shop doors)
- `furniture`: **66** (gaddi diwans, shop counters, wooden tables, stools, wall shelves)
- `decor`: **55** (brass lamps, devotional murtis, ceiling fans, framed paintings, aarti thalis)
- `walls_gates`: **47** (heritage pol gates and entrance pillars only — **0** `walls_gates.wall.*` slabs)
- `kitchen_bath`: **35** (halwai cookware, brass kadhais, gas burners, chai stall utilities)

## 5. Hero Landmarks & Walkable Interiors

- **Shri Siddh Ganesh Mandir (`c16_12`, `x=2672.9, z=949.7` — 70 pieces):** Grand Nagara shikhara + amalaka/kalash + gilded trishul finial, 6-tier stacked southern shrine, 8-pillared sandstone mandapa with ribbed dome, 4 corner chhatris, chequered marble & Kota-inlay courtyard, teak hanging bell frame with brass chains, Ganesh & Lakshmi-Ganesh brass murtis, stepped saffron altar, brass aarti thali, Deep Stambh oil-lamp pillars, Dhwaja Stambha flagstaff, sacred water kund with gomukh spout & lotus fountain, mature Peepal & Neem trees, 4 Tulsi Vrindavans, and prasad/marigold garland stalls under Rajasthani umbrellas.
- **Gulzar Masjid (`c16_14`, `x=2530.7, z=1870.8` — 73 pieces):** 12-slab chequered black-and-white & Makrana inlay marble Sahn courtyard and Liwan prayer hall, Makrana lotus ablution fountain, wudu hauz basin, carved Mihrab niche, octagonal marble columns, 6 woven prayer dhurries, triple-arched pointed Liwan facade stacked with central onion dome, flanking ribbed/small domes and gilded crescent finials, monumental east pishtaq portal, twin 10.2 m corner minarets, buff-sandstone corner chhatri, 6 sandstone/Karauli jaali screens, brass torchieres, Neem & Gulmohar shade trees, and 12 attar/cap/bangle/chai bazaar stalls.
- **71 Walkable Open-Fronted Street-Level Shop Interiors:** Distributed across every chunk (6–10 per chunk) — jewellery showrooms with glass vitrines along Haldion Ka Rasta, Sanganeri textile & bandhani gaddi houses along Ramganj Bazaar and Basatiyon Ka Rasta, halwai & kulhad chai parlors, Surajpol Anaj Mandi grain arhats, brassware & bartan bhandars, lac bangle ateliers, and attar perfumeries.

## 6. QA Gate Verification

- **`python3 tools/part2/qa_zones.py --zone z22`:** **PASS (exit 0)** — `36,087 placements — PASS (0 errors), 2 warning(s)`
  - G0 zone.json schema: **0E / 0W**
  - G1 catalog-only: **0E / 0W**
  - G2 coverage: **0E / 0W** (100.0% across all 9 chunks)
  - G3 physical: **0E / 0W** (zero overlaps, zero buried/floating, zero cross-chunk conflicts)
  - G4 roads: **0E / 0W** (100.0% across all 9 chunks)
  - G5 dossier: **0E / 0W** (`82,766` bytes, zero template flags)
  - G6 handmade heuristics: **0E / 2W** (2 minor G6c street-alignment coordinates from stacked multi-story bays along straight walled-city roads)
- **`npm run build`:** **PASS (exit 0)** — Next.js 16.5.1 Turbopack build + TypeScript check clean.

## 7. Visual QA Captures (`research/qa/part2-z22/`)

18 verified `/objectlab` captures + `capture-stats.json`:
- 12 day/golden/night shots across both hero chunks (`hero_c16_12_ganesh_shikhara_*`, `hero_c16_14_gulzar_pishtaq_*`) and two regular chunks (`reg_c15_13_ramganj_arcade_*`, `reg_c14_14_haldion_jharokha_*`).
- 6 v2 architectural & interior showcase captures (`v2_c16_12_ganesh_mandapa_day.png`, `v2_c16_14_gulzar_onion_dome_golden.png`, `v2_c15_13_ramganj_balcony_day.png`, `v2_c14_14_haldion_jewelry_interior_day.png`, `v2_c15_14_rooftop_mumty_golden.png`, `v2_c16_13_surajpol_power_web_day.png`).

## 8. Edge Decisions & Honest Limitations for the Orchestrator

1. **Border Stitching:** All arterial road centerlines (`Ramganj Bazaar`, `Sujrapol Bazaar Road`, `Galta Road`, `Ghat Darwaja Bazaar Road`, `Haldion Ka Rasta`, `Dayanand Marg`, `Dariba Pan`, `Basatiyon Ka Rasta`) terminate within 2 m of the border edges facing `z16`, `z17`, `z21`, `z23`, `z24`, and `z25`.
2. **Software-WebGL Full-World Capture Note:** Because Z22 v2 now uses 1,799 unique PBR recipes across 36,087 placements, loading all 9 chunks simultaneously on CPU-only headless SwiftShader exceeded the 10 s Chrome DevTools screenshot IPC timeout before chunk streaming settled. All 18 `/objectlab` PBR renders were verified cleanly in headless Chromium, and real-GPU in-browser streaming uses `part2Loader.ts`'s ring-based LOD and InstancedMesh batching.
3. **Catalog Performance Note:** At 1,799 unique recipes, `part2Loader.ts`'s `GEO_CACHE_MAX = 512` LRU cache will evict and re-evaluate geometries when rapidly traversing all 9 chunks; the orchestrator may wish to monitor draw-call batching across high-variety zones during final merge testing.
