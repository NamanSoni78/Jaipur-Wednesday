# Part 1 — Work Order 11: Road System Kit (`roads`)

**Branch:** `part1/w11`  
**Category:** `roads` (`public/assets/objects/catalog/roads/*.json`, `public/assets/objects/tex/roads/*.png`)  
**Total Objects Shipped:** **254** (target ≥ 200)  
**Total Textures Shipped:** **42** (all 64×64px PNGs, 0 errors, 0 warnings)

---

## 1. Gates Checklist

- [x] `python3 tools/objects/qa_objects.py --category roads` — **254 recipes — PASS (0 errors), 0 warning(s)**
- [x] `npm run tex:qa -- --category roads` — **Summary: 42 file(s), 0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` — **PASS** (`roads: 254 objects`, `samples: 14 objects`; `public/assets/objects/index.json` reverted before commit to avoid merge conflicts across parallel PRs)
- [x] `npx tsc --noEmit` — **PASS (0 errors)**
- [x] `npm run build` — **PASS** (`Next.js 16.5.1 (Turbopack)`, compiled in 290ms, static pages `/`, `/_not-found`, `/objectlab` prerendered cleanly)
- [x] Visual QA in `/objectlab` — **14 screenshots** captured in `research/qa/part1-roads/` covering DAY / GOLDEN / NIGHT × LOD0 / LOD2 + batch-16 instancing (0 console errors, 0 page errors)
- [x] File size cap — **0 files > 200KB** (largest JSON: `111 KB`, largest PNG: `139 KB`)

---

## 2. Object Count by Family

| Family | Prefix | Count | Key Coverage |
|---|---|---:|---|
| Straight Road Segments | `roads.seg.*` | 38 | 3.5m 1L, 4m walled-city, 5m service, 7m 2L, 14m 4L divided; 5m & 10m flush modules; dashed/solid/double-yellow/zebra/tire-polish/patched/bus-bay/planter/open-drain variants |
| Curves, Curb-Returns & Hairpins | `roads.curve.*` | 34 | 15°/30°/45°/90° arcs for all 5 road widths, 7 curb-return corner fillets (2m–6m, plain & BW), 6 Nahargarh/Jaigarh 180° hairpins & flares |
| Junctions & Roundabouts | `roads.junc.*` | 30 | 10 T-junctions (all arm widths), 9 4-arm crossroads (incl. zebra & box-junction), 7 roundabout quads/entries/islands (incl. `class:hero` Pink City chowk fountain), 2 staggered junctions, 2 Y-forks |
| Kerbs | `roads.kerb.*` | 20 | 1m/2m/5m straight (concrete, BW, YW, Jaipur pink, broken), inner/outer/45° corners, driveway drop cuts & ramp transitions |
| Footpaths & Transitions | `roads.footpath.*` | 20 | Kota stone, interlocking paver (incl. tactile), red-oxide slabs; tree-pit modules, utility-cut patches, wall-edge plinth/drain transitions, pedestrian accessibility ramps |
| Road Markings & Tire-Polish Decals | `roads.mark.*` | 34 | Centerlines (white dash/solid, yellow solid/double), no-parking edge lines, 7 lane arrows, fresh/worn zebras, stop/give-way/box-junction, 30/50 speed legends, tire-polish & oil-stain decals |
| Surface Features, Drains & Repairs | `roads.surf.*` | 42 | YB speed bumps, wide asphalt humps, rumble strips, JMC flush/raised/sunken/broken manholes, BSNL & JDA cast-iron duct covers, linear/box gratings, catch basins, open/covered/corner/tee/outfall/stepped nali drains, tar patches, potholes, crumbled edges, crack networks |
| Roadside Systems & Structures | `roads.side.*` | 36 | Jersey barriers, BW divider beams, sandstone & bougainvillea (`class:vegetation`) planters, divider end nose, wire-rope & W-beam guardrails, guard stones, emissive cat-eye studs & solar LED blinkers, YB/RW chevron boards, box/single/twin-pipe culverts, `class:hero` underpass portal + ramp/retaining walls, bridge kerbs/railings/sandstone parapet/expansion joint, 4 embankment side slopes |
| **Total** | **`roads.*`** | **254** | **All 7 brief families covered end-to-end** |

---

## 3. Triangle Budgets & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| **Average tris** | 81.1 | 50.1 | 26.6 |
| **Min tris** | 2 | 2 | 2 |
| **Max tris** | 1,968 (`roads.junc.rbt_med_island_chowk`) | 276 (`roads.curve.hairpin_2l_180_parapet`) | 136 (`roads.curve.hairpin_1l_180_parapet`) |

**Class Mix:**
- `class:default`: **218** (85.8%)
- `class:detail`: **33** (13.0%)
- `class:hero`: **2** (0.8%) — `roads.junc.rbt_med_island_chowk` (Jaipur Pink City chowk sandstone fountain centerpiece) and `roads.side.underpass_portal_2l` (JDA 2-lane concrete underpass portal with clearance bar & warning stripes)
- `class:vegetation`: **1** (0.4%) — `roads.side.divider_planter_shrub_2m` (median sandstone planter with bougainvillea shrubs)

**Color/Wear Variants:** Average **4.3** variants per object (min 3, max 5), spanning Jaipur's warm grey-brown asphalt, dusty/monsoon-damp/patched states, Jaipur pink sandstone (`#d97b8f`–`#e8a0ac`), chuna white, marigold/mustard, and weathered concrete.

---

## 4. Textures (42 PNGs — 64×64px)

- **26 SVG-rendered geometric, text & alpha-cutout textures** (`tools/textures/svg2png.py`): crisp Indian municipal castings (`manhole_bsnl_a`, `manhole_jmc_a`, `manhole_jda_a`), chevron boards (`chevron_yb_a`, `chevron_rw_a`), zebras (`zebra_fresh_a`, `zebra_worn_a`), 6 lane arrow cutouts, `legend_30_cutout`, `legend_50_cutout`, `giveway_tri_cutout`, `box_junction_cutout`, `tire_polish_cutout`, `crack_net_cutout`, `pothole_a_cutout`, `speed_bump_yb_a`, `kerb_bw_a`, `kerb_yw_a`, `grating_line_a`, `grating_box_a`, `paver_grid_a`.
- **16 Pollinations AI organic material textures** (`tools/textures/pollinations.py`): warm grey-brown Jaipur asphalt variants (`asphalt_jaipur_a/b`, `asphalt_fresh_a`, `asphalt_patched_a`, `asphalt_cracked_a`, `asphalt_tire_polish_a`), `kota_slab_a`, `paver_interlock_a`, `red_oxide_a`, `sandstone_pink_a`, `concrete_kerb_a`, `concrete_drain_a`, `cast_iron_a`, `gravel_edge_a`, `soil_planter_a`, `embankment_slope_a`.
- **Rate-limit / QA notes:** Primary `microsoft/mai-image-2.7-flash` hit 429 on 12 of 20 batch calls and automatically fell back to `black-forest-labs/flux.2-klein-4b` with 0 failures. All 42 textures were visually inspected on a contact sheet; 4 initial AI outputs with perspective tilt or overly dark albedo were regenerated with strict top-down orthographic prompts and re-verified.

---

## 5. Visual QA Evidence (`research/qa/part1-roads/`)

All 14 screenshots were captured against live `/objectlab` (`0` console errors, `0` page errors; stats logged in `research/qa/part1-roads/capture-stats.json`):

| Screenshot | Object | Lighting / Mode | LOD | Notes |
|---|---|---|---:|---|
| `research/qa/part1-roads/01-day-seg-2l.png` | `roads.seg.2l_7m_10m_dashed` | DAY + bbox | 0 | Flush 7m×10m 2-lane module, warm grey-brown asphalt, tight bbox |
| `research/qa/part1-roads/02-golden-seg-4l-planter.png` | `roads.seg.4l_14m_10m_median_planter` | GOLDEN + bbox | 0 | 4-lane divided arterial with central planter median |
| `research/qa/part1-roads/03-batch16-seg-2l.png` | `roads.seg.2l_7m_10m_dashed` | DAY, `batch=16` | 0 | 16-instance grid stress test (8 draw calls, 60 FPS) |
| `research/qa/part1-roads/04-day-curve-90.png` | `roads.curve.2l_7m_90deg` | DAY + bbox | 0 | Smooth `raw` 90° arc with continuous centerline & kerbs |
| `research/qa/part1-roads/05-day-hairpin-parapet.png` | `roads.curve.hairpin_2l_180_parapet` | DAY + bbox | 0 | Nahargarh-style 180° hairpin with outer sandstone parapet |
| `research/qa/part1-roads/06-day-crossroads-box.png` | `roads.junc.cross_2l_2l_box` | DAY + bbox | 0 | 4-arm crossroads with yellow criss-cross box junction |
| `research/qa/part1-roads/07-golden-chowk-hero.png` | `roads.junc.rbt_med_island_chowk` | GOLDEN + bbox | 0 | Hero Pink City chowk fountain island |
| `research/qa/part1-roads/08-lod2-chowk-hero.png` | `roads.junc.rbt_med_island_chowk` | DAY | 2 | LOD2 silhouette check (84 tris, reads clearly as tiered chowk) |
| `research/qa/part1-roads/09-day-footpath-tree-pit.png` | `roads.footpath.kota_tree_pit` | DAY + bbox | 0 | Kota stone footpath with recessed soil tree pit & stone curb |
| `research/qa/part1-roads/10-day-bsnl-duct.png` | `roads.surf.duct_cover_bsnl_double` | DAY + bbox | 0 | Cast-iron telecom duct cover with crisp SVG "BSNL" lettering |
| `research/qa/part1-roads/11-day-culvert-twin.png` | `roads.side.culvert_pipe_twin` | DAY + bbox | 0 | Twin-pipe reinforced concrete culvert mouth with headwall |
| `research/qa/part1-roads/12-night-solar-blinker.png` | `roads.side.solar_blinker_post` | NIGHT | 0 | Emissive amber LED solar blinker on median post |
| `research/qa/part1-roads/13-night-underpass-hero.png` | `roads.side.underpass_portal_2l` | NIGHT | 0 | Hero 2-lane JDA underpass portal with night soffit lights |
| `research/qa/part1-roads/14-lod2-underpass-hero.png` | `roads.side.underpass_portal_2l` | DAY | 2 | LOD2 silhouette check (36 tris, preserves portal arch & wing walls) |

---

## 6. Alignment Spec for Part-2 City Builders & Shared Tool Notes

- **Flush Seam Contract:** All road asphalt slabs sit at `y ∈ [0.00, 0.04]` (driving surface `y = 0.04 m`), integrated markings sit at `y = 0.042–0.046 m`, kerbs occupy `0.15 × 0.15 m` (`y ∈ [0.00, 0.15]`), and footpath modules sit flush at `y = 0.15 m`. Standalone decals (`roads.mark.*`) sit at `y = 0.006 m` so Part-2 can place them directly at `road_y + 0.04`.
- **Shared Tools Observations:** No bugs found in `qa_objects.py`, `qa_textures.py`, `build_index.py`, or `/objectlab`. Note that `raw` geometry arrays with many vertices should be serialized compactly (single-line float arrays) to stay comfortably under the 200KB per-file cap.
