# Part 2 — Work Order 21 Report: Zone Z21 (City Palace & Jantar Mantar Core)

## 1. Executive Summary
Zone `z21` (**City Palace & Jantar Mantar Core**, chunks `c12_12`, `c12_13`, `c12_14`, `c13_12`, `c13_13`, `c13_14`) has been rebuilt as a **28,938-placement** multi-part architectural zone covering **100.0% (2,873 / 2,873)** of procedural building footprints and **100.0% (2,649 / 2,649)** of road polyline segments.

Following initial feedback that a single-shell pass lacked GTA-6-level architectural depth, every chunk was rebuilt with full multi-piece compositions: ground-floor portals/arcade bays/shutters, stacked upper storeys with alternating Jaipur heritage finishes, projecting carved jharokhas and balconies, sandstone chajja overhangs, rooftop parapets/merlons/jalis/chhatris/water tanks, interior furnishings, bazaar lighting, and street life.

## 2. Research & District Grammar
Research notes were authored in `public/world/part2/z21/notes.md` covering real Jaipur street corridors and landmarks:
- **Palace Quarter & Landmarks:** City Palace (`c12_13`), Jantar Mantar (`c12_13`), Hawa Mahal & Sireh Deori Bazaar (`c13_13`), Badi Chaupar (`c13_13`), Tripolia Gate (`c12_14`, framing the sightline west to Iswari Lat in `c11_14`), Govind Dev Ji Temple (`c12_12`), Gemstone Ganesh Museum (`c13_12`, all-white `chuna_white` Bhargava Bhavan haveli), and Johari Bazaar (`c13_13`–`c13_14`).
- **Palette & Aging (`part1-w22-THEME.md`):** Dominant `terracotta_pink`, `jaipur_pink`, `faded_jaipur`, `dusty_rose`, `chuna_white` lime-plaster arches/jalis, and `red_sandstone` trims, with `warm_peach`, `marigold_wash`, and `indigo_wash` pockets inside residential gallis.

## 3. Per-Chunk Metrics & QA Gate Results
Ran `python3 tools/part2/qa_zones.py --zone z21` after final edits:

| Chunk | Placements | Building Coverage | Road Coverage | Multi-Piece Buildings | Gate Status |
|---|---:|---:|---:|---:|---|
| `c12_12` | 4,123 | 183 / 183 (100.0%) | 283 / 283 (100%) | 183 / 183 | PASS (0 errors, 1 warn) |
| `c12_13` | 3,929 | 236 / 236 (100.0%) | 299 / 299 (100%) | 229 / 236 | PASS (0 errors, 5 warn) |
| `c12_14` | 5,546 | 631 / 631 (100.0%) | 556 / 556 (100%) | 631 / 631 | PASS (0 errors, 1 warn) |
| `c13_12` | 5,391 | 649 / 649 (100.0%) | 572 / 572 (100%) | 649 / 649 | PASS (0 errors, 1 warn) |
| `c13_13` | 3,817 | 365 / 365 (100.0%) | 439 / 439 (100%) | 365 / 365 | PASS (0 errors, 0 warn) |
| `c13_14` | 6,132 | 809 / 809 (100.0%) | 500 / 500 (100%) | 809 / 809 | PASS (0 errors, 0 warn) |
| **Total** | **28,938** | **2,873 / 2,873 (100.0%)** | **2,649 / 2,649 (100%)** | **2,866 / 2,873** | **PASS (0 errors, 8 warnings)** |

- **Gate Summary (`qa_zones.py --zone z21`):** `G0` 0 errors, `G1` 0 errors, `G2` 0 errors, `G3` 0 errors, `G4` 0 errors, `G5` 0 errors (`dossier.md` 56,546 bytes), `G6` 0 errors (8 non-blocking heuristic warnings).
- **Production Build (`npm run build`):** Passed with exit code `0` (Next.js 16.5.1 Turbopack).

## 4. Border Stitching (SPEC §8)
All border-crossing `rd` polylines connect continuously to within `<= 2.0 m` of zone boundaries:
- North (`z=800`) → `z16` (Bani Park & Subhash Chowk)
- West (`x=800`) → `z20` (Chandpole & West Walled City, including Tripolia Bazaar toward Iswari Lat)
- East (`x=1600`) → `z22` (MI Road & Ram Niwas East, including Ramganj Bazaar)
- South (`z=2000`) → `z23` & `z24` (Johari, Bapu & Walled City South / Chaura Rasta & Johari Bazaar continuations)

## 5. Visual QA Captures
12 screenshots (`c12_13`, `c13_13`, `c12_12`, `c13_14` × day `12:00`, golden hour `17:30`, night `21:00`) and `capture-stats.json` are stored in `research/qa/part2-z21/`.
- Verified 3D street-level renders (`438.2K–712.9K` triangles, `1056–1296` draw calls) in `c12_13_day.png`, `c13_13_day.png`, `c13_14_golden.png`, and `c13_14_night.png`, confirming multi-storey stacked walls, rooftop merlons/coping/parapets, jharokhas, shop awnings, streetlamps, and road segments.

## 6. Known Limitations & Honest Self-Critique
- **G6 Heuristic Warnings (8):** `c12_12` (1), `c12_13` (5), `c12_14` (1), and `c13_12` (1) have minor G6a wall-repetition or G6c coordinate-alignment warnings on long straight bazaar colonnade walls. None block G0–G5 or G6 error gates, and `c13_13` and `c13_14` have 0 warnings.
- **SwiftShader Streaming on Remaining Captures:** Under CPU SwiftShader at `pr=0.4`, some secondary time-of-day captures (`c12_12_*`, `c13_13_golden/night`, `c12_13_golden/night`) timed out or captured while `STREAM 2 UP / 0 Q` was still uploading chunk geometry; the primary street-level renders (`c12_13_day`, `c13_13_day`, `c13_14_golden`, `c13_14_night`) all completed full `1 / 0 / 0` chunk streaming.
