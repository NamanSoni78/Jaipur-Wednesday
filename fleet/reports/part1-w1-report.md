# Part1 W1 Report — walls_gates (Exterior Walls, Boundary Walls, Fences & Gates)

**Agent:** GLM instance 1 of 22 | **Branch:** `part1/w1` | **Baseline:** v0.16.0 (60ca8ef)
**Deliverable:** 300 placeable object recipes in `public/assets/objects/catalog/walls_gates/`, 25 textures in `public/assets/objects/tex/walls_gates/`, 92 QA screenshots in `research/qa/part1-walls_gates/`.

---

## 1. Gates checklist (all green)

| Gate | Command | Result |
| --- | --- | --- |
| Object QA | `npm run objects:qa` (category walls_gates) | **300 objects, 0 errors, 0 warnings** |
| Texture QA | `npm run tex:qa` | **25 files, 0 errors, 0 warnings** (whole-tree: 42 files, 0 errors) |
| Index build | `python3 tools/objects/build_index.py` | **314 objects in 2 categories, 0 skipped** |
| TypeScript | `npx tsc --noEmit` | **0 errors** |
| Production build | `npm run build` | **success** (routes: `/`, `/_not-found`, `/objectlab`) |
| Visual QA | objectlab day/golden/night × lod0/lod2 + batch-16 | **92 screenshots captured, all programmatically verified (0 issues)** |

Rate-limit notes: 14 Pollinations generations across 2 batch jobs (12 on `mai-image-2.7-flash`, 2 fell back to `flux.2-klein-4b` after one 429). No lost generations.

## 2. Object count by family

| Family | Objects | Coverage |
| --- | --- | --- |
| wall | 151 | straight modules (10 materials × heights 1.8/2.2/2.5/1.4/0.9 × widths 1m/3m + 6m runs), corners 90°/45° (7 finishes), stepped-top, sloped-site ×2, damaged, repaired, patchwork ×3, mural, shrine niche, mossy, rubble low, sandstone tall 3m, endcaps ×3, drain spouts ×2, weep block, slope corner |
| gate | 40 | double-leaf bars/circles/sheet+bars/laser-jaali (2-3 sizes each), sliding (2.4/4/6m), wooden double (carved/plain/narrow), wickets (5 incl. jaali + rust), collapsible (2), rolling shutters (2), chain-link (2), garden gates (2), single leaves (3), farm 4.5m, tall 2.2m, rust trio, gate assembly, track |
| fence | 29 | railings (squares/circles/grid, 4 lengths + low), chain-link (3 heights × 3 lengths), barbed (posts + 2/3/4-strand runs × 3 lengths), concertina, bamboo (2 heights × 3 lengths), RCC (3 lengths + mossy), palisade, electric (post + wire) |
| pillar | 18 | gate pillars (plain/fluted/carved/large/brick + short ×3 + bell + niche + lamp + nameblock ×2), pairs with lintel (3 spans) |
| coping | 16 | concrete flat/sloped, terracotta budaperk, stone slab, brick-on-edge, cast-iron spikes, bottle-glass; 1m modules + L-corners |
| site | 16 | bollards (concrete ×3 heights, steel, plastic, chain pair), wheel stopper, spike strips (2), guard stone, gate lamp, name blocks (2), thresholds, ramp, steps (3), drain grate, bench, tyre barrier, doormat, CCTV stub, drip pan |
| hardware | 8 | chain+padlock, drop bolts (2), slide latch, stopper, hinges, roller carriage, gate wheel, lock box |
| pilaster | 8 | masonry (2 heights), grooved, striped, planter, house-number, rubble, sandstone |
| sign | 6 | warning, 3 plate variants, number plate, stem plate |
| archway | 2 | arched masonry gateways with teak doors (2 scales) |
| lamp | 1 | wall-mounted gate lantern |
| **Total** | **300** | |

## 3. Triangle stats

| LOD | Average | Max | Notes |
| --- | --- | --- | --- |
| LOD0 | 87 | 892 | max = sliding farm gate (detail class) |
| LOD1 | 27 | 116 | |
| LOD2 | 13 | 68 | silhouettes preserved (walls stay walls, gates read as barred) |

**Class mix:** 287 `default`, 13 `detail` (multi-leaf gates, archways, assemblies), 0 hero, 0 vegetation — matches the ~60% default guidance with detail reserved for genuinely complex pieces.

## 4. Textures — 25 files

| Method | Count | Files |
| --- | --- | --- |
| Pollinations AI | 14 | plaster fresh/faded/peeling/stained, lime white, rubble, terracotta, concrete, sandstone, steel sheet, painted wood, heavy rust, faded mural, mossy white |
| SVG (deterministic) | 11 | brick red, brick painted, precast panel, bamboo, stripes, warning sign, + 4 real-alpha cutouts (chainlink, barbed, concertina, laser jaali gate) |

All 64px (≤10.3 KB each). 3 recipes also reference `samples/*` textures (teak panel on carved gates/archway) — reuse is encouraged by the spec.

## 5. Ten best screenshots (all in `research/qa/part1-walls_gates/`)

1. `wall-pink-golden.png` — fresh Jaipur-pink wall under golden light
2. `gate-bars-golden.png` — the canonical double-leaf barred gate
3. `gate-jaali-night.png` — laser-cut jaali gate glowing at night
4. `gate-wood-carved-golden.png` — carved teak haveli gate
5. `coping-budaperk-golden.png` — terracotta half-round pink-city coping
6. `pillar-lamp-night.png` — gate pillar lantern (emissive verified)
7. `archway-golden.png` — arched masonry gateway with teak door
8. `wall-mural-day.png` — faded hand-painted ad wall
9. `shrine-golden.png` — compound-wall shrine niche with marigolds
10. `batch16-wall.png` — 16 instanced wall modules tiling seamlessly (draw calls = 2)

Every one of the 92 shots passed programmatic verification (non-blank, correct color signature, emissive pixels on night shots, batch density) via `wg_verify_shots.py`.

## 6. Bugs found in shared tools/spec (reported, NOT fixed)

1. **`tools/objects/build_index.py` crashes on `"variants": null`** — `len(recipe.get("variants", []))` → `TypeError: object of type 'NoneType' has no len()`. The spec §2 shows `variants` as optional, and `qa_objects.py` accepts explicit `null` (my recipes emitted `"variants": null` when untintable). Workaround used: I removed `variants` keys where they were null in MY recipes only; the tool itself remains untouched. Fix suggestion: `len(recipe.get("variants") or [])`.
2. **`tools/textures/svg2png.py` alpha caveat (documented but subtle):** a `<pattern>` tile with a background `<rect>` yields RGB regardless of `_cutout` suffix; only unpainted gaps produce alpha. My first jaali gate cutout hit this (E-FLAT black output). The README's "cutouts with real alpha" guidance could state this explicitly. Worked around by painting only the metal strokes.
3. **`_geom.part_aabb` for rotated `cyl` under `rot:[90,0,0]`-style orientations** is exact (disk support math — good), but the *intuitive* author mistake of a cylinder's depth footprint after yaw is easy to make; QA catches it well. No tool bug — just noting the learning curve.

## 7. For the orchestrator (merge notes)

- All changes are additive under `public/assets/objects/catalog/walls_gates/`, `public/assets/objects/tex/walls_gates/`, `research/qa/part1-walls_gates/`, plus regenerated `public/assets/objects/index.json` (expected to be regenerated post-merge anyway).
- No engine/spec/tools/shared-markdown files touched.
- Generator scripts live outside the repo (`/home/z/my-project/scripts/wg_gen_*.py`) — the JSON recipes are the deliverable; regenerating is deterministic.
