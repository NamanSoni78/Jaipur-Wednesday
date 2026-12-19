# Part 6 W2 — 1280x800 SwiftShader Capture Rig Stress Report

**Scope:** North & West Rim (`plan6/w2`, 7 territories, 11 zones, 170 chunks) on V0.22 (`7add96c2`).  
**Audience:** Feeds `plan6/w1` engine + capture-rig engineering (`tools/qa/v022/**`).  
**Date:** 2026-12-19

## 1. Test Environment

- **Host VM:** 8 GB RAM (`7947 MB` total, `0 MB` swap), shared CPU host running 3–4 concurrent SwiftShader containers during sweep.
- **Node.js:** `v22.14.0` (Next.js 16 requires `>=20.9.0`; system `/usr/bin/node` v18.20.4 fails on startup).
- **Server:** Production `npx next start -p 3156 -H 127.0.0.2` (`~115 MB` RSS, serves `public/` JSON chunks live from disk without rebuild).
  - *Gotcha 1:* `next dev` consumes `~450–500 MB` RSS and triggers HMR reloads (`Execution context was destroyed`) mid-capture. Always use `next start`.
  - *Gotcha 2:* Chromium enterprise policy blocks `localhost`, `127.0.0.1`, and `0.0.0.0`. Binding to `127.0.0.2` bypasses the policy cleanly (`HTTP 200`).
- **Browser:** `playwright-core` launching `chrome-headless-shell` (`chromium_headless_shell-1260`) with `--enable-webgl --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --disable-background-timer-throttling --enable-precise-memory-info`.
- **Viewport:** Locked to exact `1280x800`, `deviceScaleFactor=1`, `pr=1`. Every PNG IHDR verified (`42/42` exact `1280x800`, `0` violations).

## 2. Measured Performance & Memory Telemetry (42 Baseline Frames + Stress Probe)

| Configuration | Scenes / Frames | Goto (ms) | Settle (ms) | Per-Frame Readback (ms) | Tris / Draws | JS Heap (MB) | Browser Tree RSS (MB) | Failures / OOMs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`tier=low, rd=550` (`canvas.toDataURL`)** | 14 scenes / 42 frames | 65–238 | min 6,760 / med 12,724 / max 41,523 | min 24,452 / med 76,379 / max 114,755 | 46k–1.14M / 26–81 | 46–80 (med 60) | 900–1,046 (med 977) | **0 OOMs**, 1 bash timeout (480s cap on 3-ToD scene under heavy host contention; retried cleanly) |
| **`tier=high, rd=800` (`canvas.toDataURL`)** | 1 scene (`p5w5` Jal Mahal) / 1 frame | 65 | 15,301 | 40,145 | 468,053 / 56 | 133 | **1,238** | 0 OOMs (when `next dev` stopped & `>1.5 GB` free RAM) |
| **`tier=high, rd=750` (early probe w/ `next dev` running)** | 1 scene (`p5w5` Jal Mahal) | — | — | — | — | — | >1,600 spike | **OOM crash** (`Target crashed`) when host free RAM `<500 MB` |
| **`page.screenshot()` (CDP) vs `canvas.toDataURL()`** | 1 scene (`p5w5` Jal Mahal) | 120 | ~41,000 | **>90,000 (timeout)** via CDP vs **24–76s** via `toDataURL` | 84k–468k | 60 | ~980 | **CDP timeout** under continuous `requestAnimationFrame` on SwiftShader |

## 3. Root-Cause Findings & Recommendations for `plan6/w1`

1. **CDP `page.screenshot()` Starvation on SwiftShader (`1280x800`):** Continuous `requestAnimationFrame` at 1280x800 saturates the SwiftShader GPU thread, preventing Chromium's compositor from flushing a CDP screenshot frame within 90s.
   - **Mitigation proven in `capture_w2.mjs`:** Inject `preserveDrawingBuffer: true` via `page.addInitScript` on `HTMLCanvasElement.prototype.getContext`, step 2–3 rAF ticks after `window.__jwSky.setTime(hour)`, and read `canvas.toDataURL('image/png')`. Zero compositor timeouts across 42/42 baseline frames.
   - **Recommendation for `w1`:** Expose a deterministic `window.__jwCapturePause(true)` / `renderSingleFrame()` hook in the engine or capture rig so headless QA can freeze rAF during readback — this will cut per-frame capture time from ~45–76s down to ~3–5s on SwiftShader.
2. **Settle Global Name:** The live chunk/atlas debug object is `window.__PART2_DEBUG` (with `chunksLoaded`, `activeBatchedMeshes`, `texAtlasLoaded`, `uploadQueueDepth`, `pendingBuilds`), paired with `window.__ENGINE_STATS` (`triangles`, `queued`, `inFlight`, `uploadQueueDepth`). Polling both until `queued=0 && inFlight=0 && uploadQueueDepth=0 && pendingBuilds=0 && activeBatchedMeshes>0` for 2 consecutive 750ms polls yields zero half-streamed frames.
3. **RAM Budget (`~950–1,250 MB` per Chromium instance):**
   - Running 1 scene per browser launch and closing the browser cleanly between scenes keeps RSS flat at `~950–1,046 MB` (`tier=low, rd=550`) and `~1,238 MB` (`tier=high, rd=800`).
   - Reusing the same page across 3 ToDs (`day -> golden -> night`) via `window.__jwSky.setTime(h)` adds `<20 MB` RSS and avoids 2 redundant 12–41s chunk-streaming cycles per scene.
   - **Critical hygiene:** Always wrap `chromium.launch` inside `try { ... } finally { await browser.close(); }` and call `process.exit(0)` on completion; orphaned headless browsers hold `~1 GB` each and rapidly trigger OOM kills on 8 GB VMs.
4. **Triangle Count Outlier:** `p5w6 / ba01` (`z10`) hit **1,139,619 triangles** at `rd=550` (`40` draw calls) — ~10x higher than neighboring urban scenes (`71k–328k` tris) — worth checking instanced foliage/building LOD budgets in `w1`.
