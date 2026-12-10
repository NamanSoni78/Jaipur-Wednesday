# Part 1 W12: Static Vehicles (`vehicles`) — 185 Objects

Exclusive category: `vehicles` (`public/assets/objects/catalog/vehicles/*.json`, `public/assets/objects/tex/vehicles/*.png`, `research/qa/part1-vehicles/`).

## Gates Checklist

- [x] **`npm run objects:qa -- --category vehicles`** — PASS: `185 recipes — PASS (0 errors), 0 warning(s)`
- [x] **`npm run tex:qa -- --category vehicles`** — PASS: `Summary: 30 file(s), 0 errors, 0 warnings`
- [x] **`python3 tools/objects/build_index.py`** — PASS: `samples 14 objects`, `vehicles 185 objects` (reverted `public/assets/objects/index.json` before commit to avoid cross-PR merge conflicts; orchestrator rebuilds index on merge)
- [x] **`npx tsc --noEmit`** — PASS: `0 errors`
- [x] **`npm run build`** — PASS: `✓ Compiled successfully`, `Generating static pages (5/5)`, `/objectlab` prerendered cleanly (Node v22.14.0)
- [x] **`/objectlab` visual QA** — PASS: 18 headless SwiftShader WebGL screenshots in `research/qa/part1-vehicles/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD1 / LOD2 + `batch=16` instancing (all PNGs `< 120 KB`, zero console/page errors)
- [x] **Hygiene & Scope** — PASS: zero files > 200 KB, zero edits outside exclusive W12 folders

## Object Count by Family

| Family | Coverage Highlights | Count |
| --- | --- | ---: |
| **Three-Wheelers** | Bajaj RE CNG autos (green, closed, dusty, night-lit, black-yellow diesel, school, marigold-decorated, beater), Piaggio Ape cargo (open, crates, cage, tarp, LPG gas cylinders), e-rickshaws (modern, canopy, cargo, dusty), Vikram tempos (passenger, roof rack, goods), Force Trax Toofan, cycle rickshaws (hood, open, decorated, cargo, rusty), ice-cream carts (tricycle & push) | 28 |
| **Two-Wheelers** | Bicycles (gents black/rusty, ladies, kids, MTB, milkman twin-cans, delivery boxes, tiffin, kicked), scooters & mopeds (Activa clean/dusty/basket/delivery, vintage/rusty Chetak w/ rear spare, Vespa retro, electric clean/cargo, maxi-scooter, Luna moped, TVS XL100 cargo), motorcycles (Splendor clean/dusty/milk, 125cc commuter, Royal Enfield Classic/Bullet/Touring/Wedding, faired & naked sports, cruiser, dirt, Rajasthan Police patrol, courier, vintage RX100, electric, rusty beater) | 38 |
| **Cars, SUVs, Vans, Pickups & Jeeps** | Hatchbacks (small/tall/modern/EV/taxi/dusty/beater), sedans (old/new/compact/luxury/taxi/dusty/marigold wedding), Hindustan Ambassador (classic/govt/taxi/vintage) & 1930s Jaipur Vintage Tourer, SUVs & MUVs (compact/midsize/fullsize/VIP/EV/wedding/beater, Ertiga, Innova), vans & pickups (Omni, Eeco, Force Traveller, single/double cab & Bolero Pik-Up), jeeps (Thar hardtop/open, CJ open/soft-top, Commander, wedding jeep), tarp-covered car & rusted wreck | 52 |
| **Commercial & Rural** | Tata Ace mini-trucks (flatbed, highside, box, cage, tarp, tanker, crates, dusty), Tata 407 large pickups, 7m heavy trucks (goods tarp, Rajasthani folk-art truck, open, dusty, tipper empty/loaded, fuel & milk tankers, container, flatbed steel, tow truck, concrete mixer), tractors (standard, canopy, dusty) + trolleys (empty, bricks, sand, water tanker) & implements (rotavator, cultivator), rural carts (bullock carts empty/hay/sacks, Jaipur camel cart), hand carts (thelas empty/iron/canopy/heavy sacks/boxes) & wheelbarrow | 39 |
| **Public, Emergency, Municipal & Heavy** | Buses (JCTSL Jaipur low-floor green, standard, RSRTC, dusty, mini, tourist mini, large & mini yellow school buses), school van, ambulances (108 emergency + van), Rajasthan Police (jeep, PCR van, open Gypsy, troop bus), fire tenders (full + mini), municipal utilities (blue & private water tankers, Swachh Bharat tipper, garbage compactor, road sweeper), heavy machinery & heritage (road rollers, JCB 3DX backhoe, excavator, Hydra crane, warehouse forklift, Amer heritage golf cart) | 28 |
| **Total** | **881 total color/material variants (avg 4.8 variants/object)** | **185** |

## Triangle Stats & Class Mix

| LOD | Average Tris | Max Tris | Max Object |
| --- | ---: | ---: | --- |
| **LOD0** | 557.4 | 1,078 | `vehicles.car.vintage.tourer.a` (`class:hero`) |
| **LOD1** | 343.6 | 530 | `vehicles.car.vintage.tourer.a` (`class:hero`) |
| **LOD2** | 157.0 | 308 | `vehicles.truck.goods.7m.a` (`class:hero`) |

- **`class:default`** (`≤ 350 / 140 / 60`): **16 objects (8.6%)** — lightweight bicycles, Luna moped, empty/iron thelas, tractor implements, tarp-covered car, rusted wreck, wheelbarrow.
- **`class:detail`** (`≤ 1200 / 450 / 180`): **158 objects (85.4%)** — standard road vehicles with curved `extrude` silhouettes, cylindrical wheels with hubs, grilles, RJ14 plates, and emissive lamps.
- **`class:hero`** (`≤ 3000 / 1000 / 350`): **11 objects (5.9%)** — flagship Jaipur landmarks justified in `notes`: `vehicles.car.ambassador.classic.a`, `vehicles.car.sedan.wedding.a`, `vehicles.car.vintage.tourer.a`, `vehicles.truck.goods.7m.a`, `vehicles.truck.goods.art.a`, `vehicles.bus.city.jaipur.a`, `vehicles.bus.school.large.a`, `vehicles.ambulance.108.a`, `vehicles.fire.tender.a`, `vehicles.road.roller.a`, `vehicles.jcb.backhoe.a`.

## Textures (30 Total — 0 QA Errors)

All 30 textures live in `public/assets/objects/tex/vehicles/*.png` (64×64 PNG, 0.3–11.9 KB each).

- **14 SVG-generated textures** (`tools/textures/svg2png.py` — crisp geometric/text/alpha cutouts):
  `cage_mesh_cutout`, `spoke_wheel_cutout` (both RGBA with alpha cutout), `grille_car_a`, `grille_jeep_a`, `grille_truck_a`, `headlight_lens_a`, `taillight_lens_a`, `plate_white_a` (RJ14 private), `plate_yellow_a` (RJ14 commercial), `plate_green_a` (RJ14 EV), `stripe_ambulance_a`, `stripe_jaipur_bus_a`, `stripe_police_a`, `stripe_school_a`.
- **16 Pollinations AI textures** (`tools/textures/pollinations.py` — organic PBR material swatches):
  `auto_canopy_a`, `bullock_wood_a`, `car_paint_dusty_a`, `car_paint_gloss_a`, `car_paint_rust_a`, `chrome_worn_a`, `engine_grime_a`, `marigold_garland_a`, `metal_diamond_plate_a`, `rust_wheelarch_a`, `seat_fabric_a`, `seat_rexine_a`, `tarp_canvas_a`, `tire_tread_a`, `truck_art_a`, `truck_wood_body_a`.
- **Rate-limit & visual QA notes**: Primary model `microsoft/mai-image-2.7-flash` hit HTTP 429 after 1–2 consecutive requests and auto-fell back cleanly to `black-forest-labs/flux.2-klein-4b` (22 total generations, 0 failures). Visual contact-sheet inspection caught 6 initial textures where vehicle nouns caused Flux to render isolated 3D objects; all 6 were regenerated with pure-material macro swatch prompts and verified clean.

## 10 Best `/objectlab` Screenshots

All 18 screenshots + `capture-stats.json` are in `research/qa/part1-vehicles/`:

1. **Jaipur CNG Auto-Rickshaw (DAY, LOD0, bbox + 1m ref cube)** — `research/qa/part1-vehicles/01_auto_cng_day_lod0.png` (1,538 tris, 29 draw calls)
2. **Night-Lit CNG Auto-Rickshaw (NIGHT, LOD0)** — `research/qa/part1-vehicles/02_auto_cng_night_lod0.png` (emissive headlight, indicators, rooftop sign)
3. **Decorated Cycle Rickshaw (GOLDEN, LOD0)** — `research/qa/part1-vehicles/04_cyclerickshaw_decorated_golden.png` (spoked alpha cutout wheels & shadows)
4. **Royal Enfield Classic 350 (DAY, LOD0, bbox)** — `research/qa/part1-vehicles/05_enfield_classic_day_lod0.png` (1,106 tris, tight bbox, spoked wheels)
5. **Jaipur Milkman Bicycle (DAY, LOD0)** — `research/qa/part1-vehicles/07_bicycle_milkman_day_lod0.png` (twin steel milk cans on rear rack)
6. **Marigold Wedding Sedan (DAY, LOD0)** — `research/qa/part1-vehicles/09_sedan_wedding_day_lod0.png` (V-draped hood garlands & rosette)
7. **1930s Jaipur Vintage Tourer (GOLDEN, LOD0)** — `research/qa/part1-vehicles/10_vintage_tourer_golden_lod0.png` (royal burgundy hero tourer, flared fenders)
8. **Rajasthani Folk-Art 7m Goods Truck (GOLDEN, LOD0)** — `research/qa/part1-vehicles/12_truck_art_golden_lod0.png` (ornate crown, folk-art wood cargo box)
9. **108 Emergency Ambulance (NIGHT, LOD0)** — `research/qa/part1-vehicles/15_ambulance_108_night_lod0.png` (glowing red/blue lightbar & rear beacons)
10. **JCB 3DX Backhoe Loader (DAY, LOD0)** — `research/qa/part1-vehicles/16_jcb_backhoe_day_lod0.png` (loader bucket, hydraulic arms, glass cab, backhoe boom)

Additional QA shots included in `research/qa/part1-vehicles/`: `03_auto_cng_lod2.png`, `06_scooter_chetak_golden_lod0.png`, `08_ambassador_taxi_golden_lod0.png`, `11_jeep_thar_day_lod0.png`, `13_tractor_day_lod0.png`, `14_bus_jaipur_day_lod0.png`, `17_batch16_auto_golden.png` (16 instances, 23 draw calls, 64 FPS), `18_truck_art_lod2.png`.

## Bugs / Observations in Shared Tools & Environment (Reported, Not Fixed)

1. **`tools/objects/build_lods.py` volume-threshold drops wheels on extruded-body vehicles**: `build_lods.py` drops parts whose bbox volume is `< 8%` (LOD1) or `< 25%` (LOD2) of the largest part. On vehicles with a unified `extrude` fuselage/body, tires and wheels fall below those thresholds and get stripped at LOD1/LOD2, leaving floating hulls. Worked around locally in our authoring generator (`build_smart_lods`) by explicitly prioritizing structural body + wheels + roof silhouettes while respecting LOD1/LOD2 triangle budgets.
2. **Pollinations `mai-image-2.7-flash` aggressive 429s**: Hit HTTP 429 after 1–2 calls; fallback to `flux.2-klein-4b` worked automatically without failing batches.
3. **Node version requirement vs sandbox default**: Next.js 16.5.1 requires Node `>= 20.9.0` while the sandbox default `/usr/bin/node` is `v18.20.4`; ran `npm run build` and `/objectlab` verification using Node `v22.14.0`.
