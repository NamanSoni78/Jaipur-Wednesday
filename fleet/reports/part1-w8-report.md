# Part 1 — Work Order 8 Report: `decor` (Interior Decor, Textiles & Electronics)

- **Branch:** `part1/w8`
- **Category:** `decor` (`public/assets/objects/catalog/decor/`, `public/assets/objects/tex/decor/`)
- **Total Objects Shipped:** **397** (minimum target: 350)
- **Total Color/Finish Variants:** **1,398** (3–5 per object, avg 3.52)
- **Total Custom Textures:** **54** (30 SVG + 24 Pollinations AI, all 64×64, 0 errors, 0 warnings)
- **QA Evidence:** 14 verified `/objectlab` renders in `research/qa/part1-decor/` (day, golden, night, LOD0, LOD2, bbox, and batch-16 instanced)

---

## 1) Gates Checklist (All Green)

- [x] **`npm run objects:qa`** — **PASS**: `decor: 397 objects, 0 errors, 0 warnings` (overall `411 recipes — PASS (0 errors), 0 warning(s)`)
- [x] **`npm run tex:qa`** — **PASS**: `decor: 54 file(s), 0 errors, 0 warnings` (overall `71 file(s), 0 errors, 2 warning(s)` — the 2 warnings are pre-existing 128px `samples/shop_sign_*.png`)
- [x] **`python3 tools/objects/build_index.py`** — **PASS**: indexed 397 `decor` + 14 `samples` = 411 objects cleanly (reverted `public/assets/objects/index.json` before commit per `fleet/part1/README.md` merge order and 200 KB file-size limit)
- [x] **`npx tsc --noEmit`** — **PASS**: 0 errors
- [x] **`npm run build`** — **PASS**: Next.js 16.5.1 (Turbopack) production build succeeded, static routes `/`, `/_not-found`, `/objectlab` prerendered cleanly
- [x] **`/objectlab` visual QA** — **PASS**: 14 screenshots captured via headless Chromium (SwiftShader WebGL) across DAY / GOLDEN / NIGHT × LOD0 / LOD2 + batch-16 instancing (16 fans in 6 draw calls @ 46 FPS), all PNGs 104–169 KB (≤200 KB)
- [x] **Repo hygiene** — **PASS**: 0 files >200 KB staged, 0 forbidden files modified, no `.next/` or `node_modules/` committed

---

## 2) Object Count by Family (397 Total)

| Family Group | Sub-Family (`decor.<prefix>.*`) | Count | Highlights |
|---|---|---:|---|
| **Wall Art & Clocks** | `painting` | 18 | Pichwai lotus, Phad scroll, Mughal miniature, Ganesha devotional, haveli triptych, oval baroque |
| | `photoframe` | 16 | Staircase 3- and 5-frame clusters, 7-frame family cluster, 9-frame memory wall, brass filigree, sepia oval |
| | `clock` | 12 | Ajanta round, pendulum gold, cuckoo wood, railway brass, retro sunburst, digital LED, twin-bell alarm |
| | `calendar` | 10 | Deity wall, scenic shop, Panchang scroll, 3-month office, perpetual blocks, desk flip |
| | `certificate` | 8 | Shop license, university diploma, ISO trade, award plaque, heritage tin, notice board |
| | `mirror` | 8 | Jharokha arch, haveli shutter, blue pottery, brass sunburst, scalloped antique, tabletop vanity |
| | `wallprop` | 8 | Blue pottery & hammered brass plates, plate trio, terracotta mask, brass key rack, welcome plaque |
| **Interior Lighting** | `lamp.table` | 16 | Brass Rajasthani, Jaipur blue pottery, brass lotus, jaali lantern, banker's green, gooseneck study, oil chimney |
| | `lamp.wall` | 16 | Diwali garland, fairy curtain, hurricane lantern, hanging jaali, bakelite bulb, 0-watt red/bluegreen, 2ft/4ft tubelights |
| | `lamp.floor` | 10 | Rajasthani pillar, triple globe, arched chrome, brass torchiere, tripod teak, bamboo column |
| | `diya` | 10 | Five-tier deepstambh, brass peacock, akhand jyoti, panch aarti, festive 5-diya tray, terracotta single, agarbatti holder |
| **Ceiling & Portable Fans** | `fan.ceiling` | 18 | Crompton 1200mm (fresh & dusty), Usha vintage, Orient ribbed, brass chandelier 3-lamp, tulip dome light, haveli long-drop, BLDC LED ring, walnut/copper 4-blade, wall regulator box |
| | `fan.portable` | 10 | Pedestal stand, wall oscillating, vintage table, kitchen/bath/industrial exhaust fans, retro box, rechargeable mini |
| **Electronics & Cooling** | `utility` | 22 | Kent-style RO purifiers, AC/TV/mainline stabilizers, single/dual battery inverter trolleys, dual/quad WiFi routers, fiber ONT, CCTV NVR + monitor, 4/6-way extension boards, charging phones, MCB box, wire coil |
| | `appliance` | 16 | Mixer-grinder & chutney jar, wet grinder, Bajaj dry/steam irons, induction plate, microwave, 2/4-slice toasters, rice cooker, electric kettle, oil/quartz room heaters |
| | `cooling` | 16 | Galvanized & rusted desert coolers on caster legs, plastic/tower/table/window coolers, 1/1.5/2-ton & yellowed split ACs, window AC, ceiling cassette, pipe conduit, remote cradle |
| | `tv` | 14 | 14"/21"/29" CRT TVs (on/off/wooden shutter with rabbit-ear antennas & rotary dials), 32"/43"/55" LED TVs (stand/wall/dust-cover) |
| | `av` | 14 | Transistor & pocket radios, tape deck, boombox, DVD player, set-top box, 2.1 home theater, soundbars, tower speakers, turntable, remote caddy |
| **Interior Textiles** | `curtain` | 16 | Sanganeri floral, Bandhani door, brocade festive, velvet heritage, cotton floor/window, sheer voile, bamboo chicks (down/rolled), beaded doorway, pelmet valance, dusty summer |
| | `rug` | 14 | Persian (large/medium/bedside), flatweave dhurries (large/runner/folded), jute (round/oval/rect), Sanganeri cotton, patchwork, shaggy, rolled carpet |
| | `cushion` | 12 | Baithak floor seating set, diwan 5-pile, sofa 3-pile, bolsters (single/pair), velvet pouf, floor gaddi, Bandhani/Sanganeri/patchwork squares |
| | `linen` | 12 | Folded bedsheet stacks (3/5), Jaipuri razai quilts (single/double), bistar roll, brocade/Sanganeri table runners, round/rect tablecloths, sofa throw, towel stack |
| | `hanging` | 12 | Marigold & embroidered fabric torans (standard/wide), Pichwai cloth, Bandhani & patchwork tapestries, macrame wall hanging, temple parda, bunting banner |
| | `mat` | 9 | Chataai mats (flat/family/rolled), coir/rubber/halfmoon doormats, pooja asan, bath cotton, kitchen grass |
| **Devotional & Showpieces** | `devotional` | 18 | Brass Ganesh/Lakshmi-Ganesh/Shivling murtis, brass/steel aarti thalis, copper/coconut kalash, brass bell, camphor/loban burners, shankh conch, garland photo frame, 3/5-tier golu steps, agarbatti box & stand |
| | `showpiece` | 14 | Brass elephant pair/single, brass camel & peacock, Jaipur kathputli puppets, Taj Mahal replica, world globe, laughing Buddha, wooden boat/owl, trophy cup/shield/trio, crystal prism |
| | `mandir` | 10 | **Grand Haveli Floor Mandir (`class:hero`)**, Makrana marble, Jaipur pink wood, carved teak tabletop, cabinet floor, brass arch, corner wall, wall shelf, compact folding, marble chowki |
| | `vase` | 10 | Jaipur blue pottery tall & jar, brass surahi, copper amphora, carved marble, terracotta floor/mini, fluted/bud glass, turned wood |
| | `books` | 10 | Red-cloth Bahi Khata ledgers, encyclopaedia set, shelf rows (straight/tilted/bookends), stacks (4/7), open book, magazine rack, newspaper bundle |
| | `potplant` | 10 | Brass urli bowl with floating marigolds, blue pottery succulent, clay money plant, ceramic snake plant, peace lily, terracotta bonsai, glass bottle pothos, macrame hanger, jade desk, mini cactus |
| **Kitchen-Adjacent Decor** | `tableware` | 8 | Milton-style insulated casseroles (single & 3-piece set), steel vacuum flask, vintage thermos, 4-tier tiffin dabba, brass jug & tray, tea set tray, displayed dinner set |
| **TOTAL** | **31 sub-families** | **397** | **All 8 brief groups covered** |

---

## 3) Triangle Stats & Class Mix

### Triangle Budgets & Actuals (across all 397 `decor` recipes)

| LOD | Min Tris | Avg Tris | Max Tris |
|---|---:|---:|---:|
| **LOD0** | 12 | **190.6** | 936 (`decor.clock.retro_sunburst`, `class:detail` budget 1200) |
| **LOD1** | 2 | **53.2** | 310 (`decor.photoframe.staircase_5`, `class:detail` budget 450) |
| **LOD2** | 2 | **24.8** | 160 (`decor.mirror.brass_sunburst`, `class:detail` budget 180) |

### Class Mix

| Class | Count | Share | Notes |
|---|---:|---:|---|
| `class:default` | 303 | 76.3% | Standard interior props, lamps, fans, electronics, rugs, linens, vases, books |
| `class:detail` | 84 | 21.2% | Multi-frame gallery sets, ornate clocks/mirrors, chandelier/4-blade fans, coolers, mandirs, multi-tier diyas |
| `class:vegetation` | 9 | 2.3% | Small indoor potted plants on tables/shelves using `decor/indoor_leaf_cutout` alpha cards |
| `class:hero` | 1 | 0.3% | `decor.mandir.haveli_grand_hero` (866/84/20 tris) — centerpiece multi-tier carved Rajasthani haveli floor mandir with flanking chhatri domes, brass bells, brocade sanctum, and emissive diya (justified in `notes`) |

---

## 4) Texture Inventory (54 Custom PNGs)

- **Location:** `public/assets/objects/tex/decor/*.png`
- **Resolution & Size:** All 54 files are 64×64 px; max file size 12.0 KB, total 310.2 KB.
- **QA:** `python3 tools/textures/qa_textures.py --category decor` → **54 file(s), 0 errors, 0 warnings**.
- **Method Split:**
  - **30 SVG textures** (`tools/textures/svg2png.py`): crisp geometric patterns, appliance/electronics faces, clock dials, calendars, certificates, rugs/mats, and **6 alpha-cutout RGBA PNGs** (`fairy_lights_cutout`, `fan_grille_cutout`, `indoor_leaf_cutout`, `mandir_arch_cutout`, `toran_fabric_cutout`, `toran_marigold_cutout`).
  - **24 Pollinations AI textures** (`tools/textures/pollinations.py`): Rajasthani paintings (`art_pichwai_a`, `art_phad_a`, `art_deity_ganesh`, `art_landscape_a`, `art_abstract_a`), family photos (`photo_family_color`, `photo_family_sepia`), Jaipur textiles (`fabric_sanganeri_a`, `fabric_bandhani_a`, `fabric_brocade_a`, `fabric_patchwork_a`, `fabric_razai_a`, `fabric_velvet_a`, `rug_persian_a`, `rug_jute_a`), and organic materials (`wood_sheesham_a`, `brass_hammered_a`, `ceramic_blue_jaipur`, `marble_makrana_a`, `terracotta_a`, `mirror_antique_a`, `lampshade_linen_a`, `metal_dusty_fan`, `plastic_dark_elec`).
- **Rate-Limit & QA Notes:**
  - During the 24-job Pollinations batch, primary model `microsoft/mai-image-2.7-flash` hit HTTP 429 on 14/24 jobs and automatically fell back to `black-forest-labs/flux.2-klein-4b` (24/24 succeeded).
  - Visual contact-sheet inspection caught 2 bad AI textures (`metal_dusty_fan` and `plastic_dark_elec` initially depicted standalone objects on a white backdrop); both were regenerated with macro flat-surface prompts on `mai-image-2.7-flash` and re-verified clean.

---

## 5) 10 Best `/objectlab` QA Screenshots

All 14 captures (including stats in `research/qa/part1-decor/capture-stats.json`) live under `research/qa/part1-decor/`:

1. `research/qa/part1-decor/01-painting-pichwai-day.png` — Pichwai lotus painting in carved wood frame with brass corner studs (`DAY`, `LOD0`, `bbox=1`, 954 tris)
2. `research/qa/part1-decor/02-clock-pendulum-golden.png` — Sheesham & gold pendulum wall clock (`GOLDEN`, `LOD0`, `bbox=1`, 662 tris)
3. `research/qa/part1-decor/03-fan-crompton-day.png` — Classic Crompton 1200mm 3-blade ceiling fan (`DAY`, `LOD0`, `bbox=1`, 546 tris)
4. `research/qa/part1-decor/04-fan-crompton-lod2.png` — Crompton ceiling fan `LOD2` silhouette check (`DAY`, `LOD2`, 122 tris)
5. `research/qa/part1-decor/05-lamp-brass-night.png` — Sculpted Rajasthani brass table lamp with warm emissive shade (`NIGHT`, `LOD0`)
6. `research/qa/part1-decor/06-fairy-curtain-night.png` — Warm Diwali fairy-light curtain cutout glow (`NIGHT`, `LOD0`, 70 tris)
7. `research/qa/part1-decor/07-tv-crt21-golden.png` — Retro 21" CRT TV with rabbit-ear antennas & rotary dials (`GOLDEN`, `LOD0`, `bbox=1`)
8. `research/qa/part1-decor/08-cooler-desert-day.png` — Galvanized desert cooler on caster legs with honeycomb pads (`DAY`, `LOD0`, `bbox=1`)
9. `research/qa/part1-decor/09-curtain-sanganeri-golden.png` — Pleated Sanganeri floral curtain on finial rod (`GOLDEN`, `LOD0`, `bbox=1`)
10. `research/qa/part1-decor/11-mandir-hero-night.png` — Grand Haveli Floor Mandir (`class:hero`) with carved arch & emissive diya (`NIGHT`, `LOD0`, 1,734 tris)

*(Additional captures included: `10-rug-persian-day.png`, `12-mandir-hero-lod2.png`, `13-urli-pot-day.png`, and `14-batch16-fans.png` showing 16 instanced ceiling fans in 6 draw calls @ 46 FPS.)*

---

## 6) Bugs / Observations in Shared Tools & Spec (Reported Only — Not Modified)

1. **`/objectlab` `window.__OBJECTLAB__.ready` timing (`src/game/objects/objectlab/scene.ts` / `studio.tsx`):** `ready` flips to `true` after 6 animation frames on the empty stage, *before* the async `?object=<id>` recipe fetch resolves. Automated Playwright scripts waiting only on `window.__OBJECTLAB__.ready` can capture an empty stage unless they also wait on `stats.instances > 0 && stats.tris > 2`.
2. **Swallowed deep-link fetch error (`src/game/objects/objectlab/studio.tsx:91`):** The `?object=` `useEffect` has an empty `.catch(() => {})` comment stating `"the index-driven path below will surface a proper error"`, but if `loadRecipe(obj)` fails, `selectedId` is never set, so the viewport silently stays on `"select an object from the catalog"` with no error banner.
3. **Node 22 requirement vs. default system Node 18:** Next.js 16.5.1 requires Node ≥20.9 (`node` on default PATH in this container is v18.20.4; `/home/spark/.local/node22/bin/node` v22.14.0 was used for `tsc`, `next build`, and `next start`).
4. **`public/assets/objects/index.json` > 200 KB with ~400 objects:** Running `tools/objects/build_index.py` with 397 `decor` + 14 `samples` produces a 201 KB `index.json` (which would exceed the 200 KB per-file PR guideline and conflict across the 22 parallel branches). Reverted before commit per `fleet/part1/README.md` ("regenerate index.json after all merges").
