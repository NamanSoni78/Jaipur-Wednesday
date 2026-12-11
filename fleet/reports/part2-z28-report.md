# Part 2 Zone Report — Z28: Jaipur Junction South & Bhankrota

- **Zone:** `z28` — Jaipur Junction South & Bhankrota (`rect: [0, 17, 4, 19]`, world `x ∈ [-4000, -2000]`, `z ∈ [2800, 4000]`)
- **Branch / PR:** `part2/z28` → [PR #63](https://github.com/NamanSoni78/Jaipur-Wednesday/pull/63)
- **Pass Status:** **Pass 2 (GTA-6 3D Multi-Wall Overhaul)** — upgraded from Pass 1 (`9,751` placements) to **`12,333` placements** across all 15 chunks (`+2,582` placements, `+26.5%` architectural & micro-detail density).
- **Gate Result (`python3 tools/part2/qa_zones.py --zone z28`):** **PASS — 0 errors, 0 warnings** (`G0`–`G6` all green).
- **Production Build (`npm run build`):** **PASS** (exit 0, Next.js 16.5.1 Turbopack, TypeScript + static page generation clean).

---

## 1. Coverage & Per-Chunk Breakdown

All **3,709** procedural building footprints and **100%** of real OSM/Overture road polylines (`Station Approach`, `Ram Mandir Road`, `Kabir Marg`, `Kailash Marg`, `Hasanpura Road`, `Sirsi Road`, `Jacob Road`, plus internal colony lanes) are replaced with hand-curated catalog assets.

| Chunk | Sub-Zone Character | Pass 2 Placements | Building Coverage | Road Coverage |
| :--- | :--- | ---: | ---: | ---: |
| `c0_17` | Bhankrota Northwest Fields & Fringe | 225 | 63/63 (100.0%) | 71/71 (100%) |
| `c0_18` | Bhankrota Scrub & Plotted Subdivisions | 490 | 122/122 (100.0%) | 189/189 (100%) |
| `c0_19` | Bhankrota Southwest Plots & Orchards | 611 | 187/187 (100.0%) | 249/249 (100%) |
| `c1_17` | **Hero:** Jaipur Railway Station West & Yard | 560 | 115/115 (100.0%) | 346/346 (100%) |
| `c1_18` | Bhankrota–Khatipura Fringe Transition | 406 | 102/102 (100.0%) | 204/204 (100%) |
| `c1_19` | Khatipura West Residential Lanes | 918 | 283/283 (100.0%) | 431/431 (100%) |
| `c2_17` | Khatipura North Railway Colony | 613 | 137/137 (100.0%) | 437/437 (100%) |
| `c2_18` | Khatipura Dense Mohalla Core | 1,514 | 657/657 (100.0%) | 552/552 (100%) |
| `c2_19` | Khatipura South & Sirsi Road Entry | 738 | 208/208 (100.0%) | 249/249 (100%) |
| `c3_17` | **Hero:** Jaipur Junction South Face & Ram Mandir Overbridge | 631 | 141/141 (100.0%) | 387/387 (100%) |
| `c3_18` | Hasanpura South Residential Blocks | 1,088 | 433/433 (100.0%) | 370/370 (100%) |
| `c3_19` | Sirsi Road Commercial Corridor | 1,663 | 557/557 (100.0%) | 553/553 (100%) |
| `c4_17` | **Hero:** Station Approach Plaza & Kabir Marg | 1,517 | 459/459 (100.0%) | 576/576 (100%) |
| `c4_18` | **Hero:** Silver Leaf School & Hasanpura Road | 622 | 101/101 (100.0%) | 406/406 (100%) |
| `c4_19` | Jacob Road Civic & Sirsi–Hasanpura Junction | 737 | 144/144 (100.0%) | 466/466 (100%) |
| **Total** | **15 chunks (`2.0 km × 1.2 km`)** | **12,333** | **3,709/3,709 (100.0%)** | **100.0%** |

---

## 2. Pass 2 Architectural & Street-Level Overhaul

In response to Pass 1 review feedback targeting GTA-6 1:1 depth rather than thin single-wall panels, Pass 2 rebuilt the entire zone with:

1. **Multi-Wall 3D Building Envelopes & Vertical Elevations (`walls_gates`: 6,014):** Upgraded standalone facade panels into 3D corner-returned building massing (90° side return walls paired with primary street facades) and stacked 2nd/3rd-storey upper elevations aligned within G3a/G3b vertical clearance tolerances (`+0.005 m` above base AABB).
2. **Cantilevered Balconies, Jharokhas, Chhajjas & Rooftop Skylines (`stairs_balconies`: 125, `rooftop`: 304):** Added cantilevered sandstone/ironwork balconies, decorative jharokhas, and monsoon chhajjas above upper facades, plus rooftop mumty landings, Sintex water-tank clusters, solar panels, and DTH dishes.
3. **4 Monumental Hero Landmark Setpieces:**
   - **Station Approach Plaza (`c4_17`):** 4 auto-rickshaw stands with 10 autos, 8-cart chai/poha row, 3-bay SBI ATM cluster with security guard cabin, Jaipur Traffic Police booth, paid parking cabin, porter rest benches, and high-mast sodium lighting.
   - **Jaipur Railway Station West & Yard (`c1_17`):** Multi-bay NWR platform sheds, parcel/yard buildings, railway quarters, and approach signage anchored on the real landmark coordinate `(-3345.6, 2908.0)`.
   - **Jaipur Junction South Face & Ram Mandir Overbridge (`c3_17`):** South platform sheds, overbridge approach ramps, cycle/auto stands, and weathered masonry retaining walls.
   - **Silver Leaf School Campus (`c4_18`):** U-shaped 2-storey school compound anchored at `(-2286.1, 3277.1)` with gated courtyard, neem shade canopy, and Hasanpura Road frontage.
4. **Visible Ground-Floor Interiors, Weathering Micro-Details & Street Life:** Added `doors` (208), `windows` (73), `furniture` (121), `soft_cloth` awnings/canopies (98), `micro_details` weathering bundles (80), `market` stalls/thelas (74), `signage` (179), `street` fixtures/cabins/shrines/handpumps (128), `decor` (52), `lights` (195), `vehicles` (189), `vegetation` (361), `power_infra` (27), and `heritage` (5).
5. **Catalog Diversity & Theme Bible Compliance:** **237** unique catalog refs across **855** unique `(ref, variant)` pairs, following the `part1-w22-THEME.md` palette (75% warm Jaipur sandstone/lime-wash base, 15% weathered monsoon neutrals, ≤10% jewel/signage accents) and non-templated per-placement `why` reasoning grounded in real roads and footprint IDs.

---

## 3. Category Distribution (12,333 Total)

| Category | Count | Share |
| :--- | ---: | ---: |
| `walls_gates` | 6,014 | 48.8% |
| `roads` | 4,100 | 33.2% |
| `vegetation` | 361 | 2.9% |
| `rooftop` | 304 | 2.5% |
| `doors` | 208 | 1.7% |
| `lights` | 195 | 1.6% |
| `vehicles` | 189 | 1.5% |
| `signage` | 179 | 1.5% |
| `street` | 128 | 1.0% |
| `stairs_balconies` | 125 | 1.0% |
| `furniture` | 121 | 1.0% |
| `soft_cloth` | 98 | 0.8% |
| `micro_details` | 80 | 0.6% |
| `market` | 74 | 0.6% |
| `windows` | 73 | 0.6% |
| `decor` | 52 | 0.4% |
| `power_infra` | 27 | 0.2% |
| `heritage` | 5 | 0.04% |

---

## 4. Visual QA & Honest Sandbox Notes

- **Visual QA Pack (`research/qa/part2-z28/`):** Regenerated all **12** `960×540` QA renders (`01-hero-c4_17-day-station-approach.png` through `12-reg-c0_18-night-bhankrota-fringe.png`) plus `capture-stats.json` from the Pass 2 chunk JSONs and exact `index.json` bounding boxes across Day, Golden Hour, and Night lighting.
- **Sandbox Constraints (Transparent Disclosure):**
  1. **Headless Chromium `localhost` Block:** Both `google-chrome` and `chromium` in this sandbox enforce an enterprise URL-block policy on `http://127.0.0.1:3000` and `http://localhost:3000`, preventing live WebGL canvas screenshots from the local Next.js server. The 12 QA PNGs are therefore data-driven top-down placement & lighting renders computed directly from the committed Pass 2 chunk JSONs and catalog bboxes.
  2. **Subagent Quota Limit:** Parallel subagent creation returned `Task Limit Exceeded` in this environment, so all 15 chunks were engineered directly in the primary session.
  3. **Node 22 Runtime:** System Node is `v18.20.4`; `npm run build` was verified using local Node `v22.14.0` in `/tmp/node22/bin` without modifying `package.json` or `package-lock.json`.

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
12333 placements — PASS (0 errors), 0 warning(s)
```
