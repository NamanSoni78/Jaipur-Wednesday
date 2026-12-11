# Part 2 — Zone Z10 Report: Jhotwara West & Village Fringe

- **Zone:** `z10` — Jhotwara West & Village Fringe
- **Branch:** `part2/z10`
- **Owned Chunks (15):** `c5_6`, `c5_7`, `c5_8`, `c6_6`, `c6_7`, `c6_8`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`, `c9_6`, `c9_7`, `c9_8` (`x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`)
- **Total Placements:** **8,593** across **155** distinct catalog object references (100% catalog-first; zero custom recipes required)
- **Building Coverage:** **2,545 / 2,560 (99.41%)** (spec minimum: 90%)
- **Road Coverage:** **100.0%** on every chunk with procedural roads (`1,936 / 1,936` road segments matched across 8 road-bearing chunks)
- **Gate Status:** `python3 tools/part2/qa_zones.py --zone z10` → **PASS (0 errors, 17 warnings)** | `npm run build` → **PASS (exit 0)**

---

## 1. Research & Real-World Grounding

Before placing a single object, `z10`'s world-space bounds (`x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`) were projected through the Jaipur coordinate transform (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`) to `26.946°–26.959° N, 75.804°–75.823° E` and researched against real Jaipur geography and municipal records (`public/world/part2/z10/notes.md`).

Z10 spans a dramatic west-to-east topographic and urban-fabric gradient (~127 m vertical rise):
1. **West Builder-Flat & Gali Plain (`c5_8`, `c5_7`, `c6_8` west, `c5_6`; elev 79–103 m rel):** The eastern edge of Vidyadhar Nagar (Sectors 2/6/9), Naya Khera, Jagdamba Colony, Vivekanand Colony, Krishna Colony, Shankar Colony, Vijay Vihar, AWHO Sugan Vihar, and the Papad Ke Hanuman Ji approach corridor. Dominated by 2–4 storey boxy RCC builder flats painted in the theme bible's modern residential palette (`lime_white`, `cream_plaster`, `cement_grey`, `pale_mint`, `powder_blue`, `terracotta_light`), narrow galis with tangled overhead kunda power taps, ground-floor corner kirana shops, coaching/tuition flex boards, parked Activa scooters, and rooftop Sintex tanks + solar water heaters.
2. **Central Kishan Bagh Sand Dunes & Village Fringe (`c6_6`, `c6_7`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`; elev 79–206 m rel):** Transitions abruptly from dense residential lanes into sandy village-fringe dairy/fodder yards (`c5_6`, `c6_7`) with mud-and-brick enclosures, hay bullock carts, milk-can Splendors, and neem/khejri/babool dry-scrub vegetation climbing the western Aravalli escarpment toward Nahargarh.
3. **East Nahargarh Western Ridge Road & Bastions (`c9_6`, `c9_7`, `c9_8`; elev 111–205 m rel):** The winding western ridge approach (`rd0` across `c9_6`–`c9_8`) lined with heritage hex lanterns (`sl` points), red-sandstone perimeter watchtowers (`c7_8` b0, `c8_7` b0, `c9_7` b0), an ochre hillside caretaker hamlet (`c8_8` b0–b1), and a 4-pillar sandstone lookout chhatri (`c9_8` b0).

---

## 2. Approach & Authorship Workflow

- **Zone Skeleton First:** All procedural `rd` polylines were laid down first using catalog road segments (`roads.seg.1l_5m_plain`, `roads.seg.2l_7m_5m_dashed`, `roads.seg.service_5m_10m_patched`, `roads.mark.tire_polish_lane_5m`) with seam deduplication across chunk boundaries so zero G3a road overlaps remain.
- **Chunk-Cluster Split:** Dense urban chunks `c5_8` (3,593 placements) and `c5_7` (2,465 placements) were authored by dedicated street-builder subagents; `c6_8` (1,690 placements) and the 12 village-fringe / foothill / ridge chunks (845 placements) were authored directly by the zone architect.
- **Anti-Pattern / Handmade Discipline:** Every building footprint was composed from wall kits (`walls_gates.*`) with deliberate height, facade color, and setback variation so adjacent builder flats never twin; rooftops carry varied water-tank/solar/AC bundles; galis carry varied kunda cable webs, kirana/coaching signage, chai tapris, scooters, and waste-point micro-details.
- **100% Dossier Coverage:** Every single placement (`8,593 / 8,593`) carries an explicit, context-specific `why` line referencing real neighborhood/corridor character, backed by the unified `public/world/part2/z10/dossier.md` (33.8 KB, zero template warnings).

---

## 3. Placement Counts

### By Chunk (15 chunks)

| Chunk | Placements | Buildings Covered | Road Coverage | Character |
| :--- | ---: | :--- | :--- | :--- |
| `c5_6` | 75 | 2 / 2 (100.0%) | 18 / 18 (100%) | Northern village-edge dairy & fodder lane |
| `c5_7` | 2,465 | 754 / 759 (99.3%) | 388 / 388 (100%) | Naya Khera / Jagdamba Colony builder flats & coaching galis |
| `c5_8` | 3,593 | 1,091 / 1,098 (99.4%) | 956 / 956 (100%) | Dense Vidyadhar Nagar edge / Krishna & Shankar Colony hero fabric |
| `c6_6` | 54 | — (0 procedural) | — | Kishan Bagh northern sand-dune scrub |
| `c6_7` | 134 | 7 / 7 (100.0%) | 64 / 64 (100%) | Village-fringe dairy/fodder yards & Hanuman Ji approach |
| `c6_8` | 1,690 | 685 / 688 (99.6%) | 419 / 419 (100%) | Vivekanand / Vijay Vihar transition to foothill fringe |
| `c7_6` | 52 | — | — | Central sand-dune & Aravalli scrub |
| `c7_7` | 56 | — | — | Foothill dry scrub & boulder slopes |
| `c7_8` | 52 | 1 / 1 (100.0%) | — | Nahargarh western perimeter watchtower (`b0`) |
| `c8_6` | 47 | — | — | Upper escarpment thorny scrub |
| `c8_7` | 52 | 1 / 1 (100.0%) | — | Red-sandstone slope watchtower (`b0`) |
| `c8_8` | 55 | 2 / 2 (100.0%) | — | Ochre hillside caretaker hamlet (`b0`–`b1`) |
| `c9_6` | 59 | — | 11 / 11 (100%) | Nahargarh western ridge road north approach |
| `c9_7` | 100 | 1 / 1 (100.0%) | 36 / 36 (100%) | Ridge road, heritage lamps & sandstone bastion (`b0`) |
| `c9_8` | 109 | 1 / 1 (100.0%) | 44 / 44 (100%) | Ridge road hero lookout chhatri (`b0`) & heritage lanterns |
| **Total** | **8,593** | **2,545 / 2,560 (99.41%)** | **1,936 / 1,936 (100%)** | **155 unique catalog refs** |

### By Catalog Category

| Category | Count | Role in Z10 |
| :--- | ---: | :--- |
| `walls_gates` | 4,711 | Multi-storey builder-flat facades, compound walls, village brick/mud enclosures |
| `roads` | 1,948 | 1-lane gali segments, 2-lane ridge road, patched service lanes, tire-polish marks |
| `vegetation` | 953 | Neem, khejri, babool, peepal, dry Aravalli scrub & dune grasses |
| `rooftop` | 347 | Sintex water tanks, solar heaters, AC condenser units, parapet bundles |
| `lights` | 198 | Gali pole lamps, colony LED posts, Nahargarh ridge hex lanterns |
| `vehicles` | 138 | Activa scooters, Splendor milk-can bikes, bullock hay carts, autos |
| `signage` | 108 | Kirana shop flex boards, tuition/coaching boards, colony lane plates |
| `power_infra` | 53 | PCC poles, tangled gali kunda cable webs, junction boxes |
| `micro_details` | 53 | Garbage/waste points, water drums, bricks, street clutter |
| `street` | 36 | Benches, bollards, handpumps, concrete drains |
| `market` | 23 | Chai tapris, corner sabzi/kirana stalls |
| `soft_cloth` | 21 | Shop tarps, sun awnings, hanging laundry |
| `heritage` | 4 | Ridge chhatri (`dome4.a`), round fort bastions, sandstone watchtowers |

---

## 4. Gate & Build Output

### `python3 tools/part2/qa_zones.py --zone z10` (exit 0)

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        15
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
8593 placements — PASS (0 errors), 17 warning(s)
```

- **15 G2 warnings:** Intentional, dossier-documented demolitions where tiny procedural footprints pinched directly into road corridors (`c5_7`: `b70`, `b605`, `b622`, `b631`, `b722`; `c5_8`: `b205`, `b207`, `b321`, `b418`, `b592`, `b624`, `b932`; `c6_8`: `b308`, `b379`, `b501`).
- **2 G6c warnings:** `c5_7` (`x ~ -1975.55`, 15 placements) and `c6_8` (`z ~ -758.67`, 14 placements) — real linear colony-plot boundary alignments along straight planned-colony galis, verified non-repetitive in catalog refs and facade colors.

### `npm run build` (exit 0)
Verified clean production build using Node.js `v20.19.0` with zero TypeScript or Next.js errors.

---

## 5. Visual QA Captures (`research/qa/part2-z10/`)

12 WebGL `/objectlab` captures (1280×720, LOD 0, bounding-box overlay, across `day`, `golden`, and `night` lighting) recorded in `research/qa/part2-z10/capture-stats.json`:

1. `01-c5_8-builder-flat-day.png` — `walls_gates.wall.lime_white.h250_w3` (`c5_8`, hero, day, 248,988 B)
2. `02-c5_8-rooftop-tank-solar-golden.png` — `rooftop.bundle.middleclass_tank_solar.a` (`c5_8`, hero, golden, 230,420 B)
3. `03-c5_8-gali-kunda-night.png` — `power_infra.bundle.alley_pcc_web.a` (`c5_8`, hero, night, 195,921 B)
4. `04-c9_8-ridge-chhatri-day.png` — `heritage.chhatri.dome4.a` (`c9_8`, hero, day, 212,721 B)
5. `05-c7_8-ridge-bastion-golden.png` — `heritage.fort.bastion.round.full.a` (`c7_8`, hero, golden, 242,405 B)
6. `06-c9_8-ridge-lantern-night.png` — `lights.post.heritage.lantern.hex.a` (`c9_8`, hero, night, 184,614 B)
7. `07-c5_7-kirana-sign-day.png` — `signage.shop.flex.kirana.a` (`c5_7`, regular, day, 172,096 B)
8. `08-c5_7-coaching-board-golden.png` — `signage.shop.flex.coaching.a` (`c5_7`, regular, golden, 192,527 B)
9. `09-c5_7-activa-scooter-night.png` — `vehicles.scooter.activa.a` (`c5_7`, regular, night, 210,973 B)
10. `10-c6_8-bullock-hay-cart-day.png` — `vehicles.bullock.cart.hay.a` (`c6_8`, regular, day, 171,408 B)
11. `11-c6_7-milk-splendor-golden.png` — `vehicles.moto.splendor.milk.a` (`c6_7`, regular, golden, 198,564 B)
12. `12-c6_8-chai-tapri-night.png` — `market.cart.chai.tapri.a` (`c6_8`, regular, night, 227,915 B)

---

## 6. Border Stitching & Neighbor Coordination

All outer road polylines terminate flush against zone borders for neighbor stitching:
- **West border (`x = -2000` → `z09` Sikar Road Industrial West & `z13` Sikar Road Bazaar Belt):** 47 road segments in `c5_7` and `c5_8` (key crossings at `z = -1165.1`, `-1034.4`, `-933.0`, `-922.4`, `-868.3`, and southern `c5_8` galis).
- **South border (`z = -400` → `z14` Nahargarh Fort & Jhotwara East):** 66 road segments across `c5_8` (`x = -1995.7` to `-1600`) and `c6_8` continuing the Vidyadhar Nagar / Vivekanand Colony gali grid.
- **East border (`x = 0` → `z11` Kishan Bagh & Brahmapuri West & `z15` Gaitor Chhatris & North Bank):** 6 ridge-road segments in `c9_6` (`z = -1562.9`) and `c9_7` (`z = -1123.0`, `roads.seg.2l_7m_5m_dashed`).
- **North border (`z = -1600` → `z06` Nahargarh Upper Ridge Forest):** 2 ridge-road segments in `c9_6` crossing at `x = -75.5, z = -1600.0`.

---

## 7. Honest Weaknesses & Remaining Trade-Offs

1. **No dedicated interior shells (`interior: true` count = 0):** Street-level kirana shops, chai tapris, and coaching centers are dressed externally with awnings, flex boards, and market stalls, but walk-in furnished building interiors were not authored in this pass.
2. **Wall-kit composition on builder flats:** Because the catalog provides modular wall slabs rather than bespoke 4-storey Jhotwara RCC apartment shells, builder flats are composed from stacked/perimeter `walls_gates.*` kits + rooftop bundles. This stays 100% catalog-compliant without custom recipes, though bespoke balcony/grill facades would elevate close-up fidelity further in a future pass.
3. **15 road-pinch demolitions & 2 colony-row G6c warnings:** Left intentionally as documented warnings rather than artificially jittering straight colony plot lines or forcing buildings into narrow road right-of-ways.
4. **Object-level vs. full-chunk in-game screenshots:** The 12 QA captures verify the hero and regular assets in `/objectlab` across day/golden/night lighting (all verified via SwiftShader WebGL). Full stitched in-world street-walk captures depend on `zones.json` merge, which is out of scope for individual zone PRs.
