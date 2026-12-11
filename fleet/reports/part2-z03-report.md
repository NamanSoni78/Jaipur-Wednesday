# Part 2 — Zone Z03 Report: Jaigarh Fort Crown (`z03`)

- **Zone ID:** `z03` — **Jaigarh Fort Crown**
- **Owned Chunks (12 × 400 m):** `c10_0`, `c10_1`, `c10_2`, `c11_0`, `c11_1`, `c11_2`, `c12_0`, `c12_1`, `c12_2`, `c13_0`, `c13_1`, `c13_2` (world `x ∈ [0, 1600]`, `z ∈ [-4000, -2800]`)
- **Branch:** `part2/z03`
- **Author:** `gemini-4-neon-z03`
- **Total Placements:** **7,799** across **496 unique catalog objects** and **18 categories** (including **1,538 stacked `sits_on` placements**)
- **Hard Gates:** `qa_zones.py --zone z03` → **PASS (0 errors, 0 warnings)** | `npm run build` → **exit 0**

---

## 1. Research Summary (`public/world/part2/z03/notes.md`)

Zone Z03 spans the Cheel ka Teela ("Hill of Eagles") Aravalli ridge descending eastward to the Amer Road / Lake Road (Jal Mahal) corridor. Field and historical research grounded all 12 chunks in real Jaipur architecture, masonry, and street names:

- **Jaigarh Fort Crown (`c11_0`, `c11_1`, `c11_2`, `c12_0`, `c12_1`):** Built in 1726 by Maharaja Sawai Jai Singh II in rubble masonry with lime mortar (*chuna*) and Karauli/Aravalli buff & red sandstone. Key precincts authored: **Jaivana Cannon Plaza** (1720 cast-iron 50-tonne cannon hero GLB `a2_jaivana.glb` at `(535.7, 217.51, -3937.4)` — kept clear with **16.47 m** minimum AABB-edge clearance), **Diya Burj** (three-tier beacon watchtower), **Topkhana** (cannon foundry), **Dungar Darwaza** & **Awani Darwaza** gatehouses, **Subhat Niwas** (pillared durbar hall), **Aram Mandir** (Charbagh courtyard), **Laxmi Vilas / Lalit Mandir**, rainwater *tanka* cisterns, and the *"Killo ka Jaipur"* zigzag ridge ramparts.
- **Western Aravalli Ridge (`c10_0`, `c10_1`, `c10_2`):** Ridge approach road connecting toward Nahargarh (`z06`) and Khazana Valley (`z07`), anchored by the hilltop **Charan Mandir** shrine complex, forest guard post, gorge watch-chhatri, and ridge forest checkpost.
- **Ghati Foot Village & Amer Road Corridor (`c12_2`, `c13_0`, `c13_1`, `c13_2`):** Terraced Rajput foothill fabric of **Devisinghpura** (`c12_2`), the **Amer Road Ghati Toll Naka** checkpost and roadside craft dhabas (`c13_0`), transitioning along real named streets (**`Amer Road`**, **`Lake Road`**, **`Lake Road Jal Mahal , Jaipur`**) into dense Jaipur Pink (`#df8b9b`/`#deb1ab`) and cream *chuna* (`#dfd3bc`) bazaar shop-houses (`c13_1`, `c13_2`).

---

## 2. Approach & Multi-Part Composition

Following `docs/PART2-WORLD-SPEC.md` and `fleet/reports/part1-w22-THEME.md` (District 5 Heritage Stone palette & aging ladder), the zone was authored in 4 coordinated precinct clusters with zero procedural-loop generation:

1. **Multi-Part Architectural Assemblies (1,538 `sits_on` stacks):** Buildings are composed from base sandstone/chuna structures, stacked upper bays/parapets/chhatris/cupolas, street-facing carved doors (`doors.*`), jharokhas/jaali windows (`windows.*`), stone otlas/balconies (`stairs_balconies.*`), and Jaipur rooftop life (Sintex water tanks, DTH dishes, drying charpais, AC units, `rooftop.*`).
2. **Fort Rampart Aging Ladder:** Continuous perimeter ramparts along Cheel ka Teela alternate intact crenellated battlements, weathered/chipped masonry, and breached/collapsed gaps, punctuated by round and square watchtowers.
3. **Hero & Street-Level Interiors:** Walkable/viewable interiors inside **Subhat Niwas** (durbar carpets, diwans, cloister arcades, brass lamps), **Topkhana** (foundry workbenches, furnace/anvil/crate props), **Charan Mandir** (four-tier stacked sandstone temple with torana, bell frame, deepstambh, prasad stall), and **30 open street-level shop alcoves** along `Amer Road` and `Lake Road` pairing **cool 6000K shop tubelights** against **warm 2200K sodium streetlamps**.
4. **Catalog-First Discipline:** 496 existing catalog objects across 18 categories satisfied all architectural and prop requirements; no custom `handmade_z03` recipes were needed.

---

## 3. Placement Counts

### Per-Chunk Breakdown

| Chunk | Precinct | Placements | `sits_on` Stacks | Building Coverage | Road Coverage |
|---|---|---:|---:|---:|---:|
| `c10_0` | North Aravalli Ridge & Gorge Chhatri | 363 | 2 | — (0 base) | 43/43 (100%) |
| `c10_1` | Charan Mandir & Forest Guard Post | 370 | 9 | 2/2 (100.0%) | 77/77 (100%) |
| `c10_2` | South Ridge Checkpost & Descent | 357 | 2 | 1/1 (100.0%) | 74/74 (100%) |
| `c11_0` | Jaivana Plaza, Diya Burj, Topkhana | 412 | 41 | 31/31 (100.0%) | — |
| `c11_1` | Subhat Niwas, Aram Mandir, Laxmi Vilas | 492 | 61 | 53/53 (100.0%) | — |
| `c11_2` | Southern Rampart Spur & Kota Trail | 325 | 20 | 14/14 (100.0%) | 16/16 (100%) |
| `c12_0` | "Killo ka Jaipur" Ramparts & Awani Darwaza | 389 | 41 | 31/31 (100.0%) | — |
| `c12_1` | Eastern Bastion Loop & Fort Approach | 428 | 38 | 35/35 (100.0%) | 29/29 (100%) |
| `c12_2` | Devisinghpura Ghati Foot Village | 951 | 253 | 74/74 (100.0%) | 79/79 (100%) |
| `c13_0` | Amer Road Ghati Toll Naka & Craft Market | 610 | 124 | 42/42 (100.0%) | 87/87 (100%) |
| `c13_1` | Amer Road Heritage Bazaar & Mohallas | 1,105 | 317 | 112/112 (100.0%) | 145/145 (100%) |
| `c13_2` | Amer Road × Lake Road Jal Mahal Gateway | 1,997 | 630 | 202/202 (100.0%) | 406/406 (100%) |
| **Total** | **Zone Z03 — Jaigarh Fort Crown** | **7,799** | **1,538** | **597/597 (100.0%)** | **956/956 (100.0%)** |

### By Category & Provenance (`src`)

| Category | Count | | Category | Count | | Provenance (`src`) | Count |
|---|---:|---|---|---:|---|---|---:|
| `vegetation` | 1,964 | | `signage` | 190 | | `b*` (buildings) | 3,890 |
| `rooftop` | 1,447 | | `doors` | 178 | | `new` (handmade) | 1,579 |
| `heritage` | 999 | | `furniture` | 154 | | `tr*` (trees) | 1,345 |
| `roads` | 899 | | `vehicles` | 138 | | `rd*` (roads) | 857 |
| `walls_gates` | 456 | | `street` | 128 | | `sl*` (streetlights) | 128 |
| `lights` | 385 | | `power_infra` | 90 | | **Total** | **7,799** |
| `stairs_balconies` | 244 | | `decor` | 86 | | | |
| `market` | 205 | | `interior_arch` | 26 | | | |
| `windows` | 200 | | `soft_cloth` | 10 | | | |

---

## 4. Gate Verification Output

### `python3 tools/part2/qa_zones.py --zone z03` (Exit 0)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z03 — Jaigarh Fort Crown
  OK   zone.json — manifest
  OK   c10_0 — 363 placements, no procedural buildings, roads 43/43 (100%)
  OK   c10_1 — 370 placements, coverage 100.0% (2/2), roads 77/77 (100%)
  OK   c10_2 — 357 placements, coverage 100.0% (1/1), roads 74/74 (100%)
  OK   c11_0 — 412 placements, coverage 100.0% (31/31)
  OK   c11_1 — 492 placements, coverage 100.0% (53/53)
  OK   c11_2 — 325 placements, coverage 100.0% (14/14), roads 16/16 (100%)
  OK   c12_0 — 389 placements, coverage 100.0% (31/31)
  OK   c12_1 — 428 placements, coverage 100.0% (35/35), roads 29/29 (100%)
  OK   c12_2 — 951 placements, coverage 100.0% (74/74), roads 79/79 (100%)
  OK   c13_0 — 610 placements, coverage 100.0% (42/42), roads 87/87 (100%)
  OK   c13_1 — 1105 placements, coverage 100.0% (112/112), roads 145/145 (100%)
  OK   c13_2 — 1997 placements, coverage 100.0% (202/202), roads 406/406 (100%)
  OK   dossier.md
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
7799 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build` (Exit 0)
- Next.js 16.5.1 (Turbopack) compiled in `4.6s`, TypeScript passed in `4.7s`, all 5 static routes generated cleanly.

---

## 5. Visual QA Captures (`research/qa/part2-z03/`)

12 live in-engine screenshots (4 vantages × day `10:30` / golden `17:24` / night `21:12`, 1280×720, procedural buildings suppressed `B0` via temporary `build_zones_index.py`, reverted prior to commit) plus `capture-stats.json`:

| File | Chunk | Time | Mean Luma | Sky / City | Visual Check |
|---|---|---|---:|---:|---|
| `hero_c11_0_jaivana_day.png` | `c11_0` | Day | 0.5490 | 0.5769 / 0.5147 | Unobstructed Jaivana GLB plinth, multi-tier sandstone bastions, rooftop chhatris, saffron flags |
| `hero_c11_0_jaivana_golden.png` | `c11_0` | Golden | 0.3270 | 0.3387 / 0.3074 | Warm Karauli/buff sandstone glow across bastions & viewing parapets |
| `hero_c11_0_jaivana_night.png` | `c11_0` | Night | 0.0421 | 0.0243 / 0.0547 | Starry Aravalli ridge sky with warm heritage lanterns |
| `hero_c11_1_subhat_niwas_day.png` | `c11_1` | Day | 0.4263 | 0.5478 / 0.3278 | Symmetrical Subhat Niwas baradari, stacked cloister cupolas, interior diwan, ridge skyline |
| `hero_c11_1_subhat_niwas_golden.png` | `c11_1` | Golden | 0.2795 | 0.3949 / 0.1889 | Long golden shadows across palace courtyard |
| `hero_c11_1_subhat_niwas_night.png` | `c11_1` | Night | 0.0281 | 0.0248 / 0.0308 | Night palace silhouette with warm courtyard accents |
| `reg_c13_0_tollnaka_day.png` | `c13_0` | Day | 0.3778 | 0.5253 / 0.2913 | Toll booth + stacked 1000L tank, sentry box + DTH dish, Jaipur Police barriers, boom gatehouse, IRC sign |
| `reg_c13_0_tollnaka_golden.png` | `c13_0` | Golden | 0.2421 | 0.4044 / 0.1509 | Warm dusk slope along Amer Road ghati ascent |
| `reg_c13_0_tollnaka_night.png` | `c13_0` | Night | 0.0487 | 0.0269 / 0.0608 | Warm sodium streetlamps illuminating toll naka |
| `reg_c13_2_amer_lake_day.png` | `c13_2` | Day | 0.6467 | 0.7037 / 0.5948 | Amer Road / Lake Road junction, zebra aprons, thelas, power poles, heritage lamps, shop props |
| `reg_c13_2_amer_lake_golden.png` | `c13_2` | Golden | 0.3335 | 0.3405 / 0.3174 | Golden hour Lake Road junction |
| `reg_c13_2_amer_lake_night.png` | `c13_2` | Night | 0.0332 | 0.0250 / 0.0393 | Warm 2200K heritage streetlamps & illuminated street beacons under starry sky |

---

## 6. Border Stitching & Coordination Notes

All zone-border road crossings are stitched with `roads.*` aprons within `≤1.50 m` of the border while remaining strictly inside Z03 chunk bounds:

- **North (`z = -4000.0`):** `c10_0 rd0` at `(334.57, -4000.0)` — stitched at `1.34 m`.
- **East → `z04` Amber & Northeast Ridge Wilds (`x = 1600.0`):**
  - `c13_0 rd13` (`Amer Road`, `z = -3880.62`) — stitched at `1.50 m`.
  - `c13_1` (`z = -3578.76, -3542.53, -3342.04`) — stitched at `1.35 m`.
  - `c13_2` (`z = -3131.92`, `Lake Road Jal Mahal , Jaipur` `-3123.02`, `-3115.57`, `Lake Road` `-3106.89`) — stitched at `1.00–1.35 m`.
- **South → `z07` Khazana Valley & `z08` Jal Mahal (`z = -2800.0`):**
  - `c10_2 rd0` (`x = 281.37`) — stitched at `0.02 m`.
  - `c12_2 rd1` (`x = 1091.66`), `rd2` (`x = 1143.44`) — stitched at `1.50 m`.
  - `c13_2` foothill lanes (`x = 1200.56, 1242.78, 1318.56, 1399.36, 1439.65`) and `Amer Road` (`x = 1582.28`, `1595.74`) — stitched at `1.35–1.36 m`.
- **West → `z02` / `z06` (`x = 0.0`):** No road crossings; forest edge tapers naturally into Aravalli scrub.

---

## 7. Edge Decisions & Honest Weaknesses

1. **Steep Ghati Road Segmentation (`c13_0`):** As visible in `reg_c13_0_tollnaka_day.png`, flat catalog road segments (`roads.seg.*`) placed on steep Aravalli hillside grades show slight stair-stepping/gaps between discrete 5 m/10 m tiles where terrain slope exceeds ~10°, because placements only support `rotY` (no pitch/roll in the Part 2 schema).
2. **OSM Centroids Outside Owning Chunk Bounds:** Two procedural footprints had centroids outside their owning chunk (`c11_0 b22` at `z = -3582.03` south of `-3600`, and `c12_0 b29` at `x = 789.07` west of `800`). Both were clamped strictly inside their owning chunks to satisfy G3 bounds while maintaining 100% G2 building coverage.
3. **Eastern Border Sightline (`reg_c13_2_amer_lake`):** The `c13_2` camera facing ESE (`heading=115`) looks out over the `Lake Road` edge toward `z08` (Jal Mahal / Man Sagar Lake), which is currently unpopulated outside Z03's bounds; turning west/northwest from the same point frames the dense 1,997-placement Jaipur Pink bazaar fabric.
4. **Terrain Ground-Texture Blending:** Beneath the dense fort courtyard placements in `c11_1`, the underlying heightmap splat carries dark forest/rock contrast; future `groundOverrides` tuning in a follow-up pass could further brighten courtyard paving under Subhat Niwas and Aram Mandir.
