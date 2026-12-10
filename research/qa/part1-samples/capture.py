#!/usr/bin/env python3
"""
TASK D — /objectlab QA screenshots for the 12 gold-standard sample objects.

Uses the established headless-Chromium pattern from research/qa/w14_capture.py
(SwiftShader WebGL, exact viewport, luminance sanity stats).

Prereq: dev server running, e.g.  npm run dev -- -p 3100   (port via env DEV_PORT)

Shots (into research/qa/part1-samples/shots/):
  - every object: DAY, lod=0, bbox=1
  - rickshaw + neem + street lamp: also GOLDEN and NIGHT (lod=0)
  - those same 3: DAY lod=2 (silhouette check)
"""
import os
import sys
import time
from PIL import Image
import numpy as np
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "shots")
os.makedirs(OUT, exist_ok=True)

PORT = os.environ.get("DEV_PORT", "3100")
BASE = f"http://127.0.0.1:{PORT}/objectlab"

MY_OBJECTS = [
    "samples.window.jaali.a",
    "samples.tree.neem.a",
    "samples.road.straight.a",
    "samples.light.street.lamp.a",
    "samples.vehicle.auto.rickshaw.a",
    "samples.furniture.sofa.a",
    "samples.decor.painting.a",
    "samples.market.thela.cart.a",
    "samples.rooftop.tank.a",
    "samples.street.dustbin.a",
    "samples.kitchen.gas.stove.a",
    "samples.sign.shop.board.a",
]
EXTRA_LIGHTS = [
    "samples.vehicle.auto.rickshaw.a",
    "samples.tree.neem.a",
    "samples.light.street.lamp.a",
]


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
    opts.add_argument(f"--window-size={width},{height + 120}")
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=opts)
    driver.set_page_load_timeout(60)
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
    )
    return driver


def analyze(path):
    img = Image.open(path).convert("RGB")
    a = np.asarray(img, dtype=np.float32) / 255.0
    luma = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    h, w = luma.shape
    scene = luma[int(h * 0.08):int(h * 0.92), int(w * 0.20):int(w * 0.80)]
    return {
        "mean": round(float(scene.mean()), 3),
        "dark_pct": round(float((scene < 0.05).mean() * 100), 2),
        "white_pct": round(float((scene > 0.95).mean() * 100), 2),
    }


def main():
    driver = make_driver()
    jobs = []
    for oid in MY_OBJECTS:
        jobs.append((oid, "day", 0))
    for oid in EXTRA_LIGHTS:
        jobs.append((oid, "golden", 0))
        jobs.append((oid, "night", 0))
        jobs.append((oid, "day", 2))

    results = []
    try:
        for oid, light, lod in jobs:
            slug = oid.replace("samples.", "")
            fname = f"{slug}.{light}.lod{lod}.png"
            url = f"{BASE}?object={oid}&light={light}&lod={lod}&bbox=1"
            driver.get(url)
            time.sleep(7.0)  # recipe fetch + texture decode + shader compile (SwiftShader)
            path = os.path.join(OUT, fname)
            driver.save_screenshot(path)
            st = analyze(path)
            results.append((fname, st))
            print(f"shot {fname:<44} mean={st['mean']:<6} dark%={st['dark_pct']:<6} white%={st['white_pct']}")
    finally:
        driver.quit()

    # sanity: every day shot should have something on screen (mean > 0.03)
    bad = [f for f, s in results if s["mean"] < 0.03]
    print(f"\n{len(results)} screenshots -> {OUT}")
    if bad:
        print("SUSPICIOUS (near-black):", bad)
        sys.exit(1)
    print("all shots rendered.")


if __name__ == "__main__":
    main()
