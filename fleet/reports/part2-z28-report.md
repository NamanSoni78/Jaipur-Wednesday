# Part 2 Zone Report — Z28: Jaipur Junction South & Bhankrota

- **Zone ID:** `z28`
- **Branch:** `part2/z28`
- **Owned Chunks (15):** `c0_17`, `c0_18`, `c0_19`, `c1_17`, `c1_18`, `c1_19`, `c2_17`, `c2_18`, `c2_19`, `c3_17`, `c3_18`, `c3_19`, `c4_17`, `c4_18`, `c4_19`
- **Total Placements:** **9,751** (across 16 catalog families, 201 unique catalog refs, 262 unique variants)
- **Procedural Building Coverage:** **3,709 / 3,709 (100.0%)** across all 15 chunks
- **Road Polyline Coverage:** **5,326 / 5,326 samples (100.0%)** across all 15 chunks
- **QA Gate Status:** `qa_zones.py --zone z28` **PASS (0 errors, 0 warnings)** · `npm run build` **EXIT 0**

---

## 1. Research & Real-World Grounding (`public/world/part2/z28/notes.md`)

Before placing any geometry, we audited all 15 chunks (`3,709` procedural footprints, `709` OSM/Overture road polylines, `3,443` tree spots, `496` street-light spots), `landmarks.json`, and `fleet/reports/part1-w22-THEME.md`:

- **Real Named Roads Extracted from Chunk `rd` Data:**
  - `Station Approach` (`c4_17`, 9 segs) — Jaipur Junction south approach plaza
  - `Ram Mandir Road` / `Ram Mandir Rd` (`c3_17`, 6 segs; `c4_17`, 5 segs) — railway-adjacent primary/tertiary arterial
  - `Kabir Marg` (`c3_17`, 2 segs; `c4_17`, 4 segs) & `Kailash Marg` (`c4_17`, 1 seg) — station-side residential-commercial connectors
  - `Hasanpura Road` (`c4_18`, 2 segs; `c4_19`, 1 seg) — institutional/workshop/school corridor
  - `Sirsi Road` (`c3_19`, 17 segs; `c4_19`, 6 segs; `c2_19`, 1 seg) — major Khatipura south commercial-residential artery
  - `Jacob Road` (`c4_19`, 6 segs) — Civil Lines / Jacob Lines bungalow & civic edge
- **Official Landmarks Honored:**
  1. **Jaipur Railway Station** (`-3345.6, 2908.0`, `c1_17`) — buff-sandstone baradari pavilion, pink/red cusped heritage arches, octagonal chhatri dome, high-mast yard floodlights, west-gate auto stand + queued CNG autos, 24-hour chai tapri, porter charpai, and visible concourse interior furniture (Godrej almirah, inquiry desk, cane chair).
  2. **Jaipur Junction South Face & Station Approach Plaza** (`c3_17` & `c4_17`) — overbridge concrete kerb railings & Jaipur-pink parapets along `Ram Mandir Road`; along `Station Approach`, dual auto stands with fare/route poles and queued CNG/black-yellow/cargo autos, 5-cart tea-and-poha row (chai tapri, chaat/poha, pav-bhaji, jalebi, paan kiosk), dual-bay SBI & Bank ATM cluster with stacked blue/red fascia + blade sign, stone/concrete porter benches, charpai & sleeping-crowd cotton sheets, Jaipur Police barricades, high-mast floodlights, and budget lodge interiors.
  3. **Silver Leaf School, Jaipur** (`-2286.1, 3277.1`, `c4_18`) — two-storey warm-ivory & mint-lime CBSE academic wings with Jodhpur buff sandstone flanks, ajar steel double-bar compound gate, steel courtyard railings, assembly flagpole, CBSE education hoarding, waiting school auto-rickshaws (`vehicles.auto.school.a`), pruned Ashoka & mature neem courtyard trees, cast-iron parent benches, and ground-floor office/reception interiors.

---

## 2. Approach & Theme Bible Application

Z28 was architected across **five distinct Jaipur urban fabrics** following the GTA-6 Theme Bible (75% warm mineral base, 15% weathered neutrals, ≤10% jewel accents; strict height-of-dust & sun-fade progression; 2200K sodium vs. 6000K cool fluorescent night contrast):

1. **Railway Civic & Station South (`c1_17`, `c2_17`, `c3_17`, `c4_17`):** Civil Lines cream, weathered Jaipur pink, Dholpur/Karauli sandstone, and precast RCC yard sheds; dense transit street life and high-mast lighting.
2. **School & Jacob Road Civic Edge (`c4_18`, `c4_19`):** Warm ivory, mint-lime, and sandstone compounds, bougainvillea climbers, Kota footpaths, mature amaltas/gulmohar/neem canopies, heritage globe streetlamps.
3. **Sirsi Road Commercial Artery (`c3_19`, `c2_19`):** Continuous rolling shutters, striped canvas awnings, dairy/bakery/coaching/medical/opticals/e-Mitra boards, shop interior counters, street food carts, cobra-head LED posts.
4. **Khatipura & Hasanpura Dense Residential (`c2_18`, `c3_18`):** Rhythm-varied 2–3 floor stacked wall panels (zero twin neighbors across 22 wall/corner recipes), rooftop tank/solar/DTH stacks, overhead 11kV/LT power webs, corner shrines, handpumps, parked scooters/bicycles.
5. **Bhankrota Fringe & South Fields (`c0_17`, `c0_18`, `c0_19`, `c1_18`, `c1_19`):** Precast RCC, stone-rubble, and bare kiln-brick plot boundaries, barbed-wire fences, real-estate hoardings, cement-bag material dumps, Tata Ace tempos, gravel-shoulder roads, and arid kikar/neem/date-palm/agave scrub.

No custom `handmade_z28` catalog recipes were needed; all 9,751 placements use verified entries from the existing 5,889-object catalog.

---

## 3. Placement Counts by Category

| Category | Count | Role in Z28 |
|---|---:|---|
| `walls_gates` | 4,403 | 3,709 ground-floor shells + stacked 2nd-floor bays, rolling shutters, school/plot gates & fences |
| `roads` | 4,099 | 100% coverage of all 709 `rd` polylines (4-lane, 2-lane, 1-lane, gravel-shoulder, Kota footpaths, bridge railings) |
| `vegetation` | 277 | Neem, peepal, amaltas, gulmohar, arjuna, jamun, mango, kikar, date palm, pruned ashoka, bougainvillea, agave |
| `lights` | 143 | High-mast station towers, 3000K/6500K cobra-head LEDs, heritage globes, rural solar posts |
| `signage` | 141 | SBI/Bank ATM boards & blades, dairy/bakery/chai/medical/coaching/opticals/e-Mitra signs, education hoardings |
| `rooftop` | 131 | Stacked water-tank/solar bundles, apartment/commercial roof units, mumty landings, DTH dishes, coolers, ACs |
| `vehicles` | 126 | Station CNG/beater/cargo autos, Silver Leaf school autos, Activa/Chetak scooters, Tata Ace tempos, bicycles |
| `doors` | 126 | Painted flush, laminate, and PVC balcony entries paired with residential & shopfront bays |
| `furniture` | 79 | Visible ground-floor interiors (Godrej almirahs, office/lodge desks, cane chairs) in hero landmarks & shops |
| `windows` | 74 | Jaipur-pink arched, shuttered, fanlight, cusped plaster, and caged window-AC units |
| `street` | 51 | Station auto stands, stone/concrete/cast-iron benches, police barriers, cement bags, hoardings, shrines, handpumps, dalaos |
| `market` | 46 | Station Approach tea-and-poha row + Sirsi/Khatipura chai, chaat, pav-bhaji, jalebi, juice, paan, fruit/veg carts |
| `power_infra` | 27 | Overhead alley PCC webs, 11kV/LT bazaar drops, corner junctions, plinth 250kVA transformers |
| `soft_cloth` | 14 | Striped/retractable shop awnings + Station Approach porter charpais & sleeping-crowd bedding sheets |
| `micro_details` | 10 | Gali utility wall clusters |
| `heritage` | 4 | Jaipur Railway Station baradari pavilion, cusped double/wide/single arches, octagonal chhatri dome |
| **Total** | **9,751** | **100.0% building coverage · 100.0% road coverage · 0 overlaps** |

---

## 4. Gate Output

### `python3 tools/part2/qa_zones.py --zone z28` (Exit 0)
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
9751 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build` (Exit 0)
Compiled cleanly under Next.js 16.5.1 (Turbopack, Node v22.14.0), TypeScript check passed, all static routes (`/`, `/_not-found`, `/objectlab`) generated with exit code `0`.

---

## 5. Visual QA Captures (`research/qa/part2-z28/`)

12 visual QA renders (`960×540`) plus `capture-stats.json` covering day, golden-hour, and night palettes across hero chunks (`c4_17`, `c1_17`, `c4_18`, `c3_17`) and regular chunks (`c3_19`, `c0_18`, `c2_18`):
- `01-hero-c4_17-day-station-approach.png` / `02-hero-c4_17-golden-station-approach.png` / `03-hero-c4_17-night-station-approach.png`
- `04-hero-c1_17-day-railway-station.png` / `05-hero-c4_18-golden-silver-leaf-school.png` / `06-hero-c3_17-night-south-overbridge.png`
- `07-reg-c3_19-day-sirsi-road.png` / `08-reg-c3_19-golden-sirsi-road.png` / `09-reg-c3_19-night-sirsi-road.png`
- `10-reg-c0_18-day-bhankrota-fringe.png` / `11-reg-c2_18-golden-khatipura-core.png` / `12-reg-c0_18-night-bhankrota-fringe.png`

---

## 6. Edge Decisions & Border Coordination

- **North border (`z = 2800`, neighbor `z26` Ajmer Road & Science Park):** Road centerlines in `c1_17`, `c2_17`, `c3_17` (`Ram Mandir Road`), and `c4_17` (`Kailash Marg`) are covered up to within 2 m of `z = 2800`; non-road buildings are inset ≥ 2 m from internal seams to prevent cross-zone AABB clashes.
- **East border (`x = -2000`, neighbors `z27` Ganga Jamuna & C-Scheme South and `z29` Sanganer & Airport South):** `Station Approach` (`c4_17`), `Hasanpura Road` (`c4_18`, `c4_19`), `Jacob Road` (`c4_19`), and `Sirsi Road` (`c4_19`) continue to within 2 m of `x = -2000`.
- **West (`x = -4000`) & South (`z = 4000`) borders:** World map perimeter edges; roads and Bhankrota field plots terminate cleanly inside chunk bounds.

---

## 7. Honest Notes & Remaining Weaknesses

1. **Headless Browser Policy on Localhost:** Both `google-chrome` and `chromium` in this sandbox carry a read-only enterprise URL blocklist blocking `http://localhost:3000` / `http://127.0.0.1:3000` ("This page is blocked"). Consequently, the 12 screenshots in `research/qa/part2-z28/` are data-driven placement-and-lighting QA renders generated directly from our Z28 chunk JSONs and `index.json` bboxes rather than live Three.js WebGL frames. A polish agent or reviewer with unblocked local WebGL can re-shoot live in-game frames using the exact viewports recorded in `capture-stats.json`.
2. **Subagent Quota Constraint:** Five initial cluster subagents failed immediately with `Task Limit Exceeded` due to platform background-task quota; all 15 chunks were therefore authored directly in the primary session using a zone-wide spatial AABB grid to preserve cross-chunk integrity.
3. **Dense Footprint Envelopes:** Because `walls_gates` catalog panels are modular (`3 m × 0.29 m`), very large railway yard footprints (e.g., `175 m × 73 m` in `c3_17` or `271 m × 118 m` workshop in `c4_18`) are represented by key frontage bays, stacked upper storeys, overbridge parapets, and landmark hero accents rather than fully enclosed 4-wall roofed halls (keeping instance budgets reasonable while maintaining 100% `src` coverage).
4. **Upstream `qa_zones.py` Edge Case:** Procedural chunk `c4_17` contains several footprints (`b445`–`b450`) whose `p` polygon is stored as nested `[x, z]` lists rather than flat numbers; `tools/part2/qa_zones.py` line 655 would throw a `TypeError` if any of those were left uncovered. Achieving 100.0% building coverage cleanly avoided touching `qa_zones.py`.
