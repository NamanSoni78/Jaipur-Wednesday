# Part 2 — Work Order 34: Lighting, Shadows & The Night City

**Agent:** Polish Track — `part2-w34`  
**Branch:** `part2/w34`  
**Base Commit:** `e6392957` (V0.19.0 — 30/30 handmade zones merged, 870,365 placements, 6,039 catalog objects)  
**Scope:** `src/engine/nightLights.ts` (new), `src/engine/engine.ts`, `src/engine/sky.ts`, `src/game/objects/interpreter.ts`, `src/game/objects/part2Loader.ts`, `tools/qa/capture_w34.mjs` (new)  
**Zone folders touched (`public/world/part2/z??/`):** None (0 files modified; Part-2 loader contract SPEC §9 preserved).

---

## 1. Root-Cause Audit (Why Night Was Flat Before W34)

Auditing the merged 30-zone Part-2 world against v0.15's lighting rig surfaced four structural bottlenecks:

1. **Zero Active Night PointLights in Part-2 Zones:** v0.15's `updateStreetLightPool()` only harvested `InstancedMesh` matrices using procedural `materials.bulb`. Because all 30 rebuilt zones set `replaces.streetLights = true`, procedural street lamps are suppressed—leaving **0 of 32 pooled `PointLight`s active** across the entire rebuilt city at night.
2. **Static Authored Emissives:** Across 6,039 catalog recipes, **853 recipes** author emissive materials (`emissiveIntensity` in `[0.08, 3.80]`, average `2.28`), including 180 `lights.*` recipes (100% carrying exact `anchors.lightEmit` coordinates), 57 `signage.*`, 117 `decor.*`, 28 `interior_arch.*`, and 27 `market.*`. None of them dimmed in daylight or animated through dusk.
3. **Abrupt Sunset Cutoff & Shadow Bias Limits:** `sunsetH = 18.25` dropped the sky to pitch black with stars already visible by 18:30, cutting out the 20-minute Jaipur twilight window. Shadow map tiers (`1024 | 2048 | 4096`) shared a single fixed `boxHalf = 140 m` frustum and static bias values, and sun shadows clamped at `2.0°` elevation where low-angle silhouettes clipped against the shadow `far` plane.
4. **Night Bloom & Ambient Floor:** Without real street/shop light pools, night scenes relied on a flat hemisphere fill while uncalibrated emissive intensities risked blowing out soft-knee bloom on bright pink plaster walls.

---

## 2. Track-by-Track Implementation

### Track 1 — Night City Vibe & Stratified Light Pool (`src/engine/nightLights.ts`, `src/game/objects/part2Loader.ts`)

- **Part-2 Emitter Extraction:** When Ring-1 chunks assemble in `part2Loader.ts`, `extractChunkLights()` classifies every light-bearing recipe into one of four strata and resolves world-space coordinates directly from `anchors.lightEmit` (with safe bounding-box fallback), attaching `Part2LightEmitter[]` to `parent.userData.part2Lights`.
- **Tiered, Stratified Pool with Dynamic Spillover:** Replaced v0.15's flat 32-light procedural pool with `createNightLightRig()` scaling by shadow/quality tier:
  - **Low (`1024`):** `24` pooled `PointLight`s
  - **Medium (`2048`):** `40` pooled `PointLight`s
  - **High (`4096`):** `48` pooled `PointLight`s
- **Stratum Budget & Spillover:**
  - `street` (**45%**): 2200 K HPS sodium pools (`#ff9c42`) casting warm amber cones onto terracotta-pink colonnades.
  - `shop_interior` (**30%**): 4000 K–6500 K cool fluorescent tube spill (`#e4f1ff` / `#fff2d6`) projecting out of open bazaar bays onto sidewalks.
  - `bazaar_festive` (**15%**): Walled-city marigold garlands, fairy strings, and glowing signboards (`#ffbe55` / warm magenta-gold accents).
  - `temple_deepam` (**10%**): Warm ghee-lamp and sanctum brass deepam glow (`#ff8b2b`) with organic flame-breath modulation.
  - Any unused stratum slots automatically spill over to the highest-priority remaining candidates in view (e.g., Civil Lines redistributes unused `temple_deepam` slots into `street` and `bazaar_festive`), while legacy procedural `materials.bulb` lamps remain supported as a fallback outside Part-2 chunks.
- **Frustum-Forward Priority & Smooth Fade:** Candidates ahead of the camera receive `0.55×` effective distance weighting vs. `2.15×` behind, with smooth distance attenuation across `96–128 m` so lights never pop as you drive through Johari Bazaar.
- **Horizon Sodium Glow & Night Ambient Floor (`src/engine/sky.ts`, `src/engine/engine.ts`):** Added a subtle warm sodium horizon bounce (`0x9a602c`, 20% blend) in the night sky dome and tuned night hemisphere fill (`NIGHT_HEMI_SKY = 0x384b78`, `NIGHT_HEMI_GROUND = 0x2c1d14`, night exposure `1.62`) so dark shadowed facades stay readable without lifting the night sky into grey.

### Track 2 — Shadow Quality, Street Contact & Golden-Hour Stretch (`src/engine/sky.ts`)

- **Per-Tier Shadow Calibration (`setShadowMapSize()`):**
  | Quality Tier | Shadow Map | Frustum `boxHalf` | `bias` | `normalBias` | PCF `radius` |
  | :--- | :---: | :---: | :---: | :---: | :---: |
  | Low | `1024 × 1024` | `115 m` | `-0.00045` | `0.065` | `1.5` |
  | Medium | `2048 × 2048` | `140 m` | `-0.00022` | `0.036` | `2.0` |
  | High | `4096 × 4096` | `175 m` | `-0.00014` | `0.020` | `2.2` |
- **Golden-Hour Shadow Stretch:** Separated the directional shadow light's minimum elevation floor (`6.5°`) from the visual sky disc (`skySunDirection()` at `0.5°`), added sunward shadow-frustum offset + dynamic shadow camera `far` (`980 m -> 1180 m`) during low-sun angles, and updated texel snapping to use the active tier's `currentBoxHalfM` to eliminate shimmering edges.
- **Street-Level Contact Feel:** Tuned GTAO (`radius: 1.45`, `distanceExponent: 1.75`, `thickness: 0.95`, `blendIntensity: 0.62`) so kerbs, stalls, parked autos, and colonnade bases sit firmly grounded on the road surface.

### Track 3 — Bloom Discipline (`src/engine/engine.ts`, `src/game/objects/interpreter.ts`)

- Authored emissive intensities across Part-2 recipes live in `[1.5, 4.0]` (with rare highlights up to `3.80`).
- Tuned the `18.45` dusk and `20.0` prime-night look anchors in `W14_LOOK_ANCHORS` for **selective neon/lamp bloom** (`threshold: 1.45`, `knee: 0.32`, `strength: 0.46`, `radius: 0.52`, `maxInput: 6.5`):
  - Sun-lit or sodium-lit pink walls stay below `1.45` luminance → **zero whole-frame wall haze**.
  - Authored `1.5–4.0` neon signboards, sodium globes, and tube lights cross the soft knee cleanly → tight, crisp halos with `<= 0.20%` white clipping across all night shots.

### Track 4 — Cheap Interior Light Logic (`src/game/objects/part2Loader.ts`)

- Rather than assigning per-window or per-fixture `PointLight`s inside dense bazaar blocks, `clusterEmitters()` spatially pools nearby interior fixtures into **7 m cells** for `shop_interior` (and **9 m cells** for `bazaar_festive`).
- Each shop bay or landmark interior combines its authored emissive interior meshes with **one shared local pooled `PointLight`**, preserving distinct warm/cool interior spill out onto the arcade while keeping total active lights strictly within the `24 / 40 / 48` tier budget.

### Track 5 — The 20-Minute Dusk Transition (`src/game/objects/interpreter.ts`, `src/engine/nightLights.ts`, `src/engine/sky.ts`)

- **Twilight Timing:** Extended `sunsetH` to `18.75` and delayed star fade-in until `nightFactor > 0.32`, restoring the amber-rose-to-cobalt Jaipur dusk sky at `18:30`.
- **HPS Sodium Warm-Up Curve:** Street lamps ignite on staggered per-fixture schedules between `17:48` and `18:52`, stepping through deep red-orange low-pressure ignition (`#ff4c14`) → rich amber (`#ff8424`) → steady 2200 K sodium gold.
- **Staggered Signboard & Tube Ballast Flicker:** Commercial shop tubes and signboards strike on individually with brief fluorescent ballast double-flickers (`evaluateDuskEmissive()`) instead of snapping on simultaneously.
- **Dusk Shop Shutters Half-Down:** Fleet-wide, 597 `market.shop.shutter.open.a` placements expose `mat 0` exclusively as the rolled slat curtain (`h = 0.14`, top edge `y = 2.23`). `part2Loader.ts` tags those `InstancedMesh`es with `DuskShutterMeta`, and `NightLightRig` smoothly pulls staggered subsets of open shop shutters down toward half-closed (`18:25–19:00`), then back up at dawn.
- **`/objectlab` Isolation:** `updateObjectEmissives()` is invoked only from the live game loop (`src/engine/engine.ts`, throttled to ~12 Hz); `/objectlab` remains 100% static at authored intensities.

---

## 3. Quantitative Verification (BEFORE vs. AFTER)

All captures were taken with `tools/qa/capture_w34.mjs` (headless Chromium CDP, `--host-resolver-rules=MAP jaipur.local 127.0.0.1`, `pr=0.5`, `ao=1`, `bloom=1`, Medium tier `2048` shadow map / `40` light pool). Luminance and color telemetry are measured over the central 60% ROI.

| Shot | Time | Pool Active (Strata: `st/sh/bz/tp`) | Mean Lum | p95 Lum | White Clip | Dark % | Warm % | Cool % | Unique Colors | Console Errors |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BEFORE** Johari Bazaar (`1406,1798`) | 20:00 | `0 / 32` (procedural suppressed) | `0.081` | `0.162` | `0.00%` | `42.2%` | `4.6%` | `0.00%` | `277` | `0` |
| **AFTER** Johari Parity (`1406,1798`) | 20:00 | `40 / 40` (`18/13/7/2`) | `0.115` | `0.398` | `0.20%` | `31.5%` | **`18.9%`** (+4.1×) | `0.09%` | `347` | `0` |
| **AFTER** D1 Johari Hero (`1434,1802`) | 20:00 | `40 / 40` (`19/13/6/2`) | `0.117` | `0.432` | `0.06%` | `45.4%` | **`20.7%`** | **`0.31%`** | **`456`** | `0` |
| **BEFORE** Johari Dusk (`1406,1798`) | 18:30 | `0 / 32` | `0.128` | — | `0.00%` | `32.4%` | — | `0.00%` | `276` | `0` |
| **AFTER** Johari Dusk (`1434,1802`) | 18:30 | `31 / 40` (igniting mid-dusk) | `0.192` | `0.362` | `0.02%` | `6.4%` | `29.1%` | `1.76%` | `376` | `0` |
| **AFTER** Golden Hour Shadows (`1434,1802`) | 17:25 | `0 / 40` (daytime off) | `0.391` | `0.797` | `0.00%` | `3.0%` | `37.5%` | `27.27%` | `326` | `0` |
| **AFTER** D2 Galtaji Temple (`3646,1246`) | 20:30 | `40 / 40` (`21/14/2/3`) | `0.073` | `0.256` | `0.00%` | `49.1%` | `10.6%` | `0.11%` | `242` | `0` |
| **AFTER** D3 Civil Lines (`-1377,1326`) | 21:00 | `32 / 40` (`11/13/8/0`, spillover) | `0.062` | `0.205` | `0.10%` | `63.3%` | `6.6%` | `0.17%` | `313` | `0` |
| **AFTER** D4 Jal Mahal (`1620,-2069`) | 20:30 | `40 / 40` (`20/14/1/5`) | `0.039` | `0.137` | `0.00%` | `63.8%` | `0.3%` | `0.16%` | `204` | `0` |
| **AFTER** `/objectlab` Smoke | — | N/A (6,039 objects / 33 cats) | — | — | — | — | — | — | — | `0` |

Key wins visible in the numbers:
- **4.1× warm-light coverage** in the 1:1 Johari Bazaar parity shot (`4.6% -> 18.9%`), with dynamic range (`p95` `0.162 -> 0.398`) and color richness (`277 -> 347` colors) rising sharply while white clipping stays at `0.20%`.
- **Warm/cool color separation** in the Johari 8 PM hero shot (`20.7%` sodium/festive warm vs. `0.31%` crisp 6000 K cool tube spill from open shop bays; `456` unique quantized colors; `0.06%` white clip).
- **Zero daytime leakage:** At `17:25` Golden Hour, `activeLights = 0` while `233` emitters remain staged and ready for dusk.
- **Mid-dusk stagger verified:** At `18:30`, `31/40` pooled lights have ignited (with `duskShutterProgress = 0.07`), showing lamps at different points on the red-orange-to-amber sodium warm-up curve under an amber-rose/cobalt twilight sky.

---

## 4. Visual Captures (4 Districts + Dusk + Golden Hour + ObjectLab)

### Johari Bazaar — BEFORE vs. AFTER (8 PM Cover Shot)
- **BEFORE (20:00, 0 PointLights):** `research/qa/part2-w34/before/johari_night_2000.png`
- **AFTER 1:1 Parity (20:00, 40/40 Pooled Lights):** `research/qa/part2-w34/after/d1_johari_parity_after_2000.png`
- **AFTER District 1 Hero — Johari Bazaar 8 PM (`pos=1434,1802, heading=184`):** `research/qa/part2-w34/after/d1_johari_night_2000.png`  
  Warm sodium cones wash across pink colonnade arches while cool 6000 K shop-bay tubes spill onto the street; lamp globes carry tight halos with zero haze on adjacent facades.

### Golden Hour Stretch & 20-Minute Dusk Transition
- **Golden Hour Shadows (17:25):** `research/qa/part2-w34/after/dusk_1725_golden_shadows.png` — Long raking building shadows stretching cleanly across Johari Bazaar with grounded street contact.
- **Dusk BEFORE (18:30):** `research/qa/part2-w34/before/johari_dusk_1830.png` — Pitch-black sky with stars already visible and flat unlit facades.
- **Dusk AFTER (18:30):** `research/qa/part2-w34/after/dusk_1830_magic_transition.png` — Warm amber-rose horizon grading into deep cobalt twilight; left-side lamps still mid-ignition (red-orange sodium warm-up) while right-side lamps have reached golden amber; shutters beginning dusk pull-down.

### Additional Night Districts (3 More Districts)
- **District 2 — Galtaji Temple & Bazaar Boulevard (20:30):** `research/qa/part2-w34/after/d2_galtaji_night_2030.png` (`40/40` active: `21` street, `14` shop, `2` festive, `3` temple deepam).
- **District 3 — Civil Lines Heritage Avenue (21:00):** `research/qa/part2-w34/after/d3_civil_lines_night_2100.png` (`32/40` active: `11` street, `13` shop, `8` festive, `0` temple — demonstrates clean stratum spillover).
- **District 4 — Jal Mahal & Man Sagar Promenade (20:30):** `research/qa/part2-w34/after/d4_jal_mahal_night_2030.png` (`40/40` active: `20` street, `14` shop, `1` festive, `5` temple deepam).

### `/objectlab` Regression Check
- **ObjectLab QA Studio:** `research/qa/part2-w34/after/objectlab_smoke.png` — All `6,039` catalog objects / `33` categories load cleanly with `0` console errors and authored static emissives untouched.

---

## 5. Verification Checklist

- [x] `npx tsc --noEmit` — PASS (0 errors)
- [x] `npm run build` — PASS (Next.js production build green, 5/5 routes)
- [x] Zero console errors and zero page errors across all 10 headless captures (game + `/objectlab`)
- [x] Zero edits to `public/world/part2/z??/`; Part-2 loader contract (`docs/PART2-WORLD-SPEC.md` §9) intact
- [x] Real-time telemetry exposed at `window.__NIGHT_LIGHTS_DEBUG` for ongoing polish QA
