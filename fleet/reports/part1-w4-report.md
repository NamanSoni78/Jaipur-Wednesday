# Part 1 W4: Rooftop World (`rooftop`) — 390 Objects

Exclusive category delivery for **Jaipur Wednesday** Part 1 Placeable Object Library (Work Order 4 of 22).
Covers Jaipur's entire rooftop ecosystem — parapets, Sintex & RCC water tanks, solar arrays & evacuated-tube water heaters, DTH dishes & telecom masts, ACs/desert coolers/generators, mumty stair-boxes/sheds/pigeon coops, lived-in terrace props, and **10 drop-in multi-part rooftop kit bundles** for Part-2 city assembly.

---

## 1. Gates Checklist

- [x] `npm run objects:qa -- --category rooftop` — **PASS: 390 recipes, 0 errors, 0 warnings**
- [x] `npm run tex:qa -- --category rooftop` — **PASS: 37 files, 0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` — **PASS: 404 entries indexed (390 rooftop + 14 samples)** *(reverted `public/assets/objects/index.json` prior to final commit per `fleet/part1/README.md` merge protocol so orchestrator regenerates once after all 22 merges without merge conflicts)*
- [x] `npx tsc --noEmit` — **PASS: 0 errors**
- [x] `npm run build` — **PASS: Next.js 16.5.1 compiled & prerendered `/`, `/_not-found`, `/objectlab`**
- [x] Visual QA in `/objectlab` — **16 headless SwiftShader WebGL screenshots** in `research/qa/part1-rooftop/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD1 / LOD2 + `batch=16` instanced view (**0 console/page errors**, all PNGs `<200 KB`)
- [x] Scope & Hygiene Audit — **0 forbidden files modified**, **0 files >200 KB**, **0 build artifacts committed**

---

## 2. Object Count by Family

| Family | ID Prefix | Count | Highlights |
|---|---|---:|---|
| Water Tanks & Plumbing | `rooftop.tank.*` | 66 | Sintex 500L–5000L vertical & horizontal, 3-leg/4-leg/tower/brick stands, algae/brick-lid/leaking variants, RCC overhead tanks, apartment & hostel clusters, buckets, pumps, valves |
| Parapets & Coping | `rooftop.parapet.*` | 64 | Plain plastered (2m/3m/4m/corners/T-junction/peeling), fort-scale merlons (pointed/stepped/scalloped/sandstone), jaali trellis parapets (alpha cutouts), pipe & picket railings, raw brick, broken/rebar, glass-shard & terracotta coping |
| Life on Roofs | `rooftop.life.*` | 64 | Clothesline poles & pulley rigs, folding/tall drying racks, charpai, spice chatai, pickle jars, terrace tile modules (China mosaic, Kota stone, checker, terracotta), waterproofing/tar/algae patches, Tulsi altars, terracotta pots & stands, Makar Sankranti kite charkhi/safety-wire gear, khurra/downruns/manifolds |
| Rooftop Appliances | `rooftop.appliance.*` | 52 | Split AC outdoor units (1T–2T, rusted, wall brackets, 2/3/4-unit banks, stacked 2-tier, VRF dual-fan), GI & fiberglass desert coolers (khadda, trolley, jumbo tent), 2–25 kVA generators & canopies, SS water coolers, turbo ventilators, MCB/inverter boxes |
| Antennas, Dishes & Telecom | `rooftop.antenna.*` | 46 | Offset DTH dishes (grey, white, orange/red accents, wall/parapet/tripod/quad rows), 1.8m–2.4m C-band mesh & solid dishes, bamboo + Yagi TV masts, rooftop telecom lattice masts, sector panels, WISP dishes, aviation beacons, lightning arrestors |
| Solar Panels & Water Heaters | `rooftop.solar.*` | 44 | Single panels (portrait/landscape/ballast/dusty), 2×1 to 4×2 & pergola arrays (3 kW–5 kW), evacuated-tube solar water heaters (100–300 LPD ETC + assistant tanks), flat-plate collectors (FPC), ACDB/DCDB/inverter electrical gear, night-emissive solar floodlights |
| Rooftop Structures | `rooftop.structure.*` | 44 | Mumty stair-box rooms (plain, heritage pink, sandstone chhatri, peeling, raw brick, lift room, with tank), open stair enclosures & pergolas, tin/asbestos/tarpaulin terrace sheds, kitchen shelters, pigeon coops (khooti) & matka racks, pump rooms, doghouses, temple niche |
| Rooftop Kit Bundles | `rooftop.bundle.*` | 10 | Complete multi-part Jaipur rooftops: Old-City Haveli, Middle-Class Tank+Solar, Apartment Utility Bank, Summer Terrace, Dish & Telecom Roof, Mumty Landing, Monsoon-Weathered Roof, Kabootar Terrace, Commercial Roof, Solar Array Station |
| **Total** | **`rooftop.*`** | **390** | **1,065 total color/finish variants (avg 2.73/object)** |

---

## 3. Triangle Stats & Class Mix

### Triangle Budget Compliance
| LOD | Objects | Avg Tris | Min Tris | Max Tris |
|---|---:|---:|---:|---:|
| LOD0 | 390 | 144.3 | 2 | 906 |
| LOD1 | 390 | 48.9 | 2 | 300 |
| LOD2 | 390 | 34.2 | 2 | 228 |

### Class Mix
| Class Tag | Count | Share |
|---|---:|---:|
| `class:default` | 295 | 75.6% |
| `class:detail` | 77 | 19.7% |
| `class:vegetation` | 13 | 3.3% |
| `class:hero` | 5 | 1.3% |

*(Every `class:hero` object carries explicit justification in `notes` — complex multi-part rooftop kit bundles and multi-tank utility clusters.)*

---

## 4. Textures (`public/assets/objects/tex/rooftop/`)

- **Total**: **37 PBR textures** (all 64×64 PNG, all `<11 KB`, **0 QA errors/warnings**)
- **SVG (22 textures, including 7 RGBA alpha cutouts)**:
  - Opaque (15): `ac_grille_a`, `ac_louvers_a`, `charpai_weave_a`, `china_mosaic_a`, `cooler_pad_a`, `corrugated_sheet_a`, `elec_panel_a`, `sintex_ribbed_a`, `solar_cell_a`, `solar_cell_b`, `solar_tubes_a`, `terrace_tile_checker_a`, `terrace_tile_kota_a`, `terrace_tile_terracotta_a`, `wood_slats_a`
  - Alpha cutouts (7): `drain_grate_cutout`, `jaali_parapet_cutout`, `jaali_terracotta_cutout`, `marigold_foliage_cutout`, `mesh_dish_cutout`, `potted_foliage_cutout`, `wire_mesh_cutout`
- **Pollinations AI (15 textures, generated at 768px and downscaled to 64×64)**:
  - `bamboo_aged_a`, `brick_raw_a`, `concrete_rcc_a`, `cool_roof_coat_a`, `damp_algae_stain_a`, `metal_galvanized_a`, `metal_rust_heavy_a`, `plaster_peeling_a`, `plaster_weathered_a`, `sandstone_jaipur_a`, `spices_drying_a`, `tank_algae_a`, `tar_waterproof_a`, `tarp_hdpe_a`, `terracotta_pot_a`
- **Rate-Limit & QA Notes**:
  - `microsoft/mai-image-2.7-flash` hit HTTP 429 on 7 of 17 total calls (15 initial + 2 regenerations) and automatically fell back to `black-forest-labs/flux.2-klein-4b` with 0 failures.
  - Visual contact-sheet inspection caught 2 bad initial AI tiles (`tank_algae_a.png` showed an object on white background; `tar_waterproof_a.png` had white margins) — both were regenerated with full-bleed prompts and verified clean.

---

## 5. Best 10 Visual QA Screenshots (`research/qa/part1-rooftop/`)

All 16 captured screenshots (+ `capture-stats.json` and `capture_rooftop.py`) live in `research/qa/part1-rooftop/`. Top 10 highlights:

1. `01_bundle_oldcity_haveli_golden.png` — Old-City Haveli rooftop bundle (GOLDEN, LOD0, bbox): jaali parapet casting crisp cutout shadows, merlons, brick-plinth Sintex tank, pink Tulsi altar, marigold pots.
2. `02_bundle_tank_solar_day.png` — Middle-Class Tank + Solar bundle (DAY, LOD0, bbox + 1m refcube): elevated Sintex tank, evacuated-tube solar water heater, AC outdoor unit, blue bucket.
3. `03_bundle_apartment_utility_golden.png` — Apartment Utility rooftop bundle (GOLDEN, LOD0): multi-tank bank, plumbing manifolds, AC row, solar array.
4. `04_bundle_summer_terrace_golden.png` — Summer Terrace bundle (GOLDEN, LOD0): desert cooler, charpai, spice chatai, pickle jars, terrace pots.
5. `08_solar_etc_200_day.png` — 200 LPD Evacuated-Tube Solar Water Heater with assistant tank (DAY, LOD0, bbox): borosilicate tubes, insulated drum, grounded frame.
6. `09_parapet_merlon_golden.png` — Pointed Merlon Parapet 3m (GOLDEN, LOD0, bbox): Jaipur pink plaster + fort-scale crenellations.
7. `10_cooler_trolley_day.png` — Painted Desert Cooler on Wheeled Trolley (DAY, LOD0, bbox): galvanized body, front louvers, khus pads, casters.
8. `11_pigeon_coop_golden.png` — Rooftop Pigeon Coop / Khooti (GOLDEN, LOD0): weathered timber slats, wire-mesh cutout front, corrugated roof.
9. `13_solar_floodlight_night.png` — Solar Floodlight Mast (NIGHT, LOD0): night-emissive warm-white LED panel illuminating terrace grid.
10. `16_batch16_sintex_tanks.png` — 16× Instanced Sintex 1000L Tanks on Stands (DAY, LOD1, `batch=16`): **6 draw calls, 2,690 tris, 67 FPS** on SwiftShader WebGL.

Additional shots included: `05_bundle_dish_telecom_day.png`, `06_bundle_mumty_landing_golden.png`, `07_bundle_monsoon_weathered_day.png`, `12_tulsi_pink_golden.png`, `14_telecom_lattice_night.png`, `15_tank_cluster_lod2.png`.

---

## 6. Notes / Observations on Shared Tools & Spec (Reported, Not Modified)

1. **`tools/objects/build_lods.py` thin-support pruning at LOD2**: When a heavy elevated object (e.g. `rooftop.tank.cluster.triple_1000l_bank`) rests on thin tubular steel legs, `build_lods.py` can prune the thin leg primitives at LOD2 while retaining the upper tank bodies, making the LOD2 silhouette appear slightly elevated above `y=0` (visible in `15_tank_cluster_lod2.png`). At far LOD2 distances this is minor, but a future improvement to `build_lods.py` could replace pruned support legs with a 1-box proxy pedestal when `min_y` of remaining LOD2 parts exceeds `0.15 m`.
2. **`cairosvg` `<mask>` limitation in `tools/textures/svg2png.py`**: `cairosvg` silently ignores SVG `<mask>` elements when rasterizing alpha cutouts; using `<path fill-rule="evenodd">` or direct open grid strokes produces clean `RGBA` cutouts reliably.
