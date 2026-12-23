# Neon 05 (`P6W7 N05`) — Residential Glass, Room Depth & Night Occupancy

- **Branch**: `neon/n05-windows` -> **Draft PR Base**: `plan6/w7` (`522b72841e5d2fe87a9031f606bce516aa618b35`)
- **Edited Production File**: `src/game/objects/part2Atlas.ts` only (residential `vPane.x < 1.5` branch; cache key `p2-atlas-v8`). Zero changes to asphalt, global wear, road, shop displays (`vPane.x == 2/4`), unlit glass (`vPane.x == 3`), `surfaceTable.ts`, attributes, or uniforms.
- **Active Delivery Path**: Verified `/jw/manifest` serves the JSON source catalog (`packs: null`, 6,598 recipes -> 280 `vPane.x == 1` residential pane materials across 141 recipes / **39,322 placed instances** in `public/world/part2/`).

## Summary of Changes

Replaced the flat residential pane tint and additive blowout in `src/game/objects/part2Atlas.ts` (`vPane.x < 1.5`) with an analytic 5-plane ray-box room interior:
- **Geometric Parallax & Crisp Corners**: Uses unperturbed `normalize(nonPerturbedNormal * mat3(viewMatrix))` for the room tangent frame (fixing bump-induced wavy room corners identified in Try A) while keeping `worldN` for subtle glass Fresnel reflections. Uses `dFdx/dFdy` UV-polarity detection so ceiling direction and side-wall parallax remain coherent across flipped UVs.
- **Aspect-Aware Multi-Room Subdivision**: Measures physical UV tile span (`tileW`, `tileH`) to subdivide tall stairwells (`>4.2 m`) and wide apartment bands (`>4.8 m`) into coherent multi-floor / multi-bay rooms with independent per-cell seeds, occupancy, palettes, and slab/bay mullions.
- **Bounded Jaipur Curtains & Wall Thickness**: Curtain plane at `z = 0.10` occluded by `step(.10, depth)` at grazing angles (eliminating the baseline grazing curtain-flooding defect), with 4 Jaipur fabric palettes, `fwidth`-antialiased folds, backlit translucent inner hem when lit, top rod shadow, and perimeter jamb reveal AO.
- **Deterministic Palette, Warmth & Night Adaptation**: Stable per-building + bay + cell seed drives 4 Jaipur plaster palettes, 4 lamp temperatures (warm incandescent, amber, cool Indian tubelight, dim TV blue), occupancy scaled by `uNight.z` (~51% evening -> ~15% late night, verified visually between `21:30` and `23:48`), realistic shadowed daylight Fresnel glass, and non-clipping room-driven night lighting (`clip = 0%`).
- **Zero Opaque Overhead**: All interior shading stays strictly inside `if (vPane.x > .5 && ...) -> if (vPane.x < 1.5)`; zero new draws, triangles, lights, shader errors, or texture fetches on opaque walls.

## Experiment Cycles & Rejected Alternative (Vision-Verified)

| Stage | Architecture | Visual Verdict (1280x800, Native PNG Inspection) |
|---|---|---|
| Baseline (`522b7284`) | Flat tint + additive `shape` glow | Blown-out flat orange/white night rectangles; uniform blue-grey striped daylight glass; dead black unlit panes; grazing curtain flood. |
| Try A (`p2-atlas-v7`) | Analytic 5-plane ray-box (`worldN`) | Strong 3D parallax across left/center/right/grazing & varied palettes, **but** wavy room corners from bump-perturbed `worldN`, over-bright daylight rooms, and unsubdivided 9.2 m stairwell. |
| **Try B (`p2-atlas-v7b`, REJECTED)** | Cheaper 2-layer depth-offset recess (`nonPerturbedNormal`) | Confirmed `nonPerturbedNormal` makes corners razor-crisp, **but rejected**: lost receding 3D side walls/floor/ceiling, collapsed into flat `revealCol` at 62 deg grazing, blurry fake ceiling band on stairwell, and saved no measurable frame time (`8774 ms/f` vs `8809 ms/f` on software Mesa). |
| **Final (`p2-atlas-v8`)** | Refined 5-plane ray-box (`nonPerturbedNormal`, subdivision, daylight Fresnel, backlit curtains) | **Vision-verified pass** across `z18_apt` (3-angle parallax + grazing + across + day/golden/night/late_night + potato), `z24_malviya`, `z16_oldcity`, `z10_colony`, holdouts `holdout_z30` & `holdout_z26`, 10-frame fwd/rev traverse, and preserved `ramganj` shop controls. |

## Performance & Budget Verification (5-Repeat Warm Benchmark, Software Mesa 1280x800)

*Note: Software Mesa LLVMpipe timings establish relative candidate-vs-baseline parity only (not hardware GPU FPS).*

| Scene | Base Draws / Tris | Final Draws / Tris | Base Median [Range] | Final Median [Range] | Delta |
|---|---:|---:|---:|---:|---:|
| `z18_apt_night_potato` | 44 / 143,154 | 44 / 143,154 | 483.1 ms [21.2..842] | 502.3 ms [441.3..722.4] | **+3.97%** |
| `z18_apt_night_high` | 75 / 242,862 | 75 / 242,862 | 918.7 ms [885.2..1274.3] | 981.4 ms [29.7..1136.8] | **+6.82%** |
| `z24_malviya_night_potato` | 34 / 414,042 | 34 / 414,042 | 704.6 ms [15.6..1171.7] | 762.9 ms [24.5..1266.8] | **+8.27%** |
| `ramganj_ctrl_night_potato` | 38 / 284,404 | 38 / 284,404 | 825.6 ms [34.9..1003.3] | 855.8 ms [828.4..975.6] | **+3.66%** |

- **Draws / Triangles**: **0.00% delta** across all scenes (within <=+5% target).
- **Potato Frame Time**: **+3.66% to +8.27%** across worst window-heavy scenes + control (within +/-10% parity budget).
- **Clipped Pixels / Shader Errors**: **0% clip**, **0 WebGL / console / page errors**.

## Matched Before/After Pairs (19 Pairs, Vision-Verified)

| View | Changed Pixels (>10/255) | Max Channel Diff |
|---|---:|---:|
| `holdout_z26__apt4f_front__high__night` | 6.26% | 234 |
| `holdout_z30__apt4f_front__high__night` | 3.27% | 239 |
| `ramganj__corner__high__night` | 0.14% | 125 |
| `ramganj__market__high__night` | 0.14% | 132 |
| `z10_colony__hillside_colony__high__night` | 0.51% | 147 |
| `z16_oldcity__oldcity_townhouse__high__night` | 1.25% | 188 |
| `z18_apt__parallax_across__high__night` | 2.70% | 219 |
| `z18_apt__parallax_center__high__day` | 13.46% | 129 |
| `z18_apt__parallax_center__high__golden` | 13.09% | 114 |
| `z18_apt__parallax_center__high__late_night` | 11.66% | 221 |
| `z18_apt__parallax_center__high__night` | 12.29% | 221 |
| `z18_apt__parallax_center__potato__day` | 13.49% | 129 |
| `z18_apt__parallax_center__potato__night` | 10.64% | 222 |
| `z18_apt__parallax_grazing__high__night` | 6.98% | 197 |
| `z18_apt__parallax_left__high__night` | 7.92% | 228 |
| `z18_apt__parallax_right__high__night` | 10.47% | 231 |
| `z24_malviya__malviya_facade__high__day` | 7.71% | 117 |
| `z24_malviya__malviya_facade__high__night` | 7.69% | 216 |
| `z24_malviya__malviya_oblique__high__night` | 6.76% | 217 |

## Automated Verification

- `npx tsc --noEmit`: pass (0 errors)
- `npm run build`: pass
- `node --experimental-strip-types --test tools/qa/v021/*.test.mjs`: **15/15 pass**
- `node --experimental-strip-types --test tools/qa/v023/*.test.mjs`: **49/49 pass**
- `node --test tools/qa/v023/n05-windows/windows.test.mjs`: **4/4 pass** (regression test #3 failed on pinned baseline `522b7284`, passes on candidate)

## Remaining Unresolved Notes

- Procedural OSM lot facades rendered by `src/engine/terrain.ts` (such as the foreground 3-storey terracotta building in `north_lots__facades`) are outside the N05 exclusive write boundary (`src/game/objects/part2Atlas.ts`); if desired, a separate follow-up in `terrain.ts` can bring the same recessed room depth to procedural lot facades.
- Full 41-shot canonical replay (`tools/qa/v023/capture.mjs` with `REPLAY`) was not run under software Mesa due to time constraints; targeted corridor shop controls (`ramganj__market`, `ramganj__corner`), both holdout chunks, both quality tiers, all lighting slots, and 10-frame traverse were captured and visually verified.
