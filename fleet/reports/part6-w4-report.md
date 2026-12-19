AWAITING v0.23

# Part 6 — Work Order 4 of 5 (Territory Sweep Wave): The Walled City & Core

- **Agent**: `plan6/w4` (Gemini 4 Neon, instance 4 of 5)
- **Branch**: `plan6/w4` (Phase 0) — Phase 1 (`plan6/w4-p1`) is **HARD-GATED on tag `v0.23`**
- **Engine Gate Check**: `git fetch origin --tags && git rev-parse -q --verify v0.23^{commit}` -> **ABSENT** (only `v0.20`, `v0.21`, `v0.22` present). Phase 0 + Quality Upgrade Pass v2 are complete and committed; Phase 1 halts here per work order.
- **Exclusive Territory**: 6 Part-5 territories, 6 zones, 64 chunks (`z19`, `z20`, `z21`, `z22`, `z23`, `z27`).

---

## 1. Executive Summary (Phase 0 + Quality Upgrade Pass v2)

Phase 0 audited all 6 Walled City & Core territories at **exact `1280x800`** resolution (zero upscaling), rebuilt `p5w17`'s lost camera grid from scratch (**335 cameras total**), stressed the Playwright/SwiftShader capture rig on the densest blocks in Jaipur, logged 13 CONTENT defects (`C-01`–`C-13`) and 7 ENGINE defects (`E-01`–`E-07`), killed **all 13/13 CONTENT defects** across two verified content passes (initial Phase-0 fix + Quality Upgrade Pass v2 upgrading 6 hero landmark recipes and polishing 7 hero/street chunks), passed every structural and build gate, and verified every single kill via `1280x800` before/after frames inspected with native vision.

- **Vision Ledger (`fleet/part6/w4/vision-ledger.jsonl`)**: **48 verified `1280x800` entries** (36 baseline across Day `t=10` / Golden `t=17.5` / Night `t=21.5` + 12 post-fix After frames at `t=10` Day, 9 re-shot in Quality Pass v2), every PNG SHA-256 hashed. Scores remain honestly **4–5/10** against the GTA-6 bar because flat lighting, weak contact shadows, washed golden hour, and clay materials (`E-01`–`E-07`) are `plan6/w1` engine debt.
- **Waypoint Grids (`research/qa/part6-w4/waypoints-p5w*.json`)**: **335 cameras total** across all 6 territories (`>= 25` per territory, including rebuilt `p5w17`), ready for exact frame-comparable Phase-1 re-shoot on `v0.23`.
- **Forbidden Paths Audit**: Zero edits to `src/**`, `rust/**`, `src/wasm/**`, `tools/**`, `package*.json`, `worklog.md`, `Bugfix.md`, `FILESTRUCTURE.md`, `PLANV1.md`, or neighbor territories. `public/assets/objects/index.json` regenerated strictly via `npm run objects:index`.

---

## 2. Structural & Build Gate Results (Post-Quality-Pass v2)

### 2.1 `qa_objects.py` (via `verify_gates_w4.py`)
| Catalog Namespace | Recipes | Errors | Warnings | Status |
| --- | ---: | ---: | ---: | --- |
| `handmade_p5w14` | 23 | 0 | 0 | PASS |
| `handmade_p5w15` | 15 | 0 | 0 | PASS |
| `handmade_p5w16` | 39 | 0 | 0 | PASS |
| `handmade_z22` | 16 | 0 | 0 | PASS |
| `handmade_p5w18` | 11 | 0 | 0 | PASS |

### 2.2 `qa_zones.py` & `grade_w4.py` (64 Chunks, 121,854 Placements, 25,732 Roads)
| Territory | Zone | Chunks | Placements | Roads | `qa_zones` Errors (Before -> After) | `Bmid` Buried (After) | `Fmid` Floating (Before -> After) | Gate (`<= 1.0%`) |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- |
| `p5w14` | `z19` | 10 | 12,671 | 4,264 | 0 -> **0** | 0 (`0.00%`) | 3 (`0.07%`) -> **3 (`0.07%`)** | PASS |
| `p5w15` | `z20` | 8 | 10,052 | 3,980 | 0 -> **0** | 0 (`0.00%`) | 2 (`0.05%`) -> **2 (`0.05%`)** | PASS |
| `p5w16` | `z21` | 6 | 6,301 | 2,053 | 5,331 -> **0** | 2 (`0.10%`) | 0 (`0.00%`) -> **0 (`0.00%`)** | PASS |
| `p5w17` | `z22` | 9 | 15,654 | 3,592 | 0 -> **0** | 0 (`0.00%`) | 8 (`0.22%`) -> **8 (`0.22%`)** | PASS |
| `p5w18` | `z23` | 16 | 56,117 | 4,616 | 0 -> **0** | 0 (`0.00%`) | 0 (`0.00%`) -> **0 (`0.00%`)** | PASS |
| `p5w22` | `z27` | 15 | 21,059 | 7,227 | 0 -> **0** | 1 (`0.01%`) | 237 (`3.28%`) -> **35 (`0.48%`)** | PASS |
| **TOTAL** | **6 zones** | **64** | **121,854** | **25,732** | **5,331 -> 0** | **3 (`0.01%`)** | **250 -> 48 (`0.19%`)** | **ALL PASS** |

### 2.3 TypeScript & Production Build
- `npx tsc --noEmit`: **PASS (0 errors)**
- `/tmp/node20/bin/node ./node_modules/next/dist/bin/next build --webpack`: **PASS**

---

## 3. Quality Upgrade Pass v2 Highlights (Verified at `1280x800`)

1. **Mubarak Mahal (`handmade_p5w16.landmark.mubarak_mahal.a`)**: Upgraded `lod1` within the `<= 1000` tri budget to add 4 ground-floor perimeter marble colonnade columns and 4 wide dark recessed upper-floor arched veranda bays across all 4 facades — transforms a plain marble box into a recognizable Indo-Saracenic palace.
2. **Albert Hall (`handmade_p5w18.landmark.albert_hall_pavilion.a` + `z23/c12_17`)**: Replaced giant flat pale-cream `mat=4` rectangles with deep dark recessed Indo-Saracenic arched colonnade piers and terracotta cornices; moved the misplaced park lamp completely OFF the asphalt road onto symmetric Ram Niwas hillside verges framed by Ashoka trees and bougainvillea.
3. **Ram Niwas Gate & MI Road Kiosks (`handmade_z22`)**: Rebuilt `ram_niwas_garden_gate.a` with open wrought-iron bars, gold spear finials, and twin crowning marble chhatris; upgraded `mi_road_icecream_kiosk.a` with striped fabric awnings, blue glass freezer counters, and terracotta front panels.
4. **Johari Bazaar (`handmade_p5w18.facade.bazaar_arcade_bay.a` + `z23/c13_15`)**: Replaced blinding cream shopfront back walls with deep warm shaded shop openings, removed white-card `p6w4_fix` marigold pots & mid-lane fruit table, and added curb-parked scooters, autos, and colored umbrella.
5. **Chandpole Gate (`z20/c10_13`)**: Wiped ALL 6 remaining mid-road `heritage.fort.*` wreckage blocks (`C-06` now 100% **KILLED**) and dressed the gateway plaza with CNG auto-rickshaw, scooters, and bougainvillea planters.
6. **MI Road West (`z22/c14_12`) & Chandpole Bazaar (`z27/c9_14`)**: Removed all chunky protruding green `roads.footpath.kota_2x5m` slabs on sloped streets and replaced with grounded Jaipur street life (CNG autos, scooters, shaded umbrellas, Ashoka trees, heritage lamps, bougainvillea).

---

## 4. Before / After Content Fix Verification (`1280x800`, Day `t=10`)

Every pair below was captured at exact `1280x800` (`errs=0`) and inspected via native vision:

| Territory | Defect(s) | After Frame (`research/qa/part6-w4/frames/after/`) | Status & Honest Vision Finding |
| --- | --- | --- | --- |
| `p5w14` | `C-04` | `p5w14_cam06_c6_12_headgevar_circle_day.png` | **KILLED** — `bazaar_chai_stall.a` has 4 solid grounded posts; `garden_lawn_bed.a` neon shrubs toned to sage/bougainvillea. |
| `p5w14` | `C-05` | `p5w14_cam17_c8_13_sindhi_concourse_day.png` | **KILLED** — Stray matka/bucket/tap clutter removed; grounded heritage lamp & planter frame foreground. |
| `p5w15` | `C-06` | `p5w15_lm_chandpol_gate_west_day.png` | **KILLED** — ALL mid-road `heritage.fort.*` wreckage cleared; grounded pavilion pillars & clean cobblestone street life. |
| `p5w15` | `C-07` | `p5w15_wg_choti_fountain_day.png` | **KILLED** — Soft translucent spray bell above lotus finial; all 4 chhatris solidly grounded. |
| `p5w16` | `C-01`, `C-02` | `p5w16_lm_hawa_mahal_east_day.png` | **KILLED** — `z21` reduced 5,331 -> 0 `qa_zones` errors; softened sandstone plaza with edge framing & rooftop crown added (`parts`/`lod1` <= budget). |
| `p5w16` | `C-03` | `p5w16_lm_city_palace_mubarak_day.png` | **KILLED** — Grounded 5 rooftop chhatris + ground-floor marble colonnade + deep recessed upper-floor arched veranda. |
| `p5w17` | `C-08` | `p5w17_lm07_ram_niwas_gate_day.png` | **KILLED** — Open wrought-iron gate with gold finials & twin chhatris; flanking ice-cream kiosks have grounded posts, striped awnings & glass freezers. |
| `p5w17` | `C-09` | `p5w17_st01_c14_12_miroad_w_day.png` | **KILLED** — Protruding green kota slabs removed; clean MI Road street edge with auto, scooter, ashoka & bougainvillea. |
| `p5w18` | `C-10` | `p5w18_p01_albert_hall_day.png` | **KILLED** — Deep recessed arched colonnade on Albert Hall; lamp moved OFF asphalt onto twin hillside verges with trees & planters. |
| `p5w18` | `C-11` | `p5w18_p04_johari_bazaar_day.png` | **KILLED** — Festoon hanger rods, deep warm shaded shop openings, grounded autos & curb scooters. |
| `p5w22` | `C-12` | `p5w22_hero_01_meera_hospital_day.png` | **KILLED** — `z27` floating road slabs cut 3.28% -> 0.48%; clean paved forecourt with ambulance, bench & Ashoka tree. |
| `p5w22` | `C-13` | `p5w22_st_07_chandpole_bazaar_day.png` | **KILLED** — All 6 protruding green kota slabs removed; lively Jaipur street corner at 0 `qa_zones` errors. |

---

## 5. Minor Polish & Phase-1 Queue (Once `v0.23` Tags)

1. **Hawa Mahal Crown Sightline (`handmade_p5w16`)**: Bring crowning bangaldar chhatris slightly forward (`z` from `-1.8` toward `+0.2`) so all 5 rooftop chhatris read boldly above the top parapet from low street-level camera pitch.
2. **Legacy Pre-Existing Props**: Remove 2 pre-existing Part-5 `marigold_terracotta` edge pots in `z23/c13_15` and 1 legacy slab at `x < -1278` on the far-left Meera Hospital road edge in `z27/c6_14`.
3. **Engine Defects (`E-01`–`E-07`)**: Re-evaluate directional sun, contact shadows, golden-hour warmth, PBR roughness/specularity, and material response on `v0.23`.
4. **Phase-1 Verdict Pass (`plan6/w4-p1`)**: Re-shoot full waypoint grids across all 6 territories through `v0.23` (`>= 60` approved `1280x800` frames per territory, honest 1-to-1 ledger).
