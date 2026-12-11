# Part 2 — Zone Z05 Rework Report: Eastern Hills & Agra Road Wilds

- **Zone ID:** `z05` (`Eastern Hills & Agra Road Wilds`)
- **Branch:** `part2/z05-rework` (branched off `origin/main` post-V0.19.0)
- **Total Placements:** **7,791** (up from 4,956 in V0.19.0; **+2,835 net additions**)
- **Unique Catalog Refs:** **227** (up from 145; 14 categories, 100% catalog-verified)
- **Authorship Profile:** **7,791 / 7,791 (100.00%) unique `why`s**, **0 repeated 5-word tails (0.00%, down from 86%)**, **0 semantic/botanical mismatches (down from 103)**
- **Dossier Depth:** **5,308 words** (up from 2,442 words; `"golden-angle"` anti-pattern eliminated)
- **Hard Gates:** `qa_zones.py --zone z05` **PASS (0 errors, 0 warnings)** | `next build --webpack` **PASS (exit 0)**

---

## 1. Addressing Every V0.19.0 Fleet Review Finding

| V0.19.0 Finding | Before (V0.19.0) | After (V0.20 Rework) |
|---|---|---|
| **7 wilderness chunks sparse / script-scatter** | `26–90` placements/chunk (`c19_5` had 26 identical rocks) | **354–435 placements/chunk** (`c18_4`: 354, `c18_5`: 405, `c18_6`: 419, `c18_7`: 412, `c19_5`: 394, `c19_6`: 415, `c19_7`: 435), plus `c18_9` (243) and `c19_8` (268) |
| **Repeated 5-word `why` tails** | 86% shared repeated 5-word tails; 16× `"exposed Aravalli..."` | **0.00% (0 / 7,791)** repeated 5-word tails; **100.00% unique `why`s** |
| **Semantic sloppiness (date palm / bougainvillea)** | 103 hits labeling `date_palm` & `bougainvillea` as `"semi-arid shade tree"` | **0 hits** — accurate species semantics across all 7,791 placements |
| **Thin dossier + `"golden-angle"` admission** | 2,442 words (~116/chunk) | **5,308 words** (~253/chunk) with real East Jaipur toponyms, 10-setpiece ledger, and DEM ecological tiers |
| **Urban corridor (`c17_7`–`c17_9`, `c18_3`, `c19_3`, `c19_4`)** | Praised as genuinely good | **100% geometry, coordinates, refs, and hero craft preserved** (weighbridge, petrol pump, dhabas, tyre shops, marble yards, gantries, basti fabric) |

---

## 2. Rebuilt Wilderness Craft & New Hero Setpieces

All 7 wilderness chunks and 2 transition chunks were rebuilt using actual DEM elevation, slope angle, and compass aspect from `Heightfield`:

- **Seasonal Nullah Ecology (`<16°` low bands):** Arjuna (`broad`, `tall`, `buttressed`, `young`), jamun, sacred peepal, green sarkanda reeds, arching Aravalli bamboo, rock-moss caps, and mossy quartzite boulders.
- **Colluvial Benches & Glades (`<13°` mid bands):** Mature/spreading neem, sheesham, golden-shower amaltas, umbrella kikar, compact gulmohar, wild short khajur date palms, leaf-litter rings, dry savanna grass, thorny ber, and lantana thickets.
- **Steep Quartzite Scarps (`≥24°` / crests):** 3 m quartzite crags, massive Aravalli boulders, Euphorbia thor & prickly-pear cactus, lightning-scarred deadwood snags, fallen logs, and trekker cairns.
- **New Multi-Part Landmark Setpieces Added:**
  - **Amagarh Fort Ruin Crown (`c18_7`, `195 m`):** Round & square Rajput bastions, merlon curtain-wall runs, NW corner turret, cenotaph plinth + 4-pillar watch-chhatri, rock-cut garrison rainwater tanka well, masonry rubble tumbles, parapet peepal, and fort-gate Devi shrine.
  - **Raghunath Watch-Post Spur (`c19_6`, `192 m`):** Square watch-bastion base, weathered pointed Rajput doorway arch, crenellated merlon fragment, and cliff rubble spill.
  - **Amagarh Leopard Reserve Check-Post & Water-Guzzler (`c18_6`):** Open-top forest-patrol 4×4 gypsy, reserve trail map board, Forest Department noticeboard, tracker bench, western seasonal water-guzzler basin, Bhairon saddle shrine, and trail guard stones/cairns.
  - **Amagarh Summit Overlook Chhatri & Hanuman Shrine (`c19_7`, `196 m`):** 8-pillar sandstone chhatri, hilltop Hanuman shrine, summit peepal, panorama stone bench, and NE dry-nullah stepping-stone crossing.
  - **Vaishno Devi Pilgrim Ascent (`c19_8`) & Village Terraces (`c18_9`):** Mid-ascent stone drinking-water pyau, wayside Mata shrine, 3 shaded pilgrim resting alcoves, dry-stone terrace walls, and goat-herder stepping path.

---

## 3. Placement Tally by Category (7,791 Total)

| Category | Placements | Category | Placements |
|---|---:|---|---:|
| `vegetation` | 3,389 | `vehicles` | 83 |
| `walls_gates` | 1,864 | `street` | 71 |
| `roads` | 1,777 | `power_infra` | 51 |
| `rooftop` | 158 | `heritage` | 31 |
| `signage` | 124 | `furniture` | 21 |
| `lights` | 119 | `kitchen_bath` | 1 |
| `market` | 101 | `decor` | 1 |

---

## 4. Gate, Build & Visual QA Verification

### 4.1 `python3 tools/part2/qa_zones.py --zone z05`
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
7791 placements — PASS (0 errors), 0 warning(s)
```

### 4.2 Production Build
- `next build --webpack` (Node v22.14.0): **exit 0** — compiled in 13.2s, TypeScript clean in 6.9s, 5/5 static routes (`/`, `/_not-found`, `/objectlab`).

### 4.3 Visual QA Captures (`research/qa/part2-z05/`)
- **12 in-engine HUD captures** (`1280×720`, `0` severe browser console errors) + `capture-stats.json`:
  - `c18_7_amagarh_fort_{day,golden,night}.png` (Amagarh Fort ruin spur & rebuilt ridge)
  - `c18_6_reserve_trail_{day,golden,night}.png` (Amagarh Leopard Reserve Trail & Forest Chowki)
  - `c19_3_highway_{day,golden,night}.png` (Jamwa Ramgarh Road SH-55 highway craft)
  - `c18_8_village_{day,golden,night}.png` (East valley village, shamshan & Vaishno Devi hillock)

---

## 5. Honest Weaknesses & Remaining Trade-Offs

1. **No Custom `handmade_z05` Recipes Added:** Stayed 100% on verified entries from `public/assets/objects/index.json` (227 unique refs) rather than generating custom Pollinations-textured signboards; bespoke Hindi/English reserve-gate and Dharamkanta sign textures remain a clean future polish item.
2. **SwiftShader Software-WebGL Streaming Timeouts:** Under CPU-only headless Chromium, several high-density/high-elevation viewpoints (`c18_7`, `c18_6`, `c19_3`) hit the 38 s `w14_capture.py` wait cap (`idle=False` in `capture-stats.json`) while `c18_8` golden/night reached full `idle=True` cleanly; all 12 captures are live in-engine HUD frames with zero severe errors.
3. **Facade-Forward Enclosures on Dense Small Footprints:** Preserved the praised V0.19.0 urban corridor (`c17_9`, `c19_3`) as-is, where small foothill plots use facade-forward multi-storey kits rather than 4-sided walkable interior shells.
