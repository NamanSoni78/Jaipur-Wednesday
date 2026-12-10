# W3 ANALYSIS — Area a3: Walled City, the Pink City Crown

> Agent W3, branch `fleet/w3`, base V0.11.1 (2b32ac3). Date 2026-12-10.
> Companion deliverable: `scripts/pipeline/areas/a3_rules.json` (the override pass) + `fleet/reports/w3-report.md` (QA + results).

## 1. What area a3 is, exactly

- **24 chunks** (i10–13 x j13–18), world rect X in [0, 1600), Z in [1200, 3600) — the
  Walled City core, the 1727 Jai Singh II grid, plus the post-wall extensions along
  the axes: MI Road (NW corner chunk strip), Ram Niwas / Albert Hall / Zoo belt
  (south), Sanganeri axis down to Ajmeri.
- **10,384 buildings** (measured `07_area_overrides.py --stats a3`), **1,929 trees**,
  **3 water polys**, 24 curated landmarks.
- Terrain: flat basin — walled city sits at world Y about 25–28 m (abs 436–439 m);
  the DEM is essentially level inside the wall (max relief < 3 m across the core).

## 2. Measured data facts (things that drive every rule below)

- **Roles are useless for street-front matching**: 10,321 of 10,384 buildings (99.4%)
  are role 0 (residential) in Overture; only 30 commercial + 10 civic + 21 monument +
  2 religious. The bazaar streets are road class **5–6** (residential/pedestrian), and
  41.2 of the 85.2 km of road in the area is class 5. Street-front rules must match
  `nearRoad` (≤ 12 m, all classes), never role.
- **Heights are seeded fallbacks, not data**: floors are 2–3 for 90% of buildings
  (3,009 x 2-floor, 6,159 x 3-floor, 1,203 x 4-floor) with heights quantized at
  6/9/12 m. The distribution is believable for the Walled City (2–4 storeys,
  7–12 m) but uniform — no corner emphasis, no bazaar-axis tall rows.
- **Effective tiles today**: pink_jharokha 7,311 (70.5%) + pink_plain 3,040 (29.3%)
  + red_sandstone 23 + commercial 10. The 70/30 jharokha/plain split is applied
  globally by the worker's `pickFacade` — meaning adjacent buildings can share tile
  AND color, producing the "boxes with pink tint" read. The palette has only 5
  fallback pinks and jitter was never applied (no `c` op run for this area).
- **Per-chunk height floors histogram** (n buildings, floors -> count):

| chunk | n | 2f | 3f | 4f | dominant heights |
| --- | --- | --- | --- | --- | --- |
| c10_13 | 672 | 322 | 350 | 0 | 9 m (64%) — Chandpol axis W edge |
| c10_14 | 747 | 318 | 418 | 11 | 9 m — north wall belt |
| c10_15 | 891 | 325 | 501 | 65 | 9 m — Chandi-ki-ummed belt |
| c10_16 | 431 | 142 | 252 | 37 | 9 m — New Gate belt |
| c10_17 | 155 | 47 | 80 | 27 | 9/12 m — MI Road top |
| c10_18 | 101 | 56 | 44 | 1 | 9 m — MI Road corner (tall Rajmandir zone) |
| c11_13 | 594 | 217 | 313 | 64 | 9 m — City Palace north block |
| c11_14 | 520 | 114 | 331 | 75 | 9 m — Choti Chaupar / Iswari Lat |
| c11_15 | 885 | 189 | 550 | 146 | 9 m — New Gate / inner core |
| c11_16 | 398 | 64 | 252 | 73 | 9 m — Ajmeri belt |
| c11_17 | 119 | 20 | 87 | 12 | 9 m — school belt |
| c11_18 | 249 | 84 | 133 | 32 | 9 m — Ram Niwas west |
| c12_13 | 229 | 50 | 132 | 46 | 9 m — City Palace block (Chandra Mahal 21 m) |
| c12_14 | 629 | 137 | 392 | 100 | 9 m — Tripolia belt |
| c12_15 | 933 | 181 | 604 | 148 | 9 m — Bapu axis core |
| c12_16 | 135 | 32 | 82 | 21 | 9 m — Ghat Gate belt |
| c12_17 | 77 | 15 | 51 | 10 | 9 m — Ram Niwas east |
| c12_18 | 117 | 65 | 48 | 4 | 6 m — Zoo belt |
| c13_13 | 371 | 72 | 225 | 69 | 9 m — **Hawa Mahal chunk** (6 hx records, 371 b) |
| c13_14 | 809 | 161 | 520 | 128 | 9 m — Johari axis upper |
| c13_15 | 816 | 169 | 528 | 118 | 9 m — Johari lower / Sanganeri |
| c13_16 | 162 | 43 | 105 | 14 | 9 m — Sanganeri belt |
| c13_17 | 186 | 94 | 90 | 2 | 9 m — Zoo east |
| c13_18 | 158 | 92 | 66 | 0 | 9 m — south belt |

- **Roads by class (km)**: cl1 3.1, cl2 7.8, cl3 2.1, cl4 11.5, cl5 41.2, cl6 8.3,
  cl7 13.1, cl9 3.2. The three bazaar axes run as class 5–6 with names in `rd.nm`
  ("Johari Bazaar" road ribbon present).

## 3. The map (from the landmark coordinates + road ribbons)

```
                 (N)  N
   Chandpol Gate (335, 1555) ---- Tripolia (988, 1609) --- City Palace (1000, 1403)
        |                              |                        Chandra Mahal 21 m
   [Chandpol bazaar axis W--E]    Iswari Lat (776, 1621)   Jantar Mantar (1115, 1477)
        |                              |                    Badi Chaupar (1393, 1452)
   Choti Chaupar (569, 1690) ---------|-------------------- Johari Bazaar (1357, 1525)
        |                              |                    Hawa Mahal (1360, 1477)
   New Gate (651, 2038)           Bapu axis N--S             Sanganeri Gate (1496, 2375)
        |                          (925, 2193)                    |
   Ghat Gate (813, 2427)             |                        (post-wall axis)
   Ajmeri (713, 2525)                 |                    MI Road west end (466, 3013)
        |                          Ram Niwas (965, 2653)   Albert Hall (1184, 2996)
   (wall ring ~710 x ~930 m)       Zoo (1314, 2872)        Kulish Smriti Van (1247, 3316)
```

- **Wall ring** (from the 7 gate positions): irregular octagon, center ~ (832, 2088),
  W--E span about 335 -> 1496 (1.16 km), N--S span about 1402 -> 2525 (1.12 km).
  The wall itself is NOT in Overture (no wall records) — it is represented only by
  gate buildings.
- **The 3 great bazaar axes** (all class 5 roads):
  1. **Johari axis NE--SW**: Hawa Mahal (1360,1477) -> Badi Chaupar (1393,1452) ->
     Johari (1357,1525) -> Choti Chaupar (569,1690) -> Chandpol Gate (335,1555).
  2. **Bapu/Sanganer axis N--S**: City Palace east -> Tripolia -> Bapu (925,2193) ->
     Sanganeri Gate (1496,2375)... (actually Sanganeri is on the S wall; the Bapu
     axis runs N--S at x~925 and Sanganeri axis at x~1496 is a separate line).
  3. **Chandpol axis W--E**: Chandpol Gate (335,1555) -> Choti Chaupar -> Tripolia ->
     Badi Chaupar (the main ceremonial east-west spine, through both chaupars).
- **MI Road modern edge**: world rect around (466, 3013), width ~120 m — the
  post-independence commercial strip with Rajmandir Cinema + 4–5-floor office rows;
  it crosses chunks c10_17/c10_18/c11_17/c11_18.

## 4. Current state of the heroes (before my pass)

- **Hawa Mahal** (c13_13): 6 procedural `hx` records from V0.11 — 5 stepped tiers
  (48 m long Z, 18 m deep tapering to 5 m, h 4.5+2.6*4=14.9 m total) + rear palace
  block 25x44 m. All red_sandstone tile. Reads as stepped slabs, not a jharokha
  screen. **This is the blockout my GLB must replace.**
- **City Palace** (c12_13): 5 `up` records — Chandra Mahal (h 2100, ch 4), Mubarak
  Mahal (h 1400, ch 2), Diwan-i-Khas (ch 2), Diwan-i-Aam (h 844, ch 1), one unnamed
  wall record (h 1400). All red_sandstone. Missing: perimeter wall continuity,
  courtyard zones, flag mast at Tripolia.
- **Jantar Mantar** (c12_13 buildings but site in c12_13/c12_14 edge): named records
  "Ram Yantra" x2 exist as plain role-0 buildings with names. No monument treatment,
  no instruments. The site is (1114.7, 1477.2), just E of the City Palace.
- **Albert Hall** (c12_17): `up` record, h 1600, ch 4, red_sandstone. Needs the
  chhatri ring polish + dome color pass.
- **Gates**: only 3 of 9 have `up` records — Sanganeri (1500, ch 2), Ajmeri x2
  (1450), plus "Chandpole" name-based upgrades that hit a 12x6 m haveli at
  (330.9, 1554.7) 4.3 m from the landmark coord — i.e. the upgrade landed on a
  NEARBY BUILDING, not a gate monument (no gate geometry exists at Chandpol in
  Overture). New Gate, Ghat Gate, Tripolia, Chandpol have NO gate geometry at all.
- **Zoo / Ram Niwas / Kulish Smriti Van**: park zones (t=0) with tree counts
  (c12_16 375 tr, c12_17 324, c13_17 331) — the green belt reads.

## 5. Diagnoses driving the rules (what I will fix and why)

1. **No repetition is currently violated at scale**: adjacent buildings share
   (tile, color) because the worker's seeded 70/30 pick is per-building but the
   5-color fallback palette has no jitter and identical neighbors occur
   (birthday-paradox on 10k buildings x 5 colors). Fix: the a3 rules apply the
   8-color crown palette with jitter >= 0.05 per building, plus tile mixing
   (pink_plain / pink_jharokha / pink_plain_v2 bands by distance to the ceremonial
   core), so adjacent pairs differ in at least tile OR color always.
2. **Street level reads as blank walls**: 0 shopfronts in the whole area (effective
   tiles show zero `g` ops). The bazaar axes and the 9-gate street fronts need
   `g: shopfront / shopfront_v2` via nearRoad <= 12 m matching, with p tuned by
   block character (near-100% on Johari/Bapu cores, ~60% main axes, ~50% side
   lanes, 0% inside courtyards which nearRoad excludes by geometry anyway).
3. **Roofline monotony**: every roof is pink_plaster (worker pickRoof for pink
   walls). Fix: `rt` mix — pink_plaster ~55%, gravel_flat ~35%, sandstone_slab on
   monuments; terracotta-pink `rc` range; ~15% gabled `rf:2` in the older
   northern blocks (c10_13/c10_14/c11_13/c11_14 + c10_15 north half) where the
   pre-1853 shop-house fabric sits.
4. **Tanks**: current `tk` density is only ~55% of buildings with h >= 6 m in the
   fallback (about 50 per dense chunk — c10_13 has 68 for 672 buildings). I will
   top up to ~50% coverage via `a3_props.py` (deterministic, cap 80/chunk).
5. **Hawa Mahal replacement**: the V0.11 hx blockout is 6 flat boxes; the screen
   reads as slabs. I will strip those 6 hx records (a3_heroes.py — allowed: my own
   chunks) and drop a real GLB built from the tier geometry with actual
   jharokha-screen treatment, facing EAST, ~15 m tall, at (1359.6, 1476.9), plus
   `suppress` radius 40 m in the rules so no generic box fights the GLB.
6. **Jantar Mantar is empty**: named "Ram Yantra" buildings exist as plain boxes.
   I will suppress a small site area and place 3 masonry instrument GLBs
   (Samrat Yantra gnomon ramp, Jai Prakash bowl, Misra Yantra dial) + leave the
   named buildings' monument treatment as fallback.
7. **Gates**: 6 of 9 gate sites have no monument at all (Chandpol, New, Ghat,
   Tripolia + verify Sanganeri/Ajmeri read well). I will place proper gate
   monuments: cr:1 crenellated parapets, h ~12–15 m, via overrides on the
   nearest big footprint at each gate coordinate (or new records where none
   exists — a3_props.py can append hero-style records; they'll be marked `up`
   so suppression protects them).
8. **MI Road**: currently indistinguishable from the walled city (same pink boxes,
   2–3 floors). The modern edge needs `t: commercial/office_glass`, `g:
   shopfront_v2`, 3–5 floors, gray/cream palette — a deliberate contrast band
   ~120 m wide around (466, 3013).

## 6. Rule plan summary (the deliverable)

- `pink-crown-palette`: all 24 chunks, 8-color palette + jitter 0.05 — the base
  coat for every wall.
- `core-jharokha-band` / `mid-jharokha-band` / `edge-jharokha-band`: worldRect
  bands around City Palace + the bazaar axes for >60% / ~35% / 15% jharokha density.
- `bazaar-shopfront-core` (nearRoad <= 12, p ~0.95), `bazaar-shopfront-axes`
  (p ~0.6), `sidelane-shopfronts` (p ~0.5), all with `g` + sign-band colors.
- `roofs-pink-mix` (rt + rc terracotta range), `north-gables` (rf:2, 15% in the
  north blocks), `monument-sandstone` (rt sandstone_slab on up/hx records).
- `miroad-modern`: worldRect band, t commercial/office_glass mix, f 3–5, g
  shopfront_v2, cool palette.
- `bazaar-corner-tall`: taller 4-floor rows at the chaupar intersections (worldRect
  squares at the 3 chaupars), hAdd boost.
- `hawa-site-suppress` + `jantar-site-suppress`: clear the GLB sites.
- Overrides: 9 gates (cr:1 + h), Albert Hall chhatri ring, City Palace perimeter
  wall + flag masts (via a3_props.py: wall records + tk-style thin towers as
  building records with t weathered_white hM 12).

Numbers verified in section 2 above; every rule carries `ovAbsent: true` where
re-runnable so the pass is idempotent.

## 7. Risks / open questions (documented, decided unilaterally)

- The worker emits merlons for `cr:1` only at ring <= 2 — gates at 600+ m distance
  from camera will show plain parapets. Acceptable (LOD).
- Chhatri `ch` values ride on records with role 6 or explicit `ch`; monuments
  upgraded by 06_heroes.py already have role 6. Good.
- `suppress` never deletes hx/up — the Hawa Mahal hx strip must be done by
  a3_heroes.py BEFORE the GLB lands, or the boxes co-exist with the GLB.
- SWGL day shots need `ao=0&bloom=0` per BUG-0018 — my day battery omits them;
  night shot keeps full postfx.
- Sanganeri Gate's `up` record sits 9.3 m from the landmark coordinate; the real
  gate arch geometry is thin — I will not move it (data fidelity) but will add
  cr:1 + ch polish.
