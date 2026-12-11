# Part 1 — Work Order 9 Report (`kitchen_bath`)

**Branch:** `part1/w9`  
**Category:** `kitchen_bath`  
**Total Objects:** **322** (target ≥ 280, stretch 400)  
**Custom Textures:** **36** (22 Pollinations AI + 14 SVG, all 64×64 px, 0 errors, 0 warnings)

## Gates Checklist

- [x] `npm run objects:qa` — **PASS**: `kitchen_bath` 322 objects, **0 errors, 0 warnings** (`samples` 14 objects, 0 errors, 0 warnings; 336 total)
- [x] `npm run tex:qa -- --category kitchen_bath` — **PASS**: 36 files, **0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` — **PASS**: indexed 322 `kitchen_bath` + 14 `samples` into `public/assets/objects/index.json`
- [x] `npx tsc --noEmit` — **PASS**: 0 errors
- [x] `npm run build` — **PASS**: Next.js 16.5.1 production build succeeded cleanly
- [x] Visual QA in `/objectlab` — **PASS**: 16 screenshots captured in `research/qa/part1-kitchen_bath/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD2 + `batch=16` instanced rendering, zero console/page errors, all files < 200 KB
- [x] File size & scope audit — **0 files > 200 KB**, zero forbidden files modified

## Object Count by Family

| Family | Prefix | Objects | LOD0 Avg / Max | LOD1 Avg / Max | LOD2 Avg / Max | Highlights |
|---|---|---:|---:|---:|---:|---|
| Gas Systems | `kitchen_bath.gas.*` | 52 | 375.8 / 1104 | 79.8 / 212 | 46.2 / 108 | 14.2/19/5kg LPG cylinders (fresh, worn, rusty, regulator, cap, trolley), 2/3/4-burner steel & glass stoves, kerosene wick & Primus, Rajasthani mud/brick chulhas with ash rings, induction, pyramid/curved/slanted/dhaba chimneys, Suraksha hoses, complete stove+cylinder corner sets |
| Cookware | `kitchen_bath.cookware.*` | 68 | 225.9 / 512 | 81.5 / 256 | 49.4 / 160 | Brushed-steel patilas, iron/steel/brass/non-stick kadhais, roti/dosa/clay/commercial tawas, 2L/3L/5L/7.5L/handi pressure cookers with whistles, copper/brass/clay handis, 3- & 5-tier stacked dekchis, katoris, steel/melamine/leaf thalis, served thali set, spoon & ladle stands, tapri chai kettles, tea pans, brass/steel dabara-tumblers, jugs, flasks, 4-tier tiffin dabba |
| Storage | `kitchen_bath.storage.*` | 52 | 414.0 / 1016 | 133.9 / 440 | 62.6 / 176 | 7-pot round masala dabba (open with 7 colorful spices, closed, glass-lid, brass, wood), glass/plastic/steel masala jar rows, 10/20kg atta drums, oil dispensers & 15kg tin, ceramic achar barnis + sun-curing cloth pickle jar, terracotta water matkas with water-stain rings + stands + brass tap + doi ladle + wet-cloth wrap, stacked steel drums, fridge bins, milk dolchis |
| Kitchen Furniture & Filters | `kitchen_bath.furn.*` | 50 | 365.0 / 1184 | 103.4 / 444 | 52.2 / 176 | Black granite, Makrana marble & Kota stone platform counters with tiled splashback, modular cabinets, single/double/ceramic/standalone steel sinks, wall & corner bartan racks (empty & loaded), 3/4-tier veg trolleys, perforated veg & market baskets, onion-potato cutout mesh bags, old 2-tier steel candle water filters, wall & under-sink RO purifiers, 20L bottle dispenser |
| Bath | `kitchen_bath.bath.*` | 64 | 224.4 / 784 | 73.9 / 192 | 33.7 / 108 | Indian Orissa squat pans & western commodes (fresh & aged), **THE Indian bathroom triad** (squat pan + bucket + mug + wall tap, fresh & weathered), pedestal/corner/counter/vanity washbasins, overhead/rain/handheld showers, health faucets, long-body/pillar/swan-neck/wall-mixer taps, geyser pipe & valve sets, 15/20/25L colorful buckets + lids + mugs + patra stools, soap cases, towel rails + towels, small bath mirrors, toilet brushes, floor wipers, Kota washing stone, cutout drain grates, non-slip mats |
| Utility | `kitchen_bath.util.*` | 36 | 202.9 / 448 | 52.6 / 176 | 27.6 / 96 | Phool jhadu & kilawala/seekh jhadu brooms, cobweb duster, dustpan set, cotton pocha & spin/string/flat mops, small pedal/swing/mesh/steel dustbins, coir scrubbers, folding & wall cloth drying racks, cloth-clips bag, 200L/100L/50L blue water drums, **mug-on-chain at water drum & wall tap** |
| **Total** | **`kitchen_bath.*`** | **322** | **299.2 / 1184** | **88.3 / 444** | **45.9 / 176** | **153 objects with 2–6 Jaipur color/finish variants (47.5%)** |

## Triangle Stats & Class Mix

- **Overall Triangles:** LOD0 avg `299.2` (max `1184`), LOD1 avg `88.3` (max `444`), LOD2 avg `45.9` (max `176`).
- **Class Mix:**
  - `class:default` (≤ 350 / 140 / 60): **249 objects (77.3%)**
  - `class:detail` (≤ 1200 / 450 / 180): **73 objects (22.7%)** — used for multi-item corner sets, open 7-pot masala dabba, loaded bartan racks, 3/4-burner stoves, and bathroom triad sets.
  - `class:hero`: **0 objects (0.0%)**

## Texture Summary (`public/assets/objects/tex/kitchen_bath/`)

- **Total:** **36 textures** (all 64×64 PNG, 0 QA errors, 0 warnings; max size 11.8 KB).
- **Method Split:**
  - **22 Pollinations AI textures** (organic/weathered PBR surfaces: brushed & soot-stained steel, aged brass, hammered copper, cast iron, terracotta matka with white mineral water-stain rings, mud chulha plaster, wood ash, black granite, Makrana marble, Kota stone, fresh & aged ceramic, worn LPG paint, neutral-grey bucket plastic with scale rings, broom grass, coconut coir, cotton terry towel, spice masala, dusty glass, worn chrome, braided rubber hose).
  - **14 SVG textures** (crisp geometric & alpha cutouts: kitchen splash tile, blue bath tile, terracotta floor tile, `drain_grate_cutout`, `mesh_basket_cutout`, `onion_mesh_cutout`, chimney baffle, induction LED panel, glass stove top, LPG stencil band, two-tone ceramic achar barni, non-slip pebble mat, bathroom mirror sheen, RO purifier front panel).
- **Rate-Limit & QA Notes:**
  - During the initial 22-job AI batch, `microsoft/mai-image-2.7-flash` hit 429 rate limits on 16 jobs and cleanly fell back to `black-forest-labs/flux.2-klein-4b`.
  - Visual contact-sheet review caught 8 AI textures that rendered isolated objects on white backgrounds (or thin borders) instead of full-bleed tileable surfaces, plus 1 E-FLAT white towel and 2 SVG `<mask>` alpha issues (`cairosvg` ignored `<pattern>` inside `<mask>`). All were regenerated/fixed with full-bleed macro prompts (all 8 succeeded on `flash`) and explicit SVG geometry cutouts, then re-verified visually and via `npm run tex:qa`.

## Best QA Screenshots (`research/qa/part1-kitchen_bath/`)

1. `01-gas-stove-cyl-day.png` — 2-burner stove + 14.2kg cylinder + orange Suraksha hose corner set (DAY, LOD0, bbox on)
2. `02-gas-stove-cyl-golden.png` — Stove & cylinder corner set under GOLDEN lighting
3. `03-gas-stove-cyl-lod2.png` — Stove & cylinder corner set LOD2 silhouette check
4. `04-gas-chulha-night.png` — Rajasthani mud chulha with ash bed & embers under NIGHT lighting
5. `05-gas-induction-night.png` — Induction cooktop with glowing red LED indicator (NIGHT, LOD0)
6. `06-cookware-cooker-day.png` — 5L Indian pressure cooker with brushed steel & whistle (DAY, LOD0, bbox on)
7. `07-cookware-thali-golden.png` — Complete served Indian steel thali set (GOLDEN, LOD0)
8. `08-cookware-kettle-day.png` — Iconic chai tapri kettle with gooseneck spout & bail handle (DAY, LOD0)
9. `09-storage-masala-dabba-day.png` — Open 7-pot steel masala dabba with colorful spices & lid (DAY, LOD0)
10. `10-storage-matka-golden.png` — Earthen terracotta water matka with water-stain rings on steel stand + doi ladle (GOLDEN, LOD0, bbox on)
11. `11-storage-matka-lod2.png` — Terracotta matka set LOD2 silhouette check
12. `12-furn-sink-counter-day.png` — Black granite kitchen platform counter + tile splashback + steel sink (DAY, LOD0, bbox on)
13. `13-furn-ro-night.png` — Wall-mounted RO purifier with emissive status LEDs (NIGHT, LOD0)
14. `14-bath-triad-day.png` — **THE Indian bathroom triad**: Orissa squat pan + blue bucket + bath mug + wall bib tap (DAY, LOD0, bbox on)
15. `15-util-mug-chain-drum-golden.png` — 200L blue water drum with chained steel mug (GOLDEN, LOD0)
16. `16-batch16-buckets.png` — 16 instanced bath buckets (`batch=16`, LOD1, 6 draw calls at 67 FPS on SwiftShader)

## Tooling / Spec Observations (Reported, Not Modified)

- `tools/textures/svg2png.py` (`cairosvg`): SVG `<mask>` referencing a `<pattern>` does not reliably produce alpha holes when rasterized; authoring cutout textures with explicit `<rect>`/`<path>` strokes/bars works reliably and passes `tex:qa` (`RGBA+A`).
- `tools/objects/build_lods.py`: On 3 objects whose largest single part was a multi-segment `tube` (`hose_coiled.a`) or high-ring `lathe` (`matka_stand_rust.a`, `matka_stand_steel.a`), auto-LOD2 emitted a warning and exceeded the 60-tri `class:default` budget; hand-authoring clean LOD2 replacements resolved all 3 to 0 errors.
