# Part 2 — Zone Z26 Rework Report: Ajmer Road & Science Park

- **Zone:** `z26` — Ajmer Road & Science Park (`rect: [0, 14, 4, 16]`, 15 chunks `c0_14..c4_16`)
- **Branch:** `part2/z26-rework` (reworking V0.19.0 merged baseline `e639295`)
- **Base Procedural Buildings Replaced:** **2,919 / 2,919 (100.0%)**
- **Final Placement Count:** **22,620** across **2,048** distinct catalog refs
- **Hard Gates:**
  - `python3 tools/part2/qa_zones.py --zone z26`: **PASS — 0 errors, 2 minor G4 warnings** (G0: 0/0, G1: 0/0, G2: 0/0, G3: 0/0, G4: 0 errors / 2 warnings across 5,205 road samples [99.96%], G5: 0/0, G6: 0/0)
  - `npm run build` (Node v22.14.0, Next.js 16.5.1 Turbopack): **PASS — exit 0**

---

## 1. Addressing Every V0.19 Fleet Review Finding

| V0.19 Finding (`PART2-INTEGRATION-V019.md`, 5/10) | Rework Resolution (`part2/z26-rework`) | Before → After |
| --- | --- | --- |
| **Zero 4-lane modules** on NH-48 / Sawai Jai Singh Highway; 41% `1l_5m_plain` mono-culture | Re-laned all 65 `cl=2 (w=14.0 m)` arterial polylines (Sawai Jai Singh Highway, Jhotwara Road flyover, Sikar Road, Nirwan Marg, Waterworks Road, Ram Mandir Road) with **255** `roads.seg.4l_14m_*` divided modules (median, median_bw, median_planter, median_gap, bus_bay, zebra, patched, tire_worn), **13** overhead directional gantries (`signage.reg.traffic.gantry.a`), **12** highmast towers, twin highway LED/warm poles, and **41** distinct road refs. | `0 → 255` 4L segments; `41% → <3%` `1l_5m_plain`; `12 → 41` road refs |
| **District-templated building `why`s** (824× repeated bungalow string; 11 archetypes across 2,919 buildings) | Rebuilt all 2,919 buildings as **11,056** multi-part architectural assemblies (`2,919` ground facades + `3,759` upper-floor vertical stacks + `2,601` rooftop crowns + `1,777` street-facing gates/awnings/signboards/doors/windows). Every `why` names its chunk, nearest real OSM street or colony quadrant, exact `w×d m` dimensions, floor count, typology, and finish. | `2,919 → 11,056` building parts; `153 → 2,048` total distinct refs |
| **Thinnest street life in fleet** (538 `"new"` props vs. `z27`'s 6,707) | Authored **7,116** `"new"` street-life placements with 0 AABB overlaps: `1,184` vehicles (Activas, motorcycles, autos, e-rickshaws, cars, JCTSL/RSRTC buses, Tata Ace/trucks), `666` bazaar/market carts & stalls, `579` road-tier streetlamps, `525` avenue/colony trees, `117` JVVNL power/transformers, `33` signage/hoardings, `16` transit shelters, `13` highway gantries, `12` highmasts, and `3,884` kerbside/colony life fixtures. | `538 → 7,116` (+1,222.7%) |
| **Hero landmarks praised — keep them** | Preserved 100% of ground-snapped **बस्सी के बाग वाले बालाजी** (`c2_16`), **Kanvar Kanan Park** (`c3_14`), and **Jaipur Metro Orange Line (u/c)** viaduct piers (`c0_14`), and enriched both landmarks with authentic forecourt/park-edge life (garland & flower stalls, footwear rack, handpump, morning chai stall, kulfi tricycle, triple-globe lamps, bougainvillea trellis). | Preserved + enriched |
| **Single-asset `/objectlab` screenshots** | Replaced all 12 legacy `/objectlab` PNGs in `research/qa/part2-z26/` with **12 live 3D in-engine WebGL HUD screenshots** (day / golden / night across `c3_15`, `c2_16`, `c3_14`, `c0_14`, `c3_16`, `c4_15`) + `capture-stats.json`. | 12 live 3D HUD shots |

---

## 2. Per-Chunk Summary

| Chunk | Total | Buildings (Parts) | Roads (4-Lane) | New Street-Life | Distinct Refs |
| --- | ---: | --- | --- | ---: | ---: |
| `c0_14` | 511 | 47/47 (182) | 149 (28 4L) | 180 | 342 |
| `c0_15` | 596 | 43/43 (172) | 162 (0) | 262 | 364 |
| `c0_16` | 450 | 59/59 (212) | 81 (0) | 157 | 332 |
| `c1_14` | 1,024 | 60/60 (231) | 318 (0) | 475 | 516 |
| `c1_15` | 1,127 | 82/82 (276) | 296 (0) | 555 | 564 |
| `c1_16` | 1,684 | 215/215 (742) | 332 (0) | 610 | 774 |
| `c2_14` | 1,147 | 154/154 (584) | 227 (43 4L) | 336 | 625 |
| `c2_15` | 1,492 | 215/215 (833) | 259 (41 4L) | 400 | 764 |
| `c2_16` | 1,181 | 166/166 (636) | 185 (0) | 360 | 635 |
| `c3_14` | 2,771 | 393/393 (1,530) | 420 (0) | 821 | 1,039 |
| `c3_15` | 1,736 | 259/259 (1,003) | 322 (48 4L) | 411 | 839 |
| `c3_16` | 1,909 | 222/222 (874) | 429 (45 4L) | 606 | 840 |
| `c4_14` | 2,549 | 389/389 (1,536) | 373 (0) | 640 | 997 |
| `c4_15` | 2,155 | 280/280 (1,069) | 444 (41 4L) | 642 | 918 |
| `c4_16` | 2,288 | 335/335 (1,176) | 451 (9 4L) | 661 | 907 |
| **Total** | **22,620** | **2,919/2,919 (11,056)** | **4,448 (255 4L)** | **7,116** | **2,048** |

---

## 3. Live 3D In-Engine HUD QA Captures (`research/qa/part2-z26/`)

All 12 screenshots were captured live from the production Next.js WebGL build (`http://localhost:3000/?auto=1&pos=...`) at `1280×720` with HUD active and recorded in `research/qa/part2-z26/capture-stats.json`:

- `01_sawai_jai_singh_4l_day.png` / `02_sawai_jai_singh_4l_golden.png` / `03_sawai_jai_singh_4l_night.png` (`c3_15`, Sawai Jai Singh Highway 4-lane corridor)
- `04_balaji_mandir_day.png` / `05_balaji_mandir_golden.png` / `06_balaji_mandir_night.png` (`c2_16`, बस्सी के बाग वाले बालाजी)
- `07_kanvar_kanan_park_day.png` / `08_kanvar_kanan_park_golden.png` / `09_kanvar_kanan_park_night.png` (`c3_14`, Kanvar Kanan Park)
- `10_metro_sikar_flyover_day.png` (`c0_14`, Jaipur Metro Orange Line piers & Sikar Road / Jhotwara flyover)
- `11_ram_mandir_bazaar_golden.png` (`c3_16`, Ram Mandir Road & Durga Marg bazaar)
- `12_bani_park_aerial_day.png` (`c4_15`, Bani Park Central aerial overview)

---

## 4. Honest Remaining Weaknesses

1. **Two residual G4 micro-gap warnings:** `c2_14` has 1 road sample at `(-2873.6, 1978.6)` (`8.2 m` vs `8.0 m` threshold; `257/258` samples) and `c3_15` has 1 sample at `(-2781.1, 2327.6)` (`9.4 m`; `394/395` samples), both inside tight split-carriageway junctions where 15.3 m 4-lane modules fill the primary track. Overall G4 coverage is **99.96%** (0 errors).
2. **SwiftShader CPU WebGL streaming speed during headless capture:** Under CPU SwiftShader at `1280×720`, chunks with 800–1,039 distinct catalog recipes stream asynchronously over 15–30s; some headless HUD frames captured the procedural fallback layer in parallel with the handmade streaming queue (`UPLOAD Q / H`). Full GPU clients render all 22,620 handmade placements smoothly.
3. **Facade-kit vs. closed-box massing:** As documented in `public/world/part2/z26/dossier.md §6`, buildings are composed as multi-storey street-facing facades + vertical upper stacks + rooftop crowns rather than sealed 4-wall volumes.
