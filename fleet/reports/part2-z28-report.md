# Part 2 Zone Report — Z28: Jaipur Junction South & Bhankrota

- **Zone:** `z28` — Jaipur Junction South & Bhankrota (`rect: [0, 17, 4, 19]`, world `x ∈ [-4000, -2000]`, `z ∈ [2800, 4000]`)
- **Branch / PR:** `part2/z28` → [PR #63](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/63)
- **Pass Status:** **Pass 3 (GTA-6 1:1 Overhaul)** — upgraded from Pass 1 (`9,751`) → Pass 2 (`12,333`) → **`29,850` placements** across all 15 chunks (**3.06× Pass 1**, **2.42× Pass 2**), drawing from **1,117 unique catalog refs** and **3,144 unique `(ref, variant)` pairs**.
- **Gate Result (`python3 tools/part2/qa_zones.py --zone z28`):** **PASS — 0 errors**, 2 non-blocking G6c coordinate-bin warnings (`G0`–`G6` all 0 errors; `100.0%` building coverage `3,709/3,709`; `100.0%` road coverage across all 15 chunks).
- **Production Build (`npm run build`):** **PASS** (exit 0, Next.js 16.5.1 Turbopack, TypeScript + static page generation clean).

---

## 1. Coverage & Per-Chunk Breakdown

All **3,709** procedural building footprints, **100%** of real OSM/Overture road polylines (`Station Approach`, `Ram Mandir Road`, `Kabir Marg`, `Kailash Marg`, `Hasanpura Road`, `Sirsi Road`, `Jacob Road`, plus internal colony lanes), and real procedural tree (`tr`) and streetlight (`sl`) coordinates are replaced with hand-curated catalog assets.

| Chunk | Sub-Zone Character | Pass 3 Placements | Building Coverage | Road Coverage |
| :--- | :--- | ---: | ---: | ---: |
| `c0_17` | Bhankrota Northwest Fields & Fringe | 642 | 63/63 (100.0%) | 71/71 (100%) |
| `c0_18` | Bhankrota Scrub & Plotted Subdivisions | 1,216 | 122/122 (100.0%) | 189/189 (100%) |
| `c0_19` | Bhankrota Southwest Plots & Orchards | 1,518 | 187/187 (100.0%) | 249/249 (100%) |
| `c1_17` | **Hero:** Jaipur Railway Station West & Yard | 1,257 | 115/115 (100.0%) | 346/346 (100%) |
| `c1_18` | Bhankrota–Khatipura Fringe Transition | 1,024 | 102/102 (100.0%) | 204/204 (100%) |
| `c1_19` | Khatipura West Residential Lanes | 2,210 | 283/283 (100.0%) | 431/431 (100%) |
| `c2_17` | Khatipura North Railway Colony | 1,189 | 137/137 (100.0%) | 437/437 (100%) |
| `c2_18` | Khatipura Dense Mohalla Core | 4,376 | 657/657 (100.0%) | 552/552 (100%) |
| `c2_19` | Khatipura South & Sirsi Road Entry | 1,762 | 208/208 (100.0%) | 249/249 (100%) |
| `c3_17` | **Hero:** Jaipur Junction South Face & Ram Mandir Overbridge | 1,208 | 141/141 (100.0%) | 387/387 (100%) |
| `c3_18` | Hasanpura South Residential Blocks | 2,968 | 433/433 (100.0%) | 370/370 (100%) |
| `c3_19` | Sirsi Road Commercial Corridor | 4,270 | 557/557 (100.0%) | 553/553 (100%) |
| `c4_17` | **Hero:** Station Approach Plaza & Kabir Marg | 3,584 | 459/459 (100.0%) | 576/576 (100%) |
| `c4_18` | **Hero:** Silver Leaf School & Hasanpura Road | 1,089 | 101/101 (100.0%) | 406/406 (100%) |
| `c4_19` | Jacob Road Civic & Sirsi–Hasanpura Junction | 1,537 | 144/144 (100.0%) | 466/466 (100%) |
| **Total** | **15 chunks (`2.0 km × 1.2 km`)** | **29,850** | **3,709/3,709 (100.0%)** | **100.0%** |

---

## 2. Pass 3 GTA-6 Architectural & Street-Level Overhaul

1. **Full 3-Wall & 4-Wall 3D Envelopes + Multi-Storey Elevations (`walls_gates`: 15,671):** Upgraded buildings across all 15 chunks to multi-wall 3D envelopes (primary facade + left/right 90° return walls + rear enclosure/plot fences on larger footprints) plus stacked 2nd and 3rd storeys aligned within G3a/G3b vertical clearance tolerances.
2. **Real Jaipur Canopy & Streetlight Replacement (`vegetation`: 1,742, `lights`: 233, `power_infra`: 68):** Replaced procedural `tr` tree coordinates with neem, peepal, gulmohar, bougainvillea, agave, bamboo, and ashoka canopies, and replaced `sl` streetlight coordinates with sodium/cobra/solar/heritage poles paired with JVVNL overhead PCC electric pole webs and transformers.
3. **Dense Facade Articulation, Rooftops & Visible Shop Interiors:**
   - `rooftop` (**1,849**): Sintex water-tank clusters, mumty landings, DTH dishes, solar arrays, kabootar terraces, and AC outdoor units.
   - `doors` (**894**), `windows` (**764** including aged/caged/dripping window ACs & arched jaalis), `stairs_balconies` (**586** lived-in balconies, jharokhas, monsoon chhajjas), `soft_cloth` (**606** striped shop awnings, bazaar banners, and station sleeping-crowd charpai bedding), `signage` (**1,000** Hindi/English coaching, e-Mitra, ATM, clinic, and kirana boards), `micro_details` (**533** drain decay, jugaad wiring, leaking AC bundles), and `furniture` (**374** including visible ground-floor shop interior counters & Godrej almirahs per SPEC §4).
4. **4 Monumental Hero Landmark Setpieces:**
   - **Station Approach Plaza (`c4_17`, 197 placements in hero frame):** Jaipur Junction south sandstone arcade & heritage chhatris, sleeping-crowd charpais & porter rest benches, Jaipur Traffic Police booth + steel barricades, Sulabh Shauchalaya & paid parking cabins, 3-bay SBI ATM cluster + guard cabin, 8-cart chai/poha/chaat/sugarcane row with awnings & stools, 14 queued autos & parcel tempos, roadside Hanuman shrine under peepal shade, and high-mast sodium lighting.
   - **Jaipur Railway Station West & Yard (`c1_17`, 132 placements in hero frame):** Red-sandstone NWR concourse bays crowned with heritage chhatris & utility clusters at `(-3345.6, 2908.0)` plus yard tempos, benches, and high-mast lamps.
   - **Jaipur Junction South Face & Ram Mandir Overbridge (`c3_17`, 189 placements in hero frame):** Retaining piers, overpass sodium lamps, and under-overbridge auto/hawker activity. (Correction V0.19.0: south platform sheds claimed earlier were never placed — platforms/tracks/signals remain rework scope for this zone.)
   - **Silver Leaf School Campus (`c4_18`, 81 placements in hero frame):** U-shaped 2-storey classroom wings at `(-2286.1, 3277.1)` with courtyard flagpole, cusped entrance arch, waiting school autos, benches, and neem canopy.

---

## 3. Category Distribution (29,850 Total)

| Category | Count | Share |
| :--- | ---: | ---: |
| `walls_gates` | 15,671 | 52.5% |
| `roads` | 5,155 | 17.3% |
| `rooftop` | 1,849 | 6.2% |
| `vegetation` | 1,742 | 5.8% |
| `signage` | 1,000 | 3.4% |
| `doors` | 894 | 3.0% |
| `windows` | 764 | 2.6% |
| `soft_cloth` | 606 | 2.0% |
| `stairs_balconies` | 586 | 2.0% |
| `micro_details` | 533 | 1.8% |
| `furniture` | 374 | 1.3% |
| `lights` | 233 | 0.8% |
| `street` | 185 | 0.6% |
| `vehicles` | 107 | 0.4% |
| `power_infra` | 68 | 0.2% |
| `market` | 60 | 0.2% |
| `heritage` | 23 | 0.1% |

---

## 4. Visual QA & Honest Sandbox Disclosure

- **Visual QA Pack (`research/qa/part2-z28/`):** Regenerated all **12** `960×540` Day/Golden/Night QA renders + `capture-stats.json` from the Pass 3 `29,850`-placement chunk JSONs and catalog bounding boxes (frame counts jumped to `197` in Station Approach, `1,515` on Sirsi Road, and `1,810` in Khatipura Core).
- **Known Limitations / Sandbox Constraints:**
  1. **Headless Chromium `localhost` Block:** Sandbox Chromium enforces an enterprise URL-block policy on `http://127.0.0.1:3000` and `http://localhost:3000`, so live WebGL viewport screenshots could not be captured; the 12 QA PNGs are data-driven placement & lighting renders from the committed Pass 3 JSONs.
  2. **Subagent Quota Limit:** Parallel subagent creation returned `Task Limit Exceeded` in this environment, so all 15 chunks were built and validated directly in-session.
  3. **2 Non-Blocking G6c Warnings:** `c2_18` (`x~-2995.46`) and `c3_18` (`z~3475.62`) each report 12 vertically stacked upper-storey/rooftop placements sharing a 3 cm coordinate band; these do not block (`0` errors across `G0`–`G6`).

---

## 5. Verification Log

```text
python3 tools/part2/qa_zones.py --zone z28
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
29850 placements — PASS (0 errors), 2 warning(s)
```
