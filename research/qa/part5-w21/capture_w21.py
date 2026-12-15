#!/usr/bin/env python3
"""Fast persistent-page fixed-camera capture harness for Part 5 W21 (z26).

Uses ONE loaded WebGL/WASM page per worker and live `window.__jwSky.setCameraPos()` +
`window.__jwSky.setTime()` calls so 165 frames (55 cameras x 3 ToDs) capture in minutes
instead of hours under SwiftShader.

Usage:
  python3 research/qa/part5-w21/capture_w21.py --phase after --workers 2 --skip-existing
  python3 research/qa/part5-w21/capture_w21.py --phase after --ids s01_c0_14_metro_viaduct,s05_c1_14_ajmer_jhotwara --workers 1
"""
import argparse
import base64
import concurrent.futures
import json
import re
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

CAM_FILE = Path(__file__).resolve().parent / "cameras.json"
BLDG_RE = re.compile(r"\bB\s+[1-9]\d*")


def wait_settled(page, min_steps=3, max_steps=35, sleep_s=0.45):
    settled = False
    for step in range(max_steps):
        hud = page.evaluate(
            "() => document.body ? document.body.innerText.replace(/\\s+/g, ' ') : ''"
        )
        stream_ok = ("STREAM 0 UP / 0 Q" in hud) and ("CLICK TO ENTER" not in hud)
        upload_ok = ("UPLOAD" not in hud) or ("UPLOAD 0 Q" in hud)
        bldg_ok = bool(BLDG_RE.search(hud)) or (step >= 16)
        if stream_ok and upload_ok and bldg_ok and step >= min_steps:
            settled = True
            break
        time.sleep(sleep_s)
    return settled


def worker_run(worker_cam_jobs):
    """worker_cam_jobs: list of (cam, [(tod, t_val, out_path), ...], port, rd, tier, vp)"""
    results = []
    if not worker_cam_jobs:
        return results

    first_cam, first_tods, port, rd, tier, vp = worker_cam_jobs[0]
    init_t = first_tods[0][1]
    init_url = (
        f"http://localhost:{port}/?pos={first_cam['pos'][0]},{first_cam['pos'][1]}"
        f"&alt={first_cam['alt']}&heading={first_cam['heading']}&pitch={first_cam['pitch']}"
        f"&t={init_t}&tier={tier}&rd={rd}&auto=1&pr=1"
    )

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
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            page.goto(init_url, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_selector("canvas", timeout=45000)
            # Wait for engine + window.__jwSky to boot and initial chunks to settle
            for _ in range(80):
                has_sky = page.evaluate("() => Boolean(window.__jwSky && window.__jwSky.setCameraPos)")
                if has_sky:
                    break
                time.sleep(0.5)
            wait_settled(page, min_steps=6, max_steps=50, sleep_s=0.6)
            cdp = page.context.new_cdp_session(page)

            for cam_idx, (cam, tod_list, _port, _rd, _tier, _vp) in enumerate(worker_cam_jobs):
                cam_id = cam["id"]
                if cam_idx > 0:
                    page.evaluate(
                        "([x, y, z, h, p]) => { window.__jwSky.setCameraPos(x, y, z, h, p); }",
                        [cam["pos"][0], cam["alt"], cam["pos"][1], cam["heading"], cam["pitch"]],
                    )
                    # Let chunk streamer queue & finish new nearby chunks
                    time.sleep(1.0)
                    settled = wait_settled(page, min_steps=3, max_steps=36, sleep_s=0.5)
                else:
                    settled = True

                for tod, t_val, out_path in tod_list:
                    t0 = time.time()
                    out_path = Path(out_path)
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        page.evaluate("(h) => { window.__jwSky.setTime(h); }", t_val)
                        # Wait 2 animation frames so SwiftShader renders the new time-of-day lighting cleanly
                        page.evaluate(
                            "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))"
                        )
                        time.sleep(0.35)
                        res = cdp.send("Page.captureScreenshot", {"format": "png"})
                        out_path.write_bytes(base64.b64decode(res["data"]))
                        dt = round(time.time() - t0, 1)
                        r = (cam_id, tod, True, dt, settled, len(errors), str(out_path))
                    except Exception as exc:
                        dt = round(time.time() - t0, 1)
                        r = (cam_id, tod, False, dt, False, str(exc), str(out_path))
                    results.append(r)
                    status = "OK" if r[2] else "FAIL"
                    print(f"[{status}] {r[0]}_{r[1]} ({r[3]}s, settled={r[4]}, err={r[5]})", flush=True)
        finally:
            try:
                page.close()
            except Exception:
                pass
            try:
                browser.close()
            except Exception:
                pass
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["before", "after", "r2", "r3"], default="after")
    ap.add_argument("--port", type=int, default=3021)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--ids", default="")
    ap.add_argument("--tods", default="")
    ap.add_argument("--groups", default="")
    ap.add_argument("--before-only", action="store_true")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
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

    cam_jobs = []
    for cam in cfg["cameras"]:
        if args.before_only and not cam.get("before"):
            continue
        if id_filter and cam["id"] not in id_filter:
            continue
        if grp_filter and cam.get("group") not in grp_filter:
            continue
        tod_list = []
        for tod in cam.get("tods", ["day"]):
            if tod_filter and tod not in tod_filter:
                continue
            out_path = out_dir / f"{cam['id']}_{tod}.png"
            if args.skip_existing and out_path.exists() and out_path.stat().st_size > 10000:
                continue
            tod_list.append((tod, times[tod], str(out_path)))
        if tod_list:
            cam_jobs.append((cam, tod_list, args.port, rd, tier, vp))

    if args.offset > 0:
        cam_jobs = cam_jobs[args.offset:]
    if args.limit > 0:
        cam_jobs = cam_jobs[:args.limit]

    total_frames = sum(len(cj[1]) for cj in cam_jobs)
    print(f"Phase={args.phase} | Cameras={len(cam_jobs)} | Frames={total_frames} | Workers={args.workers}", flush=True)
    if not cam_jobs:
        return

    n_workers = max(1, min(args.workers, len(cam_jobs)))
    buckets = [cam_jobs[i::n_workers] for i in range(n_workers)]
    all_res = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(worker_run, b) for b in buckets]
        for fut in concurrent.futures.as_completed(futs):
            all_res.extend(fut.result())

    ok = sum(1 for r in all_res if r[2])
    settled = sum(1 for r in all_res if r[4])
    print(f"DONE: {ok}/{len(all_res)} captured (settled={settled})", flush=True)
    if ok < len(all_res):
        sys.exit(1)


if __name__ == "__main__":
    main()
