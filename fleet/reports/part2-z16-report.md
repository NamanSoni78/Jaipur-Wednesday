# Part 2 — Zone Z16 Report: Bani Park & Subhash Chowk (Phase 2 Architectural Rebuild)

- **Zone:** `z16` — Bani Park & Subhash Chowk
- **Branch / PR:** `part2/z16` (PR #54, open — awaiting review)
- **Chunk Grid:** 15 chunks (`c12_9`..`c16_11`, `rect: [12, 9, 16, 11]`, world X `[800, 2800]`, Z `[-400, 800]`)
- **Total Placements:** **18,742**
- **Procedural Building Coverage (G2):** **8,259 / 8,472 (97.5%)** — **100% full-3D `handmade_z16.*` architecture (0 flat-wall building replacements)**
- **Road Coverage (G4):** **100%** across all 15 chunks (all 1,493 `rd` polylines + border-stitched connections within 2 m)

---

## 1. Phase 2 Architectural Upgrade (Bespoke `handmade_z16` Catalog)

To achieve true street-level Jaipur architectural fidelity, every procedural building footprint (`b<i>`) in Zone Z16 was rebuilt using **20 bespoke full-3D multi-storey recipes** authored under `public/assets/objects/catalog/handmade_z16/` (verified via `tools/objects/qa_objects.py --category handmade_z16`: **20/20 PASS, 0 errors, 0 warnings**):

- **Bani Park & Civil Lines Bungalows (4 recipes):**
  - `handmade_z16.bungalow.colonial_veranda.a` — single-storey chuna-white/mint-sage colonial veranda bungalow with terracotta tile awning, timber columns, stone plinth, recessed warm windows, and rooftop parapet.
  - `handmade_z16.bungalow.civil_lines_2f.a` — two-storey post-independence Civil Lines bungalow with deep setback balcony and chajja overhangs.
  - `handmade_z16.bungalow.corner_villa.a` — L-plan corner bungalow with portico and wrap-around parapet.
  - `handmade_z16.bungalow.servant_quarter.a` — rear single-storey whitewashed outhouse/servant quarter with tin overhang.
- **Subhash Chowk & Old-City Bazaar Shophouses (5 recipes):**
  - `handmade_z16.bazaar.shophouse_3f.a` — three-storey Jaipur pink bazaar shophouse with ground-floor shop shutter, striped awning, chajjas, and recessed upper windows.
  - `handmade_z16.bazaar.corner_4f.a` — four-storey corner chowk haveli-shophouse anchoring arterial junctions.
  - `handmade_z16.bazaar.narrow_shop_2f.a` — two-storey narrow frontage bazaar shop for tight inner lanes.
  - `handmade_z16.bazaar.kiosk_shop_1f.a` — compact single-storey kirana/pan kiosk (`2.2 × 3.4 × 2.5 m`) for tight corner parcels.
  - `handmade_z16.bazaar.workshop_shed.a` — brick-and-corrugated-shutter Jamwa Ramgarh Road workshop/auto bay.
- **Old-City Residential & Havelis (4 recipes):**
  - `handmade_z16.residential.haveli_3f.a` — three-storey carved-parapet Dariba Pan / Moti Katla haveli.
  - `handmade_z16.residential.townhouse_3f.a` — three-storey mohalla townhouse in five regional lime-wash variants.
  - `handmade_z16.residential.compact_house_2f.a` — two-storey compact residential house.
  - `handmade_z16.residential.gali_house_2f.a` — ultra-compact two-storey gali house (`2.4 × 6.2 × 2.84 m`) for dense inner-city parcels.
- **Civic, Institutional & Compound Infrastructure (5 recipes):**
  - `handmade_z16.civic.collectorate_wing.a` — colonnaded District Collectorate administrative wing.
  - `handmade_z16.civic.married_lines_2f.a` — two-storey government colony Married Lines residential block.
  - `handmade_z16.civic.school_wing.a` — two-storey institutional wing used for Royal Oxford Secondary School (`c15_10`) and Vashisht Public School (`c14_9`).
  - `handmade_z16.compound.nameplate_pillar.a` — bungalow gate pillar with brass/marble family nameplate.
  - `handmade_z16.compound.garden_patch.a` — lush vs. parched compound garden beds differentiating maintained and weathered Bani Park plots.
- **Hero Landmarks (2 recipes):**
  - `handmade_z16.landmark.subhash_chowk_island.a` — Subhash Chowk Circle central traffic island (`c14_11`) with pink-terracotta plinth, 8-column chhatri pavilion, marble dome & finial, roundabout lawn, and glowing corner bollards.
  - `handmade_z16.landmark.pondrik_baradari.a` — Pondrik Park 12-pillar red sandstone baradari pavilion (`c12_11`) with white marble dome and raised plinth.

---

## 2. District Breakdown & Per-Chunk Coverage

All 15 chunks were authored across 5 neighborhood clusters with street-level dossier reasoning (`public/world/part2/z16/dossier.md`, 37.3 KB) referencing real Jaipur streets (`Amer Road`, `Subhash Chowk`, `Dariba Pan`, `Moti Katla`, `Dayanand Marg`, `Jamwa Ramgarh Road`, `Collectorate Circle`, `Pondrik Park`).

| Cluster | Chunk | Placements | Buildings Replaced (`G2`) | Roads (`G4`) | District Character & Landmarks |
|---|---|---:|---:|---:|---|
| **A (West Bani Park & Pondrik Park)** | `c12_9` | 1,505 | 555 / 565 (98.2%) | 665 / 665 (100%) | North Bani Park bungalow plots, compound walls, gates, gardens |
| | `c12_10` | 1,114 | 287 / 289 (99.3%) | 555 / 555 (100%) | Colonial veranda bungalows, lush/parched compounds, servant quarters |
| | `c12_11` | 827 | 218 / 220 (99.1%) | 392 / 392 (100%) | **Pondrik Park** (`pondrik_baradari.a`) + southwest bungalow estates |
| **B (Collectorate & Civil Lines)** | `c13_9` | 1,103 | 416 / 422 (98.6%) | 682 / 682 (100%) | Married Lines housing blocks & north civil quarter |
| | `c13_10` | 907 | 306 / 314 (97.5%) | 512 / 512 (100%) | **District Collectorate** wings, flagpoles, Civil Lines veranda bungalows |
| | `c13_11` | 1,173 | 453 / 464 (97.6%) | 665 / 665 (100%) | Amer Road arterial shophouses transitioning toward Subhash Chowk |
| **C (Subhash Chowk Core)** | `c14_9` | 1,112 | 455 / 464 (98.1%) | 744 / 744 (100%) | **Vashisht Public School** (6 wings) & northern mohalla lanes |
| | `c14_10` | 1,105 | 571 / 580 (98.4%) | 518 / 518 (100%) | Dariba Pan havelis & mid-zone residential-bazaar fabric |
| | `c14_11` | 1,424 | 831 / 851 (97.6%) | 576 / 576 (100%) | **Subhash Chowk Circle** (`subhash_chowk_island.a`) & Moti Katla bazaar |
| **D (Royal Oxford & Dayanand Marg)** | `c15_9` | 1,491 | 653 / 678 (96.3%) | 683 / 683 (100%) | Dense northern residential mohallas |
| | `c15_10` | 1,730 | 871 / 894 (97.4%) | 665 / 665 (100%) | **Royal Oxford Secondary School** wings & Dayanand Marg shophouses |
| | `c15_11` | 1,210 | 586 / 602 (97.3%) | 479 / 479 (100%) | Moti Katla East dense old-city lanes & corner kiosks |
| **E (Jamwa Ramgarh Rd & East Edge)** | `c16_9` | 1,111 | 443 / 458 (96.7%) | 691 / 691 (100%) | Northeastern perimeter residences & stitched border roads |
| | `c16_10` | 1,295 | 678 / 699 (97.0%) | 642 / 642 (100%) | **Jamwa Ramgarh Road** workshops, kiranas, 3–4F bazaar shophouses |
| | `c16_11` | 1,635 | 936 / 972 (96.3%) | 714 / 714 (100%) | High-density 972-parcel east edge residential/bazaar fabric |
| **Zone Z16 Total** | **15 chunks** | **18,742** | **8,259 / 8,472 (97.5%)** | **100%** | **0 flat-wall buildings · 20 bespoke `handmade_z16` 3D recipes** |

---

## 3. Hard Gate Verification

1. **Object Catalog QA:** `python3 tools/objects/qa_objects.py --category handmade_z16` → **EXIT 0 (20/20 PASS, 0 errors, 0 warnings)**.
2. **Zone QA Gate:** `python3 tools/part2/qa_zones.py --zone z16` → **EXIT 0 (`18742 placements — PASS (0 errors)`)**:
   - `G0 zone.json schema`: **0 errors, 0 warnings**
   - `G1 catalog-only`: **0 errors, 0 warnings**
   - `G2 coverage`: **0 errors** (97.5% zone-wide; every chunk ≥ 96.3%)
   - `G3 physical` (intersections & terrain snap): **0 errors, 0 warnings**
   - `G4 roads`: **0 errors, 0 warnings** (100% across all 15 chunks + border stitches)
   - `G5 dossier`: **0 errors, 0 warnings**
   - `G6 handmade heuristics`: **0 errors**
3. **Production Build:** `npm run build` (Next.js 16.5.1 Turbopack + TypeScript) → **EXIT 0**.

---

## 4. Visual QA Captures (`research/qa/part2-z16/`)

All 16 captures (`4 /objectlab` hero recipe inspections + `12` in-world street-level shots across `day`, `golden`, and `night`) were rendered in headless Chromium WebGL and visually inspected to confirm full-3D geometry, proper ground-snapping, Jaipur pink / chuna-white palette adherence, and warm window/lantern lighting:

- **ObjectLab Hero Previews (4):**
  - `objectlab_bungalow_colonial_veranda.png` (1,010 tris)
  - `objectlab_bazaar_shophouse_3f.png` (650 tris)
  - `objectlab_subhash_chowk_island.png` (1,826 tris)
  - `objectlab_pondrik_baradari.png` (1,266 tris)
- **In-World Streetscapes (12 — `day` / `golden` / `night`):**
  - `c14_11_subhash_chowk_{day,golden,night}.png` — Subhash Chowk Circle & surrounding pink bazaar shophouses (`198.5K tris`)
  - `c12_11_pondrik_park_{day,golden,night}.png` — Pondrik Park & Bani Park bungalow district (`156.6K tris`)
  - `c13_10_collectorate_{day,golden,night}.png` — District Collectorate & Civil Lines colonial bungalows (`139.3K–168.5K tris`)
  - `c16_10_jamwa_ramgarh_{day,golden,night}.png` — Jamwa Ramgarh Road shophouses & brick workshops (`161.4K tris`)
- **Telemetry:** `research/qa/part2-z16/capture-stats.json`
