# PART 2 — WORK ORDER 32: GTA-6 THEME & GLOBAL COLOR GRADE

**Branch:** `part2/w32`  
**Base Commit:** `e6392957` (`origin/main`, V0.19.0 — 30/30 zones merged, 870,379 placements, 6,039 catalog recipes)  
**Theme Bible Reference:** `fleet/reports/part1-w22-THEME.md`  
**Build & Runtime Verification:** `npm run build` PASS (Next.js 16.5.1, TypeScript clean); `/` and `/objectlab` 0 console/page errors; `qa_zones.py` PASS (0 errors) on all 5 edited zones.

---

## Executive Summary

Work Order 32 applies the locked Jaipur Theme Bible (`part1-w22-THEME.md`) across the entire 30-zone city so street-level views, landmarks, Man Sagar lake, and the 8 km Aravalli ridge ring read with cohesive GTA-6 cinematic warmth and material realism rather than flat, oversaturated "old GTA San Andreas" rendering.

Five coordinated changes were implemented and verified with 29 paired `before` / `after` headless WebGL captures (9 Day / Golden / Night hero shots + 20 random street-level chunks spanning all 5 Theme Bible districts):

1. **Global Filmic Color Grade (`src/engine/postfx.ts`, `src/engine/engine.ts`):** Upgraded `ColorGradeShader` into a 3-way split-tone filmic LUT pass with multiplicative shadow detail recovery, soft highlight shoulder rolloff above 0.80, selective Pink/Red Guard (preventing bubblegum neon pinks while preserving terracotta richness), and an Aravalli Botanical Green Harmonizer (pulling synthetic neon greens toward Neem olive `#4b6339`). Distinct calibrated LUT anchors cover **Day (`t=12.0`)**, **Golden Hour (`t=17.4`)**, and **Night (`t=0.0`)**.
2. **Per-District Palette Enforcement (`tools/part2/audit_district_palette.py`, 5 zones):** Audited all 30 merged zones against the 5 Theme Bible district palettes. Remapped **3,040** off-bible primary wall variants across **5 off-bible zones** (`z05`, `z09`, `z10`, `z12`, `z26`) to verified in-recipe district-canonical variants without deleting a single placement.
3. **8 km Aravalli Fog & Atmosphere (`src/engine/sky.ts`, `src/engine/engine.ts`):** Extended `camera.far` from `5200 m` to `9500 m` and tuned `FogExp2` with elevation-scaled density (`0.68x` midday → `1.05x` golden → `0.86x` night) so street-level air stays crystal clear (`<0.2%` fog at 250 m) while distant Aravalli ridges fade into authentic azure-ochre / rose-apricot aerial perspective at 4–8 km.
4. **Anti-"San Andreas" Material, AO & Water Sweep (`src/game/objects/interpreter.ts`, `src/engine/water.ts`, `src/engine/materials.ts`):**
   - Added a zero-extra-draw-call `onBeforeCompile` Jaipur surface shader (`applyJaipurSurfaceShader`) on opaque matte materials (`236,468` previously untextured placements — 27.2% of the city) providing world-space mineral micro-grain, per-instance tonal jitter, Bible §4.1 ground-contact AO (`0–0.42 m`), plinth Aravalli dust (`0–1.35 m`, `#cbb596`), horizontal-ledge dust, and a sun-worn asphalt black-floor guard.
   - Replaced corrugated single-direction water ripples in `src/engine/water.ts` with world-space UV + 3 rotated non-collinear wave octaves (`0°`, `37°`, `73°`), capillary micro-ripples, organic Man Sagar turbidity mottling (`#5e7562` → `#1e2e28`), and Schlick Fresnel dual-lobe sun glitter.
   - Updated `treeCanopy` in `src/engine/materials.ts` to Bible c35 Neem Canopy Olive (`#4b6339`) and `roads` roughness to `0.89`.

---

## 1. Global Color Grade (Day / Golden / Night LUT Profiles)

### Shader Architecture (`src/engine/postfx.ts`)
`ColorGradeShader` now runs a calibrated filmic pipeline after ACES Filmic tone mapping and bloom:
- **Multiplicative Shadow Detail Recovery (`uShadowRecover`):** Lifts deep shadow detail (`0.06–0.09`) multiplicatively so dark alleys and sandstone recesses stay legible without turning night skies milky.
- **Filmic S-Curve Contrast (`uContrast`):** Midtone punch (`1.12–1.15`) around the 0.45 pivot.
- **Soft Highlight Shoulder (`uShoulder`):** Smooth knee rolloff above `0.80` luminance preventing clipped white roofs and sun glare (`clipped_white_pct = 0.0%` across all 29 captures).
- **3-Way Split-Toning (`uLift`, `uMidTint`, `uGain`):** Cool-indigo shadow depth, mineral midtone balance, and golden-amber sunlit highlights.
- **Selective Jaipur Pink/Red Guard (`uPinkGuard`):** Tames excessive chroma in high-saturation red/pink hues while preserving warm terracotta sandstone depth.
- **Aravalli Botanical Green Harmonizer (`uGreenTame`):** Pulls oversaturated lime/emerald foliage toward dusty Rajasthani olive-neem.

### Calibrated LUT Anchor Comparison (`src/engine/engine.ts`)

| Parameter | Day LUT (`t=12.0`) | Golden Hour LUT (`t=17.4`) | Night LUT (`t=0.0`) |
|---|---|---|---|
| Exposure | `0.64` | `0.74` | `1.48` |
| Contrast / Saturation | `1.12` / `1.08` | `1.15` / `1.14` | `1.12` / `1.12` |
| Lift (R, G, B) | `-0.006, -0.003, +0.004` | `-0.002, -0.005, +0.006` | `-0.004, 0.000, +0.012` |
| MidTint (R, G, B) | `1.00, 1.00, 1.00` | `1.04, 1.00, 0.95` | `0.96, 0.99, 1.04` |
| Gain (R, G, B) | `1.03, 1.00, 0.97` | `1.10, 1.01, 0.87` | `1.08, 1.01, 0.93` |
| Shadow Recover / Shoulder | `0.06` / `0.12` | `0.09` / `0.15` | `0.06` / `0.10` |
| Pink Guard / Green Tame | `0.22` / `0.26` | `0.25` / `0.26` | `0.14` / `0.18` |
| Warmth / Vignette | `+0.01` / `0.10` | `+0.08` / `0.16` | `-0.02` / `0.20` |

### Hero Captures: Before vs After (All `page_errors = 0`, `clipped_white = 0.0%`)

| Hero Shot | Before Luma | After Luma | Before Sat | After Sat | Before Crush | After Crush | Visual Check |
|---|---|---|---|---|---|---|---|
| `01_hawa_day` | `0.453` | `0.558` | `0.404` | `0.277` | `0.3%` | `0.0%` | Crisp azure sky, mineral terracotta pinks |
| `02_hawa_golden` | `0.496` | `0.609` | `0.489` | `0.345` | `0.3%` | `0.0%` | Warm golden key, velvety shadow detail |
| `03_hawa_night` | `0.048` | `0.159` | `0.386` | `0.081` | `29.2%` | `0.0%` | Deep indigo night sky, zero crushed black |
| `04_lake_day` | `0.455` | `0.553` | `0.422` | `0.263` | `0.3%` | `0.0%` | Organic olive-jade Man Sagar, clear hills |
| `05_lake_golden` | `0.561` | `0.646` | `0.417` | `0.310` | `0.1%` | `0.0%` | Non-corrugated Fresnel ripples + amber haze |
| `06_lake_night` | `0.134` | `0.190` | `0.380` | `0.149` | `0.3%` | `0.0%` | Warm sodium horizon glow over dark water |
| `07_johari_golden` | `0.328` | `0.477` | `0.606` | `0.383` | `0.1%` | `0.0%` | Rich bazaar pink without neon saturation |
| `08_civil_golden`* | `0.478` | `0.480` | `0.338` | `0.363` | `0.0%` | `0.0%` | Civic neutral walls + olive neem canopy |
| `09_ind_z09_golden`* | `0.335` | `0.471` | `0.604` | `0.404` | `0.0%` | `0.0%` | Enforced District 4 neutral industrial stock |

*\*Note: Baseline `08_civil_golden` and `09_ind_z09_golden` cameras were adjusted to `ground_y + 5.5 m` in the AFTER pass so street-level facades are framed above terrain.*

**Key Hero Captures (Before → After):**
- Hawa Mahal Day: [before](../../research/qa/part2-w32/before/01_hawa_day.png) → [after](../../research/qa/part2-w32/after/01_hawa_day.png)
- Man Sagar Golden Hour: [before](../../research/qa/part2-w32/before/05_lake_golden.png) → [after](../../research/qa/part2-w32/after/05_lake_golden.png)
- Man Sagar Night: [before](../../research/qa/part2-w32/before/06_lake_night.png) → [after](../../research/qa/part2-w32/after/06_lake_night.png)
- Johari Bazaar Golden Hour: [before](../../research/qa/part2-w32/before/07_johari_golden.png) → [after](../../research/qa/part2-w32/after/07_johari_golden.png)

---

## 2. Per-District Palette Enforcement

Using `tools/part2/audit_district_palette.py` (full audit output in `research/qa/part2-w32/district-palette-audit.json`), all 30 merged zones were checked against the Theme Bible's 5 district palette families:
1. **District 1:** Walled-City Pink Core
2. **District 2:** Heritage Stone / Amber & Forts
3. **District 3:** Bazaar Accents & Inner Ring
4. **District 4:** Civic & Industrial Neutrals
5. **District 5:** Aravalli Dust & Foothills

Five zones exceeded the off-bible primary wall threshold (`>9.5%` off-district wall variants) and were fixed by remapping their placements' `variant` field to verified in-recipe district-canonical variants. **Zero placements were deleted** and all 64 modified chunk files preserve `indent=2` formatting.

| Zone | Bible District | Total Walls | Off-Bible Before | Off-Bible After | Variants Remapped | `qa_zones.py` Result |
|---|---|---|---|---|---|---|
| `z05` | District 5 — Aravalli Hills/Wilds | `1,878` | `188` (`10.01%`) | `0` (`0.00%`) | `188` | PASS (`4,956` placements, `0` errors, `1` warning) |
| `z09` | District 4 — Sikar Road Industrial West | `1,315` | `222` (`16.88%`) | `0` (`0.00%`) | `222` | PASS (`8,925` placements, `0` errors, `2` warnings) |
| `z10` | District 4 — Jhotwara West & Village Fringe | `3,542` | `751` (`21.20%`) | `0` (`0.00%`) | `751` | PASS (`22,807` placements, `0` errors, `3` warnings) |
| `z12` | District 3 — Man Sagar South & Shastri Nagar | `17,231` | `1,698` (`9.85%`) | `0` (`0.00%`) | `1,698` | PASS (`31,400` placements, `0` errors, `10` warnings) |
| `z26` | District 4 — Ajmer Road & Science Park | `1,885` | `181` (`9.60%`) | `0` (`0.00%`) | `181` | PASS (`8,005` placements, `0` errors, `1` warning) |
| **Total** | **5 Enforced Zones** | **`25,851`** | **`3,040`** | **`0`** | **`3,040`** | **5/5 PASS (0 errors)** |

**PR Coordination Note for Zone Agents:** Only the `variant` string on existing wall/building placements in `public/world/part2/{z05,z09,z10,z12,z26}/chunks/*.json` was updated; no positions, rotations, scales, IDs, or counts were altered.

---

## 3. 8 km Aravalli Fog & Atmosphere Model

- **Far Plane:** Extended `camera.far` from `5200 m` → `9500 m` (`src/engine/engine.ts`) so the full Aravalli hill amphitheater remains visible across the 8 km Jaipur basin without clip-plane cutoffs.
- **Elevation-Scaled `FogExp2` Density (`src/engine/sky.ts`):** Base density `0.000175` scaled by `fogDensityMultiplier(elevationDeg)` while preserving the user fog slider ratio (`userFogBase * currentFogScale`) and syncing `water.setFog`.

| Time of Day | Sun Elevation | Density Scale | Effective `FogExp2` Density | Fog @ 250 m (Street) | Fog @ 1.5 km | Fog @ 4.0 km | Fog @ 8.0 km (Aravalli) | Horizon / Fog Character |
|---|---|---|---|---|---|---|---|---|
| Midday (`t=12.0`) | `~55°` | `0.68x` | `0.000119` | `0.09%` | `3.1%` | `20.3%` | `59.6%` | Crisp azure-ochre aerial depth (`#aec4d8`) |
| Golden Hour (`t=17.4`) | `~8°` | `1.05x` | `0.000184` | `0.21%` | `7.3%` | `41.8%` | `88.5%` | Warm rose-apricot dust haze (`#e2ad86`) |
| Deep Night (`t=0.0`) | `-50°` | `0.86x` | `0.000151` | `0.14%` | `5.0%` | `30.5%` | `76.6%` | Lifted indigo (`#0f162c`) + warm sodium horizon (`#7c502b`) |

Street-level visibility stays razor sharp (`<=0.21%` haze at 250 m) with zero foreground murk, while 4–8 km ridges separate into layered aerial silhouettes.

---

## 4. Anti-"San Andreas" 20-Chunk Street-Level Sweep

### Root Causes Identified Across 870,379 Placements & Fixed via Shaders/Materials
1. **Flat-color untextured walls (`236,468` placements / `27.2%` of city; `870 / 6,039` recipes):** Solved globally in `src/game/objects/interpreter.ts` (`applyJaipurSurfaceShader`) via world-space multi-octave mineral micro-grain (`±7.5%` untextured, `±2.8%` textured) and per-instance tonal jitter — zero extra draw calls.
2. **Missing street-level AO & floating-base feel:** Solved in `applyJaipurSurfaceShader` via Bible §4.1 ground-contact darkening (`0–0.42 m`), warm Aravalli plinth dust (`0–1.35 m`, `#cbb596`), and upward-facing horizontal ledge dust.
3. **Pitch-black asphalt & crushed street shadows:** Solved via sun-worn dusty charcoal floor guard (`luma < 0.032`) + `roads` roughness `0.89` + multiplicative shadow recovery.
4. **Oversaturated neon greens (`6,325` placed foliage/prop instances):** Solved via `treeCanopy` `#4b6339` (Bible c35) + `uGreenTame` in `ColorGradeShader`.
5. **Plastic corrugated water (`src/engine/water.ts`):** Solved via world-space UV + 3 rotated non-collinear wave octaves (`0°`, `37°`, `73°`) + capillary micro-ripples + organic Man Sagar turbidity mottling.

### 20-Chunk Random Street-Level Sweep (`seed=32`, Golden Hour `t=16.8`, `page_errors = 0`, `clip = 0.0%`)

| # | Zone & Chunk | Before Luma | After Luma | Before Sat | After Sat | Before Crush | After Crush | After Tris |
|---|---|---|---|---|---|---|---|---|
| 01 | `z03 / c12_0` | `0.411` | `0.588` | `0.486` | `0.264` | `0.00%` | `0.00%` | `10.0K` |
| 02 | `z04 / c15_2` | `0.354` | `0.474` | `0.585` | `0.376` | `0.00%` | `0.00%` | `212.1K` |
| 03 | `z05 / c18_8` | `0.106` | `0.284` | `0.641` | `0.309` | `0.42%` | `0.00%` | `13.3K` |
| 04 | `z07 / c11_4` | `0.391` | `0.531` | `0.504` | `0.315` | `0.00%` | `0.00%` | `24.8K` |
| 05 | `z08 / c16_4` | `0.556` | `0.624` | `0.391` | `0.301` | `0.00%` | `0.00%` | `10.0K` |
| 06 | `z09 / c1_5` | `0.399` | `0.509` | `0.516` | `0.316` | `0.00%` | `0.00%` | `139.3K` |
| 07 | `z10 / c7_8` | `0.490` | `0.590` | `0.415` | `0.290` | `0.00%` | `0.00%` | `607.5K` |
| 08 | `z12 / c15_7` | `0.361` | `0.498` | `0.531` | `0.344` | `0.02%` | `0.00%` | `544.2K` |
| 09 | `z13 / c1_8` | `0.372` | `0.482` | `0.547` | `0.341` | `0.00%` | `0.00%` | `303.9K` |
| 10 | `z14 / c9_9` | `0.383` | `0.515` | `0.469` | `0.311` | `0.04%` | `0.00%` | `96.7K` |
| 11 | `z15 / c11_9` | `0.329` | `0.645` | `0.616` | `0.258` | `0.00%` | `0.00%` | `309.1K` |
| 12 | `z16 / c15_9` | `0.366` | `0.484` | `0.560` | `0.383` | `0.00%` | `0.00%` | `483.9K` |
| 13 | `z19 / c7_12` | `0.487` | `0.576` | `0.447` | `0.293` | `0.00%` | `0.00%` | `1.0M` |
| 14 | `z20 / c10_14` | `0.350` | `0.649` | `0.573` | `0.253` | `0.00%` | `0.00%` | `1.0M` |
| 15 | `z21 / c12_14` | `0.390` | `0.488` | `0.525` | `0.366` | `0.00%` | `0.00%` | `2.0M` |
| 16 | `z22 / c16_12` | `0.389` | `0.505` | `0.524` | `0.329` | `0.00%` | `0.00%` | `165.0K` |
| 17 | `z23 / c12_15` | `0.406` | `0.700` | `0.515` | `0.222` | `0.00%` | `0.00%` | `418.0K` |
| 18 | `z24 / c16_16` | `0.379` | `0.677` | `0.537` | `0.235` | `0.01%` | `0.00%` | `421.3K` |
| 19 | `z25 / c19_16` | `0.482` | `0.570` | `0.458` | `0.293` | `0.00%` | `0.00%` | `129.1K` |
| 20 | `z28 / c4_19` | `0.562` | `0.502` | `0.304` | `0.365` | `0.00%` | `0.00%` | `128.9K` |

**Street-Level Visual Inspection Highlights:**
- `sweep_06_z09_c1_5` ([before](../../research/qa/part2-w32/before/sweep_06_z09_c1_5.png) → [after](../../research/qa/part2-w32/after/sweep_06_z09_c1_5.png)): Warm apricot-horizon haze, sun-worn grey asphalt pads, muted Neem olive trees, and balanced terracotta/neutral industrial facades.
- `sweep_10_z14_c9_9` ([before](../../research/qa/part2-w32/before/sweep_10_z14_c9_9.png) → [after](../../research/qa/part2-w32/after/sweep_10_z14_c9_9.png)): Clean road lane contrast without black-crushed pavement and cohesive heritage streetlamp terracotta.
- `sweep_15_z21_c12_14` ([before](../../research/qa/part2-w32/before/sweep_15_z21_c12_14.png) → [after](../../research/qa/part2-w32/after/sweep_15_z21_c12_14.png)): Dense 2.0M-triangle urban street showing visible ground-contact AO and plinth dust on sandstone/terracotta arches, rich-not-neon Jaipur pinks, and crisp warm-cool shadow separation.

---

## 5. Files Modified & Verification Checklist

- **Engine & Object Pipeline:**
  - `src/engine/postfx.ts` — W32 GTA-6 filmic `ColorGradeShader` & backwards-compatible `ColorGradeParams`
  - `src/engine/engine.ts` — Day / Golden / Night LUT anchors, `camera.far = 9500`, elevation-scaled fog sync
  - `src/engine/sky.ts` — 8 km Aravalli haze & aerial perspective, lifted indigo night sky, refined stars
  - `src/engine/water.ts` — Multi-octave non-collinear Man Sagar ripples, organic turbidity, Fresnel glitter
  - `src/engine/materials.ts` — Bible c35 `treeCanopy` (`#4b6339`) & `roads` roughness `0.89`
  - `src/game/objects/interpreter.ts` — `applyJaipurSurfaceShader` (mineral grain, plinth dust, contact AO, asphalt floor guard)
- **Tools & QA Artifacts:**
  - `tools/part2/audit_district_palette.py` — Reusable 30-zone district palette auditor & enforcer
  - `research/qa/part2-w32/` — `district-palette-audit.json` + 58 paired `before/` and `after/` PNG captures + `stats.json`
  - `fleet/reports/part2-w32-report.md` — This report
- **Coordinated Zone Variant Fixes:**
  - `public/world/part2/{z05,z09,z10,z12,z26}/chunks/*.json` (64 chunk files, 3,040 variant remaps, 0 deletions)
- **Gates:**
  - [x] `npm run build` green (0 TypeScript/Next.js errors)
  - [x] `/` game and `/objectlab` verified with `0` console/page errors
  - [x] `part2Loader.ts` contract (SPEC §9) untouched and verified
  - [x] `qa_zones.py` PASS (0 errors) on `z05`, `z09`, `z10`, `z12`, `z26`
