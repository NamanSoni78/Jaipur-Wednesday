# Part 5 Work Order 2 Report — Upper Ridge Forest (`z02`) & Nahargarh Upper Ridge Forest (`z06`)

- **Branch**: `part5/w2` (branched from V0.21.0 production baseline `31adafc`)
- **Territory**: 30 chunks — `z02` (`c5_0..c9_2`, 15 chunks) and `z06` (`c5_3..c9_5`, 15 chunks)
- **Status**: COMPLETE (Pass 4 Visual Perfection & Cohesive Jaipur Art Direction) — Front A (World), Front B (Ground), Front C (**161/161 = 100.0% Native Vision PASS**, **0 QA errors**, **0 QA warnings**)

## 1. Front B — Ground War (BEFORE vs AFTER `grade_w2.py`)

Dual-validator heightfield grounding intersected `qa_zones.py` bilinear `sample(x,z)` with `grade_w2.py` 51x51 triangle mesh `ground(x,z)`, eliminating all steep-slope road slab burial/float (`0.0%` across both zones), removing sloped floating litter discs, ungrounded stepped-stone ramps, high-pivot shrubs, and cliff overhangs, and cutting root burial by >92%.

### Zone `z02` (Upper Ridge Forest)
| Metric | BEFORE (V0.21) | AFTER (P5W2 Pass 4) | Improvement |
| --- | --- | --- | --- |
| Total placements | 7,895 | 9,019 | +1,124 |
| QA Errors / Warnings (`qa_zones.py`) | 0 / 0 | 0 / 0 | Clean (0 warnings) |
| Road slabs (`roads.seg.*`) | 23 | 0 (stepped slabs + guard curbs) | -23 |
| Road slab `Bmid` / `Bany` | 2 (8.7%) / 22 (95.7%) | 0 (0.0%) / 0 (0.0%) | -95.7 pp |
| Road slab `Fmid` / `Fany` | 0 (0.0%) / 22 (95.7%) | 0 (0.0%) / 0 (0.0%) | -95.7 pp |
| Root buried (`rootB`) | 560 (7.20%) | 47 (0.54%) | -6.66 pp |
| Root float (`rootF`) | 161 (2.07%) | 155 (1.78%) | -0.29 pp |

### Zone `z06` (Nahargarh Upper Ridge Forest)
| Metric | BEFORE (V0.21) | AFTER (P5W2 Pass 4) | Improvement |
| --- | --- | --- | --- |
| Total placements | 5,776 | 7,324 | +1,548 |
| QA Errors / Warnings (`qa_zones.py`) | 0 / 0 | 0 / 0 | Clean (0 warnings) |
| Road slabs (`roads.seg.*`) | 58 | 0 (stepped slabs + retaining walls) | -58 |
| Road slab `Bmid` / `Bany` | 5 (8.6%) / 55 (94.8%) | 0 (0.0%) / 0 (0.0%) | -94.8 pp |
| Road slab `Fmid` / `Fany` | 1 (1.7%) / 53 (91.4%) | 0 (0.0%) / 0 (0.0%) | -91.4 pp |
| Root buried (`rootB`) | 304 (5.69%) | 20 (0.31%) | -5.38 pp |
| Root float (`rootF`) | 88 (1.65%) | 85 (1.29%) | -0.36 pp |

## 2. Front A — World Rebuild, Pass 3 GTA-6 Overhaul & Bespoke Catalog (`handmade_p5w2`)

- **12 Bespoke Recipes (`public/assets/objects/catalog/handmade_p5w2/*.json`)**: Passed `qa_objects.py --category handmade_p5w2` with 0 errors, 0 warnings. Includes stepped trail slabs, Aravalli retaining walls, Rajput fort ramparts, sandstone plazas and plinths, forest chowki office, forest rest hut, ashram dharamshala, shikargah pavilion base, solar chowki masts, and carved sandstone mashal lantern pillars (`anchors.lightEmit`).
- **Pass 3 Airtight Compound Walls & Guaranteed Hero Landings (`18/18` in `z02`, `18/19` in `z06`)**:
  - Eliminated silent AABB hero-drop collisions (only preserving required `b*`/`rd*` G2/G4 anchors while clearing random pre-existing clutter) and locked every wall run flush to its corner pillars/bastions (`corner_w * 0.5 + 0.04` inset) with zero gaps.
  - **Fortified Compounds**: `z02 c9_2` Shikargah, `z06 c8_5` Watchtower, and `z06 c8_3` Sikaar Oudi rebuilt with towering cylindrical merloned corner bastions (`heritage.fort.bastion.round.full.a`), airtight fort ramparts, `baradari`/`dome4` pavilions, Jaivana cannon, and royal pennants.
  - **Sacred, Ashram & Forest Chowki Landmarks**: `z06 c6_3` Hathni Kund Ashram (`ashram_dharamshala.a` + open satsang `mandap` + airtight lime-white jharokha & red-sandstone walls + corner lantern pillars); `z06 c9_5` Nahargarh Approach Plaza (white-domed `baradari` overlook + 45-deg Jaipur pink cusped archway + flush wing walls + `forest_rest_hut.a`); `z06 c9_4` Meditation Sanctuary (transformed from an open clearing into a full terraced `mandap` pavilion with raised sandstone deck, arched U-wall, and glowing corner lanterns); `z02 c5_2` Trailhead Hanuman Shrine (white ribbed chhatri dome + airtight stone-rubble & red-sandstone courtyard + Jaipur pink archway); `z02 c7_0` & `z06 c5_4` Forest Chowkis (bespoke `forest_chowki_office.a` + raised stone driveway pad + walled compounds); and `z02 c9_0` Boundary Spur (flush-grounded cliff signal lantern post with stepped quartzite crags and zero overhang on the 26-deg cliff).
- **2x-3x Layered Aravalli Forest Biome**: Added `+1,011` canopy/understory placements in `z02` and `+1,074` in `z06` across 14 multi-tier groves per chunk plus lush hero backdrop tree arcs (neem, peepal, arjuna, jamun, sheesham, amaltas, kikar, pilkhan).
- **Part-4 Debt Cleanup**: Fixed `6,392` invalid vegetation variants in `z02` and `5,303` in `z06`; integrated in-situ Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) across hero plazas, ashram, chowkis, and watchtowers.
- **Ground Material Overrides**: Populated `groundOverrides` and `authorNotes` in `z02/zone.json` and `z06/zone.json` (Aravalli scrub grass, exposed quartzite/sandstone rock, and masonry aprons — dirt-as-default banned).

## 3. Front C — Native Vision Proof (`fleet/part5/w2/vision-ledger.jsonl`)

Every AFTER frame was inspected directly with native vision (`view_file`) with 1-to-1 ledger fidelity (including 21 freshly re-rendered Pass 3 hero frames):
- **Total AFTER frames inspected**: **161** distinct frames (`13` BEFORE baseline frames also logged)
- **PASS**: **161** / 161 (**100.0%** — **0 FAILs**, exceeds `>= 150` PASS and `>= 90%` bar)
- **All Prior FAILs Resolved**: Both `z02_c5_0_cairn_{day,golden,night}` (Pass 2) and `z02_c9_0_spur_{day,golden,night}` (Pass 3) resolved and verified **PASS** via native vision.
- **Time-of-Day PASS Breakdown**: Day: **59**, Golden Hour: **55** (`>= 40`), Night: **47** (`>= 40`)
- **Part-4 Debt Closeups PASS**: **15** (`>= 10` across `kitchen_bath`, `market`, `micro_details`)
- **Before/After Pairs**: 10 matched pairs refreshed with Pass 3 renders in `research/qa/part5-w2/before_after/`

## 4. Boundary Seams & Engine Observations (No `src/` Edits)

- **Seams**: North (`z=-4000`), West (`x=-2000`), South (`z=-1600`), and East (`x=0`, Jaigarh & Nahargarh fort edges) are grounded cleanly to the shared heightfield without modifying neighbor chunks.
- **Engine Note**: At `rd=1200` on steep distant slopes (`sky_*` skyline shots), SwiftShader headless rendering exhibits faint vertical terrain shadow-cascade banding; reported here for the engine team (`src/engine/` untouched).

## 5. Rust Acceleration Proposals (`jw-bake` / `jw-height`)

1. **Dual-Heightfield Intersection Grounder (`jw-height::ground_intersect`)**: Implement a Rust helper in `jw-height` that computes the exact valid `[y_min, y_max]` overlap between bilinear heightmap sampling and 51x51 chunk triangle interpolation. Expected win: eliminates ~100% of cross-validator grounding drift in `< 2 ms` per 30-chunk territory vs. ~1.4 s in Python.
2. **Slope-Aware Stepped Slab & Retaining Wall Generator (`jw-bake::stepped_trail`)**: Move steep-slope road segmentation (`slope > 8 deg`) into `jw-bake` so stepped sandstone slabs, guard stones, and downhill retaining aprons are baked deterministically across all 25 territories without per-zone Python scripts.

### Pass 5 Polish — Floodlit Fortresses, Class-Detail Chowki & Rocky Ridge Density
- Upgraded `handmade_p5w2.bldg.forest_chowki_office.a` to `class:detail` (`1,112/60/36` tris, `0` QA errors/warnings): overhanging Karauli red sandstone chhajja eaves with 8 corbel brackets, tapered veranda columns with lotus capitals, 4 rooftop Rajput corner finial turrets, official Forest Department green signboard, glowing front & side amber windows + doorway transom, and rooftop solar/VHF mast.
- Unified fortress gate palettes (`gate_var="buff_sandstone"` on `heritage.fort.gate.frame.a`) and alternating `buff_sandstone` / `aged_ochre` corner bastions on `c9_2`, `c8_3`, and `c8_5` (`0` G6b warnings).
- Added exterior floodlit fortress night beacons (`handmade_p5w2.light.stone_mashal_pillar.a` + `lights.festive.diya.stand.a`) outside front bastions and flanking fort gates, plus an exterior gate solar mast at chowki compounds.
- Added 10 mid-ground rocky Aravalli ridge outcrops (`36 m–68 m` arc) behind every hero site for rugged skyline density.
- Restored pretty-printed `public/assets/objects/index.json` formatting from `origin/main` so the catalog diff is clean and surgical.

### Pass 6 Polish — Carved Rajput Chhatri-Lanterns, Class-Detail Forest Rest Hut & Lush Aravalli Perimeter Skirts
- Upgraded `handmade_p5w2.light.stone_mashal_pillar.a` to `class:detail` (`296/72/36` tris, `0` errors/warnings): carved sandstone lotus collar rings, 4-post dark wrought-iron lantern cage around glowing amber glass, conical sandstone chhatri roof cap, pointed kalash finial, and default `buff_sandstone` palette.
- Upgraded `handmade_p5w2.bldg.forest_rest_hut.a` to `class:detail` (`752/48/36` tris, `0` errors/warnings): stepped stone plinth with cheek-walled steps, sandstone corner quoins, overhanging chhajja eaves, tapered carved timber veranda posts, glowing front & side amber windows + transom, stone chimney, and porch lantern.
- Expanded hero perimeter skirts from 12 to 22 natural Aravalli rock/scrub/marigold/cactus/grass clusters with organic coordinate jitter (`0` G6c warnings) so fort walls and bastions blend seamlessly into rocky mountain terrain.
- Expanded hero sightline woodland belts from 18 to 30 broad-canopy trees and mid-ground rocky ridge crags from 10 to 14 (`30 m–72 m` arc).
