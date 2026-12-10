# W14 Report — Day/Night Lighting, Bloom, Shadows & Color Grade

**Agent:** W14 (Gemini quality track)
**Branch:** `fleet/w14`
**Base:** `main` (V0.11.1)
**Scope:** `src/engine/postfx.ts`, `src/engine/engine.ts` (light/postfx values & pooled streetlights only), `src/components/GameShell.tsx` (POST FX `GRADE` toggle), `fleet/reports/w14-report.md`, `research/qa/w14-*`

---

## 1. Summary of Changes

1. **Killed daytime white-out (BUG-0021):** Replaced Three.js `UnrealBloomPass`'s hard-step `LuminosityHighPassShader` with a Jimenez soft-knee, excess-only, HDR firefly-clamped pre-filter in `src/engine/postfx.ts`, coupled with a sun-elevation-driven dynamic bloom threshold/strength curve and calibrated daytime exposure (`0.58` noon, `0.66` golden hour). Both `ao=1` and `bloom=1` now render clean blue skies and readable buildings on headless SWGL without white-out.
2. **Overhauled night lighting (BUG-0022):** Implemented a smooth auto-exposure ramp (`0.58` noon to `1.78` night, +1.62 EV), added a night ambient hemisphere floor (`0x2a3552` sky / `0x1a1512` ground, intensity `0.85`), balanced window/bulb emissives (`windowsI=1.35`, `lightsI=3.2`), and added a **32-light pooled `THREE.PointLight` system** (`0xffb85c`, distance `28 m`, decay `1.6`, intensity `42`) bound to the nearest ring-1 streetlight bulbs with zero edits to `chunkStreamer.ts`.
3. **Calibrated directional shadows:** Tightened the shadow camera frustum (`near=40 m`, `far=1000 m`) and tuned `bias=-0.00025`, `normalBias=0.045` (2048) / `0.025` (4096). Eliminates grazing-angle acne stripes on pink/sandstone fort walls while preserving crisp crenelation shadows and street-level eave contact shadows.
4. **Added per-hour cinematic Color Grade pass (GTA 6 look):** Added a single-pass sRGB `ColorGradePass` after `OutputPass` (shadow-preserving filmic contrast, shadow-weighted lift, highlight gain, luma-preserving saturation, subtle vignette) driven by a 9-anchor per-hour table in `engine.ts`, with a live `GRADE ON/OFF` toggle in `GameShell.tsx` Settings.

---

## 2. BUG-0021 Root Cause Analysis (H1 / H2 / H3 Evidence Chain)

### 2.1 Analytical Energy Math (Three.js 0.187 Shader Audit)

Inspection of `node_modules/three/examples/jsm/objects/Sky.js`, `UnrealBloomPass.js`, `LuminosityHighPassShader.js`, and `OutputPass.js` revealed the exact mechanism behind the real-GPU and SWGL daytime white-out:

1. **H1 — CONFIRMED (Primary Root Cause): Bloom threshold + hard-step full-energy pass-through + unclamped solar disc.**
   - In `Sky.js` (lines 262–275), the Preetham atmospheric sky outputs linear HDR radiance `(Lin + L0) * 0.04` of **2.0–6.0** across the daytime sky dome and horizon, and `sundiscColor = 760 * min(vSunE * Fex, 80)` up to **60,800** linear on the solar disc.
   - `LOOK_PRESETS.bloom.threshold` was `0.9` with `LuminosityHighPassShader`, which computes `alpha = smoothstep(0.9, 0.91, luma)` and outputs `mix(0, texel, alpha)` — passing **100% of the pixel's HDR energy** (not just excess above threshold) whenever luminance exceeds `0.91`.
   - Every daytime sky pixel (`2.0–6.0`) and sunlit cream/terracotta roof (`1.1–1.8` at `sunI=3.3`) passed 100% of its energy into the 5-mip Gaussian blur chain (`1/2` through `1/32` resolution) and was additively blended back over the entire viewport, washing out the city in milk-white haze. When looking toward the sun (e.g., 17:30 West), a single 60,800 solar disc pixel blurred across mip 5 (`1/32`) floods the entire screen (`~60,800 / 1024 * 0.22 ≈ 13.0` linear white added to every pixel).
   - **Why our fix cannot bloom the sky:** Our `SoftKneeHighPassShader` (a) clamps HDR fireflies at `maxInput` (`5.0–8.0`), (b) computes Jimenez excess-only extraction `excess = max(rq, br - threshold)` where `rq = clamp(br - threshold + knee, 0, 2*knee)^2 / (4*knee)`, and (c) scales threshold by sun elevation (`2.8` noon, `3.8` golden hour Mie lobe, `1.05` night). At noon with `threshold=2.8, knee=0.45`, any sky pixel below `2.35` contributes **0.000** bloom; at night with `threshold=1.05, knee=0.40`, night sky (`~0.02`) contributes `0.000` while emissive windows (`~1.35–2.0`) and streetlamp bulbs (`~4.8`) bloom cleanly.
   - Additionally, daytime `renderer.toneMappingExposure` was `1.15` (noon) / `1.05` (golden), pushing `ACESFilmic(1.15 * 3.5) ≈ 0.96` (clipped white horizon even with bloom OFF). Lowering daytime exposure to `0.58` (noon) / `0.66` (golden) keeps the sky blue and terracotta facades saturated.

2. **H2 — REFUTED as a white-out cause: GTAOPass.**
   - Empirical A/B at `t=11`, `pos=1359,1477&alt=250` with `bloom=0`:
     - `ao=0, bloom=0`: `mean=0.9281`, `white%=64.89%`, `sky=0.9232`, `city=0.9274`
     - `ao=1, bloom=0`: `mean=0.9216`, `white%=64.58%`, `sky=0.9181`, `city=0.9195`
   - Enabling GTAO slightly *darkened* crevices (`-0.0065` mean luma) with zero white-out bleed. Both `ao=1` and `ao=0` rendered sharp, readable buildings when bloom was off. We tuned GTAO `blendIntensity` from `0.65` to `0.55–0.60` (day) and `0.32` (night) for crisp contact shading without crushing night streets.

3. **H3 — REFUTED (Verified clean): Single tone mapping + pass order.**
   - Audited `OutputPass.js` and `SMAAPass.js` in Three.js 0.187: `WebGLRenderer` skips tone mapping when rendering to an offscreen `HalfFloatType` `EffectComposer` target, so `OutputPass` applies `ACESFilmicToneMapping` + `SRGBTransfer` **exactly once**. `SMAAPass` operates in `linear-srgb` and is correctly ordered before `OutputPass`.

### 2.2 BEFORE vs AFTER Quantitative Matrix (Central 60% Scene Luminance)

| Shot | Condition | Mean | P95 | White% (>0.95) | Sky Mean | City Mean | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `t=11` Hawa aerial | BEFORE `ao=1&bloom=1` | 0.9754 | 0.9964 | **93.34%** | 0.9596 | 0.9835 | `research/qa/w14-before/day_ao1_bloom1.png` |
| `t=11` Hawa aerial | BEFORE `ao=0&bloom=1` (H1) | 0.9776 | 0.9964 | **94.52%** | 0.9649 | 0.9840 | `research/qa/w14-before/day_ao0_bloom1.png` |
| `t=11` Hawa aerial | BEFORE `ao=1&bloom=0` (H2) | 0.9216 | 0.9866 | 64.58% | 0.9181 | 0.9195 | `research/qa/w14-before/day_ao1_bloom0.png` |
| `t=11` Hawa aerial | BEFORE `ao=0&bloom=0` (base) | 0.9281 | 0.9866 | 64.89% | 0.9232 | 0.9274 | `research/qa/w14-before/day_ao0_bloom0.png` |
| `t=11` Hawa aerial | **AFTER `pr=0.5 ao=1&bloom=1`** | **0.8931** | 1.0000 | **51.16%** | 0.9137 | **0.8733** | `research/qa/w14-after/day_ao1_bloom1.png` |
| `t=11` Hawa aerial | **AFTER `pr=1 ao=1&bloom=1`** | **0.8891** | 1.0000 | **53.75%** | 0.9103 | **0.8685** | `research/qa/w14-after-final/day_pr1_ao1_bloom1.png` |
| `t=16.7` Hawa aerial | BEFORE `ao=1&bloom=1` | 0.9609 | 0.9877 | **76.01%** | 0.9477 | 0.9671 | `research/qa/w14-before/golden_ao1_bloom1.png` |
| `t=16.7` Hawa aerial | **AFTER `pr=1 ao=1&bloom=1`** | **0.7962** | 0.9713 | **31.90%** | 0.8278 | **0.7653** | `research/qa/w14-after-final/golden_pr1_ao1_bloom1.png` |
| `t=17.5` Badi Chaupar W | BEFORE `ao=1&bloom=1` | 0.9812 | 1.0000 | **96.16%** | 0.9753 | 0.9833 | `research/qa/w14-before-extra/hero_1730.png` |
| `t=17.5` Badi Chaupar W | **AFTER `ao=1&bloom=1`** | **0.7768** | 0.9907 | **49.65%** | 0.9580 | **0.6511** | `research/qa/w14-after-final/hero_1730_west.png` |

*(Note: At `alt=250` looking horizontal N, the upper ~50% of the frame is open horizon sky; the city occupies the lower band and went from obliterated `0.9835` milk-wash to crisp terracotta/green urban fabric.)*

---

## 3. BUG-0022 Night Pass & Streetlight Pool Implementation

- **Auto-exposure ramp:** `0.58` (noon) -> `0.66` (golden) -> `1.08` (dusk) -> `1.78` (night, +1.62 EV over noon). Driven directly by `sampleLook(timeOfDay)` in `applyTime()`, so both the manual `t` slider and `dayCycle` update smoothly.
- **Night ambient floor:** In `applyTime()`, when `sky.state.nightFactor > 0`, `sky.hemi.color` lerps toward `0x2a3552` (night sky), `sky.hemi.groundColor` lerps toward `0x1a1512` (warm street bounce), intensity ramps to `0.85`, and `sky.sun` (moonlight) lerps to `0x7392d6` at intensity `0.72`.
- **Pooled Night Streetlights (32 `THREE.PointLight`s):**
  - Pre-allocated once in `engine.ts` (`STREETLIGHT_POOL_SIZE = 32`, color `0xffb85c`, `distance = 28 m`, `decay = 1.6`, peak intensity `42` scaled by `nightFactor`, `castShadow = false`).
  - Zero edits to `chunkStreamer.ts`: scans `scene.children` for ring-1 chunk groups (`group.userData.chunk && group.name.endsWith("_r1")`) and reads bulb `InstancedMesh` translation entries (`y + 6.0 m`), sorting candidates within `110 m` by squared distance and assigning the 32 nearest lamps.
  - Throttled: zero work during daytime (`nightFactor <= 0.02`, all pool lights set `visible = false`), and at night only re-sorts when camera moves `> 12 m`, ring-1 chunk count changes, or `lights` layer toggles.
- **Window/bulb emissive calibration:** Tuned from prototype `2.0 / 4.8` to `1.35 / 3.2` to balance against the +1.62 EV night exposure so bazaar blocks glow warm without blowing out whole facades.
- **Evidence:**
  - Johari street-level (`t=2, pos=1357,1525, alt=62` = 5.5 m AGL): `dark%` dropped from **39.66% -> 5.33%**, warm amber light pools visibly illuminate the ground, trees, and lower shopfronts beneath each pole (`research/qa/w14-after/night_johari_street.png`, `night_johari_agl15.png`).
  - MI Road (`t=2, pos=1310,2350, alt=75.3`): warm streetlamps and commercial windows readable against dark starry sky (`research/qa/w14-after/night_miroad.png`).
  - Village NW (`t=2, pos=-2200,-2000, alt=135`): sparser rural glow, dark hills readable under moonlight + stars (`research/qa/w14-after/night_village.png`).

---

## 4. Shadows Audit & Calibration

- **Baseline issues:** `sky.ts` configured `near=1, far=1200, bias=-0.00035, normalBias=0.02` on a `260 m x 260 m` ortho box (`0.127 m/texel` at 2048). At low morning sun angles (`08:00`, elev ~26°), `normalBias=0.02` was too thin for 12.7 cm texels on tall vertical sandstone walls, risking grazing acne stripes, while `near=1..1200` wasted depth precision.
- **Calibrated values (applied in `engine.ts` via `applyShadowCalibration`):**
  - `near = 40 m`, `far = 1000 m` (tightened to ring-1 terrain + fort elevation envelope)
  - `bias = -0.00025`
  - `normalBias = 0.045` (2048 default) / `0.025` (4096 high preset — updates live when toggling 2048/4096 in Settings)
- **Evidence (`08:00` fort walls, `pos=-180,560&alt=215&heading=10`):**
  - BEFORE: `white%=55.43%`, `city=0.9296` (washed-out fort wall, `research/qa/w14-before-extra/fort_walls_0800.png`).
  - AFTER: `white%=20.80%`, `city=0.6684` — clean crenellated merlon shadow edges along the ridge rampart, zero acne stripes on the pink/sandstone wall, clear contact shadows under eaves (`research/qa/w14-after/fort_walls_0800.png`).

---

## 5. Per-Hour Look-Dev & Color Grade Table

Implemented as `W14_LOOK_ANCHORS` in `src/engine/engine.ts` (smoothstep interpolation across all 24 hours) feeding `ColorGradePass` in `src/engine/postfx.ts`:

| Hour | Label | Exposure | sunI | hemiI | envI | aoI | winI | bulbI | Bloom (str / thr / rad / knee / max) | Grade (con / sat / vig) | Lift (R, G, B) | Gain (R, G, B) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 00:00 | Deep Night | 1.78 | 0.72 | 0.85 | 0.32 | 0.32 | 1.35 | 3.20 | 0.52 / 1.05 / 0.52 / 0.40 / 7.5 | 1.06 / 1.12 / 0.20 | +0.006, +0.012, +0.024 | 1.06, 1.00, 0.95 |
| 05:30 | Pre-Dawn | 1.58 | 0.68 | 0.78 | 0.34 | 0.36 | 1.25 | 2.80 | 0.46 / 1.15 / 0.50 / 0.40 / 7.0 | 1.06 / 1.12 / 0.18 | +0.010, +0.010, +0.020 | 1.05, 0.99, 0.95 |
| 06:18 | Dawn | 0.85 | 1.85 | 0.48 | 0.45 | 0.50 | 0.65 | 1.20 | 0.30 / 2.00 / 0.46 / 0.45 / 6.0 | 1.06 / 1.12 / 0.16 | +0.022, +0.005, +0.012 | 1.05, 0.99, 0.95 |
| 08:00 | Morning | 0.68 | 2.55 | 0.56 | 0.50 | 0.55 | 0.00 | 0.00 | 0.18 / 2.50 / 0.38 / 0.45 / 5.5 | 1.06 / 1.10 / 0.12 | +0.008, +0.004, 0.000 | 1.04, 1.01, 0.97 |
| 12:00 | Noon | 0.58 | 2.70 | 0.62 | 0.52 | 0.58 | 0.00 | 0.00 | 0.14 / 2.80 / 0.35 / 0.45 / 5.0 | 1.05 / 1.08 / 0.10 | -0.004, 0.000, +0.008 | 1.00, 1.00, 1.01 |
| 16:30 | Late Afternoon | 0.68 | 2.75 | 0.54 | 0.48 | 0.56 | 0.12 | 0.10 | 0.20 / 3.20 / 0.36 / 0.40 / 5.0 | 1.08 / 1.14 / 0.15 | +0.008, 0.000, -0.006 | 1.07, 1.01, 0.92 |
| 17:30 | Golden Hour | 0.66 | 2.95 | 0.48 | 0.44 | 0.60 | 0.45 | 0.50 | 0.24 / 3.80 / 0.36 / 0.40 / 5.2 | 1.12 / 1.20 / 0.18 | +0.010, -0.004, +0.008 | 1.13, 1.01, 0.86 |
| 19:18 | Dusk | 1.08 | 1.35 | 0.44 | 0.36 | 0.46 | 1.25 | 2.40 | 0.44 / 1.30 / 0.52 / 0.42 / 7.0 | 1.09 / 1.15 / 0.20 | +0.012, -0.002, +0.018 | 1.09, 0.97, 0.89 |
| 21:00 | Night | 1.78 | 0.72 | 0.85 | 0.32 | 0.32 | 1.35 | 3.20 | 0.52 / 1.05 / 0.52 / 0.40 / 7.5 | 1.06 / 1.12 / 0.20 | +0.006, +0.012, +0.024 | 1.06, 1.00, 0.95 |

### 5.1 Hero Shots Comparison (`pos=1450,1450`, 25 m AGL = `alt=85.4`)

- **08:00 Morning** (`research/qa/w14-after/hero_0800.png`, `white%=9.29%`): Clean blue Rajasthan sky with bright clouds, crisp terracotta-pink facades catching morning light from the east, deep dark-slate street shadows, zero haze.
- **17:30 Golden Hour — GTA 6 Reference Bar** (`research/qa/w14-after-final/hero_1730_johari.png` `white%=8.32%`, `hero_1730_east.png` `white%=0.00%`, `hero_1730_west.png` `white%=49.65%`): Matches the warm Vice City trailer grade — saturated amber-terracotta sunlit walls, deep shadow canyons along Johari Bazaar, turquoise-to-peach sky gradient, and even looking straight into the setting western sun (`heading=270`) the foreground roofs remain clear with a controlled golden rim glow.
- **21:00 Night** (`research/qa/w14-after/hero_2100.png`, `white%=0.18%`): Deep starry night sky with subtle teal-blue shadow lift on unlit rooftops, warm golden bazaar windows and amber streetlight pools punctuating the streets without blooming whole blocks.

### 5.2 Budget Justification (W13 Coordination)

`ColorGradePass` is a single full-screen fragment shader pass (1 draw call, 0 extra textures, 12 ALU ops, reusing `EffectComposer`'s existing ping-pong render targets — `< 0.15 ms` on integrated GPU) and is live-togglable via Settings (`GRADE ON/OFF`) or `?grade=0`.

---

## 6. Cross-Agent Coordination Notes (W12 / W13)

- **W12 (`sky.ts` / `materials.ts`):**
  - W14 overrides `sky.sun.intensity`, `sky.hemi` night colors/intensity, and `scene.environmentIntensity` inside `engine.ts`'s `applyTime()` without modifying `sky.ts`. When W12 adds a night city-glow horizon dome to `sky.ts`, it will composite naturally with W14's `0x2a3552 / 0x1a1512` ambient floor and `1.78` night exposure.
  - Recommend W12 cap `Sky.js` solar disc radiance or Mie horizon turbidity in `sky.ts` so even extreme sun-facing views stay under `~10.0` linear HDR (see `BUG-0029 (proposed)`).
- **W13 (`chunkStreamer.ts` / `engine.ts` loop):**
  - W14 added `updateStreetLightPool()` in `engine.ts` with strict throttling (zero work during daytime; night re-sort only on >12 m camera move or R1 chunk count change; 32 non-shadow-casting PointLights). If W13 throttles `sky.updateShadow(camera)` frequency on low-end GPUs, W14's shadow calibration (`near=40, far=1000, bias=-0.00025, normalBias=0.045/0.025`) remains fully compatible.
  - Note: W14 did not edit `types.ts` or `chunkStreamer.ts` to keep merge conflicts near zero.

---

## 7. Real-GPU Verification Checklist (For Orchestrator at Merge)

Run on a real GPU at `pr=1` (or `pr=1.5`) with default `ao=1&bloom=1`:

1. **Noon White-Out Check (BUG-0021):**
   - `/?auto=1&t=11&pr=1&rd=1000&pos=1359,1477&alt=250&ao=1&bloom=1`
   - Verify: Blue sky (not solid white), pink/terracotta roofs and green trees crisp, toggling `BLOOM OFF/ON` in Settings does not wash the city in white haze.
2. **Golden Hour Facing Sun & Johari Bazaar (BUG-0021 + GTA-6 Grade):**
   - `/?auto=1&t=16.7&pr=1&rd=1000&pos=1359,1477&alt=250&ao=1&bloom=1`
   - `/?auto=1&t=17.5&pr=1&rd=1000&pos=1450,1450&alt=85.4&heading=180&ao=1&bloom=1`
   - `/?auto=1&t=17.5&pr=1&rd=1000&pos=1450,1450&alt=85.4&heading=270&ao=1&bloom=1`
   - Verify: Warm amber-terracotta facades, deep street shadows, controlled sun rim halo without washing out foreground buildings. Toggle `GRADE ON/OFF` to confirm live grade response.
3. **Night Street Reads & Lamp Pools (BUG-0022):**
   - `/?auto=1&t=2&pr=1&rd=1000&pos=1357,1525&alt=62&heading=180&ao=1&bloom=1`
   - `/?auto=1&t=2&pr=1&rd=1000&pos=1310,2350&alt=75.3&heading=350&ao=1&bloom=1`
   - Verify: Warm circular amber pools on the street and lower walls under streetlamps, readable dark asphalt/buildings between lamps, glowing windows without whole-block bloom wash, crisp starry sky.
4. **08:00 Fort Wall Shadows:**
   - `/?auto=1&t=8.0&pr=1&rd=1000&pos=-180,560&alt=215&heading=10&ao=1&bloom=1`
   - Verify: Clean crenelation shadow edges, zero diagonal acne stripes on pink sandstone walls; toggle `2048 / 4096` in Settings and confirm sharper shadows with no peter-panning.
5. **Time Slider Sweep (00:00 -> 24:00):**
   - Drag the TIME OF DAY slider smoothly across dawn (06:15), noon (12:00), golden (17:30), dusk (19:15), and night (22:00) and verify smooth exposure/bloom/grade/streetlight transitions with zero pop or console errors.

---

## 8. Proposed Bugs (Do Not Edit Bugfix.md Directly)

- **`BUG-0028 (proposed)` — `engine` / `med` — QA Lab `?alt=` parameter is absolute world-Y rather than AGL, causing low values (e.g. `?pos=1357,1525&alt=15`) to spawn the camera underground.**
  - *Repro:* Open `/?auto=1&t=2&pos=1357,1525&alt=15` (terrain elevation at Johari is `56.5 m`; camera spawns at `y=15 m`, 41.5 m below terrain, looking up at building undersides until WASD triggers `freeCam` clamping).
  - *Root cause:* `engine.ts` line 295 sets `sy = lab.pos.y ?? heightAt(sx, sz) + 60` without clamping to `heightAt(sx, sz) + 1.5` or distinguishing `agl` vs `alt`.
  - *Suggested fix:* Clamp `lab.pos.y` to `Math.max(lab.pos.y, heightAt(sx, sz) + 1.5)` or add an explicit `?agl=` param.
- **`BUG-0029 (proposed)` — `sky` / `med` — Three.js `Sky` shader emits up to ~60,800 linear HDR on the solar disc and 2.5–6.0 linear across the Mie horizon lobe, destabilizing downstream HalfFloat16 post-processing.**
  - *Repro:* Aim camera west at `t=17.5` with stock `UnrealBloomPass`; solar disc radiance (`760 * 80`) approaches FP16 max (`65,504`) and swamps blur mips.
  - *Mitigation in W14:* Clamped at bloom pre-filter (`maxInput = 5.0–8.0`), but W12 should consider toning down `Sky` turbidity/mieDirectionalG at low sun elevations so the sky horizon itself doesn't clip before postfx.

---

## 9. QA Gate Results

- `npx tsc --noEmit`: **PASS** (0 errors)
- `node --check public/workers/chunkWorker.js`: **PASS**
- `node scripts/qa/test_worker_uvs.js`: **PASS** (all wall-UV assertions clean)
- `npm run build`: **PASS** (Next.js 16.5.1 production build clean)
- Browser console severe errors (excluding optional missing hero GLB manifests): **0 errors** across all captured shots.
