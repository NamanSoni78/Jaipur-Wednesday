# Part 1 — W16: `glass` — 120 Objects

**Category:** Glass, Mirrors & Transparency Library (`glass.*`)  
**Branch:** `part1/w16` (based on `60ca8ef`)  
**Total Objects:** **120** (407 color/material variants, avg 3.39/object)  
**Total Textures:** **28** (`public/assets/objects/tex/glass/*.png`, all 64×64px)

## Gates Checklist

- [x] `npm run objects:qa` — **PASS**: `glass: 120 objects, 0 errors, 0 warnings` (`134 recipes — PASS (0 errors), 0 warning(s)` including 14 samples)
- [x] `npm run tex:qa` — **PASS**: `glass/*: 28 files, 0 errors, 0 warnings` (`45 file(s), 0 errors, 2 warning(s)` — the 2 warnings are pre-existing on `samples/shop_sign_*`)
- [x] `python3 tools/objects/build_index.py` — **PASS**: `public/assets/objects/index.json` updated (`glass: 120 objects`, `samples: 14 objects`)
- [x] `npx tsc --noEmit` — **PASS**: 0 errors
- [x] `npm run build` — **PASS**: Next.js 16.5.1 production build succeeded (compiled in 4.4s, all 5 static routes generated)
- [x] Visual QA in `/objectlab` — **PASS**: 15 screenshots captured in `research/qa/part1-glass/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD2 + two `batch=16` instanced transparency sorting tests (`console_errors: 0`, all PNGs < 185 KB)

## Glass Rendering Standard Established

All transparent glass recipes follow a consistent PBR standard verified in `/objectlab`:
- `MeshStandardMaterial` with `transparent: true`, `opacity: 0.25–0.55`, `roughness: 0.04–0.15`, `metalness: 0.05–0.15` (sky-reflective modern panes up to `0.35`), and `side: "front"` (single-sided thin box panes `8–16 mm` thick) to prevent batch-16 transparency sorting glitches.
- Dirty, rain-streaked, cracked (spider/line), broken-out jagged, frosted safety-band, and grill-shadow glass variants use SVG RGBA `*_cutout.png` maps with `transparent: true` and no `alphaTest` (per `interpreter.ts` lines 787–807, where `alphaTest > 0` forces `transparent = false`).
- Nighttime interior-glow panes (`glass.window.pane.nightglow.a`), backlit demister mirrors (`glass.mirror.bathroom.demist.a`), LED-lit jewelry/bakery showcases, and illuminated aquariums use calibrated `emissive` + `emissiveIntensity` verified under `NIGHT` lighting.

## Object Count by Family

| Family | Sub-prefixes | Count | Highlights |
|---|---|---:|---|
| 1. Window Glass Panes | `glass.window.*` | 22 | Clear, sky-reflective blue (narrow/std/wide), tinted grey/bronze, frosted + ventilator, fluted, dirty (std/tall), rain-streaked, cracked (line/spider), broken-out (std/wide), car-tint film, grill-shadow, arched, stained, night-glow |
| 2. Mirrors | `glass.mirror.*` | 22 | Wall (square/rect/round), framed (wood/teak/brass/steel), dressing (stand/shelf/vanity), antique (oval/arch), bathroom (demist LED/shelf/cabinet), corner, almirah (door/unit), gym wall run, convex traffic, vehicle (side/rearview) |
| 3. Doors & Partitions Glass | `glass.door.*`, `glass.partition.*` | 18 | Door inserts (fluted/frosted logo/stained), frameless patch-fitting (single/double), aluminum hinged & 2/3-track sliding, French doors (single/double), shopfront, office partitions (full/half/corner), teller screen, fluted divider, shower panel, balcony windbreak |
| 4. Showcases & Display Cases | `glass.showcase.*` | 18 | Shop counters (std/corner/tall), Johari Bazaar jewelry cases (counter/pedestal/wall), bakery/mithai (curved front/countertop), museum (pedestal/table), optician case, paan box, aquarium (small/stand), terrarium (cube/wardian), tiered & wall glass shelves |
| 5. Functional Glass | `glass.func.*` | 24 | Table tops (rect/round/dining), glass blocks (single/run/column), stained-glass jaali panels (arch/square/transom), temple offering boxes (table/stand), lantern glass (cylinder/globe/hex), bulbs (incandescent/CFL-LED/tube), flask carafe, jars (pickle/apotheke/set), bottle rows (soda/sharbat), chai glasses |
| 6. Special & Architectural Glass | `glass.special.*` | 16 | Tempered railings (straight/corner/stair for W17), vehicle windshields (auto-rickshaw/car/bus for W12), rooftop solar (single/array), greenhouse (wall/roof/house), atrium (skylight/octagonal pyramid), skywalk floor, entry canopy, curtainwall bay |
| **Total** | **`glass.*`** | **120** | **407 material/color variants** |

## Triangle Stats & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| Average tris | 153.4 | 59.8 | 36.9 |
| Minimum tris | 24 | 12 | 12 |
| Maximum tris | 780 (`glass.func.bottle.row.soda.a`) | 216 (`glass.special.greenhouse.house.a`) | 132 (`glass.special.greenhouse.house.a`) |

- **Class Mix:** `class:default` **109 (90.8%)**, `class:detail` **11 (9.2%)**, `class:hero` **0 (0.0%)** — kept lightweight so Part-2 scenes can instance hundreds of panes, railings, mirrors, and shopfronts cleanly.

## Textures (28 Total)

- **Method Split:** **20 SVG** (`tools/textures/svg2png.py`, 7 RGBA `*_cutout.png` + 13 RGB `.png`) + **8 Pollinations AI** (`tools/textures/pollinations.py`, all 64×64px RGB).
  - **SVG (20):** `pane_clear_a`, `pane_sky_blue_a`, `pane_tinted_grey_a`, `pane_tinted_bronze_a`, `pane_frosted_a`, `pane_fluted_a`, `pane_dirty_cutout`, `pane_rain_cutout`, `pane_cracked_spider_cutout`, `pane_cracked_line_cutout`, `pane_broken_cutout`, `pane_frosted_band_cutout`, `pane_grill_shadow_cutout`, `stained_jaali_a`, `stained_jaali_b`, `glass_block_a`, `solar_cell_a`, `mirror_silver_a`, `mirror_antique_a`, `mirror_demist_a`.
  - **Pollinations AI (8):** `frame_brass_ornate_a` (flux, seed 1601), `frame_sheesham_a` (flash, seed 1602), `counter_marble_a` (flux, seed 1603), `counter_velvet_a` (flash, seed 2604), `bakery_wood_a` (flash, seed 1605), `almirah_steel_a` (flash, seed 2606), `terrarium_soil_a` (flux, seed 1607), `aquarium_gravel_a` (flux, seed 1608).
- **Visual Inspection & Rate-Limit Notes:**
  - All 28 textures were rendered into a contact sheet and inspected visually; 2 AI textures (`almirah_steel_a`, `counter_velvet_a`) initially drew full objects instead of flat material surfaces and were regenerated with surface-only prompts (seeds 2606 / 2604) and re-verified.
  - Primary model `microsoft/mai-image-2.7-flash` frequently hit HTTP 429 rate limits and auto-fell back to `black-forest-labs/flux.2-klein-4b`; both models produced clean seamless textures after downscaling to 64×64px.

## 10 Best QA Screenshots (`research/qa/part1-glass/`)

1. `01-window-sky-day-lod0.png` — Sky-reflective blue window pane (`DAY`, LOD0, bbox + 1m refcube)
2. `02-window-broken-golden-lod0.png` — Broken-out window pane with SVG jagged cutout (`GOLDEN`, LOD0)
3. `03-window-nightglow-night-lod0.png` — Warm tungsten interior-glow window pane (`NIGHT`, LOD0)
4. `04-mirror-brass-day-lod0.png` — Ornate Jaipur brass-framed arched mirror (`DAY`, LOD0)
5. `05-mirror-demist-night-lod0.png` — Backlit LED bathroom demister mirror (`NIGHT`, LOD0)
6. `06-door-frameless-day-lod0.png` — Double-leaf frameless showroom glass door with frosted safety band & patch fittings (`DAY`, LOD0)
7. `07-showcase-jewelry-golden-lod0.png` — Johari Bazaar marble/velvet jewelry counter with glass vitrine & LED strip (`GOLDEN`, LOD0)
8. `08-showcase-bakery-day-lod0.png` — Curved-front mithai/bakery glass display counter (`DAY`, LOD0)
9. `10-func-stained-jaali-golden-lod0.png` — Jaipur pink-stone stained-glass cusped Mughal jaali arch (`GOLDEN`, LOD0)
10. `14-batch16-window-sky-day.png` — 16 instanced sky-blue panes (`DAY`, LOD1, `batch=16`, 6 draw calls, zero transparency sorting glitches)

*(Plus 5 additional QA captures in `research/qa/part1-glass/`: `09-showcase-aquarium-night-lod0.png`, `11-special-railing-day-lod0.png`, `12-special-solar-day-lod0.png`, `13-showcase-jewelry-lod2.png`, `15-batch16-showcase-jewelry-golden.png`, and `capture-stats.json`.)*

## Bugs Found in Shared Tools (Not Modified — Reported Only)

1. **`tools/textures/pollinations.py` (line 158):** `http.client.IncompleteRead` during `resp.read()` is not caught by `_request_with_fallback`, causing batch runs to crash instead of retrying on transient stream drops (worked around via checkpointed retry loop).
2. **`tools/objects/build_lods.py`:** Volume-based part filtering (`< 25%` of max part volume) drops thin `10 mm` transparent glass vitrine walls at LOD2 on solid-base showcases (`bakery.curved`, `jewelry.counter`, `museum.pedestal`, `optician.case`). Hand-authored LOD2 glass hoods on those 4 showcases so distant silhouettes still read as glass display cases.
