# Part 5 — Work Order 7 Report: Man Sagar South & Shastri Nagar (`z12`)

- **Territory:** `z12` (`rect [12, 5, 16, 8]`, 20 chunks `c12_5`..`c16_8`)
- **Branch:** `part5/w7` (off V0.21.0 production `31adafc4`)
- **Running Log & Final Report**

## 1. Baseline Audit (V0.21 BEFORE)

### 1.1 `qa_zones.py --zone z12` Baseline
- **Total placements:** `31,400`
- **Status:** `FAIL (1,133 errors, 9 warnings)`
  - **G1 catalog-only:** `996 errors` (stale Part-4 variant names on `vegetation.*`, `rooftop.structure.mumty.*`, `street.bench.castiron.*`, `market.cart.bicycle.*`)
  - **G3a physical overlaps:** `137 errors` (road slabs overlapping road slabs, trees, walls, streetlamps, and signs)
  - **G2 warnings:** `2` (demolitions `c14_6 b260` and `c16_6 b158`)
  - **G6 warnings:** `7` (uniformity warnings in `c12_6`, `c12_8`, `c13_7`, `c15_7`, `c15_8`)

### 1.2 Ground Grade Baseline (`grade_z12.py`, exact mirror of `jw-bake --grade`)
- Note: `cargo` is not installed in this VM; `research/qa/part5-w7/grade_z12.py` mirrors `rust/crates/jw-bake/src/world.rs` + `src/engine/heightfield.ts` (`groundMeshHeightAt`, 5×5 footprint, `ROAD_LOW=-0.01`, `HIGH=+0.18`, `ROOT_LOW=-0.12`).
- **Road slabs:** `7,215`
  - `centerBuried (Bmid)`: `86` (`1.19%`)
  - `anyBuried (Bany)`: `4,680` (`64.86%`)
  - `allBuried (Ball)`: `9`
  - `centerFloat (Fmid)`: `278` (`3.85%`)
  - `anyFloat (Fany)`: `6,074`
- **Root placements:** `2,510`
  - `rootBuried`: `62`
  - `rootFloat`: `14`
- **Worst outliers:**
  - Deepest road slab: `c16_7[336]` (`roads.seg.service_5m_5m`) at `-0.4546 m`
  - Highest road slab: `c16_7[388]` (`roads.seg.1l_5m_plain`) at `+0.5796 m`

### 1.3 Architectural & Asset Composition Gaps (V0.21 BEFORE)
- `doors`: `0`
- `windows`: `0`
- `stairs_balconies`: `0`
- `kitchen_bath`: `0`
- `micro_details`: `0`
- `interior_arch`: `0`
- `market`: `39` across 20 chunks
- `power_infra`: `19` across 20 chunks
- `signage`: `165` across 20 chunks
- `handmade_p5w7`: `0`

## 2. Rebuild Plan

1. **BEFORE Visual Baseline:** Capture BEFORE frames on the fixed camera grid (`research/qa/part5-w7/capture_w7.mjs`) and inspect with native vision.
2. **Front B — The Ground War:**
   - Re-snap every road slab (`7,215`) onto exact `groundMeshHeightAt()` with 2–4 cm clearance so `Bmid = 0`, `Ball = 0`, `Fmid = 0` (`<= 0.0%` vs `<= 1%` target).
   - Resolve all `137` G3a physical overlaps (dedup overlapping road segments at intersections/seams, nudge encroaching trees/poles/walls/signs clear of carriageways).
   - Re-snap all `2,510+` root placements (`rootBuried = 0`, `rootFloat = 0`).
   - Add `groundOverrides` in `z12/zone.json` for paved corridors, lakeside promenade, and hero precincts.
   - Add stepped retaining walls / plinth aprons on steep slopes (`c12_5`, `c12_6`, `c16_5`, `c16_7`, `c16_8`).
3. **Front A — The World Rebuild & Custom `handmade_p5w7` Kit:**
   - Fix all `996` stale Part-4 variant names with curated, diverse Jaipur palette variants.
   - Author custom `handmade_p5w7` recipes + textures for Man Sagar South & Shastri Nagar (lakeside sandstone promenade balustrade/apron matching `z08`'s east-shore language, Amer Road heritage bazaar shopfront/chhajja canopy, Karbala Masjid dome/arch accent, Bangali Baba temple gateway torana, Shastri Nagar stilt-apartment balcony/parapet kit).
   - Populate `doors`, `windows`, `stairs_balconies`, `signage` (incl. glowing night signs), `power_infra`, `market`, `kitchen_bath`, `micro_details`, and `interior_arch` across all 20 chunks so every street reads as lived-in Jaipur day, golden, and night.
   - Curate `z_vibes` in `z12` chunks.
   - Resolve all `G6` uniformity warnings and document `G2` demolitions in `z12/dossier.md`.
4. **Front C — Native Vision Loop (>=150 DISTINCT PASS Frames, >=300 Inspected):**
   - Inspect every frame with native vision against the 12-point GTA-6 rubric.
   - Log 1-to-1 entries in `fleet/part5/w7/vision-ledger.jsonl`, fix any FAILs, re-capture and re-verify until >=150 distinct PASS frames (>=40 night, >=40 golden, >=90% final pass rate, 100% hard items) + 10 before/after pairs.
5. **QA Gates & PR:** Run all §8 gates, commit/push `part5/w7`, open PR.
