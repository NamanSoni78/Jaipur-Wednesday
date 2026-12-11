# Part 1 — Work Order 7: `furniture` (Living & Bedroom) — 403 Objects

## 1. Pre-PR Gates Checklist

- [x] `npm run objects:qa` — **PASS**: `furniture` 403 objects, **0 errors, 0 warnings** (417 total with 14 samples)
- [x] `npm run tex:qa -- --category furniture` — **PASS**: 34 textures (all 64×64 PNG, <12 KB each), **0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` — **PASS**: `public/assets/objects/index.json` rebuilt (403 furniture + 14 samples)
- [x] `npx tsc --noEmit` — **PASS**: 0 errors
- [x] `npm run build` — **PASS**: Next.js 16.5.1 production build succeeded (5/5 static pages generated)
- [x] Visual QA in `/objectlab` — **PASS**: 18 screenshots captured in `research/qa/part1-furniture/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD2 + two `batch=16` instancing checks (4–6 draw calls for 16 instances)

---

## 2. Object Count by Family

| Family Group | Recipe Prefixes | Count |
|---|---|---:|
| Sofas, Diwans & Lounge | `sofa` (46), `diwan` (12), `sofabed` (5), `ottoman` (4), `settee` (1) | **68** |
| Chairs, Stools, Moras & Benches | `chair` (49), `stool` (12), `mora` (8), `bench` (8), `rocker` (5) | **82** |
| Beds, Bunk Beds, Charpais & Headboards | `bed` (28), `charpai` (12), `bunk` (6), `headboard` (6) | **52** |
| Mattresses, Bedding & Cushions | `mattress` (12), `razai` (10), `pillow` (8), `bolster` (8), `bedsheet` (6) | **44** |
| Tables (Dining, Study, Tea, Side, Folding, Trestle) | `table` (64) | **64** |
| Storage & Cabinets | `almirah` (10), `wardrobe` (8), `bookshelf` (8), `dresser` (6), `tvunit` (6), `shoerack` (6), `trunk` (6), `storage` (6), `wallshelf` (5), `crockery` (5) | **66** |
| Indian Specifics | `jhula` (6), `pata` (5), `bajot` (5), `chowki` (5), `palna` (4), `screen` (1), `rehal` (1) | **27** |
| **Total** | **37 sub-families** | **403** |

---

## 3. Triangle Stats & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| Average tris | 274.5 | 79.8 | 38.3 |
| Maximum tris | 2,142 | 248 | 96 |
| Minimum tris | 32 | 12 | 12 |

| Class | Count | Share |
|---|---:|---:|
| `class:default` (≤350 / 140 / 60) | 259 | 64.3% |
| `class:detail` (≤1200 / 450 / 180) | 138 | 34.2% |
| `class:hero` (≤3000 / 1000 / 350) | 6 | 1.5% |

**Hero pieces (each justified in `notes`):**
- `furniture.bed.double_brass_victorian_poster` — heritage Victorian-Indian brass poster double bed
- `furniture.bed.double_rajasthani_bridal` — carved Rajasthani heritage bridal double bed with bolsters
- `furniture.diwan.royal_palace_masnad` — royal palace carved diwan with masnad bolsters & carved back
- `furniture.jhula.rajasthani.grand` — grand carved Rajasthani indoor jhula swing with A-frame stand & brass chains
- `furniture.sofa.3seat_maharaja_heritage` — Maharaja carved heritage 3-seater sofa with bolsters
- `furniture.wardrobe.rajasthani.carved` — carved Rajasthani heritage teak almirah wardrobe with pediment & finials

**Quality invariants:** 0 single-part objects, 0 missing-variant objects (every object has 3–6 real Jaipur palette color variants), 0 files >200 KB.

---

## 4. Textures (`public/assets/objects/tex/furniture/`)

- **Total textures:** 34 PNGs (all 64×64 px, 0.2 KB – 11.8 KB each, 0 errors / 0 warnings on `tex:qa`)
- **Method split:**
  - **18 AI textures** (`pollinations.py` — `sheesham_wood_a/b`, `mango_wood_a`, `plywood_laminate_a`, `painted_wood_worn_a`, `leatherette_a`, `velvet_upholstery_a`, `cotton_blockprint_a`, `jaipur_razai_quilt_a`, `mattress_ticking_a`, `coir_fiber_a`, `almirah_steel_a/worn_a`, `marble_makrana_a`, `granite_dark_a`, `brass_aged_a`, `jute_burlap_a`, `carved_wood_relief_a`)
  - **16 SVG textures** (`svg2png.py` — `charpai_niwar_a`, `charpai_rope_a`, `cane_rattan_a`, `mora_reed_a`, `dhurrie_stripe_a`, `tufted_fabric_a`, `cushion_quilted_a`, `books_row_a/b`, `almirah_louver_a`, `trunk_rivets_a`, `wood_slats_a`, `mirror_glass_a`, `plastic_molded_a`, plus 2 alpha cutouts: `jaali_wood_cutout`, `cane_webbing_cutout`)
- **Rate-limit & visual QC notes:** Initial 18-job batch hit `429` on `mai-image-2.7-flash` for 8 jobs and fell back to `flux.2-klein-4b`. Visual contact-sheet inspection caught 4 flux-generated textures with white margins or object outlines (`almirah_steel_a`, `almirah_steel_worn_a`, `carved_wood_relief_a`, `cotton_blockprint_a`); all 4 were deleted and regenerated edge-to-edge with `--model flash --no-fallback` and visually verified clean.

---

## 5. 10 Best `/objectlab` QA Screenshots (`research/qa/part1-furniture/`)

1. `research/qa/part1-furniture/02_sofa_golden_lod0.png` — Maharaja 3-seater heritage sofa (GOLDEN, LOD0)
2. `research/qa/part1-furniture/05_diwan_golden_lod0.png` — Royal palace diwan with masnad bolsters (GOLDEN, LOD0)
3. `research/qa/part1-furniture/07_chair_batch16.png` — 16 instanced Nilkamal plastic monoblock chairs (DAY, LOD1, 4 draw calls)
4. `research/qa/part1-furniture/08_mora_golden_lod0.png` — Classic hourglass Jaipur sarkanda-reed mora stool (GOLDEN, LOD0)
5. `research/qa/part1-furniture/09_bed_bridal_golden.png` — Carved Rajasthani bridal double bed (GOLDEN, LOD0)
6. `research/qa/part1-furniture/10_charpai_day_lod0.png` — Dressed charpai with Sanganeri gadda, bolster & folded razai (DAY, LOD0)
7. `research/qa/part1-furniture/12_table_dining_golden.png` — 6-seater Makrana marble-top royal dining table (GOLDEN, LOD0)
8. `research/qa/part1-furniture/15_bookshelf_day_lod0.png` — 5-tier wooden bookcase filled with colorful Indian books (DAY, LOD0)
9. `research/qa/part1-furniture/16_jhula_golden_lod0.png` — Grand carved Rajasthani indoor jhula swing with brass chains (GOLDEN, LOD0)
10. `research/qa/part1-furniture/18_wardrobe_carved_day.png` — Carved Rajasthani heritage teak wardrobe (DAY, LOD0)

Additional lighting/LOD/batch captures included in `research/qa/part1-furniture/`: `01_sofa_day_lod0.png`, `03_sofa_night_lod0.png`, `04_sofa_day_lod2.png`, `06_chair_monoblock_day.png`, `11_charpai_day_lod2.png`, `13_almirah_godrej_day.png`, `14_almirah_batch16.png`, `17_jhula_night_lod0.png`.

---

## 6. Bugs / Observations in Shared Tools & Spec (Reported Only — Not Modified)

- **`/objectlab` metallic response without IBL envMap:** High-metalness surfaces (`metalness: 0.55–0.65`, per spec §6 painted metal) appear noticeably dark in `/objectlab` because the viewer has no environment map for specular metal reflections; in the full game scene with sky/interior IBL this will read much brighter.
- **`pollinations.py` flux fallback:** When `mai-image-2.7-flash` returns HTTP 429 and auto-falls back to `flux.2-klein-4b`, `flux` tends to add thin white borders or draw standalone objects instead of full-bleed tileable surfaces unless explicitly guarded or forced to `--model flash --no-fallback`.
