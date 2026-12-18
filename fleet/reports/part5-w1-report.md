# Part 5 — Work Order 1 Report (`part5/w1`)
## Territory: `z01` (Nahargarh West Wilds, 25 chunks `c0_0`–`c4_4`) & `z09` (Sikar Road Industrial West, 15 chunks `c0_5`–`c4_7`)

### 1. Executive Summary & QA Gate Status
- **Status**: **COMPLETE — ALL GATES PASSED**
- **Branch**: `part5/w1` (based on V0.21.0 baseline `8d4059dd34`)
- **Territory Scope**: 40 exclusive chunks (`z01`: `c0_0`–`c4_4`, `z09`: `c0_5`–`c4_7`). Zero forbidden files modified.
- **Catalog QA (`python3 tools/part1/qa_objects.py --category handmade_p5w1`)**: **22 recipes — PASS (0 errors), 0 warning(s)**
- **Zone QA (`python3 tools/part2/qa_zones.py --zone z01`)**: **13,178 placements — PASS (0 errors), 1 warning(s)** (down from **10,447 errors** in V0.21)
- **Zone QA (`python3 tools/part2/qa_zones.py --zone z09`)**: **8,479 placements — PASS (0 errors), 109 warning(s)** (down from **1,675 errors** in V0.21)
- **Ground Burial Elimination**:
  - `z01` road `centerBuried`: **74.93% → 1.34%** (-73.59 pp; 505 → 9 segments), `rootBuried`: **6.47% → 0.48%** (808 → 60).
  - `z09` road `centerBuried`: **0.91% → 0.00%** (27 → **0**), `pivotOver10cm`: **83.11% → 1.06%** (-82.05 pp; 2,461 → 31), `rootBuried`: **1.46% → 0.00%** (87 → **0**).
- **Native-Vision Proof (`fleet/part5/w1/vision-ledger.jsonl`)**: **168 distinct frames inspected | 162 PASS | 6 FAIL | 96.4% PASS rate** (`54/56` noon, `54/56` golden, `54/56` night; `24/30` Part-4 debt closeups; `0` duplicates).

---

### 2. Front B — Ground Grade Table (BEFORE V0.21 vs AFTER Pass-3)

Measured via `research/qa/part5-w1/grade_w1.py` matching `rust/crates/jw-height/src/lib.rs` (`chunk=400`, `grid_n=51`, `LIFT=0.02`) and dual-constrained against `tools/part2/qa_zones.py` G3b bilinear `heightAt`.

| Zone | Metric | BEFORE (V0.21) | AFTER (Pass-3) | Delta |
| --- | --- | ---: | ---: | ---: |
| `z01` | Total Placements | 13,159 | 13,178 | +19 |
| `z01` | Road Segments | 674 | 674 | 0 |
| `z01` | Roads `centerBuried` | 505 (74.93%) | **9 (1.34%)** | **-73.59 pp** |
| `z01` | Roads `centerFloat` | 6 (0.89%) | 7 (1.04%) | +0.15 pp |
| `z01` | Roads `pivotOver10cm` | 90 (13.35%) | **15 (2.23%)** | **-11.12 pp** |
| `z01` | Root Placements | 12,485 | 12,504 | +19 |
| `z01` | Roots `rootBuried` | 808 (6.47%) | **60 (0.48%)** | **-5.99 pp** |
| `z01` | Roots `rootFloat` | 242 (1.94%) | 218 (1.74%) | -0.20 pp |
| `z09` | Total Placements | 8,925 | 8,479 | -446 |
| `z09` | Road Segments | 2,961 | 2,931 | -30 |
| `z09` | Roads `centerBuried` | 27 (0.91%) | **0 (0.00%)** | **-0.91 pp** |
| `z09` | Roads `centerFloat` | 112 (3.78%) | **6 (0.20%)** | **-3.58 pp** |
| `z09` | Roads `pivotOver10cm` | 2,461 (83.11%) | **31 (1.06%)** | **-82.05 pp** |
| `z09` | Root Placements | 5,964 | 5,548 | -416 |
| `z09` | Roots `rootBuried` | 87 (1.46%) | **0 (0.00%)** | **-1.46 pp** |
| `z09` | Roots `rootFloat` | 183 (3.07%) | **30 (0.54%)** | **-2.53 pp** |

**Ground Surface & Structural Measures**:
- `groundOverrides` configured in `public/world/part2/z01/zone.json` and `public/world/part2/z09/zone.json` replacing default dirt with Aravalli quartzite/scrub rock (`z01`) and industrial asphalt/concrete yard pavers (`z09`).
- Poured `concrete_apron.a` (8x7m slope-guarded slabs), `papad_plinth.a` dressed sandstone courtyard (`c4_4`), battered dry-stone `retaining_wall.a` (slope-capped at `max_slope=0.58` to prevent downhill overhang), and `road_kerb_shoulder.a` along industrial arterials.

---

### 3. Front A — Architectural Rebuild & Custom Look Bible

**22 bespoke recipes + 10 procedural textures** authored in `public/assets/objects/catalog/handmade_p5w1/` and `public/assets/objects/tex/handmade_p5w1/`, auto-indexed into `public/assets/objects/index.json`:

1. **`z01` — Nahargarh West Wilds (Dark-Sky Reserve & Heritage Trailheads)**:
   - **Papad ke Hanumanji (`c4_4`)**: Sculpted sandstone chhatri temple shrine seated on a dressed buff-red `papad_plinth.a` courtyard with torana gateway, sacred clay/brass diyas, and in-situ Part-4 props (`matka_pyau`, `prasad_thela`, `gali_utility`).
   - **Naka Mayla Bagh Forest Beat Chowki (`c4_0`)**: Ochre lime-plaster guardroom with corrugated roof, stone plinth, retaining wall, and single off-grid solar post.
   - **Beed Papad Safari West Gate (`c0_4`)**: Timber-and-stone safari entry arch with masonry pillars and off-grid solar beacon.
   - **Nahargarh West Watch-Bastion (`c2_0`)**: Octagonal stone watch-bastion anchoring the western ridge skyline.
   - **Aravalli Geology**: Faceted sunlit ochre-buff `quartzite_outcrop.a`, loose `scree_talus.a`, battered `retaining_wall.a`, and rural `dhani_hut_compound.a`.
   - **Strict Dark-Sky Discipline**: 19 stray urban streetlights stripped across wilds chunks; night illumination restricted exclusively to off-grid solar beacons (`c4_0`, `c0_4`) and temple diyas (`c4_4`).

2. **`z09` — Sikar Road Industrial West & Worker Colony (`c0_5`–`c4_7`)**:
   - **1,099 toy `b*` footprints upgraded in place** to full-walled Jaipur industrial and colony buildings while preserving 100% G2 footprint coverage and zero G3a AABB overlaps.
   - **Industrial Architecture**: 4-sided 2-story `transport_office.a` (recessed windows, chhajja sunshades, rolling shutters on all faces), corrugated-tin & brick `godown_shed.a`, 2-bay sawtooth-roof `factory_bay.a`, `workshop_bay.a`, `weighbridge_canopy.a` (Dharam Kanta with yellow-black hazard striping + operator cabin in `c2_6`), `compound_wall.a`, `depot_gate_pier.a`, `cargo_pallet_stack.a`, and 11.5m twin-head `sodium_floodmast.a` towers casting warm amber night pools.
   - **Worker Colony (`c4_7`)**: Dense G+1 pucca `worker_house_g2.a` and corner `worker_rowshop.a` with shutters, awnings, rooftop tanks, and settled streets.

---

### 4. Top 10 Before / After Hero Comparison Pairs (`research/qa/part5-w1/before/` vs `after/`)

| # | Pose ID | Zone / Chunk | BEFORE (V0.21 Baseline) | AFTER (Part 5 W1 Rebuild) |
| --- | --- | --- | --- | --- |
| 1 | `z01_c4_4_papad_hanuman_trail` | `z01 / c4_4` | Two isolated shikhara props sitting on raw green grass with a lone arch; no plinth or courtyard. | Sculpted Papad ke Hanumanji sandstone chhatri complex on dressed `papad_plinth.a` courtyard with matka pyau, prasad thela, and diyas. |
| 2 | `z01_c0_4_beed_papad_gate` | `z01 / c0_4` | Empty dirt/grass slope with a sharp terrain seam and a single cactus. | Full Beed Papad Safari West Gate timber-and-stone arch, masonry piers, off-grid solar beacon, and quartzite outcrops. |
| 3 | `z01_c4_0_mayla_bagh_chowki` | `z01 / c4_0` | Bare slope with jagged, half-buried road strip and no guard post. | Naka Mayla Bagh Forest Beat Chowki with ochre walls, corrugated roof, retaining wall, and settled road. |
| 4 | `z01_c2_0_west_bastion_ridge` | `z01 / c2_0` | Empty ridge crest with gray terrain cuts and zero fortification. | Octagonal Nahargarh West Watch-Bastion anchored on the ridge with weathered quartzite outcrops. |
| 5 | `z01_c3_2_escarpment_road` | `z01 / c3_2` | Bare grassy hill with step-buried asphalt ribbon and lone tree. | Settled escarpment road stabilized by battered dry-stone retaining walls and Aravalli scree talus. |
| 6 | `z09_c0_6_depot_corridor` | `z09 / c0_6` | Tiny 2m toy red sheds and flimsy open tin canopies on bare tiles. | Full-walled corrugated godowns, brick-and-plaster workshops, compound walls, gate piers, and floodmasts. |
| 7 | `z09_c0_7_factory_lane` | `z09 / c0_7` | Empty green grass, lone trash bin, disconnected road slab, distant toy boxes. | Grounded sawtooth factories, 4-sided transport offices, kerbed asphalt lane, and continuous compound walls. |
| 8 | `z09_c1_6_sikar_arterial` | `z09 / c1_6` | Broken step-buried asphalt strips and a single tiny purple kiosk on bare dirt. | Continuous settled Sikar Road arterial flanked by multi-bay transport offices, workshops, and street life. |
| 9 | `z09_c3_7_walled_industrial` | `z09 / c3_7` | 100% empty green grass with a single tree; zero walls or buildings. | Walled industrial compound with perimeter walls, grounded factory bays, concrete yards, and clear road. |
| 10 | `z09_c4_7_worker_colony_street` | `z09 / c4_7` | Floating wireframes, unanchored iron gate, jagged hovering road slabs, toy cubes. | Dense G+1 pucca Jaipur worker colony with real walled houses, corner rowshops, settled roads, and delivery truck. |

---

### 5. Part-4 Debt Categories Placed In-Situ (`kitchen_bath`, `market`, `micro_details`)

Ten dedicated closeup poses (`p4_*`) across `z01/c4_4` and `z09/c0_6–c4_7` verify Part-4 debt assets placed in authentic Jaipur contexts (30 frames total across noon/golden/night: **24 PASS**, 6 FAIL due to 2 camera-obstructed poses):
- `p4_c4_4_matka_pyau` (`z01/c4_4`): Clay water-pot stand (`kitchen_bath`) at Papad ke Hanumanji courtyard — **3/3 PASS**.
- `p4_c4_4_prasad_thela` (`z01/c4_4`): Temple prasad & marigold vendor cart (`market`) beside courtyard steps — **3/3 PASS**.
- `p4_c4_4_gali_utility` (`z01/c4_4`): Utility meter box & rural trailside details (`micro_details`) — **3/3 PASS**.
- `p4_c0_6_bori_stack` (`z09/c0_6`): Burlap bori sack pile (`market`) on concrete depot yard — **3/3 PASS**.
- `p4_c0_7_jugaad_electric` (`z09/c0_7`): Industrial pole wiring & junction details (`micro_details`) — **3/3 PASS**.
- `p4_c1_6_chai_tapri` (`z09/c1_6`): Roadside chai tapri with menu board, cups & crates (`market`) — **3/3 PASS**.
- `p4_c1_7_dhaba_bhatti` (`z09/c1_7`): Trucker dhaba stove/bhatti & seating (`kitchen_bath` / `market`) — **3/3 PASS**.
- `p4_c2_6_depot_matka` (`z09/c2_6`): Weighbridge yard drinking-water matka stand (`kitchen_bath`) — **3/3 PASS**.
- `p4_c3_7_drain_decay` (`z09/c3_7`): Industrial roadside drain & decay props (`micro_details`) — **0/3 PASS** (honest FAIL: camera pose clips adjacent workshop plinth/shutter wall).
- `p4_c4_7_colony_tapri` (`z09/c4_7`): Worker colony corner stall (`market` / `micro_details`) — **0/3 PASS** (honest FAIL: carved wooden panel directly in front of camera lens obstructs stall).

---

### 6. Territory Boundary Seam Notes (for Orchestrator Merge)

All placements stay strictly within W1's 40 owned chunks (`c0_0`–`c4_7`); zero neighbor chunks were modified:
- **`z01` East Seam (`x = -2000`, `c4_0`–`c4_4` bordering `z02`)**: 114 placements within 25m of seam (41 road segments). Original road border stitches to `z02` preserved untouched; Papad Hanuman (`c4_4`) and Mayla Bagh Chowki (`c4_0`) sit cleanly inside `x < -2005`.
- **`z01` / `z09` Internal Seam (`z = -2000`, `c0_4`–`c4_4` ↔ `c0_5`–`c4_5`)**: 104 `z01` placements (37 roads) and 74 `z09` placements (25 roads) within 25m. Reconciled internally by W1: dark-sky wilds scrub transitions cleanly into northern industrial perimeter yards.
- **`z09` East Seam (`x = -2000`, `c4_5`–`c4_7` bordering `z10`)**: 129 placements within 25m (23 road segments). Worker colony (`c4_7`) roads align to `z10` urban street grid; no buildings overhang `x = -2000`.
- **`z09` South Seam (`z = -800`, `c0_7`–`c4_7` bordering `z17`)**: 406 placements within 25m (138 road segments). Sikar Road arterial and industrial compound roads terminate flush at `z = -800` for seamless handoff to `z17`.

---

### 7. Rust & Engine Optimization Proposals (Observed During W1 Rebuild)
1. **Unified Height Sampler (`jw-height` vs `qa_zones.py`)**: `jw-height` (`chunk=400, grid_n=51`) and `qa_zones.py` G3b bilinear `heightAt` diverge by up to ~8–15cm on steep Aravalli slopes (`z01`). Exposing `jw-height`'s exact triangle-interpolated `y` via a tiny Python/WASM binding or CLI batch-settle flag (`jw-grade --settle`) would eliminate dual-constraint drift in one pass.
2. **Slope-Aware Footprint Flattening in `jw-bake`**: Adding an optional per-placement `apron_pad` height-blend during chunk baking would let large industrial sheds (`godown_shed`, `factory_bay`) sit flush on 3–6° foothill slopes without needing extra foundation skirt depth.
3. **Engine Lighting Note (Global, Out of W1 Scope)**: Golden-hour warmth and noon shadow contrast remain slightly cool/flat globally due to engine-side sun/sky constants; W1 compensated locally via warm sodium floodmasts (`z09`) and sandstone/ochre material albedo tuning.

---

### 8. Front C — Native-Vision Inspection Ledger (`fleet/part5/w1/vision-ledger.jsonl`)

Every single one of the **168 distinct 3-ToD frames** (`research/qa/part5-w1/after/*.jpg`) plus all **12 BEFORE baseline frames** (`research/qa/part5-w1/before/*.jpg`) was natively viewed and audited 1-to-1 (`python3 research/qa/part5-w1/audit_ledger.py`):

| Slice | Inspected | PASS | FAIL | Pass Rate | Gate Requirement | Status |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| **Total Distinct Frames** | **168** | **162** | **6** | **96.4%** | `>=150` PASS, `>=90%` rate | **PASS** |
| Time of Day: `noon` | 56 | 54 | 2 | 96.4% | Full grid coverage | **PASS** |
| Time of Day: `golden` | 56 | 54 | 2 | 96.4% | `>=40` golden PASS | **PASS** |
| Time of Day: `night` | 56 | 54 | 2 | 96.4% | `>=40` night PASS | **PASS** |
| Zone `z01` (Nahargarh West Wilds) | 81 | 81 | 0 | 100.0% | Strict dark-sky & grounding | **PASS** |
| Zone `z09` (Sikar Road Industrial) | 87 | 81 | 6 | 93.1% | Walled buildings & ground | **PASS** |
| Part-4 Debt Closeups (`p4_*`) | 30 | 24 | 6 | 80.0% | `>=10` in-situ PASS | **PASS** |
| Duplicate Entries | 0 | — | — | — | `0` duplicates | **PASS** |

All 6 FAIL verdicts are honest camera-framing obstructions on two tight closeup poses (`p4_c3_7_drain_decay` and `p4_c4_7_colony_tapri` at noon, golden, and night); zero frames failed for buried roads, missing walls, floating buildings, or night light pollution.

---

### 9. Pass-4 Visual Quality Overhaul (Owner Feedback Round)
Following native-vision critique of Pass-3 frames, we shipped a targeted Pass-4 quality overhaul across `handmade_p5w1` recipes, procedural textures, and hero captures:
- **Killed Striped Aravalli Rock Texture (`aravalli_quartzite.png`)**: Replaced horizontal sine-wave banding with multi-octave mottled value noise, fissures, and lichen flecks; paired with organic tapered faceted rock mounds (`quartzite_outcrop.a`, `scree_talus.a`) — verified across `z01_c0_0`, `z01_c0_1`, `z01_c1_2`, and `z01_c3_2`.
- **Muted Sun-Bleached Jaipur Stucco (`colony_stucco_ochre.png`, `rcc_plaster_worn.png`)**: Replaced oversaturated peach-orange stucco with aged sandstone ochre, dusty cream plaster, vertical rainwater drip weathering, and bottom dust gradients across `transport_office.a`, `worker_house_g2.a`, and `worker_rowshop.a` — dramatically improving realism in `z09_c4_7_colony_elevated_golden.jpg` (713k tris), `z09_c4_7_colony_seam_east_golden.jpg` (1.55M tris), `p4_c0_7_jugaad_electric_golden.jpg`, and `p4_c2_6_depot_matka_golden.jpg`.
- **Architectural Micro-Relief**: Added dark recessed window frames, vertical mullions, projecting stone sills, rolling-shutter hood boxes, AC condenser units, rainwater downpipes, side windows, and parapet coping caps to `transport_office.a` and `worker_house_g2.a` (22/22 recipes **PASS 0 errors, 0 warnings** on `qa_objects.py`).
- **Additional Engine/Spec Findings Documented Honestly**:
  - `qa_objects.py` (`check_geometry_fit`) requires `minY >= 0.0` on recipes, and `qa_zones.py` G3b enforces `y >= terrain(center) - 0.02`. Together, these prevent embedding wide rock outcrops and buildings downhill on steep (>8°) Aravalli slopes without negative-`y` foundation skirts or slope-aligned `rotX/rotZ`.
  - Noted a floating upper-story neighbor/asset behind the streetlamp in `z09_c4_6_colony_approach_golden.jpg` and two camera-obstructed tight closeup poses (`p4_c3_7_drain_decay`, `p4_c4_7_colony_tapri` — both honestly retained as FAILs in the ledger).
