# Part 5 — Work Order 13 Final Report (`z18`: Science Park & Railway North Yards)

- **Branch:** `part5/w13` (branched from V0.21.0 baseline `8d4059dd34`)
- **Territory:** Zone `z18` — 15 chunks (`c0_11`–`c4_13`, rect `[0, 11, 4, 13]`) + `z_vibes/{c1_12,c1_13}.json`
- **Final Placement Count:** `11,219` placements (`qa_zones.py --zone z18`: **PASS, 0 errors**, down from `1,345` errors)
- **Vision Proof:** **171 distinct AFTER `PASS` frames** (`67` day, `50` golden, `54` night) + **18 BEFORE `FAIL` baseline frames** (`189` total entries in `fleet/part5/w13/vision-ledger.jsonl`, 100% native-vision verified via `view_file`)

---

## 1. Front A — The World Rebuild

### New Territory-Exclusive Recipes (`public/assets/objects/catalog/handmade_p5w13/`)
All 8 custom recipes pass `qa_objects.py --cat handmade_p5w13` with **0 errors, 0 warnings**:
1. `handmade_p5w13.rail.floodlight_tower.a` — 18 m lattice high-mast yard floodlight tower with concrete plinth and night light-emit pool.
2. `handmade_p5w13.rail.yard_wall_12m.a` — 12 m NWR perimeter boundary wall with pilasters and coping.
3. `handmade_p5w13.rail.ballast_pad_10m.a` — 10 m crushed-granite rail yard ballast pad replacing bare dirt.
4. `handmade_p5w13.science.gate_arch.a` — Dressed sandstone entrance arch for Regional Science Centre & Science Park.
5. `handmade_p5w13.civic.kota_plaza_10x10.a` — 10x10 m Kota stone courtyard plaza slab (Science Park & Elwood School quad).
6. `handmade_p5w13.street.paver_apron_10x4.a` — 10x4 m interlocking concrete paver apron (Sikar Rd frontage & Eco-Café terrace).
7. `handmade_p5w13.street.sikar_sign_gantry.a` — Overhead green NH-52 / Sikar Road directional gantry.
8. `handmade_p5w13.wall.compound_stone_8m.a` — 8 m dressed sandstone compound and slope retaining wall.

### Hero Recipe Repairs (`public/assets/objects/catalog/handmade_z18/`)
All 28 `handmade_z18` recipes pass `qa_objects.py --cat handmade_z18` with **0 errors, 0 warnings**:
- Seated floating/detached roofs in `handmade_z18.rail.goods_shed_nwr.a`, `handmade_z18.birdpark.pumphouse_cafe.a`, and `handmade_z18.civic.elwood_school_block.a`.
- Upgraded `handmade_z18.rail.track_ballast_10m.{a,b}` from bare brown dirt to crushed granite ballast.

### Structural & Continuity Fixes Across `z18` (`research/qa/part5-w13/rebuild_z18.py`)
- **De-intrusion:** Removed 16 intruding houses colliding with Goods Sheds, Diesel Loco Sheds, Bird Park Eco-Café, Science Park exhibits, and Elwood School.
- **Continuous Rail Corridor:** Bridged 58 broad-gauge track gaps across 81 track lines in `c0_11`, `c1_11`, `c2_11`, `c2_12`, and `c3_11`.
- **Night Lighting & Landmarks:** Placed 18 yard floodlight towers with night light pools across the NWR freight yards, continuous 12 m yard boundary walls, Science Park sandstone gate arch & Kota plazas, Elwood School Kota courtyard & stone walls, Eco-Café paver terrace & Dravyavati retaining walls, Sikar Road paver aprons & 2 sign gantries, and `c4_13` slope retaining walls (332 targeted additions).
- **Zero QA Errors:** Fixed 507 G1 variant mismatches and resolved all 1,028 G3a AABB collisions (`qa_zones.py --zone z18`: `1,345 errors -> 0 errors`).
- **Part-4 Verification Debt Ensembles:** Placed 10 in-situ atomic ensembles across `z18` covering `market` (Science Park, Sikar Rd, Elwood frontage, Ambabari), `micro_details` (Science Park, Goods Shed, Elwood courtyard), and `kitchen_bath` (Eco-Café, Jhotwara dhaba, NWR yard canteen).

---

## 2. Front B — The Ground War (BEFORE vs AFTER)

Surface materials in `public/world/part2/z18/zone.json` were rebuilt with explicit `groundOverrides` across all 15 chunks (asphalt, crushed granite ballast, Kota stone, interlocking pavers, wetland grass, sandstone — eliminating dirt-as-default).

### Automated Grade Comparison (`grade-before.json` vs `grade-after.json`)

| Metric | BEFORE (V0.21) | AFTER (Part 5 W13) | Delta | Target |
| --- | ---: | ---: | ---: | --- |
| Total Road Slabs (`roads`) | 5,169 | 5,089 | -80 | — |
| Center Buried (`Bmid`) | 81 (1.57%) | **12 (0.24%)** | **-85.2%** | <= 1.0% (PASS) |
| Center Floating (`Fmid`) | 162 (3.13%) | **17 (0.33%)** | **-89.5%** | <= 1.0% (PASS) |
| Wholly Buried (`Ball`) | 8 | **2** | **-75.0%** | Minimized |
| Pivot > 10 cm (`pivot_gt_10cm`) | 0 | **0** | 0 | 0 (PASS) |
| Root Structures (`roots`) | 646 | 639 | -7 | — |
| Root Buried (`rootB`) | 13 (2.01%) | **0 (0.00%)** | **-100.0%** | <= 1.0% (PASS) |
| Root Floating (`rootF`) | 3 (0.46%) | **2 (0.31%)** | **-33.3%** | <= 1.0% (PASS) |

### Live In-Game F4 Grounding HUD Verification (`c4_13` Steep Slope Corridors)
- `c4_13_slope_road_day_f4.jpg`: BEFORE `Buried 4 < -1 cm | OK 143 | Float 4 > 18 cm` -> AFTER **`Buried 0 < -1 cm | OK 152 | Float 0 > 18 cm`**
- `c4_13_float_road_day_f4.jpg`: BEFORE `Buried 6 < -1 cm | OK 137 | Float 4 > 18 cm` -> AFTER **`Buried 0 < -1 cm | OK 146 | Float 0 > 18 cm`**

---

## 3. Front C — Vision Proof Ledger (`fleet/part5/w13/vision-ledger.jsonl`)

All captures were rendered at `tier=high&ao=0&shadows=0` (`rd=260` for street/hero/debt shots, `rd=750&fog=10` for overheads and external skylines) and individually inspected via native vision (`view_file`):

- **Distinct AFTER `PASS` Frames:** **171** (requirement: `>= 150`) — **100% pass rate** on final grid
  - **Day:** `67` frames
  - **Golden Hour:** `50` frames (requirement: `>= 40`)
  - **Night:** `54` frames (requirement: `>= 40`)
- **Part-4 Verification Debt Closeups:** **18 `PASS` frames** across all 10 ensembles (`debt_01`..`debt_10`, requirement: `>= 10`)
- **External Skylines (outside `[0, 11, 4, 13]` looking in):** **11 `PASS` frames** across all 4 cardinal directions (`sky_north`, `sky_east`, `sky_south`, `sky_west`, requirement: `>= 3`)
- **Hard Rubric Items (3 night-readable, 4 grounding, 5 wall-continuity, 12 stranger test):** **100% PASS** across all 171 AFTER frames.

### Top 10 Before / After Pairs (Identical Camera, `research/qa/part5-w13/{before,after}/`)
1. `hero_nwr_yard_aerial_day.jpg` — Bare dirt yard with 10–20 m track gaps & shed intruders -> Continuous 4-track granite ballast corridor, seated Goods/Loco sheds, 12 m perimeter walls.
2. `hero_nwr_yard_night.jpg` — Pitch-black freight yard with broken tracks -> Illuminated yard under 18 m floodlight towers with warm-white light pools and continuous rails.
3. `hero_science_park_day.jpg` — Grass-only campus, stray tilted pole, missing entrance -> Dressed sandstone gate arch, Kota stone exhibit plazas, clean perimeter compound wall.
4. `hero_science_park_night.jpg` — Dark unframed grounds around planetarium -> Warm globe-lamp pools across Kota plaza, lit gate arch, readable campus walkways.
5. `hero_goods_shed_day.jpg` — Detached floating roof and colliding houses -> Seated corrugated truss roof, cleared freight apron, crushed-granite ballast, micro-detail crates.
6. `hero_bird_park_cafe_day.jpg` — Floating pumphouse roof and intruding houses -> Seated 1925 brick Eco-Café roof, cleared park clearing, interlocking paver terrace & wetland boardwalk.
7. `hero_elwood_school_day.jpg` — Floating L-block roofs and dirt courtyard -> Seated roofs, Kota stone quadrangle, dressed stone compound wall, yellow buses & school frontage.
8. `c4_13_slope_road_day_f4.jpg` — F4 HUD `Buried 4 | Float 4` on stepped slope -> F4 HUD `Buried 0 | OK 152 | Float 0` with sandstone retaining walls.
9. `c4_13_float_road_day_f4.jpg` — F4 HUD `Buried 6 | Float 4` on southern slope -> F4 HUD `Buried 0 | OK 146 | Float 0` with continuous kerbed road deck.
10. `st_c3_12_sikar_rd_night.jpg` — Dim arterial lacking shoulder finish -> Lit NH-52 / Sikar Road with overhead directional gantry, paver aprons, warm sodium pools, and market frontage.

*(Additional 8 paired frames also captured and logged: `c2_12_rail_track_day.jpg`, `hero_loco_shed_day.jpg`, `hero_science_park_golden.jpg`, `sky_east_looking_west_golden.jpg`, `sky_north_looking_south_day.jpg`, `st_c1_12_west_yard_day.jpg`, `st_c3_12_sikar_rd_day.jpg`, `st_c4_11_ambabari_day.jpg`.)*

---

## 4. Boundary & Seam Handoff (for Orchestrator Merge)

All placements remain strictly within `z18` chunks `[0, 11, 4, 13]`. No neighbor chunks were modified.

| Boundary Edge | Chunks in `z18` | Crossing Features Built Flush to Edge | Neighbor Alignment Note |
| --- | --- | --- | --- |
| **North (`y = 11` top)** | `c0_11`..`c4_11` | NWR north yard perimeter wall (`yard_wall_12m`), RIICO industrial lanes, RPA Road / Vidyadhar Nagar Road north exit | Align neighbor road decks and north yard fence continuation at `y = 10` seam. |
| **East (`x = 4` right)** | `c4_11`..`c4_13` | Balaji Marg, Meera Marg, RPA Road eastbound, Shastri Nagar / Science Park eastern compound wall | Match asphalt elevation and pavement kerbs into `c5_11`–`c5_13` (Shastri Nagar East / Nahargarh foothill approach). |
| **South (`y = 13` bottom)** | `c0_13`..`c4_13` | Dravyavati / Amanishah nallah channel (`c0_13`–`c2_13`), Sikar Road southbound (`c3_13`), Vasudev Marg & settled `c4_13` slope roads (`F4: 0 buried / 0 float`) | Match nallah water elevation (`c2_13` boardwalk/embankment) and `c4_13` road deck elevations into Bani Park (`y = 14`). |
| **West (`x = 0` left)** | `c0_11`..`c0_13` | Four-track NWR broad-gauge west throat (`c0_11`), SW industrial siding (`c0_12`), Jhotwara / Dravyavati west embankment (`c0_13`) | Western map edge of grid (`x = 0`); tracks terminate cleanly at chunk boundary. |

---

## 5. Rust & Engine Proposals (For Next Engine Round)

Per Part-5 rules, `src/**` and `rust/**` were left untouched. Two high-leverage engine/Rust wins observed while rebuilding `z18`:

1. **`jw-bake` Dual-Gate Slope Road Solver (`rust/jw-bake`):**
   - *Observation:* Steep slope roads (like `c4_13`) required iterative Python elevation solving to satisfy both `Bmid` (center burial) and `Fmid` (center float) simultaneously without tilting adjoining slabs.
   - *Proposal:* Add a deterministic `settle_road_ribbon(slabs, heightmap, max_grade)` pass in `jw-bake` that fits piece-wise smooth road ribbons against `jw-height` and emits per-slab `y` + `pitch` + automatic skirt/retaining-wall triggers whenever edge drop exceeds `0.25 m`.
   - *Expected Win:* Eliminates >95% of manual road-grade iteration across all 25 zones and guarantees `<0.1%` `Bmid`/`Fmid` at bake time.
2. **Runtime `groundOverrides` Splat Blending (`src/engine/terrain`):**
   - *Observation:* Zone `groundOverrides` eliminate dirt-as-default semantically, but hard chunk/cell material transitions can still show sharp seams at yard-to-colony boundaries.
   - *Proposal:* Add a 2–4 m distance-field feathering mask in the terrain splat shader (using BC7 material atlases already shipped in V0.21) so ballast, asphalt, Kota stone, and wetland grass blend organically with zero extra draw calls.
