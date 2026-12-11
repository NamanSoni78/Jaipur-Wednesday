# Part 2 Rework Report — Zone Z26 (Ajmer Road & Science Park)

- **Branch:** `part2/z26-rework`
- **PR:** `#76` (`Part2 z26 REWORK: Ajmer Road & Science Park — 41621 placements`)
- **Chunks (LOCKED):** `c0_14`..`c4_16` (15 chunks, `rect [0, 14, 4, 16]`)
- **QA Gate (`python3 tools/part2/qa_zones.py --zone z26`):** **PASS** (0 errors)
- **Production Build (`npm run build`, Node 22):** **PASS** (exit 0)

## 1. Before vs. After (V0.19 Baseline → V0.20 GTA-6 Rework)

| Metric | V0.19 Baseline (5/10) | V0.20 GTA-6 Rework | Change |
| --- | ---: | ---: | --- |
| Total placements | 8,005 | **41,621** | **+33,616 (+419.9%)** |
| Curated distinct refs (zone / max chunk) | 153 / 82 | **577 / 441** | `< GEO_CACHE_MAX 512` (zero thrash) |
| 4-lane divided arterial segments (`roads.seg.4l_*`) | 0 | **199** | **+199** across all `cl=2` arterials |
| Total road modules / distinct road refs | 4,548 / 12 (41% mono-culture) | **6,832 / 40** | Mono-culture eliminated |
| Building placements (`src: b*`) | 2,919 (1 part/bldg) | **25,843** (8.85 parts/bldg, 2,919/2,919 = 100%) | True 3D 4-wall volumes |
| Side return walls / rear enclosure walls | 0 / 0 | **5,678 / 2,489** | Full 3D oblique-angle solidity |
| Upper stacks & side windows / rooftops / gates+pillars | 0 / 0 / 0 | **7,757 / 2,803 / 4,197** | Exemplar `z19`-grade architectural craft |
| New street-life placements (`src: new`) | 538 | **8,946** | **+8,408 (+1,562.8%)** |
| Overhead gantries / highmasts / transit shelters | 0 / 0 / 0 | **14 / 6 / 23** | Full highway corridor skyline |
| Preserved + enriched hero setpiece parts | 77 | **127** | Balaji Mandir, Kanvar Kanan Park, Metro Viaduct |

## 2. Live 3D In-Engine WebGL Verification (`research/qa/part2-z26/`)

All 12 screenshots (`1280×720`) were captured live in the Next.js WebGL viewer (`localhost:3000`) with browser cache warmed so `Part2Loader` settled before `INIT_TIMEOUT_MS = 4000` and suppressed procedural geometry (`B0 Rf0`):

- `01_sawai_jai_singh_4l_day.png` (`341.0K` tris, `B0 Rf0`): 4-lane Sawai Jai Singh Highway (`c3_15`), water tanker, SUV, scooter, twin highway LED poles, highmast tower, billboard, median planters, 3D commercial storefronts.
- `02_sawai_jai_singh_4l_golden.png` & `03_sawai_jai_singh_4l_night.png` (`335.1K` tris, `B0 Rf0`): Golden-hour and night highway lighting.
- `04_balaji_mandir_day.png` (`108.8K` tris, `B0 Rf0`), `05_balaji_mandir_golden.png`, `06_balaji_mandir_night.png`: Hero **बस्सी के बाग वाले बालाजी** (`c2_16`) Nagara shikhara, pink sandstone torana arch, dhwaja stambha, deep stambh, jagati steps, courtyard walls, flower cart, and twin chhatri lamps.
- `07_kanvar_kanan_park_day.png` (`819.9K` tris, `B0 Rf0`), `08_kanvar_kanan_park_golden.png`, `09_kanvar_kanan_park_night.png`: Unobstructed hero **Kanvar Kanan Park** (`c3_14`) pink sandstone baradari pavilion with checkered marble floor, triple-globe heritage lamps, flowerbeds, lawns, Kota walkways, and Sindhi Colony 3D kothis.
- `10_metro_sikar_flyover_day.png` (`168.6K` tris): Jaipur Metro Orange Line viaduct piers & 4-lane Sikar Road / Jhotwara flyover gateway (`c0_14`).
- `11_ram_mandir_bazaar_golden.png` (`464.3K` tris, `G2 B0 Rf0`): Ram Mandir Road & Durga Marg golden-hour bazaar (`c3_16`) with red kiosks, parked SUVs/trucks, neem/ashoka trees, and 3D mixed-use buildings.
- `12_bani_park_aerial_day.png` (`389.7K` tris, `G2 B0 Rf0`): Elevated aerial overview across Bani Park Central (`c4_15`) and Sawai Jai Singh Highway.

## 3. Exclusive Path Hygiene

Only allowed Z26 rework files are modified on `part2/z26-rework`:
- `public/world/part2/z26/**` (`chunks/c{0..4}_{14..16}.json`, `zone.json`, `dossier.md`, `notes.md`)
- `research/qa/part2-z26/**` (`12 × .png` + `capture-stats.json`)
- `fleet/reports/part2-z26-rework-report.md`
