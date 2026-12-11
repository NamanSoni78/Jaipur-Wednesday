# Part 1 — Work Order 21 (`soft_cloth`): Cloth, Soft Props & Celebratory

**Category:** `soft_cloth` | **Branch:** `part1/w21` | **Objects shipped:** **204** (target ≥180) | **Textures:** **52** (30 SVG + 22 AI) | **Variants:** **690** (avg 3.38/object)

---

## 1. Gates Checklist (All Green)

- [x] `npm run objects:qa` — **PASS: 204 `soft_cloth` recipes, 0 errors, 0 warnings** (218 total incl. 14 samples: 0 errors, 0 warnings)
- [x] `npm run tex:qa` — **PASS: 52 `soft_cloth` textures, 0 errors, 0 warnings** (all 64×64 PNGs, 0.4–11.9 KB; 6 real-alpha `_cutout` maps)
- [x] `python3 tools/objects/build_index.py` — **PASS** (`soft_cloth: 204 objects`; `index.json` kept clean in PR per `fleet/part1/README.md` so the orchestrator regenerates it once after all 22 merges without conflicts)
- [x] `npx tsc --noEmit` — **PASS: 0 errors**
- [x] `npm run build` — **PASS: Next.js 16.5.1 production build succeeded** (`/`, `/_not-found`, `/objectlab`)
- [x] Visual QA in `/objectlab` — **15 screenshots captured & inspected** in `research/qa/part1-soft_cloth/` (DAY / GOLDEN / NIGHT × LOD0 / LOD2 + `batch=16` instancing proof, 0 console errors, 0 page errors, all files <180 KB)

---

## 2. Object Count by Family

| Family | Subfamilies Covered | Objects |
|---|---|---:|
| **1. Clotheslines** | Complete catenary sagging lines with sarees (single/double/triple/weathered), kurta sets, salwar, shirts, jeans, school uniforms, kids clothes, socks, towels, gamchas, kitchen aprons, double/single bedsheets, airing dhurries, sunning razais, dhobi ghat long line, balcony mixed lines, folding & empty stands (`clothesline.*`) | 26 |
| **2. Indoor Cloth** | Pleated curtains with rods & tie-backs (cotton 100/120/150cm, door, double, sheer voile, Bagru & Sanganer blockprint, valance pelmet, haveli velvet: 12), blinds (bamboo chick open/closed/wide, cloth roller, venetian 100/150: 6), cushions & bolsters (sofa single/pair/pile, bolster single/pair/row, diwan set/corner, floor pouf, shisha accent: 10), bedding & razai quilts (fitted/messy single & double sheets, charpai sheet, folded/spread/hanging/stacked razais, khes, folded blanket: 12), dhurries (10+ flatweave patterns + rolled bundle: 11), rugs (Persian large/runner, jute rect/round, blockprint accent: 5), tablecloths & runners (dhaba check, 6-seat dining, round cafe, puja asan, blockprint & embroidered runners: 6), mats (chataai rolls/spread, coir & rubber doormats, prayer asan: 6), floor seating (gadda single/folded/baithak, palla mat, chataai+takia setups: 6), cloth storage (shelf saree/shirt/towel stacks, potli bundle: 4) | 78 |
| **3. Outdoors Soft** | Shamiana tents with poles/ropes/pegs (small/medium/grand hero/sidewall/folding gazebo: 5), market canopy cloth drapes & scalloped valances (`canopy.*`: 4), striped & weathered shop awnings (`awning.*`: 5), umbrellas (classic black open/closed, colorful/striped market, huge garden, decorative Rajasthani: 6), chair & vehicle dust covers (car hatchback/sedan/SUV, Activa scooter, motorcycle, auto monsoon flap, garden/plastic chair covers: 8) | 28 |
| **4. Celebration** | Triangular temple flags with poles & ropes (`flag.temple_*`: 5), party-neutral civic flags & buntings (`flag.civic_*`: 4), festive & fairy-light cloth buntings (`bunting.*`: 5), flex banners with SVG text `WELCOME` & `SHUBH VIVAH` (`banner.*`: 4), wedding gate arches, entry pillars & mandap stage drapes (`wedding.*`: 4), pandal ceiling swags, pillar drapes, wall backdrops & fairy curtains (`pandal.*`: 4), kalash cloth drapes (`kalash.*`: 2) | 28 |
| **5. Kites & Play** | Makar Sankranti patang fighter kites (single, chand-tara, striped, 5-pack, 10-pack fan, wall rack, tangled wire) & manjha charkhi spools (`kite.*`: 10), gully cricket (bat, stumps, full set), badminton (racket, pair, cutout net), football + cutout goal, gilli-danda, marbles/kanche, lattu tops, carrom striker pouch, skipping rope, hopscotch beanbags (`play.*`: 14) | 24 |
| **6. Decorative Cloth** | Doorway torans (mango-leaf, marigold, bead+bell, fabric strips, wide haveli: 5), bandhani/lehariya/blockprint/shisha wall hangings (`hanging.*`: 4), embroidered & shisha throws (`throw.*`: 2), sari bolts, racks, stacks, draped stands, dupatta displays & swatch fans for W19 textile shops (`display.*`: 7), floor cloth stacks & tailor scrap piles (`bundle.*`: 2) | 20 |
| **TOTAL** | **30 subfamilies across all 6 required families** | **204** |

---

## 3. Triangle Stats & Class Mix

### Triangle Counts Across LODs (204 `soft_cloth` Objects)

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| **Average tris** | 158.9 | 111.5 | 44.4 |
| **Median tris** | 142 | 96 | 36 |
| **Min tris** | 14 | 14 | 6 |
| **Max tris** | 1,334 | 680 | 214 |

All 204 objects sit strictly within their PART1-OBJECT-SPEC §4 budgets (`default` 350/140/60, `detail` 1200/450/180, `vegetation` 800/300/100, `hero` 3000/1000/350).

### Class Mix

| Class | Count | Share | Notes |
|---|---:|---:|---|
| `class:default` | 139 | 68.1% | Standard reusable soft props, drapes, rugs, mats, cushions, flags, kites |
| `class:detail` | 60 | 29.4% | Multi-item clotheslines, diwan/baithak sets, vehicle covers, market umbrellas, shop sari displays, fairy buntings |
| `class:vegetation` | 2 | 1.0% | `soft_cloth.toran.mango_leaf.a` and `soft_cloth.toran.marigold_doorway.a` (organic leaf/flower doorway torans) |
| `class:hero` | 3 | 1.5% | Justified in `notes`: `soft_cloth.tent.shamiana_grand.a` (588/428/214 tris), `soft_cloth.wedding.gate_arch_grand.a` (1334/680/195 tris), `soft_cloth.wedding.mandap_stage_drape.a` (804/568/174 tris) |

---

## 4. Textures (52 Total) & Pollinations Rate-Limit Notes

- **Total textures:** **52** PNGs in `public/assets/objects/tex/soft_cloth/` (all 64×64, 0.4–11.9 KB, 0 QA errors/warnings).
- **Method split:**
  - **30 SVG-rasterized textures** (`tools/textures/svg2png.py`): crisp geometric patterns (10 distinct dhurrie flatweaves, 3 patang fighter kite patterns, awning stripes, venetian blinds, dhaba check, coir & rubber doormats, shisha mirror grid, flex banners with crisp `WELCOME` and `SHUBH VIVAH` text, civic tricolor-adjacent stripes, chataai weave) plus **6 real-alpha `_cutout` maps** (`awning_scallop_cutout`, `bunting_flags_cutout`, `flag_temple_cutout`, `net_badminton_cutout`, `toran_bead_cutout`, `toran_mango_cutout`).
  - **22 AI-generated organic fabric textures** (`tools/textures/pollinations.py`, generated ≥768px and downscaled to 64×64): `bandhani_tie_a`, `blockprint_bagru_a`, `blockprint_sanganer_a`, `lehariya_wave_a`, `saree_silk_a`, `saree_border_a`, `shamiana_print_a`, `razai_quilt_a`, `persian_rug_a`, `marigold_garland_a`, `embroidery_shisha_a`, `cotton_washed_a`, `cotton_linen_a`, `denim_worn_a`, `canvas_tarp_a`, `jute_weave_a`, `bamboo_mat_a`, `velvet_drape_a`, `satin_festive_a`, `sheer_curtain_a`, `towel_terry_a`, `wool_blanket_a`.
- **Visual inspection & regen:** All 52 textures were inspected on a contact sheet. One AI texture (`embroidery_shisha_a`) initially rendered a cushion on a white background; it was deleted from cache and regenerated cleanly (`--seed 2199`) as a full-bleed embroidered cloth weave.
- **Pollinations rate-limit notes:** During the 22-job batch run, primary model `microsoft/mai-image-2.7-flash` returned HTTP 429 on 11 jobs; `tools/textures/pollinations.py` automatically fell back to `black-forest-labs/flux.2-klein-4b` with zero failed jobs (final split: 12 `flash`, 11 `flux` including the 1 regeneration).

---

## 5. Best `/objectlab` QA Screenshots (15 Captured, Top 10 Highlighted)

All screenshots live in `research/qa/part1-soft_cloth/` (with `capture-stats.json` and `capture_soft_cloth.py`):

1. `research/qa/part1-soft_cloth/01-saree-triple-day-lod0.png` — Triple saree clothesline (`DAY`, `LOD0`, `bbox=1`, `refcube=1`): sagging catenary rope, clothespins, 3 distinct sarees with zari pallu borders.
2. `research/qa/part1-soft_cloth/03-saree-triple-day-lod2.png` — Triple saree clothesline (`DAY`, `LOD2`): silhouette-preserving cloth planes (194 tris rendered).
3. `research/qa/part1-soft_cloth/04-saree-triple-batch16.png` — Triple saree clothesline (`DAY`, `LOD1`, `batch=16`): 16 instanced clotheslines in 16 draw calls at 56 fps.
4. `research/qa/part1-soft_cloth/05-diwan-set-golden-lod0.png` — Rajasthani diwan cushion & bolster set (`GOLDEN`, `LOD0`, `bbox=1`): maroon bolsters with gold end-tassels + alternating blockprint/shisha cushions.
5. `research/qa/part1-soft_cloth/06-curtain-bagru-day-lod0.png` — Bagru blockprint pleated curtain (`DAY`, `LOD0`, `bbox=1`): rod with brass finials, pleated drape, indigo tie-back.
6. `research/qa/part1-soft_cloth/07-shamiana-grand-day-lod0.png` — Grand 6×4.5m wedding shamiana (`DAY`, `LOD0`, `bbox=1`): printed canopy, bamboo poles, guy ropes & pegs, alpha-cutout bunting valance.
7. `research/qa/part1-soft_cloth/08-shamiana-grand-day-lod2.png` — Grand wedding shamiana (`DAY`, `LOD2`): full canopy + valance silhouette preserved.
8. `research/qa/part1-soft_cloth/10-wedding-gate-golden-lod0.png` — Grand wedding gate arch (`GOLDEN`, `LOD0`, `bbox=1`): `SHUBH VIVAH` banner, draped pillars wrapped in marigold rings, double marigold swag, brass kalash toppers.
9. `research/qa/part1-soft_cloth/11-wedding-gate-night-lod0.png` — Grand wedding gate arch (`NIGHT`, `LOD0`): warm emissive fairy bulbs glowing at night.
10. `research/qa/part1-soft_cloth/12-mandap-night-lod0.png` — Wedding mandap stage backdrop (`NIGHT`, `LOD0`): pleated ivory+crimson drapes, marigold swag, vertical glowing fairy-light drops.

*(Additional verified shots in folder: `02-saree-triple-golden-lod0.png`, `09-scooter-cover-day-lod0.png`, `13-fairy-bunting-night-lod0.png`, `14-patang-bundle-day-lod0.png`, `15-toran-haveli-golden-lod0.png`.)*

---

## 6. Bugs / Observations in Shared Tools & Spec (Reported, Not Modified)

1. **`tools/objects/build_lods.py` drops thin cloth `plane` primitives at LOD2:** `part_volume()` ranks parts strictly by 3D bounding volume (`w * h * d`). Because `plane` cloth parts (sarees, curtains, flags, banners, canopy sheets) have near-zero thickness, `build_lods.py` ranks them below poles/rods/pegs and drops the cloth sheets entirely when pruning for LOD2, leaving bare poles.
   - **Local workaround (no shared tools modified):** Generated silhouette-preserving LOD1 and LOD2 arrays directly inside our `soft_cloth` recipes so large-area `plane` cloth parts are retained at LOD2 while small hardware (pins, rings, tassels, individual bulbs) is culled.
   - **Suggested fix for orchestrator:** Weight `plane` primitives by surface area (`w * h * k`) rather than 3D volume in `tools/objects/build_lods.py`.
