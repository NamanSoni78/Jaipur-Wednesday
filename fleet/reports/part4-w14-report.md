# Part 4 — Work Order 14 Report: `theme`, Palette Bible & Full-Library Texture System Audit

- **Agent / Branch**: `part4/w14` (base `f18672c`, V0.20.0 production)
- **Category Scope**: `theme` — **221 recipes** (`wall:110`, `palette:40`, `floor:28`, `roof:23`, `overlay:16`, `showcase:4`) and **173 owned textures** (`public/assets/objects/tex/theme/*.png`)
- **Audit Scope**: Full-library texture audit across all **1,116 PNGs** in `public/assets/objects/tex/**` vs **6,104 recipes**, plus Special Duty §4b (31-zone district palette audit + 60-recipe PBR material honesty spot-audit).
- **Vision Ledger**: `fleet/part4/w14/vision-ledger.jsonl` (**614 distinct rendered frames** personally inspected via native vision)
- **Texture Registry**: `fleet/part4/w14/texture-registry.json`
- **PBR Spot-Audit**: `fleet/part4/w14/pbr-spot-audit-60.json`
- **QA Evidence**: `research/qa/part4-w14/` (**44 PNGs**, max file size **192.7 KB** — all strictly ≤ 200 KB)

---

## 1. Gate & CI Verification Summary

| Gate | Requirement | Result | Evidence |
| --- | --- | --- | --- |
| **Inventory & Drift** | Disk JSONs == `index.json` | **PASS (0 drift)** | `theme`: 221/221; Full catalog: 6,104/6,104 |
| **V1 Full Coverage** | 100% of 221 recipes ≥ 2 inspected frames | **PASS (221/221)** | 442 baseline frames (day + golden/night) |
| **V2 Fix Loop** | Every FAIL fixed & re-verified PASS | **PASS (68/68)** | 136 post-fix re-captures → 68/68 PASS |
| **V3 Volume** | ≥ 600 distinct frames inspected | **PASS (614)** | 442 baseline + 136 re-captures + 12 V4 + 24 V5 |
| **V4 Family Sheets** | ≥ 10 `batch=16` composite sheets | **PASS (12/12)** | `research/qa/part4-w14/v4_b16_*.png` |
| **V5 Context** | ≥ 20 in-situ day/golden/night frames | **PASS (24/24)** | `research/qa/part4-w14/v5_*.png` (8 committed) |
| **V6 GTA-6 Gap Analysis** | Written per-family analysis | **PASS (6/6)** | Section 3 below |
| **V7 Ledger Integrity** | 1-to-1 match with real renders | **PASS** | `fleet/part4/w14/vision-ledger.jsonl` (614 lines) |
| **Build LODs** | `build_lods.py --category theme` | **PASS** | Exit 0, budgets & ratios verified |
| **Objects QA** | `qa_objects.py --category theme` | **PASS (0 err / 0 warn)** | 221 recipes — PASS (0 errors), 0 warning(s) |
| **Textures QA** | `qa_textures.py --category theme` | **PASS (0 err / 0 warn)** | 173 file(s), 0 errors, 0 warnings |
| **Index Rebuild** | `build_index.py` | **PASS (0 drift)** | 6,104 recipes indexed cleanly |
| **TypeScript** | `npx tsc --noEmit` | **PASS (0 errors)** | Exit 0 |
| **Production Build** | `next build --webpack` | **PASS** | Compiled 7.5s, TS 4.1s, 5/5 static pages |

---

## 2. Sub-Family Vision Audit Results (221 / 221 Final PASS)

Every recipe in `theme` was rendered in `/objectlab` (`refcube=1`, LOD0, 1280×800) in DAY + GOLDEN (and NIGHT for emissive/calibration assets), personally inspected via native vision, and logged to `fleet/part4/w14/vision-ledger.jsonl`.

| Sub-Family | Recipes | Baseline PASS | Baseline FAIL | Fixed & Re-Captured | Final PASS | Primary Upgrades Applied |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `wall` | 110 | 77 | 33 | 33 | **110 / 110** | Rebuilt 36 plaster, carved sandstone, wood, metal, and special weathering textures (4× supersampled toroidal-seamless); tuned 7 crushed-black metallic PBR curves |
| `palette` | 40 | 36 | 4 | 4 | **40 / 40** | Fixed `c30` (zinc silver), `c31` (oxidized rust), `c32` (aged teak), and `c36` (Man Sagar water) texture & PBR bindings |
| `floor` | 28 | 24 | 4 | 4 | **28 / 28** | Rebuilt `ground_asphalt_patched`, `stone_marble_white_honed`, `special_lime_splatter`, `special_oil_grease_shop` |
| `roof` | 23 | 15 | 8 | 8 | **23 / 23** | Rebuilt 4 tarp textures (eliminated polka-dot artifacts), 3 tin roof textures + PBR curves, and `fabric_striped_marigold_pink` |
| `overlay` | 16 | 0 | 16 | 16 | **16 / 16** | Rebuilt all 12 weathering cutout alpha textures (`overlay_*_cutout.png`) from cartoon blobs into realistic feathery drips, rust streaks, cracks, moss, and rising damp |
| `showcase` | 4 | 1 | 3 | 3 | **4 / 4** | Automatically resolved via rebuilt plaster, overlay, and sandstone textures; verified across day, golden, and night |
| **Total** | **221** | **153** | **68** | **68** | **221 / 221** | **60 textures rebuilt + 14 recipes PBR-tuned** |

---

## 3. V6: Per-Family GTA-6 Gap Analysis

### 3.1 `wall` (110 recipes)
- **vs GTA 6, this lacked**: Plaster walls (`jaipur_pink_fresh/faded/damp/peeling`, `chuna_aged/flaking`, `mustard_fresh`, `ochre_peeling`, `concrete_plastered_patchy`) had high-frequency MS-Paint blotch noise that read as muddy dirt at medium distance. Carved Rajasthani sandstone (`sandstone_pink/grey/red_carved`) looked like flat button grids instead of chiseled lotus/jali relief. Eight wood planks had visible horizontal tiling seams, and 7 bare/corrugated metals (`brass_aged`, `brass_blackened`, `copper_patina`, `ss_brushed_clean/scratched`, `wrought_iron_dark`, `gi_corrugated_new`) crushed to flat charcoal/black under daylight because of excessive metalness paired with dark albedos and zero specular readability.
- **Fixed by**: Rebuilt 36 wall textures at 4× supersampling (256×256 → 64×64 LANCZOS) with mathematically toroidal-seamless multi-octave lime trowel grain, subtle micro-pitting, chiseled sandstone bevel/shadow relief, seamless vertical wood grain, and directional brushed/corrugated metal shading. Calibrated PBR roughness/metalness curves on all 7 dark metallic wall recipes so highlights catch golden-hour sun honestly while staying physically metallic.

### 3.2 `palette` (40 recipes — `c01`–`c40`)
- **vs GTA 6, this lacked**: Four key material-bible swatches lied about their physical material response: `c30.gi_zinc_silver`, `c31.oxidized_rust_iron`, and `c32.aged_teak_timber` were bound to generic flat matte plaster instead of galvanized zinc, pitted rust, and weathered teak, while `c36.man_sagar_olive_water` rendered as matte opaque mud (`roughness` too high) instead of reflective water.
- **Fixed by**: Bound `c30` to `theme/metal_ss_brushed_clean` (`roughness: 0.32, metalness: 0.82`), `c31` to `theme/metal_rust_stage2_pitted` (`roughness: 0.78, metalness: 0.45`), `c32` to `theme/wood_teak_weathered` (`roughness: 0.76, metalness: 0.0`), and tuned `c36` to `roughness: 0.24, metalness: 0.05`. Verified all 40 swatches including emissive night swatches `c37`–`c40` in NIGHT mode.

### 3.3 `floor` (28 recipes)
- **vs GTA 6, this lacked**: `ground_asphalt_patched` had crude boxy cutouts instead of feathered bitumen repair patches over aggregate; `stone_marble_white_honed` had harsh noisy streaks; `special_lime_splatter` and `special_oil_grease_shop` had hard-edged cartoon spots with visible tile seams.
- **Fixed by**: Rebuilt all 4 textures with seamless toroidal aggregate/veining, organic feathered tar/oil/lime splatter distributions, and verified clean tiling across `batch=16` floor sweeps.

### 3.4 `roof` (23 recipes)
- **vs GTA 6, this lacked**: Worn tarps (`tarp.blue_worn`, `tarp.green_worn`) had glaring circular polka-dot holes that screamed procedural bug; `tarp.*_new` lacked woven HDPE crosshatch; `tin.galvanized/patched/rusted` crushed dark and lacked crisp corrugation highlights; `awning.striped_marigold` had muddied stripe contrast.
- **Fixed by**: Rebuilt all 4 tarp textures with realistic woven HDPE crosshatch, sun-bleaching, and frayed dust streaks (zero polka dots), rebuilt 3 corrugated tin roof textures + tuned PBR roughness/metalness so roof sheets catch sunlight from overhead, and sharpened `fabric_striped_marigold_pink`.

### 3.5 `overlay` (16 recipes — 12 decals + 4 composite demos)
- **vs GTA 6, this lacked**: All 12 alpha-cutout weathering decals (`overlay_*_cutout.png`) looked like hard-edged MS-Paint slime blobs, thick cartoon lightning bolts, or opaque stickers floating over walls — destroying close-up realism on every Jaipur facade that layers them.
- **Fixed by**: Rebuilt all 12 RGBA alpha-cutout textures from scratch at 4× supersampling with physically grounded gravity-driven drip trails, feathered capillary rising damp, fine branching hairline plaster cracks, porous salt efflorescence, rust-bolt weeping stains, and soft-edged soot plumes. Re-verified all 12 overlays and all 4 composite wall demos (`pink_monsoon`, `chuna_moss`, `geru_decay`, `rcc_industrial`) in DAY + GOLDEN.

### 3.6 `showcase` (4 hero calibration assemblies)
- **vs GTA 6, this lacked**: Because `aging.ladder.a`, `district.wall.a`, and `haveli.swatch.a` aggregate the core plasters, carved sandstone, and weathering overlays, the baseline blotchy plaster and cartoon overlays immediately exposed material inconsistency on these hero reference rigs.
- **Fixed by**: Rebuilding the underlying 60 textures resolved all 3 showcase failures directly; verified `aging.ladder.a`, `district.wall.a`, `haveli.swatch.a`, and `pbr.calib.a` across DAY, GOLDEN, and NIGHT lighting (`hero_*.png`).

---

## 4. Top-10 Before / After Visual Upgrades

All 10 side-by-side BEFORE vs AFTER proof frames are committed in `research/qa/part4-w14/`:

| # | Asset ID | Evidence Frame | Visual Upgrade |
| ---: | --- | --- | --- |
| 1 | `theme.showcase.aging.ladder.a` | `research/qa/part4-w14/ba_01_showcase_aging_ladder.png` | Blotchy pink/chuna panels & harsh slime overlays → smooth troweled lime plaster + feathered monsoon weathering |
| 2 | `theme.showcase.haveli.swatch.a` | `research/qa/part4-w14/ba_02_showcase_haveli_swatch.png` | Flat button-grid carved stone & noisy pink plaster → chiseled sandstone relief + warm Jaipur Pink lime wash |
| 3 | `theme.wall.plaster.jaipur_pink_fresh` | `research/qa/part4-w14/ba_03_wall_jaipur_pink_fresh.png` | Muddy blotch-soup plaster → crisp, sunlit canonical Jaipur terracotta-pink trowel finish |
| 4 | `theme.wall.plaster.jaipur_pink_peeling` | `research/qa/part4-w14/ba_04_wall_jaipur_pink_peeling.png` | Noisy patchy spots → layered lime-coat flaking exposing warm surkhi/brick undercoat |
| 5 | `theme.wall.plaster.mustard_fresh` | `research/qa/part4-w14/ba_05_wall_mustard_fresh.png` | High-frequency noise → clean warm Rajasthan mustard stucco |
| 6 | `theme.wall.plaster.chuna_flaking` | `research/qa/part4-w14/ba_06_wall_chuna_flaking.png` | Muddy grey noise → authentic chalky chuna whitewash flaking |
| 7 | `theme.overlay.demo.pink_monsoon` | `research/qa/part4-w14/ba_07_overlay_demo_pink_monsoon.png` | Cartoon blob stain over noisy plaster → natural gravity-fed monsoon damp + grime streaks |
| 8 | `theme.roof.tarp.blue_worn` | `research/qa/part4-w14/ba_08_roof_tarp_blue_worn.png` | Polka-dot procedural artifact → authentic sun-faded woven HDPE blue tarp with dust creases |
| 9 | `theme.floor.asphalt.patched` | `research/qa/part4-w14/ba_09_floor_asphalt_patched.png` | Boxy tiled patch → feathered bitumen repair over seamless asphalt aggregate |
| 10 | `theme.wall.stone.sandstone_pink_carved` | `research/qa/part4-w14/ba_10_wall_sandstone_pink_carved.png` | Flat button-box grid → carved Rajasthani sandstone relief with crisp bevel shadows |

---

## 5. Full-Library Texture System Audit (1,116 PNGs)

Audited all **1,116 PNGs** across 23 folders in `public/assets/objects/tex/**` against all **6,104** catalog recipes (`fleet/part4/w14/texture-registry.json`):

- **Integrity**: **0 missing texture references**, **0 duplicate binary hashes**.
- **`theme` (173 PNGs — W14 owned)**:
  - Rebuilt **60 defective textures** with 4× supersampled toroidal-seamless generation.
  - Automated `seam_visible` flags dropped from **25 → 7** (the remaining 7 are high-contrast vertical stripes/corrugations whose adjacent-column delta naturally exceeds the seam heuristic, visually verified clean in `tex_wrap_rebuilt_opaque.png` and `tex_wrap_rebuilt_overlays.png`).
  - `qa_textures.py --category theme`: **173 files, 0 errors, 0 warnings**.
- **High-Priority Cross-Agent Findings (filed for owning agents — not edited out-of-scope)**:
  1. **`samples/steel_brush_a.png` [HIGHEST IMPACT — used by 1,064 recipes across the entire game]**: Severe wrap seam (`seam=38.0, 8.3×` interior gradient). Fixing this single texture in `samples/` will eliminate visible tiling seams on >1,000 gates, railings, vehicles, and street props.
  2. **Signage (`signage/`, 150 PNGs — W13)**: 103 textures are 128×128 (verify `notes` justification per spec); 46 `seam_visible` flags (expected on non-tiling signboards, but review any background/trim tiles).
  3. **Flat/Blank Textures (2)**: 1 in `roads/` (W17), 1 in `soft_cloth/` (W11) — verify intentional solid fills vs broken procedural export.
  4. **Blurry/Low-Detail Textures (3)**: 1 each in `interior_arch/` (W7), `kitchen_bath/` (W9), `lights/` (W15).
  5. **Unused Textures (9 PNGs — 0 recipe references)**:
     - `kitchen_bath/` (W9): `tile_bath_blue_a.png`, `tile_bath_terracotta_a.png`
     - `micro_details/` (W19): `cracked_plaster_a.png`, `damp_plaster_algae_a.png`, `rust_drip_wall_a.png`, `salt_efflorescence_a.png`
     - `samples/`: `shop_sign_ai_a.png`
     - `street/` (W16): `chain_link_cutout.png`
     - `vehicles/` (W12): `seat_fabric_a.png`

---

## 6. Special Duty §4b — District Palette & PBR Material Curve Audits

### 6.1 District Palette Compliance (`tools/part2/audit_district_palette.py`)
- **Baseline (`f18672c` / `research/qa/part2-w32/district-palette-audit.json`)**:
  - **Zones audited**: 30 numbered zones (`z01`–`z30`; `z_vibes` contains ambient props, not district walls).
  - **Total wall placements**: **387,692**
  - **Off-bible wall placements**: **10,298 (2.66% overall)**
  - **Highest off-bible zones**: `z19` (D3, **7.45%**), `z21` (D1, **7.30%**), `z04` (D5, **6.85%**), `z23` (D1, **6.81%**), `z29` (D4, **6.53%**).
  - **Gate verdict**: **ALL 30 zones ≤ 8.0% — PASS.**
- **Post-W14 Verification**: W14 preserved 100% of `theme` recipe IDs, categories, and variant names (`0` drift in `index.json`, `0` world chunk edits). All 30 zones remain identical at **2.66% overall / 7.45% max (≤ 8.0% PASS)** with upgraded physical textures underneath.

### 6.2 PBR Material Curve Honesty Spot-Audit (60 Random Recipes, `seed=20261214`)
Audited 60 randomly sampled recipes across the entire 6,104-recipe catalog (`fleet/part4/w14/pbr-spot-audit-60.json`). **57/60** passed physical roughness/metalness checks; **3 gross violations** are filed below for their owning agents:

| Owner | Recipe ID | Material | Texture | Current Value | Issue & Recommended Fix |
| --- | --- | --- | --- | --- | --- |
| **W1** | `walls_gates.gate.steel_double_bars.w360_spears` | `mat[3]` | `samples/steel_brush_a` | `metalness: 0.25` | Bare brushed steel behaves like plastic/paint; raise `metalness` to `0.75–0.95`. |
| **W1** | `walls_gates.gate.steel_double_sheet_bars.w360_rusted` | `mat[3]` | `samples/steel_brush_a` | `metalness: 0.30` | Bare brushed steel frame too dielectric; raise `metalness` to `0.75–0.95`. |
| **world/handmade** | `handmade_z29.craft.print_karkhana_2f` | `mat[3]` | `theme/stone_slate_dark` | `metalness: 0.45` | Slate masonry assigned metallic response; lower `metalness` to `0.0–0.05`. |

---

## 7. Scope & Hygiene Checklist

- Only modified/added files inside W14's exclusive scope:
  - `public/assets/objects/catalog/theme/*.json` (14 PBR-tuned recipes)
  - `public/assets/objects/tex/theme/*.png` (60 rebuilt textures)
  - `research/qa/part4-w14/` (44 QA PNGs ≤ 192.7 KB + `capture_w14.py`)
  - `fleet/part4/w14/` (`vision-ledger.jsonl`, `texture-registry.json`, `pbr-spot-audit-60.json`)
  - `fleet/reports/part4-w14-report.md`
- Zero edits to `src/**`, `public/world/**`, `tools/**`, `docs/**`, `package.json`, shared markdowns, or other agents' categories.
- Zero credentials, zero `node_modules`/`.next` artifacts committed.
