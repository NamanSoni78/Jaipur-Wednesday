#!/usr/bin/env python3
"""Part 5 W22 Playwright screenshot capture harness for Zone z27.

Computes world-space alt = elev(x, z) + dy from public/world/heightmap.bin
(matching tools/qa/v021/poses.mjs), uses window.__ENGINE_STATS settlement,
and hides HUD chrome cleanly.
"""
import argparse
import base64
import json
import math
import os
import struct
import sys
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CHROMIUM = "/home/spark/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
BASE_URL = "http://localhost:3022"

_HM = None


def elev(x: float, z: float) -> float:
    global _HM
    if _HM is None:
        raw = open(os.path.join(ROOT, "public/world/heightmap.bin"), "rb").read()
        _HM = struct.unpack("<1048576H", raw)
    fx = ((x + 4000.0) * 1023.0) / 8000.0
    fz = ((z + 4000.0) * 1023.0) / 8000.0
    i = min(max(int(math.floor(fx)), 0), 1022)
    j = min(max(int(math.floor(fz)), 0), 1022)
    u = min(max(fx - i, 0.0), 1.0)
    v = min(max(fz - j, 0.0), 1.0)
    at = lambda ii, jj: _HM[1024 * jj + ii] * 0.01
    return ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + (
        (1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)
    ) * v


# Fixed camera grid for z27: dy = height above terrain grade
FIXED_CAMERAS = [
    # Street-level (9)
    {"id": "st_01_meera_marg", "cat": "street", "pos": [-1820, 1740], "dy": 3.0, "hdg": 90, "pitch": -4},
    {"id": "st_02_shiv_marg", "cat": "street", "pos": [-1750, 2180], "dy": 3.0, "hdg": 45, "pitch": -4},
    {"id": "st_03_mi_road_west", "cat": "street", "pos": [-1680, 2580], "dy": 3.2, "hdg": 90, "pitch": -4},
    {"id": "st_04_khasa_kothi", "cat": "street", "pos": [-1420, 2220], "dy": 3.2, "hdg": 120, "pitch": -4},
    {"id": "st_05_station_rd", "cat": "street", "pos": [-960, 2150], "dy": 3.5, "hdg": 85, "pitch": -4},
    {"id": "st_06_sansar_chandra", "cat": "street", "pos": [-620, 2240], "dy": 3.5, "hdg": 0, "pitch": -4},
    {"id": "st_07_chandpole_bazaar", "cat": "street", "pos": [-240, 1760], "dy": 3.0, "hdg": 180, "pitch": -4},
    {"id": "st_08_hanuman_rasta", "cat": "street", "pos": [-180, 2200], "dy": 3.0, "hdg": 270, "pitch": -4},
    {"id": "st_09_topkhana_gali", "cat": "street", "pos": [-260, 2540], "dy": 3.0, "hdg": 45, "pitch": -4},
    # Landmarks / Heroes (5)
    {"id": "hero_01_meera_hospital", "cat": "landmark", "pos": [-1285, 1778], "dy": 6.5, "hdg": 90, "pitch": -8},
    {"id": "hero_02_pareek_college", "cat": "landmark", "pos": [-1150, 1969], "dy": 7.0, "hdg": 270, "pitch": -8},
    {"id": "hero_03_st_andrews", "cat": "landmark", "pos": [-575, 1885], "dy": 7.0, "hdg": 90, "pitch": -6},
    {"id": "hero_04_chandpole_hanuman", "cat": "landmark", "pos": [-358, 1806], "dy": 5.5, "hdg": 90, "pitch": -6},
    {"id": "hero_05_bhande_hanuman", "cat": "landmark", "pos": [-248, 2602], "dy": 5.5, "hdg": 90, "pitch": -6},
    # Intersections (3)
    {"id": "int_01_sawai_circle", "cat": "intersection", "pos": [-1320, 2620], "dy": 7.0, "hdg": 60, "pitch": -14},
    {"id": "int_02_station_jhotwara", "cat": "intersection", "pos": [-920, 2560], "dy": 7.0, "hdg": 35, "pitch": -14},
    {"id": "int_03_sansar_chandpole", "cat": "intersection", "pos": [-520, 2600], "dy": 7.0, "hdg": 70, "pitch": -14},
    # Rooftops / Terraces (3)
    {"id": "roof_01_bani_park", "cat": "rooftop", "pos": [-1800, 2100], "dy": 18.0, "hdg": 110, "pitch": -18},
    {"id": "roof_02_spine_terrace", "cat": "rooftop", "pos": [-1000, 2200], "dy": 22.0, "hdg": 75, "pitch": -18},
    {"id": "roof_03_old_quarter", "cat": "rooftop", "pos": [-200, 2150], "dy": 18.0, "hdg": 220, "pitch": -20},
    # Ground-level closeups (4)
    {"id": "gnd_01_deepest_fix", "cat": "ground", "pos": [-1380, 1648], "dy": 1.8, "hdg": 180, "pitch": -18},
    {"id": "gnd_02_highest_fix", "cat": "ground", "pos": [-1208, 2726], "dy": 1.8, "hdg": 90, "pitch": -18},
    {"id": "gnd_03_chandpole_kerb", "cat": "ground", "pos": [-310, 1820], "dy": 1.8, "hdg": 270, "pitch": -16},
    {"id": "gnd_04_slope_wall", "cat": "ground", "pos": [-560, 2680], "dy": 1.9, "hdg": 45, "pitch": -15},
    # Courtyards / Gardens (2)
    {"id": "yard_01_bungalow_garden", "cat": "yard", "pos": [-1860, 1790], "dy": 2.6, "hdg": 135, "pitch": -6},
    {"id": "yard_02_temple_chowk", "cat": "yard", "pos": [-320, 1790], "dy": 2.8, "hdg": 210, "pitch": -5},
    # Edge Skylines looking IN (2)
    {"id": "sky_in_west", "cat": "skyline_in", "pos": [-1980, 2200], "dy": 32.0, "hdg": 90, "pitch": -14},
    {"id": "sky_in_south", "cat": "skyline_in", "pos": [-1000, 2780], "dy": 35.0, "hdg": 0, "pitch": -14},
    # Outside-Rect Skylines looking IN (3)
    {"id": "sky_out_west", "cat": "skyline_out", "pos": [-2080, 2150], "dy": 36.0, "hdg": 90, "pitch": -14},
    {"id": "sky_out_south", "cat": "skyline_out", "pos": [-950, 2880], "dy": 38.0, "hdg": 0, "pitch": -14},
    {"id": "sky_out_north", "cat": "skyline_out", "pos": [-1050, 1520], "dy": 38.0, "hdg": 180, "pitch": -14},
]

TODS = [
    ("day", 10.0),
    ("golden", 17.5),
    ("night", 21.5),
]

HIDE_HUD_CSS = ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}"


def wait_settled(page, timeout_s=65):
    start = time.time()
    stable = 0
    last_key = ""
    last_info = {}
    while time.time() - start < timeout_s:
        info = page.evaluate("""() => {
            const st = window.__ENGINE_STATS || null;
            const title = !!document.querySelector('.jw-title');
            if (!st) return { ready: false, title };
            const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
            return {
                ready: true,
                title,
                triangles: st.triangles || 0,
                drawCalls: st.drawCalls || 0,
                count,
                queued: st.queued || 0,
                uploadQueueDepth: st.uploadQueueDepth || 0,
                inFlight: st.inFlight || 0,
            };
        }""")
        last_info = info
        if (
            info.get("ready")
            and not info.get("title")
            and info.get("triangles", 0) >= 50000
            and info.get("count", 0) >= 1
            and info.get("queued", 0) == 0
            and info.get("uploadQueueDepth", 0) == 0
            and info.get("inFlight", 0) == 0
        ):
            key = f"{info['triangles']},{info['count']},{info['drawCalls']}"
            if key == last_key:
                stable += 1
            else:
                stable = 1
                last_key = key
            if stable >= 4:
                time.sleep(1.5)
                return info
        time.sleep(0.5)
    last_info["timeout"] = True
    return last_info


def capture_batch(cameras, tods, out_dir, tier="low", rd=400, width=640, height=360, f4=False, skip_existing=True):
    os.makedirs(out_dir, exist_ok=True)
    results = []
    def launch_browser(p):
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

    with sync_playwright() as p:
        browser = None
        ctx = None
        shots_in_browser = 0
        try:
            for cam in cameras:
                alt = round(elev(cam["pos"][0], cam["pos"][1]) + cam["dy"], 2)
                cam_rd = min(rd, 280) if cam.get("cat") in ("skyline", "rooftop", "landmark", "intersection", "skyline_in", "skyline_out") else min(rd, 240)
                for tod_name, tod_val in tods:
                    fname = f"{cam['id']}_{tod_name}{'_f4' if f4 else ''}.png"
                    out_path = os.path.join(out_dir, fname)
                    if skip_existing and os.path.exists(out_path) and os.path.getsize(out_path) > 15000:
                        print(f"[SKIP] {fname}", flush=True)
                        results.append({"file": out_path, "skipped": True})
                        continue

                    url = (
                        f"{BASE_URL}/?pos={cam['pos'][0]},{cam['pos'][1]}"
                        f"&alt={alt}&heading={cam['hdg']}&pitch={cam['pitch']}"
                        f"&t={tod_val}&tier={tier}&rd={cam_rd}&auto=1&pr=1&doy=80&lunar=0.5"
                    )
                    for attempt in (1, 2):
                        t0 = time.time()
                        page = None
                        try:
                            if browser is None or shots_in_browser >= 8:
                                if browser is not None:
                                    try:
                                        browser.close()
                                    except Exception:
                                        pass
                                browser = launch_browser(p)
                                ctx = browser.new_context(viewport={"width": width, "height": height})
                                shots_in_browser = 0
                            page = ctx.new_page()
                            page.goto(url, wait_until="domcontentloaded", timeout=60000)
                            page.add_style_tag(content=HIDE_HUD_CSS)
                            info = wait_settled(page, timeout_s=55 if attempt == 1 else 75)
                            tris = info.get("triangles") or 0
                            if attempt == 1 and (info.get("timeout") or tris < 35000):
                                print(f"[RETRY] {fname} tris={tris} timeout={info.get('timeout')}", flush=True)
                                shots_in_browser = 99  # force fresh browser on retry
                                continue
                            if f4:
                                page.keyboard.press("F4")
                                time.sleep(2.5)
                                page.screenshot(path=out_path, timeout=45000, animations="disabled")
                            else:
                                data_url = page.evaluate("""() => new Promise(res => {
                                    requestAnimationFrame(() => {
                                        const c = document.querySelector('canvas');
                                        res(c ? c.toDataURL('image/png') : null);
                                    });
                                })""")
                                if not data_url or "," not in data_url:
                                    raise RuntimeError("canvas.toDataURL returned empty")
                                with open(out_path, "wb") as imgf:
                                    imgf.write(base64.b64decode(data_url.split(",", 1)[1]))
                            dt = time.time() - t0
                            sz = os.path.getsize(out_path)
                            shots_in_browser += 1
                            if tris < 15000 or sz < 15000:
                                print(f"[WARN-EMPTY] {fname} ({dt:.1f}s, {sz//1024}KB) tris={tris} — removing", flush=True)
                                if os.path.exists(out_path):
                                    os.remove(out_path)
                                shots_in_browser = 99
                                continue
                            print(f"[OK] {fname} ({dt:.1f}s, {sz//1024}KB) alt={alt} tris={tris} chunks={info.get('count')} timeout={info.get('timeout', False)}", flush=True)
                            results.append({"file": out_path, "dt": round(dt, 1), "size": sz, "alt": alt, "info": info})
                            break
                        except Exception as e:
                            print(f"[ERR] {fname} (try {attempt}): {e}", flush=True)
                            shots_in_browser = 99
                            if attempt == 2:
                                results.append({"file": out_path, "error": str(e)})
                        finally:
                            if page is not None:
                                try:
                                    page.close()
                                except Exception:
                                    pass
        finally:
            if browser is not None:
                try:
                    browser.close()
                except Exception:
                    pass
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cams", default="all")
    ap.add_argument("--tods", default="day,golden,night")
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", type=int, default=400)
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--f4", action="store_true")
    ap.add_argument("--cameras-json", default=None)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=9999)
    ap.add_argument("--no-skip", action="store_true")
    args = ap.parse_args()

    cam_pool = FIXED_CAMERAS
    if args.cameras_json:
        cam_pool = json.load(open(args.cameras_json))

    if args.cams == "all":
        cams = cam_pool[args.start:args.end]
    elif args.cams == "smoke":
        cams = [c for c in cam_pool if c["id"] in ("st_01_meera_marg", "gnd_01_deepest_fix")]
    elif args.cams == "baseline10":
        ids = {
            "st_01_meera_marg", "st_05_station_rd", "st_07_chandpole_bazaar",
            "hero_01_meera_hospital", "hero_02_pareek_college", "hero_03_st_andrews",
            "hero_04_chandpole_hanuman", "int_01_sawai_circle", "gnd_02_highest_fix", "sky_out_south",
        }
        cams = [c for c in cam_pool if c["id"] in ids]
    else:
        wanted = set(args.cams.split(","))
        cams = [c for c in cam_pool if c["id"] in wanted]

    tod_map = dict(TODS)
    tods = [(t, tod_map[t]) for t in args.tods.split(",") if t in tod_map]

    capture_batch(
        cams, tods, args.out,
        tier=args.tier, rd=args.rd, width=args.width, height=args.height,
        f4=args.f4, skip_existing=not args.no_skip,
    )


if __name__ == "__main__":
    main()
