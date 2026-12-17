# Part 5 — Work Order 6 Report: The Village Fringe (Jhotwara West, `z10`)

- **Branch**: `part5/w6` (branched from V0.21.0 `8d4059dd34`)
- **Territory**: Zone `z10` — Jhotwara West & Village Fringe (`rect: [5, 6, 9, 8]`, `x in [-2000, 0]`, `z in [-1600, -400]`, 15 chunks: `c5_6`..`c9_8`)
- **Scope**: Only `z10`-owned paths (`public/world/part2/z10`, `public/assets/objects/catalog/handmade_p5w6`, `public/assets/objects/tex/handmade_p5w6`, `public/assets/objects/index.json`, `fleet/part5/w6`, `fleet/reports/part5-w6-report.md`, `research/qa/part5-w6`). Zero edits to `src/`, `rust/`, `tools/`, `package.json`, `package-lock.json`, or neighbor zones.

## 1. Executive Summary

Jhotwara West (`z10`) has been rebuilt through three full passes (culminating in Pass-3 architectural & street-life enrichment) and verified with native vision frame-by-frame across day, golden hour, and night.

| Gate | Baseline (V0.21.0) | Pass-3 Final | Status |
| --- | --- | --- | --- |
| `qa_zones.py --zone z10` | 22,807 placements — FAIL (2923 errors), 2 warnings | 10,565 placements — PASS (0 errors), 170 warnings | PASS |
| `qa_objects.py --category handmade_p5w6` | N/A (new) | 14 recipes — PASS (0 errors), 0 warnings | PASS |
| Road `Bmid` (`< -1 cm`) | 54 / 1615 (3.34%) | 0 / 1488 (0.00%) | PASS |
| Road `Ball` | 3 | 0 | PASS |
| Road `Fmid` (`> +18 cm`) | 72 / 1615 (4.46%) | 1 / 1488 (0.07%) | PASS |
| Roots `rootB` (buried) | 205 / 3612 (5.68%) | 13 / 3949 (0.33%) | PASS |
| Roots `rootF` (floating) | 67 / 3612 (1.85%) | 32 / 3949 (0.81%) | PASS |
| `unknownIds` | 0 | 0 | PASS |
| TypeScript & Next.js build | Green | `npx tsc --noEmit` (`TSC_OK`), `npm run build` (5/5 static pages) | PASS |
| Native Vision Ledger | 0 | 304 total inspected / 181 distinct Pass-3 `after` PASS (100.0%) | PASS |

## 2. Front A & B — World, Architecture & Ground Improvements

### Custom `handmade_p5w6` Catalog (14 recipes, 6 custom textures)
- **7 Enriched Rajasthani Building Recipes** (Pass-3 overhaul): `builder_flat_2f`, `builder_flat_3f`, `colony_house_1f`, `compact_shop_1f`, `kirana_shop_2f`, `narrow_house_2f`, `village_hut_stone`. Each features 4-sided recessed dark-framed windows, chhajja sunshades, pilasters, cornices, awnings, veranda pillars, rooftop Sintex water tanks, stair mumtys, TV masts, dark stone plinths, and warm amber emissive glass at night.
- **5 Village-Fringe Hero Setpieces**: `brick_kiln_bhatta`, `chai_puncture_shack`, `dairy_fodder_compound`, `scrapyard_enclosure`, `unfinished_rcc_build`.
- **2 Ground & Wall Pieces**: `sandstone_plinth_pad`, `compound_stepped_6m`.
- **LODs & Indexing**: All 14 recipes validated via `qa_objects.py --category handmade_p5w6` (`0 errors, 0 warnings`) and indexed in `public/assets/objects/index.json`.

### Pass-F Lived-In Street Life & Terrain Follow
- Rebuilt all 15 `z10` chunks (`public/world/part2/z10/chunks/c*.json`) with cliff-crest road drops and **517 Pass-F lived-in placements**:
  - `p3_ensemble`: 38
  - `p3_lamp`: 149 (warm readable night light pools)
  - `p3_tree`: 199
  - `p3_prop`: 131
- Placement delta: `22,807` baseline placements -> `10,565` Pass-3 placements (eliminating duplicate/buried/error placements while adding custom architectural heroes, kerbed roads, and street-life ensembles).

## 3. Verbatim QA Outputs

### `python3 tools/part2/qa_zones.py --zone z10`
```text
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0       161
G3 physical                      0         0
G4 roads                         0         7
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
10565 placements — PASS (0 errors), 170 warning(s)
```

### `python3 tools/objects/qa_objects.py --category handmade_p5w6`
```text
category           objects  errors  warnings
handmade_p5w6           14       0         0
------------------------------------------------------------------------------
14 recipes — PASS (0 errors), 0 warning(s)
```

### `python3 research/qa/part5-w6/grade_z10.py --zone z10`
```text
Zone z10: roads=1488 Bmid=0 Bany=1360 Ball=0 Fmid=1 Fany=1332 pivot>10cm=14
          roots=3949 rootB=13 rootF=32 unknownIds=0
  highest: {'chunk': 'c9_7', 'index': 21, 'id': 'roads.seg.2l_7m_5m_dashed', 'xyz': [-69.714, 197.339, -921.292], 'clearance': 0.1922}

Per-chunk breakdown:
chunk   roads  Bmid  Bany  Fmid  Fany  roots  rootB  rootF
c5_6       15     0    14     0    11    209      0      0
c5_7      341     0   320     0   315    503      0      3
c5_8      729     0   680     0   668    479      0      1
c6_6        0     0     0     0     0    190      0      1
c6_7       45     0    34     0    37    227      1      4
c6_8      269     0   229     0   217    547      3      6
c7_6        0     0     0     0     0    193      2      3
c7_7        0     0     0     0     0    190      0      5
c7_8        0     0     0     0     0    192      0      2
c8_6        0     0     0     0     0    192      0      2
c8_7        0     0     0     0     0    190      4      3
c8_8        0     0     0     0     0    195      2      1
c9_6       10     0    10     0    10    195      0      0
c9_7       36     0    36     1    36    228      0      1
c9_8       43     0    37     0    38    219      1      0
```

## 4. Front C — Native Vision Proof (`fleet/part5/w6/vision-ledger.jsonl`)

Every single ledger entry maps 1-to-1 to a real PNG on disk inspected with native vision (`0` missing files).

- **Total entries inspected**: **304** (gate: `>= 300`)
  - `after` PASS: **181** (gate: `>= 150`, **100.0%** pass rate)
  - `after` PASS by ToD: **day=64**, **golden=60** (gate: `>= 40`), **night=57** (gate: `>= 40`)
  - `iter2` PASS: **70**, `iter2` FAIL: **1**
  - `iter1` FAIL: **35** (chunk-load races, camera clips, steep crest framing honestly logged and moved to `research/qa/part5-w6/iter1_rejected/`)
  - `before` FAIL: **15**
  - `grade` PASS: **2**
- **Hard rubric items (3: Night readable, 4: Grounding, 5: Wall continuity, 12: Stranger test) in `after`**: **0 fails (100.0%)**

### 10 Before/After Pairs (`research/qa/part5-w6/pairs/`)
All 20 PNGs (`ba01_day_before.png`..`ba10_day_after.png`) are stored and verified in `research/qa/part5-w6/pairs/`.

## 5. Known Gaps & Honest Notes
- 161 `G2` coverage warnings remain in `qa_zones.py` for demolished/merged footprints documented in `public/world/part2/z10/dossier.md`, plus 7 minor `G4` road-gap warnings (`8.0–10.5 m` at chunk borders) and 2 `G6a` repetition warnings in `c5_8`.
- 1 road segment (`c9_7#21`) sits at `+19.2 cm` clearance (`Fmid=1`, `0.07%`, well under the `1%` threshold).
- Chunk-load timeout races and steep outer-fringe camera angles discovered during native vision inspection (`x04`, `x10`, `x11`, `cam22` golden/night, and early `cam18`/`cam21`/`cam27`/`cam42`/`cam43` runs) were honestly logged as `iter1` FAIL, moved to `research/qa/part5-w6/iter1_rejected/`, and excluded from the `after` PASS set.
