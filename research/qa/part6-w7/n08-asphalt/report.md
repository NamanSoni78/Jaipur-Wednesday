# P6W7 N08 · Give asphalt realistic dry sheen, aggregate and wheel wear

**BLOCKED — VISION UNVERIFIED (live 3D Chromium capture)** — Do not merge or mark ready for parity until live 3D corridor shots (`tonk_road`, `west_highway`, `ramganj`) and canonical replay are captured on an unblocked Chromium/Playwright runner. On this VM, `/usr/bin/chromium` enforces a managed policy returning `net::ERR_BLOCKED_BY_ADMINISTRATOR` for `http://127.0.0.1:3155` and `http://localhost:3155`, and downloading Playwright's unmanaged browser is denied by VM policy.

All code, shader-contract, determinism, seam-continuity, mip-retention, repeat-correlation, TypeScript, Next.js build, regression tests, **2D texture/BRDF diagnostics**, and **7 deterministic 1280×800 offline perspective PBR corridor splits** executing the exact `roadGrid.ts` + `roadWear.ts` shader math are complete and visually inspected.

## Summary of Changes

Exclusive write scope honored strictly:
- `src/game/objects/roadWear.ts` (only production file modified)
- `tools/qa/v023/n08-asphalt/` (`asphalt.test.mjs`, `analyze_wear.py`, `make_charts.py`, `render_3d_sim.py`)
- `research/qa/part6-w7/n08-asphalt/` (`progress.md`, `ledger.jsonl`, `report.md`, 12 evidence PNGs)

### Call-Site Audit
Confirmed all call sites share exact world-space UV coordinates (`world/12.` and rotated `mat2(.8,.6,-.6,.8)*p/3.7`):
- `src/engine/terrain.ts:70` — creates `readonly aggregate = roadWear();` once per terrain lifecycle (`1,048,576 B`, `512×512` RGBA, `RepeatWrapping`, trilinear mipmaps).
- `src/engine/terrainMaterial.ts:113-116, 186` — samples `uRoadWear`, calls `asphaltAt(uRain, 0., ...)` and `asphaltRoughness(uRain, 0., roadSample.g)`.
- `src/game/objects/roadGrid.ts:140-155` — samples `uRoadWear`, computes lane-relative `trackPolish`, calls `asphaltAt(uRoadWet, trackPolish, detail, wear, fleck)`.
- `src/game/objects/part2Atlas.ts:225, 310, 410` — binds `uRoadWear` and calls `asphaltRoughness(uRoadWet, trackPolish, roadVariation)` where `roadVariation = wear.g`.

Zero changes to shader function signatures, uniforms, texture channels, UV expectations, road geometry, lighting, tone mapping, or draw/triangle counts. Zero new per-frame allocations, zero extra texture fetches, zero fragment loops.

## Experiment Comparison (3 Iterative Cycles)

| Metric | Baseline (`522b7284`) | Try A (Rejected) | Try B (Superseded) | Final Try C (`neon/n08-asphalt`) |
|---|---:|---:|---:|---:|
| Generation time (512×512 RGBA) | `141.8 ms` | `215.8 ms` (+52%) | `125.4 ms` (-12%) | **`71.0 ms` warm median** (min `54.9 ms`) |
| Memory footprint | `1,048,576 B` | `1,048,576 B` | `1,048,576 B` | `1,048,576 B` (unchanged) |
| `R` aggregate mip-4 std retention | `6.2%` | `50.8%` (coupled) | `19.2%` | **`25.0%` (4.0× baseline, decorrelated)** |
| `G` max quarter-tile repeat corr | `0.178` | `0.446` | `0.445` | **`0.136` (lowest macro-tiling)** |
| `G` binder seam ratio (X / Y) | `1.079 / 0.949` | `0.239 / 0.230` | `0.220 / 0.255` | **`0.273 / 0.235`** |
| `B` crack seam ratio (X / Y) | `5.868 / 0.000` | `0.784 / 0.000` | `0.000 / 0.131` | **`0.432 / 0.000`** |
| `A` patch seam ratio (X / Y) | `0.000 / 0.826` | `1.057 / 0.000` | `0.000 / 0.671` | **`0.000 / 0.322`** |
| `A` patch shape | 4 overlapping boxes | 4 rounded blobs | 4 $L^4$ blobs | **3 multi-lobe cold-patches + 1 trench** |
| Dry untracked / rut roughness | `0.61` / `0.405` | `0.84` / `0.61` | `0.86` / `0.59` | **`0.80` / `0.55` (`[0.14, 0.94]`)** |
| Wet control roughness (`wet=1`) | `0.165–0.255` | `0.15–0.24` | `0.15–0.23` | **`0.14–0.22`** |
| Distance anti-aliasing on `fleck` | None | None | None | **`mix(.26,.58,detail)*fleck`** |

### Offline 1280×800 Perspective PBR Corridor Verifier (Exact `roadGrid.ts` + `roadWear.ts` Math)

| Scenario | Base Mean / p90 | Final Mean / p90 | Base Clip% → Final Clip% | Base Paint Contrast → Final |
|---|---:|---:|---:|---:|
| Urban 2-Lane · Dry Day | `124.5 / 141.7` | `121.8 / 137.2` | `0.0% → 0.0%` | `1.62 → 1.64` |
| Urban 2-Lane · Golden Grazing | `108.4 / 179.7` | `95.9 / 138.5` | **`0.336% → 0.0%`** | `1.39 → 1.55` |
| Urban 2-Lane · Night Lamps | `65.8 / 94.9` | `53.5 / 74.2` | `0.0% → 0.0%` | **`1.74 → 2.09`** |
| Highway 4-Lane · Dry Day | `127.0 / 147.0` | `123.4 / 139.9` | `0.0% → 0.0%` | `1.60 → 1.65` |
| Highway 4-Lane · Golden Grazing | `106.1 / 170.8` | `95.1 / 133.6` | **`0.262% → 0.0%`** | **`1.72 → 1.93`** |
| Highway 4-Lane · Night Lamps | `57.6 / 76.0` | `47.5 / 60.9` | `0.0% → 0.0%` | **`1.95 → 2.40`** |
| Highway 4-Lane · **WET CONTROL** | `98.7 / 154.8` | `97.1 / 144.7` | `2.49% → 2.17%` | `1.80 → 1.84` |

## Evidence (2D + Offline PBR Verified; Live 3D Chromium Blocked)

- 2D diagnostics: [Baseline](research/qa/part6-w7/n08-asphalt/baseline_channels.png) · [Try A (Rejected)](research/qa/part6-w7/n08-asphalt/try_a_channels.png) · [Try B (Superseded)](research/qa/part6-w7/n08-asphalt/try_b_channels.png) · [Try C (Final)](research/qa/part6-w7/n08-asphalt/try_c_channels.png) · [2×2 Seam Compare](research/qa/part6-w7/n08-asphalt/compare_before_after_2x2.png) · [BRDF & Albedo Chart](research/qa/part6-w7/n08-asphalt/brdf_calibration_chart.png)
- 1280×800 offline PBR splits: [Urban Day](research/qa/part6-w7/n08-asphalt/sim_urban_day_split.png) · [Urban Golden](research/qa/part6-w7/n08-asphalt/sim_urban_golden_split.png) · [Urban Night](research/qa/part6-w7/n08-asphalt/sim_urban_night_split.png) · [Highway Day](research/qa/part6-w7/n08-asphalt/sim_highway_day_split.png) · [Highway Golden](research/qa/part6-w7/n08-asphalt/sim_highway_golden_split.png) · [Highway Night](research/qa/part6-w7/n08-asphalt/sim_highway_night_split.png) · [Highway Wet Control](research/qa/part6-w7/n08-asphalt/sim_highway_wet_control_split.png)
- Logs: [Progress](research/qa/part6-w7/n08-asphalt/progress.md) · [Ledger](research/qa/part6-w7/n08-asphalt/ledger.jsonl)

## Verification Gates

```text
npx tsc --noEmit                                                    exit 0
npx next build --webpack                                            exit 0
node --experimental-strip-types --test tools/qa/v021/*.test.mjs     15/15 PASS
node --experimental-strip-types --test tools/qa/v023/*.test.mjs     49/49 PASS
node --experimental-strip-types --test tools/qa/v023/n08-asphalt/*.test.mjs   4/4 PASS
```

## Residual Defects & Rollback

1. **Unverified live 3D city frames**: Run the stock `capture_08` matrix (`tonk_road`, `west_highway`, `ramganj` on `high` and `potato`, plus canonical replay) on an unblocked Chromium runner before clearing the `BLOCKED — VISION UNVERIFIED` label.
2. **Optional future interface enhancement**: `asphaltRoughness(wet, polish, binder)` currently encodes patch/crack smoothness via `G` (`binder`). If a future multi-file PR wants decoupled patch roughness, pass `wear.a` as an optional 4th argument.
3. **Rollback**: Revert commits on `src/game/objects/roadWear.ts` to restore `522b7284`.
