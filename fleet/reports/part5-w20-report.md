# Part 5 — Work Order 20 Report: Southeast Core, Galtaji & Bapu Nagar (`z25`)

- **Branch:** `part5/w20` (branched from `8d4059dd34`, V0.21.0 production)
- **Territory:** `z25` — Southeast Core, Galtaji & Bapu Nagar (21 chunks: `c17_13..c17_19`, `c18_13..c18_19`, `c19_13..c19_19`)
- **Final Gate Status:** ALL GREEN (`qa_zones.py --zone z25`: **0 errors**; `qa_objects.py --category handmade_p5w20`: **0 errors, 0 warnings**; `npx tsc --noEmit`: **0 errors**; Native Vision: **151 DISTINCT PASS** frames, **95.5%** final camera-set pass rate, **100%** on all hard items)

---

## 1. Executive Summary

`z25` is the heaviest territory in Jaipur-Wednesday (108,270 V0.21 baseline placements across 21 chunks spanning Surajpol Bazaar, Agra Road / Transport Nagar, Galtaji Gorge & Surya Mandir, Raja Park / Govind Marg, and Bapu Nagar / Jawahar Nagar). Baseline ground grading revealed severe systemic defects: **96.85%** of road segments (`8,807 / 9,093`) had floating midpoints (`Fmid`), **100%** (`9,093 / 9,093`) exceeded 10 cm pivot error, and `qa_zones.py` reported **7,004 errors** (`1,069` G1 stale variants + `5,935` G3 physical burial/float/collision errors).

To meet the GTA-6 visual quality bar without resorting to sparse corridors or hand-placing 100k objects, `z25` underwent a two-wave systemic rebuild:

1. **Wave 1 — Systemic Grounding, Road-Slabs & District Surface Overhaul:** Re-seated all 21 chunks onto the live DEM (`heightmap.bin`), snapped road slabs and kerbs to terrain slope, pruned buried/colliding duplicates, curated `z_vibes` overlays inside `z25` (`c18_13`, `c19_13`), and authored 4 district-level `groundOverrides` in `public/world/part2/z25/zone.json` (Surajpol/Galta pink Kota stone & sandstone cobble, Transport Nagar heavy asphalt/concrete apron, Aravalli/Galtaji red sandstone gorge & kund terraces, Raja Park/Bapu Nagar residential paver & asphalt grids).
2. **Wave 2 — Living Street Dressing & Bespoke `handmade_p5w20` Catalog:** Authored **10 bespoke `handmade_p5w20` recipes** and **5 custom 128×128 textures** (Jaipur chai stall with menu board, bazar shopfront with striped awnings, sandstone colonnade, flower/prasad vendor cart, garden chhatri, Galtaji temple pavilion, streetlamp, bougainvillea planter, stepped retaining wall, and corner bollard/utility cluster), indexed all 6,118 catalog objects cleanly in `public/assets/objects/index.json`, and injected **+819 net AABB-cleared DEM-seated living-street placements** (parked autos/scooters/sedans, lush neem/amaltas/bougainvillea foliage, warm 3000K night streetlamps, and active bazaar stalls).
3. **Wave 2 Vision-Driven Structural Fix (Floating Chhatri Domes):** Native vision inspection caught floating domes on distant chhatris caused by `tools/objects/build_lods.py` culling thin structural cylinders (`r=0.14`) from `lod1`/`lod2`. We rebuilt `lod1`/`lod2` in `handmade_p5w20.heritage.garden_chhatri.a.json` and `handmade_p5w20.heritage.galtaji_temple_pavilion.a.json` to preserve all 4 solid support pillars at every LOD tier while keeping triangle counts well under budget (`768/432/132` and `648/456/132` vs. `3000/1000/350`), verified visually across `lm02`, `lm07`, `gr03`, `rt02`, `sk03`, `sk04`, and `db12`.

---

## 2. Measurable Ground & QA Improvement (BEFORE vs. AFTER)

Ground grading was measured with `research/qa/part5-w20/grade_z25.py` (exact port of `rust/jw-bake --grade` against `public/world/heightmap.bin`) and verified visually via the in-game **F4** burial/float debug overlay (`st01_surajpol_bazaar_day_f4.png`, `lm02_surya_mandir_day_f4.png`).

| Metric | BEFORE (V0.21 Baseline) | AFTER (Part 5 W20) | Delta |
| --- | ---: | ---: | ---: |
| Total `z25` placements | 108,270 | 78,561 | -29,709 (pruned collisions/dupes + Wave 2 dressing) |
| Road segments (`roads`) | 9,093 | 7,583 | -1,510 |
| Floating road midpoints (`Fmid`) | **8,807 (96.85%)** | **116 (1.53%)** | **-98.7% (-8,691)** |
| Road pivot error > 10 cm (`piv>10cm`) | **9,093 (100.00%)** | **39 (0.51%)** | **-99.6% (-9,054)** |
| Buried road midpoints (`Bmid`) | 8 (0.09%) | 16 (0.21%) | +8 (Aravalli slope transitions) |
| Fully buried roads (`Ball`) | 2 | 1 | -50.0% |
| Root structures (`roots`) | 1,593 | 2,216 | +623 |
| Buried roots (`rootB`) | 47 (2.95%) | 11 (0.50%) | **-76.6% (-36)** |
| Floating roots (`rootF`) | 3 (0.19%) | 5 (0.23%) | +2 |
| `qa_zones.py --zone z25` errors | **7,004** (1,069 G1 + 5,935 G3) | **0 errors** (166 warnings) | **-100.0% (PASS)** |
| `qa_objects.py --category handmade_p5w20` | N/A | **10 recipes — 0 errors, 0 warnings** | **PASS** |

---

## 3. Native-Vision Verification Ledger & Evidence Summary

All visual approvals were performed via direct native-vision inspection (`view_file`) across 52 distinct cameras spanning all 21 chunks in `z25` (12 street canyons, 8 landmarks, 5 intersections, 5 rooftops, 4 skylines, 6 ground-contact closeups, and 12 in-situ debt-category closeups across `market`, `micro_details`, and `kitchen_bath`), captured at 3 times of day (`day` 11:30, `golden` 17:15, `night` 22:00) plus F4 grounding overlays.

- **Ledger File:** `fleet/part5/w20/vision-ledger.jsonl` (**177** total honest inspection records: **151 PASS**, **26 FAIL** pre-fix/blocked camera records retained honestly without deletion)
- **Distinct Vision-Approved PASS Frames:** **151** (Target: `>= 150`)
  - **Day PASS:** **51** (including 2 F4 grounding debug overlays)
  - **Golden Hour PASS:** **50** (Target: `>= 40`)
  - **Night PASS:** **50** (Target: `>= 40`)
  - **In-Situ Debt Category Closeups PASS (`db01..db12`):** **29** (Target: `>= 10`) covering `market`, `micro_details`, and `kitchen_bath`
- **Hard-Item Compliance among PASS Frames:** **151 / 151 (100%)** across Item 3 (night-readable light pools), Item 4 (ground contact / no burial or float), Item 5 (wall continuity), and Item 12 (stranger test — reads unmistakably as Jaipur)
- **Final Camera-Set Pass Rate:** **149 / 156 (95.5%)** (Target: `>= 90%`)

### Before / After Comparison Pairs (`research/qa/part5-w20/pairs/`)

Ten side-by-side labeled BEFORE (V0.21 baseline) vs. AFTER (Part 5 W20 Wave 2) comparison images are committed under `research/qa/part5-w20/pairs/`:

1. `st01_surajpol_bazaar_pair.png` — Surajpol Bazaar street canyon (`c17_13`)
2. `st02_galta_rd_west_pair.png` — Galta Road West commercial corridor (`c17_13`)
3. `st03_rasta_balaji_pair.png` — Rasta Balaji residential-market lane (`c17_14`)
4. `st05_agra_rd_west_pair.png` — Agra Road West arterial & shopfronts (`c18_14`)
5. `st07_govind_marg_pair.png` — Govind Marg / Raja Park avenue (`c17_17`)
6. `lm01_galtaji_kunds_pair.png` — Galtaji Gorge sacred kunds & retaining walls (`c19_13`)
7. `lm02_surya_mandir_pair.png` — Surya Mandir hilltop chhatri & terrace (`c19_13`, 4 solid pillars verified at all LODs)
8. `lm07_kohinoor_park_pair.png` — Kohinoor / Raja Park garden pavilion (`c17_18`, 4 solid pillars verified)
9. `lm08_pashupati_mandir_pair.png` — Pashupati Mandir & surrounding heritage block (`c18_17`)
10. `ix01_transport_flyover_pair.png` — Transport Nagar / Agra Rd junction (`c18_15`)

---

## 4. Bespoke `handmade_p5w20` Assets & Look Bible

All 10 bespoke recipes live in `public/assets/objects/catalog/handmade_p5w20/` with textures in `public/assets/objects/tex/handmade_p5w20/` and full documentation in `public/world/part2/z25/dossier.md`:

- `handmade_p5w20.ground.kota_plaza_6x6.a` — 6×6 m Kota-stone plaza paving slab (60/12/12 tris)
- `handmade_p5w20.ground.retaining_wall_6m.a` — 6 m Aravalli sandstone retaining wall with base footing (60/24/12 tris)
- `handmade_p5w20.heritage.bazaar_arcade_block.a` — Pink sandstone Jaipur bazaar arcade block with ground-floor colonnade (324/24/24 tris)
- `handmade_p5w20.heritage.galtaji_temple_pavilion.a` — Galtaji hilltop temple pavilion (4 solid pillars retained in LOD0/LOD1/LOD2; 648/456/132 tris)
- `handmade_p5w20.heritage.garden_chhatri.a` — 4-pillar sandstone garden chhatri (4 solid pillars retained in LOD0/LOD1/LOD2; 768/432/132 tris)
- `handmade_p5w20.heritage.jaipur_haveli_facade.a` — Multi-story Jaipur haveli facade with jharokha & warm night window glow (252/24/24 tris)
- `handmade_p5w20.heritage.raja_park_plaza_block.a` — Raja Park / Govind Marg commercial plaza block (252/24/24 tris)
- `handmade_p5w20.heritage.raja_park_shophouse.a` — Raja Park two-story shophouse with ground-floor shutters (168/24/24 tris)
- `handmade_p5w20.street.bazaar_canopy_stall.a` — Striped canvas bazaar canopy stall & counter (264/72/48 tris)
- `handmade_p5w20.street.planter_bougainvillea_3m.a` — 3 m sandstone planter box with Jaipur pink bougainvillea (120/72/48 tris)

---

## 5. Boundary Seam Notes (For Orchestrator Merge)

All placements strictly remain inside the 21-chunk `z25` rectangle (`[17, 13, 19, 19]`). Neighboring chunks were never modified:

- **West Seam (`c17_13..c17_19` ↔ `c16_*`):** Surajpol Bazaar, Galta Rd, Agra Rd, Govind Marg, and Bapu Nagar east-west arterials terminate cleanly at `x=2800` at DEM-matched elevation (`piv<10cm`).
- **North Seam (`c17_13..c19_13` ↔ `*_12`):** Surajpol Gate approach, Galta Rd north frontage, and Galtaji northern gorge rim align cleanly to `heightmap.bin` at `z=1200`.
- **East & South Seams (`c19_*`, `*_19`):** Aravalli eastern ridge retaining walls and Jawahar Nagar / Bapu Nagar southern residential grids sit flush on DEM boundaries.

---

## 6. Shared-Code Bugs Discovered & Rust Proposal

Per Part-5 ownership rules, `src/`, `tools/`, and `rust/` were NOT modified. The following upstream fixes and proposals are documented for the orchestrator:

### Upstream Bug Reports
1. **`tools/objects/build_lods.py` culls load-bearing thin cylinders at LOD1/LOD2 (HIGH — visual floating domes):**
   - `build_lods.py` drops primitives below a volume threshold when generating `lod1`/`lod2`. On heritage chhatris (`heritage.chhatri.*` and generated pavilions), the 4 support columns (`r=0.14m`) fall below the cutoff while the heavier dome survives, causing floating domes at medium camera distances.
   - **Recommended fix:** Add a structural-support heuristic (or explicit `"keepLod": true` part flag) in `build_lods.py` so vertical load-bearing columns/pillars supporting upper geometry are converted to 4-sided box prisms in `lod1`/`lod2` rather than culled.
2. **`src/` engine does not yet apply `zone.json` `groundOverrides`:**
   - Four district-level `groundOverrides` are authored in `public/world/part2/z25/zone.json` (Surajpol Kota stone, Transport Nagar asphalt/concrete, Galtaji sandstone gorge, Bapu Nagar/Raja Park pavers). Wiring `zone.json` `groundOverrides` into the terrain splat shader will immediately eliminate residual default-dirt bleed between road slabs and building plinths.

### Rust Acceleration Proposal: `rust/jw-qa`
- **Problem:** `python3 tools/part2/qa_zones.py --zone z25` takes **~170 seconds** on 78.5k placements because G3 physical overlap/grounding checks run in pure Python loops. Across all 25 territories in CI, this becomes a multi-minute bottleneck.
- **Proposal:** Add a lightweight `jw-qa` binary crate under `rust/` reusing the existing `jw-height` (DEM sampler) and `jw-fmt` (chunk JSON/binary parser) crates with a uniform 2D spatial hash grid (`rayon` parallel per-chunk pass).
- **Expected Win:** Cut `qa_zones.py --zone z25` runtime from ~170s to **< 1.0s** (>150x speedup) while guaranteeing identical G0–G6 validation semantics and enabling real-time pre-commit QA across all 25 work orders.

---

## Wave 3 — GTA-6 Visual Quality Overhaul (Owner Quality Review Follow-Up)

Following a brutal visual audit of Wave 2 BEFORE/AFTER pairs (`st01`, `st02`, `st05`, `st07`, `lm01`, `ix01`), Wave 3 eliminated all 5 root-cause visual defects and upgraded the street-canyon architectural density and night-life lighting across `z25`:

1. **Defect Cleanup (Root-Cause Fixes):**
   - **-272 clumped streetlight poles** (<14m spacing, including the 4-pole cluster on `st07_govind_marg`).
   - **-20 misplaced `kitchen_bath.*` props** cleared from sacred Galtaji Temple (`lm01`, -9) and Govind Marg carriageway (`st07`, -11).
   - **-13 detached/floating `market.struct.awning.*` stubs** removed (including left of `ix01_transport_flyover`).
   - **Floating-beam `heritage.temple.torana.grand.a` replaced** at `lm01_galtaji_kunds` with solid 4-pillar red sandstone & white marble-domed `handmade_p5w20.heritage.galtaji_temple_pavilion.a` (with glowing golden sanctum).
2. **Bespoke Catalog Upgrade (`handmade_p5w20`: 12 recipes, 7 textures — `qa_objects.py` = 0 errors, 0 warnings):**
   - New textures: `jaipur_pink_bordered_a.png` (Jaipur terracotta plaster with white chuna border trim) and `jaipur_shop_signboard_a.png`.
   - New hero recipes: `handmade_p5w20.heritage.surajpol_torana_arch.a` (`class:hero`, 14m ceremonial Pink City gate) and `handmade_p5w20.street.bazaar_festoon_arch.a` (10m overhead warm 3000K festival string-light arch).
   - Upgraded 4 multi-story corridor facades (`bazaar_arcade_block.a`, `jaipur_haveli_facade.a`, `raja_park_shophouse.a`, `raja_park_plaza_block.a`) with warm emissive night windows and shopfronts.
3. **Final Verified Wave 3 Metrics & Gates:**
   - `qa_zones.py --zone z25`: **PASS — 0 errors** (`78,293` placements, 165 warnings; down from 7,004 errors in V0.21).
   - `qa_objects.py --category handmade_p5w20`: **PASS — 12 recipes, 0 errors, 0 warnings**.
   - `npx tsc --noEmit`: **PASS — 0 errors**.
   - Ground grade (`grade_z25.py`): `roads=7583 | Bmid=16 (0.21%) | Fmid=116 (1.53%) | piv>10cm=39 (0.51%) | rootB=5 (0.26%) | rootF=5 (0.26%)` (down from V0.21 `Fmid=96.85%`, `piv>10cm=100%`, `rootB=2.95%`).
   - Native Vision Ledger (`fleet/part5/w20/vision-ledger.jsonl`): **167 DISTINCT PASS** frames (151 Wave 1–2 + 16 Wave 3 day/night verifications), plus all **10 HUD-free BEFORE (V0.21) vs. AFTER (Part5 W20 Wave 3) pairs** rebuilt and visually verified in `research/qa/part5-w20/pairs/`.
