# P6W7 N10 · Ground Buildings and Lamp Pools with Stable Directional Lighting

**Branch**: `neon/n10-light` → **Base**: `plan6/w7` (pinned start `522b72841e5d2fe87a9031f606bce516aa618b35`, parent PR #132)
**Modified engine files** (strict exclusive scope):
- `src/engine/sky.ts`
- `src/engine/contact.ts`
- `src/engine/nightField.ts`
- `src/engine/nightLights.ts`

---

## 1. Root Causes Diagnosed (Code + Pass Profiler + 1280×800 Vision)

1. **Unshadowed far-range `sunNear` light leak & dual-pass shadow spike (`src/engine/sky.ts`)**:
   `setKeyRadiance()` split `sun.intensity = 0.78 * total` and `sunNear.intensity = 0.22 * total`. On `high`, `sunNear` covered only `nearBoxHalfM = 18 m`, so beyond ~22 m it leaked **22% unshadowed direct sunlight** into every 40–100 m shadow (`hawa_mahal`, `tonk_road`, `hillside`, `nahargarh`) while capping `sun` at `1536×1536` and rendering a second shadow geometry pass on every shadow refresh.
2. **Over-allocated shadow depth frustum & unquantized depth (`src/engine/sky.ts`)**:
   `sun` used `near = 30`, `far = 980 + lowSunStretch * 200` (**1141.55 m** depth span at golden hour) with unquantized light-space `rz`, reducing depth precision and letting tiny camera shifts perturb depth bias.
3. **Isotropic `Contact.district` on shadowless tiers (`src/engine/contact.ts`)**:
   `Contact.district` stamped a symmetric `blur = 1.18 m` skirt with zero sun-direction awareness, leaving 40–100 m `potato` buildings ungrounded.
4. **Night pool vertical bleed, dominant-height overwrite & plaza blowout (`src/engine/nightField.ts`, `src/engine/nightLights.ts`)**:
   - `poolAt()` had no lower vertical cutoff (allowing elevated fixtures to bleed onto lower decks/roads) and a wide `+3.5 m` upper ramp (lighting kiosk roofs/awnings).
   - `stamp()` overwrote stored height whenever `energy > 1 && height > data[i+3]`, so a weak distant elevated fixture overwrote a bright close streetlamp.
   - Dense multi-lamp plazas (`ramganj__corner`) clipped to a flat yellow puddle, and `nightLights.choose()` spent tight tier slots (`[1,1,0,0]` / `[2,1,1,0]`) on behind-camera lamps.

---

## 2. Architecture & Tradeoff Comparison (Exp A Rejected vs Exp B Selected)

- **Experiment A (Stabilized Dual-Cascade — REJECTED)**:
  Tightened depth frustum, quantized `rz`/`nrz`, rebalanced `setKeyRadiance` to `0.90/0.10`, added a 2-step directional `Contact.district` skirt, and added dominant-energy height + vertical cutoffs in `NightField`.
  *Why rejected* (frames archived in `research/qa/part6-w7/n10-light/frames/expA_rejected/`): `sunNear` still leaked 10% unshadowed direct sun beyond 22 m (`tonk_road__pier__high__golden`), kept `sun` at `1536×1536`, kept the 2nd shadow geometry pass, and slightly over-attenuated isolated streetlamp pools (`tonk_road__pier__high__night`).
- **Experiment B (Unified Single High-Precision Shadow Cascade + Tuned Directional Contact & Balanced Night Knee — SELECTED)**:
  - **`src/engine/sky.ts`**: On `low`/`high` (`size <= 2048`), unified directional lighting into a single full-budget `sun` cascade (`2048×2048` on `high`, `boxHalfM = 118 m` → `11.5 cm/texel`, `near = 60`, `far = 610 + lowSunStretch * 190`, `bias = -0.00014`, `normalBias = 0.020`, `radius = 1.15`, quantized `rz` to `2 * texel`), eliminating 100% of far-range `sunNear` light leak and removing the 2nd shadow pass on `low`/`high` without increasing shadow resolution or adding any render pass.
  - **`src/engine/contact.ts`**: Tightened sun-facing base seam (`0.62 m`, avoiding dark rings) and added a 3-step sun-away directional grounding skirt (up to `5.2 m` at golden hour, vanishing cleanly at night) that rebuilds only on tile change, 8 m camera step, or significant solar angle change. Preserves the `32 m` close receiver (`uFeet`, `uFootSpan = 32`) untouched.
  - **`src/engine/nightField.ts`**: Tracked per-texel dominant emitter energy (`peak` array) for stored height, restored isolated streetlamp warmth (`scale = 0.86`, `invH2 = 7.6`) with a soft shoulder above `135/255` (`0.58`) to keep dense plazas crisp, and added both upper (`-0.35..1.35 m`), lower (`-10.5..-5.8 m`), and roof-normal (`roofDamp = 0.26`) attenuation in `lightFieldGLSL`.
  - **`src/engine/nightLights.ts`**: Added camera-forward weighting in `choose()` (with existing `0.79` hysteresis and turn re-selection) while preserving all tier caps (`[1,1,0,0]` / `[2,1,1,0]` / `[3,1,1,1]`).

---

## 3. Pass Profiling & Performance Results

Measured via `tools/qa/v023/n10-light/profile_passes.mjs` and `verify_orbit_traverse_perf.mjs` (1280×800 headless Chromium + Mesa `llvmpipe`, identical production `next build` + `next start`):

| Scene | Tier | Baseline Steady (draws/tris) | Baseline Move Refresh | Final Steady (draws/tris) | Final Move Refresh | Move Refresh Delta |
|---|---|---:|---:|---:|---:|---:|
| `hillside_alley` | `high` | 30 / 50,034 | 45 / 233,920 | 30 / 50,034 | 38 / 193,320 | **-7 draws / -40,600 tris (-17.4%)** |
| `tonk_road_pier` | `high` | 52 / 259,908 | 62 / 383,012 | 52 / 259,908 | 58 / 360,350 | **-4 draws / -22,662 tris (-5.9%)** |
| `hillside_alley` | `potato` | 10 / 46,264 | 10 / 46,264 | 10 / 46,264 | 10 / 46,264 | **+0 draws / +0 tris (+0.0%)** |

- **5× repeated steady benchmark (Final)**: `hillside_alley_high` median `939 ms` [30–1196], `tonk_road_pier_high` median `3957 ms` [3555–4567], `hillside_alley_potato` median `405 ms` [391–455].
- **All 26 matched acceptance/control views**: `+0 draws`, `+0 triangles` steady delta (well within ≤+5% budget).
- **Unknowns recorded honestly**: Host VM is shared across parallel agents, so raw CPU wall-clock `ms/f` fluctuates with host load; draw/triangle counts and pass breakdowns are deterministic. Night transition first-frame spike (13–28 s in software Mesa) is driven by PMREM + shader/nightLights rebuild in `engine.ts` (outside N10 write scope).

---

## 4. Acceptance Summary (26 Matched Pairs in `ledger.jsonl`)

All 26 pairs (12 day/golden 40–100 m across `high` & `potato`, 6 night lamp pairs, 4 near-contact controls, 2 landmarks, 2 unoptimized holdouts) were quantitatively measured via `tools/qa/v023/n10-light/analyze_pairs.py` and visually verified at native 1280×800 (`research/qa/part6-w7/n10-light/frames/{base,final}/`):

- **12 Day/Golden 40–100 m Pairs (`high` + `potato`)**:
  - `hillside__saddle__high__golden`: shadowed slope base deepened `66.6 → 57.4` (-9.2 L, 0% light leak); `potato`: `98.2 → 95.0` with directional sun-away grounding skirt and clean sun-facing edges.
  - `north_lots__ridge__high__day`: mid-distance street shadow deepened `131.7 → 127.2`, contrast `+0.225 → +0.251` (+0.026).
  - `hawa_mahal__establishing__high__golden`: plaza shadow deepened `52.8 → 50.2`, contrast `+0.569 → +0.590` (+0.021).
- **6 Night Lamp Pairs**:
  - `ramganj__corner__high__night` & `potato__night`: pool-to-interpole contrast increased `+0.600 → +0.657` (`high`) and `+0.717 → +0.775` (`potato`) while removing flat-yellow plaza clipping (`170.0 → 161.4`).
  - `tonk_road__pier__high__night` & `hawa_mahal__establishing__high__night`: clean grounded streetlamp pools (`+1.253` and `+1.675` local contrast) with zero vertical deck/wall bleed.
- **4 Near-Contact Controls (2–5 m)**:
  - `tonk_road__contact_pier__high__golden` (`+0.576 → +0.581`), `jal_mahal__contact_wall__high__golden` (`+0.442 → +0.427`), `statue_circle__contact_plinth__high__golden` (`+0.791 → +0.795`), `ramganj__shop_ne__high__night` (`+0.268 → +0.376`, **+0.108**): all preserved cleanly with zero shadow acne or detachment.
- **Holdouts, Orbit & Traverse**:
  - Unoptimized holdout sites (`nahargarh__establishing`, `statue_circle__establishing`) showed crisp, leak-free golden-hour shadows; full page reload on `statue_circle` matched `35 draws / 77,060 tris` with 0 errors.
  - 5-angle Tonk Road pier orbit and 5+5 forward/reverse ridge traverse (`x=376..416`) verified clean continuous shadows with zero popping or shimmer.

---

## 5. Residual / Out-of-Scope Defects Noted Honestly

- Tiny dark pixel specks visible on steep grass slopes in `hillside__saddle` appear identically on shadowless `potato` and `high` (terrain/shader artifact outside N10's 4 files).
- `NightField` is a 1 m² height-tagged 2D irradiance texture; vertical walls directly adjacent to a fixture still receive a small horizontal `0.14` base term by design so lower plinths read in night scenes.
- First-frame night-transition latency in software Mesa is dominated by PMREM/shader compilation in `engine.ts` (outside N10 write scope).

---

## 6. Verification Gates

- `npx tsc --noEmit`: PASS
- `npm run build`: PASS
- `tools/qa/v021/*.test.mjs`: 15/15 PASS
- `tools/qa/v023/*.test.mjs`: 49/49 PASS
- `tools/qa/v023/n10-light/n10.test.mjs`: 5/5 PASS
- `git diff --check`: PASS
- Exclusive write boundary verified via `git diff --name-only 522b72841e5d2fe87a9031f606bce516aa618b35`.
