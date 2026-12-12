# Part 2 Rework Report — Zone Z18: Science Park & Railway North Yards (V3)

**Zone:** `z18` — Science Park & Railway North Yards (`15 × 400 m` chunks: `c0_11`–`c4_13`, `X: -4000..-2000`, `Z: 400..1600`)  
**Branch:** `part2/z18-rework` · **PR:** `#79`  
**QA Gates:** `qa_objects.py --category handmade_z18` **PASS (28/28, 0 errors, 0 warnings)** · `qa_zones.py --zone z18` **PASS (0 errors, 0 warnings)** · `npx next build --webpack` **PASS (exit 0)**

---

## 1. Before vs. After (V0.19 Review Findings → V3 Rework)

| Metric | V0.19 Baseline (3/10) | V3 Rework (Verified) |
|---|---:|---:|
| Total placements | 17,058 | **12,553** |
| Procedural building coverage (`G2`) | ~100% (using rooftop boxes!) | **3,732 / 3,732 (100.0%)** full-volume buildings |
| Road continuity (`G4`) | 34% single deck (`5,835×` `2l_7m_10m_no_kerb`) | **100%** across all 15 chunks (**32** distinct road modules; top deck `839×` = **6.7%**) |
| Distinct catalog refs | 95 | **406** (4.3× increase) |
| Bespoke `handmade_z18` recipes | 0 rail / few assets | **28 / 28 deployed** (**1,265** instances, 28/28 `qa_objects.py` PASS) |
| Real railway geometry | **0** (gravel decks only) | **351** broad-gauge ballasted track modules (**3.51 km**), **6** WDM-3A diesel locos, **28** BOXN boxcars, **3** Goods Sheds, **2** Loco Sheds, **6** Loading Docks, **4** Signal Cabins, **12** OHE Portals, **12** Colour-Light Signals, **8** Buffer Stops |
| `samples.*` placeholder objects | 455 | **0** |
| Ground-level `rooftop.*` objects | ~5,900 | **0** (**1,372** rooftop props properly elevated via `sits_on`) |
| `qa_zones.py --zone z18` | FAIL / 3/10 review | **PASS — 0 errors, 0 warnings** |

---

## 2. Bespoke `handmade_z18` V3 Asset Suite (28/28 QA PASS)

Every custom asset was authored with procedural sunlit PBR textures, calibrated LODs (`build_lods.py`), warm night window/lamp emissives, and `qa_objects.py` validation (0 errors, 0 warnings):

- **Hero Landmarks (7 recipes):** `science.planetarium_dome.a` (1), `science.gallery_wing.a` (2), `science.outdoor_exhibit.a` (5), `birdpark.pumphouse_cafe.a` (1), `birdpark.watchtower_hide.a` (2), `birdpark.wetland_boardwalk.a` (8), `civic.elwood_school_block.a` (2).
- **NWR Jaipur North Yards (11 recipes):** `rail.track_ballast_10m.a` (181), `rail.track_ballast_10m.b` (170), `rail.diesel_loco_wdm.a` (6), `rail.boxcar_wagon.a` (28), `rail.goods_shed_nwr.a` (3), `rail.loco_shed_bay.a` (2), `rail.loading_dock_bay.a` (6), `rail.point_lever_cabin.a` (4), `rail.ohe_portal_mast.a` (12), `rail.signal_colourlight.a` (12), `rail.buffer_stop.a` (8).
- **Sunlit Full-Volume Jaipur Architecture (10 recipes):** `res.jaipur_house_1f.a` (93), `res.shastri_house_2f.a` (53), `res.ambabari_villa_2f.a` (40), `res.colony_apt_3f.a` (56), `res.colony_apt_4f.a` (57), `comm.corner_dhaba_1f.a` (212), `comm.shop_house_2f.a` (126), `comm.market_plaza_3f.a` (79), `ind.riico_workshop_1f.a` (74), `ind.warehouse_shed_2f.a` (22).

---

## 3. Per-Chunk Verified Totals

| Chunk | District | Placements | Buildings (`G2`) | Roads (`G4`) | Status |
|---|---|---:|---:|---:|---|
| `c0_11` | Jhotwara RIICO West | 959 | 353/353 (100.0%) | 566/566 (100%) | OK |
| `c0_12` | Ambabari Circle | 421 | 157/157 (100.0%) | 225/225 (100%) | OK |
| `c0_13` | Sikar Road & Jhotwara Flyover West | 810 | 208/208 (100.0%) | 601/601 (100%) | OK |
| `c1_11` | Jhotwara RIICO Estate | 971 | 379/379 (100.0%) | 526/526 (100%) | OK |
| `c1_12` | Ambabari East & RIICO South | 872 | 328/328 (100.0%) | 476/476 (100%) | OK |
| `c1_13` | Jhotwara Flyover & Dravyavati West | 524 | 94/94 (100.0%) | 447/447 (100%) | OK |
| `c2_11` | NWR Jaipur North Yards West | 975 | 286/286 (100.0%) | 456/456 (100%) | OK |
| `c2_12` | Railway Colony North & Shunting Yard | 1,176 | 396/396 (100.0%) | 635/635 (100%) | OK |
| `c2_13` | Dravyavati Bird Park & Elwood Campus | 1,042 | 294/294 (100.0%) | 708/708 (100%) | OK |
| `c3_11` | NWR Jaipur North Yards East | 688 | 119/119 (100.0%) | 427/427 (100%) | OK |
| `c3_12` | Subhash Nagar & Kanti Nagar | 838 | 257/257 (100.0%) | 500/500 (100%) | OK |
| `c3_13` | Indra Colony & Meera Marg Central | 791 | 281/281 (100.0%) | 512/512 (100%) | OK |
| `c4_11` | Regional Science Centre & Science Park | 940 | 219/219 (100.0%) | 701/701 (100%) | OK |
| `c4_12` | Shastri Nagar Central | 667 | 157/157 (100.0%) | 485/485 (100%) | OK |
| `c4_13` | Shastri Nagar South & Bani Park Edge | 879 | 204/204 (100.0%) | 733/733 (100%) | OK |

---

## 4. Live In-Engine Visual Verification (`research/qa/part2-z18/rework_*.png`)

All 12 in-engine WebGL HUD captures were rendered via `next start` and visually audited:

- **`rework_01_science_centre_day.png` & `rework_02_science_centre_golden.png`**: Taramandal geodesic planetarium dome on red-sandstone drum, both colonnaded gallery wings, interactive outdoor physics exhibits, tricolour flagpole, lotus fountain, and baradari pavilion.
- **`rework_03_science_centre_night.png`**: Warm golden emissives illuminating the planetarium clerestory, gallery windows, heritage globe lamps, and surrounding Shastri Nagar colony blocks.
- **`rework_04_rail_yards_mainline_day.png` & `rework_05_rail_yards_goods_golden.png`**: Four continuous parallel broad-gauge ballasted tracks, maroon-cream WDM-3A diesel locomotives and BOXN freight rakes sitting cleanly on rails, 25 kV OHE portal masts, 4-aspect colour-light signals, Goods Sheds, loading docks, and Diesel Loco Maintenance Shed.
- **`rework_06_rail_yards_shunting_night.png`**: South shunting yard rolling stock, high-mast yard floodlights, and glowing Railway Colony windows at night.
- **`rework_07_birdpark_hides_day.png` & `rework_08_birdpark_pumphouse_golden.png`**: 1925 red-brick Amanishah Pumphouse Eco-Café, West & East elevated birdwatching hides, stepped sandstone ghat, 80 m timber wetland boardwalk, solar park lamps, and riparian bamboo/palm grove.
- **`rework_09_elwood_school_day.png`**: L-shaped two-storey colonnaded Elwood International School academic wings, school buses, and surrounding mohalla skyline.
- **`rework_10_riico_industrial_day.png`**: Jhotwara RIICO Estate corrugated-steel workshops, warehouses, water tanker, and goods trucks.
- **`rework_11_ambabari_throat_golden.png` & `rework_12_subhash_nagar_night.png`**: Golden-hour Ambabari Circle commercial plazas and nocturnal Subhash Nagar / Shastri Nagar residential glow.
