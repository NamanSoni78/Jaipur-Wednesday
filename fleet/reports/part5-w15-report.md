# Part 5 — Work Order 15 of 25: The West Gate (Chandpole & West Walled City, `z20`)

**Branch:** `part5/w15` (from V0.21.0 baseline `31adafc`)
**Territory:** Zone `z20` — 8 chunks (`c10_11`, `c10_12`, `c10_13`, `c10_14`, `c11_11`, `c11_12`, `c11_13`, `c11_14`), world X `0..800 m`, Z `400..2000 m`.
**Owner Debt Duties:** `micro_details` closeups (10+ frames in grid) + in-situ `market` & `kitchen_bath` closeups.

---

## 1. Baseline Audit (BEFORE Rebuild)

### 1.1 `python3 tools/part2/qa_zones.py --zone z20` (BEFORE)
- **Total placements:** 76,605 (4,394 buildings = 100% G2, 4,930 road samples = 100% G4)
- **Verdict:** **FAIL — 1,934 errors, 7 warnings**
  - **G1 catalog-only:** 482 errors (stale variant names after Part-4 `vegetation.*` and `market.*` catalog rebuilds)
  - **G3a AABB overlap:** 1,452 errors (Part-4 `roads.seg.*` kerb thickness ~0.14 m colliding with adjacent road segments, roadside walls, trees, lights, and props)
  - **G6 warnings:** 7 warnings (`G6a` in `c10_13` x4 and `c11_12` x1; `G6c` in `c10_14` x2)

### 1.2 Ground Grade (`research/qa/part5-w15/grade_z20.py`, exact `jw-bake --grade` parity — BEFORE)
Road slab vs rendered 51x51 ground mesh, 5x5 footprint (`B < -1 cm`, `F > +18 cm`; Root `< -12 cm` or `> +18 cm`):

| Chunk | Roads | Bmid | Bany | Ball | Fmid | Fany | Roots | RootB | RootF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `c10_11` | 710 | 20 | 571 | 1 | 38 | 606 | 321 | 15 | 1 |
| `c10_12` | 667 | 7 | 505 | 1 | 20 | 558 | 155 | 2 | 0 |
| `c10_13` | 474 | 14 | 350 | 0 | 10 | 390 | 101 | 1 | 0 |
| `c10_14` | 463 | 18 | 386 | 3 | 23 | 400 | 98 | 9 | 1 |
| `c11_11` | 509 | 8 | 405 | 1 | 21 | 438 | 205 | 5 | 0 |
| `c11_12` | 365 | 8 | 312 | 0 | 18 | 312 | 327 | 10 | 1 |
| `c11_13` | 406 | 11 | 328 | 0 | 5 | 340 | 59 | 2 | 0 |
| `c11_14` | 499 | 21 | 442 | 1 | 27 | 447 | 78 | 3 | 0 |
| **TOTAL** | **4,093** | **107 (2.61%)** | **3,299** | **7** | **162 (3.96%)** | **3,491** | **1,344** | **47 (3.50%)** | **3 (0.22%)** |

- Deepest road: `c10_14[75]` (`roads.seg.4l_14m_10m_tire_worn`) `-0.260 m` at `(365.8, 1716.9)`
- Highest road: `c11_12[138]` (`roads.seg.service_5m_10m_plain`) `+0.545 m` at `(559.5, 979.5)`
- `zone.json` `groundOverrides`: empty `[]`

---

## 2. Work Plan (Three Fronts)

1. **Front B — Ground War (`<= 1%` buried/floating + zero dirt-as-default):**
   - Settle all 4,093 road slabs to `groundMeshHeightAt(x, z)` so slab top sits cleanly at `+0.04..+0.09 m` (`0%` `Bmid`, `0%` `Fmid`, `0` `Ball`), and shorten/re-grade steepest slope segments to slash `Bany`/`Fany`.
   - Settle all 1,344 roots (`vegetation`, `vehicles`, `lights.post.*`) and ground-floor building/wall bases to exact `groundMeshHeightAt(x, z)` (`0%` `rootB`, `0%` `rootF`).
   - Resolve all 1,452 G3a AABB collisions (road-to-road overlap trimming/junctioning + roadside prop/wall clearance nudging) without losing road or wall continuity.
   - Populate `public/world/part2/z20/zone.json` `groundOverrides` with honest surface materials (Walled City stone/paver/asphalt fabric, Nahargarh foothill scree only on north slope).
2. **Front A — World Rebuild (GTA-6 Bar for Chandpole & West Walled City):**
   - Fix all 482 stale G1 variants (`vegetation.*` and `market.*`) with Jaipur-authentic palette diversity.
   - Hero-grade the 4 landmarks + bazaar spines:
     - **Chandpol Gate & Chandpole Hanuman Temple** (`c10_13`, `x=335, z=1555`)
     - **Choti Chaupar** (`c11_14`, `x=569, z=1690`)
     - **Iswari Lat / Sargasuli** (`c11_14`, `x=776, z=1621`)
     - **Ishwar Singh Ji Chhatri & Jai Niwas West** (`c11_12`, `x=722, z=1171`)
   - Upgrade night readability via dense bazaar shop signs, emissive window glow, string lights, and warm sodium street-light pools along Chandpole Bazaar, Purani Basti, Gangauri Bazaar, and Nahargarh Road.
   - Add in-situ `micro_details` (electric meters, damp decals, moss, postboxes, switches), `market` (vegetable/fruit/sweet/paan carts, stalls, spice displays), and `kitchen_bath` props (taps, buckets, stoves in courtyard/verandah edges) to fulfill Part-5 debt duties.
   - Curate `z_vibes` overlays inside `z20` chunks (`c10_13..c11_14`).
   - Fix all 7 G6 QA warnings (`qa_zones.py --zone z20` -> 0 errors, 0 warnings).
3. **Front C — Vision QA Gate (`>= 150` distinct PASS, `>= 300` inspected, `>= 90%` final pass):**
   - Capture BEFORE baseline frames across fixed camera grid + 10 before/after spots.
   - Capture AFTER full grid (50+ distinct cameras x 3 ToDs = 150+ frames + 10+ `micro_details`/`market`/`kitchen_bath` closeups + 3+ outside-rect skylines) via `research/qa/part5-w15/capture_w15.mjs`.
   - Inspect EVERY frame with native vision (`view_file`), log 1-to-1 in `fleet/part5/w15/vision-ledger.jsonl`, iterate on any FAIL until `>= 150` distinct PASS and `>= 90%` final pass rate with 100% on hard items (3 Night readable, 4 Grounding, 5 Wall continuity, 12 Stranger test).

---

## 3. Running Log
- `2026-12-16`: Cloned repo, branched `part5/w15`, read all mandatory specs/dossiers, ran baseline `qa_zones.py` (1,934 errors) and `grade_z20.py` (107 Bmid / 162 Fmid / 47 rootB). Started dev server on port 3015.
