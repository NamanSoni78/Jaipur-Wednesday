#!/usr/bin/env python3
"""Playwright SwiftShader visual capture harness for z25 (Part 5 W20).
Injects preserveDrawingBuffer=true so canvas.toDataURL captures the WebGL frame
in <50ms without blocking on SwiftShader compositor idle.
"""
import argparse, base64, json, os, time
from playwright.sync_api import sync_playwright

TOD_HOURS = {"day": "10.5", "golden": "17.3", "night": "21.5"}

INIT_SCRIPT = """
(() => {
  const origGetCtx = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    if (type === 'webgl2' || type === 'webgl' || type === 'experimental-webgl') {
      attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
    }
    return origGetCtx.call(this, type, attrs);
  };
  const origRAF = window.requestAnimationFrame.bind(window);
  window.__PAUSE_RAF = false;
  window.requestAnimationFrame = (cb) => {
    if (window.__PAUSE_RAF) return 0;
    return origRAF(cb);
  };
})();
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:3020")
    ap.add_argument("--out", default="/tmp/w20/research/qa/part5-w20/before")
    ap.add_argument("--cams", default="/tmp/w20/research/qa/part5-w20/cameras.json")
    ap.add_argument("--tods", default="day")
    ap.add_argument("--only-pairs", action="store_true")
    ap.add_argument("--ids", default="")
    ap.add_argument("--f4", action="store_true")
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", default="420")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--settle-sec", type=float, default=30.0)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    cams = json.load(open(args.cams))
    if args.only_pairs:
        cams = [c for c in cams if c.get("pair")]
    if args.ids:
        keep = set(args.ids.split(","))
        cams = [c for c in cams if c["id"] in keep]
    tods = [t for t in args.tods.split(",") if t]

    total = len(cams) * len(tods)
    done = 0

    with sync_playwright() as p:
        def launch_browser():
            return p.chromium.launch(
            headless=True,
            args=[
                "--enable-webgl",
                "--disable-background-timer-throttling",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )
        browser = launch_browser()
        shots_in_browser = 0

        for tod in tods:
            hour = TOD_HOURS.get(tod, tod)
            for cam in cams:
                done += 1
                fname = f"{cam['id']}_{tod}_f4.png" if args.f4 else f"{cam['id']}_{tod}.png"
                out_path = os.path.join(args.out, fname)
                if args.skip_existing and os.path.exists(out_path) and os.path.getsize(out_path) > 8000:
                    print(f"[{done}/{total}] SKIP {fname}", flush=True)
                    continue

                url = (
                    f"{args.url}/?pos={cam['x']},{cam['z']}&alt={cam['alt']}"
                    f"&heading={cam['heading']}&pitch={cam['pitch']}"
                    f"&t={hour}&tier={args.tier}&rd={args.rd}&auto=1&pr=1"
                )
                t0 = time.time()
                if shots_in_browser >= 6:
                    try: browser.close()
                    except Exception: pass
                    browser = launch_browser()
                    shots_in_browser = 0
                try:
                    ctx = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
                except Exception:
                    try: browser.close()
                    except Exception: pass
                    browser = launch_browser()
                    shots_in_browser = 0
                    ctx = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
                shots_in_browser += 1
                ctx.add_init_script(INIT_SCRIPT)
                page = ctx.new_page()
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)

                    settled = False
                    deadline = time.time() + args.settle_sec
                    last = {}
                    stable_ticks = 0
                    prev_key = ""
                    while time.time() < deadline:
                        st = page.evaluate("""() => {
                            const s = window.__ENGINE_STATS;
                            const p = window.__PART2_DEBUG;
                            if (!s) return null;
                            return {
                                tris: s.triangles || 0,
                                queued: s.queued || 0,
                                pChunks: p ? (p.chunksLoaded || 0) : 0,
                                pUpload: p ? (p.uploadQueueDepth || 0) : 0,
                                pPending: p ? (p.pendingBuilds || 0) : 0,
                                pBatches: p ? (p.activeBatchedMeshes || 0) : 0,
                                pPlcs: p ? (p.placements || 0) : 0,
                            };
                        }""")
                        if st:
                            last = st
                            q = st["queued"] + st["pUpload"] + st["pPending"]
                            key = f"{st['tris']}:{st['pChunks']}:{st['pBatches']}:{q}"
                            if st["tris"] >= 10000 and st["pChunks"] >= 1 and q == 0:
                                if key == prev_key:
                                    stable_ticks += 1
                                else:
                                    stable_ticks = 0
                                prev_key = key
                                if stable_ticks >= 2:
                                    settled = True
                                    break
                        page.wait_for_timeout(400)

                    if args.f4:
                        page.keyboard.press("F4")
                        page.wait_for_timeout(1200)

                    # Flush 2 frames, then pause rAF and read canvas directly
                    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                    page.evaluate("() => { window.__PAUSE_RAF = true; }")
                    data_url = page.evaluate("""() => {
                        const c = document.querySelector('canvas');
                        return c ? c.toDataURL('image/png') : null;
                    }""")
                    if data_url and data_url.startswith("data:image/png;base64,"):
                        raw = base64.b64decode(data_url.split(",", 1)[1])
                        with open(out_path, "wb") as f:
                            f.write(raw)
                        elapsed = time.time() - t0
                        print(
                            f"[{done}/{total}] OK {fname} ({elapsed:.1f}s, {len(raw)//1024}KB, settled={settled}, "
                            f"tris={last.get('tris',0)}, pChunks={last.get('pChunks',0)}, plcs={last.get('pPlcs',0)})",
                            flush=True,
                        )
                    else:
                        print(f"[{done}/{total}] ERR {fname}: no canvas dataURL", flush=True)
                except Exception as e:
                    print(f"[{done}/{total}] ERR {fname}: {e}", flush=True)
                finally:
                    try:
                        ctx.close()
                    except Exception:
                        pass

        browser.close()

if __name__ == "__main__":
    main()
