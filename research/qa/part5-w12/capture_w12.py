#!/usr/bin/env python3
"""Capture z17 screenshots via Playwright + CDP Page.captureScreenshot using __jwSky teleport."""
import argparse
import base64
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade_z17 import Heightfield  # noqa: E402

ROOT = HERE.parents[2]
CAM_FILE = HERE / "cameras_w12.json"
OUT_BASE = Path("/dev/shm/jw_w12/captures")


def wait_settled(page, min_wait=1.8, max_wait=12.0):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        stats = page.evaluate(
            """() => {
                const s = window.__ENGINE_STATS || {};
                const q = (s.streamQ || 0) + (s.uploadQ || 0) + (s.pendingChunks || 0) + (s.loadingAssets || 0);
                return { tris: s.triangles || 0, q };
            }"""
        )
        if stats["tris"] >= 10000 and stats["q"] == 0 and (time.time() - t0) >= min_wait:
            return True
        time.sleep(0.3)
    return False


def capture_batch(jobs, base_url="http://localhost:3012"):
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    hf = Heightfield(ROOT / "public/world/heightmap.bin")
    todo = [j for j in jobs if j.get("overwrite") or not Path(j["out"]).exists()]
    if not todo:
        print("All requested screenshots already exist.")
        return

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
        context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = context.new_page()
        cdp = context.new_cdp_session(page)

        loaded_rd = None
        for idx, job in enumerate(todo, 1):
            out_path = Path(job["out"])
            out_path.parent.mkdir(parents=True, exist_ok=True)
            x, z = job["pos"]
            abs_y = hf.ground(x, z) + float(job["alt"])
            t0 = time.time()
            try:
                if loaded_rd is None or loaded_rd != job["rd"]:
                    url = (
                        f"{base_url}/?pos={x},{z}&alt={abs_y:.2f}&heading={job['heading']}"
                        f"&pitch={job['pitch']}&t={job['t']}&tier=low&rd={job['rd']}&auto=1&pr=0.5"
                    )
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    page.wait_for_function("() => Boolean(window.__jwSky && window.__ENGINE_STATS)", timeout=30000)
                    try:
                        page.keyboard.press("h")
                    except Exception:
                        pass
                    loaded_rd = job["rd"]
                    wait_settled(page, min_wait=2.5, max_wait=14.0)
                else:
                    page.evaluate(
                        """([x, y, z, h, p, t]) => {
                            window.__jwSky.setTime(t);
                            window.__jwSky.setCameraPos(x, y, z, h, p);
                        }""",
                        [float(x), float(abs_y), float(z), float(job["heading"]), float(job["pitch"]), float(job["t"])],
                    )
                    wait_settled(page, min_wait=1.8, max_wait=10.0)

                res = cdp.send("Page.captureScreenshot", {"format": "png"})
                out_path.write_bytes(base64.b64decode(res["data"]))
                dt = time.time() - t0
                print(f"[{idx}/{len(todo)}] OK {out_path.name} y={abs_y:.1f} ({dt:.1f}s)")
            except Exception as e:
                print(f"[{idx}/{len(todo)}] ERR {out_path.name}: {e}")
                loaded_rd = None

        browser.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", choices=["before", "day", "golden", "night", "closeups", "skylines", "all"], default="before")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    cams = json.loads(CAM_FILE.read_text())
    jobs = []

    if args.suite == "before":
        picks = [0, 3, 6, 9, 12, 15, 16, 17, 19, 22, 24, 25]
        for i in picks:
            c = cams["main"][i]
            jobs.append({**c, "t": 10.0, "rd": 450, "out": str(OUT_BASE / "before" / f"{c['id']}_t10.png"), "overwrite": args.overwrite})
        for i in [1, 16, 24, 25]:
            c = cams["main"][i]
            jobs.append({**c, "t": 21.5, "rd": 450, "out": str(OUT_BASE / "before" / f"{c['id']}_t215.png"), "overwrite": args.overwrite})
    else:
        suites = ["day", "golden", "night", "closeups", "skylines"] if args.suite == "all" else [args.suite]
        for s in suites:
            if s == "day":
                for c in cams["main"]:
                    jobs.append({**c, "t": 10.0, "rd": 450, "out": str(OUT_BASE / "after" / f"{c['id']}_t10.png"), "overwrite": args.overwrite})
            elif s == "golden":
                for c in cams["main"]:
                    jobs.append({**c, "t": 17.5, "rd": 450, "out": str(OUT_BASE / "after" / f"{c['id']}_t175.png"), "overwrite": args.overwrite})
            elif s == "night":
                for c in cams["main"]:
                    jobs.append({**c, "t": 21.5, "rd": 450, "out": str(OUT_BASE / "after" / f"{c['id']}_t215.png"), "overwrite": args.overwrite})
            elif s == "closeups":
                for c in cams["closeups"]:
                    for t_val, t_lbl in [(10.0, "t10"), (17.5, "t175"), (21.5, "t215")]:
                        jobs.append({**c, "t": t_val, "rd": 400, "out": str(OUT_BASE / "after" / f"{c['id']}_{t_lbl}.png"), "overwrite": args.overwrite})
            elif s == "skylines":
                for c in cams["skylines"]:
                    for t_val, t_lbl in [(10.0, "t10"), (17.5, "t175"), (21.5, "t215")]:
                        jobs.append({**c, "t": t_val, "rd": 650, "out": str(OUT_BASE / "after" / f"{c['id']}_{t_lbl}.png"), "overwrite": args.overwrite})

    if args.limit > 0:
        jobs = jobs[: args.limit]
    capture_batch(jobs)


if __name__ == "__main__":
    main()
