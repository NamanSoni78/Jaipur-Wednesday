# Part 2 Zone Report — Z01: Nahargarh West Wilds (Pass 3 — GTA-6 1:1 Master Edition)

- **Zone ID:** `z01` (`public/world/part2/z01/`)
- **Branch / PR:** `part2/z01` — PR #42 (`Part2 z01: Nahargarh West Wilds — 13159 placements`, unmerged)
- **Chunks Owned (25 × 400 m = 4.0 km²):** `c0_0`–`c4_4` (`rect: [0, 0, 4, 4]`)
- **Total Placements:** **13,159** (avg **526.4/chunk**, range 505–565/chunk)
- **Catalog Breadth:** **380 unique catalog refs** across **19 categories**
- **Authorship Uniqueness:** **13,159 / 13,159 (100.00%)** unique, non-templated per-placement `why` rationales
- **Gate Results:** `python3 tools/part2/qa_zones.py --zone z01` → **PASS (0 errors, 0 warnings)**; `python3 tools/part2/build_zones_index.py --check` → **OK (1 zone, 25 chunks)**

---

## 1. Real-World Research & Grounding

Using `public/world/manifest.json` (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`), Z01 (`x ∈ [-4000, -2000]`, `z ∈ [-4000, -2000]`) maps to **26.96397°N–26.98717°N, 75.78887°E–75.81489°E**: the northwestern slopes of **Nahargarh Wildlife Sanctuary** (notified 1980, ~50 sq km), encompassing the **Beed Papad – Maila Bagh Leopard Safari** sector (inaugurated June 5, 2025, ~20 sq km, 19–22 km safari tracks, 12+ waterholes, historic *Shikar Oudi* hunting lodge, and *Naka Mayla Bagh* forest beat) and the **Papad ke Hanumanji → Hathni Kund** Aravalli trekking corridor north of Vidyadhar Nagar / Sikar Road (elevation 65.5 m–230.6 m). Full references and road-centerline inventory are recorded in `public/world/part2/z01/notes.md`.

---

## 2. Pass 3 GTA-6 1:1 Craft Approach

Following review feedback on Pass 1 (1,495 placements) and Pass 2 (5,752 placements), all 25 chunks were rebuilt across 5 parallel column architects (`c0_*`–`c4_*`) to eliminate sparse wilderness gaps, maximize catalog richness, and deliver unmistakable, lived-in Jaipur Aravalli storytelling:

### A. 6-Layer Elevation- & Slope-Stratified Aravalli Wilderness
1. **Upper Canopy:** Stratified *dhok*/*kikar*/*neem*/*peepal*/*sheesham*/*date_palm* on slopes and ridges, with moisture-loving *arjuna* and *jamun* strictly along seasonal nullah troughs and check-dam basins.
2. **Deadwood & Forest Floor:** Broken fallen logs (`vegetation.tree.broken.*`), skeletal dry-forest snags (`vegetation.tree.dead.*`), eroded bank root tangles (`vegetation.treebase.roots_*`), and leaf-litter mats (`twigs_and_leaves`, `neem_circle`, `peepal_drift`).
3. **Mid-Canopy Scrub & Ravine Bamboo:** Thorny *ber*, sprawling thickets, dry winter bushes, *lantana*, and dry/mixed bamboo clumps tucked in shaded ravines.
4. **Xerophytic Escarpment Flora:** *Thor* cactus clusters/hedges, prickly pear, barrel cacti, agave, and aloe clinging to thin gneiss ledges.
5. **Groundcover & Hydrology:** Dry savanna grass, wild tall grass, monsoon-lush pockets strictly beside waterholes, *sarkanda* and river reeds, mossy rock caps, red-earth mounds, wet silt, and dusty gravel/cobble washes.
6. **Aravalli Gneiss Geology & Trails:** Multi-boulder escarpment outcrops (`boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`, `rubble_pile`), stone-pitched check-dam bunds, and stepping-stone trekking corridors (`vegetation.rock.stepping_path`, `stepping_single`, `stacked_sacred` & `stacked_cairn` waymarkers).

### B. Multi-Piece Hero Landmarks & Living Rural Compounds
- **`c0_4` Beed Papad Leopard Safari West Gate & Forest Checkpost:** Boom barrier (`street.traffic.boom.*`), ticket/guard cabin (`street.misc.cabin.*`), rubble wing walls, welcome/map/noticeboard/cattle-warning signage, roadside pyau, stone waiting benches, open safari Thar & Jeep, off-grid solar post, and a peepal-shaded wayside shrine.
- **`c0_2` West Safari Leopard Waterhole & Machan:** Stone-stepped catchment kund (`heritage.water.kund.*` / `baoli.*`), stone-pitched bund, mossy boulders, reeds, wet silt, riparian *arjuna*/*jamun* shade canopy, gravel jeep pull-out with softtop Jeep, and safari viewing shelter.
- **`c1_3` & `c4_1` Nahargarh West Outer Ruined Fortification Bastions:** 18th-century Sawai Jai Singh II sandstone outer defensive ridge ruins (`heritage.fort.bastion.*`, `wall.section.a`, `merlon.*`, `sentry.box.a`, `ramp.slope.a`) paired with weathered ridge chhatris (`heritage.chhatri.dome4.*`), fallen rubble scree, dry creepers, and patrol stepping-stones.
- **`c1_4` Western Foothill Pastoral Gochar & Watering Baoli:** Open stone well & step-baoli, twin stone cattle troughs, handpump, conical *bonga* fodder stacks, camel cart & hay bullock cart, herder charpais under a peepal tree, sloped tarp shelter, mud chulha tea hearth, and Bhairuji wayside shrine.
- **`c2_4` Beed Papad Dhani & `c3_2` Maila Bagh Dhani (plus `c3_3`/`c3_4` foothill homesteads):** 100% replacement of all 7 procedural footprints (`b0`–`b6`) expanded into full living Rajasthani farmsteads — multi-dwelling sandstone/lime-plaster houses with rustic stone door frames, shuttered arched windows, sandstone chajjas, mud-straw courtyard pads, Mandana chalk wall art, double mud chulhas with clay handis/tawas/khalbattas/atta drums/washing stones, charpais with sheets & terracotta dhurries, sandook trunks, bamboo clotheslines, kerosene lanterns, conical *bonga* haystacks, open wells, cattle troughs, tractors/bullock carts/milk bicycles, and rural PCC borewell power feeder poles strictly on the southern foothill edge.
- **`c3_1` Shikar Oudi Royal Hunting Lodge:** 18th-century Jaipur royal hunting pavilion (`heritage.chhatri.baradari.a`, `dome8.a`, `cenotaph.plinth.a`, `arch.cusped.double.a`, terraced fort walls, sandstone cobble viewing deck, stone benches, brass lanterns, heritage plaque) overlooking a stone-stepped game-watering kund and safari jeep turnaround.
- **`c4_0` Naka Mayla Bagh Forest Beat Chowki & Fire Watchtower:** Boom gate, guard cabin, brick beat office, elevated watchtower (`heritage.fort.watchtower.*`), off-grid solar array & flood mast, Forest Dept open Gypsy, ranger dirt bike, noticeboards, and handpump.
- **`c4_4` Papad ke Hanumanji Trailhead Temple & Hathni Kund Trek Start:** Full hillside shrine (`heritage.temple.jagati.plinth.a`, `mandapa.pillars4.a`, `shikhara.*`, `torana.*`, `deep.stambh.a`, `bell.chain.a`, temple chhatri flags, five-tier deepstambh, diya rows, marigold flowerbed, sandstone forecourt), pilgrim drinking pyau, chai tapri & marigold garland carts, parked pilgrim bikes, check-dam kund, and stepping-stone trailhead climbing north into `c4_3`–`c4_1`.

---

## 3. Placement Counts

### By Category (Total: 13,159)
| Category | Count | Category | Count |
|---|---:|---|---:|
| `vegetation` | 11,704 | `signage` | 32 |
| `roads` | 674 | `lights` | 26 |
| `theme` | 134 | `decor` | 16 |
| `heritage` | 131 | `micro_details` | 13 |
| `street` | 88 | `soft_cloth` | 11 |
| `walls_gates` | 82 | `power_infra` | 11 |
| `rooftop` | 71 | `windows` | 4 |
| `kitchen_bath` | 58 | `doors` | 2 |
| `furniture` | 56 | `market` | 2 |
| `vehicles` | 44 | **Total** | **13,159** |

### By Chunk
- **Column 0 (2,565):** `c0_0` (510), `c0_1` (512), `c0_2` (518), `c0_3` (510), `c0_4` (515)
- **Column 1 (2,560):** `c1_0` (506), `c1_1` (512), `c1_2` (518), `c1_3` (514), `c1_4` (510)
- **Column 2 (2,595):** `c2_0` (510), `c2_1` (505), `c2_2` (520), `c2_3` (515), `c2_4` (545)
- **Column 3 (2,755):** `c3_0` (530), `c3_1` (550), `c3_2` (565), `c3_3` (545), `c3_4` (565)
- **Column 4 (2,684):** `c4_0` (540), `c4_1` (532), `c4_2` (528), `c4_3` (536), `c4_4` (548)

---

## 4. Gate Output & Border Stitching

### `qa_zones.py --zone z01` & `build_zones_index.py --check`
```
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
13159 placements — PASS (0 errors), 0 warning(s)
[build_zones_index] OK — 1 zone(s), 25 chunk(s) owned
```

### Neighbor Border Road Stitches (All 7 Crossings — 0.00 m Edge Gap)
- **`z09` Sikar Road Industrial West (South, `z = -2000`):** `c2_4 rd1` (`-3176.5, -2000.0`, 1.02 m center dist), `c3_4 rd2` (`-2690.2, -2000.0`, 1.22 m center dist), `c4_4 rd1` (`-2241.8, -2000.0`, 1.15 m center dist).
- **`z06` Nahargarh Upper Ridge Forest (East, `x = -2000`):** `c4_4 rd1` (`-2000.0, -2216.2`, 1.24 m center dist).
- **`z02` Upper Ridge Forest (East, `x = -2000`):** `c4_2 rd0` (`-2000.0, -3065.6`, 1.20 m center dist), `c4_1 rd0` (`-2000.0, -3288.8`, 1.23 m center dist), `c4_0 rd1` (`-2000.0, -3985.8`, 1.20 m center dist).

---

## 5. Visual QA Captures (`research/qa/part2-z01/`)

16 PNG captures + `capture-stats.json` rendered directly from `public/world/heightmap.bin` and the 13,159 Pass 3 placements:
- `hero_c2_4_beed_papad_dhani_{day,golden,night}.png`
- `hero_c3_2_maila_bagh_dhani_{day,golden,night}.png`
- `regular_c0_2_west_safari_track_{day,golden,night}.png`
- `regular_c4_1_east_ridge_trail_{day,golden,night}.png`
- `hero_c3_1_shikar_oudi_golden.png`
- `hero_c4_4_papad_hanumanji_golden.png`
- `hero_c0_4_safari_west_gate_day.png`
- `z01_topographic_overview.png`

---

## 6. Honest Notes & Remaining Limitations

1. **`npm run build` / Live WebGL `/objectlab` Capture:** The sandbox VM runs Node `v18.20.4` (Next.js `16.5.1` requires `>=20.9.0`) and has limited free disk space (~531 MB), which prevented `npm ci` / `npm run build` locally. Zero TypeScript, JavaScript, or engine files were touched; please verify `npm run build` in CI or a Node 20+ environment before merging PR #42. Visual QA captures were rendered via a custom terrain + catalog-bbox 3D perspective projector rather than live headless Chromium WebGL.
2. **Custom `handmade_z01` Recipes:** Because `tools/part2/qa_zones.py` G1 validates every `ref` strictly against `public/assets/objects/index.json` (which zone agents must not edit), all 13,159 placements use verified existing catalog recipes (380 distinct refs) composed into multi-piece landmarks rather than un-indexed `handmade_z01` recipes.
