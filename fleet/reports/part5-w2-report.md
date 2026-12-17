# Part 5 Work Order 2 Report — Upper Ridge Forest (`z02`) & Nahargarh Upper Ridge Forest (`z06`)

- **Branch**: `part5/w2` (branched from V0.21.0 production baseline `31adafc`)
- **Territory**: 30 chunks — `z02` (`c5_0..c9_2`, 15 chunks) and `z06` (`c5_3..c9_5`, 15 chunks)
- **Status**: COMPLETE (Pass 2 GTA-6 Ridge Elevation) — Front A (World), Front B (Ground), Front C (158/161 Native Vision PASS, 0 QA errors, 0 QA warnings)

## 1. Front B — Ground War (BEFORE vs AFTER `grade_w2.py`)

Dual-validator heightfield grounding intersected `qa_zones.py` bilinear `sample(x,z)` with `grade_w2.py` 51x51 triangle mesh `ground(x,z)`, eliminating all steep-slope road slab burial/float (`0.0%` across both zones), removing sloped floating litter discs, ungrounded stepped-stone ramps, and high-pivot shrubs, and cutting root burial by >92%.

### Zone `z02` (Upper Ridge Forest)
| Metric | BEFORE (V0.21) | AFTER (P5W2 Pass 2) | Improvement |
| --- | --- | --- | --- |
| Total placements | 7,895 | 8,890 | +995 |
| QA Errors / Warnings (`qa_zones.py`) | 0 / 0 | 0 / 0 | Clean (0 warnings) |
| Road slabs (`roads.seg.*`) | 23 | 0 (stepped slabs + guard curbs) | -23 |
| Road slab `Bmid` / `Bany` | 2 (8.7%) / 22 (95.7%) | 0 (0.0%) / 0 (0.0%) | -95.7 pp |
| Road slab `Fmid` / `Fany` | 0 (0.0%) / 22 (95.7%) | 0 (0.0%) / 0 (0.0%) | -95.7 pp |
| Root buried (`rootB`) | 560 (7.20%) | 47 (0.55%) | -6.65 pp |
| Root float (`rootF`) | 161 (2.07%) | 151 (1.76%) | -0.31 pp |

### Zone `z06` (Nahargarh Upper Ridge Forest)
| Metric | BEFORE (V0.21) | AFTER (P5W2 Pass 2) | Improvement |
| --- | --- | --- | --- |
| Total placements | 5,776 | 7,212 | +1,436 |
| QA Errors / Warnings (`qa_zones.py`) | 0 / 0 | 0 / 0 | Clean (0 warnings) |
| Road slabs (`roads.seg.*`) | 58 | 0 (stepped slabs + retaining walls) | -58 |
| Road slab `Bmid` / `Bany` | 5 (8.6%) / 55 (94.8%) | 0 (0.0%) / 0 (0.0%) | -94.8 pp |
| Road slab `Fmid` / `Fany` | 1 (1.7%) / 53 (91.4%) | 0 (0.0%) / 0 (0.0%) | -91.4 pp |
| Root buried (`rootB`) | 304 (5.69%) | 20 (0.31%) | -5.38 pp |
| Root float (`rootF`) | 88 (1.65%) | 85 (1.31%) | -0.34 pp |

## 2. Front A — World Rebuild, Pass 2 Elevation & Bespoke Catalog (`handmade_p5w2`)

- **12 Bespoke Recipes (`public/assets/objects/catalog/handmade_p5w2/*.json`)**: Passed `qa_objects.py --category handmade_p5w2` with 0 errors, 0 warnings. Includes stepped trail slabs, Aravalli retaining walls, Rajput fort ramparts, sandstone plazas and plinths, forest chowki office, forest rest hut, ashram dharamshala, shikargah pavilion base, solar chowki masts, and carved sandstone mashal lantern pillars (`anchors.lightEmit`).
- **Pass 2 Monumental Rajput Hero Ensembles**:
  - Fortified compounds (`z06 c8_5` Watchtower, `z02 c9_2` Shikargah, `z06 c8_3` Sikaar Oudi) upgraded with 4 corner cylindrical merloned bastions (`heritage.fort.bastion.round.full.a`), matching-height rampart walls, grand gates, paved sandstone decks, Jaivana cannon, pennant, and bougainvillea drapes.
  - Sacred & approach landmarks (`z06 c9_5` Nahargarh Approach Plaza, `z06 c6_3` Hathni Kund Ashram, `z06 c7_4` Sadhu Kuti, `z02 c5_2` Trail Shrine, `z02 c7_0` Forest Chowki) upgraded with carved sandstone corner lantern pillars, alternating lime-white jharokha & red-sandstone walls, Jaipur pink-sandstone cusped archways (`heritage.arch.cusped.wide.a`), domed chhatris (`baradari.a`, `mandap.open.a`, `dome4.a`, `dome8.a`), and sacred peepal/marigold framing.
- **2x-3x Layered Aravalli Forest Biome**: Added `+1,011` canopy/understory placements in `z02` and `+1,070` in `z06` across 14 multi-tier groves per chunk (neem, peepal, arjuna, jamun, sheesham, amaltas, kikar, pilkhan over monsoon grass, ber scrub, marigolds, and quartzite crags).
- **Part-4 Debt Cleanup**: Fixed `6,392` invalid vegetation variants in `z02` and `5,303` in `z06`; integrated `+102` in-situ Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) across hero plazas, ashram, chowkis, and watchtowers.
- **Ground Material Overrides**: Populated `groundOverrides` and `authorNotes` in `z02/zone.json` and `z06/zone.json` (Aravalli scrub grass, exposed quartzite/sandstone rock, and masonry aprons — dirt-as-default banned).

## 3. Front C — Native Vision Proof (`fleet/part5/w2/vision-ledger.jsonl`)

Every AFTER frame was inspected directly with native vision (`view_file`) with 1-to-1 ledger fidelity (including 30 freshly re-rendered Pass 2 hero frames):
- **Total AFTER frames inspected**: **161** distinct frames (`13` BEFORE baseline frames also logged)
- **PASS**: **158** / 161 (**98.1%** — exceeds `>= 150` PASS and `>= 90%` bar)
- **Honest FAILs**: **3** frames (`z02_c9_0_spur_{day,golden,night}`: twin cylindrical Rajput bastions & crag buttresses replaced the Pass 1 flat overhang, though the right bastion's downhill rim still exhibits a minor overhang triangle on the 35-deg cliff)
- **Resolved from Pass 1**: `z02_c5_0_cairn_{day,golden,night}` upgraded from FAIL to **PASS** after removing floating litter discs and ungrounded scrub/rocks.
- **Time-of-Day PASS Breakdown**: Day: **58**, Golden Hour: **54** (`>= 40`), Night: **46** (`>= 40`)
- **Part-4 Debt Closeups PASS**: **15** (`>= 10` across `kitchen_bath`, `market`, `micro_details`)
- **Before/After Pairs**: 10 matched pairs refreshed with Pass 2 renders in `research/qa/part5-w2/before_after/`

## 4. Boundary Seams & Engine Observations (No `src/` Edits)

- **Seams**: North (`z=-4000`), West (`x=-2000`), South (`z=-1600`), and East (`x=0`, Jaigarh & Nahargarh fort edges) are grounded cleanly to the shared heightfield without modifying neighbor chunks.
- **Engine Note**: At `rd=1200` on steep distant slopes (`sky_*` skyline shots), SwiftShader headless rendering exhibits faint vertical terrain shadow-cascade banding; reported here for the engine team (`src/engine/` untouched).

## 5. Rust Acceleration Proposals (`jw-bake` / `jw-height`)

1. **Dual-Heightfield Intersection Grounder (`jw-height::ground_intersect`)**: Implement a Rust helper in `jw-height` that computes the exact valid `[y_min, y_max]` overlap between bilinear heightmap sampling and 51x51 chunk triangle interpolation. Expected win: eliminates ~100% of cross-validator grounding drift in `< 2 ms` per 30-chunk territory vs. ~1.4 s in Python.
2. **Slope-Aware Stepped Slab & Retaining Wall Generator (`jw-bake::stepped_trail`)**: Move steep-slope road segmentation (`slope > 8 deg`) into `jw-bake` so stepped sandstone slabs, guard stones, and downhill retaining aprons are baked deterministically across all 25 territories without per-zone Python scripts.
