# Part1 W1: `walls_gates` — 348 Objects

**Work Order:** Part 1 — Work Order 1 of 22 (Exterior Walls, Boundary Walls, Fences & Gates)
**Branch:** `part1/w1`
**Exclusive Folders:** `public/assets/objects/catalog/walls_gates/`, `public/assets/objects/tex/walls_gates/`, `research/qa/part1-walls_gates/`

---

## 1. Gates Checklist (All Green)

- [x] **`npm run objects:qa`** — **PASS**: `362 recipes — PASS (0 errors), 0 warning(s)` (`walls_gates`: **348 objects, 0 errors, 0 warnings**; `samples`: 14 objects, 0 errors, 0 warnings)
- [x] **`npm run tex:qa`** — **PASS**: `49 file(s), 0 errors, 2 warning(s)` (`walls_gates`: **32 files, 0 errors, 0 warnings**; the 2 warnings are pre-existing 128px `samples/shop_sign_*.png` maps)
- [x] **`python3 tools/objects/build_index.py --min`** — **PASS**: `362 objects in 2 categories (0 skipped)` (`samples`: 14, `walls_gates`: 348)
- [x] **`npx tsc --noEmit`** — **PASS**: 0 TypeScript errors
- [x] **`npm run build`** — **PASS**: Next.js 16.5.1 (Turbopack) production build succeeded (`/`, `/_not-found`, `/objectlab` prerendered cleanly)
- [x] **Visual QA in `/objectlab`** — **14 screenshots** captured in `research/qa/part1-walls_gates/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD1 / LOD2 + Batch-16 instanced tiling (all files strictly `< 200 KB`, 0 page errors)

---

## 2. Object Count by Family

| Family | Sub-families Covered | Object Count |
| --- | --- | ---: |
| **Boundary Wall Modules** | Straight (10 materials × 3 heights `1.8m/2.2m/2.5m` × 2 widths `1m/3m`), 90° & 45° corners (24), stepped-up/down & sloped-site (12), broken gaps / crumbled tops / repaired patches (12) | 108 |
| **Gates** | Double-leaf steel bars (10), steel sheet+bars (10), laser-cut jaali double gates (10, incl. 2 `class:hero`), sliding on rail (8), carved & plain wooden double gates (6, incl. 2 `class:hero`), pedestrian wicket gates (6), collapsible scissor grills (5), small rolling shutters (5) | 60 |
| **Fences** | Steel railing squares (6), circles+spears (6), flat-top & slats (6), chain-link mesh (6), barbed wire on angle posts (6), concertina razor coils (6), bamboo privacy screens (6), precast RCC posts+slabs (4), electric fence insulator brackets without wire (2) | 48 |
| **Pilasters & Pillars** | Masonry square (6), plastered grooved (6), carved sandstone with finials/arches (6), painted caution stripes (6), top planters (6 `class:vegetation`), emissive gate-lamp pillars (6 `class:detail`), house-number/intercom/mailbox plaques (6), engaged wall pilasters (6) | 48 |
| **Wall Copings** | Concrete flat/sloped/weathered (11), terracotta budaperk half-round (6), stone slabs (6), cast-iron anti-climb spikes (6), brick-on-edge (5), embedded broken bottle glass (5), Jaipur kangura crenellated (3) | 42 |
| **Site Elements** | Bollards (8), emissive gate lamps (6), wheel-stoppers (5), house name-blocks (5), driveway threshold ramps (5), pedestrian step-stones (5), security spike strips (4), corner guard stones (4) | 42 |
| **Total** | **6 families · 1,497 total color/finish variants (3–5 per object, avg 4.30)** | **348** |

---

## 3. Triangle Stats & Class Mix

### Triangle Budgets (across all 348 `walls_gates` recipes)

| LOD | Average Tris | Min Tris | Max Tris |
| --- | ---: | ---: | ---: |
| **LOD0** | **114.7** | 16 | 844 |
| **LOD1** | **31.3** | 4 | 60 |
| **LOD2** | **17.6** | 2 | 48 |

### Class Distribution

| Class | Count | Share | Justification / Usage |
| --- | ---: | ---: | --- |
| `class:default` | 286 | 82.2% | Standard modular walls, copings, fences, pilasters, plain gates, site elements |
| `class:detail` | 52 | 14.9% | Multi-part steel/wooden double gates, sliding rail gates, carved sandstone pillars, illuminated gate-lamp pillars |
| `class:vegetation` | 6 | 1.7% | Compound pillars topped with potted bougainvillea/foliage planters |
| `class:hero` | 4 | 1.1% | Landmark entrance gates justified in recipe `notes`: `walls_gates.gate.steel_double_jaali.hero_haveli_420`, `walls_gates.gate.steel_double_jaali.hero_palace_480`, `walls_gates.gate.wood_double.arched_haveli_300`, `walls_gates.gate.wood_double.carved_320` |

---

## 4. Textures & Pipeline Notes

- **Total committed textures:** **32** (`public/assets/objects/tex/walls_gates/*.png`), all `64×64` px, all `< 11 KB`, **0 QA errors, 0 QA warnings**.
- **Method split:**
  - **16 AI-generated organic textures** (`tools/textures/pollinations.py`): fresh/weathered/peeling Jaipur pink plaster, chuna white limewash, red Jaipur brick, painted worn brick, mixed brick+plaster, Aravalli stone rubble, buff & carved pink sandstone, precast concrete, damp seepage base, painted metal sheet, aged teak wood, unglazed terracotta clay, and woven bamboo.
  - **16 SVG-rasterized geometric & alpha-cutout textures** (`tools/textures/svg2png.py`): 3 laser-cut jaali cutouts (`geo`, `mughal`, `chevron`), chain-link mesh, barbed wire, concertina coils, railing circles/spears, collapsible scissor grill, embedded bottle-glass shards, rolling shutter slats, striped pillar bands, reflective bollard bands, brass house-number plaque, and "NO PARKING" / "BEWARE OF DOG" gate warning signs.
- **Rate-limit & visual-QA notes:**
  - In the initial 16-texture Pollinations batch, 13 succeeded on primary `microsoft/mai-image-2.7-flash` and 3 (`bamboo_fence_a`, `wood_gate_aged_a`, `concrete_seepage_base_a`) hit HTTP 429 and cleanly auto-fell back to `black-forest-labs/flux.2-klein-4b`.
  - Contact-sheet visual inspection caught a brick-mortar artifact in the first `terracotta_tile_a` generation; regenerated with seed `2212` on `flux` to get smooth unglazed terracotta clay.

---

## 5. Visual QA Evidence (`research/qa/part1-walls_gates/`)

All 14 screenshots were captured in `/objectlab` via headless Chromium + SwiftShader WebGL with 0 page errors and visually inspected:

| # | Screenshot | Subject & Lighting / LOD | WebGL Stats |
| ---: | --- | --- | --- |
| 1 | `01_wall_pink_weathered_day_lod0.png` | Weathered Jaipur pink 3m wall (DAY, LOD0) — damp seepage base & repaired patch | 65 FPS · 122 tris · 9 calls |
| 2 | `02_wall_pink_weathered_golden_lod0.png` | Weathered Jaipur pink 3m wall (GOLDEN, LOD0) | 53 FPS · 122 tris · 9 calls |
| 3 | `03_wall_batch16_tiling.png` | Fresh Jaipur pink 3m wall **Batch-16 instanced tiling** (GOLDEN, LOD1) | 61 FPS · 1,154 tris · 8 calls · 16 inst |
| 4 | `04_wall_broken_gap_day.png` | Peeling pink broken-gap wall with exposed brick & fallen rubble (DAY, LOD0) | 61 FPS · 266 tris · 9 calls |
| 5 | `05_coping_terracotta_budaperk_day.png` | Half-round terracotta budaperk coping (DAY, LOD0) | 66 FPS · 282 tris · 7 calls |
| 6 | `06_coping_bottle_glass_golden.png` | Embedded green/amber broken bottle-glass coping (GOLDEN, LOD0) | 61 FPS · 62 tris · 7 calls |
| 7 | `07_pillar_sandstone_lotus_golden.png` | Carved Dholpur sandstone pillar with lotus finial (GOLDEN, LOD0) | 61 FPS · 458 tris · 9 calls |
| 8 | `08_pillar_lamp_night.png` | Emissive lantern gate pillar (NIGHT, LOD0) — warm glow & ground reflection | 66 FPS · 274 tris · 10 calls |
| 9 | `09_gate_jaali_hero_golden_lod0.png` | Hero Haveli 4.2m laser-cut jaali double gate (GOLDEN, LOD0) | 77 FPS · 770 tris · 11 calls |
| 10 | `10_gate_jaali_hero_night_lod0.png` | Hero Haveli 4.2m jaali gate backlit glow (NIGHT, LOD0) | 84 FPS · 770 tris · 10 calls |
| 11 | `11_gate_jaali_hero_day_lod2.png` | Hero Haveli 4.2m jaali gate silhouette check (DAY, LOD2) | 69 FPS · 30 tris · 6 calls |
| 12 | `12_gate_sheet_bars_no_parking_day.png` | Steel sheet+bars double gate with "NO PARKING" sign & stopper (DAY, LOD0) | 69 FPS · 518 tris · 11 calls |
| 13 | `13_fence_concertina_day.png` | Double-tier concertina razor-wire coil fence on Y-posts (DAY, LOD0) | 74 FPS · 114 tris · 7 calls |
| 14 | `14_site_bollard_reflective_day.png` | Reflective red/white/yellow steel bollard (DAY, LOD0) | 50 FPS · 418 tris · 7 calls |

---

## 6. Shared-Tool Observations (Non-Blocking)

- `src/game/objects/objectlab/scene.ts:381` logs `THREE.WebGLShadowMap: PCFSoftShadowMap has been removed. Using PCFShadowMap instead.` under Three.js 0.187. Left untouched per scope isolation rules.
