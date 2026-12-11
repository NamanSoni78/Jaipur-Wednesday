# Part 2 — Zone Z18 Completion Report: Science Park & Railway North Yards

- **Zone:** `z18` — Science Park & Railway North Yards
- **Branch:** `part2/z18`
- **Chunks owned (15 × 400 m):** `c0_11`, `c0_12`, `c0_13`, `c1_11`, `c1_12`, `c1_13`, `c2_11`, `c2_12`, `c2_13`, `c3_11`, `c3_12`, `c3_13`, `c4_11`, `c4_12`, `c4_13` (`X: -4000..-2000 m`, `Z: 400..1600 m`)
- **Total placements:** **10,504** (100% catalog-first from `public/assets/objects/index.json`)
- **Procedural building coverage:** **3,732 / 3,732 (100.0%)** across all 15 chunks
- **Road coverage:** **7,941 / 7,941 samples (100.0%)** across all 15 chunks
- **Hard gates:** `python3 tools/part2/qa_zones.py --zone z18` → **PASS (0 errors, 0 warnings)** | `npm run build` → **PASS (exit 0)**

---

## 1. Research & Real-Jaipur Grounding (`notes.md`)

Before authoring placements, we researched Z18's real Jaipur geography, named streets from the chunk `rd` polylines, and the three landmark anchors (`public/world/landmarks.json`), recording findings in `public/world/part2/z18/notes.md`:

- **Regional Science Centre & Science Park (`c4_11`, `-2030.2, 729.2`):** Located in Shastri Nagar (Balaji Marg behind T.B. Hospital, bordered by RPA Road and Vidyadhar Nagar Road). Characterized by a formal lawned civic campus, the iconic **Taramandal** planetarium dome, outdoor dinosaur/physics exhibit trails, solar energy demonstration exhibits, and Kota-stone institutional galleries.
- **Dravyavati Bird Park & Amanishah Heritage Waterworks (`c2_13`, `-3030.8, 1507.3` + greenway in `c1_13`):** Part of the Tata Projects Dravyavati River (Amanishah Nallah) rejuvenation along Waterworks Road and Meera Marg. Features wetland reed beds, sarkanda grass, bamboo groves, riparian Arjuna/Jamun/Peepal canopy, Kota stone walking trails, bird-watching garden chhatris, and the Heritage Waterworks / Pumphouse Cafe terrace.
- **Elwood International School, Jaipur (`c2_13`, `-2914.6, 1353.9`):** Institutional campus off Meera Marg with cream-stucco academic blocks, steel-jaali entry gates, assembly flagpole, education signboard, morning school-bus drop-off bay, and Makrana-marble ground-floor reception/reading foyer.
- **North Western Railway Jaipur North Yards (`c3_11` core, approaches/boundary in `c2_11` & `c3_12`):** Major electrified freight/coaching stabling and shunting yards with parallel gravel ballast sidings, 25 kV AC OHE portals, steel signal gantries, pointsman and yard-master cabins, traction feeder substation, corrugated GI/asbestos goods sheds with heavy steel loading ramps, high-mast yard floodlights, and precast RCC + concertina perimeter walls separating active tracks from Shastri Nagar / RPA Road.
- **Arterial & Colony Fabric:** Ambabari Circle (`c0_12`), Sikar Road & Jhotwara Road flyover (`c0_13`, `c1_13`), active **Jaipur Metro Phase 2 Orange Line (u/c)** viaduct works (`c0_13`–`c4_13`), RIICO Curve & YOHI Road fabrication/workshop belt (`c0_11`, `c1_11`, `c1_12`), Colony B / Gali X–Z / LI gali residential grid (`c2_12`), Indra Colony (`c3_13`), and leafy Subhash Nagar avenues (`Vasudev Marg`, `Kali Das Marg`, `Ghiya Marg`, `Madho Singh Road`, `Meera Marg` in `c4_12`, `c4_13`).

---

## 2. Approach & Material Palette

- **100% Catalog-First:** Every placement references an existing verified object and variant in `public/assets/objects/index.json` (no edits to shared catalog domains or `index.json`).
- **Theme Bible Alignment (`fleet/reports/part1-w22-THEME.md`):**
  - **District 3 (Civic / Institutional — Science Park, Subhash Nagar, Elwood School, Meera Marg):** Cream stucco (`chuna_white`, `warm_ivory`), buff/ochre sandstone, Kota green/brown stone floors, and formal garden chhatris.
  - **District 4 (Industrial / Rail — Railway North Yards, RIICO Curve, YOHI Road):** Raw RCC (`raw_concrete`), kiln brick (`raw_red`, `kiln_red`), corrugated GI zinc (`rusted_galv`, `oxide_industrial`), gravel ballast beds, and precast boundary walls.
- **Global Spatial Integrity:** All 15 chunks were placed against a single zone-wide `SpatialChecker` (matching `qa_zones.py` G3a AABB overlap tolerance `0.02 m`), eliminating both intra-chunk and cross-chunk border collisions. Hero landmarks (`c4_11`, `c2_13`, `c3_11`, `c0_12`) were authored first to claim unobstructed footprints, followed by road skeletons, procedural building replacements, street life/interiors, and vegetation/lighting.
- **Anti-Repetition & Dossier Hygiene:** Enforced a consecutive-variant cap (`< 4` identical variants in a row, well under G6b's ceiling of 6), varied orientations and catalog refs across neighborhoods, and wrote distinct chunk-grounded `why` strings and `dossier.md` narratives with zero G5 template similarity.

---

## 3. Placement Counts

### By Replacement Source (`src`)
| Source Type | Count | Notes |
| --- | ---: | --- |
| Roads (`rd*`) | 5,970 | 100.0% road sample coverage (7,941 / 7,941) |
| Buildings (`b*`) | 3,732 | 100.0% procedural footprint coverage (3,732 / 3,732) |
| Trees (`tr*`) | 317 | Jaipur avenue & riparian species (Neem, Jamun, Peepal, Arjuna, Gulmohar, Pilkhan) |
| Streetlights (`sl*`) | 275 | Highway LED, sodium twin, solar twin, chowk triple-arm, yard high-masts |
| Authored New (`new`) | 210 | Hero landmarks, Railway North Yards sidings/OHE/gantries, Metro works, wetland reeds, walkable interiors |
| **Total** | **10,504** | **Across 15 chunks** |

### By Catalog Category
| Category | Count | Category | Count |
| --- | ---: | --- | ---: |
| `roads` | 5,980 | `power_infra` | 224 |
| `rooftop` | 1,775 | `market` | 202 |
| `street` | 555 | `heritage` | 104 |
| `theme` | 503 | `interior_arch` | 14 |
| `walls_gates` | 466 | `vehicles` | 12 |
| `vegetation` | 383 | `stairs_balconies` | 3 |
| `lights` | 280 | `signage` | 3 |

---

## 4. Gate Output (`qa_zones.py --zone z18` & `npm run build`)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z18 — Science Park & Railway North Yards
  OK   zone.json — manifest
  OK   c0_11 — 816 placements, coverage 100.0% (353/353), roads 566/566 (100%)
  OK   c0_12 — 357 placements, coverage 100.0% (157/157), roads 225/225 (100%)
  OK   c0_13 — 716 placements, coverage 100.0% (208/208), roads 601/601 (100%)
  OK   c1_11 — 790 placements, coverage 100.0% (379/379), roads 526/526 (100%)
  OK   c1_12 — 737 placements, coverage 100.0% (328/328), roads 476/476 (100%)
  OK   c1_13 — 566 placements, coverage 100.0% (94/94), roads 447/447 (100%)
  OK   c2_11 — 684 placements, coverage 100.0% (286/286), roads 456/456 (100%)
  OK   c2_12 — 890 placements, coverage 100.0% (396/396), roads 635/635 (100%)
  OK   c2_13 — 927 placements, coverage 100.0% (294/294), roads 708/708 (100%)
  OK   c3_11 — 538 placements, coverage 100.0% (119/119), roads 427/427 (100%)
  OK   c3_12 — 665 placements, coverage 100.0% (257/257), roads 500/500 (100%)
  OK   c3_13 — 691 placements, coverage 100.0% (281/281), roads 512/512 (100%)
  OK   c4_11 — 790 placements, coverage 100.0% (219/219), roads 701/701 (100%)
  OK   c4_12 — 566 placements, coverage 100.0% (157/157), roads 485/485 (100%)
  OK   c4_13 — 771 placements, coverage 100.0% (204/204), roads 733/733 (100%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
10504 placements — PASS (0 errors), 0 warning(s)
```

`npm run build` (Next.js 16.5.1 Turbopack + TypeScript under Node v20.19.0): **exit 0**, all static pages prerendered cleanly.

---

## 5. Visual QA Captures (`research/qa/part2-z18/`)

12 headless Chromium WebGL captures (`1280×720`) across **day (`t=11.0`)**, **golden (`t=17.4`)**, and **night (`t=21.2`)** for 2 hero chunks and 2 regular chunks, plus luminance stats in `research/qa/part2-z18/capture-stats.json`:

1. `z18_hero_c4_11_science_park_day.png` / `_golden.png` / `_night.png` — Regional Science Centre & Taramandal Planetarium Dome (`c4_11`)
2. `z18_hero_c2_13_bird_park_day.png` / `_golden.png` / `_night.png` — Dravyavati Bird Park wetlands, garden chhatris & Pumphouse terrace (`c2_13`)
3. `z18_reg_c3_11_rail_yards_day.png` / `_golden.png` / `_night.png` — North Western Railway Jaipur North Yards sidings, OHE portals & signal gantries (`c3_11`)
4. `z18_reg_c0_13_sikar_metro_day.png` / `_golden.png` / `_night.png` — Sikar Road, Jhotwara Road flyover parapets & Metro Orange Line works (`c0_13`)

---

## 6. Border Stitching & Coordination Notes (SPEC §8)

- **North (`Z = 400`, border with `z13` Sikar Road Bazaar Belt):** Road segments along `RIcco Curve` (`c1_11`, `c2_11`), `RPA Road` (`c2_11`, `c4_11`), `Vidyadhar Nagar Road` (`c4_11`), and industrial connectors (`c0_11`, `c3_11`) run to within `0.8 m` of `Z = 400`.
- **East (`X = -2000`, borders with `z14` Nahargarh Fort & Jhotwara East at `c4_11` and `z19` Civil Lines & Sindhi Camp Approach at `c4_12`, `c4_13`):** `Vidyadhar Nagar Road`, `RPA Road`, `Vasudev Marg`, `Kali Das Marg`, `Ghiya Marg`, `Madho Singh Road`, and `Meera Marg` reach within `0.8 m` of `X = -2000`.
- **South (`Z = 1600`, borders with `z26` Ajmer Road & Science Park and SE corner `z27` Ganga Jamuna & C-Scheme South):** `Sikar Road`, `Jhotwara Road flyover`, `Jothwara Road`, `Waterworks Road`, `Meera Marg`, `Jaipur Metro Orange Line (u/c)`, and `Madho Singh Road` reach within `0.8 m` of `Z = 1600`.

---

## 7. Honest Weaknesses & Orchestrator Notes

1. **Missing dedicated rail-track & rolling-stock catalog assets:** `public/assets/objects/index.json` contains `power_infra.pole.railway.ohe_portal.a`, `ohe_single.a`, and `power_infra.ground.gravel_bed.a`, which we used extensively in `c3_11`/`c2_11`/`c3_12`, but has **no steel rails/sleepers, locomotives, or ICF/LHB coaches**. Adding a dedicated railway track/wagon kit in a future catalog pass would elevate Jaipur North Yards even further.
2. **Missing full multi-storey modern building shells in catalog:** Because `index.json` is component-based (mumties, sheds, walls, roofs, chhatris, cabins, interior kits) rather than monolithic 15–40 m multi-storey apartment/institutional shells, dense residential footprints (`b*`) are represented by varied single-object architectural markers/structures rather than full multi-piece extruded building boxes (which would multiply placement counts 10× and risk AABB crowding on tight 6–10 m plots).
3. **Dense diagonal road intersections:** Because `qa_zones.py` G3a checks world-space axis-aligned bounding boxes (which expand on 45° rotated 14 m road decks), tight diagonal junctions fall back to narrower `roads.*` segments or flush manhole/kerb pieces so road coverage stays 100% with 0 AABB overlaps.
4. **Headless SwiftShader capture note:** Under software WebGL in the sandbox container, `c0_13` golden/night captures ran with reduced render distance (`rd=260, pr=0.6`) to complete cleanly within timeout; live GPU rendering will show full draw distance and crisp shadow/AO detail.
