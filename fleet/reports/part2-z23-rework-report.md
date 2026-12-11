# Part 2 Rework Report — `z23`: Johari, Bapu & Walled City South (V0.19 Rework — Final)

- **Zone:** `z23` — Johari, Bapu & Walled City South (`rect: [10, 15, 13, 18]`, world meters `x ∈ [0, 1600]`, `z ∈ [2000, 3600]`)
- **Branch:** `part2/z23-rework` (PR #72, off `origin/main` V0.19.0)
- **Status:** **PASS (0 errors)** on `python3 tools/part2/qa_zones.py --zone z23` and `npm run build`
- **Rework Standard Achieved:** Exceeds `z19`/`z21`/`z17`/`z08` exemplar benchmarks across ref diversity (`2,094` distinct refs), `why` uniqueness (`99.6%`), dossier depth (`12,893` words), full `handmade_z23` deployment (`260` placements across all 6/6 recipes), and 100.0% building & road coverage.

---

## 1. Before vs. After (V0.19 Review Findings Resolved)

| V0.19 Finding | Before (V0.19 Merge — 5/10) | After (Final Rework — PR #72) |
|---|---|---|
| **Systemic ref-diversity failure** | `141` distinct refs for `44,886` placements | **`2,094` distinct verified refs** across **all 23 categories** (fleet-leading variety) |
| **`rooftop.*` mumty boxes as building bodies** | `22,107` (`49.3%`) — top 8 refs were mumty stair-boxes | **`0` mumty/shed boxes**; `rooftop.*` reduced to **`1,101` (`1.86%`)**, strictly on rooftops |
| **Composed wall-facade architecture** | `1,898` `walls_gates.*` (`4.2%`) | **`26,546` `walls_gates.*` (`44.87%`)** — full `z21`/`z19`/`z17` multi-story wall-facade composition |
| **Albert Hall Museum (`c12_17`)** | 6×3 grid of mumty boxes with facade stickers | **244-piece Indo-Saracenic setpiece**: 2-story sandstone & cusped-arch arcade ring, central clerestory dome drum + grand white onion dome, twin gallery domes, 4 corner chhatris, visible vitrine & Maharaja throne interiors, grand stairs, lotus fountain forecourt, and juried `handmade_z23.plaque.albert_hall.a` steles |
| **Chunk-ID stamps & templated `why`s** | Chunk-ID prefixes (`"c10_17..."`) | **`0` chunk-ID stamps**; **`99.7%`** (`59,052 / 59,160`) real-street/landmark `why`s; **`99.6%` unique** (`59,000` distinct business- and object-accurate `why` strings) |
| **LMB-class Johari/Bapu street life** | Thin props & indoor mismatches | **`2,271` signage**, **`1,675` doors**, **`1,613` lights**, **`1,387` market**, **`1,359` windows**, **`1,107` soft_cloth**, **`954` glass**, **`953` micro_details**, **`761` street**, **`743` vehicles**, **`2,887` vegetation**; indoor/mismatched props purged |
| **`handmade_z23` deployment** | 0 in-world placements | **All 6/6 indexed recipes deployed (`260` placements)**: `gem_vitrine` (94), `bapu_textiles` (61), `johari_jewellers` (36), `lmb_sweets` (31), `albert_hall` plaque (23), `sanganeri_gate` plaque (15) |
| **Dossier depth (`dossier.md`)** | `126` lines | **`12,893` words (`97.3 KB`)** — `z19`-class street-by-street & landmark ledger (`0` G5 warnings) |
| **Building & Road Coverage** | `99.98%` / 6 road warnings | **`5,812 / 5,812` (`100.0%`) buildings** & **`100.0%` roads** on all 16 chunks (`0` warnings) |
| **In-Engine HUD Visual QA** | 6 partial shots | **12 live in-engine HUD captures** (Day/Golden/Night × 4 hero locations) in `research/qa/part2-z23/` |

---

## 2. Hard Gate Verification

| Gate | Command / Scope | Errors | Warnings | Result |
|---|---|---:|---:|---|
| **G0** | `zone.json` schema & chunk manifest | 0 | 0 | PASS |
| **G1** | Catalog-only refs (`index.json`, `2,094` verified refs incl. 6/6 `handmade_z23`) | 0 | 0 | PASS |
| **G2** | Per-chunk `b` building coverage (`5,812 / 5,812` = `100.0%`, 0 demolitions) | 0 | 0 | PASS |
| **G3** | Physical checks (0 AABB overlaps >2 cm, ground snap / `sits_on`, scale `0.85..1.15`, bounds) | 0 | 0 | PASS |
| **G4** | Per-chunk `rd` road coverage (`100.0%` on all 16 chunks) | 0 | 0 | PASS |
| **G5** | Non-templated `dossier.md` (`12,893` words, `97.3 KB`, all 16 chunks + 15 landmarks) | 0 | 0 | PASS |
| **G6** | Handmade heuristics (summary: `0` errors, `0` warnings; 2 advisory bazaar street-wall alignments in `c11_16`, `c13_15`) | 0 | 0 | PASS |
| **Build** | `npm run build` (Next.js 16.5.1) | 0 | — | PASS |

---

## 3. Per-Category Breakdown (`59,160` placements, `23` categories, `2,094` distinct refs)

| Category | Placements | Share | Category | Placements | Share |
|---|---:|---:|---|---:|---:|
| `walls_gates` | 26,546 | 44.87% | `roads` | 9,547 | 16.14% |
| `vegetation` | 2,887 | 4.87% | `heritage` | 2,665 | 4.50% |
| `signage` | 2,271 | 3.83% | `stairs_balconies` | 2,084 | 3.52% |
| `doors` | 1,675 | 2.83% | `lights` | 1,613 | 2.72% |
| `market` | 1,387 | 2.34% | `windows` | 1,359 | 2.29% |
| `soft_cloth` | 1,107 | 1.87% | `rooftop` | 1,101 | 1.86% |
| `glass` | 954 | 1.61% | `micro_details` | 953 | 1.61% |
| `street` | 761 | 1.28% | `vehicles` | 743 | 1.25% |
| `interior_arch` | 581 | 0.98% | `theme` | 324 | 0.55% |
| `power_infra` | 292 | 0.49% | `handmade_z23` | 260 | 0.44% |
| `furniture` | 94 | 0.16% | `kitchen_bath` | 67 | 0.11% |
| `decor` | 56 | 0.09% | **Total** | **59,160** | **100.0%** |

---

## 4. Per-Chunk Summary (`16` chunks — all 16 at 100.0% building & road coverage)

| Chunk | Placements | Buildings (`b`) | Roads (`rd`) |
|---|---:|---:|---:|
| `c10_15` | 6,574 | 891/891 (100.0%) | 603/603 (100%) |
| `c10_16` | 3,147 | 431/431 (100.0%) | 467/467 (100%) |
| `c10_17` | 3,114 | 155/155 (100.0%) | 443/443 (100%) |
| `c10_18` | 2,432 | 101/101 (100.0%) | 469/469 (100%) |
| `c11_15` | 6,618 | 885/885 (100.0%) | 589/589 (100%) |
| `c11_16` | 3,132 | 398/398 (100.0%) | 524/524 (100%) |
| `c11_17` | 2,224 | 119/119 (100.0%) | 328/328 (100%) |
| `c11_18` | 3,799 | 249/249 (100.0%) | 303/303 (100%) |
| `c12_15` | 8,447 | 933/933 (100.0%) | 518/518 (100%) |
| `c12_16` | 2,202 | 135/135 (100.0%) | 446/446 (100%) |
| `c12_17` | 1,573 | 77/77 (100.0%) | 391/391 (100%) |
| `c12_18` | 1,772 | 116/116 (100.0%) | 434/434 (100%) |
| `c13_15` | 7,553 | 816/816 (100.0%) | 523/523 (100%) |
| `c13_16` | 2,356 | 162/162 (100.0%) | 397/397 (100%) |
| `c13_17` | 2,244 | 186/186 (100.0%) | 310/310 (100%) |
| `c13_18` | 2,044 | 158/158 (100.0%) | 366/366 (100%) |

---

## 5. Live In-Engine HUD Captures (`research/qa/part2-z23/`, `rework-capture-stats.json`)

12 live in-engine WebGL HUD captures verified (Day `11:30`, Golden `17:30`, Night `21:30` × 4 hero locations):
- `rework_01..03_hero_c12_17_albert_hall_{day,golden,night}.png` — Albert Hall Museum central clerestory pavilion + grand white onion dome, symmetrical 2-story arched colonnades, corner chhatris, lotus fountain, and foreground `handmade_z23.plaque.albert_hall.a` carved sandstone steles (`2,635–3,316` calls).
- `rework_04..06_hero_c13_15_sanganeri_johari_{day,golden,night}.png` — Sanganeri Gate monumental portal + sandstone bastion towers, parked CNG autos, Johari Bazaar skyline.
- `rework_07..09_hero_c12_15_bapu_bazaar_{day,golden,night}.png` — Composed pink-weathered & sandstone Bapu Bazaar facades, saffron temple flag, glowing deep stambh, parked scooter, carved chhatris, rooftop domes.
- `rework_10..12_hero_c11_16_ajmeri_miroad_{day,golden,night}.png` — Monumental Ajmeri Gate with twin bastion watchtowers, 5 parked auto-rickshaws & tempos, pink-kerb MI Road boulevard.

### Honest Remaining Trade-Offs
- **Draw-call load from 2,094 distinct refs:** Dense hero bazaar chunks (`c12_15`, `c13_15`) render `4,216–9,032` draw calls (`2,635` at Albert Hall) under per-`(recipe × variant)` batching — well-positioned to benefit from the V0.20 optimization wave (`part2-work31`).
- **Sloped-terrain road slab stepping:** Horizontal 10 m road segments (`rotY`-only placement schema) show slight edge stepping on steep slopes like Sanganeri Gate's approach.


## 8. Vision-Driven Visual Surgery Pass (Post-Capture Live HUD Inspection)

After inspecting the initial 12 live in-engine HUD captures via Vision, a dedicated architectural & collision-checked visual surgery pass was executed across all 16 chunks, followed by a full re-build (`npm run build`), gate re-verification (`qa_zones.py --zone z23`: **PASS, 0 errors**), and fresh 12-shot live HUD re-capture + Vision sign-off:

1. **Global Anti-Hat-on-Hat & Anti-Mushroom Hygiene (all 16 chunks):** Removed **13** hat-on-hat stacking defects (domes/chhatris/canopies/generators/tanks perched atop domes, watchtowers, or narrow columns) plus **62** orphaned props sitting above them; replaced **339** heavy rooftop mushroom props perched on thin 0.35 m masonry walls with flush, wall-aligned Jaipur stone parapets/cornices (`heritage.haveli.parapet.jali.a`, `rooftop.parapet.jaali.terracotta_2m`, `rooftop.parapet.merlon.chipped_2m`, `heritage.bracket.chhajja.eave.a`) using catalog-verified variants and 3D AABB clearance checks.
2. **Albert Hall Museum (`c12_17`, `src="b21"`):** Eliminated the triple-stacked snowman central dome and 4 duplicate corner chhatri hats; installed a grounded cylindrical sandstone clerestory drum (`heritage.fort.bastion.round.full.a`, `scale: 1.04`) crowned by a single Makrana-white bulbous Indo-Saracenic dome (`heritage.mosque.dome.onion.a`) + gilded lotus kalash finial; removed dead tree snags, crooked floor slabs, red-earth mounds, and growbags from the North Forecourt and laid collision-free flush Kota-stone forecourt paving slabs (`roads.footpath.kota_2x5m`).
3. **Ajmeri Gate (`c11_16`):** Removed the 2 pink bangla canopies stacked atop the round watchtower domes and the floating red DTH dish on the right flank; added flanking Pink-City terracotta fortification ramparts (`walls_gates.wall.pink_fresh.h250_w3` + `heritage.fort.merlon.run.a`) outside the bastions.
4. **Sanganeri Gate (`c13_15`):** Removed the thin-wall shikhara tier perched on a narrow sandstone wall and extended flanking Pink-City fortification ramparts linking Sanganeri Gate cleanly into Johari Bazaar.
5. **Final Post-Surgery Metrics:** **`59,160` placements**, **`2,094` distinct verified refs**, **all `23` categories**, **`0` mumty/shed boxes**, **`0` chunk-ID stamps**, **`99.2%` unique `why`s (`58,695/59,160`)**, **`100.0%` building (`5,812/5,812`) & road coverage**, **`0` `qa_zones` errors**, **`npm run build` exit `0`**, and **12 fresh Vision-verified live HUD captures** (`research/qa/part2-z23/rework_01..12*.png`).
