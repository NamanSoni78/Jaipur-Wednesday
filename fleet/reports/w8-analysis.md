# W8 ANALYSIS — Area a8: Man Sagar South, Brahmapuri East & Jhotwara East

Date: 2026-12-10 · Agent: W8 · Branch: fleet/w8 · Baseline: V0.11.1 (main 079a246)

## 1. Geometry and ownership

25 chunks, 10,850 buildings (source `--stats a8` + `a8_deep_analysis.py`):

- Grid block A: `c12_5..c16_7` (i12–16 × j5–7) — X ∈ [800, 2800), Z ∈ [-2000, 800)
- Grid block B: `c15_8..c16_12` (i15–16 × j8–12) — X ∈ [2000, 2800), Z ∈ [1200, 3200)

World X = east, Z = south (SPEC-WORLD-DATA §1). The lake (Man Sagar) lies NORTH of a8:
its water polygons live in chunks `c14_4`/`c15_4` (owned by **a2** — verified via
`public/world/areas.json`), with `lvl` 26.4 m. a8's j5 row starts exactly at the
lake's southern shoreline, so **a8 owns the land side of the south shore**.

### Lakeshore inventory (which chunks touch Man Sagar)

Traced the lake's water polygon edge points (south shore = max-Z points of the
water polys in the neighbor j4 row, plus the 1 poly inside a8):

- South shore line (water edge, meters): (1626,-2066) SW corner → zig-zag ENE →
  (2000,-2083) → (2100,-2127) → (2183,-2204) → (2286,-2210) → (2400,-2214) SE corner.
  So the shoreline runs diagonally; the deepest shoreline point south is z≈-2214 at
  the SE, and z≈-2066 at the SW.
- Inside a8, water exists only as ONE small pond in `c14_7` (lvl 37.8 m, 14×9 m
  near Jaipur Mall — a landscaping pond, not Man Sagar).
- Chunks that "touch" the lake (their north edge is within ~150 m of the water
  edge): **c14_5** (shore z -2066..-2214 across its full width 1600–2000 — wait,
  c14_5 spans x[1600,2000) z[-2000,-1600); the water edge at z -2066..-2083 for
  x 1626–2000 lies 66–83 m north of c14_5's north edge) and **c15_5**
  (x[2000,2400), north edge z=-2000; water edge z -2083..-2205 → 83–205 m north).
  c13_5 is entirely west of the lake (lake starts x=1626; c13_5 ends x=1600) —
  it is the Brahmapuri-east hillside, NOT lakefront. c16_5 is entirely EAST of
  the lake's east end (lake ends x=2400) — that is the Jhotwara side with
  JALMAHAL HOSPITAL (2451,-1625).

The "lakefront fabric" band (work order §2): worldRect z ∈ [-2000, -1850]
(the northern 150 m of the j5 row), x ∈ [1600, 2400] — the plots that face the
water across the shoreline strip. Buildings there are currently generic
role-0 pink-ish boxes (see §2).

### The causeway (lake road)

The south-shore road circuit, from road records (class/width/name):

- `Amer Road` (cl 3, 11 m): N-S at x≈1620–1670, from z=-2000 (lake SW corner) up
  to z=-1600 and beyond to -1200 — the west side of the south shore; crosses the
  lake's SW arm.
- `Hazrat Ali Colony Road` + `Karbala Rasta/Karbala Road` (cl 5, 6 m): the
  residential loop south-east of the SW corner (Karbala Masjid neighborhood).
- East side: no road touches the water; `c15_5` has a cl-8 track (2000,-1839)→(2400,-1817)
  running E-W just north of the shore plots (a dirt track along the waterline).

Real-world check: the actual Man Sagar causeway (the road on the dam axis, used
for the Jal Mahal view) runs along the EAST shore (x≈2400–2500) — in our data
that is the boundary between c15/c16 (the a7/a8 ownership seam), and the road
records show it as the N-S road at x≈2652–2703 (`Jamwa Ramgarh Road` segments
north of the lake). The on-data "causeway experience" for a8 = Amer Road +
the shoreline track; camera QA uses the work-order positions.

## 2. Current fabric (what --stats a8 says, expanded)

- Roles: 10,848 residential (99.96%), 1 commercial ('Jaipur Mall' r=1),
  1 monument ('JALMAHAL HOSPITAL' r=6 — mis-roled, see §6 bugs).
- Floors: 5,516 × f2, 5,332 × f3, 1 × f4, 1 × f5 → uniform 2–3 storey boxes.
- Heights 5–10 m dominate; max 16.8 m (the "monument" hospital).
- Effective tiles: pink_jharokha 7,554 + pink_plain 3,294 (98.4%!) — the area is
  painted PINK by the walled-city rule spill (the Pink City palette polygon
  in SPEC-WORLD-DATA §5 is a lat/lon box that covers much more than the walled
  city; it catches all of a8). Only 2 buildings are not pink-family.
  **This is the single biggest issue: a8 is NOT the Pink City.** It is the
  lake-front residential belt (havelis, plaster/cream, terracotta roofs) and
  the working-class east (Jhotwara/Brahmapuri: ochre, weathered white, pastel,
  concrete flat roofs, rusted tin, workshop sheds). The pink spill makes the
  whole area read as one flat pink slab — anti-repetition must break it.
- Trees: 2,207 total, heavily concentrated in the j5 row west (c12_5: 369,
  c13_5: 301) — these are ZONE trees (hill-slope/scrub on the Brahmapuri
  hillside + farmland), NOT shore plantings. The shore band itself (c14_5/c15_5
  north strip) has almost no trees (c14_5 has 198, mostly south half; the
  waterline strip is bare). No palms anywhere (kind-1 palms only via roadside
  cl 1–3 at 15%, and no cl 1–3 roads run along the shore).
- Rooftop tanks: 1,640; streetlights: 1,577.
- Road km/class: cl5 (residential) 76.6 km dominates; cl1 4.3, cl3 2.5, cl4 7.3,
  cl6 8.8, cl7 4.6, cl8 1.2, cl9 1.6. Bazaar/market streets are cl 5–6 here too
  (same KEY FINDING as worklog V0.11.1) — street-front rules must match by
  nearRoad ≤ 12 m all classes.

### Per-chunk density (nB): dense-east height/floors expectation

| chunk | nB | note |
| --- | --- | --- |
| c12_5 | 30 | Brahmapuri east hillside, sparse |
| c12_6/7 | 125/307 | hillside-to-plain transition |
| c13_5 | 402 | hill foot, dense small plots |
| c13_6 | 519 | Brahmapuri east core |
| c13_7 | 281 | plain |
| c14_5 | 140 | **lakefront west (sparse — large plots, the money band)** |
| c14_6 | 267 | south of Karbala, mid-density |
| c14_7 | 332 | Karbala Masjid + Jaipur Mall + Astro Museum |
| c15_5 | 65 | **lakefront east (sparsest — the widest shoreline strip)** |
| c15_6/7 | 386/479 | mid-density, shore to Jhotwara transition |
| c16_5 | 108 | Jhotwara edge by the hospital |
| c16_6/7 | 449/299 | Jhotwara east |
| c15_8..12 | 500–882 | **the dense east residential blocks (f2-f3 mix, up to 882/chunk)** |
| c16_8..12 | 329–972 | same, Jamwa Ramgarh Rd corridor (c16_12: 972) |

The work order expects "tall blocks at i15–16" (dense east): currently max f=3
for 99.98% — the height floors there are 2–3 everywhere. Per SHARED_RULES §8
"believable height profiles", the dense east (Jhotwara flats belt) should read
3–5 floors with commercial strips on market streets. My rules will lift the
market-street fronts to f 3–5 and interior plots to f 2–4 via `hAdd`-style ops
(f + hSet coordinated — see implementation note below).

## 3. Road classes (causeway experience)

Named roads in a8 (from records): Amer Road (cl3), Jamwa Ramgarh Road (cl1,
16 m — the big N-S spine on the east edge, runs the full length of the area),
New Rambah/New Ramgarh Road (cl4, 8.5 m — Brahmapuri east), Hazrat Ali Colony
Road + Karbala Rasta (cl5, 6 m — the Karbala neighborhood loop). The money
drive: Amer Road N-S along the west shore, then the shoreline track E-W (cl8)
across the south shore frontage — currently class 8 (dirt, 4 m) which renders
as a dirt path; acceptable as the waterside promenade track.

## 4. Landmark sites (a8's own)

- Astrological Museum (1717.3, -1156.9) → `c14_7`; the nearest named Overture
  building is 'Jaipur Mall' (r=1, h=13 m, f4) at (1714,-1109), ~50 m NE of the
  landmark point. The museum itself has NO footprint in Overture (no nm match,
  no building within 20 m). 13 anonymous buildings within 70 m.
- Bangali Baba Temple (2694.3, -1576.1) → straddles c16_5/c16_6 seam (z=-1576
  is 24 m north of the c16_5/6 boundary... j5 spans z[-2000,-1600), so
  z=-1576 is in c16_6). No footprint; 15 anonymous buildings within 70 m.
- Karbala Masjid (1939.7, -1578.1) → c14_6 (j6 spans z[-1600,-1200) — no:
  z=-1578 is in c14_5? j5 = z[-2000,-1600), j6 = [-1600,-1200). z=-1578 → j6
  → `c14_6`). No footprint; 27 anonymous buildings within 70 m (dense
  residential — the Karbala/Hazrat Ali Colony neighborhood). Real Karbala
  Masjid sits on the Shia Karbala ground — a walled compound with the mosque.
- Airev Public School (1358.6, -2582.3) — confirmed a2's (z=-2582 → j3); skip.
- Lake south shore chunks (i14–15, j5–6): the shore + approach bands.

## 5. QA camera calibration (IMPORTANT — work-order URLs use alt as AGL)

The work order's literal URLs (e.g. `pos=2000,-2100&alt=25`) are wrong on this
build: `alt` is WORLD-Y, not AGL (`?pos` handler in engine.ts:285 sets
camera.y = alt directly; freeCam then clamps to terrain+0.6). Ground at
(2000,-2100) is 28.3 m, so `alt=25` places the camera 3.3 m UNDER the terrain
— the first BEFORE shot rendered as an empty flat world (verified by VLM).
Per SPEC-ENGINE §2 and the repo's own `run_battery_v2.sh` convention
("alt values = ground elevation + desired AGL"), all my shots use
**alt = ground(X,Z) + AGL** with AGL 4–12 m, same pos/heading/t as the work
order. Ground heights measured from heightmap.bin (bilinear, same as engine):

| camera | ground | calibrated alt |
| --- | --- | --- |
| money shot (2000,-2100) | 28.29 | 36 (AGL 8) |
| causeway (1900,-2200) | 25.97 | 32 (AGL 6) |
| market street (2195,1016) | ~57 | 61 (AGL 4) |
| workshop (2690,-1380) | 36.64 | 43 (AGL 6) |
| night lake (2050,-2035) | 29.91 | 42 (AGL 12) |

Also note day shots must use `ao=0&bloom=0` (BUG-0018 SWGL white-out);
night shots keep full passes. `pr=0.5` for software GL.

## 6. Bugs found during analysis (proposed)

Numbering continues from BUG-0027 (highest in Bugfix.md at branch point):

- **BUG-0028 (proposed)** — data/pipeline: the Pink-City palette polygon
  (SPEC-WORLD-DATA §5) is a rough lat/lon box that covers ~4× the actual
  walled city area; in a8 it paints 98.4% of 10,850 buildings pink
  (pink_jharokha/pink_plain) up to 4 km east of the walled city, erasing all
  district character. Repro: `--stats a8` → eff. tiles 98% pink family.
  Fix suggestion (W-track or pipeline): shrink the polygon to the real walled
  ring; until then area agents must break the spill with explicit `t`/`c`
  rules (what my rules do).
- **BUG-0029 (proposed)** — data: 'JALMAHAL HOSPITAL' (c16_5, the area's only
  r=6 monument) is role-mapped from a `nm` containing "mahal" (monument name
  heuristic in SPEC-WORLD-DATA §5 role mapping) — a hospital becomes a
  red-sandstone monument with chhatris. Repro: `--stats a8` named sample.
  Fix suggestion: the name→monument heuristic should exclude hospital/school
  tokens; my rules re-role it to civic (r=3) with an appropriate facade.
- **BUG-0030 (proposed)** — QA tooling: the work orders' lab URLs treat `alt`
  as AGL but the engine treats it as absolute world-Y; any agent copying them
  verbatim gets under-terrain cameras (empty screenshots). Repro: open
  `?pos=2000,-2100&alt=25` — camera y=25 < ground 28.3. Fix suggestion:
  document `alt` as world-Y in SPEC-ENGINE QA section or add an `agl=` param.

## 7. Decisions for the rules (from the above)

1. **Lakefront band** (worldRect x[1600,2400] z[-2000,-1850], c14_5+c15_5):
   break the pink spill → `t` mix plaster_cream/pink_plain 55/45 (Jaipur
   lake-front havelis ARE pink-cream), `rt: terracotta`?? — NOTE: valid roof
   tiles are only gravel_flat / pink_plaster / sandstone_slab / tin_rusted
   (validated against atlas.json). "rc terracotta" from the work order maps to
   `rt:"pink_plaster"` (terracotta-pink roofs of the lakefront) or sandstone
   slabs; I will use pink_plaster 55% / sandstone_slab 25% / gravel_flat 20%
   via palette-p rules, roof color jittered in the #b07a5e..#d9a884 range
   (terracotta family). `f` 3–4 on the shore rows (lake-facing mid-rise per
   work order), `g:"shopfront"` only where a road is within 12 m (the two
   shore roads are cl 3/8 — matching all classes ≤ 9), NO tin on the lake
   face (that band gets no industrial tile at all).
2. **Dense east** (block B + c15_6/7, c16_6/7): 5-tile rotation
   plaster_pastel / ochre_residential / plaster_cream / weathered_white /
   pink_plain, jitter ≥ 0.06, f 3–5 (raising via `f` + matching `h` — f drives
   the wall strips, h drives top height; must set BOTH or the floors don't
   match the height), `rt` mix gravel_flat 70% / tin_rusted 15% / pink_plaster
   15%, `tk` 55% — tk is pipeline-generated (0.55 chance already); my `tk`
   "55%" requirement is satisfied by keeping r 0/1/2 and h ≥ 600 cm after
   floor raises (taller buildings → more qualify; tanks already capped 80).
3. **Market streets** (nearRoad ≤ 12 m, cl ≤ 6 in the dense east): `g:
   "shopfront_v2"` p 0.6, plus the street-front f lift to 3–5.
4. **Temples/mosques** (nm or r=4): none have nm footprints; I will create the
   three landmark compounds via `overrides` on the nearest anonymous buildings
   (Karbala Masjid: pick the closest building to the landmark point, re-role
   r=4, t=red_sandstone, ch 1–2; courtyard wall via `cr:1` — crenellated
   parapet reads as a compound wall around the Karbala ground; Bangali Baba
   Temple: same treatment; Astrological Museum: civic r=3 with red_sandstone —
   it is a museum in a garden). Sites chosen from the "within 70 m" lists.
5. **Workshop band** (i16 j5–7 = c16_5/6/7, x[2400,2800) z[-2000,-800)):
   `t` tin_shed/industrial_brick mix (p 60/40), `f` 1–2, `rt` tin_rusted,
   h 4–7 m — the honest grunge belt along Jamwa Ramgarh Road. Verified NOT in
   the lake view: the band is 500–1400 m east-southeast of the money-shot
   camera (which looks north) — entirely behind the camera horizon; verified
   by screenshot from both money-shot and an over-the-lake south-looking camera.
6. **Shore planting** (`a8_shore.py`): palms (kind 1) every ~60 m along the
   south shoreline (x 1626→2400 arc), clustered 2–3 at the viewpoint gaps
   (the SW corner / mid-shore / SE corner), broadleaf (kind 0) behind at
   20–35 m offset, scale 80–130; capped by chunk cap 400; never inside
   building footprints or water (a8_shore.py re-implements the pipeline's
   exclusion checks with the same geometry math, stdlib only).

Implementation notes:

- `f` alone does not change the rendered height (worker: floors drive wall
  strips BUT `top = base + hM`; a 5-floor building with h=9 m renders 5 strips
  squeezed in 9 m). Raising floors MUST be paired with `hSet`/`hAdd` ≈ f×3.2 m.
  My rules set `f` and `hAdd` together (hAdd = target - current h, computed by
  rule bands, e.g. lakefront f3 → hAdd to ~10–12.8 m; dense east f3–5 → 10–16 m).
- `ovAbsent: true` on all rules → idempotent re-runs; `p` uses the
  worker-identical per-building seed so results are deterministic.
- All tile names validated against atlas.json by 07_area_overrides.py
  (validate_tiles) — typos abort before writing.

## 8. Shot list (BEFORE = same AFTER)

| # | name | URL (BASE http://localhost:3000) | what it proves |
| --- | --- | --- | --- |
| 1 | jalmahal_south_gold | `?auto=1&t=17.5&pr=0.5&rd=1200&pos=2000,-2100&alt=36&heading=0&fog=0.35&ao=0&bloom=0` | THE shot: Jal Mahal from my south shore, golden hour |
| 2 | jalmahal_south_dawn | same but `t=6.5` | the lake at dawn (work order t=6.5) |
| 3 | causeway_drive | `?auto=1&t=17.5&pr=0.5&rd=1200&pos=1900,-2200&alt=32&heading=180&fog=0.35&ao=0&bloom=0` | causeway drive-through feel (heading 180 per work order) |
| 4 | market_street | `?auto=1&t=9.5&pr=0.5&rd=900&pos=2195,1016&alt=61&heading=4&fog=0.35&ao=0&bloom=0` | dense-east market street (c15_12 top candidate: 28 buildings ≤12 m of a cl5 road) |
| 5 | workshop_edge | `?auto=1&t=9.5&pr=0.5&rd=900&pos=2690,-1380&alt=43&heading=0&fog=0.35&ao=0&bloom=0` | NE-tail workshop band on Jamwa Ramgarh Rd |
| 6 | lake_night | `?auto=1&t=2&pr=0.5&rd=1200&pos=2050,-2035&alt=42&heading=0&fog=0.5` | night lake shore with lit windows (full passes) |
| 7 | lake_south_view (verification) | `?auto=1&t=17.5&pr=0.5&rd=2600&pos=2100,-2350&alt=48&heading=165&fog=0.35&ao=0&bloom=0` | over-the-lake view south: shore fabric reads, workshop band NOT intruding on the lake view |
