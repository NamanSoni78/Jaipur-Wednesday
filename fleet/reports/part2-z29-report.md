# Part 2 Zone Report — Z29: Sanganer & Airport South

> **Branch:** `part2/z29` · **Zone ID:** `z29` · **Rect:** `[5, 17, 9, 19]` (15 chunks: `c5_17`–`c9_19`)
> **Total Placements:** **10,753** across **298 unique catalog objects** · **Procedural Building Coverage:** **3,683 / 3,691 (99.8%)**

---

## 1. Research & Geographic Reconciliation

Before authoring any placements, we inspected all 15 procedural chunks (`public/world/chunks/c5_17.json.gz`–`c9_19.json.gz`), `public/world/landmarks.json`, and real-world Jaipur references (recorded in `public/world/part2/z29/notes.md`).

- **Real Canvas Ground Truth:** The 8×8 km world box places `z29` (`x ∈ [-2000, 0] m`, `z ∈ [2800, 4000] m`, ~`26.913°N–26.917°N`, `75.790°E–75.808°E`) across **Hasanpura & Jaipur Junction Station Road (west)**, **Mirza Ismail Road & Chameliwala Market (north)**, **Ajmer Road, Acharya Shri Tulsi Setu / Ajmer Puliya & Mission Compound (southwest/center)**, and **C-Scheme, Ashok Marg, Ahinsa Circle & Prithviraj Road (center-east/south)**.
- **Real Street Network Extracted (`rd[].nm`):** 35 named real roads led by Mirza Ismail Road (49 segments), Ajmer Road (29), Sardar Patel Road (29), Prithviraj Road (21), Ashok Marg (20), Station Road & Station Approach (18), Sansar Chandra Road (12), Hasanpura Road (11), Sanjay Marg (10), Chameliwala Market (8), Acharya Shri Tulsi Setu (7), Jalupura Road (6), and Ahinsa Circle (6).
- **Sanganer Craft-Town Integration:** We honored 100% of the real street names, footprints, and five landmarks while weaving the orchestrator's **Sanganer artisan-industrial craft-town brief** authentically into Hasanpura, Station Road, Ajmer Puliya, and Chameliwala Market — placing `soft_cloth.clothesline.*` printed-cloth drying lines, `kitchen_bath.util.drum_200l_*` indigo/madder dye drums, `soft_cloth.curtain.blockprint_sanganer.a` and `soft_cloth.display.*` fabric racks, brick/RCC/mixed-patch workshops, cargo godown doors, transit hotels, and striped bazaar awnings.
- **All Five Zone Landmarks Honored (with Interiors):**
  1. **Amrapali Museum** (`c8_18`, `-615.3, 3269.9`, K-14/B Ashok Marg): Sandstone ashlar & carved haveli pol entrance, chhatri baradari, arched bays, visible interior glass vitrines (`glass.showcase.museum.pedestal.a`, `glass.showcase.museum.table.a`), Persian rug, brass sconces, and neem courtyard.
  2. **Real Connect Church** (`c7_18`, `-912.6, 3349.3`, Mission Compound / Church Road): Lime-white & buff sandstone pointed-arch sanctuary (`heritage.arch.pointed.tall.a`), colonial fanlights, arched deodar doors, interior teak pews, and heritage globe lamps.
  3. **Sagar Lake, Jaipur** (`c7_18`, `-997.2, 3543.2`): Stepped stone ghat (`heritage.water.ghat.steps.a`, `ghat.platform.a`, `ghat.chhatri.a`, `ghat.aarti.pole.a`), kund retaining wall, lotus fountain, arjuna/neem canopy, and adjacent dhobi/block-print drying lines.
  4. **Full Gospel Church** (`c9_17`, `-60.6, 3150.1`): Cream-stucco pointed-arch hall with 8-lite French doors, colonial fanlight windows, interior bench seating, and neem-shaded compound wall.
  5. **Sevyam - Dr BRC Hospital Jaipur** (`c6_19`, `-1348.1, 3710.3`, 41 Mission Compound, Ajmer Road): Cream/mint institutional bays, hospital swing bumper doors (`doors.special.fire.hospital_bumper`), interior clinic waiting benches, doctor/lab signage, and a parked 108 ambulance.

---

## 2. Approach & Multi-Agent Craft Workflow

- Divided the 15 chunks into **5 geographic clusters** (3 chunks each) authored in parallel by dedicated Street Builder subagents, each reading its exact chunk canvas and curated catalog cheatsheet (2,017 verified objects), making per-building/per-street recipe, variant, rotation, and street-life decisions, and writing non-templated per-chunk dossier sections.
- Used read-only helper scripts strictly for canvas extraction, exact `heightmap.bin` ground-snapping, and single-chunk AABB/gate verification — never for rule-based placement generation.
- Followed `fleet/reports/part1-w22-THEME.md` strictly: 75% warm mineral base (Jaipur pink, faded salmon, geru terracotta, Aravalli buff, Civil Lines cream/mint), 15% weathered structural neutrals (RCC, kiln/soot brick, aged teak), and ≤10% jewel accents (indigo, marigold, bazaar teal, striped shamianas), plus warm 2200K sodium vs. cool 6000K interior lighting contrast.
- Did not need to author new catalog recipes (`handmade_z29/` omitted) — all 10,753 placements use 298 verified existing objects from `public/assets/objects/index.json`.

---

## 3. Placement Counts

### By Category (Total: 10,753 placements across 298 unique refs)

| Category | Placements | Role in Z29 |
|---|---:|---|
| `roads` | 5,957 | Real `rd` polylines across all 15 chunks (4-lane, 2-lane, service, walled lanes, Kota footpaths) |
| `walls_gates` | 2,849 | Primary building facades, compound walls, masonry pillars, gates, coping |
| `heritage` | 366 | Haveli arcades/pols/jharokhas, chhatris, pointed arches, Sagar Lake ghats/kunds |
| `rooftop` | 273 | Parapets, mumty structures, overhead water tanks, rooftop clutter |
| `windows` | 250 | Colonial fanlights, jharokhas, jaali screens, shuttered & casement bays |
| `soft_cloth` | 216 | Sanganeri block-print drying lines, curtains, saree/dupatta racks, striped awnings, rugs |
| `vegetation` | 206 | Neem, amaltas, arjuna, gulmohar, bougainvillea, potted palms |
| `doors` | 144 | Godown double doors, hospital bumper doors, French veranda doors, teak panels |
| `lights` | 132 | 2200K sodium bazaar posts, heritage globe posts, cobra LEDs, shop/wall lamps |
| `vehicles` | 101 | Parked CNG autos, cargo autos, scooters, 108 ambulance, Tata Ace loaders |
| `kitchen_bath` | 76 | 200L blue HDPE dye drums, steel balti buckets, utility crates, borii sacks |
| `market` | 49 | Chai tapris, flower/bangle/fruit thelas, market stalls |
| `street` | 49 | Benches, bins, bollards, police barriers, handpumps |
| `signage` | 47 | Bazaar shop boards, doctor/lab/clinic boards, hoardings |
| `furniture` | 20 | Clinic waiting benches, church pews, verandah seating |
| `glass` | 11 | Amrapali Museum glass vitrine pedestals & manuscript table cases |
| `decor` | 4 | Twin brass sconces & interior heritage fixtures |
| `power_infra` | 3 | Utility poles & distribution transformers |

### By Chunk

| Chunk | Placements | Building Coverage (`G2`) | Road Coverage (`G4`) | Notes |
|---|---:|---:|---:|---|
| `c5_17` | 804 | 100.0% (338/338) | 100% (634/634) | Station Rd, Khasa Kothi Flyover, Ram Mandir Rd |
| `c5_18` | 733 | 99.5% (219/220) | 100% (657/657) | Hasanpura craft & dye lanes (1 justified demolition: `b153`) |
| `c5_19` | 614 | 99.5% (182/183) | 100% (504/505) | Acharya Shri Tulsi Setu, Jacob Rd (1 demolition: `b126`) |
| `c6_17` | 768 | 99.6% (223/224) | 100% (636/636) | MI Road west, Station Rd, Park St (1 demolition: `b74`) |
| `c6_18` | 752 | 99.6% (279/280) | 100% (444/445) | Ajmer Rd, Sanjay Marg, dye/print lanes (1 demolition: `b118`) |
| `c6_19` | 800 | 99.2% (257/259) | 100% (608/609) | **Sevyam - Dr BRC Hospital**, Ajmer Puliya (2 demolitions) |
| `c7_17` | 673 | 100.0% (253/253) | 100% (446/448) | MI Road showrooms, Church Rd |
| `c7_18` | 979 | 99.5% (381/383) | 99% (663/670) | **Hero:** Sagar Lake Ghat & Real Connect Church (2 demolitions) |
| `c7_19` | 748 | 100.0% (252/252) | 100% (609/609) | Sardar Patel Rd, Prithviraj Rd bungalows |
| `c8_17` | 683 | 100.0% (172/172) | 100% (729/730) | Chameliwala Market, MI Road, Sansar Chandra Rd |
| `c8_18` | 641 | 100.0% (167/167) | 100% (554/555) | **Hero:** Amrapali Museum, Ashok Marg, Panch Batti |
| `c8_19` | 596 | 100.0% (280/280) | 100% (376/376) | Prithviraj Rd, Subhash Marg studios |
| `c9_17` | 875 | 100.0% (363/363) | 100% (487/487) | **Full Gospel Church**, MI Road east, Chameliwala Market |
| `c9_18` | 638 | 100.0% (180/180) | 100% (445/445) | Ahinsa Circle, Ashok Marg, Lajpat Marg |
| `c9_19` | 449 | 100.0% (137/137) | 100% (278/278) | Prithviraj Rd, Tilak Marg (stitches east to `z30`) |

---

## 4. Gate Output

- `python3 tools/part2/qa_zones.py --zone z29` → **EXIT 0 (`PASS (0 errors), 18 warning(s)`)**
  - `G0 zone.json schema`: **0 errors, 0 warnings**
  - `G1 catalog-only`: **0 errors, 0 warnings**
  - `G2 coverage`: **0 errors, 8 warnings** (8 justified demolitions out of 3,691 buildings; 99.8% total coverage)
  - `G3 physical`: **0 errors, 0 warnings** (0 AABB overlaps, 0 buried/floating, 0 scale/bounds errors)
  - `G4 roads`: **0 errors, 10 warnings** (99.9% road sample coverage; 10 minor 8.1–10.0 m seam gaps out of 8,079 samples)
  - `G5 dossier`: **0 errors, 0 warnings** (all 15 chunks documented, 0 template-similarity warnings)
  - `G6 handmade heuristics`: **0 errors, 0 warnings** (0 repetition, 0 variant-run, 0 grid-snap warnings)
- `npm run build` (Node v22.14.0, Next.js 16.5.1 Turbopack + TypeScript) → **EXIT 0**

---

## 5. Visual QA Captures (`research/qa/part2-z29/`)

12 live in-game captures (1280×720, WebGL SwiftShader, `capture-stats.json` included) covering **day (`10:30`) / golden (`17:18`) / night (`21:30`) × 2 hero chunks × 2 regular chunks**:
- `c8_18_amrapali_{day,golden,night}.png` — Hero: Amrapali Museum & Ashok Marg
- `c7_18_sagar_church_{day,golden,night}.png` — Hero: Sagar Lake Ghat & Real Connect Church
- `c5_18_hasanpura_{day,golden,night}.png` — Regular: Hasanpura Block-Print & Dye Craft Lanes
- `c9_17_mi_road_{day,golden,night}.png` — Regular: MI Road, Chameliwala Market & Full Gospel Church

---

## 6. Edge Decisions & Orchestrator Notes (Honesty > Polish)

1. **Border Stitching:** Internal chunk seams (`c5↔c6`, `c6↔c7`, `c7↔c8`, `c8↔c9`, `17↔18↔19`) were deduplicated to eliminate 70 cross-chunk road AABB overlaps while preserving 99.9% G4 coverage. Outer road centerlines continue to within 2 m of `z=2800` (`z27`), `x=-2000` (`z28`), `x=0` (`z23`/`z30`), and terminate cleanly at the south map edge `z=4000`.
2. **Honest Visual Weaknesses Left for Polish (Work31–35):**
   - **Facade vs. Enclosed Massing:** Because the Part-1 catalog primarily provides 3m modular wall panels (`walls_gates.wall.*`) rather than full enclosed 3D building boxes/roof slabs, replacing footprints with single non-overlapping wall/arcade facades creates a lighter, open-facade skyline from elevated camera angles compared to neighboring procedural massing (visible across the `x=0` border in `c9_17_mi_road_golden.png`). Adding enclosed building-block/roof-slab kits in a shared polish pass would substantially increase volumetric density.
   - **Diagonal Road AABB Gaps:** Strict 2 cm rotated-AABB overlap rejection (`G3a`) prevents diagonal road modules from overlapping at their bounding-box corners, leaving small visible ground gaps between consecutive rotated road segments. A future OBB overlap test (or road-family seam tolerance) in `qa_zones.py` would allow seamless flush diagonal asphalt joins.
3. **Orchestrator Bug Note (`tools/part2/qa_zones.py` line 655):** When a procedural building footprint `b["p"]` is a nested polygon ring list (e.g., `c5_17` `b326..b337`) and is left uncovered (demolition warning), `qa_zones.py` crashes with `TypeError: unsupported operand type(s) for /: 'list' and 'float'`. We covered all 12 nested footprints in `c5_17` so `z29` passes cleanly without touching `tools/part2/qa_zones.py`, but flattening nested `b["p"]` in `qa_zones.py` is recommended for other zones.
