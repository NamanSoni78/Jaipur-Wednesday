#!/usr/bin/env python3
"""
Memory-lean Playwright screenshot capture harness for Part 5 W25 (z30).
Uses bundled Playwright Chromium (bypasses /etc/chromium/policies/).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("/dev/shm/jw/Jaipur-Wednesday")
CAMERAS_FILE = ROOT / "research/qa/part5-w25/cameras.json"
OUT_BASE = ROOT / "research/qa/part5-w25"

BEFORE_PAIRS = [
    ("lm01_statue_circle_hero", "night", 21.5),
    ("lm04_central_park_fountain", "golden", 17.5),
    ("gd01_central_park_west", "day", 10.0),
    ("st01_bhagwandas_north", "day", 10.0),
    ("st06_tonk_road_north", "night", 21.5),
    ("lm06_surya_hospital", "day", 10.0),
    ("ix02_vivekanand_roundabout", "golden", 17.5),
    ("cu16_worst_burial_spot", "day", 10.0),
    ("st09_bapu_nagar_lanes", "golden", 17.5),
    ("st12_adarsh_nagar_marg", "day", 10.0),
]

TOD_MAP = [
    ("day", 10.0),
    ("golden", 17.5),
    ("night", 21.5),
]


def build_url(base_url: str, cam: dict, t_hour: float, tier: str, rd: int) -> str:
    return (
        f"{base_url}/?pos={cam['x']:.1f},{cam['z']:.1f}"
        f"&alt={cam['alt']:.1f}"
        f"&heading={cam['heading']}"
        f"&pitch={cam['pitch']}"
        f"&t={t_hour}"
        f"&tier={tier}"
        f"&rd={rd}"
        f"&auto=1&pr=1"
    )


def wait_for_render(page, settle_s: float = 8.0, max_wait_s: float = 35.0):
    """Wait until canvas exists and streaming/frames settle."""
    t0 = time.time()
    # Wait for canvas element
    try:
        page.wait_for_selector("canvas", timeout=20000)
    except Exception:
        pass
    # Poll HUD/streaming or just wait for frames to pump
    last_tris = -1
    stable_ticks = 0
    while time.time() - t0 < max_wait_s:
        try:
            info = page.evaluate("""() => {
                const body = document.body ? document.body.innerText : '';
                const m = body.match(/([0-9,]+)\\s*tris/i);
                const tris = m ? parseInt(m[1].replace(/,/g, ''), 10) : -1;
                const canvas = document.querySelector('canvas');
                return { tris, hasCanvas: !!canvas, w: canvas ? canvas.width : 0 };
            }""")
            tris = info.get("tris", -1)
            if tris > 1000:
                if tris == last_tris:
                    stable_ticks += 1
                else:
                    stable_ticks = 0
                    last_tris = tris
                if stable_ticks >= 3 and (time.time() - t0) >= settle_s:
                    break
            elif (time.time() - t0) >= settle_s + 4.0:
                break
        except Exception:
            break
        time.sleep(1.0)
    # Small final settle
    time.sleep(1.0)
    return last_tris


def capture_batch(jobs, base_url, tier, rd, width, height, settle_s, restart_every=12):
    os.makedirs(jobs[0][2].parent, exist_ok=True)
    ok = 0
    fail = 0
    with sync_playwright() as p:
        browser = None
        context = None
        page = None

        def open_browser():
            nonlocal browser, context, page
            if browser:
                try:
                    browser.close()
                except Exception:
                    pass
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--js-flags=--max-old-space-size=768",
                ],
            )
            context = browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()

        open_browser()
        for idx, (cam, t_hour, out_path) in enumerate(jobs):
            if out_path.exists() and out_path.stat().st_size > 12000:
                print(f"[{idx+1}/{len(jobs)}] SKIP (exists) {out_path.name}", flush=True)
                ok += 1
                continue
            if idx > 0 and idx % restart_every == 0:
                open_browser()
            url = build_url(base_url, cam, t_hour, tier, rd)
            os.makedirs(out_path.parent, exist_ok=True)
            success = False
            for attempt in range(2):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    tris = wait_for_render(page, settle_s=settle_s)
                    page.screenshot(path=str(out_path), type="jpeg" if out_path.suffix.lower() in (".jpg", ".jpeg") else "png")
                    sz = out_path.stat().st_size
                    print(f"[{idx+1}/{len(jobs)}] OK {out_path.name} ({sz//1024} KB, tris={tris})", flush=True)
                    ok += 1
                    success = True
                    break
                except Exception as e:
                    print(f"[{idx+1}/{len(jobs)}] RETRY {out_path.name} attempt={attempt+1} err={str(e)[:120]}", flush=True)
                    open_browser()
                    time.sleep(2.0)
            if not success:
                print(f"[{idx+1}/{len(jobs)}] FAIL {out_path.name}", flush=True)
                fail += 1
        if browser:
            try:
                browser.close()
            except Exception:
                pass
    print(f"DONE: {ok} ok, {fail} fail (total {len(jobs)})", flush=True)
    return fail == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["before", "after_pairs", "full", "subset"], required=True)
    ap.add_argument("--port", type=int, default=3025)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", type=int, default=320)
    ap.add_argument("--width", type=int, default=768)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--settle", type=float, default=6.0)
    ap.add_argument("--restart-every", type=int, default=10)
    ap.add_argument("--tods", default="day,golden,night")
    ap.add_argument("--names", default="")
    ap.add_argument("--outdir", default="")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=999)
    args = ap.parse_args()

    cams = json.load(open(CAMERAS_FILE))
    by_name = {c["name"]: c for c in cams}
    base_url = f"http://127.0.0.1:{args.port}"

    jobs = []
    if args.mode == "before":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "before_after")
        for name, tod, t_h in BEFORE_PAIRS:
            jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}_BEFORE.png"))
    elif args.mode == "after_pairs":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "before_after")
        for name, tod, t_h in BEFORE_PAIRS:
            jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}_AFTER.png"))
    elif args.mode == "full":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "after_grid")
        tods = [t.strip() for t in args.tods.split(",") if t.strip()]
        for tod, t_h in TOD_MAP:
            if tod not in tods:
                continue
            for cam in cams:
                jobs.append((cam, t_h, out_dir / f"{cam['name']}_{tod}.png"))
    elif args.mode == "subset":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "iter_grid")
        tods = [t.strip() for t in args.tods.split(",") if t.strip()]
        names = [n.strip() for n in args.names.split(",") if n.strip()]
        for tod, t_h in TOD_MAP:
            if tod not in tods:
                continue
            for name in names:
                if name in by_name:
                    jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}.png"))

    jobs = jobs[args.start : args.start + args.limit]
    if not jobs:
        print("No jobs to run.")
        return
    ok = capture_batch(jobs, base_url, args.tier, args.rd, args.width, args.height, args.settle, args.restart_every)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
