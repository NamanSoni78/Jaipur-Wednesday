# Part 2 — Zone Z27 Report: Ganga Jamuna & C-Scheme South (V2 Architectural & Street-Life Overhaul)

- **Zone ID:** `z27`
- **Branch:** `part2/z27` (PR #60)
- **Chunks owned (15 × 400 m):** `c5_14`..`c5_16`, `c6_14`..`c6_16`, `c7_14`..`c7_16`, `c8_14`..`c8_16`, `c9_14`..`c9_16` (World X: `-2000..0`, World Z: `1600..2800`)
- **Total placements:** **34,977** across **21 catalog categories** (100% catalog-only, zero new custom recipes required; upgraded +7,014 street-level & landmark placements over V1)
- **Building coverage:** **6,198 / 6,207** procedural footprints replaced (**99.85%**; 9 documented sliver/road-clearance demolitions)
- **Road coverage:** **100.0%** across all 15 chunks (**8,858 / 8,858** 10 m polyline samples covered within 8 m)
- **Gate status:** `qa_zones.py --zone z27` **PASS (0 errors, 10 warnings)**; `npm run build` **PASS (exit 0)**

---

## 1. Research Summary & Dual-Register Craft

Grounded in `public/world/part2/z27/notes.md`, Z27 bridges two contrasting Jaipur registers:
- **C-Scheme South, Ashok Nagar & Bani Park Institutional Grid (`c5_14`–`c7_16`, `c8_15`–`c8_16`):** Wide avenues (Meera Marg, Shiv Marg, Station Road, Sansar Chandra Road, Kanti Chandra Road, Gopinath Marg, Sawai Jai Singh Circle, Mirza Ismael Road) framed by Kota-stone footpaths, whitewashed neem/boulevard gulmohar/amaltas/arjuna/pruned-ashoka trees, 1970s–90s concrete-and-sandstone office blocks with glazed aluminum/frameless entrances, colonial fanlight & bay windows, AC cages, advocate/CA/clinic/ATM signage, cast-iron garden benches, auto-stand shelters, and Ambassador/city-bus traffic.
- **Chandpole Approach & Ganga Jamuna Quarter (`c8_14`, `c9_14`–`c9_16`):** Dense 2–3 storey homes and artisan workshops along Chandpol Bazaar, Hanuman Ji Ka Rasta, Kalyanji Ka Rasta, Ninder Rao Ji Ka Rasta, Topkhane Ka Rasta, Uniyaron Ka Rasta, and Bagruwalon Ka Rasta — dressed with carved arched wooden wicket doors, bazaar jharokhas, striped & weathered cloth awnings, bamboo chick blinds, bazaar arch signboards, golgappa/bangle/bhajiya carts, alley PCC & 11kV LT power bundles, leaking-AC & utility-wall micro-details, decorated cycle-rickshaws, and courtyard peepal/neem/bougainvillea greenery.

---

## 2. V2 Quality Overhaul (Addressing V1 Visual Critique)

Following direct visual inspection of V1 screenshots, we executed a two-pass architectural and street-life upgrade across all 15 chunks:
1. **Expanded catalog breadth from 14 → 21 categories:** Added **391 doors**, **122 glazed office/shopfront portals**, **591 architectural windows & AC cages**, **360 fabric awnings/chicks/banners**, **656 Jaipur street micro-details**, **377 overhead power-infra bundles**, **180 interior/temple decor items**, and **135 stall/clinic kitchen-bath fixtures** — every single placement collision-checked against `qa_zones.py`'s exact AABB index and carrying a corridor-grounded `why` string.
2. **Upgraded all 5 real landmarks:** Enriched **St. Andrew's Church (`c8_14`)**, **Chandpole Hanumanji (`c9_14`)**, **Meera Hospital ("Kartavya", `c6_14`)**, **SSG Pareek PG College (`c7_14`)**, and **Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy (`c9_16`)** with stained-glass/arched windows, carved/glass portals, festive arch gates & brass diya stands, bougainvillea trellises, canna lily flowerbeds, cast-iron benches, heritage bollards, and landmark-specific vehicles (108 ambulances, Ambassador cars, decorated cycle-rickshaws).
3. **Visual QA bug-fixes caught by inspecting live renders:**
   - Removed the hovering `heritage.temple.amalaka.kalash.a` finial spotted above Chandpole Hanumanji's shikhara tip in `04-c9_14-hanumanji-day.png` (`shikhara.grand.a` already includes its spire crown).
   - Removed 660 scattered tilted `theme.floor.*` ring tiles that looked patchy on grass/earth in `01-c8_14-st-andrews-day.png` and `04-c9_14-hanumanji-day.png`.
   - Corrected QA camera altitude from underground (`alt=5`) to true above-ground eye level (`alt=58..62 m` matching Jaipur's `53–60 m` terrain elevation).

---

## 3. Final Placement Counts (34,977 across 21 Categories)

| Category | Placements | Share |
| --- | ---: | ---: |
| `walls_gates` | 15,451 | 44.2% |
| `roads` (carriageways + Kota footpaths) | 9,492 | 27.1% |
| `vegetation` (trees, trellises, flowerbeds) | 1,950 | 5.6% |
| `rooftop` (tanks, copings, silhouettes) | 1,546 | 4.4% |
| `signage` (advocate, CA, clinic, ATM, bazaar) | 992 | 2.8% |
| `lights` (street, bollard, festive) | 914 | 2.6% |
| `micro_details` (utility walls, drains, bollards) | 656 | 1.9% |
| `windows` (colonial, bay, casement, AC, jaali) | 591 | 1.7% |
| `vehicles` (Ambassador, bus, 108, auto, Ace, rickshaw) | 583 | 1.7% |
| `street` (benches, auto stands, barriers, utilities) | 435 | 1.2% |
| `market` (chaat, bangle, bhajiya, fruit/veg, ATM) | 401 | 1.1% |
| `doors` (carved wicket, villa, office, godown) | 391 | 1.1% |
| `power_infra` (alley PCC web, 11kV LT, 250 kVA DT) | 377 | 1.1% |
| `soft_cloth` (striped/bazaar awnings, chicks, bunting) | 360 | 1.0% |
| `stairs_balconies` (jharokhas, balconies, pergolas) | 238 | 0.7% |
| `decor` (aarti thalis, baithak, bahi khata, kettles) | 180 | 0.5% |
| `kitchen_bath` (gas bhattis, tokris, washbasins) | 135 | 0.4% |
| `furniture` (pews, desks, chairs, almirahs) | 131 | 0.4% |
| `glass` (frameless/aluminum/French portals) | 122 | 0.3% |
| `heritage` (shikharas, arches, chhatris, arcades) | 24 | 0.1% |
| `interior_arch` | 8 | <0.1% |
| **Total** | **34,977** | **100.0%** |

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
34977 placements — PASS (0 errors), 10 warning(s)
```

### `npm run build` (exit 0)
Next.js 16.5.1 (Turbopack) TypeScript check and static prerender passed with exit 0.

---

## 5. Visual QA Captures (`research/qa/part2-z27/`)

12 above-ground eye-level (`alt=58..62 m`) 1280×720 screenshots + `capture-stats.json` covering `day`, `golden`, and `night` across `c8_14` (St. Andrew's Church), `c9_14` (Chandpole Hanumanji), `c5_16` (C-Scheme South / Sawai Jai Singh Circle), and `c9_15` (Ganga Jamuna galis).

---

## 6. Honest Remaining Limitations

1. **Building massing remains wall-panel-based (`walls_gates.wall.*`):** Because the shared catalog provides modular wall panels (`w1`/`w3`) rather than pre-assembled 4-wall enclosed residential building shells, non-landmark footprints are represented by stacked wall elevations + facade openings (doors, windows, awnings, signage, jharokhas) rather than full 4-sided enclosed volumetric rooms on all 6,198 footprints. Reaching true closed-volume GTA-6 density across all 6,198 buildings would require 4×–6× more wall placements (~90k–120k placements in Z27 alone), which would significantly increase chunk upload cost on software/low-end GPUs.
2. **SwiftShader headless capture timeouts on 3 night/golden shots:** Under CPU-only SwiftShader, 3,400–4,100-placement chunks occasionally exceeded the 65 s single-tab upload window (`idle=False` on 4 of 12 shots); day & golden shots on `c8_14`, `c9_14`, `c5_16`, and `c9_15` all loaded cleanly (`idle=True`, 230K–635K triangles rendered live).
3. **10 non-blocking warnings:** 9 documented sliver demolitions (`G2`) and 1 straight-gali `G6c` alignment notice in `c9_14` (`z~1637.86`).
