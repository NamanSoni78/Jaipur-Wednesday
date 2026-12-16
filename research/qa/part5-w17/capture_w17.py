#!/usr/bin/env python3
"""Playwright capture harness for Part 5 W17 (z22 — MI Road & Ram Niwas East).
Auto-manages a local Next.js production server (`next start`) subprocess on --port.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

INIT_JS = """
(() => {
  const loaders = [];
  Object.defineProperty(window, "__PART2_DEBUG", {
    configurable: true,
    set(debug) { loaders.push(debug); },
    get() { return loaders.at(-1); },
  });
  window.__QA_SAMPLE = () => ({
    st: window.__ENGINE_STATS || null,
    p: [...loaders].sort((a, b) => (b.placements || 0) - (a.placements || 0))[0] || null,
    title: !!document.querySelector(".jw-title"),
  });
})();
"""

HIDE_CHROME_CSS = ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}"


def wait_server(url: str, timeout: float = 30.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status < 500:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3117)
    ap.add_argument("--set", dest="set_name", default="before")
    ap.add_argument("--phase", default=None)
    ap.add_argument("--ids", default="")
    ap.add_argument("--tod", type=float, default=None)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", type=int, default=550)
    ap.add_argument("--width", type=int, default=800)
    ap.add_argument("--height", type=int, default=450)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    phase = args.phase or ("before" if args.set_name == "before" else "after")
    out_dir = Path(f"research/qa/part5-w17/{phase}")
    out_dir.mkdir(parents=True, exist_ok=True)

    cams = json.loads(Path("research/qa/part5-w17/cameras.json").read_text())
    jobs = []
    if args.ids:
        want = {s.strip() for s in args.ids.split(",") if s.strip()}
        t = args.tod if args.tod is not None else 10.0
        tag = "night" if t >= 20 else ("golden" if t >= 16 else "day")
        for c in cams:
            if c["id"] in want:
                jobs.append((c, t, tag, False))
    elif args.set_name == "before":
        for c in cams:
            if c.get("before"):
                jobs.append((c, 10.0, "day", False))
            if c.get("f4"):
                jobs.append((c, 10.0, "f4", True))
    elif args.set_name == "day":
        for c in cams:
            jobs.append((c, 10.0, "day", False))
    elif args.set_name == "golden":
        for c in cams:
            jobs.append((c, 17.5, "golden", False))
    elif args.set_name == "night":
        for c in cams:
            jobs.append((c, 21.5, "night", False))
    elif args.set_name == "f4":
        for c in cams:
            if c.get("f4"):
                jobs.append((c, 10.0, "f4", True))
    else:
        print(f"Unknown --set: {args.set_name}", file=sys.stderr)
        sys.exit(1)

    if args.start > 0:
        jobs = jobs[args.start:]
    if args.limit > 0:
        jobs = jobs[:args.limit]

    base = f"http://127.0.0.1:{args.port}"
    srv = None
    if not wait_server(base, timeout=1.5):
        env = os.environ.copy()
        env["PATH"] = f"/tmp/node20/bin:{env.get('PATH', '')}"
        srv = subprocess.Popen(
            ["/tmp/node20/bin/node", "./node_modules/.bin/next", "start", "-p", str(args.port)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=env,
        )
        if not wait_server(base, timeout=30.0):
            srv.terminate()
            print("ERROR: Next.js server failed to start", file=sys.stderr)
            sys.exit(1)
        print(f"Started Next.js production server on {base}", flush=True)

    print(f"Capturing {len(jobs)} frames (set={args.set_name}, phase={phase}, {args.width}x{args.height}) -> {out_dir}", flush=True)

    done = 0
    failed = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--enable-webgl",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                ],
            )
            for cam, tod, tag, f4 in jobs:
                fname = f"{cam['id']}_{tag}.png"
                fpath = out_dir / fname
                if args.skip_existing and fpath.exists():
                    done += 1
                    continue

                if srv is not None and srv.poll() is not None:
                    env = os.environ.copy()
                    env["PATH"] = f"/tmp/node20/bin:{env.get('PATH', '')}"
                    srv = subprocess.Popen(["/tmp/node20/bin/node", "./node_modules/.bin/next", "start", "-p", str(args.port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
                    wait_server(base, timeout=30.0)
                t0 = time.time()
                ctx = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
                page = ctx.new_page()
                page.add_init_script(INIT_JS)
                url = (
                    f"{base}/?pos={cam['x']},{cam['z']}&alt={cam['alt']}"
                    f"&heading={cam['heading']}&pitch={cam['pitch']}"
                    f"&t={tod}&tier={args.tier}&rd={args.rd}&auto=1&pr=1"
                )
                stats = None
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    page.add_style_tag(content=HIDE_CHROME_CSS)
                    last_tris = 0
                    unchanged = 0
                    deadline = time.time() + 65.0
                    while time.time() < deadline:
                        page.wait_for_timeout(700)
                        s = page.evaluate("() => (typeof window.__QA_SAMPLE === 'function' ? window.__QA_SAMPLE() : null)")
                        if not s or not s.get("st"):
                            continue
                        stats = s
                        st = s["st"]
                        pr = s.get("p") or {}
                        tris = st.get("triangles") or 0
                        queued = st.get("queued") or 0
                        up_q = pr.get("uploadQueueDepth") or 0
                        pending = pr.get("pendingBuilds") or 0
                        chunks_loaded = pr.get("chunksLoaded") or 0
                        if tris >= 10000 and not queued and not up_q and not pending and chunks_loaded >= 1:
                            if abs(tris - last_tris) < 500:
                                unchanged += 1
                            else:
                                unchanged = 0
                            last_tris = tris
                            if unchanged >= 2:
                                break
                        else:
                            last_tris = tris
                            unchanged = 0

                    if f4:
                        page.keyboard.press("F4")
                        page.wait_for_timeout(1500)

                    page.screenshot(path=str(fpath), type="png")
                    done += 1
                    dt = time.time() - t0
                    tris = (stats or {}).get("st", {}).get("triangles", 0)
                    ch = ((stats or {}).get("p") or {}).get("chunksLoaded", 0)
                    print(f"[{done}/{len(jobs)}] {fname} ({dt:.1f}s, tris={tris}, chunks={ch})", flush=True)
                except Exception as e:
                    failed += 1
                    print(f"[FAIL] {fname}: {e}", flush=True)
                finally:
                    ctx.close()
            browser.close()
    finally:
        if srv is not None:
            srv.terminate()
            try:
                srv.wait(timeout=5)
            except Exception:
                srv.kill()

    print(f"Finished: {done} ok, {failed} failed.", flush=True)


if __name__ == "__main__":
    main()
