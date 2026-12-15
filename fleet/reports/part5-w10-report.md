# Part 5 — Work Order 10 Report: Nahargarh Fort & Jhotwara East (`z14`)

- **Agent**: Part 5 Work Order 10 (`part5/w10`)
- **Territory**: Zone `z14` — Nahargarh Fort & Jhotwara East (`rect: [5, 9, 9, 11]`, 15 chunks: `c5_9..c9_11`)
- **Baseline Commit**: `31adafc` (V0.21.0 production)
- **Status**: In Progress (Phase 1 — Baseline & Diagnostics)

## 1. Baseline Audit (V0.21 BEFORE)

### 1.1 `qa_zones.py --zone z14` (BEFORE)
- **Result**: FAIL — **5,974 errors, 22 warnings** across 71,777 placements
  - `G0 zone.json schema`: 0 errors, 0 warnings
  - `G1 catalog-only`: **4,300 errors** (Part-4 catalog rebuild renamed variant names on `rooftop.structure.mumty.*`, `rooftop.appliance.ac.15ton_rusted`, `vegetation.*`, `furniture.bajot.*`, `furniture.diwan.*`, `kitchen_bath.gas.*`, `street.bench.*`, `market.cart.*`, `doors.hw.knocker.*`, `decor.vase.brass_surahi`)
  - `G2 coverage`: 0 errors (100% building coverage)
  - `G3 physical (G3a)`: **1,674 errors** (road-vs-road and road-vs-prop/wall overlaps caused by Part-4 rebuilt `roads.seg.*` bbox dimensions)
  - `G4 roads`: 0 errors (100% road coverage)
  - `G5 dossier`: 0 errors
  - `G6 handmade heuristics`: **22 warnings** (repeated `theme.wall.*` within 100 m at similar `rotY`)

### 1.2 Ground Grade Audit (BEFORE — exact port of `jw-bake --grade`)
- Road slabs (`roads.seg.*`): **5,331**
  - `Bmid` (center buried < -1 cm): **123 (2.3%)**
  - `Bany` (any 5x5 sample buried): **4,154 (77.9%)**
  - `Ball` (wholly buried): **8**
  - `Fmid` (center floating > +18 cm): **179 (3.4%)**
  - `Fany` (any 5x5 sample floating): **4,368 (81.9%)**
  - Deepest buried road: `c9_10[93]` (`roads.seg.1l_10m_patched`, `-0.931 m` at `-105.5, 346.8`)
  - Highest floating road: `c9_10[51]` (`roads.seg.1l_10m_patched`, `+0.729 m` at `-98.9, 214.3`)
- Checked roots (`vegetation`, `vehicles`, `lights.post.*`, `handmade_z14.bldg.*`): **3,752**
  - `rootB` (buried < -12 cm): **225 (6.0%)** — concentrated on Aravalli slopes (`c8_9` 58, `c8_10` 50, `c7_9` 39, `c8_11` 29)
  - `rootF` (floating > +18 cm): **121 (3.2%)** — concentrated on Aravalli slopes (`c8_9` 40, `c7_9` 26, `c8_11` 16, `c9_10` 12)
- `groundOverrides` in `z14/zone.json`: `[]` (empty)

## 2. Work Plan

1. **Baseline Visual Capture**: Build `research/qa/part5-w10/capture_w10.mjs` covering 30 fixed camera stations across all 15 chunks (street-level, hero landmarks, intersections, rooftops/terraces, exterior skylines, ground closeups, courtyards/baoris) x 3 ToDs (`t=10`, `t=17.5`, `t=21.5`) + 10+ detail closeups + 10+ Part-4 debt closeups (`kitchen_bath`, `micro_details`, `market`). Capture BEFORE frames and inspect key failures with native vision.
2. **Ground & Schema Rebuild (Systemic Script)**:
   - Remap all 4,300 invalid Part-2 variant names to valid V0.21 catalog variants.
   - Re-seat every road slab (`roads.seg.*`) and every root placement (`vegetation`, `vehicles`, `lights.post.*`, `handmade_z14.bldg.*`, walls, props, `z_vibes/c9_11`) onto exact `groundMeshHeightAt()` so `Bmid`, `Fmid`, `Ball`, `rootB`, `rootF` all drop to <= 0.5% (target 0.0% on center/roots).
   - Resolve all 1,674 G3a road/prop/wall overlaps and 22 G6a repetition warnings.
   - Add stepped sandstone/rubble retaining walls along steep Aravalli roads (`c9_9..c9_11`, `c8_10..c8_11`, `c7_9..c7_10`), continuous compound walls with gates in residential/bazaar blocks (`c5_9..c7_11`), kerbs/shoulders/junction plates, and populate `groundOverrides` in `z14/zone.json`.
3. **Hero Landmarks & Night/Golden Atmosphere**:
   - Upgrade Nahargarh Fort crown (`c9_10`, `c9_11`: Madhavendra Bhawan, Jaipur Wax Museum / Vishram Griha, Rang De Basanti Baori, Padao Sunset Terrace, North Ramparts) with warm heritage uplighting, parapet continuity, courtyard dressing, and `handmade_p5w10` custom recipes where needed.
   - Upgrade Sunset Point / Kali Burj (`c8_11`), Bilal Masjid & 90 Feet Road Bazaar (`c6_9`), Hanuman-Shiva Temple (`c6_10`), Firdaus Masjid (`c5_9`), and Vidyadhar Nagar Road (`c5_10..c6_11`) with rich night emissives (shopfronts, string lights, streetlamp pools, warm window glow), street furniture, and micro-details.
4. **Vision Verification Loop (>=150 distinct PASS frames, >=300 total inspected)**:
   - Run full AFTER capture grid, inspect frames with native vision, log every verdict to `fleet/part5/w10/vision-ledger.jsonl`, fix every FAIL, re-capture and re-inspect until >=150 distinct PASS frames (>=40 night, >=40 golden, >=90% final grid pass rate, 100% on hard rubric items 3/4/5/12).
5. **Final Gates, Dossier, Report & PR**:
   - Run `qa_zones.py --zone z14`, `objects:index`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `npm run build`, and grade audit.
   - Commit 10 best before/after pairs + vision-approved evidence, update `dossier.md` and this report, push `part5/w10`, and open PR.
