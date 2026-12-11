# Part 2 — Work Order 8 Report: Zone `z08` (Jal Mahal & Man Sagar Lake)

**Branch:** `part2/z08`  
**Pull Request:** [#58](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/58) (open, awaiting review — not merged)  
**Pass:** Pass 2 — GTA-6 1:1 Architectural & Waterfront Overhaul  
**Total Hand-Authored Placements:** **2,198** (up from 639 in Pass 1 — **3.44× density**)  
**Custom Catalog Recipes (`handmade_z08`):** **6** bespoke objects (**104** placements across `z08`)

---

## 1. Per-Chunk Summary & Coverage

| Chunk | Role / District Character | Pass 1 | Pass 2 | `handmade_z08` | Procedural Buildings (`G2`) | Road Samples (`G4`) | QA Status |
|---|---|---:|---:|---:|---|---|---|
| `c14_4` | Jal Mahal Palace (`b12`), West & SW Lakefront Promenade, Amer Road (`rd6/10/11/13`), Sunset Vendor Row, Paid Parking | 218 | **682** | 51 | **28 / 28 (100.0%)** | **79 / 79 (100%)** | **PASS (0 err / 0 warn)** |
| `c14_3` | North Lakefront Promenade (400 m), Stepped Ghats (`b12..b27`), Hero Viewing Pavilion (`b28`), Amer Road North (`rd0`), Enclosed Havelis (`b0..b11`) | 168 | **536** | 18 | **29 / 29 (100.0%)** | **9 / 9 (100%)** | **PASS (0 err / 0 warn)** |
| `c15_3` | Central Open-Water Man Sagar Lake Basin (unobstructed reflection plane at `26.44 m`) | 0 | **0** | 0 | N/A (0) | N/A (0) | **PASS (0 err / 0 warn)** |
| `c15_4` | Mughal Char-Bagh / Kiari Bagh, Central Baradari & Lotus Fountain, 4 Enclosed Garden Quadrants, SE Shoreline Reeds & Outfalls | 131 | **534** | 30 | **6 / 6 (100.0%)** | **77 / 77 (100%)** | **PASS (0 err / 0 warn)** |
| `c16_3` | Aravalli Northern Foothill Dry Deciduous Forest (`tr`-grounded), Hilltop Chhatri Shrine & Lookout, Ridge Road (`rd0`) | 48 | **170** | 0 | N/A (0) | **2 / 2 (100%)** | **PASS (0 err / 0 warn)** |
| `c16_4` | Historic 1610 Man Sagar Dam Sluice Compound (`b1`), Dam Roads (`rd0`, `rd1`), Enclosed Staff/Pump Buildings (`b0, b2..b4`), Southern Foothill Woodland | 74 | **276** | 5 | **5 / 5 (100.0%)** | **45 / 45 (100%)** | **PASS (0 err / 0 warn)** |
| **TOTAL** | **Zone `z08` — Jal Mahal & Man Sagar Lake** | **639** | **2,198** | **104** | **68 / 68 (100.0%)** | **212 / 212 (100%)** | **PASS (0 err / 0 warn)** |

---

## 2. Custom `handmade_z08` Catalog Recipes (`public/assets/objects/catalog/handmade_z08/`)

All 6 recipes reuse verified repository PBR textures (`tex/heritage/`, `tex/theme/`, `tex/soft_cloth/`), include generated 3-tier LODs (`build_lods.py`), and pass `tools/objects/qa_objects.py --category handmade_z08` with **0 errors and 0 warnings**:

1. **`handmade_z08.binocular.stand.brass.a`** (`class: detail`, `464/164/108` tris, variants: `aged_brass`, `patina_bronze`, `painted_indigo`, `jaipur_maroon`) — Coin-operated brass telescope stands along the sunset viewing decks aimed at Jal Mahal.
2. **`handmade_z08.boat.rowboat.wooden.a`** (`class: detail`, `320/60/36` tris, variants: `weathered_teak`, `indigo_trim`, `jaipur_ochre`, `sun_bleached`) — Weathered wooden Rajasthani rowboats moored at Jal Mahal's royal water gate, the west/north ghats, and Kiari Bagh.
3. **`handmade_z08.jalmahal.terrace.paving.a`** (`class: default`, `72/24/12` tris, variants: `chameli_inlay`, `makrana_courtyard`, `buff_sandstone`) — Makrana marble & Karauli sandstone geometric terrace slabs carpeting Chameli Bagh and Kiari Bagh plazas.
4. **`handmade_z08.promenade.vendor.canopy.a`** (`class: detail`, `336/88/40` tris, variants: `marigold_pink`, `indigo_cream`, `vermilion_gold`, `bazaar_teal`) — Jaipur cloth-canopy sunset stalls for chai, bhutta, chaat, kulfi, and handicrafts.
5. **`handmade_z08.promenade.viewing.deck.a`** (`class: detail`, `152/24/12` tris, variants: `karauli_red`, `dholpur_pink`, `jodhpur_buff`, `weathered_lake`) — Cantilevered red-sandstone lakefront viewing decks and dam spillway inspection platforms.
6. **`handmade_z08.waterfront.debris.hyacinth.a`** (`class: default`, `252/68/36` tris, variants: `hyacinth_green`, `monsoon_silt`, `dry_summer_drift`) — Water hyacinth and monsoon silt drift mats clustered around stormwater culvert outfalls.

---

## 3. Key Pass 2 Architectural & Waterfront Improvements

- **Jal Mahal Palace (`c14_4` `b12`, 119 placements):** Eliminated all Pass 1 perimeter gaps with a continuous, tightly abutted 360° Karauli/Dholpur red-sandstone arcade and stacked balustrade/jali parapet ring, 4 corner octagonal chhatris on stepped plinths, 27 `handmade_z08.jalmahal.terrace.paving.a` courtyard slabs carpeting **Chameli Bagh**, central white-marble `heritage.chhatri.baradari.a`, twin lotus fountains, 4 rose/marigold/jasmine parterres, 8 warm palace lamps, and 2 moored wooden rowboats.
- **800 m Continuous Lakefront Promenade (`c14_3` + `c14_4`):** Continuous, end-to-end Kota stone walkway and red-sandstone parapet spanning `z = -2800` to `z = -2000`, punctuated by stepped ghats, 8 cantilevered viewing decks, 12 brass binocular stands, 6 cloth-canopy sunset stalls + chai/bhutta/chaat/kulfi/coconut/bangle carts, paid tourist parking bay, heritage chhatri lamps, Swachh twin bins, 5+ culvert outfalls with hyacinth drift mats, and 60+ shoreline reed/sarkanda clusters. Strictly enforces the Waterfront Law (zero buildings between Amer Road and water except ghats, viewing pavilions, in-lake water-ghat bastions `b4`/`b5`, and Jal Mahal).
- **Enclosed 4-Sided Multi-Storey Jaipur Buildings:** Rebuilt all west-of-Amer-Road footprints (`c14_4` `b0..b3, b6..b11`; `c14_3` `b0..b11`), Kiari Bagh heritage/utility footprints (`c15_4` `b0..b5`), and Man Sagar Dam structures (`c16_4` `b0..b4`) as fully enclosed 4-walled 2–3 storey structures with stacked elevations (`y = lower_top + 0.005`), parapets, jharokhas, shop awnings, bilingual signage, rooftop Sintex tanks, AC units, and DTH dishes.
- **Lush Mughal Char-Bagh / Kiari Bagh (`c15_4`, 534 placements):** Replaced Pass 1's sparse dirt lot with tightly abutted walkways across all 6 `rd` polylines, central Baradari + lotus fountain + reflecting hauz, 4 corner chhatris, 4 hedged flower/turf quadrants, 67 heritage trees (45 grounded on real `tr` coords + 22 axial Ashoka/palm avenues), 39 shoreline reed clusters, and 3 culvert outfalls.
- **Forested Aravalli Foothills & 1610 Man Sagar Dam (`c16_3` + `c16_4`, 446 placements):** Restored 250 `tr`-grounded Aravalli dry deciduous trees, scrub, and quartzite boulders, tightly abutted dam/ridge roads, hilltop sandstone chhatri shrine lookout, and an enclosed multi-bay Man Sagar Dam sluice compound (`b1`) with spillway viewing decks and drainage hyacinth mats.

---

## 4. Automated QA & Build Verification

- **`python3 tools/part2/qa_zones.py --zone z08`:** `2198 placements — PASS (0 errors), 0 warning(s)` across all 7 gates (`G0`–`G6`).
- **`python3 tools/objects/qa_objects.py --category handmade_z08`:** `6 recipes — PASS (0 errors), 0 warning(s)`.
- **`npm run build` (Node v20.19.0):** Clean exit `0` after reverting temporary `zones.json` and `index.json`.

---

## 5. Visual QA (15 Headless WebGL Captures in `research/qa/part2-z08/`)

Captured 15 screenshots across daytime (`10:30`), golden hour (`17:17`), and night (`21:30`) with `0` page errors (`capture-stats.json`):
- `c14_4_jalmahal_{day,golden,night}.png`: Verified continuous 360° red-sandstone Jal Mahal enclosure with zero DEM terrain gaps, gleaming white central Baradari, paved Chameli Bagh courtyard, golden-hour sandstone glow, and warm 2200K night palace lamps reflecting across Man Sagar Lake.
- `c14_4_promenade_{day,golden,night}.png` & `c14_4_vendors_closeup_golden.png`: Verified continuous promenade, in-lake water-ghat chhatri bastions (`b4`/`b5`), tiled viewing terraces, sunset canopies, and shoreline reed clusters.
- `c14_3_north_ghat_{day,golden,night}.png`: Verified uninterrupted 400 m Kota stone north promenade, red-sandstone parapets, viewing chhatri, avenue trees, streetlamps, and enclosed multi-storey Amer Road buildings.
- `c15_4_charbagh_{day,golden,night}.png`: Verified Kiari Bagh central Baradari, white lotus fountain, reflecting hauz, 4 tiled corner chhatris, and Mughal garden plantings.
- `c16_4_dam_aravalli_{day,golden}.png`: Verified dam corridor, enclosed compounds, and Aravalli foothill skyline.
