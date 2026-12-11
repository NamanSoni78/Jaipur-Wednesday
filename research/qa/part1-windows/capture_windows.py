#!/usr/bin/env python3
"""
capture_windows.py — headless /objectlab visual QA screenshots for W3 (windows).
Reuses the SwiftShader WebGL capture pattern from research/qa/part1-objectlab/capture_objectlab.mjs.
"""

import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01_jaali_star8_day", "?object=windows.jaali.stone.star8.arched&light=day&lod=0&bbox=1&refcube=1"),
    ("02_jaali_star8_lod2", "?object=windows.jaali.stone.star8.arched&light=day&lod=2"),
    ("03_jaali_stained_night", "?object=windows.jaali.glass.sandstone.glow&light=night&lod=0&bbox=1"),
    ("04_jaali_concrete_breeze_golden", "?object=windows.jaali.concrete.breeze_a.3x3&light=golden&lod=0&bbox=1"),
    ("05_jharokha_hero_golden", "?object=windows.jharokha.hero_triple_stained_glass.a&light=golden&lod=0&bbox=1"),
    ("06_jharokha_hero_lod2", "?object=windows.jharokha.hero_triple_stained_glass.a&light=day&lod=2"),
    ("07_jharokha_pink_day", "?object=windows.jharokha.pink_plaster.a&light=day&lod=0&bbox=1"),
    ("08_arch_keystone_golden", "?object=windows.arch.semicircular_sandstone.a&light=golden&lod=0&bbox=1"),
    ("09_bay_teak_day", "?object=windows.bay.angled_teak_colonial.a&light=day&lod=0&bbox=1"),
    ("10_casement_open_day", "?object=windows.casement.teak_peeling_paint_open&light=day&lod=0&bbox=1"),
    ("11_fixed_planter_grill_golden", "?object=windows.fixed.grill_planter_marigold&light=golden&lod=0&bbox=1"),
    ("12_shutter_rolling_day", "?object=windows.shutter.rolling.shop_half&light=day&lod=0&bbox=1"),
    ("13_ac_cage_drip_day", "?object=windows.ac.cage.grill&light=day&lod=0&bbox=1"),
    ("14_batch16_jaali_golden", "?object=windows.jaali.stone.hex.rect&light=golden&lod=1&batch=16"),
]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    launch_args = [
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--disable-gpu-sandbox",
        "--no-sandbox",
    ]
    exe = None
    for cand in ():
        if os.path.exists(cand):
            exe = cand
            break

    errors = []
    summary = []

    with sync_playwright() as p:
        kwargs = {"args": launch_args}
        if exe:
            kwargs["executable_path"] = exe
        browser = p.chromium.launch(**kwargs)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("console", lambda msg: errors.append(msg.text[:200]) if msg.type == "error" else None)
        page.on("pageerror", lambda err: errors.append(str(err)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded")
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
            if stats:
                print(
                    f"  -> {out_file.name} tris={stats.get('tris')} calls={stats.get('drawCalls')} "
                    f"geom={stats.get('geometries')} tex={stats.get('textures')} inst={stats.get('instances')}",
                    flush=True,
                )
            else:
                print(f"  -> {out_file.name} stats: n/a", flush=True)
            summary.append({"name": name, "url": url, "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(
        json.dumps({"errors": errors, "shots": summary}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"done — {len(summary)} shots captured, {len(errors)} console/page errors", flush=True)

if __name__ == "__main__":
    main()
