# Part 5 — Work Order 2 Report: Upper Ridge Forest (`z02`) & Nahargarh Upper Ridge Forest (`z06`)

**Branch:** `part5/w2` (branched from V0.21.0 production `31adafc`)
**Territory:** 30 exclusive chunks — `z02` (`[5, 0, 9, 2]`, `c5_0..c9_2`) and `z06` (`[5, 3, 9, 5]`, `c5_3..c9_5`)
**Status:** In Progress — Baseline Audit Complete

---

## 1. Work Plan

1. **Baseline Ground & Visual Audit (BEFORE)**
   - Run `qa_zones.py` on `z02` and `z06`, `tsc --noEmit`, and `research/qa/part5-w2/grade_w2.py` (1:1 Python mirror of `jw-bake --grade` since `cargo` is not installed in this VM).
   - Build `research/qa/part5-w2/capture_w2.mjs` with a fixed camera grid covering all 30 chunks, hero landmarks, road/trail grade segments, compound walls, skyline views from outside the rect looking in, and Part-4 debt-prop closeups (`kitchen_bath`, `micro_details`, `market`).
   - Capture BEFORE baseline shots (including F4 burial/float debug frames) and inspect with native vision.
2. **Front B — The Ground War**
   - Re-ground every root placement (`vegetation`, `vehicles`, `lights.post`, `handmade_p5w2.bldg`) onto the exact 51x51 per-chunk piecewise-linear terrain mesh (`ground(x, z)` with `+0.02 m` lift) so root burial/float drops from 9.27% (`z02`) / 7.33% (`z06`) to 0.00%.
   - Replace long horizontal 10 m `roads.seg.*` slabs on steep Aravalli grades with properly seated, grade-conforming trail/step modules + stone kerbs/retaining walls so road slab burial/float drops below `1.0%` (target `0%`).
   - Add authentic `groundOverrides` metadata to `z02/zone.json` and `z06/zone.json` and physical dressed-sandstone/Kota/quartzite plinths, trailheads, and shrine aprons (eliminating raw default dirt under structures and plazas).
3. **Front A — The World Rebuild**
   - Fix all 7,249 G1 broken Part-4 vegetation variant names (`z02`: 6,678, `z06`: 571) using ecologically stratified, non-repeating Aravalli variants (`aravalli_olive`, `dry_thorn`, `monsoon_green`, `aravalli_ochre`, `jaipur_pink`, etc.).
   - Fix the 2 G3a road-tree overlaps in `z06` (`c5_4`, `c6_4`).
   - Author custom `handmade_p5w2` Aravalli sanctuary recipes (`handmade_p5w2.*`) for stepped sandstone trail retaining walls, dressed compound walls/gates, watchtower/shrine plinths, and warm night-lit sanctuary diyas/solar chowki lamps (`anchors.lightEmit` + emissive >= 0.8) so night scenes are readable and atmospheric.
   - Upgrade all hero landmarks (`c5_2` Trailhead Hanuman Shrine, `c5_4` Beed Papad West Forest Chowki, `c6_3` Hathni Kund Valley Ashram & Mahadev Temple, `c7_0` North Ridge Chowki, `c7_4` Sadhu Shrine Clearing, `c8_3` Sikaar Oudi Hunting Pavilion, `c8_5` Nahargarh West Ridge Watchtower, `c9_2` Kacchawa Shikargah Royal Hunting Pavilion, `c9_5` Charan-Approach Forest Rest Hut & Trail-Fork Shrine Plaza) with continuous compound walls, grounded plinths, night light pools, and in-situ Part-4 debt props (`kitchen_bath`, `micro_details`, `market`).
   - Curate `z_vibes` inside our 30-chunk rect and verify canopy LOD2 reads as forest at 800 m.
4. **Front C — Vision Gate (>= 150 Distinct PASS, >= 300 Total Inspected)**
   - Capture full AFTER grid across Day (`t=10`), Golden (`t=17.5`), and Night (`t=21.5`) — >= 40 night, >= 40 golden, >= 10 ground/wall closeups, >= 10 `kitchen_bath`/`micro_details`/`market` closeups, >= 3 skyline views.
   - Inspect every frame with native vision, record 1-to-1 entries in `fleet/part5/w2/vision-ledger.jsonl`, fix all FAILs, re-capture and re-verify until >= 150 distinct PASS frames (>= 90% final pass rate, 100% on hard rubric items 3, 4, 5, 12).
   - Commit 10 best BEFORE/AFTER pairs in `research/qa/part5-w2/before_after/`.
5. **Final QA Gates, Dossiers & PR**
   - Pass all §8 gates (`qa_zones.py`, `objects:index`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `npm run build`, `grade_w2.py`, `capture_w2.mjs`).
   - Update `z02/dossier.md`, `z06/dossier.md`, and this report, push `part5/w2`, and open ONE PR.

---

## 2. Baseline Audit (BEFORE — V0.21.0 Commit `31adafc`)

### QA Baseline
| Check | `z02` | `z06` | Notes |
| --- | --- | --- | --- |
| Placements | 7,895 | 5,776 | 13,671 total across 30 chunks |
| `qa_zones.py` Errors | 6,678 | 573 | 7,249 G1 broken Part-4 vegetation variants + 2 G3a road-tree overlaps (`c5_4`, `c6_4`) |
| `qa_zones.py` Warnings | 0 | 0 | |
| `npx tsc --noEmit` | PASS (0) | PASS (0) | Verified with Node 22.14.0 |

### Ground Grade Baseline (BEFORE — `grade_w2.py`, 1:1 mirror of `jw-bake --grade`)
| Zone | Road Slabs | Center Buried | Any Buried | All Buried | Center Float | Any Float | Pivot >10cm | Roots Checked | Root Buried | Root Float |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `z02` | 23 | 2 (8.7%) | 22 (95.7%) | 0 (0.0%) | 0 (0.0%) | 22 (95.7%) | 0 | 7,779 | 560 (7.20%) | 161 (2.07%) |
| `z06` | 58 | 5 (8.6%) | 55 (94.8%) | 0 (0.0%) | 1 (1.7%) | 53 (91.4%) | 0 | 5,346 | 304 (5.69%) | 88 (1.65%) |
| **Total** | **81** | **7 (8.6%)** | **77 (95.1%)** | **0** | **1 (1.2%)** | **75 (92.6%)** | **0** | **13,125** | **864 (6.58%)** | **249 (1.90%)** |

*Root cause:* Part 2 placed `y` from the bilinear DEM `sample(x, z)` rather than the rendered 51x51 per-chunk piecewise-linear terrain mesh `ground(x, z)` (+0.02 m lift), causing up to ±1.2 m divergence on steep Aravalli slopes. In addition, 10 m flat `roads.seg.*` slabs on 15–30% mountain grades inevitably bury one end and float the other.

---

## 3. Rebuild Log & Final Results
*(Populated as Fronts A, B, and C complete.)*
