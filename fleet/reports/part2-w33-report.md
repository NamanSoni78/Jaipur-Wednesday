# PART 2 — WORK ORDER 33 REPORT: SKY, SUN, MOON & STARS

**Track:** Polish Track — Celestial System (`part2-w33`)
**Branch:** `part2/w33`
**Status:** Verified (`npm run build` green; 14/14 headless captures verified; 0 console errors, 0 page errors across `/` and `/objectlab`)

---

## 1. Executive Summary

Work Order 33 replaces the legacy approximated sun arc and flat night dome with a physically grounded, Jaipur-specific celestial system (`26.9408°N, 75.8193°E`, IST) designed to match the `part1-w22-THEME.md` look bible while turning the night sky over the Aravalli wilderness into a showpiece:

1. **Jaipur Solar Ephemeris & Analemma (`src/engine/celestial.ts`):** Real Spencer/NOAA solar declination, Equation of Time, and IST longitude offset (`-26.72 min` from the `82.5°E` IST meridian) drive the sun's exact azimuth and elevation for any day of year (`dayOfYear`) and time of day (`timeOfDay`). Golden hour delivers a low warm Rajasthan sun, long architectural shadows, and rim-lit Aravalli dust haze.
2. **29.53-Day Lunar Cycle & Dim Blue-Grey Moonlight (`src/engine/celestial.ts`, `src/engine/sky.ts`, `src/engine/engine.ts`):** Real synodic lunar phase (`29.530588853` days), `5.145°` orbital inclination, procedural 3D FBM lunar maria + highland regolith with Lommel-Seeliger phase terminator and earthshine. Moonlight is strictly cool blue-grey (`#88a0c2`) and dim (`0.04` starlight floor up to `0.38` full-moon ceiling — never a second sun), with subtle moon shadows disabled below `10%` illumination.
3. **Real J2000 Instanced-Point Starfield & Milky Way (`src/engine/celestial.ts`, `src/engine/sky.ts`):** **6,340 stars rendered in a single `THREE.Points` draw call** with zero star textures — ~140 real J2000 bright stars (Orion, Ursa Major, Cassiopeia, Ursa Minor/Polaris, Canis Major/Sirius, Taurus/Pleiades, Gemini, Auriga, Leo, Cygnus, Lyra, Aquila, Scorpius, Pegasus, Andromeda, Perseus, Boötes, Virgo), 2,600 seeded field stars, and 3,600 Galactic-plane Milky Way micro-stars rotated every frame by Jaipur's exact USNO Local Sidereal Time (`LST`) 3×3 horizontal matrix. Paired with an analytical Galactic-plane Milky Way glow and Great Rift dust lane in the sky dome shader.
4. **Walled-City → Aravalli Light-Pollution Gradient:** Spatial Bortle-scale light-pollution model (`computeLightPollution(worldX, worldZ)`) transitions smoothly from Jaipur's Walled City (`LP = 0.935`, `limitingMag = 1.59`, warm sodium skyglow dome, zero star dome / zero Milky Way) to the dark Aravalli hills (`LP = 0.04`, `limitingMag = 6.10`, crisp constellations and Milky Way river).
5. **Unified Sky Dome & Animated Clouds (`src/engine/sky.ts`):** Elevation-driven Preetham/Hosek-style sky dome with calibrated exposure, horizon haze consistency across dawn/day/golden/dusk/night, and existing Three.js FBM clouds upgraded with wind animation and unified lighting from sun, moon, and directional city underglow.
6. **Atmosphere Events:** Three switchable Rajasthan sky modes — `clear` (default February crisp winter sky, DOY 46), `kite_festival` (Makar Sankranti January 14 deep cerulean sky, DOY 14), and `monsoon` (July slate-grey overcast cloud deck with attenuated diffuse sunlight, DOY 210) — accessible via URL query parameters (`?weather=clear|kite_festival|monsoon&doy=&lunar=&pitch=`) and `window.__jwSky`.

---

## 2. Files Changed (Surgical Scope)

| File | Type | Purpose |
| :--- | :--- | :--- |
| `src/engine/celestial.ts` | New | Jaipur solar ephemeris & analemma, 29.53-day lunar ephemeris, USNO GMST/LST equatorial-to-horizontal matrix, 6,340-star J2000 + Galactic buffer builder, Jaipur spatial light-pollution model |
| `src/engine/sky.ts` | Modified | Elevation-driven atmosphere (`clear`, `kite_festival`, `monsoon`), patched Three.js `Sky` dome shader (exposure, golden dust band, moon Rayleigh halo, directional Jaipur city glow, analytical Milky Way + Great Rift, animated light-obeying FBM clouds), procedural Moon mesh + halo, single-draw-call `THREE.Points` starfield shader |
| `src/engine/engine.ts` | Modified | Wires `sky.update(dt, camera)`, maps real solar elevation to `W14_LOOK_ANCHORS`, applies dim blue-grey moonlight & monsoon attenuation, parses optional `?weather=`, `?doy=`, `?lunar=`, `?pitch=` URL params, exposes `window.__jwSky` QA/control handle |
| `tools/qa_w33_sky.mjs` | New | Zero-dependency Node 22 CDP headless Chromium verification harness (polls HUD TRIS per BUG-0054, captures 14 sky states, verifies `/objectlab`, asserts 0 console/page errors) |
| `research/qa/part2-w33/*` | New | 14 Pass-2 PNG sky captures + `capture-stats.json` telemetry |
| `fleet/reports/part2-w33-report.md` | New | This report |

> **Contract Compliance:** Zero files modified in `public/world/part2/z??/`, `src/components/`, or the Part-2 loader contract (`SPEC §9`). All existing exports from `src/engine/sky.ts` (`LOOK_PRESETS`, `skySunDirection`, `dumpSkyAtmosphereTable`, etc.) remain intact.

---

## 3. Astronomical Verification (Jaipur `26.9408°N, 75.8193°E`)

### 3.1 Jaipur Solar Analemma (12:30 IST across the Year)

Sampled directly from the live engine via `computeJaipurAnalemma(12.5)` (`research/qa/part2-w33/capture-stats.json`):

| Date (Season / Event) | Day of Year | Declination | Equation of Time | Noon Azimuth | Noon Elevation |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Jan 14 (Makar Sankranti / Kite Festival) | 14 | `-21.44°` | `-8.28 min` | `178.44°` | `41.60°` |
| Feb 15 (Default Jaipur Winter) | 46 | `-12.95°` | `-14.25 min` | `175.84°` | `50.03°` |
| Mar 20 (Vernal Equinox) | 79 | `-0.45°` | `-8.16 min` | `177.35°` | `62.58°` |
| Jun 21 (Summer Solstice) | 172 | `+23.45°` | `-1.33 min` | `187.29°` | `86.48°` |
| Jul 29 (Peak Monsoon) | 210 | `+18.94°` | `-6.58 min` | `174.40°` | `81.96°` |
| Sep 23 (Autumnal Equinox) | 266 | `+0.24°` | `+7.65 min` | `186.06°` | `63.17°` |
| Dec 21 (Winter Solstice) | 355 | `-23.42°` | `+2.16 min` | `181.62°` | `39.62°` |

### 3.2 Constellation & Star Positions (Feb 15, Aravalli Wilderness)

Verified from live J2000 horizontal projections in `capture-stats.json`:

| Star | Constellation | Mag | 21:30 IST (Az / El) | 23:00 IST (Az / El) | Physical Check |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Polaris** | UMi | `+1.98` | `359.3° / +27.3°` | `359.2° / +27.0°` | Matches Jaipur latitude `26.94°N` (±0.7° polar offset) |
| **Betelgeuse** | Ori | `+0.42` | `214.0° / +67.0°` | `246.2° / +51.3°` | High in SSW winter sky, warm orange spectral tint |
| **Alnilam** | Ori | `+1.69` | `213.6° / +57.2°` | `240.4° / +42.3°` | Center of Orion's Belt, clearly visible in `08` |
| **Rigel** | Ori | `+0.13` | `215.4° / +48.5°` | `237.9° / +33.7°` | Blue-white supergiant below belt |
| **Sirius** | CMa | `-1.46` | `180.3° / +46.3°` | `209.4° / +41.1°` | Culminates due South at 21:30 IST |
| **Dubhe** | UMa | `+1.79` | `31.6° / +35.5°` | `26.8° / +45.5°` | Big Dipper climbing in NE |
| **Alioth** | UMa | `+1.77` | `36.8° / +21.0°` | `38.9° / +33.4°` | Big Dipper handle rising in NE |
| **Schedar** | Cas | `+2.24` | `323.7° / +21.5°` | `329.2° / +10.3°` | Cassiopeia W descending in NW |

---

## 4. Per-Hour & Atmosphere Sky Captures

All 14 captures were rendered live in headless Chromium against the full 30-zone Part-2 Jaipur build (`research/qa/part2-w33/`), polling HUD `TRIS` stability before each frame per `BUG-0054`.

| # | Capture | IST Time | Mode / DOY | Sun El / Az | Moon / Light | LP / Mag | Visual Notes |
| :-: | :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| 01 | `01_dawn_0715.png` | 07:15 | `clear` / 46 | `+1.51°` / `105.4°` | Sun `1.82` | `0.70 / 2.92` | Warm saffron-rose Rajasthan sunrise, crisp sun disc, clean horizon blend |
| 02 | `02_morning_0930.png` | 09:30 | `clear` / 46 | `+28.84°` / `124.6°` | Sun `2.60` | `0.70 / 2.92` | Bright morning blue dome, subtle cirrus wisps, warm desert horizon haze |
| 03 | `03_noon_1230.png` | 12:30 | `clear` / 46 | `+50.03°` / `175.8°` | Sun `2.70` | `0.70 / 2.92` | High winter sun, crisp blue zenith, natural Aravalli atmospheric perspective |
| 04 | `04_golden_1730.png` | 17:30 | `clear` / 46 | `+9.43°` / `250.3°` | Sun `2.88` | `0.70 / 2.47` | Low amber sun, rim-lit Aravalli dust band, long warm architectural shadows |
| 05 | `05_sunset_1815.png` | 18:15 | `clear` / 46 | `-0.15°` / `255.6°` | Sun `1.30` | `0.70 / 2.47` | Deep crimson-amber solar disc kissing the western ridge, indigo zenith |
| 06 | `06_bluehour_1845.png` | 18:45 | `clear` / 46 | `-6.67°` / `258.9°` | Sun `0.41` | `0.70 / 2.47` | Civil-to-nautical purple-indigo twilight, first magnitude stars emerging |
| 07 | `07_night_city_2200.png` | 22:00 | `clear` / 46 | `-49.82°` | Gibbous `92%` (`0.35`) | `0.94 / 1.59` | **Walled City:** warm muted amber city glow; only ~3 brightest stars visible; zero star dome / Milky Way |
| 08 | `08_night_aravalli_orion_mw.png` | 21:30 | `clear` / 46 | `-43.24°` | New/Crescent (`0.04`) | `0.04 / 6.10` | **Aravalli Wilderness:** Orion's Belt, Rigel, Betelgeuse, Sirius, and luminous Milky Way + Great Rift |
| 09 | `09_night_aravalli_north.png` | 23:00 | `clear` / 46 | `-62.46°` | Moon below (`0.04`) | `0.04 / 6.10` | Northern sky over Aravalli ridge: Polaris at `27.0°`, Ursa Major rising NE, Cassiopeia NW |
| 10 | `10_night_aravalli_cityglow.png` | 22:00 | `clear` / 46 | `-49.82°` | Moon below (`0.04`) | `0.04 / 6.10` | Looking SE (`155°`) from Aravalli toward Jaipur: vertical Milky Way band over silhouetted ridge |
| 11 | `11_moon_crescent_1930.png` | 19:30 | `clear` / 46 | `-16.57°` | Crescent `23%` (`0.12`) | `0.04 / 5.92` | Tropical-latitude tilted Waxing Crescent Moon with subtle earthshine and dim blue-grey glow |
| 11b | `11b_moon_gibbous_1930.png` | 19:30 | `clear` / 46 | `-16.57°` | Gibbous `92%` (`0.35`) | `0.04 / 5.42` | Waxing Gibbous Moon with procedural dark maria, terminator shading, and cool moonlight halo |
| 12 | `12_weather_kite_festival.png` | 11:00 | `kite_festival` / 14 | `+36.42°` / `152.2°` | Sun `2.65` | `0.70 / 2.92` | Makar Sankranti January 14: ultra-crisp deep cerulean sky, low dry winter turbidity |
| 13 | `13_weather_monsoon.png` | 15:00 | `monsoon` / 210 | `+55.41°` / `264.5°` | Sun `1.46` | `0.70 / 2.92` | July monsoon overcast: heavy animated slate-grey cloud deck, attenuated diffuse sunlight |

---

## 5. Iteration & Art-Director Polish Log

Between Pass 1 and Pass 2, all 14 frames were visually inspected and 6 art-director refinements were applied in `src/engine/sky.ts`:
1. **Aravalli Star & Milky Way Presence:** Boosted dark-sky starfield radiance and analytical Milky Way luminance + contrast so Orion, Sirius, and the Galactic dust rift read unmistakably in the Aravalli wilderness without looking artificial.
2. **Walled City Night Skyglow Calibration:** Tamed overly orange/bright city sodium skyglow to a realistic muted amber-indigo dome while preserving `limitingMag ≈ 1.59` star suppression.
3. **Golden-Hour Sun Halo Restraint:** Tightened solar Mie corona and reduced over-bright bloom bleed at `17:30` so the rim-lit dust band and Aravalli ridge hold crisp tonal separation.
4. **Below-Horizon Sunset Seam Fix:** Smoothed below-horizon sky-dome transition during sunrise (`07:15`) and sunset (`18:15`) to eliminate the sharp red band below `dir.y = 0`.
5. **Monsoon Cloud Hue Correction:** Desaturated blue-purple Rayleigh tint on overcast clouds to authentic slate-grey Rajasthan monsoon stratus.
6. **Kite-Festival Horizon Clarity:** Deepened Rayleigh blue and reduced lower-horizon turbidity haze for authentic January Makar Sankranti clarity.

---

## 6. Performance & QA Gate Results

- **Starfield Cost:** 6,340 stars in **1 draw call** (`THREE.Points`, static `BufferGeometry` with `position`, `aMag`, `aColor`, `aTwinkle`), **0 texture uploads** (pure analytical Airy-disc + halo GLSL shader).
- **Moon Cost:** 1 procedural low-poly sphere + 1 additive halo sprite, **0 texture uploads** (pure 3D FBM shader).
- **Milky Way & Clouds Cost:** Evaluated analytically inside the existing single sky-dome draw call.
- **Build Gate (`npm run build`):** PASS (TypeScript + Next.js 16 Turbopack, 5/5 pages compiled cleanly).
- **Runtime Gate (`tools/qa_w33_sky.mjs`):**
  - `/` across all 14 time/location/weather states: **0 console errors, 0 page errors**.
  - `/objectlab`: `hasCanvas: true`, **0 console errors, 0 page errors**.
