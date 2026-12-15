# Part 5 — Work Order 14 Report: Civil Lines & Sindhi Camp Approach (`z19`)

**Agent:** Gemini 4 Neon — Instance 14 of 25 (`part5/w14`)  
**Territory:** `z19` — Civil Lines & Sindhi Camp Approach (`10` chunks: `c5_12`, `c5_13`, `c6_12`, `c6_13`, `c7_12`, `c7_13`, `c8_12`, `c8_13`, `c9_12`, `c9_13`)  
**Baseline Commit:** `31adafc` (V0.21.0 production)  
**Branch:** `part5/w14`

---

## 1. Baseline Audit (BEFORE Rebuild)

### 1.1 Hard Gate QA (`python3 tools/part2/qa_zones.py --zone z19`)
- **Total placements:** `39,612` across 10 chunks (`5,198` procedural building footprints, `4,930` road slabs)
- **Result:** **FAIL — 2,923 errors, 0 warnings**
  - **G0 schema:** 0 errors
  - **G1 catalog-only:** **1,654 errors** (0 missing refs; 1,654 stale variant names across 203 unique `(ref, variant)` pairs from Part-4 catalog rebuilds on `vegetation.*`, `doors.*`, `rooftop.*`, `furniture.*`, `street.*`, `market.*`)
  - **G2 coverage:** 0 errors (100.0% across all 10 chunks)
  - **G3a physical AABB overlaps:** **1,269 errors** (road-to-road, road-to-footpath, road-to-tree, road-to-light, road-to-wall, and road-to-vehicle overlaps)
  - **G4 roads:** 0 errors (100% polyline coverage)
  - **G5 dossier:** 0 errors
  - **G6 handmade heuristics:** 0 errors, 0 warnings

### 1.2 Baseline Ground Grade (`research/qa/part5-w14/grade_z19.py` — exact mirror of `jw-bake --grade`, 5×5 footprint on 51×51 ground mesh)

| Chunk | Roads | Center Buried (`Bmid`) | Any Buried (`Bany`) | All Buried (`Ball`) | Center Float (`Fmid`) | Any Float (`Fany`) | Roots | Root Buried | Root Float |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `c5_12` | 435 | 10 | 350 | 1 | 21 | 372 | 286 | 2 | 2 |
| `c5_13` | 550 | 9 | 479 | 1 | 41 | 511 | 436 | 10 | 6 |
| `c6_12` | 503 | 3 | 338 | 0 | 11 | 416 | 271 | 2 | 1 |
| `c6_13` | 383 | 1 | 261 | 0 | 18 | 341 | 446 | 3 | 3 |
| `c7_12` | 604 | 8 | 490 | 1 | 22 | 547 | 154 | 2 | 0 |
| `c7_13` | 575 | 9 | 443 | 2 | 17 | 521 | 240 | 2 | 0 |
| `c8_12` | 289 | 29 | 250 | 3 | 5 | 257 | 494 | 35 | 27 |
| `c8_13` | 469 | 2 | 360 | 0 | 15 | 424 | 226 | 4 | 0 |
| `c9_12` | 577 | 7 | 476 | 1 | 7 | 516 | 173 | 2 | 0 |
| `c9_13` | 545 | 6 | 375 | 0 | 18 | 480 | 197 | 2 | 0 |
| **TOTAL** | **4,930** | **84 (1.70%)** | **3,822** | **9** | **175 (3.55%)** | **4,385** | **2,923** | **64** | **39** |

- **Deepest road slab:** `c8_12[3992]` `roads.seg.service_5m_5m` at `(-668.55, 76.274, 886.25)` = **-0.3106 m**
- **Highest road slab:** `c8_12[30]` `roads.seg.2l_7m_5m_dashed` at `(-715.16, 69.689, 1141.92)` = **+0.4228 m**

### 1.3 Native Vision Baseline Diagnosis (BEFORE captures)
1. **Detached 2D wall flats instead of enclosed 3D buildings:** Across Civil Lines (`c5_13`), Headgevar Circle (`c6_12`), and Sindhi Camp (`c8_13`), Part-2 buildings were assembled as single thin wall panels with no side returns, roofs, or plinths — reading as scattered cardboard movie flats on open grey terrain.
2. **Broken Hero Landmarks:**
   - *Colonial Church (`c5_13`, `b197`):* Currently a Hindu temple shikhara floating ~1 m in mid-air above an open chhatri gazebo with two freestanding stained-glass panels on bare dirt.
   - *Sindhi Camp Bus Stand (`c8_13`):* Buses parked beside tiny 3m boxes on barren grey terrain with no terminal hall, no cantilevered boarding canopies, no forecourt paving, and no illuminated RSRTC gateway signage.
   - *Headgevar Circle (`c6_12`):* A tree grows directly through the foreground asphalt road slab; stray 2×2 m Kota tiles float in open dirt; a parked car clips into a detached wall panel.
3. **Ground & Dirt Problem:** Bare grey-beige default terrain dominates open plazas and road verges; road slabs show misaligned kerbs and buried/floating centers on slopes (`c8_12`, `c5_13`).
4. **In-Situ Asset Debt (§7):** `z19` currently has `0` `kitchen_bath` placements and `0` `micro_details` placements (`457` `market` placements).

---

## 2. Rebuild Plan (Fronts A, B & C)

1. **Bespoke `handmade_p5w14` Architectural & Ground Catalog (16 recipes + 2 textures):**
   - Full enclosed 3D Jaipur building archetypes (with stone plinths, 4 enclosed walls, cornices, parapets, chhajjas, and warm night-lit emissive windows): Civil Lines 1F/2F colonial kothis, 2F commercial shophouses, 3F Sindhi Camp transit hotel blocks, 2F Purani Basti pink havelis, 2F mohalla houses, and Subhash Nagar industrial godowns.
   - True bespoke 3D Hero Landmarks: Colonial Church (`c5_13`), Sindhi Camp RSRTC Bus Terminal + Platform Canopies (`c8_13`), SSG Pareek PG College (`c7_13`), Shri Radha Gopinath Ji Mandir (`c9_13`), and Headgevar Circle Pavilion (`c6_12`).
   - Ground/Wall architecture: Kota & sandstone 10×10 m plaza slabs, battered quartzite retaining walls for Nahargarh slopes (`c8_12`, `c9_12`), and continuous Civil Lines compound walls.
2. **Front B — The Ground War:**
   - Re-snap EVERY road slab across all 10 chunks to `groundMeshHeightAt(x, z)` (the exact 51×51 rendered ground mesh + 0.02 m lift) so `Bmid` and `Fmid` drop from 1.70%/3.55% to **< 0.5% (target 0.0%)**, and re-snap all roots (`vegetation`, `vehicles`, `lights.post`, buildings) so `rootB` and `rootF` drop to **0**.
   - Add battered quartzite retaining walls along steep slopes (`c8_12`, `c9_12`), Kota/sandstone forecourt paving around all 5 hero landmarks, and document rich `groundOverrides` in `zone.json`.
3. **Front A — The World & QA Cleanup:**
   - Remap all 1,654 G1 stale variants to exact Part-4 equivalents (0 G1 errors).
   - Resolve all 1,269 G3a AABB overlaps (remove trees/cars/props clipping through roads; eliminate overlapping duplicate road/footpath slabs) while keeping 100% G2 building coverage and 100% G4 road coverage.
   - Upgrade building footprints (`src="b<i>"`) across all 10 chunks from flat cardboard panels to full enclosed 3D `handmade_p5w14.bldg.*` buildings oriented to real OSM footprints and streets, with warm night window glow and streetlamp rhythm.
   - Place authentic `kitchen_bath` (dhaba steel washbasins, courtyard brass taps, steel balti buckets) and `micro_details` (utility walls, bazaar entrance fixtures, door numbers, CCTV, leaking ACs) in-situ across `z19` and verify `>= 10` closeups.
4. **Front C — Vision Gate (`>= 150` distinct PASS frames, `>= 300` total inspected):**
   - Full fixed-camera grid across all 10 chunks × Day / Golden / Night + closeups + external skylines, 1-to-1 `fleet/part5/w14/vision-ledger.jsonl`, 10 best BEFORE/AFTER pairs, and full §8 verification gates.

---

## 3. Running Log
- **Milestone 1:** Baseline audit complete (`qa_zones.py` 2,923 errors; `grade_z19.py` 84 buried / 175 floating road centers; BEFORE baseline visual inspection complete).
- **Next:** Author `handmade_p5w14` recipes & textures, run `objects:index` + `qa_objects.py` + `qa_textures.py`, then execute full `z19` ground + world rebuild.
