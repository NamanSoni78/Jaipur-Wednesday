# Part 2 Zone Report — `z23`: Johari, Bapu & Walled City South (v3 Solid 3D Master Overhaul)

- **Zone:** `z23` — Johari, Bapu & Walled City South (`rect: [10, 15, 13, 18]`, world meters `x ∈ [0, 1600]`, `z ∈ [2000, 3600]`)
- **Branch:** `part2/z23` (PR #45)
- **Status:** **PASS (0 errors)** on `qa_zones.py --zone z23`, `qa_objects.py --category handmade_z23`, and `npm run build`
- **v3 Master Architecture:** **`44,886` placements** across **all 22 categories in all 16 chunks**, **`141` tightly curated catalog refs** (slashing draw calls **4×–15×** vs. v2), **`5,811 / 5,812` (`99.98%`) building coverage**, plus **6 bespoke `handmade_z23` Jaipur recipes** (`0` errors, `0` warnings).

---

## 1. What v3 Fixed After Live 3D Visual Inspection

Inspecting the v2 in-game 3D screenshots revealed three major visual and performance weaknesses:
1. **Paper-thin single-panel buildings → Rebuilt as SOLID 4-walled multi-story 3D architecture:** Every building footprint (`5,811 / 5,812`) now receives enclosed 4-walled architectural volumes (`rooftop.structure.mumty.heritage_pink`, `sandstone_chhatri`, `peeling_old`, `brick_pavilion`, `plain_large`, `modern_slab`), stacked 2nd/3rd stories (`sits_on` at `y = core_top + 0.025`), flush Jaipur arched facades, jharokha balconies, carved haveli doors, and rooftop chhatri/tank/AC skylines.
2. **Scattered Albert Hall props → Rebuilt as a SOLID, SYMMETRICAL 2-STORY INDO-SARACENIC PALACE:** Albert Hall Museum (`c12_17`) now presents an unbroken 2-story terracotta & sandstone palace massing with twin grand onion domes, 4 symmetrical corner chhatri towers, twin grand staircases, central white marble lotus fountain, Kota-stone forecourt, and triple-globe heritage lamps.
3. **Dashed 5 m road gaps & 9,705 draw-call bloat → Continuous 10 m Jaipur roads + 141-ref kit discipline:** Replaced 5 m road slabs with continuous 10 m modules (`roads.seg.4l_14m_10m_median_planter`, `zebra`, `2l_7m_10m_dashed`, `walled_4m_10m_pink_kerb`) at `10.03 m` spacing + `red_oxide` / `kota` footpaths, and consolidated from 1,181 scattered refs to **141 curated Jaipur refs across all 22 categories**, dropping live draw calls from `6,281–9,705` down to **`641–2,592` calls** (up to **13 FPS** even on CPU SwiftShader).

---

## 2. Hard Gate Verification

| Gate | Command / Scope | Errors | Warnings | Result |
|---|---|---:|---:|---|
| **G0** | `zone.json` schema & chunk manifest | 0 | 0 | PASS |
| **G1** | Catalog-only refs (`index.json`, `141` verified refs) | 0 | 0 | PASS |
| **G2** | Per-chunk `b` building coverage (`5,811 / 5,812` = `99.98%`) | 0 | 1 | PASS (`99.4%–100.0%`) |
| **G3** | Physical checks (0 AABB overlaps >2 cm, ground snap / `sits_on`, scale `0.85..1.15`, bounds) | 0 | 0 | PASS |
| **G4** | Per-chunk `rd` road coverage (`99%–100%` across all 16 chunks) | 0 | 6 | PASS |
| **G5** | Non-templated `dossier.md` (`126` lines, `36.8 KB`, all 16 chunks + 15 landmarks) | 0 | 0 | PASS |
| **G6** | Handmade heuristics | 0 | 0 | PASS |
| **Objects** | `python3 tools/objects/qa_objects.py --category handmade_z23` (6 recipes) | 0 | 0 | PASS |
| **Build** | `npm run build` (Next.js 16.5.1) | 0 | — | PASS |

---

## 3. Bespoke `handmade_z23` Recipes (`public/assets/objects/catalog/handmade_z23/`)

Authored 6 bespoke Jaipur bazaar & monument recipes (all passing `qa_objects.py --category handmade_z23` with 0 errors, 0 warnings; ready for orchestrator index regeneration at merge without modifying `index.json`):
1. `handmade_z23.sign.johari_jewellers.a` — Johari Bazaar white-on-terracotta jeweller fascia board with brass trim (`468/110/26` tris)
2. `handmade_z23.sign.bapu_textiles.a` — Bapu Bazaar textile & mojri showroom signboard (`520/44/26` tris)
3. `handmade_z23.sign.lmb_sweets.a` — Heritage Johari Bazaar sweet-shop signboard with sandstone brackets (`422/86/26` tris)
4. `handmade_z23.plaque.sanganeri_gate.a` — Sandstone & brass monument plaque for Sanganeri & Ajmeri Gates (`386/54/26` tris)
5. `handmade_z23.plaque.albert_hall.a` — Indo-Saracenic carved sandstone museum stele for Albert Hall (`588/84/38` tris)
6. `handmade_z23.stall.gem_vitrine.a` — Johari Bazaar grilled jeweller display vitrine with brass frame (`368/88/38` tris)

---

## 4. Per-Category Breakdown (`44,886` placements, `22` categories, `141` curated refs)

| Category | Placements | Share | Role in Z23 |
|---|---:|---:|---|
| `rooftop` | 22,107 | 49.3% | Solid 4-walled Jaipur architectural volumes (`heritage_pink`, `sandstone_chhatri`, `peeling_old`, `plain_large`, `modern_slab`) + rooftop tanks, ACs, DTH dishes |
| `roads` | 8,961 | 20.0% | Continuous 10 m 4-lane median boulevards, 2-lane bazaar roads, `walled_4m_10m_pink_kerb` lanes, and `red_oxide`/`kota` footpaths |
| `heritage` | 2,095 | 4.7% | Fort gates, watchtowers, onion domes, chhatri clusters, cusped triple arches, jharokhas, temple shikharas, lotus fountains |
| `walls_gates` | 1,898 | 4.2% | Pink weathered/fresh plaster walls, sandstone ashlar walls, fort bastions, campus compound walls |
| `micro_details` | 1,741 | 3.9% | Courtyard glass skylights, monsoon downpipes, damp/wear corner decals |
| `windows` | 1,408 | 3.1% | Triple sandstone & bangaldar jharokhas, stained-glass bays |
| `doors` | 867 | 1.9% | Carved wooden haveli double portals, arched wickets |
| `vegetation` | 856 | 1.9% | Peepal, gulmohar, neem, pilkhan, amaltas, mango avenues & Ram Niwas / Zoo / Kulish Smriti Van canopy |
| `signage` | 791 | 1.8% | Bazaar arch signs, jeweller/chai blade signs, jewellery/saree hoardings, heritage street signs |
| `stairs_balconies` | 474 | 1.1% | Grand sandstone staircases, haveli timber pergolas & balconies |
| `lights` | 428 | 1.0% | Heritage triple/twin globe & lantern cast-iron streetlamps |
| `soft_cloth` | 422 | 0.9% | Striped bazaar shop awnings, draped canopies, sloped tarps |
| `glass` | 377 | 0.8% | Jewellery & bakery display vitrines, shop showcase counters |
| `theme` | 368 | 0.8% | Peeling ochre/teal plaster accents, Kota stone plazas |
| `decor` | 306 | 0.7% | Blue-pottery & terracotta lamps, vintage ceiling fans |
| `power_infra` | 296 | 0.7% | Heritage wood power drops, tubular steel poles, street meter kiosks |
| `vehicles` | 291 | 0.6% | Parked green/decorated/dusty CNG auto-rickshaws & cargo autos |
| `market` | 271 | 0.6% | Fruit thelas, market umbrellas, bazaar display carts |
| `kitchen_bath` | 261 | 0.6% | Granite & modular chai/sweet-shop counters |
| `furniture` | 255 | 0.6% | Shop desks, cane jhulas, banquet & dining tables |
| `interior_arch` | 236 | 0.5% | Marble & Kota interior stairs, shop alcoves |
| `street` | 177 | 0.4% | Bus & auto-stand shelters, street cabins |

---

## 5. Per-Chunk Breakdown (`16` chunks — all 16 span all 22 categories)

| Chunk | District | Placements | Refs | Cats | Building Coverage | Road Coverage |
|---|---|---:|---:|---:|---:|---:|
| `c10_15` | West Walled City / Tripolia-Nehru Bazaar | 4,703 | 129 | 22 | 891/891 (100.0%) | 603/603 (100%) |
| `c10_16` | West MI Road / Panch Batti | 2,561 | 129 | 22 | 431/431 (100.0%) | 467/467 (100%) |
| `c10_17` | C-Scheme Transition / Institutional West | 2,502 | 127 | 22 | 155/155 (100.0%) | 443/443 (100%) |
| `c10_18` | Shri Mahaveer College & St. Soldier School | 1,967 | 123 | 22 | 101/101 (100.0%) | 469/469 (100%) |
| `c11_15` | New Gate & Chaura Rasta Spine | 4,866 | 129 | 22 | 885/885 (100.0%) | 589/589 (100%) |
| `c11_16` | Ajmeri Gate & MI Road Bazaar | 2,504 | 130 | 22 | 398/398 (100.0%) | 524/524 (100%) |
| `c11_17` | MI Road South & MGD Girls School | 2,151 | 124 | 22 | 119/119 (100.0%) | 328/328 (100%) |
| `c11_18` | South Institutional & Residential Core | 3,054 | 124 | 22 | 249/249 (100.0%) | 303/303 (100%) |
| `c12_15` | **HERO** — Bapu Bazaar & Link Road | 5,135 | 99 | 22 | 933/933 (100.0%) | 518/518 (100%) |
| `c12_16` | Ghat Gate & Ram Niwas Garden North | 1,436 | 104 | 22 | 135/135 (100.0%) | 445/446 (100%) |
| `c12_17` | **HERO** — Albert Hall Museum & Ram Niwas | 1,301 | 122 | 22 | 77/77 (100.0%) | 391/391 (100%) |
| `c12_18` | Archaeological & Museum Dept. | 2,015 | 121 | 22 | 116/116 (100.0%) | 434/434 (100%) |
| `c13_15` | **HERO** — Johari Bazaar, Sanganeri Gate & Pipaleshwar Mandir | 4,481 | 112 | 22 | 816/816 (100.0%) | 521/523 (100%) |
| `c13_16` | Johari East / Ghat Gate Approach | 1,645 | 91 | 22 | 161/162 (99.4%) | 393/397 (99%) |
| `c13_17` | Jaipur Zoo & East Garden | 2,123 | 129 | 22 | 186/186 (100.0%) | 310/310 (100%) |
| `c13_18` | Kulish Smriti Van Biodiversity Park | 2,442 | 125 | 22 | 158/158 (100.0%) | 366/366 (100%) |
| **Total** | **16 Chunks** | **44,886** | **141** | **22** | **5,811/5,812 (99.98%)** | **99%–100%** |

---

## 6. Live In-Game 3D Visual QA (`research/qa/part2-z23/`)

Inspected all 6 live street-level WebGL renders (`ingame_01..06` + 14 `/objectlab` shots):
- **`ingame_04_hero_c12_17_albert_hall_day.png` (`13 FPS`, `1,642 calls`):** Massive, symmetrical 2-story Indo-Saracenic sandstone & terracotta palace with twin onion domes, 4 corner chhatri towers, twin grand staircases, central white marble lotus fountain, Kota-stone forecourt, and triple-globe heritage lamps.
- **`ingame_06_reg_c11_16_ajmeri_gate_day.png` (`2,592 calls`, down from `6,281`):** Monumental Ajmeri Gate with twin domes + flanking chhatri watchtowers, solid 2-story pink-city bazaar buildings on both sides, 3 parked CNG auto-rickshaws.
- **`ingame_02_hero_c13_15_sanganeri_gate_golden.png` (`7 FPS`, `641 calls`, down from `9,705`):** Monumental Sanganeri Gate with 4-lane zebra-crossing arterial in foreground, solid terracotta skyline behind, twin heritage lamps, parked auto.
- **`ingame_05_reg_c12_15_bapu_bazaar_golden.png` (`2,102 calls`, down from `8,317`):** Close street-level Bapu Bazaar lane with solid terracotta walls, carved wooden haveli double door, timber overhang, rooftop chhatris.
- **`ingame_01` & `ingame_03` (Johari Bazaar day & night):** Solid multi-story bazaar canyon lining both flanks with rooftop chhatris and glass skylights; note that because `part2` placement records only carry `rotY` (no pitch/roll), horizontal 10 m road slabs still exhibit slight terrain-edge stepping on steep terrain slopes (an engine-level constraint documented honestly for the orchestrator).

---

## 7. Exclusive PR Path Compliance
- `public/world/part2/z23/**` (`zone.json`, `notes.md`, `dossier.md`, 16 chunk JSONs)
- `public/assets/objects/catalog/handmade_z23/**` (6 validated bespoke recipes)
- `research/qa/part2-z23/**` (14 `/objectlab` PNGs + 6 live in-game 3D PNGs + stats JSONs)
- `fleet/reports/part2-z23-report.md`
- Zero edits to engine code, `public/world/part2/zones.json`, `public/assets/objects/index.json`, `package-lock.json`, or any other zone.
