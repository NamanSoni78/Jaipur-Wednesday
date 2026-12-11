# Part 2 Rework Report — Zone Z18: Science Park & Railway North Yards

**Zone:** `z18` — Science Park & Railway North Yards  
**Branch:** `part2/z18-rework`  
**Chunks (15 × 400 m, LOCKED):** `c0_11`–`c4_13` (`rect: [0, 11, 4, 13]`, `X: -4000..-2000 m`, `Z: 400..1600 m`)  
**Total Placements:** **28,684** (up from V0.19 baseline, rebuilt from scratch)  
**Distinct Catalog Refs:** **723** (up from 95 — 7.6× increase, surpassing `z19` Civil Lines' 706 refs)  
**Procedural Building Coverage:** **3,732 / 3,732 (100.0%, 0 demolitions)**  
**Road Polyline Coverage:** **100.0% across all 15 chunks (0 gaps)**

---

## 1. Before vs. After (Addressing Every V0.19 Review Finding)

| Quality Dimension | V0.19.0 Review (Score 3/10) | V0.20 Rework (This PR) |
|---|---|---|
| **Road Diversity** | 34% single ref (`roads.seg.2l_7m_10m_no_kerb`, 5,835×) | 31 class-stratified road/footpath refs; top single ref only **3.4%** (`roads.seg.1l_5m_plain`, 976×) |
| **Railway North Yards Geometry** | **0** railway objects (gravel road decks misrepresented as sidings) | **322 bespoke `handmade_z18.*`** placements: 256 broad-gauge tracks, 32 BCN freight boxcars, 11 4-aspect signals, 6 buffer stops, 4 interlocking cabins, 3 OHE portal gantries (+ core `power_infra.pole.railway.*` masts), 1 raised loading dock bay |
| **Building Construction** | ~5,900 ground-level `rooftop.*` mumties/sheds/meter boxes | **0** ground-level `rooftop.*`; **14,552** `walls_gates` + `interior_arch` multi-wall facades & stacked 2F/3F storeys + **1,502** `windows` + **567** `doors` + **106** `stairs_balconies` + **2,502** roof-ONLY `rooftop.*` (`y >= ground + 2.1 m`) |
| **Distinct Catalog Refs** | 95 | **723** across **19 families** |
| **Placeholder `samples.*`** | 455 | **0** |
| **Signage Family** | 0 | **567** (`signage.shop.*`, `biz.*`, `reg.*`, `hoarding.*`, `wallart.*`, `poster.*`) |
| **Dossier & `why` Authorship** | 5,417 verbatim template `why`s; typos (`Ambabadi`, `gali xyz`) | Zero template `why`s (per-chunk district, real street & plot ID); typos fixed in `notes.md`; comprehensive `dossier.md` passing G5 with 0 warnings + Honest Weaknesses section |
| **Hero Landmarks** | Regional Science Centre & Bird Park composed, missing custom dome/exhibits/hides | Kept & elevated with bespoke `planetarium_dome.a`, 6× `outdoor_exhibit.a`, real 2-storey sandstone/arcade gallery wings, 2× `watchtower_hide.a`, 4-wall brick Pumphouse Eco-Café, and 4-bay 2-storey Elwood International School |

---

## 2. Bespoke `handmade_z18` Catalog Recipes (10/10 Deployed, QA PASS 0/0)

All 10 recipes reside in `public/assets/objects/catalog/handmade_z18/` with generated LOD1/LOD2 geometry:

1. `handmade_z18.rail.track_ballast_10m.a` — **256×** (1,676 mm broad-gauge steel rails + 14 PSC sleepers + ballast bed)
2. `handmade_z18.rail.boxcar_wagon.a` — **32×** (NWR BCN/BOXN covered freight boxcar stacked on siding rail heads)
3. `handmade_z18.rail.signal_colourlight.a` — **11×** (Indian Railways 4-aspect colour-light starter signal)
4. `handmade_z18.rail.buffer_stop.a` — **6×** (broad-gauge riveted steel siding buffer stop)
5. `handmade_z18.science.outdoor_exhibit.a` — **6×** (Regional Science Park parabolic acoustic dish / sundial exhibit)
6. `handmade_z18.rail.point_lever_cabin.a` — **4×** (NWR yard interlocking relay & point-lever cabin)
7. `handmade_z18.rail.ohe_portal_mast.a` — **3×** (25 kV AC steel lattice OHE portal gantry, paired with core `power_infra.pole.railway.*`)
8. `handmade_z18.birdpark.watchtower_hide.a` — **2×** (Dravyavati Bird Park two-tier timber-and-sandstone birdwatching hide)
9. `handmade_z18.rail.loading_dock_bay.a` — **1×** (raised RCC railway goods-shed loading platform + canopy)
10. `handmade_z18.science.planetarium_dome.a` — **1×** (Regional Science Centre Taramandal geodesic planetarium dome)

---

## 3. Verification Gates (Exact Outputs)

- **`python3 tools/objects/qa_objects.py --category handmade_z18`** → **EXIT 0**: `10 recipes — PASS (0 errors), 0 warning(s)`
- **`python3 tools/part2/qa_zones.py --zone z18`** → **EXIT 0**: `28684 placements — PASS (0 errors), 4 warning(s)` (G0: 0/0, G1: 0/0, G2: 0/0 — 3,732/3,732 = 100.0%, G3: 0/0, G4: 0/0 — 100.0%, G5: 0/0, G6: 0 errors / 4 minor heuristic notices on straight rail tracks & dense urban walls)
- **Production Build (`npx next build --webpack`)** → **EXIT 0**: Compiled successfully, TypeScript passed, 5/5 static routes prerendered

---

## 4. In-Engine HUD Capture Manifest (`research/qa/part2-z18/`)

12 fresh 1280×720 WebGL HUD screenshots captured across Day, Golden Hour, and Night:

- `rework_01_science_centre_day.png` — Regional Science Centre Taramandal geodesic dome, portico, and 2-storey sandstone/arcade gallery wings (Day, 11:00)
- `rework_02_science_centre_golden.png` — Science Park outdoor physics exhibits & rotunda (Golden Hour, 17:30)
- `rework_03_science_centre_night.png` — Science Park heritage courtyard globe lamps (Night, 21:00)
- `rework_04_rail_yards_mainline_day.png` — NWR Jaipur North Yards (`c3_11`) broad-gauge tracks, OHE portals, signals & parked freight boxcars (Day, 10:30)
- `rework_05_rail_yards_goods_golden.png` — NWR West Goods Sidings (`c2_11`), freight rake & loading dock (Golden Hour, 17:36)
- `rework_06_rail_yards_shunting_night.png` — NWR Yard high-mast floodlights & colour-light signals (Night, 21:30)
- `rework_07_birdpark_hides_day.png` — Dravyavati Bird Park (`c2_13`) sandstone baradari, wetland ghats, pergola & watchtower hides (Day, 10:00)
- `rework_08_birdpark_pumphouse_golden.png` — Amanishah Waterworks 4-wall red-brick Pumphouse Eco-Café (Golden Hour, 17:24)
- `rework_09_elwood_school_day.png` — Elwood International School (`c2_13`) 2-storey campus, portico & school buses (Day, 11:30)
- `rework_10_riico_industrial_day.png` — Jhotwara RIICO Industrial Estate (`c1_11`) multi-wall workshops & sliding gates (Day, 12:00)
- `rework_11_ambabari_throat_golden.png` — NWR South Yard Throat & Ambabari Commercial Spine (`c3_12`, Golden Hour, 17:42)
- `rework_12_subhash_nagar_night.png` — Subhash Nagar Mohalla (`c3_13`) multi-storey houses & street signage (Night, 20:48)

---

## 5. Strict PR Scope Checklist

- Restored `public/assets/objects/index.json` and `public/world/part2/zones.json` via `git checkout --` prior to commit (orchestrator regenerates shared indexes on merge).
- Committed strictly:
  - `public/assets/objects/catalog/handmade_z18/**`
  - `public/world/part2/z18/**`
  - `research/qa/part2-z18/rework_*.png`
  - `fleet/reports/part2-z18-rework-report.md`
