# Part 2 Zone Report — Z08: Jal Mahal & Man Sagar Lake

- **Branch:** `part2/z08`
- **Zone:** `z08` (`c14_3`, `c14_4`, `c15_3`, `c15_4`, `c16_3`, `c16_4`)
- **Total Placements:** **639** across 6 chunks (68/68 procedural buildings replaced = **100.0%** G2 coverage; 212/212 road samples = **100.0%** G4 coverage)

---

## 1. Research & Grounding

Before authoring placements, we researched Jal Mahal, Man Sagar Lake, the JDA/KGK Group 1 km lakefront promenade restoration, and the chunk `rd` polylines (`public/world/part2/z08/notes.md`):
- **Jal Mahal (`b12` in `c14_4`):** Five-storey Rajput–Mughal water palace (c. 1699 / mid-18th c. Sawai Jai Singh II & Madho Singh I) standing in Man Sagar Lake (`26.44 m` water surface). Only the top Chameli Bagh terrace, arched sandstone bays, and four octagonal corner *chhatris* sit above water.
- **Amer Road & West Promenade (`c14_3`, `c14_4`):** 11 m arterial (`Amer Road` / `Amer Road , JAIPUR`) paired with a 1 km red-sandstone promenade, stepped ghats, viewing platforms, evening sunset vendors (chai tapris, bhutta carts, chaat/kulfi stalls, binocular-wallahs), paid parking, and stormwater culvert outfalls.
- **Char-Bagh / Kiari Bagh & Man Sagar Dam (`c15_4`, `c16_3`, `c16_4`):** South-east garden axis with baradari, lotus fountain, winding jogging promenade (`rd1`, 84 pts), outfall drains, and the east-bank dam sluice compound & Aravalli foothill scrub.

---

## 2. Approach & Craft Decisions

- **Subagent Architecture:** Split the zone across three specialized street-builder subagents (`c14_4` Hero Chunk, `c14_3` North Promenade, and `c15_3`/`c15_4`/`c16_3`/`c16_4` Char-Bagh & East Bank), with every placement authored by deliberate AI decision (zero rule-based generator loops) and backed by per-group reasoning in `public/world/part2/z08/dossier.md`.
- **Theme Bible Compliance (District 5 + Waterfront):** Anchored 75% of every frame in warm mineral surfaces (Karauli red sandstone, Dholpur pink, Aravalli buff sandstone, weathered Jaipur pink plaster, chuna ivory, dusty asphalt, Kota stone pavers), 15% weathered neutrals, and <=10% bazaar accents in vendor carts, awnings, and signage.
- **Waterfront Rule:** Maintained zero buildings between the shore road and Man Sagar Lake except stepped ghats (`heritage.water.ghat.*`) and the Jal Mahal island (`b12`).

---

## 3. Placement Counts

### By Chunk
| Chunk | Placements | Buildings Replaced | Road Samples Covered | Role |
|---|---:|---:|---:|---|
| `c14_3` | 168 | 29 / 29 (100%) | 9 / 9 (100%) | Amer Road north frontage & 3-tier sandstone ghats |
| `c14_4` | 218 | 28 / 28 (100%) | 79 / 79 (100%) | **Hero:** Jal Mahal island, Amer Road, sunset promenade |
| `c15_3` | 0 | 0 / 0 | 0 / 0 | Pure open Man Sagar Lake water (`26.44 m` surface) |
| `c15_4` | 131 | 6 / 6 (100%) | 77 / 77 (100%) | Char-Bagh / Kiari Bagh axis & SE jogging promenade |
| `c16_3` | 30 | 0 / 0 | 2 / 2 (100%) | NE Aravalli foothill wilds & border track |
| `c16_4` | 92 | 5 / 5 (100%) | 45 / 45 (100%) | Man Sagar Dam sluice compound & east-bank foothills |
| **Total** | **639** | **68 / 68 (100%)** | **212 / 212 (100%)** | |

### By Category
- `roads`: 154
- `heritage`: 133
- `vegetation`: 127
- `walls_gates`: 68
- `street`: 30
- `lights`: 29
- `market`: 28
- `rooftop`: 17
- `vehicles`: 14
- `signage`: 12
- `stairs_balconies`: 8
- `soft_cloth`: 7
- `furniture`: 5
- `power_infra`: 4
- `decor`: 3

---

## 4. Gate Output

- `python3 tools/part2/qa_zones.py --zone z08` → **PASS: 639 placements — 0 errors, 0 warnings** across G0–G6.
- `npm run build` (Node `v20.19.0`, Next.js `16.5.1`) → **EXIT 0**.

---

## 5. Visual QA Captures (`research/qa/part2-z08/`)

12 headless Chromium WebGL captures (`1280×720`, `capture-stats.json`, 0 page errors, all `settled: true`):
- `c14_4_jalmahal_{day,golden,night}.png` — Jal Mahal Water Palace island vista
- `c14_4_promenade_{day,golden,night}.png` — West lakefront promenade & sunset vendor stretch
- `c14_3_north_ghat_{day,golden,night}.png` — North promenade, viewing pavilion `b28`, & stepped ghats
- `c15_4_charbagh_{day,golden,night}.png` — Char-Bagh / Kiari Bagh baradari & lotus fountain

---

## 6. Edge Decisions & Honest Weaknesses

- **Border Stitching (§8):**
  - **North (`z = -2800` → `z07`):** `c14_3` `rd0` terminates flush at `(1620.85, -2797.5)` (`z = -2800.0` seam); `c16_3` `rd0` covers `(2799.4, -2798.5)` at the NE corner (`z04`/`z05`).
  - **South (`z = -2000` → `z12`):** `c14_4` Amer Road (`rd10`, `rd11`) and `rd12`, `c15_4` (`rd0`, `rd3`), and `c16_4` (`rd0`, `rd1`) terminate flush within 2 m of `z = -2000.0`.
  - **West (`x = 1600` → `z07`) & East (`x = 2800` → `z05`):** All `c14_4` feeder lanes (`rd0, rd4, rd6, rd7, rd8, rd11, rd13`) and `c16_4` `rd1` connect cleanly across the chunk borders.
- **Catalog Gaps & Substitutions (Honesty):**
  - The 5,889-object catalog lacks dedicated **binocular-wallah viewing telescopes** and **full-size moored rowboats** (`decor.showpiece.wooden_boat` is a 46 cm tabletop model). Rather than modifying `index.json` (out of scope), we used `decor.lamp.floor.tripod_teak` as tripod viewing-station proxies on the sunset ghats and `stairs_balconies.ramps.ghat.boat_launch_300` at the boat launch.
  - Procedural footprints `b4` and `b5` in `c14_4` sit at `ty = 25.97 m` (below the `26.44 m` lake water level). To obey the waterfront rule ("zero buildings between shore road and water except ghats + Jal Mahal") while keeping 100% G2 coverage, both were replaced with open in-lake sandstone water-ghat chhatri bastions rather than solid buildings.
  - `c15_3` has 0 placements because it is 100% open Man Sagar Lake water; any future boat/buoy pass (V0.3+) can populate it without colliding with shoreline assets.
