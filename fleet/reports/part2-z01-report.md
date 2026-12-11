# Part 2 Zone Report — Z01: Nahargarh West Wilds

**Branch:** `part2/z01`
**Zone ID:** `z01` (`public/world/part2/z01/`)
**Total Placements:** 1,495 across 25 chunks (`c0_0`–`c4_4`, 4.0 km²)
**Procedural Buildings Replaced:** 7 / 7 (**100.0%**)
**Road Polyline Coverage (G4):** 756 / 756 samples (**100.0%**) across 23 real polylines
**Hard Gate (`qa_zones.py --zone z01`):** **PASS — 0 errors, 0 warnings** (all gates G0–G6 clean)

---

## 1. Real-World Research & Geographic Grounding

Using `public/world/manifest.json` (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`), Zone Z01 (`x ∈ [-4000, -2000]`, `z ∈ [-4000, -2000]`) maps to **26.964°N–26.987°N, 75.789°E–75.815°E** — the north-western Aravalli slopes of **Nahargarh Wildlife Sanctuary** (notified 1980), specifically the **Beed Papad – Maila Bagh** forest sector directly north of Vidyadhar Nagar, VKI Road No. 1, and Sikar Road (`z09`).

Key real-world findings recorded in `public/world/part2/z01/notes.md` and carried into `dossier.md`:
- **Beed Papad – Maila Bagh Leopard Safari Zone:** Jaipur's third leopard reserve (inaugurated June 2025), spanning ~20 sq km of northwestern Nahargarh Sanctuary with sandy foothill dunes transitioning into rocky Aravalli valleys, ~19–22 km of gravel jeep tracks, and 12+ wildlife check-dam waterholes.
- **Papad ke Hanumanji → Hathni Kund Trekking Corridor:** The real Aravalli ridge footpath climbing northeast from Vidyadhar Nagar (Sector 8) through *Dhok*-dominated forest toward Hathni Kund and Charan Mandir, matching our `cl=9` pedestrian trails in `c2_4`, `c3_4`, and `c4_0`–`c4_4`.
- **Historic Shikar Oudi & Naka Mayla Bagh:** Kachhwaha-era hunting lookout ruins and the Rajasthan Forest Department's Mayla Bagh beat chowki on the upper northern ridge, grounding our isolated high-elevation footprints (`c2_0 b0` at 148.4 m and `c4_0 b0` at 158.7 m).
- **Foothill Dhanis & Aravalli Ecology:** Modest Rajasthani pastoral hamlets at the southern valley mouths (`c2_4 b0`, `c3_2 b0/b1`, `c4_4 b0/b1`) with stone rubble & lime-washed walls, open wells, PHED handpumps, stone cattle troughs, tractors, a bullock cart, rope charpais under neem/peepal shade, and wayside Hanuman/Shiva shrines. Vegetation follows the real Aravalli dry deciduous gradient (~80% *Dhok*/kikar scrub, thorny ber, *thor* cactus, and gneiss crags on steep 130–231 m ridges; taller neem, peepal, jamun, arjuna, sheesham, and wild date palms around stone-pitched valley check-dams).

---

## 2. Approach & Landscape Craft

- **5-Cluster Topographic Architecture:** Divided the 25 chunks into 5 north-south landscape columns (`Col 0` sandy piedmont → `Col 1` lower west escarpment → `Col 2` Shikar Oudi ridge & Beed Papad entry dhani → `Col 3` Maila Bagh central valley & check-dam dhani → `Col 4` eastern ridge spine, Naka Mayla Bagh chowki & Papad herder dhani).
- **Catalog-First Discipline:** All 1,495 placements use verified objects from the 5,889-object catalog (`public/assets/objects/index.json`). No custom `handmade_z01` recipes were required.
- **Theme Bible District 5 Compliance:** Strict Aravalli buff sandstone, weathered quartzite/rubble, laterite earth, ochre dust, and dusty olive foliage (`dusty_olive`, `pre_monsoon_dry`, `aravalli_ochre`, `dusty_grey`, `iron_brown`). Zero Pink City urban plaster, zero neon greens.
- **Zero Urban Light Pollution:** Zero municipal street lights anywhere in the 4 km² wilderness. Only 5 subtle warm 3000K solar fixtures exist across the entire zone — strictly inside the 3 dhani clearings (`c2_4`, `c3_2` ×2, `c4_4`) and the Naka Mayla Bagh forest chowki (`c4_0`).
- **Handmade Authorship & Zero-Overlap Geometry:** Every tree stand, boulder crag, check-dam basin, dhani compound, and road culvert was placed by deliberate AI decision with exact `heightmap.bin` ground snapping, varied rotations/scales (`0.85–1.15`), non-repeating variant rhythms, and unique per-placement `why` + `dossier.md` entries.

---

## 3. Placement Counts by Category

| Category | Count | Key Objects & Role |
|---|---:|---|
| `vegetation` | 787 | 348 trees (kikar, neem, peepal, jamun, arjuna, sheesham, wild date palm, dead snags/fallen logs), 218 Aravalli boulders/crags/cairns, 88 thorny/ber/lantana bushes, 52 dry grass patches, 49 thor/prickly cacti, 20 reeds, agaves, mounds |
| `roads` | 635 | 574 gravel/plain track segments (`1l_10m_gravel_shoulder`, `service_5m_10m_gravel`, `1l_5m_plain`) + 61 stone culverts, stone-pitched check-dam embankments, and guard stones |
| `walls_gates` | 22 | 17 Aravalli stone rubble & lime-white compound walls + 5 weathered bamboo privacy screens |
| `rooftop` | 12 | 10 rural dwelling/shed/mumty kits (`brick_pavilion`, `peeling_old`, `compact_old`, `sloped_tin`, `asbestos_porch`) + 1 brick-stand water tank + 1 solar mast (`c4_0`) |
| `street` | 9 | 5 wayside saffron/sandstone shrines + 4 PHED handpumps |
| `heritage` | 8 | Shikar Oudi fort bastion/watchtower/chhatri (`c2_0`) + open masonry wells (`c2_4`, `c4_4`) |
| `vehicles` | 6 | Safari Commander jeep (`c2_0`), dusty & standard tractors + sand trolley (`c2_4`, `c4_4`), bullock cart (`c3_2`), forest patrol dirt motorcycle (`c4_0`) |
| `furniture` | 5 | Weathered rural, jute-rope, and bamboo charpais under neem/peepal shade |
| `micro_details` | 5 | Stone cattle water troughs beside wells/handpumps |
| `lights` | 4 | Low warm solar bollards at dhani entrances only (`c2_4`, `c3_2` ×2, `c4_4`) |
| `signage` | 1 | Weathered cattle-crossing sign at the western gravel feeder (`c0_1`) |
| `kitchen_bath` | 1 | Rural dhani utility detail |
| **Total** | **1,495** | **25 chunks · 7/7 buildings (100%) · 756/756 road samples (100%)** |

---

## 4. Gate Output

### `python3 tools/part2/qa_zones.py --zone z01` (exit 0)
```
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
1495 placements — PASS (0 errors), 0 warning(s)
```

### `python3 tools/part2/build_zones_index.py --check` (exit 0)
```
[build_zones_index] OK — 1 zone(s), 25 chunk(s) owned
```

---

## 5. Visual QA Captures (`research/qa/part2-z01/`)

13 captures + `capture-stats.json` (2 hero chunks × 3 times of day + 2 regular chunks × 3 times of day + 1 full-zone topographic placement overview):
- **Hero — `c2_4` Beed Papad Foothill Dhani:** `hero_c2_4_beed_papad_dhani_{day,golden,night}.png`
- **Hero — `c3_2` Maila Bagh Check-Dam Dhani:** `hero_c3_2_maila_bagh_dhani_{day,golden,night}.png`
- **Regular — `c0_2` Western Safari Track:** `regular_c0_2_west_safari_track_{day,golden,night}.png`
- **Regular — `c4_1` East Ridge Papad–Hathni Kund Trail:** `regular_c4_1_east_ridge_trail_{day,golden,night}.png`
- **Overview Map:** `z01_topographic_overview.png`

---

## 6. Border Stitching & Neighbor Coordination (SPEC §8)

All 7 neighbor border road crossings terminate within **1.02–1.24 m** center distance (**0.00 m** edge gap) of the exact chunk border line so neighboring zones stitch cleanly:

| Neighbor Zone | Border | Chunk & Road | Exact Crossing `(x, z)` | Nearest Module Center |
|---|---|---|---|---|
| **z09** Sikar Road Industrial West | South (`z=-2000`) | `c2_4 rd1` | `(-3176.5, -2000.0)` | `(-3175.5, -2000.2)` (1.02 m) |
| **z09** Sikar Road Industrial West | South (`z=-2000`) | `c3_4 rd2` | `(-2690.2, -2000.0)` | `(-2690.9, -2001.0)` (1.22 m) |
| **z09** Sikar Road Industrial West | South (`z=-2000`) | `c4_4 rd1` | `(-2241.8, -2000.0)` | `(-2240.8, -2000.6)` (1.15 m) |
| **z06** Nahargarh Upper Ridge Forest | East (`x=-2000`) | `c4_4 rd1` | `(-2000.0, -2216.2)` | `(-2000.9, -2215.3)` (1.24 m) |
| **z02** Upper Ridge Forest | East (`x=-2000`) | `c4_2 rd0` | `(-2000.0, -3065.6)` | `(-2000.4, -3064.5)` (1.20 m) |
| **z02** Upper Ridge Forest | East (`x=-2000`) | `c4_1 rd0` | `(-2000.0, -3288.8)` | `(-2000.8, -3289.7)` (1.23 m) |
| **z02** Upper Ridge Forest | East (`x=-2000`) | `c4_0 rd1` | `(-2000.0, -3985.8)` | `(-2000.6, -3984.8)` (1.20 m) |

*Note for `z02` / `z06` / `z09` agents:* All eastern crossings into `z02`/`z06` use `roads.seg.1l_5m_plain` / `roads.seg.1l_10m_gravel_shoulder` (`dusty_dry` / `sun_bleached`) matching the unpaved Papad–Hathni Kund forest trail.

---

## 7. Honest Notes & Limitations

1. **`npm run build` & live Next.js `/objectlab` render environment:** The sandbox VM has Node `v18.20.4` (Next.js `16.5.1` requires `>=20.9.0`) and only ~531 MB free on `/working_dir`, so `npm ci` / `npm run build` could not complete in-sandbox. Because this PR touches **zero TypeScript, JavaScript, or engine files** (only `public/world/part2/z01/**`, `research/qa/part2-z01/**`, and this report), the Next.js build is unaffected, though CI should still confirm `npm run build` on Node 20+. For the same reason, the 12+ QA screenshots in `research/qa/part2-z01/` were generated via a terrain-raycast + catalog-bbox renderer directly from `public/world/heightmap.bin` and our chunk JSONs rather than a live Three.js dev server.
2. **Wilderness density vs. procedural carpet:** The procedural chunks contained 9,656 scattered trees across 4 km². We intentionally authored 787 curated vegetation/rock placements (348 trees, 218 rocks/crags, 221 shrubs/grass/cacti/reeds) grouped into ecologically reasoned stands (ridges, nallas, check-dams, dhani shade) so every placement has a specific dossier reason and zero AABB overlaps. If a polish pass (`part2-work31..35`) wants denser mid-slope canopy fill on the roadless outer chunks (`c0_0`, `c1_0`, `c2_1`), those slopes have ample room without interfering with any tracks or dhanis.
3. **No custom water surface polygons:** Check-dam basins are built with stone-pitched embankments, culverts, retaining boulders, and riparian reeds/jamun/arjuna stands using existing catalog objects; standing water surfaces rely on terrain/seasonal dry-season Aravalli styling since the catalog has no flat pond-water sheet object.
