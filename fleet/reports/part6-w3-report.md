# AWAITING v0.23

**Part 6 — Work Order 3 of 5 (`plan6/w3`): The Old North City (`p5w8`–`p5w13` | `z11, z13, z14, z15, z16, z17, z18` | 81 chunks)**

Phase 0 (full-resolution `1280x800` content pass on V0.22) is **COMPLETE** and ready for Phase-0 PR review (`Part6 W3 (Phase 0): Old North City — full-res content pass`). Tag `v0.23` is not yet present on `origin`, so Phase 1 (new-engine verdict pass, `>= 60` approved frames/territory on `plan6/w3-p1`) is strictly held per the engine gate.

---

## 1. Phase-0 Deliverable Checklist

| Deliverable | Path | Status |
| --- | --- | --- |
| Full-res capture harness (`1280x800` exact, `pr=1`, `rd<=900`, 1 station/page load) | `research/qa/part6-w3/capture_w3.mjs` | **DONE** |
| Exact `jw-bake --grade` ground-grade harness | `research/qa/part6-w3/grade_w3.py` | **DONE** |
| Waypoint grids (`>= 25` cameras/territory; **359 total cameras**) | `research/qa/part6-w3/waypoints-p5w{8..13}.json` | **DONE** |
| Honest baseline + after vision ledger (**36 baseline + 12 after = 48 frames**, exact `1280x800`, SHA-256) | `fleet/part6/w3/vision-ledger.jsonl` | **DONE** |
| SwiftShader full-res rig stress telemetry (feeds `plan6/w1`) | `research/qa/part6-w3/rig-stress.md` | **DONE** |
| Defect register (**17/17 CONTENT FIXED**, **6 ENGINE logged**) | `research/qa/part6-w3/defects.md` | **DONE** |
| Before/after proof pairs (**12 pairs**, 2/territory, `1280x800` native) | `research/qa/part6-w3/before_after/INDEX.md` | **DONE** |

---

## 2. QA Gate Receipts (All Green)

### A. Ground-Grade Gate (`python3 research/qa/part6-w3/grade_w3.py` — exact `jw-bake --grade` port)

| Zone | Territory | Baseline (V0.22 HEAD) | Phase-0 Fixed | Gate (`<= 1.0%`, `Ball=0`, `unk=0`) |
| --- | --- | --- | --- | --- |
| `z11` | `p5w8` | `Fmid=10.81%`, `rootF=2.70%` (FAIL) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.90%`, `rootB=0.0%`, `rootF=0.11%`, `unk=0` | **PASS** |
| `z13` | `p5w9` | `Fmid=0.0%`, `rootF=0.68%` (PASS) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.0%`, `rootB=0.0%`, `rootF=0.06%`, `unk=0` | **PASS** |
| `z14` | `p5w10` | `Fmid=2.81%`, `rootF=8.95%` (FAIL) | `Bmid=0.02%`, `Ball=0`, `Fmid=0.61%`, `rootB=0.02%`, `rootF=0.98%`, `unk=0` | **PASS** |
| `z15` | `p5w8` | `Fmid=3.80%`, `rootF=1.54%` (FAIL) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.76%`, `rootB=0.0%`, `rootF=0.22%`, `unk=0` | **PASS** |
| `z16` | `p5w11` | `Fmid=1.92%`, `rootF=0.31%` (FAIL) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.36%`, `rootB=0.0%`, `rootF=0.0%`, `unk=0` | **PASS** |
| `z17` | `p5w12` | `Fmid=0.30%`, `rootF=0.74%` (PASS) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.0%`, `rootB=0.0%`, `rootF=0.0%`, `unk=0` | **PASS** |
| `z18` | `p5w13` | `Ball=2`, `Bmid=0.24%` (FAIL) | `Bmid=0.0%`, `Ball=0`, `Fmid=0.08%`, `rootB=0.0%`, `rootF=0.16%`, `unk=0` | **PASS** |

### B. Structural, Object, TypeScript & Build Gates
- **`tools/part2/qa_zones.py`**: **7 / 7 PASS, 0 errors** (`z11`, `z13`, `z14`, `z15`, `z16`, `z17`, `z18`).
- **`tools/objects/qa_objects.py`**: **4 / 4 PASS, 0 errors, 0 warnings** across all touched namespaces (`handmade_p5w11` 14 recipes, `handmade_p5w12` 15 recipes, `handmade_p5w13` 8 recipes, `handmade_z16` 20 recipes).
- **`npm run objects:index`**: Regenerated cleanly.
- **`npx tsc --noEmit`**: **0 errors**.
- **`npm run build`**: **PASS**.
- **Scope & Ownership Audit**: Zero forbidden files touched (`src/**`, `rust/**`, `tools/**`, `public/world/heroes/**`, `package.json`, other territories untouched).

---

## 3. Content Fixes Summary (`W3-C01`–`W3-C12`)

1. **Recipe Upgrades (7 owned recipes)**:
   - `handmade_p5w11.ground.garden_lawn.a`: Replaced neon-magenta plastic spheres with naturalistic foliage beds.
   - `handmade_z16.bazaar.shophouse_3f.a` & `handmade_z16.bazaar.corner_4f.a`: Upgraded street & rear architectural facades (windows, balconies, recessed shopfronts).
   - `handmade_p5w12.bldg.pilgrim_lodge_2f.a`: Added upper-floor fenestration and deepened stone plinth for sloped terrain.
   - `handmade_p5w12.ground.kota_plaza_6x6.a` & `handmade_p5w12.bldg.hanuman_mandap.a`: Deepened stone foundations to `y=0` for ~30° hillside seating.
   - `handmade_p5w13.science.gate_arch.a`: Replaced blank white signboard with deep-blue architectural fascia and updated `bbox` to `[12.2, 7.5, 2.2]`.
2. **Surgical Chunk Kills (12 verified before/after pairs at `1280x800`)**:
   - `p5w8`: Cleared Gaitor courtyard stool/paver/vehicle clutter (`W3-C01`) and Brahmapuri mandir orphaned door, red clipping slab, and washbasin/bucket clutter (`W3-C02`).
   - `p5w9`: Removed blocking RPA north compound wall and added Jaipur Chai tapri stall, marigold pot & warm lamp (`W3-C03`); replaced pixelated neon bougainvillea block at Sarua Haveli and lifted Vespa scooter (`W3-C04`).
   - `p5w10`: Swapped cyan eucalyptus for arid Aravalli neem + added stone fort rampart wall along Nahargarh ridge (`W3-C05`); removed floating fairy lights & abrupt foreground slab at Bilal Masjid (`W3-C06`).
   - `p5w11`: Removed footpath-obstructing sapling at Pondrik Park (`W3-C07`); rotated Subhash Chowk shophouses `+180°` to face the street with active shopfronts, chai tapri stall & warm lamp (`W3-C08`).
   - `p5w12`: Rotated Galta Gate pilgrim lodges `+180°`, removed protruding kerb plank, added prasad kiosk & warm lamp (`W3-C09`); placed dressed stone retaining walls supporting the `c18_11` hillside terrace (`W3-C10`).
   - `p5w13`: Removed colliding utility box & diagonal flagpole at Science Park and added park bench & marigold planter (`W3-C11`); cleared residential washbasin/plaid mat/kitchen clutter from Goods Shed freight yard and placed yard floodlight tower cleanly beside the sidings (`W3-C12`).

---

## 4. Rig Stress Telemetry & Engine Handoff to `plan6/w1`

- **Full-res SwiftShader telemetry (`research/qa/part6-w3/rig-stress.md`, 36 baseline + 15 after captures)**:
  - Per-frame capture time: `51.0 s – 214.3 s` (median `126.5 s`); streaming settle: `32.9 s – 80.8 s` (median `54.6 s`).
  - Single-browser RSS: `771 – 905 MB` (median `831 MB`); JS Heap: `39 – 97 MB`; **0 OOMs**, **0 failures** under 1-station-per-page-load discipline (`rd <= 550–900`, `pr=1`).
- **Engine & Integration Defects Logged (`W3-E01`–`W3-E06`)**:
  - `W3-E01`: Legacy V0.11 hero GLBs (`public/world/heroes/a4.json`) still render atop `z15` Gaitor chhatris (`zone.json` needs `"heroes": true` suppression).
  - `W3-E02`–`W3-E06`: Flat day lighting, cool lavender golden hour (`t=17.5`), weak contact shadows/SSAO, flat blue-grey night ambient without streetlamp ground pools, and clay/plastic Makrana marble specular.

---

## 5. Next Step (Blocked on `v0.23`)

**AWAITING `v0.23`**: Once `plan6/w1` merges and tags `v0.23`, branch `plan6/w3-p1` from `v0.23`, re-shoot the committed 359-camera waypoint grid (`waypoints-p5w{8..13}.json`) at native `1280x800`, and deliver the Phase-1 honest verdict pass (`>= 60` approved frames per territory).

---

## 6. Quality Wave 3 — Architectural & Street-Life Polish (Post-Defect Fidelity Pass)

Beyond killing all 17 Phase-0 content defects, a dedicated Quality Wave 3 pass elevated all 6 territories at native `1280x800`:
- **Mughal Charbagh Garden (`handmade_p5w11.ground.garden_lawn.a`)**: Replaced laterite dirt & neon spheres with lush park turf, trimmed 4-quadrant hedges, marigold bloom strips, pink sandstone cross pathways, and a central water basin.
- **Galta Gate Dharamshalas (`handmade_p5w12.bldg.pilgrim_lodge_2f.a`)**: Added carved wooden ground-floor doorways, red-saffron chhajja awnings, sandstone lintels, and framed windows across side facades, plus CNG auto-rickshaw, prasad kiosk, chaat cart, and pilgrim bench.
- **Sarua Haveli Royal Crest (`handmade_z13.hero.sarua_haveli_gatehouse`)**: Replaced the smeared dark parapet signboard with a carved pink-sandstone & gilded-brass crest plaque.
- **Aravalli Biome Restoration (`z14`)**: Swapped all **361** bright cyan `eucalyptus` trees across all 15 chunks of `z14` to authentic arid Rajasthan `neem.dry_sparse` (`summer_dusty`/`winter_olive`/`monsoon_deep`), verified `0` `qa_zones.py` errors and `grade_w3.py` PASS (`rootF=0.98%`).
- **Jaipur Heritage Streetscapes & Freight Yard Life**: Replaced modern cobra LED poles with twin-globe Jaipur heritage lamps (`handmade_p5w11.street.heritage_lamp.a`), cleared lens-blocking poles at Bilal Masjid and Subhash Chowk, added active Sikar Road & Subhash Chowk bazaar life (lac bangle carts, canopy stall, vegetable cart, Royal Enfield Classic, Jaipur Chai tapri), landscaped Science Park & Gaitor/Brahmapuri courtyards, and populated Railway North Goods Shed with a painted Indian Tata goods truck, crate-loaded cargo auto, and industrial freight drums/pallets.
