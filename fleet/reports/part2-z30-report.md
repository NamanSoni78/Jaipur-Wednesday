# Part 2 — Zone Z30 Report: Statue Circle, Central Park & Tonk Road South

**Zone:** `z30` (`public/world/part2/z30/`)  
**Branch:** `part2/z30`  
**Chunks (7 × 400 m):** `c10_19`, `c11_19`, `c12_19`, `c13_19`, `c14_19`, `c15_19`, `c16_19` (`rect: [10, 19, 16, 19]`, world X ∈ [0, 2800] m, Z ∈ [3600, 4000] m)  
**Procedural Coverage Base:** 1,708 buildings (`c10_19`: 111, `c11_19`: 166, `c12_19`: 144, `c13_19`: 175, `c14_19`: 349, `c15_19`: 370, `c16_19`: 393)

---

## 1. Research & Creative Direction

Before authoring any placements, we researched Z30's real-world landmarks and extracted every named `rd` polyline from the 7 chunk files into `public/world/part2/z30/notes.md`:
- **Statue Circle (`c10_19`):** Makrana marble statue of Sawai Jai Singh II at `(52.9, 3923.0)` holding an astrological diagram, surrounded by a terraced landscaped island garden, concentric circular road (`statue circle`), and radiating avenues (`Bhagwandas Road`, `Mahavir Marg`, `Prithviraj Road`, `Sarojini Marg`, `Lajpat Marg`, `Vivekanand Marg`).
- **Central Park (`c11_19`):** Jaipur's largest urban park anchored along `Prithviraj Road` and `Hospital Road`, featuring the monumental National Flag mast (`(512.2, 3995.0)`), Stone Park sandstone sculptures, musical fountain promenade, neem/amaltas jogging track, and C-Scheme bungalows along `Ram Bilas Sarda Raod` and `Adinath Marg`.
- **Tonk Road & Surya Hospitals (`c12_19`–`c13_19`):** `Sawai Mansingh Road` (Tonk Road) commercial showrooms, `Surya Hospitals | Jaipur` (`(941.8, 3861.3)`) with 108 ambulances and medical signage, `Jaipur Metro Orange Line (u/c)`, `Motidungri Marg`, and `Underground parking Way`, transitioning eastward across `c13_19` toward Fateh Tibba.
- **Moti Doongri Road & Anandpuri Park (`c14_19`):** `Moti Doongri Road` neighborhood commercial spine and `Anandpuri Park` (`(1917.8, 3721.3)`) surrounded by buff-sandstone and cream-stucco residences.
- **Adarsh Nagar (`c15_19`–`c16_19`):** Dense 2–4 storey residential/market grid along `Bhag Singh Rd`, `Adarsh Nagar Marg`, and `Sewa Sadan Marg`, stitching cleanly into `z25` at `X = 2800`.

Following `fleet/reports/part1-w22-THEME.md`, Z30 uses the **Civic Showpiece** palette (`#dfd3bc` cream stucco, `#b5c2b2` mint sage, `#c7b08e` buff stone, `#eee8dc` Makrana marble, `#5e6f63` Kota stone, `#383a3d` granite showroom plinths, `#4b6339` neem olive) with warm 2200K streetlamps contrasted against cool 6000K showroom/hospital lighting along Tonk Road.

---

## 2. Approach & Bespoke `handmade_z30` Objects

- **Five AI Street Builder Subagents:** Chunks were authored by 5 dedicated subagents (`c10_19`+`c11_19`, `c12_19`+`c13_19`, `c14_19`, `c15_19`, `c16_19`), each reading its chunk analysis JSON, `notes.md`, theme bible, and exact catalog bboxes/variants. Every placement carries a specific `why` and `src` reference, plus per-chunk architectural notes in `public/world/part2/z30/dossier.md`.
- **Bespoke `handmade_z30` Catalog Extensions (`public/assets/objects/catalog/handmade_z30/`):**
  1. `handmade_z30.statue.jai_singh_marble.a` (`hero`, bbox `[4.2, 5.4, 4.2]`, variants `makrana_official`, `dust_15`) — Sawai Jai Singh II marble statue on red-sandstone octagonal pedestal.
  2. `handmade_z30.park.national_flag_mast.a` (`hero`, bbox `[4.2, 18.5, 4.2]`, variant `civic_standard`) — Central Park monumental tricolor mast.
  3. `handmade_z30.park.stone_sculpture.a` (`detail`, bbox `[1.8, 3.2, 1.8]`, variants `rose_karauli`, `buff_weathered`) — Central Park Stone Park carved sandstone sculptures (4 placements).
  - Validated with `python3 tools/objects/build_lods.py --category handmade_z30` and `python3 tools/objects/qa_objects.py --category handmade_z30` → **PASS (0 errors, 0 warnings)**.

---

## 3. Placement Counts

**Total Placements:** **3,918**  
**Building Coverage:** **1,708 / 1,708 (100.0%)**  
**Road Coverage:** **2,984 / 2,984 samples (100.0%)**

### By Chunk
| Chunk | Placements | Building Coverage | Road Samples |
| --- | ---: | ---: | ---: |
| `c10_19` | 413 | 111 / 111 (100.0%) | 397 / 397 (100%) |
| `c11_19` | 470 | 166 / 166 (100.0%) | 363 / 363 (100%) |
| `c12_19` | 418 | 144 / 144 (100.0%) | 431 / 431 (100%) |
| `c13_19` | 502 | 175 / 175 (100.0%) | 512 / 512 (100%) |
| `c14_19` | 663 | 349 / 349 (100.0%) | 361 / 361 (100%) |
| `c15_19` | 713 | 370 / 370 (100.0%) | 494 / 494 (100%) |
| `c16_19` | 739 | 393 / 393 (100.0%) | 426 / 426 (100%) |

### By Category
| Category | Count |
| --- | ---: |
| `roads` | 1,780 |
| `walls_gates` | 869 |
| `theme` | 615 |
| `vegetation` | 157 |
| `lights` | 117 |
| `interior_arch` | 111 |
| `heritage` | 80 |
| `street` | 55 |
| `signage` | 45 |
| `vehicles` | 34 |
| `glass` | 33 |
| `market` | 13 |
| `handmade_z30` | 6 |
| `power_infra` | 3 |

---

## 4. Gate Results & Build Verification

- **Zone QA (`python3 tools/part2/qa_zones.py --zone z30` with `build_index.py` populated for `handmade_z30`):**
  - `G0 zone.json schema`: 0 errors, 0 warnings
  - `G1 catalog-only`: 0 errors, 0 warnings
  - `G2 coverage`: 0 errors, 0 warnings (100.0% across all 7 chunks)
  - `G3 physical`: 0 errors, 0 warnings
  - `G4 roads`: 0 errors, 0 warnings (100% across all 7 chunks)
  - `G5 dossier`: 0 errors, 0 warnings
  - `G6 handmade heuristics`: 0 errors, 0 warnings
  - **Result:** `3918 placements — PASS (0 errors), 0 warning(s)`
- **Note on `public/assets/objects/index.json`:** Per §5, `index.json` was restored via `git checkout public/assets/objects/index.json` before committing so the merge pipeline regenerates it cleanly. Without `build_index.py` run at merge, `qa_zones.py` reports 6 G1 errors for the 6 `handmade_z30.*` placements in `c10_19` and `c11_19`.
- **Production Build (`npm run build`):** `next build` (Next.js 16.5.1 Turbopack + TypeScript) exited **0**.

---

## 5. QA Captures (`research/qa/part2-z30/`)

All 15 screenshots (1280×720, SwiftShader WebGL) reached `idle=True` and are logged in `research/qa/part2-z30/metrics.json`:
1. `c10_19-statue_circle-day.png` (`mean=0.4988`, `sky=0.677`, `city=0.3638`)
2. `c10_19-statue_circle-golden.png` (`mean=0.2375`, `sky=0.2987`, `city=0.1854`)
3. `c10_19-statue_circle-night.png` (`mean=0.0685`, `sky=0.0269`, `city=0.0967`)
4. `c11_19-central_park-day.png` (`mean=0.5130`, `sky=0.7258`, `city=0.3557`)
5. `c11_19-central_park-golden.png` (`mean=0.2378`, `sky=0.3207`, `city=0.1711`)
6. `c11_19-central_park-night.png` (`mean=0.0245`, `sky=0.0232`, `city=0.0258`)
7. `c12_19-tonk_rd-day.png` (`mean=0.5603`, `sky=0.7349`, `city=0.4290`)
8. `c12_19-tonk_rd-golden.png` (`mean=0.3116`, `sky=0.4071`, `city=0.2358`)
9. `c12_19-tonk_rd-night.png` (`mean=0.0581`, `sky=0.0243`, `city=0.0812`)
10. `c15_19-adarsh_nagar-day.png` (`mean=0.5407`, `sky=0.7146`, `city=0.4096`)
11. `c15_19-adarsh_nagar-golden.png` (`mean=0.2625`, `sky=0.3104`, `city=0.2196`)
12. `c15_19-adarsh_nagar-night.png` (`mean=0.0396`, `sky=0.0218`, `city=0.0521`)
13. `objectlab-jai_singh_marble.png` (`mean=0.5885`)
14. `objectlab-national_flag_mast.png` (`mean=0.6207`)
15. `objectlab-stone_sculpture.png` (`mean=0.5794`)

---

## 6. Border Stitching & Honest Limitations

- **Border Stitching:** Roads along `Z = 3600` (north border with `z23` across `c10_19`–`c13_19` and `z24` across `c14_19`–`c16_19`), `X = 0` (west border with `z29` at `c10_19`), and `X = 2800` (east border with `z25` at `c16_19`, notably `Bhag Singh Rd`) terminate within ≤2 m of chunk edges for clean handoff.
- **Honest Limitations:**
  - Because each building footprint is represented primarily by 1–2 primary facade/wall/arch compositions rather than full 4-sided enclosed courtyard multi-kit assemblies on every residential plot, street-level silhouettes in dense residential chunks (`c14_19`–`c16_19`) read as rhythmic facade/compound-wall rows rather than full enclosed 3D building volumes.
  - Central Park's south boundary (`Z = 4000` in `c11_19`) is the southern edge of Z30; the southern half of Central Park itself lies in the adjacent chunk south of `Z = 4000` (outside Z30).
