# Part 2 Zone Report — Z01: Nahargarh West Wilds

**Branch:** `part2/z01`
**Zone ID:** `z01` (`public/world/part2/z01/`)
**Total Placements:** **5,752** across 25 chunks (`c0_0`–`c4_4`, 4.0 km²; ~200–286 placements/chunk)
**Procedural Buildings Replaced:** 7 / 7 (**100.0%**) — expanded into multi-structure compounds, heritage ruins, and lived-in interiors
**Road Polyline Coverage (G4):** 756 / 756 samples (**100.0%**) across 23 real polylines
**Hard Gate (`qa_zones.py --zone z01`):** **PASS — 0 errors, 0 warnings** (all gates G0–G6 clean)

---

## 1. Real-World Research & Geographic Grounding

Using `public/world/manifest.json` (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`), Zone Z01 (`x ∈ [-4000, -2000]`, `z ∈ [-4000, -2000]`) maps to **26.964°N–26.987°N, 75.789°E–75.815°E** — the north-western Aravalli slopes of **Nahargarh Wildlife Sanctuary** (notified 1980), specifically the **Beed Papad – Maila Bagh** forest sector directly north of Vidyadhar Nagar, VKI Road No. 1, and Sikar Road (`z09`).

Key real-world findings recorded in `public/world/part2/z01/notes.md` and carried into `dossier.md`:
- **Beed Papad – Maila Bagh Leopard Safari Zone:** Jaipur's third leopard reserve (inaugurated June 2025), spanning ~20 sq km of northwestern Nahargarh Sanctuary with sandy foothill dunes transitioning into rocky Aravalli valleys, ~19–22 km of gravel jeep tracks, and 12+ wildlife check-dam waterholes.
- **Papad ke Hanumanji → Hathni Kund Trekking Corridor:** The real Aravalli ridge footpath climbing northeast from Vidyadhar Nagar (Sector 8) through *Dhok*-dominated forest toward Hathni Kund and Charan Mandir, matching our `cl=9` pedestrian trails in `c2_4`, `c3_4`, and `c4_0`–`c4_4`.
- **Historic Shikar Oudi & Naka Mayla Bagh:** Kachhwaha-era hunting lookout ruins and the Rajasthan Forest Department's Mayla Bagh beat chowki on the upper northern ridge, grounding our isolated high-elevation footprints (`c2_0 b0` at 148.4 m and `c4_0 b0` at 158.7 m).
- **Foothill Dhanis & Aravalli Ecology:** Modest Rajasthani pastoral hamlets at the southern valley mouths (`c2_4 b0`, `c3_2 b0/b1`, `c4_4 b0/b1`) with stone rubble & lime-washed walls, open wells, PHED handpumps, stone cattle troughs, tractors, a bullock cart, a camel cart, rope charpais under neem/peepal shade, and wayside Hanuman/Shiva shrines.

---

## 2. Approach & GTA-6 Quality Architecture

- **4-Layer Aravalli Wilderness Craft (4,854 vegetation & geological placements):** Every 400 m × 400 m chunk is built from ecologically reasoned micro-zones rather than uniform scatter:
  1. **Canopy (1,614 trees):** Elevation- and moisture-driven stands mixing *kikar* (`crooked`, `dry_scrub`, `mature_wide`, `roadside_low`, `umbrella`, `sapling`), *neem* (`dry_sparse`, `gnarled`, `mature`, `old_spreading`, `young`, `sapling`), *peepal* (`sacred_hero`, `mature`, `winter_sparse`, `young`), *jamun*, *arjuna*, *sheesham*, wild *khajoor* date palms, plus skeletal dead snags, stumps, and fallen logs.
  2. **Understory (1,170 shrubs, cacti, reeds, agaves):** Thorny *ber*, *lantana*, dry winter scrub, *thor* (*Euphorbia*) cactus thickets, desert agaves, and riparian *sarkanda* / river reeds around check-dam basins.
  3. **Ground Cover & Micro-Earth (869 grasses, leaf litter, mounds, pebbles):** Dry savanna grass tufts, neem/peepal leaf-litter drifts, swept courtyard earth mats, sandy dune mounds, wet pugmark-strewn silt around waterholes, and loose scree pebbles.
  4. **Geology & Check-Dams (1,143 boulders/crags/cairns + stone-pitched check-dams):** Multi-boulder Aravalli gneiss & quartzite crag buttresses on the 140–231 m ridges, stone-pitched check-dam tanks (`embankment_stone_pitching_5m`, `culvert_box_mouth`, `ghat.steps.a`, mossy boulders) in `c0_2`, `c0_4`, `c1_3`, `c2_3`, `c3_2`, `c3_3`, and `c4_3`.
- **Hero Heritage & 4-Dwelling Dhani Compounds with Interiors:**
  - `c2_0 b0` **Shikar Oudi Royal Hunting Lodge & Watchtower:** Fort bastion, open *baradari* pavilion with visible interior (`coffee_trunk_sandook`, `verandah_teak_back` bench, carved stools, diya niche), watchtower, sandstone ashlar & rubble perimeter walls, entry gate, ghat steps, covered cistern well, and parked olive Commander safari jeep.
  - `c2_4 b0` **Beed Papad Foothill Dhani:** 4-structure rural hamlet with lime-white & stone-rubble courtyard, kitchen/porch shelters, bamboo screens, wood double gate, full verandah/interior furniture (charpais, dhaba bench, jute poufs, chulha kitchen wall, clothesline, tulsi planter), open well, handpump, cattle trough, dusty tractor + empty trolley, Splendor bike, and wayside Hanuman shrine.
  - `c3_2 b0, b1` **Maila Bagh Valley Check-Dam Dhani:** Twin non-identical homesteads + outbuildings flanking the grand Maila Bagh check-dam tank, full interiors (charpais, chulha wall, trunk table, drying charpai, tulsi), bullock cart, bicycle, handpump, cattle trough, and Shiva shrine.
  - `c4_0 b0` **Naka Mayla Bagh Forest Beat Chowki:** Sloped-tin ranger post + porch, quartzite perimeter walls, sliding green check-post gate, brick water-tank stand, off-grid solar flood mast, ranger desk/folding charpai/steel stool, patrol dirt motorcycle, and Forest Dept Gypsy.
  - `c4_4 b0, b1` **Papad Foothill Herder Dhani:** Twin lime-washed & buff-stone homesteads + kitchen/porch shelters, full courtyard interiors, open well, terracotta handpump, cattle trough, Swaraj tractor + sand trolley, authentic Rajasthani camel cart, and Papad–Hathni Kund trailhead shrine with *dhwaja* flagstaff.
- **Zero Urban Light Pollution:** Zero municipal street lights anywhere in the 4 km² wilderness. Only 7 low warm 3000K solar fixtures exist across the entire zone — strictly at the 3 dhani entrances and Naka Mayla Bagh chowki.

---

## 3. Placement Counts by Category

| Category | Count | Key Objects & Role |
|---|---:|---|
| `vegetation` | 4,854 | 1,614 trees · 1,143 boulders/crags/cairns · 653 bushes · 426 grasses · 301 cacti · 222 leaf-litter mats · 162 sand/silt mounds · 159 reeds · 59 pebbles · 57 agaves · 24 weeds · 34 tulsi/other |
| `roads` | 662 | 574 gravel/plain track segments (`1l_10m_gravel_shoulder`, `service_5m_10m_gravel`, `1l_5m_plain`) + 86 stone culverts, check-dam stone pitching, and guard stones |
| `walls_gates` | 68 | 54 stone rubble, lime-white, sandstone ashlar & brick walls + bamboo privacy screens & gates |
| `rooftop` | 50 | 23 rural dwelling/shed/mumty kits (`brick_pavilion`, `peeling_old`, `compact_old`, `sloped_tin`, `asbestos_porch`, `kitchen_shelter`) + water tanks, clotheslines, buckets, solar mast |
| `furniture` | 46 | 15 charpais (`rural_weathered`, `khaat_jute_rope`, `bamboo_rope_summer`, `iron_folding_niwar`), 17 stools, dhaba/verandah benches, trunk tables |
| `heritage` | 31 | Shikar Oudi baradari/bastion/watchtower/gate, open & covered wells, ghat steps, temple shrines, bell frame, *dhwaja* stambha |
| `vehicles` | 12 | Safari Commander jeep, Forest Dept Gypsy, dusty/standard tractors + trolleys, bullock cart, camel cart, patrol dirt bike, Splendor, bicycles |
| `street` | 11 | Wayside saffron/sandstone shrines + PHED handpumps |
| `micro_details` | 10 | Stone cattle troughs + `chulha_kitchen_wall` bundles |
| `lights` | 6 | Low warm 3000K solar bollards strictly at dhani gates (`c2_4`, `c3_2`, `c4_4`) |
| `signage` | 1 | Weathered cattle-crossing sign at the western gravel feeder (`c0_1`) |
| `kitchen_bath` | 1 | Rural dhani utility detail |
| **Total** | **5,752** | **25 chunks · 7/7 buildings (100%) · 756/756 road samples (100%)** |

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
5752 placements — PASS (0 errors), 0 warning(s)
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

---

## 7. Honest Notes & Limitations

1. **`npm run build` & live Next.js `/objectlab` render environment:** The sandbox VM runs Node `v18.20.4` (Next.js `16.5.1` requires `>=20.9.0`) with ~531 MB free on `/working_dir`, so `npm ci` / `npm run build` could not run in-sandbox. Zero TypeScript, JavaScript, or engine files were touched, and QA screenshots in `research/qa/part2-z01/` were rendered via our terrain-raycast + catalog-bbox renderer directly from `heightmap.bin` and the chunk JSONs.
2. **No custom water surface polygons:** Check-dam basins use stone-pitched embankments, culverts, ghat steps, wet silt mounds, mossy boulders, and riparian reeds from the existing catalog; standing water surfaces rely on terrain styling since the catalog has no flat pond-water sheet object.
