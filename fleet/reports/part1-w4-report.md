# PART 1 — W4 REPORT: Rooftop World

**Agent:** GLM work order 4 of 22 · **Category:** `rooftop` (exclusive) · **Branch:** `part1/w4`
**Baseline:** v0.16.0 (60ca8ef) · **Deliverable:** 322 placeable objects + 29 textures, QA 0/0.

## Gates (all green)

| gate | command | result |
| --- | --- | --- |
| recipes | `npm run objects:qa -- --category rooftop` | **322 recipes — PASS (0 errors), 0 warnings** |
| textures | `npm run tex:qa -- --category rooftop` | **29 files — 0 errors, 0 warnings** |
| lods | `python3 tools/objects/build_lods.py --category rooftop` | 322/322 already had (hand-authored) lods |
| index | `python3 tools/objects/build_index.py` | 336 objects in 2 categories (14 samples + 322 rooftop), 0 skipped |
| types | `npx tsc --noEmit` | 0 errors |
| build | `npm run build` | success (5/5 static pages) |

## Object count by family (322 total, 732 color variants)

| family | count | family | count | family | count |
| --- | --- | --- | --- | --- | --- |
| tank (Sintex universe) | 48 | combo (junction props) | 45 | parapet | 34 |
| solar (PV + ETC) | 22 | mom (stair rooms) | 16 | dish (C-band/offset) | 13 |
| kit (bundles) | 13 | pot (incl. matka) | 10 | ac (outdoor units) | 10 |
| cooler (desert + water) | 10 | terrace (tiles/decals) | 10 | mast (TV/booster) | 9 |
| pipes (plumbing) | 8 | clothesline | 6 | kitchen (shelter/chulah) | 6 |
| drying (racks/mats) | 6 | coop (khooti) | 4 | gen (gensets) | 4 |
| bird (decoys/spikes) | 3 | stair (cages) | 4 | vent (turbo/cowl) | 5 |
| antenna/skylight/shelter/misc | 15 | | | | |

## Tri stats (exact `_geom` mirror)

- LOD0: avg 225 / max 1284 (hero kits) tris
- LOD1: avg 61 / max 396 tris
- LOD2: avg 32 / max 252 tris
- **Class mix:** 179 `class:default` (56%) · 141 `class:detail` (44%) · 2 `class:hero`
  (kit.home.full, kit.hostel — full-roof compositions, justified in notes)
- All 322 objects have hand-tuned LOD1+LOD2 (not auto-generated); every geometry
  validated against the repo's exact QA mirror in-process before writing.

## Textures — 29 new (17 SVG + 12 AI Pollinations)

**SVG (geometric, tile-safe, deterministic):** jaali_diamond_cutout, parapet_lattice_cutout,
coop_mesh_cutout, shade_net_cutout, solar_poly_a, solar_mono_a, solar_mono_dusty_a,
terrace_kota_a, terrace_mosaic_a, terrace_oxide_a, wp_patch_a, tin_corrugated_a, dish_mesh_a,
ac_fan_a (32px), ac_louver_a (32px), vent_louver_a (32px), tank_label_a.

**AI (`microsoft/mai-image-2.7-flash`, seeds logged in manifest):** plastic_tank_a,
plastic_tank_algae_a, bamboo_pole_a, concrete_worn_a, brick_exposed_a, canvas_tarp_a,
woodwool_pad_a, paint_faded_a, clay_pot_a, chataai_a, gravel_coba_a, steel_galv_a —
12/12 OK on flash, zero fallbacks needed, no rate-limit pauses (single batch, auto-paced).
Heavy reuse of `samples/*` textures (plastic_worn_a, rust_metal_a, paint_worn_a, plaster_pink_a,
teak_panel_a, fabric_weave_a, steel_brush_a, jaali_lattice_cutout) for batching + memory.

## Visual QA — 18 screenshots in `research/qa/part1-rooftop/`

day/golden/night × lod0/lod2 + batch16 (16 instances, 4 draw calls) + 2 kit bundles +
AC night + coop mesh. SwiftShader WebGL via the Task-B capture pattern
(`capture_w4.mjs`, `__OBJECTLAB__.ready` wait, stats JSON). **VLM-reviewed** —
findings and fixes:
1. Solar panels rendered flat black → **fixed**: dark tint colors (#101014) crushed the
   cell-grid texture; switched to light multiplicative tints + metalness 0.55→0.1
   (no env map → metal renders black). Day close-up confirms cell grid + busbars.
2. Mandir dome read as floating → **fixed**: thin r=0.03 columns invisible at render
   distance; thickened to 0.045 + added the missing chhatri entablature ring.
3. Night bulbs read as flat white dots → **fixed**: warmer emissive (#ffc46a @3.4);
   now reads as glowing warm points (game bloom adds the halo).
4. Tank/C-band dish/merlons/coop mesh verified clean (grounded, shadowed, no floating
   geometry, wire mesh renders see-through).

**Generator provenance** — the whole catalog is reproducible from
`research/qa/part1-rooftop/generator/` (rc.py framework + 9 family modules + frags.py
composition + texgen.py SVG authoring + jobs_ai.json). Every object was validated with
the repo's own `tools/objects/_geom.py` mirror in-process before writing, so the hard
gate passed on first run by construction.

## Bugs found in shared tools/spec (reported, NOT fixed)

1. `qa_objects.py` warns `profile y values are not ascending` for lathe profiles whose
   final closing point shares the top y (e.g. `...,[0.32, h],[0, h]` used to cap the
   surface). Two identical adjacent y values are a legitimate cap, not a degenerate
   profile — the warning pushed us to add +1 mm spacers everywhere. Suggest treating
   equal-y at the final point as valid.
2. `build_lods.py` auto-LOD would drop alphaTest cutout planes at LOD1/LOD2 (plane
   volume 0.001·w·h vs wall volume) — the sample gold objects also hand-author lods, so
   this only bites agents who rely on the auto-LOD path with cutout-heavy objects.
3. Spec §3 says extrude caps are "fan triangulated from vertex 0" — concave kangura
   shapes triangulate correctly only when kept near-convex; worth a sentence in the spec
   so agents don't get twisted caps.

## Notes for the orchestrator / Part-2 agents

- **Kit bundles** (13): `rooftop.kit.*` drop whole believable roof arrangements (home,
  hostel, pump station, kitchen, antenna farm, pigeon keeper, washing station, heritage
  edge, shaded solar...). Combo objects (45) are the pairings real roofs are made of.
- All single tanks take the 5 real Sintex colours as variants (black/green/blue/white/
  yellow) — Part-2 should randomize variants per placement.
- Parapet modules are 2 m repeat units (2.04 m with coping) sized for edge tiling.
- Mom-room variants use the 6-colour Jaipur paint palette; brick versions have their own.
- Emissive objects (bulb pole, bulb string, festival bulbs) expose `lightEmit` anchors.
- `rooftop/plastic_tank_a` is neutral grey so colour variants multiply cleanly — the
  same trick as the gold sample.
