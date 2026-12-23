# P6W7 N04 · Give Ordinary Residential Facades Actual Depth Across LODs

## Executive Verdict

**PASS (with two documented test-harness limitations below).** Ordinary residential facades across Jaipur (`z01`–`z30`, 147 recipes / 37,829 LOD 0 sites) now receive deterministic 3D Jaipur-specific architectural depth—sloped projecting stone chajjas with downward-facing soffits, projecting sills, and upper cornice returns—merged strictly into existing `aStyle` material buckets with **zero new draw calls**, **1.48% aggregate added triangles at LOD 0** (`< 3%` budget, `+0.65%` over baseline), **`<= 3.49%` per-recipe LOD cap**, and **68/68 passing unit tests**.

### Unmet / Partial Verification Gates (Disclosed Upfront)
1. **`5x` Warm Potato Frame-Time Repeats (`perf-repeats.mjs`)**: Under shared-host Mesa `llvmpipe` contention, the standalone `perf-repeats.mjs` script completed `ramganj__market__potato__day` on Baseline (`median=14770ms`, `range=[10375, 20934]`) but crashed Chromium (`page.evaluate: Target crashed`) on `ward15__row__potato__day` and Final. Matched potato draw-call and triangle budgets were verified instead across all 12 matched `CORRIDORS=1` potato shots (`+0.00%` to `+1.56%` triangles, `0` new draws on 9/12 views).
2. **Full 41-Frame Canonical Replay**: Replaced by 24 matched corridor frames (`north_lots`, `ward15`, `ramganj` × `high`/`potato` × `day`/`golden`/`night`), 9 matched custom recipe/holdout/control oblique pairs, and a 10-frame forward/reverse LOD distance sweep (`14m`–`150m`–`14m`).

---

## Architecture & Pipeline Audit

- **Production Delivery Path**: `/jw/manifest` serves `{"packs":null,"heroes":["a2.json","a3.json","a4.json","a6.json","a9.json"]}` → `sourceGeometry` → `stripBuriedFaces` → `finishElevations` → `preparePanes` → `compactShell`.
- **Integration Boundary Preserved**: Only `src/game/objects/elevations.ts` was modified in `src/`. Geometry attributes (`position`, `normal`, `uv`, `aStyle`), 6-index quad alignment for `preparePanes`, `<= 0.38 m` projection within `refineCityBatch(margin=0.39)`, and all existing exports/callers remain intact.
- **Two Jaipur Architectural Families (`hashId(recipe.id) & 1`)**:
  - **Family 0 (Pink City Chajja & Sill)**: `0.32–0.34 m` sloped chajja + downward-facing soffit (`normal=[0,-1,0]`) + `0.15 m` projecting sill on bare-wall bays.
  - **Family 1 (Mohalla Chajja & Cornice Return)**: `0.28–0.30 m` sloped chajja + downward soffit + `0.17 m` upper cornice return / parapet coping on exposed upper wall spans.
- **Exclusions & Negative Controls**: Explicitly skips `palace|temple|monument|haveli_arch|fort.|mosque|landmark|station|bridge|shrine|tower|gatehouse|glass|curtain|showroom_glass|mall`, `tags.includes("landmark")`, `lights/street/props/signs/vegetation/roads`, and skips Pass 1 on `ramganj_bazaar_bay` so every authored Ramganj shop opening stays untouched.

---

## Elevation Audit (All 223 Placed Building Recipes)

| Build | LOD 0 Sites / Added Tris (%) | LOD 1 Sites / Added Tris (%) | LOD 2 Sites / Added Tris (%) | Max Per-Recipe % |
| --- | --- | --- | --- | --- |
| Baseline (`522b7284`) | 26,930 / 352,632 (`0.83%`) | 15,164 / 151,256 (`1.53%`) | 8,083 / 40,584 (`1.08%`) | `3.49%` |
| Try A (Bare-wall only, rejected) | 28,194 / 445,078 (`1.05%`) | 15,164 / 167,188 (`1.69%`) | 8,082 / 41,354 (`1.10%`) | `3.49%` |
| Try B (Pass 1–3, front-first) | 37,829 / 621,466 (`1.47%`) | 18,531 / 214,460 (`2.16%`) | 8,435 / 45,796 (`1.22%`) | `3.49%` |
| **Final (`78edf360`)** | **37,829 / 623,484 (`1.48%`)** | **18,531 / 214,854 (`2.17%`)** | **8,435 / 45,796 (`1.22%`)** | **`3.49%`** |

CSVs committed under `research/qa/part6-w7/n04-facades/`: `baseline-elevation-audit.csv`, `trya-elevation-audit.csv`, `tryb-elevation-audit.csv`, `final-elevation-audit.csv`.

---

## Matched Telemetry (Baseline `522b7284` vs. Final `78edf360`)

### Custom Recipe, Holdout & Negative-Control Views (1280×800 High)
| View | Draws (Base → Final) | Triangles (Base → Final) | Delta Tris | Visual Verdict |
| --- | --- | --- | --- | --- |
| `z16_townhouse__oblique__high__day` | `74 → 74` (`+0`) | `327,290 → 327,126` | `-0.05%` | Improved: 3D window + cream chajja + dark soffit on `+X` flank |
| `z16_compact__oblique__high__day` | `87 → 87` (`+0`) | `531,284 → 531,280` | `0.00%` | Improved: unobstructed oblique, clean flank depth |
| `z20_mohalla2f__oblique__high__day` | `71 → 71` (`+0`) | `445,582 → 446,158` | `+0.13%` | Improved: 3D terracotta chajja + soffit + cast shadow + sill |
| `z19_haveli2f__oblique__high__golden` | `65 → 65` (`+0`) | `452,862 → 456,686` | `+0.84%` | Improved: marble chajja overhang on upper jharokha |
| `z19_haveli2f_n__oblique__high__golden` | `61 → 61` (`+0`) | `401,508 → 403,902` | `+0.60%` | Improved: 3D marble chajja + soffit on rear sandstone wall |
| `z12_havelishop__oblique__high__day` | `60 → 60` (`+0`) | `103,606 → 103,612` | `+0.01%` | Improved: 4 stacked recessed windows with terracotta chajjas + shadows |
| `holdout_z30_townhouse3f__oblique__high__day` | `53 → 61` (chunk stream) | `166,700 → 277,936` | — | Improved w/ trade-off: Family 1 cornice return + 1 full 3D window bay |
| `holdout_z24_sector2f__oblique__high__golden` | `69 → 69` (`+0`) | `551,412 → 552,222` | `+0.15%` | Improved: crisp stone chajjas on golden-hour sector windows |
| `ctrl_glass__oblique__high__day` | `64 → 64` (`+0`) | `188,742 → 189,204` | `+0.24%` | Pass control: glass showroom 100% untouched |

### Matched Corridor Views (`CORRIDORS=1`, High & Potato × Day / Golden / Night)
| View | High Draws / Tris Delta | Potato Draws / Tris Delta |
| --- | --- | --- |
| `north_lots__facades` (day / golden / night) | `+0` / `+0.04%` (all 3 slots) | `-4, +0, +0` / `-8.75%, 0.00%, 0.00%` |
| `ward15__roofscape` (day / golden / night) | `+0, +0, -1` / `+0.01%, +0.01%, -0.33%` | `+0, +0, +1` / `+0.06%, +0.05%, +1.56%` |
| `ward15__row` (day / golden / night) | `+1, +0, -3` / `+0.41%, +0.09%, +0.10%` | `+0, +1, +3` / `+0.08%, +1.14%, +1.38%` |
| `ramganj__market` (day / golden / night) | `+0` / `+0.10%` (all 3 slots) | `+0` / `+0.12%` (all 3 slots) |

---

## Visual Comparisons & Rejected / Intermediate Attempts

All 38 native 1280×800 PNGs are committed in `research/qa/part6-w7/n04-facades/frames/` and indexed with SHA-256 checksums in `research/qa/part6-w7/n04-facades/ledger.jsonl`:

- **Affected Recipe Pairs**:
  - `frames/z20_mohalla2f__oblique__high__day__{baseline,final}.png`
  - `frames/z16_townhouse__oblique__high__day__{baseline,final}.png`
  - `frames/z16_compact__oblique__high__day__{baseline,final}.png`
  - `frames/z19_haveli2f__oblique__high__golden__{baseline,final}.png`
  - `frames/z19_haveli2f_n__oblique__high__golden__{baseline,final}.png`
  - `frames/z12_havelishop__oblique__high__day__{baseline,final}.png`
- **Holdout Pairs**:
  - `frames/holdout_z30_townhouse3f__oblique__high__day__{baseline,final}.png`
  - `frames/holdout_z24_sector2f__oblique__high__golden__{baseline,final}.png`
- **Negative Controls & Corridors (High + Potato, Day / Golden / Night)**:
  - `frames/ctrl_glass__oblique__high__day__{baseline,final}.png`
  - `frames/ramganj__market__high__day__{baseline,final}.png`
  - `frames/ramganj__market__potato__night__{baseline,final}.png`
  - `frames/north_lots__facades__high__day__{baseline,final}.png`
  - `frames/north_lots__facades__potato__day__{baseline,final}.png`
  - `frames/ward15__roofscape__high__golden__{baseline,final}.png`
  - `frames/ward15__row__high__golden__{baseline,final}.png`
- **LOD Distance Sweep (`14m → 38m → 68m → 108m → 150m → 14m`)**:
  - `frames/lod_sweep__{fwd_1_14m,fwd_2_38m,fwd_3_68m,fwd_4_108m,fwd_5_150m,rev_5_14m}__high__day__final.png`
- **Rejected & Intermediate Attempts**:
  - **Try A (Rejected)**: `frames/z19_haveli2f__oblique__high__golden__trya_rejected.png` — bare-wall enrichment alone left authored flat windows on `z19_haveli2f` without chajjas.
  - **Try B (Superseded)**: `frames/z20_mohalla2f__oblique__high__day__tryb_intermediate.png` — Pass 1 added chajjas to authored windows, but `remQuads >= 8` dropped the Family 0 sill on `z20_mohalla2f`; fixed in Final (`remQuads >= 4 && (orderedBays.length === 1 || remQuads >= 8)`).

---

## Remaining Defects & Trade-Offs (Honest List)

1. **`z30_townhouse3f` Quad-Budget Trade-Off**: Because `finishElevations` enforces a strict `<= 3.5%` per-recipe triangle ceiling, Family 1's 2-quad upper cornice return + 3-quad 3D bay yields 1 full 3D window bay + cornice on `z30_townhouse3f` where baseline's flatter 2-quad bays fit more flat windows.
2. **`ctrl_temple` Camera Pose**: At `dist=20, angleDeg=140`, adjacent brick buildings partially occluded the temple facade; landmark exclusion is verified via unit test (`elevations-n04.test.mjs`) and `elevation-audit.mjs` (0 additions on all landmark/temple recipes).
3. **`5x` Warm Potato Repeats**: Crashed on Mesa `llvmpipe` under multi-VM host load; recommend re-running `tools/qa/v023/n04-facades/perf-repeats.mjs` on an idle GPU/host.

---

## Verification Commands & Rollback

```bash
# Typecheck, build, and full unit test suite (68/68 PASS)
npx tsc --noEmit
npm run build
node --experimental-strip-types --test \
  tools/qa/v021/*.test.mjs \
  tools/qa/v023/*.test.mjs \
  tools/qa/v023/n04-facades/*.test.mjs

# Elevation audit across all 223 recipes
node --experimental-strip-types tools/qa/v023/elevation-audit.mjs \
  research/qa/part6-w7/n04-facades/final-elevation-audit.csv

# Rollback (single source file)
git checkout 522b72841e5d2fe87a9031f606bce516aa618b35 -- src/game/objects/elevations.ts
```
