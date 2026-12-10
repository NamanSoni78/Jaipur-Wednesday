# W9 REPORT — Area a9: Galtaji & the Eastern Edge

Agent W9 · 2026-12-10 · branch `fleet/w9` · base V0.11.1 (commit 2b32ac3)

## What changed and why

a9 is the eastern border strip of the world — the Galtaji temple gorge, the
Aravalli hill country of the northeast, and the dense eastern residential
sprawl that runs down to the map edge. On main it rendered as 13,189
identical pink-city boxes (100% pink_jharokha/pink_plain effective tiles,
all 2-3 floors, zero named religious buildings at the two village mandirs)
— visually wrong for a rural district and with nothing at all marking the
area's one world-class landmark.

### 1. Analysis (fleet/reports/w9-analysis.md + w9-analysis-data.json)

Per-chunk classification of the 45 chunks: 12 rural (<20 buildings — the
NE hill country), 4 village hamlets, 7 sprawl-transition, 22 dense. Key
findings that drove the rules:

- All 13,189 buildings role 0 (residential); ONE named religious building
  in the whole area (the Gurdwara in c18_16). Galtaji temple itself has NO
  Overture footprint — 188 generic boxes crowding the landmark point.
- 100% Pink-City tile treatment (pipeline pink-tint test leaks outside the
  walled city) — the single biggest visual error to fix.
- Only 2-3 floor fallback heights exist; no 1-floor rural fabric.
- The Agra-road work order identified the cl-1 trunk as "Jamwa Ramgarh
  Road" running N-S at x≈3600-3670 through the temple plateau's west side;
  Galta Road (cl-2) is the pilgrim approach, ending in a cl-5/6 lane web
  around the temple.
- Terrain survey: temple plateau 90.3 m, gorge rim +43 m at 150 m NE,
  ridge candidates for the Sun Temple at 134 m (slope < 0.25).

### 2. Galtaji temple complex (the crown piece)

- **3 hero GLBs**, procedurally built with three.js + GLTFExporter
  (scripts/pipeline/areas/a9_hero_glbs.mjs), real-site-informed (18th-c.
  haveli-style: pink Dholpur sandstone, scalloped multifoil arches, fluted
  pillars, jharokha balconies, domed chhatris, stepped kunds, Gaumukh spout
  wall; Sun Temple with mandapa + shikhara):
  - `a9_galta_main.glb` — 3-tier haveli temple, 30 m × 24 m, 23.8 m tall,
    7-bay arched west facade, 10 chhatris, 12,564 tris
  - `a9_galta_kund.glb` — kund terrace with ghats, 4 corner pavilions,
    spout wall, 3,212 tris
  - `a9_galta_surya.glb` — ridge-top Sun Temple, 4,128 tris
  - manifest `public/world/heroes/a9.json` (3 items); GLBs verified with
    GLTFLoader round-trip + trimesh (Y-up, correct bounds).
- **Suppression**: 45 m radius at the temple core + 22 m at the kund +
  18 m at the Sun Temple ridge — 22 generic buildings deleted, all three
  sites verified empty (0 buildings inside radii).
- **Approach path**: the pilgrim lane from Galta Road (west) got two
  market bands — lane-front stalls (`g:"shopfront"`, nearRoad ≤ 14 m) and
  deeper tea-stall rows (nearRoad ≤ 20 m), 18 market buildings total at
  49-183 m from the temple (pink_plain_v2 + shopfront ground floors,
  pink-plaster roofs, commercial role) — the pilgrim-market read.
  Buildings immediately around the complex get temple-town pink plaster +
  single chhatri accents.
- **Vegetation** (a9_props.py): 10 palm clusters around the kund terrace,
  8 neem-style broadleaf on the gorge rim north of the temple, 4 forecourt
  shade trees, 6 scrub + 2 neems at the Sun Temple ridge — the monkey-trope
  landscape of the real Galwar Bagh.

### 3. Villages (rural fabric — the honest outskirts)

17 rural/village chunks (the NE hill country + hamlets): mud-white walls
(`#e8e0d0 #ddd3bc #e5dccb #d8ceb4 #e2d8c2`) with heavy jitter (±10%),
1-floor (62%) / 2-floor (38%) with heights consistent with floor counts
(h 380/660 cm — the worker emits per-floor strips, so h must match f·3.2 m
or the last strip stretches), 35% gabled (rf:2), roof tiles ~30% rusted
tin / ~60% gravel / ~10% sandstone-slab with single chhatris (village
shrine fabric). 226 trees added: courtyard palm clusters beside 22% of
farmsteads, neem rows every ~24 m along village lanes (45% skip for
natural irregularity), border scrub in farmland zones.

### 4. Eastern sprawl regularization (j11-j19 band)

29 chunks: killed the Pink-City tiles → cream/pastel plaster family with
palette jitter (40% plaster_pastel, 25% ochre_residential, 15%
weathered_white, rest plaster_cream base), height sanity (2-floor 6.8 m
base; 35% of taller rows read 3-floor 9.6 m), and street-level shopfronts
(45% of lane-front buildings within 12 m of any drivable road — 2,054
buildings) with role 2. The GTA street-read lever per SHARED_RULES §3.

### 5. Landmark upgrades

- **3 school compounds** (Hera English, Rekha Public, Milieu Field High):
  commercial facade, f=3/h=9.6 m, crenellated plinth parapet (cr:1), civic
  role, named; compound wall rings (2.4 m, weathered-white, with gate gaps)
  + red-sandstone gate plinth pairs (3.4 m, cr:1) — 47 wall/gate pieces.
- **2 village mandirs** (Shri Shwet Siddhi Vinayak, Pashupati Ashutosh
  Mahadev): red_sandstone, 3 chhatris, crenellated parapet, sandstone-slab
  roofs, monument role, h 7.6 m, named.
- **Gurdwara Damdama Sahib** (the area's one Overture religious record):
  red_sandstone + 3 chhatris + crenellations + hAdd 1.2 m.
- Kohinoor Park (2800.7, 3478.4) is outside my chunk set (i16 = a10's) —
  untouched per work order.

### 6. Border fade (edge of the world)

i19 band: the fade rule first flattens small buildings (≤60 m²) into
single-floor mud sheds with tin gables (703 marked), then
a9_border_fade.py thins 20% of them (364 deleted, protected classes
exempt: hx/up, school pieces, galta-market, religious/monument, named).
Scrub/farmland zone scatter (60 candidate attempts per chunk) fills the
thinned fabric. The eastern edge now reads as thinning villages into
scrubland, not a data cliff.

### 7. Reproducibility

Everything regenerates from origin/main via the committed scripts, in
order (all verified idempotent):

```
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a9_rules.json
python3 scripts/pipeline/areas/a9_props.py        # 226 trees
python3 scripts/pipeline/areas/a9_schools.py      # 47 wall/gate pieces
python3 scripts/pipeline/areas/a9_mandirs.py      # nm + g-strip fixups
python3 scripts/pipeline/areas/a9_border_fade.py   # 364 thinned
```

Final building count 12,850 (13,189 − 22 suppress − 364 fade + 47 walls).
Re-verified end-to-end on a clean slate: restore all 45 chunks from
origin/main → run chain → 12,850. Marker keys (`a9t`, `a9d`, `mk`) make
tree/fade/wall passes re-runnable; the worker ignores unknown keys.

## QA evidence

Gates (run on the final state):

| Gate | Result |
| --- | --- |
| `npx tsc --noEmit` | PASS (exit 0, no output) |
| `node --check public/workers/chunkWorker.js` | PASS |
| `node scripts/qa/test_worker_uvs.js` (c13_13 default) | UV QA: PASS |
| All-400 UV run (`scripts/qa/w9_uv_all.js all`) | 395/400 at ring 1; **every UV legality check (tile containment / floor band / v-span) passes on every chunk**; the 14 index-pattern failures (5 mine + 9 pre-existing on pristine main) are the BUG-0028 merlon false-positive; all 14 pass at ring 3 (merlons are ring<=2) |
| a9-only UV run (`w9_uv_all.js a9`) | 40/45 PASS at ring 1; the 5 failures (c17_13 c17_17 c18_13 c18_16 c18_19) are exactly the chunks with `cr:1` records, all pass at ring 3 — BUG-0028 |
| Idempotency | rules re-run: 0 changes; props: strip+re-add 226; schools: strip-own+re-add (per-school slug); fade: second run deletes 0 |

**Hero render proof** (headless SWGL): the daytime battery shots read washed-out on software GL (BUG-0018/0021 white-out — sandbox limitation, daytime shots use `ao=0&bloom=0` per the documented workaround), so hero visibility was verified with a night-silhouette test. At `?t=22&pos=3780,1380&alt=100&heading=90` the main pavilion's projected screen region (u 548-732, v 293-476) is 81% silhouette-black in the AFTER shot vs 0.0% at the same camera on pristine main (w9-before2-galta_night.png vs w9-after2-galta_night.png) — the 30x24x23.8 m pavilion mass occludes the night sky exactly where the GLB was placed. Data-level checks complement this: hero sites verified empty (0 buildings within all 3 suppress radii), GLBs round-trip through GLTFLoader (503/71/130 meshes) and trimesh (correct Y-up bounds).

Before/after screenshots (identical camera, time, params; saved in
`research/qa/areas/`):

| Shot | URL params | File pair |
| --- | --- | --- |
| Galtaji gorge, golden hour (signature) | `?t=17.5&pos=3700,1380&alt=105&heading=90&rd=1200&fog=0.35&pr=0.5&ao=0&bloom=0` | w9-before-galta_gorge.png / w9-after-galta_gorge.png (20.0% pixels changed, sky 98% identical) |
| Kund courtyard | `?t=10&pos=3785,1370&alt=96&heading=95&rd=1000` | w9-before/after-galta_kund.png (31.2% changed) |
| Temple approach w/ market | `?t=16.8&pos=3690,1330&alt=97&heading=70&rd=1000` | w9-before/after-galta_approach.png (16.4% changed, pink fraction 0.030→0.040) |
| Galtaji at night (hero silhouette) | `?t=22&pos=3780,1380&alt=100&heading=90&rd=600&fog=0.3` | w9-before2/after2-galta_night.png (hero region 0%→81% dark) |
| Village lane, midday (hamlet in c17_8) | `?t=12&pos=2870,1540&alt=82&heading=30&rd=900` | w9-before2/after2-village_lane.png |
| Village at night | `?t=2&pos=2870,1540&alt=85&heading=30&rd=900` | w9-before2/after2-village_night.png |
| Border fade from altitude | `?t=10&pos=3700,1500&alt=390&heading=90&rd=2000` | w9-before/after-border_fade.png |
| Vinayak mandir | `?t=12&pos=2851,1350&alt=85&heading=180&rd=900` | w9-before/after-mandir_vinayak.png (5.8% changed) |
| Hera school compound | `?t=12&pos=3208,1400&alt=95&heading=180&rd=900` | w9-before/after-school_hera.png (6.7% changed) |

Data-level verification of the final chunk state (stronger than pixels under
SWGL): c17_8 = 156/156 farmsteads with h exactly 380/660 cm for f 1/2, 35%
gabled, roofs 64/25/11 gravel/tin/sandstone, **156 distinct wall colors**
(zero repetition); c19_13 hero sites empty; 12,850 buildings total =
13,189 − 22 suppress − 364 fade + 47 school walls; tree caps respected on
all 45 chunks.

**Camera notes** (deviations from the work order's literal URLs, with
reasons):

- `alt` in the lab URL is WORLD Y, not AGL (run_battery_v2.sh BUG-0017
  note). The work order's `alt=60` at Galtaji (terrain 90.3 m) would place
  the camera 30 m UNDERGROUND. I computed alt = terrain + AGL for every
  shot (e.g. galta_gorge alt=105 ≈ 15 m AGL).
- The work order's signature-shot heading=270 (looking west at 17:30)
  stares directly into the sun — BUG-0017's exact failure mode. The
  temple is approached from the west, so the pavilions' west facade is
  front-lit at golden hour with heading=90 (camera west of temple looking
  east, sun behind camera). Shot taken at heading=90.
- The work order's village-lane camera `pos=3700,1500` / `pos=3680,1690`
  sits inside c19_16 — a DENSE suburb chunk (466 buildings), not a
  village. The real rural hamlet in my area is the lane web in c17_8
  (156 farmsteads), so the village day/night shots use pos=2870,1540
  (same framing discipline: camera on the lane, terrain+AGL alt).
- Day shots use `ao=0&bloom=0` per the BUG-0018/0021 sandbox white-out
  workaround; the night shot keeps the full postfx stack.

## Files touched (all inside W9 ownership)

- `public/world/heroes/a9.json` (new) — 3-item hero manifest
- `public/world/heroes/a9_galta_main.glb` (new, 1.1 MB)
- `public/world/heroes/a9_galta_kund.glb` (new, 200 KB)
- `public/world/heroes/a9_galta_surya.glb` (new, 330 KB)
- `scripts/pipeline/areas/a9_rules.json` (new) — 15 rules + 3 overrides + 3 suppress
- `scripts/pipeline/areas/a9_analysis.py` (new)
- `scripts/pipeline/areas/a9_hero_glbs.mjs` (new)
- `scripts/pipeline/areas/a9_glb_preview.py` (new)
- `scripts/pipeline/areas/a9_props.py` (new)
- `scripts/pipeline/areas/a9_schools.py` (new)
- `scripts/pipeline/areas/a9_mandirs.py` (new)
- `scripts/pipeline/areas/a9_mandirs_rules.json` (new) — surgical override pass
- `scripts/pipeline/areas/a9_border_fade.py` (new)
- `scripts/qa/w9_uv_all.js` (new) — all-400 UV wrapper (QA infra extension, additive)
- `scripts/qa/w9_battery.sh` (new) — before/after screenshot battery
- `fleet/reports/w9-analysis.md`, `w9-analysis-data.json`, `w9-report.md` (this file),
  `w9-props-report.json`, `w9-schools-report.json`, `w9-border-fade-report.json`
- `research/qa/areas/a9-report.json` + 16 before/after PNGs (`w9-*.png`)
- 39 of my 45 chunk files modified (`public/world/chunks/c{17,18,19}_{5..19}.json.gz`)

NOT touched: `src/**`, `public/workers/**`, other areas' chunks, shared
MDs, `scripts/pipeline/0*.py`, the shared atlas.

## Bugs proposed

**BUG-0028 (proposed)** — `scripts/qa/test_worker_uvs.js` index-pattern
check misclassifies intentional `cr:1` merlon quads as violations; the
"400/400 PASS" fleet gate is unsatisfiable for any area agent that uses
the `cr` op.
- Repro: `node scripts/qa/test_worker_uvs.js 18 13 1` on my branch →
  "FAIL index pattern per quad preserved (132 quads differ)"; the same
  command on pristine main chunks c8_11/c9_9/c9_10/c9_11/c11_0/c11_1/
  c11_2/c12_0/c12_1 (which contain V0.11 hero crenellations) also fails —
  9 pre-existing failures on main.
- Root cause: merlon side quads + top caps are appended to the buildings
  mesh with index patterns `[mi+1,mi,mi+2, mi,mi+3,mi+2]` (sides — same
  winding, but the harness also sees caps `[mi2,mi2+1,mi2+2, ...]`), and
  the harness asserts EVERY quad in the mesh follows the wall-quad
  pattern. 100% correlation: failing chunks ⇔ chunks containing `cr:1`
  records; all 400 chunks pass at ring 3 (merlons are ring≤2 only).
- Suggested fix (harness): skip quads whose 4 y-coords all sit above the
  building's wall top (`top - 0.05`), or tag merlon ranges. Worker is
  CORRECT — this is a QA-tool blind spot that predates this PR for hero
  chunks and now blocks the area fleet.

**BUG-0029 (proposed)** — `07_area_overrides.py` silently ignores `nm` in
override/rule ops (apply_ops has no nm case), so rules cannot set building
names; also suppress does not honor `ov`-marked records (it will delete
market-stall rows marked by an earlier rule in the same run — my 7 stalls
inside the temple suppress radius were correctly removed, but the rule
counter says "17 applied" while only 10 records survive, which is
confusing when reading reports).
- Repro: apply an override with `"ops": {"nm": "X"}` → record unchanged.
- Suggested fix: add `if "nm" in ops: b["nm"] = ops["nm"]` and count
  suppress-after-mark separately in the report.

## Risks / follow-ups

1. **Hero GLB draw calls**: the 3 GLBs load as ~700 individual meshes
   (1320 draw calls in the gorge view vs ~300 before). Fine on desktop;
   if W13's budget pass wants it, the GLBs should be merged into ≤6 meshes
   per GLB at export time (geometry merge, shared materials) — I kept
   them per-part for readability; a `mergeGeometries` pass in
   a9_hero_glbs.mjs is a 10-line follow-up.
2. **BUG-0028** blocks the literal 400/400 gate for any `cr`-using PR;
   needs the orchestrator's harness fix (or a gate redefinition to "UV
   legality 400/400").
3. The 45 m suppress radius is centered on the landmark point; the real
   complex spreads ~120 m along the gorge. A future pass could trace the
   gorge floor and suppress/extend along it.
4. Night shot: villages rely on sparse window emissive (no streetlights
   in rural chunks — intentional; lanes there are unlit in reality, but if
   W12's night pass adds ground bounce the village read will improve).
5. The galta-market rule's two bands cover nearRoad <= 14/20 m of the
   approach lanes; the rect is a box, so stalls hug the lane web rather
   than forming a continuous bazaar street. A path-following band (sample
   the lane polyline) would read better from the air.
