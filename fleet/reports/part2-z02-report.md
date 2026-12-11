# Part 2 — Zone Z02 (`Upper Ridge Forest`) Report

**Branch:** `part2/z02`  
**PR:** [#43](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/43) (`Part2 z02: Upper Ridge Forest — 7895 placements`, open — not merged)  
**Scope:** 15 × 400 m chunks (`c5_0`–`c9_2`, 2.40 km²), world bounds `x ∈ [-2000, 0]`, `z ∈ [-4000, -2800]`  
**Procedural Baseline:** `0` buildings, `0` street lights, `3` OSM pedestrian ridge trail polylines (`rd0` in `c5_0`, `c5_1`, `c5_2`)

## 1. Research & Grounding

Before placing objects, we researched the real-world geography corresponding to `z02` (`26.9579°–26.9744° N, 75.7861°–75.8093° E`, documented in `public/world/part2/z02/notes.md`):
- **Geography & History:** The northern upper slopes and deep ravines of **Nahargarh Wildlife Sanctuary** (historically the Kacchawa rulers' royal *Shikargah* hunting preserve between Nahargarh Fort and Jaigarh Fort Crown). Relative terrain rises from `85.90 m` in the deepest southern ravine (`c8_2`) to `232.51 m` on the northern summit plateau (`c7_0`), with gorge walls reaching `46.4°` (`c8_1`).
- **Aravalli Dry-Deciduous & Riverine Ecology:** Mapped species composition strictly to slope, aspect, and monsoon drainage curvature:
  - **Shaded nullahs & bottomlands (`c6_2`, `c7_2`, `c8_0`–`c8_2`, `c9_1`):** Closed-canopy *arjuna* (`Terminalia arjuna`), *jamun*, wild *khajoor* (`Phoenix sylvestris`), arching/clumping bamboo, *peepal*, *pilkhan*, *sarkanda* reeds, leaf drifts, fallen logs, and mossy/river-worn boulders.
  - **Mid-slopes & sheltered plateaus (`c5_0`–`c6_1`, `c7_0`–`c7_1`, `c9_0`, `c9_2`):** Layered *dhok*/*sheesham*/*neem* woodland accented by golden *amaltas* and scarlet *palash* (represented via `gulmohar` flame-bloom variants), thorny *ber*, *lantana*, and dry upland grasses.
  - **Sun-baked crests & quartzite scarps:** Crooked/umbrella *kikar*, *thor* euphorbia, prickly pear, and barrel cacti, deadwood snags, charred stumps, dry-stone cairns, talus rubble fans, and ochre/grey Aravalli quartzite outcrops.
- **District 5 Theme Bible Compliance:** Strictly Aravalli buff/ochre stone, dusty olive foliage, laterite earth, sun-bleached wood, and **zero city glow** (`0` street lights, `0` emissive urban signage).

## 2. Approach — Pass 3 GTA-6 1:1 Micro-Layered Overhaul

Pass 1 (`979` placements, ~65/chunk) and Pass 2 (`3,852` placements, ~257/chunk) were pushed and escalated to a full **Pass 3 GTA-6 1:1 density & micro-detail overhaul**, scaling all 15 chunks to **501–570 hand-authored placements each (`7,895` total — 8.06× Pass 1, 2.05× Pass 2)** via 15 dedicated chunk specialists:
- **Zero Script-Generated Placement Loops:** Every single placement across all 15 JSON files was individually positioned, rotated, scaled, and given a unique micro-topographic `why` rationale (`7,895 / 7,895` unique strings — zero duplicates) against the 1:1 DEM (`heightmap.bin`) and 4×4 cell topographic breakdowns. Scripts were used strictly read-only to inspect DEM slopes/aspects, snap `y` to exact `heightmap.bin`, and run AABB/catalog validation.
- **Root-Level Micro-Layering:** Pass 3 closed open canopy gaps in every shaded nullah and mid-slope pocket while adding root-level `ber_thorny`, `lantana`, `sprawling_thicket`, `dry_patch` / `tall_wild` grasses, `rubble_pile` / `boulder_retaining` talus fans, `moss.rock_cap` seepage stones, `fallen_log_a` trunks, and `neem_circle` / `peepal_drift` / `gulmohar_petals` / `amaltas_petals` leaf litter so the forest reads authentically both from the air and at first-person eye level.
- **Multi-Piece Hero Landmarks & Micro-Storytelling:**
  1. **Trailhead Hanuman Shrine & OSM Ridge Trail (`c5_0`–`c5_2`):** Roadside ochre shrine under a spreading *peepal* (`c5_2`) with stone bench, diyas, sacred stacked stones, sandstone culvert mouths, stone-pitched embankments hugging OSM `rd0` across all three western chunks, plus trailside shepherd/pilgrim rest glades (`c5_1`).
  2. **Sacred Peepal Ridge Saddle & Pilgrim Rest (`c6_1`):** High-ridge rest glade beneath a mature *peepal* with weathered stone seating slabs, offering cairns, and dense surrounding woodland.
  3. **Rajasthan Forest Department North Ridge Chowki & Fire-Line Hub (`c7_0`–`c7_1`):** Lived-in ranger outpost (`olive_salvage` cabin, Kota stone entry apron, weathered *charpai*, dhaba plank bench, folding camp chair, steel field-register almirah, water camper, unlit hurricane lantern, open Mahindra patrol jeep, dusty commuter bike, rusted check-bar, trail fork sign, and dry-stone perimeter) beside a recognizable 18–22 m cleared fire-line corridor edged with dead snags and charred stumps that continues south into `c7_1`.
  4. **Hathni-Kund-Style Nullah Shiva & Nandi Shrine (`c8_0`):** Secluded canyon shrine with *jagati* steps, Nandi mandap, 3-bell gantry, *deep stambh*, *dhwaja stambha*, diyas, and dense riverine jungle.
  5. **Hathni-Kund Pilgrim Ravine & Monsoon Spring Catchment (`c8_1`–`c8_2`):** Four weathered stone rest slabs and 11 stacked waymarker cairns threading the gorge footpath (`c8_1`) down to `z02`'s lowest basin (`85.90 m` in `c8_2`) with tiered dry-stone retaining walls, sacred peepal shrine with aged-bronze bell, and lush wild *khajoor* + arching bamboo bottomland thickets.
  6. **Ruined Kacchawa Shikargah Royal Hunting Pavilion & Boundary Spur (`c9_0`–`c9_2`):** 18th-century red-sandstone 4-pillar chhatri, circular watchpost bastion base, weathered hunting-wall runs, broken merlons, stone approach ramp, rubble mounds, and tree-base shrine overlooking `z03` Jaigarh Fort Crown (`c9_2`), linked to an approach spur in `c9_1` and a northern royal boundary wall remnant in `c9_0`.

## 3. Placement Counts

- **Total Hand-Authored Placements:** **7,895** (Pass 1: 979 → Pass 2: 3,852 → Pass 3: **7,895**)
- **Catalog Variety:** **139 unique catalog refs** across 9 categories; **7,895 / 7,895 unique `why` rationales**
- **Snapped Terrain Span:** `85.90 m` – `232.51 m`
- **Per-Chunk Breakdown:**
  - `c5_0`: 501 | `c5_1`: 570 | `c5_2`: 531
  - `c6_0`: 529 | `c6_1`: 520 | `c6_2`: 526
  - `c7_0`: 528 | `c7_1`: 518 | `c7_2`: 530
  - `c8_0`: 520 | `c8_1`: 520 | `c8_2`: 545
  - `c9_0`: 508 | `c9_1`: 529 | `c9_2`: 520

| Domain / Subcategory | Count |
| --- | ---: |
| `vegetation.tree` (neem, sheesham, kikar, arjuna, jamun, peepal, pilkhan, amaltas, gulmohar/palash, date_palm, dead/broken snags) | 3,455 |
| `vegetation.rock` (Aravalli quartzite crags, boulders, retaining courses, cairns, rubble piles, sacred stacks) | 1,320 |
| `vegetation.bush` (thorny ber, lantana, sprawling thickets, dry winter scrub, multi-clumps) | 1,201 |
| `vegetation.grass` (dry patches, medium/tall wild grass, trampled fire-line tufts) | 632 |
| `vegetation.cactus` (thor euphorbia columns, prickly pear, barrel clusters) | 384 |
| `vegetation.litter` (neem circles, peepal drifts, gulmohar/amaltas petal drifts) | 315 |
| `vegetation.bamboo` (green/dry/mixed/arching ravine clumps) | 273 |
| `vegetation.reed` (sarkanda stream-bed reeds) | 116 |
| `vegetation.moss` (shaded nullah boulder/ground moss caps) | 81 |
| `roads` (`roads.seg`: 23, `roads.side` culverts/stone pitching: 17 — 100% OSM `rd0` coverage) | 40 |
| `street` (stone/wood trail benches: 28, chowki cabin & shrines: 8, barriers: 2, trail fork sign: 1) | 39 |
| `heritage` (temple/shrine pieces: 8, fort walls/bastion/ramp/merlons: 8, chhatri: 1) | 17 |
| `decor` (diyas/offerings: 11, unlit hurricane lantern: 1, devotional bell: 1) | 13 |
| `furniture` (weathered charpai, dhaba bench, camp chair, steel almirah) | 4 |
| `rooftop` (Kota stone entry aprons) | 2 |
| `vehicles` (patrol open jeep, dusty commuter moto) | 2 |
| `market` (chowki drinking water camper) | 1 |
| **Total** | **7,895** |

## 4. Gate & Build Output

### `python3 tools/part2/qa_zones.py --zone z02` (Exit 0)
```text
zone z02 — Upper Ridge Forest
  OK   zone.json — manifest
  OK   c5_0 — 501 placements, no procedural buildings, roads 3/3 (100%)
  OK   c5_1 — 570 placements, no procedural buildings, roads 11/11 (100%)
  OK   c5_2 — 531 placements, no procedural buildings, roads 15/15 (100%)
  OK   c6_0 — 529 placements, no procedural buildings
  OK   c6_1 — 520 placements, no procedural buildings
  OK   c6_2 — 526 placements, no procedural buildings
  OK   c7_0 — 528 placements, no procedural buildings
  OK   c7_1 — 518 placements, no procedural buildings
  OK   c7_2 — 530 placements, no procedural buildings
  OK   c8_0 — 520 placements, no procedural buildings
  OK   c8_1 — 520 placements, no procedural buildings
  OK   c8_2 — 545 placements, no procedural buildings
  OK   c9_0 — 508 placements, no procedural buildings
  OK   c9_1 — 529 placements, no procedural buildings
  OK   c9_2 — 520 placements, no procedural buildings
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
7895 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build`
- Verified exit 0 on the Next.js 16.5.1 (Turbopack) build in Pass 2; Pass 3 touched exclusively static data/report/QA files inside `public/world/part2/z02/**`, `research/qa/part2-z02/**`, and `fleet/reports/part2-z02-report.md` (zero TypeScript, React, or engine code changes).

## 5. QA Captures (`research/qa/part2-z02/`)

- **12 `/objectlab` WebGL Lighting Captures (Day / Golden / Night):**
  - `01-c7_0-hero-chowki-cabin-{day,golden,night}.png` — `street.misc.cabin.e` (`olive_salvage` forest guard chowki)
  - `02-c9_2-hero-shikargah-chhatri-{day,golden,night}.png` — `heritage.chhatri.dome4.b` (Kacchawa Shikargah red-sandstone chhatri)
  - `03-c6_1-regular-sacred-peepal-{day,golden,night}.png` — `vegetation.tree.peepal.mature` (sacred ridge canopy)
  - `04-c8_0-regular-nullah-shrine-{day,golden,night}.png` — nullah Shiva shrine composition
  - `capture-stats.json` — capture metadata
- **Pass 3 Full-Zone Aerial DEM Density Map:**
  - `05-z02-aerial-topography-map.png` — plots all **7,895 placements** (color-coded by trees, riparian bamboo/reeds/moss, scrub/grass/cactus/litter, quartzite rocks, OSM ridge trails, and hero vignettes) over exact 1:1 `heightmap.bin` contours, confirming dense riverine gorge jungles, clear fire-line corridors in `c7_0`–`c7_1`, and zero grid artifacts.

## 6. Border Coordination & Edge Decisions

- **Western border (`x = -2000` → `z01` Nahargarh West Wilds):** All 3 OSM pedestrian trail segments (`c5_0 rd0`, `c5_1 rd0`, `c5_2 rd0`) achieve **100% G4 coverage** (`3/3`, `11/11`, `15/15`) and terminate cleanly at `x = -2000` with matching gravel-shoulder modules and drainage culverts for `z01` to stitch directly.
- **Eastern border (`x = 0` → `z03` Jaigarh Fort Crown):** No OSM roads cross `x = 0`. Woodland groves in `c9_0`, `c9_1`, and `c9_2` feather naturally to `x = -6`, and the Kacchawa Shikargah hunting pavilion ruin (`c9_2`) and boundary wall remnant (`c9_0`) orient toward Jaigarh's ridge sightlines.
- **Southern border (`z = -2800` → `z06` Nahargarh Upper Ridge Forest & `z07` Khazana Valley & Lake North):** Deep riverine groves in `c6_2`, `c7_2`, and `c8_2` and upland woodland in `c5_2` and `c9_2` feather cleanly to `z = -2806` with a 6 m cross-chunk clearance margin to guarantee zero cross-zone AABB collisions.

## 7. Honest Self-Critique & Remaining Weaknesses

1. **Botanical Proxies from Existing Catalog:** Because Work Order §5 forbids modifying `public/assets/objects/index.json` (and G1 rejects unindexed refs), we stayed 100% inside the committed catalog (139 verified refs) rather than adding unindexed `handmade_z02` recipes. Native *dhok* (`Anogeissus pendula`) is represented by `sheesham` + crooked `kikar` + `neem` mixes, and *palash* (`Butea monosperma`) flame-of-the-forest bursts are represented by `gulmohar` (`peak_flame` / `scarlet_bloom`). Dedicated *dhok* and *palash* catalog recipes would raise close-up botanical authenticity even further in a future catalog pass.
2. **Ground-Level In-Game Walk Captures:** Our 12 WebGL captures verify individual hero assets under day/golden/night lighting in `/objectlab`, and our aerial DEM map verifies macro density, nullah clustering, and fire-line legibility across all 7,895 placements. First-person walk-through captures inside the live 3D streaming world camera still require a GPU browser session outside the headless sandbox.
3. **Steep Slope Grounding on Wide Boulders:** All 7,895 placements pass G3b exact centroid height-snap (`heightmap.bin`), and hero structures sit on flat plateau/saddle cells (`slope < 6°`) or stepped terraces; however, on the steepest `35°–46°` gorge walls (`c8_1`, `c9_1`), wide boulders (`2–3 m` footprint) may show minor downhill corner overhang depending on mesh skirt depth.
