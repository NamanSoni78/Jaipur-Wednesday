# PART 1 — PLACEABLE OBJECT SPEC (v1.0, LOCKED)

> **THE BIBLE for every Part-1 agent. Read this file completely before writing any object.**
> Part 1 of the city rebuild = build THE LIBRARY: thousands of small, optimized, reusable 3D "placeables"
> (doors, windows, walls, furniture, lights, trees, roads, vehicles, market props...) that Part-2 agents
> will use to rebuild the whole city house-by-house, street-by-street, interior-by-interior.
>
> **QUALITY BAR: GTA 6.** Real-world Indian (Jaipur) objects, lived-in, worn, colorful — never flat,
> never sterile, never repeating. Every object must look like it belongs in a real photograph of Jaipur.

---

## 1. CORE DECISION (why JSON recipes)

Every placeable is a **declarative JSON recipe** rendered by ONE shared interpreter
(`src/game/objects/interpreter.ts`). NOT TypeScript modules. This gives us:

- zero bundler/registry conflicts between 22 parallel agents (pure additive JSON files),
- lazy fetch + cache per object (only what the current scene needs),
- the SAME recipes can later be interpreted inside a Web Worker for Part-2 chunk streaming,
- pure-data QA (python tools validate geometry/budgets without a browser).

```
public/assets/objects/
  catalog/{category}/{id}.json      <- object recipes (id === filename, no .json)
  tex/{texCategory}/{name}.png     <- small power-of-2 textures (16/32/64/128)
  index.json                        <- GENERATED index (tools/objects/build_index.py)
src/game/objects/
  types.ts                          <- TypeScript schema mirror
  interpreter.ts                    <- recipe -> THREE geometry/materials
  library.ts                        <- fetch/cache/batching runtime
  objectlab/                        <- /objectlab viewer (QA page)
tools/objects/
  build_index.py                    <- rebuilds index.json from catalog/
  build_lods.py                     <- auto-generates lod1/lod2 if missing
  qa_objects.py                     <- HARD GATE: validates every recipe
tools/textures/                     <- texture pipeline (see tools/textures/README.md)
```

## 2. RECIPE SCHEMA (the whole contract)

```jsonc
{
  // --- identity ---------------------------------------------------------
  "id": "doors.wood.panel.a",        // MUST equal the filename (no .json)
  "label": "Carved Teak Panel Door", // human name
  "category": "doors",               // MUST equal the folder name
  "tags": ["heritage", "exterior", "residential"],

  // --- size (MANDATORY, agents in Part 2 rely on this) ------------------
  "bbox": [1.05, 2.15, 0.12],        // [width W, height H, depth D] in METERS.
                                      // geometry MUST fit inside this box (+2 cm tolerance).

  // --- materials (PBR) --------------------------------------------------
  "materials": [
    {
      "tex": "doors/teak_panel_a",   // optional; texture id -> public/assets/objects/tex/doors/teak_panel_a.png
      "color": "#ffffff",           // albedo tint (multiplies texture); omit for white
      "roughness": 0.8,             // 0..1 (default 0.85)
      "metalness": 0.0,             // 0..1 (default 0)
      "emissive": "#ffbb66",        // optional, for lamps/LEDs
      "emissiveIntensity": 2.0,     // 0..~4
      "transparent": false, "opacity": 1.0,   // glass needs transparent:true
      "alphaTest": 0.0,             // cutouts (grills, foliage): 0.5 — texture must have alpha
      "side": "front"               // "front" | "back" | "double" (planes/thin parts often need double)
    }
  ],

  // --- color variants (the "plain wall can be randomly colored" system)
  "variants": [
    { "name": "teal",     "partColors": ["#3f7f86"] },   // array index = material index
    { "name": "maroon",   "partColors": ["#7a2e2e"] },
    { "name": "jaipur",   "partColors": ["#d97b8f"] }
  ],

  // --- geometry: LOD0 (full detail) ------------------------------------
  "parts": [ /* Part recipes, see §3 */ ],

  // --- geometry: LOD1 / LOD2 (optional; build_lods.py auto-fills them)
  "lod1": [ /* cheaper parts, <=~40% of LOD0 tris */ ],
  "lod2": [ /* far/cheap, <=~15% of LOD0 tris */ ],

  // --- attachment points for Part-2 (optional) -------------------------
  "anchors": { "lightEmit": [0, 4.2, 0.18] },   // named points in object space

  "notes": "Anything special: authoring notes, reference used, why a budget was exceeded."
}
```

**Pivot convention (LOCKED):** object origin `[0,0,0]` = the **center of the bbox bottom**.
So every part lives inside `x ∈ [-W/2, W/2]`, `y ∈ [0, H]`, `z ∈ [-D/2, D/2]`.
Part `pos` = the part's own center (except `raw`, which gives explicit vertices).

## 3. GEOMETRY OPS (the geometry DSL)

Every entry of `parts` is a primitive. Flat list — compose objects from many parts.

| op | parameters | tris (base) | use for |
|---|---|---|---|
| `box` | `size:[w,h,d]` | 12 | panels, walls, frames, tanks, cabinets |
| `plane` | `size:[w,h]` (XY, faces +Z) | 2 | glass panes, paintings, decals, leaves cards |
| `cyl` | `size:[rTop,rBottom,h]`, `seg` (default 12), `smooth` (default true), `capped` (default true) | `seg*4` approx | pipes, poles, legs, pots, wires |
| `cone` | `size:[r,h]`, `seg` | `seg` | spires, spikes, kalash tips |
| `sphere` | `size:[r]`, `seg` (default 12) | `~seg*seg` | knobs, finials, fruit, balls |
| `lathe` | `profile:[[r,y],...]` (r>=0, y ascending), `seg` (default 12) | `(len-1)*seg*2` | pots, finials, urns, turned legs, domes, kalash |
| `extrude` | `shape:[[x,y],...]` (closed 2D outline, CCW), `depth`, `bevel` (default false) | `(len)*2` approx | brackets, jaali panels, baseboards, flat relief, letters |
| `tube` | `path:[[x,y,z],...]`, `r`, `seg` (per segment, default 4) | `len*seg*4` | wires, cables, handles, tubes, handrails |
| `raw` | `positions:[...]`, `normals:[...]`, `uvs:[...]`, `indices:[...]` (flat number arrays) | `len(idx)/3` | escape hatch — custom anything (use sparingly) |

Common optional fields on any part:
- `pos:[x,y,z]` — part center (default `[0,0,0]`)
- `rot:[rx,ry,rz]` — **degrees**, Euler XYZ
- `mat:0` — index into `materials`
- `mirror:"x"` or `"z"` — duplicate this part mirrored across the x=0 (or z=0) plane. Author ONE side of symmetric objects (chairs, gates, sofas), mirror the rest.
- `uv:{ "scale":[su,sv], "offset":[u0,v0] }` — UV transform (default scale [1,1], offset [0,0]).
  Default UV mapping: each face maps the full texture 0..1 (`scale:[2,1]` tiles it 2× horizontally).
  `plane`: full texture across the plane. `cyl`: wrapped around. `lathe`/`extrude`: planar-ish per the interpreter's documented behavior (see interpreter.ts comments).

Example part — a door panel with an inset frame:

```jsonc
[
  { "op": "box", "size": [1.0, 2.1, 0.06], "pos": [0, 1.05, 0], "mat": 0 },
  { "op": "box", "size": [0.08, 2.1, 0.03], "pos": [-0.46, 1.05, 0.045], "mat": 1, "mirror": "x" },
  { "op": "cyl", "size": [0.03, 0.03, 0.12], "pos": [0.38, 1.0, 0.06], "rot": [90, 0, 0], "mat": 2 }
]
```

## 4. TRIANGLE BUDGETS (hard QA gates)

| class | LOD0 | LOD1 | LOD2 | typical objects |
|---|---|---|---|---|
| `default` | ≤ 350 | ≤ 140 | ≤ 60 | props, doors, windows, furniture, signs, utensils |
| `detail`  | ≤ 1200 | ≤ 450 | ≤ 180 | vehicles, carts, heritage pieces, big street furniture |
| `hero`    | ≤ 3000 | ≤ 1000 | ≤ 350 | rare — justify in `notes` (mandir, carved facade panel) |
| `vegetation` | ≤ 800 | ≤ 300 | ≤ 100 | trees, bushes (alpha cards allowed via `_cutout` textures) |

Set class via tag `"class:detail"` in `tags` (default `class:default`, `"class:vegetation"` for plants).
`tools/objects/build_lods.py` auto-generates lod1/lod2 when missing (drops tiny parts, halves segments);
run it, then hand-polish if the auto result looks wrong. QA enforces budgets strictly.

## 5. TEXTURES

- Live under `public/assets/objects/tex/{texCategory}/{name}.png`, id = `"{texCategory}/{name}"`.
- Sizes: **16 / 32 / 64 / 128 power-of-two only** (128 needs a reason in notes; default 64).
- Two sources (both via `tools/textures/` — read `tools/textures/README.md`):
  - **SVG** (`svg2png.py`) — crisp geometric stuff: jaali, tiles, grills, road markings, signage text, woven patterns. FREE (no quota). Prefer it whenever the subject is geometric.
  - **Pollinations AI** (`pollinations.py`, key embedded in `tools/textures/config.py`) — organic/material/art: weathered wood, plaster, fabric, marble, painting artwork, rust. Primary model `microsoft/mai-image-2.7-flash` (12 RPM, auto-fallback to `black-forest-labs/flux.2-klein-4b`), always generate ≥768px then downscale. Reference images supported for consistency.
- `_cutout` filename suffix = has alpha (use with `alphaTest:0.5`); QA enforces alpha presence/absence.
- **NEVER reference a texture that does not exist** — `qa_objects.py` fails on it.
- Reuse textures between objects where it makes sense (a wood grain across several doors) — that is GOOD for batching and memory.

## 6. PBR QUICK GUIDE (how light should hit it)

| material family | roughness | metalness | notes |
|---|---|---|---|
| weathered wood / teak | 0.7–0.85 | 0.0 | |
| polished wood | 0.4–0.55 | 0.0 | |
| lime plaster / painted wall | 0.85–0.95 | 0.0 | |
| marble / kotah stone | 0.25–0.45 | 0.0 | |
| matte paint (doors, autos) | 0.5–0.7 | 0.05 | |
| glass | 0.05–0.15 | 0.0 | `transparent:true, opacity:0.25–0.6` |
| polished chrome / SS | 0.15–0.3 | 0.9–1.0 | taps, railings, exhausts |
| painted metal | 0.4–0.6 | 0.6–0.8 | poles, tanks, scooters |
| rusted iron | 0.7–0.9 | 0.4–0.6 | |
| fabric | 0.9–1.0 | 0.0 | |
| emissive (bulb, LED) | — | — | `emissive` + `emissiveIntensity` 1.5–4 |

## 7. QUALITY BAR — what "GTA 6 level" means for a placeable

1. **Real-world Indian reference.** Every object family should exist on a real Jaipur street:
   jaali windows, steel utensils, chai glasses, Sintex tanks, Vikram autos, hand-painted boards,
   marigold pots. Search real photos before modeling; note the reference in `notes`.
2. **Lived-in wear.** Textures must show age: dust, chipped paint, water stains, patina. A flat
   single-color surface = REJECTED. If the AI texture comes out too clean, prompt again or use SVG with baked-in stains.
3. **Color variety via variants.** Give colorable objects **3–6 variants** pulled from a real palette
   (Jaipur pink, marigold, indigo, chuna white, rust, teal, mustard). Part-2 will randomize them per placement.
4. **Silhouette first.** The LOD2 silhouette must still read as the object. If it doesn't, the shape is wrong.
5. **No floating parts.** Parts must visually connect (QA checks bbox but not intersections — YOU check the render).
6. **Every object verified in `/objectlab`** with screenshots at DAY, GOLDEN and NIGHT lighting, LOD0 and LOD2.

## 8. AGENT WORKFLOW (per work order)

```bash
# 0. explore the gold-standard samples first:
#    public/assets/objects/catalog/samples/*.json   (read them in full)

# 1. author recipe:      public/assets/objects/catalog/{YOUR_CATEGORY}/{id}.json
# 2. author/generate texture(s) into public/assets/objects/tex/{texCategory}/
npm run tex:svg --  --svg my.svg --out {texCategory}/{name} --final 64
npm run tex:gen --  --prompt "..." --out {texCategory}/{name} --final-size 64 --seed 1
# 3. auto-LOD:           python3 tools/objects/build_lods.py --category {YOUR_CATEGORY}
# 4. HARD GATES (must pass, fix until green):
npm run objects:qa      # = python3 tools/objects/qa_objects.py --category {YOUR_CATEGORY}
npm run tex:qa          # texture QA
python3 tools/objects/build_index.py && npx tsc --noEmit && npm run build
# 5. visual QA: run dev server, open /objectlab, screenshot each object DAY/GOLDEN/NIGHT x LOD0/LOD2
# 6. put screenshots + per-object notes into research/qa/part1/{YOUR_CATEGORY}/
```

## 9. FORBIDDEN (merge-blockers)

- Touching `src/engine/**`, `src/components/GameShell.tsx`, `public/workers/**`, `public/world/**`,
  `scripts/pipeline/**`, or any file outside your assigned folders + tools you must not modify.
- Editing `docs/PART1-OBJECT-SPEC.md` (this file is LOCKED; propose changes in your PR description).
- Editing shared markdowns (PLANV1.md, FILESTRUCTURE.md, worklog.md) — write your report file instead.
- Modifying `tools/objects/*` or `tools/textures/*` themselves (report bugs in PR description instead).
- Merging your own PR. You create the PR; the orchestrator reviews + merges.
- One-line objects with a single box and a flat color. That is not a placeable, that is a placeholder.
