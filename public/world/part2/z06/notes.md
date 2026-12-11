# Z06 — Nahargarh Upper Ridge Forest: Field Research & Grounding Notes

## 1. Real-World Geographic Identity
- **World bounds:** `x = -2000..0 m`, `z = -2800..-1600 m` (15 chunks: `c5_3` through `c9_5`, 2.4 km²).
- **Real-world coordinates:** `26.9542°N–26.9707°N, 75.8063°E–75.8294°E` (mapped via `manifest.json`: `centerLatLon = [26.94077825, 75.8193355]`, `rotationDeg = 20.9001°`).
- **Real Jaipur district:** **Nahargarh Wildlife Sanctuary** (notified 1980, ~50 km²) — specifically the western catchment forest between the **Charan Mandir / Nahargarh–Jaigarh ridge road** on the east and the **Beed Papad / Vidyadhar Nagar / Kishan Bagh** forest fringe on the west.
- **Vantage from Nahargarh Fort:** Directly visible from Nahargarh Fort's western ramparts looking west and northwest. The forest canopy rhythm must read authentically across three topographic bands: dense valley-nalla groves, contour-hugging mid-slope Dhok woodland, and wind-scoured high quartzite ridge crests with fire-lines.

## 2. Real Trails, Roads & Border Connections
All 7 `rd` polylines in Z06 are `roadClass = pedestrian` (`cl: 9`, width `4.0 m`) forming one continuous historic Aravalli forest trekking corridor — the **Hathni Kund / Vidyadhar Nagar–Charan Mandir Forest Trail**:
- **West border (`z01` Nahargarh West Wilds):** `c5_4 rd0` enters at `(-2000.0, 68.6, -2216.2)` on the flat western valley floor and winds northeast to `(-1600.0, 71.3, -2364.5)`.
- **Central valley corridor (`c6_4 rd0` → `c7_4 rd0`):** Follows the dry seasonal catchment floor at `71–81 m` elevation, crossing dry boulder-strewn nallas (monsoon runoff channels that feed the Hathni Kund drainage).
- **Escarpment climb (`c8_4 rd0` → `c8_5 rd0`):** Turns southeast and climbs steeply out of the valley (`81.3 m → 105.7 m → 141.3 m`) up the rocky hillside below the Ridge Watchtower spur.
- **Upper plateau fork (`c9_5 rd0` & `c9_5 rd1`):** Reaches the upper Nahargarh ridge plateau (`141–179 m`), where `c9_5 rd0` continues south-southeast to `(-75.4, 178.6, -1600.0)` toward **Charan Mandir** (`z11` Kishan Bagh & Brahmapuri West border), while `c9_5 rd1` branches east from `(-305.4, 171.9, -1897.6)` to `(0.0, 173.6, -1910.4)` toward **Khazana Valley** (`z07` border).

## 3. Real Buildings & Landmarks in Z06 (5 Procedural Footprints)
Every procedural building in the chunk data is honored and elevated into a grounded, story-rich Aravalli wilderness structure:
1. **`c5_4 b0`** (`(-1942.2, 70.3, -2122.3)`, `5.5×5.6 m`, 2F, `gable-2f-white`): **Beed Papad West Forest Chowki** — Rajasthan Forest Department beat-guard outpost beside the western trailhead, with dressed sandstone/plaster walls, weathered timber gate, Forest Dept sanctuary noticeboard, parked open patrol jeep (`army_olive`), and water trough/handpump clearing.
2. **`c6_3 b0`** (`(-1432.1, 80.1, -2544.1)`, `13.3×7.1 m`, 2F, `flat-2f-white`): **Hathni Kund Valley Ashram & Dharamshala** — tucked into the sheltered northern nalla basin (inspired by the Hathuneshwar Mahadev / Bhuteshwar Nath valley hermitages), composed of whitewashed/buff sandstone masonry with a stepped stone verandah, sacred Peepal tree, Shiva shrine pavilion, brass temple bell frame, and dry-stone retaining walls.
3. **`c8_3 b0`** (`(-700.6, 123.6, -2556.4)`, `4.7×5.4 m`, 2F, `flat-2f-catchall`): **Northern Ridge Fire-Watch & Sikaar Oudi Outpost** — historic stone hunting-blind / modern forest fire-spotter shelter on the steep north-facing ravine slope, built from Aravalli rubble & buff sandstone with a stone slab parapet and lookout bench.
4. **`c8_5 b0`** (`(-762.5, 201.7, -1679.7)`, `4.8×4.8 m`, `h=7.86 m`, `nm: "Ridge Watchtower"`, `red_sandstone`, crenellated): **Nahargarh West Ridge Watchtower (Hero Landmark)** — authentic Rajput crenellated red-sandstone fortification tower (`heritage.fort.bastion.square.full.a` + `heritage.fort.watchtower.top.a` + flanking merlon ramparts, sentry box, flagpole, and weathered sandstone viewpoint benches) commanding 360° views across the western catchment forest and back toward Nahargarh Fort.
5. **`c9_5 b0`** (`(-341.1, 155.4, -1950.5)`, `4.7×5.0 m`, 2F, `flat-2f-catchall`): **Charan-Approach Forest Rest Hut & Sadhu Clearing** — stone-and-plaster trailside shelter perched just below the `c9_5` trail fork, paired with a small hilltop Shiva/Hanuman shrine, saffron dhwaja flag, rural charpai, and kerosene lantern for trekkers climbing from the valley.

## 4. Aravalli Flora, Topography & Theme Bible Rules
- **Palette (Theme Bible §3, District 5 — Aravalli Forts & Lake):**
  - Primary stone/earth: Aravalli Buff Sandstone (`#c7b08e`), Karauli/Red Sandstone (`#9e4a3d`), Laterite Red Earth (`#a34e35`), Aravalli Dust Ochre (`#cbb596`).
  - Foliage: Dusty semi-arid Neem Canopy Olive (`#4b6339`) — strictly `dusty_olive`, `pre_monsoon_dry`, and occasional `monsoon_deep` in deep sheltered valley nallas. Never neon green.
  - Night accents: Sparse, purposeful warm light only — brass/clay diyas and kerosene lanterns at the Watchtower, shrines, and Forest Chowki (no urban streetlamps in pure wilderness).
- **Ecological Zonation:**
  - **Valley floors & dry seasonal nallas (68–105 m):** Dry boulder washes (`boulder_rounded`, `boulder_sandstone`, `stone_cluster`), denser groves of Neem, Jamun, Sheesham, and sacred Peepal around shrines/kunds, with thorny Ber and dry wild grass along banks.
  - **Mid-slopes (105–165 m):** Climax Aravalli **Dhok** (*Anogeissus pendula*) & **Kikar** (*Acacia nilotica*) dry deciduous woodland (`vegetation.tree.kikar.crooked`, `kikar.dry_scrub`, `kikar.umbrella`, `neem.dry_sparse`, `sheesham.crooked`), grouped along natural contour benches with bare quartzite crags (`boulder_large_aravalli`, `boulder_crag_3m`) breaking the canopy.
  - **Upper ridges & fire-lines (165–219 m):** Wind-pruned scrub, thorny cactus (`thor_cluster`, `prickly_cluster`), agave, sun-bleached/charred snags (`dead.skeletal_a/b`, `broken.fallen_log_a`), stone trail cairns (`stacked_cairn`), and open fire-line clearings cut along the ridge saddles (`c9_3`, `c9_4`, `c7_5`).
