# Part 2 — Zone Z05 Rework Report: Eastern Hills & Agra Road Wilds

- **Zone ID:** `z05` (`Eastern Hills & Agra Road Wilds`)
- **Branch:** `part2/z05-rework` (branched off `origin/main` post-V0.19.0)
- **Total Placements:** **8,721** (up from 4,956 in V0.19.0; **+3,765 net additions**)
- **Bespoke Hero Assets:** **10** multi-part PBR recipes in `public/assets/objects/catalog/handmade_z05/` (**27** live deployments, **0** orphans)
- **Unique Catalog Refs:** **244** (100% catalog-verified, including all 10 `handmade_z05` recipes)
- **Authorship Profile:** **8,721 / 8,721 (100.00%) unique `why`s**, **0 duplicate `why`s**, **0 repeated 5-word tails (0.00%, down from 86%)**, **0 semantic/botanical mismatches (down from 103)**
- **Hard Gates:**
  - `python3 tools/objects/qa_objects.py --category handmade_z05` → **PASS (`10 recipes — 0 errors, 0 warnings`)**
  - `python3 tools/part2/qa_zones.py --zone z05` → **PASS (`8721 placements — 0 errors, 0 warnings` across all 7 gates `G0`–`G6`)**
  - `next build --webpack` → **PASS (exit 0)**

---

## 1. Addressing Every V0.19.0 Fleet Review Finding & Visual Quality Bar

| Review Finding / Quality Bar | Before (V0.19.0) | After (Z05 Rework) |
|---|---|---|
| **7 wilderness chunks sparse / script-scatter** | `26–90` placements/chunk (`c19_5` had 26 identical rocks) | **510–525 placements/chunk** (`c18_4`: 510, `c18_5`: 515, `c18_6`: 525, `c18_7`: 525, `c19_5`: 510, `c19_6`: 520, `c19_7`: 515) matching Z02 sanctuary density |
| **Bespoke East Jaipur hero landmarks** | Generic catalog kitbashes only | **10 bespoke `handmade_z05` PBR recipes** (27 placements, 0 orphans): Amagarh Fort watchtower, Reserve arch, leopard machan, SH-55 petrol canopy, dharamkanta gantry, dhaba charpai canopy, gangsaw shed, marble slab rack, Vaishno Devi Makrana torana, shamshan pyre platform |
| **Repeated 5-word `why` tails** | 86% shared repeated 5-word tails; 16× `"exposed Aravalli..."` | **0.00% (0 / 8,721)** repeated 5-word tails; **100.00% unique `why`s** |
| **Semantic sloppiness (date palm / bougainvillea)** | 103 hits labeling `date_palm` & `bougainvillea` as `"semi-arid shade tree"` | **0 hits** — accurate species semantics across all 8,721 placements |
| **Vaishno Devi Mandir summit precinct (`c19_9`)** | Sparse summit temple pad | **200 placements** with dual carved Makrana toranas, pilgrim forecourt, parikrama benches, brass diyas, and summit groves |
| **Urban corridor (`c17_7`–`c17_9`, `c18_3`, `c19_3`, `c19_4`)** | Praised as genuinely good | **100% existing geometry, coordinates, and urban fabric preserved** + upgraded with bespoke SH-55 hero setpieces |
| **Visual verification (`/objectlab` + HUD)** | Unverified blind edits | **Visually inspected** 4 hero `/objectlab` renders & 6 multi-time-of-day HUD captures; caught & fixed outward knee braces on `amagarh_reserve.arch.a` |

---

## 2. Bespoke `handmade_z05` PBR Asset Ledger (10 Recipes, 27 Deployments, 0 Orphans)

| Recipe ID | Class | Tris (LOD0/1/2) | Budget | Deployments |
|---|---|---|---|---|
| `handmade_z05.fort.amagarh_watchtower.ruin.a` | `hero` | `328 / 80 / 40` | `3000/1000/350` | ×3 (`c18_7` ×2, `c19_6` ×1) |
| `handmade_z05.gate.amagarh_reserve.arch.a` | `hero` | `452 / 108 / 60` | `3000/1000/350` | ×2 (`c18_6`, `c19_6`) |
| `handmade_z05.highway.dhaba_charpai_canopy.a` | `hero` | `600 / 44 / 24` | `3000/1000/350` | ×3 (`c19_3`, `c18_3`, `c18_8`) |
| `handmade_z05.highway.dharamkanta_gantry.a` | `hero` | `132 / 72 / 36` | `3000/1000/350` | ×2 (`c19_3`, `c19_4`) |
| `handmade_z05.highway.petrol_canopy.sh55.a` | `hero` | `300 / 36 / 24` | `3000/1000/350` | ×2 (`c19_3`, `c17_9`) |
| `handmade_z05.industrial.marble_slab_rack.a` | `default` | `96 / 60 / 60` | `350/140/60` | ×5 (`c19_3` ×2, `c17_9` ×2, `c19_4` ×1) |
| `handmade_z05.industrial.stone_gangsaw_shed.a` | `hero` | `132 / 60 / 36` | `3000/1000/350` | ×2 (`c19_3`, `c17_9`) |
| `handmade_z05.reserve.leopard_machan_tower.a` | `hero` | `400 / 24 / 24` | `3000/1000/350` | ×4 (`c18_5`, `c18_6`, `c18_7`, `c19_5`) |
| `handmade_z05.temple.vaishno_torana.gate.a` | `hero` | `936 / 104 / 52` | `3000/1000/350` | ×2 (`c19_9`, `c19_8`) |
| `handmade_z05.village.shamshan_pyre_platform.a` | `hero` | `108 / 36 / 24` | `3000/1000/350` | ×2 (`c18_8` ×2) |

---

## 3. Per-Chunk Coverage & Placement Ledger (21 Chunks — 8,721 Total)

| Chunk | Placements | Building Coverage | Road Coverage | Primary Character |
|---|---:|---|---|---|
| `c17_3` | 81 | 100.0% (13/13) | 104/104 (100%) | NW foothill boundary & road stitch |
| `c17_4` | 259 | 100.0% (19/19) | 233/233 (100%) | Western spur foothills & lane network |
| `c17_5` | 39 | 100.0% (6/6) | 26/26 (100%) | Aravalli lower scarp apron |
| `c17_6` | 38 | 100.0% (5/5) | 2/2 (100%) | Western ridge edge |
| `c17_7` | 246 | 100.0% (58/58) | 157/157 (100%) | Galta Gate / Ganesh Bazar transition |
| `c17_8` | 426 | 100.0% (156/156) | 207/207 (100%) | Dense basti & bazaar fabric |
| `c17_9` | 1,139 | 100.0% (445/445) | 371/371 (100%) | Agra Road / SH-55 urban industrial edge + petrol canopy, gangsaw shed, marble racks |
| `c18_3` | 691 | 100.0% (212/212) | 439/439 (100%) | Jaisinghpura Khor urban corridor + dhaba charpai canopy |
| `c18_4` | 510 | 100.0% (4/4) | 23/23 (100%) | Amagarh Reserve northern valley & dry-deciduous scrub |
| `c18_5` | 515 | — | — | Amagarh Reserve western massif + leopard machan tower |
| `c18_6` | 525 | — | 33/33 (100%) | Amagarh Reserve check-post, entrance arch, leopard machan, water-guzzler & Bhairon saddle |
| `c18_7` | 525 | — | — | Amagarh Fort ruin crown (twin watchtowers, bastions, chhatri, tanka) + machan |
| `c18_8` | 234 | 100.0% (63/63) | 126/126 (100%) | East Valley village chowk, dhaba canopy & shamshan (2 pyre platforms) |
| `c18_9` | 243 | 100.0% (16/16) | 3/3 (100%) | Southern valley terraces & goat-herder trail |
| `c19_3` | 947 | 100.0% (279/279) | 691/691 (100%) | SH-55 Jamwa Ramgarh highway spine: petrol canopy, dharamkanta, dhaba, gangsaw shed, marble yards |
| `c19_4` | 289 | 100.0% (99/99) | 169/169 (100%) | Parwat Colony / SH-55 industrial weighbridge & marble rack yard |
| `c19_5` | 510 | — | — | Amagarh eastern wilderness & hillside leopard machan (was 26 identical rocks) |
| `c19_6` | 520 | — | 13/13 (100%) | Raghunath Watch-Post Spur (watchtower ruin) & eastern reserve arch |
| `c19_7` | 515 | — | 49/49 (100%) | Amagarh Summit Overlook Chhatri (196 m), Hanuman shrine & Aravalli crest |
| `c19_8` | 269 | 100.0% (2/2) | 11/11 (100%) | Vaishno Devi Pilgrim Ascent, lower torana gate, pyau & resting alcoves |
| `c19_9` | 200 | 100.0% (4/4) | 22/22 (100%) | Shree Mata Vaishno Devi hilltop mandir precinct & summit Makrana torana |
| **TOTAL** | **8,721** | **100.0% (1,381/1,381)** | **100%** | **All 21 chunks PASS** |

---

## 4. Visual Verification Summary (`/objectlab` & In-Engine HUD)

- **ObjectLab Asset QA:** Visually inspected 4 bespoke hero assets in headless Chromium (`/objectlab?object=<id>&light=day`): `amagarh_watchtower.ruin.a`, `vaishno_torana.gate.a`, `petrol_canopy.sh55.a`, and `amagarh_reserve.arch.a`. Caught outward-leaning diagonal knee braces on `amagarh_reserve.arch.a` and corrected them to angle inward cleanly into the header beam (`rz = ±34°`).
- **In-Engine Vista QA:** Visually verified 6 terrain-grounded HUD captures (`c18_7` Amagarh Fort day, `c18_6` Amagarh Reserve arch & machan day, `c19_3` SH-55 highway day & night, `c19_9` Vaishno Devi Mandir day & golden hour), confirming grounded masonry shadows, warm night soffit downlights on the SH-55 petrol canopy, and golden-hour Makrana marble lighting on the torana gateway.

---

## 5. Verbatim QA Gate Outputs

### `python3 tools/objects/qa_objects.py --category handmade_z05`
```text
category           objects  errors  warnings
handmade_z05            10       0         0
------------------------------------------------------------------------------
10 recipes — PASS (0 errors), 0 warning(s)
```

### `python3 tools/part2/qa_zones.py --zone z05`
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
8721 placements — PASS (0 errors), 0 warning(s)
```
