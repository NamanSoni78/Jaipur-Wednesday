# Part 2 — Work Order 8 Report: Zone `z08` (Jal Mahal & Man Sagar Lake)

**Branch:** `part2/z08`  
**Pull Request:** [#58](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/58) (open, awaiting review — not merged)  
**Pass:** Pass 3 — GTA-6 1:1 Museum-Grade Architectural, Landscape & Interior Overhaul  
**Total Hand-Authored Placements:** **4,523** (up from 639 in Pass 1 and 2,198 in Pass 2 — **7.08×** Pass 1 density)  
**Custom Catalog Recipes (`handmade_z08`):** **14** bespoke architectural, landscape & waterfront objects (**511** placements across `z08`)

---

## 1. Per-Chunk Summary & Coverage

| Chunk | Role / District Character | Pass 1 | Pass 2 | Pass 3 | `handmade_z08` | Procedural Buildings (`G2`) | Road Samples (`G4`) | QA Status |
|---|---|---:|---:|---:|---:|---|---|---|
| `c14_4` | Jal Mahal Palace (`b12`, 222 placements), West & SW Promenade, 3 Heritage Welcome Archways, Sunset Bazaar, 150 Haveli Shop Interiors (`b0..b3, b6..b11`) | 218 | 682 | **1,403** | 240 | **28 / 28 (100.0%)** | **79 / 79 (100%)** | **PASS (0 err / 0 warn)** |
| `c14_3` | North Lakefront Promenade (400 m), 2 Heritage Archways, 35 Stepped Water Aprons & 20 Ghat Flights, 6 Viewing Decks, 183 Shop Interiors (`b0..b11`) | 168 | 536 | **1,005** | 76 | **29 / 29 (100.0%)** | **9 / 9 (100%)** | **PASS (0 err / 0 warn)** |
| `c15_3` | Central Open-Water Man Sagar Lake Basin (unobstructed reflection plane at `26.44 m`) | 0 | 0 | **0** | 0 | N/A (0) | N/A (0) | **PASS (0 err / 0 warn)** |
| `c15_4` | Mughal Char-Bagh / Kiari Bagh: 77 Emerald Lawn Panels, 27 Turquoise *Nahar* Walkways, South Archway, 560 Botany Placements, Furnished Caretaker/Baradari Interiors | 131 | 534 | **1,095** | 152 | **6 / 6 (100.0%)** | **77 / 77 (100%)** | **PASS (0 err / 0 warn)** |
| `c16_3` | Aravalli Northern Foothills: 358 3-Strata Woodland & Quartzite Geology Placements, Ruined Fort-Watch Bastion, Shepherd Cairns, Marsh Lookout & Boats | 48 | 170 | **400** | 9 | N/A (0) | **2 / 2 (100%)** | **PASS (0 err / 0 warn)** |
| `c16_4` | Historic 1610 Man Sagar Dam: 12-Bay Stone Sluice Wall, 10 Spillway Aprons, 17 PWD Interior Furnishings (`b0, b1, b4`), Hillside Shrine, 383 Aravalli Forest Placements | 74 | 276 | **620** | 34 | **5 / 5 (100.0%)** | **45 / 45 (100%)** | **PASS (0 err / 0 warn)** |
| **TOTAL** | **Zone `z08` — Jal Mahal & Man Sagar Lake** | **639** | **2,198** | **4,523** | **511** | **68 / 68 (100.0%)** | **212 / 212 (100%)** | **PASS (0 err / 0 warn)** |

---

## 2. Custom `handmade_z08` Catalog Recipes (`public/assets/objects/catalog/handmade_z08/`)

All 14 recipes reuse verified repository PBR textures (`tex/heritage/`, `tex/theme/`, `tex/soft_cloth/`), include generated 3-tier LODs (`build_lods.py`), and pass `tools/objects/qa_objects.py --category handmade_z08` with **0 errors and 0 warnings**:

### Pass 3 Architectural & Landscape Flagship Recipes (8 new)
1. **`handmade_z08.jalmahal.facade.bay.a`** (`class: detail`, `356/60/36` tris, `6.0 × 9.21 × 2.21 m`) — Uniform 2-storey Rajput-Mughal Karauli/Dholpur sandstone arched palace facade bay with recessed *jharokha* openings, *chhajja* eaves, and pierced parapet.
2. **`handmade_z08.jalmahal.corner.chhatri.a`** (`class: hero`, `728/196/48` tris, `5.56 × 14.55 × 5.56 m`) — Full-height 14.5 m octagonal corner turret rising from the submerged water base to a fluted onion dome and brass *kalash* finial.
3. **`handmade_z08.jalmahal.bangaldar.bay.a`** (`class: hero`, `604/108/36` tris, `7.4 × 12.80 × 3.2 m`) — Cardinal curved-eave *bangaldar* roofline pavilion anchoring all four central axes of Jal Mahal.
4. **`handmade_z08.jalmahal.water.apron.a`** (`class: default`, `36/36/36` tris, `6.4 × 1.3 × 4.4 m`) — Stepped dressed-sandstone water-line ghat plinth apron sealing Jal Mahal's perimeter, promenade embankments, and dam spillways directly into Man Sagar Lake.
5. **`handmade_z08.promenade.arch.gateway.a`** (`class: hero`, `552/122/60` tris, `7.8 × 7.21 × 2.35 m`) — Grand Jaipur scalloped-arch heritage promenade welcome gateway with twin flanking minarets and lotus finials.
6. **`handmade_z08.charbagh.lawn.panel.a`** (`class: default`, `120/24/24` tris, `9.6 × 0.42 × 9.6 m`) — Curbed Mughal *Char-Bagh* emerald grass quadrant panel with low red-sandstone edging eliminating bare DEM dirt in Kiari Bagh.
7. **`handmade_z08.charbagh.walkway.nahar.a`** (`class: detail`, `60/60/36` tris, `8.0 × 0.28 × 4.8 m`) — Red-sandstone Mughal promenade walkway split by a recessed turquoise *nahar* reflecting water channel.
8. **`handmade_z08.dam.sluice.bay.a`** (`class: detail`, `140/60/48` tris, `8.2 × 7.43 × 3.8 m`) — Massive 1610 Rajput ashlar stone dam bay with recessed iron sluice gate, buttress piers, and crown walkway.

### Pass 2 Waterfront & Street-Life Recipes (6 retained & expanded)
9. **`handmade_z08.binocular.stand.brass.a`** (`class: detail`, `464/164/108` tris) — Coin-operated brass telescope stands aimed at Jal Mahal.
10. **`handmade_z08.boat.rowboat.wooden.a`** (`class: detail`, `320/60/36` tris) — Weathered Rajasthani wooden rowboats moored at Jal Mahal, the west/north ghats, Kiari Bagh, and the marsh lookout.
11. **`handmade_z08.jalmahal.terrace.paving.a`** (`class: default`, `72/24/12` tris) — Makrana marble & Karauli sandstone geometric terrace slabs.
12. **`handmade_z08.promenade.vendor.canopy.a`** (`class: detail`, `336/88/40` tris) — Jaipur cloth-canopy sunset stalls for chai, bhutta, chaat, kulfi, and handicrafts.
13. **`handmade_z08.promenade.viewing.deck.a`** (`class: detail`, `152/24/12` tris) — Cantilevered red-sandstone viewing decks and spillway inspection platforms.
14. **`handmade_z08.waterfront.debris.hyacinth.a`** (`class: default`, `252/68/36` tris) — Water hyacinth and monsoon silt drift mats at stormwater culvert outfalls.

---

## 3. Key Pass 3 GTA-6 1:1 Overhaul Highlights

- **Museum-Grade Jal Mahal Palace (`c14_4` `b12`, 222 placements):** Replaced mismatched generic wall pieces with a 100% cohesive symmetrical Rajput-Mughal palace: **20** uniform 9.2 m 2-storey `handmade_z08.jalmahal.facade.bay.a` bays, **4** towering 14.5 m `handmade_z08.jalmahal.corner.chhatri.a` octagonal corner turrets, **4** cardinal `handmade_z08.jalmahal.bangaldar.bay.a` curved-eave pavilions, **55** stepped `handmade_z08.jalmahal.water.apron.a` perimeter plinths sealing the entire island into the lake, plus Chameli Bagh terrace paving, lawns, *nahars*, central white-marble Baradari, lotus fountains, palace lamps, and moored wooden rowboats.
- **800 m Grand Lakefront Promenade & Walk-In Bazaar (`c14_3` + `c14_4`, 2,408 placements):** Installed **5** heritage `handmade_z08.promenade.arch.gateway.a` portals, **68** waterfront stone aprons + **20** stepped ghat flights, cantilevered viewing decks, brass binocular stands, moored rowboats, sunset vendor canopies, and **333 walk-in ground-floor shop interior placements** (150 in `c14_4` across 10 Amer Road havelis + 183 in `c14_3` across 19 bays — counters, textile racks, brassware, tea/spice stalls, lighting, and seating). Strictly maintains the Waterfront Law.
- **Lush Mughal Char-Bagh / Kiari Bagh (`c15_4`, 1,095 placements):** Eliminated all bare brown DEM terrain with **77** `handmade_z08.charbagh.lawn.panel.a` emerald turf quadrants, **27** `handmade_z08.charbagh.walkway.nahar.a` turquoise water-channel walkways, a grand south heritage arch gateway, **560** botany placements (227 trees/palms/bamboo, 238 flowerbeds/hedges/topiaries, 95 shoreline reeds), 13 water aprons, 58 warm garden lamps, and furnished caretaker/Baradari interiors.
- **1610 Man Sagar Dam & Dense 3-Strata Aravalli Foothills (`c16_3` + `c16_4`, 1,020 placements):** Constructed a **12-bay** `handmade_z08.dam.sluice.bay.a` masonry sluice wall with **10** stepped spillway aprons, 4 viewing decks, dam lamps, **17** PWD compound interior furnishings (`b0, b1, b4`), a 12-piece hillside Hanuman/Shiva shrine, a ruined fort-watch bastion with 17 dry-stone rubble wall segments in `c16_3`, and **741** 3-strata Aravalli flora & quartzite geology placements (358 in `c16_3` + 383 in `c16_4`).

---

## 4. Automated QA & Build Verification

- **`python3 tools/objects/qa_objects.py --category handmade_z08`:** `14 recipes — PASS (0 errors), 0 warning(s)`.
- **`python3 tools/part2/qa_zones.py --zone z08`:** `4523 placements — PASS (0 errors), 0 warning(s)` across all 7 gates (`G0`–`G6`).
- **`npm run build` (Node v20.19.0):** Clean exit `0` after reverting temporary `public/world/part2/zones.json` and `public/assets/objects/index.json`.

---

## 5. Visual QA (15 Headless WebGL Captures in `research/qa/part2-z08/`)

Captured and visually inspected all 15 screenshots against a fresh Next.js production server (`0` page errors, `0` 404s on `handmade_z08` assets, `capture-stats.json`):
- `c14_4_jalmahal_{day,golden,night}.png`: Verified full symmetrical 2-storey red-sandstone Jal Mahal palace from a 3/4 lakefront hero angle — 4 towering octagonal corner chhatris, 4 cardinal *bangaldar* pavilions, stepped dressed-stone water aprons wrapping the island, boat-landing stairs, and golden-hour/night lighting over Man Sagar Lake.
- `c14_4_promenade_{day,golden,night}.png` & `c14_4_vendors_closeup_golden.png`: Verified continuous promenade embankment, stepped water aprons, floating lotus chhatri bastion, moored rowboats, reeds, sunset vendor bazaar, and Jal Mahal framed across the water.
- `c14_3_north_ghat_{day,golden,night}.png`: Verified uninterrupted 400 m north embankment, stepped stone aprons, red-sandstone parapets, viewing decks, chhatri, promenade lamps, and dense multi-storey Amer Road North bazaar buildings.
- `c15_4_charbagh_{day,golden,night}.png`: Verified wall-to-wall emerald Mughal *Char-Bagh* lawn grid, red-sandstone & turquoise *nahar* cross-axial walkways, central Baradari, south heritage archway, and flowering amaltas/gulmohar/bougainvillea plantings.
- `c16_4_dam_aravalli_{day,golden}.png`: Verified the 12-bay 1610 Man Sagar Dam masonry sluice wall spanning the eastern valley, furnished PWD compound, and forested Aravalli slopes.
