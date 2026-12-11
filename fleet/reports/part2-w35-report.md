# PART 2 — WORK ORDER 35 REPORT: WATER, GROUNDS & VIBES

> **Agent:** Polish Track (`part2-w35` — Gemini 4 Neon)
> **Branch:** `part2/w35`
> **Base Commit:** `e639295` (`Promoting V0.19 to prod`)
> **Status:** Ready for review (**DO NOT MERGE** per mandate)

---

## 1. Executive Summary

Work Order 35 elevates every non-building surface in Jaipur Wednesday — water, terrain continuity, ambient street/rooftop life, and static wildlife — while staying strictly surgical and non-destructive across both migrated Part 2 zones and un-migrated procedural chunks:

1. **Man Sagar Lake & Dravyavati River (`src/engine/water.ts`, `src/engine/engine.ts`, `public/workers/chunkWorker.js`)**:
   - Retains the v0.15 sediment-olive optical base (`#5e7562` shallow / `#27342c` deep / `#8f8264` shore) and brings the surface alive with prevailing WSW→ENE wind-driven capillary/swell ripples and drifting cat's-paw gusts.
   - Adds an analytical planar mirror reflection of **Jal Mahal** (`1974.9, 26.44, -2305.1`; 39 × 50.4 m massing, 4 corner chhatris, 5-bay Rajput arch rhythm) — sunlit warm sandstone by day, floodlit amber by night — plus distant Aravalli ridge silhouette reflection.
   - Adds **night promenade reflection columns** along Amer Road West Promenade, South Promenade, and Jal Mahal chhatri floodlights, broken organically by surface wind ripples.
   - Adds feathered soft shore alpha (`0.10 → 0.95`), wet-silt rim darkening, and subtle wind-lapping foam.
   - Tags the **Dravyavati River** corridor (`X0 < -2200 && Z0 >= -1600`) in `chunkWorker.js` (`color.b = 0.25`) so the shader renders a **dry-season stone/cobble channel with central southward trickle** by default (`?monsoon=0`) and a **bank-to-bank turbid ochre-olive monsoon flow** when toggled (`?monsoon=1` or `window.__SET_MONSOON(1)`).
2. **Ground Truth & Chunk-Border Continuity (`public/workers/chunkWorker.js`)**:
   - Softens `zType` color discontinuities across chunk boundary vertices (`vx`/`vz` at `0` or `N-1`) and adds deterministic world-space mineral micro-variation (±4.5%) without altering terrain `y` elevation, ensuring seamless flow across both Part 2 and procedural chunk borders.
3. **Global Ambient Vibes Overlay Zone (`public/world/part2/z_vibes/`, `src/game/objects/part2Loader.ts`, `src/engine/chunkStreamer.ts`, `tools/part2/build_zones_index.py`)**:
   - Extended `part2Loader.ts` and `build_zones_index.py` with non-destructive global overlay support (`"overlay": true`, `"chunks": []`, `"overlayChunks": [...]`) and `hasContentFor(i, j)` in `chunkStreamer.ts`, preserving the Part 2 loader contract (SPEC §9) and touching **zero** files inside `public/world/part2/z01..z30/`.
   - Authored **6 bespoke `handmade_z_vibes` catalog recipes** (all passing `tools/objects/qa_objects.py --category handmade_z_vibes` with 0 errors, 0 warnings) and **662 static placements across 22 chunks (31 unique catalog refs)** in `public/world/part2/z_vibes/` (see `public/world/part2/z_vibes/dossier.md`).

---

## 2. Bespoke `handmade_z_vibes` Catalog Assets

All 6 recipes comply with `PART1-OBJECT-SPEC v1.0` (`class:detail`, LOD0/1/2 budgets 1200/450/180 tris, 3 variants each, indexed in `public/assets/objects/index.json`):

| Asset ID | LOD0 / LOD1 / LOD2 Tris | Variants | Purpose |
|---|---:|---|---|
| `handmade_z_vibes.wildlife.bird.lake_egret.a` | 346 / 114 / 36 | `white_egret`, `grey_heron`, `cormorant_dark` | Man Sagar & Dravyavati wading shorebirds |
| `handmade_z_vibes.wildlife.bird.lake_flock_water.a` | 452 / 150 / 24 | `spotbill_duck`, `painted_teal`, `barheaded_goose` | Man Sagar & Dravyavati floating waterbird rafts |
| `handmade_z_vibes.wildlife.bird.pigeon_wire_flock.a` | 1032 / 60 / 48 | `rock_pigeon_grey`, `kabootar_pied`, `dusty_slate` | Old City overhead gali wire pigeon perches |
| `handmade_z_vibes.wildlife.cattle.gali_cow_sitting.a` | 238 / 36 / 12 | `white_zebu`, `ochre_gir`, `spotted_desi` | Resting street Zebu cattle along gali curbs |
| `handmade_z_vibes.wildlife.cattle.gali_cow_standing.a` | 306 / 72 / 12 | `white_zebu`, `ochre_gir`, `brown_desi` | Standing street Zebu cattle along gali curbs |
| `handmade_z_vibes.vibes.kite.soaring_patang_string.a` | 48 / 24 / 12 | `saffron_patang`, `magenta_patang`, `teal_chandtara` | Wind-aligned soaring Jaipur patang kites & taut manjha strings |

---

## 3. `z_vibes` Overlay Placement Summary (662 Placements / 22 Chunks)

Every placement samples bilinear `heightmap.bin` elevation (or real `wa[].lvl` water height) and keeps clear of Amer Road promenade, Jal Mahal facade, and arterial road centerlines:

- **Man Sagar Lake (7 chunks: `c14_2`, `c14_3`, `c14_4`, `c15_2`, `c15_3`, `c15_4`, `c16_2` — 151 placements)**:
  - Littoral `vegetation.reed.*` & `vegetation.rock.*` clusters along natural shore edges, keeping the paved Amer Road west promenade clear.
  - Wading egrets/herons (`lake_egret.a`) and floating waterbird rafts (`lake_flock_water.a`) framing the Jal Mahal sightlines.
- **Dravyavati River & Bird Park (3 chunks: `c1_13`, `c2_13`, `c2_14` — 52 placements)**:
  - Dry-season stone channel boulders, cobbles, and sarkanda sedge banks, plus wading egrets/herons and Bird Park shallow-pool waterfowl flocks.
- **Aravalli Ridge Temples & Forts (5 chunks: `c9_11` Nahargarh, `c12_0` Jaigarh, `c19_13` Galtaji, `c16_6` Bangali Baba, `c12_12` Govind Dev Ji — 69 placements)**:
  - Static Hanuman langur sentinels and rhesus macaque troops (`handmade_z25.wildlife.monkey.*`) paired with weathered saffron temple prayer flags and devotional rope sets.
- **Old City Gallis & Rooftops (7 chunks: `c13_13`, `c12_13`, `c12_14`, `c11_14`, `c12_15`, `c13_14`, `c13_15` — 390 placements)**:
  - Static sitting/standing Zebu cows tucked along gali curbs with occasional straw chara fodder heaps.
  - Soaring patang kites on taut manjha strings above haveli roofs, overhead pigeon wire perches, sun-drying rooftop clotheslines, lane bunting, and capped kite snags (≤5/chunk) & kabootar terraces (≤3/chunk).

---

## 4. Visual Verification & QA Captures

All captures were taken with headless Chromium (SwiftShader WebGL) against the production build (`npm run build` → `next start`), polling HUD `UP / 0 Q` and `TRIS` before screenshot capture (BUG-0054).

| Shot | Scene / Verification Target | Verification Result |
|---|---|---|
| 01 | **Man Sagar Golden Hour (`17:12`)** | Sediment-olive wind ripples, Jal Mahal sandstone reflection reading across the water, shore reeds & waterbirds verified. |
| 02 | **Man Sagar Night (`21:30`)** | Floodlit amber Jal Mahal reflection column + shimmering Amer Road sodium promenade light columns under starry sky verified. |
| 03 | **Dravyavati River Dry Season (`?monsoon=0`)** | Pale sandstone/cobble channel margins, darker central southward trickle, and wading egrets verified. |
| 04 | **Dravyavati River Monsoon (`?monsoon=1`)** | Full bank-to-bank turbid ochre-olive monsoon flow verified. |
| 05 | **Old City Gallis (`c13_13`)** | Grounded standing Zebu cow on curb shoulder, Hawa Mahal silhouette, overhead vibes & kites verified. |
| 06 | **Nahargarh Ridge (`c9_11`)** | Static Hanuman langur troop members grounded on ridge slope beside saffron devotional flag and ramparts verified. |
| 07 | **Chunk Border Continuity (`x = 1600`)** | Oblique overview confirming smooth warm-earth ground flow with zero seam across chunk border verified. |
| 08 | **ObjectLab (`/objectlab`)** | `handmade_z_vibes.wildlife.bird.lake_egret.a` rendered cleanly (`698 tris`, `10 draw calls`, **0 console errors**). |

### Build & Automated Checks
- `npm run build` (Next.js 16.5.1 + TypeScript): **PASS** (0 errors).
- `node --check public/workers/chunkWorker.js`: **PASS**.
- `python3 tools/objects/qa_objects.py --category handmade_z_vibes`: **PASS** (6 recipes, 0 errors, 0 warnings).
- `python3 tools/part2/build_zones_index.py --check`: **PASS** (31 zones, 400 chunks owned, `z_vibes` overlay indexed cleanly).
- Headless `/objectlab` & `/` verification: **0 console errors** on `/objectlab`; **0 missing/404 assets** from `z_vibes` or `handmade_z_vibes`.
- Zero files modified inside `public/world/part2/z01..z30/`.
