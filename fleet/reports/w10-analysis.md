# W10 ANALYSIS — Area a10 "Southeast Dense Core"

Agent: W10 | Branch: `fleet/w10` | Data date: 2026-12-10 (V0.11.1 base, clean main)

## 1. Area definition

- 21 chunks: `c14_13..c16_19` (i = 14..16, j = 13..19) — world rect
  **X ∈ [1600, 2800], Z ∈ [1200, 4000]** (1200 m × 2800 m).
- Terrain: gentle urban plain, elevation 51–73 m (mean 63.6 m), no water except
  1 minor polygon; ground rises slowly toward the SE.
- 13,607 buildings — the densest per-chunk area in the world
  (350–1318 buildings/chunk; peak `c16_14` with 1318).
- Neighbors: **a3** (Walled City) on the west edge for Z 1200–3200, **a7**
  (South Jaipur) on the west edge for Z 3200–4000, **a4/a8** north,
  **a9** east. The a3/a7 adjacency is what makes the WEST band (X 1600–1960)
  the natural "older pockets" zone (f 2–3); the slab city lives east of it.
- Landmarks (from `public/world/areas.json`): Shri Kali Mata Mandir
  (1621.1, 2471.6, c14_16), Behlol Khan Masjid (2286.2, 2023.7, c15_15),
  Gulzar Masjid (2530.7, 1870.8, c16_14), Anandpuri Park (1917.8, 3721.3,
  c14_19). Rekha Public School (3131.3, 2876.7) is in a9 — out of scope.
- Overture road names confirm the district identity: Mirza Ismail Road
  (class 1 trunk), Ramganj Bazaar (class 2 primary), Moti Doongri Road /
  Sanjay Bazaar / Ghat Darwaja Bazaar Road / Dayanand Marg (class 4),
  Dhada Market and ~1000 class-5 residential lanes (59.6 km).

## 2. Current state (measured, `--stats a10` + `a10_explore.py`)

### 2.1 Roles
**100% role 0 (residential)** — 13,607 of 13,607. There is no
commercial/civic/religious signal in the data at all. Consequences:
- No building will ever pick `commercial`/`shopfront`/`red_sandstone`
  organically (worker `pickFacade` role gates never fire).
- Market streets must be matched by **nearRoad distance**, never by role
  (same finding as the a3 example, but here it is total).

### 2.2 Floors / heights — the skyline is missing
- Floors: f2 = 6,411 (47%), f3 = 6,980 (51%), f4 = 216 (1.6%).
  **Nothing above f4 anywhere; max height 13.1 m.**
- The "modern SE 4–8 storey slabs" that define this district in real Jaipur
  simply do not exist in the seeded fallback heights (residential 6–10 m
  from SPEC §5). The height pass is the single biggest visual lever here.
- 671 buildings (4.9%) carry `rf=2` gabled roofs at 6–9 m — spread evenly;
  they read as old-quarter houses and are kept (roofline variety).

### 2.3 Effective tiles — a PINK monoculture, not merely plaster
`pink_jharokha 9,465 (70%) + pink_plain 4,142 (30%) = 100% pink.`
Root cause chain: pipeline colors residential creams (#e8dcc4 etc.) have
r > g; worker `pickFacade` treats ANY `c[0] > c[1]` as "Pink City" and picks
pink tiles. The entire SE district therefore renders as carved-pink
bazaar facades — flat wrong for modern Malviya-side apartments and the
single loudest repetition source. Forcing `t` per building bypasses this
entirely (`b.t ? tileOf(b.t) : pickFacade(...)` in chunkWorker.js).

### 2.4 Wall colors — 9 near-identical creams
16-level bucket histogram: (224,208,192) 3,062 + (208,208,176) 3,028 +
(224,192,160) 3,028 + (208,192,160) 3,026 = **89% in four cream/pink-cream
buckets**; the rest are pink tails. No mint, no sky, no ochre, no white
weathering. Roof colors: 4 buckets in equal thirds (pink plaster / gray /
sandstone / tin-ish) — acceptable base, no treatment needed beyond `rt`/`rc`
coherence.

### 2.5 Street frontage (the market layer inventory)
Buildings by distance to nearest class ≤ 6 road:
| band | count |
| --- | --- |
| < 8 m | 2,146 |
| 8–12 m | 2,457 |
| 12–20 m | 4,407 |
| 20–40 m | 4,022 |
| > 40 m | 575 |
**~4,600 buildings sit within 12 m of a drivable street** — at p 0.75 that
is ~3,450 shopfront ground floors. Road classes present: 1 (2.3 km), 2
(2.3 km), 4 (10.3 km), 5 (59.6 km), 6 (6.5 km), 7 (3.7 km, service alleys,
excluded from markets).

### 2.6 Big compounds (schools/institutional)
`c15_16` is the sparse chunk (198 buildings) with footprints up to 2,374 m²
— institutional plots. Across the area, buildings ≥ 900 m² are the natural
"civic" set: low f (3), plain facades, cool colors, no shopfronts.

### 2.7 Sacred anchor sites (all unnamed in data — nm is empty everywhere)
- **Kali Mata Mandir (1621.1, 2471.6)**: nearest footprint 11.8 m away
  (1610, 2475), 112 m², f4 — the sanctum. A 974 m² compound at 31 m; small
  21–133 m² houses ring the site at 16–36 m. West-pocket context.
- **Behlol Khan Masjid (2286.2, 2023.7)**: two candidates at 4.7 m
  (103 m²) and 6.6 m (90 m²) — masjid + minaret; a 360 m² block 13 m NW.
- **Gulzar Masjid (2530.7, 1870.8)**: densest site — 43 buildings within
  40 m, mostly 11–70 m² old-quarter cubbies; a 12 m² structure at 4.2 m and
  a 56 m² one at 13.5 m are the masjid/gate candidates.
None carry `hx`/`up`/`nm` — anchors must be upgraded by coordinate
overrides (this report + `a10_rules.json` overrides list).

### 2.8 Park zones
`zn t=0` (park) polys in c14_16 (5 pts, near Kali Mata), c16_18 (4 pts),
c16_19 (16 pts); Anandpuri Park (1917.8, 3721.3, c14_19) has a landmark
entry but NO park zone polygon — the ground there is plain urban tint.
Trees are nearly absent (103 total across 21 chunks; 14 chunks have 0).
A modest park/avenue tree pass is warranted (props budget, cap 400/chunk).

### 2.9 Rooftop tanks
46–79 per chunk (the pipeline's 55%-of-h≥6 m rule, capped at 80). Problem:
`tk` entries store the OLD building top (`k[2] = buildingTopCm`); the height
pass raises thousands of buildings, which would leave existing tanks
floating inside/above facades. The `tk` arrays MUST be rebuilt after the
rules run (a10_props.py), both to fix heights and to hit the work-order
target: **tanks on ≥ 60% of slab (f ≥ 4) roofs** (65% planned). Cap raised
to 240/chunk for this area — authorized deviation, justified below
(tanks are ring-1-only, one InstancedMesh per chunk).

## 3. Repetition-risk verdict

With 13,607 near-identical cream boxes at identical heights and 100% pink
tiles, a10 is the fleet's worst repetition case — every failure mode is
maxed: same tile (pink), same color family (4 cream buckets), same height
(2–3 floors), no street layer, no anchors. The rule set must attack all
five levers at once: forced tile cycling, per-family color palettes with
jitter ≥ 0.06, cell-banded height field (f 2–8), shopfront ground floors,
and three sacred anchors + tank-strewn slab roofs as landmarks.

## 4. Proposed bugs found during analysis

- **BUG-0028 (proposed)**: worker `pickFacade` "pink" heuristic (`c[0] > c[1]`)
  misfires for every cream-colored residential building in the world
  (creams always have r > g), so ALL non-walled-city cream districts render
  as pink_jharokha/pink_plain — the whole SE quadrant is a pink monoculture
  (see 2.3). Area agents can neutralize it by forcing `t` (this PR does);
  a proper engine fix would test the walled-city polygon, not the color.
  File: `public/workers/chunkWorker.js` (W11/W13 ownership).
- **BUG-0029 (proposed)**: `07_area_overrides.py` `pick_facade()` pink branch
  is inverted vs the worker: Python returns `pink_jharokha` at p 0.7 while
  `chunkWorker.js` returns `pink_plain` at p 0.7. Any rule using the `tile`
  matcher on pink tiles (or trusting `--stats` effective-tile counts) selects
  the wrong buildings. Mitigation used here: no `tile` matchers in a10 rules.
  File: `scripts/pipeline/07_area_overrides.py` line ~99.
- **BUG-0030 (proposed)**: `tk` tank z is stored as an absolute building-top
  cm; any rule or helper that changes `h` without rebuilding `tk` leaves
  floating/misplaced tanks (2.9). Area agents' props rebuilders must run
  after height rules; long-term the worker could resolve tank height from
  the footprint's building record at runtime.

## 5. Design decisions feeding the rule set (a10_rules.json)

ENGINE FINDING (applies to every area agent): `07_area_overrides.py` freezes
`hM`/`f`/`area_m2`/`tile` per building BEFORE the rule loop, so `minH`/`floors`
matchers only see values from EARLIER INVOCATIONS, and any rule that applies
consumes the `ovAbsent` exclusivity for the whole run. Consequence: the a10
rule set is a 4-pass architecture (see BUG-0031 proposal in w10-report.md):

- **pass 1** `a10_rules.json` — persona cascade + height cells + market +
  institutional + corners (only matchers that read frozen-safe values).
- **pass 2** `a10_rules_pass2.json` — in-cell floor bumps (+1 floor on
  p .45 of ≥60 m² buildings; needs its own pass for p-gate exclusivity).
- **pass 3** `a10_rules_pass3.json` — tall-building tile upgrades reading the
  FINAL heights (tall-glass h≥17 p .30, tall-commercial h≥11 p .30,
  mkt-slab-front h≥15, mkt-slab-glass h≥18 p .55).
- **pass 4** `a10_rules_pass4.json` — sacred-anchor overrides + suppress LAST
  (so pass-3 commercial/glass rules can never overwrite temple/masjid tiles).
- **a10_polish.py** — neighbor-aware anti-clone pass: finds any pair ≤18 m
  identical in all five SHARED_RULES §8 dimensions and nudges one channel
  ±18 (neighbor-aware choice, protected records exempt). 320 buildings
  nudged; residual = 1 pair of Kali Mata compound wall segments, identical
  BY DESIGN (a continuous temple compound wall).
- **a10_props.py** — tank rebuild (slab-first priority: 65%/45%/25% by
  f≥4/3/2, cap 240/chunk; 62.4% slab coverage) + park/avenue trees.

Rule layers in detail:
1. **Height cells** (pass 1): 120×140 m grid (200 cells). Zone bases — west
   pocket (X < 1960) f 2–3 (a3/a7 transition); S1/S3 f 4–6; S2 (X ≥ 2400,
   Z < 2000) f 6–8 — the modern core; S4 f 5–7; S5/S6 f 3–6; south edge
   (Z > 3640) f 2–4. Per-cell ±1 via integer hash, `int(base+0.5)` rounding
   (Python banker's rounding silently dropped the .5 bases — fixed in the
   generator). hSet = f×320 + 20–60 cm, capped 2600 cm (f·3.2 ≤ hM keeps
   per-floor strips legal; NO >8 floors, max 26.0 m). Small footprints <45 m²
   capped f3; narrow infill 45–60 m² capped f4 (builder-floor houses).
2. **Persona cascade** (pass 1, first): one exclusive `ovAbsent` p-cascade
   per building assigning a complete appearance package (t + rt + c palette
   jitter 0.09 + rc): mint .16, sky .09, cream .15, cream-pink .09, white .09,
   white-tin .08, ochre .07, ochre-tin .07, pink-jaipur .10, cream-rest
   catch-all .10 — zero pink_jharokha/pink_plain remain in a10.
3. **Market layer** (pass 1): nearRoad ≤ 12 m classes 1–6, maxArea 700 —
   two-stage g split (p .62 plain + p .34 v2 over all → net ~55/45,
   ~75% shopped); bazaar arteries (classes 1,2,4) warm sign-band palettes;
   c15_16 rect cool institutional palettes. Pass 3 adds tall-front
   commercial/glass. Corner accents: nearRoad ≤ 8 m, p .12, minArea 50,
   zone-capped absolute f (+0..2 over cell), never > f8.
4. **Institutional** (pass 1): footprint ≥ 900 m² → f 3 campuses,
   weathered_white .55 / commercial rest, cool creams, gravel roofs.
5. **Sacred anchors** (pass 4): Kali Mata Mandir (red_sandstone sanctum
   ch 3 + 5 crenellated pink compound walls 2.5 m + red gate wall),
   Behlol Khan Masjid (white masjid ch 1 + crenellated minaret 11.5 m),
   Gulzar Masjid (white lane masjid ch 1 + pink compound wall); keepers
   marked `up=1` + real `nm` names; suppress radii 9–14 m clean the clutter.

## 6. QA camera plan (alt = world-Y = ground + AGL; ground from heightmap)

| shot | pos | ground | AGL | t | notes |
| --- | --- | --- | --- | --- | --- |
| market street golden | 2200,2200 | 66 | 15 | 17.5 | work-order shot 1 |
| slab cluster aerial | 2600,1500 | 68 | 60 | 10 | work-order shot 2 |
| Kali Mata courtyard | 1621,2472 | 62 | 22 | 17.5 | work-order shot 3 |
| night market | 2200,2200 | 66 | 15 | 2.0 | work-order shot 4 |
| ten-street audit | 10 pts (see w10-report) | 55–70 | 15 | 17.5 | 3×3-grid + 1 |
