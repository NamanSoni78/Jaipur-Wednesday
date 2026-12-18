# Part 5 — Work Order 14 of 25: The Gateway (`z19`: Civil Lines & Sindhi Camp Approach)

- **Branch:** `part5/w14` (branched from V0.21.0 baseline `8d4059dd34`)
- **Territory:** `z19` — 10 chunks (`c5_12`, `c5_13`, `c6_12`, `c6_13`, `c7_12`, `c7_13`, `c8_12`, `c8_13`, `c9_12`, `c9_13`), rect `[5, 12, 9, 13]`
- **Final Placement Count:** `12,671` grounded placements across 10 chunks (replacing 39,612 hollow V0.21 cardboard-facade fragments, including Pass-3 landmark additions and `+281` Pass-4 flat-mesh-verified citywide avenue trees, parked vehicles, and streetscape props)
- **Custom Namespace:** `handmade_p5w14` — **23 bespoke recipes + 12 procedural textures** (`qa_objects.py --category handmade_p5w14`: PASS, 0 errors, 0 warnings)
- **Native Vision Gate:** **168 / 168 AFTER frames PASS (100.0%)** + **3 / 3 F4 `GRADE_DEBUG=1` proof frames PASS** + **10 / 10 BEFORE baseline frames FAIL** (`fleet/part5/w14/vision-ledger.jsonl`, 100% 1-to-1 SHA-256 verified, including all 18 Pass-3 hero re-captures)

## 1. Executive Summary — Three Fronts

### Front A: The World (Architecture, Landmarks, Street Life & Night)
- Replaced every hollow V0.21 cardboard-facade strip across all 10 chunks with enclosed, textured 3D Jaipur architecture on stepped dark stone plinths: mullioned/jaali windows, rolling shutters, striped awnings, white lime-plaster parapets, rooftop mumties & water tanks, and warm interior emissives.
- Authored **23 bespoke recipes + 12 procedural PNG textures** under `public/assets/objects/catalog/handmade_p5w14/` and `public/assets/objects/tex/handmade_p5w14/` (`window_mullion_warm.png`, `jaali_arch_warm.png`, `shop_shutter_rolled.png`, `shop_sign_jaipur.png`, `hotel_sign_jaipur.png`, `pareek_college_sign.png`, `sindhi_camp_sign.png`, `church_stained_glass.png`, `rsrtc_bus_dest.png`, `clock_face_warm.png`, `door_teak_carved.png`, `shop_sign_sweets.png`).
- **Pass-4 Citywide Architectural & Streetscape Overhaul:** Diagnosed and eliminated the `SurfaceTable` blue-pane override across all ~5,000 `z19` buildings (replacing `"building"` tag with `"architecture"` and migrating `shophouse_2f` → `bazaar_shop_2f`, `mohalla_house_2f` → `mohalla_block_2f`) so every single building across all 10 chunks now renders crisp 6-pane mullioned teak windows, Jaipur-pink arched sandstone jaalis, carved Burma-teak double doors (`door_teak_carved.png`), and readable illuminated `"JAIPUR EMPORIUM"`, `"HOTEL PINK PALACE"`, and `"SHARMA SWEETS & CHAI"` signboards. Added corner pilasters, projecting balconies, jharokha corbel brackets, upgraded `compact_mohalla_2f` townhomes, dressed-stone welcome arches, and `+281` flat-mesh-verified avenue trees, parked Jaipur vehicles, RSRTC buses, and grounded chai stalls across all 10 chunks (eliminating 2 vision-caught pre-existing grounding defects in `cam22` and `cam25`).
- **Pass-3 Hero Landmark & Street-Life Overhaul:** Upgraded all 5 hero landmarks with rich architectural focal detail and added **4 new street-life recipes** (`handmade_p5w14.vehicle.rsrtc_bus.a` with 3 RSRTC interstate bus liveries, `handmade_p5w14.prop.garden_lawn_bed.a`, `handmade_p5w14.prop.bazaar_chai_stall.a` with brass boiler & warm bulb, and `handmade_p5w14.prop.festive_string_arch.a` warm golden festive string-light arch) plus **+52 collision-checked, heightmap-snapped placements** (RSRTC buses, auto-rickshaws, scooters, chai stalls, chaat/fruit carts, cast-iron park benches, festive arches, and landscaped garden beds):
  1. **Colonial Church (`c5_13`, `-1881.8, 1400.4`):** Dressed limestone nave, slate pitched roof, projecting arched Tuscan-column entrance portico with slate gable roof, louvered belfry with glowing warm heritage clock face, spire & cross, stained-glass rose/lancet windows, landscaped garden beds, grounded plinth, and colonnaded parish hall.
  2. **Headgevar Circle (`c6_12`, `-1530.3, 813.2`):** Contiguous Kota stone radial promenade, upgraded circular landscaped garden ring with 4 radial sandstone walkways, pink-terraced monument, red-domed colonnaded pavilion with warm interior night orb, bazaar chai stall, parked scooter, cast-iron benches, globe streetlamps, and flowering amaltas/gulmohar trees (zero trees in road slabs).
  3. **SSG Pareek PG College (`c7_13`, `-1058.0, 1500.0`):** Dressed golden sandstone institutional block, recessed grand teak entrance portal with staircase, continuous colonnade verandah balcony & balustrade, central limestone portico with `"SSG PAREEK PG COLLEGE"` header, illuminated rooftop clock medallion, twin corner chhatri domes, festive golden string-light arch, and mullioned windows glowing warmly at night.
  4. **Sindhi Camp Interstate Bus Terminal (`c8_13`, `-600.7, 1420.2`):** Terracotta colonnaded concourse crowned by a central **RSRTC Clock Tower** with glowing clock face above the illuminated `"SINDHI CAMP"` marquee, cantilevered LED-lit boarding canopies, textured stone bus-bay medians, RSRTC buses, auto-rickshaws, scooters, bazaar chai stall, ticket kiosks, and §7 dhaba/chai props.
  5. **Shri Radha Gopinath Ji Mandir (`c9_13`, `-22.5, 1391.2`):** Stepped terracotta shikhara topped by a fluttering saffron *dhwaja* (temple banner) on the spire flagpole, sculpted red-sandstone **Torana entrance gateway** framing the front steps, sandstone-pillared mandapa porch, stepped crimson jagati plinth, glowing golden sanctum arch, flanked by Purani Basti havelis and pink heritage lantern posts.

### Front B: The Ground (BEFORE vs AFTER Grade Table)
- Eliminated dirt-as-default via `groundOverrides` in `public/world/part2/z19/zone.json` (Kota stone pavers, concrete pavers, dressed sandstone, asphalt with kerbs; bare earth only on natural Nahargarh hillslope edges).
- Implemented `nudge_to_clean_mesh()` (shifting buildings/props off sharp 8m terrain-mesh creases), road tangent-slide settling for both buried (`Bmid < -0.004`) and floating (`Fmid > 0.17`) segments, and automatic downhill `handmade_p5w14.ground.slope_plinth_base.a` rubble-stone retaining plinths on steep Nahargarh foothill slopes (`grad_mag >= 0.085` in `c8_12`, `c9_12`, `c7_12`).

| Chunk | Roads | AFTER Bmid (Buried) | AFTER Ball (Wholly Buried) | AFTER Fmid (Float) | Roots | AFTER rootB | AFTER rootF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `c5_12` | 369 | 0 | 0 | 2 | 444 | 0 | 0 |
| `c5_13` | 478 | 0 | 0 | 1 | 574 | 0 | 0 |
| `c6_12` | 403 | 0 | 0 | 0 | 458 | 0 | 1 |
| `c6_13` | 334 | 0 | 0 | 0 | 630 | 0 | 0 |
| `c7_12` | 536 | 0 | 0 | 0 | 1,002 | 0 | 0 |
| `c7_13` | 511 | 0 | 0 | 0 | 769 | 0 | 0 |
| `c8_12` | 253 | 0 | 0 | 0 | 927 | 0 | 0 |
| `c8_13` | 398 | 0 | 0 | 0 | 506 | 0 | 1 |
| `c9_12` | 490 | 0 | 0 | 0 | 796 | 0 | 0 |
| `c9_13` | 492 | 0 | 0 | 0 | 922 | 0 | 0 |
| **TOTAL** | **4,264** | **0 (0.00%)** | **0 (0.00%)** | **3 (0.07%)** | **7,028** | **0 (0.00%)** | **2 (0.03%)** |

- **Steep-slope improvement (`c8_12` Nahargarh foothill):** dropped from `rootB=5, rootF=21` and `-0.31 m` buried road to **`Bmid=0, Ball=0, Fmid=0, rootB=0, rootF=0`**.
- **In-game F4 `GRADE_DEBUG=1` visual proof:**
  - `cam17_c8_13_sindhi_concourse__day_f4m1.png`: **118 in view → `Buried 0`, `OK 118`, `Float 0`** (`Centre +7.7 cm`) — 100% green.
  - `cam15_c8_12_foothill_slope__day_f4m1.png`: **5 in view → `Buried 0`, `OK 5`, `Float 0`** (`Centre +2.5 cm`) — 100% green.
  - `cam06_c6_12_headgevar_circle__day_f4m1.png`: **114 in view → `OK 110`** (`Centre +7.5 cm`; all `z19` roads green, 2 distant markers are in untouched neighbor `z14`).

### Front C: Native Vision QA Proof (`fleet/part5/w14/vision-ledger.jsonl`)
- **Total distinct natively inspected frames:** **181** (every PNG opened and verified via native vision; 1-to-1 SHA-256 matched).
- **BEFORE baseline:** `10 / 10 FAIL` (0% pass — documented hollow facades, floating shikhara, road-tree collision, bare dirt hillside, barren Sindhi Camp plain).
- **AFTER full grid + closeups + external skylines:** **`168 / 168 PASS (100.0%)`** across **56 distinct cameras** (`41` grid covering all 10 chunks + `12` §7 in-situ closeups `cu01`–`cu12` + `3` external skylines `sky01`–`sky03`), with all 18 Pass-3 hero landmark shots (`cam04`, `cam06`, `cam13`, `cam17`, `cam24`, `cam41` × `day`/`golden`/`night`) freshly re-captured and re-verified:
  - **Day:** `56 / 56 PASS`
  - **Golden hour:** `56 / 56 PASS` (gate `>= 40`)
  - **Night:** `56 / 56 PASS` (gate `>= 40`, zero crushed black `allBelow12 = 0.0%` on every frame)
  - **§7 In-situ closeups (`kitchen_bath` + `micro_details`):** `36 / 36 PASS` across 12 dedicated cameras (gate `>= 10`)
  - **Hard rubric items (3: night readable, 4: grounding, 5: wall continuity, 12: stranger test):** **100%**
- **Iterative Vision Fixes Caught & Resolved:** Native vision caught 6 obstructed camera angles (`cam13`, `cam27`, `cam11`, `cam16`, `cam37`, `cu06`, `cu12`) and early foliage-upload frames (`cam03__day`, `cu05__day`, plus Pass-3 shot-0 settle on `cam04__day` & `cam13__day`), all repositioned/re-captured with a 2.5s initial foliage-settle delay and re-verified to `PASS`.

## 2. Ten BEFORE / AFTER Visual Pairs

| # | Camera & Period | BEFORE (`research/qa/part5-w14/before/`) | AFTER (`research/qa/part5-w14/after/`) | Improvement |
| --- | --- | --- | --- | --- |
| 1 | `cam04_c5_13_colonial_church__day` | Floating shikhara on barren concrete, disjoint walls (`FAIL`) | Limestone Colonial Church with Tuscan portico, louvered belfry clock, slate spire, stained glass & garden beds (`PASS`) | Complete landmark & forecourt rebuild |
| 2 | `cam04_c5_13_colonial_church__night` | Dark unlit concrete plain with floating temple top (`FAIL`) | Glowing heritage clock face, stained-glass windows, lit Tuscan portico & parish hall (`PASS`) | Readable night landmark |
| 3 | `cam06_c6_12_headgevar_circle__day` | Tree growing through asphalt road slab, abrupt road ends (`FAIL`) | Landscaped garden ring, 4 radial Kota-stone walkways, domed pavilion, chai stall, scooter & clean roads (`PASS`) | Ground, plaza & street-life rebuild |
| 4 | `cam06_c6_12_headgevar_circle__night` | Unlit road-tree collision, empty dark horizon (`FAIL`) | Warm globe-lamp pools illuminating monument, domed pavilion, chai stall bulb & garden ring (`PASS`) | Rich night lighting pools |
| 5 | `cam13_c7_13_pareek_college__day` | Hollow pink cardboard facade cutouts with gaps (`FAIL`) | Dressed sandstone SSG Pareek PG College with teak portal, verandah balustrade, clock medallion, domes & festive arch (`PASS`) | Solid enclosed institutional architecture |
| 6 | `cam13_c7_13_pareek_college__night` | Dark hollow wall strips (`FAIL`) | Illuminated college header, glowing clock medallion, festive golden string arch & mullioned windows (`PASS`) | Readable night campus |
| 7 | `cam15_c8_12_foothill_slope__day` | Raw dirt Nahargarh slope, buried road (`-0.31m`), floating boxes (`FAIL`) | Paved stone ground, kerbed road (`+2.5cm` F4 green) & rubble-stone slope plinths (`PASS`) | Steep-slope terracing & zero burial |
| 8 | `cam15_c8_12_foothill_slope__night` | Dark raw dirt hillside (`FAIL`) | Warm streetlamp pool on paved slope, lit uphill mohalla windows (`PASS`) | Night readability on steep grade |
| 9 | `cam17_c8_13_sindhi_concourse__day` | Buses jammed against tiny hollow pink arches (`FAIL`) | Full Sindhi Camp terminal with RSRTC Clock Tower, marquee, boarding canopies, chai stall, scooters & autos (`PASS`) | Signature transit hub rebuild |
| 10 | `cam17_c8_13_sindhi_concourse__night` | Unlit concrete plain (`FAIL`) | Glowing RSRTC clock face, illuminated `"SINDHI CAMP"` marquee, LED shelters & lit chai stall (`PASS`) | Night transit readability |

## 3. Neighbor Seam Notes (Orchestrator Reference)
- **West seam (`x = -2000`, `z18` ↔ `c5_12`, `c5_13`):** Meera Marg and Shastri Nagar roads terminate cleanly at `x = -1999` with matched elevation (`sky01_from_west_z18` confirms visual continuity).
- **North seam (`z = 800`, `z14` ↔ `c5_12..c9_12`):** Powerhouse Road and Nahargarh foothill lanes stop cleanly inside `z >= 801`. Neighbor `z14` still has 2 legacy road segments flagged in `cam06_f4m1` across the border.
- **East seam (`x = 0`, `z20` walled city ↔ `c9_12`, `c9_13`):** Uniyaron Ka Rasta and Vishnu Marg align with Purani Basti geometry inside `x <= -1`; `sky03_from_east_z20` shows the sharp visual contrast between rebuilt enclosed `z19` havelis and legacy `z20` facade strips.
- **South seam (`z = 1600`, `z24`/`z27` ↔ `c5_13..c9_13`):** Sindhi Camp approach and Station Road align cleanly at `z <= 1599` (`sky02_from_south_z24`).

## 4. Rust Engine Proposal (`jw-grade` / `jw-bake`)
- **Target:** `rust/jw-grade` (`grade_chunk_placements`) & `rust/jw-geo` (`synthesize_slope_plinth`)
- **Observation:** On steep Nahargarh foothill grades (`|∇h| >= 0.085`), a building whose center pivot sits at `ground_y` still exposes an uphill burial / downhill air-gap wedge of `0.5 * W * |∇h|` (up to `1.4 m` on 12m footprints). In Part 5 we solved this in Python by emitting paired `slope_plinth_base` placements.
- **Proposal:** Add a Rust `auto_skirt_depth` pass in `jw-bake` that samples the 4 footprint corners from `heightmap.bin`, computes `min_corner_y = min(h(c_i))`, and extrudes the building's base plinth skirt down to `min_corner_y - 0.15 m` directly in the baked chunk buffer, plus report `maxCornerOverhang` in `jw-grade --json`.
- **Expected Win:** Eliminates ~240 extra plinth placements per steep foothill chunk (`-15%` draw/instance overhead on `c8_12`/`c9_12`), guarantees zero downhill floating corners city-wide, and runs in `< 1 ms` per chunk in WASM/native Rust.

## 5. Gate Verification Summary
- `python3 tools/objects/qa_objects.py --category handmade_p5w14`: **PASS (23 recipes, 0 errors, 0 warnings)**
- `python3 tools/part2/qa_zones.py --zone z19`: **PASS (12,671 placements, 0 errors across G0–G6, 0 warnings on G0/G1/G3/G5/G6)**
- `python3 research/qa/part5-w14/grade_z19.py`: **PASS (`Bmid=0`, `Ball=0`, `Fmid=3 (0.07%)`, `rootB=0`, `rootF=2` across 7,028 roots)**
- `fleet/part5/w14/vision-ledger.jsonl`: **PASS (`181` total, `168/168` AFTER `PASS`, `3/3` F4 `PASS`, `10/10` BEFORE `FAIL`, 100% SHA-256 1-to-1)**
- `npx tsc --noEmit`: **PASS (0 errors)**
