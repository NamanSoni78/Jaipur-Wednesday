AWAITING v0.23

# Part 6 — Work Order 4 of 5 (Territory Sweep Wave): The Walled City & Core

- **Agent**: `plan6/w4` (Gemini 4 Neon, instance 4 of 5)
- **Branch**: `plan6/w4` (Phase 0) — Phase 1 (`plan6/w4-p1`) is **HARD-GATED on tag `v0.23`**
- **Engine Gate Check**: `git fetch origin --tags && git rev-parse -q --verify v0.23^{commit}` -> **ABSENT** (only `v0.20`, `v0.21`, `v0.22` present). Phase 0 is complete and committed; execution halts here per work order.
- **Exclusive Territory**: 6 Part-5 territories, 6 zones, 64 chunks (`z19`, `z20`, `z21`, `z22`, `z23`, `z27`).

---

## 1. Executive Summary (Phase 0 — Full-Res Content Pass)

Phase 0 audited all 6 Walled City & Core territories at **exact `1280x800`** resolution (zero upscaling), rebuilt `p5w17`'s lost camera grid from scratch, stressed the Playwright/SwiftShader capture rig on the densest blocks in Jaipur, logged 13 CONTENT defects (`C-01`–`C-13`) and 7 ENGINE defects (`E-01`–`E-07`), fixed all CONTENT defects within owned territory files, passed every structural and build gate, and verified kills via 12 before/after `1280x800` pairs inspected with native vision.

- **Vision Ledger (`fleet/part6/w4/vision-ledger.jsonl`)**: **48 verified `1280x800` entries** (36 baseline across Day `t=10` / Golden `t=17.5` / Night `t=21.5` + 12 post-fix After frames at `t=10` Day), every PNG SHA-256 hashed. Scores remain honestly **2–4/10** against the GTA-6 bar because flat lighting, weak contact shadows, washed golden hour, and clay materials (`E-01`–`E-07`) are `plan6/w1` engine debt.
- **Waypoint Grids (`research/qa/part6-w4/waypoints-p5w*.json`)**: **335 cameras total** across all 6 territories (`>= 25` per territory, including rebuilt `p5w17`), ready for exact frame-comparable Phase-1 re-shoot on `v0.23`.
- **Forbidden Paths Audit**: Zero edits to `src/**`, `rust/**`, `src/wasm/**`, `tools/**`, `package*.json`, `worklog.md`, `Bugfix.md`, `FILESTRUCTURE.md`, `PLANV1.md`, or neighbor territories. `public/assets/objects/index.json` regenerated strictly via `npm run objects:index`.

---

## 2. Structural & Build Gate Results (Post-Fix)

### 2.1 `qa_objects.py` (via `verify_gates_w4.py`)
| Catalog Namespace | Recipes | Errors | Warnings | Status |
| --- | ---: | ---: | ---: | --- |
| `handmade_p5w14` | 23 | 0 | 0 | PASS |
| `handmade_p5w15` | 15 | 0 | 0 | PASS |
| `handmade_p5w16` | 39 | 0 | 0 | PASS |
| `handmade_z22` | 16 | 0 | 0 | PASS |
| `handmade_p5w18` | 11 | 0 | 0 | PASS |

### 2.2 `qa_zones.py` & `grade_w4.py` (64 Chunks, 121,837 Placements, 25,732 Roads)
| Territory | Zone | Chunks | Placements | Roads | `qa_zones` Errors (Before -> After) | `Bmid` Buried (After) | `Fmid` Floating (Before -> After) | Gate (`<= 1.0%`) |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- |
| `p5w14` | `z19` | 10 | 12,671 | 4,264 | 0 -> **0** | 0 (`0.00%`) | 3 (`0.07%`) -> **3 (`0.07%`)** | PASS |
| `p5w15` | `z20` | 8 | 10,054 | 3,980 | 0 -> **0** | 0 (`0.00%`) | 2 (`0.05%`) -> **2 (`0.05%`)** | PASS |
| `p5w16` | `z21` | 6 | 6,291 | 2,053 | 5,331 -> **0** | 2 (`0.10%`) | 0 (`0.00%`) -> **0 (`0.00%`)** | PASS |
| `p5w17` | `z22` | 9 | 15,654 | 3,592 | 0 -> **0** | 0 (`0.00%`) | 8 (`0.22%`) -> **8 (`0.22%`)** | PASS |
| `p5w18` | `z23` | 16 | 56,110 | 4,616 | 0 -> **0** | 0 (`0.00%`) | 0 (`0.00%`) -> **0 (`0.00%`)** | PASS |
| `p5w22` | `z27` | 15 | 21,057 | 7,227 | 0 -> **0** | 1 (`0.01%`) | 237 (`3.28%`) -> **35 (`0.48%`)** | PASS |
| **TOTAL** | **6 zones** | **64** | **121,837** | **25,732** | **5,331 -> 0** | **3 (`0.01%`)** | **250 -> 48 (`0.19%`)** | **ALL PASS** |

### 2.3 TypeScript & Production Build
- `npx tsc --noEmit`: **PASS (0 errors)**
- `/tmp/node20/bin/node ./node_modules/next/dist/bin/next build --webpack`: **PASS** (compiled 9.8s, TypeScript 6.8s, 5/5 static pages)

---

## 3. Waypoint Grids & Rig Stress Summary

- **Waypoint Grids**: Built via `research/qa/part6-w4/build_waypoints.py` into `waypoints-p5w{14,15,16,17,18,22}.json` (**335 cameras total**). `p5w17` (whose Part-5 ledger & cameras were lost to a VM reset) was rebuilt from scratch covering MI Road shopfront spine, Ram Niwas Bagh, Albert Hall frontage, intersections, ground closeups, rooftops, and skylines.
- **Rig Stress (`research/qa/part6-w4/rig-stress.md` + `stress-runs.jsonl`)**: Benchmarked at exact `1280x800`, `pr=1`, `rd<=900` on SwiftShader with strict 1-scene-per-page-load isolation and page close between frames. Zero OOMs across all 48 captures (36 baseline + 12 after), providing worst-case Walled-City telemetry for `plan6/w1`.

---

## 4. Before / After Content Fix Verification (`1280x800`, Day `t=10`)

Every pair below was captured at exact `1280x800` (`errs=0`) and inspected via native vision:

| Territory | Defect(s) | Before Frame (`research/qa/part6-w4/frames/baseline/`) | After Frame (`research/qa/part6-w4/frames/after/`) | Status & Honest Vision Finding |
| --- | --- | --- | --- | --- |
| `p5w14` | `C-04` | `p5w14_cam06_c6_12_headgevar_circle_day.png` | `p5w14_cam06_c6_12_headgevar_circle_day.png` | **KILLED** — `bazaar_chai_stall.a` now has 4 solid grounded corner posts; `garden_lawn_bed.a` neon shrubs toned down to natural sage/muted bougainvillea. |
| `p5w14` | `C-05` | `p5w14_cam17_c8_13_sindhi_concourse_day.png` | `p5w14_cam17_c8_13_sindhi_concourse_day.png` | **KILLED** — Stray matka/bucket/tap clutter removed; grounded heritage globe lamp & bougainvillea planter frame foreground. |
| `p5w15` | `C-06` | `p5w15_lm_chandpol_gate_west_day.png` | `p5w15_lm_chandpol_gate_west_day.png` | **PARTIAL** — Chandpol Pavilion chhatri pillars solid/grounded & 4 foreground colliding legacy fort parts removed + twin heritage lamp added. Mid-road legacy fort blocks at `x=333..345` remain visible (queued for Phase 1). |
| `p5w15` | `C-07` | `p5w15_wg_choti_fountain_day.png` | `p5w15_wg_choti_fountain_day.png` | **KILLED** — Sharp blue water spike replaced with soft translucent spray bell above lotus finial; all 4 chhatris solidly grounded. |
| `p5w16` | `C-01`, `C-03` | `p5w16_lm_hawa_mahal_east_day.png` | `p5w16_lm_hawa_mahal_east_day.png` | **KILLED** — `z21` reduced from 5,331 -> 0 `qa_zones` errors; softened courtyard sandstone pavers; clean 5-story Jaipur pink facade. |
| `p5w16` | `C-02` | `p5w16_lm_city_palace_mubarak_day.png` | `p5w16_lm_city_palace_mubarak_day.png` | **KILLED** — All 5 rooftop chhatris solidly grounded on marble pillars in LOD1 (zero floating domes). |
| `p5w17` | `C-08` | `p5w17_lm07_ram_niwas_gate_day.png` | `p5w17_lm07_ram_niwas_gate_day.png` | **KILLED** — Both `mi_road_icecream_kiosk.a` stalls now have 4 grounded black corner posts (zero floating red roofs); Ram Niwas Gate finials/ironwork intact. |
| `p5w17` | `C-09` | `p5w17_st01_c14_12_miroad_w_day.png` | `p5w17_st01_c14_12_miroad_w_day.png` | **KILLED** — Grounded Kota footpath slabs bridge the road gap cleanly, framed by heritage globe lamps & bougainvillea planter. |
| `p5w18` | `C-10` | `p5w18_p01_albert_hall_day.png` | `p5w18_p01_albert_hall_day.png` | **KILLED (minor note)** — All 18 overhanging hillside slabs/cantilevered retaining walls removed (smooth green hillside + park mounds); Albert Hall LOD1 dome/facade visible. Newly added `lights.post.heritage.park.a` at `(1191.5, 2968.0)` sits slightly inside foreground asphalt edge (queued for Phase-1 nudge). |
| `p5w18` | `C-11` | `p5w18_p04_johari_bazaar_day.png` | `p5w18_p04_johari_bazaar_day.png` | **KILLED** — `bazaar_festoon_arch.a` globes hang cleanly via vertical hanger rods; grounded `bazaar_arcade_bay.a` columns; 2 green CNG autos, fruit/flower carts, and terracotta planters populate roadway. |
| `p5w22` | `C-12` | `p5w22_hero_01_meera_hospital_day.png` | `p5w22_hero_01_meera_hospital_day.png` | **KILLED** — Stray diagonal slabs removed; `z27` floating road slabs dropped from `3.28%` -> `0.48%`; clean paved plaza, ambulance, tree/bench, and grounded road. |
| `p5w22` | `C-13` | `p5w22_st_07_chandpole_bazaar_day.png` | `p5w22_st_07_chandpole_bazaar_day.png` | **KILLED** — Bare-earth foreground populated with grounded Kota paving strips, bazaar carts, and heritage lamps. |

---

## 5. Known Gaps & Phase-1 Queue (Once `v0.23` Tags)

1. **`p5w15` (`C-06` remainder)**: Remove remaining mid-road legacy fort blocks at `x=333..345` in `z20/c10_13`.
2. **`p5w18` (`C-10` minor nudge)**: Shift `lights.post.heritage.park.a` at `(1191.5, 2968.0)` in `z23/c12_17` off the asphalt strip edge onto the park verge.
3. **Engine Defects (`E-01`–`E-07`)**: Re-evaluate directional sun, contact shadows, golden-hour warmth, PBR roughness/specularity, and material response on `v0.23`.
4. **Phase-1 Verdict Pass (`plan6/w4-p1`)**: Re-shoot full waypoint grids across all 6 territories through `v0.23` (`>= 60` approved `1280x800` frames per territory, honest 1-to-1 ledger).
