#!/usr/bin/env python3
"""Capture z17 screenshots via Playwright + CDP Page.captureScreenshot using __jwSky teleport.
Captures day (t=10.0), golden (t=17.5), and night (t=21.5) in ONE teleport per camera for 3x speed."""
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


def wait_settled(page, min_wait=2.5, max_wait=12.0, min_tris=85000):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        stats = page.evaluate(
            """() => {
                const s = window.__ENGINE_STATS || {};
                const q = (s.streamQ || 0) + (s.uploadQ || 0) + (s.pendingChunks || 0) + (s.loadingAssets || 0);
                return { tris: s.triangles || 0, q };
            }"""
        )
        elapsed = time.time() - t0
        if stats["q"] == 0 and elapsed >= min_wait and (stats["tris"] >= min_tris or elapsed >= 9.0):
            return True
        time.sleep(0.25)
    return False


def launch_browser(p):
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-webgl",
            "--ignore-gpu-blocklist",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ],
    )
    context = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    page = context.new_page()
    cdp = context.new_cdp_session(page)
    return browser, context, page, cdp


def capture_batch(cam_jobs, base_url="http://localhost:3012"):
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    hf = Heightfield(ROOT / "public/world/heightmap.bin")

    todo = []
    for cj in cam_jobs:
        pending_shots = [s for s in cj["shots"] if s["overwrite"] or not Path(s["out"]).exists()]
        if pending_shots:
            todo.append({**cj, "shots": pending_shots})

    if not todo:
        print("All requested screenshots already exist.")
        return

    RECYCLE_EVERY = 35
    with sync_playwright() as p:
        browser, context, page, cdp = launch_browser(p)
        loaded_rd = None
        cams_since_recycle = 0

        for idx, job in enumerate(todo, 1):
            x, z = job["pos"]
            abs_y = hf.ground(x, z) + float(job["alt"])
            t0 = time.time()

            if cams_since_recycle >= RECYCLE_EVERY:
                try:
                    browser.close()
                except Exception:
                    pass
                browser, context, page, cdp = launch_browser(p)
                loaded_rd = None
                cams_since_recycle = 0

            for attempt in range(2):
                try:
                    first_t = job["shots"][0]["t"]
                    if loaded_rd is None or loaded_rd != job["rd"]:
                        url = (
                            f"{base_url}/?pos={x},{z}&alt={abs_y:.2f}&heading={job['heading']}"
                            f"&pitch={job['pitch']}&t={first_t}&tier=low&rd={job['rd']}&auto=1&pr=0.5"
                        )
                        page.goto(url, wait_until="domcontentloaded", timeout=60000)
                        page.wait_for_function("() => Boolean(window.__jwSky && window.__ENGINE_STATS)", timeout=60000)
                        try:
                            page.keyboard.press("h")
                        except Exception:
                            pass
                        loaded_rd = job["rd"]
                        wait_settled(page, min_wait=3.0, max_wait=15.0)
                    else:
                        page.evaluate(
                            """([x, y, z, h, p, t]) => {
                                window.__jwSky.setTime(t);
                                window.__jwSky.setCameraPos(x, y, z, h, p);
                            }""",
                            [float(x), float(abs_y), float(z), float(job["heading"]), float(job["pitch"]), float(first_t)],
                        )
                        time.sleep(1.0)
                        wait_settled(page, min_wait=2.8, max_wait=14.0)
                        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

                    for s_idx, shot in enumerate(job["shots"]):
                        if s_idx > 0:
                            page.evaluate("([t]) => { window.__jwSky.setTime(t); }", [float(shot["t"])])
                            time.sleep(0.6)
                        out_path = Path(shot["out"])
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        res = cdp.send("Page.captureScreenshot", {"format": "png"})
                        out_path.write_bytes(base64.b64decode(res["data"]))

                    cams_since_recycle += 1
                    dt = time.time() - t0
                    names = ",".join(Path(s["out"]).name for s in job["shots"])
                    print(f"[{idx}/{len(todo)}] OK {names} y={abs_y:.1f} ({dt:.1f}s)", flush=True)
                    break
                except Exception as e:
                    print(f"[{idx}/{len(todo)}] ATTEMPT {attempt+1} ERR {job['id']}: {e}", flush=True)
                    try:
                        browser.close()
                    except Exception:
                        pass
                    browser, context, page, cdp = launch_browser(p)
                    loaded_rd = None
                    cams_since_recycle = 0

        try:
            browser.close()
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", choices=["before", "day", "golden", "night", "closeups", "skylines", "all"], default="all")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--ids", type=str, default="", help="Comma-separated camera IDs")
    args = ap.parse_args()

    cams = json.loads(CAM_FILE.read_text())
    cam_jobs = []
    hours = [(10.0, "t10"), (17.5, "t175"), (21.5, "t215")]

    if args.suite == "all":
        for c in cams["main"]:
            cam_jobs.append({
                **c, "rd": 350,
                "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite} for tv, tl in hours]
            })
        for c in cams["closeups"]:
            cam_jobs.append({
                **c, "rd": 300,
                "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite} for tv, tl in hours]
            })
        for c in cams["skylines"]:
            cam_jobs.append({
                **c, "rd": 550,
                "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite} for tv, tl in hours]
            })
    elif args.suite in ("day", "golden", "night"):
        tv, tl = {"day": (10.0, "t10"), "golden": (17.5, "t175"), "night": (21.5, "t215")}[args.suite]
        for c in cams["main"]:
            cam_jobs.append({**c, "rd": 350, "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite}]})
    elif args.suite == "closeups":
        for c in cams["closeups"]:
            cam_jobs.append({**c, "rd": 300, "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite} for tv, tl in hours]})
    elif args.suite == "skylines":
        for c in cams["skylines"]:
            cam_jobs.append({**c, "rd": 550, "shots": [{"t": tv, "out": str(OUT_BASE / "after" / f"{c['id']}_{tl}.png"), "overwrite": args.overwrite} for tv, tl in hours]})

    if args.ids:
        wanted = set(x.strip() for x in args.ids.split(",") if x.strip())
        cam_jobs = [j for j in cam_jobs if j["id"] in wanted]
    if args.limit > 0:
        cam_jobs = cam_jobs[: args.limit]
    print(f"Queued {len(cam_jobs)} cameras.", flush=True)
    capture_batch(cam_jobs)


if __name__ == "__main__":
    main()
