# Part 4 — Work Order 8 Report (`furniture`)

**Branch:** `part4/w8`  
**Scope:** `public/assets/objects/catalog/furniture/**/*.json` (403 recipes across 37 sub-families), `public/assets/objects/tex/furniture/*.png` (37 textures)  
**Vision Ledger:** `fleet/part4/w8/vision-ledger.jsonl` (**1,043** distinct frames inspected)  
**QA Evidence:** `research/qa/part4-w8/` (**58** hero PNGs, all ≤200 KB, 1-to-1 matched to ledger, plus `capture_w8.mjs`)

---

## 1. Executive Summary & Hard Gate Verification

Every single one of the **403** furniture recipes was rendered in `/objectlab` (SwiftShader WebGL, `1280×800`, `refcube=1`, LOD0) and personally inspected with native vision across DAY and GOLDEN/NIGHT lighting. **98 assets** failed initial visual inspection (204 FAIL frames logged), were rebuilt or PBR-recalibrated in place under their original IDs and bboxes, re-captured, and re-inspected until **0 open FAILs** remained.

| Gate | Requirement | Result | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 403 recipes have ≥2 inspected frames (day + golden/night) | **403 / 403** (0 missing, 0 under 2 frames) | **PASS** |
| **V2 Fix loop** | Every FAIL followed by fix + re-capture until PASS | **98 / 98** failed assets fixed & re-passed (**0 open FAILs**) | **PASS** |
| **V3 Volume** | ≥ 1,007 distinct frames personally inspected | **1,043** distinct frames logged | **PASS** |
| **V4 Family sheets** | ≥ 10 batch-16 composite sheets inspected | **12** batch-16 sheets inspected & passed (`w8-1015`..`w8-1026`) | **PASS** |
| **V5 Context** | ≥ 20 in-situ day+golden+night frames | **21** in-situ batch-16 frames across 7 families × day/golden/night (`w8-1027`..`w8-1047`) | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" | All **37** sub-families documented in §4 | **PASS** |
| **V7 Ledger integrity** | Ledger matches screenshots 1-to-1 | **58 / 58** committed PNGs matched 1-to-1 in ledger (0 unlogged, 0 oversized >200 KB) | **PASS** |

---

## 2. Automated CLI Gate Results

| Command | Result |
| --- | --- |
| `python3 tools/objects/qa_objects.py --category furniture` | `403 recipes — PASS (0 errors), 0 warning(s)` |
| `python3 tools/textures/qa_textures.py --category furniture` | `Summary: 37 file(s), 0 errors, 0 warnings` |
| `python3 tools/objects/build_index.py` | `403` furniture recipes indexed (`0` disk-vs-index drift) |
| `npx tsc --noEmit` | Exit `0` (0 errors) |
| `npm run build` | `✓ Compiled successfully`, static pages prerendered cleanly |
| Scope audit (`git diff --name-only origin/main`) | `0` out-of-scope files modified |

---

## 3. Root-Cause Visual & PBR Fixes

1. **No-IBL Metallic Albedo Collapse (Almirahs, Steel Trunks, Chrome Stools, Steel Beds, Iron Benches):**
   - In `/objectlab` (and non-IBL city lighting), `almirah_steel_a.png` (mean luminance 110.9) and `plywood_laminate_a.png` (mean 86.0) multiplied by dark paint tints and `metalness: 0.55–0.92` collapsed diffuse reflectance to pitch-black silhouettes.
   - **Fix:** Calibrated painted steel enamel to `metalness: 0.22–0.26` with lifted sRGB albedos, chrome handles/tubing to `metalness: 0.38`, and mirror glass to `metalness: 0.30`, and synchronized `variants[0].partColors` so default variants render cleanly at day, golden hour, and night.
2. **Texture Upgrade Pass (11 Upgraded + 3 New PBR Maps):**
   - **Added 3 new maps:** `teak_polished_a.png`, `rubberwood_worn_a.png`, `upholstery_woven_a.png`.
   - **Upgraded 11 existing maps:** `almirah_louver_a.png`, `cane_rattan_a.png`, `cane_webbing_cutout.png`, `charpai_rope_a.png`, `cushion_quilted_a.png`, `leatherette_a.png`, `mirror_glass_a.png`, `mora_reed_a.png`, `plastic_molded_a.png`, `trunk_rivets_a.png`, `wood_slats_a.png`.
3. **Silhouette & Structural Grounding:**
   - Rebuilt flat/boxy or dark-crushed assets across `bajot`, `chowki`, `pata`, `rehal`, `palna`, `jhula`, `charpai`, `diwan`, `bunk`, `bed`, `chair`, `sofa`, `stool`, `table`, `almirah`, `trunk`, and `tvunit` to ensure crisp 3D joinery, believable wear, accurate bboxes, and readable LOD2 silhouettes.

---

## 4. V6 GTA-6 Gap Analysis (All 37 Sub-Families)

| Sub-Family | Count | Frames | Fixed | vs GTA 6 This Lacked → Fixed By |
| --- | ---: | ---: | ---: | --- |
| `table` | 64 | 150 | 8 | Several bedside, balcony granite, and folding tables suffered from dark wood/granite crush or flat apronless tops → rebuilt/recalibrated 8 tables with warm teak/sheesham grain, lifted granite speckle, and crisp leg-apron joinery. |
| `chair` | 49 | 125 | 12 | Verandah cane, tubular steel, and folding chairs had opaque/mushy cane panels or black-crushed metal frames → upgraded `cane_webbing_cutout.png`, recalibrated steel/chrome PBR, and refined 12 chairs for crisp backlit silhouettes. |
| `sofa` | 46 | 116 | 10 | Fabric and leatherette sofas looked plastic or overly dark on shadowed armrests → introduced `upholstery_woven_a.png`, upgraded `leatherette_a.png`, and recalibrated 10 sofas for tactile weave and clean cushion separation. |
| `bed` | 28 | 71 | 7 | Brass-scroll, iron, and teak double beds crushed ironwork into black sticks and muted mattress fabrics → calibrated wrought-iron/brass PBR and refreshed 7 beds with crisp Sanganer/ivory bedding contrast. |
| `charpai` | 12 | 38 | 5 | Rope decks read as flat brown slabs and wooden payas lacked sheen/wear → upgraded `charpai_rope_a.png` diagonal weave and rebuilt 5 charpais with distinct braided tension and grounded corner posts. |
| `diwan` | 12 | 34 | 3 | Plain teak box and carved diwans had muddy wood albedo and low-contrast bolster sets → applied `teak_polished_a.png` and lifted Rajasthani cushion/bolster palettes across 3 rebuilt diwans. |
| `mattress` | 12 | 29 | 2 | Cotton gaddas and folded mattresses lacked quilting depth and looked like flat boxes → upgraded `cushion_quilted_a.png` and fixed 2 mattresses with crisp Sanganer block-print contrast. |
| `stool` | 12 | 39 | 5 | Chrome bar stools and metal shop stools collapsed to black pipes under no-IBL lighting → recalibrated chrome tubing to `metalness: 0.38` and refreshed 5 stools with readable footrings and padded tops. |
| `almirah` | 10 | 44 | 10 | All 10 steel almirahs (Godrej, bridal, mirrored, louvered) collapsed to pitch-black monoliths due to dark `almirah_steel_a.png` × high metalness → recalibrated enamel metalness (`0.22–0.26`), upgraded `almirah_louver_a.png` & `mirror_glass_a.png`, and synced `variants[0].partColors` across all 10. |
| `razai` | 10 | 27 | 3 | Folded quilts and linen stacks lost layer separation in golden light → sharpened quilted pattern contrast and fixed 3 razai/stack recipes for clear folded silhouettes. |
| `bench` | 8 | 16 | 0 | Verified cast-iron, wooden slat, and courtyard benches against GTA-6 bar — crisp slat rhythm, believable wood/iron contrast, and clean ground contact; all 8 passed on first inspection. |
| `bolster` | 8 | 16 | 0 | Verified cylindrical takia bolsters and embroidered sets — clean end-caps, rich Jaipur textiles, and legible silhouettes; all 8 passed. |
| `bookshelf` | 8 | 16 | 0 | Verified open sheesham, steel, and corner bookshelves — solid shelf depth, varied book/frame reads, and clean joinery; all 8 passed. |
| `mora` | 8 | 21 | 1 | Woven reed moras needed crisper hourglass ribbing → upgraded `mora_reed_a.png` and fixed 1 mora recipe so the woven waist reads unmistakably even at night. |
| `pillow` | 8 | 16 | 0 | Verified embroidered, block-print, and everyday bed pillows — soft loft profiles and crisp fabric patterns; all 8 passed. |
| `wardrobe` | 8 | 17 | 0 | Verified bridal painted, carved Rajasthani, and 2/3-door sheesham wardrobes — rich crimson/teak contrast, mirror sheen, and clean panel reveals; all 8 passed. |
| `bedsheet` | 6 | 14 | 1 | Folded/draped bedsheet stack had low edge contrast → fixed 1 bedsheet recipe with crisper Sanganer fold layering. |
| `bunk` | 6 | 20 | 4 | Hostel steel/iron bunk beds suffered from pitch-black tubular frames and washed-out mattresses → recalibrated steel frame metalness/albedo and rebuilt 4 bunk beds for crisp ladder/rail silhouettes. |
| `dresser` | 6 | 12 | 0 | Verified dressing tables with upgraded `mirror_glass_a.png` — clean vanity proportions, legible mirror tint, and grounded drawers; all 6 passed. |
| `headboard` | 6 | 16 | 2 | Two upholstered/carved headboards lacked relief depth and fabric readability → fixed 2 headboards with `upholstery_woven_a.png` and lifted wood/fabric contrast. |
| `jhula` | 6 | 18 | 3 | Hanging cane egg chairs and brass-chain swings had dark-crushed chains/stands and opaque cane → upgraded `cane_webbing_cutout.png` and rebuilt 3 jhulas for clear suspension geometry. |
| `shoerack` | 6 | 12 | 0 | Verified slatted wood and steel-mesh shoe racks with upgraded `wood_slats_a.png` — clear tiered silhouettes and honest bboxes; all 6 passed. |
| `storage` | 6 | 12 | 0 | Verified utility chests, sideboards, and modular units — clean door reveals and grounded plinths; all 6 passed. |
| `trunk` | 6 | 26 | 5 | All 5 steel/tin trunks collapsed to dark boxes in golden light due to high metalness + dark paint → upgraded `trunk_rivets_a.png` and recalibrated enamel metalness/albedo across all 5 steel trunks (wood sandook passed cleanly). |
| `tvunit` | 6 | 14 | 1 | Wheeled TV trolley had crushed dark laminate and metal casters → recalibrated `plywood_laminate_a.png` multiplier and metallic frame on `tvunit.trolley.wheeled`. |
| `bajot` | 5 | 18 | 4 | Traditional brass/wood bajot ritual stools had muddy dark bases and low metallic sheen → rebuilt 4 bajots with crisp brass/embossed tops and turned legs. |
| `chowki` | 5 | 20 | 5 | All 5 wooden/painted chowkis read as flat, overly dark slabs → rebuilt all 5 chowkis with distinct scalloped aprons, turned legs, and warm Rajasthani lacquer/teak finishes. |
| `crockery` | 5 | 10 | 0 | Verified glass-fronted crockery cabinets with upgraded `mirror_glass_a.png` and `teak_polished_a.png` — clear glazing and interior depth; all 5 passed. |
| `pata` | 5 | 16 | 3 | Low kitchen/sitting patas looked like ungrounded flat planks → rebuilt 3 patas with clear bevels, wood grain, and underside cleats. |
| `rocker` | 5 | 10 | 0 | Verified Rajasthani carved and cane rocking chairs — sweeping curved runners, transparent cane backs, and solid arm joinery; all 5 passed. |
| `sofabed` | 5 | 10 | 0 | Verified folding diwan-cum-beds and pull-out sofas — clean upholstered cushions and legible frame articulation; all 5 passed. |
| `wallshelf` | 5 | 10 | 0 | Verified floating and bracketed wall shelves — clean bracket attachment and truthful wood grain; all 5 passed. |
| `ottoman` | 4 | 10 | 1 | One leatherette/fabric ottoman lacked tufted relief → upgraded `cushion_quilted_a.png` and fixed 1 ottoman for crisp tufted silhouette. |
| `palna` | 4 | 12 | 2 | Lacquer-painted baby cradles had dark-crushed frames and weak silhouette separation → rebuilt 2 palnas with vivid Rajasthani lacquer tones and clean A-frame cradles. |
| `rehal` | 1 | 4 | 1 | Folding wooden bookstand read as a dark X-blob → rebuilt `furniture.rehal.carved_wood` with crisp carved teak planks and interlocking X-hinge silhouette. |
| `screen` | 1 | 2 | 0 | Verified carved folding room divider — crisp multi-panel zig-zag silhouette and wood grain; passed on first inspection. |
| `settee` | 1 | 2 | 0 | Verified verandah settee — balanced proportions, crisp cane/wood contrast, and grounded legs; passed on first inspection. |

---

## 5. Summary of Committed Hero Evidence (`research/qa/part4-w8/`)

- **58** PNGs committed (all ≤200 KB, 1-to-1 matched to `fleet/part4/w8/vision-ledger.jsonl`), spanning individual DAY/GOLDEN/NIGHT hero assets across all major families plus **10** V4 batch-16 family sheets and V5 day/golden/night in-situ context shots (`w8-1016`, `w8-1018`, `w8-1019`, `w8-1020`, `w8-1022`, `w8-1023`, `w8-1025`, `w8-1030`, `w8-1031`, `w8-1044`).
- `research/qa/part4-w8/capture_w8.mjs`: resilient headless Playwright + SwiftShader ObjectLab screenshot runner used for the full 403-asset sweep.
