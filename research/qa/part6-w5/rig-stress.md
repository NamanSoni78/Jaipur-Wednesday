# Part 6 W5 — 1280×800 Capture Rig Stress Report (V0.22 Baseline)

**Target audience:** `plan6/w1` (engine & capture-rig owner) and Part-6 orchestrator.
**Environment:** Headless Linux VM (2 vCPU, 7.8 GiB host RAM shared with sibling Chromium processes), Node `v20.18.1`, Playwright `playwright-core` + bundled Chromium `chromium-1260` (SwiftShader software WebGL), Next.js 16.5.1 dev server on `http://127.0.0.1:3065`.
**Harness:** `research/qa/part6-w5/capture_w5.mjs` — hard-enforced `1280×800` viewport + canvas + PNG IHDR verification, `pr=1`, one scene per page load, explicit `page.close()` between shots, per-zone runs.

---

## 1. Critical Finding for `plan6/w1`: `page.screenshot()` vs WebGL Canvas Readback

At **1280×800** on SwiftShader under shared-VM CPU/RAM contention:

- **Playwright `page.screenshot()` failed 100% of attempts** across both `tier=high` (`rd=700`) and `tier=low` (`rd=500`): either timed out at 60 s waiting for Chromium's compositor screenshot IPC, or crashed the renderer (`Unable to capture screenshot` / `Target crashed`).
- **Root cause:** Continuous Three.js `requestAnimationFrame` renders saturate the SwiftShader CPU thread at 1280×800 (~0.2–0.5 fps), starving Chromium's `Page.captureScreenshot` compositor readback until timeout or OOM killer.
- **Working workaround (100% success rate — 39/39 frames, 0 errors):**
  1. Inject `HTMLCanvasElement.prototype.getContext` init script forcing `preserveDrawingBuffer: true` on `webgl`/`webgl2`.
  2. Poll `#hud` / `window.__jwDebug` until streaming settles (`upQ === 0 && pUpQ === 0 && pending === 0`) plus 2 stable rendered frames.
  3. Temporarily pause `window.requestAnimationFrame` for 1 frame (`rAF` queue freeze), call `canvas.toDataURL('image/png')` directly in-page, restore `rAF`, and write the decoded buffer to disk with a strict PNG IHDR `1280×800` assertion.

**Recommendation for `plan6/w1`'s `tools/qa/v022/` rig:** Add a `--canvas-readback` mode (or engine-level `window.__jwCapturePaused = true` hook) so headless software-GL sweeps never deadlock against `requestAnimationFrame` during `page.screenshot()`.

---

## 2. Per-Territory 1280×800 SwiftShader Telemetry (`n = 39` baseline frames)

All 39 frames captured at `1280×800`, `tier=low`, `pr=1`, `rd=500` (`rd=450` for `p5w20` / `z25` — the 21-chunk heaviest zone). **Failures: 0 / 39. OOMs: 0 / 39. Console/page errors: 0 / 39.**

| Territory | Zone | Chunks | Frames | `rd` | Settle (s) | PNG Readback (s) | Total / Frame (s) | Peak JS Heap | Triangles | Draw Calls | Errors |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- | ---: |
| `p5w19` | `z24` | 12 | 6 | 500 | 11.5–56.5s | 85.6–105.6s | 97.0–152.9s (med 131.6s) | 59.5–87.9 MB | 86,313–217,719 | 28–45 | 0 |
| `p5w20` | `z25` | 21 | 6 | 450 | 11.1–14.7s | 51.7–77.6s | 64.2–90.8s (med 74.7s) | 73.3–82.2 MB | 51,445–155,999 | 27–48 | 0 |
| `p5w21` | `z26` | 15 | 6 | 500 | 13.6–16.1s | 41.3–100.5s | 57.0–115.0s (med 83.7s) | 65.9–98.3 MB | 69,983–93,027 | 27–35 | 0 |
| `p5w23` | `z28` | 15 | 9 | 500 | 13.0–50.7s | 60.6–128.3s | 75.1–175.2s (med 104.6s) | 71.2–92.5 MB | 55,217–149,507 | 27–38 | 0 |
| `p5w24` | `z29` | 15 | 6 | 500 | 13.1–38.1s | 50.8–94.7s | 63.9–130.6s (med 78.7s) | 70.8–123.1 MB | 280,503–314,905 | 27–44 | 0 |
| `p5w25` | `z30` | 7 | 6 | 500 | 17.9–24.4s | 83.8–139.1s | 106.3–159.8s (med 123.2s) | 70.3–82.9 MB | 98,313–168,019 | 26–31 | 0 |
| **ALL** | **6 zones** | **85** | **39** | **450–500** | **11.1–56.5s** | **41.3–139.1s** | **57.0–175.2s (med 99.1s, mean 103.1s)** | **59.5–123.1 MB** | **51,445–314,905** | **26–48** | **0** |

Raw per-frame telemetry is recorded in `research/qa/part6-w5/rig-metrics.jsonl`.

---

## 3. Bottlenecks & Phase-1 Budget Projection

- **Dominant cost is SwiftShader PNG readback (`41–139 s`, ~78% of wall time)** rather than scene streaming (`11–56 s`).
- **Peak JS Heap stayed bounded (`59.5–123.1 MB`)** because `capture_w5.mjs` opens a fresh `BrowserContext`/page per frame and closes it immediately after PNG write (39 page loads total, 0 memory leaks). Host-wide Chromium RSS fluctuated `2.1–6.3 GB` due to sibling agents running concurrently.
- **Heaviest triangle load in our slice** was `z29` (`p5w24`, `280k–315k` tris at `rd=500`) rather than `z25` (which stayed at `51k–156k` tris at `rd=450`).
- **Phase-1 projection (`>= 60` approved frames × 6 territories = 360+ frames):** At ~100 s/frame sequentially, 360 frames require ~10 hours single-worker, or ~2.5–3 hours if `w1`'s engine adds an explicit pause-render / fast readback hook or if Phase 1 runs on GPU-accelerated Chromium. Splitting captures into per-zone batches of 3–6 frames per invocation prevents step timeouts and allows clean resume via existing-file skipping.
