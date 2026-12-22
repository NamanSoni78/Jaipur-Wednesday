# N08 Asphalt · Experiment Progress Log

- **Branch**: `neon/n08-asphalt`
- **Pinned baseline SHA**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`)
- **Exclusive write scope**: `src/game/objects/roadWear.ts`, `tools/qa/v023/n08-asphalt/`, `research/qa/part6-w7/n08-asphalt/`
- **Vision status**: **BLOCKED — VISION UNVERIFIED (live 3D Chromium capture)** (`net::ERR_BLOCKED_BY_ADMINISTRATOR` from managed `/usr/bin/chromium` policy; downloading Playwright browser denied by VM policy). 2D channel/seam/BRDF PNGs and 1280×800 offline perspective PBR shader-verifier splits were rendered and directly inspected with native multimodal vision.

## Baseline (`522b7284`)
- Measured: `141.8 ms` gen time, `1,048,576 B`, `R` mip4 retention `6.2%`, `B` seam X ratio `5.868×`, `A` 4.96% nz overlapping sharp rectangles, dry roughness `0.61` untracked / `0.405` rut (clipped golden grazing glare `0.336%`).
- Visual review: `baseline_channels.png` + `sim_*_split.png` left halves — confirmed white-noise static, boxy rectangles, staircased cracks, and washed-out semi-wet golden glare.

## Try A (`try_a_multiscale`) — Rejected
- Measured: `215.8 ms` gen time (+52% slower due to 14k `Math.sqrt`), `R` mip4 retention `50.8%` (over-correlated with G clouds), `G` 64 px repeat corr `0.446`.
- Visual review: `try_a_channels.png` — rejected due to slow generation and R/G cloud coupling.

## Try B (`try_b_decorrelated_polish`) — Superseded by Try C
- Measured: `125.4 ms` gen time, `R` mip4 retention `19.2%`, all seams `<= 0.97×`.
- Remaining defects caught on review: `G` 64 px repeat correlation remained `0.445` (128 px octave too strong for long highways), `A` patches still read slightly squarish ($L^4$ superellipse), `fleck` lacked distance fade, and binder roughness slope (`0.14`) under-expressed tar repair contrast.

## Try C (`try_c_refined`) — Selected Final
- Change: Lowered `128 px` octave amplitude `0.34 → 0.10` (`G` max quarter-tile repeat corr dropped **`0.445 → 0.136`**); replaced $L^4$ blobs with 3 irregular multi-lobe cold-patches + 1 narrow utility trench; tightened crack radius `1.65/1.20 → 1.18/0.92` for crisp hairline fissures after inspecting `sim_urban_day_split.png`; added `mix(.26,.58,detail)*fleck` distance anti-aliasing; calibrated `dry = .80 + .24*(binder-.5) - .25*polish` (`[0.14, 0.94]`, wet `.22 - .08*polish`).
- Measured (6 runs): warm median **`71.0 ms`** (min `54.9 ms`, **-50% vs baseline**), `1,048,576 B`, `R` mip4 retention **`25.0%` (4.0× baseline)**, all channel seam ratios **`<= 0.962×`** (`R` 0.959/0.962, `G` 0.273/0.235, `B` 0.432/0.000, `A` 0.000/0.322), `G` repeat corr **`<= 0.136`**.
- Offline 1280×800 PBR corridor verifier (`sim_*_split.png`): golden grazing clipping **`0.336% → 0.0%`** (urban) and **`0.262% → 0.0%`** (highway); lane paint contrast improved in all 7 scenarios (`urban_night 1.74 → 2.09`, `highway_night 1.95 → 2.40`); wet control (`wet=1.0`) clearly distinct.
- Gates: `tsc --noEmit` PASS, `next build --webpack` PASS, `v021` 15/15 PASS, `v023` 49/49 PASS, `n08-asphalt` 4/4 PASS.
