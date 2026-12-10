# W2 Final Report — Area a2: Jaigarh, Kanak Vrindavan & Man Sagar North

Branch `fleet/w2` (10 commits, HEAD `71220b3`). All work regenerable via
`scripts/pipeline/areas/a2_*.py` + `a2_rules.json`; no raw chunk edits;
`wa` (W11 water) verified byte-identical to baseline after every run.

## 1. What was delivered (mission order)

### Mission 1 — Analysis (`fleet/reports/w2-analysis.md`)
144 Jaigarh ring wall records + 6 hero towers chained and mapped (2.95 km);
Jaivana site located at the true DEM peak (535.7, -3937.4, abs 603.9 m —
not the work-order hint); Man Sagar's 9 north-half `wa` polygons assembled
(water plane 26.44 m rel = abs 412.47 m); Kanak valley benches mapped
(422 -> 414 m); NE village cluster mapped (~1,400 houses, all rendering
pink_jharokha due to the cream-color misfire -> BUG-0028). 4 BEFORE shots
taken + VLM-verified.

### Mission 2 — Jaigarh fort (`a2_towers.py`, `a2_jaivana.py`)
- 13 new rampart towers (every 8th ring segment, octagonal 5.1-6.7 m,
  h 8-10 m, red_sandstone, cr:1) -> 19 total on the ring.
- 4 godowns 44x13 m (red_sandstone, sandstone_slab roofs, h 4.8 m) placed
  by interior flatness scan (corner spread <= 0.81 m, 34 m keep-out from
  the plaza).
- Jaivana cannon: hero GLB (`public/world/heroes/a2_jaivana.glb`, 1,214
  tris, 4 PBR materials, 9.6 m bounding box) at the DEM peak on a chunk
  plinth; manifest entry in `heroes/a2.json` (y 217.51 = ground - 0.4).
  Verified: GLTFLoader parse, browser fetch 200, in-scene render.
- 20 streetlights along the 604 m approach road.

### Mission 3 — Kanak Vrindavan garden (`a2_garden.py`)
3 terraces (T1/T2/T3) matching the DEM benches: 20 crenellated compound
walls (pink upper, red_sandstone downhill fronts, h 1.6-2.5 m, 6 m axial
gaps), 2 axial pavilions (5x5 m, ch:2), 4 park zones, 310 trees (double
axis rows, 13 corner palm pairs, N/S + E/W perimeter rows, entrance
avenue; caps 400/chunk respected). Fixed during QA: T3's south wall
assigned to c14_2 by centroid but stripped only from c14_0/c14_1 — 7
duplicate stacks removed; zone splitting generalized; byte-idempotent.

### Mission 4 — Man Sagar north/west shore (`a2_shore.py`)
2,050 m of shoreline traced off the `wa` polygons across 5 runs:
- B: main west shore 902 m (past Jal Mahal to the south dam) — 3 stepped
  ghat lines at 4/9/15 m inland, h 200/250/300 cm, red_sandstone, cr:1,
  per-segment tone jitter.
- A1: bight north shore 693 m (x-run — the ~55:1 near-E-W shore defeats
  z-sweeps) — same 3 lines.
- A2: arm west shoulder 187 m — 1 line. T: north tip arc 167 m — 2 lines.
  L: lobe north shore 102 m — 1 line.
- 6 ceremonial stair blocks (h 280) piercing all lines every ~200 m +
  2 on the bight; lines split (5 m gaps) at each stair.
- 65 shore palms at 26 anchors (80 m spacing), land-only, clear of
  buildings/walls/trees.
- 136 w2s records total; 27 segments skipped or split around buildings
  (lakeside hamlets, the Kanak T3 terrace front); the bight-mouth
  mudflat corner (z -3100..-3092) and the x 2392..2456 ambiguous flat
  left open (documented).

### Mission 5 — NE villages rural fabric (`a2_villages.py`, rules)
1,443 houses -> mud-white walls (#e8e0d0 + jitter), 1-2 floors,
tin_rusted 40% / gravel 60% roofs (160 gabled), 7 dhaba fronts, 338
rooftop tanks (35%), 269 courtyard palms. Verified in daylight: cream
walls, two-tone roofs, rural Rajasthan read.

### Mission 6 — Rules enrichment (`a2_rules.json` via 07_area_overrides)
Pink-jitter wash over 1,744 buildings; 5 corridor shopfronts + 5
commercial-height towers; 11 lakeside hamlets; Govind Devji ch:2, Natawat
mandir ch:1; stray 17 m "Jal Mahal" POI retyped to an 8.8 m Kanak Shore
Pavilion (BUG-0029 mitigation); Regenta hotel -> commercial.

### Fleet-hazard fix (found during mission 4)
`06_heroes.py` line 321 strips ALL `hx` records on re-run — our towers,
godowns and garden walls carried `hx:1` and would have been silently
deleted by any hero pipeline re-run. All injected records now carry only
our own markers (worker never reads `hx` — verified; suppress radii
audited, none reaches our assets). Proposed as BUG-0031 for the fleet.

## 2. QA evidence

Gates (all green at HEAD):
- `npx tsc --noEmit` — exit 0
- `node --check public/workers/chunkWorker.js` — OK
- `node scripts/qa/test_worker_uvs.js` — UV QA: PASS (400/400)
- `node research/qa/areas/verify_ghats.js` — 135/136 w2s records exact
  (walls grounded at min-corner terrain - 0.4, tops = base + h, merlon
  tops = +0.95 m); 1 tolerance case (+0.54 m end-merlon overhang at a
  rotated stair/L3 junction) — positions all on-footprint, cosmetic only.
- Byte-idempotency: every `a2_*.py` re-run produces md5-identical chunks
  (strip-and-reinject + acceptance-independent palm RNG).
- `wa` arrays byte-identical to baseline across all 7 touched chunks.

Screenshots (research/qa/areas/, BEFORE = w2-before-*, AFTER = w2-after-*):
| shot | VLM read (AFTER) |
| --- | --- |
| jaigarh_wall (t=17.5, pos=1200,-3500) | wall + 8-12 regularly spaced towers (BEFORE: towerless); no clipping |
| kanak (t=10, pos=1678,-3366) | tree rows visible; terrace walls sub-pixel at 51 m AGL |
| kanak_pavilion (t=10, pos=1690,-3405) | reddish domed pavilion + long axial wall + axis trees |
| jalmahal_dawn (t=6.5, pos=1900,-2300) | palace present at waterline; SWGL dawn washout (BUG-0018 family) hides chhatri detail |
| jalmahal_dawn_causeway (t=6.5, pos=2062,-2305) | front-lit variant; palace pale-orange silhouette |
| (control, t=9 same camera) | palace blocky mass mid-water clearly present |
| village_night (t=2) | sparse well-distributed lights (BEFORE: too many lit windows) |
| village_day (t=10) | cream/mud-white walls, two-tone roofs, rural read — PASS |
| jaivana_plaza / jaivana_close (t=9/17.5) | dark cannon with wheels on stepped plinth; crenellated parapets |
| godowns (t=17.5) | long reddish arsenal blocks; terrain reads white (SWGL pale-texture washout) |
| ghats_west / ghats_close / ghats_bight | shore band + palms; sub-pixel lines at range — geometry proven by verify_ghats.js |
| ghats_housegap (t=8.5, pos=1660,-2340) | houses at waterline INTACT, no wall clipping (collision fix verified) |

Known SWGL limitations documented, not W2 data defects: dawn/backlit and
pale-terrain washout (BUG-0018 family, W14), water plane shading (W11),
tree ring-1-only rendering hiding distant palms (W13 LOD), 2-5 FPS.

## 3. Files touched (all W2-owned paths)

- `scripts/pipeline/areas/`: a2_analysis.py, a2_towers.py, a2_jaivana.py,
  a2_garden.py, a2_villages.py, a2_shore_probe.py, a2_shore.py,
  a2_rules.json, a2_common.py (shared helper)
- `public/world/heroes/`: a2.json, a2_jaivana.glb
- `public/world/chunks/`: c11_0-2, c12_0-1, c14_0-4, c15_1-2, c16_1-2
  (a2-owned chunks only; 3,421-building area)
- `fleet/reports/`: w2-analysis.md, w2-report.md
- `research/qa/areas/`: a2-*.json reports, verify_ghats.js,
  run_w2_after.sh, 4 BEFORE + 15 AFTER shots, a2-shore-probe.json

## 4. Bug proposals (numbered from BUG-0027, Bugfix.md)

- **BUG-0028 (proposed)** — data: `pickFacade` treats any wall color with
  r>g as "pink city"; all cream Overture colors misrender pink_jharokha
  (hit a2's entire residential stock). Mitigated in a2 by explicit tile
  overrides.
- **BUG-0029 (proposed)** — data: generic 17 m "Jal Mahal" POI duplicate
  at (1844,-3197). Mitigated (retyped 8.8 m shore pavilion).
- **BUG-0030 (proposed)** — engine (W13/W14): uniform 2 am window
  emissive, no seeded lit/unlit mask.
- **BUG-0031 (proposed)** — pipeline contract: `06_heroes.py` strips ALL
  `hx` records on re-run; any area agent injecting `hx:1` records loses
  them on regeneration. W2 fixed its own scripts; recommend the
  orchestrator grep all fleet branches for `hx` on injected records
  before merging, or make 06 strip only its own markers.

## 5. Risks / follow-ups

- If W11 reshapes the lake `wa` polygons, re-run `a2_shore.py` (and
  `a2_shore_probe.py`) to re-trace the shoreline; ghats depend on the
  water boundary shape.
- If `06_heroes.py` gains new suppress radii near the lake or fort,
  re-audit `a2_shore.py`/`a2_towers.py` clearance (current radii are
  300+ m from all W2 assets).
- The 1 verifier tolerance case (rotated stair/L3 junction merlon
  overhang, +0.54 m) is cosmetic; a future worker-side merlon clamp at
  footprint ends would remove the whole class.
- Garden ground ambience (lawns/beds) needs the ground sampler
  (W11/W12); chunk data provides zones + walls + trees only.
- Palms render ring 1 only — distant shore palms invisible at range
  (engine LOD rule, W13).
