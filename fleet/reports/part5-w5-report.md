# Part 5 — Work Order 5 Report: Jal Mahal & Man Sagar Lake (`z08`)

- **Agent:** Gemini 4 Neon (Instance 5 of 25)
- **Branch:** `part5/w5` (baseline `31adafc` / V0.21.0 production)
- **Territory:** `z08` — Jal Mahal & Man Sagar Lake (`rect [14, 3, 16, 4]`, 6 chunks: `c14_3`, `c14_4`, `c15_3`, `c15_4`, `c16_3`, `c16_4`)
- **Status:** In Progress (Work Plan & Baseline Established)

---

## 1. Baseline Audit (V0.21.0 — Before Changes)

### 1.1 Zone QA Baseline (`python3 tools/part2/qa_zones.py --zone z08`)
- **Total placements:** 4,523 (`c14_3`: 1,005; `c14_4`: 1,403; `c15_3`: 0; `c15_4`: 1,095; `c16_3`: 400; `c16_4`: 620)
- **Result:** **FAIL — 1,434 errors, 0 warnings**
  - **G1 (catalog-only):** **1,298 errors** — Part-4 catalog rebuilds renamed variants on `vegetation.*`, `street.bench.*`, `market.*`, `decor.*`, and `furniture.*` while V0.21 world placements still referenced V0.20 variant strings.
  - **G3a (physical overlap):** **136 errors** — adjacent road slabs and footpaths overlapping >2 cm, plus street props/vehicles/trees/bins overlapping footpaths and road segments.
  - **G0 / G2 / G4 / G5 / G6:** 0 errors.

### 1.2 Grade Baseline (Exact mirror of `jw-bake --grade`: `research/qa/part5-w5/grade_z08.py`)
*(Note: `cargo` is unavailable in this sandbox VM; `grade_z08.py` implements the exact `jw-height` / `jw-bake` 51×51 ground mesh triangle interpolation + 0.02 m lift + 5×5 road slab sampling with thresholds `ROAD_LOW = -0.01 m`, `ROOT_LOW = -0.12 m`, `HIGH = +0.18 m`.)*

| Chunk | Total | Road Slabs | Bmid | Bany | Ball | Fmid | Fany | Roots | rootB | rootF | Footpaths | fpB | fpF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `c14_3` | 1,005 | 9 | 1 | 9 | 0 | 0 | 7 | 151 | 1 | 7 | 78 | 0 | 73 |
| `c14_4` | 1,403 | 68 | 0 | 56 | 0 | 1 | 62 | 298 | 2 | 8 | 101 | 0 | 101 |
| `c15_3` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c15_4` | 1,095 | 38 | 0 | 12 | 0 | 1 | 16 | 597 | 0 | 179 | 61 | 0 | 59 |
| `c16_3` | 400 | 2 | 0 | 2 | 0 | 0 | 2 | 360 | 4 | 0 | 0 | 0 | 0 |
| `c16_4` | 620 | 44 | 0 | 27 | 0 | 1 | 25 | 396 | 1 | 0 | 0 | 0 | 0 |
| **TOTAL** | **4,523** | **161** | **1** | **106** | **0** | **3** | **112** | **1,802** | **8** | **194** | **240** | **0** | **233** |

---

## 2. Work Plan (Three Fronts)

### Front A — The World (`z08` Rebuild & `handmade_p5w5` Custom Look)
1. **Fix all 1,298 G1 variant mismatches** cleanly by mapping each placement to the semantically appropriate Part-4 rebuilt variant (preserving Jaipur palette diversity and avoiding G6 monotony).
2. **Fix all 136 G3a overlaps** by properly spacing/stepping road slabs, footpaths, and street-level props/vehicles/trees so nothing clips into pavements or curbs.
3. **Custom `handmade_p5w5` recipes & textures** (strictly under `public/assets/objects/catalog/handmade_p5w5/` and `public/assets/objects/tex/handmade_p5w5/`):
   - Lakefront red-sandstone **retaining wall / embankment kerb** modules for stepped slope transitions (eliminating exposed dirt seams along Amer Rd & Kiari Bagh).
   - **Jal Mahal illuminated façade & ghat lantern accents** (warm golden-amber emissive niches/diyas/string-light anchors for postcard night reflections on Man Sagar Lake).
   - **Jaipur heritage lakefront parapet & bazaar colonnade details** with authentic weathered Karauli/Dholpur sandstone & lime plaster textures (Pollinations AI organic textures downscaled to 64 px + crisp SVGs).
4. **Wall continuity & street read**: audit Amer Road compound walls, Kiari Bagh perimeter walls, and Man Sagar Dam PWD compound walls; close gaps with grounded `walls_gates` modules and gates.
5. **Part-4 in-situ debt verification**: ensure `kitchen_bath`, `micro_details`, and `market` props are richly represented and visually inspected in-situ across Amer Road bazaar, Kiari Bagh tea kiosk, and Dam PWD quarters (10+ closeup cameras).
6. **Curate `z_vibes`** overlay placements falling inside `z08` (`c14_3`, `c14_4`, `c15_3`, `c15_4`).

### Front B — The Ground War
1. **Road slabs**: lift/settle every `roads.seg.*` slab to the rendered `groundMeshHeightAt` + stepped retaining/kerb transitions so `Bmid = 0`, `Fmid = 0`, and `<= 1%` slab burial/float across `z08`.
2. **Root placements (`rootB`, `rootF`)**: settle all `vegetation.*`, `vehicles.*`, and `lights.post.*` roots onto grade (and lower `charbagh.lawn.panel.a` profile or ground-seat Kiari Bagh flora so `rootF` drops from 194 to `<= 1%`).
3. **Footpaths**: re-seat all 240 `roads.footpath.*` slabs cleanly on grade with zero floating edges and zero overlap with road slabs or street furniture.
4. **Update `zone.json` `groundOverrides` & `authorNotes`** documenting surface material treatment.

### Front C — Vision Proof (>=150 Distinct PASS Frames)
1. Build fixed-camera Playwright harness `research/qa/part5-w5/capture_w5.mjs` (52 fixed cameras × 3 ToD = 156 distinct frames: 52 day, 52 golden, 52 night; 30+ water frames; 12+ Part-4 debt closeups; 4 skyline frames from outside `z08` looking in; 4 ground closeups).
2. Capture BEFORE baseline grid before modifying world data.
3. Run iterative capture -> native-vision inspection -> fix -> re-capture loop logging every single frame 1-to-1 in `fleet/part5/w5/vision-ledger.jsonl` until >=150 distinct PASS frames, >=300 total inspected frames, >=90% final pass rate, 100% hard items (3/4/5/12), and 10 best before/after pairs committed.
