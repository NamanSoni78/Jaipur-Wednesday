# Part 5 — Work Order 16 Report: The Royal Core (City Palace, Jantar Mantar & the Palace Quarter)

- **Branch**: `part5/w16` (branched from V0.21 production `31adafc`)
- **Territory**: Zone `z21` — City Palace & Jantar Mantar Core (`[12, 12, 13, 14]`: `c12_12`, `c12_13`, `c12_14`, `c13_12`, `c13_13`, `c13_14`) + `z_vibes` overlay in the same 6 chunks.
- **Status**: In Progress — Baseline audit completed; BEFORE visual capture & rebuild underway.

## 1. Baseline Audit (BEFORE — V0.21 Production)

### 1.1 Ground Grade Audit (`research/qa/part5-w16/grade_z21.py` — exact `jw-bake --grade` semantics)
Thresholds: Road `B < -1 cm`, `F > +18 cm` (5×5 footprint vs rendered 8 m terrain mesh + 2 cm lift); Root `B < -12 cm`, `F > +18 cm`.

| Chunk | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | RootB | RootF | Worst Offset |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `c12_12` | 229 | 6 | 161 | 0 | 8 | 199 | 404 | 3 | 3 | deep `-0.183 m` (`#214`), high `+0.468 m` (`#194`) |
| `c12_13` | 17 | 1 | 15 | 0 | 0 | 16 | 71 | 1 | 0 | deep `-0.021 m` (`#277`) |
| `c12_14` | 430 | 18 | 349 | 2 | 31 | 402 | 134 | 4 | 1 | deep `-0.241 m` (`#93`), high `+0.359 m` (`#43`) |
| `c13_12` | 487 | 14 | 323 | 2 | 24 | 405 | 159 | 5 | 1 | deep `-0.293 m` (`#26`), high `+0.309 m` (`#438`) |
| `c13_13` | 353 | 7 | 323 | 0 | 15 | 335 | 91 | 3 | 0 | deep `-0.078 m` (`#161`), high `+0.379 m` (`#251`) |
| `c13_14` | 672 | 42 | 498 | 4 | 51 | 580 | 75 | 5 | 0 | deep `-0.288 m` (`#65`), high `+0.581 m` (`#266`) |
| **TOTAL** | **2,188** | **88 (4.02%)** | **1,669 (76.28%)** | **8** | **129 (5.90%)** | **1,937 (88.53%)** | **934** | **21** | **5** | deep `-0.293 m`, high `+0.581 m` |

### 1.2 Zone QA Baseline (`python3 tools/part2/qa_zones.py --zone z21`)
- **Result**: **FAIL — 1,056 errors, 8 warnings** across 28,938 placements:
  - **740 G1 catalog-only errors**: Stale variant names after Part-4 catalog rebuilds (trees, potted plants, tulsi, flowerbeds, hedges, benches, rooftop mumties/coolers/ACs/tubs/kites, carved doors, furniture chowkis/beds/diwans/razais, market carts/sweet trays, decor vases).
  - **316 G3a physical overlap errors**: Overlapping road slabs, footpaths, walls, trees, streetlights, and market props.
  - **8 G6 handmade heuristic warnings**: Uniform wall repetition in `c12_12`/`c12_13` and aligned coordinate clusters in `c12_14`/`c13_12`.

## 2. Work Plan
1. **Baseline Visual Capture (BEFORE)**: Capture fixed-camera baseline grid across all 6 chunks (day + night) using `research/qa/part5-w16/capture_w16.mjs`, inspect with native vision, and log BEFORE verdicts in `fleet/part5/w16/vision-ledger.jsonl`.
2. **Front B — Ground & QA Overhaul**:
   - Re-grade every road slab (`2,188` slabs) and footpath against rendered `Heightfield.ground()` so `Bmid = 0 (0.00%)`, `Fmid = 0 (0.00%)`, `Ball = 0`, and split/tighten slope transitions to minimize `Bany`/`Fany`.
   - Ground-snap all 934+ roots (vegetation, vehicles, street lights, buildings) to `0` buried / `0` floating, and add plinths/aprons/retaining walls where slope > 2°.
   - Resolve all 740 G1 stale variant errors, 316 G3a overlaps, and 8 G6 warnings so `qa_zones.py --zone z21` passes with `0 errors, 0 warnings`.
   - Populate `groundOverrides` in `public/world/part2/z21/zone.json` for asphalt arteries, Kota-stone plazas, sandstone palace courtyards, and Jai Niwas Garden lawns (and add physical sandstone/Kota courtyard slabs where ground is exposed).
3. **Front A — Royal Core World Rebuild**:
   - Author bespoke `handmade_p5w16` museum-grade recipes for signature Royal Core landmarks where shared catalog falls short:
     - **Jantar Mantar**: Samrat Yantra monumental sundial (27 m gnomon + quadrant scales), Jai Prakash Yantra marble hemispheres, Ram Yantra cylindrical observatory.
     - **City Palace**: Chandra Mahal 7-storey pink-and-chuna pavilion crown, Mubarak Mahal Indo-Saracenic marble pavilion, Peacock Gate (Mor Chowk / Pritam Niwas), ceremonial palace compound wall with merlons.
     - **Hawa Mahal**: Iconic 5-storey honeycomb *jharokha* east facade (953-window rhythm in Jaipur pink & chuna trim).
     - **Tripolia Gate & Ceremonial Bazaars**: Triple-arched royal portal + continuous Jaipur-pink bazaar colonnades + LMB frontage.
   - Ensure continuous compound walls & gates (City Palace, Jantar Mantar, Govind Dev Ji, haveli/bazaar boundaries), rich night lighting (warm 2200K heritage posts + 6000K bazaar fascia strips + warm monument uplights + festive garlands), and curated `z_vibes` overlay in `c12_12..c13_14`.
   - Place & inspect `>=10` in-situ closeups of `kitchen_bath`, `micro_details`, and `market` props (retiring Part-4 vision debt).
4. **Front C — Native Vision Gate & Final Verification**:
   - Full fixed-camera grid (`>=28` cameras × 3 ToDs + `>=12` closeups), iterate until `>=150` DISTINCT PASS (`>=40` night, `>=40` golden), `>=300` total inspected, `>=90%` final pass rate, 100% on hard rubric items (3/4/5/12), and 10 best before/after pairs committed.
   - Run all §8 gates (`qa_zones.py`, `objects:index`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `npm run build`, `grade_z21.py`), update `dossier.md` and this report, and open ONE PR on `part5/w16`.
