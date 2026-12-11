# Part 2 — Zone Z02 (`Upper Ridge Forest`) Report

**Branch:** `part2/z02`  
**PR:** [#43](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/43) (`Part2 z02: Upper Ridge Forest — 3852 placements`, open — not merged)  
**Scope:** 15 × 400 m chunks (`c5_0`–`c9_2`, 2.40 km²), world bounds `x ∈ [-2000, 0]`, `z ∈ [-4000, -2800]`  
**Procedural Baseline:** `0` buildings, `0` street lights, `3` OSM pedestrian ridge trail polylines (`rd0` in `c5_0`, `c5_1`, `c5_2`)

---

## 1. Research & Grounding

Before placing objects, we researched the real-world geography corresponding to `z02` (`26.9579°–26.9744° N, 75.7861°–75.8093° E`, documented in `public/world/part2/z02/notes.md`):
- **Geography & History:** The northern upper slopes and deep ravines of **Nahargarh Wildlife Sanctuary** (historically the Kacchawa rulers' royal *Shikargah* hunting preserve between Nahargarh Fort and Jaigarh Fort Crown). Relative terrain rises from `86.6 m` in the deepest southern ravine (`c8_2`) to `232.5 m` on the northern summit plateau (`c7_0`), with gorge walls reaching `46.4°` (`c8_1`).
- **Aravalli Dry-Deciduous & Riverine Ecology:** Mapped species composition strictly to slope, aspect, and monsoon drainage curvature:
  - **Shaded nullahs & bottomlands (`c6_2`, `c7_2`, `c8_0`–`c8_2`, `c9_1`):** Closed-canopy *arjuna* (`Terminalia arjuna`), *jamun*, wild *khajoor* (`Phoenix sylvestris`), arching/clumping bamboo, *peepal*, *sarkanda* reeds, leaf drifts, fallen logs, and mossy/river-worn boulders.
  - **Mid-slopes & sheltered plateaus (`c5_0`–`c6_1`, `c7_0`–`c7_1`, `c9_0`, `c9_2`):** Layered *dhok*/*sheesham*/*neem* woodland accented by golden *amaltas* and scarlet *palash* (represented via `gulmohar` flame-bloom variants), thorny *ber*, *lantana*, and dry upland grasses.
  - **Sun-baked crests & quartzite scarps:** Crooked/umbrella *kikar*, *thor* euphorbia cactus, deadwood snags, charred stumps, dry-stone cairns, and ochre/grey Aravalli quartzite outcrops.
- **District 5 Theme Bible Compliance:** Strictly Aravalli buff/ochre stone, dusty olive foliage, laterite earth, sun-bleached wood, and **zero city glow** (`0` street lights, `0` emissive urban signage).

---

## 2. Approach — Pass 2 GTA-6 1:1 Overhaul

Pass 1 (`979` placements, ~65/chunk) was rejected as far too sparse for 16-hectare chunks. For Pass 2, we rebuilt all 15 chunks from scratch at **~4× density (`3,852` hand-authored placements, `241–314` per chunk)** across 3 waves of dedicated chunk specialists:
- **Zero Script-Generated Placement Loops:** Every single placement across all 15 JSON files was individually positioned, rotated, scaled, and reasoned by hand against the 1:1 DEM (`heightmap.bin`) and 4×4 cell topographic breakdowns. Scripts were used strictly read-only to analyze DEM slopes/aspects, snap `y` to exact `heightmap.bin`, and validate AABB/catalog constraints.
- **Multi-Piece Hero Landmarks & Micro-Storytelling:**
  1. **Trailhead Hanuman Shrine & OSM Ridge Trail (`c5_2`):** Roadside ochre shrine under a spreading *peepal* with stone bench, diyas, sacred stacked stones, sandstone culvert mouths, and embankments hugging OSM `rd0`.
  2. **Sacred Peepal Ridge Saddle & Pilgrim Rest (`c6_1`):** High-ridge rest glade beneath a mature *peepal* with weathered stone seating slabs, cairns, and dense surrounding woodland.
  3. **Rajasthan Forest Department North Ridge Chowki & Fire-Line Hub (`c7_0`):** Lived-in ranger outpost (`olive_salvage` cabin, Kota stone entry apron, weathered *charpai*, dhaba plank bench, folding camp chair, steel field-register almirah, water camper, unlit hurricane lantern, open Mahindra patrol jeep, dusty commuter bike, rusted check-bar, trail fork sign, and dry-stone perimeter) beside a recognizable 18–22 m cleared fire-line corridor edged with dead snags and charred stumps that continues south into `c7_1`.
  4. **Hathni-Kund-Style Nullah Shiva & Nandi Shrine (`c8_0`):** Secluded canyon shrine with *jagati* steps, Nandi mandap, 3-bell gantry, *deep stambh*, *dhwaja stambha*, diyas, and dense riverine jungle.
  5. **Monsoon Ravine Basin Spring Catchment (`c8_2`):** Lowest basin in `z02` (`89 m` relative elev) with dry-stone retaining walls, stone slabs, forest-edge tree shrine, and lush wild *khajoor* + bamboo bottomland thickets.
  6. **Ruined Kacchawa Shikargah Royal Hunting Pavilion (`c9_2`):** 18th-century red-sandstone 4-pillar chhatri, circular watchpost bastion base, weathered hunting-wall runs, broken merlons, stone approach ramp, rubble mounds, and tree-base shrine overlooking `z03` Jaigarh Fort Crown (with an approach spur in `c9_1` and a northern royal boundary wall remnant in `c9_0`).

---

## 3. Placement Counts

- **Total Hand-Authored Placements:** **3,852** (up from 979 in Pass 1 — **3.93× increase**)
- **Catalog Variety:** **138 unique catalog refs** and **82 unique material/seasonal variants**
- **Per-Chunk Breakdown:**
  - `c5_0`: 241 | `c5_1`: 314 | `c5_2`: 257
  - `c6_0`: 257 | `c6_1`: 248 | `c6_2`: 252
  - `c7_0`: 252 | `c7_1`: 246 | `c7_2`: 258
  - `c8_0`: 250 | `c8_1`: 250 | `c8_2`: 273
  - `c9_0`: 243 | `c9_1`: 257 | `c9_2`: 254

| Domain / Subcategory | Count |
| --- | ---: |
| `vegetation.tree` (neem, sheesham, kikar, arjuna, jamun, peepal, amaltas, gulmohar/palash, date_palm, dead/broken snags) | 1,802 |
| `vegetation.rock` (Aravalli quartzite boulders, outcrops, retaining walls, cairns, rubble piles, sacred stacks) | 670 |
| `vegetation.bush` (lantana, thorny ber, dry winter scrub, sprawling thickets) | 476 |
| `vegetation.grass` (dry patches, trampled fire-line grass, upland tufts) | 237 |
| `vegetation.cactus` (thor euphorbia columns & clusters) | 176 |
| `vegetation.litter` (dry neem/ochre leaf drifts) | 153 |
| `vegetation.bamboo` (green/dry/arching ravine clumps) | 140 |
| `vegetation.reed` (sarkanda stream-bed reeds) | 55 |
| `vegetation.moss` (shaded nullah boulder/ground moss) | 46 |
| `roads` (`roads.seg`: 23, `roads.side` culverts/embankments: 17 — 100% OSM `rd0` coverage) | 40 |
| `street` (stone/wood benches: 14, chowki cabin & shrines: 8, barriers: 2, trail fork sign: 1) | 25 |
| `heritage` (temple/shrine pieces: 8, fort walls/bastion/ramp/merlons: 8, chhatri: 1) | 17 |
| `decor` (diyas: 5, unlit hurricane lantern: 1) | 6 |
| `furniture` (weathered charpai, dhaba bench, camp chair, steel almirah) | 4 |
| `rooftop` (Kota stone entry aprons) | 2 |
| `vehicles` (patrol open jeep, dusty commuter moto) | 2 |
| `market` (chowki drinking water camper) | 1 |
| **Total** | **3,852** |

---

## 4. Gate & Build Output

### `python3 tools/part2/qa_zones.py --zone z02` (Exit 0)
```text
zone z02 — Upper Ridge Forest
  OK   zone.json — manifest
  OK   c5_0 — 241 placements, no procedural buildings, roads 3/3 (100%)
  OK   c5_1 — 314 placements, no procedural buildings, roads 11/11 (100%)
  OK   c5_2 — 257 placements, no procedural buildings, roads 15/15 (100%)
  OK   c6_0..c9_2 — 243..273 placements each, no procedural buildings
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
3852 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build` (Exit 0)
- Next.js 16.5.1 (Turbopack) compiled cleanly in `175 ms`, TypeScript check passed in `2.6 s`, all static routes (`/`, `/_not-found`, `/objectlab`) prerendered cleanly.

---

## 5. QA Captures (`research/qa/part2-z02/`)

- **12 `/objectlab` WebGL Lighting Captures (Day / Golden / Night):**
  - `01-day.png`, `01-golden.png`, `01-night.png` — `vegetation.tree.peepal.mature` (sacred ridge canopy)
  - `02-day.png`, `02-golden.png`, `02-night.png` — `street.misc.cabin.e` (`olive_salvage` forest guard chowki)
  - `03-day.png`, `03-golden.png`, `03-night.png` — `heritage.chhatri.dome4.b` (Kacchawa Shikargah red-sandstone chhatri)
  - `04-day.png`, `04-golden.png`, `04-night.png` — `vegetation.tree.kikar.crooked` (Aravalli ridge scrub silhouette)
  - `capture-stats.json` — capture metadata
- **Updated Full-Zone Aerial DEM Map:**
  - `05-z02-aerial-topography-map.png` — plots all **3,852 placements** (color-coded by canopy trees/bamboo, understory scrub/cactus/reeds/grass, quartzite rocks, OSM ridge trail, and hero landmarks) over exact 1:1 `heightmap.bin` contours, confirming organic nullah clustering, visible fire-line clearings, and zero grid artifacts.

---

## 6. Border Coordination & Edge Decisions

- **Western border (`x = -2000` → `z01` Nahargarh West Wilds):** All 3 OSM pedestrian trail segments (`c5_0 rd0`, `c5_1 rd0`, `c5_2 rd0`) achieve **100% G4 coverage** (`3/3`, `11/11`, `15/15`) and terminate cleanly at `x = -2000` with matching gravel-shoulder modules and drainage culverts for `z01` to stitch directly.
- **Eastern border (`x = 0` → `z03` Jaigarh Fort Crown):** No OSM roads cross `x = 0`. Woodland groves in `c9_0`, `c9_1`, and `c9_2` feather naturally to `x = -6`, and the Kacchawa Shikargah hunting pavilion ruin (`c9_2`) and boundary wall remnant (`c9_0`) orient toward Jaigarh's ridge sightlines.
- **Southern border (`z = -2800` → `z06` Nahargarh Upper Ridge Forest & `z07` Khazana Valley & Lake North):** Deep riverine groves in `c6_2`, `c7_2`, and `c8_2` and upland woodland in `c5_2` and `c9_2` feather cleanly to `z = -2806` with a 6 m cross-chunk clearance margin to guarantee zero cross-zone AABB collisions.

---

## 7. Honest Self-Critique & Remaining Weaknesses

1. **Botanical Proxies from Existing Catalog:** Because Work Order §5 forbids modifying `public/assets/objects/index.json` (and G1 rejects refs not yet indexed), we stayed 100% inside the committed catalog (138 verified refs) rather than adding unindexed `handmade_z02` recipes. As a result, native *dhok* (`Anogeissus pendula`) is represented by `sheesham` + crooked `kikar` + `neem` mixes, and *palash* (`Butea monosperma`) flame-of-the-forest bursts are represented by `gulmohar` (`peak_flame` / `scarlet_bloom`). Dedicated *dhok* and *palash* catalog recipes would elevate close-up botanical fidelity further in a future catalog pass.
2. **Ground-Level In-Game Walk Captures:** Our 12 WebGL captures verify individual hero assets under day/golden/night lighting in `/objectlab`, and our aerial DEM map verifies macro density, nullah clustering, and fire-line legibility across all 3,852 placements. Because the full live streaming world camera requires a GPU browser session beyond headless sandbox `/objectlab`, we have not yet captured first-person walk-through screenshots inside the live 3D terrain stream.
3. **Steep Slope Grounding on Large Boulders/Shrines:** All 3,852 placements pass G3b exact centroid height-snap (`heightmap.bin`), and hero structures were deliberately placed on flat plateau/saddle cells (`slope < 6°`) or stepped terraces; however, on the steepest `35°–46°` gorge walls (`c8_1`, `c9_1`), wide boulders (`2–3 m` footprint) may show minor downhill corner overhang depending on mesh skirt depth.
