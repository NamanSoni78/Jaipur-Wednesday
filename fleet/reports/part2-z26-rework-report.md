# Part 2 Rework Report — Zone Z26 (Ajmer Road & Science Park)

- **Branch:** `part2/z26-rework`
- **PR:** `#76` (`Part2 z26 REWORK: Ajmer Road & Science Park — 13833 placements`)
- **Chunks (LOCKED):** `c0_14`..`c4_16` (15 chunks, `rect [0, 14, 4, 16]`)
- **Zone QA Gate (`python3 tools/part2/qa_zones.py --zone z26`):** **PASS — 0 errors, 0 warnings** (G0–G6 all 0/0)
- **Object QA Gate (`python3 tools/objects/qa_objects.py --category handmade_z26`):** **PASS — 0 errors, 0 warnings** (19 recipes)
- **Production Build (`npm run build`, Node 22):** **PASS** (exit 0)

## 1. Before vs. After (V0.19 Baseline → V3 GTA-6 Rework)

| Metric | V0.19 Baseline (5/10) | V3 GTA-6 Rework | Change |
| --- | ---: | ---: | --- |
| Total placements | 8,005 | **13,833** | **+5,828 (+72.8%)** |
| Curated distinct refs (zone / max chunk) | 153 / 82 | **331 / 198** | `<< GEO_CACHE_MAX 512` (zero thrash) |
| Custom `handmade_z26` 3D recipes | 0 | **19** | Studio-grade Jaipur architectural & transit kit |
| Solid 3D `handmade_z26` placements | 0 | **3,225** | 100% enclosed 3D volumes (zero flat cards) |
| 4-lane divided arterial segments (`roads.seg.4l_*`) | 0 | **351** | **+351** raised black asphalt (`y + 0.16 m`) |
| Total road modules / distinct road refs | 4,548 / 12 (41% mono-culture) | **5,058 / 36** | 100.0% G4 coverage, zero footpath fallbacks |
| Building coverage (`src: b*`) | 2,919 (1-wall cards) | **2,919 / 2,919 (100.0%)** across **3,381** parts | Warm Jaipur stucco, balconies, chhajjas, mumties |
| New street-life & transit (`src: new`) | 538 | **5,394** | **+4,856 (+902.6%)** |
| Overhead gantries / Metro viaduct spans / highmasts / bus shelters | 0 / 0 / 0 / 0 | **14 / 14 / 4 / 8** | Full NH-48 highway & Metro Orange Line skyline |
| Preserved + enriched hero setpiece parts | 77 | **125** + **2** Science Park pavilions | Balaji Mandir, Kanvar Kanan Park, Science Park, Metro |
| QA Gates (`qa_zones.py --zone z26`) | 0 errors | **0 errors, 0 warnings** | Perfect G0–G6 compliance |

## 2. Live 3D In-Engine WebGL Verification (`research/qa/part2-z26/`)

All **13 screenshots** (`1280×720`) were captured live in the Next.js WebGL viewer (`PORT=3005`) with `Part2Loader` suppressing procedural geometry (`B0 Rf0`) and visually audited via `view_file`:

- `01_sawai_jai_singh_4l_day.png` (`167.6K` tris, `B0 Rf0`), `02_sawai_jai_singh_4l_golden.png`, `03_sawai_jai_singh_4l_night.png`: Raised black 4-lane divided **Sawai Jai Singh Highway** (`c3_15`), median, streetlamps, vehicles, and warm Jaipur stucco 3D commercial showrooms with terracotta cornices and glowing ribbon windows.
- `04_balaji_mandir_day.png` (`122.1K` tris, `B0 Rf0`), `05_balaji_mandir_golden.png`, `06_balaji_mandir_night.png`: Hero **बस्सी के बाग वाले बालाजी** (`c2_16`) Nagara shikhara, pink sandstone torana arch, dhwaja stambha, deep stambh, jagati steps, courtyard walls, flower cart, and glowing twin chhatri lamps at night.
- `07_kanvar_kanan_park_day.png` (`367.5K` tris, `B0 Rf0`), `08_kanvar_kanan_park_golden.png`, `09_kanvar_kanan_park_night.png`: Unobstructed hero **Kanvar Kanan Park** (`c3_14`) pink sandstone baradari pavilion with checkered marble floor, triple-globe heritage lamps, flowerbeds, lawns, and warm multi-storey Sindhi Colony skyline.
- `10_metro_sikar_flyover_day.png` (`93.6K` tris): Unobstructed 3/4 view down the **14 elevated Jaipur Metro Orange Line viaduct spans** with orange-striped box girders beside 4-lane Sikar Road / Jhotwara flyover (`c0_14`).
- `11_ram_mandir_bazaar_golden.png` (`276.2K` tris, `G2 B0 Rf0`): Ram Mandir Road & Durga Marg golden-hour bazaar (`c3_16`) with glowing multi-storey shophouses, backlit signage friezes, raised asphalt road, and e-rickshaw.
- `12_bani_park_aerial_day.png` (`318.0K` tris, `G2 B0 Rf0`): Elevated aerial overview across **Bani Park Central** (`c4_15`) showing cohesive solid 3D Jaipur kothis, havelis, villas, balconies, and rooftop mumties.
- `13_science_park_pavilion_day.png` (`242.6K` tris, `G2 B0 Rf0`): Dead-center front view of the **Science Park Planetarium Pavilion** (`c2_14`) with twin-columned entry portico, glazed atrium, blue geodesic dome, and 4-lane Waterworks Road with green overhead NH-48 gantry.

## 3. Exclusive Path Hygiene

Only allowed Z26 rework files are modified on `part2/z26-rework` (`public/assets/objects/index.json` reverted before commit):
- `public/world/part2/z26/**` (`chunks/c{0..4}_{14..16}.json`, `zone.json`, `dossier.md`, `notes.md`)
- `public/assets/objects/catalog/handmade_z26/**` (`19 × .json` custom recipes)
- `research/qa/part2-z26/**` (`13 × .png` + `capture-stats.json`)
- `fleet/reports/part2-z26-rework-report.md`
