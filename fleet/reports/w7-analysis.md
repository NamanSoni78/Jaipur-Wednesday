# W7 AREA ANALYSIS — a7 South Jaipur & C-Scheme

Area: a7 (24 chunks) | Agent: W7 | Date: 2026-12-10 | Base: V0.11.1 (2b32ac3)

## 1. Shape and scale

- 24 chunks: `c0_18..c9_19` (i0–9 x j18–19) + `c10_19..c13_19` (i10–13 x j19).
- **5,755 buildings** — the lightest building load in the fleet (fleet average
  ~10,600; a7 is ~54% of it). 69% of footprints are < 100 m², only 110
  buildings >= 800 m² — a bungalow-scale quarter, not a block-scale city.
- 2,094 trees at baseline (87/chunk average, but see §4: the distribution is
  inverted — the built-up chunks had ZERO trees).

## 2. Districts inside a7 (measured from road names + coordinates)

| District | World rect (approx) | Chunks | Character |
| --- | --- | --- | --- |
| C-Scheme colonial core | x[-400, 80], z[3240, 3910] | c9_18, c9_19, c10_19 (w edge) | The Marg grid: Sarojini, Lajpat, Gokhale, Tilak, Azad, Subhash, Vivekanand, Adinath Marg (cl 5, 6 m lanes), Ashok Marg N boundary (cl 4), Prithviraj Rd S boundary (cl 4), Bhagwandas Rd E boundary (cl 4) |
| Sardar Patel heritage belt | x[-1100, -400], z[3320, 3900] | c7_19, c8_19 | Dileep Kothi, Devi Niketan, big bungalow plots along the diagonal |
| Ajmer Road corridor (west) | x[-1250, -800], z[3200, 3600] | c7_18 (+ c2-c6 j18/19) | Trunk road (cl 1, 16 m) with mixed retail; Hathroi Fort at (-1173, 3294); Sagar Lake pocket at (-997, 3543) |
| Institutional/health campus east | x[800, 1200], z[3600, 3950] | c12_19 (+ c11_19) | SMS Hospital (17,678 m2 block), Surya Hospitals, KCJ Diagnostic; Hospital Rd, Motidungri Marg, Sawai Mansingh Rd |
| Central Park band | x[73, 990], z[3809, 4000] | c10_19, c11_19, c12_19 | Forest core 26,852 m2 at (525, 3915), forest strips east, farmland (links) 8,797 m2 inside, park slivers; the world's south edge cuts the real park |
| Railway quarter (far west) | x[-2400, -1600] | c4_18, c4_19 | Jaipur Junction station (6,123 m2), National Sorting Hub (15,177 m2 postal warehouse) |

## 3. Building stock (what the data says)

- **Roles: 5,749 residential (99.9%), 3 commercial, 1 civic, 2 monument.**
  Every institutional landmark (SMS Hospital 17.7k m2, Surya, KCJ, Heart &
  General, schools) is mis-roled `0` in Overture — the biggest data gap of
  the area.
- Floors: 2 (2,945) / 3 (2,804) — bungalow scale confirmed. Heights 5–10 m.
- **Effective facade tiles at baseline: 5,752 of 5,755 buildings read as
  `pink_jharokha`/`pink_plain`.** Root cause: `pickFacade`/`pickRoof` treat
  any cream color (r > g, e.g. #e8dcc4 = [232,221,196]) as "Pink City" — the
  walled-city tint logic leaks city-wide. a7 is south Jaipur, NOT the walled
  city: the whole area rendered pink at baseline. This is the single biggest
  visual bug W7 fixes (via `t:"weathered_white"` overrides).
- 16 named Overture buildings (SMS HOSPITAL, Jaipur Junction, Hathroi Fort,
  Dileep Kothi, National Sorting Hub, KCJ, Heart & General, Balaji Dham,
  Sant Ram Eye Centre, Devi Niketan, D38 tower, ...).

## 4. Green infrastructure at baseline (the deficit)

- **Trees: 2,094 total, and the distribution is inverted.** The fringe/hill
  chunks hold the trees (c0_18: 274, c1_18: 317, c10_19: 352, c11_19: 295)
  while the built-up quarter chunks had ZERO trees: c2_19, c3_18, c3_19,
  c7_19, c8_18, c8_19, c9_18 baseline = 0 trees. Kinds: 1,768
  broadleaf, 298 scrub, 28 palm (1.3% palm). Avenue canopy = the identity
  lever; W7 target 80–200/chunk.
- Zones: 17 park, 11 forest, 3 scrub, 2 farmland, 1 barren, 4 water, 31
  urban polys. Parks cluster around Statue Circle (7,931 m2 + slivers) and
  the Central Park forest core (26,852 m2); **gaps between the park polygons
  render gray-urban** (missing zn coverage in c10_19 x[60,268], c11_19
  x[642,690], c12_19 x[800,856]).
- Water: 4 polys, all far-west (x ~-3600; the western nallah), NONE at the
  Sagar Lake landmark (see §6).

## 5. Statue Circle geometry (measured from the road ring)

The Overture ring road ("statue circle", cl 4 tertiary) is a real circle:
center (57.4, 3932.4), radius 55.8–59.1 m. The garden inside had park
quadrant zones (7,931 m2 total) but ONE generic building sitting 4 m from
the exact circle center (suppressed by rule) and no authored garden.

## 6. Data bugs found (proposed to orchestrator; see w7-report.md)

- **BUG-0028 (proposed): Sagar Lake has no water polygon.** The landmark
  (Overture place) sits at (-997.2, 3543.2) but there is no `wa` poly within
  300 m; the "lake" is dry urban ground. Shore fabric (park zone + tree ring)
  delivered by W7; the water itself is W11's call.
- **BUG-0029 (proposed): ~69% of the Sagar Lake shore band (r 40–52 m) is
  occupied by real building footprints**, and multiple unnamed residential
  lanes (two pass within 6.5 m of the lake center point). Any future water
  poly there will need W11's overlap cleanup first.
- **BUG-0030 (proposed): the "Pink City" facade/roof logic keys on r > g of
  ANY building color** (`chunkWorker.js pickFacade/pickRoof`), so every cream
  building city-wide renders pink_jharokha/pink_plaster + pink_plaster
  roofs. a7 (5,752/5,755 buildings) demonstrated the leak at fleet scale;
  the proper fix (a geographic pink-city test, not a color test) belongs to
  W11/W12/W14 territory (worker + palette), logged for the orchestrator.
- **BUG-0031 (proposed): institutional roles are missing in Overture for
  a7** (SMS Hospital = residential). Fleet-wide the rule engine can patch
  per-area, but the upstream `01_process.py` role mapping deserves a look
  (W11 owns pipeline).

## 7. Landmark table (a7-relevant, from areas.json + data)

| Landmark | x, z | Data state found | W7 action |
| --- | --- | --- | --- |
| Statue Circle | 52.9, 3923 | ring road + stray building on the garden | suppress + authored garden (a7_circle.py) |
| Central Park | 512, 3995 (edge) | forest core + zn gaps | zn fill + lawn + grid (a7_park.py) |
| Surya Hospitals | 941.8, 3861.3 | unmarked blocks, role 0 | campus rules + override + campus wall |
| SMS Hospital | 1127.1, 3691.3 | 17,678 m2 block, role 0 | override (r3, commercial, f4, glass entrance) + campus wall |
| Amrapali Museum | -615.3, 3269.9 | 3,236 m2 block, role 0 | override (red_sandstone, ch 2) + campus wall (east split) |
| Real Connect Church | -912.6, 3349.3 | cluster of small blocks | override (white gabled, r4) |
| Sagar Lake | -997.2, 3543.2 | no water, dense shore | park zone disc + gap shore ring (a7_lake.py) |
| Silver Leaf School | -2286.1, 3277.1 | no building at the point | campus rules rect only |
| Shri Mahaveer College | 346.1, 3517.5 | **in c10_18 — NOT an a7 chunk** | skipped (ownership, SHARED_RULES section 2) |
| Jaipur Zoo / Archaeological Museum | 1096.1, 3452.8 | a3's territory | skipped per work order |

## 8. Quantified plan (delivered in this branch)

| Lever | Baseline | Delivered |
| --- | --- | --- |
| weathered_white bungalow fabric (C-Scheme + Patel belt) | 0 | 357 core + 117 patel-belt buildings |
| Gabled terracotta roofs (rf 2) | 0 | ~170 (48% of core) |
| Compound platforms (a7_walls.py) | 0 | 105 bungalow + 5 campus |
| Institutional campus treatment | 0 | ~180 buildings + 5 campuses |
| Statue Circle authored garden | stray building | 24 plinth arcs, mast, statue+canopy, 30 palms, 24 broadleaf |
| Park zn fill | 3 gaps | 3 park polys added (c10_19, c11_19, c12_19) |
| Trees | 2,094 (inverted) | + ~5,000 avenue/canopy trees incl. 470 palms |
| Night/street furniture | 1,043 streetlights | unchanged (already adequate) |

Analysis JSON: `research/qa/areas/a7-deep.json`; rule report:
`research/qa/areas/a7-report.json`.
