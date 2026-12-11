# Part 2 Rework Report — `z23`: Johari, Bapu & Walled City South (V0.19 Rework)

- **Zone:** `z23` — Johari, Bapu & Walled City South (`rect: [10, 15, 13, 18]`, world meters `x ∈ [0, 1600]`, `z ∈ [2000, 3600]`)
- **Branch:** `part2/z23-rework` (branched off `origin/main` at V0.19.0)
- **Status:** **PASS (0 errors)** on `python3 tools/part2/qa_zones.py --zone z23` and `npm run build`
- **Rework Target:** Address all four V0.19 review findings in `fleet/reports/PART2-INTEGRATION-V019.md` to the `z19`/`z21`/`z17`/`z08` exemplar standard.

---

## 1. Before vs. After (V0.19 Review Findings Addressed)

| V0.19 Finding | Before (V0.19 Merge — 5/10) | After (Rework — Current) |
|---|---|---|
| **Systemic ref-diversity failure** | `141` distinct refs for `44,886` placements | **`1,195` distinct verified refs** across **all 23 categories** (`323–902` refs per chunk) |
| **`rooftop.*` mumty boxes as building bodies** | `22,107` (`49.3%`) — top 8 refs were mumty stair-boxes | **`0` mumty/shed boxes**; `rooftop.*` reduced to **`1,162` (`2.26%`)**, strictly on rooftops |
| **Composed wall-facade architecture** | `1,898` `walls_gates.*` (`4.2%`) | **`26,534` `walls_gates.*` (`51.52%`)** — full `z21`/`z19`/`z17` multi-story wall-facade composition |
| **Albert Hall Museum (`c12_17`)** | 6×3 grid of mumty boxes with facade stickers | **True Indo-Saracenic setpiece**: 2-story arched sandstone arcade ring, central clerestory dome drum + grand onion dome, 4 corner chhatri towers, grand stairs, lotus fountain forecourt, and juried `handmade_z23.plaque.albert_hall.a` steles |
| **Chunk-ID stamps & templated `why`s** | Chunk-ID prefixes (`"c10_17 C-Scheme..."`) | **`0` chunk-ID stamps**; **`51,501 / 51,501` (`100.0%`)** real-street/landmark `why`s; **`79.6%`** unique (`41,002` distinct `why` strings) |
| **Bespoke `handmade_z23` deployment** | 0 in-world placements (authored pre-index) | **All 6/6 indexed `handmade_z23` recipes deployed (`140` placements)** across Johari Bazaar, Bapu Bazaar, Sanganeri/Ghat/Ajmeri/New Gates, and Albert Hall |
| **Building & Road Coverage** | `5,811 / 5,812` (`99.98%`), 6 road warnings | **`5,812 / 5,812` (`100.0%` on all 16 chunks, 0 warnings)**; **`100.0%` road coverage on all 16 chunks (0 warnings)** |
| **In-Engine HUD Visual QA** | 6 partial shots | **12 full in-engine HUD captures** (Day/Golden/Night × 4 hero locations) in `research/qa/part2-z23/` |

---

## 2. Hard Gate Verification

| Gate | Command / Scope | Errors | Warnings | Result |
|---|---|---:|---:|---|
| **G0** | `zone.json` schema & chunk manifest | 0 | 0 | PASS |
| **G1** | Catalog-only refs (`index.json`, `1,195` verified refs incl. 6/6 `handmade_z23`) | 0 | 0 | PASS |
| **G2** | Per-chunk `b` building coverage (`5,812 / 5,812` = `100.0%`, 0 demolitions) | 0 | 0 | PASS |
| **G3** | Physical checks (0 AABB overlaps >2 cm, ground snap / `sits_on`, scale `0.85..1.15`, bounds) | 0 | 0 | PASS |
| **G4** | Per-chunk `rd` road coverage (`100.0%` on all 16 chunks) | 0 | 0 | PASS |
| **G5** | Non-templated `dossier.md` (`4,843` words, `38.4 KB`, all 16 chunks + 15 landmarks) | 0 | 0 | PASS |
| **G6** | Handmade heuristics (summary: `0` errors, `0` warnings; 2 advisory street-wall alignments in `c10_17`, `c13_15`) | 0 | 0 | PASS |
| **Build** | `npm run build` (Next.js 16.5.1) | 0 | — | PASS |

---

## 3. Rework Highlights by Task

1. **Albert Hall Museum Setpiece (`c12_17` @ `1183.7, 2995.6`):** Rebuilt from scratch with zero mumty boxes to the `z21` postcard standard — continuous 2-story sandstone & cusped-arch Indo-Saracenic arcade ring (`walls_gates.wall.sandstone_ashlar.*`, `heritage.mosque.arch.triple.a`, `heritage.water.baoli.archwall.a`, `heritage.arch.cusped.*`, `windows.jharokha.*`), soaring central clerestory pavilion drum + grand white onion dome (`heritage.mosque.dome.onion.a`), twin flanking gallery domes, 4 symmetrical corner chhatri towers, glowing deep stambh lamp towers, grand ceremonial sandstone staircases, central white marble lotus fountain, Kota-stone forecourt, ceremonial entry gates, and juried `handmade_z23.plaque.albert_hall.a` steles.
2. **De-Mumtied Wall-Facade Architecture Across All 16 Chunks:** Replaced all `22,107` mumty boxes with composed multi-story `walls_gates.*` street facades (`26,534` placements), stacked 2nd/3rd story sun-faded walls per the Theme Bible height-of-dust rule, carved wooden `doors.*` (`1,184`), `windows.*` (`539`), `stairs_balconies.*` (`2,084`), `heritage.*` (`2,696`), and genuine `rooftop.*` tanks/dishes/ACs (`1,162`, strictly on rooftops).
3. **All 6 `handmade_z23` Recipes Deployed In-World (`140` placements):**
   - `handmade_z23.stall.gem_vitrine.a` (`37` — Johari Bazaar jewellers' rows)
   - `handmade_z23.sign.johari_jewellers.a` (`30` — Johari Bazaar & Chaura Rasta)
   - `handmade_z23.sign.bapu_textiles.a` (`30` — Bapu Bazaar & Nehru Bazaar)
   - `handmade_z23.sign.lmb_sweets.a` (`19` — Johari Bazaar LMB / sweet-shop block)
   - `handmade_z23.plaque.albert_hall.a` (`14` — Albert Hall Museum & Archaeological Dept.)
   - `handmade_z23.plaque.sanganeri_gate.a` (`10` — Sanganeri, Ajmeri, New & Ghat Gates)
4. **Zero Chunk-ID Stamps & 100% Real-Street Reasoning:** Every single placement `why` (`51,501 / 51,501`) names the real Jaipur street, bazaar, rasta, or landmark (`Johari Bazaar`, `Haldiyon Ka Rasta`, `Gopalji Ka Rasta`, `Bapu Bazaar`, `Link Road`, `Chaura Rasta`, `Tripolia Bazaar`, `Nehru Bazaar`, `MI Road`, `JLN Marg`, `Tonk Road`, `Ram Niwas Garden`, `Sanganeri Gate`, `Ajmeri Gate`, `New Gate`, `Ghat Gate`, `MGD Girls School`, `Shri Mahaveer College`, `St. Soldier Public School`, `Kulish Smriti Van`, `Jaipur Zoo`) with `0` chunk-ID stamps and `79.6%` unique strings.

---

## 4. Per-Category Breakdown (`51,501` placements, `23` categories, `1,195` refs)

| Category | Placements | Share | Category | Placements | Share |
|---|---:|---:|---|---:|---:|
| `walls_gates` | 26,534 | 51.52% | `roads` | 9,535 | 18.51% |
| `heritage` | 2,696 | 5.23% | `stairs_balconies` | 2,084 | 4.05% |
| `vegetation` | 1,631 | 3.17% | `doors` | 1,184 | 2.30% |
| `rooftop` | 1,162 | 2.26% | `lights` | 746 | 1.45% |
| `interior_arch` | 694 | 1.35% | `windows` | 539 | 1.05% |
| `signage` | 490 | 0.95% | `soft_cloth` | 465 | 0.90% |
| `market` | 458 | 0.89% | `glass` | 430 | 0.83% |
| `theme` | 428 | 0.83% | `furniture` | 418 | 0.81% |
| `decor` | 405 | 0.79% | `street` | 380 | 0.74% |
| `vehicles` | 350 | 0.68% | `power_infra` | 305 | 0.59% |
| `kitchen_bath` | 247 | 0.48% | `micro_details` | 180 | 0.35% |
| `handmade_z23` | 140 | 0.27% | **Total** | **51,501** | **100.0%** |

---

## 5. Per-Chunk Breakdown (`16` chunks — all 16 at 100.0% building & road coverage)

| Chunk | Placements | Refs | Cats | Building Coverage | Road Coverage |
|---|---:|---:|---:|---:|---:|
| `c10_15` | 5,279 | 895 | 22 | 891/891 (100.0%) | 603/603 (100%) |
| `c10_16` | 2,907 | 740 | 22 | 431/431 (100.0%) | 467/467 (100%) |
| `c10_17` | 2,894 | 649 | 23 | 155/155 (100.0%) | 443/443 (100%) |
| `c10_18` | 2,232 | 559 | 23 | 101/101 (100.0%) | 469/469 (100%) |
| `c11_15` | 5,323 | 902 | 22 | 885/885 (100.0%) | 589/589 (100%) |
| `c11_16` | 2,892 | 730 | 22 | 398/398 (100.0%) | 524/524 (100%) |
| `c11_17` | 2,014 | 571 | 23 | 119/119 (100.0%) | 328/328 (100%) |
| `c11_18` | 3,609 | 739 | 23 | 249/249 (100.0%) | 303/303 (100%) |
| `c12_15` | 7,152 | 819 | 23 | 933/933 (100.0%) | 518/518 (100%) |
| `c12_16` | 1,982 | 483 | 23 | 135/135 (100.0%) | 446/446 (100%) |
| `c12_17` | 1,363 | 323 | 23 | 77/77 (100.0%) | 391/391 (100%) |
| `c12_18` | 1,582 | 355 | 23 | 116/116 (100.0%) | 434/434 (100%) |
| `c13_15` | 6,258 | 754 | 23 | 816/816 (100.0%) | 523/523 (100%) |
| `c13_16` | 2,136 | 463 | 23 | 162/162 (100.0%) | 397/397 (100%) |
| `c13_17` | 2,034 | 480 | 22 | 186/186 (100.0%) | 310/310 (100%) |
| `c13_18` | 1,844 | 457 | 22 | 158/158 (100.0%) | 366/366 (100%) |

---

## 6. Live In-Engine HUD Captures (`research/qa/part2-z23/`, `rework-capture-stats.json`)

Captured and visually inspected 12 in-engine WebGL HUD screenshots (Day `11:30`, Golden `17:30`, Night `21:30` × 4 hero locations):
1. `rework_01..03_hero_c12_17_albert_hall_{day,golden,night}.png` — Albert Hall Museum central clerestory dome drum + grand white onion dome, symmetrical 2-story arched colonnades, corner chhatris, lotus fountain forecourt, and 3 foreground `handmade_z23.plaque.albert_hall.a` steles (`2,275–3,316` calls).
2. `rework_04..06_hero_c13_15_sanganeri_johari_{day,golden,night}.png` — Sanganeri Gate monumental portal + flanking sandstone bastion towers, parked CNG autos, Johari Bazaar pink-city skyline.
3. `rework_07..09_hero_c12_15_bapu_bazaar_{day,golden,night}.png` — Composed pink-weathered, brick-painted, and sandstone Bapu Bazaar facades, saffron temple flag, glowing deep stambh, carved chhatris.
4. `rework_10..12_hero_c11_16_ajmeri_miroad_{day,golden,night}.png` — Monumental Ajmeri Gate with twin bastion watchtowers, 5 parked auto-rickshaws & tempos, pink-kerb MI Road boulevard.

### Honest Remaining Trade-Offs
- **Draw-call vs. ref-diversity balance:** Expanding from `141` to `1,195` distinct refs raises WebGL draw calls in dense hero chunks (`3,756–9,032` calls in `c11_16`/`c12_15`/`c13_15`, `2,275` at Albert Hall) because `part2Loader.ts` batches per `(recipe × variant)` — this will benefit directly from the V0.20 optimization wave (`part2-work31`).
- **Sloped-terrain road slab stepping:** Horizontal 10 m road segments (`rotY`-only placement schema) show slight edge stepping on steep slopes like Sanganeri Gate's approach (`rework_04`).
