# PART 2 — ZONE REPORT: Z24 (Malviya Nagar North & Gopalpura)

- **Zone ID:** `z24` (`rect: [14, 15, 16, 18]`, world bounds `X ∈ [1600, 2800]`, `Z ∈ [2000, 3600]`)
- **Branch:** `part2/z24`
- **Total Placements:** **19,168** across **12 chunks** (`c14_15`–`c16_18`), using **322 unique catalog refs** and **266 unique material variants**
- **Coverage:** **99.81%** of procedural buildings (`6,709 / 6,722`; 13 justified road-encroachment demolitions documented in `dossier.md`) · **100.0%** of road polyline samples (`5,567 / 5,567`)
- **Hard Gates:** `python3 tools/part2/qa_zones.py --zone z24` → **EXIT 0 (0 errors)** · `npm run build` → **EXIT 0**

## 1. Research & Geographic Grounding

Research was written first to `public/world/part2/z24/notes.md`. Inspecting the real Overture/OSM data for `c14_15`–`c16_18` revealed an important geographic reality of Jaipur-Wednesday's rotated (`20.9°`) 8 km × 8 km projection:

- **13 Real Named Roads inside Z24:** `Mirza Ismail Road (MI Road)`, `Moti Doongri Road`, `Agra Road`, `Ghat Darwaja Bazaar Road`, `Sanjay Bazaar`, `Dhada Market`, `MSB Ka Rasta`, `KGB Ka Rasta`, `Basatiyon Ka Rasta`, `Thakur Pachewar Ka Rasta`, `Rasta Balaji Ki Kothi`, `Bhag Singh Rd`, and `Mandir Marg`.
- **2 Real Landmarks inside Z24:**
  1. **Shri Kali Mata Mandir (Outside Sanganeri Gate)** — `c14_16` at `(1621.1, 2471.6)`, just outside Sanganeri Gate at the MI Road / Moti Doongri Road threshold.
  2. **Behlol Khan Masjid** — `c15_15` at `(2286.2, 2023.7)`, the prominent community mosque on Ghat Darwaja Bazaar Road with triple-arch iwan, onion dome, twin minarets, and courtyard ablution tank.
- **Border Landmarks:** `Sanganeri Gate` (just west of `c14_15`/`c14_16`), `Gulzar Masjid` (north of `c16_15`), `Kohinoor Park` (`X=2800.7, Z=3478.4`, right on the `c16_18` / `z25` border), and `Anandpuri Park` (`X=1917.8, Z=3721.3`, just south of `c14_18` / `z30` border).

To honor **both** the real street/landmark ground truth and the work-order craft brief ("post-1990s middle-class Jaipur: builder flats with commercial ground floors, plotted homes with car porches, coaching-hub streets, car showrooms + gyms, drain-side linear park attempts, scooter piles, kite snags, water-cooler stands, 20-paint-scheme builder palette"), we staged a natural north-to-south urban gradient:
- **North row (`c14_15`, `c15_15`, `c16_15`):** Southern Walled City & Ghat Gate / Sanjay Bazaar / Agra Road edge in weathered/peeling Jaipur pink, geru terracotta, lakhori/red brick, and chuna cream, anchored by **Behlol Khan Masjid**.
- **Mid-north row (`c14_16`, `c15_16`, `c16_16`):** **Shri Kali Mata Mandir** at Sanganeri Gate / Moti Doongri Rd, opening eastward into Agra Road / `c15_16` car showrooms, fitness gyms, coaching strips, and the first drain-side linear park verge.
- **Mid-south & south rows (`c14_17`–`c16_18`):** Full post-1990s middle-class Jaipur fabric along Moti Doongri Road, Adarsh Nagar / Janata Colony, Raja Park, **Bhag Singh Rd**, and **Mandir Marg** — 20-paint-scheme builder flats, plotted homes with iron gates and asbestos car porches, coaching-hub cross-streets with visible study desks and student scooter piles, departmental/bakery shop interiors, water-cooler stands, overhead kite snags, and Kohinoor/Anandpuri linear park edges.

## 2. Architecture & Workflow

- Decomposed Z24 into **6 two-chunk neighborhood clusters** built by dedicated Street Builder subagents (`c14_15`+`c14_16`, `c15_15`+`c15_16`, `c16_15`+`c16_16`, `c14_17`+`c14_18`, `c15_17`+`c15_18`, `c16_17`+`c16_18`).
- Every chunk laid its **road skeleton first** (`roads.seg.*`, `roads.footpath.*`, `roads.surf.*`, `roads.kerb.*`, `roads.mark.*`) along real `rd` centerlines to 100% G4 coverage with zero AABB overlap and border endpoints within 2 m of neighbor borders.
- **Hero landmarks** were hand-composed with full interiors visible through doorways/arches:
  - **Shri Kali Mata Mandir (`c14_16`, 28 pieces):** 5-tier stacked sanctum (`jagati.plinth.a` → `mandapa.pillars4.a` → `dome.ribbed.a` → `amalaka.kalash.a` → `finial.trishul.a`), `garbhagriha.door.b`, `bell.frame.a`, `dhwaja.stambha.a`, `deep.stambh.a`, open-arch darshan interior (`decor.mandir.haveli_grand_hero`, five-tier brass diya, puja chowki, aarti thali, painted pata seats), marigold garland cart, and Makrana-marble pyau.
  - **Behlol Khan Masjid (`c15_15`, 36 pieces):** Makrana-white `arch.triple.a` iwan, elevated `dome.onion.a` + twin `dome.small.a` cupolas with `finial.crescent.a`, two 5-tier corner minarets, arched/wide jali screens, courtyard `hauz.tank.a` ablution pool, Jaipur-pink `pishtaq.portal.a` with `guldasta.a` pinnacles, and visible interior `mihrab.niche.a` prayer hall.
- **Catalog-first:** All 19,168 placements use verified recipes from the 5,889-object shared catalog (`public/assets/objects/index.json`); no custom `handmade_z24` recipes were required.
- All placements obey strict interior containment (`[x0+0.6, x1-0.6] × [z0+0.6, z1-0.6]`) so cross-chunk borders have zero AABB collisions, exact `heightmap.bin` ground snapping, and `dossier.md` was assembled from 12 unique non-templated chunk sections.

## 3. Placement Counts

### By Chunk
| Chunk | Neighborhood Focus | Placements | G2 Buildings | G4 Roads | Demolitions |
|---|---|---:|---:|---:|---:|
| `c14_15` | Sanjay Bazaar, Dhada Mkt, MI Rd, MSB/KGB Ka Rasta | 2,261 | 850/850 (100.0%) | 475/475 (100%) | 0 |
| `c14_16` | **Shri Kali Mata Mandir**, MI Rd / Moti Doongri Rd | 1,937 | 790/790 (100.0%) | 357/357 (100%) | 0 |
| `c14_17` | Moti Doongri Rd Coaching Spine & Builder Flats | 1,632 | 476/477 (99.8%) | 488/488 (100%) | 1 (`b345`) |
| `c14_18` | Moti Doongri Rd South, Anand Puri Plotted Homes | 1,610 | 373/373 (100.0%) | 483/483 (100%) | 0 |
| `c15_15` | **Behlol Khan Masjid**, Ghat Darwaja Bazaar, Agra Rd | 1,661 | 694/698 (99.4%) | 539/539 (100%) | 4 (`b398,b401,b414,b605`) |
| `c15_16` | Car Showrooms, Gyms, Coaching Strips & Linear Park | 1,060 | 198/198 (100.0%) | 310/310 (100%) | 0 |
| `c15_17` | Adarsh Nagar / Janata Colony 20-Palette Flats & Homes | 1,723 | 593/594 (99.8%) | 541/541 (100%) | 1 (`b569`) |
| `c15_18` | Coaching-Hub Cross-Street & South Spine (`z30` border) | 1,419 | 420/421 (99.8%) | 469/469 (100%) | 1 (`b151`) |
| `c16_15` | Agra Rd East Mouth & Rasta Balaji Ki Kothi Mohalla | 1,595 | 877/877 (100.0%) | 484/484 (100%) | 0 |
| `c16_16` | Agra Rd Auto Dealers, Workshops & Plotted Lanes | 1,342 | 514/516 (99.6%) | 594/594 (100%) | 2 (`b363,b490`) |
| `c16_17` | Raja Park Plotted Bungalows, Car Porches & Market Lane | 1,553 | 526/529 (99.4%) | 512/512 (100%) | 3 (`b126,b140,b167`) |
| `c16_18` | **Bhag Singh Rd**, **Mandir Marg** & Kohinoor Park Edge | 1,375 | 398/399 (99.7%) | 511/511 (100%) | 1 (`b226`) |
| **Total** | **12 chunks** | **19,168** | **6,709/6,722 (99.81%)** | **5,567/5,567 (100%)** | **13** |

### By Catalog Category & Provenance
- **By provenance:** `building` (`b<i>`): 12,087 · `road` (`rd<i>`): 5,289 · `new` (hero pieces, interiors, linear parks, props): 967 · `streetlight` (`sl<i>`): 665 · `tree` (`tr<i>`): 160
- **By category:** `walls_gates` (10,274), `roads` (4,922), `vehicles` (694), `lights` (642), `market` (466), `vegetation` (399), `signage` (372), `furniture` (315), `rooftop` (228), `street` (222), `micro_details` (109), `decor` (106), `glass` (94), `power_infra` (82), `windows` (79), `soft_cloth` (64), `heritage` (50), `doors` (34), `samples` (16).

## 4. Gate Output

```text
python3 tools/part2/qa_zones.py --zone z24
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        13
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
19168 placements — PASS (0 errors), 13 warning(s)
```

`npm run build` (Next.js 16.5.1 Turbopack, TypeScript check, static page generation) exited **0**.

## 5. Visual QA Captures (`research/qa/part2-z24/`)

14 WebGL `/objectlab` screenshots (`1280×720`, LOD0, SwiftShader ANGLE) covering **day / golden / night** across 2 hero chunks (`c14_16`, `c15_15`) and 2 regular chunks (`c14_17`, `c16_18`), plus 2 bonus golden-hour shots, indexed in `research/qa/part2-z24/capture-stats.json`:
- `01-c14_16-kali-mandir-dome-day.png`, `02-c14_16-kali-mandir-dome-golden.png`, `03-c14_16-kali-mandir-dome-night.png`
- `04-c15_15-behlol-masjid-iwan-day.png`, `05-c15_15-behlol-masjid-iwan-golden.png`, `06-c15_15-behlol-masjid-iwan-night.png`
- `07-c14_17-coaching-flex-day.png`, `08-c14_17-coaching-flex-golden.png`, `09-c14_17-coaching-flex-night.png`
- `10-c16_18-showroom-hatch-day.png`, `11-c16_18-showroom-hatch-golden.png`, `12-c16_18-showroom-hatch-night.png`
- `13-c15_15-behlol-masjid-dome-golden.png`, `14-c15_18-coaching-scooter-golden.png`

## 6. Border Stitching & Neighbor Coordination

- **North border (`Z=2000` → `z21`, `z22`, `z23`):** All road centerlines across `c14_15`, `c15_15`, `c16_15` (Dhada Market, MSB/KGB Ka Rasta, Ghat Darwaja Bazaar Rd, Agra Rd) terminate within `0.9–1.6 m` of `Z=2000`.
- **West border (`X=1600` → `z22`, `z23`, `z30`):** MI Road (`c14_15`/`c14_16`) and Moti Doongri side-lanes (`c14_17`/`c14_18`) terminate within `0.9–1.6 m` of `X=1600`. Sanganeri Gate sits just west of `c14_15`/`c14_16` (`X=1496.1`); `c14_16` keeps the Shri Kali Mata Mandir approach clear along the western apron.
- **East border (`X=2800` → `z25`):** Agra Road (`c16_15`/`c16_16`), Raja Park lanes (`c16_17`), and Mandir Marg (`c16_18`) stitch within `0.9–1.5 m` of `X=2800`. **Coordination note for `z25`:** `Kohinoor Park` sits right at `X=2800.7, Z=3478.4` — `c16_18` places a 20-piece western linear promenade inside `X ≤ 2799.4` so `z25` can continue the park lawn cleanly across `X=2800`.
- **South border (`Z=3600` → `z30`):** Moti Doongri Rd (`c14_18`), all 7 `c15_18` residential/collector spines, and Bhag Singh Rd (`c16_18`) stitch within `0.4–1.6 m` of `Z=3600`. `Anandpuri Park` (`X=1917.8, Z=3721.3`) sits just south in `z30`; `c14_18` transitions into a green linear park verge approaching it.

## 7. Honest Notes & Leftover Weaknesses

1. **Geographic label vs. OSM coordinates:** The work order titles `z24` "Malviya Nagar North & Gopalpura", whereas the real Overture geometry of chunks `c14_15`–`c16_18` covers Sanganeri Gate / Ghat Gate / Agra Road / Moti Doongri Road / Adarsh Nagar / Bhag Singh Rd / Mandir Marg. Rather than ignoring either, we anchored every street name and landmark in the real chunk data while faithfully delivering the post-1990s middle-class builder-flat, coaching-hub, showroom/gym, and linear-park fabric across `c14_16`–`c16_18`.
2. **13 G2 demolition warnings:** All 13 omitted procedural footprints (`0.19%` of 6,722) are narrow road-encroaching slivers whose centroids sit inside or right on road carriageways (`rd` decks); clearing them prevents buildings from protruding into traffic lanes, and every single ID is individually justified in `dossier.md`.
3. **Tree replacement ratio (`160 / 222` `tr` spots + `239` added linear-park/planter vegetation items):** 62 procedural `tr` dots fell directly inside road carriageways or tight building envelopes where full neem/amaltas canopies (`5.7 m`–`6.7 m` diameter) would violate G3a AABB overlap; we compensated by adding 239 zero-overlap saplings, planters, trellises, and tulsi stands along park verges and plotted yards.
4. **ObjectLab vs. full in-game flythrough shots:** Because `public/world/part2/zones.json` is intentionally NOT modified by zone agents (generated at merge per SPEC §5/§9), our 14 headless WebGL captures validate key hero/regular Z24 assets in `/objectlab` under day/golden/night lighting rather than full live chunk streaming.
