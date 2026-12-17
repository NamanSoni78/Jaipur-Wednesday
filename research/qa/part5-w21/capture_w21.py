#!/usr/bin/env python3
"""Lean, fast persistent-page fixed-camera capture harness for Part 5 W21 (z26).

Uses ONE loaded WebGL/WASM page and live `window.__jwSky.setCameraPos()` +
`window.__jwSky.setTime()` calls. Strictly waits for STREAM 0 UP / 0 Q and UPLOAD 0 Q
so Day frames never snap before chunks finish uploading.
"""
import argparse
import base64
import json
import re
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

CAM_FILE = Path(__file__).resolve().parent / "cameras.json"
TRIS_RE = re.compile(r"([\d.]+)\s*([KM])?\s*TRIS")
MEM_G_RE = re.compile(r"(\d+)G\s*/\s*(\d+)T")


def parse_tris(hud: str) -> float:
    m = TRIS_RE.search(hud)
    if not m:
        return 0.0
    val = float(m.group(1))
    unit = m.group(2)
    if unit == "M":
        return val * 1_000_000.0
    if unit == "K":
        return val * 1_000.0
    return val


def parse_geom_count(hud: str) -> int:
    m = MEM_G_RE.search(hud)
    return int(m.group(1)) if m else 0


def hide_controls_card(page):
    try:
        page.evaluate(
            """() => {
                for (const el of document.querySelectorAll('div')) {
                    if (el.innerText && el.innerText.includes('LOCK MOUSE') && el.innerText.includes('TOGGLE THIS CARD')) {
                        if (el.children.length <= 15 && el.offsetWidth < 450) {
                            el.style.display = 'none';
                        }
                    }
                }
            }"""
        )
    except Exception:
        pass


def set_hud_visible(page, visible: bool):
    try:
        page.evaluate(
            """(vis) => {
                const canvas = document.querySelector('canvas');
                for (const el of document.querySelectorAll('div, button, nav, aside, header, footer')) {
                    if (canvas && (el === canvas || el.contains(canvas))) continue;
                    const st = window.getComputedStyle(el);
                    if (st.position === 'fixed' || st.position === 'absolute') {
                        if (!vis) {
                            if (el.dataset.origVis === undefined) el.dataset.origVis = el.style.visibility || '';
                            el.style.visibility = 'hidden';
                        } else if (el.dataset.origVis !== undefined) {
                            el.style.visibility = el.dataset.origVis;
                        }
                    }
                }
            }""",
            visible,
        )
    except Exception:
        pass


def wait_settled(page, min_steps=3, max_steps=35, sleep_s=1.5):
    settled = False
    last_g = -1
    stable = 0
    for step in range(max_steps):
        time.sleep(sleep_s)
        hud = page.evaluate(
            "() => document.body ? document.body.innerText.replace(/\\s+/g, ' ') : ''"
        )
        stream_ok = ("STREAM 0 UP / 0 Q" in hud) and ("CLICK TO ENTER" not in hud)
        upload_ok = ("UPLOAD" not in hud) or ("UPLOAD 0 Q" in hud)
        tris = parse_tris(hud)
        g_cnt = parse_geom_count(hud)
        if g_cnt == last_g and g_cnt > 0:
            stable += 1
        else:
            stable = 0
        last_g = g_cnt
        has_props = (" P0" not in hud) or (tris >= 65000.0)
        geom_ok = (has_props and (tris >= 55000.0 or g_cnt >= 12)) or (step >= 32)
        if stream_ok and upload_ok and geom_ok and step >= min_steps:
            settled = True
            break
    return settled


def worker_run(worker_cam_jobs):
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
                "--disable-extensions",
                "--disable-background-networking",
                "--disable-default-apps","--disable-gpu-shader-disk-cache","--disk-cache-size=1","--media-cache-size=1",
                "--renderer-process-limit=1",
                "--js-flags=--max-old-space-size=768",
            ],
        )
        page = browser.new_page(viewport=vp)
        errors = []
        page.on("pageerror", lambda e: (errors.append(str(e)), print(f"[PAGEERR] {e}", flush=True)))
        try:
            page.goto(init_url, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_selector("canvas", timeout=90000)
            for _ in range(45):
                has_sky = page.evaluate("() => Boolean(window.__jwSky && window.__jwSky.setCameraPos)")
                if has_sky:
                    break
                time.sleep(0.8)
            hide_controls_card(page)
            wait_settled(page, min_steps=4, max_steps=35, sleep_s=1.5)
            hide_controls_card(page)
            cdp = page.context.new_cdp_session(page)

            for cam_idx, (cam, tod_list, _port, _rd, _tier, _vp) in enumerate(worker_cam_jobs):
                cam_id = cam["id"]
                if cam_idx > 0:
                    page.evaluate(
                        "([x, y, z, h, p]) => { window.__jwSky.setCameraPos(x, y, z, h, p); }",
                        [cam["pos"][0], cam["alt"], cam["pos"][1], cam["heading"], cam["pitch"]],
                    )
                    settled = wait_settled(page, min_steps=3, max_steps=35, sleep_s=1.5)
                else:
                    settled = True

                for tod, t_val, out_path in tod_list:
                    t0 = time.time()
                    out_path = Path(out_path)
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        page.evaluate("(h) => { window.__jwSky.setTime(h); }", t_val)
                        time.sleep(1.5)
                        set_hud_visible(page, False)
                        time.sleep(0.25)
                        res = cdp.send("Page.captureScreenshot", {"format": "png"})
                        set_hud_visible(page, True)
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
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--ids", default="")
    ap.add_argument("--tods", default="")
    ap.add_argument("--groups", default="")
    ap.add_argument("--before-only", action="store_true")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--rd", type=int, default=260)
    ap.add_argument("--tier", default="high")
    ap.add_argument("--out-dir", default="")
    args = ap.parse_args()

    cfg = json.loads(CAM_FILE.read_text())
    times = cfg["times"]
    vp = {"width": args.width, "height": args.height} if args.width > 0 else cfg["viewport"]
    rd = args.rd if args.rd > 0 else 260
    tier = args.tier

    id_filter = set(x.strip() for x in args.ids.split(",") if x.strip())
    tod_filter = set(x.strip() for x in args.tods.split(",") if x.strip())
    grp_filter = set(x.strip() for x in args.groups.split(",") if x.strip())

    repo_dir = Path(__file__).resolve().parent / args.phase
    out_dir = Path(args.out_dir) if args.out_dir else repo_dir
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
            repo_path = repo_dir / f"{cam['id']}_{tod}.png"
            if args.skip_existing and ((out_path.exists() and out_path.stat().st_size > 10000) or (repo_path.exists() and repo_path.stat().st_size > 10000)):
                continue
            tod_list.append((tod, times[tod], str(out_path)))
        if tod_list:
            cam_jobs.append((cam, tod_list, args.port, rd, tier, vp))

    if args.offset > 0:
        cam_jobs = cam_jobs[args.offset:]
    if args.limit > 0:
        cam_jobs = cam_jobs[:args.limit]

    total_frames = sum(len(cj[1]) for cj in cam_jobs)
    print(f"Phase={args.phase} | Cameras={len(cam_jobs)} | Frames={total_frames} | VP={vp['width']}x{vp['height']} rd={rd} tier={tier}", flush=True)
    if not cam_jobs:
        return

    all_res = []
    batch_sz = 3
    for i in range(0, len(cam_jobs), batch_sz):
        all_res.extend(worker_run(cam_jobs[i:i+batch_sz]))
    ok = sum(1 for r in all_res if r[2])
    settled = sum(1 for r in all_res if r[4])
    print(f"DONE: {ok}/{len(all_res)} captured (settled={settled})", flush=True)
    if ok < len(all_res):
        sys.exit(1)


if __name__ == "__main__":
    main()
