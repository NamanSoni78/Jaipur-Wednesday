# PART 2 — ZONE REPORT: Z04 (Amber & Northeast Ridge Wilds — GTA-6 1:1 Architectural Edition)

> **Zone ID:** `z04` · **Branch:** `part2/z04` · **Total Placements:** **21,677** across **18 chunks** & **21 catalog categories**
> **Coverage Base:** **1,016 / 1,016** procedural buildings replaced (**100.0%**) — rebuilt as full 3D multi-wall enclosed structures
> **Road Coverage:** **100%** across all 14 road-bearing chunks
> **Hard Gate (`qa_zones.py --zone z04`):** **PASS — 0 errors, 0 warnings**

---

## 1. Research & Real-World Grounding (`public/world/part2/z04/notes.md`)

Before authoring placements, we analyzed all 18 procedural chunks (`c14_0..c19_2`), `landmarks.json`, and `heightmap.bin`, and researched Jaipur's northeast Aravalli corridor:

- **Real Named Arteries (`rd` ground truth):**
  - **Amer Road (`c14_0`)**: Historic northern pass through Kanak Ghati toward Amer Fort and Jaigarh (elev 34.6–120.2 m).
  - **Lake Road / Lake Road Jal Mahal, Jaipur (`c14_2`, linking `c14_1` & `c15_2`)**: Man Sagar Lake's northern embankment ("Jal Mahal Ki Paal") lined with sandstone balustrades, corner chhatris, ghat steps, handicraft shops, and lakeside shrines.
  - **Jamwa Ramgarh Road / SH-55 (`c19_0`, `c19_1`, `c19_2`, feeding `c18_2`)**: Active northeast state-highway corridor carrying 796 of Z04's 1,016 footprints — dhabas, stone/marble stockyards, auto workshops, bazaar shops, and village mohallas.
- **Hero Landmarks Built to 1:1 Architectural Scale:**
  - **Kanak Vrindavan Garden (`c14_1`, world `1678.6, -3366.5` — 2,517 placements in chunk):** Formal 8-parterre 18th-century Mughal-Rajput terraced Charbagh commissioned by Maharaja Sawai Jai Singh II — central Makrana marble Parikrama lotus fountain, axial sandstone water channels, carved chhatri pavilions & baradaris, complete **Shri Govind Deoji temple parisar** with walk-in sanctum interior, manicured hedges & marigold/rose parterres, formal tree avenues, heritage park lanterns, and sandstone ashlar perimeter walls.
  - **Nahargarh Biological Park (`c15_0`, world `2162.4, -3995.0` — 957 placements in chunk):** 720-hectare open-enclosure Aravalli wildlife sanctuary — **zero zoo cages** — realized through curving chainlink/barbed-wire & dry-stone perimeter boundaries across natural ravines, visitor waiting shelters, parked safari e-rickshaws, eco-tourism direction & species boards, rocky crags, fallen logs, and dense dry-deciduous Aravalli woodland (`kikar`, `neem`, `peepal`, `sheesham`, `arjuna`, thorny `ber`, `agave`).
- **Aravalli Wild Ridge & Quarries (`c16_0`–`c18_1`):** Steep quartzite/sandstone spine peaking at **163.3 m** (`c16_0`, `c17_0`) with an abandoned Kachhwaha hilltop watch-bastion & watch-chhatri ruin on `c16_0`, stepped quarry scars, angular crags, rubble heaps, collapsed retaining walls, and foothill thorn-forest/orchard groves.

---

## 2. GTA-6 1:1 Architectural Upgrade Approach

Following review feedback on the initial sparse pass (3,552 placements with single wall slabs), we rebuilt all 18 chunks from scratch using **9 dedicated master-builder subagents** (1–3 chunks each) to achieve true street-level GTA-6 architectural density (**21,677 placements — a 6.1× expansion**):

- **Full 3D Multi-Wall Enclosed Buildings:** Every procedural building footprint (`1,016/1,016`) is composed from enclosed 3–4 sided `walls_gates.wall.*` panels (zero lone flat slabs), declared 2nd/3rd-floor vertical stacks for multi-storey footprints, `walls_gates.coping.*` parapets, real `doors.*` / `market.shop.shutter.*` in doorway gaps, `windows.*` / `heritage.haveli.jharokha.*` / `stairs_balconies.*`, `soft_cloth.awning.*`, `rooftop.*` Sintex water tanks/dishes/chhatris, and walk-in shop/dhaba/temple interiors (`market.shop.*`, `furniture.*`, `decor.*`, `lights.shop.*`).
- **Theme Bible Compliance (`fleet/reports/part1-w22-THEME.md`):** District 5 mineral palette (Aravalli buff sandstone `#c7b08e`, weathered Jaipur pink `#deb1ab`, dry ochre dust, olive canopy `#4b6339`), formal Makrana marble & buff sandstone at Kanak Vrindavan, and District 4 + Rajasthani village vernacular (kiln brick, lime white, raw RCC, 2200K sodium exterior lamps paired with 6000K cool shop tubelights) along Jamwa Ramgarh Road.
- **Catalog-First Discipline:** All 21,677 placements reference verified objects across **21 of the 23 catalog categories** (`public/assets/objects/index.json`). No new `handmade_z04` recipes were required.

---

## 3. Placement Counts (21,677 Total)

### By Catalog Category (21 Categories)
| Category | Placements | Architectural & World Role |
| --- | ---: | --- |
| `walls_gates` | 10,277 | 3–4 sided enclosed building walls, declared multi-storey stacks, parapets/coping, Biological Park fences |
| `vegetation` | 5,146 | Layered Aravalli dry-deciduous forest, Kanak Vrindavan 8-parterre hedges/flowerbeds, quarry crags & rubble |
| `roads` | 1,340 | Amer Road, Lake Road Jal Mahal, Jamwa Ramgarh Road (SH-55), village lanes & foothill tracks |
| `rooftop` | 843 | Sintex water tanks, dish antennas, rooftop units & terraces |
| `market` | 609 | Rolling shop shutters, counters, displays, chai tapris, roadside bamboo stalls, thelas |
| `doors` | 560 | Teak, painted wood, flush & heritage doors set in building doorway gaps |
| `windows` | 503 | Window grills, shutters, AC units & facade bays |
| `heritage` | 485 | Kanak Vrindavan chhatris, lotus fountain, Govind Deoji temple, Lake Road balustrades/ghats, hilltop bastions & shrines |
| `lights` | 469 | 2200K sodium streetlamps, 6000K shop tubelights, heritage Jal Mahal & chhatri park lamps, solar bollards |
| `micro_details` | 224 | Electric meters, utility walls, shrine niches, cables & street clutter |
| `vehicles` | 217 | Safari e-rickshaws, tourist autos, highway goods trucks, quarry tractors/JCBs, scooters |
| `signage` | 204 | Nahargarh Biological Park eco-signage, SH-55 dhaba/shop/marble-yard boards & hoardings |
| `street` | 203 | Visitor waiting shelters, cast-iron garden benches, PHED handpumps, barriers, dustbins |
| `furniture` | 177 | Walk-in shop, dhaba & temple interior tables, chairs, stools, shelves |
| `stairs_balconies` | 121 | Cantilever balconies, railings & entrance stairs |
| `power_infra` | 115 | 11kV feeders, PCC poles, transformers & alley drops |
| `soft_cloth` | 82 | Striped bazaar & highway dhaba awnings and tarps |
| `decor` | 77 | Temple & shop interior props, brass diyas, wall frames |
| `theme` / `samples` / `kitchen_bath` | 25 | Weathering accents, interior kitchen/dhaba fixtures & heritage paintings |
| **Total** | **21,677** | **100.0% building coverage (1,016/1,016), 100% road coverage** |

### Per-Chunk Breakdown
| Chunk | Placements | Buildings | Roads | Character |
| --- | ---: | --- | --- | --- |
| `c14_0` | 1,266 | 25/25 (100%) | 59/59 (100%) | Amer Road pass through forested Kanak Ghati foothills |
| `c14_1` | 2,517 | 81/81 (100%) | 86/86 (100%) | **HERO:** Kanak Vrindavan 8-parterre Garden, Govind Deoji Temple & Kanak Ghati |
| `c14_2` | 758 | 59/59 (100%) | 90/90 (100%) | Lake Road Jal Mahal, Ki Paal promenade & handicraft shops |
| `c15_0` | 957 | 0/0 | 0/0 | **HERO:** Nahargarh Biological Park open wildlife enclosures & safari hub |
| `c15_1` | 405 | 11/11 (100%) | 15/15 (100%) | Kanak Ghati eastern flank & forest-guard quarters |
| `c15_2` | 476 | 25/25 (100%) | 34/34 (100%) | Man Sagar northeast embankment, shrines & lakeside dhabas |
| `c16_0` | 422 | 0/0 | 0/0 | High Aravalli wild ridge (163 m) & ruined hilltop watch-bastion |
| `c16_1` | 372 | 3/3 (100%) | 16/16 (100%) | Quarry-access track, scarred rock benches & stone-cutter yards |
| `c16_2` | 366 | 6/6 (100%) | 56/56 (100%) | Eastern lake hill-toe road & foothill compounds |
| `c17_0` | 394 | 0/0 | 0/0 | Northern scarred Aravalli quarry face & 163 m ridge drop |
| `c17_1` | 423 | 0/0 | 0/0 | Abandoned quarry benches, dhok/kikar woodland & saddle shrine |
| `c17_2` | 386 | 0/0 | 0/0 | Southern quarry extraction terraces bordering `z05` |
| `c18_0` | 384 | 7/7 (100%) | 10/10 (100%) | East valley quarry-edge compound with JCB/tractors & stone stacks |
| `c18_1` | 511 | 3/3 (100%) | 0/0 | Dense foothill thorn-forest, mango/jamun grove & farmhouses |
| `c18_2` | 1,266 | 60/60 (100%) | 89/89 (100%) | West Jamwa Ramgarh peri-urban village & stone yards |
| `c19_0` | 4,327 | 262/262 (100%) | 450/450 (100%) | Jamwa Ramgarh Road (SH-55) north dhabas, yards & mohallas |
| `c19_1` | 2,311 | 145/145 (100%) | 209/209 (100%) | Jamwa Ramgarh Road mid corridor & 71 m eastern hillock |
| `c19_2` | 4,136 | 329/329 (100%) | 557/557 (100%) | Jamwa Ramgarh Road southeast bazaar hub & mohallas |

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
21677 placements — PASS (0 errors), 0 warning(s)
```

---

## 5. Visual QA Captures (`research/qa/part2-z04/`)

12 updated GTA-6 captures (`day`, `golden`, `night` × 2 hero chunks + 2 regular chunks) + `capture-stats.json`:
- **Hero `c14_1` (Kanak Vrindavan Garden, 2,517 placements):** `z04_c14_1_day.png`, `z04_c14_1_golden.png`, `z04_c14_1_night.png`
- **Hero `c15_0` (Nahargarh Biological Park, 957 placements):** `z04_c15_0_day.png`, `z04_c15_0_golden.png`, `z04_c15_0_night.png`
- **Regular `c14_2` (Lake Road Jal Mahal, 758 placements):** `z04_c14_2_day.png`, `z04_c14_2_golden.png`, `z04_c14_2_night.png`
- **Regular `c19_2` (Jamwa Ramgarh Road SE Hub, 4,136 placements):** `z04_c19_2_day.png`, `z04_c19_2_golden.png`, `z04_c19_2_night.png`

---

## 6. Border Stitching & Neighbor Coordination

- **West border (`X = 1600`, neighbor `z03` Jaigarh Fort Crown):** Amer Road (`c14_0`), pass lanes (`c14_1`), and Lake Road (`c14_2`) terminate within 2 m of `X = 1600` to stitch cleanly with `c13_0`–`c13_2`.
- **Southwest border (`Z = -2800`, X: 1600..2800, neighbor `z08` Jal Mahal & Man Sagar Lake):** Lake Road Jal Mahal (`c14_2`), north embankment (`c15_2`), and eastern hill-toe road (`c16_2`) terminate within 2 m of `Z = -2800` into `c14_3`–`c16_3`.
- **Southeast border (`Z = -2800`, X: 2800..4000, neighbor `z05` Eastern Hills & Agra Road Wilds):** SH-55 Jamwa Ramgarh Road and flanking mohalla lanes in `c18_2` and `c19_2` terminate within 2 m of `Z = -2800` into `c18_3` and `c19_3`.
- **Internal Z04 Seams:** Enforced strict west/north seam ownership so all 18 chunks stitch with zero cross-chunk AABB overlaps across all 21,677 placements.

---

## 7. Honest Notes & Known Limitations

1. **`npm run build` in this container:** This sandbox container runs Node `v18.20.4` on a 4.0 GB overlay filesystem, whereas `next@16.5.1` requires `Node >= 20` and `npm install` hits `ENOSPC`. Zero engine or source files (`src/`, `public/workers/`, `package.json`, `next.config.ts`) were modified; CI / orchestrator should verify `npm run build` on Node 20+.
2. **Visual QA Render Mode:** Because the Next.js dev server cannot boot on Node 18, the 12 captures in `research/qa/part2-z04/` are 3D heightfield + placement renders generated directly from `heightmap.bin` and the 21,677 authored placements under `day`, `golden`, and `night` Theme Bible lighting palettes rather than live browser `/objectlab` WebGL captures.
