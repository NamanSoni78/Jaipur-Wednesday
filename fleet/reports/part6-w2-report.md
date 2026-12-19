# Part 6 — Work Order 2 Report (The North & West Rim)

**STATUS: PHASE 0 COMPLETE — AWAITING v0.23**

- **Agent**: `plan6/w2` (Territory Sweep Wave — North & West Rim, 7 Part-5 territories, 11 zones, 170 chunks)
- **Branch**: `plan6/w2` (base: `7cdb5f2913dec31f29c221f246e4ed85c6b4190d`, V0.22)
- **Engine Gate (`v0.23`)**: Checked via `git fetch origin --tags && git rev-parse -q --verify v0.23^{commit}` — **ABSENT (`PHASE1-NOT-READY`)**. Phase 0 is complete and ready for review; Phase 1 (`plan6/w2-p1`, `>=60` approved frames/territory) will begin immediately once `v0.23` merges.

---

## 1. Phase 0 Deliverables Summary

| Deliverable | Path | Status / Metrics |
| --- | --- | --- |
| Capture Harness | `research/qa/part6-w2/capture_w2.mjs` | Native **1280×800** PNG IHDR verified, `canvas.toDataURL`, RSS/heap telemetry, 0 scene failures |
| Waypoint Grids | `research/qa/part6-w2/waypoints-p5w{1..7}.json` | **7 JSON grids, 436 total cameras** (`>=25`/territory, 14 `baselineHero` cameras) |
| Vision Ledger | `fleet/part6/w2/vision-ledger.jsonl` | **53 entries == 53 PNGs (1-to-1 SHA256 verified, 100% exact 1280×800)**: 42 honest baseline (`mean 2.57/10`) + 11 post-fix after (`mean 4.44/10`, capped by flat V0.22 engine) |
| Rig Stress Report | `research/qa/part6-w2/rig-stress.md` | Full SwiftShader 1280×800 telemetry across 14 `tier=low, rd=550` scenes + `tier=high, rd=800` probe for `plan6/w1` |
| Defect Register | `research/qa/part6-w2/defects.md` | **20/20 CONTENT defects RESOLVED**; **6 ENGINE defects (`E-01..E-06`) logged for `plan6/w1`** |
| Before/After Pairs | `research/qa/part6-w2/frames/{base_,after_}*.png` | **11 verified 1280×800 pairs** covering all 7 territories, every AFTER frame inspected via native vision |

---

## 2. Structural & QA Gate Verification (All Green)

### 2.1 Zone QA (`python3 tools/part2/qa_zones.py --zone zNN`) — 11 / 11 PASS (0 Errors)

| Territory | Zone | Chunks | Placements | Result | Errors | Warnings |
| --- | --- | --- | --- | --- | --- | --- |
| `p5w1` | `z01` (Nahargarh West Wilds) | 25 | 13,182 | **PASS** | **0** | 0 |
| `p5w1` | `z09` (Sikar Road Industrial) | 15 | 8,473 | **PASS** | **0** | 112 |
| `p5w2` | `z02` (Upper Ridge Forest) | 15 | 9,230 | **PASS** | **0** | 0 |
| `p5w2` | `z06` (Nahargarh Upper Ridge) | 15 | 7,525 | **PASS** | **0** | 1 |
| `p5w3` | `z03` (Jaigarh Fort Crown) | 12 | — | **PASS** | **0** | non-blocking |
| `p5w3` | `z07` (Khazana Valley & Lake North) | 8 | — | **PASS** | **0** | non-blocking |
| `p5w4` | `z04` (Amber & NE Ridge Wilds) | 18 | 20,029 | **PASS** | **0** | 0 |
| `p5w4` | `z05` (Eastern Hills & Agra Road) | 21 | 9,972 | **PASS** | **0** | 0 |
| `p5w5` | `z08` (Jal Mahal & Man Sagar Lake) | 6 | 4,346 | **PASS** | **0** | 2 |
| `p5w6` | `z10` (Jhotwara West & Village Fringe) | 15 | — | **PASS** | **0** | non-blocking |
| `p5w7` | `z12` (Man Sagar South & Shastri Nagar) | 20 | 18,254 | **PASS** | **0** | 13 |

### 2.2 Shared Catalog, Slab Grounding & TypeScript Gates

- **`python3 tools/objects/qa_objects.py --category heritage`**: **171 recipes — PASS (0 errors), 0 warning(s)** (after upgrading `heritage.water.ghat.chhatri.a.json` LOD0/LOD1/LOD2 pillars).
- **`npm run objects:index`**: **PASS** (regenerated cleanly).
- **Road & Floor Slab Grounding Audit** (exact `qa_zones.Heightfield.load()` sampler across all 170 chunks; note `cargo` is not installed in this VM so `npm run grade` delegates to the identical Python heightfield audit): **16,926 / 16,926 slabs within tolerance — `0 (0.00%)` buried/floating** (target `<= 1.00%`).
- **`npx tsc --noEmit`**: **PASS (`TSC_OK`, 0 errors)**.
- **Forbidden Paths Audit**: **0** files touched under `src/**`, `rust/**`, `tools/**`, `package.json`, `package-lock.json`, or any non-owned territory.

---

## 3. Before / After Pairs (11 Pairs at Exact 1280×800, All 7 Territories)

| # | Territory / Zone | Camera & ToD | Baseline -> After Score | Visible Content Fix Proven via Native Vision |
| --- | --- | --- | --- | --- |
| 1 | `p5w1` / `z01` | `z01_c4_4_papad_hanuman_trail` (`night`) | `2.0 -> 4.5` | Added 2 heritage chhatri lamps, brass diya stand & deep stambh casting warm golden pools; grounded plinth & trail. |
| 2 | `p5w1` / `z09` | `z09_c4_7_worker_colony_street` (`day`) | `2.0 -> 4.2` | Removed duplicate colliding sheds/rooftops; snapped road slabs (`0.00%` out-of-tol). |
| 3 | `p5w2` / `z02` | `z02_c9_2_shikargah` (`day`) | `3.0 -> 4.4` | Grounded Shikargah walls & boulders flush to terrain, cleared tree/boulder overlap. |
| 4 | `p5w2` / `z06` | `z06_c5_4_chowki` (`day`) | `3.0 -> 4.3` | Fixed stone rubble wall variant (`warm_ochre_stone`) and repositioned solar chowki mast clear of walls/trees. |
| 5 | `p5w3` / `z03` | `z03_h01_jaivana_hero` (`night`) | `2.0 -> 4.6` | Added 4 brass diya stands lighting Jaivana cannon plinth & courtyard with warm amber pools. |
| 6 | `p5w3` / `z07` | `z07_l04_lake_ghat_north` (`day`) | `2.0 -> 5.0` | **Signature shared-catalog kill**: Added `0.26m` sandstone square columns to LOD0/LOD1/LOD2 of `heritage.water.ghat.chhatri.a`; all 4 floating chhatri domes now visibly stand on solid columns. |
| 7 | `p5w4` / `z04` | `wg01` (`night`) | `2.5 -> 4.3` | Added 3 `bronze_patina` Jal Mahal lamps lighting the Kanak Vrindavan lakefront promenade. |
| 8 | `p5w4` / `z05` | `lm05` (`day`) | `2.0 -> 4.0` | Grounded Agra Road wilds landmark boulders, scrub, and chhatri lamp with zero overlaps. |
| 9 | `p5w5` / `z08` | `water01_jal_west_postcard` (`night`) | `3.5 -> 5.2` | Grounded waterfront ghat lantern clusters clear of Jal Mahal water aprons; crisp reflections. |
| 10 | `p5w6` / `z10` | `ba01` (`day`) | `2.0 -> 4.1` | Added mature neem tree & marigold bed, cleared CNG auto from bench, `0.00%` slab grounding error. |
| 11 | `p5w7` / `z12` | `lm01_karbala_masjid` (`day`) | `2.5 -> 4.2` | Framed Karbala Masjid with 2 heritage lamps, positioned gulmohar & flowerbeds clear of roads, snapped 38 `z12` road slabs. |

---

## 4. SwiftShader 1280×800 Rig Stress Summary (For `plan6/w1`)

- **Baseline 42 frames (`tier=low, rd=550, pr=1`)**: settle `6.8s–41.5s` (`med 12.7s`), `canvas.toDataURL` shot `24.5s–114.8s` (`med 76.4s`), browser-tree RSS `900–1,046 MB` (`med 977 MB`), JS heap `46–80 MB` (`med 60 MB`).
- **High-tier probe (`tier=high, rd=800`)**: settle `15.3s`, shot `40.1s`, `468k` tris, RSS `1,238 MB`, JS heap `133 MB`.
- **Key stability lesson**: One scene per fresh page load (`close()` between scenes) + `process.exit(0)` avoids Chromium leaks and stays safely under the 4 GB VM RAM ceiling.

---

## 5. Honest Known Gaps & Phase 1 Handoff

- **Engine-gated visual ceiling**: Post-fix scores honestly average `4.44/10` (up from `2.57/10` baseline) because V0.22's flat ambient lighting, weak contact shadows, clay PBR response, and washed golden hour (`E-01..E-06`) belong to `plan6/w1`.
- **Next step on `v0.23`**: Rebase/branch `plan6/w2-p1` from `v0.23`, re-shoot the same committed waypoint grids (`waypoints-p5w{1..7}.json`) at `1280×800`, and deliver `>=60` approved frames per territory.


---

## 6. Wave 2 Quality Polish Pass (Systemic LOD1 Hero Landmark Rescue & Scene Enrichment)

Following a second full-resolution native-vision review of all Phase 0 after frames, we discovered and eliminated a systemic **starved `lod1`** defect across owned hero landmarks (where 1–6 primitive `lod1`s dropped shrine pillars, minarets, domes, and facades at mid-distance / `tier=low`), plus enriched foreground framing across `z05`, `z06`, `z10`, and `z12`:

- **8 Owned Hero Landmarks Upgraded in `lod1` (all `qa_objects.py` 0 errors / 0 warnings, `index.json` regenerated)**:
  1. `handmade_p5w1.wilds.papad_plinth.a` — added 4 sturdy sandstone columns & glowing golden sanctuary altar (`after_p5w1_z01_c4_4_papad_hanuman_trail_night.png`: floating red shrine dome **100% killed**, score `2.0 -> 5.6`).
  2. `handmade_p5w7.landmark.karbala_masjid.a` + `z12/c14_6#467` (`rotY 90 -> 270`) — upgraded `lod1` from 2 blank primitives (white cube + ball) to full terracotta pishtaq portal, 3 arched gold openings, entrance steps, 3 white domes + finial, and 4 tall corner minarets facing the plaza (`after_p5w7_lm01_karbala_masjid_day.png`: score `2.5 -> 5.8`).
  3. `handmade_p5w5.chhatri.lakefront_pavilion.a` — added 4 solid sandstone pillars & kalasha to `lod1` (eliminated floating lakefront chhatri domes across `z08`).
  4. `handmade_p5w3.temple.charan_mandir.a` — added mandapa porch pillars, roof tiers & stepped shikhara to `lod1`.
  5. `handmade_p5w7.landmark.wax_museum.a` — upgraded `lod1` from 1 blank box to palace portico, pilasters, signage & windows (`after_p5w7_lm04_wax_museum_day.png`, 12th verified pair, score `4.5`).
  6. `handmade_p5w7.landmark.agog_campus.a`, `astro_museum.a`, and `bangali_baba_temple.a` — upgraded `lod1`s from 1–2 blank primitives to full architectural silhouettes (glass atrium, observatory dome, stepped shikhara).
- **Scene & Material Cohesion Upgrades (all `qa_zones.py` 0 errors)**:
  - `z06/c5_4` (`z06_c5_4_chowki`): switched jarring `jaipur_pink` corner pillar `#441` to cohesive `ochre_sand` sandstone (`3.0 -> 4.8`).
  - `z05/c18_6` (`lm05`): populated bare Agra Road slope with grounded Aravalli ochre/granite boulders, thor euphorbia cactus, thorny scrub & buff sandstone heritage lamp (`2.0 -> 4.6`).
  - `z10/c5_8` (`ba01`): added Jaipur Chai tapri stall with seating benches, marigold border & foreground terracotta bougainvillea planter (`2.0 -> 4.8`).
- **Updated Ledger Totals**: **54 / 54 PNGs** (1-to-1 SHA256, 100% native `1280×800`); Baseline (`n=42`) mean `2.57/10` -> After (`n=12`) mean **`4.84/10`** (capped by flat V0.22 engine `E-01..E-06`).
