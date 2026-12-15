# Part 5 — Work Order 21 Report: Ajmer Road & Science Park West (`z26`) + `vehicles` Catalog

**Branch:** `part5/w21` (branched from V0.21.0 production `31adafc`)
**Territory:** `z26` — Ajmer Road & Science Park West (`15` chunks: `c0_14..c4_16`, `x ∈ [-4000, -2000]`, `z ∈ [1600, 2800]`)
**Shared Category Ownership:** `public/assets/objects/catalog/vehicles/**` + `public/assets/objects/tex/vehicles/*` (`185` recipes)
**In-Situ Part-4 Vision Debt:** `kitchen_bath`, `micro_details`, `market` props verified in-situ across `z26` (`>= 10` closeups)

---

## 1. Work Plan

1. **Baseline & Diagnostics (Done):**
   - Clone repo, branch `part5/w21`, read all §2 specs/dossiers.
   - Run `qa_zones.py --zone z26`, `qa_objects.py --category vehicles`, and exact `jw-height` grade mirror (`research/qa/part5-w21/grade_z26.py`, since `cargo` is unavailable in this VM).
   - Capture BEFORE baseline frames across all major corridors, landmarks, intersections, kerb seams, and east skyline.
2. **Vehicles Catalog Rebuild (`185` recipes):**
   - Upgrade all 185 recipes under `public/assets/objects/catalog/vehicles/**` and `public/assets/objects/tex/vehicles/*` to GTA-6-grade Indian proportions, multi-part silhouettes, grounded `y = 0` wheelbases, night-readable headlight/taillight emissives, 3–6 realistic color/wear variants, and rebuilt LOD1/LOD2.
   - Validate with `qa_objects.py --category vehicles`, `qa_textures.py`, `npm run objects:index`, and native-vision inspection.
3. **Ground War & `z26` Territory Rebuild (`15` chunks):**
   - Fix road slab vertical datum (`top = 0.12 m` in V0.21 `roads.seg.*`) and split steep-slope 10 m slabs into grade-hugging 5 m segments with retaining walls/kerbs so buried/floating road slabs drop from **99.96%** to **`<= 1%`**.
   - Snap all rooted placements (`vegetation.*`, `vehicles.*`, `lights.post.*`, `handmade_*.bldg.*`) cleanly to `hf.ground(x, z)` so root burial/float drops from **2.79%** to **`0%`**.
   - Resolve all **1,440** G3a overlap errors in `qa_zones.py --zone z26` to **`0 errors`**.
   - Author `groundOverrides` in `zone.json` AND place physical paved aprons, Kota stone plazas, paver sidewalks, kerbs, retaining walls, and continuous compound walls + gates using new `handmade_p5w21` recipes (banning bare dirt/wasteland gaps).
   - Upgrade hero setpieces (Ajmer Road 4-lane + Metro Orange Line viaduct, Science Park West Planetarium plaza, Kanvar Kanan Park walkways/perimeter, Bassi ke Baag Balaji Mandir courtyard & continuous compound wall, Ram Mandir Bazaar night shopfronts).
   - Add night emissive life (shopfront fascias, warm glowing windows, street-light pools, dhaba/chai string lights), street-parked rebuilt vehicles, and in-situ Part-4 debt props (`market`, `kitchen_bath`, `micro_details`).
   - Curate `z_vibes` inside `z26` chunk rect and update `public/world/part2/z26/dossier.md`.
4. **Vision Verification Loop (`>= 150` DISTINCT PASS, `>= 300` inspected, `>= 90%` final pass rate):**
   - Capture full fixed grid (`53+` cameras × `3` ToD = `159+` distinct frames, `>= 45` night, `>= 45` golden).
   - Inspect every frame with native vision, log 1-to-1 to `fleet/part5/w21/vision-ledger.jsonl`, fix FAILs, re-capture same camera, re-inspect until all hard gates hold.
   - Commit 10 best before/after pairs and run all §8 QA gates before opening PR.

---

## 2. Baseline Metrics (BEFORE — V0.21.0)

### 2.1 QA Gate Baselines
- `python3 tools/part2/qa_zones.py --zone z26`: **FAIL — 1,440 G3a overlap errors, 0 warnings** (`13,833` placements; G0/G1/G2/G4/G5/G6 = 0 errors; 2,919/2,919 buildings = 100%).
- `python3 tools/objects/qa_objects.py --category vehicles`: **PASS — 185 recipes, 0 errors, 0 warnings** (audit: 34/185 recipes lack emissive headlights/taillights; several boxy silhouettes and stretched wheel textures observed in-world).
- `python3 tools/objects/qa_objects.py --category handmade_z26`: **PASS — 19 recipes, 0 errors, 0 warnings**.

### 2.2 Ground Grade Baseline (BEFORE — exact `jw-height::grade()` math)
| Metric | BEFORE (V0.21.0) | Target |
| --- | --- | --- |
| Total placements (`z26`) | 13,833 | Rebuilt & overlap-free |
| Road slabs checked | 4,944 | All `roads.seg.*` |
| Road slabs buried (center `< -0.01 m`) | 7 | `<= 1%` |
| Road slabs buried (edge `< -0.01 m`) | 2,280 (46.1%) | `<= 1%` |
| Road slabs floating (`> +0.18 m`) | 4,927 (99.7%) | `<= 1%` |
| **Road slabs bad (buried OR floating)** | **4,942 (99.96%)** | **`<= 1%`** |
| Road slab delta range | `[-1.413 m, +1.928 m]` | `[-0.01 m, +0.18 m]` |
| Rooted placements checked | 6,301 | All veg/veh/lights/bldgs |
| Rooted buried (`< -0.12 m`) | 130 (2.06%) | `0%` |
| Rooted floating (`> +0.18 m`) | 46 (0.73%) | `0%` |
| **Rooted bad (buried OR floating)** | **176 (2.79%)** | **`0%`** |
| Rooted delta range | `[-0.406 m, +0.429 m]` | `[-0.12 m, +0.18 m]` |

### 2.3 BEFORE Visual Audit Summary (Native Vision)
- **Ajmer Road (`s02`, `cu02`)**: Road slabs sit too high (`+0.24 m` datum) with exposed edges, abrupt ends onto bare terrain, zero shoulders/verges/compound walls/sidewalk continuity.
- **Science Park West (`s08`)**: Vast empty concrete expanse around Planetarium pavilion with zero plaza paving, walkways, landscaping, or boundary walls.
- **Balaji Mandir (`s11`)**: Fragmented brick wall stubs with huge gaps on bare grey ground; foreground blue scooter has boxy silhouette and stretched wheel texture.
- **Kanvar Kanan Park (`s12`)**: Isolated floating stone tiles on grass, no continuous paved walkways or perimeter boundary wall.
- **Slopes (`i02`, smoke test)**: Flat 10 m road slabs form buried/floating staircases on sloped terrain, partially swallowed by bare dirt.

---

## 3. Running Log
- **Milestone 1 (Baseline):** Cloned repo, verified Node 22 dev server on port 3021, built `grade_z26.py`, `cameras.json`, `capture_w21.py`/`capture_w21.mjs`, captured and vision-inspected BEFORE baseline frames.
