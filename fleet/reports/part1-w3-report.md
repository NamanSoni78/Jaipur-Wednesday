# Part 1 W3: Windows, Jaali Screens & Shutters — 360 Objects

## Gates Checklist
- [x] `npm run objects:qa -- --category windows` — **360 recipes — PASS (0 errors), 0 warning(s)** (all 374 total incl. samples pass 0/0)
- [x] `npm run tex:qa -- --category windows` — **53 file(s), 0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` — `public/assets/objects/index.json` rebuilt (14 samples + 360 windows = 374 objects)
- [x] `npx tsc --noEmit` — **0 errors**
- [x] `npm run build` — **Next.js 16.5.1 production build succeeded** (`/`, `/_not-found`, `/objectlab` prerendered cleanly)
- [x] `/objectlab` visual QA — **14 screenshots** captured in `research/qa/part1-windows/` (DAY/GOLDEN/NIGHT × LOD0/LOD2 + `batch=16` instanced demo, **0 console/page errors**, visually inspected)
- [x] File-size discipline — every committed file strictly `< 200 KB` (all 53 textures are 64×64 PNGs `< 10 KB`; all 14 QA screenshots `< 65 KB`)

## Object Count by Family

| Family Prefix | Group | Count | Highlights |
|---|---|---:|---|
| `windows.jaali.*` | Jaali Screens (heritage + modern) | 75 | 20 distinct jaali patterns (12 stone cutouts, colored glass inlay + night glow, 2 wood pinjra/diagonal, 3 concrete breeze-blocks, 2 MDF CNC) |
| `windows.grill.*` | Security Grills & Meshes | 44 | Vertical/horizontal bars, square/diamond/wave (framed + recess panel-only), scrollwork & belly pot/cooler cages, MS angle, expanded & mosquito mesh |
| `windows.shutter.*` | Shutters & Collapsible Gates | 31 | Wooden batten (closed/half/open, fresh & peeling), wooden louvered (closed/open), shop rolling shutters (closed/half/3-4/wide/rust), collapsible scissor gates |
| `windows.jharokha.*` | Residential Jharokhas | 27 | Home-scale projecting balconies with corbels, parapets, jaali/shutter/stained-glass bays, sloped chajjas, marigold pots, 3 hero multi-bay pieces |
| `windows.casement.*` | Casement Windows | 24 | Steel, aluminum, teak & peeling-paint wood (single/double/triple/tall — open & closed variants), stained-glass haveli & transom combos |
| `windows.arch.*` | Arched Windows (with Keystone) | 22 | Semicircular sandstone with keystone/voussoirs, pointed Mughal, cusped Rajasthani, twin/triple arcades, fanlights, stained glass, arched shutters |
| `windows.fixed.*` | Fixed, Mesh+Glass & Grilled Planter Windows | 18 | Shopfronts, clerestory ribbons, colonial 9-lite, corner L-shape, mesh+glass twin/triple combos, safety-grilled windows with terracotta marigold planters |
| `windows.sliding.*` | Sliding Windows | 16 | 2-track & 3-track aluminum & UPVC, mosquito-mesh track, 4-panel wide, tall balcony, tinted office, dusty weathered Jaipur sliders |
| `windows.bay.*` | Bay Windows | 16 | 3-sided angled (UPVC/alu/teak/sandstone), 5-sided living room, box bay, corner bay, chajja-roofed, safety-grilled & planter-box bays |
| `windows.louver.*` | Louvered Ventilators & Windows | 12 | 4/6/8-blade angled glass louvers (frosted/reeded/tinted), stairwell tall, bathroom high grilled, colonial wooden louvers |
| `windows.chajja.*` | Window Chajjas (Sunshades) | 12 | Flat & sloped RCC concrete, carved sandstone on brackets, Jaipur pink scalloped, corrugated rusted/worn makeshift, terracotta canopy |
| `windows.ac.*` | Window AC Units, Cages & Drip Pipes | 11 | 1.5-ton standard & sun-yellowed aged units, welded MS grill cages, PVC drip pipes/hoses, galvanized/painted sun-hoods, wood sleeve, dual-stacked |
| `windows.glassblock.*` | Glass-Block Panels | 10 | 4×4 clear/aqua/amber, 2×6 & 3×7 stairwell tall, 6×3 wide, 3×3 kitchen/frosted, sandstone & aluminum framed |
| `windows.sill.*` | Window Sills | 10 | Makrana marble (narrow/std/wide/stepped), Kota slate, moulded & corbelled Jaipur/red sandstone, concrete drip sill |
| `windows.planter.*` | Sill Planter Boxes | 10 | Terracotta marigold troughs & trios, painted concrete, wrought-iron cradles, teak wood boxes, plastic tubs |
| `windows.lintel.*` | Window Lintels | 8 | Cast concrete, carved & red sandstone, arched/plaster keystones, plaster drip-mold, heritage timber beam |
| `windows.exhaust.*` | Exhaust Fan Window Mounts | 8 | Round metal kitchen fans, louvered bathroom plastic, commercial shop fan with wire cage & rain hood, ventilator combos |
| `windows.security.*` | Glass-Shard Wall/Ledge Security Tops | 6 | Embedded green/amber/clear glass shards in straight (1m/2m), corner, stepped & pink-plaster wall coping strips |
| **TOTAL** | **All 6 Scope Groups (18 Subfamilies)** | **360** | **100% pass QA (0 errors, 0 warnings); avg 4.3 Jaipur color variants/object** |

## Triangle Stats & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| Average tris | 237.2 | 102.7 | 51.9 |
| Min tris | 52 | 16 | 12 |
| Max tris | 1,528 | 460 | 174 |

| Class | Count | Share | Notes |
|---|---:|---:|---|
| `class:default` | 204 | 56.7% | ≤350 / ≤140 / ≤60 tris |
| `class:detail` | 141 | 39.2% | ≤1200 / ≤450 / ≤180 tris (open casements, bays, arches, jharokhas, multi-bay jaalis) |
| `class:vegetation` | 12 | 3.3% | ≤800 / ≤300 / ≤100 tris (grilled planter windows & lush terracotta marigold sill planters) |
| `class:hero` | 3 | 0.8% | `windows.jharokha.hero_double_bangaldar.a`, `windows.jharokha.hero_triple_sandstone.a`, `windows.jharokha.hero_triple_stained_glass.a` (all justified in `notes`) |

## Texture Count & Method Split

- **Total new textures in `public/assets/objects/tex/windows/`:** **53** (all 64×64 PNG, **0 errors, 0 warnings**, **0 unused textures**).
- **SVG (`tools/textures/svg2png.py`):** **41 textures** (19 crisp alpha-cutout jaali lattices + 1 opaque stained-glass jaali inlay, 10 alpha-cutout grill/mesh/collapsible-gate maps, 11 shutters/glass-block/frosted/dusty-glass/louver/AC-grille/exhaust-blade/foliage maps).
- **Pollinations AI (`tools/textures/pollinations.py`):** **12 organic material textures** (`sandstone_jaipur_a`, `sandstone_red_a`, `plaster_worn_cream_a`, `marble_makrana_a`, `slate_kota_a`, `teak_weathered_a`, `wood_painted_peeling_a`, `aluminum_anodized_a`, `metal_painted_worn_a`, `concrete_weathered_a`, `terracotta_pot_a`, `ac_casing_aged_a`).
- **Rate-limit notes:** 10 of 12 AI textures generated on primary `microsoft/mai-image-2.7-flash` (~13–19s each); 2 fell back cleanly to `black-forest-labs/flux.2-klein-4b` on HTTP 429 (`terracotta_pot_a`, `ac_casing_aged_a`). `ac_casing_aged_a` was regenerated once after visual contact-sheet inspection caught a white border on the first seed (`3112` -> `3199`).

## Visual QA Screenshots (`research/qa/part1-windows/`)

1. `research/qa/part1-windows/01_jaali_star8_day.png` — Arched 8-point star sandstone jaali (DAY, LOD0, bbox + 1m cube)
2. `research/qa/part1-windows/02_jaali_star8_lod2.png` — Arched 8-point star sandstone jaali (DAY, LOD2 silhouette check)
3. `research/qa/part1-windows/03_jaali_stained_night.png` — Colored stained-glass inlay jaali (NIGHT, LOD0 emissive glow)
4. `research/qa/part1-windows/04_jaali_concrete_breeze_golden.png` — 3×3 modern concrete breeze-block jaali (GOLDEN, LOD0)
5. `research/qa/part1-windows/05_jharokha_hero_golden.png` — Triple-bay stained-glass residential jharokha (GOLDEN, LOD0)
6. `research/qa/part1-windows/06_jharokha_hero_lod2.png` — Triple-bay stained-glass jharokha (DAY, LOD2 silhouette check)
7. `research/qa/part1-windows/07_jharokha_pink_day.png` — Jaipur pink plaster residential jharokha with open shutters (DAY, LOD0)
8. `research/qa/part1-windows/08_arch_keystone_golden.png` — Semicircular sandstone arched window with keystone (GOLDEN, LOD0)
9. `research/qa/part1-windows/09_bay_teak_day.png` — Angled colonial teak bay window (DAY, LOD0)
10. `research/qa/part1-windows/10_casement_open_day.png` — Open peeling-paint teak casement window (DAY, LOD0)
11. `research/qa/part1-windows/11_fixed_planter_grill_golden.png` — Safety-grilled window with marigold sill pots (GOLDEN, LOD0)
12. `research/qa/part1-windows/12_shutter_rolling_day.png` — Half-open shop rolling shutter (DAY, LOD0)
13. `research/qa/part1-windows/13_ac_cage_drip_day.png` — Window AC unit inside welded MS grill cage (DAY, LOD0)
14. `research/qa/part1-windows/14_batch16_jaali_golden.png` — Batch-16 instanced hex-honeycomb jaali (GOLDEN, LOD1, 10 draw calls, 63 FPS)

## Bugs / Notes on Shared Tools & Environment
- No bugs found in `tools/objects/qa_objects.py`, `tools/objects/build_lods.py`, `tools/objects/build_index.py`, `tools/textures/*`, or `src/game/objects/interpreter.ts`.
- Minor environment note: `next@16.5.1` requires Node `>=20.9.0`; sandbox default `/usr/bin/node` was `v18.20.4`, so gates (`npm run build` & `/objectlab`) were verified using Node `v22.14.0` in `/tmp/node22` without modifying any repo files.
