# PART 2 POLISH FLEET INTEGRATION REPORT — V0.20.0

> Orchestrator merge report for the 10 PRs (5 zone reworks + 5 polish work orders), 2026-12-12.
> Base: V0.19.0 (`e639295`). Integration branch: 35 merge commits, zero silent deletions.

## 1. Fleet verdict table

| PR | Track | Scope | Verdict | Key note |
|----|-------|-------|---------|----------|
| #72 | z23 REWORK | Johari, Bapu & Walled City South — 59,160 placements | ACCEPT | 2,094 distinct refs (was 141), 0 mumty boxes, Albert Hall 244-piece setpiece, 99.6% unique whys |
| #73 | z05 REWORK | Eastern Hills & Agra Road Wilds — 8,721 placements | ACCEPT | 510–525 placements/chunk wilderness density (was 26–90), 10 bespoke hero assets, 0% repeated why-tails |
| #79 | z18 REWORK | Science Park & Railway North Yards — 12,553 placements | ACCEPT | 3.51 km real broad-gauge rail (181+170 track modules, 6 WDM locos), 28 bespoke recipes, 0 rooftop-box buildings |
| #76 | z26 REWORK | Ajmer Road & Science Park — 13,833 placements | ACCEPT | 19 solid-3D recipe kit, 351 four-lane arterial segments, 14 Metro Orange viaduct spans, 100% road coverage |
| #80 | z29 REWORK | Sanganer & Airport South — 30,719 placements | ACCEPT | 100% unique whys (was 27%), 5 paved hero precincts, 0 z-fight twin roads, +190 wildlife |
| #75 | W31 | Optimization & city at scale | ACCEPT | BatchedMesh + DataArrayTexture: 51,761 → 44–85 live draw calls (600×), 5 ms frame-budget streaming, true-LRU VRAM ceilings, 4 quality presets |
| #74 | W33 | Sky, sun, moon & stars | ACCEPT | Ozone-aware sky + Jaipur solar analemma, 29.53-day cratered moon, 11,440 J2000 stars (1 draw call), 3D volumetric clouds, Bortle light-pollution model |
| #77 | W34 | Lighting, shadows & night city | ACCEPT | Stratified 24–48-light pool (street/shop/bazaar/temple), volumetric cones, tiered shadow calibration, sodium-amber urban night dome |
| #78 | W35 | Water, grounds & vibes | ACCEPT | Jal Mahal planar mirror reflection, Dravyavati dry/monsoon variants, world-space ground continuity, 1,683 vibes/wildlife overlay placements (z_vibes overlay zone) |
| #81 | W32 | GTA-6 theme & global color grade | ACCEPT | 3-way filmic LUT (Day/Golden/Night), Aravalli 8 km haze, district palette enforcement (12,635 wall remaps this merge), terrain micro-detail |

## 2. Integration decisions (conflict resolutions)

| Conflict | Resolution |
|----------|-----------|
| part2Loader.ts (W31 BatchedMesh vs W34 lights vs W35 overlays) | W31 architecture kept; W34 night-light emitters re-wired through bake cache + upload jobs (attached on Ring-1 completion); W35 overlay zone fetch merged into multi-source `ensureChunk` |
| sky.ts (W33 rewrite vs W34 night dome vs W32 sculpting) | W33 ozone engine kept whole (superset: own stars/moon/night/LP); W34 tiered shadow calibration + golden-hour low-sun stretch ported into `setShadowMapSize`/`updateShadow`; W32 fog art (Aravalli day azure, coral golden-hour, HDR compress) layered into horizon fog sampler |
| water.ts (W32 analytical vs W35 mirror pass) | W35 verbatim — the dedicated pass-2 system (Jal Mahal mirror, monsoon, night factor); an auto-merge chimera that truncated the fragment shader was caught by WebGL smoke test and reverted |
| engine.ts LUT timeline | W32 3-way filmic LUT is the color authority (29 capture-verified); W34 night asphalt specular + night rig kept; W33 celestial URL overrides kept (`?weather=`, `?doy=`, `?lunar=`) |
| postfx.ts | W34 volumetric-FX GTAO hide kept + W32 GTAO intensity; W32 filmic grade pass |
| z26 chunks (W32 palette remaps vs z26 rework) | Rework version kept (post-merge audit: 0.0% off-bible — rework was already cleaner than the remaps); z05 auto-merged cleanly (rework + remaps both applied) |
| z15/z24/z25 (untouched by W32 fix set) | Orchestrator ran `audit_district_palette.py --fix-zones z15 z24 z25` — 12,635 wall variants remapped, all zones now ≤ 8% off-bible |

## 3. Hard-gate verification (this merge)

| Gate | Result |
|------|--------|
| `qa_zones.py` z05 / z18 / z23 / z26 / z29 / z15 / z24 / z25 | **PASS 0 errors** all 8 (z23/z24/z25/z29 density advisories only) |
| `qa_objects.py` handmade_z05 / z18 / z23 / z26 / z29 / z_vibes | PASS via `build_index.py` re-registration (see BUG-0060) |
| District palette audit (30 zones) | z05 0.0%, z09 0.0%, z10 0.0%, z12 0.0%, z26 0.0%, z15 0.0%, z24 0.0%, z25 0.0%; fleet ≤ 8% all zones |
| `tsc --noEmit` | 0 errors |
| `npm run build` (Next.js 16.5.1) | PASS |
| Headless WebGL smoke (5 scenes: Walled City day/night, golden hour, Jal Mahal water, Metro Ajmer Rd) | **5/5 pass — 0 page errors, 0 console errors**; Part2 loader: 31 zones live (30 + z_vibes overlay), 105,604 placements streamed in 35 s on SwiftShader, p50 upload 6.4 ms, 0 stream hitches |
| Secrets scan (all 10 PR diffs) | 0 hits |

## 4. Bugs found & fixed during integration

See `Bugfix.md` - BUG-0061..BUG-0063. Highlights:
- **BUG-0061** — rework agents z05/z18/z26/z29 never ran `build_index.py`; handmade recipes missing from objects index → G1 mass failures. Fixed by re-running the index build (6,104 recipes now).
- **BUG-0062** — `qa_zones.py` G2 demolition path crashed on a nested-vertex canvas building (`c4_16` b311). Defensive flatten added.
- **BUG-0063** — W32/W35 water.ts auto-merge chimera truncated the fragment shader `main()`; caught by smoke test (VALIDATE_STATUS false), fixed by restoring W35 water.ts verbatim.

## 5. World at V0.20 (headline numbers)

- **Placements:** ~918,000 across 30 handmade zones + z_vibes overlay (870,379 base + ~48k rework/vibes adds)
- **Catalog:** 6,104 recipes, 1,116 PBR textures, 6 bespoke handmade zone kits (z05/z18/z23/z26/z29/z_vibes)
- **Draw calls:** 44–85 live Ring 1+2 (was 51,761 analytical at V0.19)
- **Quality presets:** potato / low / high / ultra with strategy switching
- **Celestials:** physically grounded Jaipur ephemeris (26.94°N, 75.82°E), 11.4k stars, cratered moon, volumetric clouds, weather modes

## 6. Residual notes for the next fleet pass

1. z23/z29 rework reports claimed QA PASS without index registration — dispatch prompts should require `build_index.py` after catalog additions.
2. `metro_ajmer_road` night-bazaar signage density lower than Walled City — candidate for a vibe top-up.
3. z12/z22 interiors remain sparse relative to Part 1 promises (carried from V0.19).
4. SwiftShader smoke cannot validate dGPU behavior — the W31 bench (`tools/part2/bench_live.py`) should run on real hardware before calling performance final.
