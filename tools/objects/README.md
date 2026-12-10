# tools/objects — placeable-object pipeline (Task B)

Python 3.12, stdlib only (PIL is not needed here). These tools are the
validation + index layer for the Part-1 object system
(`docs/PART1-OBJECT-SPEC.md`).

## npm scripts

```bash
npm run objects:index    # rebuild public/assets/objects/index.json from catalog/
npm run objects:qa       # THE HARD GATE — validate every recipe (exit 1 on errors)
npm run objects:lods     # auto-generate missing lod1/lod2 in recipes
```

Direct invocations (same flags):

```bash
python3 tools/objects/build_index.py [--min]
python3 tools/objects/qa_objects.py [--category doors]
python3 tools/objects/build_lods.py [--category doors] [--force]
```

## Workflow for authoring agents

1. author `public/assets/objects/catalog/{category}/{id}.json` + textures
2. `npm run objects:lods` — auto-fill lod1/lod2 (hand-polish if needed)
3. `npm run objects:qa` — must exit 0 (fix everything it reports)
4. `npm run objects:index` — rebuild the index (run before `npm run build`)
5. visual QA in the `/objectlab` viewer (DAY / GOLDEN / NIGHT, LOD0 + LOD2)

## What the QA gate checks

| check | severity |
| --- | --- |
| JSON parses (NaN/Infinity literals rejected) | error |
| `id` == filename, `category` == folder | error |
| schema types (bbox, tags, materials, parts, per-op params) | error |
| `materials` ≥ 1, part `mat` indices in range | error |
| every `materials[i].tex` file exists under `public/assets/objects/tex/` | error |
| `variants[*].partColors` length == materials length, entries null/hex | error |
| anchors inside bbox ± 2 cm | error |
| per-part analytic AABB fits bbox ± 2 cm (interpreter-mirror math; LOD0 + lod1/lod2 arrays, both mirror copies) | error |
| triangle counts per lod vs class budget (`class:*` tag, spec §4) | error |
| `raw` arrays consistent (len%3, uv = 2/3 positions, index range) | error |
| lathe profile radii ≥ 0 | error |
| lod1/lod2 missing | warning (hint: `npm run objects:lods`) |
| lathe profile y not ascending | warning |

Exit code 1 = errors remain. **Treat it as a hard gate.**

## Files

| path | purpose |
| --- | --- |
| `_geom.py` | pure-python mirror of `src/game/objects/interpreter.ts` (tri counts, Euler-XYZ rotation, analytic AABBs, part volumes). **Keep in sync with the interpreter.** |
| `build_index.py` | walks `catalog/**.json`, light-validates, writes `index.json` (version 1, categories, objects with `tris:[l0,l1,l2]`). `--min` = one-line summary. |
| `qa_objects.py` | the hard gate (see table above). `--category X` to scope. |
| `build_lods.py` | auto-LODs: lod1 drops <8%-volume parts + halves segs; lod2 drops <25% + drops caps on small parts + quarters segs (min 4); never exceeds the class budget; idempotent (`--force` to regenerate). |
