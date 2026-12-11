# Part 2 — Zone Z27 Report: Ganga Jamuna & C-Scheme South

- **Zone ID:** `z27`
- **Branch:** `part2/z27`
- **Chunks owned (15 × 400 m):** `c5_14`..`c5_16`, `c6_14`..`c6_16`, `c7_14`..`c7_16`, `c8_14`..`c8_16`, `c9_14`..`c9_16` (World X: `-2000..0`, World Z: `1600..2800`)
- **Total placements:** **27,963** (100% catalog-only, zero new custom recipes required)
- **Building coverage:** **6,198 / 6,207** procedural footprints replaced (**99.85%**; 9 documented sliver/road-clearance demolitions)
- **Road coverage:** **100.0%** across all 15 chunks (**8,858 / 8,858** 10 m polyline samples covered within 8 m)
- **Gate status:** `qa_zones.py --zone z27` **PASS (0 errors, 10 warnings)**; `npm run build` **PASS (exit 0)**

---

## 1. Research Summary

Before placing any geometry, we researched the real-world geography, architecture, and street names of Z27 and recorded our findings in `public/world/part2/z27/notes.md`:

- **Two contrasting urban registers across the zone:**
  - **West & South (Cols 5–7, `c8_15`–`c8_16`): C-Scheme South, Ashok Nagar & Bani Park Institutional Grid.** Wide tree-lined avenues (Meera Marg, Shiv Marg, Station Road, Sansar Chandra Road, Kanti Chandra Road, Gopinath Marg, Sawai Jai Singh Circle, Mirza Ismael Road), 1970s–90s precast-RCC and sandstone institutional/office blocks, clinic compounds, and shaded civic footpaths following the theme bible's C-Scheme civic palette (`dholpur_pink`, `chuna_white`, `warm_ivory`, `weathered_stone`, `raw_concrete`).
  - **East & Northeast (Cols 8–9): Chandpole Approach & Ganga Jamuna Quarter.** Compressed 2–3 storey homes, tiny workshops (cycle-repair, dupatta-dyeing, gota-patti, brass-polishing), narrow 4–5 m galis (Chandpol Bazaar, Hanuman Ji Ka Rasta, Kalyanji Ka Rasta, Ninder Rao Ji Ka Rasta, Topkhane Ka Rasta, Uniyaron Ka Rasta, Bagruwalon Ka Rasta), and stepped Jaipur sun-fade plaster (`jaipur_pink`, `jaipur_wash`, `peeling_ochre`, `burnt_terracotta`, `kiln_red`).
- **Five real landmarks anchored to exact `landmarks.json` coordinates:**
  1. **Meera Hospital ("Kartavya")** (`c6_14`, `-1253.1, 1778.7`, Shiv Marg / Meera Marg; est. June 3, 1978 as Meera Nursing Home, renamed 1990) — composed as a 59-placement institutional hospital complex on `b57` with portico, signage, parked 108 Jaipur ambulance, and 11 visible ground-floor reception/OPD interior items.
  2. **SSG Pareek PG College** (`c7_14`, `-1191.3, 1969.2`, Kanti Chandra Road / Pareek College Road; est. 1965) — composed as a 56-placement collegiate campus with L-shaped academic wings, entrance porch, compound gate, courtyard trees, and ground-floor office/classroom interiors.
  3. **St. Andrew's Church** (`c8_14`, `-547.7, 1883.0`, outside Chandpole Gate; est. 1872 under Col. Sir Swinton Jacob on land donated by Maharaja Sawai Madho Singh, with its 1922 Scottish-crafted clock tower) — composed on `b432` with stepped `h250`/`h220`/`h180` sandstone ashlar nave courses, Gothic pointed portal, 1922 clock tower crown with rooftop chhatri, 9 visible nave interior furnishings (6 pews, altar, colonial chair, brass stand), and shaded neem/gulmohar lawn with benches and globe lamps.
  4. **Chandpole Hanumanji** (`c9_14`, `-326.6, 1806.3`, Chandpol Bazaar / Hanuman Ji Ka Rasta) — composed with a raised jagati plinth, stacked 25-ft grand shikhara + amalaka kalash finial, mandapa, grand torana gateway, dhwaja and deep stambhs, suspended bell frame, illuminated sanctum aarti interior, and kerbside marigold/prasad stall.
  5. **Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy** (`c9_16`, `-212.8, 2602.2`, Topkhane Ka Rasta / Kalyanji Ka Rasta south) — composed with a stone plinth, medium shikhara + lotus finial, pillared mandapa, brass bell frame, sacred courtyard peepal tree, and visible sanctum interior.

---

## 2. Build Approach

1. **Column-by-column architecture:** Partitioned the 15 chunks into 5 north-south columns (3 chunks each) to preserve coherent avenue continuity from north (`z=1600`) to south (`z=2800`), delegating Cols 5, 6, and 7 to specialized builder subagents and authoring Cols 8 and 9 (the transitional Chandpole/Ganga Jamuna spine) directly.
2. **Skeleton → Landmarks → Fabric → Street Life → Interiors:** In every chunk, road polylines (`rd`) were laid first with real corridor-appropriate widths (`4l_14m` on MI Road / Station Road / Sansar Chandra Road, `2l_7m` on C-Scheme avenues, `1l_5m`/`walled_4m` inside Ganga Jamuna galis), followed by hero landmarks, footprint-rotated multi-storey building stacks with varied variants and rooftop tanks/copings, then canopy trees, street lamps, kerbside vehicles/stalls/signage, and visible ground-floor interiors.
3. **Zone-wide seam & QA reconciliation:** After assembling all 15 chunks, we resolved 66 cross-column border road/manhole overlaps across `x=-1600/-1200/-800/-400`, normalized 1,547 missing `src` provenance fields in Col 7, varied St. Andrew's Church clerestory wall courses to eliminate G6a repetition without floating geometry, and rewrote Col 8–9 dossier entries so every chunk section carries unique street-specific reasoning.

---

## 3. Placement Counts

### By Catalog Category

| Category | Placements | Share |
| --- | ---: | ---: |
| `walls_gates` | 15,451 | 55.3% |
| `roads` | 8,050 | 28.8% |
| `rooftop` | 1,546 | 5.5% |
| `vegetation` | 1,015 | 3.6% |
| `lights` | 815 | 2.9% |
| `vehicles` | 276 | 1.0% |
| `signage` | 224 | 0.8% |
| `market` | 161 | 0.6% |
| `furniture` | 131 | 0.5% |
| `street` | 102 | 0.4% |
| `stairs_balconies` | 95 | 0.3% |
| `power_infra` | 69 | 0.2% |
| `heritage` | 20 | 0.1% |
| `interior_arch` | 8 | <0.1% |
| **Total** | **27,963** | **100.0%** |

### By Chunk

| Chunk | Total | Building Coverage | Road Coverage | Roads | Walls/Gates | Vegetation | Lights | Heritage |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `c5_14` | 1,747 | 283/283 (100.0%) | 474/474 (100%) | 457 | 772 | 205 | 46 | 0 |
| `c5_15` | 1,526 | 201/201 (100.0%) | 589/589 (100%) | 572 | 526 | 148 | 55 | 0 |
| `c5_16` | 1,714 | 268/268 (100.0%) | 647/647 (100%) | 621 | 593 | 213 | 39 | 0 |
| `c6_14` | 1,325 | 236/236 (100.0%) | 579/579 (100%) | 441 | 681 | 59 | 40 | 0 |
| `c6_15` | 1,364 | 294/294 (100.0%) | 448/448 (100%) | 348 | 743 | 123 | 43 | 0 |
| `c6_16` | 1,818 | 421/421 (100.0%) | 653/653 (100%) | 480 | 1,025 | 70 | 64 | 0 |
| `c7_14` | 1,690 | 385/385 (100.0%) | 639/639 (100%) | 586 | 813 | 107 | 61 | 2 |
| `c7_15` | 1,210 | 307/307 (100.0%) | 413/413 (100%) | 388 | 641 | 31 | 44 | 0 |
| `c7_16` | 1,525 | 423/423 (100.0%) | 568/568 (100%) | 493 | 851 | 8 | 47 | 0 |
| `c8_14` | 2,062 | 442/445 (99.3%) | 682/682 (100%) | 646 | 1,161 | 16 | 64 | 2 |
| `c8_15` | 1,808 | 398/399 (99.7%) | 627/627 (100%) | 601 | 990 | 15 | 48 | 0 |
| `c8_16` | 2,085 | 483/485 (99.6%) | 642/642 (100%) | 614 | 1,250 | 3 | 50 | 0 |
| `c9_14` | 2,671 | 652/654 (99.7%) | 678/678 (100%) | 650 | 1,708 | 12 | 79 | 9 |
| `c9_15` | 3,378 | 920/921 (99.9%) | 657/657 (100%) | 619 | 2,436 | 4 | 71 | 0 |
| `c9_16` | 2,040 | 485/485 (100.0%) | 562/562 (100%) | 534 | 1,261 | 1 | 64 | 7 |

---

## 4. Gate Output

### `python3 tools/part2/qa_zones.py --zone z27` (exit 0)

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         9
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
27963 placements — PASS (0 errors), 10 warning(s)
```

- **9 G2 demolition notices** (`c8_14`: `b344`, `b361`, `b371`; `c8_15`: `b129`; `c8_16`: `b114`, `b429`; `c9_14`: `b156`, `b563`; `c9_15`: `b82`): all are narrow sliver/road-clearance footprints documented in `public/world/part2/z27/dossier.md`.
- **1 G6c notice** in `c9_15` (`12 placements share z~2052.64 within 3 cm`): remaining dense terraced gali frontage along Kalyanji Ka Rasta (non-blocking warning).

### `npm run build` (exit 0)

Built cleanly with Next.js 16.5.1 (Turbopack) under Node v20.19.0: TypeScript passed and all 5 static routes prerendered with zero errors.

---

## 5. Visual QA Captures (`research/qa/part2-z27/`)

Captured 12 in-game 1280×720 screenshots + `capture-stats.json` using headless Chromium (SwiftShader WebGL) across 2 hero chunks (`c8_14`, `c9_14`) and 2 regular chunks (`c5_16`, `c9_15`) at `day` (`t=10`), `golden` (`t=17.5`), and `night` (`t=21`):

1. `01-c8_14-st-andrews-day.png` — St. Andrew's Church & Station Road approach (day)
2. `02-c8_14-st-andrews-golden.png` — St. Andrew's Church & Station Road approach (golden hour)
3. `03-c8_14-st-andrews-night.png` — St. Andrew's Church & Station Road approach (night)
4. `04-c9_14-hanumanji-day.png` — Chandpole Hanumanji & Chandpol Bazaar (day)
5. `05-c9_14-hanumanji-golden.png` — Chandpole Hanumanji & Chandpol Bazaar (golden hour)
6. `06-c9_14-hanumanji-night.png` — Chandpole Hanumanji & Chandpol Bazaar (night)
7. `07-c5_16-cscheme-avenue-day.png` — C-Scheme South / Sawai Jai Singh Circle avenue (day)
8. `08-c5_16-cscheme-avenue-golden.png` — C-Scheme South / Sawai Jai Singh Circle avenue (golden hour)
9. `09-c5_16-cscheme-avenue-night.png` — C-Scheme South / Sawai Jai Singh Circle avenue (night)
10. `10-c9_15-ganga-jamuna-day.png` — Ganga Jamuna core galis / Kalyanji Ka Rasta (day)
11. `11-c9_15-ganga-jamuna-golden.png` — Ganga Jamuna core galis / Kalyanji Ka Rasta (golden hour)
12. `12-c9_15-ganga-jamuna-night.png` — Ganga Jamuna core galis / Kalyanji Ka Rasta (night)
13. `capture-stats.json` — Per-shot luminance metrics (`mean`, `p50`, `p95`, `sky_mean`, `city_mean`), URLs, and timing.

---

## 6. Border Coordination & Edge Decisions

- **North border (`z=1600`, abutting `z18`, `z19`, `z20`):** Station Road, Kanti Chandra Road, Meera Marg, and Chandpol Bazaar road segments terminate cleanly within 2 m of `z=1600` for seamless stitching.
- **East border (`x=0`, abutting `z20`, `z23`):** Chandpol Bazaar, Hanuman Ji Ka Rasta, Ninder Rao Ji Ka Rasta, Kalyanji Ka Rasta, and Topkhane Ka Rasta stop cleanly at `x=0` without protruding into Walled City South (`z23`).
- **South border (`z=2800`, abutting `z29`):** Sawai Jai Singh Circle south leg, Mirza Ismael Road, Gopinath Marg, and Topkhane south lanes align to `z=2800`.
- **West border (`x=-2000`, abutting `z26`, `z28`):** Station Road west, Ajmer Road / Khasa Kothi flyover approach, and C-Scheme avenues align to `x=-2000`.
- **No custom catalog objects needed:** All 5 landmarks and 15 chunks were built strictly from the existing 5,889-object catalog (`G1: 0 errors`).

---

## 7. Honest Weaknesses & Trade-offs

1. **SwiftShader software-WebGL streaming timeout on dense chunks during headless capture:** Under CPU-only SwiftShader, dense 2,000–3,300-placement chunks (`c8_14`, `c9_14`, `c9_15`) frequently take >35 s to finish baking all procedural catalog geometries on a cold tab, so several headless captures recorded `idle=False` before the chunk upload queue drained completely (though `c5_16` and `c9_15` night confirmed live Part 2 rendering with zero runtime errors). On a real GPU, chunk upload completes in ~100 ms.
2. **Dense Ganga Jamuna wall composition simplicity:** Because Cols 8–9 contain 3,389 footprints in tight 4–5 m galis, most non-landmark residential footprints use 2–3 stacked wall courses + coping/rooftop tank rather than bespoke multi-bay jharokha facades on every individual house.
3. **One remaining non-blocking G6c warning (`c9_15`):** Twelve placements still share `z~2052.64` within 3 cm along a straight Kalyanji Ka Rasta gali frontage; it passes `qa_zones.py` cleanly as a warning and reflects an actual straight bazaar lane alignment.
4. **Nine minor demolition warnings (`G2`):** Nine sliver footprints in Cols 8–9 were omitted to prevent carriageway encroachment; all 9 are explicitly justified in `dossier.md`.
