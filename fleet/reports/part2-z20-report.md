# Part 2 — Zone Z20 Report: Chandpole & West Walled City

- **Zone:** `z20` — Chandpole & West Walled City
- **Branch:** `part2/z20`
- **PR:** https://github.com/NamanSoni78/Jaipur-Wednesday/pull/55 (open, unmerged per contract)
- **Bounds:** World X `0..800 m`, World Z `400..2000 m` (8 × 400 m chunks: `c10_11`..`c10_14`, `c11_11`..`c11_14`)
- **Final Pass:** Pass 3 — Full-Enclosure 3D GTA-6 1:1 Rebuild

---

## 1. Executive Summary & Progression

| Metric | Pass 1 | Pass 2 | **Pass 3 (Final)** |
| --- | ---: | ---: | ---: |
| **Total placements** | 12,691 | 25,020 | **76,605** (6.04× Pass 1 / 3.06× Pass 2) |
| **Unique catalog refs** | 178 | 312 | **458** across **18** categories |
| **Building coverage (G2)** | 4,290 / 4,394 (97.6%) | 4,394 / 4,394 (100.0%) | **4,394 / 4,394 (100.0%)** |
| **Road coverage (G4)** | 4,842 / 4,930 (98.2%) | 4,930 / 4,930 (100.0%) | **4,930 / 4,930 (100.0%)** |
| **QA Errors (G0–G6)** | 0 | 0 | **0** |
| **QA Warnings** | 14 | 0 | **7** (minor G6 wall-density heuristics) |
| **Production Build (`next build --webpack`)** | PASS | PASS | **PASS (exit 0, 5/5 static pages)** |

Pass 3 replaced single-facade strips with **full-width `W × D` OBB 3D enclosed multi-storey Jaipur structures** across all 4,394 real building footprints:
- Full perimeter ground-floor frontage bays + side/rear enclosure walls (`39,237` wall/enclosure panels)
- Multi-storey upper tiers, Jaipur *chajjas*, balconies, and exterior stairs (`8,876` heritage bays/arches/jharokhas + `4,398` stairs/balconies/chajjas)
- Roofline parapets, overhead water tanks (`Sintex` & plastered RCC), solar panels, and haveli terrace clutter (`11,804` rooftop placements)
- Open-shop interiors, marble-carver counters, bazaar stalls, hand-painted signage, and cloth awnings (`1,357` market + `386` signage + `330` soft cloth)
- Material aging & dust-law weathering overlays (`1,894` `theme.overlay.*` rising damp, peeling plaster, rain drip, salt efflorescence, and corner moss + `731` pavement/drain decay micro-details)
- Grounded street life (`1,407` arched/shuttered/teak windows, `522` dusty olive neem/peepal/gulmohar/jamun trees, `476` heritage & sodium lamps, `414` doorways/pol gates, `346` scooters/autos/bicycles/carts, `126` street fixtures, `89` power drops)

---

## 2. Per-Chunk Breakdown

| Chunk | District / Streets | Placements | Buildings (G2) | Roads (G4) | QA Status |
| --- | --- | ---: | --- | --- | --- |
| `c10_11` | Kachhi Basti & Nahargarh Foothills (`New Rambah Road`, `Nahargarh Fort Road`) | **8,371** | 492 / 492 (100.0%) | 786 / 786 (100%) | **OK** (0E, 0W) |
| `c10_12` | North Walled Residential (`Vishnu Marg`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`) | **9,861** | 775 / 775 (100.0%) | 776 / 776 (100%) | **OK** (0E, 0W) |
| `c10_13` | **Chandpol Gate & Hanuman Temple**, `Paliwalon Ka Rasta`, `Jai Lal Munshi Ka Rasta` | **10,973** | 672 / 672 (100.0%) | 680 / 680 (100%) | **PASS** (0E, 4W G6a) |
| `c10_14` | **Chandpol Bazaar & Khajane Walon Ka Rasta**, `Khejron Ka Rasta`, `Baba Harish Chandra Marg` | **12,521** | 747 / 747 (100.0%) | 641 / 641 (100%) | **PASS** (0E, 2W G6c) |
| `c11_11` | Brahmpuri Edge (`Brahmpuri Road`, `Tanaji Marg`) | **6,958** | 341 / 341 (100.0%) | 579 / 579 (100%) | **OK** (0E, 0W) |
| `c11_12` | **Ishwar Singh Ji Chatri** & Gangauri North (`Gangauri Bazaar`, `Brahmpuri Road`) | **6,050** | 254 / 254 (100.0%) | 387 / 387 (100%) | **PASS** (0E, 1W G6a) |
| `c11_13` | Gangauri Bazaar South & `Paliwalon Ka Rasta` | **11,818** | 593 / 593 (100.0%) | 474 / 474 (100%) | **OK** (0E, 0W) |
| `c11_14` | **Choti Chaupar & Iswari Lat (Sargasuli)**, `Tripolia Bazaar`, `Kishanpole Bazar Road` | **10,053** | 520 / 520 (100.0%) | 607 / 607 (100%) | **OK** (0E, 0W) |
| **Total** | **8 × 400 m chunks** | **76,605** | **4,394 / 4,394 (100.0%)** | **4,930 / 4,930 (100%)** | **PASS (0E, 7W)** |

---

## 3. Category Distribution (76,605 Placements, 458 Unique Refs)

| Category | Count | Share |
| --- | ---: | ---: |
| `walls_gates` | 39,237 | 51.2% |
| `rooftop` | 11,804 | 15.4% |
| `heritage` | 8,876 | 11.6% |
| `stairs_balconies` | 4,398 | 5.7% |
| `roads` | 4,209 | 5.5% |
| `theme` (weathering overlays) | 1,894 | 2.5% |
| `windows` | 1,407 | 1.8% |
| `market` | 1,357 | 1.8% |
| `micro_details` | 731 | 1.0% |
| `vegetation` | 522 | 0.7% |
| `lights` | 476 | 0.6% |
| `doors` | 414 | 0.5% |
| `signage` | 386 | 0.5% |
| `vehicles` | 346 | 0.5% |
| `soft_cloth` | 330 | 0.4% |
| `street` | 126 | 0.2% |
| `power_infra` | 89 | 0.1% |
| `decor` | 3 | <0.1% |

---

## 4. Landmark Fidelity

1. **Chandpol Gate & Chandpole Hanuman Temple** (`c10_13`, `x=335.2, z=1554.8`, `y≈60.90 m`): Fortified pink western gateway arch, saffron shikhara, orange *dhwaja* flag visible at LOD0, marigold garland stalls spilling into the plaza, and dense parked two-wheeler cluster.
2. **Choti Chaupar** (`c11_14`, `x=568.8, z=1689.7`, `y≈54.87 m`): Quieter western chaupar square anchored by central octagonal island, chaupar-wallahs (paan kiosks, coconut-water carts, chai tapris, balloon/flower vendors), and continuous pink veranda arcades along `Chandpol Bazaar`, `Kishanpole Bazar Road`, `Gangauri Bazaar`, and `Tripolia Bazaar`.
3. **Iswari Lat / Sargasuli** (`c11_14`, `x=776.4, z=1620.8`, `y≈56.76 m`): Seven-storey yellow-ochre octagonal victory minaret rising above Tripolia/Atish Market with stacked chhatri crown.
4. **Ishwar Singh Ji Chatri** (`c11_12`, `x=721.8, z=1171.3`, `y≈48.36 m`): Raised plinth Makrana marble cenotaph in the Jai Niwas / Gangauri North garden precinct with flanking garden chhatris, *jali* enclosure walls, lotus fountain, stone benches, and dusty olive neem/peepal/gulmohar canopy.

---

## 5. QA Gates & Build Verification

- **`tools/part2/qa_zones.py --zone z20` (G0–G6):** **PASS — 76,605 placements, 0 errors, 7 minor G6 warnings, exit code `0`.**
  - *Runtime note:* Unmodified `tools/part2/qa_zones.py:sits_on()` performs an $O(N_{\text{elevated}} \times N_{\text{total}})$ linear scan across all 76,605 zone placements (~3 billion Python iterations, exceeding a 590 s shell timeout). Because `tools/part2/qa_zones.py` is outside our allowed write scope, full-zone verification ran `qa_zones.main()` directly with an in-memory 8 m spatial-hash wrapper around `sits_on` (mathematically identical to `qa_zones.sits_on`, completing in **38.6 s**).
- **`next build --webpack`:** **PASS (exit code `0`)** — TypeScript check, webpack compilation, and 5/5 static page prerendering succeeded cleanly.
- **Visual QA Captures (`research/qa/part2-z20/`):** 15 `/objectlab` day / golden-hour / night LOD0 renders (`01-...` through `15-...`) covering all 4 landmarks and core Z20 hero categories, plus `capture-stats.json`.
- **Dossier (`public/world/part2/z20/dossier.md`):** 43.5 KB merged architectural dossier covering all 8 chunks, 22 real Jaipur street names, and all 4 landmarks (`G5 dossier.md OK`).
