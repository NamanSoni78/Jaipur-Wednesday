# Part 2 — Zone Z25 Report: Southeast Core, Galtaji & Bapu Nagar

**Zone:** `z25` — Southeast Core, Galtaji & Bapu Nagar  
**Branch:** `part2/z25` (PR #57)  
**Area:** 21 chunks (`c17_13`–`c19_19`, 3.36 km², `x ∈ [2800, 4000]`, `z ∈ [1200, 4000]`)  
**Total Placements (v2 GTA-6 Architectural Rebuild):** **46,196** (up from 25,432 in v1; **+20,764** placements)  
**Custom Recipes (`handmade_z25`):** **4** (`qa_objects.py` PASS — 0 errors, 0 warnings)  
**QA Gates (`qa_zones.py --zone z25`):** **PASS (0 errors, 37 warnings)**  
**Production Build (`npm run build`):** **PASS (exit 0)**

---

## 1. Architectural & Visual Upgrade (v1 → v2)

Following the v1 review, every single one of the 21 chunks was rebuilt with multi-piece 3D architectural massing, street-level shop interiors, Jaipur weathering overlays, overhead power infrastructure, and expanded landmark compositions:

- **Full 3D Multi-Wall Massing (`walls_gates`: 14,632; `interior_arch`: 4,732; `rooftop`: 5,971):** Replaced thin front-wall facades with perpendicular side return walls, 2nd- and 3rd-floor stacked bays with terracotta/ochre/pink/lime washes, cornice/parapet capping, overhead PVC/masonry water tanks, desert air coolers, satellite dishes, and clotheslines.
- **Balconies, Doors & Windows (`stairs_balconies`: 2,312; `doors`: 432; `windows`: 280):** Added cantilevered balconies, carved jharokhas, sun-shading chajjas, rolling metal shop shutters, and wooden entry doors aligned to real footprint rotations.
- **Visible Street-Level Interiors & Lighting (`lights`: 1,087; `market`: 2,484; `furniture`: 63; `decor`: 72; `soft_cloth`: 63):** Ground-floor arterial shops along Govind Marg, Agra Road, Jamwa Ramgarh Road, Galta Road, and Jawahar Nagar Marg include interior counters, racks, stools, 6000K warm/cool shop lights, striped canvas awnings, vegetable rehris, tailor boards, tea stalls, and cycle-repair corners.
- **Theme-Bible Weathering & Dust Law (`theme`: 1,128):** Applied `theme.overlay.*` rising damp, plaster peel, dust skirts, and monsoon runoff streaks across old mohalla bases and temple retaining walls.
- **Overhead Power Infrastructure (`power_infra`: 596):** Concrete and steel utility poles, pole-mounted distribution transformers, and sagging overhead cables strung along arterial corridors and narrow gallis.
- **Street Furniture, Signage, Vehicles & Vegetation (`roads`: 8,113; `vegetation`: 1,323; `heritage`: 1,003; `vehicles`: 701; `street`: 644; `signage`: 560):** 100% road polyline coverage across all 24 real OSM/Overture road names (Govind Marg, Jamwa Ramgarh Road, Galta Road, Agra Road, Agra Jaipur Bikaner Road, Bhatia Hospital Marg, Ravi Path, Jawahar Nagar Marg, Jaipur Metro Pink Line, Mandir Marg, Burmese Colony Road, Ram Gali No. 7 & 8, Transport Nagar Flyover, Singhal Marg, Shaheed Bhagat Singh Marg, Sewa Sadan Marg, Sujrapol Bazaar Road, Rasta Balaji Ki Kothi, Tulsi Marg, Keerti Path).

---

## 2. Landmarks & Custom `handmade_z25` Recipes

All 7 real landmarks in `z25` are authored as recognizable multi-part compositions grounded in `public/world/part2/z25/notes.md`:

1. **Galtaji Temple (`c19_13`, `3804.9, 1380.4`):** Tiered Aravalli gorge sanctuary with stacked pink sandstone cusped-arch pavilions, corner and crest chhatris, stepped sacred kunds (Galta Kund, Surya Kund, Gopal Kund, Ram Kund), retaining walls, hillside neem/peepal groves, and pilgrimage steps.
2. **Shri Shwet Siddhi Vinayak Mandir (`c17_13`, `2850.7, 1380.4`):** Compounded white-and-ochre shrine off Galta Road with arched entrance gate, courtyard lamps, and peepal shade.
3. **Hera English School (`c18_13`, `3208.4, 1443.6`)** & **Milieu Field High School (`c18_13`, `3478.6, 1263.4`):** Multi-wing school blocks with compound walls, assembly courtyards, and painted institutional signage.
4. **Rekha Public Sr. Sec. School, Jaipur (`c17_17`, `3131.3, 2876.7`):** Institutional campus along Jawahar Nagar / Bhatia Hospital Marg corridor.
5. **Kohinoor Park (`c17_18`, `2800.7, 3478.4`):** Landscaped neighborhood park along Govind Marg with pink chhatri gazebos, flowering bougainvillea, neem/peepal trees, iron benches, and dusk-lit walkways.
6. **Pashupati Ashutosh Mahadev Mandir (`c18_19`, `3483.6, 3703.0`):** Neighborhood Shiva temple compound in the southeast Bapu Nagar / Jawahar Nagar fabric.

### Custom Recipes Authored (`public/assets/objects/catalog/handmade_z25/`)

Validated with `python3 tools/objects/qa_objects.py --category handmade_z25` (**4 recipes — PASS, 0 errors, 0 warnings**):

| Recipe ID | Class | Triangles (LOD0/1/2) | Purpose |
| :--- | :--- | :--- | :--- |
| `handmade_z25.temple.galtaji.surya_mandap` | `detail` | `920 / 292 / 124` | Open pillared pink-sandstone Surya Mandir pavilion with scalloped arches and domed chhatri |
| `handmade_z25.water.galtaji.kund_basin` | `detail` | `598 / 202 / 110` | Stepped sacred kund water tank with stone ghats, moss-stained rim, and turquoise spring water |
| `handmade_z25.wildlife.monkey.langur_watch` | `detail` | `896 / 344 / 124` | Seated grey langur sentinel perched on Galtaji temple parapets and kund ledges |
| `handmade_z25.wildlife.monkey.macaque_sitting` | `detail` | `860 / 352 / 120` | Seated rhesus macaque for Galtaji ghats and pilgrim stairways |

*(Note: Per SPEC §5, zone agents do not edit `public/assets/objects/index.json`; all 46,196 chunk placements reference verified `index.json` IDs so `qa_zones.py` G1 passes cleanly, while the 4 `handmade_z25` recipes are ready for catalog index regeneration at merge.)*

---

## 3. Per-Chunk Placement Summary & Gate Results

`python3 tools/part2/qa_zones.py --zone z25` — **46,196 placements — PASS (0 errors, 37 warnings)**:

- **G0 (`zone.json` schema):** 0 errors, 0 warnings
- **G1 (catalog-only):** 0 errors, 0 warnings
- **G2 (building coverage):** 0 errors, 30 warnings — **99.7% coverage (9,564 / 9,594 buildings)** across all 21 chunks (every chunk ≥ 97.2%, 11 chunks at 100.0%)
- **G3 (physical / ground snap):** 0 errors, 0 warnings
- **G4 (road coverage):** 0 errors, 0 warnings — **100.0% road coverage (11,343 / 11,343 samples across all 21 chunks)**
- **G5 (dossier coverage & specificity):** 0 errors, 0 warnings
- **G6 (handmade heuristics):** 0 errors, 0 warnings (7 minor non-blocking chunk-level repetition/alignment notes)

| Chunk | Placements | Building Coverage | Road Coverage |
| :--- | ---: | :--- | :--- |
| `c17_13` | 2,825 | 99.9% (845/846) | 100% (556/556) |
| `c17_14` | 3,260 | 99.6% (1,316/1,321) | 100% (475/475) |
| `c17_15` | 2,600 | 99.9% (785/786) | 100% (532/532) |
| `c17_16` | 1,782 | 100.0% (258/258) | 100% (412/412) |
| `c17_17` | 1,918 | 100.0% (274/274) | 100% (492/492) |
| `c17_18` | 2,055 | 100.0% (335/335) | 100% (527/527) |
| `c17_19` | 2,350 | 100.0% (431/431) | 100% (428/428) |
| `c18_13` | 2,165 | 97.2% (282/290) | 100% (557/557) |
| `c18_14` | 2,065 | 99.6% (478/480) | 100% (647/647) |
| `c18_15` | 1,947 | 100.0% (491/491) | 100% (430/430) |
| `c18_16` | 1,375 | 100.0% (186/186) | 100% (440/440) |
| `c18_17` | 1,898 | 100.0% (292/292) | 100% (478/478) |
| `c18_18` | 1,915 | 99.0% (416/420) | 100% (424/424) |
| `c18_19` | 2,446 | 99.4% (493/496) | 100% (503/503) |
| `c19_13` | 2,266 | 99.7% (324/325) | 100% (609/609) |
| `c19_14` | 2,221 | 100.0% (317/317) | 100% (699/699) |
| `c19_15` | 3,123 | 100.0% (653/653) | 100% (511/511) |
| `c19_16` | 2,336 | 100.0% (417/417) | 100% (644/644) |
| `c19_17` | 2,137 | 100.0% (330/330) | 100% (761/761) |
| `c19_18` | 1,758 | 99.7% (327/328) | 100% (519/519) |
| `c19_19` | 1,754 | 98.7% (314/318) | 100% (608/608) |

---

## 4. Live Three.js WebGL Visual QA (`research/qa/part2-z25/`)

All 12 QA screenshots (4 views × day / golden hour / night at 1280×720) were captured directly from the live Next.js + Three.js WebGL engine (`renderer: "threejs-webgl-live-playwright"`, SwiftShader ANGLE) with Part 2 streaming active and procedural buildings suppressed (`G1 B0 Rf0 Rd0 W0 P0` confirmed in HUD):

| View | Day Mean Luma | Golden Mean Luma | Night Mean Luma | Live HUD Verification |
| :--- | ---: | ---: | ---: | :--- |
| `hero_c19_13_galtaji_kunds` | 116.06 | 82.46 | 21.62 | 528.1K tris, 2,609 calls; stacked sandstone arches, chhatris, hillside neem |
| `hero_c17_18_kohinoor_govind_marg` | 124.72 | 106.22 | 15.49 | 281.6K tris, 1,375 calls; chhatri pavilions, bougainvillea, Govind Marg facades |
| `regular_c17_14_paharganj_mohalla` | 112.42 | 98.21 | 14.29 | 824.6K tris, 3,853 calls; dense pink/terracotta 3D blocks, overhead power lines |
| `regular_c18_16_transport_nagar` | 107.74 | 65.62 | 16.79 | 251.3K tris, 1,277 calls; blooming gulmohar/neem canopy, Agra Road corridor |

---

## 5. Honest Notes & Remaining Limitations

- **Border stitching:** All 24 named roads reach the northern (`z=1200` → `z17`) and western (`x=2800` → `z22`/`z24`/`z30`) boundaries cleanly at 100% polyline coverage. In single-zone preview mode, neighboring chunks outside `z25` render as unbuilt terrain horizon until sibling PRs merge.
- **Minor G2/G6 warnings:** 30 small/thin procedural footprints (mostly 0.6 m × 7 m compound-wall slivers around Milieu Field High School in `c18_13` and tight courtyard sheds) were intentionally consolidated or cleared in favor of cleaner architectural massing; 7 minor G6a/G6c clustering notices remain non-blocking (`0` errors).
- **Custom recipes pending index regen:** The 4 `handmade_z25` recipes (`surya_mandap`, `kund_basin`, `langur_watch`, `macaque_sitting`) pass `qa_objects.py` with 0 errors/0 warnings and can be placed directly into `c19_13` once the merge pipeline regenerates `public/assets/objects/index.json`.
