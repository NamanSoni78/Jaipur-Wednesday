# Part 2 — Zone Z10 Report: Jhotwara West & Village Fringe

- **Zone:** `z10` — Jhotwara West & Village Fringe
- **Branch:** `part2/z10` (PR #52)
- **Owned Chunks (15):** `c5_6`, `c5_7`, `c5_8`, `c6_6`, `c6_7`, `c6_8`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`, `c9_6`, `c9_7`, `c9_8` (`x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`)
- **Total Placements:** **17,505** across **290** unique catalog references in **20 catalog categories** (100% catalog-first)
- **Building Coverage:** **2,553 / 2,560 (99.73%)** (spec minimum: 90%; 13 of 15 chunks at 100.0%)
- **Road Coverage:** **100.0%** (`1,936 / 1,936` procedural road segments matched across all 8 road-bearing chunks)
- **Gate Status:** `python3 tools/part2/qa_zones.py --zone z10` → **PASS (0 errors, 13 warnings)** | `npm run build` → **PASS (exit 0)**

---

## 1. Research & Real-World Grounding

Projected through Jaipur's world transform (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`) to `26.946°–26.959° N, 75.804°–75.823° E` (`public/world/part2/z10/notes.md`):
1. **West Builder-Flat & Gali Plain (`c5_8`, `c5_7`, `c6_8` west; elev 79–103 m rel):** Vidyadhar Nagar Sectors 2/6/9 eastern edge, Naya Khera, Jagdamba Colony, Krishna Colony, Shankar Colony, Vivekanand Colony, and Vijay Vihar. Multi-storey painted RCC builder flats (`theme.wall.plaster.*` modern palette), ground-floor kirana rolling shutters & collapsible stairwell gates, cantilevered SS-glass/chevron balconies, coaching-centre flex boards, furnished ground-floor shops & tuition bays, JVVNL 250kVA/100kVA transformers, tangled kunda cable webs, dalao waste points, corner Hanuman/Shiv shrines, and rooftop Sintex tanks + solar + AC condensers + DTH dishes + clotheslines.
2. **Central Kishan Bagh Sand Dunes & Village Fringe (`c5_6`, `c6_6`, `c6_7`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`; elev 79–206 m rel):** Mud-and-brick + GI-tin dairy/fodder compounds (`c5_6`, `c6_7`) with Mangalore tile roofs, hay bullock carts, milk-can Splendors, jute charpais, fodder bori piles, India Mark-II handpumps, Papad Ke Hanuman Ji roadside shrine, and lush native khejri/babool/neem/boulder desert-park ecology across Kishan Bagh and the Aravalli escarpment.
3. **East Nahargarh Western Ridge Road & Bastions (`c9_6`, `c9_7`, `c9_8`; elev 111–205 m rel):** Winding western ridge approach lined with heritage hex lanterns, red-sandstone perimeter watchtowers & flanking curtain walls (`c7_8`, `c8_7`, `c9_7`), ochre hillside caretaker hamlet (`c8_8`), and hero 4-pillar sandstone lookout chhatri (`c9_8`) with deep stambh, brass devotional detail, sandstone parapet, and valley-overlook benches.

---

## 2. Placement Breakdown (17,505 total | 290 unique refs | 20 categories)

### By Chunk

| Chunk | Placements | Buildings Covered | Road Coverage | Character |
| :--- | ---: | :--- | :--- | :--- |
| `c5_6` | 221 | 2 / 2 (100.0%) | 18 / 18 (100%) | Northern village dairy/fodder lane & Aravalli grove |
| `c5_7` | 4,546 | 757 / 759 (99.7%) | 388 / 388 (100%) | Naya Khera / Jagdamba Colony coaching & builder flats |
| `c5_8` | 6,574 | 1,093 / 1,098 (99.5%) | 956 / 956 (100%) | Vidyadhar Nagar edge / Krishna & Shankar Colony hero fabric |
| `c6_6` | 194 | — | — | Kishan Bagh northern sand dunes & khejri scrub |
| `c6_7` | 286 | 7 / 7 (100.0%) | 64 / 64 (100%) | Village dairy/fodder yards & Papad Ke Hanuman Ji shrine |
| `c6_8` | 3,827 | 688 / 688 (100.0%) | 419 / 419 (100%) | Vivekanand / Vijay Vihar transition to Kishan Bagh fringe |
| `c7_6` | 191 | — | — | Kishan Bagh central sand-dune conservation slopes |
| `c7_7` | 188 | — | — | Aravalli western foothill dry scrub & boulders |
| `c7_8` | 191 | 1 / 1 (100.0%) | — | Nahargarh lower perimeter red-sandstone watchtower |
| `c8_6` | 190 | — | — | Northern rocky escarpment & thorny scrub |
| `c8_7` | 194 | 1 / 1 (100.0%) | — | Mid-escarpment sandstone bastion & curtain walls |
| `c8_8` | 204 | 2 / 2 (100.0%) | — | Ochre hillside caretaker hamlet with courtyard charpais |
| `c9_6` | 202 | — | 11 / 11 (100%) | Nahargarh Western Ridge Road northern ascent |
| `c9_7` | 248 | 1 / 1 (100.0%) | 36 / 36 (100%) | Ridge bastion, sandstone curtain walls & hex lanterns |
| `c9_8` | 249 | 1 / 1 (100.0%) | 44 / 44 (100%) | Hero 4-pillar ridge lookout chhatri, deep stambh & benches |
| **Total** | **17,505** | **2,553 / 2,560 (99.73%)** | **1,936 / 1,936 (100%)** | **290 unique catalog refs across 20 categories** |

### By Catalog Category

| Category | Count | Role in Z10 |
| :--- | ---: | :--- |
| `theme` | 4,838 | 34 modern/weathered Jaipur plaster, brick, sandstone & GI-sheet walls + striped shop awnings + Mangalore tile roofs |
| `vegetation` | 2,716 | Native neem, peepal, khejri, babool, ashoka, desert scrub bushes & Aravalli quartzite boulders |
| `rooftop` | 2,446 | RCC mumties, 500L–2000L Sintex tanks, solar heaters/PV arrays, AC condensers, DTH dishes, clotheslines & parapets |
| `roads` | 1,948 | 1-lane gali segments, 2-lane ridge road, patched service lanes & tire-polish markings |
| `walls_gates` | 1,889 | Kirana rolling shutters, collapsible apartment stairwell gates & perimeter walls |
| `stairs_balconies` | 806 | Cantilevered SS-glass & chevron balconies, RCC corbel chajjas & precast concrete jali railings |
| `windows` | 534 | Aluminium casement windows, mild-steel security grills & wooden batten shutters |
| `market` | 446 | Furnished kirana cash counters, galla boxes, book/stationery racks, grain bori piles, chai tapris & fruit carts |
| `signage` | 444 | Kirana, JEE/NEET coaching, medical, Saras dairy, mobile/xerox, tailor, hardware & sweet-shop flex boards |
| `vehicles` | 311 | Activa scooters, milk-can Splendors, yellow-green Jaipur autos, Hero bicycles & hay bullock carts |
| `micro_details` | 258 | Exterior PVC monsoon downpipes (double & broken-taped) |
| `furniture` | 257 | Coaching-room study tables/chairs, Nilkamal stools & village courtyard jute/bamboo charpais |
| `doors` | 210 | Deodar veranda, painted Jaipur & teak jaali-transom residential front doors |
| `lights` | 139 | Colony LED/sodium street lamps & Nahargarh ridge heritage hex lanterns |
| `street` | 68 | Municipal dalao garbage points, India Mark-II handpumps & cast-iron ridge overlook benches |
| `glass` | 62 | Curved-glass namkeen/bakery display showcases inside ground-floor shop bays |
| `soft_cloth` | 60 | Tarpaulin-covered parked hatchbacks & village courtyard laundry lines |
| `power_infra` | 47 | JVVNL 250kVA plinth & 100kVA pole transformers, PCC kunda webs & overhead lane crossing webs |
| `heritage` | 16 | Hero ridge lookout chhatri, round fort bastions, corner Hanuman/Shiv shrine bell frames & deep stambhs |
| `decor` | 10 | Brass aarti thalis at corner colony shrines & ridge chhatri |

---

## 3. Gate & Build Output

### `python3 tools/part2/qa_zones.py --zone z10` (exit 0)

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         7
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
17505 placements — PASS (0 errors), 13 warning(s)
```

### `npm run build` (exit 0)
Verified clean Next.js 16.5.1 (Turbopack) + TypeScript build on Node `v20.19.0`.

---

## 4. Visual QA Captures (`research/qa/part2-z10/` — 16 WebGL renders)

All 16 1280×720 WebGL `/objectlab` captures (LOD 0, bounding-box overlay, across `day`, `golden`, and `night`) are recorded in `research/qa/part2-z10/capture-stats.json`:
1–12. Original hero & regular asset set (builder flat wall, rooftop tank+solar bundle, gali kunda web, ridge chhatri, ridge bastion, ridge lantern, kirana sign, coaching board, Activa scooter, bullock hay cart, milk Splendor, chai tapri).
13. `13-c5_8-ss-glass-balcony-day.png` — `stairs_balconies.balconies.cantilever.ss_glass_240` (day, 176,534 B)
14. `14-c5_7-jvvnl-transformer-250kva-golden.png` — `power_infra.dt.plinth.250kva.a` (golden, 201,553 B)
15. `15-c5_8-kirana-cash-counter-interior-day.png` — `market.shop.cash.counter.a` (day, 226,591 B)
16. `16-c6_7-dalao-waste-night.png` — `street.waste.dalao.a` (night, 255,768 B)

---

## 5. Border Stitching & Honest Remaining Trade-Offs

- **Border road stitching:** Flush road endpoints preserved on all 4 borders — West (`x = -2000` → `z09`/`z13`, 47 segments), South (`z = -400` → `z14`, 66 segments), East (`x = 0` → `z11`/`z15`, 6 ridge segments), North (`z = -1600` → `z06`, 2 ridge segments).
- **Honest trade-offs:**
  1. **Open-side kit composition vs. bespoke monolithic apartment meshes:** Buildings are composed from 100% existing catalog kits (ground shutter/door + rear enclosure + projecting balcony/chajja/window + recessed upper floors + rooftop mumty/tank/solar/AC + interior furniture) rather than bespoke `handmade_z10` 4-walled monolithic meshes, keeping the zone 100% catalog-compliant without touching `index.json`.
  2. **13 non-blocking warnings:** 7 G2 road-pinch demolitions (`c5_7`: `b605`, `b631`; `c5_8`: `b205`, `b207`, `b321`, `b402`, `b418`), 4 G6a warnings in dense 100m cores, and 2 G6c colony-row alignments.
