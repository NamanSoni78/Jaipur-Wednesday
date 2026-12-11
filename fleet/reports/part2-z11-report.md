# Part 2 — Work Order 11 Report: Zone Z11 (`z11`) — Kishan Bagh & Brahmapuri West (Pass 2: GTA-6 1:1 Architectural Rebuild)

- **Zone:** `z11` — Kishan Bagh & Brahmapuri West (`rect: [10, 5, 11, 7]`)
- **Chunks (6 × 400 m):** `c10_5`, `c10_6`, `c10_7`, `c11_5`, `c11_6`, `c11_7`
- **Branch:** `part2/z11` (PR #59 — not merged)
- **Total Hand-Authored Placements:** **2,611** (upgraded 3.43× from Pass 1's 761 placements) across **389 unique catalog objects** and **20 catalog categories**
- **Procedural Coverage Base:** **24 / 24 buildings (100.0%)**, **349 / 349 road samples (100.0%)**
- **Official Hard Gate (`python3 tools/part2/qa_zones.py --zone z11`):** **PASS — 0 errors, 0 warnings**
- **Production Build (`npm run build`):** **PASS (exit 0)**

---

## 1. Pass 2 Architectural Upgrade Summary

Pass 1 (761 placements) established real-world grounding and passed QA, but visual inspection revealed three critical quality gaps against the GTA-6 1:1 target: sparse open wall planes instead of solid enclosed buildings, barren hillsides (~270 vegetation placements vs. 2,009 procedural trees), and visible dirt gaps between road segments.

Pass 2 rebuilt every chunk individually via dedicated per-chunk architects:
1. **Full Enclosed Multi-Storey Architecture & Interiors:** Every one of the 24 procedural footprints (`c10_6.b0–b8`, `c10_7.b0–b11`, `c11_7.b0–b2`) is now a complete, enclosed 1–3 storey Rajasthani building with stacked masonry walls (`walls_gates` + `rooftop.parapet.*`), carved doorways (`doors.*`), pierced stone jaali windows (`windows.*`), sandstone chhajjas and jharokha balconies (`stairs_balconies.*`), rooftop life (`mumty`, water tanks, solar array, drying charpais, spice chatais, pickle jars), and furnished interiors (`furniture.*`, `market.*`, `kitchen_bath.*`).
2. **Continuous Gap-Free Mountain Roads & Pilgrim Trails:** Upgraded `roads.*` to **526 placements** with tightly spaced carriageway decks, curve modules, Kota/red-oxide footpaths, stone embankment pitching, guardstone runs, drainage culverts, PCC electric poles (`power_infra.*`), and 2200 K heritage lamps (`lights.*`). All border endpoints stitch within ≤ 2.0 m of `z06`, `z07`, `z10`, `z12`, and `z15`.
3. **Lush Aravalli Woodland & Multi-Tier Kishan Bagh Orchards:** Expanded `vegetation.*` to **1,377 placements** — multi-species canopy (`neem`, `kikar`, `mango`, `jamun`, `peepal`, `arjuna`, `pilkhan`, `sheesham`, `amaltas`, `gulmohar`, `date_palm`), thorny understory (`ber_thorny`, `thorny_scrub`, `lantana`, `oleander`, `bougainvillea`, `cactus.thor`), and Aravalli crag boulders, fallen logs, dead snags, and leaf litter — while keeping eastern sightlines from Kishan Bagh toward Man Sagar Lake and Jal Mahal completely open.

---

## 2. Per-Chunk Breakdown

| Chunk | Character & Real-World Anchor | Placements | Buildings (G2) | Roads (G4) | QA Status |
|---|---|---:|---:|---:|---|
| `c10_5` | Ambika Van woodland, Hathni Kund Trek (`rd0`), Nahargarh Road (`rd1`) & Charan Mandir North Trailhead Rest Oasis | 395 | 0 / 0 | 80 / 80 (100%) | OK (0 err, 0 warn) |
| `c10_6` | **Charan Mandir (`S-RJ-152`)** fortified sanctum, round bastion watchtower, rainwater *kund*, 2-storey priest quarters/dharamshala & Nahargarh Road | 465 | 9 / 9 (100%) | 136 / 136 (100%) | OK (0 err, 0 warn) |
| `c10_7` | **Nahargarh Ridge Dhani & Forest-Guard Plateau** (`b0–b6, b11`), chai pavilion (`b2`), baradari overlook (`b5–b6`) & **Kadamb Kund Stepwell / Brahmapuri West Edge** (`b7–b10`) | 489 | 12 / 12 (100%) | 54 / 54 (100%) | OK (0 err, 0 warn) |
| `c11_5` | **Nahargarh Road North Crest**, 3-chhatri Khazana / Man Sagar Scenic Overlook Terrace, Aravalli slopes & northern orchard fringe | 335 | 0 / 0 | 15 / 15 (100%) | OK (0 err, 0 warn) |
| `c11_6` | **Kishan Bagh Multi-Tier Orchard Terraces**, dry-stone retaining walls, irrigation channels, monumental **Old Kishan Bagh Baori**, Kota morning-walker promenade & 3 open-sightline chhatris | 477 | 0 / 0 | 0 / 0 | OK (0 err, 0 warn) |
| `c11_7` | **Garh Ganesh 365-Step Pilgrim Trail (`rd2`)**, 2-storey approach dharamshala (`b0`), hilltop Ganesh shikhara (`b1`), pujari quarters & prasad store (`b2`) & octagonal lake viewpoint chhatri (`dome8`) | 450 | 3 / 3 (100%) | 64 / 64 (100%) | OK (0 err, 0 warn) |
| **Total** | **Zone Z11 (`z11`)** | **2,611** | **24 / 24 (100%)** | **349 / 349 (100%)** | **PASS (0 err, 0 warn)** |

---

## 3. Category Distribution (2,611 Placements, 389 Unique Catalog Refs)

| Category | Count | Category | Count |
|---|---:|---|---:|
| `vegetation` | 1,377 | `vehicles` | 16 |
| `roads` | 526 | `doors` | 16 |
| `walls_gates` | 276 | `windows` | 15 |
| `heritage` | 92 | `market` | 15 |
| `street` | 83 | `soft_cloth` | 12 |
| `lights` | 51 | `stairs_balconies` | 7 |
| `rooftop` | 43 | `signage` | 6 |
| `furniture` | 27 | `decor` | 5 |
| `power_infra` | 22 | `theme` | 3 |
| `kitchen_bath` | 17 | `micro_details` | 2 |

---

## 4. Official QA Gate Output (`tools/part2/qa_zones.py --zone z11`)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z11 — Kishan Bagh & Brahmapuri West
  OK   zone.json — manifest
  OK   c10_5 — 395 placements, no procedural buildings, roads 80/80 (100%)
  OK   c10_6 — 465 placements, coverage 100.0% (9/9), roads 136/136 (100%)
  OK   c10_7 — 489 placements, coverage 100.0% (12/12), roads 54/54 (100%)
  OK   c11_5 — 335 placements, no procedural buildings, roads 15/15 (100%)
  OK   c11_6 — 477 placements, no procedural buildings
  OK   c11_7 — 450 placements, coverage 100.0% (3/3), roads 64/64 (100%)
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
2611 placements — PASS (0 errors), 0 warning(s)
```

---

## 5. Visual QA Captures (`research/qa/part2-z11/`)

Captured **14** 1280×720 WebGL screenshots across day (`t=11.5`), golden hour (`t=17.4`), and night (`t=21.5`) covering all 6 chunks, with metadata logged in `research/qa/part2-z11/capture-stats.json`:

- `01-c10_6-charan-mandir-day.png` — Charan Mandir `S-RJ-152` fortified complex, watchtower, shikhara & Ambika Van (`ready=True`, 58.6K tris)
- `02-c10_6-charan-mandir-golden.png` — Charan Mandir sanctuary, rainwater *kund* & fortified perimeter at golden hour (`ready=True`, 77.9K tris)
- `03-c10_6-charan-mandir-night.png` — Charan Mandir warm 2200 K heritage lamps & brass diyas (`ready=True`)
- `04-c10_7-ridge-dhani-day.png` — Ridge Dhani enclosed 2-storey buildings, chai pavilion, forest outpost & chhatri terrace (`ready=True`, 73.8K tris)
- `05-c10_7-ridge-dhani-golden.png` — Ridge Dhani plateau & baradari lake terrace at golden hour (`ready=True`)
- `06-c10_7-ridge-dhani-night.png` — Ridge Dhani chai veranda & 2200 K lamps at night (`ready=True`)
- `07-c11_6-kishan-bagh-day.png` — Kishan Bagh monumental stepwell *baori* & terraced mango/jamun orchards (`ready=True`, 127.6K tris)
- `08-c11_6-kishan-bagh-golden.png` — Kishan Bagh baradari overlook & orchard slopes toward Man Sagar (`ready=True`)
- `09-c11_6-kishan-bagh-night.png` — Kishan Bagh *baori* & morning-walker promenade lamps (`ready=True`)
- `10-c11_7-garh-ganesh-day.png` — Garh Ganesh 2-storey dharamshala, 365-step trail, hilltop shikhara & pujari quarters (`ready=True`, 100.8K tris)
- `11-c11_7-garh-ganesh-golden.png` — Garh Ganesh octagonal lake viewpoint chhatri (`dome8`) & pilgrim steps at golden hour
- `12-c11_7-garh-ganesh-night.png` — Garh Ganesh temple complex & starry ridge night view (`ready=True`, 142.9K tris)
- `13-c10_5-ambika-van-trailhead-day.png` — Charan Mandir north trailhead rest chhatri, *pyau*, sacred peepal & Ambika Van woodland (`ready=True`, 59.2K tris)
- `14-c11_5-khazana-overlook-golden.png` — Khazana / Man Sagar 3-chhatri scenic overlook, Kota deck & Nahargarh Road crest (`ready=True`, 43.3K tris)

---

## 6. Scope & Clean-Diff Verification

- Exclusively modified files inside Z11's authorized deliverable paths (`public/world/part2/z11/**`, `research/qa/part2-z11/**`, `fleet/reports/part2-z11-report.md`).
- `public/world/part2/zones.json` restored via `git checkout -- public/world/part2/zones.json` after visual QA capture (never committed).
- Zero edits to engine code, `public/assets/objects/index.json`, or any other zone.
- All 2,611 placements use existing verified catalog objects (`G1: 0 errors`); no unindexed `handmade_z11` recipes required.
