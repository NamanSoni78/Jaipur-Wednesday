# Three homes in Brahmapuri

The entry controls need pointer lock. Face an eligible entrance within 4 m. Press G to enter or return, R to sit on the divan or resume the previous standing position, B to toggle shutters and L to switch the pendant. Use WASD to walk. Each home keeps its own lamp and shutter state for this session. Furniture and palette are deterministic. The transition is instant in game logic, with no open-door animation. There are three furnished single-room plans. The view through the windows uses procedural parallax and does not show the actual street.

## Visual review

The [first trial](../../../research/qa/part6-w7/warm_iter24) showed flat glass and a poor approach camera. The [salon](../../../research/qa/part6-w7/warm_iter25) now has layered hills and rooflines visible behind the lattice. The seated viewpoint makes the change easiest to see. A side-on door could trigger from the alley. The selection now checks approach angle and rejects paths through fitted cores and large building footprints. It cannot detect every thin prop or occluder. Room preparation can start within 10 m. The street draws no room furniture. The interior scene omits the exterior world. Existing city shop props are unchanged.

Initial study probes aimed at a brick wall. These attempts failed the state assertion before valid telemetry was available. I corrected the camera yaw sign, added a four-quadrant regression test, and used loaded door positions. See the [study and bedroom](../../../research/qa/part6-w7/warm_iter26). The study has a writing desk, ledger and bookshelves. The bedroom has a bed, quilt and bedside lamp. Only the pendant is switchable. R switches directly to the seat from anywhere in the room.

## Performance and interaction

High, day, RD 800, PR 1, 1280×800, Mesa software rendering. Two warmup and two measured ticks. Times are noisy and include runs under concurrent load. First submit measures key handling through return from the first renderer call. It excludes earlier preparation and GPU presentation. These are single samples. They cannot establish a hardware FPS gain.

| Home and door | Standing draws / triangles | Seated draws / triangles | First submit ms | Standing ms/frame |
|---|---:|---:|---:|---:|
| Salon 75 | 7 / 11052 | 6 / 10828 | 183.1 | 336 |
| Study 73 | 7 / 11112 | 6 / 10888 | 60.5 | 258 |
| Bedroom 77 | 7 / 9988 | 6 / 9764 | 102.9 | 461 |

Each visit recorded zero room frames on the street before entry and an unchanged room counter on exit. Getting up restored the standing image byte for byte in all three. The previous salon used 17588 triangles. The new geometry cuts that by 37.2% through lower tessellation. CPU and GPU timings still need work, particularly first entry and return to the city. No new potato timings.

## Steep entrances

The [400-chunk audit](thresholds-23.json) improved on [the prior results](thresholds.json). Six centres buried deeper than 16 cm became zero. Edges fell from 82 to 77. The worst centre fell from 25.5 to 13.6 cm. For affected houses the assembly rises by up to 25 cm while the foundation bottom stays in place. This leaves the terrain, streets and outside placements unchanged. The 1564 eligible triggers have not all been visited.

| Matched view | Draws | Triangles | Edge metric | Software ms |
|---|---|---|---|---|
| [East before](../../../research/qa/part6-w7/warm_pre26/slope__east__high__day.png) and [after](../../../research/qa/part6-w7/warm_iter26/slope__east__high__day.png) | 53 → 53 | 160513 → 160417 | 2.8108 → 2.7686 | 1896 → 1264 |
| [West before](../../../research/qa/part6-w7/warm_pre27/doorstep__west__high__day.png) and [after](../../../research/qa/part6-w7/warm_iter27/doorstep__west__high__day.png) | 42 → 42 | 179348 → 179348 | 2.9383 → 2.6443 | 795 → 805 |

East still has soil against its uphill corner. West shows the bottom row of carved panels more clearly. The luminance edge metric is not a measure of sill height. The earlier misdirected pre23 and iter25 west views exceeded the geometry budget at 55 → 66 draws and 108459 → 387301 triangles. That failure remains recorded. The next west pair cropped out the threshold. The published west comparison points down 34 degrees on both builds.

## Reproduction

Use f58472ef for the slope baselines. The final room views use dcc25b5c with the corrected poses from the current harness. The subsequent heading helper only affects the QA list. The final west pair includes that helper. Run the current harness against the corresponding production server with BASE, OUT, DISPLAY and NODE_PATH configured. Use a separate OUT per mode.

```sh
export W7=1 CORRIDORS=1 PLANS=1 SILLS=1 STEP=1 SLOT=day MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 BENCH=1 TICKS=2 WAIT=420
LOC='^salon$' MODE=iter25 node tools/qa/v023/capture.mjs
LOC='^(study|bedroom|slope)$' MODE=iter26 node tools/qa/v023/capture.mjs
LOC='^doorstep$' MODE=iter27 node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds
python3 tools/qa/v023/w7.py
```

The 32 new complete frames have zero page errors, 12 FAIL verdicts and an advisory day mean of 4.625. TypeScript and production build passed. v021 passed 15/15 and v023 passed 70/70. No new calibration, catalog, index, zone or streetlife run. The city release remains blocked on quality and performance.
