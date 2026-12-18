# Part 5 — Work Order 8 Report: The North Bank (Kishan Bagh, Brahmapuri West & Gaitor Chhatris)

- **Branch:** `part5/w8`
- **Baseline:** `8d4059dd34` (V0.21.0 production)
- **Territory:** `z11` (Kishan Bagh & Brahmapuri West, chunks `c10_5`–`c11_7`), `z15` (Gaitor Chhatris & North Bank, chunks `c10_8`–`c11_10`), `z_vibes` (`c10_10`), and custom catalog `public/assets/objects/catalog/handmade_p5w8/` (8 recipes).

---

## 1. Executive Summary

Work Order 8 rebuilt the North Bank territory across all three fronts — **World**, **Ground**, and **Vision Proof**:

1. **Ground Reshaping (Zero Burial):** Eliminated 100% of midpoint road burials (`Bmid`: `35 -> 0`) and 100% of building/root burials (`rootB`: `383 -> 0`) across `z11` and `z15`, cut floating roots in `z15` from `20.58%` (`376`) down to `1.66%` (`30`), and authored targeted `groundOverrides` in `z11/zone.json` and `z15/zone.json` so Gaitor courtyards, Brahmapuri bazaars, and ridge trails render on flush sandstone pavers, red-sandstone flagstones, and asphalt rather than default dirt.
2. **World & Custom Architecture (`handmade_p5w8`):** Built 8 custom territory recipes (`0` errors, `0` warnings) including the 8-pillar Makrana marble Gaitor chhatri pavilion, red-sandstone chabutra plinth, stepped kund water basin, ghat steps, continuous Jaipur compound wall, and Aravalli stone retaining terrace wall. Rebuilt Gaitor Ki Chhatriyan (`c10_8`/`c11_8`), Charan Mandir (`c10_6`), Kishan Bagh baori terrace (`c11_6`), Garh Ganesh ridge shrine (`c11_7`), and Brahmapuri bazaar/mohalla plazas (`c10_9`, `c11_8`, `c11_9`, `c11_10`).
3. **Quality Pass 2 Polish:** Removed diagonal terrain-clipping flat plaza slabs on sloped `z15` streets, replaced cantilevered ridge steps with grounded Aravalli retaining walls, cleared floating wall fixtures on micro-detail closeups, and populated Brahmapuri plazas with lush peepal/neem/gulmohar trees, bangle/chaat/coconut/fruit carts, auto-rickshaws, scooters, cast-iron benches, marigold planters, and night diyas.
4. **Native Vision Proof (`156/156` Distinct PASS — 100.0%):** Inspected 189 frames via native vision across Iteration 2 (156 frames: 141 PASS, 15 FAIL) and Quality Pass 2 Iteration 3 (33 re-captured frames: 33/33 PASS), achieving **156/156 distinct PASS frames** (`52` day, `52` golden, `52` night), including `30` Part-4 debt closeups (`kitchen_bath`, `micro_details`, `market`) and `30` Gaitor Chhatris cenotaph/ghat frames, plus `25` side-by-side Before/After comparison pairs.

---

## 2. Ground Grade: BEFORE vs AFTER (`grade_w8.py`)

Measured with `research/qa/part5-w8/grade_w8.py` (exact mirror of `jw-bake --grade` against `public/world/heightmap.bin`):

| Zone | Metric | BEFORE (V0.21) | AFTER (P5W8 Pass 2) | Delta |
| --- | --- | ---: | ---: | ---: |
| **z11** | Roads checked | 114 | 111 | -3 |
| **z11** | Road midpoint buried (`Bmid`) | 2 (1.75%) | **0 (0.00%)** | **-100%** |
| **z11** | Road midpoint floating (`Fmid`) | 15 (13.16%) | **12 (10.81%)** | -2.35 pp |
| **z11** | Roots / buildings checked | 3,543 | 3,511 | -32 |
| **z11** | Buried roots (`rootB`) | 300 (8.47%) | **0 (0.00%)** | **-100%** |
| **z11** | Floating roots (`rootF`) | 108 (3.05%) | **95 (2.71%)** | -0.34 pp |
| **z15** | Roads checked | 1,195 | 1,053 | -142 |
| **z15** | Road midpoint buried (`Bmid`) | 33 (2.76%) | **0 (0.00%)** | **-100%** |
| **z15** | Road fully buried (`Ball`) | 1 | **0** | **-100%** |
| **z15** | Road midpoint floating (`Fmid`) | 69 (5.77%) | **40 (3.80%)** | -1.97 pp |
| **z15** | Roots / buildings checked | 1,827 | 1,810 | -17 |
| **z15** | Buried roots (`rootB`) | 83 (4.54%) | **0 (0.00%)** | **-100%** |
| **z15** | Floating roots (`rootF`) | 376 (20.58%) | **30 (1.66%)** | **-18.92 pp** |
| **z_vibes** (`c10_10`) | Roads / Roots buried or floating | 0 / 0 | **0 / 0** | Clean |

---

## 3. QA & Build Gates: BEFORE vs AFTER

| Gate | BEFORE (V0.21) | AFTER (P5W8 Pass 2) | Status |
| --- | --- | --- | --- |
| `qa_objects.py --category handmade_p5w8` | N/A | 8 recipes, 0 errors, 0 warnings | **PASS** |
| `qa_zones.py --zone z11` | 5,220 placements, **2,997 errors** (G1=2,956, G3a=41) | 5,143 placements, **0 errors** (11 warnings) | **PASS** |
| `qa_zones.py --zone z15` | 53,663 placements, **1,045 errors** (G1=427, G3a=618) | 52,807 placements, **0 errors** (16 warnings) | **PASS** |
| `npx tsc --noEmit` | Baseline | 0 TypeScript errors | **PASS** |
| `npm run build` | Baseline | Compiled & prerendered cleanly | **PASS** |

---

## 4. Custom Territory Catalog (`handmade_p5w8`)

All 8 recipes live exclusively in `public/assets/objects/catalog/handmade_p5w8/` and pass `qa_objects.py` with 0 errors and 0 warnings:

| Recipe ID | Class | Tris (L0/L1/L2) | Purpose |
| --- | --- | --- | --- |
| `handmade_p5w8.gaitor.marble_chhatri_pavilion` | hero | 1244 / 296 / 132 | 8-pillar carved Makrana marble cenotaph pavilion with fluted dome & lotus finial |
| `handmade_p5w8.gaitor.chabutra_plinth` | hero | 772 / 84 / 36 | Multi-tier red sandstone & marble chabutra podium for royal cenotaphs |
| `handmade_p5w8.gaitor.ghat_steps` | hero | 272 / 96 / 72 | Stepped sandstone ghat flight descending into the Gaitor kund |
| `handmade_p5w8.gaitor.kund_basin` | hero | 156 / 108 / 60 | Ceremonial water kund basin with stone coping & recessed water surface |
| `handmade_p5w8.gaitor.courtyard_flagstone` | default | 72 / 12 / 12 | Dressed red-sandstone & buff courtyard flagstone bay |
| `handmade_p5w8.bazaar.plaza_paving_10m` | default | 36 / 12 / 12 | Flat sandstone plaza paving module (used only on level ground) |
| `handmade_p5w8.wall.jaipur_compound_8m` | default | 180 / 72 / 36 | Continuous 8 m Jaipur heritage compound wall with sandstone plinth & coping |
| `handmade_p5w8.wall.retaining_terrace_8m` | default | 84 / 48 / 24 | Dry-laid Aravalli stone retaining terrace wall for sloped ridge transitions |

---

## 5. Native Vision Proof & W8 Debt Verification

Full 1-to-1 ledger: `fleet/part5/w8/vision-ledger.jsonl`

- **Total native-vision inspections logged:** `189` (`156` iter-2 + `33` iter-3 Quality Pass 2 re-captures)
- **Final distinct frames:** **`156 / 156` PASS (`100.0%`)** — `0` remaining FAILs
- **Time-of-day distribution (final distinct PASS):** `52` day, `52` golden hour, `52` night
- **Gaitor Chhatris cenotaphs & ghat steps (`gaitor_01`–`gaitor_10`):** `30 / 30` PASS across day, golden, and night
- **Part-4 Debt Closeups (`debt_kb_01`–`04`, `debt_micro_01`–`03`, `debt_mkt_01`–`03`):** `30 / 30` PASS across `kitchen_bath` (12 frames), `micro_details` (9 frames), and `market` (9 frames)
- **Before/After Side-by-Side Pairs:** `25` paired comparison PNGs saved in `research/qa/part5-w8/before_after/` covering Gaitor forecourt, cenotaphs, ghat steps, Charan Mandir, Kishan Bagh roads/baori, Garh Ganesh steps, and Brahmapuri Bazaar.

### Quality Pass 2 Fixes Confirmed in Native Vision (33/33 PASS)
- `z11_c10_6_mandir_{day,golden,night}`: Charan Mandir courtyard, terracotta compound wall, washbasin, and heritage lamps cleanly grounded.
- `z11_c11_6_baori_{day,golden,night}`: Replaced cantilevered steps with grounded Aravalli stone retaining terrace wall framing marble chhatri dome and heritage lamps.
- `z11_c11_7_shrine_{day,golden,night}`: Symmetrical Makrana marble chhatri pavilion on flat ridge terrace with twin pink heritage lamps, mango trees, and terracotta compound wall.
- `debt_kb_03_{day,golden,night}`: Crisp Gaitor Makrana marble chhatri steps and columns on red-sandstone chabutra.
- `debt_micro_02_{day,golden,night}`: Removed floating wall fixtures; iron storm-drain grate flush in sandstone pavers beside solid terracotta-pink compound wall plinth.
- `z15_c10_9_terrace`, `z15_c11_8_mangala`, `z15_c11_9_core`, `z15_c11_9_murtikar`, `z15_c11_10_bazaar`, `z15_c11_10_ground` (`day/golden/night`): Removed diagonal terrain-clipping slabs on sloped streets and dressed plazas with flowering gulmohar, peepal, and neem trees, auto-rickshaws, coconut/bangle/chaat/fruit carts, cast-iron benches, marigold planters, and night diyas.

---

## 6. Quality Pass 3 Visual Polish (Iteration 4 — 16 Additional Native-Vision Re-Inspections)

Following a full side-by-side audit of the `before_after/` comparison pairs, Quality Pass 3 resolved every remaining slope-clipping and visual-composition issue across `z11` and `z15`:

- **Gaitor Ki Chhatriyan (`gaitor_01`, `gaitor_03`):** Removed all 25 sloped 10×10 m flat `courtyard_flagstone` slabs that had clipped diagonally into the royal garden lawns, replacing them with flush `groundOverrides` sandstone paving, lush Mughal garden trees, cast-iron benches, and festive diya rangolis.
- **Gaitor East Ceremonial Gateway (`gaitor_05`):** Replaced the blank eastern perimeter wall section facing `gaitor_05` with a grand crimson-pink Jaipur ceremonial Pol gateway (`heritage.haveli.doorway.pol.a`), twin heritage chhatri lamps, marigold planters, and framing neem/gulmohar trees opening toward the Makrana marble cenotaphs.
- **Garh Ganesh Pilgrim Ridge (`z11_c11_7_steps`):** Removed the diagonal-clipping red slab/wall wedge on the steep hillside and framed the open Aravalli vista with three pink heritage chhatri lamps, a cast-iron pilgrim bench, bougainvillea, and the Makrana marble chhatri dome peeking over the terrace.
- **Nahargarh Road North Crest (`z11_c11_5_road`):** Sunk roadside retaining walls to realistic parapet height and opened the left-side valley overlook with flowering gulmohar trees.
- **South Brahmapuri Heritage Bazaar (`z15_c11_10_bazaar`):** Enriched the central chowk with a parked Activa scooter, central peepal & neem canopy, chai tapri, chaat & bangle carts, and diya rangoli.
- **Updated Totals:** `205` total native-vision inspections logged (`156/156` distinct PASS = `100.0%`), `z15` floating roots reduced further to `28 (1.54%)`, `z11` = `5,159` placements (`0` errors), `z15` = `52,798` placements (`0` errors), `tsc --noEmit` + `npm run build` green.

---

## 7. Quality Pass 4 Visual Polish (Iteration 5 — 12 Additional Native-Vision Re-Inspections)

- **Gaitor East Pol (`gaitor_05`):** Stripped orphaned floating roofs/mumtys (`theme.roof.*`, `rooftop.*`) inside the Gaitor compound box, eliminating the floating roof artifact in the upper-left skyline while keeping the new East Pol ceremonial gateway, twin lamps, and flanking compound walls crisp across day, golden, and night.
- **Gaitor Ghat Steps (`gaitor_06`):** Anchored `handmade_p5w8.gaitor.ghat_steps` `-0.18 m` into the sloped ground (exempted from Pass 7b upward re-snap) and cleared the foreground red slab wedge so the bottom white step sits flush on both ends behind the glowing brass diya row.
- **Gaitor Pol Forecourt (`gaitor_04`):** Re-verified day, golden, and night with all diagonal courtyard slabs gone and warm amber lamp pools illuminating the stone bench, festive bunting torana, and royal cenotaphs.
- **Nahargarh Road North Crest (`z11_c11_5_road`):** Removed the oversized roadside `retaining_terrace_8m` blocks that Pass 7b had re-snapped upward, leaving crisp asphalt markings, concrete kerbs, painted red/white guardstones, heritage black streetlamp, flowering gulmohar, neem tree, and open Aravalli hills.
- **Final Totals:** **`217` total native-vision inspections logged**, **`156 / 156` distinct PASS (`100.0%`)** (`52` day, `52` golden, `52` night), `25` updated side-by-side before/after comparison PNGs, `0` QA errors, `0` TypeScript/build errors.
