#!/usr/bin/env python3
"""
capture_rooftop.py — headless /objectlab QA screenshots for Part 1 W4 (rooftop).

Uses Playwright Chromium with SwiftShader WebGL and automatically ensures
every saved PNG stays under the 200 KB repo limit.
"""
import json
import os
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:3000"
OUT = Path(__file__).resolve().parent
MAX_BYTES = 195 * 1024

SHOTS = [
    ("01_bundle_oldcity_haveli_golden", "?object=rooftop.bundle.oldcity_haveli.a&light=golden&lod=0&bbox=1"),
    ("02_bundle_tank_solar_day", "?object=rooftop.bundle.middleclass_tank_solar.a&light=day&lod=0&bbox=1&refcube=1"),
    ("03_bundle_apartment_utility_golden", "?object=rooftop.bundle.apartment_utility.a&light=golden&lod=0"),
    ("04_bundle_summer_terrace_golden", "?object=rooftop.bundle.summer_terrace.a&light=golden&lod=0"),
    ("05_bundle_dish_telecom_day", "?object=rooftop.bundle.dish_telecom.a&light=day&lod=0"),
    ("06_bundle_mumty_landing_golden", "?object=rooftop.bundle.mumty_landing.a&light=golden&lod=0"),
    ("07_bundle_monsoon_weathered_day", "?object=rooftop.bundle.monsoon_weathered.a&light=day&lod=0"),
    ("08_solar_etc_200_day", "?object=rooftop.solar.heater.etc_200_assist&light=day&lod=0&bbox=1"),
    ("09_parapet_merlon_golden", "?object=rooftop.parapet.merlon.pointed_3m&light=golden&lod=0&bbox=1"),
    ("10_cooler_trolley_day", "?object=rooftop.appliance.cooler.trolley_painted&light=day&lod=0&bbox=1"),
    ("11_pigeon_coop_golden", "?object=rooftop.structure.pigeon.coop_large&light=golden&lod=0"),
    ("12_tulsi_pink_golden", "?object=rooftop.life.pot.tulsi_pink&light=golden&lod=0"),
    ("13_solar_floodlight_night", "?object=rooftop.solar.light.flood_mast&light=night&lod=0"),
    ("14_telecom_lattice_night", "?object=rooftop.antenna.telecom.lattice_mini&light=night&lod=0"),
    ("15_tank_cluster_lod2", "?object=rooftop.tank.cluster.triple_1000l_bank&light=day&lod=2"),
    ("16_batch16_sintex_tanks", "?object=rooftop.tank.stand.1000l_low4&light=day&lod=1&batch=16"),
]


def shrink_png_if_needed(path: Path) -> int:
    size = path.stat().st_size
    if size <= MAX_BYTES:
        return size
    img = Image.open(path).convert("RGB")
    q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    size = path.stat().st_size
    if size <= MAX_BYTES:
        return size
    # Slightly downscale if still above limit
    w, h = img.size
    img_small = img.resize((int(w * 0.85), int(h * 0.85)), Image.Resampling.LANCZOS)
    q2 = img_small.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q2.save(path, format="PNG", optimize=True)
    return path.stat().st_size


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--disable-gpu-sandbox",
                "--no-sandbox",
            ],
        )
        page = browser.new_page(viewport={"width": 1120, "height": 700})
        page.on("console", lambda msg: errors.append(f"[console.{msg.type}] {msg.text[:200]}") if msg.type == "error" else None)
        page.on("pageerror", lambda err: errors.append(f"[pageerror] {str(err)[:200]}"))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=30000,
                )
            except Exception:
                print("  WARN: ready flag never set — capturing anyway", flush=True)
            page.wait_for_timeout(1600)
            stats = page.evaluate("() => (window.__OBJECTLAB__ && window.__OBJECTLAB__.stats) || null")
            out_file = OUT / f"{name}.png"
            page.screenshot(path=str(out_file))
            fsize = shrink_png_if_needed(out_file)
            print(
                f"  -> {out_file.name} ({fsize // 1024} KB) stats: "
                + (
                    f"fps={stats.get('fps')} tris={stats.get('tris')} calls={stats.get('drawCalls')} "
                    f"geom={stats.get('geometries')} tex={stats.get('textures')} inst={stats.get('instances')}"
                    if stats
                    else "n/a"
                ),
                flush=True,
            )
            summary.append({"name": name, "url": url, "bytes": fsize, "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(
        json.dumps({"shots": summary, "errors": errors}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Done — captured {len(summary)} screenshots ({len(errors)} console/page errors).")


if __name__ == "__main__":
    main()
