# P6W7 N08 · Give asphalt realistic dry sheen, aggregate and wheel wear

**BLOCKED — VISION UNVERIFIED (live 3D Chromium capture)** — Do not merge or mark ready for parity until live 3D corridor shots (`tonk_road`, `west_highway`, `ramganj`) and canonical replay are captured on an unblocked Chromium/Playwright runner. On this VM, `/usr/bin/chromium` enforces a managed policy returning `net::ERR_BLOCKED_BY_ADMINISTRATOR` for `http://127.0.0.1:3155` and `http://localhost:3155`, and downloading Playwright's unmanaged browser is denied by VM policy.

All code, shader-contract, determinism, seam-continuity, mip-retention, TypeScript, Next.js build, regression tests, and **directly inspected 2D texture/BRDF/seam PNGs** are complete and verified.

## Summary of Changes

Exclusive write scope honored strictly:
- `src/game/objects/roadWear.ts` (only production file modified)
- `tools/qa/v023/n08-asphalt/` (`asphalt.test.mjs`, `analyze_wear.py`, `make_charts.py`)
- `research/qa/part6-w7/n08-asphalt/` (`progress.md`, `ledger.jsonl`, `report.md`, 4 evidence PNGs)

### Call-Site Audit
Confirmed all call sites share exact world-space UV coordinates (`world/12.` and rotated `mat2(.8,.6,-.6,.8)*p/3.7`):
- `src/engine/terrain.ts:70` — creates `readonly aggregate = roadWear();` once per terrain lifecycle (1 MB `512×512` RGBA, `NoColorSpace`, `RepeatWrapping`, trilinear mipmaps).
- `src/engine/terrainMaterial.ts:113-116, 186` — samples `uRoadWear`, calls `asphaltAt(uRain, 0., ...)` and `asphaltRoughness(uRain, 0., roadSample.g)`.
- `src/game/objects/roadGrid.ts:140-155` — samples `uRoadWear`, computes lane-relative `trackPolish`, calls `asphaltAt(uRoadWet, trackPolish, detail, wear, fleck)`.
- `src/game/objects/part2Atlas.ts:225, 310, 410` — binds `uRoadWear` and calls `asphaltRoughness(uRoadWet, trackPolish, roadVariation)` where `roadVariation = wear.g`.

No changes to shader function signatures, uniforms, texture channels, UV expectations, road geometry, lighting, tone mapping, or draw/triangle counts. Zero new per-frame allocations, zero extra texture fetches, zero fragment loops.

## Experiment Comparison

| Metric | Baseline (`522b7284`) | Try A (Rejected) | Final Try B (`neon/n08-asphalt`) |
|---|---:|---:|---:|
| Generation time (512×512 RGBA) | `141.8 ms` | `215.8 ms` (+52.2%) | **`125.4 ms` (-11.6%)** |
| Memory footprint | `1,048,576 B` | `1,048,576 B` | `1,048,576 B` (unchanged) |
| `R` aggregate mip-4 std retention | `6.2%` (white noise collapse) | `50.8%` (correlated w/ G clouds) | **`19.2%` (3.1× baseline, decorrelated)** |
| `G` binder seam ratio (X / Y) | `1.079 / 0.949` | `0.239 / 0.230` | **`0.220 / 0.255`** |
| `B` crack seam ratio (X / Y) | `5.868 / 0.000` | `0.784 / 0.000` | **`0.000 / 0.131`** |
| `A` patch seam ratio (X / Y) | `0.000 / 0.826` | `1.057 / 0.000` | **`0.000 / 0.671`** |
| `A` patch shape | 4 sharp overlapping rectangles | 4 organic rounded blobs | **4 non-overlapping rotated irregular blobs** |
| Dry untracked roughness | `0.61` (too glossy) | `0.84` | **`0.86`** |
| Dry wheel-rut roughness | `0.405` (plastic/wet look) | `0.61` | **`0.59` (subtle grazing sheen)** |
| Wet control roughness (`wet=1`) | `0.165–0.255` | `0.15–0.24` | **`0.15–0.23`** |
| Base dry albedo (linear) | `(0.061, 0.065, 0.072)` (cool) | `(0.074, 0.073, 0.075)` | **`(0.074, 0.073, 0.075)` (warm-neutral)** |

**Why Try A was rejected**: `R` mixed in the broad 128-px `field` already carried by `G` (double-counting low-frequency blotching), and 14k `Math.sqrt` chip stamps regressed texture generation time by +52%. Try B uses micro octaves (`<= 16 px`) + squared-distance quadratic falloff stamps, improving both decorrelation and generation speed (`125.4 ms`), while subtly encoding poured-crack & bitumen-patch smoothness cues directly into `G` so `asphaltRoughness()` gives repairs/sealant realistic grazing-angle contrast with **zero extra shader cost**.

## Evidence (2D Verified, Live 3D Blocked)

- [Baseline channels & preview](research/qa/part6-w7/n08-asphalt/baseline_channels.png)
- [Try A rejected channels & preview](research/qa/part6-w7/n08-asphalt/try_a_channels.png)
- [Try B final channels & preview](research/qa/part6-w7/n08-asphalt/try_b_channels.png)
- [Before/After 2×2 seam-centered comparison](research/qa/part6-w7/n08-asphalt/compare_before_after_2x2.png)
- [BRDF grazing sheen & albedo calibration chart](research/qa/part6-w7/n08-asphalt/brdf_calibration_chart.png)
- [Progress log](research/qa/part6-w7/n08-asphalt/progress.md) · [Ledger](research/qa/part6-w7/n08-asphalt/ledger.jsonl)

## Verification Gates

```text
npx tsc --noEmit                                                    exit 0
npx next build --webpack                                            exit 0 (compiled in 5.0s, TS 9.2s)
node --experimental-strip-types --test tools/qa/v021/*.test.mjs     15/15 PASS
node --experimental-strip-types --test tools/qa/v023/*.test.mjs     49/49 PASS
node --experimental-strip-types --test tools/qa/v023/n08-asphalt/*.test.mjs   4/4 PASS
```

Note: `next build --webpack` was used because `/working_dir` had <850 MB free and `node_modules` lived on `/tmp` (Turbopack rejects external symlinked `node_modules`). Production server `/jw/manifest` confirmed JSON delivery (`{"packs":null,...}`).

## Residual Defects & Follow-Up

1. **Unverified live 3D frames**: Capture `tonk_road` (`median`, `highway`, `pier`), `west_highway` (`crossing`, `seam`), `ramganj` (`market`) across `day`/`golden`/`night` on `high` and `potato`, plus canonical replay (24 calibration + 17 life) on an unblocked Chromium runner.
2. **Shadow/crossing interaction**: `asphaltRoughness(wet, polish, binder)` currently relies on `G` (`roadVariation`) to differentiate patch/crack smoothness; if future work wants independent control over repair vs. oxidation roughness, pass `wear.a` as an optional parameter in a coordinated multi-file PR.
3. **Rollback**: Revert the single commit on `src/game/objects/roadWear.ts` to restore `522b7284`.
