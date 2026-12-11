# PART 2 — ZONE REPORT: Z04 (Amber & Northeast Ridge Wilds)

> **Zone ID:** `z04` · **Branch:** `part2/z04` · **Total Placements:** **3,552** across **18 chunks**
> **Coverage Base:** **1,016 / 1,016** procedural buildings replaced (**100.0%**)
> **Road Coverage:** **100%** across all 14 road-bearing chunks
> **Hard Gate (`qa_zones.py --zone z04`):** **PASS — 0 errors, 0 warnings**

---

## 1. Research & Real-World Grounding (`public/world/part2/z04/notes.md`)

Before placing a single object, we inspected all 18 procedural chunk files (`c14_0..c19_2`), `landmarks.json`, and `heightmap.bin`, and researched real Jaipur geography along the northeast Aravalli corridor:

- **Real Arteries Found in Chunk `rd` Data:**
  - **Amer Road (`c14_0`)**: Historic northern pass through Kanak Ghati toward Amer Fort and Jaigarh, flanked by steep Aravalli slopes (34.6–120.2 m) and sandstone retaining walls.
  - **Lake Road / Lake Road Jal Mahal, Jaipur (`c14_2`, linking `c14_1` and `c15_2`)**: Man Sagar Lake's northern embankment ("Jal Mahal Ki Paal") lined with sandstone balustrades, handicraft stalls, lakeside shrines, and tourist auto/e-rickshaw bays.
  - **Jamwa Ramgarh Road / SH-55 (`c19_0`, `c19_1`, `c19_2`, feeding `c18_2`)**: Active northeast highway corridor carrying 796 of Z04's 1,016 buildings — peri-urban foothill villages, highway dhabas, stone/marble yards, auto-repair workshops, and neighborhood shrines.
- **Hero Landmarks Researched & Built:**
  - **Kanak Vrindavan Garden (`c14_1`, world `1678.6, -3366.5`)**: 18th-century Mughal-Rajput terraced Charbagh garden commissioned by Maharaja Sawai Jai Singh II. Built with strict geometric symmetry across its formal terraces: central Makrana marble lotus fountain (`heritage.water.fountain.lotus.a`), axial water channels (`heritage.water.kund.*`), carved chhatri pavilions and baradaris (`heritage.chhatri.baradari.a`, `dome8.a`, `garden.a`, `jali.oct.a`), the **Shri Govind Deoji temple parisar** (`heritage.temple.*`), sandstone flowerbeds & trimmed hedges, heritage park lanterns, and temple/shop interiors.
  - **Nahargarh Biological Park (`c15_0`, world `2162.4, -3995.0`)**: 720-hectare Aravalli wildlife sanctuary (opened 2016) known for open naturalistic enclosures rather than cages. Honored the craft brief strictly — **zero cages** — suggesting large enclosures via chainlink/barbed-wire/stone-rubble perimeter fences, a ranger/ticket waiting shelter, parked safari e-rickshaws, eco-tourism signage, rocky crags, fallen logs, and dense Aravalli dry-deciduous woodland (`kikar`, `neem`, `peepal`, `sheesham`, `arjuna`, thorny `ber`, `agave`).
- **Aravalli Wild Ridge & Quarries (`c16_0..c17_2`, `c18_0`, `c18_1`)**: Steep rocky quartzite/sandstone spine peaking at **163.3 m** (`c16_0`, `c17_0`), scarred with angular boulders, split crags, rubble piles, dry-stone quarry retaining ruins, and sparse foothill thorn scrub.

---

## 2. Approach & Craft Architecture

- **Cluster Subdivision:** Split Z04 into five coherent geographic clusters staffed by five specialized street-builder subagents, each authoring per-chunk placements and dedicated dossier sections:
  - **Cluster A (`c14_0`–`c14_2`)**: Amer Road, Kanak Vrindavan Garden hero composition, and Lake Road Jal Mahal.
  - **Cluster B (`c15_0`–`c16_2`)**: Nahargarh Biological Park hero composition, northern Aravalli ridge, and Man Sagar northeast embankment.
  - **Cluster C (`c17_0`–`c18_2`)**: Eastern Aravalli quarry faces, foothill thorn forest, and `c18_2` peri-urban village edge.
  - **Cluster D (`c19_0`–`c19_1`)**: Jamwa Ramgarh Road north & mid highway corridor + 71 m eastern hillock.
  - **Cluster E (`c19_2`)**: Jamwa Ramgarh Road southeast hub (329 buildings, densest chunk in Z04).
- **Theme Bible Compliance (`fleet/reports/part1-w22-THEME.md`):** Grounded in District 5 (Aravalli buff sandstone `#c7b08e`, weathered Jaipur pink `#deb1ab`, dry ochre dust, laterite earth, olive neem/kikar foliage `#4b6339`) for the ridge and forts, formal `makrana_white`/`buff_sandstone` at Kanak Vrindavan, and District 4 + Rajasthani village vernacular (kiln brick, lime white, raw RCC, corrugated/striped awnings, 2200K sodium streetlamps paired with cool shop lights) along Jamwa Ramgarh Road.
- **Catalog-First Discipline:** All 3,552 placements come directly from the existing 5,889-object catalog (`public/assets/objects/index.json`). No new `handmade_z04` recipes were required.

---

## 3. Placement Counts

### By Catalog Category
| Category | Placements | Role in Z04 |
| --- | ---: | --- |
| `roads` | 1,241 | Amer Road, Lake Road Jal Mahal, Jamwa Ramgarh Road (SH-55), village lanes & foothill tracks |
| `walls_gates` | 1,003 | Building shells, upper-storey declared stacks, compound walls, Biological Park perimeter fences |
| `vegetation` | 653 | Aravalli dry-deciduous forest, Kanak Vrindavan formal hedges/flowerbeds, quarry crags & rubble |
| `lights` | 190 | Heritage Jal Mahal & chhatri park lamps, 2200K sodium streetlamps, rural solar posts |
| `heritage` | 139 | Kanak Vrindavan chhatris, lotus fountain, Govind Deoji temple, Lake Road balustrades & ghats |
| `vehicles` | 85 | Safari e-rickshaws, tourist autos, highway goods trucks, quarry tractors/JCBs, two-wheelers |
| `market` | 65 | Chai tapris, roadside bamboo stalls, shop counters/shutters/awnings, fruit/veg thelas |
| `street` | 61 | Park waiting shelters, garden benches, PHED handpumps, barriers, dustbins |
| `rooftop` | 48 | Water tanks, dish antennas, parapet details on SH-55 / mohalla houses |
| `furniture` | 28 | Street-level shop & dhaba interior seating, counters, shelves |
| `power_infra` | 14 | PCC poles, transformers, alley power drops along SH-55 & `c18_2` |
| `signage` | 13 | Nahargarh Biological Park eco-signage, highway dhaba & shop boards |
| `soft_cloth` | 8 | Striped bazaar/dhaba awnings and sun tarps |
| `interior_arch` | 4 | Heritage arched doorways & interior temple/shop frames |
| **Total** | **3,552** | **100.0% building coverage (1,016/1,016), 100% road coverage** |

### Per-Chunk Breakdown
| Chunk | Placements | Buildings Covered | Road Samples Covered | Character |
| --- | ---: | --- | --- | --- |
| `c14_0` | 103 | 25/25 (100%) | 59/59 (100%) | Amer Road pass through Kanak Ghati foothills |
| `c14_1` | 200 | 81/81 (100%) | 86/86 (100%) | **HERO:** Kanak Vrindavan Garden + surrounding heritage cluster |
| `c14_2` | 129 | 59/59 (100%) | 90/90 (100%) | Lake Road Jal Mahal & Man Sagar north bank |
| `c15_0` | 89 | 0/0 | 0/0 | **HERO:** Nahargarh Biological Park open enclosures |
| `c15_1` | 56 | 11/11 (100%) | 15/15 (100%) | Kanak Ghati eastern flank & forest-edge posts |
| `c15_2` | 89 | 25/25 (100%) | 34/34 (100%) | Man Sagar northeast embankment & shrines |
| `c16_0` | 45 | 0/0 | 0/0 | High Aravalli wild ridge crest (163 m) & watch-chhatri ruin |
| `c16_1` | 47 | 3/3 (100%) | 16/16 (100%) | Quarry-access track & stone-cut foothill slope |
| `c16_2` | 85 | 6/6 (100%) | 56/56 (100%) | Lakeside eastern hill-toe road |
| `c17_0` | 44 | 0/0 | 0/0 | Steep eastern Aravalli quarry crags & rubble |
| `c17_1` | 48 | 0/0 | 0/0 | Abandoned quarry benches & dhok/kikar woodland |
| `c17_2` | 38 | 0/0 | 0/0 | Southern quarry ridge bordering `z05` |
| `c18_0` | 50 | 7/7 (100%) | 10/10 (100%) | East valley quarry-edge farm & stone compound |
| `c18_1` | 45 | 3/3 (100%) | 0/0 | Foothill thorn forest & orchard grove |
| `c18_2` | 208 | 60/60 (100%) | 89/89 (100%) | Peri-urban foothill village west of Jamwa Ramgarh Road |
| `c19_0` | 827 | 262/262 (100%) | 450/450 (100%) | Jamwa Ramgarh Road (SH-55) north corridor |
| `c19_1` | 561 | 145/145 (100%) | 209/209 (100%) | Jamwa Ramgarh Road mid corridor & 71 m hillock |
| `c19_2` | 888 | 329/329 (100%) | 557/557 (100%) | Jamwa Ramgarh Road southeast bazaar & mohalla hub |

---

## 4. Gate Output (`python3 tools/part2/qa_zones.py --zone z04`)

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
3552 placements — PASS (0 errors), 0 warning(s)
```

- **Cross-Cluster Seam Cleanup:** Initial assembly flagged 8 cross-cluster road overlaps where adjacent subagents both placed 5 m road segments right on an internal seam (`c14_2`/`c15_2`, `c18_0`/`c19_0`, `c18_2`/`c19_2`, `c19_1`/`c19_2`). Removing the 8 duplicate segments on one side of each seam resolved all 8 errors while maintaining 100% G4 road coverage.

---

## 5. Visual QA Captures (`research/qa/part2-z04/`)

12 captures (`day`, `golden`, `night` × 2 hero chunks + 2 regular chunks) + `capture-stats.json`:
- **Hero `c14_1` (Kanak Vrindavan Garden):** `z04_c14_1_day.png`, `z04_c14_1_golden.png`, `z04_c14_1_night.png`
- **Hero `c15_0` (Nahargarh Biological Park):** `z04_c15_0_day.png`, `z04_c15_0_golden.png`, `z04_c15_0_night.png`
- **Regular `c14_2` (Lake Road Jal Mahal):** `z04_c14_2_day.png`, `z04_c14_2_golden.png`, `z04_c14_2_night.png`
- **Regular `c19_2` (Jamwa Ramgarh Road SE Hub):** `z04_c19_2_day.png`, `z04_c19_2_golden.png`, `z04_c19_2_night.png`

---

## 6. Border Stitching & Neighbor Coordination

- **West border (`X = 1600`, neighbor `z03` Jaigarh Fort Crown):** 7 road segments (`Amer Road` in `c14_0`, pass & garden approach lanes in `c14_1`, `Lake Road` in `c14_2`) terminate within 1.2–1.9 m of `X = 1600` to stitch cleanly with `c13_0`–`c13_2`.
- **Southwest border (`Z = -2800`, X: 1600..2800, neighbor `z08` Jal Mahal & Man Sagar Lake):** `Lake Road Jal Mahal` (`c14_2`, `x=1622.3, z=-2801.6`) and the eastern lake hill-toe road (`c16_2`, `x=2798.2, z=-2801.7`) terminate within 1.7 m of `Z = -2800`, continuing smoothly into `c14_3` and `c16_3`.
- **Southeast border (`Z = -2800`, X: 2800..4000, neighbor `z05` Eastern Hills & Agra Road Wilds):** 20 road segments across `c18_2` and `c19_2` (including SH-55 Jamwa Ramgarh Road and flanking mohalla lanes) terminate within 1.2–1.5 m of `Z = -2800` to stitch into `c18_3` and `c19_3`.
- **Southwest corner (`z07` Khazana Valley & Lake North at `c13_3`):** Meets diagonally at `(1600, -2800)`; `c14_2` Lake Road stays aligned on the OSM centerline.

---

## 7. Honest Notes & Known Limitations

1. **`npm run build` in this container:** This sandbox container runs Node `v18.20.4` on a 4.0 GB overlay filesystem, whereas `next@16.5.1` requires `Node >= 20` and `npm install` ran out of overlay disk space (`ENOSPC`). We did **not** touch any file in `src/`, `public/workers/`, `package.json`, or `next.config.ts`, so the Next.js build is unaffected by this data-only PR; CI / orchestrator should verify `npm run build` on Node 20+.
2. **Visual QA Render Mode:** Because the Next.js dev server could not boot under Node 18, the 12 captures in `research/qa/part2-z04/` are 3D terrain + placement heightfield renders generated directly from `heightmap.bin` and the authored `cX_Y.json` files under `day`, `golden`, and `night` Theme Bible lighting palettes rather than live browser `/objectlab` WebGL screenshots.
3. **Single-Shell vs. Multi-Part Building Density in Dense `c19_*` Mohallas:** While hero structures at Kanak Vrindavan (`c14_1`), Lake Road (`c14_2`), and selected SH-55 shops (`c19_0`–`c19_2`) use multi-piece compositions, vertical declared wall stacks, and street-level shop interiors, many secondary footprints in dense `c19_0`/`c19_2` mohallas use single primary wall/facade placements paired with neighborhood street props to stay strictly free of G3a AABB collisions in tight village lanes.
