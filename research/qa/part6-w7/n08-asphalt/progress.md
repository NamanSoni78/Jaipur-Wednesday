# N08 Asphalt · Experiment Progress Log

- **Branch**: `neon/n08-asphalt`
- **Pinned baseline SHA**: `522b72841e5d2fe87a9031f606bce516aa618b35` (`plan6/w7`)
- **Exclusive write scope**: `src/game/objects/roadWear.ts`, `tools/qa/v023/n08-asphalt/`, `research/qa/part6-w7/n08-asphalt/`
- **Vision status**: **BLOCKED — VISION UNVERIFIED** for live 3D Chromium capture (`net::ERR_BLOCKED_BY_ADMINISTRATOR` from managed `/usr/bin/chromium` enterprise policy; downloading Playwright browser denied by VM policy). 2D texture/seam/BRDF diagnostic PNGs were rendered and directly inspected with native multimodal vision.

## Baseline (`522b7284`)
- Hypothesis: Pure white noise in R collapses across mipmaps; bilinear lattice noise in G introduces faint grid creases; 1-px aliased random-walk cracks in B wrap poorly (`5.868×` X seam ratio); A uses 4 sharp boxy rectangles (2 overlapping); dry asphalt roughness (`0.61` untracked, `0.405` polished) looks too glossy/wet.
- Measured: `141.8 ms` gen time, `1,048,576 B`, `R` mip4 retention `6.2%`, `B` seam X ratio `5.868×`, `A` 4,96% nz boxy rectangles.
- Visual review: `baseline_channels.png` inspected — confirmed all four defects.

## Try A (`try_a_multiscale`)
- Change: Periodic quintic smoothstep noise (G), crushed stone chips with `Math.sqrt` falloff + broad `field` mix (R), soft AA tapered cracks (B), organic rounded non-overlapping patches (A), matte dry roughness `0.84 - 0.23*polish`.
- Measured: `215.8 ms` gen time (+52% slower due to 14k `Math.sqrt`), `R` mip4 retention `50.8%` (over-correlated with G clouds), `G` seam ratio `0.239/0.230`, `B` seam ratio `0.784/0.000`.
- Visual review: `try_a_channels.png` inspected — big win on patches/cracks/seams, but rejected as final because R carried broad G clouding and generation was 52% slower than baseline.

## Try B (`try_b_decorrelated_polish`) — Selected Final
- Change: Decorrelate `R` (micro octaves `<= 16 px` + triangular grit + squared-distance quadratic chip stamps with zero `Math.sqrt`), couple poured crack sealant & fresh bitumen patch smoothness directly into `G` (zero extra texture fetches or shader loops), calibrate warm-neutral Jaipur asphalt albedo `(0.074, 0.073, 0.075)` and dry roughness `0.86 + 0.14*(binder-0.5) - 0.27*polish` (clamped `[0.15, 0.94]`, wet `0.23 - 0.08*polish`).
- Measured: `125.4 ms` gen time (**-11.6% vs baseline, -41.9% vs Try A**), `1,048,576 B`, `R` mip4 retention `19.2%` (**3.1× baseline**), seam ratios ALL `<= 0.97` (`R`: 0.960/0.967, `G`: 0.220/0.255, `B`: 0.000/0.131, `A`: 0.000/0.671).
- Visual review: `try_b_channels.png`, `compare_before_after_2x2.png`, `brdf_calibration_chart.png` inspected — clean crushed-stone grain, invisible wrap seams, organic repairs, restrained velvety dry sheen under golden/lamp grazing light.
- Gates: `tsc --noEmit` PASS, `next build --webpack` PASS, `v021` 15/15 PASS, `v023` 49/49 PASS, `n08-asphalt` 4/4 PASS.
