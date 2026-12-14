# SPEC-ENGINE.md — World engine contract (v1)

> Owner: `src/engine/**`, `src/components/**`, `src/app/**`, `public/workers/**` (agent C). Data contracts: `docs/SPEC-WORLD-DATA.md` + `docs/SPEC-TEXTURES.md` (read both, do not change them). Stack: Next.js 16 App Router + TypeScript + three@0.187 (already installed). NO React inside `src/engine/` (plain TS + an event bus). NO SSR of the engine.

## Plan 3 delivery and rendering changes

These sections describe the current candidate where earlier v1 budgets and implementation notes differ. JSON and PNG remain the authoring inputs. Neither ordinary Next.js builds nor ObjectLab require Cargo.

* The optional native exporter lives in `rust/crates/jw-bake`. Run `npm run bake` after changing source files or use `npm run bake:watch` while editing. Output lives in ignored `rust/baked`. A deployment using this path must ship the active generation alongside the server. `npm run bake -- --check` compares against the TypeScript and JSON reference. `npm run wasm:build` updates the checked-in bindings after kernel changes.
* `/jw/manifest` returns the current pack generation and available hero manifests. Missing packs, incompatible versions and a newer catalog index, zone index or heightmap disable packed delivery. A change to a single source file without reindexing needs a rebake or `?wasm=0`. `/jw/[asset]` allows only named runtime payloads. The lossless authoring archive stays offline.
* The worker validates the generation, reads the catalog and chunk packs, and expands transforms and LOD mesh pages. Per-vertex style indices address four RGBA16F texels containing color, PBR, emission and window classification. Normals are quantized only at upload. All LODs share the same attribute layout. Two signed layer ranges address the BC7 sRGB texture arrays. `?png=1` selects PNG residency. `?wasm=0` selects source JSON and PNG.
* Lighting follows solar elevation. The probe samples the sky without a second solar disc. Shadow texel snapping preserves light-space depth. The display shoulder only compresses excess above 0.82. Glass occupancy follows the placement pivot, local pane, use and hour. The lamp field covers 512 m with 1 m texels. Nearby direct-light budgets are 2, 2, 4 and 6 in ascending preset order. A single batched point pass provides fixture glints.
* Lake and river tiles share the nearest visible planar probe within 650 m. The shader falls back to sky at other elevations or outside the projection. Probe widths are 192, 256, 512 and 768 pixels. The weather setting drives both roads and water unless `?monsoon=` overrides it.
* A signed distance tile controls shoulders and material blends. Matching nearly collinear carriageway ends can extend their terrain coverage by half a joint up to 12 m long. This does not change placement transforms. The road shader samples the exact rendered triangular grid, excluding decks over 1.25 m from the DEM.
* F4 cycles through original slab centres, footprint extremes, root placements and off. `?gradeDebug=1` through `3` select these views. `npm run grade -- --top 10` reports the same thresholds. Test grade before rendering corrections. Interpolation does not add survey detail to the 1024-square source DEM.
* In development, F3 toggles timing and memory diagnostics. `?drs=1` allows the resolution governor. Use `tools/qa/v021_capture.mjs` for reproducible renders and `tools/qa/v020_smoke.mjs` for populated-scene shader checks. A software renderer cannot establish hardware frame rates.

## 1. Architecture

```
src/app/page.tsx            → dynamic(() => import('@/components/GameShell'), {ssr:false}) + loading fallback
src/components/GameShell.tsx→ React HUD shell; creates <canvas>, mounts Engine, subscribes to its event bus
src/engine/engine.ts        → Engine class (init/update/dispose, settings API, event bus)
src/engine/types.ts         → Chunk, Manifest, Landmark types mirroring the specs
src/engine/manifest.ts      → fetch + validate manifest.json, landmarks.json
src/engine/heightfield.ts   → heightmap.bin → Uint16Array; bilinear heightAt(x,z) in meters
src/engine/chunkStreamer.ts → ring streaming + worker pool
src/engine/materials.ts     → atlas.json → shared materials (single instance each)
src/engine/sky.ts           → sun/sky/fog/exposure day-night system
src/engine/postfx.ts        → EffectComposer stack
src/engine/freeCam.ts       → pointer-lock fly camera
src/engine/water.ts         → animated lake shader
src/engine/minimap.ts       → HUD minimap + big map (M)
src/engine/teleport.ts      → landmark flyTo
public/workers/chunkWorker.js → self-contained plain-JS worker (no imports, no bundler)
```

## 2. Worker protocol (`public/workers/chunkWorker.js`)

Main thread first posts `{type:'init', heightBuffer: ArrayBuffer, hMin:0, res:1024, worldSizeM:8000, manifest:{...}}` (copy per worker). Then `{type:'build', i, j, ring}` → worker:

1. `fetch('/world/chunks/c'+i+'_'+j+'.json.gz')` → arrayBuffer → `DecompressionStream('gzip')` → JSON.parse.
2. Builds geometry (positions/normals/uvs/colors/indices as Float32/Uint32 arrays):
   - **ground**: 51×51 grid (8.125 m spacing) sampled from the height buffer + 2 cm; UVs world/8 m tiling; vertex color = zone tint (sampled from chunk `zn` polys at each vertex; default `urban` 0.42,0.40,0.38 → park 0.30,0.42,0.22 / forest 0.22,0.33,0.16 / scrub 0.45,0.42,0.24 / farmland 0.52,0.45,0.24 / barren 0.62,0.54,0.40 / water 0.16,0.24,0.34) multiplied by hillshade (slope·NW-light 0.75–1.0).
   - **buildings**: per building, walls (base = min height of footprint corners − 0.4 m sink, top = base + h; skip if `mh`>0 → base = base+mh). Wall UVs: u = cumulative perimeter/4 m (u0 offset = seed·0.37 mod 1), v = (top−base)/3.2 / 2 (tile = 2 floors). Vertex color = building `c` (linear-ish, engine multiplies). Roof cap triangulated (embed earcut ~mapbox MIT, vendor it inline), UV into roof tile (gravel default / pink for walled-city pink / sandstone for monuments / tin for industrial), color = `rc`. `rf`=2 gabled → build a simple ridge roof. Facade style by role: monument→`red_sandstone`, shop/commercial→`commercial`/`shopfront` (floors≤2), office_glass if h>18 m, industrial→`industrial_brick`/`tin_shed`, residential→`plaster_cream`/`plaster_pastel`/`ochre_residential`/`weathered_white` (seeded), pink city buildings (vertex tint check r>g and role≤2 → `pink_plain`/`pink_jharokha` 70/30). **Record ops (V0.11/V0.11.1)**: `t` forces the facade tile; `g` forces a DIFFERENT tile for floor 0 only (street-level shopfronts); `rt` forces the roof tile; `cr` crenellated parapet; `ch` chhatri count. See SPEC-WORLD-DATA §4.
   - **roads**: ribbons per polyline (width w, height = terrain at each point + 8 cm, `polygonOffset`); UV u = 0..1 across width, v = arclength/w; marked tile (`asphalt_marked`) for cl ≤ 3, dirt for cl=8, concrete for pedestrian; sidewalks for cl ≤ 3: side ribbons width 2.5 m at +5 cm, concrete color tint (merge into same geometry, UV into `concrete_road`).
   - **water**: flat cap at `lvl` (triangulated), UV world/12 m.
   - **props**: return arrays `trees:[x,y,z,scale,kind]` (y = terrain), `lights:[x,y,z]`, `tanks:[x,y,z]` (z=height plane), `chhatris:[x,y,z]` (monument buildings with area > 400 m² → 1-3 chhatris at footprint centroid ± offsets, z=roof top).
   - **ring LOD**: ring 2 (mid): drop trees/`tk`/chhatris; ring 3 (far): also drop buildings < 60 m² (footprint), simplify rings to 0.3 m RDP, drop sidewalks + water skirt.
3. postMessage `{type:'done', i, j, ring, ground:{pos,nor,uv,col,idx}, buildings:{...}, roads:{...}, water:{...}|null, props:{...}}` — all buffers TRANSFERABLE. Zero allocations left on worker heap.

Main thread converts to `BufferGeometry` + `InstancedMesh` (trees: trunk + 3 canopy puffs per proven recipe; lights: pole CylinderGeometry(0.08,0.12,6.2,6) + emissive bulb SphereGeometry(0.28,8,8) at +6.25 m; tanks: black CylinderGeometry(0.55,0.55,1.25,10); chhatris: sandstone SphereGeometry(2.1,14,10,0,2π,0,0.58π) — values proven in prototype).

## 3. Streaming (ChunkStreamer)

- Rings: R1 0–700 m (all layers + props, shadows cast), R2 700–1400 m (no props, receive-only shadows), R3 1400–2000 m (ground+buildings+water). Beyond 2100 m → dispose (geometry.dispose(), remove meshes, textures shared — never disposed per chunk).
- Priority: distance to camera, then look-direction cone boost (dot > 0.5 → priority×1.5).
- Budgets: ≤ 6 concurrent fetch/builds, ≤ 2 workers, ≤ 1 chunk mesh-upload per frame; smooth `requestIdleCallback` where possible. Chunk states: wanted → queued → loading → building → ready → disposed.
- Camera spawn: Jal Mahal hover (from landmarks, `hoverM`) looking at the fort skyline; intro dolly 10 s (skippable on click) → free cam.
- Event bus events: `progress` (loaded/total for initial ring), `stats` (fps, draw calls, tris, chunk counts, pos), `ready`, `error`.

## 4. Sky + day-night (sky.ts) — PROVEN VALUES (do not guess; interpolate between anchors)

| Time | sunColor | sunI | hemi sky/ground | hemiI | fogColor | exposure | bloom | windowsI | lightsI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12.0 day | 0xfff9ee | 3.3 | 0xbad8f0/0x5c4033 | 0.9 | 0xbad8f0 | 1.15 | 0.12 | 0 | 0 |
| 17.5 golden (default) | 0xffcb96 | 3.0 | 0xffe2be/0x3b2c22 | 0.62 | 0xdca078 | 1.05 | 0.22 | 0.45 | 0.4 |
| 19.8 dusk | 0xff9a5c | 1.8 | 0xf0b48c/0x33241c | 0.45 | 0xc98a6a | 0.95 | 0.38 | 1.4 | 2.6 |
| 22.0 night | 0x5d79c4 (moon) | 0.55 | 0x1a2340/0x0d0f18 | 0.22 | 0x0b1022 | 0.70 | 0.65 | 2.0 | 4.8 |
| 6.2 dawn | 0xffb98a | 1.6 | 0xe8c4a8/0x3a2c24 | 0.5 | 0xd0a890 | 0.95 | 0.3 | 0.9 | 1.6 |

- Sun path: azimuth sweeps E→W 06:00–18:30; elevation = sin(π·(t−6)/12.5)·maxElev, maxElev = 58°; below horizon → moon (opposite az, 35°, fixed). Sky: three/addons/objects/Sky with turbidity 6, rayleigh 1.8 (golden) — tuned per anchor; `scene.environment` from a `PMREMGenerator` of the sky (regenerate only when time changes by >0.25 h, spread over frames).
- Fog: FogExp2, density default 0.00016 (slider 0.00006–0.0004), color = anchor fog color.
- Stars: THREE.Points (2000, radius 3500 dome), opacity = night factor.
- Directional light: castShadow, mapSize 2048 (4096 high preset), ortho box 260 m following camera target with texel snapping (size/2048 grid), bias −0.00035, normalBias 0.02, far 1200.

## 5. Post-processing (postfx.ts)

three/addons: `EffectComposer` → `RenderPass` → `GTAOPass` (radius 1.8, distanceExponent 1.6, thickness 1.1, blendIntensity 0.65; wrap in try/catch — if it throws, skip AO and log, do not crash) → `UnrealBloomPass` (strength from anchor, radius 0.5, threshold 0.9) → `SMAAPass` → `OutputPass`. renderer.toneMapping = ACESFilmic (OutputPass applies it). Half-float render targets. Resize-aware.

## 6. Materials (materials.ts)

- `MeshStandardMaterial` per layer: buildings (map+normalMap+roughnessMap from facade atlas + emissiveMap, `vertexColors:true`, `emissive` white × intensity from anchor, normalScale 1.35, `roughness`/`metalness` via maps), roads, ground (map+normal+vertexColors), water (custom `ShaderMaterial` below).
- One texture per atlas image, `RepeatWrapping` where needed, anisotropy = min(8, max), albedo `SRGBColorSpace`.
- **Texture atlas UV note:** one material for ALL buildings; per-tile UV offsets computed in the worker (§2) so u/v always land inside the right tile — no per-material switching.
- Water shader: two scrolling normal samples (water_normal.png, scales 1.0/3.7, speeds 0.014/0.026), fresnel mix of deep `0x1a4560` and sky color uniform, sun specular (Blinn, power 220) with sunColor, alpha 0.93, gentle vertex ripple (sin waves, amp 0.05 m, wavelength 9 m) on a subdivided cap grid (worker emits grid, not single quad).
- Emissive windows: `facade_emissive.png` as emissiveMap on buildings; `emissiveIntensity` = anchor windowsI. Streetlight bulbs: `emissiveIntensity` = anchor lightsI (color 0xffaa44, base emissive 1.6). These make bloom sing at night.

## 7. Free camera (freeCam.ts)

Pointer lock on canvas click; mouse look (yaw/pitch clamp ±89°); WASD move on camera-yaw plane; Q/E down/up; Shift ×4; wheel adjusts base speed 4–120 m/s (default 18); exponential smoothing (lerp 0.12/frame); camera Y clamped to `heightAt(x,z)+0.6` (min above terrain); FOV 55, near 0.4, far 5200. Esc releases lock. HUD shows speed km/h. Do NOT build a character (future phase).

## 8. HUD (GameShell.tsx + globals.css)

Theme: dark glass (rgba(10,12,16,.72), 1px rgba(255,200,150,.25) borders, blur), accent amber `#ffb26b`, condensed display font for titles (Bebas Neue via next/font/google), body Inter. NO emoji anywhere; icons = CSS/SVG shapes.

- **Loading/title screen** (before engine ready): `public/art/loading.jpg` background (exists; fallback CSS gradient), big title "JAIPUR WEDNESDAY", subtitle "V0.1 — THE WORLD", progress bar (chunk progress events), then "CLICK TO ENTER". While pointer locked, hide all HUD panels except minimap + stats + compass (GTA-style: panels auto-fade to 55% opacity).
- **Stats panel** (top-left): FPS, draw calls, triangles, chunks loaded (R1/R2/R3), position (local m + lat/lon via manifest inverse), elevation m, speed km/h, current time-of-day.
- **Compass strip** (top-center): N/E/S/W ticks scrolling with yaw.
- **Minimap** (bottom-left, 220 px, north-up, terrain png + landmark dots + player arrow with view cone; click = teleport at that point).
- **Big map** (M): fullscreen `minimap.png`, landmark list by tag with click-to-fly, "close" button; click map = teleport.
- **Teleport menu** (button top-right "FAST TRAVEL"): grouped by tag (Monuments, Markets, Gates, Parks, Forts...).
- **Settings drawer** (gear top-right): time-of-day slider 0–24 (with golden/day/dusk/night quick buttons), render distance 1200–2600, fog density, pixel ratio 1/1.5/2, shadows on/off + 2048/4096, AO on/off, bloom on/off, layer toggles (buildings/roads/water/trees/lights/tanks). Persist to localStorage `jw-settings-v1`. Changing settings must not remount the canvas.
- **Controls help** (bottom-right small card, "H" toggles).
- **Attribution footer** (tiny, bottom, 45% opacity): "Map data © OpenStreetMap contributors · Copernicus GLO-30 · ambientCG CC0".
- React state updates: throttle HUD to 4 Hz via event bus (NEVER per-frame React setState).

## 9. Quality + fallbacks

- WebGL2 required: feature-detect; fail → friendly overlay ("WebGL2 not available").
- If a chunk 404s → mark chunk empty, continue (no infinite retry; 1 retry then give up, log to console).
- If manifest/atlas fetch fails → error overlay with the actual error text.
- Settings changes apply live (no reload).
- Dispose: full teardown on unmount (renderer.dispose, geometries, PMREM, listeners). Watch for leaks.
- **Ring radii scale with render distance (V0.11.1, BUG-0019)**: `r1 = min(700, max(rd, 350))`, `r2 = min(1400, max(r1+50, rd))`, `r3 = max(r2+50, rd)`; the camera's own chunk always stays ring 1. Slider/URL `rd` range is now 80–2600 m. Default rd=2000 reproduces the original 700/1400/2000 exactly.

## 9a. Hero GLB system (V0.11, extended V0.11.1)

- `src/engine/heroGLB.ts` loads hand-authored hero meshes (Mech3D/Blender GLB) into layer 0, cast+receive shadows.
- **Multiple manifests are merged** so parallel agents never share a file: `public/world/heroes/manifest.json` (baseline) + `a1..a10.json` (per-area agents) + `w11..w14.json` (per-track agents). Missing files are silently skipped.
- Item: `{ "name", "file", "x", "z", "y"?, "ry"?, "s"? }` — x/z world meters (same frame as landmarks.json), y defaults to ground sample − 0.4 m. GLB filenames carry the agent prefix (`a3_hawa_screen.glb`).
- Chunk-data heroes (`06_heroes.py`) remain the baseline; suppress colliding generic buildings via `07_area_overrides.py` `suppress` before placing a GLB hero.

## 10. Acceptance (agent C must run these)

1. `npm run build` → exit 0, no type errors, no lint errors.
2. `npm run dev` on 0.0.0.0:3000 → page 200, no console errors after 30 s of streaming (check via headless browser or manual read of logs).
3. Fly mode works; chunks stream in 3 rings and DISPOSE when flying 1+ km (chunk count stays bounded — verify stats panel).
4. Time slider: golden→night transition visibly changes sun/fog/exposure/windows/lights.
5. Minimap click + Fast Travel teleport works; M big map works.
6. No emojis in UI text; attribution visible.

### Optional provenance and residency

A v1 chunk may end with the four ASCII bytes JWS1 and one little-endian u32 per placement in partition, recipe and instance order. Zero is unassigned. Building bN uses N+1. Road rdN uses N+1 with the high bit set. Keep the original source strings in the lossless archive. The canonical decoder validates and skips this table. The streaming decoder returns it alongside conservative per-group distance bounds. Those bounds include the largest transformed sphere, its offset from tile centre and exit hysteresis. The streamer starts promotion 80 m before a skipped group could appear.

The optional terrain schedule references a512 (six sRGB ground layers) and a513 (two linear normal layers). Each has ten mip levels. The PNG route remains available when BPTC or the generated schedule is missing.

### Render-only joins and wall supports

The renderer uses JWS1 provenance within a chunk. Adjacent short carriageway pieces with the same road source can meet at the midpoint of a gap up to 12 m. The visual transforms are copies. A near-ring spatial index filters a ground-level footpath module if its centre falls inside another nearly parallel road at a similar elevation. This check is local to one chunk. Crossing sidewalks, medians and unrelated roads retain their authored positions. The F4 survey and grade CLI measure the authored placements.

For buildings, aligned stacks of panels with a shared source and a base near grade can receive recessed instanced masonry. The renderer also supports merlons in groups containing a fort wall. It keeps perpendicular wings separate and ignores unassigned sources. These additions follow the buildings layer and go away on chunk eviction. They supply visual closure only. Collision, navigation and authoring data stay unchanged.

Near-ring rooftop chhatris use full geometry to preserve their columns. For standalone dome4 and dome8 variants a and b, the middle distance uses the supported LOD2 mesh. The loader fetches the selected level and caches it under the same key.

The fixed audit uses 54 survey views and ten details. Six Low views supplement the paired performance table. Run `node tools/qa/v021/audit.mjs candidate19` to check image hashes, camera matches, review completeness and visual thresholds. A separately reviewed image identical to an earlier sweep must match the original camera, digest and verdict and have an independently settled recapture. Such matches are checked in repeats.jsonl and do not increase the distinct count. Run `node tools/qa/v021/compare.mjs` to inspect paired measurements. Rows marked baseline incomplete cannot establish speedups.
