# PART 5 — TERRITORY REBUILD DISPATCH (from V0.21)

**25 markdown work orders — dispatch ALL of them in parallel.** Baseline for every agent:
`main` @ `8d4059dd34` (V0.21.0 production, 2026-12-14).

| File | Territory | Zones | Placements | Special duty |
| --- | --- | --- | --- | --- |
| `part5-work1.md` | The West Edge: Nahargarh West Wilds & Sikar Road Industrial Belt | z01+z09 | 22,084 | Wild terrain material work (outcrops, scree, dry riverbeds) + industrial yards |
| `part5-work2.md` | The Ridge: Upper Ridge Forest & Nahargarh Upper Ridge Forest | z02+z06 | 13,671 | Forest canopy silhouette quality + wildlife vibes |
| `part5-work3.md` | The Fort Crown: Jaigarh Fort, Khazana Valley & Lake North | z03+z07 | 13,450 | Jaigarh ramparts, Jaivana cannon, cannon foundry; Khazana valley lake + dam |
| `part5-work4.md` | The Northeast: Amber Ridge Wilds, Eastern Hills & Agra Road Wilds | z04+z05 | 30,398 | Amber tourist-bazaar ribbon + hill silhouettes |
| `part5-work5.md` | The Water Palace: Jal Mahal & Man Sagar Lake | z08 | 4,523 | Jal Mahal palace setpiece; dam sluice bays; Amer Road lakefront bazaar |
| `part5-work6.md` | The Village Fringe: Jhotwara West | z10 | 22,807 | Village realism — India lived-in, not slum cliché |
| `part5-work7.md` | The Lake South: Man Sagar South & Shastri Nagar | z12 | 31,400 | Shastri Nagar 3-4 storey walkups with real rooftop life |
| `part5-work8.md` | The North Bank: Kishan Bagh, Brahmapuri West & Gaitor Chhatris | z11+z15 | 58,883 | Gaitor ensembles + ghat steps down to the water |
| `part5-work9.md` | The Bazaar Belt: Sikar Road Bazaar | z13 | 24,123 | Sikar Road bazaar energy at golden hour |
| `part5-work10.md` | The Fort Approach: Nahargarh Fort & Jhotwara East | z14 | 71,777 | Nahargarh Fort approach road, bastion silhouettes at dusk |
| `part5-work11.md` | The Colonial Quarter: Bani Park & Subhash Chowk | z16 | 18,742 | Bungalow garden-wall streetscapes |
| `part5-work12.md` | The Temple Hills: Galtaji South & Agra Road | z17 | 10,989 | Galtaji tank architecture + hillside steps |
| `part5-work13.md` | The Rails: Science Park & Railway North Yards | z18 | 12,553 | Rail-yard depth reads + night yard lighting |
| `part5-work14.md` | The Gateway: Civil Lines & Sindhi Camp Approach | z19 | 39,612 | Bus terminal energy + colonial avenues |
| `part5-work15.md` | The West Gate: Chandpole & West Walled City | z20 | 76,605 | Walled-city bazaar realism — the postcard Jaipur |
| `part5-work16.md` | The Royal Core: City Palace, Jantar Mantar & the Palace Quarter | z21 | 28,938 | The single most-seen spot in the game — highest polish bar |
| `part5-work17.md` | The Boulevard: MI Road & Ram Niwas East | z22 | 55,244 | MI Road shopfront + street-furniture density; Albert Hall at golden hour |
| `part5-work18.md` | The Great Bazaars: Johari, Bapu & Walled City South | z23 | 59,160 | Johari/Bapu golden hour — the GTA-6 street-energy bar |
| `part5-work19.md` | The Modern South: Malviya Nagar North & Gopalpura | z24 | 74,844 | Modern-Jaipur verticality + traffic corridors |
| `part5-work20.md` | The Southeast Giant: Southeast Core, Galtaji & Bapu Nagar | z25 | 108,270 | Southeast core skyline + Galtaji complex south |
| `part5-work21.md` | The Highway: Ajmer Road & Science Park West | z26 | 13,833 | Ajmer Road 4-lane + Metro viaduct spans (from V0 |
| `part5-work22.md` | The Living Core: Ganga Jamuna & C-Scheme South | z27 | 34,977 | C-Scheme cafe/boutique streets + Ganga Jamuna density |
| `part5-work23.md` | The Junction: Jaipur Junction South & Bhankrota | z28 | 29,850 | Station forecourt energy + rail-adjacent logistics |
| `part5-work24.md` | The Craft South: Sanganer & Airport South | z29 | 30,719 | Sanganer craft streets + airport corridor at night |
| `part5-work25.md` | The Civic Garden: Statue Circle, Central Park & Tonk Road South | z30 | 6,646 | Civic garden gold-hour postcard + night circle lighting |

**The round:** each agent owns a non-overlapping map territory (25 territories cover all 30 zones
+ the z_vibes overlay). Full rebuild authority inside the territory ("do it anyhow"), custom look
allowed (documented), the V0.21 Rust core (bake/grade/WASM) as the tooling base, and a HARD
VISION GATE: **>=150 distinct native-vision-approved frames per territory** (ledger 1-to-1,
orchestrator-audited, lying = rejected), plus the ground war (burial/float/wall-continuity,
measured with `npm run grade`).

**Debt folded into territories:** vehicles catalog (w19 never returned) -> W21 highway territory
rebuilds `catalog/vehicles/**` exclusively; heritage catalog (w20 never returned) -> W3 fort
territory rebuilds `catalog/heritage/**` exclusively; kitchen_bath/micro_details/market in-situ
vision debt -> W22/W15/W18 respectively + 10-closeup duty for all.

**Territory seams:** roads/lakes/fort walls that cross boundaries are built per-side and
documented; the orchestrator reconciles at merge (as in V0.19/V0.20/V0.21).

**After the fleet returns:** orchestrator reviews + merges -> V0.22 -> the round after that
(world polish, characters, gameplay).
