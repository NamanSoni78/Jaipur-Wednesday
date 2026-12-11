# Part 2 Zone Report — Z20: Chandpole & West Walled City

- **Zone ID:** `z20`
- **Branch:** `part2/z20`
- **Owned Chunks (8):** `c10_11`, `c10_12`, `c10_13`, `c10_14`, `c11_11`, `c11_12`, `c11_13`, `c11_14`
- **Coverage Base:** 4,394 procedural buildings (`100.0%` replaced: `4,394 / 4,394` — **0 demolitions**)
- **Total Placements:** **25,020**

---

## 1. Research & Grounding (`public/world/part2/z20/notes.md`)

Field and archival research mapped Z20's real 1727 Sawai Jai Singh II street grid, 19th-century Sawai Ram Singh II terracotta-pink wash, and early 20th-century Mirza Ismail continuous bazaar verandahs across the chunk `rd` polylines:

- **Major Bazaar Arterials:** `Chandpol Bazaar` (footwear/*mojari*, carpets, dry fruits, timber), `Chhoti Chaupar` (western ceremonial square / *Amber Chowk*), `Tripolia Bazaar` (brassware, utensils, Aatish Market edge), `Kishanpole Bazar Road` (*bandhani* tie-and-dye textiles, wooden furniture), and `Gangauri Bazaar` (grain, dry-fruit, and sweet wholesalers, Puran Singh ji ki Haveli).
- **Specialist Craft & Pol-House Lanes:** `Khajane Walon Ka Rasta` (marble *moorti* sculptors and stone workshops), `Maniharon Ka Rasta` (lac/*lakh* bangle makers), `Khejron Ka Rasta`, `Bhindo Ka Rasta`, `Baba Harish Chandra Marg`, `Mishra Rajaji Ka Rasta`, `Goghon Ka Rasta`, `Lalji Sand Ka Rasta`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`, `Jai Lal Munshi Ka Rasta`, and `Paliwalon Ka Rasta`.
- **North Transition & Foothills:** `Nahargarh Fort Road`, `Vishnu Marg`, `New Rambah Road` (*kachhi basti* edge climbing toward Nahargarh), `Brahmpuri Road`, and `Tanaji Marg`.
- **Theme Bible Compliance:** Applied **Walled City West — Worn Pink Core** (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `jaipur_pink`, `terracotta_pink`, `chuna_white`, `aged_ochre`, `dholpur_pink`) plus **2,485 `theme.overlay.*` weathering decals** (`damp.rising`, `peel.edge`, `drip.rain`, `efflorescence.salt`, `cracks.hairline`, `moss.corner`), transitioning into kiln brick, Aravalli stone rubble, mixed cement patches, and tin chajjas on the `c10_11` foothill edge, and warm ochre/chuna/sandstone in Brahmpuri (`c11_11`, `c11_12`).

---

## 2. Approach & Multi-Storey Pol-House Grammar

1. **Skeleton & Road Stitching (100% G4):** Laid `roads.*` modules along every `rd` polyline (`4l_14m_*` for Chandpol/Tripolia/Kishanpole/Chhoti Chaupar, `2l_7m_*` for Gangauri/Nahargarh Fort Road/Brahmpuri Road/New Rambah Road, `walled_4m_*` / `service_5m_*` / `1l_5m_plain` for inner rastas and narrow galis), terminating within 1.5–2 m of zone borders.
2. **4 Hero Landmark Ensembles:**
   - **Chandpol Gate + Hanuman Temple (`c10_13`, `x=335.2, z=1554.8`):** Multi-part fortified portal (`heritage.fort.gate.frame.a`, flanking `heritage.fort.bastion.round.*`, spiked gate doors, `heritage.fort.wall.section.*`, scalloped merlons) paired with the abutting Hanuman Ji Temple (`heritage.temple.shikhara.grand.a`, `heritage.temple.mandapa.open.a`, `heritage.temple.torana.grand.a`, and the orange `heritage.temple.dhwaja.stambha.a` flag), framed by flower-garland carts and clustered Activa/Chetak scooters and e-rickshaws.
   - **Choti Chaupar (`c11_14`, `x=568.8, z=1689.7`):** Central chowk island (`roads.junc.rbt_med_island_chowk` + `heritage.water.fountain.lotus.a`), Roop Chaturbhuj corner temple steps/shrine, and the daily chaupar-wallahs: paan kiosks, coconut water carts, balloon sellers, chai tapris, sugarcane carts, and waiting autos.
   - **Iswari Lat / Sargasuli (`c11_14`, `x=776.4, z=1620.8`):** Multi-tier stacked octagonal victory minaret (`heritage.mosque.minaret.base.a` / `shaft.a` / `balcony.a` / `full.a` + crowning `heritage.chhatri.dome8.b` in `aged_ochre` / `buff_sandstone` per the real yellow-ochre tower).
   - **Ishwar Singh Ji Chhatri (`c11_12`, `x=721.8, z=1171.3`):** Raised carved plinth (`heritage.chhatri.cenotaph.plinth.a`) topped by an 8-pillared Makrana marble cenotaph (`heritage.chhatri.dome8.a`), flanking garden chhatris, *jali* enclosure walls, lotus fountain, stone benches, and dense neem/peepal/gulmohar/jamun shade trees.
3. **Multi-Storey Pol-House & Bazaar Arcade Composition:**
   - Every street-facing and multi-storey building is composed from stacked tiers (`y = prev_hi[1] + 0.025`, passing both G3a and G3b) plus cleanly offset front-facade attachments (`local_to_world`): ground-floor shop shutters/arches/pol doorways, striped bazaar awnings (`soft_cloth.awning.*`) & sandstone/tin chajjas, shop signage (`signage.shop.*`), arched & shuttered windows (`windows.arch.*`, `windows.casement.*`), weathering overlays (`theme.overlay.*`), micro-details (`micro_details.bundle.*`), upper-floor *jharokhas* & balconies (`stairs_balconies.*`), rooftop parapets/tanks/bundles (`rooftop.*`), and open-shop interior counters/shelves/tubelights (`market.shop.*`, `market.display.*`).

---

## 3. Placement Counts

### By Chunk
| Chunk | Placements | Buildings Replaced | Coverage | Road Samples Covered |
|---|---:|---:|---:|---:|
| `c10_11` | 2,791 | 492 / 492 | 100.0% | 786 / 786 (100%) |
| `c10_12` | 3,449 | 775 / 775 | 100.0% | 776 / 776 (100%) |
| `c10_13` | 3,372 | 672 / 672 | 100.0% | 680 / 680 (100%) |
| `c10_14` | 3,874 | 747 / 747 | 100.0% | 641 / 641 (100%) |
| `c11_11` | 2,649 | 341 / 341 | 100.0% | 579 / 579 (100%) |
| `c11_12` | 2,239 | 254 / 254 | 100.0% | 387 / 387 (100%) |
| `c11_13` | 3,316 | 593 / 593 | 100.0% | 474 / 474 (100%) |
| `c11_14` | 3,330 | 520 / 520 | 100.0% | 607 / 607 (100%) |
| **Total** | **25,020** | **4,394 / 4,394** | **100.0%** | **4,930 / 4,930 (100%)** |

### By Catalog Category
| Category | Count |
|---|---:|
| `roads` | 4,212 |
| `heritage` | 4,027 |
| `walls_gates` | 3,383 |
| `stairs_balconies` | 2,903 |
| `theme` | 2,485 |
| `rooftop` | 2,235 |
| `windows` | 1,454 |
| `market` | 964 |
| `micro_details` | 889 |
| `vegetation` | 562 |
| `lights` | 527 |
| `vehicles` | 372 |
| `signage` | 358 |
| `soft_cloth` | 237 |
| `doors` | 157 |
| `street` | 139 |
| `power_infra` | 111 |
| `decor` | 5 |

---

## 4. Gate Results & Visual QA Captures

- **`python3 tools/part2/qa_zones.py --zone z20`:** **PASS (0 errors, 0 warnings)** across all 7 gates (`G0`–`G6`: all `0E / 0W`).
- **`next build --webpack`:** **PASS (exit 0)** — compiled cleanly, TypeScript passed, all 5 static routes built.
- **Visual QA (`research/qa/part2-z20/`):** 15 `/objectlab` captures across `day`, `golden`, and `night` lighting + `capture-stats.json`.

---

## 5. Edge Decisions, Weaknesses & Orchestrator Notes

- **Zero Demolitions:** All 4,394 procedural building footprints are replaced (`100.0%`) with non-overlapping placements.
- **Border Coordination:**
  - **East (`x=800` → `z21`):** `Iswari Lat` sits at `x=776.4, z=1620.8` inside `c11_14`, ~23.6 m west of the `z20`/`z21` border; `Tripolia Bazaar` and `Gangauri Bazaar` road modules stitch cleanly to `x=800`.
  - **North (`z=400` → `z14`/`z15`):** `Nahargarh Fort Road`, `New Rambah Road`, and `Brahmpuri Road` terminate within 1.5 m of `z=400`.
  - **West (`x=0` → `z16`/`z19`) & South (`z=2000` → `z23`/`z27`):** `Chandpol Bazaar`, `Vishnu Marg`, `Kishanpole Bazar Road`, `Baba Harish Chandra Marg`, `Khejron Ka Rasta`, and `Mishra Rajaji Ka Rasta` stitch cleanly to chunk boundaries.
- **Honest Limitations:**
  - Used existing catalog objects (`5,889` pool) throughout; Iswari Lat was composed from `heritage.mosque.minaret.*` + `heritage.chhatri.dome8.b` in `aged_ochre`/`buff_sandstone` since no dedicated `sargasuli` recipe exists in `heritage.*`.
  - Visual QA captures in `research/qa/part2-z20/` are `/objectlab` asset renders (day/golden/night) rather than full-world stitched street walkthroughs.
