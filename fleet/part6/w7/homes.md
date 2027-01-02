# Visiting a fitted home

At 52182656, look toward a fitted door from the front within four metres, at walking height, with pointer lock active. Press G at the prompt. Walk with WASD, look with the mouse, switch the lamp with L and toggle shutters with B. G returns to the street. One test location is x 157.75, z 342.10, 1.56 m above terrain, heading 358°, pitch −7°. The door is c10_10/75.

## Scope

A separate sitting room has arched window surrounds, lattice, shutters, two divans, a tea table, a woven rug and a pendant. Homes share one layout with three colour schemes. Each door retains its own lamp and shutter state during the session. Only the fitted residential kit participates. This is a keyed transition to a local scene. There is no seamless view through the doorway, no view back into the actual street and no multi-room floor plan. The free camera still flies through walls outdoors. The exterior day cycle pauses inside. People and animals were untouched.

The renderer builds one room on the first eligible approach, compiles its programs and retains it for reuse. The room is absent from the exterior scene including reflections and shadow passes. Inside, a dedicated camera draws just the room while exterior streaming and rendering pause. The outside world stays resident for return. Existing shop props in city batches have not been culled. First approach compilation and first entry GPU uploads can still cause a hitch. The measurements below do not bound cold entry latency.

## Ground

[Full map scan](thresholds.json) covers 400 chunks. Of 1,564 fitted doors, 1,562 have eligible triggers. Only one approach was verified interactively. Obstructions can still make a door inaccessible. The solver samples both ends and the centre on the terrain mesh after setbacks. It preserves the lintel, maintains at least 1.75 m of frame height, and adds 280 stone supports. It changes neither the terrain mesh nor road heights.

| Frame below terrain | Before | After |
|---|---:|---:|
| Centre over 16 cm | 75 | 6 |
| Either edge over 16 cm | 295 | 82 |
| Worst centre | 64.4 cm | 25.5 cm |

These are frame measurements, excluding the added stone. They do not measure all buried walls, floors or roofs. The steepest entrances need custom grading.

## Interaction replay

[First pass](../../../research/qa/part6-w7/warm_iter21) and [refined pass](../../../research/qa/part6-w7/warm_iter22) use 1280×800, PR 1, RD 800, high day, Mesa, two warmup and two measured ticks. Seven states per run. Zero page errors. The harness uses actual pointer lock and keys. The ledger camera is the exterior anchor. The house field records the local camera in the refined pass. Walking distance depends on frame time.

| Refined view | Draws | Triangles | Software ms/frame | Cumulative interior frames |
|---|---:|---:|---:|---:|
| Street | 75 | 504724 | 618 | 0 |
| Enter | 7 | 17588 | 114 | 5 |
| Close shutters | 7 | 17624 | 131 | 11 |
| Lamp off | 7 | 17624 | 153 | 17 |
| Leave | 75 | 504724 | 922 | 17 |
| Enter again | 7 | 17624 | 155 | 23 |
| Open shutters and move | 7 | 17588 | 89 | 39 |

The first room took 9 draws open and 15 closed. Batching the panes and shutters reduced both to 7. The repeat lamp-off frame had an identical PNG digest. The first finish looked flat. The revision adds grain, contact darkening and a projected grid of daylight. The dark view still loses detail, recorded as FAIL. Advisory averages are 4.43 and 4.86. Room and street timings represent different scenes. No claim of a city-wide frame-rate improvement or a new potato run.

Run the production server and supply BASE, OUT and NODE_PATH for Playwright. Use an X display for Mesa.

```sh
W7=1 VISIT=1 CORRIDORS=1 LOC='^home$' SLOT=day MODE=iter22 MESA=1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WAIT=420 BENCH=1 TICKS=2 node tools/qa/v023/capture.mjs
node --experimental-strip-types tools/qa/v023/bay-audit.mjs --thresholds
python3 tools/qa/v023/w7.py
```

TypeScript and production build passed. v021 passed 15/15 and v023 passed 64/64. The verifier reported 931 verified native PNGs, 24 calibration, 432 FAIL. The calibration and streetlife images predate this change. The previous zone and catalog checks were not repeated.
