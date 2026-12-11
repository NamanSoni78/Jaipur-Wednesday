# Part 2 — Zone Z09 Report: Sikar Road Industrial West

- **Zone ID:** `z09` (`public/world/part2/z09/`)
- **Branch:** `part2/z09`
- **Owned Chunks (15 × 400 m):** `c0_5`, `c0_6`, `c0_7`, `c1_5`, `c1_6`, `c1_7`, `c2_5`, `c2_6`, `c2_7`, `c3_5`, `c3_6`, `c3_7`, `c4_5`, `c4_6`, `c4_7`
- **World Bounds:** `x ∈ [-4000, -2000]`, `z ∈ [-2000, -800]` (real Jaipur `26.9562°N–26.9681°N, 75.7871°E–75.8051°E`)
- **Total Placements:** **8,925** across **173 unique catalog recipes** (100% from `public/assets/objects/index.json`)
- **Procedural Coverage Base:** **3,007 / 3,008 buildings (99.97%)** | **100% road polyline coverage across all 15 chunks**
- **QA Gate (`qa_zones.py --zone z09`):** **PASS — 0 errors, 1 warning** (G2 single minor demolition notice on `c1_6 b98`)
- **Build Gate (`npm run build`):** **PASS — exit 0**

---

## 1. Field Research & Real-World Grounding (`notes.md`)

Zone `z09` spans the western Sikar Road / Vishwakarma Industrial Area (VKI) south fringe, North Vidyadhar Nagar (Sectors 6–9), the Amanishah Nallah upper basin trough (`59.8 m` lowest elevation in `c2_7`), and the north-west approach toward Papad Hanuman Ji and the Nahargarh Aravalli piedmont scrub (`86.4 m` ridge edge in `c2_5`).

Named corridors verified directly from chunk road polylines (`rd`) and immediate neighbors:
- **Vidhya Vihar Road** (`c0_6`, 5 tertiary segments) — central steel-shutter godown, cement stockist, and marble wholesale corridor.
- **RPA Road** (south border `c0_8` feeding `c0_7` Transport Nagar) — heavy-truck freight spine, weigh-bridge (*dharam-kanta*) booths, JCB/Hydra crane rental yards, and labour chowk chai tapris.
- **Vidyadhar Nagar Road** (south border `c1_8`, `c2_8`, `c4_8` feeding `c1_7`, `c2_7`, `c4_7`) — tyre-retreading, lathe/welding workshops, chemical oil-drum compounds, and dense east-edge worker basti.
- **Aravalli Piedmont & Amanishah Basin** (`c2_5`, `c2_6`, `c3_5`, `c3_6`) — semi-arid kikar/neem scrubland, stone-rubble brick/sand tractor-trolley depots, and foothill trails stitching into `z01` Nahargarh West Wilds.

---

## 2. Craft Approach & Visual QA Iteration

All 15 chunks follow **District 4 (Industrial West)** rules from `fleet/reports/part1-w22-THEME.md`: raw brick, weathered plaster, corrugated GI tin sheds, oil/soot/dust aging (`dusty_brick`, `dusty_dry`, `sun_bleached`, `pre_monsoon_dry`, `warm_dust`), hand-painted cement/paint/tractor boundary-wall ads, and warm 3000K / cool 6500K cobra LED night lighting.

**What live visual QA caught and fixed:**
1. **First live render (`c0_7_day` diagnostic):** Initial placement pass relied heavily on single-panel `walls_gates.wall.*` facades and placed `roads.seg.*` slabs at `terrain + 0.02 m`. Visual inspection revealed two clear issues: (a) distant godowns read as thin freestanding walls rather than enclosed 3D buildings, and (b) flat 10 m road slabs dipped slightly beneath gentle terrain slopes.
2. **Architectural upgrade pass:**
   - Promoted **24 verified 3D enclosed building, shed, and cabin recipes** (`rooftop.structure.mumty.plain_large`, `raw_brick`, `sloped_tin`, `peeling_old`, `with_tank`, `modern_slab`, `lift_room`, `skylight`, `shed.tin_leanto_4m`, `asbestos_porch`, `brick_pavilion`, `street.misc.cabin.c/d/e`, `street.shelter.waitingshed.b/d`, `autostand.b`) to primary building stock across all industrial and basti chunks.
   - Added **multi-bay 3D godown wings** along the long axis of large footprints (`area >= 180 m²`) plus selective 2nd-storey vertical stacks on multi-floor footprints.
   - Elevated road slabs to `terrain + 0.14 m` (within G3b `[terrain - 0.02, terrain + 0.30]`) and tightened polyline step spacing to `10.15 m`.
   - Enforced anti-run variant switching (`≤3` consecutive identical variants) and alternated streetlight pole variants (`graphite` / `municipal_green`), eliminating all 42 initial `G6b` warnings to **0**.

---

## 3. Placement Counts

### By Category (8,925 total, 173 unique recipes)

| Category | Placements | Role in Z09 |
|---|---:|---|
| `roads` | 2,961 | 2-lane arterial, service, and 1-lane industrial/basti road modules (100% `rd` coverage) |
| `rooftop` | 1,880 | Enclosed 3D concrete/brick rooms, GI tin sheds, Sintex water tanks, barsati canopies |
| `walls_gates` | 1,315 | Industrial rolling shutters, 4.8 m sliding truck gates, precast RCC & stone-rubble compound walls |
| `street` | 924 | Portable steel site cabins, weigh-bridge booths, 210L oil drums, cement bags, tyre barriers, DG gensets, shrines, pyaus |
| `vegetation` | 772 | Semi-arid neem, crooked kikar, dry scrub, peepal shade trees (zero lush palms) |
| `market` | 280 | Chai tapris, paan kiosks, egg-bhurji carts, half-open workshop shutters, steel shelving, tyre stacks, loading pallets |
| `lights` | 244 | 3000K warm & 6500K cool cobra LED streetlights (`graphite` / `municipal_green` poles) |
| `vehicles` | 177 | 7 m highway trucks, container trucks, steel flatbeds, JCB 3DX, Hydra cranes, forklifts, Tata Ace, tractor trolleys, CNG autos |
| `signage` | 167 | Hand-painted wall ads (Maha Shakti Cement, Shield Paints, Kisan Tractor), tyre/hardware/chai shop signboards |
| `theme` | 68 | Industrial rust, soot plume, oil-drip grime, and rising-damp weathering overlays |
| `doors` | 63 | Corrugated iron workshop doors and industrial bay entries |
| `power_infra` | 50 | 250kVA plinth & 100kVA pole-mounted JVVNL distribution transformers |
| `kitchen_bath` | 24 | Weathered 19 kg commercial oxy-acetylene/LPG cylinders outside welding bays & chai stalls |

### Per Chunk

| Chunk | Total | Buildings Covered | Roads Covered | Character |
|---|---:|---|---|---|
| `c0_5` | 339 | 72/72 (100.0%) | 111/111 (100%) | VKI SW industrial fringe & 80 m steel godown row |
| `c0_6` | 991 | 190/190 (100.0%) | 710/710 (100%) | **Vidhya Vihar Road** godown & marble wholesale spine |
| `c0_7` | 1,145 | 286/286 (100.0%) | 698/698 (100%) | **Hero 1 — Transport Nagar Hub** (3,890 m² yard, weigh-bridge, JCB yard, labour chowk) |
| `c1_5` | 287 | 59/59 (100.0%) | 108/108 (100%) | North-central VKI fringe & brick/sand tractor depot |
| `c1_6` | 936 | 287/288 (99.7%) | 430/430 (100%) | Central lathe/welding workshops, marble & chemical drum yards |
| `c1_7` | 1,251 | 383/383 (100.0%) | 722/722 (100%) | **Vidyadhar Nagar Rd** workshop, tyre-retreading & drum belt |
| `c2_5` | 87 | 0/0 (scrub) | 4/4 (100%) | Aravalli piedmont scrub & `z01` ridge trailhead |
| `c2_6` | 322 | 83/83 (100.0%) | 126/126 (100%) | Amanishah Nallah upper basin & stone-rubble depots |
| `c2_7` | 359 | 85/85 (100.0%) | 159/159 (100%) | Amanishah culvert crossing & water-tanker filling yards |
| `c3_5` | 120 | 7/7 (100.0%) | 38/38 (100%) | NE piedmont scrub & foothill stone enclosures |
| `c3_6` | 123 | 2/2 (100.0%) | 47/47 (100%) | Central-east scrub buffer & gravel connector |
| `c3_7` | 578 | 207/207 (100.0%) | 267/267 (100%) | Papad Hanuman approach & SE workshop quarter |
| `c4_5` | 351 | 129/129 (100.0%) | 138/138 (100%) | NE industrial/foothill yards bordering `z01` / `z06` |
| `c4_6` | 426 | 115/115 (100.0%) | 270/270 (100%) | East industrial connector bordering `z10` Jhotwara West |
| `c4_7` | 1,610 | 1,102/1102 (100.0%) | 408/408 (100%) | **Hero 2 — Dense Worker Basti & 4,036 m² East Freight Depot** |

---

## 4. Official QA Gate Output (`python3 tools/part2/qa_zones.py --zone z09`)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z09 — Sikar Road Industrial West
  OK   zone.json — manifest
  OK   c0_5 — 339 placements, coverage 100.0% (72/72), roads 111/111 (100%)
  OK   c0_6 — 991 placements, coverage 100.0% (190/190), roads 710/710 (100%)
  OK   c0_7 — 1145 placements, coverage 100.0% (286/286), roads 698/698 (100%)
  OK   c1_5 — 287 placements, coverage 100.0% (59/59), roads 108/108 (100%)
  WARN c1_6 — 936 placements, coverage 99.7% (287/288), roads 430/430 (100%)
       W  G2: demolition: b98 @ (-3453.7, -1248.6) 5.7x5.3 m, 1 floors — check dossier justification
  OK   c1_7 — 1251 placements, coverage 100.0% (383/383), roads 722/722 (100%)
  OK   c2_5 — 87 placements, no procedural buildings, roads 4/4 (100%)
  OK   c2_6 — 322 placements, coverage 100.0% (83/83), roads 126/126 (100%)
  OK   c2_7 — 359 placements, coverage 100.0% (85/85), roads 159/159 (100%)
  OK   c3_5 — 120 placements, coverage 100.0% (7/7), roads 38/38 (100%)
  OK   c3_6 — 123 placements, coverage 100.0% (2/2), roads 47/47 (100%)
  OK   c3_7 — 578 placements, coverage 100.0% (207/207), roads 267/267 (100%)
  OK   c4_5 — 351 placements, coverage 100.0% (129/129), roads 138/138 (100%)
  OK   c4_6 — 426 placements, coverage 100.0% (115/115), roads 270/270 (100%)
  OK   c4_7 — 1610 placements, coverage 100.0% (1102/1102), roads 408/408 (100%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         1
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
8925 placements — PASS (0 errors), 1 warning(s)
```

---

## 5. Live Visual QA Captures (`research/qa/part2-z09/`)

13 headless Chromium renders captured at `1280×720` against the live Next.js production server with temporary `zones.json` (removed immediately after capture), covering 2 hero chunks (`c0_7`, `c4_7`) and 2 regular chunks (`c0_6`, `c1_7`) across `day`, `golden`, and `night`, plus 1 aerial hero overview. Full per-shot metrics are in `research/qa/part2-z09/capture-stats.json`.

| Capture | Chunk | Time | Scene Mean | Sky / City | Severe Console Errors |
|---|---|---|---:|---:|---:|
| `c0_7_day.png` | `c0_7` (Hero 1) | 10:30 | 0.4464 | 0.5309 / 0.3722 | 0 |
| `c0_7_golden.png` | `c0_7` (Hero 1) | 17:23 | 0.3618 | 0.4365 / 0.2976 | 0 |
| `c0_7_night.png` | `c0_7` (Hero 1) | 21:17 | 0.0499 | 0.0230 / 0.0688 | 0 |
| `c0_7_aerial.png` | `c0_7` (Hero 1) | 10:30 | 0.5461 | 0.5309 / 0.5397 | 0 |
| `c4_7_day.png` | `c4_7` (Hero 2) | 10:30 | 0.5156 | 0.6995 / 0.3760 | 0 |
| `c4_7_golden.png` | `c4_7` (Hero 2) | 17:23 | 0.3354 | 0.3881 / 0.2875 | 0 |
| `c4_7_night.png` | `c4_7` (Hero 2) | 21:17 | 0.0528 | 0.0281 / 0.0703 | 0 |
| `c0_6_day.png` | `c0_6` (Regular 1) | 10:30 | 0.4383 | 0.5269 / 0.3670 | 0 |
| `c0_6_golden.png` | `c0_6` (Regular 1) | 17:23 | 0.3242 | 0.3656 / 0.2866 | 0 |
| `c0_6_night.png` | `c0_6` (Regular 1) | 21:17 | 0.0526 | 0.0239 / 0.0728 | 0 |
| `c1_7_day.png` | `c1_7` (Regular 2) | 10:30 | 0.5752 | 0.6994 / 0.4762 | 0 |
| `c1_7_golden.png` | `c1_7` (Regular 2) | 17:23 | 0.3561 | 0.3876 / 0.3226 | 0 |
| `c1_7_night.png` | `c1_7` (Regular 2) | 21:17 | 0.0453 | 0.0273 / 0.0584 | 0 |

---

## 6. Border Stitching & Honest Limitations

- **Neighbor Road Stitching (SPEC §8):** Road modules cover 100% of 10 m polyline samples right up to all four zone boundaries:
  - North (`z = -2000`, `z01` Nahargarh West Wilds): `c0_5`, `c1_5`, `c2_5`, `c3_5`, `c4_5` fringe collectors and ridge trails terminate cleanly within 2 m of the border.
  - South (`z = -800`, `z13` Sikar Road Bazaar Belt): RPA Road (`c0_7`), Vidyadhar Nagar Road (`c1_7`, `c2_7`, `c4_7`), and Papad Hanuman feeder (`c3_7`) stitch continuously across `z = -800`.
  - East (`x = -2000`, `z06` / `z10` Jhotwara West): `c4_5`, `c4_6`, `c4_7` east connectors stitch cleanly across `x = -2000`.
- **Honest Limitations:**
  1. **Planar road slabs on undulating terrain:** Catalog `roads.seg.*` pieces are horizontal rigid boxes without pitch-to-slope rotation; on steeper industrial slopes (e.g. `c0_7` rise toward `c0_6`), consecutive 10 m slabs show minor stepped transitions where terrain grade changes.
  2. **Single omitted micro-plot (`c1_6 b98`):** One 5.7×5.3 m 1-floor footprint at `(-3453.7, -1248.6)` is tightly hemmed in by adjacent roadway and workshop AABBs; leaving it as an open workshop loading apron avoids a G3a collision while maintaining 99.7% coverage in `c1_6` (99.97% zone-wide).
  3. **Catalog-only 3D massing:** Per §5 (no modifications to `index.json`), mega-warehouses (`40–80 m` footprints) are composed from multi-bay clusters of verified 3D catalog structures (`rooftop.structure.*`, `street.misc.cabin.*`, `walls_gates.*`) rather than custom monolithic 60 m warehouse meshes.
