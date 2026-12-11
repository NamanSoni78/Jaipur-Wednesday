# PART 2 — WORK ORDER 33 REPORT: SKY, SUN, MOON & STARS

**Track:** Polish Track — Celestial System (`part2-w33`)
**Branch:** `part2/w33` (PR #74 — unmerged)
**Status:** Verified (`npm run build` green; 4 visual art-direction passes; 14/14 Pass-4 captures verified; 0 console errors, 0 page errors across `/` and `/objectlab`)

---

## 1. Executive Summary

Work Order 33 replaces the legacy Preetham sky approximation and flat night dome with a physically grounded, art-directed GTA-6-grade celestial and atmospheric system calibrated to **Jaipur (`26.9408°N, 75.8193°E`, IST)**:

1. **Ozone-Aware Atmospheric Sky & Jaipur Solar Analemma (`src/engine/celestial.ts`, `src/engine/sky.ts`):**
   - Real Spencer/NOAA solar declination, Equation of Time, and IST longitude offset (`-26.72 min` from `82.5°E`) compute exact Jaipur solar paths for every day of the year (`39.62°` winter solstice noon → `86.48°` summer solstice noon).
   - Replaced raw 1999 Preetham low-sun artifacts (olive-green twilight banding & 40%-screen golden-hour blowout) with an **Ozone-aware multi-scattering sky shader** featuring stratospheric Chappuis-band twilight hues (deep cobalt/indigo zenith → lavender-violet → rose-coral → molten gold), an antisolar **Belt of Venus**, rim-lit Aravalli golden dust haze, a crisp **limb-darkened solar disc** with dual-lobe Mie corona, and seamless horizon-to-fog coupling (`uHorizonFogColor`).
2. **3D Volumetric Ray-Marched Cumulus & High-Altitude Cirrus Clouds (`src/engine/sky.ts`):**
   - Rendered inside the single sky-dome pass (**0 extra draw calls**) on a curved Earth atmosphere shell (`1.75–3.45 km` cumulus slab + `8.5 km` wind-sheared cirrus layer).
   - **8-step volumetric ray-march with 3-step sun-direction optical-depth shadow marching**, Perlin-Worley cauliflower cumulus sculpting, Beer-Lambert transmittance, Powder-Sugar multi-scattering, dual-lobe Henyey-Greenstein silver/gold forward-scatter rims, blazing coral-gold sunset underlighting, cool silver-blue moonlight rims, and warm Jaipur sodium city underglow at night.
3. **Telescope-Grade Procedural 29.53-Day Moon & Dim Blue-Grey Moonlight (`src/engine/celestial.ts`, `src/engine/sky.ts`, `src/engine/engine.ts`):**
   - Real synodic phase (`29.530588853` days) and `5.145°` orbital inclination with **analytic finite-difference Voronoi crater normal mapping** (crisp grazing-angle crater shadows along the terminator), high-contrast basaltic Lunar Maria basins, bright Tycho-style ejecta rays, Lommel-Seeliger regolith BRDF, cool earthshine, and a warm-inner / cool-blue-outer ice-crystal lunar aureole.
   - Moonlight is strictly cool blue-grey (`#88a0c2`) and dim (`0.04` starlight floor up to `0.38` full-moon ceiling — never a second sun), with subtle shadows disabled below `10%` illumination.
4. **11,440 Diamond-Pinpoint J2000 Stars, Organic Milky Way, Airglow & Shooting Stars (`src/engine/celestial.ts`, `src/engine/sky.ts`):**
   - **11,440 instanced stars in 1 `THREE.Points` draw call** (**0 textures**): ~140 exact J2000 bright stars (Orion, Ursa Major, Cassiopeia, Polaris at `26.94°N`, Sirius, Aldebaran, Capella, Vega, Arcturus, Antares, etc.), 4,500 field stars, and 6,800 Galactic-plane micro-stars rotated by Jaipur's exact USNO Local Sidereal Time 3×3 matrix.
   - Razor-sharp Airy-disc pinpoint cores (`exp(-r2 * 34.0)`) with vivid blackbody colors and **delicate 4-point optical diffraction spikes** exclusively on 1st-magnitude jewels (no blurry cotton balls).
   - **5-octave domain-warped organic Milky Way** star-clouds (warm amber-gold Galactic Core toward Sagittarius/Scorpius, sapphire-silver outer arm toward Orion/Perseus, dark filamentary Great Rift dust lane, subtle rose H-II knots), subtle **Aravalli oxygen green-teal airglow**, and periodic **shooting star / meteor streaks** in dark skies.
5. **Walled-City → Aravalli Light-Pollution Gradient:**
   - Spatial Bortle model (`computeLightPollution(worldX, worldZ)`) transitions smoothly from Jaipur's Walled City (`LP = 0.935`, `limitingMag = 1.59`, warm amber-terracotta cloud underglow, zero star dome / zero Milky Way) to the dark Aravalli wilderness (`LP = 0.04`, `limitingMag = 6.10`).
6. **Atmosphere Events:**
   - Switchable via `?weather=clear|kite_festival|monsoon&doy=&lunar=&pitch=` or `window.__jwSky`:
     - `clear` (DOY 46, Feb 15): Default crisp Rajasthan winter-spring sky with sculpted fair-weather cumulus and high cirrus.
     - `kite_festival` (DOY 14, Jan 14 Makar Sankranti): Deep jewel-like cobalt-cerulean winter sky with sparse, wispy high cirrus and ultra-clear horizon.
     - `monsoon` (DOY 210, Jul 29): Towering brooding gunmetal-indigo cumulonimbus storm ceiling with silver-lit cloud breaks and humid monsoon mist.

---

## 2. Files Changed (Surgical Scope)

| File | Type | Purpose |
| :--- | :--- | :--- |
| `src/engine/celestial.ts` | New | Jaipur solar ephemeris & analemma, 29.53-day lunar ephemeris, USNO GMST/LST equatorial-to-horizontal matrix, 11,440-star J2000 + Galactic buffer builder, Jaipur spatial light-pollution model |
| `src/engine/sky.ts` | Modified | Ozone-aware physical sky shader, 3D volumetric ray-marched cumulus + high cirrus, organic domain-warped Milky Way + Great Rift + airglow + meteors, crater-normal-mapped Moon + ice-crystal aureole, 11,440-star diamond-pinpoint `THREE.Points` shader |
| `src/engine/engine.ts` | Modified | Wires `sky.update(dt, camera)`, maps real solar elevation to `W14_LOOK_ANCHORS`, applies dim blue-grey moonlight & monsoon attenuation, parses optional `?weather=`, `?doy=`, `?lunar=`, `?pitch=` URL params, exposes `window.__jwSky` |
| `tools/qa_w33_sky.mjs` | New | Zero-dependency Node 22 CDP headless Chromium verification harness (polls HUD TRIS per BUG-0054, captures 14 sky states, verifies `/objectlab`, asserts 0 console/page errors) |
| `research/qa/part2-w33/*` | New | 14 Pass-4 PNG sky captures + `capture-stats.json` telemetry |
| `fleet/reports/part2-w33-report.md` | New | This report |

> **Contract Compliance:** Zero files modified in `public/world/part2/z??/`, `src/components/`, `package-lock.json`, or the Part-2 loader contract (`SPEC §9`). All existing exports from `src/engine/sky.ts` remain intact.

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

| Star | Constellation | Mag | 21:30 IST (Az / El) | 23:00 IST (Az / El) | Physical Check |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Polaris** | UMi | `+1.98` | `359.3° / +27.3°` | `359.2° / +27.0°` | Matches Jaipur latitude `26.94°N` (±0.7° polar offset) |
| **Betelgeuse** | Ori | `+0.42` | `214.0° / +67.0°` | `246.2° / +51.3°` | High in SSW winter sky, warm ember-orange tint |
| **Alnilam** | Ori | `+1.69` | `213.6° / +57.2°` | `240.4° / +42.3°` | Center of Orion's Belt, clearly readable in `08` |
| **Rigel** | Ori | `+0.13` | `215.4° / +48.5°` | `237.9° / +33.7°` | Sapphire-blue supergiant with subtle diffraction spikes |
| **Sirius** | CMa | `-1.46` | `180.3° / +46.3°` | `209.4° / +41.1°` | Culminates due South at 21:30 IST |
| **Dubhe** | UMa | `+1.79` | `31.6° / +35.5°` | `26.8° / +45.5°` | Big Dipper climbing in NE |
| **Alioth** | UMa | `+1.77` | `36.8° / +21.0°` | `38.9° / +33.4°` | Big Dipper handle rising in NE |
| **Schedar** | Cas | `+2.24` | `323.7° / +21.5°` | `329.2° / +10.3°` | Cassiopeia W descending in NW |

---

## 4. Per-Hour & Atmosphere Sky Captures (Pass 4 Final)

All 14 captures were rendered live in headless Chromium against the full 30-zone Part-2 Jaipur build (`research/qa/part2-w33/`), polling HUD `TRIS` stability before each frame per `BUG-0054`.

| # | Capture | IST Time | Mode / DOY | Sun El / Az | Moon / Light | LP / Mag | Visual Notes |
| :-: | :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| 01 | `01_dawn_0715.png` | 07:15 | `clear` / 46 | `+1.51°` / `105.4°` | Sun `1.82` | `0.70 / 2.92` | Luminous rose-apricot sunrise, backlit volumetric clouds, crisp limb-darkened sun disc |
| 02 | `02_morning_0930.png` | 09:30 | `clear` / 46 | `+28.84°` / `124.6°` | Sun `2.60` | `0.70 / 2.92` | Deep morning azure sky, sculpted sunlit cumulus with cool blue-grey undersides |
| 03 | `03_noon_1230.png` | 12:30 | `clear` / 46 | `+50.03°` / `175.8°` | Sun `2.70` | `0.70 / 2.92` | Rich cobalt midday dome, silky zero-grain volumetric cumulus & high cirrus wisps |
| 04 | `04_golden_1730.png` | 17:30 | `clear` / 46 | `+9.43°` / `250.3°` | Sun `2.88` | `0.70 / 2.47` | Blazing molten-gold clouds, crisp golden solar disc (zero blowout), rim-lit Aravalli dust |
| 05 | `05_sunset_1815.png` | 18:15 | `clear` / 46 | `-0.15°` / `255.6°` | Sun `1.30` | `0.70 / 2.47` | Ozone lavender-violet zenith → coral-vermilion backlit clouds (zero olive-green shift) |
| 06 | `06_bluehour_1845.png` | 18:45 | `clear` / 46 | `-6.67°` / `258.9°` | Sun `0.41` | `0.70 / 2.47` | Electric indigo-violet twilight with glowing magenta-rose high cirrus & silhouetted cumulus |
| 07 | `07_night_city_2200.png` | 22:00 | `clear` / 46 | `-49.82°` | Gibbous `92%` (`0.35`) | `0.94 / 1.59` | **Walled City:** warm sodium-amber cloud underglow, smoky midnight zenith, zero star dome/Milky Way |
| 08 | `08_night_aravalli_orion_mw.png` | 21:30 | `clear` / 46 | `-43.24°` | New/Crescent (`0.04`) | `0.04 / 6.10` | **Aravalli Wilderness:** sparkling diamond-pinpoint Orion + Sirius + organic Milky Way & Great Rift |
| 09 | `09_night_aravalli_north.png` | 23:00 | `clear` / 46 | `-62.46°` | Moon below (`0.04`) | `0.04 / 6.10` | Northern sky over Aravalli ridge: Polaris at `27.0°`, Ursa Major NE, Cassiopeia NW, dark-sky airglow |
| 10 | `10_night_aravalli_cityglow.png` | 22:00 | `clear` / 46 | `-49.82°` | Moon below (`0.04`) | `0.04 / 6.10` | Looking SE (`155°`) from Aravalli: towering Milky Way + dark Great Rift lane over silhouetted ridge |
| 11 | `11_moon_crescent_1930.png` | 19:30 | `clear` / 46 | `-16.57°` | Crescent `23%` (`0.12`) | `0.04 / 5.92` | Tropical-latitude tilted Waxing Crescent with crisp cratered terminator relief & subtle earthshine |
| 11b | `11b_moon_gibbous_1930.png` | 19:30 | `clear` / 46 | `-16.57°` | Gibbous `92%` (`0.35`) | `0.04 / 5.42` | Telescope-grade Waxing Gibbous Moon: high-contrast dark Maria, cratered limb, cool moonlight halo |
| 12 | `12_weather_kite_festival.png` | 11:00 | `kite_festival` / 14 | `+36.42°` / `152.2°` | Sun `2.65` | `0.70 / 2.92` | Makar Sankranti Jan 14: deep jewel cerulean winter sky, sparse wispy cirrus, ultra-clear horizon |
| 13 | `13_weather_monsoon.png` | 15:00 | `monsoon` / 210 | `+55.41°` / `264.5°` | Sun `1.40` | `0.70 / 2.92` | July monsoon storm: brooding gunmetal-indigo volumetric cloud deck with silver sunlit breaks |

---

## 5. Multi-Pass Art-Direction Iteration Log

- **Pass 1 → Pass 2:** Fixed initial Preetham exposure, night skyglow balance, and dark-sky star visibility.
- **Pass 2 → Pass 3 (GTA-6 Architecture Overhaul):** Replaced raw 1999 Preetham shader artifacts with Ozone-aware multi-scattering sky + Belt of Venus, 3D curved-shell volumetric ray-marched cumulus + wind-sheared cirrus, 5-octave domain-warped Milky Way + Great Rift + airglow + shooting stars, crater-normal-mapped Moon with Tycho rays, and 11,440 diamond-pinpoint stars with 4-point diffraction spikes on 1st-magnitude jewels.
- **Pass 3 → Pass 4 (Final Polish):** Eliminated SMAA cloud-edge stipple grain via deterministic centered ray-march midpoint (`8×3` silky steps), deepened lunar Maria contrast to prevent ACES clipping on the gibbous moon, boosted 2nd–5th magnitude constellation & Galactic diamond-dust sparkle, and carved dramatic silver breaks into the monsoon storm ceiling.

---

## 6. Performance & QA Gate Results

- **Starfield Cost:** 11,440 stars in **1 draw call** (`THREE.Points`, static `BufferGeometry`), **0 texture uploads**.
- **Moon Cost:** 1 procedural sphere + 1 additive aureole plane, **0 texture uploads**.
- **Sky, Volumetric Clouds, Milky Way & Meteors:** Evaluated inside the existing single sky-dome draw call (**0 extra draw calls**, **0 texture uploads**).
- **Build Gate (`npm run build`):** PASS (TypeScript + Next.js 16 Turbopack, 5/5 routes).
- **Runtime Gate (`tools/qa_w33_sky.mjs`):**
  - `/` across all 14 time/location/weather states: **0 console errors, 0 page errors**.
  - `/objectlab`: `hasCanvas: true`, **0 console errors, 0 page errors**.
