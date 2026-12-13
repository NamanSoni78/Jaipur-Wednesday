# Part 4 Work Order 12 — Roads & Pavements (`roads`) — The "Buried Roads" Crisis Fix

**Branch:** `part4/w12` (based on `f18672c`, V0.20.0 production)
**Category:** `roads` (254 baseline → **258** final recipes; 42 baseline → **44** textures)
**Vision Acceptance:** **258 / 258 (100%) PASS** across **873 personally inspected frames** (`fleet/part4/w12/vision-ledger.jsonl`)

---

## 1. Executive Summary

V0.20 failed the owner's visual bar largely because Jaipur's road network was sinking into the heightfield terrain: carriageway slabs were only **4 cm thick** (`0.04 m`), kerbs and footpaths were **15 cm** (`0.15 m`), unkerbed roads had abrupt square edges that clipped into desert dirt, and key road/paver textures were flat or muddy.

In Work Order 12, every single asset in `public/assets/objects/catalog/roads/` was captured, personally inspected with native vision under DAY / GOLDEN / NIGHT lighting, rebuilt where it failed the GTA-6 rubric, re-captured, and verified in both 16-asset family sheets and composed multi-asset street scenes over undulating Jaipur kankar terrain:

- **162 baseline recipes rebuilt + 4 new modules added** (concrete 2-lane/4-lane segments + compacted kankar-dirt 1-lane/2-lane rural roads); **92 baseline recipes** passed native vision on first inspection.
- **11 textures rebuilt or added** (7 crisp SVG geometric/marking/cutout textures + 4 AI organic road/dirt textures at 64×64; 44 total, 0 QA errors/warnings).
- **Zero buried-road candidates remain:** 0 recipes dip below `y = 0`, all carriageway running surfaces sit at `y = 0.12 m` (3× the old 4 cm slab), all kerbs & footpaths rise to `y = 0.26 m` (maintaining a crisp 14 cm step above carriageway), and unkerbed/gravel segments feature tapered two-step `kankar_dirt_a` shoulder aprons that transition visibly into terrain.
- **All 7 Vision Hard Gates (V1–V7) and all 5 technical gates pass** with zero errors and zero warnings.

---

## 2. Special Duty 4b — The "Buried Roads" Crisis Diagnosis

### 4b.1 Z-Convention Audit (All 258 Recipes)

| Metric | Baseline (V0.20) | Rebuilt (`part4/w12`) |
| --- | --- | --- |
| Recipes dipping below `y = 0` | 0 | **0** |
| Carriageway slab height (`seg`, `junc`, `curve`) | `0.04 m` (buried by ≥1° terrain slope) | **`0.12 m`** (+8 cm plinth clearance) |
| Attached & standalone kerb top (`kerb`, `seg`, `junc`, `curve`) | `0.15 m` | **`0.26 m`** (14 cm reveal above road) |
| Footpath slab top (`footpath`) | `0.15–0.16 m` | **`0.26 m`** (flush with kerb top) |
| Surface decals & road-mounted anchors | `y = 0.04 m` | **Shifted `+0.08 m`** to match `y = 0.12 m` |
| Unkerbed / gravel edge transition | Abrupt 4 cm vertical cliff | **Tapered two-step `kankar_dirt_a` shoulder aprons** |
| Bbox accuracy vs geometry | Audited across all 258 files | **100% honest (±2 cm), LOD1/LOD2 synced** |

### 4b.2 Assemble Test (6×6 Grid + 4-Way Junction + 2 Curves)

Verified in composed Three.js scenes (`w12-v5-01.png` through `w12-v5-09.png` in `fleet/part4/w12/vision-ledger.jsonl`; curated frames `w12-v5-01.png`, `w12-v5-02.png`, `w12-v5-03.png`, `w12-v5-04.png`, `w12-v5-07.png` committed in `research/qa/part4-w12/`):
- **Layout:** 6×6 grid of `roads.seg.2l_7m_10m_dashed` meeting `roads.junc.cross_2l_2l_zebra` at center, flanked by two `roads.curve.2l_7m_90deg` corner sweeps and `roads.footpath.kota_2x5m` sidewalks, placed over undulating `±3.2 cm` Jaipur kankar terrain.
- **Result:** Continuous `y = 0.12 m` carriageway with zero terrain bleed-through, zero lips or gaps at segment-to-junction and segment-to-curve seams, flush `y = 0.26 m` kerb/footpath continuity, and dashed centerlines + zebra stripes aligned cleanly across tile boundaries under DAY, GOLDEN, and NIGHT lighting.

### 4b.3 Reference Integrity Audit (`public/world/part2/`)

Scanned 139 chunk files across 19 zones (`z01`–`z12`, `z14`, `z17`–`z20`, `z27`, `z30`) in `public/world/part2/*/chunks/*.json`:
- **Files referencing `roads.*`:** 68
- **Total road placements:** 8,591
- **Unique referenced road IDs:** 64
- **Valid in catalog:** **64 / 64 (100%)**
- **Referenced-but-missing IDs (for Part 5):** **0**

Every one of the top 10 most-placed road assets in the existing world was previously a 4 cm buried slab or 15 cm footpath and is now elevated and rebuilt in place (preserving all IDs):

| Rank | Asset ID | World Placements | Fix Applied |
| --- | --- | ---: | --- |
| 1 | `roads.seg.1l_5m_plain` | 1,362 | 4 cm → 12 cm plinth, 26 cm kerbs, rebuilt asphalt |
| 2 | `roads.seg.service_5m_5m` | 1,311 | 4 cm → 12 cm plinth, 26 cm kerbs |
| 3 | `roads.seg.service_5m_10m_plain` | 774 | 4 cm → 12 cm plinth, 26 cm kerbs |
| 4 | `roads.seg.1l_10m_gravel_shoulder` | 583 | 4 cm → 12 cm plinth + tapered two-step `kankar_dirt_a` aprons |
| 5 | `roads.seg.walled_4m_5m` | 459 | 4 cm → 12 cm plinth, 26 cm sandstone/pink kerbs |
| 6 | `roads.footpath.kota_2x5m` | 400 | 15 cm → 26 cm plinth flush with raised kerbs |
| 7 | `roads.footpath.kota_2x2m` | 368 | 15 cm → 26 cm plinth flush with raised kerbs |
| 8 | `roads.seg.1l_10m_patched` | 301 | 4 cm → 12 cm plinth, 26 cm kerbs, updated decals |
| 9 | `roads.seg.2l_7m_5m_dashed` | 290 | 4 cm → 12 cm plinth, 26 cm kerbs, crisp lane paint |
| 10 | `roads.seg.1l_10m_plain` | 184 | 4 cm → 12 cm plinth, 26 cm kerbs |

### 4b.4 Engine Dirt Interface Findings (Report Only — Handoff for Part 3 & Part 5)

- **Root cause in engine (`src/engine/heightfield.ts`):** `groundMeshHeightAt(x, z, 400, 51)` samples the terrain heightfield on an **8 m grid spacing**. Over a 7–15 m road tile or junction, even a **1° DEM slope** produces **6–13 cm** of vertical heightfield variance relative to the tile center. Any 4 cm road slab placed at center height was guaranteed to be pierced and buried by the terrain mesh along its upslope half.
- **Loader behavior (`src/game/objects/part2Loader.ts`):** `replaces.roads` defaults to the `buildings` flag rather than an independent terrain-flatten or road-skirt pass.
- **Asset-level mitigation delivered by W12:** Raising all carriageway slabs to `0.12 m`, kerbs/footpaths to `0.26 m`, and adding tapered two-step `kankar_dirt_a` shoulder aprons on unkerbed/gravel/kankar segments gives Part 5 a **12 cm clearance buffer** above nominal placement `y` and a natural dirt shoulder transition. Part 3 should still consider road-corridor heightfield flattening or polygon offset for slopes >1.5°, and Part 5 should place road tiles at `max(center_y, corner_sample_y) - 0.04` on steep grades.

---

## 3. Sub-Family Inventory (254 Baseline → 258 Final)

| Sub-Family | Baseline | Rebuilt | Baseline PASS | New Modules | Final Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| `seg` (straight segments) | 38 | 38 | 0 | **+4** | **42** |
| `surf` (surface defects, drains, speed bumps) | 42 | 14 | 28 | 0 | **42** |
| `side` (barriers, dividers, catseyes, culverts) | 36 | 6 | 30 | 0 | **36** |
| `curve` (15°–90° sweeps, hairpins, returns) | 34 | 34 | 0 | 0 | **34** |
| `mark` (lane paint, arrows, zebra, polish) | 34 | 4 | 30 | 0 | **34** |
| `junc` (cross, T, Y, staggered, roundabouts) | 30 | 27 | 3 | 0 | **30** |
| `footpath` (kota, paver, red oxide, ramps) | 20 | 19 | 1 | 0 | **20** |
| `kerb` (straight, corners, cuts, ramps) | 20 | 20 | 0 | 0 | **20** |
| **Total** | **254** | **162** | **92** | **+4** | **258** |

**4 New Modules Added:**
1. `roads.seg.2l_7m_10m_concrete` — 2-lane Jaipur CC (cement-concrete) road with expansion joints and 26 cm kerbs.
2. `roads.seg.4l_14m_10m_concrete` — 4-lane divided CC arterial with median and 26 cm kerbs.
3. `roads.seg.1l_10m_kankar_dirt` — 1-lane compacted Aravalli kankar-dirt rural/peri-urban track with tapered two-step dirt aprons.
4. `roads.seg.2l_7m_10m_kankar_dirt` — 2-lane compacted kankar-dirt peripheral road with tapered two-step dirt aprons.

---

## 4. Vision Protocol & Hard Gates (V1–V7)

| Gate | Requirement | Delivered | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of recipes have ≥2 inspected frames (day + golden/night) | **258 / 258 (100%)** catalog IDs have ≥2 inspected frames; 0 uninspected; all 14 emissive road assets verified under NIGHT | **PASS** |
| **V2 Fix loop** | Every FAIL followed by fix + re-capture until PASS | All **162 failed baseline assets** (324 FAIL frames) rebuilt, re-captured (332 after-fix/new frames), and re-inspected to **100% PASS** | **PASS** |
| **V3 Volume** | ≥635 distinct frames personally inspected | **873 distinct frames** personally inspected (`508` baseline + `332` after-fix/new + `12` V4 batch-16 + `21` V5 in-situ) | **PASS** |
| **V4 Family sheets** | ≥10 batch-16 composite sheets inspected | **12 batch-16 composite sheets** (`w12-v4-01.png`..`w12-v4-12.png`) across all 8 sub-families inspected — 12/12 PASS | **PASS** |
| **V5 Context** | ≥20 in-situ frames (day + golden + night) | **21 in-situ composed scenes** (`w12-v5-01.png`..`w12-v5-21.png`: 9× 6×6 assembly grid, 6× Pink City 4L boulevard, 6× concrete/kankar terrain transition) — 21/21 PASS | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family written gap analysis | Complete 8-family analysis in §5 below | **PASS** |
| **V7 Ledger integrity** | 1-to-1 match between ledger and inspected frames | `fleet/part4/w12/vision-ledger.jsonl` has 873 honest entries (549 PASS, 324 FAIL); 49 curated PNGs committed in `research/qa/part4-w12/` (max 199.6 KB, 0 >200 KB) | **PASS** |

---

## 5. V6 — Per-Family GTA-6 Gap Analysis

1. **`seg` (42 recipes):** *vs GTA 6 this lacked* physical roadbed thickness (4 cm flat cards buried by terrain), crisp aggregate micro-variation on fresh/worn asphalt, dedicated Jaipur cement-concrete and compacted kankar-dirt roads, and natural terrain shoulder transitions → *fixed by* raising all carriageways to 12 cm plinths and attached kerbs to 26 cm, rebuilding `asphalt_fresh_a` and `asphalt_jaipur_b` with realistic aggregate/dust contrast, adding tapered two-step `kankar_dirt_a` aprons on unkerbed/gravel segments, and authoring 4 new concrete & kankar-dirt modules.
2. **`junc` (30 recipes):** *vs GTA 6 this lacked* elevation parity with straight segments (creating 8 cm burial steps at intersections), crisp corner kerb returns, and clean lane/box-junction alignment → *fixed by* rebuilding 27 flat junction decks from 4 cm to 12 cm plinths with matching 26 cm kerb returns and shifted surface markings (keeping the 3 already-elevated roundabout islands intact), verified seam-free in the 6×6 assembly test.
3. **`curve` (34 recipes):** *vs GTA 6 this lacked* vertical clearance on outer sweeps and hairpins (4 cm curved strips vanished into hillsides), and high-contrast painted curb returns → *fixed by* raising all 34 curved decks, curb returns, and hairpins to 12 cm roadbed / 26 cm kerb height, syncing LOD1/LOD2 curve chord geometry, and pairing curb returns with rebuilt `kerb_bw_a`.
4. **`kerb` (20 recipes):** *vs GTA 6 this lacked* believable Indian kerb reveal above a raised carriageway and crisp black-white / yellow-white municipal paint contrast (old stripes bled into grey mush) → *fixed by* raising all 20 kerb modules (straight, inner/outer corners, chamfers, broken kerbs, driveway cuts, drop ramps) to 26 cm total height and rebuilding `kerb_bw_a` and `kerb_yw_a` from crisp SVG with weathered paint wear.
5. **`footpath` (20 recipes):** *vs GTA 6 this lacked* flush elevation with 26 cm kerbs and sharp interlocking paver geometry (old `paver_grid_a` blurred at grazing angles) → *fixed by* raising 19 footpath slabs, tree-pit surrounds, utility patches, and pedestrian ramps from 15–16 cm to 26 cm flush height and rebuilding `paver_grid_a` from crisp SVG.
6. **`mark` (34 recipes):** *vs GTA 6 this lacked* crisp, non-blurry tire-polish wear tracks that read cleanly under golden-hour grazing light → *fixed by* rebuilding `tire_polish_cutout` from clean alpha-feathered SVG and verifying all 34 arrows, zebras, stop lines, give-way triangles, and speed legends (`30`/`50`) sit cleanly without z-fighting.
7. **`side` (36 recipes):** *vs GTA 6 this lacked* crisp black-white/yellow-white stripe contrast on dividers/barriers and verified night-time emissive discipline → *fixed by* updating 6 divider/barrier assets to use the rebuilt `kerb_bw_a`/`kerb_yw_a` textures and inspecting all 14 emissive road-furniture assets (`cateye_*`, `solar_blinker_*`, `divider_jersey_*`, `divider_end_nose`, `wbeam_guardrail_*`, `wire_rope_*`, `underpass_portal_2l`) under NIGHT lighting to confirm believable 1.5–3.5 amber/red/white glow with zero bloom blowout.
8. **`surf` (42 recipes):** *vs GTA 6 this lacked* sharp, readable asphalt potholes, crack networks, and high-visibility yellow-black speed bumps (old cutouts were mushy blobs) → *fixed by* rebuilding `pothole_a_cutout`, `crack_net_cutout`, and `speed_bump_yb_a` from crisp SVG and updating 14 pothole, crack, crumbled-edge, and speed-bump recipes to read sharply at both close range and LOD2.

---

## 6. Texture Overhaul (42 → 44 Textures)

All 44 textures in `public/assets/objects/tex/roads/` are 64×64 PNGs passing `qa_textures.py` with **0 errors, 0 warnings** (composite sheet committed at `research/qa/part4-w12/tex_rebuilt_11.png`):

- **7 Rebuilt via Crisp SVG (`tools/textures/svg2png.py`):**
  `paver_grid_a.png`, `pothole_a_cutout.png`, `crack_net_cutout.png`, `tire_polish_cutout.png`, `kerb_bw_a.png`, `kerb_yw_a.png`, `speed_bump_yb_a.png`.
- **4 Generated/Rebuilt via AI (`tools/textures/pollinations.py`, `microsoft/mai-image-2.7-flash`, seeds `41201`–`41204`):**
  - Rebuilt: `asphalt_fresh_a.png`, `asphalt_jaipur_b.png`
  - New: `concrete_road_a.png`, `kankar_dirt_a.png`

---

## 7. Top 10 Before / After Highlights

1. **`roads.seg.2l_7m_10m_dashed`** (`w12-0722.png`): 4 cm flat ribbon → 12 cm solid plinth + 26 cm kerbs + crisp aggregate & lane paint.
2. **`roads.seg.1l_10m_gravel_shoulder`** (`w12-0702.png`): floating gravel edge → 12 cm plinth with tapered two-step `kankar_dirt_a` shoulder aprons that blend into desert terrain.
3. **`roads.seg.4l_14m_10m_median`** (`w12-0750.png`, `w12-0751.png`): sunken arterial → bold 4-lane Pink City boulevard with raised median, crisp markings, and 26 cm outer kerbs.
4. **`roads.seg.2l_7m_10m_concrete`** (`w12-0724.png`): new Jaipur CC road module with expansion-joint concrete texture and 26 cm kerbs.
5. **`roads.seg.2l_7m_10m_kankar_dirt`** (`w12-0728.png`): new peri-urban kankar-dirt road with tapered shoulder aprons for Jaipur outskirts.
6. **`roads.junc.cross_2l_2l_zebra`** (`w12-0618.png`, `w12-0619.png`): sunken 4 cm crossroad → 12 cm deck matching all 4 incoming approaches with flush 26 cm corner kerbs and sharp zebra bars.
7. **`roads.curve.2l_7m_90deg`** (`w12-0514.png`): 4 cm thin arc → 12 cm raised curved deck + 26 cm kerbs, verified gap-free in the 6×6 assembly grid.
8. **`roads.kerb.straight_bw_5m`** (`w12-0678.png`): 15 cm muddy grey-stripe block → 26 cm crisp weathered black-and-white municipal kerb.
9. **`roads.footpath.paver_2x5m_tactile`** (`w12-0586.png`, `w12-0587.png`): 15 cm blurry tile → 26 cm flush walkway with sharp SVG interlocking paver grid and yellow tactile strip.
10. **`roads.surf.speed_bump_yb_7m` & `roads.surf.pothole_medium`** (`w12-0826.png`, `w12-0820.png`): soft low-contrast blobs → crisp high-visibility yellow-black speed bump and realistic layered asphalt pothole cutout.

---

## 8. Verbatim Gate Outputs

### Gate 1 — `python3 tools/objects/qa_objects.py --category roads`
```text
------------------------------------------------------------------------------
category           objects  errors  warnings
roads                  258       0         0
------------------------------------------------------------------------------
258 recipes — PASS (0 errors), 0 warning(s)
```

### Gate 2 — `python3 tools/textures/qa_textures.py --category roads`
```text
Summary: 44 file(s), 0 errors, 0 warnings
```

### Gate 3 — `python3 tools/objects/build_index.py`
- Exited 0; rebuilt `public/assets/objects/index.json` cleanly (**6,108** total objects, **258** `roads.*` entries, zero drift vs catalog).

### Gate 4 — `npx tsc --noEmit`
```text
TSC_EXIT_0
```

### Gate 5 — `NODE_PATH="/tmp/w12/Jaipur-Wednesday/node_modules" npx next build --webpack`
```text
▲ Next.js 16.5.1 (webpack)
✓ Running next.config.ts took 39ms
- Cache Components enabled
- Partial Prefetching enabled

  Creating an optimized production build ...
✓ Compiled successfully in 2.1s
  Running TypeScript ...
  Finished TypeScript in 2.5s ...
  Collecting page data using 1 worker ...
  Generating static pages using 1 worker (0/5) ...
✓ Generating static pages using 1 worker (5/5) in 253ms
  Finalizing page optimization ...
  Collecting build traces ...

Route (app)
┌ ○ /
├ ○ /_not-found
└ ○ /objectlab

○  (Static)  prerendered as static content
```
