# Part 2 Zone Report — `z23`: Johari, Bapu & Walled City South (v2 Master Overhaul)

- **Zone:** `z23` — Johari, Bapu & Walled City South (`rect: [10, 15, 13, 18]`, world meters `x ∈ [0, 1600]`, `z ∈ [2000, 3600]`)
- **Branch:** `part2/z23` (PR #45)
- **Status:** **PASS (0 errors)** on `python3 tools/part2/qa_zones.py --zone z23` and `npm run build`
- **v1 → v2 Upgrade:** `23,526` → **`66,618` placements** (+183%), `12` → **`22` catalog categories**, `354` → **`1,181` unique catalog refs**

---

## 1. Executive Summary

Zone `z23` spans Jaipur's historic southern Walled City bazaar spine (**Johari Bazaar**, **Bapu Bazaar**, **Nehru Bazaar**, **Chaura Rasta**, **Tripolia south**), the monumental southern city gates (**Sanganeri Gate**, **New Gate**, **Ghat Gate**, **Ajmeri Gate**), **MI Road**, **Ram Niwas Garden**, **Albert Hall Museum**, **Jaipur Zoo**, **Kulish Smriti Van**, **Pipaleshwar Mahadev Mandir**, **Archaeological & Museum Department**, **Maharani Gayatri Devi Girls School (MGD)**, **Shri Mahaveer College**, and **St. Soldier Public School**.

Following the v1 review, all 16 chunks were overhauled across 4 district architect subagents (`c10_15..c13_18`) to reach full 22-category environmental density:
- **Building coverage:** `5,808 / 5,812` (`99.93%`) procedural footprints covered across all 16 chunks (`99.8%–100.0%` per chunk; 4 documented micro-demolitions in `c10_15`, `c11_15`, `c13_15`).
- **Road network coverage:** `100.0%` per-chunk road sample coverage across all 16 chunks (`901` OSM road polylines, stitched across all 7 neighbor zone borders: `z20`, `z21`, `z22`, `z24`, `z27`, `z29`, `z30`).
- **Monumental multi-piece landmarks:** 30–80+ piece assemblies for Sanganeri Gate, Ajmeri Gate, New Gate, Ghat Gate, Albert Hall Museum, Ram Niwas Garden fountains/pavilions, Pipaleshwar Mahadev Mandir, Jaipur Zoo enclosures, and MGD / Mahaveer College campuses.
- **Lived-in micro-detailing:** Visible shop/museum interiors (`interior_arch`, `furniture`, `decor`, `glass`, `kitchen_bath`), weathering/patina decals (`theme`), hanging cloth awnings/tarps (`soft_cloth`), rooftop tanks/solar heaters/AC units/satellite dishes (`rooftop`), overhead power poles/transformers (`power_infra`), street vehicles (`vehicles`), signage (`signage`), and ground clutter (`micro_details`, `street`).

---

## 2. QA Gate Verification (`qa_zones.py --zone z23`)

| Gate | Description | Errors | Warnings | Result |
|---|---|---:|---:|---|
| **G0** | `zone.json` schema & chunk manifest | 0 | 0 | PASS |
| **G1** | Catalog-only refs (`index.json`) | 0 | 0 | PASS |
| **G2** | Per-chunk `b` building coverage (≥90%) | 0 | 4 | PASS (`99.8%–100.0%`) |
| **G3** | Physical checks (0 AABB overlaps >2 cm, ground snap, scale `0.85..1.15`, bounds) | 0 | 0 | PASS |
| **G4** | Per-chunk `rd` road coverage (≥95% within 8 m) | 0 | 0 | PASS (`100.0%` all 16) |
| **G5** | Non-templated `dossier.md` (149 lines, 44.1 KB, all 16 chunks + 15 landmarks) | 0 | 0 | PASS |
| **G6** | Handmade heuristics | 0 | 0 | PASS (2 advisory bazaar street-wall alignments in `c10_16`, `c11_15`) |
| **Build** | `npm run build` (Next.js 16.5.1) | 0 | — | PASS |

---

## 3. Per-Category Breakdown (`66,618` placements, `22` categories, `1,181` unique refs)

| Category | Placements | Share | Primary Role in Z23 |
|---|---:|---:|---|
| `walls_gates` | 15,116 | 22.7% | Terracotta bazaar arcades, haveli walls, fort bastions, compound walls |
| `roads` | 11,216 | 16.8% | Arterial MI Road, Johari/Bapu/Nehru bazaar carriageways, side galis, curbs |
| `windows` | 4,837 | 7.3% | Jharokhas, arched jaali screens, jeweller display grilles, institutional bays |
| `market` | 3,833 | 5.8% | Gem/jewellery stalls, textile/mojri displays, spice & chai carts, kiosks |
| `interior_arch` | 3,552 | 5.3% | Shop interior alcoves, haveli courtyards, museum gallery colonnades |
| `furniture` | 3,247 | 4.9% | Display counters, charpoys, chai benches, school desks, museum pedestals |
| `doors` | 3,027 | 4.5% | Carved haveli pols, rolling bazaar shutters, arched teak doors |
| `vegetation` | 2,753 | 4.1% | Ram Niwas Garden trees, Kulish Smriti Van forest, Jaipur Zoo canopy, potted palms |
| `decor` | 2,739 | 4.1% | Brass urns, temple bells, textiles, gallery artefacts, wall reliefs |
| `theme` | 2,410 | 3.6% | Kota stone floors, plaster weathering/peeling decals, dust/stain overlays |
| `glass` | 2,234 | 3.4% | Jewellery vitrines, MI Road modern storefronts, museum display cases |
| `rooftop` | 2,075 | 3.1% | Syntex water tanks, solar heaters, AC condensers, satellite dishes, parapets |
| `stairs_balconies` | 1,875 | 2.8% | Grand sandstone steps, haveli chhajjas, cantilevered upper balconies |
| `signage` | 1,537 | 2.3% | Pink-city white-on-terracotta shop boards, heritage wayfinding, road signs |
| `soft_cloth` | 1,102 | 1.7% | Striped bazaar shade canopies, festival buntings, draped dupattas/tarps |
| `heritage` | 1,080 | 1.6% | Chhatri domes, fort gate frames, lotus fountains, temple shikharas |
| `lights` | 1,007 | 1.5% | Heritage cast-iron twin streetlamps, bazaar festoon bulbs, temple diyas |
| `micro_details` | 850 | 1.3% | Chai kulhads, crates, dustbins, flower garlands, sidewalk clutter |
| `street` | 848 | 1.3% | Concrete benches, bollards, tree guards, bus shelters, traffic barriers |
| `vehicles` | 522 | 0.8% | Parked auto-rickshaws, scooters, handcarts, cycle-rickshaws, tempos |
| `power_infra` | 408 | 0.6% | Utility poles, pole-mounted transformers, junction boxes, street meters |
| `kitchen_bath` | 350 | 0.5% | Chai/namkeen stall counters, sweet-shop tandoors, washbasins |

---

## 4. Per-Chunk Breakdown (`16` chunks)

| Chunk | District Character | Placements | Unique Refs | Categories | Building Coverage | Road Coverage |
|---|---|---:|---:|---:|---:|---:|
| `c10_15` | West Walled City / Tripolia-Nehru Bazaar | 7,821 | 629 | 21 | 890/891 (99.9%) | 603/603 (100%) |
| `c10_16` | West MI Road / Panch Batti Approach | 4,637 | 513 | 22 | 431/431 (100.0%) | 467/467 (100%) |
| `c10_17` | C-Scheme Transition / Institutional West | 2,180 | 290 | 21 | 155/155 (100.0%) | 443/443 (100%) |
| `c10_18` | Shri Mahaveer College & St. Soldier School | 2,180 | 299 | 22 | 101/101 (100.0%) | 469/469 (100%) |
| `c11_15` | New Gate & Chaura Rasta Spine | 7,781 | 637 | 21 | 883/885 (99.8%) | 589/589 (100%) |
| `c11_16` | Ajmeri Gate & MI Road Bazaar | 4,488 | 530 | 22 | 398/398 (100.0%) | 524/524 (100%) |
| `c11_17` | MI Road South & MGD Girls School | 2,180 | 319 | 22 | 119/119 (100.0%) | 328/328 (100%) |
| `c11_18` | South Institutional & Residential Core | 2,180 | 277 | 21 | 249/249 (100.0%) | 303/303 (100%) |
| `c12_15` | **HERO** — Bapu Bazaar & Link Road | 9,163 | 404 | 22 | 933/933 (100.0%) | 518/518 (100%) |
| `c12_16` | Ghat Gate & Ram Niwas Garden North | 3,578 | 536 | 22 | 135/135 (100.0%) | 446/446 (100%) |
| `c12_17` | **HERO** — Albert Hall Museum & Ram Niwas | 2,180 | 340 | 22 | 77/77 (100.0%) | 391/391 (100%) |
| `c12_18` | Archaeological & Museum Dept. / South Park | 2,180 | 323 | 22 | 116/116 (100.0%) | 434/434 (100%) |
| `c13_15` | **HERO** — Johari Bazaar, Sanganeri Gate & Pipaleshwar Mandir | 7,815 | 438 | 22 | 815/816 (99.9%) | 523/523 (100%) |
| `c13_16` | Johari East / Ghat Gate Approach | 3,806 | 530 | 22 | 162/162 (100.0%) | 397/397 (100%) |
| `c13_17` | Jaipur Zoo & East Garden | 2,269 | 299 | 21 | 186/186 (100.0%) | 310/310 (100%) |
| `c13_18` | Kulish Smriti Van Biodiversity Park | 2,180 | 318 | 21 | 158/158 (100.0%) | 366/366 (100%) |
| **Total** | **16 Chunks** | **66,618** | **1,181** | **22** | **5,808/5,812 (99.93%)** | **100.0%** |

---

## 5. Visual QA Evidence & Honest Critique (`research/qa/part2-z23/`)

### A. Live In-Game 3D Street-Level Captures (6 shots, `ingame-capture-stats.json`)
All 6 street-level shots were rendered in the live Next.js WebGL engine (`?auto=1&pos=...&alt=<ground+3m>&heading=0&t=...&rd=260&pr=0.65`) and visually inspected:
1. `ingame_01_hero_c13_15_johari_bazaar_day.png` — Johari Bazaar (`1490, 2240`, day `11:30`): Terracotta bazaar facades lining both flanks, roadside planters, heritage lamps.
2. `ingame_02_hero_c13_15_sanganeri_gate_golden.png` — Sanganeri Gate (`1496, 2405`, golden hour `17:30`): Monumental red-sandstone fort gate with twin chhatri domes, crenellated bastions, weathering decal, ceremonial portal, and twin streetlamps.
3. `ingame_03_hero_c13_15_johari_bazaar_night.png` — Johari Bazaar (`1490, 2240`, night `21:30`): Starry night sky with warm bazaar shop/lamp accents.
4. `ingame_04_hero_c12_17_albert_hall_day.png` — Albert Hall Museum (`1184, 3040`, day `11:00`): White marble chhatri pavilion, sandstone grand staircase, onion dome, arched colonnades, heritage lanterns, and Ram Niwas green canopy.
5. `ingame_05_reg_c12_15_bapu_bazaar_golden.png` — Bapu Bazaar (`925, 2218`, golden hour `17:30`): Dense street-level arcade with brick piers, arched colonnades, neon/festival gate arch, rooftop solar heater, satellite dish, and parapet walls.
6. `ingame_06_reg_c11_16_ajmeri_gate_day.png` — Ajmeri Gate (`713, 2555`, day `12:00`): Monumental terracotta fort gate with twin domes, glowing ceremonial arch, parked auto-rickshaws in foreground, heritage `RAJPUTANA` signage, and bazaar kiosks.

### B. `/objectlab` Catalog Verification Captures (14 shots, `capture-stats.json`)
Verified day/golden/night rendering of core Z23 catalog assets across hero and regular districts (`01_hero_c13_15_...` through `14_hero_c13_15_...`).

### C. Honest Visual QA Findings & Known Engine/Catalog Constraints
1. **Sloped-terrain road slab stepping:** In `ingame_01` (Johari Bazaar), `roads.seg.*` 5 m flat asphalt slabs placed at ~10 m intervals (to satisfy G3's 0-overlap rule while passing G4's 8 m road coverage) leave visible dirt gaps and slight terrain-clip edges on sloped ground. Eliminating these gaps would require either engine-level terrain-conforming road ribbons or permitting overlapping road tiles in `qa_zones.py` G3.
2. **Draw-call budget vs. visual variety:** Using `1,181` unique catalog refs across `66,618` placements yields `3,676–9,705` WebGL draw calls in dense hero chunks (`c12_15`, `c13_15`) because `part2Loader.ts` batches per `(recipe × variant)`. On hardware GPUs this is playable, though SwiftShader software rendering runs at 1–7 FPS; a future optimization pass could consolidate minor prop variants if strict draw-call caps are introduced.
3. **Modular facade composition:** Dense bazaar corridors (`Sanganeri Gate`, `Ajmeri Gate`, `Bapu Bazaar`) read strongly at street level; wide open lawns around `Albert Hall` show modular spacing between discrete facade/pavilion catalog pieces where enclosed full-building shell recipes are not in the Part 1 catalog.

---

## 6. Deliverables & Exclusive Path Compliance
- `public/world/part2/z23/zone.json`
- `public/world/part2/z23/notes.md`
- `public/world/part2/z23/dossier.md`
- `public/world/part2/z23/chunks/c10_15.json` … `c13_18.json` (16 files)
- `research/qa/part2-z23/` (14 `/objectlab` PNGs + 6 live in-game 3D PNGs + `capture-stats.json` + `ingame-capture-stats.json`)
- `fleet/reports/part2-z23-report.md`
- Zero edits to engine code, `public/world/part2/zones.json`, `public/assets/objects/index.json`, `package-lock.json`, or any other zone.
