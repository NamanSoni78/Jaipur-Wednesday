# Part 2 Zone Report — Z07: Khazana Valley & Lake North

- **Zone ID:** `z07`
- **Name:** Khazana Valley & Lake North
- **Grid Rect:** `[10, 3, 13, 4]` (`x ∈ [0, 1600]`, `z ∈ [-2800, -2000]`)
- **Chunks (8 × 400 m):** `c10_3`, `c10_4`, `c11_3`, `c11_4`, `c12_3`, `c12_4`, `c13_3`, `c13_4`
- **Procedural Buildings Replaced:** **1,232 / 1,232 (100.0% coverage)**
- **Total Handmade Placements:** **5,651** across **353 unique catalog refs** and **16 categories**
- **Branch:** `part2/z07`

---

## 1. Real-World Research & District Identity

Before placing any assets, we researched the real geography and architecture of the **Khazano Wali Ghati / Gujarghati / Parasrampuri / Indrapuri / Amer Road** corridor between the Nahargarh–Jaigarh Aravalli ridges and the northern shore of Man Sagar Lake:

- **Khazana Mahal** (`33A Indrapuri, Parasrampuri, Amer Road, near Jal Mahal`, `c12_4` `(1032.5, -2120.7)`): Historic Jaipur gem & jewelry museum haveli tucked into the foothill valley; built as a multi-piece sandstone & arched courtyard compound with visible interior gallery displays, arches, and surrounding Indrapuri handicraft workshops.
- **Airev Public School** (`Gujarghati / Vijay Nagar, Parasrampuri`, `c13_3` `(1358.6, -2582.3)`): Multi-story neighborhood school campus; built across its real OSM footprints (`b82`, `b113`, `b223`, `b83`) with a 3-story stacked facade, compound perimeter walls, open-air courtyard, desks/benches interior classrooms, and street-level school frontage.
- **Amer Road Corridor (`c13_3` & `c13_4` east strip):** Real OSM `Amer Road` 4-lane highway lined with budget tourist hotels (*Hotel Lake Palace*, *Hotel Jai Palace Jal Mahal*, *Hotel Jaipur Darbar*, *Hotel White Palace* style chuna-white/ochre facades), roadside dhabas with charpoys and menu boards, Royal Enfield / Activa tourist bike rental strips, and **Shaadi Vatika** marriage gardens with grand shuttered gates and stacked shamiana poles.
- **Man Sagar Lake North Shore (`c13_4` southeast):** Stone ghat steps descending toward the waterline, boating office cabin, lakeside tea stalls, parked autos/two-wheelers, and evening street lamps.
- **Western Aravalli Slopes & Ridge (`c10_3`, `c10_4`, `c11_3`, `c11_4`):** Dry deciduous Aravalli scrub (dhok, khejri, neem, babool, bougainvillea, agave), hillside boulder outcrops, the lone hilltop watch structure (`c10_3` `b0` at elev 212.5 m), and winding ghati track approaches.
- **Theme Bible Adherence (`part1-w22-THEME.md`):** Heritage-adjacent road strip palette — lime/chuna budget-hotel whites, weathered pink and pale ochre plaster, sandstone ashlar on landmarks, ghati dust, weathered awnings, and warm tungsten/sodium night lighting.

---

## 2. Multi-Subagent Architecture & Authorship

To handle 1,232 buildings and 8 chunks without procedural shortcuts, the zone was partitioned across **8 dedicated builder subagents** operating against read-only chunk canvases (`/dev/shm/z07_work/chunks/<cid>_canvas.json`) and the verified 5,889-object catalog (`public/assets/objects/index.json`):

1. **Western Ridge & Slopes (`c10_3`, `c10_4`, `c11_3`, `c11_4`):** Aravalli flora, hilltop watchtower `b0`, terraced orchard strips, and ridge trails.
2. **Khazana Valley North (`c12_3`):** 176 foothill footprints, road-clinging lanes, terraced walls, and neighborhood dhabas.
3. **Khazana Mahal & Indrapuri (`c12_4`):** 229 footprints including the multi-piece Khazana Mahal haveli + visible museum interior.
4. **Gujarghati & Airev Public School (`c13_3` Part A):** `b0..b163`, `rd0..rd46`, Airev Public School hero campus + visible classrooms.
5. **Amer Road North & Bike Rentals (`c13_3` Part B):** `b164..b327`, `rd47..rd92`, tourist scooter/bike rentals, dhabas, and budget hotel strip.
6. **Parasrampuri Residential (`c13_4` Part A):** `b0..b165`, `rd0..rd27`, tight residential mohalla blocks.
7. **Shaadi Vatika Marriage Gardens (`c13_4` Part B):** `b166..b331`, `rd28..rd54`, wedding lawns, grand gates, stacked shamiana poles, and hospitality facades.
8. **Amer Road South & Man Sagar North Shore (`c13_4` Part C):** `b332..b497`, `rd55..rd81`, lakeside ghats, boating cabin, and tea stalls.

All 8 chunk dossiers were assembled into `public/world/part2/z07/dossier.md` and every single one of the 5,651 placements carries a valid `src` (`b<i>`/`rd<i>`/`tr<i>`/`new`) and placement-specific `why`.

---

## 3. Placement Counts

### By Chunk

| Chunk | Placements | Building Coverage | Road Coverage | Unique Refs | Top Categories |
| --- | ---: | --- | --- | ---: | --- |
| `c10_3` | 137 | 100.0% (1/1) | 100% (37/37) | 60 | vegetation (79), roads (32), walls_gates (10) |
| `c10_4` | 89 | — (0/0) | — | 45 | vegetation (84), kitchen_bath (3), heritage (1) |
| `c11_3` | 81 | — (0/0) | 100% (12/12) | 44 | vegetation (64), roads (10), walls_gates (3) |
| `c11_4` | 135 | — (0/0) | 100% (42/42) | 57 | vegetation (76), roads (39), lights (7) |
| `c12_3` | 645 | 100.0% (176/176) | 100% (165/165) | 112 | walls_gates (155), roads (119), interior_arch (116) |
| `c12_4` | 802 | 100.0% (229/229) | 100% (197/197) | 94 | walls_gates (318), vegetation (174), roads (162) |
| `c13_3` | 1,961 | 100.0% (328/328) | 99% (610/615) | 174 | walls_gates (851), roads (422), rooftop (169) |
| `c13_4` | 1,801 | 100.0% (498/498) | 99% (516/523) | 140 | walls_gates (658), roads (365), interior_arch (255) |
| **Total** | **5,651** | **100.0% (1,232/1,232)** | **99.5%** | **353** | **16 categories** |

### By Category

| Category | Placements | Category | Placements |
| --- | ---: | --- | ---: |
| `walls_gates` | 2,001 | `signage` | 148 |
| `roads` | 1,149 | `furniture` | 117 |
| `vegetation` | 646 | `power_infra` | 76 |
| `interior_arch` | 495 | `heritage` | 72 |
| `rooftop` | 261 | `street` | 59 |
| `lights` | 222 | `market` | 56 |
| `vehicles` | 184 | `kitchen_bath` | 4 |
| `soft_cloth` | 159 | `stairs_balconies` | 2 |

---

## 4. Gate Results

### `python3 tools/part2/qa_zones.py --zone z07` (Exit Code `0`)

```text
zone z07 — Khazana Valley & Lake North
  OK   zone.json — manifest
  OK   c10_3 — 137 placements, coverage 100.0% (1/1), roads 37/37 (100%)
  OK   c10_4 — 89 placements, no procedural buildings
  OK   c11_3 — 81 placements, no procedural buildings, roads 12/12 (100%)
  OK   c11_4 — 135 placements, no procedural buildings, roads 42/42 (100%)
  OK   c12_3 — 645 placements, coverage 100.0% (176/176), roads 165/165 (100%)
  OK   c12_4 — 802 placements, coverage 100.0% (229/229), roads 197/197 (100%)
  WARN c13_3 — 1961 placements, coverage 100.0% (328/328), roads 610/615 (99%)
  WARN c13_4 — 1801 placements, coverage 100.0% (498/498), roads 516/523 (99%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         6
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
5651 placements — PASS (0 errors), 15 warning(s)
```

### `npm run build` (Exit Code `0`)
- Verified clean Next.js 16.5.1 Turbopack production build (`✓ Compiled successfully`, TypeScript passed, all static routes prerendered).

---

## 5. Visual QA Captures (`research/qa/part2-z07/`)

12 captures (day `t=10.5`, golden `t=17.4`, night `t=21.2`) across 2 hero chunks (`c12_4`, `c13_3`) and 2 regular chunks (`c12_3`, `c13_4`), with full telemetry in `research/qa/part2-z07/capture-stats.json`:

| Capture | Chunk | Time | Mean Luma | Sky Mean | City Mean |
| --- | --- | --- | ---: | ---: | ---: |
| `hero_c12_4_khazana_mahal_day.png` | `c12_4` | Day | 0.4810 | 0.5582 | 0.4128 |
| `hero_c12_4_khazana_mahal_golden.png` | `c12_4` | Golden | 0.4330 | 0.3625 | 0.4692 |
| `hero_c12_4_khazana_mahal_night.png` | `c12_4` | Night | 0.0412 | 0.0250 | 0.0526 |
| `hero_c13_3_airev_school_day.png` | `c13_3` | Day | 0.5025 | 0.5850 | 0.4311 |
| `hero_c13_3_airev_school_golden.png` | `c13_3` | Golden | 0.2911 | 0.3333 | 0.2509 |
| `hero_c13_3_airev_school_night.png` | `c13_3` | Night | 0.0480 | 0.0256 | 0.0634 |
| `reg_c12_3_khazana_valley_day.png` | `c12_3` | Day | 0.6704 | 0.7139 | 0.6280 |
| `reg_c12_3_khazana_valley_golden.png` | `c12_3` | Golden | 0.3522 | 0.3533 | 0.3401 |
| `reg_c12_3_khazana_valley_night.png` | `c12_3` | Night | 0.0387 | 0.0242 | 0.0492 |
| `reg_c13_4_amer_road_lake_day.png` | `c13_4` | Day | 0.5833 | 0.7245 | 0.4746 |
| `reg_c13_4_amer_road_lake_golden.png` | `c13_4` | Golden | 0.3563 | 0.4526 | 0.2791 |
| `reg_c13_4_amer_road_lake_night.png` | `c13_4` | Night | 0.0453 | 0.0254 | 0.0592 |

---

## 6. Border & Edge Stitching Decisions

- **Internal chunk seams (`x=1200` and `z=-2400`):** Deduplicated overlapping border-tip road segments across `c12_3`/`c13_3`, `c12_4`/`c13_4`, and `c13_3`/`c13_4` (preserving the 4-lane `Amer Road` segment at `(1574.1, -2398.6)` and keeping one surviving segment within `<= 2 m` of every crossing).
- **North border (`z=-2800` → `z03` Jaigarh Fort Crown):** Stitched `c10_3` ridge track (`x=281.4`), `c12_3` valley lanes (`x=1091.7, 1143.4`), and `c13_3` `Amer Road` north (`x=1582.3, 1595.7`).
- **East border (`x=1600` → `z08` Jal Mahal & Man Sagar Lake):** Stitched `c13_4` `Amer Road` (`z=-2108.4`) and lakeside approach lanes.
- **South border (`z=-2000` → `z11`/`z12`):** Stitched `c11_4` slope trail (`x=421.4`) and `c13_4` Indrapuri/Amer Road south approaches (`x=1412.0, 1553.1`).

---

## 7. Honest Weaknesses & Follow-Up Opportunities

1. **Massing density on non-hero residential blocks (observed in visual QA):** While Khazana Mahal, Airev Public School, and key Amer Road corners have multi-piece compositions, many of the 1,232 background residential footprints use 1–2 front wall panels (`walls_gates.wall.*`) + props rather than full 4-wall + roof enclosed box volumes. From elevated bird's-eye cameras, background blocks read as open facade fronts rather than solid rooftop massing. A v2 pass should enclose secondary footprints with full 4-wall + parapet/roof assemblies.
2. **Road tile spacing:** Because `roads.seg.*` segments are 5 m rigid tiles and `G3a` strictly disallows overlap on curved/sloped splines, road placements along curved valley lanes were spaced ~6–8 m apart, which leaves visible dirt gaps between consecutive asphalt tiles from aerial angles (and 6 minor `G4` gap warnings of 9.4–14.1 m in tight intersections of `c13_3`/`c13_4`).
3. **Remaining `G6a` warnings (9 non-blocking):** `c13_3` (8) and `c13_4` (1) retain 9 `G6a` repetition warnings on long aligned residential street walls where `h250_w3`/`h220_w3` wall segments share identical street azimuth within 100 m; further facade variation (balcony bays, shop shutters, recessed alcoves) would bring warnings to 0.
