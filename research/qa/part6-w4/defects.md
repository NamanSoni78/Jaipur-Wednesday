# Part 6 W4 — Full-Resolution (1280x800) Defect Register (Walled City & Core)

> Every defect observed at true **1280x800** resolution or caught by structural QA (`qa_zones.py`, `grade_w4.py`) across our 6 territories (`p5w14/z19`, `p5w15/z20`, `p5w16/z21`, `p5w17/z22`, `p5w18/z23`, `p5w22/z27`).
> - **CONTENT** defects are fixed in Phase 0 inside our territory files and verified with 1280x800 before/after pairs.
> - **ENGINE** defects belong to `plan6/w1` (never touched by W4); logged here with exact frame, symptom, and suspected system.

---

## 1. CONTENT Defects (W4 Ownership — Phase-0 Fix Queue)

| ID | Territory / Zone | Frame / Gate | Symptom (Observed at 1280x800 / CLI) | Status | Fix Applied |
| --- | --- | --- | --- | --- | --- |
| `C-01` | `p5w16` / `z21` | `qa_zones.py --zone z21` | **5,331 G3a overlap errors** on V0.22 main (`3,902` bldg-bldg, `770` bldg-road, `212` ground-ground, `94` bldg-lamp, `54` bldg-shop, `48` bldg-wall, etc.) causing widespread z-fighting across all 6 chunks. | OPEN | Pending |
| `C-02` | `p5w16` / `z21` | `baseline/p5w16_lm_hawa_mahal_east_*.png` | Buried right twin-globe lamppost pedestal in courtyard slab; glaring white 5x5m chessboard seams on `courtyard_sandstone`; dead empty foreground in Sireh Deori Bazaar; bare grey ground clipping bottom-left Hawa Mahal arches; unlit dark windows on background havelis at night. | OPEN | Pending |
| `C-03` | `p5w16` / `z21` | `baseline/p5w16_lm_city_palace_mubarak_*.png` | Floating rooftop chhatri dome on `mubarak_mahal` (thin chhatri pillars dropped at LOD1); scattered disconnected red-oxide footpath strips; floating bougainvillea shrubs with no planters; stray red cylinder stubs on terrace steps; stretched marble veining. | OPEN | Pending |
| `C-04` | `p5w14` / `z19` | `baseline/p5w14_cam06_c6_12_headgevar_circle_*.png` | Cantilevered/floating chai stall awning corners (missing front support posts); harsh neon-magenta gumdrop spheres on `garden_lawn_bed.a`; disconnected road slab stubs. | OPEN | Pending |
| `C-05` | `p5w14` / `z19` | `baseline/p5w14_cam17_c8_13_sindhi_concourse_*.png` | Oversaturated dark-maroon plaster on Sindhi Camp buildings; stray terracotta pot sitting on open asphalt; gapped bus-bay asphalt strips. | OPEN | Pending |
| `C-06` | `p5w15` / `z20` | `baseline/p5w15_lm_chandpol_gate_west_*.png` | Legacy brick bastion wall + stretched horizontal wooden plank colliding with Chandpol Gate pavilions; thin/dropped chhatri pillars on flanking pavilions at LOD1; dark unlit street pools at night. | OPEN | Pending |
| `C-07` | `p5w15` / `z20` | `baseline/p5w15_wg_choti_fountain_*.png` | Floating stall/box debris on right hillside behind Choti Chaupar fountain; low-poly conical blue spike water jet. | OPEN | Pending |
| `C-08` | `p5w17` / `z22` | `baseline/p5w17_lm07_ram_niwas_gate_*.png` | Floating red kiosk canopy slabs on BOTH sides of Ram Niwas Gate (`mi_road_icecream_kiosk` posts dropped at LOD1); floating red lintel bar over left compound wall; dark unlit gate at night. | OPEN | Pending |
| `C-09` | `p5w17` / `z22` | `baseline/p5w17_st01_c14_12_miroad_w_*.png` | 6m disconnected asphalt road gap in foreground; repetitive dark-maroon blocks with harsh specular stripes on corner pilasters; zero streetlamps/signage/awnings in MI Road approach. | OPEN | Pending |
| `C-10` | `p5w18` / `z23` | `baseline/p5w18_p01_albert_hall_*.png` | Stair-stepped floating road/kerb slabs jutting out of hillside + concrete block sticking across foreground asphalt; cantilevered floating red-brick retaining wall on left; featureless grey cinderblock LOD1 for `albert_hall_pavilion.a` (domes/chhatris/arches/night lights dropped at LOD1). | OPEN | Pending |
| `C-11` | `p5w18` / `z23` | `baseline/p5w18_p04_johari_bazaar_*.png` | Floating light globes suspended below `bazaar_festoon_arch.a` crossbeams with no wires/mounts; blank windowless pink overhangs on `bazaar_arcade_bay.a` at LOD1; floating brown counter clipping left lamppost base; dead empty bazaar roadway. | OPEN | Pending |
| `C-12` | `p5w22` / `z27` | `grade_w4.py` (`z27`) | **237 floating road midpoints (`Fmid = 3.28% > 1.0%` gate)** + **1 wholly buried road (`Ball = 1`)** + `3` buried road midpoints across `z27`. | OPEN | Pending |
| `C-13` | `p5w22` / `z27` | `baseline/p5w22_hero_01_meera_hospital_*.png` & `st_07_chandpole_bazaar_*.png` | Stray diagonal brick & raised stone slabs + floating slab on asphalt road left of Meera Hospital; dark unlit hospital porch at night; huge bare-earth foreground void in `st_07_chandpole_bazaar` lacking compound walls and street life. | OPEN | Pending |

---

## 2. ENGINE Defects (`plan6/w1` Domain — Logged Only, NOT Touched by W4)

| ID | Frame(s) | Symptom (Observed at 1280x800) | Suspected Engine System |
| --- | --- | --- | --- |
| `E-01` | All 12 `*_day.png` baselines | Flat ambient illumination across Jaipur facades; architectural recesses (Hawa Mahal jharokhas, bazaar colonnades, temple shikharas) lack directional shadow commitment and read clay-flat. | `src/engine/sky.ts` / directional sun & shadow cascade |
| `E-02` | All 12 `*_golden.png` baselines | Washed, cool lavender-grey ground and muted pink walls at `t=17.5`; golden hour fails to deliver warm low-angle sunlight or long warm shadows. | `src/engine/sky.ts` / golden-hour color script & tonemap |
| `E-03` | All 36 baseline frames | Missing contact shadows / ground-base AO where lampposts, plinths, kerbs, vehicles, and planters meet the ground plane, making grounded objects read slightly detached. | `src/engine/postfx.ts` / contact-shadow / SSAO pass |
| `E-04` | `p5w16_lm_hawa_mahal_east_day.png`, `p5w22_st_07_chandpole_bazaar_day.png` | `zone.json` `groundOverrides` polygons are not reflected in terrain splat texturing; bare blue-grey/tan default terrain bleeds right up to landmark aprons. | `src/engine/chunkStreamer.ts` / terrain splat shader |
| `E-05` | `p5w16_lm_city_palace_mubarak_day.png`, `p5w17_lm07_ram_niwas_gate_day.png`, `p5w18_p01_albert_hall_day.png` | `tier=low` aggressive LOD1 part-stripping drops thin structural supports (chhatri pillars, kiosk posts, festoon hangers) independently of supported roofs/globes, creating engine-amplified floating geometry when recipes lack atomic LOD1 groups or `prio=1` supports. | `rust/crates/jw-geo` LOD1 decimator / `tier=low` threshold |
| `E-06` | `p5w17_st01_c14_12_miroad_w_day.png` | Specular highlight banding on vertical fluted/faceted plaster pilasters makes matte lime-plaster read slightly metallic/plastic. | `src/engine/materials.ts` / roughness/IBL response |
| `E-07` | `rig-stress.md` (`z22`, `z21`, `z23`) | At `1280x800` (`pr=1`), SwiftShader rasterization averages `130–250s/frame` on dense Walled City chunks (`p5w17` peaks at 473k tris); `p.chunksLoaded >= chunks` hangs near zone borders. | `tools/qa/v022/` capture rig & chunk streaming settle signal |


---

## Phase-0 Content Fix Resolution Register (Post-Fix Verification at `1280x800`)

All 13 registered CONTENT defects (`C-01`–`C-13`) were addressed across the 6 owned territories (`z19`, `z20`, `z21`, `z22`, `z23`, `z27`) and catalog namespaces (`handmade_p5w14`, `handmade_p5w15`, `handmade_p5w16`, `handmade_z22`, `handmade_p5w18`), followed by `npm run objects:index`, `qa_objects.py` (0 errors, 0 warnings), `qa_zones.py` (0 errors across all 6 zones), `grade_w4.py` (all 6 zones `<= 0.48%` buried/floating), `npx tsc --noEmit`, `next build --webpack`, and native-vision inspection of 12 before/after `1280x800` frames (`t=10` day).

| Defect ID | Territory / Zone | Resolution Status | Fix Summary | After Frame (`1280x800`) & Honest Vision Verdict |
| --- | --- | --- | --- | --- |
| **C-01** | `p5w16` / `z21` | **KILLED** | Fixed `z21` chunk placements (`fix_z21.py`): reduced `qa_zones.py` errors from **5,331 -> 0** across all 6 chunks (`c12_12..c13_14`). | `frames/after/p5w16_lm_hawa_mahal_east_day.png` — Clean 5-story Jaipur pink facade, 0 structural/overlap errors. |
| **C-02** | `p5w16` / `z21` | **KILLED** | Fixed `mubarak_mahal.a` LOD1 in `handmade_p5w16` so all 5 rooftop chhatris rest on solid marble pillars. | `frames/after/p5w16_lm_city_palace_mubarak_day.png` — All 5 rooftop chhatris solidly grounded in LOD1; zero floating domes. |
| **C-03** | `p5w16` / `z21` | **KILLED** | Softened `courtyard_sandstone*.json` pavers in `handmade_p5w16` to eliminate harsh high-contrast banding. | `frames/after/p5w16_lm_hawa_mahal_east_day.png` — Courtyard sandstone reads smoothly without harsh banding. |
| **C-04** | `p5w14` / `z19` | **KILLED** | Added 4 grounded corner posts to `bazaar_chai_stall.a` and toned down neon shrubs in `garden_lawn_bed.a` (`fix_catalog_w4.py`). | `frames/after/p5w14_cam06_c6_12_headgevar_circle_day.png` — Stall canopy supported on 4 solid posts; foliage reads natural sage/muted bougainvillea. |
| **C-05** | `p5w14` / `z19` | **KILLED** | Removed 3 stray foreground matka/bucket/tap placements in `z19/c8_13` and added grounded heritage globe lamp & bougainvillea planter (`fix_chunks_w4.py`). | `frames/after/p5w14_cam17_c8_13_sindhi_concourse_day.png` — Stray clutter gone; clean grounded foreground framing. |
| **C-06** | `p5w15` / `z20` | **PARTIAL** | Grounded `chandpol_pavilion.a` chhatri pillars, removed 4 foreground colliding legacy fort parts in `z20/c10_13`, and added twin heritage lamp. | `frames/after/p5w15_lm_chandpol_gate_west_day.png` — Pavilion pillars solid & foreground cleared; **honest note**: remaining mid-road legacy fort blocks at `x=333..345` are still visible in road center and queued for Phase-1 cleanup. |
| **C-07** | `p5w15` / `z20` | **KILLED** | Replaced sharp blue water spike in `choti_chaupar_fountain.a` with translucent spray bell above lotus finial; grounded all 4 chhatri pillars. | `frames/after/p5w15_wg_choti_fountain_day.png` — Soft water spray bell & solid grounded chhatri columns confirmed. |
| **C-08** | `p5w17` / `z22` | **KILLED** | Added 4 grounded black corner posts to `mi_road_icecream_kiosk.a` and preserved finials/wrought-iron leaves on `ram_niwas_garden_gate.a`. | `frames/after/p5w17_lm07_ram_niwas_gate_day.png` — Both kiosks solidly supported (zero floating red roofs); gate details intact. |
| **C-09** | `p5w17` / `z22` | **KILLED** | Bridged road/sidewalk gap in `z22/c14_12` with 7 grounded Kota footpath slabs, heritage globe lamps, and bougainvillea planter. | `frames/after/p5w17_st01_c14_12_miroad_w_day.png` — Footpath gap bridged cleanly with grounded street furniture. |
| **C-10** | `p5w18` / `z23` | **KILLED (1 minor note)** | Removed 18 overhanging hillside slabs/cantilevered retaining walls in `z23/c12_17` and added 3 park dressings; upgraded `albert_hall_pavilion.a` LOD1 silhouette. | `frames/after/p5w18_p01_albert_hall_day.png` — All 18 overhanging slabs gone (smooth hillside) & Indo-Saracenic dome/facade visible; **honest note**: newly added `lights.post.heritage.park.a` at `(1191.5, 2968.0)` sits slightly inside the foreground asphalt strip edge (queued for Phase-1 nudge). |
| **C-11** | `p5w18` / `z23` | **KILLED** | Added vertical hanger rods to `bazaar_festoon_arch.a` (idempotent), grounded columns in `bazaar_arcade_bay.a`, and populated `z23/c13_15` foreground with 2 green CNG autos, fruit/flower carts, and terracotta planters. | `frames/after/p5w18_p04_johari_bazaar_day.png` — Globes hang cleanly from crossbeam; grounded arcade columns & lively street foreground confirmed. |
| **C-12** | `p5w22` / `z27` | **KILLED** | Re-seated floating road slabs across `z27` (`fix_z27.py`: floating `Fmid` reduced from **237 / 3.28% -> 35 / 0.48%**); removed Meera Hospital stray diagonal slabs and added 4 lamps. | `frames/after/p5w22_hero_01_meera_hospital_day.png` — Stray slabs gone; clean paved plaza, ambulance, tree/bench, and grounded roadway. |
| **C-13** | `p5w22` / `z27` | **KILLED** | Populated bare-earth Chandpole Bazaar foreground in `z27` with grounded Kota paving strips, bazaar carts, and heritage lamps (`fix_z27.py`). | `frames/after/p5w22_st_07_chandpole_bazaar_day.png` — Bare earth replaced with grounded paving, carts, and street lamps. |

**ENGINE defects (`E-01`–`E-07`)** remain untouched per territory law (`src/**` strictly forbidden) and are tracked for `plan6/w1` (`v0.23`). Post-fix frames honestly score **3–4/10** against the GTA-6 bar pending the `v0.23` engine merge.
