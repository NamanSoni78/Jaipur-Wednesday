# PART 1 — TASK B REPORT: Object System Runtime + /objectlab Viewer + Python Tools

Status: **COMPLETE** (all verification green; one pre-existing QA failure in a file owned by the
concurrent samples agent — see "Open item" below).

---

## 1. What was built

### 1.1 `src/game/objects/interpreter.ts` — the runtime core

Two halves, one file:

* **Pure evaluation core** — `evaluateGeometry(recipe, lod)`. No THREE types, no DOM, no fetch:
  importable anywhere, including a Web Worker for Part-2 chunk streaming. Returns
  `{ parts: Array<{mat, positions: Float32Array, normals, uvs, indices: Uint32Array}>, tris, bounds }`
  where **all parts sharing a `mat` index are merged into ONE entry** (one draw call per material).
  `bounds` is the true evaluated min/max across all merged parts.
* **THREE wrapper** — `buildThreeObject(recipe, {lod, variant})` → `{group, meshes, tris, bounds}`,
  one `THREE.Mesh` per merged material part, `MeshStandardMaterial` per `MaterialSpec`
  (defaults: color `#ffffff`, roughness 0.85, metalness 0; `emissive`/`emissiveIntensity`/
  `transparent`/`opacity`/`alphaTest`/`side` honored; textures via a shared LRU cache,
  `SRGBColorSpace`, `RepeatWrapping`, anisotropy 4). Variant = `partColors[i]` overrides
  `materials[i].color`; materials are shared via a signature-JSON cache so 500 doors = 500 meshes
  but only (materials × variants) actual material instances.
* `partTriCount(part)` — exact per-op triangle count (mirror doubling included), mirrored 1:1 by
  the python QA gate.
* Full **op reference is documented in the file header** (every op's tri formula + UV convention)
  — the 22 authoring agents read that comment block as the source of truth.

Op behaviors implemented (spec §3):

| op | geometry | default UV |
|---|---|---|
| `box` | 6 faces, 12 tris | full 0..1 per face |
| `plane` | XY quad facing +Z, 2 tris | full 0..1 |
| `cyl` | sides `seg*2` (+seg per existing cap; caps default on, only for r>0 ends), smooth or flat side normals, exact tapered-side normals | sides: u wrap, v height; caps: planar circle 0..1 |
| `cone` | sides `seg` + base cap `seg` (capped default) | u wrap, v 0 base → 1 apex |
| `sphere` | full lat-long grid, `2*seg²` tris | equirect (u azimuth, v polar, +Y north) |
| `lathe` | `(rows−1)*seg*2`, profile-tangent normals (central difference) | u around, v = arc length along profile |
| `extrude` | side band `n*2` + 2 fans `2*(n−2)`; optional one-ring `bevel` → 3 bands | sides: u = normalized perimeter, v = z/depth; caps: planar bbox of shape |
| `tube` | rings swept along polyline (stable frames), `(n−1)*seg*2`, seg default 4 | u = **path length in meters**, v around |
| `raw` | arrays as given, `pos` ignored (rot still applies) | as given (padded if missing) |

Per-part transform: `rot` (degrees, Euler XYZ — the three.js `Rx·Ry·Rz` convention, closed form
verified against `Matrix4.makeRotationFromEuler`) **then** `pos`. `mirror:"x"|"z"` duplicates the
fully-transformed part with that axis negated (translation reflected too — a stile at x=−0.485
lands at +0.485), winding flipped, normal component negated, UVs untouched. `uv:{scale,offset}`
maps `uv' = uv*scale + offset` after the op default mapping.

### 1.2 `src/game/objects/library.ts` — fetch / cache / batch runtime

`ObjectLibrary` class (exported `objectLibrary` singleton):

* `loadIndex()` — fetches `/assets/objects/index.json` once, caches the promise.
* `loadRecipe(id)` — fetch + dedupe + cache; category resolved from the index, falling back to
  the id's first dot-segment.
* `getTexture(texId)` — LRU cache, max 256 `THREE.Texture` (evicts + disposes oldest), shared with
  `buildThreeObject` so nothing double-caches.
* `getMaterial(recipe, matIndex, variant)` — signature-JSON cache (shared across all objects).
* `build(recipe, {lod, variant})` — cached-geometry single placement (one Mesh per merged part).
* `placeBatch(id|recipe, transforms[{pos, rotY?, variant?}], lod)` → **ONE `THREE.InstancedMesh`
  per merged material part**; per-instance variant colors + deterministic 0.92–1.0 brightness
  jitter via `instanceColor`; uniform-variant batches use the exact variant material directly.
* `evaluateGeometry` stays pure and re-exported for worker use.

### 1.3 `/objectlab` — the QA studio (self-contained, no engine imports)

* `src/app/objectlab/page.tsx` — route; `dynamic(..., {ssr:false})`, loads fast (three.js only in
  the client chunk; recipes lazy-fetch on selection).
* `src/game/objects/objectlab/studio.tsx` — app shell. **Deep-linkable QA URLs**:
  `/objectlab?object=<id>&light=day|golden|night&lod=0|1|2|auto&variant=<n>&batch=<1..64>&bbox=1&refcube=1&spin=1`
* `sidebar.tsx` — category tree from index.json + search (id/label/tag filter); click = place.
* `scene.ts` — imperative three core: neutral ground + grid, OrbitControls, stage auto-scale
  (largest bbox dim → ~1.8 m so a 10 m road and a 20 cm handle both fit), **bbox wireframe
  (`THREE.Box3Helper` sized from the recipe bbox)**, 1 m reference cube, turntable, reset camera,
  **AUTO LOD by camera distance** (<5 m → 0, <14 m → 1, else 2), batch grid (1–64 instances spaced
  by bbox), throttled stats. Exposes `window.__OBJECTLAB__ {ready, stats}` for headless QA.
* `controls.tsx` — DAY/GOLDEN/NIGHT buttons, LOD 0/1/2/AUTO, variant cycle, BBOX/SPIN/1M toggles,
  batch slider, reset camera.
* `statsbar.tsx` — FPS, tris, **draw calls (`renderer.info.render.calls`)**, geometries, textures,
  instances, effective LOD, stage scale, **GPU adapter (WEBGL_debug_renderer_info with
  `RENDERER` fallback)**.
* `presets.ts` — light values **copied from the engine** (objectlab must have zero engine imports
  per the Task-B contract; every constant cites its source line):
  * DAY = `LOOK_PRESETS.anchors[t=12.0]` (sun `#fff9ee` ×3.3, hemi `#8ec2ea`/`#5c4033` ×0.9, exposure 1.12; sun azimuth/elevation recomputed with the `sky.ts sunDirection()` formula: frac 0.48, elev 57.89°, az 176.4°)
  * GOLDEN = anchor `t=17.5` (sun `#ffcb96` ×3.0, hemi `#ffd8b0`/`#3b2c22` ×0.62, exposure 1.05, elev 14.42°)
  * NIGHT = anchor `t=22.0` + engine.ts:239–241 night constants (moon `#7392d6` ×0.55, hemi `#34446a`/`#241b14` ×0.22, exposure 0.7, moon elev 35°) **+ one sodium streetlight pool** (engine.ts:244–249: `#ffb85c`, intensity 30, distance 28, decay 1.6) so objects stay readable while **emissive materials pop**.
* `objectlab.css` — studio styling (no blue/indigo; QA-neutral dark chrome + amber accents).

### 1.4 `tools/objects/` — python 3.12 (stdlib only)

* `_geom.py` — pure-python **mirror of the interpreter**: `euler_xyz` (identical closed form),
  `part_tri_count` (exact, incl. mirror doubling, seg clamp `max(3, round)`), `part_aabb`
  (analytic AABB: box/plane/extrude rotate actual corners; **cyl/cone/lathe use exact
  support-function disk bounds** — the frustum support along any axis is linear in t so end disks
  are exact; cone adds the apex; sphere = pos±r; tube = path±r; raw = rotated vertices),
  `part_volume` (for build_lods ranking).
* `build_index.py` — walks `catalog/**/*.json`, light-validates, writes `index.json`
  (version 1, generatedAt, categories{count,ids}, objects{id,category,label,bbox,tags,variants,
  tris:[l0,l1,l2]}). `--min` one-line summary. Skipped files → exit 1.
* `qa_objects.py` — **THE HARD GATE**: JSON parses (NaN/Infinity literals rejected); id==filename;
  category==folder; schema types incl. per-op params; materials ≥ 1; part `mat` indices in range;
  every `materials[i].tex` file exists; variant `partColors` length == materials length with
  null/#rrggbb entries; anchors within bbox (±2 cm); **geometry eval: analytic AABB per part
  (both mirror copies) must fit bbox +2 cm — errors report array, part index, axis, side and
  overshoot in cm**; tri counts per lod vs spec §4 budgets by `class:*` tag; lod1/lod2 presence
  (WARN + build_lods hint); NaN guard (finite numbers everywhere, incl. raw arrays);
  raw arrays consistent (len%3==0, uvs == 2/3 positions, indices in vertex range).
  Summary table + per-category counts + exit 1 on any error. `--category X` scope.
* `build_lods.py` — auto-LOD: lod1 drops <8%-of-max-volume parts + halves segs (min 4); lod2 drops
  <25% + quarters segs + drops caps on small parts; raw kept only when largest; **budget-safe**
  (drops smallest parts until under the class budget, then min segs, then WARN). Idempotent,
  `--force`, `--category X`, indent=2 round-trip.
* npm scripts wired (append-only, nothing removed): `objects:index`, `objects:qa`, `objects:lods`.

---

## 2. Verification evidence

All commands run in this working tree; raw output saved to `evidence-tools.txt` +
`capture-stats.json` in this folder.

### 2.1 Gates

| check | result |
|---|---|
| `npm run objects:index` | OK — `index.json: 14 objects in 1 categories (0 skipped)` |
| `npm run objects:qa` (both gold standards) | **0 errors, 0 warnings on `samples.door.wood.panel.a` and `samples.wall.plaster.panel.a`** |
| `npx tsc --noEmit` | **0 errors** |
| `npm run build` | **success**, `/objectlab` included as a static route |
| `npx eslint src/game/objects src/app/objectlab` | clean (repo-wide `npm run lint` still reports pre-existing problems in `public/workers/**`, `scripts/qa/**`, `research/qa/areas/**` — outside TASK-B ownership, untouched) |
| `python3 tools/objects/build_lods.py` | idempotent — `0 recipe(s) updated, 14 already had lods, 0 failed` |
| unit-style geometry check | `node --experimental-strip-types research/qa/part1-objectlab/selfcheck_geometry.mjs` → **SELFCHECK PASS** |

Selfcheck (pure interpreter, no browser) — door/wall at every LOD:

```
OK door lod0: tris=104 parts[3] {mat0:12t mat1:36t mat2:56t} bounds 1.050x2.150x0.135 (bbox 1.05x2.15x0.18) fit=true
OK door lod1: tris=60  parts[3]                          bounds 1.050x2.150x0.125 fit=true
OK door lod2: tris=24  parts[2]                          bounds 1.050x2.150x0.100 fit=true
OK wall lod0: tris=36  parts[2]                          bounds 3.060x2.500x0.150 fit=true
OK wall lod1: tris=24  parts[2]                          bounds 3.060x2.500x0.150 fit=true
OK wall lod2: tris=12  parts[1]                          bounds 3.060x2.500x0.120 fit=true
```

TS `evaluateGeometry` tri counts and the python `_geom` mirror agree exactly with the QA output
(door 104/60/24, wall 36/24/12) — cross-language consistency proven.

### 2.2 Visual QA (headless chromium + SwiftShader WebGL)

`capture_objectlab.mjs` (playwright, repo pattern; requires dev server) produced 9 screenshots in
this folder + `capture-stats.json`:

| shot | content | stats |
|---|---|---|
| `day.png` | door LOD0, DAY, bbox + 1 m ref cube | tris 210, calls 10 |
| `golden.png` | door LOD0, GOLDEN | tris 210, calls 9 |
| `night.png` | door LOD0, NIGHT | tris 210, calls 9 |
| `night-rickshaw.png` | rickshaw NIGHT — **emissive headlight pops** | tris 1410, calls 22 |
| `night-lamp.png` | street lamp NIGHT (emissive underside faces down) | tris 438, calls 10 |
| `batch64.png` | door ×64, LOD1 — **8 draw calls for 64 instances** | tris 7682, calls 8, inst 64 |
| `batch64-wall.png` | wall ×64 — 6 draw calls | tris 3074, calls 6, inst 64 |
| `lod2.png` | door LOD2 silhouette (still reads as a door) | tris 50 |
| `wall-golden.png` | wall GOLDEN, bbox on | tris 74, calls 7 |

VLM inspection of the shots confirmed: door frame + teak texture + brass handle visible; warm
long-shadow golden light; dark night with glowing headlight; 64-instance grid with varied
rotations and tints; LOD2 keeps the silhouette; wall shows plaster texture, coping, plinth and
hugging bbox.

BBox-helper correctness was additionally proven analytically: the projected red wireframe in
`day.png` spans x[713,874]×y[188,561] px; re-projecting the recipe box through the actual camera
(fov 45°, pos (2.8,1.9,3.6), target (0,0.85,0), 980×800 viewport) predicts a box 163 px wide ×
370 px tall centered at x≈790 — matches the measured 161×373 @ center 793 within 2 px. A thin
bbox viewed at 3/4 angle shows only the near edges (the door fills the box), which VLM reads as
"hugging the frame edges" — correct behavior.

### 2.3 Reproduce everything

```bash
npm run objects:index          # rebuild public/assets/objects/index.json
npm run objects:qa             # HARD GATE (exit 1 on any error)
npm run objects:lods           # auto-fill missing lod1/lod2
python3 tools/objects/qa_objects.py --category samples   # scope to one category
python3 tools/objects/build_index.py --min               # terse summary
npx tsc --noEmit && npm run build

npm run dev                    # then open /objectlab  (or: npm run start after build)
node --experimental-strip-types \
  research/qa/part1-objectlab/selfcheck_geometry.mjs      # interpreter selfcheck
NODE_PATH=/home/z/.npm-global/lib/node_modules \
  node research/qa/part1-objectlab/capture_objectlab.mjs http://localhost:3000
```

Objectlab usage: pick an object in the sidebar (or deep-link `?object=...&light=night`);
orbit with the mouse; switch DAY/GOLDEN/NIGHT; cycle LOD 0/1/2/AUTO and variants; toggle
BBOX / 1M / SPIN; drag the batch slider and watch draw calls stay flat; read the stats bar.

---

## 3. Open item (not TASK-B's to fix)

`samples.light.street.lamp.a.json` (authored by the concurrent samples agent, NOT one of the two
gold standards) **fails the hard gate**:

```
E  lod1[2] (box) overshoots bbox on y max: +3.5 cm beyond tolerance 2 cm
   (part y range [6.215, 6.485] vs bbox [0.000, 6.450])
```

Genuine spec violation (its LOD1 arm box, rotated −15°, pokes past the declared 6.45 m bbox).
Per Task-B boundaries the file was NOT modified — the samples agent should shrink the lod1[2]
part or its `pos` y, then re-run `npm run objects:qa`. Both gold-standard samples pass clean.

Also noted (authoring, not a gate error): the street lamp's emissive plane is single-sided and
faces **down** (realistic — you see the glow looking up at the lamp head), so the NIGHT emissive
pop is best observed on the rickshaw (`night-rickshaw.png`).

---

## 4. Spec deviations & interpretation decisions

1. **Cyl tri formula vs the task brief.** The brief sketched "cyl=capped seg*4+2*seg"; the
   implemented + mirrored count is **sides `seg*2` + `seg` per existing cap = `4*seg` fully
   capped**, which is what spec §3's table actually means (`seg*4` approx) and what the geometry
   really is. The important invariant holds: the TS interpreter and the python QA mirror agree
   EXACTLY (door handle: seg 8 → 32 tris; door total 104), and both gold standards pass with
   wide budget margin. Same reasoning for `cone` = `2*seg` (spec table lists the base `seg`;
   cones are closed like cylinders, `capped` default true).
2. **QA checks bbox fit on lod1/lod2 arrays too**, not just LOD0 — the bbox is the object's
   declared size, so every representation must fit. This is stricter than the minimum reading
   and immediately caught the real street-lamp violation above.
3. **Objectlab shadows use `PCFSoftShadowMap`** instead of the engine's `PCFShadowMap`
   (close-up single-object QA benefits from softer contact shadows); exposure/tone-mapping
   (`ACESFilmic`, per-anchor) mirror engine.ts. Cited in `presets.ts`/`scene.ts` comments.
4. **Lighting constants are copied, not imported** from `src/engine/sky.ts`/`engine.ts` (with
   line-cited comments) because objectlab is contracted to have zero engine dependencies; the
   copy is verified against the current engine values (anchors t=12.0/17.5/22.0, NIGHT_* and
   STREETLIGHT_* constants).
5. **`mirror` reflects the part's final transform** (pos included) across the object-space x=0 /
   z=0 plane — required for the door sample's symmetric stiles to land at ±0.485. Documented in
   the interpreter header.
6. **`raw` ignores `pos`** (types.ts contract, vertices explicit) but still applies `rot` —
   mirrored by the QA AABB math.
7. **Spec §2 ambiguity (not edited, spec is LOCKED):** "Part `pos` = the part's own center
   (except `raw`...)" — implemented exactly; for `tube`/`lathe`/`extrude` the pos is the center
   of the part's local origin (their geometry is generated around local (0,0,0)), which is the
   only reading consistent with the gold-standard samples.
8. **Material cache eviction** (1024 cap) intentionally does not dispose evicted materials —
   an evicted entry may still be referenced by a live mesh; 1024 is far above realistic live
   sets. Texture LRU (256) does dispose; a material holding a disposed texture would simply
   re-upload it on demand.
9. Textures get `anisotropy 4` (small perf cost, big visual win on shallow-angle teak grain);
   not specified in the spec — harmless default.

## 5. Files (TASK-B owned)

```
src/game/objects/interpreter.ts     (pure eval + THREE wrapper, op reference in header)
src/game/objects/library.ts         (ObjectLibrary: index/recipe/texture/material caches + batching)
src/game/objects/objectlab/         (studio, scene, sidebar, controls, statsbar, presets, css)
src/app/objectlab/page.tsx
tools/objects/{_geom.py, build_index.py, qa_objects.py, build_lods.py, README.md}
research/qa/part1-objectlab/        (REPORT.md, capture_objectlab.mjs, selfcheck_geometry.mjs,
                                      ts-resolve.mjs, evidence-tools.txt, capture-stats.json,
                                      day|golden|night|night-rickshaw|night-lamp|batch64|
                                      batch64-wall|lod2|wall-golden .png)
package.json                        (objects:index / objects:qa / objects:lods appended)
```

`src/game/objects/types.ts` untouched (no TS syntax errors found; contract preserved).
No files outside TASK-B ownership were modified.
