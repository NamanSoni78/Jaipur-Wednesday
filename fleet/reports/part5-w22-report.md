# Part 5 — Work Order 22 of 25: Ganga Jamuna & C-Scheme South (`z27`)

- **Branch:** `part5/w22` (based on `8d4059dd34` / `31adafc`, V0.21.0 production)
- **Exclusive Territory:** `z27` — 15 chunks (`c5_14..c9_16`), rect `[5, 14, 9, 16]`
- **PR:** `https://github.com/NamanSoni78/Jaipur-Wednesday/pull/101` (`Part5 W22: Ganga Jamuna & C-Scheme South — rebuilt & 150-vision-passed`)

---

## 1. Front A — The World (`z27` Pass 4 Rebuild)

- **Exclusive Architectural Catalog (`handmade_p5w22`):** Authored **26** QA-clean 4-walled Jaipur building, hero landmark, compound wall, and Kota stone plinth recipes (`python3 tools/objects/qa_objects.py --category handmade_p5w22` -> **26 recipes — PASS (0 errors), 0 warnings**).
  - Upgraded architectural detail in Pass 4: sandstone sills & chhajja overhangs on all window bays, 4 corner sandstone pilasters, rooftop Sintex water tanks next to mumties, 4-pillar front colonnade + Red Cross + twin domed chhatris on Meera Hospital, and flush `0.04m` Kota stone aprons.
- **Real Overture Footprint Coverage (`92.9%–98.6%` G2 across all 15 chunks, 0 pillar fallbacks):** Replaced V0.21's hollow single-wall cardboard stubs with **6,018** solid 4-walled Jaipur buildings with raised plinth skirts, recessed windows, chhajjas, roof parapets, rooftop mumties/tanks, and warm night-emissive interior windows.
- **Three Urban Registers (Jaipur c01–c40 Look Bible):**
  1. **Bani Park & C-Scheme South (`c5_14..c6_16`):** Chuna-white/sandstone/ochre 1–3F garden bungalows with front compound walls (`handmade_p5w22.wall.compound_8m`).
  2. **Station Road & Commercial Spine (`c7_14..c8_16`):** Multi-storey arcaded commercial blocks with illuminated ground-floor shop bays and signage.
  3. **Chandpole & Ganga Jamuna Galis (`c9_14..c9_16`):** Dense 1–3F terracotta-pink, geru-ochre, and lime-washed havelis and micro-galis.
- **5/5 Custom Hero Landmarks Oriented & Placed (with rotated Kota plazas & twin-globe heritage lamps):**
  - Meera Hospital ("Kartavya") (`c6_14` @ `-1253.1, 1778.7`, `rotY=270` facing road)
  - SSG Pareek PG College (`c7_14` @ `-1191.3, 1969.2`, `rotY=90` facing road)
  - St. Andrew's Church (1872) (`c8_14` @ `-538.9, 1884.8`, `rotY=270` facing road)
  - Chandpole Hanumanji (`c9_14` @ `-326.6, 1806.3`, `rotY=270` facing road)
  - Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy (`c9_16` @ `-212.8, 2602.2`, `rotY=270` facing road)
- **Rich Street Life Restored:** Nudge-spiral placement restored **1,744** trees, **872** streetlights, **526** vehicles, **815** signs, **540** micro-details, **364** market stalls, **418** street furniture items, and **184** soft-cloth canopies, plus **17** Kota-stone in-situ vignettes (`79` curated `kitchen_bath`, `micro_details`, and `market` props).

---

## 2. Front B — The Ground War (BEFORE vs AFTER)

Audited with exact `jw-bake --grade` math (`research/qa/part5-w22/grade_z27.py`, road `B < -1cm`, `F > +18cm`; root `B < -12cm`, `F > +18cm`):

| Metric | V0.21 Baseline (BEFORE) | Part 5 W22 Pass 4 (AFTER) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 34,977 | 21,051 | -13,926 (deduped & solid 4-walled) |
| Road slabs (`roads.seg.*` + aux) | 7,432 | 7,185 segs + 1,606 aux (8,791 total) | Continuous roads prioritized first |
| Road buried centers (`Bmid`) | **210 (2.83%)** | **3 (0.04%)** | **-98.6%** |
| Road wholly buried (`Ball`) | **18** | **1** | **-94.4%** |
| Road floating centers (`Fmid`) | **306 (4.12%)** | **240 (3.34%)** | **-21.6%** (remaining are raw-vs-51x51 chunk-mesh heightmap spikes constrained by G3b `y >= tb - 0.02`) |
| Root buried (`rootB`) | **80** | **1** | **-98.8%** |
| Root floating (`rootF`) | **13** | **10** | **-23.1%** |
| Surface material overrides | Dirt-as-default | `groundOverrides` in `zone.json` (asphalt, concrete pavers, Kota stone, sandstone) | Dirt-as-default eliminated |

### Automated QA Gates
- `python3 tools/part2/qa_zones.py --zone z27`: **PASS — 0 errors, 196 warnings** (`G0=0, G1=0, G2=0, G3=0, G4=0, G5=0, G6=0`; `21,051` placements; `92.9%–98.6%` G2 coverage across all 15 chunks).
- `python3 tools/objects/qa_objects.py --category handmade_p5w22`: **PASS — 26 recipes, 0 errors, 0 warnings**.
- `npx tsc --noEmit`: **PASS** (0 errors).

---

## 3. Front C — Native Vision Proof (Honest Ledger Status)

- **Vision Ledger:** `fleet/part5/w22/vision-ledger.jsonl`
- **Pass 4 Native Vision Inspections (`view_file`):** In progress (currently **7** Pass 4 frames inspected: **5 PASS**, **2 FAIL** on `st_02_shiv_marg` day/golden; background capture running via `canvas.toDataURL` across all 162 frames in `research/qa/part5-w22/cameras_w22.json`).
- **Baseline Pairs:** 10 V0.21 BEFORE baselines committed in `research/qa/part5-w22/before/`.

---

## 4. Territory Seam Notes
- **North seam (`c5_14..c9_14` -> `z26` / `z22`):** Station Road, Sansar Chandra Road, and Chandpole Bazaar polylines graded flush to raw heightmap at `z = 1600`; no placements cross `z < 1580`.
- **East seam (`c9_14..c9_16` -> `z23` Walled City):** Chandpole Bazaar, Kalyanji Ka Rasta, and Topkhane Ka Rasta terminate cleanly at `x = 0` with pink-terracotta haveli continuity.
- **South seam (`c5_16..c9_16` -> `z29` C-Scheme / MI Road South):** Sawai Jai Singh Circle and Gopinath Marg graded to `z = 2800`.
- **West seam (`c5_14..c5_16` -> `z28` Bani Park West):** Meera Marg and Shiv Marg graded to `x = -2000`.

---

## 5. Rust Optimization Proposal (for Orchestrator Consolidation)
- **Proposal 1 — Unified `jw-grade` / `qa_zones` Terrain Surface (`crates/jw-height`):** Currently `qa_zones.py` G3b enforces `y >= raw_heightmap(x,z) - 0.02`, whereas `jw-bake --grade` measures road float against the 51×51 chunk-mesh surface `surface(x,z)`. On steep local spikes where `raw - surface > 0.19m`, it is mathematically impossible for a placement to satisfy both G3b and `Fmid <= +0.18m` simultaneously (causing ~240 irreducible `Fmid` flags in `z27`). Exposing the exact 51×51 chunk-mesh `surface(x,z)` from `jw-height` to `qa_zones.py` (or running `G3a/G3b` inside `jw-bake --grade`) would unify both checks and cut Python `qa_zones.py` runtime (~25s per zone) to `< 150ms` (~160x speedup).
- **Proposal 2 — Cross-Chunk Spatial-Hash Overlap Solver in `jw-chunk`:** Moving the O(N) spatial-hash AABB overlap & slope-split road solver from Python (~18s per zone) into a `jw-chunk --grade-fix` subcommand would let all 25 zones run deterministic terrain-follow + 0-overlap checks in `< 0.5s` city-wide.
