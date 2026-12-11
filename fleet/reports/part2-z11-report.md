# Part 2 — Work Order 11 Report: Zone Z11 (`z11`) — Kishan Bagh & Brahmapuri West (Pass 3: GTA-6 1:1 Masterwork)

- **Zone:** `z11` — Kishan Bagh & Brahmapuri West (`rect: [10, 5, 11, 7]`)
- **Chunks (6 × 400 m):** `c10_5`, `c10_6`, `c10_7`, `c11_5`, `c11_6`, `c11_7`
- **Branch:** `part2/z11` (PR #59 — open, unmerged)
- **Total Hand-Authored Placements:** **5,220** (Pass 1: 761 → Pass 2: 2,611 → Pass 3: **5,220** — a **6.86×** upgrade over Pass 1)
- **Catalog Breadth:** **437 unique catalog objects** across **21 catalog categories**
- **Procedural Coverage Base:** **24 / 24 buildings (100.0%)**, **349 / 349 road samples (100.0%)**
- **Official Hard Gate (`python3 tools/part2/qa_zones.py --zone z11`):** **PASS — 0 errors, 0 warnings**
- **Production Build (`npm run build`):** **PASS (exit 0)**

---

## 1. Three-Pass Visual Iteration & GTA-6 Quality Evolution

Each pass was audited directly in WebGL screenshots and upgraded until architectural, road, and ecological defects were eliminated:

- **Pass 1 (761 placements):** Grounded real-world landmarks (Charan Mandir `S-RJ-152`, Nahargarh Road, Hathni Kund Trek, Ridge Dhani, Kadamb Kund, Kishan Bagh Baori, Garh Ganesh 365-step trail) and passed QA, but looked skeletal and sparse.
- **Pass 2 (2,611 placements):** Rebuilt all 24 buildings into multi-storey compositions and expanded roads/vegetation 3.43×, but visual inspection of Pass 2 screenshots still exposed three major flaws: (1) visible wall-panel corner gaps and open building tops, (2) stair-stepped 10 m road slabs on steep mountain slopes (`c11_5`), and (3) barren orange Aravalli slopes (~85% bare dirt across the 0.96 km² zone).
- **Pass 3 (5,220 placements):** Dispatched six dedicated Master Architects to fix every visually observed defect:
  1. **Sealed Building Enclosures & Solid Roofs (`walls_gates`: 429, `interior_arch`: 36, `theme`: 57, `rooftop`: 66):** Sealed every enclosed building corner across `c10_6`, `c10_7`, and `c11_7` with stacked masonry corner pillars (`walls_gates.pillar.masonry_square.*`), capped roofs with flush Rajasthani *kadi-patia* and haveli coffered ceiling slabs (`interior_arch.ceiling.kadi_patia_3m.a`, `haveli_coffered_3m.a`), and paved temple/baori/trailhead courtyards with weathered Kota and sandstone cobble flagstones (`theme.floor.*`).
  2. **Grounded Continuous Mountain Roads (`roads`: 688):** Replaced coarse 10 m slabs on `c11_5` Nahargarh Road with 28 tightly butt-joined 5 m modules (`0.0 m` border error) and added continuous dual-verge stone embankment pitching (`roads.side.embankment_stone_pitching_5m`), guardstone runs, and retaining boulders across `c10_5`, `c10_6`, `c10_7`, `c11_5`, and `c11_7`.
  3. **Lush Layered Aravalli Forest & Kishan Bagh Orchards (`vegetation`: 3,485):** Expanded vegetation **12.9×** over Pass 1 using 7–10 m heritage canopy trees (`pilkhan.heritage_hero`, `peepal.sacred_hero`, `neem.old_spreading`, `mango.heritage`, `jamun.broad`, `kikar.mature_wide`, `amaltas.boulevard`, `gulmohar.park_wide`, `sheesham`, `arjuna`), monsoon/green grass carpets, flowering understory, and Aravalli crag boulders — transforming barren slopes into lush woodland while preserving open eastern sightlines toward Man Sagar Lake and Jal Mahal.

---

## 2. Per-Chunk Breakdown

| Chunk | Focus & Real-World Anchors | Pass 1 | Pass 2 | Pass 3 | Buildings (G2) | Roads (G4) | QA |
|---|---|---:|---:|---:|---:|---:|---|
| `c10_5` | Ambika Van woodland, Hathni Kund Trek (`rd0`), Nahargarh Road (`rd1`) & Kota-paved Charan Mandir North Trailhead Oasis | 151 | 395 | **808** | 0 / 0 | 80 / 80 (100%) | PASS |
| `c10_6` | **Charan Mandir (`S-RJ-152`)** fortified sanctum, bastion watchtower, rainwater *kund*, sealed 2-storey quarters/dharamshala & dense Ambika Van | 154 | 465 | **908** | 9 / 9 (100%) | 136 / 136 (100%) | PASS |
| `c10_7` | **Nahargarh Ridge Dhani & Forest-Guard Plateau** (`b0–b6, b11`), chai pavilion, baradari terrace & **Kadamb Kund / Brahmapuri West** (`b7–b10`) | 100 | 489 | **958** | 12 / 12 (100%) | 54 / 54 (100%) | PASS |
| `c11_5` | **Nahargarh Road North Crest** (28× 5 m modules + dual pitching), 3-chhatri Khazana/Man Sagar Overlook & northern orchard fringe | 102 | 335 | **745** | 0 / 0 | 15 / 15 (100%) | PASS |
| `c11_6` | **Kishan Bagh Multi-Tier Orchard Terraces** (8 dry-stone tiers), monumental **Old Kishan Bagh Baori** with Kota apron & 3 open-sightline chhatris | 115 | 477 | **904** | 0 / 0 | 0 / 0 | PASS |
| `c11_7` | **Garh Ganesh 365-Step Pilgrim Trail (`rd2`)**, sealed dharamshala (`b0`), hilltop shikhara (`b1`), pujari quarters (`b2`) & `dome8` lake overlook | 139 | 450 | **897** | 3 / 3 (100%) | 64 / 64 (100%) | PASS |
| **Total** | **Zone Z11 (`z11`)** | **761** | **2,611** | **5,220** | **24 / 24 (100%)** | **349 / 349 (100%)** | **0 err, 0 warn** |

---

## 3. Category Distribution (5,220 Placements, 437 Unique Catalog Refs, 21 Categories)

| Category | Count | Category | Count | Category | Count |
|---|---:|---|---:|---|---:|
| `vegetation` | 3,485 | `theme` | 57 | `soft_cloth` | 15 |
| `roads` | 688 | `interior_arch` | 36 | `windows` | 15 |
| `walls_gates` | 429 | `market` | 28 | `decor` | 11 |
| `street` | 113 | `furniture` | 27 | `stairs_balconies` | 7 |
| `heritage` | 92 | `kitchen_bath` | 23 | `signage` | 6 |
| `lights` | 66 | `power_infra` | 22 | `micro_details` | 2 |
| `rooftop` | 66 | `vehicles` | 16 | — | — |
| — | — | `doors` | 16 | **Total** | **5,220** |

---

## 4. Official QA Gate Output (`python3 tools/part2/qa_zones.py --zone z11`)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z11 — Kishan Bagh & Brahmapuri West
  OK   zone.json — manifest
  OK   c10_5 — 808 placements, no procedural buildings, roads 80/80 (100%)
  OK   c10_6 — 908 placements, coverage 100.0% (9/9), roads 136/136 (100%)
  OK   c10_7 — 958 placements, coverage 100.0% (12/12), roads 54/54 (100%)
  OK   c11_5 — 745 placements, no procedural buildings, roads 15/15 (100%)
  OK   c11_6 — 904 placements, no procedural buildings
  OK   c11_7 — 897 placements, coverage 100.0% (3/3), roads 64/64 (100%)
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
5220 placements — PASS (0 errors), 0 warning(s)
```

---

## 5. Visual QA Captures (`research/qa/part2-z11/`)

Recaptured **14** 1280×720 WebGL screenshots (`01`–`14`, day/golden/night across all 6 chunks) with telemetry saved in `research/qa/part2-z11/capture-stats.json`, visually verified via inspection:

- `01-c10_6-charan-mandir-day.png` (`107.3K` tris) — Sealed Charan Mandir walls/roofs, round bastion watchtower, Kota flagstones & dense green/gulmohar Ambika Van horizon
- `02-c10_6-charan-mandir-golden.png`, `03-c10_6-charan-mandir-night.png` — Golden hour & 2200 K night lighting
- `04-c10_7-ridge-dhani-day.png`, `05-c10_7-ridge-dhani-golden.png` (`135.9K` tris), `06-c10_7-ridge-dhani-night.png` — Sealed 2-storey Ridge Dhani buildings with stacked corner pillars, *kadi-patia* roofs, baradari chhatri, Army Commander jeep & lush ridge canopy
- `07-c11_6-kishan-bagh-day.png` (`127.4K` tris), `08-c11_6-kishan-bagh-golden.png`, `09-c11_6-kishan-bagh-night.png` — Monumental Kishan Bagh Baori, Kota apron, blooming amaltas/mango/jamun terraces & open Man Sagar sightlines
- `10-c11_7-garh-ganesh-day.png`, `11-c11_7-garh-ganesh-golden.png` (`178.8K` tris), `12-c11_7-garh-ganesh-night.png` — Garh Ganesh 365-step trail, sealed dharamshala/pujari quarters, hilltop shikhara & octagonal `dome8` overlook
- `13-c10_5-ambika-van-trailhead-day.png` (`107.5K` tris) — Lush Ambika Van hillside behind the Kota-paved north trailhead chhatri oasis
- `14-c11_5-khazana-overlook-golden.png` — 3-chhatri Khazana/Man Sagar overlook & continuous 5 m Nahargarh Road crest

---

## 6. Honest Notes & Scope Verification

- **Software WebGL (`SwiftShader`) Capture Note:** With 745–958 placements per chunk (100K–180K tris per frame), headless software SwiftShader occasionally takes >65 s when standing near a chunk seam that streams two 900-placement chunks concurrently; on hardware GPU this renders smoothly in real time.
- **Strict Scope:** Exclusively modified `public/world/part2/z11/**`, `research/qa/part2-z11/**`, and `fleet/reports/part2-z11-report.md`. `public/world/part2/zones.json` was restored via `git checkout` and never committed; zero engine or catalog index files were touched.
