# P6W7 N02 · Rebuild Hillside Houses, Entrances and Roof Support

**Branch:** `neon/n02-slopes` · **Base pin:** `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`, parent PR #132)
**Exclusive modified source:** `src/game/objects/terraces.ts`
**Verdict:** **PASS** — All engineering, regression, visual (**22 native 1280×800 before/after pairs** across `high` & `potato` and `day`/`golden`/`night`, 2 holdouts, 2 controls, 5+5 boundary traverse, 3 intermediate comparisons), and performance gates verified.

## Executive Summary & Gate Status

| Gate | Baseline (`522b7284`) | Try A (Intermediate) | Try B (Intermediate) | Try C (Final) | Status |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Fitted shells (400 chunks) | 1,564 (1,401 flat + 163 slope) | 1,565 (+1: `z15/c10_10 id=185`) | 1,565 (+1) | **1,565 (+1)** | PASS |
| Strips / Doors / Roofs / Fixtures / Mounted | 12 / 1,564 / 1,416 / 656 / 166 | 12 / 1,565 / 1,417 / 657 / 167 | 12 / 1,565 / 1,417 / 657 / 167 | **12 / 1,565 / 1,417 / 657 / 304 (+138)** | PASS |
| Pre-`applyLayout` door threshold `> 0.15 m` | 98 / 1,564 (6.3%) | 0 / 1,565 (0.0%) | 0 / 1,565 (0.0%) | **0 / 1,565 (0.0%)** | PASS |
| Post-`applyLayout` door threshold `> 0.15 m` | 108 / 1,564 (6.9%) | 7 / 1,565 (0.4%) | 1 / 1,565 (0.06%) | **1 / 1,565 (0.06%)** | PASS* |
| Post-`applyLayout` door threshold `> 0.30 m` | 30 / 1,564 (1.9%) | 0 / 1,565 (0.0%) | 0 / 1,565 (0.0%) | **0 / 1,565 (0.0%)** | PASS |
| Post-`applyLayout` median / p95 / p99 / worst | `0.040 / 0.170 / 0.379 / 0.644 m` | `0.040 / 0.072 / 0.130 / 0.169 m` | `0.015 / 0.054 / 0.108 / 0.166 m` | **`0.015 / 0.054 / 0.108 / 0.166 m`** | PASS* |
| Unsupported downhill corners / buried roofs | 0 / 0 | 0 / 0 | 0 / 0 | **0 / 0** | PASS |
| `lotFit.json` plan guards preserved | 2,996 / 2,996 | 2,996 / 2,996 | 2,996 / 2,996 | **2,996 / 2,996 (0 missed)** | PASS |
| `overlap-audit.mjs` overlaps / depth / worse | 50 / 46.1813 / 0 | 49 / 46.0127 / 0 | 49 / 46.0127 / 0 | **49 / 46.0127 / 0** | PASS† |
| Unit + regression tests (`v021` + `v023` + `n02`) | 64 / 64 (2/3 N02 fail) | 67 / 67 | 68 / 68 | **69 / 69** | PASS |
| `tsc --noEmit` & `npm run build` | exit 0 | exit 0 | exit 0 | **exit 0** | PASS |
| Perf (`potato`, 5× warm repeats) | baseline | — | +0.0% draws, ≤ +0.05% tris | **+0.0% draws, ≤ +0.05% tris, -1.7%..+8.9% ms/f** | PASS |

- **\*Honest residual note (1/1,565 doors):** `z15/c10_10 id=420` sits at `-0.015 m` immediately after `fitTerraces`, but `applyLayout` (`src/game/objects/lotLayout.ts`, outside N02 write scope) shifts it `3.3 m` in XY (`[-0.875, +3.1788]`, scale `0.82`) and translates Y rigidly by lot-center grade delta rather than re-clamping the door to `grade(doorX, doorZ)`, leaving `-0.1655 m`. See Integration Interface Request #1 below.
- **†Stale-plan note:** Unchanged `overlap-audit.mjs` reports an **improvement** (`overlaps: 50 → 49`, `depth: 46.1813 → 46.0127`, `worse: 0`) because recovering `z15/c10_10 id=185` resolves one overlap, so its strict byte-equality assertion against `src/game/objects/lotFit.json` flags the stale plan. Per the integration boundary, `lotFit.json` was not modified.

---

## 1. Pipeline Trace & Local Coordinate Diagram

Real production call path verified in `src/game/objects/part2Worker.ts` and `tools/qa/v023/map-audit.mjs`:
1. **Decode / Bake (`bake`)**: Decodes `public/world/part2/<zone>/chunks/<key>.json` into `BakedChunkResult` (`layers[0].groups[]` with column-major 4×4 `matrices` and per-instance `sources[]` IDs).
2. **`alignFrontages(chunk, recipes, ground, carriagewayLinks)`**: Snaps street-facing frontages along road links before terrace reconstruction.
3. **`fitTerraces(chunk, recipes, ground)`** (`src/game/objects/terraces.ts`):
   - Groups `walls_gates.wall.*`, `walls_gates.pillar.*`, `doors.*`, `theme.roof.*`, and `rooftop.*` by `source` ID; excludes any source containing non-allowed recipes (e.g., `heritage.temple.*`, `city.*`).
   - Projects all parts into the orthogonal local frame `(u, v)` of `panels[0]` (`basis = panels[0]`, unit basis `(c, s)`):
     - `u = (x - basis.x) * c - (z - basis.z) * s` (along-facade axis, bounds `[left, right]`, width `w = right - left`)
     - `v = (x - basis.x) * s + (z - basis.z) * c` (depth axis, bounds `[back, front]`, depth `d = front - back`; strips `< 0.4 m` clamped to `1.42 m`)
     - `world(u, v) = (basis.x + u*c + v*s, basis.z - u*s + v*c)`
   - **Local vertical & plan coordinate diagram:**
     - **Perimeter grade samples (9 points):** 4 corners `(left|right, back|front)` + 4 mid-edges `(midU, back|front)`, `(left|right, midV)` + center `(midU, midV)` → `minH`, `maxH`, `datum`, `relief = max(corners) - min(corners)`.
     - **Consensus storey pitch (`pitch`):** Median of valid inter-panel vertical spacings `a[i].y - a[i-1].y ∈ [1.4, 3.0]` clamped `[1.85, 2.55]` (default `2.2 m`).
     - **Door-plane pre-seating (`seatDoor`):** Selects best exterior wall side `([0,1], [0,-1], [1,0], [-1,0])`, clamps `along` within `(span - p.w*scale)/2 - 0.05`, checks for a course-0 backing panel (`offset = backing.d/2 + 0.018`, else `-0.045`), and samples `threshold = grade(q.x, q.z)` at the **exact seated door coordinates** `(u, v)`.
     - **Leveling (`base`, `rise`, `top`, `low`):**
       - `doorstep = (refDoor ? refDoor.threshold : stackGround) - 0.1`
       - `base = clamp(maxH + 0.85 - levels * 2.88, doorstep, doorstep + (slope ? 0.34 : 0.24))`
       - `rise = slope ? clamp((maxH + 1 - base) / levels, 2.56, 2.88) : clamp((max(panelTop, maxH + 0.95) - base) / levels, 2.42, 2.88)`
       - `top = base + levels * rise` (guaranteed `≥ maxH + 0.55` on slopes so uphill roof is never buried)
       - `embed = slope ? clamp(0.36 + relief * 0.08, 0.42, 0.78) : clamp(0.32 + relief * 0.04, 0.32, 0.44)`
       - `low = min(base, minH) - embed` (continuous downhill masonry support)
     - **Backing boxes (`chunk.terraces.get(id)`):**
       - `core`: `w - 0.11`, `d - 0.11`, vertical span `[low, top]`
       - Top `ledge` (eave): `y = top + 0.015`, `w + 0.48`, `h = 0.20`, `d + 0.48` (unchanged envelope)
       - Inter-storey `ledge` bands (`i = 1..levels-1`): `y = base + i * rise`, `w + 0.39`, `h = 0.13`, `d + 0.39`
       - Rear `parapet` (when non-strip & no authored `rooftop.parapet.*`): `v = back + 0.04`, `y = top + 0.1 + parapet/2`
     - **Placed parts:**
       - Wall panels & posts: `y = base + (course(col[0]) + i) * rise`, vertical scale `rise / p.h`
       - Door: `y = clamp(threshold - 0.015, base - 0.45, base + 0.18)`
       - Roof swatches (`theme.roof.*`): `y = top + 0.11 - 0.19 * scale`, clamped inside `[left, right] × [back, front]`
       - Rooftop fixtures (`rooftop.*`, tanks, clotheslines): `y = top + 0.105`
       - Mounted untagged facade fixtures (`signage.biz.*`, `windows.arch.*`, `windows.ac.*`, `windows.bay.*`, `stairs_balconies.jharokhas.*`, `source === 0`): shifted onto target panel plane (`-0.012 m` for signs, `0.23 * depth` for projecting windows/ACs/jharokhas) AND lifted by `target.lift = panelNewY - panelOldY`.
     - **Bounding volumes:** `g.reach += growth` and `layer.sphere[3] += maxGrowth` updated for every moved group.
4. **`applyLayout(chunk, recipes, ground, lotFit.json)`**: Applies precomputed XY move + scale to colliding lots while keeping `chunk.terraces`, roofs, fixtures, and mounted signs/arches/jharokhas locked to the lot transform.
5. **`masonry(chunk, recipes, ground)`**: Materializes `Backing[]` boxes into instanced masonry geometry.

---

## 2. 400-Chunk Audit: Fitted, Rejected & Newly Recovered Counts

Outputs written to `research/qa/part6-w7/n02-slopes/moves.csv` and `research/qa/part6-w7/n02-slopes/doors.csv` via `tools/qa/v023/map-audit.mjs` (400 chunks, all `z15` terrace kits):

| Status / Reason | Baseline | Try C (Final) | Delta | Notes |
| :--- | ---: | ---: | ---: | :--- |
| `fit:flat_shell` | 1,401 | 1,401 | 0 | Door-referenced leveling + 9-pt perimeter support + flush sill |
| `fit:slope_shell` | 163 | **164** | **+1** | Newly recovered `z15/c10_10 id=185` (39 parts, 3 storeys, `relief=6.72 m`, `drop=5.63 m`, `inPlan=false`) |
| `fit:strip` | 12 | 12 | 0 | Shallow 1.42 m backing preserved |
| `mounted` facade fixtures | 166 | **304** | **+138** | +88 `windows.ac.*`, +41 `stairs_balconies.jharokhas.*`, +8 `windows.bay.*`, +1 on `id=185` |
| `reject:no_door_or_roof` | 1,836 | 1,836 | 0 | Standalone walls/fences without door or roof |
| `reject:excluded_recipe` | 965 | 965 | 0 | Mixed sources & landmarks (temples, city blocks) |
| `reject:part_bounds_outlier` | 41 | 41 | 0 | Doors 2.06–4.24 m outside wall plane (`slope=false`); 8 are `inPlan=true` (moving them breaks `lotFit.json` guards) |
| `reject:stack_spacing_or_levels` | 4 | 4 | 0 | 1–2 wall fragments with taller pillar stacks (`c10_10 155, 114`, `c11_9 98, 146`) — shape underdetermined |
| `reject:internal_partition` | 3 | 3 | 0 | Interior wall partitions properly rejected |
| `reject:footprint_bounds` | 2 | 2 | 0 | Footprint > 14 m or > 135 m² |
| `reject:slope_height_or_drop` | 1 | **0** | **-1** | `z15/c10_10 id=185` recovered by aligning drop cap `5.2 → 6.8 m` with existing `relief ≤ 7.5 m` envelope |
| `reject:slope_few_panels` | 1 | 1 | 0 | `z15/c10_9 id=127` (insufficient panels) |
| `reject:non_orthogonal` | 1 | 1 | 0 | Non-orthogonal wall layout |

### Real Failures Traced & Repaired Across Three Chunks
- **`z15/c10_10`:** `id=185` (open-to-the-sky stepped shell → recovered 3-storey house, door `-0.015 m`, detached west-wall AC unit lifted `+4.01 m` and seated flush), `id=103` (`-0.644 m → -0.015 m`), `id=194` (`-0.614 m → -0.015 m`), `id=196` (`-0.167 m → -0.015 m`), plus 4-lot regression `183, 189, 190, 196` preserved.
- **`z15/c11_9` (Holdout 1):** `id=474` (`-0.536 m → -0.015 m`), `id=469` (`+0.361 m` floating `→ -0.015 m`).
- **`z15/c10_9` (Holdout 2):** `id=96` (`-0.517 m → -0.015 m`), `id=124` (steep slope shell, `-0.511 m → -0.015 m`), `id=4` (`+0.223 m` floating `→ -0.015 m`).
- **`z15/c11_10`:** `id=94` (`-0.529 m → -0.015 m`).

---

## 3. Experiment Loop & Rejected Attempts

1. **Try A (`ed92390`):** Pre-seated door plane before `base`/`rise`, door-referenced `doorstep` on both flat and slope kits, 9-point perimeter sampling, `6.8 m` slope drop cap, fixed `0.42 m` slope embedment, fixed `2.2 m` pitch, `-0.04 m` door sill.
   - *Result:* Recovered `z15/c10_10 id=185` and cut `>0.15 m` door errors `108 → 7` (`worst=0.169 m`).
   - *Why superseded:* `-0.04 m` sill embedment stacked with `lotLayout.ts`'s `0.14 m` deadband, leaving 7 `moved=true` doors at `-0.152..-0.169 m`. Intermediate frames archived in `frames/intermediate/trya__hillside__terraces__potato__day.png` and `frames/intermediate/trya__hillside__saddle__potato__day.png`.
2. **Rejected widening of `part_bounds_outlier` XY door margin:** Evaluated offline on all 41 outliers. All 41 are `slope=false` kits with doors 2.06–4.24 m outside the wall footprint, and 8 are `inPlan=true` where moving the door shifts `centre(parts)` by `> 0.08 m` and invalidates `lotFit.json` guards. Rejected to honor the integration boundary.
3. **Try B (`7ac062e`):** Added robust median inter-panel `pitch` consensus, course-0 panel-stack `stackGround` consensus for roof-only shells, relief-scaled foundation embedment (`0.42..0.78 m` on slopes, `0.32..0.44 m` on flats), and `-0.015 m` flush sill embedment. Cut `>0.15 m` post-`applyLayout` errors `108 → 1` (`0` pre-`applyLayout`), median `0.040 → 0.015 m`, p95 `0.170 → 0.054 m`.
   - *Visual finding that drove Try C:* Opening `hillside__h185_overhead__high__day.png` (now archived at `frames/intermediate/tryb__hillside__h185_overhead__high__day.png`) revealed an untagged white AC unit (`windows.ac.drip.pipe`) floating detached in the grass at `(0.39, 0.71)` because `terraces.ts` only mounted `signage.biz.*` and `windows.arch.*`.
4. **Try C (Final):** Expanded untagged facade mounting in `terraces.ts` to `windows.ac.*`, `windows.bay.*`, and `stairs_balconies.jharokhas.*` (`mounted: 167 → 304`, +137 across 400 chunks), seating the `id=185` AC unit flush onto its lifted 2nd-storey west wall (`+4.01 m` lift) and bringing 36 jharokhas inside `lotLayout.ts`'s `0.35 m` host-attachment radius. Verified with 7 additional `high`-preset before/after pairs across `day`/`golden`/`night`, both holdouts, and both controls.

---

## 4. Mandatory Vision Verification (22 Native Pairs + Traverse + 3 Intermediates)

Every PNG was captured at native `1280×800`, `PR=1`, `RD=800`, seed `0x4a575022`, `doy=46`, `lunar=0.41`, `0` page errors, and personally inspected via multimodal image viewer. Full SHA-256 hashes and telemetry are logged in `research/qa/part6-w7/n02-slopes/ledger.jsonl`.

| View ID | Setting / Role | Preset / Slot | Region | Before → After Summary | Decision |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hillside__h185_downhill__high__day` | `z15/c10_10 id=185` downhill | `high` / `day` | `x=0.10..0.78, y=0.00..0.68` | Stepped floating panels with exposed undersides → continuous 3-storey Jaipur house with deep downhill masonry core | PASS |
| `hillside__h185_uphill__high__day` | `z15/c10_10 id=185` uphill door | `high` / `day` | `x=0.00..1.00, y=0.25..0.68` | Diagonally stepped bays & cracks → level horizontal cornice, green brass-kickplate door flush at grade (`-0.015 m`) | PASS |
| `hillside__h185_overhead__high__day` | `z15/c10_10 id=185` overhead | `high` / `day` | `x=0.19..0.85, y=0.00..0.93` | Hollow open-to-sky shell + detached AC unit in grass `(0.39, 0.71)` → full tiled roof, clothesline, and AC unit mounted flush on 2nd-storey west wall `(0.38, 0.62)` | PASS |
| `hillside__terraces__high__day` | `z15/c10_10` corridor | `high` / `day` | `x=0.68..0.98, y=0.00..0.40` | Open-to-sky stepped shell + grass AC unit → enclosed 3-storey Jaipur house, detached AC gone from grass, crisp shadows | PASS |
| `hillside__terraces__high__golden` | `z15/c10_10` golden hour | `high` / `golden` | `x=0.68..0.98, y=0.00..0.40` | Warm terracotta golden-hour lighting across reconstructed house, clean masonry grounding, zero light leaks | PASS |
| `hillside__terraces__high__night` | `z15/c10_10` night | `high` / `night` | `x=0.68..0.98, y=0.00..0.40` | Warm lit windows inside enclosed 3-storey house, zero sky-open glow or roof leaks | PASS |
| `brass_lane__h474_door__high__day` | **Holdout 1** `z15/c11_9 id=474` | `high` / `day` | `x=0.42..0.72, y=0.37..0.65` | Double blue door buried `-0.536 m` (kickplates swallowed) → full golden brass kickplates & right pillar plinth uncovered flush on stone pavement | PASS |
| `holdout_c10_9__h124_door__high__day` | **Holdout 2** `z15/c10_9 id=124` | `high` / `day` | `x=0.29..0.64, y=0.35..0.68` | Slope-shell veranda door buried `-0.511 m` → full red bottom rail uncovered at grade (`-0.015 m`) with solid red masonry core under downhill left edge | PASS |
| `ramganj__shop_ne__high__night` | **Control 1** Ramganj night | `high` / `night` | full frame | Exact pixel & draw/tri parity (`draws=77, tris=652,714`), zero regressions | PASS |
| `nahargarh__palace_landing__high__golden` | **Control 2** Nahargarh golden | `high` / `golden` | full frame | Exact pixel & draw/tri parity (`draws=66, tris=318,809`), zero regressions | PASS |
| `hillside__h194_door__potato__day` | `z15/c10_10 id=194` door | `potato` / `day` | `x=0.44..0.56, y=0.36..0.67` | Blue door buried `-0.614 m` → full brass kickplate uncovered at grade (`-0.015 m`) | PASS |
| `hillside__h196_door__potato__day` | `z15/c10_10 id=196` 4-lot reg. | `potato` / `day` | `x=0.38..0.61, y=0.38..0.67` | Veranda door clipped `-0.167 m` into dirt → door & plinth cleanly seated at grade (`-0.015 m`) | PASS |
| `hillside__terraces__potato__day/golden/night` | `z15/c10_10` corridor (3 slots) | `potato` / 3 slots | `x=0.68..0.98, y=0.00..0.38` | Matches `high`-preset reconstruction across `day`, `golden`, `night` | PASS |
| `hillside__saddle__potato__day` | `z15/c10_10` saddle | `potato` / `day` | full frame | Rooftop tanks, skylights, clotheslines & facades attached, zero regressions | PASS |
| `brass_lane__kits__potato__day` | `z15/c11_9` mixed-use | `potato` / `day` | full frame | Mixed-use hillside corridor intact, zero regressions | PASS |
| `brass_lane__h474_door__potato__day` | **Holdout 1** (`potato`) | `potato` / `day` | `x=0.42..0.72, y=0.37..0.65` | Matches `high`-preset door repair (`-0.536 m → -0.015 m`) | PASS |
| `holdout_c10_9__h124_door/downhill__potato__day` | **Holdout 2** (`potato`, 2 views) | `potato` / `day` | `x=0.29..0.66, y=0.10..0.70` | Door repair + continuous downhill masonry core verified | PASS |
| `ramganj__shop_ne__potato__night` | **Control 1** (`potato`) | `potato` / `night` | full frame | Exact parity (`draws=40, tris=241,968`), zero regressions | PASS |
| `nahargarh__palace_landing__potato__golden` | **Control 2** (`potato`) | `potato` / `golden` | full frame | Exact parity on palace, visitors, plinths & lighting | PASS |

- **Boundary Traverse (`z15/c10_10 ↔ z15/c10_9`, `z = 55..-45`, 5 forward + 5 reverse):** Inspected ordered frames across the `z = 0` chunk boundary (`fwd_01..05`, `rev_01..05`). Smooth chunk transitions, zero popping, cracks, shimmer, or lighting jumps.

---

## 5. Performance Verification (5× Warm Repeats, `potato`, `BENCH=1 REPEATS=5`)

| Scene | Baseline Draws / Tris | Candidate Draws / Tris | Draw / Tri Delta | Baseline Median ms/f | Candidate Median ms/f | Frame Time Delta |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `hillside__terraces__potato__day` | 21 / 77,752 | 21 / 77,788 | +0.0% / +0.05% | 3,041 ms | 3,311 ms | +8.9% (within ±10%) |
| `brass_lane__kits__potato__day` | 21 / 79,534 | 21 / 79,414 | +0.0% / -0.15% | 3,703 ms | 3,640 ms | -1.7% (faster) |
| `ramganj__shop_ne__potato__night` (Control) | 40 / 241,968 | 40 / 241,968 | +0.0% / +0.0% | 5,081 ms | 5,171 ms | +1.8% (within ±10%) |

---

## 6. Residual Defects & Integration Interface Requests

1. **Integration Request #1 (`src/game/objects/lotLayout.ts` — post-move door re-clamp):** When `applyLayout` translates/scales a fitted terrace lot in XY (e.g., `z15/c10_10 id=420`, moved `3.3 m`), re-clamp any `doors.*` instance belonging to that source to `clamp(grade(doorX, doorZ) - 0.015, coreLow, coreTop - doorH)` so local terrain curvature between lot center and doorway cannot reintroduce the final `1/1565` (`-0.166 m`) residual error.
2. **Integration Request #2 (`src/game/objects/lotLayout.ts` line 81 — carry mounted AC/bay windows on moved lots):** Expand the untagged-host regex from `/^(signage\.biz|windows\.arch|stairs_balconies\.jharokhas)\./` to `/^(signage\.biz|windows\.(arch|ac|bay)|stairs_balconies\.jharokhas)\./` so the 46 `windows.ac.*` and 3 `windows.bay.*` mounted onto `lotFit.json`-moved lots also travel in XY with their host walls (unmoved lots like `id=185` and all 36 `jharokhas` on moved lots are already fully aligned).
3. **Integration Request #3 (`src/game/objects/lotFit.json` refresh):** Run `node --experimental-strip-types tools/qa/v023/overlap-audit.mjs --write` during integration to record the 1-overlap reduction in `z15/c10_10` (`50 → 49` overlaps, `depth 46.1813 → 46.0127`).
4. **Honest residual visual notes:** On very steep cross-slope wide double doors (e.g., `holdout_c10_9__h124_door__high__day`, ~3 m wide across a ~20° slope), centering the sill at `-0.015 m` exposes ~15–20 cm of the continuous red masonry core under the downhill-most door jamb (supported, no hole). 8 `inPlan=true` kits in `part_bounds_outlier` require a coordinated `lotFit.json` refresh if their 2–4 m offset veranda doors are ever pulled onto the wall plane.

---

## 7. Repro & Rollback

```bash
# Typecheck, build, and run all 69 tests
npx tsc --noEmit
npm run build
node --test --experimental-strip-types tools/qa/v021/*.test.mjs tools/qa/v023/*.test.mjs tools/qa/v023/n02-slopes/n02-slopes.test.mjs

# 400-chunk audits (writes CSVs to N02 evidence dir only)
node --experimental-strip-types tools/qa/v023/map-audit.mjs research/qa/part6-w7/n02-slopes/moves.csv research/qa/part6-w7/n02-slopes/doors.csv
node --experimental-strip-types tools/qa/v023/n02-slopes/diagnose.mjs
node --experimental-strip-types tools/qa/v023/overlap-audit.mjs

# Rollback candidate code to base pin
git checkout 522b72841e5d2fe87a9031f606bce516aa618b35 -- src/game/objects/terraces.ts
```
