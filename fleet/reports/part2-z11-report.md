# Part 2 Zone Report — Z11: Kishan Bagh & Brahmapuri West

> **Zone ID:** `z11` · **Branch:** `part2/z11` · **Chunks:** `c10_5`, `c10_6`, `c10_7`, `c11_5`, `c11_6`, `c11_7`
> **Total Hand-Authored Placements:** **761** across **173** distinct catalog objects (14 categories)
> **Procedural Building Coverage:** **24 / 24 (100.0%)** · **Road Coverage:** **349 / 349 samples (100.0%)**

---

## 1. Real-World Research & Geographic Grounding

Projecting the six `z11` chunks (`x ∈ [0, 800] m`, `z ∈ [-2000, -800] m`) back to real-world coordinates via `manifest.json` (`centerLatLon: [26.94078, 75.81934]`, `rotationDeg: 20.9001`) revealed that `z11` straddles the ~150 m Aravalli escarpment between the **Nahargarh–Jaigarh ridge plateau** (~206–218 m) and the **Kishan Bagh / Brahmapuri West / Man Sagar Lake western valley** (~60–108 m). Every procedural cluster and road polyline corresponded to a real Jaipur place (detailed in `public/world/part2/z11/notes.md`):

- **Charan Mandir (`S-RJ-152`, `26.95285°N, 75.82684°E`, `c10_6` `b1`–`b8`):** 16th-century fortified Krishna footprint shrine built by Maharaja Man Singh I in *Ambika Van*, with its signature watchtower bastion, fortified stone perimeter, rainwater *kund*, priest quarters, and serene vendor-free *dhok* woodland.
- **Nahargarh Road / Jaigarh–Nahargarh Ridge Road (`c11_5.rd0` → `c10_5.rd1` → `c10_6.rd4` → `c10_7.rd2`):** 6 m mountain arterial linking Kanak Ghati / Khazana Valley (`z07`) to Nahargarh Fort (`z10`/`z14`).
- **Hathni Kund & Charan Mandir Ridge Trek (`c10_5.rd0` → `c10_6.rd3` → `c10_6.rd1` → `c10_7.rd0` → `c11_7.rd0`/`rd1`):** Classic Jaipur morning-walker trail crossing the ridge and descending into Gaitor / Brahmapuri West (`z15`).
- **Nahargarh Ridge Dhani & Forest-Guard Plateau (`c10_6.b0`, `c10_7.b0`–`b6`, `b11`):** Compact stone-and-chuna ridge homesteads, forest-guard outpost, trekker tea/water rest pavilion, and lake-overlook chhatri at ~207 m.
- **Kadamb Kund Foothill Edge (`c10_7.b7`–`b10`):** Brahmapuri West foothill cottages and Kadmeshwar ashram quarters directly above Kadamb Kund Baori and Gaitor Ki Chhatriyan (`z15`), anchored by a composed sandstone *baori* remnant.
- **Kishan Bagh Orchard Terraces & West Lake Escarpment (`c11_6`, `b=0`, `rd=0`):** Contemplative landscape framing the unobstructed eastern horizon toward Man Sagar Lake and Jal Mahal, featuring contoured dry-stone orchard terraces (mango, jamun, neem, amaltas), an old sandstone *baori* remnant on the lower bench, and two chhatri lake viewpoints.
- **Garh Ganesh 365-Step Pilgrim Ridge (`c11_7` `b0`–`b2`, `rd2`):** Pilgrim staircase climbing from Gaitor Road / Mount Road (`z15`) past the hilltop Ganesh shrine pavilion, dharamshala mandapa, and pujari quarters toward the Man Sagar South viewpoint ridge (`z12`).

---

## 2. Approach & Craft Philosophy

- **Architecture-first decomposition:** Three specialized builder subagents authored two adjacent chunks each (`c10_5`+`c11_5` North Ridge, `c10_6`+`c10_7` Charan Mandir & Ridge Plateau, `c11_6`+`c11_7` Kishan Bagh & Garh Ganesh) by hand against the live heightfield and catalog. No script generated placements; Python was used strictly for reading chunk ground truth, querying `Heightfield.heightAt(x, z)`, checking catalog schemas, and validating zero AABB overlaps.
- **Theme Bible Compliance (District 5 — Aravalli Forts & Lake + *Orchard greens + old-stone edges*):**
  - Grounded in Aravalli buff sandstone (`buff_sandstone`, `aravalli_buff`), weathered chuna lime (`lime_white`), grey quartzite rubble, dusty tarmac (`dusty_dry`, `sun_bleached`), and dusty olive foliage (`dusty_olive`, `pre_monsoon_dry` on exposed ridge crags; `monsoon_deep` in irrigated orchard hollows).
  - Faded Jaipur salmon (`pink_weathered`) reserved selectively for Brahmapuri-facing foothill homes and pujari quarters.
  - Quiet night lighting: warm 2200K heritage park lamps only at Charan Mandir approach, Nahargarh Road bends, Garh Ganesh steps, and the lower Kishan Bagh chhatri, plus brass diyas inside temple sanctums.
- **Catalog-First:** All 761 placements use existing verified catalog recipes (`public/assets/objects/index.json`); no custom recipes (`handmade_z11`) were required.

---

## 3. Placement Counts

### By Chunk

| Chunk | Placements | Procedural Buildings Replaced | Road Samples Covered | Character |
|---|---|---|---|---|
| `c10_5` | 151 | 0 / 0 (landscape) | 80 / 80 (100%) | Hathni Kund trek, Nahargarh Rd bend, Ambika Van woodland |
| `c10_6` | 154 | 9 / 9 (100.0%) | 136 / 136 (100%) | Charan Mandir (`S-RJ-152`) fortified temple, watchtower, kund |
| `c10_7` | 100 | 12 / 12 (100.0%) | 54 / 54 (100%) | Ridge Dhani plateau, Kadamb Kund baori & Brahmapuri edge |
| `c11_5` | 102 | 0 / 0 (landscape) | 15 / 15 (100%) | Nahargarh Rd north crest, Khazana / Man Sagar overlook |
| `c11_6` | 115 | 0 / 0 (landscape) | 0 / 0 (no roads) | Kishan Bagh orchard terraces, sandstone baori, 2 lake chhatris |
| `c11_7` | 139 | 3 / 3 (100.0%) | 64 / 64 (100%) | Garh Ganesh 365-step pilgrim ridge, shrine, dharamshala |
| **Total** | **761** | **24 / 24 (100.0%)** | **349 / 349 (100%)** | **173 unique catalog objects** |

### By Category

| Category | Count | Category | Count |
|---|---|---|---|
| `roads` | 286 | `vehicles` | 8 |
| `vegetation` | 270 | `furniture` | 8 |
| `walls_gates` | 70 | `kitchen_bath` | 5 |
| `heritage` | 44 | `windows` | 4 |
| `street` | 31 | `rooftop` | 2 |
| `lights` | 23 | `signage` | 1 |
| `doors` | 8 | `interior_arch` | 1 |

---

## 4. Gate Output

### `python3 tools/part2/qa_zones.py --zone z11` (exit 0)

```text
==============================================================================
ZONE QA — handmade Part 2 zones (PART2-WORLD-SPEC v1.0 §7)
==============================================================================
zone z11 — Kishan Bagh & Brahmapuri West
  OK   zone.json — manifest
  OK   c10_5 — 151 placements, no procedural buildings, roads 80/80 (100%)
  OK   c10_6 — 154 placements, coverage 100.0% (9/9), roads 136/136 (100%)
  OK   c10_7 — 100 placements, coverage 100.0% (12/12), roads 54/54 (100%)
  OK   c11_5 — 102 placements, no procedural buildings, roads 15/15 (100%)
  OK   c11_6 — 115 placements, no procedural buildings
  OK   c11_7 — 139 placements, coverage 100.0% (3/3), roads 64/64 (100%)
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
761 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build` (exit 0)
Verified clean Next.js 16.5.1 (Turbopack) production build with TypeScript check passing and static routes (`/`, `/_not-found`, `/objectlab`) prerendered.

---

## 5. Visual QA Captures (`research/qa/part2-z11/`)

12 in-game 1280×720 screenshots (`capture-stats.json` included, 0 severe browser errors) covering day (`t=10.5`), golden hour (`t=17.3`), and night (`t=21.2`) across 2 hero chunks (`c10_6`, `c10_7`) and 2 regular chunks (`c11_6`, `c11_7`):

1. `01-c10_6-charan-mandir-day.png` — Charan Mandir fortified courtyard, shikhara, watchtower (day)
2. `02-c10_6-charan-mandir-golden.png` — Charan Mandir golden hour
3. `03-c10_6-charan-mandir-night.png` — Charan Mandir night (2200K lamps & sanctum diyas)
4. `04-c10_7-ridge-dhani-day.png` — Nahargarh Ridge Dhani & trekker pavilion (day)
5. `05-c10_7-ridge-dhani-golden.png` — Ridge Dhani golden hour looking north toward Charan Mandir
6. `06-c10_7-ridge-dhani-night.png` — Ridge Dhani night
7. `07-c11_6-kishan-bagh-day.png` — Kishan Bagh orchard terraces & sandstone baori (day)
8. `08-c11_6-kishan-bagh-golden.png` — Kishan Bagh baori & lake horizon golden hour
9. `09-c11_6-kishan-bagh-night.png` — Kishan Bagh night
10. `10-c11_7-garh-ganesh-day.png` — Garh Ganesh pilgrim ridge & hilltop approach (day)
11. `11-c11_7-garh-ganesh-golden.png` — Garh Ganesh ridge golden hour
12. `12-c11_7-garh-ganesh-night.png` — Garh Ganesh ridge night

---

## 6. Border Stitching & Edge Decisions

All road modules terminate within `≤ 1.75 m` of exact chunk/zone border intersections (SPEC §8):

| Border | Neighbor Zone | Chunk / Road | Seam Endpoint `(x, z)` | Notes |
|---|---|---|---|---|
| North (`z=-2000`) | `z07` Khazana Valley & Lake North | `c11_5.rd0` (Nahargarh Rd) | `(421.41, -2000.00)` | 6 m carriageway; coordinate `z07` south module alignment |
| West (`x=0`) | `z06` Nahargarh Upper Ridge Forest | `c10_5.rd0` (Hathni Kund Trek) | `(0.00, -1910.43)` | 4 m Kota/sandstone trek path |
| West (`x=0`) | `z06` Nahargarh Upper Ridge Forest | `c10_6.rd0` (West Ridge Trail) | `(0.00, -1559.37)` | 4 m sandstone trail |
| West (`x=0`) | `z10` Jhotwara West & Village Fringe | `c10_7.rd2` (Nahargarh Rd) | `(0.00, -1122.97)` | 6 m carriageway toward Nahargarh Fort |
| East (`x=800`) | `z12` Man Sagar South & Shastri Nagar | `c11_7.rd2` (Lake Viewpoint Trail) | `(800.00, -1104.09)` | 4 m pilgrim/lakefront ridge path |
| South (`z=-800`) | `z15` Gaitor Chhatris & North Bank | `c11_7.rd1` (Brahmapuri Descent) | `(472.36, -800.00)` | 4 m footpath to Gaitor Road / Kadamb Kund |
| South (`z=-800`) | `z15` Gaitor Chhatris & North Bank | `c11_7.rd2` (Garh Ganesh Steps) | `(634.75, -800.00)` | 365-step Garh Ganesh pilgrim approach from Gaitor |

---

## 7. Honest Notes & Known Limitations for Orchestrator

1. **Orchard species proxy:** The 5,889-object catalog has rich mango, jamun, neem, kikar, peepal, arjuna, and amaltas trees, but no dedicated *amla* (*Phyllanthus emblica*) or *guava* (*Psidium guajava*) recipes. We represented Kishan Bagh's mixed fruit terraces using `vegetation.tree.mango.orchard`, `vegetation.tree.jamun.courtyard`, and young/mature `neem` + `amaltas` with varied olive/monsoon foliage variants.
2. **Garh Ganesh Temple border proximity:** The main Garh Ganesh sanctum (`26.9450°N, 75.8281°E`) sits ~100 m south of `c11_7`'s southern border inside `z15` (Gaitor Chhatris & North Bank). Our `c11_7` cluster (`b0`–`b2`) builds the upper approach dharamshala, flanking hilltop Ganesh shrine, and pujari quarters so `z15` can place the main Garh Ganesh sanctuary seamlessly at the southern continuation of `rd2`.
3. **Steep slope road stepping:** On steep escarpment trails (`c11_7.rd0` and `c11_7.rd2`), flat footpath modules snap to exact terrain elevation at their centers; because the engine's `part2Loader` uses `rotY` only (no pitch/roll), slight lip edges can appear on >15° grades. Spacing 5 m modules cleanly avoided AABB overlaps while keeping 100% G4 coverage.
4. **Software WebGL capture timing:** Under headless SwiftShader, 4 of the 12 captures (`04`–`07`) timed out waiting for the final background neighbor chunk (`1 UP / 0 Q`) after our owned `z11` chunk had already loaded and rendered; `c11_7` shots `10`–`12` frame the steep Garh Ganesh hillside approach from the northeast bend looking up at the hilltop complex (the procedural `z15` building silhouette on the southern crest will be replaced when `z15` merges).
