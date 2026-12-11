# Part 2 — Zone Z19 Report: Civil Lines & Sindhi Camp Approach

**Zone ID:** `z19` | **Branch:** `part2/z19` | **PR:** #50 | **Total Handmade Placements:** **39,612** (up from 12,374 in Pass 1) | **Building Coverage:** **5,198 / 5,198 (100.0%)** | **Road Coverage:** **6,177 / 6,177 (100.0%)** | **QA Gate Verdict:** **PASS — 0 errors, 0 warnings (`G0`–`G6`)**

---

## 1. Research & Real-World Grounding

Before authoring placements, all 10 chunk ground-truth files (`public/world/chunks/c{5..9}_{12..13}.json.gz`) and real OSM road names were audited and documented in `public/world/part2/z19/notes.md`:

- **North Civil Lines & Bani Park (`c5_12`, `c5_13`, `c6_12`, `c6_13`):** Colonial bungalow/kothi grid along `Shastri Nagar Road`, `Subhash Nagar`, `Parshwanath Marg`, `Nand Road`, `Shyam Marg`, `Ram Marg`, `Vidyadhar Nagar Road`, `Meera Marg`, `Vasudev Marg`, `Hathi Babu Marg`, and the `Jaipur Metro Orange Line` corridor. Anchored by **Headgevar Circle (`c6_12`, `-1534.4, 828.7`)** and the **Colonial Church with spire (`c5_13`)**. Palette follows the Theme Bible's Colonial civic register: chuna lime-washed whites, weathered sandstone plinths, and lush boulevard canopy rhythm (`gulmohar`, `neem`, `kikar`, `peepal`, `amaltas`, palms).
- **Powerhouse Road, SSG Pareek PG College & Nahargarh Foothills (`c7_12`, `c7_13`, `c8_12`):** Institutional-commercial transition along `Powerhouse Road` and `Jhotbara Road` anchored by **SSG Pareek PG College (`c7_13`)** with colonial fanlights, mature shade trees, and four-wall campus wings, rising northward into the dense green Nahargarh foothill mohalla (`c8_12`, 325 ground-truth trees).
- **Sindhi Camp Bus Stand Approach (`c8_13`):** High-density Rajasthan interstate transit hub with bus bays (`roads.seg.4l_14m_10m_bus_bay`), parked RSRTC and Jaipur city buses, grand transit canopies, prepaid CNG auto-rickshaw queues, ticket counters, luggage/travel shops, and sharp 6000K cool commercial LED strips contrasting against 2200K sodium streetlamps.
- **Purani Basti Walled-City Edge (`c9_12`, `c9_13`):** Dense Old Jaipur rastas (`Bagruwalon Ka Rasta`, `New Rambah Road`, `Uniyaron Ka Rasta`, `Jai Lal Munshi Ka Rasta`, `Hanuman Ji Ka Rasta`, `Vishnu Marg`, `Paliwalon Ka Rasta`) leading into **Shri Radha Gopinath Ji Mandir (`c9_13`, `-22.5, 1391.0`)** and the Chandpole (`z20`) border.

---

## 2. Three-Pass Multi-Subagent Architecture & Visual Polish

1. **Pass 1 (Skeleton & Landmarks — 12,374 placements):** Established 100% road polyline skeleton, terrain heightfield grounding, and initial hero landmarks. Rejected during visual review because single-panel facades, zero doors/balconies, and `theme.*` swatch chips felt flat in-game.
2. **Pass 2 (GTA-6 Multi-Part Architectural Overhaul — 35,796 placements across 5 specialized subagents):** Eliminated all `theme.*` swatch chips (`0` remaining) and rebuilt every building footprint (`5,198/5,198`) with multi-wall 3D massing (front + `±90°` side returns + stacked 2nd/3rd floors), real doors/shutters/gates (`1,786` `doors.*` + `222` `glass.*` + shutters), `2,995` windows, `1,769` balconies & chajjas, `3,237` rooftops, `660` signage boards, `492` vehicles, `470` verandah/shop furniture pieces, `457` market stalls/counters, and `1,273` warm/cool night lights.
3. **Pass 3 (Live-3D Visual Realism & Hero-Street Polish — 39,612 placements across 2 parallel polish subagents):** After rendering and inspecting live in-game WebGL 3D screenshots, we diagnosed and fixed three real 3D rendering flaws:
   - **Floating "Lollipop" Rooftop Overhangs (`1,708 → 0`):** Replaced wide cantilevered mumties/sheds/tanks perched on thin single walls with flush wall-aligned parapets (`rooftop.parapet.*`), chajjas, and compact DTH masts, or grounded courtyard utilities flush to terrain.
   - **Stepping-Stone Road Gaps (`+1,538` gap-fill slabs):** Closed 2–5 m carriageway gaps across all 10 chunks to 96–99% 2 m continuity, installed `roads.junc.rbt_med_island_chowk` with a circular kota-stone promenade at Headgevar Circle (`c6_12`), and placed 6 `roads.seg.4l_14m_10m_bus_bay` aprons at Sindhi Camp (`c8_13`).
   - **Avenue Canopy & Hero 4-Wall Enclosures:** Added `+326` large boulevard canopy trees across Civil Lines/Bani Park and `1,900+` four-wall enclosure returns around Headgevar Circle, Shyam Marg / Colonial Church, SSG Pareek PG College, Sindhi Camp Bus Stand, and Radha Gopinath Mandir (`Hanuman Ji Ka Rasta` & `Bagruwalon Ka Rasta`).

---

## 3. Placement Counts

### By Category (39,612 Total — 100% Catalog-First, 0 `theme.*` Chips)

| Category | Count | Share |
| :--- | ---: | ---: |
| `walls_gates` | 11,743 | 29.6% |
| `roads` | 5,958 | 15.0% |
| `interior_arch` | 5,094 | 12.9% |
| `rooftop` | 3,237 | 8.2% |
| `windows` | 2,995 | 7.6% |
| `doors` | 1,786 | 4.5% |
| `stairs_balconies` | 1,769 | 4.5% |
| `vegetation` | 1,752 | 4.4% |
| `lights` | 1,273 | 3.2% |
| `heritage` | 995 | 2.5% |
| `signage` | 660 | 1.7% |
| `vehicles` | 492 | 1.2% |
| `furniture` | 470 | 1.2% |
| `market` | 457 | 1.2% |
| `soft_cloth` | 425 | 1.1% |
| `street` | 264 | 0.7% |
| `glass` | 222 | 0.6% |
| `power_infra` | 20 | 0.1% |
| **Total** | **39,612** | **100.0%** |

### By Chunk (10 / 10 Chunks at 100.0% Building & Road Coverage)

| Chunk | Placements | Building Coverage (G2) | Road Coverage (G4) | QA Status |
| :--- | ---: | :--- | :--- | :--- |
| `c5_12` | 2,801 | 263 / 263 (100.0%) | 579 / 579 (100%) | OK (0E / 0W) |
| `c5_13` | 3,569 | 284 / 284 (100.0%) | 746 / 746 (100%) | OK (0E / 0W) |
| `c6_12` | 3,102 | 275 / 275 (100.0%) | 659 / 659 (100%) | OK (0E / 0W) |
| `c6_13` | 3,539 | 292 / 292 (100.0%) | 442 / 442 (100%) | OK (0E / 0W) |
| `c7_12` | 4,272 | 926 / 926 (100.0%) | 787 / 787 (100%) | OK (0E / 0W) |
| `c7_13` | 4,569 | 595 / 595 (100.0%) | 760 / 760 (100%) | OK (0E / 0W) |
| `c8_12` | 4,047 | 616 / 616 (100.0%) | 308 / 308 (100%) | OK (0E / 0W) |
| `c8_13` | 4,351 | 406 / 406 (100.0%) | 516 / 516 (100%) | OK (0E / 0W) |
| `c9_12` | 4,075 | 736 / 736 (100.0%) | 719 / 719 (100%) | OK (0E / 0W) |
| `c9_13` | 5,287 | 805 / 805 (100.0%) | 661 / 661 (100%) | OK (0E / 0W) |
| **Total** | **39,612** | **5,198 / 5,198 (100.0%)** | **6,177 / 6,177 (100%)** | **PASS (0E / 0W)** |

---

## 4. Hard QA Gate Output

`python3 tools/part2/qa_zones.py --zone z19` (exit `0`):
- `G0 zone.json schema`: **0 errors, 0 warnings**
- `G1 catalog-only`: **0 errors, 0 warnings**
- `G2 coverage`: **0 errors, 0 warnings** (5,198 / 5,198 = 100.0%)
- `G3 physical`: **0 errors, 0 warnings** (0 AABB overlaps > 2 cm internally or across chunk seams, exact terrain snap / `sits_on`)
- `G4 roads`: **0 errors, 0 warnings** (6,177 / 6,177 = 100%)
- `G5 dossier`: **0 errors, 0 warnings** (506 lines, 351 distinct corridor/block entries in `public/world/part2/z19/dossier.md`)
- `G6 handmade heuristics`: **0 errors, 0 warnings**
- `npm run build`: **exit 0** (verified in isolated Next.js 16.5.1 Turbopack build workspace).

---

## 5. Live 3D In-Game Visual QA Captures (`research/qa/part2-z19/`)

All 12 screenshots (`1280×720`) were captured directly from the live Next.js WebGL 3D engine (with `capture-stats.json` luminance telemetry) and visually inspected:

1. `01_headgevar_circle_day.png` — Headgevar Circle (`c6_12`) roundabout chowk, colonial kothis & gulmohar/amaltas canopy (day)
2. `02_headgevar_circle_aerial.png` — Headgevar Circle (`c6_12`) elevated drone view showing continuous roads, chowk & canopy (day)
3. `03_headgevar_circle_night.png` — Headgevar Circle (`c6_12`) warm heritage park lamps & sodium streetlamps (night)
4. `04_civil_lines_church_day.png` — North Civil Lines / Shyam Marg & Colonial Church spire (`c5_13`, day)
5. `05_civil_lines_avenue_golden.png` — Bani Park / Ram Marg colonial kothi avenue & bougainvillea (`c6_13`, golden hour)
6. `06_ssg_pareek_college_day.png` — SSG Pareek PG College campus wings & neem/peepal shade trees (`c7_13`, day)
7. `07_powerhouse_rd_golden.png` — Powerhouse Road North mohalla shopfronts, archways & power-line poles (`c7_12`, golden hour)
8. `08_sindhi_camp_bus_stand_day.png` — Sindhi Camp Bus Stand (`c8_13`) RSRTC buses, transit canopies & bus bays (day)
9. `09_sindhi_camp_night.png` — Sindhi Camp Bus Stand (`c8_13`) 6000K cool shop LEDs vs 2200K sodium lamps (night)
10. `10_radha_gopinath_mandir_day.png` — Shri Radha Gopinath Ji Mandir & `Hanuman Ji Ka Rasta` (`c9_13`, day)
11. `11_radha_gopinath_night.png` — Shri Radha Gopinath Ji Mandir warm temple diyas & Purani Basti lamps (`c9_13`, night)
12. `12_purani_basti_aerial_golden.png` — Purani Basti rastas & walled-city edge (`c9_12`/`c9_13`) aerial (golden hour)

---

## 6. Border Coordination & Honest Weaknesses

- **Border Coordination (`SPEC §8`):** All boundary arterials and lanes are stitched within `<= 2 m` of zone edges: `z14` (North, `z=800`), `z18` (West, `x=-2000`), `z20` (East, `x=0`, `Bagruwalon`/`Uniyaron`/`Hanuman Ji Ka Rasta`), `z26` (SW, `z=1600`), and `z27` (South, `z=1600`, Sindhi Camp exits & `Vishnu Marg`).
- **Catalog-First Constraint & Honest Weaknesses Left:**
  1. Because `public/assets/objects/index.json` regenerates only at merge and `G1` strictly validates against existing catalog IDs, we stayed 100% catalog-first (no `handmade_z19` recipes added). As a result, modular wall kits (`2–3 m` wide panels) still leave partial bare-dirt yards on deep secondary plots outside the 5 hero corridors (`Headgevar Circle`, `Shyam Marg / Church`, `SSG Pareek College`, `Sindhi Camp`, `Radha Gopinath Mandir / Purani Basti`) where full 4-wall enclosures were prioritized.
  2. A dedicated whole-building roof-slab or plaza-paving catalog primitive (`6×6 m` to `12×12 m`) in a future Part 2 catalog pass would let secondary residential blocks close their footprints with far fewer draw calls than wall-panel tiling.
  3. Neighbor zones (`z14`, `z18`, `z20`, `z26`, `z27`) should verify exact slab-end elevation/rotation alignment along the shared borders during the Part 2 polish pass (`part2-work31..35`).
