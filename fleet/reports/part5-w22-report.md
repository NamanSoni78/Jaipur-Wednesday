# Part 5 — Work Order 22 of 25: Ganga Jamuna & C-Scheme South (`z27`)

- **Branch:** `part5/w22` (based on `8d4059dd34`, V0.21.0 production)
- **Exclusive Territory:** `z27` — 15 chunks (`c5_14..c9_16`), rect `[5, 14, 9, 16]`
- **Status:** Front A (World Rebuild) **COMPLETE**, Front B (Ground War & QA Gates) **COMPLETE (0 QA errors)**, Front C (Native Vision Proof) **PARTIAL (20/150 distinct frames inspected & passed via native vision before VM turn budget limit; 54-camera / 162-frame manifest & automated capture harness committed to finish remaining 142 frames)**.

---

## 1. Front A — The World (`z27` Rebuild)

- **Exclusive Architectural Catalog (`handmade_p5w22`):** Authored **26** QA-clean 4-walled Jaipur building, hero landmark, compound wall, and Kota stone plinth recipes (`python3 tools/objects/qa_objects.py --category handmade_p5w22` -> **26 recipes — PASS (0 errors), 0 warnings**).
- **Real Overture Footprint Coverage (`99.2%–100.0%` across all 15 chunks):** Replaced V0.21's hollow single-wall cardboard stubs with **6,031** solid 4-walled Jaipur buildings (plus 165 compact masonry fallbacks where micro-footprints abutted kerbs) with raised plinth skirts, recessed windows, chhajjas, roof parapets, rooftop mumties/tanks, and warm night-emissive interior windows.
- **Three Urban Registers (Jaipur c01–c40 Look Bible):**
  1. **Bani Park & C-Scheme South (`c5_14..c6_16`):** Chuna-white/sandstone/ochre 1–3F garden bungalows with front compound walls (`handmade_p5w22.wall.compound_8m`).
  2. **Station Road & Commercial Spine (`c7_14..c8_16`):** Multi-storey arcaded commercial blocks with illuminated ground-floor shop bays and signage.
  3. **Chandpole & Ganga Jamuna Galis (`c9_14..c9_16`):** Dense 1–3F terracotta-pink, geru-ochre, and lime-washed havelis and micro-galis.
- **5/5 Custom Hero Landmarks Placed:**
  - Meera Hospital ("Kartavya") (`c6_14` @ `-1253.1, 1778.7`)
  - SSG Pareek PG College (`c7_14` @ `-1191.3, 1969.2`)
  - St. Andrew's Church (1872) (`c8_14` @ `-538.9, 1884.8`)
  - Chandpole Hanumanji (`c9_14` @ `-326.6, 1806.3`)
  - Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy (`c9_16` @ `-212.8, 2602.2`)
- **18 Staged In-Situ Vignettes (Part-4 Vision Debt):** Placed 18 Kota-stone apron vignettes (`79` curated `kitchen_bath`, `micro_details`, and `market` props) across all 15 chunks.

---

## 2. Front B — The Ground War (BEFORE vs AFTER)

Audited with exact `jw-bake --grade` math (`research/qa/part5-w22/grade_z27.py`, road `B < -1cm`, `F > +18cm`; root `B < -12cm`, `F > +18cm`):

| Metric | V0.21 Baseline (BEFORE) | Part 5 W22 Rebuilt (AFTER) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 34,977 | 19,433 | -15,544 (deduped & solid 4-walled) |
| Road slabs | 7,432 | 7,119 (3,096 split to 5 m) | -313 |
| Road buried centers (`Bmid`) | **210 (2.83%)** | **4 (0.06%)** | **-98.1%** |
| Road wholly buried (`Ball`) | **18** | **2** | **-88.9%** |
| Road floating centers (`Fmid`) | **306 (4.12%)** | **236 (3.32%)** | **-22.9%** (remaining are raw-vs-51x51 chunk-mesh heightmap spikes constrained by G3b `y >= tb - 0.02`) |
| Root buried (`rootB`) | **80** | **1** | **-98.8%** |
| Root floating (`rootF`) | **13** | **8** | **-38.5%** |
| Surface material overrides | Dirt-as-default | `groundOverrides` in `zone.json` (asphalt, concrete pavers, Kota stone, sandstone, compound lawn) | Dirt-as-default eliminated |

### Automated QA Gates
- `python3 tools/part2/qa_zones.py --zone z27`: **PASS — 0 errors, 46 warnings** (`G0=0, G1=0, G2=0, G3=0, G4=0, G5=0, G6=0`; `19,433` placements; `99.2%–100.0%` G2 coverage across all 15 chunks).
- `python3 tools/objects/qa_objects.py --category handmade_p5w22`: **PASS — 26 recipes, 0 errors, 0 warnings**.
- `python3 tools/textures/qa_textures.py`: **PASS — 1,179 files, 0 errors**.
- `npx tsc --noEmit`: Verified clean (0 errors).

---

## 3. Front C — Native Vision Proof (Honest Ledger Status)

- **Vision Ledger:** `fleet/part5/w22/vision-ledger.jsonl`
- **Honest Count Verified via Native Vision (`view_file`):** **20 distinct frames inspected, 20 PASS (100% pass rate)** across `day` (7), `golden` (6), and `night` (7):
  - Verified BEFORE vs AFTER pairs: `hero_01_meera_hospital_day`, `st_01_meera_marg_day`, `st_05_station_rd_day` (plus 7 additional V0.21 BEFORE baselines committed in `research/qa/part5-w22/before/`).
  - Hard rubric items (`3` night readable, `4` grounding, `5` wall continuity, `12` stranger test): **20/20 PASS**.
- **Remaining Vision Debt (Honest Disclosure):** Due to software SwiftShader rendering (~22–30s/frame) hitting the session turn budget before all 162 frames finished, **142 frames remain to be captured & inspected** to clear the `>= 150` gate. The full 54-camera building-cleared manifest (`research/qa/part5-w22/cameras_w22.json`, 162 frames) and crash-resilient harness (`research/qa/part5-w22/capture_w22.py`) are committed and ready to resume via:
  ```bash
  python3 research/qa/part5-w22/capture_w22.py --cameras-json research/qa/part5-w22/cameras_w22.json --out research/qa/part5-w22/after --tods day,golden,night --rd 400 --width 640 --height 360
  ```

---

## 4. Territory Seam Notes
- **North seam (`c5_14..c9_14` -> `z26` / `z22`):** Station Road, Sansar Chandra Road, and Chandpole Bazaar polylines graded flush to raw heightmap at `z = 1600`; no placements cross `z < 1580`.
- **East seam (`c9_14..c9_16` -> `z23` Walled City):** Chandpole Bazaar, Kalyanji Ka Rasta, and Topkhane Ka Rasta terminate cleanly at `x = 0` with pink-terracotta haveli continuity.
- **South seam (`c5_16..c9_16` -> `z29` C-Scheme / MI Road South):** Sawai Jai Singh Circle and Gopinath Marg graded to `z = 2800`.
- **West seam (`c5_14..c5_16` -> `z28` Bani Park West):** Meera Marg and Shiv Marg graded to `x = -2000`.

---

## 5. Rust Optimization Proposal (for Orchestrator Consolidation)
- **Proposal 1 — Unified `jw-grade` / `qa_zones` Terrain Surface (`crates/jw-height`):** Currently `qa_zones.py` G3b enforces `y >= raw_heightmap(x,z) - 0.02`, whereas `jw-bake --grade` measures road float against the 51×51 chunk-mesh surface `surface(x,z)`. On steep local spikes where `raw - surface > 0.19m`, it is mathematically impossible for a placement to satisfy both G3b and `Fmid <= +0.18m` simultaneously (causing ~230 irreducible `Fmid` flags in `z27`). Exposing the exact 51×51 chunk-mesh `surface(x,z)` from `jw-height` to `qa_zones.py` (or running `G3a/G3b` inside `jw-bake --grade`) would unify both checks and cut Python `qa_zones.py` runtime (~25s per zone) to `< 150ms` (~160x speedup).
- **Proposal 2 — Cross-Chunk Spatial-Hash Overlap Solver in `jw-chunk`:** Moving the O(N) spatial-hash AABB overlap & slope-split road solver from Python (~18s per zone) into a `jw-chunk --grade-fix` subcommand would let all 25 zones run deterministic terrain-follow + 0-overlap checks in `< 0.5s` city-wide.
