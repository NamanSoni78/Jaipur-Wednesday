# WORK ORDER B — BUG-0011 per-floor wall quads + UV harness (V0.1.1)

Project: Jaipur Wednesday — `/home/z/my-project/download/workspace/jaipur-wednesday`
Task ID: **B** (parallel with task A; do NOT touch files outside your scope)

## Context

VLM QA showed building walls read as flat colored planes even with the real texture
atlas served (all network 200, MD5 match). Root cause (measured): the chunk worker
(`public/workers/chunkWorker.js`) emits ONE wall quad per footprint edge spanning the
FULL building height. With the facade tile layout (atlas.json params:
`floorsPerTile: 2, floorM: 3.2, facadeTileWorldWidthM: 4.0` — one tile = 2 floors of
pattern, one floor band = 0.5 of tile v-space), a building of ~2.9 m samples only
v 0→0.45 of the tile, and buildings taller than 6.4 m have vTop > 1 which OVERFLOWS
into the tiles above in the atlas grid. Horizontal u also overflows: `uA = u0 +
cum / 4` with cum = accumulated perimeter, so any perimeter > 4 m leaves the tile
(u > 1 samples neighboring tiles). Result: stretched/garbage sampling that reads as
flat color.

Your scope: `public/workers/chunkWorker.js` (ONLY the building-wall emission code —
do not touch roads/ground/water/props/trees paths) and a NEW file
`scripts/qa/test_worker_uvs.js`.

DO NOT touch: `src/**` (another agent owns it), `public/world/**` except reading.

## Fix spec

In the building wall loop (the block starting `// walls (ring normalized to positive
shoelace ...)` around line 630, using `tileUV(u, v, tile, g)` which maps u,v in [0,1]
to the tile pixel rect with a small inset):

1. **Per-floor strips**: instead of one quad base→top, emit `floors` stacked strips.
   `floors` is already computed in the code (`b.f || max(1, round(hM/3.2))`).
   Floor i: y0 = base + i * 3.2, y1 = (i === floors-1) ? top : base + (i+1) * 3.2.
   (Last strip takes the remainder — if hM < 3.2 there is exactly 1 strip full-height.)
2. **v-band per floor**: floor i samples band v ∈ [(i % 2) * 0.5, (i % 2) * 0.5 + 0.5]
   of the facade tile (2 floors per tile, pattern repeats every 2 floors). Pass those
   band endpoints through `tileUV` exactly as today (tileUV already insets tile-edge
   boundaries; the v=0.5 band boundary is tile-interior and needs NO special inset).
   Edge case: if floors === 1 AND hM < 3.2, map the strip to the full first band
   (slight vertical squash, never overflow the band) — a partial crop of the tile is
   what makes walls look flat; always give the strip its full band.
3. **u wrap**: `uA = (u0 + cum / 4.0) % 1`, `uB = (u0 + (cum + edgeLen) / 4.0) % 1`.
   The facade tiles are seamlessly tileable horizontally at 4 m, so wrapping is
   correct. (uB may be < uA across the wrap — that is fine for UV interpolation
   inside a single quad; the quad spans < one full tile width in virtually all
   cases. If edgeLen/4 >= 1, subdivide the edge into ceil(edgeLen/4) segments so
   every quad spans ≤ 4 m horizontally.)
4. Keep the existing vertex tint colors, normals, winding order, and index pattern
   for each strip. Roof cap emission unchanged.

Performance notes: this multiplies wall vertex count by ~floors (1-2x for most
buildings, 3-15x for towers). Keep the code in the same plain-JS style (no ES
modules — it runs as a classic worker). No new typed arrays; keep pushing to the
existing GeoBuilder arrays. Do not refactor unrelated code.

## Verification harness: `scripts/qa/test_worker_uvs.js`

Node script (no deps beyond node stdlib: fs, zlib, path) that runs the REAL worker
on REAL chunk data and asserts UV correctness:

1. Read `public/workers/chunkWorker.js` source; create a sandbox with `self` stub
   (captures `onmessage`), `postMessage` stub capturing outbound messages; evaluate
   the worker source in that context (e.g. `new Function` or `vm` module).
2. Init message shape (send the real files): `{type:"init", heightBuffer, hMin, res,
   worldSizeM, manifest, atlas}` where atlas is a SIBLING of manifest (not nested).
   Read the worker's init handler to confirm exact field names — use REAL
   `public/world/manifest.json` and `public/world/atlas/atlas.json`, and a REAL
   `public/world/heightmap.bin` passed as an ArrayBuffer (if the worker expects
   Uint16Array, pass what it expects — read the code).
   NOTE: a `fetch` stub may be needed if init fetches anything; check the code.
3. Then feed a REAL chunk: `public/world/chunks/c13_13.json.gz` — gunzip (zlib), if
   the worker expects the raw fetched text it may call `.json()` or expect
   decompressed text; read the worker's message handler to see the exact expected
   shape ({type:"chunk", i, j, data?} or similar) and mimic the main-thread
   `chunkStreamer.ts` sender side.
4. From the captured result message, take the building geometry (`pos` + `uv`
   arrays). For EVERY building wall quad (vertex quads: consecutive groups of 4
   verts, indices [i+1,i,i+2],[i,i+3,i+2]):
   - Assert all 4 uv v-coords lie inside ONE facade tile's pixel band: for the
     quad's tile, v within [tile.y*th, tile.y*th+th] (allow the shared tileUV inset
     epsilon), and the quad's v-span ≤ 0.5 * th + small epsilon (one floor band).
   - Assert all 4 uv u-coords lie inside the same tile's pixel rect (u wrap works).
5. Print a table: total quads, quads per floor-band, min/max v-span, u-range, and a
   building with many floors showing bands [0..0.5), [0.5..1), [0..0.5)... (pattern
   repeat every 2 floors). Final line `UV QA: PASS` or `UV QA: FAIL <reason>`.
6. Run it with `node scripts/qa/test_worker_uvs.js` — it must print PASS.

Also run a smoke build check if fast (no dev server needed). No git commands.

## Report back (final message)

- What you changed in the worker (line refs).
- Harness output (the printed table + PASS line).
- Vertex/index count delta on c13_13 (before/after if you can measure).
