# Part 1 — Work Order 10 (`interior_arch`): Interior Architecture Kit

**Branch:** `part1/w10`  
**Category:** `interior_arch` (exclusive ownership: `public/assets/objects/catalog/interior_arch/`, `public/assets/objects/tex/interior_arch/`, `research/qa/part1-interior_arch/`, `fleet/reports/part1-w10-report.md`)  
**Total Objects Shipped:** **294** (target ≥ 250)  
**Total Textures Shipped:** **48** (24 SVG + 24 AI via Pollinations)

---

## 1. Gates Checklist (All Green)

- [x] `npm run objects:qa` — **PASS**: `interior_arch: 294 objects, 0 errors, 0 warnings` (`308 recipes — PASS (0 errors), 0 warning(s)`)
- [x] `npm run tex:qa` — **PASS**: `48/48 interior_arch textures ok, 0 errors, 0 warnings` (`Summary: 65 file(s), 0 errors, 2 warning(s)` — the 2 warnings are pre-existing `samples/shop_sign_*.png`)
- [x] `python3 tools/objects/build_index.py` — **PASS**: rebuilt `public/assets/objects/index.json` (`interior_arch: 294 objects`, `samples: 14 objects`)
- [x] `npx tsc --noEmit` — **PASS**: `0 errors`
- [x] `npm run build` — **PASS**: Next.js 16.5.1 Turbopack production build succeeded cleanly (`/`, `/_not-found`, `/objectlab`)
- [x] `/objectlab` Visual QA — **PASS**: 18 headless SwiftShader screenshots captured across DAY / GOLDEN / NIGHT × LOD0 / LOD2 + `batch=16` instancing proof, **0 console/page errors**, all PNGs < 200 KB (106–174 KB)

---

## 2. Object Count by Family

| Work-Order Family Group | Sub-Families Included | Objects |
| --- | --- | ---: |
| 1. Partitions & Walls | `wall` (24), `partition` (24), `arch` (9), `passthrough` (3) | 60 |
| 2. Floors | `floor` (1m/3m Kota, terrazzo/mosaic with brass dividers, Makrana/green/chequered marble, red/yellow oxide, bathroom/kitchen/living ceramic tiles, IPS concrete, teak planks, herringbone, vinyl, borders, thresholds, stair nosing) | 58 |
| 3. Ceilings | `ceiling` (plain POP, weathered POP, cove lighting strips & recessed trays, 2×2 acoustic/LED grids, *kadi-patia* & teak rafters, coffered haveli ceiling, GI/cement/bamboo sheet ceilings, ceiling roses + fan/*jhula* hooks) | 36 |
| 4. Trims & Niches | `trim` (31: skirting, architraves, POP/teak cornices, dado rails), `panel` (7: wainscoting, Sanganeri fabric, fluted teak, velvet acoustic), `niche` (6: *aala* mandir, illuminated display, bath recess, corner) | 44 |
| 5. Structural Interior | `column` (10), `beam` (9), `junction` (6), `pilaster` (9) | 34 |
| 6. Built-ins | `builtin` (kitchen platforms & L-corners, *almirah*/sliding/mirror wardrobes, bunk-nooks & window *diwans*, mandir wall units, TV panel units, *tand* lofts & mezzanine edges, under-stair storage) | 36 |
| 7. Stairwell Interior Parts | `stair` (structure only — railings from W17: 3/6/8/10-step flights, floating teak, old-city steep, steel open-riser, U/L mid-landings, 90°/180° winders) | 26 |
| **Total** | **15 sub-families across all 7 required groups** | **294** |

---

## 3. Triangle Stats, Class Mix & Hero Justifications

### Triangle Budget Summary (294 objects)

| LOD | Average Tris | Min Tris | Max Tris |
| --- | ---: | ---: | ---: |
| **LOD0** | **93.3** | 24 | 640 |
| **LOD1** | **49.1** | 12 | 256 |
| **LOD2** | **34.9** | 12 | 204 |

- **Color Variants:** Average **4.44** variants per object (up to 6 variants spanning authentic Jaipur palettes: Jaipur pink `#d97b8f`–`#e8a0ac`, chuna white, marigold, indigo, sandstone buff/terracotta, Kota green/brown, Makrana white, Burma teak, aged rosewood, and weathered/damp variants).

### Class Mix

| Class | Count | Share |
| --- | ---: | ---: |
| `class:default` | 261 | 88.8% |
| `class:detail` | 29 | 9.9% |
| `class:hero` | 4 | 1.4% |

### Hero Objects (all 4 justified in recipe `notes`)
1. `interior_arch.arch.mughal_cusped_3m.a` (`640/252/204` tris) — Signature 3m Jaipur royal haveli multifoil cusped archway with carved medallions, keystone, stone jambs, and plinth bases.
2. `interior_arch.ceiling.haveli_coffered_3m.a` (`384/168/12` tris) — Royal haveli coffered Burma teak ceiling bay with 9 recessed coffers, molded cross-beams, and brass rosette bosses.
3. `interior_arch.builtin.kitchen_platform_complete_2_4m.a` (`356/144/72` tris) — Complete 2.4m Indian granite kitchen platform with stainless sink, gooseneck faucet, mosaic backsplash, teak under-counter cabinets, and overhead shelf.
4. `interior_arch.builtin.mandir_wall_unit_grand.a` (`580/60/12` tris) — Grand carved teak & Makrana marble home mandir with glowing mandala backdrop, stepped altar, brass *kalash* pinnacles, and emissive *diyas*.

---

## 4. Textures (48 Total: 24 SVG + 24 AI)

- **Format:** All 48 textures are 64×64 PNGs in `public/assets/objects/tex/interior_arch/` (< 12 KB each; 0 QA errors, 0 QA warnings).
- **SVG (24 geometric/crisp + alpha cutouts):** `jaali_mughal_cutout.png`, `jaali_diamond_cutout.png`, `jaali_floral_cutout.png` (all `RGBA+A` alpha cutouts), `marble_chequer_a.png`, `marble_chequer_diag_a.png`, `mosaic_divider_a.png`, `tile_bath_blue_a.png`, `tile_bath_mint_a.png`, `tile_kitchen_cream_a.png`, `tile_jaipur_floral_a.png`, `tile_terracotta_a.png`, `tile_border_inlay_a.png`, `vinyl_retro_a.png`, `wood_plank_a.png`, `wood_herringbone_a.png`, `backsplash_mosaic_a.png`, `ceiling_grid_a.png`, `ceiling_rose_a.png`, `cornice_dentil_a.png`, `louver_slats_a.png`, `stair_nosing_a.png`, `wall_panel_fluted_a.png`, `wardrobe_laminate_a.png`, `brick_painted_white_a.png`.
- **AI via Pollinations (24 organic PBR maps):** `plaster_interior_a.png`, `plaster_damp_a.png`, `pop_plaster_a.png`, `kota_green_a.png`, `kota_brown_a.png`, `marble_makrana_a.png`, `marble_green_a.png`, `granite_black_a.png`, `terrazzo_bw_a.png`, `terrazzo_pink_a.png`, `red_oxide_a.png`, `yellow_oxide_a.png`, `ips_concrete_a.png`, `teak_polished_a.png`, `teak_weathered_a.png`, `wood_beam_old_a.png`, `plywood_raw_a.png`, `sandstone_carved_a.png`, `fabric_blockprint_a.png`, `fabric_velvet_a.png`, `bamboo_chatai_a.png`, `sheet_gi_corrugated_a.png`, `glass_frosted_a.png`, `mandir_backdrop_a.png`.
- **Pollinations Rate-Limit Notes:** During the 24-texture batch run, `microsoft/mai-image-2.7-flash` returned HTTP 429 on 12/24 jobs and `tools/textures/pollinations.py` cleanly fell back to `black-forest-labs/flux.2-klein-4b` (24/24 succeeded). `pop_plaster_a.png` initially flagged `E-FLAT` (RGB stddev < 4) and was regenerated on `mai-image-2.7-flash` (seed `2048`) with richer trowel micro-relief, passing QA with 0 warnings.

---

## 5. `/objectlab` Visual QA Evidence (18 Screenshots)

All 18 screenshots were captured in `research/qa/part1-interior_arch/` via SwiftShader WebGL (`capture_interior_arch.py`) with **0 console/page errors**, verified across DAY, GOLDEN, NIGHT, LOD0, LOD2, and `batch=16` instancing:

| Screenshot | Object | Mode | Stats (`tris / calls / inst / fps`) |
| --- | --- | --- | --- |
| `01-arch-mughal-day.png` | `interior_arch.arch.mughal_cusped_3m.a` | DAY · LOD0 · bbox + 1m cube | `1282 / 14 / 1 / 50 fps` |
| `02-arch-mughal-golden.png` | `interior_arch.arch.mughal_cusped_3m.a` | GOLDEN · LOD0 · bbox | `1282 / 13 / 1 / 72 fps` |
| `03-arch-mughal-lod2.png` | `interior_arch.arch.mughal_cusped_3m.a` | DAY · LOD2 | `410 / 6 / 1 / 99 fps` |
| `04-jaali-partition-golden.png` | `interior_arch.partition.jaali_mughal_2m.a` | GOLDEN · LOD0 (alpha cutout) | `198 / 9 / 1 / 64 fps` |
| `05-glass-partition-day.png` | `interior_arch.partition.glass_full_2m.a` | DAY · LOD0 (transparent glass) | `158 / 8 / 1 / 62 fps` |
| `06-floor-chequered-day.png` | `interior_arch.floor.marble_chequered_bw_3m.a` | DAY · LOD0 · bbox | `50 / 7 / 1 / 61 fps` |
| `07-floor-chequered-batch16.png` | `interior_arch.floor.marble_chequered_bw_3m.a` | DAY · LOD1 · **batch=16** | `770 / 6 / 16 / 64 fps` |
| `08-floor-mosaic-golden.png` | `interior_arch.floor.mosaic_bw_brass_3m.a` | GOLDEN · LOD0 · bbox | `194 / 9 / 1 / 76 fps` |
| `09-ceiling-cove-night.png` | `interior_arch.ceiling.pop_tray_cove_3m.a` | NIGHT · LOD0 (emissive cove) | `570 / 10 / 1 / 59 fps` |
| `10-ceiling-haveli-golden.png` | `interior_arch.ceiling.haveli_coffered_3m.a` | GOLDEN · LOD0 · bbox | `770 / 11 / 1 / 81 fps` |
| `11-niche-aala-night.png` | `interior_arch.niche.aala_mandir_arched.a` | NIGHT · LOD0 (emissive diya) | `434 / 12 / 1 / 62 fps` |
| `12-column-sandstone-golden.png` | `interior_arch.column.sandstone_haveli_3m.a` | GOLDEN · LOD0 · bbox | `458 / 9 / 1 / 63 fps` |
| `13-column-sandstone-lod2.png` | `interior_arch.column.sandstone_haveli_3m.a` | DAY · LOD2 | `106 / 8 / 1 / 64 fps` |
| `14-kitchen-complete-day.png` | `interior_arch.builtin.kitchen_platform_complete_2_4m.a` | DAY · LOD0 · bbox | `714 / 17 / 1 / 64 fps` |
| `15-mandir-grand-night.png` | `interior_arch.builtin.mandir_wall_unit_grand.a` | NIGHT · LOD0 (emissive glow) | `1162 / 12 / 1 / 58 fps` |
| `16-tv-panel-night.png` | `interior_arch.builtin.tv_panel_wall_2_4m.a` | NIGHT · LOD0 (LED halo) | `266 / 12 / 1 / 67 fps` |
| `17-stair-kota-day.png` | `interior_arch.stair.flight_8step_kota.a` | DAY · LOD0 · bbox | `602 / 9 / 1 / 76 fps` |
| `18-stair-kota-lod2.png` | `interior_arch.stair.flight_8step_kota.a` | DAY · LOD2 | `218 / 4 / 1 / 59 fps` |

---

## 6. Demo Room Test-Assembly (3m × 3m × 3m Jaipur Haveli Living/Kitchen)

Every module in `interior_arch` is authored on a strict **1.0m / 2.0m / 3.0m horizontal grid** with **3.0m standard floor-to-ceiling height** (`y = 0` at finished floor base) so Part-2 agents can snap complete rooms with zero gaps. Below is a verified 15-module room assembly combining all structural, surface, trim, and built-in layers:

| Role | Recipe ID | BBox (W×H×D m) | Placement `pos` | `rotY` | Tris (LOD0 / LOD2) |
| --- | --- | --- | --- | ---: | ---: |
| Floor | `interior_arch.floor.marble_chequered_bw_3m.a` | `3.00 × 0.045 × 3.00` | `[0.00, 0.00, 0.00]` | `0°` | `24 / 24` |
| North Wall | `interior_arch.wall.plaster_3m.a` | `3.00 × 3.00 × 0.16` | `[0.00, 0.00, -1.50]` | `0°` | `36 / 12` |
| South Entry Arch | `interior_arch.arch.mughal_cusped_3m.a` | `3.00 × 3.00 × 0.36` | `[0.00, 0.00, 1.50]` | `0°` | `640 / 204` |
| West Window Wall | `interior_arch.wall.window_opening_3m.a` | `3.00 × 3.00 × 0.22` | `[-1.50, 0.00, 0.00]` | `90°` | `120 / 48` |
| East Wall Stub (1m) | `interior_arch.wall.plaster_1m.a` | `1.00 × 3.00 × 0.16` | `[1.50, 0.00, -1.00]` | `90°` | `36 / 12` |
| East Jaali Screen (2m) | `interior_arch.partition.jaali_mughal_2m.a` | `2.00 × 3.00 × 0.14` | `[1.50, 0.00, 0.50]` | `90°` | `98 / 60` |
| Ceiling (POP Cove) | `interior_arch.ceiling.pop_tray_cove_3m.a` | `3.00 × 0.20 × 3.00` | `[0.00, 2.75, 0.00]` | `0°` | `284 / 60` |
| North Skirting | `interior_arch.trim.skirting_marble_3m.a` | `3.00 × 0.105 × 0.03` | `[0.00, 0.03, -1.39]` | `0°` | `36 / 12` |
| North Cornice | `interior_arch.trim.cornice_pop_ornate_3m.a` | `3.00 × 0.16 × 0.16` | `[0.00, 2.63, -1.39]` | `0°` | `36 / 24` |
| NW Corner Column | `interior_arch.column.sandstone_haveli_3m.a` | `0.76 × 3.00 × 0.76` | `[-1.30, 0.00, -1.30]` | `0°` | `228 / 52` |
| NE Corner Column | `interior_arch.column.sandstone_haveli_3m.a` | `0.76 × 3.00 × 0.76` | `[1.30, 0.00, -1.30]` | `0°` | `228 / 52` |
| North Drop Beam | `interior_arch.beam.teak_carved_3m.a` | `3.00 × 0.30 × 0.24` | `[0.00, 2.55, -1.30]` | `0°` | `60 / 24` |
| Kitchen Platform | `interior_arch.builtin.kitchen_platform_complete_2_4m.a` | `2.42 × 1.54 × 0.70` | `[0.00, 0.03, -1.04]` | `0°` | `356 / 72` |
| Mandir Wall Niche | `interior_arch.niche.aala_mandir_arched.a` | `0.78 × 1.12 × 0.32` | `[-1.36, 1.15, -0.85]` | `90°` | `216 / 136` |
| Ceiling Rose + Hook | `interior_arch.ceiling.rose_pop_fan_hook.a` | `0.70 × 0.18 × 0.70` | `[0.00, 2.67, 0.00]` | `0°` | `174 / 32` |
| **Total Room** | **15 snapped modules** | **3.00 × 3.00 × 3.00 m** | — | — | **2,572 / 824** |

---

## 7. Tool & Spec Notes

- **`extrude` Z-origin:** `extrude` extrudes along `z = 0..depth` rather than centered at `z = 0`, so centered arches/arches-in-walls use `pos.z = -depth / 2`.
- **Overhead ceiling orientation in `/objectlab`:** Ceiling modules are authored right-side-up for overhead placement at `y = 2.75–3.0m` (slab at top, coffers/cove LED strips facing downward). Adding an optional underside/worm's-eye camera preset in `/objectlab` would make inspecting ceiling undersides even faster during Part 2.
- **Port isolation:** Running `/objectlab` capture on a dedicated port (`-p 3010`) avoids port 3000 collisions in multi-agent environments.
