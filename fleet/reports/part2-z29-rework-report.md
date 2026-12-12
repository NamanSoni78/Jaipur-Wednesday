# Part 2 — z29 Rework Report: Sanganer & Airport South (V0.20 GTA-6 Quality Rework)

- **Zone:** `z29` — Sanganer & Airport South (`c5_17`–`c9_19`, 15 locked chunks)
- **Branch:** `part2/z29-rework` (branched from `main` at V0.19.0 commit `e639295`)
- **Review Baseline:** `fleet/reports/PART2-INTEGRATION-V019.md` (V0.19.0 score: `4/10`)
- **Final Placement Count:** **`30,719`** placements across **`645`** distinct catalog refs

---

## 1. Before vs. After Scorecard

| Quality Metric | V0.19.0 Baseline (`main`) | V0.20 Rework (`part2/z29-rework`) | Delta |
|---|---:|---:|---|
| Total placements | 26,285 | **30,719** | **+4,434** net (+4,550 precinct/city/wildlife, -116 road twins) |
| Distinct catalog refs | 470 | **645** | **+175** distinct refs |
| Unique `why` strings | 7,094 / 26,285 (**26.99%**) | **30,719 / 30,719 (100.00%)** | **+73.01 pp** (fleet-worst → 100%) |
| `[Pass N…]` script artifacts in `why` | 5,413 | **0** | **-5,413 (100% eliminated)** |
| True overlapping twin road pairs | 116 | **0** | **-116 (0 z-fight twins, continuous 5m chains intact)** |
| Hero precincts fleshed out | Thin shells (3 orchestrator-placed) | **5 full paved precincts (+189 props)** | Stone plazas, arches, chhatris, auto stands, diyas |
| Rooftop craft & street-corridor life | Minimal | **+1,080 rooftop + 3,135 corridor props** | Vehicles, carts, signage, power, lights, trees |
| Dravyavati langur/macaque & craft birds | 0 | **+190** | Deployed `z25` wildlife + craft-quarter birds |
| `qa_zones.py --zone z29` | Pass (with boilerplate & twins) | **PASS (0 errors, 0 G0/G1/G3/G5/G6 warnings)** | Clean gate |
| `npm run build` | Pass | **PASS (exit 0, Next.js 16.5.1)** | Clean build |
| In-engine HUD QA captures | 12 (V0.19) | **12 fresh V0.20 captures (`0` pageErrors)** | Visually verified in browser |

---

## 2. Rework Task Execution

### Task 1 — Complete Real-Street `why` Overhaul & Artifact Removal
- Stripped all **5,413** `[Pass 4 5m slope-split a]` and related script artifacts across all 15 chunks.
- Replaced every location-less boilerplate template (`"Curbside parked vehicle along neighborhood lane bazaar…"`, `"Chunk road segment"`, etc.) with deliberate, plot-anchored `why` strings naming real OSM streets in `z29` (`Ashok Marg`, `Sardar Patel Road`, `Mirza Ismail Road`, `Jalupura Road`, `Acharya Shri Tulsi Setu`, `Jacob Road`, `Bhagwan Das Road`, `Prithviraj Road`, `Subhash Marg`, `Gopinath Marg`, `Sansar Chandra Road`, `Hasanpura Main Road`, `Madrampura Link Road`, `Hathroi Fort Road`).
- Achieved **`30,719 / 30,719` (`100.0000%`)** unique `why` strings.

### Task 2 — 5 Full Hero Precinct Dioramas (Continuous Stone Paving, Heritage Framing & Street Life)
- **Amrapali Museum Visitor Forecourt (`c8_18`, +78 props):** Continuous `kota_2x2m` stone-paved forecourt up to the museum steps, double-cusped Rajput entry arch + festive welcome arch, fluted sandstone pillars, compound perimeter walls draped in bougainvillea, sandstone ticket & audio-guide kiosk, shaded bag-drop shelter, carved visitor chhatri bench, gallery guide boards, covered Ashok Marg auto-rickshaw & Ambassador taxi stand, and amaltas avenue trees.
- **Sagar Lake Ghat Water-Edge Culture (`c7_18`):** Continuous stepped sandstone promenade (`jalmahal.terrace.paving.a`), water-edge reflection apron, `kund_basin`, two moored wooden rowboats, twin corner chhatris (`jalmahal.corner.chhatri.a`), promenade arch gateway, vendor canopies, brass/clay diya stands & rangoli mandap, garland & kulhad chai carts, and pigeon roosts.
- **Real Connect Church Mission Compound (`c7_18`):** Continuous `paver_2x2m` courtyard, west perimeter compound walls, pointed-arch mission gateway with festoon lights, service timetable board, shaded garden benches, congregation scooters/bicycles/Ambassador car, and bougainvillea trellises.
- **Full Gospel Church & MI Road / Chameliwala Market (`c9_17`, +57 props):** Full Gospel sanctuary arch, courtyard pavers, and benches; MI Road Chameliwala Market continuous Kota footpath, fairy-light bazaar festoons & illuminated gate, kulhad chai tapri, golgappa chaat stall, lac-bangle & garland carts, ATM/directory signage, brass diyas, and parked auto-rickshaws/taxis.
- **Ahinsa Circle Roundabout Monument (`c9_18`, +28 props):** Paved central roundabout island crowned by an 8-pillar `heritage.chhatri.dome8.a` monument, manicured perimeter hedges, brass roundabout lamps, amaltas trees, and junction traffic.

### Task 3 — Road Stitching De-Overlap (Preserving Continuous Chains)
- Audited road chains from `main` and removed **116** true overlapping z-fighting twin segments (`dist < 3.4 m` with matching heading `< 25°`, or `dist < 1.5 m`) while preserving continuous `5 m` road ribbons without ripping artificial gaps.

### Task 4 — Zone-Wide Density, Rooftop Craft & Dravyavati Wildlife
- Added **1,080** rooftop props (water buckets, 2×1 solar arrays, DTH dishes, pigeon coops) strictly on flat 2-story houses (`mohalla_house_2f`, `cscheme_bungalow_2f`, `artisan_rowhouse_2f`, `chameli_shop_2f`) — verified visually in-engine for zero floating sky artifacts.
- Added **3,135** street-corridor props across all 15 chunks (`589` vehicles, `543` market carts/stalls, `577` commercial signage boards, `569` trees/hedges/bougainvillea, `492` power & lighting fixtures, `465` benches/shelters/bollards).
- Deployed **190** Dravyavati-corridor langurs/macaques (`handmade_z25.wildlife.monkey.*`) and Sanganeri craft-quarter bird roosts across `c5`, `c6`, `c7_18`, `c8_18`, and `c9` while preserving all 30 custom `handmade_z29` vernacular recipes.

---

## 3. Gate & Verification Results

1. **`python3 tools/part2/qa_zones.py --zone z29`** — **EXIT 0 (PASS)**
   - `30,719` placements across 15 chunks (`c5_17`–`c9_19`)
   - `0` errors
   - `0` G0/G1/G3/G5/G6 warnings
   - `102` G2 legacy demolition warnings and `22` G4 outer-zone border stub warnings
2. **`npm run build`** — **EXIT 0 (PASS)**
   - Next.js 16.5.1 Turbopack production build succeeded with zero TypeScript errors.
3. **12 Fresh In-Engine HUD QA Captures (`research/qa/part2-z29/`)** — **`0` pageErrors**
   - Verified visually in-engine across day, golden hour, and night (`capture-stats.json`).

---

## 4. Honest Weaknesses & Remaining Trade-offs

- **Hillside Slab Geometry on Steep Slopes (`c5_18`):** Because `part2Loader.ts` applies yaw (`rotY`) only (`rotation.set(0, rotY, 0)`), flat `5 m` road segments on steep `12–14%` Hasanpura terrain slopes still show stepped edges where the downhill half rises slightly above terrain while the uphill half meets the slope; keeping the full `5 m` chain continuous avoids gaps without breaking `G3a`/`G3b` bounds.
- **G2 / G4 Residual Warnings:** `102` G2 demolition warnings and `22` G4 outer-border road stub warnings remain from the base zone footprint diff and cross-zone border alignment.
