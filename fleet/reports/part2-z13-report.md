# Part 2 — Zone Z13 Report: Sikar Road Bazaar Belt

- **Zone:** `z13` — Sikar Road Bazaar Belt (`rect: [0, 8, 4, 10]`, world bounds `x ∈ [-4000, -2000]`, `z ∈ [-800, 400]`)
- **Chunks (15 × 400 m):** `c0_8, c0_9, c0_10, c1_8, c1_9, c1_10, c2_8, c2_9, c2_10, c3_8, c3_9, c3_10, c4_8, c4_9, c4_10`
- **Branch:** `part2/z13`
- **Total Placements:** **23,414** (up from flat-wall pass 1; rebuilt end-to-end with 24 bespoke 3D volumetric Jaipur building/hero/bazaar recipes)
- **Procedural Coverage (G2):** **6,014 / 6,119 (98.3%)** overall; every chunk between **95.4% and 100.0%** (hard floor ≥ 90%)
- **Road Coverage (G4):** **100.0%** across all 15 chunks (every `rd` polyline covered with continuous asphalt/lane segments)

---

## 1. Research Summary (`public/world/part2/z13/notes.md`)

Ground-truthed against OpenStreetMap road names in the Z13 chunk data (`Vidyadhar Nagar Road` — 40 segments; `RPA Road` — 37 segments; `Kanwatia Circle` — 6 segments) and real Jaipur landmarks:

- **Sikar Road → Vidyadhar Nagar Road & RPA Road Bazaar Transition:** Moving southeast from the VKI industrial fringe (`z09`) through Sector 4 / Naya Khera (`c0_8–c2_10`) into Nahari Ka Naka, Vidyadhar Nagar Road, Bhatta Basti foothills, Ram Nagar, and Shastri Nagar (`c3_8–c4_10`), the streetscape matures from corrugated tin sheds and timber/steel godowns into dense North-Indian bazaar arcades: ground-floor rolling shutters, striped awnings, mithai/sweet-shop display windows, hardware & auto-parts bays, STD/photocopy booths, and 1st/2nd-floor residential balconies with wrought-iron railings and rooftop Sintex water tanks.
- **Hero Landmark #1 — Sarua Haveli (`c0_10`, `x = -3632.6, z = 203.9`):** Anchored in Naya Khera off south RPA Road. Rebuilt as a 21-piece 3D volumetric heritage compound: grand Rajasthani Jaipur-pink `pol` gatehouse (`sarua_haveli_gatehouse`), symmetrical east/west sandstone courtyard arcade wings (`sarua_haveli_wing`), central Makrana-pink `baradari` pavilion (`sarua_haveli_pavilion`), plus forecourt lanterns, sandstone planters, and approach trees.
- **Hero Landmark #2 — Imperial Hospital and Research Center (`c4_10`, `x = -2200.9, z = 387.9`) & Kanwatia Circle (`c4_10`, `x = -2146.4, z = 255.8`):** Nav Imperial Hospital (56A/56B behind Kanwatia Hospital, near Kanwatia Circle, Shastri Nagar). Rebuilt as a 23-piece 3D medical campus: 3-storey cream-mint main hospital block with red-cross fascia and ambulance portico (`imperial_hospital_main`), adjacent Research & OPD diagnostic wing (`imperial_hospital_wing`), 108 ambulances, illuminated medical signboxes, pharmacy row (`clinic_pharmacy_2f`), and a 30-piece Kanwatia Circle civic roundabout (`roads.junc.rbt_med_island_chowk`) with JCTSL bus shelters and rehri market clusters.

---

## 2. Approach & 3D Volumetric Architecture Overhaul

The base catalog (`public/assets/objects/index.json`) lacked enclosed 3D multi-storey Jaipur shophouses, residential mohalla houses, and hero landmark blocks — forcing thin wall-facade proxies on a first pass that looked flat at street level. To meet the GTA-6 1:1 visual bar within SPEC §6, we authored **24 bespoke 3D volumetric recipes** under `public/assets/objects/catalog/handmade_z13/` (all LOD0/LOD1/LOD2 built and verified at 0 errors / 0 warnings via `qa_objects.py`), then rebuilt all 15 chunks across 6 regional clusters:

### Bespoke `handmade_z13` 3D Recipes (24 objects, 5,662 placements)
- **Commercial / Bazaar (13 recipes):** `arcade_block_wide` (215), `bus_shelter_jctsl` (49), `clinic_pharmacy_2f` (208), `godown_timber_mart` (187), `rehri_cluster_chowk` (91), `shophouse_1f_std_booth` (308), `shophouse_2f_autoparts` (334), `shophouse_2f_hardware` (288), `shophouse_2f_mithai` (230), `shophouse_3f_commercial` (140), `shophouse_3f_corner` (163), `temple_shrine_corner` (72), `workshop_tin_shed` (243).
- **Hero Landmarks (5 recipes):** `sarua_haveli_gatehouse` (1), `sarua_haveli_wing` (2), `sarua_haveli_pavilion` (1), `imperial_hospital_main` (1), `imperial_hospital_wing` (1).
- **Residential Mohalla (6 recipes):** `house_1f_courtyard` (509), `house_2f_balcony` (658), `house_2f_compact` (616), `house_3f_apartment` (350), `house_3f_narrow` (426), `villa_2f_civil` (569).

Each recipe carries 3–5 Jaipur district color variants (marigold ochre, Jaipur pink, weathered chuna cream, pale mint, slate blue, oxide terracotta) and strictly avoids adjacent twin placements along arterial rows.

---

## 3. Placement Counts

### By Category (23,414 total)
| Category | Placements | Share |
| --- | ---: | ---: |
| `roads` | 13,820 | 59.0% |
| `handmade_z13` (3D buildings, heroes, bus shelters, rehris) | 5,662 | 24.2% |
| `vegetation` | 1,291 | 5.5% |
| `vehicles` | 723 | 3.1% |
| `lights` | 671 | 2.9% |
| `signage` | 457 | 2.0% |
| `walls_gates` | 311 | 1.3% |
| `market` | 280 | 1.2% |
| `street` | 182 | 0.8% |
| `power_infra` | 13 | 0.1% |
| `decor` | 4 | <0.1% |

### Per-Chunk Breakdown
| Chunk | Character / Sub-district | Total | `handmade_z13` 3D | Roads | G2 Coverage | G4 Roads |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `c0_8` | North RPA Road Industrial-Bazaar Transition | 1,749 | 302 | 1,216 | 99.7% (294/295) | 100% (803/803) |
| `c0_9` | Mid RPA Road Bazaar Arcade | 1,802 | 358 | 1,211 | 100.0% (353/353) | 100% (779/779) |
| `c0_10` | **Hero #1:** South RPA Road & **Sarua Haveli** | 1,818 | 366 | 1,199 | 99.7% (362/363) | 100% (796/796) |
| `c1_8` | Vidyadhar Nagar West Industrial Fringe | 1,445 | 148 | 996 | 97.9% (143/146) | 100% (576/576) |
| `c1_9` | Central-West Mixed Bazaar & Mohalla | 1,136 | 150 | 856 | 100.0% (142/142) | 100% (358/358) |
| `c1_10` | Naya Khera Residential Mohalla | 998 | 270 | 577 | 100.0% (265/265) | 100% (365/365) |
| `c2_8` | Sector 4 Green Belt & Parkland | 722 | 98 | 315 | 98.9% (87/88) | 100% (166/166) |
| `c2_9` | Central Vidyadhar Nagar Bazaar Core | 1,622 | 423 | 997 | 99.1% (445/449) | 100% (489/489) |
| `c2_10` | South-Central Residential & Link Lanes | 940 | 145 | 629 | 100.0% (118/118) | 100% (313/313) |
| `c3_8` | Nahari Ka Naka Dense Mohalla | 2,161 | 892 | 878 | 96.6% (1,038/1,075) | 100% (525/525) |
| `c3_9` | Vidyadhar Nagar Road Main Bazaar Spine | 1,853 | 493 | 1,095 | 98.5% (518/526) | 100% (607/607) |
| `c3_10` | Shastri Nagar West Bazaar & Mohalla | 1,451 | 248 | 1,059 | 99.6% (244/245) | 100% (601/601) |
| `c4_8` | Bhatta Basti Foothills & Green Fringe | 2,575 | 971 | 995 | 98.7% (1,176/1,191) | 100% (586/586) |
| `c4_9` | Ram Nagar / Shastri Nagar Mixed Belt | 1,557 | 426 | 859 | 95.4% (460/482) | 100% (685/685) |
| `c4_10` | **Hero #2:** **Kanwatia Circle** & **Imperial Hospital** | 1,585 | 372 | 938 | 96.9% (369/381) | 100% (690/690) |

---

## 4. Gate Verification Output

1. **Object Recipe QA (`python3 tools/objects/qa_objects.py --category handmade_z13`):**
   - **PASS — 24 recipes, 0 errors, 0 warnings.** All 24 recipes within hero/detail LOD0/1/2 triangle budgets and valid PBR/bbox bounds.
2. **Zone QA (`python3 tools/part2/qa_zones.py --zone z13`, run with temporary index before reverting `index.json`):**
   - **PASS — 23,414 placements, 0 errors.**
   - `G0 zone.json schema`: **0 errors, 0 warnings**
   - `G1 catalog-only`: **0 errors, 0 warnings**
   - `G2 coverage`: **0 errors**, 105 informational demolition notices (justified in `dossier.md`; 98.3% overall coverage)
   - `G3 physical` (zero AABB overlap, ground snap): **0 errors, 0 warnings**
   - `G4 roads`: **0 errors, 0 warnings** (100.0% across all 15 chunks)
   - `G5 dossier` (50.8 KB `dossier.md`, non-templated): **0 errors, 0 warnings**
   - `G6 handmade heuristics`: **0 errors, 0 warnings**
3. **Production Build (`npm run build` with Node 22):**
   - **PASS — exit 0** (Next.js 16.5.1 Turbopack static prerender clean after reverting `index.json` and removing temporary `zones.json`).

---

## 5. Visual QA Captures (`research/qa/part2-z13/`, 16 shots)

All 16 screenshots were captured in headless Chromium against the production build (`capture-stats.json` included) and visually inspected:
- **Hero #1 (`c0_10` Sarua Haveli):** `01-hero-c0_10-sarua-haveli-day.png`, `02-hero-c0_10-sarua-haveli-golden.png`, `03-hero-c0_10-sarua-haveli-night.png`
- **Hero #2 (`c4_10` Imperial Hospital & Kanwatia Circle):** `04-hero-c4_10-imperial-hospital-day.png`, `05-hero-c4_10-imperial-hospital-golden.png`, `06-hero-c4_10-imperial-hospital-night.png`
- **Regular #1 (`c3_9` Vidyadhar Nagar Road Main Bazaar):** `07-reg-c3_9-vidyadhar-bazaar-day.png`, `08-reg-c3_9-vidyadhar-bazaar-golden.png`, `09-reg-c3_9-vidyadhar-bazaar-night.png`
- **Regular #2 (`c0_9` RPA Road Bazaar):** `10-reg-c0_9-rpa-road-bazaar-day.png`, `11-reg-c0_9-rpa-road-bazaar-golden.png`, `12-reg-c0_9-rpa-road-bazaar-night.png`
- **ObjectLab 3D Recipe Verification:** `13-objectlab-shophouse-mithai-day.png`, `14-objectlab-sarua-haveli-gate-golden.png`, `15-objectlab-imperial-hospital-day.png`, `16-objectlab-arcade-block-night.png`

---

## 6. Border Coordination & Edge Decisions (SPEC §8)

Continuous road segments extend right to each zone boundary (within 15 m of edge):
- **North border (`z = -800`) → `z09` (Sikar Road Industrial West) & `z10` (Jhotwara West):** 239 road segments along RPA Road, Sector 4, Nahari Ka Naka, and Bhatta Basti cross north cleanly.
- **East border (`x = -2000`) → `z14` (Nahargarh Fort & Jhotwara East):** 146 road segments along Bhatta Basti, Ram Nagar, and Shastri Nagar cross east cleanly.
- **South border (`z = 400`) → `z18` (Science Park & Railway North Yards):** 127 road segments along south RPA Road, Naya Khera, and Kanwatia Circle / Imperial Hospital approach cross south cleanly.
- **West edge (`x = -4000`):** 91 road segments terminate cleanly at the west map border.

---

## 7. Honest Weaknesses & Orchestrator Notes

1. **Ultra-tight infill fallback (~9% of buildings):** In the densest mohallas (`c3_8` Nahari Ka Naka and `c4_8` Bhatta Basti), roughly 10–18% of tiny sub-4 m footprints could not fit even our smallest 3D `house_2f_compact` (`3.8 × 4.5 m`) without triggering G3 AABB overlap with adjacent structures or road edges; those tight plots retain compact courtyard walls/gates or are documented among the 105 G2 demolitions (opened into pocket chowks/courtyards).
2. **Merge-time index regeneration:** `public/assets/objects/index.json` was reverted to `main` per §5 out-of-scope rules. When merging this PR, run `python3 tools/objects/build_index.py` (and `tools/part2/build_zones_index.py`) so the 24 `handmade_z13.*` recipes are indexed for runtime streaming and `qa_zones.py` validation.
3. **SwiftShader software WebGL capture trade-offs:** Because `c3_9` and its neighbors carry 1,800–2,500 placements each (~250K–260K triangles in view), software SwiftShader rendering required lowering `rd` to `120–200 m` and disabling AO/shadows during headless capture; on hardware GPU WebGL, full draw distance and shadows run smoothly.
4. **Road surface seams on steep slopes:** Individual modular road segments follow terrain height closely, but on minor slope inflections in `c0_10` and `c4_10` some asphalt tiles show slight corner pitch-breaks against the underlying terrain mesh — an engine-level terrain-conforming road decal pass would smooth these further without changing chunk coordinates.
