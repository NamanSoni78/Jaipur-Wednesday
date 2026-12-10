# W4 AREA ANALYSIS — a4: Brahmapuri, Gaitor & North-Central

Branch: `fleet/w4` (base `main` @ 2b32ac3, V0.11.1)
Author: W4 · Date: 2026-12-10 · Data source: `07_area_overrides.py --stats a4` +
`areas/a4_explore*.py` (committed alongside this report).

## 1. Area at a glance

- 25 chunks `c{i}_{j}`, i=10..14 (world X 0..2000), j=8..12 (world Z -800..1200).
- 10,706 buildings, 2,785 trees, 5 water polys.
- Character per work order: transitional quarter between the ridge (a1, west/
north) and the walled city (a3, south). Old mohallas, temple town, post-1950s
concrete infill. North of the wall the pink fades to cream/ochre.

## 2. Roles, heights, floors (the data problem)

| metric | measured | implication |
| --- | --- | --- |
| roles | 10,700 x r=0 (residential), 1 x r=1, 2 x r=3, 1 x r=4 (Nalbandan Masjid), 2 x r=6 (Sawai Bhawani Singh Tomb, "silk shop") | Overture role data is useless here — same 99%-residential defect as the Walled City. All differentiation must be SPATIAL (worldRect / nearRoad / xy overrides). |
| floors | f2: 5,334 · f3: 5,320 · f4: 50 · f5: 2 | 2-3 floor mohalla fabric is believable for the west; east half reads too low for the post-1950s infill character (mission targets f3-5 there). |
| heights | 5-10 m for 99.5%; single digits above 12 m | Seeded fallbacks; east half needs a taller distribution (9.5-16 m). |

**Effective facade tiles: pink_jharokha 7,556 + pink_plain 3,145 = 99.9% pink.**
Root cause found: the worker's `pickFacade` pink test is `c[0] > c[1]` (red >
green) — and the pipeline's cream residential palette (#e8dcc4 #ddd2b8 #e6cfa8
#d9c9a8) ALL have r > g, so every cream house in a4 renders as PINK CITY
mohalla. a4 is north of the wall where "the pink fades to cream" — the entire
area currently reads as an extension of the Walled City. This is the single
biggest fabric bug in the area and the main target of `a4_rules.json`
(explicit `t` on every rule bypasses the heuristic).

## 3. Districts located (for the rules file)

| district | world zone | evidence | treatment |
| --- | --- | --- | --- |
| Gaitor gorge | x 280-500, z -560..-300 | 6 named royal tombs (Ram Singh II, Sawai Jai Singh II, Sawai Pratap Singh, Sawai Bhawani Singh, Sawai Madho Singh II, Sawai Man Singh II); terrain 56-60 m gorge floor vs 84-115 m ridges; chunks c10_8 (34 bldgs) / c11_8 (37 bldgs) are near-empty + forest zones | hero GLB chhatris + terraced marble platform; outer tombs data-upgraded to weathered_white chhatri pavilions |
| Brahmapuri / old mohallas | west half x 0..1000, z -400..1200 (chunks c10_10..c10_12, c11_9..c11_12, c12_10..c12_12 low rows) | Brahmpuri Road (cl 4, 1.37 km) + Khavas Ji Ka Rasta + Dina Nath Ji Ki Gali; dense 450-775 bldg/chunk, 2-3 floors | cream walls #e8dcc4/#ddd2b8/#e6cfa8 + jitter, `t:plaster_cream/ochre_residential`, 25% `rf:2` gabled with terracotta `rc` |
| Temple town | around Govind Dev Ji (917.9, 1061.9), c12_12 | main hall = c12_12 idx 29, 2,373 m2, 56x33 m footprint (real temple hall size), h 7.4 m; 6 ancillary footprints 11-222 m2 east of it; 2 water polys nearby (temple tank); NOT named in Overture | data upgrade (red_sandstone, ch 4, hSet ~1400) + shikhara hero + palm forecourt |
| Concrete infill | east half x 1000..2000, all z (chunks c13_x, c14_x) | density rises eastward (c14_12: 1,066 bldgs/chunk — densest in area), nearly zero trees (0-31/chunk), heights uniform 6-10 m | `t:plaster_pastel/commercial`, f 3-5 (p-cascaded hSet 9.6/10.8/12.9/16.2 m), pale blue/mint/cream palette, `rt:gravel_flat`, tanks on 60% |
| Highway corridor | Amer Road (cl 3, 3.83 km) N-S through c13_9..c13_12 + c14_11; New Rambah Rd (cl 4, 2.38 km); Moti Katla Bazaar (cl 4) | NOTE: the work order expected "primary roads cl 1-2" — **a4 has ZERO class 1-2 roads**. The actual N-S corridor in the data is Amer Road (cl 3) + its approaches; this is the Agra Rd / Jaipur-Delhi corridor in this frame. Corridor rules match `nearRoad cl 3-4` | `g:shopfront_v2` ground floors, taller corner buildings (f 4-5 on 22%), occasional `office_glass` |

## 4. Landmarks audit (chunk-level reality check)

| landmark | world xy | chunk | what the data actually has |
| --- | --- | --- | --- |
| Gaitor Ki Chhatriyan | 398.7, -431.2 | c10_8/c11_8 | 5 generic boxes 12-212 m2 within 35 m + 5 named tomb records 43-91 m out. None carry hx/up. Suppression radius 35 m clears the 5 boxes; named outer tombs stay and get data upgrades. |
| Govind Dev Ji Temple | 917.9, 1061.9 | c12_12 | NO named record. Main hall idx 29 (2,373 m2) at (904.8, 1060.5) + ancillary idx 25/30-34. xy-radius overrides target them safely (no idx fragility). |
| Subhash Chowk Circle | 1617.5, 750.4 | c14_11 | real roundabout: 5 cl-3 segments form a ring r≈8.5-12.5 m around (1611.5, 748.7); Amer Rd enters W, Moti Katla Bazaar exits E, Dariba Pan S. No park zone on the island. |
| Pondrik Park | 817.4, 407.3 | c11_11 | only 1 building within 55 m (good), but only 29 trees in the chunk and no park polygon at the landmark — closest park zones are 60-70 m NW. Needs a park zone + trees. |
| Ishwar Singh Ji Chatri | 721.8, 1171.3 | c11_12 | unnamed; nearest footprints 26-30 m (idx 200/201, 172-174 m2). Data upgrade to white chhatri pavilion. |
| Pratap Celebrity Wax Museum | 1683.4, -699.8 | c14_8 | idx 170 (78 m2, 8.2 m) + idx 169 (145 m2). Modest commercial upgrade. |
| Gemstone Ganesh Museum | 1344.4, 899.6 | c13_12 | nearest large: idx 366 (875 m2, 37 m), idx 363 (1,453 m2, 48 m). Commercial/civic upgrade on idx 366. |
| Vashisht Public School | 1716.2, -125.2 | c14_9 | idx 68 (150 m2, 8.8 m) + court of small buildings. Civic (ochre school) upgrade. |
| Royal Oxford School | 2094.4, 155.1 | **c15_9 — NOT in a4** (a4 ends at x=2000) | outside my ownership; left to the neighboring area agent. Flagged for orchestrator. |

## 5. Named buildings inventory (all 14 in a4)

Ram Singh II tomb, Sawai Jai Singh ll Tomb, Sawai Pratap Singh tomb, Sawai
Bhawani Singh Tomb (r=6), Sawai Madho Singh II's tomb, Sawai Man Singh II Tomb
(the Gaitor set) · silk shop (r=6, mis-tagged monument — name regex hit; will
be re-roled commercial) · 47A · Shiva Temple (r=6, rf gabled, c11_11) ·
Government Girls Senior Secondary School (r=3) · Nice Cafe · Devansh Pareeek ·
Nalbandan Masjid (r=4).

Temple/religious rule: the work order regex "mandir|temple|mahadev|ganesh|dev
ji" can only be expressed as multiple substring rules (the engine takes ONE
substring per rule). Only "Shiva Temple" matches by name in a4. The masjid
(r=4) gets red_sandstone + crenellated parapet but NO chhatris (domed
chhatris on a mosque would be wrong — documented deviation).

## 6. Roads

Class km: cl3 4.9 · cl4 5.9 · cl5 73.6 · cl6 7.7 · cl7 2.1 · cl9 3.9.
Mohalla lanes are cl5 (71 km unnamed) — street-front matching by nearRoad
distance must include cl5/6 exactly as SHARED_RULES warns. Amer Road is the
only through-corridor (11 m wide, cl3).

## 7. Props state

- Trees: west gorge/hill chunks at or near the 400 cap (c10_9: 394, c10_10:
  377, c11_8: 379) but the DENSE mohalla + infill chunks are barren: c10_12:
  0, c12_9: 0, c14_10: 0, c14_12: 0, c14_11: 4, c11_10: 16, c11_11: 29.
  Neem-row enrichment targets those, cap-aware.
- Streetlights: 61-93 per chunk (pipeline emits 35 m spacing on cl<=4). Amer
  Road corridor + Subhash Chowk ring get gap-filling to ~20 m.
- Tanks: 44-80/chunk (pipeline 55% on h>=600). Height retunes in the east
  half will strand tanks at old roof planes — `a4_props.py` regenerates tk
  arrays for affected chunks AFTER rules apply (same recipe, new heights).

## 8. Bugs / findings (proposed, for orchestrator)

- **BUG-0028 (proposed)** — data/engine: pink-city facade heuristic
  `c[0] > c[1]` misfires on every cream/pastel color (all pipeline residential
  creams have r > g), so a4 (and any non-walled-city area using the default
  residential palette) renders 99.9% pink. Repro: `--stats a4` effective
  tiles. Root cause guess: heuristic meant for the walled-city pink tint but
  never scoped to it. Fix belongs to W12/atlas v2 (pickFacade needs a real
  district signal, e.g. zone or areas.json id). Area agents can band-aid via
  explicit `t` (what a4_rules.json does).
- **BUG-0029 (proposed)** — pipeline: Overture role data in Jaipur is ~99.7%
  residential; landmarks (schools, temples, museums) are r=0 with no name.
  Per-building xy overrides are the only reliable upgrade path; a
  name/place-theme enrichment in the pipeline (01_process) would fix it
  globally (W11 track).
- **ENV NOTE (not a repo bug)**: the sandbox Bash tool display layer strips
  `[m`-prefixed sequences (ANSI-reset-like) from tool OUTPUT — e.g. the
  literal source text `[minX, minZ]` displays as `inX, minZ]`. The repo files
  are intact (`node --check` + TS parser both clean; byte `indexOf` finds
  `[minX`). Any agent reading worker/engine source through Bash output should
  substitute `[` before eyeballing, or they will "see" corrupted code that is
  not corrupted. Verified with `scripts/safe_cat.sh` (outside repo, session
  tooling).

## 9. Plan (what W4 executes next)

1. `a4_rules.json`: corridor shopfronts (cl 3-4) -> chowk ring -> wall-edge
   pink fade -> mohalla cream/ochre (west) -> pastel infill (east, f3-5
   p-cascade) -> temple/religious rules -> Gaitor + Govind Dev Ji overrides
   -> Gaitor suppress r=35.
2. `a4_heroes.py`: Gaitor terraced marble platform (plinth records, cr:1,
   weathered_white) + 5 white-marble chhatri GLBs (`a4_gaitor_*.glb`) +
   Govind Dev Ji shikhara GLB + `heroes/a4.json` manifest.
3. `a4_circle.py`: Subhash Chowk island park zone + palm ring + light ring.
4. `a4_props.py`: Amer Road streetlight gap-fill, mohalla neem rows, palm
   pairs at temple gates, Pondrik Park trees + zone, tank regeneration for
   retuned chunks.
5. QA: BEFORE/AFTER shots (Gaitor ridge, Govind forecourt, mohalla lane,
   corridor golden hour, night temple, Subhash Chowk) + gates (tsc, node
   --check, UV harness 400/400).
