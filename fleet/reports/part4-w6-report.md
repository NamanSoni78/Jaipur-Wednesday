# Part 4 — Work Order 6 of 20: Rooftop World (`rooftop`) — Vision-Passed Rebuild Report

- **Branch:** `part4/w6` (based on `f18672c`, V0.20.0 production)
- **Scope:** `public/assets/objects/catalog/rooftop/**/*.json` (390 recipes across 8 sub-families) + `public/assets/objects/tex/rooftop/*.png` (42 textures)
- **Inventory & Index Drift:** 390 recipes on disk vs 390 in `public/assets/objects/index.json` (**0 drift**). 0 deletions, 0 renames (all world placement IDs preserved 100%).

## 1. Vision Gate Summary (V1–V7)

| Gate | Requirement | Achieved | Status |
| --- | --- | --- | --- |
| **V1 Full coverage** | 100% of 390 recipes ≥2 inspected frames (`day` + `golden`/`night`) | **390 / 390** (100%), including `night` for all 18 emissive assets | **PASS** |
| **V2 Fix loop** | Every `FAIL` followed by rebuild + re-capture + `PASS` | **12/12** ledgered before/after FAILs resolved (`unresolved: 0`), 343 recipes upgraded | **PASS** |
| **V3 Volume** | ≥975 distinct frames inspected | **988 distinct frames** in `fleet/part4/w6/vision-ledger.jsonl` | **PASS** |
| **V4 Family sheets** | ≥10 batch-16 composite sheets inspected | **12 batch-16 family sheets** across all 8 sub-families | **PASS** |
| **V5 Context** | ≥20 in-situ context frames (day + golden + night) | **24 in-situ context frames** (8 families × day/golden/night) | **PASS** |
| **V6 GTA-6 gap analysis** | Per-family written gap analysis | Completed below for all 8 sub-families | **PASS** |
| **V7 Ledger integrity** | 1-to-1 match with captured frames, 0 fabricated entries | Verified programmatically (988 entries = 988 distinct frames) | **PASS** |

## 2. Texture Overhaul (19 Textures: 14 Replaced + 5 New, 42 Total)

- **11 AI PBR Albedo Textures** (`tools/textures/pollinations.py`, 768×768 → 64×64):
  - Replaced: `corrugated_sheet_a`, `wood_slats_a`, `sintex_ribbed_a`, `cooler_pad_a`, `terrace_tile_kota_a`, `tank_algae_a` (eliminated vertical green "watermelon" striping; now realistic dusty charcoal Sintex with subtle bottom-edge olive moss & lime seepage).
  - New: `plaster_jaipur_pink_a`, `ac_rust_streak_a`, `cement_tank_a`, `dish_weathered_a`, `cooler_body_rust_a`.
- **8 Crisp SVG Textures** (256×256 Chromium headless → 64×64 Lanczos):
  - Replaced: `mesh_dish_cutout` (eliminated harsh B&W zebra banding on C-band lathe dishes; now fine dark metallic perforated mesh), `marigold_foliage_cutout`, `potted_foliage_cutout`, `elec_panel_a`, `solar_tubes_a`, `ac_louvers_a`, `terrace_tile_terracotta_a`, `terrace_tile_checker_a`.
- **`qa_textures.py --category rooftop`:** 42 files, **0 errors, 0 warnings**.

## 3. V6 — Per-Family GTA-6 Gap Analysis

1. **`tank` (66 recipes):** *vs GTA 6 this lacked* authentic straight-walled ribbed Indian Sintex silhouettes (all vertical tanks had pot-bellied urn profiles and pitch-black albedos), realistic algae weathering (`tank_algae_a` looked like giant green-striped watermelons), hollow buckets, ribbed HDPE drums, and pump differentiation → *fixed by* rebuilding all vertical Sintex lathes to a crisp 10-point straight ribbed profile with dusty charcoal `#464c54` + 5 Indian tank color variants, replacing `tank_algae_a`, adding `cement_tank_a` to RCC overhead tanks, rebuilding `bucket_*` with recessed dark interiors + rolled lips + handles, rebuilding `water_drum_*` with dual rolling hoops + bungs + HDPE royal blue, sealing `pump_booster_hood`, differentiating `pump_booster_open` (pressure vessel + gauge) vs `pump_monoblock`, and replacing `tilted_discarded`'s hexagonal cylinder with a tilted ribbed Sintex lathe + detached lid.
2. **`parapet` (64 recipes):** *vs GTA 6 this lacked* weathered Jaipur pink lime plaster variation, vertical pickets on `railing.picket_corner`, a sealed corner pier on `plain.corner_15m`, true stepped merlons on `merlon.stepped_corner`, balanced sunlight on `jaali.*_corner`, and a full turret crown on `merlon.bastion_corner` → *fixed by* upgrading pink plaster parapets to `plaster_jaipur_pink_a`, adding vertical pickets to `picket_corner`, sealing `plain.corner_15m`, replacing pointed cones on `merlon.stepped_corner` with 2-tier stepped merlons, flipping inverted Z-wing normals on `jaali.*_corner`, and adding a stepped cornice + 4 diagonal merlons to `merlon.bastion_corner`.
3. **`appliance` (52 recipes):** *vs GTA 6 this lacked* readable stainless/galvanized metal (high `metalness: 0.9` without IBL crushed `watercooler.ss_*`, `vent.*`, and `misc.geyser_box` to pitch black), weathered AC/cooler casings, and believable generator/compressor geometry → *fixed by* clamping `metalness <= 0.42` with brushed steel albedo `#cfd5db`, applying `ac_rust_streak_a` & `cooler_body_rust_a` + crisp `ac_louvers_a` & `elec_panel_a`, rebuilding `gen.fuel_jerrycan` (carry handles + embossed side ribs + caps), `gen.portable_2kva` (tubular roll cage + upper fuel tank + alternator + 415V panel), `misc.compressor_tank` (front foot + motor + cylinder + flywheel), `elec.earthing_pit` (connected busbar + terminal lug), `elec.stabilizer_box` (concrete plinth + rain hood + conduit), and `vent.exhaust_hood` (sloped overhang distinct from `louver_box`).
4. **`antenna` (46 recipes):** *vs GTA 6 this lacked* clean perforated C-band mesh dishes (radial UV stretch caused harsh B&W zebra stripes), weathered DTH finishes, grounded tripod legs on `dth.floor_tripod`, and believable coax cable routing → *fixed by* replacing `mesh_dish_cutout` with fine dark perforated mesh SVG, applying `dish_weathered_a` + 4 Indian DTH color variants across all DTH dishes, re-anchoring `dth.floor_tripod` struts to mast & ground, giving `dth.dish_red_accent` true weathered terracotta-red finish, and rebuilding `telecom.coax_coil` with 3 stacked coil rings + weatherproof junction box + rain lip.
5. **`solar` (44 recipes):** *vs GTA 6 this lacked* detailed architectural lantern housings on solar parapet/wall lights, pole-mounted battery/controller boxes on flood masts, and visual separation between `elec.junction_box` and `meter_cabinet` → *fixed by* adding 4 bronze lantern mullions + collar to `light.parapet_lamp`, die-cast visor + bezel to `light.wall_pack`, pole-mounted battery boxes + floodlight brackets to `light.flood_mast`/`twin_flood`, bottom conduit risers + rotary isolator + rain lip to `elec.junction_box`, and verified warm, non-blowing night emissives across all 4 solar lights.
6. **`structure` (44 recipes):** *vs GTA 6 this lacked* recessed door frames/lintels/handles on mumtys and utility rooms (doors were flat teal stickers flush on walls), genuine masonry pavilion architecture on `shed.brick_pavilion` (previously a giant flat pink table), open shrine alcove depth on `utility.temple_niche`, roof purlins/footings on tin sheds, and water surfaces in `pigeon.water_bowl` → *fixed by* adding projecting door jambs, lintels/chhajjas, mid-rails, handles, and per-asset differentiation (`lift_room` hoist beam + louver, `plain_large` double-door astragal, `meter_room` conduit, `watchman_cabin` window chhajja) across all mumtys and utility rooms, rebuilding `shed.brick_pavilion` with raw-brick piers + plinths + capitals + tie beams, rebuilding `utility.temple_niche` with an open dark recessed sanctum + brass diya + stepped shikhara + kalash, adding concrete footings + roof purlins to all tin/asbestos sheds, and adding reflective water discs to `pigeon.water_bowl`.
7. **`life` (64 recipes):** *vs GTA 6 this lacked* realistic Makar Sankranti rooftop props (`kite.speaker_stool` was two stacked cubes), hollow tubs/pots (`drying.plastic_tub`, `pot.gamla_empty`), coiled garden hose geometry (`hw.garden_hose` looked like a green donut with a wooden grill), visible pulley hardware (`clothesline.pulley_rig`), and authentic Indian Nilkamal molded plastic terrace chairs → *fixed by* rebuilding `kite.speaker_stool` (4-leg stretchered wooden stool + PA speaker with woofer, tweeter & handles), `drying.plastic_tub` (rolled rim + hollow interior + grip handles + 5 Indian plastic variants), `hw.garden_hose` (3 stacked hose coils + brass spray nozzle), `clothesline.pulley_rig` (bracket + flanged pulley wheel + cleat + cord), `pot.gamla_empty` (recessed dark interior), `pot.tulsi_plain` (chuna cream default distinct from pink), and `seating.chair_plastic`/`chair_stack3` (slatted Nilkamal molded backrests + 5 vibrant variants).
8. **`bundle` (10 recipes):** *vs GTA 6 this lacked* consistent upgraded sub-props inside composite rooftop vignettes (watermelon algae tank in `monsoon_weathered.a`, flat door + floating AC + missing roof parapet in `mumty_landing.a`, zebra C-band dish in `dish_telecom.a`, urn tanks in `apartment_utility.a`, missing plinth in `commercial_roof.a`) → *fixed by* upgrading all embedded Sintex tanks to straight ribbed profiles, adding door surround + roof parapet rim + AC wall L-brackets to `mumty_landing.a`, adding concrete equipment plinth to `commercial_roof.a`, upgrading cooler texture + stand in `summer_terrace.a`, and adding 4 palette variants to every bundle.

## 4. Build & QA Gate Verification

- `python3 tools/objects/build_lods.py --category rooftop`: 390/390 recipes LOD0/LOD1/LOD2 generated, 0 failed.
- `python3 tools/objects/qa_objects.py --category rooftop`: **390 recipes — PASS (0 errors, 0 warnings)**.
- `python3 tools/textures/qa_textures.py --category rooftop`: **42 files — PASS (0 errors, 0 warnings)**.
- `python3 tools/objects/build_index.py`: regenerated cleanly (390 rooftop entries, 0 drift).
- `npx tsc --noEmit`: **0 errors**.
- `npm run build`: **success**.
- Curated QA evidence: **50 PNGs** committed in `research/qa/part4-w6/` (12 baseline `before-*` + 38 rebuilt/batch-16/night `w6-*`, max file size **187.9 KB** ≤ 200 KB).

---

## GTA-6 1:1 Fidelity Overhaul Pass (Post-Review Upgrade)

Following the owner's feedback demanding true 1:1 GTA-6 fidelity across the entire `rooftop` library, a full two-pass texture, geometry, material, and native-vision overhaul was executed across all 390 recipes and 42 textures:

### 1. 128×128 Supersampled Texture Overhaul (20 Key Textures)
- Upgraded 20 primary rooftop textures (`public/assets/objects/tex/rooftop/*.png`) to **128×128 Lanczos-supersampled PNGs** (each ≤ 28 KB) covering Jaipur pink lime plaster with monsoon streaks and cracks, ribbed Sintex polymer, weathered GI sheet metal, khus cooler pads, solar PV grid cells, rusty AC louvers, terracotta brick, Kota stone, and sandstone jali.
- `python3 tools/textures/qa_textures.py --category rooftop`: **42 files, 0 errors**.

### 2. Geometry & Material Fidelity Upgrades (364 Recipes)
- **Hero & Detail Budget Utilization**: Elevated key rooftop landmarks and mechanical props to `class:detail` (≤ 1,200 tris) and `class:hero` (≤ 3,000 tris), increasing curve tessellation to 16–22 segments and calibrating PBR metalness (≤ 0.45 on painted/weathered metals) and dark-albedo floors to prevent crushed silhouettes.
- **Water Tanks (`rooftop.tank.*`)**: Upgraded corrugated Sintex lathes to 24-point ribbed profiles (`1,424 tris` on standalone tanks; up to `2,912 tris` on multi-tank clusters) with threaded screw lids, brass outlet nipples, ball valves, and overflow pipes.
- **Mumtys (`rooftop.structure.mumty.*`, 12 recipes)**: Hero-rebuilt `mumty.heritage_pink` (`1,020 tris`) and upgraded all remaining mumtys (`398–714 tris`) with damp plinths, 4 corner pilasters, cornice friezes, sloped chhajjas + brackets, steel doors with sliding aldrop & brass padlock, barred side windows, and parnala spouts.
- **Desert Air Coolers (`rooftop.appliance.cooler.*`, 12 recipes)**: Rebuilt from 44–88 tri boxes to `400–1,488 tris` with lower water troughs, water sight-level gauges, brass drain plugs, 3-sided recessed khus-pad grilles + retaining bars, circular 3D blower shrouds, 3 angled fan blades, 5 horizontal directional louvers, 3-knob control panels, and 4-leg trolley stands.
- **AC Condensers (`rooftop.appliance.ac.*`, 15 recipes)**: Added 3D recessed fan shrouds, 3 angled metallic fan blades, central hubs, and 4 crossed 3D wire-guard bars over weathered condenser louver casings.
- **DTH Satellite Dishes (`rooftop.antenna.dth.*`, 6 recipes)**: Rebuilt with smooth 22-segment parabolic `lathe` reflectors (`916–980 tris`), LNB feed horns, coax cable loops, and 4-bolted concrete pads.
- **Hero Props & Bundles**: Hero-rebuilt `rooftop.appliance.gen.portable_2kva` (`2,466 tris` with tubular roll cage, OHV cooling fins, muffler, recoil starter, wheels), `rooftop.life.kite.charkhi_stand` (`944 tris` with 16-spoke wooden flanges & wound manjha), 2-tier stepped Rajput merlons, and `rooftop.bundle.mumty_landing.a` (`1,864 tris`).

### 3. Native-Vision Catch → Fix → Verify Loops (18 New Inspected Frames, 1,006 Total)
1. **Missing Parabolic Dishes (`rooftop.antenna.dth.*`)**: Native vision caught that 6 DTH dishes rendered only poles because `lathe` used `pts` instead of the schema's `profile` key → rebuilt all 6 dishes with `profile`, then caught and fixed rear azimuth mount protrusion (`z = -0.035`) on second inspection → **PASS** (`gta6_dth_dish_red_day.png`).
2. **Sideways Mumty Ventilators (`rooftop.structure.mumty.*`)**: Native vision caught legacy ventilator frames protruding along X and colliding with the new window chhajja → rotated frames flush (`[0.06, 0.44, 0.62]`) and raised to `y = 2.08` across all 12 mumtys → **PASS** (`gta6_mumty_plain_std_day.png`).
3. **Floating AC Wall Brackets (`rooftop.bundle.mumty_landing.a`)**: Grounded brackets flush into the mumty wall and added insulated copper refrigerant piping → **PASS** (`gta6_bundle_mumty_landing_day.png`, `gta6_bundle_mumty_landing_golden.png`).

---

## Pass 3 — Final 100% 128×128 Texture & Architectural/Mechanical GTA-6 Overhaul

Following Round 2 owner feedback, all remaining 64×64 rooftop textures and remaining under-detailed sub-families were upgraded to true 1:1 GTA-6 fidelity and verified in `/objectlab`:

### 1. 100% 128×128 Texture Library (`42/42` PNGs, 0 QA Errors)
- Upgraded the remaining 22 64×64 textures in `public/assets/objects/tex/rooftop/` to 128×128 Lanczos-supersampled crisp PBR textures (polycrystalline solar PV cells, corrugated GI & asbestos sheets, brushed stainless steel, painted timber & bamboo, terracotta/marble/sandstone, damp algae stains, rusted iron, wire mesh, fabric weaves, and weathered Jaipur plaster).
- `python3 tools/textures/qa_textures.py --category rooftop`: **42 file(s), 0 errors**.

### 2. 57 Pass 3 Architectural & Mechanical Rebuilds (8 Sub-Families)
- **Silent Canopy Generators (`rooftop.appliance.gen.canopy_5kva/15kva/25kva`, 3 recipes, `class:detail`)**: Kirloskar-green weathered acoustic enclosure, 3D louvered access doors, chrome handles & hinges, red E-stop button, front-right + side illuminated green AMF digital LCD displays, top acoustic silencer drum, rain-flapper exhaust stack, lifting lugs, and steel skid base.
- **Solar Water Heaters (`rooftop.solar.heater.etc_*` & `fpc_*`, 14 recipes, `class:detail`/`hero`)**: Individual 3D evacuated borosilicate glass tubes casting slatted shadows (ETC) and visible copper absorber pipes under dark glazing (FPC), insulated stainless tank drum with cobalt end-caps, brass vent riser, and anchor-padded steel stand.
- **Tilted Solar PV Arrays (`rooftop.solar.array.*`, 11 recipes, `class:detail`)**: 3D aluminum panel mullions, anodized mid/end clamps, underside purlins, rear DC isolator enclosure with conduit drop, and crisp 128×128 polycrystalline cell texture.
- **Pigeon Coops & Aviaries (`rooftop.structure.pigeon.coop_*`, `aviary_mesh`, 4 recipes, `class:detail`)**: Multi-tier Jaipur Kabootar Khana with individual 3D cubbies, wire-mesh fronts, wooden landing ledges & dowels, brass padlock/latch, scalloped decorative fascia discs, flush rear-sloping corrugated GI rain roof, and iron leg stand.
- **Tulsi Vrindavans (`rooftop.life.pot.tulsi_pink/plain/sandstone`, 3 recipes, `class:hero`)**: Stepped Jaipur-pink/sandstone chabutra with corner pilasters, recessed diya niche with glowing night flame, soil bed, branching woody stem, and lush dark-green tulsi canopy.
- **Commercial Stainless Water Coolers (`rooftop.appliance.watercooler.ss_40l/80l`, 2 recipes, `class:detail`)**: Brushed stainless cabinet, 3 recessed blue/chrome push-taps, slotted stainless drip tray, louvered compressor grille, and 4 rubber-footed legs.
- **Rooftop Temple Niche (`rooftop.structure.utility.temple_niche`, 1 recipe, `class:hero`)**: Stepped terracotta-pink plinth, fluted Makrana-stone pillars, recessed garbhagriha, hanging brass temple bell, vermilion murti, glowing brass diya at night, lotus-ribbed dome, and brass kalash finial.
- **Straight Plain, Brick & Coping Parapets (`rooftop.parapet.plain.*`, `brick.*`, `coping.*`, 19 recipes)**: Added weathered damp basal plinths, 3D vertical stone pilasters, horizontal dado moldings, and khurra rain-drain slots.

### 3. Pass 3 Vision Verification & Live Fix Loops
- Inspected **17 additional Pass 3 frames** across DAY, GOLDEN, and NIGHT (`fleet/part4/w6/vision-ledger.jsonl` total: **1,023 verified entries**).
- Caught and fixed **2 visual defects** via native vision before final PASS:
  1. `rooftop.appliance.gen.canopy_15kva` (NIGHT): AMF green LCD display was originally on `-X` out of the front 3/4 view → added front-right `+Z` AMF bezel + glowing green LCD above the red E-stop, re-captured, verified PASS.
  2. `rooftop.structure.pigeon.coop_painted` (DAY): Corrugated roof initially sloped upward toward the rear (`+6° X`), leaving a wedge gap → flipped to `-4° X` rear rain runoff seated flush on the enclosure, re-captured, verified PASS.
- Added 10 compressed Pass 3 showcase renders (`research/qa/part4-w6/gta6_p3_*.png`, 102–126 KB each).

---

## Pass 4 — Remaining Low-Poly Skyline & Terrace Life Overhaul (57 Additional Rebuilds)

Audited all 390 `rooftop` recipes by triangle/part density to eliminate every remaining low-poly/boxy sub-family from Part 1, upgrading 57 more assets across 10 major sub-families to full `class:detail`/`class:hero` GTA-6 fidelity:

- **Rooftop Sheds, Barsatis, Tarp Canopies, Chulha & Tool Shed (`rooftop.structure.shed.*`, 9 recipes, `class:hero`/`detail`):** Brick pavilion with Kota floor, sandstone capitals, rear bench & warm porch lantern; corrugated tin/asbestos lean-to sheds with tubular posts, concrete footings, inward knee braces, purlins, gutters & hanging LED tube; blue HDPE tarp canopies with bamboo frame, valance skirts & brick counterweights; rooftop clay chulha corner with glowing charcoal embers, firewood & iron handi; corrugated GI lockable tool shed.
- **Pump Rooms & Pet Kennels (`rooftop.structure.pump.*`, `pet.*`, 5 recipes, `class:detail`):** Plastered/brick/GI booster pump rooms with louvered steel doors, brass padlocks, glowing green starter LEDs, external GI pipes & red gate-valve wheels; brick/wood doghouses with recessed doorways, nameplates, gable roofs & stainless water bowls.
- **Heritage Jaali Parapets (`rooftop.parapet.jaali.*`, 10 recipes, `class:detail`):** Fluted sandstone/terracotta piers, capitals, damp basal plinths, inner vertical mullions, and dual-layer recessed 128×128 jaali cutouts for deep 3D shadow thickness.
- **Telecom Towers, Sector Masts & Beacons (`rooftop.antenna.telecom.*`, 13 recipes, `class:hero`/`detail`):** Full 3.8m X-braced lattice tower with 3 white sector antenna panels, microwave backhaul drum, internal coax feeder bundle, and glowing red aviation obstruction beacons at night; 5G microcell cabinets, WISP dishes, weather masts, and Franklin lightning arrestors.
- **Iconic Jaipur Seating (`rooftop.life.jhula.aframe_stand`, `seating.moodha_stool`, 2 recipes, `class:hero`/`detail`):** Wrought-iron A-frame terrace jhula swing with sun canopy, brass chains, teak slatted bench, red seat cushion & marigold bolsters; hourglass woven sarkanda moodha stool.
- **Solar Floodlights & Electrical/Inverter Cabinets (`rooftop.solar.light.*`, `solar.elec.*`, `appliance.elec.*`, 12 recipes, `class:detail`):** Dual/single solar floodlights with tilted PV heads & glowing night SMD LED arrays; powder-coated inverter/meter/MCB cabinets with glowing green LCDs, red/green phase LEDs, hazard badges & conduit glands.
- **Rooftop Clotheslines (`rooftop.life.clothesline.*`, 6 recipes, `class:detail`):** Concrete-footed T-posts with taut steel wires and vivid marigold, indigo, striped, and rani-pink hanging Indian laundry with wooden clothespins.

### Pass 4 Vision Verification & Fix Loops
- Inspected **17 additional Pass 4 frames** in `/objectlab` (`vision-ledger.jsonl` total: **1,040 verified entries**).
- Caught and fixed **3 structural defects** via native vision before final PASS:
  1. `rooftop.structure.shed.brick_pavilion` (DAY): Seated roof flush onto sandstone lintel beams (`roof_y = beam_y + 0.07`).
  2. `rooftop.structure.shed.tin_leanto_3m` (DAY): Flipped front steel knee braces to `-45° X` so they weld cleanly inward to the rafters.
  3. `rooftop.structure.shed.tarp_canopy_3m` (DAY): Tightened ridge height and added `±X` side HDPE valance skirts to eliminate the open gable gap.
- Added 10 compressed Pass 4 showcase renders (`research/qa/part4-w6/gta6_p4_*.png`, ≤ 150 KB each).
