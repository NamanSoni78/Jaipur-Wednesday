# W9 ANALYSIS — Area a9: Galtaji & the Eastern Edge

Agent W9 · 2026-12-10 · branch `fleet/w9` · data: `fleet/reports/w9-analysis-data.json` (per-chunk stats), `research/qa/areas/a9-report.json` (rule runs)

## 1. The area in numbers

45 chunks (i17–19 × j5–19), the entire eastern border strip of the world, 13,189 buildings, 6,451 trees, 0 water polys. The chunk columns are: **i17** (west edge of area, abuts a10/h at x∈[2800,3200]), **i18** (middle, x∈[3200,3600]), **i19** (the world's east border band, x∈[3600,4000]).

- Roles: 13,188 residential (role 0) + 1 religious (role 4, Gurdwara Damdama Sahib at (3436.8, 2759.4), chunk c18_16). **Zero** commercial/shop/civic/industrial records. Overture has almost no landuse metadata here — the area reads as an undifferentiated residential mass in the data.
- Effective tiles: pink_jharokha 9,176 + pink_plain 4,012 (100% Pink-City treatment). This is wrong for the rural east: the pipeline's pink tint test (`c[0]>c[1]` on role≤2) catches buildings that are NOT inside the walled city; every building in a9 got a pink-city tile. This is the single biggest visual error to fix.
- Floors: only 2 (6,706) and 3 (6,483) exist. No 1-floor rural fabric anywhere — the seeded height fallbacks assigned min 2 floors. Real eastern villages are 1–2 floors with the occasional 3.
- Heights: 5–10 m (mode 7–8 m = the 2–3 floor fallback heights). No height variance beyond floor counts.
- Zones: t6 urban 50, t0 park 33, t4 farmland 15, t1 forest 14, t2 scrub 14, t3 barren 1. Parks/farmland/scatter are concentrated in the rural north-east.
- Road km: cl5 residential 86.1 km (the village lane web), cl1 trunk 9.9 km (**Jamwa Ramgarh Road — this is the "Agra road" of the work order, running N–S through x≈3600–3670**), cl6 10.5 km, cl7 service 12.0 km, cl2 secondary 1.5 km (Galta Road, the pilgrim approach), cl9 pedestrian 0.9 km.
- Named buildings: 1 (the Gurdwara). **Galtaji Temple itself has NO Overture footprint** — 188 generic boxes crowd the landmark point (3804.9, 1380.4).

## 2. Village clusters vs sprawl vs open land (rural chunks that must NOT get urban rules)

Classified by building count per chunk (400 m × 400 m = 16 ha):

| Class | Chunks | Count | Where |
| --- | --- | --- | --- |
| rural (<20 bldgs) | 12 | c17_5, c18_5, c19_5, c17_6, c18_6, c19_6, c18_7, c19_7, c19_8, c18_9, c19_9, c19_10 | the entire north-east: Galta gorge country, Aravalli scrub hills. c18_5/6/7 and c19_5/6/7/8/9/10 are near-empty (0–16 buildings, 200–370 trees/chunk — forest/scrub zones dominate) |
| village (20–100) | 4 | c17_7 (58), c18_8 (63), c18_10 (46), c19_11 (47) | real hamlets on the lane web |
| sprawl (100–300) | 7 | c17_8 (156), c18_11 (302), c18_13 (269), c17_16 (258), c18_16 (186), c17_17 (268), c18_17 (292) | transition fabric |
| dense (300+) | 22 | the j11–j19 southern band + c17_9/10/11/12/13 | contiguous eastern suburbs |

Rural fabric concentrates in j5–j10 (north); the south (j11–j19) is a dense, contiguous residential city-fabric extension (350–1,321 buildings/chunk). The dense south is genuine eastern-sprawl Jaipur (Sitapura/Bhankrota side residential), so it keeps urban rules but with height sanity and the rural palette. The 12 rural chunks get NO shopfront/urban rules — they keep scrub, farmland, and their few buildings become mud-white farmsteads.

## 3. Height profile

All 13,189 buildings sit between 5 and 10 m (seeded fallbacks: 2 floors → 6.4–8 m, 3 floors → 8–9.6 m). Real heights (Overture) cover ~3% globally; here effectively none. The area's terrain: 59–160 m relative elevation. The Galta gorge rim (northeast of temple) reaches 198 m; the southern plain sits at 66–95 m. The 90.3 m plateau at the temple and the +43 m NE hill form the gorge.

## 4. Roads

The **Jamwa Ramgarh trunk road (cl1, 16 m wide)** enters at the north (x≈3610–3624, z≈1000–1200) and runs SSW through the temple plateau's west side (x≈3652–3714, z≈1260–1800) — it is the modern pilgrim approach from Jaipur city. **Galta Road (cl2)** branches from it at (3648, 1251) heading ESE, then a cl5 lane continues east to the temple entrance area. A dense cl5/cl6 lane web covers the temple hillside (the village of Galta sits here) with lanes passing within 4–15 m of the temple coordinates. In the south, the lane web belongs to the dense suburbs.

## 5. Tree coverage

6,451 trees; kind mix in the rural north is dominated by forest/scrub-zone scatter (200–370/chunk in c18_5–c19_10), while the dense south has almost none (0–41/chunk). The temple surroundings have scattered scrub. Palms are rare (the worker's roadside recipe is broadleaf-heavy). Galtaji's real monkey-trope vegetation = neem + palm clusters around the kunds — to be added by my props pass.

## 6. Galtaji temple site (the crown piece)

Terrain at the temple point is 90.3 m with the gorge wall rising to 133.7 m (+43 m) about 150 m NE (classic Galta-ji photo vantage: pavilions stepping down the gorge with the Aravalli rim behind). The 188 nearby generic boxes are 2–3 floor pink-city boxes at 7–11 m heights — wrong era, wrong material, wrong scale for an 18th-century sacred complex. The landmark needs: suppress radius ~45 m around the complex core, hero pavilions (GLB preferred), pilgrim-market approach on the lane west of the temple, and kund-side palm/neem trees.

The temple is approached from the **west** (Galta Road from Jaipur). The signature golden-hour shot (light on pink pavilions) therefore wants the camera west of the temple looking EAST (heading 90), sun behind the camera at 17:30 — NOT heading 270, which would stare into the sun (the work order's URL was wrong per BUG-0017 discipline; see w9-report.md).

## 7. Landmarks and named sites

| Landmark | x, z | Terrain | Nearby generic boxes | Plan |
| --- | --- | --- | --- | --- |
| Galtaji Temple | 3804.9, 1380.4 | 90.3 m | 188 | HERO: suppress + GLB pavilions + market approach + trees |
| Shri Shwet Siddhi Vinayak Mandir | 2850.7, 1380.4 | 63.9 m | 116 | village mandir upgrade (red_sandstone, chhatris, compound) |
| Pashupati Ashutosh Mahadev Mandir | 3483.6, 3703.0 | 79.1 m | 123 | village mandir upgrade |
| Hera English School | 3208.4, 1443.6 | 67.8 m | 246 | school compound (civic role, f 2–3, compound wall, gate plinth) |
| Rekha Public School | 3131.3, 2876.7 | 70.9 m | 59 | school compound |
| Milieu Field High School | 3478.6, 1263.4 | 71.9 m | 81 | school compound |
| Kohinoor Park | 2800.7, 3478.4 | 67.5 m | 57 | a10's — SKIPPED per work order (x=2800 is i16, not in a9) |

Note: the work order lists Kohinoor Park in the landmark set of areas.json but says "is a10's — skip"; its x=2800.7 < 3200 (chunk i16 is a10's h/a8 territory) — confirmed outside my chunk set, untouched.

## 8. Rural chunks that should NOT get urban rules (the answer to mission §1)

**c17_5, c18_5, c19_5, c17_6, c18_6, c19_6, c18_7, c19_7, c19_8, c18_9, c19_9, c19_10** — the north-east hill country. These get: farmstead rules only (mud-white walls, 1–2 floors, rusted tin/gravel roofs), NO shopfronts, NO commercial tiles, NO streetlight additions, scrub scatter stays dominant. The i19 column of these (c19_5–c19_10) additionally gets the border-fade thinning.

## 9. Rule plan derived from this analysis

1. **a9-villages** (the 12 rural + 4 village chunks): mud-white palette (#e8e0d0, #ddd3bc, #e5dccb) with heavy jitter, f→1–2, gabled roofs ~35%, tin_rusted 30% / gravel 60% / sandstone_slab 10%, courtyard palms + neem rows via a9_props.py.
2. **a9-sprawl-regularization** (j11–j19): kill the Pink-City tiles (t: plaster_cream/pastel/ochre/weathered_white mix), height sanity f 1–3, schools upgraded to civic compounds.
3. **a9-school-compounds**: the 3 school landmarks (buildings near landmark points) get t: commercial/plaster + f 2–3 + compound-wall footprint records + gate plinths.
4. **a9-galtaji-suppress**: suppress radius 45 m at (3804.9, 1380.4) + smaller suppression at the two village mandirs for clean chhatri upgrades.
5. **a9-galtaji-heroes**: 2 GLB pavilion heroes (pink-red sandstone, chhatri-detailed, <100k tris) placed in the suppressed zone, manifest `public/world/heroes/a9.json`.
6. **a9-galtaji-market**: pilgrim-market stalls (g: shopfront, p 0.5) on nearRoad rows along the last 200 m of the approach lane west of the temple.
7. **a9-border-fade**: i19 band thinning — suppress 20% of the smallest buildings via rule p, keep scrub/farmland dominant.
8. **a9-mandir-upgrades**: the two village mandirs + Gurdwara get red_sandstone, chhatris (ch 2–3), crenellated parapets, monument role.
9. **a9-props** (a9_props.py): temple kund palms/neem clusters, village lane neem rows, courtyard palms, scattered scrub on farmland — all within chunk caps (tr ≤ 400).
