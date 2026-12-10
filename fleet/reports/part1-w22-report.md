# Part 1 — Work Order 22 Report: Master Material & THEME Library (`theme`)

> **Branch:** `part1/w22` · **Objects:** `221` (target ≥150, stretch 220) · **Master Textures:** `173` (target ≥150)
> **Look Bible:** [`fleet/reports/part1-w22-THEME.md`](./part1-w22-THEME.md)

---

## 1. Gates Checklist (All Green)

- [x] **`npm run objects:qa`** — `235 recipes — PASS (0 errors), 0 warning(s)` (`theme: 221 objects, 0 errors, 0 warnings`; `samples: 14 objects, 0 errors, 0 warnings`)
- [x] **`npm run tex:qa -- --category theme`** — `173 file(s), 0 errors, 0 warnings` (whole-tree `npm run tex:qa`: `190 file(s), 0 errors, 2 pre-existing sample W-128 warnings`)
- [x] **`python3 tools/objects/build_index.py`** — rebuilt `public/assets/objects/index.json` (`samples: 14`, `theme: 221`)
- [x] **`npx tsc --noEmit`** — `0 errors`
- [x] **`npm run build`** — Next.js 16.5.1 production build succeeded cleanly (`/`, `/_not-found`, `/objectlab`)
- [x] **Visual QA (`/objectlab`)** — 12 headless SwiftShader screenshots in `research/qa/part1-theme/` covering DAY/GOLDEN/NIGHT, LOD0/LOD2, bbox overlays, cutout decals, and batch-16 instancing (0 console/page errors, 49–66 FPS)
- [x] **File-size & scope hygiene** — zero files >200 KB, zero edits outside `public/assets/objects/catalog/theme/`, `public/assets/objects/tex/theme/`, `public/assets/objects/index.json`, `research/qa/part1-theme/`, and `fleet/reports/part1-w22-*.md`

---

## 2. Object Count by Family

| Family | Namespace Prefix | Count | Description |
|---|---|---:|---|
| Wall Masters — Plasters | `theme.wall.plaster.*` | 24 | Jaipur Pink (`#e8a0ac`–`#d97b8f` fresh/faded/peeling/damp), Geru, Lime White, Chuna, Ochre, Indigo, Teal, Mustard, Civil Mint |
| Wall Masters — Stone | `theme.wall.stone.*` | 14 | Pink/Red/Grey Sandstone (raw/carved/weathered), Black & Grey Granite (polished/flamed/rough), Dark & Weathered Slate |
| Wall Masters — Brick | `theme.wall.brick.*` | 11 | Red exposed (fresh/weathered/damp), Painted-over (pink/white/peeling), Lakhori (intact/eroded/patched), Cement blocks |
| Wall Masters — Concrete | `theme.wall.concrete.*` | 11 | Raw RCC (fresh/weathered/streaked), Plastered cement (smooth/cracked/patchy), Precast panels, Board-formed |
| Wall Masters — Wood | `theme.wall.wood.*` | 18 | Teak (fresh/weathered/carved), Sheesham, Babool, Ply laminates (4 colors), Chipped painted wood (4 colors), Weathered grey, Bamboo weave |
| Wall Masters — Metals | `theme.wall.metal.*` | 18 | Corrugated GI (new/weathered/rusted/blue), Rust stages 1–4, Fading painted tin (4 colors), Brushed SS, Blackened/aged brass, Copper patina, Wrought iron |
| Wall Masters — Fabric | `theme.wall.fabric.*` | 4 | Natural/faded/stained cotton canvas, coarse jute burlap |
| Wall Masters — Special | `theme.wall.special.*` | 10 | Tar patches, damp moss, dark algae, light/heavy efflorescence, light/heavy soot, monsoon damp, torn poster residue |
| Floor & Ground Masters | `theme.floor.*` | 28 | Kota green/brown, Makrana & Bidasar marble, pietra dura inlays, terrazzo, herringbone brick, asphalt stages 1–4, laterite, dry earth, mud+straw, pavers, cobbles, lime splatter & workshop oil |
| Roof Masters | `theme.roof.*` | 23 | Pitched rafters + eaves (terracotta, Mangalore, slate, thatch, tin sheets, blue/green poly tarps, 4 striped shamiana awnings) + flat chhat terraces (tar+gravel, lime surkhi) |
| Weathering Overlays & Demos | `theme.overlay.*` | 16 | 12 transparent `*_cutout` decal planes (drips, rust bleed, rising damp, moss, efflorescence, soot, cracks, peeling edge) + 4 layered base+decal showcase walls |
| Official 40-Color Palette Chips | `theme.palette.*` | 40 | Studio color-swatch blocks for all 40 Look-Bible hexes (with Fresh / 15% Dust / 25% Sun-Fade variants; chips 37–40 are Night Emissives) |
| Hero Calibration Assemblies | `theme.showcase.*` | 4 | Aging Ladder (New/5y/25y), 4-District Wall, PBR Roughness/Metalness + 3-Temp Night Emissive Rack, Miniature Jaipur Haveli Bay |
| **TOTAL** | **`theme.*`** | **221** | **100% of 173 master textures represented in `/objectlab` (0 orphaned textures)** |

---

## 3. Triangle Stats & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| **Average Tris** | 116.5 | 35.1 | 11.6 |
| **Max Tris** | 1,668 (`theme.showcase.pbr.calib.a`) | 420 (`theme.showcase.pbr.calib.a`) | 36 (`theme.showcase.pbr.calib.a`) |

| Class | Count | Share | Justification |
|---|---:|---:|---|
| `class:default` | 148 | 67.0% | Standard wall/floor/flat-roof panels, 12 cutout decals, 40 palette chips |
| `class:detail` | 69 | 31.2% | Carved/corniced walls with brackets & pilasters, pitched raftered roofs, inlaid/curbed floors, layered overlay showcases |
| `class:hero` | 4 | 1.8% | Justified in `notes`: 4 Look-Bible studio calibration boards (`aging.ladder`, `district.wall`, `pbr.calib`, `haveli.swatch`) |

---

## 4. Texture Count, Method Split & Rate-Limit Notes

- **Total Master Textures:** `173` (`public/assets/objects/tex/theme/*.png`), all `64×64` power-of-2, `0` errors, `0` warnings.
- **SVG (`tools/textures/svg2png.py`):** `57` textures (32.9%) — all 12 alpha-cutout weathering overlays (`*_cutout`), geometric marble inlays, carved sandstone reliefs, Kota polished grids, precast concrete, terrazzo, herringbone/pavers/cobbles, corrugated GI/tin sheets, terracotta/Mangalore/slate roof tile rows, striped bazaar fabrics & tarps, ply laminates, bamboo weave, and brushed stainless steel.
- **Pollinations AI (`tools/textures/pollinations.py`):** `116` textures (67.1%) — all 24 organic plasters, 17 raw/weathered stones & marbles, 9 exposed/painted/Lakhori bricks, 8 raw/plastered/board-formed concretes, 13 organic/chipped/weathered woods, 12 rust stages 1–4 / fading tin / brass / copper / wrought iron, 5 thatch/tar/lime roofs, 4 canvas/jute fabrics, 12 asphalt/laterite/earth/mud grounds, and 12 special organic surfaces.
- **Rate-Limit & Prompt QA Notes:**
  - `microsoft/mai-image-2.7-flash` returned HTTP `429` immediately during initial testing (likely saturated by the 22 parallel fleet instances). Switching the batch run to the documented fallback `--model flux` (`black-forest-labs/flux.2-klein-4b`, 60 RPM) completed all 116 organic textures with zero failures.
  - Visual & `tex:qa` audit caught two issues on `plaster_jaipur_pink_fresh`: first pass failed `E-FLAT` (too smooth), second pass had pale greenish-yellow mottling. Regenerating with an explicit warm dusty-rose + trowel-streak prompt (`seed 2299`) fixed both.

---

## 5. 10 Best `/objectlab` QA Screenshots (`research/qa/part1-theme/`)

1. `research/qa/part1-theme/01_aging_ladder_day_lod0.png` — Jaipur Pink Aging Ladder (New → 5y → 25y) under DAY, LOD0, bbox enabled.
2. `research/qa/part1-theme/02_aging_ladder_golden_lod0.png` — Aging Ladder under GOLDEN hour with live rain-drip & salt-efflorescence cutout overlays.
3. `research/qa/part1-theme/03_aging_ladder_lod2.png` — Aging Ladder LOD2 silhouette check (26 tris, 4 draw calls).
4. `research/qa/part1-theme/04_district_wall_golden.png` — 4-District Jaipur Comparison Wall (Old City Pink / Bazaar Indigo + Shamiana / Civil Lines Mint / Industrial RCC + Rusted GI).
5. `research/qa/part1-theme/05_pbr_calib_day.png` — PBR Roughness/Metalness sphere rack under DAY lighting.
6. `research/qa/part1-theme/06_pbr_calib_night.png` — PBR + Night Emissive stand under NIGHT lighting (2200K sodium, 3000K warm tungsten, 6000K cool LED + specular reflections on brass/SS spheres).
7. `research/qa/part1-theme/07_haveli_swatch_golden.png` — Miniature Jaipur Haveli multi-material facade bay under GOLDEN lighting with bbox verification.
8. `research/qa/part1-theme/08_wall_pink_batch16.png` — 16 instanced Jaipur Pink wall panels (`6` draw calls total, `57` FPS on SwiftShader).
9. `research/qa/part1-theme/09_overlay_demo_monsoon_day.png` — Layered cutout decal demo (Jaipur Pink wall + rain drips + rising damp).
10. `research/qa/part1-theme/10_roof_terracotta_golden.png` — Pitched Terracotta Tile Roof panel with ridge cap, rafters, and eaves fascia under GOLDEN lighting.
*(Bonus captures also included: `11_floor_marble_inlay_day.png` and `12_palette_chip_batch16.png`.)*

---

## 6. Bugs / Observations in Shared Tools & Environment (Reported, Not Fixed)

1. **`tools/objects/_geom.py` API:** Exposes internal geometry helpers rather than a standalone `part_tris()` helper; tri counts are cleanly available via `public/assets/objects/index.json` generated by `build_index.py`.
2. **Pre-existing `tex:qa` warnings:** `samples/shop_sign_a.png` and `samples/shop_sign_ai_a.png` emit `W-128` (left untouched per §9).
3. **Node version requirement:** Next.js 16.5.1 and Playwright require Node ≥ 20.9.0; verified full `tsc`, `npm run build`, and Playwright captures under Node 22.14.0.
