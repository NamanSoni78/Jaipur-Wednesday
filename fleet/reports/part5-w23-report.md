# Part 5 — Work Order 23 Report: `z28` (Jaipur Junction South & Bhankrota)

- **Branch**: `part5/w23`
- **Baseline**: `31adafc` (V0.21.0 production)
- **Territory**: Zone `z28` — 15 chunks (`rect: [0, 17, 4, 19]`: `c0_17..c4_19`, world `x ∈ [-4000, -2000]`, `z ∈ [2800, 4000]`)
- **Status**: In Progress — Baseline Audit Complete, Starting BEFORE Visual Capture & Rebuild

## 1. Work Plan

1. **Baseline & Ground Audit** (Complete):
   - Audited all 15 chunks via `tools/part2/qa_zones.py --zone z28` and exact `jw-bake` grade formula (`research/qa/part5-w23/grade_z28.py`).
2. **BEFORE Visual Capture**:
   - Build `research/qa/part5-w23/capture_w23.mjs` with 28 fixed territory cameras across all 15 chunks (street-level, hero landmarks, intersections, rooftops/terraces, inward/outward skylines, ground closeups, yards/gardens) plus 12 closeups (including Part-4 in-situ debt props: `kitchen_bath`, `micro_details`, `market`).
   - Capture BEFORE baseline frames across Day (`t=10.5`), Golden Hour (`t=17.5`), and Night (`t=21.5`) and inspect with native vision to record honest BEFORE verdicts in `fleet/part5/w23/vision-ledger.jsonl`.
3. **Front B — The Ground War**:
   - Add district-authentic `groundOverrides` in `public/world/part2/z28/zone.json` (asphalt, concrete pavers, Kota stone, railway ballast/gravel, residential concrete/sandstone, scrub/orchard earth only where real in Bhankrota).
   - Settle all 3,056 road slabs, footpaths, buildings, walls, and roots onto `heightmap.bin` rendered ground surface (`ground(x, z)`), reducing `centerFloat` from 54 (1.77%) to 0 (0.00%) and `centerBuried` at 0 (0.00%), and minimizing corner burial/float (`anyBuried`/`anyFloat`) by splitting/re-seating slabs on sloped segments and adding retaining plinths/kerbs where needed.
   - Resolve all 1,061 `G3a` physical overlap errors across roads, footpaths, walls, vegetation, streetlights, and vehicles.
4. **Front A — The World Rebuild**:
   - Fix all 1,537 `G1` variant mismatches caused by Part-4 catalog rebuilds while keeping realistic Jaipur-physical district palette.
   - Author bespoke `handmade_p5w23` recipes & textures for `z28` hero gaps (V0.19 rework debt + Part-5 territory mandate):
     - Jaipur Railway Station West multi-bay yard/loco sheds (`c1_17`)
     - Jaipur Junction South platform canopy sheds & parcel godown bays (`c3_17`)
     - Station-south budget hotel/lodge facades with lit signage & paved forecourts (`c3_17`, `c4_17`)
     - Station-south retaining wall / stepped kerb plinths and compound gateway arches
   - Continuous compound walls with gates across residential/institutional plots (Silver Leaf School `c4_18`, Railway Colony `c2_17`, Khatipura mohallas `c2_18`/`c3_18`).
   - Night lighting discipline: emissive shop/hotel signs, street light pools along Kabir Marg, Kailash Marg, Ram Mandir Rd, Sirsi Rd, and Hasanpura Rd, warm window glow.
   - In-situ Part-4 verification props: `kitchen_bath` (visible dhaba/lodge washbasins, outdoor taps, rooftop tanks/plumbing), `micro_details` (chandeliers/signboards/switches/AC units/grilles), `market` (chai/poha carts, parcel crates, fruit stalls, signage).
   - Fix the 2 `G6c` collinearity warnings in `c2_18` and `c3_18`.
5. **Front C — Vision Proof & Final Gates**:
   - Capture AFTER full grid + closeups + skylines + extra distinct angles; inspect >=300 total frames with native vision, achieving >=150 DISTINCT PASS frames (>=40 night, >=40 golden, >=90% final pass rate, 100% on hard rubric items 3/4/5/12).
   - Produce 10 best BEFORE/AFTER pairs (exact same camera, V0.21 vs rebuilt).
   - Run all final QA gates (`qa_zones.py`, `objects:index`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `npm run build`, grade AFTER).

## 2. Baseline Metrics (V0.21 BEFORE)

### `qa_zones.py --zone z28` (BEFORE)
| Gate | Status | Errors | Warnings | Notes |
| --- | --- | ---: | ---: | --- |
| G0 zone.json schema | PASS | 0 | 0 | No `groundOverrides` authored yet |
| G1 catalog-only | FAIL | 1,537 | 0 | Stale Part-2 variant names after Part-4 rebuilds (`vegetation`, `rooftop`, `street`, `market`, `furniture`) |
| G2 footprint coverage | PASS | 0 | 0 | 100.0% across all 15 chunks |
| G3 physical | FAIL | 1,061 | 0 | `G3a` overlaps: `roads.seg.*` vs adjacent roads, footpaths, walls, trees, streetlights, vehicles |
| G4 roads | PASS | 0 | 0 | 100% road coverage |
| G5 dossier | PASS | 0 | 0 | `dossier.md` present |
| G6 handmade heuristics | WARN | 0 | 2 | `c2_18` (12 items at `x~-2995.46`), `c3_18` (12 items at `z~3475.62`) |
| **Total** | **FAIL** | **2,598** | **2** | **29,850 placements** |

### Ground Grade Audit (BEFORE — exact `jw-bake` formula)
| Metric | BEFORE Count | % of Slabs / Roots |
| --- | ---: | ---: |
| Road slabs (`roads.seg.*`) | 3,056 | 100% |
| `centerBuried` (< -1 cm) | 0 | 0.00% |
| `anyBuried` (5x5 < -1 cm) | 2,444 | 79.97% |
| `allBuried` | 0 | 0.00% |
| `centerFloat` (> +18 cm) | 54 | 1.77% |
| `anyFloat` (5x5 > +18 cm) | 2,856 | 93.46% |
| `pivotOver10cm` | 74 | 2.42% |
| Checked roots | 2,082 | 100% |
| `rootBuried` (< -12 cm) | 1 | 0.05% |
| `rootFloat` (> +18 cm) | 2 | 0.10% |
| Highest road offset | `c4_19[10]` `+0.486m` | `roads.seg.2l_7m_10m_zebra_fresh` at `-2388.8, 3780.4` |
