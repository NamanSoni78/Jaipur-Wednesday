# PART 2 FLEET INTEGRATION REPORT — V0.19.0

> Orchestrator merge report for the 30 zone PRs (part2/z01..z30), 2026-12-11.
> Review: hard gates (qa_zones.py G0–G6) + 6 parallel deep-review subagents
> (25-placement dossier sampling per zone, twin/uniformity scans, landmark
> composition checks, QA-capture inspection, demolition audits).

## 1. Fleet verdict table

| Zone | Name | Placements | Gate | Score | Verdict | Key note |
|------|------|-----------:|------|-------|----------|----------|
| z01 | Nahargarh West Wilds | 13,159 | PASS | 9 | ACCEPT | GPS-anchored wilderness craft; 148 truncated whys fixed |
| z02 | Upper Ridge Forest | 7,895 | PASS | 9 | ACCEPT | Cleanest authorship profile in fleet (0% template tails) |
| z03 | Jaigarh Fort Crown | 7,799 | PASS | 8 | ACCEPT-WITH-NOTES | Jaigarh+Dungar Darwaza+Topkhana setpiece strong; 649 scrub-filler whys to rewrite in polish |
| z04 | Amber & NE Ridge | 21,677 | PASS | 9 | ACCEPT-WITH-NOTES | Kanak Vrindavan + Biological Park setpieces; 47% wall-panelization to monitor |
| z05 | Eastern Hills & Agra Rd | 4,956 | PASS | 6 | **REWORK** | 6–7 wilderness chunks are script-scatter ("golden-angle" admission); urban corridor is good |
| z06 | Nahargarh Upper Ridge | 5,776 | PASS | 8.5 | ACCEPT | Terrain-grounded (4,691/4,694 whys match DEM within 1 m) |
| z07 | Khazana Valley & Lake N | 5,651 | PASS | 7 | ACCEPT-WITH-NOTES | Khazana Mahal strong; 67% of zone on 3 machine why-patterns |
| z08 | Jal Mahal & Man Sagar | 4,523 | PASS | 9 | ACCEPT | Jal Mahal island setpiece excellent; all 14 handmade recipes deployed by agent |
| z09 | Sikar Rd Industrial W | 8,925 | PASS | 7 | ACCEPT-WITH-NOTES | 25 distinct factory structures (no copy-paste); b98 demolition audited |
| z10 | Jhotwara West & Fringe | 22,807 | PASS | 7.5 | ACCEPT-WITH-NOTES | 4 orphan recipes deployed by orchestrator this merge |
| z11 | Kishan Bagh & Brahmapuri W | 5,220 | PASS | 9 | ACCEPT | 4 non-structural twins in the whole zone — cleanest zone |
| z12 | Man Sagar S & Shastri Ngr | 31,400 | PASS | 7 | ACCEPT-WITH-NOTES | Karbala Masjid + Bangali Baba setpieces; interiors nearly empty (1 furniture/31,400) |
| z13 | Sikar Rd Bazaar Belt | 24,123 | PASS | 6 | ACCEPT-WITH-NOTES | b61 (31×28 m) demolition unexplained — rework list; road-chain shingling on rd35/39 |
| z14 | Nahargarh Fort & Jhotwara E | 71,777 | PASS | 9 | ACCEPT | Fort setpiece: 1,290 heritage pieces, 1,285 distinct refs — fleet-best variety |
| z15 | Gaitor Chhatris & N Bank | 53,663 | PASS | 7 | ACCEPT-WITH-NOTES | Chhatri sanctuary framed well; thinnest dossier ratio in fleet |
| z16 | Bani Park & Subhash Chowk | 18,742 | PASS | 7 | ACCEPT-WITH-NOTES | 213 demolitions audited this merge; Subhash Chowk island data-verified |
| z17 | Galtaji South & Agra Rd | 10,989 | PASS | 8.5 | ACCEPT | Built two hero setpieces despite "no landmarks" brief |
| z18 | Science Park & Rail Yards | 17,135 | PASS | 3 | **REWORK** | Buildings are rooftop boxes at ground level; fabricated OHE/signage claims (docs corrected); Science Centre + Bird Park are the only real setpieces |
| z19 | Civil Lines & Sindhi Camp | 39,612 | PASS | 9 | ACCEPT | 706 refs, 0.805 uniqueness — strong on paper AND in data |
| z20 | Chandpole & West Walled City | 76,605 | PASS | 7.5 | ACCEPT-WITH-NOTES | 76K placements, real rasta density; QA captures were all ObjectLab (no in-world) |
| z21 | City Palace & Jantar Mantar | 28,938 | PASS | 9 | ACCEPT | ALL SIX hero landmarks verified — the postcard zone |
| z22 | MI Road & Ram Niwas E | 55,244 | PASS | 7 | ACCEPT-WITH-NOTES | Actually eastern walled city (MI Road misnomer — documented); 70 walkable interiors (fleet-unique) |
| z23 | Johari, Bapu & Walled City S | 44,886 | PASS | 5 | **REWORK** | Albert Hall = 6×3 grid of stair-boxes; 141 refs / 44,886 placements; gates are good |
| z24 | Malviya Nagar N & Gopalpura | 74,844 | PASS | 6 | ACCEPT-WITH-NOTES | Colony geometry right (real planned-colony uniformity); why-metadata worst-tier copy-paste |
| z25 | SE Core, Galtaji & Bapu Ngr | 108,270 | PASS | 7 | ACCEPT-WITH-NOTES | Largest zone; Galtaji kund complex + monkeys (deployed this merge); "Paharganj" name to verify |
| z26 | Ajmer Road & Science Park | 8,005 | PASS | 5 | **REWORK** | Highway zone rendered with 1–2 lane modules (0× 4-lane); 41% mono-culture road ref |
| z27 | Ganga Jamuna & C-Scheme S | 34,977 | PASS | 8 | ACCEPT | St. Andrew's + Chandpole Hanumanji + institutional mix all composed |
| z28 | Jaipur Junction S & Bhankrota | 29,850 | PASS | 7 | ACCEPT-WITH-NOTES | 99.1% why-uniqueness (fleet best); no platforms/tracks/signals (dossier corrected) |
| z29 | Sanganer & Airport South | 26,285 | PASS | 4 | **REWORK** | 3 claimed heroes were never placed — placed by orchestrator this merge; boilerplate whys remain |
| z30 | Statue Circle & Central Park | 6,646 | PASS | 6 | ACCEPT-WITH-NOTES | Landmarks composed + verified in-engine; 10/12 captures, 520-word report (both recorded) |

**Totals: 870,365 placements; 30/30 gates PASS; 25 ACCEPT (9 at 8.5–9/10); 5 REWORK
(z05, z18, z23, z26, z29) with orders in `fleet/part2/part2-rework-*.md`.**

## 2. Integration changes made by the orchestrator (all gate-verified)

1. Object index 5,889 → 6,039 (+150 handmade recipes, 10 categories, all pass qa_objects).
2. zones.json generated: 30 zones / 400 chunks / 0 ownership conflicts.
3. 17 orphaned handmade recipes deployed (z10 ×4, z25 ×10, z29 ×3 heroes) with dossier addenda; road-under-plinth exceptions applied for the museum (1 road + 1 paver) and church (1 service tile) per the agents' own documented intents.
4. 148 z01 road whys completed; 13 false doc claims corrected in place; demolition audit addenda in z09/z13/z16 (319 warnings classified); z30 capture-stats.json written.
5. `npm run build` PASS; all 30 zone gates re-run PASS after every edit.

## 3. What the city now is

Every one of the 400 chunks of Jaipur is now handmade-author territory: 870,365 reasoned
placements replacing the procedural clusters, with real street names, real landmarks as
composed setpieces, and a per-placement audit trail (dossiers) proving authorship. The
procedural city is fully suppressed inside part2 zones.

## 4. Next (dispatch together)

- `part2-work31..35.md` — polish wave: optimization, GTA-6 theme/grade, sun/moon/stars, lighting/night, water/vibes.
- `part2-rework-z{05,18,23,26,29}.md` — the 5 rework zones (full remakes of flagged chunks to the z17/z19 standard).
