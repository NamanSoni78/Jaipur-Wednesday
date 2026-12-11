# Part 2 — Work Order 34: Lighting, Shadows & The Night City

**Agent:** Polish Track — `part2-w34`  
**Branch:** `part2/w34`  
**Base Commit:** `e6392957` (V0.19.0 — 30/30 handmade zones merged, 870,365 placements, 6,039 catalog objects)  
**Scope:** `src/engine/nightLights.ts` (new), `src/engine/engine.ts`, `src/engine/sky.ts`, `src/engine/postfx.ts`, `src/game/objects/interpreter.ts`, `src/game/objects/part2Loader.ts`, `tools/qa/capture_w34.mjs` (new)  
**Zone folders touched (`public/world/part2/z??/`):** None (0 files modified; Part-2 loader contract SPEC §9 preserved).

---

## 1. Root-Cause Audit (Why Night Looked Flat Before W34)

1. **Zero Active Night PointLights in Part-2 Zones:** v0.15's `updateStreetLightPool()` only harvested procedural `materials.bulb` meshes. All 30 rebuilt Part-2 zones set `replaces.streetLights = true`, leaving **0 of 32 pooled `PointLight`s active** across the rebuilt city at night.
2. **Pitch-Black Outer-Space Night Sky & Chunky Square Stars:** Three.js `Sky` outputs `#000000` once the sun dips below `-4°`, while `PointsMaterial` rendered uniform square stars right down to the rooftops with zero urban light-pollution dome, clouds, or moonlight halo.
3. **Static Authored Emissives:** Across 6,039 catalog recipes, **853 recipes** author emissive materials (`emissiveIntensity` in `[0.08, 3.80]`, average `2.28`), including 180 `lights.*` recipes (100% carrying exact `anchors.lightEmit` coordinates). None dimmed in daylight or animated through dusk.
4. **Abrupt Sunset Cutoff & Shadow Bias Limits:** `sunsetH = 18.25` dropped the sky to pitch black by 18:30, cutting out the 20-minute Jaipur twilight window; shadow map tiers (`1024 | 2048 | 4096`) shared a single fixed `boxHalf = 140 m` frustum and static biases; and asphalt roads stayed flat matte `roughness = 0.94` at night.

---

## 2. Track-by-Track Implementation (GTA-6 Night City Architecture)

### Track 1 — Night City Vibe, Urban Sky Dome, Volumetrics & Stratified Pool (`src/engine/nightLights.ts`, `src/engine/sky.ts`, `src/engine/postfx.ts`, `src/game/objects/part2Loader.ts`)

- **Urban Night Sky Dome & City Light-Pollution Horizon (`src/engine/sky.ts`):** Replaced the `#000000` night void with `attachNightSkyAtmosphere()` inside Three.js's `Sky` fragment shader (driving both visual sky and PMREM IBL reflections):
  - Multi-stop Jaipur night gradient: **deep midnight-indigo zenith** (`#050a1e`) → royal twilight navy → moody violet → **warm Jaipur sodium-amber city light-pollution dome** hugging the 0°–14° horizon so distant rooftops and Aravalli hills read as dramatic silhouettes.
  - **Procedural wispy night clouds** catching warm sodium city underglow from below and cool silvery moonlight from above.
  - **Luminous moon disc + cool-indigo atmospheric Mie halo** aligned with the night directional light.
  - **Anti-aliased circular starfield (`ShaderMaterial`):** 1,400 deterministic multi-size, multi-temperature stars (`aSize`, `aColor`) with exponential radial falloff and **horizon light-pollution extinction** (`smoothstep(0.24, 0.56, vElev)`), eliminating chunky square pixels near rooftops.
- **Tiered, Stratified Light Pool with Physical Candela Throw (`src/engine/nightLights.ts`, `src/game/objects/part2Loader.ts`):**
  - Scales cleanly across quality tiers: **`24`** (`1024`), **`40`** (`2048`), **`48`** (`4096`) pooled `PointLight`s.
  - Four semantic strata with automatic quota spillover and frustum-forward priority (`0.55×` ahead vs. `2.15×` behind, smooth `96–128 m` fade):
    - `street` (**45%**): 2200 K HPS sodium (`#ff9e3c`) / 2700 K heritage (`#ffbf66`), `52 cd` (`76 cd` highmast), `36–46 m` throw, `decay = 1.48`.
    - `shop_interior` (**30%**): 6000 K cool fluorescent tube spill (`#bfe2ff`, `34 cd`, `23 m`) vs. 3000 K warm shop bays (`#ffd084`, `32 cd`, `22 m`).
    - `bazaar_festive` (**15%**): Walled-city marigold garlands, fairy strings, neon signboards (`28–34 cd`, `20–23 m`).
    - `temple_deepam` (**10%**): Sacred ghee diyas & temple wall lanterns (`#ff8420`, `28 cd`, `20 m`) with organic flame-breath modulation.
- **Volumetric Sodium Light Cones & Atmospheric Lamp Halos (`src/engine/nightLights.ts`, `src/engine/postfx.ts`):**
  - Pooled **Fresnel + vertical soft-fade volumetric cones** (`AdditiveBlending`) under active streetlamps and **radial-Gaussian mist halo sprites** on street, festive, and deepam emitters, synced to live sodium warm-up color and flame flicker.
  - Grouped under `w34NightAtmosphereFX` and explicitly skipped during `GTAOPass`'s depth/normal pass in `src/engine/postfx.ts`, eliminating any dark AO quad boxes around transparent light halos.
- **Warm/Cool Moonlight Split & Night Road Dew Specular (`src/engine/engine.ts`):**
  - Silvery-blue moonlight directional rim (`0x7ca6f0`, `sunI: 0.72`) paired with cool indigo sky fill (`0x324b84`) and warm pink-city sodium ground bounce (`0x452716`).
  - Subtle evening-dew asphalt specular (`materials.roads.roughness: 0.94 -> 0.48`, `envMapIntensity: 0.55 -> 1.40` scaled by `nightFactor`) so sodium pools and moonlight sheen cleanly across roads and Man Sagar Lake.

### Track 2 — Shadow Quality, Street Contact & Golden-Hour Stretch (`src/engine/sky.ts`)

| Quality Tier | Shadow Map | Frustum `boxHalf` | `bias` | `normalBias` | PCF `radius` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Low | `1024 × 1024` | `115 m` | `-0.00045` | `0.065` | `1.5` |
| Medium | `2048 × 2048` | `140 m` | `-0.00022` | `0.036` | `2.0` |
| High | `4096 × 4096` | `175 m` | `-0.00014` | `0.020` | `2.2` |

- Separated the directional shadow light's elevation floor (`6.5°`) from the visual sky disc (`0.5°`), added sunward frustum shift + dynamic shadow `far` (`980 -> 1180 m`) for golden-hour shadow stretch, updated texel snapping to active `boxHalf`, and tightened street-level GTAO (`radius: 1.45, distanceExponent: 1.75, thickness: 0.95, blendIntensity: 0.62`).

### Track 3 — Bloom Discipline (`src/engine/engine.ts`, `src/game/objects/interpreter.ts`)

- Dedicated `18.45` dusk and `20.0` prime-night look anchors (`exposure: 1.54`, `bloom: threshold 1.42, knee 0.34, strength 0.48, radius 0.55, maxInput 6.5`, `grade: contrast 1.11, saturation 1.20`) respect authored `[1.5, 4.0]` emissives—delivering crisp neon/lamp halos with **`0.00%–0.01%` white clipping** and zero whole-frame wall haze.

### Track 4 — Cheap Interior Light Logic (`src/game/objects/part2Loader.ts`)

- `clusterEmitters()` spatially pools `shop_interior` fixtures into **7 m cells** (`9 m` for `bazaar_festive`), giving each shop bay or landmark interior its authored emissive meshes plus **one shared local pooled `PointLight`** instead of per-window lights.

### Track 5 — The 20-Minute Dusk Transition (`src/game/objects/interpreter.ts`, `src/engine/nightLights.ts`, `src/engine/sky.ts`)

- Extended `sunsetH` to `18.75` with delayed star fade-in (`nightFactor > 0.38`).
- Staggered HPS sodium warm-up (`#ff4c14 -> #ff8424 -> base`, `18:02–18:34`), per-fixture fluorescent/signboard ballast flicker (`17:48–18:52`), and staggered dusk pull-down on `597` placed `market.shop.shutter.open.a` curtains (`mat 0`, `18:25–19:45`).
- `/objectlab` never invokes `updateObjectEmissives()`, keeping catalog QA 100% static at authored intensities.

---

## 3. Quantitative Verification (BEFORE vs. AFTER — Native `pr=1` Captures)

All final AFTER captures were taken at native `1280×720` (`pr=1`, `ao=1`, `bloom=1`, Medium tier `2048` shadow map / `40` light pool) via `tools/qa/capture_w34.mjs`. Metrics measure the central 60% ROI.

| Shot | Time | Pool Active (Strata: `st/sh/bz/tp`) | Mean Lum | p95 Lum | White Clip | Dark % | Warm % | Cool % | Unique Colors | Console Errors |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BEFORE** Johari Bazaar (`1406,1798`) | 20:00 | `0 / 32` (procedural suppressed) | `0.083` | `0.164` | `0.00%` | `40.6%` | `14.3%` | `0.30%` | `274` | `0` |
| **AFTER** Johari Parity (`1406,1798`) | 20:00 | `40 / 40` (`18/13/7/2`) | **`0.236`** | **`0.658`** | **`0.01%`** | **`1.6%`** | **`51.4%`** | **`10.04%`** | **`613`** | `0` |
| **AFTER** D1 Johari Hero (`1434,1802`) | 20:00 | `40 / 40` (`19/13/6/2`) | **`0.286`** | **`0.738`** | **`0.00%`** | **`1.6%`** | **`54.6%`** | **`18.36%`** | **`668`** | `0` |
| **BEFORE** Johari Dusk (`1406,1798`) | 18:30 | `0 / 32` | `0.132` | `0.333` | `0.00%` | `30.8%` | `54.5%` | `0.00%` | `277` | `0` |
| **AFTER** Johari Dusk (`1434,1802`) | 18:30 | `31 / 40` (igniting mid-dusk) | `0.250` | `0.555` | `0.00%` | `3.5%` | `59.8%` | `13.55%` | `517` | `0` |
| **AFTER** Golden Hour Shadows (`1434,1802`) | 17:25 | `0 / 40` (daytime off) | `0.389` | `0.795` | `0.00%` | `3.4%` | `50.1%` | `17.44%` | `365` | `0` |
| **AFTER** D2 Galtaji Temple (`3646,1246`) | 20:30 | `40 / 40` (`21/15/2/2`) | `0.192` | `0.464` | `0.00%` | `5.6%` | `42.6%` | `15.58%` | `340` | `0` |
| **AFTER** D3 Civil Lines (`-1377,1326`) | 21:00 | `32 / 40` (`11/13/8/0`, spillover) | `0.230` | `0.457` | `0.00%` | `3.0%` | `42.8%` | `24.38%` | `591` | `0` |
| **AFTER** D4 Jal Mahal (`1620,-2069`) | 20:30 | `40 / 40` (`20/14/1/5`) | `0.147` | `0.235` | `0.00%` | `7.1%` | `23.8%` | `26.51%` | `361` | `0` |
| **AFTER** `/objectlab` Smoke | — | N/A (6,039 objects / 33 cats) | — | — | — | — | — | — | — | `0` |

---

## 4. Visual Captures (4 Districts + Dusk + Golden Hour + ObjectLab)

- **Johari Bazaar 8 PM BEFORE vs. AFTER:**
  - `research/qa/part2-w34/before/johari_night_2000.png` (0 PointLights, `#000000` sky, chunky stars)
  - `research/qa/part2-w34/after/d1_johari_parity_after_2000.png` (1:1 parity: 40/40 lights, 4.0× dynamic range, 2.24× color richness, 0.01% white clip)
  - `research/qa/part2-w34/after/d1_johari_night_2000.png` (Cover-art hero shot: warm sodium volumetric cones + cool 6000 K shop bays + indigo-to-amber urban sky dome + silvery moonlight rim)
- **Golden Hour & 20-Minute Dusk Transition:**
  - `research/qa/part2-w34/after/dusk_1725_golden_shadows.png` (17:25 raking golden-hour building shadows, 0/40 night lights active)
  - `research/qa/part2-w34/before/johari_dusk_1830.png` vs. `research/qa/part2-w34/after/dusk_1830_magic_transition.png` (31/40 lights mid-ignition on staggered sodium warm-up curve under amber-rose/cobalt twilight)
- **Additional Night Districts:**
  - **District 2 — Galtaji Temple & Bazaar Boulevard (20:30):** `research/qa/part2-w34/after/d2_galtaji_night_2030.png`
  - **District 3 — Civil Lines Heritage Avenue (21:00):** `research/qa/part2-w34/after/d3_civil_lines_night_2100.png`
  - **District 4 — Jal Mahal & Man Sagar Promenade (20:30):** `research/qa/part2-w34/after/d4_jal_mahal_night_2030.png`
- **`/objectlab` Smoke Check:**
  - `research/qa/part2-w34/after/objectlab_smoke.png` (6,039 objects / 33 categories, 0 console errors)

---

## 5. Verification Checklist

- [x] `npx tsc --noEmit` — PASS (0 errors)
- [x] `npm run build` — PASS (Next.js production build green, 5/5 routes)
- [x] Zero console errors & zero page errors across all 10 headless captures (game + `/objectlab`)
- [x] Zero AO quad artifacts around volumetric cones/halos (verified visually after `postfx.ts` GTAO exclusion)
- [x] Zero edits to `public/world/part2/z??/`; Part-2 loader contract (`docs/PART2-WORLD-SPEC.md` §9) intact
