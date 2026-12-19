# Part 6 W5 — Phase-0 Full-Resolution (1280×800) Defect Register

Every defect below was observed directly at **exact 1280×800** on V0.22 (`research/qa/part6-w5/frames/*.png`) and verified against `qa_zones.py`, `qa_objects.py`, and per-zone terrain grade audits.

- **CONTENT** defects are in our exclusive territory slice and **FIXED in Phase 0**.
- **ENGINE** defects belong to `plan6/w1` — logged here with frame evidence and **NEVER touched** by W5.
- **`hotfix-regression`** flags regressions verified on the V0.22 orchestrator road-policy hotfix in `z28` (`p5w23`).

---

## 1. Special Duty: `z28` (`p5w23`) V0.22 Road-Policy Hotfix Visual Verification

**Static check:** Confirmed 270 `src="new"` `roads.seg.*` gap-fill tiles laid by the V0.22 hotfix across `z28` (densest chunks: `c2_18` 40, `c1_17` 33, `c4_18` 27, `c2_17` 23, `c4_17` 22). `qa_zones.py --zone z28` passes with 0 errors (175 warnings).

**Visual verification at 1280×800 (`hf01_c2_18`, `hf02_c1_17`, `hf03_c4_18`, `street_01`, `hero_02`):**
- **What the hotfix fixed (PASS):** 0 lapping/z-fighting road tiles visible; 0 buildings, carts, or streetlights clipped into the carriageway.
- **What regressed (`CONTENT` + `hotfix-regression`):** Deleting 897 overlapping Part-5 road segments without bridging the resulting spacing left **6 m–15 m bare paver gaps** between isolated "stepping-stone" road slabs in `c2_18` (`hf01`) and `c1_17` (`hf02`). In `c4_18` (`hf03`), two raised-kerb 2-lane segments meet at ~35° with a raised kerb corner jutting across traffic immediately beside a detached dark `flush_2l_5m` slab. Hotfixed blocks also lack compound walls, street trees, and streetlife.

---

## 2. CONTENT Defect Register (Owned by W5 — Fix in Phase 0)

| ID | Territory / Zone | Frame(s) | Tag | Severity | Observed Defect at 1280×800 | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `P6W5-C01` | `p5w25` / `z30` | `p5w25_lm01_statue_circle_hero_{day,golden,night}.png` | `CONTENT` | High | Giant black lamp pole obstructs right foreground of hero Statue Circle shot; lone disconnected grey concrete slab sits on front-left grass; disconnected dark asphalt rectangles sit on far-left lawn. | OPEN |
| `P6W5-C02` | `p5w25` / `z30` | `p5w25_lm01_statue_circle_hero_day.png` | `CONTENT` | High | Bottom-right carriageway segments meet at an angle with a raised kerb bar cutting across the road surface. | OPEN |
| `P6W5-C03` | `p5w25` / `z30` | `p5w25_lm01_statue_circle_hero_day.png` | `CONTENT` | Medium | Sparse, flat lawn around Statue Circle plinth with a single tiny planter box and minimal civic garden dressing; 82 clumped streetlights (`<6m`) across `z30`. | OPEN |
| `P6W5-C04` | `p5w25` / `z30` | `p5w25_lm04_central_park_fountain_{day,golden,night}.png` | `CONTENT` | **Critical** | Huge floating green `emerald_lawn_pad.a` slab cuts directly across both lanes of the yellow-striped asphalt road in left midground. | OPEN |
| `P6W5-C05` | `p5w25` / `z30` | `p5w25_lm04_central_park_fountain_day.png` | `CONTENT` | High | Sharp ~15 cm vertical step/kerb break between foreground road slabs; octagonal fountain base clips slightly into terrain slope on left edge. | OPEN |
| `P6W5-C06` | `p5w23` / `z28` | `p5w23_hf01_c2_18_road_gapfill_day.png`, `p5w23_hf02_c1_17_road_gapfill_day.png`, `p5w23_hf03_c4_18_road_gapfill_day.png` | `CONTENT`, `hotfix-regression` | **Critical** | V0.22 hotfix left 6 m–15 m bare paver gaps between isolated stepping-stone road slabs in `c2_18` and `c1_17`; in `c4_18`, two raised-kerb 2-lane segments meet at ~35° with a kerb corner jutting into traffic next to a detached dark `flush_2l_5m` slab; zero compound walls/trees/streetlife in hotfixed blocks. | OPEN |
| `P6W5-C07` | `p5w23` / `z28` | `p5w23_street_01_{day,golden,night}.png` | `CONTENT` | High | Orphaned 2×2 m raised Kota slab block sitting in the middle of the street approach; abrupt road termination; barren foreground with no vehicles, trees, or lamps. | OPEN |
| `P6W5-C08` | `p5w23` / `z28` | `p5w23_hero_02_{day,golden,night}.png` | `CONTENT` | Medium | Vast barren grey paver forecourt with blank godown walls and disconnected dark road slabs on the right. | OPEN |
| `P6W5-C09` | `p5w19` / `z24` | `p5w19_lm01_WTP_Twin_Wing_night.png` | `CONTENT` | High | World Trade Park twin blue-glass wings and adjacent commercial blocks are completely dark/unlit at night (0 emissive curtainwall or mall signage). | OPEN |
| `P6W5-C10` | `p5w19` / `z24` | `p5w19_lm01_WTP_Twin_Wing_day.png` | `CONTENT` | High | Toy-like 3-stacked-sphere `ashoka_column.a` trees; `park_lawn_8m.a` pad half-buried into a clipped diagonal triangle; sparse right sidewalk; 36 clumped streetlights (`<6m`) across `z24`. | OPEN |
| `P6W5-C11` | `p5w19` / `z24` | `p5w19_k07_GT_WTP_Mall_Corridor_{day,golden,night}.png` | `CONTENT` | Medium | Stepped/gapped rectangular `sidewalk_paver` / `kota_plaza` pads along right side of mall corridor + windowless pink-brick side wall facing the plaza. | OPEN |
| `P6W5-C12` | `p5w21` / `z26` | `p5w21_s02_c0_14_ajmer_4l_{day,golden,night}.png` | `CONTENT` | **Critical** | Left carriageway (`asphalt_short_*`) has huge grass/concrete gaps between disconnected rectangular tarmac slabs (stepping-stone highway), PLUS a pink kiosk/box and vertical sign pole sitting right in the middle of the left driving lane. | OPEN |
| `P6W5-C13` | `p5w21` / `z26` | `p5w21_s02_c0_14_ajmer_4l_day.png` | `CONTENT` | High | Foreground vehicles (motorcycle + yellow-top sedan) sit half on grey sidewalk pavers; NH-48 gantry boards show blank white bars; 36 rooted placements float >0.15 m in `grade_z26.py` (worst +0.41 m). | OPEN |
| `P6W5-C14` | `p5w21` / `z26` | `p5w21_s08_c2_14_science_park_{day,golden,night}.png` | `CONTENT` | High | Blue+green trash bin pair floats slightly above empty dark-blue tiled plaza; lamp post clips into left edge of central red-yellow signboard (which blows out solid yellow at night); planetarium front blue glass ribbons stay pitch black at night while side windows glow white; misaligned grey step seam in plaza tiles; tree trunks sit bare on tiles with no planters. | OPEN |
| `P6W5-C15` | `p5w20` / `z25` | `p5w20_st01_surajpol_bazaar_{day,golden,night}.png` | `CONTENT` | **Critical** | Disconnected terracotta-red slabs scattered down the center of the avenue; disconnected dark asphalt slabs with huge gaps on the left; stray brick half-wall standing perpendicular in the middle of the street right in front of Surajpol Gate; floating pink bougainvillea bush on right with no planter; orphaned red pole stub & yellow bucket on floating slab; 18 clumped streetlights (`<6m`) across `z25`. | OPEN |
| `P6W5-C16` | `p5w20` / `z25` | `p5w20_lm02_surya_mandir_{day,golden,night}.png` | `CONTENT` | High | Black/pink compound walls cut off at awkward angles along the hillside road next to an isolated brick shack and brown mound props; red e-rickshaw jammed right behind chhatri pillar; bare grey hillside terrain around foreground chhatris. | OPEN |
| `P6W5-C17` | `p5w24` / `z29` | `p5w24_lm01_amrapali_front_{day,golden,night}.png` | `CONTENT` | **Critical** | Yellow flower bush floats ~40 cm in mid-air above circular grey planter; terracotta flower pot floats ~60 cm in mid-air above brown vendor table on left; black double-globe street lamp placed dead-center in front of Amrapali main entrance; isolated dark-grey road rectangles on bare gravel courtyard. | OPEN |
| `P6W5-C18` | `p5w24` / `z29` | `p5w24_ix06_airport_south_gate_{day,golden,night}.png` | `CONTENT` | High | Road lane marking & kerb mismatch right across foreground seam (white dashed + dark kerb on left abruptly switches to solid yellow + bright ridged concrete kerb on right); barren grey-tiled void around dark metal shed; **258 clumped streetlights (`<6m`)** and 1.00% floating road centers in `z29`. | OPEN |

---

## 3. ENGINE Defect Register (Owned by `plan6/w1` — Logged Only, Untouched by W5)

| ID | Affected Frames | Tag | Symptom |
| --- | --- | --- | --- |
| `P6W5-E01` | All 39 baseline frames | `ENGINE` | Flat ambient daylight lighting, near-zero contact shadows under plinths, planters, benches, and vehicles, and matte/clay-like material response across stone, glass, and asphalt. |
| `P6W5-E02` | All 12 `*_golden.png` frames (`t=17.5`) | `ENGINE` | Washed golden hour: `t=17.5` renders barely warmer than `t=10` midday, lacking long directional raking shadows, warm amber atmospheric bounce, and sky-to-ground contrast. |
| `P6W5-E03` | All 12 `*_night.png` frames (`t=21.5`) | `ENGINE` | Uniformly bright ambient night ground with weak or missing radial warm light pools beneath heritage lamps (most visible at Statue Circle and Amrapali courtyard). |
