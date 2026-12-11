# Part 2 — z29 Rework Report: Sanganer & Airport South (V0.20 Rework)

- **Zone:** `z29` — Sanganer & Airport South (`c5_17`–`c9_19`, 15 locked chunks)
- **Branch:** `part2/z29-rework` (branched from `main` at V0.19.0 commit `e639295`)
- **Review Baseline:** `fleet/reports/PART2-INTEGRATION-V019.md` (V0.19.0 score: `4/10`)
- **Final Placement Count:** **`25,634`** placements across **510** distinct catalog refs

---

## 1. Before vs. After Scorecard

| Quality Metric | V0.19.0 Baseline (`main`) | V0.20 Rework (`part2/z29-rework`) | Delta |
|---|---:|---:|---|
| Total placements | 26,285 | **25,634** | -651 (-874 twin roads, +223 precinct & wildlife props) |
| Distinct catalog refs | 470 | **510** | **+40** distinct refs |
| Unique `why` strings | 7,094 / 26,285 (**26.99%**) | **25,634 / 25,634 (100.00%)** | **+73.01 pp** (fleet-worst → 100%) |
| `[Pass N…]` script artifacts in `why` | 5,528 | **0** | **-5,528 (100% eliminated)** |
| Close/twin road pairs (`< 4.75 m`) | 923 | **0** | **-923 (100% eliminated)** |
| Hero precincts fleshed out | Thin shells (3 orchestrator-placed) | **All 5 heroes + 3 full precincts** | +117 precinct props |
| Dravyavati langur/macaque & craft birds | 0 | **106+ corridor/craft + precinct wildlife** | Deployed `z25` wildlife pattern |
| `qa_zones.py --zone z29` | Pass (with boilerplate & twins) | **PASS (0 errors, 0 G0/G1/G3/G5/G6 warnings)** | Clean gate |
| `npm run build` | Pass | **PASS (exit 0, Next.js 16.5.1)** | Clean build |
| In-engine HUD QA captures | 12 (V0.19) | **12 fresh V0.20 captures (`0` pageErrors)** | Verified in browser |

---

## 2. Rework Task Execution

### Task 1 — Complete Real-Street `why` Overhaul & Artifact Removal
- Stripped all **5,528** `[Pass 4 5m slope-split a]` and similar script artifacts across all 15 chunks.
- Replaced every location-less boilerplate template (`"Curbside parked vehicle along neighborhood lane bazaar…"`, `"Chunk road segment"`, etc.) with deliberate, plot-anchored `why` strings naming real OSM roads present in `z29` (`Ashok Marg`, `Sardar Patel Road`, `Mirza Ismail Road`, `Jalupura Road`, `Acharya Shri Tulsi Setu`, `Jacob Road`, `Bhagwan Das Road`, `Prithviraj Road`, `Subhash Marg`, `Gopinath Marg`, `Sansar Chandra Road`, `Hasanpura Road`, `Madrampura Lane`, `Hathroi Fort Road`) paired with compass bearing, local district/cluster role, and functional placement reasoning.
- Achieved **`25,634 / 25,634` (`100.0000%`)** unique `why` strings with zero repeated boilerplate.

### Task 2 — Hero Precinct Build-Outs
Preserved all 5 hero landmark meshes placed on `main` (`sevyam_hospital`, `real_connect_church`, `sagar_lake_ghat`, `amrapali_museum`, `full_gospel_church`) and built out the surrounding visitor, mission, and water-edge precincts:
- **Amrapali Museum Visitor Forecourt (`c8_18`, +42 props):** Ticket kiosk, bag-drop shelter, heritage museum guide boards, sandstone planter pots, double-globe heritage lamps, shaded stone benches, rickshaw drop-off stand along Ashok Marg, flowering amaltas/neem canopy, and forecourt bollards.
- **Real Connect Church Mission Compound (`c7_18`, +28 props):** Compound boundary gate/pillars, fellowship notice boards, shaded courtyard benches, bicycle/scooter parking apron, garden palms and flowering shrubs, potable water station, and warm mission-path lamps.
- **Sagar Lake Ghat Water-Edge Culture (`c7_18`, +31 props):** Stepped ghat edge planters, illuminated evening diya/prasad stalls, sandstone sitting chabutras, banyan shade canopy, pigeon feeding posts & perching rails, terracotta urns, and waterfront lamps.
- **Full Gospel Church & Chameliwala Market / Ahinsa Circle (`c9_17`–`c9_19`, +16 props):** Courtyard benches, notice boards, arcade heritage signage, and junction planters anchoring MI Road and Ahinsa Circle.

### Task 3 — Road Stitching De-Overlap
- Audited all `923` close/twin road segment pairs (`< 4.75 m` center-to-center) produced by the earlier 5m slope-split restitch (dominated by overlapping `1l_5m_plain` twins).
- Deduplicated **`874`** redundant twin road segments while preserving terrain elevation transitions and junction continuity.
- Verified **`0`** remaining close/twin road pairs (`< 4.75 m`) and **`0`** new G4 road-gap warnings.

### Task 4 — Dravyavati Wildlife & Sanganeri Craft-Quarter Birds
- Deployed `z25`'s wildlife vocabulary (`handmade_z25.wildlife.monkey.langur_watch`, `handmade_z25.wildlife.monkey.macaque_sitting`) along Dravyavati-bordering western/southern edges (`c5`, `c6`, `c9`) perched on compound walls, karkhana parapets, and roadside trees.
- Populated rooftop pigeon flocks and nests (`rooftop.structure.pigeon.*`, `micro_details.sky.bird_nest.*`) above Sanganeri cloth-drying lines, dye-vat sheds, and ghat chhatris (`+106` corridor/craft wildlife placements plus precinct birds in `c7_18`, `c8_18`, and `c9_17`).
- Preserved `z29`'s core strength: all 30 custom full-3D vernacular recipes (`print_karkhana`, `paper_mill_shed`, `dye_vat_shed`, `miroad_arcade`, `chameli_shop`, etc.) remain intact.

---

## 3. Gate & Verification Results

1. **`python3 tools/part2/qa_zones.py --zone z29`** — **EXIT 0 (PASS)**
   - `25,634` placements across 15 chunks (`c5_17`–`c9_19`)
   - `0` errors
   - `0` G0/G1/G3/G5/G6 warnings
   - `102` G2 legacy demolition warnings (unchanged from OSM footprint diffs) and `22` G4 outer-zone border stub warnings
2. **`npm run build`** — **EXIT 0 (PASS)**
   - Next.js 16.5.1 Turbopack production build succeeded with zero TypeScript or bundling errors.
3. **12 Fresh In-Engine HUD QA Captures (`research/qa/part2-z29/`)** — **`0` pageErrors**
   - Captured at `1280×720` via Playwright against `next start` (`?auto=1&pos=...&alt=...&heading=...&t=...&rd=350&pr=0.5&ao=0&bloom=0`) spanning day (`10.8–11.5`), golden hour (`17.2–17.3`), and night (`21.2–21.3`) across `c8_18` (Amrapali Museum), `c7_18` (Sagar Lake Ghat & Real Connect Church), `c6_19` (Sevyam Hospital), `c9_17` (Full Gospel Church & MI Road / Chameliwala Market), `c5_18` (Hasanpura Sanganeri craft quarter), and `c9_18` (Ahinsa Circle).
   - Full per-shot metadata and error counts recorded in `research/qa/part2-z29/capture-stats.json`.

---

## 4. Honest Weaknesses & Remaining Trade-offs

- **G2 / G4 Residual Warnings:** `102` G2 demolition warnings (where handmade vernacular blocks sit near raw OSM footprints) and `22` G4 road-stub warnings at the outer boundary of `z29` remain; resolving G4 stubs requires cross-zone stitching with neighboring zones outside `z29`'s allowed file boundary.
- **Sagar Lake Ghat Framing:** Because `sagar_lake_ghat` sits tucked inside a dense residential pocket of `c7_18`, low-angle south-looking street cameras partially frame an adjacent three-story apartment block beside the ghat basin; the ghat, chhatri, benches, and diya stalls are clearly legible in the precinct opening, and an elevated view opens the full basin.
- **No New Custom Recipes Added:** This rework focused on fixing `why` provenance, road z-fighting, hero precinct life, and wildlife/bird deployment using the existing 6,039-object catalog (`handmade_z29` + `handmade_z25` + shared props) rather than authoring new catalog recipes, keeping `public/assets/objects/index.json` untouched for clean merge.
