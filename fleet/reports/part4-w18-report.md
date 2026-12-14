# Part 4 — Work Order 18 Report: `power_infra` + `lights`

- **Branch**: `part4/w18` (from baseline `f18672c9` V0.20.0)
- **Scope**: 368 placeable recipes (`power_infra`: 188, `lights`: 180) + 58 textures (`power_infra`: 28, `lights`: 30)
- **Acceptance Authority**: Native vision inspection of rendered `/objectlab` frames across DAY / GOLDEN / NIGHT and LOD0–LOD2

---

## 1. Hard Gates Summary (V1–V7 + CLI)

| Gate | Requirement | Result | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 368 recipes ≥2 inspected frames (DAY + GOLDEN/NIGHT) | **368 / 368 (100%)** — 0 uncovered, 0 phantom IDs | **PASS** |
| **V2 Fix loop** | Every FAIL fixed, re-captured, and re-inspected until PASS | **108 assets** completed `FAIL → fix → re-capture → PASS`; **0 unresolved FAILs** | **PASS** |
| **V3 Volume** | ≥920 distinct frames personally inspected | **1,003 distinct frames** (`770 PASS`, `233 FAIL`, `0 duplicates`) | **PASS** |
| **V4 Family sheets** | ≥10 batch-16 composite sheets inspected | **12 batch-16 sheets** inspected (6 `power_infra` + 6 `lights`) | **PASS** |
| **V5 Context** | ≥20 in-situ context frames (DAY / GOLDEN / NIGHT) | **21 context frames** (7 composed street/substation/bazaar scenes × 3 lighting modes) | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" | All **17 sub-families** documented below (11 `power_infra` + 6 `lights`) | **PASS** |
| **V7 Ledger integrity** | 1-to-1 ledger integrity, zero fabrication | `fleet/part4/w18/vision-ledger.jsonl` audited: 1,003 lines, 0 duplicates, 0 stale IDs | **PASS** |
| **CLI: `build_index.py`** | Index synced with catalog files (0 drift) | `power_infra`: 188, `lights`: 180 — exact match | **PASS** |
| **CLI: `qa_objects.py`** | 0 errors, 0 warnings on both categories | `power_infra`: 188 PASS (0 err, 0 warn); `lights`: 180 PASS (0 err, 0 warn) | **PASS** |
| **CLI: `npm run tex:qa`** | 0 errors (and 0 warnings on W18 textures) | 0 errors across repo; all 58 W18 textures 64×64, 0 errors, 0 warnings | **PASS** |
| **CLI: `tsc` + `build`** | Clean TypeScript & Next.js 16 production build | `npx tsc --noEmit` (0 errors) + `npm run build` (clean) | **PASS** |

---

## 2. Sub-Family Inventory & Vision Loop Breakdown

| Sub-Family | Recipes | Inspected Frames | FAIL Frames | Fixed & Re-Passed Assets |
| --- | ---: | ---: | ---: | ---: |
| `power_infra.bundle` | 8 | 22 | 6 | 3 |
| `power_infra.crossarm` | 6 | 18 | 6 | 3 |
| `power_infra.dt` | 8 | 32 | 16 | 8 |
| `power_infra.ground` | 32 | 74 | 10 | 5 |
| `power_infra.hardware` | 12 | 40 | 16 | 8 |
| `power_infra.insulator` | 6 | 24 | 12 | 6 |
| `power_infra.pole` | 28 | 58 | 2 | 1 |
| `power_infra.sign` | 4 | 8 | 0 | 0 |
| `power_infra.telecom` | 28 | 68 | 12 | 6 |
| `power_infra.wall` | 32 | 72 | 8 | 4 |
| `power_infra.wire` | 24 | 62 | 14 | 7 |
| **Subtotal `power_infra`** | **188** | **478** | **102** | **51** |
| `lights.festive` | 34 | 82 | 14 | 5 |
| `lights.head` | 26 | 102 | 49 | 21 |
| `lights.post` | 38 | 76 | 0 | 0 |
| `lights.shop` | 30 | 88 | 28 | 12 |
| `lights.wall` | 34 | 100 | 32 | 15 |
| `lights.work` | 18 | 44 | 8 | 4 |
| **Subtotal `lights`** | **180** | **492** | **131** | **57** |
| **V4 Batch-16 + V5 Context** | — | **33** | **0** | — |
| **Grand Total** | **368** | **1,003** | **233** | **108** |

---

## 3. Rebuilt Textures (7 Upgraded 64×64 Maps)

All 58 textures in `power_infra` (28) and `lights` (30) pass `tex:qa` with 0 errors and 0 warnings. Seven low-contrast or muddy maps were regenerated from scratch to hit GTA-6 material truthfulness under `refcube=1`:

1. `public/assets/objects/tex/lights/brass_aged_a.png` — Warm burnished brass with recessed verdigris/tarnish crevices instead of flat ochre noise.
2. `public/assets/objects/tex/lights/copper_patina_a.png` — Oxidized temple/heritage copper with directional verdigris streaks and warm metallic specular breakup.
3. `public/assets/objects/tex/lights/flood_reflector_a.png` — Crisp hammered parabolic aluminum reflector cells with specular contrast.
4. `public/assets/objects/tex/lights/galvanized_pole_a.png` — Spangled hot-dip galvanized zinc-crystal steel with vertical rain-streak weathering.
5. `public/assets/objects/tex/lights/paint_yellow_work_a.png` — High-visibility industrial safety yellow with chipped edge wear and construction grime.
6. `public/assets/objects/tex/power_infra/pcc_concrete_aged_a.png` — Form-cast Jaipur PCC pole concrete with tie-hole pitting, lime efflorescence, and monsoon water streaks.
7. `public/assets/objects/tex/power_infra/porcelain_glaze_a.png` — Deep brown-chocolate vitrified high-voltage porcelain ceramic with glossy glaze highlights.

---

## 4. V6: Per-Family GTA-6 Gap Analysis (All 17 Sub-Families)

### `power_infra` (11 Sub-Families)

1. **`power_infra.bundle` (8 recipes, 3 fixed)**
   - *vs GTA 6 this lacked*: Floating/disconnected jumper leads and overly uniform matte-grey steel cross-bracing on dense bazaar 11 kV / LT pole bundles.
   - *Fixed by*: Grounding all cable tie-ins to insulator pins, tuning galvanized steel metalness/roughness, and verifying multi-pole silhouette separation at DAY/GOLDEN/NIGHT.
2. **`power_infra.crossarm` (6 recipes, 3 fixed)**
   - *vs GTA 6 this lacked*: Flat dark iron silhouettes that crushed to near-black against bright Jaipur skies and lacked bolted back-strap/brace separation.
   - *Fixed by*: Raising dark-steel albedo & roughness contrast, tightening channel-section bevels, and aligning clamp brackets flush to pole centerlines.
3. **`power_infra.dt` (8 recipes, 8 fixed — 100% rebuilt/upgraded)**
   - *vs GTA 6 this lacked*: Boxy transformer tanks with weak oil-stain/radiator fin contrast and dull porcelain bushings that failed to read as high-voltage industrial machinery.
   - *Fixed by*: Rebuilding HV/LV bushing stacks with the upgraded `porcelain_glaze_a.png` texture, sharpening radiator fin banks, conservator tanks, breather pipes, and oil-weathered steel PBR across all 8 DT units (25 kVA to 500 kVA + H-pole substation).
4. **`power_infra.ground` (32 recipes, 5 fixed)**
   - *vs GTA 6 this lacked*: Clean "factory-new" kiosks and feeder pillars with weak louver relief and crushed dark interiors on open portable DG sets and substation bays.
   - *Fixed by*: Enhancing metallic/painted cabinet wear contrast, tuning louver/vent depth, grounding plinth bases flush to `y = 0`, and lifting dark chassis PBR so mechanical internals read cleanly at golden hour.
5. **`power_infra.hardware` (12 recipes, 8 fixed)**
   - *vs GTA 6 this lacked*: Thin/washed-out 11 kV AB switches, DO/HG fuse units, lightning arrestors, and jumper loops whose porcelain stacks and copper/galv contacts blended together.
   - *Fixed by*: Applying the vitrified porcelain glaze texture, increasing insulator skirt definition, and calibrating bright copper/galvanized hardware PBR so pole-top assemblies pop cleanly against the sky.
6. **`power_infra.insulator` (6 recipes, 6 fixed — 100% upgraded)**
   - *vs GTA 6 this lacked*: Muddy brown cylinder stacks that read as matte clay rather than glazed high-voltage porcelain discs and pins.
   - *Fixed by*: Applying `porcelain_glaze_a.png` with truthful ceramic roughness (0.18–0.28), crisp galvanized pin/cap hardware, and clean skirt spacing on strain discs, 3-disc strings, pin sets, egg guy insulators, and LT shackles.
7. **`power_infra.pole` (28 recipes, 1 fixed)**
   - *vs GTA 6 this lacked*: Concrete PCC poles looked flat/plastic without weathered aggregate breakup; solar beacon pole had dim emissive night readability.
   - *Fixed by*: Upgrading `pcc_concrete_aged_a.png` across the PCC fleet and tuning the solar beacon head's night emissive intensity (2.4) so it reads crisply without bloom blowout.
8. **`power_infra.sign` (4 recipes, 0 failed)**
   - *vs GTA 6 this lacked*: Verified against crispness & rust-edge standards — all 4 (`danger_11kv`, `danger_440v`, `phase_ryb`, `pole_number`) passed on first vision pass with legible SVG-derived markings and clean mounting plates.
   - *Fixed by*: No geometry rebuild required; verified in DAY/GOLDEN and batch context.
9. **`power_infra.telecom` (28 recipes, 6 fixed)**
   - *vs GTA 6 this lacked*: Aviation obstruction beacons on tall lattice/monopole towers lacked punchy night visibility, and rooftop/ground brackets had crushed dark-iron PBR.
   - *Fixed by*: Calibrating red aviation beacon emissive intensity (2.8–3.2) for clean night-sky readability, refining microwave dish/sector antenna contrast, and lifting bracket metalness/roughness.
10. **`power_infra.wall` (32 recipes, 4 fixed)**
    - *vs GTA 6 this lacked*: Cast-iron switches, rusted junction boxes, and tangled cable/conduit assemblies had overly dark diffuse values that lost form in shaded bazaar alleys.
    - *Fixed by*: Lifting dark iron/PVC jacket albedo into physically plausible PBR bounds, sharpening meter face glass contrast, and verifying flush wall-mount alignment (`z = 0`).
11. **`power_infra.wire` (24 recipes, 7 fixed)**
    - *vs GTA 6 this lacked*: Overhead catenary spans, twisted ABC bundles, crossing webs, and kunda hooks were too dark/thin in silhouette and lost readability against mid-day sky or golden haze.
    - *Fixed by*: Calibrating conductor jacket albedo/specular sheen, thickening braided messenger/spacer profiles within bbox, and verifying clean anchor endpoints across 6 m–20 m spans.

### `lights` (6 Sub-Families)

12. **`lights.festive` (34 recipes, 5 fixed)**
    - *vs GTA 6 this lacked*: Several diyas, kandils, and LED rope/kalash motifs either blew out into flat white blobs at night or looked unlit/muddy in daytime.
    - *Fixed by*: Balancing night emissive intensities (1.6–2.8) with warm 2200K–2700K saffron/amber/gold hues, pairing upgraded `brass_aged_a.png` and `copper_patina_a.png` on metallic bodies so they shine in daylight and glow richly at night.
13. **`lights.head` (26 recipes, 21 fixed — major overhaul)**
    - *vs GTA 6 this lacked*: Streetlight cobra/SOX/bowl/flood heads suffered from dead-black matte housings at day, blown-out or dim diffuser lenses at night, and poor reflector depth.
    - *Fixed by*: Rebuilding reflector optics with `flood_reflector_a.png`, lifting dark anodized/cast housings into truthful metallic PBR, calibrating warm sodium (2100K), warm LED (3000K), and cool LED (6500K) emissive lenses (1.8–3.0), and verifying every head across DAY + NIGHT.
14. **`lights.post` (38 recipes, 0 failed)**
    - *vs GTA 6 this lacked*: Inspected all 38 street/heritage/highmast/solar posts — already benefited directly from the upgraded `galvanized_pole_a.png`, `brass_aged_a.png`, and `copper_patina_a.png` textures.
    - *Fixed by*: Verified 100% across DAY, GOLDEN, NIGHT, and batch-16 sheets (including Pink City heritage chhatri, Jal Mahal, and triple-globe boulevard posts); zero visual defects.
15. **`lights.shop` (30 recipes, 12 fixed)**
    - *vs GTA 6 this lacked*: Backlit shop signboxes (`chai`, `medical`, `open`, `warm`, `cool`, `vertical`), neon marquees, and focus spots either washed out their graphic text at night due to excessive emissive gain or had flat black frames.
    - *Fixed by*: Dialing backlit signbox emissive intensity to the sweet spot (1.5–2.2) so typography ("CHAI JAIPUR", medical cross, "OPEN") stays razor-sharp at night while casting warm ground reflection, and refining aluminum/painted frame PBR.
16. **`lights.wall` (34 recipes, 15 fixed)**
    - *vs GTA 6 this lacked*: Heritage jharokha brackets, coach lanterns, caged bulbs, pillar lamps, and temple niche lights had dark-iron housings that disappeared at night and inconsistent glass emissive balance.
    - *Fixed by*: Upgrading brass/copper/iron PBR, balancing warm tungsten/amber diffuser emissives (1.6–2.6) behind jaali/cage cutouts, and verifying wall-plate flushness.
17. **`lights.work` (18 recipes, 4 fixed)**
    - *vs GTA 6 this lacked*: Tripod worklights, bamboo bazaar/tent rigs, and mobile light towers had flat plastic yellow paint and overly harsh halogen glare.
    - *Fixed by*: Applying chipped industrial `paint_yellow_work_a.png` and `flood_reflector_a.png`, tuning dual/quad work-lamp emissives (2.2–3.0), and lifting dark steel tripod frames.

---

## 5. V4 Family Sheets & V5 In-Situ Context Verification

- **V4 (12 Batch-16 Composite Sheets)**: Verified instanced coherence, palette harmony, draw-call efficiency, and zero tiling/flicker across `power_infra` (`bundle`, `dt`, `ground`, `pole`, `telecom`, `wall`) and `lights` (`festive`, `head`, `post.cobra`, `post.heritage`, `shop`, `wall`).
- **V5 (21 Composed Context Frames)**: Inspected 7 hero street/substation/bazaar scenes (`bazaar_11kv_lt`, `alley_pcc_web`, `span_pair_street`, `substation_bay_full`, `heritage.chhatri`, `sodium.bazaar`, `festive.arch.gate`) across **DAY**, **GOLDEN**, and **NIGHT**.
- **Curated Evidence Committed**: `research/qa/part4-w18/` contains **48 curated PNGs** (12 V4 batch-16 + 14 V5 context + 22 showcase/fix-loop frames, all ≤171 KB, total ~5.2 MB) alongside `capture_w18.py`.
- **Full Vision Ledger**: `fleet/part4/w18/vision-ledger.jsonl` (1,003 verified entries, 100% 1-to-1 integrity).
