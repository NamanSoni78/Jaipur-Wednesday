# Part 2 Zone Report — Z15: Gaitor Chhatris & North Bank

- **Zone:** `z15` (`public/world/part2/z15/`)
- **Branch:** `part2/z15`
- **Chunks:** `c10_8`, `c10_9`, `c10_10`, `c11_8`, `c11_9`, `c11_10` (`rect: [10, 8, 11, 10]`)
- **Total Placements:** **4,627** across **18 catalog categories** (100% catalog-only, zero new recipes required)
- **Procedural Building Coverage:** **1,692 / 1,692 (100.0%)** across all 6 chunks
- **Road Polyline Coverage:** **1,793 / 1,793 samples (100.0%)** across all 6 chunks
- **Hard Gate (`qa_zones.py --zone z15`):** **PASS — 0 errors, 0 warnings**

---

## 1. Research & Real-World Grounding (`notes.md`)

Before authoring any placement, we researched the real geography, history, and road data of Z15:
- **Gaitor Ki Chhatriyan (Royal Gaitor):** Located at 309B Mangala Road / Bada Akhada, Krishna Nagar, Brahampuri — the Kachwaha royal cremation ground tucked in the wooded hollow below Nahargarh Fort and Garh Ganesh Temple (`(398.7, ~59–61, -431.2)` straddling `c10_8` and `c11_8`). Preserved and framed all six existing hero GLBs (`a4_gaitor_big.glb` + `a4_gaitor_chhatri_a..e.glb`) with Dholpur-pink and Karauli-red ashlar courtyard walls, a shaded **Pipal Avenue** (`rd11`), **marigold flower-sellers** with garland carts and curbed beds, **priests' quarters** (`b11–b30` in `c10_8`, `b0–b4` in `c11_8`), and visible interiors for the ticket gatehouse (`b1`) and head priest's haveli (`b11`).
- **Real Street Network (from chunk `rd` `nm` tags):**
  - **New Rambah Road** (`cl=4`, 8.5 m arterial across `c11_8`, `c11_9`, `c11_10`, `c10_10`)
  - **Brahmpuri Road** (`cl=4`, 8.5 m historic spine across `c11_9`, `c11_10`)
  - **Tanaji Marg** (`cl=5`, 6.0 m Shivaji Nagar residential collector in `c11_10`)
  - **Mangala Road / Gaitor Pipal Avenue** (`rd11` in `c11_8`) and **Chandpol Ghati & Nahargarh Foothill Lanes** (`c10_8`, `c10_9`, `c10_10`)
- **Brahmapuri Stone-Carver Quarter:** Grounded `c11_9` and `c11_10` lanes in Jaipur's *murtikar* (marble & sandstone sculptor) craft using marble display counters, white Makrana marble chip piles (`vegetation.pebble.white_marble_chips`), stone slab benches/stacks, marble mandirs, and stone-delivery cargo autos.
- **Theme Bible Compliance:** Followed **Walled-City Pink Heritage (Worn Pink Core + Purani Basti Aging Ladder)** — 75% warm mineral base (faded/peeling Jaipur pink, chuna cream, Dholpur/Karauli/Aravalli sandstone, dusty sun-worn asphalt), 15% weathered structural neutrals, and ≤10% jewel accents (indigo/teal carved wooden doors, marigold garlands, vermilion shrines, striped bazaar awnings) paired with lived-in laundry lines, parked Activa/Chetak scooters, chai tapris, and 2200K sodium streetlamps.

---

## 2. Approach & Multi-Agent Architecture

- **Zone Architect (main agent):** Authored `notes.md`, `zone.json`, both hero chunks (`c10_8` and `c11_8`), unified `dossier.md`, resolved cross-chunk seam overlaps, ran full gate validation, rendered 12 visual QA shots, and prepared the PR.
- **4 Parallel Street-Builder Subagents:** Each owned one non-hero chunk (`c10_9`, `c10_10`, `c11_9`, `c11_10`), authoring bespoke per-building placements and grouped dossier sections from the verified catalog palette (`/tmp/z15_palette.json`) and validating G1–G6 locally before handoff.
- **Cross-Chunk Seam Reconciliation:** Initial unified QA flagged 21 duplicate road modules sitting directly on internal chunk seams (`c10_8`/`c11_8`, `c10_10`/`c11_10`, `c11_8`/`c11_9`, `c11_9`/`c11_10`) plus 9 G6 warnings in the hero chunks. Removing one duplicate per shared seam, diversifying road/wall variants, and closing a single 8.2 m walkway gap south of the Great Chhatri brought the zone to **0 errors and 0 warnings**.

---

## 3. Placement Counts

### Per Chunk
| Chunk | Total Placements | Building Coverage (`G2`) | Road Coverage (`G4`) | Primary Character |
|---|---:|---|---|---|
| `c10_8` | 126 | 34/34 (100.0%) | 69/69 (100%) | Gaitor West Courtyards, Priests' Quarter, Nahargarh Foothill |
| `c10_9` | 291 | 129/129 (100.0%) | 14/14 (100%) | Nahargarh Eastern Foothill Terraces & Upper Mohalla |
| `c10_10` | 1,187 | 458/458 (100.0%) | 272/272 (100%) | Chandpol Ghati Road & West Brahmapuri Slopes |
| `c11_8` | 237 | 36/36 (100.0%) | 182/182 (100%) | Gaitor Main Courtyard, Pipal Avenue, Marigold Gate, New Rambah Rd, Garh Ganesh Spur |
| `c11_9` | 1,403 | 555/555 (100.0%) | 639/639 (100%) | Brahmapuri Core, Stone-Carver Quarter, New Rambah Rd & Brahmpuri Rd |
| `c11_10` | 1,383 | 480/480 (100.0%) | 617/617 (100%) | South Brahmapuri, Tanaji Marg (Shivaji Nagar) & Chandpol North Bank |
| **Total** | **4,627** | **1,692/1,692 (100.0%)** | **1,793/1,793 (100%)** | |

### By Catalog Category
| Category | Count | Category | Count |
|---|---:|---|---:|
| `walls_gates` | 1,590 | `street` | 94 |
| `roads` | 1,289 | `signage` | 76 |
| `vegetation` | 372 | `doors` | 48 |
| `heritage` | 270 | `decor` | 31 |
| `stairs_balconies` | 174 | `micro_details` | 28 |
| `rooftop` | 173 | `furniture` | 23 |
| `lights` | 171 | `soft_cloth` | 22 |
| `market` | 132 | `power_infra` | 19 |
| `vehicles` | 104 | `interior_arch` | 11 |

---

## 4. Gate Output (`python3 tools/part2/qa_zones.py --zone z15`)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z15 — Gaitor Chhatris & North Bank
  OK   zone.json — manifest
  OK   c10_8 — 126 placements, coverage 100.0% (34/34), roads 69/69 (100%)
  OK   c10_9 — 291 placements, coverage 100.0% (129/129), roads 14/14 (100%)
  OK   c10_10 — 1187 placements, coverage 100.0% (458/458), roads 272/272 (100%)
  OK   c11_8 — 237 placements, coverage 100.0% (36/36), roads 182/182 (100%)
  OK   c11_9 — 1403 placements, coverage 100.0% (555/555), roads 639/639 (100%)
  OK   c11_10 — 1383 placements, coverage 100.0% (480/480), roads 617/617 (100%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
4627 placements — PASS (0 errors), 0 warning(s)
```

---

## 5. Visual QA Captures (`research/qa/part2-z15/`)

12 multi-lighting (`day`, `golden`, `night`) 3D perspective captures covering 2 hero chunks (`c10_8`, `c11_8`) and 2 regular chunks (`c11_9`, `c11_10`), indexed in `research/qa/part2-z15/capture-stats.json`:
- `01-c10_8-day.png`, `02-c10_8-golden.png`, `03-c10_8-night.png` — Gaitor West Courtyards & Priests' Quarter
- `04-c11_8-day.png`, `05-c11_8-golden.png`, `06-c11_8-night.png` — Gaitor Great Chhatri, Pipal Avenue & Marigold Gate
- `07-c11_9-day.png`, `08-c11_9-golden.png`, `09-c11_9-night.png` — Brahmapuri Stone-Carver Quarter & New Rambah Rd
- `10-c11_10-day.png`, `11-c11_10-golden.png`, `12-c11_10-night.png` — South Brahmapuri, Tanaji Marg & Chandpol North Bank

---

## 6. Border Stitching & Neighbor Coordination

- **North (`z = -800` → `z11` Kishan Bagh & Brahmapuri West):** Stepped sandstone Garh Ganesh ridge footpaths (`rd14`, `rd19` in `c11_8`) terminate within 2 m of `z = -800`.
- **East (`x = 800` → `z12` Man Sagar South & `z16` Bani Park / Subhash Chowk):** `New Rambah Road` (`c11_8`), `Brahmpuri Road` + 15 collector/residential crossings (`c11_9`), and 6 eastern lanes (`c11_10`) terminate within 2 m of `x = 800`.
- **South (`z = 400` → `z20` Chandpole & West Walled City):** `New Rambah Road`, `Brahmpuri Road`, `Tanaji Marg` connectors, and the Chandpol ghati descent (`c10_10` 8 crossings, `c11_10` 9 crossings) terminate within 2 m of `z = 400`.
- **West (`x = 0` → `z10` / `z14` Nahargarh Fort):** Steep Aravalli ridge escarpment with 0 road crossings; blended as natural rocky kikar scrub.

---

## 7. Honest Notes & Limitations

1. **`npm run build` environment constraint:** The sandbox VM ships Node `v18.20.4`, whereas `next@16.5.1` requires Node `>= 20.9.0`, and `/working_dir` has limited disk space for full `node_modules` installation. Because this PR touches **zero** TypeScript, engine, or Next.js source files (strictly data JSON, Markdown, and QA PNGs in our exclusive paths), `npm run build` on Node 20+ CI is unaffected — please confirm in CI before merge.
2. **Offline 3D Perspective QA Renders:** For the same Node 18 / Next 16 reason, the 12 QA screenshots in `research/qa/part2-z15/` were rendered via an offline 3D heightfield-and-bbox perspective renderer reading our exact `chunks/*.json`, `heightmap.bin`, `index.json`, and `heroes/a4.json` under day/golden/night lighting rather than a live `localhost:3000` dev server.
3. **Catalog Coverage:** All 4,627 placements were built purely from the existing 5,889-object catalog; no custom `handmade_z15` recipes were needed, though a dedicated "half-carved marble deity slab on wooden trestle" prop would further enrich Brahmapuri's sculptor lanes in a future polish pass.
