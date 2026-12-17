# Zone z21 Dossier — City Palace, Jantar Mantar & the Palace Quarter (Part 5 W16 Rebuild)

- **Zone ID**: `z21`
- **Chunk Rect**: `[12, 12, 13, 14]` — 6 chunks: `c12_12`, `c12_13`, `c12_14`, `c13_12`, `c13_13`, `c13_14`
- **World Bounds**: `x ∈ [800, 1600]`, `z ∈ [800, 2000]` (800 m × 1,200 m = 0.96 km² of Walled Pink City royal core)
- **Part-5 Author**: Gemini 4 Neon — Work Order 16 of 25 (`part5/w16`)
- **Final Placement Count**: `6,431` placements (`c12_12`: 795, `c12_13`: 627, `c12_14`: 1,204, `c13_12`: 1,310, `c13_13`: 820, `c13_14`: 1,675) + `263` curated `z_vibes` overlay placements

---

## 1. Look Bible & Architectural Identity

Zone `z21` is the royal heart of Sawai Jai Singh II's 1727 Walled City — **City Palace**, **Jantar Mantar**, **Hawa Mahal**, **Govind Dev Ji & Jai Niwas Garden**, **Tripolia Bazaar**, **Johari Bazaar**, **Sireh Deori Bazaar**, **Chaura Rasta**, and **Badi Chaupar**.

### Material & Palette Discipline (c01–c40 Grounded)
- **Jaipur Terracotta Pink (`geru`)**: Rich warm rose-terracotta plaster walls (`#b84546` / `#c3504d`) framed by **chuna-white (`#f2ede4`)** corner pilasters, horizontal stringcourses, window surrounds, and scalloped parapet merlons.
- **Basalt & Kota Stone Plinths**: Every building and compound wall rests on a deep charcoal-basalt stone plinth (0.8–1.2 m deep) that seats cleanly into terrain slopes — eliminating floating edges and buried facades.
- **Sandstone & Makrana Marble**: Palace pavilions (`Mubarak Mahal`, `Diwan-i-Khas`, `Sarvatobhadra`, `Chandra Mahal`) pair warm Bansi Paharpur sandstone with veined white Makrana marble columns, overhanging red-sandstone *chhajja* eaves, and white fluted onion-dome *chhatris* with gilded *kalasha* finials.
- **No Bare Dirt Default**: Courtyards, plazas, and sidewalks use 10 m × 10 m × 0.36–0.42 m terrain-hugging stone/sandstone/asphalt/garden plates (`handmade_p5w16.ground.*`) plus `zone.json` `groundOverrides` so roads sit on asphalt with raised kerbs, palace yards sit on sandstone/Kota pavers, and Jai Niwas sits on lush lawn.

### Night & Golden-Hour Lighting Philosophy
- **100% Heritage Street Furniture**: All modern black highway cobra poles were purged from the royal core and replaced with heritage Jaipur globe lamps, triple-globe *chowk* standards (`lights.post.triple.chowk.a`), and pink heritage bazaar lamps (`lights.post.heritage.*`, `lights.post.sodium.bazaar.a`).
- **Warm Emissive Architecture**: All 4 faces of every `handmade_p5w16` building carry framed warm-amber emissive windows so the Pink City skyline reads as a living, inhabited city at night without washing out the Hero landmarks.

---

## 2. What Was Kept vs. What Was Rebuilt

### Kept & Coordinated (5 Prebuilt Hero GLBs + Grounding)
1. **Hawa Mahal** (`c13_13`, Sireh Deori): Preserved prebuilt 5-storey Hero GLB; cleared floating umbrellas/cloth from its sloped apron and built a clean stone-bordered plaza with marigold planters and heritage lamps.
2. **Mubarak Mahal & Diwan-i-Khas** (`c12_13`, Sarvatobhadra Chowk): Preserved prebuilt Hero GLBs; removed blocking OSM box infill in front of Mubarak Mahal and framed the open marble courtyard with bougainvillea, planters, and heritage triple-globe lamps.
3. **Jantar Mantar Instruments** (`c12_13`, Samrat Yantra, Jai Prakash, Ram Yantra): Preserved Hero instruments; shifted Ram Yantra to `(1142.0, 1492.0)` to open a clean unobstructed sightline to Samrat Yantra, and enclosed the entire observatory in continuous crenelated terracotta-and-sandstone compound walls.
4. **Govind Dev Ji Temple & Isar Lat Spire** (`c12_12`): Preserved sacred temple axis and spire, surrounded by Jai Niwas Garden lawn plates, neem trees, octagonal sandstone fountains, and heritage lamps.
5. **OSM/Overture Street Network**: Respected every real Jaipur street alignment (`Johari Bazaar`, `Tripolia Bazaar`, `Chaura Rasta`, `Sireh Deori Bazaar`, `Amer Road`, `Gopalji Ka Rasta`, `Haldiyon Ka Rasta`, `Badi Chaupar`).

### Rebuilt From Scratch (`handmade_p5w16` — 27 Recipes, 0 QA Errors)
- **Atomic `_grp` LOD1 Assembly**: Every multi-part recipe (especially *chhatris*, *Chandra Mahal*, and *Tripolia Gate*) binds plinths, Rajput pillars, eaves, domes, and finials into atomic LOD1 groups — eliminating V0.21 floating slabs and orphaned roof sticks at `TIER=low`.
- **7-Storey Chandra Mahal** (`handmade_p5w16.landmark.chandra_mahal.a`): Alternating terracotta and white tiers with 4-sided framed emissive windows, overhanging eaves, rooftop marble *chhatri*, and crimson royal flag, rotated (`rotY=8.5`) to face Pitam Niwas Chowk.
- **Tripolia Gate & Continuous Compound Walls**: Triple-arch royal gateway crowned with white-domed *chhatri* plus continuous crenelated red-and-sandstone compound wall segments with basalt plinths and carved wooden palace doors.
- **4-Sided Jaipur Bazaar & Haveli Massing**: Solid 3D 4-walled shopfronts and havelis (terracotta, ochre, cream) with rolling shutters, red bazaar awnings, chuna-white corner pilasters, and rooftop *chhatris* — zero 2D wall flats.
- **Bazaar Life & Royal Courtyard Props**: 4 octagonal marble-and-sandstone fountains, mithai/chaat stalls, bangle canopies, ceramic tile panels, CNG autos, vintage scooters, cows, neem/bougainvillea trees, marigold beds, kites, and festive bunting.

---

## 3. Ground & Terrain-Follow Strategy

- **Road Slabs**: Every road segment was terrain-sampled and graded against `heightmap.bin` via exact `jw-bake` burial/float logic (`research/qa/part5-w16/grade_z21.py`), bringing buried midpoints from `88 (4.02%)` down to **`2 (0.10%)`** and floating midpoints from `129 (5.90%)` down to **`0 (0.00%)`**.
- **Building Plinths**: Deep basalt stone plinths prevent slope undercut (`rootB=1`, `rootF=0` across `2,272` root buildings).
- **Boundary Seams**: All placements stay strictly inside `c12_12`–`c13_14`; road corridors terminate cleanly at chunk boundaries for orchestrator seam reconciliation with `z20` (west), `z22` (south), `z16` (north), and `z26` (east).
