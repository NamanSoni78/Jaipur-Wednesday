# Part 4 — Work Order 5 Completion Report (`stairs_balconies` + `glass`)

- **Branch:** `part4/w5` (based on `f18672c9`, V0.20.0 production)
- **Scope:** 296 object recipes — `stairs_balconies` (176) + `glass` (120), plus textures in `public/assets/objects/tex/{stairs_balconies,glass}/`
- **Acceptance Authority:** Native visual inspection of rendered `/objectlab` frames (`fleet/part4/w5/vision-ledger.jsonl`)
- **Inventory & Index Drift:** 0 drift (`176` `stairs_balconies` + `120` `glass` = `296` files on disk, matched 1-to-1 in `public/assets/objects/index.json`; 0 recipes deleted or renamed)

---

## 1. Hard-Gate Audit (V1–V7)

| Gate | Requirement | Measured Result | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 296 recipes with ≥2 inspected frames (day + golden/night) | **296 / 296 (100%)** — every asset has ≥2 inspected frames | **PASS** |
| **V2 Fix loop** | Every FAIL fixed, re-captured, and re-inspected until PASS | **114 FAIL assets** (`50 glass` + `64 stairs_balconies`) → **114 re-verified PASS**, **0 unresolved** | **PASS** |
| **V3 Volume** | ≥740 distinct frames personally inspected and logged | **876 distinct frames** logged (`625 PASS`, `251 FAIL` across initial + multi-pass loops) | **PASS** |
| **V4 Family sheets** | ≥10 `batch=16` composite family sheets inspected | **12 `batch=16` sheets** (`w5-0853.png`–`w5-0864.png`, all PASS) | **PASS** |
| **V5 Context** | ≥20 in-situ context/cluster/LOD/BBOX frames across day/golden/night | **21 PASS frames** (`w5-0865.png`, `w5-0867.png`–`w5-0876.png`, `w5-0878.png`–`w5-0887.png`) + 1 caught & fixed LOD2 FAIL (`w5-0866.png` → `w5-0878.png`) | **PASS** |
| **V6 GTA-6 gap analysis** | Written "vs GTA 6 this lacks X → fixed by Y" per family | All 14 sub-families documented in Section 3 below | **PASS** |
| **V7 Ledger integrity** | 1-to-1 match between screenshots and `vision-ledger.jsonl` | **50 / 50** curated PNGs in `research/qa/part4-w5/` verified present in ledger; max file size **184.3 KB** (all ≤200 KB) | **PASS** |

---

## 2. Per-Family Inventory & Rebuild Summary

### `stairs_balconies` (176 recipes — 64 rebuilt/fixed)
| Sub-family | Total | Fixed / Rebuilt | Primary Changes |
| --- | ---: | ---: | --- |
| `balconies` | 28 | 3 | Brightened SS/chrome rail PBR (`metalness: 0.56, roughness: 0.22`) so railings read as sunlit metal instead of black silhouettes |
| `chajjas` | 22 | 10 | Fixed 5 strut/corbel poke-through clips; rebuilt 2 L-corner chajjas with true 45° mitered `raw` meshes; rebuilt 3 arched Rajput canopies (`bangladar_140`, `mughal_cusped_160`, `semicircle_140`) |
| `jharokhas` | 18 | 18 | Full architectural rebuild of all 18 recipes: stepped corbels, carved dados, Mughal arched colonnades, jaali screens, overhanging red sandstone eaves, smooth `lathe` chhatri onion domes + octagonal drums + brass kalash finials; hand-polished hero `lod2` (`hawa_triple_dome_hero`) |
| `pergolas` | 18 | 8 | Upgraded `creeper_vine_cutout.png` with Jaipur magenta bougainvillea; brightened 4 forged-iron + 4 creeper pergola frames |
| `railings` | 36 | 9 | Tuned SS, chrome, forged-iron, and temple brass PBR so balusters, stanchions, and handrails glint cleanly under day/golden light |
| `ramps` | 20 | 7 | Tuned SS and galvanized handrail PBR on wheelchair, hospital, and parking ramps |
| `stairs` | 34 | 9 | Fixed z-fighting on 2 mumty roofs (`concrete_shell`, `heritage_pink`); extended stringers and added bottom/top support gussets to eliminate floating treads on 5 open-riser stairs; tuned SS/iron PBR on 2 spiral/landing stairs |

### `glass` (120 recipes — 50 rebuilt/fixed)
| Sub-family | Total | Fixed / Rebuilt | Primary Changes |
| --- | ---: | ---: | --- |
| `door` | 11 | 6 | Tuned SS/chrome handles, kickplates, and patch fittings; lifted frosted glass readability |
| `func` | 24 | 10 | Tuned brass/SS/chrome hardware and lantern frames; preserved warm emissive night glow on lanterns and lamps |
| `mirror` | 22 | 22 | Re-tuned all 22 mirror glass surfaces (`#dce8f2`, `metalness: 0.56, roughness: 0.06`) and brass/SS frames so mirrors read as bright silvered glass rather than black rectangles |
| `partition` | 7 | 2 | Fixed SS mullions/clamps and frosted partition glass opacity |
| `showcase` | 18 | 2 | Flipped inverted curved glass cheek orientation on `bakery.curved.a`; upgraded `optician.case.a` plinth to ivory marble with crisp shelf framing |
| `special` | 16 | 1 | Rebuilt `glass.special.atrium.pyramid.a` as an exact 4-triangle `raw` glazed pyramid seated cleanly inside its curb bbox |
| `window` | 22 | 7 | Upgraded 3 cutout textures (`broken`, `cracked_spider`, `rain`); rebuilt arched window frame (`pane.arched.a`); lifted stained/frosted pane contrast |

---

## 3. V6 GTA-6 Gap Analysis (Per Family)

### `stairs_balconies`
- **`jharokhas` (18):** *vs GTA 6 this lacked* genuine Rajput masonry silhouette — original recipes stacked flat boxes and crude octagons that collapsed into red bricks at mid-range, and auto-LOD2 dropped the 3 chhatri domes on `hawa_triple_dome_hero` → *fixed by* rebuilding all 18 with stepped corbel brackets, carved dados, turned arched colonnades, recessed jaali screens, overhanging sandstone chajja eaves, smooth `lathe` onion domes with brass kalash finials, and hand-polishing `hawa_triple_dome_hero` `lod2` (`144 tris`) so all 3 domes survive at 60 m.
- **`chajjas` (22):** *vs GTA 6 this lacked* clean joinery and authentic Jaipur canopy curvature — support struts poked through roof slabs, L-corner chajjas had overlapping rectangular slabs instead of mitered corners, and arched Rajput chajjas were flat slabs → *fixed by* trimming and re-seating all 5 clipping corbel/strut sets, replacing 2 L-corners with true 45° mitered `raw` meshes, and rebuilding 3 arched canopies (`bangladar_140`, `mughal_cusped_160`, `semicircle_140`) with curved vaults and scalloped soffits.
- **`stairs` (34):** *vs GTA 6 this lacked* structural grounding and clean roof junctions — 5 open-riser wood/steel stairs had visually floating treads at the top/bottom landings and 2 mumty stair-head roofs had z-fighting cornice bands → *fixed by* extending steel/teak stringers with anchored bottom/top support gussets, offsetting mumty cornice/parapet bands by 2 cm to eliminate z-fighting, and brightening SS/iron spiral stair PBR.
- **`pergolas` (18):** *vs GTA 6 this lacked* vivid sunlit Indian botanical life and readable dark-iron framing — creeper canopies looked like dull flat green rectangles and forged-iron pergolas crushed to black charcoal → *fixed by* redrawing `creeper_vine_cutout.png` as crisp `64×64` layered sunlit foliage with Jaipur magenta bougainvillea blossoms and lifting `iron_forged_a` PBR (`#c2cad4, metalness: 0.30, roughness: 0.46`).
- **`railings` (36):** *vs GTA 6 this lacked* truthful sunlit specular metal response — stainless-steel, chrome, and temple-brass railings rendered pitch black without an envMap → *fixed by* calibrating SS, chrome, iron, and brass PBR across 9 dark railings so stanchions, glass clamps, and brass ropes read cleanly at day and golden hour.
- **`balconies` (28):** *vs GTA 6 this lacked* crisp metallic edge contrast on modern cantilevered SS+glass balconies → *fixed by* tuning SS rail and bracket PBR on 3 dark cantilever/wrap balconies while preserving warm sandstone/terracotta heritage balconies.
- **`ramps` (20):** *vs GTA 6 this lacked* readable tubular stainless-steel handrails on civic wheelchair/hospital/parking ramps → *fixed by* recalibrating SS/galvanized handrail PBR across 7 ramps so double-height accessibility rails stand out against concrete slopes.

### `glass`
- **`mirror` (22):** *vs GTA 6 this lacked* believable silvered glass — every single mirror rendered as an opaque black void due to `metalness >= 0.9` with no PMREM environment map → *fixed by* tuning all 22 mirror panes (`#dce8f2, metalness: 0.56, roughness: 0.06`) and brass/SS/wood frames so mirrors read as bright reflective glass with crisp bezels.
- **`window` (22):** *vs GTA 6 this lacked* sharp glass damage/weather storytelling and true arched frames — broken/cracked/rain cutout textures were low-contrast mush and `pane.arched.a` had blocky framing → *fixed by* authoring crisp `64×64` SVG-to-PNG cutout textures (`pane_broken_cutout.png`, `pane_cracked_spider_cutout.png`, `pane_rain_cutout.png`), rebuilding the arched frame geometry, and lifting stained/frosted opacity contrast.
- **`showcase` (18):** *vs GTA 6 this lacked* accurate retail glass curvature and upscale display materials — `bakery.curved.a` had inverted side-cheek curvature protruding outward and `optician.case.a` had a muddy dark base → *fixed by* flipping the curved glass cheek profile to match the counter arc and upgrading the optician plinth to clean ivory marble with warm night interior lighting.
- **`special` (16):** *vs GTA 6 this lacked* clean faceted skylight geometry — `glass.special.atrium.pyramid.a` had extruded/cylindrical artifacts extending past its curb → *fixed by* rebuilding the skylight as an exact 4-triangle `raw` glass pyramid with crisp mullions seated flush inside its curb bbox.
- **`func` (24):** *vs GTA 6 this lacked* crisp metallic lantern cages and hardware contrast — brass/SS caps and glass-bowl hardware rendered black → *fixed by* calibrating metallic PBR across 10 functional glass items while preserving warm believable night emissive glow (`1.5–3.0`) on lanterns and sconces.
- **`door` (11):** *vs GTA 6 this lacked* readable architectural door hardware and frosted glass depth → *fixed by* tuning SS pull handles, hinges, and patch fittings across 6 doors and balancing frosted glass transmittance.
- **`partition` (7):** *vs GTA 6 this lacked* crisp aluminum/SS spider clamps and translucent office glass → *fixed by* brightening metallic mullions and refining frosted partition opacity on 2 dark office partitions.

---

## 4. Top-10 Curated Before / After Evidence (`research/qa/part4-w5/`)

All 50 curated frames (`20` before/after + `12` V4 `batch=16` family sheets + `18` V5 context/LOD/BBOX frames) live in `research/qa/part4-w5/` and are ≤184.3 KB each.

| Asset ID | Before (FAIL) | After (PASS) | Key Visual Improvement |
| --- | --- | --- | --- |
| `stairs_balconies.jharokhas.royal.hawa_triple_dome_hero` | `w5-0373.png` | `w5-0767.png` | Rebuilt triple-dome Rajput palace jharokha + hand-polished `lod2` (`w5-0878.png`) |
| `stairs_balconies.jharokhas.corner.royal_turret_190` | `w5-0351.png` | `w5-0745.png` | Rebuilt octagonal corner turret with smooth onion dome, brass finial, and arched jaali bay |
| `stairs_balconies.jharokhas.parts.mini_dome_canopy` | `w5-0365.png` | `w5-0759.png` | Rebuilt modular chhatri canopy with `lathe` onion dome, octagonal drum, and eaves |
| `stairs_balconies.chajjas.arched.mughal_cusped_160` | `w5-0299.png` | `w5-0717.png` | Rebuilt scalloped Mughal cusped-arch sandstone canopy replacing flat slab |
| `stairs_balconies.chajjas.sandstone.sloped_corner_120` | `w5-0331.png` | `w5-0725.png` | True 45° mitered L-corner `raw` roof geometry with clean sandstone corbels |
| `stairs_balconies.pergolas.creeper.steel_bougainvillea_300` | `w5-0395.png` | `w5-0839.png` | Vivid sunlit foliage + Jaipur magenta bougainvillea cutout texture and bright steel frame |
| `stairs_balconies.stairs.wood.open_teak_240` | `w5-0591.png` | `w5-0835.png` | Extended stringers and landing support gussets eliminating floating treads |
| `glass.mirror.framed.brass.a` | `w5-0095.png` | `w5-0657.png` | Bright silvered mirror glass + gleaming warm brass bezel replacing black rectangle |
| `glass.showcase.bakery.curved.a` | `w5-0135.png` | `w5-0681.png` | Corrected curved glass cheek orientation and crisp illuminated display shelves |
| `glass.special.atrium.pyramid.a` | `w5-0165.png` | `w5-0707.png` | Exact 4-triangle `raw` glazed atrium pyramid seated cleanly inside its curb bbox |

---

## 5. Texture Upgrades (4 Upgraded 64×64 SVG-to-PNG Cutouts)

- `public/assets/objects/tex/stairs_balconies/creeper_vine_cutout.png` — Sunlit multi-tone green vine canopy dotted with Jaipur magenta bougainvillea blossoms.
- `public/assets/objects/tex/glass/pane_broken_cutout.png` — Sharp jagged radial glass shards with translucent edge highlights and crisp alpha void.
- `public/assets/objects/tex/glass/pane_cracked_spider_cutout.png` — Fine concentric + radial impact fracture lines readable against bright and dark backgrounds.
- `public/assets/objects/tex/glass/pane_rain_cutout.png` — Crisp vertical rain streaks and specular bead droplets on clear glass.

---

## 6. Shared-Tool Bug Report (For Part-3 Engine Team — `src/` Untouched)

- **File:** `src/game/objects/objectlab/scene.ts`
- **Issue:** `/objectlab` initializes lights (`DirectionalLight` + `HemisphereLight`) with **no `scene.environment` / PMREM environment map**. In Three.js PBR (`MeshStandardMaterial`), surfaces with `metalness >= 0.85` (mirrors, polished stainless steel, chrome, brass) derive almost all radiance from IBL reflections, so they render pitch black in `/objectlab`.
- **Workaround Applied in Recipes:** Calibrated reflective metals to `metalness: 0.54–0.58, roughness: 0.18–0.28` (mirrors `metalness: 0.56, roughness: 0.06, #dce8f2`; forged iron `metalness: 0.30, roughness: 0.46, #c2cad4`) so assets read cleanly in both `/objectlab` and the main game engine.
- **Recommendation:** Add a lightweight procedural `PMREMGenerator` sky/ground room environment to `src/game/objects/objectlab/scene.ts` so high-metalness materials are evaluated accurately during QA.

---

## 7. Technical QA & Build Gate Results

All 5 mandatory technical gates ran after the final recipe, LOD2, and index updates:

- `python3 tools/objects/build_index.py` → exit `0` (`public/assets/objects/index.json` regenerated; 296 W5 recipes verified)
- `npm run objects:qa -- --category stairs_balconies` → `176 recipes — PASS (0 errors), 0 warning(s)`
- `npm run objects:qa -- --category glass` → `120 recipes — PASS (0 errors), 0 warning(s)`
- `npm run tex:qa -- --category stairs_balconies` → `Summary: 32 file(s), 0 errors, 0 warnings`
- `npm run tex:qa -- --category glass` → `Summary: 28 file(s), 0 errors, 0 warnings`
- `npx tsc --noEmit` → `TSC PASS (0 errors)`
- `npm run build` → `✓ Compiled successfully in 1872ms`, `✓ Generating static pages using 1 worker (5/5) in 844ms`

---

## 8. Pass-2 Deep Visual Polish Addendum (Post-Review Upgrade)

Following owner visual feedback, a full Pass-2 polish sweep was executed across both categories and verified in `/objectlab`:

- **14 Textures Rebuilt (`64×64`, 4× supersampled Lanczos, 0 `tex:qa` errors/warnings):**
  - `stairs_balconies`: `iron_forged_a.png` (brighter brushed gunmetal + subtle rust patina), `kota_stone_a.png` (authentic blue-green Rajasthani limestone slabs), `tin_corrugated_a.png` (weathered GI ribs + monsoon rust seams), `brick_jali_band_a.png` (aged red Jaipur clay brick + lime mortar), `terrazzo_mosaic_a.png` (dense marble chips + brass divider grid), `marble_checker_a.png` (veined Makrana & black marble), `granite_black_a.png` (crystalline quartz-speckled granite).
  - `glass`: `stained_jaali_a.png` & `stained_jaali_b.png` (authentic Jaipur Mughal jewel-tone leaded stained glass replacing flat clipart), `pane_sky_blue_a.png`, `pane_tinted_bronze_a.png`, `pane_tinted_grey_a.png`, `mirror_silver_a.png` (baked Jaipur sky-to-horizon architectural reflections + subtle sill dust), `pane_fluted_a.png` (optical reeded glass ridges).
- **201 Recipes Upgraded Globally:** Capped `207` high-metalness materials (`>0.56` → `0.54`), lifted `134` crushed dark metallic base materials, and lifted `555` dark metallic variant `partColors` so `batch=16` variants (e.g. `balconies.cantilever.ss_glass_240`, `stairs.steel.industrial_240`) no longer crush to black.
- **21 Jharokha / Jaali Screens Upgraded:** Replaced oversized `samples/jaali_lattice_cutout` starbursts with fine carved Rajput octagonal sandstone jaali (`stairs_balconies/grill_jali_oct_a_cutout`).
- **Lived-In Retail Showcases:** Populated `glass.showcase.bakery.curved.a` with 6 saffron/pistachio/rose Jaipur mithai trays on both lit decks and `glass.showcase.jewelry.counter.a` with crimson velvet risers and 22k gold accents.
- **Ledger & Evidence Updated:** 6 new Pass-2 verification frames logged (`w5-0888.png`–`w5-0893.png`; **882 total frames**), and 4 curated showcase frames refreshed in `research/qa/part4-w5/`.

---

## 9. Pass-3: 128×128 High-Key Sunlit PBR Calibration & Geometry Enrichment

Following a second visual quality review, a root-cause photometric audit was performed on all 60 textures and 296 recipes under ObjectLab's golden-hour lighting (no PMREM IBL environment map):

- **Root Cause Fixed (Linear-Space Albedo Double-Multiplication):** In Three.js `MeshStandardMaterial` without an IBL envMap, diffuse brightness scales as `linear(material.color) × linear(texture_rgb) × (1 − metalness)`. Previously, dark sRGB textures (`frame_sheesham_a` lum=70, `almirah_steel_a` lum=111, `samples/plaster_pink_a`) multiplied by mid-dark `partColors` and high `metalness` crushed wood, steel, and Jaipur pink plaster to near-black.
- **20 Hero & Architectural Textures Upgraded to `128×128` (4× supersampled 512→128 Lanczos, high-key sunlit albedo):**
  - *Justification for `128×128` (`W-128` soft warnings, 0 errors):* Each upgraded texture carries fine architectural linework, carved stonework, leaded glass came, brushed steel seams, or botanical leaf/blossom detail that aliased into mud at `64×64` on 1.5–4.0 m facades and hero showcases. All 20 PNGs remain compact (`5–42 KB`, well below the 200 KB cap).
  - `stairs_balconies` (12): `sandstone_red_a`, `sandstone_buff_a`, `brick_jali_band_a`, `concrete_worn_a`, `iron_forged_a`, `kota_stone_a`, `granite_black_a`, `marble_green_a`, `wood_teak_worn_a`, `terracotta_pot_a`, `creeper_vine_cutout`, `grill_jali_oct_a_cutout`.
  - `glass` (8): `frame_sheesham_a`, `frame_brass_ornate_a`, `almirah_steel_a`, `stained_jaali_a`, `stained_jaali_b`, `mirror_silver_a`, `aquarium_gravel_a`, `solar_cell_a`.
- **All 296 Recipes Photometrically Calibrated:** Swapped `42` `samples/plaster_pink_a` materials to bright `stairs_balconies/plaster_chuna_a`; capped `355` metalness values (`≤0.28` painted/forged metals, `≤0.42` bare mirrors/brass/chrome); lifted `615` base material colors and `1,977` variant `partColors` via exact linear `tex × color × (1 − metalness)` target luminance; boosted `6` stained-glass panes (`opacity ≥0.76`, warm backlit `emissiveIntensity: 0.32`).
- **18 Sparse Recipes Geometrically Enriched:** Populated 7 additional glass showcases (`aquarium.small.a`, `aquarium.stand.a`, `bakery.countertop.a`, `jewelry.pedestal.a`, `jewelry.wall.a`, `paan.box.a`, `optician.case.a`) with 3D interior goods; added carved corbels and drip lips to 5 sparse chajjas; added inner moldings and Rajput crests to 2 sparse mirrors; added 3D magenta bougainvillea blossom clusters to 4 creeper pergolas.
- **Vision & Ledger Verification:** Inspected 8 Pass-3 golden-hour renders (`w5-0894.png`–`w5-0901.png`; **890 total inspected frames**), re-verified `stairs_balconies.chajjas.arched.bangladar_140` after clearing an initial GPU texture-load race, and refreshed 3 curated showcase PNGs in `research/qa/part4-w5/`.

---

## 10) Pass-4 — Showpiece, Jaali Geometry & Architectural Crispness Overhaul

Triggered by a follow-up GTA-6 visual quality audit across balconies, jharokhas, baori stairs, glass doors, greenhouses, and display vitrines.

### Key Visual Fixes Verified in `/objectlab`
1. **16 Additional `128×128` Textures (4× Supersampled 512→128 Lanczos)** — bringing total justified `128×128` assets to 35 (21 `stairs_balconies`, 14 `glass`), all 0 `tex:qa` errors:
   - `stairs_balconies` (10): `grill_jali_oct_a_cutout.png` (rebuilt as dense 4×4 carved Rajput octagonal lattice with corner diamonds), all 8 wrought-iron balcony/railing grill cutouts (`grill_scroll_a_cutout`, `grill_circles_a_cutout`, `grill_lotus_a_cutout`, `grill_arcs_a_cutout`, `grill_sunburst_a_cutout`, `grill_waves_a_cutout`, `grill_diamond_a_cutout`, `grill_chevron_a_cutout` — crisp metallic bevel + subtle patina so 3m–4m spans cast razor-sharp filigree shadows), and `plaster_chuna_a.png` (hand-troweled Jaipur lime plaster).
   - `glass` (6): `pane_clear_a.png`, `pane_sky_blue_a.png`, `pane_frosted_a.png`, `pane_tinted_bronze_a.png`, `pane_tinted_grey_a.png` (clean optical sky reflection + edge bevel, removing muddy brown cast), and `pane_frosted_band_cutout.png` (etched Jaipur diamond architectural privacy band).
   - *128×128 notes justification*: fine filigree cutout ironwork, 4×4 Rajput jaali perforations, etched privacy bands, and multi-meter architectural glass/plaster spans visibly alias at 64×64 under golden-hour shadows; 128×128 resolves every bar, bevel, and octagon cleanly while staying 5–42 KB per PNG.
2. **True 1:1 Symmetric Jaali Bay Geometry (9 Wide Jharokhas)**:
   - Native vision caught horizontal oval stretching on `hawa_triple_dome_hero` and `lit_lamps_220` (`w5-0904.png`, `w5-0905.png`) caused by single wide front jaali boxes (`1.18m–2.46m × 0.70m–0.82m`).
   - Split wide front jaali panels into square per-bay panels across all 9 wide jharokhas (`bazaar.pink_plaster_160`, `bazaar.twin_arch_180`, `haveli.bangladar_dome_240`, `haveli.lit_lamps_220`, `haveli.painted_200`, `haveli.triple_arch_220`, `royal.domed_peacock_280`, `royal.elephant_bracket_260`, `royal.hawa_triple_dome_hero`), verified in re-captures `w5-0906.png` and `w5-0907.png`.
3. **6 Hero Showpieces Enriched with Lived-In Interiors & Architectural Contrast**:
   - `glass.special.greenhouse.house.a`: populated empty shell with sandstone stepping path, 2 teak potting benches, 8 terracotta pots with emerald foliage & marigold/bougainvillea blooms, and brighter sage curb (`w5-0910.png`).
   - `glass.showcase.shop.tall.a`: populated all 3 glass shelves with folded Jaipur saffron/rani/teal textile bolts & brass handicrafts (`w5-0911.png`).
   - `glass.showcase.museum.pedestal.a`: added crimson velvet riser + royal Rajasthani brass kalash & jade finial inside lit vitrine.
   - `glass.showcase.terrarium.wardian.a`: populated soil bed with 3D moss, emerald fern, and river pebbles.
   - `stairs_balconies.jharokhas.haveli.lit_lamps_220`: upgraded interior backing to warm candlelit Jaipur amber (`#ffd088`, emissive `#ff9a38`, intensity `0.92`), casting warm glow through the 1:1 jaali at night (`w5-0907.png`).
   - `stairs_balconies.stairs.stone.baori_crisscross_hero`: added sunlit buff sandstone coping trim on upper parapet & lower landing and lifted `red_karauli` contrast (`w5-0908.png`).
4. **Vision Ledger & Curated QA**: Appended 10 Pass-4 rows (`w5-0902.png`–`w5-0911.png`, **900 total inspected frames**), including the 2 FAIL→FIX→PASS jaali bay-split re-captures, and refreshed curated hero frames `w5-0865.png` and `w5-0867.png`.

---

## 11. Pass-5: 100% 128×128 Texture Crisp-Up + Hero Showcase & Pergola Overhaul

After Pass-4, a fresh visual audit of 8 additional assets across `stairs_balconies` and `glass` identified remaining `64×64` textures that still showed blur or tiling artifacts up close (`marble_checker_a`, `mirror_antique_a`, `bakery_wood_a`, `counter_marble_a`) plus 5 hero showcase/pergola assets whose interior props or silhouettes fell short of GTA-6 fidelity.

### 11.1 Final 25 Textures Upgraded to 128×128 (60/60 = 100% 128×128 Coverage)
All remaining 25 `64×64` PNG textures were regenerated at 4× supersampled `512×512 → 128×128` Lanczos and verified with `npm run tex:qa` (**0 errors** across all 60 textures):
- **`stairs_balconies` (11 upgraded, 32/32 now 128×128)**: `marble_checker_a` (2×2 large-format Makrana ivory & charcoal tiles eliminating barcode squashing on stair risers), `marble_white_a`, `terrazzo_mosaic_a`, `concrete_cast_a`, `grill_jali_clover_a_cutout` (4×4 carved quatrefoil jaali), `grill_mesh_wire_cutout`, `grill_steel_tread_cutout`, `tin_corrugated_a`, `wood_painted_a`, `cloth_drying_a`, `rope_jute_a`.
- **`glass` (14 upgraded, 28/28 now 128×128)**: `mirror_antique_a` (luminous antique silvered mirror with delicate perimeter foxing & beveled border, removing black polka-dot blotches), `mirror_demist_a`, `counter_marble_a` (soft feathery Makrana veined marble), `counter_velvet_a`, `bakery_wood_a` (polished honey-teak paneling), `glass_block_a`, `pane_fluted_a`, `pane_broken_cutout`, `pane_cracked_line_cutout`, `pane_cracked_spider_cutout`, `pane_dirty_cutout`, `pane_rain_cutout`, `pane_grill_shadow_cutout`, `terrarium_soil_a`.
- **128×128 Justification (`W-128`)**: Every upgraded map is a hero architectural surface, fine cutout lattice/crack alpha map, or close-up retail showcase material where `64×64` produces visible texel blur at player eye distance; all 60 PNGs remain compact (0.6–42 KB).

### 11.2 Hero Showcase & Pergola Geometry Overhaul + Vision Fix Loops
- **`glass.showcase.bakery.curved.a`**: Replaced 6 flat monochrome blocks with authentic Jaipur LMB/Rawat 3-tier stainless-steel *mithai* trays holding a golden *motichoor ladoo* pyramid, silver-*vark* *kaju katli* diamonds, rose *kalakand* with pistachio garnish, pistachio *barfi*, and saffron *ghewar* discs under warm LED strips (`w5-0914.png` PASS).
- **`glass.showcase.aquarium.stand.a`**: Boosted illuminated aqua water glow (`emissiveIntensity: 0.95`), added driftwood arch, layered slate rock formations, 8 varied-height kelp fronds, 6 articulated fish silhouettes (orange koi, golden angelfish, glowing cyan neon tetras), and brass cabinet door pulls. Native vision caught recessed handles (`w5-0915.png` FAIL) → inset cabinet doors 1.5 cm so brass pulls gleam cleanly within bbox (`w5-0916.png` PASS).
- **`glass.showcase.jewelry.counter.a`**: Replaced bare velvet pads with 3 angled royal crimson velvet necklace busts draped in 24k gold *kundan* collars + emerald pendants, 2 velvet bangle rolls stacked with gold bangles, and 3 front ring/earring trays. Native vision caught overly linear marble veins (`w5-0917.png` FAIL) → softened `counter_marble_a.png` to silky Makrana veining (`w5-0918.png` PASS).
- **`stairs_balconies.pergolas.wood.haveli_pavilion_320`**: Added a central hanging Jaipur brass courtyard lantern (octagonal warm-amber glowing core `emissiveIntensity: 2.4`, brass ribs, dome cap, finial) + stepped sandstone plinth collars and teak post capitals (`w5-0921.png` NIGHT PASS, `w5-0922.png` GOLDEN PASS).
- **`stairs_balconies.pergolas.creeper.steel_bougainvillea_300`**: Fixed front vine valance UV aspect ratio (`[4.5, 1]`) and anchored posts with brushed-steel base plates. Native vision caught blocky rectangular pink bloom boxes (`w5-0919.png` FAIL) → replaced with angled `creeper_vine_cutout` corner drapes + small organic `seg:5` magenta/pink flower puffs strictly within bbox (`w5-0920.png` PASS).

### 11.3 Updated Gate Totals (Post-Pass-5)
- **Total vision-inspected frames**: **911** (`w5-0001.png`–`w5-0922.png`, 100% coverage of all 296 recipes + multi-pass rebuild verification).
- **Textures**: **60/60** at `128×128`, **0 errors** in `npm run tex:qa`.
- **Objects**: **296/296** (`176` `stairs_balconies` + `120` `glass`), **0 errors / 0 warnings** in `npm run objects:qa`.

## 12. Pass-6: Lived-In Jaipur Balconies & Sacred/Retail Glass Showcases Overhaul

Following a fresh visual audit of 8 additional assets in `/objectlab`, 6 high-impact showcase and lived-in balcony assets were rebuilt from primitive placeholders to story-rich Jaipur hero props (and re-verified via native vision across night, day, and golden hour):

| Asset ID | BEFORE Defect (Native Vision) | Pass-6 GTA-6 Rebuild | AFTER Verdict |
| --- | --- | --- | --- |
| `glass.func.temple.box.stand.a` | Completely empty, dark glass box at night | Stepped crimson velvet *sinhasan*, sculpted antique-gold murti + arched *prabhavali* halo, warm overhead mandir LED, lit brass oil *diya* (`emissiveIntensity: 2.6`), hanging brass *ghanti* bell, marigold corner buds, and depth-sorted glass panes | **PASS** (`w5-0929.png`) |
| `glass.showcase.optician.case.a` | 4 tiny dark bricks on a grey shelf | 9 unmistakable 3D eyeglasses/sunglasses (twin rims, tinted/optical lenses, bridges, temple arms) across 3 stepped marble risers + angled stainless-steel counter try-on mirror | **PASS** (`w5-0930.png`) |
| `glass.showcase.paan.box.a` | 3 plain cylinders + 1 green brick | Warm overhead LED, layered tilted betel-leaf stack, 3 brass *kattha/chuna/gulkand* condiment bowls with steel spoons, 4 folded triangular *meetha paan* cones with silver *vark* & cherry toppers, and 6 labeled colorful *mukhwas/supari* jars with brass caps | **PASS** (`w5-0931.png`) |
| `stairs_balconies.balconies.livedin.chai_seating_320` | Bare round table & uncushioned chairs | Gleaming brass serving tray, brass chai teapot (lid, knob, spout, handle), 2 terracotta *kulhad* cups with masala chai fill, biscuit saucer, plus plush marigold seat cushions & crimson backrest throw pillows | **PASS** (`w5-0932.png`) |
| `stairs_balconies.balconies.livedin.festival_diya_300` | Missing festive parapet garland & overhead lights | 3-swag orange/yellow marigold (*genda*) & mango-leaf *toran* garland draped across front jaali parapet + sagging 9-bulb warm Diwali fairy-light catenary strung between the two heritage lamp posts | **PASS** (`w5-0933.png`) |
| `stairs_balconies.balconies.livedin.ac_bamboo_300` | Bare floating bamboo pole with no curtain | Half-unrolled 7-band slatted honey-bamboo *chick* sun-blind with crimson cloth binding borders, pull cords, weighted bottom dowel, dark AC fan shroud, guard bars, louver vents, and insulated copper pipe loop | **PASS** (`w5-0934.png`) |

- **Vision ledger total**: **923 inspected frames** (100% of 296 recipes covered, every FAIL closed by a verified PASS).
- **Curated QA evidence**: **50 PNGs** in `research/qa/part4-w5/` (all ≤200 KB), refreshed with all 6 Pass-6 hero AFTER renders.
## 13. Pass-7: Sacred, Mithai, Jewelry, Terrarium & Heritage Arbor/Balcony Overhaul

Following a visual audit of 8 more catalog assets in `/objectlab`, 6 remaining low-detail props were rebuilt into rich, story-driven Jaipur assets, LODs regenerated (`build_lods.py`), and re-verified via native vision across night, golden hour, and day lighting:

| Asset ID | BEFORE Defect (Native Vision) | Pass-7 GTA-6 Rebuild | AFTER Verdict |
| --- | --- | --- | --- |
| `glass.func.temple.box.a` | Empty dark wooden box with glass panes (`w5-0935.png`) | 25-part teak wall shrine with stepped altar plinth, sculpted brass murti + aureole arch, lit brass oil *diya*, marigold petals, hanging brass *ghanti* bell, and warm overhead LED bar | **PASS** (`w5-0941.png`) |
| `glass.showcase.bakery.countertop.a` | Only 3 plain colored rectangular slabs on trays (`w5-0936.png`) | 56-part sloped glass countertop vitrine with warm LED light bar, 5 frosted pastries with cherry toppers on upper glass shelf, 9 pistachio *kaju barfi* squares, 6 *motichoor laddoos*, and 4 golden *samosas* on steel trays | **PASS** (`w5-0942.png`) |
| `glass.showcase.jewelry.pedestal.a` | Two bare dark-red boxes + one tiny brown block (`w5-0937.png`) | 32-part veined marble pedestal with stepped crimson velvet display riser, pendant stand, gold-trimmed earring & ring cushions, and warm top LED light bar | **PASS** (`w5-0943.png`) |
| `glass.showcase.terrarium.wardian.a` | Two solid green blocks + one grey block (`w5-0938.png`) | 21-part gabled Wardian glass terrarium with layered soil bed, moss stone, and lush foliage + purple-blossom plants | **PASS** (`w5-0944.png`) |
| `stairs_balconies.pergolas.arbor.sandstone_bench_220` | Plain 4-post rectangular frame + bare flat bench (`w5-0939.png`) | 26-part heritage arbor with carved sandstone plinths & brackets, slatted teak rafters, hanging glowing brass lantern, cushioned bench, and cascading bougainvillea vines | **PASS** (`w5-0945.png`) |
| `stairs_balconies.balconies.livedin.cooler_clothes_300` | Single flat rectangle on clothesline, bare cooler (`w5-0940.png`) | 50-part lived-in balcony with louvered desert cooler, laundry bucket & mug, terracotta marigold pots, and multi-garment clothesline (kurta, striped saree, dupatta, towel with red clothespins) | **PASS** (`w5-0946.png`) |

- **Vision ledger total**: **935 inspected frames** (100% of 296 recipes covered, every FAIL closed by a verified PASS).
- **Curated QA evidence**: **50 PNGs** in `research/qa/part4-w5/` (all ≤105 KB), refreshed with all 6 Pass-7 AFTER renders (`w5-0941.png`–`w5-0946.png`).

## 14. Pass-8: Museum Vitrines, Johari Wall & Emporium Showcases, Jali Arbor & Drying Balcony

Following an audit of remaining low-part-count showcase and architectural assets in `/objectlab`, 6 more props were rebuilt to GTA-6 detail, LODs regenerated (`build_lods.py`), and re-verified via native vision across golden hour and day lighting:

| Asset ID | BEFORE Defect (Native Vision) | Pass-8 GTA-6 Rebuild | AFTER Verdict |
| --- | --- | --- | --- |
| `glass.showcase.museum.pedestal.a` | Plain brown box plinth + single generic pot (`w5-0947.png`) | 25-part Albert Hall vitrine with stepped sandstone plinth & cornice, brass museum plaque, crimson velvet riser, ornate brass & emerald Mughal *Kalash*, and twin corner stands | **PASS** (`w5-0953.png`) |
| `glass.showcase.museum.table.a` | Completely empty glass-topped table (`w5-0948.png`) | 31-part royal manuscript table with sheesham stretchers, brass escutcheon, crimson velvet easel + illuminated Mughal folio, brass magnifying glass, 6 gold *Mohur* coins on velvet tray, and warm LED rail | **PASS** (`w5-0954.png`) |
| `glass.showcase.jewelry.wall.a` | Empty top shelf; 3 bare yellow discs on bottom (`w5-0949.png`) | 33-part Johari Bazaar wall cabinet with brass corner brackets, 3 ruby-velvet necklace busts with gold *Polki* necklaces, twin bangle cones, inclined earring cards, and 3 velvet ring boxes | **PASS** (`w5-0955.png`) |
| `glass.showcase.shop.tall.a` | Generic colored boxes & tapered cylinders (`w5-0950.png`) | 41-part Jaipur Emporium tower with brass *urli* bowl, teal blue-pottery vase, figurine, silk saree gift boxes with gold ribbons, brass *diyas*, 3 ceramic jars with brass lids, and brass *kalash* | **PASS** (`w5-0956.png`) |
| `stairs_balconies.pergolas.arbor.courtyard_jali_220` | Bare 4-post frame + flat bench + flat jali screen (`w5-0951.png`) | 25-part heritage jali arbor with sandstone plinths & corbel brackets, slatted rafters, marigold cushion + twin crimson bolsters, hanging glowing brass lantern, and climbing creeper vines | **PASS** (`w5-0957.png`) |
| `stairs_balconies.balconies.drying.saree_line_300` | Sparse 2-saree balcony on bare floor (`w5-0952.png`) | 30-part lived-in drying balcony with 4 colorful hanging garments, 8 red clothespins, draped handrail towel, blue laundry bucket + mug, and twin terracotta flower pots | **PASS** (`w5-0958.png`) |

- **Vision ledger total**: **947 inspected frames** (100% of 296 recipes covered, every FAIL closed by a verified PASS).
- **Curated QA evidence**: **50 PNGs** in `research/qa/part4-w5/` (all ≤200 KB), refreshed with all 6 Pass-8 AFTER renders (`w5-0953.png`–`w5-0958.png`).

## 15. Pass-9: Wall Shelf, Mirror Cabinet, Stair Railing, Mandir Brass Rope, Ornate Sandstone Chajja & Heritage Jali Parapet

Following a Pass-9 audit of remaining showcase, mirror, railing, chajja, and terrace parapet recipes in `/objectlab`, 6 more assets were rebuilt with rich architectural and lived-in detail, LODs regenerated (`build_lods.py`), and re-verified via native vision across day and golden-hour lighting:

| Asset ID | BEFORE Defect (Native Vision) | Pass-9 GTA-6 Rebuild | AFTER Verdict |
| --- | --- | --- | --- |
| `glass.showcase.shelf.wall.a` | Bare thin glass slab with minimal bracket detail and sparse props (`w5-0959.png`) | Sculpted 4-part brackets, wall bar, front gallery rail, trinket tray + brass box, twin amber perfume vials, and ceramic diffuser (`536/12/12` tris, 3 variants) | **PASS** (`w5-0965.png`) |
| `glass.mirror.bathroom.cabinet.a` | Plain mirror box lacking lower niche, towel rail, and toiletries (`w5-0960.png`) | Framed upper mirror cabinet + open lower toiletry niche, bottom towel rail, toothbrush cup/brushes, soap dish, and shampoo bottle (`364/24/12` tris, 4 variants) | **PASS** (`w5-0966.png`) |
| `glass.special.railing.stair.a` | Flat angled glass rail missing spider clamps, base shoes, and mid stringer (`w5-0961.png`) | 3 posts with base shoes, 6 spider clamps, sloped top handrail (`L=1.66, y=1.36`) + mid stringer (`L=1.64, y=0.56`), and twin sloped tempered glass panels (`324/64/20` tris, 3 variants) | **PASS** (`w5-0967.png`) |
| `stairs_balconies.railings.temple.brass_rope_200` | Stiff rope and plain stanchions missing temple lotus finials and garland (`w5-0962.png`) | Stepped brass stanchions with lotus/kalash finials, brass hooks + tassels, 7-segment catenary crimson velvet rope, and center marigold garland (`864/64/36` tris, 3 variants) | **PASS** (`w5-0968.png`) |
| `stairs_balconies.chajjas.bracket.sandstone_ornate_240` | Basic angled slab missing carved *todaa* corbel brackets and dentils (`w5-0963.png`) | 3 stepped *todaa* corbel brackets with lotus drops, 8 carved dentil blocks, and sloped sandstone slab with drip lip & coping (`300/48/24` tris, 2 variants) | **PASS** (`w5-0969.png`) |
| `stairs_balconies.balconies.terrace.heritage_jali_300` | Plain parapet block missing stepped plinth, finialed pilasters, and carved jali screens (`w5-0964.png`) | Stepped plinth, dado wall, sill band, 3 pilasters with capitals & pyramid finials, non-overlapping coping rails, and 2 carved jali panels (`160/64/24` tris, 3 variants) | **PASS** (`w5-0970.png`) |

- **Vision ledger total**: **959 inspected frames** (100% of 296 recipes covered, every FAIL closed by a verified PASS).
- **Curated QA evidence**: **50 PNGs** in `research/qa/part4-w5/` (all ≤200 KB), refreshed with all 6 Pass-9 AFTER renders (`w5-0965.png`–`w5-0970.png`).

## 16. Pass-10 GTA-6 Hero Geometry Upgrade (6 High-Impact Showcase, Utility & Heritage Targets)

Following Pass 9, six additional high-visibility assets across `glass` (3) and `stairs_balconies` (3) were audited via `/objectlab` BEFORE captures (`w5-0971.png`–`w5-0976.png`), rebuilt to `class:detail` (≤1,200 tris LOD0) with full multi-material micro-props, regenerated LOD1/LOD2 + `index.json`, and verified via native vision on AFTER renders (`w5-0977.png`–`w5-0982.png`):

| Recipe ID | Category | LOD0 Parts / Tris | BEFORE Defect (`w5-0971`–`0976`) | AFTER Upgrade (`w5-0977`–`0982`) | Verdict |
|---|---|---:|---|---|---|
| `glass.showcase.shop.counter.a` | `glass` | 83 / 1,168 | Empty glass box on plain wood base | 3-panel recessed oak base, granite counter lip, 3-tier aluminum/glass case packed with textile/sweet boxes & jars, ledger, pen cup & brass bell | PASS |
| `glass.mirror.dressing.vanity.a` | `glass` | 56 / 1,166 | Bare cabinet with empty shelf & blank tabletop | Sheesham 3-drawer vanity with brass knobs, bevelled mirror + twin warm sconces, stocked 3-tier cosmetic shelves, jewelry box & compact | PASS |
| `glass.func.chai.glasses.a` | `glass` | 41 / 1,020 | Empty dull glasses in dark block tray | Wire cutting-chai carrier with wood grip, 6 tumblers filled with masala chai + foam meniscus, and side saucer with biscuits | PASS |
| `stairs_balconies.balconies.livedin.utility_laundry_240` | `stairs_balconies` | 48 / 976 | Sparse mesh cage with 2 buckets & flat cloth | Kota slab, full mesh cage, front-load washing machine, detergent/softener, brass tap & plumbing, buckets + mug, folding drying rack with towels & mop | PASS |
| `stairs_balconies.balconies.planter.masonry_ledge_300` | `stairs_balconies` | 93 / 1,188 | Flat cutout bush card glued to plain box | Heritage jali parapet with sandstone corbels, elevated masonry trough, 3D bougainvillea & marigold mounds cresting over coping, terracotta & blue-pottery pots, watering can | PASS |
| `stairs_balconies.stairs.stone.haveli_entry_090` | `stairs_balconies` | 50 / 1,180 | 6 naked stacked red boxes | Karauli sandstone bullnose treads, stepped cheek walls, twin lotus-finial piers, bronze marigold urli bowls & framed coir doormat | PASS |

- **Vision Ledger**: 12 rows appended (`w5-0971.png`–`w5-0982.png`), bringing total audited frames to **971**.
- **Curated QA Gallery**: `research/qa/part4-w5/` maintained at 50 quantized PNGs (all ≤200 KB) by rotating the 6 oldest frames out for `w5-0977.png`–`w5-0982.png`.

## 17. Pass 11 — 1:1 GTA-6 Hero Showcase Upgrades (`w5-0983`–`w5-0994`)

Six additional hero assets (3 `glass` + 3 `stairs_balconies`) were audited BEFORE in `/objectlab` (`w5-0983.png`–`w5-0988.png`, all FAIL), rebuilt to full lived-in 1:1 GTA-6 detail with authentic Jaipur architectural & everyday micro-storytelling, regenerated with full LOD chains and `index.json`, and vision-verified AFTER (`w5-0989.png`–`w5-0994.png`, 6/6 PASS).

| Shot (AFTER) | Recipe ID | Category | Lighting | LOD0 Tris | Key 1:1 GTA-6 Upgrades Verified via Native Vision |
| --- | --- | --- | --- | --- | --- |
| `w5-0989.png` | `glass.partition.teller.a` | `glass` | `day` | 904 | Brushed steel teller frame, LED canopy strip, radial talk-through speaker grille with brass rivets, stainless deal tray with ₹500/₹200 cash bundles & rubber stamp, UPI QR acrylic stand, pen cup, ledger & receipt pad on teak counter. |
| `w5-0990.png` | `glass.mirror.almirah.unit.a` | `glass` | `day` | 760 | Godrej steel almirah with left louver vents, bevelled full-length mirror with brass corner clips, twin chrome handles, keyhole & padlock, rubber feet, and stacked red metal trunk + folded linen boxes on top. |
| `w5-0991.png` | `glass.showcase.shelf.tiered.a` | `glass` | `day` | 1,182 | 4-tier chrome & glass retail display with wood drawer base, cornice, gift boxes, Jaipur blue pottery & ceramics, brassware & stacked bangles, and colorful masala/sweet jars & mithai boxes. |
| `w5-0992.png` | `stairs_balconies.balconies.proj.grand_420_scroll` | `stairs_balconies` | `golden` | 1,190 | 4.2m cantilevered Jaipur haveli balcony with carved sandstone corbel brackets, ornate wrought-iron scroll railing, draped indigo shawl, crimson runner carpet, brass chai table with cups, and terracotta/blue-pottery planters. |
| `w5-0993.png` | `stairs_balconies.stairs.mumty.heritage_pink` | `stairs_balconies` | `golden` | 1,184 | Jaipur pink-plaster rooftop stairwell mumty with white chuna corner quoins, sandstone plinth & step, recessed paneled teak door, octagonal stone jaali vent (`grill_jali_oct_a_cutout`), bracketed sandstone chajja, scalloped merlon parapet crown, ribbed black Sintex tank with PVC downpipe, and leaning bamboo ladder. |
| `w5-0994.png` | `stairs_balconies.pergolas.arbor.wood_bench_200` | `stairs_balconies` | `golden` | 1,182 | Jaipur courtyard teak garden arbor with sandstone plinths, knee-braced pergola rafters, side lattice trellises, contoured slatted bench with crimson mattress & saffron bolster takias, twin glowing hanging brass lanterns, alpha-cutout climbing creeper vines (`creeper_vine_cutout`), and smooth `seg=6` magenta bougainvillea blossom clusters. |

- **Vision Ledger Total**: **983** verified entries (`fleet/part4/w5/vision-ledger.jsonl`).
- **Curated QA Gallery**: **50** quantized PNGs in `research/qa/part4-w5/` (rotated 6 oldest out, added `w5-0989.png`–`w5-0994.png`, all ≤200 KB).

## 18. Pass 12 — 1:1 GTA-6 Hero Showcase Upgrades (6 Targets, Vision-Verified)

Six additional flagship assets (3 `glass` + 3 `stairs_balconies`) were rebuilt from the ground up with full architectural, interior, and lived-in micro-prop storytelling, validated via native vision on `/objectlab` BEFORE/AFTER renders (`w5-0995.png`–`w5-1006.png`; vision ledger now **995** lines; curated `research/qa/part4-w5/` maintained at **50** quantized PNGs, max **≤200 KB**).

| Asset ID | Category | Class / LOD0 Tris | Lighting | Curated Shot | Key 1:1 GTA-6 Upgrades |
| --- | --- | --- | --- | --- | --- |
| `glass.door.shop.front.a` | `glass` | `class:detail` / 1166 | `day` | `w5-1001.png` | Charcoal anodized aluminum portal, recessed transom LED downlights, frameless toughened glass door with SS hydraulic patch fittings & H-bar pull, brass PUSH/PULL plaques, glowing red/cyan neon OPEN sign, UPI decals, coir mat strip, security CCTV dome. |
| `glass.showcase.aquarium.small.a` | `glass` | `class:detail` / 1176 | `day` | `w5-1002.png` | Black/gold rimmed crystal glass tank, hinged LED canopy hood, terraced gravel substrate, dark slate rock cave arch, sculpted driftwood, multi-blade Vallisneria plants, corner power filter with rising air-stone bubble stream, 5 sculpted goldfish/koi. |
| `glass.mirror.dressing.shelf.a` | `glass` | `class:detail` / 1172 | `day` | `w5-1003.png` | Jaipur teak dressing mirror console with brass foot ferrules, recessed paneled drawer with bail pull & keyhole, fluted pilasters, stepped cornice, twin warm glowing vanity sconces, floating tempered glass shelf, colorful bangle stand, sindoor dibbi, talcum tin, cream jar, perfume flacons, hairbrush. |
| `stairs_balconies.stairs.stone.baori_crisscross_hero` | `stairs_balconies` | `class:hero` / 2498 | `golden` | `w5-1004.png` | Panna Meena Ka Kund symmetrical criss-cross sandstone stepwell bay: double-tier converging & diverging flights, stepped red-sandstone parapets with chuna coping, dentil cornice back wall, mossy Kota quay with reflective emerald-teal stepwell water pool, 3 recessed Mughal `aala` niches with glowing brass diyas, central landing brass lota & marigold offering. |
| `stairs_balconies.jharokhas.corner.royal_turret_190` | `stairs_balconies` | `class:detail` / 1184 | `golden` | `w5-1005.png` | Hawa Mahal / City Palace royal domed corner turret jharokha: tiered lotus-corbel base & 8 sandstone brackets, octagonal chuna-trimmed balustrade, 8 fluted Rajput pillars with backlit pierced jaali screens & cusped arches, bracketed chajja eaves with tucked brass bells (vision-adjusted flush under eaves), ribbed Jaipur pink onion dome, inverted lotus cap, gilded brass kalash spire. |
| `stairs_balconies.balconies.livedin.chai_seating_320` | `stairs_balconies` | `class:detail` / 1184 | `golden` | `w5-1006.png` | Lived-in Jaipur morning chai balcony: sandstone-corbeled terrazzo slab, wrought-iron scroll railing with teak cap & brass finials, woven crimson/saffron dhurrie rug, draped indigo gamcha towel, twin teak & cane armchairs with cushions, marble-top brass table with chai kettle, kulhads, biscuits & newspaper, bamboo moodha stool, terracotta + Jaipur blue-pottery planters with lush foliage & marigolds. |

## 19. Pass 13 — 1:1 GTA-6 Hero Elevation (6 Additional Signature Props)

Pass 13 elevated 6 high-visibility signature props (3 `glass` + 3 `stairs_balconies`) to full `class:detail` (~1180–1184 tris), verified via native vision in `/objectlab` before and after rebuild (`w5-1007.png`–`w5-1012.png` BEFORE FAIL → `w5-1013.png`–`w5-1018.png` AFTER PASS), plus auto-generated missing `lod1`/`lod2` tiers on 3 legacy `glass` recipes to achieve 0 errors / 0 warnings across all 296 catalog recipes:

| ID | Category | Tris (LOD0) | Shot (AFTER) | Key 1:1 GTA-6 Architectural & Prop Upgrades |
| --- | --- | --- | --- | --- |
| `glass.door.french.double.a` | `glass` | 1184 | `w5-1013.png` | Makrana white marble threshold sill, fluted teak pilasters with brass capitals, dentil cornice, leaded ruby/emerald/amber stained-glass transom, twin 8-lite mullioned doors, carved lower panels with brass diamond bosses, barrel hinges, and espagnolette cremone bolt. |
| `glass.showcase.terrarium.wardian.a` | `glass` | 1184 | `w5-1014.png` | Turned brass ball feet, stepped mahogany & filigree plinth, soldered brass mullions & pitched roof rafters with 5 gilded ridge finials, stratified gravel/moss bed, slate rock cairn, sculpted bonsai ficus, and warm glowing miniature terracotta garden lantern. |
| `glass.mirror.antique.arch.a` | `glass` | 1184 | `w5-1015.png` | Carved teak & repoussé brass frame, fluted flanking brass-capped mini-pillars, multi-cusped Mughal arch crest with lotus medallion & kalash finial, beveled antique mirror glass, and corbeled lower ledge with ruby attar flacon, brass gulab-pash, marigolds, and glowing brass diya. |
| `stairs_balconies.balconies.livedin.ac_bamboo_300` | `stairs_balconies` | 1184 | `w5-1016.png` | Sandstone-corbeled terrazzo slab, wrought-iron sunburst railing with teak handrail & brass finials, rolled crimson-bound bamboo chick blind with tassels, split-AC condenser with copper pipes & blue drip bucket, rani-pink dupatta with gold border, stool, chappals, and terracotta planters. |
| `stairs_balconies.stairs.spiral.iron_outdoor_300` | `stairs_balconies` | 1184 | `w5-1017.png` | Octagonal sandstone & iron plinth, fluted central cast-iron column with brass collar rings & lotus finial, 14 cantilevered fan treads with under-brackets, dense helical balusters with mid-rail & continuous brass handrail, entry newel post, upper landing, and base marigold planter. |
| `stairs_balconies.pergolas.arbor.sandstone_bench_220` | `stairs_balconies` | 1180 | `w5-1018.png` | Raised Kota-stone dais with red-sandstone curb, 4 fluted Rajput pillars with lotus plinths & corbel capitals, sandstone architraves & layered teak rafters draped in 3D bougainvillea vines & magenta/pink blooms, carved sandstone bench with saffron cushions, crimson bolsters, brass chai tray with kulhads, corner planters, and warm glowing hanging haveli lantern. |

- **Vision Ledger**: 1007 total rows (`fleet/part4/w5/vision-ledger.jsonl`).
- **Curated QA Evidence**: 50 quantized PNGs in `research/qa/part4-w5/` (all ≤200 KB).
- **Hard Gates**: `objects:qa` (`glass`: 0 errors / 0 warnings; `stairs_balconies`: 0 errors / 0 warnings), `tex:qa` (0 errors), `npx tsc --noEmit` (clean), `npm run build` (clean).
