# PART 2 — WORLD REMAKE SPEC (v1.0, locked)

> **The mandate:** remake the whole city HANDMADE. Every building, every tree, every road segment
> is placed by deliberate AI decision — 1:1 with real Jaipur, catalog-first, quality over quantity.
> No static batch scripts authoring placements. No repeated clusters. Every placement has a reason.
>
> Audience: the 30 zone agents (fleet/part2/part2-work1..30.md) and 5 polish agents (part2-work31..35.md).
> Read PART1-OBJECT-SPEC.md first — the 5,889-object catalog is your vocabulary.

## 0. TL;DR — what a zone agent delivers

```
public/world/part2/<zone>/            # your EXCLUSIVE folder (zone id = z01..z30)
├── zone.json                         # zone manifest (you author, schema §3)
├── chunks/
│   └── cX_Y.json                     # per-chunk placements (schema §4) — one per chunk you own
├── dossier.md                        # per-building reasoning log (schema §5) — THE audit trail
├── handmade_<zone>/                  # (optional) new object recipes you authored (§6)
└── notes.md                          # your report to the orchestrator
research/qa/part2-<zone>/              # your QA evidence (captures + stats, §7)
```

Your PR (branch `part2/<zone>`) contains ONLY those paths. Nothing else. Do not touch engine code,
chunkWorker, catalog domains you don't own, or other zones.

## 1. The canvas — what you READ (never modify)

- `public/world/chunks/cX_Y.json.gz` — the procedural city data per 400 m chunk:
  `b` (building footprints: polygon cm, height cm, floors, color), `rd` (real road polylines
  with REAL names — "Dhada Market", widths, class), `zn` (zones), `tr` (trees), `sl` (street
  light spots), `tk` (terrain keys). This is your REAL-DATA ground truth — footprints and roads
  are real OSM/Overture geometry of actual Jaipur.
- `public/world/heightmap.bin` + engine heightfield — terrain heights. Placements must sit ON
  the ground (use `groundMeshHeightAt()` semantics: sample the heightfield, never eyeball).
- `public/world/landmarks.json` — 83 real landmarks with world coords. Your zone's landmarks
  are listed in `fleet/part2/part2-zones.json`.
- `public/assets/objects/index.json` + catalog — the 5,889 placeable objects (23 categories).
  Use `npm run objects:qa` and `/objectlab` to preview any object.

Zone table: `fleet/part2/part2-zones.json` — your zone's chunk list, bounds, real-neighborhood
character, landmarks, and the procedural building count you are replacing (the COVERAGE BASE).

## 2. The handmade law (non-negotiable)

1. **AI authors, scripts don't.** Scripts MAY: read/analyze data, validate, convert formats,
   bake output files you authored by hand. Scripts may NOT: generate placement records from
   rules (loops over footprints emitting the same object, uniform grids, equal spacing,
   rule-based variant assignment). If a script could reproduce your placements from a formula,
   QA rejects the zone — the dossier (§5) is the proof of authorship.
2. **Every building is a decision.** For each procedural footprint you replace you CHOOSE:
   the recipe (or recipe stack: walls + door + windows + roof pieces), the variant, the
   rotation, setbacks, and what happens in front of it (shop sign? thela? tree? scooter?).
   Neighboring buildings must differ — no twin rows. Real streets have rhythm: two similar
   shops then a punctuating change (a temple, a gap with a transformer, a painted gate).
3. **1:1 with real Jaipur.** Use the real road names from the chunk data, real neighborhood
   character (your zone brief), real architectural language (the theme bible:
   `fleet/reports/part1-w22-THEME.md` — palette, dust law, aging ladder, per-district rules).
   When unsure what a real street looks like, RESEARCH it (web search, maps) — you are
   rebuilding a real place.
4. **Catalog-first.** Place existing objects; compose buildings from wall panels + doors +
   windows + roof kits + balconies. Author new recipes ONLY when the catalog truly lacks
   something (§6). Every object reference must exist in the index.
5. **Quality gates are hard.** `python3 tools/part2/qa_zones.py --zone <zone>` must exit 0
   before you open the PR (§7).

## 3. zone.json schema (you author this)

```json
{
  "id": "z07",
  "name": "Khazana Valley & Lake North",
  "rect": [10, 3, 13, 4],           // from part2-zones.json — DO NOT CHANGE
  "chunks": ["c10_3", "..."],        // from part2-zones.json — DO NOT CHANGE
  "replaces": {                      // which procedural layers your zone suppresses
    "buildings": true,               // mandatory true — this is the remake
    "trees": true,
    "streetLights": true,
    "props": true
  },
  "groundOverrides": [],             // optional: [{ "chunk":"c10_3", "patches":[...] }] — terrain tweaks; keep minimal
  "authorNotes": "one paragraph: your approach, research done, edge cases"
}
```

`replaces.buildings=true` means: in your chunks, the engine hides the procedural buildings/
roofs/roads/trees/props and renders YOUR placements instead (the runtime hook does this
automatically from zones.json — you do nothing in engine code). You must therefore place
EVERYTHING your chunks need: buildings, roads (the chunk `rd` polylines re-laid with road
module objects), trees, street lights, and street props.

## 4. Per-chunk placements schema (the file the engine reads)

`public/world/part2/<zone>/chunks/cX_Y.json`:

```json
{
  "v": 1,
  "chunk": "c10_3",
  "placements": [
    {
      "ref": "walls_gates.wall.plaster.panel.pink.h220",  // catalog id — REQUIRED
      "pos": [5720.5, 412.3, -1608.2],   // WORLD meters [x, y, z], y = ground-snapped
      "rotY": 34.5,                       // degrees
      "scale": 1.0,                       // uniform, or [sx, sy, sz] — NEVER exceed 1.15 or below 0.85 (distorts PBR + LOD budgets)
      "variant": "jaipur_pink",           // variant name from recipe, or "auto" for AI-pick, or null
      "src": "b12",                       // provenance: index into the procedural chunk's `b` array this placement replaces (buildings), "rd3", "tr7", or "new" for AI-added
      "why": "haveli shell for footprint b12 — 3-floor johari-style shop house, pink per theme district a3 core"  // one-line reason — MUST be specific, appears in dossier
    }
  ]
}
```

Rules:
- Coordinates are WORLD meters, same frame as chunk data (`cm/100`), same frame as landmarks.json.
- `pos.y` MUST be the terrain height at (x, z) — never buried, never floating. Objects that
  stack (second floor on a wall panel) use the base object's declared height.
- Rotations follow the real footprint orientation of the `src` building (± a small human
  variance if the real street demands it).
- Interiors: for hero landmarks and street-level shops, place interior objects (counters,
   shelves, seating) INSIDE — visible through doors/glass. Hero landmarks get full interiors.
- Vehicles/animals: park a few in realistic spots (parked autos, scooters, a cattle cart in
  old-quarter lanes) — they are placeables too. Nothing moving yet (that is V0.5, not yours).
- Per-chunk placement count: aim to replace ≥ 90% of `src` buildings; add street-level life
  on top (signs, thelas, dustbins, power drops, awnings) — total placements typically
  1.2–1.6× the footprint count.

## 5. dossier.md — the proof of handmade work

One section per chunk, one bullet per placement GROUP (a group = the placement + its street
context). For each: the reasoning — what real-world reference you used (road name, market,
building type), why this recipe, why this variant, what you deliberately made different from
its neighbors. A reviewer (AI) will sample 25 random placements per zone and read their
dossier entries: a templated, vague, or copy-pasted reason = REJECTED (rework that chunk).

Minimum per-chunk dossier content: street character summary (2-3 sentences, grounded in the
real neighborhood), then per-building-group entries. Also record RESEARCH you did (what you
looked up about the neighborhood) and EDGE DECISIONS (what you did at zone borders).

## 6. Extending the catalog (when 5,889 objects aren't enough)

New recipes go in `public/assets/objects/catalog/handmade_<zone>/` (category
`handmade_<zone>` — your exclusive domain), following PART1-OBJECT-SPEC.md exactly:
same schema, same gates (`python3 tools/objects/qa_objects.py --category handmade_<zone>`
must exit 0), textures via the pipeline (`tools/textures/` — the Pollinations key is in
your work order), LODs via `build_lods.py`. Budgets per class still apply. These objects are
public to later zones — you are also curating the shared vocabulary, keep it clean.

## 7. QA gates (run before PR — all must pass)

```bash
python3 tools/part2/qa_zones.py --zone <zone>   # exit 0 required
npm run build                                    # exit 0 required
```

`qa_zones.py` hard gates:
- **G1 catalog-only:** every `ref` exists in index.json; every `variant` exists in that recipe.
- **G2 coverage:** ≥ 90% of the procedural buildings in your chunks have a placement with
  `src` pointing at them (demolitions allowed but must be justified in the dossier).
- **G3 physical:** no two placements' world AABBs overlap (2 cm tolerance, except declared
  stacks — wall+window share a wall plane); nothing buried (y < terrain - 2 cm) or floating
  (y > terrain + 30 cm); scale within 0.85–1.15; every chunk file's placements sit inside
  that chunk's bounds + 25 m margin.
- **G4 roads:** every `rd` polyline in your chunks is covered by road module placements
  (sampled every 10 m, ≥ 95% coverage) — Jaipur has REAL roads and they connect across
  zone borders (follow the same centerlines; the data already matches your neighbors).
- **G5 dossier:** exists, non-template (spot-checked), covers every chunk.
- **G6 handmade-ness heuristics:** flags suspicious uniformity (same object ≥ 8× within
  100 m with identical rotation; perfect grid spacing; identical variant runs ≥ 6).
  Flags = rework before PR.

Visual QA: capture at least 12 `/objectlab`-style screenshots (use the QA studio or your own
headless capture — pattern from `research/qa/part1-*/capture-stats.json`): day/golden/night ×
2 hero chunks × 2 regular chunks. Save to `research/qa/part2-<zone>/` with a stats file.

## 8. Edge stitching (zone borders)

- Roads: continue the real centerlines from the chunk data — the polylines already cross
  borders consistently. Where your road modules meet the border, the last module must end
  within 2 m of the border line so the neighbor's first module lines up.
- Rivers/drains/nallas (Dravyavati): follow the water polygons — the terrain is shared.
- If a hero landmark sits on your border, coordinate via the PR description — the
  orchestrator resolves conflicts at merge.

## 9. What the engine does with your work (runtime contract — already implemented)

`src/game/objects/part2Loader.ts` reads `public/world/part2/zones.json` (generated at merge
from your zone.json files — do NOT hand-write zones.json). For every chunk in view owned by a
part2 zone with `replaces`, the engine suppresses the procedural layers and instantiates your
placements: batched InstancedMesh per (recipe × variant), LOD by ring distance (R1=lod0,
R2=lod1, R3=lod2), frustum culled per chunk, freed when the chunk streams out. Your zone
loads progressively — a merged PR is instantly visible in the game.

## 10. PR protocol

Branch `part2/<zone>` (e.g. `part2/z07`) off latest main. Commit your exclusive paths only.
PR title: `Part2 <zone>: <name> — <N> placements`. Do NOT merge your own PR — the
orchestrator reviews (dossier sampling, gate re-runs, border checks) and merges in zone order
z01→z30. If the orchestrator requests changes, push fixes to the same branch.
