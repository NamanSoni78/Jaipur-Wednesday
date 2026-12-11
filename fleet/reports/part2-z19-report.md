# Part 2 Zone Report — Z19: Civil Lines & Sindhi Camp Approach

> **Zone ID:** `z19` · **Branch:** `part2/z19` · **Total Placements:** **12,374** across 10 chunks (`c5_12`–`c9_13`)
> **Procedural Building Coverage:** **5,196 / 5,198 (99.96%)** · **Road Coverage:** **100.0%** across all 10 chunks
> **Hard Gates:** `qa_zones.py --zone z19` **PASS (0 errors, 2 warnings)** · `npm run build` **PASS (exit 0)**

---

## 1. Research Summary

Before placing any assets, we inspected all 10 procedural chunks (`public/world/chunks/c{5..9}_{12..13}.json.gz`), `public/world/landmarks.json`, `fleet/reports/part1-w22-THEME.md`, and web sources on Civil Lines, Bani Park, SSG Pareek PG College, Sindhi Camp Bus Stand, and Purani Basti / Chandpole (`public/world/part2/z19/notes.md`).

- **Real Named Road Network Extracted from Chunk Data:**
  - **West (Shastri Nagar / Subhash Nagar / Bani Park / North Civil Lines):** `Shastri Nagar Road`, `Subhash Nagar`, `Parshwanath Marg`, `Nand Road`, `Shyam Marg`, `Ram Marg`, `Vidyadhar Nagar Road`, `Meera Marg`, `Vasudev Marg`, `Hathi Babu Marg`, `Jaipur Metro Orange Line (u/c)`.
  - **Central (Powerhouse / College / Sindhi Camp Approach):** `Powerhouse Road`, `Jhotbara Road` (Jhotwara Rd / Kanti Chandra Rd corridor).
  - **East (Purani Basti / Chandpole Edge):** `Bagruwalon Ka Rasta`, `Uniyaron Ka Rasta`, `Hanuman Ji Ka Rasta`, `Jai Lal Munshi Ka Rasta`, `Paliwalon Ka Rasta`, `Vishnu Marg`, `New Rambah Road`.
- **Landmarks & Urban Gradient:**
  - **Headgevar Circle (`c6_12`, `-1534.4, 828.7`):** Landscaped colonial roundabout park near the `z14` border on the Powerhouse Rd / Ram Marg approach.
  - **Colonial Church with Spire (`c5_13`, `Shyam Marg`):** 19-piece white-limestone colonial church with stepped spire and shaded churchyard.
  - **SSG Pareek PG College (`c7_13`, `Powerhouse Road` / `Jhotbara Road`):** Est. 1925/1955 institutional campus with cream-stucco and buff-sandstone arched wings, double iron gate, education hoardings, student scooters/bicycles, and courtyard neem/amaltas shade.
  - **Sindhi Camp Bus & Auto Approach (`c7_13` & `c8_13`):** Arterial bus bays, JCTSL bus shelters, auto-rickshaw & Vikram stands, staged RSRTC/Jaipur City buses, booking/ticket cabins, bank ATMs, chai/bhajiya stalls, and street-level shop interiors.
  - **Shri Radha Gopinath Ji Mandir (`c9_13`, `-22.5, 1391.0`):** 18-piece historic Gaudiya Vaishnava temple complex in Purani Basti (jagati plinth, steps, garbhagriha door, shikhara + amalaka kalash, ribbed mandapa dome, dhwaja stambha, deep stambh, bell frame, flanking haveli arcades, devotional interior puja chowkis & brass diyas, marigold toran, and courtyard peepal tree).

---

## 2. Approach & Multi-Agent Architecture

We split the 10-chunk zone into 5 cohesive 2-chunk neighborhood teams (`c5_12`/`c5_13`, `c6_12`/`c6_13`, `c7_12`/`c7_13`, `c8_12`/`c8_13`, `c9_12`/`c9_13`), anchored by shared read-only heightfield (`heightmap.bin` bilinear sampler), verified catalog lookup (`index.json` + recipe variants), and 3D AABB `SpatialGrid` validation.

1. **100% Catalog-First:** All 12,374 placements use existing verified objects from the 5,889-object catalog; no custom `handmade_z19` recipes were required (avoiding any `index.json` drift).
2. **District Material Gradient (Theme Bible):**
   - `c5_*` & `c6_*`: District 3 (Civil Lines) — chuna white, Civil Lines cream, mint sage, buff sandstone, Kota verandahs, alternating palm/kikar/neem/amaltas/gulmohar avenues, heritage globe lamps, parked Ambassadors.
   - `c7_*` & `c8_*`: Transitional institutional & Sindhi Camp transit fabric — cream/RCC/brick/mixed-patch facades, JVVNL overhead power transformers, bus bays & shelters, auto stands, and Nahargarh foothill canopy (`c8_12` — 344 vegetation placements).
   - `c9_*`: District 1 & 2 (Pink City Core / Bazaar Corridors) — Jaipur Pink fresh/weathered/peeling plaster, Dholpur/Karauli sandstone, haveli arcades, striped bazaar awnings, cycle rickshaws, hand-pulled thelas, heritage chhatri lamps, and street-level shop interiors.
3. **Zone-Wide Integration Pass:** After all 5 teams completed their chunks, we ran `qa_zones.py --zone z19` across the unified zone, resolved 7 cross-chunk seam road AABB overlaps (`c5`↔`c6` and `c7`↔`c8`), and normalized 493 AI-added `src: null` entries to `"new"`.

---

## 3. Placement Counts

### By Catalog Category (Total: 12,374)

| Category | Count | Role in Z19 |
|---|---:|---|
| `roads` | 4,419 | 1L/2L/4L asphalt segments, bus bays, Kota footpaths, surface patches (100% G4 coverage) |
| `walls_gates` | 2,388 | Compound walls, colonial/pink/brick/RCC facades, masonry pillars, bungalow & college gates |
| `interior_arch` | 1,406 | Arched institutional wings, double arcades, Mughal cusped arches, columns, interior walls |
| `theme` | 1,283 | Calibrated Jaipur Pink / Civil Lines cream / sandstone / weathering architectural surfaces |
| `vegetation` | 1,003 | Alternating palm/kikar/neem/amaltas/gulmohar/peepal/arjuna trees, hedges, flowerbeds, tulsi |
| `lights` | 680 | Heritage globe/chhatri posts, 2200K sodium cobras, high-mast transit floods, temple diyas |
| `heritage` | 518 | Headgevar chhatri, Radha Gopinath shikhara/plinth/stambhas, haveli arcades & pol portals |
| `vehicles` | 170 | RSRTC & Jaipur City buses, autos, Vikrams, Ambassadors, scooters, bicycles, cycle rickshaws, thelas |
| `market` | 149 | Chai/bhajiya/book stalls, ATM booths, cash counters, shop awnings & goods |
| `rooftop` | 115 | Stacked mumties, heritage pink chhats, parapets, utility bundles |
| `furniture` | 95 | Colonial verandah cane chairs, dhaba benches, shop seating, temple puja chowkis |
| `street` | 57 | JCTSL bus shelters, auto stands, ticket/dispatch cabins, cast-iron garden benches |
| `soft_cloth` | 34 | Striped bazaar awnings, marigold doorway torans, fabric canopies |
| `signage` | 30 | Education hoardings, bazaar shop boards, bus route & commercial signs |
| `power_infra` | 20 | JVVNL pole-mounted transformers, H-pole substations, feeder pillars on Powerhouse Rd |
| `windows` | 7 | Accent jharokhas & jaali window assemblies |

### By Chunk

| Chunk | Placements | Building Coverage (G2) | Road Coverage (G4) |
|---|---:|---:|---:|
| `c5_12` | 885 | 263/263 (100.0%) | 579/579 (100%) |
| `c5_13` | 1,235 | 284/284 (100.0%) | 746/746 (100%) |
| `c6_12` | 1,029 | 275/275 (100.0%) | 659/659 (100%) |
| `c6_13` | 1,066 | 292/292 (100.0%) | 442/442 (100%) |
| `c7_12` | 1,636 | 926/926 (100.0%) | 787/787 (100%) |
| `c7_13` | 1,379 | 595/595 (100.0%) | 760/760 (100%) |
| `c8_12` | 1,246 | 614/616 (99.7%) | 308/308 (100%) |
| `c8_13` | 949 | 406/406 (100.0%) | 516/516 (100%) |
| `c9_12` | 1,425 | 736/736 (100.0%) | 719/719 (100%) |
| `c9_13` | 1,524 | 805/805 (100.0%) | 661/661 (100%) |

---

## 4. Gate Output

```text
python3 tools/part2/qa_zones.py --zone z19
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         2
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
12374 placements — PASS (0 errors), 2 warning(s)
```

`npm run build` exited `0` (Next.js 16.5.1 Turbopack production build + TypeScript check, 0 errors).

---

## 5. Visual QA Captures (`research/qa/part2-z19/`)

12 headless WebGL `/objectlab` captures (0 console/page errors; metadata in `research/qa/part2-z19/capture-stats.json`):
- **Hero Chunk `c6_12` (Headgevar Circle — `heritage.chhatri.baradari.a`):** `01-hero-c6_12-headgevar-chhatri-day.png`, `02-...-golden.png`, `03-...-night.png`
- **Hero Chunk `c9_13` (Radha Gopinath Mandir — `heritage.temple.shikhara.medium.a`):** `04-hero-c9_13-gopinath-shikhara-day.png`, `05-...-golden.png`, `06-...-night.png`
- **Regular Chunk `c5_13` (Civil Lines / Shyam Marg — `vehicles.car.ambassador.classic.a`):** `07-reg-c5_13-civillines-ambassador-day.png`, `08-...-golden.png`, `09-...-night.png`
- **Regular Chunk `c8_13` (Sindhi Camp Bus Approach — `vehicles.bus.city.rsrtc.a`):** `10-reg-c8_13-sindhicamp-rsrtc-bus-day.png`, `11-...-golden.png`, `12-...-night.png`

---

## 6. Border Stitching & Edge Decisions

- **North (`z = 800` ↔ `z14` Nahargarh Fort & Jhotwara East):** `Shastri Nagar Road`, `Subhash Nagar`, `Powerhouse Road`, and `Bagruwalon Ka Rasta` terminate within ≤2 m of `z = 800`.
- **West (`x = -2000` ↔ `z18` Science Park & Railway North Yards):** `Subhash Nagar`, `Parshwanath Marg`, `Shyam Marg`, `Meera Marg`, and `Hathi Babu Marg` terminate within ≤2 m of `x = -2000`.
- **East (`x = 0` ↔ `z20` Chandpole & West Walled City):** `Bagruwalon Ka Rasta`, `Uniyaron Ka Rasta`, `Hanuman Ji Ka Rasta`, and `Paliwalon Ka Rasta` terminate within ≤1.51 m of `x = 0`. `Radha Gopinath Mandir` sits at `x = -22.5` (fully inside `c9_13`).
- **South (`z = 1600` ↔ `z26` Ajmer Road & Science Park / `z27` Ganga Jamuna & C-Scheme South):** `Shastri Nagar Road`, `Meera Marg`, `Jhotbara Road`, `Powerhouse Road`, and `Vishnu Marg` terminate within ≤2 m of `z = 1600`.

---

## 7. Candid Weaknesses & Orchestrator Notes

1. **Two Demolished Footprints in `c8_12` (`b540` & `b597`):** Left intentionally unbuilt (2 G2 warnings, 99.7% chunk coverage) because both sit on steep foothill slopes tightly hemmed by road/canopy clearances where placing a facade shell would have caused G3a AABB overlap; documented in `dossier.md`.
2. **Modular Building Massing:** Because the Part 1 catalog consists primarily of 1–5 m modular wall panels, arcades, gates, and heritage pavilions (rather than full 10×10 m monolithic building blocks) and G3a prohibits overlapping AABBs outside `walls_gates`/`interior_arch` vertical stacks, individual residential footprints are represented by single-bay or vertically stacked facade/arcade/theme shells plus street-frontage props rather than enclosed 4-wall boxes. A polish pass (Work Orders 31–35) could add deeper roof-slab caps if full enclosed silhouettes are desired from aerial altitude.
3. **Visual QA Scope:** The 12 captures verify key Z19 catalog hero & regular-chunk objects in `/objectlab` across day/golden/night lighting; full in-world flythrough verification awaits the orchestrator's merge-time `public/world/part2/zones.json` generation.
4. **Border Coordination:** `z14`, `z18`, `z20`, `z26`, and `z27` agents should check road segments within 2 m of the shared boundary seams at merge time in case an end-cap segment overlaps a Z19 border road module by >2 cm.
