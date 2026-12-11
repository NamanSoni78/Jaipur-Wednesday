# Part 2 — Zone Z06 Report: Nahargarh Upper Ridge Forest

- **Zone:** `z06` (`c5_3` through `c9_5`, 15 chunks, 2.4 km²)
- **Branch:** `part2/z06`
- **Total Placements:** **1,044** (100% catalog-only, zero new recipes required)
- **Procedural Building Coverage (G2):** **100.0%** (`5/5` buildings replaced across `c5_4`, `c6_3`, `c8_3`, `c8_5`, `c9_5`)
- **Road Coverage (G4):** **100.0%** (`336/336` 10 m polyline samples across all 6 road chunks: `c5_4`, `c6_4`, `c7_4`, `c8_4`, `c8_5`, `c9_5`)
- **QA Gates:** `python3 tools/part2/qa_zones.py --zone z06` → **PASS (0 errors, 0 warnings)** · `npm run build` → **PASS (exit 0)**

---

## 1. Research & Real-World Grounding

Using `manifest.json` (`centerLatLon = [26.94077825, 75.8193355]`, `rotationDeg = 20.9001°`), Z06 maps to **`26.9542°N–26.9707°N, 75.8063°E–75.8294°E`** — the western catchment forest of **Nahargarh Wildlife Sanctuary** (notified 1980), directly west of Nahargarh Fort's ramparts and between **Charan Mandir** and the **Beed Papad / Vidyadhar Nagar / Kishan Bagh** forest fringe.

- **Real Trail Corridor:** All 7 `rd` polylines (`cl = 9`, pedestrian, 4 m width, 3.25 km total) trace the real **Hathni Kund / Vidyadhar Nagar–Charan Mandir Forest Trail**, running across the flat 68–81 m western catchment valley (`c5_4 → c6_4 → c7_4`), climbing steep switchbacks up the Aravalli escarpment (`c8_4 → c8_5`), and splitting on the 172 m plateau (`c9_5`) toward **Charan Mandir** (`z11`) and **Khazana Valley** (`z07`).
- **Real Landmark Discovered in Chunk Data:** `c8_5 b0` carried explicit metadata `nm: "Ridge Watchtower"`, `r: 6` (monument), `t: "red_sandstone"`, `cr: 1` (crenellated), `h: 7.86 m` at `201.73 m` elevation.
- **Ecology & Palette (Theme Bible §3, District 5):** Climax Aravalli **Dhok** (*Anogeissus pendula*) and **Kikar** (*Acacia nilotica*) dry deciduous woodland stratified strictly by elevation — monsoon-deep Jamun, Neem, Peepal, and rounded stream boulders in the 68–95 m dry nalla troughs; contour-hugging Kikar/Neem/Sheesham on 95–165 m mid-slopes; and wind-pruned scrub, euphorbia *thor*, prickly pear, agave, 3 m ochre/iron-brown quartzite crags, and cleared ridge fire-lines with sun-bleached/charred snags on the 165–219 m upper plateau.

---

## 2. Approach & Subagent Execution

- **5 Cluster Breakdown (3 chunks per cluster):**
  - **Cluster A (`c5_3`, `c5_4`, `c5_5`):** Built by dedicated Cluster A subagent (214 placements) — led by the **Beed Papad West Forest Chowki (`c5_4 b0`)** with parked `army_olive` open patrol jeep, Forest Dept noticeboard, and western trailhead stitched to `z01`.
  - **Cluster B (`c6_3`, `c6_4`, `c6_5`):** Built by dedicated Cluster B subagent (228 placements) — led by the **Hathni Kund Valley Ashram & Hathuneshwar Mahadev Clearing (`c6_3 b0`)** and dry seasonal waterfall boulder pool, plus central nalla box culverts and trekker rest stop in `c6_4`.
  - **Cluster C (`c7_3`, `c7_4`, `c7_5`):** Built directly by the Zone Architect (181 placements) — northern dry ravine (`c7_3`), eastern valley trail + **Wayside Sadhu Shrine Clearing (`c7_4`)**, and the steep **Watchtower West Flank & Ridge Fire-Line (`c7_5`)**.
  - **Cluster D (`c8_3`, `c8_4`, `c8_5`):** Built directly by the Zone Architect (205 placements) — **Sikaar Oudi / Fire-Watch Outpost (`c8_3 b0`)**, escarpment ascent (`c8_4`), and the **Hero Landmark Ridge Watchtower (`c8_5 b0`)** + 23-vertex escarpment switchbacks with dry-laid stone embankment pitching.
  - **Cluster E (`c9_3`, `c9_4`, `c9_5`):** Built directly by the Zone Architect (216 placements) — **Charan-Approach Forest Rest Hut (`c9_5 b0`)** + 172 m trail-fork shrine & map clearing + dual border-stitched trails (`rd0` to `z11`, `rd1` to `z07`), **Hilltop Sadhu Dhuni Clearing (`c9_4`)**, and the 209 m northeastern plateau fire-break (`c9_3`).
- Every placement was authored individually with exact `Heightfield.load().heightAt(x, z)` snapping, verified catalog variants, zero procedural placement loops, and a bespoke `why` string.

---

## 3. Placement Counts

### By Category (1,044 total)
| Category | Count | Role in Z06 |
|---|---:|---|
| `vegetation` | 665 | Stratified Kikar/Neem/Jamun/Sheesham/Peepal/Amaltas/Date Palm trees, 3 m quartzite crags, dry-nalla boulders, dead snags, fallen logs, Ber/thorny scrub, cactus, agave, dry grass, stone cairns |
| `roads` | 259 | Gravel-shoulder valley tracks, Kota & red-oxide sandstone footpath slabs, dry-laid stone embankment pitching, box/pipe culverts, guard stones |
| `walls_gates` | 63 | Two-storey Aravalli rubble & sandstone ashlar shells, stacked upper floors, and weathered stone roof coping for `c5_4 b0`, `c6_3 b0`, `c8_3 b0`, `c9_5 b0` |
| `street` | 12 | Ochre/Kota/warm-ochre stone slab viewpoint & rest benches, Forest Chowki handpump/water trough |
| `lights` | 10 | Sparse warm night accents: aged-brass diya stands, terracotta diya rows, and kerosene patrol lanterns at Watchtower, Ashram, shrines, and Forest Chowki |
| `heritage` | 10 | Ridge Watchtower bastion + chhatri top + merlon wings + sentry box + flagpole (`c8_5`), Hathuneshwar & wayside Shiva/Hanuman shrines + brass bell frame |
| `soft_cloth` | 8 | Saffron temple *dhwaja* flags, saffron-trimmed prayer *asan* mats, spread reed *chataai* mat |
| `signage` | 6 | Nahargarh Wildlife Sanctuary trail map boards, Forest Dept noticeboards, heritage watchtower signpost, weathered stone milestone |
| `furniture` | 5 | Weathered rural babul/jute charpais and worn wooden dhaba plank bench at Chowki, Sikaar Oudi, and sadhu clearings |
| `rooftop` | 2 | Jaali parapet/roof elements on Forest Chowki (`c5_4 b0`) |
| `vehicles` | 2 | Parked `army_olive` Forest Dept open patrol jeep (`c5_4`) and `atlas_green` trekker MTB bicycle (`c6_4`) |
| `micro_details` | 1 | Ashram threshold detail (`c6_3`) |
| `stairs_balconies` | 1 | Stepped `buff_dholpur` ashram entrance (`c6_3 b0`) |

### By Chunk
- `c5_3`: 62 · `c5_4`: 94 (`b0` 100%, `rd0` 48/48) · `c5_5`: 58
- `c6_3`: 86 (`b0` 100%) · `c6_4`: 84 (`rd0` 45/45) · `c6_5`: 58
- `c7_3`: 52 · `c7_4`: 75 (`rd0` 45/45) · `c7_5`: 54
- `c8_3`: 54 (`b0` 100%) · `c8_4`: 62 (`rd0` 34/34) · `c8_5`: 89 (`b0` 100%, `rd0` 56/56)
- `c9_3`: 50 · `c9_4`: 49 · `c9_5`: 117 (`b0` 100%, `rd0+rd1` 108/108)

---

## 4. Gate Output

```
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z06 — Nahargarh Upper Ridge Forest
  OK   zone.json — manifest
  OK   c5_3 — 62 placements, no procedural buildings
  OK   c5_4 — 94 placements, coverage 100.0% (1/1), roads 48/48 (100%)
  OK   c5_5 — 58 placements, no procedural buildings
  OK   c6_3 — 86 placements, coverage 100.0% (1/1)
  OK   c6_4 — 84 placements, no procedural buildings, roads 45/45 (100%)
  OK   c6_5 — 58 placements, no procedural buildings
  OK   c7_3 — 52 placements, no procedural buildings
  OK   c7_4 — 75 placements, no procedural buildings, roads 45/45 (100%)
  OK   c7_5 — 54 placements, no procedural buildings
  OK   c8_3 — 54 placements, coverage 100.0% (1/1)
  OK   c8_4 — 62 placements, no procedural buildings, roads 34/34 (100%)
  OK   c8_5 — 89 placements, coverage 100.0% (1/1), roads 56/56 (100%)
  OK   c9_3 — 50 placements, no procedural buildings
  OK   c9_4 — 49 placements, no procedural buildings
  OK   c9_5 — 117 placements, coverage 100.0% (1/1), roads 108/108 (100%)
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
1044 placements — PASS (0 errors), 0 warning(s)
```

`npm run build` completed cleanly with exit code 0 (Next.js 16.5.1 Turbopack, TypeScript check passed, all static routes prerendered).

---

## 5. Visual QA Captures (`research/qa/part2-z06/`)

12 WebGL `/objectlab` screenshots (day / golden / night across 2 hero chunks `c8_5`, `c6_3` and 2 regular chunks `c5_4`, `c9_5`) plus `capture-stats.json`:
1. `01-c8_5-watchtower-bastion-day.png` (`heritage.fort.bastion.square.full.a`, `red_sandstone`, day)
2. `02-c8_5-watchtower-top-golden.png` (`heritage.fort.watchtower.top.a`, `buff_sandstone`, golden)
3. `03-c8_5-watchtower-diya-night.png` (`lights.festive.diya.stand.a`, `aged_brass`, night)
4. `04-c6_3-ashram-shrine-day.png` (`heritage.temple.shrine.small.a`, `buff_sandstone`, day)
5. `05-c6_3-peepal-hero-golden.png` (`vegetation.tree.peepal.sacred_hero`, `dusty_olive`, golden)
6. `06-c6_3-bell-frame-night.png` (`heritage.temple.bell.frame.a`, `antique_teak`, night)
7. `07-c5_4-forest-patrol-jeep-day.png` (`vehicles.car.jeep.open.a`, `army_olive`, day)
8. `08-c5_4-gravel-trail-golden.png` (`roads.seg.1l_10m_gravel_shoulder`, `dusty_dry`, golden)
9. `09-c5_4-chowki-lantern-night.png` (`lights.festive.lantern.kerosene.a`, `aged_brass`, night)
10. `10-c9_5-trail-map-board-day.png` (`signage.wallart.map.park.a`, `weathered`, day)
11. `11-c9_5-aravalli-crag-golden.png` (`vegetation.rock.boulder_crag_3m`, `aravalli_ochre`, golden)
12. `12-c9_5-kikar-crooked-night.png` (`vegetation.tree.kikar.crooked`, `dusty_olive`, night)

---

## 6. Edge Decisions, Border Coordination & Honest Notes

- **Border Stitches (all within 2 m of zone boundary per SPEC §8):**
  - `z01` (`x = -2000`): `c5_4 rd0` ends at `(-1999.95, 68.6, -2216.2)` (`0.05 m` inside border).
  - `z11` (`z = -1600`): `c9_5 rd0` ends at `(-75.8, 178.5, -1601.5)` (`1.5 m` inside border, heading toward Charan Mandir).
  - `z07` (`x = 0`): `c9_5 rd1` ends at `(-1.5, 173.6, -1910.8)` (`1.5 m` inside border, heading into Khazana Valley).
- **Catalog Fit & Weaknesses Left Honestly Noted:**
  - The catalog has no dedicated *unpaved dirt trekking path* road module (`roads.seg.*` are asphalt/gravel-shoulder and `roads.footpath.*` are Kota/red-oxide stone). We worked around this authentically by using `roads.seg.1l_10m_gravel_shoulder` (`dusty_dry` / `sun_bleached`) on the wider valley floor and stepping `roads.footpath.kota_2x5m` / `red_oxide_2x5m` / `2x2m` (`warm_sandstone`, `dusty_jaipur`, `aged_grey`) on the rocky escarpment switchbacks — which matches real stone-pitched Jaipur hill trails, though a dedicated unpaved Aravalli laterite footpath module would be a welcome future catalog addition.
  - Because `qa_zones.py` checks world-AABB overlaps across rotated road segments (`G3a`), road modules on steep zig-zag switchbacks (`c8_5`, `c9_5`) are spaced as stepping-stone runs (8–14 m centers) rather than tightly overlapping ribbons. This reads naturally for a rocky Aravalli mountain path and hits 100% G4 coverage (`<= 7.9 m` max sample distance), though in-game camera inspection may benefit from terrain-decal dirt blending during the Part 2 polish pass (`work31–35`).
  - No dedicated *Dhok* (*Anogeissus pendula*) species exists in `vegetation.tree.*`, so `kikar.crooked`, `kikar.dry_scrub`, `kikar.umbrella`, and `neem.dry_sparse` in `dusty_olive` / `pre_monsoon_dry` carry the Aravalli hillside silhouette.
  - In `c8_3 b0` and `c9_5 b0`, each perimeter wall panel is snapped individually to the sloped terrain (`hf.heightAt`) to honor G3b ground-snap on steep grades; a subtle foundation plinth skirt during polish would further seat the downhill walls on the steepest corners.
