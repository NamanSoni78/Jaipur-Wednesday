# Z29 Research Notes — Sanganer & Airport South (C-Scheme West / MI Road / Hasanpura / Ajmer Road Canvas)

> **Zone ID:** `z29` · **Rect:** `[5, 17, 9, 19]` · **Chunks (15 × 400 m):** `c5_17`–`c9_19`
> **World Bounds:** `x ∈ [-2000, 0] m`, `z ∈ [2800, 4000] m` · **Coverage Base:** 3,691 procedural footprints

---

## 1. Geographic & Canvas Reconciliation (Honest Ground Truth)

Inspecting the 15 owned chunks (`public/world/chunks/c5_17.json.gz` through `c9_19.json.gz`) and `public/world/landmarks.json` reveals the exact real-world OSM/Overture geography captured by the 8×8 km Jaipur Wednesday map box:
- **Lat/Lon span:** ~`26.913°N–26.917°N`, `75.790°E–75.808°E` — physically spanning **Hasanpura & Jaipur Junction approach (west)**, **Mirza Ismail Road & Chameliwala Market (north)**, **Ajmer Road, Acharya Shri Tulsi Setu (Ajmer Puliya) & Mission Compound (southwest/center)**, and **C-Scheme, Ashok Marg, Ahinsa Circle & Prithviraj Road (center-east/south)**.
- **Reconciliation with the Z29 Craft Brief:** We honor **100% of the real street names, real building footprints, and real landmarks** in the chunk data while weaving the **Sanganer artisan craft-town & transit-approach aesthetic** authentically into the real-world districts where Jaipur's craft-industrial and transit fabric actually lives:
  1. **Hasanpura, Station Road, Ram Mandir Road & Ajmer Puliya Fringe (`c5_17`, `c5_18`, `c5_19`, `c6_18`, `c6_19`):** Artisan-industrial craft lanes (block-printing workshops, handmade-paper drying yards, 200L blue HDPE dye drums, printed cloth drying lines from `soft_cloth.clothesline.*`, corrugated/RCC cargo godowns, and budget transit hotels facing Station Approach and Ajmer Puliya).
  2. **Mirza Ismail Road & Chameliwala Market (`c6_17`, `c7_17`, `c8_17`, `c9_17`):** Iconic Jaipur handicraft, silver, gem, and Sanganeri textile bazaar corridors — pink-plaster & terracotta colonnades, striped bazaar awnings (`soft_cloth.awning.*`), block-print curtain/saree displays (`soft_cloth.curtain.blockprint_sanganer.a`, `soft_cloth.display.*`), and warm/cool night lighting contrast.
  3. **Sagar Lake Tank & Mission Compound (`c7_18`):** Small tank ghat culture (`heritage.water.ghat.*`, `heritage.water.kund.*`) beside `Real Connect Church` and quiet neem-shaded lanes off Ajmer Road and Church Road.
  4. **C-Scheme, Amrapali Museum & Ahinsa Circle (`c7_19`, `c8_18`, `c8_19`, `c9_18`, `c9_19`):** Heritage craft-jewelry museum (`Amrapali Museum` at K-14/B Ashok Marg), colonial-modernist Civil Lines/C-Scheme cream & mint-sage bungalows (`#dfd3bc`, `#b5c2b2`), boutique textile studios, and leafy neem/amaltas avenues stitching cleanly into `z30` (Statue Circle & Central Park).

---

## 2. Real Landmarks in Z29 (Verified from `landmarks.json`)

| Landmark | Chunk | World `(x, z)` | Real-World Reference & Planned Composition |
|---|---|---|---|
| **Amrapali Museum** | `c8_18` | `(-615.3, 3269.9)` | Ground Floor K-14/B, Ashok Marg, Panch Batti, C-Scheme (est. 2018; 4,000+ Indian tribal & royal jewelry artifacts). Composition: sandstone ashlar & carved haveli pol entrance (`heritage.haveli.doorway.pol.a`), chhatri pavilion, arched facade bays, visible interior glass vitrines (`glass.showcase.museum.pedestal.a`, `glass.showcase.museum.table.a`), brass wall sconces, Persian rug, and neem courtyard. |
| **Real Connect Church** | `c7_18` | `(-912.6, 3349.3)` | Mission Compound / Church Road off Ajmer Road. Composition: lime-white & buff sandstone sanctuary with tall pointed arches (`heritage.arch.pointed.tall.a`), colonial fanlight windows (`windows.arch.colonial_fanlight.a`), arched deodar double doors, interior teak pew benches, heritage globe lamps, and compound gate. |
| **Sagar Lake, Jaipur** | `c7_18` | `(-997.2, 3543.2)` | Small urban tank/kund near Ajmer Road & Sardar Patel Road. Composition: stepped stone ghat (`heritage.water.ghat.steps.a`, `heritage.water.ghat.steps.corner.a`), ghat platform & chhatri (`heritage.water.ghat.chhatri.a`), aarti lamp pole (`heritage.water.ghat.aarti.pole.a`), kund retaining wall & lotus fountain, framed by arjuna/neem trees and drying cloth lines nearby. |
| **Full Gospel Church** | `c9_17` | `(-60.6, 3150.1)` | Near MI Road / Chameliwala Market / Ashok Marg edge. Composition: cream-stucco & chuna-white church facade with pointed arch entry, 8-lite French doors, colonial arched windows, interior seating, and heritage boundary wall with neem shade. |
| **Sevyam - Dr BRC Hospital Jaipur** | `c6_19` | `(-1348.1, 3710.3)` | 41 Mission Compound, Ajmer Road, near Ajmer Puliya / Acharya Shri Tulsi Setu (integrated natural medicine & clinic campus). Composition: cream/mint institutional wings, hospital double bumper doors (`doors.special.fire.hospital_bumper`), clinic waiting benches (`furniture.sofa.2seat_worn_clinic`, `furniture.chair.office_clinic_shell`), doctor & lab signage (`signage.biz.doctor.a`, `signage.biz.lab.a`), and parked 108 ambulance (`vehicles.ambulance.108.a`). |

---

## 3. Real Road Network (Extracted from `rd[].nm` across `c5_17`–`c9_19`)

- **Primary Arterials (4-lane / 2-lane wide, `w = 12–16 m`):**
  - `Mirza Ismail Road` / `Mirza Ismael Road` (49 segments across `c5_17`, `c6_17`, `c7_17`, `c8_17`, `c9_17`)
  - `Ajmer Road` (29 segments across `c6_18`, `c6_19`, `c7_17`, `c7_18`, `c8_17`)
  - `Sardar Patel Road` (29 segments across `c7_18`, `c7_19`, `c8_17`, `c8_18`)
  - `Prithviraj Road` (21 segments across `c7_19`, `c8_19`, `c9_19`)
  - `Ashok Marg` (20 segments across `c7_18`, `c8_18`, `c9_17`, `c9_18`)
  - `Station Road` & `Station Approach` (18 segments in `c5_17`, `c6_17`)
  - `Sansar Chandra Road` (12 segments in `c8_17`)
  - `Acharya Shri Tulsi Setu` / `Khasa Kothi Flyover` / `Flyover` (15 segments in `c5_17`, `c5_19`, `c6_17`, `c6_19`)
- **Collector, Craft-Lane & Market Streets (`w = 5–10 m`):**
  - `Hasanpura Road` (`c5_17`, `c5_18`, `c6_18`), `Sanjay Marg` (`c6_17`, `c6_18`, `c7_18`), `Chameliwala Market` (`c8_17`, `c9_17`), `Jalupura Road` (`c8_17`), `Ahinsa Circle` (`c9_17`, `c9_18`), `Harikisan Somani Marg` (`c6_18`, `c7_18`), `Church road` (`c7_17`, `c7_18`), `Park Street` (`c6_17`), `Ram Mandir Road` (`c5_17`), `Jacob Road` (`c5_19`).
- **C-Scheme Residential Avenues:**
  - `Lajpat Marg`, `Gokhale Marg`, `Subhash Marg`, `Sarojini Marg`, `Azad Marg`, `Banasthali Marg`, `Vinobha Marg`, `Tilak Marg`.

---

## 4. Visual & Material Discipline (`part1-w22-THEME.md`)

- **75% Warm Mineral Base / 15% Weathered Structural Neutrals / ≤10% Jewel Accents.**
- **Craft-Town & Industrial Lanes (Hasanpura / Station / Ajmer Puliya):** Raw precast RCC (`walls_gates.wall.precast_rcc.*`), kiln-red & soot brick (`walls_gates.wall.brick_red.*`), mixed repair patches (`walls_gates.wall.mixed_patch.*`), weathered pink plaster (`walls_gates.wall.pink_weathered.*`), punctuated by indigo/marigold/terracotta Sanganeri drying lines, blue 200L dye drums, and handcarts.
- **MI Road & Chameliwala Market:** Canonical/faded Jaipur pink (`walls_gates.wall.pink_fresh.*`, `walls_gates.wall.pink_weathered.*`, `walls_gates.wall.brick_painted.*`), white chuna trim, teak shutters, striped bazaar awnings, warm 2200K sodium streetlamps paired with 6000K cool interior shop lights.
- **C-Scheme Bungalow & Landmark Belt:** Civil Lines cream (`chuna_white`, `warm_ivory`, `mint_lime`), Aravalli buff & sandstone ashlar (`walls_gates.wall.sandstone_ashlar.*`), dusty olive neem & amaltas boulevard canopies (`dusty_olive`, `pre_monsoon_dry`).

---

## 5. Border Stitching Plan (SPEC §8)

- **North border (`z = 2800`, chunks `c5_17..c9_17` ↔ `z27` Ganga Jamuna & C-Scheme South):** Stitch `Station Road`, `Khasa Kothi Flyover`, `Sansar Chandra Road`, `Jalupura Road`, and `MI Road` feed roads within 2 m of `z = 2800`.
- **West border (`x = -2000`, chunks `c5_17..c5_19` ↔ `z28` Jaipur Junction South & Bhankrota):** Stitch `Station Road`, `Hasanpura Road`, `Ram Mandir Road`, and `Acharya Shri Tulsi Setu` within 2 m of `x = -2000`.
- **East border (`x = 0`, chunks `c9_17..c9_19` ↔ `z23` Walled City South & `z30` Statue Circle / Central Park):** Stitch `Mirza Ismail Road`, `Ashok Marg`, `Ahinsa Circle`, `Prithviraj Road`, and `Tilak Marg` within 2 m of `x = 0`.
- **South border (`z = 4000`, chunks `c5_19..c9_19`):** World south edge — terminate `Jacob Road`, `Ajmer Road`, `Sardar Patel Road`, `Prithviraj Road`, and `Subhash Marg` cleanly at `z = 4000` with village-fringe trees and compound walls.
