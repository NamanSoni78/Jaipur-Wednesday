# Part1 W14: lights — 180 objects

## Gates Checklist
- [x] `npm run objects:qa` — **PASS** (`lights`: **180 objects, 0 errors, 0 warnings**; total catalog: 194 recipes, 0 errors, 0 warnings)
- [x] `npm run tex:qa -- --category lights` — **PASS** (**30 file(s), 0 errors, 0 warnings**; all 64×64px, max 11.8 KB)
- [x] `python3 tools/objects/build_index.py` — **PASS** (`public/assets/objects/index.json` rebuilt: 180 `lights` + 14 `samples` = 194 objects)
- [x] `npx tsc --noEmit` — **PASS** (0 errors)
- [x] `npm run build` — **PASS** (Next.js 16.5.1 production build & static prerender succeeded)
- [x] `/objectlab` visual QA — **16 screenshots** captured in `research/qa/part1-lights/` covering DAY, GOLDEN, NIGHT, LOD0, LOD2, bbox verification, and `batch=16` instancing (16 instances in 10 draw calls @ 57 FPS on SwiftShader).
- [x] Scope & size discipline — zero files outside exclusive folders (`public/assets/objects/catalog/lights/`, `public/assets/objects/tex/lights/`, `public/assets/objects/index.json`, `research/qa/part1-lights/`, `fleet/reports/part1-w14-report.md`); zero files > 200 KB.

## Object Count by Family

| Family | Prefix | Objects | Coverage Highlights |
| --- | --- | ---: | --- |
| Street Lamp Posts Complete | `lights.post.*` | 38 | Cobra LED (3000K warm / 6500K cool / Smart City / weathered), SOX sodium orange (`#ff9c3c`, stepped tubular / swan-neck / RCC / twin / bazaar), halogen flood posts, twin/triple highway & median poles, Old Jaipur heritage cast-iron globe & hex-lantern posts + sandstone chhatri post, integrated/split/twin/park/rural solar poles, mini high-mast towers (4/6-flood, stadium, truss) |
| Lamp Heads (Mountable) | `lights.head.*` | 26 | Cobra & rectangular LED panels, SOX tear-drop & linear sodium heads, vintage enamel & galvanized bowls, opal globe & fluted acorn heads, single & 2×2/3×2 modular floodlight grids, gooseneck/linear/banner/hoarding sign lights |
| Shop & Facade Lighting | `lights.shop.*` | 30 | Backlit signboxes (warm, cool, `CHAI JAIPUR`, `MEDICAL` green-cross blade, vertical lollipop, `OPEN`), colored LED neon borders & Pink City cusped-arch outline, retro bulb marquee strip, awning strips/pendants/spots, architectural facade grazers & heritage uplighters, 4ft/2ft/twin/louvre tube sets (`#f2f5ea`), wall/hanging/twinspot emergency `EXIT` units, jewellery showcase bars/pucks/goosenecks |
| Wall & Entry Lights | `lights.wall.*` | 34 | Gate pillar lamps (brass jaali, steel, Jaipur blue-pottery ceramic, opal globe, pagoda, carved pink sandstone), wall brackets (hanging lantern, uplight, downlight, swan enamel, wire-caged bulkhead, glass cylinder, jharokha sconce, coach lantern), door-frame warm/RGB strings, Indian angled Bakelite batten holders, CFL/zero-watt/caged bulbs, red temple shrine lamps (`#ff3828`) & mini deepstambh, stair lights, garden bollards (modern, square, heritage, sandstone, solar), step markers |
| Festive & Cultural | `lights.festive.*` | 34 | Catenary warm/RGB/double/bazaar fairy loops, Diwali waterfall curtain, pillar spiral, marigold-LED toran, LED rope coils/parapet/arch/8-point star, earthen/painted/brass diyas, 5-diya parapet row, 7-diya brass thali, 9-diya Jaipur rangoli mandala, 3-tier Samai stand, matka-diya, 3D star/hex/globe/bandhani/cluster paper kandils, hurricane kerosene laltain & brass/iron lanterns, illuminated Mangal Kalash & shaadi pedestal, hoarding focus bars, 3.6m Diwali/shaadi welcome light-gate arch |
| Work Lights | `lights.work.*` | 18 | Single/dual/LED construction tripods, caged H-stand floor flood, mechanic clamp lamp, shaadi bamboo poles (top flood, sagging bulb string, tied 4ft tube, triple cluster, red-cloth fairy spiral), marquee Edison/caged/enamel/vertical bulb chains, 4.7m mobile diesel-generator 4-flood light tower, portable generator twin-flood mast, amber warning beacon & road barricade flasher |
| **Total** | `lights.*` | **180** | **100% carry `anchors.lightEmit` inside bbox and preserve emissive glow across LOD0/LOD1/LOD2** |

## Geometry, Triangle & Class Stats

- **Class Mix (180 objects):**
  - `class:default`: **113** (62.8%)
  - `class:detail`: **62** (34.4%)
  - `class:hero`: **5** (2.8% — all justified in `notes`: `lights.post.heritage.globe.triple.a`, `lights.post.heritage.chhatri.a`, `lights.post.highmast.mini.6.a`, `lights.festive.arch.gate.a`, `lights.work.tower.mobile.a`)
- **Triangle Counts:**
  - **LOD0:** avg **222.2** tris, max **1,136** tris
  - **LOD1:** avg **105.9** tris, max **486** tris
  - **LOD2:** avg **50.3** tris, max **180** tris
- **Night Emissive Calibration:**
  - SOX sodium `#ff9c3c` (intensity 3.2), warm LED `#ffd9a0` (2.6–2.9), cool LED `#cfe0ff` (2.7–3.6), fluorescent/LED tubes `#f2f5ea` (2.5–2.7), diya flame `#ff8a24` (3.4–3.6), temple red `#ff3828` (3.0–3.1), emergency EXIT `#32e868` (2.4).
  - Emissive lenses are modeled as 3D slabs/globes proud of housings so night bloom catches them from both street-level grazing angles and below.

## Textures (30 files, 0 errors, 0 warnings)

- **SVG Rasterized (`tools/textures/svg2png.py`, 16 files, 64×64px):**
  `bollard_slat_cutout`, `flood_reflector_a`, `glass_frosted_a`, `glass_ribbed_a`, `kandil_pattern_a`, `lantern_jaali_cutout`, `led_matrix_cool_a`, `led_matrix_warm_a`, `rangoli_floor_a`, `sign_chai_box_a`, `sign_exit_green_a`, `sign_medical_box_a`, `sign_open_neon_a`, `solar_panel_a`, `tube_louvre_a`, `wire_cage_cutout` (includes 3 true-alpha `*_cutout` maps).
- **Pollinations AI (`tools/textures/pollinations.py`, 14 files, 64×64px):**
  `bamboo_weathered_a`, `brass_aged_a`, `cast_iron_heritage_a`, `ceramic_glazed_a`, `concrete_plinth_a`, `copper_patina_a`, `enamel_vintage_a`, `fabric_lantern_a`, `galvanized_pole_a`, `paint_yellow_work_a`, `rust_dark_iron_a`, `sox_amber_glass_a`, `stone_carved_a`, `terracotta_diya_a`.
- **Visual Audit & Rate-Limit Notes:**
  - All 30 textures were inspected on a contact sheet. Three initial AI generations (`concrete_plinth_a`, `enamel_vintage_a`, `sox_amber_glass_a`) exhibited object-on-white silhouettes or circular borders and were regenerated with tighter orthographic full-frame prompts until verified seamless.
  - Pollinations `mai-image-2.7-flash` returned intermittent HTTP 429 during the 14-job batch; `pollinations.py` cleanly fell back to `black-forest-labs/flux.2-klein-4b` with 100% completion (14/14 ok).

## 10 Best `/objectlab` Screenshots (`research/qa/part1-lights/`)

1. `01-post-heritage-triple-night.png` — Badi Chaupar Royal Triple-Globe Candelabra Post (NIGHT, LOD0)
2. `02-post-heritage-triple-day.png` — Badi Chaupar Triple-Globe Post with bbox overlay (DAY, LOD0)
3. `03-post-heritage-triple-lod2.png` — Triple-Globe Post LOD2 silhouette & preserved night glow (NIGHT, LOD2)
4. `04-post-heritage-chhatri-golden.png` — Jaipur Sandstone Chhatri-Dome Heritage Lamp Post (GOLDEN, LOD0)
5. `05-post-sodium-classic-night.png` — Classic Stepped Tubular SOX Sodium Street Pole `#ff9c3c` (NIGHT, LOD0)
6. `06-post-solar-split-day.png` — Split Solar Street Pole with PV panel, battery box & tight bbox (DAY, LOD0)
7. `11-wall-pillar-sandstone-night.png` — Carved Jaipur Sandstone Jharokha Gate-Pillar Lamp (NIGHT, LOD0)
8. `13-festive-diya-rangoli-night.png` — Jaipur Festive Rangoli Mandala with 9 Lit Diyas (NIGHT, LOD0)
9. `14-festive-arch-gate-night.png` — Rajasthani Diwali & Shaadi Welcome Light-Gate Arch (NIGHT, LOD0)
10. `16-batch16-heritage-globe-night.png` — 16 Instanced Johari Bazaar Twin-Globe Posts in 10 draw calls (NIGHT, LOD1, `batch=16`)

*(6 additional QA shots also included: `07-post-highmast-6-night`, `08-head-sox-teardrop-night`, `09-shop-signbox-chai-night`, `10-shop-neon-arch-night`, `12-wall-temple-red-night`, `15-work-tower-mobile-night`, plus `capture-stats.json`.)*

## Shared Tools / Spec Observations (reported, not modified)

1. **`tools/objects/build_lods.py` drops small emissive lenses on tall poles:** Its volume-based LOD2 filter (`< 25%` of max part volume) strips small emissive lens slabs/globes from 6–14m poles, turning distant streetlights dark at LOD2. Workaround: authored light-preserving `lod1`/`lod2` arrays directly in every `lights.*` recipe so emissive heads survive into LOD2 within budget.
2. **`src/game/objects/interpreter.ts` emissive on textured signboxes:** `emissive` applies a uniform additive color without `emissiveMap`, so high `emissiveIntensity` (> 1.5) washes out dark lettering on textured acrylic signboxes (e.g. `CHAI JAIPUR`) at night. Supporting optional `emissiveMap` (reusing `map`) in `interpreter.ts` would let backlit signbox text stay razor-sharp at night while glowing.
