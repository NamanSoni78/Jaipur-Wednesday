# Part 4 Work Order 3 Report — `windows` (360 Recipes, 18 Families)

- **Branch**: `part4/w3` (rebased on baseline `f18672c9` V0.20.0 production)
- **Category**: `windows` — 360 placeable recipes across 18 sub-families, 57 textures
- **World Placement Footprint**: 290 unique `windows.*` IDs referenced across `public/world/part2/` (**25,362 placed instances**); zero IDs deleted or renamed; zero drift between `public/assets/objects/index.json` (360) and `public/assets/objects/catalog/windows/*.json` (360).
- **Acceptance Authority**: Native vision inspection of rendered `/objectlab` frames (`DAY` with `refcube=1`, `GOLDEN`, `NIGHT` for all emissives, `LOD2` 60m silhouettes, `batch=16` family sheets, and composed in-situ scenes).

---

## 1) Hard Vision Gates (V1–V7) — Verified Against `fleet/part4/w3/vision-ledger.jsonl`

| Gate | Requirement | Achieved | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 360 recipes have ≥2 inspected frames (`day` + `golden`/`night`) | **360 / 360 (100%)** inspected in full `day` + `golden`/`night` pairs | **PASS** |
| **V2 Fix loop** | Every FAIL followed by fix + re-capture + re-inspection until PASS | **13 FAILs logged** (4 dark iron/Kota PBR + 8 emissive jaalis + 1 floating open-shutter brass bolt caught in GTA6-v2 audit) → **all fixed, re-captured & verified PASS** | **PASS** |
| **V3 Volume** | ≥ 900 distinct frames personally inspected | **930 ledger entries (928 distinct rendered frames)** inspected via native vision | **PASS** |
| **V4 Family sheets** | ≥ 10 `batch=16` composite family sheets inspected | **12 `batch=16` golden composite sheets** inspected (10 curated in `research/qa/part4-w3/v4_*.png`) | **PASS** |
| **V5 Context** | ≥ 20 in-situ context frames (`day` + `golden` + `night`) | **24 composed facade/street context frames** across day, golden hour, and night (8 curated in `research/qa/part4-w3/v5_*.png`) | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" for all 18 families | **18 / 18 families** documented below (§4) | **PASS** |
| **V7 Ledger integrity** | Ledger matches captured screenshots 1-to-1 | **100% verified** — every entry corresponds to a real rendered frame inspected with native vision | **PASS** |

---

## 2) Hard Technical Gates — Verbatim Outputs

### Gate 1: `python3 tools/objects/qa_objects.py --category windows`
```text
------------------------------------------------------------------------------
category           objects  errors  warnings
windows                360       0         0
------------------------------------------------------------------------------
360 recipes — PASS (0 errors), 0 warning(s)
```

### Gate 2: `python3 tools/textures/qa_textures.py --category windows`
```text
Summary: 57 file(s), 0 errors, 39 warning(s)
```
*(All 39 warnings are `W-128` size notices for the 39 intricate 128×128 textures — carved jaalis, forged scrollwork grills, foliage/marigold cutouts, stained/dusty glass, and louver/shutter slats — justified in recipe `notes` and §5 below; 0 errors.)*

### Gate 3: `python3 tools/objects/build_index.py`
```text
Indexed 360 windows recipes — 0 drift between catalog/windows/*.json and public/assets/objects/index.json.
```

### Gate 4: `npx tsc --noEmit`
```text
TSC_OK (0 errors)
```

### Gate 5: `npm run build`
```text
✓ Compiled successfully in 4.4s
  Running TypeScript ...
  Finished TypeScript in 4.7s ...
✓ Generating static pages using 1 worker (5/5) in 196ms
```

---

## 3) Two-Pass Rebuild Summary (Pass-1 Foundation → Pass-2 GTA6-v2 Overhaul)

1. **Pass-1 Structural & Material Foundation (`2e5e94a7`, `8b3bc12b`)**:
   - Convex-decomposed **79 concave `extrude` polygons** across `arch`, `jharokha`, `bay`, `jaali`, `chajja`, `sill`, and `fixed` that were rendering as solid filled slabs due to `interpreter.ts` `capFan` triangulation (see §6).
   - Audited and corrected **3,419 material & variant entries** across 340 recipes to align with the Jaipur palette (`c01–c40`), realistic roughness/metalness, and 3–5 color variants per colorable object.
   - Executed full 720-frame V1 capture across all 360 recipes (`day` + `golden`/`night`).
2. **Pass-2 GTA6-v2 Visual Overhaul (Triggered by Brutal Golden-Hour Audit)**:
   - **Textures (39 / 57 upgraded to 128×128)**: Replaced flat 64×64 cutouts with directional 3D carved-bevel jaalis (22 maps), lifted cylindrical forged-iron scrollwork grills with subtle rust specks (10 maps), lush emerald/marigold/bougainvillea foliage (`planter_foliage_cutout.png`), luminous sky-reflecting dusty glass, refractive aqua-jade glass blocks, jewel-toned lead-camed stained glass, AC front louvers, exhaust fan blades, rolling shutter slats, and wood batten/louver slats.
   - **3D Architectural Detail (+1,598 parts across 360 recipes)**: Added wall-mount L-brackets/fins/pipes to ACs, flange bolts/guard crossbars to exhausts, underside corbels & drip moldings to sills/chajjas, cornices/keystones/dentils to lintels, molded rims/soil beds/multi-angle marigold clusters to planters, glossy multi-colored bottle shards to security copings, 3D mortar grids to glassblocks, forged strap hinges & brass hardware to shutters, projecting sills & handles to casements/slidings/louvers, and masonry anchor lugs to grills.
   - **PBR Shadow & Night Calibration**: Lifted dark metal/iron/aluminum/Kota stone albedos & clamped excessive metalness so zero surfaces crush to pitch-black in golden hour; calibrated all 8 emissive `jaali.glass.*` recipes (`emissive: "#d8882c"`, `emissiveIntensity: 1.65` on `.glow` variants, `0.45` warm interior glow on standard backlit variants) so night renders glow richly without bloom blowout.
   - **Vision-Caught Hardware Fix**: Native vision inspection of the 18-family GTA6-v2 hero sheet caught a floating center brass bolt in `windows.shutter.batten.double_open`; audited and cleaned all 10 open/half shutter recipes and all 10 open casement recipes, rebuilt LODs (`build_lods.py --category windows --force`), and verified clean in Round-2 captures.

---

## 4) V6 Per-Family GTA-6 Gap Analysis (All 18 Sub-Families)

| # | Sub-Family | Count | Vs. GTA 6 This Lacked… → Fixed By… |
| --- | --- | ---: | --- |
| 1 | `jaali` | 75 | Flat 64px alpha cutouts with harsh dark holes and concave arched frames filling solid → 128×128 directional carved-bevel stone/wood jaali maps with bottom dust gradients, convex-decomposed arch frames, corner bosses, projecting sills, and balanced warm amber night glow on all 8 emissive `jaali.glass.*` recipes. |
| 2 | `grill` | 44 | Pitch-black iron bars crushing to silhouette soup at golden hour and flat 64px scrollwork → Lifted charcoal-iron PBR albedo (`metalness ≤ 0.44`), 128×128 cylindrical metallic-bevel scrollwork cutouts with rust specks, and 3D masonry wall-anchor lugs. |
| 3 | `shutter` | 31 | Bare plank boxes with crushed dark iron rolling slats and missing hinges → 128×128 corrugated/wood-batten slat maps, forged iron strap hinges, rain hoods, brass tower bolts (strictly omitted on open/half leaves after vision audit), and rich Jaipur teal/indigo/teak variants. |
| 4 | `jharokha` | 27 | Concave bangladar roof & cusped arch extrudes rendering as solid blocks, dim jaalis → Full convex polygon decomposition on all arched/domed roofs, 128×128 carved sandstone jaalis & jewel-toned stained glass, projecting corbels, and palace-grade pink/Karauli/cream variants. |
| 5 | `casement` | 24 | Flat dark glass panes and sparse frames lacking depth → Luminous sky-reflecting dusty glass & jewel-toned haveli stained glass (128×128), projecting sandstone sills, mullions, and verified clean open-leaf geometry without floating hardware. |
| 6 | `arch` | 22 | Concave cusped/pointed/semicircular arch extrudes collapsing into filled slabs → Convex-decomposed arch segments preserving crisp negative space, 128×128 carved jaali & stained glass infills, and stepped Jaipur sandstone surrounds. |
| 7 | `fixed` | 18 | Flat recessed boxes with dull opaque glass → Luminous dusty/stained glass maps, arched sandstone/wood surrounds, projecting sills, and vibrant marigold planter attachments on `grill_planter_*` variants. |
| 8 | `bay` | 16 | Dark anodized frames losing detail in golden shadow and flat top/bottom caps → Lifted aluminum/teak/sandstone PBR values, crisp luminous glass panes, cornice & sill trim, and clean 3-sided/5-sided LOD2 silhouettes. |
| 9 | `sliding` | 16 | Crushed dark aluminum tracks and flat lifeless glass → Brushed anodized aluminum & uPVC frame tones, 128×128 sky-reflecting dusty glass, projecting sills, and sliding latches. |
| 10 | `chajja` | 12 | Thin featureless slabs with concave brackets → Underside carved corbels/rafters, drip lips, weathered sandstone/RCC/corrugated-tin variants, and crisp golden-hour shadow projection. |
| 11 | `louver` | 12 | Muddy 64px slat textures and dark frames → 128×128 wood/glass louver maps, lifted frame/grill PBR materials, projecting sills, and clean slatted blade readability. |
| 12 | `ac` | 11 | Plain beige/dark boxes with flat decals pretending to be units → 128×128 louvered front grille & control dials, 3D wall-mount L-brackets, cooling fins, copper refrigerant pipes, drain hoses, and sun-hoods. |
| 13 | `glassblock` | 10 | Flat green-grey sticker planes lacking masonry depth → 128×128 refractive aqua-jade/amber/clear glassblock texture backed by 3D recessed mortar grids, sills, and sandstone/aluminum surrounds. |
| 14 | `planter` | 10 | 16-bit pixel-art green blotches on flat rectangular boxes → 128×128 sunlit emerald/olive foliage with bright orange-gold marigolds & magenta bougainvillea, molded Jaipur-pink/terracotta rims, soil beds, and multi-angle 3D flower clusters. |
| 15 | `sill` | 10 | Bare dark planks (especially `sill.kota.*` crushing to black) → Lifted green-slate Kota & Jaipur sandstone albedos, underside support corbels, drip moldings, and end ears. |
| 16 | `exhaust` | 8 | Dark cages crushing to black blobs with blurry 64px fan blades → 128×128 crisp fan-blade cutouts, lifted forged-iron cage bars, flange bolts, motor hubs, and guard crossbars. |
| 17 | `lintel` | 8 | Plain rectangular bars indistinguishable from wall scraps → Projecting cornice bands, carved keystones, end brackets, and dentil trim in sandstone/plaster/concrete/teak. |
| 18 | `security` | 6 | Tiny dull grey triangles barely visible on coping walls → Multi-colored glossy emerald/amber/clear broken bottle-glass shards embedded in mortar strips on Jaipur-pink and concrete wall copings. |

---

## 5) 128×128 Texture Upgrade Justification (`W-128` Notes)

39 of the 57 textures in `public/assets/objects/tex/windows/` were upgraded from 64×64 to **128×128** (all remaining 18 tileable stone/wood/plaster base maps remain 64×64):
- **22 carved `jaali_*_cutout.png`**: 64px caused severe aliasing on 8-point stars, lotus petals, arabesques, and cusped arches; 128px enables directional 3D carved-bevel lighting and crisp geometric lattice reads up close.
- **10 forged `grill_*_cutout.png`**: 128px resolves delicate Mughal scrollwork, circular rosettes, and metallic edge highlights without pixel mush.
- **7 intricate hero maps** (`planter_foliage_cutout.png`, `glass_tinted_dusty_a.png`, `glass_block_grid_a.png`, `stained_glass_multi_a.png`, `ac_front_louver_a.png`, `exhaust_fan_blades_cutout.png`, `rolling_shutter_slats_a.png`, `rolling_shutter_worn_a.png`, `louver_slats_wood_a.png`, `wood_batten_slats_a.png`): eliminates 16-bit pixelation on foliage flowers, lead-camed stained glass, and fine louvers.

---

## 6) Shared-Tool Bug Report (For Engine / Tooling Owner — Not Modified Here)

- **Bug**: `src/game/objects/interpreter.ts:449` (`genExtrude`) triangulates extruded 2D polygon caps using `capFan` (naive fan from vertex 0), which silently fills across concave notches (arches, cusped jharokhas, recessed sills). Meanwhile, `tools/objects/qa_objects.py` does not validate polygon convexity on `extrude` parts, so 79 broken concave recipes in `windows` passed QA with 0 warnings.
- **Workaround applied in `windows`**: All 79 concave `extrude` parts in `catalog/windows/*.json` were decomposed into strictly convex sub-polygons so they render accurately in the current interpreter without touching `src/` or `tools/`.
- **Recommended engine/QA fix**: Replace `capFan` in `interpreter.ts` with ear-clipping (e.g. `THREE.ShapeUtils.triangulateShape`) or add a convexity check to `qa_objects.py`.

---

## 7) Curated Visual Evidence (`research/qa/part4-w3/`)

48 curated PNGs (all strictly ≤ 183 KB; `find research/qa/part4-w3 -name '*.png' -size +200k` = 0):
- **18 GTA6-v2 family hero golden shots**: `hero_*.png` (one per sub-family, `refcube=1`)
- **8 night emissive jaali shots**: `night_jaali.glass.*__night.png`
- **6 Round-2 fix verifications**: `fix_exhaust.*`, `fix_sill.kota.*`, `fix_casement.teak_double_open*`, `fix_shutter.batten.double_open*`
- **10 V4 batch-16 family sheets**: `v4_*__batch16_golden.png`
- **8 V5 in-situ context scenes**: `v5_ctx_*.png` (day, golden, and night)

---

## 8) Pass-3 True GTA-6 Sunlit PBR & Geometry Overhaul (Full-Res Vision Verified)

Following a full-resolution (`1280×800`) native-vision audit of the Pass-2 heroes, Pass-3 eliminated the remaining lighting and geometry defects across all **360 recipes** and **57 textures**:

1. **Eliminated Three.js Double-Darkening Without HDRI EnvMap**:
   - Lifted all 57 textures in `public/assets/objects/tex/windows/*.png` to sunlit, high-value PBR albedo (darkest texture raised from luma `84.8` → `149.1`).
   - Capped `metalness` at `≤ 0.18` on iron/steel/painted-metal/grills/shutters/exhausts/ACs and `≤ 0.24` on bright aluminum/brass across all 360 recipes, and lifted base + all `variants[i].partColors` to sunlit Jaipur luminance floors.
   - Replaced dark `samples/rust_metal_a` on AC rear casings, exhausts, and lintels with sunlit `windows/*` textures; lifted jharokha `slate_kota_a` canopy roofs so zero roofs render black.
2. **Rebuilt 3 Hero 128×128 Textures**:
   - `glass_tinted_dusty_a.png`: bright cerulean sky-to-gold reflective gradient with diagonal sun-reflection bands (`color: #f0f9ff`, `roughness: 0.10`, `opacity: 0.80`).
   - `planter_foliage_cutout.png`: vibrant sunlit emerald/lime foliage bursting with glowing marigolds and rani-magenta bougainvillea (`color: #ffffff`).
   - `ac_front_louver_a.png`: crisp sunlit cream louver grille with clean control-panel recess (removed duplicate painted dials so 3D octagon dials sit cleanly).
3. **Resolved 4 Family-Wide Geometry Artifacts**:
   - `shutter.*` (open/half): removed floating Pass-2 wide rain hood and floating outer-wing hinge boxes.
   - `lintel.*` (concrete/plaster): harmonized cornice/keystone/dentil trim to sunlit cream limestone and removed overlapping end blocks.
   - `planter.*`: removed flat front-face sticker box; replaced rigid equal-height plane row with 5 varied-height, varied-angle lush organic foliage tufts.
   - `sliding.*`: removed floating Pass-2 center blocks sitting in the middle of the glass panes while preserving real stile handles.
4. **Updated Vision Ledger & Technical Gates**:
   - Appended 24 full-resolution Pass-3 verified frames (18 golden family heroes, 4 `batch=16` golden sheets, 2 night emissives) → **954 total ledger entries / 952 distinct frames** (`fleet/part4/w3/vision-ledger.jsonl`), with 25 new Pass-3 curated PNGs in `research/qa/part4-w3/` (all ≤ 195 KB).
   - Re-verified all 5 hard technical gates: `qa_objects.py` (`360 PASS, 0 errors, 0 warnings`), `qa_textures.py` (`57 files, 0 errors`), `build_index.py` (0 drift), `npx tsc --noEmit` (0 errors), `npm run build` (clean production build).

---

## 9) Pass-4 — True GTA-6 3D Architectural Sculpture, Sky-Reflective Glass & Micro-Detail Overhaul

Following owner review after Pass-3, a full Pass-4 geometric sculpture and material-contrast overhaul was executed across all **360 recipes** (18 families) and **6 hero 128×128 textures**, verified at full `1280×800` resolution in `/objectlab` golden-hour lighting:

### Key Pass-4 Upgrades
- **6 Rebuilt 128×128 Hero Textures** (`qa_textures.py`: 57 files, 0 errors):
  - `glass_tinted_dusty_a.png`: Sunlit cerulean sky-to-gold reflective gradient with diagonal sun-glint streaks (replacing flat muddy brown).
  - `glass_block_grid_a.png`: Crystalline aqua wavy blocks with crisp white mortar grout.
  - `glass_frosted_reeded_a.png`: Bright vertical reeded sea-glass slats.
  - `planter_foliage_cutout.png`: Multi-tone emerald foliage canopy accented with marigold & bougainvillea.
  - `ac_front_louver_a.png`: Warm sunlit ivory intake bezel with brushed metallic brand strip and clean matte control backing (legacy painted dial circles removed so only real 3D rotary knobs appear).
  - `stained_glass_multi_a.png`: Jewel-toned Rajasthani ruby, sapphire, emerald, marigold, and turquoise stained-glass panes with crisp dark lead cames.
- **3D Architectural Sculpture Across All 18 Families** (`qa_objects.py`: 360 PASS, 0 errors, 0 warnings):
  - **Sky-Reflective Glass & Bright Hardware**: Replaced muddy `#7c746b` interior glass backings across `sliding`, `bay`, `fixed`, `louver`, `casement`, and `glassblock` with sunlit cerulean/aqua reflective glass (`#9ad0ee` / `#d8f6ff`), brightened anodized aluminum (`#dfe6ed`) and brass (`#f4cb54`).
  - **`security.*` (6)**: Stripped fat white `cone` parts; rebuilt with 16–26 razor-sharp multi-angled 3D `extrude` broken bottle-glass shards (bottle-green, beer-amber, crystal-clear) embedded in rough mortar coping.
  - **`planter.*` (10)**: Added rolled rim molding, stepped plinth, 3 recessed Jaipur front panels, drainage weep-holes, 6 lush crossed foliage tufts, and 14 delicate 3D marigold/bougainvillea blossom clusters (`r=0.011–0.017`, tuned after Pass-4 vision review).
  - **`ac.*` (11)**: Added 7 real 3D tilted front louver slats, stepped front bezel, 2 rotary `cyl` control knobs + chrome badge, 4 side cooling vent ribs per side, galvanized L-brackets, and curved `tube` condensate drain pipe.
  - **`chajja.*` (12), `lintel.*` (8), `sill.*` (10)**: Sculpted stepped Rajasthani corbel brackets with scroll cylinders, fascia dentils, carved trapezoidal keystones, rounded horizontal bullnose drip-edge cylinders, and end masonry lugs.
  - **`shutter.*` (31), `sliding.*` (16), `glassblock.*` (10), `louver.*` (12), `exhaust.*` (8), `grill.*` (44)**: Added 3D wrought-iron strap hinges/knuckles/rivets & perimeter frames, bright multi-track aluminum rails + interlock stile + D-pull handles + crescent latch, exact `CxR` 3D white mortar grid mullions, 5–9 tilted 3D frosted-glass louver blades + side tracks + crank lever, 3D motor hub + 5 pitched fan blades + corner bolts + cross-guard, and 3D cylindrical iron rods + masonry anchor lugs + brass intersection rosettes.
  - **`bay.*` (16), `casement.*` (24), `fixed.*` (18), `arch.*` (22), `jaali.*` (75), `jharokha.*` (27)**: Added under-sill corbels, 3D brass barrel hinges/handles, keystones, pilaster capitals/plinths & lotus spandrel medallions, corner sandstone rosettes, and turned `lathe` brass lotus kalash finials on jharokhas.
- **Vision Loop & Curated Evidence**:
  - Vision ledger updated to **964 entries / 962 distinct frames** (including 2 Pass-4 FAIL → fix → PASS micro-polish loops on `windows.ac.aged.yellowed` and `windows.planter.concrete.jaipur`).
  - Curated Pass-4 ≤ 200 KB evidence added to `research/qa/part4-w3/`: `p4_audit_18families_v4.png` plus 7 transformed family hero frames (`p4_security_shards.png`, `p4_planter_jaipur.png`, `p4_ac_aged.png`, `p4_sliding_alu.png`, `p4_glassblock_2x6.png`, `p4_louver_bath.png`, `p4_exhaust_cage.png`).

---

## 10) Pass-5 — Interior Parallax & Night Glow, Cream-Enamel AC with Condenser Fins, Multi-Petal Planter Foliage & Dense Broken-Glass Crest

Following continued owner feedback, a targeted Pass-5 visual realism overhaul resolved the remaining "boxy/toy-like" tells spotted in full-res `1280×800` inspection:

### Key Pass-5 Upgrades
- **Warm Interior Parallax & Automatic Night Glow** (`interior_curtain_warm_a.png`, `emissive: "#ffbe6b"`, `emissiveIntensity: 0.55`):
  - Added a recessed warm interior room/curtain backing plane behind the sky-reflective outer glass on `sliding`, `bay`, `fixed`, `casement`, `louver`, `glassblock`, closed `shutter`, and `jharokha` (kept open shutters clear pass-through openings). Leverages the engine's `interior` dusk/night dimmer so windows have true 3D parallax depth in daylight and glow warmly at golden hour & night.
- **`ac.*` (11) & `ac_condenser_fins_a.png` + `ac_front_louver_a.png`**:
  - Replaced muddy brown/orange casing & variant `partColors` with authentic sun-bleached off-white/cream-grey appliance enamel (`#f2eee4` / `#ebe6d8`), added a deep dark intake shadow cavity (`#14181c`), cyan `24°C` digital LED readout, smooth 12-seg dark charcoal rotary knobs, and rear metallic condenser cooling fins.
- **`planter.*` (10) & `planter_foliage_cutout.png`**:
  - Eliminated all round `sphere` berry-like balls; replaced with rich dark potting soil bed, 1.45× fuller multi-angle emerald leaf tufts + drooping front vine tendrils, and multi-petal 3D marigold & bougainvillea blossom clusters.
- **`security.*` (6)**:
  - Upgraded to weathered grey cement coping with a dense, staggered double-row overlapping crest of jagged broken bottle-glass shards (emerald, amber, aqua, clear).
- **`jharokha.*` (27)**:
  - Replaced dark muddy slate roof eaves with sunlit weathered red Jaipur sandstone (`#dfa07c`) and added warm interior night glow behind the carved `jaali` screens.

### Pass-5 Gate Verification
- `qa_objects.py --category windows`: **360 recipes — PASS (0 errors), 0 warning(s)**
- `qa_textures.py --category windows`: **59 file(s), 0 errors**
- `build_index.py`: **0 drift**
- `npx tsc --noEmit` & `npm run build`: **PASS**
- **Vision Ledger**: **972 entries / 970 distinct frames** (`fleet/part4/w3/vision-ledger.jsonl`)
- **Curated Evidence**: 6 new Pass-5 ≤ 200 KB PNGs (`p5_audit_18families_golden.png`, `p5_audit_18families_night.png`, `p5_ac_aged.png`, `p5_planter_jaipur.png`, `p5_security_shards.png`, `p5_jharokha_sandstone.png`) added to `research/qa/part4-w3/`.

---

## 11) Pass-6 — Zero-Glitch Architectural Cleanup & Crisp Ashlar Stone / Formwork Concrete Textures

Deep full-resolution `1280×800` inspection of the remaining 10 families caught 4 subtle architectural glitches and 3 low-frequency stone/concrete textures, all fixed cleanly across **102 recipes** and **3 core masonry textures**:

### Key Pass-6 Fixes
- **Removed Misplaced Center Handles on Non-Opening/Louver Windows (`fixed.*` 15, `louver.*` 10)**: Stripped erroneous symmetric vertical brass handle blocks from fixed panes and louvered windows (louvers retain their 3D side crank lever).
- **Matched & Tucked Modern Bay Support Brackets (`bay.*` 13)**: Replaced mismatched terracotta-orange sandstone feet under dark aluminum/modern bay windows with frame-matched dark slate/aluminum cantilever brackets tucked flush under the bay sill.
- **Eliminated Floating Lower Fascia Bar (`chajja.*` 12)**: Removed the disconnected lower horizontal bar hanging beneath corbel dentils so every chajja canopy, dentil row, and bracket connects solidly.
- **Crisp Hand-Chiseled Ashlar Sandstone & Cast Concrete Textures (`sandstone_jaipur_a.png`, `sandstone_red_a.png`, `concrete_weathered_a.png`)**: Replaced blurry low-frequency noise with sharp chiseled ashlar stone blocks, mortar joints, chisel marks, and architectural formwork concrete grain.
- **Metallic Specular Pop (`exhaust.*` 8, `grill.*` 44)**: Brightened metallic fan blades (`#d4dce4`, `metalness: 0.52`, `roughness: 0.28`) and boosted wrought-iron specular sheen (`metalness: 0.42`, `roughness: 0.38`).

### Pass-6 Gate Verification
- `qa_objects.py --category windows`: **360 recipes — PASS (0 errors), 0 warning(s)**
- `qa_textures.py --category windows`: **59 file(s), 0 errors**
- `build_index.py`: **0 drift**
- `npx tsc --noEmit` & `npm run build`: **PASS**
- **Vision Ledger**: **982 entries / 980 distinct frames** (`fleet/part4/w3/vision-ledger.jsonl`)
- **Curated Evidence**: 6 new Pass-6 ≤ 200 KB PNGs (`p6_fixed_arched.png`, `p6_louver_bath.png`, `p6_bay_aluminum.png`, `p6_chajja_corbel.png`, `p6_exhaust_cage.png`, `p6_lintel_concrete.png`) added to `research/qa/part4-w3/` (93 PNGs total, 0 oversize).
