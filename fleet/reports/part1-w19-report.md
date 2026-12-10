# Part 1 — Work Order 19 Report: `market` (Market & Commerce)

- **Branch**: `part1/w19`
- **Category**: `market` (exclusive ownership)
- **Objects shipped**: **212** (target ≥ 180, stretch 260)
- **Textures shipped**: **32** custom 64×64 PNGs (`public/assets/objects/tex/market/`) — 16 Pollinations AI + 16 SVG (incl. 3 alpha `*_cutout` maps)
- **Color variants**: **642** variants across 163/212 objects (avg 3.03/object, drawn from Jaipur pink, marigold, indigo, chuna white, rust, teal, mustard, forest green)
- **Visual QA screenshots**: **15** `/objectlab` renders in `research/qa/part1-market/` (DAY / GOLDEN / NIGHT × LOD0 / LOD2 + 2 batch-16 instancing shots, 0 console/page errors)

---

## 1. Gate Results

| Gate | Command | Result |
| --- | --- | --- |
| Object QA | `npm run objects:qa` | **PASS** — `market`: **212 objects, 0 errors, 0 warnings** (full catalog: 226 recipes, 0/0) |
| Texture QA | `npm run tex:qa -- --category market` | **PASS** — **32 files, 0 errors, 0 warnings** |
| Catalog Index | `python3 tools/objects/build_index.py` | **PASS** — `public/assets/objects/index.json` updated (212 `market` + 14 `samples` = 226) |
| TypeScript | `npx tsc --noEmit` | **PASS** — 0 errors |
| Production Build | `npm run build` | **PASS** — Next.js 16.5.1 (Turbopack) compiled & prerendered cleanly |
| ObjectLab Visual QA | SwiftShader headless Chromium (`research/qa/part1-market/`) | **PASS** — 15 shots verified visually, 0 console/page errors, all files ≤ 163.2 KB |

---

## 2. Family Coverage (212 Objects)

| Family | Prefix | Count | Highlights & Complete Bundles |
| --- | --- | ---: | --- |
| **1. Carts & Mobile Stalls** | `market.cart.*` | 36 | Vegetable/fruit thelas with produce pyramids, empty/weathered thelas, bicycle carts (bread/fruit/veg), scale+umbrella cart, ice-cream & kulfi carts, coconut water carts, sugarcane press carts, pav-bhaji carts (tava + gas + backlit header), complete chai tapri sets (stove, kettle, kulhads, crates, plank bench, biscuit jars, rate board), complete paan shops (glass case, hanging sachet cutouts, shelves, radio, calendar), egg, bangle, balloon (color explosion), chaat/golgappa, bhutta, peanut, flower garland, orange juice, and jalebi carts |
| **2. Displays & Merchandising** | `market.display.*` | 36 | Garment racks (loaded & empty), hanger stands, mannequin kurta, tiered chips/toffee stands, cosmetic tables, floor toy mats, book & magazine stalls, stepped fruit crate displays, vegetable basket stacks, bhajiya stalls, brassware table, carpet roll rack, incense rack, pottery steps, shoe rack, tiered spice display, sweet tray stack, umbrella bin, watch case |
| **3. Shop Furniture & Fixtures** | `market.shop.*` | 36 | Wood/glass/steel/marble/corner counters, cash counters & traditional galla, cash register, lockable glass display cases, loaded wall shelf sets, hanging sachet/wire strips, chalk/painted rate boards (chai, juice, paan, veg, xerox), backlit tube-light boxes & battens, shop shutters (closed, open, half-open with goods spilling out), visi-cooler fridge, biscuit jar sets, vintage radio, wall calendar, pedestal fan, plank benches & stools |
| **4. Goods, Sacks, Crates & Bulk Stock** | `market.goods.*` | 40 | Open, closed & stacked pyramid grain sacks (onion/potato/wheat/dal colorways), red chili & turmeric spice sacks + open trays, dry fruit trays, vertical & stacked Bandhani/Leheriya cloth bolts, bori piles, LPG gas cylinder racks & singles, cold drink crates with visible glass bottles (alpha cutout grid), steel milk cans, water campers & pouch stands, agarbatti cartons, bidi bundle trays, bread/bun crates, oil tins, kulhad stacks, produce crates (tomato/onion/greens/mango), coconut & watermelon piles |
| **5. Street Commerce, Kiosks & Tools** | `market.service.*` | 32 | Complete Xerox-STD kiosk & copier, complete ATM booth shell + machine, ticket counter, weighbridge house, rickshaw repair stand + tire stack + puncture compressor + cycle pump, key-cutting cart + key board, mochi (cobbler) umbrella stand + box + shoe-shine stool, hanging & stand tarazu balance scales + cast-iron weights set, digital & platform weighing scales, street barber chair, ironing cart, knife sharpener, lottery & recharge desks, tailor machine, standalone juice/sugarcane presses, tava burner, tea kettle stove, ice box |
| **6. Market Structures, Canopies & Dividers** | `market.struct.*` | 32 | Tarpaulin canopies (blue/striped/poles/ropes), fixed/retractable/tin awnings, giant black/colored/tilted/closed market umbrellas, small shamiana tents & entrance arch, complete bamboo + cloth stalls & frame, chalk-style price board sets/clips/hanging, basket/crate/rope market divider runs, shopping basket stacks & wire baskets, bunting garland, festive string-light arch, crate pallet, hand trolley |
| **Total** | `market.*` | **212** | **12+ complete bazaar stall/cart bundles** ready for drop-in Part-2 street dressing |

---

## 3. Class Mix & Triangle Budget Stats

| Class | Count | Share | Budget (LOD0 / LOD1 / LOD2) |
| --- | ---: | ---: | --- |
| `class:default` | 130 | 61.3% | 350 / 140 / 60 |
| `class:detail` | 76 | 35.8% | 1200 / 450 / 180 |
| `class:hero` | 6 | 2.8% | 3000 / 1000 / 350 |

- **Hero objects (justified in recipe `notes`)**: `market.cart.chai.tapri.a`, `market.cart.paan.shop.a`, `market.cart.pavbhaji.b`, `market.cart.sugarcane.b`, `market.service.atm.booth.a`, `market.service.xerox.kiosk.a`.
- **Triangle stats across all 212 `market` recipes**:
  - **LOD0**: avg **256.4** tris, median **144**, max **1,188**
  - **LOD1**: avg **78.7** tris, median **48**, max **424**
  - **LOD2**: avg **40.6** tris, median **32**, max **180**

---

## 4. Textures (32 × 64×64 PNGs) & Pollinations API Notes

- **Pollinations AI (16 seamless organic/material maps)**: `bamboo_weave_a`, `cart_wood_painted_a`, `cloth_bandhani_a`, `cloth_leheriya_a`, `jute_sack_a`, `jute_sack_b`, `kulfi_art_a`, `marble_counter_a`, `produce_greens_a`, `produce_tomato_a`, `shutter_metal_a`, `spice_chili_a`, `spice_turmeric_a`, `tarp_blue_a`, `tarp_striped_a`, `wood_crate_a`.
- **SVG via `svg2png.py` (16 crisp geometric/text/cutout maps)**: `atm_facade_a`, `atm_screen_a`, `awning_stripe_a`, `awning_stripe_b`, `calendar_hindi_a`, `crate_mesh_cutout` (alpha), `hanging_sachets_cutout` (alpha), `magazine_rack_a`, `rate_board_chai_a`, `rate_board_juice_a`, `rate_board_paan_a`, `rate_board_veg_a`, `rate_board_xerox_a`, `scale_dial_a`, `shutter_slats_a`, `wire_rack_cutout` (alpha).
- **Visual QA & regenerations**: Inspected all 32 textures on a contact sheet; caught 3 AI textures (`bamboo_weave_a`, `shutter_metal_a`, `wood_crate_a`) that showed object-on-white framing, regenerated all 3 as full-bleed seamless surfaces, and re-verified visually.
- **API rate-limit log**: `microsoft/mai-image-2.7-flash` returned HTTP 429 on 9 of 19 total requests (16 initial + 3 regenerations) and automatically fell back to `black-forest-labs/flux.2-klein-4b` with 0 failures (19/19 succeeded).

---

## 5. Visual QA Evidence (`research/qa/part1-market/`)

15 `/objectlab` screenshots + `capture-stats.json` captured via headless Chromium SwiftShader WebGL (0 console/page errors):
- **DAY / NIGHT × LOD0 / LOD2**: `01_chai_tapri_day_lod0.png`, `02_chai_tapri_night_lod0.png`, `03_chai_tapri_day_lod2.png`, `06_thela_veg_day_lod0.png`, `07_thela_veg_day_lod2.png`
- **GOLDEN / NIGHT × Hero & Emissive**: `04_paan_shop_golden_lod0.png`, `05_paan_shop_night_lod0.png`, `08_sugarcane_cart_golden_lod0.png`, `09_pavbhaji_cart_night_lod0.png`, `11_atm_booth_night_lod0.png`, `13_shamiana_golden_lod0.png`
- **Material / Alpha Cutout / Color Pop**: `10_balloon_cart_day_lod0.png`, `12_colddrink_crate_day_lod0.png`
- **Instanced Batch-16 Proof**: `14_batch16_thela_veg_day.png` (16 instanced carts in 14 draw calls @ 54 FPS), `15_batch16_sack_open_golden.png` (16 instanced grain sacks in 4 draw calls @ 50 FPS)

---

## 6. Merge Safety Checklist

- Exclusive paths only: `public/assets/objects/catalog/market/`, `public/assets/objects/tex/market/`, `public/assets/objects/index.json`, `research/qa/part1-market/`, `fleet/reports/part1-w19-report.md`
- Zero edits to `src/**`, `tools/**`, `docs/**`, `package.json`, `package-lock.json`, `worklog.md`, or other categories
- Largest file in branch: `research/qa/part1-market/05_paan_shop_night_lod0.png` (163.2 KB < 200 KB)
- PR not merged; `main` untouched
