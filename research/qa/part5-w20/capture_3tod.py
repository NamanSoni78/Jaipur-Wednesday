#!/usr/bin/env python3
"""Fast 3-ToD single-load Playwright SwiftShader capture harness for z25 (Part 5 W20).
Loads each camera ONCE, waits until streaming settles, then switches DAY / GOLDEN / NIGHT
via the in-app Settings drawer buttons (canvas.toDataURL ignores HTML overlays!).
"""
import argparse, base64, json, os, time
from playwright.sync_api import sync_playwright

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


def grab_canvas(page, out_path):
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))")
    data_url = page.evaluate("""() => {
        const c = document.querySelector('canvas');
        return c ? c.toDataURL('image/png') : null;
    }""")
    if data_url and data_url.startswith("data:image/png;base64,"):
        raw = base64.b64decode(data_url.split(",", 1)[1])
        with open(out_path, "wb") as f:
            f.write(raw)
        return len(raw)
    return 0


def open_settings_and_click(page, label):
    btn = page.locator(f"button.jw-mini:has-text('{label}')")
    if btn.count() == 0:
        sbtn = page.locator("button.jw-chip:has-text('Settings')")
        if sbtn.count() == 0:
            sbtn = page.locator("button[aria-label*='Settings'], button[title*='Settings']")
        if sbtn.count() == 0:
            chips = page.locator("button.jw-chip")
            if chips.count() >= 2:
                chips.nth(1).click(force=True)
        else:
            sbtn.first.click(force=True)
        page.wait_for_timeout(300)
    btn = page.locator(f"button.jw-mini:has-text('{label}')")
    if btn.count() > 0:
        btn.first.click(force=True)
        page.wait_for_timeout(400)
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:3020")
    ap.add_argument("--out", default="/tmp/w20/research/qa/part5-w20/after")
    ap.add_argument("--cams", default="/tmp/w20/research/qa/part5-w20/cameras.json")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=52)
    ap.add_argument("--ids", default="")
    ap.add_argument("--f4-ids", default="")
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", default="420")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--settle-sec", type=float, default=22.0)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    cams = json.load(open(args.cams))
    if args.ids:
        keep = set(args.ids.split(","))
        cams = [c for c in cams if c["id"] in keep]
    else:
        cams = cams[args.start : args.start + args.count]
    f4_set = set(x for x in args.f4_ids.split(",") if x)

    with sync_playwright() as p:
        def launch():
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

        browser = launch()
        shots_in_browser = 0

        for idx, cam in enumerate(cams, 1):
            cid = cam["id"]
            p_day = os.path.join(args.out, f"{cid}_day.png")
            p_gold = os.path.join(args.out, f"{cid}_golden.png")
            p_night = os.path.join(args.out, f"{cid}_night.png")
            p_f4 = os.path.join(args.out, f"{cid}_day_f4.png")

            need_day = not (os.path.exists(p_day) and os.path.getsize(p_day) > 8000)
            need_gold = not (os.path.exists(p_gold) and os.path.getsize(p_gold) > 8000)
            need_night = not (os.path.exists(p_night) and os.path.getsize(p_night) > 8000)
            need_f4 = (cid in f4_set) and not (os.path.exists(p_f4) and os.path.getsize(p_f4) > 8000)

            if not (need_day or need_gold or need_night or need_f4):
                print(f"[{idx}/{len(cams)}] SKIP {cid}", flush=True)
                continue

            t0 = time.time()
            if shots_in_browser >= 6:
                try: browser.close()
                except Exception: pass
                browser = launch()
                shots_in_browser = 0
            try:
                ctx = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
            except Exception:
                try: browser.close()
                except Exception: pass
                browser = launch()
                shots_in_browser = 0
                ctx = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
            shots_in_browser += 1
            ctx.add_init_script(INIT_SCRIPT)
            page = ctx.new_page()

            init_t = "12.0" if (need_day or need_f4) else ("17.5" if need_gold else "22.0")
            url = (
                f"{args.url}/?pos={cam['x']},{cam['z']}&alt={cam['alt']}"
                f"&heading={cam['heading']}&pitch={cam['pitch']}"
                f"&t={init_t}&tier={args.tier}&rd={args.rd}&auto=1&pr=1"
            )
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

                saved = []
                if need_day:
                    if init_t != "12.0":
                        open_settings_and_click(page, "DAY")
                    kb = grab_canvas(page, p_day) // 1024
                    saved.append(f"day:{kb}KB")
                if need_f4:
                    page.keyboard.press("F4")
                    page.wait_for_timeout(1200)
                    kb = grab_canvas(page, p_f4) // 1024
                    saved.append(f"f4:{kb}KB")
                    page.keyboard.press("F4")
                    page.wait_for_timeout(300)
                if need_gold:
                    ok = open_settings_and_click(page, "GOLDEN")
                    kb = grab_canvas(page, p_gold) // 1024 if ok else 0
                    saved.append(f"golden:{kb}KB")
                if need_night:
                    ok = open_settings_and_click(page, "NIGHT")
                    kb = grab_canvas(page, p_night) // 1024 if ok else 0
                    saved.append(f"night:{kb}KB")

                dt = time.time() - t0
                print(
                    f"[{idx}/{len(cams)}] OK {cid} ({dt:.1f}s, settled={settled}, tris={last.get('tris',0)}, plcs={last.get('pPlcs',0)}) {' '.join(saved)}",
                    flush=True,
                )
            except Exception as e:
                print(f"[{idx}/{len(cams)}] ERR {cid}: {e}", flush=True)
            finally:
                try: ctx.close()
                except Exception: pass
        try: browser.close()
        except Exception: pass


if __name__ == "__main__":
    main()
