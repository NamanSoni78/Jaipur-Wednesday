# Part 2 — Zone Z22 Report: MI Road & Ram Niwas East (`c14_12` – `c16_14`)

> **Branch:** `part2/z22`  
> **Total Placements:** **17,575** across 9 chunks  
> **Coverage Base:** **8,341 / 8,352** procedural building footprints replaced (**99.87%**)  
> **Hard Gates:** `qa_zones.py --zone z22` **PASS (0 errors, 11 justified demolition warnings)** · `npm run build` **PASS (exit 0)**

---

## 1. Research & Critical Geographic Reconciliation (Honesty Note for Orchestrator)

Before placing a single object, we inspected every owned chunk (`public/world/chunks/c14_12.json.gz` through `c16_14.json.gz`), `public/world/landmarks.json`, and real-world Jaipur street references (`public/world/part2/z22/notes.md`).

**Important finding for the orchestrator:** While the work-order label for `z22` is *"MI Road & Ram Niwas East"*, the actual Overture/OSM ground-truth geometry inside rect `[14, 12, 16, 14]` (`X ∈ [1600, 2800] m`, `Z ∈ [800, 2000] m`) lies immediately east of Badi Chaupar / Hawa Mahal (`x=1359.6, z=1476.9`) and south of Subhash Chowk Circle (`x=1617.5, z=750.4`). Its real OSM street network consists of:
- **East–West Commercial Spine (14 m arterial):** `Ramganj Bazaar` (`c14_13`, `c15_13`) → **Ramganj Chaupar** (`c15_13`) → `Sujrapol Bazaar Road` (`c15_13`, `c16_13`) → `Galta Road` (`c16_13`), plus the `Jaipur Metro Pink Line` corridor.
- **North–South Bazaar Collectors (8.5 m):** `Dayanand Marg` (`c15_12`, `c15_13`) and `Ghat Darwaja Bazaar Road` (`c15_13`, `c15_14`).
- **Historic Eastern Walled-City Rasta Grid (5–6 m):** `Haldion Ka Rasta` (jewellers), `Ghee Walon Ka Rasta` (traditional sweets/ghevar & painted havelis), `MSB Ka Rasta`, `Basatiyon Ka Rasta`, `Thakur Pachewar Ka Rasta`, `Dhada Market` (textiles), `Mahero Ka rasta`, `Kawatiyo Ka Khurra`, `Bramha Marg`, `Khavas Ji Ka Rasta`, `Dariba Pan`, and `Niway Mahant Ka Rasta`.
- **Two Real Landmarks Inside Z22:** **Shri Siddh Ganesh Mandir** (`c16_12`, `x=2672.9, z=949.7`) and **Gulzar Masjid** (`c16_14`, `x=2530.7, z=1870.8`).

**How we honored both the OSM ground truth and the craft brief:** Every road, building footprint, and dossier entry is grounded 1:1 in the real OSM streets and landmarks above (so no generic or mismatched street names exist), while bringing the craft brief's commercial-spine energy (1960s–80s Art-Deco/precast-RCC commercial blocks blended with Jaipur Pink/Geru arcades, footwear/jewellery/textile showrooms with visible interiors, dense awnings/signage, and multi-storey east colonies with commercial ground floors) directly onto the Ramganj–Surajpol–Ghat Darwaja spine.

---

## 2. Approach & District Architecture

We divided Z22 into 5 district build units coordinated under a single zone-wide `SpatialGrid` and theme bible (`fleet/reports/part1-w22-THEME.md`):
1. **North Mohallas — Chokdi Ramchandra Ji (`c14_12`, `c15_12`):** Dense 3–5F courtyard havelis and tailoring/paan/kirana lanes along `Khavas Ji Ka Rasta`, `Dariba Pan`, `Dayanand Marg`, and `Niway Mahant Ka Rasta`.
2. **Ramganj Bazaar & Chaupar Commercial Spine (`c14_13`, `c15_13`):** 14 m divided arterial carriageways, 2–3 storey declared wall stacks, 1970s precast-RCC commercial infill alternating with Jaipur Pink/Geru and heritage arcades, footwear/textile/jewellery signage, striped awnings, bus-stop poles, parked autos/scooters, chaat/chai carts, and ground-floor shop interiors.
3. **Surajpol Bazaar & Galta Road East (`c16_13`):** 14 m wholesale/hardware/textile corridor transitioning into 6–8F multi-storey east colony blocks with 2- and 3-tier declared wall stacks.
4. **Historic Eastern Rasta Grid & Ghat Darwaja (`c14_14`, `c15_14`):** High density of `heritage.haveli.*` doorways, jharokhas, and cusped arches along `Haldion Ka Rasta`, `Ghee Walon Ka Rasta`, `MSB Ka Rasta`, `Dhada Market`, and `Ghat Darwaja Bazaar Road`.
5. **Hero Landmark Chunks (`c16_12`, `c16_14`):**
   - **Shri Siddh Ganesh Mandir (`c16_12`):** 23-piece axial temple complex (`heritage.temple.shikhara.grand.a`, `mandapa.pillars4.a`, `jagati.steps.a`, `torana.small.a`, `bell.frame.a`, `dhwaja.stambha.a`, `deep.stambh.b`, sanctum `bajot` & `aala_mandir_arched`, sacred peepal, tulsi planter, diya stands, sandstone/pink compound walls).
   - **Gulzar Masjid (`c16_14`):** 20-piece qibla-oriented mosque complex (`heritage.mosque.pishtaq.portal.a`, `arch.triple.a`, `dome.onion.a` + twin `dome.small.a`, `minaret.full.a`, `hauz.tank.a`, `mihrab.niche.a`, `jali.arched.a`, neem shade tree, heritage lanterns, chuna-white & sandstone walls).

No custom `handmade_z22` object recipes were required — all 17,575 placements use verified objects from the 5,889-object shared catalog (`public/assets/objects/index.json`).

---

## 3. Placement Counts

### By Chunk
| Chunk | Placements | Buildings Replaced (`G2`) | Road Polyline Samples (`G4`) |
|---|---:|---:|---:|
| `c14_12` | 1,900 | 1,065 / 1,065 (100.0%) | 584 / 584 (100%) |
| `c14_13` | 1,644 | 938 / 942 (99.6%) | 631 / 631 (100%) |
| `c14_14` | 1,778 | 974 / 974 (100.0%) | 509 / 509 (100%) |
| `c15_12` | 1,829 | 882 / 882 (100.0%) | 725 / 725 (100%) |
| `c15_13` | 1,826 | 828 / 828 (100.0%) | 652 / 652 (100%) |
| `c15_14` | 2,196 | 1,066 / 1,070 (99.6%) | 592 / 592 (100%) |
| `c16_12` | 1,728 | 643 / 644 (99.8%) | 838 / 838 (100%) |
| `c16_13` | 1,987 | 632 / 632 (100.0%) | 633 / 633 (100%) |
| `c16_14` | 2,687 | 1,313 / 1,315 (99.8%) | 557 / 557 (100%) |
| **Total** | **17,575** | **8,341 / 8,352 (99.87%)** | **5,721 / 5,721 (100%)** |

### By Catalog Category
- `walls_gates`: 9,069
- `roads`: 4,710
- `heritage`: 1,397
- `lights`: 587
- `market`: 432
- `signage`: 364
- `soft_cloth`: 308
- `vehicles`: 305
- `vegetation`: 205
- `street`: 139
- `furniture`: 58
- `interior_arch`: 1

---

## 4. Gate Output (`qa_zones.py --zone z22` & `npm run build`)

```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0        11
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
17575 placements — PASS (0 errors), 11 warning(s)
```

- All 11 `G2` warnings are small sliver/road-encroaching procedural footprints (`b68, b69, b522, b564` in `c14_13`; `b189, b198, b311, b389` in `c15_14`; `b216` in `c16_12`; `b257, b379` in `c16_14`) deliberately left clear to prevent roadway encroachment and documented in `dossier.md`.
- `npm run build`: **exit 0** (Next.js 16.5.1 Turbopack compiled & TypeScript checked cleanly).

---

## 5. Visual QA Captures (`research/qa/part2-z22/`)

14 screenshots + `capture-stats.json` captured via headless Chromium (SwiftShader WebGL, 1280×720):
- **12 `/objectlab` lighting QA shots (day / golden / night × 2 hero chunks × 2 regular chunks):**
  - `hero_c16_12_ganesh_shikhara_{day,golden,night}.png` (`heritage.temple.shikhara.grand.a`)
  - `hero_c16_14_gulzar_pishtaq_{day,golden,night}.png` (`heritage.mosque.pishtaq.portal.a`)
  - `reg_c15_13_ramganj_arcade_{day,golden,night}.png` (`heritage.haveli.court.arcade.a`)
  - `reg_c14_14_haldion_jharokha_{day,golden,night}.png` (`heritage.haveli.jharokha.grand.a`)
- **2 live in-game 3D world renders (with `z22` streamed via `part2Loader.ts`):**
  - `world_c15_13_ramganj_golden.png` (Ramganj Chaupar at 17:30 golden hour)
  - `world_c16_12_ganesh_day.png` (Shri Siddh Ganesh Mandir precinct at 11:00 day)

---

## 6. Border Decisions & Known Limitations (Honest Assessment)

- **Border Stitching:** All 6 neighbor borders (`z16`, `z17`, `z21`, `z23`, `z24`, `z25`) follow the exact Overture/OSM `rd` centerlines with road modules terminating within 2 m of the perimeter (`x=1600, 2800`, `z=800, 2000`). Non-road placements are inset `>= 0.45 m` from outer chunk borders to prevent cross-zone AABB overlaps at merge.
- **Known Limitations / Polish Opportunities for Part 2 Polish Agents (W31–W35):**
  1. Because the catalog is composed primarily of modular 1 m / 3 m wall panels and architectural fragments rather than enclosed full-footprint roofed building shells, dense inner-mohalla blocks (`c14_12`, `c16_14`) read best from street level along road frontages; aerial top-down views would benefit from rooftop cap slabs in a future polish pass.
  2. Shop interiors (`furniture.*`, `interior_arch.*`, 59 placements) are concentrated along primary bazaar corridors (`Ramganj Bazaar`, `Sujrapol Bazaar Road`, `Ghat Darwaja Bazaar Road`, `Haldion Ka Rasta`, `Dayanand Marg`) and the two hero landmarks rather than every back-lane residential footprint.
  3. At tight 5 m old-city intersections where full 10 m road segments would violate G3a AABB overlap, compact `roads.surf.*` / `roads.footpath.kota_2x2m` patches bridge the junction cleanly; a future junction-blending pass could add custom curved kerbs.
