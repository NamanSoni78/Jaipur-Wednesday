# PART 2 — WORK ORDER 32: GTA-6 THEME & GLOBAL COLOR GRADE

**Branch:** `part2/w32`  
**Base Commit:** `e6392957` (`origin/main`, V0.19.0 — 30/30 zones merged, 870,379 placements, 6,039 catalog recipes)  
**Theme Bible Reference:** `fleet/reports/part1-w22-THEME.md`  
**Build & Runtime Verification:** `npm run build` PASS (Next.js 16.5.1, TypeScript clean); `/objectlab` 0 console/page errors; `qa_zones.py` PASS (0 errors) on all 5 edited zones; all 29 paired captures visually inspected via vision pass.

---

## Executive Summary (V2.1 GTA-6 Visual Overhaul)

Work Order 32 applies the locked Jaipur Theme Bible (`part1-w22-THEME.md`) across the entire 30-zone city and upgrades the core rendering pipeline — analytical water, sculpted GTA-6 skies, blackbody pinpoint stars, terrain/asphalt micro-detail, deeper contact AO, and Kodak-style filmic color grading — so street-level views, monuments, Man Sagar Lake, and the 8 km Aravalli ridge ring read with cinematic GTA-6 atmosphere rather than flat "old GTA San Andreas" rendering.

Five coordinated systems were implemented and verified with 29 paired `before` / `after` headless WebGL captures (9 Day / Golden / Night hero shots + 20 random street-level chunks spanning all 5 Theme Bible districts):

1. **Global Filmic Color Grade (`src/engine/postfx.ts`, `src/engine/engine.ts`):** Upgraded `ColorGradeShader` into a 3-way split-tone filmic LUT pass with smart `uVibrance`, subtle midtone-weighted 35mm `uGrain`, multiplicative shadow detail recovery, soft highlight shoulder rolloff (>0.82), tightened selective Pink/Red Guard (`redDom > 0.34, chroma > 0.24`), and an Aravalli Botanical Green Harmonizer (`0.00%` neon-green pixels across all 29 captures). Distinct calibrated LUT anchors cover **Day (`t=12.0`)**, **Golden Hour (`t=17.4`)**, and **Night (`t=0.0`)**.
2. **GTA-6 Sculpted Sky & Blackbody Starfield (`src/engine/sky.ts`):** Injected `uDayFactor`, `uGoldenFactor`, and `uNightFactor` into Three.js `Sky.js` to sculpt crisp Rajasthan cerulean Day skies (no milky horizon seam), signature GTA-6 coral-apricot → dusty-rose → twilight-cobalt Golden Hour skies, and deep velvet midnight-indigo Night skies with a tight low-altitude 2200K Jaipur sodium city-dome ribbon. Replaced square `PointsMaterial` confetti dots with a custom 1,350-star circular Gaussian blackbody `ShaderMaterial` starfield with smooth horizon extinction.
3. **Pure Analytical 5-Octave Water (`src/engine/water.ts`):** Replaced tiled normal-map water (which caused corrugated waffle/moiré grids across Man Sagar Lake) with pure analytical 5-octave domain-warped C2 quintic gradient-noise ripples, distance-aware frequency anti-aliasing, physical Schlick Fresnel sky-gradient reflections, dual-lobe GGX-style sun/moon shimmer highway, Man Sagar Bible c36 olive-teal turbidity, and smooth atmospheric horizon blending.
4. **Per-District Palette Enforcement (`tools/part2/audit_district_palette.py`, 5 zones):** Audited all 30 merged zones against the 5 Theme Bible district palettes. Remapped **3,040** off-bible primary wall variants across **5 off-bible zones** (`z05`, `z09`, `z10`, `z12`, `z26`) to verified in-recipe district-canonical variants without deleting a single placement.
5. **Anti-"San Andreas" Material, Terrain & Contact-AO Sweep (`src/engine/materials.ts`, `src/game/objects/interpreter.ts`):**
   - Added zero-extra-draw-call `attachTerrainMicroDetail()` (`onBeforeCompile`) on `ground` (Aravalli mineral grit, ochre sand vs dry olive-sage scrub mottling, steep-slope weathered quartzite strata) and `roads` (sun-worn Jaipur asphalt aggregate + wheel-track wear + black-floor guard).
   - Deepened ground-contact AO (`0.68` over `0..0.52 m`) and upward `skyBounce` modulation in `applyJaipurSurfaceShader()`, boosted architectural normal scales (`buildings: 1.45`, `roads: 1.20`, `roofs: 1.10`, `ground: 1.05`), raised GTAO blend intensity (`0.74` Day / `0.76` Golden), and warmed streetlamp bulbs (`BULB_BASE = 1.85`, `#ff9f38`).

---

## 1. Global Color Grade (Day / Golden / Night LUT Profiles)

### Calibrated LUT Anchor Comparison (`src/engine/engine.ts`)

| Parameter | Day LUT (`t=12.0`) | Golden Hour LUT (`t=17.4`) | Night LUT (`t=0.0`) |
|---|---|---|---|
| Exposure | `0.72` | `0.80` | `1.08` |
| Contrast / Saturation / Vibrance | `1.18` / `1.12` / `0.22` | `1.20` / `1.16` / `0.28` | `1.18` / `1.16` / `0.24` |
| GTAO Blend Intensity | `0.74` | `0.76` | `0.44` |
| Bloom Strength / Threshold | `0.22` / `1.05` | `0.36` / `0.94` | `0.66` / `0.92` |
| Emissive Windows / Streetlights | `0.00` / `0.00` | `0.48` / `0.55` | `2.35` / `4.80` |
| 35mm Film Grain | `0.010` | `0.012` | `0.018` |

### Hero Captures: Before vs After V2.1 (All `crush = 0.0%`, `neon_green = 0.00%`)

| Hero Shot | Before Luma | After Luma | Before Sat | After Sat | Before Crush | After Crush | After Clip | Visual Inspection Summary |
|---|---|---|---|---|---|---|---|---|
| `01_hawa_day` | `0.453` | `0.514` | `0.404` | `0.347` | `0.6%` | `0.0%` | `0.0%` | Crisp cerulean Rajasthan sky, deep sandstone overhangs, tactile mineral ground |
| `02_hawa_golden` | `0.496` | `0.463` | `0.489` | `0.495` | `1.0%` | `0.0%` | `0.0%` | GTA-6 coral-apricot -> dusty-rose -> cobalt sky, warm raking sandstone light |
| `03_hawa_night` | `0.048` | `0.177` | `0.386` | `0.259` | `56.1%` | `0.0%` | `0.0%` | Deep velvet midnight-indigo sky, pinpoint blackbody stars, tight sodium ribbon |
| `04_lake_day` | `0.455` | `0.471` | `0.422` | `0.265` | `0.5%` | `0.0%` | `0.0%` | Zero-grid analytical ripples around Jal Mahal, turquoise shoals, Aravalli grit |
| `05_lake_golden` | `0.561` | `0.444` | `0.418` | `0.434` | `1.2%` | `0.0%` | `0.2%` | Molten golden-hour shimmer highway across Man Sagar Lake + sunset hills |
| `06_lake_night` | `0.134` | `0.175` | `0.380` | `0.206` | `6.1%` | `0.0%` | `0.0%` | Moody midnight Man Sagar Lake, emerald shoal glow, crisp shoreline lights |
| `07_johari_golden` | `0.328` | `0.481` | `0.606` | `0.466` | `0.1%` | `0.0%` | `0.0%` | Rich terracotta Pink City bazaar facades without neon clipping |
| `08_civil_golden` | `0.479` | `0.498` | `0.338` | `0.464` | `0.1%` | `0.0%` | `0.0%` | District 4 civic neutral facades + olive neem canopy + sunset sky |
| `09_ind_z09_golden` | `0.335` | `0.490` | `0.604` | `0.452` | `0.2%` | `0.0%` | `0.0%` | Enforced District 4 industrial neutral stock + sun-worn asphalt aggregate |

**Key Hero Captures (Before → After):**
- Hawa Mahal Day: [before](../../research/qa/part2-w32/before/01_hawa_day.png) → [after](../../research/qa/part2-w32/after/01_hawa_day.png)
- Hawa Mahal Golden Hour: [before](../../research/qa/part2-w32/before/02_hawa_golden.png) → [after](../../research/qa/part2-w32/after/02_hawa_golden.png)
- Hawa Mahal Night: [before](../../research/qa/part2-w32/before/03_hawa_night.png) → [after](../../research/qa/part2-w32/after/03_hawa_night.png)
- Man Sagar Lake Day: [before](../../research/qa/part2-w32/before/04_lake_day.png) → [after](../../research/qa/part2-w32/after/04_lake_day.png)
- Man Sagar Lake Golden Hour: [before](../../research/qa/part2-w32/before/05_lake_golden.png) → [after](../../research/qa/part2-w32/after/05_lake_golden.png)
- Man Sagar Lake Night: [before](../../research/qa/part2-w32/before/06_lake_night.png) → [after](../../research/qa/part2-w32/after/06_lake_night.png)
- Johari Bazaar Golden Hour: [before](../../research/qa/part2-w32/before/07_johari_golden.png) → [after](../../research/qa/part2-w32/after/07_johari_golden.png)

---

## 2. Per-District Palette Enforcement

Using `tools/part2/audit_district_palette.py` (full audit output in `research/qa/part2-w32/district-palette-audit.json`), all 30 merged zones were checked against the Theme Bible's 5 district palette families. Five zones exceeded the off-bible primary wall threshold (`>9.5%`) and were fixed by remapping their placements' `variant` field to verified in-recipe district-canonical variants. **Zero placements were deleted** and all 64 modified chunk files preserve `indent=2` formatting.

| Zone | Bible District | Total Walls | Off-Bible Before | Off-Bible After | Variants Remapped | `qa_zones.py` Result |
|---|---|---|---|---|---|---|
| `z05` | District 5 — Aravalli Hills/Wilds | `1,878` | `188` (`10.01%`) | `0` (`0.00%`) | `188` | PASS (`4,956` placements, `0` errors) |
| `z09` | District 4 — Sikar Road Industrial West | `1,315` | `222` (`16.88%`) | `0` (`0.00%`) | `222` | PASS (`8,925` placements, `0` errors) |
| `z10` | District 4 — Jhotwara West & Village Fringe | `3,542` | `751` (`21.20%`) | `0` (`0.00%`) | `751` | PASS (`22,807` placements, `0` errors) |
| `z12` | District 3 — Man Sagar South & Shastri Nagar | `17,231` | `1,698` (`9.85%`) | `0` (`0.00%`) | `1,698` | PASS (`31,400` placements, `0` errors) |
| `z26` | District 4 — Ajmer Road & Science Park | `1,885` | `181` (`9.60%`) | `0` (`0.00%`) | `181` | PASS (`8,005` placements, `0` errors) |
| **Total** | **5 Enforced Zones** | **`25,851`** | **`3,040`** | **`0`** | **`3,040`** | **5/5 PASS (0 errors)** |

**PR Coordination Note for Zone Agents:** Only the `variant` string on existing wall/building placements in `public/world/part2/{z05,z09,z10,z12,z26}/chunks/*.json` was updated; no positions, rotations, scales, IDs, or counts were altered.

---

## 3. 8 km Aravalli Fog & Atmosphere Model

- **Far Plane:** Extended `camera.far` from `5200 m` → `9500 m` (`src/engine/engine.ts`) so the full Aravalli hill amphitheater remains visible across the 8 km Jaipur basin without clip-plane cutoffs.
- **Elevation-Scaled `FogExp2` Density (`src/engine/sky.ts`):** Base density `0.000175` scaled by `fogDensityMultiplier(elevationDeg)` while preserving the user fog slider ratio (`userFogBase * currentFogScale`) and syncing `water.setFog`.

| Time of Day | Sun Elevation | Density Scale | Effective `FogExp2` Density | Fog @ 250 m (Street) | Fog @ 4.0 km | Fog @ 8.0 km (Aravalli) | Horizon / Fog Character |
|---|---|---|---|---|---|---|---|
| Midday (`t=12.0`) | `~55°` | `0.68x` | `0.000119` | `0.09%` | `20.3%` | `59.6%` | Luminous cerulean-azure aerial scatter (`#8bb9de`) |
| Golden Hour (`t=17.4`) | `~8°` | `1.05x` | `0.000184` | `0.21%` | `41.8%` | `88.5%` | Coral-apricot & dusty-rose Rajasthan haze (`#e8976a`) |
| Deep Night (`t=0.0`) | `-50°` | `0.86x` | `0.000151` | `0.14%` | `30.5%` | `76.6%` | Deep midnight-indigo (`#070d1c`) + subtle warm city haze |

---

## 4. Anti-"San Andreas" 20-Chunk Street-Level Sweep

### 20-Chunk Random Street-Level Sweep (`seed=32`, Golden Hour `t=16.8`, Mean Crush `0.00%`, Mean Clip `0.00%`, Neon Green `0.00%`)

| # | Zone & Chunk | Before Luma | After Luma | Before Sat | After Sat | Before Crush | After Crush | After Clip |
|---|---|---|---|---|---|---|---|---|
| 01 | `z03 / c12_0` | `0.410` | `0.538` | `0.486` | `0.407` | `0.04%` | `0.00%` | `0.00%` |
| 02 | `z04 / c15_2` | `0.354` | `0.508` | `0.585` | `0.445` | `0.00%` | `0.00%` | `0.01%` |
| 03 | `z05 / c18_8` | `0.106` | `0.345` | `0.641` | `0.485` | `0.84%` | `0.00%` | `0.00%` |
| 04 | `z07 / c11_4` | `0.391` | `0.550` | `0.504` | `0.388` | `0.00%` | `0.00%` | `0.01%` |
| 05 | `z08 / c16_4` | `0.556` | `0.636` | `0.391` | `0.382` | `0.00%` | `0.00%` | `0.00%` |
| 06 | `z09 / c1_5` | `0.399` | `0.535` | `0.516` | `0.387` | `0.00%` | `0.00%` | `0.00%` |
| 07 | `z10 / c7_8` | `0.490` | `0.625` | `0.415` | `0.374` | `0.00%` | `0.00%` | `0.00%` |
| 08 | `z12 / c15_7` | `0.361` | `0.520` | `0.531` | `0.409` | `0.07%` | `0.00%` | `0.00%` |
| 09 | `z13 / c1_8` | `0.372` | `0.702` | `0.547` | `0.283` | `0.00%` | `0.00%` | `0.00%` |
| 10 | `z14 / c9_9` | `0.383` | `0.550` | `0.469` | `0.376` | `0.29%` | `0.00%` | `0.00%` |
| 11 | `z15 / c11_9` | `0.329` | `0.687` | `0.616` | `0.303` | `0.00%` | `0.00%` | `0.00%` |
| 12 | `z16 / c15_9` | `0.366` | `0.517` | `0.560` | `0.451` | `0.00%` | `0.00%` | `0.03%` |
| 13 | `z19 / c7_12` | `0.487` | `0.584` | `0.447` | `0.359` | `0.00%` | `0.00%` | `0.00%` |
| 14 | `z20 / c10_14` | `0.350` | `0.688` | `0.573` | `0.295` | `0.00%` | `0.00%` | `0.00%` |
| 15 | `z21 / c12_14` | `0.390` | `0.503` | `0.525` | `0.436` | `0.00%` | `0.00%` | `0.01%` |
| 16 | `z22 / c16_12` | `0.389` | `0.537` | `0.524` | `0.398` | `0.00%` | `0.00%` | `0.02%` |
| 17 | `z23 / c12_15` | `0.406` | `0.473` | `0.515` | `0.428` | `0.00%` | `0.00%` | `0.00%` |
| 18 | `z24 / c16_16` | `0.379` | `0.713` | `0.537` | `0.278` | `0.01%` | `0.00%` | `0.00%` |
| 19 | `z25 / c19_16` | `0.482` | `0.585` | `0.458` | `0.368` | `0.00%` | `0.00%` | `0.00%` |
| 20 | `z28 / c4_19` | `0.562` | `0.676` | `0.304` | `0.302` | `0.00%` | `0.00%` | `0.00%` |

**Sweep Aggregates (`before` → `after` V2.1):**
- Mean Luma: `0.398` → `0.574`
- Mean Saturation: `0.507` → `0.378` (balanced mineral warmth without neon oversaturation)
- Mean Crushed Black (`<0.03`): `0.06%` → **`0.00%`** (max `0.00%`)
- Mean Clipped White (`>0.97`): `0.00%` → **`0.00%`** (max `0.03%`)
- Neon Green Pixels: **`0.00%`** across all 20 chunks

---

## 5. Files Modified & Verification Checklist

- **Engine & Object Pipeline:**
  - `src/engine/water.ts` — Pure analytical 5-octave domain-warped C2 gradient-noise water, Fresnel sky reflections, dual-lobe shimmer highway, horizon fog blend
  - `src/engine/sky.ts` — GTA-6 Day/Golden/Night sky sculpting, 1,350-star circular Gaussian blackbody starfield, 8 km Aravalli haze & coupled horizon fog
  - `src/engine/postfx.ts` — Kodak filmic `ColorGradeShader` with `uVibrance`, 35mm `uGrain`, tightened `uPinkGuard`, `uGreenTame`, shadow recovery, highlight shoulder
  - `src/engine/engine.ts` — Calibrated Day / Golden / Night LUT anchors, stronger GTAO, `camera.far = 9500`, elevation-scaled fog sync
  - `src/engine/materials.ts` — Zero-extra-draw-call `attachTerrainMicroDetail()` for Aravalli grit/scrub/quartzite strata + Jaipur asphalt aggregate, boosted normal scales, warm sodium bulbs
  - `src/game/objects/interpreter.ts` — Deepened ground-contact AO (`0.68` over `0..0.52 m`) + upward `skyBounce` modulation + plinth dust + mineral micro-grain
- **Tools & QA Artifacts:**
  - `tools/part2/audit_district_palette.py` — Reusable 30-zone district palette auditor & enforcer
  - `research/qa/part2-w32/` — `district-palette-audit.json` + 58 paired `before/` and `after/` PNG captures + `stats.json` + `hero_stats.json`
  - `fleet/reports/part2-w32-report.md` — This report
- **Coordinated Zone Variant Fixes:**
  - `public/world/part2/{z05,z09,z10,z12,z26}/chunks/*.json` (64 chunk files, 3,040 variant remaps, 0 deletions)
- **Gates:**
  - [x] `npm run build` green (0 TypeScript/Next.js errors)
  - [x] `/objectlab` verified with `0` console/page errors
  - [x] `part2Loader.ts` contract (SPEC §9) untouched and verified
  - [x] `qa_zones.py` PASS (0 errors) on `z05`, `z09`, `z10`, `z12`, `z26`
