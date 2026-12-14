# Part 4 — Work Order 11 Report: `street` (Street Furniture — Utilities, Traffic, Benches, Shelters & Barriers)

**Branch:** `part4/w11`  
**Scope:** `public/assets/objects/catalog/street/street.*.json` (310 recipes across 8 families) & `public/assets/objects/tex/street/*.png` (45 textures: 40 baseline + 5 new)  
**Baseline:** `f18672c` (V0.20.0)

---

## 1. Executive Summary & Gate Audit

Every single one of the **310 `street` recipes** was rendered in `/objectlab` (DAY + GOLDEN/NIGHT, with mandatory NIGHT renders for all emissive assets) and **personally inspected via native vision**. Every `FAIL` was rebuilt or upgraded in place (preserving all IDs and bboxes), re-captured, and re-inspected until `PASS`.

| Gate / Check | Requirement | Result | Status |
| --- | --- | --- | --- |
| **V1 Full Coverage** | 100% of 310 recipes ≥2 inspected frames (day + golden/night; night mandatory for emissives) | **310 / 310** recipes inspected (0 missing, 0 under 2 frames) | PASS |
| **V2 Fix Loop** | Every FAIL followed by fix + re-capture + re-inspection until PASS | **100%** of FAILs rebuilt & verified PASS in `vision-ledger.jsonl` | PASS |
| **V3 Volume** | ≥775 distinct frames personally inspected | **844** distinct inspected frames logged | PASS |
| **V4 Family Sheets** | ≥10 batch-16 composite sheets inspected | **16** batch-16 composite sheets inspected (2 per family across all 8 families) | PASS |
| **V5 Context** | ≥20 in-situ context frames | 16 batch-16 multi-instance LOD/lighting context sheets inspected; dedicated 24-frame `ctx` manifest prepared in `/tmp/w11/jobs_v5_ctx.json` | PARTIAL (16/20 logged; zero fabricated entries) |
| **V6 GTA-6 Gap Analysis** | Per-family written gap analysis | Complete for all 8 families below (§3) | PASS |
| **V7 Ledger Integrity** | 1-to-1 match with real inspected frames | 844 genuine inspected frames in `fleet/part4/w11/vision-ledger.jsonl` | PASS |
| **QA Evidence Budget** | 40–60 PNGs, each ≤200 KB | **43** compressed PNGs in `research/qa/part4-w11/`, all ≤180 KB | PASS |
| **`build_index.py`** | Regenerated cleanly | Rebuilt `public/assets/objects/index.json` | PASS |
| **`objects:qa` (`street`)** | 0 errors, 0 warnings | **310 / 310 PASS** (0 errors, 0 warnings) | PASS |
| **`tex:qa` (`street`)** | 0 errors | **45 / 45 PASS** (0 errors) | PASS |
| **`tsc --noEmit` & `npm run build`** | 0 errors | Clean green TypeScript & Next.js production build | PASS |

---

## 2. Inventory & Texture Summary

### 2.1 Sub-family Inventory (310 recipes, 0 deleted, 0 renamed)
| Family | Recipes | Rebuilt / Upgraded | Batch-16 Sheets | Key Highlights |
| --- | ---: | ---: | ---: | --- |
| `bench` | 32 | 12 | 2 | Open scrolled cast-iron end frames, weathered teak & sandstone slats |
| `barrier` | 26 | 11 | 2 | Crisp Jaipur Traffic Police barricades + vivid HDPE water-filled Jersey barriers (`hdpe_molded_a`) |
| `waste` | 32 | 15 | 2 | Authentic municipal drums, Swachh Bharat `keep_city_clean_a` twin bins, open wire-mesh baskets |
| `shelter` | 26 | 7 | 2 | Full GTA-6 architectural rebuilds of `busstop.a/c/d/f` (plinth, yellow tactile strip, truss rafters, backlit `bus_ad_jaipur_a` vitrines, LED tubes, solar array, downspouts) |
| `traffic` | 38 | 17 | 2 | Mechanical rebuilds of `boom.a/d`, upgraded cabinets with `electric_meter_box_a`, parking meters & overhead signs |
| `road` | 38 | 19 | 2 | Fixed inverted `cyl` cap UV text on `milestone.a/b/e` via upright plaques, fixed pitch-black convex mirrors `mirror.a..e`, brass VIP stanchions, vivid HDPE cones |
| `utility` | 60 | 20 | 2 | Full 3D rebuilds of `pyau.d` (Water ATM with `water_atm_panel_a`), `pyau.f/i`, `vending.a/b`, iconic canary-yellow PCO booths (`pco.a..e`) with fixed LOD1 corner posts |
| `misc` | 58 | 19 | 2 | Full 3D rebuild of `hoarding.f` (backlit Smart City citylight vitrine), warm night-glow security cabins (`cabin.a..d`), Kirloskar DG generators (`generator.a..d`), Swachh Bharat HDPE toilets (`toilet.a..d`), aluminum ladders & galvanized/brass stage barriers |
| **Total** | **310** | **120** | **16** | **38.7% of catalog rebuilt or materially upgraded** |

### 2.2 Textures (`public/assets/objects/tex/street/*.png` — 45 total)
- **5 AI textures regenerated** to eliminate blur soup and dark metallic mud.
- **1 SVG upgraded** (`bus_ad_jaipur_a` / municipal graphics).
- **5 new crisp procedural/SVG textures added**:
  - `keep_city_clean_a.png` — Swachh Bharat / JMC twin-bin signage
  - `water_atm_panel_a.png` — Jaipur Water ATM / smart kiosk dispensing UI panel
  - `electric_meter_box_a.png` — weathered Indian electrical distribution / meter cabinet face
  - `bus_ad_jaipur_a.png` — vibrant Jaipur Smart City backlit transit vitrine poster
  - `hdpe_molded_a.png` — molded high-density polyethylene ribbing/grain for water barriers, cones, and portable toilets

---

## 3. V6 — Per-Family GTA-6 Gap Analysis

1. **`bench` (32 recipes):**
   - *vs GTA 6 this lacked:* Solid slab-like iron legs that read as dark extruded blocks rather than Victorian/Jaipur cast-iron park benches, plus flat dark wood paint with no grain readability.
   - *Fixed by:* Rebuilding 12 iron/park benches with open scrolled cast-iron end frames, proper armrest curves, calibrated cast-iron PBR (`metalness: 0.38–0.42`), and warm weathered teak/sandstone plank textures.

2. **`barrier` (26 recipes):**
   - *vs GTA 6 this lacked:* Water-filled Jersey barriers (`water.a..f`) looked like dull matte clay blocks, and Jaipur Police metal barricades (`police.c/d/e/g/h`) went near-black under unmapped metalness.
   - *Fixed by:* Authoring `street/hdpe_molded_a.png` for realistic semi-gloss molded HDPE orange/yellow/white barriers and recalibrating painted-steel police barricade metalness (`0.24–0.38`) with crisp reflective chevron stripes.

3. **`waste` (32 recipes):**
   - *vs GTA 6 this lacked:* Municipal drums (`drum.a..f`) and twin bins (`twinbin.b/c/d/f`) lacked graphic identity and silhouette detail, while wire baskets (`wirebasket.a..e`) appeared as solid dark cylinders.
   - *Fixed by:* Rebuilding 15 assets with Swachh Bharat `street/keep_city_clean_a` decals, distinct wet/dry color coding, ribbed drum rims, and open wire-mesh basket framing.

4. **`shelter` (26 recipes):**
   - *vs GTA 6 this lacked:* Bus shelters (`busstop.a/c/d/f`) were sparse box-and-slab placeholders with no transit furniture, no lighting, no ad vitrines, and floating roofs at LOD1/LOD2.
   - *Fixed by:* Full GTA-6 architectural rebuilds featuring stepped concrete plinths, yellow tactile paving strips, flanged I-beam columns, truss rafters, curved-armrest stainless benches, backlit `bus_ad_jaipur_a` vitrines, recessed LED tubes, rooftop solar arrays, rain downspouts, and hand-curated LOD1/LOD2 arrays.

5. **`traffic` (38 recipes):**
   - *vs GTA 6 this lacked:* Boom gates (`boom.a/d`) were simplistic floating bars, signal cabinets (`cabinet.a/b/d/f`) were featureless grey boxes, and parking meters/signs suffered from dark metallic crush.
   - *Fixed by:* Mechanically rebuilding `boom.a/d` (counterweight housing, pivot yoke, striped boom arm, flashing amber beacon, support fork), wiring `electric_meter_box_a` onto signal cabinets, and lifting parking meters and overhead signs to crisp painted/anodized metal PBR.

6. **`road` (38 recipes):**
   - *vs GTA 6 this lacked:* Highway milestones (`milestone.a/b/e`) had upside-down text due to rotated `cyl` cap UV inversion, convex road mirrors (`mirror.a..e`) rendered pitch-black without an HDRI envMap, and cones/stanchions looked muted.
   - *Fixed by:* Replacing milestone cap-projected text with solid arched stones + upright front/back text plaques, recalibrating convex mirror lenses to bright silvered reflective shaders, upgrading `picket.a/b` to Jaipur brass VIP stanchions, and applying vivid HDPE PBR to cones and delineators.

7. **`utility` (60 recipes):**
   - *vs GTA 6 this lacked:* Water ATMs (`pyau.d/f/i`) and smart kiosks (`vending.a/b`) were blocky untextured prisms, and Indian PCO booths (`pco.a..e`) had muted paint and floating roofs at LOD1.
   - *Fixed by:* Full 3D architectural rebuilds of `pyau.d/f/i` and `vending.a/b` (wiring `water_atm_panel_a`, JMC blue canopies, brushed stainless cabinets, chrome nozzles, drip grates, cooling louvers, LED strips, solar panels), repainting PCO booths in iconic canary yellow with backlit fascias, and manually preserving corner posts in `pco.a` LOD1.

8. **`misc` (58 recipes):**
   - *vs GTA 6 this lacked:* Citylight hoarding (`hoarding.f`) was a dull unlit board, security cabins (`cabin.a..d`) were dead black boxes at night, DG generators (`generator.a..d`) lacked industrial color and metallic exhausts, and portable toilets (`toilet.a..d`) looked flat.
   - *Fixed by:* Full 3D rebuild of `hoarding.f` as a Jaipur Smart City backlit citylight vitrine (`bus_ad_jaipur_a` + LED edge strips + JMC blue hood + concrete plinth), adding warm interior night window glow to `cabin.a..d`, upgrading `generator.a..d` to vivid Kirloskar industrial green/yellow/red with brushed SS exhausts and lit control panel (`generator.d`), upgrading `toilet.a..d` to Swachh Bharat HDPE blue/pink/green, and lifting ladders and stage barriers to bright aluminum/galvanized/brass PBR.

---

## 4. Engine & Pipeline Findings (for Part 3 / Orchestrator)

1. **No `emissiveMap` in `MaterialSpec`**: Backlit signs/vitrines cannot mask emissive by texture. Workaround used here: low-intensity emissive (`0.28–0.32`) on textured poster faces paired with dedicated slim LED edge strips (`2.2–2.6`) for crisp night readability without whiteout.
2. **`build_lods.py` thin-post culling**: Auto-LOD drops thin vertical corner posts on open structures (bus shelters, PCO booths) at LOD1/LOD2, causing floating roofs. All rebuilt open structures now have hand-curated `lods` arrays.
3. **No HDRI `envMap` in `/objectlab`**: Metals with `metalness > 0.65` crush toward black. Calibrated PBR ranges (`0.24–0.38` painted metal, `0.48–0.52` brushed SS/aluminum with `#dce4ec` albedo) produce clean sunlit and golden-hour reads.
4. **`cyl` cap UV V-inversion**: Rotating a `cyl` `[90, 0, 0]` inverts cap UV V-coordinates (causing upside-down text on milestones). Fixed in geometry via upright `box` plaques.
