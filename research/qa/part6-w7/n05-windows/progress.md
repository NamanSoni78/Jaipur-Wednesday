# P6W7 N05 Progress Log

- **Branch**: `neon/n05-windows` (base `plan6/w7` @ `522b72841e5d2fe87a9031f606bce516aa618b35`)
- **Delivery Path Verified**: `/jw/manifest` returns `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` (JSON source catalog active).
- **Catalog Trace (`trace-recipes.mjs`)**: 6,598 recipes scanned -> 280 `vPane.x==1` residential materials across 141 recipes (**39,322 placed instances** in `public/world/part2/`), 179 `vPane.x==2` shop panes, 306 `vPane.x==3` unlit architectural glass, 11 `vPane.x==4` broad retail ribbons.
- **Key Architectural Finding**: The 3-storey terracotta building in `north_lots__facades` is rendered by `src/engine/terrain.ts` (OSM lot facades), NOT `part2Atlas.ts`. Verified real `vPane.x==1` residential targets via `public/world/part2/*/chunks/*.json`, locking `z18/c0_12` (`handmade_z18.res.colony_apt_3f.a`, 28 panes), `z24/c14_18` (`apartment_6f.a`), `z16/c12_9` (`townhouse_3f.a`), `z10/c5_7` (`colony_house_1f`), and holdouts `z30/c11_19` & `z26/c2_16`.

## Experiment Cycles

1. **Baseline (`522b7284`)**:
   - Vision-verified via `view_file` on `north_lots__facades` (day/golden/night), `ward15__row`, `hillside__saddle`, `ramganj__market`, `ramganj__corner`, and `z18_apt` parallax (`center` day/night, `left`, `grazing`).
   - Defects documented: flat blown-out night residential rectangles, uniform blue-grey striped daylight cutouts, dead black unoccupied night windows, grazing-angle curtain flooding when `pane + slope*0.075` exits `[0,1]`, and un-antialiased mullions.
   - Regression test `tools/qa/v023/n05-windows/windows.test.mjs` created; test #3 failed on baseline (3/4 pass, 1 fail).

2. **Try A — Analytic 5-Plane Ray-Box (`p2-atlas-v7`)**:
   - Implemented analytic 5-plane ray-box interior in `part2Atlas.ts` (`vPane.x < 1.5` branch only), UV-flip/ceiling coherence via `dFdx/dFdy`, bounded curtains at `z=0.10`, `fwidth` AA mullions, Fresnel glass, and non-clipping room-driven night lighting.
   - Vision-verified on `z18_apt` (`center` day/night, `left`, `right`, `grazing`): strong 3D parallax, varied Jaipur room palettes & lamp temperatures, clean grazing occlusion, 0% clip.
   - **Worst defects found in Try A**: (1) wavy/jagged room ceiling/wall corners because `worldN` included fragment micro-bump perturbation; (2) daylight rooms too bright/beige (`dayRoom` gain 0.28); (3) tall `1.6x9.2m` stairwell stretched as one giant room.

3. **Try B — Cheaper 2-Layer Depth-Offset Recess (`p2-atlas-v7b`, REJECTED)**:
   - Tested 2-layer recess (`z=0.10` curtain + `z=0.68` clamped back wall) using `nonPerturbedNormal`.
   - Vision-verified on `z18_apt`: confirmed `nonPerturbedNormal` eliminated corner jaggedness completely, **but** Try B failed visually (lost true 3D receding side walls/floor/ceiling, collapsed into flat featureless `revealCol` at 62 deg grazing, blurry fake ceiling band on stairwell) with **no measurable frame-time gain** (`8774 ms/f` vs `8809 ms/f` center night on software Mesa). **Rejected.**

4. **Cycle 3 Refinement — Final Candidate (`p2-atlas-v8`)**:
   - Restored Try A analytic 5-plane ray-box and fixed all 3 Try A defects:
     - Switched room tangent basis to `nonPerturbedNormal * mat3(viewMatrix)` (razor-crisp room corners) while keeping `worldN` for glass reflection.
     - Lowered `dayRoom` gain (`0.28 -> 0.115`) and enriched sky-to-horizon Fresnel reflection for realistic daylight glass.
     - Added rotation-invariant physical UV-span subdivision (`tileW > 4.8m` or `tileH > 4.2m`) so tall stairwells and wide apartment bands subdivide into coherent multi-floor/multi-bay rooms with slab/bay mullions.
     - Added backlit curtain inner-hem translucency and top rod shadow.
   - Passed `npx tsc --noEmit`, `npm run build`, all 15 v021 tests, all 49 v023 tests, and 4/4 N05 unit tests; 0 WebGL shader errors on live capture.
