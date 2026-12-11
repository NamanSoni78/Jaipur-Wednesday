# Part1 W13: `power_infra` — 188 objects

**Category:** Overhead Power & Telecom Infrastructure (`power_infra`)  
**Branch:** `part1/w13`  
**Baseline:** `v0.16.0` (`60ca8ef`)

---

## Gates Checklist

- [x] `npm run objects:qa` — **PASS**: `power_infra` 188 objects, **0 errors, 0 warnings** (`202 recipes — PASS (0 errors), 0 warning(s)` overall)
- [x] `npm run tex:qa` — **PASS**: `power_infra` 28 textures, **0 errors, 0 warnings** (2 pre-existing warnings in `samples/` only)
- [x] `python3 tools/objects/build_index.py` — **PASS**: rebuilt `public/assets/objects/index.json` (`power_infra: 188`, `samples: 14`)
- [x] `npx tsc --noEmit` — **PASS**: 0 errors
- [x] `npm run build` — **PASS**: Next.js 16.5.1 (Turbopack, Node v22.14.0) compiled cleanly in 3.5s, 5/5 static pages generated
- [x] Visual QA in `/objectlab` — **PASS**: 14 screenshots captured via SwiftShader WebGL in `research/qa/part1-power_infra/` covering DAY/GOLDEN/NIGHT × LOD0/LOD2 + `batch=16` (`0` console/page errors); visually inspected and hand-polished 9 tall-assembly LOD2 silhouettes

---

## Object Count by Family

| Family | Count | Highlights |
| --- | ---: | --- |
| 1. Poles & Transmission Towers | 28 | PCC 8m/9m/11m/aged/tilted+stay/H-frames/4-pole gantry/dual-circuit/solar-beacon; old & tilted wooden poles; swaged tubular, RSJ & octagonal steel; 11kV/33kV/132kV lattice towers; Indian Railways 25kV OHE masts & portal |
| 2. Pole Hardware, Insulators, Transformers & Signage | 36 | Wood & MS channel/V-crossarms; lathed porcelain pin/disc/strain/shackle/egg insulators; 25–500kVA finned DTs + complete H-pole 100kVA substation & CSS kiosk; LA, DO/HG fuses, AB switch, jumpers, risers, capacitor bank; SVG 11kV/440V/R-Y-B/JVVNL number plates & barbed anti-climb wraps |
| 3. Overhead Wires, Catenary Spans & Street Bundles | 32 | Catenary-sagging LV 4-wire, HT 3-phase, ABC twisted, service drops, slack coils, scary-low sag, bazaar crossing webs, blackout hanging wire; **8 complete ready-to-place Jaipur street pole+wire bundles**; kunda hook, spacers, drip loop, earth guard cradle |
| 4. Wall-Mounted Power, Meters, Switches & Fiber | 32 | Wall cable bundles, conduits, gutters & trays; PVC/rusty/open-tangled/JVVNL/CCTV junction boxes; 1-ph digital/analog, 3-ph CT, smart prepaid, teak board, 4- & 6-meter banks; DP/TPIC/changeover switches, 4/8/12-way MCBs, FTTH NAP, splice dome, ONT & CPE dish |
| 5. Ground Infrastructure, Substations, DG Sets & Kiosks | 32 | 4-way/8-way/rusted JVVNL feeder pillars, telecom pillar, 11kV RMU, meter kiosk; earthing pits/strips, stay sets, cable markers, trench covers; plinths, chain-link fence panels/gates with barbed cutout tops, complete 250kVA fenced substation bay; 10/30/125kVA DG sets + exhaust stack, UPS kiosk, BTS shelter, rectifier & servo stabilizer |
| 6. Telecom Poles, Fiber, Microwave Dishes & Mobile Towers | 28 | Wood/BSNL steel/DP-head/5G smart telecom poles; spiral black overhead bundles, splice dome, orange OFC spans/coils/ducts/pedestal; 60cm/120cm/dual microwave dishes, GSM/3-sector/omni antennas; rooftop tripod/pole/9m lattice, 15m/20m 3-leg & 22m 4-leg ground towers, 15m/20m monopoles, COW trailer & aviation beacon |
| **Total** | **188** | **Average 4.0 color/wear variants per object (min 3, max 5)** |

---

## Triangle Stats & Class Mix

| Metric | LOD0 | LOD1 | LOD2 |
| --- | ---: | ---: | ---: |
| Average tris | 200.0 | 72.7 | 38.9 |
| Max tris | 998 | 384 | 168 |

| Class | Count | Share |
| --- | ---: | ---: |
| `class:default` | 138 | 73.4% |
| `class:detail` | 37 | 19.7% |
| `class:hero` | 13 | 6.9% |

All 13 `class:hero` assignments are justified in each recipe's `notes` field (skyline 33kV/132kV lattice towers, 15m–22m & 9m rooftop mobile towers, H-pole & fenced plinth substations, and multi-pole Jaipur street wire-web bundles).

---

## Texture Summary (28 files, all 64×64 PNG, 0 errors / 0 warnings)

- **SVG-rendered (16):** `barbed_wire_cutout` (RGBA cutout), `chainlink_fence_cutout` (RGBA cutout), `cable_marker_a`, `danger_11kv_a`, `danger_440v_a`, `fiber_tag_a`, `louvre_vent_a`, `mcb_panel_a`, `meter_3phase_a`, `meter_analog_a`, `meter_face_a`, `phase_ryb_a`, `pole_number_a`, `radiator_fins_a`, `solar_panel_a`, `tower_redwhite_a`.
- **Pollinations AI-generated (12):** `cable_jacket_a`, `cast_iron_a`, `concrete_plinth_a`, `dg_canopy_a`, `feeder_paint_a`, `galv_steel_a`, `pcc_concrete_a`, `pcc_concrete_aged_a`, `porcelain_glaze_a`, `pvc_box_a`, `transformer_oil_a`, `wood_pole_a`.
- **Rate-limit & QA notes:** Primary `microsoft/mai-image-2.7-flash` returned HTTP 429 on bursts during the 12-job batch and auto-fell back cleanly to `black-forest-labs/flux.2-klein-4b` (5 flash + 7 flux on initial batch; 3 flash + 1 flux on 4-texture regen batch; 0 failures). Four initial AI textures that generated with white studio borders (`cable_jacket_a`, `concrete_plinth_a`, `feeder_paint_a`, `pcc_concrete_aged_a`) were caught during visual contact-sheet inspection, regenerated with full-bleed edge-to-edge prompts, and re-verified clean.

---

## 10 Best `/objectlab` Screenshots

All 14 captures (with stats) are committed under `research/qa/part1-power_infra/`:

1. `research/qa/part1-power_infra/01_hpole_dt_day_lod0.png` — 100kVA H-pole substation (DAY, LOD0)
2. `research/qa/part1-power_infra/02_hpole_dt_golden_lod0.png` — 100kVA H-pole substation (GOLDEN, LOD0)
3. `research/qa/part1-power_infra/04_hpole_dt_day_lod2.png` — 100kVA H-pole substation (DAY, hand-polished LOD2 silhouette, 60 tris)
4. `research/qa/part1-power_infra/05_tower_3leg_20m_day_lod0.png` — 20m 3-leg red/white mobile tower (DAY, LOD0)
5. `research/qa/part1-power_infra/06_tower_3leg_20m_night_lod0.png` — 20m 3-leg mobile tower (NIGHT, emissive aviation beacon)
6. `research/qa/part1-power_infra/07_tower_3leg_20m_day_lod2.png` — 20m 3-leg mobile tower (DAY, hand-polished LOD2 silhouette, 60 tris)
7. `research/qa/part1-power_infra/08_bundle_bazaar_11kv_golden.png` — Bazaar 9m PCC pole + 11kV V-arm + sagging drops & slack coils (GOLDEN)
8. `research/qa/part1-power_infra/09_wire_crossing_web_day.png` — 12m overhead Jaipur street wire crossing web (DAY)
9. `research/qa/part1-power_infra/10_pole_pcc_batch16_day.png` — 9m PCC pole instanced `batch=16` (13 draw calls, 60 FPS)
10. `research/qa/part1-power_infra/11_substation_bay_day.png` — Complete fenced 250kVA plinth substation bay with transparent chain-link cutout & 11kV skull sign (DAY)

Additional captures: `03_hpole_dt_night_lod0.png`, `12_feeder_pillar_golden.png`, `13_dg_set_125kva_golden.png`, `14_meter_bank4_day.png`.

---

## Shared Tool / Spec Notes (Reported Only — Untouched)

- `tools/objects/build_lods.py`: Volume-based auto-LOD2 selection can drop slender vertical legs/poles on tall lattice towers and H-pole assemblies when boxy equipment (transformer tanks, microwave drums) has larger individual bounding volumes. Worked around by hand-authoring clean `lod2` silhouettes for 9 tall `power_infra` assemblies after visual inspection in `/objectlab`.
- `samples/shop_sign_a.png` and `samples/shop_sign_ai_a.png` emit pre-existing `W-128` warnings in `npm run tex:qa` (untouched, outside scope).
