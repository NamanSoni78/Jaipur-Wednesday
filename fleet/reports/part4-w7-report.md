# Part 4 — Work Order 7: Vegetation (`vegetation`) Rebuild & Vision-QA Report

- **Branch:** `part4/w7`
- **Baseline:** `f18672c` (V0.20.0 production)
- **Scope:** `public/assets/objects/catalog/vegetation/**/*.json` (394 recipes across 27 sub-families) & `public/assets/objects/tex/vegetation/*.png` (51 textures, all 128×128)
- **Inventory Drift Check:** `394` recipe files on disk vs `394` entries in `public/assets/objects/index.json` (**0 drift**, 0 deleted/renamed IDs, 100% world placement compatibility preserved).

---

## 1. Vision & Technical Hard-Gate Audit (V1–V7)

| Gate | Requirement | Result | Evidence |
| --- | --- | --- | --- |
| **V1 Full Coverage** | 100% of 394 recipes ≥2 inspected frames (`day` + `golden`/`night`) | **PASS (394 / 394 = 100%)** | 788 `day`+`golden` frames across 25 4×4 contact sheets (`day_b00..24`, `golden_b00..24`), all personally inspected via native vision |
| **V2 Fix Loop** | Every `FAIL` followed by fix + re-capture until `PASS` | **PASS (16 FAIL → 16 FIXED & PASS)** | Round 1/2/3 probes (inverted normals on bark/mounds/cacti, sparse Chandni alpha cutout, 404 on newly added rock/chandni textures before server reload, 2 tri-budget overruns on `agave.flowering` & `hedge.topiary_sphere`, and Batch 23 pitch-black `treeguard.oil_drum`) all rebuilt, re-captured, and vision-verified `PASS` |
| **V3 Volume** | ≥985 distinct frames personally inspected | **PASS (1,026 frames)** | 788 (`day`+`golden`) + 100 (`night`) + 80 (`lod2`) + 14 (`batch16` golden) + 20 (`batch16` day+night context) + 16 (V2 FAIL probes) + 8 (post-fix verification) = **1,026 distinct inspected frames** |
| **V4 Family Sheets** | ≥10 `batch=16` composite sheets inspected | **PASS (14 family sheets)** | `batch16_b00.jpg` + 14 curated `b16_*.png` files in `research/qa/part4-w7/` covering neem, gulmohar, palm, ashoka, potted bougainvillea, potted areca, terracotta pot, sandstone pedestal, Aravalli boulder, hibiscus bush, bougainvillea arch trellis, marigold flowerbed, trimmed hedge, and Jaipur sandstone tulsi |
| **V5 Context** | ≥20 in-situ context frames (day + golden + night) | **PASS (34 frames)** | 10 `batch=16` day + 10 `batch=16` night (`batch16_day_b00.jpg`, `batch16_night_b00.jpg`) + 14 `batch=16` golden (`batch16_b00.jpg`) |
| **V6 GTA-6 Gap Analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" | **PASS (27 / 27 families)** | Full breakdown in Section 2 below |
| **V7 Ledger Integrity** | 1-to-1 truthful ledger matching inspected frames | **PASS (1,026 rows)** | `fleet/part4/w7/vision-ledger.jsonl` |
| **Automated QA Gates** | `qa_objects.py`, `build_index.py`, `tsc --noEmit`, `next build` | **PASS (0 errors, 0 warnings)** | `394 recipes — PASS (0 errors), 0 warning(s)`; 51/51 textures 128×128 verified HTTP 200 |

---

## 2. V6 GTA-6 Gap Analysis (All 27 Vegetation Sub-Families)

1. **`tree` (102 recipes — neem, gulmohar, peepal, pilkhan, palm, date_palm, amaltas, arjuna, eucalyptus, jamun, kikar, mango, sheesham, silver_oak, pruned, dead, broken)**
   - *vs GTA 6 this lacked:* Inverted cylinder winding made tree trunks render muddy/black on the sunlit side; sparse flat leaf-card clusters left hollow gaps and failed the 60m silhouette test.
   - *Fixed by:* Full V3 outward-normal bark/branch rebuild with forked structural limbs, municipal chuna whitewash bands on street variants, hanging aerial roots on sacred peepal/pilkhan, curved ringed palm trunks with arched fronds, and dense multi-lobed sunlit foliage canopies filling 88–95% of bbox (with crisp LOD2 silhouettes ≤100 tris).
2. **`potted` (58 recipes — bougainvillea, chandni, hibiscus, marigold, croton, areca, rose, money_plant, aloe, fern, ficus, jasmine/mogra, herbs, chilli, curry_leaf, etc.)**
   - *vs GTA 6 this lacked:* Flat crossed planes floating above solid box pots; `chandni` had sparse 22.2% alpha coverage making blossoms invisible.
   - *Fixed by:* Lathe-turned hollow terracotta/ceramic/cement/bamboo pots with soil fills, hanging coir/macramé suspension cords, regenerated 128px starry 5-petal Chandni cutout, and dense multi-angle blooming botanical crowns.
3. **`pot` (21 recipes — terracotta, Jaipur blue ceramic, plastic nursery pots, growbags)**
   - *vs GTA 6 this lacked:* Blocky low-segment cylinders with flat brown paint and inverted lip normals.
   - *Fixed by:* Smooth outward-lit lathe profiles with rolled lips, tapered bases, striated clay / Jaipur blue-glaze / matte growbag 128px textures, recessed dark potting soil, and 5 color variants per pot.
4. **`rock` (20 recipes — Aravalli boulders, sandstone outcrops, mossy rocks, cairns, stepping paths)**
   - *vs GTA 6 this lacked:* Untextured muddy blobs/boxes that lacked Jaipur Aravalli quartzite & sandstone character.
   - *Fixed by:* Faceted multi-plane sculptural boulders with outward-lit normals and dedicated 128px `rock_sandstone_a`, `rock_grey_a`, and `rock_mossy_a` textures; verified crisp sunlit facets at day, golden, and LOD2.
5. **`bush` (18 recipes — hibiscus, oleander, chandni, lantana, ber, wild thorn)**
   - *vs GTA 6 this lacked:* Stiff box-like green lumps with low-contrast flat coloring.
   - *Fixed by:* Layered radial woody-stem cores wrapped in multi-tiered 128px alpha-cutout flowering leaf clusters (scarlet hibiscus, pink oleander, starry white chandni, orange-gold lantana) casting dappled shadows.
6. **`flowerbed` (17 recipes — marigold, rose, canna lily, palace sandstone, stepped beds)**
   - *vs GTA 6 this lacked:* Flat painted boxes with sparse floating petals.
   - *Fixed by:* Architectural Jaipur red-sandstone / brick / cement kerb frames with recessed dark soil and dense multi-row blooming floral carpets (marigold, rose, canna lily) reading brightly at golden hour.
7. **`hedge` (16 recipes — straight 1m/2m, corner, endcap, flowering top, topiary sphere/cone)**
   - *vs GTA 6 this lacked:* Smooth untextured green cuboids that screamed placeholder prop; `topiary_sphere` initially exceeded the 350-tri default budget.
   - *Fixed by:* Rich 128px foliage-textured cores wrapped with protruding alpha-cutout leaf tufts along edges/tops so silhouettes break organically; trimmed `topiary_sphere` cleanly to 322/350 tris.
8. **`treeguard` (13 recipes — bamboo cylinder/square/tripod, brick jali, iron municipal, wire mesh, sandstone jaali, oil_drum)**
   - *vs GTA 6 this lacked:* Solid opaque boxes pretending to be cages, and `treeguard.oil_drum` rendered pitch black in Batch 23 due to `metalness: 0.74` on a single bare cylinder.
   - *Fixed by:* Open structural 3D lattice posts, horizontal tie rings, diagonal diamond mesh, Jaipur sandstone jaali frames casting crisp lattice shadows, and rebuilt `treeguard.oil_drum` into an authentic painted Jaipur blue 200L roadside oil drum (`metalness: 0.26`) with chuna-white municipal band, rust rolling hoops, rolled rims, and 3 steel anchor stakes.
9. **`grass` (12 recipes — dry, green, mixed patches & border strips)**
   - *vs GTA 6 this lacked:* Flat green rectangles that disappeared at grazing angles.
   - *Fixed by:* Dense intersecting splayed alpha-cutout blade tufts with Rajasthan dry-ochre and monsoon-green 128px blade textures casting crisp directional ground shadows.
10. **`planter` (11 recipes — cement hex/round/square/trough, hanging bamboo/coir, sandstone pedestal/trough, windowboxes)**
    - *vs GTA 6 this lacked:* Solid un-recessed blocks without architectural rims or soil cavities.
    - *Fixed by:* Stepped bevelled cornices, plinth bases, recessed soil beds, woven hanging baskets with 3 converging cords, and authentic Jaipur red-sandstone / weathered cement / iron / terracotta materials.
11. **`treebase` (10 recipes — brick ring, concrete pit, iron grate, mud rings, buttress/flare/pavement-heave roots)**
    - *vs GTA 6 this lacked:* Flat discs and inverted dark cones for root flares.
    - *Fixed by:* Crisp circular masonry/mud pit borders with dark soil fills and outward-lit 3D sculpted buttress root flares emerging naturally from soil mounds.
12. **`bamboo` (9 recipes — arching, golden clump, green tall, screen, dried)**
    - *vs GTA 6 this lacked:* Plain green sticks without nodal rings or foliage.
    - *Fixed by:* Multi-culm slightly splayed segmented bamboo clusters with 128px nodal culm textures and arching upper feathery leaf sprays.
13. **`bougainvillea` (8 recipes — arch trellis, wall drape, hedge screen, corner cascade)**
    - *vs GTA 6 this lacked:* Sparse dark-pink flat planes that failed to pop like real Jaipur bougainvillea.
    - *Fixed by:* Wrought-iron arch/trellis frames draped in lush multi-layered magenta/crimson/orange 128px bract cascades that glow vividly in golden-hour sunlight.
14. **`cactus` (8 recipes — barrel cluster, prickly pear single/cluster/flowering, columnar euphorbia)**
    - *vs GTA 6 this lacked:* Inverted normals turning desert cacti pitch black and blocky cylinders.
    - *Fixed by:* Outward-lit ribbed spherical barrel clusters and stacked paddle prickly-pear silhouettes topped with bright yellow/magenta desert flowers.
15. **`litter` (8 recipes — amaltas petals, gulmohar petals, neem circle, dry leaves)**
    - *vs GTA 6 this lacked:* Z-fighting flat quads with muddy low-res smears.
    - *Fixed by:* Slightly contoured ground-hugging scatter meshes with crisp 128px fallen golden amaltas / crimson gulmohar petal & dry neem leaf textures.
16. **`mound` (8 recipes — earth, sand, compost, rubble-soil heaps)**
    - *vs GTA 6 this lacked:* Inverted lathe normals making mounds look like dark inside-out craters.
    - *Fixed by:* Reversed winding to smooth outward-lit sunlit domes with 128px granular Jaipur ochre sand, rich dark soil, and organic compost textures.
17. **`weed` (8 recipes — asphalt fissure, brick creeping, cobble cluster, crack corner/line, dry weeds, wildflower, wall base strip)**
    - *vs GTA 6 this lacked:* Generic flat green blobs that didn't fit urban crack footprints.
    - *Fixed by:* Footprinted linear fissure strips and corner tufts with feathered 128px wild Rajasthan grass/weed alpha cutouts that ground wall bases and road cracks.
18. **`banana` (6 recipes — dwarf, fruiting, roadside, courtyard clump)**
    - *vs GTA 6 this lacked:* Thin flat sticks lacking tropical banana silhouette.
    - *Fixed by:* Ribbed overlapping pseudostems with broad arching split tropical banana leaf fans and hanging fruit bunches on `fruiting` variants.
19. **`moss` (6 recipes — drain edge, stone step, wall base, damp patch)**
    - *vs GTA 6 this lacked:* Neon-green flat squares.
    - *Fixed by:* Subtle low-profile organic damp-moss contours with realistic muted olive-emerald 128px velvet moss textures.
20. **`tulsi` (6 recipes — Jaipur sandstone hero, chuna brick, octagonal painted, terracotta classic, tiled modern, simple gamla)**
    - *vs GTA 6 this lacked:* Plain boxes with no cultural detail or night presence.
    - *Fixed by:* Stepped traditional Jaipur Tulsi Vrindavan plinths with recessed diya alcoves containing warm emissive brass diyas (verified glowing cleanly at night without bloom blowout) and lush sacred Tulsi crowns.
21. **`pebble` (5 recipes — cobble sand, kerb grit, river patch, white marble chips, gravel scatter)**
    - *vs GTA 6 this lacked:* Floating uniform spheres or flat decals.
    - *Fixed by:* Ground-flush multi-faceted stone scatters in Rajasthan marble/sandstone/river-stone palettes casting crisp micro-shadows.
22. **`straw` (5 recipes — single bale, bonga stack, loose scatter, fodder pile)**
    - *vs GTA 6 this lacked:* Untextured yellow boxes.
    - *Fixed by:* Bundled rectangular bales and iconic North Indian conical thatched *bonga* stacks wrapped in directional golden 128px straw/bhusa textures.
23. **`sugarcane` (5 recipes — dense 2m, small 1m, stalk bundle)**
    - *vs GTA 6 this lacked:* Generic green cylinders indistinguishable from bamboo.
    - *Fixed by:* Jointed thick cane stalks with pale internodal bands and long arching ribbon leaf plumes.
24. **`agave` (4 recipes — flowering, large, med, small)**
    - *vs GTA 6 this lacked:* Crossed flat quads and a tri-budget overrun on `agave.flowering`.
    - *Fixed by:* Sculptural radial rosettes of fleshy outward-lit blue-green agave blades + tall flowering stalk (`342/350` tris on `agave.flowering`).
25. **`creeper` (4 recipes — dry vine tangle, morning glory, money vine, wall ivy)**
    - *vs GTA 6 this lacked:* Flat wall stickers with zero depth.
    - *Fixed by:* Layered branching tendril frames draped with 128px flowering morning-glory / ivy leaf cutouts that read cleanly against Jaipur walls.
26. **`reed` (4 recipes — fountain grass, sarkanda dry, sarkanda green, marsh clump)**
    - *vs GTA 6 this lacked:* Stiff vertical rectangles.
    - *Fixed by:* Tall graceful arching *sarkanda* (Munj grass) and fountain-grass plumes with golden-tipped feathery seed heads.
27. **`aloe` (2 recipes — clump, large)**
    - *vs GTA 6 this lacked:* Flat green star planes.
    - *Fixed by:* Thick tapered succulent rosette blades angled naturally from a grounded crown with crisp 128px speckled aloe texture.

---

## 3. Texture & Curated QA Evidence Summary

- **Textures (`public/assets/objects/tex/vegetation/*.png`):** 51 crisp 128×128 PNG textures covering bark (neem, palm, whitewash, deadwood), foliage cutouts (neem, gulmohar, amaltas, bougainvillea, hibiscus, oleander, chandni, marigold, banana, bamboo, grass, weed, moss, aloe, agave), masonry/pottery (terracotta, Jaipur ceramic, red sandstone, cement, coir), and natural ground/stone (`rock_sandstone_a`, `rock_grey_a`, `rock_mossy_a`, soil, sand, straw).
- **Curated Screenshots (`research/qa/part4-w7/`):** 56 curated PNGs (all ≤189 KB, strictly within the 40–60 file / ≤200 KB commit budget), including all 14 `b16_*.png` family composite sheets plus hero `day`, `golden`, `night`, and `lod2` renders across every major family, alongside the reproducible `capture_w7.mjs` harness.
