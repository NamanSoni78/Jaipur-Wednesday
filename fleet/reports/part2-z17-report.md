# Part 2 Work Order 17 Report — Zone Z17: Galtaji South & Agra Road

**Zone ID:** `z17`  
**Branch:** `part2/z17`  
**Chunks (9 × 400 m):** `c17_10`, `c17_11`, `c17_12`, `c18_10`, `c18_11`, `c18_12`, `c19_10`, `c19_11`, `c19_12`  
**World Bounds:** `x ∈ [2800, 4000]`, `z ∈ [0, 1200]` (`26.9178–26.9318° N, 75.8414–75.8570° E`)  
**Total Hand-Authored Placements:** **10,989** across 13 object families  
**Building Coverage:** **99.6%** (`2,466 / 2,477` procedural footprints replaced; 11 tight road-clearance demolitions documented in `dossier.md`)  
**Road Coverage:** **99.95%** (`3,671 / 3,673` 10 m polyline samples within 8 m of a placed road module)

---

## 1. Research Grounding

Field and cartographic research (recorded in `public/world/part2/z17/notes.md`) established the real-world geography and urban character of Z17:
- **Jamwa Ramgarh Road (SH-55) & Agra Road / Ghat Ki Guni Connector:** Explicitly named across `rd` polylines in `c17_10`, `c17_11`, `c17_12`, `c18_12`, and `c19_12`. Serves as the eastern pilgrim and transit spine connecting Galta Gate to the Agra Road corridor and the Galtaji valley mouth.
- **Neighborhood Fabric:** Galta Gate & Rishi Galav Nagar (`c17_10`), Goverdhan Puri & Automobile Nagar (`c17_11`), Surya Nagar & Mandi Khatikan fringe (`c17_12`), Lal Dungri & northern Aravalli foothills (`c18_10`, `c18_11`), the dense Agra Road pilgrim-lodge, bus-ticket, and prasad corridor (`c18_12`), the untamed Aravalli Galta Ridge forest (`c19_10`), hill-foot ashram lanes (`c19_11`), and the climbing **Galtaji South Valley Approach** (`c19_12`, climbing from `75 m` to `141 m`).
- **Galtaji Craft Specifics:** Multi-storey pilgrim lodges and dharamshalas with rooftop mumties/water tanks, bus-ticket and e-Mitra counters, visible shop interiors (wood/steel counters, plank benches, pendant lights, 6500K `OPEN` LEDs), stone pilgrim step flights, **monkey-guard railings and curved anti-climb iron spikes** (`stairs_balconies.railings.grill.childproof_bars_200`, `belly_peti_200`, `walls_gates.coping.iron_spikes.curved_anti_climb_2m`) protecting parapets from macaques, and roasted peanut/chana monkey-feed, lac bangle, marigold garland, chai tapri, and jalebi/bhajiya carts.

---

## 2. Approach & Multi-Subagent Architecture

- **100% Catalog-Only Authoring (Zero `index.json` edits):** Verified a 3,896-object active catalog menu with exact `bbox` and `variants` directly against `public/assets/objects/index.json` and `tools/part2/qa_zones.py`, selecting authentic Jaipur assets across 13 families.
- **Subagent Specialization:** Dedicated Street Builder subagents authored the two hero clusters (`c18_12` Agra Road Pilgrim-Lodge Corridor and `c19_10`/`c19_11`/`c19_12` Aravalli Ridge & Galtaji South Valley Approach) while the Zone Architect built the western/central arterial and foothill fabric (`c17_10`–`c18_11`) and executed a cross-chunk border AABB reconciliation pass so all 9 chunks pass `qa_zones.py` together with zero overlaps.
- **Multi-Storey & Street-Life Composition:** Multi-floor footprints stack 2nd- and 3rd-floor wall panels (`walls_gates.wall.*` at `y = base_y + h1`, `base_y + h1 + h2`) topped with rooftop mumties, Sintex water tanks, terrace bundles, and brick/glass/anti-climb coping, following the theme bible's Bazaar + pilgrim-lodge palette (`pink_weathered`, `pink_peeling`, `lime_white`, `brick_red`, `mixed_patch`, `sandstone_ashlar`) and warm 3000K / cool 6500K night contrast.

---

## 3. Placement Counts

### By Chunk

| Chunk | District / Role | Placements | Building Cov. | Road Cov. |
| :--- | :--- | ---: | ---: | ---: |
| `c17_10` | Galta Gate & Rishi Galav Nagar | 1,746 | 100.0% (644/644) | 100.0% (667/667) |
| `c17_11` | Goverdhan Puri, Lal Dungri West & Automobile Nagar | 1,546 | 99.2% (499/503) | 100.0% (684/684) |
| `c17_12` | Surya Nagar, Mandi Khatikan Fringe & Agra Rd Connector | 1,256 | 99.5% (376/378) | 99.8% (636/637) |
| `c18_10` | Rishi Galav Foothills & Northern Aravalli Slope | 230 | 100.0% (46/46) | 100.0% (36/36) |
| `c18_11` | Goverdhan Puri East & Lal Dungri Slope | 1,009 | 100.0% (301/301) | 100.0% (339/339) |
| `c18_12` | **HERO — Agra Road Pilgrim-Lodge & Prasad Corridor** | 1,922 | 98.7% (386/391) | 99.8% (616/617) |
| `c19_10` | Aravalli Galta Ridge Forest & Summit Chhatri | 453 | N/A (0/0) | N/A (0/0) |
| `c19_11` | Galtaji Hill-Foot Ashram & Shrine Lanes | 364 | 100.0% (37/37) | 100.0% (68/68) |
| `c19_12` | **HERO — Galtaji South Valley Approach & Hanuman Shrine** | 2,463 | 100.0% (177/177) | 100.0% (624/624) |
| **Total** | **Zone Z17 (9 chunks)** | **10,989** | **99.6% (2,466/2,477)** | **99.95% (3,671/3,673)** |

### By Object Family

| Family | Count | Highlights |
| :--- | ---: | :--- |
| `walls_gates` | 4,860 | Multi-storey stacked lodge/mohalla walls, sandstone/rubble ashram walls, brick/glass/anti-climb iron-spike coping |
| `roads` | 3,431 | 4-lane median & 2-lane Jamwa Ramgarh Rd carriageways, zebra crossings, mohalla lanes, Kota footpaths |
| `vegetation` | 1,222 | Aravalli kikar, neem, peepal, thorny ber scrub, quartzite boulders & crags, Tulsi planters |
| `rooftop` | 400 | Rooftop mumties, Sintex water tanks, terrace utility bundles |
| `lights` | 265 | Warm 3000K sodium + cool 6500K LED cobra streetlamps & shop awning pendants |
| `heritage` | 206 | Galtaji South Gate & Hanuman Shrine courtyard (jagati plinth, ribbed dome, cusped wide arch, 4/8-pillar chhatris, garbhagriha door, bell frames, deep/dhwaja stambhas), haveli portals, summit chhatri |
| `market` | 140 | Roasted peanut/chana carts, lac bangle carts, marigold garland carts, chai tapris, jalebi/bhajiya stalls, visible shop wood/steel counters & plank benches |
| `soft_cloth` | 134 | Striped shop awnings, bazaar canopies, marigold festoon bunting |
| `stairs_balconies` | 123 | Pilgrim step flights, monkey-guard railings (`childproof_bars_200`, `belly_peti_200`), upper-floor balconies & jharokhas |
| `signage` | 122 | Rail/Bus Tickets boards, e-Mitra boards, bus-stop poles/route signs, dhaba/chai menus, 6500K LED `OPEN` signs |
| `street` | 38 | Auto-stand shelters, PHED handpumps, resting benches |
| `vehicles` | 33 | Parked RSRTC/JCTSL city buses, Vikram passenger tempos, canopy e-rickshaws, beater CNG autos, scooters |
| `power_infra` | 15 | JVVNL power poles & overhead wire webs |

---

## 4. Gate & Build Verification

### `python3 tools/part2/qa_zones.py --zone z17` — **EXIT 0 (PASS)**
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        11
G3 physical                      0         0
G4 roads                         0         2
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
10989 placements — PASS (0 errors), 13 warning(s)
```

### `npm run build` — **EXIT 0 (PASS)**
- Next.js 16.5.1 (Turbopack) compiled cleanly in `32.3s`, TypeScript check passed in `30.1s`, all 5 static routes prerendered cleanly.

---

## 5. Visual QA Captures (`research/qa/part2-z17/`)

14 in-engine screenshots + `capture-stats.json` captured via headless Chromium (`800×450`, SwiftShader WebGL) across day (`12:00`), golden hour (`17:30`), and night (`21:00`):
- **Hero 1 (`c19_12` Galtaji South Gate & Hanuman Shrine):** `c19_12_galtaji_shrine_day.png`, `c19_12_galtaji_shrine_golden.png`, `c19_12_galtaji_shrine_night.png`, `c19_12_valley_climb_golden.png`
- **Hero 2 (`c18_12` Agra Road Pilgrim-Lodge Corridor):** `c18_12_agra_lodges_day.png`, `c18_12_agra_lodges_golden.png`, `c18_12_agra_lodges_night.png`
- **Regular 1 (`c17_10` Galta Gate & Rishi Galav Nagar):** `c17_10_galta_gate_day.png`, `c17_10_galta_gate_golden.png`, `c17_10_galta_gate_night.png`
- **Regular 2 (`c17_11` Goverdhan Puri & Automobile Nagar):** `c17_11_auto_nagar_day.png`, `c17_11_auto_nagar_golden.png`, `c17_11_auto_nagar_night.png`
- **Ridge Bonus (`c19_10` Aravalli Summit Chhatri Lookout):** `c19_10_summit_chhatri_golden.png`

---

## 6. Border Stitching & Edge Decisions (SPEC §8)

- **North (`z = 0`, `z05`):** Jamwa Ramgarh Road and Rishi Galav residential spurs in `c17_10` and `c18_10` terminate within `2.0 m` of `z = 0`.
- **West (`x = 2800`, `z16`):** Arterial feeders and residential lanes in `c17_10`, `c17_11`, and `c17_12` terminate within `2.0 m` of `x = 2800`.
- **South (`z = 1200`, `z22` & `z25`):** All Jamwa Ramgarh Road / Agra Road trunk arms (`c17_12`, `c18_12`, `c19_12`) and both Galtaji South pedestrian climb paths (`rd87`, `rd88` in `c19_12`) terminate within `0.11–1.72 m` of `z = 1200`.
- **Internal chunk boundaries (`x = 3200, 3600`, `z = 400, 800`):** Reconciled 79 cross-chunk border AABB overlaps down to **0 errors** across all 9 chunks.

---

## 7. Honest Weaknesses & Orchestrator Notes

1. **11 G2 Demolition Warnings (0.4% of base):** 4 tight footprints in `c17_11`, 2 in `c17_12`, and 5 in `c18_12` sit directly inside busy arterial carriageways or compressed junction corners where any full-size wall would violate G3a; all 11 are documented as deliberate clearances in `dossier.md`.
2. **2 G4 Single-Sample Road Gap Warnings (`0.05%`):** One sample in `c17_12` (`10.0 m`) and one in `c18_12` (`8.3 m`) remained after removing cross-chunk overlapping border road tiles; overall road coverage stays at `99.95%`.
3. **SwiftShader Capture Timing on `c18_12_agra_lodges_golden.png`:** Under CPU SwiftShader WebGL, `c18_12`'s 1,922-placement chunk took longer than 80 s to finish GPU upload on the golden-hour pass (`c18_12_agra_lodges_night.png`, `c19_12_galtaji_shrine_day.png`, `c19_12_valley_climb_golden.png`, `c17_10_galta_gate_golden.png`, `c17_11_auto_nagar_night.png`, and `c19_10_summit_chhatri_golden.png` all rendered full chunk geometry).
4. **No Custom Recipes Needed:** Every craft requirement (including monkey-guard railings, anti-climb coping, peanut/chana carts, bangle/garland stalls, RSRTC buses, and temple gateway pieces) was satisfied using existing catalog objects — no `handmade_z17/` overrides or `index.json` edits were required.
