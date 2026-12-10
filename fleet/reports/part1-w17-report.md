# Part 1 — Work Order 17 Report: `stairs_balconies` (176 Objects)

**Branch:** `part1/w17`
**Category:** `stairs_balconies` — Stairs, Railings, Balconies, Chajjas & Pergolas
**Objects Shipped:** **176** placeable recipes (597 total color/material variants, avg 3.39/object)
**Textures Shipped:** **32** (`64×64` PNG — 18 SVG geometric/cutout + 14 Pollinations AI organic materials)
**QA Screenshots:** **14** (`/objectlab` captures across DAY / GOLDEN / NIGHT × LOD0 / LOD1 / LOD2 + `batch=16`)

---

## 1. Gate Verification Checklist

| Gate | Command | Result |
|---|---|---|
| Object QA | `npm run objects:qa` | **PASS** — 190 recipes total (176 `stairs_balconies` + 14 `samples`), **0 errors, 0 warnings** |
| Texture QA | `npm run tex:qa` | **PASS** — 32 `stairs_balconies` PNGs, **0 errors, 0 warnings** (49 total files, 0 errors) |
| Catalog Index | `python3 tools/objects/build_index.py` | **PASS** — `public/assets/objects/index.json` updated (176 `stairs_balconies` + 14 `samples`) |
| TypeScript | `npx tsc --noEmit` | **PASS** — 0 errors |
| Production Build | `npm run build` | **PASS** — Next.js 16.5.1 Turbopack build succeeded cleanly (Node v20.18.1) |
| Visual QA (`/objectlab`) | Headless Chromium + SwiftShader | **PASS** — 14 screenshots captured, **0 console/page errors**, 50–68 FPS |
| File Size Audit (<200 KB) | All committed files checked | **PASS** — 0 files ≥ 200 KB |
| Scope Isolation | `git diff --stat origin/main` | **PASS** — only `catalog/stairs_balconies/`, `tex/stairs_balconies/`, `index.json`, `research/qa/part1-stairs_balconies/`, `fleet/reports/part1-w17-report.md` |

---

## 2. Object Inventory by Family & Triangle Budgets

| Family | Objects | Avg Tris (LOD0 / LOD1 / LOD2) | Max Tris (LOD0 / LOD1 / LOD2) | Highlights & Tiling Notes |
|---|---:|---|---|---|
| **1. Stairs** (`stairs.*`) | 34 | 253.8 / 93.5 / 50.3 | 532 / 176 / 114 | Exact floor-height tiling documented in `notes` (16×15 cm = 2.40 m, 20×15 cm = 3.00 m, half-flights 1.20 m/1.50 m + matching dog-leg/quarter-turn landings), 4 helical spirals, Makrana checkerboard & green marble, teak, steel grate, terrace mumties, and Panna Meena baori hero bay |
| **2. Railings & Balustrades** (`railings.*`) | 36 | 151.7 / 54.1 / 33.4 | 316 / 96 / 48 | 12 iconic Jaipur geometric safety-grill patterns (circles, Mughal arcs, sunburst, lotus-spear, heritage scroll, belly/peti, childproof bars, etc.), SS pipe + toughened glass, 5-strand tension wire, precast concrete jaali, brick+jali, temple brass rope/chain, wood panels, and hardware posts/brackets |
| **3. Balconies** (`balconies.*`) | 28 | 179.1 / 87.9 / 36.9 | 506 / 178 / 78 | 8 projecting residential sizes (1.2 m–4.2 m) with distinct grill silhouettes, 3 cantilevers, 3 corner wraps, 2 jharokha parapets, 2 planter-fitted, 2 saree drying-line balconies, 3 terrace parapets, and **5 lived-in bundles** (desert cooler + clothes, AC + bamboo chick, Diwali diyas + lanterns, chai seating, utility laundry) |
| **4. Jharokhas** (`jharokhas.*`) | 18 | 300.1 / 73.1 / 41.1 | 824 / 118 / 60 | Bazaar grades (1.2 m–1.8 m), haveli arches & Bangladar domes (incl. night-lit brass lamps), royal peacock/elephant-bracket oriels, corner turrets, modular parts (brackets, lantern, mini-dome), and Hawa Mahal triple-dome hero |
| **5. Chajjas (Sunshades)** (`chajjas.*`) | 22 | 77.8 / 45.6 / 19.6 | 180 / 60 / 24 | Straight 1 m/2 m/3 m RCC + inner/outer corners, sloped Karauli sandstone + 4 m bazaar run, wooden/RCC/sandstone bracketed sunshades, heritage dentil edges, corrugated tin on GI pipes (incl. rusted variant), and arched Bangladar/Mughal/semicircular window hoods |
| **6. Pergolas & Arbors** (`pergolas.*`) | 18 | 221.9 / 119.3 / 51.6 | 376 / 156 / 60 | Classic Jaipur circular-section concrete pergolas (pink & chuna), steel angle+wire/polycarbonate frames, teak pavilions, **4 creeper-covered vegetation pergolas** (bougainvillea & green vines), and 4 bench-fitted courtyard/park arbors |
| **7. Ramps & Handrails** (`ramps.*`) | 20 | 124.6 / 44.8 / 17.7 | 280 / 108 / 36 | Wheelchair ramps (with SS rails & 1.5 m turning landing), kerb-cut vehicle/scooter/garage aprons, industrial steel dock & portable ramps, stepped stone & boat-launch ghat ramps, and 7 standalone wall-mounted/double-height/freestanding handrails |
| **TOTAL** | **176** | **185.8 / 73.6 / 36.4** | **824 / 178 / 114** | **597 total variants** across authentic Jaipur palettes |

### Class Mix
- `class:default`: **141** (80.1%)
- `class:detail`: **29** (16.5%)
- `class:vegetation`: **4** (2.3%) — creeper-covered pergolas
- `class:hero`: **2** (1.1%) — `stairs.stone.baori_crisscross_hero` (Panna Meena Ka Kund stepwell landmark bay) and `jharokhas.royal.hawa_triple_dome_hero` (Hawa Mahal triple-dome royal pavilion), both explicitly justified in `notes`

---

## 3. Texture Pipeline Summary (32 Textures)

- **18 SVG (`64×64` PNG via `tools/textures/svg2png.py`):**
  - 12 `_cutout` alpha-tested geometric patterns: `grill_circles_a_cutout`, `grill_arcs_a_cutout`, `grill_sunburst_a_cutout`, `grill_diamond_a_cutout`, `grill_scroll_a_cutout`, `grill_waves_a_cutout`, `grill_lotus_a_cutout`, `grill_chevron_a_cutout`, `grill_jali_oct_a_cutout`, `grill_jali_clover_a_cutout`, `grill_mesh_wire_cutout`, `grill_steel_tread_cutout`
  - 5 opaque crisp geometric materials: `marble_checker_a`, `terrazzo_mosaic_a`, `kota_stone_a`, `brick_jali_band_a`, `tin_corrugated_a`
  - 1 foliage alpha cutout: `creeper_vine_cutout`
- **14 Pollinations AI (`64×64` PNG via `tools/textures/pollinations.py`):**
  - `concrete_cast_a`, `concrete_worn_a`, `sandstone_red_a`, `sandstone_buff_a`, `marble_white_a`, `marble_green_a`, `granite_black_a`, `wood_teak_worn_a`, `wood_painted_a`, `iron_forged_a`, `plaster_chuna_a`, `rope_jute_a`, `terracotta_pot_a`, `cloth_drying_a`
- **Visual QA & Regenerations:** All 32 textures were visually inspected on a contact sheet; 3 defective initial AI outputs (`terracotta_pot_a`, `granite_black_a`, `concrete_worn_a`) were regenerated with refined prompts/seeds until seamless and clean.
- **API Rate-Limit Notes:** `microsoft/mai-image-2.7-flash` frequently returned HTTP 429 and auto-fell back to `black-forest-labs/flux.2-klein-4b` (2/14 generated on `flash`, 12/14 on `flux.2-klein-4b`).

---

## 4. Visual QA Evidence (`research/qa/part1-stairs_balconies/`)

14 `/objectlab` screenshots captured with headless Chromium + SwiftShader (50–68 FPS, 0 console errors):

1. `01-stairs-spiral-day-lod0.png` — Outdoor wrought-iron 3.0 m spiral stair (DAY, LOD0, bbox + 1 m ref cube)
2. `02-stairs-baori-hero-golden-lod0.png` — Panna Meena Ka Kund criss-cross stepwell hero bay (GOLDEN, LOD0)
3. `03-stairs-marble-checker-day-lod0.png` — Makrana checkerboard marble straight stair 2.4 m (DAY, LOD0, bbox)
4. `04-railings-jaipur-circles-day-lod0.png` — Jaipur circles wrought-iron balcony grill 2.0 m (DAY, LOD0, bbox)
5. `05-railings-ss-glass-golden-lod0.png` — Stainless steel + toughened glass railing 2.0 m (GOLDEN, LOD0)
6. `06-balconies-livedin-cooler-day-lod0.png` — Lived-in Jaipur balcony with desert cooler, drying saree & pots (DAY, LOD0)
7. `07-balconies-festival-diya-night-lod0.png` — Diwali festival balcony with glowing diyas & brass lanterns (NIGHT, LOD0)
8. `08-jharokha-hawa-hero-golden-lod0.png` — Hawa Mahal triple-dome royal jharokha hero (GOLDEN, LOD0)
9. `09-jharokha-lit-lamps-night-lod0.png` — Haveli jharokha with lit hanging brass lamps (NIGHT, LOD0)
10. `10-chajja-bangladar-golden-lod0.png` — Arched Bangladar curved sandstone window chajja (GOLDEN, LOD0, bbox)
11. `11-pergola-bougainvillea-day-lod0.png` — Steel pergola draped in flowering bougainvillea vines (DAY, LOD0)
12. `12-ramp-wheelchair-day-lod0.png` — Concrete wheelchair ramp with dual SS handrails 3.0 m (DAY, LOD0, bbox)
13. `13-jharokha-hawa-day-lod2.png` — Hawa Mahal hero jharokha LOD2 silhouette check (DAY, LOD2 — 48 recipe tris)
14. `14-batch16-balcony-grill-day-lod1.png` — Instanced `batch=16` lotus-grill balconies (DAY, LOD1 — 10 draw calls, 60 FPS)

---

## 5. Shared Tool Issues Noted (Not Modified Per Ownership Rules)

- **`tools/textures/pollinations.py` (line 158):** `_post_generation()` calls `resp.read()` without catching `http.client.IncompleteRead`. When Pollinations drops a chunked response mid-stream during `--jobs` batch runs, the script crashes instead of retrying with backoff. Worked around externally via a retry wrapper leveraging the script's existing skip-existing checkpointing.
