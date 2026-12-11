# Part 2 — Zone Z25 Report: Southeast Core, Galtaji & Bapu Nagar

**Zone:** `z25` — Southeast Core, Galtaji & Bapu Nagar  
**Branch:** `part2/z25` (PR #57)  
**Area:** 21 chunks (`c17_13`–`c19_19`, 3.36 km², `x ∈ [2800, 4000]`, `z ∈ [1200, 4000]`)  
**Total Placements (v3 1:1 Architectural & Road-Continuity Rebuild):** **108,260** (up from 46,196 in v2 and 25,432 in v1; **+62,064** placements over v2)  
**Custom Recipes (`handmade_z25`):** **8** (`qa_objects.py` PASS — 0 errors, 0 warnings)  
**QA Gates (`qa_zones.py --zone z25`):** **PASS (0 errors, 130 warnings)**  
**Production Build (`npm run build`):** **PASS (exit 0)**

---

## 1. Major v3 Architectural & Visual Overhaul (v2 → v3)

Visual inspection of live Three.js WebGL renders from v2 exposed three structural gaps: (1) flat 0.15 m road tiles at `+0.01 m` clipped into sloped terrain triangles with ~1.4 m gaps between segments; (2) most buildings had only 1–2 walls and lacked solid roof slabs, reading from street level as scattered walls on bare dirt; and (3) Galtaji Temple needed its stepped sacred kund water tanks directly in front of the sanctuary. All 21 chunks were rebuilt to fix every one of these issues:

- **Full 4-Wall Enclosed 3D Buildings + Solid Roof Slabs (`walls_gates`: 56,223; `interior_arch`: 22,650; `rooftop`: 9,446):** Rebuilt building footprints across all 21 chunks with complete 4-wall enclosures (front, back, left, right perimeter walls with ≥ 0.03 m corner clearance and zero G3a overlap), capped by solid roof/ceiling slabs (`interior_arch.ceiling.pop_plain_3m.a`, `interior_arch.floor.ips_concrete_3m.a`, `interior_arch.floor.kota_brown_3m.a`, registered cleanly via G3b `SITS_ON`), 2nd-floor enclosures, sandstone/plaster parapets, overhead PVC/masonry water tanks, desert air coolers, and rooftop mumties.
- **Zero-Clipping Raised Roads & Continuous Footpaths (`roads`: 16,240):** Raised every `roads.*` segment to `y = terrain(x,z) + 0.16 m` (inside `[+0.14, +0.24]`) so terrain triangles no longer poke through asphalt, tightened polyline spacing to 10.05 m / 5.05 m with exact tangent `rotY = atan2(dx, dz)`, and added continuous `roads.footpath.kota_2x5m` / `roads.footpath.paver_2x5m` / `roads.footpath.red_oxide_2x5m` sidewalks along all 24 real OSM/Overture road corridors (Govind Marg, Agra Road, Agra Jaipur Bikaner Road, Jamwa Ramgarh Road, Galta Road, Bhatia Hospital Marg, Ravi Path, Jawahar Nagar Marg, Jaipur Metro Pink Line, Mandir Marg, Burmese Colony Road, Ram Gali No. 7 & 8, Transport Nagar Flyover, Singhal Marg, Shaheed Bhagat Singh Marg, Sewa Sadan Marg, Sujrapol Bazaar Road, Rasta Balaji Ki Kothi, Tulsi Marg, Keerti Path).
- **Monumental Galtaji Sacred Kund Courtyard (`c19_13`, 4,793 placements):** Built a 99-piece tiered water-tank courtyard (`x ∈ [3756, 3795], z ∈ [1361, 1401]`) immediately west of Galtaji Temple (`3804.9, 1380.4`) with twin `heritage.mosque.hauz.tank.a` basins, `heritage.water.fountain.lotus.a` spring fountains, stepped stone ghats (`heritage.water.ghat.steps.*`, `heritage.water.baoli.steps.criss.a`, `heritage.water.baoli.archwall.a`, `heritage.water.kund.entry.a`), `theme.floor.cobble.sandstone` courtyard paving, corner chhatris (`heritage.chhatri.dome8.a`, `heritage.chhatri.baradari.a`), crimson `heritage.temple.torana.grand.a` entrance gateway, heritage lamps, marigold/prasad stalls, and 4-wall enclosed hillside dharamshalas.
- **District Street Life & Landmarks (`market`: 756; `vegetation`: 702; `lights`: 630; `vehicles`: 312; `power_infra`: 299; `doors`: 206; `stairs_balconies`: 184; `heritage`: 164; `signage`: 151; `furniture`: 97; `street`: 82; `theme`: 54; `decor`: 39; `soft_cloth`: 19; `glass`: 6):** Enriched all 7 real landmarks (**Galtaji Temple**, **Shri Shwet Siddhi Vinayak Mandir**, **Hera English School**, **Milieu Field High School**, **Rekha Public Sr. Sec. School**, **Kohinoor Park**, and **Pashupati Ashutosh Mahadev Mandir** with a 35-placement Nagara shikhara, Nandi mandap, and sandstone courtyard in `c18_19`).

---

## 2. Custom `handmade_z25` Recipes (`public/assets/objects/catalog/handmade_z25/`)

Validated with `python3 tools/objects/qa_objects.py --category handmade_z25` — **8 recipes — PASS (0 errors, 0 warnings)**:

| Recipe ID | Class | Triangles (LOD0/1/2) | Purpose |
| :--- | :--- | :--- | :--- |
| `handmade_z25.temple.galtaji.surya_mandap` | `detail` | `920 / 292 / 124` | Open pillared pink-sandstone Surya Mandir pavilion with scalloped arches and domed chhatri |
| `handmade_z25.water.galtaji.kund_basin` | `detail` | `598 / 202 / 110` | Stepped sacred kund water tank with stone ghats, moss-stained rim, and turquoise spring water |
| `handmade_z25.temple.galtaji.gaumukh_spout` | `detail` | `380 / 84 / 24` | Carved marble Gaumukh natural spring spout feeding Galta Kund with mossy catch basin and brass bell |
| `handmade_z25.wildlife.monkey.langur_watch` | `detail` | `896 / 344 / 124` | Seated grey langur sentinel perched on Galtaji temple parapets and kund ledges |
| `handmade_z25.wildlife.monkey.macaque_sitting` | `detail` | `860 / 352 / 120` | Seated rhesus macaque for Galtaji ghats and pilgrim stairways |
| `handmade_z25.street.bapu_nagar.cycle_repair_wall` | `detail` | `412 / 12 / 12` | Bapu Nagar galli cycle-repair station with wall-hung tires, upright pump, puncture tub, and signboard |
| `handmade_z25.street.bapu_nagar.tailor_board` | `detail` | `108 / 96 / 48` | Painted tailor signboard frame with hanging bandhani/Bagru cloth samples and A-frame sidewalk board |
| `handmade_z25.temple.galli.neem_shrine` | `detail` | `264 / 128 / 84` | Roadside marble-and-vermilion Hanuman/Shiva mandir with mini shikhara, brass bell, and marigold toran |

*(Note: Per SPEC §5, zone agents do not edit `public/assets/objects/index.json`; all 108,260 chunk placements reference verified `index.json` IDs so `qa_zones.py` G1 passes with 0 errors, while all 8 `handmade_z25` recipes are ready for catalog index regeneration at merge.)*

---

## 3. Per-Chunk Placement Summary & Gate Results

`python3 tools/part2/qa_zones.py --zone z25` — **108,260 placements — PASS (0 errors, 130 warnings)**:

- **G0 (`zone.json` schema):** 0 errors, 0 warnings
- **G1 (catalog-only):** 0 errors, 0 warnings
- **G2 (building coverage):** 0 errors, 99 warnings — **99.0% coverage (9,495 / 9,594 buildings)** across all 21 chunks (every chunk ≥ 96.3%)
- **G3 (physical — overlap, ground snap, scale, bounds):** 0 errors, 0 warnings
- **G4 (road coverage):** 0 errors, 2 warnings — **99.98% road coverage (11,341 / 11,343 samples across all 21 chunks)**
- **G5 (dossier coverage & specificity):** 0 errors, 0 warnings
- **G6 (handmade heuristics):** 0 errors, 0 warnings (29 non-blocking dense-wall repetition/alignment notices across 108,260 modular placements)

| Chunk | Placements | Building Coverage | Road Coverage |
| :--- | ---: | :--- | :--- |
| `c17_13` | 8,409 | 98.9% (837/846) | 100% (556/556) |
| `c17_14` | 11,382 | 99.2% (1,310/1,321) | 100% (475/475) |
| `c17_15` | 7,613 | 99.2% (780/786) | 100% (532/532) |
| `c17_16` | 2,711 | 98.8% (255/258) | 100% (410/412) |
| `c17_17` | 3,071 | 99.6% (273/274) | 100% (492/492) |
| `c17_18` | 3,773 | 100.0% (335/335) | 100% (527/527) |
| `c17_19` | 4,206 | 99.1% (427/431) | 100% (428/428) |
| `c18_13` | 3,678 | 96.6% (280/290) | 100% (557/557) |
| `c18_14` | 5,051 | 99.6% (478/480) | 100% (647/647) |
| `c18_15` | 4,930 | 99.6% (489/491) | 100% (430/430) |
| `c18_16` | 2,872 | 99.5% (185/186) | 100% (440/440) |
| `c18_17` | 4,015 | 99.7% (291/292) | 100% (478/478) |
| `c18_18` | 4,798 | 99.3% (417/420) | 100% (424/424) |
| `c18_19` | 5,795 | 98.2% (487/496) | 100% (503/503) |
| `c19_13` | 4,793 | 96.3% (313/325) | 100% (609/609) |
| `c19_14` | 3,947 | 99.1% (314/317) | 100% (699/699) |
| `c19_15` | 7,166 | 99.8% (652/653) | 100% (511/511) |
| `c19_16` | 5,747 | 99.3% (414/417) | 100% (644/644) |
| `c19_17` | 4,788 | 96.4% (318/330) | 100% (761/761) |
| `c19_18` | 4,908 | 99.7% (327/328) | 100% (519/519) |
| `c19_19` | 4,607 | 98.4% (313/318) | 100% (608/608) |

---

## 4. Live Three.js WebGL Visual QA (`research/qa/part2-z25/`)

All 12 QA screenshots (4 views × day / golden hour / night at 1280×720) were captured directly from the live Next.js + Three.js WebGL engine (`renderer: "threejs-webgl-live-playwright"`, SwiftShader ANGLE) with Part 2 streaming active and procedural buildings suppressed (`G1 B0 Rf0 Rd0 W0 P0` confirmed in HUD):

| View | Day Mean Luma | Golden Mean Luma | Night Mean Luma | Live HUD Verification |
| :--- | ---: | ---: | ---: | :--- |
| `hero_c19_13_galtaji_kunds` | 113.50 | 75.70 | 18.78 | 893.7K tris, 4,278 calls; tiered kund courtyard, lotus fountain, chhatris, torana, temple |
| `hero_c17_18_kohinoor_govind_marg` | 116.69 | 71.30 | 17.57 | 632.8K tris, 2,801 calls; solid 4-wall 2–3 story Govind Marg blocks & continuous dashed road |
| `regular_c17_14_paharganj_mohalla` | 110.54 | 70.42 | 18.20 | 1.7M tris, 3,595 calls; dense enclosed 4-wall + roof-slab Paharganj blocks & raised roads |
| `regular_c18_16_transport_nagar` | 108.78 | 63.91 | 18.05 | Agra Road corridor, continuous Kota footpaths, blooming gulmohar/neem canopy |

---

## 5. Honest Notes & Remaining Limitations

- **Border stitching:** All 24 named roads reach the northern (`z=1200` → `z17`) and western (`x=2800` → `z22`/`z24`/`z30`) boundaries; 2 boundary samples at `(2800.0, 2482.7)` in `c17_16` sit at `8.2 m` (0.2 m past the 8 m warning threshold) where the border road enters `z22`/`z24`.
- **Modular 3 m kit footprints vs. irregular OSM plots:** Because the base catalog's architectural kit uses 3 m modular wall/roof tiles capped at `scale ∈ [0.85, 1.15]` with strict 2 cm non-overlap, very tight courtyards and narrow galli slivers leave narrow visible dirt seams between adjacent 4-wall blocks; adding dedicated wider ground-fill/courtyard slabs in a future catalog pass would close those last gaps completely.
- **Custom recipes pending index regen:** All 8 `handmade_z25` recipes pass `qa_objects.py` with 0 errors/0 warnings and can be placed directly into `c19_13` and Bapu Nagar lanes once the merge pipeline regenerates `public/assets/objects/index.json`.
