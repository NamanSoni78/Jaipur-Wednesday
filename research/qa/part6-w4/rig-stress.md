# Part 6 W4 — 1280x800 SwiftShader Rig Stress Report (Walled City & Core)

Measured on 2-vCPU / 7.8 GiB RAM Linux sandbox, headless `chromium-headless-shell` (`--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`), **EXACTLY 1280x800** (`pr=1`, `tier=low`, `ao=0`), ONE scene per fresh browser launch, closed between scenes.

## Per-Territory Stress Summary (36 Baseline Captures)

| Territory | Zone | Frames | `rd` | Median Time/Frame | Max Time/Frame | Avg Triangles | Avg Draws | Peak JS Heap | Failures / OOMs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `p5w14` | `z19` | 7 | 320 | 130.5s | 163.7s | 90,842 | 31.4 | 65 MB | 0 / 0 |
| `p5w15` | `z20` | 6 | 320 | 142.5s | 181.5s | 146,367 | 31.5 | 64 MB | 0 / 0 |
| `p5w16` | `z21` | 8 | 320/420 | 213.0s | 257.8s | 87,390 | 30.2 | 70 MB | 0 / 0 |
| `p5w17` | `z22` | 6 | 320 | 139.2s | 158.8s | 450,814 | 30.0 | 76 MB | 0 / 0 |
| `p5w18` | `z23` | 7 | 320 | 117.8s | 153.1s | 132,325 | 37.0 | 83 MB | 0 / 0 |
| `p5w22` | `z27` | 6 | 320 | 111.4s | 129.0s | 241,941 | 33.0 | 66 MB | 0 / 0 |

- **Overall across 40 frames:** median **134.5s/frame**, max **257.8s/frame**, peak triangles **473,635** (`p5w17` `z22` Ram Niwas / MI Road), peak JS heap **83 MB**, **0 OOMs**, **0 console errors**, **36/36 exact 1280x800 PNGs**.
- **Key bottleneck for `plan6/w1`:**
  1. At `1280x800` (`pr=1`, 1.024M pixels — 4x the pixel count of Part-5's 640x400), SwiftShader rasterization is CPU-bound (~0.04–0.08 fps on 2 vCPUs). Running 2 concurrent browsers splits CPU linearly (~140–180s/frame vs ~95–130s single-threaded).
  2. `p5w17` (`z22`, MI Road & Ram Niwas East) hits **473,635 triangles** in only 30–34 draw calls (`rd=320`), making it the heaviest geometry load in the Walled City & Core slice — 5x heavier than `z21` (`~95k tris`).
  3. `p.chunksLoaded >= (chunksR1+chunksR2+chunksR3)` is an unreliable settle condition near zone borders where distant ring-3 chunks have no Part-2 data (caused 215–257s timeouts before removing that clause). Checking `!st.queued && !st.inFlight && !st.uploadQueueDepth && !p.uploadQueueDepth && !p.pendingBuilds` with 2 stable ticks settles cleanly.
  4. Disabling SSAO (`ao=0`) and avoiding extra post-settle `requestAnimationFrame` loops saves ~50–80s per 1280x800 frame on SwiftShader.
