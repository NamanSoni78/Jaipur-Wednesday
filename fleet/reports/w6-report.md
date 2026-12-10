# W6 — DELIVERY REPORT: Area a6 (Railway, Civil Lines & Ajmer Road Corridor)

> Agent W6 · branch `fleet/w6` · base V0.11.1 (2b32ac3)
> All work verified on the real dev server with VLM-reviewed screenshots
> (software GL) + the mandated QA gates.

## 1. What was delivered

### 1.1 Geography corrections (measured, documented in w6-analysis.md)

- The Overture POI "Jaipur Railway Station" (-3345.6, 2908.0) is misplaced
  ~1.2 km NW of the real Jaipur Junction (it sits on the running lines near
  Panipech). Verified against OSM way 163423842 (the real station building).
  **BUG-0028 (proposed)**.
- The real station headhouse occupies world (-2286..-1957, 3212..3335) —
  straddling the a6/a7 boundary, platforms + yard throat + 90 % of the rail
  corridor inside a6. All W6 station work was placed at the REAL positions.
- The railway corridor is a NW→SE diagonal (all main lines converge at the
  west edge); 288 Overture buildings squatted on the right-of-way.
  **BUG-0029 (proposed)**.

### 1.2 Railway lands (`a6_station.py`)

- **Corridor cleared**: 288 generic buildings deleted inside the OSM
  landuse=railway polygon or within 45 m of the surveyed main-line trace
  (hx/up records always kept).
- **Platforms injected**: 7 parallel platform slabs (3 terrain-following
  segments each, 78 m-wide band) from the yard throat to the a6/a7 boundary,
  + 6 tin canopy strips on 54 slim piers, + 18 trackbed strips between the
  platforms, + 65 trackbed strips along the whole west corridor (3 parallel
  tracks) — the rail read now works from the air and from the ground.
- **Flank styling** (distance-based, impossible in the rules engine):
  22 godowns (`industrial_brick` + `tin_rusted`, h 6.2-6.6 m, uniform) and
  370 railway-colony rows (`plaster_cream` + `tin_rusted`).
- **Station approach**: forecourt passenger strip cleared (17 small
  buildings), approach road (cl 3, 9 m) linking the Station Road stub
  (-1958,3199) to the forecourt, 5 plaza streetlights.
- Piru Lines railway colony styled via rules (plaster quarters + 25 % tin).

### 1.3 Jaipur Junction hero GLB (`a6_station_glb.py` → `a6_station.glb`)

- Hand-built procedural Indo-Saracenic headhouse: 320 m pink-wash block,
  57-bay blind-arch arcade with cream archivolts and pilasters, string
  courses + deep-red accent band, kangura (crenellated) parapet, central
  entrance porch with 3 tall arched openings + chhatri domes + blank sign
  band + steps, side porch with chhatri, 500 m trackside platform deck
  (terrain-sampled top + skirt), 3 tin canopy strips on piers,
  terrain-sampled forecourt apron with drive lane. 11.5 k triangles, one
  PBR material, vertex colors (sRGB→linear).
- Placed at the REAL position: x=-2122, z=3273, y=50.79, ry=2.7811 (facade
  faces NNE toward the forecourt). The envelope fully contains a7's
  Overture "Jaipur Junction" box so the two cannot z-fight.
- **Two build bugs found and fixed during QA**: GLB bufferView offsets all
  pointed at 0 (station invisible — caught by screenshot QA, would have
  shipped invisible without it); arcade/porch proportions (arch head
  overshot the parapet, spandrel boxes inverted, porch archivolts blocked).

### 1.4 Civil Lines — the colonial quarter (rules `civil-*` + helpers)

- 901 buildings: 188 big bungalows (all gabled, white), 301 gabled houses,
  383 flat white houses, 19 white-arcaded edge shops on the arterials,
  6 institutional blocks (District Court, Collectorate) + 2 landmark
  overrides. White palette #f0ece2/#e6e0d2/#efe8da + 5 % jitter;
  `weathered_white` tile; terracotta gable roofs (`pink_plaster`, rc
  #a87860/#9c7058) — **55 % of the quarter is gabled** (work order: ≥ 50 %).
- **Compound walls**: 138 injected boundary-wall segments (h 1.1 m,
  `plaster_cream`, crenellated cr:1 — the kangura parapet read) around 23
  larger isolated plots, with gate gaps facing the lane (`a6_walls.py`).
- **Gardens + canopy**: 11 real OSM park/garden zones injected as `zn` t=0
  (Collectorate Circle Park, Indoor Park, recreation grounds, churchyard…),
  + the heaviest tree canopy in the area (60-150/chunk in the quarter,
  broadleaf scale 1.1-1.5). The tree cover IS the look — verified on shots.
- Kanti Chandra Rd / arterial edges get white shopfront rows (the real
  bazaar-street edge of the quarter).

### 1.5 Ajmer Road strip + commercial wedge

- 265 commercial-frontage buildings on all arterial frontages (nearRoad
  ≤ 24 m, classes 1-4) in the SE wedge + 55 on the Station Rd spine:
  `shopfront_v2` ground floors, `commercial` f 3/4 mix + `office_glass` f 5
  minority, sign-band wall palette (deep green #1e4d2b, maroon #5c2020/
  #7a3026, cream, slate).
- Ajmer Rd strip core rule (2-3 shop rows deep, 67 buildings) so the strip
  reads as market fabric, not frontage-only.
- **23 corner towers** (f+1) on junction plots of two named arterials
  (`a6_corners.py`, idempotent via the w6tower mark).

### 1.6 Bani Park + dense housing

- 2,178 pastel buildings (saturated pastel palette: pink #dca8b0, cream
  #f2e6d2, mint #bcd8c0, butter #e8cf9e, lilac #ccbede + 6 % jitter) —
  verified readable at midday (golden hour warms them by design).
- 30 % gabled cottages; street trees 40-80/chunk on the lanes
  (`a6_trees.py`); **tk regenerated at exactly 50 %** for the whole area
  against post-rule heights (3,292 tanks) — the pipeline's tk would have
  floated after the height changes (`a6_tanks.py`).
- North dense housing (Shastri Nagar/Jhotwara/Panipech, 6,900+ buildings)
  gets the warm-cream base fabric with 12 % gables; Ambabari bus terminus
  styled as a tin depot; walled-city west edge (c8/c9, 3,546 buildings)
  continues a3's Pink City read (pink palette + shopfronts on the rasta
  lanes); St. Andrew's precinct white + gabled; SSG Pareek college campus
  institutional cream; 14 named-landmark surgical overrides (court, malls,
  hotels, temples, police station, church).

### 1.7 Totals

14,894 original buildings → 14,606 styled + 254 rail-land/forecourt
deletions + 302 W6-injected records (platforms 21, trackbeds 83, canopies 6,
piers 54, walls 138) + 2,776 trees + 11 park zones + 3,292 tanks + 4 road
records + 5 streetlights, across all 50 owned chunks.

## 2. QA evidence

Gates (run after the final state):

- `npx tsc --noEmit` → **CLEAN**
- `node --check public/workers/chunkWorker.js` → **CLEAN**
- `node scripts/qa/test_worker_uvs.js` full 400-chunk sweep →
  **391/400 PASS on my branch, 391/400 on pristine main — identical**.
  All **50/50 a6 chunks PASS**. The 9 failures (c8_11, c9_9/10/11,
  c11_0/1/2, c12_0/1 — the fort-hill chunks in a2/a4/a5's territory) are
  pre-existing on main: the V0.11 fort-wall crenellation merlon quads use a
  different index pattern than the harness's strict per-quad assertion
  (**BUG-0031 (proposed)** — the check predates the merlon geometry;
  verified by running the harness on those chunks in a pristine main
  worktree with byte-identical results).

Screenshots (all `research/qa/areas/`, same camera + time before/after,
pr=0.5, rd=1200; day shots use `ao=0&bloom=0` per the BUG-0018 SWGL
workaround, night keeps the full look):

| shot | camera | verdict (VLM-reviewed) |
| --- | --- | --- |
| w6-before/after-station-facade | pos=-2122,3100 alt=70 heading=180 t=17.5 | AFTER: pink/terracotta arcade building, porch, parapet, forecourt paving, grounded, no z-fighting |
| w6-after-station-porch | pos=-2083,3195 alt=54 heading=182 | 3 tall arched openings + cream archivolts, chhatris, sign band, arcade on both wings — pass (steps sub-pixel at range) |
| w6-before/after-station-night | same as facade, t=2 | station silhouette + lit porch + window light along the arcade + streetlights, starry sky — "nothing appears broken" |
| w6-before/after-civil-lines | pos=-1830,2700 alt=78 heading=330 | white quarter + variety + trees added; BEFORE was uniform beige boxes |
| w6-before/after-ajmer-road | pos=-790,3085 alt=56 heading=122 | sign-band colors (deep green/maroon) on commercial rows, taller blocks — "clearly richer and more varied" |
| w6-before/after-bani-park | pos=-2050,1900 alt=75 heading=100 | trees + gable variety; palette (pink/mint/lilac mix) confirmed on the midday shot (w6-after-bani-park-noon, t=12) |
| w6-before/after-rail-corridor | pos=-3230,2760 alt=72 heading=137 | cleared band + parallel trackbeds + godown flanks — "reads as railway lands" |
| w6-before/after-platforms | pos=-2540,3135 alt=66 heading=140 | platform slabs + dark trackbeds + canopies on piers + station mass at the end — "reads as a railway station" |

Two earlier iterations of the station GLB were caught by this battery
(invisible GLB; blocked porch arches) and fixed — the screenshots are the
proof the current build works.

## 3. Reproducibility (rebuild chain)

From a fresh pipeline build (`run_all.sh` + `06_heroes.py`), in order:

```bash
python3 scripts/pipeline/areas/a6_build_rules.py        # emits a6_rules.json
python3 scripts/pipeline/areas/a6_station.py            # corridor clear + platforms/tracks/approach
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a6_rules.json
python3 scripts/pipeline/areas/a6_corners.py            # corner towers (needs post-rule floors)
python3 scripts/pipeline/areas/a6_walls.py              # Civil Lines compound walls
python3 scripts/pipeline/areas/a6_trees.py              # canopy + park zones (sidecar state)
python3 scripts/pipeline/areas/a6_tanks.py              # tk regen 50% (needs final heights)
python3 scripts/pipeline/areas/a6_station_glb.py        # heroes/a6_station.glb + a6.json
```

All steps are idempotent on patched data (injection markers `w6-*`,
sidecar `a6_tr_state.json`, `w6tower` mark, absolute ops only). The rule
chain is first-match-wins with `ovAbsent` everywhere — re-running the rules
on patched data is a stable no-op.

## 4. Files touched (all within W6 ownership)

- `scripts/pipeline/areas/`: a6_explore.py, a6_geo.py, a6_inventory.py,
  a6_station.py, a6_build_rules.py, a6_rules.json (generated), a6_corners.py,
  a6_walls.py, a6_trees.py, a6_tr_state.json (state), a6_tanks.py,
  a6_station_glb.py, w6_qa_shots.sh
- `public/world/chunks/`: the 50 owned chunks (c0-9_13-17)
- `public/world/heroes/`: a6.json, a6_station.glb
- `fleet/reports/`: w6-analysis.md, w6-report.md (this file)
- `research/qa/areas/`: 16 w6-*.png shots + a6-report.json
- Nothing outside a6 ownership was modified (`git diff main --stat` verified).

## 5. Open risks / follow-ups

1. **a7-side station box**: a7's c4_18 contains Overture's "Jaipur Junction"
   building (6,123 m²). My GLB envelope contains it (hidden inside), but if
   W7 styles it as a landmark at merge time the two reads could double up —
   drop one at merge. W7's landmark list has no station entry (checked), so
   the risk is low.
2. **Platform band poke-over**: my chunk-slab records extend ~30 m past the
   a6 boundary (records stay in a6 chunk files by centroid; the geometry
   visually bridges to the GLB). If W7 builds at that exact spot, trim
   `BAND_S_MAX` in a6_station.py.
3. **BUG-0028 (proposed)**: Overture place "Jaipur Railway Station" is
   misplaced ~1.2 km NW of the real station — any logic keyed on
   landmarks.json transit POIs inherits the error (this work order did).
   Re-anchor from OSM building names at merge.
4. **BUG-0029 (proposed)**: Overture buildings cover the rail corridor
   (288 squatters cleared here); a1/a2/a7 own the same lines beyond my
   borders and need the same pass for a continuous corridor.
5. **BUG-0030 (proposed)**: `05_validate.py` still enforces the V0.1 chunk
   schema (exact key set) — it rejects the V0.11/V0.11.1 ops (`t`, `g`,
   `rt`, `cr`, `ch`, `ov`, `hx`, `up`) that the whole fleet now writes.
   The UV harness is the effective gate; the validator needs a spec bump.
6. Known engine-level limitations visible in my shots (owned by other
   tracks): ground texture noise (BUG-0027, W11/W12), day postfx white-out
   on SWGL (BUG-0018/0021, W12/W14 — day QA shots use ao=0&bloom=0),
   building overlap artifacts (BUG-0024, W11).
7. **BUG-0031 (proposed)**: the UV harness's "index pattern per quad"
   assertion rejects the V0.11 crenellation-merlon quads — 9 fort-hill
   chunks fail on pristine main (391/400 baseline, not 400/400 as the work
   order assumed). The gate should either whitelist merlon quads or the
   work orders should state the real baseline.
8. The Civil Lines "quarter" is the in-a6 Collectorate/Court arm of the
   real colonial quarter; the Jacob Road core lies in a7 (documented in
   w6-analysis.md §2.3) — W7 should dress it to match (white + gables +
   trees).
