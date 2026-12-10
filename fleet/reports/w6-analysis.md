# W6 — AREA a6 ANALYSIS: Railway, Civil Lines & Ajmer Road Corridor

> Agent W6, branch `fleet/w6`, base V0.11.1 (2b32ac3).
> Method: `python3 scripts/pipeline/07_area_overrides.py --stats a6` +
> `scripts/pipeline/areas/a6_explore.py` + `a6_geo.py` + `a6_inventory.py`
> (all committed) + OSM API cross-verification
> (`scripts/osm_*.xml` extracts, `scripts/osm_analyze.py`).

## 1. Area stats (measured)

- 50 chunks (i0–9 × j13–17), 14,894 buildings — largest count in the fleet.
- Roles: residential 14,876 (99.9 %), the rest a handful of civic/religious.
- Effective tiles: `pink_jharokha` 10,437 + `pink_plain` 4,440 — i.e. the whole
  area currently reads as generic pink-city (pipeline cream palette r>g
  triggers the pink facade pick). This is the "plain boxes" problem to fix.
- Heights: fallback-seeded 5–10 m (f 2–3) nearly everywhere; only ~15 records
  above 11 m (Radisson City Center 22 m the tallest).
- Footprints: median 46–105 m² per chunk; 33–69 % of records are < 60 m²
  (compound walls, outhouses, chhajja strips — they vanish in far-ring LOD by
  design).
- Roads: class 5 (residential lanes) 104 km, class 2 (primary) 24.6 km,
  class 4 16.6 km, class 7 22 km, class 1 1.8 km, class 6 23.2 km.
  The Ajmer Road trunk itself only clips the SE corner (see §3.4).
- Trees 3,249 (concentrated in the Dravyavati river valley: c0_14 369,
  c1_14 377, c1_13 366 — the urban quarter is nearly treeless).
- Water: 19 polys — the Dravyavati/Dravyavati channel along the west edge
  (X ≈ −3700…−3600, N–S through c0_13…c0_17).
- Named anchors in data: District & Sessions Court (10,161 m² at
  (−1878,2640)), SSG Pareek PG College (3,153 m²), Chaupal (3,412 m²),
  Ganpati Tower (3,554 m²), Swagatam RTDC Hotel, City Plaza Mall,
  Radisson City Center, Crystal Mall, Kanvar Kanan park zones, bird-park
  zones at (−3200…−3024, 1432…1600).

## 2. Geography verification (IMPORTANT — two data corrections)

Cross-checked Overture landmarks against OSM/Overpass data fetched live
(Way 163423842 = the real station building; rail ways 661988079/778662449/
1545902111/736517657; landuse=railway way 375890432; Nominatim geocodes for
Jacob Road / Collectorate / Jai Mahal Palace).

### 2.1 Jaipur Junction is NOT at the Overture POI

- The Overture place point "Jaipur Railway Station" (−3345.6, 2908.0) sits
  **on the running lines 1.2 km NW of the real station building**. It is a
  misplaced POI (rail corridor at that point; nearest real feature: Panipech
  side of the yard).
- The REAL station (OSM way 163423842, 7,263 m², name "Jaipur Junction")
  converts to world **(−2286…−1957, 3212…3352)** — a long NW–SE headhouse
  parallel to the tracks, main facade facing NNE toward the forecourt and
  Station Road. Overture's building copy of it ("Jaipur Junction", 6,123 m²,
  h 9.66 m) lives in **a8's chunk c4_18** (read-only for me).
- The platform band (OSM platform ways) runs (−2860,3012) → (−1948,3383):
  the NW ~60 % of the platforms and the whole yard throat are INSIDE a6
  (chunks c3_17/c4_17); the headhouse straddles the a6/a8 boundary with its
  NW tip at (−2278,3212) — 12 m south of my south edge (Z = 3200).

**Decision (documented deviation from the work order):** the hero GLB
`a6_station.glb` is placed at the REAL station position (facade line
(−2278,3212)→(−1957,3333), centroid (−2122,3276)), NOT at the Overture POI
(−3345.6,2908). Placing a station facade 1.2 km from the real one would
break the 1:1 premise of the project. The GLB envelope is sized to fully
contain the a8-side Overture station box so no z-fighting can occur
(a8's record is inside my model volume and invisible). The QA camera
"facade from the forecourt" moves to pos=−2090,3185 (see w6-report.md).
Risk for the orchestrator (also in the PR body): if W8 later builds its own
station hero at the same site, one of the two must be dropped at merge.

### 2.2 The railway corridor is a NW→SE diagonal, not the west-edge band

All main lines (Delhi/Ringas line from Khatipura NW, Sikar line from Nindar
NNW, Ajmer line from the SW) converge just west of a6's west edge and enter
the area as ONE multi-track corridor at (X=−4000, Z≈2560–2700), running SE
along centerline points (−4000,2620) (−3710,2769) (−3411,2838) (−3064,2944)
(−2771,3062) (−2513,3161) (−2226,3267) to the station throat. The OSM
landuse=railway polygon (world bbox (−3656,2750)…(−1837,3569)) covers the
yard. 289 Overture buildings currently squat within 90 m of the centerline
(biggest squatter concentration: c2_17 with 110).

### 2.3 Civil Lines — where the colonial quarter actually is

Modern "Civil Lines" (Jacob Road / Bais Godam / Jai Mahal Palace, geocoded
26.912–26.915 N, 75.785–75.788 E) lies SOUTH of the station — in a8's
territory, not a6. The colonial-era civil-station fabric INSIDE a6 is the
**Collectorate + District Court quarter** (Collectorate Circle at
(−1951,2447), District & Sessions Court at (−1878,2640), gardens, RTDC
hotel) between the rail corridor and Bani Park, plus the bungalow streets
around Kanti Chandra Road. St. Andrew's Church (data landmark (−547.7,1883))
is actually "Nirwan Marg, outside Chandpole Gate" — a separate colonial
relic near the walled-city edge, treated as its own small precinct.

**Decision:** the in-game "Civil Lines quarter" = the Collectorate/Court
band + the bungalow streets around it:
`worldRect [−2150, 2220, −1450, 2950]` minus the rail corridor strip.
Documented as the northern arm of the real quarter; the Jacob Road core is
W8's to dress.

### 2.4 Ajmer Road only clips the SE corner

NH48 "Ajmer Road" enters a6 at (−834,3017) and exits south at (−613,3200)
(340 m inside my area; the strip proper continues into a8). The commercial
convergence that reads "Ajmer Road strip" in a6 is the SE wedge where Ajmer
Rd meets Station Rd (west end at (−1958,3199) by the station forecourt),
Khasa Kothi Flyover, Mirza Ismail Road (west end (−1835,2896)→(0,3031)) and
Sansar Chandra Rd (south end (−431,3017)). Treatment: one commercial-strip
ruleset over the SE wedge with the strongest shopfront density along the
trunk/primary network (nearRoad ≤ 12 m).

## 3. District → rule-band mapping (final)

| # | District | worldRect (x0,z0,x1,z1) | Chunks (core) | Read |
| - | -------- | ----------------------- | ------------- | ---- |
| D1 | Rail corridor + yard + platforms | corridor polygon (§2.2) + 60–110 m flanks | c0_15/16, c1_15/16/17, c2_15/16/17, c3_15/16/17, c4_16/17 | cleared tracks (delete generics inside landuse poly), long platform godowns `industrial_brick`/`tin_shed` h 5–7 m, `tin_rusted` roofs; Piru Lines railway colony (−3560…−3130, 2061…2648) = small plaster quarters with tin roofs |
| D2 | Station + forecourt approach | (−2400,2900)…(−1950,3200) + facade strip | c4_17, c5_17 | hero GLB `a6_station.glb` at (−2122,3276) ry≈−20.7°; plaza apron in GLB; injected platform slabs + canopies (a6_station.py); suppressed clutter in forecourt rect; approach road added to reach Station Rd stub |
| D3 | Civil Lines colonial quarter | (−2150,2220)…(−1450,2950) minus corridor | c5_15, c5_16, c6_15(W), c6_16(W), c4_16(E) | `weathered_white` walls (#f0ece2/#e6e0d2/#efe8da + jitter), f 1–2, `rf:2` gables on ≥50 %, `gravel_flat` roofs, boundary-wall plinths (injected, cr:1, h 1.1 m, plaster_cream), heavy broadleaf canopy 60–150/chunk |
| D4 | Bani Park | (−2900,1350)…(−1650,2250) | c3_14/15(S), c4_14/15/16(N), c5_14/15(W), c6_14(N) | pastel walls (pale pink/cream/mint/butter), f 2–3, tk 50 %, street trees kind 0, 40–80/chunk |
| D5 | Ajmer Rd / Station Rd / MI Rd commercial wedge | (−2000,2400)…(0,3200) along the arterial net | c5_17, c6_17, c7_17, c8_17, c9_17 + MI Rd bits c5_16/17..c9_16/17 | `g:shopfront_v2` on nearRoad ≤ 12 m, `commercial`/`office_glass` mix f 3–5 (h 10–17 m), sign-band wall palette deep-green/maroon/cream, corner towers f+1 (computed overrides) |
| D6 | Dense north housing (Shastri Nagar/Jhotwara/Panipech/Ambabari) | (−4000,1200)…(−1100,1600) | c0_13…c5_13, c6_13, c7_13(N) | warm cream/ochre palette, f 2–3, street trees 40–80/chunk on lanes, Ambabari terminus keeps its civic/commercial blocks |
| D7 | Walled-city west edge (outside Chandpol) | (−450,1600)…(0,2900) along the rasta lanes | c9_14/15/16 (E parts) | pink palette + `shopfront_v2` on the bazaar lanes (fabric continues a3's walled city) |
| D8 | Dravyavati river valley + Bird Park + Kanvar Kanan | west edge X < −3500; bird park (−3200…−3024,1432…1600); Kanvar Kanan (−2620…−2460,1830…1930) | c0_13…c0_17, c1_13/14/15, c2_13/14 | keep natural (forest/scrub zones already dense); add bird-park canopy + park trees; St. Andrew's precinct (−650…−450,1800…1960) civic-white treatment |

## 4. Chunk ownership sanity

All 50 chunks c{0..9}_{13..17} are in my areas.json list; no rule, override,
suppress, injection or road addition touches any other chunk (helpers assert
centroid-in-owned-chunk before writing). a8 chunks (c*_18) are READ-ONLY in
this analysis (station-box overlap check, §2.1).

## 5. Implementation plan (order matters)

1. `a6_station.py` — corridor clearing (delete generics inside the OSM
   railway landuse polygon, keep hx/up), platform-slab + canopy injection
   (injected records carry `ov:"w6-platform"`), forecourt clutter
   suppression, station approach road into c4_17/c5_17.
2. `a6_rules.json` (static, hand-tuned) + `a6_build_rules.py` (emits the
   computed corner-tower overrides into the same file) — the full district
   styling per §3. Applied via `07_area_overrides.py`.
3. `a6_walls.py` — Civil Lines boundary-wall plinth injection (cr:1, 1.1 m).
4. `a6_trees.py` — canopy + street trees + park trees (caps: 400/chunk;
   skip footprints/roads/water).
5. `a6_tanks.py` — regenerate `tk` for all 50 chunks at 50 % against
   post-rule heights (tanks float if heights change — the worker places
   tanks at `heightAt + tk[2]`).
6. `tools/a6_station_glb.py` — hand-built Indo-Saracenic headhouse GLB
   (< 150 k tris) + `heroes/a6.json` manifest at the corrected position.
7. QA battery (before/after) per the work order + UV harness + tsc +
   node --check; reports.

## 6. Risks / open items for the orchestrator

- **BUG-0028 (proposed): Overture place "Jaipur Railway Station" is
  misplaced ~1.2 km NW of the real Jaipur Junction (it sits on the running
  lines near Panipech).** Repro: convert (−3345.6, 2908.0) back to lat/lon
  (26.9271, 75.7774) and compare with OSM way 163423842 (26.9201, 75.7876).
  Impact: any fleet logic keyed on landmarks.json POIs inherits the error
  (this work order's coordinates came from it). Fix suggestion: re-anchor
  landmarks.json transit POIs from OSM building names at merge time.
- **BUG-0029 (proposed): Overture buildings cover the rail corridor**
  (289 records within 90 m of the real alignment inside a6; e.g. 110 in
  c2_17). No rail theme is ingested, so the corridor reads as dense housing.
  Fix (done for a6): helper clears landuse=railway polygon; other areas on
  the same lines (a1/a2 west, a8 south) need the same pass at merge.
- a8's c4_18 contains the Overture "Jaipur Junction" building box; my GLB
  envelope contains it (hidden inside), but if W8 styles it as a landmark
  the two reads could double up — coordinate at merge.
- The forecourt approach road gap (Station Rd stub ends at (−1958,3199)):
  added a short cl-5 link in c4_17/c5_17 via helper; OSM has no mapped road
  there (verified in the station XML extract).
