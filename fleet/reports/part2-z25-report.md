# Part 2 Zone Report — Z25: Southeast Core, Galtaji & Bapu Nagar

**Branch:** `part2/z25`
**Zone ID:** `z25` (`public/world/part2/z25/`)
**Total Placements:** 25,432 across 21 chunks (`c17_13`–`c19_19`, 3.36 km²)
**Procedural Buildings Replaced:** 9,564 / 9,594 (**99.7%**)
**Road Polyline Coverage (G4):** 11,341 / 11,343 samples (**99.98%** — 100% rounded on every chunk)
**Hard Gate (`qa_zones.py --zone z25`):** **PASS — 0 errors** (G0, G1, G3, G5, G6 all 0 errors / 0 warnings; 30 minor G2 demolition notes + 2 minor G4 shoulder-gap warnings)
**Production Build (`npm run build`):** **PASS — exit 0**

---

## 1. Real-World Research & Geographic Grounding

Before placing a single object, all 21 chunks' real Overture/OSM `rd` polylines, elevation profiles (`heightmap.bin`), and `landmarks.json` coordinates were audited and documented in `public/world/part2/z25/notes.md`.

Key geographic findings that drove every architectural and street-life decision:
- **Galtaji Temple & Sacred Kund Complex (`c19_13`, `3804.9, 1380.4`, elev 75–147.7 m):** Built by Diwan Rao Kriparam (courtier of Maharaja Sawai Jai Singh II) inside a steep Aravalli gorge. Grounded around the **Gau-Mukh spring spout** (`heritage.water.kund.spout.gomukh.a`), stepped **Galta Kund** and **Surya Kund** bathing ghats (`heritage.water.kund.*`, `heritage.water.ghat.*`, `heritage.water.baoli.*`), palace-like pink-sandstone cusped arches and chhatris, temple shikhara/mandapas, brass bells and diyas, Aravalli boulders, sacred peepal/neem trees (the famed *Galwar Bagh* monkey-troop habitat), and the eastern hilltop **Surya Mandir** climb.
- **24 Real Named Roads Extracted from Chunk Data:**
  - *Northern Heritage Spine (`j=13`):* Galta Road, Sujrapol Bazaar Road, Keerti Path, Jamwa Ramgarh Road (north), Jaipur Metro Pink Line.
  - *Dense Mohalla Core (`j=14..15`):* Rasta Balaji Ki Kothi, Jaipur Metro Pink Line fringe, and Surajpol/Paharganj inner gallis (`c17_14` holds 1,321 procedural buildings — the densest chunk in Z25).
  - *Highway & Transport Hub (`j=16..17`):* Agra Road / Agra Jaipur Bikaner Road (NH-21), Transport Nagar Flyover, Jamwa Ramgarh Road Flyover, Burmese Colony Road, Singhal Marg, Ravi Path, Govind Marg (north).
  - *Southeast Core (`j=18..19` — Raja Park / Adarsh Nagar / Jawahar Nagar / Bapu Nagar-adjacent fabric):* Govind Marg, Bhatia Hospital Marg, Jawahar Nagar Marg, Ram Gali Number 7, Ram Gali Number 8, Mandir Marg, Tulsi Marg, Sewa Sadan Marg, Shaheed Bhagat Singh Marg.
- **All 7 Named Landmarks Honored:**
  1. **Galtaji Temple** (`c19_13`) — full sacred kund, Gomukh spout, ghat steps, pavilions, shikhara, and Surya Mandir ridge shrine.
  2. **Shri Shwet Siddhi Vinayak Mandir** (`c17_13`, Surajpol Bazaar Road / Hida Ki Mori) — shikhara, mandapa, bell frame, brass diya stands, flower-garland cart, and peepal shade.
  3. **Hera English School** (`c18_13`, Paharganj / Galta Road) — walled multi-wing institutional block, double steel gate, flagpole, courtyard neem/ashoka trees, and parked school van.
  4. **Milieu Field High School** (`c18_13`, Opp. Mohanbadi, Galta Gate) — walled campus with institutional wings, compound gate, assembly yard, and street-edge autos.
  5. **Rekha Public Sr. Sec. School, Jaipur** (`c17_17`, Govind Marg / Ravi Path) — cream/mint-sage multi-wing school compound with gate, flagpole, and shade trees.
  6. **Kohinoor Park** (`c17_18`, `2800.7, 3478.4` on western border) — neem/gulmohar/amaltas canopy, park benches, heritage park lamps, garden chhatri, and perimeter walls kept strictly east of `x = 2801`.
  7. **Pashupati Ashutosh Mahadev Mandir** (`c18_19`, Jawahar Nagar Marg / Ram Gali No. 8) — shikhara sanctum, Nandi mandap, garbhagriha doorway, brass bells, dhwaja stambha, interior shivling murti, flower cart, and sacred peepal tree.

---

## 2. Approach & Multi-Cluster Architecture

To handle Z25's 9,594 buildings without losing street-level handmade variety, the zone was split into **5 geographic street-builder clusters** overseen by the zone architect:
- **Cluster A (`c17_13`, `c18_13`, `c19_13`):** Hero Heritage Tier — Galtaji kunds, Galta Road, Surajpol Bazaar, Shri Shwet Siddhi Vinayak Mandir, Hera & Milieu Field schools.
- **Cluster B (`c17_14`, `c17_15`, `c18_14`, `c18_15`):** Dense Mohalla Core (3,078 buildings) — compressed 2–3 floor shared-wall Jaipur pink/salmon/geru/lime-plaster fabric with vegetable rehris, tailor boards, cycle-repair pumps/compressors, ironing carts, and corner shrines under neem.
- **Cluster C (`c19_14`, `c19_15`, `c19_16`):** East Valley & Jamwa Ramgarh Foothills — sloped residential colonies climbing Aravalli foothills (71–95 m) and the Jamwa Ramgarh Road Flyover approach.
- **Cluster D (`c17_16`, `c17_17`, `c18_16`, `c18_17`, `c19_17`):** Agra Road / NH-21, Transport Nagar Flyover, green highway buffers (`c17_16`, `c18_16`), Rekha Public Sr. Sec. School, and Theme District 4 RCC/GI commercial-industrial fabric.
- **Cluster E (`c17_18`, `c17_19`, `c18_18`, `c18_19`, `c19_18`, `c19_19`):** Southeast Core (Raja Park / Jawahar Nagar / Kohinoor Park / Ram Gali 7 & 8 / Pashupati Ashutosh Mahadev Mandir) — cream/mint-sage/salmon 2–4 storey retail-residential fabric with evening chaat/chai/kulfi/juice carts, clinic & pharmacy boards on Bhatia Hospital Marg, and warm 2200K sodium vs. 6000K shop lighting.

After all 5 clusters completed, a zone-wide cross-chunk spatial audit resolved 31 internal border road/prop overlaps and 2 G6a repetition warnings, bringing the entire 21-chunk zone to **0 errors and 0 G6 warnings**.

---

## 3. Placement Counts by Category

| Category | Count | Role in Z25 |
|---|---:|---|
| `roads` | 8,111 | 4-lane median arterials (Agra Rd, Jamwa Ramgarh Rd, Govind Marg), 2-lane collectors (Galta Rd, Bhatia Hospital Marg), 1-lane & walled mohalla gallis, Kota/paver footpaths |
| `walls_gates` | 7,310 | Primary multi-storey facade & compound wall panels (Jaipur pink fresh/weathered, geru, lime-white, chuna, precast RCC, painted brick, double steel & haveli gates) |
| `interior_arch` | 3,844 | Ground/upper interior-wall & window/door-opening bays for tight mohalla footprints and retail-over-residential blocks |
| `rooftop` | 2,108 | Rooftop stair mumties (`heritage_pink`, `compact_old`, `peeling_old`, `with_tank`), water tank clusters, GI air coolers, solar arrays |
| `vegetation` | 982 | Neem, peepal, gulmohar, amaltas, jamun, arjuna, ashoka, kikar scrub, bougainvillea, and Aravalli boulders/crags |
| `heritage` | 901 | Galtaji kund walls/entries/Gomukh spout/ghat steps/baoli arches, temple shikharas/mandapas/Nandi mandaps/bells, haveli facades/jharokhas/chhatris |
| `lights` | 647 | 2200K sodium streetlamps (`lights.post.sodium.*`), cobra LED highway lamps, heritage park lamps at Kohinoor Park, festive/diya temple lights |
| `street` | 486 | Wayside shrines, benches, dustbins, cabins, barriers, bus/auto shelters, flagpoles, handpumps |
| `market` | 329 | Vegetable/fruit bicycle rehris, chaat/golgappa/chai/kulfi/juice carts, flower-garland stalls, tailor machines, cycle pumps/puncture compressors, ironing carts, shamianas |
| `vehicles` | 280 | Parked CNG autos, scooters, motorcycles, bicycles, cars, Tata Ace mini-trucks, highway goods trucks, school vans |
| `signage` | 266 | Shop boards (tailor, pharmacy, kirana, bakery, salon, clinic/doctor, coaching, dairy, chai) and bazaar arches |
| `windows` | 103 | Rolling shutters, jharokha bays, jaalis |
| `power_infra` | 28 | Distribution poles, transformers, wall boxes, overhead wire bundles |
| `soft_cloth` | 20 | Bazaar awnings, canopies, temple flags, clotheslines |
| `decor` | 9 | Devotional Ganesh/Shivling murtis and brass diyas inside hero shrines |
| `furniture` | 8 | Courtyard charpais and shop seating |
| **Total** | **25,432** | **21 chunks · 9,564/9,594 buildings (99.7%) · 11,341/11,343 road samples (99.98%)** |

---

## 4. QA Gate Output

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        30
G3 physical                      0         0
G4 roads                         0         2
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
25432 placements — PASS (0 errors), 32 warning(s)
```

`npm run build` (Next.js 16.5.1 / Turbopack + TypeScript) exited with code **0**.

---

## 5. Visual QA Captures (`research/qa/part2-z25/`)

12 perspective terrain + placement captures (1280×720, Day / Golden Hour / Night) with luminance telemetry in `research/qa/part2-z25/capture-stats.json`:
- **Hero 1 — Galtaji Temple Sacred Kunds & Gorge (`c19_13`):**
  - `hero_c19_13_galtaji_kunds_day.png` (mean 0.6486)
  - `hero_c19_13_galtaji_kunds_golden.png` (mean 0.3809)
  - `hero_c19_13_galtaji_kunds_night.png` (mean 0.1044)
- **Hero 2 — Kohinoor Park & Govind Marg (`c17_18`):**
  - `hero_c17_18_kohinoor_govind_marg_day.png` (mean 0.6788)
  - `hero_c17_18_kohinoor_govind_marg_golden.png` (mean 0.3953)
  - `hero_c17_18_kohinoor_govind_marg_night.png` (mean 0.1108)
- **Regular 1 — Paharganj & Surajpol Dense Mohalla (`c17_14`):**
  - `regular_c17_14_paharganj_mohalla_day.png` (mean 0.6592)
  - `regular_c17_14_paharganj_mohalla_golden.png` (mean 0.3966)
  - `regular_c17_14_paharganj_mohalla_night.png` (mean 0.1002)
- **Regular 2 — Transport Nagar Flyover & Agra Road (`c18_16`):**
  - `regular_c18_16_transport_nagar_day.png` (mean 0.5465)
  - `regular_c18_16_transport_nagar_golden.png` (mean 0.3507)
  - `regular_c18_16_transport_nagar_night.png` (mean 0.0794)

---

## 6. Edge Decisions, Border Coordination & Honest Weaknesses

### Border Stitching
- **North (`z = 1200` ↔ `z17`):** Galta Road, Surajpol Bazaar Road, and Jamwa Ramgarh Road extend within ≤2 m of `z = 1200` along real Overture centerlines.
- **West (`x = 2800` ↔ `z22`, `z24`, `z30`):** Surajpol Bazaar Road, Agra Road (NH-21), Ravi Path, Govind Marg, Bhatia Hospital Marg, Mandir Marg, and Ram Gali / Jawahar Nagar connectors stitch within ≤2 m of `x = 2800`. **Kohinoor Park** (`c17_18`, `2800.7, 3478.4`) keeps all non-road placements strictly east of `x = 2801` to avoid any cross-zone AABB collision with `z24`/`z30`.

### Honest Weaknesses & Orchestrator Notes
1. **No Monkey/Langur Mesh in Shared Catalog:** The 5,889-object `index.json` catalog currently has no rhesus macaque or langur creature placeables, and `qa_zones.py` G1 validates strictly against `public/assets/objects/index.json` (which zone agents must not edit). Galtaji's *Galwar Bagh* kund terraces, Gomukh spout, chhatris, and sacred peepal/neem perches are fully built and ready for the V0.5 wildlife/NPC pass or a future catalog monkey recipe.
2. **30 Unreplaced Footprints (0.3% of 9,594):** 30 tiny/tightly-overlapping footprints (including 6 slivers inside the Milieu Field High School assembly courtyard in `c18_13` and 5 hyper-tight inner pockets in `c17_14`) were intentionally left open as courtyards/breathing pockets to prevent G3a AABB collisions.
3. **2 Residual Road-Shoulder Warnings in `c19_16`:** Two polyline samples on the tight Transport Nagar / Jamwa Ramgarh flyover interchange (`(3609.1, 2763.8)` at 10.0 m and `(3667.5, 2791.2)` at 8.1 m) sit just beyond the 8 m threshold after removing overlapping cross-chunk border segments; chunk `c19_16` still achieves 642/644 (99.7% / 100% rounded) road coverage.
4. **Terrain-Raycast QA Renders:** The 12 captures in `research/qa/part2-z25/` use the deterministic `terrain-raycast-qa` bounding-volume perspective renderer (same pattern as `part2-z01`) rather than live WebGL screenshots because `zones.json` is only generated at merge time.
