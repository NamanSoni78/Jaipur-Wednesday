# Part 2 — Work Order 35: Water, Grounds & Vibes (Pass 2 Overhaul)

- **Agent:** Polish Track Agent — Gemini 4 Neon (`part2-w35`)
- **Branch / PR:** `part2/w35` → PR #78 (`Part2 W35: WATER, GROUNDS & VIBES`)
- **Build Status:** `next build --webpack` green (0 TypeScript / Webpack errors)
- **Catalog QA:** `tools/objects/qa_objects.py --category handmade_z_vibes` → **8/8 recipes, 0 errors, 0 warnings**
- **Runtime Console Audit:** **0 code errors** across all 10 captures (`/` and `/objectlab`; `/objectlab` = **0 total console errors**)

---

## 1. Man Sagar Lake & Dravyavati River (`src/engine/water.ts`, `public/workers/chunkWorker.js`)

### Man Sagar Lake — Alive Optical Surface
- **v0.15 Sediment-Olive Base Preserved:** Shallow `#5e7562`, deep `#27342c`, shore silt `#8f8264` blended via Beer-Lambert depth absorption (`exp(-vDepth * vec3(0.55, 0.36, 0.44))`), with grazing Schlick Fresnel capped at `0.54` so the olive-jade water body remains rich and legible at golden hour.
- **Wind-Driven Multi-Scale Ripples & Cat's-Paw Gusts:** Prevailing WSW → ENE Jaipur breeze drives 3-layer anisotropic normal scrolling plus drifting cat's-paw wind-gust patches that darken water contrast and modulate glitter intensity.
- **Analytical Planar Mirror Reflection of Jal Mahal (`1974.9, 26.44, -2305.1`):** Uses a true planar mirror ray (`Rflat`) with controlled horizontal wave-normal warp (`0.062`) to resolve the 5-bay Rajput sandstone facade, dark arched loggias, overhanging chhajja cornice shadow, 4 octagonal corner chhatris, and central Bengal-roof baradari — transitioning from terracotta-apricot at golden hour to LDR-safe 2200K floodlit amber with glowing arch interiors at night.
- **Night Mirror & Promenade Reflections:** Added sky-luminance `uNightFactor` uniform computed in `setSky()` from `skyColor.getHSL().l` (since `sky.ts` switches `uSunDir` to the moon vector at night). Night water drops to deep midnight-indigo (`#060b14`) with dampened horizon fog, showcasing crisp 2200K Jal Mahal reflection + shimmering golden light columns from the Amer Road West Promenade, South Promenade, and palace floodlights without bloom blowout.
- **Shoreline Interaction:** Dark wet-silt meniscus, animated shallow caustics (`< 1.15 m`), pulsing shore-parallel lapping foam ribs, and feathered edge alpha (`0.08 → 0.96`).

### Dravyavati River — Dry-Season vs Monsoon Variant (`?monsoon=0|1`)
- Tagged river vs. lake geometry in `chunkWorker.js` (`vWaterKind = 0.25` for Dravyavati vs `1.0` for Man Sagar) without breaking the SPEC §9 loader contract.
- **Dry Season (`?monsoon=0`):** Exposed Jaipur pitched-sandstone ghat margins, multi-scale cobble/sandbar banks, glossy wet-silt rim, and a reflective green-olive central southward trickle.
- **Monsoon Surge (`?monsoon=1`):** Bank-to-bank swollen turbid ochre-olive flow with `+0.18 m` central stage rise, faster southward chop, directional whitewater streaks, and bank eddy froth.

---

## 2. Ground Truth & Cross-Chunk Continuity (`src/engine/materials.ts`, `public/workers/chunkWorker.js`)

- **World-Space Jaipur Mineral Detail Breakup:** Added seamless world-space multi-octave sandstone-grit / ochre-dust albedo & roughness micro-variation in `src/engine/materials.ts` so ground surfaces flow continuously across Part 2 ↔ un-migrated procedural chunk boundaries with zero UV seams or tiling bands.
- **Atlas V2 Tile Fix:** Resolved chunk-worker ground atlas tile sampling alignment in `public/workers/chunkWorker.js` so adjacent migrated and procedural chunks share identical mineral tonal continuity.

---

## 3. Global Vibes & Wildlife Layer (`public/world/part2/z_vibes/`, `handmade_z_vibes`)

Authored as a standalone additive global overlay zone (`z_vibes`, `suppressProcedural: false`, **53 chunks**, **1,683 grounded placements**) registered in `public/world/part2/zones.json` without modifying any zone agent folder (`z01..z30`).

### Custom `handmade_z_vibes` Catalog (8 Recipes — 0 QA Errors, 0 Warnings)
| Recipe ID | Role | Visual Polish (Pass 2) |
|---|---|---|
| `handmade_z_vibes.vibes.kite.soaring_patang_string.a` | Makar Sankranti skyline | 3 diamond patangs (saffron/crimson/turquoise) + manja string + ribbon tails; clean bbox (`5.1 m`) |
| `handmade_z_vibes.vibes.cloth.laundry_shadow_line.a` | Rooftop lived-in life | Bamboo poles, taut rope, draped Jaipur cottons + baked directional ground cast-shadow strip |
| `handmade_z_vibes.vibes.weather.dust_devil.a` | Aravalli arid shimmer | Redesigned continuous 8-tier overlapping translucent ochre-sand vortex funnel + 14 orbiting debris flecks |
| `handmade_z_vibes.wildlife.bird.pigeon_wire_flock.a` | Old City overhead life | Perched slate-blue kabootar flock along wire spans |
| `handmade_z_vibes.wildlife.bird.lake_egret.a` | Man Sagar shallows | Wading white egret silhouette along wet-silt shoreline |
| `handmade_z_vibes.wildlife.bird.lake_flock_water.a` | Man Sagar open water | Floating waterfowl cluster with subtle wake contrast |
| `handmade_z_vibes.wildlife.cattle.gali_cow_standing.a` | Old City gali presence | Static standing zebu cow grounded on gali/chauk surfaces |
| `handmade_z_vibes.wildlife.cattle.gali_cow_sitting.a` | Old City gali presence | Static resting zebu cow tucked along roadside margins |

### Placement Distribution Across 53 Chunks (1,683 Total)
- **Skyline & Rooftop Vibes (735):** 284 soaring patangs, 175 laundry shadow lines, 127 charkhi kite stands, 56 saree clotheslines, 53 dupatta rows, 96 street bunting spans (gali/bazaar), plus 21 Aravalli dust devils.
- **Man Sagar & Dravyavati Ecology (449):** 68 lake egrets, 65 floating waterfowl flocks, 69 dry sarkanda reeds, 63 river reeds, 58 green sarkanda reeds, 78 river pebble patches, 49 cobble-sand patches.
- **City & Ridge Wildlife (403):** 152 pigeon wire flocks, 86 standing gali cows, 66 sitting gali cows, 54 ridge macaques, 50 watchful ridge langurs, and 13 tall saffron temple dhwaja flags at Galtaji / Nahargarh / Amer approaches.

---

## 4. Visual QA Captures (1280×720 Headless Chromium, All Verified via Vision)

### 01. Man Sagar Lake + Jal Mahal Reflection (Golden Hour)
![Man Sagar Golden Hour](../../research/qa/part2-w35/01_mansagar_jalmahal_golden.png)

### 02. Man Sagar Lake + Jal Mahal Floodlit & Promenade Reflections (Night, 21:30)
![Man Sagar Night](../../research/qa/part2-w35/02_mansagar_jalmahal_night.png)

### 03. Man Sagar Shore — Wading Egret, Ripples & Jal Mahal
![Man Sagar Shore & Egret](../../research/qa/part2-w35/03_mansagar_shore_reeds_birds.png)

### 04. Dravyavati River — Dry-Season Sandstone/Cobble Banks & Central Trickle (`?monsoon=0`)
![Dravyavati Dry Season](../../research/qa/part2-w35/04_dravyavati_dry.png)

### 05. Dravyavati River — Swollen Turbid Monsoon Surge (`?monsoon=1`)
![Dravyavati Monsoon](../../research/qa/part2-w35/05_dravyavati_monsoon.png)

### 06. Old City Rooftops — Soaring Patangs, Laundry Lines & Seamless Ground
![Old City Rooftops Vibes](../../research/qa/part2-w35/06_oldcity_vibes_kites_laundry.png)

### 07. Old City Gali — Standing & Resting Cattle + Overhead Bunting
![Old City Gali Cattle](../../research/qa/part2-w35/07_oldcity_gali_cattle_bunting.png)

### 08. Aravalli Ridge Approach (Galtaji) — Macaque, Langur, Saffron Dhwaja & Dust Devil
![Galtaji Ridge Monkeys](../../research/qa/part2-w35/08_ridge_monkeys_galtaji.png)

### 09. Ground Continuity Across Borders & Redesigned Dust Devil Vortex
![Ground Seam & Dust Devil](../../research/qa/part2-w35/09_ground_seam_dustdevil.png)

### 10. `/objectlab` Showcase — `laundry_shadow_line.a` (0 Console Errors)
![ObjectLab Showcase](../../research/qa/part2-w35/10_objectlab_vibes_showcase.png)

---

## 5. Guardrail & Contract Verification
- `public/world/part2/z01..z30/`: **0 files modified** (untouched).
- SPEC §9 loader contract: preserved (`z_vibes` loads cleanly as an additive overlay alongside any subset of merged zones `z01..z30`).
- Production build (`next build --webpack`): **green**, 0 TypeScript errors.
- PR #78 (`part2/w35`): updated and left **unmerged** per mandate.
