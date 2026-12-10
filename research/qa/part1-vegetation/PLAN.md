# W6 VEGETATION — Family Coverage Plan (≥320 objects, stretch 450)

Scope: `public/assets/objects/catalog/vegetation/*.json` (id prefix `vegetation.`),
textures in `public/assets/objects/tex/vegetation/`. QA in `research/qa/part1-vegetation/`.

## Texture plan (SVG first — all cutouts MUST be SVG; AI only for organic surfaces)

### Shared bark textures (AI, Pollinations; reused across species — batching GOOD)
- `bark_neem_a` reuse: samples/bark_neem_a (exists)
- `bark_peepal_a` — pale smooth bark with religious red thread marks
- `bark_kikar_a` — dark fissured thorny bark
- `bark_palm_a` — ringed palm trunk
- `bark_gulmohar_a` — light grey-green smooth bark (semi-evergreen)
- `bark_dry_a` — bleached grey dead-wood

### Canopy card cutouts (SVG, alphaTest 0.5, 64px)
- `leaves_neem_cutout` reuse: samples/neem_leaves_cutout (exists)
- `leaves_peepal_cutout` — heart-shaped glossy leaves, deeper green
- `leaves_gulmohar_cutout` — FERN-LIKE bipinnate leaves, ORANGE-red flower clusters overlaid
- `leaves_amaltas_cutout` — pinnate leaves + hanging YELLOW flower cascades
- `leaves_kikar_cutout` — fine feathery small leaves + thorn strokes
- `leaves_mango_cutout` — dark leathery ellipse leaves, dense canopy
- `leaves_jamun_cutout` — glossy dark leaves
- `leaves_palm_cutout` — single palm FROND (fan of lancelets) for radial cards
- `leaves_datepalm_cutout` — bluish frond with spiky stalk
- `leaves_eucalyptus_cutout` — pale sickle leaves, sparse airy canopy
- `leaves_silveroak_cutout` — silvery-green divided leaves + orange bloom tips
- `leaves_sheesham_cutout` — fine feathery leaves
- `leaves_pilkhan_cutout` — rough oval leaves
- `leaves_arjuna_cutout` — large dull leaves, broad crown
- `leaves_dead_cutout` — bare twisted twigs (dead tree)
- `leaves_storm_broken_cutout` — jagged torn canopy half
- `leaves_lollipop_cutout` — dense rounded pruned-top canopy
- `leaves_bamboo_cutout` — bamboo LEAF fan clusters
- `leaves_banana_cutout` — big paddle leaves
- `leaves_sugarcane_cutout` — tall grass blades
- `leaves_cactus_pad` — NO cutout needed (solid), texture instead

### Bush/shrub cutouts (SVG 64px)
- `bush_leafy_cutout` — mixed scrub foliage blob
- `bush_bougainvillea_cutout` — MAGENTA bract clusters + green leaves
- `bush_lantana_cutout` — orange-pink lantana flower heads
- `bush_croton_cutout` — red-yellow spotted leaves
- `bush_hibiscus_cutout` — big green leaves + red flowers
- `bush_chandni_cutout` — small dark leaves + white flowers
- `grass_dry_cutout` — dry yellow grass tuft blades
- `grass_green_cutout` — green tuft blades
- `grass_mixed_cutout` — green + dry mix
- `weeds_crack_cutout` — sparse weeds (for crack patches)
- `marigold_row_cutout` — marigold flower heads row (orange/yellow)
- `rose_bed_cutout` — rose bush with red/pink blooms

### Ground/surface textures
- `terracotta_a` (AI) — unglazed terracotta surface
- `terracotta_aged_a` (AI) — weathered, water-stained terracotta
- `terracotta_glaze_a` (AI) — glazed ceramic blue/green
- `plastic_pot_a` (AI) — worn plastic pot surface
- `cement_pot_a` (AI) — raw cement surface
- `growbag_a` (SVG→simple fabric grid) — poly grow bag fabric
- `moss_patch_a` (AI) — green moss patch (also usable as plane decal)
- `dry_leaves_a` (AI) — dry leaf litter ground texture
- `pebbles_a` (AI) — river pebbles
- `bark_mulch_a` (AI) — wood chip mulch
- `sand_bed_a` (AI) — riverbed sand texture
- `rock granite/grit` (AI) — rock surface for boulders
- `mud_ring_a` (AI) — wet mud ring around tree base

### Solid-material colors: mostly `color` fields + shared textures. Keep AI calls ≤ ~14.

## Object families (id scheme `vegetation.{family}.{variant}.json`)

### A. TREES (~130 objects)
- neem (3 ages) + variants ×4 each: 12
- peepal (3 ages, aerial roots): 12
- kikar/babul (thorny): 8
- gulmohar (FLAMING ORANGE, 3 sizes): 12
- amaltas (yellow cascades, 3 sizes): 12
- sheesham: 8
- mango (dense, 2 ages): 8
- jamun: 8
- palm: single tall / cluster / short / date palm: 16
- silver oak: 8
- eucalyptus (tall pale): 8
- pilkhan: 8
- arjuna: 8
- roadside-pruned lollipop: 6
- dead/dry tree: 6
- storm-broken: 6

### B. SHRUBS & HEDGES (~60)
- hedge straight 1m (3 heights × 4 variants): 12
- hedge corner (2): 8
- hedge end-cap: 4
- untrimmed bush (3 species looks): 12
- bougainvillea bush/climber (magenta): 8
- lantana: 6
- flowering bush (hibiscus, chandni, jaswandi): 9
- cactus: single/pillar/cluster/flowering: 8
- agave: 4
- banana plant: 6
- sugarcane patch: 4
- bamboo clump green/dry: 6

### C. POTS & PLANTERS (~80)
- terracotta shapes: standard, tapered, rimmed, wide bowl, tall, aged, chipped (7 shapes × colors): 28
- terracotta WITH plants: money plant, snake plant, tulsi (pedestal!), hibiscus, chandni, croton, rose, marigold, jaswandi, aloe: 20
- ceramic glazed (colors): 8
- plastic colored pots: 8
- cement pots: 6
- grow bags: 4
- hanging baskets (2): 4
- window box planters: 3
- tulsi vrindavan pedestal (chowki) decorated: 3

### D. GROUND (~30)
- grass tufts dry/green/mixed (3 sizes each): 12
- weeds in cracks: 4
- moss patches: 3
- dry-leaf litter patches: 3
- flower beds (marigold rows, rose bed): 4
- lawn patch modules: 2

### E. NATURE (~40)
- rocks: small stones (3), medium boulders (3), large boulders (2): 16
- stacked rock pile: 2
- pebble patches: 3
- tree guards: mesh cylinder + bamboo cage: 4
- tree base with mud ring: 3
- exposed roots: 3
- riverbed sand mound: 3
- straw/hay pile: 3
- stone edging around tree: 3

TOTAL: ~340 objects

## Class mix: ~65% vegetation, ~25% default (pots, guards, rocks), ~10% detail (tulsi pedestal, tree base mandala). 

## Workflow
1. SVG generator script writes ~35 cutouts + geometric textures (deterministic, free).
2. AI batch jobs file for ~15 organic textures (paced, one run).
3. Python generator writes all recipes with real-world dims (noted in `notes`).
4. build_lods → qa loop → objectlab visual checks → screenshots.
