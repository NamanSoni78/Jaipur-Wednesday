# Neon 10 (`n10-light`) Progress Log

**Pin**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`, parent PR #132)
**Branch**: `neon/n10-light`
**Exclusive scope**: `src/engine/sky.ts`, `src/engine/contact.ts`, `src/engine/nightLights.ts`, `src/engine/nightField.ts`, `tools/qa/v023/n10-light/`, `research/qa/part6-w7/n10-light/`

---

## Cycle 0 · Baseline Reproduction & Pass Profiling (`522b7284`)
- **Build & Gates**: `npx tsc --noEmit` PASS, `npm run build` PASS (14s), `v021` 15/15 PASS, `v023` 49/49 PASS.
- **Asset path**: `/jw/manifest` returns `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` (JSON delivery, `js-png` visibility backend).
- **Captures**: 83/83 baseline PNGs+JSONs under `/tmp/n10-cap/base_n10-light/` (`high` 21, `potato` 21, `canonical` 41), 0 errors.
- **Vision Proof**: Inspected 13 baseline 1280×800 PNGs via multimodal viewer (`north_lots__ridge`, `hillside__saddle`, `hillside__alley`, `tonk_road__pier`, `ramganj__corner`, `hawa_mahal__establishing`, `jal_mahal__establishing`, `ramganj__shop_ne`, `tonk_road__contact_pier`).
- **Measured Pass Profile (`/tmp/n10-cap/profile-base.json`)**:
  - `hillside_alley` (high, `planar=0`): steady `30 draws / 50,034 tris` → moving shadow refresh `45 draws / 233,920 tris` (+15 draws, +183,886 tris from dual-cascade `sun` + `sunNear`). `potato` stayed flat at `10 draws / 46,264 tris`.
  - `tonk_road_pier` (high, `planar=0`): steady `52 draws / 259,908 tris` → moving shadow refresh `62 draws / 383,012 tris` (+10 draws, +123,104 tris).
  - `north_lots_ridge` (high): steady `82 draws / 898,328 tris` → planar water `+58 draws / +789k tris` → planar + dual-cascade shadow refresh `172 draws / 2,996,908 tris`.
- **Root Defects Identified**:
  1. `sky.ts`: `setKeyRadiance` splits `0.78` far (`sun`, 1536²) + `0.22` near (`sunNear`, 768², `nearBoxHalfM=18 m`), leaking 22% unshadowed direct sun into all 40–100 m shadows while doubling shadow-pass geometry cost.
  2. `sky.ts`: Shadow depth frustum spans `1141.55 m` at golden hour (`near=30`, `far=1171.55`) with unquantized light-space `rz`, causing depth precision loss and sub-texel crawl.
  3. `contact.ts`: `Contact.district` stamps symmetric `blur=1.18 m` with no sun-direction awareness; 40–100 m `potato` buildings float without directional grounding.
  4. `nightField.ts`: `poolAt()` lacks a lower vertical cutoff (`dy < 0`) and has a wide `+3.5 m` upper ramp; `stamp()` uses `height > data[i+3]` allowing weak distant elevated lamps to overwrite close dominant lamps; dense Ramganj plaza clusters clip to flat yellow.
  5. `nightLights.ts`: `choose()` scores purely by `d2 * hysteresis`, spending tight tier slots (`[1,1,0,0]` / `[2,1,1,0]`) on behind-camera lamps.
- **Failing Regression Tests**: Created `tools/qa/v023/n10-light/n10.test.mjs` (4 new regression tests failed on baseline, 1 negative control passed).

---

## Cycle 1 · Experiment A — Stabilized Dual-Cascade (REJECTED)
- **Hypothesis**: Tighten `sun` depth frustum (`near=60`, `far=640+lowSunStretch*200`), quantize `rz`/`nrz`, rebalance `setKeyRadiance` to `0.90/0.10`, add directional `Contact.district` skirt (2 steps, max 3.5 m), add dominant-energy height tracking + vertical bounds + soft knee in `NightField`, and add camera-forward weighting in `NightLights`.
- **Command**: `npm run build`, captured 72 corridor shots into `/tmp/n10-cap/expA_n10-light/` (0 errors).
- **Visual Inspection Result**:
  - `ramganj__corner__high__night`: Major win — plaza blowout resolved into distinct warm pools.
  - `hillside__saddle__potato__golden`: Directional skirt grounded buildings cleanly without sun-side dark rings, but reach (3.5 m) was still subtle at golden hour.
  - **Reasons for Rejection** (archived in `frames/expA_rejected/`):
    1. `tonk_road__pier__high__golden`: Dual-cascade still leaked 10% unshadowed `sunNear` light past 22 m, kept `sun` capped at `1536×1536`, and still paid for two shadow geometry passes on refresh.
    2. `tonk_road__pier__high__night`: Single isolated streetlamp pool on sidewalk was slightly over-attenuated (`scale=0.78`, `invH2=8.4`).

---

## Cycle 2 · Experiment B — Unified Single High-Precision Cascade + Tuned Directional Contact & Balanced Night Knee (SELECTED)
- **Hypothesis**: On `low`/`high` (`size <= 2048`), unify directional shadows into a single full-budget `sun` cascade (`2048×2048` on `high`, `boxHalfM=118 m` → `11.5 cm/texel`, `near=60`, `far=610+lowSunStretch*190`, `bias=-0.00014`, `normalBias=0.020`, `radius=1.15`), setting `sunNear.castShadow=false` (`sunNear.intensity=0`). Extend `Contact.district` golden-hour directional skirt (3 steps up to 5.2 m, tighter `0.62 m` sun-facing seam). Restore isolated streetlamp warmth (`scale=0.86`, `invH2=7.6`) while keeping the `>135/255` dense-plaza shoulder (`0.58`) and tighter `roofDamp` (`0.26`).
- **Measured Pass Profile (`/tmp/n10-cap/profile-expB-part1.json`)**:
  - `hillside_alley` (high, moving refresh): `45 draws / 233,920 tris` → **`38 draws / 193,320 tris` (-7 draws / -40,600 tris / -17.4%)**.
  - `tonk_road_pier` (high, moving refresh): `62 draws / 383,012 tris` → **`58 draws / 360,350 tris` (-4 draws / -22,662 tris / -5.9%)**.
  - `hillside_alley_potato`: `10 draws / 46,264 tris` → **`10 draws / 46,264 tris` (+0.0%)**.
- **Visual Inspection Result**:
  - `hawa_mahal__establishing__high__golden` & `hillside__saddle__high__golden` & `tonk_road__pier__high__golden`: 0% far-range light leak, crisp cool-blue shadows, zero acne, zero detached bases.
  - `hillside__saddle__potato__golden` & `tonk_road__pier__potato__golden`: Clear directional shadow skirts away from sun, clean sun-facing edges.
  - `ramganj__corner__high__night` & `tonk_road__pier__high__night`: Distinct warm plaza pools AND bright isolated streetlamp pools, zero vertical bleed across decks/walls.

---

## Cycle 3 · Near-Contact Controls, Landmarks, Holdouts, Orbit, Traverse & 5× Perf
- **Near-Contact Controls (2–5 m)**: Visually verified `tonk_road__contact_pier__high__golden`, `jal_mahal__contact_wall__high__golden`, `statue_circle__contact_plinth__high__golden`, `ramganj__shop_ne__high__night` — all preserved with zero acne or detachment; `ramganj__shop_ne__high__night` local contrast improved `+0.108`.
- **Holdout Sites (unoptimized chunks)**: Visually verified `nahargarh__establishing__high__golden` and `statue_circle__establishing__high__golden` + full page reload on `statue_circle` (`35 draws / 77,060 tris` before & after reload, 0 errors).
- **Orbit & Traverse (`tools/qa/v023/n10-light/verify_orbit_traverse_perf.mjs`)**:
  - 5-angle Tonk Road pier orbit (`front`, `oblique_left`, `oblique_right`, `rear`, `overhead`): clean continuous shadows from every angle, 0 errors.
  - Forward & reverse traverse across ridge chunk boundary (`x=376..416`, 5 ordered frames/direction): smooth shadows, zero popping or shimmer, 0 errors.
- **5× Repeated Perf**:
  - `hillside_alley_high`: median `939 ms` [30–1196], `30 draws / 50,034 tris`.
  - `tonk_road_pier_high`: median `3957 ms` [3555–4567], `52 draws / 260,420 tris`.
  - `hillside_alley_potato`: median `405 ms` [391–455], `10 draws / 46,264 tris`.
- **Quantitative Ledger**: `tools/qa/v023/n10-light/analyze_pairs.py` verified all 26 matched pairs (12 day/golden + 6 night + 4 near-contact + 2 landmark + 2 holdout) into `ledger.jsonl`.
