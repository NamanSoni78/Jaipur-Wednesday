#!/usr/bin/env python3
"""
Headless Chromium QA screenshot capture for Jaipur Wednesday (W14).
Uses selenium + chromedriver (software WebGL / SwiftShader) at exact 1280x720.
Computes luminance statistics (mean/p50/p95/p99/white_pct/dark_pct/sky/city).
"""
import argparse
import json
import os
import time
from PIL import Image
import numpy as np
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service


def make_driver(width=1280, height=720):
    opts = Options()
    opts.binary_location = "/usr/bin/chromium"
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--use-gl=angle")
    opts.add_argument("--use-angle=swiftshader")
    opts.add_argument("--enable-webgl")
    opts.add_argument("--ignore-gpu-blocklist")
    opts.add_argument("--host-resolver-rules=MAP jaipur.local 127.0.0.1")
    opts.add_argument(f"--window-size={width},{height + 120}")
    opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=opts)
    driver.set_page_load_timeout(60)
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
    )
    return driver


def analyze_image(path):
    img = Image.open(path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    # Exclude HUD corners by analyzing central 60% width for clean scene metrics
    h, w = luma.shape
    cx0, cx1 = int(w * 0.20), int(w * 0.80)
    top = luma[int(h * 0.08) : int(h * 0.38), cx0:cx1]
    bot = luma[int(h * 0.42) : int(h * 0.92), cx0:cx1]
    scene = luma[int(h * 0.08) : int(h * 0.92), cx0:cx1]
    return {
        "w": w,
        "h": h,
        "mean": round(float(scene.mean()), 4),
        "p50": round(float(np.percentile(scene, 50)), 4),
        "p95": round(float(np.percentile(scene, 95)), 4),
        "p99": round(float(np.percentile(scene, 99)), 4),
        "white_pct": round(float((scene > 0.95).mean() * 100.0), 2),
        "dark_pct": round(float((scene < 0.05).mean() * 100.0), 2),
        "sky_mean": round(float(top.mean()), 4),
        "city_mean": round(float(bot.mean()), 4),
    }


def capture_shots(base_url, shots, out_dir, settle_s=8, max_wait_s=65):
    os.makedirs(out_dir, exist_ok=True)
    driver = make_driver(1280, 720)
    results = {}
    try:
        for name, query in shots:
            url = f"{base_url}/{query}"
            print(f"== {name}: {url}", flush=True)
            t0 = time.time()
            driver.get(url)
            idle = False
            entered = False
            deadline = time.time() + max_wait_s
            while time.time() < deadline:
                try:
                    info = driver.execute_script(
                        "return { txt: document.body ? document.body.innerText : '', "
                        "hasTitle: !!document.querySelector('.jw-title') };"
                    )
                    txt = info["txt"]
                    entered = not info["hasTitle"] and "CHUNKS" in txt
                    if entered and "UP / 0 Q" in txt and "0 / 0 / 0" not in txt:
                        idle = True
                        break
                except Exception:
                    pass
                time.sleep(1.5)
            if not idle:
                print(f"   WARN: entered={entered} idle={idle} after {max_wait_s}s", flush=True)
            time.sleep(settle_s)
            out_path = os.path.join(out_dir, f"{name}.png")
            driver.save_screenshot(out_path)
            stats = analyze_image(out_path)
            logs = driver.get_log("browser")
            errs = [
                l["message"]
                for l in logs
                if l["level"] == "SEVERE"
                and "_next/hmr" not in l["message"]
                and "/world/heroes/" not in l["message"]
            ]
            elapsed = round(time.time() - t0, 1)
            results[name] = {
                "path": out_path,
                "url": url,
                "entered": entered,
                "idle": idle,
                "elapsed_s": elapsed,
                "stats": stats,
                "severe_errors": errs[:5],
            }
            print(
                f"   -> {out_path} ({stats['w']}x{stats['h']}, {elapsed}s) "
                f"mean={stats['mean']} p95={stats['p95']} "
                f"white%={stats['white_pct']} dark%={stats['dark_pct']} "
                f"sky={stats['sky_mean']} city={stats['city_mean']} errs={len(errs)}",
                flush=True,
            )
    finally:
        driver.quit()
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://jaipur.local:3000")
    p.add_argument("--out", required=True)
    p.add_argument("--settle", type=float, default=8.0)
    p.add_argument("--max-wait", type=float, default=65.0)
    p.add_argument("--shot", action="append", required=True, help="name|query")
    args = p.parse_args()
    shots = [s.split("|", 1) for s in args.shot]
    res = capture_shots(args.base, shots, args.out, settle_s=args.settle, max_wait_s=args.max_wait)
    with open(os.path.join(args.out, "metrics.json"), "w") as f:
        json.dump(res, f, indent=2)
