# Part 5 — Work Order 9 Report: The Bazaar Belt (`z13` Sikar Road Bazaar)

**Agent:** Part 5 Worker 9 (`part5/w9`)
**Territory:** `z13` — Sikar Road Bazaar Belt (`15` chunks: `c0_8`–`c4_10`, world bounds `x ∈ [-4000, -2000]`, `z ∈ [-800, 400]`)
**Baseline:** `31adafc` (V0.21.0 production)

---

## 1. Work Plan

1. **Baseline & Ground Audit (Front B):**
   - Measure `z13` burial/float across all 15 chunks using exact `jw-bake --grade` math (`research/qa/part5-w9/grade_z13.py`) and `qa_zones.py --zone z13`.
   - Capture permanent BEFORE baseline frames (`research/qa/part5-w9/before/`) across key corridors, slope hot-spots, and hero landmarks before modifying any `z13` chunk.
2. **Bespoke Territory Assets (`handmade_p5w9`):**
   - Author 6 seamless 64×64 textures (`kota_paver_a`, `sandstone_plaza_a`, `aravalli_rubble_a`, `jaipur_compound_plaster_a`, `bazaar_tin_awning_a`, `bazaar_sign_sikar_a`) and 8 bespoke recipes (`kota_footpath_10m`, `sandstone_plaza_12m`, `retaining_wall_10m`, `bazaar_compound_8m`, `compound_gate_5m`, `arcade_canopy_8m`, `dhaba_stall_open`, `kanwatia_fountain`).
   - Pass `tex:qa`, `objects:qa`, and rebuild `public/assets/objects/index.json`.
3. **Full Territory Rebuild (Fronts A & B — `rebuild_z13.py`):**
   - **Road & Ground War:** Deduplicate overlapping road slabs (eliminating mid-road kerbs and z-fighting lines), replace steep-slope 10m segments with 5m segments, snap every road slab top to `+0.05m` above terrain (`Bmid <= 1%`, `Fmid <= 1%`, target `0%`), snap all roots to `surface(x, z)` (`rootB = 0%`, `rootF = 0%`).
   - **Hardscape & `groundOverrides`:** Place Kota stone footpaths along arterial bazaar corridors, sandstone plazas at Sarua Haveli / Imperial Hospital / Kanwatia Circle, Aravalli rubble retaining walls along `c4_8` Bhatta Basti and slope cuts, and populate `zone.json` `groundOverrides`.
   - **Walls, Bazaar Life & Night Lighting:** Fix all 1,169 `G1` variant mismatches and all 8,159 `G3a` overlaps (`0` QA errors). Close empty verges with continuous compound walls & gates, add corrugated bazaar arcade canopies, open dhaba stalls, Kanwatia Circle hero fountain, regular 25–30m streetlight pools + festive fairy lights, overhead `power_infra` poles/lines, rooftop life, and in-situ Part-4 debt ensembles (`market`, `micro_details`, `kitchen_bath`).
4. **Vision-Gated Proof & Iteration (Front C):**
   - Capture fixed 26-camera grid × 3 ToDs (`day`, `golden`, `night`) + 10 closeups + 3 external skylines + 10 Part-4 debt closeups (`101` views per pass), inspect natively with `view_file`, log 1-to-1 entries in `fleet/part5/w9/vision-ledger.jsonl`, fix any visual FAILs, and verify `>=150` DISTINCT PASS frames (`>=40` night, `>=40` golden, `>=90%` final grid pass rate) + 10 best before/after pairs.
5. **Final §8 Gates & PR:**
   - Pass `qa_zones.py`, `objects:index`, `objects:qa`, `tex:qa`, `tsc --noEmit`, `npm run build`, and `grade_z13.py`. Document seams and Rust optimization proposals below.

---

## 2. Ground Grade Table (Before vs. After)

| Metric | Before (V0.21.0) | After (Part 5 W9) | Target |
| --- | ---: | ---: | ---: |
| Road slabs total | 13,784 | _pending_ | — |
| `Bmid` (center buried `< -1cm`) | 45 (0.33%) | _pending_ | `<= 1.0%` |
| `Bany` (any corner buried) | 8,039 (58.32%) | _pending_ | minimize |
| `Ball` (wholly buried) | 4 (0.03%) | _pending_ | `0%` |
| `Fmid` (center floating `> +18cm`) | 9,349 (67.83%) | _pending_ | `<= 1.0%` |
| `Fany` (any corner floating) | 13,548 (98.29%) | _pending_ | minimize |
| Road pivot `> 10cm` off surface | 6,288 | _pending_ | minimize |
| Root structures total | 2,974 | _pending_ | — |
| `rootB` (`< -12cm`) | 52 (1.75%) | _pending_ | `0%` |
| `rootF` (`> +18cm`) | 17 (0.57%) | _pending_ | `0%` |
| `qa_zones.py` total errors | 9,328 (1,169 G1 + 8,159 G3a) | _pending_ | `0` |

---

## 3. Baseline Findings (V0.21.0)

- **Road slab over-packing & kerb collision:** Part-2 packed 10m road segments every 3–5m and stacked incompatible widths (`2l_7m` + `1l_5m` + `service_5m`) on the same centerlines, causing mid-road protruding kerbs, z-fighting lane lines, 8,159 `G3a` overlaps, and 67.83% floating road centers.
- **Part-4 variant drift:** 1,169 `G1` variant errors from renamed `vegetation.tree.*` and `market.cart.paan.kiosk.b` variants.
- **Missing walls & bare verges:** Only 311 `walls_gates` placements across 15 chunks (400m×400m each), leaving wide empty dirt/concrete verges around buildings.
- **Part-4 debt categories absent:** `micro_details = 0`, `kitchen_bath = 0`, `power_infra = 19`.
- **Slope burial/float extremes:** `c4_8` Bhatta Basti (`-0.198m` deepest buried road) and `c1_9` (`+0.754m` highest floating road).

---

## 4. Territory Seams & Rust Proposals

_(To be finalized after Phase 2–4 rebuild and verification.)_
