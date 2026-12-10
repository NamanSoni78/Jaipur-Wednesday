# W5 ANALYSIS — Area a5 "Northwest Industrial Belt"

> Agent W5 · branch `fleet/w5` · V0.11.1 baseline (commit 2b32ac3).
> Sources: `07_area_overrides.py --stats a5`, `a5_analysis.py` (per-chunk deep dive),
> raw chunk inspection for roads/zones/railway.

## 1. Area inventory

- 33 chunks (i0–6 × j9; i0–7 × j10–11; i0–9 × j12), 14,037 buildings, 936 trees, 10 water polys.
- World bounds: X ∈ [-4000, 0], Z ∈ [0, 1600) (j9: z 0–400 … j12: z 800–1200).
- Neighborhoods: Shastri Nagar (SE cluster, c5–c7 j10–11), Sudama Nagar (c7_10/c7_11 dense rows),
  Hawa Sadak belt (c2–c4 j11–12 diagonal along RPA Road).

## 2. Roles — the big data problem

- roles: `{0: 14035 (99.98%), 4: 2}`. Overture reports nearly everything as
  residential; the worker's role-based facade picker therefore gives NO industrial
  character by itself.
- Effective tiles today: `pink_jharokha: 9820, pink_plain: 4215, red_sandstone: 2`.
  Cause: the fallback wall colors are warm creams (top colors measured:
  (221,210,184), (217,201,168), (232,220,196), (230,207,168) — r>g in all),
  and `pickFacade` maps r>g ⇒ pink tiles. **The whole industrial belt currently
  renders PINK.** This is the single biggest wrongness to fix; tiles must be
  forced explicitly by rules, and wall palettes must drop below the pink heuristic
  where we want tin/brick reads.

## 3. Heights and floors (all a5)

| h (m) | 5 | 6 | 7 | 8 | 9 | 10 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| count | 612 | 2969 | 3568 | 3552 | 2518 | 817 | 1 |
| % | 4.4 | 21.2 | 25.4 | 25.3 | 17.9 | 5.8 | 0 |

Floors: 2 = 7166, 3 = 6870. There are NO 1-floor buildings recorded (f minimum
is 2 — pipeline fallback), so true "f 1–2 sheds" require an explicit `f:1` op.
Height × area cross-tab shows big footprints are NOT shorter today (they share the
same 6–10 m fallback distribution) — sheds must be set explicitly (`hSet`/`f`).

## 4. Footprints — workshop clusters vs housing pockets

- Area bins: 40–120 m² 42.1%, <40 m² 40.9%, 120–250 m² 13.8%, 250–500 m² 2.6%,
  500–1000 0.4%, ≥1000 0.2%.
- Elongation (bbox): <1.5 = 86.1%, 1.5–2.5 = 12.7%, ≥2.5 = 1.2% — "long low
  godown rows" barely exist in the data today; large footprints are mostly
  near-square plots (e.g. c4_12 top: 1563 m² 49×56 m; c3_12: 921 m² 36×66 m).
- Per-chunk clusters: genuinely larger-plot chunks (median footprint ≥ 82 m² or
  large≥24): c0_9 (86 m², 34 large), c0_10 (70 m², 33), c2_10 (127 m², 28),
  c3_11 (56 m², 33), c4_11 (60 m², 40), c5_11 (75 m², 51), c5_12 (121 m², 59),
  c0_12 (70 m², 28), c1_12 (65 m², 35), c2_12 (69 m², 46), c4_12 (68 m², 26).
  Dense small-plot housing chunks (median ≤ 55 m², ≤ 400 m² plots): c1_9, c2_9,
  c3_9, c5_9, c6_9, c6_10, c6_11, c7_10 (30 m²), c7_11 (34 m²), c7_12, c8_12, c9_12.
  c7_10/c7_11/c7_12/c8_12 = Sudama Nagar-style worker housing rows (n=814/981/926/616).

## 5. Roads

- Road km/class: cl3 4.5, cl4 10.8, cl5 112.9, cl6 9.7, cl7 9.1, cl9 4.8. Streets
  are overwhelmingly class 5 (residential lanes) — consistent with the Walled City
  finding: street-front logic must match by `nearRoad` (≤12 m, all classes), not role.
- Main spines: Vidyadhar Nagar Road (cl3, NE corner c3_9→c5_11, running SW from
  z=-300 to z=800 around x -1800..-2800); RPA Road (cl4) chain from (-3811,-216) to
  (-2109,578) — the Hawa Sadak corridor; Shastri Nagar Road + Subhash Nagar (cl4,
  c5_12); Powerhouse Road (cl3, c6_12).
- **Railway:** the rail line itself is NOT in the road data (pipeline keeps only
  Overture road segments; rail class is dropped). The closest proxy for the
  corridor is the dead-straight unnamed service-road (cl7) chain
  (-2800,722)→(-2400,615)→(-2137,542) with a parallel branch
  (-2328,815)→(-2000,883), plus yard-side service roads in c4_12. Jaipur Junction
  landmark sits far SE in a6 (x=-3345, z=2908); the work order's "railway passes
  through the south" maps to the j12 south band (z 800–1200) between RPA Road and
  Shastri Nagar Road. DECISION: treat the j12 band (especially c1_12–c5_12 south of
  the cl7 corridor) as the railway yard edge; godown rows go there, parallel to the
  corridor bearing (~15° south of east), spaced uniformly by script.

## 6. Landmarks (world m)

| Landmark | x | z | chunk |
| --- | --- | --- | --- |
| Regional Science Centre & Science Park | -2030.2 | 729.2 | c4_11 |
| Headgevar Circle | -1534.4 | 828.7 | c5_12 (edge) |
| SSG Pareek PG College | -1191.3 | 1969.2 | outside a5 (a7/a8 side) |
| Imperial Hospital | -2200.9 | 387.9 | c4_10 |
| Kanvar Kanan Park | -2487.9 | 1902.1 | outside a5 (south) |
| Sarua Haveli | -3632.6 | 203.9 | c0_9 (far west) |

Only the Science Centre sits fully inside a5 → civic-island treatment there.
Imperial Hospital is a small site in c4_10; keep civic/commercial tiles near it via
a worldRect rule rather than a suppress-and-rebuild.

## 7. Zones and trees

- Zones: mostly urban (27 polys) + park (22) + water (10) + scrub (3) + farmland/barren/forest singles.
- Tree-rich chunks: c7_10 (240 tr — park+scrub), c8_12 (280 tr), c3_9/c4_9/c2_10/c5_10 (31–60).
  Industrial chunks today have 0–3 trees. Streetlights: only cl1–4 roads get them
  (today 16–99/chunk); housing lanes have some. Tanks: 47–80 per chunk already
  (~55% of tall buildings per pipeline).

## 8. Strategy (feeds a5_rules.json)

1. **Kill the pink wash first** (biggest visual win): force tin/brick/palettes on
   workshop-scale footprints; force ochre/plaster warm walls on housing pockets;
   keep NO pink anywhere in a5, NO office_glass outside the Science Centre island.
2. **Sheds/godowns** (workshop clusters, footprint ≥ 120 m² in workshop chunks):
   `t: tin_shed | industrial_brick` (seeded 60/40), f 1–2, hSet 4–7 m,
   `rt: tin_rusted` on ≥60% (rest gravel_flat), `rc` rust/gray palette
   (#9aa4ac #8a6a5c #7d6a6e), long footprints kept (no footprint edits).
3. **Ground-floor character**: workshop fronts within 12 m of a road get
   `g: commercial` (steel-shutter read); plain yards stay without `g`.
4. **Worker housing pockets** (median-small chunks + area <120 m² elsewhere):
   `t: ochre_residential | plaster_pastel`, f 2–3, walls
   #d9c9a8 #cbb894, `rf:2` ~20%, tanks 45% (existing tk mostly stays).
5. **Railway + yard edge** (a5_rail.py): uniform godown rows in the j12 band S of
   the cl7 corridor, parallel bearing ≈ 75° grid direction, industrial_brick,
   hM 5–6, flat gray roofs.
6. **Science Centre civic island** (a5_civic.py): suppress within 25 m of
   (-2030,729), re-zone urban, rebuild 2–3 storey commercial/glass blocks with a
   palm grid plaza.
7. **Props** (a5_props.py): streetlights on cl 1–3; sparse trees ONLY on housing
   lanes; industrial yards stay bare; scrub (kind 2) on vacant lots; tanks per §2.

## 9. Risks / notes

- BUG-0023 (plain-box facades) is the umbrella bug this work attacks for a5.
- The pink-heuristic over-trigger OUTSIDE the walled city is a systemic pipeline
  issue affecting every non-pink district (a5 is the worst case). I log it as
  BUG-0028 (proposed) in the final report; the orchestrator may want W12/W11 to
  gate the pink heuristic on the walled-city ring polygon.
- Suppression around Imperial Hospital would leave a hole on a small site;
  prefer tile/height rules over demolish-rebuild there.
