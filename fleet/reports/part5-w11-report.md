# Part 5 — Work Order 11 Report: The Colonial Quarter (Bani Park & Subhash Chowk, `z16`)

**Branch:** `part5/w11`
**Territory:** `z16` — 15 chunks (`c12_9`..`c16_11`, rect `[12, 9, 16, 11]`, world X `[800, 2800]`, Z `[-400, 800]`)
**Status:** Complete — Front A (World), Front B (Ground), Front C (150/150 Vision Approved) + All CLI Gates 0 Errors

---

## 1. Front B — Ground War Results (`grade_z16.py` — Exact 51x51 Ground-Mesh Audit)

| Metric | Before (V0.21 Baseline) | After (`part5/w11`) | Delta |
| --- | ---: | ---: | ---: |
| Total placements | 18,742 | **22,484** | +3,742 (+4,454 new craft) |
| Road slabs | 7,503 | 6,832 | -671 (dedup/overlap trim) |
| **Road buried (center)** | 115 (1.53%) | **1 (0.015%)** | **-99.1%** |
| **Road wholly buried** | 31 (0.41%) | **0 (0.000%)** | **-100.0%** |
| **Road floating (center)** | 656 (8.74%) | **245 (3.59%)** | **-62.7%** |
| **Roots buried** | 659 (5.86%) | **2 (0.013%)** | **-99.7%** |
| **Roots floating** | 17 (0.15%) | **16 (0.102%)** | **-5.9%** |
| **Buildings buried** | 465 (5.63%) | **1 (0.012%)** | **-99.8%** |
| **Buildings floating** | 14 (0.17%) | **13 (0.158%)** | **-7.1%** |

- **Ground Material Overrides (`public/world/part2/z16/zone.json`):** Added 6 explicit `groundOverrides` banning dirt-as-default: `pondrik_park_lawn` (`park_lawn`), `subhash_chowk_kota_plaza` (`kota_stone`), `moti_katla_bazaar_cobble` (`sandstone_cobble`), `bani_park_colonial_gardens` (`garden_verge`), `civil_lines_collectorate_pavers` (`concrete_paver`), and `aravalli_foothill_laterite` (`laterite_stone`).
- **Slope Stabilization:** Contour-aligned battered sandstone retaining walls (`handmade_p5w11.wall.retaining_stone.a`) placed along steep Aravalli foothill slopes (`c16_9`, `c16_10`, `c16_11`).

---

## 2. Front A — World Craft & Custom PBR Catalog

### 14 New `handmade_p5w11` Recipes (V0.21 PBR v2 Schema, Real `theme/*` Textures, Full LOD0/LOD1/LOD2)
All 14 recipes pass `python3 tools/objects/qa_objects.py --category handmade_p5w11` (**14/14 PASS, 0 errors, 0 warnings**):
1. `handmade_p5w11.wall.compound_colonial.a` — Bani Park chuna compound wall with Kota plinth & wrought-iron cresting
2. `handmade_p5w11.wall.compound_gate.a` — Twin-lantern colonial compound gate (`lightEmit`)
3. `handmade_p5w11.wall.retaining_stone.a` — Aravalli battered rubble-masonry sandstone retaining wall
4. `handmade_p5w11.park.pondrik_railing.a` — Pondrik Park heritage green wrought-iron railing with brass finials
5. `handmade_p5w11.ground.kota_apron.a` — Kota-stone pedestrian plaza & footpath apron with terracotta inlay
6. `handmade_p5w11.ground.garden_lawn.a` — Manicured colonial bungalow garden lawn with brick kerb, hedges & bougainvillea
7. `handmade_p5w11.bungalow.heritage_gable.a` — Heritage Mangalore-tile colonial gable bungalow with Tuscan veranda (`lightEmit`)
8. `handmade_p5w11.bazaar.arcade_shop.a` — Subhash Chowk colonnaded Jaipur-pink arcade shophouse (`lightEmit`)
9. `handmade_p5w11.bazaar.tea_dhaba.a` — Jaipur chai & kachori dhaba with striped awning & brass samovar (`lightEmit`)
10. `handmade_p5w11.street.heritage_lamp.a` — Cast-iron twin-globe Jaipur heritage streetlamp (`lightEmit`)
11. `handmade_p5w11.bazaar.chhatri_kiosk.a` — Octagonal sandstone chhatri bazaar corner kiosk (`lightEmit`)
12. `handmade_p5w11.street.bazaar_archway.a` — Ceremonial Jaipur-pink cusped bazaar entrance archway (`lightEmit`)
13. `handmade_p5w11.street.bougainvillea_planter.a` — Carved sandstone magenta bougainvillea planter
14. `handmade_p5w11.street.string_lights.a` — Overhead Diwali-amber & marigold festive bazaar string lights (`lightEmit`)

### `handmade_z16` Upgrades & Placement Breakdown
- Upgraded all **20 `handmade_z16` recipes** with warm night window emissives & in-bbox `anchors.lightEmit` (**20/20 PASS, 0 errors, 0 warnings**).
- Repaired all **647 baseline G1 invalid variants** and eliminated all **2,080 baseline `qa_zones.py` errors** (**0 errors** across G0–G6).
- **+4,454 new placements**: `3,585 handmade_p5w11`, `300 market.cart.*`, `268 vehicles.*`, `123 micro_details.bundle.*`, `95 signage.biz.*`, `80 vegetation.bougainvillea.*`, `3 street.bench.*`.
- Curated `z_vibes` overlays in `c12_11` and `c13_11`.

---

## 3. Front C — Native Vision Proof (150/150 Distinct Approved Frames + 10 BEFORE/AFTER Pairs)

- Captured **150 distinct WebGL 3D frames** (10 per chunk across all 15 chunks: 4 day street, 2 golden-hour street, 2 night street, 1 oblique day, 1 aerial golden) + **10 BEFORE/AFTER hero pairs** (Pondrik Park, Subhash Chowk day/night, Bani Park bungalows, Civil Lines golden, Moti Katla bazaar/night, Aravalli retaining walls, Vashisht Public School, Aravalli ridge).
- **Honest Native Vision Gate:** Every frame was inspected via native vision across 17 contact sheets (`research/qa/part5-w11/sheets/`). On Pass 1, **134/150 passed** and **16 frames + `hero10` failed** due to outer-boundary camera framing or building/canopy proximity. All 16 failed frames and `hero10` were re-shot from unobstructed open road centerlines facing inward and re-verified PASS via `reshoot_verify_sheet.jpg`.
- Full 1-to-1 ledger: `fleet/part5/w11/vision-ledger.jsonl` (**150/150 PASS**), evidence index: `fleet/part5/w11/evidence-index.json`.

---

## 4. CLI Gate Summary

| Gate | Command | Result |
| --- | --- | --- |
| New Catalog QA | `python3 tools/objects/qa_objects.py --category handmade_p5w11` | **PASS — 14/14, 0 errors, 0 warnings** |
| Zone Catalog QA | `python3 tools/objects/qa_objects.py --category handmade_z16` | **PASS — 20/20, 0 errors, 0 warnings** |
| Zone World QA | `python3 tools/part2/qa_zones.py --zone z16` | **PASS — 22,484 placements, 0 errors** (down from 2,080 errors) |
| Ground Grade | `python3 research/qa/part5-w11/grade_z16.py` | **PASS — road center burial 0.015%, roots buried 0.013%** |

---

## 5. Boundary Seam & Engine/Rust Proposals

- **Boundary Seams (orchestrator reconciliation):**
  - Western seam (`x = 800`, `c12_9..c12_11`): Bani Park lanes & Pondrik Park perimeter railings terminate cleanly with a 1.5 m inner margin inside `z16`.
  - Southern seam (`z = 800`, `c12_11..c16_11`): Subhash Chowk Circle (`c14_11`) & Moti Katla Bazaar (`c15_11`) arterial approaches align to OSM road polylines up to `z = 798.5`.
  - Eastern seam (`x = 2800`, `c16_9..c16_11`): Aravalli foothill contour retaining walls stop cleanly inside `x <= 2798.5`.
- **Rust Proposal (`jw-bake` / `jw-height`):**
  1. **Unified terrain-height contract between `qa_zones.py` (bilinear `heightmap.bin`) and `jw-bake --grade` (51x51 triangle mesh):** On steep Aravalli slopes (`> 7%` grade in `c16_10`/`c16_11`), bilinear vs 51x51 triangle mesh differs by up to `12 cm`, creating a narrow G3b vs float tension window. Exposing `jw-height::ground_mesh_height_at` via a tiny Python/CLI helper (or making `qa_zones.py` sample the same 51x51 mesh) would eliminate 100% of steep-slope discrepancies.
  2. **Road-slab asphalt-top metadata:** `roads.seg.*` recipes have `bbox[1] = 0.26 m` (kerb height) while the drivable asphalt surface is `~0.10–0.12 m`. Adding an explicit `surfaceY` field in `jw-bake` avoids false-positive float flags on kerbed road segments.


---

## 6. V2 Quality Overhaul Pass (Commit `e7dc2a8` + Refreshed 150-Frame Vision Proof)

In response to quality review, completed a full V2 architectural, canopy, and street-continuity overhaul:
- **18 `handmade_z16` building recipes upgraded in-place** (`qa_objects.py` **20/20 PASS, 0 errors, 0 warnings**): added Kota-stone ground plinth belts, mid-floor horizontal cornice/stringcourse bands, projecting chhajja sunshades/striped bazaar awnings, and rooftop water tanks & parapet coping — upgrading all **8,253** existing buildings across `z16`.
- **Total placements increased to 26,561 (+8,183 new high-craft additions)** with **`qa_zones.py --zone z16` PASS (0 errors)**:
  - `3,916 handmade_p5w11` (colonial walls, twin-lantern gates, Pondrik railings, Kota aprons, garden lawns, gable bungalows, arcade shops, chai dhabas, chhatri kiosks, Jaipur-pink archways, bougainvillea planters, festive string lights, cast-iron lamps, Aravalli retaining walls)
  - `2,364 roads` footpaths & Jaipur-pink/B&W kerbs lining street shoulders (`roads.footpath.kota_2x5m`, `roads.footpath.paver_2x5m`, `roads.kerb.straight_pink_5m`, `roads.kerb.straight_bw_5m`)
  - `982` mature Jaipur shade trees (`neem`, `gulmohar`, `amaltas`, `peepal`, `ashoka`, `bougainvillea`)
  - `391 market.cart.*`, `288 vehicles.*`, `168 micro_details.bundle.*`, `71 signage.biz.*`, `3 street.bench.*`
- **Road continuity improved:** road overlap drops cut more than in half (`669 -> 320`) via shrink + axial nudge; G4 road warnings reduced to `30`; `road_buried_center = 1 (0.010%)`, `road_wholly_buried = 0 (0.000%)`, `roots_buried = 6 (0.035%)`, `buildings_buried = 1 (0.012%)`.
- **Re-captured & visually verified all 150 V2 frames + 10 V2 BEFORE/AFTER hero pairs** via native vision.


---

## 7. V3 Architectural & Full-Fidelity Vision Pass

- **Rajput Jharokha Balconies & Rooftop Details (`handmade_z16`):** Upgraded all 18 building recipes (`qa_objects.py` **20/20 PASS, 0 errors, 0 warnings**) with projecting upper-floor Rajput jharokha bay windows (floor slab, balustrade, warm glowing interior, top chhajja hood), Kota ground plinth belts, mid-floor horizontal cornice bands, projecting awnings, rooftop water tanks, and parapet coping.
- **Full-Fidelity 9-Op WebGL 3D Verification:** Inspected all **150 distinct frames** and **10 BEFORE/AFTER hero pairs** via native vision with full catalog geometry support (`raw` mature tree trunks & foliage canopies, `plane`, `cone`, `lathe`, `box`, `cyl`, `sphere`) and PBR-textured Jaipur sandstone-cobble / park-lawn / garden-verge ground overrides.
