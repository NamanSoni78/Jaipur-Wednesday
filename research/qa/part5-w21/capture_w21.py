#!/usr/bin/env python3
"""Fixed-camera capture harness for Part 5 W21 (z26: Ajmer Road & Science Park West).

Usage:
  python3 research/qa/part5-w21/capture_w21.py --phase before --workers 3
  python3 research/qa/part5-w21/capture_w21.py --phase after --workers 3
  python3 research/qa/part5-w21/capture_w21.py --phase after --ids s01_c0_14_metro_viaduct,cu02_kerb_road_seam --tods day,night
"""
import argparse
import base64
import concurrent.futures
import json
import os
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
CAM_FILE = Path(__file__).resolve().parent / "cameras.json"


def capture_one(job):
    cam_id, tod, t_val, cam, out_path, port, rd, tier, vp = job
    url = (
        f"http://localhost:{port}/?pos={cam['pos'][0]},{cam['pos'][1]}"
        f"&alt={cam['alt']}&heading={cam['heading']}&pitch={cam['pitch']}"
        f"&t={t_val}&tier={tier}&rd={rd}&auto=1&pr=1"
    )
    t0 = time.time()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )
        page = browser.new_page(viewport=vp)
        page.add_init_script("""
          window.__pauseRaf = false;
          const _raf = window.requestAnimationFrame.bind(window);
          window.requestAnimationFrame = (cb) => {
            if (window.__pauseRaf) { window.__savedRaf = cb; return 0; }
            return _raf(cb);
          };
        """)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector("canvas", timeout=30000)
            settled = False
            for step in range(40):
                hud = page.evaluate(
                    "() => document.body ? document.body.innerText.replace(/\\s+/g, ' ') : ''"
                )
                if "STREAM 0 UP / 0 Q" in hud and "CLICK TO ENTER" not in hud and step >= 8:
                    settled = True
                    break
                time.sleep(0.8)
            page.keyboard.press("h")
            time.sleep(1.2)
            page.evaluate("() => { window.__pauseRaf = true; }")
            time.sleep(0.15)
            cdp = page.context.new_cdp_session(page)
            res = cdp.send("Page.captureScreenshot", {"format": "png"})
            out_path.write_bytes(base64.b64decode(res["data"]))
            dt = time.time() - t0
            return (cam_id, tod, True, round(dt, 1), settled, len(errors), str(out_path))
        except Exception as exc:
            dt = time.time() - t0
            return (cam_id, tod, False, round(dt, 1), False, str(exc), str(out_path))
        finally:
            try:
                page.close()
            except Exception:
                pass
            try:
                browser.close()
            except Exception:
                pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["before", "after", "r2", "r3"], default="after")
    ap.add_argument("--port", type=int, default=3021)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--ids", default="")
    ap.add_argument("--tods", default="")
    ap.add_argument("--groups", default="")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(CAM_FILE.read_text())
    times = cfg["times"]
    vp = cfg["viewport"]
    rd = cfg["default_rd"]
    tier = cfg["default_tier"]

    id_filter = set(x.strip() for x in args.ids.split(",") if x.strip())
    tod_filter = set(x.strip() for x in args.tods.split(",") if x.strip())
    grp_filter = set(x.strip() for x in args.groups.split(",") if x.strip())

    out_dir = Path(__file__).resolve().parent / args.phase
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs = []
    for cam in cfg["cameras"]:
        if args.phase == "before" and not cam.get("before", False) and not id_filter:
            continue
        if id_filter and cam["id"] not in id_filter:
            continue
        if grp_filter and cam["group"] not in grp_filter:
            continue
        cam_tods = ["day"] if (args.phase == "before" and not tod_filter) else cam["tods"]
        for tod in cam_tods:
            if tod_filter and tod not in tod_filter:
                continue
            out_path = out_dir / f"{cam['id']}_{tod}.png"
            if args.skip_existing and out_path.exists() and out_path.stat().st_size > 10000:
                continue
            jobs.append((cam["id"], tod, times[tod], cam, str(out_path), args.port, rd, tier, vp))

    print(f"Phase={args.phase} Jobs={len(jobs)} Workers={args.workers} Port={args.port}", flush=True)
    ok = 0
    fail = 0
    t_start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for res in ex.map(capture_one, jobs):
            cam_id, tod, success, dt, settled, err, path = res
            if success:
                ok += 1
                print(f"  [OK {ok}/{len(jobs)}] {cam_id}_{tod} ({dt}s settled={settled})", flush=True)
            else:
                fail += 1
                print(f"  [FAIL] {cam_id}_{tod} ({dt}s): {err}", flush=True)
    print(f"Done: ok={ok} fail={fail} elapsed={time.time()-t_start:.1f}s", flush=True)
    sys.exit(0 if fail == 0 else 1)


if __name__ == "__main__":
    main()
