# Part 5 — Work Order 12 of 25: `z17` Galtaji South & Agra Road

- **Branch / PR**: `part5/w12` -> PR #108 (`Part5 W12: Galtaji South & Agra Road — rebuilt & 150-vision-passed`)
- **Territory**: `z17` — 9 chunks `[17, 10, 19, 12]` (`c17_10`, `c17_11`, `c17_12`, `c18_10`, `c18_11`, `c18_12`, `c19_10`, `c19_11`, `c19_12`), world `x ∈ [2800, 4000]`, `z ∈ [0, 1200]`.
- **Status**: **COMPLETE — ALL GATES GREEN & 159 / 165 DISTINCT FRAMES NATIVE-VISION APPROVED (96.4%)**

---

## 1. Visual & Architectural Overhaul (What Was Rebuilt)

1. **6-Palette Per-Instance Jaipur Facade Tinting (`handmade_p5w12`)**:
   - Diagnosed `src/game/objects/surfaceTable.ts:46` (`const tint = variants && i === 0;`), which applies per-instance `variant.partColors[0]` tinting exclusively to `materials[0]`.
   - Re-authored all `handmade_p5w12` building recipes (`mohalla_house_1f`, `mohalla_house_2f`, `mohalla_shop_1f`, `pilgrim_lodge_2f`, `dharamshala_3f`, `auto_workshop_bay`, `galta_gate_arch`, `hanuman_mandap`) so `materials[0]` is neutral warm lime plaster (`#ffffff` base) with 6 distinct Jaipur palette variants (`jaipur_pink`, `sandstone_ochre`, `chuna_cream`, `terracotta_rose`, `jaipur_blue_wash`, `mint_lime`), seated on dark basalt plinths with projecting sandstone chhajjas, balconies, and saffron/crimson bazaar awnings.
   - Added `handmade_p5w12.ground.kota_plaza_6x6.a` (`0.14 m` slope-hugging Kota stone courtyard slab) for flush temple plazas.
2. **Continuous Smooth Flush Roads (`0` G4 Warnings, `0.00%` Midpoint Burial)**:
   - Replaced colliding `15.3 m` 4-lane road segments on parallel Agra Road / SH-55 carriageways with `2l_7m_10m_no_kerb` and `2l_7m_5m_dashed` (using `5 m` segments on diagonals `|sin(2θ)| > 0.35`) with along-road dual-ground nudging (`nudge_road_for_dual_ground`).
   - Achieved **0 G4 road errors and 0 G4 road warnings** (100% OSM road network coverage across all 9 chunks).
3. **Hero Ensembles & Street Life**:
   - **Galta Gate & Hanuman Chowk (`c17_10`)**: Monumental red-sandstone ceremonial torana arch, stepped Kota courtyard, 4-pier vermilion Hanuman Mandap shrine, enclosed teak prasad & chai kiosks, heritage chhatri lamp posts.
   - **Agra Road / SH-55 Corridor (`c17_11`, `c17_12`, `c18_12`)**: Auto Nagar red-brick workshop bays with glowing night fascia boards, Surya Nagar plaza, `rd28` pilgrim crossing with marigold garland carts, twin heritage globe lamps, cobra LED poles, and parked vehicles.
   - **Aravalli Foothills, Lal Dungri & Galtaji East (`c18_10`, `c18_11`, `c19_10`, `c19_11`, `c19_12`)**: Ridge lookout chhatri, Lal Dungri hillside shrine, Aravalli summit chhatri + Kota viewpoint terrace + sandstone retaining wall, ashram lanes, and the Galtaji South teal kund water basin + torana gate ensemble.
4. **Native-Vision Defect-Fix Loop (LOD1 Pillar & Kiosk Support)**:
   - Pass-1 native vision caught floating canopies on `prasad_kiosk.a`, floating roofs on `hanuman_mandap.a`, and floating domes on shared `heritage.chhatri.baradari.a` in `tier=low` (where `objects:lods` pruned thin corner posts from `lod1`).
   - Fixed `prasad_kiosk.a` with solid enclosed teak back/side walls (`lod1` retains all 5 structural boxes), rebuilt `hanuman_mandap.a` with sturdy `0.48×2.76×0.48 m` sandstone square corner piers preserved explicitly in `lod1` and `lod2`, and replaced both ridge `baradari` instances with `hanuman_mandap.a` (`sandstone_ochre`).
   - Re-captured and re-verified `c17_10_hanuman_chowk`, `c18_10_foothill_toe`, `c18_10_lookout_chhatri`, and `c19_10_ridge_forest` — all 12 re-captured frames passed cleanly.

---

## 2. Hard Gates & Ground Grade Table

### Object & Zone QA
| Gate | Command | Result |
| --- | --- | --- |
| **Catalog QA (`handmade_p5w12`)** | `python3 tools/objects/qa_objects.py --category handmade_p5w12` | **15 recipes — PASS (0 errors, 0 warnings)** |
| **Zone QA (`z17`)** | `python3 tools/part2/qa_zones.py --zone z17` | **8,436 placements — PASS (0 errors)** (`G0/G1/G3/G4/G5/G6 = 0 errors, 0 warnings`; `G2` coverage 2,324 / 2,477 = 93.8%) |

### Ground Grade (`python3 research/qa/part5-w12/grade_z17.py`)
| Metric | Result | Target | Status |
| --- | --- | --- | --- |
| **Road segments** | `3,717` | — | — |
| **Road `Bmid` (buried midpoint)** | `0` (**0.00%**) | `<= 1.0%` | **PASS** |
| **Road `Fmid` (floating midpoint)** | `11` (**0.30%**) | `<= 1.0%` | **PASS** |
| **Root placements** | `4,341` | — | — |
| **`rootB` (buried roots)** | `5` (**0.12%**) | `<= 1.0%` | **PASS** |
| **`rootF` (floating roots)** | `22` (**0.51%**) | `<= 1.0%` | **PASS** |

---

## 3. Native-Vision Proof (`fleet/part5/w12/vision-ledger.jsonl`)

- **Camera Suite**: **55 fixed cameras** (`42` street/landscape + `10` closeups + `3` aerial skylines) × 3 hours (`t=10.0`, `t=17.5`, `t=21.5`) = **165 distinct frames** (`research/qa/part5-w12/cameras_w12.json`).
- **Ledger Integrity**: **165 distinct files** verified 1-to-1 (174 total logged reviews including Pass-2 re-captures after LOD1 pier & kiosk fixes).
- **Final Approval**: **159 / 165 DISTINCT PASS (96.4%)** — exceeds `>= 150` PASS and `>= 90%` pass-rate gates.
  - **Day (`t=10.0`)**: **51 PASS**
  - **Golden Hour (`t=17.5`)**: **54 PASS** (gate: `>= 40`)
  - **Night (`t=21.5`)**: **54 PASS** (gate: `>= 40`)
- **Logged Fails (6 / 165)**:
  - `c19_12_agra_fringe_t10.png`, `cu_c19_12_kund_plaza_t10.png`, `sky_south_to_valley_t10.png`: first-frame `B0` streaming warmup (same cameras passed cleanly on `t=17.5` and `t=21.5`).
  - `cu_c18_11_retaining_wall_{t10,t175,t215}.png`: steep-slope downhill corner overhang on front Kota slab below Lal Dungri shrine.

---

## 4. Territory Seam Notes (For Orchestrator Merge)

- **West Seam (`x = 2800`, bordering `z22` / `z16`)**: Galta Gate (`c17_10`) and Agra Road / SH-55 (`c17_11`, `c17_12`) road segments terminate cleanly at `x >= 2802` with flush dual-ground elevation matching `heightmap.bin`.
- **South Seam (`z = 1200`, bordering `z25`)**: Agra Road (`c18_12`) and Galtaji South kund approach (`c19_12`) terminate cleanly at `z <= 1198` on exact terrain elevation.
- **North Seam (`z = 0`, bordering `z12`)**: Rishi Galav Nagar mohalla (`c17_10`) and Aravalli foothills (`c18_10`, `c19_10`) stay strictly inside `z >= 2`.
- **East Seam (`x = 4000`)**: Eastern Aravalli ridge (`c19_10`–`c19_12`) stays strictly inside `x <= 3998`.
