# Part 4 — Work Order 10 Report: `kitchen_bath` (Geometry-First Rebuild & Vision Pass)

- **Branch:** `part4/w10` (baseline `f18672c`, V0.20.0)
- **Scope:** `public/assets/objects/catalog/kitchen_bath/**/*.json` (**322** recipes) & `public/assets/objects/tex/kitchen_bath/*.png` (**42** textures)
- **QA Evidence:** `research/qa/part4-w10/` (**22** curated PNGs, all ≤173.2 KB, plus `capture_w10.mjs`)
- **Vision Ledger:** `fleet/part4/w10/vision-ledger.jsonl` (1-to-1 matched to committed QA frames)

---

## 1. Executive Summary & Geometry-First Upgrades

All **322** `kitchen_bath` recipes (`cookware: 68`, `bath: 64`, `gas: 52`, `storage: 52`, `furn: 50`, `util: 36`) and **42** textures were upgraded with a geometry-first rebuild on hero props, supersampled 128px→64px PBR textures, calibrated no-envMap metallic materials, double-sided open vessels, glowing night embers/LEDs, and 3–6 Indian variants per colorable object.

- **Zero deleted or renamed IDs** (all 91 world-referenced IDs preserved in-place with intact bboxes).
- **Index surgically updated:** Only the 322 `kitchen_bath` entries in `public/assets/objects/index.json` were updated (all 6,104 total catalog objects preserved).

### Key Geometry Rebuilds
- **All 9 Indian Gas Stoves (`stove_2b_*`, `stove_3b_*`, `stove_4b_*`):** Re-sculpted from flat black slabs into stepped brushed stainless / tempered glass decks with tilted front control fascias, red brand badges, ergonomic front rotary knobs with red pointers, recessed stainless drip trays, two-tier golden brass burner crowns, cast-iron pan-support prongs, rubber legs, and brass rear gas inlet elbows.
- **Commercial 19kg LPG Cylinder (`cylinder_19kg.fresh`):** Re-sculpted smooth 12-segment lathe with stepped foot-ring, vivid Indane commercial cobalt blue painted steel (`lpg_commercial_blue_a`), crisp red/white safety stencil band (`lpg_stencil_band_a`), pure blue collar struts & shroud ring, brass valve spindle, and red safety cap.
- **All 7 Pressure Cookers (`cooker_2l..7_5l`, `cooker_handi_3l`, `cooker_copper_bottom`):** Re-sculpted gleaming stainless/copper-bottom lathes with black neoprene lid gasket rings, brass vent stems + polished chrome whistle weights, vivid red fusible safety plugs, riveted stainless mounting brackets, double-tier Bakelite main handles, and opposing helper ear-handles.
- **Halwai Brass Kadhai (`kadhai_brass_halwai.a`):** Re-sculpted double-sided hammered golden brass wok with rolled flared lip, warm fire-patina exterior base, and riveted forged-iron U-loop ear-handles.
- **Contour Bath Mat (`mat_nonslip_contour.a`):** Rebuilt U-cutout from 3 non-overlapping boxes to eliminate the concave polygon extrusion black-triangle artifact.
- **Double-Sided Open Vessels & Baskets:** Fixed backface culling on `basket_bamboo_tokri.a`, `jug_copper_set.a`, kadhais, patilas, thalis, buckets, drums, and sinks.

---

## 2. Verbatim QA Gate Outputs

```text
$ python3 tools/objects/qa_objects.py --category kitchen_bath
category           objects  errors  warnings
kitchen_bath           322       0         0
------------------------------------------------------------------------------
322 recipes — PASS (0 errors), 0 warning(s)

$ python3 tools/textures/qa_textures.py --category kitchen_bath
Summary: 42 file(s), 0 errors, 0 warnings
```

---

## 3. Systemic PBR Note for Part 3 Engine Team

Because `/objectlab` lacks a bright PMREM HDRI environment map, Three.js `MeshStandardMaterial` surfaces with `metalness >= 0.85` collapse to charcoal/black. All `kitchen_bath` metals and mirrors were calibrated to read vividly under DAY, GOLDEN, and NIGHT lighting right now (`steel: metalness 0.46–0.48, roughness 0.24, #eef3f8`; `chrome: metalness 0.48, roughness 0.20, #f2f6fa`; `brass: metalness 0.42–0.50, roughness 0.26–0.28, #f8d46a`; `copper: metalness 0.42–0.44, roughness 0.26–0.28, #f2a06c`; `mirror glass: metalness 0.30, roughness 0.08, #d8eefc`; `cast iron: metalness 0.36–0.38, roughness 0.50–0.52, #525862`).

---

## 4. Textures Upgraded & Added (`public/assets/objects/tex/kitchen_bath/`)

13 textures supersampled at 128×128 and LANCZOS-downsampled to crisp 64×64 (0 QA errors, 0 warnings):
- **Upgraded (7):** `steel_utensil_a.png`, `copper_hammered_a.png`, `lpg_stencil_band_a.png`, `ceramic_glazed_a.png`, `glass_jar_a.png`, `plastic_bucket_a.png`, `cast_iron_tawa_a.png`
- **New (6):** `steel_hammered_a.png`, `brass_hammered_a.png`, `lpg_commercial_blue_a.png`, `jaipur_tile_blue_a.png`, `enamel_melamine_a.png`, `wood_teak_kitchen_a.png`

## Wave 2 — Hero Diorama & LPG Cylinder Geometry Re-Sculpt

Following owner review, 13 high-visibility hero dioramas and LPG cylinders were re-sculpted from scratch for true GTA-6 silhouette, material contrast, and lived-in Indian kitchen/bath storytelling, then visually verified in `/objectlab`:

- **Kitchen Stove + Cylinder Corner Dioramas** (`set_stove_cyl_corner.a`, `set_stove_cyl_worn.a`, `set_glass_stove_cyl.a`, 876 tris): oiled-teak counter with lower storage shelf holding a stainless patila and brass masala dabba, granite top, Jaipur blue-pottery tile backsplash, sculpted 2-burner stove with 45° X-cross grates and a gleaming stainless chai pan, 14 kg signal-red cylinder with 120° radial collar struts, brass regulator, and flush connected orange Suraksha hose (`w10-gas-set-corner-golden.png`).
- **Commercial Halwai Bhatti Diorama** (`set_bhatti_commercial.a`, 764 tris): heavy cast-iron halwai frame with horizontal gas inlet, warm-amber emissive flame crown, hammered golden brass halwai kadhai seated on the burner, 19 kg Indane blue cylinder with red/white stencil band, 120° collar struts, brass regulator, and flush orange hose (`w10-gas-bhatti-commercial.png`).
- **Kitchen Sink + Bartan Rack Diorama** (`sink_with_drainer.a`, 876 tris): seamless oiled-teak cabinet with chrome handles on a black plinth, granite counter with recessed gleaming stainless basin and ribbed drainboard, horizontal swan-neck faucet, Jaipur blue-pottery backsplash, and wall-mounted stainless bartan stand holding 6 upright plates and 3 tumblers (`w10-furn-sink-drainer.png`).
- **Corner Bathing Diorama** (`corner_bathing_set.a`, 404 tris): Jaipur blue-pottery tile wall panel with horizontal chrome tap and soap ledge with yellow soap bar, cobalt 20 L bucket with chrome pivot lugs, and oiled-teak patra stool holding a matching cobalt mug (`w10-bath-corner-set.png`).
- **7 Upright LPG Cylinders** (`cylinder_14kg.fresh/capped/weathered/rusty`, `cylinder_19kg.weathered`, `cylinder_5kg.fresh/weathered`, 324 tris): smooth 12-segment lathe silhouettes, crisp `lpg_stencil_band_a` / `lpg_commercial_blue_a`, true 120° radial collar struts, shroud ring, and brass valve (`w10-gas-cyl14-fresh.png`).
