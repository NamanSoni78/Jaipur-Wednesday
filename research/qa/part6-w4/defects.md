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
