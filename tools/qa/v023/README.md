# W6 capture and replay

Run from the repository root. The capture requires Chromium and Playwright or Playwright Core on the Node lookup path. The packager needs Pillow. No project dependency changes are required.

Use a clean browser profile, a production server on the requested port and the same renderer for both sides of a comparison. For the recorded runs the Linux display used Xvfb, Chromium with ANGLE over llvmpipe, and these variables.

```sh
export MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2
export BASE=http://127.0.0.1:3158
node tools/qa/v023/verify.mjs
REPLAY='/(calibration|streetlife)/' OUT=tools/qa/ledger-v023/frames/replay node tools/qa/v023/capture.mjs
```

REPLAY matches a regular expression against ledger paths, reads the recorded cameras and reuses one page per location and preset. Use a separate OUT for each run. A replay checks the composition, with no expectation of byte identity across drivers, streaming histories or moving sky and water. The verifier checks the original files byte for byte.

### Experiments

- The unchanged code at 03d3eda2 supplied the baseline. Use MODE=audit SLOT=day PRESET=potato to audit the historical grid and MODE=baseline_v0234 for matched poses. The current code uses the v023 camera overrides. No v022 files change.
- LOC, SHOT, SLOT and PRESET accept regular expressions on the normal grid. For the contact battery use LOC=ramganj SHOT='^shop_' SLOT='day|golden' on both builds. The script pins 1280×800, PR 1 and RD 800. Day is 10.5, golden is 17.45 and night is 21.5. Life is sampled 12 seconds into the route cycle.
- MODE=triads captures the garden material candidates on high by default. MODE=iron targets the iron lamps separately. These poses use existing ceramic water channels. They do not inject props.
- Run `bash tools/qa/v023/bench.sh` with BEFORE and AFTER set to matched servers for two warmup ticks and four timed ticks per pose. The synchronizing pixel read is inside the timed interval. PNG encoding and image analysis are outside it.
- `node --experimental-strip-types tools/qa/v023/spawns.mjs` computes the route schedule from the slab transforms. In-frustum counts are not a visibility oracle.
- `node tools/qa/v023/overlay.mjs` checks actual overlay files and the ownership collision count. It does not waive G0.

### Packaging

Keep the JSON sidecar and PNG for each shot. The run name in each ledger row is the relative directory beneath the capture root. The v023 ledger holds the human review. Only the calibration and streetlife directories are required in Git. To repackage original local runs, pass their common root to `python3 tools/qa/v023/package.py`. New or changed captures require a fresh review. The optional second argument is a JSON file mapping run/stem to [verdict, score, finding, fix, proof directory or empty string]. Do not apply old ratings to new compositions. The default verification checks the committed proof set and schema. ALL_FRAMES=1 additionally expects all regenerable PNGs under the ledger paths.

To verify the local sidecar runs in place, set `CAPTURE_ROOT` to their common parent when invoking the verifier. Every committed proof image must have a distinct SHA-256. Identical pixels can recur at a fixed camera across timed repeats or shader changes that affect a different surface. These count once toward the 200 distinct image minimum. The verifier rejects identical pixels at different camera signatures.

The latest calibration and streetlife captures use the `pass14` run. The preceding set was `pass12` at revision `90990ac7`. The `textiles` and `closecow` runs are the pre-road revision. The previous `final` and `repair` runs predate the window and gait revision. The comparison CSV identifies which run supplied each matched view in `after_run`. Use the column only with the corresponding baseline row from `before`.

Run `node tools/qa/v023/perf.mjs` to compare the recorded single-tick and warmed pairs. It checks camera coordinates, time slot, tier, RD, PR, warmup and tick counts before comparing costs. It exits nonzero for any geometry or potato timing breach. This check currently fails. Its output is independent of the ledger integrity check.

### City replay

Reproduce the updated proof from a production build with `MODE=iter14 REPLAY='/(calibration|streetlife)/' OUT=tools/qa/ledger-v023/frames/replay node tools/qa/v023/capture.mjs`. For the recorded load order, use two invocations against fresh pages, streetlife first and calibration second. The road experiments follow commit `8da2dd55`. The historical road comparisons use `textiles` at that commit and `roads10` at `7599f0b4`. Their earlier frames remain at the same filenames under `research/qa/part6-w6/streetlife` in that Git revision. The CSV and original performance battery retain their named historical runs.

To generate the standalone 32-view before/after slider, run `python3 tools/qa/v023/compare.py ../Jaipur-junctions.html` from a checkout with commit `90990ac7` available. Each PNG is embedded unmodified after checking its hash, pose and capture settings against the ledger.

For a smaller viewer with the two measured junction shots, use
`python3 tools/qa/v023/compare.py --junction-only ../Ramganj.html`.
Run `python3 tools/qa/v023/kerb.py` with Pillow installed for the corresponding vertical contrast measurements.
Both tools read the earlier PNGs directly from Git at `90990ac7`.
