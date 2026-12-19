# Part 6 W3 — Full-Res 1280x800 Defect Register (Old North City: p5w8–p5w13)

Every defect below was observed directly at native `1280x800` on V0.22 (`7add96c2`) or measured by the exact `jw-bake --grade` ground grader (`grade_w3.py`).
- **CONTENT** defects are owned by `plan6/w3` and fixed in Phase 0 inside our exclusive territory files.
- **ENGINE** defects are owned by `plan6/w1` (or integration) and are logged here with frame + symptom — NEVER patched in `src/**` or `public/world/heroes/**`.

## 1. Automated Ground-Grade Defects (CONTENT)

Baseline run (`python3 research/qa/part5-w10/grade_z14.py <zone>`, exact mirror of `rust/jw-bake --grade`; gate: `<= 1.0%` buried/float road slabs and root placements, `Ball = 0`):

| ID | Territory / Zone | Tag | Symptom (Exact Baseline Numbers) | Status |
| --- | --- | --- | --- | --- |
| `W3-G01` | `p5w8` / `z11` | **CONTENT** | `Fmid=12/111 (10.8% > 1%)`, `rootF=95/3520 (2.7% > 1%)` floating roads and root placements on Nahargarh/Brahmapuri slopes | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-G02` | `p5w8` / `z15` | **CONTENT** | `Fmid=40/1053 (3.8% > 1%)`, `rootF=28/1824 (1.5% > 1%)` floating roads and roots | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-G03` | `p5w10` / `z14` | **CONTENT** | `Fmid=144/5117 (2.8% > 1%)`, `rootF=548/6123 (8.9% > 1%)`, `Bmid=5`, `rootB=36` floating/buried roads and roots on Fort Approach | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-G04` | `p5w11` / `z16` | **CONTENT** | `Fmid=116/6047 (1.9% > 1%)`, `Bmid=1` floating road slabs in Bani Park / Subhash Chowk | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-G05` | `p5w13` / `z18` | **CONTENT** | `Ball=2` wholly buried road slabs (`Bmid=12`, `Fmid=17`) in Railway North Yards | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |

## 2. Visual & Architectural Defects Found at True 1280x800 (CONTENT)

| ID | Territory / Zone | Frame(s) | Tag | Symptom & Root Cause | Status |
| --- | --- | --- | --- | --- | --- |
| `W3-C01` | `p5w8` / `z15` (`c11_8`) | `p5w8_gaitor_01_{day,golden,night}.png` | **CONTENT** | Random red plastic stool (`c11_8[1279]` `furniture.stool.plastic_tall_nilkamal`) and scattered floating brick stepping pavers (`c11_8[1564..1584]` `roads.footpath.paver_2x2m`) littering the Gaitor royal marble cenotaph courtyard. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C02` | `p5w8` / `z11` (`c10_6`) | `p5w8_z11_c10_6_mandir_{day,golden,night}.png` | **CONTENT** | Orphaned freestanding temple doorway (`c10_6[0]` `heritage.temple.garbhagriha.door.a`) with no attached temple walls; diagonal terrain-clipping red courtyard slab (`c10_6[889]`) colliding with `theme.floor.kota.brown_matte` (`c10_6[519]`); isolated washbasin/bucket/matka clutter (`c10_6[895..897]`) against blank wall; left 35% of frame blocked by bastion `c10_6[22]`. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C03` | `p5w9` / `z13` (`c1_8`) | `p5w9_s01_rpa_north_{day,golden,night}.png` | **CONTENT** | Disconnected road slab gaps leaving raw terrain strips; compound wall segments (`bazaar_compound_8m`) with wide gaps and blocking street edge; zero awnings, signage, or bazaar life along street frontage. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C04` | `p5w9` / `z13` (`c2_9`) | `p5w9_s04_sarua_haveli_{day,golden,night}.png` | **CONTENT** | Scooter buried into raised road kerb; stretched/pixelated blocky neon `bougainvillea_hedge_a` cube in foreground; z-fighting/black smeared signboard on Sarua Haveli top parapet; disconnected road slab gap; dim unlit night facade on haveli doors. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C05` | `p5w10` / `z14` (`c8_10`/`c9_10`) | `p5w10_hero_madhavendra_{day,golden,night}.png` | **CONTENT** | Waypoint `hero_madhavendra` at `(-150, 560)` aims at an empty hillside after Round 2 relocated the palace to `cu_madhavendra_summit` (`-255, 485`); cyan-tinted trees on arid Aravalli slope; cliffside buried/floating road segments. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C06` | `p5w10` / `z14` (`c6_10`) | `p5w10_hero_bilal_masjid_{day,golden,night}.png` | **CONTENT** | Floating festive string lights suspended in mid-air with no poles in front of courtyard; disconnected/stepped foreground asphalt road slab ending abruptly in plaza; wall-continuity gaps flanking minarets; 17 remaining z-fighting pairs in `handmade_p5w10` recipes. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C07` | `p5w11` / `z16` (`c15_10`) | `p5w11_hero01_pondrik_park_{day,golden,night}.png` | **CONTENT** | `handmade_p5w11.ground.garden_lawn.a` uses solid neon-magenta plastic spheres for bougainvillea and clips diagonally into sloped terrain; disconnected `pondrik_railing.a` segments with gaps before gate piers; tree planted in middle of paved footpath; broken stepped road segments; dead unlit windows at night. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C08` | `p5w11` / `z16` (`c15_10`) | `p5w11_hero02_subhash_chowk_{day,golden,night}.png` | **CONTENT** | Camera sits staring at two massive blank windowless bright-pink side walls with zero doors, windows, signage, or street frontage (rear/side box walls facing the street); dead dark foreground at night. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C09` | `p5w12` / `z17` (`c17_10`) | `p5w12_c17_10_galta_gate_{day,golden,night}.png` | **CONTENT** | Two massive blank windowless ochre/cream residential back walls dominating foreground (rotated away from street); triangular dark air gap under right building's sloped plinth; disconnected kerb plank sticking out of foreground asphalt; sparse unlit night street. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C10` | `p5w12` / `z17` (`c18_11`) | `p5w12_cu_c18_11_retaining_wall_{day,golden,night}.png` | **CONTENT** | Hillside temple pavilion and brown Kota stone apron slab jutting ~1.5–2 m into thin air off a steep ~30° slope with zero stone retaining-wall plinth underneath. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C11` | `p5w13` / `z18` (`c4_11`) | `p5w13_hero_science_park_{day,golden,night}.png` | **CONTENT** | White-marble utility/toilet box colliding directly into the rear-left corner of the red sandstone chhatri; completely blank white signboard on Science Park entrance archway; thin diagonal floating wire/pole behind right lamp post; disconnected dark-slate walkway slabs on lawn. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |
| `W3-C12` | `p5w13` / `z18` (`c1_12`) | `p5w13_hero_goods_shed_{day,golden,night}.png` | **CONTENT** | Random white bathroom pedestal washbasin sitting on a red-plaid mat in the foreground of a railway freight yard; broken/gapped railway track segments in mid-right background; isolated angled concrete slabs with gravel gaps; weak yard floodlighting at night. | **FIXED** (Phase 0, verified 1280x800 & dual-gate PASS) |

## 3. Engine & Integration Defects Logged for `plan6/w1` (DO NOT TOUCH `src/**`)

| ID | Territory / Frame(s) | Tag | Symptom |
| --- | --- | --- | --- |
| `W3-E01` | `p5w8` (`p5w8_gaitor_01_{day,golden,night}.png`) | **ENGINE/INTEGRATION** | Legacy V0.11 hero GLBs in `public/world/heroes/a4.json` (`a4_gaitor_big.glb`, `a4_gaitor_chhatri_{a..e}.glb`) still render on top of `z15` because `zone.json` `replaces` lacks a `"heroes": true` suppression mechanism, causing untextured white single-post mushroom domes and a floating double-stacked dome to collide with `handmade_p5w8.gaitor.marble_chhatri_pavilion`. |
| `W3-E02` | All 36 baseline frames (`t=10` day) | **ENGINE** | Flat ambient lighting with low sun-to-shadow contrast; vertical facades and sandstone reliefs read flat and clay-like instead of carved stone. |
| `W3-E03` | All 36 baseline frames (`t=17.5` golden) | **ENGINE** | Golden hour (`t=17.5`) renders cool lavender-grey with blue-tinted ground bounce rather than warm Rajasthan amber/gold directional sunlight. |
| `W3-E04` | All 36 baseline frames (all TODs) | **ENGINE** | Weak/absent contact shadows and SSAO (`ao=0` / flat shadow bias) under vehicles, scooters, kerbs, lamp bases, and building plinths, making grounded props read slightly detached. |
| `W3-E05` | All 36 baseline frames (`t=21.5` night) | **ENGINE** | Night ambient floor is too uniformly blue-grey; streetlamp point lights and yard floodlights do not cast warm pools onto surrounding ground/facades, so night scenes rely purely on flat emissive boxes. |
| `W3-E06` | `p5w8` (`gaitor_01`), `p5w13` (`hero_science_park`) | **ENGINE** | Specular/roughness response on Makrana marble and white plaster domes reads like uniform matte clay/plastic with minimal fresnel or stone micro-variation. |

## 4. Phase-0 Closure Summary
- **CONTENT defects**: **17 / 17 FIXED** (`W3-G01`–`W3-G05` ground-grade defects + `W3-C01`–`W3-C12` full-res visual defects). Open CONTENT defects = **0**.
- **Ground-Grade Gate (`grade_w3.py` / `jw-bake --grade` exact port)**: **7 / 7 PASS** (`z11, z13, z14, z15, z16, z17, z18` all `<= 1.0%` buried/float, `Ball = 0`, `unk = 0`).
- **Structural Gate (`qa_zones.py` + `qa_objects.py`)**: **0 errors** across all 7 zones and all 4 modified recipe namespaces (`handmade_p5w11`, `handmade_p5w12`, `handmade_p5w13`, `handmade_z16`).
- **Before/After Proof**: **12 / 12** native `1280x800` pairs visually verified in `research/qa/part6-w3/before_after/INDEX.md`.
- **ENGINE defects (`W3-E01`–`W3-E06`)**: Handed off to `plan6/w1` (zero `src/**` or `public/world/heroes/**` files touched).
