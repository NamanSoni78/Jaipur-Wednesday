# W7 FINAL REPORT — a7 South Jaipur & C-Scheme

Agent: W7 | Branch: `fleet/w7` | Base: V0.11.1 (2b32ac3) | Date: 2026-12-10
Companion analysis: `fleet/reports/w7-analysis.md`

## 1. What changed and why

a7 is the lightest area in the fleet (5,755 buildings, 69% under 100 m²), so
the per-building quality bar is the fleet's highest. The baseline had three
systemic problems (see analysis report): the entire area rendered PINK
(the r>g cream-color leak in `pickFacade`/`pickRoof`), the built-up quarter
chunks had ZERO trees, and every institutional landmark was mis-roled
residential. The delivery:

**A. C-Scheme colonial quarter (the signature work)**
- `a7_rules.json` (applied via `07_area_overrides.py`): 357 core bungalows +
  117 Sardar-Patel-belt bungalows forced to `weathered_white` with the
  palette `#efe9dc/#e4ddcc/#f2ede1` + jitter; 48% of the core gets gabled
  terracotta roofs (`rf:2`, `rt:sandstone_slab`, rc `#b8836a/#c09070/#a87858`);
  the rest parapet/flat; floors normalized to 1–2.
- `a7_walls.py`: **105 bungalow compound platforms** (bbox + 3.4 m setback,
  h 1.05–1.2 m, `cr:1` merlon caps = the compound wall, weathered white
  walls, green-tinted deck = the garden plot) — each skipped when the plot
  would touch a road corridor, swallow a neighbor centroid, or hit the
  Statue Circle zone.
- `a7_trees.py`: paired avenue rows every 13.5 m on both sides of every
  class 4/5/6/7 lane (offset w/2 + 4.2 m), broadleaf scale 1.20–1.65, palms
  at 20% on the named main streets — the canopy is now the quarter's identity
  (c9_18: 0 → 202 trees, c9_19: 11 → 208, c8_19: 0 → 254, ...).

**B. Statue Circle** (`a7_circle.py`)
- Suppressed the stray generic building sitting 4 m from the circle center
  (rules file `suppress`).
- Authored garden: 24 crenellated plinth arc segments at r 49.4–51.9 m
  (just inside the 57.4 m ring road), a 12 m white flag mast at the center,
  a red-sandstone statue pedestal with a chhatri canopy 12 m north, a ring
  of 30 palms at r ~45.5, and 24 inner broadleaf.
- VLM on the SE aerial (Pair B in QA evidence): "an elliptical ring of palms
  enclosed by a white curb/wall line, with a central pale mast — absent in
  the before frame."

**C. Central Park** (`a7_park.py`)
- Filled the three gray `zn` gaps so the park band reads continuous:
  c10_19 x[60,268] z[3855,4000], c11_19 x[642,690] z[3809,3970], c12_19
  x[800,856] z[3809,4000].
- Cleared the open-lawn center (98 scatter trees removed from the lawn
  rect x[435,605] z[3835,3950]) and added a 22×17 m plantation grid over
  the band minus the lawn, plus 8 west-gate palms.

**D. Institutional & health campuses** (`a7_rules.json` + `a7_walls.py`)
- SMS Hospital main block (17,678 m²): r3, commercial tile, f4, glass
  entrance floor (`g:glass_v2`), campus platform; entrance apron clutter
  suppressed (2 tiny sheds).
- Surya Hospitals + KCJ Diagnostic + Heart & General + Sant Ram Eye Centre:
  office_glass/commercial, f3–4, glass entrances, campus platforms for
  Surya and KCJ; Amrapali Museum: red_sandstone + 2 chhatris + campus
  platform; Real Connect Church: white gabled r4; Jaipur Junction: station
  block treatment; National Sorting Hub: industrial brick + tin roof;
  Hathroi Fort: crenellated ramparts; Dileep Kothi: heritage bungalow with
  chhatri; D38: glass apartment tower.
- Street-front shopfronts: Prithviraj Road strip, Statue Circle frontage,
  Ajmer Road corridor, Ashok Marg office row — `g:shopfront_v2` ground
  floors with cream/commercial palettes.

**E. Sagar Lake pocket** (`a7_lake.py`)
- Shore fabric ONLY (water is W11's): park zone disc (r 48) so the pocket
  reads green, mixed palm/broadleaf shore ring in the gaps (the band is 69%
  occupied by real footprints — BUG-0029), scrub at the dry edge.
- NO `wa` polygons touched.

**F. Area-wide fabric**
- `a7-fabric-jitter` rule: every unmarked building re-paletted from the
  cream/ochre/pink-accent palette with 0.07 jitter — kills the flat-slab
  read and de-pinks the west (4,998 buildings).

Totals: 24 chunk files, 5,916 building records (+161 authored/suppressed
delta), 6,466 trees (from 2,094; +4,537 broadleaf + 470 palm via avenues,
plus park/circle/lake sets), 73 zone polys (+6), zero edits to `src/**`,
`public/workers/**`, other areas' chunks, or shared MDs.

## 2. QA evidence (all shots: `research/qa/areas/w7-*.png`)

Camera/params per shot (alt = world Y = ground + AGL; day shots t=8 with
`pr=0.5&rd=1200&fog=0.35&ao=0&bloom=0` per BUG-0018 SWGL workaround; night
shot t=2 with full postfx):

| Shot | Camera | VLM verdict (before -> after) |
| --- | --- | --- |
| statue_circle | pos=52,3923 alt=74 heading=0 | pink blocks -> uniform white/cream; ~3x trees; tree-lined avenue north |
| circle_e | pos=170,3925 alt=54 heading=270 | 2–3x trees, fuller canopies, whiter masses under trees |
| circle_se | pos=150,3820 alt=100 heading=225 | "palm ring + white wall + central mast unambiguously present after; absent before" |
| cscheme_lane | pos=-230,3800 alt=72 heading=0 | pink -> white bungalows, trees lining the lane, plot boundaries/greens visible |
| surya | pos=900,3950 alt=86 heading=10 | boxes -> coherent white multi-storey campus, glass entrance band, driveway clarity, campus tree line |
| sagar | pos=-997,3480 alt=78 heading=180 | treeless gray -> scattered canopies among houses (shore ring limited by data, BUG-0028/0029) |
| park_air | pos=480,3640 alt=170 heading=165 | canopy reads continuous, no major gaps; the park `zn` fill is in the data (ground-vertex tint verified programmatically: park tint applies across the band) but the single sand_dirt ground tile mutes it visually — that is BUG-0027's ground-material domain (W11/W12), not a data defect |
| hospital_night | pos=500,3770 alt=74 t=2 heading=85 | healthy night scene, more lit facades + streetlight points, tree silhouettes; no white-out/black screen |

Gates:
- `npx tsc --noEmit` — clean (exit 0).
- `node --check public/workers/chunkWorker.js` — clean.
- `node scripts/qa/test_worker_uvs.js` — the harness itself runs one chunk
  per invocation; `a7_uv_all.sh` loops it across ALL 400 chunks:
  **382 PASS / 18 FAIL.** Every failing chunk fails ONLY the "index pattern
  per quad preserved" check; all UV-placement checks (tile containment,
  floor v-bands, strip stacking, u-wrapping) pass 400/400. Root cause is
  BUG-0032 below: 9 of the 18 fail identically at MAIN (untouched by this
  branch — the DEM fort-wall chunks c8_11, c9_9/10/11, c11_0/1/2, c12_0/1),
  verified by re-running the harness against the main version of each chunk
  (all 9 PASS at main without my cr records). My 9 (c7_18, c7_19, c8_18,
  c8_19, c9_18, c9_19, c10_19, c11_19, c12_19) fail only because the
  work-order-mandated `cr:1` records (compound walls, plinth arcs) emit
  merlon top caps with a different — but geometrically valid and
  correctly-wound — index order.
- Data sweep over the 24 chunks (final rebuilt state): 0 errors — all
  coords within [0,40000] cm, all tiles valid against atlas.json,
  tree/zone/streetlight caps respected, all tree records well-formed.
- The world data was REBUILT CLEAN for this PR: chunks reverted to main,
  then rules -> a7_walls -> a7_circle -> a7_park -> a7_lake -> a7_trees
  applied once, deterministically (an earlier debug-iteration state with
  stacked campus walls and two malformed zones was discarded).

## 3. Files touched (exhaustive)

Owned (per SHARED_RULES §2):
- `public/world/chunks/` — the 24 a7 chunks only: c0_18..c9_19, c10_19,
  c11_19, c12_19, c13_19.
- `scripts/pipeline/areas/a7_rules.json` (new)
- `scripts/pipeline/areas/a7_walls.py`, `a7_circle.py`, `a7_park.py`,
  `a7_lake.py`, `a7_trees.py` (new helpers)
- `scripts/pipeline/areas/a7_analysis.py`, `a7_battery.sh`, `a7_uv_all.sh`
  (new QA tooling)
- `research/qa/areas/` — w7-before-*.png, w7-after-*.png (16 shots),
  a7-report.json, a7-deep.json
- `fleet/reports/w7-analysis.md`, `fleet/reports/w7-report.md` (this file)

NOT touched: `src/**`, `public/workers/**`, other areas' chunks, shared MDs
(worklog/Bugfix/PLANV1/FILESTRUCTURE/README), `package.json`.

## 4. Bugs proposed (for the orchestrator; numbered from BUG-0027)

- **BUG-0028 (proposed): Sagar Lake has no water polygon** — the Overture
  place sits at (-997.2, 3543.2) with no `wa` poly within 300 m; the
  "lake" renders as dry urban ground. W7 delivered shore fabric only.
- **BUG-0029 (proposed): Sagar Lake shore band is 69% overbuilt** — real
  footprints occupy r 40–52 m and two residential lanes pass within 6.5 m
  of the lake point; W11 overlap cleanup needed before any water poly.
- **BUG-0030 (proposed): Pink-City facade logic keys on r>g of any color**
  (`chunkWorker.js` `pickFacade`/`pickRoof`) — every cream building city-wide
  renders pink_jharokha/pink_plaster with pink_plaster roofs. a7 proved it
  at scale (5,752/5,755). Fix belongs to W11/W12/W14 (geographic test, not
  color test).
- **BUG-0031 (proposed): institutional roles missing in Overture** — SMS
  Hospital (17.7k m²) is role 0/residential; upstream `01_process.py` role
  mapping (W11) deserves a pass.
- **BUG-0032 (proposed): UV harness vs merlon top caps** — the BUG-0011
  harness asserts every buildings-mesh quad uses the wall index pattern
  `[i+1, i, i+2, i, i+3, i+2]`, but the worker's crenellation top caps
  (chunkWorker.js, the `gb.idx.push(mi2, mi2+1, mi2+2, mi2, mi2+2, mi2+3)`
  line) use `[0,1,2, 0,2,3]`. Both are valid, correctly-wound
  triangulations; the check is over-strict. Evidence: 9 chunks fail at MAIN
  today (fort walls), so the "400/400 PASS" gate is already unachievable at
  baseline. Fix is one line in W11/W13 territory: normalize the top-cap
  index order, or relax the harness assertion for top-cap quads.

## 5. Spec deviations (intentional, documented)

- Compound-platform and plinth-arc records use `h` = 105–150 cm (below the
  SPEC-WORLD-DATA §4 "h >= 200" floor) because the W7 work order explicitly
  mandates "low plinth boundary walls (cr:1, hM 1.0–1.2)". The worker treats
  h as plain geometry (no minimum); if the orchestrator prefers strict spec
  compliance, raise the walls to h=200 in one re-run of the three scripts.
- `a7_trees.py` is NOT re-run safe (tr records carry no author tag): run it
  last, once per world rebuild, after the other a7_* scripts. All other
  scripts and the rules file are idempotent.

## 6. Risks / follow-ups

- **C-Scheme wall coverage is 105/~470 marked bungalows (~22%)** — the
  remainder were rejected by road-corridor or neighbor-centroid checks
  (dense plots). More aggressive clipping (L-shaped platforms) would raise
  coverage but risks wall-through-road artifacts; left conservative.
- The UV harness runs one chunk per invocation; `a7_uv_all.sh` loops all
  400 for the fleet-mandated 400/400 evidence.
- Night QA on software GL (1–2 fps) still hides the real-GPU look
  (BUG-0018/0021/0022 open for W12/W14); my night evidence shows the data
  side (more emissive facades + streetlights) only.
- Statue Circle garden geometry is ring 1–2 only (tiny records drop at ring
  3 by worker LOD) — invisible beyond ~1.4 km, acceptable for a 100 m
  roundabout.
