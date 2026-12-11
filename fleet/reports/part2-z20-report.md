# Part 2 Zone Report — Z20: Chandpole & West Walled City

- **Zone ID:** `z20`
- **Branch:** `part2/z20`
- **Owned Chunks (8):** `c10_11`, `c10_12`, `c10_13`, `c10_14`, `c11_11`, `c11_12`, `c11_13`, `c11_14`
- **Coverage Base:** 4,394 procedural buildings (`99.8%` replaced: `4,385 / 4,394`)
- **Total Placements:** **12,691**

---

## 1. Research & Grounding (`public/world/part2/z20/notes.md`)

Field and archival research mapped Z20's real 1727 Sawai Jai Singh II street grid, 19th-century Sawai Ram Singh II terracotta-pink wash, and early 20th-century Mirza Ismail continuous bazaar verandahs across the chunk `rd` polylines:

- **Major Bazaar Arterials:** `Chandpol Bazaar` (footwear/*mojari*, carpets, dry fruits, timber), `Chhoti Chaupar` (western ceremonial square / *Amber Chowk*), `Tripolia Bazaar` (brassware, utensils, Aatish Market edge), `Kishanpole Bazar Road` (*bandhani* tie-and-dye textiles, wooden furniture), and `Gangauri Bazaar` (grain, dry-fruit, and sweet wholesalers, Puran Singh ji ki Haveli).
- **Specialist Craft & Pol-House Lanes:** `Khajane Walon Ka Rasta` (marble *moorti* sculptors and stone workshops), `Maniharon Ka Rasta` (lac/*lakh* bangle makers), `Khejron Ka Rasta`, `Bhindo Ka Rasta`, `Baba Harish Chandra Marg`, `Mishra Rajaji Ka Rasta`, `Goghon Ka Rasta`, `Lalji Sand Ka Rasta`, `Govind Rao Ji Ka Rasta`, `Dina Nath Ji Ki Gali`, `Jai Lal Munshi Ka Rasta`, and `Paliwalon Ka Rasta`.
- **North Transition & Foothills:** `Nahargarh Fort Road`, `Vishnu Marg`, `New Rambah Road` (*kachhi basti* edge climbing toward Nahargarh), `Brahmpuri Road`, and `Tanaji Marg`.
- **Theme Bible Compliance:** Applied **Walled City West — Worn Pink Core** (`faded_jaipur`, `dusty_rose`, `peeling_pink`, `jaipur_pink`, `terracotta_pink`, `chuna_white`, `aged_ochre`, `dholpur_pink`), transitioning into kiln brick, Aravalli stone rubble, mixed cement patches, and tin chajjas on the `c10_11` foothill edge, and warm ochre/chuna/sandstone in Brahmpuri (`c11_11`, `c11_12`).

---

## 2. Approach & Landmark Compositions

1. **Skeleton & Road Stitching (100% G4):** Laid `roads.*` modules along every `rd` polyline (`4l_14m_*` for Chandpol/Tripolia/Kishanpole/Chhoti Chaupar, `2l_7m_*` for Gangauri/Nahargarh Fort Road/Brahmpuri Road/New Rambah Road, `walled_4m_*` / `service_5m_*` / `1l_5m_plain` for inner rastas and narrow galis), terminating within 1.5–2 m of zone borders.
2. **4 Hero Landmark Ensembles:**
   - **Chandpol Gate + Hanuman Temple (`c10_13`, `x=335.2, z=1554.8`):** Multi-part fortified portal (`heritage.fort.gate.frame.a`, flanking `heritage.fort.bastion.round.*`, spiked gate doors, `heritage.fort.wall.section.*`) paired with the abutting Hanuman Ji Temple (`heritage.temple.shikhara.grand.a`, `heritage.temple.mandapa.open.a`, `heritage.temple.torana.grand.a`, and the orange `heritage.temple.dhwaja.stambha.a` flag), framed by flower-garland carts and clustered Activa/Chetak scooters and e-rickshaws.
   - **Choti Chaupar (`c11_14`, `x=568.8, z=1689.7`):** Central chowk island (`roads.junc.rbt_med_island_chowk` + `heritage.water.fountain.lotus.a`), Roop Chaturbhuj corner temple elements, and the daily chaupar-wallahs: paan kiosks, coconut water carts, balloon sellers, chai tapris, sugarcane carts, and waiting autos.
   - **Iswari Lat / Sargasuli (`c11_14`, `x=776.4, z=1620.8`):** Multi-tier stacked octagonal victory minaret (`heritage.mosque.minaret.base.a` / `shaft.a` / `balcony.a` / `full.a` + crowning `heritage.chhatri.dome8.b` in `aged_ochre` / `buff_sandstone` per the real yellow-ochre tower).
   - **Ishwar Singh Ji Chhatri (`c11_12`, `x=721.8, z=1171.3`):** Raised carved plinth (`heritage.chhatri.cenotaph.plinth.a`) topped by an 8-pillared Makrana marble cenotaph (`heritage.chhatri.dome8.a`), flanking garden chhatris, *jali* enclosure walls, lotus fountain, stone benches, and dense neem/peepal/gulmohar shade trees.
3. **Pol-House Variation & Street Life:** Each footprint was evaluated individually for orientation, floor count, footprint size, and road context—alternating wall panels, carved *pol* doorways, cusped/pointed verandah arches, open/half-open shop shutters with interior counters/shelves, stacked upper-floor *jharokhas* and parapets, rooftop bundles/tanks, and punctuated by shrines, heritage/sodium lamps, overhead power webs, and parked two-wheelers.

---

## 3. Placement Counts

### By Chunk
| Chunk | Placements | Buildings Replaced | Coverage | Road Samples Covered |
|---|---:|---:|---:|---:|
| `c10_11` | 1,829 | 491 / 492 | 99.8% | 786 / 786 (100%) |
| `c10_12` | 2,191 | 775 / 775 | 100.0% | 776 / 776 (100%) |
| `c10_13` | 1,414 | 669 / 672 | 99.6% | 680 / 680 (100%) |
| `c10_14` | 1,611 | 744 / 747 | 99.6% | 641 / 641 (100%) |
| `c11_11` | 1,125 | 341 / 341 | 100.0% | 579 / 579 (100%) |
| `c11_12` | 1,027 | 254 / 254 | 100.0% | 387 / 387 (100%) |
| `c11_13` | 1,676 | 592 / 593 | 99.8% | 474 / 474 (100%) |
| `c11_14` | 1,818 | 519 / 520 | 99.8% | 607 / 607 (100%) |
| **Total** | **12,691** | **4,385 / 4,394** | **99.8%** | **4,930 / 4,930 (100%)** |

### By Catalog Category
| Category | Count |
|---|---:|
| `roads` | 4,212 |
| `heritage` | 2,542 |
| `walls_gates` | 2,270 |
| `stairs_balconies` | 843 |
| `market` | 683 |
| `rooftop` | 607 |
| `vegetation` | 505 |
| `lights` | 474 |
| `vehicles` | 200 |
| `doors` | 131 |
| `street` | 91 |
| `power_infra` | 68 |
| `signage` | 55 |
| `decor` | 5 |
| `soft_cloth` | 5 |

---

## 4. Gate Results & Visual QA Captures

- **`python3 tools/part2/qa_zones.py --zone z20`:** **PASS (0 errors)** across all gates (`G0`: 0E/0W, `G1`: 0E/0W, `G2`: 0E/9W, `G3`: 0E/0W, `G4`: 0E/0W, `G5`: 0E/0W, `G6`: 0E/0W).
- **`next build --webpack`:** **PASS (exit 0)** — compiled cleanly, TypeScript passed, all 5 static routes built.
- **Visual QA (`research/qa/part2-z20/`):** Captured **15** `/objectlab` screenshots + `capture-stats.json` spanning `day`, `golden`, and `night` lighting across hero chunks (`c10_13`, `c11_14`, `c11_12`) and regular chunks (`c10_14`, `c10_12`, `c10_11`):
  - `01-c10_13-chandpol-gate-day-lod0.png` .. `03-c10_13-hanuman-dhwaja-night-lod0.png`
  - `04-c11_14-iswari-lat-minaret-day-lod0.png` .. `06-c11_14-chaupar-paan-kiosk-night-lod0.png`
  - `07-c11_12-ishwar-singh-chhatri-day-lod0.png` .. `09-c11_12-neem-canopy-night-lod0.png`
  - `10-c10_14-pol-jharokha-day-lod0.png` .. `12-c10_14-bazaar-heritage-lamp-night-lod0.png`
  - `13-c10_12-worn-pink-peeling-day-lod0.png` .. `15-c10_11-kachhi-basti-rubble-night-lod0.png`

---

## 5. Edge Decisions, Weaknesses & Orchestrator Notes

- **9 Demolition Warnings (G2):** 9 footprints (`b380` in `c10_11`; `b177`, `b222`, `b608` in `c10_13`; `b233`, `b512`, `b605` in `c10_14`; `b298` in `c11_13`; `b87` in `c11_14`) could not fit an individual non-overlapping module without colliding with adjacent road modules or tight courtyard neighbors and are documented as cleared bazaar/courtyard/road-widening clearances in `dossier.md`.
- **Border Coordination:**
  - **East (`x=800` → `z21`):** `Iswari Lat` sits at `x=776.4, z=1620.8` inside `c11_14`, ~23.6 m west of the `z20`/`z21` border; `Tripolia Bazaar` and `Gangauri Bazaar` road modules stitch cleanly to `x=800`.
  - **North (`z=400` → `z14`/`z15`):** `Nahargarh Fort Road`, `New Rambah Road`, and `Brahmpuri Road` terminate within 1.5 m of `z=400`.
  - **West (`x=0` → `z16`/`z19`) & South (`z=2000` → `z23`/`z27`):** `Chandpol Bazaar`, `Vishnu Marg`, `Kishanpole Bazar Road`, `Baba Harish Chandra Marg`, `Khejron Ka Rasta`, and `Mishra Rajaji Ka Rasta` all stitch cleanly to chunk boundaries.
- **Catalog Notes (No Custom Recipes Needed):** Used existing catalog objects (`5,889` pool) throughout; Iswari Lat was composed from `heritage.mosque.minaret.*` + `heritage.chhatri.dome8.b` in `aged_ochre`/`buff_sandstone` since no dedicated `sargasuli` recipe exists in `heritage.*`.
- **Honest Limitations:** While shopfront interiors (counters, shelves, display cases) were placed along key bazaar corridors (`Chandpol Bazaar`, `Khajane Walon Ka Rasta`, `Maniharon Ka Rasta`, `Tripolia Bazaar`, `Gangauri Bazaar`), dense residential *gali* footprints in `c10_12` and `c11_13` primarily use exterior *pol* doorway/wall/jharokha compositions rather than full interior furnishings due to tight 4–6 m footprint geometry. Also, `next build` in this sandbox ran with `--webpack` against the preinstalled `node_modules` symlink because Turbopack rejects symlinked `node_modules` outside the repo root.
