# Part 5 — Work Order 1 Report (`part5/w1`)
## Territory: `z01` (Nahargarh West Wilds, 25 chunks `c0_0`–`c4_4`) & `z09` (Sikar Road Industrial West, 15 chunks `c0_5`–`c4_7`)

### Status: IN PROGRESS — Front A & Front B Complete (QA 0 Errors), Front C Capture & Vision Inspection Underway
- **Branch**: `part5/w1` (pushed to `origin/part5/w1`)
- **Catalog QA (`qa_objects.py --category handmade_p5w1`)**: **22 recipes — PASS (0 errors), 0 warning(s)**
- **Zone QA (`qa_zones.py --zone z01`)**: **13,182 placements — PASS (0 errors), 1 warning(s)** (down from 10,447 errors)
- **Zone QA (`qa_zones.py --zone z09`)**: **8,477 placements — PASS (0 errors), 109 warning(s)** (down from 1,675 errors)

---

### Front B — Ground Grade Table (BEFORE vs AFTER Pass-2)

| Zone | Metric | BEFORE (V0.21) | AFTER (Pass-2) | Delta |
| --- | --- | ---: | ---: | ---: |
| `z01` | Total Placements | 13,159 | 13,182 | +23 |
| `z01` | Roads `centerBuried` | 505 (74.93%) | 9 (1.34%) | **-73.59 pp** |
| `z01` | Roads `pivotOver10cm` | 90 (13.35%) | 15 (2.23%) | **-11.12 pp** |
| `z01` | Roots `rootBuried` | 808 (6.47%) | 61 (0.49%) | **-5.98 pp** |
| `z09` | Total Placements | 8,925 | 8,477 | -448 |
| `z09` | Roads `centerBuried` | 27 (0.91%) | **0 (0.00%)** | **-0.91 pp** |
| `z09` | Roads `pivotOver10cm` | 2,461 (83.11%) | **31 (1.06%)** | **-82.05 pp** |
| `z09` | Roots `rootBuried` | 87 (1.46%) | **0 (0.00%)** | **-1.46 pp** |
| `z09` | Roots `rootFloat` | 183 (3.07%) | **29 (0.52%)** | **-2.55 pp** |

---

### Front A — Architectural & Visual Rebuild Summary
- **22 bespoke `handmade_p5w1` recipes + 10 procedural textures** (`public/assets/objects/catalog/handmade_p5w1/`, `public/assets/objects/tex/handmade_p5w1/`):
  - **Industrial & Colony (`z09`)**: 4-sided `transport_office.a` (windows, chhajjas, shutters on all faces), `godown_shed.a`, 2-bay sawtooth `factory_bay.a`, `workshop_bay.a`, `worker_house_g2.a`, `worker_rowshop.a`, `weighbridge_canopy.a`, `concrete_apron.a` (8x7m slope-guarded), `compound_wall.a`, `depot_gate_pier.a`, `cargo_pallet_stack.a`, `sodium_floodmast.a` (11.5m twin-head amber night pools).
  - **1,099 toy `b*` footprints upgraded** in `z09` to full-walled industrial & G+1 worker colony buildings.
  - **Nahargarh Wilds (`z01`)**: Sculpted **Papad ke Hanumanji** sandstone chhatri temple shrine on `papad_plinth.a` (`c4_4`), `forest_chowki.a` (`c4_0`), `safari_gate_arch.a` (`c0_4`), octagonal `ridge_bastion.a` (`c2_0`), faceted ochre-buff `quartzite_outcrop.a` & `scree_talus.a`, battered `retaining_wall.a`, `dhani_hut_compound.a`, and strict dark-sky discipline (19 stray streetlights stripped; off-grid solar only at `c4_0`/`c0_4` + sacred diyas at `c4_4`).
  - **Part-4 Debt Props in-situ**: 10 dedicated closeup poses across `kitchen_bath`, `market`, and `micro_details` (`c4_4`, `c0_6`, `c0_7`, `c1_6`, `c1_7`, `c2_6`, `c3_7`, `c4_7`).

---

### Front C — Native-Vision Inspection Progress (`fleet/part5/w1/vision-ledger.jsonl`)
- **Inspected so far**: **24 distinct frames** (22 PASS, 2 honest FAILs — 91.7% pass rate)
- **Full 3-ToD Capture Queue**: Running in background (`/tmp/run_all_captures_w1.sh` -> `/tmp/capture_w1_all.log`) for all 56 poses × 3 ToDs = **168 distinct frames** (noon + golden + night).
- **Remaining before PR**: Finish capturing remaining noon/golden/night frames, inspect >=150 DISTINCT PASS frames (`>=40` golden, `>=40` night, `>=10` Part-4 debt closeups), fix the 2 FAILs (`z01_c2_1` slope wall + `z01_c2_3` camera pitch), finalize this report, and open ONE PR (`Part5 W1: Nahargarh West Wilds & Sikar Road Industrial Belt — rebuilt & 150-vision-passed`).
