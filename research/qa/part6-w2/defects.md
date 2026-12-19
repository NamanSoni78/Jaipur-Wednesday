# Part 6 W2 — North & West Rim Defect Register (True 1280x800 Audit)

Every defect below was observed directly at native `1280x800` (42 baseline frames across all 7 territories) or surfaced by `qa_zones.py` / ground-grade (`grade_*.py`).  
Each entry is strictly tagged **CONTENT** (owned by `plan6/w2`, fixed in Phase 0) or **ENGINE** (owned by `plan6/w1`, logged for engine merge `v0.23` — never patched in `src/`).

---

## A. CONTENT Defects (Owned by `plan6/w2` — Fix in Phase 0)

### `p5w1` — The West Edge (`z01` Nahargarh West Wilds + `z09` Sikar Road Industrial)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W1-01** | `z01` `c0_1`, `c0_2` | `qa_zones.py` G3a (2 errors) | `c0_1#20` (`quartzite_outcrop.a`) overlaps `c0_1#35` (`earth.dry_dusty`) by `1.04x0.14x0.08m`; `c0_2#35` (`quartzite_outcrop.a`) overlaps `c0_2#359` (`bush.multi_clump`) by `0.08x1.75x2.76m`. | OPEN |
| **C-W1-02** | `z01` `c4_4` | `base_p5w1_z01_c4_4_papad_hanuman_trail_{day,golden,night}.png` | Floating red-roofed temple chhatri dome on left with NO pillars (sitting over a grey rock); empty foreground sandstone plinth with floating corner; detached grey stone wall slab sticking into torana left pillar; stray wooden plank in grass; visible gap between trail road segments; dark temple courtyard at night (only 1 tiny diya in grass). | OPEN |
| **C-W1-03** | `z09` `c4_7` | `base_p5w1_z09_c4_7_worker_colony_street_{day,golden,night}.png` | Foreground-right asphalt road slab (`c4_7#143/#144`) cantilevered/floating in mid-air with large gap to left road slab; two plain untextured pink-terracotta cubes in street; blue-white truck (`c4_7#1422`) clipping floodmast pole base (`c4_7#1420`); camera positioned under a giant grey flat canopy roof overhang. | OPEN |
| **C-W1-04** | `z01` | `grade_z01_z09.py` | Road burial/float slightly above 1% (`centerBuried=9 (1.34%)`, `centerFloat=7 (1.04%)`, `rootFloat=218 (1.74%)`). | OPEN |

### `p5w2` — The Ridge (`z02` Upper Ridge Forest + `z06` Nahargarh Upper Ridge Forest)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W2-01** | `z02` `c9_2` | `base_p5w2_z02_c9_2_shikargah_{day,golden,night}.png` | Large brown boulder completely swallowing/clipping the 3rd red heritage lamp post on the left (only yellow lamp cap pokes out); jagged vertical stair-step breaks between adjacent rampart wall blocks; stray neon-green grass strip tuft & tiny cones in right foreground. | OPEN |
| **C-W2-02** | `z06` `c5_4` | `base_p5w2_z06_c5_4_chowki_{day,golden,night}.png` | Patchwork compound wall randomly mixing red ashlar, rubble stone, bright pink-purple mosaic corner pillar, and stray white-tiled slab + angled iron gate on the left; wooden gate panel on right clipping straight through a solar streetlight pole. | OPEN |
| **C-W2-03** | `z02`, `z06` | `grade_z02_z06.py` | Steep-slope root burial/float outliers (`z02`: `rootB=50, rootF=160`; `z06`: `rootB=20, rootF=88`). | OPEN |

### `p5w3` — The Fort Crown (`z03` Jaigarh Fort + `z07` Khazana Valley & Lake North + `heritage/**`)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W3-01** | `z03` `c11_2` | `base_p5w3_z03_h01_jaivana_hero_{day,golden,night}.png` | Large gap in the rampart wall directly behind Jaivana Cannon and another gap on the far right before the corner bastion; stark untextured bright-white stepped plinth under the cannon; right cannonball pedestal cantilevered over terrace edge; Jaivana Cannon completely unlit at night. | OPEN |
| **C-W3-02** | `z07` `c13_4` | `base_p5w3_z07_l04_lake_ghat_north_{day,golden,night}.png` | **SEVERE:** Both foreground chhatri domes + chhajja eaves (left & right) are floating 2m in mid-air with ZERO supporting pillars; two bare wooden cross-poles standing awkwardly in the middle of the plaza; disembodied pink wall piers with no connecting arch; stray white slab blocking right plinth. | OPEN |
| **C-W3-03** | `z03`, `z07` | `grade_z03_z07.py` | Road mid-float above 1% (`z03`: `Fmid=20 (3.20%)`; `z07`: `Fmid=19 (1.73%)`). | OPEN |

### `p5w4` — The Northeast (`z04` Amber Ridge Wilds + `z05` Eastern Hills & Agra Road Wilds)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W4-01** | `z04` `c14_2` | `base_p5w4_wg01_{day,golden,night}.png` | Ghat balustrade railing and detached sandstone wall panels + plinth slab half-submerged in lake water on the left; isolated chunky red-brick/grey-block pier sitting detached at water edge; completely unlit waterfront ghat at night. | OPEN |
| **C-W4-02** | `z05` `c17_5` | `base_p5w4_lm05_{day,golden,night}.png` | **SEVERE:** Dark-grey steel gantry/toll-plaza leg + footing block floating ~1m above the ground on upper right with shadow underneath; inherited `lm05` camera faces a mostly bare slope with protruding grey road-slab cutouts. | OPEN |

### `p5w5` — The Water Palace (`z08` Jal Mahal & Man Sagar Lake — SHOWCASE)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W5-01** | `z08` `c14_4`, `c15_4` | `base_p5w5_water01_jal_west_postcard_{day,golden,night}.png` | Asymmetric messy cluster of brownish-red plinth-skirt slabs jutting out into Man Sagar Lake on the right (SE) side of Jal Mahal; tiny stray debris specks on left sandbar; dim unlit SE shoreline at night. | OPEN |
| **C-W5-02** | `z08` `c16_3` | `base_p5w5_hero03_dam_sluice_face_{day,golden,night}.png` | Giant vertical gaps between masonry sluice bays (sky visible straight through the dam wall); disconnected wooden-planked stepped blocks sitting sideways on bare sand in front of sluices; loose metal rails on sand; stray floating blue rectangle in distance; buried gear/wheel in bottom-left; `c16_3#194` buried neem tree (`-0.474m`). | OPEN |

### `p5w6` — The Village Fringe (`z10` Jhotwara West)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W6-01** | `z10` `c7_7` | `base_p5w6_ba01_{day,golden,night}.png` | Discontinuous stair-stepped road slabs with bare cobble gaps across the intersection; sparse bare foreground expanse lacking shade trees/planters/street framing; awkward green e-rickshaw & blue signpost crowding the barrier gate. | OPEN |
| **C-W6-02** | `z10` `c6_7` | `base_p5w6_ba04_{day,golden,night}.png` | **SEVERE:** Yellow-legged table/cart with orange ball floating completely in mid-air on the right; disconnected black rectangular slab sticking out of cobbles at left building corner; floating black kiosk/cube in background intersection. | OPEN |

### `p5w7` — The Lake South (`z12` Man Sagar South & Shastri Nagar)
| ID | Zone / Chunk | Frame / Gate | Defect Description | Status |
| --- | --- | --- | --- | --- |
| **C-W7-01** | `z12` `c14_8`, `c14_5` | `qa_zones.py` G3a (1 error) + G4 warn | `c14_8#497` (`landmark.wax_museum.a`) overlaps `c14_8#1030` (`promenade.wall_balustrade.a`) by `0.02x0.28x12.02m`; `c14_5` G4 road gap `(1632.9, -1892.2)` (`8.8m > 8m`). | OPEN |
| **C-W7-02** | `z12` `c13_5` | `base_p5w7_lm01_karbala_masjid_{day,golden,night}.png` | Karbala Masjid faces away from the road/camera showing a blank untextured white-marble back wall with a faceted white sphere; isolated mini-asphalt road slab with red curbs sits disconnected in front of the wall; second isolated asphalt pad on right; unlit mosque facade at night. | OPEN |
| **C-W7-03** | `z12` `c14_8` | `base_p5w7_lm04_wax_museum_{day,golden,night}.png` | **SEVERE:** Foreground-left double-globe streetlamp has both white globes floating in mid-air with NO connecting crossbar/arms; three disconnected floating rectangular asphalt road patches sitting on cobblestones; bare untextured plaza with two isolated benches. | OPEN |
| **C-W7-04** | `z12` | `grade_z12.py` | Road mid-float above 1% (`Fmid=93 (1.29%)`, `Bmid=2 (0.03%)`). | OPEN |

---

## B. ENGINE Defects (Owned by `plan6/w1` — Logged for `v0.23`, NOT Touched by W2)

| ID | Affected Frames | Symptom Observed at True 1280x800 |
| --- | --- | --- |
| **E-01** | All 14 daytime & golden-hour scenes (`base_p5w1..7_*`) | **Flat ambient / weak directional sun contrast:** Sun-facing and shadow-facing sandstone/plaster facades have nearly identical luminance; day (`t=10`) and golden hour (`t=17.5`) differ primarily in sky tint rather than crisp warm key light + cool shadow fill. |
| **E-02** | All 14 golden-hour scenes (`*_golden.png`) | **Washed golden hour:** Low-angle sun lacks warm amber key bounce, atmospheric scattering, and golden rim glow on fort masonry (`z02`, `z03`) and water (`z08`, `z04`). |
| **E-03** | All 14 scenes (esp. `z01`, `z02`, `z03`, `z09`, `z10`, `z12`) | **Missing/weak contact shadows & AO:** Building plinths, bastion bases, bollards, and vehicles lack tight grounding ambient occlusion where geometry meets terrain/cobble, making even accurately grounded (`dy=0`) meshes look slightly detached. |
| **E-04** | `z08` (`water01_jal_west_postcard`), `z04` (`wg01`), `z06` (`chowki`) | **Washed pale-grey horizon hills & fog:** Aravalli ridges behind Jal Mahal, Maota Lake, and Nahargarh wash out to flat uniform light-grey silhouettes at `rd=550–800`. |
| **E-05** | `z08` (`water01_jal_west_postcard`), `z09` (`worker_colony`), `z12` (`wax_museum`) | **Clay/plastic material response & pure-black window recesses:** Unlit recessed arch openings read as flat `#050508` cutouts; plaster and sandstone surfaces lack micro-roughness variation and specular breakup. |
| **E-06** | `z10` (`ba01`, `1.14M` tris at `rd=550`) | **High triangle count at `rd=550`:** Suburban `z10` scene reaches `1.14M` triangles (`40` draw calls) at `tier=low, rd=550`, suggesting aggressive LOD culling or instanced foliage simplification would significantly speed up SwiftShader QA. |
