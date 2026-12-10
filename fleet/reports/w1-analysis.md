# W1 AREA ANALYSIS — a1 Nahargarh Ridge & Northwest Wilds

Agent W1, branch `fleet/w1`, base V0.11.1 (commit 2b32ac3).
Tool: `python3 scripts/pipeline/07_area_overrides.py --stats a1` + custom
`scripts/pipeline/areas/a1_analyze.py` measurements (per-chunk trees/zones/
elevation/clusters; see this report for the numbers).

## 1. Area shape and ownership

97 chunks (i=0..9 x j=0..8 = 90, plus ridge tail c7_9, c8_9, c9_9, c8_10,
c9_10, c9_11 = 7). 9,410 buildings. 8 water polys. The map in
`fleet/README.md` is confirmed correct.

World-frame sanity check (from `landmarks.json`):
- Nahargarh Fort (-245.6, 473.4) sits in **c9_11** (i=9, j=11, the southern
  end of the ridge tail). The fort ring wall hero records (`hx`) live in
  c9_11 (29), c9_10 (55), c9_9 (26), c8_11 (45) = 155 wall segments; walls
  are h 6.5/9.0 m, `t:red_sandstone`, `cr:1`, `hx:1`, key `wall:1`.
  The monument itself is one `up:1` record "Nahargah Fort" (h 20 m, ch 3).
- Sunset Point (-485.7, 675.0) is in **c8_11**, ~750 m WNW of the fort ring.
- Jaipur Wax Museum (-206.4, 277.0) is in **c9_10**.
- Sarua Haveli (-3632.6, 203.9) lands in chunk **c0_10**, which is owned by
  a5 (j=10, i=0..7 row) — NOT in a1. Documented as adjacent context only;
  no work done there.

## 2. District bands (the area is not homogeneous)

| Band | Chunks | Buildings | Trees (kind mix) | Reads as |
| --- | --- | --- | --- | --- |
| ridge-north j0-3 | 40 | 6 | 15,079 (12.8k k0 broadleaf + 2.2k k2 scrub) | dense forest zones at 395-400 cap — the green crown |
| mid-wilds j4-6 | 30 | 953 | 10,455 (8.6k k0 + 1.9k k2 + 3 k1) | forest/scrub/farmland mosaic |
| south-village-band j7-8 | 20 | 7,422 | 4,077 (2.6k k0 + 1.5k k2 + 26 k1) | dense settlement, many chunks with 0 trees |
| ridge-tail-fort j9-11 | 7 | 1,029 (incl. 155 wall hx + fort) | 2,578 | fort + approach villages |

Roles: 9,252 residential (98.3%), 156 monument (fort walls + fort), 2
religious. No commercial/shop/industrial/civic in the whole area.

## 3. Tree coverage per chunk (the key finding)

- Total 32,189 trees, mean 331/chunk, median 385 — but the mean lies: the
  forest-zone chunks (j0-6) are already at the 395-400 cap, while the
  settled chunks are nearly empty.
- **Top 15 reference "good" chunks** (tree count): c2_5 400, c7_4 400,
  c0_0 399, c4_3 398, c7_5 398, c9_0 398, c9_9 397, c3_3 396, c6_5 396,
  c9_8 396, c0_3 395, c1_3 395, c1_4 395, c2_4 395, c5_3 395.
- **Empty / starved chunks** (the actual gap):
  - c0_1: 0 buildings, 0 trees, 100% farmland zone (the NW farmland hole).
  - c2_7: 85 b, 0 trees (farmland + water).
  - c3_8: 1,076 b, 0 trees (urban+barren).
  - c5_7: 762 b, 0 trees (barren).
  - c5_8: 1,098 b, 7 trees; c4_8: 1,193 b, 71 trees; c0_7: 286 b, 20;
    c0_8: 295 b, 13; c1_6: 288 b, 4; c1_8: 146 b, 38; c0_6: 190 b, 5.
- Palms (kind 1) are almost absent: 29 in the whole area.

## 4. Building fabric problems (rules pass targets)

- Effective tiles: 6,471 pink_jharokha + 2,781 pink_plain (99%+ of
  residential) + 158 red_sandstone (walls/fort). The whole area reads
  Pink-City even though it is rural wilderness — Overture facade colors
  resolve r>g so `pick_facade` assigns pink tiles. Needs
  cream/ochre/weathered-white instead.
- Floors: f2 4,841 / f3 4,568 / f6 1 — half the area is 3-floor; rural
  fabric should be 1-2 floors, hM 3-6 (currently 6-10 m dominant).
- Gabled roofs (rf:2) are 0. Roof tiles are seeded gravel/pink plaster, not
  terracotta/tin.
- Tint jitter: colors come from Overture/palette; many identical adjacent
  walls in the village band (identical 8m boxes) — jitter >= 0.05 required.
- tk rooftop tanks: 1,483 present but concentrated (cap 80/chunk was hit in
  the dense band); villages read flat.

## 5. Village clusters (for worldRect matchers)

Cluster analysis (150 m cells, >=15 buildings, flood-filled):

| Cluster | Buildings | Center | Extent |
| --- | --- | --- | --- |
| V1 south settlement band | 7,917 | (-2407, -801) | [-3998,-1649] x [-1649,-401] |
| V2 ridge hamlet W of fort | 484 | (-712, 558) | [-798,230] x [-453,798] |
| V3 mid-wilds village | 233 | (-2252, -1619) | [-2398,-1790] x [-2105,-1390] |
| V4 north village | 220 | (-1151, -86) | [-1199,-243] x [-1059,-1] |
| V5 fort-approach village | 209 | (-125, 617) | [-297,156] x [-1,799] |
| V6 hamlet | 29 | (-3349, -1888) | small |

Densest 300 m cells (all in the V1 band, z=-750): (-2250,-750) 961 b,
(-1950,-750) 845, (-1650,-750) 824, (-2550,-750) 760, (-1950,-1050) 501.

**Chosen 3 village cores** (where f3 blocks stay allowed):
- VC1 "Bhatta West" worldRect [-2700, -1050, -2100, -450]
- VC2 "Bhatta East" worldRect [-2100, -1050, -1500, -450]
- VC3 "Ridge hamlet" worldRect [-800, 200, -450, 800] (V2; also the
  Sunset Point / fort-road settlement)
Outside these: f <= 2 and hM <= 6.5 enforced by rules.

## 6. Roads and the fort approach road

Road km by class: 3 (secondary) 2.8, 4 (tertiary) 5.4, 5 (residential) 55.5,
6 (unclassified) 5.6, 7 (service) 2.8, 8 (track) 3.8, 9 (pedestrian) 10.2.

The fort approach road is a continuous class-5 ridge road chain:
c9_7 [0,-1123]->[-127,-800] (348 m) -> c9_8 [-127,-800]->[-266,-400] (429 m)
-> c9_9 [-266,-400]->[-145,0] (449 m) -> c9_10 [-145,0]->[-239,400] (446 m)
-> c9_11 [-239,400]->[-400,613] (279 m, passes 10 m from the fort ring).
Streetlights belong ONLY along this chain (mission), not in the wilderness.

## 7. Terrain (heightmap.bin)

Elevation per chunk grid (min-max m, relative):
- Ridge crest chunks j0-4 i6-9: up to 232 m (NW ridge shoulder).
- Valleys west/southwest (i0-6, j4-8): 56-123 m flat-ish farmland/scrub.
- Fort ring area (c9_11/c8_11): rises to 211 m; Sunset Point sits on the
  ~200 m shoulder.
- DEM maxima west of the fort (local peaks > 150 m, 150 m window):
  (-550,-1050, 208.9), (-250, 250, 207.7), (-250,-1050, 207.4),
  (-350,-850, 206.2), (-1050,-950, 197.1) — the watchtower crest line runs
  from the fort NW along x ~ -250..-550 through z +250..-1050.

## 8. Props inventory

- sl streetlights: 1,017 total, spread on class<=5 roads in settled chunks;
  the fort approach chain itself has only ~14 lights (c9_9 7, c9_10 7).
- tk tanks: 1,483, capped at 80/chunk in dense chunks.
- No hero GLB exists for a1 (`public/world/heroes/` has no a1.json) — no GLB
  work in this pass; heroes here are chunk-data fort walls.

## 9. Decisions (documented, per work order rule 4)

1. Tree enrichment via regeneration-free merge: my `a1_forest.py` adds
   deterministic candidates to existing trees (never deletes pipeline
   trees), min-distance filtered, capped at 400 — idempotent by construction
   (proof in script header). Chunks already at cap keep their trees.
2. Canonical re-run order (footprint-changing steps first):
   `07_area_overrides.py --rules areas/a1_rules.json` ->
   `a1_landmarks.py` (watchtowers + Sunset Point plaza) -> `a1_forest.py`
   -> `a1_props.py` (approach-road streetlights + village tanks).
3. Watchtowers: 10 red_sandstone crenellated towers (hM 6-8) on the DEM
   crest line west of the fort, min spacing ~300 m, marked with a custom
   `wt:1` key so the script is re-runnable and suppress-safe.
4. Sunset Point plaza: low plinth wall ring (12 m diameter, 14 segments,
   h 1.2 m, cr:1, red_sandstone) + tr/sl clutter cleared in 25 m radius.
5. Rules target: all role-0 buildings get cream/ochre/white walls with
   jitter >= 0.05, terracotta/tin roofs, f1-2 (f3 only inside VC1-3),
   rf:2 gables on ~30% — via `t`, `rt`, `c`, `rc`, `f`, `hSet`, `rf` ops.
   Fort walls (`hx`), monuments (`up`) and religious (role 4) are never
   matched (role: [0] filter + they carry r 6/4).
