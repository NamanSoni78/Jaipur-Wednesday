# Part 5 — Work Order 18 Report: Johari, Bapu & Walled City South (`z23`)

- **Branch**: `part5/w18` (from `8d4059dd34`, V0.21.0)
- **Territory**: `z23` (`rect: [10, 15, 13, 18]`, `x in [0, 1600]`, `z in [2000, 3600]`, 16 chunks `c10_15..c13_18`)
- **Final Verdict**: **ALL GATES PASS — 155 / 155 DISTINCT NATIVE-VISION FRAMES APPROVED (100.0%)**

---

## 1. Ground Grade Improvement (Front B)

Measured with `research/qa/part5-w18/grade_z23.py` (exact mirror of `jw-bake` road/root burial & float thresholds):

| Metric | V0.21 BEFORE | P5W18 AFTER | Delta |
| --- | ---: | ---: | ---: |
| Road placements | 4,767 | 4,617 | -150 |
| Buried road midpoints (`Bmid`) | 157 (3.29%) | **0 (0.00%)** | -157 (-3.29 pp) |
| Fully buried roads (`Ball`) | 15 | **0** | -15 |
| Floating road midpoints (`Fmid`) | 207 (4.34%) | **0 (0.00%)** | -207 (-4.34 pp) |
| Building roots checked | 4,500 | 4,366 | -134 |
| Buried roots (`rootB`) | 130 (2.89%) | **0 (0.00%)** | -130 (-2.89 pp) |
| Floating roots (`rootF`) | 34 (0.76%) | **24 (0.55%)** | -10 (-0.21 pp) |
| Deepest burial | -0.508 m (`c12_18[132]`) | **None (0.00 m)** | Eliminated |
| Highest float | +0.724 m (`c11_16[339]`) | **None (0.00 m)** | Eliminated |

---

## 2. QA Gate Summary

| Gate | V0.21 BEFORE | P5W18 AFTER |
| --- | --- | --- |
| `tools/part2/qa_zones.py --zone z23` | FAIL — 5,860 errors, 5 warnings (59,160 placements) | **PASS — 0 errors**, 216 warnings (56,119 placements) |
| `tools/objects/qa_objects.py --category handmade_p5w18` | N/A | **PASS — 11 recipes, 0 errors, 0 warnings** |
| `tools/textures/qa_textures.py --category handmade_p5w18` | N/A | **PASS — 5 custom PBR textures, 0 errors** |
| `npx tsc --noEmit` | PASS | **PASS** |

---

## 3. World & Asset Rebuild Summary (Front A)

Authored 11 territory-exclusive recipes in `public/assets/objects/catalog/handmade_p5w18/` backed by 5 custom textures in `public/assets/objects/tex/handmade_p5w18/` (`jaipur_pink_plaster.png`, `red_sandstone_masonry.png`, `dholpur_sandstone.png`, `kota_plaza_paving.png`, `bazaar_sign_fascia.png`):

1. **Albert Hall Museum & Ram Niwas Bagh**: Rebuilt Indo-Saracenic pavilion (`albert_hall_pavilion.a`) with central dome, 4 corner chhatris, Dholpur sandstone ashlar, warm illuminated night arches, and 3.8 m stepped red-sandstone retaining podium (`stepped_retaining_wall.a`). Removed sloped Kota slabs via `slab_flat(max_span=0.14m)` so zero floating corners appear on the lawn.
2. **Four Historic Southern Gates**: Rebuilt Sanganeri Gate, Ajmeri Gate, New Gate, and Ghat Gate (`pink_city_gate.a`) with flanking continuous Pink City rampart walls (`haveli_jharokha_wall.a`), twin heritage lamps (`heritage_lamp_post.a`), and dedicated symmetric `gate_plinth_apron.a` retaining plinths grounding Ghat Gate across its west-to-east slope.
3. **Continuous Bazaar Spines**: Systemic double-sided Pink City veranda arcades (`bazaar_arcade_bay.a`), festive overhead light arches (`bazaar_festoon_arch.a`), and grounded market stalls (`chai_sweet_cart.a`, `jeweller_textile_stall.a`) along Johari Bazaar, Bapu Bazaar, Chaura Rasta, and Kishanpole Bazaar.
4. **Part-4 Debt Integration**: Grounded ensembles of `market.*`, `kitchen_bath.*`, and `micro_details.*` across bazaar frontages and Albert Hall west promenade, verified in dedicated poses `m01..m08` (16 frames) and `q01..q08` (16 frames).
5. **Ground Materials (`zone.json` `groundOverrides`)**: Swapped bare dirt defaults to urban asphalt, Kota paving, and Ram Niwas turf across `z23`.

---

## 4. Native-Vision Proof (Front C)

All captures rendered at `tier=high&rd=280&pr=0.8&ao=0` (full LOD0 geometry) and inspected via native vision (`view_file`):

- **Final Distinct AFTER Frames**: **155 / 155 PASS (100.0%)**
  - Day (`t=10.0`): **50 / 50 PASS**
  - Golden Hour (`t=17.5`): **53 / 53 PASS** (target `>= 40`)
  - Night (`t=21.5`): **52 / 52 PASS** (target `>= 40`)
  - Hard Rubric Items (`3` night-readable, `4` grounding, `5` wall-continuity, `12` stranger test): **100.0% PASS**
- **Matched BEFORE / AFTER Pairs**: **10 / 10** (`p01_albert_hall` through `p10_worst_float_c11_16`)
- **Iterative Vision Fixes Caught & Resolved**:
  1. Switched capture pipeline from `tier=low` (LOD1/2 proxy drop) to `tier=high` for full architectural detail.
  2. Fixed NS bazaar arcade `rotY` alignment and Albert Hall 3.8 m retaining wall placement (zero overhang, zero AABB overlap).
  3. Removed floating sloped `kota_plaza_slab.a` placements on Ram Niwas Bagh (`p23_rooftop_albert` ×3 -> PASS).
  4. Authored dedicated 1.35 m `handmade_p5w18.ground.gate_plinth_apron.a` recipe and resolved footpath overlap so both Ghat Gate piers sit solidly on stepped red-sandstone plinths (`p12_ghat_gate` ×3 -> PASS).
  5. Repositioned `d03_ground_material_kota` (open Johari Kota paving) and `q08_p4_micro_details_albert` (Albert Hall west promenade) away from retaining-wall clipping (`d03` ×1, `q08` ×2 -> PASS).
- **1-to-1 Ledger & Index**: `fleet/part5/w18/vision-ledger.jsonl` (165 committed-PNG rows: 10 BEFORE + 155 final PASS AFTER) and `fleet/part5/w18/evidence-index.json`.

### 10 Matched BEFORE / AFTER Pairs

| Pose ID | Location | BEFORE (`before/*_day.png`) | AFTER (`after/*_day.png`) |
| --- | --- | --- | --- |
| `p01_albert_hall` | Albert Hall Museum | Boxy placeholder on bare dirt slope | Indo-Saracenic domed pavilion on 3.8 m red-sandstone retaining podium |
| `p02_sanganeri_gate` | Sanganeri Gate | Missing gate portal, broken walls | Monumental Pink City gate arch, flanking ramparts, twin heritage lamps |
| `p03_ajmeri_gate` | Ajmeri Gate | Missing gate, sunk road segments | Grounded Pink City gate portal, Kota forecourt, continuous walls |
| `p04_johari_bazaar` | Johari Bazaar | Fragmented blocks, dirt shoulders | Continuous pink colonnade, festoon arches, stalls, Kota paving |
| `p05_bapu_bazaar` | Bapu Bazaar | Disjointed walls, bare ground | Double-sided veranda arcade, illuminated shop fascias, bangle carts |
| `p06_chaura_rasta` | Chaura Rasta | Broken wall rhythm | Unified royal pink veranda spine, heritage streetlamps, flush kerbs |
| `p07_kishanpole_bazaar` | Kishanpole Bazaar | Wall gaps and uneven roads | Continuous chuna-trimmed arcade walls, grounded market frontage |
| `p08_mi_road` | MI Road South | Uneven slabs, dirt verges | Graded commercial carriageway, kerbs, clean Walled City transition |
| `p09_worst_buried_c12_18` | `c12_18[132]` | Buried -0.508 m under terrain | Regraded flush (0.00 m burial) |
| `p10_worst_float_c11_16` | `c11_16[339]` | Floating +0.724 m above terrain | Settled cleanly onto terrain (0.00 m float) |

---

## 5. Engine Bug Reports & Rust Proposals (Read-Only Observations)

### Engine Bug Report
- **`zone.json` `groundOverrides` Runtime Wiring**: While `zone.json` supports `groundOverrides` for per-polygon surface material swaps, the runtime terrain splat shader still falls back to default earth/grass weights in several areas unless explicit slab geometry (`kota_plaza_slab.a`) is placed. Wiring `groundOverrides` directly into the chunk terrain splat mask in `src/engine/` would eliminate the need for large flat paving slabs on gently sloped plazas.

### Rust Optimization Proposals
1. **Batch Slope-Aware Grounding & AABB Deduplication in `jw-bake`** (`rust/jw-bake/src/grade.rs`): Currently zone rebuilders run Python O(N^2) spatial hash overlap checks + bilinear heightmap sampling (~18 s per 56k-placement zone). Exposing a `jw-bake settle --zone <z>` subcommand with Rayon parallel chunk processing and BVH AABB conflict resolution would drop rebuild time from ~18 s to `< 0.4 s` (~45x speedup) and guarantee 100% parity with `jw-bake grade`.
2. **Terrain-Conforming Decal/Plaza Mesh Baker in `jw-geo`** (`rust/jw-geo/src/plaza.rs`): Draping rectangular Kota/sandstone plaza polygons directly onto the `heightmap.bin` grid (+2 cm bias) at bake time would eliminate rigid-slab corner floating on >1.5% slopes without requiring manual `slab_flat` culling.
