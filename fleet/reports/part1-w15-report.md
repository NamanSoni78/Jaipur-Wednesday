# Part1 W15: signage — 210 objects

Work Order 15 of 22 (**Signage & Graphics**, exclusive category `signage`) for **Jaipur Wednesday**.

## 1. Gates Checklist (All Green)

- [x] `npm run objects:qa -- --category signage` — **210/210 PASS (0 errors, 0 warnings)**
- [x] `npm run tex:qa -- --category signage` — **150 files, 0 errors** (103 `W-128` warnings on text-heavy sign faces, justified in recipe `notes` for crisp small-text legibility at street distance)
- [x] `python3 tools/objects/build_index.py` — **224 total objects** (`14 samples + 210 signage`, 0 skipped)
- [x] `npx tsc --noEmit` — **0 errors**
- [x] `npm run build` — **PASS** (Next.js 16.5.1 production build, `/`, `/_not-found`, `/objectlab` prerendered)
- [x] `/objectlab` visual QA — **14 screenshots** in `research/qa/part1-signage/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD2 + batch-16 instancing (**0 console errors**, 0 files > 200 KB)

## 2. Object Count by Family (210 Total)

| Family | Prefix | Objects | Highlights |
| :--- | :--- | ---: | :--- |
| **Shop Boards** | `signage.shop.*` | 44 | Hand-painted bazaar boards (`SHREE BALAJI KIRANA`, `JAIPUR SWEETS`, `CUTTING & SHAVING SALOON`, etc.), gradient flex-prints + torn variant, emissive LED & scroll boards, glow-sign frames (incl. broken/flickering), projecting blades, Jaipur pink old-city arched boards, painted-on-wall signs |
| **Hoardings & Billboards** | `signage.hoarding.*` | 34 | Empty steel truss skeleton frames (small/med/large/rooftop), flex skins (`2/3 BHK`, `ADMISSION OPEN`, bridal sarees, jewellery, 5G telecom, hospital, furniture, torn flex), unipoles (single, double-sided hero, lit, mini, bare pole), rooftop mega/lit/weathered billboards, wall-painted ads (cement, vintage cola, tractor, tea, paint, mobile, faded), pole kiosks, standees, mall totem |
| **Posters & Decals** | `signage.poster.*` | 34 | Bollywood movie posters (4 Pollinations AI art posters + strip + illuminated cinema marquee lightbox), devotional posters (2 AI fluorescent deity posters + Jagrata), political posters & banners (generic lotus/hand/elephant symbols), street flyers (`TO-LET`, `SSC/BANK PO` coaching, tiffin service, sale/50% off, lost dog, plumber, packers & movers), paan-stained posters & splatter decal, 3 overlapping torn-poster alpha-cutout layers + pillar wrap, notice boards |
| **Regulatory & Info** | `signage.reg.*` | 40 | Full Indian IRC traffic sign set (octagonal STOP, triangular Give Way / School / Pedestrian / Cattle / Roundabout / Speed Bump, circular No Entry / Speed 40 / Speed 60 / No U-Turn / No Parking / No Horn / Weight Limit / One-Way / Left Turn, dual-pole & overhead highway gantry), municipal blue & old-city yellow street nameplates + cross-post & heritage directional signs, Jaipur Metro info totem, bus stop pole & route board, NH/SH milestones, house numbers, ward/zone boards, tow-away & CCTV/HV warnings |
| **Nameplates & Business** | `signage.biz.*` | 34 | Engraved brass, printed/backlit acrylic, Makrana marble & carved wood nameplates, doctor/dental/CA/advocate/pathology lab boards, clinic timings, bank ATM fascias & blade, yellow Xerox/STD/e-Mitra/CSC/cyber cafe/money transfer boards, hanging Open/Closed flaps & LED open sign, Push/Pull door plate, building directory, countertop UPI QR stand, hand-written dark-board rate lists (chai stall, dhaba A-frame menu, barber, juice, ironing) |
| **Wall Art & Civic Graphics** | `signage.wallart.*` | 24 | Painted cinema hoardings & standee cutout, Jaipur Meena folk murals (peacock, elephant, floral, arch), traditional Rajasthani Mandana wall art, fading vintage wall ads, Jaipur street graffiti & stencil, government civic boards (Swachh Bharat, Save Water, Plant Trees, Wear Helmet, UNESCO Heritage, generic scheme), school mural, walled-city heritage map chhatri kiosk, park map & milestone distance board |
| **Total** | `signage.*` | **210** | All 6 brief families covered; 3–4 color/wear variants per object (avg **3.21**) |

## 3. Triangle Budgets & Class Mix

- **Class Mix:** `class:default`: **145** (69.0%) | `class:detail`: **60** (28.6%) | `class:hero`: **5** (2.4%)
- **Hero Objects (all justified in `notes`):**
  - `signage.hoarding.rooftop.mega.a` (rooftop mega billboard with rear truss, floodlight booms & catwalk railing)
  - `signage.hoarding.unipole.double.a` (double-sided highway unipole landmark with 8 overhead floodlights)
  - `signage.reg.traffic.gantry.a` (full-width arterial highway overhead truss gantry)
  - `signage.shop.arch.heritage.a` (Jaipur Pink City scalloped heritage arched shopfront fascia)
  - `signage.wallart.map.walledcity.a` (Pink City chhatri-roofed sandstone heritage map kiosk)
- **Triangle Stats across 210 recipes:**
  - **LOD0:** avg **117.9** tris (min 6, max 430)
  - **LOD1:** avg **39.4** tris (min 4, max 114)
  - **LOD2:** avg **20.7** tris (min 2, max 100)

## 4. Textures (150 Total)

- **SVG-rendered (132 PNGs via `tools/textures/svg2png.py`):**
  - 103 crisp 128×128px text-heavy shop boards, hoardings, street signs, rate lists, business plates, and civic boards (auto-fit text scaling to prevent edge clipping).
  - 25 crisp 64×64px IRC traffic symbols, milestones, house numbers, UPI QR, notice board, and Mandana geometry.
  - 4 RGBA alpha-cutout 64×64px decals (`poster_torn_a/b/c_cutout.png`, `paan_splatter_cutout.png`).
- **Pollinations AI-generated (18 PNGs at 64×64px via `tools/textures/pollinations.py`):**
  - 9 art textures: 4 Bollywood movie posters (`art_movie_action_a`, `art_movie_romance_a`, `art_movie_retro_a`, `art_movie_drama_a`), 2 fluorescent devotional posters (`art_devotional_a/b`), 2 Meena folk murals (`art_meena_peacock_a`, `art_meena_elephant_a`), 1 street mural (`art_street_mural_a`).
  - 9 weathered PBR surface textures: `mat_brass_aged_a`, `mat_concrete_base_a`, `mat_cork_board_a`, `mat_granite_black_a`, `mat_marble_makrana_a`, `mat_plaster_aged_a`, `mat_rust_truss_a`, `mat_tin_weathered_a`, `mat_wood_frame_a`.
- **Rate-limit / fallback notes:** `microsoft/mai-image-2.7-flash` returned HTTP 429 during parallel fleet activity, falling back automatically to `black-forest-labs/flux.2-klein-4b`. All 18 AI textures were visually audited via contact sheet (`art_movie_retro_a` was regenerated with seed `1599` to eliminate garbled lettering).

## 5. Visual QA Evidence (`research/qa/part1-signage/`)

Captured via headless Chromium + SwiftShader WebGL against `http://127.0.0.1:3000/objectlab` (`capture_signage.mjs`, 0 console errors):

| Screenshot | Object | Lighting / LOD | Rendered Stats |
| :--- | :--- | :--- | :--- |
| `01-shop-kirana-day-lod0.png` | `signage.shop.kirana.a` | DAY / LOD0 (`bbox=1&refcube=1`) | 322 tris, 10 calls, 37 FPS |
| `02-shop-arch-heritage-golden-lod0.png` | `signage.shop.arch.heritage.a` | GOLDEN / LOD0 | 678 tris, 10 calls, 51 FPS |
| `03-shop-led-pharmacy-night-lod0.png` | `signage.shop.led.pharmacy.a` | NIGHT / LOD0 | 222 tris, 8 calls, 48 FPS |
| `04-shop-flex-mobile-night-lod0.png` | `signage.shop.flex.mobile.a` | NIGHT / LOD0 | 326 tris, 10 calls, 54 FPS |
| `05-hoarding-unipole-double-golden-lod0.png` | `signage.hoarding.unipole.double.a` | GOLDEN / LOD0 | 498 tris, 10 calls, 50 FPS |
| `06-hoarding-rooftop-mega-night-lod0.png` | `signage.hoarding.rooftop.mega.a` | NIGHT / LOD0 | 582 tris, 8 calls, 50 FPS |
| `07-poster-torn-layer-day-lod0.png` | `signage.poster.torn.layer.b` | DAY / LOD0 | 18 tris, 8 calls, 53 FPS |
| `08-poster-movie-display-night-lod0.png` | `signage.poster.movie.display.a` | NIGHT / LOD0 | 706 tris, 10 calls, 49 FPS |
| `09-reg-traffic-stop-day-lod0.png` | `signage.reg.traffic.stop.a` | DAY / LOD0 (`bbox=1`) | 430 tris, 13 calls, 46 FPS |
| `10-reg-traffic-cattle-golden-lod0.png` | `signage.reg.traffic.cattle.a` | GOLDEN / LOD0 | 390 tris, 12 calls, 48 FPS |
| `11-reg-gantry-day-lod0.png` | `signage.reg.traffic.gantry.a` | DAY / LOD0 | 670 tris, 10 calls, 49 FPS |
| `12-biz-menu-dhaba-golden-lod0.png` | `signage.biz.menu.dhaba.a` | GOLDEN / LOD0 | 250 tris, 8 calls, 49 FPS |
| `13-wallart-map-kiosk-night-lod0.png` | `signage.wallart.map.walledcity.a` | NIGHT / LOD0 | 410 tris, 12 calls, 59 FPS |
| `14-batch16-shop-lod2.png` | `signage.shop.kirana.a` | DAY / LOD2 (`batch=16`) | 1,218 tris, 8 calls, 16 instances, 48 FPS |

## 6. Shared Tool / Renderer Issues Observed (Not Modified — Out of Scope)

1. **`src/game/objects/interpreter.ts` (flat `emissive` washout on textured faces):** When a recipe material defines both `tex` and `emissive`, the Three.js `MeshStandardMaterial` receives flat `emissive` without binding `emissiveMap` to `map`. At `emissiveIntensity >= 1.2`, this washes out SVG text and artwork on backlit/LED sign faces into solid pale color. **Workaround applied in `signage` recipes:** lowered `emissiveIntensity` to `0.14` (`0.08` for broken signs) on all 31 textured emissive faces while keeping untextured LED strips and floodlight bulbs at `2.2–2.6` so signage remains crisp and self-illuminated at night. Binding `emissiveMap = map` when both `tex` and `emissive` are set would allow higher backlit bloom in Part 2.
2. **`tools/textures/pollinations.py` (`IncompleteRead` crash):** `_post_generation()` calls `resp.read()` without catching `http.client.IncompleteRead`, terminating batch jobs on truncated upstream responses instead of retrying/falling back.
