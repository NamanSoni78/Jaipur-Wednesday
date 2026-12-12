#!/usr/bin/env python3
"""
tools/part2/bench_live.py — Live headless Chromium benchmark & capture harness (W31).

Starts or connects to a local Next.js production server, loads the game at
specified viewpoints/tiers, polls HUD TRIS/DRW until settled (BUG-0054),
records telemetry + console errors, and saves screenshots to research/qa/part2-w31/.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "research" / "qa" / "part2-w31"


def wait_for_server(url: str, timeout_s: float = 30.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


def parse_hud_text(text: str) -> dict:
    """Extract numeric HUD telemetry from rendered DOM text."""
    out = {}
    # Match patterns like "FPS 12", "DRW 482", "TRIS 1.2M" or "123.4K"
    def parse_num(s: str) -> float:
        s = s.strip().replace(",", "")
        mult = 1.0
        if s.endswith("M"):
            mult = 1e6
            s = s[:-1]
        elif s.endswith("K"):
            mult = 1e3
            s = s[:-1]
        try:
            return float(s) * mult
        except ValueError:
            return 0.0

    for key, pat in [
        ("fps", r"FPS\s+([0-9.,KM]+)"),
        ("drawCalls", r"(?:DRW|DRAWS)\s+([0-9.,KM]+)"),
        ("triangles", r"TRIS\s+([0-9.,KM]+)"),
        ("chunks", r"(?:CHUNKS|R1/R2/R3)\s+([0-9/]+)"),
    ]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            if key == "chunks":
                out[key] = m.group(1)
            else:
                out[key] = parse_num(m.group(1))
    return out


def run_case(page, base_url: str, name: str, path_qs: str, out_dir: Path, settle_s: float, max_wait_s: float):
    console_errors = []
    page_errors = []

    def on_console(msg):
        if msg.type == "error":
            console_errors.append(msg.text)

    def on_page_error(err):
        page_errors.append(str(err))

    page.on("console", on_console)
    page.on("pageerror", on_page_error)

    url = f"{base_url}{path_qs}"
    t_start = time.time()
    page.goto(url, wait_until="domcontentloaded", timeout=60000)

    is_objectlab = "/objectlab" in path_qs
    samples = []
    last_tris = -1
    stable_since = None

    while time.time() - t_start < max_wait_s:
        time.sleep(1.0)
        elapsed = round(time.time() - t_start, 1)
        snap = page.evaluate("""() => {
            const txt = document.body ? document.body.innerText : '';
            const p2 = window.__PART2_DEBUG || null;
            const eng = window.__ENGINE_STATS || null;
            return { txt, p2, eng };
        }""")
        hud = parse_hud_text(snap.get("txt", ""))
        eng = snap.get("eng") or {}
        p2 = snap.get("p2") or {}

        tris = eng.get("triangles") if isinstance(eng.get("triangles"), (int, float)) else hud.get("triangles", 0)
        draws = eng.get("drawCalls") if isinstance(eng.get("drawCalls"), (int, float)) else hud.get("drawCalls", 0)
        fps = eng.get("fps") if isinstance(eng.get("fps"), (int, float)) else hud.get("fps", 0)

        samples.append({
            "t": elapsed,
            "fps": fps,
            "drawCalls": draws,
            "triangles": tris,
            "chunksR1": eng.get("chunksR1"),
            "chunksR2": eng.get("chunksR2"),
            "chunksR3": eng.get("chunksR3"),
            "geoMemory": eng.get("geoMemory"),
            "texMemory": eng.get("texMemory"),
            "uploadQueueDepth": eng.get("uploadQueueDepth"),
            "streamHitches": eng.get("streamHitches"),
            "part2": p2,
        })

        if is_objectlab:
            if elapsed >= settle_s:
                break
        else:
            # Wait until TRIS > 10000 and settled
            if tris > 10000:
                if abs(tris - last_tris) < max(5000, last_tris * 0.02):
                    if stable_since is None:
                        stable_since = time.time()
                    elif time.time() - stable_since >= settle_s:
                        break
                else:
                    stable_since = None
                last_tris = tris

    shot_path = out_dir / f"{name}.png"
    try:
        page.screenshot(path=str(shot_path), timeout=45000, animations="disabled")
    except Exception as e:
        page_errors.append(f"screenshot_timeout: {e}")

    page.remove_listener("console", on_console)
    page.remove_listener("pageerror", on_page_error)

    final = samples[-1] if samples else {}
    return {
        "name": name,
        "url": path_qs,
        "elapsed_s": round(time.time() - t_start, 1),
        "final": final,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "screenshot": str(shot_path.relative_to(ROOT)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="baseline", help="Prefix tag (e.g. baseline, optimized)")
    ap.add_argument("--port", type=int, default=3131)
    ap.add_argument("--max-wait", type=float, default=32.0)
    ap.add_argument("--settle", type=float, default=4.0)
    ap.add_argument("--cases", default="default", choices=["default", "tiers", "all"])
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base_url = f"http://127.0.0.1:{args.port}"

    env = os.environ.copy()
    env["PATH"] = f"/tmp/node22/bin:{env.get('PATH', '')}"
    srv = subprocess.Popen(
        ["npm", "run", "start", "--", "-p", str(args.port), "-H", "127.0.0.1"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        if not wait_for_server(base_url, 30.0):
            print("ERROR: server failed to start", file=sys.stderr)
            sys.exit(1)

        cases = []
        if args.cases in ("default", "all"):
            cases.extend([
                (f"{args.tag}_jal_mahal", "/?auto=1&t=17.5&rd=1400&pr=1"),
                (f"{args.tag}_old_city", "/?auto=1&pos=1400,1400&alt=110&heading=225&t=17.5&rd=1400&pr=1"),
                (f"{args.tag}_objectlab", "/objectlab"),
            ])
        if args.cases in ("tiers", "all"):
            cases.extend([
                (f"{args.tag}_tier_potato", "/?auto=1&pos=1400,1400&alt=110&heading=225&t=17.5&tier=potato"),
                (f"{args.tag}_tier_low", "/?auto=1&pos=1400,1400&alt=110&heading=225&t=17.5&tier=low"),
                (f"{args.tag}_tier_high", "/?auto=1&pos=1400,1400&alt=110&heading=225&t=17.5&tier=high"),
                (f"{args.tag}_tier_ultra", "/?auto=1&pos=1400,1400&alt=110&heading=225&t=17.5&tier=ultra"),
            ])

        results = []
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--no-sandbox",
                ],
            )
            for name, qs in cases:
                ctx = browser.new_context(viewport={"width": 1280, "height": 720})
                page = ctx.new_page()
                print(f"Running case: {name} ({qs}) ...", flush=True)
                res = run_case(page, base_url, name, qs, OUT_DIR, args.settle, args.max_wait)
                ctx.close()
                results.append(res)
                f = res["final"]
                print(
                    f"  -> {res['elapsed_s']}s | draws={f.get('drawCalls')} tris={f.get('triangles')} "
                    f"fps={f.get('fps')} errs={len(res['console_errors'])+len(res['page_errors'])} "
                    f"p2={f.get('part2')}",
                    flush=True,
                )
            browser.close()

        out_json = OUT_DIR / f"bench_{args.tag}.json"
        out_json.write_text(json.dumps(results, indent=2))
        print(f"Saved results to {out_json}")
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
