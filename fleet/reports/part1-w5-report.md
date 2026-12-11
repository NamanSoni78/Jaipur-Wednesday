# Part 1 — Work Order 5 (`street`: Street Furniture & Traffic) Report

- **Branch:** `part1/w5`
- **Category:** `street` (`public/assets/objects/catalog/street/`, `public/assets/objects/tex/street/`, `research/qa/part1-street/`)
- **Total Placeables Shipped:** **310 objects** (target: ≥ 280)
- **Custom Textures Shipped:** **40 textures** (all 64×64 PNG, 0 errors, 0 warnings)

## Gates Checklist

- [x] `npm run objects:qa` — **PASS**: `street: 310 objects, 0 errors, 0 warnings` (overall catalog: `324 recipes — PASS (0 errors), 0 warning(s)`)
- [x] `npm run tex:qa -- --category street` — **PASS**: `40 file(s), 0 errors, 0 warnings`
- [x] `python3 tools/objects/build_index.py` — **PASS**: `public/assets/objects/index.json` rebuilt with `samples (14)` + `street (310)`
- [x] `npx tsc --noEmit` — **PASS**: `0 errors`
- [x] `npm run build` — **PASS**: Next.js 16.5.1 (Turbopack) compiled & prerendered `/`, `/_not-found`, `/objectlab`
- [x] File-size audit — **PASS**: 0 files > 200 KB across recipes, textures, and QA screenshots
- [x] Visual QA in `/objectlab` — **PASS**: 16 screenshots across DAY / GOLDEN / NIGHT × LOD0 / LOD1 / LOD2 + batch-16 (`0 console/page errors`), plus visual fixes applied to 12 shelter LOD2 silhouettes (retaining vertical columns/walls) and 5 inappropriate `samples/shop_sign_a` references

## Object Count by Family

| Family | Sub-families Covered | Count |
| --- | --- | ---: |
| **Benches** (`street.bench.*`) | `stone.slab` (6), `concrete.twin` (6), `castiron.garden` (6), `wood.slat` (6), `park.armrest` (4), `shelter.seat` (4) | 32 |
| **Waste** (`street.waste.*`) | `drum` (6), `twinbin` (6), `dalao` (6), `wirebasket` (5), `pile` (9) | 32 |
| **Shelters** (`street.shelter.*`) | `buspole` (6), `busstop` (6), `queueshed` (5), `autostand` (4), `waitingshed` (5) | 26 |
| **Traffic** (`street.traffic.*`) | `signal` (8), `cabinet` (6), `sign` (12), `parking` (8), `boom` (4) | 38 |
| **Barriers** (`street.barrier.*`) | `tire` (6), `water` (6), `cementbag` (6), `police` (8) | 26 |
| **Road Furniture** (`street.road.*`) | `milestone` (6), `direction` (6), `reflector` (6), `guardstone` (7), `mirror` (5), `picket` (8) | 38 |
| **Utility on Street** (`street.utility.*`) | `hydrant` (10), `tap` (14), `handpump` (12), `pyau` (10), `pco` (6), `postbox` (6), `vending` (2) | 60 |
| **Misc & Shrines** (`street.misc.*`) | `flagpole` (12), `hoarding` (10), `stagebarrier` (8), `toilet` (5), `cabin` (5), `generator` (4), `ladder` (4), `shrine` (10) | 58 |
| **Total** | **46 sub-families across 8 major families** | **310** |

## Triangle Stats & Class Mix

| Metric | Value |
| --- | --- |
| **LOD0 triangles** | avg **228.7** / max **1,012** |
| **LOD1 triangles** | avg **79.7** / max **384** |
| **LOD2 triangles** | avg **46.7** / max **180** |
| **`class:default`** | **206** (66.5%) |
| **`class:detail`** | **97** (31.3%) |
| **`class:hero`** | **7** (2.3% — justified in `notes`: Jaipur Heritage Pink Arch bus shelter, double-bay arterial bus shelter, Jaipur-pink arched masonry pyau kiosk, trailer-mounted 4-bay mobile toilet, corrugated site-office cabin, 4-wheel event diesel generator trailer, white Makrana marble chabutra under-tree shrine) |

Every single recipe includes 3–5 Jaipur color/wear variants (`jaipur_pink`, `marigold`, `indigo`, `chuna_white`, `rust`, `teal`, `mustard`, `municipal_green`, `signal_red`), textured PBR materials, honest bboxes (`±2 cm`), and real Indian/Jaipur dimensions & references in `notes`.

## Textures Summary (`public/assets/objects/tex/street/`)

- **Total custom textures:** **40** (all 64×64 PNG, 0 errors, 0 warnings on `tex:qa`)
- **SVG (`svg2png.py`, 22 textures):** `auto_stand_sign_a`, `bus_stop_sign_a`, `chain_link_cutout` (RGBA alpha), `control_cabinet_a`, `hazard_stripe_bw`, `hazard_stripe_rw`, `hazard_stripe_yb`, `india_flag_a`, `jaali_shelter_cutout` (RGBA alpha), `milestone_nh_a`, `milestone_sh_a`, `pco_sign_a`, `police_barricade_a`, `reflector_cat_eye_a`, `traffic_sign_no_entry`, `traffic_sign_parking`, `traffic_sign_school`, `traffic_sign_speed`, `traffic_sign_stop`, `traffic_sign_uturn`, `twin_bin_icons_a`, `wire_mesh_cutout` (RGBA alpha).
- **Pollinations AI (`pollinations.py`, 18 textures):** `brick_masonry_worn_a`, `burlap_sack_a`, `cardboard_scrap_a`, `cast_iron_aged_a`, `concrete_paan_stained_a`, `concrete_weathered_a`, `corrugated_galv_a`, `marble_shrine_a`, `marigold_garland_a`, `metal_burnt_drum_a`, `metal_painted_chipped_a`, `pco_yellow_worn_a`, `postbox_red_worn_a`, `rubber_tire_a`, `stone_kota_wet_a`, `stone_sandstone_jaipur_a`, `terracotta_pot_a`, `wood_slat_weathered_a`.
- **Rate-limit & visual QC notes:** Initial 18-texture batch hit HTTP 429 on `microsoft/mai-image-2.7-flash` after job 7 and auto-fell back cleanly to `black-forest-labs/flux.2-klein-4b` (0 failed). Visual contact-sheet inspection caught 3 AI textures (`postbox_red_worn_a`, `rubber_tire_a`, `terracotta_pot_a`) that rendered isolated objects on light backgrounds; all 3 were regenerated with macro edge-to-edge surface prompts and visually verified clean.

## Best QA Screenshots (`research/qa/part1-street/`)

1. `research/qa/part1-street/01-busstop-heritage-day-lod0.png` — Jaipur Heritage Pink Arch Bus Shelter (`street.shelter.busstop.b`, DAY, LOD0, bbox+1m cube)
2. `research/qa/part1-street/02-busstop-heritage-golden-lod0.png` — Jaipur Heritage Pink Arch Bus Shelter (GOLDEN, LOD0)
3. `research/qa/part1-street/03-busstop-heritage-lod2.png` — Jaipur Heritage Pink Arch Bus Shelter (DAY, LOD2 — hand-tuned columns/jaali/roof silhouette)
4. `research/qa/part1-street/04-signal-night-lod0.png` — Cantilever Mast-Arm Traffic Signal (`street.traffic.signal.b`, NIGHT, LOD0 — emissive LED pop)
5. `research/qa/part1-street/05-shrine-night-lod0.png` — White Makrana Marble Under-Tree Street Shrine (`street.misc.shrine.a`, NIGHT, LOD0 — glowing brass diyas)
6. `research/qa/part1-street/07-handpump-day-lod0.png` — India Mark II Hand Pump on wet concrete apron (`street.utility.handpump.a`, DAY, LOD0, bbox)
7. `research/qa/part1-street/08-pyau-golden-lod0.png` — Jaipur-Pink Arched Masonry Pyau Kiosk (`street.utility.pyau.c`, GOLDEN, LOD0)
8. `research/qa/part1-street/09-pco-night-lod0.png` — Old Yellow STD/ISD/PCO Telephone Booth (`street.utility.pco.a`, NIGHT, LOD0 — interior tube glow)
9. `research/qa/part1-street/11-bench-castiron-golden-lod0.png` — Ram Niwas Cast-Iron Scrolled Garden Bench (`street.bench.castiron.garden.a`, GOLDEN, LOD0)
10. `research/qa/part1-street/13-police-barricade-day-lod0.png` — Jaipur Traffic Police Steel A-Frame Barricade (`street.barrier.police.a`, DAY, LOD0)
11. `research/qa/part1-street/16-batch16-bench-day-lod1.png` — Batch-16 Instanced Jaipur Sandstone Slab Benches (`street.bench.stone.slab.a`, DAY, LOD1, 8 draw calls for 16 instances)

## Notes & Bugs Observed in Shared Tools (Reported Only, Not Modified)

- **`tools/objects/build_lods.py` volume-threshold roof floating on open structures:** For open-frame shelters/canopies where the roof and floor slabs dominate part volume, the `< 25% maxv` LOD2 rule drops thin vertical columns and leaves a floating roof slab. Worked around locally by hand-tuning `lod2` (and `lod1` where needed) on all 12 affected `street.shelter.*` recipes so vertical supports stay connected within budget.
- **Node version in sandbox vs Next.js 16:** Next.js 16.5.1 requires Node `>= 20.9.0`, whereas the default system `/usr/bin/node` in the container is `v18.20.4`. Used a local user-space Node `v22.14.0` install (`$HOME/.local`) to run `npm run build` and `/objectlab` verification without modifying any system or repo files.
