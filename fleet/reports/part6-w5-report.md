# Part 6 Work Order 5 (`plan6/w5`) — South & East Ring Phase-0 Report

> **STATUS: `AWAITING v0.23`**
>
> Checked engine gate on `origin`: tag `v0.23` is **ABSENT** (`git rev-parse -q --verify v0.23^{commit}` returned empty).
> Per Part-6 order rules, **Phase 0 (full-resolution 1280×800 content pass on V0.22)** is 100% complete and verified. **Phase 1 (`>= 60` approved frames/territory through the new `plan6/w1` engine on branch `plan6/w5-p1`) is HARD-GATED on tag `v0.23` and has NOT been started on V0.22.**

---

## 1. Territory Scope & Ownership

Exclusive slice: **6 Part-5 territories, 6 zones, 85 chunks** (zero files touched outside owned territory paths and `npm run objects:index`).

| Territory | Zone | Chunks | Role | Waypoints Committed | Baseline Frames (1280×800) | Post-Fix Proof Frames (1280×800) |
| --- | --- | --- | --- | --- | --- | --- |
| `p5w19` | `z24` | 12 (`c14_15..c16_18`) | Malviya Nagar North & Gopalpura (HEAVY) | 71 | 6 | 2 |
| `p5w20` | `z25` | 21 (`c17_13..c19_19`) | Southeast Core, Galtaji & Bapu Nagar (HEAVIEST) | 60 | 6 | 2 |
| `p5w21` | `z26` | 15 (`c0_14..c4_16`) | Ajmer Road & Science Park West (vehicles bonus) | 68 | 6 | 2 |
| `p5w23` | `z28` | 15 (`c0_17..c4_19`) | Jaipur Junction South & Bhankrota (`z28` hotfix verify) | 61 | 9 | 2 |
| `p5w24` | `z29` | 15 (`c5_17..c9_19`) | Sanganer & Airport South | 62 | 6 | 2 |
| `p5w25` | `z30` | 7 (`c10_19..c16_19`) | Statue Circle, Central Park & Tonk Road South (SHOWCASE) | 56 | 6 | 2 |
| **Total** | **6 zones** | **85 chunks** | **South & East Ring** | **378** | **39** | **12** |

---

## 2. Phase-0 Deliverables & Artifacts

- **Capture Harness:** `research/qa/part6-w5/capture_w5.mjs` — hard-enforced **exact `1280×800`** PNG capture via WebGL `preserveDrawingBuffer` + direct canvas readback + PNG IHDR dimension assertion, fresh Chromium per scene, `rd <= 500`, `pr = 1`, `tier = low`, per-zone execution.
- **Waypoint Grids:** `research/qa/part6-w5/waypoints-p5w{19,20,21,23,24,25}.json` — **378 verified cameras** (`56–71` per territory, well above the `>= 25` floor) ready for exact 1-to-1 re-shoot in Phase 1 on `v0.23`.
- **Vision Ledger:** `fleet/part6/w5/vision-ledger.jsonl` — **51 verified entries** (39 baseline + 12 post-fix), 100% exact `1280×800`, 1-to-1 `sha256` match with `research/qa/part6-w5/frames/*.png`. Honest scores against the GTA-6 bar on flat V0.22 engine: **2.0–3.3/10** baseline → **2.8–3.8/10** post-fix (content defects killed; engine lighting/shadows/materials remain `plan6/w1` debt).
- **Rig Stress Report:** `research/qa/part6-w5/rig-stress.md` + `research/qa/part6-w5/rig-metrics.jsonl`.
- **Defect Register:** `research/qa/part6-w5/defects.md` — 18 `CONTENT` defects (`P6W5-C01..C18`, 17 **FIXED**, 1 **PARTIAL** with residual hotfix stub documented) + 3 `ENGINE` defects (`P6W5-E01..E03` logged for `plan6/w1`, untouched).
- **Before/After Proof Pairs:** 12 labeled side-by-side `2560×848` PNGs (`1280×800` BEFORE left + `1280×800` AFTER right) in `research/qa/part6-w5/pairs/`.
- **Terrain Grade Auditor:** `research/qa/part6-w5/grade_w5.py`.

---

## 3. Special Duty: `z28` (`p5w23`) V0.22 Road-Policy Hotfix Verification

Audited both statically (270 `src="new"` `roads.seg.*` gap-fill tiles across `z28`; densest chunks `c2_18` 40, `c1_17` 33, `c4_18` 27, `c2_17` 23, `c4_17` 22) and visually at exact `1280×800` (`hf01_c2_18`, `hf02_c1_17`, `hf03_c4_18`, `street_01`, `hero_02`):

- **PASS (Hotfix wins):** 0 lapping/z-fighting road tiles visible; 0 buildings, carts, or streetlights clipped into the carriageway; `qa_zones.py --zone z28` passes with 0 errors.
- **REGRESSIONS FOUND (`CONTENT` + `hotfix-regression`):**
  1. Deleting 897 overlapping Part-5 road segments without bridging left **6 m–15 m bare paver gaps** between isolated stepping-stone road slabs in `c2_18` (`hf01`) and `c1_17` (`hf02`).
  2. In `c4_18` (`hf03`), two raised-kerb 2-lane segments meet at ~35° beside a detached dark `flush_2l_5m` slab, and hotfixed blocks lacked verge walls, trees, and lamps.
  3. In `c4_17` (`street_01`), two orphaned 2×2 m raised Kota slabs sat mid-street.
- **Phase-0 Fixes & Residual Transparency:** Deleted both orphaned mid-street Kota slabs in `c4_17` (`pair12_p5w23_street01_day.png`), removed the overlapping left hotfix fragment in `c4_18`, and dressed the barren verge with compound walls, neem tree, and streetlights (`pair11_p5w23_z28_hotfix_c4_18_day.png`). A secondary 35°-angled `road_2lane` hotfix stub in `c4_18` center-midground and the wider `c2_18`/`c1_17` spacing remain transparently flagged as residual `hotfix-regression` items for centerline road-policy smoothing.

---

## 4. Phase-0 Content Fixes & 12 Before/After Proof Pairs

**5 Owned Recipe Upgrades** (`npm run objects:index` regenerated; 0 errors, 0 warnings in `qa_objects.py`):
1. `public/assets/objects/handmade_p5w19/handmade_p5w19.landmark.wtp_twin_wing.a.json` — night emissive cyan curtainwall + glowing gold entrance marquee in `lod1`.
2. `public/assets/objects/handmade_p5w19/handmade_p5w19.veg.ashoka_column.a.json` — layered tapered evergreen cones (radius `1.12`) replacing 5-sphere snowman silhouette.
3. `public/assets/objects/handmade_p5w20/handmade_p5w20.heritage.surajpol_torana_arch.a.json` — sandstone chhatri cupolas + lanterns in `lod1` replacing white cube.
4. `public/assets/objects/handmade_p5w21/handmade_p5w21.light.plaza_totem_sign.a.json` — balanced warm-gold night glow (`emissiveIntensity: 1.5`, `#9c7238`) eliminating neon blowout.
5. `public/assets/objects/handmade_z26/handmade_z26.civic.science_park_pavilion.a.json` — subtle night glow (`#3c7ab8`, `0.55`) on upper glass ribbons.

**Zone Placement Sweeps across all 6 Zones:** `removed: 39`, `moved: 1`, `swapped: 4`, `added: 17`, `snapped: 7`, **`declumped_lights (<6m): 294 → 0` across all 6 zones**.

| # | Territory | Proof Pair (`research/qa/part6-w5/pairs/`) | Defects Addressed | Score (Before → After) |
| --- | --- | --- | --- | --- |
| 01 | `p5w25` (`z30`) | `pair01_p5w25_statue_circle_day.png` | `P6W5-C01`, `C02`, `C03` | `2.6 → 3.5` |
| 02 | `p5w25` (`z30`) | `pair02_p5w25_central_park_day.png` | `P6W5-C04`, `C05` | `2.1 → 3.4` |
| 03 | `p5w24` (`z29`) | `pair03_p5w24_amrapali_front_day.png` | `P6W5-C17` | `2.2 → 3.4` |
| 04 | `p5w24` (`z29`) | `pair04_p5w24_airport_gate_day.png` | `P6W5-C18` | `2.3 → 3.2` |
| 05 | `p5w19` (`z24`) | `pair05_p5w19_wtp_night.png` | `P6W5-C09`, `C10` | `2.4 → 3.8` |
| 06 | `p5w19` (`z24`) | `pair06_p5w19_mall_corridor_day.png` | `P6W5-C10`, `C11` | `2.7 → 3.5` |
| 07 | `p5w20` (`z25`) | `pair07_p5w20_surajpol_bazaar_day.png` | `P6W5-C15` | `2.0 → 3.3` |
| 08 | `p5w20` (`z25`) | `pair08_p5w20_surya_mandir_day.png` | `P6W5-C16` | `2.4 → 3.4` |
| 09 | `p5w21` (`z26`) | `pair09_p5w21_ajmer_4l_day.png` | `P6W5-C12`, `C13` | `2.0 → 3.3` |
| 10 | `p5w21` (`z26`) | `pair10_p5w21_science_park_night.png` | `P6W5-C14` | `2.5 → 3.7` |
| 11 | `p5w23` (`z28`) | `pair11_p5w23_z28_hotfix_c4_18_day.png` | `P6W5-C06` (partial), `C08` | `2.2 → 2.8` |
| 12 | `p5w23` (`z28`) | `pair12_p5w23_street01_day.png` | `P6W5-C07` | `2.3 → 3.2` |

---

## 5. Rig Stress Telemetry (1280×800 on SwiftShader — feeds `plan6/w1`)

Full breakdown in `research/qa/part6-w5/rig-stress.md` and `rig-metrics.jsonl`. Across all **51** 1280×800 captures (`tier=low`, `pr=1`, `rd<=500`, fresh Chromium launch/close per scene):
- **Baseline (`n=39`)**: Total `57.0–175.2 s`/frame (median `99.1 s`, mean `103.1 s`); streaming settle `11.1–56.5 s`; WebGL canvas readback `41.3–139.1 s`; peak JS heap `59.5–123.1 MB`; triangles `51,445–314,905`; draw calls `26–48`; **0/39 errors or OOMs**.
- **Post-fix (`n=12`)**: Total `60.8–163.5 s`/frame; peak JS heap `55.9–110.7 MB`; **0/12 errors or OOMs**, **12/12 exact `1280×800`**.

---

## 6. Section-7 QA Gates (Verbatim Post-Fix Outputs)

All gates executed post-fix on commit `31fad5b2` (0 errors across every owned zone, recipe namespace, typecheck, and production build):

```text
python3 tools/qa/qa_zones.py --zone z24 -> 22336 placements — PASS (0 errors), 475 warning(s)
python3 tools/qa/qa_zones.py --zone z25 -> 78278 placements — PASS (0 errors), 167 warning(s)
python3 tools/qa/qa_zones.py --zone z26 -> 16831 placements — PASS (0 errors), 0 warning(s)
python3 tools/qa/qa_zones.py --zone z28 -> 10201 placements — PASS (0 errors), 175 warning(s)
python3 tools/qa/qa_zones.py --zone z29 -> 28525 placements — PASS (0 errors), 150 warning(s)
python3 tools/qa/qa_zones.py --zone z30 -> 9652 placements — PASS (0 errors), 25 warning(s)

python3 tools/qa/qa_objects.py --category handmade_p5w19 -> 53 recipes — PASS (0 errors), 0 warning(s)
python3 tools/qa/qa_objects.py --category handmade_p5w20 -> 12 recipes — PASS (0 errors), 0 warning(s)
python3 tools/qa/qa_objects.py --category handmade_p5w21 -> 70 recipes — PASS (0 errors), 0 warning(s)
python3 tools/qa/qa_objects.py --category handmade_z26   -> 19 recipes — PASS (0 errors), 0 warning(s)

npm run objects:index -> PASS (regenerated public/assets/objects/index.json)
python3 tools/qa/qa_textures.py -> Summary: 1320 file(s), 68 error(s), 474 warning(s) (baseline repo textures; 0 textures modified by W5)
python3 research/qa/part6-w5/grade_w5.py -> Ground roads 0.00–0.43% bad (<= 1% PASS across all 6 zones); clumped streetlights (<6m) = 0 across all 6 zones
npx tsc --noEmit -> PASS (0 errors)
npm run build -> PASS (Next.js 16.5.1 production build clean)
```

---

## 7. Next Action (Gated on `v0.23`)

1. Wait for `plan6/w1` engine merge and tag `v0.23` on `origin/main`.
2. Branch `plan6/w5-p1` from `v0.23`, re-shoot our 378 committed waypoints at exact `1280×800`, and deliver `>= 60` approved frames per territory (`>= 360` total) with a 1-to-1 sha256 Phase-1 verdict ledger.
