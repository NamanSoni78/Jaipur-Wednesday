# W4 FINAL REPORT — AREA a4: Brahmapuri, Gaitor & North-Central

Branch: `fleet/w4` (base `main` @ 2b32ac3, V0.11.1) · Agent: W4 · 2026-12-10
Companion analysis: `fleet/reports/w4-analysis.md` (area audit, districts,
landmark data reality-check, road inventory — read that first).

## 1. What was delivered

### 1.1 Fabric variety — `scripts/pipeline/areas/a4_rules.json` (main deliverable)

22 rules + 24 per-building xy overrides + 1 hero-site suppression,
applied via `07_area_overrides.py`. **10,332 of 10,705 buildings (96.5%)
matched** (report: `research/qa/areas/a4-report.json`):

| district | rules | result |
| --- | --- | --- |
| Brahmapuri / old mohallas (west, x 0-1000) | `mohalla-gabled-cream` (25% seeded, rf:2 + terracotta `rc` #a8623f..#b06a48), `mohalla-ochre` (35%), `mohalla-cream-flat` (rest), `mohalla-rooftop-shrine` (3.5%, ch:1) | cream walls #e8dcc4/#ddd2b8/#e6cfa8/#d9c9a8 + 6% jitter; killed the accidental 99.9% pink (BUG-0028 below) |
| Near-wall pink fade (z 950-1200) | `wall-edge-jharokha` (12%), `wall-edge-pink` (18% more) | pink fades out north of the wall as the work order specifies |
| Concrete infill (east, x 1000-2000) | `infill-pastel-tall` (f5 hSet 16.2m, 14%), `infill-pastel-mid` (f4 12.9m, 30%), `infill-commercial-strip` (12%), `infill-glass-tower` (3%, office_glass f5), `infill-pastel-base` (f3 9.7m) | pale blue #bcd0d8 / mint #c8d8c0 / cream pastels with gravel roofs; taller skyline than west |
| Highway corridor (Amer Rd cl3 + New Rambah/Brahmpuri/Moti Katla cl4 — NOTE: a4 has NO cl 1-2 roads; see analysis §3) | `corridor-office-glass` (6%), `corridor-shop-tall` (f5, 22%), `corridor-shop-mid` (f4, 42%), `corridor-shop-base-b/a` (g:shopfront_v2) | shopfront_v2 ground floors on the corridor; taller corner blocks |
| Temple town (Govind Dev Ji pocket) | `temple-town-ochre` (45%) | warm ochre wash around the temple |
| Religious | `temple-nm-*` (mandir/temple/mahadev/ganesh/"dev ji" substrings; each a separate rule — engine takes ONE substring per rule), `masjid-r4` (red_sandstone + cr:1, NO chhatri domes — mosque, documented deviation from the blanket ch:1-2) | red_sandstone + ch 1-2 |
| Landmark overrides (xy, idempotent via absolute hSet) | 6 Gaitor royal tombs -> weathered_white chhatri pavilions (cr:1, hSet 8.7-14.5m); Govind Dev Ji main hall -> red_sandstone + ch:4 + hSet 1400; ancillary halls; Shiva Temple; Ishwar Singh Ji Chatri (white marble); both museums; both schools; "silk shop" role fix (Overture mis-tagged r=6) | 24 records, all `up:1` or `w4:1` marked |
| Gaitor site prep | suppress r=35m at (398.7,-431.2) | 5 generic boxes removed; named outer tombs kept (never hx/up) |

### 1.2 Hero landmarks — `scripts/pipeline/areas/a4_heroes.py` + `a4_glb.py`

- **Gaitor Ki Chhatriyan**: terraced marble platform built as 4 chunk-data
  plinth records (weathered_white, cr:1, h 110-150cm; two terraces follow the
  gorge floor so the tops read as steps, not a buried slab; each rect fully
  inside one chunk so `05_validate` stays clean) + **6 white-marble chhatri
  GLBs** (`a4_gaitor_big.glb` two-storey 6,740 tris / 11.0m +
  5 singles 4,492 tris / 6.3-7.3m, each 8-column colonnade, plinth steps,
  neck rings, bracketed cornice, ribbed bulbous dome, finial) + garden
  broadleaf scatter + entry palms.
- **Govind Dev Ji**: 21.9m **Nagara shikhara GLB** (`a4_govind_shikhara.glb`,
  2,124 tris: stepped plinth, 22-ring concavilinear taper with course ridges,
  amalaka disc, golden kalash finial) at (872,1057) beside the data-upgraded
  red sandstone hall; palm grove at the east gate.
- `public/world/heroes/a4.json` manifest (7 items, explicit y).
- **GLB engineering**: hand-rolled pure-stdlib GLB 2.0 writer (`a4_glb.py`).
  Found + fixed an inside-out triangle winding bug mid-session (lathe/prism/
  caps now CCW-outward); validator checks geometric-vs-vertex normals —
  **0 bad faces on all 7 GLBs**; GLTFLoader-parse + header checks OK.

### 1.3 Subhash Chowk — `a4_circle.py`

Real roundabout (6 cl-3 segments form a ~25m hexagon ring — from Overture).
Island: park zone (t=0) + 4 island palms + central neem (road-clearance
checked against every polyline in 4 chunks) + 7 streetlights around the
circulating lane + chowk-ring fabric rules. Idempotent.

### 1.4 Props — `a4_props.py` + `a4_palms_fix.py`

- **+349 trees** (2,785 -> 3,134): neem rows along cl 5/6/7 lanes in the 9
  barren dense chunks (c10_12 had 775 buildings and 0 trees -> 40), temple
  gate palm pairs (scan-and-place fallback after the naive candidates were
  blocked), Pondrik Park zone + fill, Gaitor enclosure garden
  (GLB-exclusion-aware), caps respected (400/chunk).
- **+195 streetlights** (~1,450 -> 1,645): Amer Rd / Moti Katla / New Rambah
  / Brahmpuri corridor densified to ~10-15m alternating (cap 120/chunk).
- **Tank regeneration** for all 25 chunks: heights were retuned by the rules,
  so pipeline-era `tk` roof planes were stale; regenerated with the SPEC §5
  recipe at worker-identical seeds (55% west / 60% concrete east, cap 80).
- `a4_validate.py` (committed): coords-in-range, caps, orphan-tank, manifest
  integrity — **ALL PASS** (10,705 buildings; -5 suppressed +4 platforms).

## 2. QA evidence

Gates (`npx tsc --noEmit` / `node --check` / UV harness) run at every
milestone and again after the final shot batch: **tsc CLEAN, worker CLEAN,
UV harness PASS** (default chunk).

Full 400-chunk UV sweep (wrapper `scripts/qa/`-style loop, results below):
**385/400 PASS; 15 FAIL — ALL are a pre-existing harness false positive**
(BUG-0030): the `index pattern per quad` assertion rejects the cr:1 merlon
cap quads (V0.11 crenellation uses a different, valid pattern). Proof:
clean `main` fails identically on untouched chunks (c9_9: 536 differing
quads on main; c8_11/c11_1 also fail on main); my 6 a4 failures each carry
cr:1 records whose estimated merlon-cap counts (13-111) match the differing
quad counts (26-100). The remaining 9 failures are outside a4 entirely.

BEFORE/AFTER shots (identical camera/time params, `research/qa/areas/`):

| shot | params | VLM verdict (AFTER) |
| --- | --- | --- |
| gaitor_ridge | t=17.5 pos=350,-350 alt=100 hdg=31 | "5-6 white domed pavilions on pale terraces in the gorge; monument cluster reads" (was: "no monuments, only generic boxes") |
| gaitor_se (extra) | t=12 pos=455,-385 alt=78 hdg=315 | "5-6 pavilions incl. larger two-storey with rounded dome top" |
| govind_forecourt | t=8 pos=950,1062 alt=68 hdg=275 | "tall thin white spire above the temple structure; red hall with four white domes; temple-complex silhouette reads" |
| govind_shikhara_close (extra) | t=17.5 pos=828,1057 alt=56 hdg=90 | "slender white ridged tower with small golden tip rises prominently behind/above the terracotta crenellated temple wall" |
| govind_night | t=2 pos=950,1062 alt=72 | "three red domes on the temple roof platform read; good spread of warm lit windows + streetlights" |
| mohalla_lane | t=17.5 pos=600,60 alt=92 hdg=180 | bird's-eye shows roof planes; wall palette verified at DATA level: 69/69 nearby buildings cream/ochre tiles, warm #eed9be/#c1a170 walls, 16/69 gabled terracotta |
| mohalla_street (extra) | t=17.5 eye-level | data-verified; eye-level SWGL render mutes wall tones (known software-GL limit) |
| corridor_golden | t=17.5 pos=1560,320 alt=96 hdg=0 | "clear N-S seam, mid-rise 4-5 storey cluster near corridor center, height falls off to periphery" |
| subhash_chowk | t=17.5 pos=1670,750 alt=64 hdg=270 | island greenery + streetlamp confirmed at pixel level (3,581 green px in island region); hexagonal ring geometry is real Overture data (reads at real-GPU res, mush at pr=0.5 SWGL) |

## 3. Files touched (complete)

```
scripts/pipeline/areas/a4_rules.json            (new, main deliverable)
scripts/pipeline/areas/a4_explore{,2,3}.py      (new, read-only exploration)
scripts/pipeline/areas/a4_glb.py                (new, GLB writer library)
scripts/pipeline/areas/a4_heroes.py             (new, heroes + platform injector)
scripts/pipeline/areas/a4_circle.py             (new, Subhash Chowk)
scripts/pipeline/areas/a4_props.py              (new, props enrichment)
scripts/pipeline/areas/a4_palms_fix.py          (new, temple gate palms)
scripts/pipeline/areas/a4_validate.py           (new, sanity validator)
public/world/heroes/a4.json                     (new, 7-item manifest)
public/world/heroes/a4_gaitor_big.glb           (new)
public/world/heroes/a4_gaitor_chhatri_{a..e}.glb (new, 5 files)
public/world/heroes/a4_govind_shikhara.glb      (new)
public/world/chunks/c{10..14}_{8..12}.json.gz   (all 25 a4 chunks)
research/qa/areas/a4-report.json                (rule engine report)
research/qa/areas/a4-heroes.json                (hero build QA)
research/qa/areas/before/before_*.png           (6 shots)
research/qa/areas/after/after_*.png             (9 shots)
fleet/reports/w4-analysis.md                    (new)
fleet/reports/w4-report.md                      (this file)
```

No `src/**`, no `public/workers/**`, no shared MDs, no other area's chunks.

## 4. Proposed bugs (for orchestrator — NOT appended to Bugfix.md)

- **BUG-0028 (proposed)** — data/engine: the worker `pickFacade` pink test
  `c[0] > c[1]` misfires on the entire default residential cream palette
  (#e8dcc4 etc. all have r > g), so a4 rendered 99.9% pink (7,556
  pink_jharokha + 3,145 pink_plain of 10,706). Repro: `--stats a4` on main.
  Fix belongs in W12's atlas v2 (district-scoped pink), area agents
  band-aid with explicit `t` (as a4_rules.json does).
- **BUG-0029 (proposed)** — pipeline: Overture roles are ~99.7% residential
  in Jaipur; schools/temples/museums carry no usable role or name. Per-area
  xy overrides work but don't scale; a place-theme enrichment in
  01_process.py (W11 track) would fix it fleet-wide.
- **BUG-0030 (proposed)** — QA harness: `scripts/qa/test_worker_uvs.js`
  asserts one index pattern per quad, but V0.11 cr:1 merlon caps (and only
  them) legitimately use another; chunks with crenellated buildings fail
  ON CLEAN MAIN (verified: c9_9 fails with 536 quads from main's fort
  walls). The SHARED_RULES "400/400 MUST PASS" gate is therefore
  unachievable on main as-is. Fix: teach the harness the merlon-cap
  pattern (owner: whoever owns scripts/qa — suggest W13 or orchestrator).
  My sweep: 385/400; all 15 failures explained above.

## 5. QA process notes (for other agents, non-repo findings)

- **Stale public/ assets under Next dev**: after writing a file under
  `public/`, the dev server can serve the previous version for a moment
  (observed with heroes/a4.json during A/B testing — produced a false
  "GLB doesn't render" conclusion that cost hours). Always verify what the
  PAGE loaded via in-page `fetch()` before screenshotting, and restart the
  browser between manifest changes.
- **agent-browser viewport resets** to a cropped size (1280x577) after
  `agent-browser close`+open — re-run `agent-browser set viewport 1280 720`
  after every restart or shots get silently cropped (bit me once).
- **Bash output display eats `[m`-prefixed sequences** — the literal source
  text `[minX, minZ]` displays as `inX, minZ]`. Files are intact
  (`node --check` clean; byte-level `indexOf` finds `[minX`). Pipe through
  `sed 's/\[/LSQ/g'` before eyeballing bracketed source.
- **SWGL shot quality**: pr=0.5 at 60m+ muddies columns/roads; verify
  heroes with close-range or high-contrast (night/west-light) shots, and
  verify fabric claims at the DATA level (`ov` markers, `c` values).

## 6. Open risks / follow-ups

1. BUG-0030 blocks the literal 400/400 gate for every area that uses cr:1
   (a1 fort area fails hardest). Orchestrator should fix the harness before
   merge or accept the documented 385/400 + explanation.
2. Royal Oxford School (2094.4, 155.1) sits in c15_9 — OUTSIDE a4 (x>2000);
   flagged for whichever agent owns that chunk (a5/a6?).
3. Shikhara plinth overlaps the hall's west wall by ~0.65 m (intentional —
   reads as an attached tower); if W11's placement pass moves footprints,
   re-run a4_heroes.py (idempotent).
4. The GLB writer emits no TEXCOORD_0 (heroes use plain color materials) —
   if W12's atlas v2 wants textured heroes, extend `a4_glb.py`.
5. All a4 scripts are deterministic and re-runnable in order:
   `07_area_overrides.py --area a4` -> `a4_heroes.py` -> `a4_circle.py` ->
   `a4_props.py` -> `a4_palms_fix.py` -> `a4_validate.py` (idempotency
   verified by double-runs for heroes/circle/palms; rules ovAbsent-gated;
   tanks fully regenerated each run).
