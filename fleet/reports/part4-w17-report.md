# Part 4 — Work Order 17 Report: `soft_cloth` (Clotheslines, Kites, Dhurries, Torans & Awning Culture)

- **Branch**: `part4/w17`
- **Scope**: `public/assets/objects/catalog/soft_cloth/**/*.json` (**204 recipes**, 30 sub-families), `public/assets/objects/tex/soft_cloth/*.png` (**54 textures**: 52 existing + 2 new)
- **Inventory Drift Check**: 204 files in `catalog/soft_cloth/` vs 204 entries in `public/assets/objects/index.json` — **0 drift**.

---

## 1. Automated Gate Verification (5 / 5 PASS)

| Gate | Command | Result |
| --- | --- | --- |
| **Object QA** | `python3 tools/objects/qa_objects.py --category soft_cloth` | **PASS** — 204 recipes, **0 errors, 0 warnings** |
| **Texture QA** | `python3 tools/textures/qa_textures.py --category soft_cloth` | **PASS** — 54 file(s), **0 errors, 0 warnings** |
| **Catalog Index** | `python3 tools/objects/build_index.py` | **PASS** — regenerated cleanly for all 204 `soft_cloth` recipes |
| **TypeScript** | `npx tsc --noEmit` | **PASS** — 0 errors |
| **Production Build** | `npm run build` | **PASS** — Next.js production build succeeded cleanly |

---

## 2. Vision Gate Verification (7 / 7 PASS — 620 Distinct Frames)

| Gate | Requirement | Achieved | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 204 recipes ≥2 inspected frames each | **204 / 204 recipes (100%)**, 408 baseline frames (`day` + `golden`, `night` for all 4 emissive assets) | **PASS** |
| **V2 Fix loop** | Every FAIL fixed + re-captured until PASS | **55 / 55 baseline FAILs** + **5 LOD2 silhouette FAILs** + **2 loading recaptures** all fixed, re-captured, and verified **100% PASS** | **PASS** |
| **V3 Volume** | ≥600 distinct personally inspected frames | **620 distinct frames** (`w17-0001.png`..`w17-0620.png`) personally inspected via native vision | **PASS** |
| **V4 Family sheets** | ≥10 batch-16 composite sheets inspected | **12 batch-16 family sheets** (`w17-0525.png`..`w17-0536.png`) across 12 major families | **PASS** |
| **V5 Context** | ≥20 in-situ day/golden/night frames | **24 in-situ frames** (+ 2 clean recaptures = **26 frames**) across 8 Jaipur cloth ensembles (`day`/`golden`/`night`) | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family "vs GTA 6 lacks X → fixed by Y" | Complete 30-family table below (§5) | **PASS** |
| **V7 Ledger integrity** | 1-to-1 match with captured screenshots | **620 / 620 unique rows** in `fleet/part4/w17/vision-ledger.jsonl`, zero fabricated entries | **PASS** |

---

## 3. Texture Upgrade Audit (54 Textures — AI vs SVG Split)

- **Organic Fabrics (AI via `tools/textures/pollinations.py`, `microsoft/mai-image-2.7-flash`, 64×64 RGB)**:
  - `saree_border_a.png` — rebuilt seamless full-bleed crimson & antique gold zari paisley/diamond border (eliminated white margins).
  - `saree_silk_a.png` — rebuilt seamless champagne tussar silk weave (eliminated vertical split seam).
  - `cotton_washed_a.png` — rebuilt handloom khadi cotton weave with subtle slubs.
  - `towel_terry_a.png` — rebuilt fluffy terry-loop weave with subtle dobby stripe.
- **Geometric / Text / Emblem Textures (Crisp SVG via `tools/textures/svg2png.py --final 64`)**:
  - `flag_political_a.png` — rebuilt authentic Indian tricolor with crisp 24-spoke Ashoka Chakra and subtle cloth shading.
  - `football_panel_a.png` *(NEW)* — stitched pentagon-hexagon street football panels with Jaipur dust scuffs.
  - `banner_pillar_a.png` *(NEW)* — crisp crimson & gold vertical `SHUBH VIVAH` banner with lotus arch and kalash diamond.
- **Lived-In Patina Upgrades**:
  - `awning_stripe_a.png`, `curtain_pleat_a.png`, `tablecloth_check_a.png` — added woven linen grain and sun-fade variation.

---

## 4. Major Catch: Auto-LOD2 Cloth Pop-Out Fixed Across 19 Recipes

During our LOD2 silhouette audit (Rubric #1 & #9), native vision revealed that `build_lods.py` auto-LOD dropped thin `plane` parts on curtains, saree clotheslines, flags, and draped displays—causing hanging cloth to vanish at 60m and leaving bare poles, rods, or floating tiebacks. We hand-polished **19 recipes' `lod2` arrays** (`7 curtains`, `3 saree clotheslines`, `8 flags`, `1 draped saree display`) to preserve full low-poly cloth silhouettes (50–122 tris) at 60m, then re-captured and verified them via native vision (`w17-0587`..`w17-0592`, `w17-0617`..`w17-0620`).

---

## 5. V6 — Per-Family GTA-6 Gap Analysis (All 30 Sub-Families)

| Sub-Family | Count | vs GTA 6 Lacked | Fixed By |
| --- | --- | --- | --- |
| `awning` | 5 | Inverted iron rafters piercing above canopy (`striped_shop_200/300`) and boxy rectangular side walls (`window_hood`) | Flipped rafter pitch (`+64°` → `-64°`) underneath canopy + front bar; replaced `window_hood` side walls with sloped triangular `extrude` cheeks; added linen patina to `awning_stripe_a.png` |
| `banner` | 4 | Vertical pillar banner had stretched/doubled text across UVs | Created dedicated SVG `banner_pillar_a.png` (`SHUBH VIVAH`) with clean V-split `[0.5..1]` / `[0..0.5]` |
| `bedding` | 5 | `sheet_charpai` had horizontal flying wing overhangs and cross-box pillow | Rebuilt flush vertical side overhangs + chamfered-octagon `extrude` plump pillow |
| `blinds` | 6 | Checked clean across chick/roller/bamboo slats; strong silhouette and LOD2 read | Verified baseline PASS + LOD2 PASS |
| `bundle` | 2 | Grounded dhobi/cloth bundles read clearly with tie knots | Verified baseline PASS |
| `bunting` | 5 | Checked festive pennants & emissive `fairy_light_cloth` at night (warm bloom-safe glow) | Verified baseline PASS + V4 batch-16 + V5 day/golden/night + LOD2 PASS |
| `canopy` | 4 | Bazaar & courtyard shade canopies held clean pole-to-cloth joins | Verified baseline PASS + LOD2 PASS |
| `clothesline` | 26 | White margin seams on saree drapes (3), towel clipping folding stand rail, flat/gapped apron, dull cotton/terry textures, LOD2 cloth pop-out on sarees | Upgraded `saree_border_a`, `saree_silk_a`, `cotton_washed_a`, `towel_terry_a`; shifted `stand_folding` towels inward -7.5 cm; added kurta embroidered placket; rebuilt solid overlapping `apron_kitchen` bib/waist/skirt/pocket; hand-polished LOD2 cloth planes on all 3 saree lines |
| `cover` | 8 | Scooter/AC/appliance dust covers read cleanly with realistic matte cloth | Verified baseline PASS |
| `curtain` | 12 | 10 of 12 curtains had floating rod gaps and disconnected vertical slat strips; auto-LOD2 dropped curtain panels | Rebuilt all 10 with continuous edge-touching accordion-pleated geometry anchored flush to rod rings (`y_top = rod_y - 0.012`) + linen pleat patina; hand-polished LOD2 cloth panels across all affected curtains |
| `cushion` | 10 | 5 square cushion sets used intersecting Minecraft-cross boxes | Rebuilt all 5 with centered 2-layer chamfered-octagon `extrude` plump volumes + corner tassel spheres |
| `dhurrie` | 11 | Woven Jaipur dhurries & runners held crisp geometric patterns and flat floor contact | Verified baseline PASS + V4 batch-16 + LOD2 PASS |
| `display` | 7 | Saree bolts & draped display stand suffered from white border seams; auto-LOD2 dropped draped saree cloth | Bound upgraded full-bleed zari border and seamless tussar silk weave; hand-polished `sari_draped_stand` LOD2 cloth plane |
| `flag` | 9 | Double Ashoka Chakra / swallowtail UV bug on `civic_pole`/`temple_pole_tall`; pole piercing cloth on `civic_wall`; auto-LOD2 dropped flag cloth | Rebuilt `flag_political_a.png` via crisp SVG; split UVs `[0..0.5]`/`[0.5..1.0]`; steepened `civic_wall` pole to 25° with clean hoist; hand-polished LOD2 flag planes across all 8 pole/cluster flags |
| `hanging` | 4 | Wall hangings used white-margined saree border trims | Bound upgraded seamless `saree_border_a.png` + `saree_silk_a.png` |
| `kalash` | 2 | Chunni drape blocked brass kalash on `draped_stand`; floating air gap under kalash on `gate_topper` | Repositioned chunni behind/around chowki corner; seated lathe brass kalash directly on cloth collar atop swag |
| `kite` | 10 | `patang_bundle_10` kites sat off-center/unangled | Rebuilt centered fan at authentic 45° diamond patang angle |
| `mat` | 6 | Chatai, prayer, and yoga mats had crisp weave and honest floor grounding | Verified baseline PASS |
| `pandal` | 4 | Checked festive pandals & emissive `fairy_curtain` at night | Verified baseline PASS + V5 day/golden/night PASS |
| `play` | 14 | `football_ball` had black cylinder cap; `badminton_racket`/`pair` lacked closed oval rims; `hopscotch_cloth_bag` used cross boxes | Removed football cap & applied new SVG `football_panel_a.png`; added closed oval `tube` rims + T-joints to rackets; rebuilt plump beanbags |
| `quilt` | 7 | `khes_throw` looked stiff and boxy | Rebuilt 4-step curved cascade drape + 7 hanging fringe tassels |
| `rug` | 5 | Traditional Jaipur rugs held rich floral/medallion detail and clean proportions | Verified baseline PASS |
| `seating` | 6 | Floor gaddis, bolsters, and poufs read cleanly as lived-in Rajasthani seating | Verified baseline PASS |
| `storage` | 4 | `cloth_potli_bundle` looked blocky; `shelf_stack_sarees` showed border white margins | Rebuilt `cloth_potli_bundle` as grounded lathe dhobi potli + rope neck + gathered top folds; upgraded saree textures on stack |
| `tablecloth` | 6 | `dhaba_check`, `dining_6seat`, `puja_asan` had upward-flaring "pointy ear" corner wings | Rebuilt flush vertical/2°-flare overhang skirts + corner fold pleats + woven patina on `tablecloth_check_a.png` |
| `tent` | 5 | `shamiana_grand` back corner drapes clipped outside poles and used scalloped valance cutout texture | Tucked back drapes cleanly inside poles and switched to solid saffron festive satin (`satin_festive_a`) |
| `throw` | 2 | `embroidered_draped` looked rigid; `shisha_cushion_set` used cross-box cushions | Rebuilt 4-step curved cascade + 7 tassels on throw; rebuilt chamfered-octagon plump cushions |
| `toran` | 5 | Marigold, mango-leaf, and bead torans held crisp alpha-cutout silhouettes | Verified baseline PASS + V4 batch-16 PASS |
| `umbrella` | 6 | `classic_black_open` had UFO air gap between dome tiers | Rebuilt seamless curved `lathe` dome with zero gap |
| `wedding` | 4 | Checked grand mandap drapes & emissive `gate_arch_grand`/`mandap_stage_drape` at night | Verified baseline PASS + V4 batch-16 + V5 day/golden/night PASS |

---

## 6. Curated QA Evidence (`research/qa/part4-w17/`)

- **44 curated PNG frames** (every file strictly ≤195 KB): 20 `w17-before-*.png` + 16 `w17-after-*.png` before/after money shots, 4 `w17-v4-batch16-*.png` family sheets, and 4 `w17-v5-insitu-*.png` day/golden/night context scenes.
- Capture harness: `research/qa/part4-w17/capture_w17.py`.
