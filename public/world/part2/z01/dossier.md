# Zone Z01 — Nahargarh West Wilds: Handmade Authorship Dossier (Pass 3 — GTA-6 1:1 Master Edition)

- **Zone ID:** `z01` (`rect: [0, 0, 4, 4]`, 25 chunks `c0_0`–`c4_4`, 4.0 km²)
- **Real-World GPS Anchor:** 26.96397°N–26.98717°N, 75.78887°E–75.81489°E (Nahargarh Wildlife Sanctuary West / Beed Papad – Maila Bagh Leopard Safari & Papad ke Hanumanji – Hathni Kund Aravalli Trekking Corridor)
- **Theme Bible District:** District 5 — Aravalli Dust/Earth (buff sandstone, weathered gneiss/quartzite, laterite earth, dry-deciduous olive; zero Pink City plaster, zero urban street-lighting beyond off-grid dhani/checkpost solar & temple diyas)
- **Border Neighbors:** `z02` Upper Ridge Forest (East), `z06` Nahargarh Upper Ridge Forest (Southeast), `z09` Sikar Road Industrial West (South)
- **Research Grounding:** See `public/world/part2/z01/notes.md` for full real-world citations, elevation hydrology, and road centerline inventory.

---




<!-- COLUMN 0 -->

# Zone Z01 — Nahargarh West Wilds: Column 0 Master Dossier (`c0_0`–`c0_4`)

Column 0 forms the westernmost 400 m × 2,000 m piedmont and escarpment belt of Nahargarh West Wilds (`x ∈ [-4000, -3600]`, `z ∈ [-4000, -2000]`), rising from 66.3 m at the southwestern Beed Papad lowlands to 101.8 m along the eastern Aravalli quartzite spurs. Upgraded from Pass 2 (~210/chunk) to full GTA-6 1:1 wilderness density (**2,565 placements across 5 chunks**, averaging **513 per chunk**), every placement is bilinearly ground-snapped to `heightmap.bin`, collision-verified against all neighboring Column 1 chunks (`c1_0`–`c1_4`), and tagged with a 100% unique `why` string (**2,565/2,565 unique**). All 74 existing `roads.*` modules and stone-pitched check-dam bunds are preserved verbatim (100% G4 road coverage), and QA passes all gates (`G0`–`G6`) with **0 errors and 0 warnings**.

| Chunk | Total | Roads & Bunds | Hero Setpieces | Upper Canopy | Deadwood & Floor | Shrubs & Bamboo | Xerophytes | Groundcover & Riparian | Gneiss Crags | Trails & Waymarkers |
|-|-|-|-|-|-|-|-|-|-|-|
| `c0_0` | 510 | 0 | 0 | 109 | 54 | 91 | 50 | 88 | 73 | 45 |
| `c0_1` | 512 | 17 | 2 | 110 | 56 | 94 | 50 | 82 | 80 | 21 |
| `c0_2` | 518 | 33 | 14 | 98 | 47 | 78 | 43 | 110 | 71 | 24 |
| `c0_3` | 510 | 21 | 0 | 106 | 53 | 88 | 49 | 82 | 73 | 38 |
| `c0_4` | 515 | 3 | 30 | 105 | 49 | 84 | 45 | 104 | 72 | 23 |
| **Total** | **2,565** | **74** | **46** | **528** | **259** | **435** | **237** | **466** | **369** | **151** |

---

## `c0_0` — Deep Northwestern Aravalli Escarpment & Seasonal Nullah (`510 placements`)

Completely roadless (`0` procedural roads, `0` lights), `c0_0` (`x ∈ [-4000, -3600]`, `z ∈ [-4000, -3600]`, 81.4–101.2 m, max slope 19.6°) captures raw, undisturbed Nahargarh foothill wilderness.

- **Winding Ridge-to-Nullah Trekking Trails (`45 placements`):** Two organic footpaths weave across the block without mechanical spacing—a main diagonal trek climbing from the 82 m NW Alluvial Drainage Hollow (`-3955, -3935`) through the Central-East Quartzite Ravine Notch to the 101 m SE Quartzite Crag Spur (`-3650, -3635`), plus a northern ridge-line spur to the Mid-North Ochre Boulder Knoll (`-3710, -3955`). Composed of `vegetation.rock.stepping_path`, `vegetation.rock.stepping_single`, `theme.floor.earth.dry_dusty`, and `vegetation.pebble.cobble_sand`, punctuated by trailside `vegetation.rock.stacked_cairn` and `vegetation.rock.stacked_sacred` waymarkers.
- **6-Layer Dry-Deciduous Stratification:**
  1. *Upper Canopy (`109`)*: Moisture-loving `arjuna`, `jamun`, `peepal`, and `date_palm` anchor the 81–88 m northwest drainage hollow, transitioning uphill to drought-hardy `kikar`, `neem`, and crooked `sheesham` across the 90–98 m piedmont swells.
  2. *Deadwood & Forest Floor (`54`)*: Skeletal snags (`dead.skeletal_a/b`), fallen logs (`broken.fallen_log_a`, `uprooted`), exposed bank root tangles (`treebase.roots_bank_tangle`), and `litter.twigs_and_leaves` / `neem_circle` cluster naturally around canopy edges.
  3. *Thorny Shrubs & Bamboo (`91`)*: `bush.ber_thorny`, `thorny_scrub`, `sprawling_thicket`, `lantana.*`, and `bamboo.dry_clump` form dense leopard stalking cover along mid-slope ravines.
  4. *Xerophytes (`50`)*: `cactus.thor_cluster`, `thor_hedge`, `prickly_cluster`, `agave.*`, and `aloe.*` colonize sun-baked south- and west-facing talus benches.
  5. *Groundcover & Riparian (`88`)*: `grass.dry_patch`, `tall_wild`, `trampled_sparse`, `mound.red_earth_mound`, and `gravel_sand_mix`, shifting to `sarkanda_dry` and `mound.silt_wet` in seasonal pockets.
  6. *Gneiss Crags & Geology (`73`)*: `boulder_large_aravalli`, `boulder_crag_3m`, `boulder_hillock`, `boulder_split_pair`, `boulder_angular`, and `rubble_pile` crown the steep eastern escarpment.

## `c0_1` — 18th-Century Hillside Chhatri Ruin & Western Gravel Feeder (`512 placements`)

Spanning 85.7–101.8 m (max slope 14.5°), `c0_1` (`x ∈ [-4000, -3600]`, `z ∈ [-3600, -3200]`) pairs a real 139 m western gravel feeder (`rd0`) with an atmospheric Rajput-era hilltop ruin.

- **Preserved Road Corridor (`17 placements`, 15/15 G4 samples = 100%):** All 11 `roads.seg.service_5m_10m_gravel` / `1l_10m_gravel_shoulder` modules and 6 roadside guard stones entering at `(-3996.6, -3300.4)` and terminating at `(-3874.2, -3351.9)` are preserved verbatim with unique, location-specific `why` descriptions.
- **Hero Setpiece — Abandoned 18th-Century Stone Chhatri Ruin (`x ≈ -3885.2, z ≈ -3408.6`, ~94 m):** Perched atop the prominent western gneiss knoll overlooking the gravel feeder terminus, an aged ochre `heritage.chhatri.cenotaph.plinth.a` supports a four-pillared `heritage.chhatri.dome4.b` (precision-stacked with zero AABB overlap and valid `sits_on` registration). Four `vegetation.rock.rubble_pile` debris fans, three `vegetation.creeper.dry_vine_tangle` mats, a votive `stacked_sacred` marker, jagged `boulder_crag_3m` / `boulder_split_pair` ledges, a wind-sculpted `peepal.winter_sparse`, and a skeletal snag complete the ruin's silhouette.
- **Chhatri Ridge Ascent Footpath (`21 placements`):** Branches north from the `rd0` gravel turnaround (`-3872, -3362`), climbs past the cenotaph ruin, and continues northeast across the gravel terrace toward `c0_0` (`-3740, -3575`).
- **6-Layer Ecology (`472 placements`):** 110 upper canopy trees, 56 deadwood/floor items, 94 thorny shrubs/creepers/bamboo, 50 xerophytes, 82 groundcover patches, and 80 gneiss boulders stratified from the 86 m NW sandy basin to the 101 m eastern quartzite foothill nose.

## `c0_2` — West Safari Track Leopard Waterhole, Check-Dam Kund & Machan Viewpoint (`518 placements`)

Crossing `c0_2` (`x ∈ [-4000, -3600]`, `z ∈ [-3200, -2800]`, 80.8–97.3 m) diagonally, the Beed Papad jeep safari track (`rd0`) anchors the reserve's premier wildlife viewing stop.

- **Preserved Road & Check-Dam Infrastructure (`33 placements`, 32/32 G4 samples = 100%):** All 23 `roads.seg.1l_10m_gravel_shoulder` / `1l_5m_plain` safari track segments (`-3854.9, -2802.6` to `-3601.2, -2901.5`), 7 roadside guard stones/culverts, and the 3 dry-laid `roads.side.embankment_stone_pitching_5m` check-dam bunds at `(-3932.6, -2858.1)` remain untouched.
- **Hero Setpiece — Leopard Waterhole, Check-Dam Kund & Machan Viewpoint (`x ≈ -3955..-3860, z ≈ -2885..-2825`):**
  - *Stone-Stepped Catchment Basin:* `heritage.water.kund.wall.a`, `heritage.water.kund.entry.a`, `heritage.water.kund.spout.gomukh.a`, `heritage.water.baoli.steps.straight.a`, and `heritage.water.baoli.landing.a` frame the impounded basin beside the existing stone-pitched bunds.
  - *Riparian Micro-Habitat:* Dense concentric ring of `boulder_mossy`, `moss.rock_cap`, `moss.shaded_carpet`, `reed.sarkanda_green`, `reed.river_reeds`, and `mound.silt_wet` beneath mature `arjuna.buttressed`, `arjuna.broad`, `jamun.broad`, `jamun.avenue`, `date_palm.triple_oasis`, and `peepal.mature`.
  - *Machan Safari Viewing Shelter:* On the slightly elevated eastern bank (`-3910.6, -2848.1`), a `rooftop.structure.shed.brick_pavilion` and `rooftop.structure.shed.tin_leanto_3m` shelter two `furniture.bench.dhaba_plank_worn` viewing planks, flanked by `street.bench.stone.slab.e/a` rest benches and a `street.road.direction.c` forest-green trail signpost.
  - *Safari Jeep Gravel Pull-Out:* At `(-3864.5, -2831.5)` clear of the main track, a `vehicles.car.jeep.softtop.a` (`desert_sand`) rests on a compacted `pebble.dusty_gravel` and `theme.floor.earth.dry_dusty` pull-out marked by a `street.road.milestone.d` track stone.
- **Northern Ridge Loop Trail & 6-Layer Ecology:** A 24-piece stepping-stone loop heads north from the waterhole into the arid kikar sand-drift terrace (`-3790, -3155`), framed by 98 canopy trees, 47 deadwood pieces, 78 shrubs/bamboo, 43 xerophytes, 110 groundcover/riparian placements, and 71 quartzite crags.

## `c0_3` — Beed Papad Safari Entry Corridor, Dry Nullah & Foothill Footpaths (`510 placements`)

Linking the western sanctuary boundary (`-4000, -2664.7`) northeast to `c0_2` (`-3858.0, -2800.0`), `c0_3` (`x ∈ [-4000, -3600]`, `z ∈ [-2800, -2400]`, 72.2–91.4 m) transitions from alluvial lowlands to rugged quartzite spurs.

- **Preserved Road Corridor (`21 placements`, 21/21 G4 samples = 100%):** All 15 `roads.seg.1l_10m_gravel_shoulder` / `1l_5m_plain` modules and 6 guard stones/culverts along `rd0` are preserved verbatim with distinct micro-topographic `why` tags.
- **Dual Footpath Network (`38 placements`):** A wildlife tracking trail forks east from the safari track (`-3920, -2710`) across the North-Central Dry Wash Thicket up to the 90 m NE Quartzite Foothill Spur (`-3665, -2615`), while a southern connecting footpath (`-3850, -2670` to `-3842, -2412`) links the safari track directly down to the `c0_4` West Gate checkpost. Both use organic stepping stones, dusty earth, cobble-sand aprons, and stacked cairn/sacred waymarkers.
- **6-Layer Ecology (`451 placements`):** 106 upper canopy trees (riparian `arjuna`/`jamun`/`date_palm` in the 72–79 m SW alluvial basin; `kikar`/`neem`/`sheesham` on the 79–85 m red-earth savanna), 53 deadwood/forest-floor items, 88 thorny shrubs/bamboo, 49 xerophytes, 82 groundcover patches, and 73 gneiss boulders along the NE spur.

## `c0_4` — Beed Papad Leopard Safari West Gate, Forest Checkpost & SW Johad Oasis (`515 placements`)

Descending to Column 0's lowest terrain (66.3–84.5 m, max slope 15.4°), `c0_4` (`x ∈ [-4000, -3600]`, `z ∈ [-2400, -2000]`) anchors the southern entrance to Nahargarh West Wilds while keeping all deep-forest terrain completely unlit.

- **Preserved Check-Dam Bunds (`3 placements`):** The 3 `roads.side.embankment_stone_pitching_5m` masonry bunds at `(-3936.5, -2077.9)` remain verbatim, now surrounded by an enriched southwest johad oasis of `arjuna.buttressed`, `jamun.broad`, `date_palm.triple_oasis`, `sarkanda_green`, `river_reeds`, `mound.silt_wet`, `boulder_mossy`, and `moss.rock_cap`.
- **Hero Setpiece — Beed Papad Leopard Safari West Gate & Forest Checkpost (`x ≈ -3848..-3808, z ≈ -2242..-2208`, ~74–76 m):**
  - *Gate & Checkpost Architecture:* `street.traffic.boom.a` (`safety_orange_housing`) spans the dusty gravel lane, flanked by a `street.misc.cabin.d` (`civic_green_white`) Forest Dept ticket/permit cabin, a `street.misc.cabin.a` (`silver_green`) ranger guard kiosk, and 6 low dry-laid `walls_gates.wall.stone_rubble.*` wing walls.
  - *Official Signage & Wayfinding:* `signage.wallart.welcome.a`, `signage.wallart.map.milestone.a`, `signage.wallart.map.park.a`, `signage.poster.noticeboard.a` (`green_rwa`), `signage.reg.traffic.cattle.a`, `street.road.milestone.b`, and `street.road.direction.c` (`heritage_forest_green`).
  - *Visitor Amenities & Safari Fleet:* `street.utility.pyau.h` (Jaipur sandstone pyau) + `street.utility.pyau.a` (terracotta matka stand), three `street.bench.stone.slab.a/b/d` waiting benches, and three parked safari jeeps (`vehicles.car.jeep.thar.open.a` in `army_olive`, `vehicles.car.jeep.open.a` in `desert_sand`, and `vehicles.car.jeep.softtop.a` in `thar_black`).
  - *Off-Grid Checkpost Solar Power (zero lights in the forest):* One `rooftop.solar.light.flood_mast` and one `rooftop.solar.panel.pole_mount` strictly inside the checkpost compound.
  - *Roadside Peepal Shrine:* Beneath a grand `vegetation.tree.peepal.sacred_hero` on the southwest forecourt (`-3843.5, -2213.0`), an ochre `street.misc.shrine.b` is accompanied by `vegetation.tulsi.jaipur_sandstone_hero`, `vegetation.tulsi.terracotta_classic`, and three earthen `lights.festive.diya.clay.a` lamps.
- **Patrol & Oasis Footpaths + 6-Layer Ecology:** Two stepping-stone trails connect the West Gate north to `c0_3` (`-3842, -2390`) and southwest to the johad oasis (`-3924, -2098`), embedded within 105 canopy trees, 49 deadwood/floor elements, 84 thorny shrubs/bamboo, 45 xerophytes, 104 groundcover/riparian placements, and 72 Aravalli boulders.



<!-- COLUMN 1 -->

# Zone Z01 (Nahargarh West Wilds) — Column 1 GTA-6 Pass 3 Dossier (`c1_0` – `c1_4`)

**Zone:** `z01` — Nahargarh West Wilds  
**Column Scope:** Column 1 (`x ∈ [-3600, -3200]`, `z ∈ [-4000, -2000]`) — 5 chunks (`c1_0`, `c1_1`, `c1_2`, `c1_3`, `c1_4`)  
**Pass 3 Density Upgrade:** 2,560 total placements across Column 1 (506–518 per chunk; 2.33× Pass 2's 1,100 baseline)  
**Provenance & Integrity:** 50/50 existing `roads.*` placements preserved verbatim (`c1_2`: 47, `c1_3`: 3; 100% G4 road coverage), 2,560/2,560 unique `why` strings (min 59 chars), 0 streetlights in forest, 0 AABB overlaps (>2 cm) including cross-chunk borders with `c0_*` and `c2_*`, exact bilinear `heightmap.bin` ground snapping (`[-0.015, +0.28] m`), all scales strictly in `[0.86, 1.14]`.

---

## Column 1 Placement Summary

| Chunk | Bounds (`x`, `z`) | Elevation Range | Total | Canopy Trees | Deadwood / Roots / Litter | Scrub / Bamboo / Vines | Cactus / Agave | Grass / Reeds / Mounds | Rocks / Scree / Trails | Heritage | Roads | Pastoral / Props |
|-|-|-|-|-|-|-|-|-|-|-|-|-|
| `c1_0` | `-3600..-3200`, `-4000..-3600` | 86.9–168.5 m | **506** | 101 | 67 | 91 | 62 | 77 | 108 | 0 | 0 | 0 |
| `c1_1` | `-3600..-3200`, `-3600..-3200` | 90.5–168.0 m | **512** | 102 | 64 | 87 | 59 | 82 | 111 | 4 | 3 | 0 |
| `c1_2` | `-3600..-3200`, `-3200..-2800` | 88.9–122.5 m | **518** | 101 | 61 | 83 | 52 | 79 | 95 | 0 | 47 | 0 |
| `c1_3` | `-3600..-3200`, `-2800..-2400` | 80.6–99.7 m | **514** | 101 | 60 | 85 | 52 | 82 | 114 | 14 | 3 | 3 |
| `c1_4` | `-3600..-3200`, `-2400..-2000` | 73.8–95.0 m | **510** | 106 | 63 | 91 | 54 | 91 | 75 | 5 | 0 | 25 |
| **Total** | **400 m × 2,000 m** | **73.8–168.5 m** | **2,560** | **511** | **315** | **437** | **279** | **411** | **503** | **23** | **53** | **28** |

---

## `c1_0` — Northern Aravalli Escarpment & Dry-Deciduous Basin (506 placements)

- **Topography & Ecological Role:** Anchors the northwestern wilderness corner of Nahargarh West Wilds, plunging from a sheer 168.5 m quartzite escarpment on the eastern border (`-3210, -3610`) down to an 86.9 m dry-deciduous drainage floor along the western flank (`-3590, -3770`).
- **6-Layer Wilderness Composition:** Heavy exposed gneiss/quartzite crags (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`) and talus rubble dominate the >125 m eastern cliff wall, paired with sun-stressed `thor_cluster`, `prickly_cluster`, and wild `agave` pockets on steep ledges. Lower western basins shift to clustered groves of `kikar`, `neem`, `peepal`, `sheesham`, and `amaltas` underlaid by fallen logs (`fallen_log_a`, `uprooted`, `skeletal_a`), exposed buttress roots, leaf-litter circles, thorny `ber` scrub, and dry `sarkanda` savanna grass.
- **Trail Continuity:** The northernmost leg of the winding Aravalli game-and-herder footpath enters from `c1_1` at `(-3428, -3655)` and snakes northward to `(-3438, -3915)` via alternating quartzite `stepping_path` slabs, worn `stepping_single` stones, `dry_dusty` earth patches, and `dusty_gravel` scatter.

---

## `c1_1` — Seasonal Nullah Stone Check-Dam Catchment (512 placements)

- **Hero Setpiece (`(-3448, -3472)`, 90.5–92.5 m):** Positioned directly across the lowest seasonal drainage trough in `c1_1`, a three-segment curved stone-pitched check-dam bund (`roads.side.embankment_stone_pitching_5m` in `rocky_aravalli`, `dry_rajasthan_ochre`, and `monsoon_greenish`) impounds monsoon hill runoff. Upstream of the weir sit twin weathered sandstone catchment walls (`heritage.water.kund.wall.a`), arched entry steps (`heritage.water.kund.entry.a`), and a carved hillside seep spout (`heritage.water.kund.spout.gomukh.a`).
- **Riparian Micro-Biome:** Moisture-loving `vegetation.tree.arjuna.buttressed`, `arjuna.tall`, `arjuna.broad`, and `jamun` canopies frame the catchment basin. Beneath them, lush `vegetation.reed.sarkanda_green`, `river_reeds`, dark `mound.silt_wet` drawdown shoals, `moss.rock_cap` cushions, and `boulder_mossy` spillway rocks establish a crisp ecological contrast against the parched 168.0 m northeast cliff nose (`-3210, -3590`).
- **Footpath Junction:** The northbound footpath descends from `c1_2` directly to the check-dam basin at `(-3448, -3456)` before continuing north toward `c1_0`.

---

## `c1_2` — Beed Papad Safari Track Corridor & Nalla Crossing (518 placements)

- **100% Preserved Road Corridor:** All 47 original `roads.*` placements along the Beed Papad safari track (`rd0`, traversing `x = -3598.8..-3201.4`, `z = -2900.5..-2836.1`) are preserved with exact coordinates, rotations, scales, variants, and `src` tags (44/44 G4 road samples covered at 100%). Every non-road placement maintains a clean >=4.6 m clearance from the active track centerline.
- **Landscape Framing:** North of the jeep track, terrain climbs toward a 122.5 m rocky shoulder (`-3210, -3190`) populated with gnarled `kikar`, `pilkhan`, dry `bamboo` clumps, `lantana` banks, and fractured boulders; south of the track, gentler 89–97 m slopes transition into open acacia savanna and red-earth erosion mounds.
- **Cross-Track Trail Link:** The continuous Column 1 Aravalli footpath approaches from `c1_3` at `(-3388, -2830)`, crosses the safari track cleanly without encroaching on the carriageway, and resumes north from `(-3392, -2915)` up toward `c1_1`'s check-dam.

---

## `c1_3` — Nahargarh West Outer Ruined Watch-Bastion & Ancient Ridge Chhatri (514 placements)

- **Hero Setpiece (`(-3312, -2552)`, 99.7 m Ridge Crest):** Crowning the dominant central-east rocky crest of `c1_3`, this 18th-century Sawai Jai Singh II outer perimeter ruin centers on an intact round watch-bastion (`heritage.fort.bastion.round.full.a`) paired with a collapsed northern drum (`heritage.fort.bastion.round.base.a`). Three weathered curtain wall runs (`heritage.fort.wall.section.a` ×3 plus `wall.section.b`) follow the ridge spine, topped with surviving kangura battlements (`merlon.run.a`, `merlon.run.b`, `merlon.corner.a`, `merlon.run.short.a`) and served by a broad southwest stone garrison ramp (`heritage.fort.ramp.slope.a`).
- **Sentinel Chhatri & Overlook:** On the southeastern ridge knob (`-3292.4, -2536.2`), a four-pillared Rajput hilltop cenotaph (`heritage.chhatri.dome4.a`) and sandstone sentry box (`heritage.fort.sentry.box.a`) overlook Sikar Road and the western wilds, furnished with two hand-dressed stone slab benches (`street.bench.stone.slab.a`, `slab.e`), three sacred pilgrim cairns (`vegetation.rock.stacked_sacred`), a solitary earthen diya (`decor.diya.terracotta_single`), collapsed rubble talus (`rubble_pile`), dry climbing vines (`dry_vine_tangle`), and a juvenile wall-rooting peepal.
- **Pilgrim Approach & Preserved Western Johad:** Eighteen switchback quartzite steps (`stepping_path` and `stepping_single`) climb from the southwest saddle `(-3368, -2498)` directly to the bastion ramp. On the western edge (`-3554, -2582`), all 3 existing stone-pitched johad check-dam segments are preserved verbatim and enriched with buff-sandstone ghat steps, `sarkanda_green`, `river_reeds`, `silt_wet`, and riparian `arjuna`/`jamun` trees.

---

## `c1_4` — Western Foothill Pastoral Gochar, Cattle Watering Baoli & Herder Rest Stop (510 placements)

- **Hero Pastoral Hub (`(-3392, -2108)`, 76–86 m Foothill Clearing):** Anchored along the southern foothill margin bordering the Sikar Road plain, a massive sacred peepal (`vegetation.tree.peepal.sacred_hero`) shades a living Rajasthani gochar rest stop. Three woven herder cots (`furniture.charpai.rural_weathered` ×2, `khaat_jute_rope` ×1) sit cleanly around the canopy drip-line beside a sloped canvas shade shelter (`soft_cloth.canopy.tarp_sloped.a`) and an active tea hearth (`kitchen_bath.gas.chulha_mud_single.a`, `handi_clay_earthen.a`, `kettle_chai_sooty.a`).
- **Cattle Watering Baoli & Fodder Yard:** Twenty metres west of the peepal, an open stone draw-well (`heritage.water.well.open.a`) and stepped masonry baoli (`baoli.steps.straight.a`, `baoli.archwall.a`, `baoli.landing.a`, `baoli.corner.tower.a`) feed twin long sandstone cattle troughs (`micro_details.plumbing.spout.stone_trough.long` ×2) alongside a PHED blue handpump (`street.utility.handpump.a`) and damp mossy runoff puddle. East of the clearing stand three tall conical bajra-fodder stacks (`vegetation.straw.bonga_stack` ×3), two loose `fodder_heap` piles, and a tied `bale_stack`, with an unladen `vehicles.camel.cart.a` and hay-laden `vehicles.bullock.cart.hay.a` parked on the haulage edge.
- **Bhairuji Shrine & Plain Threshold:** North of the well sits a sindoor-anointed Bhairuji wayside shrine (`street.misc.shrine.c`) lit solely by faint earthen oil lamps (`decor.diya.terracotta_single` ×2 and `akhand_jyoti` — zero streetlights anywhere in Column 1), flanked by marigold bushes. At the southern plain entrance, PMGSY and district milestones (`street.road.milestone.d`, `milestone.c`) and a dusty `signage.reg.traffic.cattle.a` warning sign mark the transition from wilderness gochar to the Sikar Road plain.



<!-- COLUMN 2 -->

# Zone Z01 — Nahargarh West Wilds: Column 2 Dossier (`c2_0` – `c2_4`)

**Pass 3 (GTA-6 1:1 Master Density Upgrade)**
- **Column Bounds:** `x ∈ [-3200, -2800]`, `z ∈ [-4000, -2000]` (5 chunks, `400 m × 400 m` each)
- **Total Placements:** **2,595** (up from 1,143 in Pass 2 — **+127% density**, 505–545 per chunk)
- **QA Gate Status (`qa_zones.py --zone z01`):** **PASS — 0 errors, 0 warnings** across G0–G6
- **`why` Uniqueness:** **2,595 / 2,595 (100.0%)** unique, location-anchored rationale strings
- **Road Preservation:** All **122** `roads.*` placements across `c2_2` (16), `c2_3` (38), and `c2_4` (68) preserved verbatim (`pos`, `rotY`, `scale`, `ref`, `variant`, `src`), maintaining **100% G4 road coverage** and an intact `c2_4` southern border stitch to `z09` at `z = -2000.2`.
- **Procedural Building Coverage (G2):** **100.0%** (`b0` preserved in both `c2_0` and `c2_4`).

---

## Column 2 Summary Table

| Chunk | Z Bounds | Elevation | Total | Vegetation (6-Layer) | Roads (Preserved) | Non-Veg / Non-Road | Hero Setpiece / Focus |
|-|-|-|-|-|-|-|-|
| `c2_0` | `[-4000, -3600]` | 124.7–229.7 m | **510** | 475 | 0 | 35 | Shikar Oudi Royal Hunting Lookout (`b0`) + Ridge Trekking Trail |
| `c2_1` | `[-3600, -3200]` | 107.7–229.7 m | **505** | 503 | 0 | 2 | Central Nahargarh West Ridges, Saddle Bhairav Shrine & Footpath |
| `c2_2` | `[-3200, -2800]` | 96.9–203.9 m | **520** | 474 | 16 | 30 | **Hidden Aravalli Step-Kund & Van-Devi Jungle Shrine** + Riparian Oasis |
| `c2_3` | `[-2800, -2400]` | 72.0–168.0 m | **515** | 459 | 38 | 18 | Safari Corridor, Foothill Check-Dam Crossing & Wayside Devi Shrine |
| `c2_4` | `[-2400, -2000]` | 65.5–94.7 m | **545** | 351 | 68 | 126 | **Beed Papad Dhani Grand Homestead (`b0`)** + z09 Border Stitch |
| **Total** | `[-4000, -2000]` | 65.5–229.7 m | **2,595** | **2,262** | **122** | **211** | Full 5-chunk Aravalli Wilderness & Heritage Spine |

---

## Per-Chunk Design & Verification Notes

### `c2_0` — Shikar Oudi Hunting Lookout & Northern Escarpment (510 placements)
- **Procedural Footprint (`b0`):** Preserved `heritage.fort.bastion.square.base.a` (`buff_sandstone`) at `(-2809.3, 148.452, -3886.3)` with `src: "b0"` (100% G2 coverage), crowned by `heritage.fort.watchtower.top.a` and flanked by the existing Kachhwaha hunting baradari, domed chhatri, fort gate, sandstone ashlar and Aravalli rubble perimeter walls, covered well, stone watering trough, and Commander Jeep.
- **Pass 3 Enrichments:** Added a wayside Aravalli Hanuman shrine (`heritage.temple.shrine.small.b`) guarding the spur approach, a forest-guard jute charpai (`furniture.charpai.khaat_jute_rope`), an earthen water matka on an iron stand (`kitchen_bath.storage.matka_set_stand_ladle.a`), a brass kerosene storm lantern (`lights.festive.lantern.kerosene.a`), and a courtyard terracotta diya (`decor.diya.terracotta_single`).
- **Ridge Trekking Trail & 6-Layer Ecology:** Laid a 14-waypoint cairn and stepping-stone footpath (`vegetation.rock.stacked_cairn`, `vegetation.rock.stepping_path`) descending westward from Shikar Oudi toward `(-3119, -3736)`. Stratified 475 vegetation placements across dry ridge-crest kikar/gnarled neem/thor cactus/gneiss crags above 175 m and denser valley sheesham/arjuna/bamboo pockets below 140 m.

### `c2_1` — Central Nahargarh West Ridges & Ravine Spine (505 placements)
- **Topography & Character:** Pure roadless Aravalli wilderness sweeping from a 229.7 m eastern quartzite crest down into a 107.7 m western ravine.
- **Saddle Shrine & Trekking Path:** Built a 15-waypoint north–south ridge trekking corridor connecting the Shikar Oudi ridge down toward the `c2_2` kund basin, anchored at the mid-chunk saddle `(-2982, -3424)` by a sindoor-anointed hilltop Bhairav stone shrine (`street.misc.shrine.c`), votive stacked stones (`vegetation.rock.stacked_sacred`), a terracotta trekker diya, and a wind-sculpted shade peepal.
- **6-Layer Wilderness:** 503 layered natural placements balancing crooked kikar, gnarled neem, and spreading sheesham canopy; storm-snapped logs, dead snags, and eroded stumps; thorny ber and lantana scrub; arching bamboo in the western low-elevation hollow; candelabra thor cactus and agave on rocky ledges; dry savanna grasses and red-earth sheetwash mounds; and 3 m gneiss crag outcrops.

### `c2_2` — Hidden Aravalli Step-Kund & Jungle Shrine (520 placements)
- **Hero Setpiece (`-3055, -2890`, 111.9 m natural basin):** Built a sunken historic sandstone catchment tank rotated 17° off-axis to eliminate grid alignment (G6c safe):
  - **Catchment Architecture:** `heritage.water.kund.entry.a`, four `heritage.water.kund.wall.a` basin embankments, `heritage.water.baoli.archwall.a`, `heritage.water.kund.spout.gomukh.a`, twin `heritage.water.baoli.corner.tower.a` turrets, criss-cross and straight baoli steps (`heritage.water.baoli.steps.criss.a`, `steps.straight.a`), `heritage.water.baoli.landing.a`, `heritage.water.ghat.steps.a`, and `heritage.water.ghat.platform.a`.
  - **Pavilions & Jungle Shrine:** `heritage.chhatri.garden.bench.a` and `heritage.water.ghat.chhatri.a` overlooking the basin; eastern Van-Devi and Bhairav shrines (`heritage.temple.shrine.small.a`, `small.b`), teak bell frame (`heritage.temple.bell.frame.a`), sandstone deep-stambh (`heritage.temple.deep.stambh.b`), five-tier brass deepstambh (`decor.diya.deepstambh_five_tier`), riverside Shiva lingam chabutra (`street.misc.shrine.g`), and four terracotta diyas.
  - **Riparian Oasis & Footpath:** Framed by `vegetation.tree.peepal.sacred_hero`, `peepal.mature`, `arjuna.buttressed`, `arjuna.broad`, `arjuna.tall`, `jamun.broad`, arching bamboo, mossy boulders (`vegetation.rock.boulder_mossy`), and river/sarkanda reeds, linked down to the gravel safari track via a 16-stone winding footpath (`vegetation.rock.stepping_path`, `stepping_single`).
- **Safari Track & Roadside Furniture:** Preserved all 16 `roads.*` placements (100% G4 coverage, 18/18 samples) and added cattle-crossing caution signage (`signage.reg.traffic.cattle.a`), weathered MDR milestone (`street.road.milestone.c`), and dressed sandstone guard stones (`street.road.guardstone.e`, `a`).

### `c2_3` — Safari Corridor & Foothill Check-Dam Crossing (515 placements)
- **Check-Dam Crossing (`-2942, -2547`):** Preserved the existing sandstone check-dam wall and ghat steps, expanding the seasonal nullah crossing with a sandstone apron landing (`heritage.water.ghat.platform.a`), a wayside Devi shrine (`street.misc.shrine.b`) with a red clay diya under an overarching `vegetation.tree.peepal.sacred_hero`, a riparian `vegetation.tree.arjuna.buttressed`, mossy bank boulders, and river reeds.
- **Road Corridor & Signage:** Preserved all 38 `roads.*` placements verbatim (100% G4 coverage, 45/45 samples), flanked by 14 roadside cattle caution signs, rural milestones, and embankment guard stones offset cleanly outside the drivable carriageway.
- **Foothill Wilderness:** 459 stratified vegetation placements transitioning from 168 m northeastern crags down into 72 m valley savanna and bamboo drainage pockets.

### `c2_4` — Beed Papad Dhani Grand Homestead & Southern z09 Stitch (545 placements)
- **Hero Setpiece (126 non-veg / non-road compound pieces around `b0` at `-2839.4, 70.805, -2388.5`):**
  - **Architectural Compound:** Preserved primary ochre-sandstone dwelling (`rooftop.structure.shed.brick_pavilion`, `src: "b0"`, 100% G2 coverage), adjoining sleeping wing, bajra grain storehouse, mud-plaster kitchen shelter, outdoor monsoon chulha nook, asbestos porch, corrugated GI cattle shade sheds, brick borewell pump room, pigeon coop, brick doghouse, lime-white and Aravalli rubble compound walls, arched teak haveli gate, woven bamboo livestock paddock fences, and pedestrian wicket gate.
  - **Courtyard Paving & Wall Craft:** Non-overlapping `theme.floor.mud.straw_dried` and `theme.floor.cobble.sandstone` courtyard pads; rustic dressed stone door frames (`doors.frame.stone.rustic_dressed`); open-shuttered arched windows (`windows.arch.shuttered_open.a`); sloped sandstone rain chajjas (`windows.chajja.sandstone.sloped`); and traditional white-chalk & geru Mandana courtyard wallart (`signage.wallart.mandana.a`).
  - **Domestic, Kitchen & Verandah Life:** `micro_details.bundle.chulha_kitchen_wall.a`, twin-burner mud chulha (`kitchen_bath.gas.chulha_mud_double.a`), clay handi, mitti tawa, stone khalbatta mortar, 10 kg steel atta drum, water matkas (stand+ladle, wet-cloth wrapped, large), grooved sandstone washing stone, bamboo tokri baskets, galvanized steel baltis; varied charpais (`rural_weathered`, `khaat_jute_rope`, `dressed_gadda_bolster`, `bamboo_rope_summer`, `niwar_colorful`, `standing_wall_lean`); folded striped charpai bedding (`soft_cloth.bedding.sheet_charpai.a`) and terracotta-banded dhurrie (`soft_cloth.dhurrie.terracotta_band.a`); worn dhaba benches, carved & jute/wooden stools, walnut dowry sandook trunks, dining bajots; bamboo clotheslines, lashed roof ladder, three-pot pigeon matka racks; three kerosene hurricane lanterns; and strictly **2** off-grid rural solar fixtures (`lights.post.solar.rural.a`) illuminating the forecourt and borewell yard.
  - **Farmyard, Water, Vehicles & Rural Feeder:** Open sandstone pulley wells, PHED-blue and weathered handpumps, long sandstone cattle troughs, courtyard Tulsi chaura (`vegetation.tulsi.jaipur_sandstone_hero`) with terracotta diyas, two conical straw bonga stacks (`vegetation.straw.bonga_stack`), tied bale stack (`vegetation.straw.bale_stack`), loose bajra fodder heap (`vegetation.straw.fodder_heap`), brick-loaded tractor trolley, 9-tine cultivator, hay-laden bullock cart, milk-delivery bicycle, Hero Splendor commuter motorcycles, and rusted farm wheelbarrow — energized by **2** rural 8 m PCC poles (`power_infra.pole.pcc.8m.a`) and a **25 kVA** pole-mounted JVVNL transformer (`power_infra.dt.pole.25kva.a`) bringing agricultural power north from the `z09` border to the dhani borewell pump.
- **Road Preservation & Border Stitch:** All 68 `roads.*` placements preserved verbatim (100% G4 coverage, 90/90 samples), keeping the `z = -2000.2` border stitch into `z09` untouched, supplemented by PMGSY milestones, guard stones, and cattle caution signage.

---

## Verification Summary
- **Exact Bilinear Ground Snapping (G3b):** 0 buried, 0 floating across all 2,595 placements.
- **Exact World-AABB Clearance (G3a):** 0 overlaps (> 2 cm) internally or across column borders (`c1_*`, `c3_*`).
- **Scale & Bounds (G3c / G3d):** All scales strictly within `[0.85, 1.15]`, all positions within chunk bounds.
- **Handmade Heuristics (G6):** 0 warnings (no uniform ref/rotY clusters, no >= 6 consecutive identical variants, no >= 12 grid-snapped axes).



<!-- COLUMN 3 -->

# Zone Z01 (Nahargarh West Wilds) — Column 3 Master Build Dossier (`c3_0` – `c3_4`)

## Column 3 Overview & QA Verification

Column 3 (`x ∈ [-2800, -2400]`, `z ∈ [-4000, -2000]`) forms the central north–south spine of Nahargarh West Wilds, descending from the unlit Precambrian gneiss sanctuary crest (`c3_0`, up to 217.4 m) past the 18th-century royal hunting bluff of **Shikar Oudi** (`c3_1`), through the lived-in Aravalli hamlet of **Maila Bagh** (`c3_2`), down the **Ghati-Nala** check-dam foothill gully (`c3_3`), and onto the **southern rural feeder** bordering `z09` (`c3_4`).

- **Total Column 3 placements:** **2,755** (530–565 per chunk, exceeding the 500–580 target across every chunk)
- **Unique `why` strings:** **2,755 / 2,755 (100% unique, non-templated)**
- **QA Gate Status (Column 3):** **0 errors, 0 warnings** across G0–G6 (`tools/part2/qa_zones.py --zone z01`)
  - **G1 Catalog:** 100% verified catalog IDs and valid recipe variants
  - **G2 Building Coverage:** 100% (`b0` and `b1` preserved in `c3_2`; 0 procedural buildings in `c3_0`, `c3_1`, `c3_3`, `c3_4`)
  - **G3 Physical:** 0 AABB overlaps (>2 cm tolerance, checked zone-wide including Columns 2 and 4), 0 buried/floating placements (exact bilinear `heightmap.bin` ground snapping), all scales within `[0.86, 1.14]`
  - **G4 Road Coverage:** 100% across all 5 chunks (`c3_0`: 40/40, `c3_1`: 46/46, `c3_2`: 44/44, `c3_3`: 58/58, `c3_4`: 85/85), with all existing `roads.*` geometries and `c3_4` → `z09` border stitches preserved verbatim
  - **G6 Handmade Heuristics:** 0 warnings across all 5 chunks (organic rotation/position jitter, variant rotation cap, zero grid alignment)

| Chunk | Elevation Range | Total | Roads (`roads.*`) | Vegetation & Rocks (`vegetation.*`) | Non-Veg / Non-Road Architecture & Props | Key Setpiece |
|-|-|-|-|-|-|-|
| `c3_0` | 132.8–217.4 m | 530 | 35 | 495 | 0 | High Northern Sanctuary Ridge (zero light pollution) |
| `c3_1` | 131.2–230.6 m | 550 | 41 | 449 | 60 | Shikar Oudi Royal Hunting Lodge & Game Waterhole |
| `c3_2` | 95.2–228.7 m | 565 | 37 | 426 | 102 | Maila Bagh Dhani Compound (`b0`, `b1`) |
| `c3_3` | 77.5–212.1 m | 545 | 52 | 430 | 63 | Foothill Mini-Dhanis & Aravalli Check-Dam |
| `c3_4` | 66.6–138.8 m | 565 | 66 | 425 | 74 | Southern Rural Feeder, Mini-Dhanis & 11kV Power Line |
| **Total** | **66.6–230.6 m** | **2,755** | **231** | **2,225** | **299** | **5/5 Chunks PASS** |

---

## `c3_0` — High Northern Sanctuary Ridge (`x ∈ [-2800, -2400]`, `z ∈ [-4000, -3600]`)

- **Placement count:** 530 (35 preserved sanctuary fire-line road segments, 495 multi-layer Aravalli flora, cliff rockwork, deadwood, and trail cairns; **0 lights, 0 power poles, 0 vehicles** — strict zero light pollution).
- **6-Layer Aravalli Scrub Forest Composition:**
  1. **Upper Canopy (60):** `kikar.mature_wide`, `kikar.umbrella`, `neem.gnarled`, `neem.old_spreading`, `arjuna.buttressed`, `sheesham.crooked`, `amaltas.mature`, `peepal.mature`, `date_palm.wild_short`, and `pilkhan.heritage_hero`.
  2. **Mid-Slope Understory (72):** `kikar.dry_scrub`, `kikar.crooked`, `kikar.roadside_low`, `kikar.sapling`, `neem.dry_sparse`, `neem.young`, `peepal.young`, `sheesham.young`, and `amaltas.slender`.
  3. **Spiny Scrub & Arid Cacti (140):** `bush.ber_thorny`, `bush.thorny_scrub`, `bush.dry_winter`, `bush.dusty_med`, `bush.lantana.bank/sprawling/low`, `bush.multi_clump`, `cactus.thor_cluster/single`, and `cactus.prickly_cluster/flowering`.
  4. **Wild Grasses & Gully Reeds (63):** `grass.tall_wild`, `dry_patch`, `dry_med`, `mixed_med`, `mixed_strip`, `trampled_sparse`, `monsoon_lush`, `reed.sarkanda_dry/green`, and `fountain_grass`.
  5. **Exposed Gneiss Escarpments & Trail Cairns (102):** 42 concentrated high-ridge cliff outcrops (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`) plus 46 hillside talus boulders and 14 hand-stacked wildlife footpath cairns (`stacked_cairn`, `stacked_sacred`, `stacked_rockery`).
  6. **Deadwood, Fallen Logs & Litter (58):** Standing raptor snags (`dead.snag_a/b`, `dead.skeletal_a/b`), monsoon-felled logs (`broken.fallen_log_a`, `snapped_a`, `uprooted`, `hollow_stump`, `stump_a`), and wind-drifted leaf litter.

---

## `c3_1` — HERO LANDMARK: Shikar Oudi Royal Hunting Lodge & Game Waterhole (`x ∈ [-2800, -2400]`, `z ∈ [-3600, -3200]`)

- **Placement count:** 550 (38 preserved safari approach track segments + 3 stone-pitched kund embankment runs = 41 `roads.*`, 31 `heritage.*`, 14 `theme.*`, 6 `street.*`, 6 `lights.*`, 2 `signage.*`, 1 `vehicles.*`, 449 `vegetation.*`).
- **Upper Bluff Royal Hunting Lodge (`-2594, -3490`, elev ~147.4 m):**
  - Anchored by the 18th-century **`heritage.chhatri.baradari.a`** royal pavilion, flanked by the **`heritage.chhatri.dome8.a`** octagonal watch-chhatri on the southwest promontory and **`heritage.chhatri.cenotaph.plinth.a`** to the northwest.
  - Entered from the east through a **`heritage.arch.cusped.double.a`** Rajput cusped courtyard portal, framed by terraced **`heritage.fort.wall.section.a`** bastion walls and crenellated **`heritage.fort.merlon.*`** (`run.a`, `run.b`, `run.short.a`, `corner.a`) parapets.
  - Paved with 14 organically placed **`theme.floor.cobble.sandstone`** terrace pads, furnished with 6 **`street.bench.stone.slab.a–f`** overlook seats, 6 **`lights.festive.lantern.brass.a`** heritage lanterns, a dry lotus basin fountain (`heritage.water.fountain.lotus.a`), deep-stambh column, and the **`signage.wallart.govt.heritage.a`** Rajasthan Archaeology heritage plaque.
- **Gravel Safari Turnaround (`-2567.5, -3484.0`):**
  - Features an open-top **`vehicles.car.jeep.thar.open.a`** safari jeep, sanctuary trailhead map milestone (`signage.wallart.map.milestone.a`), stone wheel-stop boulders, and a forest-guard trailhead cairn.
- **Lower Basin Game Waterhole / Shikar Oudi Kund (`-2620, -3392`, elev ~141.3 m):**
  - 6 m below the hunting lodge bluff: built with **`heritage.water.kund.entry.a`**, four **`heritage.water.kund.wall.a`** catchment walls, **`heritage.water.kund.spout.gomukh.a`** spring spout, criss-cross and straight baoli steps (`heritage.water.baoli.steps.criss.a`, `steps.straight.a`, `landing.a`, `archwall.a`, `corner.tower.a`), a shikari `ghat.chhatri.a`, and three **`roads.side.embankment_stone_pitching_5m`** spillway bunds ringed by mossy boulders, **`vegetation.reed.river_reeds`**, sarkanda reeds, oasis date palms, and lush monsoon grasses.

---

## `c3_2` — HERO HAMLET: Maila Bagh Dhani Compound (`x ∈ [-2800, -2400]`, `z ∈ [-3200, -2800]`)

- **Placement count:** 565 (37 preserved kuccha lane road segments, **102 non-veg/non-road compound & hamlet pieces**, 426 vegetation/fodder/tulsi/rock placements).
- **Procedural Coverage (`G2 = 100%`):** Both procedural footprints **`b0`** (`-2686.9, -2829.9`, East Sandstone Homestead) and **`b1`** (`-2704.3, -2830.9`, West Lime-Plaster Homestead) are preserved and elevated into a full dual-compound Aravalli hamlet straddling the central dirt track.
- **East Homestead (`b0`) & West Homestead (`b1`) Architecture (43 structural pieces):**
  - Dwellings & outbuildings: `rooftop.structure.mumty.compact_old` (`b0`), `mumty.sloped_tin` (`b1`), `mumty.sandstone_chhatri`, `mumty.peeling_old`, two `shed.kitchen_shelter` hearths, `shed.chulha_corner`, `shed.brick_pavilion` fodder barn, `shed.asbestos_porch` cattle shelters, and `shed.tarp_canopy_3m` goat lean-to.
  - Enclosures & flooring: dry-stone rubble walls (`wall.stone_rubble.*`), lime-plaster walls (`wall.lime_white.*`), red-brick walls (`wall.brick_red.*`), carved and weathered teak double gates (`gate.wood_double.carved_320`, `weathered_280`), woven bamboo livestock pens (`fence.bamboo_screen.*`), 8 **`theme.floor.mud.straw_dried`/`straw_fresh`** courtyard pads, and 3 **`signage.wallart.mandana.a`** folk wall paintings.
- **Lived-In Rural Kitchen, Living & Water Square (61 prop & utility pieces):**
  - Full chulha & cookware: `chulha_mud_double.a`, `chulha_mud_single.a`, `handi_clay_earthen.a`, `tawa_mitti_clay.a`, `tawa_roti_iron.a`, `khalbatta_stone.a`, `atta_drum_10kg.a`, `atta_drum_20kg.a`, `washing_stone.a`, `basket_bamboo_tokri.a`, `matka_large.a`, `matka_set_twin.a`, `matka_set_stand_ladle.a`, `matka_rack_6`, and steel water buckets.
  - Courtyard life: bamboo-rope, jute-rope, and weathered charpais with **`soft_cloth.bedding.sheet_charpai.a`**, **`soft_cloth.dhurrie.terracotta_band.a`**, and `tribal_courtyard.a`, iron-bound **`furniture.table.coffee_trunk_sandook`**, mooda stools, **`rooftop.life.clothesline.bamboo_span`**, spice-drying chatai, pickle jars, kerosene lanterns, and **1** off-grid panchayat solar courtyard mast (`lights.post.solar.rural.a`).
  - Water, fodder & transport: **`heritage.water.well.open.a`**, **`street.utility.handpump.a`**, **`micro_details.plumbing.spout.stone_trough.long`**, Bhaironji roadside shrine & deep-stambh, sacred **`vegetation.tulsi.jaipur_sandstone_hero`** & `terracotta_classic`, **3** `vegetation.straw.bonga_stack` + `fodder_heap` + `bale_stack`, **`vehicles.tractor.dusty.a`** + empty trolley, **`vehicles.bullock.cart.sacks.a`**, **`vehicles.moto.enfield.bullet.a`**, and **`vehicles.bicycle.gents.rusty.a`**.
- **Upper Terrace Watch-Hut (`-2655, -3038`):** Small tarp-roofed farm watch awning with resting charpai, bonga stack, wet-cloth matka, vermilion roadside shrine, and kilometer post overlooking the ascent to Shikar Oudi.

---

## `c3_3` — Southern Foothill Mini-Dhanis & Aravalli Check-Dam (`x ∈ [-2800, -2400]`, `z ∈ [-2800, -2400]`)

- **Placement count:** 545 (49 preserved road segments + 3 check-dam stone-pitching bunds = 52 `roads.*`, 63 non-veg/non-road dhani, check-dam, and roadside pieces, 430 foothill woodland & riparian placements).
- **Two Complete Foothill Mini-Dhanis:**
  - **Khejriwala Foothill Dhani (`-2744, -2754`, elev ~87 m)** and **Ghati-Nala West Dhani (`-2764, -2620`, elev ~80 m)**: each built with sandstone/lime dwelling, kitchen shelter, cattle verandah, rubble & lime walls, bamboo pens, mud-straw courtyard pads, double mud chulha, clay handi & tawa, 3-pot matka rack, atta drum, washing stone, bamboo tokri, charpais with terracotta dhurrie, bamboo clothesline, kerosene lantern, handpump + stone cattle trough, bonga straw stack, fodder heap, tulsi shrine, Mandana wall art, bullock cart, bicycle, plus dusty tractor (Khejriwala) and Royal Enfield Bullet (Ghati-Nala).
- **Aravalli Check-Dam & Seasonal Nala Weir (`-2724, -2492`):** Three `roads.side.embankment_stone_pitching_5m` masonry bunds, sandstone weir walls (`heritage.water.kund.wall.a`), `gomukh` overflow spout, stepped cattle-watering ghat, and a dense riparian ring of river reeds, sarkanda, and mossy boulders.
- **Roadside Details:** Two foothill shrines (`street.misc.shrine.a`, `shrine.d`) and three rural milestones (`street.road.milestone.a/c/d`).

---

## `c3_4` — Southern Foothill Rural Feeder & `z09` Border Transition (`x ∈ [-2800, -2400]`, `z ∈ [-2400, -2000]`)

- **Placement count:** 565 (66 preserved feeder road segments including intact `z09` border stitch, 74 non-veg/non-road dhani, power-line, and crossroads pieces, 425 foothill flora & rock placements).
- **Two Valley-Edge Foothill Mini-Dhanis:**
  - **Bawdi-Khera South Dhani (`-2712, -2138`, elev ~69 m)** and **Nahargarh-Darwaza Foothill Dhani (`-2764, -2328`, elev ~67 m)**, each fully outfitted with mud-plaster courtyards, chulha hearths, matka racks, charpais, bonga fodder stacks, handpumps, cattle troughs, tractors, bullock carts, and an Enfield Bullet.
- **Southern Boundary 11kV Rural Feeder Line (`z ≈ -2036..-2048`):**
  - 8 **`power_infra.pole.pcc.8m.a`** precast-concrete poles spanning `x = -2776` to `-2422` with organic lateral drift and varied rotations (zero G6a/G6c warnings).
- **Feeder Crossroads Piau & Shrines (`-2696, -2226`):**
  - Travelers' open stone well (`heritage.water.well.open.a`), community handpump, long stone cattle trough, shepherd rest slab, towering sacred peepal (`vegetation.tree.peepal.sacred_hero`), two roadside shrines (`street.misc.shrine.b/e`), state-feeder & rural milestones (`street.road.milestone.b/e`, `signage.reg.milestone.sh.a`), cattle-crossing warning sign, brick-laden tractor trolley, sack-loaded bullock cart, and parked Royal Enfield Bullet.



<!-- COLUMN 4 -->

# Zone Z01 (Nahargarh West Wilds) — Column 4 Master Build Dossier (`c4_0` – `c4_4`)

## 1. Executive Summary & QA Gate Verification

Column 4 forms the dramatic eastern flank of **Zone Z01 (Nahargarh West Wilds)** along `x ∈ [-2400, -2000]` and `z ∈ [-4000, -2000]`, stitching cleanly to `z02` (Upper Ridge Forest) to the east and `z06`/`z09` to the south. Pass 3 upgrades all five chunks from the rejected Pass 2 density (~235/chunk) to **528–548 placements per chunk (2,684 total in Column 4)**, lifting full-zone density to **13,159 placements** with **0 errors and 0 warnings** across all seven hard QA gates (`G0`–`G6`).

| Chunk | Bounds (`x`, `z`) | Elevation Range | Total | Preserved `roads.*` | `b*` Coverage | Hero Setpiece / Biome Role |
|---|---|---|---:|---:|---:|---|
| `c4_0` | `[-2400,-2000]`, `[-4000,-3600]` | 112.6 – 224.4 m | 540 | 42 (100%) | 1/1 (`b0`) | Naka Mayla Bagh Forest Beat Chowki & Fire Watchtower |
| `c4_1` | `[-2400,-2000]`, `[-3600,-3200]` | 118.1 – 226.2 m | 532 | 31 (100%) | — | Nahargarh West Outer Fortification Ridge Bastion & Wall Line |
| `c4_2` | `[-2400,-2000]`, `[-3200,-2800]` | 107.4 – 225.6 m | 528 | 26 (100%) | — | Steep Nahargarh West Escarpment & Ridge Switchback Corridor |
| `c4_3` | `[-2400,-2000]`, `[-2800,-2400]` | 85.2 – 196.9 m | 536 | 49 (100%) | — | Hathni Kund Trekking Gorge & Riparian Aravalli Ravine |
| `c4_4` | `[-2400,-2000]`, `[-2400,-2000]` | 64.6 – 152.9 m | 548 | 43 (+3 bund) (100%) | 2/2 (`b0`, `b1`) | Papad ke Hanumanji Trailhead Shrine, Check-Dam & Papad Dhani |
| **Total** | **`x ∈ [-2400,-2000]`** | **64.6 – 226.2 m** | **2,684** | **191 (+3 bund)** | **3/3 (100%)** | **2,684 / 2,684 unique `why` strings** |

### Category Breakdown Across Column 4

| Category | `c4_0` | `c4_1` | `c4_2` | `c4_3` | `c4_4` | Col 4 Total |
|---|---:|---:|---:|---:|---:|---:|
| `vegetation` | 466 | 488 | 502 | 487 | 463 | **2,406** |
| `roads` | 42 | 31 | 26 | 49 | 46 | **194** |
| `heritage` | 2 | 10 | 0 | 0 | 12 | **24** |
| `street` | 8 | 3 | 0 | 0 | 6 | **17** |
| `walls_gates` | 7 | 0 | 0 | 0 | 0 | **7** |
| `rooftop` | 5 | 0 | 0 | 0 | 2 | **7** |
| `vehicles` | 2 | 0 | 0 | 0 | 5 | **7** |
| `furniture` | 3 | 0 | 0 | 0 | 2 | **5** |
| `signage` | 4 | 0 | 0 | 0 | 0 | **4** |
| `lights` (festive diyas/kalash only) | 0 | 0 | 0 | 0 | 4 | **4** |
| `theme` (sandstone forecourt cobbles) | 0 | 0 | 0 | 0 | 3 | **3** |
| `soft_cloth` (temple flags) | 0 | 0 | 0 | 0 | 2 | **2** |
| `market` (trailhead chai/flower carts) | 0 | 0 | 0 | 0 | 2 | **2** |
| `kitchen_bath` (water camper) | 1 | 0 | 0 | 0 | 0 | **1** |
| `decor` (brass deepstambh) | 0 | 0 | 0 | 0 | 1 | **1** |
| **Total** | **540** | **532** | **528** | **536** | **548** | **2,684** |

---

## 2. Chunk-by-Chunk Architectural & Ecological Breakdown

### `c4_0` — Naka Mayla Bagh Forest Beat Chowki & Fire Watchtower (540 placements)
- **Checkpost & Ranger Compound (`x ≈ -2147..-2102, z ≈ -3794..-3775`, ~156–160 m):** Replaces procedural `b0` at `(-2139.71, 158.74, -3782.66)` with `rooftop.structure.shed.brick_pavilion` (`ochre_sand`) enclosed by seven dry-stone rubble perimeter runs (`walls_gates.wall.stone_rubble.*`). Along the northern border track to `z02`, the forest barrier (`street.traffic.boom.a`) and guard kiosk (`street.misc.cabin.b`) control sanctuary access, supported by an off-grid solar PV station (`rooftop.bundle.solar_array_station.a`), two standalone solar flood masts (`rooftop.solar.light.flood_mast`), a dusty Forest Department open Gypsy (`vehicles.police.gypsy.open.a`), ranger trail dirt bike (`vehicles.moto.dirt.a`), sanctuary noticeboard (`signage.poster.noticeboard.a`), heritage wildlife mural (`signage.wallart.govt.heritage.a`), wildlife crossing warnings (`signage.reg.traffic.cattle.a`), folding iron niwar charpais (`furniture.charpai.iron_folding_niwar`), worn timber bench (`furniture.bench.dhaba_plank_worn`), PHED borewell handpump (`street.utility.handpump.a`), summer 20L water camper (`kitchen_bath.furn.water_dispenser_camper.a`), and three forest-track milestones (`street.road.milestone.b/c/d`).
- **Commanding Fire & Anti-Poaching Watchtower (`x ≈ -2292, z ≈ -3758`, ~218 m):** Crowning the high western knoll above the beat valley stands `heritage.fort.watchtower.top.a` paired with a sandstone sentry box (`heritage.fort.sentry.box.a`), solar parapet beacon (`rooftop.solar.light.parapet_lamp`), lichen-patinated rest slab (`street.bench.stone.slab.e`), and an 8-segment stepping-stone ranger ascent path linking the chowki courtyard to the summit.
- **Naka Mayla Bagh Road Spine:** Preserved all 42 existing road-module placements along the northern beat track and z02 border crossing with individually authored per-segment descriptions.

### `c4_1` — Nahargarh West Outer Fortification Ridge Bastion & Wall Line (532 placements)
- **18th-Century Sawai Jai Singh II Defensive Crest (`x ≈ -2374..-2352, z ≈ -3496..-3415`, 215–226 m):** Anchoring the dramatic western ridge spine bordering the sanctuary escarpment, `heritage.fort.bastion.round.full.a` and `heritage.fort.bastion.round.base.a` bookend three weathered sandstone curtain wall segments (`heritage.fort.wall.section.a` × 3), continuing south via `heritage.fort.merlon.run.a`, `heritage.fort.merlon.run.b`, and `heritage.fort.merlon.corner.a`. A flanking sandstone sentry box (`heritage.fort.sentry.box.a`) guards the northern inner rampart, while a four-pillared lookout chhatri (`heritage.chhatri.dome4.b`) crowns the southern promontory beside three panoramic sandstone viewpoint benches (`street.bench.stone.slab.a/d/e`) overlooking Jaipur's western plains.
- **Weathering & Patrol Trail:** Tumbled masonry scree (`vegetation.rock.rubble_pile` × 3) and dry woody vines (`vegetation.creeper.dry_vine_tangle` × 3) soften the outer stonework; a 15-stone patrol stepping path (`vegetation.rock.stepping_path` / `stepping_single`) with three stacked-stone cairns (`vegetation.rock.stacked_sacred`) threads south to the `c4_2` boundary at `z = -3200`.
- **East Ridge Patrol Corridor:** Retained all 31 original ridge-track road modules and the z02 eastern stitch while rewriting every segment rationale to match local elevation and crag landmarks.

### `c4_2` — Steep Nahargarh West Escarpment & Switchback Crags (528 placements)
- **Continuous Trekking Corridor:** 22 alternating `vegetation.rock.stepping_path` and `vegetation.rock.stepping_single` switchbacks plus 4 `vegetation.rock.stacked_sacred` wayfinding cairns climb from the `c4_3` gorge mouth (`z = -2806`) up the steep gneiss escarpment to meet `c4_1`'s ridge patrol path (`z = -3200`).
- **6-Layer Aravalli Wilderness (Zero Light Pollution):** Dense elevation-stratified woodland shifts from dry ridge kikar, sparse neem, and crooked sheesham above 190 m down to mid-slope amaltas, spreading neem, and ravine arjuna/jamun along the 115 m eastern valley floor, interleaved with fallen logs, skeletal snags, exposed bank roots, thorny ber/lantana thickets, dry ravine bamboo, cliffside thor cactus and agave rosettes, dry savanna grass, leaf litter, and 3 m gneiss crags.
- **Mid-Escarpment Safari Spur:** Kept all 27 road placements intact along the c4_2 switchback and eastern border junction, assigning unique topographic context to each module.

### `c4_3` — Hathni Kund Trekking Gorge & Riparian Ravine (536 placements)
- **Gorge Ascent Trail:** 22 stepping-stone trail segments and 4 sacred cairns wind northward from the `c4_4` check-dam exit (`z = -2406`) through the dramatic Hathni Kund ravine (`85–197 m` relief) to join `c4_2` at `z = -2800`.
- **Moisture-Driven Canyon Ecology:** Deep valley hollows feature buttressed arjuna, fruiting jamun, wild khajur date palms, and sarkanda/river reed pockets alongside eroded cutbank root tangles, transitioning upward into thorny kikar-neem scrub, dry bamboo stands, prickly-pear/thor ledges, and fractured quartzite boulders with zero artificial lighting.
- **Hathni Kund Approach Track:** Maintained all 44 existing roadway placements through the c4_3 gorge without shifting centerlines, updating every segment's authorship note.

### `c4_4` — Papad ke Hanumanji Trailhead Shrine, Check-Dam & Papad Dhani (548 placements)
- **Papad ke Hanumanji Hillside Temple Complex (`x ≈ -2154..-2122, z ≈ -2102..-2064`, ~68 m):** Built on the flat foothill apron beside the southern junction to `z06`/`z09`, combining `heritage.temple.jagati.plinth.a`, `heritage.temple.mandapa.pillars4.a`, `heritage.temple.shikhara.medium.a`, `heritage.temple.shikhara.small.a`, `heritage.temple.torana.grand.a`, `heritage.temple.torana.small.a`, `heritage.temple.deep.stambh.a`, `heritage.temple.bell.chain.a`, `heritage.temple.bell.frame.a`, saffron & crimson temple flags (`soft_cloth.flag.temple_chhatri.a`, `temple_double.a`), five-tier brass deepstambh (`decor.diya.deepstambh_five_tier`), evening diya rows (`lights.festive.diya.row.a` × 2), ceremonial gate kalash pillars (`lights.festive.kalash.gate.a` × 2), dressed sandstone forecourt cobbles (`theme.floor.cobble.sandstone` × 3), stepped marigold beds (`vegetation.flowerbed.marigold_stepped` × 2), and twin sacred peepal trees (`vegetation.tree.peepal.sacred_hero`, `peepal.mature`).
- **Pilgrim Trailhead & Stalls:** Two drinking-water pyaus (`street.utility.pyau.b`, `pyau.h`), masala-chai tapri (`market.cart.chai.tapri.a`), marigold garland & prasad cart (`market.cart.flower.garland.a`), heritage directional signposts (`street.road.direction.c`, `direction.a`) for Hathni Kund / Beed Papad, stone & wooden rest benches, and four parked pilgrim two-wheelers (`vehicles.moto.splendor.a`, `splendor.dusty.a`, `vehicles.scooter.activa.a`, `activa.dusty.a`).
- **Hathni Kund Check-Dam & Trek Start (`x ≈ -2220..-2193, z ≈ -2206..-2176`):** Three stone-pitched masonry bund segments (`roads.side.embankment_stone_pitching_5m`) impound seasonal gorge runoff around `heritage.water.kund.entry.a`, `kund.wall.a`, and `kund.spout.gomukh.a`, fringed by river reeds, green sarkanda, mossy rocks, and wet silt mounds, launching a 16-segment stepping-stone trail north into `c4_3`.
- **Papad Dhani (`b0` & `b1` 100% Covered):** Preserves `rooftop.structure.mumty.peeling_old` (`b0`) and `rooftop.structure.shed.brick_pavilion` (`b1`) surrounded by a woven jute charpai, community handpump, stacked millet fodder bales, and a dusty red Mahindra tractor.
- **Papad ke Hanumanji Junction Roads:** Preserved all 45 arterial and trailhead road segments linking z06 and z09 across c4_4 with 100% unique road-segment provenance.

---

## 3. Compliance Summary

- **G0 Schema & G1 Catalog:** 100% verified refs and valid variant names from `public/assets/objects/index.json`; scales strictly in `[0.85, 1.15]`.
- **G2 Coverage:** 100% (`c4_0`: 1/1 `b0`; `c4_4`: 2/2 `b0`, `b1`).
- **G3 Physical:** 0 AABB overlaps (>0.02 m) across all Column 4 placements and across the Column 3 border (`c3_0`–`c3_4`); 100% exact bilinear `heightmap.bin` ground snapping (`0.00 m` offset).
- **G4 Roads:** 100% road coverage across all 5 chunks (`50/50`, `36/36`, `30/30`, `51/51`, `51/51`) with all border stitches to `z02`, `z06`, and `z09` untouched.
- **G5 Dossier & G6 Handmade Heuristics:** 0 errors, 0 warnings; 2,684 / 2,684 unique, non-templated `why` strings.
## Part 5 W1 Rebuild & Look Bible
- **Rebuilt by**: Part 5 Work Order 1 (`part5/w1`)
- **Look Bible (Nahargarh West Wilds)**: Aravalli quartzite ochre-rust cliffs (`handmade_p5w1.wilds.quartzite_outcrop.a`), loose talus scree (`scree_talus.a`), battered dry-stone retaining walls (`retaining_wall.a`), dressed buff-red sandstone courtyard plinth at Papad ke Hanumanji (`c4_4`), Beed Papad Safari West Gate timber-and-stone arch (`c0_4`), Naka Mayla Bagh Forest Beat Chowki (`c4_0`), and Nahargarh West Watch-Bastion (`c2_0`).
- **Dark-Sky Discipline**: All stray urban streetlights outside `c4_0`, `c0_4`, and `c4_4` removed; night light strictly limited to off-grid solar posts at the two forest gates and sacred clay/brass diyas at Papad Hanuman.
- **Ground & QA**: Dual-constraint settling (`jw-height` 400m/51-grid + bilinear `heightAt`), 100% G1 variant repair, zero G3a overlaps, and Part-4 debt props (`kitchen_bath`, `market`, `micro_details`) placed in-situ at `c4_4`.
