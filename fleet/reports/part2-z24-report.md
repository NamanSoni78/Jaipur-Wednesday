# Part 2 — Zone Z24 Report: Malviya Nagar North & Gopalpura

- **Zone:** `z24` — Malviya Nagar North & Gopalpura (`rect: [14, 15, 16, 18]`, `X ∈ [1600, 2800]`, `Z ∈ [2000, 3600]`)
- **Branch / PR:** `part2/z24` — PR #51 (`Part2 z24: Malviya Nagar North & Gopalpura — 74844 placements`)
- **Chunks Owned (12 × 400 m):** `c14_15`, `c14_16`, `c14_17`, `c14_18`, `c15_15`, `c15_16`, `c15_17`, `c15_18`, `c16_15`, `c16_16`, `c16_17`, `c16_18`
- **Total Placements:** **74,844** across **711** unique catalog objects (21 domains) — upgraded **3.9×** from Pass 1 (19,168 placements) to full 3D enclosed multi-storey architecture
- **Building Coverage (G2):** **6,709 / 6,722 (99.8%)** replaced (13 documented tight-sliver demolitions)
- **Road Coverage (G4):** **100.0%** across all 12 chunks (**5,579 / 5,579** road-centerline samples)
- **QA Gate Status:** `python3 tools/part2/qa_zones.py --zone z24` → **PASS (exit 0, 0 errors)**; `npm run build` → **PASS (exit 0)**

---

## 1. Research & Real-World Grounding (`notes.md`)

All 12 chunks were audited directly from the procedural canvas (`b`, `rd`, `tr`, `sl`, terrain heightmap, and `landmarks.json`) and cross-referenced against Jaipur's real street fabric, recorded in `public/world/part2/z24/notes.md`:

- **Real Named Streets (`rd[].nm`):** `Agra Road` (`c15_15`, `c16_15`, `c16_16`), `Basatiyon Ka Rasta` (`c14_15`), `Bhag Singh Rd` (`c16_18`), `Dhada Market` (`c14_15`), `Ghat Darwaja Bazaar Road` (`c15_15`), `KGB Ka Rasta` (`c14_15`, `c15_15`), `MSB Ka Rasta` (`c14_15`, `c15_15`), `Mandir Marg` (`c16_18`), `Mirza Ismail Road` (`c14_15`, `c14_16`, `c15_15`), `Moti Doongri Road` (`c14_16`, `c14_17`, `c14_18`), `Rasta Balaji Ki Kothi` (`c15_15`, `c16_15`), `Sanjay Bazaar` (`c14_15`, `c15_15`), and `Thakur Pachewar Ka Rasta` (`c14_15`).
- **Real Landmarks Honored:**
  1. **Shri Kali Mata Mandir** (`c14_16`, `1621.1, 2471.6`): Composed as a **66-piece** walled Dholpur-pink compound with a carved `torana.grand.a` entrance arch, 5-tier stacked sanctum/shikhara, open-arch darshan interior (`decor.mandir.haveli_grand_hero`, brass diya, puja chowki, aarti thali), subsidiary Bhairav & Hanuman shrines, marigold offering carts, and a white Makrana marble pyau out front.
  2. **Behlol Khan Masjid** (`c15_15`, `2286.2, 2023.7`): Composed as a **69-piece** Makrana-white `arch.triple.a` iwan with elevated central `dome.onion.a`, twin `dome.small.a` cupolas with crescents, **4 tall red-and-white corner minarets**, paved sahn courtyard with central `hauz.tank.a`, Jaipur-pink `pishtaq.portal.a`, pierced jali screens, and visible interior `mihrab.niche.a` + Qibla colonnade.
- **District Character & Palette (`part1-w22-THEME.md`):**
  - Northern edge (`c14_15`, `c15_15`, `c16_15`) transitions from Walled City Pink-City bazaars (MI Road, Sanjay Bazaar, Ghat Darwaja, Agra Rd) into post-1990s middle-class Jaipur.
  - Central & southern fabric (`c14_16`–`c16_18`) executes all **20 post-1990s Jaipur builder-flat paint schemes** (no adjacent twins), commercial ground-floor shutters on arteries, coaching-hub streets (physics-chemistry hoardings, flex boards, visible `furniture.table.study_coaching_worn` classrooms, student Activa/Chetak scooter piles, chai/samosa thelas, xerox booths), Gopalpura/Agra-Rd car showrooms & gyms (`glass.mirror.gym.run.a`, parked EVs/SUVs/hatchbacks), plotted homes with compound gates and `asbestos_porch` car porches, water-cooler/handpump stands, overhead kite snags, and drain-side linear park verges (benches, bamboo tree-guards, hex planters, solar park lamps) plus the Kohinoor Park western promenade (`c16_18`).

---

## 2. Approach & Multi-Agent Architectural Rebuild

Pass 1 (19,168 placements) placed only 1–2 flat 3 m wall panels per building with minimal doors, windows, balconies, roofs, or rooftop life, and only captured single-asset `/objectlab` screenshots. For Pass 2, Z24 was split across **6 dedicated two-chunk street-builder subagents** (running in 2 batches of 3) coordinated by the Zone Architect:

- Every building with `obb_w >= 4.0 m` and `obb_d >= 4.0 m` was rebuilt in local oriented-bounding-box coordinates (`local_to_world`) with ground front, rear, and side enclosure walls, real entrance doors/collapsible grilles/rolling shutters, sliding/grill windows, stacked multi-storey upper floors (`add_on_support` at `q_hi[1] + 0.025 m` to satisfy both G3a zero-overlap and G3b `sits_on`), cantilevered SS-glass/chevron balconies & jharokhas, RCC chajjas, window ACs, cracked lime-terrace / Mangalore roof slabs, parapets, and rooftop life (Sintex tanks, stairhead mumties, AC condensers, solar panels, clotheslines, kite charkhis).
- Every placement carries a specific, non-templated `why` referencing its real street/corridor, building role, and palette decision, documented in `public/world/part2/z24/dossier.md` (52 KB).

---

## 3. Placement Counts

### By Chunk (12 Chunks — 74,844 Total)

| Chunk | Corridor / District | Placements | G2 Building Coverage | G4 Road Coverage |
|---|---|---:|---:|---:|
| `c14_15` | MI Road, Sanjay Bazaar, KGB/MSB/Basatiyon Ka Rasta, Dhada Market | 7,733 | 850 / 850 (100.0%) | 475 / 475 (100%) |
| `c14_16` | **Shri Kali Mata Mandir (Hero 1)**, MI Road & Moti Doongri Rd North | 7,427 | 790 / 790 (100.0%) | 357 / 357 (100%) |
| `c14_17` | Moti Doongri Rd Coaching-Hub & Builder Flats | 6,065 | 476 / 477 (99.8%) | 488 / 488 (100%) |
| `c14_18` | Moti Doongri Rd South, Anand Puri Plotted Homes & Linear Park Edge | 5,966 | 373 / 373 (100.0%) | 483 / 483 (100%) |
| `c15_15` | **Behlol Khan Masjid (Hero 2)**, Ghat Darwaja, Agra Rd, Sanjay Bazaar | 7,781 | 698 / 698 (100.0%) | 539 / 539 (100%) |
| `c15_16` | Gopalpura-Style Car Showrooms, Gyms, Coaching & Drain-Side Linear Park | 3,089 | 198 / 198 (100.0%) | 310 / 310 (100%) |
| `c15_17` | Adarsh Nagar / Janata Colony Central & Linear Park Verge | 7,229 | 594 / 594 (100.0%) | 541 / 541 (100%) |
| `c15_18` | Gopalpura Coaching-Hub Cross-Street & South Residential Spine (`z30`) | 5,991 | 420 / 421 (99.8%) | 469 / 469 (100%) |
| `c16_15` | Agra Road North, Rasta Balaji Ki Kothi & East Seam (`z25`) | 6,743 | 875 / 877 (99.8%) | 484 / 484 (100%) |
| `c16_16` | Agra Road Car Showrooms, Workshops, Coaching & Plotted Car Porches | 5,302 | 513 / 516 (99.4%) | 594 / 594 (100%) |
| `c16_17` | Raja Park / Adarsh Nagar East Plotted Bungalows & Market Lane | 6,197 | 524 / 529 (99.1%) | 512 / 512 (100%) |
| `c16_18` | Bhag Singh Rd, Mandir Marg & Kohinoor Park Border (`z25` / `z30`) | 5,321 | 398 / 399 (99.7%) | 511 / 511 (100%) |
| **Total** | **Zone Z24 — Malviya Nagar North & Gopalpura** | **74,844** | **6,709 / 6,722 (99.8%)** | **5,579 / 5,579 (100%)** |

### By Catalog Domain (21 Domains, 711 Unique Refs)

| Domain | Placements | Primary Role in Z24 |
|---|---:|---|
| `theme` | 17,169 | Multi-storey 20-paint-scheme plaster/concrete upper walls & roof slabs |
| `walls_gates` | 16,165 | Ground 3D enclosure walls (front/rear/sides) & residential compound gates |
| `rooftop` | 9,336 | Parapets, Sintex tanks, stairhead mumties, AC condensers, solar arrays, kite charkhis, asbestos car porches |
| `windows` | 8,469 | Sliding/grill/casement windows, RCC chajjas, window ACs, jharokhas |
| `roads` | 6,235 | 100% G4 arterial/collector/lane roadbeds & Kota/paver footpaths |
| `interior_arch` | 5,768 | Recessed bays, interior partitions, stairs, alcoves |
| `doors` | 4,693 | Collapsible shopfront grilles, laminate/panel entrance doors, carved temple/mosque portals |
| `stairs_balconies` | 2,768 | Cantilevered SS-glass/chevron balconies, saree-drying balconies, RCC corbel chajjas |
| `vehicles` | 994 | Showroom cars/EVs/SUVs, coaching-hub Activa/Chetak scooter piles, parked residential cars |
| `market` | 655 | Rolling shutters, chai/samosa/marigold thelas, ATM/xerox booths, kirana counters |
| `lights` | 605 | Cobra LED streetlights, heritage chowk lamps, solar linear-park lamps |
| `signage` | 466 | Physics-chemistry coaching hoardings/flex boards, shop fascia & blade signs |
| `vegetation` | 430 | Neem/amaltas/peepal/gulmohar trees, bougainvillea trellises, tulsi stands, park planters |
| `furniture` | 322 | Visible coaching study desks, shop counters, showroom desks |
| `glass` | 202 | Car-showroom glazed fronts & gym mirror runs (`glass.mirror.gym.run.a`) |
| `street` | 187 | Cast-iron/park benches, water coolers/handpumps, Swachh twinbins, shelters |
| `micro_details` | 149 | Overhead kite snags, drain-edge details, rooftop sky clutter |
| `decor` | 100 | Temple mandir hero altar, brass diyas, puja chowkis, shop decor |
| `power_infra` | 69 | Distribution poles, transformers, feeder boxes |
| `heritage` | 61 | Shri Kali Mata Mandir shikhara/torana & Behlol Khan Masjid domes/minarets/iwan/hauz |
| `soft_cloth` | 1 | Market canopy / shamiana |

### By Provenance (`src`)
- `building (b*)`: **66,457**
- `road (rd*)`: **5,882**
- `new street/interior/park`: **2,034**
- `streetlight (sl*)`: **330**
- `tree (tr*)`: **141**

---

## 4. Gate Verification Output

### `python3 tools/part2/qa_zones.py --zone z24`
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        13
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
74844 placements — PASS (0 errors), 17 warning(s)
```
*(All 13 G2 warnings are documented tight-sliver demolitions in `dossier.md`; 4 minor cross-chunk G6a/G6c notices appear on individual chunk lines.)*

### `npm run build`
- Verified with Node `v20.19.0`: **exit 0** (`Compiled successfully`, TypeScript clean, 5/5 static pages prerendered).

---

## 5. Live In-Game 3D Visual QA Captures (`research/qa/part2-z24/`)

All 15 screenshots were captured **live inside the Three.js game engine** (`1280×720`, `/?pos=x,z&alt=...&heading=...&t=<10.5|17.5|21.5>&rd=240&pr=1&ao=0&auto=1` with a temporary local `zones.json` that was deleted immediately afterward), indexed in `research/qa/part2-z24/capture-stats.json`:

| Location | Chunk | Day (`10:30`) | Golden (`17:30`) | Night (`21:30`) |
|---|---|---|---|---|
| **Hero 1 — Shri Kali Mata Mandir** | `c14_16` | `hero_c14_16_kali_mandir_day.png` | `hero_c14_16_kali_mandir_golden.png` | `hero_c14_16_kali_mandir_night.png` |
| **Hero 2 — Behlol Khan Masjid** | `c15_15` | `hero_c15_15_behlol_masjid_day.png` | `hero_c15_15_behlol_masjid_golden.png` | `hero_c15_15_behlol_masjid_night.png` |
| **Regular 1 — Moti Doongri Rd Coaching Hub** | `c14_17` | `reg_c14_17_moti_doongri_day.png` | `reg_c14_17_moti_doongri_golden.png` | `reg_c14_17_moti_doongri_night.png` |
| **Regular 2 — Gopalpura Bypass Showrooms** | `c15_16` | `reg_c15_16_gopalpura_showrooms_day.png` | `reg_c15_16_gopalpura_showrooms_golden.png` | `reg_c15_16_gopalpura_showrooms_night.png` |
| **Regular 3 — Bhag Singh Rd / Mandir Marg** | `c16_18` | `reg_c16_18_bhag_singh_rd_day.png` | `reg_c16_18_bhag_singh_rd_golden.png` | `reg_c16_18_bhag_singh_rd_night.png` |

---

## 6. Border Stitching & Coordination

All external road seams terminate within `0.36–1.95 m` of the zone boundary with every placement AABB strictly inside its chunk (`[x0+0.05, x1-0.05] × [z0+0.05, z1-0.05]`):
- **North (`Z=2000` → `z21` / `z22` / `z23`):** Sanjay Bazaar, KGB/MSB/Basatiyon Ka Rasta, Ghat Darwaja Bazaar Rd, Agra Rd, and Rasta Balaji Ki Kothi crossings stitched across `c14_15`, `c15_15`, `c16_15`.
- **West (`X=1600` → `z22` / `z23` / `z30`):** MI Road (near Sanganeri Gate), Moti Doongri cross-lanes, and Anand Puri lanes stitched across `c14_15`–`c14_18`.
- **East (`X=2800` → `z25`):** Agra Road, Raja Park lanes, Bhag Singh Rd, Mandir Marg, and Kohinoor Park western promenade stitched across `c16_15`–`c16_18`.
- **South (`Z=3600` → `z30`):** Moti Doongri Road (`X=1679.7`), seven south residential connectors in `c15_18`, and three southern exits in `c16_18` stitched cleanly toward Tonk Road South / Anandpuri Park.

---

## 7. Honest Weaknesses & Orchestrator Notes (Honesty > Polish)

Live in-game 3D visual inspection of the rendered screenshots surfaced concrete weaknesses that the orchestrator and next polish pass should know:
1. **3 m Catalog Wall-Bay Silhouette on Wide Footprints:** Because shared catalog walls (`walls_gates.wall.*`, `theme.wall.*`) are `3.0 m` wide × `0.25–0.29 m` thick, composing larger `8–14 m` footprints without authoring custom solid-box building recipes in `handmade_z24/` leaves visible corner gaps between perimeter walls, and upper-floor stacks on single front bays can read as narrow vertical towers topped by wider `rooftop.structure.mumty.*` blocks (`3.6–4.2 m`). Authoring solid closed-volume multi-bay builder-flat recipes (with recessed window/balcony bays and matching roof/mumty proportions) in `handmade_z24/` would dramatically tighten street-wall continuity.
2. **Road-Segment Spacing on Curves/Diagonals:** While G4 road coverage is 100.0% across all 12 chunks, some curved/diagonal `10 m` road segments show small dark asphalt gaps between adjacent slabs at street level (`reg_c16_18_bhag_singh_rd_day.png`) due to strict zero-overlap AABB checks (`TOL_OVERLAP = 0.02 m`).
3. **SwiftShader Capture Timing on 3 Golden/Night Regular Shots:** Under headless SwiftShader software WebGL, 12 of the 15 shots rendered full 3D Part 2 meshes (`900–1,838+` meshes built, including all 6 Hero shots and all 5 Day shots), while 3 secondary golden/night shots (`c15_16` golden/night and `c16_18` golden) timed out before the async mesh builder finished attaching all `5,300+` placements.
4. **Minor Non-Blocking QA Warnings:** 13 documented tight-sliver demolitions (`b77`, `b151`, `b105`, `b765`, `b71`, `b104`, `b490`, `b126`, `b140`, `b157`, `b167`, `b290`, `b226`) and 4 cross-chunk G6a/G6c notices (`c14_15`, `c15_17`, `c16_15`) remain non-blocking (`0` errors).
